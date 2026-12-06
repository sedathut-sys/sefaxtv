"""Integrate bounded PCM dubbing into the existing explicit tab-capture backend.
No automatic capture, no network sources, no new model downloads.
"""
from pathlib import Path
import os,queue,shutil,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1]
for folder in ("pilot034","pilot033","pilot044"):
    sys.path.insert(0,str(ROOT/folder))
from local import Session as CaptureSession,serve
# Import by distinct name: this file is capture_session.py, not session.py.
from session import atomic,playlist,probe,verify
from deadline_guard import DeadlineGuard

def convert(webm,src):
    subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-protocol_whitelist","file,pipe","-f","matroska","-i",str(webm),"-map","0:v:0","-map","0:a:0","-vf","scale=640:360:force_original_aspect_ratio=decrease,pad=640:360:(ow-iw)/2:(oh-ih)/2,fps=25","-c:v","libx264","-preset","ultrafast","-pix_fmt","yuv420p","-g","125","-bf","0","-c:a","aac","-ar","48000","-ac","1","-b:a","96k","-t","6.4","-muxdelay","0","-muxpreload","0","-f","mpegts",str(src)],check=True,timeout=12)
    v,a=probe(src);slot=float(v["duration"])
    if not 3.8<=slot<=6.4 or abs(float(a["duration"])-slot)>.25:raise ValueError("capture-duration")
    return slot

def load_worker():
    for folder in ("pilot032","pilot047"):
        sys.path.insert(0,str(ROOT/folder))
    from live_worker import Worker
    from pcm_worker import PcmWorker
    original=Worker()
    return PcmWorker(original.asr,original.mt,original.voice)

class GuardedCapture(CaptureSession):
    def __init__(self,root,domain,worker_factory=load_worker,budget=7.0):
        if not 0<budget<=7:raise ValueError("deadline budget")
        super().__init__(root,domain);self.worker_factory=worker_factory;self.budget=budget

    def run(self):
        guard=DeadlineGuard()
        try:
            worker=self.worker_factory()
            if self.stop.is_set():return
            self.ready=True;self.status="ready";self.save()
            idle=time.monotonic()+180
            while not self.stop.is_set():
                try:i,data,arrival=self.q.get(timeout=.2)
                except queue.Empty:
                    if self.finished or time.monotonic()>idle:break
                    continue
                idle=time.monotonic()+60
                webm=self.private/f"in-{i}.webm";src=self.private/f"src-{i}.ts";dst=self.private/f"dub-{i}.ts"
                webm.write_bytes(data)
                slot=convert(webm,src)
                if self.stop.is_set():break
                decision=guard.choose(src,dst,arrival+self.budget,lambda src=src,dst=dst,slot=slot:worker.run(src,dst,slot,self.domain),lambda src=src,dst=dst,slot=slot:verify(src,dst,slot))
                if self.stop.is_set():break
                target=self.public/f"seg-{i}.ts";tmp=target.with_suffix(".tmp")
                shutil.copyfile(decision.path,tmp);os.replace(tmp,target)
                row={"index":i,"duration":slot,"mode":decision.mode,"reason":decision.reason,"receive_to_publish_s":time.monotonic()-arrival}
                if decision.details:
                    row["compute_seconds"]=decision.details.get("compute_seconds")
                    row["stages"]=decision.details.get("stages",{})
                self.rows.append(row);self.status="playing"
                atomic(self.public/"live.m3u8",playlist(self.rows));self.save()
            self.status="stopped" if self.stop.is_set() else "finished"
            self.ready=False
            if self.rows:atomic(self.public/"live.m3u8",playlist(self.rows,True))
            self.save()
        except Exception as exc:
            self.status="failed";self.ready=False
            if self.rows:atomic(self.public/"live.m3u8",playlist(self.rows,True))
            self.save(type(exc).__name__)
        finally:
            self.ready=False
            # A running model may finish privately; never delete its inputs early.
            try:guard.close()
            finally:self.done.set()

def assets(s,hls_module):
    for name in ("index.html","app.mjs","capture.mjs"):
        shutil.copyfile(ROOT/"pilot034"/name,s.public/name)
    shutil.copyfile(hls_module,s.public/"hls.mjs")
