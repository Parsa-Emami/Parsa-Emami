import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class CaseStudies(unittest.TestCase):
    def test_proof_links_and_scope(self):
        page = (ROOT / "CASE-STUDIES.md").read_text(encoding="utf-8")
        self.assertIn("](CASE-STUDIES.md)", (ROOT / "README.md").read_text(encoding="utf-8"))
        projects, history = page.split("## Contributions accepted upstream")
        sections = projects.split("\n## ")[1:]
        self.assertEqual(len(sections), 3)
        for section in sections:
            self.assertIn("https://parsa-emami.github.io/", section)
            self.assertIn("/actions/runs/", section)
            self.assertIn("/issues/", section)
        contributions = re.findall(r"https://github.com/([^/]+/[^/]+)/pull/(\d+)", history)
        self.assertEqual(len(set(contributions)), 9)
        self.assertEqual(len({repo for repo, _ in contributions}), 8)
        self.assertFalse(any(repo.lower().startswith("parsa-emami/") for repo, _ in contributions))
