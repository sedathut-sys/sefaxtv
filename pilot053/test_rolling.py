"""Real WebM/TS/HTTP rollover, one held AI job; no real models or external stream."""
import json,pathlib,re,subprocess,tempfile,threading,time,urllib.request,urllib.error
from rolling import RollingCapture,serve,assets,WINDOW,RETAIN
from playwright.sync_api import sync_playwright,expect
ROOT=pathlib.Path(__file__).resolve().parent
def ff(*args):
    subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*map(str,args)],check=True,timeout=20)
class Worker:
    def __init__(self):self.calls=0;self.release=threading.Event();self.entered=threading.Event();self.completed=threading.Event()
    def run(self,src,dst,slot,domain):
        self.calls+=1;slow=self.calls==2
        if slow:self.entered.set();self.release.wait(90)
        try:
            assert src.is_file()
            ff("-i",src,"-f","lavfi","-i","sine=frequency=880:sample_rate=48000","-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-t",slot,"-muxdelay","0","-muxpreload","0","-f","mpegts",dst)
            return {"compute_seconds":.1}
        finally:
            if slow:self.completed.set()
def wait(f,timeout=15):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        if f():return
        time.sleep(.03)
    raise AssertionError("condition timeout")
with tempfile.TemporaryDirectory() as td:
    root=pathlib.Path(td);clip=root/"owned.webm";local=root/"session";local.mkdir()
    ff("-f","lavfi","-i","testsrc2=size=320x180:rate=25","-f","lavfi","-i","sine=frequency=440:sample_rate=48000","-t","4.2","-c:v","libvpx","-deadline","realtime","-c:a","libopus",clip)
    data=clip.read_bytes();w=Worker();s=RollingCapture(local,"general",lambda:w,budget=3)
    assets(s,ROOT/"hls.mjs")
    server,url=serve(s);threading.Thread(target=server.serve_forever,daemon=True).start();t=threading.Thread(target=s.run);t.start()
    origin="http://127.0.0.1:"+str(server.server_port)
    def post(name,data=b"",o=origin):
        req=urllib.request.Request(url+name,data=data,headers={"Origin":o,"Content-Type":"video/webm"},method="POST")
        with urllib.request.urlopen(req,timeout=8) as res:assert res.status==204
    def get(name):
        with urllib.request.urlopen(url+name,timeout=5) as res:return res.read()
    def denied(name,code,post_data=None,o=origin):
        try:
            if post_data is None:get(name)
            else:post(name,post_data,o)
            raise AssertionError("unexpected success "+name)
        except urllib.error.HTTPError as e:assert e.code==code,(e.code,code)
    try:
        wait(lambda:s.ready);denied("clip/0",403,data,"https://wrong.invalid")
        for i in range(20):
            post(f"clip/{i}",data);wait(lambda:s.totals["published"]==i+1)
            wait(lambda:len(list(s.public.glob("seg-*.ts")))<=RETAIN)
            manifest=get("live.m3u8").decode();seq=max(0,i-WINDOW+1)
            assert f"#EXT-X-MEDIA-SEQUENCE:{seq}\n" in manifest
            assert f"#EXT-X-DISCONTINUITY-SEQUENCE:{seq}\n" in manifest
            assert re.findall(r"^seg-(\d+)\.ts$",manifest,re.M)==[str(j) for j in range(seq,i+1)]
            assert all((s.public/f"seg-{j}.ts").is_file() for j in range(seq,i+1))
            if i>=1:
                assert w.entered.is_set() and not w.completed.is_set()
                assert (s.private/"part-1"/"source.ts").is_file()
                assert s.rows[-1]["mode"]=="original"
            if i>=2:assert s.rows[-1]["reason"]=="worker-busy"
        assert w.calls==2
        denied("seg-0.ts",404);denied("clip/19",409,data)
        old=get("seg-19.ts");w.release.set();assert w.completed.wait(10)
        wait(lambda:not list(s.private.iterdir()))
        assert get("seg-19.ts")==old
        post("clip/20",data);wait(lambda:s.totals["published"]==21)
        assert s.rows[-1]["mode"]=="dub"
        post("finish");assert s.done.wait(10);assert not list(s.private.iterdir())
        assert s.totals=={"published":21,"dub":2,"original":19}
        assert get("live.m3u8").decode().endswith("#EXT-X-ENDLIST\n")
        assert len(list(s.public.glob("seg-*.ts")))==RETAIN
        assert len(json.loads(get("status.json"))["rows"])==RETAIN
        with sync_playwright() as p:
            b=p.chromium.launch(channel="chrome")
            page=b.new_page();page.goto(url)
            expect(page.locator("#play")).to_be_enabled(timeout=10000)
            page.click("#play")
            expect(page.locator("#audio-mode")).to_have_attribute("data-mode",re.compile("^(original|dub)$"),timeout=20000)
            assert page.locator("#v").evaluate("(v) => !v.paused && v.readyState>=2")
            page.click("#stop");b.close()
        print("PASS 21 real WebM uploads, rolling HLS sequence, 16 retained media, held AI private input, recovered dub, expired segment denial, Chrome playback after rollover",flush=True)
        print("TOTALS",json.dumps(s.totals),flush=True)
    finally:w.release.set();s.stop.set();t.join();server.shutdown();server.server_close()
