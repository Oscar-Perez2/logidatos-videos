import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill, water_bg
from animals import stroke, poly, Quad

A = Actor("tapir")
ENVR = "jungle"
BABY = Quad(col="#6A4A32", belly="#8A6A50", patc="#F2EAD8", pat="spots", leg=0.3, lw=0.09, foot="hoof", bh=0.44, neck=0.06, head=(0.34, 0.2), snout=0.55,
            ear="round", tail=0.05, extras=[("trunk", dict(len=0.12, w=0.06))])


def grab(ctx, t, u, T, p, s, a):
    Wd.leaf_cluster(ctx, p[0] + 60, p[1] + 40, 70 * (1 - 0.6 * ease(u)), t=t)
    Wd.fruit(ctx, p[0] + 120, p[1] + 110, 26, col="#F2A93B")


def watermelon(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s = A.fit(w=560, h=440)
    A.draw(ctx, 330, GROUND, s, t, blink=blink(t))
    ctx.save(); ctx.translate(780, GROUND); ctx.scale(s * 0.45, s * 0.45); BABY.draw(ctx, t, walk=0.6, blink=blink(t, 2.4))
    for i in range(6):
        ctx.move_to(-0.35 + i * 0.12, -0.62); ctx.line_to(-0.33 + i * 0.12, -0.4); stroke(ctx, 0.03, hexc("#F2EAD8"))
    ctx.restore()
    k = ease((u - 0.35) * 3)
    if k > 0:
        ctx.save(); ctx.translate(820, 650); ctx.scale(max(k, 0.001), max(k, 0.001))
        ellipse(ctx, 0, 0, 120, 85); fill(ctx, hexc("#3E8A3A"))
        for i in range(5):
            ctx.move_to(-90 + i * 45, -70); ctx.curve_to(-80 + i * 45, -20, -80 + i * 45, 20, -90 + i * 45, 70); stroke(ctx, 10, hexc("#2A5E2A"))
        ctx.restore()
    finish(ctx)


def gardener(ctx, t, u, T):
    bg(ctx, t, ENVR, 200 * u)
    s = A.fit(w=520, h=420)
    A.draw(ctx, 300 + 380 * u, GROUND, s, t, walk=0.8, speed=1.3, blink=blink(t))
    for i in range(6):
        k = ease((u * 1.4 - i * 0.12) * 3)
        if k <= 0: continue
        x = 140 + i * 75
        ellipse(ctx, x, GROUND + 10, 9, 6); fill(ctx, hexc("#5A3A22"))
        ctx.move_to(x, GROUND + 5); ctx.line_to(x, GROUND - 90 * k); stroke(ctx, 6, hexc("#3E8A4A"))
        Wd.leaf_cluster(ctx, x, GROUND - 90 * k, 30 * k + 1, t=t)
    finish(ctx)


def swim(ctx, t, u, T):
    water_bg(ctx, t, 300 * u, top="#5EA6B8", bot="#103A44", ground=1400)
    Wd.grad_v(ctx, 0, 600, "#A8D8C8", "#E4F2D6")
    ctx.rectangle(0, 590, W, 12); fill(ctx, (1, 1, 1, 0.5))
    s = A.fit(w=600, h=440)
    A.draw(ctx, 200 + 600 * ease(u), 900, s, t, walk=1.0, speed=2.2, blink=blink(t))
    bubbles(ctx, t, 12)
    finish(ctx)


def living_fossil(ctx, t, u, T, layer):
    if layer != "back": return
    a = 0.35
    A.draw(ctx, W / 2 - 40, GROUND, A.fit(w=680, h=640), t, alpha=a * ease(u * 3))


SCENES = [
    seq(intro(A, ENVR), related(A, "pig", rel="si_es", env=ENVR, other_scale=260)),
    focus(A, "mouth", ENVR, effect=grab, zoom=1.9, cam=(0.42, 0.55), ring_r=100),
    seq(related(A, "horse", rel="pariente", env="grass", other_scale=300), related(A, "rhino", rel="pariente", env="grass", other_scale=300)),
    watermelon,
    gardener,
    swim,
    map_scene(["central_america", "south_america", "Malaysia", "Thailand", "Indonesia"], (-10, 0, 3.1), pins=[(-65, -5), (102, 5)], A=A, icon_at=(-60, -8)),
    seq(timeline(A, 20, env=ENVR, mood=None), end_q(A, ENVR, ch=None)),
]
