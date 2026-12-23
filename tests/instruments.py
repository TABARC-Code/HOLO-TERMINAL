"""Round-trip the new instruments, including a deliberately broken system."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import tempfile

APP=Path(__file__).resolve().parents[1]/'index.html'
with sync_playwright() as pw, tempfile.TemporaryDirectory() as td:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page(accept_downloads=True); errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(APP.read_text());page.select_option('#layout','compose')
    page.select_option('#font','matrix');page.select_option('#screenLettering','matrix')
    page.select_option('#kind','digits');page.click('#add');page.select_option('#partFont','matrix')
    for mode in ['counter','signal','clock','fixed']:
        page.select_option('#digitMode',mode);page.wait_for_timeout(80)
        assert page.evaluate('parts[selected].instrument.mode')==mode
    page.locator('#digitValue').fill('-42.6');page.locator('#digitValue').press('Tab')
    page.locator('#digitDim').fill('15')
    assert page.evaluate('parts[selected].instrument.value')=='-42.6'
    assert page.evaluate("readoutValue({mode:'clock'},0,new Date('2026-12-15T01:23:45Z'))")=='01:23:45'
    page.select_option('#kind','system');page.click('#add');page.locator('#systemCount').fill('8')
    page.locator('#systemSeed').fill('12345');page.locator('#systemSeed').press('Tab')
    page.locator('#systemSpeed').fill('0');page.uncheck('#systemNames');page.uncheck('#systemStars')
    assert page.evaluate('parts[selected].system')==dict(count=8,seed=12345,speed=0,names=False,stars=False)
    assert page.evaluate('seeded(12345)()===seeded(12345)()')
    page.click('#copyScreen');page.select_option('#part','4');page.locator('#systemCount').fill('2')
    assert page.evaluate('screens[0].parts[4].system.count===8 && screens[1].parts[4].system.count===2')
    with page.expect_download() as d: page.click('#portable')
    path=Path(td)/'display.html';d.value.save_as(path)
    other=browser.new_page();other.on('pageerror',lambda e:errors.append(str(e)));other.set_content(path.read_text());other.wait_for_function('screens.length===2')
    assert other.evaluate('screens[0].parts[3].instrument.value==="-42.6" && screens[1].parts[4].system.count===2 && screens[0].style.font==="matrix"')
    assert other.evaluate('''async()=>{let s=JSON.parse(JSON.stringify(state()));s.screens[0].parts[4].system.count=99;try{await apply(s);return false}catch(e){return screens[0].parts[4].system.count===8}}''')
    legacy=other.evaluate("""()=>{let s=JSON.parse(JSON.stringify(state()));s.version=7;s.font='vector';for(let screen of s.screens){screen.style.font='vector';screen.parts=screen.parts.filter(p=>!['digits','system'].includes(p.kind));for(let p of screen.parts){delete p.instrument;delete p.system;p.font='vector'}}s.parts=s.screens.find(o=>o.id===s.activeScreen).parts;return s}""")
    other.evaluate('(s)=>apply(s)',legacy)
    assert other.evaluate('screens.length===2 && screens[0].parts.length===3')
    assert not errors,errors
    browser.close();print('Passed: matrix, four digit modes, UTC, system seed and settings, duplication, portable playback, invalid settings.')
