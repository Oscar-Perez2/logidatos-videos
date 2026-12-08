import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly, Quad

A = Actor("alce-irlandes")
ENVR = "forest"


def antler_span(ctx, t, u, T, p, s, a):
    k = ease((u - 0.25) * 2)
    Wd.measure_h(ctx, p[0] - 0.7 * s * 0.8, p[0] + 0.25 * s * 0.8, p[1] - 0.55 * s * 0.8, k, col=(1, 0.85, 0.2, 1))


def regrow(ctx, t, u, T):
    bg(ctx, t, ENVR, 0, "dawn" if u < 0.5 else None)
    from catalog2d import CAT
    p = dict(CAT["alce-irlandes"][1])
    span = 0.8 * (ease((u - 0.1) * 3) * (1 - ease((u - 0.35) * 6)) + ease((u - 0.55) * 2.2))
    p["extras"] = [("antlers", dict(span=max(0.02, span))), ("mane", dict(c="#6B4E33"))]
    an = Quad(**p)
    s = A.fit(w=600, h=640)
    ctx.save(); ctx.translate(W / 2, GROUND); ctx.scale(s, s); ctx.translate(-A.cx(), 0); an.draw(ctx, t, blink=blink(t)); ctx.restore()
    if 0.33 < u < 0.55:
        Wd.bones(ctx, W / 2 + 280, GROUND - 20, 30)
    Wd.clock(ctx, 900, 620, 60, t, speed=10)
    finish(ctx)


def not_moose(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s = A.fit(w=460, h=520)
    A.draw(ctx, 300, GROUND, s, t, blink=blink(t))
    Wd.blob_animal(ctx, 820, GROUND, 300, "moose", t=t)
    Wd.xmark(ctx, 820, 900, 120, ease((u - 0.2) * 3))
    a = ease((u - 0.55) * 3)
    if a > 0:
        Wd.grad_v(ctx, 520, 760, "#4E8FB8", "#4E8FB8", 620, 1020)
        Wd.world_map(ctx, (-8, 53, 28, 820, 640), ["Ireland"], t=t, y0=520, y1=760) if False else None
        Wd.xmark(ctx, 820, 640, 60, a, col="#F2C230")
    finish(ctx)


def range_map(ctx, t, u, T, v):
    pass


SCENES = [
    intro(A, ENVR),
    focus(A, "head", ENVR, effect=antler_span, zoom=1.25, cam=(0.6, 0.62), ring=False),
    size(A, ENVR, dim="h", refs=("human",), real=2.1),
    regrow,
    seq(not_moose, map_scene(["Ireland", "europe", "Russia"], "eurasia", pins=[(-8, 53), (60, 55)])),
    eat(A, ENVR, "grass", w=600),
    seq(map_scene(["Russia"], "siberia", pins=[(80, 60)]), extinct(A, "snow")),
    end_q(A, ENVR, w=600),
]
