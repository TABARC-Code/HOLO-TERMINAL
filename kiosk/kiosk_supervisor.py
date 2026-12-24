#!/usr/bin/env python3
"""Supervise one assigned HOLO display on a trusted Linux graphical session."""
import argparse
from dataclasses import dataclass
import fcntl
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
import urllib.error

ID = re.compile(r'[a-z][a-z0-9-]{0,31}', re.ASCII)
REVISION = re.compile(r'[0-9a-f]{64}', re.ASCII)
MAX_STATUS = 4096
POLL = 5
RESTART_DELAY = 15
FRESH_MS = 20000
# Slow enough that a broken bridge can't chew through a data feed's daily allowance.
BRIDGE_DELAY = 60
BRIDGE_SCRIPT = Path(__file__).resolve().parents[1]/'mctl_bridge.py'


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


# Never route this loopback health query through environment proxy settings.
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())


def probe(port, monitor):
    url = f'http://127.0.0.1:{port}/api/monitors/v1/ready/{monitor}'
    try:
        with OPENER.open(url, timeout=4) as response:
            if response.status != 200 or response.headers.get_content_type() != 'application/json':
                return None
            raw = response.read(MAX_STATUS + 1)
        if len(raw) > MAX_STATUS:
            return None
        result = json.loads(raw)
        if not isinstance(result, dict) or type(result.get('version')) is not int or result['version'] != 1 or result.get('id') != monitor:
            return None
        if not isinstance(result.get('revision'), str) or not REVISION.fullmatch(result['revision']):
            return None
        age = result.get('lastCheckinAgeMs')
        if 'lastCheckinAgeMs' not in result or (age is not None and (type(age) is not int or age < 0)):
            return None
        if type(result.get('configurationWarning')) is not bool:
            return None
        return result
    except (OSError, ValueError, UnicodeError, urllib.error.URLError, RecursionError):
        return None


@dataclass
class Policy:
    """Clock-driven decisions, kept separate from browser and network operations."""
    fallback: bool = False
    watchdog: int = 90
    mode: str = 'idle'
    next_start: float = 0
    silent_since: float | None = None

    def step(self, now, status, alive):
        ready = status is not None
        if not alive and self.mode != 'idle':
            self.mode = 'idle'
            self.silent_since = None
            self.next_start = now + RESTART_DELAY
        if self.mode == 'idle':
            if now < self.next_start:
                return None
            if ready:
                return 'managed'
            if self.fallback:
                return 'fallback'
        elif self.mode == 'fallback':
            if ready:
                return 'managed'
        elif self.mode == 'managed':
            # A network/controller outage is not a crashed browser. Keep its reel.
            if not ready or not self.watchdog:
                self.silent_since = None
            elif status['lastCheckinAgeMs'] is not None and status['lastCheckinAgeMs'] < FRESH_MS:
                self.silent_since = None
            elif self.silent_since is None:
                self.silent_since = now
            elif now - self.silent_since >= self.watchdog:
                return 'restart'
        return None

    def started(self, mode, now):
        self.mode = mode
        self.silent_since = None
        self.next_start = now + RESTART_DELAY

    def failed(self, now):
        self.mode = 'idle'
        self.silent_since = None
        self.next_start = now + RESTART_DELAY


class Browser:
    def __init__(self, executable, directory):
        self.executable = executable
        self.directory = directory
        self.process = None
        self.profile = None

    def start(self, url):
        self.stop()
        self.profile = tempfile.TemporaryDirectory(prefix='chromium-', dir=self.directory,
                                                   ignore_cleanup_errors=True)  # Chromium's helpers can still be writing.
        args = [self.executable, '--kiosk', '--no-first-run', '--no-default-browser-check',
                '--user-data-dir=' + self.profile.name, url]
        try:
            self.process = subprocess.Popen(args, start_new_session=True)
        except BaseException:
            self.profile.cleanup()
            self.profile = None
            raise

    def alive(self):
        return self.process is not None and self.process.poll() is None

    def stop(self):
        proc, self.process = self.process, None
        if proc is not None:
            # Only signal the process group created by this supervisor.
            try:
                os.killpg(proc.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
            try:
                proc.wait(timeout=8)
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                proc.wait(timeout=3)
        if self.profile:
            self.profile.cleanup()
            self.profile = None


class Bridge:
    """A one-box kiosk runs its own controller, so look after that too."""
    def __init__(self, port, deployment, db=None, air=False):
        self.command = [sys.executable, str(BRIDGE_SCRIPT), '--port', str(port), '--deployment', str(deployment)]
        if db:
            self.command += ['--db', str(db)]
        if air:
            self.command.append('--air')
        self.process = None
        self.next_start = 0

    def alive(self):
        return self.process is not None and self.process.poll() is None

    def step(self, now, answering):
        """Start it if it's due. A controller that's already answering is left to get on with it."""
        if answering or self.alive() or now < self.next_start:
            return False
        self.stop()
        self.next_start = now + BRIDGE_DELAY
        self.process = subprocess.Popen(self.command, start_new_session=True)
        return True

    def stop(self):
        proc, self.process = self.process, None
        if proc is None or proc.poll() is not None:
            return
        proc.terminate()
        try:
            proc.wait(timeout=8)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=3)


def bridge_from(args):
    if not (args.air or args.deployment or args.db):
        return None
    if args.deployment is None:
        raise ValueError('--air and --db need --deployment, so the kiosk knows what to show')
    if not (args.air or args.db):
        raise ValueError('--deployment needs --air, --db, or both')
    for file in (args.deployment, args.db):
        if file is not None and not file.is_file():
            raise ValueError(f'No such file: {file}')
    return Bridge(args.port, args.deployment.resolve(), args.db and args.db.resolve(), args.air)


def executable(name):
    result = shutil.which(name) if name else next((path for candidate in ('chromium','chromium-browser','google-chrome') if (path := shutil.which(candidate))), None)
    if result is None:
        raise ValueError('Chromium executable not found; install it or use --browser')
    return result


def run(args):
    monitor = args.monitor
    if os.geteuid() == 0:
        raise ValueError('Run as the logged-in desktop user, not root')
    if not os.environ.get('DISPLAY') and not os.environ.get('WAYLAND_DISPLAY'):
        raise ValueError('No graphical session; run from the desktop autostart')
    browser_path = executable(args.browser)
    fallback = None
    if args.fallback:
        file = args.fallback.resolve(strict=True)
        if not file.is_file() or file.suffix.lower() not in ('.html', '.htm'):
            raise ValueError('Fallback must be an existing trusted local HTML file')
        fallback = file.as_uri()
    bridge = bridge_from(args)
    root = Path(os.environ.get('XDG_RUNTIME_DIR') or (Path.home()/'.local/state'))/'holo-terminal'/monitor
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    # Reject a shared or foreign-owned profile root. No other user's browser is touched.
    if root.is_symlink() or root.stat().st_uid != os.getuid() or root.stat().st_mode & 0o077:
        raise ValueError('Kiosk runtime directory must be private and owned by this user')
    with (root/'supervisor.lock').open('a') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError('A supervisor for this monitor is already running') from None
        stopped = threading.Event()
        def stop_signal(*unused):
            stopped.set()
        for sig in (signal.SIGTERM, signal.SIGINT):
            signal.signal(sig, stop_signal)
        policy = Policy(bool(fallback), args.watchdog)
        browser = Browser(browser_path, root)
        managed = f'http://127.0.0.1:{args.port}/monitor/{monitor}'
        last = None
        try:
            while not stopped.is_set():
                status = probe(args.port, monitor)
                if bridge is not None:
                    try:
                        if bridge.step(time.monotonic(), status is not None):
                            print(f'{monitor}: starting the bridge', flush=True)
                    except OSError as exc:
                        print(f'{monitor}: bridge launch failed: {exc}', flush=True)
                if stopped.is_set():
                    break
                state = 'controller ready' if status is not None else 'controller/assignment unavailable'
                if state != last:
                    print(f'{monitor}: {state}', flush=True)
                    last = state
                action = policy.step(time.monotonic(), status, browser.alive())
                if action:
                    mode = 'managed' if action == 'restart' else action
                    print(f'{monitor}: {action}', flush=True)
                    try:
                        browser.start(managed if mode == 'managed' else fallback)
                        policy.started(mode, time.monotonic())
                    except OSError as exc:
                        print(f'{monitor}: browser launch failed: {exc}', flush=True)
                        policy.failed(time.monotonic())
                stopped.wait(POLL)
        finally:
            browser.stop()
            if bridge is not None:
                bridge.stop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--monitor', required=True, help='Assigned monitor ID from the controller manifest')
    parser.add_argument('--port', type=int, default=8765, help='Controller or forwarded loopback port')
    parser.add_argument('--browser', help='Trusted Chromium executable (detected by default)')
    parser.add_argument('--fallback', type=Path, help='Optional trusted local portable HTML while controller unavailable at startup')
    parser.add_argument('--watchdog', type=int, default=90, help='Seconds of controller availability without fresh check-ins before restarting; 0 disables')
    parser.add_argument('--air', action='store_true', help='Start the bridge here, with live aircraft (needs --deployment)')
    parser.add_argument('--deployment', type=Path, help='Start the bridge here with this monitor list')
    parser.add_argument('--db', type=Path, help='MCTL recording for the bridge started here')
    args = parser.parse_args()
    if not ID.fullmatch(args.monitor) or not 1 <= args.port <= 65535 or (args.watchdog != 0 and not 60 <= args.watchdog <= 600):
        parser.error('Invalid monitor ID, port or watchdog (0 or 60–600 seconds)')
    try:
        run(args)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
