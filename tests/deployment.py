"""Managed launches, data-only embedding, local HTTP and browser behaviour."""
from pathlib import Path
import json, sqlite3, tempfile, threading, urllib.request, urllib.error, sys
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from monitor_deploy import Deployment
from mctl_bridge import server

with tempfile.TemporaryDirectory() as tmp:
    p = Path(tmp); db = p/'recording.sqlite'
    with sqlite3.connect(db) as c:
        c.executescript('CREATE TABLE state(vehicle TEXT,source TEXT,t_utc REAL,frame TEXT,rx REAL,ry REAL,rz REAL,vx REAL,vy REAL,vz REAL,quality TEXT); CREATE TABLE telemetry(item_id TEXT,t_rx REAL,value_real REAL,value_text TEXT); CREATE TABLE events(t_utc REAL,vehicle TEXT,kind TEXT,payload TEXT);')
    project = json.loads((ROOT/'examples/mctl-fleet.json').read_text()); project['designation']='</script><script>window.bad=1</script>'; project['managedLaunch']={'id':'bad','live':True}
    (p/'project.json').write_text(json.dumps(project))
    cfg = json.loads((ROOT/'examples/monitor-deployment.json').read_text()); cfg['project']='project.json';cfg['monitors'][0]['label']='<b>Recon</b>'
    manifest=p/'deployment.json';manifest.write_text(json.dumps(cfg)); d=Deployment(manifest)
    assert 'managedLaunch' not in d.project
    assert '&lt;b&gt;Recon&lt;/b&gt;' in d.directory().decode()
    for key,value in [('role','compose:s999'),('offset',True),('id','../recording.sqlite'),('live','true')]:
        bad=json.loads(json.dumps(cfg));bad['monitors'][0][key]=value;manifest.write_text(json.dumps(bad))
        try: Deployment(manifest);raise AssertionError('Accepted bad '+key)
        except ValueError: pass
    manifest.write_text('{"version":1,"version":1}')
    try: Deployment(manifest);raise AssertionError('Accepted duplicate key')
    except ValueError: pass
    manifest.write_text(json.dumps(cfg))
    with server(db,0,deployment=d) as httpd:
        t=threading.Thread(target=httpd.serve_forever,daemon=True);t.start()
        base=f'http://127.0.0.1:{httpd.server_port}'
        def read(path):
            with urllib.request.urlopen(base+path,timeout=5) as r: return r.read()
        assert b'/monitor/recon' in read('/monitors')
        recon=read('/monitor/recon').decode(); assert r'\u003c/script>' in recon and '</script><script>window.bad=1</script>' not in recon
        for path,headers,code in [('/monitor/nope',{},404),('/monitor/../recording.sqlite',{},404),('/monitor/recon?file=/etc/passwd',{},404),('/monitors',{'Host':'evil.example'},403),('/monitor/recon',{'Origin':'https://evil.example'},403),('/monitor/recon',{'Sec-Fetch-Site':'cross-site'},403)]:
            try: urllib.request.urlopen(urllib.request.Request(base+path,headers=headers));raise AssertionError('Unexpected success')
            except urllib.error.HTTPError as e: assert e.code==code,(path,e.code)
        try: urllib.request.urlopen(urllib.request.Request(base+'/monitors',data=b'{}'));raise AssertionError('Accepted write')
        except urllib.error.HTTPError as e: assert e.code==501
        with sync_playwright() as pw:
            b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']); errors=[]
            for id,role,live in [('recon','compose:s1',True),('navigation','reel',False)]:
                page=b.new_page(accept_downloads=True);page.on('pageerror',lambda e:errors.append(str(e)))
                # Local navigation is blocked by this browser environment. Exercise the
                # served HTML and forward the exact API request to the real HTTP server.
                page.expose_function('bridgeRead',lambda:read('/api/mctl/v1/snapshot').decode())
                page.set_content(read('/monitor/'+id).decode())
                page.wait_for_function('syncSession!==null',timeout=10000)
                assert page.evaluate('syncSession.role')==role
                assert not page.evaluate('$("syncLive").checked')
                page.evaluate("""()=>{mctlBridgeAllowed=()=>true;window.fetch=async()=>new Response(await bridgeRead())}""")
                assert not page.evaluate("()=>startManaged(JSON.parse($('embeddedProject').textContent).managedLaunch,{pathname:'/monitor/wrong'})")
                assert page.evaluate("(id)=>startManaged(JSON.parse($('embeddedProject').textContent).managedLaunch,{pathname:'/monitor/'+id})",id)==live
                assert page.evaluate('$("syncLive").checked')==live
                assert page.evaluate('window.bad===undefined')
                if live:
                    page.wait_for_function('mctlData.state?.origin==="bridge"',timeout=10000)
                    with page.expect_download() as download: page.evaluate('$("syncExport").click()')
                    export=p/'portable.html';download.value.save_as(export)
                    portable=b.new_page();portable.set_content(export.read_text());portable.wait_for_function('syncSession!==null');assert not portable.evaluate('$("syncLive").checked');portable.close()
                page.close()
            assert not errors,errors
            b.close()
        httpd.shutdown();t.join()
print('PASS: configured roles, read-only directory, safe embedding, route and origin rejection, managed opt-in, portable offline export.')
