"""Two independent browser contexts, HTTP server and a complete remote match."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import subprocess, os, time, urllib.request
root=Path(__file__).resolve().parents[1]
url='http://127.0.0.1:5182'
server=subprocess.Popen(['node','server.js'],cwd=root,env={**os.environ,'PORT':'5182'},stdout=subprocess.DEVNULL)
try:
    for _ in range(50):
        try: urllib.request.urlopen(url,timeout=.2).close();break
        except OSError: time.sleep(.1)
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
        a=browser.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True).new_page();b=browser.new_context(viewport={'width':1280,'height':800}).new_page()
        errors=[]
        def bridge(source,body):
            import json
            request=urllib.request.Request(url+'/api/room',data=body.encode(),headers={'Content-Type':'application/json'},method='POST')
            try:
                with urllib.request.urlopen(request,timeout=10) as r: return {'status':r.status,'data':json.loads(r.read())}
            except urllib.error.HTTPError as r: return {'status':r.code,'data':json.loads(r.read())}
        bridged=os.environ.get('HUNDE_BROWSER_BRIDGE')=='1'
        html=(root/'dist/index.html').read_text()
        boot="""<script>window.__session=window.__session||{};Object.defineProperty(window,'sessionStorage',{configurable:true,value:{getItem:k=>window.__session[k]||null,setItem:(k,v)=>window.__session[k]=v,removeItem:k=>delete window.__session[k]}});window.fetch=async (u,o)=>{const r=await window.httpBridge(o.body);return {ok:r.status<400,status:r.status,json:async()=>r.data};};</script>"""
        for p in (a,b):
            p.on('pageerror',lambda e: errors.append(str(e)))
            if bridged:p.expose_binding('httpBridge',bridge);p.set_content(boot+html)
            else:p.goto(url)
        def click(p,action):p.locator(f'[data-action="{action}"]').click(timeout=15000)
        def wait_text(p,txt):p.locator('h1',has_text=txt).wait_for(timeout=15000)
        def shot(p,x,y,value):
            click(p,f'cell:enemy:{x}:{y}');p.locator('#answer').fill(str(value));p.locator('#answer-form button').click();p.locator('.overlay').wait_for(state='visible',timeout=10000);p.locator('.overlay').wait_for(state='hidden',timeout=10000)
        click(a,'online-create');a.locator('[data-scene-choice=night]').click();a.locator('#name0').fill('Profe');click(a,'remove:3');click(a,'remove:2')
        for i in range(2):
            click(a,f'edit:{i}');click(a,'clear-edit');click(a,'edit-cell:0:0');a.locator('#ship-name').fill(f'Barco {i+1}');click(a,'save-edit')
        click(a,'begin');a.locator('.room-strip strong').wait_for();code=a.locator('.room-strip strong').inner_text()
        click(b,'online-join');b.locator('#online-name').fill('Alumno');b.locator('#online-code').fill(code);click(b,'join-room');wait_text(a,'prepara tu flota');wait_text(b,'prepara tu flota')
        click(a,'cell:place:0:0');click(a,'cell:place:1:0');click(a,'ready');wait_text(a,code)
        # Wait until the second client has received the updated room revision.
        b.wait_for_timeout(3000);click(b,'cell:place:2:0');click(b,'cell:place:3:0');click(b,'ready');wait_text(b,'Turno de Profe');wait_text(a,'Turno de Profe')
        assert a.locator('[data-cell="enemy-2-0"]').inner_text()==''
        assert a.locator('body').get_attribute('data-scenario')==b.locator('body').get_attribute('data-scenario')=='night'
        assert a.locator('.board-own .nav-lamp:visible').count()==2
        assert a.locator('.board-enemy .nav-lamp').count()==0
        assert b.locator('[data-cell="enemy-0-0"]').is_disabled()
        # Rapid retargeting while the previous request is still in flight. No cancel needed.
        a.evaluate('''() => {const f=window.fetch;window.fetch=async (...args)=>{if(JSON.parse(args[1].body).action==='target')await new Promise(r=>setTimeout(r,350));return f(...args)}}''')
        a.evaluate('''() => {for(const [x,y] of [[4,4],[5,5],[6,6]])document.querySelector(`[data-cell="enemy-${x}-${y}"]`).click()}''')
        a.locator('[data-cell="enemy-6-6"].aim').wait_for(timeout=10000)
        a.locator('#answer').wait_for();assert a.locator('#answer').is_enabled()
        assert '7 × 7' in a.locator('.equation').inner_text()
        b.locator('[data-cell="own-6-6"].incoming-aim').wait_for(timeout=10000)
        assert a.locator('.tile.aim').count()==1
        assert a.evaluate('document.activeElement?.id')!='answer'
        a.locator('#answer').fill('49');click(a,'cell:enemy:7:7');a.locator('[data-cell="enemy-7-7"].aim').wait_for();assert a.locator('#answer').input_value()==''
        assert '8 × 8' in a.locator('.equation').inner_text()
        b.locator('[data-cell="own-7-7"].incoming-aim').wait_for()
        click(a,'cell:enemy:9:9');b.locator('[data-cell="own-9-9"].incoming-aim').wait_for();click(a,'cell:enemy:2:0');b.locator('[data-cell="own-2-0"].incoming-aim').wait_for();assert b.locator('[data-cell="own-9-9"].incoming-aim').count()==0;a.locator('#answer').fill('9');a.locator('#answer-form button').click();a.locator('#feedback',has_text='Casi').wait_for();a.locator('#answer').fill('3');a.locator('#answer-form button').click();a.locator('.fullscreen-cinema').wait_for();b.locator('.incoming-flight-layer').wait_for();assert b.locator('.board-own').is_visible();assert b.locator('.fullscreen-cinema').count()==0;assert b.locator('.incoming-projectile').is_visible();b.locator('.board-impact.sunk').wait_for();assert b.locator('.sinking-now').count()==1;wait_text(a,'Barco enemigo hundido');wait_text(b,'Te han hundido un barco');assert b.locator('.last-sunk').count()==1;assert b.locator('.last-impact').count()==1;click(b,'reward-continue');wait_text(b,'hora de lanzar el dado')
        
        if bridged:
            saved=b.evaluate('window.__session'); b.close(); b=browser.new_context(viewport={'width':1280,'height':800}).new_page();b.on('pageerror',lambda e:errors.append(str(e)));b.expose_binding('httpBridge',bridge);import json;b.set_content('<script>window.__session='+json.dumps(saved)+'</script>'+boot+html)
        else:b.reload()
        wait_text(b,'hora de lanzar el dado');click(b,'roll');b.locator('[data-action=reward-finish]').wait_for();a.locator('.reward-power').wait_for();assert a.locator('h1').inner_text()==b.locator('h1').inner_text();click(b,'reward-finish');b.locator('.power-card').wait_for();assert b.locator('.power-card').count()==1
        if b.locator('[data-action="power:1"]').count():
            click(b,'power:1');b.locator('.overlay').wait_for(state='hidden');assert '3 disparos' in b.locator('.turn').inner_text();shot(b,9,8,90);assert '2 disparos' in b.locator('.turn').inner_text();shot(b,8,9,90);assert '1 disparo' in b.locator('.turn').inner_text()
        shot(b,9,9,100);wait_text(a,'Turno de Profe');a.locator('.incoming-flight-layer').wait_for(state='hidden');a.locator('.overlay').wait_for(state='hidden');shot(a,3,0,4);wait_text(a,'Victoria de Profe');wait_text(b,'Victoria de Profe');assert '50%' in a.locator('.stats').first.inner_text();assert not errors,errors
        browser.close()
    print('OK: dos sesiones HTTP independientes, flota, turnos, error, dado, recarga y victoria sincronizada.')
finally: server.terminate();server.wait(timeout=5)
