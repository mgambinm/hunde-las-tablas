"""Chromium with injected storage and HTTP bridge; no native navigation in this sandbox."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import subprocess,os,time,urllib.request,urllib.error,json
root=Path(__file__).resolve().parents[1];url='http://127.0.0.1:5184';origin='https://hunde-test.invalid'
server=subprocess.Popen(['node','server.js'],cwd=root,env={**os.environ,'PORT':'5184'},stdout=subprocess.DEVNULL)
try:
    for _ in range(50):
        try:urllib.request.urlopen(url,timeout=.2).close();break
        except OSError:time.sleep(.1)
    html=(root/'dist/index.html').read_text()
    def bridge(source,body):
        request=urllib.request.Request(url+'/api/room',data=body.encode(),headers={'Content-Type':'application/json'},method='POST')
        try:
            with urllib.request.urlopen(request,timeout=10) as r:return {'status':r.status,'data':json.loads(r.read())}
        except urllib.error.HTTPError as r:return {'status':r.code,'data':json.loads(r.read())}
    boot="""<script>for(const [k,v] of [['localStorage',window.__local],['sessionStorage',window.__session]])Object.defineProperty(window,k,{configurable:true,value:{getItem:k=>v[k]||null,setItem:(k,x)=>v[k]=x,removeItem:k=>delete v[k]}});window.fetch=async(u,o)=>{const r=await window.httpBridge(o.body);return {ok:r.status<400,status:r.status,json:async()=>r.data};};</script>"""
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);errors=[]
        def make_context():
            c=browser.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True);return c
        ca,cb=make_context(),make_context()
        def page(c,local=None,session=None):
            p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.expose_binding('httpBridge',bridge);p.set_content('<script>window.__local='+json.dumps(local or {})+';window.__session='+json.dumps(session or {})+'</script>'+boot+html);return p
        a,b=page(ca),page(cb)
        def click(p,x):p.locator(f'[data-action="{x}"]').first.click(timeout=15000)
        def heading(p,txt):p.locator('h1',has_text=txt).wait_for(timeout=15000)
        click(a,'online-create');a.locator('#custom-code').fill('MAR1');a.locator('#scenario').select_option('night');click(a,'remove:3');click(a,'remove:2');click(a,'remove:1');# 5-cell carrier only; add default custom cell so non-final sinking can be observed if needed
        click(a,'edit:new');click(a,'edit-cell:0:0');a.locator('#ship-name').fill('Bote');click(a,'save-edit');assert a.locator('#custom-code').input_value()=='MAR1';click(a,'begin');heading(a,'MAR1')
        click(b,'online-join');b.locator('#online-code').fill('MAR1');click(b,'join-room');heading(a,'prepara tu flota');heading(b,'prepara tu flota');assert b.locator('#app').get_attribute('data-scenario')=='night'
        click(a,'cell:place:0:0');click(a,'cell:place:0:3');click(a,'ready');click(b,'cell:place:0:0');# save placement draft before reload
        saved=b.evaluate('({local:window.__local,session:window.__session})');b.close();b=page(cb,saved['local'],saved['session']);heading(b,'prepara tu flota');assert b.locator('.board-place .ship').count()==5;click(b,'cell:place:0:3');click(b,'ready');heading(a,'Turno');heading(b,'Turno')
        # Capture actual animation computed transform, not just class name.
        hull=b.locator('.board-own .floating-hull').first;hull.wait_for();t0=hull.evaluate('(e)=>getComputedStyle(e).transform');b.wait_for_timeout(1000);t1=hull.evaluate('(e)=>getComputedStyle(e).transform');assert t0!=t1,(t0,t1);assert b.evaluate('!!localStorage.getItem("hunde-tablas-room-v2")')
        click(a,'cell:enemy:0:0');a.locator('#answer').fill('1');a.locator('#answer-form button').click();b.locator('.incoming-flight-layer').wait_for();b.locator('.incoming-flight-layer').wait_for(state='hidden',timeout=8000);assert b.locator('.damage-smoke').count()==1
        # A fresh tab has no sessionStorage; localStorage is the only recovery mechanism.
        saved=b.evaluate('window.__local');b.close();b=page(cb,saved);heading(b,'Turno');assert b.locator('.damage-smoke').count()==1;assert b.locator('.board-own .hit').count()==1
        b.on('dialog',lambda d:d.accept());click(b,'home');heading(b,'Al ataque');click(b,'resume-room');heading(b,'Turno');assert b.locator('.damage-smoke').count()==1
        click(b,'abandon-room');heading(b,'Al ataque');heading(a,'Partida abandonada');assert not b.evaluate('localStorage.getItem("hunde-tablas-room-v2")');click(a,'home');heading(a,'Al ataque');assert not a.evaluate('localStorage.getItem("hunde-tablas-room-v2")');assert not errors,errors
        browser.close();print('OK: almacenamiento local simulado, recarga de colocación, nueva pestaña, humo, movimiento CSS, escenario y abandono sincronizado.')
finally:server.terminate();server.wait(timeout=5)
