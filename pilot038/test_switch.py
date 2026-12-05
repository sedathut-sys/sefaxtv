"""Real browser controlled HLS switching; three distinct local channels, no external traffic."""
import functools,http.server,json,pathlib,re,shutil,subprocess,tempfile,threading,time
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parent.parent
out=root/'pilot038-results';out.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as td:
    stage=pathlib.Path(td)
    shutil.copytree(root/'pilot036',stage/'pilot036')
    (stage/'pilot027').mkdir()
    shutil.copyfile(root/'pilot027/frame-gate.mjs',stage/'pilot027/frame-gate.mjs')
    stream=stage/'stream';stream.mkdir()
    for name,w,h,hz in [('a',320,180,440),('b',480,270,660),('c',640,360,880)]:
        folder=stream/name;folder.mkdir()
        subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i',f'testsrc2=size={w}x{h}:rate=25','-f','lavfi','-i',f'sine=frequency={hz}:sample_rate=48000','-t','60','-c:v','libx264','-threads','2','-preset','ultrafast','-g','50','-sc_threshold','0','-pix_fmt','yuv420p','-c:a','aac','-f','hls','-hls_time','2','-hls_list_size','0','-hls_flags','omit_endlist','-hls_segment_filename',str(folder/'s%03d.ts'),str(folder/'live.m3u8')],check=True,timeout=60)
    lock=threading.Lock();requests=[]
    class Handler(http.server.SimpleHTTPRequestHandler):
        def log_message(self,*args):pass
        def end_headers(self):
            self.send_header('Cache-Control','no-store');super().end_headers()
        def do_GET(self):
            if re.fullmatch(r'/stream/[abc]/(?:live\.m3u8|s\d{3}\.ts)',self.path):
                with lock:requests.append(self.path)
            super().do_GET()
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(stage)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{server.server_port}'
    result={}
    def count(channel):
        with lock:return sum(x.startswith('/stream/'+channel+'/') for x in requests)
    try:
        with sync_playwright() as p:
            b=p.chromium.launch(channel='chrome')
            page=b.new_page(viewport={'width':1100,'height':800})
            page.goto(base+'/pilot036/')
            page.evaluate("""async () => {
              const {Controller}=await import('./controller.mjs');
              const {ChannelSwitcher}=await import('./channel-switcher.mjs');
              const {hlsDriver}=await import('./hls-driver.mjs');
              const host=document.querySelector('#host');
              window.states=[];window.proof=null;window.starts=[];window.maxVideos=0;window.picks={};
              const show=s=>window.states.push(s);
              const c=new Controller({open:(s,e)=>{
                window.starts.push(s.id);
                const h=hlsDriver(host,r=>{window.proof=r?{...r,id:s.id,t:performance.now()}:null;},s,e);
                window.maxVideos=Math.max(window.maxVideos,host.querySelectorAll('video').length);return h;
              },show});
              window.sw=new ChannelSwitcher({controller:c,show});
              window.pick=id=>{window.picks[id]=performance.now();window.sw.select({id,url:'/stream/'+id+'/live.m3u8'});};
              window.ticker=setInterval(()=>window.sw.tick(),25);
              window.pick('a');
            }""")
            def proof_at(channel,height):
                page.wait_for_function(f"window.proof && window.proof.id==='{channel}' && window.proof.height==={height} && window.proof.frames>=15 && window.sw.controller.state==='playing'",timeout=12000)
                r=page.evaluate(f"() => ({{...window.proof,selectionToProofMs:window.proof.t-window.picks['{channel}']}})")
                assert 0<r['selectionToProofMs']<=8000,r
                return r
            result['a']=proof_at('a',180)
            page.evaluate("""() => {window.pick('b');window.pick('c');}""")
            result['c']=proof_at('c',360)
            assert count('b')==0
            a_count=count('a')
            page.evaluate("window.pick('c')")
            page.wait_for_timeout(1000)
            assert count('a')==a_count
            assert page.evaluate('window.starts')==['a','c']
            page.evaluate("window.pick('b');window.sw.stop()")
            page.wait_for_timeout(500)
            assert count('b')==0 and page.locator('video').count()==0
            page.evaluate("window.pick('b')")
            result['b']=proof_at('b',270)
            result['starts']=page.evaluate('window.starts')
            result['maxVideos']=page.evaluate('window.maxVideos')
            assert result['starts']==['a','c','b'] and result['maxVideos']==1
            assert not any(s['state'] in ('retrying','denied','exhausted','unsupported') for s in page.evaluate('window.states'))
            page.screenshot(path=str(out/'playback.png'))
            page.evaluate("window.sw.stop();clearInterval(window.ticker)")
            assert page.locator('video').count()==0
            result['outcome']='PASS';b.close()
    finally:
        server.shutdown();server.server_close()
        with lock:result['requests']=list(requests)
        (out/'summary.json').write_text(json.dumps(result,indent=2))
        print('SWITCH_RESULT',json.dumps({k:v for k,v in result.items() if k!='requests'}),flush=True)
