import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly, Quad

A = Actor("castor-gigante")
BEAVER = Actor("castor", Quad(col="#7A5234", belly="#9A7050", leg=0.2, lw=0.1, foot="paw", bh=0.5, neck=0.05, head=(0.32, 0.21), snout=0.45, ear="round",
                              tail=0.42, tail_w=0.1, tail_type="paddle", tail_ang=12, extras=[("incisors", {})]), dict(len=1.0, h=0.4))
ENVR = "river"


def teeth_len(ctx, t, u, T, p, s, a):
    Wd.measure_v(ctx, p[0] + 80, p[1] + 0.02 * s, p[1] + 0.12 * s, ease((u - 0.25) * 2), col=(1, 0.85, 0.2, 1))
    k = ease((u - 0.45) * 3)
    if k > 0:
        ctx.save(); ctx.translate(860, 700); ctx.scale(max(k, 0.001), max(k, 0.001))
        ctx.move_to(-20, 90); ctx.line_to(-20, -40); ctx.curve_to(-20, -80, 40, -80, 40, -40); ctx.line_to(40, 90); fill(ctx, Wd.SKIN[2])
        ctx.restore()


def tails(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s = A.fit(w=560, h=420)
    A.draw(ctx, 330, GROUND, s, t, blink=blink(t))
    BEAVER.draw(ctx, 820, GROUND, s * 0.45, t, blink=blink(t, 2.4))
    k = ease((u - 0.3) * 3)
    for (ac, x) in ((A, 330), (BEAVER, 820)):
        sc = s if ac is A else s * 0.45
        tx, ty = ac.to_screen(ac.part("tail"), x, GROUND, sc)
        Wd.ring_pulse(ctx, tx + 0.18 * sc, ty, 90 * (1 if ac is A else 0.7) * k + 1, t)
    finish(ctx)


def swamp(ctx, t, u, T):
    bg(ctx, t, "swamp", 120 * u)
    s = A.fit(w=600, h=420)
    A.draw(ctx, W / 2, GROUND - 30, s, t, walk=0.5, speed=1.2, blink=blink(t))
    Wd.grad_v(ctx, GROUND - 60, GROUND + 60, "#5E7A5A", "#4E6A4A")
    for i in range(3):
        ctx.move_to(0, GROUND - 40 + i * 30)
        for x in range(0, W + 40, 40): ctx.line_to(x, GROUND - 40 + i * 30 + 4 * math.sin(x * 0.04 + t * 2 + i))
        stroke(ctx, 3, (1, 1, 1, 0.3))
    finish(ctx)


def no_dam(ctx, t, u, T):
    eat(A, "swamp", "aquatic", w=600)(ctx, t, u, T)
    k = ease((u - 0.5) * 3)
    if k > 0:
        ctx.save(); ctx.translate(830, 650); ctx.scale(max(k, 0.001), max(k, 0.001))
        ellipse(ctx, 0, 0, 130, 110); fill(ctx, (1, 1, 1, 0.92))
        for i in range(5):
            ctx.move_to(-80, 40 - i * 18); ctx.line_to(80, 30 - i * 18); stroke(ctx, 14, hexc("#7A5232"))
        Wd.bubble_q(ctx, 90, -90, 40, 1.0, "?")
        ctx.restore()


SCENES = [
    seq(intro(A, ENVR), map_scene(["United States of America", "Canada"], "north_america", pins=[(-90, 42)])),
    seq(size(A, ENVR, dim="len", refs=("human",), real=2.2), related(A, "bear", rel="si_es", env="forest", other_scale=330)),
    focus(A, "mouth", ENVR, effect=teeth_len, zoom=2.0, cam=(0.42, 0.55), ring=False),
    tails,
    swamp,
    no_dam,
    extinct(A, ENVR),
    end_q(A, ENVR, extra=lambda ctx, t, u, T, l: Wd.blob_animal(ctx, 880, GROUND, 260, "bear", t=t) if l == "back" else None),
]
