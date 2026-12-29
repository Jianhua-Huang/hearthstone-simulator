"""Content-builder templates return clones equivalent to fresh builds."""
import json
import os
import unittest
from pathlib import Path
from unittest.mock import patch

from hs_sim.engine import Game, CardClass, DeckSpec, build_templates
from hs_sim.engine.model import CardDefinition, CardType, Runes
from hs_sim.engine.sideboards import SideboardSpec

ROOT = Path(__file__).resolve().parents[1]


def fresh(build, *args, **kwargs):
    with patch.dict(os.environ, {'HS_SIM_BUILD_TEMPLATES': '0'}):
        return build(*args, **kwargs)


def play(fmt, steps=60):
    decks = json.loads((ROOT / 'web_ui/autoplay_decks.json').read_text(encoding='utf-8'))['decks']
    spec = lambda d: DeckSpec(d['hero_card_id'], d['hero_power_card_id'], CardClass(d['card_class']),
                              tuple(d['cards']), None if not d.get('runes') else Runes(**d['runes']),
                              tuple(SideboardSpec(b['source_card_id'], tuple(b['cards'])) for b in d.get('sideboards', [])))
    game = Game.from_decks(fmt.match_setup(tuple(spec(decks[k]) for k in sorted(decks)), seed=7, first_player=1),
                           fmt.registry)
    from hs_sim.engine import ResolutionError
    for _ in range(steps):
        if game._state.status != 'playing':
            break
        for action in game.legal_actions():
            if type(action).__name__ == 'Concede':
                continue
            try:
                game.apply(action)
                break
            except ResolutionError:
                continue
    return game.snapshot()


class BuildTemplateTests(unittest.TestCase):
    def test_representative_and_constructed_clones_match_fresh_builds(self):
        from hs_sim.engine.representative import build_registry as representative
        from hs_sim.cards import build_registry as constructed
        for build in (representative, constructed):
            with self.subTest(build=build.__module__):
                build()
                clone, other, original = build(), build(), fresh(build)
                for registry in (clone, original):
                    registry.freeze()
                self.assertEqual(clone.fingerprint(), original.fingerprint())
                self.assertIsNot(clone._cards, other._cards)
                self.assertIs(clone._cards[next(iter(clone._cards))], other._cards[next(iter(other._cards))])

    def test_clone_mutation_and_behaviour_closures_stay_private(self):
        from hs_sim.cards import build_registry
        build_registry()
        first, second = build_registry(), build_registry()
        first.register_card(CardDefinition('template_probe', 'Probe', CardType.MINION, attack=1, health=1))
        self.assertIn('template_probe', first.cards)
        self.assertNotIn('template_probe', second.cards)
        self.assertNotIn('template_probe', build_registry().cards)
        bound = [cell.cell_contents for cell in first._behaviors['engine.choose_one'].__closure__]
        self.assertIn(first, bound)
        self.assertNotIn(second, bound)

    def test_patched_inputs_force_a_fresh_build(self):
        from hs_sim.cards import constructed
        constructed.build_registry()
        with patch.object(constructed, 'CONTENT_VERSION', 'template-probe-version'):
            self.assertEqual(constructed.build_registry()._version, 'template-probe-version')
        self.assertEqual(constructed.build_registry()._version, constructed.CONTENT_VERSION)

    def test_standard_host_clone_plays_identically_to_a_fresh_host(self):
        from hs_sim.local_pool_format import build_cn37_local_pool_format as build
        build()
        clone, original = build(), fresh(build)
        self.assertEqual(clone.target_id, original.target_id)
        self.assertEqual(play(clone), play(original))

    def test_stdlib_patches_and_changed_data_files_force_a_fresh_build(self):
        import tempfile
        from unittest.mock import patch as mock_patch
        with tempfile.TemporaryDirectory() as folder:
            data = Path(folder) / 'input.json'
            data.write_text('{"value": 1}', encoding='utf-8')
            calls = []

            @build_templates.templated
            def builder():
                calls.append(1)
                return {'value': json.loads(data.read_text(encoding='utf-8'))['value']}
            self.assertEqual(builder()['value'], 1)
            self.assertEqual(builder()['value'], 1)
            self.assertEqual(len(calls), 1)
            original = Path.read_text
            corrupt = lambda path, *a, **k: original(path, *a, **k).replace('1', '7')
            with mock_patch.object(Path, 'read_text', corrupt):
                self.assertEqual(builder()['value'], 7)
            self.assertEqual(builder()['value'], 1)
            data.write_text('{"value": 22}', encoding='utf-8')
            os.utime(data, ns=(1, 1))
            self.assertEqual(builder()['value'], 22)

    def test_nested_cache_hit_propagates_input_to_enclosing_builders(self):
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            data = Path(folder) / 'input.txt'
            data.write_text('first', encoding='utf-8')
            calls = []

            @build_templates.templated
            def inner():
                calls.append('read')
                return data.read_text(encoding='utf-8')

            @build_templates.templated
            def middle():
                return (inner(),)

            @build_templates.templated
            def outer():
                return list(middle())

            self.assertEqual(inner(), 'first')
            self.assertEqual(middle(), ('first',))
            self.assertEqual(outer(), ['first'])
            self.assertEqual(calls, ['read'])
            data.write_text('updated data', encoding='utf-8')
            self.assertEqual(outer(), ['updated data'])
            self.assertEqual(calls, ['read', 'read'])

    def test_unsupported_objects_fall_back_to_fresh_builds(self):
        import threading
        calls = []

        @build_templates.templated
        def builder():
            calls.append(1)
            return {'lock': threading.Lock()}
        builder(); builder()
        self.assertEqual(len(calls), 2)

    def test_closure_defaults_attributes_and_partial_are_private_and_keep_aliases(self):
        from functools import partial
        calls = []

        @build_templates.templated
        def builder():
            calls.append(1)
            state = []

            def behavior(data=[], *, options=[]):
                return state, data, options

            behavior.source = state
            behavior.__annotations__ = {'data': state}
            bound = partial(behavior, state, options=state)
            bound.source = state
            return behavior, bound

        original, first, second = builder(), builder(), builder()
        self.assertEqual(len(calls), 1)
        for callback, bound in (original, first, second):
            state, data, options = callback()
            self.assertIs(callback.source, state)
            self.assertIs(callback.__annotations__['data'], state)
            self.assertIs(bound.func, callback)
            self.assertIs(bound.source, state)
            self.assertTrue(all(v is state for v in bound()))
            for field in state, data, options:
                self.assertEqual(field, [])
                field.append('private')

    def test_mutually_recursive_behaviors_capture_only_their_own_registry(self):
        @build_templates.templated
        def builder():
            registry = {}
            def first():
                return second, registry
            def second():
                return first, registry
            registry.update(first=first, second=second)
            return registry

        original = builder()
        for clone in (builder(), builder()):
            first, second = clone['first'], clone['second']
            self.assertIsNot(first, original['first'])
            self.assertIs(first()[0], second)
            self.assertIs(second()[0], first)
            self.assertIs(first()[1], clone)
            self.assertIs(second()[1], clone)

    def test_bound_method_and_mapping_keep_their_alias_through_an_owner_cycle(self):
        from types import MappingProxyType

        class Owner:
            def callback(self):
                return self

        @build_templates.templated
        def builder():
            owner = Owner()
            owner.alias = owner.callback
            mapping = {}
            view = MappingProxyType(mapping)
            mapping['view'] = view
            return owner.alias, owner, view

        original = builder()
        for callback, owner, view in (builder(), builder()):
            self.assertIsNot(owner, original[1])
            self.assertIs(callback(), owner)
            self.assertIs(callback, owner.alias)
            self.assertIsNot(view, original[2])
            self.assertIs(view['view'], view)


if __name__ == '__main__':
    unittest.main()
