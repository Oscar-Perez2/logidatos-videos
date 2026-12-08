import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly

A = Actor("anquilosaurio")
TREX = Actor("tiranosaurio")
ENVR = "forest"


def armor(ctx, t, u, T, p, s, a):
    for i in range(10):
        k = ease((u - 0.2 - i * 0.04) * 4)
        x = a[0] - 0.45 * s + i * 0.1 * s
        y = a[1] - A.an.p["leg"] * s - A.an.p["bh"] * s * 0.8
        Wd.sparkle(ctx, x, y, 22 * k, k)


def club(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s = A.fit(w=640, h=460)
    sway = 0.9 * math.sin(t * 4) * ease(u * 3)
    A.draw(ctx, 660, GROUND, s, t, tail_sway=sway, blink=blink(t))
    tx, ty = A.to_screen(A.part("tail"), 660, GROUND, s)
    Wd.bones(ctx, 140, GROUND - 40, 50)
    if math.sin(t * 4) < -0.85:
        Wd.shake_lines(ctx, 160, GROUND - 80, 70, t)
    finish(ctx)


def vs_trex(ctx, t, u, T, layer):
    pass


SCENES = [
    intro(A, ENVR),
    size(A, ENVR, dim="len", refs=("human", "car"), real=7.0),
    focus(A, "back", ENVR, effect=armor, zoom=1.3, cam=(0.5, 0.55), ring=False),
    club,
    focus(A, "eye", ENVR, zoom=3.0, cam=(0.5, 0.55), ring_r=110),
    eat(A, ENVR, "fern", w=620),
    timeline(A, 68, env=ENVR),
    seq(related(A, TREX, rel="vs", env=ENVR, other_scale=TREX.fit(w=480, h=500)), end_q(A, ENVR)),
]
