import math
import cairo
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly

A = Actor("braquiosaurio")
ENVR = "jungle"


def giraffe_like(ctx, t, u, T):
    bg(ctx, t, "savanna", 0)
    s = A.fit(w=520, h=640)
    A.draw(ctx, 340, GROUND, s, t, blink=blink(t))
    Wd.blob_animal(ctx, 840, GROUND, 330, "giraffe", t=t)
    k = ease((u - 0.25) * 3)
    # flechas en patas delanteras
    fx, fy = A.to_screen((0.25, -0.3), 340, GROUND, s)
    Wd.measure_v(ctx, fx + 70, GROUND, GROUND - 0.85 * A.an.p["leg"] * s * A.an.p["legf"], k, col=(1, 0.85, 0.2, 1))
    hx, hy = A.to_screen((-0.3, -0.3), 340, GROUND, s)
    Wd.measure_v(ctx, hx - 80, GROUND, GROUND - 0.85 * A.an.p["leg"] * s, k, col=(1, 1, 1, 1))
    Wd.measure_v(ctx, 930, GROUND, GROUND - 230, k, col=(1, 0.85, 0.2, 1))
    finish(ctx)


def nostrils(ctx, t, u, T, p, s, a):
    for i in range(5):
        k = (t * 0.9 + i / 5) % 1
        ellipse(ctx, p[0] + 10 * math.sin(i * 3), p[1] - 40 - 180 * k, 18 + 40 * k, 14 + 30 * k); fill(ctx, (1, 1, 1, 0.55 * (1 - k)))


def window(ctx, t, u, T):
    bg(ctx, t, "grass", 0)
    Wd.tree(ctx, 380, GROUND, 1.9, "broad", hexc("#3E7A40"), t)
    Wd.building(ctx, 560, GROUND, 4, 160, 440, col="#D9C2A6")
    # ventana del 4º piso con persona
    wx, wy = 650, GROUND - 4 * 160 + 40
    ctx.rectangle(wx, wy, 180, 110); fill(ctx, hexc("#8CB8D0"))
    Wd.human(ctx, wx + 90, wy + 200, 210, t=t, pose="wave", shirt="#E63946")
    ctx.rectangle(wx, wy + 110, 180, 90); fill(ctx, hexc("#D9C2A6"))
    s = (GROUND - wy - 40) / (A.uh * 0.98)
    k = ease(u * 1.5)
    A.draw(ctx, 60 + 200 * k, GROUND, s, t, walk=0.8 * (1 - k), pitch=-0.25, mouth=max(0, math.sin(t * 7)) * 0.4 * k, blink=blink(t))
    finish(ctx)


SCENES = [
    intro(A, ENVR, w=600),
    size(A, ENVR, dim="h", refs=("human", "building"), real=13.0, maxh=700),
    giraffe_like,
    eat(A, ENVR, "leaves", high=True, w=520),
    weight(A, "grass", n=8, vs="elephant"),
    focus(A, "head", ENVR, effect=nostrils, zoom=2.4, cam=(0.45, 0.6)),
    timeline(A, 150, env=ENVR),
    window,
]
