import math
import cairo
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly

A = Actor("megaterio")
ENVR = "grass"


def sloth_tree(ctx, t, u, T):
    bg(ctx, t, "jungle", 0)
    # arriba: perezoso actual colgado del árbol (tachado); abajo: megaterio en el suelo (bien)
    Wd.tree(ctx, 300, GROUND, 1.6, "broad", hexc("#3E7A40"), t)
    ctx.move_to(130, 740); ctx.line_to(560, 760); stroke(ctx, 22, hexc("#5A3A22"))
    sx, sy = 340, 770 + 6 * math.sin(t * 1.5)
    for dx in (-40, 40):
        ctx.move_to(sx + dx, 755); ctx.line_to(sx + dx * 0.8, sy + 20); stroke(ctx, 16, hexc("#9A8064"))
    ellipse(ctx, sx, sy + 40, 80, 45); fill(ctx, hexc("#9A8064"))
    ellipse(ctx, sx + 70, sy + 30, 34, 30); fill(ctx, hexc("#C9B49A"))
    ellipse(ctx, sx + 80, sy + 28, 10, 7); fill(ctx, hexc("#3A2A1E"))
    Wd.xmark(ctx, sx, sy + 20, 90, ease((u - 0.25) * 3))
    s = A.fit(w=520, h=380)
    A.draw(ctx, 760, GROUND, s, t, walk=0.4, blink=blink(t))
    Wd.check(ctx, 760, 700, 60, ease((u - 0.55) * 3))
    finish(ctx)


def rear_up(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    Wd.tree(ctx, 820, GROUND, 2.0, "broad", hexc("#3E7A40"), t)
    s = A.fit(w=600, h=420)
    r = 1.05 * ease((u - 0.15) * 2.2)
    A.draw(ctx, 470, GROUND, s, t, rear=r, pitch=-0.2, mouth=max(0, math.sin(t * 8)) * 0.5 * r, blink=blink(t))
    Wd.leaf_cluster(ctx, 740, 610, 90 * (1 - 0.4 * ease((u - 0.6) * 3)), t=t)
    finish(ctx)


def elephant_too(ctx, t, u, T, layer):
    if layer == "back":
        Wd.elephant(ctx, 860, GROUND, 330, t=t, facing=-1)


SCENES = [
    intro(A, ENVR, w=620),
    seq(size(A, ENVR, dim="len", refs=("human",), real=6.0), weight(A, ENVR, n=1, vs="elephant")),
    sloth_tree,
    rear_up,
    focus(A, "legs", ENVR, zoom=2.2, cam=(0.5, 0.5), ring_r=170, state={"walk": lambda t, u: 0.6}),
    eat(A, ENVR, "branches", w=600),
    extinct(A, ENVR, cause="hunters", w=520),
    end_q(A, ENVR, w=520, extra=elephant_too),
]
