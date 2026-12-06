"""Actual loopback upload, real WebM conversion and TS publication; simulated AI."""
from pathlib import Path
import json,subprocess,tempfile,threading,time,urllib.request,urllib.error
from capture_session import GuardedCapture,serve
def ff(*args):
    subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*map(str,args)],check=True,timeout=20)
class Worker:
    def __init__(self):self.calls=0;self.entered=threading.Event();self.release=threading.Event();self.completed=threading.Event()
    def run(self,src,dst,slot,domain):
        self.calls+=1;slow=self.calls==2
        if slow:self.entered.set();self.release.wait(25)
        try:
            ff("-i",src,"-f","lavfi","-i","sine=frequency=880:sample_rate=48000","-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-t",slot,"-muxdelay","0","-muxpreload","0","-f","mpegts",dst)
            return {"compute_seconds":.1,"stages":{},"translation":"private text"}
        finally:
            if slow:self.completed.set()
def wait(predicate,timeout=15):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        if predicate():return
        time.sleep(.03)
    raise AssertionError("condition timeout")
with tempfile.TemporaryDirectory() as td:
    root=Path(td);clip=root/"owned.webm";session=root/"session";session.mkdir()
    ff("-f","lavfi","-i","testsrc2=size=320x180:rate=25","-f","lavfi","-i","sine=frequency=440:sample_rate=48000","-t","4.2","-c:v","libvpx","-deadline","realtime","-c:a","libopus",clip)
    data=clip.read_bytes();w=Worker();s=GuardedCapture(session,"general",lambda:w,budget=3)
    server,url=serve(s);threading.Thread(target=server.serve_forever,daemon=True).start()
    t=threading.Thread(target=s.run);t.start()
    origin="http://127.0.0.1:"+str(server.server_port)
    def post(path,data=b"",origin_header=origin):
        req=urllib.request.Request(url+path,data=data,headers={"Origin":origin_header,"Content-Type":"video/webm"},method="POST")
        with urllib.request.urlopen(req,timeout=5) as response:assert response.status==204
    def get(path):
        with urllib.request.urlopen(url+path,timeout=5) as response:return response.read()
    try:
        wait(lambda:s.ready)
        try:post("clip/0",data,"https://wrong.invalid");raise AssertionError("wrong origin")
        except urllib.error.HTTPError as e:assert e.code==403
        post("clip/0",data);wait(lambda:len(s.rows)==1)
        assert s.rows[0]["mode"]=="dub",s.rows
        post("clip/1",data);assert w.entered.wait(5)
        wait(lambda:len(s.rows)==2)
        assert s.rows[1]["reason"]=="deadline" and not w.completed.is_set(),s.rows
        post("clip/2",data);wait(lambda:len(s.rows)==3)
        assert s.rows[2]["reason"]=="worker-busy" and w.calls==2,s.rows
        for i in (1,2):assert get(f"seg-{i}.ts")== (s.private/f"src-{i}.ts").read_bytes()
        before=get("seg-1.ts");w.release.set();assert w.completed.wait(8)
        time.sleep(.15);assert get("seg-1.ts")==before
        post("clip/3",data);wait(lambda:len(s.rows)==4)
        assert s.rows[3]["mode"]=="dub",s.rows
        post("finish");assert s.done.wait(10)
        assert s.status=="finished" and not s.ready
        assert get("live.m3u8").decode().endswith("#EXT-X-ENDLIST\n")
        assert get("live.m3u8").count(b"#EXTINF:")==4
        assert b"private text" not in get("status.json")
        print("PASS actual WebM upload, timely dub, deadline fallback, busy fallback, recovery, unchanged published bytes, origin rejection",flush=True)
        print("ROWS",json.dumps(s.rows),flush=True)
    finally:
        w.release.set();s.stop.set();t.join();server.shutdown();server.server_close()
