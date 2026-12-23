"""Recorded deep-space vectors. All fixture values are synthetic."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import tempfile

APP = Path(__file__).resolve().parents[1] / 'index.html'
with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page = browser.new_page(accept_downloads=True)
    errors = []
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.set_content(APP.read_text())
    page.locator('#project').set_input_files(APP.parent/'examples/mctl-deep-space.json')
    page.wait_for_function("parts[0]?.mctl?.mode==='deep'")
    page.evaluate('''()=>{let n=Date.now()/1000,A=DEEP_AU_KM;setMctl(validateMctl({state:{received:Date.now(),origin:'bridge',rows:[
      ['voyager-1','HORIZONS',n-3,'GCRF',3*A,4*A,0,3,4,0,'PRED'],
      ['voyager-1','HORIZONS',n-2,'GCRF',6*A,8*A,0,3,4,0,'PRED'],
      ['voyager-1','OTHER',n-1,'ITRF',0,A,0,0,0,0,'EST'],
      ['voyager-2','HORIZONS',n-300,'GCRF',0,0,20*A,null,null,null,'PRED'],
      ['new-horizons','HORIZONS',n-2,'GCRF',7000,0,0,0,7,0,'PRED']]}}))}''')
    q = 'parts[0].mctl'
    tracks = page.evaluate(f'deepTracks({q}).map(t=>[t.id,t.status,t.last?.au??null,t.last?.speed??null,t.row?.[3]??null])')
    assert tracks == [['voyager-1','RECENT',10,5,'GCRF'],['voyager-2','STALE',20,None,'GCRF'],['new-horizons','NO DATA',None,None,'GCRF']],tracks
    assert page.evaluate(f'deepScale(deepTracks({q}))') == 20
    light = page.evaluate(f'deepTracks({q})[0].last.lightSeconds')
    assert abs(light - 1495978707/299792.458)<1e-8
    assert page.evaluate("deepPoint(['x','s',1,'GCRF',null,1000000,0,0,0,0,'PRED'])===null")
    assert page.evaluate("deepPoint(['x','s',1,'ITRF',1000000,0,0,0,0,0,'PRED'])===null")
    assert page.evaluate(f"deepTracks({{...{q},source:'OTHER'}}).every(t=>!t.last)")
    page.wait_for_timeout(200)
    with page.expect_download() as dl: page.click('#portable')
    dest=Path(tmp)/'display.html'; dl.value.save_as(dest)
    other=browser.new_page(); other.on('pageerror',lambda e:errors.append(str(e)));other.set_content(dest.read_text())
    other.wait_for_function('mctlData.state?.rows.length===5')
    assert other.evaluate('parts[0].mctl.mode')=='deep'
    assert other.evaluate('deepTracks(parts[0].mctl)[0].last.au')==10
    assert not other.is_checked('#mctlAuto')
    # A v0.13 project still opens with its original modes and roster.
    page.locator('#project').set_input_files(APP.parent/'examples/mctl-fleet.json')
    page.wait_for_function("parts[0]?.mctl?.mode==='contacts'")
    assert page.evaluate('parts[0].mctl.roster.length')==3
    assert not errors,errors
    browser.close()
print('Passed: deep-space frame isolation, source filtering, units, light time, missing/stale states, portable export and v0.13 compatibility.')
