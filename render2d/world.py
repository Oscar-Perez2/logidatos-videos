"""Fondos (hábitats), objetos y mapa para las escenas 2D."""
import math, random, json, os
import cairo
from lib2d import W, H, TAU, hexc, mix, ease, ellipse, fill
from animals import spline, poly, stroke, tube, bezier_pts, darker, lighter, eye, BLACK, C

GROUND = 1190  # línea del suelo en pantalla (deja libre la zona de subtítulos debajo)
HERE = os.path.dirname(os.path.abspath(__file__))

ENV = {
    "forest": dict(sky=("#9FD3E6", "#E8F4E4"), far="#86AE8A", mid="#5E8E62", ground="#6E9A4E", ground2="#557A3C", trees="broad"),
    "jungle": dict(sky=("#A8D8C8", "#E4F2D6"), far="#4E8A5A", mid="#2F6E44", ground="#4E7A36", ground2="#3A5E28", trees="jungle"),
    "savanna": dict(sky=("#F4C98A", "#FBE8C4"), far="#C9A26A", mid="#B08A52", ground="#D4B46A", ground2="#B8964E", trees="acacia"),
    "desert": dict(sky=("#F2B880", "#FBE3C0"), far="#D99A62", mid="#C9824E", ground="#E2B47A", ground2="#C99A5E", trees="none"),
    "grass": dict(sky=("#9ED6EE", "#EAF6E8"), far="#9CC48A", mid="#7AAE62", ground="#8CBF5A", ground2="#6E9E44", trees="bush"),
    "river": dict(sky=("#A6D8EA", "#EAF5E6"), far="#8AB88A", mid="#5E9A62", ground="#7AA852", ground2="#5E8A40", trees="broad", water=True),
    "snow": dict(sky=("#BFD8E8", "#F2F6F8"), far="#D6E2EA", mid="#B9CAD6", ground="#F2F5F7", ground2="#D9E2E8", trees="pine", snow=True),
    "swamp": dict(sky=("#B6CFA8", "#E6EED8"), far="#7E9A6A", mid="#5E7A4E", ground="#5E7A40", ground2="#4A6232", trees="cypress", water=True),
    "coast": dict(sky=("#B8D4E6", "#EEF3F5"), far="#8FB0C4", mid="#6E8FA4", ground="#8C8C84", ground2="#6E6E66", trees="none", sea=True),
    "cave": dict(sky=("#2A2220", "#3E322C"), far="#3A2E28", mid="#2E2420", ground="#4E3E34", ground2="#3A2E26", trees="none"),
}

R = random.Random(11)
TREES = [(R.random(), R.uniform(0.7, 1.3), R.random()) for _ in range(40)]
GRASS = [(R.random(), R.uniform(0.6, 1.4), R.random()) for _ in range(160)]
HILLS = [R.uniform(0, TAU) for _ in range(8)]
SNOW = [(R.random(), R.random(), R.uniform(2, 6), R.uniform(0.5, 1.2)) for _ in range(120)]
STARS = [(R.random(), R.random() * 0.55, R.uniform(1, 3)) for _ in range(90)]


def grad_v(ctx, y0, y1, c0, c1, x0=0, x1=W):
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgba(0, *C(c0)); g.add_color_stop_rgba(1, *C(c1))
    ctx.rectangle(x0, y0, x1 - x0, y1 - y0); ctx.set_source(g); ctx.fill()


def sky(ctx, t, top, bot, mood=None, sun=True):
    c0, c1 = C(top), C(bot)
    if mood == "sunset":
        c0, c1 = hexc("#4A3A6A"), hexc("#F59A5A")
    elif mood == "night":
        c0, c1 = hexc("#0E1630"), hexc("#2A3A60")
    elif mood == "dawn":
        c0, c1 = hexc("#7FA6D6"), hexc("#F9D8B0")
    grad_v(ctx, 0, GROUND, c0, c1)
    if mood == "night":
        for (x, y, r) in STARS:
            a = 0.5 + 0.5 * math.sin(t * 2 + x * 30)
            ellipse(ctx, x * W, y * H, r, r); fill(ctx, (1, 1, 0.9, 0.4 + 0.5 * a))
        ellipse(ctx, 820, 300, 70, 70); fill(ctx, hexc("#F4F0D8"))
        ellipse(ctx, 850, 285, 62, 62); fill(ctx, c0)
    elif sun:
        sy = 640 if mood == "sunset" else 300
        col = hexc("#FFD27A") if mood == "sunset" else hexc("#FFF6D0")
        g = cairo.RadialGradient(820, sy, 30, 820, sy, 260)
        g.add_color_stop_rgba(0, *col[:3], 0.6); g.add_color_stop_rgba(1, *col[:3], 0)
        ctx.arc(820, sy, 260, 0, TAU); ctx.set_source(g); ctx.fill()
        ellipse(ctx, 820, sy, 75, 75); fill(ctx, col)
    # nubes
    if mood != "night":
        for i in range(4):
            x = (i * 330 + t * 12) % (W + 400) - 200
            y = 180 + (i % 2) * 140
            c = (1, 1, 1, 0.55) if mood != "sunset" else (1, 0.85, 0.75, 0.4)
            for dx, dy, r in ((0, 0, 50), (50, -20, 60), (105, 0, 45), (50, 15, 55)):
                ellipse(ctx, x + dx, y + dy, r * 1.2, r * 0.8); fill(ctx, c)


def tint(c, mood):
    c = C(c)
    if mood == "sunset":
        return mix(c, hexc("#E0704A"), 0.35)
    if mood == "night":
        return mix(c, hexc("#16203E"), 0.6)
    if mood == "gray":
        g = 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
        return mix(c, (g, g, g, 1), 0.85)
    return c


def tree(ctx, x, y, s, kind, col, t=0.0, snow=False):
    sway = 0.02 * math.sin(t * 0.8 + x * 0.01)
    trunk = darker(col, 0.45)
    ctx.save(); ctx.translate(x, y); ctx.rotate(sway); ctx.scale(s, s)
    if kind == "pine":
        ctx.rectangle(-8, -40, 16, 40); fill(ctx, trunk)
        for i in range(4):
            w = 90 - i * 18; yy = -30 - i * 55
            poly(ctx, [(-w, yy), (0, yy - 95), (w, yy)]); fill(ctx, col if i % 2 == 0 else darker(col, 0.08))
            if snow:
                poly(ctx, [(-w * 0.55, yy - 40), (0, yy - 95), (w * 0.55, yy - 40)]); fill(ctx, (0.96, 0.97, 0.99, 1))
    elif kind == "acacia":
        ctx.move_to(0, 0); ctx.line_to(-5, -120); ctx.line_to(-40, -190); stroke(ctx, 16, trunk)
        ctx.move_to(-5, -120); ctx.line_to(40, -200); stroke(ctx, 14, trunk)
        ellipse(ctx, 0, -215, 170, 40); fill(ctx, col)
        ellipse(ctx, -40, -235, 100, 30); fill(ctx, lighter(col, 0.08))
    elif kind == "palm":
        ctx.move_to(0, 0); ctx.curve_to(10, -100, -10, -200, 15, -300); stroke(ctx, 18, trunk)
        for i in range(7):
            a = -math.pi / 2 + (i - 3) * 0.5
            ctx.move_to(15, -300); ctx.curve_to(15 + math.cos(a) * 80, -300 + math.sin(a) * 60 - 30, 15 + math.cos(a) * 150, -300 + math.sin(a) * 40 + 20,
                                               15 + math.cos(a) * 170, -300 + 60 + math.sin(a) * 30)
            stroke(ctx, 22, col)
    elif kind == "cypress":
        ctx.move_to(-25, 0); ctx.line_to(-8, -250); ctx.line_to(8, -250); ctx.line_to(25, 0); ctx.close_path(); fill(ctx, trunk)
        for i in range(5):
            ellipse(ctx, (i % 2) * 30 - 15, -230 - i * 40, 70, 30); fill(ctx, col)
    elif kind == "bush":
        for dx, dy, r in ((-40, -30, 45), (0, -50, 55), (45, -30, 45)):
            ellipse(ctx, dx, dy, r, r * 0.85); fill(ctx, col)
    elif kind == "jungle":
        ctx.move_to(0, 0); ctx.line_to(0, -260); stroke(ctx, 22, trunk)
        for dx, dy, r in ((-70, -270, 90), (60, -280, 95), (0, -340, 100), (-20, -230, 80)):
            ellipse(ctx, dx, dy, r, r * 0.75); fill(ctx, col if dx % 2 == 0 else darker(col, 0.06))
    else:  # broad
        ctx.move_to(0, 0); ctx.line_to(0, -170); stroke(ctx, 20, trunk)
        ctx.move_to(0, -120); ctx.line_to(-45, -170); stroke(ctx, 10, trunk)
        for dx, dy, r in ((-60, -210, 75), (55, -205, 80), (0, -265, 90), (0, -190, 70)):
            ellipse(ctx, dx, dy, r, r * 0.8); fill(ctx, col if dx >= 0 else darker(col, 0.06))
        if snow:
            ellipse(ctx, 0, -320, 60, 20); fill(ctx, (0.96, 0.97, 0.99, 1))
    ctx.restore()


def land_bg(ctx, t, env="forest", pan=0.0, mood=None, ground=GROUND, trees=True, near_plants=True):
    e = ENV.get(env, ENV["forest"])
    if env == "cave":
        grad_v(ctx, 0, H, "#1E1714", "#3A2E26")
        for i in range(9):
            x = (i * 140 - pan * 0.3) % (W + 200) - 100
            poly(ctx, [(x - 40, 0), (x, 120 + 60 * math.sin(i * 1.3)), (x + 40, 0)]); fill(ctx, hexc("#2E2420"))
        grad_v(ctx, ground, H, "#4E3E34", "#2E241E")
        return
    sky(ctx, t, *e["sky"], mood=mood)
    if e.get("sea"):
        grad_v(ctx, ground - 330, ground, tint("#5E87A6", mood), tint("#7FA4BC", mood))
        for i in range(8):
            y = ground - 320 + i * 40
            ctx.move_to(0, y)
            for x in range(0, W + 40, 40):
                ctx.line_to(x, y + 4 * math.sin(x * 0.03 + t * 2 + i))
            stroke(ctx, 2, (1, 1, 1, 0.25))
    # colinas lejanas
    for layer, (col, par, amp, base) in enumerate(((e["far"], 0.15, 60, ground - 260), (e["mid"], 0.35, 45, ground - 150))):
        c = tint(col, mood)
        ctx.move_to(0, H)
        for x in range(0, W + 30, 30):
            xx = x + pan * par
            y = base - amp * (math.sin(xx * 0.004 + HILLS[layer]) + 0.5 * math.sin(xx * 0.011 + HILLS[layer + 2]))
            if env == "desert":
                y = base - amp * abs(math.sin(xx * 0.003 + HILLS[layer]))
            if env == "snow" and layer == 0:
                y = base - 140 * abs(math.sin(xx * 0.005 + 1)) ** 0.7 - 20
            ctx.line_to(x, y)
        ctx.line_to(W, H); ctx.close_path(); fill(ctx, c)
        if env == "snow" and layer == 0:
            pass
    # árboles de fondo
    tk = e["trees"]
    if trees and tk != "none":
        for i, (tx, ts, tr) in enumerate(TREES[:14]):
            x = (tx * (W + 600) - pan * 0.5) % (W + 600) - 300
            kind = tk
            if tk == "jungle":
                kind = "palm" if i % 3 == 0 else "jungle"
            col = tint(darker(C(e["mid"]), 0.08 + 0.1 * tr), mood)
            tree(ctx, x, ground - 110 + 30 * tr, ts * 0.8, kind, col, t, e.get("snow"))
    # río o agua
    if e.get("water"):
        grad_v(ctx, ground - 70, ground - 5, tint("#5E9EB8" if env == "river" else "#5E7A5A", mood), tint("#7FB8CC" if env == "river" else "#6E8A62", mood))
        for i in range(3):
            y = ground - 55 + i * 18
            ctx.move_to(0, y)
            for x in range(0, W + 40, 40):
                ctx.line_to(x, y + 3 * math.sin(x * 0.04 + t * 2.5 + i))
            stroke(ctx, 3, (1, 1, 1, 0.3))
    # suelo
    grad_v(ctx, ground - 10, H, tint(e["ground"], mood), tint(e["ground2"], mood))
    if near_plants:
        for (gx, gs, gr) in GRASS[:70]:
            x = (gx * (W + 200) - pan) % (W + 200) - 100
            y = ground + gr * 40
            c = tint(darker(C(e["ground"]), 0.12 + 0.12 * gr), mood)
            if env in ("snow",):
                ellipse(ctx, x, y + 5, 30 * gs, 8 * gs); fill(ctx, (1, 1, 1, 0.7)); continue
            if env == "desert":
                if gr < 0.15:
                    ellipse(ctx, x, y, 22 * gs, 12 * gs); fill(ctx, tint("#A87A52", mood))
                continue
            for k in range(3):
                sw = 4 * math.sin(t * 1.5 + gx * 20)
                ctx.move_to(x + k * 6, y); ctx.line_to(x + k * 6 - 6 + sw, y - 26 * gs); stroke(ctx, 4, c)
    if near_plants:
        foreground(ctx, t, env, pan, mood, ground)
    if e.get("snow"):
        for (sx, sy, r, sp) in SNOW:
            x = (sx * W + 30 * math.sin(t + sx * 10)) % W
            y = (sy * H + t * 60 * sp) % H
            ellipse(ctx, x, y, r, r); fill(ctx, (1, 1, 1, 0.85))


FG = [(R.random(), R.random(), R.uniform(0.7, 1.4)) for _ in range(26)]


def foreground(ctx, t, env, pan, mood, ground):
    """Detalle en primer plano para llenar la parte baja (bajo los subtítulos)."""
    e = ENV.get(env, ENV["forest"])
    base = darker(C(e["ground2"]), 0.12)
    # franjas de terreno
    for i in range(3):
        y = ground + 220 + i * 190
        ctx.move_to(0, H)
        for x in range(0, W + 40, 40):
            xx = x + pan * (1.2 + 0.4 * i)
            ctx.line_to(x, y + 22 * math.sin(xx * 0.006 + i * 2) + 12 * math.sin(xx * 0.017 + i))
        ctx.line_to(W, H); ctx.close_path(); fill(ctx, tint(darker(C(e["ground2"]), 0.06 + 0.07 * i), mood))
    for i, (fx, fy, fs) in enumerate(FG):
        x = (fx * (W + 400) - pan * (1.6 + fy)) % (W + 400) - 200
        y = ground + 300 + fy * 560
        sc = fs * (0.8 + fy * 0.8)
        if env in ("forest", "jungle", "grass", "river", "swamp"):
            col = tint(darker(C(e["ground"]), 0.15 + 0.15 * fy), mood)
            if i % 4 == 0 and env != "swamp":
                ellipse(ctx, x, y, 55 * sc, 30 * sc); fill(ctx, tint(hexc("#8A8A7E"), mood))
                ellipse(ctx, x - 12 * sc, y - 10 * sc, 30 * sc, 12 * sc); fill(ctx, tint(hexc("#A4A498"), mood))
            elif i % 5 == 1 and env in ("grass", "forest"):
                grass_tuft(ctx, x, y, 1.6 * sc, col=col, t=t)
                for j in range(3):
                    ellipse(ctx, x - 30 + j * 30, y - 90 * sc + 10 * j, 9 * sc, 9 * sc); fill(ctx, tint(hexc(["#F2D54B", "#F28CB1", "#FFFFFF"][j]), mood))
            elif env == "jungle" and i % 3 == 2:
                fern(ctx, x, y, 1.3 * sc, col=tint(hexc("#2E7A40"), mood), t=t)
            elif env == "swamp":
                for k in range(5):
                    ctx.move_to(x + k * 12, y); ctx.line_to(x + k * 12 + 8 * math.sin(t + k), y - 170 * sc); stroke(ctx, 6, tint(hexc("#5E7A3A"), mood))
            else:
                grass_tuft(ctx, x, y, 1.8 * sc, col=col, t=t)
        elif env == "savanna":
            grass_tuft(ctx, x, y, 1.9 * sc, col=tint(hexc("#C9A45A"), mood), t=t)
        elif env == "desert":
            ellipse(ctx, x, y, 50 * sc, 24 * sc); fill(ctx, tint(hexc("#B88A5E"), mood))
            ellipse(ctx, x + 40 * sc, y + 10, 18 * sc, 10 * sc); fill(ctx, tint(hexc("#A87A50"), mood))
        elif env == "snow":
            ellipse(ctx, x, y, 90 * sc, 26 * sc); fill(ctx, tint(hexc("#FFFFFF"), mood))
            ellipse(ctx, x, y + 14 * sc, 90 * sc, 16 * sc); fill(ctx, tint(hexc("#DCE6EE"), mood))
        elif env == "coast":
            ellipse(ctx, x, y, 60 * sc, 30 * sc); fill(ctx, tint(hexc("#6E6E68"), mood))
            ellipse(ctx, x - 15 * sc, y - 10 * sc, 30 * sc, 12 * sc); fill(ctx, tint(hexc("#8E8E86"), mood))


def vignette(ctx, k=0.45):
    g = cairo.RadialGradient(W / 2, H * 0.42, H * 0.25, W / 2, H * 0.45, H * 0.78)
    g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, k)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()


def overlay(ctx, col, a):
    ctx.rectangle(0, 0, W, H); ctx.set_source_rgba(*C(col)[:3], a); ctx.fill()


# ------------------------------------------------------------------ PERSONAS Y OBJETOS
SKIN = [hexc("#C68B59"), hexc("#8D5524"), hexc("#E0AC69"), hexc("#F1C27D")]


def human(ctx, x, y, h, shirt="#3A86FF", skin=0, pose="stand", t=0.0, facing=1, pants="#2E3A4E", hair="#2A1A12", walk=0.0, spear=False, tool=None):
    """Persona estilo plano. y = suelo, h = altura en px."""
    if h < 0.01:
        return
    s = h / 1.75
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s)
    sk = SKIN[skin % 4]
    ph = t * 6
    lw = 0.13
    # piernas
    for k, c in ((-1, darker(C(pants), 0.2)), (1, C(pants))):
        a = 0.3 * walk * math.sin(ph) * k
        ctx.move_to(0.02 * k, -0.85); ctx.line_to(0.02 * k + math.sin(a) * 0.82, -0.03); stroke(ctx, lw, c)
        ellipse(ctx, 0.02 * k + math.sin(a) * 0.82 + 0.05, -0.02, 0.09, 0.035); fill(ctx, hexc("#2A2420"))
    # torso
    spline(ctx, [(-0.17, -0.85), (-0.2, -1.3), (-0.1, -1.45), (0.1, -1.45), (0.2, -1.3), (0.17, -0.85)]); fill(ctx, C(shirt))
    # brazos
    arm = []
    if pose == "point":
        arm = [(-0.15, -1.35, -0.3, -1.0, -0.33, -0.7), (0.15, -1.35, 0.5, -1.35, 0.8, -1.45)]
    elif pose == "spear" or spear:
        arm = [(-0.15, -1.35, -0.05, -1.05, 0.2, -1.1), (0.15, -1.35, 0.4, -1.2, 0.5, -1.35)]
    elif pose == "scared":
        arm = [(-0.15, -1.35, -0.4, -1.55, -0.3, -1.8), (0.15, -1.35, 0.4, -1.55, 0.3, -1.8)]
    elif pose == "wave":
        w_ = 0.15 * math.sin(t * 8)
        arm = [(-0.15, -1.35, -0.3, -1.0, -0.3, -0.7), (0.15, -1.35, 0.4, -1.6, 0.45 + w_, -1.9)]
    elif pose == "cheer":
        arm = [(-0.15, -1.35, -0.35, -1.6, -0.35, -1.9), (0.15, -1.35, 0.35, -1.6, 0.35, -1.9)]
    else:
        sw = 0.15 * walk * math.sin(ph)
        arm = [(-0.15, -1.35, -0.25 - sw, -1.05, -0.25 - sw * 1.5, -0.75), (0.15, -1.35, 0.25 + sw, -1.05, 0.25 + sw * 1.5, -0.75)]
    for i, (a, b, c, d, e, f) in enumerate(arm):
        ctx.move_to(a, b); ctx.line_to(c, d); ctx.line_to(e, f); stroke(ctx, 0.1, C(shirt) if i else darker(C(shirt), 0.15))
        ellipse(ctx, e, f, 0.055, 0.055); fill(ctx, sk)
    if pose == "spear" or spear:
        ctx.move_to(-0.6, -0.9); ctx.line_to(1.1, -1.5); stroke(ctx, 0.04, hexc("#7A5A30"))
        poly(ctx, [(1.1, -1.5), (1.0, -1.42), (1.25, -1.57), (1.03, -1.55)]); fill(ctx, hexc("#9A9A9A"))
    if tool == "magnifier":
        ctx.move_to(0.8, -1.45); ctx.line_to(0.95, -1.6); stroke(ctx, 0.05, hexc("#5A3A20"))
        ellipse(ctx, 1.05, -1.7, 0.13, 0.13); fill(ctx, (0.8, 0.95, 1, 0.5)); ellipse(ctx, 1.05, -1.7, 0.13, 0.13); stroke(ctx, 0.035, hexc("#444444"))
    # cabeza
    ctx.rectangle(-0.05, -1.55, 0.1, 0.12); fill(ctx, sk)
    ellipse(ctx, 0.0, -1.66, 0.13, 0.15); fill(ctx, sk)
    spline(ctx, [(-0.14, -1.66), (-0.12, -1.8), (0.0, -1.84), (0.13, -1.78), (0.14, -1.7), (0.0, -1.75)]); fill(ctx, C(hair))
    eye(ctx, 0.07, -1.67, 0.018, white=False)
    if pose == "scared":
        ellipse(ctx, 0.09, -1.59, 0.025, 0.035); fill(ctx, BLACK)
    else:
        ctx.move_to(0.05, -1.6); ctx.curve_to(0.07, -1.58, 0.1, -1.58, 0.11, -1.61); stroke(ctx, 0.015, BLACK)
    ctx.restore()


def caveman(ctx, x, y, h, t=0.0, facing=1, walk=0.0, pose="spear", skin=0):
    human(ctx, x, y, h, shirt="#8A6A44", skin=skin, pose=pose, t=t, facing=facing, pants="#6E5236", hair="#3A2414", walk=walk)


def scientist(ctx, x, y, h, t=0.0, facing=1, pose="point", tool=None):
    human(ctx, x, y, h, shirt="#F2F2F2", skin=2, pose=pose, t=t, facing=facing, pants="#3A4A6A", hair="#5A3A2A", tool=tool)


def bus(ctx, x, y, L, col="#F2B632"):
    """Autobús de 12 m de largo L px; x = extremo izquierdo, y = suelo."""
    if L < 0.01:
        return
    s = L / 12.0
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    spline(ctx, [(0, -0.6), (0, -3.0), (0.4, -3.2), (11.6, -3.2), (12, -3.0), (12, -0.6)], tension=0.2); fill(ctx, C(col))
    ctx.rectangle(0, -1.0, 12, 0.4); fill(ctx, darker(C(col), 0.2))
    for i in range(7):
        ctx.rectangle(0.6 + i * 1.55, -2.8, 1.25, 1.1); fill(ctx, hexc("#BFE3F2"))
    for wx in (2.3, 9.7):
        ellipse(ctx, wx, -0.55, 0.55, 0.55); fill(ctx, hexc("#2A2A2A")); ellipse(ctx, wx, -0.55, 0.25, 0.25); fill(ctx, hexc("#9A9A9A"))
    ctx.restore()


def car(ctx, x, y, L, col="#E63946"):
    if L < 0.01:
        return
    s = L / 4.5
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    spline(ctx, [(0, -0.35), (0.1, -0.9), (1.2, -1.0), (1.7, -1.45), (3.2, -1.45), (3.7, -1.0), (4.4, -0.9), (4.5, -0.35)], tension=0.3); fill(ctx, C(col))
    poly(ctx, [(1.85, -1.0), (2.1, -1.35), (2.9, -1.35), (3.1, -1.0)]); fill(ctx, hexc("#BFE3F2"))
    for wx in (1.0, 3.6):
        ellipse(ctx, wx, -0.35, 0.36, 0.36); fill(ctx, hexc("#2A2A2A")); ellipse(ctx, wx, -0.35, 0.15, 0.15); fill(ctx, hexc("#BBBBBB"))
    ctx.restore()


def building(ctx, x, y, floors, fh, w, col="#C9B8A6", t=0.0):
    hh = floors * fh
    ctx.rectangle(x, y - hh, w, hh); fill(ctx, C(col))
    ctx.rectangle(x - 6, y - hh - 10, w + 12, 12); fill(ctx, darker(C(col), 0.25))
    for f in range(floors):
        for i in range(3):
            lit = (f * 3 + i) % 4 == 0
            ctx.rectangle(x + w * (0.12 + i * 0.3), y - hh + f * fh + fh * 0.22, w * 0.18, fh * 0.45)
            fill(ctx, hexc("#FFE7A0") if lit else hexc("#8CB8D0"))
    ctx.rectangle(x + w * 0.4, y - fh * 0.7, w * 0.2, fh * 0.7); fill(ctx, darker(C(col), 0.4))


def door(ctx, x, y, h):
    w = h * 0.45
    ctx.rectangle(x - 8, y - h - 8, w + 16, h + 8); fill(ctx, hexc("#E8E0D0"))
    ctx.rectangle(x, y - h, w, h); fill(ctx, hexc("#8A5A34"))
    ctx.rectangle(x + w * 0.12, y - h * 0.9, w * 0.76, h * 0.35); fill(ctx, hexc("#7A4E2C"))
    ctx.rectangle(x + w * 0.12, y - h * 0.48, w * 0.76, h * 0.38); fill(ctx, hexc("#7A4E2C"))
    ellipse(ctx, x + w * 0.85, y - h * 0.5, 6, 6); fill(ctx, hexc("#F2C230"))


def measure_v(ctx, x, y0, y1, k=1.0, col=(1, 1, 1, 1), ticks=True):
    """Flecha vertical de medida que crece con k."""
    yk = y0 + (y1 - y0) * ease(k)
    ctx.move_to(x, y0); ctx.line_to(x, yk); stroke(ctx, 6, col)
    for yy, d in ((y0, 1), (yk, -1)):
        ctx.move_to(x - 22, yy); ctx.line_to(x + 22, yy); stroke(ctx, 6, col)
    if ticks:
        n = 8
        for i in range(1, n):
            yy = y0 + (y1 - y0) * i / n
            if (yy - y0) / (y1 - y0 + 1e-6) <= ease(k):
                ctx.move_to(x - 10, yy); ctx.line_to(x + 10, yy); stroke(ctx, 3, col)


def measure_h(ctx, x0, x1, y, k=1.0, col=(1, 1, 1, 1)):
    xk = x0 + (x1 - x0) * ease(k)
    ctx.move_to(x0, y); ctx.line_to(xk, y); stroke(ctx, 6, col)
    for xx in (x0, xk):
        ctx.move_to(xx, y - 22); ctx.line_to(xx, y + 22); stroke(ctx, 6, col)
    n = 10
    for i in range(1, n):
        xx = x0 + (x1 - x0) * i / n
        if (xx - x0) / (x1 - x0 + 1e-6) <= ease(k):
            ctx.move_to(xx, y - 10); ctx.line_to(xx, y + 10); stroke(ctx, 3, col)


def bubble_q(ctx, x, y, r, a=1.0, ch="?"):
    if r < 0.01:
        return
    ellipse(ctx, x, y, r, r * 0.9); fill(ctx, (1, 1, 1, 0.95 * a))
    poly(ctx, [(x - r * 0.3, y + r * 0.7), (x - r * 0.6, y + r * 1.25), (x + r * 0.05, y + r * 0.8)]); fill(ctx, (1, 1, 1, 0.95 * a))
    if ch == "?":
        ctx.set_source_rgba(0.15, 0.15, 0.2, a)
        ctx.arc(x, y - r * 0.15, r * 0.32, math.pi * 1.05, math.pi * 2.35)
        ctx.set_line_width(r * 0.16); ctx.stroke()
        ctx.move_to(x + r * 0.06, y + r * 0.05); ctx.line_to(x, y + r * 0.25); stroke(ctx, r * 0.16, (0.15, 0.15, 0.2, a))
        ellipse(ctx, x, y + r * 0.5, r * 0.1, r * 0.1); fill(ctx, (0.15, 0.15, 0.2, a))
    elif ch == "!":
        ctx.move_to(x, y - r * 0.5); ctx.line_to(x, y + r * 0.2); stroke(ctx, r * 0.18, (0.9, 0.2, 0.2, a))
        ellipse(ctx, x, y + r * 0.48, r * 0.11, r * 0.11); fill(ctx, (0.9, 0.2, 0.2, a))


def xmark(ctx, x, y, r, k=1.0, col="#E63946"):
    k1, k2 = ease(k * 2), ease(k * 2 - 1)
    ctx.move_to(x - r, y - r); ctx.line_to(x - r + 2 * r * k1, y - r + 2 * r * k1); stroke(ctx, r * 0.28, C(col))
    if k2 > 0:
        ctx.move_to(x + r, y - r); ctx.line_to(x + r - 2 * r * k2, y - r + 2 * r * k2); stroke(ctx, r * 0.28, C(col))


def check(ctx, x, y, r, k=1.0, col="#2BB673"):
    ctx.move_to(x - r, y); ctx.line_to(x - r * 0.3, y + r * 0.7 * min(1, ease(k * 2)) )
    if k > 0.5:
        ctx.line_to(x - r * 0.3 + r * 1.3 * ease(k * 2 - 1), y + r * 0.7 - r * 1.5 * ease(k * 2 - 1))
    stroke(ctx, r * 0.3, C(col))


def arrow(ctx, x0, y0, x1, y1, k=1.0, col=(1, 1, 1, 1), w=10, curve=0.0):
    mx, my = (x0 + x1) / 2 - (y1 - y0) * curve, (y0 + y1) / 2 + (x1 - x0) * curve
    pts = bezier_pts((x0, y0), (mx, my), (mx, my), (x1, y1), 20)
    n = max(2, int(len(pts) * ease(k)))
    ctx.move_to(*pts[0])
    for q in pts[1:n]:
        ctx.line_to(*q)
    stroke(ctx, w, col)
    if k > 0.95:
        a = math.atan2(pts[-1][1] - pts[-3][1], pts[-1][0] - pts[-3][0])
        L = w * 3
        poly(ctx, [(x1, y1), (x1 - L * math.cos(a - 0.5), y1 - L * math.sin(a - 0.5)), (x1 - L * math.cos(a + 0.5), y1 - L * math.sin(a + 0.5))]); fill(ctx, col)


def sparkle(ctx, x, y, r, a, col=(1, 0.97, 0.75)):
    ctx.move_to(x, y - r); ctx.line_to(x + r * 0.22, y - r * 0.22); ctx.line_to(x + r, y)
    ctx.line_to(x + r * 0.22, y + r * 0.22); ctx.line_to(x, y + r); ctx.line_to(x - r * 0.22, y + r * 0.22)
    ctx.line_to(x - r, y); ctx.line_to(x - r * 0.22, y - r * 0.22); ctx.close_path()
    fill(ctx, (*col[:3], a))


def sparkles(ctx, t, x, y, R, n=10, a=1.0, col=(1, 0.97, 0.75)):
    for i in range(n):
        k = (t * 0.8 + i / n) % 1
        ang = i * 2.4
        rr = R * (0.3 + 0.7 * k)
        sparkle(ctx, x + math.cos(ang) * rr, y + math.sin(ang) * rr - 30 * k, 18 * (1 - k) + 4, a * (1 - k), col)


def heart(ctx, x, y, s, col):
    if s < 0.01:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(0, 0.35)
    ctx.curve_to(-0.6, -0.1, -0.35, -0.65, 0, -0.3)
    ctx.curve_to(0.35, -0.65, 0.6, -0.1, 0, 0.35)
    ctx.restore(); fill(ctx, C(col))


def ring_pulse(ctx, x, y, r, t, col=(1, 0.9, 0.3)):
    k = (t * 1.2) % 1
    ellipse(ctx, x, y, r * (1 + 0.3 * k), r * (1 + 0.3 * k)); stroke(ctx, 8 * (1 - k) + 2, (*col[:3], 1 - k))
    ellipse(ctx, x, y, r, r); stroke(ctx, 7, (*col[:3], 0.95))


def speed_lines(ctx, t, y0, y1, n=14, a=0.6, dir=-1):
    for i in range(n):
        y = y0 + (y1 - y0) * ((i * 0.618) % 1)
        x = ((i * 0.37 + t * 2.5) % 1) * (W + 400) - 200
        x = W - x if dir < 0 else x
        L = 80 + 120 * ((i * 0.27) % 1)
        ctx.move_to(x, y); ctx.line_to(x - dir * L, y); stroke(ctx, 5, (1, 1, 1, a))


def shake_lines(ctx, x, y, r, t, a=1.0, n=8):
    for j in range(n):
        ang = -math.pi / 2 + (j - (n - 1) / 2) * 0.32
        k = (t * 3 + j * 0.13) % 1
        r0, r1 = r * (1 + 0.2 * k), r * (1.35 + 0.3 * k)
        ctx.move_to(x + math.cos(ang) * r0, y + math.sin(ang) * r0)
        ctx.line_to(x + math.cos(ang) * r1, y + math.sin(ang) * r1)
    stroke(ctx, 9, (1, 1, 1, a))


def sound_waves(ctx, x, y, t, n=4, R=400, col=(1, 1, 1), a=0.9, dir=0.0, spread=0.9):
    for i in range(n):
        k = (t * 0.8 + i / n) % 1
        r = 40 + R * k
        ctx.arc(x, y, r, dir - spread, dir + spread)
        stroke(ctx, 10 * (1 - k) + 2, (*col[:3], a * (1 - k)))


# ------------------------------------------------------------------ COMIDA Y PEQUEÑOS
def leaf_cluster(ctx, x, y, r, col="#4E9A4A", n=7, t=0.0):
    for i in range(n):
        a = i / n * TAU + 0.3 * math.sin(t + i)
        ellipse(ctx, x + math.cos(a) * r * 0.55, y + math.sin(a) * r * 0.45, r * 0.5, r * 0.22, a); fill(ctx, darker(C(col), 0.1 * (i % 2)))


def fern(ctx, x, y, s, col="#3E8A4A", t=0.0):
    if s < 0.01:
        return
    for k in (-1, 1, -0.5, 0.5, 0):
        ctx.save(); ctx.translate(x, y); ctx.rotate(k * 0.6 + 0.05 * math.sin(t * 1.5 + k)); ctx.scale(s, s)
        ctx.move_to(0, 0); ctx.curve_to(0, -60, 10, -100, 25, -130); stroke(ctx, 5, darker(C(col), 0.2))
        for i in range(8):
            yy = -15 - i * 14; xx = i * 2.5
            for sd in (-1, 1):
                ellipse(ctx, xx + sd * 14, yy, 14 - i, 5, sd * 0.4); fill(ctx, C(col))
        ctx.restore()


def grass_tuft(ctx, x, y, s, col="#6EA84A", t=0.0):
    if s < 0.01:
        return
    for k in range(7):
        sw = 6 * math.sin(t * 1.7 + k)
        ctx.move_to(x + (k - 3) * 6 * s, y); ctx.curve_to(x + (k - 3) * 9 * s, y - 30 * s, x + (k - 3) * 12 * s + sw, y - 50 * s, x + (k - 3) * 15 * s + sw, y - (60 + 10 * (k % 3)) * s)
        stroke(ctx, 5 * s, darker(C(col), 0.08 * (k % 2)))


def fruit(ctx, x, y, r, col="#E63946"):
    ellipse(ctx, x, y, r, r); fill(ctx, C(col))
    ellipse(ctx, x - r * 0.35, y - r * 0.35, r * 0.25, r * 0.2); fill(ctx, (1, 1, 1, 0.5))
    ctx.move_to(x, y - r); ctx.line_to(x + r * 0.2, y - r * 1.4); stroke(ctx, r * 0.18, hexc("#5A3A20"))


def ant(ctx, x, y, s, t=0.0, col="#2A1A12"):
    if s < 0.01:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    for i in range(3):
        a = 0.4 * math.sin(t * 20 + i)
        ctx.move_to(-2 + i * 6, 0); ctx.line_to(-6 + i * 6 + a * 4, 9); stroke(ctx, 1.6, C(col))
        ctx.move_to(-2 + i * 6, 0); ctx.line_to(-6 + i * 6 - a * 4, -9); stroke(ctx, 1.6, C(col))
    ellipse(ctx, -9, 0, 6, 4.5); fill(ctx, C(col)); ellipse(ctx, 2, 0, 4, 3); fill(ctx, C(col)); ellipse(ctx, 11, 0, 4.5, 4); fill(ctx, C(col))
    ctx.restore()


def termite_mound(ctx, x, y, h, col="#B07A48"):
    spline(ctx, [(x - h * 0.4, y), (x - h * 0.3, y - h * 0.5), (x - h * 0.12, y - h), (x + h * 0.08, y - h * 0.85), (x + h * 0.25, y - h * 0.45), (x + h * 0.42, y)])
    fill(ctx, C(col))
    for i in range(5):
        ellipse(ctx, x - h * 0.15 + i * h * 0.08, y - h * (0.2 + 0.12 * i), 6, 4); fill(ctx, darker(C(col), 0.35))


def fish_small(ctx, x, y, s, t=0.0, col="#F2A93B", facing=1):
    if s < 0.01:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s)
    w_ = 0.3 * math.sin(t * 12)
    poly(ctx, [(-40, 0), (-75, -24 + 10 * w_), (-75, 24 + 10 * w_)]); fill(ctx, darker(C(col), 0.1))
    ellipse(ctx, 0, 0, 50, 24); fill(ctx, C(col))
    ellipse(ctx, 28, -6, 6, 6); fill(ctx, BLACK)
    ctx.restore()


def squid(ctx, x, y, s, t=0.0, col="#E8907A"):
    if s < 0.01:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    for i in range(6):
        ctx.move_to(-30, -10 + i * 4); ctx.curve_to(-60, -10 + i * 5 + 8 * math.sin(t * 6 + i), -80, i * 6, -100, -5 + i * 7 + 10 * math.sin(t * 5 + i))
        stroke(ctx, 6, C(col))
    ellipse(ctx, 10, 0, 50, 20); fill(ctx, C(col))
    poly(ctx, [(50, 0), (70, -22), (70, 22)]); fill(ctx, darker(C(col), 0.1))
    ellipse(ctx, -20, -4, 7, 7); fill(ctx, BLACK)
    ctx.restore()


def jellyfish(ctx, x, y, s, t=0.0, col="#F2B8E0"):
    if s < 0.01:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    pulse = 1 + 0.08 * math.sin(t * 4)
    for i in range(5):
        ctx.move_to(-30 + i * 15, 0)
        for j in range(1, 8):
            ctx.line_to(-30 + i * 15 + 8 * math.sin(t * 3 + j + i), j * 14)
        stroke(ctx, 3, (*C(col)[:3], 0.7))
    ctx.move_to(-45 * pulse, 0); ctx.curve_to(-45 * pulse, -60, 45 * pulse, -60, 45 * pulse, 0); ctx.close_path(); fill(ctx, (*C(col)[:3], 0.8))
    ctx.restore()


def krill_swarm(ctx, cx, cy, R, t, n=80, a=1.0, col="#F28C6A", seed=3):
    rr = random.Random(seed)
    for i in range(n):
        ang = rr.uniform(0, TAU); d = R * rr.random() ** 0.5
        x = cx + math.cos(ang) * d + 8 * math.sin(t * 2 + i)
        y = cy + math.sin(ang) * d * 0.6 + 6 * math.cos(t * 2.3 + i)
        ellipse(ctx, x, y, 7, 3, 0.3 * math.sin(i)); fill(ctx, (*C(col)[:3], a))


def worm(ctx, x, y, s, t=0.0, col="#C9645A"):
    if s < 0.01:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    for j in range(14):
        px = j * 6; py = 7 * math.sin(t * 9 + j * 0.6)
        ctx.line_to(px, py) if j else ctx.move_to(px, py)
    stroke(ctx, 13, C(col))
    ctx.restore()


def egg(ctx, x, y, h, col="#F2EAD8", spots=None, wob=0.0):
    if h < 0.01:
        return
    ctx.save(); ctx.translate(x, y); ctx.rotate(wob)
    ctx.move_to(0, -h); ctx.curve_to(h * 0.45, -h, h * 0.6, -h * 0.25, h * 0.55, -h * 0.05 - h * 0.25)
    ctx.curve_to(h * 0.5, h * 0.0, h * 0.2, 0, 0, 0); ctx.curve_to(-h * 0.2, 0, -h * 0.5, h * 0.0, -h * 0.55, -h * 0.3)
    ctx.curve_to(-h * 0.6, -h * 0.25 - h * 0.1, -h * 0.45, -h, 0, -h); ctx.close_path(); fill(ctx, C(col))
    ellipse(ctx, -h * 0.18, -h * 0.65, h * 0.1, h * 0.16); fill(ctx, (1, 1, 1, 0.5))
    if spots:
        for i in range(6):
            ellipse(ctx, -h * 0.25 + (i * 0.37 % 1) * h * 0.5, -h * 0.2 - (i * 0.61 % 1) * h * 0.6, h * 0.04, h * 0.03); fill(ctx, C(spots))
    ctx.restore()


def nest(ctx, x, y, w):
    ellipse(ctx, x, y, w, w * 0.3); fill(ctx, hexc("#8A6A3A"))
    for i in range(14):
        a = i / 14 * math.pi
        ctx.move_to(x - w + i * w / 7, y - w * 0.1); ctx.line_to(x - w + i * w / 7 + 20, y + w * 0.2); stroke(ctx, 4, hexc("#6E4E2A"))


def skull(ctx, x, y, s, kind="mammal", col="#EDE3C8"):
    """Cráneo de perfil (mira a la derecha)."""
    if s < 0.01:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    c = C(col)
    if kind == "mammal":
        spline(ctx, [(-1.0, -0.1), (-0.7, -0.55), (0.0, -0.6), (0.7, -0.35), (1.0, -0.1), (0.95, 0.15), (0.2, 0.15), (-0.6, 0.3), (-0.95, 0.2)]); fill(ctx, c)
        ellipse(ctx, -0.25, -0.22, 0.2, 0.16); fill(ctx, darker(c, 0.55))
        ellipse(ctx, -0.55, 0.05, 0.22, 0.12); fill(ctx, darker(c, 0.4))
        for i in range(8):
            xx = -0.1 + i * 0.13
            poly(ctx, [(xx - 0.05, 0.13), (xx, 0.32 if i in (5, 6) else 0.22), (xx + 0.05, 0.13)]); fill(ctx, lighter(c, 0.2))
        spline(ctx, [(-0.6, 0.35), (0.0, 0.3), (0.9, 0.3), (0.95, 0.45), (0.0, 0.55), (-0.7, 0.55)]); fill(ctx, darker(c, 0.08))
    elif kind == "dino":
        spline(ctx, [(-1.0, 0.0), (-0.8, -0.5), (0.0, -0.45), (0.9, -0.15), (1.05, 0.1), (0.3, 0.2), (-0.7, 0.35)]); fill(ctx, c)
        for xx, r in ((-0.55, 0.16), (-0.1, 0.13), (0.45, 0.08)):
            ellipse(ctx, xx, -0.15, r, r * 1.2); fill(ctx, darker(c, 0.55))
        for i in range(9):
            xx = -0.4 + i * 0.16
            poly(ctx, [(xx - 0.04, 0.15), (xx, 0.33), (xx + 0.04, 0.15)]); fill(ctx, lighter(c, 0.2))
    ctx.restore()


def bones(ctx, x, y, s, col="#EDE3C8"):
    if s < 0.01:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    c = C(col)
    for (a, b, c2, d) in ((-1.2, 0, 1.2, -0.1), (-0.8, 0.25, 0.6, 0.45), (-0.3, -0.2, 0.9, 0.3)):
        ctx.move_to(a, b); ctx.line_to(c2, d); stroke(ctx, 0.12, c)
        for (px, py) in ((a, b), (c2, d)):
            ellipse(ctx, px, py - 0.05, 0.08, 0.08); fill(ctx, c); ellipse(ctx, px, py + 0.05, 0.08, 0.08); fill(ctx, c)
    for i in range(6):
        ctx.arc(0.2 + i * 0.0, -0.3, 0.35 + i * 0.12, math.pi * 1.1, math.pi * 1.6)
        stroke(ctx, 0.07, c)
    ctx.restore()


def footprint(ctx, x, y, s, a=1.0, col="#5A4030", toes=3):
    ellipse(ctx, x, y, s * 0.5, s * 0.6); fill(ctx, (*C(col)[:3], a))
    for i in range(toes):
        ang = -math.pi / 2 + (i - (toes - 1) / 2) * 0.5
        ellipse(ctx, x + math.cos(ang) * s * 0.85, y + math.sin(ang) * s * 0.85, s * 0.18, s * 0.25, ang + math.pi / 2); fill(ctx, (*C(col)[:3], a))


def cave_mouth(ctx, x, y, w, h, t=0.0, inner="#1A1210", col="#6E5E52"):
    spline(ctx, [(x - w * 0.9, y), (x - w * 0.8, y - h * 0.9), (x - w * 0.2, y - h * 1.35), (x + w * 0.5, y - h * 1.2), (x + w * 0.95, y - h * 0.7), (x + w, y)])
    fill(ctx, C(col))
    spline(ctx, [(x - w * 0.55, y), (x - w * 0.5, y - h * 0.6), (x, y - h * 0.85), (x + w * 0.5, y - h * 0.55), (x + w * 0.55, y)]); fill(ctx, C(inner))


def campfire(ctx, x, y, s, t):
    for i in range(3):
        ctx.move_to(x - 40 * s, y - i * 4); ctx.line_to(x + 40 * s, y - 10 * s + i * 4); stroke(ctx, 9 * s, hexc("#6E4A2A"))
    for i, c in enumerate(("#F2542D", "#F5A623", "#FFE066")):
        f = 1 + 0.15 * math.sin(t * 12 + i)
        r = (40 - i * 11) * s
        ctx.move_to(x - r, y - 5); ctx.curve_to(x - r, y - r * 1.5 * f, x, y - r * 2.6 * f, x, y - r * 2.8 * f)
        ctx.curve_to(x, y - r * 2.6 * f, x + r, y - r * 1.5 * f, x + r, y - 5); ctx.close_path(); fill(ctx, hexc(c))


def cage(ctx, x, y, w, h, col="#5A5A5E"):
    ctx.rectangle(x, y - h, w, 14); fill(ctx, C(col))
    ctx.rectangle(x, y - 14, w, 14); fill(ctx, C(col))
    for i in range(int(w / 40) + 1):
        ctx.move_to(x + i * 40, y - h); ctx.line_to(x + i * 40, y); stroke(ctx, 7, C(col))


def ship(ctx, x, y, s, t=0.0):
    if s < 0.01:
        return
    ctx.save(); ctx.translate(x, y + 6 * math.sin(t * 1.5)); ctx.rotate(0.03 * math.sin(t * 1.2)); ctx.scale(s, s)
    poly(ctx, [(-1.2, -0.1), (1.3, -0.1), (1.0, 0.3), (-1.0, 0.3)]); fill(ctx, hexc("#6E4A2A"))
    ctx.rectangle(-1.15, -0.15, 2.4, 0.07); fill(ctx, hexc("#E8D8B0"))
    for mx, h in ((-0.5, 1.4), (0.4, 1.6)):
        ctx.move_to(mx, -0.1); ctx.line_to(mx, -0.1 - h); stroke(ctx, 0.05, hexc("#4A3220"))
        for j in range(3):
            yy = -0.25 - j * h * 0.32
            spline(ctx, [(mx - 0.38 + j * 0.06, yy), (mx, yy - h * 0.28), (mx + 0.38 - j * 0.06, yy), (mx + 0.32, yy + 0.02 - h * 0.05)], closed=True)
            fill(ctx, hexc("#F4EEDF"))
    ctx.restore()


def dna(ctx, x, y, h, t, a=1.0):
    for i in range(24):
        k = i / 23
        yy = y - h / 2 + h * k
        ph = t * 2 + k * 8
        x1 = x + 60 * math.sin(ph); x2 = x - 60 * math.sin(ph)
        if i % 2 == 0:
            ctx.move_to(x1, yy); ctx.line_to(x2, yy); stroke(ctx, 5, (1, 1, 1, 0.5 * a))
        ellipse(ctx, x1, yy, 10, 10); fill(ctx, (0.35, 0.7, 1, a))
        ellipse(ctx, x2, yy, 10, 10); fill(ctx, (1, 0.45, 0.55, a))


def clock(ctx, x, y, r, t, speed=6.0):
    ellipse(ctx, x, y, r, r); fill(ctx, (1, 1, 1, 0.95))
    ellipse(ctx, x, y, r, r); stroke(ctx, r * 0.08, hexc("#2A2A3A"))
    for i in range(12):
        a = i / 12 * TAU
        ctx.move_to(x + math.cos(a) * r * 0.8, y + math.sin(a) * r * 0.8); ctx.line_to(x + math.cos(a) * r * 0.9, y + math.sin(a) * r * 0.9)
        stroke(ctx, r * 0.04, hexc("#2A2A3A"))
    a1 = t * speed; a2 = t * speed / 12
    ctx.move_to(x, y); ctx.line_to(x + math.sin(a1) * r * 0.75, y - math.cos(a1) * r * 0.75); stroke(ctx, r * 0.05, hexc("#E63946"))
    ctx.move_to(x, y); ctx.line_to(x + math.sin(a2) * r * 0.5, y - math.cos(a2) * r * 0.5); stroke(ctx, r * 0.07, hexc("#2A2A3A"))


def thermometer(ctx, x, y, h, level, col="#E63946"):
    ctx.rectangle(x - 18, y - h, 36, h); fill(ctx, (1, 1, 1, 0.9))
    ellipse(ctx, x, y + 10, 34, 34); fill(ctx, C(col))
    ctx.rectangle(x - 9, y - h * level, 18, h * level + 10); fill(ctx, C(col))


def magnifier(ctx, x, y, r, a=1.0):
    ctx.move_to(x + r * 0.7, y + r * 0.7); ctx.line_to(x + r * 1.6, y + r * 1.6); stroke(ctx, r * 0.25, (0.35, 0.22, 0.12, a))
    ellipse(ctx, x, y, r, r); stroke(ctx, r * 0.15, (0.25, 0.25, 0.3, a))


def scale_balance(ctx, cx, cy, w, tilt, t=0.0):
    ctx.save(); ctx.translate(cx, cy)
    poly(ctx, [(-40, 0), (40, 0), (0, -260)]); fill(ctx, hexc("#5A5A66"))
    ctx.save(); ctx.translate(0, -260); ctx.rotate(tilt)
    ctx.rectangle(-w / 2, -8, w, 16); fill(ctx, hexc("#3A3A46"))
    ctx.restore()
    ctx.restore()
    lx = cx - w / 2 * math.cos(tilt); ly = cy - 260 - w / 2 * math.sin(tilt)
    rx = cx + w / 2 * math.cos(tilt); ry = cy - 260 + w / 2 * math.sin(tilt)
    return (lx, ly), (rx, ry)


def elephant(ctx, x, y, h, col="#8C8C94", t=0.0, facing=1):
    """Elefante africano de referencia; h = altura de hombros en px."""
    if h < 0.01:
        return
    from animals import Quad
    e = Quad(col=col, leg=0.55, lw=0.16, foot="column", bh=0.55, neck=0.04, neck_ang=10, head=(0.35, 0.32), snout=0.4, ear="big",
             tail=0.3, tail_type="tuft", tail_ang=70, extras=[("trunk", dict(len=0.7)), ("tusks_up", dict(len=0.35, curve=0.6))])
    s = h / 1.05
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s); e.draw(ctx, t, walk=0.0); ctx.restore()


def white_shark(ctx, x, y, L, t=0.0, col="#7A8C9A", facing=1):
    if L < 0.01:
        return
    from animals import Swimmer
    sh = Swimmer(col=col, belly="#EEF2F4", length=1.0, height=0.16, tail="shark", dorsal=0.13, pect=0.17, eye=0.014, eye_x=0.3)
    ctx.save(); ctx.translate(x, y); ctx.scale(L * facing, L); sh.draw(ctx, t); ctx.restore()


def blob_animal(ctx, x, y, s, kind, t=0.0, col=None):
    """Siluetas simples de otros animales (para comparaciones): perro, cerdo, rata, gato, caballo, pavo, paloma, vaca, koala, wombat, canguro."""
    if s < 0.01:
        return
    from animals import Quad, Biped
    defs = {
        "dog": (Quad, dict(col=col or "#B07A48", leg=0.38, lw=0.07, foot="paw", bh=0.36, neck=0.15, neck_ang=40, head=(0.32, 0.18), snout=0.5, ear="point", tail=0.35, tail_ang=-20)),
        "pig": (Quad, dict(col=col or "#F2A7A0", leg=0.22, lw=0.09, foot="hoof", bh=0.5, neck=0.03, head=(0.3, 0.22), snout=0.4, ear="point", tail=0.12)),
        "rat": (Quad, dict(col=col or "#8A8580", leg=0.12, lw=0.05, foot="paw", bh=0.4, neck=0.02, head=(0.35, 0.18), snout=0.7, ear="round", tail=0.8, tail_w=0.025, tail_ang=-5)),
        "horse": (Quad, dict(col=col or "#8A5A3A", leg=0.6, lw=0.08, bh=0.42, neck=0.35, neck_ang=55, head=(0.38, 0.16), snout=0.6, ear="point", tail=0.4, tail_type="bushy", tail_ang=60, extras=[("mane", {})])),
        "cow": (Quad, dict(col=col or "#F2F2F2", pat="spots", patc="#2A2A2A", leg=0.42, lw=0.1, bh=0.5, neck=0.1, neck_ang=10, head=(0.32, 0.2), snout=0.5, ear="point", tail=0.45, tail_type="tuft", tail_ang=75, extras=[("bull_horns", dict(len=0.12))])),
        "rhino": (Quad, dict(col=col or "#8A8A8E", leg=0.32, lw=0.15, foot="column", bh=0.5, neck=0.04, neck_ang=-10, head=(0.42, 0.22), snout=0.55, ear="point", tail=0.15, tail_type="tuft", tail_ang=70, extras=[("nose_horn", dict(len=0.3, second=0.12))])),
        "giraffe": (Quad, dict(col=col or "#E8B84A", pat="spots", patc="#9A5A2A", leg=0.75, lw=0.07, bh=0.38, rump=-0.03, neck=0.9, neck_ang=70, neck_w=0.1, head=(0.26, 0.12), snout=0.5, ear="point", tail=0.4, tail_type="tuft", tail_ang=75)),
        "zebra": (Quad, dict(col=col or "#F4F2EC", pat="stripes", patc="#1E1E1E", leg=0.5, lw=0.075, bh=0.4, neck=0.28, neck_ang=38, head=(0.34, 0.15), snout=0.6, ear="point", tail=0.35, tail_type="tuft", tail_ang=65, extras=[("mane", dict(c="#1E1E1E")), ("face_stripes", {})])),
        "bear": (Quad, dict(col=col or "#6A4A32", leg=0.4, lw=0.16, foot="claw", bh=0.55, hump=0.06, neck=0.08, neck_ang=10, head=(0.36, 0.24), snout=0.55, ear="round", tail=0.05)),
        "wombat": (Quad, dict(col=col or "#7A6650", leg=0.15, lw=0.1, foot="claw", bh=0.55, neck=0.03, head=(0.32, 0.25), snout=0.4, ear="round", tail=0.03)),
        "koala": (Quad, dict(col=col or "#9A9A9E", leg=0.25, lw=0.1, foot="claw", bh=0.5, neck=0.05, neck_ang=40, head=(0.32, 0.3), snout=0.2, ear="round", tail=0.03)),
        "komodo": (Quad, dict(col=col or "#7A7258", leg=0.18, lw=0.08, foot="claw", sprawl=True, bh=0.25, neck=0.12, neck_ang=8, head=(0.3, 0.13), snout=0.6, tail=1.0, tail_type="thick", tail_ang=6)),
        "hedgehog": (Quad, dict(col=col or "#8A6A4A", leg=0.1, lw=0.06, foot="paw", bh=0.5, neck=0.0, head=(0.3, 0.2), snout=0.6, tail=0.02, extras=[("quills", dict(c="#5A4030"))])),
        "manatee": None,
        "turkey": (Biped, dict(col=col or "#6A4A3A", feathers=True, body=(0.5, 0.45), hip_h=0.4, leg_w=0.06, neck=0.25, neck_ang=70, neck_w=0.08, head=(0.14, 0.12), beak="plain", tail=0.4, tail_type="bird", arm=0, wing=0.25, extras=[("wattle", {})])),
        "pigeon": (Biped, dict(col=col or "#8A96A6", feathers=True, body=(0.5, 0.4), hip_h=0.22, leg_w=0.05, neck=0.12, neck_ang=55, neck_w=0.14, head=(0.18, 0.15), beak="plain", tail=0.3, tail_type="bird", arm=0, wing=0.35, extras=[("bird_feet", dict(c="#D9605A"))])),
        "eagle": (Biped, dict(col=col or "#5A3A22", feathers=True, body=(0.5, 0.35), hip_h=0.3, leg_w=0.06, neck=0.12, neck_ang=40, neck_w=0.14, head=(0.2, 0.15), beak="hook", tail=0.3, tail_type="bird", arm=0, wing=0.9, extras=[("bird_feet", dict(c="#E8B83A"))])),
        "kangaroo": (Biped, dict(col=col or "#B07A48", body=(0.45, 0.4), body_ang=-45, hip_h=0.35, leg_w=0.12, neck=0.15, neck_ang=70, head=(0.3, 0.16), snout=0.5, arm=0.15, tail=0.8, tail_w=0.14, tail_ang=-5)),
        "lion": (Quad, dict(col=col or "#D9A55A", leg=0.42, lw=0.1, foot="paw", bh=0.42, neck=0.1, neck_ang=20, head=(0.34, 0.24), snout=0.5, ear="round", tail=0.55, tail_type="tuft", tail_ang=40, extras=[("mane", dict(c="#8A5A2A")), ("beard", {})])),
        "deer": (Quad, dict(col=col or "#B07A48", leg=0.55, lw=0.07, bh=0.38, neck=0.25, neck_ang=45, head=(0.3, 0.14), snout=0.6, ear="point", tail=0.08, tail_ang=-30, extras=[("antlers", dict(span=0.45))])),
        "moose": (Quad, dict(col=col or "#4A3426", leg=0.6, lw=0.085, bh=0.45, hump=0.08, neck=0.18, neck_ang=25, head=(0.4, 0.18), snout=0.6, ear="point", tail=0.06, extras=[("antlers", dict(span=0.6))])),
        "camel": (Quad, dict(col=col or "#C9A06A", leg=0.62, lw=0.07, bh=0.4, hump=0.18, neck=0.4, neck_ang=20, head=(0.3, 0.14), snout=0.6, ear="round", tail=0.25, tail_type="tuft", tail_ang=70)),
        "crocodile": (Quad, dict(col=col or "#5A6A3A", pat="armor", patc="#3E4A28", leg=0.12, lw=0.07, foot="claw", sprawl=True, bh=0.2, neck=0.05, neck_ang=0, head=(0.55, 0.12), snout=0.9, snout_h=0.5, tail=1.0, tail_type="thick", tail_ang=3)),
        "dolphin": None,
    }
    if kind == "dolphin":
        from animals import Swimmer
        d = Swimmer(col=col or "#7A92A8", length=1.0, height=0.15, profile=[(0, 0.05, 0.05), (0.1, 0.4, 0.3), (0.25, 1.0, 1.0), (0.6, 0.7, 0.7), (1, 0.12, 0.1)], tail="whale", dorsal=0.12, pect=0.12, mouth="beak", eye_x=0.42)
        ctx.save(); ctx.translate(x, y); ctx.scale(s, s); d.draw(ctx, t); ctx.restore(); return
    if kind == "manatee":
        from animals import Swimmer
        d = Swimmer(col=col or "#8A8A8A", length=1.0, height=0.2, profile=[(0, 0.4, 0.45), (0.12, 0.75, 0.8), (0.45, 1.0, 1.05), (0.8, 0.55, 0.5), (1, 0.15, 0.12)], tail="paddle", dorsal=0, pect=0.12, mouth="manatee", eye_x=0.12, eye=0.01)
        ctx.save(); ctx.translate(x, y); ctx.scale(s, s); d.draw(ctx, t); ctx.restore(); return
    K, prm = defs[kind]
    a = K(**prm)
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); a.draw(ctx, t, walk=0.0); ctx.restore()


# ------------------------------------------------------------------ MAPA
_WORLD = None


def world():
    global _WORLD
    if _WORLD is None:
        _WORLD = json.load(open(os.path.join(HERE, "world110m.json")))
    return _WORLD


CONT = {
    "north_america": ["United States of America", "Canada", "Mexico", "Greenland", "Guatemala", "Honduras", "Nicaragua", "Cuba", "Panama", "Costa Rica", "Belize", "El Salvador", "Dominican Rep.", "Haiti", "Jamaica", "Bahamas", "Puerto Rico"],
    "central_america": ["Mexico", "Guatemala", "Honduras", "Nicaragua", "Panama", "Costa Rica", "Belize", "El Salvador"],
    "south_america": ["Brazil", "Argentina", "Chile", "Peru", "Colombia", "Venezuela", "Bolivia", "Ecuador", "Paraguay", "Uruguay", "Guyana", "Suriname", "Fr. S. Antarctic Lands"],
    "europe": ["France", "Germany", "Spain", "Italy", "United Kingdom", "Ireland", "Poland", "Portugal", "Netherlands", "Belgium", "Switzerland", "Austria", "Czechia", "Slovakia", "Hungary",
               "Romania", "Bulgaria", "Greece", "Serbia", "Croatia", "Bosnia and Herz.", "Slovenia", "Albania", "Macedonia", "Montenegro", "Kosovo", "Denmark", "Norway", "Sweden", "Finland",
               "Estonia", "Latvia", "Lithuania", "Belarus", "Ukraine", "Moldova", "Luxembourg", "Iceland"],
    "africa": ["Algeria", "Angola", "Benin", "Botswana", "Burkina Faso", "Burundi", "Cameroon", "Central African Rep.", "Chad", "Congo", "Dem. Rep. Congo", "Côte d'Ivoire", "Djibouti", "Egypt",
               "Eq. Guinea", "Eritrea", "Ethiopia", "Gabon", "Gambia", "Ghana", "Guinea", "Guinea-Bissau", "Kenya", "Lesotho", "Liberia", "Libya", "Madagascar", "Malawi", "Mali", "Mauritania",
               "Morocco", "Mozambique", "Namibia", "Niger", "Nigeria", "Rwanda", "Senegal", "Sierra Leone", "Somalia", "South Africa", "S. Sudan", "Sudan", "eSwatini", "Tanzania", "Togo", "Tunisia",
               "Uganda", "W. Sahara", "Zambia", "Zimbabwe", "Somaliland"],
    "north_africa": ["Egypt", "Libya", "Tunisia", "Algeria", "Morocco", "W. Sahara", "Sudan"],
    "asia": ["China", "India", "Mongolia", "Russia", "Kazakhstan", "Japan", "South Korea", "North Korea", "Vietnam", "Thailand", "Myanmar", "Laos", "Cambodia", "Malaysia", "Indonesia",
             "Philippines", "Pakistan", "Afghanistan", "Iran", "Iraq", "Saudi Arabia", "Turkey", "Syria", "Uzbekistan", "Turkmenistan", "Kyrgyzstan", "Tajikistan", "Nepal", "Bangladesh",
             "Bhutan", "Sri Lanka", "Yemen", "Oman", "Jordan", "Israel", "Lebanon", "Azerbaijan", "Georgia", "Armenia", "Taiwan", "United Arab Emirates", "Kuwait", "Qatar"],
    "southeast_asia": ["Vietnam", "Thailand", "Myanmar", "Laos", "Cambodia", "Malaysia", "Indonesia"],
    "oceania": ["Australia", "New Zealand", "Papua New Guinea"],
}


def project(lon, lat, view):
    """view = (lon0, lat0, px por grado, cx, cy)"""
    lon0, lat0, k, cx, cy = view
    return cx + (lon - lon0) * k, cy - (lat - lat0) * k * 1.12


def world_map(ctx, view, highlight=(), hcol="#F2C230", hk=1.0, land="#7FB07A", sea="#4E8FB8", t=0.0, y0=0, y1=H, pulse=True):
    grad_v(ctx, y0, y1, mix(C(sea), (1, 1, 1, 1), 0.1), darker(C(sea), 0.25))
    for i in range(10):
        y = y0 + (i + 0.5) * (y1 - y0) / 10
        ctx.move_to(0, y); ctx.line_to(W, y); stroke(ctx, 1.5, (1, 1, 1, 0.08))
    hl = set()
    for h in highlight:
        hl.update(CONT.get(h, [h]))
    hc = C(hcol)
    for name, polys in world().items():
        if name == "Antarctica" and view[1] > -30:
            continue
        on = name in hl
        col = mix(C(land), hc, hk if on else 0.0)
        if on and pulse:
            col = mix(col, (1, 1, 1, 1), 0.15 * (0.5 + 0.5 * math.sin(t * 5)))
        for ring in polys:
            pts = [project(lo, la, view) for lo, la in ring]
            if all(p[0] < -200 or p[0] > W + 200 for p in pts[::5]):
                continue
            ctx.move_to(*pts[0])
            for p in pts[1:]:
                ctx.line_to(*p)
            ctx.close_path()
            ctx.set_source_rgba(*col); ctx.fill_preserve()
            ctx.set_source_rgba(*darker(C(land), 0.25)[:3], 0.5); ctx.set_line_width(1.2); ctx.stroke()


def map_pin(ctx, x, y, s, t, col="#E63946", drop=1.0):
    yy = y - (1 - ease(drop)) * 300
    ellipse(ctx, x, y + 4, 18 * s * ease(drop), 6 * s * ease(drop)); fill(ctx, (0, 0, 0, 0.3))
    ctx.move_to(x, yy); ctx.curve_to(x - 40 * s, yy - 50 * s, x - 34 * s, yy - 95 * s, x, yy - 95 * s)
    ctx.curve_to(x + 34 * s, yy - 95 * s, x + 40 * s, yy - 50 * s, x, yy); fill(ctx, C(col))
    ellipse(ctx, x, yy - 68 * s, 14 * s, 14 * s); fill(ctx, (1, 1, 1, 1))
    k = (t * 1.2) % 1
    if drop >= 1:
        ellipse(ctx, x, y, 30 * s + 60 * s * k, 12 * s + 24 * s * k); stroke(ctx, 4, (*C(col)[:3], 1 - k))


def map_view(region):
    """Vistas predefinidas (lon0, lat0, px/grado)."""
    V = {
        "world": (10, 10, 3.0), "mexico": (-99, 21, 22), "cdmx": (-99.1, 19.3, 160), "south_america": (-60, -18, 9.5), "north_america": (-100, 45, 7.5),
        "americas": (-80, 5, 5.0), "africa": (20, 2, 8.5), "europe": (15, 52, 13), "asia": (95, 40, 5.5), "australia": (134, -27, 11), "oceania": (148, -28, 8),
        "egypt": (30, 27, 22), "mongolia": (103, 46, 17), "siberia": (110, 62, 7), "south_africa": (24, -29, 20), "congo": (23, -1, 18), "arctic": (-40, 72, 6),
        "iceland": (-19, 65, 30), "north_atlantic": (-30, 55, 6.5), "tasmania": (146.5, -42, 60), "new_zealand": (172, -41, 22), "mauritius": (57.5, -20.2, 260),
        "indian_ocean": (65, -15, 6), "poland": (20, 52, 30), "netherlands": (5, 52.3, 50), "france": (3, 46, 28), "ireland": (-8, 53.4, 45), "bering": (175, 56, 14),
        "eurasia": (60, 48, 4.2), "africa_eurasia": (40, 25, 3.8), "na_eu_asia": (40, 45, 2.6), "tropics": (10, 0, 3.0),
    }
    lon0, lat0, k = V[region]
    return (lon0, lat0, k, W / 2, 880)
