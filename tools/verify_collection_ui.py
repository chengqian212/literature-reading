"""Verify the common assistant on all paper pages without calling a real API."""
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright,expect
import importlib.util,json,mimetypes,threading
from http.server import ThreadingHTTPServer

ROOT=Path(__file__).resolve().parent.parent
spec=importlib.util.spec_from_file_location('collection_service',ROOT/'code-any-shape/serve.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
server=ThreadingHTTPServer(('127.0.0.1',0),module.ReaderHandler);threading.Thread(target=server.serve_forever,daemon=True).start()
base='http://127.0.0.1:'+str(server.server_address[1]);results=[]
try:
 with sync_playwright() as p:
  browser=p.chromium.launch(executable_path=r'C:\Users\Qian Cheng\AppData\Local\ms-playwright\chromium_headless_shell-1208\chrome-headless-shell-win64\chrome-headless-shell.exe')
  for folder in sorted(ROOT.iterdir()):
   if not folder.is_dir() or folder.name.startswith('.') or folder.name=='tools' or not (folder/'index.html').is_file():continue
   context=browser.new_context(viewport={'width':1500,'height':1000});page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   def asset(route):
    prefix='https://raw.githubusercontent.com/chengqian212/literature-reading/main/'
    from urllib.parse import unquote
    path=(ROOT/unquote(route.request.url.split('?')[0].removeprefix(prefix))).resolve()
    if path.is_relative_to(ROOT) and path.is_file():route.fulfill(path=str(path),content_type=mimetypes.guess_type(path.name)[0] or 'application/octet-stream')
    else:route.abort()
   context.route('https://raw.githubusercontent.com/chengqian212/literature-reading/main/**',asset)
   page.goto(base+'/'+folder.name+'/');assert page.locator('#reader-panel').count()==1
   expect(page.locator('main .paragraph-block').first).to_be_attached()
   page.locator('#ai-open').click();expect(page.locator('#reader-panel')).to_be_visible()
   page.evaluate(r'''()=>{const target=document.getElementById('chat-log');renderPaperChat(target,'**加粗**\n\n- 列表\n\n\\[ D_{10\\%}\\subset D_{25\\%} \\]'.replace(/\\n/g,'\n'));}''')
   # Use actual newline and LaTeX strings through structured arguments.
   page.evaluate('(text)=>renderPaperChat(document.getElementById("chat-log"),text)', '**加粗**\n\n- 列表\n\n\\[D_{10\\%}\\subset D_{25\\%}\\]'.replace('\\n','\n'))
   assert page.locator('#chat-log strong').count()==1
   # A fresh unescaped formula catches missing KaTeX globals/assets.
   page.evaluate('(text)=>renderPaperChat(document.getElementById("chat-log"),text)',r'\[D_{10\%}\subset D_{25\%}\]')
   assert page.locator('#chat-log .katex').count()==1 and not page.locator('#chat-log .katex-error').count()
   page.locator('#api-key').fill('local-test-placeholder');page.locator('#api-model').fill('kimi-k3.2-flash');page.locator('#api-save').click()
   expect(page.locator('#api-settings')).not_to_have_attribute('open','')
   page.evaluate('''()=>{window.sends=0;document.getElementById('chat-form').addEventListener('submit',e=>{e.preventDefault();e.stopImmediatePropagation();window.sends++;},true);}''')
   question=page.locator('#chat-question');question.fill('测试');question.press('Shift+Enter');expect(question).to_have_value('测试\n');question.press('Enter');assert page.evaluate('sends')==1
   page.locator('#reader-panel-close').click()
   text=page.locator('main .original').first;text.scroll_into_view_if_needed()
   text.evaluate('''el=>{const w=document.createTreeWalker(el,NodeFilter.SHOW_TEXT);let n;while((n=w.nextNode())&&!n.textContent.trim()){}const r=document.createRange();r.setStart(n,0);r.setEnd(n,Math.min(8,n.length));getSelection().removeAllRanges();getSelection().addRange(r);document.dispatchEvent(new Event('selectionchange'));}''')
   expect(page.locator('#selection-tools')).to_be_visible();page.locator('#selection-highlight').click();expect(page.locator('#marks-count')).to_have_text('1')
   page.reload();expect(page.locator('#marks-count')).to_have_text('1')
   page.set_viewport_size({'width':390,'height':844});page.locator('#ai-open').click();assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
   assert not errors,(folder.name,errors)
   results.append({'paper':folder.name,'ui':'pass','paragraphs':page.locator('main .paragraph-block').count()});print(folder.name,'PASS',flush=True);context.close()
  browser.close()
finally:server.shutdown();server.server_close()
(ROOT/'tools/collection-ui-check.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
