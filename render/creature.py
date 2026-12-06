"""Parametric cartoon creature built from primitives (forward = -Y, up = +Z, origin on the ground).

Body plans: "quad" (four legs), "biped" (two legs, dinosaurs and birds), "fish" (swims, no legs).
Every size is in model units; creatures are modelled ~3-4 units long whatever their real size.
"""
import math
import bpy
from mathutils import Vector
from lib import *

DEFAULT = {
    "type": "quad",
    "color": [0.45, 0.32, 0.2], "belly": None, "fur": False,
    "pattern": None, "pcolor": [0.08, 0.06, 0.04], "pscale": 3.0,
    "accent": [0.86, 0.8, 0.66],          # horns, tusks, claws
    "torso": [0.8, 1.4, 0.75],            # radii x (half width), y (half length), z (half height)
    "leg_len": 0.8, "leg_r": 0.24, "leg_color": None,
    "neck_len": 0.35, "neck_up": 25, "neck_r": 0.35,
    "head": [0.45, 0.5, 0.42], "snout_len": 0.45, "snout_r": 0.28, "snout_drop": 0.12,
    "ears": "small", "eye": 1.0, "nose": True,
    "parts": [],                          # extra parts, see Creature.part_*
    "tail_len": 1.0, "tail_r": 0.18, "tail_end": "none", "tail_up": 0,
    "arms": 0.0,                          # biped forearm length
    "wings": 0.0,                         # bird wing size
    "pitch": 0,                           # torso pitch in degrees (bipeds lean forward)
    "fins": 0.0,                          # fish fin size
    "tail_fin": "fork",                   # fork | fluke | round
    "real_len": 3.0,                      # real length in metres (car comparison)
}


class Creature:
    def __init__(self, spec, name="C"):
        p = dict(DEFAULT)
        p.update(spec)
        self.p = p
        self.name = name
        t = p["type"]
        col = tuple(p["color"])
        self.skin = skin_mat(f"{name}_skin", col, tuple(p["belly"]) if p["belly"] else None, p["pattern"],
                             tuple(p["pcolor"]), p["pscale"], p["fur"])
        legc = tuple(p["leg_color"]) if p["leg_color"] else col
        self.legskin = self.skin if not p["leg_color"] else skin_mat(f"{name}_legskin", legc, fur=p["fur"])
        self.acc = principled(f"{name}_acc", tuple(p["accent"]), rough=0.35, var=tuple(c * 0.85 for c in p["accent"]))
        self.dark = principled(f"{name}_dark", (0.04, 0.03, 0.03), rough=0.3)
        self.pmat = principled(f"{name}_pat", tuple(p["pcolor"]), rough=0.6)
        self.mouthm = principled(f"{name}_mouth", (0.5, 0.09, 0.1), rough=0.4)
        self.eyew = principled(f"{name}_eyew", (0.96, 0.96, 0.94), rough=0.15)
        self.pupil = principled(f"{name}_pupil", (0.01, 0.01, 0.012), rough=0.08, coat=1.0)
        self.shine = principled(f"{name}_shine", (1, 1, 1), emission=(1, 1, 1), estr=6)

        self.root = empty(f"{name}_root")
        self.body = empty(f"{name}_body", parent=self.root)
        tw, tl, th = p["torso"]
        if t == "fish":
            self.hb = 0.0
        elif t == "biped":
            self.hb = p["leg_len"] * 1.0 + th * 0.55
        else:
            self.hb = p["leg_len"] + th * 0.55
        self.torso_piv = empty(f"{name}_torso", (0, 0, self.hb), self.body, rot=(math.radians(p["pitch"]), 0, 0))
        sphere(f"{name}_torso_m", (0, 0, 0), (tw, tl, th), self.skin, self.torso_piv, seg=32, rings=16)
        self.legs = []
        self.tail = []
        self.trunk = []
        self.fins = []
        self.wings = []
        self.mouth = None
        if t == "quad":
            for i, (sx, sy) in enumerate([(-1, -1), (1, -1), (-1, 1), (1, 1)]):
                self._leg(i, (sx * tw * 0.6, sy * tl * 0.6, self.hb - th * 0.2), p["leg_len"] + th * 0.35, p["leg_r"])
        elif t == "biped":
            for i, sx in enumerate((-1, 1)):
                self._leg(i, (sx * tw * 0.55, tl * 0.15, self.hb - th * 0.1), p["leg_len"] + th * 0.45, p["leg_r"], biped=True)
            if p["arms"]:
                for s in (-1, 1):
                    a = empty(f"{name}_arm{s}", (s * tw * 0.7, -tl * 0.55, -th * 0.1), self.torso_piv)
                    sphere(f"{name}_armm{s}", (0, -p["arms"] * 0.3, -p["arms"] * 0.35), (p["leg_r"] * 0.45, p["leg_r"] * 0.45, p["arms"] * 0.5),
                           self.skin, a, rot=(0.6, 0, 0))
            if p["wings"]:
                for s in (-1, 1):
                    w = empty(f"{name}_wing{s}", (s * tw * 0.85, -tl * 0.1, th * 0.2), self.torso_piv)
                    sphere(f"{name}_wingm{s}", (s * 0.05, tl * 0.15, -th * 0.2), (0.1, p["wings"] * 0.6, p["wings"] * 0.45),
                           self.skin, w, rot=(0.35, 0, 0))
                    self.wings.append(w)
        else:  # fish fins
            fs = p["fins"] or 0.6
            cone(f"{name}_dorsal", (0, -tl * 0.05, th * 0.95 + fs * 0.25), fs * 0.55, fs * 0.9, self.skin, self.torso_piv,
                 verts=16, rot=(math.radians(-25), 0, 0), scale=(0.18, 1, 1))
            for s in (-1, 1):
                f = empty(f"{name}_pec{s}", (s * tw * 0.8, -tl * 0.35, -th * 0.35), self.torso_piv)
                sphere(f"{name}_pecm{s}", (s * fs * 0.35, fs * 0.15, -fs * 0.08), (fs * 0.55, fs * 0.3, 0.05), self.skin, f,
                       rot=(0, s * -0.4, 0))
                self.fins.append(f)
        # neck + head
        nl, nu = p["neck_len"], math.radians(p["neck_up"])
        self.neck = empty(f"{name}_neck", (0, -tl * 0.82, th * 0.3), self.torso_piv,
                          rot=(-math.radians(p["pitch"]), 0, 0))
        if nl > 0.05:
            end = Vector((0, -nl * math.cos(nu), nl * math.sin(nu)))
            tube(f"{name}_neckm", [(0, 0, 0), tuple(end * 0.5), tuple(end)], [1.0, 0.85, 0.75], p["neck_r"], self.skin, self.neck)
        else:
            end = Vector((0, -0.05, 0))
        self.head = empty(f"{name}_head", tuple(end), self.neck)
        self._head()
        # tail
        self._tail()
        for part in p["parts"]:
            getattr(self, "part_" + part["kind"])(part)
        bpy.context.view_layer.update()

    # ---------------------------------------------------------------- pieces
    def _leg(self, i, hip, length, r, biped=False):
        pv = empty(f"{self.name}_leg{i}", hip, self.body)
        p = self.p
        if biped:
            sphere(f"{self.name}_thigh{i}", (0, 0.05, -length * 0.25), (r * 1.5, r * 1.6, length * 0.32), self.legskin, pv)
            sphere(f"{self.name}_shin{i}", (0, 0.1, -length * 0.68), (r * 0.7, r * 0.7, length * 0.33), self.legskin, pv)
            sphere(f"{self.name}_foot{i}", (0, -r * 0.6, -length + 0.04), (r * 0.9, r * 1.6, 0.07), self.legskin, pv)
        else:
            sphere(f"{self.name}_legm{i}", (0, 0, -length * 0.48), (r, r, length * 0.55), self.legskin, pv)
            sphere(f"{self.name}_foot{i}", (0, -0.03, -length + 0.06), (r * 1.1, r * 1.2, 0.09), self.legskin, pv)
        for k, a in enumerate((-0.5, 0, 0.5)):
            sphere(f"{self.name}_claw{i}{k}", (math.sin(a) * r * 0.85, -r * (1.6 if biped else 1.05), -length + 0.04),
                   (r * 0.22, r * 0.32, r * 0.2), self.acc, pv, seg=10, rings=5, subsurf=0)
        self.legs.append(pv)

    def _head(self):
        p, n = self.p, self.name
        hw, hl, hh = p["head"]
        c = Vector((0, -hl * 0.6, 0))
        self.hc = c
        sphere(f"{n}_skull", tuple(c), (hw, hl, hh), self.skin, self.head, seg=24, rings=12)
        sl, sr, sd = p["snout_len"], p["snout_r"], p["snout_drop"]
        self.snout_tip = c + Vector((0, -hl * 0.75 - sl, -sd))
        if sl > 0.02:
            sc = c + Vector((0, -hl * 0.6 - sl * 0.5, -sd))
            sphere(f"{n}_snout", tuple(sc), (sr, sl * 0.5 + sr * 0.6, sr * 0.85), self.skin, self.head)
        if p["nose"]:
            sphere(f"{n}_nose", tuple(self.snout_tip + Vector((0, sr * 0.3, sr * 0.25))), (sr * 0.45, sr * 0.2, sr * 0.3),
                   self.dark, self.head, seg=12, rings=6, subsurf=0)
        mpos = c + Vector((0, -hl * 0.55 - sl * 0.55, -sd - sr * 0.7))
        self.mouth = sphere(f"{n}_mouth", tuple(mpos), (sr * 0.75, sl * 0.3 + 0.12, 0.03), self.mouthm, self.head,
                            seg=12, rings=6, subsurf=0)
        self.mouth_base = (sr * 0.75, sl * 0.3 + 0.12, 0.03)
        es = 0.33 * hh * p["eye"]
        self.eyes = []
        for s in (-1, 1):
            ep = c + Vector((s * hw * 0.55, -hl * 0.72, hh * 0.38))
            ew = sphere(f"{n}_eye{s}", tuple(ep), (es, es * 0.85, es * 1.05), self.eyew, self.head, seg=16, rings=8, subsurf=0)
            sphere(f"{n}_pup{s}", (0, -0.8, 0.05), (0.62, 0.5, 0.62), self.pupil, ew, seg=12, rings=6, subsurf=0)
            sphere(f"{n}_shn{s}", (s * 0.12, -1.0, 0.42), (0.17, 0.12, 0.17), self.shine, ew, seg=6, rings=4, subsurf=0)
            self.eyes.append(ew)
        self.eye_s = es
        ears = p["ears"]
        for s in (-1, 1):
            ep = c + Vector((s * hw * 0.62, hl * 0.15, hh * 0.72))
            if ears == "small":
                sphere(f"{n}_ear{s}", tuple(ep), (hw * 0.14, hw * 0.2, hh * 0.28), self.skin, self.head, seg=12, rings=6)
            elif ears == "round":
                sphere(f"{n}_ear{s}", tuple(ep), (hw * 0.12, hw * 0.4, hh * 0.45), self.skin, self.head, seg=12, rings=6)
            elif ears == "long":
                sphere(f"{n}_ear{s}", tuple(ep + Vector((s * 0.05, 0.1, hh * 0.35))), (hw * 0.12, hw * 0.25, hh * 0.8),
                       self.skin, self.head, seg=12, rings=6, rot=(0.3, s * 0.3, 0))
            elif ears == "pointy":
                cone(f"{n}_ear{s}", tuple(ep + Vector((0, 0, hh * 0.15))), hw * 0.25, hh * 0.55, self.skin, self.head,
                     verts=8, rot=(0.15, s * 0.35, 0), scale=(1, 0.5, 1))

    def _chain(self, name, n, start, parent, length, r0, r1, mat, direction=(0, 1, 0), flat=1.0):
        seg = length / n
        pivs = []
        par = parent
        loc = start
        d = Vector(direction).normalized()
        for i in range(n):
            pv = empty(f"{name}{i}", tuple(loc), par)
            r = r0 + (r1 - r0) * i / max(n - 1, 1)
            mid = d * seg * 0.5
            sphere(f"{name}m{i}", tuple(mid), (r, seg * 0.68 if abs(d.y) > 0.5 else r, r * flat if abs(d.y) > 0.5 else seg * 0.68),
                   mat, pv, seg=16, rings=8)
            pivs.append(pv)
            par = pv
            loc = d * seg
        return pivs

    def _tail(self):
        p, n = self.p, self.name
        tw, tl, th = p["torso"]
        if p["type"] == "fish":
            self.tail = self._chain(f"{n}_tail", 5, (0, tl * 0.8, 0), self.torso_piv, p["tail_len"], p["tail_r"],
                                    p["tail_r"] * 0.35, self.skin)
            tip = self.tail[-1]
            seg = p["tail_len"] / 5
            fs = (p["fins"] or 0.6) * 1.3
            if p["tail_fin"] == "fluke":
                sphere(f"{n}_fluke", (0, seg + fs * 0.25, 0), (fs * 0.9, fs * 0.35, 0.06), self.skin, tip)
            else:
                for s in (-1, 1):
                    sphere(f"{n}_tf{s}", (0, seg + fs * 0.25, s * fs * 0.35), (0.06, fs * 0.28, fs * 0.55), self.skin, tip,
                           rot=(s * -0.6, 0, 0))
            return
        if p["tail_len"] <= 0.05:
            return
        up = math.radians(p["tail_up"])
        d = (0, math.cos(up), math.sin(up))
        self.tail = self._chain(f"{n}_tail", 6, (0, tl * 0.85, th * 0.15), self.torso_piv, p["tail_len"], p["tail_r"],
                                p["tail_r"] * 0.35, self.skin, direction=d, flat=0.6 if p["tail_end"] == "paddle" else 1.0)
        tip = self.tail[-1]
        seg = p["tail_len"] / 6
        e = p["tail_end"]
        if e == "club":
            sphere(f"{n}_club", (0, seg, 0), (p["tail_r"] * 1.6, p["tail_r"] * 1.4, p["tail_r"] * 1.0), self.acc, tip)
        elif e == "tuft":
            sphere(f"{n}_tuft", (0, seg * 1.2, 0), (p["tail_r"] * 1.2, p["tail_r"] * 2.2, p["tail_r"] * 1.2), self.pmat, tip)
        elif e == "spikes":
            for s in (-1, 1):
                for k in range(2):
                    cone(f"{n}_tsp{s}{k}", (s * p["tail_r"] * 0.6, seg * (0.3 + 0.6 * k), p["tail_r"] * 0.4),
                         p["tail_r"] * 0.35, p["tail_r"] * 3.0, self.acc, tip, rot=(0.3, s * 1.1, 0))
        elif e == "paddle":
            sphere(f"{n}_paddle", (0, seg * 1.6, 0), (p["tail_r"] * 2.4, seg * 2.2, 0.07), self.pmat, tip)
        elif e == "feathers":
            for k, a in enumerate((-0.4, 0, 0.4)):
                sphere(f"{n}_fth{k}", (math.sin(a) * 0.15, seg * 1.3, 0.05), (0.12, 0.4, 0.06), self.pmat, tip, rot=(0.3, 0, a))

    # ---------------------------------------------------------------- optional parts (spec "parts")
    def part_horn(self, q):
        """Cone horn on the head. pos: [x, y, z] relative to head centre, size, tilt (deg forward), side mirror."""
        c = self.hc
        pos = Vector(q.get("pos", [0, -0.6, 0.3]))
        sz = q.get("size", 0.4)
        tilt = math.radians(q.get("tilt", -20))
        xs = (-1, 1) if q.get("pair") else (1,)
        for s in xs:
            cone(f"{self.name}_horn{s}{pos.y}", tuple(c + Vector((pos.x * s, pos.y, pos.z))), sz * 0.3, sz, self.acc,
                 self.head, rot=(tilt, s * math.radians(q.get("splay", 0)), 0))

    def part_curve(self, q):
        """Curved tube (tusks, sabers, curled horns, antler beams). pts relative to head centre, mirrored if pair."""
        c = self.hc
        xs = (-1, 1) if q.get("pair", True) else (1,)
        for s in xs:
            pts = [tuple(c + Vector((x * s, y, z))) for x, y, z in q["pts"]]
            radii = q.get("radii", [1.0] + [max(0.15, 1.0 - i / len(pts)) for i in range(1, len(pts))])
            tube(f"{self.name}_curve{s}", pts, radii, q.get("r", 0.08), self.acc if not q.get("skin") else self.skin, self.head)

    def part_antlers(self, q):
        c = self.hc
        sz = q.get("size", 1.0)
        for s in (-1, 1):
            base = c + Vector((s * 0.25, 0.1, 0.35))
            beam = [base, base + Vector((s * 0.5, 0.15, 0.25)) * sz, base + Vector((s * 1.1, 0.2, 0.45)) * sz]
            tube(f"{self.name}_ant{s}", [tuple(v) for v in beam], [1, 0.8, 0.6], 0.07, self.acc, self.head)
            # palm
            sphere(f"{self.name}_palm{s}", tuple(beam[-1] + Vector((s * 0.35, 0.05, 0.12)) * sz), (0.6 * sz, 0.32 * sz, 0.06),
                   self.acc, self.head, rot=(0.2, s * -0.35, 0))
            for k in range(4):
                tip = beam[-1] + Vector((s * (0.2 + 0.18 * k), 0.12 - 0.08 * k, 0.25 + 0.05 * k)) * sz
                cone(f"{self.name}_tine{s}{k}", tuple(tip), 0.05, 0.3 * sz, self.acc, self.head, rot=(-0.2, s * 0.3, 0))

    def part_trunk(self, q):
        L = q.get("len", 1.4)
        self.trunk = self._chain(f"{self.name}_trunk", 6, tuple(self.snout_tip + Vector((0, 0.15, 0.05))), self.head, L,
                                 q.get("r", 0.16), q.get("r", 0.16) * 0.55, self.skin, direction=(0, -0.25, -1))

    def part_beak(self, q):
        c = self.hc
        hw, hl, hh = self.p["head"]
        L = q.get("len", 0.6)
        col = q.get("color", [0.85, 0.65, 0.2])
        m = principled(f"{self.name}_beakm", tuple(col), rough=0.4)
        b = cone(f"{self.name}_beak", tuple(c + Vector((0, -hl * 0.8 - L * 0.45, -hh * 0.15))), q.get("r", hh * 0.5), L, m,
                 self.head, verts=16, rot=(math.radians(90 + q.get("down", 10)), 0, 0), scale=(q.get("wide", 1.0), 1, 1))
        if q.get("hook"):
            sphere(f"{self.name}_hook", tuple(c + Vector((0, -hl * 0.8 - L * 0.88, -hh * 0.32))), (0.09, 0.1, 0.12), m, self.head)
        self.snout_tip = c + Vector((0, -hl * 0.8 - L, -hh * 0.2))

    def part_bill(self, q):
        """Flat duck bill (platypus)."""
        c = self.hc
        hw, hl, hh = self.p["head"]
        m = principled(f"{self.name}_billm", tuple(q.get("color", [0.12, 0.1, 0.1])), rough=0.5)
        sphere(f"{self.name}_bill", tuple(c + Vector((0, -hl * 0.9 - q.get("len", 0.5) * 0.45, -hh * 0.2))),
               (hw * 0.85, q.get("len", 0.5) * 0.6, 0.08), m, self.head)

    def part_frill(self, q):
        c = self.hc
        sz = q.get("size", 1.0)
        sphere(f"{self.name}_frill", tuple(c + Vector((0, 0.35, 0.35))), (1.0 * sz, 0.1, 0.8 * sz), self.skin, self.head,
               rot=(math.radians(-35), 0, 0))
        if q.get("rim"):
            for k in range(9):
                a = math.pi * (0.1 + 0.8 * k / 8)
                cone(f"{self.name}_frs{k}", tuple(c + Vector((math.cos(a) * sz * 0.95, 0.35 + 0.48 * math.sin(a) * sz * 0.8 * 0.57,
                                                              0.35 + math.sin(a) * sz * 0.8 * 0.82))),
                     0.08, 0.2, self.acc, self.head, rot=(math.radians(-35) + 0.0, -math.cos(a) * 1.2, 0))

    def part_crest(self, q):
        c = self.hc
        tube(f"{self.name}_crest", [tuple(c + Vector(v)) for v in q.get("pts", [(0, -0.2, 0.3), (0, 0.4, 0.8), (0, 1.1, 1.0)])],
             [1, 0.9, 0.7], q.get("r", 0.12), self.skin if not q.get("accent") else self.acc, self.head)

    def part_plates(self, q):
        tw, tl, th = self.p["torso"]
        n = q.get("n", 8)
        sz = q.get("size", 0.6)
        mat = self.pmat if q.get("pcolor", True) else self.acc
        for i in range(n):
            y = -tl * 0.7 + 1.5 * tl * i / (n - 1)
            hgt = sz * (0.55 + 0.45 * math.sin(math.pi * i / (n - 1)))
            z = th * math.sqrt(max(0.0, 1 - (y / tl) ** 2)) * 0.95
            s = (-1) ** i * 0.12
            sphere(f"{self.name}_plate{i}", (s, y, z + hgt * 0.45), (0.05, hgt * 0.5, hgt * 0.55), mat, self.torso_piv,
                   seg=12, rings=6)

    def part_spikes(self, q):
        tw, tl, th = self.p["torso"]
        n = q.get("n", 9)
        sz = q.get("size", 0.25)
        rows = q.get("rows", [0.0])
        for rx in rows:
            for i in range(n):
                y = -tl * 0.75 + 1.5 * tl * i / (n - 1)
                z = th * math.sqrt(max(0.0, 1 - (y / tl) ** 2 - rx ** 2))
                cone(f"{self.name}_sp{rx}{i}", (rx * tw, y, z + sz * 0.3), sz * 0.35, sz, self.acc, self.torso_piv,
                     rot=(0, rx * 1.2, 0))

    def part_sail(self, q):
        tw, tl, th = self.p["torso"]
        h = q.get("height", 1.2)
        sphere(f"{self.name}_sail", (0, q.get("y", 0.0), th * 0.7 + h * 0.45), (0.05, tl * q.get("len", 0.65), h * 0.6),
               self.pmat if q.get("pcolor", True) else self.skin, self.torso_piv)

    def part_shell(self, q):
        tw, tl, th = self.p["torso"]
        m = skin_mat(f"{self.name}_shellm", tuple(q.get("color", [0.42, 0.27, 0.13])), pattern="plates",
                     pcolor=(0.12, 0.06, 0.03), pscale=q.get("pscale", 9))
        dome(f"{self.name}_shell", (0, 0, -th * 0.15), (tw * 1.12, tl * 1.08, th * 1.25), m, self.torso_piv)

    def part_hump(self, q):
        tw, tl, th = self.p["torso"]
        sphere(f"{self.name}_hump", (0, q.get("y", -0.5), th * 0.6), (tw * 0.8, tl * 0.5, th * 0.7),
               self.pmat if q.get("pcolor") else self.skin, self.torso_piv)

    def part_mane(self, q):
        sphere(f"{self.name}_mane", (0, -0.1, 0.25), tuple(q.get("scale", [0.55, 0.5, 0.6])), self.pmat, self.neck)

    def part_blob(self, q):
        """Free ellipsoid on head|torso|neck. pos, scale, mat: skin|accent|pattern|dark"""
        par = {"head": self.head, "torso": self.torso_piv, "neck": self.neck}[q.get("on", "head")]
        base = self.hc if q.get("on", "head") == "head" else Vector((0, 0, 0))
        mat = {"skin": self.skin, "accent": self.acc, "pattern": self.pmat, "dark": self.dark}[q.get("mat", "skin")]
        sphere(f"{self.name}_blob{len(par.children)}", tuple(base + Vector(q["pos"])), tuple(q["scale"]), mat, par,
               rot=tuple(q.get("rot", (0, 0, 0))))

    def part_gills(self, q):
        """Axolotl gill stalks."""
        c = self.hc
        hw, hl, hh = self.p["head"]
        m = principled(f"{self.name}_gillm", tuple(q.get("color", [0.95, 0.35, 0.5])), rough=0.5, sheen=0.5)
        for s in (-1, 1):
            for k, a in enumerate((0.5, 0.0, -0.5)):
                base = c + Vector((s * hw * 0.85, hl * 0.2, hh * 0.1 + k * 0.12 * 0 + a * 0.25))
                tip = base + Vector((s * 0.45, 0.25, a * 0.6 + 0.15))
                tube(f"{self.name}_gill{s}{k}", [tuple(base), tuple((base + tip) / 2 + Vector((0, 0, 0.08))), tuple(tip)],
                     [1, 0.9, 0.7], 0.06, m, self.head)

    # ---------------------------------------------------------------- animation
    def key(self, f, loc=(0, 0, 0), rot=0.0, walk=None, head=(0, 0, 0), neck=0.0, tail=0.0, trunk=0.0, blink=0.0,
            mouth=0.0, bob=0.0, roll=0.0):
        self.root.location = loc; self.root.rotation_euler = (0, 0, rot)
        self.root.keyframe_insert("location", frame=f); self.root.keyframe_insert("rotation_euler", frame=f)
        biped = self.p["type"] == "biped"
        for i, l in enumerate(self.legs):
            if walk is None:
                a = 0.0
            else:
                a = math.sin(walk + (0, math.pi)[i % 2] + (math.pi if (not biped and i >= 2) else 0)) * (0.45 if biped else 0.38)
            l.rotation_euler = (a, 0, 0); l.keyframe_insert("rotation_euler", frame=f)
        self.body.location = (0, 0, bob); self.body.rotation_euler = (0, roll, 0)
        self.body.keyframe_insert("location", frame=f); self.body.keyframe_insert("rotation_euler", frame=f)
        self.neck.rotation_euler = (-math.radians(self.p["pitch"]) + neck, 0, 0)
        self.neck.keyframe_insert("rotation_euler", frame=f)
        self.head.rotation_euler = head; self.head.keyframe_insert("rotation_euler", frame=f)
        fish = self.p["type"] == "fish"
        for i, t in enumerate(self.tail):
            if fish:
                t.rotation_euler = (0, 0, tail * (0.25 + 0.12 * i))
            else:
                t.rotation_euler = (0.08 * (1 if not biped else 0.3), 0, tail * (0.25 + 0.08 * i))
            t.keyframe_insert("rotation_euler", frame=f)
        for i, t in enumerate(self.trunk):
            t.rotation_euler = (-trunk * 0.35, 0, 0); t.keyframe_insert("rotation_euler", frame=f)
        for k, fn in enumerate(self.fins):
            fn.rotation_euler = (0, 0, (1 if k else -1) * 0.25 * math.sin(f * 0.15)); fn.keyframe_insert("rotation_euler", frame=f)
        for k, w in enumerate(self.wings):
            w.rotation_euler = (0, (1 if k else -1) * 0.15 * mouth, 0); w.keyframe_insert("rotation_euler", frame=f)
        es = self.eye_s
        for e in self.eyes:
            e.scale = (es, es * 0.85, es * 1.05 * (1 - 0.92 * blink)); e.keyframe_insert("scale", frame=f)
        mx, my, mz = self.mouth_base
        self.mouth.scale = (mx, my, mz + 0.14 * mouth * self.p["head"][2]); self.mouth.keyframe_insert("scale", frame=f)

    # ---------------------------------------------------------------- geometry helpers for cameras
    def bounds(self):
        bpy.context.view_layer.update()
        xs, ys, zs = [], [], []
        for o in bpy.data.objects:
            if o.type in ('MESH', 'CURVE') and o.name.startswith(self.name + "_"):
                for v in o.bound_box:
                    w = o.matrix_world @ Vector(v)
                    xs.append(w.x); ys.append(w.y); zs.append(w.z)
        return (min(xs), max(xs)), (min(ys), max(ys)), (min(zs), max(zs))

    def head_pos(self):
        bpy.context.view_layer.update()
        return (self.head.matrix_world @ self.hc)

    def tail_pos(self):
        bpy.context.view_layer.update()
        if self.tail:
            return self.tail[len(self.tail) // 2].matrix_world.translation.copy()
        return self.torso_piv.matrix_world @ Vector((0, self.p["torso"][1], 0))
