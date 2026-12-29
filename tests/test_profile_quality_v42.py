import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

from profile_quality_gate import check_artwork, contrast, run
from upstream_chart import slices, render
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
        stats = result['public_readme_audit']
        self.assertEqual(stats['local_artwork_count'], 2)
        self.assertLessEqual(stats['artwork_bytes'], 20000)
        self.assertGreaterEqual(stats['checked_links'], 20)
        self.assertLessEqual(stats['capture_bytes'], 45000)
        public = (ROOT / 'README.md').read_text(encoding='utf-8')
        self.assertIn('assets/profile-v8/stack.svg', public)
        self.assertIn('assets/profile-v8/upstream.svg', public)
        self.assertNotIn('raw.githubusercontent.com', public)
        self.assertTrue(public.startswith('<h1 align="center">Hi, I’m Parsa Emami</h1>'))
        self.assertIn('<strong>Software Engineer</strong>', public)
        self.assertIn('پارسا امامی', public)
        self.assertIn('[More projects](PROJECTS.md)', public)
        self.assertLess(public.index('#passport'), public.index('<details>'))
        self.assertEqual(public.count('<details>'), 1)
        cases = (ROOT / 'CASE-STUDIES.md').read_text(encoding='utf-8')
        self.assertIn('signer trust', cases)
        self.assertIn('production estimate', cases)
        self.assertIn('v1.0.0', (ROOT / 'REPRODUCE.md').read_text(encoding='utf-8'))

    def test_public_artwork_rejects_remote_and_undescribed_substitutes(self):
        public = (ROOT / 'README.md').read_text(encoding='utf-8')
        cfg = json.loads((ROOT / 'data/showcase.json').read_text(encoding='utf-8'))
        for key in ('stack', 'chart'):
            for field in ('path', 'alt', 'width'):
                bad = public.replace(str(cfg[key][field]), 'https://example.org/asset.svg')
                with self.subTest(key=key, field=field), self.assertRaises(ValueError):
                    check_artwork(bad, cfg)

    def test_upstream_chart_has_the_same_totals_as_the_reviewed_links(self):
        cases = (ROOT / 'CASE-STUDIES.md').read_text(encoding='utf-8')
        self.assertEqual(slices(cases), [('php-amqplib', 3), ('unslop', 3), ('GeoSynapse', 2),
                                         ('PHP-DI', 2), ('5 other projects', 6)])
        public = (ROOT / 'README.md').read_text(encoding='utf-8')
        self.assertIn('16 merged pull requests across 9 projects', public)
        self.assertIn('](CASE-STUDIES.md#contributions-accepted-upstream)', public)
        self.assertIn('## Contributions accepted upstream', cases)
        self.assertEqual(render(cases).count('<path '), 5)
        self.assertGreater(contrast('#f4f8ff', '#101b30'), 4.5)
        with self.assertRaisesRegex(ValueError, 'Duplicate PR'):
            slices(cases.replace('unslop/pull/91', 'unslop/pull/92'))
        with self.assertRaisesRegex(ValueError, 'No merged pull requests'):
            slices('## Contributions accepted upstream\n')

    def test_contrast_threshold(self):
        self.assertAlmostEqual(contrast('#000000', '#ffffff'), 21)
        self.assertLess(contrast('#c94040', '#f5f4ef'), 4.5)
        self.assertGreaterEqual(contrast('#b83232', '#f5f4ef'), 4.5)

    def test_online_collection_includes_badges_and_evidence(self):
        urls = collect()
        self.assertTrue(any('/badge.svg?branch=main' in url for url in urls))
        self.assertTrue(any('/docs/evidence/C40.json' in url for url in urls))
        self.assertIn('https://parsaaemm.dev/resume/', urls)
        self.assertIn('https://github.com/PHP-DI/PHP-DI/pull/927', urls)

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
