"""Live traffic: a polite fetcher, a tidy endpoint, and marks that land where the aircraft really are."""
import http.client
import io
import json
import sys
import threading
import urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from air_feed import AirFeed, contacts, PER_HUB  # noqa: E402
from mctl_bridge import server  # noqa: E402

plane = {'hex': 'abc123', 'flight': 'BAW1 <b>', 'lat': 51.47, 'lon': -0.45, 'alt_baro': 1000,
         'track': 270, 'gs': 180, 'baro_rate': 1200, 'seen_pos': 5}
rows = contacts({'ac': [plane, {'hex': 'nowhere'}, {'hex': 'x', 'lat': 99, 'lon': 0}, 'junk',
                        {**plane, 'hex': 'gnd', 'alt_baro': 'ground', 'gs': float('nan')}]}, 1000)
assert rows == [['abc123', 'BAW1b', 51.47, -0.45, 305, 270, 180, 1200, 0, 995],
                ['gnd', 'BAW1b', 51.47, -0.45, 0, 270, 0, 1200, 1, 995]], rows
assert len(contacts({'ac': [{**plane, 'hex': f'{i:06x}'} for i in range(1000)]}, 0)) == PER_HUB
for bad in [None, [], {'ac': None}]:
    try:
        contacts(bad, 0)
        raise AssertionError('accepted ' + repr(bad))
    except ValueError:
        pass

# Nobody watching, nothing asked. Watched: a quick first lap, then slowly.
now = [1000.0]
asked = []
replies = []


def fetch(lat, lon):
    asked.append((lat, lon))
    reply = replies.pop(0) if replies else {'ac': [{**plane, 'lat': lat, 'lon': lon, 'hex': f'{len(asked):06x}'}]}
    if isinstance(reply, Exception):
        raise reply
    return reply


feed = AirFeed(hubs=[(1, 2), (3, 4)], every=200, fetch=fetch, clock=lambda: now[0])
assert not feed.step() and not asked
feed.watched_at = now[0]
assert feed.step() and not feed.step()
now[0] += 2
assert feed.step() and asked == [(1, 2), (3, 4)]
now[0] += 199
assert not feed.step()
now[0] += 1
replies.append(urllib.error.HTTPError('u', 429, 'slow down', {'Retry-After': '900'}, io.BytesIO()))
assert feed.step() and feed.error == 'HTTP 429' and len(feed.rows) == 2
feed.watched_at = now[0] = now[0] + 899
assert not feed.step()
feed.watched_at = now[0] = now[0] + 1
for failure in [OSError('down'), http.client.IncompleteRead(b''), {'nonsense': 1}]:
    replies.append(failure)
    assert feed.step() and feed.error
    feed.watched_at = now[0] = now[0] + 200
now[0] += 601
assert not feed.step()  # everybody's gone home
feed.fetch = None
now[0] += 4000
assert json.loads(feed.read())['rows'] == []  # nothing older than an hour

# The endpoint, with and without the feed, and with no recording at all.
fake = AirFeed(hubs=[(51.5, -0.1)], fetch=lambda lat, lon: {'ac': [plane]})
fake.watched_at = fake.clock()
fake.step()
for air, expected in [(fake, 200), (None, 404)]:
    httpd = server(None, 0, air=air)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    conn = http.client.HTTPConnection('127.0.0.1', httpd.server_port, timeout=5)

    def get(path, headers={}):
        conn.request('GET', path, headers=headers)
        reply = conn.getresponse()
        return reply.status, reply.read()

    status, body = get('/api/air/v1/snapshot')
    assert status == expected, status
    if air:
        assert json.loads(body)['rows'][0][0] == 'abc123'
        assert get('/api/air/v1/snapshot', {'Origin': 'http://evil.example'})[0] == 403
    conn.close()
    conn = http.client.HTTPConnection('127.0.0.1', httpd.server_port, timeout=5)
    assert get('/api/mctl/v1/snapshot')[0] == 503
    httpd.shutdown()
    httpd.server_close()

from playwright.sync_api import sync_playwright  # noqa: E402

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    page = browser.new_page()
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text())
    run = page.evaluate
    assert not page.is_checked('#air') and page.input_value('#airLabels') == 'settle'
    # One aircraft heading due east on the equator, heard a minute ago.
    run('''()=>setAirData({version:1,error:'',rows:[['abc123','TEST1',0,0,0,90,600,0,0,Date.now()/1000-60],['bad',1,2]]})''')
    assert run('airRows.length') == 1
    moved = run('airMove(airRows[0],60)')
    assert abs(moved['lat']) < 1e-9 and abs(moved['lon'] - 600*.514444*60/6371000) < 1e-6
    # The frame loop can't run mid-evaluate, so borrow the real canvas and count lit pixels.
    drawn = '''()=>{let keep=angle;angle=0;x.save();try{x.setTransform(1,0,0,1,0,0);x.clearRect(0,0,400,400);drawAirGlobe(200,200,150);
      return x.getImageData(0,0,400,400).data.reduce((n,v,i)=>n+(i%4===3&&v>0),0)}finally{x.restore();angle=keep}}'''
    assert run(drawn) == 0, 'drew while switched off'
    page.check('#air')
    assert run(drawn) > 0
    assert 'mctl_bridge.py' in page.inner_text('#airStatus')
    note = run('airNote()')
    assert note.startswith('AIR / ADSB.LOL / 1 CONTACTS / '), note
    run("setAirData({version:1,error:'HTTP 429',rows:[['o','OLD',0,0,0,0,0,0,0,1]]})")
    assert run('airNote()') == 'AIR / ADSB.LOL / NO SIGNAL / HTTP 429'
    # Shuttles stay between the worlds they're given, and need two of them.
    run('''()=>{setAirData({version:1,rows:Array.from({length:200},(_,i)=>['s'+i,'',0,0,9000,0,400,0,0,Date.now()/1000])});
      drawShuttles([[10,10],[200,100]],3);drawShuttles([[1,1]]);drawShuttles([])}''')
    # Glyphs differ between aircraft, and every style draws without falling over.
    for style in ['settle', 'glyphs', 'plain', 'none']:
        page.select_option('#airLabels', style)
        assert run(drawn) > 0
    saved = run('state()')
    assert saved['air'] is True and saved['airLabels'] == 'none'
    del saved['air'], saved['airLabels']
    run('async s=>{await apply(s)}', saved)
    assert not page.is_checked('#air') and page.input_value('#airLabels') == 'settle'
    assert not errors, errors
    browser.close()
print('air ok')
