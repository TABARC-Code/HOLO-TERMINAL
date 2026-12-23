"""Synthetic MCTL exports. These aren't real spacecraft observations."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import tempfile

APP=Path(__file__).resolve().parents[1]/'index.html'
STATE='vehicle,source,t_utc,frame,rx,ry,rz,vx,vy,vz,quality\niss,OEM,1797280000,GCRF,7000,0,0,0,7.5,0,PRED\niss,GP,1797280001,GCRF,1,2,3,4,5,6,TLE\niss,OEM,1797280002,GCRF,6999,10,0,0,7.5,0,PRED\niss,OEM,1797280001,ITRF,9,9,9,1,2,3,EST\n'
TELEM='item_id,t_rx,value_real,value_text\r\nTEST,1797280000,12.5,\r\nTEST,1797280001,,"text, with ""quotes"""\r\n'
EVENTS='t_utc,vehicle,kind,payload\n1797280000,iss,TEST,"{\n""test"": true}"\n'
with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page(accept_downloads=True);errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(APP.read_text());page.select_option('#layout','compose');page.select_option('#kind','mctl');page.click('#add')
    for name,body in [('state',STATE),('telemetry',TELEM),('events',EVENTS)]:
        path=Path(tmp)/(name+'.csv');path.write_text(body);page.locator('#mctlFile').set_input_files(path)
        page.wait_for_function(f'!!mctlData.{name}')
    assert page.evaluate("mctlSeries({mode:'state',target:'iss',source:'OEM'}).map(r=>r[4])")==[7000,6999]
    assert page.evaluate("mctlSeries({mode:'state',target:'iss',source:'GP'})[0][10]")=='TLE'
    assert page.evaluate("mctlData.telemetry.rows[1][3]")=='text, with "quotes"'
    assert page.evaluate("mctlData.events.rows[0][3]")=='{\n"test": true}'
    page.fill('#mctlAlias','OUTPOST SEVEN');page.fill('#mctlSource','OEM')
    assert page.evaluate('parts[selected].mctl.alias')=='OUTPOST SEVEN'
    page.select_option('#mctlMode','telemetry');page.fill('#mctlTarget','TEST');page.wait_for_timeout(100)
    page.select_option('#mctlMode','events');page.fill('#mctlTarget','');page.wait_for_timeout(100)
    bad=Path(tmp)/'bad.csv';bad.write_text(STATE+'iss,OEM,notatime,GCRF,1,2,3,4,5,6,PRED\n');page.locator('#mctlFile').set_input_files(bad)
    page.wait_for_function("document.querySelector('#mctlStatus').textContent.includes('Import rejected')")
    assert page.evaluate('mctlData.state.rows.length')==4
    assert page.evaluate('''async()=>{let s=JSON.parse(JSON.stringify(state()));s.mctlData.state.rows[0][4]='bad';try{await apply(s);return false}catch(e){return mctlData.state.rows.length===4}}''')
    with page.expect_download() as d:page.click('#portable')
    dest=Path(tmp)/'display.html';d.value.save_as(dest)
    other=browser.new_page();other.on('pageerror',lambda e:errors.append(str(e)));requests=[]
    other.route('**/*',lambda route:(requests.append(route.request.url),route.abort()))
    other.set_content(dest.read_text());other.wait_for_function('mctlData.state?.rows.length===4');assert not requests,requests
    assert other.evaluate("parts.find(p=>p.kind==='mctl').mctl.alias")=='OUTPOST SEVEN'
    old=page.evaluate("()=>{let s=JSON.parse(JSON.stringify(state()));s.version=9;delete s.mctlData;s.screens.forEach(o=>o.parts=o.parts.filter(p=>p.kind!=='mctl'));s.parts=s.screens[0].parts;return s}")
    other.evaluate('(s)=>apply(s)',old);assert other.evaluate('Object.keys(mctlData).length===0')
    page.click('#mctlClear');assert page.evaluate('Object.keys(mctlData).length===0')
    assert not errors,errors
    browser.close();print('Passed: all three CSV formats, source/frame grouping, quoted/multiline fields, independent settings, invalid data retention, portable offline export, v9 migration.')
