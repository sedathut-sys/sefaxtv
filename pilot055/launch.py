"""Offline launcher. Never installs packages, changes models or edits the existing application."""
import argparse,importlib.metadata,importlib.util,os,pathlib,shutil,subprocess,sys
from bundle import verify
ROOT=pathlib.Path(__file__).resolve().parents[1]
def preflight():
    errors=[]
    if sys.version_info[:2]!=(3,11) or sys.maxsize<=2**32:errors.append("Mevcut Python 3.11 ortamı gerekli")
    for command in ("ffmpeg","ffprobe"):
        if not shutil.which(command):errors.append(command+" PATH üzerinde yok")
    for name in ("torch","faster_whisper","transformers","sentencepiece","sacremoses","piper","numpy","huggingface_hub"):
        if importlib.util.find_spec(name) is None:errors.append(name+" mevcut ortamda yok")
    expected={"torch":"2.6.0","faster-whisper":"1.1.1","transformers":"4.51.3","sentencepiece":"0.2.0","sacremoses":"0.1.1","piper-tts":"1.3.0"}
    for name,version in expected.items():
        try:
            if importlib.metadata.version(name).split("+")[0]!=version:errors.append(name+" beklenen sürüm "+version)
        except importlib.metadata.PackageNotFoundError:errors.append(name+" sürüm bilgisi yok")
    return errors
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--workdir",type=pathlib.Path,default=ROOT)
    p.add_argument("--domain",choices=("general","football"),default="football")
    p.add_argument("--verify-only",action="store_true")
    p.add_argument("--check-only",action="store_true")
    a=p.parse_args()
    try:verify(ROOT)
    except (OSError,ValueError,KeyError,TypeError) as exc:p.error("Paket bütünlüğü: "+str(exc))
    if a.verify_only:print("PASS paket bütünlüğü; çalışma ortamı denenmedi");return
    if not a.workdir.is_dir():p.error("Mevcut çalışma dizini gerekli")
    errors=preflight()
    if errors:p.error("; ".join(errors)+". Otomatik kurulum yapılmadı.")
    print("PASS paket ve mevcut çalışma ortamı; model önbelleği henüz denenmedi",flush=True)
    if a.check_only:return
    env=os.environ.copy();env.update(HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1",HF_HUB_DISABLE_TELEMETRY="1",PYTHONNOUSERSITE="1")
    cmd=[sys.executable,str(ROOT/"pilot055"/"run.py"),"--workdir",str(a.workdir.resolve()),"--hls-module",str(ROOT/"vendor"/"hls.mjs"),"--domain",a.domain]
    raise SystemExit(subprocess.call(cmd,env=env,cwd=ROOT))
if __name__=="__main__":main()
