"""Operator-owned monitor assignments. No remote configuration writes."""
from datetime import datetime
from html import escape
import json
import hashlib
import threading
import time
from pathlib import Path
import re

MAX_PROJECT = 48 * 1024 * 1024
ID = re.compile(r'[a-z][a-z0-9-]{0,31}', re.ASCII)
ROLES = {'reel', 'orbit', 'target', 'signal', 'sector', 'craft', 'station', 'terrain', 'alert'}


def read_json(path, limit):
    with path.open('rb') as f:
        raw = f.read(limit + 1)
    if len(raw) > limit:
        raise ValueError('Configuration or project exceeds size limit')
    def unique(pairs):
        result = {}
        for k, v in pairs:
            if k in result:
                raise ValueError('Duplicate JSON key')
            result[k] = v
        return result
    def invalid(value):
        raise ValueError('Non-finite JSON value')
    return json.loads(raw, object_pairs_hook=unique, parse_constant=invalid)


class Deployment:
    def __init__(self, path):
        self.path = Path(path)
        path = self.path
        cfg = read_json(path, 64 * 1024)
        if not isinstance(cfg, dict) or set(cfg) != {'version', 'project', 'epoch', 'monitors'} or type(cfg['version']) is not int or cfg['version'] != 1:
            raise ValueError('Invalid deployment manifest')
        epoch = cfg['epoch']
        if not isinstance(epoch, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z', epoch):
            raise ValueError('Expected UTC start with seconds and Z')
        t = datetime.fromisoformat(epoch)
        if not 2000 <= t.year <= 2099:
            raise ValueError('UTC start outside supported range')
        if not isinstance(cfg['project'], str) or not cfg['project']:
            raise ValueError('Expected local project path')
        self.project_path = path.parent / cfg['project']
        project = read_json(self.project_path, MAX_PROJECT)
        if not isinstance(project, dict) or type(project.get('version')) is not int or not 5 <= project['version'] <= 26:
            raise ValueError('Expected a HOLO project version 5–26')
        screens = project.get('screens')
        if not isinstance(screens, list) or not 1 <= len(screens) <= 20 or any(not isinstance(s, dict) or not isinstance(s.get('id'), str) or not re.fullmatch(r's[1-9][0-9]{0,3}', s['id']) for s in screens):
            raise ValueError('Invalid project screen list')
        ids = {s['id'] for s in screens}
        if len(ids) != len(screens):
            raise ValueError('Duplicate project screen ID')
        allowed = ROLES | {'compose:'+i for i in ids}
        self.monitors = {}
        if not isinstance(cfg['monitors'], list) or not 1 <= len(cfg['monitors']) <= 32:
            raise ValueError('Configure 1–32 monitors')
        for m in cfg['monitors']:
            if not isinstance(m, dict) or set(m) != {'id', 'label', 'role', 'offset', 'live'}:
                raise ValueError('Invalid monitor fields')
            key = m['id']
            if not isinstance(key, str) or not ID.fullmatch(key) or key in self.monitors:
                raise ValueError('Invalid or duplicate monitor ID')
            if not isinstance(m['label'], str) or not 1 <= len(m['label']) <= 64 or any(ord(c) < 32 for c in m['label']):
                raise ValueError('Invalid monitor label')
            if not isinstance(m['role'], str) or m['role'] not in allowed or type(m['offset']) is not int or not 0 <= m['offset'] <= 36000 or type(m['live']) is not bool:
                raise ValueError('Invalid monitor role, offset or live flag')
            self.monitors[key] = {**m, 'offset': m['offset'] if m['role'] == 'reel' else 0}
        self.epoch = epoch
        # Only the operator's manifest can arm polling. Ignore launch fields from saved projects.
        self.project = {k: v for k, v in project.items() if k not in {'syncLaunch', 'managedLaunch'}}
        self.serialized = json.dumps(self.project, ensure_ascii=True, allow_nan=False, separators=(',', ':'))
        if len(self.serialized.replace('<', r'\u003c').encode()) + 512 > MAX_PROJECT:
            raise ValueError('Serialised project exceeds size limit')

        identity = json.dumps([self.epoch, self.monitors], sort_keys=True, ensure_ascii=True)
        self.revision = hashlib.sha256((identity + self.serialized).encode()).hexdigest()

    def launch(self, key):
        m = self.monitors[key]
        project = dict(self.project, syncLaunch={'epoch': self.epoch, 'role': m['role'], 'offset': m['offset']}, managedLaunch={'id': key, 'live': m['live'], 'revision': self.revision})
        data = json.dumps(project, ensure_ascii=True, allow_nan=False, separators=(',', ':')).replace('<', r'\u003c')
        if len(data.encode()) > MAX_PROJECT:
            raise ValueError('Managed project exceeds size limit')
        return data

    def page(self, key, template):
        data = self.launch(key)
        marker = '<script>\n'
        if template.count(marker) != 1:
            raise ValueError('Unsupported application template')
        return template.replace(marker, '<script id="embeddedProject" type="application/json">'+data+'</script>\n'+marker, 1).encode('utf-8')

    def directory(self, presence=None, warning=False):
        presence = presence or {}
        rows = ''.join(f'<tr><td><a href="/monitor/{k}">{escape(m["label"])}</a></td><td>{escape(m["role"])}</td><td>{m["offset"]} s</td><td>{"On" if m["live"] else "Off"}</td><td>{escape(presence.get(k, "Not seen"))}</td></tr>' for k, m in self.monitors.items())
        notice = 'Configuration rejected; last accepted revision retained.' if warning else 'Configuration accepted.'
        return ('''<!doctype html><html lang="en-GB"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><meta http-equiv="refresh" content="10"><title>HOLO Monitor directory</title><style>body{font:16px system-ui;background:#0b1316;color:#c7e1e5;margin:2rem}a{color:#9dd9e8}table{border-collapse:collapse;width:100%}td,th{text-align:left;padding:.75rem;border-bottom:1px solid #45616a}</style><h1>HOLO//TERMINAL monitor directory</h1><p>Browser check-ins only; not proof of physical display or recorder health.</p><p>''' + notice + ' Revision: '+self.revision[:12]+'</p><p>Shared UTC: ' + escape(self.epoch) + '</p><table><thead><tr><th>Monitor</th><th>Role</th><th>Offset</th><th>Shared feed</th><th>Last check-in</th></tr></thead><tbody>'+rows+'</tbody></table><p>Managed kiosk displays check for updates. Workshop and portable files do not auto-update.</p><p><a href="/">Open workshop</a></p></html>').encode('utf-8')


class DeploymentRuntime:
    """One accepted deployment and one transient check-in per configured ID."""
    def __init__(self, deployment):
        self.current = deployment
        self.lock = threading.RLock()
        self.seen = {}
        self.warning = False
        self.next_check = 0
        self.signature = None  # Verify the files again on the first request.

    @staticmethod
    def _signature(deployment):
        def sig(path):
            st = path.stat()
            return st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns
        return sig(deployment.path), sig(deployment.project_path)

    def refresh(self, now):
        if now < self.next_check:
            return
        self.next_check = now + 3
        try:
            try:
                unchanged = self._signature(self.current) == self.signature
            except OSError:
                unchanged = False
            if unchanged and not self.warning:
                return
            # Compare both inputs before/after parsing, including a newly selected project.
            manifest_before = self.current.path.stat()
            candidate = Deployment(self.current.path)
            signature = self._signature(candidate)
            if (manifest_before.st_ino, manifest_before.st_size, manifest_before.st_mtime_ns, manifest_before.st_ctime_ns) != signature[0][1:]:
                raise ValueError('Manifest changed while reading')
            # A second bounded read is intentional only on changed inputs. Reject a moving target.
            confirmed = Deployment(self.current.path)
            if candidate.revision != confirmed.revision or signature != self._signature(confirmed):
                raise ValueError('Deployment changed while reading')
            self.current = confirmed
            self.signature = signature
            self.seen = {k:v for k,v in self.seen.items() if k in confirmed.monitors}
            self.warning = False
        except (OSError, ValueError, OverflowError, RecursionError):
            self.warning = True

    def snapshot(self):
        with self.lock:
            self.refresh(time.monotonic())
            return self.current

    def heartbeat(self, key, revision, now=None):
        with self.lock:
            now = time.monotonic() if now is None else now
            self.refresh(now)
            if key not in self.current.monitors:
                return None
            self.seen[key] = (now, revision)
            return {'revision':self.current.revision, 'configurationWarning':self.warning}

    def readiness(self, key):
        # Unlike a heartbeat, a supervisor probe must never update presence.
        with self.lock:
            now = time.monotonic()
            self.refresh(now)
            if key not in self.current.monitors:
                return None
            last = self.seen.get(key)
            return {'version': 1, 'id': key, 'revision': self.current.revision,
                    'configurationWarning': self.warning,
                    'lastCheckinAgeMs': None if last is None else max(0, int((now-last[0])*1000))}

    def directory(self):
        with self.lock:
            now = time.monotonic()
            self.refresh(now)
            presence = {}
            for key, (stamp, revision) in self.seen.items():
                age = max(0, int(now-stamp))
                state = 'Checking in' if age < 20 else 'Late' if age < 60 else 'Not responding'
                if revision != self.current.revision:
                    state += ' / previous revision'
                presence[key] = f'{state} ({age}s ago)'
            return self.current.directory(presence, self.warning)
