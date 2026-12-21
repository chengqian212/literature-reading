"""Content integrity and browser verification; screenshots stay local."""
from pathlib import Path
import json, re, mimetypes
from collections import Counter
from urllib.parse import unquote
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent
page=ROOT/'index.html'
s=BeautifulSoup(page.read_text(encoding='utf-8'),'html.parser')
manifest=json.loads((ROOT/'source/manifest.json').read_text(encoding='utf-8'))
coverage=json.loads((ROOT/'source/coverage.json').read_text(encoding='utf-8'))
assert len(s.select('.paragraph-block'))==len(s.select('.paragraph-summary'))==93
assert len(s.select('.paragraph-block .original'))==len(s.select('.paragraph-block .translation'))==93
assert len(s.select('figure'))==32
assert len(s.select('.native-table table'))==19
assert len(s.select('.equation'))==5
assert len(s.select('.reference-entry'))==83
ids=[e['id'] for e in s.select('[id]')]
assert not [i for i,n in Counter(ids).items() if n>1], 'Duplicate IDs'
missing=[a['href'] for a in s.select('a[href^="#"]') if a['href'][1:] not in ids]
assert not missing,missing
imgs=s.select('img[src]')
assert len(imgs)==32
assert all(i['src'].startswith(manifest['asset_url_base']) for i in imgs)
assert all((ROOT/i['data-local']).exists() for i in imgs)
assert not s.select('script[src],link[rel=stylesheet],iframe')
assert all(c['chinese'] and c['summary'] and c['english'] for c in coverage)
assert all(m['page'] and m['rect'] and (ROOT/'assets'/m['file']).exists() for m in manifest['media'])
print('Integrity OK: 93 translated paragraphs and summaries, 32 figures/tables, 5 equations, 83 references, all anchors and local assets.')
out=ROOT/'source/preview'; out.mkdir(exist_ok=True)
with sync_playwright() as p:
    browser_path=Path('C:/Users/Qian Cheng/AppData/Local/ms-playwright/chromium_headless_shell-1208/chrome-headless-shell-win64/chrome-headless-shell.exe')
    browser=p.chromium.launch(headless=True,executable_path=str(browser_path) if browser_path.exists() else None)
    context=browser.new_context(viewport={'width':1600,'height':1100},device_scale_factor=1)
    errors=[]
    context.on('page',lambda tab: tab.on('pageerror',lambda error: errors.append(str(error))))
    def github_local(route):
        prefix='https://raw.githubusercontent.com/chengqian212/literature-reading/main/code-any-shape/'
        rel=unquote(route.request.url[len(prefix):]).split('?')[0]
        path=(ROOT/rel).resolve()
        if not path.is_relative_to(ROOT.resolve()) or not path.is_file():
            return route.abort()
        route.fulfill(path=str(path),content_type=mimetypes.guess_type(path.name)[0] or 'application/octet-stream')
    context.route('https://raw.githubusercontent.com/chengqian212/literature-reading/main/code-any-shape/**',github_local)
    tab=context.new_page(); tab.goto(page.as_uri()); tab.wait_for_timeout(400)
    tab.screenshot(path=str(out/'desktop-top.png'))
    tab.locator('#figure-4').scroll_into_view_if_needed(); tab.wait_for_timeout(250)
    tab.locator('#figure-4').screenshot(path=str(out/'desktop-figure4.png'))
    tab.locator('#P029').scroll_into_view_if_needed(); tab.wait_for_timeout(200)
    tab.screenshot(path=str(out/'desktop-equations.png'))
    tab.locator('#table-4 details').evaluate('(e)=>e.open=true')
    tab.locator('#table-4').scroll_into_view_if_needed(); tab.wait_for_timeout(300)
    tab.locator('#table-4').screenshot(path=str(out/'desktop-table4.png'))
    tab.locator('#search').fill('missing-part')
    tab.wait_for_timeout(150)
    assert tab.locator('.paper-section:visible').count()>0
    assert tab.locator('#search-status').inner_text()
    tab.locator('#search').fill('')
    tab.locator('#notes-toggle').click()
    assert tab.locator('#P001 .paragraph-summary').is_hidden()
    tab.locator('#notes-toggle').click()
    tab.locator('#font-toggle').click(); assert tab.locator('body').evaluate('(e)=>e.classList.contains("large-font")')
    tab.locator('#font-toggle').click()
    tab.locator('#figure-1 .zoom').click(); tab.wait_for_timeout(200)
    assert tab.locator('#lightbox').evaluate('(e)=>e.open')
    assert tab.locator('#lightbox-image').evaluate('(e)=>e.naturalWidth>0')
    tab.keyboard.press('Escape')
    for m in manifest['media']:
        im=tab.locator(f'#{m["kind"]}-{m["n"]} .image-button img')
        im.scroll_into_view_if_needed(); im.wait_for(state='visible')
        tab.wait_for_function('(selector)=>{const e=document.querySelector(selector);return e.complete&&e.naturalWidth>0}',arg=f'#{m["kind"]}-{m["n"]} .image-button img')
    assert tab.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
    tab.set_viewport_size({'width':390,'height':844})
    tab.locator('#P003').scroll_into_view_if_needed(); tab.wait_for_timeout(250)
    tab.screenshot(path=str(out/'mobile-paragraph.png'))
    assert tab.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),'Mobile overflow'
    positions=tab.locator('#P003').evaluate('(e)=>{let a=e.querySelector(".original").getBoundingClientRect(),b=e.querySelector(".translation").getBoundingClientRect();return [a.top,a.bottom,b.top]}')
    assert positions[2]>=positions[1]-1,'Mobile pair must stack'
    assert not errors,errors
    print('Browser OK: desktop/mobile, 32 images, search, note/font toggles, lightbox, anchors, no horizontal overflow or JS errors.')
    browser.close()
