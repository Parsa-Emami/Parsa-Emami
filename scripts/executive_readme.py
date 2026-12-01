from __future__ import annotations

from html import escape
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
ASSETS = 'assets/engineering-identity-v4.1'


def picture(name, alt, href):
    return (f'<a href="{escape(href, quote=True)}"><picture>'
            f'<source media="(max-width: 640px) and (prefers-color-scheme: dark)" srcset="{ASSETS}/{name}-mobile-dark.svg">'
            f'<source media="(max-width: 640px)" srcset="{ASSETS}/{name}-mobile-light.svg">'
            f'<source media="(prefers-color-scheme: dark)" srcset="{ASSETS}/{name}-dark.svg">'
            f'<img src="{ASSETS}/{name}-light.svg" alt="{escape(alt, quote=True)}" width="100%"></picture></a>')


def badge(url, workflow, label):
    return (f'[![{label}]({url}/actions/workflows/{workflow}/badge.svg?branch=main)]'
            f'({url}/actions/workflows/{workflow}?query=branch%3Amain)')


def gallery(items):
    def source(item):
        return f'https://github.com/Parsa-Emami/{item["repo"]}/blob/{item["commit"]}/{item["path"]}'

    images = ' '.join(f'<a href="{escape(source(x), quote=True)}"><img src="{ASSETS}/{escape(x["local"], quote=True)}" alt="{escape(x["alt"], quote=True)}" width="48%" align="top"></a>' for x in items)
    return (f'<p align="center">{images}</p>\n\nHistorical repository captures: '
            f'[MirageMesh public workspace]({source(items[0])}) · [Demian desktop walkthrough]({source(items[1])}). '
            'Neither is evidence of current production acceptance.')


def render_executive(p, reference):
    cfg = p['readme']
    executive = cfg['executive']
    projects = {x['id']: x for x in p['projects']}
    links = {x['id']: x['href'] for x in p['links']}
    selected = cfg['featured_project_ids']
    rows = []
    observatory = ['| Product | Selected CI workflow | Supply-chain workflow |', '| --- | --- | --- |']
    for key in selected:
        x = projects[key]
        url = x['url']
        row = (f'- **[{x["name"]}]({url})** — *{x["status"]}*. {x["summary"]} '
               f'[Technical evidence]({x["case_study"]}) · [CI]({url}/actions)')
        if key in cfg['release_tags']:
            tag = cfg['release_tags'][key]
            row += f' · [{tag}]({url}/releases/tag/{tag})'
        rows.append(row)
        ci = badge(url, executive['workflows'][key], 'Isolated load and security CI' if key == 'demian' else 'Release gate')
        security = (badge(url, executive['security_workflows'][key], 'Scorecard workflow')
                    if key in executive['security_workflows'] else 'Not tracked here')
        observatory.append(f'| {x["name"]} | {ci} | {security} |')
    hero = picture('hero', 'Parsa Emami — build with intent, verify with evidence. Official portfolio.', p['site']['url'])
    values = {
        'NAME': p['person']['name'],
        'ROLE': p['person']['role'],
        'HERO': f'<p align="center">{hero}</p>',
        'VALUE': executive['value'],
        'RESUME': p['professional']['resume'],
        'WEBSITE': p['site']['url'],
        'LINKEDIN': links['linkedin'],
        'GITHUB': links['github'],
        'EMAIL': p['person']['email'],
        'POSITIONING': executive['positioning'],
        'LOCATION': p['person']['location'],
        'AVAILABILITY': cfg['career']['availability'],
        'EXPERIENCE': '\n'.join(f'- **{x["role"]} · {x["company"]}** ({x["start"]}–{x["end"] or "Present"}) — {x["description"]}' for x in p['experience'][:3]),
        'PROJECTS': '\n'.join(rows),
        'ACHIEVEMENTS': '\n'.join(f'- **{x["label"]}:** {x["claim"]} [Evidence]({x["url"]})' for x in executive['achievements']),
        'GALLERY': gallery(executive['screenshots']) + ('\n\n[Reviewed product captures](docs/product-evidence/README.md).' if (ROOT / 'docs/product-evidence/README.md').is_file() else ''),
        'ARCHITECTURE_IMAGE': picture('architecture', 'Conceptual architecture: verify release evidence, enforce authorization and preserve incident evidence.', p['site']['url'] + 'projects/'),
        'ARCHITECTURES': '\n'.join(f'- **{x["project"]}:** {x["flow"]}. [Architecture evidence]({x["evidence"]})' for x in executive['architecture']),
        'OBSERVATORY': '\n'.join(observatory),
        'FOCUS': '\n'.join('- ' + x for x in cfg['career']['focus']),
        'SKILLS': '\n'.join(f'- **{x["title"]}:** ' + ' · '.join(x['items']) for x in p['focus']),
        'NOTES': '\n'.join(f'- [{x["title"]}]({x["url"]}) — {x["category"]}' for x in p['notes']),
    }
    template = (ROOT / 'scripts/templates/executive-readme.md').read_text(encoding='utf-8')
    visible = re.sub(r'\{\{([A-Z_]+)\}\}', lambda match: values[match.group(1)], template)
    return visible + '<details>' + reference.split('<details>', 1)[1]
