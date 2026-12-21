"""Local browser and content checks. Does not alter published asset URLs."""
from pathlib import Path
import json
from urllib.parse import urlparse, unquote
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
soup=BeautifulSoup((ROOT/'index.html').read_text(encoding='utf-8'),'html.parser')
assert len(soup.select('.paragraph'))==53
assert len(soup.select('.paragraph-summary'))==53
assert len(soup.select('.paper-section'))==21
assert len(soup.select('figure img'))==12
assert len(soup.select('table'))==9
assert len({i['id'] for i in soup.select('[id]')})==len(soup.select('[id]'))
for a in soup.select('a[href^="#"]'):
    assert soup.find(id=a['href'][1:]),a['href']
for im in soup.select('figure img'):
    assert im['src'].startswith('https://raw.githubusercontent.com/chengqian212/literature-reading/main/x-3dcomposer/assets/')
    assert (ROOT/'assets'/im['src'].rsplit('/',1)[-1]).exists()
for ident in ['S3.T1','S4.T2','S4.T3','S4.T4','S4.T5','A2.T6','A3.T7','A3.T8','A3.T9']:
    assert soup.find(id=ident).find('table'),ident
report={'paragraphs':53,'summaries':53,'sections':21,'figures':11,'images':12,'tables':9}
with sync_playwright() as p:
    browser=p.chromium.launch(channel='chrome')
    page=browser.new_page(viewport={'width':1600,'height':1100},device_scale_factor=1)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    # Serve verified local copies solely for deterministic visual QA before publishing.
    def local_asset(route):
        name=unquote(urlparse(route.request.url).path.rsplit('/',1)[-1])
        route.fulfill(path=str(ROOT/'assets'/name),content_type='image/png')
    page.route('https://raw.githubusercontent.com/**/x-3dcomposer/assets/*',local_asset)
    page.goto((ROOT/'index.html').as_uri(),wait_until='networkidle')
    page.screenshot(path=str(ROOT/'source/desktop-check.png'),full_page=False)
    assert page.locator('.original').first.bounding_box()['x']<page.locator('.translation').first.bounding_box()['x']
    page.locator('#search').fill('75.95')
    assert page.locator('.paper-section:visible').count()>=1
    assert page.locator('.paper-section:visible').count()<21
    page.locator('#search').fill('')
    page.locator('#notes-toggle').click()
    assert not page.locator('.paragraph-summary').first.is_visible()
    page.locator('#notes-toggle').click()
    assert page.locator('.paragraph-summary').first.is_visible()
    page.locator('#font-toggle').click()
    assert page.locator('body.large-font').count()==1
    page.locator('#font-toggle').click()
    page.locator('[id="S2.F2"] .zoom').click()
    assert page.locator('#lightbox').is_visible()
    page.locator('#native-size').click()
    assert page.locator('.zoom-native').count()==1
    page.keyboard.press('Escape')
    assert not page.locator('#lightbox').is_visible()
    page.locator('[id="S2.F2"]').scroll_into_view_if_needed()
    page.screenshot(path=str(ROOT/'source/figure-check.png'))
    page.set_viewport_size({'width':390,'height':844})
    page.goto((ROOT/'index.html').as_uri(),wait_until='networkidle')
    page.screenshot(path=str(ROOT/'source/mobile-check.png'))
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
    assert errors==[],errors
    report.update({'browser':'Chromium','desktop':'1600×1100','mobile':'390×844','javascript_errors':errors,'checks':['asset mapping','unique anchors','bilingual columns','paragraph summaries','search','notes toggle','font toggle','image dialog','native image sizing','mobile overflow']})
    browser.close()
(ROOT/'source/validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
