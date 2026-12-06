"""Validate the actual packaged import chain and loopback assets, without loading AI."""
import pathlib,tempfile,zipfile,subprocess,sys,urllib.request,threading
from bundle import ROOT,build,archive,verify,NAMES
with tempfile.TemporaryDirectory() as td:
    root=pathlib.Path(td);out=root/"out";dest=root/"bundle.zip"
    build(out,ROOT/"pilot055"/"hls.mjs",ROOT/"pilot055"/"HLS-LICENSE")
    archive(out,dest)
    with zipfile.ZipFile(dest) as z:
        assert set(z.namelist())==set(NAMES)|{"MANIFEST.json"}
        assert z.testzip() is None
        z.extractall(root/"extracted")
    ex=root/"extracted"
    verify(ex)
    subprocess.run([sys.executable,str(ex/"pilot055"/"launch.py"),"--verify-only"],check=True)
    script="""import sys,pathlib,tempfile,threading,urllib.request
root=pathlib.Path(sys.argv[1])
sys.path.insert(0,str(root/'pilot054'))
from live_assets import RollingCapture as GuardedCapture,assets,serve
with tempfile.TemporaryDirectory() as td:
 s=GuardedCapture(td,'general',lambda:None)
 assets(s,root/'vendor'/'hls.mjs')
 server,url=serve(s)
 threading.Thread(target=server.serve_forever,daemon=True).start()
 try:
  for name in ('index.html','app.mjs','capture.mjs','audio-mode.mjs','hls.mjs','status.json'):
   with urllib.request.urlopen(url+name,timeout=5) as r:
    data=r.read();assert data
    if name=='app.mjs':assert b'import {modeAt}' in data and b'dataset.sequence' in data
    if name=='index.html':assert b'audio-mode' in data
  print('PASS packaged local imports and player assets')
 finally:server.shutdown();server.server_close()
"""
    subprocess.run([sys.executable,"-c",script,str(ex)],check=True)
    (ex/"pilot054"/"app.mjs").write_text("changed",encoding="utf-8")
    try:verify(ex);raise AssertionError("tamper accepted")
    except ValueError:pass
    print("PASS archive contents, extracted launcher, asset serving and tamper detection",flush=True)
