import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly

A = Actor("equidna")
ENVR = "forest"


def eggs(ctx, t, u, T, layer):
    if layer != "front": return
    k = ease((u - 0.35) * 3)
    Wd.egg(ctx, 800, GROUND + 5, 110 * k + 1, col="#F4F0E0", wob=0.06 * math.sin(t * 5))


def eggs2(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s = A.fit(w=460, h=360)
    A.draw(ctx, 270, GROUND, s, t, blink=blink(t))
    s2 = Actor("ornitorrinco").fit(w=460, h=360)
    Actor("ornitorrinco").draw(ctx, 800, GROUND, s2, t, blink=blink(t, 2.3), facing=-1)
    k = ease((u - 0.3) * 3)
    for x in (270, 800):
        Wd.egg(ctx, x, 720, 90 * k + 1, col="#F4F0E0")
    Wd.heart(ctx, 540, 640, 60 * k, "#FF5A7A")
    finish(ctx)


def electric(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    Wd.grad_v(ctx, GROUND, GROUND + 260, "#5A4030", "#3A2A20")
    s = A.fit(w=520, h=380)
    A.draw(ctx, 380, GROUND, s, t, pitch=0.5, blink=blink(t))
    mx, my = A.to_screen(A.part("mouth", 0.5), 380, GROUND, s)
    Wd.worm(ctx, mx + 40, GROUND + 140, 2.0, t)
    for i in range(3):
        kk = (t * 1.2 + i / 3) % 1
        ctx.arc(mx + 120, GROUND + 140, 30 + 160 * kk, 3.6, 5.2); stroke(ctx, 7 * (1 - kk) + 2, (1, 0.95, 0.3, 1 - kk))
    finish(ctx)


def puggle(ctx, t, u, T, p, s, a):
    k = ease((u - 0.25) * 3)
    ellipse(ctx, p[0], p[1] - 10, 70 * k + 1, 50 * k + 1); fill(ctx, hexc("#F2C2B8"))
    ellipse(ctx, p[0] + 40 * k, p[1] - 20, 20 * k + 1, 12 * k + 1); fill(ctx, hexc("#E8A8A0"))
    Wd.heart(ctx, p[0], p[1] - 150, 60 * k, "#FF5A7A")


SCENES = [
    intro(A, ENVR, w=560, extra=eggs),
    related(A, "hedgehog", rel="no_es", env=ENVR, other_scale=240),
    focus(A, "mouth", ENVR, zoom=1.8, cam=(0.32, 0.6), ring_r=90, state={"tongue": lambda t, u: 0.5 + 0.5 * abs(math.sin(t * 7)), "pitch": lambda t, u: 0.3}),
    eggs2,
    electric,
    focus(A, "belly", ENVR, effect=puggle, zoom=1.8, cam=(0.5, 0.55), ring=False),
    seq(timeline(A, 45, unit="y", env=ENVR, mood=None, show_humans=True), intro(A, ENVR, enter=False, w=500)),
    seq(map_scene(["Australia", "Papua New Guinea"], "oceania", pins=[(145, -25), (145, -6)], A=A, icon_at=(135, -25)), end_q(A, ENVR, w=520)),
]
