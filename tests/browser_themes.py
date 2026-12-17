"""Visual theme regression test, using real browser computed styles."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os
root=Path(__file__).resolve().parents[1]
html=(root/'dist/index.html').read_text()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    p=browser.new_page(viewport={'width':1280,'height':900});errors=[];p.on('pageerror',lambda e: errors.append(str(e)));p.set_content(html)
    p.locator('[data-action=setup]').click();p.locator('#name0').fill('Profe');p.locator('#name1').fill('Alumno');p.locator('[value=div]').check()
    assert p.locator('.scene-preview').count()==4
    styles=[]
    for theme in ['tropical','sunset','ice','night']:
        p.locator(f'[data-scene-choice={theme}]').click()
        assert p.locator('body').get_attribute('data-scenario')==theme
        assert p.locator('#scenario').input_value()==theme
        assert p.locator(f'[data-scene-choice={theme}]').get_attribute('aria-pressed')=='true'
        assert p.locator('#name0').input_value()=='Profe' and p.locator('[value=div]').is_checked()
        styles.append(p.evaluate('''() => ['body','.panel','.primary','#name0','.fleet-item','h1'].map(s=>{let c=getComputedStyle(document.querySelector(s));return c.backgroundImage+c.backgroundColor+c.color})'''))
        assert p.evaluate('document.documentElement.scrollWidth <= innerWidth')
        if os.environ.get('HUNDE_SCREENSHOTS'):p.screenshot(path=f'/mnt/data/Hunde-las-tablas-v0.3.4-{theme}.png',full_page=True)
    for i in range(len(styles[0])):assert len({s[i] for s in styles})==4,(i,styles)
    p.locator('[data-action=begin]').click();p.locator('[data-action=place-start]').click();p.locator('[data-action=auto]').click()
    assert p.locator('body').get_attribute('data-scenario')=='night'
    assert p.locator('.nav-lamp:visible').count()==14
    assert p.locator('.tile:not(.ship) .nav-lamp').count()==0
    if os.environ.get('HUNDE_SCREENSHOTS'):p.screenshot(path='/mnt/data/Hunde-las-tablas-v0.3.4-noche-flota.png',full_page=True)
    m=browser.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True);m.set_content(html);m.locator('[data-action=setup]').click();m.locator('[data-scene-choice=night]').click();assert m.evaluate('document.documentElement.scrollWidth <= innerWidth')
    if os.environ.get('HUNDE_SCREENSHOTS'):m.screenshot(path='/mnt/data/Hunde-las-tablas-v0.3.4-movil.png',full_page=True)
    assert not errors,errors
    browser.close()
print('OK: cuatro temas completos, vista previa activa, formularios conservados, luces propias y vista móvil.')
