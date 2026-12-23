"""Synthetic texture and feed fixtures. Don't mistake these for observations."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json, tempfile

APP=Path(__file__).resolve().parents[1]/'index.html'
rows=[{'time_tag':'2026-12-15T01:00:00','estimated_kp':2.33},{'time_tag':'2026-12-15T00:59:00','estimated_kp':1.67},{'time_tag':'2026-12-15T01:00:00','estimated_kp':3.0},{'time_tag':'bad','estimated_kp':9},{'time_tag':'2026-12-15T01:01:00','estimated_kp':None}]
with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page(accept_downloads=True); errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(APP.read_text());page.select_option('#layout','compose')
    assert page.evaluate('''()=>{let n=128,{u,v}=projectionTable(n);let i=64*n+64;return u[0]===-1 && Math.abs(u[i]-.5)<.005 && Math.abs(v[i]-.5)<.005 && v[10*n+64]<.25}''')
    assert page.evaluate('''()=>{let src=document.createElement('canvas');src.width=360;src.height=180;let g=src.getContext('2d');g.fillStyle='#ff0000';g.fillRect(0,0,90,180);g.fillStyle='#00ff00';g.fillRect(90,0,180,180);g.fillStyle='#0000ff';g.fillRect(270,0,90,180);let a=projectedGlobe(src,80,0),ctx=a.getContext('2d');let centre=Array.from(ctx.getImageData(64,64,1,1).data);let corner=ctx.getImageData(0,0,1,1).data[3];let same=a===projectedGlobe(src,80,0);let b=projectedGlobe(src,80,Math.PI);let flipped=Array.from(b.getContext('2d').getImageData(64,64,1,1).data);return same&&corner===0&&centre[1]===255&&flipped[1]===0&&flipped[3]===255}''')
    page.select_option('#kind','kp');page.click('#add');assert page.evaluate('parts[selected].kind')=='kp'
    p=Path(tmp)/'feed.json';p.write_text(json.dumps(rows));page.locator('#kpFile').set_input_files(p)
    page.wait_for_function('kpData?.points.length===2');assert page.evaluate('kpData.points.at(-1)[1]')==3
    assert page.evaluate("kpAge(Date.parse('2026-12-15T01:10:00Z'))")=='RECENT'
    assert page.evaluate("kpAge(Date.parse('2026-12-15T01:20:00Z'))")=='STALE'
    assert page.evaluate("kpAge(Date.parse('2026-12-15T00:55:00Z'))")=='FUTURE TIME'
    assert page.evaluate('kpData.origin')=='imported'
    page.route('https://services.swpc.noaa.gov/**',lambda route:route.fulfill(status=200,content_type='application/json',body=json.dumps(rows),headers={'access-control-allow-origin':'*'}))
    page.click('#kpFetch');page.wait_for_function("kpData?.origin==='fetched'")
    page.unroute_all();page.route('https://services.swpc.noaa.gov/**',lambda route:route.abort())
    page.click('#kpFetch');page.wait_for_function("document.querySelector('#kpStatus').textContent.includes('Refresh failed')")
    assert page.evaluate('kpData.points.at(-1)[1]')==3
    assert page.evaluate('''async()=>{let s=JSON.parse(JSON.stringify(state()));s.kpData.points[0][1]=99;try{await apply(s);return false}catch(e){return kpData.points.at(-1)[1]===3}}''')
    with page.expect_download() as d:page.click('#portable')
    dest=Path(tmp)/'display.html';d.value.save_as(dest)
    other=browser.new_page();other.on('pageerror',lambda e:errors.append(str(e)));requests=[]
    other.route('**/*',lambda route:(requests.append(route.request.url),route.abort()))
    other.set_content(dest.read_text());other.wait_for_function('kpData?.points.length===2');assert not other.locator('#kpAuto').is_checked()
    assert not requests,requests
    old=page.evaluate("()=>{let s=JSON.parse(JSON.stringify(state()));s.version=8;delete s.kpData;s.screens[0].parts=s.screens[0].parts.filter(p=>p.kind!=='kp');s.parts=s.screens[0].parts;return s}")
    other.evaluate('(s)=>apply(s)',old);assert other.evaluate('kpData===null')
    page.click('#kpClear');assert page.evaluate('kpData===null')
    assert not errors,errors
    browser.close();print('Passed: orthographic UV, texture sampling, cache, Kp normalisation, source and age, mocked refresh, failed fetch, invalid snapshot, offline export, v8 migration.')
