"""v0.27 review: one check per defect found. Needs Chromium for the browser half."""
import json, socket, sys, tempfile, threading, time
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from mctl_bridge import CHUNK, Handler, server
from monitor_deploy import Deployment

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    page = browser.new_page()
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text())
    page.wait_for_timeout(200)
    run = page.evaluate

    # Resizing to the limit and back keeps the shape.
    w, h = run("""()=>{$('layout').value='compose';refreshParts();parts.push(validatePart({kind:'wave',x:100,y:160,w:330,h:200}));selected=parts.length-1;refreshParts();
      for(let v of [100,10,30]){$('partSize').value=v;$('partSize').oninput()}return [parts[selected].w,parts[selected].h]}""")
    assert abs(w-330) < 1e-6 and abs(h-200) < 1e-6
    assert run("""()=>{let out=[];for(let kind of kinds)for(let [w,h] of [[30,490],[1100,30],[120,80]])for(let v of [10,50,100]){parts[selected]=validatePart({kind,x:30,y:150,w,h});let p=parts[selected],r=p.w/p.h;resizePart(v*11);out.push(Math.abs(p.w/p.h/r-1)<1e-9&&p.x>=30&&p.x+p.w<=1170.001&&p.y+p.h<=650.001)}return out.every(Boolean)}""")

    # Moving a component keeps its identity, so a slow import still lands on it.
    assert run("()=>{let p=parts[selected];parts[selected]=p;c.dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowLeft'}));return parts.includes(p)}")
    # No nudging while coordinated; dragging was already locked.
    assert run("""()=>{startSync({epoch:'2026-01-01T00:00:00Z',role:'reel',offset:0});let a=parts[selected].x;c.dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowRight'}));let same=a===parts[selected].x;stopSync();return same}""")

    # Polling leaves phosphor trails alone, an explicit import doesn't.
    assert run("()=>{resetTrail=false;setMctl({},false);let a=resetTrail;setMctl({});return [a,resetTrail]}") == [False, True]

    # The drill waits during interruptions, like the reel does.
    assert run("""()=>{$('interrupt').checked=true;$('interruptEvery').value=60;$('interruptDuration').value=5;let r=[59,62,65,70,135].map(reelTime);$('interrupt').checked=false;return [...r,reelTime(70)]}""") == [59, 60, 60, 65, 125, 70]

    # Eccentric orbits converge across the whole accepted range.
    assert run("""()=>{let worst=0;for(let e of [0,.2,.6,.79,.8,.9,.97,.99,.999])for(let i=-2000;i<=2000;i++){let M=i/2000*Math.PI,E=SolarifyOrbits.solveKepler(M,e);worst=Math.max(worst,Math.abs(E-e*Math.sin(E)-M));if(!Number.isFinite(E))return 1}return worst}""") < 1e-9

    # A drawing error is reported and the display carries on afterwards.
    assert run("""async()=>{let wait=n=>new Promise(r=>setTimeout(r,n)),old=globe;$('cycle').checked=false;$('layout').value='orbit';globe=()=>{x.save();throw Error('test fault')};await wait(200);
      let said=$('status').textContent.includes('test fault');globe=old;await wait(100);let a=elapsed;await wait(200);return said&&elapsed>a&&frameFault===''}""")

    # Unsaved work prompts; a save clears it. Map and font can be taken out again.
    assert run("()=>{unsaved=false;let ask=()=>!window.dispatchEvent(new Event('beforeunload',{cancelable:true}));let a=ask();$('theme').dispatchEvent(new Event('change',{bubbles:true}));return [a,ask()]}") == [False, True]
    with page.expect_download():
        page.click('#save')
    assert run('unsaved') is False
    assert run("""()=>{assets.set('a1',{id:'a1',type:'map',data:'',value:new Image()});mapId='a1';map=assets.get('a1').value;$('clearMap').click();return mapId===null&&map===null&&!assets.has('a1')}""")
    assert run("()=>{$('font').value='custom';fontId='a2';$('clearFont').click();return fontId===null&&$('font').value==='vector'}")
    # Every plotter glyph is distinct (O/0 and S/5 excepted) and only uses strokes that exist.
    assert run("()=>{let keys=Object.keys(glyph).filter(k=>!'05'.includes(k));return new Set(keys.map(k=>[...glyph[k]].sort().join())).size===keys.length&&Object.values(glyph).flat().every(n=>seg[n])}")
    # The preview is on screen when the workshop opens, and stays there while you edit.
    for width, height in [(1440, 900), (390, 800)]:
        page.set_viewport_size({'width': width, 'height': height})
        for target in ['layout', 'partText', 'syncEpoch']:
            assert run("id=>{$('layout').value='compose';refreshParts();$(id).closest('details')?.setAttribute('open','');$(id).scrollIntoView({block:'center'});let r=c.getBoundingClientRect();return r.top>=0&&r.bottom<=innerHeight}", target), (width, target)
    assert not errors, errors
    browser.close()

# A slow display gets the whole project, or a clean close. Never an error page spliced into the data.
class Quiet(Handler):
    def log_message(self, *args): pass

with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    project = json.loads((ROOT/'examples/mctl-fleet.json').read_text())
    project['pad'] = 'x'*3_000_000
    (td/'p.json').write_text(json.dumps(project))
    cfg = json.loads((ROOT/'examples/monitor-deployment.json').read_text())
    cfg['project'] = 'p.json'
    (td/'m.json').write_text(json.dumps(cfg))
    with server(td/'none.sqlite', 0, deployment=Deployment(td/'m.json')) as httpd:
        httpd.RequestHandlerClass = Quiet
        # Same proportions as 48 MB on a poor link, without the wait.
        original = httpd.get_request
        def short_timeout():
            sock, addr = original()
            sock.settimeout(1)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, CHUNK)
            return sock, addr
        httpd.get_request = short_timeout
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        with socket.socket() as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, CHUNK)
            sock.connect(('127.0.0.1', httpd.server_port))
            sock.sendall(f'GET /monitor/recon HTTP/1.0\r\nHost: 127.0.0.1:{httpd.server_port}\r\n\r\n'.encode())
            began, data = time.monotonic(), bytearray()
            while part := sock.recv(CHUNK):
                data += part
                time.sleep(len(part)/1_000_000)
            took = time.monotonic()-began
        httpd.shutdown()
head, body = bytes(data).split(b'\r\n\r\n', 1)
size = next(int(l.split(b':')[1]) for l in head.split(b'\r\n') if l.lower().startswith(b'content-length'))
assert took > 1.5 and len(body) == size and b'Display unavailable' not in body, (took, len(body), size)
print('PASS: resize shape, component identity, coordination lock, trails, drill clock, eccentric orbits, draw fault recovery, unsaved warning, asset clearing, plotter glyphs, visible preview and slow project transfer.')
