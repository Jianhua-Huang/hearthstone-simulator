"""Generated Choose One roots stay separate from the Standard deck list."""
from dataclasses import replace
import hashlib
import json
import unittest

from hs_sim.cards.past_choice_source import SOURCE
from hs_sim.cards.simple_followup_p89_cards import REALITY, REALITY_POOL, QUERIES
from hs_sim.engine import (CardType, Game, IllegalAction, Keyword, PlayCard, PlayerSetup, Scenario, SelectChoice,
                           UseHandAction, UseHeroPower)
from hs_sim.engine.costs import local_cost
from hs_sim.engine.effects import Destroy, Silence
from hs_sim.engine.model import CardDefinition
from hs_sim.engine.pools import PoolCard, PoolQuery, resolve_candidates
from hs_sim.engine.registry import UnsupportedDefinitionError
from hs_sim.engine.replay import build_replay, replay
from hs_sim.local_pool_format import build_cn37_standard_match_format


class PastChoices(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fmt = build_cn37_standard_match_format()
        cls.registry = fmt.registry
        from hs_sim.engine.effects import AddToHand
        from hs_sim.engine.model import ChooseBranchSelection
        for suffix in ('a', 'b'):
            name = 'fixture.preset.' + suffix
            selection = ChooseBranchSelection('ICC_047', 'ICC_047' + suffix)
            cls.registry.register_behavior(name, lambda c, choice=selection: (
                AddToHand(c.player_id, 'ICC_047', c.source_id, choose_branch=choice),))
            cls.registry.register_card(CardDefinition(name, name, CardType.SPELL, on_play=name))
        for name, body in (('fixture.kill', lambda c: (Destroy(c.target_id, c.source_id),)),
                           ('fixture.silence', lambda c: (Silence(c.target_id),))):
            cls.registry.register_behavior(name, body)
            cls.registry.register_card(CardDefinition(name, name, CardType.SPELL, on_play=name, requires_target=True))
        cls.context = replace(fmt.context, starting_decks=((), ()))
        cls.data = json.loads(SOURCE.read_bytes())
        cls.rows = {x['id']: x for x in cls.data['roots'] + cls.data['related']}

    def game(self, hand, board=(), deck=(), enemy=None, mana=10, power=None):
        own = PlayerSetup('HERO_06', hand=hand, board=board, deck=deck, max_mana=mana, mana=mana,
                          hero_power_card_id=power)
        return Game.from_scenario(Scenario((own, enemy or PlayerSetup('HERO_08')),
                                          seed=8, generation_context=self.context), self.registry)

    def play(self, game, option, target=None):
        eid = game.state.players[1].hand[0]
        game.apply(PlayCard(1, eid, target, branch_id=option))
        return game.state.entities[eid]

    def portable(self, game):
        saved = game.snapshot()
        self.assertEqual(Game.from_snapshot(saved, self.registry).snapshot(), saved)
        self.assertEqual(replay(build_replay(game), self.registry).snapshot(), saved)

    def test_reference_matches_original_including_all_eligible_roots(self):
        raw = (SOURCE.parents[1] / 'reference/card-integration-20261014' / self.data['source_file']).read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), self.data['sha256'])
        data = json.loads(raw)
        rows = {x['id']: x for x in (data if isinstance(data, list) else data['cards'])}
        sets = json.loads((SOURCE.parent / 'amber-past-minions-reference-v1.json').read_bytes())['past_set_ids']
        self.assertEqual(sorted(sets), self.data['past_set_ids'])
        eligible = sorted(k for k, x in rows.items() if x['collectible'] and x['card_set_id'] in sets
                          and x['tags'].get('CHOOSE_ONE') == 1)
        self.assertEqual(len(eligible), 61)
        self.assertEqual(self.data['roots'], [rows[i] for i in eligible])
        self.assertEqual(self.data['source'], rows['TIME_707'])
        for row in self.data['related']:
            self.assertFalse(row['collectible'])
            self.assertEqual(row, rows[row['id']])

    def test_transforms_keep_entity_and_pay_once_including_combined(self):
        for root, forms in (
            ('AT_042', ('AT_042t', 'AT_042t2', 'OG_044c')),
            ('BRM_010', ('BRM_010t', 'BRM_010t2', 'OG_044b')),
            ('EX1_165', ('EX1_165t1', 'EX1_165t2', 'OG_044a')),
            ('GIL_188', ('GIL_188t', 'GIL_188t2', 'GIL_188t3')),
            ('ICC_051', ('ICC_051t', 'ICC_051t2', 'ICC_051t3')),
            ('UNG_101', ('UNG_101t', 'UNG_101t2', 'UNG_101t3')),
            ('TRL_343', ('TRL_343at2', 'TRL_343bt2', 'TRL_343ct2', 'TRL_343dt2', 'TRL_343et1')),
        ):
            self.assertEqual(self.registry.pool_card(root), PoolCard.from_definition(self.registry.card(root)))
            options = ('at1', 'bt1', 'ct1', 'dt1') if root == 'TRL_343' else ('a', 'b')
            for suffix, form in zip((*options, ':combined'), forms, strict=True):
                with self.subTest(form=form):
                    game = self.game((root,), board=('OG_044',) if suffix == ':combined' else ())
                    e = self.play(game, root + suffix)
                    row = self.rows[form]
                    self.assertEqual((e.card_id, e.attack, e.health), (form, row['attack'], row['health']))
                    self.assertEqual(set(e.keywords), {k for k in Keyword if row['tags'].get(k.name) == 1})
                    self.assertEqual(self.registry.card(form).spell_damage, row['tags'].get('SPELLPOWER', 0))
                    self.assertEqual(game.state.players[1].board[-1], e.id)
                    self.assertEqual(game.state.players[1].mana, 10 - self.rows[root]['cost'])
                    self.assertEqual(len(game.state.play_history), 1)
        self.portable(game)

    def test_secret_choice_indistinguishable_until_death(self):
        views = []
        for suffix, stats in (('a', (4, 7)), ('b', (2, 2)), (':combined', (4, 4))):
            board = ('BRM_010t2',) + (('OG_044',) if suffix == ':combined' else ())
            game = self.game(('ICC_047', 'fixture.kill'), board, enemy=PlayerSetup('HERO_08', board=('BRM_010t2',)))
            spider = self.play(game, 'ICC_047' + suffix)
            private = game.for_player(1).observe()['observation']['players'][0]['board'][-1]
            self.assertEqual(private['deathrattle_branch'], 'ICC_047' + suffix)
            if suffix != ':combined':
                views.append((game.for_player(2).observe(), game.player_events(2)))
            self.portable(game)
            self.play(game, None, spider.id)
            for pid in (1, 2):
                target = game.state.entities[game.state.players[pid].board[0]]
                self.assertEqual((target.attack, target.health), stats)
            self.portable(game)
        self.assertEqual(views[0], views[1])

    def test_physical_preselection_does_not_reveal_secret_deathrattle(self):
        for suffix in ('a', 'b'):
            game = self.game(('fixture.preset.' + suffix, 'fixture.silence'))
            self.play(game, None)
            branch = 'ICC_047' + suffix
            spider_id = game.state.players[1].hand[-1]
            game.apply(PlayCard(1, spider_id, branch_id=branch))
            own = game.for_player(1).observe()['observation']['players'][0]['board'][0]
            other = game.for_player(2).observe()['observation']['players'][0]['board'][0]
            self.assertEqual(own['deathrattle_branch'], branch)
            self.assertEqual(own['choose_selection']['branch'], branch)
            self.assertIsNone(other.get('choose_selection'))
            self.assertNotIn('deathrattle_branch', other)
            self.portable(game)
            self.play(game, None, spider_id)
            other = game.for_player(2).observe()['observation']['players'][0]['board'][0]
            self.assertIsNone(other.get('choose_selection'))
            self.assertNotIn('deathrattle_branch', other)
            self.portable(game)

    def test_silencing_spider_removes_private_choice_and_deathrattle(self):
        game = self.game(('ICC_047', 'fixture.silence', 'fixture.kill'), ('BRM_010t2',))
        spider = self.play(game, 'ICC_047b')
        self.play(game, None, spider.id)
        private = game.for_player(1).observe()['observation']['players'][0]['board'][-1]
        self.assertFalse(private['has_deathrattle'])
        self.assertNotIn('deathrattle_branch', private)
        self.play(game, None, spider.id)
        self.assertEqual(self.board(game)[0].health, 5)

    def test_full_historical_pool_is_restricted_to_parallel_realities(self):
        candidates = resolve_candidates(self.registry, self.context, REALITY_POOL, QUERIES[REALITY],
                                        source_card_id=REALITY, exclude_source_by_rule=True)
        self.assertEqual([m.card_id for m in candidates], [row['id'] for row in self.data['roots']])
        for member in candidates:
            card = self.registry.card(member.card_id)
            self.assertTrue(card.hand_playable and card.choose_one and not card.choice_only)
        for source, query in (('TIME_040', QUERIES[REALITY]), (REALITY, PoolQuery())):
            with self.assertRaises(UnsupportedDefinitionError):
                resolve_candidates(self.registry, self.context, REALITY_POOL, query,
                                   source_card_id=source, exclude_source_by_rule=True)

    def test_real_replacement_both_zones_costs_and_private_observation(self):
        game = self.game((REALITY,) + ('AT_042',) * 9, deck=('BRM_010',) * 26)
        old = set(game.state.players[1].hand[1:] + game.state.players[1].deck)
        self.play(game, None)
        p = game.state.players[1]
        self.assertEqual((p.mana, len(p.hand), len(p.deck)), (8, 9, 26))
        self.assertFalse(old & set(p.hand + p.deck))
        public = json.dumps(game.for_player(2).observe()) + json.dumps(game.player_events(2))
        for i in p.hand + p.deck:
            e = game.state.entities[i]
            card = self.registry.card(e.card_id)
            self.assertTrue(card.choose_one)
            self.assertEqual(local_cost(e)[0], max(0, card.cost - 1))
            self.assertNotIn(e.card_id, public)
        self.portable(game)

    def test_tauren_grows_other_minions_and_ancient_transforms_only_own_treants(self):
        game = self.game(('BOT_422',), ('OG_044',))
        self.play(game, 'BOT_422:combined')
        self.assertEqual([(e.attack, e.health) for e in self.board(game)],
                         [(4, 7), (3, 4), (3, 3), (3, 3)])
        game = self.game(('TTN_926',), ('OG_044', 'DMF_061t2', 'BRM_010'),
                         enemy=PlayerSetup('HERO_08', board=('GIL_663t',)))
        original = game.state.players[1].board[1]
        self.play(game, 'TTN_926:combined')
        self.assertEqual(game.state.entities[original].card_id, 'TTN_903t4')
        self.assertEqual(game.state.entities[game.state.players[2].board[0]].card_id, 'GIL_663t')
        self.assertEqual([m.card_id for m in self.board(game) if Keyword.TAUNT in m.keywords], ['TTN_903t4'] * 4)
        self.portable(game)

    def test_malfurion_hand_play_replaces_hero_power_and_retains_choice(self):
        for option, token, marker, attack, armor in (('a', 'ICC_832t4', Keyword.TAUNT, 0, 8),
                                                      ('b', 'ICC_832t3', Keyword.POISONOUS, 3, 5)):
            game = self.game(('ICC_832',), power='HERO_06bp')
            previous_power = game.state.players[1].hero_power_id
            hero = self.play(game, 'ICC_832' + option)
            p = game.state.players[1]
            self.assertEqual((hero.id, hero.armor, p.mana), (p.hero_id, 5, 3))
            self.assertNotEqual(p.hero_power_id, previous_power)
            self.assertEqual(game.state.entities[p.hero_power_id].card_id, 'ICC_832p')
            self.assertEqual([(m.card_id, marker in m.keywords) for m in self.board(game)], [(token, True)] * 2)
            game.apply(UseHeroPower(1, p.hero_power_id, branch_id='ICC_832p' + option))
            hero = game.state.entities[hero.id]
            self.assertEqual((hero.attack, hero.armor, game.state.players[1].mana), (attack, armor, 1))
            self.portable(game)

    def test_hero_combined_can_play_at_capacity_and_power_is_independent(self):
        from hs_sim.engine.discovery import combined_creation_selection
        from hs_sim.engine.choose_branch_state import validate_selection_for_card
        card = self.registry.card('ICC_832')
        selection = combined_creation_selection(card)
        self.assertEqual(selection.origins, ('hand',))
        with self.assertRaises(ValueError):
            validate_selection_for_card(card, replace(selection, origins=('cast_effect',)))
        game = self.game(('ICC_832',), ('OG_044', 'AT_042', 'AT_042'), power='HERO_06bp')
        hero = self.play(game, 'ICC_832:combined')
        self.assertEqual([e.card_id for e in self.board(game)[3:]], ['ICC_832t3'] * 2 + ['ICC_832t4'] * 2)
        power = game.state.players[1].hero_power_id
        game.apply(UseHeroPower(1, power, branch_id='ICC_832p:combined'))
        hero = game.state.entities[hero.id]
        self.assertEqual((hero.attack, hero.armor), (3, 8))
        self.portable(game)
        game = self.game(('ICC_832',), ('AT_042',) * 7)
        self.play(game, 'ICC_832b')
        self.assertEqual(len(self.board(game)), 7)
        self.assertEqual(game.state.entities[game.state.players[1].hero_id].card_id, 'ICC_832')

    def test_illegal_combination_is_atomic(self):
        game = self.game(('TRL_343',))
        saved = game.snapshot()
        with self.assertRaises(IllegalAction):
            self.play(game, 'TRL_343:combined')
        self.assertEqual(saved, game.snapshot())

    def board(self, game):
        return [game.state.entities[i] for i in game.state.players[1].board]

    def test_existing_payloads_preserve_printings_and_choice_ids(self):
        game = self.game(('EX1_160', 'OG_047'), board=('OG_044',))
        self.play(game, 'EX1_160:combined')
        cat = self.board(game)[-1]
        self.assertEqual((cat.card_id, cat.attack, cat.health), ('EX1_160t', 4, 3))
        self.play(game, 'OG_047:combined')
        hero = game.state.entities[game.state.players[1].hero_id]
        self.assertEqual((hero.attack, hero.armor), (4, 8))
        self.portable(game)
        game = self.game(('EX1_160',))
        self.play(game, 'EX1_160a')
        self.assertEqual(self.board(game)[0].attack, 3)

    def test_idol_combined_discover_resumes_twice(self):
        game = self.game(('LOE_115',), board=('OG_044',))
        self.play(game, 'LOE_115:combined')
        for kind in (CardType.MINION, CardType.SPELL):
            choice = game.state.pending_choice
            self.assertEqual(len(choice.options), 3)
            self.assertEqual({self.registry.card(o.card_id).kind for o in choice.options}, {kind})
            self.portable(game)
            game.apply(SelectChoice(1, choice.id, (choice.options[0].id,)))
        self.assertIsNone(game.state.pending_choice)
        self.assertEqual(len(game.state.players[1].hand), 2)

    def test_mire_keeper_printings_give_empty_crystal_and_slime(self):
        for root in ('OG_202', 'WON_302'):
            game = self.game((root,), board=('OG_044',), mana=5)
            self.play(game, root + ':combined')
            p = game.state.players[1]
            self.assertEqual((p.max_mana, p.mana), (6, 1))
            self.assertEqual(self.board(game)[-1].card_id, 'OG_202c')

    def test_grove_tender_full_crystals_and_real_draws(self):
        game = self.game(('GVG_032',), ('OG_044',), ('AT_042',),
                         PlayerSetup('HERO_08', deck=('EX1_165',), mana=1, max_mana=1), mana=5)
        self.play(game, 'GVG_032:combined')
        for pid, maximum, mana, card in ((1, 6, 3, 'AT_042'), (2, 2, 2, 'EX1_165')):
            p = game.state.players[pid]
            self.assertEqual((p.max_mana, p.mana), (maximum, mana))
            self.assertEqual(game.state.entities[p.hand[0]].card_id, card)

    def test_cost_extremes_recheck_physical_deck(self):
        game = self.game(('AV_295',), ('OG_044',), ('GIL_188', 'AV_295', 'NEW1_008'))
        old = list(game.state.players[1].deck)
        self.play(game, 'AV_295:combined')
        self.assertEqual(game.state.players[1].hand, old[1:])
        self.assertEqual(game.state.players[1].deck, old[:1])

    def test_surger_copies_already_buffed_body_and_bear_keeps_taunt(self):
        game = self.game(('ULD_292', 'GVG_030'), ('OG_044',))
        self.play(game, 'ULD_292:combined')
        self.assertEqual([(m.attack, m.health, Keyword.RUSH in m.keywords)
                          for m in self.board(game)[1:]], [(5, 5, True)] * 2)
        bear = self.play(game, 'GVG_030:combined')
        self.assertEqual((bear.attack, bear.health, Keyword.TAUNT in bear.keywords), (3, 3, True))
        self.portable(game)

    def test_beetles_obey_board_capacity_armor_still_applies(self):
        game = self.game(('RLK_654',), ('OG_044',) + ('AT_042',) * 5)
        self.play(game, 'RLK_654:combined')
        self.assertEqual(len(self.board(game)), 7)
        beetle = self.board(game)[-1]
        self.assertEqual((beetle.card_id, beetle.attack, beetle.health), ('RLK_654t', 3, 3))
        self.assertIn(Keyword.TAUNT, beetle.keywords)
        self.assertEqual(game.state.entities[game.state.players[1].hero_id].armor, 12)

    def test_refresh_then_use_free_power_once(self):
        game = self.game(('JAM_026',), ('OG_044',), power='HERO_06bp')
        power = game.state.players[1].hero_power_id
        game.apply(UseHeroPower(1, power))
        self.play(game, 'JAM_026:combined')
        game.apply(UseHeroPower(1, power))
        self.assertEqual(game.state.players[1].mana, 6)
        self.assertEqual(game.state.entities[game.state.players[1].hero_id].armor, 2)
        self.portable(game)

    def test_fan_friendly_only_and_lawyer_silences_before_immunity(self):
        game = self.game(('JAM_027', 'MAW_025'), ('OG_044', 'EX1_165t2'),
                         enemy=PlayerSetup('HERO_08', board=('BRM_010',)))
        target = self.board(game)[1].id
        with self.assertRaises(IllegalAction):
            self.play(game, 'JAM_027:combined', game.state.players[2].board[0])
        self.play(game, 'JAM_027:combined', target)
        e = game.state.entities[target]
        self.assertEqual((e.attack, e.health), (6, 11))
        self.assertTrue({Keyword.RUSH, Keyword.LIFESTEAL} <= set(e.keywords))
        self.play(game, 'MAW_025:combined', target)
        e = game.state.entities[target]
        self.assertEqual((e.attack, e.health, set(e.keywords)), (4, 9, {Keyword.IMMUNE}))

    def test_keeper_silences_before_damage_and_knowledge_heals(self):
        shield = 'CORE_NEW1_010'
        game = self.game(('EX1_166',), ('OG_044', shield))
        target = self.board(game)[1]
        self.play(game, 'EX1_166:combined', target.id)
        e = game.state.entities[target.id]
        self.assertEqual(e.health, self.registry.card(shield).health - 2)
        self.assertNotIn(Keyword.DIVINE_SHIELD, e.keywords)
        game = self.game(('EX1_166', 'NEW1_008'), deck=('AT_042', 'BRM_010'))
        hero = game.state.players[1].hero_id
        self.play(game, 'EX1_166a', hero)
        self.assertEqual(game.state.entities[hero].health, 28)
        game = self.game(('NEW1_008',), ('OG_044',))
        hero = game.state.players[1].hero_id
        self.play(game, 'NEW1_008:combined', hero)
        self.assertEqual(game.state.entities[hero].health, 30)
        self.assertEqual(game.state.players[1].fatigue, 2)

    def hand(self, game):
        return [game.state.entities[i].card_id for i in game.state.players[1].hand]

    def test_guardian_forge_replaces_downsides_but_unforged_both_pays_both(self):
        game = self.game(('DEEP_027', 'AT_042', 'AV_295'), ('OG_044',))
        self.play(game, 'DEEP_027:combined')
        self.assertEqual(game.state.players[1].max_mana, 9)
        self.assertEqual(self.hand(game), [])
        game = self.game(('DEEP_027', 'AT_042', 'AV_295'), ('OG_044',))
        eid = game.state.players[1].hand[0]
        game.apply(UseHandAction(1, eid, 'forge'))
        self.assertEqual(game.state.entities[eid].card_id, 'DEEP_027t')
        guardian = self.play(game, None)
        self.assertIn(Keyword.TAUNT, guardian.keywords)
        self.assertEqual(self.hand(game), ['AT_042', 'AV_295'])
        self.assertEqual((game.state.players[1].mana, game.state.players[1].max_mana), (4, 10))
        self.portable(game)

    def test_corrupted_arborist_no_longer_needs_branch(self):
        game = self.game(('OG_202', 'DMF_061'), deck=('AT_042',))
        self.play(game, 'OG_202a')
        self.assertEqual(self.hand(game), ['DMF_061t'])
        self.play(game, None)
        self.assertEqual(self.hand(game), ['AT_042'])
        self.assertEqual(self.board(game)[-1].card_id, 'DMF_061t2')
        game = self.game(('DMF_061',), deck=('AT_042',))
        self.play(game, 'DMF_061a')
        self.assertEqual(self.hand(game), ['AT_042'])
        self.assertEqual(len(self.board(game)), 1)

    def test_mini_has_its_own_choice_and_no_second_mini(self):
        game = self.game(('TOY_801',), deck=('AT_042', 'AV_295'))
        dragon = self.play(game, 'TOY_801b')
        self.assertTrue(any(a.kind == 'spell_damage' and a.spell_damage == 1 for a in dragon.abilities))
        self.assertEqual(self.hand(game), ['TOY_801t'])
        mini = self.play(game, 'TOY_801a')
        self.assertEqual((mini.attack, mini.health), (1, 1))
        self.assertEqual(self.hand(game), ['AV_295'])
        self.assertEqual(game.state.players[1].mana, 5)
        self.portable(game)

    def test_twinspell_can_choose_other_branch_on_second_cast(self):
        game = self.game(('YOD_001',), deck=('BRM_010',))
        self.play(game, 'YOD_001c')
        self.assertEqual(self.board(game)[0].card_id, 'YOD_001t')
        self.assertEqual(self.hand(game), ['YOD_001ts'])
        self.play(game, 'YOD_001b')
        self.assertEqual(self.hand(game), ['BRM_010'])
        self.assertEqual([cast.card_id for cast in game.state.cast_history], ['YOD_001', 'YOD_001ts'])
        self.portable(game)

    def test_forbidden_fruit_single_debit_drives_both_rewards(self):
        for option, attack, armor in (('a', 6, 0), ('b', 0, 12), (':combined', 6, 12)):
            game = self.game(('YOG_529',), ('OG_044',) if option == ':combined' else (), mana=6)
            self.play(game, 'YOG_529' + option)
            p = game.state.players[1]
            hero = game.state.entities[p.hero_id]
            self.assertEqual((p.mana, hero.attack, hero.armor), (0, attack, armor))
        self.portable(game)

    def test_jade_summons_and_shuffles_three_real_cards(self):
        game = self.game(('CFM_602', 'CFM_602'), ('OG_044',))
        self.play(game, 'CFM_602:combined')
        self.play(game, 'CFM_602:combined')
        self.assertEqual([e.attack for e in self.board(game)[1:]], [1, 2])
        deck = game.state.players[1].deck
        self.assertEqual(len(set(deck)), 6)
        self.assertEqual({game.state.entities[i].card_id for i in deck}, {'CFM_602'})
        self.portable(game)

    def test_dragon_tales_keeps_cost_boundary_and_private_hand(self):
        game = self.game(('WW_821',), ('OG_044',))
        self.play(game, 'WW_821:combined')
        cards = [self.registry.card(cid) for cid in self.hand(game)]
        self.assertEqual([e.cost <= 5 for e in cards], [True, True, False, False])
        for e in cards:
            self.assertTrue(set(e.metadata.tribes) & {'dragon', 'all'})
            self.assertNotIn(e.id, json.dumps(game.for_player(2).observe()))
        self.portable(game)
