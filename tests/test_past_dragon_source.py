"""Historical Dragon identities and real Standard match entry points."""
from dataclasses import replace
import hashlib
import json
import unittest

from hs_sim.cards.past_dragon_source import SOURCE
from hs_sim.engine import (Attack, CardClass, CardDefinition, CardType, EndTurn, Game, IllegalAction, Keyword, PlayCard,
                           PlayerSetup, Scenario, SelectChoice, UseHeroPower)
from hs_sim.engine.effects import Buff, Damage, Destroy, Draw, Heal, ReturnToHand, Silence
from hs_sim.engine.pools import PoolCard
from hs_sim.engine.replay import build_replay, replay
from hs_sim.local_pool_format import build_cn37_standard_match_format


class DragonFixture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fmt = build_cn37_standard_match_format()
        cls.fmt = fmt
        cls.registry = fmt.registry
        for name, body in (('fixture.kill', lambda c: (Destroy(c.target_id, c.source_id),)),
                           ('fixture.ping', lambda c: (Damage(c.target_id, 1, c.source_id),)),
                           ('fixture.buff', lambda c: (Buff(c.target_id, 2, 2, c.source_id),)),
                           ('fixture.draw', lambda c: (Draw(c.player_id, source_id=c.source_id),)),
                           ('fixture.back', lambda c: (ReturnToHand(c.target_id),)),
                           ('fixture.heal', lambda c: (Heal(c.target_id, 2, c.source_id),)),
                           ('fixture.silence', lambda c: (Silence(c.target_id),))):
            cls.registry.register_behavior(name, body)
            cls.registry.register_card(CardDefinition(name, name, CardType.SPELL, on_play=name, requires_target=True))
        cls.context = replace(fmt.context, starting_decks=((), ()))
        cls.data = json.loads(SOURCE.read_bytes())

    def game(self, hand=(), board=(), enemy=(), *, deck=(), hero='HERO_08', mana=10, seed=8, other=None):
        own = PlayerSetup(hero, hand=hand, board=board, deck=deck, mana=mana, max_mana=mana,
                          hero_power_card_id=hero+'bp')
        return Game.from_scenario(Scenario((own, other or PlayerSetup('HERO_06', board=enemy)),
                                          seed=seed, generation_context=self.context), self.registry)

    def play(self, game, target=None, index=0):
        eid = game.state.players[1].hand[index]
        game.apply(PlayCard(1, eid, target))
        return game.state.entities[eid]

    def cards(self, game, zone='board', pid=1):
        return [game.state.entities[eid] for eid in getattr(game.state.players[pid], zone)]

    def ids(self, game, zone='board', pid=1):
        return [e.card_id for e in self.cards(game, zone, pid)]

    def portable(self, game):
        saved = game.snapshot()
        self.assertEqual(Game.from_snapshot(saved, self.registry).snapshot(), saved)
        self.assertEqual(replay(build_replay(game), self.registry).snapshot(), saved)


class PastDragons(DragonFixture):
    def test_original_inventory_including_secondary_tribe_all_and_shared_printings(self):
        raw = (SOURCE.parents[1] / 'reference/card-integration-20261014/cards-37.0.0.255026.json').read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), self.data['source_sha256'])
        data = json.loads(raw)
        rows = {x['id']: x for x in (data if isinstance(data, list) else data['cards'])}
        sets = json.loads((SOURCE.parent / 'amber-past-minions-reference-v1.json').read_bytes())['past_set_ids']
        ids = sorted(i for i, x in rows.items() if x['collectible'] and x['type']=='MINION' and x['card_set_id'] in sets
                     and (x['tags'].get('CARDRACE') in (24, 26) or x['tags'].get('2523')))
        self.assertEqual(len(ids), 144)
        self.assertEqual([rows[i] for i in ids], self.data['roots'])
        for row in [self.data['source'], *self.data['related']]:
            self.assertEqual(row, rows[row['id']])
        for cid, core in self.data['core_printings'].items():
            card = self.registry.card(cid)
            self.assertEqual(rows[cid]['dbf_id'], rows[core]['tags']['858'])
            self.assertEqual(rows[cid]['text_en'], rows[core]['text_en'])
            self.assertEqual(self.registry.pool_card(cid), PoolCard.from_definition(card))
            self.assertEqual(card, replace(self.registry.card(core), id=cid, metadata=card.metadata, keywords=card.keywords))

    def test_own_hand_dragon_is_required_for_enemy_or_character_target(self):
        for cid, amount in (('RLK_915', 3), ('TRL_569', 7), ('WW_820', 5)):
            game = self.game((cid,), enemy=('LOOT_137',))
            target = self.cards(game, pid=2)[0].id
            with self.assertRaises(IllegalAction):
                self.play(game, target)
            self.play(game)
            self.assertEqual(game.state.entities[target].health, 12)
            game = self.game((cid, 'DRG_072'), enemy=('LOOT_137',))
            self.assertIsNone(game.for_player(1).legal_actions().get('error'))
            target = self.cards(game, pid=2)[0].id
            with self.assertRaises(IllegalAction):
                self.play(game)
            self.play(game, target)
            self.assertEqual(game.state.entities[target].health, 12-amount)
        game = self.game(('RLK_915', 'DRG_073'))
        hero = game.state.players[2].hero_id
        self.play(game, hero)
        self.assertEqual(game.state.entities[hero].health, 27)
        self.portable(game)

    def test_past_gift_all_classes_match_full_inventory_and_one_existing_exclusion(self):
        from hs_sim.engine.model import PLAYABLE_CARD_CLASSES
        from hs_sim.engine.pools import resolve_candidates
        from hs_sim.cards.simple_followup_p89_cards import WINGS, WINGS_POOL, QUERIES
        pool = self.registry.pool(WINGS_POOL, self.context)
        roots = {r['id'] for r in self.data['roots']}
        self.assertEqual({m.card_id for m in pool.members}, roots)
        self.assertEqual(pool.excluded_card_ids, ('NX2_037',))
        restricted = {'DRG_019', 'DRG_300'}
        context = replace(self.context, starting_decks=(('DRG_300',), ()))
        for pid in (1, 2):
            excluded = {'NX2_037'} if pid == 1 else {'NX2_037'} | restricted
            union = set()
            for hero in PLAYABLE_CARD_CLASSES:
                members = resolve_candidates(self.registry, context, WINGS_POOL, QUERIES[WINGS], player_id=pid,
                                             current_class=hero, source_card_id=WINGS, exclude_source_by_rule=True)
                ids = {m.card_id for m in members}
                expected = {i for i in roots - excluded if
                            set(self.registry.pool_card(i).metadata.classes) & {hero, CardClass.NEUTRAL}}
                self.assertEqual(ids, expected)
                union.update(ids)
            self.assertEqual(roots - union, excluded)
        with self.assertRaises(ValueError):
            resolve_candidates(self.registry, self.context, WINGS_POOL, QUERIES[WINGS],
                               current_class=CardClass.MAGE, source_card_id='TIME_707', exclude_source_by_rule=True)

    def test_past_gift_actual_offer_is_private_and_replays_enchanted_result(self):
        for hero, cls in (('HERO_09', CardClass.PRIEST), ('HERO_08', CardClass.MAGE)):
            game = self.game(('END_027',), hero=hero, seed=12)
            self.play(game)
            choice = game.state.pending_choice
            self.assertEqual(len(choice.options), 3)
            for option in choice.options:
                meta = self.registry.card(option.card_id).metadata
                self.assertTrue(set(meta.classes) & {cls, CardClass.NEUTRAL})
                self.assertTrue(set(meta.tribes) & {'dragon', 'all'})
                self.assertNotIn(option.card_id, str(game.for_player(2).observe()))
            saved = game.snapshot()
            with self.assertRaises(IllegalAction):
                game.apply(SelectChoice(1, choice.id, ('invalid',)))
            self.assertEqual(game.snapshot(), saved)
            restored = Game.from_snapshot(saved, self.registry)
            pick = choice.options[0]
            for g in (game, restored):
                g.apply(SelectChoice(1, choice.id, (pick.id,)))
            self.assertEqual(game.snapshot(), restored.snapshot())
            created = self.cards(game, 'hand') + self.cards(game, 'deck')
            self.assertEqual([e.card_id for e in created], [pick.card_id])
            self.assertTrue(created[0].enchantments)
            self.portable(game)

    def test_anachronos_original_entities_return_after_two_turns_without_deaths(self):
        game = self.game(('fixture.buff','fixture.ping','RLK_919','fixture.kill'),
                         ('DRG_312','BAR_535'), ('TRL_531',), deck=('BRM_010',))
        original = [e.id for e in self.cards(game)]
        enemy = self.cards(game, pid=2)[0].id
        self.play(game, original[0])
        self.play(game, original[0])
        source = self.play(game)
        self.assertEqual(self.ids(game), ['RLK_919'])
        self.assertEqual(self.ids(game, pid=2), [])
        self.assertFalse(game.state.death_history)
        self.assertEqual(len(game.state.future_minions), 3)
        self.portable(game)
        self.play(game, source.id)
        game.apply(EndTurn(1))
        self.assertFalse(self.cards(game))
        self.portable(game)
        game.apply(EndTurn(2))
        self.assertFalse(game.state.future_minions)
        self.assertEqual(game.state.players[1].board, original)
        self.assertEqual(game.state.players[2].board, [enemy])
        self.assertEqual([(e.attack, e.health) for e in self.cards(game)], [(3,2),(3,5)])
        self.assertEqual(len(game.state.death_history), 1)
        self.assertEqual(len(game.state.successful_summon_history), 4)
        self.portable(game)


    def test_time_travel_rejects_omitted_reordered_or_retimed_groups(self):
        from copy import deepcopy
        from hs_sim.engine import SnapshotError
        from hs_sim.engine.serialization import canonical_hash
        game = self.game(('RLK_919',), ('BAR_535',), ('BT_726t',))
        self.assertNotIn('future_minions', game.snapshot()['state'])
        self.play(game)
        saved = game.snapshot()
        self.portable(game)
        for change in ('omit', 'reorder', 'duplicate', 'retime', 'truncate'):
            with self.subTest(change=change):
                bad = deepcopy(saved)
                pending = bad['state']['future_minions']
                sent = next(e for e in bad['events'] if e['kind'] == 'minions_sent_forward')
                entries = sent['data']['entries']
                if change == 'omit':
                    del bad['state']['future_minions']
                elif change == 'reorder':
                    pending.reverse()
                    entries.reverse()
                elif change == 'duplicate':
                    pending.append(pending[0])
                elif change == 'retime':
                    for row, entry in zip(pending, entries):
                        row['due_turn'] -= 1
                        entry[4] -= 1
                else:
                    pending.pop()
                    entries.pop()
                bad['events_hash'] = canonical_hash(bad['events'])
                bad['state_hash'] = canonical_hash({k:v for k,v in bad.items()
                    if k not in ('schema_version','events','events_hash','state_hash')})
                with self.assertRaises(SnapshotError):
                    Game.from_snapshot(bad, self.registry)

    def test_anachronos_full_board_never_returns_overflow_or_triggers_death(self):
        game = self.game(('RLK_919',), ('BAR_535',)*6,
                         other=PlayerSetup('HERO_06', board=('TRL_531',)*3, hand=('AT_042',)*5,
                                           max_mana=10, mana=10, deck=('AT_042',)))
        self.play(game)
        game.apply(EndTurn(1))
        for _ in range(5):
            game.apply(PlayCard(2, game.state.players[2].hand[0], branch_id='AT_042a'))
        game.apply(EndTurn(2))
        self.assertFalse(game.state.future_minions)
        self.assertEqual(len(self.cards(game)), 7)
        self.assertEqual(len(self.cards(game, pid=2)), 7)
        self.assertEqual(self.ids(game, pid=2).count('TRL_531'), 2)
        self.assertFalse(game.state.death_history)
        game.apply(EndTurn(1))
        self.assertFalse(game.state.future_minions)
        self.portable(game)

    def test_murozond_reverses_previous_enemy_plays_without_battlecries(self):
        game = self.game(('DRG_090',), deck=('AT_042',)*2,
                         other=PlayerSetup('HERO_06', hand=('DRG_312','BRM_018','CORE_CS2_023'),
                                           deck=('AT_042',)*6, mana=10, max_mana=10))
        game.apply(EndTurn(1))
        for _ in range(3):
            game.apply(PlayCard(2, game.state.players[2].hand[0]))
        game.apply(EndTurn(2))
        self.play(game)
        self.assertEqual(self.ids(game), ['DRG_090','BRM_018','DRG_312'])
        self.assertEqual(len(game.state.play_history), 4)
        self.assertEqual(game.state.players[1].mana, 2)
        self.assertEqual([r.card_id for r in game.state.cast_history], ['CORE_CS2_023']*2)
        self.portable(game)

    def test_lost_time_discovery_checks_current_deck_and_printed_cost(self):
        game = self.game(('WON_066',), ('LOOT_137',), ('LOOT_137',), deck=('AT_042','AT_042'))
        self.play(game)
        self.assertIsNone(game.state.pending_choice)
        game = self.game(('WON_066',), ('LOOT_137',), ('LOOT_137',), deck=('AT_042','DRG_312'))
        source = self.play(game)
        self.portable(game)
        choice = game.state.pending_choice
        card = choice.options[0].card_id
        game.apply(SelectChoice(1, choice.id, (choice.options[0].id,)))
        self.assertEqual(self.ids(game, 'hand'), [card])
        self.assertEqual(game.state.entities[source.id].health, 6)
        for pid in (1, 2):
            self.assertEqual(self.cards(game, pid=pid)[0].health, 12-self.registry.card(card).cost)
        self.portable(game)

    def test_whelp_attacks_precede_parent_and_obey_capacity(self):
        for count, defender, hits in ((0, 'BAR_535', 2), (5, 'LOOT_137', 2), (6, 'LOOT_137', 0)):
            game = self.game(('TTN_727',), ('AT_042',)*count, (defender,))
            parent = self.play(game)
            enemy = self.cards(game, pid=2)[0]
            game.apply(Attack(1, parent.id, enemy.id))
            self.assertEqual(len(game.state.character_attack_history), 1+hits)
            if defender == 'BAR_535':
                # The two 3/1 attacks already killed the target.
                self.assertIn(parent.id, game.state.players[1].board)
                self.assertEqual(game.state.entities[parent.id].health, 6)
                self.assertEqual(self.ids(game, pid=2), [])
            else:
                self.assertNotIn(parent.id, game.state.players[1].board)
                self.assertEqual(len(self.ids(game, pid=2)), 0 if hits else 1)
            self.portable(game)

    def test_purified_nest_waits_for_owner_start_and_discounts_selected_dragon(self):
        from hs_sim.engine import DeckSpec
        from test_launch_candidate_format import fillers
        from hs_sim.engine.costs import local_cost
        fmt = self.fmt
        power = self.registry.card('HERO_06').initial_hero_power
        policy = replace(fmt.policy, allowed_card_ids=(*fmt.policy.allowed_card_ids, 'WW_824'), deck_size=10)
        cards = tuple(dict.fromkeys(fillers(fmt, 30)))[:9]
        first = DeckSpec('HERO_06', power, CardClass.DRUID, ('WW_824', *cards))
        opponent = replace(first, cards=fillers(fmt, 10))
        game = replace(fmt, policy=policy).new_game((first, opponent), seed=12, first_player=1)
        while game.state.pending_choice:
            q = game.state.pending_choice
            game.apply(SelectChoice(q.player_id, q.id, ()))
        for _ in range(7):
            game.apply(EndTurn(1))
            game.apply(EndTurn(2))
        self.play(game, index=self.ids(game, 'hand').index('WW_824'))
        self.assertEqual(self.ids(game), ['WW_824','WW_824t'])
        game.apply(EndTurn(1))
        self.assertIsNone(game.state.pending_choice)
        game.apply(EndTurn(2))
        q = game.state.pending_choice
        self.assertEqual(q.player_id, 1)
        self.portable(game)
        game.apply(SelectChoice(1, q.id, (q.options[0].id,)))
        generated = self.cards(game, 'hand')[-1]
        self.assertEqual(generated.card_id, q.options[0].card_id)
        self.assertEqual(local_cost(generated)[0], max(0, self.registry.card(generated.card_id).cost-4))
        self.portable(game)

    def test_drawn_dragon_stays_in_hand_gets_one_dragon_without_cast_or_replacement_draw(self):
        game = self.game(('fixture.draw',), deck=('TTN_715', 'BAR_535'))
        original = game.state.players[1].deck[0]
        self.play(game, game.state.players[1].hero_id)
        self.assertEqual(game.state.players[1].hand[0], original)
        drawn, added = self.cards(game, 'hand')
        self.assertEqual(drawn.card_id, 'TTN_715')
        self.assertTrue(set(self.registry.card(added.card_id).metadata.tribes) & {'dragon','all'})
        self.assertEqual(self.ids(game, 'deck'), ['BAR_535'])
        self.assertEqual(len(game.state.cast_history), 1)
        self.portable(game)
        game = self.game(('CORE_CS2_023',) + ('BAR_535',)*9, deck=('BAR_535','TTN_715'))
        self.play(game)
        self.assertEqual([r.outcome for r in game.state.draw_history], ['hand','burned'])
        self.assertEqual(self.ids(game, 'hand'), ['BAR_535'] * 10)
        self.assertEqual(len(game.state.cast_history), 1)

    def test_nethrandamus_counts_friendly_death_while_held(self):
        game = self.game(('fixture.kill','fixture.kill','BT_481'), ('BAR_535',), ('BAR_535',))
        self.play(game, self.cards(game, pid=2)[0].id)
        self.play(game, self.cards(game)[0].id)
        self.play(game)
        self.assertEqual([self.registry.card(cid).cost for cid in self.ids(game)[1:]], [1, 1])
        self.portable(game)

    def test_cheese_upgrades_on_own_turn_only_and_keeps_spell_cost(self):
        game = self.game(('VAC_955',), deck=('BAR_535',))
        self.play(game)
        self.assertEqual(self.ids(game, 'hand'), ['VAC_955t'])
        game.apply(EndTurn(1))
        game.apply(EndTurn(2))
        self.assertEqual(game.quote_cost(game.state.players[1].hand[0]).amount, 2)
        self.play(game)
        self.assertEqual([self.registry.card(cid).cost for cid in self.ids(game)[1:]], [2, 2, 2])
        self.portable(game)

    def test_timewarden_rewards_future_summons_even_after_source_leaves(self):
        game = self.game(('RLK_527', 'fixture.kill', 'DRG_073', 'WW_819', 'DRG_073'),
                         deck=('BAR_535',)*3)
        source = self.play(game)
        self.assertNotIn(Keyword.DIVINE_SHIELD, source.keywords)
        self.play(game, source.id)
        first = self.play(game)
        self.assertTrue({Keyword.TAUNT,Keyword.DIVINE_SHIELD} <= set(first.keywords))
        game.apply(EndTurn(1))
        game.apply(EndTurn(2))
        second = self.play(game)
        self.assertIn(Keyword.DIVINE_SHIELD, second.keywords)
        self.portable(game)
        game.apply(EndTurn(1))
        game.apply(EndTurn(2))
        third = self.play(game)
        self.assertNotIn(Keyword.DIVINE_SHIELD, third.keywords)
        self.assertIn(Keyword.DIVINE_SHIELD, game.state.entities[first.id].keywords)

    def test_zarimi_eight_prior_plays_one_extra_turn_even_with_second_copy(self):
        game = self.game(('WW_819','fixture.back')*4 + ('TOY_385','TOY_385'),
                         deck=('fixture.back',)*5, other=PlayerSetup('HERO_06', deck=('BAR_535',)*5))
        for _ in range(4):
            dragon = self.play(game)
            self.play(game, dragon.id)
        self.assertEqual(len(game.state.turn_schedule.pending), 0)
        game.apply(EndTurn(1))
        game.apply(EndTurn(2))
        for _ in range(4):
            self.play(game, index=2)
        game.apply(EndTurn(1))
        game.apply(EndTurn(2))
        self.play(game)
        self.assertEqual(tuple(game.state.turn_schedule.pending), (1,))
        self.play(game)
        self.assertEqual(tuple(game.state.turn_schedule.pending), (1,))
        game.apply(EndTurn(1))
        self.assertEqual(game.state.active_player, 1)
        game.apply(EndTurn(1))
        self.assertEqual(game.state.active_player, 2)
        self.portable(game)

    def test_held_dragon_copy_count_stats_and_resources(self):
        game = self.game(('WW_822', 'DRG_073', 'DRG_072', 'BAR_535'))
        self.play(game)
        self.assertEqual(self.ids(game), ['WW_822'] * 3)
        self.portable(game)
        game = self.game(('WW_819', 'WW_826', 'TRL_323', 'DRG_073'), mana=7)
        self.play(game)
        p = game.state.players[1]
        self.assertEqual((p.max_mana, p.mana), (8, 5))
        self.play(game)
        self.assertEqual(game.state.players[1].mana, 5)
        self.play(game)
        self.assertEqual(game.state.entities[p.hero_id].armor, 5)
        for cid, delta in (('AT_017', (1, 0)), ('RLK_916', (1, 1))):
            game = self.game((cid, 'DRG_073'))
            face = self.registry.card(cid)
            dragon = self.play(game)
            self.assertEqual((dragon.attack-face.attack, dragon.health-face.health), delta)
            if cid == 'AT_017':
                self.assertIn(Keyword.TAUNT, dragon.keywords)

    def test_held_dragon_hits_distinct_targets_and_other_characters(self):
        for cid in ('DRG_201', 'LOOT_410'):
            game = self.game((cid, 'DRG_073'), ('BAR_535',), ('BAR_535',))
            source = self.play(game)
            self.assertEqual(source.health, self.registry.card(cid).health)
            for pid in (1, 2):
                hero = game.state.entities[game.state.players[pid].hero_id]
                self.assertEqual(hero.health, 27 if cid == 'DRG_201' else 30)
                self.assertEqual(self.cards(game, pid=pid)[0].health, 2)
        game = self.game(('DRG_213',), enemy=('LOOT_137',)*3)
        self.play(game)
        self.assertEqual(sorted(e.health for e in self.cards(game, pid=2)), [8, 8, 12])

    def test_real_summons_and_death_positions(self):
        for cid, child in (('GIL_683', 'GIL_683t'), ('BRM_026', None)):
            game = self.game((cid,))
            self.play(game)
            e, = self.cards(game, pid=2)
            self.assertEqual(self.registry.card(e.card_id).cost, 1)
            if child:
                self.assertEqual(e.card_id, child)
            self.portable(game)
        game = self.game(('ONY_001','DRG_072','DRG_073'))
        self.play(game)
        self.assertEqual(self.ids(game)[1:], ['ONY_001t']*2)
        self.play(game)
        self.assertEqual(len(self.ids(game)), 6)
        for cid, child in (('BT_726', 'BT_726t'), ('TOY_380', 'TOY_380t2'), ('TOY_380t', 'TOY_380t2')):
            game = self.game(('fixture.kill',), ('LOOT_137', cid, 'BAR_535'))
            self.play(game, self.cards(game)[1].id)
            self.assertEqual(self.ids(game), ['LOOT_137', child, 'BAR_535'])

    def test_summon_armor_and_enemy_hand_deathrattles(self):
        game = self.game(('fixture.kill','fixture.kill','fixture.kill','DRG_073'),
                         ('LOOT_144','DAL_146','DRG_304'), ('BAR_535',))
        for _ in range(3):
            self.play(game, self.cards(game)[0].id)
        self.assertEqual(self.ids(game, 'hand', 2), ['GAME_005']*2)
        self.assertEqual(self.ids(game, 'hand')[1:], ['DAL_146t']*2)
        self.assertEqual(self.cards(game, pid=2)[0].health, 2)
        self.portable(game)

    def test_class_spells_and_class_dragon_discovery(self):
        game = self.game(('DRG_075',))
        self.play(game)
        self.assertEqual(len(self.ids(game, 'hand')), 2)
        for cid in self.ids(game, 'hand'):
            card = self.registry.card(cid)
            self.assertEqual((card.kind, card.cost), (CardType.SPELL, 1))
            self.assertIn(CardClass.MAGE, card.metadata.classes)
        for cid in ('DRG_102','DRG_229','DRG_313'):
            game = self.game((cid,))
            self.play(game)
            choice = game.state.pending_choice
            self.assertEqual(len(choice.options), 3)
            for option in choice.options:
                meta = self.registry.card(option.card_id).metadata
                self.assertTrue(set(meta.tribes) & {'dragon','all'})
                self.assertTrue(set(meta.classes) & {CardClass.MAGE, CardClass.NEUTRAL})
            self.portable(game)
            game.apply(SelectChoice(1, choice.id, (choice.options[0].id,)))

    def test_power_limit_damage_cap_and_turn_end(self):
        game = self.game(('CORE_CS2_029',), ('AT_008', 'ICC_029'), ('VAC_527',))
        target = self.cards(game, pid=2)[0]
        with self.assertRaises(IllegalAction):
            self.play(game, target.id)
        game.apply(EndTurn(1))
        self.assertEqual(self.cards(game)[0].attack, self.registry.card('AT_008').attack + 3)
        game = self.game(('DRG_213',), ('AT_008',), ('VAC_527',))
        target = self.cards(game, pid=2)[0]
        self.play(game)
        self.assertEqual(game.state.entities[target.id].health, target.health - 1)
        game = self.game(board=('AT_008',))
        for i in range(3):
            game.apply(UseHeroPower(1, game.state.players[1].hero_power_id, game.state.players[2].hero_id))
        self.assertEqual(game.state.players[1].mana, 4)

    def test_conditionals_and_nonmatching_cost_use(self):
        game = self.game(('BRM_018','BAR_535','DRG_073'))
        self.play(game)
        self.assertEqual([game.quote_cost(i).amount for i in game.state.players[1].hand], [4,2])
        game = self.game(('fixture.kill','GIL_905','OG_320','DRG_073'), ('BAR_535',))
        self.play(game, self.cards(game)[0].id)
        self.assertIn(Keyword.POISONOUS, self.play(game).keywords)
        self.assertEqual(self.play(game).attack, 2)
        game = self.game(('ETC_035',))
        solo = self.play(game)
        self.assertEqual((solo.attack, solo.health, Keyword.RUSH in solo.keywords), (7, 7, True))

    def test_spellburst_only_once_and_start_of_cast_buff(self):
        game = self.game(('fixture.ping', 'fixture.ping'), ('BRM_020', 'SCH_232', 'GDB_860', 'SCH_230'))
        wyrm = self.cards(game)[0].id
        self.play(game, wyrm)
        self.play(game, wyrm)
        source, taunt, doubled, _ = self.cards(game)
        self.assertEqual((source.attack, source.health), (5, 5))
        self.assertEqual((taunt.attack, doubled.attack), (4, 8))
        self.assertIn(Keyword.TAUNT, taunt.keywords)
        self.assertEqual(len(self.ids(game, 'hand')), 2)
        self.portable(game)

    def test_heal_and_survived_damage_require_actual_change(self):
        game = self.game(('fixture.heal', 'fixture.ping', 'fixture.heal'), ('GIL_190','GDB_321'))
        target = self.cards(game)[1].id
        self.play(game, target)
        self.assertEqual(len(self.cards(game)), 2)
        self.play(game, target)
        self.assertEqual(len(game.state.entities[target].keywords), 1)
        self.play(game, target)
        self.assertEqual(self.ids(game)[-1], 'GIL_190t')
        self.portable(game)

    def test_origami_swap_uses_remaining_health_and_retains_keywords(self):
        game = self.game(('fixture.ping', 'TOY_896'), enemy=('LOOT_137',))
        target = self.cards(game, pid=2)[0].id
        self.play(game, target)
        dragon = self.play(game, target)
        other = game.state.entities[target]
        self.assertEqual((dragon.attack, dragon.health, other.attack, other.health), (6, 11, 1, 1))
        self.assertTrue({Keyword.DIVINE_SHIELD, Keyword.LIFESTEAL} <= set(dragon.keywords))
        self.assertIn(Keyword.TAUNT, other.keywords)
        self.portable(game)

    def test_dormant_and_owner_turn_double(self):
        game = self.game(('VAC_511',), ('OG_271',))
        self.play(game)
        game.apply(EndTurn(1))
        self.assertEqual(self.ids(game)[-1], 'VAC_511t')
        self.assertEqual(self.cards(game)[0].attack, 2)
        game.apply(EndTurn(2))
        self.assertEqual(self.cards(game)[0].attack, 4)
        self.portable(game)

    def test_summon_price_tracks_successful_dragons_only(self):
        game = self.game(('WW_825', 'ONY_001', 'DRG_073'), board=('DRG_072',))
        eid = game.state.players[1].hand[0]
        self.assertEqual(game.quote_cost(eid).amount, 9)
        self.play(game, index=1)
        self.assertEqual(game.quote_cost(eid).amount, 6)
        self.portable(game)
        game = self.game(('WW_825', 'WW_819', 'DRG_073'))
        self.play(game, index=1)
        self.play(game)
        self.assertEqual(game.state.players[1].mana, 0)
        self.portable(game)

    def test_weapon_only_discount_and_two_tribe_hand_buffs(self):
        game = self.game(('LOOT_118', 'WON_140', 'DRG_072', 'CS2_106', 'BAR_535'))
        self.play(game)
        self.play(game)
        dragon, weapon, other = self.cards(game, 'hand')
        self.assertEqual((dragon.attack, dragon.health, game.quote_cost(dragon.id).amount), (4, 4, 4))
        self.assertEqual(game.quote_cost(weapon.id).amount, 0)
        self.assertEqual((other.attack, other.health, game.quote_cost(other.id).amount), (3, 5, 4))
        self.portable(game)
        game = self.game(('YOD_043',), ('DRG_072','BAR_535'))
        self.play(game)
        self.assertIn(Keyword.DIVINE_SHIELD, self.cards(game)[0].keywords)
        self.assertNotIn(Keyword.DIVINE_SHIELD, self.cards(game)[1].keywords)

    def test_opponent_discovery_copies_without_removal_or_leaking(self):
        game = self.game(('CFM_605', 'DRG_073'), other=PlayerSetup('HERO_06', deck=('CORE_CS2_029','BAR_535')))
        original = tuple(game.state.players[2].deck)
        self.play(game)
        choice = game.state.pending_choice
        self.assertEqual({o.card_id for o in choice.options}, {'CORE_CS2_029','BAR_535'})
        self.assertNotIn('BAR_535', json.dumps(game.for_player(2).observe()))
        self.portable(game)
        game.apply(SelectChoice(1, choice.id, (choice.options[0].id,)))
        self.assertEqual(self.ids(game, 'hand')[-1], choice.options[0].card_id)
        self.assertEqual(tuple(game.state.players[2].deck), original)

    def test_dragon_damage_from_current_attack(self):
        game = self.game(('YOD_014',), enemy=('LOOT_137',))
        target = self.cards(game, pid=2)[0].id
        self.play(game, target)
        self.assertEqual(game.state.entities[target].health, 6)

    def test_distinct_board_types_count_once_per_physical_minion(self):
        game = self.game(('DMF_528',), ('DRG_072', 'DRG_073', 'DRG_073', 'TSC_069', 'AT_042'))
        eid = game.state.players[1].hand[0]
        self.assertEqual(game.quote_cost(eid).amount, 2)
        self.play(game)
        self.assertEqual(game.state.players[1].mana, 8)
        self.portable(game)

    def test_band_counts_previous_plays_not_board_or_self(self):
        game = self.game(('WW_819','ETC_409'), ('DRG_072','BAR_535'))
        self.play(game)
        band = self.play(game)
        self.assertEqual(len(band.keywords), 1)
        self.portable(game)

    def test_finale_drake_only_targets_when_spending_last_mana(self):
        for mana in (8, 10):
            game = self.game(('ETC_099',), enemy=('LOOT_137',), mana=mana)
            target = self.cards(game, pid=2)[0].id
            with self.assertRaises(IllegalAction):
                self.play(game, target if mana > 8 else None)
            self.play(game, target if mana == 8 else None)
            self.assertEqual(len(self.ids(game, pid=2)), int(mana > 8))
            self.portable(game)

    def test_private_rattle_survives_followup_with_player_target_input(self):
        game = self.game(('ICC_047','RLK_915','WW_819'))
        self.play_with_branch(game, 'ICC_047b')
        self.assertIsNone(game.for_player(1).legal_actions().get('error'))
        self.play(game, game.state.players[2].hero_id)
        self.portable(game)

    def play_with_branch(self, game, branch):
        game.apply(PlayCard(1, game.state.players[1].hand[0], branch_id=branch))

    def test_book_wyrm_requires_other_dragon_and_low_attack(self):
        game = self.game(('KAR_033', 'DRG_073'), enemy=('BAR_535','LOOT_137'))
        low, high = self.cards(game, pid=2)
        with self.assertRaises(IllegalAction):
            self.play(game, high.id)
        self.play(game, low.id)
        self.assertEqual(self.ids(game, pid=2), ['LOOT_137'])
        self.portable(game)
        game = self.game(('KAR_033',), enemy=('BAR_535',))
        self.play(game)
        self.assertEqual(self.ids(game, pid=2), ['BAR_535'])

    def test_amalgam_shares_type_and_discover_is_private(self):
        game = self.game(('TSC_069',), ('AT_042','DRG_072'))
        with self.assertRaises(IllegalAction):
            self.play(game, self.cards(game)[0].id)
        self.play(game, self.cards(game)[1].id)
        choice = game.state.pending_choice
        self.assertEqual(len(choice.options), 3)
        for option in choice.options:
            self.assertTrue(set(self.registry.card(option.card_id).metadata.tribes) & {'murloc','dragon','all'})
        self.portable(game)

    def test_deathrattle_copies_distinct_opposing_slots_without_reveal(self):
        for cards in ((), ('DRG_072',), ('DRG_072','CORE_CS2_029'), ('BAR_535','BAR_535')):
            game = self.game(('fixture.kill',), ('MAW_022',), other=PlayerSetup('HERO_06', hand=cards))
            self.play(game, self.cards(game)[0].id)
            self.assertEqual(self.ids(game, 'hand'), list(cards))
            self.assertEqual(self.ids(game, 'hand', 2), list(cards))
            self.assertTrue(set(game.state.players[1].hand).isdisjoint(game.state.players[2].hand))
            self.portable(game)

    def test_eternal_amalgam_frenzy_and_spellburst_are_once_each(self):
        game = self.game(('fixture.ping','fixture.ping'), ('WON_143',))
        first = self.cards(game)[0].id
        self.play(game, first)
        self.assertEqual(len(self.ids(game)), 3)
        self.play(game, first)
        self.assertEqual(len(self.ids(game)), 3)
        game.apply(UseHeroPower(1, game.state.players[1].hero_power_id, game.state.players[2].hero_id))
        self.assertEqual(len(self.ids(game)), 4)
        self.portable(game)

    def test_brasswing_only_heals_exact_kills(self):
        game = self.game(('CORE_CS2_029',), ('AV_340',), ('AT_042', 'TRL_531t'), deck=('DRG_073',))
        hero = game.state.players[1].hero_id
        self.play(game, hero)
        game.apply(EndTurn(1))
        self.assertEqual(game.state.entities[hero].health, 28)
        self.assertEqual(self.ids(game, pid=2), [])
        self.portable(game)
