from pathlib import Path
import shutil,importlib.util,threading,urllib.request,urllib.error,sys
sys.dont_write_bytecode=True
from http.server import ThreadingHTTPServer
root=Path(__file__).resolve().parent.parent
dst=root/'player043-package';dst.mkdir(exist_ok=True)
files=['pilot036/'+p for p in ['index.html','viewer.mjs','controller.mjs','channel-switcher.mjs','hls-driver.mjs','catalog.mjs','catalog-ui.mjs','embed-driver.mjs','vendor/hls.mjs']]+['pilot027/frame-gate.mjs']
for name in files:
    target=dst/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(root/name,target)
for name in ['START.py','BASLAT.cmd','README.md']:
    shutil.copyfile(root/'pilot043'/name,dst/name)
shutil.copyfile(root/'node_modules/hls.js/LICENSE',dst/'HLS-LICENSE')
spec=importlib.util.spec_from_file_location('launcher',dst/'START.py')
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
with mod.LocalServer(('127.0.0.1',0),mod.Handler) as server:
    threading.Thread(target=server.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{server.server_port}'
    try:
        for name in files:
            with urllib.request.urlopen(base+'/'+name,timeout=5) as r:assert r.status==200 and r.read()
        for name in ['/','/START.py','/pilot036/../START.py']:
            try:urllib.request.urlopen(base+name,timeout=5);raise AssertionError(name)
            except urllib.error.HTTPError as e:assert e.code==404
    finally:server.shutdown()
print('PASS packaged player assets and loopback allowlist; package smoke only')
