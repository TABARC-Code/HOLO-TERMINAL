"""One server decision for all displays, with a synthetic recording."""
from pathlib import Path
import sys, sqlite3, tempfile, threading, time, json, urllib.request, urllib.error
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from mctl_bridge import SharedFeed, server, validate_rule
rule={'kind':'ECLIPSE','vehicle':'iss','duration':5,'message':'CONTACT LOST'}
with tempfile.TemporaryDirectory() as tmp:
    db=Path(tmp)/'recorder.sqlite'; now=time.time()
    with sqlite3.connect(db) as c:
        c.executescript('CREATE TABLE state(vehicle TEXT,source TEXT,t_utc REAL,frame TEXT,rx REAL,ry REAL,rz REAL,vx REAL,vy REAL,vz REAL,quality TEXT); CREATE TABLE telemetry(item_id TEXT,t_rx REAL,value_real REAL,value_text TEXT); CREATE TABLE events(t_utc REAL,vehicle TEXT,kind TEXT,payload TEXT);')
        c.execute('INSERT INTO events VALUES(?,?,?,?)',(now,'iss','ECLIPSE','old'))
    f=SharedFeed(db,rule); old=[now,'iss','ECLIPSE','old']; new=[now+1,'iss','ECLIPSE','new']
    assert f.update_alert([old],now) is None
    assert f.update_alert([old,new],now+1)['start']==round(now+4,3)
    assert f.update_alert([old,new],now+2)==f.alert
    assert f.update_alert([old,new],now+11) is None
    assert f.update_alert([old,new,[now+12,'iss','ECLIPSE','cooldown']],now+12) is None
    assert f.update_alert([old,new,[now+31,'iss','OTHER','filter']],now+31) is None
    assert f.update_alert([old,new,[now+32,'iss','ECLIPSE','next']],now+32)['row'][-1]=='next'
    for r in [{**rule,'duration':True},{**rule,'message':'bad\nline'},{**rule,'extra':True}]:
        try: validate_rule(r); raise AssertionError('accepted bad rule')
        except ValueError: pass
    with server(db,0,rule) as httpd:
        t=threading.Thread(target=httpd.serve_forever,daemon=True);t.start()
        url=f'http://127.0.0.1:{httpd.server_port}/api/mctl/v1/snapshot'
        def read():
            with urllib.request.urlopen(url,timeout=5) as r: return r.read().decode()
        a=read(); assert a==read(); assert json.loads(a)['coordination']['alert'] is None
        time.sleep(1.05)
        with sqlite3.connect(db) as c: c.execute('INSERT INTO events VALUES(?,?,?,?)',(time.time(),'iss','ECLIPSE','new'))
        a=read();assert a==read(); alert=json.loads(a)['coordination']['alert']; assert alert['row'][-1]=='new'
        for headers in [{'Host':'evil.example'},{'Origin':'https://evil.example'}]:
            try: urllib.request.urlopen(urllib.request.Request(url,headers=headers));raise AssertionError('accepted foreign origin')
            except urllib.error.HTTPError as e: assert e.code==403
        httpd.shutdown();t.join()
print('PASS: shared HTTP snapshots, baseline, cooldown, expiry, filtering, input validation and origin rejection.')
