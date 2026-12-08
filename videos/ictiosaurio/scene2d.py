import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill, water_bg
from animals import stroke, poly

A = Actor("ictiosaurio")
ENVR = "ocean"


def not_fish(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s = A.fit(w=560, h=300)
    A.draw(ctx, W / 2, 640, s, t, swim=0.6, blink=blink(t))
    Wd.fish_small(ctx, 250, 1000, 2.0, t, col="#9AC9E0")
    Wd.xmark(ctx, 250, 1000, 80, ease((u - 0.15) * 3))
    Wd.blob_animal(ctx, 820, 1080, 260, "crocodile", t=t)
    Wd.check(ctx, 820, 960, 55, ease((u - 0.45) * 3))
    Wd.arrow(ctx, 820, 960, 640, 720, ease((u - 0.6) * 3), curve=0.2)
    finish(ctx)


def big_eye(ctx, t, u, T, p, s, a):
    k = ease((u - 0.3) * 3)
    if k <= 0: return
    ctx.save(); ctx.translate(830, 700); ctx.scale(max(k, 0.001), max(k, 0.001))
    ellipse(ctx, 0, 0, 140, 140); fill(ctx, (1, 1, 1, 0.92))
    ellipse(ctx, 0, 30, 80, 80); fill(ctx, hexc("#E0DCD0"))
    poly(ctx, [(-50, -80), (-40, -10), (40, -10), (50, -80)]); fill(ctx, hexc("#F2C230"))
    ctx.restore()


def live_birth(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s = A.fit(w=640, h=300)
    A.draw(ctx, 470, 800, s, t, swim=0.5, blink=blink(t))
    k = ease((u - 0.25) * 2)
    if k > 0:
        A.draw(ctx, 470 - 280 * k, 980 + 20 * math.sin(t * 3), s * 0.32, t * 1.4, swim=1.0, blink=blink(t, 2))
        Wd.heart(ctx, 600, 640, 60 * k, "#FF5A7A")
    Wd.egg(ctx, 860, 1130, 90, col="#F2EAD8")
    Wd.xmark(ctx, 860, 1090, 60, ease((u - 0.45) * 3))
    finish(ctx)


def breathe(ctx, t, u, T):
    water_bg(ctx, t, 0, top="#6FC0D8", bot="#0C3A5A")
    Wd.grad_v(ctx, 0, 620, "#9ED6EE", "#D8EEF5")
    k = math.sin(math.pi * u)
    s = A.fit(w=600, h=300)
    A.draw(ctx, W / 2, 1000 - 380 * k, s, t, swim=0.8, rot=-0.7 * math.cos(math.pi * u), blink=blink(t))
    ctx.rectangle(0, 610, W, 14); fill(ctx, (1, 1, 1, 0.5))
    if 0.4 < u < 0.7:
        for i in range(8):
            kk = (t * 2 + i / 8) % 1
            ellipse(ctx, W / 2 + 150 + 40 * math.sin(i), 590 - 120 * kk, 12, 12); fill(ctx, (1, 1, 1, 1 - kk))
    finish(ctx)


SCENES = [
    seq(intro(A, ENVR, dir=-1), related(A, "dolphin", rel="si_es", env=ENVR, other_scale=380, other_y=900)),
    not_fish,
    focus(A, "eye", ENVR, effect=big_eye, zoom=2.4, cam=(0.42, 0.52), ring_r=110),
    live_birth,
    seq(eat(A, ENVR, "fish", w=640), eat(A, ENVR, "squid", w=640)),
    breathe,
    timeline(A, 200, env=ENVR),
    end_q(A, ENVR),
]
