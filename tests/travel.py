"""Stellar fields, geometric travel and restricted circular transfer estimates."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json, tempfile, copy
ROOT=Path(__file__).resolve().parents[1]
s=json.loads((ROOT/'examples/fictional-moons-test.json').read_text());s['version']=3
s['bodies'][0]['stellar']={'spectral':'G2V','temperatureK':5772,'luminositySun':1,'massSun':1,'lifetimeGyr':10}
b=copy.deepcopy(s['bodies'][1]);b.update(id='c',name='TEST MARS',moons=0);b['el']['a']=[1.524,0];b['el']['L']=[0,19140];s['bodies'].append(b)
with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
    tmp=Path(tmp);f=tmp/'system.json';f.write_text(json.dumps(s));browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=browser.new_page(accept_downloads=True,viewport={'width':1440,'height':1000});page.set_default_timeout(10000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content((ROOT/'index.html').read_text());page.select_option('#layout','compose');page.select_option('#kind','fiction');page.click('#add');page.locator('#fictionFile').set_input_files(f);page.wait_for_function('parts[selected].fiction.snapshot?.version===3');page.select_option('#fictionBody','sun');page.select_option('#fictionView','stellar');assert page.evaluate('parts[selected].fiction.snapshot.bodies[0].stellar.temperatureK')==5772
    page.select_option('#fictionBody','b');page.select_option('#fictionView','survey');assert page.evaluate('parts[selected].fiction.view')=='survey';assert abs(page.evaluate('fictionEscape({gravity:1,radiusKm:6378})')-11.185)<.02;assert page.evaluate('fictionEscape({gravity:null,radiusKm:6378})') is None;page.wait_for_timeout(150)
    page.select_option('#fictionBody','b');page.select_option('#fictionView','travel');page.select_option('#fictionDestination','c');r=page.evaluate('fictionTravel(parts[selected].fiction,0)');assert abs(r['distanceAU']-.524)<1e-9;assert abs(r['lightSeconds']-.524*499.004784)<1e-8;assert abs(r['transfer']['deltaV']-5.59)<.03;assert abs(r['transfer']['days']-259)<1.5
    assert page.evaluate('''()=>{let q=parts[selected].fiction;let s=JSON.parse(JSON.stringify(q.snapshot));s.bodies[0].stellar=null;return fictionTravel({...q,snapshot:validateFictionSnapshot(s)},0).transfer===null}''')
    assert page.evaluate('''()=>{let q=parts[selected].fiction;let s=JSON.parse(JSON.stringify(q.snapshot));s.bodies.push({...s.bodies[0],id:'sun2'});return fictionTravel({...q,snapshot:validateFictionSnapshot(s)},0).transfer===null}''')
    assert page.evaluate('''()=>{let q=parts[selected].fiction;try{fictionSettings({...q,destination:q.body});return false}catch(e){return true}}''')
    page.evaluate('''()=>{let p=parts[selected];parts[selected]=validatePart({...p,x:55,y:150,w:1090,h:490})}''');page.wait_for_timeout(200)
    with page.expect_download() as d:page.click('#portable')
    out=tmp/'portable.html';d.value.save_as(out);other=browser.new_page();other.on('pageerror',lambda e:errors.append(str(e)));other.set_content(out.read_text());other.wait_for_function("parts.some(p=>p.kind==='fiction'&&p.fiction.destination==='c')");assert other.evaluate("parts.find(p=>p.kind==='fiction').fiction.view")=='travel';other.close();page.select_option('#fictionBody','c');assert page.evaluate('parts[selected].fiction.destination')=='';assert not errors,errors;browser.close()
print('PASS: stellar fields, travel geometry, circular transfer estimate, missing mass, binary rejection, editor and portable playback.')
