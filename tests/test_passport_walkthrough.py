"""Offline checks for the hosted Attestara example and evaluation form."""

import re
import unittest
from pathlib import Path


PAGE = (Path(__file__).resolve().parents[1] / "REPRODUCE.md").read_text(encoding="utf-8")
VIEWER = "https://parsa-emami.github.io/Attestara/"
REPO = "https://github.com/Parsa-Emami/Attestara/"


class PassportWalkthrough(unittest.TestCase):
    def test_browser_example_separates_claims_from_verification(self):
        for path in ("#passport", "example-passport.json"):
            self.assertIn(f"]({VIEWER}{path})", PAGE)
        for action in ("Load example", "Choose passport file"):
            self.assertIn(action, PAGE)
        table = PAGE.split("| Viewer field | Expected value |", 1)[1].split("\n\n", 1)[0]
        rows = re.findall(r"^\| ([^|\n]+) \| ([^|\n]+) \|$", table, re.MULTILINE)
        self.assertEqual(rows, [
            ("---", "---"),
            ("Reported policy", "`pass`"),
            ("Byte integrity", "Not checked"),
            ("Signer trust", "Not checked"),
            ("Viewer assessment", "Unverified"),
        ])

    def test_form_uses_the_matching_viewer_commit(self):
        _, report = PAGE.split("## Independent evaluation")
        self.assertIn(f"]({REPO}issues/new?template=independent-evaluation.yml)", report)
        self.assertIn(f"]({VIEWER}version.json)", report)
        self.assertIn("`synthetic-c14-1`", report)
        self.assertIn("`viewer_build`", report)
        self.assertRegex(report, r"(?i)still differ[^.]*skip the form")
        self.assertRegex(report, r"40-character `source_commit`[^.]*Exact source commit")
        self.assertNotRegex(report, r"\b[0-9a-f]{40}\b", "Avoid a stale deployment SHA")
        self.assertIn("CLI as untested", report)
        self.assertIn(f"]({REPO}security/policy)", report)
