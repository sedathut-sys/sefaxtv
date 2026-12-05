"""Catalog routing and migration in Chrome. All publisher navigation is intercepted locally."""
import functools,http.server,json,pathlib,threading
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parent.parent
out=root/'pilot040-results';out.mkdir(exist_ok=True)
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}'
official={'trthaber':'https://www.trthaber.com/canli-yayin-izle.html','aljazeera-en':'https://www.aljazeera.com/video/live','euronews-en':'https://www.euronews.com/live','nasa-live':'https://www.nasa.gov/live/'}
try:
    with sync_playwright() as p:
        b=p.chromium.launch(channel='chrome')
        context=b.new_context(viewport={'width':1100,'height':800})
        requested=[]
        def guard(route):
            url=route.request.url
            if url.startswith(base+'/'):route.continue_();return
            requested.append(url)
            if url in official.values():route.fulfill(status=200,content_type='text/html',body='<title>Local navigation fixture</title>')
            else:route.abort()
        context.route('**/*',guard)
        context.add_init_script("""if(location.origin.startsWith('http://127.0.0.1:') && !sessionStorage.getItem('seeded')){localStorage.setItem('sefaxtv.player039.favorites.v1',JSON.stringify(['birgun']));sessionStorage.setItem('seeded','1');}""")
        page=context.new_page()
        page.goto(base+'/pilot036/')
        page.locator('[data-channel="birgun"]').wait_for()
        assert page.locator('[data-channel]').count()==5
        assert page.locator('[data-favorite="birgun"]').get_attribute('aria-pressed')=='true'
        assert page.locator('button[data-mode="lab-hls"]').count()==1
        assert page.locator('a[data-mode="publisher"]').count()==4
        assert page.locator('video,iframe').count()==0 and requested==[]
        page.locator('#channel-query').fill('ingilizce')
        assert page.locator('[data-channel]').count()==3
        page.locator('[data-favorite="nasa-live"]').click()
        page.locator('#channel-query').fill('')
        page.locator('#only-favorites').check()
        assert page.locator('[data-channel]').count()==2
        page.reload()
        assert page.locator('[data-favorite="nasa-live"]').get_attribute('aria-pressed')=='true'
        assert page.locator('[data-favorite="birgun"]').get_attribute('aria-pressed')=='true'
        for ident,url in official.items():
            a=page.locator(f'a[data-channel="{ident}"]')
            assert a.get_attribute('href')==url and a.get_attribute('target')=='_blank'
            assert set(a.get_attribute('rel').split())=={'noopener','noreferrer'}
            assert a.get_attribute('aria-pressed') is None
            with page.expect_popup() as popup_info:a.click()
            popup=popup_info.value
            popup.wait_for_load_state()
            assert popup.url==url and popup.evaluate('window.opener===null')
            popup.close()
            assert page.locator('video,iframe').count()==0
        assert requested==list(official.values()),requested
        page.screenshot(path=str(out/'desktop.png'))
        page.set_viewport_size({'width':390,'height':844})
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.screenshot(path=str(out/'mobile-viewport.png'))
        result={'outcome':'PASS','entries':5,'publisher_links':4,'lab_hls':1,'intercepted_navigations':requested,'no_media_requests':True,'favorites_preserved':True,'mobile_viewport_no_overflow':True}
        (out/'summary.json').write_text(json.dumps(result,indent=2))
        print('PUBLISHER_RESULT',json.dumps(result),flush=True)
        b.close()
finally:server.shutdown();server.server_close()
