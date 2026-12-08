import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly

A = Actor("casuario")
ENVR = "jungle"


def warn(ctx, t, u, T, layer):
    if layer != "front": return
    a = ease((u - 0.4) * 3)
    if a > 0:
        ctx.save(); ctx.translate(850, 650); ctx.scale(max(a, 0.001), max(a, 0.001))
        poly(ctx, [(0, -100), (105, 80), (-105, 80)]); fill(ctx, hexc("#F2C230"))
        ctx.move_to(0, -35); ctx.line_to(0, 25); stroke(ctx, 16, hexc("#2A2A2A")); ellipse(ctx, 0, 52, 9, 9); fill(ctx, hexc("#2A2A2A"))
        ctx.restore()


def claw(ctx, t, u, T, p, s, a):
    k = ease((u - 0.3) * 3)
    Wd.measure_h(ctx, p[0] - 20, p[0] + 0.12 * s, p[1] + 60, k, col=(1, 0.85, 0.2, 1))
    if k > 0.2:
        ctx.save(); ctx.translate(850, 680); ctx.rotate(-0.4); ctx.scale(k, k)
        poly(ctx, [(-120, 10), (90, -8), (130, 0), (90, 8), (-120, 20)]); fill(ctx, hexc("#C9CED6"))
        ctx.rectangle(-180, 0, 60, 30); fill(ctx, hexc("#5A3A22"))
        ctx.restore()


def seeds(ctx, t, u, T):
    eat(A, ENVR, "fruit", w=460, food_col="#5A3A9A")(ctx, t, u, T)
    for i in range(5):
        k = ease((u - 0.4 - i * 0.08) * 3)
        if k <= 0: continue
        x = 140 + i * 90
        ellipse(ctx, x, GROUND + 10, 8, 6); fill(ctx, hexc("#5A3A22"))
        ctx.move_to(x, GROUND + 5); ctx.line_to(x, GROUND - 70 * k); stroke(ctx, 6, hexc("#3E8A4A"))
        ellipse(ctx, x - 14 * k, GROUND - 70 * k, 16 * k + 1, 8 * k + 1); fill(ctx, hexc("#4E9A4A"))
        ellipse(ctx, x + 14 * k, GROUND - 60 * k, 16 * k + 1, 8 * k + 1); fill(ctx, hexc("#4E9A4A"))


def dad(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s = A.fit(w=420, h=560)
    Wd.nest(ctx, 600, GROUND, 170)
    sit = ease(u * 2) * (1 - ease((u - 0.55) * 3))
    if sit > 0.05:
        A.draw(ctx, 560, GROUND + 60 * sit, s, t, crouch=sit, blink=blink(t))
    else:
        for i in range(3):
            Wd.egg(ctx, 540 + i * 60, GROUND - 10, 70, col="#7AB648", wob=0.05 * math.sin(t * 4 + i))
        A.draw(ctx, 340, GROUND, s, t, blink=blink(t))
        for i in range(2):
            ch = Actor("casuario")
            ctx.save(); ctx.translate(760 + i * 120, GROUND); ctx.scale(110, 110); ctx.translate(-ch.cx(), 0)
            from animals import Biped
            Biped(col="#C9A86A", patc="#5A3A22", pat="stripes", body=(0.45, 0.38), hip_h=0.4, leg_w=0.07, neck=0.2, neck_ang=60, neck_w=0.12, head=(0.2, 0.15),
                  beak="plain", tail=0.15, tail_type="bird", arm=0).draw(ctx, t + i, walk=0.6)
            ctx.restore()
    Wd.heart(ctx, 600, 640, 60 * ease((u - 0.3) * 3), "#FF5A7A")
    finish(ctx)


SCENES = [
    intro(A, ENVR, extra=warn),
    size(A, ENVR, dim="h", refs=("human",), real=1.8),
    focus(A, "legs", ENVR, effect=claw, zoom=2.0, cam=(0.45, 0.48), ring=False),
    focus(A, "head", ENVR, zoom=2.4, cam=(0.5, 0.6), ring_r=110),
    run(A, ENVR, w=460, speed=4.0),
    seeds,
    dad,
    seq(map_scene(["Australia", "Papua New Guinea"], "oceania", pins=[(145, -16), (145, -6)]), end_q(A, ENVR, w=460)),
]
