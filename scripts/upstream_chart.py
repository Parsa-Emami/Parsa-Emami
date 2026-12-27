"""Draw the profile's pie chart from the public PR links in the case studies."""
from collections import Counter
from html import escape
from math import cos, pi, sin
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'assets/profile-v8/upstream.svg'
COLORS = ('#63e1cc', '#9fb5ff', '#ffba85', '#eb9acf', '#8798b2')


def slices(markdown):
    section = markdown.split('## Contributions accepted upstream\n', 1)[1]
    counts = Counter()
    seen = set()
    for line in section.splitlines():
        if not line.startswith('| '):
            continue
        label = line.split('|')[1].strip()
        for link in re.findall(r'\]\((https://github\.com/[^/)]+/[^/)]+/pull/[0-9]+)\)', line):
            if link in seen:
                raise ValueError(f'Duplicate PR in chart: {link}')
            seen.add(link)
            counts[label] += 1
    if not counts:
        raise ValueError('No merged pull requests found')
    groups = sorted(counts.items(), key=lambda item: (-item[1], item[0].lower()))
    if len(groups) > len(COLORS):
        rest = groups[len(COLORS) - 1:]
        groups = groups[:len(COLORS) - 1] + [(f'{len(rest)} other projects', sum(n for _, n in rest))]
    return groups


def render(markdown):
    groups = slices(markdown)
    total = sum(count for _, count in groups)
    description = ', '.join(f'{escape(name)} ({count})' for name, count in groups)
    bg = '#101b30'
    body = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="394" height="184" viewBox="0 0 394 184" role="img" aria-labelledby="title desc">',
        f'  <title id="title">{total} merged pull requests by project</title>',
        f'  <desc id="desc">{description}</desc>',
        f'  <rect width="394" height="184" rx="16" fill="{bg}"/>',
    ]
    angle = -pi / 2
    for index, (name, count) in enumerate(groups):
        end = angle + 2 * pi * count / total
        color = COLORS[index]
        if count == total:
            body.append(f'  <circle cx="91" cy="92" r="71" fill="{color}"/>')
        else:
            arc = (f'M91 92 L{91 + 71*cos(angle):.3f} {92 + 71*sin(angle):.3f} '
                   f'A71 71 0 {int(count * 2 > total)} 1 {91 + 71*cos(end):.3f} {92 + 71*sin(end):.3f} Z')
            body.append(f'  <path d="{arc}" fill="{color}" stroke="{bg}" stroke-width="2"/>')
        angle = end
        y = 92 + (index - (len(groups) - 1) / 2) * 30
        body.extend([
            f'  <g transform="translate(185 {y:g})" font-family="Arial, sans-serif" font-size="16" fill="#f4f8ff">',
            f'    <circle r="5" fill="{color}"/>',
            f'    <text x="15" y="6">{escape(name)}</text>',
            f'    <text x="185" y="6" text-anchor="end" font-weight="bold">{count}</text>',
            '  </g>',
        ])
    return '\n'.join([*body, '</svg>', ''])


if __name__ == '__main__':
    OUTPUT.write_text(render((ROOT / 'CASE-STUDIES.md').read_text(encoding='utf-8')), encoding='utf-8')
