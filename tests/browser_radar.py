"""Deterministic UI regression with isolated, seeded local and remote views."""
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
html=(root/'dist/index.html').read_text()
# Expose state only in this test document, never in the distributed HTML.
boot='''window.testRadar=(remoteMode,me,detected)=>{const b=[[{name:'Uno',cells:[[0,0]]},{name:'Dos',cells:[[1,0]]}],[{name:'Uno',cells:[[2,0]]},{name:'Dos',cells:[[3,0]]}]];game=createGame(['Profe','Alumno'],b);startTurn(game);game.players[0].powers=[5];screen='battle';if(remoteMode){remote={code:'RADAR1',token:'a'.repeat(64)};remoteView={me,rev:3};const r=power(game,5,detected?[2,1]:[9,9]);if(me!==0)game.radar=null;render();powerFX({kind:'power',n:5,actor:'Profe',player:0});}else render();};\n'''
html=html.replace('render();\nif(restore()',boot+'render();\nif(restore()')
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);errors=[]
    p=browser.new_page(viewport={'width':390,'height':844});p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html)
    for x,y,expected,count in [(2,1,'¡Barco detectado!',9),(9,9,'Zona despejada',4)]:
        p.evaluate('testRadar(false,0,false)');p.locator('[data-action="power:5"]').click();p.locator('.radar-pending').wait_for();p.locator(f'[data-cell="enemy-{x}-{y}"]').click();p.locator('.radar-continue').wait_for();assert p.locator('.radar-event h2').inner_text()==expected;p.wait_for_timeout(2000);assert p.locator('.radar-continue').is_visible();p.locator('.radar-continue').click();assert p.locator('.radar-report strong').inner_text()==expected;assert p.locator('.radar-zone').count()==count;p.locator('[data-cell="enemy-8-8"]').click();assert p.locator('.radar-zone').count()==count
    p.evaluate('testRadar(true,0,true)');p.locator('.radar-continue').wait_for();p.locator('.radar-continue').click();assert p.locator('.radar-zone').count()==9
    p.evaluate('testRadar(true,1,true)');p.locator('.power-event h2',has_text='Radar').wait_for();assert p.locator('.radar-report').count()==0;assert p.locator('.radar-zone').count()==0;assert p.locator('.radar-event').count()==0
    assert not errors,errors;browser.close()
print('OK: radar positivo/negativo, confirmación manual, marcado y vistas privadas en Chromium.')
