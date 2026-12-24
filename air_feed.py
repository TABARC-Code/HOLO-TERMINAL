"""Live aircraft for the display, from adsb.lol (ODbL): https://www.adsb.lol/

The server allows about 500 requests a day, so this asks for one region at a time,
slowly, and only while a screen is actually watching.
"""
import http.client
import json
import math
import threading
import time
import urllib.error
import urllib.request

# Busy places, spread about, so there's usually something on whichever side you're looking at.
HUBS = [(51.5, -0.1), (40.7, -74.0), (34.0, -118.2), (25.2, 55.3),
        (35.6, 139.8), (1.35, 103.8), (-23.5, -46.6), (-33.9, 151.2),
        (28.6, 77.1), (-26.1, 28.2), (31.2, 121.3), (19.4, -99.1), (55.6, 37.6), (21.3, -157.9)]
URL = 'https://api.adsb.lol/v2/lat/{}/lon/{}/dist/250'
MAX_BYTES = 4 * 1024 * 1024
PER_HUB = 200
KEEP_SECONDS = 3600
WATCHED_SECONDS = 600


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def download(lat, lon):
    request = urllib.request.Request(URL.format(lat, lon), headers={'User-Agent': 'HOLO-TERMINAL'})
    with urllib.request.build_opener(NoRedirect()).open(request, timeout=15) as reply:
        body = reply.read(MAX_BYTES + 1)
    if len(body) > MAX_BYTES:
        raise ValueError('Aircraft reply too large')
    return json.loads(body)


def number(value, low, high, default=None):
    if type(value) in (int, float) and math.isfinite(value) and low <= value <= high:
        return value
    return default


def contacts(payload, now):
    """Rows of [hex, callsign, lat, lon, altitude m, track, speed kt, climb ft/min, on ground, seen]."""
    rows = []
    listed = payload.get('ac') if isinstance(payload, dict) else None
    if not isinstance(listed, list):
        raise ValueError('Unexpected aircraft reply')
    for item in listed:
        if not isinstance(item, dict):
            continue
        key, lat, lon = item.get('hex'), number(item.get('lat'), -90, 90), number(item.get('lon'), -180, 180)
        if not isinstance(key, str) or not 1 <= len(key) <= 8 or lat is None or lon is None:
            continue
        ground = item.get('alt_baro') == 'ground'
        feet = 0 if ground else number(item.get('alt_baro'), -2000, 100000, 0)
        flight = item.get('flight')
        flight = ''.join(c for c in flight if c.isalnum() or c == '-')[:8] if isinstance(flight, str) else ''
        rows.append([key, flight, round(lat, 4), round(lon, 4), round(max(0, feet) * 0.3048),
                     round(number(item.get('track'), 0, 360, number(item.get('true_heading'), 0, 360, 0))),
                     round(number(item.get('gs'), 0, 2000, 0)), round(number(item.get('baro_rate'), -20000, 20000, 0)),
                     int(ground), round(now - number(item.get('seen_pos'), 0, KEEP_SECONDS, 0))])
    # Take an even spread, rather than whoever happens to be first in the list.
    rows.sort()
    step = max(1, math.ceil(len(rows) / PER_HUB))
    return rows[::step]


class AirFeed:
    def __init__(self, hubs=HUBS, every=200, fetch=download, clock=time.time):
        self.hubs, self.every, self.fetch, self.clock = list(hubs), every, fetch, clock
        self.lock = threading.Lock()
        self.rows = {}
        self.turn = 0
        self.next_at = 0
        self.watched_at = None
        self.thread = None
        self.error = ''

    def step(self):
        """Fetch one region if it's due and somebody's looking. Returns True if it asked."""
        now = self.clock()
        if self.watched_at is None or now - self.watched_at > WATCHED_SECONDS or now < self.next_at:
            return False
        lat, lon = self.hubs[self.turn % len(self.hubs)]
        # The first lap is quick, so the planet isn't empty for half an hour.
        wait = 2 if self.turn + 1 < len(self.hubs) else self.every
        try:
            found = contacts(self.fetch(lat, lon), now)
        except urllib.error.HTTPError as problem:
            after = problem.headers.get('Retry-After', '') if problem.headers else ''
            self.error = f'HTTP {problem.code}'
            if problem.code == 429:
                wait = min(86400, int(after)) if after.isdigit() else 3600
            self.next_at = now + max(wait, self.every)
            return True
        except (OSError, ValueError, RecursionError, http.client.HTTPException) as problem:
            self.error = type(problem).__name__
            self.next_at = now + self.every
            return True
        with self.lock:
            for row in found:
                self.rows[row[0]] = row
            self.rows = {k: v for k, v in self.rows.items() if now - v[9] < KEEP_SECONDS}
        self.error = ''
        self.turn += 1
        self.next_at = now + wait
        return True

    def run(self):
        while True:
            self.step()
            time.sleep(1)

    def read(self):
        now = self.clock()
        self.watched_at = now
        if self.thread is None and self.fetch is not None:
            self.thread = threading.Thread(target=self.run, daemon=True)
            self.thread.start()
        with self.lock:
            rows = [r for r in self.rows.values() if now - r[9] < KEEP_SECONDS]
        return json.dumps({'version': 1, 'source': 'adsb.lol', 'error': self.error, 'rows': rows},
                          separators=(',', ':'), allow_nan=False).encode()
