#!/usr/bin/env python3
"""LogiDatos Short #11 – Por qué la cebolla te hace llorar (gas syn-propanotial-S-óxido, enzima descubierta en 2002, Ig Nobel 2013, cebolla sin lágrimas). Motion graphics drawn in code (cairo).
python3 video_11_cebolla_llorar.py [preview t1 t2 ...]
Render -> build/silent.mp4; luego: musica.py mix build/silent.mp4 dl/voz.mp3 build/musica.wav <FINAL> --total TOTAL"""
import json, math, os, random, subprocess, sys
import cairo

W, H, FPS = 1080, 1920, 30
BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "build"); os.makedirs(OUT, exist_ok=True)
WORDS = [w for w in json.load(open(os.path.join(BASE, "dl/words.json")))["words"] if w.get("type", "word") == "word"]
TOTAL = 60.0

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


# ---------------- episode #11: por qué la cebolla te hace llorar ----------------
ONION_L = hexc("F8DFA0"); ONION = hexc("E2A54B"); ONION_D = hexc("A8692A"); ROOT = hexc("D8BC8E"); STEM = hexc("7CB342")
FLESH = hexc("FFF4D8"); FLESH_D = hexc("E6C987"); GAS = hexc("A6E35A"); TEAR = hexc("6EC6FF"); PINK = hexc("FF8FA3")
SKIN = hexc("F1B48A"); IRIS = hexc("7B4A2A"); STEEL = hexc("D9DEE6"); STEEL_D = hexc("8E98A8"); HANDLE = hexc("5A3A22")
ENZ = hexc("4DA3FF"); SULF = hexc("FFD23F"); BUG = hexc("6B4226"); GOLD = hexc("F2B632"); GOLD_D = hexc("B07A12"); ICE = hexc("BDE7FF")
PURPLE_C = hexc("A06CFF")

random.seed(11)
STARS = [(random.random() * W, random.random() * H * 0.75, random.uniform(1.2, 3.0), random.random()) for _ in range(110)]
DOTS = [(random.random(), random.random(), random.uniform(3, 7), random.random()) for _ in range(36)]
GASP = [(random.uniform(-1, 1), random.random(), random.uniform(0.35, 0.6), random.uniform(18, 34)) for _ in range(46)]
CELLP = [(random.random(), random.random(), random.random()) for _ in range(9)]

def _cw(s): return s.replace("¿", "").replace("¡", "").rstrip(".,;:?!…").lower()
def wt(s, after=0.0): return next(w["start"] for w in WORDS if _cw(w["text"]) == s and w["start"] >= after)

def bg(ctx, t, warm=0.0, green=0.0):
    top = hexc("16224A"); mid = hexc("0E1634"); bot = hexc("070B1C")
    for (amt, a, b, c) in ((warm, "3A2414", "24160E", "100A06"), (green, "1C3318", "122410", "070F06")):
        if amt > 0: top = mixc(top, hexc(a), amt); mid = mixc(mid, hexc(b), amt); bot = mixc(bot, hexc(c), amt)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, top[0], top[1], top[2]); g.add_color_stop_rgb(0.55, mid[0], mid[1], mid[2]); g.add_color_stop_rgb(1, bot[0], bot[1], bot[2])
    ctx.set_source(g); ctx.paint()
    for (x, y, r, ph) in STARS:
        a = 0.18 + 0.3 * (0.5 + 0.5 * math.sin(t * 2.2 + ph * 20))
        ctx.arc(x, y, r, 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, a * 0.7); ctx.fill()
    glow(ctx, 220 + 60 * math.sin(t * 0.3), 560, 640, mixc(mixc(BLUE, ORANGE, warm), GAS, green), 0.10)
    glow(ctx, 880, 1300 + 50 * math.sin(t * 0.2), 700, mixc(PURPLE_C, GAS, green), 0.08)
    for (x, y, r, ph) in DOTS:
        yy = (y * H - t * (16 + 26 * ph)) % H; a = 0.07 + 0.05 * math.sin(t * 2 + ph * 9)
        ctx.new_path(); ctx.arc(x * W + 10 * math.sin(t + ph * 6), yy, r, 0, 2 * math.pi); ctx.set_source_rgba(1, 0.95, 0.8, a); ctx.fill()

def fit_text(ctx, s, x, y, size, color, stroke=12, maxw=960, alpha=1.0):
    w = text_w(ctx, s, size)
    if w > maxw: size *= maxw / w
    text(ctx, s, x, y, size, color, stroke=stroke, alpha=alpha); return size

def drop(ctx, x, y, r, color=TEAR, alpha=1.0):
    if r <= 0 or alpha <= 0: return
    ctx.new_path(); ctx.move_to(x, y - 2 * r); ctx.curve_to(x + 0.3 * r, y - 1.2 * r, x + r, y - 0.6 * r, x + r, y)
    ctx.arc(x, y, r, 0, math.pi); ctx.curve_to(x - r, y - 0.6 * r, x - 0.3 * r, y - 1.2 * r, x, y - 2 * r); ctx.close_path()
    rgba(ctx, color, alpha); ctx.fill()
    ctx.arc(x - 0.35 * r, y - 0.2 * r, 0.22 * r, 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, 0.7 * alpha); ctx.fill()

def gas_cloud(ctx, x, y, spread, height, t, alpha=1.0, n=46, drift=0.0, color=GAS):
    if alpha <= 0: return
    for (ox, ph, sp, sz) in GASP[:n]:
        u = (t * sp + ph) % 1.0
        px = x + ox * spread * (0.35 + u) + 18 * math.sin(t * 2 + ph * 9) + drift * u
        py = y - u * height; r = sz * (0.6 + 0.9 * u); a = alpha * math.sin(math.pi * u) * 0.42
        g = cairo.RadialGradient(px, py, 0, px, py, r)
        g.add_color_stop_rgba(0, color[0], color[1], color[2], a); g.add_color_stop_rgba(1, color[0], color[1], color[2], 0)
        ctx.set_source(g); ctx.arc(px, py, r, 0, 2 * math.pi); ctx.fill()

def onion_path(ctx, s):
    ctx.new_path(); ctx.move_to(0, -1.25 * s)
    ctx.curve_to(0.12 * s, -0.95 * s, 1.05 * s, -0.8 * s, 1.0 * s, 0.05 * s)
    ctx.curve_to(0.96 * s, 0.72 * s, 0.45 * s, 1.0 * s, 0, 1.0 * s)
    ctx.curve_to(-0.45 * s, 1.0 * s, -0.96 * s, 0.72 * s, -1.0 * s, 0.05 * s)
    ctx.curve_to(-1.05 * s, -0.8 * s, -0.12 * s, -0.95 * s, 0, -1.25 * s); ctx.close_path()

def onion(ctx, x, y, s, t=0.0, alpha=1.0, face=0, frost=0.0, rot=0.0, cry=1.0):
    """face: 0 nada, 1 llorando, 2 feliz, 3 enojada."""
    if s <= 0 or alpha <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(7):  # raíces
        xx = (k - 3) * 0.06 * s
        ctx.move_to(xx, 0.95 * s); ctx.curve_to(xx + 0.05 * s, 1.08 * s, xx - 0.05 * s, 1.14 * s, xx + 0.03 * k * s * 0.3, 1.22 * s)
    ctx.set_line_width(0.035 * s); rgba(ctx, ROOT, alpha); ctx.stroke()
    ctx.move_to(0, -1.2 * s); ctx.curve_to(-0.02 * s, -1.4 * s, 0.06 * s, -1.5 * s, 0.1 * s + 0.02 * s * math.sin(t * 3), -1.62 * s)
    ctx.set_line_width(0.08 * s); rgba(ctx, STEM, alpha); ctx.stroke()
    onion_path(ctx, s)
    body = mixc(ONION, ICE, frost * 0.6); light = mixc(ONION_L, (1, 1, 1, 1), frost * 0.5)
    g = cairo.RadialGradient(-0.35 * s, -0.3 * s, 0.05 * s, 0, 0, 1.2 * s)
    g.add_color_stop_rgba(0, light[0], light[1], light[2], alpha); g.add_color_stop_rgba(1, body[0], body[1], body[2], alpha)
    ctx.set_source(g); ctx.fill_preserve(); ctx.set_line_width(0.035 * s); rgba(ctx, ONION_D, alpha); ctx.stroke()
    for k in (-2, -1, 1, 2):
        ctx.move_to(0, -1.15 * s); ctx.curve_to(k * 0.42 * s, -0.6 * s, k * 0.42 * s, 0.4 * s, k * 0.18 * s, 0.97 * s)
    ctx.set_line_width(0.025 * s); rgba(ctx, ONION_D, 0.35 * alpha); ctx.stroke()
    if frost > 0:
        for k in range(5):
            a = k * 1.3 + 0.4; snowflake(ctx, math.cos(a) * 0.6 * s, math.sin(a) * 0.5 * s, 0.12 * s, frost * alpha, t * 0.5 + k)
    if face:
        ey = -0.05 * s; mx = 0.0; my = 0.42 * s
        ctx.set_line_width(0.06 * s)
        if face == 1:
            for sx in (-1, 1):
                ctx.move_to(sx * 0.45 * s, ey - 0.06 * s); ctx.line_to(sx * 0.25 * s, ey + 0.02 * s); ctx.line_to(sx * 0.45 * s, ey + 0.1 * s)
                rgba(ctx, NAVY, alpha); ctx.stroke()
            ctx.new_path(); ctx.move_to(-0.22 * s, my + 0.08 * s); ctx.curve_to(-0.12 * s, my - 0.12 * s, 0.12 * s, my - 0.12 * s, 0.22 * s, my + 0.08 * s)
            ctx.close_path(); rgba(ctx, NAVY, alpha); ctx.fill()
            for sx in (-1, 1):
                for j in range(3):
                    u = (t * 1.6 + j / 3 + (0.5 if sx > 0 else 0)) % 1
                    drop(ctx, sx * (0.38 + 0.15 * u) * s, ey + (0.15 + 0.9 * u) * s, 0.07 * s, TEAR, alpha * cry * (1 - u * 0.6))
        elif face == 2:
            for sx in (-1, 1):
                ctx.arc(sx * 0.33 * s, ey, 0.09 * s, 0, 2 * math.pi); rgba(ctx, NAVY, alpha); ctx.fill()
                ctx.arc(sx * 0.33 * s + 0.03 * s, ey - 0.03 * s, 0.03 * s, 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, alpha); ctx.fill()
                ctx.arc(sx * 0.55 * s, my - 0.1 * s, 0.1 * s, 0, 2 * math.pi); rgba(ctx, PINK, 0.55 * alpha); ctx.fill()
            ctx.new_path(); ctx.arc(0, my - 0.12 * s, 0.22 * s, 0.15 * math.pi, 0.85 * math.pi); rgba(ctx, NAVY, alpha); ctx.stroke()
        elif face == 3:
            for sx in (-1, 1):
                ctx.arc(sx * 0.33 * s, ey + 0.04 * s, 0.085 * s, 0, 2 * math.pi); rgba(ctx, NAVY, alpha); ctx.fill()
                ctx.move_to(sx * 0.5 * s, ey - 0.2 * s); ctx.line_to(sx * 0.18 * s, ey - 0.08 * s); rgba(ctx, NAVY, alpha); ctx.stroke()
            ctx.new_path(); ctx.arc(0, my + 0.1 * s, 0.18 * s, 1.2 * math.pi, 1.8 * math.pi); rgba(ctx, NAVY, alpha); ctx.stroke()
    ctx.restore()

def onion_slice(ctx, x, y, r, alpha=1.0, half=0):
    """Rodaja vista de frente (anillos). half: -1 mitad izq, 1 mitad der, 0 completa."""
    if r <= 0 or alpha <= 0: return
    ctx.save(); ctx.translate(x, y)
    if half:
        ctx.rectangle(0 if half > 0 else -r * 1.1, -r * 1.2, r * 1.1, r * 2.4); ctx.clip()
    for k in range(7):
        rr = r * (1 - k * 0.135)
        ctx.new_path(); ctx.save(); ctx.scale(1, 1.05); ctx.arc(0, 0, rr, 0, 2 * math.pi); ctx.restore()
        rgba(ctx, FLESH if k % 2 == 0 else mixc(FLESH, FLESH_D, 0.45), alpha); ctx.fill_preserve()
        ctx.set_line_width(max(2, r * 0.025)); rgba(ctx, FLESH_D if k else ONION_D, alpha); ctx.stroke()
    ctx.restore()

def knife(ctx, x, y, s, rot=0.0, alpha=1.0, shine=0.0):
    if alpha <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot)
    rrect(ctx, -0.95 * s, -0.11 * s, 0.85 * s, 0.22 * s, 0.08 * s); rgba(ctx, HANDLE, alpha); ctx.fill()
    for k in (-0.75, -0.5, -0.25):
        ctx.arc(k * s, 0, 0.025 * s, 0, 2 * math.pi); rgba(ctx, STEEL, alpha); ctx.fill()
    ctx.new_path(); ctx.move_to(-0.12 * s, -0.13 * s); ctx.line_to(1.35 * s, -0.13 * s); ctx.line_to(1.5 * s, -0.15 * s)
    ctx.curve_to(1.2 * s, 0.05 * s, 0.6 * s, 0.2 * s, -0.12 * s, 0.2 * s); ctx.close_path()
    g = cairo.LinearGradient(0, -0.13 * s, 0, 0.2 * s)
    g.add_color_stop_rgba(0, STEEL_D[0], STEEL_D[1], STEEL_D[2], alpha); g.add_color_stop_rgba(0.45, 1, 1, 1, alpha); g.add_color_stop_rgba(1, STEEL[0], STEEL[1], STEEL[2], alpha)
    ctx.set_source(g); ctx.fill()
    if shine > 0:
        u = (shine % 1.0)
        sparkle(ctx, lerp(0, 1.3, u) * s, 0.02 * s, 0.14 * s, alpha * math.sin(math.pi * u))
    ctx.restore()

def sparkle(ctx, x, y, r, alpha=1.0, color=(1, 1, 1, 1)):
    if r <= 0 or alpha <= 0: return
    ctx.new_path(); ctx.move_to(x, y - r)
    for (a, b) in ((x + 0.18 * r, y - 0.18 * r), (x + r, y), (x + 0.18 * r, y + 0.18 * r), (x, y + r), (x - 0.18 * r, y + 0.18 * r), (x - r, y), (x - 0.18 * r, y - 0.18 * r)):
        ctx.line_to(a, b)
    ctx.close_path(); rgba(ctx, color, alpha); ctx.fill()

def snowflake(ctx, x, y, r, alpha=1.0, rot=0.0):
    if r <= 0 or alpha <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.set_line_width(max(2, r * 0.14)); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(6):
        a = k * math.pi / 3; ca, sa = math.cos(a), math.sin(a)
        ctx.move_to(0, 0); ctx.line_to(ca * r, sa * r)
        for d in (0.55,):
            bx, by = ca * r * d, sa * r * d
            for sgn in (-1, 1):
                b = a + sgn * 0.7; ctx.move_to(bx, by); ctx.line_to(bx + math.cos(b) * r * 0.32, by + math.sin(b) * r * 0.32)
    rgba(ctx, ICE, alpha); ctx.stroke(); ctx.restore()

def eye(ctx, x, y, s, t, red=0.0, squint=0.0, tears=0.0, look=0.0):
    ctx.save(); ctx.translate(x, y)
    def almond():
        ctx.new_path(); ctx.move_to(-s, 0); ctx.curve_to(-0.5 * s, -0.78 * s, 0.5 * s, -0.78 * s, s, 0)
        ctx.curve_to(0.5 * s, 0.72 * s, -0.5 * s, 0.72 * s, -s, 0); ctx.close_path()
    # piel alrededor
    ctx.save(); ctx.scale(1.25, 1.45); ctx.arc(0, 0, s, 0, 2 * math.pi); ctx.restore()
    g = cairo.RadialGradient(0, 0, 0.6 * s, 0, 0, 1.5 * s); g.add_color_stop_rgba(0, SKIN[0], SKIN[1], SKIN[2], 1); g.add_color_stop_rgba(1, SKIN[0], SKIN[1], SKIN[2], 0)
    ctx.set_source(g); ctx.fill()
    almond(); sc = mixc((1, 1, 1, 1), hexc("FFB3B3"), red); rgba(ctx, sc); ctx.fill_preserve()
    ctx.save(); ctx.clip()
    if red > 0:
        ctx.set_line_width(0.012 * s); ctx.set_source_rgba(0.85, 0.1, 0.15, 0.8 * red)
        for k in range(8):
            a = k * 0.8 + 0.3; sx = math.copysign(1, math.cos(a))
            ctx.move_to(sx * 0.95 * s, math.sin(a) * 0.3 * s); ctx.curve_to(sx * 0.75 * s, math.sin(a * 3) * 0.3 * s, sx * 0.6 * s, math.sin(a) * 0.2 * s, sx * 0.5 * s, math.sin(a * 2) * 0.15 * s)
        ctx.stroke()
    ix = look * 0.25 * s
    ctx.arc(ix, 0, 0.42 * s, 0, 2 * math.pi); rgba(ctx, IRIS); ctx.fill()
    ctx.arc(ix, 0, 0.42 * s, 0, 2 * math.pi); ctx.set_line_width(0.04 * s); rgba(ctx, hexc("3B2213")); ctx.stroke()
    ctx.arc(ix, 0, 0.2 * s, 0, 2 * math.pi); rgba(ctx, NAVY); ctx.fill()
    ctx.arc(ix + 0.12 * s, -0.13 * s, 0.08 * s, 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, 0.9); ctx.fill()
    if squint > 0:
        ctx.rectangle(-1.1 * s, -0.8 * s, 2.2 * s, 0.8 * s * squint); rgba(ctx, SKIN); ctx.fill()
        ctx.rectangle(-1.1 * s, 0.8 * s - 0.45 * s * squint, 2.2 * s, 0.45 * s * squint); rgba(ctx, SKIN); ctx.fill()
    if tears > 0:
        ctx.new_path(); ctx.move_to(-s, 0); ctx.curve_to(-0.5 * s, 0.72 * s, 0.5 * s, 0.72 * s, s, 0)
        ctx.line_to(s, 0.6 * s); ctx.line_to(-s, 0.6 * s); ctx.close_path()
        ctx.save(); ctx.translate(0, -0.12 * s * tears); rgba(ctx, TEAR, 0.45 * tears); ctx.fill(); ctx.restore()
    ctx.restore()
    almond(); ctx.set_line_width(0.06 * s); rgba(ctx, hexc("5A3020")); ctx.stroke()
    ctx.set_line_width(0.05 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(7):  # pestañas
        u = (k + 1) / 8; px = lerp(-0.8, 0.8, u) * s; py = -0.58 * s * math.sin(math.pi * u) + 0.08 * s * (1 - math.sin(math.pi * u)) * 0
        ctx.move_to(px, py); ctx.line_to(px * 1.15, py - 0.2 * s);
    rgba(ctx, hexc("3B2213")); ctx.stroke()
    if tears > 0:
        for j in range(5):
            u = (t * 0.9 + j / 5) % 1; px = lerp(-0.7, 0.7, (j * 0.37) % 1) * s
            drop(ctx, px, 0.5 * s + u * 1.3 * s, 0.1 * s, TEAR, tears * (1 - u * 0.7))
    ctx.restore()

def gland(ctx, x, y, s, alpha=1.0, pulse=0.0):
    if alpha <= 0 or s <= 0: return
    k = 1 + 0.06 * math.sin(pulse * 8)
    ctx.save(); ctx.translate(x, y); ctx.scale(s * k, s * k); ctx.rotate(-0.35)
    for (cx, cy, r) in ((-0.5, 0.05, 0.38), (-0.1, -0.12, 0.45), (0.35, -0.02, 0.42), (0.7, 0.1, 0.3)):
        ctx.arc(cx, cy, r, 0, 2 * math.pi); rgba(ctx, PINK, alpha); ctx.fill()
        ctx.arc(cx - 0.1, cy - 0.1, r * 0.35, 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, 0.3 * alpha); ctx.fill()
    ctx.restore()

def zap(ctx, x, y, s, alpha=1.0, rot=0.0):
    if alpha <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s)
    ctx.new_path(); ctx.move_to(0.1, -1); ctx.line_to(-0.35, 0.1); ctx.line_to(0.0, 0.1); ctx.line_to(-0.15, 1); ctx.line_to(0.4, -0.2); ctx.line_to(0.05, -0.2); ctx.close_path()
    rgba(ctx, ACCENT, alpha); ctx.fill_preserve(); ctx.set_line_width(0.06); ctx.set_source_rgba(0, 0, 0, 0.6 * alpha); ctx.stroke(); ctx.restore()

def enzyme(ctx, x, y, r, t, alpha=1.0, ph=0.0):
    if r <= 0 or alpha <= 0: return
    m = 0.25 + 0.2 * (0.5 + 0.5 * math.sin(t * 10 + ph * 6))
    ctx.new_path(); ctx.move_to(x, y); ctx.arc(x, y, r, m, 2 * math.pi - m); ctx.close_path(); rgba(ctx, ENZ, alpha); ctx.fill()
    ctx.arc(x + 0.1 * r, y - 0.5 * r, 0.12 * r, 0, 2 * math.pi); rgba(ctx, NAVY, alpha); ctx.fill()

def sulfur(ctx, x, y, r, alpha=1.0):
    if r <= 0 or alpha <= 0: return
    ctx.arc(x, y, r, 0, 2 * math.pi); rgba(ctx, SULF, alpha); ctx.fill()
    text(ctx, "S", x, y, r * 1.2, NAVY, alpha=alpha)

def bug(ctx, x, y, s, t, d=1, alpha=1.0):
    if alpha <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(d * s, s)
    ctx.set_line_width(0.08); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, hexc("3A2414"), alpha)
    for k in (-0.4, 0.05, 0.5):
        w = 0.15 * math.sin(t * 22 + k * 5)
        ctx.move_to(k, 0); ctx.line_to(k - 0.2 + w, 0.55); ctx.move_to(k, 0); ctx.line_to(k - 0.2 - w, -0.55)
    ctx.stroke()
    ctx.save(); ctx.scale(1, 0.62); ctx.arc(-0.05, 0, 0.75, 0, 2 * math.pi); ctx.restore(); rgba(ctx, BUG, alpha); ctx.fill()
    ctx.move_to(-0.05, -0.45); ctx.line_to(-0.05, 0.45); ctx.set_line_width(0.04); ctx.set_source_rgba(0, 0, 0, 0.35 * alpha); ctx.stroke()
    ctx.arc(0.8, 0, 0.3, 0, 2 * math.pi); rgba(ctx, hexc("4A2E1A"), alpha); ctx.fill()
    ctx.arc(0.9, -0.1, 0.08, 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, alpha); ctx.fill()
    ctx.set_line_width(0.05); rgba(ctx, hexc("3A2414"), alpha)
    ctx.move_to(0.95, -0.2); ctx.curve_to(1.2, -0.5, 1.35, -0.55, 1.5, -0.45); ctx.move_to(0.95, 0.2); ctx.curve_to(1.2, 0.5, 1.35, 0.55, 1.5, 0.45); ctx.stroke()
    ctx.restore()

def trophy(ctx, x, y, s, alpha=1.0):
    if s <= 0 or alpha <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_line_width(0.12); rgba(ctx, GOLD_D, alpha)
    for sx in (-1, 1):
        ctx.new_path(); ctx.arc(sx * 0.78, -0.45, 0.3, 0, 2 * math.pi); ctx.stroke()
    ctx.new_path(); ctx.move_to(-0.85, -0.95); ctx.line_to(0.85, -0.95); ctx.curve_to(0.85, -0.1, 0.4, 0.3, 0.12, 0.35)
    ctx.line_to(0.12, 0.7); ctx.line_to(-0.12, 0.7); ctx.line_to(-0.12, 0.35); ctx.curve_to(-0.4, 0.3, -0.85, -0.1, -0.85, -0.95); ctx.close_path()
    g = cairo.LinearGradient(-0.85, 0, 0.85, 0)
    g.add_color_stop_rgba(0, GOLD_D[0], GOLD_D[1], GOLD_D[2], alpha); g.add_color_stop_rgba(0.4, 1, 0.9, 0.5, alpha); g.add_color_stop_rgba(1, GOLD[0], GOLD[1], GOLD[2], alpha)
    ctx.set_source(g); ctx.fill()
    rrect(ctx, -0.5, 0.68, 1.0, 0.3, 0.06); rgba(ctx, GOLD_D, alpha); ctx.fill()
    rrect(ctx, -0.35, 0.74, 0.7, 0.17, 0.04); rgba(ctx, NAVY, alpha); ctx.fill()
    ctx.restore()
    star_s(ctx, x, y - 0.5 * s, 0.25 * s, WHITE, alpha)

def star_s(ctx, x, y, r, color, alpha=1.0):
    ctx.new_path()
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; rr = r if i % 2 == 0 else r * 0.45
        (ctx.move_to if i == 0 else ctx.line_to)(x + rr * math.cos(a), y + rr * math.sin(a))
    ctx.close_path(); rgba(ctx, color, alpha); ctx.fill()

def jp_flag(ctx, x, y, w, alpha=1.0, t=0.0):
    if w <= 0 or alpha <= 0: return
    h = w * 2 / 3; ctx.save(); ctx.translate(x, y); ctx.rotate(0.04 * math.sin(t * 2))
    rrect(ctx, -w / 2 - 8, -h / 2 - 8, w + 16, h + 16, 18); ctx.set_source_rgba(0, 0, 0, 0.35 * alpha); ctx.fill()
    rrect(ctx, -w / 2, -h / 2, w, h, 12); ctx.set_source_rgba(1, 1, 1, alpha); ctx.fill()
    ctx.arc(0, 0, h * 0.3, 0, 2 * math.pi); ctx.set_source_rgba(0.74, 0.0, 0.18, alpha); ctx.fill()
    ctx.restore()

def cell_grid(ctx, cx, cy, R, t, broken=0.0):
    ctx.save(); ctx.arc(cx, cy, R, 0, 2 * math.pi); ctx.clip()
    rgba(ctx, FLESH_D); ctx.paint()
    cw, ch = 150, 62
    for row in range(-5, 6):
        off = (row % 2) * cw / 2
        for col in range(-4, 5):
            x = cx + col * cw + off - cw / 2; y = cy + row * ch - ch / 2
            rrect(ctx, x + 4, y + 4, cw - 8, ch - 8, 14); rgba(ctx, FLESH); ctx.fill()
            hsh = (row * 7 + col * 13) % 5
            if hsh in (0, 2) and broken > 0:
                ctx.set_line_width(5); ctx.set_source_rgba(0.85, 0.2, 0.2, broken)
                ctx.move_to(x + 20, y + 10); ctx.line_to(x + 50, y + 34); ctx.line_to(x + 75, y + 16); ctx.line_to(x + 105, y + 44); ctx.stroke()
                gas_cloud(ctx, x + cw / 2, y + 10, 30, 80, t + hsh, broken * 0.8, n=6)
    ctx.restore()
    ctx.arc(cx, cy, R, 0, 2 * math.pi); ctx.set_line_width(16); rgba(ctx, WHITE); ctx.stroke()
    ctx.set_line_width(26); ctx.set_line_cap(cairo.LINE_CAP_ROUND); rgba(ctx, HANDLE)
    a = 0.8; ctx.move_to(cx + R * math.cos(a), cy + R * math.sin(a)); ctx.line_to(cx + (R + 110) * math.cos(a), cy + (R + 110) * math.sin(a)); ctx.stroke()

# ---------------- scenes ----------------
def s_hook(ctx, t):  # 0–4.2
    bg(ctx, t, warm=0.35)
    fit_text(ctx, "LA CEBOLLA TE ATACA", W / 2, 300, 92, WHITE, stroke=14)
    fit_text(ctx, "CON GAS", W / 2, 425, 150, GAS, stroke=16)
    tl = wt("llorar")
    red = ease((t - 1.0) / 1.2); tears = ease((t - tl) / 0.5)
    eye(ctx, W / 2, 680, 150, t, red=red, squint=0.25 * red, tears=tears, look=0.2 * math.sin(t * 3))
    gas_cloud(ctx, W / 2, 940, 120, 330, t + 3, 1.0)
    bob = 10 * math.sin(t * 4)
    onion(ctx, W / 2, 1080 + bob, 165, t, face=3, rot=0.05 * math.sin(t * 3))

def s_cut(ctx, t):  # 4.2–7.2
    bg(ctx, t, warm=0.3)
    tc = wt("cortas"); u = ease((t - tc) / 0.45)
    sep = ease((t - tc - 0.4) / 0.4) * 140
    yk = lerp(330, 1000, u)
    oy = 760
    if sep <= 0:
        onion(ctx, W / 2, oy, 220, t)
    else:
        for sgn in (-1, 1):
            ctx.save(); ctx.translate(sgn * sep, 0)
            ctx.rectangle(W / 2 if sgn > 0 else 0, 0, W / 2, H); ctx.clip()
            onion(ctx, W / 2, oy, 220, t)
            ctx.save(); ctx.translate(W / 2, oy); onion_path(ctx, 220); ctx.restore(); ctx.clip()
            ctx.save(); ctx.translate(W / 2, oy + 10); ctx.scale(0.42 * ease(sep / 140), 1); onion_slice(ctx, 0, 0, 225); ctx.restore()
            ctx.restore()
        gas_cloud(ctx, W / 2, oy - 80, 160, 380, t, ease(sep / 140))
    knife(ctx, W / 2 + 30, yk, 300, rot=math.pi / 2 + 0.0, alpha=1 - ease((t - tc - 0.6) / 0.3))
    tm = wt("miles")
    if t > tm: label(ctx, "MILES DE CÉLULAS ROTAS", W / 2, 360, 56, ACCENT, alpha=ease((t - tm) / 0.3))
    tcel = wt("células")
    k = back((t - tcel) / 0.4)
    if k > 0:
        ctx.save(); ctx.translate(W / 2, 1020); ctx.scale(k, k); ctx.translate(-W / 2, -1020)
        cell_grid(ctx, W / 2, 1020, 210, t, broken=ease((t - tcel - 0.2) / 0.4)); ctx.restore()

CELL = (130, 560, 820, 560)
def cell_box(ctx, t, wall=1.0, mixu=0.0):
    x, y, w, h = CELL
    rrect(ctx, x, y, w, h, 60); rgba(ctx, FLESH, 0.95); ctx.fill_preserve(); ctx.set_line_width(12); rgba(ctx, FLESH_D); ctx.stroke()
    if wall > 0:
        ctx.set_line_width(14); rgba(ctx, ONION_D, wall)
        ctx.move_to(W / 2, y + 20)
        for k in range(1, 11): ctx.line_to(W / 2 + (1 - wall) * 30 * (1 if k % 2 else -1), y + 20 + k * (h - 40) / 10)
        ctx.stroke()
    for i, (a, b, ph) in enumerate(CELLP):
        jx = 14 * math.sin(t * 3 + ph * 9); jy = 14 * math.cos(t * 2.6 + ph * 7)
        sx = lerp(x + 80 + a * 230, W / 2 - 40 + a * 60, mixu) + jx; sy = y + 90 + b * (h - 180) + jy
        sulfur(ctx, sx, sy, 34)
        ex = lerp(W / 2 + 90 + a * 230, W / 2 - 10 + b * 70, mixu) - jx; ey = y + 90 + ((b + 0.45) % 1) * (h - 180) - jy
        if i < 6: enzyme(ctx, ex, ey, 40, t, ph=ph)

def s_cells(ctx, t):  # 7.2–11.05
    bg(ctx, t, warm=0.25)
    k = back((t - 7.2) / 0.4)
    ctx.save(); ctx.translate(W / 2, 840); ctx.scale(k, k); ctx.translate(-W / 2, -840); cell_box(ctx, t); ctx.restore()
    ta = wt("azufre")
    if t > ta: label(ctx, "AZUFRE", 330, 470, 54, SULF, alpha=ease((t - ta) / 0.3))
    ten = wt("enzima")
    if t > ten: label(ctx, "ENZIMA", 750, 470, 54, ENZ, alpha=ease((t - ten) / 0.3))
    tsep = wt("separados")
    if t > tsep: label(ctx, "SEPARADOS", W / 2, 1210, 50, WHITE, alpha=ease((t - tsep) / 0.3))
    if t < ta: header(ctx, "DENTRO DE CADA", "CÉLULA", t, 7.25, y=420, size=62)

def s_mix(ctx, t):  # 11.05–15.0
    bg(ctx, t, warm=0.15, green=0.3)
    tm = wt("mezclarse"); u = ease((t - tm) / 0.8)
    ctx.save(); ctx.translate(0, 120 * ease((t - 12.4) / 0.6)); cell_box(ctx, t, wall=1 - u, mixu=u); ctx.restore()
    tg = wt("gas", 12)
    if t > tg:
        a = ease((t - tg) / 0.5)
        gas_cloud(ctx, W / 2, 900, 220, 520, t, a)
        stamp(ctx, "GAS INVISIBLE", W / 2, 640, 70, GAS, t, wt("invisible"), rot=-0.06)
        if t > tg + 0.3: text(ctx, "syn-propanotial-S-óxido", W / 2, 1270, 40, hexc("C8CEE0"), bold=False, alpha=a)
    to = wt("ojos", 13)
    if t > wt("flota"):
        a = ease((t - wt("flota")) / 0.4)
        eye(ctx, W / 2, 430 - 40 * (1 - a), 105, t, red=0.3 * ease((t - to) / 0.5))
        arrow(ctx, W / 2 - 200, 620, W / 2 - 110, 520, GAS, a)
        arrow(ctx, W / 2 + 200, 620, W / 2 + 110, 520, GAS, a)

def s_eye(ctx, t):  # 15.0–20.8
    bg(ctx, t, warm=0.2)
    ti = wt("irritante"); tg = wt("glándulas"); tl = wt("lágrimas");
    red = ease((t - ti) / 0.4); tears = ease((t - tl) / 0.4)
    gas_cloud(ctx, W / 2, 1250, 300, 480, t, 1 - 0.7 * tears)
    shake = 6 * math.sin(t * 40) * red * (1 - tears)
    eye(ctx, W / 2 + shake, 860, 300, t, red=red * (1 - 0.4 * tears), squint=0.35 * red * (1 - 0.5 * tears), tears=tears, look=0.15 * math.sin(t * 2))
    if t > ti:
        for k, (zx, zy, rr) in enumerate(((190, 640, -0.4), (890, 650, 0.4), (170, 1060, 0.3), (900, 1050, -0.3))):
            zap(ctx, zx, zy, 70 * back((t - ti - k * 0.08) / 0.3), alpha=1 - tears * 0.8, rot=rr)
        stamp(ctx, "¡IRRITANTE!", W / 2, 420, 72, RED, t, ti, rot=-0.08)
    if t > tg:
        a = ease((t - tg) / 0.35)
        gland(ctx, W / 2 + 220, 560, 95 * back((t - tg) / 0.4), a, pulse=t)
        if t < tl: label(ctx, "GLÁNDULA LAGRIMAL", W / 2, 1180, 52, PINK, alpha=a)
        arrow(ctx, W / 2 + 230, 640, W / 2 + 200, 720, PINK, a)
    if t > tl: label(ctx, "¡LÁGRIMAS PARA LAVARLO!", W / 2, 1180, 52, TEAR, alpha=tears)

def s_weapon(ctx, t):  # 20.8–25.45
    bg(ctx, t, warm=0.1, green=0.35)
    stamp(ctx, "ARMA QUÍMICA", W / 2, 400, 82, GAS, t, wt("arma"), rot=-0.07)
    gas_cloud(ctx, W / 2, 900, 320, 480, t, 0.9)
    onion(ctx, W / 2, 860 + 8 * math.sin(t * 4), 200, t, face=3)
    ta = wt("animales"); tc = wt("coman")
    if t > ta - 0.4:
        if t < tc:
            bx = lerp(-200, 250, ease((t - ta + 0.4) / 1.0)); d = 1
        else:
            bx = lerp(260, -250, ease((t - tc - 0.15) / 0.6)); d = -1
        bug(ctx, bx, 1110, 105, t, d=d)
    if t > tc:
        cross(ctx, 330, 980, 60 * back((t - tc) / 0.3))
        label(ctx, "¡NO ME COMAS!", W / 2, 1220, 52, WHITE, alpha=ease((t - tc) / 0.3))

def s_year(ctx, t):  # 25.45–31.75
    bg(ctx, t, warm=0.15)
    header(ctx, "LO MÁS", "LOCO...", t, wt("loco"), y=330, size=90)
    te = wt("enzima", 27)
    qa = ease((t - 25.5) / 0.3) * (1 - ease((t - te) / 0.25))
    if qa > 0:
        q = 1 + 0.08 * math.sin(t * 8)
        ctx.save(); ctx.translate(W / 2, 720); ctx.scale(q, q); text(ctx, "?", 0, 0, 420, ACCENT, stroke=18, alpha=qa); ctx.restore()
    k = back((t - te) / 0.4)
    if k > 0:
        ctx.save(); ctx.translate(W / 2, 700); ctx.scale(k, k)
        glow(ctx, 0, 0, 260, ENZ, 0.35); enzyme(ctx, 0, 0, 150, t)
        for j in range(5):
            u = (t * 0.7 + j / 5) % 1
            gas_cloud(ctx, 120 + u * 120, -40 - u * 80, 30, 60, t + j, 0.6, n=4)
        ctx.restore()
        label(ctx, "LA ENZIMA DEL LLANTO", W / 2, 910, 52, ENZ, alpha=ease((t - te) / 0.3))
    td = wt("descubrió"); t2 = wt("dos", 30.9)
    if t > td:
        u = ease((t - td) / (t2 - td)); yr = 2002 if t >= t2 else int(lerp(1900, 2002, u))
        a = ease((t - td) / 0.3)
        if t >= t2: burst(ctx, W / 2, 1130, 140 * back((t - t2) / 0.3), 12, ACCENT, 0.3, rot=t * 0.5)
        counter_box(ctx, W / 2, 1130, yr, "", a, color=ACCENT if t >= t2 else WHITE, size=150)
        if t < t2: text(ctx, "DESCUBIERTA EN...", W / 2, 1010, 44, hexc("C8CEE0"), alpha=a)

def s_japan(ctx, t):  # 31.75–38.55
    bg(ctx, t, warm=0.2)
    tg = wt("ganaron"); tf = 31.8
    m = ease((t - tg) / 0.5)
    fy = lerp(700, 430, m); fw = lerp(420, 230, m) * back((t - tf) / 0.4)
    jp_flag(ctx, W / 2, fy, fw, 1.0, t)
    tj = wt("japonesa")
    if t > wt("científicos") and t < tg + 0.2:
        label(ctx, "CIENTÍFICOS DE", W / 2, 920, 50, WHITE, alpha=ease((t - wt("científicos")) / 0.3) * (1 - m))
    if t > tj and t < tg + 0.4:
        label(ctx, "UNA EMPRESA JAPONESA", W / 2, 1020, 56, ACCENT, alpha=ease((t - tj) / 0.3) * (1 - m))
    if t > tg:
        burst(ctx, W / 2, 800, 260 * back((t - tg) / 0.4), 14, GOLD, 0.22, rot=t * 0.4)
        trophy(ctx, W / 2, 800, 170 * back((t - tg) / 0.45))
    ti = wt("ig")
    if t > ti:
        label(ctx, "PREMIO IG NOBEL 2013", W / 2, 1100, 58, GOLD, alpha=ease((t - ti) / 0.3))
    tn = wt("nobel", 37)
    stamp(ctx, "EL NOBEL DE LO RARO", W / 2, 1230, 50, PINK, t, tn, rot=-0.05)

def s_tearless(ctx, t):  # 38.55–44.7
    bg(ctx, t, warm=0.15, green=0.15)
    tv = wt("veinte"); tc = wt("creó"); tl = wt("llorar", 44)
    m = ease((t - tc) / 0.5)
    if t < tc + 0.5:
        a = ease((t - 38.6) / 0.3) * (1 - m)
        u = ease((t - tv) / 1.2); n = int(lerp(0, 20, u)) if t > tv else 0
        ctx.save(); ctx.translate(0, -120 * m)
        clock(ctx, W / 2, 640, 150, t * 3, alpha=a)
        counter_box(ctx, W / 2, 920, f"+{n}", "AÑOS", a, color=ACCENT, size=130)
        if t > wt("pruebas"): label(ctx, "DE PRUEBAS", W / 2, 1080, 54, WHITE, alpha=ease((t - wt("pruebas")) / 0.3) * (1 - m))
        ctx.restore()
    if t > tc:
        k = back((t - tc) / 0.5)
        glow(ctx, W / 2, 800, 330, GAS, 0.25 * k)
        for j in range(6):
            a = j * math.pi / 3 + t * 0.8
            sparkle(ctx, W / 2 + 280 * math.cos(a), 780 + 260 * math.sin(a), 30 + 10 * math.sin(t * 6 + j), k)
        onion(ctx, W / 2, 800 + 6 * math.sin(t * 4), 200 * k, t, face=2)
        header(ctx, "CEBOLLA", "SIN LÁGRIMAS", t, tc + 0.3, y=380, size=78, c2=GAS)
    if t > tl:
        check(ctx, W / 2 + 230, 1060, 70 * back((t - tl) / 0.3))
        label(ctx, "NO TE HACE LLORAR", W / 2 - 40, 1180, 52, WHITE, alpha=ease((t - tl) / 0.3))

def s_tip(ctx, t):  # 44.7–52.5
    bg(ctx, t, warm=0.25)
    tt = wt("truco")
    header(ctx, "TRUCO DE", "COCINA", t, tt, y=330, size=84)
    tf = wt("enfría"); tk = wt("cuchillo"); tr = wt("rompes", 49); tg = wt("gas", 51.5)
    m = ease((t - tf) / 0.45); fr = ease((t - tf - 0.2) / 0.6)
    ox, oy, osz = lerp(W / 2, 290, m), lerp(780, 700, m), lerp(200, 120, m) * back((t - 44.75) / 0.4)
    glow(ctx, ox, oy, 2 * osz, mixc(ACCENT, ICE, m), 0.3)
    if t < tf:
        for j in range(5):
            a = j * 2 * math.pi / 5 + t * 0.9
            sparkle(ctx, ox + 290 * math.cos(a), oy + 270 * math.sin(a), 28 + 8 * math.sin(t * 6 + j), ease((t - 45.0) / 0.3))
    onion(ctx, ox, oy, osz, t, frost=fr)
    if t > tf:
        label(ctx, "FRÍA", 290, 940, 56, ICE, alpha=ease((t - tf) / 0.3))
    if t > tk:
        k = back((t - tk) / 0.4)
        knife(ctx, 720, 700, 170 * k, rot=-0.6, shine=(t - tk) * 0.9)
        label(ctx, "AFILADO", 790, 940, 56, STEEL, alpha=ease((t - wt("afilado")) / 0.3) if t > wt("afilado") else 0)
    if t > tr:
        a = ease((t - tr) / 0.4)
        arrow(ctx, W / 2, 1010, W / 2, 1120, ACCENT, a, w=14, head=40)
        label(ctx, "MENOS CÉLULAS ROTAS", W / 2, 1170, 50, WHITE, alpha=a)
    if t > tg:
        label(ctx, "= MENOS GAS", W / 2, 1255, 56, GAS, alpha=ease((t - tg) / 0.3))

def s_ask(ctx, t):  # 52.5–57.5
    bg(ctx, t, warm=0.25)
    header(ctx, "¿TÚ", "LLORAS?", t, wt("tú"), y=340, size=110, c2=TEAR)
    k = back((t - 52.55) / 0.4)
    onion(ctx, W / 2, 760 + 6 * math.sin(t * 5), 190 * k, t, face=1)
    tc = wt("comenta")
    for j, (s, x, c) in enumerate((("SÍ", 350, TEAR), ("NO", 730, GAS))):
        kk = back((t - 53.4 - j * 0.15) / 0.35)
        if kk > 0:
            ctx.save(); ctx.translate(x, 1100); ctx.scale(kk, kk)
            rrect(ctx, -120, -60, 240, 120, 60); rgba(ctx, c); ctx.fill(); text(ctx, s, 0, 0, 70, NAVY); ctx.restore()
    if t > tc: bubble_icon(ctx, W / 2, 1235, 50 * back((t - tc) / 0.35))

def s_end(ctx, t):  # END_START–fin
    T0 = END_START
    bg(ctx, t, warm=0.2)
    a = ease((t - T0) / 0.5)
    for k in range(6): onion(ctx, 115 + k * 170, 1560 + 12 * math.sin(t * 3 + k), 62 * a, t, face=2 if k % 2 else 0)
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

END_START = 57.5
SCENES = [(0.0, s_hook), (4.2, s_cut), (7.2, s_cells), (11.05, s_mix), (15.0, s_eye), (20.8, s_weapon), (25.45, s_year),
          (31.75, s_japan), (38.55, s_tearless), (44.7, s_tip), (52.5, s_ask), (END_START, s_end)]
HOOK_END = 2.25
EMPH = {"CEBOLLA", "GAS", "LLORAR", "CÉLULAS", "AZUFRE", "ENZIMA", "INVISIBLE", "OJOS", "LÁGRIMAS", "ARMA", "QUÍMICA", "ANIMALES",
        "LOCO", "DOS", "MIL", "JAPONESA", "IG", "NOBEL", "RARO", "VEINTE", "AÑOS", "TRUCO", "ENFRÍA", "AFILADO", "MENOS", "LOGIDATOS"}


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
