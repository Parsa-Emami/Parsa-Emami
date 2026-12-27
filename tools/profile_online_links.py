from __future__ import annotations

import argparse
import concurrent.futures
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from verify_profile_links import Elements, validate_link

ROOT = Path(__file__).resolve().parents[1]
RETRYABLE = {408, 425, 429, 500, 502, 503, 504}
HEAD_FALLBACK = {400, 401, 403, 404, 405, 410, 429, 501, 999}
MANUAL_URL = 'https://www.linkedin.com/in/parsaaemm/'
MANUAL_CODES = {401, 403, 429, 999}


def collect():
    files = ('README.md', 'PROFILE-EVIDENCE.md', 'CASE-STUDIES.md')
    text = '\n'.join((ROOT / name).read_text(encoding='utf-8') for name in files)
    urls = set(re.findall(r'\]\((https://[^\s)]+)\)', text))
    for _, attrs in Elements(text).tags:
        for key in ('href', 'src', 'srcset'):
            value = attrs.get(key, '')
            if value.startswith('https://'):
                urls.add(value)
    return sorted({urllib.parse.urldefrag(url)[0] for url in urls})


def request(url, method):
    headers = {
        'User-Agent': 'Parsa-Emami-Profile-Quality-Gate/4.2.1',
        'Accept': '*/*',
    }
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers, method=method), timeout=15) as response:
            return response.status, response.geturl()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.geturl()
    except (OSError, ValueError):
        return None, url


def github_source_url(url):
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme != 'https' or parsed.netloc != 'github.com' or parsed.query:
        return None
    match = re.fullmatch(r'/Parsa-Emami/([A-Za-z0-9_.-]+)/blob/([a-f0-9]{40}|main)/(.+)', parsed.path)
    if not match:
        return None
    repo, ref, path = match.groups()
    parts = urllib.parse.unquote(path).split('/')
    if any(part in ('', '.', '..') or '\\' in part for part in parts):
        return None
    return 'https://raw.githubusercontent.com/Parsa-Emami/' + repo + '/' + ref + '/' + path


def check(url, probe=request, sleep=time.sleep):
    validate_link(url)
    attempts = []
    for attempt in range(3):
        status, final = probe(url, 'HEAD')
        attempts.append({'method': 'HEAD', 'status': status, 'final_url': final})
        if status in HEAD_FALLBACK or status in RETRYABLE or status is None:
            status, final = probe(url, 'GET')
            attempts.append({'method': 'GET', 'status': status, 'final_url': final})
        if status is not None and 200 <= status < 300:
            if urllib.parse.urlsplit(final).scheme != 'https':
                result = 'inconclusive'
            elif url == MANUAL_URL and urllib.parse.urlsplit(final).path.rstrip('/') != '/in/parsaaemm':
                result = 'manual_required'
            else:
                result = 'reachable'
            break
        if status in (404, 410):
            result = 'broken'
            break
        if url == MANUAL_URL and status in MANUAL_CODES:
            result = 'manual_required'
            break
        result = 'inconclusive'
        if attempt < 2:
            sleep(2 ** attempt)
    row = {'url': url, 'status': status, 'result': result, 'attempts': attempts}
    source = github_source_url(url)
    if result == 'inconclusive' and source:
        source_status, source_final = probe(source, 'GET')
        row['source_probe'] = {'url': source, 'status': source_status, 'final_url': source_final,
                               'content_reachable': source_status == 200 and source_final == source}
    return row


def summarize(rows):
    counts = {key: sum(r['result'] == key for r in rows) for key in ('reachable', 'broken', 'inconclusive', 'manual_required')}
    return {'source_only_reachable': sum(bool(r.get('source_probe', {}).get('content_reachable')) for r in rows), 'counts': counts, 'all_verified': counts['reachable'] == len(rows) and bool(rows), 'links': rows}


def exit_status(report, strict=False):
    counts = report['counts']
    return int(bool(counts['broken'] or counts['inconclusive'] or (strict and counts['manual_required']) or not report['links']))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--strict', action='store_true')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        report = summarize(list(pool.map(check, collect())))
    payload = json.dumps(report, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload + '\n', encoding='utf-8')
    print(json.dumps({'counts': report['counts'], 'source_only_reachable': report['source_only_reachable'], 'all_verified': report['all_verified']}))
    for row in report['links']:
        if row['result'] != 'reachable':
            print(f"{row['result']}: HTTP {row['status']} {row['url']}")
    if report['counts']['manual_required']:
        print('::warning::LinkedIn requires manual verification; full link acceptance remains open.')
    return exit_status(report, args.strict)


if __name__ == '__main__':
    raise SystemExit(main())
