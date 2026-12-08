import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly

A = Actor("andrewsarchus")
ENVR = "desert"


def mystery_intro(ctx, t, u, T):
    bg(ctx, t, ENVR, 100 * u)
    s = A.fit(w=740, h=520)
    k = ease(u * 1.5)
    A.draw(ctx, W / 2, GROUND, s, t, walk=0.6, alpha=0.15 + 0.6 * k, blink=blink(t))
    Wd.overlay(ctx, "#1A1020", 0.25)
    for i in range(3):
        a = ease((u - 0.3 - i * 0.12) * 4)
        Wd.bubble_q(ctx, 260 + i * 280, 640, 55 * a + 1, a, "?")
    finish(ctx)


def skull_only(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    k = ease((u - 0.1) * 2)
    Wd.skull(ctx, W / 2, 920, 300, "mammal")
    Wd.measure_h(ctx, W / 2 - 300, W / 2 + 300, 1080, k, col=(1, 0.85, 0.2, 1))
    Wd.human(ctx, 940, GROUND + 20, 330, t=t, pose="scared")
    finish(ctx)


def boar(ctx, t, u, T):
    seq(related(A, "pig", rel="si_es", env=ENVR, other_scale=260), eat(A, ENVR, "fruit", w=600, food_col="#8A3A9A"))(ctx, t, u, T)


def relatives(ctx, t, u, T):
    bg(ctx, t, "coast", 0)
    s = A.fit(w=420, h=380)
    A.draw(ctx, 260, GROUND, s, t, blink=blink(t))
    Wd.blob_animal(ctx, 760, GROUND + 20, 240, "pig", t=t, col="#7E6E78")
    b = Actor("ballena-azul")
    b.draw(ctx, 760, 700, b.fit(w=420, h=120), t, swim=0.5)
    k = ease((u - 0.3) * 3)
    for y in (720, 1050):
        ctx.move_to(420, 900); ctx.curve_to(520, 900, 560, y, 420 + 160 * k, y * k + 900 * (1 - k)); stroke(ctx, 8, (1, 1, 1, 0.9 * k))
    finish(ctx)


def mystery_body(ctx, t, u, T):
    bg(ctx, t, ENVR, 0, "sunset")
    s = A.fit(w=740, h=520)
    k = (math.sin(t * 2) + 1) / 2
    Wd.skull(ctx, W / 2 + 0.3 * s * 0.0 + 180, GROUND - 260, 120, "mammal")
    ctx.save(); ctx.set_dash([20, 16]); A.draw(ctx, W / 2, GROUND, s, t, alpha=0.25 + 0.2 * k); ctx.restore()
    Wd.bubble_q(ctx, 300, 640, 80, 1.0, "?")
    finish(ctx, 0.55)


SCENES = [
    mystery_intro,
    skull_only,
    roar(A, ENVR, w=740),
    boar,
    seq(map_scene(["Mongolia"], "mongolia", pins=[(108, 44)], zoom_from="asia"), fossil_dig("skull", ENVR)),
    relatives,
    mystery_body,
    end_q(A, ENVR, extra=lambda ctx, t, u, T, l: Wd.scientist(ctx, 920, GROUND + 30, 300, t=t, facing=-1, pose="point") if l == "front" else None),
]
