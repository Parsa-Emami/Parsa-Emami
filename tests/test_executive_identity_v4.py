import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
sys.path.insert(0, str(ROOT / 'tools'))

from build_readme import render
from lib import content
from verify_profile_links import audit


class ExecutiveIdentityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.profile = content.load_readme_profile()
        cls.readme = render(cls.profile, content.load_contributions())
        cls.visible = cls.readme.split('<details>', 1)[0]

    def test_complete_information_hierarchy(self):
        sections = re.findall(r'^## (.+)$', self.visible, re.M)
        self.assertEqual(sections, [
            'Professional value proposition', 'Recruiter quick access',
            'Professional experience & impact', 'Flagship engineering products',
            'Technical architecture showcase', 'Engineering evidence',
            'Security & release observatory', 'Technical expertise',
            'Open source contributions', 'Technical publications',
            'Career opportunities & contact'])
        self.assertLess(self.visible.index('[Résumé]'), self.visible.index('## Flagship'))
        for job in self.profile['experience'][:3]:
            self.assertIn(job['company'], self.visible)
            self.assertIn(job['description'], self.visible)

    def test_native_workflow_badges_and_actual_release_links(self):
        self.assertEqual(self.visible.count('/badge.svg?branch=main'), 11)
        self.assertEqual(self.visible.count('/releases/tag/'), 5)
        self.assertEqual(self.visible.count('[CI]('), 6)
        for image, target in re.findall(r'\[!\[[^\]]+\]\(([^)]+)\)\]\(([^)]+)\)', self.visible):
            self.assertTrue(image.startswith('https://github.com/Parsa-Emami/'))
            self.assertEqual(image.replace('/badge.svg?branch=main', '?query=branch%3Amain'), target)
        self.assertIn('not overall product security', self.visible)

    def test_responsive_original_artwork(self):
        ns = {'s': 'http://www.w3.org/2000/svg'}
        directory = ROOT / 'assets/engineering-identity-v4'
        names = ['hero', 'architecture'] + self.profile['readme']['featured_project_ids']
        self.assertEqual(len(list(directory.glob('*.svg'))), 32)
        for name in names:
            for theme in ('light', 'dark'):
                for variant, width in (('', '1120'), ('-mobile', '420')):
                    file = directory / f'{name}{variant}-{theme}.svg'
                    root = ET.parse(file).getroot()
                    self.assertEqual(root.attrib['width'], width)
                    self.assertTrue(root.find('s:title', ns).text)
                    self.assertTrue(root.find('s:desc', ns).text)
                    self.assertIn(str(file.relative_to(ROOT)), self.visible)
                    for element in root.iter():
                        self.assertNotIn(element.tag.split('}')[-1], {'script', 'foreignObject', 'animate'})
                        self.assertFalse(any(k.startswith('on') or k.endswith('href') for k in element.attrib))

    def test_generated_readme_is_current(self):
        self.assertEqual(self.readme, (ROOT / 'README.md').read_text(encoding='utf-8'))
        self.assertGreater(audit(self.readme)['checked_links'], 60)
        self.assertNotIn('{{', self.visible)
