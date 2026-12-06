"""Paced owned WebM uploads while a real Chrome HLS player follows the open playlist."""
import json,pathlib,re,subprocess,tempfile,threading,time,urllib.request
from live_assets import RollingCapture,serve,assets
from playwright.sync_api import sync_playwright,expect
ROOT=pathlib.Path(__file__).resolve().parent
DURATION=4.2
COUNT=21
def ff(*args):
    subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*map(str,args)],check=True,timeout=20)
class Worker:
    def run(self,src,dst,slot,domain):
        # Actual encoded media, synthetic substitute for the AI output.
        ff("-i",src,"-f","lavfi","-i","sine=frequency=880:sample_rate=48000","-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-t",slot,"-muxdelay","0","-muxpreload","0","-f","mpegts",dst)
        return {"compute_seconds":.1}
def wait(f,timeout=15):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        if f():return
        time.sleep(.03)
    raise AssertionError("condition timeout")
with tempfile.TemporaryDirectory() as td:
    root=pathlib.Path(td);clip=root/"owned.webm";local=root/"session";local.mkdir()
    ff("-f","lavfi","-i","testsrc2=size=320x180:rate=25","-f","lavfi","-i","sine=frequency=440:sample_rate=48000","-t",DURATION,"-c:v","libvpx","-deadline","realtime","-c:a","libopus",clip)
    data=clip.read_bytes();s=RollingCapture(local,"general",Worker,budget=3)
    assets(s,ROOT/"hls.mjs")
    server,url=serve(s);threading.Thread(target=server.serve_forever,daemon=True).start()
    t=threading.Thread(target=s.run);t.start()
    origin="http://127.0.0.1:"+str(server.server_port)
    abort=threading.Event();errors=[];producer=None;requests=set();samples=[]
    def post(name,body=b""):
        req=urllib.request.Request(url+name,data=body,headers={"Origin":origin,"Content-Type":"video/webm"},method="POST")
        with urllib.request.urlopen(req,timeout=8) as res:assert res.status==204
    def push(i):
        post(f"clip/{i}",data)
        wait(lambda:s.totals["published"]==i+1)
    def produce():
        try:
            clock=time.monotonic()
            for i in range(5,COUNT):
                if abort.wait(max(0,clock+(i-4)*DURATION-time.monotonic())):return
                push(i)
            # Keep the playlist open until the observation ends.
        except Exception as exc:errors.append(str(exc));abort.set()
    try:
        wait(lambda:s.ready)
        for i in range(5):push(i)
        with sync_playwright() as p:
            b=p.chromium.launch(channel="chrome")
            page=b.new_page();page.on("response",lambda res:requests.add(int(m.group(1))) if res.status==200 and (m:=re.search(r"/seg-(\d+)\.ts$",res.url)) else None)
            page.goto(url);expect(page.locator("#play")).to_be_enabled(timeout=10000)
            v=page.locator("#v")
            v.evaluate("""v => { window.frames=0; const next=()=>{window.frames++;v.requestVideoFrameCallback(next)};v.requestVideoFrameCallback(next); }""")
            page.click("#play")
            expect(page.locator("#audio-mode")).to_have_attribute("data-mode",re.compile("^(dub|original)$"),timeout=20000)
            producer=threading.Thread(target=produce);producer.start()
            start=time.monotonic();last_progress=start;last_frames=-1;max_gap=0
            while time.monotonic()-start<76:
                if errors:raise AssertionError(errors)
                snap=v.evaluate("""v => ({time:v.currentTime,frames:window.frames,paused:v.paused,ended:v.ended,ready:v.readyState,sequence:document.querySelector('#audio-mode').dataset.sequence})""")
                now=time.monotonic()
                if snap["frames"]>last_frames:
                    max_gap=max(max_gap,now-last_progress);last_frames=snap["frames"];last_progress=now
                assert now-last_progress<10,"decoded frames stopped"
                assert not snap["ended"] and not snap["paused"],snap
                assert "#EXT-X-ENDLIST" not in (s.public/"live.m3u8").read_text()
                samples.append({"elapsed":round(now-start,3),**snap,"published":s.totals["published"]})
                if s.totals["published"]==COUNT and str(snap["sequence"]).isdigit() and int(snap["sequence"])>=12 and snap["time"]-samples[0]["time"]>=48:break
                page.wait_for_timeout(400)
            assert s.totals["published"]==COUNT and not errors
            assert max(requests)>=12 and 0<len(samples)
            assert samples[-1]["time"]-samples[0]["time"]>=48
            assert samples[-1]["frames"]-samples[0]["frames"]>=800
            assert int(samples[-1]["sequence"])>=12
            assert len(list(s.public.glob("seg-*.ts")))<=16
            assert max_gap<10
            report={"scope":"paced synthetic WebM; real decoded frames, simulated AI; not 24h or physical capture","published":s.totals,"first":samples[0],"last":samples[-1],"max_observed_frame_gap_s":max_gap,"segments_requested":sorted(requests),"open_playlist":True}
            out=pathlib.Path("pilot054-results");out.mkdir(exist_ok=True)
            (out/"summary.json").write_text(json.dumps(report,indent=2))
            (out/"samples.json").write_text(json.dumps(samples,indent=2))
            print("LIVE_RESULT",json.dumps(report),flush=True)
            post("finish");assert s.done.wait(10)
            page.click("#stop");b.close()
            print("PASS open playlist reload, advancing decoded frames, new fragments and bounded rolling storage",flush=True)
    finally:
        abort.set()
        if producer:producer.join(timeout=20)
        s.stop.set();t.join();server.shutdown();server.server_close()
