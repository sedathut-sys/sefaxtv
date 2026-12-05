"""Controlled actual browser HLS playback; no external broadcaster traffic."""
import functools,http.server,json,pathlib,subprocess,tempfile,threading,time,shutil
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parent.parent
out=root/'pilot036-results';out.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as td:
    stage=pathlib.Path(td)
    shutil.copytree(root/'pilot036',stage/'pilot036')
    (stage/'pilot027').mkdir()
    shutil.copyfile(root/'pilot027/frame-gate.mjs',stage/'pilot027/frame-gate.mjs')
    stream=stage/'stream';stream.mkdir()
    subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i','testsrc2=size=320x180:rate=25','-f','lavfi','-i','sine=frequency=440:sample_rate=48000','-t','40','-c:v','libx264','-preset','ultrafast','-g','50','-sc_threshold','0','-pix_fmt','yuv420p','-c:a','aac','-f','hls','-hls_time','2','-hls_list_size','0','-hls_flags','omit_endlist','-hls_segment_filename',str(stream/'s%03d.ts'),str(stream/'live.m3u8')],check=True,timeout=45)
    requests={'live':0,'denied':0}
    class Handler(http.server.SimpleHTTPRequestHandler):
        def do_GET(self):
            if self.path=='/stream/live.m3u8':
                requests['live']+=1
                if requests['live']==1:self.send_error(503);return
            if self.path=='/stream/denied.m3u8':
                requests['denied']+=1;self.send_error(429);return
            super().do_GET()
        def end_headers(self):
            self.send_header('Cache-Control','no-store');super().end_headers()
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(stage)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{server.server_port}'
    try:
        with sync_playwright() as p:
            b=p.chromium.launch(channel='chrome')
            page=b.new_page()
            page.goto(base+'/pilot036/')
            page.evaluate("""async () => {
              const {Controller}=await import('./controller.mjs');
              const {hlsDriver}=await import('./hls-driver.mjs');
              window.results=[];window.proof=null;
              window.test=new Controller({open:(s,e)=>hlsDriver(document.querySelector('#host'),r=>{window.proof=r;},s,e),show:s=>window.results.push(s),delays:[100,200]});
              window.ticker=setInterval(()=>window.test.tick(),50);
              window.test.select({url:'/stream/live.m3u8'});
            }""")
            page.wait_for_function("window.proof && window.proof.frames>=50 && window.test.state==='playing'",timeout=45000)
            result=page.evaluate("""() => ({states:window.results,proof:window.proof,videos:document.querySelectorAll('video').length})""")
            assert result['videos']==1 and result['proof']['auto'] is True
            assert any(x['state']=='retrying' and x['reason']=='http-503' for x in result['states']),result
            assert requests['live']>=2
            page.screenshot(path=str(out/'playback.png'))
            page.evaluate("window.test.select({url:'/stream/denied.m3u8'})")
            page.wait_for_function("window.test.state==='denied'",timeout=15000)
            page.wait_for_timeout(1200)
            assert requests['denied']==1 and page.locator('video').count()==0
            page.evaluate("window.test.stop();clearInterval(window.ticker)")
            result['requests']=requests
            (out/'summary.json').write_text(json.dumps(result,indent=2))
            print('PASS actual browser HLS frame progression after HTTP 503, one video, automatic quality enabled, HTTP 429 no retry',json.dumps(result),flush=True)
            b.close()
    finally:server.shutdown();server.server_close()
