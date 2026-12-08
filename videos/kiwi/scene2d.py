import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly

A = Actor("kiwi")
ENVR = "forest"


def tiny_wings(ctx, t, u, T, p, s, a):
    k = ease((u - 0.3) * 3)
    Wd.xmark(ctx, 820, 700, 70, k)


def big_egg(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s = A.fit(w=440, h=380)
    A.draw(ctx, 380, GROUND, s, t, blink=blink(t))
    k = ease((u - 0.25) * 2.5)
    Wd.egg(ctx, 760, GROUND, 330 * 0.62 * k, col="#F4F1E8", wob=0.04 * math.sin(t * 3))
    if k > 0.5:
        Wd.sparkles(ctx, t, 760, GROUND - 150, 160, n=8, a=1)
    finish(ctx)


def sniff(ctx, t, u, T):
    bg(ctx, t, ENVR, 0, "night")
    # corte del suelo con gusanos
    Wd.grad_v(ctx, GROUND, GROUND + 300, "#5A4030", "#3A2A20")
    s = A.fit(w=460, h=400)
    A.draw(ctx, 420, GROUND, s, t, pitch=0.9, blink=blink(t))
    mx, my = A.to_screen(A.part("mouth", 0.9), 420, GROUND, s)
    for i in range(3):
        kk = (t * 0.8 + i / 3) % 1
        ctx.arc(mx, my + 20, 30 + 90 * kk, 0.3, 2.8); stroke(ctx, 5, (1, 1, 1, 0.7 * (1 - kk)))
    Wd.worm(ctx, mx - 30, GROUND + 110, 2.0, t)
    Wd.worm(ctx, mx + 120, GROUND + 200, 1.6, t + 1, col="#B86A5A")
    finish(ctx, 0.5)


def hairy(ctx, t, u, T, p, s, a):
    k = ease((u - 0.3) * 3)
    if k <= 0: return
    ctx.save(); ctx.translate(820, 680); ctx.scale(max(k, 0.001), max(k, 0.001))
    ellipse(ctx, 0, 0, 140, 140); fill(ctx, (1, 1, 1, 0.92))
    for i in range(22):
        x = -90 + i * 8
        ctx.move_to(x, -60); ctx.curve_to(x + 10, -20, x - 10, 20, x + 5 * math.sin(t * 2 + i), 70); stroke(ctx, 5, hexc("#7A5A3A"))
    ctx.restore()


def fruit_end(ctx, t, u, T, layer):
    if layer != "front": return
    k = ease((u - 0.2) * 3)
    if k <= 0: return
    x, y = 830, 1100
    ellipse(ctx, x, y, 85 * k, 70 * k); fill(ctx, hexc("#8A6A3A"))
    ellipse(ctx, x + 70 * k, y, 70 * k, 70 * k); fill(ctx, hexc("#7AB648"))
    ellipse(ctx, x + 70 * k, y, 45 * k, 45 * k); fill(ctx, hexc("#A8D468"))
    ellipse(ctx, x + 70 * k, y, 15 * k, 15 * k); fill(ctx, hexc("#F4F1D8"))


SCENES = [
    seq(intro(A, ENVR, w=460), map_scene(["New Zealand"], "new_zealand", pins=[(174, -39)], A=A, icon_at=(166, -37))),
    focus(A, "body", ENVR, effect=tiny_wings, zoom=1.5, cam=(0.5, 0.55)),
    big_egg,
    focus(A, "mouth", ENVR, zoom=1.8, cam=(0.75, 0.6), ring_r=80),
    sniff,
    focus(A, "body", ENVR, effect=hairy, zoom=1.6, cam=(0.42, 0.55), ring=False),
    night(A, ENVR, w=460),
    end_q(A, ENVR, w=460, extra=fruit_end),
]
