"""Bounded finite, local, authorized MPEG-TS pipeline. No network or tab capture.
Only the caller publishes a verified timely result. Late jobs stay private.
"""
from pathlib import Path
import json,os,shutil,sys,tempfile,time
ROOT=Path(__file__).resolve().parents[1]
for p in ("pilot044","pilot033"):
    sys.path.insert(0,str(ROOT/p))
from deadline_guard import DeadlineGuard
from session import atomic,playlist,probe,verify
class Pipeline:
    def __init__(self,public,worker,domain="general"):
        self.public=Path(public);self.public.mkdir(exist_ok=False,parents=False)
        self.temp=tempfile.TemporaryDirectory(prefix="sefa047-private-")
        self.private=Path(self.temp.name);self.worker=worker;self.domain=domain
        self.guard=DeadlineGuard();self.rows=[];self.closed=False
    def process(self,source,budget=7.0):
        if self.closed or len(self.rows)>=6:raise RuntimeError("session limit")
        if not 0<budget<=7:raise ValueError("deadline budget")
        arrival=time.monotonic();source=Path(source).resolve(strict=True)
        if not source.is_file() or not 0<source.stat().st_size<=12_000_000:raise ValueError("input size")
        i=len(self.rows);src=self.private/f"source-{i}.ts";dst=self.private/f"dub-{i}.ts"
        shutil.copyfile(source,src)
        v,a=probe(src);slot=float(v["duration"])
        if not 3.8<=slot<=6.4 or abs(float(a["duration"])-slot)>.25:raise ValueError("source duration")
        decision=self.guard.choose(src,dst,arrival+budget,lambda:self.worker.run(src,dst,slot,self.domain),lambda:verify(src,dst,slot))
        target=self.public/f"seg-{i}.ts";tmp=target.with_suffix(".tmp")
        shutil.copyfile(decision.path,tmp);os.replace(tmp,target)
        row={"index":i,"duration":slot,"mode":decision.mode,"reason":decision.reason,"receive_to_publish_s":time.monotonic()-arrival}
        if decision.details:
            row["compute_seconds"]=decision.details["compute_seconds"]
            row["stages"]=decision.details["stages"]
            row["translation"]=decision.details["translation"]
        self.rows.append(row)
        atomic(self.public/"live.m3u8",playlist(self.rows))
        return row
    def close(self):
        if self.closed:return
        self.closed=True
        try:
            if self.rows:atomic(self.public/"live.m3u8",playlist(self.rows,True))
        finally:
            try:self.guard.close()
            finally:self.temp.cleanup()
