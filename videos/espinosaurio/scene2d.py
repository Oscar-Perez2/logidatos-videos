import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill, water_bg
from animals import stroke, poly

A = Actor("espinosaurio")
TREX = Actor("tiranosaurio")
ENVR = "river"


def longer(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    ppm = 960 / 15.0
    A.draw(ctx, W / 2, 930, 14 * ppm / A.uw, t, blink=blink(t))
    TREX.draw(ctx, W / 2 - 60, GROUND + 10, 12 * ppm / TREX.uw, t, blink=blink(t, 2.5))
    k = ease((u - 0.2) * 2)
    Wd.measure_h(ctx, W / 2 - 7 * ppm, W / 2 + 7 * ppm, 980, k, col=(1, 0.85, 0.2, 1))
    finish(ctx)


def sail(ctx, t, u, T, p, s, a):
    k = ease((u - 0.25) * 2)
    Wd.measure_v(ctx, p[0] + 0.1 * s, p[1] + 0.05 * s, p[1] - 0.45 * s, k, col=(1, 0.85, 0.2, 1))
    Wd.human(ctx, p[0] + 0.35 * s, p[1] + 0.33 * s, 1.75 / 14 * A.uw * s, t=t, pose="wave")


def croc(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s = A.fit(w=860, h=500)
    pp = A.part("head")
    A.draw(ctx, W / 2 - 280, GROUND + 300, s * 1.7, t, blink=blink(t))
    Wd.blob_animal(ctx, 760, 760, 320, "crocodile", t=t)
    Wd.check(ctx, 540, 620, 50, ease((u - 0.4) * 3))
    finish(ctx)


def fishing(ctx, t, u, T):
    water_bg(ctx, t, 300 * u, top="#5E9AB8", bot="#123A4A", ground=1500)
    s = A.fit(w=700, h=460)
    A.draw(ctx, W / 2 - 60, 960, s, t, walk=0.7, mouth=max(0, math.sin(t * 4)) * 0.6, blink=blink(t))
    for i in range(4):
        Wd.fish_small(ctx, 900 - 80 * i - 200 * (u % 0.5), 880 + 60 * (i % 2), 1.0, t, facing=-1, col="#BFD8E8")
    finish(ctx)


def tail_swim(ctx, t, u, T):
    water_bg(ctx, t, 500 * u, top="#5E9AB8", bot="#123A4A", ground=1500)
    s = A.fit(w=760, h=460)
    A.draw(ctx, W / 2 + 60, 960, s, t, tail_sway=0.5 * math.sin(t * 6), blink=blink(t))
    tx, ty = A.to_screen(A.part("tail"), W / 2 + 60, 960, s)
    Wd.ring_pulse(ctx, tx + 140, ty - 30, 120, t)
    finish(ctx)


SCENES = [
    seq(intro(A, ENVR, w=860), longer),
    size(A, ENVR, dim="len", refs=("human", "bus"), real=14.0),
    focus(A, "back", ENVR, effect=sail, zoom=1.3, cam=(0.45, 0.6), ring=False),
    focus(A, "mouth", ENVR, zoom=1.8, cam=(0.42, 0.55), ring_r=130, state={"mouth": lambda t, u: 0.4}),
    fishing,
    tail_swim,
    seq(map_scene(["Egypt", "Morocco", "Algeria", "Libya"], "africa", pins=[(5, 30), (28, 27)], A=A, icon_at=(15, 22)), timeline(A, 95, env=ENVR)),
    end_q(A, ENVR, w=860),
]
