"""Record memo and template reuse never hide a changed definition or patch."""
from dataclasses import replace
from types import SimpleNamespace
import os
import unittest
from unittest.mock import patch

from hs_sim.engine import CardDefinition, CardType, CostAuraSpec, CostSpec, Registry, build_templates, record_memo
from hs_sim.engine import intrinsic_costs
from hs_sim.engine.registry_identity import RegistryInventoryGuard


def tiny():
    r = Registry('record-memo-probe')
    r.register_card(CardDefinition('hero', 'Hero', CardType.HERO, health=30))
    r.register_card(CardDefinition('aura', 'Aura', CardType.MINION, health=2,
                                   cost_auras=(CostAuraSpec(CostSpec(delta=1)),)))
    return r


def without_memo(action):
    with patch.dict(os.environ, {'HS_SIM_RECORD_MEMO': '0'}):
        return action()


def guard_content(guard):
    return (sorted(guard.roots), sorted(id(v) for v, _, _ in guard.records),
            sorted((tuple(map(id, (k for k, _ in items))), len(items)) for _, items in guard.dicts),
            sorted(guard.enums))


class RecordMemoTests(unittest.TestCase):
    def setUp(self):
        record_memo.clear()
        self.addCleanup(record_memo.clear)

    def test_constructed_registry_validation_fingerprint_and_guard_match_plain_path(self):
        from hs_sim.cards import build_registry
        plain = without_memo(build_registry)
        expected = without_memo(plain.fingerprint)
        without_memo(plain.freeze)
        for _ in range(2):  # cold memo, then reused records
            r = build_registry()
            r.validate()
            r.freeze()
            self.assertEqual(r.fingerprint(), expected)
            self.assertEqual(guard_content(r._identity_guard)[1:],
                             guard_content(without_memo(lambda: RegistryInventoryGuard.capture(r)))[1:])
            self.assertTrue(r._identity_unchanged())

    def test_small_inventories_skip_the_memo(self):
        self.assertIsNone(record_memo.scope(record_memo.MIN_RECORDS - 1))
        self.assertIsNotNone(record_memo.scope(record_memo.MIN_RECORDS))

    def test_runtime_material_guards_never_consult_the_memo(self):
        with patch.object(record_memo, 'scope', side_effect=AssertionError('memo on runtime path')):
            self.assertIsNotNone(RegistryInventoryGuard.capture(SimpleNamespace(value=(1, 'a'))))


@patch.object(record_memo, 'MIN_RECORDS', 0)
class ForcedRecordMemoTests(unittest.TestCase):
    """Tiny registries with the memo forced on, mirroring the identity tests."""
    def setUp(self):
        record_memo.clear()
        self.addCleanup(record_memo.clear)

    def warm(self):
        r = tiny()
        r.validate()
        r.freeze()
        return r, r.fingerprint()

    def test_nested_record_changed_in_place_is_recomputed(self):
        r, old = self.warm()
        object.__setattr__(r.card('aura').cost_auras[0].cost, 'delta', 2)
        expected = tiny()
        object.__setattr__(expected.card('aura').cost_auras[0].cost, 'delta', 2)
        self.assertEqual(r.fingerprint(), without_memo(expected.fingerprint))
        self.assertNotEqual(r.fingerprint(), old)

    def test_equal_boolean_cannot_reuse_integer_verdict(self):
        r, _ = self.warm()
        object.__setattr__(r.card('aura').cost_auras[0].cost, 'delta', True)
        with self.assertRaises(ValueError):
            r.validate()
        with self.assertRaises(ValueError):
            r.fingerprint()

    def test_replaced_definition_is_validated(self):
        r, _ = self.warm()
        other = tiny()
        other._cards['aura'] = replace(other.card('aura'), cost=True)
        with self.assertRaises(ValueError):
            other.validate()

    def test_patched_validator_runs_for_memoized_definitions(self):
        r, _ = self.warm()
        other, calls = tiny(), []
        def check(card):
            calls.append(card.id)
        with patch.object(intrinsic_costs, 'validate_definition_intrinsics', check):
            other.validate()
        self.assertEqual(sorted(calls), ['aura', 'hero'])

    def test_renamed_field_is_not_hidden(self):
        r, _ = self.warm()
        field = CostSpec.__dataclass_fields__['delta']
        original = field.name
        try:
            field.name = 'missing_delta'
            with self.assertRaises((AttributeError, ValueError)):
                tiny().fingerprint()
        finally:
            field.name = original


class TemplateFunctionEquivalenceTests(unittest.TestCase):
    def test_reapplied_patch_reuses_template_and_other_closure_rebuilds(self):
        calls = []
        @build_templates.templated
        def build():
            calls.append(1)
            return {'value': intrinsic_costs.validate_definition_intrinsics(None)}
        def patched(marker):
            return patch.object(intrinsic_costs, 'validate_definition_intrinsics', lambda card: marker)
        with patched('a'):
            first = build()
        with patched('a'):
            second = build()
        self.assertEqual((first, second, len(calls)), ({'value': 'a'}, {'value': 'a'}, 1))
        with patched('b'):
            self.assertEqual(build(), {'value': 'b'})
        self.assertEqual(len(calls), 2)

    def test_equivalence_requires_same_code_and_closure(self):
        make = lambda marker: (lambda: marker)
        same = build_templates._equivalent_function
        self.assertTrue(same(make(1), make(1)))
        self.assertFalse(same(make(1), make(True)))
        self.assertFalse(same(make(1), lambda: 1))
        probe = make(1)
        probe.extra = 1
        self.assertFalse(same(probe, make(1)))


if __name__ == '__main__':
    unittest.main()