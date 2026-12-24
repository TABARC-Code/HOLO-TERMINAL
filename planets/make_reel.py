"""Rebuild examples/planet-reel.json from the pictures in this folder. Needs Pillow."""
import base64
import io
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
# file name, what the screen calls it, the description line, phosphor
WORLDS = [
    ('karsh', 'KARSH', 'DESERT / TWIN SUNS / WATER SCARCE', 'amber'),
    ('vell', 'VELL', 'ICE / CREVASSE FIELDS / SHELTER ADVISED', 'ice'),
    ('obrin', 'OBRIN', 'CITY WORLD / TRAFFIC HEAVY', 'ice'),
    ('mirrow', 'MIRROW', 'SWAMP / SENSORS UNRELIABLE', 'green'),
    ('cinder', 'CINDER', 'VOLCANIC / LANDING NOT ADVISED', 'amber'),
    ('thalass', 'THALASS', 'OCEAN / ISLAND PORTS', 'ice'),
    ('veyra', 'VEYRA', 'FOREST MOON / CANOPY UNBROKEN', 'green'),
    ('haddo', 'HADDO', 'GAS GIANT / STORM PERSISTENT', 'amber'),
]


def part(kind, x, y, w, h, caption=''):
    return {'kind': kind, 'x': x, 'y': y, 'w': w, 'h': h, 'caption': caption, 'font': 'mono'}


screens, assets = [], []
for number, (stem, name, blurb, theme) in enumerate(WORLDS, 1):
    picture = Image.open(ROOT/'planets'/f'{stem}.jpg').resize((1024, 512), Image.LANCZOS)
    buffer = io.BytesIO()
    picture.save(buffer, 'JPEG', quality=85, optimize=True)
    assets.append({'id': f'a{stem}', 'type': 'map',
                   'data': 'data:image/jpeg;base64,' + base64.b64encode(buffer.getvalue()).decode()})
    screens.append({'id': f's{number}', 'name': name,
                    'style': {'theme': theme, 'designation': f'SURVEY {number:02d}', 'font': '', 'mapMode': 'custom', 'mapId': f'a{stem}'},
                    'parts': [part('planet', 55, 155, 650, 490), part('label', 745, 175, 400, 50, name),
                              part('label', 745, 235, 400, 40, blurb), part('wave', 745, 320, 390, 130, 'SURFACE RETURN'),
                              part('radar', 800, 470, 280, 170)]})

project = {'version': 26, 'parts': screens[0]['parts'], 'screens': screens, 'activeScreen': 's1',
           'transition': 'fade', 'interruption': {'enabled': False, 'mode': 'alert', 'every': 60, 'duration': 5},
           'sequence': [{'mode': f'compose:{s["id"]}', 'seconds': 25} for s in screens], 'mapId': None, 'fontId': None,
           'assets': assets, 'layout': 'compose', 'theme': 'ice', 'name': 'SECTOR SURVEY', 'font': 'mono',
           'speed': '0.6', 'glow': '3', 'scan': True, 'cycle': True, 'format': 'native', 'stack': False,
           'air': True, 'airLabels': 'settle', 'trail': '0', 'beam': False}
(ROOT/'examples'/'planet-reel.json').write_text(json.dumps(project, separators=(',', ':')) + '\n')
