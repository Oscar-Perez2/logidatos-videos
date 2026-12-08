import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly

A = Actor("oso-hormiguero")
ENVR = "savanna"


def tongue_measure(ctx, t, u, T, p, s, a):
    k = ease((u - 0.2) * 2)
    Wd.measure_h(ctx, p[0], p[0] + 0.6 * s * 0.85, p[1] + 80, k, col=(1, 0.85, 0.2, 1))
    Wd.clock(ctx, 900, 640, 60, t, speed=30)


def ant_counter(ctx, t, u, T):
    eat(A, ENVR, "ants", w=640)(ctx, t, u, T)
    n = int(40 * ease(u))
    for i in range(n):
        Wd.ant(ctx, 120 + (i % 10) * 26, 620 + (i // 10) * 26, 1.2, t)


def no_teeth(ctx, t, u, T, p, s, a):
    k = ease((u - 0.3) * 3)
    if k <= 0: return
    ctx.save(); ctx.translate(840, 690); ctx.scale(max(k, 0.001), max(k, 0.001))
    ellipse(ctx, 0, 0, 120, 120); fill(ctx, (1, 1, 1, 0.92))
    for i in range(3):
        poly(ctx, [(-50 + i * 35, -20), (-35 + i * 35, 40), (-20 + i * 35, -20)]); fill(ctx, hexc("#F2ECDC"))
    ctx.restore()
    Wd.xmark(ctx, 840, 690, 80, k)


def blanket(ctx, t, u, T):
    bg(ctx, t, ENVR, 0, "night")
    s = A.fit(w=560, h=400)
    x, y = W / 2, GROUND
    # dormido: cuerpo bajo, cola encima como manta
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ellipse(ctx, 0, -0.25, 0.5, 0.25); fill(ctx, A.an.col)
    k = ease(u * 2)
    ellipse(ctx, -0.05, -0.32 - 0.05 * k, 0.55 * (0.6 + 0.4 * k), 0.3); fill(ctx, darker(A.an.col, 0.12))
    for i in range(10):
        ctx.move_to(-0.5 + i * 0.1, -0.35); ctx.line_to(-0.52 + i * 0.1, -0.05); stroke(ctx, 0.012, darker(A.an.col, 0.3))
    ctx.restore()
    for i in range(3):
        kk = (t * 0.5 + i / 3) % 1
        ctx.move_to(x + 200 + 60 * kk, y - 300 - 150 * kk); ctx.line_to(x + 240 + 60 * kk, y - 300 - 150 * kk)
        ctx.line_to(x + 200 + 60 * kk, y - 260 - 150 * kk); ctx.line_to(x + 240 + 60 * kk, y - 260 - 150 * kk); stroke(ctx, 7, (1, 1, 1, 1 - kk))
    finish(ctx, 0.5)


SCENES = [
    seq(intro(A, ENVR), related(A, "bear", rel="no_es", env=ENVR, other_scale=320)),
    focus(A, "mouth", ENVR, effect=tongue_measure, zoom=1.4, cam=(0.3, 0.55), ring=False, state={"tongue": lambda t, u: 0.5 + 0.5 * abs(math.sin(t * 8))}),
    ant_counter,
    focus(A, "mouth", ENVR, effect=no_teeth, zoom=1.8, cam=(0.3, 0.55), ring_r=90),
    focus(A, "legs", ENVR, zoom=2.0, cam=(0.5, 0.5), ring_r=140, state={"walk": lambda t, u: 0.7}),
    blanket,
    map_scene(["central_america", "south_america"], "americas", pins=[(-60, -10)], A=A, icon_at=(-60, -12)),
    end_q(A, ENVR),
]
