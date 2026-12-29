"""Kazakusan, playable treasure results and their actual downstream effects."""
from collections import Counter
import json

from hs_sim.cards.past_treasures import FILE, HORN, KAZAKUSAN, PARTS, POOL, QUERY, SWORD
from hs_sim.engine import Attack, EndTurn, Game, IllegalAction, Keyword, PlayerSetup, SelectChoice
from hs_sim.engine.costs import quote_cost
from hs_sim.engine.pools import resolve_candidates
from test_past_dragon_source import DragonFixture


class Treasures(DragonFixture):
    def test_treasure_inventory_is_the_full_tagged_source_with_real_children(self):
        raw = json.loads((FILE.parents[1] / 'reference/card-integration-20261014/cards-37.0.0.255026.json').read_bytes())
        rows = {r['id']: r for r in (raw if isinstance(raw, list) else raw['cards'])}
        data = json.loads(FILE.read_bytes())
        self.assertEqual(data['source_sha256'], self.data['source_sha256'])
        ids = sorted(i for i, row in rows.items() if row['tags'].get('2054') == 1)
        self.assertEqual(len(ids), 28)
        self.assertEqual(data['treasures'], [rows[i] for i in ids])
        eligible = resolve_candidates(self.registry, self.context, POOL, QUERY, source_card_id=KAZAKUSAN,
                                      exclude_source_by_rule=True)
        self.assertEqual([m.card_id for m in eligible], ids)
        for r in data['related'] + data['treasures']:
            cid = r['id']
            self.assertEqual(rows[cid], r)
            face = self.registry.card(cid)
            self.assertEqual((face.cost, face.attack, face.health or face.durability),
                             (r['cost'], r['attack'] or 0, r['health'] or 0))
            if r['type'] == 'SPELL':
                self.assertTrue(face.on_play)
        self.assertNotIn(SWORD, ids)

    def draft(self, seed, n=4):
        game = self.game(('WW_819', 'fixture.back')*n + (KAZAKUSAN,), deck=('BT_726t',)*3, seed=seed)
        for _ in range(n):
            dragon = self.play(game)
            self.play(game, dragon.id)
        game.apply(EndTurn(1))
        game.apply(EndTurn(2))
        self.play(game)
        return game

    def test_current_play_does_not_count_and_below_four_leaves_deck(self):
        game = self.draft(8, 3)
        self.assertIsNone(game.state.pending_choice)
        self.assertEqual(self.ids(game, 'deck'), ['BT_726t'] * 2)
        self.portable(game)

    def test_two_treasure_halves_produce_two_complete_weapons(self):
        game = self.draft(6)
        selected = []
        for _ in range(5):
            q = game.state.pending_choice
            pick = next((o for o in q.options if o.card_id in PARTS), q.options[0])
            selected.append(pick.card_id)
            game.apply(SelectChoice(1, q.id, (pick.id,)))
        self.assertTrue(PARTS <= set(selected))
        expected = [i for i in selected if i not in PARTS] + [SWORD]
        self.assertEqual(Counter(self.ids(game, 'deck')), Counter(expected * 2))
        self.portable(game)

    def test_five_private_distinct_discoveries_resume_and_replace_the_deck(self):
        game = self.draft(8)
        seen = []
        for n in range(5):
            q = game.state.pending_choice
            self.assertEqual(len(q.options), 3)
            self.assertFalse(set(seen).intersection(o.card_id for o in q.options))
            self.assertEqual(self.ids(game, 'deck'), [])
            self.assertNotIn('ONY_005t', str(game.for_player(2).legal_actions()))
            if n == 2:
                with self.assertRaises(IllegalAction):
                    game.apply(SelectChoice(2, q.id, (q.options[0].id,)))
                self.portable(game)
                game = Game.from_snapshot(game.snapshot(), self.registry)
            pick = next(o for o in q.options if o.card_id not in PARTS)
            seen.append(pick.card_id)
            game.apply(SelectChoice(1, q.id, (pick.id,)))
        self.assertEqual(Counter(self.ids(game, 'deck')), Counter(seen * 2))
        self.assertEqual(len(set(game.state.players[1].deck)), 10)
        self.portable(game)

    def test_spells_count_on_entry_after_cast_and_silence_disables_growth(self):
        game = self.game(('fixture.ping', 'ONY_005ta11', 'fixture.ping', 'fixture.silence', 'fixture.ping'))
        hero = game.state.players[2].hero_id
        self.play(game, hero)
        assistant = self.play(game)
        self.assertEqual((assistant.attack, assistant.health), (2, 2))
        self.play(game, hero)
        assistant = game.state.entities[assistant.id]
        self.assertEqual((assistant.attack, assistant.health), (3, 3))
        self.play(game, assistant.id)
        self.play(game, hero)
        assistant = game.state.entities[assistant.id]
        self.assertEqual((assistant.attack, assistant.health), (1, 1))
        self.portable(game)

    def test_book_counts_both_sides_across_turns_and_damages_all_enemies(self):
        game = self.game(('ONY_005tb4', 'fixture.kill', 'fixture.kill', 'ONY_005tc2'),
                         ('BT_726t',)*2, ('BAR_535',)*2, deck=('AT_042',),
                         other=PlayerSetup('HERO_06', hand=('BT_726t',), board=('BAR_535',)*2, mana=5, max_mana=5))
        self.play(game)
        self.assertFalse(self.ids(game, pid=2))
        self.assertEqual(game.state.entities[game.state.players[2].hero_id].armor, 0)
        for _ in range(2):
            self.play(game, self.cards(game)[0].id)
        game.apply(EndTurn(1))
        from hs_sim.engine import PlayCard
        game.apply(PlayCard(2, game.state.players[2].hand[0]))
        game.apply(EndTurn(2))
        hero = game.state.players[2].hero_id
        before = game.state.entities[hero].health
        self.play(game)
        self.assertFalse(self.ids(game, pid=2))
        self.assertEqual(game.state.players[1].mana, 0)
        self.assertEqual(game.state.entities[hero].health, before-7)
        self.portable(game)

    def test_dogs_only_delivered_hounds_attack_until_target_dies(self):
        for units, enemy, survivors in ((0, 'TRL_531t', 4), (3, 'LOOT_137', 0), (0, None, 6)):
            with self.subTest(enemy=enemy):
                game = self.game(('ONY_005ta5',), ('BT_726t',)*units, (enemy,) if enemy else ())
                target = self.cards(game, pid=2)[0].id if enemy else None
                self.play(game, target)
                self.assertEqual(self.ids(game).count('ONY_005ta5t'), survivors)
                self.assertEqual(len(game.state.character_attack_history), 6-units-survivors)
                if enemy == 'LOOT_137':
                    self.assertEqual(game.state.entities[target].health, 9)
                self.portable(game)

    def test_crab_gains_current_health_and_attack_while_fangs_heal(self):
        game = self.game(('fixture.ping', 'ONY_005ta7', 'CORE_CS2_029', 'ONY_005tb14'),
                         enemy=('BT_726t', 'AT_042'))
        first, last = self.cards(game, pid=2)
        self.play(game, first.id)
        crab = self.play(game, first.id)
        self.assertEqual((crab.attack, crab.health), (6, 6))
        hero = game.state.players[1].hero_id
        self.play(game, hero)
        self.play(game, last.id)
        self.assertEqual(game.state.entities[hero].health, 25)
        self.portable(game)

    def test_beast_only_changes_after_surviving_combat_with_a_minion(self):
        game = self.game(('ONY_005ta9',), enemy=('BT_726t',))
        beast = self.play(game)
        game.apply(Attack(1, beast.id, self.cards(game, pid=2)[0].id))
        self.assertEqual(self.ids(game), ['ONY_005ta9t'])
        self.assertEqual(self.cards(game)[0].health, 8)
        self.portable(game)

    def test_end_copy_and_wax_death_recreate_separate_entities(self):
        game = self.game(('ONY_005ta12', 'ONY_005tb13', 'fixture.kill'))
        self.play(game)
        original = self.play(game)
        self.play(game, original.id)
        self.assertNotIn(original.id, game.state.players[1].board)
        self.assertEqual(self.ids(game).count('ONY_005tb13'), 1)
        game.apply(EndTurn(1))
        self.assertEqual(self.ids(game).count('ONY_005ta12'), 2)
        self.portable(game)

    def test_weapon_disarms_deathrattle_before_combat_and_poison_protects_hero(self):
        for cid, victim in (('ONY_005ta3', 'GVG_085'), ('ONY_005tb1', 'LOOT_137')):
            with self.subTest(cid=cid):
                game = self.game((cid,), enemy=(victim,))
                self.play(game)
                hero = game.state.players[1].hero_id
                game.apply(Attack(1, hero, self.cards(game, pid=2)[0].id))
                self.assertFalse(self.ids(game, pid=2))
                self.assertEqual(game.state.entities[hero].health, 29 if cid == 'ONY_005ta3' else 30)
                self.portable(game)

    def test_blade_and_completed_sword_attack_only_for_wielder(self):
        for cid, damage in (('ONY_005tc5', 2), (SWORD, 8)):
            game = self.game((cid,), enemy=('BT_726t',))
            self.play(game)
            game.apply(Attack(1, game.state.players[1].hero_id, game.state.players[2].hero_id))
            self.assertEqual(game.state.entities[game.state.players[2].hero_id].health, 30-damage)
            self.assertEqual(len(self.ids(game, pid=2)), int(cid != SWORD))
            self.portable(game)

    def test_knife_injection_hilt_and_destroy(self):
        game = self.game(('ONY_005ta2','ONY_005tc6','ONY_005tb2','ONY_005ta1'), ('BT_726t',))
        target = self.cards(game)[0].id
        for _ in range(3):
            self.play(game, target)
        e = game.state.entities[target]
        self.assertEqual((e.attack, e.health), (10, 11))
        self.assertTrue(set((Keyword.TAUNT, Keyword.RUSH, Keyword.WINDFURY, Keyword.POISONOUS, Keyword.STEALTH,
                             Keyword.DIVINE_SHIELD, Keyword.LIFESTEAL)).issubset(e.keywords))
        self.play(game, target)
        self.assertFalse(self.ids(game))
        self.portable(game)

    def test_split_and_reflections_give_physical_copies(self):
        game = self.game(('ONY_005tb9','ONY_005tb8'), ('BT_726t',), ('AT_042',))
        enemy = self.cards(game, pid=2)[0]
        with self.assertRaises(IllegalAction):
            self.play(game, enemy.id)
        self.play(game, self.cards(game)[0].id)
        self.assertEqual([(e.attack, e.health) for e in self.cards(game)], [(5, 6)] * 3)
        self.play(game, enemy.id)
        self.assertEqual([(e.attack, e.health) for e in self.cards(game)[3:]], [(1, 1)] * 4)
        self.portable(game)

    def test_draw_armor_and_copy_enemy_hand_discount(self):
        game = self.game(('ONY_005ta8','ONY_005ta10'), deck=('AT_042','BT_726t'),
                         other=PlayerSetup('HERO_06', hand=('LOOT_137',)))
        self.play(game)
        self.assertEqual(game.state.entities[game.state.players[1].hero_id].armor, 4)
        self.play(game)
        self.assertEqual(self.ids(game, 'hand'), ['AT_042', 'BT_726t', 'LOOT_137'])
        self.assertEqual(quote_cost(game.state, self.registry, self.cards(game, 'hand')[-1]).amount, 6)
        self.assertEqual(self.ids(game, 'hand', 2), ['LOOT_137'])
        self.portable(game)

    def test_cold_and_three_separate_fireballs(self):
        for cid, damage in (('ONY_005ta4',8), ('ONY_005tc1',24)):
            game = self.game((cid,))
            self.play(game)
            hero = game.state.entities[game.state.players[2].hero_id]
            self.assertEqual(hero.health, 30-damage)
            self.assertEqual(hero.frozen, damage==8)
            self.portable(game)

    def test_volume_summons_obey_board_capacity_and_keep_printed_keywords(self):
        for cid, pool, n in (('ONY_005tb5', ('ONY_005tb5t',), 3), ('ONY_005tb12', ('GVG_110t',), 6),
                             ('ONY_005tc3', HORN, 6)):
            with self.subTest(cid=cid):
                game = self.game((cid,), ('AT_042',))
                self.play(game)
                self.assertEqual(len(self.ids(game)), n+1)
                self.assertTrue(set(self.ids(game)[1:]) <= set(pool))
                if cid == 'ONY_005tb5':
                    self.assertTrue({Keyword.RUSH, Keyword.POISONOUS, Keyword.REBORN} <= set(self.cards(game)[1].keywords))
                self.portable(game)

    def test_silence_destroy_and_resummon_native_ten_ten(self):
        game = self.game(('ONY_005ta6',), enemy=('BAR_535',))
        self.play(game, self.cards(game, pid=2)[0].id)
        self.assertFalse(self.ids(game, pid=2))
        self.assertEqual(game.state.entities[game.state.players[2].hero_id].armor, 0)
        result = self.cards(game)[0]
        self.assertEqual((result.card_id, result.attack, result.health), ('BAR_535', 10, 10))
        self.assertIn(Keyword.TAUNT, result.keywords)
        self.portable(game)

    def test_jars_grant_deathrattle_and_box_transforms_both_sides(self):
        game = self.game(('ONY_005tb7','fixture.kill'), ('BT_726t',))
        self.play(game)
        self.play(game, self.cards(game)[0].id)
        self.assertEqual(self.registry.card(self.ids(game)[0]).metadata.rarity.value, 'legendary')
        self.portable(game)
        game = self.game(('ONY_005ta13',), ('BT_726t',), ('AT_042',))
        self.play(game)
        for pid, expected in ((1, 6), (2, 5)):
            self.assertEqual(self.registry.card(self.ids(game, pid=pid)[0]).cost, expected)
        self.portable(game)
