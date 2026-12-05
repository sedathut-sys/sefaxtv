"""Provider iframe lifecycle in real Chrome, with intercepted provider responses (no media playback claims)."""
import functools,http.server,json,pathlib,threading
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parent.parent
out=root/'pilot042-results';out.mkdir(exist_ok=True)
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}'
try:
    with sync_playwright() as p:
        b=p.chromium.launch(channel='chrome');context=b.new_context(viewport={'width':1100,'height':800})
        requests=[]
        allowed=['https://www.youtube.com/embed/HvZt-nh9sGg?autoplay=0&playsinline=1&controls=1','https://www.youtube.com/embed/ROboUHfPUrU?autoplay=0&playsinline=1&controls=1']
        def guard(route):
            u=route.request.url
            if u.startswith(base+'/'):route.continue_();return
            requests.append(u)
            if u in allowed:route.fulfill(status=200,content_type='text/html',body='<title>Provider placeholder (not playing)</title><p>LOCAL FIXTURE</p>')
            else:route.abort()
        context.route('**/*',guard)
        page=context.new_page();page.goto(base+'/pilot036/')
        page.locator('button[data-channel="france24-embed"]').wait_for()
        assert page.locator('[data-channel]').count()==7 and requests==[]
        assert page.locator('iframe,video').count()==0
        page.locator('button[data-channel="france24-embed"]').click()
        page.wait_for_function("document.querySelector('#status').dataset.state==='manual'")
        frame=page.locator('#host iframe');frame.wait_for()
        assert frame.get_attribute('src')==allowed[0]
        assert frame.get_attribute('referrerpolicy')=='strict-origin-when-cross-origin'
        assert 'Dublaj yok' in page.locator('#status').inner_text()
        page.wait_for_timeout(500)
        assert requests==allowed[:1] and page.locator('iframe,video').count()==1
        page.locator('button[data-channel="france24-embed"]').click();page.wait_for_timeout(250)
        assert requests==allowed[:1]
        page.locator('button[data-channel="nasa-iss-embed"]').click()
        page.wait_for_function("document.querySelector('#host iframe')?.src.includes('ROboUHfPUrU')")
        page.wait_for_timeout(500)
        assert page.locator('iframe,video').count()==1 and requests==allowed
        assert page.locator('#publisher').get_attribute('href')=='https://www.nasa.gov/live/'
        page.set_viewport_size({'width':390,'height':844})
        rect=frame.bounding_box();assert rect['width']>=200 and rect['height']>=200
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert page.locator('#status').get_attribute('data-state')=='manual'
        page.screenshot(path=str(out/'mobile-fixture.png'))
        page.locator('#stop').click();assert page.locator('iframe,video').count()==0
        assert page.locator('#status').get_attribute('data-state')=='idle'
        result={'outcome':'PASS','provider_fixture_only':True,'playback_verified':False,'requests':requests,'no_autoplay':True,'single_player':True,'mobile_minimum_size':True,'stop':True}
        (out/'summary.json').write_text(json.dumps(result,indent=2))
        print('EMBED_RESULT',json.dumps(result),flush=True);b.close()
finally:server.shutdown();server.server_close()
