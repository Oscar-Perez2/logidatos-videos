"""Generic camera/animation shots driven by the creature's bounding box."""
import math, random
import bpy
from mathutils import Vector
from lib import *
from creature import Creature
import envs

TAN_H = 0.3375  # tan(hfov/2) for 30 mm lens on the 9:16 frame


class Ctx:
    def __init__(self, cr, fish):
        (x0, x1), (y0, y1), (z0, z1) = cr.bounds()
        self.x0, self.x1, self.y0, self.y1, self.z0, self.z1 = x0, x1, y0, y1, z0, z1
        self.W, self.L, self.H = x1 - x0, y1 - y0, z1 - z0
        self.fz = envs.FISH_Z if fish else 0.0
        self.cy = (y0 + y1) / 2
        self.tz = z0 + self.H * 0.4 + self.fz
        self.cz = z0 + self.H * 0.55 + self.fz
        self.fish = fish
        self.head = cr.head_pos() + Vector((0, 0, self.fz))
        self.tailp = cr.tail_pos() + Vector((0, 0, self.fz))
        hw, hl, hh = cr.p["head"]
        self.hsize = max(hw, hl, hh) * 2 + cr.p["snout_len"]
        # bipeds carry the head high and near the front: front shots must fit feet-to-head-top
        self.biped = cr.p["type"] == "biped"
        self.htop = self.head.z + max(hh, 0.2) * 1.4
        if self.biped:
            self.tzf = (z0 + self.fz + self.htop) / 2
            self.czf = self.tzf + 0.1 * self.H
        else:
            self.tzf, self.czf = self.tz, self.cz

    def d_front(self, extra_w=0.0):
        # distance from the front-most point, chosen so the body (at its centre) fills ~80% of the frame width
        off = self.cy - self.y0
        D = max(2.1 * (self.W + extra_w), 1.55 * self.H, off + 1.6)
        fit = (self.htop - self.z0 - self.fz + 0.35) if self.biped else 0.0
        return max(D - off, 1.0, fit)

    def d_34(self):
        wa = self.L * 0.78 + self.W * 0.62
        return max(wa * 1.4, 1.45 * self.H, self.L * 0.5 + 1.6, 3.0)


def idle(t, seed=0.0):
    return dict(tail=0.25 * math.sin(t * 2.2 + seed), bob=0.012 * math.sin(t * 1.6))


def walk_cycle(cr, t, speed=1.0):
    return t * 2 * math.pi * 0.95 * speed


# ------------------------------------------------------------------ shots
# each returns (camera clear points, keyer(f, t)) ; keyer keys creature + camera


def shot_walk(cr, ctx, T, cam, tgt):
    v = ctx.L * 0.16
    d = ctx.d_front()
    pts = [(0.5, ctx.y0 - d + v * T * 0.5), (0.5, ctx.y0 - d - v * T * 0.5)]

    def k(f, t):
        y = v * (T / 2 - t)
        ph = walk_cycle(cr, t)
        if ctx.fish:
            cr.key(f, (0, y, ctx.fz + 0.1 * math.sin(t * 2)), 0, None, head=(0, 0, 0.06 * math.sin(t * 3)),
                   tail=0.9 * math.sin(t * 6), blink=blink_at(t, (T * 0.6,)), roll=0.04 * math.sin(t * 3))
        else:
            cr.key(f, (0, y, 0), 0, ph, head=(0.04 * math.sin(2 * ph), 0, 0.07 * math.sin(ph)), tail=0.3 * math.sin(ph),
                   trunk=0.3 + 0.2 * math.sin(ph), blink=blink_at(t, (T * 0.6,)), bob=0.025 * math.sin(2 * ph))
        key_cam(cam, tgt, f, (0.55 - 0.1 * t / T, y + ctx.y0 - d, ctx.czf), (0, y + (ctx.head.y if ctx.biped else ctx.cy - ctx.L * 0.15), ctx.tzf))
    return pts, k


def shot_size(cr, ctx, T, cam, tgt, M):
    real = cr.p.get("real_len", 3.0)
    k_car = ctx.L / max(real, 0.5)
    cw = 1.65 * k_car
    gap = 0.35 * max(k_car, 0.4)
    cx = ctx.x1 + gap + cw / 2
    envs.car(M, (cx, ctx.cy + 0.2 * ctx.L, (ctx.fz - 0.0) if not ctx.fish else 0.0), k_car)
    total_w = (cx + cw / 2) - ctx.x0
    mid_x = (ctx.x0 + cx + cw / 2) / 2
    d = max(total_w / (0.72 * 2 * TAN_H), 1.3 * max(ctx.H, 1.5 * k_car), 3.5)
    tz = min(ctx.tz, max(1.0 * k_car, ctx.tz * 0.6)) if ctx.H > 3 * 1.5 * k_car else ctx.tz
    pts = [(mid_x, ctx.y0 - d)]

    def k(f, t):
        turn = 0.35 * ease((t - 0.8) / 0.6)
        cr.key(f, (0, 0, ctx.fz), 0, None, head=(0, 0, turn), tail=0.25 * math.sin(t * 2.2) * (2 if ctx.fish else 1),
               blink=blink_at(t, (T * 0.7,)), bob=0.01 * math.sin(t * 1.6), trunk=0.4)
        kk = ease(t / T)
        key_cam(cam, tgt, f, (mid_x - 0.2 * kk, ctx.y0 - d + 0.4 * kk, ctx.cz), (mid_x, ctx.cy, tz))
    return pts, k


def shot_side(cr, ctx, T, cam, tgt):
    d = ctx.d_34()
    a0, a1 = math.radians(50), math.radians(65)
    pts = [(math.sin(a) * d, ctx.cy - math.cos(a) * d) for a in (a0, (a0 + a1) / 2, a1)]

    def k(f, t):
        cr.key(f, (0, 0, ctx.fz), 0, None, head=(0.05 * math.sin(t * 1.3), 0, 0.12 * math.sin(t * 0.9)),
               blink=blink_at(t, (T * 0.5,)), trunk=0.4 + 0.2 * math.sin(t), **idle(t))
        a = a0 + (a1 - a0) * ease(t / T)
        key_cam(cam, tgt, f, (math.sin(a) * d, ctx.cy - math.cos(a) * d, ctx.cz), (0, ctx.cy, ctx.tz))
    return pts, k


def shot_body(cr, ctx, T, cam, tgt):
    d = ctx.W * 0.5 + max(ctx.H * 0.9, 1.8)
    ya, yb = ctx.y0 + ctx.L * 0.25, ctx.y1 - ctx.L * 0.3
    pts = [(d, ya), (d, (ya + yb) / 2), (d, yb)]

    def k(f, t):
        cr.key(f, (0, 0, ctx.fz), 0, None, head=(0, 0, 0.1 * math.sin(t)), trunk=0.4, **idle(t))
        kk = ease(t / T)
        y = ya + (yb - ya) * kk
        key_cam(cam, tgt, f, (d, y - 0.6, ctx.tz + ctx.H * 0.35), (0, y + 0.4, ctx.tz + ctx.H * 0.12))
    return pts, k


def shot_head(cr, ctx, T, cam, tgt):
    h = ctx.head
    d = max(ctx.hsize * 2.6, 1.6)
    pts = [(h.x + d * 0.45, h.y - d), (h.x + d * 0.15, h.y - d * 0.9)]

    def k(f, t):
        cr.key(f, (0, 0, ctx.fz), 0, None, head=(0.06 * math.sin(t * 2), 0.06 * math.sin(t * 1.3), 0.15 * math.sin(t * 1.1)),
               blink=blink_at(t, (T * 0.55,)), mouth=0.2 + 0.2 * math.sin(t * 2.5), trunk=0.5 + 0.3 * math.sin(t * 1.5), **idle(t))
        kk = ease(t / T)
        key_cam(cam, tgt, f, (h.x + d * (0.45 - 0.3 * kk), h.y - d * (1 - 0.1 * kk), h.z + d * 0.18), (h.x, h.y, h.z - ctx.hsize * 0.05))
    return pts, k


def shot_tail(cr, ctx, T, cam, tgt):
    tp = ctx.tailp
    d = max(ctx.W * 1.2, ctx.H * 1.1, 2.6)
    pts = [(tp.x + d * 0.75, tp.y + d * 0.9)]

    def k(f, t):
        cr.key(f, (0, 0, ctx.fz), 0, None, head=(0, 0, 0.1 * math.sin(t)), tail=0.85 * math.sin(t * 4.2), trunk=0.4,
                blink=0, bob=0.01 * math.sin(t * 1.6))
        kk = ease(t / T)
        key_cam(cam, tgt, f, (tp.x + d * (0.85 - 0.25 * kk), tp.y + d * (0.95 - 0.1 * kk), tp.z + d * 0.25), (0, tp.y - 0.4, tp.z))
    return pts, k


def shot_eat(cr, ctx, T, cam, tgt, M):
    if ctx.fish:
        return shot_bite(cr, ctx, T, cam, tgt)
    # where does the head end when the neck bends down?
    down = 0.7 if cr.p["neck_len"] > 0.3 else 0.45
    cr.neck.rotation_euler = (down - math.radians(cr.p["pitch"]), 0, 0)
    bpy.context.view_layer.update()
    tip = cr.head.matrix_world @ (cr.hc + Vector((0, -cr.p["head"][1] - cr.p["snout_len"], -cr.p["head"][2])))
    cr.neck.rotation_euler = (-math.radians(cr.p["pitch"]), 0, 0)
    tuft = empty("Tuft", (tip.x, tip.y - 0.1, 0))
    gm = M['grass']
    sc = max(0.6, ctx.H * 0.25)
    for i in range(12):
        a = i / 12 * 6.28
        b = cone(f"TB{i}", (math.cos(a) * 0.12 * sc, math.sin(a) * 0.12 * sc, 0.35 * sc), 0.05 * sc, 0.7 * sc, gm, tuft, verts=5)
        b.rotation_euler = (math.cos(a) * 0.4, math.sin(a) * 0.4, 0)
    d = max(ctx.hsize * 3.4, ctx.H * 0.9, 2.2)
    pts = [(tip.x + d * 0.4, tip.y - d)]

    def k(f, t):
        dn = ease(t / 0.5) * (1 - ease((t - T + 0.4) / 0.4))
        chew = 0.5 + 0.5 * math.sin(t * 14)
        cr.key(f, (0, 0, 0), 0, None, neck=down * dn, head=(0.2 * dn, 0, 0.05 * math.sin(t * 3)), mouth=dn * chew,
               trunk=1.0 * dn, blink=0, tail=0.2 * math.sin(t * 3))
        tuft.scale = (1, 1, max(0.05, 1 - 0.6 * ease((t - 0.6) / max(T - 1.0, 0.5))))
        tuft.keyframe_insert("scale", frame=f)
        key_cam(cam, tgt, f, (tip.x + d * 0.4 - 0.2 * t / T, tip.y - d + 0.2 * t / T, d * 0.35 + 0.2), (tip.x, tip.y, max(0.5, tip.z * 0.5 + 0.3)))
    return pts, k


def shot_bite(cr, ctx, T, cam, tgt):
    d = ctx.d_front() * 1.1
    pts = [(0.8, ctx.y0 - d)]

    def k(f, t):
        lunge = ease((t - 0.3) / 0.4) * (1 - ease((t - 1.3) / 0.6))
        cr.key(f, (0, ctx.L * 0.25 * (0.5 - lunge), ctx.fz), 0, None, head=(-0.15 * lunge, 0, 0), mouth=2.5 * lunge,
               tail=1.1 * math.sin(t * 9), blink=0)
        key_cam(cam, tgt, f, (0.8, ctx.y0 - d, ctx.czf), (0, ctx.head.y if ctx.biped else ctx.cy - ctx.L * 0.2, ctx.tzf))
    return pts, k


def shot_roar(cr, ctx, T, cam, tgt):
    d = ctx.d_front() * 1.05
    pts = [(-0.6, ctx.y0 - d)]

    def k(f, t):
        up = ease((t - 0.4) / 0.5) * (1 - ease((t - T + 0.5) / 0.5))
        cr.key(f, (0, 0, ctx.fz), 0, None, neck=-0.35 * up, head=(-0.3 * up, 0, 0.05 * math.sin(t * 9) * up), mouth=2.2 * up,
               trunk=-1.5 * up, blink=0.85 * up, tail=0.4 * math.sin(t * 3), bob=0.02 * up)
        if ctx.biped:
            key_cam(cam, tgt, f, (-0.6 + 0.2 * t / T, ctx.y0 - d + 0.3 * t / T, ctx.tzf * 0.8), (0, ctx.head.y, ctx.tzf + ctx.H * 0.15))
        else:
            key_cam(cam, tgt, f, (-0.6 + 0.2 * t / T, ctx.y0 - d + 0.3 * t / T, max(0.35, ctx.tz * 0.6)), (0, ctx.cy, ctx.tz + ctx.H * 0.2))
    return pts, k


def shot_orbit(cr, ctx, T, cam, tgt):
    d = max(ctx.d_34() * 0.95, ctx.d_front())
    a0, a1 = math.radians(-35), math.radians(80)
    pts = [(math.sin(a0 + (a1 - a0) * i / 6) * d, ctx.cy - math.cos(a0 + (a1 - a0) * i / 6) * d) for i in range(7)]

    def k(f, t):
        cr.key(f, (0, 0, ctx.fz), 0, None, head=(0.05 * math.sin(t), 0, 0.15 * math.sin(t * 0.8)), blink=blink_at(t, (T * 0.4,)),
               trunk=0.4 + 0.3 * math.sin(t), **idle(t))
        a = a0 + (a1 - a0) * ease(t / T)
        key_cam(cam, tgt, f, (math.sin(a) * d, ctx.cy - math.cos(a) * d, ctx.cz), (0, ctx.cy, ctx.tz))
    return pts, k


def shot_sunset(cr, ctx, T, cam, tgt):
    d = ctx.d_front() * 1.1
    pts = [(-1.0, ctx.y0 - d)]
    tturn = T * 0.45

    def k(f, t):
        look = math.sin(t * 2.2) * (1 - ease((t - tturn + 0.3) / 0.3))
        turn = ease((t - tturn) / 0.9) * math.pi
        moving = t > tturn
        y = ctx.L * 0.18 * max(0, t - tturn - 0.4)
        ph = walk_cycle(cr, t) if moving and not ctx.fish else None
        cr.key(f, (0, y, ctx.fz), turn, ph, head=(-0.08, 0, 0.5 * look), tail=(0.9 * math.sin(t * 6) if ctx.fish else 0.3 * math.sin(t * 3)),
               blink=blink_at(t, (0.8,)), bob=(0.02 * math.sin(2 * ph) if ph else 0), trunk=0.4)
        key_cam(cam, tgt, f, (-1.0 + 0.3 * t / T, ctx.y0 - d + 0.4 * t / T, max(0.45, ctx.czf * 0.8)), (0, ctx.cy + 0.5 * y, ctx.tzf))
    return pts, k


def shot_end(cr, ctx, T, cam, tgt):
    h = ctx.head
    d = max(ctx.hsize * 3.6, ctx.W * 1.6, 2.4)
    pts = [(h.x + 0.3, h.y - d)]

    def k(f, t):
        cr.key(f, (0, 0, ctx.fz), 0, None, head=(-0.06 + 0.05 * math.sin(t * 2), 0.14 * math.sin(t * 1.4), 0.1 * math.sin(t * 0.9)),
               blink=blink_at(t, (1.3, T - 1.4)), mouth=0.35 + 0.15 * math.sin(t * 3), trunk=0.8 + 0.4 * math.sin(t * 2.5),
               tail=0.35 * math.sin(t * 3) * (3 if ctx.fish else 1), bob=0.012 * math.sin(t * 1.6))
        kk = ease(t / T)
        key_cam(cam, tgt, f, (h.x + 0.3 - 0.2 * kk, h.y - d + 0.5 * kk, h.z + 0.15), (h.x, h.y + 0.3, h.z - ctx.hsize * 0.55))
    return pts, k


SHOTS = {"walk": shot_walk, "size": shot_size, "side": shot_side, "body": shot_body, "head": shot_head,
         "tail": shot_tail, "eat": shot_eat, "roar": shot_roar, "orbit": shot_orbit, "sunset": shot_sunset,
         "end": shot_end}
NEEDS_M = {"size", "eat"}


def build_shot(spec, shot, T, seed):
    """Builds the complete scene for one segment and keys all frames."""
    reset()
    M = envs.base_materials()
    cr = Creature(spec["creature"])
    fish = cr.p["type"] == "fish"
    ctx = Ctx(cr, fish)
    if shot == "size" and cr.p.get("real_len", 3.0) < 1.5:
        shot = "side"
    if shot == "tail" and not cr.tail:
        shot = "orbit"
    cam, tgt = camera(30)
    fn = SHOTS[shot]
    pts, keyer = fn(cr, ctx, T, cam, tgt, M) if shot in NEEDS_M else fn(cr, ctx, T, cam, tgt)
    envs.build(spec.get("env", "grass"), M, random.Random(seed), sunset=(shot == "sunset"), cams=pts)
    N = round(T * FPS)
    for f in range(1, N + 1):
        keyer(f, (f - 1) / FPS)
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, N
    return N
