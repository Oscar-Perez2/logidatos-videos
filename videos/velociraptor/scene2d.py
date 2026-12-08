import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly, Biped

A = Actor("velociraptor")
ENVR = "desert"
MOVIE = Actor("raptor-peli", Biped(col="#7A8A5A", belly="#A8B08A", patc="#4E5A3A", pat="stripes", body=(0.5, 0.3), hip_h=0.55, leg_w=0.09, neck=0.22, neck_ang=40,
                                   neck_w=0.1, head=(0.35, 0.15), snout=0.6, arm=0.22, tail=0.9, tail_w=0.12, extras=[("teeth", dict(n=8)), ("sickle", {})]), dict(len=4, h=1.8))


def movie(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    k = ease((u - 0.35) * 3)
    s = MOVIE.fit(w=560, h=560)
    ctx.rectangle(110, 560, 860, 640); fill(ctx, hexc("#1A1A1A"))
    ctx.save(); ctx.rectangle(130, 580, 820, 600); ctx.clip()
    Wd.grad_v(ctx, 580, 1180, "#3E5A3A", "#1A2A1A")
    MOVIE.draw(ctx, 540, 1150, s, t, mouth=0.6, blink=False)
    ctx.restore()
    for i in range(8):
        ctx.rectangle(120 + i * 110, 566, 60, 10); fill(ctx, (1, 1, 1, 0.6))
    Wd.xmark(ctx, 540, 860, 200, k)
    finish(ctx)


def feathers(ctx, t, u, T, p, s, a):
    for i in range(8):
        k = (t * 0.6 + i / 8) % 1
        x = p[0] - 200 + i * 60; y = p[1] - 100 + 260 * k
        ctx.save(); ctx.translate(x, y); ctx.rotate(math.sin(t * 2 + i))
        ellipse(ctx, 0, 0, 30, 9); fill(ctx, (0.6, 0.4, 0.2, 1 - k)); ctx.restore()


def hunt(ctx, t, u, T):
    bg(ctx, t, ENVR, 1400 * u)
    Wd.speed_lines(ctx, t, 700, 1150)
    s = A.fit(w=600, h=420)
    A.draw(ctx, 380 + 120 * ease(u), GROUND, s, t, walk=1.0, speed=5, mouth=0.4, blink=False)
    Wd.blob_animal(ctx, 860 - 60 * ease(u), GROUND, 120, "rat", t=t * 2, col="#C9A06A")
    finish(ctx)


SCENES = [
    seq(intro(A, ENVR, w=540), movie),
    size(A, ENVR, dim="len", refs=("human", "turkey"), real=2.0),
    focus(A, "body", ENVR, effect=feathers, zoom=1.5, cam=(0.5, 0.55), ring=False),
    focus(A, "legs", ENVR, zoom=2.4, cam=(0.45, 0.5), ring_r=110),
    hunt,
    seq(map_scene(["Mongolia"], "mongolia", pins=[(104, 44)], zoom_from="asia"), fossil_dig("dino_skull", ENVR)),
    timeline(A, 75, env=ENVR),
    end_q(A, ENVR, w=520, extra=lambda ctx, t, u, T, l: Wd.blob_animal(ctx, 900, GROUND, 190, "turkey", t=t) if l == "back" else None),
]
