"""Export and restore the complete private match, separate from player views.

Only external snapshots carry the whole committed event stream. Captured
states in suspended work use their own scopes and cannot validate that stream.
"""
from dataclasses import asdict
import random

from .construction import MatchSetup, validate_setup
from .continuations import FrameCodec, detach_runtime_wire
from .pools import GenerationContext
from .resolver import default_mechanics
from .rules import Ruleset
from .runtime_copy import deepcopy
from .serialization import (
    SNAPSHOT_SCHEMA_VERSION, _ReadonlyWireMemo, canonical_hash, event_from_dict, event_to_dict,
    rng_from_json, rng_to_json, state_from_dict, state_to_dict,
)
from .turn_clocks import snapshot_value as clock_snapshot
from .vanished_cards import snapshot_value as vanished_snapshot


_REQUIRED = {
    'schema_version', 'ruleset', 'registry_fingerprint', 'mechanics_version',
    'state', 'rng_state', 'resolution_frame', 'rewind_session', 'match_setup',
    'generation_context', 'information', 'events', 'events_hash', 'state_hash',
}
_OPTIONAL = {'turn_clock', 'vanished_cards'}


def hash_payload(game, *, readonly=False):
    memo = _ReadonlyWireMemo() if readonly else None
    payload = {
        'ruleset': asdict(game.ruleset),
        'registry_fingerprint': game._registry_fingerprint,
        'mechanics_version': game.mechanics.signature,
        'state': state_to_dict(game._state, _readonly_memo=memo),
        'rng_state': rng_to_json(game._rng.getstate()),
        'resolution_frame': game._encoded_frame(),
        'rewind_session': game._rewind.to_dict() if game._rewind is not None else None,
        'match_setup': game._match_setup.to_dict() if game._match_setup is not None else None,
        'generation_context': game._generation_context.to_dict() if game._generation_context is not None else None,
        'information': game._information.to_dict(readonly=True),
    }
    clock = clock_snapshot(game)
    if clock is not None:
        payload['turn_clock'] = clock
    vanished = vanished_snapshot(game)
    if vanished is not None:
        payload['vanished_cards'] = vanished
    return payload


def export_snapshot(game):
    game._require_boundary()
    events = [event_to_dict(event) for event in game._events]
    payload = game._hash_payload()
    digest = canonical_hash(payload)
    frame, payload['resolution_frame'] = payload['resolution_frame'], None
    result = deepcopy({'schema_version': SNAPSHOT_SCHEMA_VERSION, **payload, 'events': events,
                       'events_hash': canonical_hash(events), 'state_hash': digest})
    # Cached wire is private and read-only; exported branches keep their
    # original independent mutable storage even when the cache shares them.
    result['resolution_frame'] = detach_runtime_wire(frame)
    return result


def _read_events(snapshot, action_number):
    if not isinstance(snapshot['events'], list):
        raise ValueError('Events must be an array')
    if canonical_hash(snapshot['events']) != snapshot['events_hash']:
        raise ValueError('Event digest mismatch')
    events = [event_from_dict(e) for e in snapshot['events']]
    for sequence, event in enumerate(events, 1):
        if type(event.sequence) is not int or event.sequence != sequence:
            raise ValueError('Invalid event sequence')
        if type(event.action) is not int or not 0 <= event.action <= action_number:
            raise ValueError('Invalid event action number')
        if not isinstance(event.kind, str) or not event.kind or type(event.amount) is not int:
            raise ValueError('Invalid event record')
    return events


def _validate_restored_events(game):
    """Only restore-specific witnesses. Shared checks live in match_audit."""
    from . import (health_floors, joust, deck_reveals, health_loss_floors, resources,
                   death_neighbors, summon_entry_stats, summon_completions, resource_operations)

    state, registry, events = game._state, game.registry, game._events
    health_floors.validate_event_results(state, registry, events)
    joust.validate_events(state, registry, events)
    deck_reveals.validate_events(state, registry, events)
    health_loss_floors.validate_event_results(state, registry, events)
    resources.validate_armor_loss_events(state, events)
    death_neighbors.validate_events(state, events)
    summon_entry_stats.validate_boundary(game)
    summon_completions.validate_boundary(game)
    resource_operations.validate_committed_events(game)


def restore_snapshot(cls, snapshot, registry, mechanics, mode):
    if not isinstance(snapshot, dict) or set(snapshot) - _OPTIONAL != _REQUIRED:
        raise ValueError('Snapshot fields do not match schema')
    if type(snapshot['schema_version']) is not int or snapshot['schema_version'] != SNAPSHOT_SCHEMA_VERSION:
        raise ValueError(f'Unsupported snapshot schema version; schemas 1 through {SNAPSHOT_SCHEMA_VERSION-1} need their original engines')
    game = cls()
    game.runtime_mode = mode
    game.registry = registry
    game._registry_fingerprint = registry.freeze_and_fingerprint()
    if snapshot['registry_fingerprint'] != game._registry_fingerprint:
        raise ValueError('Registry version/fingerprint mismatch')
    game.mechanics = (mechanics or default_mechanics()).freeze()
    if snapshot['mechanics_version'] != game.mechanics.signature:
        raise ValueError('Mechanics version mismatch')
    game.ruleset = Ruleset(**snapshot['ruleset'])
    if snapshot['generation_context'] is not None:
        game._generation_context = GenerationContext.from_dict(snapshot['generation_context'])
    if snapshot['match_setup'] is not None:
        if type(snapshot['match_setup']) is not dict or 'board_id' not in snapshot['match_setup']:
            raise ValueError('Saved match setup requires its explicit game board field')
        if any(type(d) is not dict or 'sideboards' not in d for d in snapshot['match_setup'].get('decks', ())):
            raise ValueError('Saved decks require their explicit sideboard fields')
        game._match_setup = MatchSetup.from_dict(snapshot['match_setup'])
        validate_setup(game._match_setup, registry, game.ruleset)
    game._state = state_from_dict(snapshot['state'])
    game._frame = FrameCodec(game.mechanics, registry).decode(snapshot['resolution_frame'])
    from .information import Information
    game._information = Information.from_dict(snapshot['information'], game)
    if snapshot['rewind_session'] is not None:
        from .rewind import RewindSession
        game._rewind = RewindSession.from_dict(snapshot['rewind_session'], game)
    game._rng = random.Random()
    game._rng.setstate(rng_from_json(snapshot['rng_state']))
    game._events = _read_events(snapshot, game._state.action_number)
    game._history = []
    _validate_restored_events(game)
    game._assert_stable()
    # Rebuild the replay origin from the decoded match. Its digest and optional
    # fields are independent of the input, so one full encoding checks both.
    origin = game.snapshot()
    if ('turn_clock' in snapshot) != ('turn_clock' in origin) or snapshot.get('turn_clock') != origin.get('turn_clock'):
        raise ValueError('Saved turn-clock commitment differs from complete original time receipts')
    if (('vanished_cards' in snapshot) != ('vanished_cards' in origin)
            or snapshot.get('vanished_cards') != origin.get('vanished_cards')):
        raise ValueError('Saved original-card custody differs from complete disappearance receipts')
    if origin['state_hash'] != snapshot['state_hash']:
        raise ValueError('State digest mismatch')
    from .weapon_wear import validate_committed_events as validate_closed_wear
    validate_closed_wear(game)
    # A restored snapshot starts a new replay branch at this boundary.
    game._origin = origin
    return game
