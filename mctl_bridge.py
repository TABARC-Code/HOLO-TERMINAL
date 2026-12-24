#!/usr/bin/env python3
"""Local, read-only MCTL recording bridge. Run alongside MCTL, not inside it.

MCTL by LiamDroog: https://github.com/LiamDroog/mctl (GPL-3.0-or-later).
Schema reference: crates/mctl-store/src/lib.rs, tree 42fca23fd20c6109c94df58664903b90882402ef.
Independent implementation; no upstream code copied.
"""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
import re
from pathlib import Path
import sqlite3
import time
import threading
from monitor_deploy import Deployment, DeploymentRuntime
from air_feed import AirFeed

APP = Path(__file__).resolve().with_name('index.html')
MAX_BYTES = 4 * 1024 * 1024
CHUNK = 64 * 1024
# Keep each feed bounded. The recorder can grow quite quickly.
TABLES = {
    'state': ('vehicle,source,t_utc,frame,rx,ry,rz,vx,vy,vz,quality', 't_utc', 4000),
    'telemetry': ('item_id,t_rx,value_real,value_text', 't_rx', 4000),
    'events': ('t_utc,vehicle,kind,payload', 't_utc', 200),
}


def snapshot(path):
    db = sqlite3.connect(path.resolve().as_uri() + '?mode=ro', uri=True, timeout=2)
    try:
        db.execute('PRAGMA query_only=ON')
        db.execute('PRAGMA trusted_schema=OFF')
        db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, MAX_BYTES)
        db.execute('BEGIN')
        stamp = int(time.time() * 1000)
        tables = {}
        budget = MAX_BYTES - 4096
        for name, (cols, clock, limit) in TABLES.items():
            # Refuse views; these are the recorder's actual tables.
            if db.execute('SELECT type FROM sqlite_schema WHERE name=?', (name,)).fetchone() != ('table',):
                raise ValueError('Missing recording table')
            rows = db.execute(f'SELECT {cols} FROM {name} ORDER BY {clock} DESC LIMIT ?', (limit,))
            clean = []
            for row in rows:
                row = list(row)
                text_limits = {'state': {0:128,1:128,3:128,10:128}, 'telemetry': {0:128,3:1024}, 'events': {1:128,2:128,3:8192}}[name]
                valid = True
                for i, v in enumerate(row):
                    if i in text_limits:
                        if v is None and (name,i) in {('telemetry',3),('events',1)}:
                            row[i] = ''
                        elif not isinstance(v,str) or len(v)>text_limits[i]:
                            valid = False
                    elif v is None and (name=='state' and 4<=i<=9 or name=='telemetry' and i==2):
                        pass
                    elif not isinstance(v,(float,int)) or not math.isfinite(v) or abs(v)>1e16:
                        valid = False
                ts = row[{'state':2,'telemetry':1,'events':0}[name]]
                if valid and 0<=ts<=253402300799 and (name!='state' or all(row[i] for i in (0,1,3))) and (name!='telemetry' or row[0]):
                    budget -= len(json.dumps(row,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode()) + 1
                    if budget < 0:
                        raise ValueError('Snapshot exceeds limit')
                    clean.append(row)
            clean.reverse()
            tables[name] = {'received':stamp,'origin':'bridge','rows':clean}
        data = json.dumps({'version':1,'producer':'MCTL recorder','tables':tables},ensure_ascii=False,allow_nan=False,separators=(',',':')).encode()
        if len(data)>MAX_BYTES:
            raise ValueError('Snapshot exceeds limit')
        return data
    finally:
        db.close()


def validate_rule(rule):
    if rule is None:
        return None
    if not isinstance(rule, dict) or set(rule) != {'kind', 'vehicle', 'duration', 'message'}:
        raise ValueError('Expected kind, vehicle, duration and message')
    if any(not isinstance(rule[k], str) or len(rule[k]) > n or any(ord(c) < 32 for c in rule[k])
           for k, n in [('kind', 128), ('vehicle', 128), ('message', 48)]):
        raise ValueError('Invalid event rule text')
    if type(rule['duration']) is not int or not 1 <= rule['duration'] <= 15:
        raise ValueError('Duration must be 1–15 seconds')
    return dict(rule)


class SharedFeed:
    """One recording snapshot and one alert decision for all local displays."""
    def __init__(self, path, rule=None):
        self.path = path
        self.rule = validate_rule(rule)
        self.lock = threading.Lock()
        self.cached = None
        self.cache_until = 0
        self.cursor = None
        self.keys = set()
        self.alert = None
        self.last = -float('inf')

    def update_alert(self, rows, now):
        if self.rule is None:
            return None
        if self.alert and now >= self.alert['end']:
            self.alert = None
        rows = [r for r in rows if r[0] <= now + 5]
        latest = max((r[0] for r in rows), default=-float('inf'))
        if self.cursor is None:
            self.cursor = latest
            self.keys = {tuple(r) for r in rows if r[0] == latest}
            return None  # Starting the server isn't an event.
        fresh = [r for r in rows if r[0] > self.cursor or (r[0] == self.cursor and tuple(r) not in self.keys)]
        if latest >= self.cursor:
            keys = self.keys if latest == self.cursor else set()
            self.keys = set(list(keys | {tuple(r) for r in rows if r[0] == latest})[-400:])
            self.cursor = latest
        q = self.rule
        matching = [r for r in fresh if -5 <= now-r[0] <= 120 and (not q['kind'] or r[2] == q['kind']) and (not q['vehicle'] or r[1] == q['vehicle'])]
        if matching and self.alert is None and now-self.last >= 30:
            start = round(now + 3, 3)  # Give every polling monitor time to see it.
            self.alert = {'row': matching[-1], 'start': start, 'end': start+q['duration'], 'message': q['message']}
            self.last = now
        return self.alert

    def read(self):
        with self.lock:
            if self.cached is not None and time.monotonic() < self.cache_until:
                return self.cached
            raw = json.loads(snapshot(self.path))
            now = time.time()
            raw['coordination'] = {'enabled': self.rule is not None, 'alert': self.update_alert(raw['tables']['events']['rows'], now)}
            body = json.dumps(raw, ensure_ascii=False, allow_nan=False, separators=(',', ':')).encode()
            if len(body) > MAX_BYTES:
                raise ValueError('Snapshot exceeds limit')
            self.cached = body
            self.cache_until = time.monotonic() + 1
            return body


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        # Exact Host check keeps DNS rebinding out of the local recorder.
        host = f'127.0.0.1:{self.server.server_port}'
        if (self.headers.get('Host') != host or self.headers.get('Origin') not in (None, 'http://'+host)
                or self.headers.get('Sec-Fetch-Site') in ('cross-site','same-site')):
            self.send_error(403)
            return
        if self.path in ('/', '/index.html'):
            self.reply(200, APP.read_bytes(), 'text/html; charset=utf-8')
        elif self.path == '/monitors' and self.server.deployment is not None:
            self.reply(200, self.server.deployment.directory(), 'text/html; charset=utf-8')
        elif self.path.startswith('/api/monitors/v1/ready/') and self.server.deployment is not None:
            match = re.fullmatch(r'/api/monitors/v1/ready/([a-z][a-z0-9-]{0,31})', self.path, re.ASCII)
            result = self.server.deployment.readiness(match.group(1)) if match else None
            if result is None:
                self.send_error(404)
            else:
                self.reply(200, json.dumps(result).encode(), 'application/json')
        elif self.path.startswith('/api/monitors/v1/') and self.server.deployment is not None:
            match = re.fullmatch(r'/api/monitors/v1/(heartbeat|project)/([a-z][a-z0-9-]{0,31})/([0-9a-f]{64})', self.path, re.ASCII)
            if not match:
                self.send_error(404)
                return
            action, key, revision = match.groups()
            if action == 'heartbeat':
                result = self.server.deployment.heartbeat(key, revision)
                if result is None:
                    self.send_error(404)
                else:
                    self.reply(200, json.dumps(result).encode(), 'application/json')
            else:
                deployment = self.server.deployment.snapshot()
                if key not in deployment.monitors:
                    self.send_error(404)
                elif revision != deployment.revision:
                    self.send_error(409, 'Deployment changed')
                else:
                    try:
                        body = deployment.launch(key).encode()
                    except ValueError:
                        self.send_error(503, 'Project unavailable')
                        return
                    self.reply(200, body, 'application/json')
        elif self.path.startswith('/monitor/') and self.server.deployment is not None:
            key = self.path.removeprefix('/monitor/')
            deployment = self.server.deployment.snapshot()
            if key not in deployment.monitors:
                self.send_error(404)
                return
            try:
                body = deployment.page(key, APP.read_text(encoding='utf-8'))
            except (OSError, ValueError):
                self.send_error(503, 'Display unavailable')
                return
            self.reply(200, body, 'text/html; charset=utf-8')
        elif self.path == '/api/air/v1/snapshot' and self.server.air is not None:
            self.reply(200, self.server.air.read(), 'application/json')
        elif self.path == '/api/mctl/v1/snapshot':
            if self.server.feed is None:
                self.reply(503, b'{"error":"No recording configured"}', 'application/json')
                return
            try:
                status, body = 200, self.server.feed.read()
            except (sqlite3.Error, ValueError, OSError):
                status, body = 503, b'{"error":"Recording unavailable or invalid"}'
            self.reply(status, body, 'application/json')
        else:
            self.send_error(404)

    def reply(self, status, body, kind):
        self.send_response(status)
        self.send_header('Content-Type',kind)
        self.send_header('Content-Length',str(len(body)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Cross-Origin-Resource-Policy','same-origin')
        self.send_header('X-Frame-Options','DENY')
        self.send_header('Referrer-Policy','no-referrer')
        self.end_headers()
        # The socket timeout covers a whole sendall(). Send in pieces, so a big project
        # on slow Wi-Fi gets ten seconds per piece rather than ten seconds in total.
        view = memoryview(body)
        try:
            for start in range(0, len(view), CHUNK):
                self.wfile.write(view[start:start + CHUNK])
        except OSError:
            self.close_connection = True  # The monitor went away. Nothing useful left to say.

    def log_request(self, code='-', size='-'):
        # Monitors poll every few seconds. Successful polls would fill a disk eventually.
        if code != 200 or not self.path.startswith('/api/'):
            super().log_request(code, size)


class BoundedServer(ThreadingHTTPServer):
    # A stalled monitor shouldn't spawn threads forever. Still only listens on loopback.
    def __init__(self, address, handler):
        self.slots = threading.BoundedSemaphore(48)
        super().__init__(address, handler)

    def get_request(self):
        sock, addr = super().get_request()
        sock.settimeout(10)
        return sock, addr

    def process_request(self, request, client_address):
        if not self.slots.acquire(blocking=False):
            self.shutdown_request(request)
            return
        try:
            super().process_request(request, client_address)
        except BaseException:
            self.slots.release()
            raise

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self.slots.release()


def server(path, port, rule=None, deployment=None, air=None):
    httpd = BoundedServer(('127.0.0.1',port), Handler)
    httpd.deployment = DeploymentRuntime(deployment) if deployment is not None else None
    httpd.db_path = path
    httpd.feed = SharedFeed(path, rule) if path is not None else None
    httpd.air = air
    return httpd


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--db',type=Path,help='Existing MCTL recording SQLite database')
    parser.add_argument('--air',action='store_true',help='Fetch live aircraft from adsb.lol for the display')
    parser.add_argument('--port',type=int,default=8765)
    parser.add_argument('--event-rule',type=Path,help='Optional local JSON rule for shared alerts')
    parser.add_argument('--deployment',type=Path,help='Optional local monitor manifest')
    args = parser.parse_args()
    if args.db is None and not args.air:
        parser.error('Give --db, --air, or both')
    if args.db is not None and not args.db.is_file():
        parser.error('Choose an existing recording database')
    try:
        deployment = Deployment(args.deployment) if args.deployment else None
        rule = None
        if args.event_rule:
            if args.event_rule.stat().st_size > 4096:
                raise ValueError('Event rule exceeds 4 KiB')
            rule = validate_rule(json.loads(args.event_rule.read_text()))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    try:
        httpd = server(args.db,args.port,rule,deployment,AirFeed() if args.air else None)
    except (OSError, OverflowError) as exc:
        parser.error(f'Cannot listen on 127.0.0.1:{args.port}: {exc}')
    with httpd:
        print(f'HOLO//TERMINAL: http://127.0.0.1:{httpd.server_port}/',flush=True)
        if deployment:
            print(f'Monitor directory: http://127.0.0.1:{httpd.server_port}/monitors',flush=True)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass
