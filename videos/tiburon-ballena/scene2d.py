import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly

A = Actor("tiburon-ballena")
ENVR = "tropical"


def fingerprint(ctx, t, u, T, p, s, a):
    k = ease((u - 0.3) * 3)
    if k <= 0: return
    x, y = 800, 650
    ctx.save(); ctx.translate(x, y); ctx.scale(max(k, 0.001), max(k, 0.001))
    ellipse(ctx, 0, 0, 120, 150); fill(ctx, (1, 1, 1, 0.92))
    for i in range(7):
        ctx.arc(0, 15, 20 + i * 14, math.pi * 1.1, math.pi * 1.9 + 0.3 * (i % 2)); stroke(ctx, 6, hexc("#3E5A73"))
    ctx.restore()


def mouth_wide(ctx, t, u, T, p, s, a):
    k = ease((u - 0.25) * 2)
    Wd.measure_v(ctx, p[0] + 120, p[1] - 0.05 * s, p[1] + 0.14 * s, k, col=(1, 0.85, 0.2, 1))
    Wd.human(ctx, p[0] + 300, p[1] + 0.12 * s, 1.75 / 12 * A.uw * s, t=t, pose="wave", shirt="#F2C230")


def harmless(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s = A.fit(w=900, h=380)
    A.draw(ctx, W / 2 + 80, 780, s, t, facing=-1, swim=0.4, blink=blink(t))
    for i in range(2):
        Wd.human(ctx, 300 + i * 220 + 40 * math.sin(t + i), 1120 - i * 60, 150, t=t, pose="cheer" if u > 0.4 else "wave", shirt=["#F2C230", "#E63946"][i], skin=i + 1)
    Wd.heart(ctx, 540, 600, 80 * ease((u - 0.3) * 3), "#FF5A7A")
    finish(ctx)


SCENES = [
    intro(A, ENVR, dir=-1),
    size(A, ENVR, dim="len", refs=("human", "bus"), real=12.0, swim_y=760),
    focus(A, "body", ENVR, effect=fingerprint, zoom=1.6, cam=(0.45, 0.6), ring_r=120),
    eat(A, ENVR, "plankton", w=820),
    focus(A, "mouth", ENVR, effect=mouth_wide, zoom=1.7, cam=(0.3, 0.55), ring=False, state={"mouth": lambda t, u: 0.8}),
    harmless,
    map_scene(["Mexico", "Australia", "Philippines", "Mozambique", "Brazil", "India"], "tropics", A=A, icon_at=(-30, 0), hcol="#2BB673"),
    end_q(A, ENVR),
]
