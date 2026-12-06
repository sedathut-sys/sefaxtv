"""Rolling local HLS, explicit permitted capture; no provider fetch or model downloads."""
import http.server,json,math,os,queue,re,secrets,shutil,sys,threading,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"pilot050"))
from capture_session import convert,load_worker,DeadlineGuard,atomic,verify
WINDOW=8
RETAIN=16
MAX_BYTES=8_000_000
MAX_TS=12_000_000
MAX_CLIPS=1_000_000
def playlist(rows,ended=False):
    rows=rows[-WINDOW:]
    first=rows[0]["index"] if rows else 0
    lines=["#EXTM3U","#EXT-X-VERSION:3","#EXT-X-TARGETDURATION:7",f"#EXT-X-MEDIA-SEQUENCE:{first}",f"#EXT-X-DISCONTINUITY-SEQUENCE:{first}"]
    for j,row in enumerate(rows):
        if j:lines.append("#EXT-X-DISCONTINUITY")
        lines.extend([f'#EXTINF:{row["duration"]:.6f},',f'seg-{row["index"]}.ts'])
    if ended:lines.append("#EXT-X-ENDLIST")
    return "\n".join(lines)+"\n"
class RollingCapture:
    def __init__(self,root,domain,worker_factory=load_worker,budget=7.0):
        if not 0<budget<=7:raise ValueError("deadline budget")
        self.root=Path(root);self.public=self.root/"public";self.private=self.root/"private"
        self.public.mkdir();self.private.mkdir()
        self.domain=domain;self.worker_factory=worker_factory;self.budget=budget
        self.q=queue.Queue(maxsize=2);self.lock=threading.Lock()
        self.stop=threading.Event();self.done=threading.Event();self.finished=False
        self.next=0;self.rows=[];self.ready=False;self.status="loading"
        self.totals={"published":0,"dub":0,"original":0}
        self.save()
    def save(self,error=None):
        with self.lock:
            atomic(self.public/"status.json",json.dumps({"state":self.status,"ready":self.ready,"received":self.next,"rows":self.rows,"totals":self.totals,"error":error},ensure_ascii=False))
    def submit(self,i,data):
        with self.lock:
            if not self.ready or self.stop.is_set() or self.finished or i!=self.next or i>=MAX_CLIPS:return False
            if not 0<len(data)<=MAX_BYTES or data[:4]!=b"\x1a\x45\xdf\xa3":return False
            try:self.q.put_nowait((i,data,time.monotonic()))
            except queue.Full:return False
            self.next+=1
            return True
    def finish(self):
        with self.lock:self.finished=True
    def publish(self,i,slot,decision,arrival):
        if not 0<decision.path.stat().st_size<=MAX_TS:raise ValueError("TS size")
        target=self.public/f"seg-{i}.ts";tmp=target.with_suffix(".tmp")
        shutil.copyfile(decision.path,tmp);os.replace(tmp,target)
        row={"index":i,"duration":slot,"mode":decision.mode,"reason":decision.reason,"receive_to_publish_s":time.monotonic()-arrival}
        self.rows.append(row);expired=self.rows[:-RETAIN];self.rows=self.rows[-RETAIN:]
        self.totals["published"]+=1;self.totals[decision.mode]+=1
        self.status="playing"
        # Publish the new manifest before deleting media outside its grace window.
        atomic(self.public/"live.m3u8",playlist(self.rows));self.save()
        for old in expired:(self.public/f'seg-{old["index"]}.ts').unlink(missing_ok=True)
    def run(self):
        guard=DeadlineGuard();pinned={}
        def reap():
            for folder,future in list(pinned.items()):
                if future.done():shutil.rmtree(folder);del pinned[folder]
        try:
            worker=self.worker_factory()
            if self.stop.is_set():return
            with self.lock:self.ready=True;self.status="ready"
            self.save();idle=time.monotonic()+180
            while not self.stop.is_set():
                reap()
                try:i,data,arrival=self.q.get(timeout=.2)
                except queue.Empty:
                    with self.lock:
                        if self.finished or time.monotonic()>idle:break
                    continue
                idle=time.monotonic()+60
                folder=self.private/f"part-{i}";folder.mkdir()
                webm=folder/"input.webm";src=folder/"source.ts";dst=folder/"dub.ts"
                webm.write_bytes(data);slot=convert(webm,src);webm.unlink()
                if not 0<src.stat().st_size<=MAX_TS:raise ValueError("original TS size")
                if self.stop.is_set():break
                previous=guard._job
                decision=guard.choose(src,dst,arrival+self.budget,lambda src=src,dst=dst,slot=slot:worker.run(src,dst,slot,self.domain),lambda src=src,dst=dst,slot=slot:0<dst.stat().st_size<=MAX_TS and verify(src,dst,slot))
                job=guard._job
                if job is not previous and job is not None:pinned[folder]=job
                if self.stop.is_set():break
                self.publish(i,slot,decision,arrival)
                if folder not in pinned:shutil.rmtree(folder)
                reap()
            with self.lock:self.ready=False;self.status="stopped" if self.stop.is_set() else "finished"
            if self.rows:atomic(self.public/"live.m3u8",playlist(self.rows,True))
            self.save()
        except Exception as exc:
            with self.lock:self.ready=False;self.status="failed"
            if self.rows:atomic(self.public/"live.m3u8",playlist(self.rows,True))
            self.save(type(exc).__name__)
        finally:
            # No queued AI; an in-flight job must end before its private inputs are removed.
            with self.lock:self.ready=False
            try:guard.close()
            finally:
                for child in self.private.iterdir():shutil.rmtree(child)
                while True:
                    try:self.q.get_nowait()
                    except queue.Empty:break
                self.done.set()

def serve(s,fixture=False):
    token=secrets.token_urlsafe(24)
    class Handler(http.server.BaseHTTPRequestHandler):
        def setup(self):super().setup();self.connection.settimeout(10)
        def log_message(self,*args):pass
        def valid(self,post=False):
            host=f"127.0.0.1:{self.server.server_port}"
            return self.headers.get("Host")==host and (not post or self.headers.get("Origin")=="http://"+host)
        def path_name(self):
            prefix="/"+token+"/"
            if not self.path.startswith(prefix) or "?" in self.path or "#" in self.path:return None
            return self.path[len(prefix):] or "index.html"
        def do_GET(self):
            if not self.valid():self.send_error(403);return
            name=self.path_name()
            types={"index.html":"text/html; charset=utf-8","app.mjs":"text/javascript","capture.mjs":"text/javascript","audio-mode.mjs":"text/javascript","hls.mjs":"text/javascript","status.json":"application/json","live.m3u8":"application/vnd.apple.mpegurl"}
            if fixture:types["fixture.wav"]="audio/wav"
            mime=types.get(name)
            if name and re.fullmatch(r"seg-(?:0|[1-9][0-9]{0,6})\.ts",name):mime="video/mp2t"
            if not mime:self.send_error(404);return
            try:data=(s.public/name).read_bytes()
            except OSError:self.send_error(404);return
            self.send_response(200);self.send_header("Content-Type",mime);self.send_header("Content-Length",str(len(data)))
            self.send_header("Cache-Control","no-store");self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Referrer-Policy","no-referrer")
            self.send_header("Content-Security-Policy","default-src 'none'; script-src 'self'; style-src 'unsafe-inline'; connect-src 'self'; media-src 'self' blob:; worker-src 'self' blob:; frame-ancestors 'none'; base-uri 'none'")
            self.end_headers();self.wfile.write(data)
        def do_POST(self):
            if not self.valid(True):self.send_error(403);return
            name=self.path_name()
            if name=="stop":s.stop.set();s.finish()
            elif name=="finish":s.finish()
            elif name and re.fullmatch(r"clip/(?:0|[1-9][0-9]{0,6})",name):
                if self.headers.get("Content-Type")!="video/webm" or self.headers.get("Transfer-Encoding"):self.send_error(415);return
                try:n=int(self.headers.get("Content-Length","0"))
                except ValueError:self.send_error(400);return
                if not 0<n<=MAX_BYTES:self.send_error(413);return
                try:data=self.rfile.read(n)
                except OSError:self.send_error(408);return
                if len(data)!=n or not s.submit(int(name.split('/')[1]),data):self.send_error(409);return
            else:self.send_error(404);return
            self.send_response(204);self.end_headers()
    server=http.server.ThreadingHTTPServer(("127.0.0.1",0),Handler)
    return server,f"http://127.0.0.1:{server.server_port}/{token}/"

def assets(s,hls):
    for name in ("index.html","app.mjs","capture.mjs","audio-mode.mjs"):
        shutil.copyfile(ROOT/"pilot053"/name,s.public/name)
    shutil.copyfile(hls,s.public/"hls.mjs")
