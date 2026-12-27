from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import unquote, urlsplit

WIDTHS = [(320, 568), (360, 800), (390, 844), (768, 1024), (1024, 768), (1280, 800), (1440, 900), (1920, 1080)]
ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'profile-qa'
URL = 'https://github.com/Parsa-Emami'
ATTESTARA = 'https://parsa-emami.github.io/Attestara/'
SHOWCASE = json.loads((ROOT / 'data/showcase.json').read_text(encoding='utf-8'))
TITLE = 'Hi, I’m Parsa Emami'
FEATURED = ['Backend Failure Atlas', 'Attestara', 'Demian']
REQUIRED_LINKS = {'Portfolio', 'Résumé', 'LinkedIn', 'پارسا امامی', 'Engineering evidence',
                  'Three engineering decisions', 'More projects', 'Inspect a release report'}


def matches_asset(src, canonical, path):
    """Accept GitHub's raw, ref-qualified and proxied forms of a local image."""
    parsed = urlsplit(src)
    if parsed.hostname == 'camo.githubusercontent.com':
        parsed = urlsplit(canonical)
    return (parsed.scheme == 'https'
            and parsed.hostname in {'github.com', 'raw.githubusercontent.com'}
            and unquote(parsed.path).lower().startswith('/parsa-emami/parsa-emami/')
            and unquote(parsed.path).endswith('/' + path))


def browser_failures(row):
    """Return the exact checks that failed for a rendered profile."""
    metrics = row['metrics']
    links = metrics['links']
    assets = [SHOWCASE['stack'], SHOWCASE['chart']]
    sources = metrics['sources']
    checks = {
        'http-status': row['http_status'] == 200,
        'title': row['title'] == TITLE,
        'section-headings': metrics['headings'] == ['Selected work', 'Open source'],
        'horizontal-overflow': not metrics['overflowing'],
        'image-load': not metrics['imageFailures'],
        'image-alt-present': not metrics['missingAlt'],
        'image-count': metrics['imageCount'] == 2,
        'image-alt-content': metrics['alts'] == [asset['alt'] for asset in assets],
        'required-link-labels': REQUIRED_LINKS <= set(links),
        'featured-link-order': [link for link in links if link in FEATURED] == FEATURED,
        'image-widths': metrics['naturalWidths'] == [404, 394],
        'image-declared-widths': metrics['declaredWidths'] == ['404', '394'],
        'image-fit': metrics['imagesFit'],
        'image-sources': len(sources) == len(assets) and all(
            matches_asset(src, canonical, asset['path'])
            for (src, canonical), asset in zip(sources, assets)
        ),
        'color-scheme': metrics['prefersDark'] == (row['theme'] == 'dark'),
        'demo-visibility-order': metrics['demoInFirstProject'],
        'demo-target': metrics['demoHref'] == SHOWCASE['first_action'],
        'chart-initially-collapsed': metrics['chartCollapsed'],
        'chart-expanded': metrics['chartExpanded'],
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
                    heading = page.get_by_role('heading', name=TITLE, level=1, exact=True)
                    article = page.locator('.markdown-body').filter(has=heading).first
                    article.wait_for(state='visible', timeout=20_000)
                    article.get_by_role('heading', name='Selected work', exact=True).wait_for(state='visible')
                    article.get_by_role('heading', name='Open source', exact=True).wait_for(state='visible')
                    article.get_by_text('Software Engineer', exact=True).wait_for(state='visible')
                    row['http_status'] = response.status if response else None
                    row['title'] = article.locator('h1').first.inner_text().strip()

                    # Force lazy SVGs to load even when the profile starts below the fold.
                    article.locator('img').evaluate_all("imgs => imgs.forEach(n => n.loading = 'eager')")
                    article.locator('img').first.wait_for(state='visible')
                    details = article.locator('details').filter(has=page.locator('img'))
                    summary = details.locator(':scope > summary')
                    summary.wait_for(state='visible')
                    closed = details.get_attribute('open') is None
                    chart = details.locator('img')
                    collapsed = closed and chart.is_hidden() and article.locator('img:visible').count() == 1
                    if closed:
                        summary.click()
                    chart.wait_for(state='visible')

                    row['metrics'] = article.evaluate("""async el => {
                      const imgs = [...el.querySelectorAll('img')];
                      await Promise.all(imgs.map(n => Promise.race([n.decode().catch(() => {}), new Promise(r => setTimeout(r, 10000))])));
                      await document.fonts.ready;
                      const bounds = el.getBoundingClientRect();
                      const nodes = [...el.querySelectorAll('h1,h2,p,li,details,summary,img')].filter(n => n.getClientRects().length);
                      const first = el.querySelector('li');
                      const [project, demo] = first?.querySelectorAll('a') || [];
                      return {
                        headings: [...el.querySelectorAll('h2')].map(n => n.innerText.trim()),
                        demoHref: demo?.href || '',
                        demoInFirstProject: project?.textContent.trim() === 'Backend Failure Atlas'
                          && !!demo?.getClientRects().length && !demo.closest('details'),
                        chartExpanded: !!imgs[1]?.closest('details[open]') && !!imgs[1].getClientRects().length,
                        width: el.clientWidth, scrollWidth: el.scrollWidth,
                        naturalWidths: imgs.map(n => n.naturalWidth),
                        declaredWidths: imgs.map(n => n.getAttribute('width')),
                        sources: imgs.map(n => [n.currentSrc, n.dataset.canonicalSrc || '']),
                        imagesFit: imgs.every(n => {
                          const rect = n.getBoundingClientRect();
                          return rect.width > 0 && rect.height > 0 && rect.width <= n.naturalWidth + 1
                            && rect.left >= Math.max(0, bounds.left) - 2
                            && rect.right <= Math.min(innerWidth, bounds.right) + 2;
                        }),
                        links: [...el.querySelectorAll('a')].map(n => n.textContent.trim()),
                        overflowing: nodes.filter(n => n.getBoundingClientRect().right > bounds.right + 2 || n.getBoundingClientRect().left < bounds.left - 2).map(n => n.tagName),
                        imageFailures: imgs.filter(n => !n.complete || !n.naturalWidth || !n.naturalHeight).map(n => n.alt),
                        missingAlt: imgs.filter(n => !n.alt.trim()).length,
                        imageCount: imgs.length,
                        alts: imgs.map(n => n.alt),
                        prefersDark: matchMedia('(prefers-color-scheme: dark)').matches};
                    }""")
                    row['metrics']['chartCollapsed'] = collapsed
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
