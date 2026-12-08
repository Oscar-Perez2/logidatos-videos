import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly

A = Actor("moa")
ENVR = "forest"


def no_wings(ctx, t, u, T, p, s, a):
    k = ease((u - 0.3) * 3)
    Wd.xmark(ctx, p[0] + 10, p[1], 70, k)
    if k > 0:
        ctx.save(); ctx.translate(850, 680); ctx.scale(max(k, 0.001), max(k, 0.001))
        ellipse(ctx, 0, 0, 120, 110); fill(ctx, (1, 1, 1, 0.92))
        ctx.move_to(-70, 10); ctx.line_to(70, -10); stroke(ctx, 14, hexc("#E8E0CC"))
        Wd.xmark(ctx, 0, 0, 70, k)
        ctx.restore()


def eagle(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s = A.fit(w=440, h=700)
    A.draw(ctx, 330, GROUND, s, t, blink=blink(t), walk=0.4 * ease((u - 0.5) * 3), speed=3)
    k = ease(u * 1.5)
    x = 1100 - 400 * k; y = 300 + 300 * k
    ctx.save(); ctx.translate(x, y); ctx.rotate(0.3)
    Wd.blob_animal(ctx, 0, 0, 260, "eagle", t=t)
    ctx.restore()
    finish(ctx)


def door_end(ctx, t, u, T, layer):
    if layer == "back":
        Wd.door(ctx, 760, GROUND, 2.1 * A.fit(w=480, h=640) * A.uh / 3.6 * 0.9 / A.uh * 3.6 / 3.6 * 1.0)


SCENES = [
    seq(intro(A, ENVR, w=460), map_scene(["New Zealand"], "new_zealand", pins=[(172, -42)], A=A, icon_at=(165, -45))),
    size(A, ENVR, dim="h", refs=("human", "door"), real=3.6),
    weight(A, ENVR, n=3, vs="human"),
    focus(A, "body", ENVR, effect=no_wings, zoom=1.6, cam=(0.45, 0.55), ring=False),
    eat(A, ENVR, "fruit", w=420, food_col="#C0392B"),
    eagle,
    extinct(A, ENVR, cause="hunters", w=420),
    end_q(A, ENVR, w=420),
]
