"""Optional offline generator build and moon map round-trip, using a fixture generator."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json, tempfile, base64, io, sys
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from build_solarify import build
s=json.loads((ROOT/'examples/fictional-moons-test.json').read_text())
bodies=[dict(b,isStar=b['star'],moons=[m['id'] for m in s['moonOrbits'] if m['parent']==b['id']]) for b in s['bodies']]
for m in s['moonOrbits']:
    bodies.append(dict(m,isMoon=True,moon={'aKm':m['aKm'],'phase0':m['phase0']}))
fixture={**s,'star':{'label':s['star']},'bodies':bodies}
moon=s['moonOrbits'][0]['id']; parent=s['moonOrbits'][0]['parent']
buf=io.BytesIO();Image.new('RGB',(32,16),(30,100,200)).save(buf,format='PNG');data='data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode()
project={'app':'solarify','version':1,'mode':'custom','link':'fixture','maps':[{'id':moon,'data':data}]}
with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
    tmp=Path(tmp); repo=tmp/'solarify';(repo/'src').mkdir(parents=True);(repo/'LICENSE').write_text((ROOT/'vendor/solarify/LICENSE').read_text());(repo/'src/tables.js').write_text('window.SolarifyTables={fixture:true};');(repo/'src/system.js').write_text('window.SolarifySystem={decodeCfg:function(link){return link==="fixture"?{}:null},generate:function(){return '+json.dumps(fixture)+'}};');out=build(repo,tmp/'offline.html');assert 'SHA256:' in out.read_text() and 'MIT License' in out.read_text()
    try: build(repo,out);raise AssertionError('overwrite allowed')
    except FileExistsError:pass
    (repo/'src/tables.js').write_text('</script>')
    try: build(repo,tmp/'unsafe.html');raise AssertionError('unsafe delimiter allowed')
    except ValueError:pass
    f=tmp/'native.json';f.write_text(json.dumps(project));browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=browser.new_page(accept_downloads=True,viewport={'width':1440,'height':1000});page.set_default_timeout(10000);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(out.read_text());page.select_option('#layout','compose');page.select_option('#kind','fiction');page.click('#add');page.locator('#fictionFile').set_input_files(f);page.wait_for_function('parts[selected].fiction.maps.length===1');page.select_option('#fictionView','surface');page.select_option('#fictionBody',moon);assert page.evaluate('parts[selected].fiction.maps[0].id')==moon
    assert page.evaluate('refs().has(parts[selected].fiction.maps[0].assetId)')
    page.select_option('#fictionView','moons');assert page.evaluate('parts[selected].fiction.body')==parent
    page.select_option('#fictionView','surface');page.select_option('#fictionBody',moon);page.evaluate('''()=>{let p=parts[selected];parts[selected]=validatePart({...p,x:55,y:150,w:1090,h:490})}''');page.wait_for_timeout(150)
    with page.expect_download() as d:page.click('#portable')
    portable=tmp/'portable.html';d.value.save_as(portable);other=browser.new_page();other.on('pageerror',lambda e:errors.append(str(e)));other.set_content(portable.read_text());other.wait_for_function('parts.some(p=>p.fiction?.maps.length===1)');assert other.evaluate('parts.find(p=>p.fiction?.maps.length).fiction.body')==moon;assert other.evaluate('typeof window.SolarifySystem.generate')=='function';other.close()
    bad=tmp/'bad.json';bad.write_text(json.dumps({**project,'maps':[{'id':moon,'data':'https://example.com/map.png'}]}));page.locator('#fictionFile').set_input_files(bad);page.wait_for_function("$('status').textContent.includes('Invalid or duplicate')");assert page.evaluate('parts[selected].fiction.body')==moon
    plain=browser.new_page();plain.set_content((ROOT/'index.html').read_text());plain.select_option('#layout','compose');plain.select_option('#kind','fiction');plain.click('#add');plain.locator('#fictionFile').set_input_files(f);plain.wait_for_function("$('status').textContent.includes('optional offline build')");assert plain.evaluate('parts[selected].fiction.snapshot===null');plain.close();browser.close();assert not errors,errors
print('PASS: trusted-source offline build, native project import, moon map, portable round-trip, fallback and rejection (fixture generator).')
