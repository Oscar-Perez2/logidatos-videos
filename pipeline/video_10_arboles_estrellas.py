#!/usr/bin/env python3
"""LogiDatos Short #10 – Hay más árboles en la Tierra que estrellas en la Vía Láctea (Yale 2015, 420 por persona, Rusia, 15 mil millones al año, -46 %). Motion graphics drawn in code (cairo).
python3 video_10_arboles_estrellas.py [preview t1 t2 ...]
Render -> build/silent.mp4; luego: musica.py mix build/silent.mp4 dl/voz.mp3 build/musica.wav <FINAL> --total TOTAL"""
import json, math, os, random, subprocess, sys
import cairo

W, H, FPS = 1080, 1920, 30
BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "build"); os.makedirs(OUT, exist_ok=True)
WORDS = [w for w in json.load(open(os.path.join(BASE, "dl/words.json")))["words"] if w.get("type", "word") == "word"]
TOTAL = 61.0

def hexc(h, a=1.0):
    h = h.lstrip("#"); return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)
ACCENT = hexc("FFD23F"); NAVY = hexc("0B1020"); WHITE = hexc("F5F3EA")
ORANGE = hexc("FF6A13"); ORANGE_L = hexc("FF9A4D"); ORANGE_D = hexc("B8420A")
BLUE = hexc("3DA9FC"); RED = hexc("E0393E"); GREEN = hexc("37E08F"); GREY = hexc("8A93A6"); SEA = hexc("0B4F7A")
FONT = "Montserrat"

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def back(x):
    x = clamp(x); c = 1.70158; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def lerp(a, b, u): return a + (b - a) * u
def mixc(c1, c2, u): return tuple(lerp(c1[i], c2[i], u) for i in range(4))

# ---------------- primitives ----------------
def rgba(ctx, c, a=None): ctx.set_source_rgba(c[0], c[1], c[2], c[3] if a is None else a)

def text(ctx, s, x, y, size, color=WHITE, stroke=0, align="center", bold=True, alpha=1.0):
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(size)
    w = ctx.text_extents(s).x_advance
    x0 = x - w / 2 if align == "center" else (x - w if align == "right" else x)
    y0 = y + size * 0.36
    ctx.new_path(); ctx.move_to(x0, y0); ctx.text_path(s)
    if stroke:
        ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_width(stroke)
        ctx.set_source_rgba(0, 0, 0, alpha); ctx.stroke_preserve()
    rgba(ctx, color, color[3] * alpha); ctx.fill()
    return w

def text_w(ctx, s, size):
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(size)
    return ctx.text_extents(s).x_advance

def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path(); ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); ctx.close_path()

def glow(ctx, x, y, r, color, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, color[0], color[1], color[2], a); g.add_color_stop_rgba(1, color[0], color[1], color[2], 0)
    ctx.set_source(g); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()

def logo_mark(ctx, x, y, s, alpha=1.0):
    rrect(ctx, x, y, s, s, s * 0.21); rgba(ctx, ACCENT, alpha); ctx.fill()
    k = s / 200 * 0.70; ox = x + s * 0.15 - 5 * k; oy = y + s * 0.15 + 3 * k
    rgba(ctx, NAVY, alpha)
    for (a, b, c, d) in [(38, 28, 34, 144), (38, 138, 134, 34), (88, 98, 34, 56), (138, 66, 34, 88)]:
        rrect(ctx, ox + a * k, oy + b * k, c * k, d * k, 8 * k); ctx.fill()
    ctx.arc(ox + 155 * k, oy + 38 * k, 15 * k, 0, 2 * math.pi); ctx.fill()

def label(ctx, s, x, y, size=44, color=WHITE, alpha=1.0, bg=True):
    if alpha <= 0: return
    w = text_w(ctx, s, size)
    if bg:
        rrect(ctx, x - w / 2 - 26, y - size * 0.75, w + 52, size * 1.5, size * 0.5); ctx.set_source_rgba(0.03, 0.03, 0.09, 0.78 * alpha); ctx.fill()
    text(ctx, s, x, y, size, color, alpha=alpha)

def header(ctx, s1, s2, t, t0, y=300, size=66, alpha=1.0, c2=ACCENT):
    a = (ease((t - t0) / 0.35) if t0 is not None else 1.0) * alpha
    if a <= 0: return
    dy = (1 - ease((t - t0) / 0.35)) * 30 if t0 is not None else 0
    ctx.save(); ctx.translate(0, dy)
    w1 = text_w(ctx, s1 + " ", size) if s1 else 0; w2 = text_w(ctx, s2, size)
    if w1 + w2 > 960:
        size *= 960 / (w1 + w2); w1 = text_w(ctx, s1 + " ", size) if s1 else 0; w2 = text_w(ctx, s2, size)
    x0 = (W - w1 - w2) / 2
    if s1: text(ctx, s1, x0, y, size, WHITE, stroke=10, align="left", alpha=a)
    text(ctx, s2, x0 + w1, y, size, c2, stroke=10, align="left", alpha=a)
    ctx.restore()

def pop_text(ctx, s, x, y, size, color, t, t0, stroke=14):
    k = back((t - t0) / 0.35)
    if k <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(k, k); text(ctx, s, 0, 0, size, color, stroke=stroke); ctx.restore()

def check(ctx, x, y, s, alpha=1.0, color=GREEN):
    if alpha <= 0 or s <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.arc(0, 0, 1, 0, 2 * math.pi); rgba(ctx, color, alpha); ctx.fill()
    ctx.set_line_width(0.22); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.move_to(-0.45, 0.02); ctx.line_to(-0.12, 0.36); ctx.line_to(0.5, -0.32); ctx.set_source_rgba(1, 1, 1, alpha); ctx.stroke()
    ctx.restore()

def cross(ctx, x, y, s, alpha=1.0, color=RED):
    if alpha <= 0 or s <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.arc(0, 0, 1, 0, 2 * math.pi); rgba(ctx, color, alpha); ctx.fill()
    ctx.set_line_width(0.24); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(-0.42, -0.42); ctx.line_to(0.42, 0.42); ctx.move_to(0.42, -0.42); ctx.line_to(-0.42, 0.42)
    ctx.set_source_rgba(1, 1, 1, alpha); ctx.stroke(); ctx.restore()

def counter_box(ctx, x, y, n, unit, alpha=1.0, color=ACCENT, size=140, sub=46):
    if alpha <= 0: return
    s = str(n); wn = text_w(ctx, s, size); wu = text_w(ctx, " " + unit, sub) if unit else 0; tot = wn + wu
    rrect(ctx, x - tot / 2 - 40, y - size * 0.62, tot + 80, size * 1.24, 36); ctx.set_source_rgba(0.03, 0.03, 0.09, 0.8 * alpha); ctx.fill()
    text(ctx, s, x - tot / 2, y, size, color, align="left", alpha=alpha)
    if unit: text(ctx, " " + unit, x - tot / 2 + wn, y + size * 0.18, sub, WHITE, align="left", alpha=alpha)

def stamp(ctx, s, x, y, size, color, t, t0, rot=-0.18):
    if t < t0: return
    u = clamp((t - t0) / 0.22); k = lerp(2.2, 1.0, ease(u)); a = ease(u)
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(k, k)
    w = text_w(ctx, s, size)
    rrect(ctx, -w / 2 - 34, -size * 0.85, w + 68, size * 1.7, 18); ctx.set_source_rgba(0.03, 0.03, 0.09, 0.75 * a); ctx.fill_preserve()
    ctx.set_line_width(10); rgba(ctx, color, a); ctx.stroke()
    text(ctx, s, 0, 0, size, color, alpha=a); ctx.restore()


def burst(ctx, x, y, r, n, color, alpha, rot=0.0):
    ctx.new_path()
    for i in range(2 * n):
        a = rot + i * math.pi / n; rr = r if i % 2 == 0 else r * 0.55
        (ctx.move_to if i == 0 else ctx.line_to)(x + rr * math.cos(a), y + rr * math.sin(a))
    ctx.close_path(); rgba(ctx, color, alpha); ctx.fill()

def flame(ctx, x, y, s, t, ph, alpha=1.0):
    if s <= 0: return
    f = 1 + 0.18 * math.sin(t * 13 + ph * 7) + 0.1 * math.sin(t * 7.3 + ph * 3)
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s * f)
    sway = 0.15 * math.sin(t * 5 + ph * 4)
    ctx.new_path(); ctx.move_to(0, 0); ctx.curve_to(-0.55, -0.1, -0.45, -0.75, sway, -1.35); ctx.curve_to(0.45, -0.75, 0.55, -0.1, 0, 0); ctx.close_path()
    g = cairo.LinearGradient(0, 0, 0, -1.35)
    g.add_color_stop_rgba(0, 1, 0.95, 0.55, alpha); g.add_color_stop_rgba(0.45, 1, 0.55, 0.05, 0.95 * alpha); g.add_color_stop_rgba(1, 0.85, 0.1, 0.05, 0.0)
    ctx.set_source(g); ctx.fill(); ctx.restore()

def clock(ctx, x, y, r, t, alpha=1.0):
    ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source_rgba(0.03, 0.05, 0.1, 0.9 * alpha); ctx.fill_preserve()
    ctx.set_line_width(8); rgba(ctx, WHITE, alpha); ctx.stroke()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(9)
    a = t * 6 - math.pi / 2; ctx.move_to(x, y); ctx.line_to(x + r * 0.7 * math.cos(a), y + r * 0.7 * math.sin(a)); rgba(ctx, ACCENT, alpha); ctx.stroke()
    a2 = t * 0.5 - math.pi / 2; ctx.move_to(x, y); ctx.line_to(x + r * 0.45 * math.cos(a2), y + r * 0.45 * math.sin(a2)); rgba(ctx, WHITE, alpha); ctx.stroke()

def arrow(ctx, x1, y1, x2, y2, color, alpha=1.0, w=10, head=30):
    a = math.atan2(y2 - y1, x2 - x1)
    ctx.set_line_width(w); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, color, alpha)
    ctx.move_to(x1, y1); ctx.line_to(x2 - head * 0.6 * math.cos(a), y2 - head * 0.6 * math.sin(a)); ctx.stroke()
    ctx.new_path(); ctx.move_to(x2, y2)
    ctx.line_to(x2 - head * math.cos(a - 0.45), y2 - head * math.sin(a - 0.45)); ctx.line_to(x2 - head * math.cos(a + 0.45), y2 - head * math.sin(a + 0.45))
    ctx.close_path(); ctx.fill()

def bubble_icon(ctx, x, y, s, alpha=1.0):
    if s <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    rrect(ctx, -1, -0.75, 2, 1.4, 0.4); ctx.move_to(-0.5, 0.6); ctx.line_to(-0.7, 1.0); ctx.line_to(-0.1, 0.6); ctx.close_path()
    rgba(ctx, ACCENT, alpha); ctx.fill()
    for i in (-0.45, 0, 0.45): ctx.arc(i, -0.05, 0.13, 0, 2 * math.pi); rgba(ctx, NAVY, alpha); ctx.fill()
    ctx.restore()


# ---------------- episode #10: hay más árboles en la Tierra que estrellas en la Vía Láctea ----------------
LEAF = hexc("37B24D"); LEAF_L = hexc("69DB7C"); LEAF_D = hexc("1F7A33"); PINE = hexc("2B8A3E"); PINE_D = hexc("16582A")
TRUNK = hexc("8B5A2B"); EARTH_O = hexc("1C5FA8"); EARTH_L = hexc("2F9E44")
PERSON = hexc("FF8A3D"); STAR = hexc("FFE58A"); PURPLE_C = hexc("A06CFF"); WHEAT = hexc("E9B949")

random.seed(10)
STARS = [(random.random() * W, random.random() * H * 0.75, random.uniform(1.2, 3.2), random.random()) for _ in range(150)]
DOTS = [(random.random(), random.random(), random.uniform(3, 7), random.random()) for _ in range(40)]
GAL = []
for i in range(900):
    arm = i % 2; r = random.random() ** 0.7; th = arm * math.pi + r * 5.2 + random.gauss(0, 0.28)
    GAL.append((r, th, random.uniform(1.4, 3.6), random.random()))
FOREST = sorted([(random.uniform(30, 1050), random.uniform(0, 1), random.random(), random.random()) for _ in range(70)], key=lambda f: f[1])
GLOBE_PTS = []
while len(GLOBE_PTS) < 260:
    la = random.uniform(-1.2, 1.2); lo = random.uniform(-math.pi, math.pi)
    if (math.sin(lo * 2 + 0.7) + math.cos(la * 3 + lo) * 0.8) > 0.35: GLOBE_PTS.append((la, lo, random.random()))

def _cw(s): return s.replace("¿", "").replace("¡", "").rstrip(".,;:?!…").lower()
def wt(s, after=0.0): return next(w["start"] for w in WORDS if _cw(w["text"]) == s and w["start"] >= after)

def bg(ctx, t, green=0.0, red=0.0):
    top = hexc("16224A"); mid = hexc("0E1634"); bot = hexc("070B1C")
    for (amt, a, b, c) in ((green, "0F2E2A", "0B2219", "05120C"), (red, "3A1420", "2A0E18", "12060A")):
        if amt > 0: top = mixc(top, hexc(a), amt); mid = mixc(mid, hexc(b), amt); bot = mixc(bot, hexc(c), amt)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, top[0], top[1], top[2]); g.add_color_stop_rgb(0.55, mid[0], mid[1], mid[2]); g.add_color_stop_rgb(1, bot[0], bot[1], bot[2])
    ctx.set_source(g); ctx.paint()
    for (x, y, r, ph) in STARS:
        a = 0.25 + 0.4 * (0.5 + 0.5 * math.sin(t * 2.2 + ph * 20))
        ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, a * (1 - 0.5 * green)); ctx.fill()
    glow(ctx, 220 + 60 * math.sin(t * 0.3), 560, 640, mixc(mixc(BLUE, GREEN, green), RED, red), 0.10)
    glow(ctx, 880, 1300 + 50 * math.sin(t * 0.2), 700, mixc(PURPLE_C, GREEN, green), 0.08)
    for (x, y, r, ph) in DOTS:
        yy = (y * H - t * (16 + 26 * ph)) % H; a = 0.08 + 0.06 * math.sin(t * 2 + ph * 9)
        ctx.new_path(); ctx.arc(x * W + 10 * math.sin(t + ph * 6), yy, r, 0, 2 * math.pi); ctx.set_source_rgba(0.85, 1, 0.85, a); ctx.fill()

def star_shape(ctx, x, y, r, color, alpha=1.0, rot=-math.pi / 2):
    if r <= 0 or alpha <= 0: return
    ctx.new_path()
    for i in range(10):
        a = rot + i * math.pi / 5; rr = r if i % 2 == 0 else r * 0.45
        (ctx.move_to if i == 0 else ctx.line_to)(x + rr * math.cos(a), y + rr * math.sin(a))
    ctx.close_path(); rgba(ctx, color, alpha); ctx.fill()

def tree(ctx, x, foot, h, t=0.0, ph=0.0, alpha=1.0, kind=0, tilt=0.0):
    """Árbol: kind 0 = copa redonda, 1 = pino. foot = base del tronco."""
    if h <= 0 or alpha <= 0: return
    ctx.save(); ctx.translate(x, foot); ctx.rotate(tilt + 0.025 * math.sin(t * 1.6 + ph * 6))
    tw = 0.12 * h
    rrect(ctx, -tw / 2, -0.42 * h, tw, 0.44 * h, tw * 0.3); rgba(ctx, TRUNK, alpha); ctx.fill()
    if kind:
        for k, (yy, ww) in enumerate(((-0.30, 0.62), (-0.55, 0.50), (-0.78, 0.36))):
            ctx.new_path(); ctx.move_to(-ww * h / 2, yy * h); ctx.line_to(ww * h / 2, yy * h); ctx.line_to(0, (yy - 0.34) * h); ctx.close_path()
            rgba(ctx, PINE if k % 2 == 0 else mixc(PINE, PINE_D, 0.4), alpha); ctx.fill()
    else:
        for (cx, cy, r, c, aa) in ((-0.17, -0.55, 0.22, LEAF_D, 1), (0.17, -0.55, 0.22, LEAF_D, 1), (0, -0.72, 0.27, LEAF, 1), (-0.1, -0.78, 0.12, LEAF_L, 0.6)):
            ctx.arc(cx * h, cy * h, r * h, 0, 2 * math.pi); rgba(ctx, c, alpha * aa); ctx.fill()
    ctx.restore()

def forest(ctx, t, y_top, y_bot, grow=1.0, alpha=1.0, hmin=110, hmax=220):
    n = len(FOREST)
    for i, (x, d, ph, k) in enumerate(FOREST):
        g = back(clamp(grow * (n * 0.6 + 6) - i * 0.6)) if grow < 1 else 1.0
        tree(ctx, x, lerp(y_top, y_bot, d), lerp(hmin, hmax, d) * g, t, ph, alpha, kind=1 if k < 0.45 else 0)

def ground(ctx, y0, color=hexc("123A22"), alpha=1.0):
    ctx.new_path(); ctx.move_to(0, H)
    for x in range(0, W + 21, 20): ctx.line_to(x, y0 + 18 * math.sin(x / 150 + 0.6) + 9 * math.sin(x / 57 + 2))
    ctx.line_to(W, H); ctx.close_path(); rgba(ctx, color, alpha); ctx.fill()

def galaxy(ctx, cx, cy, R, t, alpha=1.0, tilt=0.45):
    if alpha <= 0: return
    glow(ctx, cx, cy, R * 0.55, STAR, 0.35 * alpha); glow(ctx, cx, cy, R * 1.05, PURPLE_C, 0.18 * alpha)
    rot = t * 0.12
    for (r, th, s, ph) in GAL:
        a = th + rot; x = cx + r * R * math.cos(a); y = cy + r * R * math.sin(a) * tilt
        tw = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(t * 3 + ph * 30))
        ctx.arc(x, y, s, 0, 2 * math.pi); rgba(ctx, mixc(STAR, hexc("B9C8FF"), r), alpha * tw * (1 - 0.4 * r)); ctx.fill()
    glow(ctx, cx, cy, R * 0.16, hexc("FFF6D8"), 0.9 * alpha)

def globe(ctx, cx, cy, R, t, alpha=1.0, dots=0.0):
    ctx.arc(cx, cy, R, 0, 2 * math.pi); rgba(ctx, EARTH_O, alpha); ctx.fill()
    rot = t * 0.35
    ctx.save(); ctx.arc(cx, cy, R, 0, 2 * math.pi); ctx.clip()
    for (la, lo, ph) in GLOBE_PTS:
        l = lo + rot; z = math.cos(la) * math.cos(l)
        if z < 0: continue
        ctx.arc(cx + R * math.cos(la) * math.sin(l), cy - R * math.sin(la), R / 330 * 34 * (0.5 + 0.5 * z), 0, 2 * math.pi); rgba(ctx, EARTH_L, alpha * 0.85); ctx.fill()
    for (la, lo, ph) in GLOBE_PTS:
        if ph > dots: continue
        l = lo + rot; z = math.cos(la) * math.cos(l)
        if z < 0.05: continue
        ctx.arc(cx + R * math.cos(la) * math.sin(l), cy - R * math.sin(la), 7, 0, 2 * math.pi); rgba(ctx, ACCENT, alpha * z); ctx.fill()
    ctx.restore()
    g = cairo.RadialGradient(cx - R * 0.35, cy - R * 0.35, R * 0.1, cx, cy, R)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.18 * alpha); g.add_color_stop_rgba(1, 0, 0, 0.1, 0.45 * alpha)
    ctx.set_source(g); ctx.arc(cx, cy, R, 0, 2 * math.pi); ctx.fill()
    glow(ctx, cx, cy, R * 1.25, BLUE, 0.15 * alpha)

def satellite(ctx, x, y, s, rot, alpha=1.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    rgba(ctx, hexc("C9D1E0"), alpha); rrect(ctx, -0.35, -0.35, 0.7, 0.7, 0.1); ctx.fill()
    for sx in (-1, 1):
        rgba(ctx, hexc("2756C9"), alpha); ctx.rectangle(0.45 if sx > 0 else -1.45, -0.28, 1.0, 0.56); ctx.fill()
        ctx.set_line_width(0.04); ctx.set_source_rgba(1, 1, 1, 0.5 * alpha)
        for k in range(1, 4):
            xx = (0.45 + k * 0.25) * sx; ctx.move_to(xx, -0.28); ctx.line_to(xx, 0.28); ctx.stroke()
    ctx.restore()

def person(ctx, x, foot, h, color=PERSON, alpha=1.0):
    if alpha <= 0 or h <= 0: return
    rgba(ctx, color, alpha)
    ctx.arc(x, foot - 0.915 * h, 0.075 * h, 0, 2 * math.pi); ctx.fill()
    rrect(ctx, x - 0.13 * h, foot - 0.82 * h, 0.26 * h, 0.40 * h, 0.07 * h); ctx.fill()
    for s in (-1, 1):
        rrect(ctx, x + s * 0.165 * h - 0.035 * h, foot - 0.80 * h, 0.07 * h, 0.36 * h, 0.035 * h); ctx.fill()
        rrect(ctx, x + s * 0.06 * h - 0.05 * h, foot - 0.47 * h, 0.10 * h, 0.47 * h, 0.05 * h); ctx.fill()

def hbar(ctx, x0, y, wmax, prog, color, alpha=1.0, th=70):
    if prog <= 0 or alpha <= 0: return
    rrect(ctx, x0, y - th / 2, max(th, wmax * clamp(prog)), th, th * 0.3); rgba(ctx, color, alpha); ctx.fill()

def wheat(ctx, x, y, s, alpha=1.0):
    if s <= 0: return
    ctx.set_line_width(0.08 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, WHEAT, alpha)
    ctx.move_to(x, y); ctx.line_to(x, y - s); ctx.stroke()
    for k in range(5):
        yy = y - s * (0.45 + k * 0.12)
        for sd in (-1, 1):
            ctx.save(); ctx.translate(x + sd * 0.07 * s, yy); ctx.rotate(sd * 0.6); ctx.scale(0.06 * s, 0.13 * s)
            ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore(); ctx.fill()

def fmt(n): return f"{int(n):,}".replace(",", " ")

# ---------------- scenes ----------------
def s_hook(ctx, t):  # 0–3.6: gancho visible desde el cuadro 0
    bg(ctx, t, green=0.3)
    text(ctx, "MÁS ÁRBOLES", W / 2, 330, 128, LEAF_L, stroke=16)
    text(ctx, "QUE ESTRELLAS", W / 2, 470, 110, ACCENT, stroke=14)
    ang = -0.20 * ease(t / 1.4) + 0.02 * math.sin(t * 3)  # balanza: ganan los árboles
    cx, cy = W / 2, 760
    ctx.set_line_width(14); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, WHITE)
    ctx.move_to(cx, cy); ctx.line_to(cx, 1180); ctx.stroke()
    ctx.move_to(cx - 120, 1180); ctx.line_to(cx + 120, 1180); ctx.stroke()
    L = 330; lx, ly = cx - L * math.cos(ang), cy - L * math.sin(ang); rx, ry = cx + L * math.cos(ang), cy + L * math.sin(ang)
    ctx.move_to(lx, ly); ctx.line_to(rx, ry); ctx.stroke()
    ctx.arc(cx, cy, 22, 0, 2 * math.pi); rgba(ctx, ACCENT); ctx.fill()
    for (px, py, side) in ((lx, ly, 0), (rx, ry, 1)):
        ctx.set_line_width(5); rgba(ctx, WHITE, 0.8)
        ctx.move_to(px, py); ctx.line_to(px - 110, py + 170); ctx.move_to(px, py); ctx.line_to(px + 110, py + 170); ctx.stroke()
        ctx.new_path(); ctx.move_to(px - 140, py + 170); ctx.line_to(px + 140, py + 170); ctx.curve_to(px + 110, py + 215, px - 110, py + 215, px - 140, py + 170)
        rgba(ctx, GREY); ctx.fill()
        if side == 1:
            for k, (dx, dy, r) in enumerate(((-60, 130, 38), (45, 125, 44), (-5, 75, 32))):
                star_shape(ctx, px + dx, py + dy + 4 * math.sin(t * 4 + k), r, STAR, rot=-math.pi / 2 + 0.2 * math.sin(t * 2 + k))
        else:
            for k, (dx, h) in enumerate(((-80, 150), (0, 190), (80, 150))):
                tree(ctx, px + dx, py + 172, h, t, k * 0.3, kind=k % 2)
    ground(ctx, 1500, hexc("123A22"))
    for k in range(9): tree(ctx, 60 + k * 120, 1520, 150 + 40 * ((k * 5) % 3), t, k, kind=k % 2)
    if t > 1.6:
        a = ease((t - 1.6) / 0.3)
        label(ctx, "ÁRBOLES", lx, ly + 290, 46, LEAF_L, alpha=a); label(ctx, "ESTRELLAS", rx, ry + 290, 46, STAR, alpha=a)

def s_galaxy(ctx, t):  # 3.6–8.5
    bg(ctx, t)
    header(ctx, "", "VÍA LÁCTEA", t, 3.62, y=300, size=96)
    galaxy(ctx, W / 2, 640, 440 * (0.8 + 0.2 * ease((t - 3.6) / 1.2)), t)
    t1 = wt("cien"); t2 = wt("cuatrocientos")
    if t > t1 - 0.05:
        a = ease((t - t1) / 0.3)
        text(ctx, "ENTRE", W / 2, 900, 50, WHITE, stroke=8, alpha=a)
        counter_box(ctx, W / 2, 1000, "100 000", "MILLONES", alpha=a, color=STAR, size=100, sub=40)
    if t > t2 - 0.05:
        text(ctx, "Y", W / 2, 1100, 50, WHITE, stroke=8, alpha=ease((t - t2) / 0.3))
        ctx.save(); k = back((t - t2) / 0.35); ctx.translate(W / 2, 1200); ctx.scale(k, k)
        counter_box(ctx, 0, 0, "400 000", "MILLONES", color=STAR, size=100, sub=40); ctx.restore()

def s_trees(ctx, t):  # 8.5–11.6
    bg(ctx, t, green=0.6)
    header(ctx, "¿Y", "ÁRBOLES?", t, 8.55, y=300, size=110, c2=LEAF_L)
    ground(ctx, 1180)
    forest(ctx, t, 870, 1220, grow=clamp((t - 8.7) / 2.4), hmin=120, hmax=260)
    t0 = wt("más", 9); t1 = wt("tres", 9)
    if t > t0:
        u = clamp((t - t0 - 0.1) / 1.2); n = lerp(0, 3.04, ease(u))
        val = f"{n:.2f}".replace(".", ",") if u < 1 else "+3"
        counter_box(ctx, W / 2, 560, val, "BILLONES", alpha=ease((t - t0) / 0.25), color=LEAF_L, size=150, sub=54)
        if u >= 1: text(ctx, "3 000 000 000 000", W / 2, 705, 60, WHITE, stroke=8, alpha=ease((t - t0 - 1.3) / 0.3))

def s_scale(ctx, t):  # 11.6–17.3
    bg(ctx, t, green=0.3)
    pop_text(ctx, "AUNQUE FUERAN", W / 2, 280, 76, WHITE, t, 11.65, stroke=10)
    pop_text(ctx, "400 000 MILLONES", W / 2, 385, 88, STAR, t, 11.85, stroke=12)
    x0 = 110; wmax = 860
    star_shape(ctx, x0 + 40, 540, 44, STAR); text(ctx, "ESTRELLAS", x0 + 105, 540, 54, STAR, stroke=8, align="left")
    hbar(ctx, x0, 640, wmax / 7.6, ease((t - 12.2) / 0.6), STAR, th=80)
    if t > 12.6: text(ctx, "1", x0 + wmax / 7.6 + 30, 640, 64, STAR, stroke=8, align="left", alpha=ease((t - 12.6) / 0.3))
    tree(ctx, x0 + 40, 800, 110, t); text(ctx, "ÁRBOLES", x0 + 105, 750, 54, LEAF_L, stroke=8, align="left")
    ta = wt("árboles", 15); tp = ease((t - ta) / 1.0) if t > ta else 0
    hbar(ctx, x0, 860, wmax, tp, LEAF, th=80)
    for k in range(1, 8):
        xx = x0 + wmax / 7.6 * k
        if tp * wmax > xx - x0 + 10:
            ctx.set_line_width(5); ctx.set_source_rgba(0, 0, 0, 0.35); ctx.move_to(xx, 825); ctx.line_to(xx, 895); ctx.stroke()
    tg = wt("ganan")
    galaxy(ctx, W / 2, 1090, 300, t, alpha=1 - ease((t - tg + 0.4) / 0.4))
    for k in range(7):
        tk = tg + k * 0.08
        if t > tk: tree(ctx, 160 + k * 127, 1240, 170 * back((t - tk) / 0.3), t, k * 0.4, kind=k % 2)
    ts = wt("siete")
    if t > ts: stamp(ctx, "7 A 1", W / 2, 990, 90, LEAF_L, t, ts, rot=-0.06)

def s_yale(ctx, t):  # 17.3–20.6
    bg(ctx, t)
    header(ctx, "UNIVERSIDAD DE", "YALE", t, 17.35, y=290, size=80)
    pop_text(ctx, "2015", W / 2, 430, 120, ACCENT, t, wt("dos", 17))
    globe(ctx, W / 2, 900, 330, t)
    a = t * 1.3; sx = W / 2 + 430 * math.cos(a); sy = 900 + 170 * math.sin(a) - 120
    g = cairo.LinearGradient(sx, sy, W / 2, 900); g.add_color_stop_rgba(0, 1, 0.85, 0.3, 0.35); g.add_color_stop_rgba(1, 1, 0.85, 0.3, 0)
    ctx.set_source(g); ctx.move_to(sx, sy); ctx.line_to(W / 2 - 120, 900); ctx.line_to(W / 2 + 120, 900); ctx.close_path(); ctx.fill()
    satellite(ctx, sx, sy, 60, 0.3 * math.sin(a))

def s_measure(ctx, t):  # 20.6–25.0
    bg(ctx, t)
    tc = wt("cuatrocientas")
    globe(ctx, W / 2, 660, 320, t, dots=clamp((t - tc) / 2.2))
    satellite(ctx, W / 2 + 330, 300 + 10 * math.sin(t * 2), 50, 0.2)
    label(ctx, "SATÉLITE", W / 2 + 300, 400, 40, alpha=ease((t - wt("satélite")) / 0.3))
    if t > tc:
        u = clamp((t - tc) / 1.4)
        counter_box(ctx, W / 2, 1160, "+" + fmt(lerp(0, 400000, ease(u))), "", alpha=ease((t - tc) / 0.25), color=ACCENT, size=120)
        label(ctx, "MEDICIONES EN EL SUELO", W / 2, 1050, 46, alpha=ease((t - wt("mediciones")) / 0.3))

def s_before(ctx, t):  # 25.0–29.95
    bg(ctx, t, green=0.3)
    pop_text(ctx, "¡SORPRESA!", W / 2, 320, 120, ACCENT, t, 25.05)
    label(ctx, "ANTES SE CREÍA:", W / 2, 520, 54, alpha=ease((t - wt("antes")) / 0.3))
    ground(ctx, 1220)
    t4 = wt("cuatrocientos", 27)
    for k in range(3):
        tk = 25.4 + k * 0.15
        if t > tk: tree(ctx, 380 + k * 160, 1240, 220 * back((t - tk) / 0.35), t, k, kind=k % 2)
    if t > t4: counter_box(ctx, W / 2, 700, "400 000", "MILLONES", alpha=ease((t - t4) / 0.3), color=WHITE, size=110, sub=42)
    if t > 29.2: cross(ctx, W / 2, 870, 60 * back((t - 29.2) / 0.3))

def s_missing(ctx, t):  # 29.95–32.5
    bg(ctx, t, green=0.7)
    ground(ctx, 1220)
    forest(ctx, t, 820, 1260, grow=clamp((t - 30.0) / 1.6), hmin=110, hmax=250)
    pop_text(ctx, "¡FALTABAN", W / 2, 320, 118, WHITE, t, 30.0)
    td = wt("dos", 30)
    if t > td: stamp(ctx, "+2,5 BILLONES", W / 2, 520, 96, LEAF_L, t, td, rot=-0.06)

def s_person(ctx, t):  # 32.5–36.3
    bg(ctx, t, green=0.4)
    header(ctx, "POR CADA", "PERSONA", t, 32.55, y=300, size=92, c2=PERSON)
    t4 = wt("cuatrocientos", 32)
    n = int(420 * ease(clamp((t - t4) / 2.0))) if t > t4 else 0
    drawn = 0; i = 0
    while drawn < n:
        r, c = divmod(i, 30); i += 1
        x = 82 + c * 31.5; y = 440 + r * 46
        if 380 < x < 700 and 700 < y < 1120: continue
        tree(ctx, x, y + 18, 40, 0, 0, kind=(i * 7) % 3 == 0); drawn += 1
    person(ctx, W / 2, 1080, 330 * back((t - 32.6) / 0.4))
    if t > t4: counter_box(ctx, W / 2, 1185, str(n), "ÁRBOLES", color=LEAF_L, size=110, sub=46)

def s_countries(ctx, t):  # 36.3–42.9
    bg(ctx, t, green=0.3)
    header(ctx, "PAÍSES CON", "MÁS ÁRBOLES", t, 36.35, y=290, size=80, c2=LEAF_L)
    data = [("RUSIA", 641, wt("rusia")), ("CANADÁ", 318, wt("canadá")), ("BRASIL", 301, wt("brasil"))]
    x0 = 90; wmax = 860; cols = (LEAF, LEAF_D, PINE)
    for k, (name, v, t0) in enumerate(data):
        y = 600 + k * 260
        if t < t0 - 0.1: continue
        a = ease((t - t0 + 0.1) / 0.3)
        text(ctx, f"{k + 1}. {name}", x0, y - 80, 60, WHITE, stroke=8, align="left", alpha=a)
        p = ease((t - t0 + 0.15) / 0.6)
        hbar(ctx, x0, y, wmax * v / 641, p, cols[k], alpha=a, th=84)
        for j in range(int(9 * v / 641 * p)):
            tree(ctx, x0 + 50 + j * 92, y + 34, 66, t, j, kind=1, alpha=a)
        text(ctx, f"{int(v * p)} MIL MILLONES", x0 + 10, y + 92, 42, hexc("C8CEE0"), stroke=6, align="left", alpha=a)

def s_bad(ctx, t):  # 42.9–44.5
    bg(ctx, t, red=0.8)
    k = back((t - 42.95) / 0.35)
    ctx.save(); ctx.translate(W / 2, 820); ctx.scale(k, k)
    ctx.new_path(); ctx.move_to(0, -260); ctx.line_to(240, 170); ctx.line_to(-240, 170); ctx.close_path()
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_width(40); rgba(ctx, ACCENT); ctx.stroke_preserve(); ctx.fill()
    text(ctx, "!", 0, 40, 260, NAVY)
    ctx.restore()
    pop_text(ctx, "LO MALO", W / 2, 360, 140, RED, t, wt("malo") - 0.2)

def s_loss(ctx, t):  # 44.5–49.8
    bg(ctx, t, red=0.35)
    header(ctx, "CADA", "AÑO", t, 44.55, y=290, size=100, c2=RED)
    ground(ctx, 1190, hexc("2A2416"))
    for k in range(6):
        tk = 45.2 + k * 0.35
        tilt = (math.pi / 2 * 0.92) * ease((t - tk) / 0.6) if t > tk else 0
        tree(ctx, 160 + k * 152, 1200, 200, 0, k, alpha=1 - 0.5 * ease((t - tk - 0.8) / 0.5), kind=k % 2, tilt=tilt * (1 if k % 2 else -1))
    tq = wt("quince", 44)
    if t > tq:
        u = clamp((t - tq) / 1.2)
        counter_box(ctx, W / 2, 520, "-" + fmt(lerp(0, 15000, ease(u))), "MILLONES", color=RED, size=120, sub=44, alpha=ease((t - tq) / 0.2))
    td = wt("dos", 48)
    if t > td:
        label(ctx, "≈ 2 POR PERSONA", W / 2, 740, 60, ACCENT, alpha=ease((t - td) / 0.3))
        person(ctx, W / 2, 1010, 170 * back((t - td) / 0.35))

def s_half(ctx, t):  # 49.8–55.4
    bg(ctx, t, red=0.2, green=0.2)
    header(ctx, "DESDE LA", "AGRICULTURA", t, 49.85, y=290, size=86, c2=WHEAT)
    ta = wt("agricultura")
    if t > ta: wheat(ctx, W / 2, 520, 130 * ease((t - ta) / 0.3))
    n = 70; tp = wt("perdió")
    frac = ease(clamp((t - tp) / 2.0)) if t > tp else 0
    gone = set(sorted(range(n), key=lambda i: (i * 37) % n)[:int(n * 0.46 * frac)])
    for i in range(n):
        r, c = divmod(i, 10); x = 115 + c * 94; y = 590 + r * 76
        if i in gone:
            ctx.set_line_width(5); ctx.set_source_rgba(1, 0.3, 0.3, 0.55); ctx.arc(x, y + 22, 10, 0, 2 * math.pi); ctx.stroke()
        else:
            tree(ctx, x, y + 40, 80, t, i * 0.1, kind=i % 3 == 0)
    if t > tp: counter_box(ctx, W / 2, 1200, f"-{int(46 * frac)} %", "", color=RED, size=110, alpha=ease((t - tp) / 0.3))
    tm = wt("mitad")
    if t > tm: stamp(ctx, "CASI LA MITAD", W / 2, 870, 84, ACCENT, t, tm, rot=-0.07)

def s_ask(ctx, t):  # 55.4–57.3
    bg(ctx, t, green=0.5)
    pop_text(ctx, "¿CUÁNTOS HAY", W / 2, 360, 112, WHITE, t, 55.42)
    pop_text(ctx, "EN TU CALLE?", W / 2, 500, 112, ACCENT, t, 55.7)
    rgba(ctx, hexc("2B2F3A")); ctx.rectangle(0, 1030, W, 200); ctx.fill()
    ctx.set_line_width(12); ctx.set_dash([60, 50], -t * 200); rgba(ctx, WHITE, 0.8); ctx.move_to(0, 1130); ctx.line_to(W, 1130); ctx.stroke(); ctx.set_dash([])
    for k in range(5): tree(ctx, 110 + k * 215, 1030, 230 * back((t - 55.5 - k * 0.1) / 0.35), t, k, kind=k % 2)
    for k in range(4):
        tk = 55.9 + k * 0.15
        if t > tk: text(ctx, "?", 215 + k * 215, 700 + 10 * math.sin(t * 5 + k), 90, ACCENT, stroke=10, alpha=ease((t - tk) / 0.3))
    tc = wt("comenta")
    if t > tc: bubble_icon(ctx, W / 2, 1340, 70 * back((t - tc) / 0.35))

def s_end(ctx, t):  # END_START–fin
    T0 = END_START
    bg(ctx, t, green=0.4)
    a = ease((t - T0) / 0.5)
    ground(ctx, 1500, hexc("123A22"), a)
    for k in range(8): tree(ctx, 70 + k * 135, 1520, 150 + 30 * (k % 3), t, k, alpha=a, kind=k % 2)
    sc = 0.85 + 0.15 * back((t - T0) / 0.5); s = 300 * sc
    logo_mark(ctx, (W - s) / 2, 470 + (300 - s) / 2, s, a)
    w1 = text_w(ctx, "Logi", 120); w2 = text_w(ctx, "Datos", 120); x0 = (W - w1 - w2) / 2
    text(ctx, "Logi", x0, 900, 120, WHITE, align="left", alpha=a); text(ctx, "Datos", x0 + w1, 900, 120, ACCENT, align="left", alpha=a)
    text(ctx, "Curiosidades con lógica y datos", W / 2, 1010, 48, hexc("C8CEE0"), bold=False, alpha=a)
    bubble_icon(ctx, W / 2 - 250, 1180, 50 * back((t - T0 - 0.1) / 0.35))
    pa = back((t - T0 - 0.8) / 0.4)
    if pa > 0:
        ctx.save(); ctx.translate(W / 2 + 60, 1175); ctx.scale(pa, pa)
        pw = text_w(ctx, "SÍGUENOS", 54) + 100; rrect(ctx, -pw / 2, -52, pw, 104, 52); rgba(ctx, ACCENT); ctx.fill()
        text(ctx, "SÍGUENOS", 0, 0, 54, NAVY); ctx.restore()

END_START = 57.3
SCENES = [(0.0, s_hook), (3.6, s_galaxy), (8.5, s_trees), (11.6, s_scale), (17.3, s_yale), (20.6, s_measure), (25.0, s_before),
          (29.95, s_missing), (32.5, s_person), (36.3, s_countries), (42.9, s_bad), (44.5, s_loss), (49.8, s_half), (55.4, s_ask), (END_START, s_end)]
HOOK_END = 3.6
EMPH = {"ÁRBOLES", "ESTRELLAS", "GALAXIA", "VÍA", "LÁCTEA", "BILLONES", "SIETE", "UNO", "YALE", "SATÉLITE", "SORPRESA", "MEDIO",
        "PERSONA", "RUSIA", "CANADÁ", "BRASIL", "MALO", "QUINCE", "MITAD", "CALLE", "LOGIDATOS"}


# ---------------- captions ----------------
groups, cur = [], []
for i, w in enumerate(WORDS):
    cur.append(w); nxt = WORDS[i + 1] if i + 1 < len(WORDS) else None
    endp = w["text"][-1] in ".,;:?!…"; gap = (nxt["start"] - w["end"]) if nxt else 9
    if len(cur) >= 3 or endp or gap > 0.25 or len(" ".join(x["text"] for x in cur)) > 15:
        groups.append(cur); cur = []
if cur: groups.append(cur)
for gi, g in enumerate(groups):
    nxt0 = groups[gi + 1][0]["start"] if gi + 1 < len(groups) else TOTAL
    for w in g: w["gs"], w["ge"] = g[0]["start"], min(nxt0, g[-1]["end"] + 0.5)
def clean(s): return s.replace("…", "").replace("¿", "").rstrip(".,;:?!…").upper()

CAP_Y, CAP_SIZE = 1400, 86
def captions(ctx, t):
    if t < HOOK_END: return  # el gancho ya está escrito en pantalla
    g = next((g for g in groups if g[0]["gs"] <= t < g[0]["ge"]), None)
    if not g: return
    toks = [clean(w["text"]) for w in g]; sp = text_w(ctx, " ", CAP_SIZE); ws = [text_w(ctx, s, CAP_SIZE) for s in toks]
    lines, ln, lw = [], [], 0
    for i, w in enumerate(ws):
        if ln and lw + sp + w > 920: lines.append(ln); ln, lw = [], 0
        lw += (sp if ln else 0) + w; ln.append(i)
    lines.append(ln)
    age = t - g[0]["gs"]; pop = 0.82 + 0.18 * back(age / 0.16)
    ctx.save(); ctx.translate(W / 2, CAP_Y); ctx.scale(pop, pop); ctx.translate(-W / 2, -CAP_Y)
    y = CAP_Y - (len(lines) - 1) * 52
    for ln in lines:
        tot = sum(ws[i] for i in ln) + sp * (len(ln) - 1); x = (W - tot) / 2
        for i in ln:
            w = g[i]; end_i = g[i + 1]["start"] if i + 1 < len(g) else w["ge"]
            active = w["start"] <= t < end_i
            col = ACCENT if (active or (toks[i] in EMPH and t >= w["start"])) else WHITE
            text(ctx, toks[i], x, y, CAP_SIZE, col, stroke=14, align="left")
            x += ws[i] + sp
        y += 104
    ctx.restore()

def tag(ctx):
    s = 58; w1 = text_w(ctx, "Logi", 38); w2 = text_w(ctx, "Datos", 38); tot = s + 14 + w1 + w2; x0 = (W - tot) / 2
    logo_mark(ctx, x0, 96, s)
    text(ctx, "Logi", x0 + s + 14, 125, 38, WHITE, stroke=6, align="left"); text(ctx, "Datos", x0 + s + 14 + w1, 125, 38, ACCENT, stroke=6, align="left")

# ---------------- frame ----------------
XF = 0.3
def draw_scene(idx, t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf); SCENES[idx][1](ctx, t); return surf

def frame(t):
    idx = max(i for i, (s0, _) in enumerate(SCENES) if s0 <= t)
    surf = draw_scene(idx, t); ctx = cairo.Context(surf)
    if idx > 0 and t - SCENES[idx][0] < XF:
        prev = draw_scene(idx - 1, t); a = 1 - (t - SCENES[idx][0]) / XF
        ctx.set_source_surface(prev); ctx.paint_with_alpha(ease(a))
    if t < END_START:
        sh = cairo.LinearGradient(0, 1250, 0, 1600); sh.add_color_stop_rgba(0, 0, 0, 0, 0); sh.add_color_stop_rgba(0.5, 0, 0, 0, 0.35); sh.add_color_stop_rgba(1, 0, 0, 0, 0)
        ctx.set_source(sh); ctx.rectangle(0, 1250, W, 350); ctx.fill()
        tag(ctx); captions(ctx, t)
    return surf

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "preview":
        for tt in map(float, sys.argv[2:]):
            frame(tt).write_to_png(os.path.join(OUT, f"p_{tt:05.2f}.png"))
        sys.exit(0)
    bounds = [s0 for s0, _ in SCENES] + [TOTAL]; parts = []
    for k in range(len(SCENES)):
        f0, f1 = round(bounds[k] * FPS), round(bounds[k + 1] * FPS)
        tmp = os.path.join(OUT, f"sc{k:02d}.tmp.mp4"); fin = os.path.join(OUT, f"sc{k:02d}.mp4")
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        for f in range(f0, f1):
            s = frame(f / FPS); s.flush(); p.stdin.write(bytes(s.get_data()))
        p.stdin.close()
        if p.wait() != 0: sys.exit("ffmpeg failed")
        os.replace(tmp, fin); parts.append(fin)
    lst = os.path.join(OUT, "list.txt"); open(lst, "w").write("".join(f"file '{x}'\n" for x in parts))
    silent = os.path.join(OUT, "silent.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", silent], check=True)
    print("OK", silent)
