"""Real supervisor subprocess and loopback controller; fake graphical executable."""
from pathlib import Path
import json, os, subprocess, sys, tempfile, threading, time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from monitor_deploy import Deployment
from mctl_bridge import server

if os.geteuid()==0:
    raise SystemExit('kiosk_integration.py needs a non-root user: the supervisor refuses to run as root.')

with tempfile.TemporaryDirectory() as td:
    root=Path(td)
    project=root/'project.json';project.write_bytes((ROOT/'examples/mctl-fleet.json').read_bytes())
    cfg=json.loads((ROOT/'examples/monitor-deployment.json').read_text());cfg['project']=project.name
    navigation=cfg['monitors'].pop()
    assert navigation['id']=='navigation'
    manifest=root/'manifest.json';manifest.write_text(json.dumps(cfg))
    log=root/'launches.jsonl'
    stub=root/'browser'
    stub.write_text('#!/usr/bin/env python3\nimport json,sys,time\nfrom pathlib import Path\nwith Path('+repr(str(log))+').open("a") as f:f.write(json.dumps(sys.argv[1:])+"\\n")\ntime.sleep(120)\n')
    stub.chmod(0o700)
    runtime=root/'runtime';runtime.mkdir(mode=0o700)
    env=dict(os.environ,DISPLAY=':test',XDG_RUNTIME_DIR=str(runtime))
    with server(root/'unused.sqlite',0,deployment=Deployment(manifest)) as httpd:
        thread=threading.Thread(target=httpd.serve_forever,daemon=True);thread.start()
        command=[sys.executable,str(ROOT/'kiosk/kiosk_supervisor.py'),'--monitor','navigation',
                 '--port',str(httpd.server_port),'--browser',str(stub),'--fallback',str(ROOT/'kiosk/standby.html')]
        with (root/'supervisor.log').open('w+') as output:
            proc=subprocess.Popen(command,env=env,stdout=output,stderr=output)
            def launches():
                return [json.loads(s) for s in log.read_text().splitlines()] if log.exists() else []
            def await_launches(n):
                until=time.monotonic()+12
                while time.monotonic()<until:
                    if len(launches())>=n:return
                    assert proc.poll() is None
                    time.sleep(.05)
                raise AssertionError(f'Missing launch {n}')
            try:
                await_launches(1)
                assert launches()[0][-1].startswith('file:')
                second=subprocess.run(command,env=env,capture_output=True,text=True,timeout=3)
                assert second.returncode!=0 and 'already running' in second.stderr
                cfg['monitors'].append(navigation);manifest.write_text(json.dumps(cfg))
                with httpd.deployment.lock:httpd.deployment.next_check=0
                await_launches(2)
                assert launches()[1][-1].endswith('/monitor/navigation')
                assert launches()[0][3]!=launches()[1][3] # distinct profile paths
                # Remove assignment: a running display is preserved, not relaunched or blanked.
                cfg['monitors'].pop();manifest.write_text(json.dumps(cfg))
                with httpd.deployment.lock:httpd.deployment.next_check=0
                time.sleep(6)
                assert len(launches())==2 and proc.poll() is None
            finally:
                proc.terminate()
                try:proc.wait(timeout=12)
                except subprocess.TimeoutExpired:proc.kill();proc.wait();raise
                httpd.shutdown();thread.join()
            assert proc.returncode==0
            assert not list(runtime.rglob('chromium-*'))
print('PASS: real supervisor startup, local fallback, duplicate lock, assignment recovery, outage preservation and signal cleanup.')
