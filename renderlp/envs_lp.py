"""Low-poly habitats, all scaled by E (creature length / 3.5). Creature stands at the origin."""
import math
import numpy as np
from engine import *

PALETTES = {
    'grass':   dict(ground=['#78a24c', '#83ad55', '#6f9846', '#8ab35c'], sky=(0.72, 0.84, 0.86), fog=(0.70, 0.82, 0.80), leaf='#4f8a3c', trunk='#7d5b3c'),
    'savanna': dict(ground=['#c2b061', '#b8a556', '#cbb96b', '#a99a50'], sky=(0.88, 0.84, 0.70), fog=(0.86, 0.80, 0.64), leaf='#6b8a35', trunk='#6f5236'),
    'forest':  dict(ground=['#5f8a3e', '#6a9446', '#577f39', '#73994d'], sky=(0.70, 0.80, 0.72), fog=(0.62, 0.74, 0.64), leaf='#3f7a35', trunk='#7d5b3c'),
    'jungle':  dict(ground=['#5a8f3a', '#66a043', '#4f8434', '#70a84a'], sky=(0.68, 0.80, 0.70), fog=(0.58, 0.74, 0.60), leaf='#2f7a34', trunk='#6f4f33'),
    'desert':  dict(ground=['#e0b878', '#d6ad6c', '#e6c184', '#cfa565'], sky=(0.90, 0.84, 0.72), fog=(0.92, 0.84, 0.70), leaf='#6a9a4a', trunk='#8a6a48'),
    'river':   dict(ground=['#6f9a48', '#7aa652', '#668c42', '#82ad5a'], sky=(0.72, 0.84, 0.86), fog=(0.66, 0.80, 0.80), leaf='#3f7a35', trunk='#7d5b3c', water='#4a9ac0'),
    'swamp':   dict(ground=['#5d7a3c', '#667f42', '#55713a', '#6e8848'], sky=(0.66, 0.74, 0.66), fog=(0.56, 0.66, 0.56), leaf='#3f6a32', trunk='#5f4a33', water='#4d6e4a'),
    'coast':   dict(ground=['#e6d29a', '#dcc88e', '#ead9a6', '#d4bf86'], sky=(0.76, 0.88, 0.94), fog=(0.74, 0.86, 0.92), leaf='#5a8a45', trunk='#7d5b3c', water='#3f9ccf'),
    'snow':    dict(ground=['#eef3f6', '#e4ecf1', '#f6f9fb', '#dbe5ec'], sky=(0.80, 0.86, 0.92), fog=(0.84, 0.88, 0.93), leaf='#2f5a3c', trunk='#5f4a33'),
    'ocean':   dict(ground=['#d9c99a', '#cfbf8e', '#e0d2a6', '#c6b585'], sky=(0.12, 0.42, 0.62), fog=(0.10, 0.40, 0.58), leaf='#3f8a4a', trunk='#7d5b3c'),
}

def env_light(env, warm=False):
    pal = PALETTES[env]
    if env == 'ocean':
        d = dict(sun_col=(0.55, 0.75, 0.85), sky_col=(0.35, 0.6, 0.75), gnd_col=(0.2, 0.35, 0.45), sky=pal['sky'], fog=pal['fog'], fog_near=4, fog_far=40, sun_dir=(-0.2, -0.95, -0.25))
    else:
        d = dict(sun_col=(0.9, 0.84, 0.72), sky_col=(0.66, 0.72, 0.70), gnd_col=(0.45, 0.45, 0.36), sky=pal['sky'], fog=pal['fog'], fog_near=12, fog_far=80, sun_dir=(-0.5, -0.75, -0.42))
        if env == 'snow': d.update(sun_col=(0.85, 0.85, 0.9), sky_col=(0.75, 0.8, 0.86), gnd_col=(0.7, 0.72, 0.78))
    if warm:
        d.update(sun_col=(1.0, 0.62, 0.38), sky_col=(0.62, 0.48, 0.52), gnd_col=(0.38, 0.3, 0.3), sky=(0.98, 0.66, 0.42), fog=(0.96, 0.62, 0.42), sun_dir=(-0.85, -0.28, -0.45))
    return d

def build_env(env, E, seed=1):
    rng = np.random.default_rng(seed)
    pal = PALETTES[env]
    G = [hexc(c) for c in pal['ground']]
    R_ = 26 * E
    water_x = None
    if env in ('river', 'swamp', 'coast'): water_x = -2.6 * E
    def h(x, z):
        b = 0.12 * E * math.sin(x / (3 * E) + z / (4 * E)) + 0.08 * E * math.cos(z / (2.5 * E) - x / (5 * E))
        if env == 'desert': b += 0.5 * E * math.sin(x / (6 * E) + 1) * math.sin(z / (7 * E))
        d = math.hypot(x, z)
        b *= min(1.0, d / (4 * E))
        if water_x is not None and x < water_x: b -= 0.35 * E
        return b
    step = 1.1 * E
    xs = np.arange(-R_, R_ + step, step); zs = np.arange(-R_, R_ * 0.6 + step, step)
    verts = {}; V_ = []; F = []; C = []
    for i, x in enumerate(xs):
        for j, z in enumerate(zs):
            jx = rng.uniform(-0.25, 0.25) * step if 0 < i < len(xs) - 1 else 0
            jz = rng.uniform(-0.25, 0.25) * step if 0 < j < len(zs) - 1 else 0
            X, Z = x + jx, z + jz; verts[(i, j)] = len(V_); V_.append((X, h(X, Z), Z))
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            a, b, c, d = verts[(i, j)], verts[(i + 1, j)], verts[(i + 1, j + 1)], verts[(i, j + 1)]
            for tri in ((a, c, b), (a, d, c)):
                F.append(tri); C.append(G[rng.integers(0, 4)] * rng.uniform(0.96, 1.04))
    parts = [soup(V_, F, np.array(C, np.float32))]
    if water_x is not None:
        wcol = hexc(pal['water'])
        parts.append(xform(box(R_, 0.02, R_ * 2, wcol), T(water_x - R_ / 2, -0.12 * E, 0)))
    leaf = hexc(pal['leaf']); trunk = hexc(pal['trunk'])
    def clear(x, z, r=5.0): return math.hypot(x, z) > r * E
    def place_n(n, rmin, rmax, fn):
        k = 0; tries = 0
        while k < n and tries < n * 40:
            tries += 1
            a = rng.uniform(0, 2 * math.pi); d = rng.uniform(rmin, rmax) * E
            x, z = math.cos(a) * d, math.sin(a) * d * 0.9
            if water_x is not None and x < water_x + 0.5 * E: continue
            if z > -2.5 * E and math.hypot(x, z) < 16 * E: continue   # keep the camera side clear
            parts.append(fn(x, h(x, z), z)); k += 1
    if env == 'ocean':
        def weed(x, y, z):
            pts = []; H_ = rng.uniform(1.5, 4.0) * E
            for k in range(7): pts.append((x + 0.15 * E * math.sin(k), y + H_ * k / 6, z + 0.1 * E * math.cos(k * 1.3)))
            return tube(pts, np.linspace(0.12, 0.03, 7) * E, np.tile(hexc('#3f8a4a') * rng.uniform(0.8, 1.2), (7, 1)), seg=5)
        def coral(x, y, z):
            col = hexc(['#e0705a', '#f09a5a', '#c85a8a', '#f2c25a'][rng.integers(0, 4)])
            return merge(*[xform(icosphere(rng.uniform(0.3, 0.7) * E, col, sub=1, noise=0.25, rng=rng), T(x + rng.uniform(-0.4, 0.4) * E, y + rng.uniform(0, 0.4) * E, z + rng.uniform(-0.4, 0.4) * E)) for _ in range(3)])
        def rockf(x, y, z): return xform(icosphere(rng.uniform(0.6, 1.6) * E, hexc('#7d8a8a'), sub=1, noise=0.3, rng=rng, jitter=0.08, sy=0.6), T(x, y, z))
        place_n(90, 4, 24, weed); place_n(40, 4, 22, coral); place_n(30, 5, 24, rockf)
        return merge(*parts), h
    def tree(x, y, z):
        H_ = rng.uniform(5, 9) * E; r = rng.uniform(0.18, 0.35) * E
        out = [xform(cyl(r * 1.3, r, H_, 7, trunk * rng.uniform(0.9, 1.1)), T(x, y - 0.1 * E, z))]
        if env == 'snow':
            for k in range(4):
                rr = (2.2 - 0.45 * k) * E
                out.append(xform(cyl(rr, 0.0, 1.8 * E, 8, leaf * rng.uniform(0.9, 1.1)), T(x, y + 1.2 * E + k * 1.2 * E, z)))
                out.append(xform(cyl(rr * 0.7, 0.0, 0.6 * E, 8, hexc('#f4f8fa')), T(x, y + 2.2 * E + k * 1.2 * E, z)))
            return merge(*out)
        if env == 'savanna':
            out = [xform(cyl(r, r * 0.8, H_ * 0.6, 6, trunk), T(x, y, z)),
                   xform(icosphere(2.4 * E, leaf * rng.uniform(0.9, 1.1), sub=1, noise=0.2, rng=rng, sy=0.32, jitter=0.08), T(x, y + H_ * 0.62, z))]
            return merge(*out)
        if env == 'desert':
            c = hexc('#5f9a4a')
            out = [xform(cyl(0.35 * E, 0.3 * E, 2.5 * E, 8, c), T(x, y, z)), xform(icosphere(0.3 * E, c, sub=1), T(x, y + 2.5 * E, z))]
            for s in (-1, 1):
                out.append(xform(cyl(0.2 * E, 0.18 * E, 0.9 * E, 7, c), chain(T(x + s * 0.3 * E, y + 1.1 * E, z), Rz(-s * 1.2))))
                out.append(xform(cyl(0.18 * E, 0.16 * E, 0.8 * E, 7, c), T(x + s * 1.0 * E, y + 1.35 * E, z)))
            return merge(*out)
        for k in range(4):
            a = rng.uniform(0, 6.28)
            out.append(xform(icosphere(rng.uniform(1.6, 2.6) * E, leaf * rng.uniform(0.85, 1.12), sub=1, noise=0.18, rng=rng, sy=0.75, jitter=0.08),
                             T(x + math.cos(a) * 1.2 * E, y + H_ - rng.uniform(0, 1.5) * E, z + math.sin(a) * 1.2 * E)))
        return merge(*out)
    def bush(x, y, z):
        col = leaf * rng.uniform(0.95, 1.25)
        if env == 'snow': col = hexc('#dfe8ee')
        if env == 'desert': col = hexc('#b8a06a')
        return merge(*[xform(icosphere(rng.uniform(0.4, 0.9) * E, col, sub=1, noise=0.2, rng=rng, sy=0.75, jitter=0.1), T(x + rng.uniform(-0.5, 0.5) * E, y + 0.3 * E, z + rng.uniform(-0.5, 0.5) * E)) for _ in range(3)])
    def rock(x, y, z): return xform(icosphere(rng.uniform(0.3, 1.0) * E, hexc('#8c918a') * rng.uniform(0.9, 1.1), sub=1, noise=0.25, rng=rng, sy=0.6, jitter=0.07), T(x, y, z))
    def grass(x, y, z):
        col = hexc('#7ab04a') if env not in ('savanna', 'desert', 'snow') else hexc('#c9b66a')
        return merge(*[xform(cyl(0.05 * E, 0.0, rng.uniform(0.4, 0.9) * E, 3, col * rng.uniform(0.85, 1.1), caps=False),
                             chain(T(x + rng.uniform(-0.3, 0.3) * E, y, z + rng.uniform(-0.3, 0.3) * E), Rx(rng.uniform(-0.3, 0.3)), Rz(rng.uniform(-0.3, 0.3)))) for _ in range(6)])
    def fern(x, y, z):
        out = []
        for k in range(8):
            a = 2 * math.pi * k / 8; L = rng.uniform(0.8, 1.3) * E
            v = [(0, 0, 0), (0.12 * E, 0.25 * L, 0.4 * L), (-0.12 * E, 0.25 * L, 0.4 * L), (0, 0.2 * L, 0.95 * L)]
            out.append(xform(soup(v, [(0, 1, 2), (1, 3, 2)], hexc('#3e8f3a') * rng.uniform(0.85, 1.15)), chain(T(x, y, z), Ry(a), Rx(-0.2))))
        return merge(*out)
    def flowers(x, y, z):
        col = hexc(['#d8362f', '#f2c230', '#e86aa0', '#ffffff'][rng.integers(0, 4)])
        return merge(*[xform(icosphere(0.07 * E, col, sub=0), T(x + rng.uniform(-0.4, 0.4) * E, y + 0.3 * E, z + rng.uniform(-0.4, 0.4) * E)) for _ in range(5)])
    ntrees = {'grass': 14, 'savanna': 10, 'forest': 46, 'jungle': 52, 'desert': 14, 'river': 22, 'swamp': 26, 'coast': 8, 'snow': 30}[env]
    place_n(ntrees, 7, 25, tree)
    place_n(70 if env not in ('desert', 'snow') else 30, 5, 22, bush)
    place_n(40, 5, 22, rock)
    if env not in ('snow',): place_n(110, 4.5, 20, grass)
    if env in ('forest', 'jungle', 'swamp', 'river'): place_n(60, 5, 20, fern)
    if env in ('grass', 'forest', 'jungle', 'river'): place_n(30, 5, 18, flowers)
    return merge(*parts), h

def eat_plant(env, E):
    if env == 'ocean':
        return merge(*[tube([(x, 0, z), (x + 0.05 * E, 0.5 * E, z), (x, 1.0 * E, z)], np.array([0.06, 0.05, 0.03]) * E, np.tile(hexc('#4aa05a'), (3, 1)), seg=5)
                       for x, z in ((0, 0), (0.2 * E, 0.1 * E), (-0.2 * E, -0.1 * E))])
    col = hexc('#5aa046') if env != 'desert' else hexc('#7a9a4a')
    return merge(*[xform(icosphere(0.45 * E, col, sub=1, noise=0.2, rng=np.random.default_rng(k), sy=0.8), T((k - 1) * 0.35 * E, 0.3 * E, 0)) for k in range(3)])
