import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly

A = Actor("deinotherium")
ENVR = "savanna"


def tusks(ctx, t, u, T, p, s, a):
    k = ease((u - 0.3) * 3)
    Wd.arrow(ctx, p[0] + 160, p[1] - 40, p[0] + 140, p[1] + 200, k, col=(1, 0.85, 0.2, 1), w=10, curve=-0.4)


def strip(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    Wd.tree(ctx, 820, GROUND, 1.9, "acacia", hexc("#5E8A3A"), t)
    s = A.fit(w=600, h=600)
    pull = math.sin(t * 3)
    A.draw(ctx, 440, GROUND, s, t, pitch=0.25 + 0.15 * pull, blink=blink(t))
    for i in range(int(6 * ease(u))):
        ctx.move_to(560 + i * 40, GROUND); ctx.line_to(600 + i * 40, GROUND - 20); stroke(ctx, 8, hexc("#6E4A2A"))
    finish(ctx)


def trunk(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s = A.fit(w=460, h=520)
    A.draw(ctx, 300, GROUND, s, t, blink=blink(t))
    Wd.elephant(ctx, 820, GROUND, 330, t=t, facing=-1)
    k = ease((u - 0.3) * 3)
    mx, my = A.to_screen(A.part("mouth"), 300, GROUND, s)
    Wd.ring_pulse(ctx, mx + 20, my + 60, 80 * k + 1, t)
    finish(ctx)


SCENES = [
    seq(intro(A, ENVR), related(A, "giraffe", rel="no_es", env=ENVR, other_scale=1) if False else intro(A, ENVR, enter=False)),
    size(A, ENVR, dim="h", refs=("human", "elephant"), real=4.0),
    focus(A, "mouth", ENVR, effect=tusks, zoom=1.8, cam=(0.4, 0.5), ring=False),
    strip,
    trunk,
    map_scene(["africa", "europe", "India"], "africa_eurasia", pins=[(30, 0), (15, 48), (78, 22)], A=A, icon_at=(20, 10)),
    extinct(A, ENVR),
    end_q(A, ENVR, w=560, extra=lambda ctx, t, u, T, l: Wd.elephant(ctx, 900, GROUND, 260, t=t, facing=-1) if l == "back" else None),
]
