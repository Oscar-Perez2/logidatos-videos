import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill, water_bg
from animals import stroke, poly

A = Actor("pez-luna")
ENVR = "ocean"


def no_tail(ctx, t, u, T, p, s, a):
    Wd.ring_pulse(ctx, p[0] + 40, p[1], 160, t)
    Wd.xmark(ctx, p[0] - 120, p[1], 60, ease((u - 0.3) * 3))


def eggs(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s = A.fit(w=420, h=420)
    A.draw(ctx, 330, 880, s, t, swim=0.3, blink=blink(t))
    import random
    r = random.Random(4)
    n = int(900 * ease(u * 1.3))
    for i in range(n):
        x = 500 + r.random() * 560 + 20 * math.sin(t + i)
        y = 560 + r.random() * 660 - 20 * u
        ellipse(ctx, x, y, 4, 4); fill(ctx, (1, 0.95, 0.75, 0.85))
    finish(ctx)


def sunbathe(ctx, t, u, T):
    water_bg(ctx, t, 0, top="#6FC0D8", bot="#0C3A5A")
    Wd.grad_v(ctx, 0, 650, "#9ED6EE", "#D8EEF5")
    ellipse(ctx, 820, 250, 80, 80); fill(ctx, hexc("#FFE27A"))
    for i in range(12):
        an = i / 12 * 6.28 + t * 0.3
        ctx.move_to(820 + math.cos(an) * 100, 250 + math.sin(an) * 100); ctx.line_to(820 + math.cos(an) * 140, 250 + math.sin(an) * 140); stroke(ctx, 8, hexc("#FFE27A"))
    roll = 1.45 * ease(u * 2)
    s = A.fit(w=520, h=520)
    A.draw(ctx, W / 2, 700 + 10 * math.sin(t * 2), s, t, swim=0.1, rot=-roll, blink=blink(t))
    ctx.rectangle(0, 650, W, 14); fill(ctx, (1, 1, 1, 0.5))
    for i in range(8):
        ctx.move_to(i * 150, 650); ctx.curve_to(i * 150 + 40, 640 + 8 * math.sin(t * 2 + i), i * 150 + 100, 660, i * 150 + 150, 650); stroke(ctx, 4, (1, 1, 1, 0.6))
    finish(ctx)


def fins(ctx, t, u, T):
    bg(ctx, t, ENVR, 300 * u)
    s = A.fit(w=520, h=640)
    A.draw(ctx, 200 + 600 * ease(u), 860, s, t * 2.2, swim=0.6, blink=blink(t))
    x = 200 + 600 * ease(u)
    for dy in (-1, 1):
        Wd.arrow(ctx, x - 40, 860 + dy * 360, x + 60, 860 + dy * 340, ease((u - 0.2) * 3), col=(1, 0.85, 0.2, 1), w=8, curve=0.3 * dy)
    finish(ctx)


SCENES = [
    intro(A, ENVR, w=600),
    weight(A, ENVR, n=2, vs="car", an_scale=A.fit(w=260, h=260)),
    focus(A, "tail", ENVR, effect=no_tail, zoom=1.4, cam=(0.6, 0.52), ring=False),
    eggs,
    sunbathe,
    eat(A, ENVR, "jellyfish", w=500),
    fins,
    end_q(A, ENVR, w=560),
]
