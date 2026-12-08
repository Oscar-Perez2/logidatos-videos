import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly

A = Actor("triceratops")
TREX = Actor("tiranosaurio")
ENVR = "grass"


def three(ctx, t, u, T, layer):
    if layer != "front": return
    pass


def skull_size(ctx, t, u, T, p, s, a):
    k = ease((u - 0.25) * 2)
    Wd.measure_h(ctx, p[0] - 0.35 * s, p[0] + 0.35 * s, p[1] + 0.3 * s, k, col=(1, 0.85, 0.2, 1))
    Wd.human(ctx, p[0] + 0.55 * s, GROUND + 40, 1.75 / 2.0 * 0.7 * s * 0.9, t=t, pose="wave", shirt="#3A86FF")


def horns(ctx, t, u, T, p, s, a):
    k = ease((u - 0.25) * 2)
    Wd.measure_v(ctx, p[0] + 170, p[1] + 40, p[1] - 0.42 * s, k, col=(1, 0.85, 0.2, 1))


def bitten(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s1 = A.fit(w=480, h=420); s2 = TREX.fit(w=500, h=560)
    a = ease(u * 2)
    TREX.draw(ctx, 800 + 200 * (1 - a), GROUND, s2, t, facing=-1, walk=1 - a, mouth=0.6 + 0.3 * math.sin(t * 6), blink=False)
    A.draw(ctx, 300 - 200 * (1 - a), GROUND, s1, t, pitch=0.3, walk=1 - a, blink=blink(t))
    if u > 0.55:
        k = ease((u - 0.55) * 3)
        ctx.save(); ctx.translate(540, 640); ctx.scale(max(k, 0.001), max(k, 0.001))
        ellipse(ctx, 0, 0, 150, 110); fill(ctx, (1, 1, 1, 0.92))
        Wd.bones(ctx, 0, 10, 60)
        for i in range(4):
            ellipse(ctx, -40 + i * 25, -5 + (i % 2) * 15, 7, 11); fill(ctx, hexc("#5A3A2A"))
        ctx.restore()
    finish(ctx)


SCENES = [
    intro(A, ENVR, extra=three),
    seq(size(A, ENVR, dim="len", refs=("human",), real=9.0), weight(A, ENVR, n=2, vs="elephant")),
    focus(A, "head", ENVR, effect=skull_size, zoom=1.7, cam=(0.45, 0.55), ring=False),
    focus(A, "head", ENVR, effect=horns, zoom=2.0, cam=(0.45, 0.62), ring=False),
    eat(A, ENVR, "fern", w=640),
    bitten,
    timeline(A, 66, env=ENVR),
    related(A, TREX, rel="vs", env=ENVR, other_scale=TREX.fit(w=460, h=540)),
]
