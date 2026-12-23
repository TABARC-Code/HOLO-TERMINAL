"""Real loopback status API, expiry, update, recovery and route checks."""
from pathlib import Path
import json, tempfile, threading, time, urllib.request, urllib.error, sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from mctl_bridge import server
from monitor_deploy import Deployment

with tempfile.TemporaryDirectory() as td:
    p = Path(td)
    project = json.loads((ROOT/'examples/mctl-fleet.json').read_text())
    path = p/'project.json'
    manifest = p/'manifest.json'
    cfg = json.loads((ROOT/'examples/monitor-deployment.json').read_text())
    cfg['project'] = path.name
    path.write_text(json.dumps(project))
    manifest.write_text(json.dumps(cfg))
    with server(p/'unused.sqlite',0,deployment=Deployment(manifest)) as httpd:
        t=threading.Thread(target=httpd.serve_forever,daemon=True);t.start()
        base=f'http://127.0.0.1:{httpd.server_port}'
        q='/api/monitors/v1/'
        rt=httpd.deployment
        def read(route, expected=200, **headers):
            try:
                with urllib.request.urlopen(urllib.request.Request(base+route,headers=headers),timeout=5) as r:
                    assert r.status==expected
                    return r.read()
            except urllib.error.HTTPError as e:
                assert e.code==expected,(route,e.code,expected)
        def change():
            with rt.lock: rt.next_check=0
        def beat(id,rev):
            return json.loads(read(q+'heartbeat/'+id+'/'+rev))
        try:
            rev=rt.current.revision
            assert b'Not seen' in read('/monitors')
            assert beat('navigation',rev)=={'revision':rev,'configurationWarning':False}
            assert b'Checking in' in read('/monitors')
            for age,label in [(25,b'Late'),(65,b'Not responding')]:
                with rt.lock: rt.seen['navigation']=(time.monotonic()-age,rev)
                assert label in read('/monitors')
            for route,headers,code in [
                (q+'heartbeat/nope/'+rev,{},404),
                (q+'heartbeat/navigation/not-a-hash',{},404),
                (q+'heartbeat/navigation/'+rev,{'Origin':'https://evil.test'},403),
                (q+'project/navigation/'+rev,{'Host':'evil.test'},403),
                (q+'project/navigation/'+rev+'?file=/etc/passwd',{},404)]:
                read(route,code,**headers)
            assert len(rt.seen)==1
            original=json.loads(read(q+'project/navigation/'+rev))
            assert original['managedLaunch']['live'] is False
            manifest.write_text('{broken');change()
            assert beat('navigation',rev)['configurationWarning']
            assert b'last accepted revision retained' in read('/monitors')
            assert json.loads(read(q+'project/navigation/'+rev))==original
            cfg['monitors'][2]['role']='craft'
            manifest.write_text(json.dumps(cfg));change()
            updated=beat('navigation',rev)
            assert updated['revision']!=rev and not updated['configurationWarning']
            new=updated['revision']
            assert b'previous revision' in read('/monitors')
            read(q+'project/navigation/'+rev,409)
            launch=json.loads(read(q+'project/navigation/'+new))
            assert launch['syncLaunch']['role']=='craft'
            assert launch['managedLaunch']['revision']==new
            beat('navigation',new)
            assert b'previous revision' not in read('/monitors')
            # Project-only change is detected; a removed project retains the old revision.
            project['name']='Changed';path.write_text(json.dumps(project));change()
            newer=beat('navigation',new)['revision'];assert newer!=new
            path.unlink();change();assert beat('navigation',newer)['configurationWarning']
            # Recovery works even when the old project path no longer exists.
            cfg['project']='replacement.json';(p/'replacement.json').write_text(json.dumps(project))
            cfg['monitors'].pop();manifest.write_text(json.dumps(cfg));change()
            read(q+'heartbeat/navigation/'+newer,404)
            assert 'navigation' not in rt.seen
            assert b'Configuration accepted' in read('/monitors')
        finally:
            httpd.shutdown();t.join()
print('PASS: health states, revision mismatch, manifest/project refresh, invalid input retention, recovery, removed ID, origin and path checks.')
