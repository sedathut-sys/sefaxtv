"""Real browser catalog UI and persistence. No outbound broadcaster requests."""
import functools,http.server,json,pathlib,threading
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).resolve().parent.parent
out=root/'pilot039-results';out.mkdir(exist_ok=True)
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}'
try:
    with sync_playwright() as p:
        browser=p.chromium.launch(channel='chrome')
        page=browser.new_page(viewport={'width':1100,'height':800})
        external=[]
        def guard(route):
            if route.request.url.startswith(base+'/'):route.continue_()
            else:external.append(route.request.url);route.abort()
        page.route('**/*',guard)
        page.goto(base+'/pilot036/')
        page.locator('[data-channel="birgun"]').wait_for()
        page.locator('#channel-query').fill('BIR GUN')
        assert page.locator('[data-channel]').count()==1
        page.locator('#channel-query').fill('spor')
        assert page.locator('[data-channel]').count()==0 and page.locator('#channel-empty').is_visible()
        page.locator('#channel-query').fill('')
        page.locator('#only-favorites').check()
        assert page.locator('[data-channel]').count()==0
        page.locator('#only-favorites').uncheck()
        page.locator('[data-favorite="birgun"]').click()
        assert page.locator('[data-favorite="birgun"]').get_attribute('aria-pressed')=='true'
        page.reload()
        assert page.locator('[data-favorite="birgun"]').get_attribute('aria-pressed')=='true'
        page.locator('#only-favorites').check()
        assert page.locator('[data-channel="birgun"]').count()==1
        assert page.locator('video').count()==0 and external==[]
        page.screenshot(path=str(out/'desktop.png'))
        page.set_viewport_size({'width':390,'height':844})
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.screenshot(path=str(out/'mobile-viewport.png'))
        page.locator('[data-favorite="birgun"]').click()
        assert page.locator('#channel-empty').is_visible()
        page.locator('#only-favorites').uncheck()
        page.locator('[data-channel="birgun"]').click()
        page.wait_for_function("document.querySelector('#status').dataset.channel==='birgun'")
        page.wait_for_timeout(700)
        assert external and all(u=='https://api-tv38.yayin.com.tr/birguntv/index.m3u8' for u in external),external
        page.locator('#stop').click()
        assert page.locator('video').count()==0
        # Multi-channel catalog component in isolated root; no media or network.
        page.evaluate("""async () => {
          const {mountCatalog}=await import('./catalog-ui.mjs');
          const root=document.createElement('section');
          root.innerHTML='<input id="channel-query"><input type="checkbox" id="only-favorites"><ul id="channel-list"></ul><p id="channel-empty"></p><p id="favorite-notice"></p>';
          document.body.replaceChildren(root);window.choices=[];
          mountCatalog({root,channels:[{id:'a',name:'İstanbul Haber',category:'Haber'},{id:'b',name:'Çocuk TV',category:'Eğitim'},{id:'c',name:'Spor Işık',category:'Spor'}],onSelect:s=>window.choices.push(s.id),storage:null});
        }""")
        page.locator('#channel-query').fill('cocuk')
        assert page.locator('[data-channel]').count()==1
        page.locator('[data-channel="b"]').click()
        assert page.evaluate('window.choices')==['b']
        page.locator('[data-favorite="b"]').click()
        page.locator('#channel-query').fill('')
        page.locator('#only-favorites').check()
        assert page.locator('[data-channel]').count()==1 and page.locator('[data-channel="b"]').count()==1
        assert page.locator('#favorite-notice').is_visible()
        result={'outcome':'PASS','production_channels':1,'test_channels':3,'favorites_reload':True,'mobile_viewport_no_overflow':True,'outbound_requests_blocked':len(external),'selection':['b']}
        (out/'summary.json').write_text(json.dumps(result,indent=2))
        print('CATALOG_RESULT',json.dumps(result),flush=True)
        browser.close()
finally:server.shutdown();server.server_close()
