"""A saturated bridge refuses another connection and recovers when slots free."""
from pathlib import Path
import http.client
import sys
import tempfile
import threading
import urllib.request
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from mctl_bridge import server

with tempfile.TemporaryDirectory() as td, server(Path(td)/'unused.sqlite',0) as httpd:
    assert httpd.server_address[0]=='127.0.0.1'
    for _ in range(48): assert httpd.slots.acquire(blocking=False)
    assert not httpd.slots.acquire(blocking=False)
    t=threading.Thread(target=httpd.serve_forever,daemon=True);t.start()
    url=f'http://127.0.0.1:{httpd.server_port}/'
    try:
        try: urllib.request.urlopen(url,timeout=3);raise AssertionError('Accepted over-limit connection')
        except (http.client.RemoteDisconnected,ConnectionResetError): pass
    finally:
        for _ in range(48): httpd.slots.release()
    with urllib.request.urlopen(url,timeout=3) as r: assert r.status==200
    httpd.shutdown();t.join()
print('PASS: loopback-only binding, concurrent connection limit and recovery.')
