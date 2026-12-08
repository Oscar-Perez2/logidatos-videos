import math
import cairo
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill, water_bg
from animals import stroke, poly

A = Actor("ballena-azul")
ENVR = "ocean"


def big_pass(ctx, t, u, T):
    bg(ctx, t, ENVR, 300 * u)
    s = A.fit(w=1900, h=500)
    x = W + 900 - 1700 * ease(u)
    A.draw(ctx, x, 880, s, t, facing=-1, swim=0.6, blink=blink(t))
    Wd.white_shark(ctx, 160 + 60 * u, 600, 130, t, facing=1)
    finish(ctx)


def length_vs(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s = 960 / A.uw
    A.draw(ctx, W / 2, 760, s, t, swim=0.5, blink=blink(t))
    ppm = 960 / 30.0
    for i in range(2):
        Wd.bus(ctx, 60 + i * 13 * ppm, 1120, 12 * ppm)
    Wd.human(ctx, 60 + 26.5 * ppm, 1120, 1.75 * ppm * 1.6, t=t, pose="wave")
    Wd.measure_h(ctx, W / 2 - 480, W / 2 + 480, 900, ease(u * 1.6))
    finish(ctx)


def heart_scene(ctx, t, u, T, p, s, a):
    k = ease((u - 0.2) * 3)
    beat = 1 + 0.12 * max(0, math.sin(t * 5)) ** 8
    hx, hy = a[0] + 0.12 * s * 0.0 + 80, a[1] + 20
    Wd.heart(ctx, hx, hy, 170 * k * beat, (0.9, 0.15, 0.25, 0.95))
    if k > 0.3:
        Wd.car(ctx, hx + 180, hy + 110, 230 * k, col="#3A86FF")
        ctx.move_to(hx + 150, hy); ctx.line_to(hx + 200, hy + 30); stroke(ctx, 6, (1, 1, 1, 0.8))
        poly(ctx, [(hx + 130, hy - 20), (hx + 170, hy - 40), (hx + 170, hy)]); fill(ctx, (1, 1, 1, 0))


def calls(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s = A.fit(w=560, h=300)
    A.draw(ctx, 260, 880, s, t, swim=0.4, mouth=0.2, blink=blink(t))
    for i in range(6):
        k = (t * 0.6 + i / 6) % 1
        ctx.arc(420, 880, 60 + 900 * k, -0.6, 0.6); stroke(ctx, 10 * (1 - k) + 2, (1, 1, 1, 0.8 * (1 - k)))
    s2 = A.fit(w=300, h=160)
    A.draw(ctx, 930, 700 + 20 * math.sin(t), s2, t, facing=-1, swim=0.4)
    a = ease((u - 0.5) * 3)
    Wd.bubble_q(ctx, 900, 600, 50 * a + 1, a, "!")
    finish(ctx)


def protected(ctx, t, u, T):
    k = ease((u - 0.45) * 3)
    if u < 0.5:
        bg(ctx, t, ENVR, 0)
        Wd.grad_v(ctx, 0, 520, "#9FC8E0", "#5E9AC0")
        Wd.ship(ctx, 700, 470, 120, t)
        s = A.fit(w=560, h=300)
        A.draw(ctx, 400, 820, s, t, swim=1.2, blink=False)
        Wd.xmark(ctx, 700, 380, 90, ease((u - 0.2) * 4))
    else:
        bg(ctx, t, ENVR, 0)
        s = A.fit(w=760, h=300)
        A.draw(ctx, W / 2, 880, s, t, swim=0.5, blink=blink(t))
        # escudo de protección
        ctx.save(); ctx.translate(W / 2, 640); ctx.scale(max(k, 0.001), max(k, 0.001))
        ctx.move_to(0, -110); ctx.curve_to(80, -90, 100, -80, 100, -60); ctx.curve_to(100, 40, 40, 100, 0, 120)
        ctx.curve_to(-40, 100, -100, 40, -100, -60); ctx.curve_to(-100, -80, -80, -90, 0, -110); fill(ctx, hexc("#2BB673"))
        Wd.check(ctx, 0, 0, 55, 1.0, col="#FFFFFF")
        ctx.restore()
        Wd.sparkles(ctx, t, W / 2, 880, 350, n=10, a=k)
    finish(ctx)


def swim_with(ctx, t, u, T):
    bg(ctx, t, ENVR, 100 * u)
    s = A.fit(w=980, h=360)
    A.draw(ctx, W / 2 + 60, 760, s, t, facing=-1, swim=0.5, blink=blink(t))
    Wd.human(ctx, 380 + 80 * math.sin(t * 0.8), 1100, 120, t=t, pose="wave", shirt="#F2C230")
    a = ease((u - 0.2) * 4)
    Wd.bubble_q(ctx, 520, 960, 55 * a + 1, a, "?")
    bubbles(ctx, t, 10)
    finish(ctx)


SCENES = [
    big_pass,
    length_vs,
    weight(A, ENVR, n=8, vs="elephant", an_scale=A.fit(w=420, h=150)),
    focus(A, "body", ENVR, effect=heart_scene, zoom=1.0, cam=(0.5, 0.52), ring=False, base_w=900),
    eat(A, ENVR, "krill", w=800),
    calls,
    protected,
    swim_with,
]
