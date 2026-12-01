from __future__ import annotations

import json
from pathlib import Path
from playwright.sync_api import sync_playwright

WIDTHS = [(320, 568), (360, 800), (390, 844), (768, 1024), (1024, 768), (1280, 800), (1440, 900), (1920, 1080)]
ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'profile-qa'
URL = 'https://github.com/Parsa-Emami'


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
                try:
                    response = page.goto(URL, wait_until='domcontentloaded', timeout=45_000)
                    article = page.locator('article.markdown-body').filter(has_text='Professional value proposition').first
                    article.wait_for(state='visible', timeout=30_000)
                    article.locator('img').first.scroll_into_view_if_needed()
                    page.evaluate("window.scrollTo(0, 0)")
                    page.wait_for_timeout(500)
                    row['http_status'] = response.status if response else None
                    row['title'] = article.locator('h1').first.inner_text()
                    row['metrics'] = article.evaluate("""el => {
                      const bounds = el.getBoundingClientRect();
                      const nodes = [...el.querySelectorAll('h1,h2,p,li,table,picture,img')].filter(n => n.getClientRects().length && n.closest('details:not([open])') === null);
                      return {width: el.clientWidth, scrollWidth: el.scrollWidth,
                        overflowing: nodes.filter(n => n.getBoundingClientRect().right > bounds.right + 2 && !n.closest('table')).map(n => n.tagName),
                        imageFailures: [...el.querySelectorAll('img')].filter(n => !n.closest('details:not([open])') && n.complete && n.naturalWidth === 0).map(n => n.alt),
                        heroSource: el.querySelector('picture img')?.currentSrc || ''};
                    }""")
                    expected = ('-mobile' if width <= 640 else '') + '-' + scheme + '.svg'
                    row['passed'] = bool(row['http_status'] == 200 and 'Parsa Emami' in row['title'] and not row['metrics']['overflowing'] and not row['metrics']['imageFailures'] and expected in row['metrics']['heroSource'])
                    page.screenshot(path=str(OUTPUT / f'{width}x{height}-{scheme}.png'), full_page=False)
                except Exception as exc:
                    row['passed'] = False
                    row['error'] = str(exc)[:500]
                finally:
                    results.append(row)
                    context.close()
        browser.close()
    (OUTPUT / 'browser-results.json').write_text(json.dumps(results, indent=2))
    print(json.dumps(results, indent=2))
    return all(r['passed'] for r in results)


if __name__ == '__main__':
    raise SystemExit(0 if run() else 1)
