"""Local evidence that is not distributed with the repository.

The client extraction (data/extracted/cards.json) is ignored by Git. Tests that
compare pinned records with it skip explicitly in a clean checkout instead of
failing on a missing file or silently passing.
"""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLIENT_CARDS = ROOT / 'data/extracted/cards.json'


def client_cards_path():
    if not CLIENT_CARDS.exists():
        raise unittest.SkipTest('requires the local client extraction data/extracted/cards.json (not distributed)')
    return CLIENT_CARDS


def response_path(recorded):
    """A pinned official response cache, mapped from its historical outputs/ path.

    Migrated caches live under data/reference; the rest are local evidence only.
    """
    from hs_sim.reference_inputs import reference_path
    path = reference_path(recorded)
    if not path.exists():
        raise unittest.SkipTest(f'requires local official response cache {recorded} (not distributed)')
    return path

