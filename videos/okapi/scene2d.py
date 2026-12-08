import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly

A = Actor("okapi")
ENVR = "jungle"


def shy(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s = A.fit(w=600, h=620)
    peek = ease(u * 2) - ease((u - 0.7) * 4)
    A.draw(ctx, 300 + 160 * peek, GROUND, s, t, blink=blink(t), pitch=-0.1)
    for x in (120, 280, 420):
        Wd.tree(ctx, x, GROUND + 20, 1.5, "jungle", hexc("#2F6E44"), t)
    Wd.scientist(ctx, 880, GROUND + 10, 340, t=t, facing=-1, pose="point", tool="magnifier")
    finish(ctx)


def ear_lick(ctx, t, u, T, p, s, a):
    pass


def camo(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    Wd.overlay(ctx, "#0A1A0A", 0.35)
    s = A.fit(w=640, h=620)
    A.draw(ctx, W / 2, GROUND, s, t, blink=blink(t), walk=0.2)
    for i in range(9):
        x = 40 + i * 120 + 20 * math.sin(i)
        ctx.move_to(x, 500); ctx.line_to(x + 60, 500); ctx.line_to(x + 200 + 40 * math.sin(t * 0.5 + i), GROUND); ctx.line_to(x + 120, GROUND); ctx.close_path()
        ctx.set_source_rgba(1, 0.95, 0.7, 0.13); ctx.fill()
    k = ease((u - 0.3) * 2)
    Wd.overlay(ctx, "#0A1A0A", 0.45 * k)
    for x in (140, 900):
        Wd.tree(ctx, x, GROUND + 30, 1.6, "jungle", hexc("#1F4E30"), t)
    finish(ctx, 0.6)


def danger(ctx, t, u, T):
    bg(ctx, t, ENVR, 0, "sunset")
    s = A.fit(w=560, h=560)
    A.draw(ctx, W / 2 - 100, GROUND, s, t, blink=blink(t), walk=0.3, speed=1.0)
    k = ease((u - 0.2) * 2)
    for i in range(3):
        x = 900 - 130 * i
        a = ease((u - 0.2 - i * 0.15) * 4)
        if a > 0:
            ctx.move_to(x, GROUND); ctx.line_to(x, GROUND - 300 * (1 - a)); stroke(ctx, 30, hexc("#6E4A2A"))
            ellipse(ctx, x + 10, GROUND - 8, 40, 12); fill(ctx, hexc("#C9A06A"))
    Wd.caveman(ctx, 960, GROUND + 20, 260, t=t, facing=-1, pose="spear")
    finish(ctx, 0.55)


SCENES = [
    shy,
    related(A, "giraffe", rel="pariente", env=ENVR, other_scale=330),
    focus(A, "mouth", ENVR, zoom=2.0, cam=(0.35, 0.55), state={"tongue": lambda t, u: 0.6 + 0.4 * math.sin(t * 5), "pitch": lambda t, u: -0.3}),
    eat(A, ENVR, "leaves", high=True, w=520),
    camo,
    map_scene(["Dem. Rep. Congo"], "africa", pins=[(25, 1)], A=A, icon_at=(28, -5)),
    danger,
    end_q(A, ENVR),
]
