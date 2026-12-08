import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly

A = Actor("arsinoiterio")
ENVR = "jungle"


def hollow(ctx, t, u, T, p, s, a):
    k = ease((u - 0.3) * 3)
    if k <= 0: return
    ctx.save(); ctx.translate(830, 690); ctx.scale(max(k, 0.001), max(k, 0.001))
    ellipse(ctx, 0, 0, 140, 140); fill(ctx, (1, 1, 1, 0.92))
    for dx in (-35, 35):
        ellipse(ctx, dx, 0, 32, 80); fill(ctx, hexc("#5E5045"))
        ellipse(ctx, dx, 0, 18, 64); fill(ctx, hexc("#2A221E"))
    ctx.restore()


def queen(ctx, t, u, T, layer):
    if layer != "front": return
    k = ease((u - 0.3) * 3)
    if k <= 0: return
    x, y = 860, 680
    ctx.save(); ctx.translate(x, y); ctx.scale(max(k, 0.001), max(k, 0.001))
    ellipse(ctx, 0, 0, 120, 120); fill(ctx, (1, 1, 1, 0.92))
    ellipse(ctx, 0, 10, 45, 55); fill(ctx, Wd.SKIN[0])
    poly(ctx, [(-55, -10), (-45, 80), (45, 80), (55, -10), (0, -50)]); fill(ctx, hexc("#2A2A6A"))
    ellipse(ctx, 0, 15, 38, 45); fill(ctx, Wd.SKIN[0])
    poly(ctx, [(-40, -40), (-30, -75), (-10, -50), (0, -85), (10, -50), (30, -75), (40, -40)]); fill(ctx, hexc("#F2C230"))
    ctx.restore()


SCENES = [
    intro(A, ENVR),
    focus(A, "head", ENVR, effect=hollow, zoom=1.8, cam=(0.42, 0.6), ring_r=150),
    seq(size(A, ENVR, dim="len", refs=("human",), real=3.0), related(A, "rhino", rel="si_es", env="savanna", other_scale=300)),
    seq(related(A, "rhino", rel="no_es", env="savanna", other_scale=300), related(A, Actor("deinotherium"), rel="pariente", env="savanna")),
    eat(A, ENVR, "leaves", w=600),
    seq(map_scene(["Egypt"], "egypt", pins=[(30.6, 29.4)], zoom_from="africa"), intro(A, "swamp", enter=False, walk=0.3)),
    timeline(A, 30, env=ENVR),
    end_q(A, "desert", ch=None, extra=queen),
]
