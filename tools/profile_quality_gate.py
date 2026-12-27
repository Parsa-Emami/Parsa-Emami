from __future__ import annotations

import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from verify_profile_links import Elements, audit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from upstream_chart import render as render_chart

ASSETS = ROOT / 'assets/engineering-identity-v4.1'
SECTIONS = [
    'Professional value proposition', 'Recruiter quick access',
    'Professional experience & impact', 'Flagship engineering products',
    'Technical architecture showcase', 'Engineering evidence',
    'Security & release observatory', 'Technical expertise',
    'Open source contributions', 'Technical publications',
    'Career opportunities & contact',
]
PIN_ORDER = ['attestara', 'keyhelix', 'policyhelix', 'miragemesh', 'breachatlas', 'demian']
BUDGET = 400_000
NS = {'s': 'http://www.w3.org/2000/svg'}


def luminance(color):
    values = [int(color[i:i+2], 16) / 255 for i in (1, 3, 5)]
    linear = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in values]
    return sum(a*b for a, b in zip(linear, (.2126, .7152, .0722)))


def contrast(a, b):
    x, y = sorted([luminance(a), luminance(b)])
    return (y + .05) / (x + .05)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_artwork(public, showcase):
    """Only local, passive SVGs can appear on the public profile."""
    images = [attrs for tag, attrs in Elements(public).tags if tag == 'img']
    require(len(images) == 2, 'Public image count drift')
    require('srcset' not in public and '![' not in public, 'Unexpected additional image source')
    allowed = {'svg', 'title', 'desc', 'g', 'path', 'circle', 'rect', 'text',
               'radialGradient', 'linearGradient', 'stop'}
    total = 0
    for image, key in zip(images, ('stack', 'chart')):
        spec = showcase[key]
        source = spec['path']
        require(source.startswith('assets/profile-v8/') and image.get('src') == source,
                f'Unexpected {key} asset')
        require(image.get('alt') == spec['alt'] and image.get('width') == str(spec['width']),
                f'Incorrect {key} description or width')
        path = ROOT / source
        doc = ET.parse(path).getroot()
        require(doc.tag == '{http://www.w3.org/2000/svg}svg' and
                doc.findtext('s:title', namespaces=NS) and doc.findtext('s:desc', namespaces=NS),
                f'Inaccessible SVG: {source}')
        require(all(doc.get(k) == str(spec[k]) for k in ('width', 'height')),
                f'Wrong intrinsic size: {source}')
        for node in doc.iter():
            require(node.tag.split('}')[-1] in allowed, f'Unsupported element in {source}')
            for attr, value in node.attrib.items():
                name = attr.split('}')[-1].lower()
                require(not name.startswith('on') and name not in {'href', 'style', 'src'},
                        f'Active attribute in {source}')
                if 'url(' in value.lower():
                    require(re.fullmatch(r'url\(#[A-Za-z0-9_-]+\)', value),
                            f'External resource in {source}')
        total += path.stat().st_size
    require(total <= 20000, 'Public SVGs exceed the 20 KB budget')
    return total


def run():
    cfg = json.loads((ROOT / 'data/readme.json').read_text())
    profile = json.loads((ROOT / 'data/profile.json').read_text())
    public = (ROOT / 'README.md').read_text(encoding='utf-8')
    require(public == (ROOT / 'data/profile-readme.md').read_text(encoding='utf-8'), 'Public README differs from its source')
    require(len(public) < 3000, 'Minimal profile exceeds size budget')
    require(public.startswith('<h1 align="center">Hi, I’m Parsa Emami</h1>') and
            '<strong>Software Engineer</strong>' in public, 'Public identity missing')
    require(re.findall(r'^## (.+)$', public, re.M) == ['Selected work', 'Open source'], 'Public section order drift')
    require(profile['site']['url'] in public and profile['professional']['resume'] in public, 'Public canonical links missing')
    require('](PROFILE-EVIDENCE.md)' in public, 'Detailed engineering evidence not linked')
    showcase = json.loads((ROOT / 'data/showcase.json').read_text(encoding='utf-8'))
    selected = public.split('## Selected work\n', 1)[1].split('## Open source', 1)[0].strip()
    repo_names = re.findall(r'^- \*\*\[[^\]]+\]\(https://github.com/Parsa-Emami/([^)/]+)\)\*\*', selected, re.M)
    require(repo_names == showcase['featured_order'] and len(set(repo_names)) == 3, 'Public showcase order drift')
    require(showcase['first_action'] in selected.splitlines()[0], 'Primary demo missing from first project')
    pins = showcase['pin_target_order']
    require(pins[:3] == repo_names and len(pins) == len(set(pins)) == 6, 'Pin target must lead with the three featured repos')
    require(all(word in selected for word in ('unranked', 'three ledger entries', 'Go CLI', 'locally')), 'Flagship scope missing')
    require(showcase['riskweft_release'] in (ROOT / 'PROJECTS.md').read_text(encoding='utf-8'), 'RiskWeft release missing')
    for filename in ('PROJECTS.md', 'REPRODUCE.md', 'CASE-STUDIES.md'):
        require(f']({filename})' in public, f'{filename} is not discoverable')
        audit((ROOT / filename).read_text(encoding='utf-8'))

    public_audit = audit(public)
    public_audit['artwork_bytes'] = check_artwork(public, showcase)
    public_audit['local_artwork_count'] = public_audit['image_count']
    cases = (ROOT / 'CASE-STUDIES.md').read_text(encoding='utf-8')
    chart = showcase['chart']['path']
    require((ROOT / chart).read_text(encoding='utf-8') == render_chart(cases),
            'Contribution chart is stale. Run python scripts/upstream_chart.py')
    require(public.index('<details>') < public.index(chart) < public.index('</details>'),
            'Contribution chart must remain expandable')
    require('](CASE-STUDIES.md#contributions-accepted-upstream)' in public, 'PR evidence missing')
    capture = showcase['capture']
    picture = (ROOT / capture['path']).read_bytes()
    source = (ROOT / capture['source_path']).read_bytes()
    source_blob = b'blob ' + str(len(source)).encode() + b'\0' + source
    require(hashlib.sha1(source_blob).hexdigest() == capture['source_blob'], 'Demian screenshot source changed')
    require(hashlib.sha256(picture).hexdigest() == capture['sha256'], 'Demian screenshot derivative changed')
    require(len(picture) <= 45000, 'Demian screenshot exceeds its 45 KB budget')
    require(any(tag == 'img' and attrs.get('src') == capture['path'] and attrs.get('alt') == capture['alt'] for tag, attrs in Elements(cases).tags), 'Demian screenshot accessibility drift')
    public_audit['capture_bytes'] = len(picture)
    readme = (ROOT / 'PROFILE-EVIDENCE.md').read_text(encoding='utf-8')
    visible = readme.split('<details>', 1)[0]
    require(re.findall(r'^## (.+)$', visible, re.M) == SECTIONS, 'V4 architecture drift')
    require(cfg['featured_project_ids'] == PIN_ORDER, 'Historical evidence portfolio order drift')
    require(cfg['executive']['revision'] == '4.2.1', 'Revision mismatch')
    require(visible.index('[Résumé]') < 1700, 'Recruiter access moved')
    require(visible.count('/badge.svg?branch=main') == 11, 'Workflow evidence drift')
    require(visible.count('/releases/tag/') == 5, 'Release evidence drift')
    require('{{' not in visible, 'Unresolved template')
    require(profile['site']['url'] in visible and profile['professional']['resume'] in visible, 'Canonical routes drift')
    result = audit(readme)
    palette_results = []
    for theme, palette in profile['design']['themes'].items():
        accent = '#b83232' if theme == 'light' else palette['accent']
        for foreground in (palette['ink'], palette['subtle'], accent):
            for background in (palette['paper'], palette['card']):
                ratio = contrast(foreground, background)
                require(ratio >= 4.5, f'Contrast {theme}: {foreground}/{background} = {ratio:.3f}')
                palette_results.append({'theme': theme, 'foreground': foreground, 'background': background, 'ratio': round(ratio, 3)})
    svg_sizes = {}
    for name in ('hero', 'architecture'):
        for theme in ('light', 'dark'):
            for mobile in (False, True):
                path = ASSETS / f'{name}{"-mobile" if mobile else ""}-{theme}.svg'
                doc = ET.parse(path).getroot()
                require(doc.attrib['width'] == ('420' if mobile else '1120'), f'Incorrect SVG width: {path.name}')
                require(bool(doc.findtext('s:title', namespaces=NS)) and bool(doc.findtext('s:desc', namespaces=NS)), f'Inaccessible SVG: {path.name}')
                colors = {node.attrib.get('fill') for node in doc.iter() if node.tag == '{http://www.w3.org/2000/svg}text'}
                allowed = {profile['design']['themes'][theme]['ink'], profile['design']['themes'][theme]['subtle'], '#b83232' if theme == 'light' else profile['design']['themes'][theme]['accent']}
                require(colors <= allowed, f'Unexpected text color: {path.name}')
                svg_sizes[path.name] = path.stat().st_size
                require(svg_sizes[path.name] <= 20_000, f'SVG size budget: {path.name}')
    image_sizes = {}
    for item in cfg['executive']['screenshots']:
        data = (ASSETS / item['local']).read_bytes()
        blob = b'blob ' + str(len(data)).encode() + b'\0' + data
        require(hashlib.sha1(blob).hexdigest() == item['sha'], 'Screenshot provenance changed')
        image_sizes[item['local']] = len(data)
    active_bytes = sum(image_sizes.values()) + max(svg_sizes[k] for k in svg_sizes if k.startswith('hero')) + max(svg_sizes[k] for k in svg_sizes if k.startswith('architecture'))
    require(active_bytes <= BUDGET, f'Active artwork exceeds {BUDGET} bytes: {active_bytes}')
    return {'status': 'pass', 'scope': 'repository-owned static checks only', 'active_artwork_bytes': active_bytes, 'budget_bytes': BUDGET, 'contrast_pairs': palette_results, 'svg_bytes': svg_sizes, 'screenshots_bytes': image_sizes, 'link_audit': result, 'public_readme_audit': public_audit}


if __name__ == '__main__':
    try:
        print(json.dumps(run(), indent=2))
    except (ValueError, OSError, AssertionError) as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(1)
