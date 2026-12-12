import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

from profile_quality_gate import contrast, run
from profile_online_links import collect, check, github_source_url, summarize, exit_status


class ProfileQualityTests(unittest.TestCase):
    def test_static_quality(self):
        result = run()
        self.assertEqual(result['status'], 'pass')
        self.assertLessEqual(result['active_artwork_bytes'], result['budget_bytes'])
        self.assertEqual(len(result['contrast_pairs']), 12)

    def test_minimal_public_profile(self):
        result = run()
        self.assertEqual(result['public_readme_audit']['image_count'], 2)
        self.assertEqual(result['public_readme_audit']['local_artwork_count'], 7)
        self.assertLessEqual(result['public_readme_audit']['artwork_bytes'], 20000)
        self.assertGreaterEqual(result['public_readme_audit']['checked_links'], 15)
        public = (ROOT / 'README.md').read_text(encoding='utf-8')
        self.assertIn('Build with intent. Verify with evidence.', public)
        self.assertNotIn('Hi, I\'m', public)
        self.assertIn('assets/profile-v6/signature-light.svg', public)
        self.assertNotIn('raw.githubusercontent.com', public)
        self.assertIn('## Open source & writing', public)
        self.assertTrue(public.startswith('# Parsa Emami\n\n**Software Engineer**'))
        self.assertLess(public.index('#passport'), public.index('<picture>'))
        self.assertIn('Get v1.0.0', public)
        self.assertIn('not a tagged release', public)
        self.assertLessEqual(result['public_readme_audit']['capture_bytes'], 45000)
        self.assertIn('[More projects and starter issues](PROJECTS.md)', public)
        self.assertIn('The viewer displays claims', public)

    def test_contrast_threshold(self):
        self.assertAlmostEqual(contrast('#000000', '#ffffff'), 21)
        self.assertLess(contrast('#c94040', '#f5f4ef'), 4.5)
        self.assertGreaterEqual(contrast('#b83232', '#f5f4ef'), 4.5)

    def test_online_collection_includes_badges_and_evidence(self):
        urls = collect()
        self.assertTrue(any('/badge.svg?branch=main' in url for url in urls))
        self.assertTrue(any('/docs/evidence/C40.json' in url for url in urls))
        self.assertIn('https://parsaaemm.dev/resume/', urls)

    def test_github_blob_source_fallback_is_not_browser_acceptance(self):
        url = 'https://github.com/Parsa-Emami/Attestara/blob/main/docs/release/ARTIFACTS.md'
        source = 'https://raw.githubusercontent.com/Parsa-Emami/Attestara/main/docs/release/ARTIFACTS.md'
        def probe(target, method):
            return (200 if target == source else 503), target
        row = check(url, probe=probe, sleep=lambda _: None)
        self.assertEqual(row['result'], 'inconclusive')
        self.assertTrue(row['source_probe']['content_reachable'])
        report = summarize([row])
        self.assertEqual(report['source_only_reachable'], 1)
        self.assertFalse(report['all_verified'])
        self.assertEqual(exit_status(report), 1)

    def test_no_fallback_for_confirmed_missing_or_untrusted_host(self):
        url = 'https://github.com/Parsa-Emami/Attestara/blob/main/docs/missing.md'
        self.assertEqual(check(url, probe=lambda target, method: (404, target), sleep=lambda _: None)['result'], 'broken')
        self.assertIsNone(github_source_url('https://github.com.evil.example/Parsa-Emami/Attestara/blob/main/x'))
        self.assertIsNone(github_source_url('https://github.com/Parsa-Emami/Attestara/blob/main/%2e%2e/x'))
        self.assertIsNone(github_source_url('https://github.com/Other/Attestara/blob/main/x'))
