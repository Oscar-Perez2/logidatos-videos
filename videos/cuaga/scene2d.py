import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly

A = Actor("cuaga")
ENVR = "savanna"


def half(ctx, t, u, T, p, s, a):
    k = ease((u - 0.2) * 2)
    x0, y0 = a
    Wd.arrow(ctx, x0 + 0.2 * s, y0 - 0.9 * s, x0 + 0.42 * s, y0 - 0.7 * s, k, col=(1, 1, 1, 1), curve=0.2)
    Wd.ring_pulse(ctx, x0 - 0.2 * s, y0 - 0.65 * s, 120 * ease((u - 0.5) * 3) + 1, t, col=(0.9, 0.6, 0.3))


def dna_scene(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s = A.fit(w=440, h=440)
    A.draw(ctx, 280, GROUND, s, t, blink=blink(t))
    Wd.blob_animal(ctx, 820, GROUND, 290, "zebra", t=t)
    Wd.dna(ctx, 540, 820, 360, t, a=ease((u - 0.15) * 3))
    Wd.check(ctx, 540, 600, 50, ease((u - 0.6) * 3))
    finish(ctx)


def zoo(ctx, t, u, T):
    bg(ctx, t, "grass", 0, "sunset")
    Wd.cage(ctx, 220, GROUND + 10, 640, 520)
    s = A.fit(w=460, h=420)
    A.draw(ctx, 540, GROUND, s, t, alpha=1 - 0.8 * ease((u - 0.5) * 2), blink=True)
    finish(ctx, 0.6)


def project(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    z = Actor("cuaga")
    Wd.blob_animal(ctx, 290, GROUND, 300, "zebra", t=t)
    k = ease((u - 0.2) * 2)
    for i, x in enumerate((540, 820)):
        a = ease((u - 0.2 - i * 0.2) * 3)
        if a > 0:
            z.draw(ctx, x, GROUND, z.fit(w=300, h=300), t + i, alpha=max(0.01, a), blink=blink(t, 2.4 + i))
    Wd.arrow(ctx, 380, 720, 700, 720, k, curve=0.2)
    finish(ctx)


SCENES = [
    intro(A, ENVR),
    focus(A, "body", ENVR, effect=half, zoom=1.2, cam=(0.5, 0.55), ring=False),
    map_scene(["South Africa"], "south_africa", pins=[(25, -30)], zoom_from="africa", A=A, icon_at=(22, -33)),
    eat(A, ENVR, "grass"),
    dna_scene,
    hunters(A, ENVR),
    seq(map_scene(["Netherlands"], "netherlands", pins=[(4.9, 52.37)], zoom_from="europe"), zoo),
    project,
]
