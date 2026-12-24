"""Exercise annotation persistence and real streaming through a loopback mock API."""
from pathlib import Path
import importlib.util, json, threading, time, urllib.request, urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright, expect

ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('reader_server',ROOT/'serve.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
calls=[]
state={'mode':'stream'}
DUMMY_KEY='reader-test-placeholder'

class MockAPI(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_GET(self):
        self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers()
        self.wfile.write(json.dumps({'data':[{'id':'mock-paper-model'}]}).encode())
    def do_POST(self):
        body=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        calls.append({'body':body,'auth':self.headers.get('Authorization')})
        mode=state['mode']
        if mode=='error':
            self.send_response(401);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(b'{"error":{"message":"mock unauthorized"}}');return
        if mode in {'wrapped','envelope-error'}:
            payload={'code':200,'data':{'choices':[{'message':{'content':[{'type':'output_text','text':'包装响应正文 [P029]'}]},'finish_reason':'stop'}]}} if mode=='wrapped' else {'code':'model_unavailable','message':'mock model unavailable'}
            self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers();self.wfile.write(json.dumps(payload,ensure_ascii=False).encode());return
        if not body.get('stream'):
            self.send_response(200);self.send_header('Content-Type','application/json');self.end_headers()
            self.wfile.write(json.dumps({'choices':[{'message':{'content':'非流式回答 [P029]'}}]},ensure_ascii=False).encode());return
        self.send_response(200);self.send_header('Content-Type','application/json' if mode=='wrong-type' else 'text/event-stream');self.end_headers()
        chunks=['几何奖励','检查形状是否正确。','见 [P029]。','<img src=x onerror=alert(1)>']
        if mode=='slow':chunks=['逐步生成…']*40
        if mode in {'reasoning','reasoning-only','filter'}:chunks=['最终正文 [P029]'] if mode=='reasoning' else []
        try:
            if mode in {'reasoning','reasoning-only'}:
                reasoning={'model':body['model'],'choices':[{'delta':{'reasoning_content':'内部推理样本，不应显示或落盘。'},'finish_reason':None}]}
                self.wfile.write(('data: '+json.dumps(reasoning,ensure_ascii=False)+'\n\n').encode());self.wfile.flush()
            for text in chunks:
                data=('data: '+json.dumps({'choices':[{'delta':{'content':text},'finish_reason':None}]},ensure_ascii=False)+'\r\n\r\n').encode()
                # Split UTF-8 and CRLF boundaries across writes.
                for i in range(0,len(data),7):self.wfile.write(data[i:i+7]);self.wfile.flush();time.sleep(.002)
                time.sleep(.12 if mode=='slow' else .04)
            if mode!='truncated':
                reason='length' if mode in {'reasoning-only','limited'} else 'content_filter' if mode=='filter' else 'stop'
                payload={'choices':[{'delta':{},'finish_reason':reason}]}
                if mode=='reasoning-only':payload['usage']={'completion_tokens':2048,'completion_tokens_details':{'reasoning_tokens':2048}}
                self.wfile.write(('data: '+json.dumps(payload)+'\n\ndata: [DONE]\n\n').encode());self.wfile.flush()
        except (BrokenPipeError,ConnectionResetError,ConnectionAbortedError):pass

mock=ThreadingHTTPServer(('127.0.0.1',0),MockAPI)
mock_base='http://127.0.0.1:'+str(mock.server_address[1])+'/v1'
original_validate=module.validate_upstream
def validate_for_test(url):
    if url in {mock_base+'/models',mock_base+'/chat/completions'}:return url
    return original_validate(url)
module.validate_upstream=validate_for_test
server=ThreadingHTTPServer(('127.0.0.1',0),module.ReaderHandler)
for service in [mock,server]:threading.Thread(target=service.serve_forever,daemon=True).start()
origin='http://127.0.0.1:'+str(server.server_address[1])
url=origin+'/code-any-shape/'
out=ROOT/'source/preview';out.mkdir(exist_ok=True)

def select_text(page,selector,length):
    page.locator(selector).scroll_into_view_if_needed()
    page.locator(selector).evaluate('''(element,length)=>{const w=document.createTreeWalker(element,NodeFilter.SHOW_TEXT);let n=w.nextNode();const range=document.createRange();range.setStart(n,0);range.setEnd(n,Math.min(n.length,length));const s=getSelection();s.removeAllRanges();s.addRange(range);document.dispatchEvent(new Event('selectionchange'));}''',length)
    expect(page.locator('#selection-tools')).to_be_visible()

try:
    with sync_playwright() as p:
        executable=Path('C:/Users/Qian Cheng/AppData/Local/ms-playwright/chromium_headless_shell-1208/chrome-headless-shell-win64/chrome-headless-shell.exe')
        browser=p.chromium.launch(headless=True,executable_path=str(executable) if executable.exists() else None,downloads_path=str(out))
        context=browser.new_context(viewport={'width':1800,'height':1100},accept_downloads=True)
        def assets(route):
            name=route.request.url.split('/assets/')[-1].split('?')[0]
            asset=ROOT/'assets'/name
            if asset.is_file():route.fulfill(path=str(asset),content_type='image/png')
            else:route.abort()
        context.route('https://raw.githubusercontent.com/**/assets/**',assets)
        page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(url);page.wait_for_timeout(200)
        select_text(page,'#P003 .original p',35)
        quote=page.evaluate('getSelection().toString()')
        page.locator('#selection-highlight').click()
        expect(page.locator('#marks-count')).to_have_text('1')
        select_text(page,'#P005 .translation p',19)
        page.locator('#selection-highlight').click()
        expect(page.locator('#marks-count')).to_have_text('2')
        page.reload();expect(page.locator('#marks-count')).to_have_text('2')
        assert page.evaluate('CSS.highlights.get("reader-yellow").size')==2
        page.locator('#P003').scroll_into_view_if_needed();page.screenshot(path=str(out/'yellow-highlight-desktop.png'))
        page.locator('#marks-open').click()
        with page.expect_download() as download:page.locator('#marks-export').click()
        exported=download.value;exported.save_as(out/'highlights-test.json')
        page.locator('.mark-card').first.get_by_role('button',name='删除',exact=True).click()
        expect(page.locator('#marks-count')).to_have_text('1')
        page.locator('#marks-file').set_input_files(str(out/'highlights-test.json'))
        expect(page.locator('#marks-count')).to_have_text('2')
        page.locator('#marks-file').set_input_files({'name':'bad.json','mimeType':'application/json','buffer':b'{"paper":"wrong","version":1,"marks":[]}'})
        expect(page.locator('#marks-count')).to_have_text('2')
        page.locator('.mark-card').last.get_by_role('button',name='问 AI',exact=True).click()
        expect(page.locator('#quote-text')).to_contain_text(quote)
        page.locator('#api-advanced').evaluate('(e)=>e.open=true')
        page.locator('#api-base').fill(mock_base);page.locator('#api-key').fill(DUMMY_KEY)
        page.locator('#api-save').click()
        expect(page.locator('#api-settings')).not_to_have_attribute('open','')
        expect(page.locator('#api-summary-text')).to_contain_text('mock-paper-model')
        expect(page.locator('#api-key')).to_be_hidden()
        stored=page.evaluate('localStorage.getItem("literature-reader:2612.11712v1:api")')
        assert DUMMY_KEY not in stored
        page.locator('#api-settings > summary').click()
        page.locator('#api-load-models').click()
        expect(page.locator('#api-model')).to_have_value('mock-paper-model')
        page.locator('#chat-question').fill('第一行')
        page.locator('#chat-question').press('Shift+Enter')
        expect(page.locator('#chat-question')).to_have_value('第一行\n')
        page.locator('#chat-question').dispatch_event('keydown',{'key':'Enter','isComposing':True,'keyCode':229})
        assert not calls,'Shift+Enter and IME confirmation must not submit a question'
        page.locator('#chat-question').fill('为什么几何奖励比执行奖励重要？')
        page.locator('#chat-question').press('Enter')
        expect(page.locator('#chat-stop')).to_be_enabled()
        expect(page.locator('.chat-message.assistant').last).to_contain_text('几何奖励')
        expect(page.locator('#chat-state')).to_contain_text('回答完成',timeout=20000)
        assert calls[-1]['auth']=='Bearer '+DUMMY_KEY
        assert calls[-1]['body']['model']=='mock-paper-model'
        assert quote in calls[-1]['body']['messages'][0]['content']
        assert '[P029]' in calls[-1]['body']['messages'][0]['content']
        assert not page.locator('.chat-message-content img').count(),'AI HTML must be rendered as text'
        assert page.locator('.chat-message-content a[href="#P029"]').count()
        page.screenshot(path=str(out/'ai-answer-desktop.png'))
        page.locator('#chat-question').fill('那缺失部件如何检查？');page.locator('#chat-send').click()
        expect(page.locator('#chat-state')).to_contain_text('回答完成',timeout=20000)
        assert len(calls[-1]['body']['messages'])==4,'Follow-up must include previous turn'
        page.locator('#quote-clear').click();page.locator('#chat-question').fill('图 5 的横轴是什么意思？')
        page.locator('#chat-send').click();expect(page.locator('#chat-state')).to_contain_text('回答完成',timeout=20000)
        assert '[figure-5]' in calls[-1]['body']['messages'][0]['content'],'A figure query must include its actual caption and analysis'
        # Reload persistence and default non-persistence of the key.
        page.reload();page.locator('#ai-open').click()
        expect(page.locator('#api-key')).to_have_value('')
        assert page.locator('.chat-message').count()==6
        page.locator('#api-key').fill(DUMMY_KEY)
        page.locator('#api-advanced').evaluate('(e)=>e.open=true')
        page.locator('#api-stream').uncheck()
        page.locator('#chat-question').fill('非流式也能回答吗？');page.locator('#chat-send').click()
        expect(page.locator('#chat-state')).to_contain_text('回答完成')
        expect(page.locator('.chat-message.assistant').last).to_contain_text('非流式回答')
        # Error recovery and an actual aborted stream.
        page.locator('#api-settings').evaluate('(e)=>e.open=true')
        page.locator('#api-stream').check();state['mode']='error'
        page.locator('#chat-question').fill('测试错误');page.locator('#chat-send').click()
        expect(page.locator('#chat-state')).to_contain_text('401')
        expect(page.locator('#chat-send')).to_be_enabled()
        state['mode']='slow';page.locator('#chat-question').fill('测试停止');page.locator('#chat-send').click()
        expect(page.locator('.chat-message.assistant').last).to_contain_text('逐步生成')
        page.locator('#chat-stop').click();expect(page.locator('#chat-state')).to_contain_text('已停止')
        state['mode']='truncated';page.locator('#chat-question').fill('测试断线');page.locator('#chat-send').click()
        expect(page.locator('#chat-state')).to_contain_text('提前结束',timeout=20000)
        state['mode']='wrapped';page.locator('#chat-question').fill('测试网关包装');page.locator('#chat-question').press('Enter')
        expect(page.locator('#chat-state')).to_contain_text('回答完成',timeout=20000)
        expect(page.locator('.chat-message.assistant').last).to_contain_text('包装响应正文')
        state['mode']='wrong-type';page.locator('#chat-question').fill('测试误标响应头');page.locator('#chat-question').press('Enter')
        expect(page.locator('#chat-state')).to_contain_text('回答完成',timeout=20000)
        # Kimi K3.2 requires a distinct token parameter, effort and full assistant history.
        page.locator('#api-settings').evaluate('(e)=>e.open=true')
        page.locator('#api-model').fill('kimi-k3.2-flash')
        state['mode']='reasoning';page.locator('#chat-question').fill('Kimi 测试');page.locator('#chat-question').press('Enter')
        expect(page.locator('#chat-state')).to_contain_text('回答完成',timeout=20000)
        expect(page.locator('.chat-message.assistant').last).to_contain_text('最终正文')
        request=calls[-1]['body'];assert request['reasoning_effort']=='low' and request['max_completion_tokens']==16384 and 'max_tokens' not in request
        assert len(request['messages'])==2,'A new Kimi model must not inherit incomplete reconstructed messages'
        assert '内部推理样本' not in page.evaluate('JSON.stringify(localStorage)'),'Reasoning must stay out of local storage'
        page.locator('#chat-question').fill('Kimi 继续');page.locator('#chat-question').press('Enter')
        expect(page.locator('#chat-state')).to_contain_text('回答完成',timeout=20000)
        assert calls[-1]['body']['messages'][2]['reasoning_content']=='内部推理样本，不应显示或落盘。'
        assert calls[-1]['body']['messages'][2]['content']=='最终正文 [P029]'
        state['mode']='reasoning-only';page.locator('#chat-question').fill('测试推理耗尽');page.locator('#chat-question').press('Enter')
        expect(page.locator('#chat-state')).to_contain_text('预算已用于推理',timeout=20000)
        expect(page.locator('#chat-diagnostics-text')).to_contain_text('length')
        expect(page.locator('.chat-message.assistant').last).not_to_contain_text('内部推理样本')
        state['mode']='limited';page.locator('#chat-question').fill('测试截断正文');page.locator('#chat-question').press('Enter')
        expect(page.locator('#chat-state')).to_contain_text('达到输出上限',timeout=20000)
        expect(page.locator('.chat-message.assistant').last).to_contain_text('几何奖励')
        state['mode']='filter';page.locator('#chat-question').fill('测试过滤');page.locator('#chat-question').press('Enter')
        expect(page.locator('#chat-state')).to_contain_text('内容过滤',timeout=20000)
        state['mode']='envelope-error';page.locator('#chat-question').fill('测试网关报错');page.locator('#chat-question').press('Enter')
        expect(page.locator('#chat-state')).to_contain_text('mock model unavailable',timeout=20000)
        page.set_viewport_size({'width':390,'height':844});page.screenshot(path=str(out/'ai-panel-mobile.png'))
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
        assert not errors,errors
        fallback=context.new_page();fallback.add_init_script('window.Highlight=undefined;')
        fallback.goto(url)
        expect(fallback.locator('mark.reader-yellow')).to_have_count(2)
        before=fallback.locator('#P003 .translation p').text_content()
        select_text(fallback,'#P003 .translation p',10)
        fallback.locator('#selection-highlight').click()
        expect(fallback.locator('#marks-count')).to_have_text('3')
        assert fallback.locator('#P003 .translation p').text_content()==before
        browser.close()
    # Reject other websites and private-network upstream targets.
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:opener.open(urllib.request.Request(origin+'/reader-api/health',headers={'Origin':'https://unrelated.example'}));raise AssertionError('Unexpected origin accepted')
    except urllib.error.HTTPError as e:assert e.code==403
    try:original_validate('https://127.0.0.1/v1/models');raise AssertionError('Private upstream accepted')
    except ValueError:pass
    print('PASS: annotations, key privacy, Enter/IME, streaming/JSON/wrappers, Kimi K3.2 token+effort profile, full assistant follow-ups, private in-memory reasoning, empty/length/filter diagnostics, errors/stop, mobile and origin checks.')
finally:
    for service in [mock,server]:service.shutdown();service.server_close()
