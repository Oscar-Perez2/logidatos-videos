import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly

A = Actor("pangolin")
ENVR = "savanna"


def nails(ctx, t, u, T, p, s, a):
    k = ease((u - 0.35) * 3)
    if k <= 0: return
    ctx.save(); ctx.translate(820, 680); ctx.scale(max(k, 0.001), max(k, 0.001))
    ellipse(ctx, 0, 0, 140, 140); fill(ctx, (1, 1, 1, 0.92))
    ctx.move_to(-40, 90); ctx.line_to(-40, -20); ctx.curve_to(-40, -70, 40, -70, 40, -20); ctx.line_to(40, 90); fill(ctx, Wd.SKIN[2])
    ctx.move_to(-28, -5); ctx.curve_to(-28, -55, 28, -55, 28, -5); ctx.close_path(); fill(ctx, hexc("#F6D6D0"))
    ctx.restore()


def ball(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s = A.fit(w=640, h=480)
    c = ease((u - 0.3) * 4)
    if c < 0.5:
        A.draw(ctx, W / 2, GROUND, s, t, walk=0.3 * (1 - c), blink=blink(t))
    else:
        A.draw(ctx, W / 2, GROUND, s * 0.9, t, curl=1.0)
    Wd.blob_animal(ctx, 950 - 60 * ease(u * 2), GROUND, 300, "lion", t=t)
    if u > 0.25 and c < 0.5:
        Wd.bubble_q(ctx, 380, 720, 60, 1.0, "!")
    finish(ctx)


def asia_africa(ctx, t, u, T, v):
    pass


def trafficked(ctx, t, u, T):
    bg(ctx, t, ENVR, 0, "sunset")
    s = A.fit(w=420, h=320)
    Wd.cage(ctx, 300, GROUND, 460, 380)
    A.draw(ctx, 530, GROUND - 14, s, t, blink=True)
    k = ease((u - 0.4) * 3) + 0.001
    ctx.save(); ctx.translate(820, 660); ctx.scale(max(k, 0.001), max(k, 0.001))
    poly(ctx, [(0, -110), (115, 90), (-115, 90)]); fill(ctx, hexc("#F2C230"))
    ctx.move_to(0, -40); ctx.line_to(0, 30); stroke(ctx, 18, hexc("#2A2A2A")); ellipse(ctx, 0, 60, 10, 10); fill(ctx, hexc("#2A2A2A"))
    ctx.restore()
    finish(ctx, 0.55)


SCENES = [
    intro(A, ENVR),
    focus(A, "back", ENVR, effect=nails, zoom=1.8, cam=(0.42, 0.6), ring_r=120),
    ball,
    focus(A, "mouth", ENVR, zoom=1.6, cam=(0.3, 0.6), ring=False, state={"tongue": lambda t, u: ease(u * 2) * (0.8 + 0.2 * math.sin(t * 6)), "pitch": lambda t, u: 0.2}),
    eat(A, ENVR, "ants", w=560),
    map_scene(["africa", "southeast_asia", "India", "China"], "africa_eurasia", pins=[(20, 0), (105, 15)], A=A, icon_at=(60, -10)),
    trafficked,
    end_q(A, ENVR),
]
