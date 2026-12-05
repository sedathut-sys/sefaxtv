"""Actual HLS ABR under deterministic local throughput changes; no external traffic."""
import functools,http.server,json,pathlib,re,shutil,subprocess,tempfile,threading,time
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parent.parent
out=root/'pilot037-results';out.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as td:
    stage=pathlib.Path(td)
    shutil.copytree(root/'pilot036',stage/'pilot036')
    (stage/'pilot027').mkdir()
    shutil.copyfile(root/'pilot027/frame-gate.mjs',stage/'pilot027/frame-gate.mjs')
    stream=stage/'stream';stream.mkdir()
    specs=[('low',160,90,120,210000),('mid',320,180,380,490000),('high',640,360,900,1050000)]
    for name,w,h,rate,bw in specs:
        folder=stream/name;folder.mkdir()
        subprocess.run(['ffmpeg','-v','error','-f','lavfi','-i',f'testsrc2=size={w}x{h}:rate=25','-f','lavfi','-i','sine=frequency=440:sample_rate=48000','-t','140','-c:v','libx264','-threads','2','-preset','ultrafast','-b:v',f'{rate}k','-minrate',f'{rate}k','-maxrate',f'{rate}k','-bufsize',f'{rate*2}k','-x264-params','nal-hrd=cbr:force-cfr=1','-g','50','-sc_threshold','0','-pix_fmt','yuv420p','-c:a','aac','-b:a','48k','-f','hls','-hls_time','2','-hls_list_size','0','-hls_flags','omit_endlist','-hls_segment_filename',str(folder/'s%03d.ts'),str(folder/'all.m3u8')],check=True,timeout=90)
        assert len(list(folder.glob('s*.ts')))==70
    (stream/'master.m3u8').write_text('#EXTM3U\n#EXT-X-VERSION:3\n'+''.join(f'#EXT-X-STREAM-INF:BANDWIDTH={bw},RESOLUTION={w}x{h}\n{name}/live.m3u8\n' for name,w,h,rate,bw in specs))
    lock=threading.Lock()
    epoch=time.monotonic()
    net={'bps':5_000_000,'phase':'fast'}
    transfers=[]
    def phase(name,bps):
        with lock:net.update(phase=name,bps=bps)
    class Handler(http.server.SimpleHTTPRequestHandler):
        def log_message(self,*a):pass
        def end_headers(self):
            self.send_header('Cache-Control','no-store');super().end_headers()
        def do_GET(self):
            playlist=re.fullmatch(r'/stream/(low|mid|high)/live\.m3u8',self.path)
            if playlist:
                end=min(70,18+int((time.monotonic()-epoch)/2))
                start=max(0,end-12)
                body=('#EXTM3U\n#EXT-X-VERSION:3\n#EXT-X-TARGETDURATION:2\n'+f'#EXT-X-MEDIA-SEQUENCE:{start}\n'+''.join(f'#EXTINF:2.0,\ns{i:03d}.ts\n' for i in range(start,end))).encode()
                self.send_response(200);self.send_header('Content-Type','application/vnd.apple.mpegurl');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body);return
            seg=re.fullmatch(r'/stream/(low|mid|high)/(s\d{3}\.ts)',self.path)
            if not seg:return super().do_GET()
            f=stream/seg[1]/seg[2]
            if not f.is_file():self.send_error(404);return
            data=f.read_bytes();self.send_response(200);self.send_header('Content-Type','video/mp2t');self.send_header('Content-Length',str(len(data)));self.end_headers()
            started=time.monotonic();sent=0
            with lock:initial=net['phase']
            try:
                for offset in range(0,len(data),2048):
                    chunk=data[offset:offset+2048]
                    with lock:bps=net['bps']
                    time.sleep(len(chunk)*8/bps)
                    self.wfile.write(chunk);self.wfile.flush();sent+=len(chunk)
            except (BrokenPipeError,ConnectionResetError):pass
            finally:
                with lock:transfers.append({'phase':initial,'level':seg[1],'segment':seg[2],'bytes':sent,'total':len(data),'seconds':time.monotonic()-started})
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(stage)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{server.server_port}'
    result={}
    try:
        with sync_playwright() as p:
            b=p.chromium.launch(channel='chrome')
            page=b.new_page(viewport={'width':1100,'height':800})
            page.goto(base+'/pilot036/')
            page.evaluate("""async () => {
              const {Controller}=await import('./controller.mjs');
              const {hlsDriver}=await import('./hls-driver.mjs');
              window.states=[];window.samples=[];window.proof=null;
              window.test=new Controller({open:(s,e)=>hlsDriver(document.querySelector('#host'),r=>{
                window.proof=r;
                if(r)window.samples.push({...r,t:performance.now()});
              },s,e),show:s=>window.states.push(s)});
              window.ticker=setInterval(()=>window.test.tick(),100);
              window.test.select({url:'/stream/master.m3u8'});
            }""")
            def proof_at(height,timeout):
                page.wait_for_function(f"window.proof && window.proof.height==={height} && window.proof.frames>=15 && window.test.state==='playing'",timeout=timeout)
                r=page.evaluate('window.proof')
                assert r['auto'] is True and r['live'] is True and r['bufferSeconds']>=0
                assert r['bandwidthKbps']>0
                return r
            result['fast']=proof_at(360,35000)
            phase('slow',320000)
            result['slow']=proof_at(90,55000)
            phase('recovered',5_000_000)
            result['recovered']=proof_at(360,55000)
            result['states']=page.evaluate('window.states')
            result['samples']=page.evaluate('window.samples')
            assert page.locator('video').count()==1
            assert not any(x['state'] in ('retrying','exhausted','denied','unsupported') for x in result['states']),result['states']
            page.screenshot(path=str(out/'playback.png'))
            page.evaluate("window.test.stop();clearInterval(window.ticker)")
            assert page.locator('video').count()==0
            b.close()
            result['outcome']='PASS'
    finally:
        server.shutdown();server.server_close()
        with lock:result['transfers']=list(transfers)
        (out/'summary.json').write_text(json.dumps(result,indent=2))
        print('ABR_RESULT',json.dumps({k:v for k,v in result.items() if k not in ('transfers','samples')}),flush=True)
