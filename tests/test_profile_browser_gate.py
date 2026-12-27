import unittest

from tools.profile_browser_gate import ATTESTARA, SHOWCASE, WIDTHS, browser_failures, matches_asset


class TestProfileBrowserGate(unittest.TestCase):
    def case(self):
        return {
            'width': 360, 'theme': 'dark', 'http_status': 200, 'title': 'Hi, I’m Parsa Emami',
            'metrics': {
                'headings': ['Selected work', 'Open source'],
                'links': ['Portfolio', 'Résumé', 'LinkedIn', 'پارسا امامی', 'Backend Failure Atlas',
                          'See the comparison', 'Attestara', 'Inspect a release report', 'Demian',
                          'Three engineering decisions', 'More projects', 'Engineering evidence'],
                'overflowing': [], 'imageFailures': [], 'missingAlt': 0, 'imageCount': 2,
                'alts': [SHOWCASE['stack']['alt'], SHOWCASE['chart']['alt']],
                'naturalWidths': [404, 394], 'declaredWidths': ['404', '394'], 'imagesFit': True,
                'sources': [
                    ['https://github.com/Parsa-Emami/Parsa-Emami/raw/HEAD/assets/profile-v8/stack.svg', ''],
                    ['https://raw.githubusercontent.com/Parsa-Emami/Parsa-Emami/main/assets/profile-v8/upstream.svg', ''],
                ],
                'prefersDark': True, 'chartCollapsed': True, 'chartExpanded': True,
                'demoInFirstProject': True,
                'demoHref': 'https://parsa-emami.github.io/backend-failure-atlas/cases/bfa-001-duplicate-payment/index.html#evidence',
            },
        }

    def test_current_rendered_profile_satisfies_gate(self):
        self.assertEqual(len(WIDTHS), 8)
        for width, _ in WIDTHS:
            for theme in ('light', 'dark'):
                with self.subTest(width=width, theme=theme):
                    row = self.case()
                    row.update(width=width, theme=theme)
                    row['metrics']['prefersDark'] = theme == 'dark'
                    self.assertEqual(browser_failures(row), [])

    def test_old_link_labels_are_reported_precisely(self):
        row = self.case()
        row['metrics']['links'][:3] = ['Official portfolio', 'Résumé', 'LinkedIn / Contact']
        self.assertEqual(browser_failures(row), ['required-link-labels'])

    def test_missing_required_link(self):
        for label in ('Portfolio', 'Résumé', 'LinkedIn', 'پارسا امامی', 'Engineering evidence',
                      'Three engineering decisions', 'More projects', 'Inspect a release report'):
            with self.subTest(label=label):
                row = self.case()
                row['metrics']['links'].remove(label)
                self.assertEqual(browser_failures(row), ['required-link-labels'])

    def test_github_rewrites_preserve_asset_identity(self):
        path = SHOWCASE['stack']['path']
        source = 'https://github.com/Parsa-Emami/Parsa-Emami/raw/refs/heads/main/' + path
        proxy = 'https://camo.githubusercontent.com/opaque'
        self.assertTrue(matches_asset(source + '?raw=1', '', path))
        self.assertTrue(matches_asset(proxy, source, path))
        self.assertFalse(matches_asset(proxy, '', path))
        self.assertFalse(matches_asset(source.replace('github.com', 'example.org'), source, path))
        self.assertFalse(matches_asset(source.replace('Parsa-Emami/', 'other/'), '', path))
        self.assertFalse(matches_asset(source, '', SHOWCASE['chart']['path']))

    def test_both_images_have_the_correct_source_width_and_alt(self):
        for index in (0, 1):
            for name, field, replacement in [
                ('image-widths', 'naturalWidths', 760),
                ('image-declared-widths', 'declaredWidths', '440'),
                ('image-alt-content', 'alts', 'wrong'),
                ('image-sources', 'sources', ['https://example.org/unexpected.svg', '']),
            ]:
                with self.subTest(name=name, index=index):
                    row = self.case()
                    row['metrics'][field][index] = replacement
                    self.assertEqual(browser_failures(row), [name])

    def test_all_existing_invariants_still_reject_regressions(self):
        cases = {
            'section-headings': ('headings', ['Selected work']),
            'horizontal-overflow': ('overflowing', ['P']),
            'image-load': ('imageFailures', ['stack']),
            'image-alt-present': ('missingAlt', 1),
            'image-count': ('imageCount', 1),
            'image-fit': ('imagesFit', False),
            'color-scheme': ('prefersDark', False),
            'demo-visibility-order': ('demoInFirstProject', False),
            'demo-target': ('demoHref', ATTESTARA + '#passport'),
            'chart-initially-collapsed': ('chartCollapsed', False),
            'chart-expanded': ('chartExpanded', False),
        }
        for name, (field, invalid) in cases.items():
            with self.subTest(name=name):
                row = self.case()
                row['metrics'][field] = invalid
                self.assertEqual(browser_failures(row), [name])

        row = self.case()
        row['metrics']['links'].reverse()
        self.assertEqual(browser_failures(row), ['featured-link-order'])

        for name, field, invalid in [
            ('http-status', 'http_status', 503), ('title', 'title', 'Wrong'),
        ]:
            with self.subTest(name=name):
                row = self.case()
                row[field] = invalid
                self.assertEqual(browser_failures(row), [name])


if __name__ == '__main__':
    unittest.main()
