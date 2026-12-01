import hashlib
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))

from build_readme import render
from lib import content


class ExecutiveRecruiterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.profile = content.load_readme_profile()
        cls.visible = render(cls.profile, {}).split('<details>', 1)[0]
        cls.cfg = cls.profile['readme']['executive']
        cls.assets = ROOT / 'assets/engineering-identity-v4.1'

    def test_revision_keeps_v4_architecture_and_compact_first_view(self):
        self.assertEqual(self.profile['readme']['presentation'], 'executive-engineering-identity-v4')
        self.assertIn(self.cfg['revision'], ('4.1', '4.2', '4.2.1'))
        self.assertLess(self.visible.index('[Résumé]'), 1700)
        self.assertEqual(self.visible.count('<picture>'), 2)
        self.assertEqual(self.visible.count('[CI]('), 6)

    def test_four_visual_variants_have_accessible_bounded_dimensions(self):
        ns = {'s': 'http://www.w3.org/2000/svg'}
        for name in ('hero', 'architecture'):
            for theme in ('light', 'dark'):
                for variant, width in (('', 1120), ('-mobile', 420)):
                    path = self.assets / f'{name}{variant}-{theme}.svg'
                    root = ET.parse(path).getroot()
                    self.assertEqual(int(root.attrib['width']), width)
                    self.assertLessEqual(int(root.attrib['height']), 265)
                    self.assertTrue(root.find('s:title', ns).text)
                    self.assertTrue(root.find('s:desc', ns).text)
                    self.assertIn(str(path.relative_to(ROOT)), self.visible)
                    for element in root.iter():
                        self.assertNotIn(element.tag.split('}')[-1], {'script', 'foreignObject', 'animate'})
                        self.assertFalse(any(k.startswith('on') or k.endswith('href') for k in element.attrib))

    def test_original_screenshot_blobs_match_provenance(self):
        for shot in self.cfg['screenshots']:
            data = (self.assets / shot['local']).read_bytes()
            blob = b'blob ' + str(len(data)).encode() + b'\0' + data
            self.assertEqual(hashlib.sha1(blob).hexdigest(), shot['sha'])
            self.assertIn(shot['commit'], self.visible)
            self.assertIn(shot['alt'], self.visible)

    def test_outcomes_are_attributed_and_not_production_claims(self):
        for item in self.cfg['achievements']:
            self.assertIn(item['claim'], self.visible)
            self.assertIn(item['url'], self.visible)
        self.assertIn('not a production capacity claim', self.visible)
        self.assertIn('Neither is evidence of current production acceptance', self.visible)
