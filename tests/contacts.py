"""Synthetic Earth-orbit states and new event records. No upstream spacecraft feed."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import tempfile
APP=Path(__file__).resolve().parents[1]/'index.html'
with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page(accept_downloads=True);errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(APP.read_text())
    assert page.evaluate("Math.abs(groundPoint(['iss','OEM',946728000,'ITRF',0,7000,0,0,0,0,'EST']).lon-Math.PI/2)<1e-9")
    assert page.evaluate("Math.abs(groundPoint(['iss','OEM',946728000,'GCRF',7000,0,0,0,0,0,'PRED']).lon-1.3882241)<1e-5")
    assert page.evaluate("groundPoint(['iss','OEM',946728000,'TEME',7000,0,0,0,0,0,'EST'])===null")
    assert page.evaluate("groundPoint(['voyager','OEM',946728000,'GCRF',1000000,0,0,0,0,0,'EST'])===null")
    assert page.evaluate("groundPoint(['iss','OEM',946728000,'ITRF',null,7000,0,0,0,0,'EST'])===null")
    page.select_option('#layout','compose');page.select_option('#kind','mctl');page.click('#add');page.select_option('#mctlMode','contacts');page.fill('#mctlSource','OEM');page.fill('#mctlAlias','TRANSPORT 01')
    page.evaluate("""()=>{let now=Date.now()/1000;setMctl(validateMctl({state:{received:Date.now(),origin:'bridge',rows:[['iss','OEM',now-2,'GCRF',7000,0,0,0,7,0,'PRED'],['iss','OEM',now-1,'GCRF',6990,10,0,0,7,0,'PRED'],['iss','GP',now,'ITRF',0,7000,0,0,7,0,'TLE']]}}));parts[selected].w=650;parts[selected].h=450;}""")
    assert page.evaluate("mapTrack(parts[selected].mctl).rows.length") == 2
    page.wait_for_timeout(200);page.select_option('#mctlMode','ground');page.wait_for_timeout(200)
    page.fill('#eventKind','EclipseEntry');page.fill('#eventVehicle','iss');page.fill('#eventDuration','2');page.check('#cycle');page.check('#eventAuto')
    page.evaluate("""()=>{let n=Date.now()/1000;window.testNow=n;receiveEvents([[n-1,'iss','EclipseEntry','{}']],n)}""")
    assert page.evaluate('eventActive===null')
    page.evaluate("receiveEvents([[testNow-1,'iss','EclipseEntry','{}'],[testNow,'other','EclipseEntry','{}']],testNow)")
    assert page.evaluate('eventActive===null')
    page.evaluate("receiveEvents([[testNow,'other','EclipseEntry','{}'],[testNow+.1,'iss','EclipseEntry','{}']],testNow+.1)")
    assert page.evaluate("eventActive.row[1]==='iss'")
    page.wait_for_timeout(150);assert page.evaluate("previousMode==='mctl-alert'")
    start=page.evaluate('sequenceStart');page.wait_for_timeout(300);assert page.evaluate('sequenceStart')>start
    page.wait_for_function('eventActive===null',timeout=10000)
    page.evaluate("receiveEvents([[testNow+.1,'iss','EclipseEntry','{}']],testNow+2)")
    assert page.evaluate('eventActive===null')
    page.evaluate("receiveEvents([[testNow+.2,'iss','EclipseEntry','{}']],testNow+2)")
    assert page.evaluate('eventActive===null') # cooldown
    with page.expect_download() as d:page.click('#portable')
    dest=Path(tmp)/'display.html';d.value.save_as(dest)
    other=browser.new_page();other.on('pageerror',lambda e:errors.append(str(e)));other.set_content(dest.read_text());other.wait_for_function('mctlData.state?.rows.length===3')
    assert other.evaluate("parts.find(p=>p.kind==='mctl').mctl.mode")=='ground'
    assert other.evaluate("eventRule().kind")=='EclipseEntry' and not other.is_checked('#eventAuto')
    assert other.evaluate('eventActive===null')
    # Invalid rules must leave the current project intact.
    assert page.evaluate("""async()=>{let s=JSON.parse(JSON.stringify(state()));s.eventRule.duration=100;try{await apply(s);return false}catch(e){return eventRule().duration===2}}""")
    page.evaluate("""async()=>{let s=JSON.parse(JSON.stringify(state()));s.version=11;delete s.eventRule;await apply(s)}""")
    assert not page.is_checked('#eventAuto') and page.evaluate('eventRule().kind')==''
    assert not errors,errors
    browser.close()
print('Passed: frame conversion, unsupported and deep-space states, source grouping, ground/contact modes, new event filtering, baseline, deduplication, cooldown, reel resumption, offline export and v11 migration.')
