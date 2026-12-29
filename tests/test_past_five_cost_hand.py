"""Standard host selection, atomic delivery and source isolation for TIME_040."""
import json
import unittest
from dataclasses import replace
from random import Random

from hs_sim.cards.amber_past_minions import MEMORY_POOL, load_batch
from hs_sim.cards.simple_followup_p89_cards import MEMORY, QUERIES
from hs_sim.engine import EndTurn, Game, PlayCard, PlayerSetup, ResolutionError, Scenario
from hs_sim.engine.assemble_faces import AssembleRecipe
from hs_sim.engine.pools import (
    DiscoverFromPool, GenerateFromPool, generate_from_pool, generation_candidates,
    resolve_candidates, sample_candidates,
)
from hs_sim.engine.registry import UnsupportedDefinitionError
from hs_sim.engine.replay import build_replay, replay
from hs_sim.engine.resolver import Resolution
from hs_sim.local_pool_format import build_cn37_standard_match_format


QUERY = QUERIES[MEMORY]
RECIPE = AssembleRecipe(MEMORY, 'CORE_YOP_034', 'top').card_id
KILL = 'CORE_CS2_024'


class PastFiveCostHandTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fmt = build_cn37_standard_match_format()
        cls.registry = fmt.registry
        cls.context = replace(fmt.context, starting_decks=((), ()))

    def candidates(self, source=MEMORY, *, query=QUERY, context=None):
        return resolve_candidates(self.registry, context or self.context, MEMORY_POOL, query,
                                  source_card_id=source, player_id=1, exclude_source_by_rule=True)

    def game(self, seed=8, player=1, *, assembled=False, full=False):
        own = PlayerSetup('HERO_08', hand=(KILL,) * (10 if full else 1),
                          board=(RECIPE if assembled else MEMORY,), mana=10, max_mana=10)
        other = PlayerSetup('HERO_09')
        players = (own, other) if player == 1 else (other, own)
        return Game.from_scenario(Scenario(players, active_player=player, seed=seed,
                                          generation_context=self.context), self.registry)

    def test_all_five_cost_rows_are_preserved_before_starting_deck_rules(self):
        pool = self.registry.pool(MEMORY_POOL, self.context)
        rows = [entry['record'] for entry in load_batch()['records'] if entry['record']['cost'] == 5]
        self.assertEqual(len(rows), 451)
        self.assertEqual([m.card_id for m in pool.members], [row['id'] for row in rows])
        self.assertTrue(all(m.weight == 1 for m in pool.members))
        candidates = self.candidates()
        self.assertEqual({m.card_id for m in pool.members} - {m.card_id for m in candidates},
                         {'DRG_242', 'OG_096', 'DRG_218'})
        expanded = replace(self.context, starting_decks=(('OG_096', 'DRG_242'), ()))
        self.assertEqual(self.candidates(context=expanded), pool.members)
        self.assertIn('WW_415', {m.card_id for m in candidates})

    def test_native_delivery_both_players_and_original_selection_survive_replay(self):
        for pid in (1, 2):
            game = self.game(player=pid)
            own = game.state.players[pid]
            source = own.board[0]
            rng = Random()
            rng.setstate(game._rng.getstate())
            self.assertEqual(sample_candidates(rng, self.candidates(), 1, replacement=True), ('DRG_069',))
            game.apply(PlayCard(pid, own.hand[0], source))
            state = game.state
            created, = state.players[pid].hand
            self.assertEqual(state.entities[created].card_id, 'DRG_069')
            self.assertEqual(game._rng.getstate(), rng.getstate())
            self.assertTrue(any(e.kind == 'card_added_to_hand' and e.target_id == created
                                and e.source_id == source for e in game.events))
            opponent = game.for_player(3 - pid)
            self.assertNotIn('DRG_069', json.dumps((opponent.observe(), opponent.events())))
        saved = game.snapshot()
        reader = build_cn37_standard_match_format().registry
        self.assertEqual(Game.from_snapshot(saved, reader).snapshot(), saved)
        self.assertEqual(replay(build_replay(game), reader).snapshot(), saved)

    def test_assembled_suffix_keeps_physical_source_and_burns_at_capacity(self):
        for full in (False, True):
            game = self.game(assembled=True, full=full)
            source = game.state.players[1].board[0]
            game.apply(EndTurn(1))
            kind = 'card_burned' if full else 'card_added_to_hand'
            event, = (e for e in game.events if e.kind == kind and e.source_id == source)
            self.assertEqual(game.state.entities[event.target_id].card_id, 'DRG_069')
            self.assertEqual(len(game.state.players[1].hand), 10 if full else 2)

    def test_missing_selection_rolls_back_rng_payment_and_death_even_on_overflow(self):
        self.assertEqual(sample_candidates(Random(0), self.candidates(), 1, replacement=True), ('WW_415',))
        for assembled, full in ((False, False), (True, False), (True, True)):
            game = self.game(seed=0, assembled=assembled, full=full)
            own = game.state.players[1]
            saved = game.snapshot()
            with self.assertRaisesRegex(ResolutionError, 'WW_415'):
                game.apply(EndTurn(1) if assembled else PlayCard(1, own.hand[0], own.board[0]))
            self.assertEqual(game.snapshot(), saved)

    def test_other_sources_queries_and_delivery_types_cannot_use_this_scope(self):
        wrong = AssembleRecipe(MEMORY, 'CORE_YOP_034', 'bottom').card_id
        for source in (None, 'TIME_052', wrong):
            with self.assertRaises(UnsupportedDefinitionError):
                self.candidates(source)
        with self.assertRaises(UnsupportedDefinitionError):
            self.candidates(query=replace(QUERY, min_cost=4))
        game = self.game()
        source_id = game.state.players[1].board[0]
        r = Resolution(game)
        request = GenerateFromPool(1, MEMORY_POOL, QUERY, source_id=source_id)
        before = game._rng.getstate()
        for change in (dict(count=2), dict(destination='deck'), dict(replacement=False)):
            with self.assertRaisesRegex(ResolutionError, 'plain generation'):
                generate_from_pool(r, replace(request, **change))
        with self.assertRaisesRegex(ResolutionError, 'plain generation'):
            generation_candidates(r, DiscoverFromPool(1, MEMORY_POOL, QUERY, source_id=source_id))
        self.assertEqual(game._rng.getstate(), before)
