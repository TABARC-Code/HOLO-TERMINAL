"""Check shared assets survive switching, copying and removing screens."""
from pathlib import Path
from playwright.sync_api import sync_playwright

APP = Path(__file__).resolve().parents[1] / 'index.html'
# Small PNG created with the standard library.
import struct, zlib

def chunk(tag, data):
    return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data)&0xffffffff)
png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',1,1,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b'\x00\xff\x00\x00'))+chunk(b'IEND',b'')
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(APP.read_text());page.select_option('#layout','compose');page.select_option('#kind','graphic');page.click('#add')
    page.locator('#partGraphic').set_input_files({'name':'test.png','mimeType':'image/png','buffer':png});page.wait_for_function('assets.size===1')
    page.click('#copyScreen');page.select_option('#part','3');page.click('#clearAsset');assert page.evaluate('assets.size===1 && screens[0].parts[3].graphicId!==null && screens[1].parts[3].graphicId===null')
    page.click('#newScreen');assert page.evaluate('screens.length===3 && parts.length===0');page.click('#deleteScreen');assert page.evaluate('screens.length===2 && assets.size===1')
    saved=page.evaluate('state()');other=browser.new_page();other.on('pageerror',lambda e:errors.append(str(e)));other.set_content(APP.read_text());other.evaluate('(s)=>apply(s)',saved);assert other.evaluate('assets.size===1 && screens.length===2')
    other.select_option('#layout','compose');other.select_option('#screenPick','s1');other.click('#deleteScreen');assert other.evaluate('assets.size===0 && screens.length===1')
    assert not errors,errors
    browser.close()
    print('Passed: inactive screen assets, duplicate isolation, empty screen, round-trip, final reference cleanup.')
