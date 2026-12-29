"""Actual Shaman offers and both boards of the original Wave cast."""
import json
import unittest
from dataclasses import replace
from random import Random

from hs_sim.cards.past_shaman_nature_source import LEGENDARY_POOL, WAVE, SHAMAN_NATURE_PAST_POOL
from hs_sim.cards.simple_followup_p89_cards import WO, QUERIES
from hs_sim.engine import (CardClass, CardDefinition, CardType, Game, PlayCard, PlayerSetup,
                           ResolutionError, Scenario, SelectChoice, TriggerSpec)
from hs_sim.engine.assemble_faces import AssembleRecipe
from hs_sim.engine.cross_zone import LEGENDARY_BOARD_QUERY
from hs_sim.engine.effects import ChoiceOption, Destroy, RequestChoice
from hs_sim.engine.pools import GenerateFromPool, generate_from_pool, resolve_candidates, sample_candidates
from hs_sim.engine.registry import UnsupportedDefinitionError
from hs_sim.engine.replay import build_replay, replay
from hs_sim.engine.resolver import Resolution
from hs_sim.local_pool_format import build_cn37_standard_match_format


PLAIN = 'Core_CS2_200'
WATCH = 'fixture.wave.wait'


def register_watch(registry):
    def pause(c):
        if c.state.entities[c.event.target_id].controller == c.player_id:
            return ()
        return (RequestChoice(c.player_id, (
            ChoiceOption('continue', 'Continue'),
            ChoiceOption('leave', 'Leave', (Destroy(c.source_id, c.source_id),)),
        ), c.source_id),)
    registry.register_behavior(WATCH, pause)
    registry.register_card(CardDefinition(WATCH, WATCH, CardType.MINION, health=5,
                                          triggers=(TriggerSpec('transformed', WATCH),)))
    return registry


class PastShamanNatureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fmt = build_cn37_standard_match_format()
        cls.registry = fmt.registry
        cls.context = replace(fmt.context, starting_decks=((), ()))

    def game(self, hand=(WAVE,), board=(PLAIN,), enemy=(PLAIN,), *, seed=0, player=1, registry=None):
        own = PlayerSetup('HERO_02', hand=hand, board=board, mana=8, max_mana=10)
        other = PlayerSetup('HERO_09', board=enemy)
        players = (own, other) if player == 1 else (other, own)
        return Game.from_scenario(Scenario(players, seed=seed, active_player=player,
                                          generation_context=self.context), registry or self.registry)

    def cast(self, game):
        state = game.state
        player = state.active_player
        game.apply(PlayCard(player, state.players[player].hand[0]))

    def test_scoped_membership_preserves_missing_results_and_other_classes(self):
        reg = self.registry
        self.assertEqual(len(reg.pool(SHAMAN_NATURE_PAST_POOL, self.context).members), 71)
        self.assertEqual(len(reg.pool(LEGENDARY_POOL, self.context).members), 732)
        rows = resolve_candidates(reg, self.context, LEGENDARY_POOL, LEGENDARY_BOARD_QUERY,
                                  player_id=1, source_card_id=WAVE)
        self.assertEqual(len(rows), 696)
        self.assertIn('VAC_336', {row.card_id for row in rows})
        self.assertTrue(all(row.weight == 1 for row in rows))
        self.assertEqual(sample_candidates(Random(3), rows, 2, replacement=True), ('EX1_614', 'VAC_336'))
        with self.assertRaises(UnsupportedDefinitionError):
            resolve_candidates(reg, self.context, SHAMAN_NATURE_PAST_POOL, QUERIES[WO],
                               source_card_id=WO, current_class=CardClass.DRUID)
        with self.assertRaises(UnsupportedDefinitionError):
            resolve_candidates(reg, self.context, LEGENDARY_POOL, LEGENDARY_BOARD_QUERY, source_card_id=WO)
        game = self.game()
        with self.assertRaisesRegex(ResolutionError, 'cannot deliver'):
            generate_from_pool(Resolution(game), GenerateFromPool(
                1, LEGENDARY_POOL, LEGENDARY_BOARD_QUERY, source_id=game.state.players[1].hand[0]))

    def test_native_and_assembled_wo_discover_the_same_spell(self):
        for source in (WO, AssembleRecipe(WO, WO, 'bottom').card_id):
            game = self.game(('CORE_EX1_169',), (source,), seed=48)
            self.cast(game)
            choice = game.state.pending_choice
            self.assertEqual([o.card_id for o in choice.options], ['YOP_023', WAVE, 'DAL_071'])
            self.assertEqual(choice.source_id, game.state.players[1].board[0])
            self.assertNotIn(WAVE, json.dumps(game.for_player(2).observe()))
            game.apply(SelectChoice(1, choice.id, (choice.options[1].id,)))
            self.assertEqual(game.state.entities[game.state.players[1].hand[0]].card_id, WAVE)
            self.assertNotIn(WAVE, json.dumps(game.for_player(2).observe()))

    def test_wave_transforms_existing_entities_on_both_sides_in_caster_order(self):
        for pid in (1, 2):
            game = self.game(player=pid)
            ids = [game.state.players[p].board[0] for p in (pid, 3 - pid)]
            self.cast(game)
            state = game.state
            self.assertEqual(state.players[pid].mana, 3)
            self.assertEqual([state.entities[e].card_id for e in ids], ['OG_123', 'REV_921'])
            self.assertEqual([e.target_id for e in game.events if e.kind == 'transformed'], ids)
            self.assertFalse(state.battlecry_history)
            self.assertFalse(state.death_history)
        saved = game.snapshot()
        self.assertEqual(Game.from_snapshot(saved, self.registry).snapshot(), saved)
        self.assertEqual(replay(build_replay(game), self.registry).snapshot(), saved)

    def test_second_result_missing_restores_first_target_rng_and_mana(self):
        game = self.game(seed=3)
        before = game.snapshot()
        with self.assertRaisesRegex(ResolutionError, 'VAC_336'):
            self.cast(game)
        self.assertEqual(game.snapshot(), before)

    def test_empty_board_consumes_no_random_draw(self):
        game = self.game(board=(), enemy=())
        rng = game._rng.getstate()
        self.cast(game)
        self.assertEqual(game._rng.getstate(), rng)
        self.assertEqual(game.state.players[1].mana, 3)

    def test_unplayed_source_cannot_supply_a_transformation(self):
        from hs_sim.engine.cross_zone import TransformPoolTarget, transform_pool_target
        from hs_sim.engine.pools import GenerationPolicy
        from hs_sim.engine.sacrifice import MinionReference
        game = self.game()
        state = game.state
        target = state.entities[state.players[2].board[0]]
        effect = TransformPoolTarget(MinionReference.capture(target), LEGENDARY_POOL,
                                     LEGENDARY_BOARD_QUERY, GenerationPolicy(), 1,
                                     source_card_id=WAVE, source_id=state.players[1].hand[0])
        before = game.snapshot()
        with self.assertRaisesRegex(ResolutionError, 'original spell cast'):
            transform_pool_target(Resolution(game), effect)
        self.assertEqual(game.snapshot(), before)

    def test_wait_restores_remaining_enemy_target_and_ignores_departed_minion(self):
        registry = register_watch(build_cn37_standard_match_format().registry)
        game = self.game(enemy=(WATCH,), registry=registry)
        self.cast(game)
        state = game.state
        self.assertEqual(state.entities[state.players[1].board[0]].card_id, 'OG_123')
        target = state.players[2].board[0]
        self.assertEqual(state.entities[target].card_id, WATCH)
        saved = game.snapshot()
        resumed = Game.from_snapshot(saved, registry)
        choice = state.pending_choice
        self.assertEqual(choice.player_id, 2)
        resumed.apply(SelectChoice(2, choice.id, ('continue',)))
        self.assertEqual(resumed.state.entities[target].card_id, 'REV_921')
        before = game._rng.getstate()
        game.apply(SelectChoice(2, choice.id, ('leave',)))
        self.assertEqual(game._rng.getstate(), before)
        self.assertFalse(game.state.players[2].board)
