"""An allowlisted, typed JSON codec for suspended interpreter work.

Names identify types already supplied by the host's trusted mechanics. JSON
cannot import modules, look up arbitrary attributes, or carry Python callables.
"""
from dataclasses import fields, is_dataclass
from enum import Enum
from types import UnionType
from typing import Union, get_args, get_origin, get_type_hints
import sys

from . import actions, effects, model
from .model import CardType, Event, GameState, validate_invariants
from .registry import RuleContext
from .serialization import (event_from_dict, event_to_dict, state_from_dict, state_to_dict,
                            end_turn_rng_from_json, end_turn_rng_to_json)


def type_name(kind):
    return f'{kind.__module__}.{kind.__qualname__}'


def detach_runtime_wire(value):
    """Expand private JSON aliases into independent exported tree branches."""
    if type(value) is dict:
        return {key: detach_runtime_wire(child) if type(child) in (dict, list) else child
                for key, child in value.items()}
    if type(value) is list:
        return [detach_runtime_wire(child) if type(child) in (dict, list) else child for child in value]
    return value


def reject_injected_choice_controls(options):
    """Choice options may never carry an interpreter's private control work.

    Checked when a choice is requested, in every runtime mode, and again by
    the strict codec; each module owns the list of its own control types.
    """
    from .choose_policies import reject_choice_control as choose_policies
    from .whole_card_replays import reject_choice_control as whole_card
    from .summon_quantities import walk_work, reject_choice_work as summon_quantities
    from .pool_summons import reject_choice_work as pool_summons
    from .ordered_group_batches import reject_choice_work as ordered_groups
    from .recruit_stat_groups import reject_choice_control as recruit_stat_groups
    from .recruit_summons import reject_choice_work as recruit_summons
    from .resurrection_summons import reject_choice_work as resurrection_summons
    from .discovery_summons import reject_choice_work as discovery_summons
    from .random_split_damage import reject_choice_control as split_damage
    from .resource_operations import reject_choice_control as resource_operations
    from .attack_substitution import reject_choice_control as attack_substitution
    from .hero_lethal_windows import reject_choice_control as hero_lethal
    choose_policies(options)
    whole_card(options)
    # These six checks share the same traversal boundary. Other validators
    # have distinct rules for proof states, dictionaries and nesting depth.
    work = tuple(walk_work(options))
    for check in (summon_quantities, pool_summons, ordered_groups):
        check(work)
    recruit_stat_groups(options)
    for check in (recruit_summons, resurrection_summons, discovery_summons):
        check(work)
    for check in (split_damage, resource_operations, attack_substitution, hero_lethal):
        check(options)


def validate_live_frame_work(game):
    """Release check of a new choice frame's queued work against the live state.

    Debug audits the whole frame, including every captured proof state. Release
    skips those captures but still runs each queued record's own state-aware
    validation, so work that can never execute is rejected when it is queued
    (rolling the action back) instead of leaving a choice whose every option fails.
    """
    frame = game._frame
    if frame is None:
        return
    codec = FrameCodec(game.mechanics, game.registry, origin_state=game._state, origin_events=game._events)
    codec.audit_runtime((tuple(frame.prefix), tuple(frame.continuation), tuple(frame.options)), live_only=True)


_NATIVE_HANDLER_PAIRS = {}


def native_work_ownership(mechanics):
    """Only native handlers own the engine's read-only proof/log prefixes.

    The current handler/payload tables are compared on every call, entry by
    entry and by identity (C-level), against the snapshot that produced the
    memoized verdict; any replacement, addition or removal recomputes it.
    Per-pair static verdicts are memoized and kept alive by their objects.
    """
    from operator import is_
    handlers = mechanics._handlers
    payloads = getattr(mechanics, '_payload_types', None)
    cached = getattr(mechanics, '_native_ownership_memo', None)
    if (cached is not None and cached[0] is handlers and cached[3] is payloads
            and len(handlers) == len(cached[1])
            and all(map(is_, handlers, cached[1])) and all(map(is_, handlers.values(), cached[2]))
            and (payloads is None or (len(payloads) == len(cached[4])
                                      and all(map(is_, payloads.values(), cached[4]))))):
        return cached[5]
    verdict = _native_work_ownership(mechanics)
    try:
        mechanics._native_ownership_memo = (handlers, tuple(handlers), tuple(handlers.values()), payloads,
                                            None if payloads is None else tuple(payloads.values()), verdict)
    except AttributeError:
        pass
    return verdict


def _native_work_ownership(mechanics):
    from types import FunctionType
    from .registry_identity import _engine_kind
    pairs = _NATIVE_HANDLER_PAIRS
    for pair in mechanics._handlers.items():
        kind, handler = pair
        if type(handler) is not FunctionType:
            return False
        verdict = pairs.get(pair)
        if verdict is None:
            verdict = (_engine_kind(kind) and type(handler.__module__) is str and
                       handler.__module__.startswith('hs_sim.engine.'))
            if len(pairs) < 65536:
                pairs[pair] = verdict
        if not verdict:
            return False
    return all(_engine_kind(kind) for kind in mechanics.payload_types)


def encode_produced(game, value, *, readonly=False, _state_memo=None):
    """Encode just-produced work; external input keeps the strict codec.

    Release need not audit an entire captured match to write a native receipt.
    Unknown payloads still go through the strict extension codec. Debug keeps
    the full original checks, and immediate hashing may use a read-only tree.
    """
    codec = FrameCodec(game.mechanics, game.registry)
    return (codec.encode(value) if getattr(game, 'runtime_audits', True)
            else codec.encode_runtime(value, readonly=readonly, _state_memo=_state_memo))


def deck_origin(state):
    """Immutable match facts shared by live and earlier captured rule states."""
    return (state.opening is not None,
        None if state.opening is None else state.opening.original_entities,
        None if state.opening is None else state.opening.deck_copies,
        tuple(state.players[p].original_deck for p in (1, 2)),
        tuple(tuple((b.source_card_id, b.cards) for b in state.players[p].sideboards) for p in (1, 2)))


def matches(value, annotation):
    origin, args = get_origin(annotation), get_args(annotation)
    if origin in (Union, UnionType):
        return any(matches(value, a) for a in args)
    if origin is tuple:
        if type(value) is not tuple:
            return False
        if len(args) == 2 and args[1] is Ellipsis:
            return all(matches(v, args[0]) for v in value)
        return len(value) == len(args) and all(matches(v, a) for v, a in zip(value, args))
    if annotation in (int, str, bool, float, type(None)):
        return type(value) is annotation
    return isinstance(annotation, type) and isinstance(value, annotation)


def _wire_fields(value):
    # Preserve the original GrantAura representation and existing proof
    # digests unless a concrete board recipient is present.
    declared = fields(value)
    if type(value) is effects.GrantAura and value.recipient is None:
        return tuple(field for field in declared if field.name != 'recipient')
    return declared


class FrameCodec:
    MAX_DEPTH = 64

    def __init__(self, mechanics, registry, *, origin_state=None, origin_events=None):
        from .resolver import BehaviorCall, ResolutionFrame
        self.registry = registry
        self.mechanics = mechanics
        self._type_annotations = {}
        self.origin_events = origin_events
        self.origin_state = origin_state
        self.deck_origin = deck_origin(origin_state) if origin_state is not None else None
        kinds = [RuleContext, BehaviorCall, ResolutionFrame, *mechanics.effect_types, *mechanics.payload_types]
        for module in (model, actions, effects):
            kinds.extend(kind for kind in vars(module).values() if isinstance(kind, type) and
                         kind.__module__ == module.__name__ and not issubclass(kind, effects.Effect) and
                         (issubclass(kind, Enum) or
                          (is_dataclass(kind) and kind.__dataclass_params__.frozen)))
        self.types = {}
        for kind in kinds:
            name = type_name(kind)
            if name in self.types and self.types[name] is not kind:
                raise ValueError(f'Conflicting frame type: {name}')
            self.types[name] = kind

    def _depth(self, depth):
        if depth > self.MAX_DEPTH:
            raise ValueError('Frame payload nesting exceeds codec limit')

    def _runtime_kind(self, value):
        kind = type(value)
        if self.types.get(type_name(kind)) is not kind:
            raise ValueError(f'Unregistered frame payload type: {type_name(kind)}')
        if not isinstance(value, Enum) and (not is_dataclass(value) or not kind.__dataclass_params__.frozen):
            raise ValueError('Frame work and payloads must be frozen dataclasses')
        return kind

    def _runtime_references(self, value):
        # Availability remains a gameplay constraint, including candidates that
        # are not selected. Historical/state proofs are diagnostic audits.
        for field in fields(value):
            item = getattr(value, field.name)
            self._check_reference(field.name, item)

    def _check_reference(self, name, item):
        if name in ('card_id', 'hero_power_card_id') and item is not None:
            self.registry.card(item)
        if name in ('behavior_id', 'on_select', 'on_summon', 'on_result', 'on_fatigue') and item is not None:
            self.registry.behavior(item)
        if name == 'producer_profile_id' and item is not None:
            self.registry.summon_producer_profile(item)
        if name == 'spec_id':
            self.registry.player_effect(item)

    def check_runtime(self, value, depth=0):
        """Check executable/portable structure without auditing old states."""
        self._depth(depth)
        if value is None or type(value) in (str, bool, int, GameState, Event):
            return
        if type(value) is tuple:
            for child in value:
                self.check_runtime(child, depth + 1)
            return
        kind = self._runtime_kind(value)
        from .registry_identity import _engine_kind
        if not _engine_kind(kind):
            self.decode(self.encode(value, depth), depth)
        elif not isinstance(value, Enum):
            self._runtime_references(value)
            from .attack_redirects import AttackRedirectSelection
            rng = kind in (getattr(model, 'EndTurnSelection', None), AttackRedirectSelection)
            for field in fields(value):
                item = getattr(value, field.name)
                if rng and field.name in ('rng_before', 'rng_after'):
                    end_turn_rng_to_json(item)
                else:
                    self.check_runtime(item, depth + 1)

    def copy_owned_runtime(self, value):
        """Transfer private read-only proof states at an engine boundary.

        Proof factories already detached these states from live execution.
        They are read only by the native diagnostic tails. Executable callback
        contexts still get one independent state per occurrence. Extensions
        retain the complete original copy path, as does public copy_runtime.
        """
        if not native_work_ownership(self.mechanics):
            return self.copy_runtime(value)
        from .paid_hand_acceptance import FinishPaidHandAcceptance, PaidHandChoiceBoundaryProof
        from .combo_acceptance import FinishComboAcceptance
        from .battlecry_repeats import FinishBattlecryAcceptance
        from .spell_acceptance import FinishSpellAcceptance
        from .ability_families import FinishFamilyAbility
        from .end_turns import FinishEndTurnBatch
        from .assemble_offers import AssembleOffer
        profiles = {
            FinishPaidHandAcceptance: frozenset(('proof', 'submission_base')),
            FinishComboAcceptance: frozenset(('context',)),
            FinishBattlecryAcceptance: frozenset(('context',)),
            FinishSpellAcceptance: frozenset(('submission', 'cost_proof', 'resolution')),
            FinishFamilyAbility: frozenset(('proof',)),
            FinishEndTurnBatch: frozenset(('context',)),
            AssembleOffer: frozenset(('before',)),
            # The captured work can contain executable callback contexts.
            # Only its own state is a read-only proof; nested tails opt in above.
            PaidHandChoiceBoundaryProof: frozenset(('state',)),
        }
        return self.copy_runtime(value, _proof_fields=profiles)

    def copy_runtime(self, value, depth=0, *, _proof_fields=None, _readonly=False):
        """Detach suspended native work directly, with one state per occurrence.

        Separate state copies preserve callback/branch isolation even where
        the planner reused the same captured state in several alternatives.
        External payload constructors retain the original strict codec path.
        """
        self._depth(depth)
        if value is None or type(value) in (str, bool, int):
            return value
        if type(value) is GameState:
            if _readonly:
                return value
            from .runtime_copy import deepcopy
            result = deepcopy(value)
            # These mappings were ordered by the former wire round trip.
            for name in ('players', 'entities', 'temporary_power_returns'):
                setattr(result, name, dict(sorted(getattr(result, name).items())))
            return result
        if type(value) is Event:
            return self._event(event_to_dict(value))
        if type(value) is tuple:
            return tuple(self.copy_runtime(child, depth + 1, _proof_fields=_proof_fields,
                                           _readonly=_readonly) for child in value)
        kind = self._runtime_kind(value)
        from .registry_identity import _engine_kind
        if not _engine_kind(kind):
            return self.decode(self.encode(value, depth), depth)
        if isinstance(value, Enum):
            return value
        self._runtime_references(value)
        from .attack_redirects import AttackRedirectSelection
        rng = kind in (getattr(model, 'EndTurnSelection', None), AttackRedirectSelection)
        proof_fields = _proof_fields.get(kind) if _proof_fields is not None else None
        return kind(**{field.name: end_turn_rng_from_json(end_turn_rng_to_json(getattr(value, field.name)))
                       if rng and field.name in ('rng_before', 'rng_after')
                       else self.copy_runtime(getattr(value, field.name), depth + 1,
                           _proof_fields=_proof_fields,
                           _readonly=field.name in proof_fields if proof_fields is not None else _readonly)
                       for field in fields(value)})

    def encode_runtime(self, value, *, readonly=False, _state_memo=None):
        """Serialize trusted engine output; external decoding stays strict.

        Default exports have independent branches. Private read-only hashing
        may share encoded state trees. Only native choice preparation supplies
        a memo across its proof digest and final frame, before any queued work
        executes. It must never survive that window or observe mutable live state.
        """
        states = {} if _state_memo is None else _state_memo
        from .serialization import _ReadonlyWireMemo
        # A lone state/context has no sibling captures to share. In particular,
        # candidate qualification must not pay a full immutability scan here.
        records = _ReadonlyWireMemo() if readonly and type(value) not in (GameState, RuleContext) else None

        def encode(item, depth=0):
            self._depth(depth)
            if item is None or type(item) in (str, bool, int):
                return item
            if type(item) is GameState:
                row = states.get(id(item))
                if row is None:
                    row = (item, state_to_dict(item, _readonly_memo=records))
                    if len(states) < 64:
                        states[id(item)] = row
                return {'state': row[1] if readonly else detach_runtime_wire(row[1])}
            if type(item) is Event:
                return {'event': event_to_dict(item)}
            if type(item) is tuple:
                return {'tuple': [encode(child, depth + 1) for child in item]}
            kind = self._runtime_kind(item)
            from .registry_identity import _engine_kind
            if not _engine_kind(kind):
                states.clear()
                if records is not None:
                    records.clear()
                result = self.encode(item, depth)
                states.clear()
                if records is not None:
                    records.clear()
                return result
            if isinstance(item, Enum):
                return {'enum': type_name(kind), 'value': item.value}
            from .attack_redirects import AttackRedirectSelection
            rng = kind in (getattr(model, 'EndTurnSelection', None), AttackRedirectSelection)
            return {'type': type_name(kind), 'fields': {
                field.name: {'end_turn_rng': end_turn_rng_to_json(getattr(item, field.name))}
                if rng and field.name in ('rng_before', 'rng_after') else encode(getattr(item, field.name), depth + 1)
                for field in _wire_fields(item)}}

        try:
            return encode(value)
        finally:
            # Do not keep captured states and their wire trees alive through
            # this recursive closure after the encoding window has ended.
            encode = None

    def audit_runtime(self, value, *, live_only=False):
        """Audit native debug work without a throwaway JSON roundtrip.

        Only the internal action boundary uses this. Explicit audits and
        external restore keep the complete wire-schema validation path.
        live_only skips captured proof states (release choice boundaries);
        every live work record still runs its state-aware validation.
        """
        from .registry_identity import _engine_kind
        from .attack_redirects import AttackRedirectSelection
        seen = set()

        def visit(item, depth=0):
            self._depth(depth)
            if item is None or type(item) in (str, bool, int):
                return
            if type(item) is tuple:
                for child in item:
                    visit(child, depth + 1)
                return
            if id(item) in seen:
                return
            if type(item) is GameState:
                if not live_only:
                    validate_invariants(item, self.registry)
            elif type(item) is Event:
                self._validate(self._event(event_to_dict(item)))
            else:
                kind = self._runtime_kind(item)
                if not _engine_kind(kind) or kind in (model.EndTurnBatch,
                        model.EndTurnRepeatContributor, model.EndTurnRecord):
                    # Preserve extension hooks and the wire-only complete-plan
                    # constraints of these normalized end-turn constructors.
                    seen.clear()
                    self.decode(self.encode(item, depth), depth)
                    seen.clear()
                    return
                if isinstance(item, Enum):
                    return
                row = {field.name: getattr(item, field.name) for field in fields(item)}
                self._validate(item)
                rng = kind in (getattr(model, 'EndTurnSelection', None), AttackRedirectSelection)
                for name, child in row.items():
                    if rng and name in ('rng_before', 'rng_after'):
                        end_turn_rng_from_json(end_turn_rng_to_json(child))
                    else:
                        visit(child, depth + 1)
                kind(**row)  # Run core constructor checks, without copying captured states.
            seen.add(id(item))

        visit(value)

    def _annotations(self, kind):
        # Only static engine definitions share reflection within this codec.
        # Extension schemas retain their original live forward-ref resolution.
        owner = sys.modules.get(kind.__module__)
        if (owner is None or not kind.__module__.startswith('hs_sim.engine.') or
                vars(owner).get(kind.__name__) is not kind):
            return get_type_hints(kind)
        declaration = tuple((base, tuple(vars(base).get('__annotations__', {}).items()))
                            for base in kind.__mro__)
        cached = self._type_annotations.get(kind)
        if cached is None or cached[0] != declaration:
            cached = (declaration, get_type_hints(kind))
            self._type_annotations[kind] = cached
        return cached[1]

    def _validate(self, value):
        from . import frame_validation
        frame_validation.validate_work(self, value)
        annotations = self._annotations(type(value))
        frame_validation.validate_proofs(self, value)
        self._validate_fields(value, annotations)
        frame_validation.validate_captures(self, value)

    def _validate_fields(self, value, annotations):
        for field in fields(value):
            item = getattr(value, field.name)
            if field.name not in annotations or not matches(item, annotations[field.name]):
                raise ValueError(f'Invalid frame field type: {type(value).__name__}.{field.name}')
            self._check_reference(field.name, item)
            if field.name == 'player_id' and item not in (1, 2) and not (type(value) is Event and item is None):
                raise ValueError('Invalid frame player ID')
            if field.name in ('source_id', 'target_id', 'attacker_id', 'defender_id', 'entity_id', 'death_id', 'choice_id'):
                from .pools import GenerationContext
                # This target identifies a versioned rules inventory, not an entity.
                if type(value) is GenerationContext and field.name == 'target_id':
                    value.__post_init__()
                elif (type(value) is effects.ForceAttack and field.name in ('attacker_id', 'defender_id')
                      and type(item) is model.BoardPresenceReference):
                    item.__post_init__()
                elif (type(value) is effects.CopyMinion and field.name == 'target_id'
                      and type(item) is model.BoardPresenceReference):
                    item.__post_init__()
                elif (type(value) is effects.ModifyWeapon and field.name == 'target_id'
                      and type(item) is model.EquippedWeaponReference):
                    item.__post_init__()
                elif item is not None and (type(item) is not int or item <= 0):
                    raise ValueError('Invalid frame entity/record ID')
        if hasattr(value, '__post_init__'):
            value.__post_init__()

    def encode(self, value, depth=0):
        self._depth(depth)
        if value is None or type(value) in (str, bool, int):
            return value
        if type(value) is GameState:
            from .frame_materials import materials_for
            materials = materials_for(self.registry)
            if materials is not None:
                return {'state': materials.encode_state(value, validate_invariants, state_to_dict)}
            validate_invariants(value, self.registry)
            return {'state': state_to_dict(value)}
        if type(value) is Event:
            row = event_to_dict(value)
            self._event(row)
            return {'event': row}
        if type(value) is tuple:
            return {'tuple': [self.encode(item, depth + 1) for item in value]}
        kind = type(value)
        if self.types.get(type_name(kind)) is not kind:
            raise ValueError(f'Unregistered frame payload type: {type_name(kind)}')
        from .frame_materials import materials_for
        materials_for(self.registry, kind)
        if isinstance(value, Enum):
            return {'enum': type_name(kind), 'value': value.value}
        if not is_dataclass(value) or not kind.__dataclass_params__.frozen:
            raise ValueError('Frame work and payloads must be frozen dataclasses')
        self._validate(value)
        from .attack_redirects import AttackRedirectSelection
        if kind in (getattr(model, 'EndTurnSelection', None), AttackRedirectSelection):
            return {'type': type_name(kind), 'fields': {
                f.name: {'end_turn_rng': end_turn_rng_to_json(getattr(value, f.name))}
                if f.name in ('rng_before', 'rng_after') else self.encode(getattr(value, f.name), depth + 1)
                for f in fields(value)}}
        return {'type': type_name(kind), 'fields': {
            f.name: self.encode(getattr(value, f.name), depth + 1) for f in _wire_fields(value)}}

    def decode(self, value, depth=0):
        self._depth(depth)
        if value is None or type(value) in (str, bool, int):
            return value
        if type(value) is not dict:
            raise ValueError('Frame value must be a typed JSON object or scalar')
        if set(value) == {'tuple'} and type(value['tuple']) is list:
            return tuple(self.decode(v, depth + 1) for v in value['tuple'])
        if set(value) == {'state'}:
            from .frame_materials import materials_for
            materials = materials_for(self.registry)
            if materials is not None:
                return materials.decode_state(value['state'], state_from_dict, validate_invariants)
            result = state_from_dict(value['state'])
            validate_invariants(result, self.registry)
            return result
        if set(value) == {'event'}:
            result = self._event(value['event'])
            self._validate(result)
            return result
        if set(value) == {'enum', 'value'}:
            kind = self.types.get(value['enum']) if type(value['enum']) is str else None
            if kind is None or not issubclass(kind, Enum):
                raise ValueError('Unknown frame enum type')
            from .frame_materials import materials_for
            materials_for(self.registry, kind)
            return kind(value['value'])
        if set(value) != {'type', 'fields'} or type(value['type']) is not str:
            raise ValueError('Invalid frame object fields')
        kind = self.types.get(value['type'])
        if kind is None or not is_dataclass(kind) or not kind.__dataclass_params__.frozen:
            raise ValueError(f'Unknown immutable frame type: {value["type"]}')
        from .frame_materials import materials_for
        materials_for(self.registry, kind)
        row = value['fields']
        if kind is effects.GrantAura and type(row) is dict:
            if 'recipient' not in row:
                row = dict(row, recipient=None)
            elif row['recipient'] is None:
                raise ValueError('Ordinary aura grants omit the recipient')
        if type(row) is not dict or set(row) != {f.name for f in fields(kind)}:
            raise ValueError('Frame payload fields must match the declared type')
        from .attack_redirects import AttackRedirectSelection
        if kind in (getattr(model, 'EndTurnSelection', None), AttackRedirectSelection):
            decoded = {}
            for name, item in row.items():
                if name in ('rng_before', 'rng_after'):
                    self._depth(depth + 1)
                    if type(item) is not dict or set(item) != {'end_turn_rng'}:
                        raise ValueError('Producer selection RNG requires its dedicated typed receipt')
                    decoded[name] = end_turn_rng_from_json(item['end_turn_rng'])
                else:
                    decoded[name] = self.decode(item, depth + 1)
        else:
            decoded = {name: self.decode(item, depth + 1) for name, item in row.items()}
        from .model import EndTurnBatch, EndTurnRepeatContributor, EndTurnRecord
        # Python constructors permit concise declarations; saved wire facts
        # must already contain the complete plans and resolved identities.
        if kind is EndTurnBatch and (type(decoded['plans']) is not tuple or
                type(decoded['subjects']) is not tuple or len(decoded['plans']) != len(decoded['subjects'])):
            raise ValueError('Saved end-turn batch requires every explicit subject plan')
        if kind is EndTurnRepeatContributor and decoded['spec'] is None:
            raise ValueError('Saved end-turn contributor requires its explicit specification')
        if kind is EndTurnRecord and decoded['guard_id'] is None:
            raise ValueError('Saved end-turn record requires its original guard identity')
        result = kind(**decoded)
        self._validate(result)
        return result

    @staticmethod
    def _event(row):
        if type(row) is not dict or set(row) != {f.name for f in fields(Event)}:
            raise ValueError('Invalid captured event fields')
        event = event_from_dict(row)
        from .invoke import validate_event as validate_invoke_event
        validate_invoke_event(event)
        from .jade import validate_event as validate_jade_event
        validate_jade_event(event)
        from .zones import destruction_result
        destruction_result(event)
        from .cthun import validate_event as validate_cthun_event
        validate_cthun_event(event)
        if (type(event.sequence) is not int or event.sequence < 1 or type(event.action) is not int or event.action < 0 or
                type(event.kind) is not str or not event.kind or type(event.amount) is not int):
            raise ValueError('Invalid captured event')
        for value in (event.source_id, event.target_id):
            if value is not None and (type(value) is not int or value < 1):
                raise ValueError('Invalid captured event entity ID')
        if event.player_id is not None and (type(event.player_id) is not int or event.player_id not in (1, 2)):
            raise ValueError('Invalid captured event player ID')
        return event


def validate_frame(game, *, native=False):
    from .resolver import ResolutionFrame
    choice, frame = game._state.pending_choice, game._frame
    if choice is None:
        if frame is not None:
            raise ValueError('A resolution frame requires a pending choice')
        return
    if type(frame) is not ResolutionFrame or frame.choice_id != choice.id:
        raise ValueError('Pending choice and resolution frame do not match')
    from .discard_history import validate_frame_materials
    validate_frame_materials(game._state, game.registry, frame)
    from .locations import validate_location_face_frame_references
    validate_location_face_frame_references(game._state, game.registry, frame)
    from .printed_attack_permits import validate_frame_references
    validate_frame_references(game._state, game.registry, frame)
    from .frame_validation import validate_work_references
    validate_work_references(game._state, game.registry, frame)
    from .paid_hand_acceptance import validate_choice_boundary
    validate_choice_boundary(game)
    if (type(frame.steps) is not int or not 1 <= frame.steps < game.ruleset.max_resolution_steps or
            type(frame.root_action_number) is not int or not 0 <= frame.root_action_number <= game._state.action_number or
            type(frame.ending_turn) is not bool):
        raise ValueError('Invalid suspended resolution budget or action')
    if frame.root_action_number == 0 and game._match_setup is None:
        raise ValueError('Only a constructed opening can suspend the setup resolution')
    if choice.max_count == 0 or len(choice.options) > game.ruleset.max_choice_options:
        raise ValueError('Invalid offered choice count')
    if tuple(o.item for o in frame.options) != choice.options:
        raise ValueError('Choice branches and offered metadata differ')
    from .dredge import validate_choice as validate_dredge_choice
    validate_dredge_choice(game)
    from .stored_gift_discovery import validate_choice as validate_stored_gift_choice
    validate_stored_gift_choice(game)
    from .zones import validate_deck_take_choice
    validate_deck_take_choice(game)
    from .deck_discovery_actions import validate_choice as validate_deck_action_choice
    validate_deck_action_choice(game)
    if len(frame.prefix) + len(frame.continuation) > game.ruleset.max_resolution_steps:
        raise ValueError('Suspended work queue exceeds resolution budget')
    from .starships import FinishStarshipLaunch
    from .spell_repeats import FinishSpellRepeat
    closers = sum(isinstance(work, (FinishStarshipLaunch, FinishSpellRepeat)) for work in (*frame.prefix, *frame.continuation))
    if type(frame.death_deferrals) is not int or not 0 <= frame.death_deferrals == closers:
        raise ValueError('Invalid suspended death deferral boundaries')
    from .interrupts import ResolveSpell, ResolveAttack, SpellTargetPhase
    from .minion_plays import ResolveMinionPlay, MinionCounterPhase
    from .spell_group_targets import SettleSpellGroupArrow
    window_closers = [work for work in (*frame.prefix, *frame.continuation) if isinstance(work, (ResolveSpell, ResolveAttack, SpellTargetPhase, ResolveMinionPlay, MinionCounterPhase, SettleSpellGroupArrow))]
    windows = list(reversed(game._state.action_windows))
    if (len(window_closers) != len(windows) or any(work.window_id != window.id or
            (isinstance(work, (ResolveSpell, SpellTargetPhase, SettleSpellGroupArrow))) != (window.kind == 'spell') or
            (isinstance(work, (ResolveMinionPlay, MinionCounterPhase))) != (window.kind == 'minion') or
            (window.kind == 'spell' and isinstance(work, (ResolveSpell, SettleSpellGroupArrow)) != window.target_phase) or
            (window.kind == 'minion' and isinstance(work, ResolveMinionPlay) != window.counter_phase)
            for work, window in zip(window_closers, windows))):
        raise ValueError('Pending action windows and their continuations do not match')
    codec = FrameCodec(game.mechanics, game.registry, origin_state=game._state, origin_events=game._events)
    from .resolver import FinishPlay
    from .play_history import play_record
    unresolved=[p.id for p in game._state.play_history if not p.completed and not p.interrupted]
    finishers=[w for w in (*frame.prefix,*frame.continuation) if isinstance(w,FinishPlay)]
    window_play_ids=[w.play_id for w in game._state.action_windows if w.kind in ('spell','minion')]
    pending_minion_ids=[w.play_id for w in game._state.action_windows if w.kind=='minion']
    finisher_play_ids=[w.play_id for w in finishers]
    if (any(window_play_ids.count(play_id)!=1 for play_id in window_play_ids) or
            any(finisher_play_ids.count(play_id)!=1 for play_id in finisher_play_ids) or
            any(finisher_play_ids.count(play_id)!=1 for play_id in pending_minion_ids)):
        raise ValueError('Pending plays require unique windows and completion markers')
    # A pending minion already owns its unique FinishPlay. Its entry window and
    # completion protect one root; the minion and Combo guards bind their order.
    protected=window_play_ids+[play_id for play_id in finisher_play_ids if play_id not in pending_minion_ids]
    if sorted(protected)!=unresolved:
        raise ValueError('Pending plays and their continuations do not match')
    for work in finishers:
        from .limited_triggers import validate_candidates
        validate_candidates(game._state,work.spellburst_candidates,work.player_id)
        record=play_record(game._state,work.play_id)
        if work.spellburst_candidates and record.kind != CardType.SPELL:
            raise ValueError('Only spells can capture Spellburst candidates')
        if (record.source_id,record.player_id)!=(work.source_id,work.player_id):
            raise ValueError('Invalid suspended play completion')
    if native:
        codec.audit_runtime(frame)
    else:
        codec.decode(codec.encode(frame))
    from .counter_policies import validate_frame as validate_counter_frame
    validate_counter_frame(game)
    from .temporary_cards import validate_temporary_frame
    validate_temporary_frame(game)
    from .weapon_wear import validate_frame as validate_wear_frame
    validate_wear_frame(game)
