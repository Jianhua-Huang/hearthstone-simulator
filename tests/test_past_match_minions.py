"""Playable and generated faces reached by the standard match host."""
from dataclasses import replace
import json
import unittest

from hs_sim.engine import (Attack, CardClass, CardDefinition, CardType, Game, Keyword, PlayCard,
                           PlayerSetup, Scenario, SelectChoice, SnapshotError, UseHeroPower)
from hs_sim.engine.effects import CopyMinion, Destroy, ReturnToHand, Silence, Summon
from hs_sim.engine.pools import PoolCard
from hs_sim.engine.replay import build_replay, replay
from hs_sim.local_pool_format import build_cn37_standard_match_format
from hs_sim.cards.past_match_minions import VELAROK, DRAGON


class PastMatchMinions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fmt = build_cn37_standard_match_format()
        cls.fmt = fmt
        cls.registry = fmt.registry
        for name, body in (
            ('fixture.copy', lambda c: (CopyMinion(c.target_id, c.player_id),)),
            ('fixture.kill', lambda c: (Destroy(c.target_id, c.source_id),)),
            ('fixture.silence', lambda c: (Silence(c.target_id),)),
            ('fixture.bounce', lambda c: (ReturnToHand(c.target_id),)),
            ('fixture.enemy', lambda c: (Summon(3-c.player_id, 'BAR_535'),)),
            ('fixture.own', lambda c: (Summon(c.player_id, 'BAR_535'),)),
        ):
            cls.registry.register_behavior(name, body)
            cls.registry.register_card(CardDefinition(name, name, CardType.SPELL, on_play=name, requires_target=True))
        cls.context = replace(fmt.context, starting_decks=((), ()))

    def game(self, hand=(), *, board=(), mana=10, weapon=None, enemy=None, hero='HERO_03', deck=()):
        own = PlayerSetup(hero, hand=hand, board=board, deck=deck, max_mana=mana, mana=mana, weapon_card_id=weapon)
        return Game.from_scenario(Scenario((own, enemy or PlayerSetup('HERO_08')),
                                          seed=8, generation_context=self.context), self.registry)

    def play(self, game, index=0, target=None):
        game.apply(PlayCard(1, game.state.players[1].hand[index], target))

    def portable(self, game):
        saved = game.snapshot()
        self.assertEqual(Game.from_snapshot(saved, self.registry).snapshot(), saved)
        self.assertEqual(replay(build_replay(game), self.registry).snapshot(), saved)

    def test_active_minion_metadata_matches_existing_independent_inventory(self):
        for cid in ('BAR_061', 'JAM_029', VELAROK, 'CFM_039', 'ETC_107', 'ONY_020', 'OG_026',
                    'TOY_606', 'ICC_911', 'WW_402', 'YOD_008', 'UNG_027', 'DRG_312', 'TRL_531',
                    'TOY_882', 'OG_152', 'WW_397', 'BAR_535'):
            row = self.registry.pool_card(cid)
            expected = PoolCard.from_definition(self.registry.card(cid))
            if cid == 'CFM_039':
                self.assertEqual(expected.attack, 0)
                expected = replace(expected, attack=None)
            self.assertEqual(row, expected)
        self.assertFalse(self.registry.card(DRAGON).metadata.collectible)

    def test_named_summons_use_real_battlecry_or_death_position(self):
        game = self.game(('DRG_312', 'fixture.kill'), board=('BAR_535', 'TRL_531', 'OG_152'))
        first, center, last = game.state.players[1].board
        self.play(game)
        self.play(game, target=center)
        board = [game.state.entities[i] for i in game.state.players[1].board]
        self.assertEqual([e.card_id for e in board], ['BAR_535', 'TRL_531t', 'OG_152', 'DRG_312', 'DRG_311t'])
        self.assertEqual((board[0].id, board[2].id), (first, last))
        self.assertIn(Keyword.WINDFURY, board[2].keywords)
        self.assertEqual((board[1].attack, board[1].health, board[-1].attack, board[-1].health), (3, 2, 2, 2))
        self.portable(game)

    def test_bayfin_only_silences_then_destroys_opposing_entries_during_own_turn(self):
        game = self.game(('fixture.enemy', 'fixture.own'), board=('VAC_531',),
                         enemy=PlayerSetup('HERO_08', board=('VAC_531',)))
        self.play(game, target=game.state.players[1].hero_id)
        enemy = game.state.players[2]
        self.assertEqual(len(enemy.board), 1)
        self.assertEqual(game.state.entities[enemy.graveyard[-1]].card_id, 'BAR_535')
        self.assertEqual(game.state.entities[enemy.hero_id].armor, 0)
        self.play(game, target=game.state.players[1].hero_id)
        self.assertEqual(len(game.state.players[1].board), 2)
        self.portable(game)

    def test_generated_prince_has_no_retroactive_opening(self):
        game = self.game(('KAR_096',), deck=('BAR_535',))
        self.play(game)
        self.assertEqual(len(game.state.players[1].deck), 1)

    def test_prince_only_in_explicit_opening_fixture_after_mulligan(self):
        from hs_sim.engine import DeckSpec
        from hs_sim.engine.model import Rarity
        from test_launch_candidate_format import fillers
        self.assertNotIn('KAR_096', self.fmt.policy.allowed_card_ids)
        policy = replace(self.fmt.policy, allowed_card_ids=(*self.fmt.policy.allowed_card_ids, 'KAR_096'))
        power = self.registry.card('HERO_03').initial_hero_power
        first = DeckSpec('HERO_03', power, CardClass.ROGUE, ('KAR_096', *fillers(self.fmt, 29)))
        other = replace(first, cards=fillers(self.fmt, 30))
        game = replace(self.fmt, policy=policy).new_game((first, other), seed=128, first_player=1)
        self.assertEqual(len(game.state.players[1].deck), 27)
        while game.state.pending_choice is not None:
            choice = game.state.pending_choice
            game.apply(SelectChoice(choice.player_id, choice.id, ()))
        p = game.state.players[1]
        cards = [self.registry.card(game.state.entities[i].card_id) for i in (*p.deck, *p.hand)
                 if game.state.entities[i].card_id not in first.cards]
        self.assertEqual(len(cards), 5)
        self.assertEqual(len({c.id for c in cards}), 5)
        for card in cards:
            self.assertEqual((card.kind, card.metadata.rarity), (CardType.MINION, Rarity.LEGENDARY))
            self.assertTrue({CardClass.ROGUE, CardClass.NEUTRAL} & set(card.metadata.classes))
        self.portable(game)

    def test_decorator_draws_two_original_cards_by_distinct_predicates(self):
        game = self.game(('TOY_882',), deck=('END_011', 'BAR_535', 'CORE_NEW1_010', 'CORE_CS2_029'))
        old = tuple(game.state.players[1].deck)
        self.play(game)
        self.assertEqual(game.state.players[1].hand, [old[2], old[0]])
        self.assertEqual(game.state.players[1].deck, [old[1], old[3]])
        game = self.game(('TOY_882',), deck=('END_011',))
        self.play(game)
        self.assertEqual(len(game.state.players[1].hand), 1)
        self.assertEqual(game.state.players[1].fatigue, 0)

    def test_burst_spares_only_friendly_elementals_kodo_armor_goes_to_controller(self):
        game = self.game(('fixture.kill', 'fixture.kill'), board=('WW_397', 'DEEP_027t', 'BAR_535'),
                         enemy=PlayerSetup('HERO_08', board=('DEEP_027t', 'BAR_535')))
        own = game.state.players[1]
        burst, elemental, kodo = own.board
        enemy = game.state.players[2].board
        self.play(game, target=burst)
        self.assertEqual([game.state.entities[i].health for i in (elemental, kodo, *enemy)], [8, 3, 6, 3])
        self.play(game, target=kodo)
        self.assertEqual(game.state.entities[own.hero_id].armor, 5)
        self.assertEqual(game.state.entities[game.state.players[2].hero_id].armor, 0)
        self.portable(game)

    def test_pyros_deaths_deliver_the_next_printed_stage_only(self):
        game = self.game(('fixture.kill', 'fixture.kill'), board=('UNG_027',))
        first = game.state.players[1].board[0]
        self.play(game, target=first)
        middle = game.state.players[1].hand[-1]
        card = game.state.entities[middle]
        self.assertEqual((card.card_id, card.cost, card.attack, card.health), ('UNG_027t2', 4, 6, 6))
        self.play(game, -1)
        self.play(game, target=middle)
        final, = game.state.players[1].hand
        card = game.state.entities[final]
        self.assertEqual((card.card_id, card.cost, card.attack, card.health), ('UNG_027t4', 8, 10, 10))
        self.assertIsNone(self.registry.card(card.card_id).deathrattle)
        self.portable(game)

    def test_amplifier_adds_only_to_its_controllers_power_and_stacks_until_silenced(self):
        for silence in (False, True):
            own = PlayerSetup('HERO_08', hand=('fixture.silence', 'CORE_CS2_024'),
                              board=('YOD_008',) * 2, hero_power_card_id='HERO_08bp', mana=10, max_mana=10)
            enemy = PlayerSetup('HERO_03', board=('YOD_008',))
            game = Game.from_scenario(Scenario((own, enemy), generation_context=self.context), self.registry)
            p = game.state.players[1]
            target = game.state.players[2].hero_id
            if silence:
                self.play(game, target=p.board[0])
            game.apply(UseHeroPower(1, p.hero_power_id, target))
            expected = 3 if silence else 5
            self.assertEqual(game.state.entities[target].damage, expected)
            self.play(game, -1, target=target)
            self.assertEqual(game.state.entities[target].damage, expected + 3)
            self.portable(game)

    def test_dummy_splits_only_among_enemy_minions_or_stops_with_none(self):
        for victims in ((), ('Core_CS2_200',) * 2):
            game = self.game(('CORE_CS2_029', 'CORE_CS2_024'), board=('TOY_606', 'Core_CS2_200'),
                             enemy=PlayerSetup('HERO_08', board=victims))
            dummy, ally = game.state.players[1].board
            targets = game.state.players[2].board
            self.play(game, target=dummy)
            self.play(game, target=dummy)
            state = game.state
            self.assertEqual(state.entities[ally].damage, 0)
            self.assertEqual(state.entities[state.players[2].hero_id].damage, 0)
            self.assertEqual(sum(state.entities[i].damage for i in targets), 8 if victims else 0)
        self.portable(game)

    def test_banshee_removes_only_the_top_three_and_never_its_own_play(self):
        game = self.game(('ICC_911', 'CORE_EX1_169', 'CORE_EX1_169'), deck=('Core_CS2_200',) * 4)
        initial = game.state.players[1].deck
        self.play(game)
        self.assertEqual(game.state.players[1].deck, initial)
        self.play(game)
        self.assertEqual(game.state.players[1].deck, initial[3:])
        self.play(game)
        self.assertFalse(game.state.players[1].deck)
        self.assertFalse(game.state.draw_history)
        self.portable(game)

    def test_sharpshooter_alternates_across_draws_and_ignores_the_wrong_type(self):
        game = self.game(('CORE_EX1_169', 'TSC_827'), board=('WW_402',),
                         deck=('TSC_827', 'CORE_EX1_169', 'Core_CS2_200'))
        hero = game.state.players[2].hero_id
        self.play(game)
        self.assertEqual(game.state.entities[hero].health, 30)
        self.play(game)
        self.assertEqual(game.state.entities[hero].health, 28)
        self.assertEqual(game.state.entities[game.state.players[1].hand[0]].card_id, 'CORE_EX1_169')
        self.portable(game)
        self.play(game)
        self.assertEqual(game.state.entities[hero].health, 26)
        self.assertEqual(game.state.entities[game.state.players[1].hand[0]].card_id, 'TSC_827')
        self.play(game)
        self.assertEqual(game.state.entities[hero].health, 24)
        self.assertFalse(game.state.players[1].hand)
        self.portable(game)

    def test_untargeted_fan_and_summoned_fan_provide_no_buff(self):
        game = self.game(('ETC_107',))
        self.play(game)
        self.assertEqual(game.state.entities[game.state.players[1].board[0]].attack, 1)
        game = self.game(board=('Core_CS2_200', 'ETC_107'))
        self.assertEqual(game.state.entities[game.state.players[1].board[0]].attack, 6)

    def test_fan_binds_one_enemy_and_ends_with_its_source(self):
        game = self.game(('ETC_107', 'CORE_CS2_029'), enemy=PlayerSetup('HERO_08', board=('Core_CS2_200',) * 2))
        target, other = game.state.players[2].board
        self.play(game, target=target)
        fan = game.state.players[1].board[0]
        self.assertEqual([game.state.entities[i].attack for i in (target, other)], [10, 6])
        self.portable(game)
        saved = game.snapshot()
        aura = next(a for a in saved['state']['entities'][str(fan)]['abilities'] if a['kind'] == 'aura')
        aura['aura_target']['presence_id'] = game.state.next_order
        with self.assertRaises(SnapshotError):
            Game.from_snapshot(saved, self.registry)
        self.play(game, target=fan)
        self.assertEqual(game.state.entities[target].attack, 6)
        self.portable(game)

    def test_copied_fan_keeps_the_same_recipient_and_silences_independently(self):
        game = self.game(('ETC_107', 'fixture.copy', 'fixture.silence', 'fixture.silence'),
                         board=('Core_CS2_200',))
        target = game.state.players[1].board[0]
        self.play(game, target=target)
        fan = game.state.players[1].board[-1]
        self.play(game, target=fan)
        copied = game.state.players[1].board[-1]
        self.assertNotEqual(fan, copied)
        self.assertEqual(game.state.entities[target].attack, 14)
        self.play(game, target=fan)
        self.assertEqual(game.state.entities[target].attack, 10)
        self.portable(game)
        self.play(game, target=copied)
        self.assertEqual(game.state.entities[target].attack, 6)

    def test_returned_recipient_cannot_regain_the_grant_on_replay(self):
        game = self.game(('ETC_107', 'fixture.bounce'), board=('Core_CS2_200',))
        target = game.state.players[1].board[0]
        self.play(game, target=target)
        self.play(game, target=target)
        self.assertEqual(game.state.players[1].hand, [target])
        self.play(game)
        self.assertEqual(game.state.entities[target].attack, 6)
        self.portable(game)

    def test_overload_unlocks_current_and_pending_only_after_actual_play(self):
        own = PlayerSetup('HERO_02', hand=('OG_026',), mana=4, max_mana=7, overload_owed=2, overload_locked=3)
        game = Game.from_scenario(Scenario((own, PlayerSetup('HERO_09')), generation_context=self.context),
                                  self.registry)
        self.play(game)
        player = game.state.players[1]
        self.assertEqual((player.mana, player.overload_locked, player.overload_owed), (5, 0, 0))
        self.portable(game)

    def test_avenger_buffs_only_the_minion_actually_targeted_by_its_controller(self):
        enemy = PlayerSetup('HERO_08', board=('ONY_020',))
        game = self.game(('CORE_CS2_024',) * 2, board=('ONY_020',) * 2, enemy=enemy)
        first, second = game.state.players[1].board
        opposing = game.state.players[2].board[0]
        self.play(game, target=first)
        self.play(game, target=opposing)
        self.assertEqual([game.state.entities[i].attack for i in (first, second, opposing)], [3, 1, 1])
        self.portable(game)

    def test_privateer_only_changes_equipped_weapon_on_play(self):
        for weapon in (None, 'CS2_106'):
            game = self.game(('BAR_061',), weapon=weapon)
            self.play(game)
            state = game.state
            if weapon:
                equipped = state.entities[state.players[1].weapon_id]
                self.assertEqual(equipped.attack, self.registry.card(weapon).attack + 1)
                self.assertEqual(equipped.durability, self.registry.card(weapon).durability)
            else:
                self.assertIsNone(state.players[1].weapon_id)
        self.portable(game)

    def test_trickster_passive_increases_real_spell_damage(self):
        game = self.game(('CORE_CS2_024',), board=('CFM_039',))
        target = game.state.players[2].hero_id
        self.play(game, target=target)
        self.assertEqual(game.state.entities[target].health, 25)
        self.portable(game)

    def test_doomkin_takes_only_spent_crystals_without_refilling_the_recipient(self):
        for maximum, available, locked, bonus, taken in (
            (0, 0, 0, 0, 0), (6, 6, 0, 0, 0), (6, 4, 2, 0, 0),
            (6, 4, 0, 0, 1), (6, 6, 0, 1, 1), (6, 0, 0, 0, 1),
        ):
            enemy = PlayerSetup('HERO_08', mana=available, max_mana=maximum,
                                overload_locked=locked, temporary_mana=bonus)
            game = self.game(('JAM_029',), mana=7, enemy=enemy)
            self.play(game)
            p, q = game.state.players.values()
            self.assertEqual((p.max_mana, p.mana), (7 + taken, 1))
            self.assertEqual((q.max_mana, q.mana), (maximum - taken, available))
            self.assertEqual((q.overload_locked, q.temporary_mana), (locked, bonus))
        self.portable(game)

    def test_no_battlecry_on_generated_board_and_no_reveal_after_leaving_hand(self):
        enemy = PlayerSetup('HERO_08', mana=0, max_mana=6)
        game = self.game(('CORE_EX1_169',), board=('JAM_029', 'BAR_061', VELAROK),
                         weapon='CS2_106', enemy=enemy)
        self.play(game)
        state = game.state
        self.assertEqual(state.players[2].max_mana, 6)
        self.assertEqual(state.entities[state.players[1].weapon_id].attack, self.registry.card('CS2_106').attack)
        self.assertEqual(state.entities[state.players[1].board[-1]].card_id, VELAROK)

    def test_velarok_other_class_play_reveals_and_charge_attack_discovers_with_discount(self):
        game = self.game((VELAROK, 'CORE_EX1_169'))
        original = game.state.players[1].hand[0]
        self.play(game, 1)
        self.assertEqual(game.state.entities[original].card_id, DRAGON)
        self.assertNotIn(DRAGON, json.dumps(game.for_player(2).observe()))
        self.play(game)
        game.apply(Attack(1, original, game.state.players[2].hero_id))
        choice = game.state.pending_choice
        self.assertEqual(len(choice.options), 3)
        for option in choice.options:
            classes = self.registry.card(option.card_id).metadata.classes
            self.assertNotIn(CardClass.ROGUE, classes)
            self.assertNotIn(CardClass.NEUTRAL, classes)
        self.portable(game)
        option = choice.options[0]
        game.apply(SelectChoice(1, choice.id, (option.id,)))
        card = game.state.entities[game.state.players[1].hand[0]]
        self.assertEqual(card.card_id, option.card_id)
        self.assertEqual(card.cost, max(0, self.registry.card(option.card_id).cost - 3))
        self.portable(game)

    def test_velarok_uses_actual_hero_class_and_excludes_neutral(self):
        game = self.game((VELAROK, 'CORE_EX1_169', 'Core_CS2_200'), hero='HERO_06')
        self.play(game, 1)
        self.play(game, 1)
        self.assertEqual(game.state.entities[game.state.players[1].hand[0]].card_id, VELAROK)
