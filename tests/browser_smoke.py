"""Optional UI smoke test: requires Python Playwright and local Chromium."""
from pathlib import Path
from playwright.sync_api import sync_playwright
html=(Path(__file__).resolve().parents[1]/'dist'/'index.html').read_text(encoding='utf-8')
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    p=browser.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
    errors=[];p.on('pageerror',lambda e: errors.append(str(e)))
    p.set_content(html)
    def click(a):p.locator(f'[data-action="{a}"]').click()
    def shot(x,y,value):
        click(f'cell:enemy:{x}:{y}');p.locator('#answer').fill(str(value));p.locator('#answer-form button').click();p.locator('.overlay').wait_for(state='hidden',timeout=4000)
    click('audio-settings');assert p.locator('.track-name').inner_text()=='Sin música seleccionada';p.locator('#ambient-toggle').uncheck();p.locator('#audio-close').click();click('setup');p.locator('#name0').fill('Profe');p.locator('#name1').fill('Alumno');click('remove:3');click('remove:2')
    for i in range(2):
        click(f'edit:{i}');click('clear-edit');click('edit-cell:0:0');p.locator('#ship-name').fill(f'Barco {i+1}');click('save-edit')
    click('begin');click('place-start');click('cell:place:0:0');click('cell:place:1:0');click('ready')
    assert p.locator('.board').count()==0
    click('place-start');click('cell:place:2:0');click('cell:place:3:0');click('ready');click('turn-start')
    assert p.locator('.board').count()==2
    assert p.locator('[data-cell="enemy-2-0"]').inner_text()==''
    assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
    click('cell:enemy:9:9');assert p.evaluate('document.activeElement?.id')!='answer';p.locator('#answer').fill('100');click('cell:enemy:2:0');assert p.locator('#answer').input_value()=='';assert '3 × 1' in p.locator('.equation').inner_text();p.locator('#answer').fill('9');p.locator('#answer-form button').click();assert 'Casi' in p.locator('#feedback').inner_text();p.locator('#answer').fill('3');p.locator('#answer-form button').click();assert p.locator('.cinema-missile').is_visible();assert p.locator('.fullscreen-cinema').is_visible();assert p.locator('.fullscreen-cinema .event-card').bounding_box()['width']>=389;assert p.locator('.overlay h2').inner_text()=='¡Fuego!';p.locator('.overlay h2',has_text='¡HUNDIDO!').wait_for();p.locator('.overlay').wait_for(state='hidden',timeout=4000)
    assert p.locator('.board').count()==0
    click('reward-pass');assert p.locator('.last-sunk').count()==1;click('reward-continue');p.evaluate('Math.random=()=>0');click('roll');assert 'Triple ataque' in p.locator('h1').inner_text();click('reward-finish');click('turn-start');assert p.locator('.power-card').count()==1;click('power:1');p.locator('.overlay').wait_for(state='hidden',timeout=4000);assert '3 disparos' in p.locator('.turn').inner_text();shot(9,8,90);assert '2 disparos' in p.locator('.turn').inner_text();shot(8,9,90);assert '1 disparo' in p.locator('.turn').inner_text()
    shot(9,9,100);click('turn-start');shot(3,0,4);assert 'Victoria de Profe' in p.locator('h1').inner_text();assert '50%' in p.locator('.stats').first.inner_text()
    assert not errors,errors
    p.close()
    d=browser.new_page(viewport={'width':1280,'height':800});d.set_content(html);d.locator('[data-action="setup"]').click();assert d.locator('.vessel-preview').count()==4;d.screenshot(path='/tmp/hunde031-fleet.png');d.locator('[value="div"]').check();d.locator('[data-action="begin"]').click();d.locator('[data-action="place-start"]').click();d.locator('[data-action="auto"]').click();assert d.locator('[data-action="ready"]').is_enabled();assert d.locator('.continuous-vessel').count()==14;assert d.evaluate('document.documentElement.scrollWidth <= innerWidth');d.screenshot(path='/tmp/hunde-desktop.png');browser.close()
print('OK: partida completa en viewport móvil, editor, privacidad, error, dado, victoria y estadísticas; colocación aleatoria en escritorio.')
