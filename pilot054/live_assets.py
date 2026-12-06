from pathlib import Path
import sys,shutil
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"pilot053"))
from rolling import RollingCapture,serve,assets as base_assets
def assets(s,hls):
    base_assets(s,hls)
    for name in ("app.mjs","index.html"):
        shutil.copyfile(ROOT/"pilot054"/name,s.public/name)
