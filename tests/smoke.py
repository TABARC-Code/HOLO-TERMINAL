"""Optional Chromium smoke test. The app itself doesn't need Python."""
from pathlib import Path
import json
import tempfile
import struct
from playwright.sync_api import sync_playwright

APP = Path(__file__).resolve().parents[1] / 'index.html'

with sync_playwright() as pw, tempfile.TemporaryDirectory() as td:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    page = browser.new_page(accept_downloads=True, viewport={'width':1440,'height':1000})
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.set_content(APP.read_text())
    page.wait_for_timeout(200)
    for mode in ['orbit','target','signal','sector','craft','station','terrain','compose']:
        page.select_option('#layout', mode)
        page.wait_for_timeout(80)
        assert page.evaluate('previousMode') == mode
    for kind in ['craft','station','terrain','reticle']:
        page.select_option('#kind', kind)
        page.click('#add')
        assert page.evaluate('parts[selected].kind') == kind
    for fmt, dims in [('classic',[1024,768]),('wide',[1920,1080]),('portrait',[1080,1920]),('native',[1200,750])]:
        page.select_option('#format',fmt)
        assert page.evaluate('[c.width,c.height]') == dims
    page.select_option('#format','portrait')
    page.locator('#trail').fill('74')
    page.check('#beam')
    page.wait_for_timeout(100)
    # Map a known logical point through both levels of scaling and drag it.
    before = page.evaluate('({...parts[selected]})')
    page.locator('#screen').scroll_into_view_if_needed()
    xy = page.evaluate('''() => {let b=c.getBoundingClientRect(),v=viewport(),s=Math.min(b.width/c.width,b.height/c.height),p=parts[selected];return [b.left+(b.width-c.width*s)/2+(v.a+(p.x+p.w/2)*v.scale)*s,b.top+(b.height-c.height*s)/2+(v.b+(p.y+p.h/2)*v.scale)*s, 20*v.scale*s]}''')
    page.mouse.move(xy[0],xy[1]); page.mouse.down();page.mouse.move(xy[0]+xy[2],xy[1],steps=4);page.mouse.up()
    assert abs(page.evaluate('parts[selected].x')-before['x']-20)<3
    with page.expect_download() as d: page.click('#save')
    saved = Path(td)/'saved.json';d.value.save_as(saved)
    state = json.loads(saved.read_text());assert state['version']==26 and state['format']=='portrait' and state['beam'] and state['trail']=='74'
    with page.expect_download() as d: page.click('#png')
    png=Path(td)/'frame.png';d.value.save_as(png)
    assert struct.unpack('>II',png.read_bytes()[16:24])==(1080,1920)
    page.select_option('#format','wide');page.locator('#project').set_input_files(saved);page.wait_for_timeout(100)
    assert page.evaluate('[c.width,c.height,parts.length]')==[1080,1920,7]
    page.locator('#sequence').fill('craft 1\nstation 1\nterrain 1');page.click('#applySequence')
    assert page.evaluate('[sequenceMode(0),sequenceMode(1.1),sequenceMode(2.1),sequenceMode(3.1)]')==['craft','station','terrain','craft']
    page.click('#copyScreen')
    assert page.evaluate('screens.length===2 && parts.length===7 && activeScreen==="s2"')
    page.locator('#screenName').fill('SECOND SCREEN');page.locator('#screenName').press('Tab')
    page.click('#remove');assert page.evaluate('screens[0].parts.length===7 && screens[1].parts.length===6')
    page.select_option('#screenPick','s1')
    page.locator('#sequence').fill('compose:s1 4\ncompose:s2 4');page.click('#applySequence')
    page.select_option('#transition','fade');page.check('#interrupt');page.locator('#interruptEvery').fill('5');page.locator('#interruptDuration').fill('2')
    assert page.evaluate('[playbackAt(0).mode,playbackAt(4.5).mode,playbackAt(5.5).mode,playbackAt(7.2).mode,playbackAt(10.1).mode]')==['compose:s1','compose:s2','alert','compose:s2','compose:s1']
    page.select_option('#screenPick','s2');page.click('#deleteScreen');assert page.evaluate('screens.length')==2
    page.select_option('#screenPick','s1')
    page.check('#cycle')
    with page.expect_download() as d: page.click('#portable')
    portable=Path(td)/'portable.html';d.value.save_as(portable)
    other=browser.new_page();other.on('pageerror',lambda e:errors.append(str(e)));other.set_content(portable.read_text());other.wait_for_timeout(300)
    assert other.evaluate('document.body.classList.contains("kiosk") && c.width===1080 && parts.length===7 && $("beam").checked && screens.length===2 && screens[1].name==="SECOND SCREEN" && $("interrupt").checked && $("transition").value==="fade"')
    # Old projects don't inherit a new screen format or persistence setting.
    for ver in [1,2,3,4]:
        old={'version':ver,'layout':'orbit','theme':'ice','name':'OLD','font':'vector','speed':'.45','glow':'3','scan':True,'cycle':False}
        if ver>=2: old['parts']=[{'kind':'planet','x':60,'y':160,'w':650,'h':450}]
        if ver>=3: old.update(assets=[],sequence=[{'mode':'orbit','seconds':15}],mapId=None,fontId=None)
        page.evaluate('(s)=>apply(s)',old)
        assert page.evaluate('[c.width,c.height,$("trail").value,$("beam").checked]')==[1200,750,'0',False]
    # Failed import must leave the active project alone.
    page.evaluate('''async()=>{let s=state();s.screens[0].id='bad';try{await apply(s)}catch(e){return}throw Error('Accepted invalid screen')}''')
    assert page.evaluate('screens.length===1 && activeScreen==="s1"')
    assert not errors,errors
    browser.close()
    print('Passed: eight modes, four components, formats, portrait dragging, v21 save/load, PNG dimensions, sequence, portable HTML, multiple screens, interruption timing, v1–v4 compatibility; no page errors.')
