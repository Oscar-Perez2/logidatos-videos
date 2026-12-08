import math
from scenes import *  # noqa
import world as Wd
from lib2d import W, H, hexc, ease, ellipse, fill
from animals import stroke, poly, Quad
from catalog2d import CAT

A = Actor("tilacino")
p = dict(CAT["tilacino"][1]); p["extras"] = [("teeth", dict(n=7)), ("pouch", dict(baby=True))]
MOM = Actor("tilacino-mama", Quad(**p), CAT["tilacino"][2])
ENVR = "forest"
TIGER = Actor("tigre", Quad(col="#E8902A", belly="#F6E6CC", patc="#1E1A18", pat="stripes", leg=0.4, lw=0.1, foot="paw", bh=0.42, neck=0.1, neck_ang=15,
                            head=(0.3, 0.22), snout=0.4, ear="round", tail=0.6, tail_ang=30, extras=[("face_stripes", {})]), dict(len=2.8, h=1.0))


def stiff(ctx, t, u, T):
    bg(ctx, t, ENVR, 0)
    s = A.fit(w=520, h=420)
    A.draw(ctx, 300, GROUND, s, t, tail_sway=0.0, blink=blink(t))
    Wd.blob_animal(ctx, 800, GROUND, 330, "kangaroo", t=t)
    k = ease((u - 0.3) * 3)
    tx, ty = A.to_screen(A.part("tail"), 300, GROUND, s)
    Wd.ring_pulse(ctx, tx + 60, ty - 10, 80 * k + 1, t)
    Wd.ring_pulse(ctx, 640, GROUND - 60, 80 * k + 1, t)
    finish(ctx)


SCENES = [
    seq(intro(A, ENVR), map_scene(["Australia"], "tasmania", pins=[(146.5, -42)], zoom_from="australia")),
    related(A, TIGER, rel="no_es", env=ENVR),
    intro(MOM, ENVR, enter=False, walk=0.2),
    roar(A, ENVR, open_=1.0, w=640),
    stiff,
    night(A, ENVR, action=lambda ctx, t, u, T, s: Wd.blob_animal(ctx, 900, GROUND, 110, "rat", t=t)),
    extinct(A, ENVR, fade_to="bones"),
    seq(end_q(A, ENVR, ch=None, extra=lambda ctx, t, u, T, l: Wd.dna(ctx, 880, 820, 460, t) if l == "front" else None), end_q(A, ENVR)),
]
