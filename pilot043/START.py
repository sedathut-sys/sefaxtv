"""Serve the packaged player on loopback; no installation or AI dependencies."""
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import argparse,os,socket,sys,webbrowser
PORT=18742
class LocalServer(ThreadingHTTPServer):
    allow_reuse_address=os.name!='nt'
    def server_bind(self):
        if os.name=='nt':self.socket.setsockopt(socket.SOL_SOCKET,socket.SO_EXCLUSIVEADDRUSE,1)
        super().server_bind()
ROOT=Path(__file__).resolve().parent
ALLOWED={'/pilot036/'+p for p in ['index.html','viewer.mjs','controller.mjs','channel-switcher.mjs','hls-driver.mjs','catalog.mjs','catalog-ui.mjs','embed-driver.mjs','vendor/hls.mjs']}|{'/pilot027/frame-gate.mjs'}
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*args,**kwargs):super().__init__(*args,directory=str(ROOT),**kwargs)
    def allowed(self):
        return self.headers.get('Host')==f'127.0.0.1:{self.server.server_port}' and self.path in ALLOWED
    def do_GET(self):
        if not self.allowed():self.send_error(404);return
        super().do_GET()
    def do_HEAD(self):
        if not self.allowed():self.send_error(404);return
        super().do_HEAD()
    def end_headers(self):
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Referrer-Policy','strict-origin-when-cross-origin')
        self.send_header('Cache-Control','no-store')
        super().end_headers()
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--no-browser',action='store_true',help='Do not open browser (automation or manual launch)')
    args=parser.parse_args()
    try:server=LocalServer(('127.0.0.1',PORT),Handler)
    except OSError as exc:
        print(f'SefaXTV yerel port {PORT} kullanılamıyor. Önceki oturumu kapatıp tekrar deneyin. ({exc})',file=sys.stderr,flush=True)
        return 2
    with server:
        url=f'http://127.0.0.1:{PORT}/pilot036/index.html'
        print('SefaXTV:',url,flush=True)
        if not args.no_browser:webbrowser.open(url)
        try:server.serve_forever()
        except KeyboardInterrupt:pass
    return 0
if __name__=='__main__':raise SystemExit(main())
