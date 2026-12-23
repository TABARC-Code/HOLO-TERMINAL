"""Fictional system transfer, editor, playback and invalid imports."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json, tempfile, subprocess
ROOT=Path(__file__).resolve().parents[1]
# This is an invented test system, not an output verified against Solarify itself.
S={'app':'holo-solarify-system','version':1,'name':'TEST SECTOR','link':'fixture-only','epochJd':2451545,'star':'Test star','ageGyr':4.5,'hz':{'inner':.9,'outer':1.5,'rough':False},'belts':[{'a':2,'halfWidth':.1}],'notes':[], 'bodies':[{'id':'sun','name':'TEST STAR','kind':'Star','star':True,'el':None,'radiusKm':695700,'moons':0},{'id':'b','name':'TEST WORLD','kind':'Planet','star':False,'el':{'a':[1,0],'e':[0,0],'I':[0,0],'L':[0,36000],'lp':[0,0],'ln':[0,0]},'radiusKm':6000,'periodDays':365.25,'gravity':.9,'surfaceK':280,'pressureAtm':1,'moons':1,'rings':True}]}
import base64, io
from PIL import Image
buf=io.BytesIO();Image.new('RGB',(32,16),(180,60,20)).save(buf,format='PNG')
MAP='data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode()
V2={**S,'version':2,'moonOrbits':[{'id':'bm1','parent':'b','name':'TEST MOON','radiusKm':500,'aKm':30000,'periodDays':10,'incl':0,'phase0':0}], 'maps':[{'id':'b','data':MAP}]}
with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
    tmp=Path(tmp); snapshot=tmp/'system.json';snapshot.write_text(json.dumps(S))
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=browser.new_page(accept_downloads=True,viewport={'width':1440,'height':1000});page.set_default_timeout(8000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text());page.select_option('#layout','compose');page.select_option('#kind','fiction');page.click('#add');page.locator('#fictionFile').set_input_files(snapshot);page.wait_for_function("parts[selected].fiction.snapshot?.name==='TEST SECTOR'")
    assert page.evaluate('fictionPositions(parts[selected].fiction.snapshot,0)[1].pos.x')==1
    assert abs(page.evaluate('fictionPositions(parts[selected].fiction.snapshot,365.25)[1].pos.y'))<1e-10
    page.locator('#fictionDays').fill('12');page.locator('#fictionDays').press('Tab');page.locator('#fictionSpeed').fill('0');page.locator('#fictionSpeed').press('Tab');page.select_option('#fictionBody','b');page.select_option('#fictionScale','linear');assert page.evaluate('parts[selected].fiction.days===12 && parts[selected].fiction.speed===0 && parts[selected].fiction.body==="b"')
    bad=tmp/'bad.json';bad.write_text(json.dumps({**S,'bodies':[S['bodies'][0],S['bodies'][0]]}));page.locator('#fictionFile').set_input_files(bad);page.wait_for_function("$('status').textContent.includes('Duplicate')");assert page.evaluate('parts[selected].fiction.snapshot.bodies.length')==2
    new=tmp/'v2.json';new.write_text(json.dumps(V2));page.locator('#fictionFile').set_input_files(new);page.wait_for_function('parts[selected].fiction.maps.length===1')
    assert page.evaluate('fictionMoonPositions(parts[selected].fiction.snapshot,"b",0)[0].pos.x')==30000
    assert abs(page.evaluate('fictionMoonPositions(parts[selected].fiction.snapshot,"b",2.5)[0].pos.y')-30000)<1e-8
    assert page.evaluate('refs().has(parts[selected].fiction.maps[0].assetId)')
    page.select_option('#fictionBody','b');page.select_option('#fictionView','moons');page.wait_for_timeout(150);page.select_option('#fictionView','surface');page.wait_for_timeout(150)
    invalid=tmp/'badmap.json';invalid.write_text(json.dumps({**V2,'maps':[{'id':'b','data':'https://example.com/map.png'}]}));page.locator('#fictionFile').set_input_files(invalid);page.wait_for_function("$('status').textContent.includes('Invalid embedded asset')");assert page.evaluate('parts[selected].fiction.maps.length')==1
    page.evaluate('''()=>{let p=parts[selected];parts[selected]=validatePart({...p,x:55,y:150,w:1090,h:490})}''')
    with page.expect_download() as d:page.click('#portable')
    portable=tmp/'portable.html';d.value.save_as(portable);other=browser.new_page();other.on('pageerror',lambda e:errors.append(str(e)));other.set_content(portable.read_text());other.wait_for_function("parts.some(p=>p.kind==='fiction'&&p.fiction.snapshot.name==='TEST SECTOR')");assert other.evaluate("parts.find(p=>p.kind==='fiction').fiction.body")=='b';assert other.evaluate("parts.find(p=>p.kind==='fiction').fiction.view==='surface' && assets.size===1");other.close()
    assert page.evaluate('''async()=>{let q=state();q.assets=[];try{await apply(q);return false}catch(e){return e.message.includes('Missing map asset')}}''')
    page.click('#copyScreen');page.select_option('#part',str(page.evaluate("parts.findIndex(p=>p.kind==='fiction')")));page.click('#fictionClear')
    assert page.evaluate('parts[selected].fiction.snapshot===null && assets.size===1')
    assert page.evaluate('screens[0].parts.some(p=>p.fiction?.snapshot?.name==="TEST SECTOR")')
    page.locator('#project').set_input_files(ROOT/'examples/solarify-navigation.json');page.wait_for_function("parts[0]?.kind==='solar'");assert not errors,errors;browser.close()
print('PASS: v1/v2 snapshots, moon positions, map validation and retention, editor, portable playback and v0.15 import.')
