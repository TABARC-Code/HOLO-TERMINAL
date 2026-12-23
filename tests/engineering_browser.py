"""Exercise actual editor controls and the engineering reel round-trip."""
from pathlib import Path
import json, tempfile
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw, tempfile.TemporaryDirectory() as td:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page(accept_downloads=True);errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text())
    page.select_option('#layout','compose')
    page.select_option('#kind','engineering');page.click('#add')
    page.select_option('#engView','thermal');page.select_option('#engScenario','cooling')
    page.locator('#engSeed').fill('1234');page.locator('#engSeed').press('Tab')
    page.locator('#engThrottle').fill('75');page.locator('#engThrottle').press('Tab')
    assert page.evaluate('parts[selected].engineering')==dict(view='thermal',scenario='cooling',seed=1234,throttle=75)
    page.click('#copyScreen');page.select_option('#part','3');page.select_option('#engView','power')
    assert page.evaluate("screens[0].parts[3].engineering.view==='thermal'&&screens[1].parts[3].engineering.view==='power'")
    with page.expect_download() as download:page.click('#portable')
    portable=Path(td)/'portable.html';download.value.save_as(portable)
    other=browser.new_page();other.on('pageerror',lambda e:errors.append(str(e)))
    other.set_content(portable.read_text());other.wait_for_function('screens.length===2')
    assert other.evaluate("screens[1].parts[3].engineering.seed===1234")
    reel=json.loads((ROOT/'examples/engineering-reel.json').read_text())
    other.evaluate('(p)=>apply(p)',reel)
    assert other.evaluate("screens.length===4&&screens[3].parts[0].engineering.scenario==='drive'")
    assert other.evaluate("""async()=>{let s=JSON.parse(JSON.stringify(state()));s.screens[0].parts[0].engineering.seed=-1;try{await apply(s);return false}catch(e){return screens[0].parts[0].engineering.seed===761}}""")
    cascade=json.loads((ROOT/'examples/cascade-reel.json').read_text())
    other.evaluate('(p)=>apply(p)',cascade)
    assert other.evaluate("screens.length===6&&screens[4].parts[0].engineering.view==='life'")
    assert other.evaluate("engineeringSample(screens[4].parts[0].engineering,65).life.power<100")
    other.wait_for_timeout(500)
    assert not errors,errors
    browser.close()
print('PASS: engineering editor, screen copy, portable export, reel loading and invalid settings retention.')
