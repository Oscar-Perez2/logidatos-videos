import math
import cairo
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill, water_bg
from animals import stroke, poly, Biped

A = Actor("dodo")
ENVR = "jungle"


def island(ctx, t, u, T, v):
    x, y = Wd.project(57.55, -20.3, v)
    a = ease((u - 0.35) * 3)
    ellipse(ctx, x, y, 18 * a + 3, 13 * a + 2); fill(ctx, hexc("#7FB07A"))


def no_fly(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s = A.fit(w=420, h=420)
    hop = abs(math.sin(t * 7)) * 12 * ease((u - 0.1) * 3)
    A.draw(ctx, W / 2, GROUND - hop, s, t, flap=1.0, blink=blink(t))
    Wd.xmark(ctx, W / 2 + 230, 700, 70, ease((u - 0.5) * 3))
    for i in range(4):
        k = (t * 1.5 + i / 4) % 1
        ellipse(ctx, W / 2 - 100 + i * 60, GROUND - 200 - 80 * k, 10, 5); fill(ctx, (0.6, 0.6, 0.65, 1 - k))
    finish(ctx)


def safe_island(ctx, t, u, T):
    bg(ctx, t, "coast", 0)
    s = A.fit(w=300, h=300)
    for i, x in enumerate((260, 560, 830)):
        A.draw(ctx, x, GROUND + (i % 2) * 20, s * (0.9 + 0.1 * (i % 2)), t + i, facing=1 if i % 2 else -1, blink=blink(t, 2.5, i), pitch=0.2 * math.sin(t + i))
    a = ease((u - 0.3) * 3)
    Wd.bubble_q(ctx, 540, 640, 95 * a + 1, a, ch=None)
    if a > 0.05:
        ctx.save(); ctx.translate(540, 650); ctx.scale(0.35 * a, 0.35 * a)
        Wd.blob_animal(ctx, 0, 120, 260, "lion", t=t)
        ctx.restore()
        Wd.xmark(ctx, 540, 620, 60, ease((u - 0.45) * 3))
    finish(ctx)


def falling_fruit(ctx, t, u, T):
    eat(A, ENVR, "fruit", w=460, food_col="#F2A93B")(ctx, t, u, T)
    for i in range(3):
        k = ((u * 2 + i * 0.33) % 1)
        Wd.fruit(ctx, 650 + i * 110, 520 + 600 * ease(k), 22, col="#F2A93B")


def humans_arrive(ctx, t, u, T):
    bg(ctx, t, "coast", 0)
    Wd.ship(ctx, 900 - 120 * ease(u), 700, 130, t)
    s = A.fit(w=300, h=300)
    A.draw(ctx, 220 - 120 * ease((u - 0.4) * 2), GROUND, s, t, facing=-1, walk=1.0 if u > 0.4 else 0, speed=2.5, blink=blink(t))
    seq_items = [("human", 0.15), ("dog", 0.3), ("pig", 0.45), ("rat", 0.6)]
    for i, (k, t0) in enumerate(seq_items):
        a = ease((u - t0) * 3)
        if a <= 0: continue
        x = W + 100 - (520 - i * 60) * a
        if k == "human":
            Wd.human(ctx, x - 80, GROUND + 10, 300, t=t, walk=1.0, facing=-1, shirt="#3A4A8A", hair="#3A2A1A")
        else:
            Wd.blob_animal(ctx, x + 40 * i, GROUND + 25, {"dog": 170, "pig": 160, "rat": 90}[k], k, t=t)
    finish(ctx)


def memorial(ctx, t, u, T):
    bg(ctx, t, ENVR, 0, "sunset")
    Wd.overlay(ctx, "#000000", 0.25)
    ctx.rectangle(300, 560, 480, 640); fill(ctx, hexc("#C9A13B"))
    ctx.rectangle(325, 585, 430, 590); fill(ctx, hexc("#F4ECD8"))
    s = A.fit(w=330, h=380)
    A.draw(ctx, 540, 1120, s, t, blink=blink(t))
    for i in range(6):
        k = (t * 0.3 + i / 6) % 1
        Wd.heart(ctx, 260 + i * 110, 1180 - 600 * k, 40, (1, 0.45, 0.55, 0.8 * math.sin(math.pi * k)))
    finish(ctx, 0.5)


SCENES = [
    seq(intro(A, ENVR, w=420), map_scene([], "indian_ocean", pins=[(57.55, -20.3)], A=A, icon_at=(57.55, -26), extra=island)),
    seq(size(A, ENVR, dim="h", refs=("human",), real=1.0), no_fly),
    related(A, "pigeon", rel="pariente", env=ENVR, other_scale=170),
    safe_island,
    falling_fruit,
    humans_arrive,
    extinct(A, ENVR, w=380, cause="ships"),
    memorial,
]
