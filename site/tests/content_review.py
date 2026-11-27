"""C01: test actual Hugo output, not mock HTML; save visual review in private CI."""
from pathlib import Path
from functools import partial
from threading import Thread
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
import sys, shutil
root=Path(sys.argv[1]).resolve(); output=Path(sys.argv[2]).resolve();output.mkdir(parents=True,exist_ok=True)
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(root)))
Thread(target=server.serve_forever,daemon=True).start();origin=f'http://127.0.0.1:{server.server_port}'
slugs=['fibonacci-average','erdos-sierpinski-torabi','totatives','divisibility-luca','monic-polynomials']
try:
 with sync_playwright() as p:
  browser=p.chromium.launch();page=browser.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  for lang,prefix in [('en',''),('fa','fa/')]:
   for route in ['','about/','research/','cv/']+['research/'+s+'/' for s in slugs]:
    for width in [375,1365]:
     page.set_viewport_size({'width':width,'height':900});response=page.goto(f'{origin}/{prefix}{route}')
     assert response and response.ok,(lang,route)
     assert page.locator('html').get_attribute('lang')==lang
     assert page.locator('h1').count()==1
     assert 'langlands' not in page.locator('main').inner_text().casefold()
     families=['Vazirmatn'] if lang=='fa' else ['Source Serif 4','Source Sans 3']
     for family in families:
      assert page.evaluate('''async family=>{const f=await document.fonts.load('400 20px "'+family+'"');return f.length>0&&f.every(x=>x.status==='loaded')}''',family),family
     if route=='research/':
      for slug in slugs:assert page.locator(f'main a[href="/{prefix}research/{slug}/"]').count()>=1,(lang,slug)
     if route=='cv/':
      for pdf in ['cv.pdf','cv-fa.pdf']:
       assert page.locator(f'main a[href="/files/{pdf}"]').count()>=1
       resp=page.request.get(f'{origin}/files/{pdf}');assert resp.ok and resp.body().startswith(b'%PDF-')
     for theme in ['dark','light']:
      if page.locator('html').get_attribute('data-theme')!=theme:page.locator('#theme-toggle').click()
      assert page.locator('html').get_attribute('data-theme')==theme
      assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),(lang,route,width,theme)
      if route in ('','about/','research/','cv/'):
       page.evaluate('document.fonts.ready')
       page.screenshot(path=str(output/f'{lang}-{route.strip("/") or "home"}-{theme}-{width}.png'),full_page=True)
  assert not errors,errors
  browser.close()
finally:
 server.shutdown();server.server_close()
print('PASS C01: 72 route/viewport/theme combinations, five bilingual work pages, two CV PDFs, 32 screenshots, font loading')
