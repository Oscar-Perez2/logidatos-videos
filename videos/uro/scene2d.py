import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly

A = Actor("uro")
ENVR = "forest"


def domestic(ctx, t, u, T):
    bg(ctx, t, "grass", 0)
    s = A.fit(w=400, h=420)
    A.draw(ctx, 230, GROUND, s, t, blink=blink(t))
    k = ease((u - 0.2) * 2)
    Wd.arrow(ctx, 400, 760, 600, 760, k, curve=0.1)
    for i in range(int(4 * ease((u - 0.4) * 2.5))):
        Wd.blob_animal(ctx, 700 + (i % 2) * 210, GROUND - (i // 2) * 210 + 20, 170, "cow", t=t + i,
                       col=["#F2F2F2", "#8A5A3A", "#2A2A2A", "#C9A06A"][i])
    Wd.caveman(ctx, 470, GROUND + 30, 260, t=t, pose="stand")
    finish(ctx)


def caesar(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    Wd.human(ctx, 180, GROUND + 30, 340, t=t, shirt="#C0392B", pants="#E8E0CC", hair="#3A2A1A", pose="point")
    # pergamino
    k = ease((u - 0.1) * 3)
    ctx.rectangle(80, 560, 260 * k + 1, 180); fill(ctx, hexc("#F2E6C8"))
    for i in range(5):
        ctx.move_to(100, 590 + i * 30); ctx.line_to(100 + 200 * k, 590 + i * 30); stroke(ctx, 5, (0.4, 0.3, 0.2, 0.5))
    s = A.fit(w=420, h=440)
    A.draw(ctx, 600, GROUND, s, t, blink=blink(t))
    Wd.elephant(ctx, 900, GROUND, 300, t=t, facing=-1)
    finish(ctx)


SCENES = [
    seq(intro(A, ENVR), related(A, "cow", rel="pariente", env="grass", other_scale=250)),
    size(A, ENVR, dim="h", refs=("human",), real=1.8),
    focus(A, "head", ENVR, zoom=1.9, cam=(0.4, 0.62), ring_r=150),
    domestic,
    seq(intro(A, "grass", enter=False, walk=0.3), map_scene(["europe", "asia", "north_africa"], "eurasia", pins=[(10, 50), (80, 40), (5, 33)])),
    caesar,
    seq(map_scene(["Poland"], "poland", pins=[(20.5, 52.1)], zoom_from="europe"), extinct(A, ENVR)),
    end_q(A, "grass", extra=lambda ctx, t, u, T, l: Wd.blob_animal(ctx, 900, GROUND, 200, "cow", t=t) if l == "back" else None),
]
