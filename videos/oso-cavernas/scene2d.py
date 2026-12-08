import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly

A = Actor("oso-cavernas")
ENVR = "snow"


def cave_bones(ctx, t, u, T):
    Wd.land_bg(ctx, t, "cave", 0)
    for i in range(int(22 * ease(u * 1.4))):
        x = 120 + (i * 137) % 860; y = GROUND - 20 + (i * 53) % 220
        if i % 4 == 0: Wd.skull(ctx, x, y, 45, "mammal")
        else: Wd.bones(ctx, x, y, 30)
    Wd.scientist(ctx, 880, GROUND + 60, 300, t=t, facing=-1, tool="magnifier")
    Wd.sparkles(ctx, t, 540, GROUND, 300, n=8, a=0.6)
    finish(ctx, 0.5)


def hibernate(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    Wd.cave_mouth(ctx, W / 2, GROUND + 20, 520, 520, t)
    s = A.fit(w=520, h=360)
    ctx.save(); ctx.translate(W / 2, GROUND); ctx.scale(s, s)
    ellipse(ctx, 0, -0.32, 0.55, 0.3); fill(ctx, A.an.col)
    ellipse(ctx, 0.42, -0.2, 0.2, 0.16); fill(ctx, A.an.col)
    ellipse(ctx, 0.48, -0.32, 0.06, 0.05); fill(ctx, darker(A.an.col, 0.15))
    ctx.move_to(0.45, -0.2); ctx.line_to(0.52, -0.2); stroke(ctx, 0.012, BLACK)
    ctx.restore()
    for i in range(3):
        kk = (t * 0.45 + i / 3) % 1
        x, y = W / 2 + 160 + 60 * kk, GROUND - 260 - 160 * kk
        ctx.move_to(x, y); ctx.line_to(x + 50, y); ctx.line_to(x, y + 45); ctx.line_to(x + 50, y + 45); stroke(ctx, 8, (1, 1, 1, 1 - kk))
    finish(ctx, 0.5)


def compete(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    Wd.cave_mouth(ctx, W / 2, GROUND + 20, 420, 460, t)
    s = A.fit(w=480, h=420)
    A.draw(ctx, W / 2 + 10, GROUND, s, t, mouth=0.8 * ease(u * 3), facing=1, blink=False)
    Wd.blob_animal(ctx, 930, GROUND + 20, 240, "lion", t=t, col="#C9A06A")
    for i in range(2):
        Wd.caveman(ctx, 80 + i * 120, GROUND + 30, 260, t=t, facing=1, pose="spear", skin=i)
    Wd.shake_lines(ctx, W / 2 + 200, GROUND - 330, 70, t, a=ease(u * 3))
    finish(ctx)


SCENES = [
    seq(intro(A, ENVR), map_scene(["europe"], "europe", pins=[(10, 48)])),
    seq(size(A, ENVR, dim="len", refs=("human",), real=3.0), weight(A, ENVR, n=6, vs="human")),
    cave_bones,
    hibernate,
    eat(A, "forest", "fruit", food_col="#4A3A8A"),
    compete,
    extinct(A, ENVR),
    end_q(A, ENVR, extra=lambda ctx, t, u, T, l: Wd.cave_mouth(ctx, 300, GROUND + 20, 320, 380, t) if l == "back" else None),
]
