import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

from profile_quality_gate import contrast, run
from profile_online_links import collect


class ProfileQualityTests(unittest.TestCase):
    def test_static_quality(self):
        result = run()
        self.assertEqual(result['status'], 'pass')
        self.assertLessEqual(result['active_artwork_bytes'], result['budget_bytes'])
        self.assertEqual(len(result['contrast_pairs']), 12)

    def test_contrast_threshold(self):
        self.assertAlmostEqual(contrast('#000000', '#ffffff'), 21)
        self.assertLess(contrast('#c94040', '#f5f4ef'), 4.5)
        self.assertGreaterEqual(contrast('#b83232', '#f5f4ef'), 4.5)

    def test_online_collection_includes_badges_and_evidence(self):
        urls = collect()
        self.assertTrue(any('/badge.svg?branch=main' in url for url in urls))
        self.assertTrue(any('/docs/evidence/C40.json' in url for url in urls))
        self.assertIn('https://parsaaemm.dev/resume/', urls)
