"""Standard match discoveries must use the active host and complete inventories."""
from dataclasses import replace
import json
import unittest

from hs_sim.engine import CardClass, CardType, Game, Keyword, PlayCard, PlayerSetup, Scenario, SelectChoice
from hs_sim.engine.costs import local_cost
from hs_sim.engine.dark_gift_cards import MINION_POOL_ID
from hs_sim.engine.dark_gifts import public_gifts
from hs_sim.engine.pools import PoolQuery, resolve_candidates
from hs_sim.engine.replay import build_replay, replay
from hs_sim.engine.representative import REWIND_POOL_ID
from hs_sim.local_pool_format import build_cn37_standard_match_format


class StandardMatchDomains(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fmt = build_cn37_standard_match_format()
        cls.registry = fmt.registry
        cls.context = replace(fmt.context, starting_decks=((), ()))

    def game(self, cid):
        game = Game.from_scenario(Scenario((PlayerSetup('HERO_08', hand=(cid,), mana=10, max_mana=10),
                                            PlayerSetup('HERO_06')), seed=31, generation_context=self.context),
                                  self.registry)
        game.apply(PlayCard(1, game.state.players[1].hand[0]))
        self.assertEqual(len(game.state.pending_choice.options), 3)
        return game

    def pick(self, game, option):
        saved = game.snapshot()
        restored = Game.from_snapshot(saved, self.registry)
        command = SelectChoice(1, game.state.pending_choice.id, (option.id,))
        game.apply(command)
        restored.apply(command)
        self.assertEqual(restored.snapshot(), game.snapshot())
        self.assertEqual(replay(build_replay(game), self.registry).snapshot(), game.snapshot())

    def test_gift_discoveries_use_current_minions_and_the_same_gift_context(self):
        for cid in ('EDR_105', 'FIR_900'):
            game = self.game(cid)
            request = game._frame.options[0].effects[0]
            spec = request.batch.spec
            self.assertEqual(spec.pool_id, MINION_POOL_ID)
            self.assertEqual(spec.gift_pool.generation_target, self.context.target_id)
            self.assertEqual(len(spec.gift_pool.members), 10)
            self.assertEqual(self.registry.pool(spec.pool_id, self.context).members,
                             self.registry.pool('constructed.minions', self.context).members)
            public = json.dumps(game.for_player(2).observe(), ensure_ascii=False)
            for item, gift in zip(game.state.pending_choice.options, request.offered_gifts, strict=True):
                card = self.registry.card(item.card_id)
                self.assertEqual(card.kind, CardType.MINION)
                self.assertTrue({CardClass.NEUTRAL, CardClass.MAGE} & set(card.metadata.classes))
                self.assertNotIn(gift.label, public)
                self.assertNotIn(item.card_id, public)
                if cid == 'EDR_105':
                    self.assertEqual(card.cost, 3)
            option = game.state.pending_choice.options[0]
            gift = request.offered_gifts[0]
            self.pick(game, option)
            p = game.state.players[1]
            eid, = p.hand + p.deck
            result = game.state.entities[eid]
            self.assertEqual(result.card_id, option.card_id)
            self.assertEqual(public_gifts(result)[0]['id'], gift.id)
            self.assertEqual(local_cost(result)[0], max(0, self.registry.card(option.card_id).cost +
                                                      gift.cost_delta - (2 if cid == 'FIR_900' else 0)))

    def test_morchie_discovers_only_non_neutral_rewind_cards_from_all_classes(self):
        game = self.game('END_036')
        query = PoolQuery(collectible=True, include_neutral=False, keywords_all=(Keyword.REWIND,))
        candidates = resolve_candidates(self.registry, self.context, REWIND_POOL_ID, query, source_card_id='END_036',
                                        exclude_source_by_rule=True)
        self.assertEqual(candidates, resolve_candidates(self.registry, self.context, 'constructed.cards', query,
                                                        source_card_id='END_036', exclude_source_by_rule=True))
        cards = [self.registry.card(row.card_id) for row in candidates]
        self.assertTrue(any(c.kind == CardType.SPELL for c in cards))
        self.assertTrue(any(c.kind == CardType.MINION for c in cards))
        self.assertTrue(any(CardClass.MAGE not in c.metadata.classes for c in cards))
        for card in cards:
            self.assertIn(Keyword.REWIND, card.keywords)
            self.assertNotIn(CardClass.NEUTRAL, card.metadata.classes)
        for option in game.state.pending_choice.options:
            self.assertIn(option.card_id, [c.id for c in cards])
        option = game.state.pending_choice.options[0]
        self.pick(game, option)
        self.assertEqual(game.state.entities[game.state.players[1].hand[0]].card_id, option.card_id)

    def test_portals_drawn_after_paladin_imbue_use_current_cost_and_standard_dragons(self):
        from hs_sim.engine import UseHeroPower
        from hs_sim.engine.representative import PORTAL_POOL_ID
        for count in (1, 2):
            hand = ('EDR_451',) * count + ('CORE_CS2_023',)
            own = PlayerSetup('HERO_04', hero_power_card_id='HERO_04bp', hand=hand, mana=20, max_mana=20, mana_cap=20)
            game = Game.from_scenario(Scenario((own, PlayerSetup('HERO_06')), seed=21,
                                              generation_context=self.context), self.registry)
            for _ in range(count):
                game.apply(PlayCard(1, game.state.players[1].hand[0]))
            game.apply(UseHeroPower(1, game.state.players[1].hero_power_id))
            p = game.state.players[1]
            self.assertEqual([game.state.entities[i].card_id for i in p.deck], ['EDR_445pt3']*2)
            saved = game.snapshot()
            game.apply(PlayCard(1, p.hand[0]))
            restored = Game.from_snapshot(saved, self.registry)
            restored.apply(PlayCard(1, p.hand[0]))
            self.assertEqual(restored.snapshot(), game.snapshot())
            query = PoolQuery(kinds=(CardType.MINION,), collectible=True, tribes_any=('dragon',),
                              min_cost=count, max_cost=count)
            ids = {m.card_id for m in resolve_candidates(self.registry, self.context, 'constructed.minions', query,
                    source_card_id='EDR_445pt3', exclude_source_by_rule=True, player_id=1)}
            self.assertTrue(ids)
            roots = [r for r in game.state.card_summon_history if r.request.cause.source.card_id == 'EDR_445pt3']
            self.assertEqual(len(roots), 2)
            for root in roots:
                self.assertEqual(root.request.cause.origin, 'spell_cast')
                self.assertEqual(root.request.pool_basis.pool_id, PORTAL_POOL_ID)
                self.assertEqual({m.card_id for m in root.request.materials}, ids)
                self.assertIn(root.request.materials[root.selected].card_id, ids)
            self.assertEqual(replay(build_replay(game), self.registry).snapshot(), game.snapshot())

    def test_lucky_comet_uses_all_standard_combo_minions_before_arming_modifier(self):
        from hs_sim.engine.representative import COMBO_POOL_ID
        game = self.game('GDB_873')
        self.assertFalse(game.state.players[1].combo_modifiers)
        query = PoolQuery(kinds=(CardType.MINION,), collectible=True, keywords_all=(Keyword.COMBO,))
        candidates = resolve_candidates(self.registry, self.context, COMBO_POOL_ID, query,
            source_card_id='GDB_873', exclude_source_by_rule=True, player_id=1)
        self.assertEqual(candidates, resolve_candidates(self.registry, self.context, 'constructed.minions', query,
            source_card_id='GDB_873', exclude_source_by_rule=True, player_id=1))
        self.assertEqual(len(candidates), 10)
        ids = {m.card_id for m in candidates}
        options = game.state.pending_choice.options
        self.assertTrue({o.card_id for o in options} <= ids)
        self.pick(game, options[0])
        self.assertEqual(len(game.state.players[1].combo_modifiers), 1)
        self.assertEqual(game.state.entities[game.state.players[1].hand[0]].card_id, options[0].card_id)
