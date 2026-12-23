"""Two independent windows, one UTC clock. No networking or peer messages."""
from pathlib import Path
import tempfile
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]
with sync_playwright() as pw, tempfile.TemporaryDirectory() as td:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    a = browser.new_page(accept_downloads=True); b = browser.new_page(); errors=[]; print("Browser ready",flush=True)
    for page in (a,b):
        page.set_default_timeout(10000)
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.set_content((ROOT/'index.html').read_text()); print('Page ready',flush=True)
        page.evaluate("sequence=parseSequence('orbit 4\\nsignal 4\\nterrain 4');$('interrupt').checked=true;$('interruptEvery').value=5;$('interruptDuration').value=2")
    q={'epoch':'2026-12-16T12:00:00Z','role':'reel','offset':0}
    for page in (a,b):
        page.evaluate('(q)=>startSync(q)',q)
    calc="(d)=>syncPlayback(syncSession,Date.parse(syncSession.epoch)+d)"
    for d,mode in [(-1,'orbit'),(4100,'signal'),(5500,'alert'),(7100,'signal'),(10500,'terrain')]:
        aa=a.evaluate(calc,d);bb=b.evaluate(calc,d)
        assert aa==bb and aa['playback']['mode']==mode,(d,aa,bb)
    b.evaluate('(q)=>startSync(q)',{**q,'offset':4})
    assert a.evaluate(calc,0)['playback']['mode']=='orbit'
    assert b.evaluate(calc,0)['playback']['mode']=='signal'
    assert a.evaluate(calc,4000)['time']==b.evaluate(calc,4000)['time']==4
    b.evaluate('(q)=>startSync(q)',{**q,'role':'compose:s1','offset':4})
    assert b.evaluate('syncPlayback(syncSession,Date.parse(syncSession.epoch)+9000).playback.mode')=='compose:s1'
    assert b.evaluate('syncSession.offset===0 && $("eventAuto").disabled && !$("eventAuto").checked')
    assert b.evaluate('''()=>{for(let q of [{epoch:'2026-02-30T00:00:00Z',role:'reel',offset:0},{epoch:'2026-12-16T12:00:00Z',role:'compose:s999',offset:0},{epoch:'2026-12-16T12:00:00Z',role:'reel',offset:-1}]){try{validateSync(q);return false}catch(e){}}return true}''')
    print('Clock checks passed',flush=True)
    # Project state is deliberately independent of the monitor's role.
    assert a.evaluate('!Object.hasOwn(state(),"syncLaunch")')
    with a.expect_download() as d: a.evaluate('$("syncExport").click()')
    path=Path(td)/'monitor.html';d.value.save_as(path)
    c=browser.new_page();c.on('pageerror',lambda e:errors.append(str(e)));c.set_content(path.read_text());c.wait_for_function('syncSession!==null');assert c.evaluate('syncSession')==a.evaluate('syncSession');assert c.evaluate('document.body.classList.contains("kiosk")')
    print('Monitor export passed',flush=True)
    with a.expect_download() as d: a.evaluate('$("portable").click()')
    path=Path(td)/'ordinary.html';d.value.save_as(path);c.close();c=browser.new_page();c.on('pageerror',lambda e:errors.append(str(e)));c.set_content(path.read_text());c.wait_for_function('document.body.classList.contains("kiosk")');assert c.evaluate('syncSession===null && !$("syncStart").disabled && !$("eventAuto").disabled && $("syncExport").disabled')
    b.evaluate('async()=>{let p=state();await apply(p)}');assert b.evaluate('syncSession===null && !$("eventAuto").disabled')
    a.evaluate('$("interruptEvery").dispatchEvent(new Event("change"))');assert a.evaluate('syncSession===null')
    assert not errors,errors
    browser.close()
print('PASS: shared UTC, future start, fixed screen, phase offsets, periodic interruption, validation, explicit monitor export, ordinary portable export and reset.')
