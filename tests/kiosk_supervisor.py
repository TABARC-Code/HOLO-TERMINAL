"""Clock policy, real HTTP probe, restricted browser launch, local subprocess cleanup."""
from pathlib import Path
import json, tempfile, threading, time, urllib.request, urllib.error, sys, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from kiosk.kiosk_supervisor import Policy, Browser, Bridge, bridge_from, probe, BRIDGE_DELAY
from types import SimpleNamespace
import socket
from mctl_bridge import server
from monitor_deploy import Deployment

fresh={'lastCheckinAgeMs':1000}
silent={'lastCheckinAgeMs':None}
p=Policy(fallback=True)
assert p.step(0,None,False)=='fallback'
p.started('fallback',0)
assert p.step(5,None,True) is None
assert p.step(10,fresh,True)=='managed'
p.started('managed',10)
assert p.step(20,silent,True) is None
assert p.step(109,silent,True) is None
assert p.step(110,silent,True)=='restart'
p.started('managed',110)
assert p.step(120,silent,True) is None
assert p.step(200,None,True) is None
assert p.step(300,None,True) is None
assert p.step(305,silent,True) is None
assert p.step(390,fresh,True) is None
assert p.step(400,silent,True) is None
assert p.step(489,silent,True) is None
assert p.step(490,silent,True)=='restart'
p.started('managed',490)
assert p.step(500,None,False) is None
assert p.step(514,None,False) is None
assert p.step(515,None,False)=='fallback'
p.failed(515)
assert p.step(525,fresh,False) is None
assert p.step(530,fresh,False)=='managed'
q=Policy(watchdog=0)
assert q.step(0,None,False) is None
assert q.step(1,fresh,False)=='managed'
q.started('managed',1)
assert q.step(500,silent,True) is None

with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    project=root/'project.json';project.write_bytes((ROOT/'examples/mctl-fleet.json').read_bytes())
    cfg=json.loads((ROOT/'examples/monitor-deployment.json').read_text());cfg['project']=project.name
    manifest=root/'manifest.json';manifest.write_text(json.dumps(cfg))
    with server(root/'unused.sqlite',0,deployment=Deployment(manifest)) as httpd:
        t=threading.Thread(target=httpd.serve_forever,daemon=True);t.start()
        try:
            port=httpd.server_port
            status=probe(port,'navigation')
            assert status and status['lastCheckinAgeMs'] is None
            assert 'navigation' not in httpd.deployment.seen
            assert probe(port,'nope') is None
            route=f'http://127.0.0.1:{port}/api/monitors/v1/'
            with urllib.request.urlopen(route+'heartbeat/navigation/'+status['revision']) as r:assert r.status==200
            status=probe(port,'navigation')
            assert status['lastCheckinAgeMs']<2000
            recorded=httpd.deployment.seen['navigation']
            probe(port,'navigation')
            assert httpd.deployment.seen['navigation']==recorded
            try:
                urllib.request.urlopen(urllib.request.Request(route+'ready/navigation',headers={'Host':'evil.invalid'}))
                raise AssertionError('Host bypass')
            except urllib.error.HTTPError as exc:assert exc.code==403
            manifest.write_text('{broken')
            with httpd.deployment.lock:httpd.deployment.next_check=0
            assert probe(port,'navigation')['configurationWarning']
        finally:
            httpd.shutdown();t.join()
    # Probe rejects redirects, even an apparently valid status at the destination.
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(302);self.send_header('Location','http://127.0.0.1:'+str(self.server.server_port)+'/other');self.end_headers()
        def log_message(self,*args):pass
    with ThreadingHTTPServer(('127.0.0.1',0),Handler) as fake:
        t=threading.Thread(target=fake.serve_forever,daemon=True);t.start()
        try:assert probe(fake.server_port,'navigation') is None
        finally:fake.shutdown();t.join()
    # An actual short-lived executable stands in for Chromium, which isn't required.
    log=root/'argv.json'
    stub=root/'browser'
    stub.write_text('#!/usr/bin/env python3\nimport json,sys,time\nfrom pathlib import Path\nPath('+repr(str(log))+').write_text(json.dumps(sys.argv[1:]))\ntime.sleep(60)\n')
    stub.chmod(0o700)
    browser=Browser(str(stub),root)
    try:
        browser.start('http://127.0.0.1:8765/monitor/navigation')
        for _ in range(100):
            if log.exists() and log.stat().st_size:break
            time.sleep(.02)
        argv=json.loads(log.read_text())
        assert '--kiosk' in argv and '--no-sandbox' not in argv
        profile=Path(next(a.split('=',1)[1] for a in argv if a.startswith('--user-data-dir=')))
        assert profile.parent==root and profile.is_dir()
        assert argv[-1]=='http://127.0.0.1:8765/monitor/navigation'
        assert browser.alive()
        child=browser.process
    finally:browser.stop()
    assert child.poll() is not None and not profile.exists()
# A kiosk can run the bridge itself: started once, left alone if one's answering, restarted slowly, stopped cleanly.
def options(**kw):
    return SimpleNamespace(**{'air':False,'deployment':None,'db':None,'port':8765,**kw})
manifest=ROOT/'examples/planet-deployment.json'
assert bridge_from(options()) is None
for wrong in [options(air=True),options(deployment=manifest),options(air=True,deployment=ROOT/'nope.json')]:
    try:bridge_from(wrong);raise AssertionError('accepted')
    except ValueError:pass
with socket.socket() as s:
    s.bind(('127.0.0.1',0));port=s.getsockname()[1]
bridge=bridge_from(options(air=True,deployment=manifest,port=port))
assert bridge.command[-1]=='--air'
assert not bridge.step(0,True) and bridge.process is None
try:
    assert bridge.step(0,False) and bridge.alive() and not bridge.step(1000,False)
    for _ in range(100):
        if probe(port,'survey'):break
        time.sleep(.1)
    assert probe(port,'survey')
    child=bridge.process;child.kill();child.wait()
    assert not bridge.step(BRIDGE_DELAY-1,False) and bridge.step(BRIDGE_DELAY,False)
    child=bridge.process
finally:bridge.stop()
assert child.poll() is not None
print('PASS: fallback, outage preservation, watchdog, crash backoff, HTTP readiness, no forged presence, redirect rejection, actual isolated process launch and cleanup.')
