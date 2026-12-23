"""Synthetic recorder rows, including a stale and missing contact."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import tempfile
APP=Path(__file__).resolve().parents[1]/'index.html'
with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page(accept_downloads=True);errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(APP.read_text())
    page.select_option('#layout','compose');page.select_option('#kind','mctl');page.click('#add');page.select_option('#mctlMode','contacts')
    page.fill('#mctlRoster','iss | Transport 01\nhubble | Survey 02\nmissing')
    page.evaluate('''()=>{let n=Date.now()/1000;setMctl(validateMctl({state:{received:Date.now(),origin:'bridge',rows:[['iss','OEM',n-1,'GCRF',7000,0,0,0,7,0,'PRED'],['hubble','GP',n-300,'ITRF',0,7000,0,0,7,0,'TLE']]}}));parts[selected].w=850;parts[selected].h=600}''')
    assert page.evaluate('rosterTracks(parts[selected].mctl).map(t=>[t.id,t.status,t.row?.[3]||null])')==[['iss','RECENT','GCRF'],['hubble','STALE','ITRF'],['missing','NO DATA',None]]
    page.fill('#mctlRoster','iss\niss');assert page.evaluate('parts[selected].mctl.roster.length')==3
    assert 'duplicate' in page.locator('#mctlRosterStatus').inner_text()
    page.fill('#mctlRoster','iss | Transport 01\nhubble | Survey 02\nmissing');page.select_option('#mctlMode','ground')
    page.fill('#mctlSource','OEM');assert page.evaluate('rosterTracks(parts[selected].mctl).filter(t=>t.last).length')==1
    page.fill('#mctlSource','');page.fill('#eventMessage','Contact illumination lost');page.check('#cycle');page.check('#eventAuto')
    page.evaluate('''()=>{let n=Date.now()/1000;receiveEvents([],n);receiveEvents([[n,'iss','EclipseEntry','untrusted payload']],n)}''')
    assert page.evaluate('eventActive.message')=='Contact illumination lost'
    with page.expect_download() as d:page.click('#portable')
    dest=Path(tmp)/'display.html';d.value.save_as(dest)
    other=browser.new_page();other.on('pageerror',lambda e:errors.append(str(e)));other.set_content(dest.read_text());other.wait_for_function('mctlData.state?.rows.length===2')
    assert other.evaluate("parts.find(p=>p.kind==='mctl').mctl.roster[1].alias")=='Survey 02'
    assert other.evaluate('eventRule().message')=='Contact illumination lost' and not other.is_checked('#eventAuto')
    assert other.evaluate('eventActive===null')
    assert page.evaluate('''async()=>{let s=JSON.parse(JSON.stringify(state()));s.screens[0].parts.find(p=>p.kind==='mctl').mctl.roster=[{id:'iss',alias:''},{id:'iss',alias:''}];try{await apply(s);return false}catch{return true}}''')
    assert page.evaluate('''async()=>{let s=JSON.parse(JSON.stringify(state()));s.eventRule.message='x'.repeat(49);try{await apply(s);return false}catch{return true}}''')
    assert not errors,errors
    browser.close()
print('Passed: roster, provenance, stale and missing contacts, source filter, invalid settings, event message, portable export and disarmed playback.')
