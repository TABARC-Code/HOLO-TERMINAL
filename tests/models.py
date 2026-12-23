"""Check custom hulls, independent settings and portable graphics motion."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json, tempfile, base64

APP=Path(__file__).resolve().parents[1]/'index.html'
mesh={'points':[[0,-1,0],[-.7,.7,.2],[.7,.7,.2],[0,.5,-.6]],'edges':[[0,1],[0,2],[0,3],[1,2],[1,3],[2,3]]}
with sync_playwright() as pw, tempfile.TemporaryDirectory() as td:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page(accept_downloads=True);errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(APP.read_text());page.select_option('#layout','compose')
    page.select_option('#kind','craft');page.click('#add')
    for preset in ['shuttle','freighter','fighter']:
        page.select_option('#modelPreset',preset)
        assert page.evaluate('parts[selected].model.preset')==preset
    page.locator('#modelSpeed').fill('0');page.locator('#modelTilt').fill('-45');page.check('#modelTrace')
    page.locator('#modelFile').set_input_files({'name':'hull.json','mimeType':'application/json','buffer':json.dumps(mesh).encode()})
    page.wait_for_function('parts[selected].model.preset==="custom"')
    assert page.evaluate('parts[selected].model')=={'preset':'custom','speed':0,'tilt':-45,'trace':True,'mesh':mesh}
    bad={**mesh,'edges':[[0,99]]}
    page.locator('#modelFile').set_input_files({'name':'bad.json','mimeType':'application/json','buffer':json.dumps(bad).encode()})
    page.wait_for_function('$("status").textContent.includes("Invalid mesh edge")')
    assert page.evaluate('parts[selected].model.mesh.edges.length')==6
    page.select_option('#kind','graphic');page.click('#add')
    png=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aZ1sAAAAASUVORK5CYII=')
    page.locator('#partGraphic').set_input_files({'name':'mark.png','mimeType':'image/png','buffer':png})
    page.wait_for_function('!!parts[selected].graphicId')
    for mode in ['spin','pulse','reveal']:
        page.select_option('#graphicAnimation',mode);page.wait_for_timeout(100)
        assert page.evaluate('parts[selected].graphicMotion.mode')==mode
    page.locator('#graphicSpeed').fill('1.5')
    page.click('#copyScreen')
    assert page.evaluate('screens[0].parts[3].model.mesh !== screens[1].parts[3].model.mesh')
    page.select_option('#part','3');page.select_option('#modelPreset','shuttle')
    assert page.evaluate('screens[0].parts[3].model.preset==="custom" && screens[1].parts[3].model.preset==="shuttle"')
    with page.expect_download() as d: page.click('#portable')
    path=Path(td)/'portable.html';d.value.save_as(path)
    other=browser.new_page();other.on('pageerror',lambda e:errors.append(str(e)));other.set_content(path.read_text());other.wait_for_function('screens.length===2 && assets.size===1')
    assert other.evaluate('screens[0].parts[3].model.trace && screens[0].parts[4].graphicMotion.speed===1.5')
    legacy=other.evaluate('''()=>{let s=JSON.parse(JSON.stringify(state()));s.version=6;for(let p of [...s.parts,...s.screens.flatMap(o=>o.parts)]){delete p.model;delete p.graphicMotion}return s}''')
    other.evaluate('(s)=>apply(s)',legacy)
    assert other.evaluate('screens[0].parts[3].model.preset==="fighter" && screens[0].parts[4].graphicMotion.mode==="none"')
    assert not errors,errors
    browser.close()
    print('Passed: three hulls, custom mesh validation, tilt, stopped rotation, trace, graphic motion, duplicate isolation, portable export and v6 migration.')
