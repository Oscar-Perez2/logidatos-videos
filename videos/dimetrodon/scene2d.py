import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly

A = Actor("dimetrodon")
TREX = Actor("tiranosaurio")
ENVR = "desert"


def not_dino(ctx, t, u, T):
    related(A, TREX, rel="no_es", env=ENVR, other_scale=TREX.fit(w=420, h=480))(ctx, t, u, T)


def before_dinos(ctx, t, u, T):
    timeline(A, 280, env=ENVR, show_humans=True, show_dinos=lambda ctx, t, u, ax: TREX.draw(ctx, ax[0] + (ax[1] - ax[0]) * 0.55, ax[2] - 28, TREX.fit(w=220, h=180), t))(ctx, t, u, T)


def sail(ctx, t, u, T, p, s, a):
    for i in range(9):
        k = ease((u - 0.2 - i * 0.05) * 4)
        x = a[0] + (-0.38 + i * 0.09) * s
        ctx.move_to(x, a[1] - 0.45 * s); ctx.line_to(x, a[1] - 0.45 * s - 0.55 * s * k); stroke(ctx, 6, (1, 0.9, 0.4, 0.9 * k))


def mammal_rel(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s = A.fit(w=480, h=360)
    A.draw(ctx, 290, GROUND, s, t, blink=blink(t))
    Wd.human(ctx, 840, GROUND, 360, t=t, pose="wave")
    Wd.blob_animal(ctx, 690, GROUND, 140, "dog", t=t)
    Wd.blob_animal(ctx, 820, 760, 220, "crocodile", t=t)
    k = ease((u - 0.3) * 3)
    ctx.move_to(290, 760); ctx.curve_to(420, 640, 620, 640, 760 * k + 290 * (1 - k), 960 * k + 760 * (1 - k)); stroke(ctx, 10, (1, 1, 1, 0.9 * k))
    Wd.heart(ctx, 540, 660, 80 * k, "#FF5A7A")
    Wd.xmark(ctx, 820, 760, 70, ease((u - 0.55) * 3))
    finish(ctx)


def two_teeth(ctx, t, u, T, p, s, a):
    k = ease((u - 0.3) * 3)
    if k <= 0: return
    ctx.save(); ctx.translate(820, 670); ctx.scale(max(k, 0.001), max(k, 0.001))
    ellipse(ctx, 0, 0, 150, 120); fill(ctx, (1, 1, 1, 0.92))
    poly(ctx, [(-90, -20), (-70, 70), (-50, -20)]); fill(ctx, hexc("#F2ECDC"))
    for i in range(5):
        poly(ctx, [(-30 + i * 28, -20), (-20 + i * 28, 20), (-10 + i * 28, -20)]); fill(ctx, hexc("#F2ECDC"))
    ctx.restore()


SCENES = [
    seq(intro(A, ENVR), not_dino),
    size(A, ENVR, dim="len", refs=("human",), real=4.0),
    before_dinos,
    focus(A, "back", ENVR, effect=sail, zoom=1.0, cam=(0.5, 0.55), ring=False, base_w=760),
    mammal_rel,
    focus(A, "mouth", ENVR, effect=two_teeth, zoom=1.8, cam=(0.35, 0.58), ring=False, state={"mouth": lambda t, u: 0.7}),
    timeline(A, 280, env=ENVR),
    end_q(A, ENVR),
]
