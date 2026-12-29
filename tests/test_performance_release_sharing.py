"""Release structural sharing: immutable records only, mutable state detached.

Covers the release-only shared immutability verdicts, transaction/proof
copies, player ledger forks, read-only wire reuse and the observation cache.
Debug keeps full copies and fresh observations throughout.
"""
import gc
import json
import unittest
from dataclasses import dataclass

from hs_sim.engine import Game
from hs_sim.engine.runtime_copy import SHARED_IMMUTABLE_RECORDS, deepcopy, release_copy
from hs_sim.engine.runtime_queries import query_materials, share_immutable_records


@dataclass(frozen=True)
class _Row:
    value: object


@dataclass
class _Box:
    value: object


_Row.__module__ = _Box.__module__ = 'hs_sim.engine.test_release_sharing_records'


def _native_records():
    """Register the two record classes as if they were engine records."""
    import sys, types
    module = types.ModuleType('hs_sim.engine.test_release_sharing_records')
    module._Row, module._Box = _Row, _Box
    _Row.__qualname__ = _Row.__name__ = '_Row'
    _Box.__qualname__ = _Box.__name__ = '_Box'
    sys.modules[module.__name__] = module
    return module


def standard_game(mode='release'):
    from hs_sim.engine import MatchSetup
    from hs_sim.engine.representative import build_registry
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    config = MatchSetup.from_dict(json.loads((root / 'examples/matches/constructed.json').read_text(encoding='utf-8')))
    return Game.from_decks(config, build_registry(), mode=mode)


def advance(game, steps, *, settle=True):
    """Deterministic native play; settles any pending choice at the end."""
    from hs_sim.engine import ResolutionError
    from hs_sim.engine.actions import EndTurn, SelectChoice
    def step():
        actions = [a for a in game.legal_actions() if type(a).__name__ != 'Concede']
        choices = [a for a in actions if type(a) is SelectChoice]
        plays = [a for a in actions if type(a).__name__ in ('PlayCard', 'Attack', 'UseHeroPower')]
        ends = [a for a in actions if type(a) is EndTurn]
        for action in choices or (plays + ends):
            try:
                game.apply(action)
                return
            except ResolutionError:
                continue
        raise AssertionError('No executable action')
    for _ in range(steps):
        if game._state.status != 'playing':
            return game
        step()
    while settle and game._state.status == 'playing' and game._state.pending_choice is not None:
        step()
    return game


class SharedVerdictTests(unittest.TestCase):
    def setUp(self):
        _native_records()

    def test_only_deeply_immutable_native_records_are_shared(self):
        scope = SHARED_IMMUTABLE_RECORDS.scope()
        plain, nested, holds_list = _Row(1), _Row((_Row('a'), 2)), _Row([1])
        source = [plain, nested, holds_list, _Box(plain), (plain, nested), frozenset((1, 2))]
        copied = deepcopy(source, _immutable=scope)
        self.assertIsNot(copied, source)
        self.assertIs(copied[0], plain)
        self.assertIs(copied[1], nested)
        self.assertIsNot(copied[2], holds_list)
        self.assertIsNot(copied[2].value, holds_list.value)
        self.assertIsNot(copied[3], source[3])
        self.assertIs(copied[3].value, plain)
        self.assertIs(copied[4], source[4])
        self.assertIs(copied[5], source[5])
        copied[2].value.append(9)
        self.assertEqual(holds_list.value, [1])

    def test_verdicts_die_with_their_records(self):
        scope = SHARED_IMMUTABLE_RECORDS.scope()
        row = _Row('x'); identity = id(row)
        self.assertTrue(scope.contains(row))
        self.assertIn(identity, SHARED_IMMUTABLE_RECORDS._records)
        del row; gc.collect()
        self.assertNotIn(identity, SHARED_IMMUTABLE_RECORDS._records)

    def test_finished_copy_releases_nested_state_and_container_members(self):
        import weakref
        from hs_sim.engine.model import GameState
        state, row = GameState({}, {}), _Row(42)
        state_ref, row_ref = weakref.ref(state), weakref.ref(row)
        original = ((state,), frozenset((row,)))
        copied = release_copy(original)
        self.assertIsNot(copied[0][0], state)
        self.assertIs(copied[1], original[1])
        del original, copied, state, row
        gc.collect()
        self.assertIsNone(state_ref())
        self.assertIsNone(row_ref())

    def test_global_cache_does_not_retain_temporary_extension_classes(self):
        import weakref
        class Local:
            pass
        cls = weakref.ref(Local)
        self.assertFalse(SHARED_IMMUTABLE_RECORDS.scope().contains(Local()))
        del Local
        gc.collect()
        self.assertIsNone(cls())

    def test_plain_deepcopy_outside_release_scope_detaches_everything(self):
        row = _Row(('a', 1))
        self.assertFalse(share_immutable_records())
        self.assertIsNot(deepcopy([row])[0], row)


class ReleaseTransactionTests(unittest.TestCase):
    def test_release_transaction_shares_history_rows_but_detaches_mutable_state(self):
        game = advance(standard_game(), 12)
        self.assertTrue(game._state.play_history)
        saved = game.snapshot()
        working = game._clone(transfer_proofs=True)
        self.assertIs(working._state.play_history[0], game._state.play_history[0])
        self.assertIsNot(working._state.play_history, game._state.play_history)
        self.assertIsNot(working._state.entities, game._state.entities)
        working._state.play_history.clear()
        working._state.players[1].hand.clear()
        for entity in working._state.entities.values():
            entity.damage += 3
            entity.keywords.add('private')
        events = working._information.players[1].events
        self.assertIsNot(events, game._information.players[1].events)
        if events:
            self.assertIs(events[0], game._information.players[1].events[0])
        events.clear()
        working._information.players[1].refs.clear()
        self.assertEqual(game.snapshot(), saved)

    def test_debug_and_public_clones_detach_history_rows(self):
        game = advance(standard_game(), 12)
        public = game.clone()
        self.assertIsNot(public._state.play_history[0], game._state.play_history[0])
        game.runtime_mode = 'debug'
        working = game._clone(transfer_proofs=True)
        self.assertIsNot(working._state.play_history[0], game._state.play_history[0])

    def test_native_registry_scope_shares_and_extension_mechanics_do_not(self):
        from hs_sim.engine.resolver import default_mechanics
        from hs_sim.engine.spell_acceptance import FinishSpellAcceptance, finish
        game = advance(standard_game(), 12)
        with query_materials(game):
            self.assertTrue(share_immutable_records())
            self.assertIs(deepcopy(game._state).play_history[0], game._state.play_history[0])
        game.runtime_mode = 'debug'
        with query_materials(game):
            self.assertFalse(share_immutable_records())
        game.runtime_mode = 'release'
        mechanics = default_mechanics('release-sharing-extension-v1')
        mechanics.replace(FinishSpellAcceptance, lambda r, e: finish(r, e)); mechanics.freeze()
        game.mechanics = mechanics
        with query_materials(game):
            self.assertFalse(share_immutable_records())
            self.assertIsNot(deepcopy(game._state).play_history[0], game._state.play_history[0])

    def test_release_and_debug_matches_stay_identical(self):
        release, debug = advance(standard_game(), 40), advance(standard_game('debug'), 40)
        self.assertEqual(release.snapshot(), debug.snapshot())
        self.assertEqual(release.state_hash(), debug.state_hash())
        for viewer in (1, 2):
            self.assertEqual(release.for_player(viewer).legal_actions(), debug.for_player(viewer).legal_actions())
            self.assertEqual(release.player_events(viewer), debug.player_events(viewer))


class ObservationCacheTests(unittest.TestCase):
    def test_repeated_release_observations_are_equal_and_independent(self):
        game = advance(standard_game(), 6)
        port = game.for_player(1)
        first = port.observe()
        first['observation']['players'][0]['hand'].clear()
        second, third = port.observe(), port.legal_actions()
        self.assertEqual(second['revision'], third['revision'])
        self.assertTrue(second['observation']['players'][0]['hand'])
        self.assertEqual(second['observation'], game.for_player(1).observe()['observation'])
        fresh = game.clone(); fresh._invalidate_observations()
        self.assertEqual(fresh.for_player(1).observe(), second)

    def test_commit_changes_observation_and_debug_never_caches(self):
        game = advance(standard_game(), 2)
        port = game.for_player(game._state.active_player)
        before = port.legal_actions()
        reply = port.submit({'revision': before['revision'], 'action': {'type': 'end_turn'}})
        self.assertTrue(reply['accepted'])
        self.assertNotEqual(reply['revision'], before['revision'])
        self.assertEqual(port.observe()['revision'], reply['revision'])
        game.runtime_mode = 'debug'
        cached = game._observation_cache
        first = port.observe()
        game._state.players[game._state.active_player].mana = 0
        self.assertNotEqual(port.observe()['revision'], first['revision'])
        self.assertIs(game._observation_cache, cached)

    def test_in_place_host_edit_requires_invalidation_in_release(self):
        game = advance(standard_game(), 2)
        viewer = game._state.active_player
        port = game.for_player(viewer)
        old = port.observe()
        game._state.players[viewer].mana = 0
        game._invalidate_observations()
        self.assertNotEqual(port.observe()['revision'], old['revision'])


class NativeOwnershipMemoTests(unittest.TestCase):
    def test_handler_replacement_is_seen_on_every_call(self):
        from hs_sim.engine.continuations import native_work_ownership
        from hs_sim.engine.resolver import default_mechanics
        from hs_sim.engine.spell_acceptance import FinishSpellAcceptance, finish
        mechanics = default_mechanics('release-ownership-memo-v1')
        self.assertTrue(native_work_ownership(mechanics))
        mechanics.replace(FinishSpellAcceptance, lambda r, e: finish(r, e))
        self.assertFalse(native_work_ownership(mechanics))
        mechanics.replace(FinishSpellAcceptance, finish)
        self.assertTrue(native_work_ownership(mechanics))


if __name__ == '__main__':
    unittest.main()
