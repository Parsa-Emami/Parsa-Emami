from __future__ import annotations

import json
import re
from pathlib import Path

WIDTHS = [(320, 568), (360, 800), (390, 844), (768, 1024), (1024, 768), (1280, 800), (1440, 900), (1920, 1080)]
ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'profile-qa'
URL = 'https://github.com/Parsa-Emami'
ATTESTARA = 'https://parsa-emami.github.io/Attestara/'
SHOWCASE = json.loads((ROOT / 'data/showcase.json').read_text(encoding='utf-8'))


def browser_failures(row):
    """Return the exact checks that failed for a rendered profile."""
    metrics = row['metrics']
    width, scheme = row['width'], row['theme']
    links = metrics['links']
    featured = ['Attestara', 'Demian', 'Backend Failure Atlas']
    required_links = {'Official portfolio', 'Résumé', 'LinkedIn', 'Engineering evidence',
                      'Run the Attestara walkthrough', 'OWASP ASVS proposal'}
    checks = {
        'http-status': row['http_status'] == 200,
        'title': row['title'] == 'Parsa Emami',
        'horizontal-overflow': not metrics['overflowing'],
        'image-load': not metrics['imageFailures'],
        'image-alt-present': not metrics['missingAlt'],
        'image-count': metrics['imageCount'] == 2,
        'image-alt-content': metrics['skills'] == [
            'Build with intent. Verify with evidence. PE monogram.', SHOWCASE['capture']['alt']
        ],
        'required-link-labels': required_links <= set(links),
        'featured-link-order': [link for link in links if link in featured] == featured,
        'hero-width': metrics['heroWidth'] == (360 if width <= 640 else 760),
        'hero-source': metrics['heroMatchesSource'],
        'color-scheme': metrics['prefersDark'] == (scheme == 'dark'),
        'demo-visibility-order': metrics['demoBeforeHero'],
        'demo-target': metrics['demoHref'] == ATTESTARA + '#passport',
    }
    return [name for name, passed in checks.items() if not passed]


def run():
    from playwright.sync_api import sync_playwright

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
                    article.get_by_role('heading', name='Open source & writing', exact=True).wait_for(state='visible')
                    article.get_by_text('Software Engineer', exact=True).wait_for(state='visible')
                    row['http_status'] = response.status if response else None
                    row['title'] = article.locator('h1').first.inner_text()
                    row['metrics'] = article.evaluate("""async el => {
                      const imgs = [...el.querySelectorAll('img')].filter(n => n.getClientRects().length && !n.closest('details:not([open])'));
                      for (const img of imgs) img.loading = 'eager';
                      await Promise.all(imgs.map(n => Promise.race([n.decode().catch(() => {}), new Promise(r => setTimeout(r, 10000))])));
                      await document.fonts.ready;
                      const bounds = el.getBoundingClientRect();
                      const nodes = [...el.querySelectorAll('h1,h2,p,li,picture,img')].filter(n => n.getClientRects().length && !n.closest('details:not([open])') && !n.closest('table'));
                      const picture = el.querySelector('picture');
                      const hero = picture?.querySelector('img');
                      const selected = [...(picture?.querySelectorAll('source') || [])].find(n => !n.media || matchMedia(n.media).matches);
                      const selectedUrl = selected?.srcset || hero?.src || '';
                      const resolved = selectedUrl ? new URL(selectedUrl.trim().split(/\\s+/)[0], document.baseURI).href : '';
                      const demo = [...el.querySelectorAll('a')].find(a => a.textContent.trim() === 'Try the Attestara demo');
                      return {demoHref: demo?.href || '',
                        demoBeforeHero: !!demo && !!picture && !!(demo.compareDocumentPosition(picture) & Node.DOCUMENT_POSITION_FOLLOWING),
                        width: el.clientWidth, scrollWidth: el.scrollWidth,
                        heroWidth: hero?.naturalWidth || 0, heroSource: hero?.currentSrc || '', selectedSource: resolved,
                        heroMatchesSource: !!hero && hero.currentSrc === resolved,
                        links: [...el.querySelectorAll('a')].map(n => n.textContent.trim()),
                        overflowing: nodes.filter(n => n.getBoundingClientRect().right > bounds.right + 2 || n.getBoundingClientRect().left < bounds.left - 2).map(n => n.tagName),
                        imageFailures: imgs.filter(n => !n.complete || n.naturalWidth === 0).map(n => n.alt),
                        missingAlt: imgs.filter(n => !n.hasAttribute('alt')).length,
                        imageCount: imgs.length,
                        skills: imgs.map(n => n.alt),
                        prefersDark: matchMedia('(prefers-color-scheme: dark)').matches};
                    }""")
                    row['failed_checks'] = browser_failures(row)
                    row['passed'] = not row['failed_checks']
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
    from playwright.sync_api import sync_playwright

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
