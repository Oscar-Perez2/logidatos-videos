import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly

A = Actor("vaca-marina-steller")
ENVR = "arctic_sea"


def plates(ctx, t, u, T, p, s, a):
    k = ease((u - 0.3) * 3)
    if k <= 0: return
    ctx.save(); ctx.translate(830, 690); ctx.scale(max(k, 0.001), max(k, 0.001))
    ellipse(ctx, 0, 0, 130, 110); fill(ctx, (1, 1, 1, 0.92))
    ctx.rectangle(-80, -40, 160, 24); fill(ctx, hexc("#E8E0CC")); ctx.rectangle(-80, 16, 160, 24); fill(ctx, hexc("#E8E0CC"))
    for i in range(6):
        ctx.move_to(-70 + i * 28, -40); ctx.line_to(-70 + i * 28, -16); stroke(ctx, 3, hexc("#B8AE98"))
    ctx.restore()


def bark(ctx, t, u, T, p, s, a):
    k = ease((u - 0.3) * 3)
    if k <= 0: return
    ctx.save(); ctx.translate(830, 680); ctx.scale(max(k, 0.001), max(k, 0.001))
    ellipse(ctx, 0, 0, 130, 130); fill(ctx, (1, 1, 1, 0.92))
    ctx.rectangle(-60, -100, 120, 200); fill(ctx, hexc("#6E4A2A"))
    for i in range(6):
        ctx.move_to(-50 + i * 20, -100); ctx.curve_to(-40 + i * 20, -40, -60 + i * 20, 30, -45 + i * 20, 100); stroke(ctx, 5, hexc("#4A3020"))
    ctx.restore()


def steller(ctx, t, u, T):
    bg(ctx, t, "coast", 0)
    Wd.ship(ctx, 780, 720, 150, t)
    Wd.human(ctx, 300, GROUND + 30, 330, t=t, shirt="#2A3A5A", pants="#2A2A2A", hair="#C9A06A", pose="point")
    s = A.fit(w=380, h=200)
    A.draw(ctx, 620, 1140, s, t, swim=0.3, blink=blink(t))
    finish(ctx)


def hunted(ctx, t, u, T):
    hunters(A, "arctic_sea", w=640)(ctx, t, u, T)
    Wd.ship(ctx, 260, 400, 100, t)


SCENES = [
    seq(intro(A, ENVR), related(A, "manatee", rel="pariente", env="tropical", other_scale=360, other_y=900)),
    seq(size(A, ENVR, dim="len", refs=("human", "bus"), real=9.0, swim_y=800), weight(A, ENVR, n=2, vs="elephant", an_scale=A.fit(w=380, h=200))),
    focus(A, "mouth", ENVR, effect=plates, zoom=2.0, cam=(0.35, 0.55), ring_r=100, state={"mouth": lambda t, u: 0.6}),
    eat(A, ENVR, "algae", w=640),
    focus(A, "body", ENVR, effect=bark, zoom=1.6, cam=(0.45, 0.55), ring_r=120),
    seq(map_scene(["Russia"], "bering", pins=[(166, 55)], zoom_from="world"), steller),
    seq(timeline(A, 27, unit="y", env=ENVR, mood=None), extinct(A, ENVR)),
    end_q(A, ENVR, extra=lambda ctx, t, u, T, l: Wd.clock(ctx, 860, 640, 70, t, speed=20) if l == "front" else None),
]
