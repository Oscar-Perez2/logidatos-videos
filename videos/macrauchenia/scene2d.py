import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly

A = Actor("macrauchenia")
ENVR = "grass"


def mix3(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s = A.fit(w=440, h=520)
    A.draw(ctx, W / 2, GROUND, s, t, blink=blink(t))
    for i, (k, sc) in enumerate((("camel", 160), ("horse", 150), ("pig", 120))):
        a = ease((u - 0.1 - i * 0.2) * 4)
        if a <= 0: continue
        x = 220 + i * 320; y = 700
        ellipse(ctx, x, y - 70, 120 * a, 110 * a); fill(ctx, (1, 1, 1, 0.9))
        Wd.blob_animal(ctx, x, y, sc * a, k if k != "pig" else "pig", t=t, col="#5A4A4A" if k == "pig" else None)
    finish(ctx)


def darwin(ctx, t, u, T):
    bg(ctx, t, "coast", 0)
    Wd.ship(ctx, 820, 760, 150, t)
    Wd.human(ctx, 300, GROUND + 20, 330, t=t, shirt="#3A3A4A", pants="#2A2A3A", hair="#8A8A8A", pose="point", tool="magnifier" if u > 0.4 else None)
    Wd.bones(ctx, 560, GROUND + 30, 60)
    Wd.skull(ctx, 650, GROUND + 10, 50)
    Wd.sparkles(ctx, t, 600, GROUND, 140, n=8, a=ease((u - 0.3) * 3))
    finish(ctx)


def proteins(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s = A.fit(w=420, h=480)
    A.draw(ctx, 270, GROUND, s, t, blink=blink(t))
    Wd.blob_animal(ctx, 780, GROUND, 280, "horse", t=t)
    Wd.dna(ctx, 540, 760, 320, t, a=ease((u - 0.1) * 3))
    k = ease((u - 0.5) * 3)
    Wd.heart(ctx, 540, 560, 70 * k, "#FF5A7A")
    finish(ctx)


SCENES = [
    seq(intro(A, ENVR), map_scene(["south_america"], "south_america", pins=[(-63, -35)], A=A, icon_at=(-60, -30))),
    mix3,
    focus(A, "mouth", ENVR, zoom=2.2, cam=(0.42, 0.55), ring_r=100, state={"pitch": lambda t, u: 0.1 * math.sin(t * 2)}),
    darwin,
    seq(eat(A, ENVR, "leaves", high=True, w=420), eat(A, ENVR, "grass", w=520)),
    proteins,
    extinct(A, ENVR, cause="hunters"),
    end_q(A, ENVR),
]
