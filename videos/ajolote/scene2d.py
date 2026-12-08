"""Escenas 2D del ajolote."""
import math
import cairo
from lib2d import *  # noqa

# ---------------------------------------------------------------- paleta
PINK = hexc("#F5A6B8")
PINK_D = hexc("#E3889E")
PINK_FAR = hexc("#D97C93")
BELLY = hexc("#FCD3DB")
FIN = hexc("#F9C4D0", 0.92)
GILL = hexc("#E0466E")
GILL_F = hexc("#F2708F")
GILL_FAR = hexc("#B8385A")
EYE = hexc("#22121A")
MOUTH = hexc("#B8506A")
BLUSH = hexc("#F27B98", 0.55)


# ---------------------------------------------------------------- ajolote (perfil)
def gill_frond(ctx, x, y, ang, ln, col, colf, w=0.024):
    n = 7
    pts = []
    for i in range(n + 1):
        k = i / n
        a = ang + 0.35 * k * k
        pts.append((x + math.cos(a) * ln * k, y + math.sin(a) * ln * k, a))
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    # filamentos
    ctx.set_line_width(w * 0.55)
    ctx.set_source_rgba(*colf)
    for i in range(2, n + 1):
        px, py, a = pts[i]
        fl = 0.045 * (1 - 0.45 * i / n)
        for s in (-1, 1):
            pa = a + s * 1.25
            ctx.move_to(px, py)
            ctx.line_to(px + math.cos(pa) * fl, py + math.sin(pa) * fl)
    ctx.stroke()
    ctx.set_line_width(w)
    ctx.set_source_rgba(*col)
    ctx.move_to(pts[0][0], pts[0][1])
    for px, py, _ in pts[1:]:
        ctx.line_to(px, py)
    ctx.stroke()


def leg(ctx, bx, by, swing, col, grow=1.0):
    if grow <= 0.01:
        return
    ctx.save(); ctx.translate(bx, by); ctx.scale(grow, grow)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    a1 = math.pi / 2 + 0.35 + swing
    kx, ky = math.cos(a1) * 0.085, math.sin(a1) * 0.085
    a2 = a1 - 0.7 - swing * 0.4
    fx, fy = kx + math.cos(a2) * 0.075, ky + math.sin(a2) * 0.075
    ctx.set_source_rgba(*col)
    ctx.set_line_width(0.048)
    ctx.move_to(0, 0); ctx.line_to(kx, ky); ctx.line_to(fx, fy); ctx.stroke()
    ctx.set_line_width(0.02)
    for j in range(4):
        ta = a2 - 0.6 + j * 0.4
        ctx.move_to(fx, fy); ctx.line_to(fx + math.cos(ta) * 0.04, fy + math.sin(ta) * 0.04)
    ctx.stroke()
    ctx.restore()


def axolotl_side(ctx, t, swim=1.0, walk=0.0, mouth=0.0, back_leg_grow=1.0, blink=False, tint=None, gills=1.0, body=None, spots=None, finsz=1.0, tail_grow=1.0):
    ph = t * TAU * (1.1 + 0.6 * swim)
    col = PINK if tint is None else mix(PINK, tint, 0.25)
    if body is not None: col = body
    fin = FIN if body is None else mix(body, (1, 1, 1, 0.9), 0.25)
    belly = BELLY if body is None else mix(body, (1, 1, 1, 1), 0.2)
    farc = PINK_FAR if body is None else mix(body, (0, 0, 0, 1), 0.25)
    # patas lejanas
    lp = walk * 0.55 * math.sin(ph)
    leg(ctx, 0.22, 0.04, -lp, farc)
    leg(ctx, -0.13, 0.04, lp, farc)
    # agallas lejanas
    for i, (ang, ln) in enumerate([(-1.6, 0.19), (-2.1, 0.21), (-2.6, 0.18)]):
        sw = 0.13 * math.sin(t * 2.6 + i * 0.9)
        if gills > 0.02: gill_frond(ctx, 0.31 - i * 0.02, -0.1 + i * 0.04, ang + sw + 0.15, ln * gills, GILL_FAR, GILL_FAR, w=0.026 * gills)
    # cola + aleta
    N = 36
    L = 0.76 * (0.25 + 0.75 * tail_grow)
    top, bot, ctop, cbot = [], [], [], []
    for i in range(N + 1):
        k = i / N
        x = -0.02 - L * k
        amp = (0.035 + 0.05 * swim) * k ** 1.4
        yc = amp * math.sin(ph - k * 5.0)
        h = 0.098 * (1 - k) ** 0.75 + 0.004
        ft = h + finsz * 0.075 * math.sin(math.pi * min(1, k * 1.05)) ** 0.6
        fb = h + finsz * 0.045 * math.sin(math.pi * min(1, k * 1.1)) ** 0.7
        top.append((x, yc - ft)); bot.append((x, yc + fb))
        ctop.append((x, yc - h)); cbot.append((x, yc + h))
    # cresta dorsal sobre el cuerpo
    ctx.move_to(0.25, -0.085)
    ctx.curve_to(0.15, -0.13, 0.05, -0.135, -0.02, top[0][1])
    for p in top: ctx.line_to(*p)
    for p in reversed(bot): ctx.line_to(*p)
    ctx.line_to(0.0, 0.08); ctx.close_path()
    fill(ctx, fin)
    ctx.move_to(*ctop[0])
    for p in ctop[1:]: ctx.line_to(*p)
    for p in reversed(cbot): ctx.line_to(*p)
    ctx.close_path(); fill(ctx, col)
    # cuerpo
    ellipse(ctx, 0.07, 0.0, 0.29, 0.108); fill(ctx, col)
    ctx.save(); ellipse(ctx, 0.07, 0.0, 0.29, 0.108); ctx.clip()
    ellipse(ctx, 0.08, 0.075, 0.3, 0.06); fill(ctx, belly)
    ctx.restore()
    # manchitas
    for (sx, sy, r) in [(-0.05, -0.04, 0.012), (0.1, -0.055, 0.01), (-0.25, -0.02, 0.009), (0.18, -0.03, 0.008)]:
        ellipse(ctx, sx, sy, r * (1 if spots is None else 2.2), r * (1 if spots is None else 2.2)); fill(ctx, PINK_D if spots is None else spots)
    # agallas cercanas (por detrás de la cabeza)
    for i, (ang, ln) in enumerate([(-1.75, 0.22), (-2.3, 0.24), (-2.85, 0.2)]):
        sw = 0.15 * math.sin(t * 2.6 + i * 0.9 + 0.4)
        if gills > 0.02: gill_frond(ctx, 0.29 - i * 0.02, -0.09 + i * 0.045, ang + sw, ln * gills, GILL, GILL_F, w=0.03 * gills)
    # patas cercanas
    leg(ctx, 0.23, 0.06, lp, col)
    leg(ctx, -0.12, 0.06, -lp, col, back_leg_grow)
    # cabeza
    ellipse(ctx, 0.38, -0.005, 0.19, 0.14); fill(ctx, col)
    ctx.save(); ellipse(ctx, 0.38, -0.005, 0.19, 0.14); ctx.clip()
    ellipse(ctx, 0.4, 0.1, 0.18, 0.06); fill(ctx, belly)
    ctx.restore()
    # boca
    if mouth > 0.02:
        ctx.move_to(0.545, 0.02)
        ctx.curve_to(0.52, 0.02 + 0.09 * mouth, 0.43, 0.07 + 0.05 * mouth, 0.40, 0.055)
        ctx.curve_to(0.45, 0.05, 0.52, 0.035 - 0.03 * mouth, 0.545, 0.02)
        fill(ctx, hexc("#7A2A40"))
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(0.012); ctx.set_source_rgba(*MOUTH)
    ctx.move_to(0.545, 0.02); ctx.curve_to(0.52, 0.065, 0.45, 0.075, 0.40, 0.055); ctx.stroke()
    if body is None: ellipse(ctx, 0.47, 0.035, 0.03, 0.014); fill(ctx, BLUSH)
    # ojo
    if blink:
        ctx.set_line_width(0.01); ctx.set_source_rgba(*EYE)
        ctx.move_to(0.415, -0.045); ctx.line_to(0.455, -0.045); ctx.stroke()
    else:
        ellipse(ctx, 0.435, -0.045, 0.022, 0.022); fill(ctx, EYE)
        ellipse(ctx, 0.442, -0.053, 0.008, 0.008); fill(ctx, (1, 1, 1, 1))


# ---------------------------------------------------------------- ajolote (frente)
def axolotl_front(ctx, t, smile=1.0, blink=False):
    # torso y bracitos
    ellipse(ctx, 0, 0.36, 0.25, 0.22); fill(ctx, PINK)
    ellipse(ctx, 0, 0.42, 0.16, 0.15); fill(ctx, BELLY)
    for s in (-1, 1):
        ctx.save(); ctx.scale(s, 1)
        leg(ctx, 0.2, 0.36, -0.9 + 0.12 * math.sin(t * 3 + s), PINK)
        ctx.restore()
    # agallas
    for s in (-1, 1):
        ctx.save(); ctx.scale(s, 1)
        for i, (bx, by, ang, ln) in enumerate([(0.34, -0.14, -0.75, 0.25), (0.39, -0.03, -0.25, 0.27), (0.37, 0.08, 0.2, 0.23)]):
            sw = 0.12 * math.sin(t * 2.4 + i * 0.8 + s)
            gill_frond(ctx, bx, by, ang + sw, ln, GILL, GILL_F, w=0.03)
        ctx.restore()
    # cabeza
    ellipse(ctx, 0, 0, 0.42, 0.27); fill(ctx, PINK)
    ctx.save(); ellipse(ctx, 0, 0, 0.42, 0.27); ctx.clip()
    ellipse(ctx, 0, 0.2, 0.34, 0.12); fill(ctx, BELLY)
    ctx.restore()
    # ojos
    for s in (-1, 1):
        if blink:
            ctx.set_line_width(0.014); ctx.set_source_rgba(*EYE); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.move_to(s * 0.24 - 0.04, -0.06); ctx.line_to(s * 0.24 + 0.04, -0.06); ctx.stroke()
        else:
            ellipse(ctx, s * 0.24, -0.06, 0.045, 0.045); fill(ctx, EYE)
            ellipse(ctx, s * 0.24 + 0.014, -0.075, 0.016, 0.016); fill(ctx, (1, 1, 1, 1))
        ellipse(ctx, s * 0.27, 0.06, 0.06, 0.028); fill(ctx, BLUSH)
    # sonrisa
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_width(0.018); ctx.set_source_rgba(*MOUTH)
    d = 0.05 + 0.06 * smile
    ctx.move_to(-0.2, 0.06); ctx.curve_to(-0.1, 0.06 + d, 0.1, 0.06 + d, 0.2, 0.06); ctx.stroke()


def sc_walk(ctx, t, u, T):
    pan = 220 * u
    water_bg(ctx, t, pan)
    bubbles(ctx, t, 10)
    z = 1.0 + 0.12 * ease(u)
    ctx.save(); ctx.translate(W / 2, 900); ctx.scale(z, z); ctx.translate(-W / 2, -900)
    x = -250 + 760 * ease(min(1, u * 1.25))
    y = 900 + 18 * math.sin(t * 2.2)
    place(ctx, x, y, 620, 1, 0.03 * math.sin(t * 2))
    axolotl_side(ctx, t, swim=0.7, walk=1.0, blink=blink_at(t))
    ctx.restore(); ctx.restore()
    vignette(ctx, 0.45)


def sc_head(ctx, t, u, T):
    water_bg(ctx, t, 400)
    z = 1.0 + 0.18 * ease(u)
    ctx.save(); ctx.translate(W / 2, 870); ctx.scale(z, z)
    # resplandor en las agallas
    pulse = 0.5 + 0.5 * math.sin(t * 4)
    for s in (-1, 1):
        g = cairo.RadialGradient(s * 380, -60, 10, s * 380, -60, 330)
        g.add_color_stop_rgba(0, 1, 0.75, 0.85, 0.35 + 0.25 * pulse); g.add_color_stop_rgba(1, 1, 0.6, 0.75, 0)
        ctx.arc(s * 380, -60, 330, 0, TAU); ctx.set_source(g); ctx.fill()
    place(ctx, 0, 18 * math.sin(t * 1.8), 900)
    axolotl_front(ctx, t, smile=0.6, blink=blink_at(t, 3.1))
    ctx.restore(); ctx.restore()
    # burbujitas de oxígeno entrando a las agallas
    for i in range(10):
        k = ((t * 0.6 + i / 10) % 1)
        s = -1 if i % 2 else 1
        x = W / 2 + s * (520 - 120 * k)
        y = 1200 - 420 * k + 20 * math.sin(i)
        ellipse(ctx, x, y, 9, 9); ctx.set_source_rgba(1, 1, 1, 0.7 * (1 - k)); ctx.set_line_width(3); ctx.stroke()
    vignette(ctx, 0.45)


def brain_icon(ctx, x, y, r, a):
    ctx.save(); ctx.translate(x, y)
    ellipse(ctx, 0, 0, r, r * 0.75); fill(ctx, (1, 0.7, 0.8, a))
    ctx.set_line_width(r * 0.08); ctx.set_source_rgba(0.8, 0.35, 0.5, a)
    ctx.move_to(0, -r * 0.7); ctx.line_to(0, r * 0.7); ctx.stroke()
    for s_ in (-1, 1):
        for j in range(2):
            ctx.arc(s_ * r * 0.45, -r * 0.2 + j * r * 0.4, r * 0.22, 0, math.pi); ctx.stroke()
    ctx.restore()


def sc_regen(ctx, t, u, T):
    water_bg(ctx, t, 600)
    cx, cy, S = 600, 900, 700
    ph = [ease((u - 0.02) / 0.2), ease((u - 0.25) / 0.2), ease((u - 0.5) / 0.18), ease((u - 0.74) / 0.18)]
    # objetivos: pata, cola, corazón, cerebro
    tg = [(cx - 0.12 * S, cy + 0.12 * S), (cx - (0.02 + 0.76 * (0.25 + 0.75 * ph[1])) * S + 40, cy), (cx + 0.12 * S, cy + 0.02 * S), (cx + 0.38 * S, cy - 0.05 * S)]
    cur = min(3, int(u / 0.25))
    place(ctx, cx, cy + 8 * math.sin(t * 2), S)
    axolotl_side(ctx, t, swim=0.25, walk=0.15, back_leg_grow=ph[0], tail_grow=ph[1], blink=blink_at(t))
    ctx.restore()
    # corazón y cerebro brillando dentro del cuerpo
    if ph[2] > 0:
        b = 0.5 + 0.5 * math.sin(t * 8)
        heart(ctx, tg[2][0], tg[2][1], 70 * ph[2] * (0.9 + 0.1 * b), (0.95, 0.15, 0.3, 0.9 * ph[2]))
    if ph[3] > 0:
        brain_icon(ctx, tg[3][0], tg[3][1], 55 * ph[3], 0.9 * ph[3])
    lu = (u - cur * 0.25) / 0.25
    lx, ly = tg[cur]
    a = 0.7 * math.sin(math.pi * min(1, max(0, lu)))
    g = cairo.RadialGradient(lx, ly, 10, lx, ly, 240)
    g.add_color_stop_rgba(0, 1, 0.95, 0.6, a); g.add_color_stop_rgba(1, 1, 0.9, 0.5, 0)
    ctx.arc(lx, ly, 240, 0, TAU); ctx.set_source(g); ctx.fill()
    for i in range(12):
        k = (t * 0.9 + i / 12) % 1
        ang = i * 2.4; rr = 50 + 150 * k
        sparkle(ctx, lx + math.cos(ang) * rr, ly + math.sin(ang) * rr * 0.8 - 40 * k, 20 * (1 - k) + 4, a * (1 - k) * 1.4)
    # lista de lo que regenera
    items = ["pata", "cola", "corazon", "cerebro"]
    for j in range(4):
        al = ph[j]
        if al < 0.02: continue
        x = 210 + j * 220; y = 480
        ctx.save(); ctx.translate(x, y); ctx.scale(0.6 + 0.4 * al, 0.6 + 0.4 * al)
        ellipse(ctx, 0, 0, 80, 80); fill(ctx, (1, 1, 1, 0.22 * al))
        if j == 0:
            ctx.save(); ctx.scale(520, 520); leg(ctx, -0.03, -0.08, 0.0, PINK); ctx.restore()
        elif j == 1:
            ctx.move_to(-55, -10); ctx.curve_to(-10, -45, 30, -25, 60, 0); ctx.curve_to(30, 25, -10, 35, -55, 10); ctx.close_path(); fill(ctx, PINK)
        elif j == 2:
            heart(ctx, 0, 8, 90, (0.95, 0.15, 0.3, al))
        else:
            brain_icon(ctx, 0, 0, 50, al)
        ctx.restore()
    vignette(ctx, 0.45)


def sc_side(ctx, t, u, T):
    # arriba: otra salamandra se transforma y sale del agua; abajo: el ajolote sigue igual
    water_bg(ctx, t, 900 + 300 * u)
    # orilla con roca para la salamandra adulta
    k = ease((u - 0.15) / 0.55)
    ctx.save(); ctx.translate(0, 150)
    ctx.move_to(W, 330); ctx.curve_to(800, 330, 700, 420, 640, 560); ctx.line_to(W, 560); ctx.close_path()
    fill(ctx, hexc("#5B6E4A"))
    ctx.rectangle(0, 555, W, 8); fill(ctx, (1, 1, 1, 0.25))
    dark = hexc("#2B2630"); yel = hexc("#F2C230")
    body = mix(hexc("#C9A0A8"), dark, k)
    x = 260 + 520 * k; y = 470 - 170 * k
    place(ctx, x, y, 330, 1, -0.35 * k)
    axolotl_side(ctx, t, swim=1 - k, walk=k, gills=1 - k, body=body, spots=mix(body, yel, k), finsz=1 - 0.9 * k)
    ctx.restore()
    # flecha de transformación
    a = 0.8 * math.sin(math.pi * min(1, u / 0.8))
    ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgba(1, 1, 1, a)
    ctx.move_to(200, 620); ctx.curve_to(400, 680, 650, 640, 820, 520); ctx.stroke()
    ctx.move_to(820, 520); ctx.line_to(770, 525); ctx.move_to(820, 520); ctx.line_to(805, 568); ctx.stroke()
    ctx.restore()
    # separador
    ctx.rectangle(60, 860, W - 120, 4); fill(ctx, (1, 1, 1, 0.25))
    # ajolote: siempre igual, con sus branquias
    xx = 180 + 620 * u
    place(ctx, xx, 1060 + 25 * math.sin(t * 1.6), 500, 1, -0.04 * math.cos(t * 1.6))
    axolotl_side(ctx, t, swim=1.0, blink=blink_at(t))
    ctx.restore()
    for i in range(8):
        kk = (t * 0.8 + i / 8) % 1
        sparkle(ctx, xx + 120 + 200 * math.cos(i * 2.1), 1000 + 120 * math.sin(i * 1.7) - 60 * kk, 18 * (1 - kk) + 4, 0.8 * (1 - kk))
    vignette(ctx, 0.45)


def worm(ctx, x, y, t, sc=1.0):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_width(30 * sc); ctx.set_source_rgba(*hexc("#C9645A"))
    for j in range(14):
        px = x + j * 13 * sc; py = y + 14 * sc * math.sin(t * 9 + j * 0.6)
        ctx.line_to(px, py) if j else ctx.move_to(px, py)
    ctx.stroke()


def bug(ctx, x, y, t, sc=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc)
    ctx.set_line_width(5); ctx.set_source_rgba(*hexc("#3A2A1A")); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for j in range(3):
        a = 0.3 * math.sin(t * 14 + j)
        for s_ in (-1, 1):
            ctx.move_to(-10 + j * 18, 0); ctx.line_to(-18 + j * 18 + 8 * a, s_ * 34); 
    ctx.stroke()
    ellipse(ctx, 0, 0, 46, 22); fill(ctx, hexc("#4E7A2E"))
    ellipse(ctx, -38, 0, 16, 14); fill(ctx, hexc("#3A2A1A"))
    ctx.move_to(-48, -6); ctx.line_to(-70, -26); ctx.move_to(-48, 4); ctx.line_to(-72, -8); ctx.stroke()
    ctx.restore()


def small_fish(ctx, x, y, t, sc=1.0):
    ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc)
    w_ = 0.3 * math.sin(t * 12)
    ctx.move_to(40, 0); ctx.line_to(75, -24 + 10 * w_); ctx.line_to(75, 24 + 10 * w_); ctx.close_path(); fill(ctx, hexc("#F2A93B"))
    ellipse(ctx, 0, 0, 50, 24); fill(ctx, hexc("#F7C55A"))
    ellipse(ctx, -28, -6, 6, 6); fill(ctx, EYE)
    ctx.restore()


def sc_eat(ctx, t, u, T):
    water_bg(ctx, t, 1500)
    S = 640
    foods = [worm, bug, small_fish]
    n = len(foods)
    i = min(n - 1, int(u * n)); lu = u * n - i
    hit = 0.6
    lunge = ease((lu - 0.42) / 0.18) - ease((lu - 0.7) / 0.28)
    ax, ay = 230 + 130 * lunge, 880
    mouth = max(0, 1 - abs(lu - 0.55) / 0.13)
    place(ctx, ax, ay + 8 * math.sin(t * 2), S)
    axolotl_side(ctx, t, swim=0.4, walk=0.3, mouth=mouth, blink=blink_at(t))
    ctx.restore()
    mx, my = ax + 0.53 * S, ay + 0.04 * S
    if lu < hit:
        k = lu / hit
        fx = W + 120 - (W + 120 - mx - 30) * ease(k ** 0.8)
        fy = my - 160 * (1 - k) + 20 * math.sin(t * 3)
        foods[i](ctx, fx + (60 if i else 0), fy, t, 1.0)
    else:
        k = (lu - hit) / 0.25
        if k < 1:
            ctx.set_line_width(8); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            for j in range(7):
                a = -1.2 + j * 0.4
                r0, r1 = 60 + 90 * k, 100 + 120 * k
                ctx.move_to(mx + math.cos(a) * r0, my + math.sin(a) * r0)
                ctx.line_to(mx + math.cos(a) * r1, my + math.sin(a) * r1)
            ctx.set_source_rgba(1, 1, 1, 1 - k); ctx.stroke()
    # iconos de la dieta (arriba)
    for j in range(n):
        if j <= i:
            al = 1.0 if j < i else ease(lu * 3)
            if al < 0.02: continue
            ctx.save(); ctx.translate(300 + j * 240, 470); ctx.scale(al, al)
            ellipse(ctx, 0, 0, 90, 90); fill(ctx, (1, 1, 1, 0.22))
            foods[j](ctx, -50 if j == 0 else 0, 0, t, 0.8)
            ctx.restore()
    vignette(ctx, 0.45)


def trajinera(ctx, x, y, s, t):
    ctx.save(); ctx.translate(x, y); ctx.rotate(0.03 * math.sin(t * 1.3)); ctx.scale(s, s)
    # casco
    ctx.move_to(-1.0, -0.05); ctx.line_to(1.0, -0.05); ctx.line_to(0.85, 0.16); ctx.line_to(-0.85, 0.16); ctx.close_path()
    fill(ctx, hexc("#2F7FC1"))
    ctx.rectangle(-0.92, -0.05, 1.84, 0.05); fill(ctx, hexc("#F2C230"))
    # postes y techo
    for px in (-0.75, -0.25, 0.25, 0.75):
        ctx.rectangle(px - 0.02, -0.5, 0.04, 0.45); fill(ctx, hexc("#7A4A2A"))
    ctx.move_to(-0.9, -0.5); ctx.line_to(0.9, -0.5); ctx.line_to(0.8, -0.6); ctx.line_to(-0.8, -0.6); ctx.close_path()
    fill(ctx, hexc("#8B5A2B"))
    # arco de colores (sin texto)
    cols = ["#E63946", "#F4A261", "#F2C230", "#2A9D8F", "#3A86FF", "#C77DFF"]
    for i, c in enumerate(cols):
        x0 = -0.66 + i * 0.22
        ctx.rectangle(x0, -0.86, 0.22, 0.26); fill(ctx, hexc(c))
    ctx.move_to(-0.66, -0.86); ctx.curve_to(-0.4, -1.02, 0.4, -1.02, 0.66, -0.86); ctx.close_path(); fill(ctx, hexc("#E63946"))
    for i in range(6):
        ellipse(ctx, -0.55 + i * 0.22, -0.73, 0.05, 0.05); fill(ctx, (1, 1, 1, 0.9))
    ctx.restore()


def sc_xochimilco(ctx, t, u, T):
    wl = 640 + 8 * math.sin(t * 1.5)
    # cielo
    g = cairo.LinearGradient(0, 0, 0, wl)
    g.add_color_stop_rgba(0, *hexc("#7EC8E3")); g.add_color_stop_rgba(1, *hexc("#F8E1B5"))
    ctx.rectangle(0, 0, W, wl); ctx.set_source(g); ctx.fill()
    ellipse(ctx, 830, 230, 70, 70); fill(ctx, hexc("#FFF4C9"))
    pan = 200 * u
    # ahuejotes (árboles altos y delgados de las chinampas)
    for i in range(14):
        x = (i * 95 - pan * 0.5) % (W + 200) - 100
        h = 230 + 70 * math.sin(i * 1.7)
        ellipse(ctx, x, wl - h * 0.5, 34, h * 0.5); fill(ctx, hexc("#3F7D4E") if i % 2 else hexc("#356B43"))
    ctx.rectangle(0, wl - 30, W, 30); fill(ctx, hexc("#4E8A4F"))
    # agua bajo la superficie
    g = cairo.LinearGradient(0, wl, 0, H)
    g.add_color_stop_rgba(0, *hexc("#4FA98F")); g.add_color_stop_rgba(1, *hexc("#0D3442"))
    ctx.rectangle(0, wl, W, H - wl); ctx.set_source(g); ctx.fill()
    for i in range(5):
        x0 = i * 260 + 40 * math.sin(t * 0.6 + i)
        ctx.move_to(x0, wl); ctx.line_to(x0 + 80, wl); ctx.line_to(x0 + 300, H * 0.85); ctx.line_to(x0 + 150, H * 0.85); ctx.close_path()
        ctx.set_source_rgba(1, 1, 0.9, 0.07); ctx.fill()
    for (sx, sy, r, d) in SPECKS[:50]:
        y = wl + (sy * (H - wl) - t * 10 * d) % (H - wl)
        ellipse(ctx, (sx * W + 10 * math.sin(t + sx * 7)) % W, y, r, r); fill(ctx, (1, 1, 0.95, 0.15))
    # trajinera flotando
    trajinera(ctx, 300 + 380 * u, wl - 18, 260, t)
    # línea de agua
    ctx.move_to(0, wl)
    for i in range(0, W + 30, 30):
        ctx.line_to(i, wl + 7 * math.sin(i * 0.03 + t * 3))
    ctx.line_to(W, wl + 22); ctx.line_to(0, wl + 22); ctx.close_path(); fill(ctx, (1, 1, 1, 0.35))
    # fondo del canal
    ctx.move_to(0, H)
    for i in range(0, W + 60, 60):
        ctx.line_to(i, 1320 + 15 * math.sin(i * 0.012))
    ctx.line_to(W, H); ctx.close_path(); fill(ctx, hexc("#2E4A33"))
    for (px, py, ph, s) in PLANTS[::2]:
        x = (px * W) % W; hh = ph * 0.8; sw = 25 * math.sin(t * 1.1 + s * 6)
        ctx.move_to(x - 12, 1340); ctx.curve_to(x, 1340 - hh * 0.5, x + sw - 10, 1340 - hh * 0.8, x + sw, 1340 - hh)
        ctx.curve_to(x + sw + 10, 1340 - hh * 0.8, x + 10, 1340 - hh * 0.5, x + 12, 1340); fill(ctx, hexc("#2F8A5A"))
    place(ctx, 820 - 360 * u, 1030 + 15 * math.sin(t * 2), 430, -1)
    axolotl_side(ctx, t, swim=0.8, walk=0.4, blink=blink_at(t))
    ctx.restore()
    vignette(ctx, 0.35)


def sc_sunset(ctx, t, u, T):
    water_bg(ctx, t, 2200, top="#E9895A", bot="#2A1430", ray_col=(1, 0.8, 0.55), warm=1.0)
    z = 1.12 - 0.12 * ease(u)
    ctx.save(); ctx.translate(W / 2, 880); ctx.scale(z, z); ctx.translate(-W / 2, -880)
    place(ctx, 470, 880 + 10 * math.sin(t * 1.2), 600, 1, 0.02)
    axolotl_side(ctx, t * 0.6, swim=0.15, walk=0.0, blink=blink_at(t, 2.2), tint=hexc("#FF9F6B"))
    ctx.restore(); ctx.restore()
    # parpadeo rojo de alerta
    a = 0.12 * (0.5 + 0.5 * math.sin(t * 5))
    ctx.rectangle(0, 0, W, H); ctx.set_source_rgba(0.9, 0.1, 0.15, a); ctx.fill()
    vignette(ctx, 0.75)


def sc_end(ctx, t, u, T):
    water_bg(ctx, t, 2600, top="#69C3B3", bot="#123E4C")
    bubbles(ctx, t, 12, 0.7)
    for i in range(10):
        k = (t * 0.35 + i / 10) % 1
        side = -1 if i % 2 else 1
        x = W / 2 + side * (300 + (i * 53) % 180) + 30 * math.sin(t * 2 + i)
        heart(ctx, x, 1250 - 1000 * k, 55 + 20 * (i % 3), hexc("#FF6F91", 0.85 * math.sin(math.pi * k)))
    pop = 0.85 + 0.15 * ease(u * 4)
    ctx.save(); ctx.translate(W / 2, 830); ctx.scale(pop, pop)
    place(ctx, 0, 14 * math.sin(t * 2), 860, 1, 0.05 * math.sin(t * 1.5))
    axolotl_front(ctx, t, smile=1.0, blink=blink_at(t, 2.6, 0.9))
    ctx.restore(); ctx.restore()
    vignette(ctx, 0.4)


SCENES = {"walk": sc_walk, "head": sc_head, "body": sc_regen, "side": sc_side, "eat": sc_eat,
          "orbit": sc_xochimilco, "sunset": sc_sunset, "end": sc_end}


