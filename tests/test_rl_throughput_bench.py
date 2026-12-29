"""Behaviour comparisons must retain failed submissions and complete workloads."""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from tools.rl_throughput_bench import _digest, _game_quality, compare


class BenchmarkTests(unittest.TestCase):
    def test_retry_cannot_turn_rejection_into_a_clean_finish(self):
        failure = dict(actor=1, accepted=False, action={'type': 'end_turn'}, error='unsupported')
        accepted = dict(accepted=True)
        result = _game_quality('finished', [accepted, failure, accepted])
        self.assertFalse(result['finished_without_rejection'])
        self.assertEqual(result['rejected_submissions'], 1)
        self.assertEqual(result['first_rejection']['attempt'], 2)
        self.assertTrue(_game_quality('finished', [accepted])['finished_without_rejection'])
        self.assertFalse(_game_quality('stuck', [])['finished_without_rejection'])

    def test_compare_requires_same_host_seeds_and_intact_strict_trace(self):
        trace = [dict(accepted=True)]
        game = dict(seed=1, steps=1, status='finished', trace=trace,
                    trace_digest=_digest(trace), final_state_hash='end')
        report = dict(seeds=[1], games=[game], mode='release', host='match',
                      strict=True, total_steps=1, engine_seconds=1.0)
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()):
            a, b = Path(folder) / 'a.json', Path(folder) / 'b.json'
            a.write_text(json.dumps(report), encoding='utf-8')
            self.assertEqual(compare(a, a), 0)
            for change in (dict(host='format'), dict(games=[]), dict(games=[dict(game, trace=[])])):
                b.write_text(json.dumps(dict(report, **change)), encoding='utf-8')
                with self.assertRaises(ValueError):
                    compare(a, b)
            b.write_text(json.dumps(dict(report, games=[dict(game, final_state_hash='changed')])),
                         encoding='utf-8')
            self.assertEqual(compare(a, b), 1)
