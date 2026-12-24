"""Loopback-only reader and streaming API relay. Never persists or logs credentials."""
from pathlib import Path
import argparse, ipaddress, json, socket, threading, urllib.error, urllib.parse, urllib.request, webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT=Path(__file__).resolve().parent.parent
PAPER_PATH='/code-any-shape/'

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None  # Never forward a user's credential to a redirect target.

def validate_upstream(url):
    parsed=urllib.parse.urlsplit(url)
    if parsed.scheme!='https' or not parsed.hostname or parsed.username or parsed.password or parsed.fragment:
        raise ValueError('转发目标必须是不含用户名或密码的 HTTPS API 地址。')
    addresses=socket.getaddrinfo(parsed.hostname,parsed.port or 443,type=socket.SOCK_STREAM)
    if not addresses or any(not ipaddress.ip_address(item[4][0]).is_global for item in addresses):
        raise ValueError('本地连接服务只转发公网 HTTPS API；本地模型请选择浏览器直连。')
    return url

class ReaderHandler(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs): super().__init__(*args,directory=str(ROOT),**kwargs)
    def log_message(self,*args): pass
    def allowed(self):
        port=self.server.server_address[1]
        if self.headers.get('Host') not in {f'127.0.0.1:{port}',f'localhost:{port}'}: return False
        origin=self.headers.get('Origin')
        return origin in {None,'null','https://chengqian212.github.io',f'http://127.0.0.1:{port}',f'http://localhost:{port}'}
    def end_headers(self):
        origin=self.headers.get('Origin')
        if self.allowed() and origin:
            self.send_header('Access-Control-Allow-Origin',origin)
            self.send_header('Vary','Origin')
            self.send_header('Access-Control-Allow-Methods','GET, POST, OPTIONS')
            self.send_header('Access-Control-Allow-Headers','Content-Type, Authorization, api-key, x-api-key, X-Reader-Upstream')
            self.send_header('Access-Control-Allow-Private-Network','true')
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        super().end_headers()
    def json_reply(self,status,data):
        raw=json.dumps(data,ensure_ascii=False).encode('utf-8')
        self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',str(len(raw)));self.end_headers()
        try:self.wfile.write(raw)
        except (BrokenPipeError,ConnectionResetError):pass
    def do_OPTIONS(self):
        if not self.allowed():return self.json_reply(403,{'error':{'message':'不允许此网页来源访问本地连接服务。'}})
        self.send_response(204);self.end_headers()
    def do_GET(self):
        if not self.allowed():return self.json_reply(403,{'error':{'message':'不允许此网页来源。'}})
        path=urllib.parse.urlsplit(self.path).path
        if path=='/reader-api/health':return self.json_reply(200,{'service':'literature-reader','paper':'2612.11712v1'})
        if path=='/reader-api/models':return self.relay('GET')
        if path=='/':self.path='/index.html'
        # Publish only the actual static reader and its assets, never the enclosing workspace or dotfiles.
        requested=urllib.parse.unquote(urllib.parse.urlsplit(self.path).path)
        target=(ROOT/requested.lstrip('/')).resolve()
        if not target.is_relative_to(ROOT) or any(part.startswith('.') for part in Path(requested).parts) or target.suffix.lower() in {'.py','.pyw','.cmd','.ps1','.log'}:
            return self.json_reply(403,{'error':{'message':'文件不可访问。'}})
        papers={p.name for p in ROOT.iterdir() if p.is_dir() and not p.name.startswith('.') and p.name!='tools' and (p/'index.html').is_file()}
        first=requested.strip('/').split('/')[0]
        if not (requested=='/index.html' or first in papers or requested.startswith('/tools/reader-ui/')):
            return self.json_reply(404,{'error':{'message':'请打开 '+PAPER_PATH}})
        if target.is_dir() and not (target/'index.html').is_file():return self.json_reply(403,{'error':{'message':'不提供目录列表。'}})
        return super().do_GET()
    def do_POST(self):
        if not self.allowed():return self.json_reply(403,{'error':{'message':'不允许此网页来源。'}})
        if urllib.parse.urlsplit(self.path).path!='/reader-api/chat/completions':return self.json_reply(404,{'error':{'message':'接口不存在。'}})
        return self.relay('POST')
    def relay(self,method):
        try:
            upstream=validate_upstream(self.headers.get('X-Reader-Upstream',''))
            expected='/models' if method=='GET' else '/chat/completions'
            if not urllib.parse.urlsplit(upstream).path.rstrip('/').endswith(expected):raise ValueError('转发路径必须为 '+expected)
            size=int(self.headers.get('Content-Length','0'))
            if size<0 or size>2_000_000:raise ValueError('请求过大。')
            body=self.rfile.read(size) if method=='POST' else None
            headers={'Content-Type':'application/json','Accept':'application/json, text/event-stream'}
            for name in ['Authorization','api-key','x-api-key']:
                if self.headers.get(name):headers[name]=self.headers[name]
            request=urllib.request.Request(upstream,data=body,headers=headers,method=method)
            opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
            try:response=opener.open(request,timeout=90)
            except urllib.error.HTTPError as error:response=error
        except (ValueError,OSError,urllib.error.URLError) as error:
            # Do not echo request headers, credentials or user context into errors.
            message=str(error) if isinstance(error,ValueError) else '连接上游失败，请检查网络、网关地址或模型。'
            return self.json_reply(502,{'error':{'message':message}})
        with response:
            self.send_response(response.status)
            self.send_header('Content-Type',response.headers.get('Content-Type','application/json'))
            self.send_header('Connection','close');self.end_headers();self.close_connection=True
            try:
                read=getattr(response,'read1',response.read)
                while True:
                    chunk=read(4096)
                    if not chunk:break
                    self.wfile.write(chunk);self.wfile.flush()
            except (BrokenPipeError,ConnectionResetError,TimeoutError,OSError):pass

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int,default=8765);parser.add_argument('--open',action='store_true');args=parser.parse_args()
    address=f'http://127.0.0.1:{args.port}';url=address+PAPER_PATH
    try:server=ThreadingHTTPServer(('127.0.0.1',args.port),ReaderHandler)
    except OSError:
        try:
            opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
            with opener.open(address+'/reader-api/health',timeout=3) as response:data=json.load(response)
            if data.get('service')=='literature-reader':
                if args.open:webbrowser.open(url)
                return
        except Exception:pass
        raise SystemExit('端口已被其他程序占用。可运行 python serve.py --port 8766 --open。')
    if args.open:threading.Timer(.3,lambda:webbrowser.open(url)).start()
    print('Reader: '+url+'  (Ctrl+C to stop)')
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()

if __name__=='__main__':main()
