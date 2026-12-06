"""Opt-in local session using already installed dependencies and HLS module."""
import argparse,os,pathlib,shutil,tempfile,threading,webbrowser,sys
os.environ["HF_HUB_OFFLINE"]="1"
os.environ["TRANSFORMERS_OFFLINE"]="1"
from live_assets import RollingCapture as GuardedCapture,assets,serve
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--workdir",type=pathlib.Path,required=True)
    p.add_argument("--hls-module",type=pathlib.Path,required=True)
    p.add_argument("--domain",choices=["general","football"],default="general")
    a=p.parse_args()
    if not a.workdir.is_dir() or not a.hls_module.is_file():p.error("existing local workdir and HLS module required")
    if not all(shutil.which(x) for x in ("ffmpeg","ffprobe")):p.error("existing FFmpeg required")
    with tempfile.TemporaryDirectory(prefix="sefa054-",dir=a.workdir) as td:
        s=GuardedCapture(td,a.domain);assets(s,a.hls_module)
        server,url=serve(s);threading.Thread(target=server.serve_forever,daemon=True).start()
        worker=threading.Thread(target=s.run);worker.start()
        print("Yerel dublaj:",url,flush=True);webbrowser.open(url)
        try:
            while not s.done.wait(.3):pass
            s.stop.wait(75)
        except KeyboardInterrupt:s.stop.set()
        finally:s.stop.set();worker.join();server.shutdown();server.server_close()
if __name__=="__main__":main()
