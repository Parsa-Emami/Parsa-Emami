from __future__ import annotations

import json
import re
from pathlib import Path
from playwright.sync_api import sync_playwright

WIDTHS = [(320, 568), (360, 800), (390, 844), (768, 1024), (1024, 768), (1280, 800), (1440, 900), (1920, 1080)]
ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'profile-qa'
URL = 'https://github.com/Parsa-Emami'
ATTESTARA = 'https://parsa-emami.github.io/Attestara/'


def run():
    OUTPUT.mkdir(exist_ok=True)
    results = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        for width, height in WIDTHS:
            for scheme in ('light', 'dark'):
                context = browser.new_context(viewport={'width': width, 'height': height}, color_scheme=scheme)
                page = context.new_page()
                row = {'width': width, 'height': height, 'theme': scheme}
                filename = OUTPUT / f'{width}x{height}-{scheme}.png'
                try:
                    response = page.goto(URL, wait_until='domcontentloaded', timeout=35_000)
                    article = page.locator('.markdown-body').filter(has=page.get_by_role('heading', name='Parsa Emami', exact=True)).first
                    article.wait_for(state='visible', timeout=20_000)
                    article.get_by_role('heading', name='Engineering focus', exact=True).wait_for(state='visible')
                    article.get_by_role('heading', name='Selected work', exact=True).wait_for(state='visible')
                    row['http_status'] = response.status if response else None
                    row['title'] = article.locator('h1').first.inner_text()
                    row['metrics'] = article.evaluate("""async el => {
                      const imgs = [...el.querySelectorAll('img')].filter(n => n.getClientRects().length && !n.closest('details:not([open])'));
                      for (const img of imgs) img.loading = 'eager';
                      await Promise.all(imgs.map(n => Promise.race([n.decode().catch(() => {}), new Promise(r => setTimeout(r, 10000))])));
                      await document.fonts.ready;
                      const bounds = el.getBoundingClientRect();
                      const nodes = [...el.querySelectorAll('h1,h2,p,li,picture,img')].filter(n => n.getClientRects().length && !n.closest('details:not([open])') && !n.closest('table'));
                      return {width: el.clientWidth, scrollWidth: el.scrollWidth,
                        overflowing: nodes.filter(n => n.getBoundingClientRect().right > bounds.right + 2 || n.getBoundingClientRect().left < bounds.left - 2).map(n => n.tagName),
                        imageFailures: imgs.filter(n => !n.complete || n.naturalWidth === 0).map(n => n.alt),
                        missingAlt: imgs.filter(n => !n.hasAttribute('alt')).length,
                        imageCount: imgs.length,
                        skills: imgs.map(n => n.alt),
                        prefersDark: matchMedia('(prefers-color-scheme: dark)').matches};
                    }""")
                    metrics = row['metrics']
                    expected_skills = {'PHP', 'Laravel', 'Go', 'JavaScript', 'TypeScript', 'Python'}
                    row['passed'] = bool(row['http_status'] == 200 and 'Parsa Emami' in row['title'] and not metrics['overflowing'] and not metrics['imageFailures'] and not metrics['missingAlt'] and metrics['imageCount'] == 7 and 'PE monogram' in metrics['skills'] and expected_skills <= set(metrics['skills']) and metrics['prefersDark'] == (scheme == 'dark'))
                    page.evaluate("window.scrollTo(0, 0)")
                    page.screenshot(path=str(filename), full_page=False, timeout=15000)
                except Exception as exc:
                    row['passed'] = False
                    row['error'] = str(exc)[:500]
                    try:
                        page.screenshot(path=str(filename), timeout=5000)
                    except Exception:
                        pass
                finally:
                    row['capture'] = filename.name if filename.exists() else None
                    results.append(row)
                    context.close()
        browser.close()
    (OUTPUT / 'browser-results.json').write_text(json.dumps(results, indent=2), encoding='utf-8')
    print(json.dumps(results, indent=2))
    return len(results) == 16 and all(r['passed'] for r in results)


def capture_attestara():
    OUTPUT.mkdir(exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={'width': 1280, 'height': 800}, color_scheme='dark', device_scale_factor=1)
        response = page.goto(ATTESTARA, wait_until='domcontentloaded', timeout=35_000)
        page.get_by_role('heading', name='Follow the evidence to release.', exact=True).wait_for(timeout=20000)
        if response is None or response.status != 200:
            raise RuntimeError('Public Attestara viewer is unavailable')
        page.evaluate('document.fonts.ready')
        path = OUTPUT / 'attestara-public-viewer.jpg'
        page.screenshot(path=str(path), type='jpeg', quality=82)
        import hashlib
        import datetime
        record = {'url': page.url, 'title': page.title(), 'captured_at': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'scope': 'public browser viewer only; not local engine; not production approval'}
        (OUTPUT / 'attestara-capture.json').write_text(json.dumps(record, indent=2), encoding='utf-8')
        browser.close()


if __name__ == '__main__':
    import sys
    if '--capture-attestara' in sys.argv:
        capture_attestara()
    else:
        raise SystemExit(0 if run() else 1)
