"""Build and verify a self-contained source/HLS package, not a model installer."""
import argparse,hashlib,json,pathlib,shutil,zipfile
ROOT=pathlib.Path(__file__).resolve().parents[1]
NAMES=(
 "pilot029/dub/engine.py","pilot030/context.py","pilot030/requirements.txt",
 "pilot032/live_worker.py","pilot033/session.py","pilot033/ingest.py",
 "pilot034/local.py","pilot044/deadline_guard.py","pilot045/pcm_input.py",
 "pilot047/pcm_worker.py","pilot050/capture_session.py",
 "pilot053/rolling.py","pilot053/index.html","pilot053/app.mjs","pilot053/capture.mjs","pilot053/audio-mode.mjs",
 "pilot054/live_assets.py","pilot054/index.html","pilot054/app.mjs",
 "pilot055/bundle.py","pilot055/launch.py","pilot055/run.py",
 "BASLAT.cmd","KONTROL.cmd","CODEX_KURULUM.md","OKU.md",
 "vendor/hls.mjs","vendor/HLS-LICENSE")
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def verify(root):
    root=pathlib.Path(root).resolve()
    manifest=json.loads((root/"MANIFEST.json").read_text(encoding="utf-8"))
    if manifest.get("version")!="0.55" or set(manifest.get("files",{}))!=set(NAMES):raise ValueError("invalid manifest")
    for name in NAMES:
        path=root/name
        if path.resolve()!=path or not path.is_file() or digest(path)!=manifest["files"][name]:raise ValueError("missing or changed file: "+name)
    return manifest
def build(out,hls,license_file):
    out=pathlib.Path(out)
    if out.exists():raise ValueError("new output directory required")
    out.mkdir(parents=False)
    for name in NAMES:
        source=pathlib.Path(hls) if name=="vendor/hls.mjs" else pathlib.Path(license_file) if name=="vendor/HLS-LICENSE" else ROOT/name
        target=out/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,target)
    manifest={"version":"0.55","scope":"local pilot; existing runtime and model caches required","files":{name:digest(out/name) for name in NAMES}}
    (out/"MANIFEST.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    verify(out)
    return manifest
def archive(root,dest):
    verify(root)
    with zipfile.ZipFile(dest,"x",compression=zipfile.ZIP_DEFLATED) as z:
        for name in sorted((*NAMES,"MANIFEST.json")):z.write(root/name,name)
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--output",type=pathlib.Path,required=True)
    p.add_argument("--hls",type=pathlib.Path,required=True)
    p.add_argument("--license",type=pathlib.Path,required=True)
    p.add_argument("--zip",type=pathlib.Path,required=True)
    a=p.parse_args();build(a.output,a.hls,a.license);archive(a.output,a.zip)
    print("PASS bundle manifest and archive",len(NAMES),"files",flush=True)
if __name__=="__main__":main()
