import math
import cairo
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill, water_bg
from animals import stroke, poly, Swimmer
from catalog2d import CAT

A = Actor("narval")
p = dict(CAT["narval"][1]); p["extras"] = [("blowhole", {})]
F = Actor("narval-hembra", Swimmer(**p), CAT["narval"][2])
ENVR = "arctic_sea"


def tusk_measure(ctx, t, u, T, pp, s, a):
    x0, y0 = pp
    L = 0.62 * s
    Wd.measure_h(ctx, x0, x0 + L, y0 + 70, ease((u - 0.25) * 2))


def male_female(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s = A.fit(w=520, h=300)
    A.draw(ctx, 470, 760 + 15 * math.sin(t * 1.3), s, t, swim=0.6, blink=blink(t))
    F.draw(ctx, 400, 1060 + 15 * math.sin(t * 1.5 + 1), s * 0.9, t + 1, swim=0.6, blink=blink(t, 2.5))
    k = ease((u - 0.3) * 3)
    # espiral resaltada a lo largo del colmillo
    tx, ty = A.to_screen((0.5, 0.0), 470, 760 + 15 * math.sin(t * 1.3), s)
    for i in range(14):
        x = tx + i * 0.62 * s / 14
        a = k * (0.5 + 0.5 * math.sin(t * 8 - i * 0.8))
        ellipse(ctx, x, ty, 8, 8); fill(ctx, (1, 0.9, 0.3, a))
    Wd.check(ctx, 900, 640, 45, ease((u - 0.2) * 3))
    Wd.xmark(ctx, 900, 1000, 45, ease((u - 0.5) * 3))
    finish(ctx)


def foods(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s = A.fit(w=620, h=300)
    n = 3; i = min(2, int(u * n)); lu = u * n - i
    ax, ay = 380, 880
    A.draw(ctx, ax, ay, s, t, swim=0.8, mouth=max(0, 1 - abs(lu - 0.6) / 0.15), blink=blink(t))
    mx, my = A.to_screen(A.part("mouth"), ax, ay, s)
    if lu < 0.6:
        x = W + 100 - (W + 100 - mx - 40) * ease(lu / 0.6)
        if i == 0: Wd.fish_small(ctx, x, my, 1.0, t, facing=-1, col="#9AC9E0")
        elif i == 1: Wd.squid(ctx, x + 40, my, 0.9, t)
        else: Wd.krill_swarm(ctx, x, my, 60, t, n=25, col="#F28C6A")
    for j in range(i + 1):
        ellipse(ctx, 330 + j * 210, 640, 80, 80); fill(ctx, (1, 1, 1, 0.2))
        if j == 0: Wd.fish_small(ctx, 330, 640, 0.8, t, col="#9AC9E0")
        elif j == 1: Wd.squid(ctx, 560, 640, 0.6, t)
        else: Wd.krill_swarm(ctx, 750, 640, 50, t, n=18)
    finish(ctx)


def nerves(ctx, t, u, T, pp, s, a):
    x0, y0 = pp
    L = 0.62 * s
    k = ease((u - 0.2) * 3)
    for i in range(30):
        x = x0 + ((i * 0.37 + t * 0.5) % 1) * L
        ctx.move_to(x, y0 - 6); ctx.line_to(x + 10, y0 - 30 - 20 * (i % 3)); ctx.line_to(x + 22, y0 - 40 - 20 * (i % 3))
        stroke(ctx, 3, (1, 0.95, 0.4, 0.8 * k))
    for i in range(4):
        kk = (t * 0.8 + i / 4) % 1
        ctx.arc(x0 + L * 0.7, y0, 60 + 300 * kk, -0.9, 0.9); stroke(ctx, 6, (1, 1, 1, 0.6 * (1 - kk) * k))


def sparkle_end(ctx, t, u, T, layer):
    if layer == "front":
        Wd.sparkles(ctx, t, 760, 860, 220, n=12, a=0.9)


SCENES = [
    intro(A, ENVR, w=760, dir=-1),
    focus(A, "mouth", ENVR, effect=tusk_measure, zoom=1.5, cam=(0.22, 0.52), ring=False),
    male_female,
    seq(map_scene(["Greenland", "Canada"], "arctic", pins=[(-70, 74)], hcol="#DDEFFF"), intro(A, ENVR, w=680, enter=False)),
    foods,
    dive(A, depth_m=1500),
    focus(A, "mouth", ENVR, effect=nerves, zoom=1.4, cam=(0.18, 0.52), ring=False),
    end_q(A, ENVR, w=700, extra=sparkle_end),
]
