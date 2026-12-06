"""Real media/mux and publication, mocked AI stages. No models or external streams."""
import array,hashlib,json,math,pathlib,subprocess,sys,tempfile,threading,time,types
from pipeline import Pipeline,probe
from pcm_worker import PcmWorker,extract_pcm,RATE
import numpy as np
def ff(*args):
    return subprocess.check_output(["ffmpeg","-nostdin","-v","error","-y",*map(str,args)],timeout=20)
def digest(path,kind):
    if kind=="video":data=ff("-i",path,"-map","0:v:0","-f","rawvideo","-pix_fmt","yuv420p","pipe:1")
    else:data=ff("-i",path,"-map","0:a:0","-ac","1","-ar","16000","-f","s16le","pipe:1")
    return hashlib.sha256(data).hexdigest()
class ASR:
    def transcribe(self,audio,**kwargs):
        assert isinstance(audio,np.ndarray) and audio.dtype==np.float32 and audio.ndim==1
        assert 4.7<=len(audio)/16000<=5.0 and np.max(np.abs(audio))<=1
        assert kwargs["beam_size"]==5 and kwargs["vad_filter"] is True
        return iter([types.SimpleNamespace(text="The government announced a new plan.",avg_logprob=-.2,no_speech_prob=.01)]),None
class MT:
    def translate(self,text):
        assert text=="The government announced a new plan."
        return "Hükümet yeni bir plan açıkladı."
class Voice:
    def synthesize_wav(self,text,w):
        assert text=="Hükümet yeni bir plan açıkladı."
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(RATE)
        samples=array.array("h",(int(3500*math.sin(2*math.pi*660*i/RATE)) for i in range(RATE*2)))
        if sys.byteorder!="little":samples.byteswap()
        w.writeframes(samples.tobytes())
class Controlled:
    def __init__(self):
        self.worker=PcmWorker(ASR(),MT(),Voice());self.entered=threading.Event();self.release=threading.Event();self.completed=threading.Event();self.calls=0
    def run(self,source,out,slot,domain):
        self.calls+=1
        slow=self.calls==2
        if slow:self.entered.set();self.release.wait(10)
        try:return self.worker.run(source,out,slot,domain)
        finally:
            if slow:self.completed.set()
out=pathlib.Path("pilot047-results");out.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as td:
    root=pathlib.Path(td);mp4=root/"input.mp4";ts=root/"input.ts";pcm=root/"input.pcm"
    ff("-f","lavfi","-i","testsrc2=size=320x180:rate=25","-f","lavfi","-i","sine=frequency=440:sample_rate=48000","-t","4.8","-c:v","libx264","-preset","ultrafast","-c:a","aac",mp4)
    ff("-i",mp4,"-c","copy","-f","mpegts",ts)
    pcm.write_bytes(extract_pcm(ts))
    diag=json.loads(subprocess.check_output(["node",str(pathlib.Path(__file__).with_name("check_pcm.mjs")),str(pcm)],text=True,timeout=10))
    assert diag["sampleMapping"] and len(diag["segments"])==1
    worker=Controlled();p=Pipeline(root/"public",worker)
    try:
        r0=p.process(ts);assert r0["mode"]=="dub",r0
        r1=p.process(ts,budget=.7);assert r1["mode"]=="original" and r1["reason"]=="deadline",r1
        assert worker.entered.is_set() and not worker.completed.is_set()
        r2=p.process(ts,budget=2);assert r2["mode"]=="original" and r2["reason"]=="worker-busy",r2
        assert not worker.completed.is_set() and worker.calls==2
        worker.release.set();assert worker.completed.wait(8)
        deadline=time.monotonic()+3
        while not p.guard._job.done() and time.monotonic()<deadline:time.sleep(.01)
        assert p.guard._job.done()
        r3=p.process(ts);assert r3["mode"]=="dub",r3
        assert worker.calls==3
        source_bytes=ts.read_bytes()
        for i in (1,2):assert (p.public/f"seg-{i}.ts").read_bytes()==source_bytes
        vh=digest(ts,"video");ah=digest(ts,"audio")
        for i in (0,3):
            file=p.public/f"seg-{i}.ts";assert digest(file,"video")==vh and digest(file,"audio")!=ah
        assert not list(p.private.glob("*.en.wav"))
        assert not list(p.private.glob("*.fit.wav")) # short speech never needs atempo
        result={"outcome":"PASS","ai_mocked":True,"rows":[{k:v for k,v in r.items() if k!="translation"} for r in p.rows],"original_video_decoded_hash_equal":True,"fallback_byte_equal":True,"dub_audio_changed":True,"late_job_ignored":True,"pcm_diagnostics":diag}
    finally:worker.release.set();p.close()
    assert not p.private.exists()
    assert (p.public/"live.m3u8").read_text().count("#EXTINF:")==4
    assert (p.public/"live.m3u8").read_text().endswith("#EXT-X-ENDLIST\n")
    (out/"summary.json").write_text(json.dumps(result,indent=2))
    print("PIPELINE_RESULT",json.dumps(result),flush=True)
