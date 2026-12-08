import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly

A = Actor("entelodonte")
ENVR = "grass"


def hell(ctx, t, u, T, layer):
    if layer == "back":
        Wd.overlay(ctx, "#8A1A10", 0.18 * (0.5 + 0.5 * math.sin(t * 3)))


def skull_len(ctx, t, u, T, p, s, a):
    Wd.measure_h(ctx, p[0] - 0.1 * s, p[0] + 0.45 * s, p[1] - 0.2 * s, ease((u - 0.25) * 2), col=(1, 0.85, 0.2, 1))


def omni(ctx, t, u, T):
    seq(eat(A, ENVR, "fruit", w=600, food_col="#E63946"), eat(A, ENVR, "carrion", w=600))(ctx, t, u, T)


def fight(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s = A.fit(w=440, h=440)
    a = ease(u * 2)
    hit = abs(math.sin(t * 5))
    A.draw(ctx, 290 + 80 * a + 20 * hit, GROUND, s, t, pitch=0.2, mouth=0.5 * hit, blink=False)
    A.draw(ctx, 790 - 80 * a - 20 * hit, GROUND, s, t + 0.5, facing=-1, pitch=0.2, mouth=0.5 * hit, blink=False)
    if hit > 0.9:
        Wd.shake_lines(ctx, 540, 900, 60, t)
    finish(ctx)


SCENES = [
    intro(A, ENVR, extra=hell),
    size(A, ENVR, dim="h", refs=("human",), real=1.8),
    focus(A, "head", ENVR, effect=skull_len, zoom=1.6, cam=(0.42, 0.58), ring=False),
    seq(related(A, "pig", rel="no_es", env=ENVR, other_scale=250), related(A, Actor("hipopotamo"), rel="pariente", env="river")),
    omni,
    seq(focus(A, "head", ENVR, zoom=2.0, cam=(0.45, 0.55), ring_r=120), fight),
    map_scene(["north_america", "europe", "asia"], "na_eu_asia", pins=[(-100, 42), (10, 48), (100, 45)]),
    end_q(A, ENVR, extra=lambda ctx, t, u, T, l: Wd.human(ctx, 900, GROUND + 20, 320, t=t, pose="scared") if l == "front" else None),
]
