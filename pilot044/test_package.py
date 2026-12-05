"""Test the actual packaged launcher, persistent browser origin, and safe provider routing."""
import json,pathlib,subprocess,sys,time,urllib.request,urllib.error
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parent.parent
pkg=root/'player044-package'
out=root/'pilot044-results';out.mkdir(exist_ok=True)
base='http://127.0.0.1:18742';url=base+'/pilot036/index.html'
def start():
    process=subprocess.Popen([sys.executable,str(pkg/'START.py'),'--no-browser'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    line=process.stdout.readline()
    if line.strip()!='SefaXTV: '+url:
        process.terminate();process.wait(timeout=10);raise AssertionError(line)
    return process
def stop(process):
    if process.poll() is None:
        process.terminate();process.wait(timeout=10)
proc=start()
try:
    with sync_playwright() as p:
        browser=p.chromium.launch(channel='chrome')
        context=browser.new_context(viewport={'width':1100,'height':800})
        requests=[]
        france='https://www.youtube.com/@France24_en/live'
        nasa='https://www.nasa.gov/live/'
        def guard(route):
            u=route.request.url
            if u.startswith(base+'/'):route.continue_();return
            requests.append(u)
            if u in (france,nasa):route.fulfill(status=200,content_type='text/html',body='<p>LOCAL FIXTURE — no playback</p>')
            else:route.abort()
        context.route('**/*',guard)
        page=context.new_page();page.goto(url)
        page.locator('[data-favorite="france24-embed"]').click()
        page.locator('[data-favorite="nasa-iss-embed"]').click()
        assert requests==[] and page.locator('video,iframe').count()==0
        duplicate=subprocess.run([sys.executable,str(pkg/'START.py'),'--no-browser'],capture_output=True,text=True,timeout=5)
        assert duplicate.returncode==2 and '18742' in duplicate.stderr
        with urllib.request.urlopen(url,timeout=5) as response:assert response.status==200
        req=urllib.request.Request(url,headers={'Host':'evil.invalid'})
        try:urllib.request.urlopen(req,timeout=5);raise AssertionError('foreign Host accepted')
        except urllib.error.HTTPError as error:assert error.code==404
        page.close();stop(proc);proc=start()
        page=context.new_page();page.goto(url)
        for ident in ('france24-embed','nasa-iss-embed'):
            assert page.locator(f'[data-favorite="{ident}"]').get_attribute('aria-pressed')=='true'
        page.locator('#only-favorites').check();assert page.locator('#channel-list [data-channel]').count()==2
        f=page.locator('a[data-channel="france24-embed"]')
        assert f.get_attribute('href')==france and f.get_attribute('target')=='_blank'
        with page.expect_popup() as popup_info:f.click()
        popup=popup_info.value;popup.wait_for_load_state();assert popup.url==france;popup.close()
        assert page.locator('iframe,video').count()==0 and requests==[france]
        n=page.locator('a[data-channel="nasa-iss-embed"]')
        assert n.get_attribute('href')==nasa and n.get_attribute('target')=='_blank'
        with page.expect_popup() as popup_info:n.click()
        popup=popup_info.value;popup.wait_for_load_state();assert popup.url==nasa;popup.close()
        assert requests==[france,nasa] and page.locator('iframe,video').count()==0
        assert page.locator('a[data-mode="publisher"]').count()==2
        page.screenshot(path=str(out/'package.png'))
        result={'outcome':'PASS','stable_origin':url,'favorites_after_server_restart':True,'duplicate_start_rejected':True,'foreign_host_rejected':True,'france24_embed_disabled':True,'nasa_embed_disabled':True,'requests_intercepted':requests}
        (out/'summary.json').write_text(json.dumps(result,indent=2));print('PACKAGE_RESULT',json.dumps(result),flush=True)
        browser.close()
finally:stop(proc)
