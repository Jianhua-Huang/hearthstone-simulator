"""Shared real-action/recovery helpers, executed only inside managed tests."""
from dataclasses import replace
import json

from hs_sim.engine import Game, PlayCard, SelectChoice
from hs_sim.engine.pools import PoolCard
from hs_sim.engine.replay import build_replay, replay


def batch_registration_boundary(registration, *, after=False, candidate_ids=()):
    """Use the real builder up to the batch, with any compared printed rows."""
    from hs_sim.cards import build_registry
    from hs_sim.cards.candidate_generation_catalog import candidate_pool_rows
    from tools.card_batch import registration_prefix

    target = f'{registration.__module__}.{registration.__name__}'
    registry = registration_prefix(build_registry, target, registration, after=after)
    if candidate_ids:
        for row in candidate_pool_rows():
            if row.card_id in candidate_ids and row.card_id not in registry.pool_cards:
                registry.register_pool_card(row)
    return registry


_METADATA_ONLY_PREFIX = 'test.metadata-only.'


def metadata_only_id(printed_id):
    return _METADATA_ONLY_PREFIX + printed_id


def register_metadata_only_candidates(registry, members):
    """Copy printed query facts for candidates that must lack an executable face."""
    for candidate in members:
        if not candidate.startswith(_METADATA_ONLY_PREFIX):
            continue
        printed_id = candidate.removeprefix(_METADATA_ONLY_PREFIX)
        original = registry.pool_cards.get(printed_id)
        if original is None:
            original = PoolCard.from_definition(registry.card(printed_id))
        registry.register_pool_card(replace(original, card_id=candidate, identity=None,
            metadata=replace(original.metadata, deck_identity=candidate)))


def event_player(context):
    event = context.event
    if event.player_id is not None:
        return event.player_id
    target = context.state.entities.get(event.target_id)
    return None if target is None else target.controller


class CardBatchTestMixin:
    """A subclass supplies registry_factory(mode, role) and sets its mode."""

    def entity(self, game, card_id, player=1, zone='hand'):
        return next(game.state.entities[i] for i in getattr(game.state.players[player], zone)
            if game.state.entities[i].card_id == card_id)

    def play(self, game, card_id, target=None, player=1):
        entity_id = self.entity(game, card_id, player).id
        game.apply(PlayCard(player, entity_id, target))
        return entity_id

    def choose(self, game, key='continue'):
        choice = game.state.pending_choice
        game.apply(SelectChoice(choice.player_id, choice.id, (key,)))

    def portable(self, game):
        saved = json.loads(json.dumps(game.snapshot()))
        registry = self.registry_factory(self.mode, 'independent-reader')
        restored = Game.from_snapshot(saved, registry)
        self.assertEqual(restored.snapshot(), saved)
        self.assertEqual(game.clone().snapshot(), saved)
        self.assertEqual(replay(build_replay(game), registry).snapshot(), saved)
        for player in (1, 2):
            view = json.dumps(game.for_player(player).observe())
            for key in ('rng_state', 'resolution_frame', 'submitted_cost', 'hand_entry_id'):
                self.assertNotIn('"'+key+'"', view)
        return restored
