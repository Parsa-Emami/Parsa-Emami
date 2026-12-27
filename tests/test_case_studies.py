import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Public pull requests checked for authorship and merge status on 2026-12-27.
UPSTREAM = {
    "heydamir/unslop": {91, 92, 93},
    "Mahyar-Zakeri/geo-synapse": {1, 2},
    "tt-a1i/archify": {1852},
    "composer/composer": {13381},
    "symfony/symfony-docs": {23629, 23634},
    "PHP-DI/PHP-DI": {925, 927},
    "api-platform/docs": {2407},
    "php-amqplib/php-amqplib": {1260},
    "paralax/awesome-honeypots": {177},
}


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

        links = re.findall(r"\]\((https://github\.com/[^)]+)\)", history)
        listed = {}
        for link in links:
            match = re.fullmatch(r"https://github\.com/([^/]+/[^/]+)/pull/([1-9]\d*)", link)
            self.assertIsNotNone(match, link)
            repo, number = match.groups()
            self.assertFalse(repo.lower().startswith("parsa-emami/"))
            numbers = listed.setdefault(repo, set())
            self.assertNotIn(int(number), numbers, f"Duplicate pull request {link}")
            numbers.add(int(number))
        self.assertGreaterEqual(len(links), 14)
        self.assertGreaterEqual(len(listed), 9)
        self.assertEqual(listed, UPSTREAM)
