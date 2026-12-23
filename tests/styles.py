"""Screen overrides and symbols, including assets that aren't on the current screen."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import struct, zlib

def png(rgb):
    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag+data)&0xffffffff)
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',1,1,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b'\x00'+bytes(rgb)))+chunk(b'IEND',b'')

app = (Path(__file__).resolve().parents[1]/'index.html').read_text()
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page(accept_downloads=True); errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(app);page.select_option('#layout','compose')
    page.select_option('#screenTheme','red');page.select_option('#screenLettering','mono')
    page.locator('#screenDesignation').fill('PLANET ONE');page.locator('#screenDesignation').press('Tab')
    page.locator('#screenMapFile').set_input_files({'name':'red.png','mimeType':'image/png','buffer':png([255,0,0])})
    page.wait_for_function('assets.size===1 && renderMap!==null && renderLettering==="mono"')
    page.select_option('#kind','symbol');page.click('#add')
    for symbol in ['beacon','dock','power','hazard','relay','insignia']:
        page.select_option('#partSymbol',symbol);page.wait_for_timeout(60)
        assert page.evaluate('parts[selected].symbol')==symbol
    page.check('#partRotate');page.click('#copyScreen')
    assert page.evaluate('screens[1].style.mapId===screens[0].style.mapId && screens[1].parts[3].rotate')
    page.select_option('#screenTheme','green');page.select_option('#screenLettering','vector')
    page.locator('#screenMapFile').set_input_files({'name':'blue.png','mimeType':'image/png','buffer':png([0,0,255])})
    page.wait_for_function('assets.size===2 && renderMap===assets.get(screens[1].style.mapId).value')
    page.select_option('#screenPick','s1');page.wait_for_function('renderMap===assets.get(screens[0].style.mapId).value && renderLettering==="mono"')
    page.select_option('#screenMapMode','none');page.wait_for_function('renderMap===null && assets.size===1')
    page.locator('#sequence').fill('compose:s1 1\ncompose:s2 1');page.click('#applySequence');page.check('#cycle')
    page.wait_for_function('previousMode==="compose:s2" && renderMap===assets.get(screens[1].style.mapId).value', timeout=10000)
    saved=page.evaluate('JSON.parse(JSON.stringify(state()))')
    other=browser.new_page();other.on('pageerror',lambda e:errors.append(str(e)));other.set_content(app);other.evaluate('(s)=>apply(s)',saved)
    assert other.evaluate('screens[0].style.theme==="red" && screens[1].style.theme==="green" && screens[0].style.mapMode==="none" && assets.size===1 && screens[1].parts[3].symbol==="insignia"')
    with page.expect_download() as d: page.click('#portable')
    portable=browser.new_page();portable.on('pageerror',lambda e:errors.append(str(e)));portable.set_content(Path(d.value.path()).read_text());portable.wait_for_function('document.body.classList.contains("kiosk") && assets.size===1 && screens.length===2')
    assert portable.evaluate('screens[1].style.theme==="green"')
    # Missing map reference must fail before changing anything.
    assert other.evaluate('''async()=>{let s=JSON.parse(JSON.stringify(state()));s.screens[1].style.mapId='amissing';try{await apply(s);return false}catch(e){return assets.size===1 && screens[1].style.mapId!=='amissing'}}''')
    # A real v5-shaped project has no style or technical-symbol fields.
    legacy=other.evaluate('''()=>{let s=JSON.parse(JSON.stringify(state()));s.version=5;s.assets=[];s.screens.forEach(o=>{delete o.style;o.parts=o.parts.filter(p=>p.kind!=='symbol')});s.parts=s.screens[0].parts;return s}''')
    other.evaluate('(s)=>apply(s)',legacy)
    assert other.evaluate('screens.every(s=>s.style.mapMode==="inherit" && s.style.theme==="") && assets.size===0')
    assert not errors,errors
    browser.close()
    print('Passed: six symbols, rotation, independent screen style and maps, duplicate, cleanup, sequence, portable export, invalid reference, v5 migration.')
