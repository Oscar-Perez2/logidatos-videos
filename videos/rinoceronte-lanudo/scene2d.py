import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly

A = Actor("rinoceronte-lanudo")
ENVR = "snow"


def horn_len(ctx, t, u, T, p, s, a):
    k = ease((u - 0.25) * 2)
    Wd.measure_v(ctx, p[0] + 150, p[1] + 10, p[1] - 0.45 * s, k, col=(1, 0.85, 0.2, 1))


def sweep(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s = A.fit(w=680, h=560)
    sw = math.sin(t * 4)
    A.draw(ctx, W / 2 - 80, GROUND, s, t, pitch=0.6 + 0.1 * sw, shake=0, blink=blink(t))
    mx, my = A.to_screen(A.part("mouth", 0.6), W / 2 - 80, GROUND, s)
    k = ease(u * 1.5)
    ellipse(ctx, mx + 60, GROUND + 5, 150 * (1 - k) + 10, 30 * (1 - k) + 4); fill(ctx, (1, 1, 1, 1))
    Wd.grass_tuft(ctx, mx + 60, GROUND + 10, 1.5 * k + 0.2, t=t)
    for i in range(10):
        kk = (t * 1.5 + i / 10) % 1
        ellipse(ctx, mx + 60 + 160 * kk * (1 if i % 2 else -1), GROUND - 30 - 120 * math.sin(math.pi * kk), 9, 9); fill(ctx, (1, 1, 1, 1 - kk))
    finish(ctx)


def warm(ctx, t, u, T, p, s, a):
    k = ease((u - 0.25) * 3)
    import cairo
    g = cairo.RadialGradient(p[0], p[1], 20, p[0], p[1], 380)
    g.add_color_stop_rgba(0, 1, 0.6, 0.2, 0.55 * k); g.add_color_stop_rgba(1, 1, 0.5, 0.2, 0)
    ctx.arc(p[0], p[1], 380, 0, 6.3); ctx.set_source(g); ctx.fill()
    Wd.thermometer(ctx, 150, 1000, 280, 0.1 + 0.05 * math.sin(t), col="#3A86FF")


def cave_paint(ctx, t, u, T):
    Wd.land_bg(ctx, t, "cave", 0)
    # pared de piedra iluminada
    import cairo
    g = cairo.RadialGradient(540, 820, 50, 540, 820, 560)
    g.add_color_stop_rgba(0, 0.85, 0.62, 0.42, 1); g.add_color_stop_rgba(1, 0.3, 0.2, 0.15, 1)
    ctx.rectangle(0, 480, W, 760); ctx.set_source(g); ctx.fill()
    k = ease((u - 0.1) * 1.8)
    s = A.fit(w=560, h=400)
    ctx.save(); ctx.rectangle(0, 0, 160 + 760 * k, H); ctx.clip()
    A.draw(ctx, 560, 1000, s, t, alpha=0.75, blink=False)
    ctx.restore()
    Wd.caveman(ctx, 180, GROUND + 40, 300, t=t, pose="point", facing=1)
    Wd.campfire(ctx, 900, GROUND + 30, 1.4, t)
    finish(ctx, 0.6)


def frozen_baby(ctx, t, u, T, layer):
    if layer != "front": return
    k = ease((u - 0.3) * 3)
    if k <= 0: return
    ctx.save(); ctx.translate(840, 1120); ctx.scale(max(k, 0.001), max(k, 0.001))
    poly(ctx, [(-150, 0), (-120, -200), (130, -220), (160, 0)]); fill(ctx, (0.75, 0.9, 1, 0.75))
    A.draw(ctx, 0, -40, 130, t * 0, blink=True)
    poly(ctx, [(-150, 0), (-120, -200), (130, -220), (160, 0)]); fill(ctx, (0.75, 0.9, 1, 0.35))
    ctx.restore()


SCENES = [
    intro(A, ENVR),
    seq(size(A, ENVR, dim="len", refs=("human",), real=3.8), weight(A, ENVR, n=2, vs="car")),
    focus(A, "head", ENVR, effect=horn_len, zoom=1.8, cam=(0.42, 0.6), ring=False),
    sweep,
    focus(A, "body", ENVR, effect=warm, zoom=1.2, cam=(0.5, 0.52), ring=False),
    cave_paint,
    extinct(A, ENVR),
    end_q(A, ENVR, w=560, extra=frozen_baby),
]
