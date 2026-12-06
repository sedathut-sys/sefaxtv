"""Opt-in offline comparison, same already installed models, 3 owned TS samples.
No model changes, no live publication, no automatic acceptance.
"""
import argparse,hashlib,json,math,os,pathlib,platform,statistics,sys,tempfile,time
os.environ["HF_HUB_OFFLINE"]="1"
os.environ["TRANSFORMERS_OFFLINE"]="1"
ROOT=pathlib.Path(__file__).resolve().parents[1]
def memory():
    # Current and peak process working set on Windows. Linux peak RSS via resource.
    try:
        if os.name=="nt":
            import ctypes
            from ctypes import wintypes
            class Counters(ctypes.Structure):
                _fields_=[("cb",wintypes.DWORD),("PageFaultCount",wintypes.DWORD)]+[(name,ctypes.c_size_t) for name in ("PeakWorkingSetSize","WorkingSetSize","QuotaPeakPagedPoolUsage","QuotaPagedPoolUsage","QuotaPeakNonPagedPoolUsage","QuotaNonPagedPoolUsage","PagefileUsage","PeakPagefileUsage")]
            k=ctypes.WinDLL("kernel32",use_last_error=True)
            k.GetCurrentProcess.restype=wintypes.HANDLE
            ps=ctypes.WinDLL("psapi",use_last_error=True)
            ps.GetProcessMemoryInfo.argtypes=[wintypes.HANDLE,ctypes.POINTER(Counters),wintypes.DWORD]
            ps.GetProcessMemoryInfo.restype=wintypes.BOOL
            c=Counters();c.cb=ctypes.sizeof(c)
            if ps.GetProcessMemoryInfo(k.GetCurrentProcess(),ctypes.byref(c),c.cb):
                return {"rss_mib":c.WorkingSetSize/1048576,"process_peak_rss_mib":c.PeakWorkingSetSize/1048576}
        else:
            import resource
            peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
            return {"process_peak_rss_mib":peak/(1048576 if sys.platform=="darwin" else 1024)}
    except Exception:pass
    return {}
class TimedASR:
    def __init__(self,engine,metrics):self.engine=engine;self.metrics=metrics
    def transcribe(self,*args,**kwargs):
        t=time.perf_counter()
        try:segments,info=self.engine.transcribe(*args,**kwargs)
        except Exception:
            self.metrics["asr_s"]=time.perf_counter()-t;raise
        def consume():
            try:yield from segments
            finally:self.metrics["asr_s"]=time.perf_counter()-t
        return consume(),info
class TimedMT:
    def __init__(self,engine,metrics):self.engine=engine;self.metrics=metrics
    def translate(self,*args,**kwargs):
        t=time.perf_counter()
        try:return self.engine.translate(*args,**kwargs)
        finally:self.metrics["mt_s"]=time.perf_counter()-t
class TimedVoice:
    def __init__(self,engine,metrics):self.engine=engine;self.metrics=metrics
    def synthesize_wav(self,*args,**kwargs):
        t=time.perf_counter()
        try:return self.engine.synthesize_wav(*args,**kwargs)
        finally:self.metrics["tts_s"]=time.perf_counter()-t
def measure(worker,source,out,slot,domain,verify,metrics):
    metrics.clear()
    wall=time.perf_counter();cpu=time.process_time()
    row={"duration_s":slot,"ok":False}
    try:
        detail=worker.run(source,out,slot,domain)
        row["work_wall_s"]=time.perf_counter()-wall
        row["work_process_cpu_s"]=time.process_time()-cpu
        row.update(transcript=detail["transcript"],translation=detail["translation"],dub_seconds=detail["dub_seconds"],speed=detail["speed"])
        check=time.perf_counter()
        row["ok"]=bool(verify(source,out,slot))
        row["verify_s"]=time.perf_counter()-check
        row["verified_wall_s"]=row["work_wall_s"]+row["verify_s"]
        row["rtf"]=row["verified_wall_s"]/slot
        if not row["ok"]:row["error"]="mux-check"
        row["worker_stages"]=detail.get("stages",{})
    except Exception as exc:
        row["error"]=type(exc).__name__
        row["work_wall_s"]=time.perf_counter()-wall
        row["work_process_cpu_s"]=time.process_time()-cpu
    row["model_stages"]=dict(metrics)
    row["memory"]=memory()
    return row
def summarize(pairs):
    all_valid=bool(pairs) and all(x["baseline"]["ok"] and x["pcm"]["ok"] for x in pairs)
    texts_equal=all_valid and all(x["baseline"]["transcript"]==x["pcm"]["transcript"] and x["baseline"]["translation"]==x["pcm"]["translation"] for x in pairs)
    out={"all_media_checks_pass":all_valid,"exact_text_match":texts_equal,"quality_review_required":True,"automatic_promotion":False}
    if all_valid:
        for mode in ("baseline","pcm"):
            rtfs=[x[mode]["rtf"] for x in pairs]
            out[mode]={"median_rtf":statistics.median(rtfs),"max_rtf":max(rtfs),"under_realtime":sum(x<1 for x in rtfs),"under_target_0_7":sum(x<=.7 for x in rtfs)}
        out["median_rtf_reduction_pct"]=100*(1-out["pcm"]["median_rtf"]/out["baseline"]["median_rtf"])
    return out
def compare(baseline,pcm,inputs,slots,domain,verify,metrics,workdir):
    # Same loaded engines, one warmup each, alternate order to limit warm-cache bias.
    warm={}
    for name,worker in (("baseline",baseline),("pcm",pcm)):
        warm[name]=measure(worker,inputs[0],workdir/(name+"-warm.ts"),slots[0],domain,verify,metrics)
    pairs=[]
    for i,(source,slot) in enumerate(zip(inputs,slots)):
        order=("baseline","pcm") if i%2==0 else ("pcm","baseline")
        pair={"sample":i,"order":list(order)}
        for name in order:
            pair[name]=measure(baseline if name=="baseline" else pcm,source,workdir/(name+"-"+str(i)+".ts"),slot,domain,verify,metrics)
        pairs.append(pair)
    return {"warmup":warm,"pairs":pairs,"summary":summarize(pairs)}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--owned-input",action="store_true")
    p.add_argument("--report",type=pathlib.Path,required=True)
    p.add_argument("--domain",choices=["general","football"],default="general")
    p.add_argument("sources",type=pathlib.Path,nargs=3)
    a=p.parse_args()
    if not a.owned_input or a.report.exists():p.error("explicit permission and new report path required")
    inputs=[s.resolve(strict=True) for s in a.sources]
    if len(set(inputs))!=3 or any(not s.is_file() or not 0<s.stat().st_size<=12_000_000 for s in inputs):p.error("three distinct local TS files, max 12 MB each")
    if not a.report.parent.is_dir():p.error("report parent must exist")
    for folder in ("pilot032","pilot033","pilot047"):
        sys.path.insert(0,str(ROOT/folder))
    from session import probe,verify
    slots=[]
    for source in inputs:
        v,audio=probe(source);slot=float(v["duration"])
        if not math.isfinite(slot) or not 3.8<=slot<=6.4 or abs(float(audio["duration"])-slot)>.25:raise ValueError("invalid source duration")
        slots.append(slot)
    hashes=[hashlib.sha256(s.read_bytes()).hexdigest() for s in inputs]
    if len(set(hashes))!=3:raise ValueError("samples must differ")
    from live_worker import Worker
    from pcm_worker import PcmWorker
    start=time.perf_counter();baseline=Worker();load=time.perf_counter()-start
    metrics={}
    baseline.asr=TimedASR(baseline.asr,metrics);baseline.mt=TimedMT(baseline.mt,metrics);baseline.voice=TimedVoice(baseline.voice,metrics)
    pcm=PcmWorker(baseline.asr,baseline.mt,baseline.voice)
    with tempfile.TemporaryDirectory(prefix="sefa048-",dir=a.report.parent) as td:
        result=compare(baseline,pcm,inputs,slots,a.domain,verify,metrics,pathlib.Path(td))
    result.update(model_load_s=load,source_sha256=hashes,platform=platform.platform(),logical_cpu=os.cpu_count(),memory_scope="process RSS; CPU seconds exclude FFmpeg subprocesses",scope="offline paired media processing; excludes capture, publication and playback")
    with a.report.open("x",encoding="utf-8") as f:json.dump(result,f,ensure_ascii=False,indent=2,allow_nan=False)
    print(json.dumps(result["summary"],ensure_ascii=True),flush=True)
    if not result["summary"]["all_media_checks_pass"]:raise SystemExit(2)
if __name__=="__main__":main()
