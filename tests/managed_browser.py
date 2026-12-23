"""Browser-level integration: serve actual HTML and forward controller requests."""
from pathlib import Path
import json, tempfile, threading, urllib.request, sys
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from mctl_bridge import server
from monitor_deploy import Deployment

with tempfile.TemporaryDirectory() as td:
    p=Path(td)
    project=json.loads((ROOT/'examples/mctl-fleet.json').read_text())
    (p/'project.json').write_text(json.dumps(project))
    cfg=json.loads((ROOT/'examples/monitor-deployment.json').read_text())
    cfg['project']='project.json'
    manifest=p/'manifest.json';manifest.write_text(json.dumps(cfg))
    with server(p/'unused.sqlite',0,deployment=Deployment(manifest)) as httpd:
        t=threading.Thread(target=httpd.serve_forever,daemon=True);t.start()
        base=f'http://127.0.0.1:{httpd.server_port}'
        def read(route):
            with urllib.request.urlopen(base+route,timeout=5) as r:return r.read().decode()
        try:
            with sync_playwright() as pw:
                b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
                page=b.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
                page.expose_function('controllerRead',read)
                page.set_content(read('/monitor/navigation'));page.wait_for_function('syncSession!==null')
                page.evaluate("""()=>{mctlBridgeAllowed=()=>true;managedAllowed=(m)=>m?.id==='navigation'&&/^[0-9a-f]{64}$/.test(m.revision);window.fetch=async url=>new Response(await controllerRead(url));armManaged(JSON.parse($('embeddedProject').textContent).managedLaunch)}""")
                page.wait_for_function("!managedBusy && $('managedStatus').textContent.includes('connected')")
                cfg['monitors'][2]['role']='craft';manifest.write_text(json.dumps(cfg))
                with httpd.deployment.lock:httpd.deployment.next_check=0
                page.evaluate("document.body.classList.remove('kiosk')")
                page.evaluate("managedCheck()")
                assert page.evaluate('syncSession.role')=='reel'
                page.evaluate("document.body.classList.add('kiosk')")
                page.evaluate("managedCheck()")
                assert page.evaluate('syncSession.role')=='craft'
                assert page.evaluate('managedSession.revision')==httpd.deployment.current.revision
                assert not page.evaluate('$("syncLive").checked')
                assert not errors,errors
                b.close()
        finally:httpd.shutdown();t.join()
print('PASS: actual workshop update, edit pause, role swap and offline recorder assignment.')
