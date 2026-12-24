"""Sky plot geometry against cases you can work out on paper, then settings, drawing and export."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json, tempfile
ROOT = Path(__file__).resolve().parents[1]
with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    page = browser.new_page(accept_downloads=True)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text())
    run = page.evaluate

    def look(x, y, z, lat=0, lon=0, frame='ITRF', t=1000):
        return run('([r,a,b])=>lookAngles(groundPoint(r),a,b)', [['v','s',t,frame,x,y,z,0,0,0,'q'], lat, lon])

    R = 6378.137
    up = look(R+500, 0, 0)
    assert abs(up['el']-90) < 1e-6 and abs(up['range']-500) < 1e-6
    for xyz, az in [((R+100, 0, 900), 0), ((R+100, 900, 0), 90), ((R+100, 0, -900), 180), ((R+100, -900, 0), 270)]:
        got = look(*xyz)
        assert abs((got['az']-az+180) % 360-180) < 1e-6 and 0 < got['el'] < 10, (az, got)
    assert look(-(R+500), 0, 0)['el'] < -80
    # A polar observer sits on the short WGS84 axis.
    pole = look(0, 0, 6356.752314+400, lat=90)
    assert abs(pole['el']-90) < 1e-6 and abs(pole['range']-400) < 1e-3, pole
    # GCRF turns with the Earth, so half a sidereal day later the same vector is on the far side.
    assert look(R+500, 0, 0, frame='GCRF', t=1000)['el'] != look(R+500, 0, 0, frame='GCRF', t=44082)['el']

    page.select_option('#layout', 'compose'); page.select_option('#kind', 'mctl'); page.click('#add')
    page.select_option('#mctlMode', 'sweep')
    assert page.is_visible('#mctlLat') and page.is_visible('#mctlRoster')
    assert page.input_value('#mctlLat') == '51.48'
    page.fill('#mctlLat', '0'); page.fill('#mctlLon', '0'); page.fill('#mctlRoster', 'iss | Transport 01\nfar\nmissing')
    for bad in ['91', '']:
        page.fill('#mctlLat', bad)
        assert run('parts[selected].mctl.lat') == 0 and 'out of range' in page.locator('#mctlRosterStatus').inner_text()
    page.fill('#mctlLat', '0')
    run('''()=>{let n=Date.now()/1000,row=(id,t,x,y)=>[id,'OEM',t,'ITRF',x,y,0,0,7,0,'q'];
      setMctl(validateMctl({state:{received:Date.now(),origin:'bridge',rows:[row('iss',n-60,6800,500),row('iss',n-1,6878,0),row('far',n-400,-7000,0)]}}))}''')
    tracks = run('sweepTracks(parts[selected].mctl).map(t=>[t.id,t.status,t.look&&Math.round(t.look.el),t.looks.length])')
    assert tracks[0][:2] == ['iss', 'RECENT'] and tracks[0][2] == 90 and tracks[0][3] == 2
    assert tracks[1][1] == 'STALE' and tracks[1][2] < 0 and tracks[2] == ['missing', 'NO DATA', None, 0]
    # Every size draws, including ones with no room for a dial.
    for w, h in [(1090, 490), (600, 490), (300, 200), (120, 120), (30, 30)]:
        run('([w,h])=>{Object.assign(parts[selected],{w,h});drawMctl(parts[selected],["#a9dce9","#ff735c"])}', [w, h])
    page.wait_for_timeout(200)
    assert 'Display error' not in page.locator('#status').inner_text()
    run('Object.assign(parts[selected],{w:850,h:400})')
    with page.expect_download() as download:
        page.click('#portable')
    dest = Path(tmp)/'display.html'; download.value.save_as(dest)
    other = browser.new_page(); other.on('pageerror', lambda e: errors.append(str(e)))
    other.set_content(dest.read_text()); other.wait_for_function('mctlData.state?.rows.length===3')
    kept = other.evaluate("parts.find(p=>p.kind==='mctl').mctl")
    assert (kept['mode'], kept['lat'], kept['lon']) == ('sweep', 0, 0)
    example = json.loads((ROOT/'examples/mctl-sensor-sweep.json').read_text())
    assert run("async d=>{await apply(d);return parts.find(p=>p.kind==='mctl').mctl.mode}", example) == 'sweep'
    assert run("mctlSettings({mode:'auspex'}).mode") == 'sweep'
    assert not errors, errors
    browser.close()
print('Passed: sky plot geometry, observer validation, track status, small sizes, portable export and example project.')
