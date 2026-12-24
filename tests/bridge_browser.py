"""Real Chromium against the real loopback bridge: managed launch, recorder data, shared alert, live update."""
import json, sqlite3, sys, tempfile, threading, time
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from mctl_bridge import Handler, server
from monitor_deploy import Deployment

class Quiet(Handler):
    def log_message(self, *args): pass

with tempfile.TemporaryDirectory() as td, sync_playwright() as pw:
    td = Path(td)
    db = sqlite3.connect(td/'rec.sqlite')
    db.executescript('''CREATE TABLE state(vehicle,source,t_utc,frame,rx,ry,rz,vx,vy,vz,quality);
      CREATE TABLE telemetry(item_id,t_rx,value_real,value_text);CREATE TABLE events(t_utc,vehicle,kind,payload);''')
    now = time.time()
    db.executemany('INSERT INTO state VALUES(?,?,?,?,?,?,?,?,?,?,?)', [('iss','synthetic',now-60+i,'ITRF',6800,i*50,900,0,7.6,0,'test') for i in range(60)])
    db.commit()
    (td/'p.json').write_text((ROOT/'examples/mctl-fleet.json').read_text())
    cfg = json.loads((ROOT/'examples/monitor-deployment.json').read_text())
    cfg['project'] = 'p.json'
    (td/'m.json').write_text(json.dumps(cfg))
    rule = {'kind':'AOS','vehicle':'','duration':3,'message':'TEST CONTACT'}
    with server(td/'rec.sqlite', 0, rule, Deployment(td/'m.json')) as httpd:
        httpd.RequestHandlerClass = Quiet
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        base = f'http://127.0.0.1:{httpd.server_port}'
        browser = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
        page = browser.new_page()
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(base+'/monitor/recon')
        page.wait_for_function("mctlData.state?.rows.length===60&&$('managedStatus').textContent.startsWith('Controller connected')")
        assert page.evaluate("document.body.classList.contains('kiosk')&&$('syncLive').checked")
        db.execute('INSERT INTO events VALUES(?,?,?,?)', (time.time(),'iss','AOS','{}'))
        db.commit()
        page.wait_for_function("previousMode==='mctl-alert'", timeout=12000)
        page.wait_for_function("previousMode==='compose:s1'", timeout=8000)
        cfg['monitors'][0]['role'] = 'compose:s2'
        (td/'m.json').write_text(json.dumps(cfg))
        page.wait_for_function("previousMode==='compose:s2'", timeout=15000)
        assert page.evaluate("$('syncLive').checked")
        page.goto(base+'/monitors')
        assert page.locator('tr', has_text='Reconnaissance').inner_text().count('Checking in') == 1
        assert not errors, errors
        browser.close()
        httpd.shutdown()
    db.close()
print('PASS: managed launch, recorder snapshot, shared alert and return, live reassignment and directory status over real loopback HTTP.')
