"""Solarify orbital port, recorded MCTL overlays and standalone export."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import tempfile, json
APP=Path(__file__).resolve().parents[1]/'index.html'
with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page(accept_downloads=True)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(APP.read_text());page.select_option('#layout','compose')
    page.select_option('#kind','solar');page.click('#add')
    assert page.evaluate('parts[selected].kind')=='solar'
    assert page.evaluate('solarPlanets(Date.UTC(2025,0,4,13,28)).length')==8
    assert abs(page.evaluate("Math.hypot(...Object.values(solarPlanets(Date.UTC(2025,0,4,13,28))[2].pos))")-.9833)<.0006
    assert abs(page.evaluate("Math.hypot(...Object.values(solarPlanets(Date.UTC(2025,6,3,19,54))[2].pos))")-1.0167)<.0006
    assert page.evaluate('solarPlanets(Date.UTC(1700,0,1)).length===0 && solarPlanets(Date.UTC(2051,0,1)).length===0')
    assert page.evaluate('solarPlotPoint({x:1,y:0},100,4,"compressed")[0]')==50
    assert page.evaluate('solarPlotPoint({x:1,y:0},100,4,"linear")[0]')==25
    assert page.evaluate('''()=>{let t=Date.UTC(2025,0,1)/1000,e=solarPlanets(t*1000)[2].pos,p=solarProbePoint({t,pos:[DEEP_AU_KM,0,0]});return Math.abs(p.x-e.x-1)<1e-12&&Math.abs(p.y-e.y)<1e-12}''')
    assert page.evaluate('''()=>{let t=Date.UTC(2025,0,1)/1000,e=solarPlanets(t*1000)[2].pos,p=solarProbePoint({t,pos:[0,DEEP_AU_KM,0]});return Math.abs(p.y-e.y-Math.cos(23.4392911*Math.PI/180))<1e-12&&Math.abs(p.z-e.z+Math.sin(23.4392911*Math.PI/180))<1e-12}''')
    page.check('#solarProbes')
    page.evaluate('''()=>{let n=Date.now()/1000;setMctl(validateMctl({state:{received:Date.now(),origin:'bridge',rows:[['voyager-1','HORIZONS',n-1,'GCRF',10*DEEP_AU_KM,0,0,0,0,0,'PRED'],['voyager-2','HORIZONS',n-1,'ITRF',20*DEEP_AU_KM,0,0,0,0,0,'PRED']]}}))}''')
    assert page.evaluate('solarProbes(parts[selected].solar,Date.now()/1000).filter(t=>t.position).map(t=>t.id)')==['voyager-1']
    page.select_option('#solarEpoch','fixed');page.locator('#solarDate').fill('2000-01-01');page.select_option('#solarScale','linear')
    assert page.evaluate('solarProbes(parts[selected].solar,Date.now()/1000).length')==0
    assert page.evaluate('parts[selected].solar.date')=='2000-01-01'
    assert page.evaluate('''()=>{try{solarSettings({...parts[selected].solar,date:'2025-02-31'});return false}catch{return true}}''')
    with page.expect_download() as d: page.click('#portable')
    path=Path(tmp)/'portable.html';d.value.save_as(path)
    other=browser.new_page();other.on('pageerror',lambda e:errors.append(str(e)));other.set_content(path.read_text());other.wait_for_function("parts.some(p=>p.kind==='solar')")
    assert other.evaluate("parts.find(p=>p.kind==='solar').solar.date")=='2000-01-01'
    assert other.evaluate('solarPlanets(Date.UTC(2000,0,1)).length')==8
    page.locator('#project').set_input_files(APP.parent/'examples/mctl-deep-space.json');page.wait_for_function("parts[0]?.mctl?.mode==='deep'")
    assert not errors,errors
    browser.close()
print('Passed Solarify positions, valid dates, scaling, GCRF conversion, frame rejection, fixed epoch isolation, portable export and v0.14 loading.')
