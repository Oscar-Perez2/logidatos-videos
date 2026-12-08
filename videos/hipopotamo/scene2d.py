import math
import cairo
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill, water_bg
from animals import stroke, poly

A = Actor("hipopotamo")
ENVR = "river"


def danger(ctx, t, u, T, layer):
    if layer == "front":
        a = ease((u - 0.4) * 3)
        if a > 0:
            ctx.save(); ctx.translate(840, 650); ctx.scale(max(a, 0.001), max(a, 0.001))
            poly(ctx, [(0, -100), (105, 80), (-105, 80)]); fill(ctx, hexc("#F2C230"))
            ctx.move_to(0, -35); ctx.line_to(0, 25); stroke(ctx, 16, hexc("#2A2A2A")); ellipse(ctx, 0, 52, 9, 9); fill(ctx, hexc("#2A2A2A"))
            ctx.restore()


def tusk(ctx, t, u, T, p, s, a):
    Wd.measure_v(ctx, p[0] + 120, p[1] + 0.25 * s, p[1] - 0.05 * s, ease((u - 0.25) * 2), col=(1, 0.85, 0.2, 1))


def sunscreen(ctx, t, u, T, p, s, a):
    k = ease((u - 0.2) * 2)
    for i in range(14):
        kk = (t * 0.5 + i / 14) % 1
        x = a[0] - 0.4 * s + (i * 0.618 % 1) * 0.8 * s
        y = a[1] - 0.7 * s + 0.4 * s * kk
        ellipse(ctx, x, y, 9, 13); fill(ctx, (0.85, 0.2, 0.15, 0.75 * k * (1 - kk)))
    ellipse(ctx, 880, 560, 70, 70); fill(ctx, hexc("#FFE27A"))
    for i in range(8):
        an = i / 8 * 6.28 + t * 0.3
        ctx.move_to(880 + math.cos(an) * 90, 560 + math.sin(an) * 90); ctx.line_to(880 + math.cos(an) * 120, 560 + math.sin(an) * 120); stroke(ctx, 8, hexc("#FFE27A"))


def bounce(ctx, t, u, T):
    water_bg(ctx, t, 400 * u, top="#5E9AA8", bot="#1A3A3A", ground=1250)
    s = A.fit(w=640, h=480)
    hop = abs(math.sin(t * 3)) * 140
    A.draw(ctx, 300 + 480 * u, 1250 - hop, s, t, walk=0.6, blink=blink(t))
    for i in range(6):
        kk = (t * 0.6 + i / 6) % 1
        ellipse(ctx, 300 + 480 * u + 80 * math.sin(i), 1100 - 500 * kk, 10, 10); stroke(ctx, 3, (1, 1, 1, 1 - kk))
    finish(ctx)


def whale_rel(ctx, t, u, T):
    related(A, Actor("ballena-azul"), rel="pariente", env="coast", other_scale=Actor("ballena-azul").fit(w=480, h=200), other_y=1060)(ctx, t, u, T)


SCENES = [
    intro(A, ENVR, extra=danger),
    weight(A, ENVR, n=3, vs="car"),
    focus(A, "mouth", ENVR, effect=tusk, zoom=1.8, cam=(0.4, 0.55), ring=False, state={"mouth": lambda t, u: 0.7}),
    roar(A, ENVR, w=700, open_=1.0, waves=False),
    focus(A, "body", ENVR, effect=sunscreen, zoom=1.2, cam=(0.5, 0.52), ring=False),
    bounce,
    seq(night(A, "grass"), eat(A, "grass", "grass", mood="night")),
    whale_rel,
]
