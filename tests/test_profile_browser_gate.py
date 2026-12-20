import unittest

from tools.profile_browser_gate import ATTESTARA, SHOWCASE, browser_failures


class TestProfileBrowserGate(unittest.TestCase):
    def case(self):
        return {
            'width': 360, 'theme': 'dark', 'http_status': 200, 'title': 'Parsa Emami',
            'metrics': {
                'links': ['Official portfolio', 'Résumé', 'LinkedIn', 'Engineering evidence',
                          'Run the Attestara walkthrough', 'OWASP ASVS proposal',
                          'Attestara', 'Demian', 'Backend Failure Atlas'],
                'overflowing': [], 'imageFailures': [], 'missingAlt': 0, 'imageCount': 2,
                'skills': ['Build with intent. Verify with evidence. PE monogram.',
                           SHOWCASE['capture']['alt']],
                'heroWidth': 360, 'heroMatchesSource': True, 'prefersDark': True,
                'demoBeforeHero': True, 'demoHref': ATTESTARA + '#passport',
            },
        }

    def test_current_rendered_profile_satisfies_gate(self):
        self.assertEqual(browser_failures(self.case()), [])

    def test_old_link_labels_are_reported_precisely(self):
        row = self.case()
        row['metrics']['links'][:3] = ['Portfolio', 'Résumé', 'LinkedIn / Contact']
        self.assertEqual(browser_failures(row), ['required-link-labels'])

    def test_all_existing_invariants_still_reject_regressions(self):
        cases = {
            'horizontal-overflow': ('overflowing', ['P']),
            'image-load': ('imageFailures', ['hero']),
            'image-alt-present': ('missingAlt', 1),
            'image-count': ('imageCount', 1),
            'image-alt-content': ('skills', ['wrong']),
            'hero-width': ('heroWidth', 760),
            'hero-source': ('heroMatchesSource', False),
            'color-scheme': ('prefersDark', False),
            'demo-visibility-order': ('demoBeforeHero', False),
            'demo-target': ('demoHref', ATTESTARA),
        }
        for name, (field, invalid) in cases.items():
            with self.subTest(name=name):
                row = self.case()
                row['metrics'][field] = invalid
                self.assertEqual(browser_failures(row), [name])

        row = self.case()
        row['metrics']['links'][-3:] = reversed(row['metrics']['links'][-3:])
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
