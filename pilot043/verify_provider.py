"""One genuine playback check via the documented provider API. No media extraction.
Metadata eligibility must pass first. No retries or access-control workarounds."""
import functools,http.server,json,pathlib,threading,time,sys
from playwright.sync_api import sync_playwright
out=pathlib.Path('pilot043-results');out.mkdir(exist_ok=True)
# Exact metadata from 0.42 provider job 145825358092; do not repeat metadata probe.
chosen={'id':'ROboUHfPUrU','author':'NASA','status':'metadata-available'}
result={'outcome':'UNVERIFIED','live_verified':False,'audio_verified':False}
if chosen is None:
    result['reason']='no-eligible-metadata'
else:
    vid=chosen['id'];result['id']=vid
    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path!='/':self.send_error(404);return
            html="""<!doctype html><meta name="referrer" content="strict-origin-when-cross-origin"><title>SefaXTV playback verification</title>
            <p>Provider playback check — original player, one selection.</p><div id="player"></div><button id="play" disabled>Play test</button>
            <script>
            window.evidence={ready:false,error:null,blocked:false,states:[]};
            window.onYouTubeIframeAPIReady=()=>{
              window.player=new YT.Player('player',{width:640,height:360,videoId:VIDEO_ID,playerVars:{autoplay:0,playsinline:1,controls:1,origin:location.origin},
                events:{onReady:()=>{evidence.ready=true;document.querySelector('#play').disabled=false;},
                  onError:e=>evidence.error=e.data,onAutoplayBlocked:()=>evidence.blocked=true,
                  onStateChange:e=>evidence.states.push(e.data)}});
            };
            document.querySelector('#play').onclick=()=>player.playVideo();
            </script><script src="https://www.youtube.com/iframe_api"></script>""".replace('VIDEO_ID',json.dumps(vid))
            body=html.encode();self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(channel='chrome')
            page=browser.new_page(viewport={'width':900,'height':650})
            restricted=[]
            page.on('response',lambda r:restricted.append(r.status) if r.status==429 else None)
            page.goto(f'http://127.0.0.1:{server.server_port}/',wait_until='domcontentloaded',timeout=20000)
            deadline=time.monotonic()+25
            while time.monotonic()<deadline:
                ev=page.evaluate('window.evidence')
                if ev['ready'] or ev['error'] is not None or restricted:break
                page.wait_for_timeout(250)
            if ev['ready'] and ev['error'] is None and not restricted:
                page.locator('#play').click(timeout=3000)
                samples=[];deadline=time.monotonic()+30
                while time.monotonic()<deadline:
                    ev=page.evaluate('window.evidence')
                    if ev['error'] is not None or ev['blocked'] or restricted:break
                    sample=page.evaluate('()=>({state:player.getPlayerState(),media:player.getCurrentTime(),wall:performance.now()})')
                    samples.append(sample)
                    if len(samples)>=5:
                        a,b=samples[-5],samples[-1]
                        if all(x['state']==1 for x in samples[-5:]) and b['media']-a['media']>=2.5 and b['wall']-a['wall']>=3000:
                            result.update(outcome='PLAYBACK_PASS',media_delta=b['media']-a['media'],wall_ms=b['wall']-a['wall'])
                            break
                    page.wait_for_timeout(1000)
                result['samples']=samples
            result['provider']=page.evaluate('window.evidence')
            result['rate_limited']=bool(restricted)
            if restricted:result['outcome']='UNVERIFIED'
            if result['outcome']!='PLAYBACK_PASS':result['reason']='provider-error-or-no-continuous-progress'
            page.screenshot(path=str(out/'provider-check.png'))
            browser.close()
    except Exception as e:result.update(outcome='UNVERIFIED',reason=type(e).__name__)
    finally:server.shutdown();server.server_close()
(out/'provider-playback.json').write_text(json.dumps(result,indent=2))
print('REAL_PROVIDER_RESULT',json.dumps(result),flush=True)
sys.exit(0 if result['outcome']=='PLAYBACK_PASS' else 2)
