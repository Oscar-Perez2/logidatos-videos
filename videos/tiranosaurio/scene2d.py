import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly

A = Actor("tiranosaurio")
ENVR = "jungle"


def teeth(ctx, t, u, T, p, s, a):
    k = ease((u - 0.35) * 3)
    if k <= 0: return
    ctx.save(); ctx.translate(830, 700); ctx.scale(max(k, 0.001), max(k, 0.001))
    ellipse(ctx, 0, 0, 150, 150); fill(ctx, (1, 1, 1, 0.92))
    poly(ctx, [(-40, 90), (-30, -100), (0, -60), (30, 90)]); fill(ctx, hexc("#F2ECDC"))
    ctx.rectangle(-40, 30, 70, 60); fill(ctx, hexc("#D9CDB0"))
    ctx.restore()
    Wd.human(ctx, 980, GROUND, 0, t=t)


def chomp(ctx, t, u, T):
    roar(A, ENVR, w=760, waves=False, open_=1.0, extra=lambda ctx, t, u, T, mp: Wd.shake_lines(ctx, mp[0], mp[1], 80, t, a=abs(math.sin(t * 6)))) (ctx, t, u, T)


def arms(ctx, t, u, T, p, s, a):
    Wd.ring_pulse(ctx, p[0], p[1], 110, t)
    k = ease((u - 0.4) * 3)
    if k > 0:
        ctx.save(); ctx.translate(880, 680); ctx.scale(max(k, 0.001), max(k, 0.001))
        ellipse(ctx, 0, 0, 100, 100); fill(ctx, (1, 1, 1, 0.9))
        ctx.rectangle(-60, -10, 120, 20); fill(ctx, hexc("#3A3A46"))
        for dx in (-70, 60):
            ctx.rectangle(dx, -40, 14, 80); fill(ctx, hexc("#3A3A46"))
        ctx.restore()


def counter(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s = A.fit(w=880, h=560)
    tilt = 0.25 * math.sin(t * 2)
    A.draw(ctx, W / 2, GROUND, s, t, pitch=tilt, tail_sway=-tilt * 0.6, blink=blink(t))
    hx, hy = A.to_screen(A.part("head"), W / 2, GROUND, s)
    tx, ty = A.to_screen(A.part("tail"), W / 2, GROUND, s)
    Wd.arrow(ctx, hx, hy - 80, hx, hy + 80, 1.0, col=(1, 0.85, 0.2, 1), w=10)
    Wd.arrow(ctx, tx + 80, ty - 120, tx + 80, ty + 40, 1.0, col=(1, 0.85, 0.2, 1), w=10)
    finish(ctx)


def smell(ctx, t, u, T, layer):
    if layer != "front": return
    k = ease((u - 0.1) * 3)
    for i in range(5):
        kk = (t * 0.6 + i / 5) % 1
        x = 1000 - 500 * kk; y = 700 + 40 * math.sin(t * 2 + i * 1.3)
        ctx.move_to(x, y); ctx.curve_to(x - 40, y - 30, x - 80, y + 30, x - 120, y); stroke(ctx, 8, (0.6, 0.9, 0.5, k * (1 - kk)))


SCENES = [
    intro(A, ENVR),
    seq(size(A, ENVR, dim="len", refs=("human", "bus"), real=12.0), weight(A, ENVR, n=8, vs="car", an_scale=A.fit(w=380, h=260))),
    focus(A, "mouth", ENVR, effect=teeth, zoom=1.6, cam=(0.4, 0.55), ring=False, state={"mouth": lambda t, u: 0.8}),
    chomp,
    focus(A, "body", ENVR, effect=arms, zoom=2.0, cam=(0.45, 0.55), ring=False),
    counter,
    timeline(A, 67, env=ENVR),
    end_q(A, ENVR, extra=smell),
]
