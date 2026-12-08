import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly

A = Actor("megalania")
ENVR = "desert"


def venom(ctx, t, u, T, p, s, a):
    for i in range(5):
        k = (t * 0.9 + i / 5) % 1
        ellipse(ctx, p[0] + 20 + 20 * math.sin(i * 2), p[1] + 30 + 120 * k, 10, 15); fill(ctx, (0.5, 0.85, 0.2, 1 - k))
    Wd.bubble_q(ctx, 860, 640, 60, ease((u - 0.3) * 3), "?")


def apex(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s = A.fit(w=760, h=400)
    A.draw(ctx, W / 2 - 60, GROUND, s, t, mouth=0.4 + 0.3 * math.sin(t * 5), tongue=0.5 + 0.5 * math.sin(t * 9), blink=False)
    for i, k in enumerate(("kangaroo", "wombat")):
        Wd.blob_animal(ctx, 860 + i * 60, GROUND, 200 - i * 60, k, t=t)
    # corona
    k = ease((u - 0.3) * 3)
    hx, hy = A.to_screen(A.part("head"), W / 2 - 60, GROUND, s)
    ctx.save(); ctx.translate(hx, hy - 90); ctx.scale(max(k, 0.001), max(k, 0.001))
    poly(ctx, [(-50, 0), (-40, -60), (-15, -25), (0, -70), (15, -25), (40, -60), (50, 0)]); fill(ctx, hexc("#F2C230"))
    ctx.restore()
    finish(ctx)


def tail_bal(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s = A.fit(w=760, h=500)
    r = 0.45 * ease((u - 0.2) * 3)
    A.draw(ctx, W / 2 + 60, GROUND, s, t, rear=r, tail_sway=0.0, blink=blink(t))
    tx, ty = A.to_screen(A.part("tail"), W / 2 + 60, GROUND, s)
    Wd.ring_pulse(ctx, tx + 120, GROUND - 40, 110, t)
    finish(ctx)


SCENES = [
    seq(intro(A, ENVR), map_scene(["Australia"], "australia", pins=[(140, -25)], A=A)),
    size(A, ENVR, dim="len", refs=("human",), real=5.5),
    related(A, "komodo", rel="pariente", env=ENVR, other_scale=210),
    focus(A, "mouth", ENVR, effect=venom, zoom=1.9, cam=(0.42, 0.55), ring=False, state={"mouth": lambda t, u: 0.4}),
    apex,
    tail_bal,
    extinct(A, ENVR, cause="hunters", w=640),
    end_q(A, ENVR),
]
