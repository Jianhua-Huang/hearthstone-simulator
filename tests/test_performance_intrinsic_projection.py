"""Retained fee validation keeps original histories and never copies all state."""
from dataclasses import replace
import unittest
from unittest.mock import patch

import test_m5_owner_turn_history as fixtures
from hs_sim.engine import (CardDefinition, CardType, EndTurn, Game, IntrinsicCostSpec,
                           PlayCard, PlayerSetup, Scenario, SpellSchool)
from hs_sim.engine.intrinsic_costs import capture_intrinsic_stage, validate_intrinsic_history_prefix
from hs_sim.engine.model import GameState
from hs_sim.engine.serialization import state_to_dict


def retained(intrinsic):
    r = fixtures.registry()
    r.register_card(CardDefinition('priced', 'Priced', CardType.SPELL, cost=5,
        on_play='nothing', spell_school=SpellSchool.ARCANE, metadata=fixtures.metadata(),
        intrinsic_costs=(IntrinsicCostSpec(delta=-3),) if intrinsic else ()))
    g = Game.from_scenario(Scenario((
        PlayerSetup('hero1', hand=('arcane', 'frost', 'priced'), deck=('empty',)*6,
                    mana=10, max_mana=10),
        PlayerSetup('hero2', deck=('empty',)*6, mana=10, max_mana=10)), seed=17), r)
    arcane = next(i for i in g._state.players[1].hand if g._state.entities[i].card_id=='arcane')
    g.apply(PlayCard(1, arcane))
    g.apply(EndTurn(1))
    g.apply(EndTurn(2))
    fact = capture_intrinsic_stage(g._state, r, 1, 'priced', 5)
    frost = next(i for i in g._state.players[1].hand if g._state.entities[i].card_id=='frost')
    g.apply(PlayCard(1, frost))
    g.apply(EndTurn(1))
    g.apply(EndTurn(2))
    return g, fact


class IntrinsicProjectionPerformanceTests(unittest.TestCase):
    def test_live_quantities_and_retained_operands_cover_the_same_fields(self):
        from dataclasses import fields
        from hs_sim.engine.intrinsic_costs import _QUANTITY_RULES
        from hs_sim.engine.model import _QUANTITY_TYPES, IntrinsicCostStageFact
        declared = [field.name for field in fields(CardDefinition) if field.name.endswith('_cost')]
        self.assertCountEqual(declared, [name for name, _, _ in _QUANTITY_RULES])
        saved = [field.name for field in fields(IntrinsicCostStageFact) if field.default is None]
        self.assertEqual(saved, [name for name, _ in _QUANTITY_TYPES])
        self.assertEqual(saved, [name for _, name, _ in _QUANTITY_RULES])

    def test_invalid_quantity_types_are_not_ignored_even_for_plain_prices(self):
        from hs_sim.engine.model import _QUANTITY_TYPES
        _, fact = retained(False)
        for name, _ in _QUANTITY_TYPES:
            with self.subTest(name=name), self.assertRaises(ValueError):
                replace(fact, **{name: False})

    def test_original_prefix_accepts_real_later_progress_without_full_state_copy(self):
        for intrinsic in (False, True):
            with self.subTest(intrinsic=intrinsic):
                g, fact = retained(intrinsic)
                before = state_to_dict(g._state)
                with patch.object(GameState, '__deepcopy__', create=True,
                                  side_effect=AssertionError('entire state copied')):
                    validate_intrinsic_history_prefix(fact, g._state, g.registry)
                self.assertEqual(state_to_dict(g._state), before)

    def test_rejected_future_boundary_does_not_mutate_current_state(self):
        g, fact = retained(True)
        before = state_to_dict(g._state)
        changed = replace(fact, boundary=replace(fact.boundary,
            action=g._state.action_number+1))
        with self.assertRaises(ValueError):
            validate_intrinsic_history_prefix(changed, g._state, g.registry)
        self.assertEqual(state_to_dict(g._state), before)

    def test_rejected_history_omission_preserves_live_lists_and_opening(self):
        g, fact = retained(True)
        original = state_to_dict(g._state)
        # A captured boundary may not claim that genuine earlier plays vanished.
        changed = replace(fact, boundary=replace(fact.boundary, play_history_length=0))
        with self.assertRaises(ValueError):
            validate_intrinsic_history_prefix(changed, g._state, g.registry)
        self.assertEqual(state_to_dict(g._state), original)


if __name__ == '__main__':
    unittest.main()
