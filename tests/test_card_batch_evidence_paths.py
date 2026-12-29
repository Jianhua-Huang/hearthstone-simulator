"""Recorded evidence paths resolve against this checkout on any machine."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import card_batch
from tools.card_batch import MissingLocalEvidence, evidence_path


class EvidencePathTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.tmp = Path(temp.name).resolve()
        self.root = self.tmp / 'this-checkout'
        (self.root / 'outputs' / 'batch').mkdir(parents=True)
        (self.root / 'data' / 'reference' / 'migrated').mkdir(parents=True)
        (self.root / 'outputs' / 'batch' / 'local.json').write_text('{}', encoding='utf-8')
        (self.root / 'data' / 'reference' / 'migrated' / 'moved.json').write_text('{}', encoding='utf-8')
        patcher = patch.object(card_batch, 'ROOT', self.root)
        patcher.start()
        self.addCleanup(patcher.stop)

    def foreign_checkout(self, relative):
        other = self.tmp / 'other-checkout'
        (other / 'hs_sim').mkdir(parents=True, exist_ok=True)
        (other / 'tools').mkdir(exist_ok=True)
        (other / 'tools' / 'card_batch.py').write_text('', encoding='utf-8')
        target = other / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text('{"foreign": true}', encoding='utf-8')
        return target

    def test_windows_and_posix_records_map_to_this_checkout(self):
        expected = self.root / 'outputs' / 'batch' / 'local.json'
        for recorded in (r'C:\Users\someone\ws\outputs\batch\local.json',
                         '/Users/someone/ws/outputs/batch/local.json', 'outputs/batch/local.json'):
            with self.subTest(recorded=recorded):
                self.assertEqual(evidence_path(recorded), expected)

    def test_migrated_inputs_resolve_through_data_reference(self):
        self.assertEqual(evidence_path(r'C:\ws\outputs\migrated\moved.json'),
                         self.root / 'data' / 'reference' / 'migrated' / 'moved.json')

    def test_another_checkout_is_never_read(self):
        foreign = self.foreign_checkout('outputs/only-there/cache.json')
        with self.assertRaises(MissingLocalEvidence):
            evidence_path(str(foreign))

    def test_existing_file_outside_any_checkout_is_used_as_given(self):
        temp = self.tmp / 'tool-run' / 'outputs' / 'related-01' / 'result.json'
        temp.parent.mkdir(parents=True)
        temp.write_text('{}', encoding='utf-8')
        self.assertEqual(evidence_path(str(temp)), temp)

    def test_missing_local_evidence_is_explicit_skip_and_file_error(self):
        with self.assertRaises(MissingLocalEvidence) as caught:
            evidence_path(r'C:\ws\outputs\nowhere\response.json')
        self.assertIsInstance(caught.exception, FileNotFoundError)
        self.assertIsInstance(caught.exception, unittest.SkipTest)
        self.assertIn('outputs/nowhere/response.json', str(caught.exception))

    def test_missing_repository_data_is_not_skipped(self):
        self.assertEqual(evidence_path(r'C:\ws\data\absent.json'), self.root / 'data' / 'absent.json')


if __name__ == '__main__':
    unittest.main()