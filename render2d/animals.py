"""Animales 2D paramétricos (estilo plano). Unidades locales: ~1 = largo del cuerpo.
El origen está en el suelo, bajo el centro del cuerpo; y negativo = arriba; miran a la derecha.

Uso: a = Quad(**params); a.draw(ctx, t, **estado)
Estado común: walk (0..1 intensidad), speed (pasos/seg), mouth (0..1), pitch (rad, + = cabeza abajo),
blink (bool), tail_sway, tongue (0..1), rear (rad, se para en 2 patas), curl (0..1 hacerse bola).
"""
import math
import cairo
from lib2d import hexc, mix, ellipse, fill, ease, TAU

BLACK = (0.08, 0.06, 0.07, 1)


def C(c):
    return hexc(c) if isinstance(c, str) else c


def darker(c, k=0.22):
    return mix(c, (0, 0, 0, 1), k)


def lighter(c, k=0.3):
    return mix(c, (1, 1, 1, 1), k)


def spline(ctx, pts, closed=True, tension=0.5):
    """Catmull-Rom -> bezier."""
    n = len(pts)
    if n < 3:
        return
    ctx.move_to(*pts[0])
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        p0 = pts[(i - 1) % n] if closed or i > 0 else pts[0]
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if closed or i + 2 < n else pts[-1]
        k = tension / 3 * 2
        c1 = (p1[0] + (p2[0] - p0[0]) * k / 2, p1[1] + (p2[1] - p0[1]) * k / 2)
        c2 = (p2[0] - (p3[0] - p1[0]) * k / 2, p2[1] - (p3[1] - p1[1]) * k / 2)
        ctx.curve_to(*c1, *c2, *p2)
    if closed:
        ctx.close_path()


def poly(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def stroke(ctx, w, c, cap=cairo.LINE_CAP_ROUND):
    ctx.set_line_width(w); ctx.set_line_cap(cap); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_source_rgba(*c); ctx.stroke()


def rot(p, a, o=(0, 0)):
    x, y = p[0] - o[0], p[1] - o[1]
    c, s = math.cos(a), math.sin(a)
    return (o[0] + x * c - y * s, o[1] + x * s + y * c)


def tube(ctx, pts, widths):
    """Forma alargada que pasa por pts con anchos dados (para colas, cuellos, trompas)."""
    left, right = [], []
    n = len(pts)
    for i in range(n):
        a = pts[max(0, i - 1)]; b = pts[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        w = widths[i] / 2
        left.append((pts[i][0] + nx * w, pts[i][1] + ny * w))
        right.append((pts[i][0] - nx * w, pts[i][1] - ny * w))
    allp = left + right[::-1]
    ctx.move_to(*allp[0])
    for p in allp[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def bezier_pts(p0, p1, p2, p3, n=14):
    out = []
    for i in range(n + 1):
        t = i / n; m = 1 - t
        out.append((m ** 3 * p0[0] + 3 * m * m * t * p1[0] + 3 * m * t * t * p2[0] + t ** 3 * p3[0],
                    m ** 3 * p0[1] + 3 * m * m * t * p1[1] + 3 * m * t * t * p2[1] + t ** 3 * p3[1]))
    return out


def eye(ctx, x, y, r, blink=False, white=True, angry=False):
    if blink:
        ctx.move_to(x - r, y); ctx.line_to(x + r, y); stroke(ctx, r * 0.45, BLACK)
        return
    if white:
        ellipse(ctx, x, y, r * 1.45, r * 1.45); fill(ctx, (1, 1, 1, 1))
    ellipse(ctx, x + r * 0.15, y, r, r); fill(ctx, BLACK)
    ellipse(ctx, x + r * 0.45, y - r * 0.4, r * 0.35, r * 0.35); fill(ctx, (1, 1, 1, 1))
    if angry:
        ctx.move_to(x - r * 1.8, y - r * 2.2); ctx.line_to(x + r * 1.8, y - r * 1.1); stroke(ctx, r * 0.6, BLACK)


# ============================================================ CUADRÚPEDOS
QDEF = dict(col="#9C7A5B", belly=None, pat=None, patc=None, bl=1.0, bh=0.42, leg=0.42, lw=0.11, legf=1.0, foot="hoof",
            hump=0.0, sag=0.02, neck=0.2, neck_ang=30, neck_w=0.17, head=(0.3, 0.19), snout=0.5, snout_h=0.6,
            ear=None, eye=0.022, tail=0.35, tail_w=0.05, tail_type="thin", tail_ang=40, extras=(), sprawl=False,
            hoofc=None, rump=0.0, jaw=0.45)


class Quad:
    def __init__(self, **kw):
        p = dict(QDEF); p.update(kw)
        self.p = p
        self.col = C(p["col"])
        self.bel = C(p["belly"]) if p["belly"] else lighter(self.col, 0.25)
        self.dark = darker(self.col, 0.25)
        self.patc = C(p["patc"]) if p["patc"] else darker(self.col, 0.45)
        self.ex = {e[0] if isinstance(e, tuple) else e: (e[1] if isinstance(e, tuple) and len(e) > 1 else {}) for e in p["extras"]}

    # --- geometría básica
    def frame(self):
        p = self.p
        bl, bh, leg = p["bl"], p["bh"], p["leg"]
        yb = -leg * 0.92
        top = yb - bh
        hx, fx = -bl / 2, bl / 2
        return bl, bh, leg, yb, top, hx, fx

    def lift(self, x):
        bl, bh, leg, yb, top, hx, fx = self.frame()
        return -leg * (self.p["legf"] - 1) * max(0.0, (x - hx) / bl)

    def head_anchor(self, pitch=0.0, rear=0.0):
        p = self.p
        bl, bh, leg, yb, top, hx, fx = self.frame()
        nb = (fx - 0.08, top + bh * 0.3 - p["hump"] * 0.5 + self.lift(fx))
        a = -math.radians(p["neck_ang"]) + pitch
        ne = (nb[0] + math.cos(a) * p["neck"], nb[1] + math.sin(a) * p["neck"])
        return nb, ne, a

    def head_pos(self, pitch=0.0):
        """Punto (local) del ojo/cabeza, útil para colocar efectos."""
        nb, ne, a = self.head_anchor(pitch)
        hl, hh = self.p["head"]
        return (ne[0] + hl * 0.35, ne[1])

    def mouth_pos(self, pitch=0.0):
        nb, ne, a = self.head_anchor(pitch)
        hl, hh = self.p["head"]
        hp = 0.35 * pitch
        return rot((ne[0] + hl * (0.45 + self.p["snout"] * 0.6), ne[1] + hh * 0.25), hp, ne)

    def tail_pos(self):
        bl, bh, leg, yb, top, hx, fx = self.frame()
        p = self.p
        a = math.radians(p["tail_ang"])
        return (hx - 0.02 - math.cos(a) * p["tail"], top + bh * 0.25 + math.sin(a) * p["tail"])

    # --- partes
    def limb(self, ctx, x, y0, swing, col, front, t_lift=0.0):
        p = self.p
        L = (-y0) * (1.0 if not front else 1.0)
        w = p["lw"] * (1.0 if front else 1.1)
        a1 = swing
        bend = (0.35 if front else -0.35) * max(0, t_lift)
        up = L * 0.52; lo = L * 0.5
        kx, ky = x + math.sin(a1) * up, y0 + math.cos(a1) * up
        a2 = a1 + bend
        fx, fy = kx + math.sin(a2) * lo, ky + math.cos(a2) * lo
        if p["sprawl"]:
            kx, ky = x + 0.08 * (1 if front else -1) + math.sin(a1) * up * 0.6, y0 + up * 0.8
            fx, fy = kx + math.sin(a1) * 0.05, ky + lo * 0.75
        ellipse(ctx, x, y0 + up * 0.1, w * 1.2, up * 0.42, a1 * 0.5); fill(ctx, col)
        ctx.move_to(x, y0 + up * 0.25); ctx.line_to(kx, ky); stroke(ctx, w * 1.5, col)
        ctx.move_to(kx, ky); ctx.line_to(fx, fy); stroke(ctx, w * (1.15 if p["foot"] == "column" else 1.0), col)
        if "leg_stripes" in self.ex:
            for j in range(4):
                k = 0.3 + j * 0.17
                q = (x + (kx - x) * k * 2 if k < 0.5 else kx + (fx - kx) * (k - 0.5) * 2, y0 + (ky - y0) * k * 2 if k < 0.5 else ky + (fy - ky) * (k - 0.5) * 2)
                ctx.move_to(q[0] - w * 0.7, q[1]); ctx.line_to(q[0] + w * 0.7, q[1] + 0.01); stroke(ctx, 0.022, self.patc, cap=cairo.LINE_CAP_BUTT)
            ctx.move_to(kx, ky + 0.03); ctx.line_to(fx, fy - 0.02); stroke(ctx, w * 0.75, lighter(self.patc, 0.0))
        f = p["foot"]
        hc = C(p["hoofc"]) if p["hoofc"] else darker(col, 0.5)
        if f == "hoof":
            poly(ctx, [(fx - w * 0.55, fy - w * 0.3), (fx + w * 0.55, fy - w * 0.3), (fx + w * 0.7, fy + w * 0.25), (fx - w * 0.6, fy + w * 0.25)])
            fill(ctx, hc)
        elif f == "column":
            ellipse(ctx, fx, fy, w * 0.85, w * 0.35); fill(ctx, col)
            for j in range(3):
                ellipse(ctx, fx + (j - 0.5) * w * 0.45, fy + w * 0.12, w * 0.16, w * 0.12); fill(ctx, lighter(col, 0.35))
        elif f in ("paw", "claw", "knuckle"):
            ellipse(ctx, fx + w * 0.3, fy + w * 0.05, w * 0.85, w * 0.42); fill(ctx, col)
            if f == "claw" or f == "knuckle":
                for j in range(3):
                    cx = fx + w * 0.6 + j * w * 0.22
                    ctx.move_to(cx, fy + w * 0.1); ctx.curve_to(cx + w * 0.35, fy + w * 0.1, cx + w * 0.45, fy + w * 0.3, cx + w * 0.4, fy + w * 0.45)
                    stroke(ctx, w * 0.16, (0.93, 0.9, 0.8, 1))
        elif f == "web":
            poly(ctx, [(fx - w * 0.2, fy - w * 0.2), (fx + w * 1.2, fy + w * 0.05), (fx + w * 1.1, fy + w * 0.4), (fx - w * 0.3, fy + w * 0.35)])
            fill(ctx, darker(col, 0.15))
        return fx, fy

    def draw_tail(self, ctx, t, sway, sp):
        p = self.p
        bl, bh, leg, yb, top, hx, fx = self.frame()
        base = (hx + 0.06, top + bh * 0.28)
        a = math.radians(p["tail_ang"]) + sway
        L = p["tail"]; tw = p["tail_w"]
        typ = p["tail_type"]
        if typ in ("flat", "paddle"):
            # cola plana (castor/ornitorrinco)
            end = (base[0] - L * math.cos(a), base[1] + L * math.sin(a))
            ctx.save(); ctx.translate(*base); ctx.rotate(math.pi - a)
            ellipse(ctx, L * 0.55, 0, L * 0.55, tw * 2.2); fill(ctx, self.patc if typ == "paddle" else darker(self.col, 0.3))
            ctx.restore()
            return end
        pts = bezier_pts(base, (base[0] - L * 0.35, base[1] - 0.05), (base[0] - L * 0.7 * math.cos(a), base[1] + L * 0.6 * math.sin(a)),
                         (base[0] - L * math.cos(a), base[1] + L * math.sin(a) + 0.02 * math.sin(t * 3)))
        if typ == "thick" or typ == "club" or typ == "spikes" or typ == "stiff":
            ws = [tw * 2.6 * (1 - i / len(pts)) + tw * 0.4 for i in range(len(pts))]
        elif typ == "bushy":
            ws = [tw * (1 + 5 * math.sin(math.pi * min(1, i / len(pts) * 1.05))) for i in range(len(pts))]
        else:
            ws = [tw * (1 - 0.7 * i / len(pts)) for i in range(len(pts))]
        tube(ctx, pts, ws); fill(ctx, self.col if typ != "bushy" else darker(self.col, 0.12))
        if typ == "bushy":
            for i in range(4, len(pts), 2):
                ctx.move_to(*pts[i]); ctx.line_to(pts[i][0] - 0.02, pts[i][1] + ws[i] * 0.7)
            stroke(ctx, 0.012, darker(self.col, 0.3))
        end = pts[-1]
        if typ == "tuft":
            ellipse(ctx, end[0], end[1] + 0.03, 0.035, 0.06); fill(ctx, darker(self.col, 0.45))
        if typ == "club":
            ellipse(ctx, end[0], end[1], 0.11, 0.075); fill(ctx, darker(self.col, 0.2))
            ellipse(ctx, end[0] - 0.03, end[1] - 0.02, 0.05, 0.03); fill(ctx, lighter(self.col, 0.15))
        if typ == "spikes":
            for j, k in enumerate((0.72, 0.85)):
                q = pts[int(k * (len(pts) - 1))]
                for s in (-1, 1):
                    ctx.move_to(q[0] - 0.03, q[1]); ctx.line_to(q[0] - 0.14, q[1] - 0.17 * s * (1 if s < 0 else 0.6) - (0.02 if s > 0 else 0))
                    ctx.line_to(q[0] + 0.03, q[1]); ctx.close_path(); fill(ctx, (0.92, 0.88, 0.75, 1))
        return end

    def back_extras(self, ctx, t):
        p = self.p
        bl, bh, leg, yb, top, hx, fx = self.frame()
        if "sail" in self.ex:
            o = self.ex["sail"]; hh = o.get("h", 0.5); c = C(o.get("c", "#C8553D"))
            pts = [(hx + 0.12, top + 0.06)]
            for i in range(9):
                k = i / 8
                x = hx + 0.12 + (bl - 0.3) * k
                pts.append((x, top + 0.04 - hh * math.sin(math.pi * (0.1 + 0.85 * k)) ** 0.8))
            pts.append((fx - 0.18, top + 0.06))
            spline(ctx, pts, closed=True, tension=0.4); fill(ctx, c)
            for i in range(1, 9):
                x, y = pts[i]
                ctx.move_to(x, top + 0.06); ctx.line_to(x, y + 0.01); stroke(ctx, 0.014, darker(c, 0.3))
        if "plates" in self.ex:
            o = self.ex["plates"]; c = C(o.get("c", "#C46A3A")); n = o.get("n", 9); hh = o.get("h", 0.24)
            for i in range(n):
                k = (i + 0.5) / n
                x = hx + 0.05 + (bl + 0.05) * k
                y = top + 0.06 - 0.06 * math.sin(math.pi * k)
                s = hh * (0.45 + 0.55 * math.sin(math.pi * k))
                poly(ctx, [(x - s * 0.38, y + 0.04), (x - s * 0.1, y - s * 0.9), (x + s * 0.12, y - s), (x + s * 0.4, y + 0.04)])
                fill(ctx, c if i % 2 == 0 else darker(c, 0.12))
        if "quills" in self.ex:
            o = self.ex["quills"]; c = C(o.get("c", "#E8DCC0"))
            for i in range(26):
                k = i / 25
                x = hx + 0.02 + (bl - 0.05) * k
                y = top + 0.08 + 0.02 * math.sin(k * 7)
                ang = -math.pi / 2 - 0.9 + 1.4 * k
                L = 0.14 + 0.03 * math.sin(i * 1.7)
                ctx.move_to(x, y); ctx.line_to(x - math.cos(ang) * -L * 0.2 + math.cos(ang + 1.2) * 0.0, y)
                ctx.move_to(x, y); ctx.line_to(x - L * 0.75, y - L * 0.7 + 0.12 * k)
                stroke(ctx, 0.018, c)
                ctx.move_to(x - L * 0.45, y - L * 0.42 + 0.07 * k); ctx.line_to(x - L * 0.75, y - L * 0.7 + 0.12 * k)
                stroke(ctx, 0.018, BLACK)

    def body_pattern(self, ctx, t):
        p = self.p
        bl, bh, leg, yb, top, hx, fx = self.frame()
        pat = p["pat"]
        pc = self.patc
        if pat in ("stripes", "stripes_front", "stripes_back", "stripes_rump"):
            n = 11
            for i in range(n):
                k = i / (n - 1)
                if pat == "stripes_front" and k < 0.55: continue
                if pat in ("stripes_back", "stripes_rump") and k > 0.45: continue
                x = hx + bl * k
                ctx.move_to(x, top - 0.05); ctx.curve_to(x + 0.03, top + bh * 0.4, x - 0.02, top + bh * 0.6, x + 0.01, top + bh * (0.55 if pat == "stripes_rump" else 0.75))
                stroke(ctx, 0.035, pc)
        elif pat == "spots":
            for i in range(14):
                x = hx + 0.08 + (bl - 0.16) * ((i * 0.618) % 1)
                y = top + 0.06 + (bh - 0.12) * ((i * 0.381 + 0.2) % 1)
                ellipse(ctx, x, y, 0.035, 0.028); fill(ctx, pc)
        elif pat == "scales":
            for r in range(5):
                for i in range(9):
                    x = hx + 0.03 + i * bl / 8.5 + (r % 2) * 0.05
                    y = top + 0.04 + r * bh / 5
                    ctx.move_to(x - 0.065, y); ctx.curve_to(x - 0.06, y + 0.07, x + 0.06, y + 0.07, x + 0.065, y)
                    ctx.close_path(); fill(ctx, mix(self.col, pc, 0.25 + 0.1 * (i % 2)))
                    ctx.move_to(x - 0.065, y); ctx.curve_to(x - 0.06, y + 0.07, x + 0.06, y + 0.07, x + 0.065, y)
                    stroke(ctx, 0.008, pc)
        elif pat == "armor":
            for r in range(4):
                for i in range(10):
                    x = hx + 0.06 + i * bl / 10 + (r % 2) * 0.04
                    y = top + 0.05 + r * bh / 5.5
                    ellipse(ctx, x, y, 0.035, 0.026); fill(ctx, pc)
                    if r == 0:
                        poly(ctx, [(x - 0.03, y), (x, y - 0.07), (x + 0.03, y)]); fill(ctx, pc)
        elif pat == "fur":
            for i in range(30):
                x = hx + bl * ((i * 0.618) % 1)
                y = top + 0.05 + (bh - 0.05) * ((i * 0.27 + 0.1) % 1)
                ctx.move_to(x, y); ctx.curve_to(x - 0.01, y + 0.03, x - 0.03, y + 0.05, x - 0.045, y + 0.06)
                stroke(ctx, 0.012, pc)
        elif pat == "saddle":
            ellipse(ctx, 0.02, top + bh * 0.3, bl * 0.35, bh * 0.35); fill(ctx, pc)
        elif pat == "wrinkles":
            for i in range(6):
                x = hx + 0.15 + i * bl / 7
                ctx.move_to(x, top + 0.08); ctx.curve_to(x + 0.03, top + bh * 0.4, x - 0.02, top + bh * 0.6, x + 0.02, yb - 0.05)
                stroke(ctx, 0.01, mix(self.col, pc, 0.4))
        elif pat == "anteater":
            ctx.move_to(fx + 0.05, top + bh * 0.25); ctx.line_to(fx - 0.15, top + bh * 0.95); ctx.line_to(-0.1, top + 0.02); ctx.line_to(0.05, top - 0.04); ctx.close_path(); fill(ctx, (0.95, 0.93, 0.88, 1))
            ctx.move_to(fx + 0.05, top + bh * 0.4); ctx.line_to(fx - 0.1, top + bh * 0.95); ctx.line_to(-0.02, top + 0.06); ctx.line_to(0.08, top + 0.04); ctx.close_path(); fill(ctx, pc)

    def draw(self, ctx, t, walk=0.0, speed=1.6, mouth=0.0, pitch=0.0, blink=False, tail_sway=None, tongue=0.0,
             rear=0.0, curl=0.0, look=0.0, head_turn=0.0, glow=None, shake=0.0):
        p = self.p
        bl, bh, leg, yb, top, hx, fx = self.frame()
        ph = t * TAU * speed * 0.5
        sw = 0.38 * walk
        if tail_sway is None:
            tail_sway = 0.12 * math.sin(t * 2.2) + 0.1 * walk * math.sin(ph * 2)
        bob = -0.012 * walk * abs(math.sin(ph))
        ctx.save()
        if rear:
            ctx.translate(hx + 0.15, 0); ctx.rotate(-rear); ctx.translate(-(hx + 0.15), 0)
        ctx.translate(0, bob)
        if curl > 0:
            self._draw_curl(ctx, t, curl)
            ctx.restore(); return
        # patas lejanas
        dk = self.dark
        legx_f, legx_h = fx - 0.16, hx + 0.17
        self.limb(ctx, legx_f + 0.04, yb + 0.02 + self.lift(legx_f), -sw * math.sin(ph + math.pi), dk, True, math.sin(ph + math.pi))
        self.limb(ctx, legx_h + 0.04, yb + 0.02, -sw * math.sin(ph), dk, False, math.sin(ph))
        # cola
        self.draw_tail(ctx, t, tail_sway, ph)
        self.back_extras(ctx, t)
        # cuerpo
        pts = [(hx - 0.02, top + bh * 0.45), (hx + 0.06 - p["rump"] * 0.1, top + 0.03 - p["rump"]), (0.0, top - 0.01 + p["sag"] * 0.3),
               (fx - 0.14, top - p["hump"]), (fx + 0.04, top + bh * 0.42 - p["hump"] * 0.3), (fx - 0.1, yb + 0.02),
               (0.0, yb + p["sag"]), (hx + 0.1, yb - 0.01)]
        pts = [(x, y + self.lift(x)) for x, y in pts]
        spline(ctx, pts); fill(ctx, self.col)
        ctx.save(); spline(ctx, pts); ctx.clip()
        if p["legf"] != 1.0:
            ctx.translate(0, self.lift(0)); ctx.rotate(math.atan2(-p["leg"] * (p["legf"] - 1), bl))
        ellipse(ctx, 0.02, yb + 0.02, bl * 0.48, bh * 0.28); fill(ctx, self.bel)
        self.body_pattern(ctx, t)
        if "pouch" in self.ex:
            ellipse(ctx, 0.05, yb - 0.04, 0.16, 0.09); fill(ctx, darker(self.col, 0.15))
        if glow:
            g = cairo.RadialGradient(glow[0], glow[1], 0.01, glow[0], glow[1], 0.5)
            g.add_color_stop_rgba(0, *glow[2][:3], 0.85); g.add_color_stop_rgba(1, *glow[2][:3], 0)
            ctx.rectangle(-3, -3, 6, 6); ctx.set_source(g); ctx.fill()
        ctx.restore()
        if "armor_spikes" in self.ex:
            for i in range(7):
                x = hx + 0.1 + i * (bl - 0.2) / 6
                for s in (0, 1):
                    yy = top + bh * (0.35 + 0.35 * s)
                    poly(ctx, [(x - 0.03, yy), (x, yy - 0.0) if False else (x - 0.01, yy + 0.08), (x + 0.03, yy)])
            pass
        if "pouch" in self.ex and self.ex["pouch"].get("baby"):
            bx, by = 0.12, yb - 0.08
            ellipse(ctx, bx, by, 0.07, 0.055); fill(ctx, lighter(self.col, 0.15))
            eye(ctx, bx + 0.03, by - 0.01, 0.012)
        # patas cercanas
        self.limb(ctx, legx_f, yb + self.lift(legx_f), sw * math.sin(ph + math.pi), self.col, True, math.sin(ph + math.pi))
        self.limb(ctx, legx_h, yb, sw * math.sin(ph), self.col, False, math.sin(ph))
        if "spur" in self.ex:
            ctx.move_to(legx_h + 0.02, -0.1); ctx.line_to(legx_h + 0.12, -0.13); ctx.line_to(legx_h + 0.04, -0.07); ctx.close_path()
            fill(ctx, C(self.ex["spur"].get("c", "#F5E6A8")))
        # cuello + cabeza
        self.draw_head(ctx, t, mouth, pitch + 0.03 * walk * math.sin(ph * 2), blink, tongue, look, shake)
        ctx.restore()

    def _draw_curl(self, ctx, t, curl):
        bl, bh, leg, yb, top, hx, fx = self.frame()
        r = (bh + leg) * 0.55
        cy = -r
        ellipse(ctx, 0, cy, r, r); fill(ctx, self.col)
        ctx.save(); ellipse(ctx, 0, cy, r, r); ctx.clip()
        if self.p["pat"] == "scales":
            for ring in range(4):
                for i in range(12):
                    a = i / 12 * TAU + ring * 0.25 + t * 0.0
                    rr = r * (1 - ring * 0.22)
                    x, y = math.cos(a) * rr, cy + math.sin(a) * rr
                    ctx.save(); ctx.translate(x, y); ctx.rotate(a + math.pi / 2)
                    ctx.move_to(-0.07, 0); ctx.curve_to(-0.06, 0.08, 0.06, 0.08, 0.07, 0); ctx.close_path()
                    fill(ctx, mix(self.col, self.patc, 0.2 + 0.1 * (i % 2)))
                    ctx.move_to(-0.07, 0); ctx.curve_to(-0.06, 0.08, 0.06, 0.08, 0.07, 0); stroke(ctx, 0.008, self.patc)
                    ctx.restore()
        ctx.restore()
        ellipse(ctx, 0, cy, r, r); stroke(ctx, 0.012, self.patc)

    def draw_head(self, ctx, t, mouth, pitch, blink, tongue, look, shake):
        p = self.p
        nb, ne, a = self.head_anchor(pitch)
        hl, hh = p["head"]
        ex = self.ex
        nw = p["neck_w"]
        # cuello
        if p["neck"] > 0.01:
            pts = bezier_pts(nb, (nb[0] + (ne[0] - nb[0]) * 0.4, nb[1] + (ne[1] - nb[1]) * 0.3),
                             (nb[0] + (ne[0] - nb[0]) * 0.75, nb[1] + (ne[1] - nb[1]) * 0.8), ne, 10)
            tube(ctx, pts, [nw * 1.6 * (1 - i / 10) + nw * 0.9 * (i / 10) for i in range(11)]); fill(ctx, self.col)
            if p["pat"] in ("stripes", "stripes_front", "half_zebra") or "neck_stripes" in ex:
                for i in range(2, 10, 2):
                    q = pts[i]
                    ctx.move_to(q[0] - 0.02, q[1] - nw * 0.6); ctx.line_to(q[0] + 0.02, q[1] + nw * 0.6); stroke(ctx, 0.03, self.patc)
            if "mane" in ex:
                for i in range(1, 10):
                    q = pts[i]
                    ctx.move_to(q[0], q[1] - nw * 0.5); ctx.line_to(q[0] - 0.03, q[1] - nw * 0.5 - 0.06); stroke(ctx, 0.03, C(ex["mane"].get("c", "#3A2A1E")))
        hp = 0.35 * pitch + shake * 0.15 * math.sin(t * 40)
        ctx.save(); ctx.translate(*ne); ctx.rotate(hp)
        sn = p["snout"]
        # partes traseras de la cabeza
        if "frill" in ex:
            c = C(ex["frill"].get("c", "#B85C38"))
            spline(ctx, [(0.05, 0.12), (-0.22, 0.02), (-0.3, -0.3), (-0.12, -0.52), (0.08, -0.4), (0.15, -0.05)]); fill(ctx, c)
            spline(ctx, [(0.03, 0.05), (-0.16, -0.02), (-0.2, -0.28), (-0.08, -0.42), (0.06, -0.32), (0.1, -0.05)]); fill(ctx, lighter(c, 0.12))
            for i in range(6):
                a_ = 2.0 + i * 0.42
                ellipse(ctx, -0.07 + math.cos(a_) * 0.27, -0.2 - math.sin(a_) * 0.3, 0.025, 0.025); fill(ctx, (0.93, 0.88, 0.75, 1))
        if "antlers" in ex:
            self._antlers(ctx, ex["antlers"])
        if "crest_tube" in ex:
            c = C(ex["crest_tube"].get("c", "#C0573A"))
            pts = bezier_pts((hl * 0.3, -hh * 0.35), (0.0, -0.25), (-0.25, -0.33), (-0.48, -0.28), 12)
            tube(ctx, pts, [0.07 - 0.02 * i / 12 for i in range(13)]); fill(ctx, c)
        if "casque" in ex:
            c = C(ex["casque"].get("c", "#8A6A3A"))
            spline(ctx, [(hl * 0.05, -hh * 0.3), (hl * 0.2, -hh * 1.6), (hl * 0.45, -hh * 1.3), (hl * 0.55, -hh * 0.3)]); fill(ctx, c)
        if "ears" in ex or p["ear"]:
            et = p["ear"] or "round"
            ec = darker(self.col, 0.15)
            if et == "round":
                ellipse(ctx, hl * 0.05, -hh * 0.55, hh * 0.28, hh * 0.24); fill(ctx, ec)
            elif et == "point":
                poly(ctx, [(-hl * 0.05, -hh * 0.3), (-hl * 0.02, -hh * 1.05), (hl * 0.2, -hh * 0.4)]); fill(ctx, ec)
            elif et == "long":
                ellipse(ctx, -hl * 0.08, -hh * 0.75, hh * 0.18, hh * 0.5, -0.5); fill(ctx, ec)
            elif et == "big":
                ellipse(ctx, -hl * 0.1, hh * 0.05, hh * 0.65, hh * 0.85, 0.2); fill(ctx, ec)
                ellipse(ctx, -hl * 0.06, hh * 0.08, hh * 0.45, hh * 0.65, 0.2); fill(ctx, lighter(ec, 0.15))
        # mandíbula inferior (se abre)
        jaw_a = mouth * p["jaw"] * 1.6
        jw = hl * (0.45 + sn * 0.55)
        if mouth > 0.02:
            ctx.save(); ctx.translate(hl * 0.05, hh * 0.15); ctx.rotate(jaw_a)
            ellipse(ctx, jw * 0.5, 0, jw * 0.55, hh * 0.32); fill(ctx, (0.45, 0.12, 0.16, 1))
            ctx.restore()
        if "tusks_down" in ex:
            ctx.save(); ctx.translate(hl * 0.05, hh * 0.15); ctx.rotate(jaw_a)
            o = ex["tusks_down"]; L = o.get("len", 0.25)
            pts = bezier_pts((jw * 0.85, hh * 0.15), (jw * 0.95, hh * 0.15 + L * 0.6), (jw * 0.75, hh * 0.15 + L), (jw * 0.5, hh * 0.15 + L * 0.95), 10)
            tube(ctx, pts, [0.045 * (1 - i / 11) + 0.01 for i in range(11)]); fill(ctx, (0.96, 0.93, 0.84, 1))
            ctx.restore()
        # cabeza
        shp = ex.get("head_shape", {}).get("k", "ellipse") if "head_shape" in ex else "ellipse"
        skull = [(-hl * 0.15, 0.0), (0.0, -hh * 0.55), (hl * 0.35, -hh * 0.5), (hl * (0.4 + sn * 0.5), -hh * 0.5 * p["snout_h"]),
                 (hl * (0.45 + sn * 0.6), hh * 0.05), (hl * (0.35 + sn * 0.5), hh * 0.35 * p["snout_h"] + hh * 0.1), (hl * 0.2, hh * 0.45), (-hl * 0.05, hh * 0.35)]
        if mouth > 0.02:
            ctx.save(); ctx.translate(hl * 0.05, hh * 0.15); ctx.rotate(jaw_a)
            ellipse(ctx, jw * 0.48, hh * 0.02, jw * 0.52, hh * 0.24); fill(ctx, darker(self.col, 0.05))
            if "teeth" in ex:
                for i in range(int(ex["teeth"].get("n", 6))):
                    x = jw * (0.25 + 0.65 * i / max(1, ex["teeth"].get("n", 6) - 1))
                    poly(ctx, [(x - 0.012, -hh * 0.18), (x, -hh * 0.32), (x + 0.012, -hh * 0.18)]); fill(ctx, (1, 1, 0.95, 1))
            ctx.restore()
        spline(ctx, skull); fill(ctx, self.col)
        if "bill" in ex:
            c = C(ex["bill"].get("c", "#3B3A3F"))
            spline(ctx, [(hl * 0.3, -hh * 0.25), (hl * 0.9, -hh * 0.35), (hl * 1.15, -hh * 0.05), (hl * 0.95, hh * 0.25), (hl * 0.3, hh * 0.2)]); fill(ctx, c)
        if p["pat"] == "half_zebra" or "face_stripes" in ex:
            ctx.save(); spline(ctx, skull); ctx.clip()
            for i in range(5):
                x = -hl * 0.1 + i * hl * 0.14
                ctx.move_to(x, -hh); ctx.line_to(x + 0.03, hh); stroke(ctx, 0.022, self.patc)
            ctx.restore()
        if "cheek_bumps" in ex:
            ellipse(ctx, hl * 0.25, hh * 0.42, hh * 0.22, hh * 0.18); fill(ctx, darker(self.col, 0.12))
            ellipse(ctx, hl * 0.55, hh * 0.38, hh * 0.15, hh * 0.13); fill(ctx, darker(self.col, 0.12))
        # boca / nariz
        mx = hl * (0.4 + sn * 0.55)
        if "bill" not in ex:
            ctx.move_to(mx, hh * 0.18); ctx.curve_to(mx - 0.05, hh * 0.28, hl * 0.3, hh * 0.3, hl * 0.2, hh * 0.25)
            stroke(ctx, 0.012, darker(self.col, 0.45))
            ellipse(ctx, hl * (0.42 + sn * 0.55), -hh * 0.12, 0.012, 0.009); fill(ctx, darker(self.col, 0.6))
        if tongue > 0.02:
            L = tongue * ex.get("tongue", {}).get("len", 0.5)
            pts = [(mx, hh * 0.2)]
            for i in range(1, 12):
                k = i / 11
                pts.append((mx + L * k, hh * 0.2 + 0.05 * k + 0.02 * math.sin(t * 20 + k * 5)))
            tube(ctx, pts, [0.03 * (1 - 0.5 * i / 12) for i in range(12)]); fill(ctx, hexc("#E05A7A"))
        # cuernos y extras del frente
        if "nose_horn" in ex:
            o = ex["nose_horn"]; L = o.get("len", 0.22); c = C(o.get("c", "#5A4A3A"))
            x0 = hl * (0.3 + sn * 0.45)
            if o.get("flat"):
                poly(ctx, [(x0 - 0.06, -hh * 0.35), (x0 + 0.2 * L, -hh * 0.4 - L), (x0 + 0.08, -hh * 0.4)]); fill(ctx, c)
            else:
                ctx.move_to(x0 - 0.05, -hh * 0.38); ctx.curve_to(x0, -hh * 0.4 - L * 0.6, x0 + 0.02, -hh * 0.45 - L * 0.9, x0 - 0.04 + L * 0.15, -hh * 0.45 - L)
                ctx.curve_to(x0 + 0.05, -hh * 0.45 - L * 0.5, x0 + 0.08, -hh * 0.45, x0 + 0.08, -hh * 0.38); ctx.close_path(); fill(ctx, c)
            if o.get("second"):
                x1 = hl * 0.22
                poly(ctx, [(x1 - 0.04, -hh * 0.45), (x1, -hh * 0.5 - o["second"]), (x1 + 0.05, -hh * 0.45)]); fill(ctx, c)
        if "twin_horns" in ex:
            o = ex["twin_horns"]; L = o.get("len", 0.35); c = C(o.get("c", "#5E5045"))
            for k, cc in ((0.04, darker(c, 0.25)), (0.0, c)):
                x0 = hl * 0.25 + k
                pts = bezier_pts((x0, -hh * 0.4), (x0 + 0.02, -hh * 0.4 - L * 0.6), (x0 - 0.05, -hh * 0.4 - L), (x0 - 0.12, -hh * 0.45 - L * 0.95), 10)
                tube(ctx, pts, [0.1 * (1 - i / 11) + 0.02 for i in range(11)]); fill(ctx, cc)
        if "brow_horns" in ex:
            o = ex["brow_horns"]; L = o.get("len", 0.35)
            for k, cc in ((0.03, (0.8, 0.76, 0.66, 1)), (0.0, (0.95, 0.92, 0.82, 1))):
                x0 = hl * 0.15 + k
                pts = bezier_pts((x0, -hh * 0.45), (x0 + 0.05, -hh * 0.5 - L * 0.5), (x0 + 0.15, -hh * 0.5 - L * 0.9), (x0 + 0.28, -hh * 0.5 - L), 10)
                tube(ctx, pts, [0.07 * (1 - i / 11) + 0.008 for i in range(11)]); fill(ctx, cc)
        if "bull_horns" in ex:
            o = ex["bull_horns"]; L = o.get("len", 0.3)
            for k, cc in ((0.025, (0.75, 0.7, 0.6, 1)), (0.0, (0.93, 0.89, 0.78, 1))):
                pts = bezier_pts((k, -hh * 0.45), (-0.08, -hh * 0.5 - L * 0.5), (0.05 + k, -hh * 0.5 - L), (0.22 + k, -hh * 0.5 - L * 0.85), 10)
                tube(ctx, pts, [0.055 * (1 - i / 11) + 0.008 for i in range(11)]); fill(ctx, cc)
                ctx.move_to(*pts[-1]); ctx.line_to(pts[-2][0], pts[-2][1]); stroke(ctx, 0.016, (0.2, 0.18, 0.15, 1))
        if "tusks_up" in ex:
            o = ex["tusks_up"]; L = o.get("len", 0.5); cv = o.get("curve", 0.5)
            x0 = hl * (0.35 + sn * 0.4)
            pts = bezier_pts((x0, hh * 0.25), (x0 + L * 0.45, hh * 0.45), (x0 + L * 0.85, hh * 0.1), (x0 + L * (1 - cv * 0.35), -hh * 0.1 - L * cv * 0.7), 12)
            tube(ctx, pts, [0.06 * (1 - i / 13) + 0.012 for i in range(13)]); fill(ctx, (0.96, 0.93, 0.84, 1))
        if "trunk" in ex:
            o = ex["trunk"]; L = o.get("len", 0.55)
            x0 = hl * (0.35 + sn * 0.45)
            sway = 0.1 * math.sin(t * 1.7) + o.get("lift", 0.0)
            pts = bezier_pts((x0, -hh * 0.1), (x0 + 0.12, hh * 0.1 + L * 0.2), (x0 + 0.08 + sway, hh * 0.1 + L * 0.7),
                             (x0 + 0.12 + sway * 1.6 + o.get("curl", 0.04), hh * 0.1 + L), 14)
            tube(ctx, pts, [o.get("w", 0.11) * (1 - 0.55 * i / 15) for i in range(15)]); fill(ctx, self.col)
            for i in range(3, 13, 2):
                q = pts[i]
                ctx.move_to(q[0] - 0.035, q[1]); ctx.line_to(q[0] + 0.02, q[1] + 0.01); stroke(ctx, 0.008, darker(self.col, 0.3))
        if "incisors" in ex:
            ix = hl * (0.4 + sn * 0.5)
            ctx.rectangle(ix - 0.025, hh * 0.2, 0.035, 0.07 * ex["incisors"].get("k", 1)); fill(ctx, hexc("#E89A3A"))
        if "pale_muzzle" in ex:
            ellipse(ctx, hl * (0.42 + sn * 0.5), hh * 0.05, hh * 0.3, hh * 0.32); fill(ctx, hexc("#B9A58E"))
        if "beard" in ex:
            ellipse(ctx, hl * 0.2, hh * 0.45, hh * 0.25, hh * 0.3); fill(ctx, darker(self.col, 0.2))
        # ojo
        ex_ = hl * (0.12 + 0.12 * sn) if "eye_x" not in ex else ex["eye_x"]["v"]
        ey = -hh * (0.2 if "eye_y" not in ex else ex["eye_y"]["v"])
        if "eye_lid_armor" in ex:
            ellipse(ctx, ex_, ey - p["eye"] * 1.4, p["eye"] * 2, p["eye"] * 0.9); fill(ctx, darker(self.col, 0.3))
        eye(ctx, ex_ + look * 0.01, ey, p["eye"], blink, white=not ex.get("no_white"))
        if "nostril_top" in ex:
            ellipse(ctx, hl * 0.1, -hh * 0.62, 0.03, 0.02); fill(ctx, darker(self.col, 0.5))
        ctx.restore()

    def _antlers(self, ctx, o):
        sc = o.get("span", 1.0)
        c = C(o.get("c", "#D9C7A2"))
        for k, cc in ((0.06, darker(c, 0.2)), (0.0, c)):
            ctx.save(); ctx.translate(0.05 + k, -0.08); ctx.scale(sc, sc)
            pts = bezier_pts((0, 0), (-0.05, -0.12), (-0.15, -0.2), (-0.3, -0.22), 8)
            tube(ctx, pts, [0.05] * 9); fill(ctx, cc)
            # palma
            spline(ctx, [(-0.2, -0.2), (-0.55, -0.45), (-0.75, -0.3), (-0.55, -0.15), (-0.28, -0.12)]); fill(ctx, cc)
            for i in range(6):
                bx, by = -0.42 - i * 0.065, -0.38 + i * 0.02
                poly(ctx, [(bx - 0.03, by), (bx - 0.05 - 0.02 * i, by - 0.15), (bx + 0.03, by)]); fill(ctx, cc)
            spline(ctx, [(-0.1, -0.15), (0.05, -0.42), (0.25, -0.5), (0.2, -0.32), (0.0, -0.12)]); fill(ctx, cc)
            for i in range(4):
                bx, by = 0.06 + i * 0.05, -0.43 - i * 0.02
                poly(ctx, [(bx - 0.025, by), (bx + 0.01, by - 0.12), (bx + 0.03, by)]); fill(ctx, cc)
            ctx.restore()


# ============================================================ BÍPEDOS (dinosaurios y aves)
BDEF = dict(col="#6E8B4E", belly=None, pat=None, patc=None, body=(0.55, 0.3), body_ang=-8, hip_h=0.55, leg_w=0.12,
            neck=0.2, neck_ang=40, neck_w=0.12, head=(0.32, 0.2), snout=0.5, eye=0.022, arm=0.12, arm_w=0.035,
            tail=0.9, tail_w=0.18, tail_ang=8, tail_type="dino", feathers=False, wing=0.0, beak=None, extras=(), toes=3)


class Biped:
    def __init__(self, **kw):
        p = dict(BDEF); p.update(kw)
        self.p = p
        self.col = C(p["col"])
        self.bel = C(p["belly"]) if p["belly"] else lighter(self.col, 0.3)
        self.dark = darker(self.col, 0.25)
        self.patc = C(p["patc"]) if p["patc"] else darker(self.col, 0.4)
        self.ex = {e[0] if isinstance(e, tuple) else e: (e[1] if isinstance(e, tuple) and len(e) > 1 else {}) for e in p["extras"]}

    def geo(self, crouch=0.0):
        p = self.p
        bw, bh = p["body"]
        hip = (-bw * 0.15, -p["hip_h"] * (1 - 0.15 * crouch))
        return bw, bh, hip

    def head_anchor(self, pitch=0.0, crouch=0.0):
        p = self.p
        bw, bh, hip = self.geo(crouch)
        ba = math.radians(p["body_ang"])
        nb = rot((hip[0] + bw * 0.55, hip[1] - bh * 0.2), ba, hip)
        a = -math.radians(p["neck_ang"]) + pitch
        ne = (nb[0] + math.cos(a) * p["neck"], nb[1] + math.sin(a) * p["neck"])
        return nb, ne, a

    def mouth_pos(self, pitch=0.0):
        nb, ne, a = self.head_anchor(pitch)
        hl, hh = self.p["head"]
        return rot((ne[0] + hl * (0.5 + self.p["snout"] * 0.6), ne[1] + hh * 0.2), 0.35 * pitch, ne)

    def head_pos(self, pitch=0.0):
        nb, ne, a = self.head_anchor(pitch)
        return (ne[0] + self.p["head"][0] * 0.3, ne[1])

    def tail_pos(self):
        bw, bh, hip = self.geo()
        p = self.p
        a = math.radians(p["tail_ang"])
        return (hip[0] - bw * 0.3 - p["tail"] * math.cos(a), hip[1] - p["tail"] * math.sin(a))

    def leg(self, ctx, hip, swing, lift, col, crouch=0.0):
        p = self.p
        H = -hip[1]
        w = p["leg_w"]
        th = H * 0.42; sh = H * 0.42; mt = H * 0.2
        a1 = 0.35 + swing - 0.4 * crouch
        kx, ky = hip[0] + math.sin(a1) * th, hip[1] + math.cos(a1) * th
        a2 = a1 - 0.9 - 0.5 * max(0, lift) - 0.4 * crouch
        ax, ay = kx + math.sin(a2) * sh, ky + math.cos(a2) * sh
        fy = min(0.0, ay + mt) if lift <= 0 else ay + mt * (1 - 0.6 * lift)
        fx = ax + 0.03
        ellipse(ctx, hip[0] + math.sin(a1) * th * 0.45, hip[1] + math.cos(a1) * th * 0.45, w * 1.5, th * 0.62, -a1 * 0.9); fill(ctx, col)
        ctx.move_to(kx, ky); ctx.line_to(ax, ay); stroke(ctx, w * 0.85, col)
        ctx.move_to(ax, ay); ctx.line_to(fx, fy); stroke(ctx, w * 0.6, col)
        tc = darker(col, 0.35) if not self.p["feathers"] or "bird_feet" not in self.ex else C(self.ex["bird_feet"].get("c", "#C9A13B"))
        for j in range(p["toes"]):
            ta = -0.25 + j * 0.3
            ctx.move_to(fx, fy); ctx.line_to(fx + math.cos(ta) * w * 1.4, fy + math.sin(ta) * w * 0.5 + 0.005); stroke(ctx, w * 0.32, tc)
        if "sickle" in self.ex:
            ctx.move_to(fx + 0.01, fy - 0.01); ctx.curve_to(fx + 0.04, fy - 0.08, fx + 0.1, fy - 0.08, fx + 0.11, fy - 0.03)
            stroke(ctx, w * 0.35 * self.ex["sickle"].get("k", 1), (0.95, 0.92, 0.8, 1))
        if "dagger" in self.ex:
            ctx.move_to(fx + 0.02, fy); ctx.line_to(fx + 0.02 + w * 1.6 * self.ex["dagger"].get("k", 1), fy - 0.01); stroke(ctx, w * 0.35, (0.95, 0.92, 0.8, 1))

    def draw(self, ctx, t, walk=0.0, speed=1.6, mouth=0.0, pitch=0.0, blink=False, tail_sway=None, crouch=0.0,
             look=0.0, shake=0.0, flap=0.0, quad=0.0, roar=0.0):
        p = self.p
        bw, bh, hip = self.geo(crouch)
        ph = t * TAU * speed * 0.5
        sw = 0.45 * walk
        bob = -0.015 * walk * abs(math.sin(ph))
        ba = math.radians(p["body_ang"]) + quad * 0.35
        if tail_sway is None:
            tail_sway = 0.06 * math.sin(t * 2) + 0.05 * walk * math.sin(ph)
        ctx.save(); ctx.translate(0, bob)
        # pierna lejana
        self.leg(ctx, (hip[0] + 0.03, hip[1]), -sw * math.sin(ph), -math.sin(ph) * walk, self.dark, crouch)
        # brazo lejano
        self._arm(ctx, hip, bw, bh, ba, self.dark, t, quad, far=True)
        # cola
        a = math.radians(p["tail_ang"]) + tail_sway
        base = rot((hip[0] - bw * 0.25, hip[1] - bh * 0.15), ba, hip)
        L = p["tail"]
        if p["tail_type"] == "dino":
            end = (base[0] - L * math.cos(a), base[1] + 0.05 - L * math.sin(a) * 0.2 + 0.05 * math.sin(t * 2.2))
            pts = bezier_pts((base[0] + 0.1, base[1]), (base[0] - L * 0.3, base[1] - 0.04), (base[0] - L * 0.7, end[1] - 0.02), end, 16)
            ws = [p["tail_w"] * (1 - i / 17) ** 0.9 + 0.006 for i in range(17)]
            if "tail_fin" in self.ex:
                ws = [w + self.ex["tail_fin"].get("h", 0.12) * math.sin(math.pi * min(1, i / 16 * 1.2)) for i, w in enumerate(ws)]
            tube(ctx, pts, ws); fill(ctx, self.col)
            if p["feathers"]:
                for i in range(6):
                    q = pts[10 + i]
                    ellipse(ctx, q[0] - 0.03, q[1] + 0.02, 0.07, 0.02, 0.3); fill(ctx, self.patc)
        elif p["tail_type"] == "bird":
            for i in range(5):
                ang = math.pi + 0.5 - i * 0.18 + tail_sway
                ctx.move_to(base[0] + 0.05, base[1]); ctx.line_to(base[0] + math.cos(ang) * L, base[1] - math.sin(ang - math.pi) * L * 0.3 - 0.03 * i)
                stroke(ctx, 0.05, darker(self.col, 0.15 * (i % 2)))
        elif p["tail_type"] == "shaggy":
            for i in range(7):
                ang = math.pi + 0.9 - i * 0.12 + tail_sway
                ctx.move_to(base[0] + 0.05, base[1]); ctx.curve_to(base[0] - L * 0.3, base[1] - 0.03, base[0] + math.cos(ang) * L * 0.8, base[1] + math.sin(ang) * -L * 0.2 + 0.1,
                                                                    base[0] + math.cos(ang) * L, base[1] + 0.12 + i * 0.012)
                stroke(ctx, 0.03, darker(self.col, 0.1 * (i % 3)))
        # vela
        if "sail" in self.ex:
            o = self.ex["sail"]; hh = o.get("h", 0.45); c = C(o.get("c", "#B8553A"))
            pts = []
            for i in range(10):
                k = i / 9
                q = rot((hip[0] - bw * 0.3 + bw * 1.0 * k, hip[1] - bh * 0.45), ba, hip)
                pts.append((q[0], q[1] - hh * math.sin(math.pi * k) ** 0.7))
            pts2 = [rot((hip[0] - bw * 0.3 + bw * k, hip[1] - bh * 0.3), ba, hip) for k in (1.0, 0.0)]
            spline(ctx, pts + pts2, closed=True, tension=0.35); fill(ctx, c)
            for q in pts[1:-1]:
                ctx.move_to(q[0], q[1] + 0.01); ctx.line_to(q[0], q[1] + hh * 0.9); stroke(ctx, 0.012, darker(c, 0.3))
        # cuerpo
        ctx.save(); ctx.translate(*hip); ctx.rotate(ba)
        body = [(-bw * 0.55, -bh * 0.1), (-bw * 0.3, -bh * 0.55), (bw * 0.2, -bh * 0.55), (bw * 0.6, -bh * 0.3), (bw * 0.6, bh * 0.15),
                (bw * 0.2, bh * 0.5), (-bw * 0.3, bh * 0.4)]
        spline(ctx, body); fill(ctx, self.col)
        ctx.save(); spline(ctx, body); ctx.clip()
        ellipse(ctx, bw * 0.1, bh * 0.45, bw * 0.6, bh * 0.35); fill(ctx, self.bel)
        if p["pat"] == "stripes":
            for i in range(6):
                x = -bw * 0.4 + i * bw * 0.18
                ctx.move_to(x, -bh * 0.6); ctx.line_to(x + 0.04, bh * 0.1); stroke(ctx, 0.03, self.patc)
        if p["pat"] == "spots":
            for i in range(8):
                ellipse(ctx, -bw * 0.4 + ((i * 0.618) % 1) * bw, -bh * 0.4 + ((i * 0.38) % 1) * bh * 0.6, 0.03, 0.022); fill(ctx, self.patc)
        if p["feathers"]:
            for r in range(3):
                for i in range(7):
                    x = -bw * 0.45 + i * bw * 0.16 + r * 0.03
                    y = -bh * 0.45 + r * bh * 0.3
                    ctx.move_to(x, y); ctx.curve_to(x - 0.03, y + 0.04, x - 0.06, y + 0.05, x - 0.09, y + 0.05); stroke(ctx, 0.012, self.patc)
        ctx.restore()
        if p["wing"] > 0:
            wl = p["wing"]
            fa = -0.6 * flap * abs(math.sin(t * 14))
            ctx.save(); ctx.translate(bw * 0.15, -bh * 0.15); ctx.rotate(fa)
            spline(ctx, [(0.02, -0.03), (-wl * 0.6, -0.04), (-wl, 0.03), (-wl * 0.5, 0.08), (0.04, 0.05)]); fill(ctx, darker(self.col, 0.15))
            ctx.restore()
        ctx.restore()
        # pierna cercana
        self.leg(ctx, hip, sw * math.sin(ph), math.sin(ph) * walk, self.col, crouch)
        self._arm(ctx, hip, bw, bh, ba, self.col, t, quad)
        # cuello y cabeza
        self.draw_head(ctx, t, mouth, pitch + 0.04 * walk * math.sin(ph * 2) + quad * 0.3, blink, look, shake, crouch, roar)
        ctx.restore()

    def _arm(self, ctx, hip, bw, bh, ba, col, t, quad, far=False):
        p = self.p
        if p["arm"] <= 0:
            return
        sh = rot((hip[0] + bw * 0.45 + (0.02 if far else 0), hip[1] + bh * 0.05), ba, hip)
        L = p["arm"] * (1 + 2.5 * quad)
        a = 0.6 + 0.08 * math.sin(t * 2) - 0.6 * quad
        el = (sh[0] + math.sin(a) * L * 0.55, sh[1] + math.cos(a) * L * 0.55)
        hd = (el[0] + math.sin(a + 0.9 - 0.9 * quad) * L * 0.5, el[1] + math.cos(a + 0.9 - 0.9 * quad) * L * 0.5)
        if quad > 0.5:
            hd = (el[0] + 0.02, -0.005)
        ctx.move_to(*sh); ctx.line_to(*el); ctx.line_to(*hd); stroke(ctx, p["arm_w"], col)
        if not p["feathers"]:
            for j in range(2):
                ctx.move_to(*hd); ctx.line_to(hd[0] + 0.03, hd[1] + 0.01 + j * 0.02); stroke(ctx, p["arm_w"] * 0.35, (0.93, 0.9, 0.8, 1))
        else:
            ctx.move_to(*sh); ctx.line_to(hd[0] - 0.02, hd[1] + 0.04); stroke(ctx, p["arm_w"] * 1.8, darker(col, 0.15))

    def draw_head(self, ctx, t, mouth, pitch, blink, look, shake, crouch, roar):
        p = self.p
        nb, ne, a = self.head_anchor(pitch, crouch)
        ex = self.ex
        hl, hh = p["head"]
        nw = p["neck_w"]
        if p["neck"] > 0.01:
            pts = bezier_pts(nb, (nb[0] + (ne[0] - nb[0]) * 0.2, nb[1] + (ne[1] - nb[1]) * 0.6),
                             (nb[0] + (ne[0] - nb[0]) * 0.7, nb[1] + (ne[1] - nb[1]) * 0.95), ne, 10)
            tube(ctx, pts, [nw * 1.7 * (1 - i / 10) + nw * 0.85 * (i / 10) for i in range(11)])
            fill(ctx, C(ex["neck_col"]["c"]) if "neck_col" in ex else self.col)
            if "wattle" in ex:
                q = pts[8]
                ellipse(ctx, q[0] + 0.02, q[1] + nw * 0.8, 0.025, 0.07); fill(ctx, C(ex["wattle"].get("c", "#D33A2C")))
            if p["feathers"] and "neck_col" not in ex:
                for i in range(2, 10):
                    q = pts[i]
                    ctx.move_to(q[0], q[1] - nw * 0.3); ctx.line_to(q[0] - 0.04, q[1] - nw * 0.1); stroke(ctx, 0.012, self.patc)
        hp = 0.35 * pitch + shake * 0.15 * math.sin(t * 40) - roar * 0.25
        ctx.save(); ctx.translate(*ne); ctx.rotate(hp)
        sn = p["snout"]
        if "crest_tube" in ex:
            c = C(ex["crest_tube"].get("c", "#C0573A"))
            pts = bezier_pts((hl * 0.25, -hh * 0.3), (0.0, -0.22), (-0.25, -0.3), (-0.5, -0.24), 12)
            tube(ctx, pts, [0.075 - 0.025 * i / 12 for i in range(13)]); fill(ctx, c)
        if "casque" in ex:
            c = C(ex["casque"].get("c", "#7A5A30"))
            spline(ctx, [(hl * 0.0, -hh * 0.3), (hl * 0.1, -hh * 1.5), (hl * 0.45, -hh * 1.25), (hl * 0.55, -hh * 0.35)]); fill(ctx, c)
        jaw_a = mouth * 0.55
        if p["beak"]:
            bc = C(ex.get("beak_c", {}).get("c", "#E0B43A")) if "beak_c" in ex else hexc("#D9A63A")
            bk = p["beak"]
            ellipse(ctx, 0.0, 0.0, hl * 0.42, hh * 0.55); fill(ctx, self.col)
            if bk == "hook":
                ctx.save(); ctx.rotate(jaw_a * 0.6)
                poly(ctx, [(hl * 0.2, hh * 0.05), (hl * 1.05, hh * 0.12), (hl * 0.25, hh * 0.35)]); fill(ctx, darker(bc, 0.1))
                ctx.restore()
                spline(ctx, [(hl * 0.1, -hh * 0.45), (hl * 0.75, -hh * 0.45), (hl * 1.15, -hh * 0.05), (hl * 1.1, hh * 0.35), (hl * 0.95, hh * 0.1), (hl * 0.2, hh * 0.15)])
                fill(ctx, bc)
            elif bk == "long":
                ctx.move_to(hl * 0.2, -hh * 0.1); ctx.curve_to(hl * 0.8, -hh * 0.05, hl * 1.5, hh * 0.15, hl * 2.0, hh * 0.45)
                stroke(ctx, hh * 0.22, bc)
            elif bk == "dodo":
                spline(ctx, [(hl * 0.15, -hh * 0.35), (hl * 0.8, -hh * 0.3), (hl * 1.15, hh * 0.0), (hl * 1.05, hh * 0.4), (hl * 0.85, hh * 0.15), (hl * 0.2, hh * 0.3)])
                fill(ctx, bc)
                ellipse(ctx, hl * 0.95, hh * 0.05, hh * 0.18, hh * 0.22); fill(ctx, darker(bc, 0.15))
            elif bk == "auk":
                spline(ctx, [(hl * 0.15, -hh * 0.35), (hl * 0.6, -hh * 0.55), (hl * 0.95, -hh * 0.1), (hl * 0.9, hh * 0.25), (hl * 0.2, hh * 0.3)]); fill(ctx, bc)
                for i in range(3):
                    ctx.move_to(hl * (0.45 + i * 0.12), -hh * 0.45); ctx.line_to(hl * (0.42 + i * 0.12), hh * 0.2); stroke(ctx, 0.008, (1, 1, 1, 0.8))
                ellipse(ctx, hl * 0.05, -hh * 0.1, hh * 0.28, hh * 0.18); fill(ctx, (1, 1, 1, 1))
            else:
                poly(ctx, [(hl * 0.2, -hh * 0.25), (hl * 0.95, hh * 0.05), (hl * 0.2, hh * 0.25)]); fill(ctx, bc)
            eye(ctx, hl * 0.05 + look * 0.01, -hh * 0.12, p["eye"], blink)
            if "nostril_tip" in ex:
                ellipse(ctx, hl * 1.95, hh * 0.42, 0.012, 0.008); fill(ctx, BLACK)
            ctx.restore(); return
        # mandíbula inferior
        jw = hl * (0.55 + sn * 0.5)
        ctx.save(); ctx.translate(-hl * 0.05, hh * 0.12); ctx.rotate(jaw_a)
        if mouth > 0.02:
            ellipse(ctx, jw * 0.5, -0.005, jw * 0.52, hh * 0.3); fill(ctx, (0.45, 0.12, 0.16, 1))
        poly(ctx, [(0, -hh * 0.05), (jw, -hh * 0.02), (jw * 0.95, hh * 0.16), (jw * 0.2, hh * 0.3), (-hl * 0.05, hh * 0.15)]); fill(ctx, darker(self.col, 0.06))
        if "teeth" in ex and mouth > 0.05:
            for i in range(int(ex["teeth"].get("n", 7))):
                x = jw * (0.2 + 0.72 * i / max(1, ex["teeth"].get("n", 7) - 1))
                poly(ctx, [(x - 0.012, -hh * 0.02), (x, -hh * 0.16 * ex["teeth"].get("k", 1)), (x + 0.012, -hh * 0.02)]); fill(ctx, (1, 1, 0.95, 1))
        ctx.restore()
        skull = [(-hl * 0.15, -hh * 0.05), (hl * 0.0, -hh * 0.55), (hl * 0.35, -hh * 0.55), (hl * (0.55 + sn * 0.45), -hh * 0.3),
                 (hl * (0.6 + sn * 0.5), hh * 0.05), (hl * 0.3, hh * 0.2), (-hl * 0.05, hh * 0.25)]
        spline(ctx, skull); fill(ctx, self.col)
        if "teeth" in ex and mouth > 0.05:
            for i in range(int(ex["teeth"].get("n", 7))):
                x = hl * (0.15 + (0.45 + sn * 0.4) * i / max(1, ex["teeth"].get("n", 7) - 1))
                poly(ctx, [(x - 0.013, hh * 0.12), (x, hh * 0.12 + hh * 0.22 * ex["teeth"].get("k", 1)), (x + 0.013, hh * 0.12)]); fill(ctx, (1, 1, 0.95, 1))
        if "duckbill" in ex:
            spline(ctx, [(hl * 0.55, -hh * 0.25), (hl * 1.05, -hh * 0.2), (hl * 1.12, hh * 0.08), (hl * 0.55, hh * 0.15)]); fill(ctx, darker(self.col, 0.1))
        ctx.move_to(hl * (0.6 + sn * 0.45), hh * 0.1); ctx.line_to(hl * 0.15, hh * 0.16); stroke(ctx, 0.01, darker(self.col, 0.45))
        ellipse(ctx, hl * (0.52 + sn * 0.45), -hh * 0.2, 0.011, 0.008); fill(ctx, darker(self.col, 0.6))
        if "brow" in ex:
            ellipse(ctx, hl * 0.15, -hh * 0.5, hh * 0.25, hh * 0.1); fill(ctx, darker(self.col, 0.2))
        eye(ctx, hl * 0.15 + look * 0.01, -hh * 0.28, p["eye"], blink, angry="angry" in ex)
        ctx.restore()


# ============================================================ NADADORES
SDEF = dict(col="#4A6E8A", belly=None, pat=None, patc=None, length=1.0, height=0.26, profile=None, tail="shark", dorsal=0.12,
            dorsal_x=0.05, pect=0.14, eye=0.018, eye_x=0.36, mouth_x=0.42, mouth="shark", extras=())


class Swimmer:
    def __init__(self, **kw):
        p = dict(SDEF); p.update(kw)
        self.p = p
        self.col = C(p["col"])
        self.bel = C(p["belly"]) if p["belly"] else lighter(self.col, 0.45)
        self.patc = C(p["patc"]) if p["patc"] else lighter(self.col, 0.6)
        self.ex = {e[0] if isinstance(e, tuple) else e: (e[1] if isinstance(e, tuple) and len(e) > 1 else {}) for e in p["extras"]}

    def outline(self, t, swim, bend=0.0):
        p = self.p
        L, Hh = p["length"], p["height"]
        prof = p["profile"] or [(0.0, 0.15, 0.3), (0.1, 0.65, 0.75), (0.3, 1.0, 1.0), (0.55, 0.85, 0.85), (0.8, 0.45, 0.4), (1.0, 0.12, 0.1)]
        # x desde la nariz (0) a la cola (1); devuelve arriba/abajo
        def at(k):
            for i in range(len(prof) - 1):
                a, b = prof[i], prof[i + 1]
                if a[0] <= k <= b[0]:
                    f = (k - a[0]) / (b[0] - a[0] + 1e-9); f = 0.5 - 0.5 * math.cos(math.pi * f)
                    return a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f
            return prof[-1][1], prof[-1][2]
        top, bot, mid = [], [], []
        N = 30
        for i in range(N + 1):
            k = i / N
            x = L / 2 - k * L
            yc = (0.05 * swim * k ** 2) * math.sin(t * 5 - k * 4) + bend * k * k * 0.3
            u, d = at(k)
            top.append((x, yc - u * Hh)); bot.append((x, yc + d * Hh)); mid.append((x, yc))
        return top, bot, mid

    def draw(self, ctx, t, swim=1.0, mouth=0.0, blink=False, bend=0.0, look=0.0, roll=0.0, glow=None):
        p = self.p
        top, bot, mid = self.outline(t, swim, bend)
        L, Hh = p["length"], p["height"]
        tailx, taily = mid[-1]
        ex = self.ex
        ph = t * 5
        # aletas traseras
        tt = p["tail"]
        tw = 0.18 * math.sin(ph - 4) * swim
        if tt == "shark":
            poly(ctx, [(tailx + 0.03, taily - 0.02), (tailx - 0.1, taily - Hh * 1.3 + tw * 0.3), (tailx - 0.05, taily), (tailx - 0.08, taily + Hh * 0.8 + tw * 0.3)])
            fill(ctx, self.col)
        elif tt == "whale":
            ctx.save(); ctx.translate(tailx + 0.02, taily); ctx.rotate(tw * 1.5)
            spline(ctx, [(0.02, 0), (-0.06, -0.06), (-0.2, -0.05), (-0.12, 0.0), (-0.2, 0.05), (-0.06, 0.06)]); fill(ctx, darker(self.col, 0.1))
            ctx.restore()
        elif tt == "fish":
            poly(ctx, [(tailx + 0.03, taily), (tailx - 0.12, taily - Hh * 0.8 + tw * 0.4), (tailx - 0.08, taily), (tailx - 0.12, taily + Hh * 0.8 + tw * 0.4)]); fill(ctx, darker(self.col, 0.1))
        elif tt == "paddle":
            ctx.save(); ctx.translate(tailx + 0.02, taily); ctx.rotate(tw)
            ellipse(ctx, -0.1, 0, 0.13, 0.05); fill(ctx, darker(self.col, 0.12)); ctx.restore()
        elif tt == "clavus":
            ellipse(ctx, tailx + 0.02, taily, 0.05, Hh * 0.9); fill(ctx, darker(self.col, 0.1))
        elif tt == "ichthy":
            poly(ctx, [(tailx + 0.03, taily), (tailx - 0.08, taily - Hh * 1.1 + tw * 0.3), (tailx - 0.04, taily), (tailx - 0.08, taily + Hh * 1.0 + tw * 0.3)]); fill(ctx, self.col)
        # aletas dorsal/anal grandes (pez luna)
        if "mola_fins" in ex:
            sw = 0.15 * math.sin(t * 3)
            ctx.save(); ctx.translate(-L * 0.25, -Hh * 0.85); ctx.rotate(-0.3 + sw)
            poly(ctx, [(-0.07, 0.05), (0.0, -0.45), (0.1, 0.05)]); fill(ctx, darker(self.col, 0.08)); ctx.restore()
            ctx.save(); ctx.translate(-L * 0.25, Hh * 0.85); ctx.rotate(0.3 - sw)
            poly(ctx, [(-0.07, -0.05), (0.0, 0.45), (0.1, -0.05)]); fill(ctx, darker(self.col, 0.08)); ctx.restore()
        if p["dorsal"] > 0 and "mola_fins" not in ex:
            i = int((0.5 - p["dorsal_x"] / L) * 30)
            i = max(2, min(27, i))
            x, y = top[i]
            dh = p["dorsal"]
            poly(ctx, [(x + 0.08, y + 0.02), (x - 0.02, y - dh), (x - 0.1, y + 0.02)]) if "rounded_dorsal" not in ex else ellipse(ctx, x, y, 0.06, dh * 0.6)
            fill(ctx, self.col)
        # cuerpo
        ctx.move_to(*top[0])
        for q in top[1:]: ctx.line_to(*q)
        for q in reversed(bot): ctx.line_to(*q)
        ctx.close_path()
        body_path = ctx.copy_path()
        fill(ctx, self.col)
        ctx.save(); ctx.append_path(body_path); ctx.clip()
        # vientre
        ctx.move_to(*mid[0])
        for q in mid[1:]: ctx.line_to(q[0], q[1] + Hh * 0.15)
        for q in reversed(bot): ctx.line_to(q[0], q[1] + 0.01)
        ctx.close_path(); fill(ctx, self.bel)
        if p["pat"] == "spots":
            for i in range(60):
                k = (i * 0.618) % 1
                j = int(k * 30)
                x, y = top[j]
                yy = y + (bot[j][1] - y) * ((i * 0.37) % 0.75)
                ellipse(ctx, x, yy, 0.012, 0.012); fill(ctx, self.patc)
            for i in range(10):
                j = 4 + i * 2
                x = top[j][0]
                ctx.move_to(x, top[j][1]); ctx.line_to(x, mid[j][1]); stroke(ctx, 0.006, mix(self.patc, self.col, 0.4))
        if p["pat"] == "mottled":
            for i in range(40):
                k = (i * 0.618) % 1; j = int(k * 30)
                x, y = top[j]
                ellipse(ctx, x, y + (bot[j][1] - y) * ((i * 0.41) % 0.6), 0.02, 0.012); fill(ctx, self.patc)
        if p["pat"] == "rough":
            for i in range(30):
                k = (i * 0.618) % 1; j = int(k * 30)
                x, y = top[j]
                yy = y + (bot[j][1] - y) * ((i * 0.31) % 0.8)
                ctx.move_to(x, yy); ctx.line_to(x + 0.03, yy + 0.01); stroke(ctx, 0.008, darker(self.col, 0.3))
        if "armor_head" in ex:
            c = C(ex["armor_head"].get("c", "#7A8288"))
            ctx.move_to(top[0][0] + 0.02, top[0][1])
            for q in top[1:12]: ctx.line_to(*q)
            ctx.line_to(bot[11][0], bot[11][1]); ctx.line_to(bot[0][0], bot[0][1]); ctx.close_path(); fill(ctx, c)
            for i in range(3):
                x = top[3 + i * 3][0]
                ctx.move_to(x, top[3 + i * 3][1]); ctx.line_to(x - 0.02, bot[3 + i * 3][1]); stroke(ctx, 0.008, darker(c, 0.3))
        if glow:
            g = cairo.RadialGradient(glow[0], glow[1], 0.01, glow[0], glow[1], 0.35)
            g.add_color_stop_rgba(0, *glow[2][:3], 0.85); g.add_color_stop_rgba(1, *glow[2][:3], 0)
            ctx.rectangle(-3, -3, 6, 6); ctx.set_source(g); ctx.fill()
        if "pleats" in ex:
            for i in range(5):
                ctx.move_to(bot[2][0], bot[2][1] - 0.01 - i * 0.012); ctx.line_to(bot[12][0], bot[12][1] - 0.01 - i * 0.01); stroke(ctx, 0.005, darker(self.bel, 0.2))
        ctx.restore()
        # aleta pectoral
        if p["pect"] > 0:
            j = 9
            x, y = mid[j]
            ctx.save(); ctx.translate(x, y + Hh * 0.3); ctx.rotate(0.6 + 0.15 * math.sin(t * 3))
            ellipse(ctx, -p["pect"] * 0.45, 0.0, p["pect"] * 0.55, p["pect"] * 0.18); fill(ctx, darker(self.col, 0.12))
            ctx.restore()
        # boca
        nx, ny = top[0][0], mid[0][1]
        mx = L / 2 - p["mouth_x"] * L * 0.5
        mt = p["mouth"]
        if mt == "shark":
            if mouth > 0.03:
                poly(ctx, [(nx - 0.02, ny + Hh * 0.2), (mx, ny + Hh * 0.35), (nx - 0.04, ny + Hh * 0.3 + mouth * Hh * 0.8)]); fill(ctx, (0.35, 0.08, 0.1, 1))
                for i in range(6):
                    x = nx - 0.04 - i * (nx - mx) / 7
                    poly(ctx, [(x - 0.008, ny + Hh * 0.23), (x, ny + Hh * 0.33), (x + 0.008, ny + Hh * 0.23)]); fill(ctx, (1, 1, 1, 1))
            else:
                ctx.move_to(nx - 0.03, ny + Hh * 0.3); ctx.curve_to(mx + 0.05, ny + Hh * 0.42, mx, ny + Hh * 0.38, mx - 0.02, ny + Hh * 0.3); stroke(ctx, 0.008, darker(self.col, 0.5))
            if "gills" in ex or True:
                for i in range(4):
                    x = mx - 0.06 - i * 0.025
                    ctx.move_to(x, ny - Hh * 0.2); ctx.curve_to(x - 0.01, ny, x - 0.01, ny + Hh * 0.1, x, ny + Hh * 0.25); stroke(ctx, 0.006, darker(self.col, 0.3))
        elif mt == "wide":
            ctx.move_to(nx, ny + Hh * 0.05); ctx.line_to(mx, ny + Hh * 0.15); stroke(ctx, 0.012, darker(self.col, 0.5))
            if mouth > 0.03:
                poly(ctx, [(nx + 0.005, ny - Hh * 0.05), (mx + 0.02, ny + Hh * 0.1), (nx, ny + Hh * 0.1 + mouth * Hh * 0.9)]); fill(ctx, (0.3, 0.08, 0.1, 1))
        elif mt == "small":
            ellipse(ctx, nx - 0.005, ny, 0.012, 0.012 + 0.02 * mouth); fill(ctx, darker(self.col, 0.5))
        elif mt == "beak":
            ctx.move_to(nx - 0.02, ny + 0.005); ctx.line_to(nx + 0.12, ny + 0.01); stroke(ctx, Hh * 0.25, self.col)
            ctx.move_to(nx + 0.12, ny + 0.012); ctx.line_to(nx - 0.04, ny + 0.015); stroke(ctx, 0.006, darker(self.col, 0.5))
            if "teeth" in ex and mouth > 0.03:
                for i in range(8):
                    x = nx + 0.1 - i * 0.017
                    ctx.move_to(x, ny + 0.01); ctx.line_to(x, ny + 0.025); stroke(ctx, 0.004, (1, 1, 1, 1))
        elif mt == "blades":
            ang = mouth * 0.5
            ctx.save(); ctx.translate(nx - 0.12, ny + Hh * 0.15); ctx.rotate(ang)
            poly(ctx, [(0, -0.02), (0.14, -0.03), (0.13, 0.04), (0.0, 0.05)]); fill(ctx, darker(C(ex.get("armor_head", {}).get("c", "#7A8288")), 0.2))
            poly(ctx, [(0.08, -0.03), (0.12, -0.08), (0.14, -0.03)]); fill(ctx, (0.95, 0.95, 0.9, 1))
            ctx.restore()
            poly(ctx, [(nx - 0.02, ny + Hh * 0.08), (nx + 0.02, ny + Hh * 0.25), (nx - 0.04, ny + Hh * 0.15)]); fill(ctx, (0.95, 0.95, 0.9, 1))
        elif mt == "manatee":
            ellipse(ctx, nx - 0.01, ny + Hh * 0.2, 0.05, 0.04 + 0.02 * mouth); fill(ctx, darker(self.col, 0.12))
            for i in range(4):
                ellipse(ctx, nx - 0.01 + (i % 2) * 0.02, ny + Hh * 0.15 + (i // 2) * 0.02, 0.003, 0.003); fill(ctx, BLACK)
        if "tusk" in ex:
            o = ex["tusk"]; Lt = o.get("len", 0.7)
            x0, y0 = nx - 0.01, ny - 0.0
            ctx.move_to(x0, y0); ctx.line_to(x0 + Lt, y0 - Lt * 0.06); stroke(ctx, 0.032, (0.94, 0.9, 0.8, 1), cap=cairo.LINE_CAP_BUTT)
            for i in range(int(Lt / 0.035)):
                x = x0 + i * 0.035
                ctx.move_to(x, y0 - 0.016 - i * 0.035 * 0.06); ctx.line_to(x + 0.02, y0 + 0.016 - (i * 0.035 + 0.02) * 0.06); stroke(ctx, 0.006, (0.7, 0.65, 0.55, 1))
        if "blowhole" in ex:
            ellipse(ctx, top[6][0], top[6][1] + 0.005, 0.015, 0.006); fill(ctx, darker(self.col, 0.4))
        # ojo
        ex_ = L / 2 - p["eye_x"] * L * 0.5
        ey = ny - Hh * (0.1 if "eye_y" not in ex else ex["eye_y"]["v"])
        eye(ctx, ex_ + look * 0.01, ey, p["eye"], blink, white=not ex.get("no_white"))
        if "eye_ring" in ex:
            ellipse(ctx, ex_, ey, p["eye"] * 1.9, p["eye"] * 1.9); stroke(ctx, 0.008, darker(self.col, 0.35))

    def mouth_pos(self):
        p = self.p
        return (p["length"] / 2 - 0.02, 0.02)

    def head_pos(self):
        p = self.p
        return (p["length"] / 2 - p["eye_x"] * p["length"] * 0.5, 0.0)


# ============================================================ AVE ERGUIDA (alca gigante)
class Auk:
    def __init__(self, col="#1C1C24", belly="#F4F4F2", beak="#151515"):
        self.col = C(col); self.bel = C(belly); self.beak = C(beak)
        self.ex = {}

    def mouth_pos(self, pitch=0.0):
        return (0.3, -0.83)

    def head_pos(self, pitch=0.0):
        return (0.12, -0.85)

    def draw(self, ctx, t, walk=0.0, speed=1.6, mouth=0.0, pitch=0.0, blink=False, flap=0.0, swim=0.0, **kw):
        ph = t * TAU * speed * 0.5
        wob = 0.06 * walk * math.sin(ph)
        ctx.save(); ctx.rotate(wob + swim * 1.35)
        # patas
        for s_, c in ((-1, darker(self.col, 0.2)), (1, self.col)):
            lift = max(0, math.sin(ph + (0 if s_ > 0 else math.pi))) * walk * 0.04
            fx = 0.03 * s_
            ellipse(ctx, fx + 0.05, -0.01 - lift, 0.08, 0.025); fill(ctx, BLACK)
        # cuerpo
        body = [(0.0, -0.02), (-0.18, -0.12), (-0.2, -0.45), (-0.1, -0.72), (0.05, -0.8), (0.17, -0.65), (0.2, -0.35), (0.15, -0.08)]
        spline(ctx, body); fill(ctx, self.col)
        ctx.save(); spline(ctx, body); ctx.clip()
        spline(ctx, [(0.02, -0.02), (0.0, -0.3), (0.05, -0.6), (0.2, -0.62), (0.25, -0.3), (0.2, -0.02)]); fill(ctx, self.bel)
        ctx.restore()
        # ala
        fa = -0.4 * flap * abs(math.sin(t * 9)) - swim * 0.5 * math.sin(t * 6)
        ctx.save(); ctx.translate(-0.02, -0.6); ctx.rotate(0.25 + fa)
        spline(ctx, [(0.0, 0.0), (-0.07, 0.15), (-0.05, 0.33), (0.03, 0.2), (0.04, 0.03)]); fill(ctx, darker(self.col, 0.1))
        ctx.restore()
        # cabeza
        ctx.save(); ctx.translate(0.06, -0.84); ctx.rotate(pitch * 0.4)
        ellipse(ctx, 0.0, 0.0, 0.13, 0.11); fill(ctx, self.col)
        ellipse(ctx, 0.02, -0.01, 0.045, 0.03); fill(ctx, self.bel)
        ctx.save(); ctx.translate(0.1, 0.0); ctx.rotate(mouth * 0.3)
        poly(ctx, [(0.0, 0.0), (0.12, 0.02), (0.0, 0.05)]); fill(ctx, self.beak); ctx.restore()
        spline(ctx, [(0.08, -0.05), (0.15, -0.07), (0.24, -0.01), (0.2, 0.01), (0.09, 0.0)]); fill(ctx, self.beak)
        for i in range(3):
            ctx.move_to(0.13 + i * 0.03, -0.055); ctx.line_to(0.13 + i * 0.03, 0.0); stroke(ctx, 0.006, (1, 1, 1, 0.85))
        eye(ctx, 0.05, -0.035, 0.014, blink, white=False)
        ctx.restore()
        ctx.restore()
