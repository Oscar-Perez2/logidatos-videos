import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly

A = Actor("parasaurolophus")
ENVR = "swamp"


def crest(ctx, t, u, T, p, s, a):
    Wd.measure_h(ctx, p[0] - 0.5 * s, p[0] + 0.05 * s, p[1] - 0.4 * s, ease((u - 0.2) * 2), col=(1, 0.85, 0.2, 1))
    k = ease((u - 0.5) * 3)
    for i in range(6):
        kk = (t * 0.8 + i / 6) % 1
        ellipse(ctx, p[0] - 0.05 * s - 0.45 * s * kk, p[1] - 0.28 * s, 8, 8); fill(ctx, (1, 1, 1, k * (1 - kk)))


def trumpet(ctx, t, u, T, mp):
    k = ease(u * 3)
    x, y = 860, 640
    ctx.save(); ctx.translate(x, y); ctx.scale(max(k, 0.001), max(k, 0.001))
    ctx.move_to(-80, 0); ctx.line_to(40, 0); stroke(ctx, 16, hexc("#F2C230"))
    poly(ctx, [(40, -10), (100, -45), (100, 45), (40, 10)]); fill(ctx, hexc("#F2C230"))
    ctx.restore()
    for i in range(3):
        kk = (t * 1.5 + i / 3) % 1
        ctx.move_to(950 + 30 * kk, 600 - 60 * kk); ctx.line_to(970 + 30 * kk, 560 - 60 * kk); stroke(ctx, 6, (1, 1, 1, 1 - kk))


def two_four(ctx, t, u, T):
    bg(ctx, t, ENVR, 200 * u)
    s = A.fit(w=640, h=560)
    q = ease((u - 0.3) * 3) * (1 - ease((u - 0.8) * 5))
    A.draw(ctx, W / 2, GROUND, s, t, walk=1.0, speed=1.4, quad=q, blink=blink(t))
    finish(ctx)


def beak(ctx, t, u, T, p, s, a):
    Wd.ring_pulse(ctx, p[0], p[1], 100, t)


SCENES = [
    intro(A, ENVR),
    focus(A, "head", ENVR, effect=crest, zoom=1.8, cam=(0.6, 0.6), ring=False),
    roar(A, ENVR, w=680, open_=0.5, shake=False, extra=trumpet),
    size(A, ENVR, dim="len", refs=("human", "bus"), real=9.0),
    seq(focus(A, "mouth", ENVR, effect=beak, zoom=2.0, cam=(0.4, 0.55), ring=False), eat(A, ENVR, "fern", w=600)),
    two_four,
    seq(map_scene(["United States of America", "Canada"], "north_america", pins=[(-110, 50)], A=A), timeline(A, 75, env=ENVR)),
    end_q(A, ENVR, extra=lambda ctx, t, u, T, l: Wd.sound_waves(ctx, 760, 640, t, R=250, a=0.6) if l == "front" else None),
]
