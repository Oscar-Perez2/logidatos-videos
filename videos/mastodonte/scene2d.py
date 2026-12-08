import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly, Quad

A = Actor("mastodonte")
MAMUT = Actor("mamut", Quad(col="#7A5034", belly="#8E6244", patc="#5A3A24", pat="fur", leg=0.5, lw=0.16, foot="column", bh=0.56, hump=0.14, rump=-0.05,
                            neck=0.04, neck_ang=10, head=(0.34, 0.34), snout=0.4, ear="round", tail=0.2, tail_type="tuft", tail_ang=70,
                            extras=[("trunk", dict(len=0.65)), ("tusks_up", dict(len=0.75, curve=1.0))]), dict(len=5, h=3.4))
ENVR = "forest"


def molars(ctx, t, u, T, p, s, a):
    k = ease((u - 0.3) * 3)
    if k <= 0: return
    x, y = 780, 700
    ctx.save(); ctx.translate(x, y); ctx.scale(max(k, 0.001), max(k, 0.001))
    ellipse(ctx, 0, 0, 150, 110); fill(ctx, (1, 1, 1, 0.9))
    spline_pts = [(-100, 40), (-100, -10), (100, -10), (100, 40)]
    ctx.rectangle(-100, -5, 200, 50); fill(ctx, hexc("#E8E0CC"))
    for i in range(5):
        poly(ctx, [(-100 + i * 40, -5), (-80 + i * 40, -55 - 8 * (i % 2)), (-60 + i * 40, -5)]); fill(ctx, hexc("#F2ECDC"))
    ctx.restore()
    for i in range(4):
        kk = (t * 1.5 + i / 4) % 1
        ellipse(ctx, p[0] + 30 + 30 * i, p[1] + 40 + 60 * kk, 10, 6); fill(ctx, (0.3, 0.55, 0.25, 1 - kk))


def name_meaning(ctx, t, u, T, p, s, a):
    k = ease((u - 0.25) * 3)
    if k <= 0: return
    ctx.save(); ctx.translate(780, 720); ctx.scale(1.2 * k, 1.2 * k)
    ellipse(ctx, 0, 0, 130, 130); fill(ctx, (1, 1, 1, 0.92))
    ctx.rectangle(-80, 10, 160, 40); fill(ctx, hexc("#E8E0CC"))
    for i in range(3):
        ctx.move_to(-80 + i * 55, 10); ctx.curve_to(-75 + i * 55, -50, -30 + i * 55, -50, -25 + i * 55, 10); ctx.close_path(); fill(ctx, hexc("#F2ECDC"))
        ellipse(ctx, -52 + i * 55, -38, 7, 7); fill(ctx, hexc("#D9CDB0"))
    ctx.restore()


def cold(ctx, t, u, T):
    bg(ctx, t, "snow", 200 * u)
    s = A.fit(w=740, h=640)
    A.draw(ctx, W / 2, GROUND, s, t, walk=0.6, speed=1.2, blink=blink(t))
    k = ease((u - 0.3) * 3)
    for i in range(10):
        x = W / 2 - 250 + i * 55
        ctx.move_to(x, GROUND - 520); ctx.curve_to(x - 10, GROUND - 470, x + 10, GROUND - 430, x - 5, GROUND - 400)
        stroke(ctx, 5, (1, 0.9, 0.5, 0.7 * k * (0.5 + 0.5 * math.sin(t * 4 + i))))
    finish(ctx)


SCENES = [
    intro(A, ENVR),
    seq(size(A, ENVR, dim="h", refs=("human",), real=3.0), weight(A, ENVR, n=6, vs="car")),
    related(A, MAMUT, rel="no_es", env="snow"),
    focus(A, "mouth", ENVR, effect=molars, zoom=1.8, cam=(0.4, 0.55), state={"mouth": lambda t, u: 0.4 + 0.3 * math.sin(t * 8)}),
    cold,
    focus(A, "mouth", ENVR, effect=name_meaning, zoom=1.6, cam=(0.35, 0.55), state={"mouth": lambda t, u: 0.5}),
    extinct(A, ENVR, cause="hunters"),
    seq(related(A, MAMUT, rel="vs", env="snow"), end_q(A, ENVR)),
]
