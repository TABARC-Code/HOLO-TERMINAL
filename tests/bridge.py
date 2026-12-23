"""Local bridge tests, with a synthetic recorder database."""
from pathlib import Path
import sys, sqlite3, tempfile, threading, time, json, urllib.request, urllib.error
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from mctl_bridge import server, snapshot

with tempfile.TemporaryDirectory() as tmp:
    db=Path(tmp)/'recorder.sqlite'
    now=time.time()
    with sqlite3.connect(db) as c:
        c.executescript('''CREATE TABLE state(vehicle TEXT,source TEXT,t_utc REAL,frame TEXT,rx REAL,ry REAL,rz REAL,vx REAL,vy REAL,vz REAL,quality TEXT);
        CREATE TABLE telemetry(item_id TEXT,t_rx REAL,value_real REAL,value_text TEXT);
        CREATE TABLE events(t_utc REAL,vehicle TEXT,kind TEXT,payload TEXT);''')
        c.execute('INSERT INTO state VALUES(?,?,?,?,?,?,?,?,?,?,?)',('iss','OEM',now,'GCRF',7000,0,0,0,7.5,0,'PRED'))
        c.execute('INSERT INTO telemetry VALUES(?,?,?,?)',('TEST',now,12.5,None))
        c.execute('INSERT INTO events VALUES(?,?,?,?)',(now,None,'TEST','{}'))
    before=db.read_bytes()
    assert json.loads(snapshot(db))['tables']['telemetry']['rows'][0][3]==''
    assert db.read_bytes()==before
    with server(db,0) as httpd:
        t=threading.Thread(target=httpd.serve_forever,daemon=True);t.start()
        url=f'http://127.0.0.1:{httpd.server_port}'
        for headers,path,code in [({'Host':'evil.example'},'/api/mctl/v1/snapshot',403),({'Origin':'https://evil.example'},'/api/mctl/v1/snapshot',403),({},'/recorder.sqlite',404)]:
            try: urllib.request.urlopen(urllib.request.Request(url+path,headers=headers));raise AssertionError('unexpected success')
            except urllib.error.HTTPError as e: assert e.code==code
        with sync_playwright() as pw:
            b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);p=b.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
            # Browser navigation is blocked here, so exercise the UI with an
            # injected transport that forwards to the real loopback HTTP server.
            def get_snapshot():
                with urllib.request.urlopen(url+'/api/mctl/v1/snapshot') as resp:
                    return resp.read().decode()
            p.expose_function('testBridgeRead',get_snapshot)
            p.set_content(Path(__file__).resolve().parents[1].joinpath('index.html').read_text())
            p.evaluate("""()=>{mctlBridgeAllowed=()=>true; window.fetch=async()=>window.testBridgeFail?new Response('',{status:503}):new Response(await testBridgeRead(),{status:200})}""")
            p.click('#mctlFetch');p.wait_for_function("mctlData.state?.origin==='bridge'")
            assert p.evaluate('mctlData.state.rows[0][4]')==7000
            p.check('#mctlAuto');p.wait_for_function('mctlBridgeRequest===null')
            with sqlite3.connect(db) as c: c.execute('INSERT INTO telemetry VALUES(?,?,?,?)',('TEST',now+1,99,None))
            p.wait_for_function('mctlData.telemetry.rows.at(-1)[2]===99',timeout=15000)
            p.uncheck('#mctlAuto');p.wait_for_function('mctlBridgeTimer===null')
            p.evaluate('window.testBridgeFail=true')
            p.click('#mctlFetch');p.wait_for_function("document.querySelector('#mctlBridgeStatus').textContent.includes('unavailable')")
            assert p.evaluate('mctlData.telemetry.rows.at(-1)[2]')==99
            p.evaluate('window.testBridgeFail=false');p.check('#mctlAuto');p.wait_for_function('mctlBridgeRequest===null');p.evaluate('apply(JSON.parse(JSON.stringify(state())))')
            assert not p.is_checked('#mctlAuto') and p.evaluate('mctlBridgeTimer===null')
            p.click('#mctlClear');assert p.evaluate('Object.keys(mctlData).length')==0
            assert not errors,errors
            b.close()
        httpd.shutdown();t.join()
print('bridge tests passed')
