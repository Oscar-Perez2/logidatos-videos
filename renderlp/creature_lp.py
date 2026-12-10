"""Low-poly port of render/creature.py for the moderngl renderer.

Built in the spec's own space (Blender-like: x right, -y forward, z up); CV converts to the renderer's
space (x right, y up, +z forward).  Each pivot node owns one merged mesh; pose() returns world matrices.
"""
import math
import numpy as np
from engine import *

CV = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1]], np.float32)

DEFAULT = {
    "type": "quad", "color": [0.45, 0.32, 0.2], "belly": None, "fur": False,
    "pattern": None, "pcolor": [0.08, 0.06, 0.04], "pscale": 3.0, "accent": [0.86, 0.8, 0.66],
    "torso": [0.8, 1.4, 0.75], "leg_len": 0.8, "leg_r": 0.24, "leg_color": None,
    "neck_len": 0.35, "neck_up": 25, "neck_r": 0.35, "head": [0.45, 0.5, 0.42], "snout_len": 0.45, "snout_r": 0.28,
    "snout_drop": 0.12, "ears": "small", "eye": 1.0, "nose": True, "parts": [], "tail_len": 1.0, "tail_r": 0.18,
    "tail_end": "none", "tail_up": 0, "arms": 0.0, "wings": 0.0, "pitch": 0, "fins": 0.0, "tail_fin": "fork", "real_len": 3.0,
}

def eul(rx=0.0, ry=0.0, rz=0.0): return Rz(rz) @ Ry(ry) @ Rx(rx)
def V(*a): return np.array(a, np.float32)
RNG = np.random.default_rng(3)

class Node:
    def __init__(self, name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
        self.name, self.parent = name, parent
        self.base = chain(T(*loc), eul(*rot))
        self.anim = np.eye(4, dtype=np.float32)
        self.parts = []
    def world(self):
        m = chain(self.base, self.anim)
        return m if self.parent is None else chain(self.parent.world(), m)

class Creature:
    def __init__(self, spec, name='cr'):
        p = dict(DEFAULT); p.update(spec); self.p = p; self.name = name
        self.col = np.array(p['color'], np.float32)
        self.belly = np.array(p['belly'], np.float32) if p['belly'] else None
        self.pcol = np.array(p['pcolor'], np.float32)
        self.acc = np.array(p['accent'], np.float32)
        self.legc = np.array(p['leg_color'], np.float32) if p['leg_color'] else self.col
        self.nodes = []
        t = p['type']; tw, tl, th = p['torso']
        self.root = self.node('root'); self.body = self.node('body', parent=self.root)
        if t == 'fish': self.hb = 0.0
        elif t == 'biped': self.hb = p['leg_len'] * 1.0 + th * 0.55
        else: self.hb = p['leg_len'] + th * 0.55
        self.torso = self.node('torso', (0, 0, self.hb), self.body, rot=(math.radians(p['pitch']), 0, 0))
        self.ell(self.torso, (0, 0, 0), (tw, tl, th), skin=True, sub=2)
        self.legs, self.tail, self.trunk, self.fins, self.wings = [], [], [], [], []
        if t == 'quad':
            for i, (sx, sy) in enumerate([(-1, -1), (1, -1), (-1, 1), (1, 1)]):
                self._leg(i, (sx * tw * 0.6, sy * tl * 0.6, self.hb - th * 0.2), p['leg_len'] + th * 0.35, p['leg_r'])
        elif t == 'biped':
            for i, sx in enumerate((-1, 1)):
                self._leg(i, (sx * tw * 0.55, tl * 0.15, self.hb - th * 0.1), p['leg_len'] + th * 0.45, p['leg_r'], biped=True)
            if p['arms']:
                for s in (-1, 1):
                    a = self.node('arm', (s * tw * 0.7, -tl * 0.55, -th * 0.1), self.torso)
                    self.ell(a, (0, -p['arms'] * 0.3, -p['arms'] * 0.35), (p['leg_r'] * 0.45, p['leg_r'] * 0.45, p['arms'] * 0.5), skin=True, rot=(0.6, 0, 0))
            if p['wings']:
                for s in (-1, 1):
                    w = self.node('wing', (s * tw * 0.85, -tl * 0.1, th * 0.2), self.torso)
                    self.ell(w, (s * 0.05, tl * 0.15, -th * 0.2), (0.1, p['wings'] * 0.6, p['wings'] * 0.45), skin=True, rot=(0.35, 0, 0))
                    self.wings.append(w)
        else:
            fs = p['fins'] or 0.6
            self.cone(self.torso, (0, -tl * 0.05, th * 0.95 + fs * 0.25), fs * 0.55, fs * 0.9, self.col, rot=(math.radians(-25), 0, 0), scale=(0.18, 1, 1))
            for s in (-1, 1):
                f = self.node('pec', (s * tw * 0.8, -tl * 0.35, -th * 0.35), self.torso)
                self.ell(f, (s * fs * 0.35, fs * 0.15, -fs * 0.08), (fs * 0.55, fs * 0.3, 0.05), skin=True, rot=(0, s * -0.4, 0))
                self.fins.append(f)
        nl, nu = p['neck_len'], math.radians(p['neck_up'])
        self.neck = self.node('neck', (0, -tl * 0.82, th * 0.3), self.torso, rot=(-math.radians(p['pitch']), 0, 0))
        if nl > 0.05:
            end = V(0, -nl * math.cos(nu), nl * math.sin(nu))
            self.tube(self.neck, [V(0, 0, 0), end * 0.5, end], [1.0, 0.85, 0.75], p['neck_r'], self.col)
        else:
            end = V(0, -0.05, 0)
        self.head = self.node('head', tuple(end), self.neck)
        self._head()
        self._tail()
        for part in p['parts']:
            fn = getattr(self, 'part_' + part['kind'], None)
            if fn: fn(part)

    # ---------- builders ----------
    def node(self, name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
        n = Node(f'{self.name}_{name}{len(self.nodes)}', loc, parent, rot); self.nodes.append(n); return n

    def color_faces(self, part, skin, local_off):
        if not skin: return part
        pos = part[0].reshape(-1, 3, 3).mean(1) + local_off
        n = part[1][::3]
        cols = np.tile(self.col, (len(pos), 1))
        p = self.p
        if self.belly is not None:
            cols[n[:, 2] < -0.35] = self.belly
        pat = p['pattern']
        if pat == 'stripes':
            m = np.sin(pos[:, 1] * p['pscale'] * 2.2) > 0.45; cols[m] = self.pcol
        elif pat == 'spots':
            h = np.sin(pos[:, 0] * p['pscale'] * 3.1) * np.sin(pos[:, 1] * p['pscale'] * 2.7) * np.sin(pos[:, 2] * p['pscale'] * 2.3 + 1)
            cols[h > 0.35] = self.pcol
        elif pat == 'plates':
            m = (np.floor(pos[:, 1] * p['pscale']) + np.floor(pos[:, 0] * p['pscale'])) % 2 == 0; cols[m] = cols[m] * 0.8
        jit = 0.1 if p['fur'] else 0.05
        cols = np.clip(cols * (1 + RNG.uniform(-jit, jit, (len(cols), 1))), 0, 1)
        part[2] = np.repeat(cols.astype(np.float32), 3, axis=0)
        return part

    def ell(self, node, loc, radii, col=None, skin=False, rot=(0, 0, 0), sub=1):
        g = icosphere(1.0, col if col is not None else self.col, sub=sub)
        M = chain(T(*loc), eul(*rot), S(*[max(r, 0.005) for r in radii]))
        g = xform(g, M)
        if skin: g = self.color_faces(g, True, np.zeros(3, np.float32))
        node.parts.append(g); return g

    def cone(self, node, loc, r, depth, col, rot=(0, 0, 0), scale=(1, 1, 1)):
        g = cyl(r, 0.0, depth, 8, col, y0=-depth / 2)  # along +y
        M = chain(T(*loc), eul(*rot), S(*scale), Rx(math.pi / 2))  # y -> z
        node.parts.append(xform(g, M))

    def tube(self, node, pts, radii, r, col):
        P = np.array(pts, np.float32)
        # densify
        dense = []; rr = []
        for i in range(len(P) - 1):
            for k in range(4):
                u = k / 4; dense.append(P[i] * (1 - u) + P[i + 1] * u); rr.append(radii[i] * (1 - u) + radii[i + 1] * u)
        dense.append(P[-1]); rr.append(radii[-1])
        g = tube(dense, np.array(rr, np.float32) * r, np.tile(col, (len(dense), 1)), seg=7)
        node.parts.append(g)

    # ---------- pieces ----------
    def _leg(self, i, hip, length, r, biped=False):
        pv = self.node('leg', hip, self.body)
        lc = self.legc
        if biped:
            self.ell(pv, (0, 0.05, -length * 0.25), (r * 1.5, r * 1.6, length * 0.32), lc)
            self.ell(pv, (0, 0.1, -length * 0.68), (r * 0.7, r * 0.7, length * 0.33), lc)
            self.ell(pv, (0, -r * 0.6, -length + 0.04), (r * 0.9, r * 1.6, 0.07), lc)
        else:
            self.ell(pv, (0, 0, -length * 0.48), (r, r, length * 0.55), lc)
            self.ell(pv, (0, -0.03, -length + 0.06), (r * 1.1, r * 1.2, 0.09), lc * 0.85)
        for k, a in enumerate((-0.5, 0, 0.5)):
            self.ell(pv, (math.sin(a) * r * 0.85, -r * (1.6 if biped else 1.05), -length + 0.04), (r * 0.22, r * 0.32, r * 0.2), self.acc, sub=0)
        self.legs.append(pv)

    def _head(self):
        p = self.p; hw, hl, hh = p['head']
        c = V(0, -hl * 0.6, 0); self.hc = c
        self.ell(self.head, c, (hw, hl, hh), skin=True, sub=2)
        sl, sr, sd = p['snout_len'], p['snout_r'], p['snout_drop']
        self.snout_tip = c + V(0, -hl * 0.75 - sl, -sd)
        if sl > 0.02:
            self.ell(self.head, c + V(0, -hl * 0.6 - sl * 0.5, -sd), (sr, sl * 0.5 + sr * 0.6, sr * 0.85), skin=True)
        if p['nose']:
            self.ell(self.head, self.snout_tip + V(0, sr * 0.3, sr * 0.25), (sr * 0.45, sr * 0.2, sr * 0.3), V(0.05, 0.04, 0.04), sub=0)
        self.mouth = self.node('mouth', c + V(0, -hl * 0.55 - sl * 0.55, -sd - sr * 0.7), self.head)
        self.ell(self.mouth, (0, 0, 0), (sr * 0.75, sl * 0.3 + 0.12, 0.03), V(0.5, 0.09, 0.1), sub=0)
        es = 0.33 * hh * p['eye']; self.eye_s = es; self.eyes = []
        for s in (-1, 1):
            e = self.node('eye', c + V(s * hw * 0.55, -hl * 0.72, hh * 0.38), self.head)
            self.ell(e, (0, 0, 0), (es, es * 0.85, es * 1.05), V(0.96, 0.96, 0.94))
            self.ell(e, (0, -es * 0.8, es * 0.05), (es * 0.62, es * 0.5, es * 0.62), V(0.02, 0.02, 0.025))
            self.ell(e, (s * es * 0.12, -es * 1.0, es * 0.42), (es * 0.17, es * 0.12, es * 0.17), V(1, 1, 1), sub=0)
            self.eyes.append(e)
        ears = p['ears']
        for s in (-1, 1):
            ep = c + V(s * hw * 0.62, hl * 0.15, hh * 0.72)
            if ears == 'small': self.ell(self.head, ep, (hw * 0.14, hw * 0.2, hh * 0.28), skin=True)
            elif ears == 'round': self.ell(self.head, ep, (hw * 0.12, hw * 0.4, hh * 0.45), skin=True)
            elif ears == 'long': self.ell(self.head, ep + V(s * 0.05, 0.1, hh * 0.35), (hw * 0.12, hw * 0.25, hh * 0.8), skin=True, rot=(0.3, s * 0.3, 0))
            elif ears == 'pointy': self.cone(self.head, ep + V(0, 0, hh * 0.15), hw * 0.25, hh * 0.55, self.col, rot=(0.15, s * 0.35, 0), scale=(1, 0.5, 1))

    def _chain(self, n, start, parent, length, r0, r1, col, direction=(0, 1, 0), flat=1.0, skin=True):
        seg = length / n; d = V(*direction); d /= np.linalg.norm(d)
        pivs = []; par = parent; loc = V(*start)
        for i in range(n):
            pv = self.node('ch', tuple(loc), par)
            r = r0 + (r1 - r0) * i / max(n - 1, 1)
            mid = d * seg * 0.5
            if abs(d[1]) > 0.5: rad = (r, seg * 0.68, r * flat)
            else: rad = (r, r, seg * 0.68)
            self.ell(pv, mid, rad, col, skin=skin)
            pivs.append(pv); par = pv; loc = d * seg
        return pivs

    def _tail(self):
        p = self.p; tw, tl, th = p['torso']
        if p['type'] == 'fish':
            self.tail = self._chain(5, (0, tl * 0.8, 0), self.torso, p['tail_len'], p['tail_r'], p['tail_r'] * 0.35, self.col)
            tip = self.tail[-1]; seg = p['tail_len'] / 5; fs = (p['fins'] or 0.6) * 1.3
            if p['tail_fin'] == 'fluke': self.ell(tip, (0, seg + fs * 0.25, 0), (fs * 0.9, fs * 0.35, 0.06), skin=True)
            else:
                for s in (-1, 1): self.ell(tip, (0, seg + fs * 0.25, s * fs * 0.35), (0.06, fs * 0.28, fs * 0.55), skin=True, rot=(s * -0.6, 0, 0))
            return
        if p['tail_len'] <= 0.05: return
        up = math.radians(p['tail_up']); d = (0, math.cos(up), math.sin(up))
        self.tail = self._chain(6, (0, tl * 0.85, th * 0.15), self.torso, p['tail_len'], p['tail_r'], p['tail_r'] * 0.35, self.col,
                                direction=d, flat=0.6 if p['tail_end'] == 'paddle' else 1.0)
        tip = self.tail[-1]; seg = p['tail_len'] / 6; e = p['tail_end']; tr = p['tail_r']
        if e == 'club': self.ell(tip, (0, seg, 0), (tr * 1.6, tr * 1.4, tr * 1.0), self.acc)
        elif e == 'tuft': self.ell(tip, (0, seg * 1.2, 0), (tr * 1.2, tr * 2.2, tr * 1.2), self.pcol)
        elif e == 'spikes':
            for s in (-1, 1):
                for k in range(2): self.cone(tip, (s * tr * 0.6, seg * (0.3 + 0.6 * k), tr * 0.4), tr * 0.35, tr * 3.0, self.acc, rot=(0.3, s * 1.1, 0))
        elif e == 'paddle': self.ell(tip, (0, seg * 1.6, 0), (tr * 2.4, seg * 2.2, 0.07), self.pcol)
        elif e == 'feathers':
            for k, a in enumerate((-0.4, 0, 0.4)): self.ell(tip, (math.sin(a) * 0.15, seg * 1.3, 0.05), (0.12, 0.4, 0.06), self.pcol, rot=(0.3, 0, a))

    # ---------- optional parts ----------
    def part_horn(self, q):
        pos = V(*q.get('pos', [0, -0.6, 0.3])); sz = q.get('size', 0.4); tilt = math.radians(q.get('tilt', -20))
        for s in ((-1, 1) if q.get('pair') else (1,)):
            self.cone(self.head, self.hc + V(pos[0] * s, pos[1], pos[2]), sz * 0.3, sz, self.acc, rot=(tilt, s * math.radians(q.get('splay', 0)), 0))
    def part_curve(self, q):
        for s in ((-1, 1) if q.get('pair', True) else (1,)):
            pts = [self.hc + V(x * s, y, z) for x, y, z in q['pts']]
            radii = q.get('radii', [1.0] + [max(0.15, 1.0 - i / len(pts)) for i in range(1, len(pts))])
            self.tube(self.head, pts, radii, q.get('r', 0.08), self.acc if not q.get('skin') else self.col)
    def part_antlers(self, q):
        c = self.hc; sz = q.get('size', 1.0)
        for s in (-1, 1):
            base = c + V(s * 0.25, 0.1, 0.35)
            beam = [base, base + V(s * 0.5, 0.15, 0.25) * sz, base + V(s * 1.1, 0.2, 0.45) * sz]
            self.tube(self.head, beam, [1, 0.8, 0.6], 0.07, self.acc)
            self.ell(self.head, beam[-1] + V(s * 0.35, 0.05, 0.12) * sz, (0.6 * sz, 0.32 * sz, 0.06), self.acc, rot=(0.2, s * -0.35, 0))
            for k in range(4):
                self.cone(self.head, beam[-1] + V(s * (0.2 + 0.18 * k), 0.12 - 0.08 * k, 0.25 + 0.05 * k) * sz, 0.05, 0.3 * sz, self.acc, rot=(-0.2, s * 0.3, 0))
    def part_trunk(self, q):
        L = q.get('len', 1.4)
        self.trunk = self._chain(6, tuple(self.snout_tip + V(0, 0.15, 0.05)), self.head, L, q.get('r', 0.16), q.get('r', 0.16) * 0.55, self.col, direction=(0, -0.25, -1))
    def part_beak(self, q):
        hw, hl, hh = self.p['head']; L = q.get('len', 0.6); col = V(*q.get('color', [0.85, 0.65, 0.2]))
        self.cone(self.head, self.hc + V(0, -hl * 0.8 - L * 0.45, -hh * 0.15), q.get('r', hh * 0.5), L, col,
                  rot=(math.radians(90 + q.get('down', 10)), 0, 0), scale=(q.get('wide', 1.0), 1, 1))
        if q.get('hook'): self.ell(self.head, self.hc + V(0, -hl * 0.8 - L * 0.88, -hh * 0.32), (0.09, 0.1, 0.12), col)
        self.snout_tip = self.hc + V(0, -hl * 0.8 - L, -hh * 0.2)
    def part_bill(self, q):
        hw, hl, hh = self.p['head']
        self.ell(self.head, self.hc + V(0, -hl * 0.9 - q.get('len', 0.5) * 0.45, -hh * 0.2), (hw * 0.85, q.get('len', 0.5) * 0.6, 0.08), V(*q.get('color', [0.12, 0.1, 0.1])))
    def part_frill(self, q):
        sz = q.get('size', 1.0)
        self.ell(self.head, self.hc + V(0, 0.35, 0.35), (1.0 * sz, 0.1, 0.8 * sz), skin=True, rot=(math.radians(-35), 0, 0))
    def part_crest(self, q):
        pts = [self.hc + V(*v) for v in q.get('pts', [(0, -0.2, 0.3), (0, 0.4, 0.8), (0, 1.1, 1.0)])]
        self.tube(self.head, pts, [1, 0.9, 0.7], q.get('r', 0.12), self.col if not q.get('accent') else self.acc)
    def part_plates(self, q):
        tw, tl, th = self.p['torso']; n = q.get('n', 8); sz = q.get('size', 0.6)
        col = self.pcol if q.get('pcolor', True) else self.acc
        for i in range(n):
            y = -tl * 0.7 + 1.5 * tl * i / (n - 1); hgt = sz * (0.55 + 0.45 * math.sin(math.pi * i / (n - 1)))
            z = th * math.sqrt(max(0.0, 1 - (y / tl) ** 2)) * 0.95; s = (-1) ** i * 0.12
            self.ell(self.torso, (s, y, z + hgt * 0.45), (0.05, hgt * 0.5, hgt * 0.55), col)
    def part_spikes(self, q):
        tw, tl, th = self.p['torso']; n = q.get('n', 9); sz = q.get('size', 0.25)
        for rx in q.get('rows', [0.0]):
            for i in range(n):
                y = -tl * 0.75 + 1.5 * tl * i / (n - 1); z = th * math.sqrt(max(0.0, 1 - (y / tl) ** 2 - rx ** 2))
                self.cone(self.torso, (rx * tw, y, z + sz * 0.3), sz * 0.35, sz, self.acc, rot=(0, rx * 1.2, 0))
    def part_sail(self, q):
        tw, tl, th = self.p['torso']; h = q.get('height', 1.2)
        self.ell(self.torso, (0, q.get('y', 0.0), th * 0.7 + h * 0.45), (0.05, tl * q.get('len', 0.65), h * 0.6), self.pcol if q.get('pcolor', True) else self.col)
    def part_shell(self, q):
        tw, tl, th = self.p['torso']
        g = self.ell(self.torso, (0, 0, -th * 0.15), (tw * 1.12, tl * 1.08, th * 1.25), V(*q.get('color', [0.42, 0.27, 0.13])), sub=1)
    def part_hump(self, q):
        tw, tl, th = self.p['torso']
        self.ell(self.torso, (0, q.get('y', -0.5), th * 0.6), (tw * 0.8, tl * 0.5, th * 0.7), self.pcol if q.get('pcolor') else self.col, skin=not q.get('pcolor'))
    def part_mane(self, q):
        self.ell(self.neck, (0, -0.1, 0.25), tuple(q.get('scale', [0.55, 0.5, 0.6])), self.pcol)
    def part_blob(self, q):
        on = q.get('on', 'head'); par = {'head': self.head, 'torso': self.torso, 'neck': self.neck}[on]
        base = self.hc if on == 'head' else V(0, 0, 0)
        col = {'skin': self.col, 'accent': self.acc, 'pattern': self.pcol, 'dark': V(0.04, 0.03, 0.03)}[q.get('mat', 'skin')]
        self.ell(par, base + V(*q['pos']), tuple(q['scale']), col, rot=tuple(q.get('rot', (0, 0, 0))))
    def part_gills(self, q):
        hw, hl, hh = self.p['head']; col = V(*q.get('color', [0.95, 0.35, 0.5]))
        for s in (-1, 1):
            for k, a in enumerate((0.5, 0.0, -0.5)):
                base = self.hc + V(s * hw * 0.85, hl * 0.2, hh * 0.1 + a * 0.25); tip = base + V(s * 0.45, 0.25, a * 0.6 + 0.15)
                self.tube(self.head, [base, (base + tip) / 2 + V(0, 0, 0.08), tip], [1, 0.9, 0.7], 0.06, col)

    # ---------- runtime ----------
    def register(self, R, prefix):
        self.prefix = prefix
        for n in self.nodes:
            if n.parts: R.add(prefix + n.name, merge(*n.parts))

    def pose(self, loc=(0, 0, 0), rot=0.0, walk=None, head=(0, 0, 0), neck=0.0, tail=0.0, trunk=0.0, blink=0.0, mouth=0.0, bob=0.0, roll=0.0, scale=1.0, t=0.0):
        p = self.p; biped = p['type'] == 'biped'; fish = p['type'] == 'fish'
        self.root.anim = chain(T(*loc), Rz(rot))
        for i, l in enumerate(self.legs):
            a = 0.0 if walk is None else math.sin(walk + (0, math.pi)[i % 2] + (math.pi if (not biped and i >= 2) else 0)) * (0.45 if biped else 0.38)
            l.anim = Rx(a)
        self.body.anim = chain(T(0, 0, bob), Ry(roll))
        self.neck.anim = Rx(neck)
        self.head.anim = eul(*head)
        for i, tn in enumerate(self.tail):
            tn.anim = Rz(tail * (0.25 + 0.12 * i)) if fish else eul(0.08 * (1 if not biped else 0.3), 0, tail * (0.25 + 0.08 * i))
        for tn in self.trunk: tn.anim = Rx(-trunk * 0.35)
        for k, fn in enumerate(self.fins): fn.anim = Rz((1 if k else -1) * 0.25 * math.sin(t * 2.5))
        for k, w in enumerate(self.wings): w.anim = Ry((1 if k else -1) * 0.15 * mouth)
        for e in self.eyes: e.anim = S(1, 1, max(0.08, 1 - 0.92 * blink))
        self.mouth.anim = S(1, 1, 1 + 4.5 * mouth)
        self._scale = scale

    def items(self, place, ghost=0.0):
        """place: 4x4 world matrix (renderer space) for the creature root."""
        out = []
        top = chain(place, CV)
        for n in self.nodes:
            if not n.parts: continue
            out.append(dict(mesh=self.prefix + n.name, M=chain(top, n.world()).astype(np.float32), ghost=ghost))
        return out

    def point(self, place, node, local=(0, 0, 0)):
        return (chain(place, CV, node.world()) @ np.array([*local, 1.0], np.float32))[:3]

    def bounds(self, place=None):
        place = np.eye(4, dtype=np.float32) if place is None else place
        pts = []
        for n in self.nodes:
            for g in n.parts:
                M = chain(place, CV, n.world())
                P = g[0][::9] @ M[:3, :3].T + M[:3, 3]; pts.append(P)
        P = np.concatenate(pts)
        return P.min(0), P.max(0)
