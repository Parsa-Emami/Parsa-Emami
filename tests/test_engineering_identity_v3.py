import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))

from build_readme import render
from lib import content


class EngineeringIdentityV3Tests(unittest.TestCase):
    def test_original_vectors_are_passive_and_responsive(self):
        ns = {'s': 'http://www.w3.org/2000/svg'}
        directory = ROOT / 'assets/engineering-identity-v3'
        for name, width in [('hero.svg', '1120'), ('hero-mobile.svg', '420'),
                            ('portfolio.svg', '1120'), ('portfolio-mobile.svg', '420')]:
            root = ET.parse(directory / name).getroot()
            self.assertEqual(root.attrib['width'], width)
            self.assertTrue(root.find('s:title', ns).text)
            self.assertTrue(root.find('s:desc', ns).text)
            for element in root.iter():
                self.assertNotIn(element.tag.split('}')[-1], {'script', 'foreignObject', 'animate'})
                self.assertFalse(any(k.startswith('on') or k.endswith('href') for k in element.attrib))
        profile = content.load_readme_profile()
        names = {p['id']: p['name'].upper() for p in profile['projects']}
        for name in ('portfolio.svg', 'portfolio-mobile.svg'):
            text = (directory / name).read_text()
            for key in profile['readme']['featured_project_ids']:
                self.assertIn(names[key], text)

    def test_release_and_ci_evidence_is_not_a_certification_claim(self):
        profile = content.load_readme_profile()
        profile['readme']['presentation'] = 'engineering-identity-v3'
        visible = render(profile, {}).split('<details>', 1)[0]
        self.assertEqual(visible.count('[CI]('), 6)
        self.assertEqual(visible.count('/releases/tag/'), 5)
        self.assertIn('not claims of independent audit or production approval', visible)
        self.assertIn('assets/engineering-identity-v3/hero-mobile.svg', visible)
        self.assertIn('assets/engineering-identity-v3/portfolio-mobile.svg', visible)
