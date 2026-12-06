"""Pilot: reuse initialized 0.32 models, replace only ASR input with 0.45 PCM.
Keep the existing model confidence, context, tempo and media verification policy.
"""
from pathlib import Path
import sys,subprocess,time,wave,array
ROOT=Path(__file__).resolve().parents[1]
for p in ("pilot045","pilot030"):
    sys.path.insert(0,str(ROOT/p))
from pcm_input import extract_pcm,asr_array
from context import normalize
RATE=22050

class PcmWorker:
    def __init__(self,asr,mt,voice):
        self.asr,self.mt,self.voice=asr,mt,voice
    def run(self,source,out,slot,domain):
        started=time.monotonic();mark=started;metrics={}
        def stage(name):
            nonlocal mark
            now=time.monotonic();metrics[name]=now-mark;mark=now
        source=Path(source);out=Path(out)
        pcm=extract_pcm(source);audio=asr_array(pcm);stage("pcm_s")
        segments,_=self.asr.transcribe(audio,language="en",beam_size=5,condition_on_previous_text=False,vad_filter=True)
        segments=list(segments);stage("asr_s")
        if not segments or any(s.avg_logprob<-.9 or s.no_speech_prob>.6 for s in segments):raise ValueError("speech-confidence")
        text=" ".join(s.text.strip() for s in segments).strip()
        if not text:raise ValueError("no speech")
        tr=self.mt.translate(normalize(text,domain));stage("mt_s")
        if not tr.strip():raise ValueError("no translation")
        dub=out.with_suffix(".tr.wav")
        with wave.open(str(dub),"wb") as w:self.voice.synthesize_wav(tr,w)
        with wave.open(str(dub),"rb") as w:
            if (w.getframerate(),w.getsampwidth(),w.getnchannels())!=(RATE,2,1):raise ValueError("bad wave format")
            data=w.readframes(w.getnframes())
        samples=array.array("h");samples.frombytes(data)
        if sys.byteorder!="little":samples.byteswap()
        if not samples or max(map(abs,samples))<=100:raise ValueError("silent dub")
        duration=len(samples)/RATE;speed=max(1,duration/(slot-.10));stage("tts_s")
        if speed>1.25:raise ValueError("dub too long")
        fitted=out.with_suffix(".fit.wav")
        if speed>1:
            subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-protocol_whitelist","file,pipe","-i",str(dub),"-af",f"atempo={speed:.8f}","-ar",str(RATE),"-ac","1",str(fitted)],check=True,timeout=10)
            with wave.open(str(fitted),"rb") as w:
                if w.getnframes()/w.getframerate()>slot:raise ValueError("fit too long")
        else:fitted=dub
        stage("fit_s")
        subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-protocol_whitelist","file,pipe","-f","mpegts","-i",str(source),"-protocol_whitelist","file,pipe","-i",str(fitted),"-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-ar","48000","-ac","1","-b:a","96k","-af","apad","-t",str(slot),"-muxdelay","0","-muxpreload","0","-f","mpegts",str(out)],check=True,timeout=10)
        stage("mux_s")
        return {"transcript":text,"translation":tr,"dub_seconds":duration,"speed":speed,"compute_seconds":time.monotonic()-started,"stages":metrics}
