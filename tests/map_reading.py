"""Mercator, latitude span and polar caps: the sums, the controls and the round trip."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import base64, io, json, math, tempfile
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]

def merc(lat):
    return math.log(math.tan(math.pi/4 + math.radians(lat)/2))

with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
    # A square Mercator sheet: grey, a red line at 60 north, green along the top, blue along the bottom.
    span = math.degrees(2*math.atan(math.exp(math.pi)) - math.pi/2)
    img = Image.new('RGB', (1024, 1024), (80, 80, 80))
    line = round((merc(span) - merc(60)) / (2*merc(span)) * 1024)
    img.paste((255, 0, 0), (0, line-3, 1024, line+4))
    img.paste((0, 255, 0), (0, 0, 1024, 70))
    img.paste((0, 0, 255), (0, 954, 1024, 1024))
    source = Path(tmp)/'mercator.png'
    img.save(source)

    browser = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    page = browser.new_page(accept_downloads=True)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text())
    run = page.evaluate
    assert not page.is_visible('#sheetControls')
    page.set_input_files('#texture', str(source))
    page.wait_for_function('map!==null')
    assert page.is_visible('#sheetControls')
    assert run('assets.get(mapId).value===assets.get(mapId).image'), 'an untouched map must stay untouched'

    def pixel(lat):
        return run('lat=>Array.from(map.getContext("2d").getImageData(900,Math.min(1023,Math.floor((90-lat)/180*1024)),1,1).data.slice(0,3))', lat)

    page.select_option('#sheetProjection', 'merc')
    assert abs(run('assets.get(mapId).sheet.span') - round(span, 1)) < 1e-9
    r, g, b = pixel(60)
    assert r > 200 and g < 60 and b < 60, (r, g, b)
    assert pixel(0) == [80, 80, 80]
    # Average caps take the colour of the top and bottom edges.
    assert pixel(89.5) == [0, 255, 0] and pixel(-89.5) == [0, 0, 255]

    run('()=>{let s=$("sheetSpan");s.value=40;s.dispatchEvent(new Event("change"))}')
    page.select_option('#sheetCaps', 'custom')
    assert page.is_visible('#sheetNorth')
    run('()=>{for(let [id,v] of [["sheetNorth","#ff00ff"],["sheetSouth","#00ffff"]]){$(id).value=v;$(id).dispatchEvent(new Event("change"))}}')
    assert pixel(70) == [255, 0, 255] and pixel(-70) == [0, 255, 255]
    page.select_option('#sheetCaps', 'edge')
    assert pixel(70) == [0, 255, 0] and pixel(-70) == [0, 0, 255]
    page.click('#sheetIdeal')
    assert abs(run('assets.get(mapId).sheet.span') - round(span, 1)) < 1e-9

    saved = run('JSON.parse(JSON.stringify(state()))')
    assert saved['assets'][0]['sheet']['projection'] == 'merc'
    with page.expect_download() as download:
        page.click('#portable')
    dest = Path(tmp)/'display.html'
    download.value.save_as(dest)
    other = browser.new_page()
    other.on('pageerror', lambda e: errors.append(str(e)))
    other.set_content(dest.read_text())
    other.wait_for_function('map!==null')
    assert other.evaluate('assets.get(mapId).sheet.projection') == 'merc'

    for bad in [{'projection': 'polar'}, {'span': 5}, {'north': 'red'}, {'caps': 'stripes'}]:
        broken = json.loads(json.dumps(saved))
        broken['assets'][0]['sheet'].update(bad)
        assert run('async s=>{try{await apply(s);return false}catch{return true}}', broken), bad
    del saved['assets'][0]['sheet']
    run('async s=>{await apply(s)}', saved)
    assert run('assets.get(mapId).value===assets.get(mapId).image')
    page.click('#clearMap')
    assert not page.is_visible('#sheetControls')
    assert not errors, errors
    browser.close()
print('Passed: Mercator rows, latitude span, all three cap styles, save, export and bad settings.')
