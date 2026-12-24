"""Paint the worlds in this folder. Original planets with a late-1970s matte-painting feel.

    pip install numpy pillow
    python planets/make_planets.py            # all of them
    python planets/make_planets.py karsh      # just one

Everything is sampled on a sphere, so there's no seam down the back and no pinched poles.
Change a seed and you get a different world of the same kind.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
W, H = 2048, 1024

lon = ((np.arange(W) + .5) / W * 2 - 1) * np.pi
lat = (.5 - (np.arange(H) + .5) / H) * np.pi
LON, LAT = np.meshgrid(lon.astype(np.float32), lat.astype(np.float32))
P = np.stack([np.cos(LAT) * np.sin(LON), np.sin(LAT), np.cos(LAT) * np.cos(LON)])


def lattice(ix, iy, iz, seed):
    n = (ix * 374761393 + iy * 668265263 + iz * 1274126177 + seed * 974711) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1103515245) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff).astype(np.float32) / 65535


def noise(p, seed):
    base = np.floor(p).astype(np.int64)
    f = (p - base).astype(np.float32)
    f = f * f * (3 - 2 * f)
    ix, iy, iz = base
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                weight = (f[0] if dx else 1 - f[0]) * (f[1] if dy else 1 - f[1]) * (f[2] if dz else 1 - f[2])
                out = out + weight * lattice(ix + dx, iy + dy, iz + dz, seed)
    return out


def fbm(scale, seed, octaves=6, p=None, warp=0.0):
    p = P if p is None else p
    if warp:
        p = p + warp * np.stack([fbm(scale, seed + 101 + i, 3, p) - .5 for i in range(3)])
    total, amp, norm = 0, 1.0, 0
    for i in range(octaves):
        total = total + amp * noise(p * scale * 2 ** i + 17.3 * i, seed + i)
        norm += amp
        amp *= .55
    return total / norm


def stretch(v):
    lo, hi = np.percentile(v[::4, ::4], [1, 99])
    return np.clip((v - lo) / (hi - lo), 0, 1)


def ramp(v, *stops):
    at = [s for s, _ in stops]
    cols = np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for _, c in stops], np.float32)
    return np.stack([np.interp(v, at, cols[:, k]) for k in range(3)], -1).astype(np.float32)


def blend(img, colour, amount):
    c = np.array([int(colour[i:i + 2], 16) for i in (0, 2, 4)], np.float32)
    a = np.clip(amount, 0, 1)[..., None]
    return img * (1 - a) + c * a


def smooth(lo, hi, v):
    t = np.clip((v - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def lines(v, width):
    """Thin wandering lines wherever a noise field crosses its middle."""
    return 1 - smooth(0, width, np.abs(v - .5))


def relief(img, height, strength):
    """Fake a low sun from the west, the way a matte painter would."""
    slope = np.roll(height, 3, 1) - np.roll(height, -3, 1) + np.roll(height, 2, 0) - np.roll(height, -2, 0)
    return img * np.clip(1 + slope * strength, .55, 1.45)[..., None]


def craters(img, seed, count, biggest, depth):
    rng = np.random.default_rng(seed)
    for _ in range(count):
        c = rng.normal(size=3)
        c /= np.linalg.norm(c)
        radius = biggest * rng.random() ** 3 + .006
        dot = P[0] * c[0] + P[1] * c[1] + P[2] * c[2]
        near = dot > np.cos(radius * 1.5)
        if not near.any():
            continue
        d = np.arccos(np.clip(dot[near], -1, 1)) / radius
        shade = 1 - depth * (d < .85) * (1 - d * .5) + depth * np.exp(-((d - 1) / .14) ** 2)
        img[near] *= shade[:, None]
    return img


def clouds(img, seed, amount, colour='e8e4dc'):
    swirl = stretch(fbm(2.6, seed, 6, P * np.array([1, 2.6, 1], np.float32)[:, None, None], warp=.55))
    return blend(img, colour, smooth(.55, .95, swirl) * amount)


def caps(img, start, seed, colour='e9eef0'):
    edge = np.abs(P[1]) + (fbm(5, seed, 5) - .5) * .25
    return blend(img, colour, smooth(start, start + .05, edge))


# ---- the worlds ----

def karsh():
    """Twin-sun desert: dune seas, rock shelves and a few old strikes."""
    land = stretch(fbm(1.7, 11, 7, warp=.5))
    img = ramp(land, (0, '8a5a30'), (.3, 'b98148'), (.6, 'd5a766'), (.85, 'e6c58a'), (1, 'f0dcb0'))
    drift = fbm(3, 12, 4)
    ripple = np.sin((P[1] * 1.3 + drift * .9) * 190)
    img = img * (1 + .07 * ripple * smooth(.35, .7, land))[..., None]
    rock = smooth(.62, .7, stretch(fbm(4.5, 13, 6, warp=.3)))
    img = blend(img, '6e442a', rock * .75)
    img = relief(img, fbm(9, 14, 5) * (.3 + rock), 2.2)
    img = blend(img, '5a3620', lines(fbm(3.2, 15, 6, warp=.4), .012) * .5)
    return craters(img, 16, 60, .07, .16)


def vell():
    """Ice world: snowfields split by blue crevasses, with a frozen ocean or two."""
    land = stretch(fbm(1.8, 21, 7, warp=.4))
    img = ramp(land, (0, '5d7f9e'), (.28, '8fb0c8'), (.42, 'c8d9e4'), (.7, 'e8eff3'), (1, 'ffffff'))
    img = relief(img, fbm(7, 22, 6), 1.8)
    img = blend(img, '3f6f98', lines(fbm(4, 23, 6, warp=.5), .016) * .75)
    img = blend(img, '6c98ba', lines(fbm(11, 24, 4, warp=.3), .02) * .4)
    return clouds(img, 25, .5, 'f4f7fa')


def obrin():
    """A planet that's all city: dark districts, lit avenues and nothing growing."""
    land = stretch(fbm(2.2, 31, 6, warp=.4))
    img = ramp(land, (0, '14181f'), (.45, '242b35'), (.75, '3a4049'), (1, '555a60'))
    cell = P * 46
    blocks = lattice(*np.floor(cell).astype(np.int64), 32)
    img = img * (.72 + .55 * blocks)[..., None]
    sprawl = smooth(.3, .75, stretch(fbm(3.5, 33, 5, warp=.5)))
    for scale, width, strength in [(5, .011, .95), (13, .016, .6), (34, .03, .35)]:
        img = blend(img, 'ffb65a', lines(fbm(scale, 34 + scale, 2, warp=.08), width) * sprawl * strength)
    sparks = (noise(P * 330, 35) > .73) & (noise(P * 70, 36) > .5)
    img = blend(img, 'ffdca0', sparks * sprawl * .8)
    img = blend(img, '9fd4e8', sparks * (noise(P * 25, 37) > .66) * .8)
    return caps(img, .93, 38, '6d7887')


def mirrow():
    """Swamp: murky water, drowned forest and mist that never lifts."""
    land = stretch(fbm(2.4, 41, 7, warp=.7))
    img = ramp(land, (0, '14201c'), (.38, '25372c'), (.45, '57603a'), (.65, '3d5230'), (1, '6f7d45'))
    img = blend(img, '101a18', lines(fbm(4.5, 42, 5, warp=.8), .02) * smooth(.4, .5, land) * .85)
    img = blend(img, '2a3320', smooth(.5, .7, stretch(fbm(14, 43, 4))) * smooth(.4, .5, land) * .6)
    img = relief(img, fbm(11, 44, 5), 1.2)
    mist = stretch(fbm(3.2, 45, 6, warp=.9))
    return blend(img, 'b9c2ac', smooth(.45, 1, mist) * .6)


def cinder():
    """Volcanic: black rock, glowing fissures and lakes of the stuff."""
    land = stretch(fbm(2, 51, 7, warp=.6))
    img = ramp(land, (0, '140d0c'), (.5, '2a1e1b'), (.8, '46342d'), (1, '6a574c'))
    img = relief(img, fbm(10, 52, 6), 2.4)
    crack = fbm(3.6, 53, 6, warp=.6)
    heat = smooth(.25, .75, stretch(fbm(1.6, 54, 4)))
    img = blend(img, '7a1d0c', lines(crack, .05) * heat * .8)
    img = blend(img, 'ff5a12', lines(crack, .018) * heat)
    img = blend(img, 'ffd36a', lines(crack, .006) * heat)
    lake = smooth(.2, .06, land)
    img = blend(img, 'e8480e', lake)
    img = blend(img, 'ffc04a', lake * smooth(.55, .75, stretch(fbm(9, 55, 4, warp=.5))))
    img = craters(img, 56, 40, .06, .2)
    return clouds(img, 57, .3, '5a4a44')


def thalass():
    """Ocean world: deep water, scattered island chains and big weather."""
    land = fbm(3.1, 61, 7, warp=.55)
    chains = stretch(land * .7 + .3 * (1 - np.abs(fbm(1.8, 62, 4) - .5) * 2))
    img = ramp(chains, (0, '081c3c'), (.55, '0f3a66'), (.74, '17607f'), (.8, '4fa3a0'), (.815, 'cdbd8c'),
               (.86, '4f7140'), (.93, '6b6a4a'), (1, 'd9d5cc'))
    img = relief(img, np.maximum(chains, .8) + fbm(12, 63, 4) * smooth(.8, .84, chains) * .2, 2.0)
    return caps(clouds(img, 64, .85), .9, 65)


def veyra():
    """Forest moon: endless canopy, rivers and a spine of bare mountains."""
    land = stretch(fbm(2.1, 71, 7, warp=.5))
    img = ramp(land, (0, '12323f'), (.22, '1d5560'), (.26, '24391f'), (.55, '34522a'), (.78, '557038'), (.92, '7a715c'), (1, 'cfccc4'))
    dry = smooth(.24, .3, land)
    canopy = noise(P * 190, 72) - .5
    img = img * (1 + .22 * canopy * dry)[..., None]
    img = blend(img, '2f6a78', lines(fbm(5, 73, 6, warp=.6), .009) * dry * smooth(.85, .6, land))
    img = relief(img, fbm(8, 74, 6) * dry * (.4 + land), 2.6)
    return clouds(img, 75, .55)


def haddo():
    """Gas giant: fat banded weather and a storm you could lose a planet in."""
    wobble = fbm(2.4, 81, 6, warp=.9) - .5
    fine = fbm(7, 82, 5, P * np.array([1, 5, 1], np.float32)[:, None, None], warp=.2) - .5
    band = P[1] + wobble * .17 + fine * .07
    v = .5 + .27 * np.sin(band * 17) + .16 * np.sin(band * 41 + 2) + .08 * np.sin(band * 97)
    img = ramp(np.clip(v, 0, 1), (0, '6b3f2c'), (.25, 'a3643c'), (.45, 'cf9a68'), (.62, 'e6cda4'), (.8, 'c3a487'), (1, 'f0e6d2'))
    dx = np.angle(np.exp(1j * (LON - .7))) * np.cos(LAT)
    dy = LAT + .36
    d = np.sqrt((dx / .34) ** 2 + (dy / .17) ** 2) + wobble * .5
    spiral = np.sin(d * 16 - np.arctan2(dy, dx) * 3)
    img = blend(img, 'a2412a', smooth(1.1, .7, d))
    img = blend(img, 'e8b48a', smooth(1.1, .5, d) * (spiral > .5) * .6)
    img = blend(img, 'f2e8d8', np.exp(-((d - 1.18) / .12) ** 2) * .7)
    return blend(img, '4a3a44', smooth(.7, .97, np.abs(P[1])) * .65)


def pell():
    """A dead grey moon, for going round the others."""
    land = stretch(fbm(2, 91, 7, warp=.3))
    img = ramp(land, (0, '45444a'), (.4, '6c6a6c'), (.7, '8d8a86'), (1, 'b9b5ad'))
    img = relief(img, fbm(14, 92, 5), 1.6)
    img = craters(img, 93, 420, .13, .22)
    return craters(img, 94, 6, .28, .12)


WORLDS = {f.__name__: f for f in (karsh, vell, obrin, mirrow, cinder, thalass, veyra, haddo, pell)}

if __name__ == '__main__':
    names = sys.argv[1:] or list(WORLDS)
    unknown = [n for n in names if n not in WORLDS]
    if unknown:
        sys.exit(f'No such world: {", ".join(unknown)}. Try: {", ".join(WORLDS)}')
    for name in names:
        grain = (noise(P * 620, 99) - .5) * 9
        picture = np.clip(WORLDS[name]() + grain[..., None], 0, 255).astype(np.uint8)
        Image.fromarray(picture, 'RGB').save(HERE / f'{name}.jpg', quality=88, optimize=True, progressive=True)
        print(name, 'done', flush=True)
