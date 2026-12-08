import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill, water_bg
from animals import stroke, poly, Auk

A = Actor("gran-alca")
ENVR = "coast"
PENG = Actor("pinguino", Auk(col="#1E2030", beak="#E8A03A"), dict(len=0.5, h=0.7))


def dive_fish(ctx, t, u, T):
    water_bg(ctx, t, 300 * u, top="#5E9AB8", bot="#0C2A44", ground=1500)
    s = A.fit(w=300, h=420)
    x = 200 + 700 * ease(u)
    A.draw(ctx, x, 900 + 60 * math.sin(t * 2), s, t, swim=1.0, mouth=0.4 * max(0, math.sin(t * 5)))
    for i in range(5):
        Wd.fish_small(ctx, 900 - 100 * i + 30 * math.sin(t + i) - 200 * u, 780 + 60 * (i % 3), 0.9, t, facing=-1, col="#BFD8E8")
    bubbles(ctx, t, 10)
    finish(ctx)


def first_penguin(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s = A.fit(w=300, h=560)
    A.draw(ctx, 300, GROUND, s, t, blink=blink(t))
    k = ease((u - 0.35) * 3)
    PENG.draw(ctx, 800, GROUND, s * 0.85, t, blink=blink(t, 2.3), alpha=max(0.001, k))
    Wd.arrow(ctx, 420, 700, 700, 700, k, curve=0.2)
    finish(ctx)


def egg_rock(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s = A.fit(w=280, h=520)
    A.draw(ctx, 420, GROUND, s, t, blink=blink(t), pitch=0.3)
    Wd.egg(ctx, 620, GROUND + 5, 140 * ease((u - 0.3) * 3) + 1, col="#F2EAD8", spots="#4A3A2A")
    Wd.map_pin(ctx, 860, 680, 1.0, t)
    finish(ctx)


SCENES = [
    intro(A, ENVR, w=340),
    size(A, ENVR, dim="h", refs=("human",), real=0.8),
    dive_fish,
    first_penguin,
    seq(map_scene([], "north_atlantic", pins=[(-55, 50), (-22, 64), (-5, 58)]), egg_rock),
    hunters(A, ENVR, w=300),
    seq(map_scene(["Iceland"], "iceland", pins=[(-22.3, 63.8)], zoom_from="north_atlantic"), extinct(A, ENVR, w=300)),
    end_q(A, ENVR, w=340, extra=lambda ctx, t, u, T, l: Wd.map_pin(ctx, 820, 640, 1.0, t) if l == "front" else None),
]
