import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill, water_bg
from animals import Biped, stroke

A = Actor("ornitorrinco")
DUCK = Biped(col="#F4F1E6", belly="#FFFFFF", body=(0.5, 0.38), body_ang=-5, hip_h=0.22, leg_w=0.05, neck=0.14, neck_ang=60, neck_w=0.13,
             head=(0.2, 0.17), beak="plain", tail=0.15, tail_type="bird", arm=0, wing=0.35, extras=[("bird_feet", dict(c="#F29A3A")), ("beak_c", dict(c="#F29A3A"))])


def odd_marks(ctx, t, u, T, layer):
    if layer != "front":
        return
    for i in range(3):
        a = ease((u - 0.3 - i * 0.12) * 4)
        if a > 0:
            Wd.bubble_q(ctx, 260 + i * 280, 640 - (i % 2) * 70 + 10 * math.sin(t * 2 + i), 60 * a + 1, a, "?" if i != 1 else "!")


def duck_side(ctx, t, u, T, p, s, a):
    k = ease((u - 0.35) * 3)
    if k > 0:
        ctx.save(); ctx.translate(840, 1180); ctx.scale(300 * k, 300 * k); DUCK.draw(ctx, t, blink=blink(t, 2.3)); ctx.restore()
        Wd.check(ctx, 200, 700, 60, ease((u - 0.6) * 3))


def eggs(ctx, t, u, T, layer):
    if layer != "front":
        return
    Wd.nest(ctx, 780, GROUND - 10, 150)
    for i in range(2):
        a = ease((u - 0.35 - i * 0.15) * 4)
        if a > 0:
            Wd.egg(ctx, 740 + i * 80, GROUND - 25, 80 * a, wob=0.08 * math.sin(t * 6 + i))
    if u > 0.4:
        Wd.sparkles(ctx, t, 780, GROUND - 80, 140, n=8, a=0.8)


def poison(ctx, t, u, T, p, s, a):
    px, py = p
    for i in range(6):
        k = (t * 0.9 + i / 6) % 1
        ellipse(ctx, px + 40 * math.sin(i * 2.3), py + 40 + 160 * k, 14 * (1 - k) + 4, 20 * (1 - k) + 5); fill(ctx, (0.6, 0.2, 0.9, 1 - k))
    g = cairo.RadialGradient(px, py, 5, px, py, 120)
    g.add_color_stop_rgba(0, 0.7, 0.3, 1, 0.6); g.add_color_stop_rgba(1, 0.7, 0.3, 1, 0)
    ctx.arc(px, py, 120, 0, 6.3); ctx.set_source(g); ctx.fill()


def hunt(ctx, t, u, T):
    water_bg(ctx, t, 300 * u, top="#3E7A8A", bot="#0C2A34", ground=1350)
    s = A.fit(w=600, h=400)
    x = 300 + 260 * ease(u)
    A.draw(ctx, x, 980 + 15 * math.sin(t * 2), s, t, walk=1.0, speed=3.0, blink=True, pitch=0.2)
    mx, my = A.to_screen(A.part("mouth", 0.2), x, 980, s)
    # presa en el fondo que emite electricidad
    px, py = 820, 1240
    Wd.worm(ctx, px - 40, py, 2.2, t)
    for i in range(3):
        k = (t * 1.2 + i / 3) % 1
        ctx.arc(px, py, 40 + 260 * k, math.pi * 1.0, math.pi * 1.6); stroke(ctx, 8 * (1 - k) + 2, (1, 0.95, 0.3, 1 - k))
    # rayos en el pico
    a = 0.5 + 0.5 * math.sin(t * 20)
    for j in range(3):
        ctx.move_to(mx + 10, my - 20 + j * 20); ctx.line_to(mx + 40, my - 30 + j * 20); ctx.line_to(mx + 30, my - 10 + j * 20); ctx.line_to(mx + 65, my - 20 + j * 20)
        stroke(ctx, 6, (1, 0.95, 0.3, a))
    finish(ctx)


def fat_tail(ctx, t, u, T, p, s, a):
    k = ease((u - 0.3) * 3)
    g = cairo.RadialGradient(p[0], p[1], 5, p[0], p[1], 220)
    g.add_color_stop_rgba(0, 1, 0.85, 0.3, 0.75 * k); g.add_color_stop_rgba(1, 1, 0.8, 0.2, 0)
    ctx.arc(p[0], p[1], 220, 0, 6.3); ctx.set_source(g); ctx.fill()
    for i in range(6):
        kk = (t * 0.7 + i / 6) % 1
        ellipse(ctx, p[0] - 120 + i * 45, p[1] - 30 - 80 * kk, 16, 16); fill(ctx, (1, 0.85, 0.3, k * (1 - kk)))


def uv(ctx, t, u, T):
    bg(ctx, t, "river", 0, "night")
    Wd.overlay(ctx, "#1A0A3A", 0.55)
    k = ease((u - 0.2) * 3)
    # lámpara UV
    ctx.rectangle(860, 560, 120, 70); fill(ctx, hexc("#3A3A46"))
    ctx.move_to(870, 630); ctx.line_to(970, 630); ctx.line_to(1080, 1250); ctx.line_to(200, 1250); ctx.close_path()
    ctx.set_source_rgba(0.6, 0.3, 1.0, 0.22 * k); ctx.fill()
    s = A.fit(w=640, h=420)
    glow = (0.0, -0.3, (0.2, 1.0, 0.8, 1)) if k > 0 else None
    A.draw(ctx, W / 2 - 40, GROUND, s, t, blink=blink(t), glow=glow if k > 0.1 else None)
    if k > 0.1:
        A.draw(ctx, W / 2 - 40, GROUND, s, t, blink=blink(t), alpha=0.0)
        Wd.sparkles(ctx, t, W / 2 - 40, GROUND - 120, 260, n=10, a=k, col=(0.3, 1, 0.85))
    finish(ctx, 0.5)


SCENES = [
    intro(A, "river", w=700, extra=odd_marks),
    focus(A, "mouth", "river", effect=duck_side, zoom=1.8, cam=(0.32, 0.5)),
    intro(A, "river", w=520, enter=False, walk=0.0, extra=eggs),
    focus(A, "legs", "river", effect=poison, zoom=2.0, cam=(0.5, 0.5)),
    hunt,
    focus(A, "tail", "river", effect=fat_tail, zoom=2.0, cam=(0.6, 0.52)),
    uv,
    seq(map_scene(["Australia"], "australia", pins=[(151.0, -31.0)], A=A, icon_at=(146, -24)), end_q(A, "river")),
]
