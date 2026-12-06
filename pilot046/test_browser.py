"""Same portable core in real Chromium, Firefox and WebKit engines; no microphone or network."""
import functools,http.server,json,pathlib,threading
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parent
out=root/'results';out.mkdir(exist_ok=True)
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
try:
    with sync_playwright() as p:
        results={}
        for name in ('chromium','firefox','webkit'):
            b=getattr(p,name).launch()
            page=b.new_page(viewport={'width':390,'height':844})
            page.goto(f'http://127.0.0.1:{server.server_port}/test.html')
            page.wait_for_function('window.result!==undefined',timeout=10000)
            result=page.evaluate('window.result')
            results[name]=result
            print('BROWSER_SEGMENT_RESULT',name,json.dumps(result),flush=True)
            b.close()
            assert result['outcome']=='PASS',result
        (out/'summary.json').write_text(json.dumps(results,indent=2))
finally:server.shutdown();server.server_close()
