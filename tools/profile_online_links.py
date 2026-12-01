from __future__ import annotations

import concurrent.futures
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from verify_profile_links import Elements, validate_link

ROOT = Path(__file__).resolve().parents[1]


def collect():
    text = (ROOT / 'README.md').read_text()
    urls = set(re.findall(r'\]\((https://[^\s)]+)\)', text))
    for _, attrs in Elements(text).tags:
        for key in ('href', 'src', 'srcset'):
            value = attrs.get(key, '')
            if value.startswith('https://'):
                urls.add(value)
    return sorted({urllib.parse.urldefrag(url)[0] for url in urls})


def check(url):
    validate_link(url)
    headers = {'User-Agent': 'Parsa-Emami-Profile-Quality-Gate/4.2'}
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers, method='HEAD'), timeout=15) as response:
            return {'url': url, 'status': response.status, 'result': 'reachable'}
    except urllib.error.HTTPError as exc:
        if exc.code in (403, 405, 429, 999):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=15) as response:
                    return {'url': url, 'status': response.status, 'result': 'reachable'}
            except urllib.error.HTTPError as retry:
                return {'url': url, 'status': retry.code, 'result': 'broken' if retry.code in (404, 410) else 'inconclusive'}
            except (OSError, ValueError):
                return {'url': url, 'status': None, 'result': 'inconclusive'}
        return {'url': url, 'status': exc.code, 'result': 'broken' if exc.code in (404, 410) else 'inconclusive'}
    except (OSError, ValueError):
        return {'url': url, 'status': None, 'result': 'inconclusive'}


if __name__ == '__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        rows = list(pool.map(check, collect()))
    counts = {key: sum(r['result'] == key for r in rows) for key in ('reachable', 'broken', 'inconclusive')}
    print(json.dumps({'counts': counts, 'links': rows}, indent=2))
    raise SystemExit(1 if counts['broken'] or counts['inconclusive'] else 0)
