"""Optional end-to-end smoke test. Install Playwright and its Chromium first."""
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={'width': 1320, 'height': 900})
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto(Path('index.html').resolve().as_uri())
    assert page.locator('.chart svg').count() == 6
    page.screenshot(path='preview.png', full_page=True)
    page.fill('#qa', '0')
    page.fill('#qh', '0')
    assert page.locator('#stats b').first.inner_text() == '0.00'
    page.click('#reset')
    page.select_option('#span', '6')
    with page.expect_download() as download:
        page.click('#export')
    assert len(Path(download.value.path()).read_text().splitlines()) == 7
    page.set_viewport_size({'width': 375, 'height': 800})
    page.wait_for_timeout(300)
    assert page.evaluate('document.documentElement.scrollWidth') <= 375
    assert not errors, errors
    browser.close()
