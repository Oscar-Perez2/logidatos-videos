import math
import cairo
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly

A = Actor("ave-del-terror")
ENVR = "savanna"


def axe(ctx, t, u, T, p, s, a):
    k = ease((u - 0.3) * 3)
    if k <= 0: return
    x, y = p[0] + 40, p[1] - 330
    ctx.save(); ctx.translate(x, y); ctx.rotate(-0.4 + 0.15 * math.sin(t * 3)); ctx.scale(max(k, 0.001), max(k, 0.001))
    ctx.move_to(0, 0); ctx.line_to(0, 220); stroke(ctx, 18, hexc("#7A4E2A"))
    poly(ctx, [(-10, 0), (-90, -30), (-110, 40), (-90, 80), (-10, 50)]); fill(ctx, hexc("#B8BCC4"))
    ctx.restore()


def hammer(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s = A.fit(w=560, h=640)
    ax = W / 2 - 120
    strike = max(0, math.sin(t * 6))
    pitch = -0.3 + 1.4 * strike ** 3
    A.draw(ctx, ax, GROUND, s, t, pitch=pitch, mouth=0.1, blink=False)
    mx, my = A.to_screen(A.part("mouth", pitch), ax, GROUND, s)
    Wd.blob_animal(ctx, mx + 70, GROUND, 130, "rat", t=t)
    if strike > 0.92:
        Wd.shake_lines(ctx, mx + 40, GROUND - 60, 70, t, a=1)
    finish(ctx)


def chase(ctx, t, u, T):
    bg(ctx, t, ENVR, 1800 * u)
    Wd.speed_lines(ctx, t, 620, 1150)
    Wd.human(ctx, 800 + 30 * math.sin(t * 3), GROUND, 260, t=t, pose="scared", walk=1.0, shirt="#2BB673")
    s = A.fit(w=480, h=560)
    A.draw(ctx, 330, GROUND, s, t, walk=1.0, speed=4.0, mouth=0.4 + 0.3 * math.sin(t * 8))
    a = ease((u - 0.3) * 3)
    Wd.bubble_q(ctx, 900, 640, 70 * a + 1, a, "!")
    finish(ctx)


def americas_arrow(ctx, t, u, T, v):
    k = ease((u - 0.55) * 3)
    if k > 0:
        x0, y0 = Wd.project(-60, -5, v); x1, y1 = Wd.project(-90, 28, v)
        Wd.arrow(ctx, x0, y0, x1, y1, k, col=(1, 1, 1, 1), w=12, curve=0.25)


SCENES = [
    intro(A, ENVR, w=520),
    size(A, ENVR, dim="h", refs=("human", "door"), real=3.0),
    focus(A, "mouth", ENVR, effect=axe, zoom=2.0, cam=(0.42, 0.55)),
    hammer,
    run(A, ENVR, w=560, speed=4.5),
    map_scene(["south_america"], "americas", pins=[(-60, -30)], A=A, icon_at=(-60, -30), extra=americas_arrow),
    extinct(A, ENVR, w=440),
    chase,
]
