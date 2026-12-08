import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly, Quad
from catalog2d import CAT

A = Actor("diprotodon")
p = dict(CAT["diprotodon"][1]); p["extras"] = [("pouch", dict(baby=True))]
MOM = Actor("diprotodon-mama", Quad(**p), CAT["diprotodon"][2])
ENVR = "desert"


def pouch(ctx, t, u, T, p_, s, a):
    Wd.heart(ctx, p_[0] + 160, p_[1] - 160, 60 * ease((u - 0.3) * 3), "#FF5A7A")
    Wd.blob_animal(ctx, 880, GROUND, 230, "kangaroo", t=t)


def tracks(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    for i in range(10):
        k = ease((u * 1.4 - i * 0.08) * 4)
        if k <= 0: continue
        x = 100 + i * 95; y = GROUND + 60 + (i % 2) * 70
        Wd.footprint(ctx, x, y, 34, a=0.8 * k, col="#7A5A3A", toes=5)
    Wd.scientist(ctx, 900, GROUND + 20, 300, t=t, facing=-1, tool="magnifier")
    Wd.map_pin(ctx, 540, 700, 1.0, t, drop=ease((u - 0.3) * 3))
    finish(ctx)


SCENES = [
    seq(intro(A, ENVR), map_scene(["Australia"], "australia", pins=[(134, -27)], A=A)),
    seq(related(A, "pig", rel="si_es", env=ENVR, other_scale=280, other_y=None), weight(A, ENVR, n=3, vs="car")),
    seq(related(A, "wombat", rel="pariente", env="forest", other_scale=200), related(A, "koala", rel="pariente", env="forest", other_scale=200)),
    focus(MOM, "belly", ENVR, effect=pouch, zoom=1.3, cam=(0.45, 0.55), ring=False),
    eat(A, ENVR, "branches", w=600),
    tracks,
    extinct(A, ENVR, cause="hunters"),
    end_q(A, ENVR, extra=lambda ctx, t, u, T, l: Wd.car(ctx, 640, GROUND + 40, 420) if l == "back" else None),
]
