import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly, Swimmer
from catalog2d import CAT

A = Actor("dunkleosteus")
ENVR = "deep"
p = dict(CAT["dunkleosteus"][1]); p["length"] = 1.0
BIG = Actor("dunk-grande", Swimmer(**p), dict(len=9))


def helmet(ctx, t, u, T, pp, s, a):
    k = ease((u - 0.3) * 3)
    for i in range(6):
        Wd.sparkle(ctx, pp[0] - 60 + i * 30, pp[1] - 80 + 20 * math.sin(i), 18 * k, k)


def bite(ctx, t, u, T, pp, s, a):
    if math.sin(t * 6) > 0.9:
        Wd.shake_lines(ctx, pp[0] + 60, pp[1] + 20, 60, t)
    for i in range(3):
        Wd.sparkle(ctx, pp[0] + 30 + i * 25, pp[1] + 30, 14 * abs(math.sin(t * 6)), 1.0)


def size_then(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    ppm = 900 / 10.0
    k = ease((u - 0.4) * 3)
    BIG.draw(ctx, W / 2, 760, 9 * ppm / BIG.uw, t, swim=0.4, alpha=0.35 * (1 - k) + 0.001)
    A.draw(ctx, W / 2 - 150, 1000, 4 * ppm / A.uw, t, swim=0.5, blink=blink(t))
    Wd.human(ctx, W / 2 + 280, 1120, 1.75 * ppm, t=t, pose="wave")
    Wd.xmark(ctx, W / 2 + 200, 640, 60, k)
    finish(ctx)


def extinction(ctx, t, u, T):
    bg(ctx, t, ENVR, 0, "sunset")
    for i in range(6):
        x = 150 + i * 160; y = 700 + 90 * math.sin(i * 2)
        Wd.fish_small(ctx, x, y + 150 * ease(u), 1.0, t * (1 - ease(u)), col="#8A9AA0", facing=1 if i % 2 else -1)
    extinct(A, ENVR, mood="sunset", w=520)(ctx, t, u, T)


SCENES = [
    seq(intro(A, ENVR, dir=-1), timeline(A, 360, env=ENVR, mood=None)),
    focus(A, "head", ENVR, effect=helmet, zoom=1.8, cam=(0.42, 0.52), ring_r=170),
    focus(A, "mouth", ENVR, zoom=2.4, cam=(0.42, 0.52), ring_r=110, state={"mouth": lambda t, u: abs(math.sin(t * 6))}),
    focus(A, "mouth", ENVR, effect=bite, zoom=1.6, cam=(0.42, 0.52), ring=False, state={"mouth": lambda t, u: max(0, math.sin(t * 6))}),
    size_then,
    seq(eat(A, ENVR, "fish", w=640), roar(A, ENVR, waves=False, w=700)),
    extinction,
    end_q(A, ENVR),
]
