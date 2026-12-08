import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly

A = Actor("paraceratherium")
ENVR = "savanna"


def head_len(ctx, t, u, T, p, s, a):
    Wd.measure_h(ctx, p[0] - 0.1 * s, p[0] + 0.3 * s, p[1] - 0.18 * s, ease((u - 0.25) * 2), col=(1, 0.85, 0.2, 1))


def city(ctx, t, u, T):
    bg(ctx, t, "grass", 300 * u)
    for i, (x, f) in enumerate(((40, 3), (330, 2), (720, 4))):
        Wd.building(ctx, x - 300 * u * 0.5, GROUND, f, 150, 260, col=["#D9C2A6", "#C9D6DF", "#E8D8B0"][i])
    Wd.car(ctx, 700 - 500 * u, GROUND + 30, 260)
    s = (4.8 * 120) / (A.an.p["leg"] + A.an.p["bh"]) / 1.05
    A.draw(ctx, 380 + 200 * u, GROUND, A.fit(w=760, h=820), t, walk=1.0, speed=1.0, blink=blink(t))
    for i in range(3):
        Wd.human(ctx, 860 + i * 70, GROUND + 40, 140, t=t, pose="scared" if u > 0.3 else "stand", shirt=["#E63946", "#3A86FF", "#2BB673"][i], skin=i)
    finish(ctx)


SCENES = [
    intro(A, ENVR),
    seq(size(A, ENVR, dim="h", refs=("human", "giraffe"), real=4.8), weight(A, ENVR, n=3, vs="elephant")),
    related(A, "rhino", rel="pariente", env=ENVR, other_scale=280),
    focus(A, "head", ENVR, effect=head_len, zoom=2.0, cam=(0.45, 0.62), ring=False),
    eat(A, ENVR, "leaves", high=True, w=520),
    map_scene(["Mongolia", "China", "Kazakhstan", "Pakistan"], "asia", pins=[(80, 42)], A=A, icon_at=(90, 35)),
    extinct(A, "desert", cause="climate"),
    city,
]
