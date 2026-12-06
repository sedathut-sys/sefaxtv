"""Real HLS playback of controlled uploaded WebM; simulated AI. No external media."""
import pathlib,tempfile,subprocess,threading,time,urllib.request
from playwright.sync_api import sync_playwright
from start import GuardedCapture,assets,serve
ROOT=pathlib.Path(__file__).resolve().parents[1]
def ff(*args):subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*map(str,args)],check=True,timeout=20)
class Worker:
    def __init__(self):self.calls=0;self.release=threading.Event()
    def run(self,src,dst,slot,domain):
        self.calls+=1
        if self.calls==2:self.release.wait(20)
        ff("-i",src,"-f","lavfi","-i","sine=frequency=880:sample_rate=48000","-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-t",slot,"-muxdelay","0","-muxpreload","0","-f","mpegts",dst)
        return {"compute_seconds":.1,"stages":{}}
def wait(f):
    end=time.monotonic()+15
    while time.monotonic()<end:
        if f():return
        time.sleep(.03)
    raise AssertionError("timeout")
with tempfile.TemporaryDirectory() as td:
    root=pathlib.Path(td);clip=root/"owned.webm";local=root/"session";local.mkdir()
    ff("-f","lavfi","-i","testsrc2=size=320x180:rate=25","-f","lavfi","-i","sine=frequency=440:sample_rate=48000","-t","4.2","-c:v","libvpx","-deadline","realtime","-c:a","libopus",clip)
    w=Worker();s=GuardedCapture(local,"general",lambda:w,budget=3)
    assets(s,ROOT/"pilot051"/"hls.mjs")
    server,url=serve(s);threading.Thread(target=server.serve_forever,daemon=True).start();t=threading.Thread(target=s.run);t.start()
    origin="http://127.0.0.1:"+str(server.server_port)
    def post(name,data=b""):
        req=urllib.request.Request(url+name,data=data,headers={"Origin":origin,"Content-Type":"video/webm"},method="POST")
        with urllib.request.urlopen(req,timeout=5) as res:assert res.status==204
    try:
        wait(lambda:s.ready);post("clip/0",clip.read_bytes());wait(lambda:len(s.rows)==1)
        post("clip/1",clip.read_bytes());wait(lambda:len(s.rows)==2)
        assert [x["mode"] for x in s.rows]==["dub","original"],s.rows
        w.release.set();post("finish");assert s.done.wait(10)
        with sync_playwright() as p:
            b=p.chromium.launch(channel="chrome")
            page=b.new_page();page.goto(url)
            page.wait_for_function("!document.querySelector('#play').disabled")
            page.click("#play")
            page.wait_for_function("document.querySelector('#audio-mode').dataset.mode==='dub' && document.querySelector('#v').currentTime>0.4",timeout=20000)
            page.evaluate("document.querySelector('#v').muted=true")
            page.wait_for_function("document.querySelector('#audio-mode').dataset.mode==='muted'")
            page.evaluate("document.querySelector('#v').muted=false")
            page.wait_for_function("document.querySelector('#audio-mode').dataset.mode==='original' && document.querySelector('#v').currentTime>4.4",timeout=15000)
            page.evaluate("document.querySelector('#v').pause()")
            page.wait_for_function("document.querySelector('#audio-mode').dataset.mode==='unknown'")
            page.click("#stop");assert s.stop.wait(3)
            b.close()
        print("PASS actual HLS playback label dub -> muted -> original -> paused; stop",flush=True)
    finally:w.release.set();s.stop.set();t.join();server.shutdown();server.server_close()
