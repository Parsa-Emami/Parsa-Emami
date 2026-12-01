import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

from profile_online_links import MANUAL_URL, check, exit_status, summarize


class LinkRecoveryTests(unittest.TestCase):
    def outcome(self, url, statuses):
        values = iter(statuses)
        return check(url, probe=lambda u, method: (next(values), u), sleep=lambda delay: None)

    def test_transient_503_recovers(self):
        row = self.outcome('https://github.com/example', [503, 503, 200])
        self.assertEqual(row['result'], 'reachable')
        self.assertEqual(len(row['attempts']), 3)

    def test_head_404_get_200(self):
        self.assertEqual(self.outcome('https://example.org/', [404, 200])['result'], 'reachable')

    def test_confirmed_404_fails(self):
        row = self.outcome('https://example.org/', [404, 404])
        self.assertEqual(row['result'], 'broken')
        self.assertEqual(exit_status(summarize([row])), 1)

    def test_retry_exhaustion_fails(self):
        row = self.outcome('https://github.com/example', [503] * 6)
        self.assertEqual(row['result'], 'inconclusive')
        self.assertEqual(exit_status(summarize([row])), 1)

    def test_linkedin_access_restriction_is_manual_not_verified(self):
        row = self.outcome(MANUAL_URL, [999, 999])
        report = summarize([row])
        self.assertEqual(row['result'], 'manual_required')
        self.assertFalse(report['all_verified'])
        self.assertEqual(exit_status(report), 0)
        self.assertEqual(exit_status(report, strict=True), 1)

    def test_linkedin_confirmed_missing_is_not_exempt(self):
        row = self.outcome(MANUAL_URL, [404, 404])
        self.assertEqual(exit_status(summarize([row])), 1)

    def test_unknown_host_is_not_exempt(self):
        row = self.outcome('https://example.org/', [403] * 6)
        self.assertEqual(exit_status(summarize([row])), 1)

    def test_runner_is_pinned(self):
        workflow = (ROOT / '.github/workflows/profile-quality.yml').read_text()
        self.assertNotIn('runs-on: ubuntu-latest', workflow)
        self.assertEqual(workflow.count('runs-on: ubuntu-24.04'), 4)
