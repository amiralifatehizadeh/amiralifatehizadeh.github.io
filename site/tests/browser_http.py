"""Browser test against actual Hugo HTML on HTTP, never a standalone mock."""
from pathlib import Path
from functools import partial
from threading import Thread
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
import sys, os
root=Path(sys.argv[1]).resolve(); mode=sys.argv[2]
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(root)))
Thread(target=server.serve_forever,daemon=True).start(); origin=f'http://127.0.0.1:{server.server_port}'
try:
    with sync_playwright() as p:
        b=p.chromium.launch();ctx=b.new_context(viewport={'width':1365,'height':900},accept_downloads=True);pg=ctx.new_page();errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
        external=[]; vendor_failures=[]
        def route_request(route):
            url=route.request.url
            if url.startswith(('http://','https://')) and not url.startswith(origin+'/'):
                external.append(url);route.abort()
            else:route.continue_()
        ctx.route('**/*',route_request)
        pg.on('response',lambda r:vendor_failures.append((r.url,r.status)) if '/vendor/' in r.url and r.status>=400 else None)
        pg.on('requestfailed',lambda r:vendor_failures.append((r.url,r.failure)) if '/vendor/' in r.url else None)
        def go(path):
            r=pg.goto(origin+'/'+path,wait_until='load');assert r and r.ok,(path,r.status if r else None)
        def theme(name):
            if pg.locator('html').get_attribute('data-theme')!=name:pg.locator('#theme-toggle').click()
            assert pg.locator('html').get_attribute('data-theme')==name
        def open_search(lang):
            link=pg.locator('.site-search-link')
            assert link.get_attribute('href')=='/'+lang+'search/', (lang,link.get_attribute('href'))
            link.click()
            pg.wait_for_url(origin+'/'+lang+'search/',wait_until='load',timeout=10000)
            pg.locator('[data-query]').wait_for(state='visible',timeout=10000)
            assert pg.url==origin+'/'+lang+'search/', pg.url
        if mode=='production':
            paths=['','research/','library/','cv/','about/','search/']+['library/'+x+'/' for x in ['mathematical-notes','teaching-materials','translations','expository-articles','history-of-mathematics']]
            for width in [320,375,768,1365]:
                pg.set_viewport_size({'width':width,'height':900})
                for lang in ['','fa/']:
                    for path in paths:
                        go(lang+path);assert pg.locator('html').get_attribute('dir')==('rtl' if lang else 'ltr')
                        for t in ['dark','light']:
                            theme(t);assert pg.evaluate('document.documentElement.scrollWidth <= innerWidth'),(width,lang,path,t)
                            mark=pg.locator('.af-mark--'+t);assert mark.is_visible() and mark.evaluate('(e)=>e.complete && e.naturalWidth>0');assert not pg.locator('.af-mark--'+('light' if t=='dark' else 'dark')).is_visible()
                        assert pg.locator('h1').count()==1
                        assert pg.locator('.site-search-link').count()==1
                        if path.startswith('library/'):assert pg.locator('[data-filters]').count()==0
                        if width==1365:
                            for t in ['dark','light']:
                                theme(t);pg.evaluate("document.documentElement.style.fontSize='200%'")
                                assert pg.evaluate('document.documentElement.scrollWidth <= innerWidth'),('text resize',lang,path,t)
                                pg.evaluate("document.documentElement.style.fontSize=''")
            go('');theme('light');pg.locator('nav a[href="/research/"]').click();assert pg.locator('html').get_attribute('data-theme')=='light'
            pg.locator('a.language').click();assert pg.locator('html').get_attribute('lang')=='fa';assert pg.locator('html').get_attribute('data-theme')=='light'
            go('');pg.keyboard.press('Tab');assert pg.evaluate('document.activeElement.className')=='skip';pg.keyboard.press('Enter');assert pg.evaluate('document.activeElement.id')=='main'
            go('library/');assert pg.locator('[data-empty]').is_visible() or pg.locator('[data-work]').count()>0
            for lang in ('','fa/'):
                go(lang);open_search(lang)
            print('PASS HTTP: 176 page/viewport/theme combinations, navigation, global search link, theme persistence, keyboard skip, empty/archive state')
        else:
            for lang in ['','fa/']:
                pg.set_viewport_size({'width':375,'height':812});go(lang+'library/');assert pg.locator('[data-filters]').count()==0
                open_search(lang)
                search=pg.locator('[data-query]');count=pg.locator('[data-work]:visible');total=count.count();assert total>=8
                assert pg.locator('[data-filter]').count()==0
                search.fill('گروه هاي');assert count.count()>=2
                search.fill('Arithmetic topology');assert count.count()>=2
                search.fill('Synthetic fixture');assert count.count()==3
                search.fill('NO-MATCH-W02-xyz');assert count.count()==0;assert pg.locator('[data-empty]').is_visible()
                pg.locator('[data-reset]').click();assert count.count()==total
                search.fill('W02-TEST-ONLY');assert count.count()==3
                assert pg.locator('[data-work*="w02-fixture-paired"]:visible').count()==1
                assert pg.locator('[data-work*="w02-fixture-fa"]:visible').count()==1
                assert pg.locator('[data-work*="w02-fixture-research"]:visible').count()==1
                assert pg.locator('[data-work*="w02-fixture-draft"]').count()==0
                pg.locator('[data-reset]').click()
                go(lang+'library/mathematical-notes/w02-fixture-paired/')
                assert pg.locator('math').count()>=7
                assert pg.locator('math mfrac').count()>=1 and pg.locator('math msqrt').count()>=1
                assert pg.locator('math mtable').count()>=2
                assert pg.locator('merror,.katex-error').count()==0
                assert pg.evaluate("typeof window.MathJax === 'undefined'")
                assert pg.evaluate("[...document.querySelectorAll('math')].every(e=>e.namespaceURI==='http://www.w3.org/1998/Math/MathML' && e.getBoundingClientRect().width>0 && e.getBoundingClientRect().height>0)")
                for t in ['dark','light']:
                    theme(t); assert pg.evaluate('document.documentElement.scrollWidth <= innerWidth'),(lang,t)
                    if os.environ.get('V03_REVIEW_DIR'):
                        folder=Path(os.environ['V03_REVIEW_DIR']);folder.mkdir(parents=True,exist_ok=True)
                        pg.screenshot(path=str(folder/f"math-{'fa' if lang else 'en'}-{t}.png"),full_page=True)
                href=pg.locator('a[type="application/pdf"]').get_attribute('href');from urllib.parse import urljoin
                r=ctx.request.get(urljoin(pg.url,href));assert r.ok and r.body().startswith(b'%PDF-')
            print('PASS HTTP fixture: global bilingual search, deduplication/reset, native MathML in both languages, PDF HTTP response')
        assert not errors,errors
        assert not external,external
        assert not vendor_failures,vendor_failures
        print("PASS: no external browser requests or failed vendor asset requests")
        b.close()
        if mode=='fixture':
            for engine in [p.chromium,p.firefox,p.webkit]:
                with engine.launch() as browser:
                    context=browser.new_context(viewport={'width':375,'height':900},java_script_enabled=False)
                    blocked=[]
                    def check_route(route):
                        url=route.request.url
                        if url.startswith(('http://','https://')) and not url.startswith(origin+'/'):
                            blocked.append(url);route.abort()
                        else: route.continue_()
                    context.route('**/*',check_route)
                    page=context.new_page()
                    for lang in ['','fa/']:
                        response=page.goto(origin+'/'+lang+'library/mathematical-notes/w02-fixture-paired/')
                        assert response and response.ok
                        formulas=page.locator('math');assert formulas.count()>=7,(engine.name,lang)
                        assert page.locator('merror,.katex-error').count()==0
                        for formula in formulas.all():
                            box=formula.bounding_box();assert box and box['width']>0 and box['height']>0,(engine.name,lang,box)
                        assert page.locator('math mfrac').count()>=1 and page.locator('math mtable').count()>=2
                        if os.environ.get('V03_REVIEW_DIR'):
                            page.screenshot(path=str(Path(os.environ['V03_REVIEW_DIR'])/f"native-{engine.name}-{'fa' if lang else 'en'}-nojs.png"),full_page=True)
                    assert not blocked,blocked
                    context.close()
                print('PASS native MathML without page JS:',engine.name,'EN/FA')
finally:
    server.shutdown();server.server_close()
