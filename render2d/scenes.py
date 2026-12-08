"""Plantillas de escenas 2D. Cada función devuelve f(ctx, t, u, T) para un segmento.
Zona libre: arriba (y<540) van las etiquetas; abajo (y>1240) los subtítulos.
"""
import math
import cairo
from lib2d import W, H, TAU, hexc, mix, ease, ellipse, fill, water_bg, bubbles
from animals import Quad, Biped, Swimmer, Auk, darker, lighter, stroke, poly, spline, BLACK, C
import world as Wd
from world import GROUND, vignette
from catalog2d import make, CAT


def blink(t, every=3.1, off=0.0):
    return ((t + off) % every) < 0.12


class Actor:
    def __init__(self, aid, an=None, real=None):
        if an is None:
            an, real = make(aid)
        self.id = aid
        self.an = an
        self.real = real or {}
        self.swim = isinstance(an, Swimmer)
        self.kind = "swim" if self.swim else ("biped" if isinstance(an, (Biped, Auk)) else "quad")
        self.ext = self._extents()

    def _extents(self):
        rs = cairo.RecordingSurface(cairo.CONTENT_COLOR_ALPHA, None)
        c = cairo.Context(rs)
        c.scale(100, 100)
        self.an.draw(c, 0.0)
        x, y, w, h = rs.ink_extents()
        return (x / 100, y / 100, (x + w) / 100, (y + h) / 100)

    @property
    def uw(self):
        return self.ext[2] - self.ext[0]

    @property
    def uh(self):
        return self.ext[3] - self.ext[1]

    def fit(self, w=None, h=None):
        ks = []
        if w: ks.append(w / self.uw)
        if h: ks.append(h / self.uh)
        return min(ks)

    def cx(self):
        return (self.ext[0] + self.ext[2]) / 2

    def draw(self, ctx, x, y, s, t, facing=1, rot=0.0, alpha=1.0, gray=0.0, **st):
        """x = centro horizontal del dibujo; y = suelo (o centro para nadadores)."""
        if s < 0.01 or alpha <= 0.003:
            return
        ctx.save()
        ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s * facing, s); ctx.translate(-self.cx(), 0)
        if alpha < 0.999 or gray > 0:
            ctx.push_group()
        if self.swim:
            st.pop("walk", None); st.pop("speed", None); st.pop("pitch", None); st.pop("tongue", None)
            self.an.draw(ctx, t, **{k: v for k, v in st.items() if k in ("swim", "mouth", "blink", "bend", "look", "glow")})
        else:
            st.pop("swim", None) if not isinstance(self.an, Auk) else None
            self.an.draw(ctx, t, **st)
        if alpha < 0.999 or gray > 0:
            pat = ctx.pop_group()
            ctx.set_source(pat)
            if gray > 0:
                ctx.paint_with_alpha(alpha * (1 - gray))
                ctx.set_source_rgba(0.35, 0.35, 0.38, 1); ctx.mask(pat)
                ctx.set_source(pat)
                ctx.paint_with_alpha(0)  # (máscara ya aplicada)
            else:
                ctx.paint_with_alpha(alpha)
        ctx.restore()

    def to_screen(self, p, x, y, s, facing=1):
        return (x + (p[0] - self.cx()) * s * facing, y + p[1] * s)

    def part(self, name, pitch=0.0):
        a = self.an
        if name in ("head", "eye"):
            return a.head_pos(pitch) if not self.swim else a.head_pos()
        if name == "mouth":
            return a.mouth_pos(pitch) if not self.swim else a.mouth_pos()
        if name == "tail":
            if self.swim:
                return (-a.p["length"] / 2, 0.0)
            return a.tail_pos()
        if name == "back":
            return (self.cx(), self.ext[1] + self.uh * 0.25)
        if name == "legs":
            return (self.cx(), -0.15)
        if name == "belly":
            return (self.cx(), self.ext[1] + self.uh * 0.65)
        return (self.cx(), (self.ext[1] + self.ext[3]) / 2)


def bg(ctx, t, env, pan=0.0, mood=None, ground=GROUND):
    if env in ("ocean", "deep", "arctic_sea", "tropical"):
        tops = {"ocean": ("#4FA6C8", "#0C2E4A"), "deep": ("#1E4E78", "#020A1A"), "arctic_sea": ("#8FC3DA", "#1A4560"), "tropical": ("#3CC6D0", "#0A4A6A")}
        top, bot = tops[env]
        if mood == "sunset":
            top, bot = "#E9895A", "#2A1430"
        water_bg(ctx, t, pan, top=top, bot=bot, ground=1500 if env != "deep" else 2200, warm=1.0 if mood == "sunset" else 0.0)
        if env == "arctic_sea":
            for i in range(5):
                x = (i * 260 - pan * 0.1) % (W + 300) - 150
                poly(ctx, [(x - 120, 0), (x + 110, 0), (x + 90, 60 + 20 * (i % 2)), (x - 100, 70)]); fill(ctx, (0.92, 0.96, 1, 0.9))
        return
    Wd.land_bg(ctx, t, env, pan, mood=mood, ground=ground)


def finish(ctx, k=0.42):
    vignette(ctx, k)


# =============================================================== PLANTILLAS
def intro(A, env, w=None, dir=1, walk=1.0, y=None, mood=None, extra=None, speed=1.6, enter=True, pitch=0.0):
    """El animal entra caminando/nadando a su hábitat."""
    w = w or (900 if A.swim else 800)
    s = A.fit(w=w, h=700)

    def f(ctx, t, u, T):
        pan = 260 * u * dir
        bg(ctx, t, env, pan, mood)
        if extra: extra(ctx, t, u, T, "back")
        z = 1.0 + 0.08 * ease(u)
        ctx.save(); ctx.translate(W / 2, 880); ctx.scale(z, z); ctx.translate(-W / 2, -880)
        k = ease(min(1, u * 1.4)) if enter else 1.0
        x0 = -w * 0.6 if dir > 0 else W + w * 0.6
        x = x0 + (W / 2 - x0) * k
        if A.swim:
            yy = (y or 860) + 25 * math.sin(t * 1.5)
            A.draw(ctx, x, yy, s, t, facing=dir, swim=1.0, blink=blink(t), rot=0.03 * math.sin(t * 1.5))
        else:
            mv = walk if k < 1 else walk * 0.25
            A.draw(ctx, x, y or GROUND, s, t, facing=dir, walk=mv, speed=speed, blink=blink(t), pitch=pitch)
        ctx.restore()
        if extra: extra(ctx, t, u, T, "front")
        finish(ctx)
    return f


def size(A, env, dim="len", refs=("human",), real=None, label_h=False, mood=None, bus_n=1, maxw=900, maxh=640, swim_y=880):
    """Comparación de tamaño real con una persona y otros objetos (unidades en metros)."""
    real = real or (A.real.get("len") if dim == "len" else A.real.get("h"))
    REF = {"human": (0.5, 1.75), "bus": (12, 3.2), "elephant": (6.0, 3.3), "car": (4.5, 1.5), "door": (0.95, 2.1), "building": (8, 13),
           "white_shark": (5.5, 1.2), "bear": (1.8, 1.0), "turkey": (1.0, 1.0), "giraffe": (4.5, 5.5), "house": (8, 6)}
    refw = sum(REF[r][0] for r in refs) + 0.6 * len(refs)
    if dim == "len":
        tot_w = real + refw
        ppm = min(maxw / tot_w, maxh / max([REF[r][1] for r in refs] + [A.real.get("h", real * 0.4)]))
        s_an = real * ppm / A.uw
    else:
        ppm = min(maxh / max([real] + [REF[r][1] for r in refs]), maxw / (A.uw / A.uh * real + refw))
        s_an = real * ppm / A.uh

    def f(ctx, t, u, T):
        bg(ctx, t, env, 120 * u, mood)
        k = ease(min(1, u * 1.6))
        total = A.uw * s_an + refw * ppm
        x0 = W / 2 - total / 2
        gy = GROUND if not A.swim else swim_y + A.uh * s_an * 0.5
        # referencias a la izquierda
        x = x0
        for r in refs:
            rw, rh = REF[r]
            a = ease(u * 3)
            if r == "human":
                Wd.human(ctx, x + rw * ppm / 2, gy, rh * ppm, t=t, pose="wave" if u > 0.3 else "stand", facing=1)
            elif r == "bus":
                Wd.bus(ctx, x, gy, rw * ppm)
            elif r == "car":
                Wd.car(ctx, x, gy, rw * ppm)
            elif r == "door":
                Wd.door(ctx, x, gy, rh * ppm)
            elif r == "elephant":
                Wd.elephant(ctx, x + rw * ppm / 2, gy, rh * ppm, t=t)
            elif r == "building":
                fl = 4
                Wd.building(ctx, x, gy, fl, rh * ppm / fl, rw * ppm)
            elif r == "house":
                Wd.building(ctx, x, gy, 2, rh * ppm / 2, rw * ppm, col="#E8C9A0")
            elif r == "white_shark":
                Wd.white_shark(ctx, x + rw * ppm / 2, swim_y - 120, rw * ppm, t=t)
            elif r in ("bear", "turkey", "giraffe"):
                Wd.blob_animal(ctx, x + rw * ppm / 2, gy, rh * ppm / (0.95 if r == "bear" else 1.0), r if r != "giraffe" else "giraffe", t=t)
            x += (rw + 0.6) * ppm
        ax = x + A.uw * s_an / 2
        if A.swim:
            A.draw(ctx, ax, swim_y, s_an, t, facing=1, swim=0.6, blink=blink(t))
            Wd.measure_h(ctx, ax - A.uw * s_an / 2, ax + A.uw * s_an / 2, swim_y + A.uh * s_an * 0.5 + 60, k)
        else:
            A.draw(ctx, ax, gy, s_an, t, facing=1, walk=0.0, blink=blink(t))
            if dim == "len":
                Wd.measure_h(ctx, ax - A.uw * s_an / 2, ax + A.uw * s_an / 2, gy + 50, k)
            else:
                top = gy - A.uh * s_an
                Wd.measure_v(ctx, ax + A.uw * s_an / 2 + 40, gy, top, k)
        finish(ctx)
    return f


def weight(A, env, n=1, vs="elephant", mood=None, an_scale=None):
    """Balanza: el animal de un lado, n objetos del otro."""
    def icon(ctx, x, y, t, i):
        if vs == "elephant":
            Wd.elephant(ctx, x, y, 95, t=t)
        elif vs == "car":
            Wd.car(ctx, x - 70, y, 140)
        elif vs == "human":
            Wd.human(ctx, x, y, 120, t=t, shirt=["#3A86FF", "#E63946", "#2BB673", "#F2C230"][i % 4], skin=i)
        elif vs == "bear":
            Wd.blob_animal(ctx, x, y, 110, "bear", t=t)
        elif vs == "cow":
            Wd.blob_animal(ctx, x, y, 110, "cow", t=t)
        elif vs == "hippo":
            Wd.blob_animal(ctx, x, y, 90, "pig", t=t, col="#7E6E78")

    s = an_scale or A.fit(w=330, h=260)

    def f(ctx, t, u, T):
        bg(ctx, t, env, 0, mood)
        tilt = 0.25 * (1 - ease(u * 1.8)) * math.cos(u * 12) if u < 0.6 else 0.0
        tilt = 0.22 * (1 - ease((u - 0.1) * 2.2)) + 0.02 * math.sin(t * 3) * (1 - ease(u))
        (lx, ly), (rx, ry) = Wd.scale_balance(ctx, W / 2, GROUND - 20, 700, tilt, t)
        for (px, py) in ((lx, ly), (rx, ry)):
            ctx.move_to(px - 170, py + 20); ctx.line_to(px + 170, py + 20); stroke(ctx, 14, hexc("#3A3A46"))
        if A.swim:
            A.draw(ctx, lx, ly - 90, s * 0.9, t, swim=0.3, blink=blink(t))
        else:
            A.draw(ctx, lx, ly + 12, s, t, blink=blink(t))
        k = ease(min(1, u * 2.5))
        cols = min(n, 4)
        for i in range(n):
            if i / max(1, n) > k:
                continue
            r, c = divmod(i, cols)
            icon(ctx, rx - (cols - 1) * 45 + c * 90, ry + 12 - r * 95, t, i)
        finish(ctx)
    return f


def focus(A, part, env, effect=None, zoom=2.2, base_w=640, facing=1, state=None, mood=None, ring=True, ring_r=150, cam=(0.5, 0.52)):
    """Acercamiento a una parte del cuerpo con aro que pulsa."""
    s0 = A.fit(w=base_w, h=520)
    state = state or {}

    def f(ctx, t, u, T):
        bg(ctx, t, env, 80 * u, mood)
        st = {k: (v(t, u) if callable(v) else v) for k, v in state.items()}
        pp = A.part(part, st.get("pitch", 0.0))
        z = 1 + (zoom - 1) * ease(min(1, u * 2.2))
        s = s0 * z
        px, py = W * cam[0], 900 * cam[1] / 0.52
        ax = px - (pp[0] - A.cx()) * s * facing
        ay = py - pp[1] * s
        if A.swim:
            A.draw(ctx, ax, ay, s, t, facing=facing, swim=0.4, blink=blink(t), **st)
        else:
            A.draw(ctx, ax, ay, s, t, facing=facing, blink=blink(t), **st)
        if ring and u > 0.25:
            Wd.ring_pulse(ctx, px, py, ring_r, t)
        if effect:
            effect(ctx, t, u, T, (px, py), s, (ax, ay))
        finish(ctx)
    return f


FOOD_DEF = {"leaves": "#4E9A4A", "grass": "#7AB04A", "fruit": "#E63946", "fern": "#3E8A4A"}


def eat(A, env, food="leaves", mood=None, w=700, high=False, n_items=3, food_col=None):
    """El animal come: hojas de árbol, plantas bajas, pasto, frutos, peces, kril, hormigas, medusas, algas, calamares."""
    s = A.fit(w=w, h=600)

    def f(ctx, t, u, T):
        bg(ctx, t, env, 0, mood)
        if A.swim:
            _eat_swim(ctx, t, u, A, s, food)
            finish(ctx); return
        ax = W / 2 - 120 if not high else W / 2 - 60
        mp = A.part("mouth", 0.0)
        chew = max(0, math.sin(t * 9)) * 0.5
        if food in ("treetop", "leaves") and high:
            # árbol alto: el animal estira el cuello hacia arriba
            mx, my = A.to_screen(A.part("mouth", -0.4), ax, GROUND, s)
            Wd.tree(ctx, mx + 110, GROUND, (GROUND - my + 160) / 330, "broad", hexc("#3E7A40"), t)
            left = 1 - 0.6 * ease(u)
            Wd.leaf_cluster(ctx, mx + 20, my - 10, 90 * left, t=t)
            A.draw(ctx, ax, GROUND, s, t, pitch=-0.4 + 0.08 * math.sin(t * 2), mouth=chew, blink=blink(t))
        elif food in ("ants", "termites"):
            mx, my = A.to_screen(A.part("mouth", 0.6), ax, GROUND, s)
            Wd.termite_mound(ctx, mx + 120, GROUND, 330)
            A.draw(ctx, ax, GROUND, s, t, pitch=0.6, tongue=0.5 + 0.5 * math.sin(t * 12), blink=blink(t))
            for i in range(30):
                k = (t * 0.5 + i / 30) % 1
                Wd.ant(ctx, mx + 120 + 140 * math.cos(i) * (1 - k), GROUND - 40 - 200 * k * ((i % 5) / 5), 1.6, t)
        elif food == "fish_catch":
            mx, my = A.to_screen(A.part("mouth", 0.5), ax, GROUND, s)
            A.draw(ctx, ax, GROUND, s, t, pitch=0.5 * ease(u * 2) - 0.6 * ease((u - 0.6) * 3), mouth=0.6 * ease(u * 3), blink=blink(t))
            Wd.fish_small(ctx, mx + 10, my + 20 - 200 * ease((u - 0.6) * 3), 1.1, t, facing=-1)
        else:
            # comida baja: pasto, plantas, frutos, helechos, ramas
            pitch = 0.55
            mx, my = A.to_screen(A.part("mouth", pitch), ax, GROUND, s)
            bite = ease(u)
            for i in range(n_items):
                fx = mx + 30 + i * 90
                vis = 1 - max(0, min(1, (u * n_items - i)))
                if vis <= 0:
                    continue
                if food == "grass":
                    Wd.grass_tuft(ctx, fx, GROUND + 10, 1.8 * vis + 0.2, t=t)
                elif food == "fern":
                    Wd.fern(ctx, fx, GROUND + 10, 1.4 * vis + 0.2, t=t)
                elif food == "fruit":
                    Wd.fruit(ctx, fx, GROUND - 20, 26 * vis + 2, col=food_col or "#E63946")
                elif food == "aquatic":
                    Wd.grass_tuft(ctx, fx, GROUND + 10, 1.5 * vis + 0.2, col="#3E8A6A", t=t)
                elif food == "branches":
                    ctx.move_to(fx - 40, GROUND); ctx.line_to(fx + 10, GROUND - 160 * vis); stroke(ctx, 10, hexc("#6E4A2A"))
                    Wd.leaf_cluster(ctx, fx + 10, GROUND - 160 * vis, 70 * vis + 5, t=t)
                elif food == "carrion":
                    Wd.bones(ctx, fx, GROUND - 30, 60 * vis + 10)
                else:
                    Wd.leaf_cluster(ctx, fx, GROUND - 40, 70 * vis + 5, t=t)
            A.draw(ctx, ax, GROUND, s, t, pitch=pitch, mouth=chew, blink=blink(t), walk=0.0)
        finish(ctx)
    return f


def _eat_swim(ctx, t, u, A, s, food):
    ax = W / 2 - 120 + 140 * ease(u)
    ay = 880
    mx, my = A.to_screen(A.part("mouth"), ax, ay, s)
    mouth = 0.6 + 0.4 * math.sin(t * 4) if food in ("krill", "plankton") else max(0, math.sin(u * math.pi * 3)) * 0.9
    if food in ("krill", "plankton"):
        Wd.krill_swarm(ctx, mx + 160 - 120 * u, my, 230 * (1 - 0.7 * u) + 20, t, n=110, col="#F28C6A" if food == "krill" else "#CFE8B0")
    A.draw(ctx, ax, ay, s, t, swim=0.8, mouth=mouth, blink=blink(t))
    if food in ("fish", "squid", "jellyfish", "algae", "whale"):
        for i in range(3):
            k = u * 3 - i
            if k > 0.8:
                continue
            x = W + 150 - (W + 150 - mx) * ease(max(0, k) / 0.8)
            y = my + 120 * math.sin(i * 2.1) * (1 - ease(max(0, k)))
            if food == "fish":
                Wd.fish_small(ctx, x, y, 1.2, t, facing=-1, col=["#F2A93B", "#9AC9E0", "#F2D54B"][i])
            elif food == "squid":
                Wd.squid(ctx, x, y, 1.1, t)
            elif food == "jellyfish":
                Wd.jellyfish(ctx, x, y, 1.3, t)
            elif food == "algae":
                Wd.leaf_cluster(ctx, x, y, 70, col="#6E8A3A", t=t)


def map_scene(regions, view, pins=(), A=None, icon_at=None, zoom_from="world", hcol="#F2C230", hours=None, extra=None, icon_scale=None):
    """Mapa: pasa de vista mundial a la región, resalta países/continentes y deja caer marcadores."""
    v1 = Wd.map_view(view) if isinstance(view, str) else view
    v0 = Wd.map_view(zoom_from) if zoom_from else v1

    def f(ctx, t, u, T):
        k = ease(min(1, u * 2.0))
        lon0 = v0[0] + (v1[0] - v0[0]) * k
        lat0 = v0[1] + (v1[1] - v0[1]) * k
        kk = math.exp(math.log(v0[2]) + (math.log(v1[2]) - math.log(v0[2])) * k)
        v = (lon0, lat0, kk, W / 2, 880)
        Wd.world_map(ctx, v, regions, hcol=hcol, hk=ease((u - 0.3) * 3), t=t)
        for i, (lon, lat) in enumerate(pins):
            x, y = Wd.project(lon, lat, v)
            d = ease((u - 0.45 - i * 0.08) * 4)
            if d > 0:
                Wd.map_pin(ctx, x, y, 1.2, t, drop=d)
        if A is not None and u > 0.5:
            lon, lat = icon_at if icon_at else (pins[0] if pins else (v1[0], v1[1]))
            x, y = Wd.project(lon, lat, v)
            a = ease((u - 0.5) * 4)
            s = (icon_scale or A.fit(w=260, h=200)) * a
            if s > 0.01:
                if A.swim:
                    A.draw(ctx, x + 40, y + 160, s, t, swim=0.8)
                else:
                    ellipse(ctx, x + 40, y + 182, 150 * a, 22 * a); fill(ctx, (0, 0, 0, 0.25))
                    A.draw(ctx, x + 40, y + 180, s, t, walk=0.3)
        if extra: extra(ctx, t, u, T, v)
        finish(ctx, 0.35)
    return f


def timeline(A, ago, unit="M", env=None, label_marks=None, show_dinos=None, show_humans=True, mood="sunset"):
    """Línea de tiempo: del pasado (izq) al presente (der). ago en millones (M) o miles (k) o años (y)."""
    s = A.fit(w=300, h=230)

    def f(ctx, t, u, T):
        if env:
            bg(ctx, t, env, 60 * u, mood)
            Wd.overlay(ctx, "#000000", 0.28)
        else:
            Wd.grad_v(ctx, 0, H, "#2A2140", "#0E0A1A")
        y = 960
        x0, x1 = 110, W - 110
        ctx.move_to(x0, y); ctx.line_to(x1, y); stroke(ctx, 12, (1, 1, 1, 0.9))
        for i in range(11):
            x = x0 + (x1 - x0) * i / 10
            ctx.move_to(x, y - 16); ctx.line_to(x, y + 16); stroke(ctx, 5, (1, 1, 1, 0.7))
        # "hoy" a la derecha
        if show_humans:
            Wd.human(ctx, x1, y - 22, 150, t=t, pose="wave")
        # marcador que viaja al pasado
        k = ease(min(1, u * 1.6))
        mx = x1 - (x1 - x0 - 120) * k
        ellipse(ctx, mx, y, 26, 26); fill(ctx, hexc("#F2C230"))
        ctx.move_to(mx, y); ctx.line_to(x1, y); stroke(ctx, 12, hexc("#F2C230"))
        Wd.clock(ctx, W / 2, 1110, 62, -t * 1.0, speed=-14 * (1 - k) - 1)
        a = ease((u - 0.35) * 3)
        if a > 0:
            if A.swim:
                A.draw(ctx, mx, y - 150, s * a, t, swim=0.6)
            else:
                A.draw(ctx, mx + 10, y - 28, s * a, t, walk=0.2)
        if show_dinos and a > 0:
            show_dinos(ctx, t, u, (x0, x1, y))
        finish(ctx, 0.35)
    return f


def extinct(A, env, mood="sunset", cause=None, w=560, fade_to="bones", year=None, flip=1):
    """El animal se apaga hasta quedar en huesos; cause: 'hunters', 'climate', 'ships', 'dogs', None."""
    s = A.fit(w=w, h=480)

    def f(ctx, t, u, T):
        bg(ctx, t, env, 100 * u, mood)
        k = ease((u - 0.35) / 0.45)
        ax = W / 2 + 40 - 120 * u * flip
        if A.swim:
            A.draw(ctx, ax, 860 + 60 * k, s, t * (1 - 0.6 * k), swim=0.5 * (1 - k), alpha=1 - 0.85 * k, facing=-flip)
        else:
            if fade_to == "bones" and k > 0.05:
                Wd.bones(ctx, ax, GROUND - 40, 110 * k, col=(0.93, 0.9, 0.8, 1))
                Wd.skull(ctx, ax + A.uw * s * 0.35 * -flip, GROUND - 60, 70 * k, "dino" if A.kind == "biped" and A.id not in ("dodo", "moa", "ave-del-terror", "casuario", "kiwi", "gran-alca") else "mammal")
            A.draw(ctx, ax, GROUND, s, t, facing=-flip, walk=0.5 * (1 - k), speed=1.0, alpha=1 - k, blink=blink(t))
        if cause == "hunters":
            for i in range(3):
                hx = W + 100 - 380 * ease(u * 1.3) + i * 120
                Wd.caveman(ctx, hx, GROUND + 20 + i * 10, 220, t=t, facing=-1, walk=1.0, skin=i)
        elif cause == "climate":
            Wd.thermometer(ctx, 140, 1000, 300, 0.3 + 0.6 * ease(u))
        elif cause == "ships":
            Wd.ship(ctx, W - 220, 700, 120, t)
        finish(ctx, 0.55)
    return f


def related(A, other, rel="pariente", env="grass", other_scale=None, mood=None, other_y=None, labels=None, flip_other=True):
    """Dos animales frente a frente. rel: 'pariente' (lazo con corazón), 'no_es' (X sobre el otro), 'vs' (enfrentados)."""
    s = A.fit(w=440, h=430)

    def f(ctx, t, u, T):
        bg(ctx, t, env, 0, mood)
        a = ease(u * 2.5)
        lx, rx = 290, 790
        if isinstance(other, Actor):
            so = other_scale or other.fit(w=420, h=420)
            if other.swim:
                other.draw(ctx, rx + 300 * (1 - a), other_y or 860, so, t, facing=-1 if flip_other else 1, swim=0.5)
            else:
                other.draw(ctx, rx + 300 * (1 - a), GROUND, so, t, facing=-1 if flip_other else 1, walk=0.6 * (1 - a), blink=blink(t, 2.7))
        elif callable(other):
            other(ctx, t, u, rx + 300 * (1 - a), GROUND)
        else:
            Wd.blob_animal(ctx, rx + 300 * (1 - a), other_y or GROUND, other_scale or 330, other, t=t)
        if A.swim:
            A.draw(ctx, lx - 300 * (1 - a), 860, s, t, swim=0.5, blink=blink(t))
        else:
            A.draw(ctx, lx - 300 * (1 - a), GROUND, s, t, walk=0.6 * (1 - a), blink=blink(t))
        k = ease((u - 0.35) * 3)
        if rel == "pariente" and k > 0:
            ctx.move_to(lx, 650)
            ctx.curve_to(lx + 60, 560 - 40 * k, rx - 60, 560 - 40 * k, lx + (rx - lx) * k, 650 - 0 * k)
            stroke(ctx, 10, (1, 1, 1, 0.9))
            Wd.heart(ctx, W / 2, 590, 110 * k, "#FF5A7A")
        elif rel == "no_es" and k > 0:
            Wd.xmark(ctx, rx, 860, 150, k)
        elif rel == "vs" and k > 0:
            Wd.shake_lines(ctx, W / 2, 820, 80, t, a=k)
        elif rel == "si_es" and k > 0:
            Wd.check(ctx, W / 2, 640, 70, k)
        finish(ctx)
    return f


def roar(A, env, mood=None, w=760, focus_head=True, waves=True, open_=1.0, shake=True, facing=1, extra=None):
    s = A.fit(w=w, h=600)

    def f(ctx, t, u, T):
        sh = 8 * math.sin(t * 50) * max(0, math.sin(u * math.pi)) if shake else 0
        ctx.save(); ctx.translate(sh, sh * 0.5)
        bg(ctx, t, env, 0, mood)
        m = open_ * ease(min(1, u * 3)) * (0.85 + 0.15 * math.sin(t * 14))
        ax = W / 2 - 60 * facing
        if A.swim:
            A.draw(ctx, ax, 880, s, t, swim=0.8, mouth=m, facing=facing)
            mx, my = A.to_screen(A.part("mouth"), ax, 880, s, facing)
        else:
            A.draw(ctx, ax, GROUND, s, t, mouth=m, pitch=-0.15, blink=False, facing=facing, **({"roar": m} if A.kind == "biped" else {}))
            mx, my = A.to_screen(A.part("mouth", -0.15), ax, GROUND, s, facing)
        if waves:
            Wd.sound_waves(ctx, mx + 30 * facing, my, t, R=420, dir=0 if facing > 0 else math.pi, a=0.8 * m)
        if extra: extra(ctx, t, u, T, (mx, my))
        ctx.restore()
        finish(ctx)
    return f


def run(A, env, mood=None, w=700, speed=4.0, extra=None):
    s = A.fit(w=w, h=560)

    def f(ctx, t, u, T):
        bg(ctx, t, env, 2400 * u, mood)
        Wd.speed_lines(ctx, t, 600, 1150, n=16)
        A.draw(ctx, W / 2, GROUND, s, t, walk=1.0, speed=speed, blink=blink(t))
        if extra: extra(ctx, t, u, T)
        finish(ctx)
    return f


def end_q(A, env, mood=None, w=None, ch="?", extra=None, pose=None):
    w = w or (860 if A.swim else 680)
    s = A.fit(w=w, h=640)
    pose = pose or {}

    def f(ctx, t, u, T):
        bg(ctx, t, env, 50 * u, mood)
        if extra: extra(ctx, t, u, T, "back")
        z = 0.92 + 0.08 * ease(u * 3)
        ctx.save(); ctx.translate(W / 2, GROUND); ctx.scale(z, z); ctx.translate(-W / 2, -GROUND)
        if A.swim:
            A.draw(ctx, W / 2 - 40, 860, s, t, swim=0.6, blink=blink(t), **pose)
            hx, hy = A.to_screen(A.part("head"), W / 2 - 40, 860, s)
        else:
            A.draw(ctx, W / 2 - 40, GROUND, s, t, blink=blink(t), **pose)
            hx, hy = A.to_screen(A.part("head"), W / 2 - 40, GROUND, s)
        ctx.restore()
        if ch:
            a = ease((u - 0.1) * 4)
            Wd.bubble_q(ctx, min(W - 140, hx + 120), max(640, hy - 150), 85 * a + 1, a, ch)
        if extra: extra(ctx, t, u, T, "front")
        finish(ctx)
    return f


def hunters(A, env, mood=None, w=560, n=3, flee=True):
    s = A.fit(w=w, h=480)

    def f(ctx, t, u, T):
        bg(ctx, t, env, 400 * u, mood)
        ax = W / 2 + 120 + (300 * ease((u - 0.4) * 2) if flee else 0)
        if A.swim:
            A.draw(ctx, ax, 900, s, t, swim=1.0, facing=1)
        else:
            A.draw(ctx, ax, GROUND, s, t, walk=1.0 if flee else 0.3, speed=2.5, facing=1, blink=blink(t))
        for i in range(n):
            hx = -150 + 420 * ease(u * 1.2) + i * 110 - 60 * (i % 2)
            Wd.caveman(ctx, hx, GROUND + 15 + (i % 2) * 15, 230, t=t + i, facing=1, walk=1.0, skin=i)
        finish(ctx)
    return f


def night(A, env, w=640, action=None):
    s = A.fit(w=w, h=520)

    def f(ctx, t, u, T):
        bg(ctx, t, env, 120 * u, "night")
        A.draw(ctx, W / 2 - 100 + 200 * u, GROUND, s, t, walk=0.6, speed=1.2, blink=blink(t))
        if action: action(ctx, t, u, T, s)
        finish(ctx, 0.6)
    return f


def dive(A, env="ocean", depth_m=1500, w=520):
    s = A.fit(w=w, h=400)

    def f(ctx, t, u, T):
        k = ease(u)
        Wd.grad_v(ctx, 0, H, mix(hexc("#4FA6C8"), hexc("#02101E"), k), mix(hexc("#0C2E4A"), hexc("#000308"), k))
        for i in range(60):
            x = (i * 97) % W
            y = (i * 173 - u * 2400) % H
            ellipse(ctx, x, y, 3, 3); fill(ctx, (1, 1, 1, 0.25))
        A.draw(ctx, W / 2 - 60, 860, s, t, swim=1.0, rot=0.9, blink=blink(t))
        # medidor de profundidad
        x = 950
        ctx.move_to(x, 560); ctx.line_to(x, 1200); stroke(ctx, 8, (1, 1, 1, 0.6))
        yy = 560 + 640 * k
        ellipse(ctx, x, yy, 20, 20); fill(ctx, hexc("#F2C230"))
        for i in range(6):
            ctx.move_to(x - 20, 560 + i * 128); ctx.line_to(x + 20, 560 + i * 128); stroke(ctx, 4, (1, 1, 1, 0.6))
        finish(ctx, 0.5)
    return f


def fossil_dig(kind="skull", env="desert", mood=None, scientist=True, extra=None, bone_scale=90):
    def f(ctx, t, u, T):
        bg(ctx, t, env, 0, mood)
        ctx.save(); ellipse(ctx, W / 2, GROUND + 30, 380, 110); ctx.clip()
        Wd.grad_v(ctx, GROUND - 100, GROUND + 160, "#8A6A48", "#5A4430")
        ctx.restore()
        a = ease((u - 0.15) * 2.5)
        if kind == "skull":
            Wd.skull(ctx, W / 2, GROUND + 30 - 40 * a, bone_scale + 40 * a, "mammal")
        elif kind == "dino_skull":
            Wd.skull(ctx, W / 2, GROUND + 30 - 40 * a, bone_scale + 40 * a, "dino")
        elif kind == "bones":
            Wd.bones(ctx, W / 2, GROUND + 20, 120)
        elif kind == "tooth":
            poly(ctx, [(W / 2 - 60, GROUND), (W / 2, GROUND - 160 * (0.4 + 0.6 * a)), (W / 2 + 60, GROUND)]); fill(ctx, hexc("#E8E0CC"))
        if scientist:
            Wd.scientist(ctx, W / 2 + 330, GROUND + 40, 330, t=t, facing=-1, pose="point", tool="magnifier" if u > 0.4 else None)
        Wd.sparkles(ctx, t, W / 2, GROUND - 40, 180, n=8, a=a)
        if extra: extra(ctx, t, u, T)
        finish(ctx)
    return f


def split(top_f, bot_f, y=900):
    """Pantalla dividida en dos escenas (arriba/abajo)."""
    def f(ctx, t, u, T):
        ctx.save(); ctx.rectangle(0, 0, W, y); ctx.clip(); top_f(ctx, t, u, T); ctx.restore()
        ctx.save(); ctx.rectangle(0, y, W, H - y); ctx.clip(); ctx.translate(0, y - 560); bot_f(ctx, t, u, T); ctx.restore()
        ctx.rectangle(0, y - 4, W, 8); fill(ctx, (1, 1, 1, 0.9))
    return f


def seq(*fs):
    """Divide el segmento en partes iguales (una sub-escena por parte)."""
    n = len(fs)

    def f(ctx, t, u, T):
        i = min(n - 1, int(u * n))
        fs[i](ctx, t, u * n - i, T / n)
    return f
