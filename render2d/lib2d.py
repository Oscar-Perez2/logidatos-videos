"""Utilidades 2D (cairo) compartidas por todas las escenas de LogiDatos."""
import math, random
import cairo

W, H = 1080, 1920
TAU = math.pi * 2

def hexc(h, a=1.0):
    h = h.lstrip("#")
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)


def mix(c1, c2, k):
    return tuple(c1[i] * (1 - k) + c2[i] * k for i in range(4))


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def ellipse(ctx, cx, cy, rx, ry, rot=0.0):
    rx = max(abs(rx), 1e-4); ry = max(abs(ry), 1e-4)
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(rot); ctx.scale(rx, ry)
    ctx.new_sub_path(); ctx.arc(0, 0, 1, 0, TAU); ctx.restore()


def fill(ctx, c):
    ctx.set_source_rgba(*c); ctx.fill()


# ---------------------------------------------------------------- fondos
RNG = random.Random(7)
SPECKS = [(RNG.random(), RNG.random(), RNG.uniform(1.5, 4.5), RNG.uniform(0.2, 1)) for _ in range(90)]
PLANTS = [(RNG.uniform(-0.1, 1.1), RNG.uniform(0.75, 1.0), RNG.uniform(160, 420), RNG.random()) for _ in range(26)]
ROCKS = [(RNG.uniform(0, 1), RNG.uniform(40, 110)) for _ in range(9)]
BUBBLES = [(RNG.uniform(0.05, 0.95), RNG.uniform(0, 1), RNG.uniform(6, 20), RNG.uniform(0.6, 1.4)) for _ in range(22)]


def water_bg(ctx, t, pan=0.0, top="#4FB3A5", bot="#0D3442", ray_col=(1, 1, 0.92), ground=1350, warm=0.0):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *hexc(top)); g.add_color_stop_rgba(1, *hexc(bot))
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    # rayos de luz
    for i in range(6):
        x0 = (i * 230 - pan * 0.2 + 60 * math.sin(t * 0.5 + i)) % (W + 400) - 200
        ctx.move_to(x0, -20); ctx.line_to(x0 + 90, -20)
        ctx.line_to(x0 + 380 + 40 * math.sin(t * 0.7 + i), H * 0.8); ctx.line_to(x0 + 170, H * 0.8)
        ctx.close_path()
        gr = cairo.LinearGradient(0, 0, 0, H * 0.8)
        gr.add_color_stop_rgba(0, *ray_col, 0.16); gr.add_color_stop_rgba(1, *ray_col, 0.0)
        ctx.set_source(gr); ctx.fill()
    # partículas
    for (sx, sy, r, d) in SPECKS:
        x = (sx * W - pan * 0.35 * d + 15 * math.sin(t * 0.6 + sx * 9)) % W
        y = (sy * H - t * 12 * d) % H
        ellipse(ctx, x, y, r, r); fill(ctx, (1, 1, 0.95, 0.12 + 0.18 * d))
    # plantas lejanas
    def plants(layer, col, par, hk):
        for (px, py, ph, s) in PLANTS[layer::2]:
            x = (px * W * 1.3 - pan * par) % (W + 300) - 150
            base = ground + 30 - (1 - py) * 120 * (1 - layer)
            hh = ph * hk
            sway = 30 * math.sin(t * 1.1 + s * 6)
            ctx.move_to(x - 14, base)
            ctx.curve_to(x - 10 + sway * 0.3, base - hh * 0.4, x + sway * 0.7 - 12, base - hh * 0.7, x + sway, base - hh)
            ctx.curve_to(x + sway * 0.7 + 12, base - hh * 0.7, x + 10 + sway * 0.3, base - hh * 0.4, x + 14, base)
            ctx.close_path(); fill(ctx, col)
    plants(0, mix(hexc("#1F5E4E"), hexc("#000000"), 0.15 + 0.3 * warm), 0.4, 1.25)
    # fondo lodoso
    ctx.move_to(0, H)
    for i in range(0, W + 60, 60):
        ctx.line_to(i, ground + 18 * math.sin(i * 0.011 + pan * 0.004) + 10 * math.sin(i * 0.03))
    ctx.line_to(W, H); ctx.close_path(); fill(ctx, mix(hexc("#2E4A33"), hexc("#3A1F24"), warm))
    for (rx, rs) in ROCKS:
        x = (rx * W * 1.4 - pan * 0.8) % (W + 300) - 150
        ellipse(ctx, x, ground + 40, rs, rs * 0.55); fill(ctx, mix(hexc("#46634A"), hexc("#5A3236"), warm))
    plants(1, mix(hexc("#2F8A5A"), hexc("#7A4A2A"), warm), 0.9, 0.9)


def bubbles(ctx, t, n=22, speed=1.0):
    ctx.set_line_width(3)
    for (bx, by, r, s) in BUBBLES[:n]:
        y = (by * H - t * 140 * s * speed) % (H + 100) - 50
        x = bx * W + 18 * math.sin(t * 2 * s + bx * 10)
        ellipse(ctx, x, y, r, r)
        ctx.set_source_rgba(1, 1, 1, 0.55); ctx.stroke()
        ellipse(ctx, x - r * 0.35, y - r * 0.35, r * 0.25, r * 0.25); fill(ctx, (1, 1, 1, 0.7))


def vignette(ctx, k=0.55):
    g = cairo.RadialGradient(W / 2, H * 0.45, H * 0.25, W / 2, H * 0.45, H * 0.75)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, k)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()


def sparkle(ctx, x, y, r, a):
    ctx.move_to(x, y - r); ctx.line_to(x + r * 0.22, y - r * 0.22); ctx.line_to(x + r, y)
    ctx.line_to(x + r * 0.22, y + r * 0.22); ctx.line_to(x, y + r); ctx.line_to(x - r * 0.22, y + r * 0.22)
    ctx.line_to(x - r, y); ctx.line_to(x - r * 0.22, y - r * 0.22); ctx.close_path()
    fill(ctx, (1, 0.97, 0.75, a))


def heart(ctx, x, y, s, col):
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(0, 0.35)
    ctx.curve_to(-0.6, -0.1, -0.35, -0.65, 0, -0.3)
    ctx.curve_to(0.35, -0.65, 0.6, -0.1, 0, 0.35)
    ctx.restore(); fill(ctx, col)


def blink_at(t, every=2.7, off=0.4):
    return ((t + off) % every) < 0.13


def place(ctx, x, y, s, facing=1, rot=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s * facing, s)


# ---------------------------------------------------------------- escenas
