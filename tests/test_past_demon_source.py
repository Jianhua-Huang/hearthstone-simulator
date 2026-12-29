"""Glaive's ordinary and assembled entry points and generated historical Demons."""
from dataclasses import replace
from random import Random
import hashlib
import json

from hs_sim.cards.past_demon_source import SOURCE
from hs_sim.cards.simple_followup_p89_cards import GLAIVE, GLAIVE_POOL, QUERIES
from hs_sim.engine import Attack, EndTurn, Game, IllegalAction, Keyword, PlayerSetup, ResolutionError
from hs_sim.engine.assemble_faces import AssembleRecipe
from hs_sim.engine.costs import quote_cost
from hs_sim.engine.pools import PoolCard, resolve_candidates, sample_candidates
from hs_sim.engine.registry import UnsupportedDefinitionError
from test_past_dragon_source import DragonFixture


class PastDemons(DragonFixture):
    def candidates(self, source=GLAIVE, query=QUERIES[GLAIVE]):
        return resolve_candidates(self.registry, self.context, GLAIVE_POOL, query, source_card_id=source,
                                  player_id=1, exclude_source_by_rule=True)

    def test_includes_secondary_tribes_and_all_except_independent_exclusions(self):
        data = json.loads(SOURCE.read_bytes())
        raw = (SOURCE.parents[1] / 'reference/card-integration-20261014/cards-37.0.0.255026.json').read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), data['source_sha256'])
        source = json.loads(raw)
        rows = {r['id']:r for r in (source if isinstance(source, list) else source['cards'])}
        sets = json.loads((SOURCE.parent / 'amber-past-minions-reference-v1.json').read_bytes())['past_set_ids']
        ids = sorted(i for i,r in rows.items() if r['collectible'] and r['type']=='MINION' and r['card_set_id'] in sets
                     and (r['tags'].get('CARDRACE') in (15,26) or r['tags'].get('2537')))
        self.assertEqual(len(ids),167)
        self.assertEqual(data['roots'], [rows[i] for i in ids])
        for row in [data['source'], *data['related']]:
            self.assertEqual(row, rows[row['id']])
        pool = self.registry.pool(GLAIVE_POOL, self.context)
        self.assertEqual([m.card_id for m in pool.members], ids)
        self.assertEqual(set(pool.excluded_card_ids), {'TSC_219','TTN_960'})
        self.assertEqual([m.card_id for m in self.candidates()], sorted(set(ids)-set(pool.excluded_card_ids)))
        self.assertTrue(all(m.weight==1 for m in self.candidates()))
        for cid, core in data['core_printings'].items():
            card = self.registry.card(cid)
            self.assertEqual(rows[cid]['dbf_id'], rows[core]['tags']['858'])
            self.assertEqual(rows[cid]['text_en'], rows[core]['text_en'])
            self.assertEqual(card, replace(self.registry.card(core), id=cid, metadata=card.metadata))
            self.assertEqual(self.registry.pool_card(cid), PoolCard.from_definition(card))

    def test_native_weapon_break_preserves_full_selection_and_enemy_privacy(self):
        game = self.game((GLAIVE,), deck=('AT_042',), seed=1)
        weapon = self.play(game)
        attack = Attack(1, game.state.players[1].hero_id, game.state.players[2].hero_id)
        game.apply(attack)
        self.assertFalse(self.ids(game, 'hand'))
        game.apply(EndTurn(1))
        game.apply(EndTurn(2))
        rng = Random()
        rng.setstate(game._rng.getstate())
        selected, = sample_candidates(rng, self.candidates(), 1, replacement=True)
        self.assertEqual(selected, 'BT_732')
        saved = game.snapshot()
        game.apply(attack)
        self.assertEqual(game._rng.getstate(), rng.getstate())
        self.assertEqual(self.ids(game, 'hand'), ['AT_042',selected])
        self.assertNotIn(selected, str(game.for_player(2).observe()))
        self.assertNotEqual(game.state.players[1].weapon_id, weapon.id)
        restored = Game.from_snapshot(saved, self.registry)
        restored.apply(attack)
        self.assertEqual(restored.snapshot(), game.snapshot())
        self.portable(game)

    def test_generated_demon_from_assembled_suffix_and_unsupported_result_rollback(self):
        recipe = AssembleRecipe('TLC_249', GLAIVE, 'bottom').card_id
        self.assertEqual(self.candidates(recipe), self.candidates())
        with self.assertRaises(UnsupportedDefinitionError):
            self.candidates('TIME_040')
        with self.assertRaises(UnsupportedDefinitionError):
            self.candidates(query=replace(QUERIES[GLAIVE], tribes_any=('dragon',)))
        game = self.game(('fixture.kill',), (recipe,), seed=9)
        self.play(game, self.cards(game)[0].id)
        self.assertEqual(self.ids(game, 'hand'), ['REV_244'])
        self.play(game)
        self.assertEqual(self.ids(game), ['REV_244']*2)
        self.portable(game)
        # Force a real missing result even as the available coverage grows.
        from unittest.mock import patch
        game = self.game((GLAIVE,GLAIVE), seed=9)
        self.play(game)
        saved = game.snapshot()
        lookup = self.registry.card
        def missing(cid):
            if cid == 'REV_244':
                raise UnsupportedDefinitionError(cid)
            return lookup(cid)
        with patch.object(game.registry, 'card', side_effect=missing):
            with self.assertRaisesRegex(ResolutionError, 'REV_244'):
                self.play(game)
        self.assertEqual(game.snapshot(), saved)

    def test_printed_simple_effects_stats_and_costs(self):
        game = self.game(('AV_265', 'GDB_320', 'SCH_145'), ('EX1_185', 'GVG_018', 'BT_726t'), ('AT_042',)*2)
        self.assertEqual([e.attack for e in self.cards(game)], [5,2,3])
        self.assertEqual([quote_cost(game.state,self.registry,e).amount for e in self.cards(game,'hand')], [13,5,0])
        self.assertEqual(self.registry.card('WON_365').spell_damage, 2)
        self.assertEqual(self.registry.card('WON_365').attack, 0)
        self.assertEqual(self.registry.card('SCH_145').cost, 0)
        self.assertIn(Keyword.LIFESTEAL, self.registry.card('ULD_450').keywords)
        game = self.game(('CORE_CS2_029',), ('LOOT_136','BT_726t'), ('WC_040',))
        self.assertEqual([e.attack for e in self.cards(game)], [2,4])
        self.assertEqual(quote_cost(game.state,self.registry,self.cards(game,'hand')[0]).amount, 6)
        self.portable(game)

    def test_crystal_loss_and_hero_damage_history(self):
        game = self.game(('EX1_313','BT_307','BOT_226','VAC_942'), mana=10)
        self.play(game)
        self.play(game)
        self.assertEqual(game.state.players[1].mana, 6)
        self.assertEqual(self.play(game).attack, 6)
        juggler = self.play(game)
        self.assertEqual((juggler.attack,juggler.health), (6,6))
        self.portable(game)
        game = self.game(('EX1_301',))
        self.play(game)
        self.assertEqual(game.state.players[1].max_mana, 9)

    def test_spread_only_other_minions_edges_and_unique_single(self):
        game = self.game(('BT_732',), enemy=('LOOT_137',))
        self.play(game)
        self.assertEqual(self.cards(game)[0].health, 3)
        self.assertEqual(self.cards(game,pid=2)[0].health,6)
        for n, expected in ((0,[]),(1,[2]),(3,[2,4,2])):
            game = self.game(('DED_507',), enemy=('BT_726t',)*n)
            self.play(game)
            self.assertEqual([e.health for e in self.cards(game,pid=2)],expected)
        game = self.game(('DMF_110',), ('BT_726t','GIL_527'), ('BT_726t','GIL_527'))
        self.play(game)
        for pid in (1,2):
            self.assertEqual([e.health for e in self.cards(game,pid=pid)[:2]], [2,6])
        self.portable(game)

    def test_discard_extrema_and_lowest_cost_draw(self):
        for cid, remaining in (('BT_301',['SCH_145','BT_726t']),('UNG_833',['AT_020'])):
            game = self.game((cid,'SCH_145','BT_726t','AT_020'))
            self.play(game)
            self.assertEqual(self.ids(game,'hand'),remaining)
            self.portable(game)
        game = self.game(('GIL_584',), deck=('CORE_CS2_029','AT_020','BT_726t'))
        self.play(game)
        self.assertEqual(self.ids(game,'hand'), ['BT_726t'])

    def test_slots_placement_and_turn_gated_rattles(self):
        for cid, n in (('AV_309',1),('BT_304',1),('BT_728',1),('DMF_533',2),('TOY_914',2),('VAC_943',1)):
            game = self.game(('fixture.kill',), ('AT_042',cid,'AT_042'))
            self.play(game, self.cards(game)[1].id)
            self.assertEqual(self.ids(game), ['AT_042']+[cid+'t']*n+['AT_042'])
        game = self.game(('fixture.kill',), enemy=('VAC_943',))
        self.play(game,self.cards(game,pid=2)[0].id)
        self.assertFalse(self.ids(game,pid=2))
        game = self.game(('BT_159','DAL_751'), enemy=('AT_042',)*5)
        self.play(game)
        self.assertEqual(self.ids(game,pid=2).count('BT_159t'),2)
        self.play(game)
        self.assertEqual(self.ids(game).count('DAL_751t'),5)
        self.assertEqual(len(self.ids(game,pid=2)),7)
        self.portable(game)

    def test_spellburst_and_combo_each_work_once(self):
        game = self.game(('SCH_145','GDB_870','fixture.ping','fixture.ping'))
        self.play(game)
        e = self.play(game)
        self.assertEqual(e.attack,3)
        self.assertIn(Keyword.STEALTH,e.keywords)
        for _ in range(2):
            self.play(game,game.state.players[2].hero_id)
        self.assertEqual(game.state.entities[e.id].attack,5)
        self.portable(game)
        game = self.game(('GDB_226','fixture.ping','fixture.kill'),enemy=('LOOT_137',))
        e = self.play(game)
        self.play(game,game.state.players[2].hero_id)
        self.play(game,e.id)
        self.assertEqual(self.cards(game,pid=2)[0].health,6)
        self.portable(game)

    def test_hand_buffs_discounts_and_upgrades(self):
        game = self.game(('fixture.kill','fixture.kill','AT_020','CORE_CS2_029'), ('BOT_443','WORK_015'))
        for _ in range(2):
            self.play(game,self.cards(game)[0].id)
        card,spell = self.cards(game,'hand')
        self.assertEqual((card.attack,card.health), (7,9))
        self.assertEqual(quote_cost(game.state,self.registry,card).amount,1)
        self.assertEqual(quote_cost(game.state,self.registry,spell).amount,4)
        game = self.game(('BT_728','DMF_247'))
        self.play(game)
        upgraded = self.play(game)
        self.assertEqual(upgraded.card_id,'DMF_247t')
        self.assertIn(Keyword.LIFESTEAL,upgraded.keywords)
        game = self.game(('fixture.kill',)*3 + ('REV_244',), ('AT_042',)*3)
        for _ in range(3):
            self.play(game, self.cards(game)[0].id)
        self.play(game)
        self.assertEqual(self.ids(game),['REV_244t']*3)
        self.portable(game)

    def test_awaken_effects_and_dormant_end_trigger(self):
        for cid in ('BT_127','BT_305','TOY_647','BT_211'):
            with self.subTest(cid=cid):
                game = self.game((cid,'AT_020'), deck=('fixture.draw',)*2,
                                 other=PlayerSetup('HERO_06',deck=('AT_042',)*2))
                self.play(game)
                for _ in range(2):
                    game.apply(EndTurn(1))
                    game.apply(EndTurn(2))
                self.assertTrue(self.cards(game)[0].active)
                e = self.cards(game,'hand')[0]
                if cid == 'BT_127':
                    self.assertEqual(quote_cost(game.state,self.registry,e).amount,2)
                elif cid == 'BT_305':
                    self.assertEqual((e.attack,e.health),(8,10))
                else:
                    damage = 6 if cid=='TOY_647' else self.registry.card(cid).attack
                    self.assertEqual(game.state.entities[game.state.players[2].hero_id].health,30-damage)
                self.portable(game)

    def test_hero_attack_history_and_friendly_target(self):
        game = self.game(('ONY_005tc5','BT_496','WORK_009'),enemy=('BT_726t',))
        self.play(game)
        game.apply(Attack(1,game.state.players[1].hero_id,game.state.players[2].hero_id))
        e = self.play(game)
        self.assertEqual(e.attack,4)
        self.assertIn(Keyword.RUSH,e.keywords)
        with self.assertRaises(IllegalAction):
            self.play(game,self.cards(game,pid=2)[0].id)
        self.play(game,e.id)
        self.assertIn(Keyword.LIFESTEAL,game.state.entities[e.id].keywords)
        self.portable(game)
