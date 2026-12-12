"""LogiDatos en estilo caricatura (como MedLogicos).

Uso: python3 renderml/ml.py VIDEO_ID [--still] [--fast]
Lee videos/ID/{spec.json,words.json,vo.mp3} y videos/ID/ml/{plan.json,hero.png,s1.jpg..}
Escribe out/ID-ml.mp4 (1080x1920, 60 fps).

plan.json:
{"env": "jungle", "segs": [ {"v": "hero"}, {"v": "img", "img": "s1"}, {"v": "map", ...}, {"v": "size"}, {"v": "logo"} ]}
hero: flip, zoom [x,y,z] (punto del sprite 0..1 y zoom), fx: shake|ghost|gray|sparkle
img:  img (s1..s4), pan: in|out|left|right|up|down, focus [x,y]
map:  regions, view, pins [[lon,lat]], zoom_from
size: ref human (por defecto), dim len|h
"""
import sys, os, json, math, re, subprocess, unicodedata, random
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "render2d"))

W, H, FPS = 1080, 1920, 60
FONTS = os.path.join(ROOT, "assets", "fonts")
F_SUB = os.path.join(FONTS, "Poppins-ExtraBold.ttf")
F_BLACK = os.path.join(FONTS, "Poppins-Black.ttf")
F_BOLD = os.path.join(FONTS, "Poppins-Bold.ttf")
F_LOGO = os.path.join(FONTS, "SpaceGrotesk.ttf")
YELLOW = (255, 210, 63)
PILLS = [(64, 200, 240), (255, 154, 60), (255, 210, 63), (124, 227, 139), (255, 120, 170), (167, 139, 250)]
TAIL_PAD = 1.4
XF = 0.16  # crossfade entre segmentos (s)

ENVS = {  # centro, borde, partícula, color partícula
    "jungle": ((34, 96, 62), (6, 20, 13), "leaf", (120, 200, 110)),
    "forest": ((44, 92, 60), (8, 20, 14), "leaf", (150, 200, 110)),
    "savanna": ((128, 88, 44), (24, 14, 8), "dust", (255, 220, 160)),
    "desert": ((140, 92, 46), (28, 16, 8), "dust", (255, 214, 150)),
    "grass": ((70, 108, 46), (12, 22, 9), "dust", (240, 240, 170)),
    "river": ((30, 92, 104), (5, 20, 26), "dust", (190, 240, 255)),
    "swamp": ((54, 88, 56), (10, 20, 11), "firefly", (230, 255, 140)),
    "snow": ((44, 76, 112), (8, 16, 30), "snow", (240, 248, 255)),
    "coast": ((40, 74, 100), (8, 18, 30), "dust", (220, 236, 250)),
    "ocean": ((26, 92, 140), (4, 16, 34), "bubble", (190, 235, 255)),
    "cave": ((70, 54, 44), (14, 10, 8), "dust", (255, 210, 160)),
    "night": ((24, 34, 70), (5, 8, 20), "star", (255, 255, 230)),
}


def ease(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def back(x):  # ease-out con rebote
    x = max(0.0, min(1.0, x)); c = 1.9
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def norm(s):
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"[^a-z0-9ñ]", "", "".join(c for c in s if unicodedata.category(c) != "Mn"))


# ------------------------------------------------------------------ imágenes
def blend(dst, src, x, y, a=1.0):
    """Pega src RGBA (uint8) sobre dst RGB en (x, y) con opacidad a."""
    if a <= 0.004:
        return
    h, w = src.shape[:2]
    x0, y0 = max(0, int(x)), max(0, int(y))
    x1, y1 = min(dst.shape[1], int(x) + w), min(dst.shape[0], int(y) + h)
    if x1 <= x0 or y1 <= y0:
        return
    s = src[y0 - int(y):y1 - int(y), x0 - int(x):x1 - int(x)]
    al = s[..., 3:4].astype(np.float32) * (a / 255.0)
    d = dst[y0:y1, x0:x1]
    d[:] = (s[..., :3] * al + d * (1 - al)).astype(np.uint8)


def warp_rgba(src, M, w, h):
    return cv2.warpAffine(src, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))


def sprite_on(dst, spr, cx, by, s, rot=0.0, flip=False, a=1.0, gray=0.0):
    """Dibuja el sprite con su base-centro en (cx, by), escala s."""
    h, w = spr.shape[:2]
    sw, sh = w * s, h * s
    pad = 40
    bw, bh = int(sw * 1.25 + pad), int(sh * 1.25 + pad)
    ox, oy = cx - bw / 2, by - sh - (bh - sh) / 2
    # construir matriz: origen sprite -> caja
    A = np.array([[s * math.cos(rot), -s * math.sin(rot)], [s * math.sin(rot), s * math.cos(rot)]])
    if flip:
        A = A @ np.array([[-1, 0], [0, 1]])
    pivot = np.array([w / 2, h])
    t = np.array([cx - ox, by - oy]) - A @ pivot
    M = np.hstack([A, t[:, None]]).astype(np.float32)
    out = warp_rgba(spr, M, bw, bh)
    if gray > 0:
        g = cv2.cvtColor(out[..., :3], cv2.COLOR_RGB2GRAY)
        g3 = np.repeat(g[..., None], 3, 2)
        out[..., :3] = cv2.addWeighted(out[..., :3], 1 - gray, g3, gray, 0)
    blend(dst, out, ox, oy, a)
    return ox, oy, bw, bh


def radial_bg(c0, c1, cy=0.42):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H * cy) / (H * 0.55)) ** 2)
    k = np.clip(d, 0, 1)[..., None] ** 1.3
    img = np.array(c0, np.float32) * (1 - k) + np.array(c1, np.float32) * k
    return img.astype(np.uint8)


def vignette_mask(strength=0.55, bottom=0.55):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.45) / (H * 0.62)) ** 2)
    m = 1 - strength * np.clip(d - 0.55, 0, 1) ** 1.2
    b = np.clip((yy - H * 0.62) / (H * 0.38), 0, 1)
    m *= 1 - bottom * b ** 1.4
    m = np.clip(m, 0, 1)
    return np.repeat((m * 255).astype(np.uint8)[..., None], 3, 2)


def glow(r, col, a=0.55):
    s = int(r * 2)
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    d = np.sqrt((xx - r) ** 2 + (yy - r) ** 2) / r
    al = np.clip(1 - d, 0, 1) ** 2 * a
    out = np.zeros((s, s, 4), np.uint8)
    out[..., :3] = col
    out[..., 3] = (al * 255).astype(np.uint8)
    return out


# ------------------------------------------------------------------ partículas
class Particles:
    def __init__(self, kind, col, n=34, seed=3):
        R = random.Random(seed)
        self.kind, self.col = kind, col
        self.p = [(R.random(), R.random(), R.uniform(0.6, 1.4), R.uniform(0, 6.28), R.uniform(0.3, 1.0)) for _ in range(n)]

    def draw(self, img, t, a=1.0):
        k, col = self.kind, self.col
        over = img.copy()
        for (x, y, s, ph, al) in self.p:
            if k == "bubble":
                yy = (y - t * 0.05 * s) % 1.1 - 0.05
                xx = x + 0.01 * math.sin(t * 1.5 + ph)
                cv2.circle(over, (int(xx * W), int(yy * H)), int(7 * s), col, 2, cv2.LINE_AA)
            elif k == "snow":
                yy = (y + t * 0.035 * s) % 1.05
                xx = x + 0.02 * math.sin(t + ph)
                cv2.circle(over, (int(xx * W), int(yy * H)), int(4 * s), col, -1, cv2.LINE_AA)
            elif k == "leaf":
                yy = (y + t * 0.025 * s) % 1.1 - 0.05
                xx = x + 0.04 * math.sin(t * 0.7 + ph)
                ang = math.degrees(math.sin(t * 1.3 + ph))
                cv2.ellipse(over, (int(xx * W), int(yy * H)), (int(13 * s), int(6 * s)), ang * 40, 0, 360, col, -1, cv2.LINE_AA)
            elif k == "firefly" or k == "star":
                b = 0.5 + 0.5 * math.sin(t * 2.5 + ph * 3)
                xx = x + 0.01 * math.sin(t * 0.5 + ph)
                yy = y + 0.01 * math.cos(t * 0.4 + ph)
                c = tuple(int(v * (0.4 + 0.6 * b)) for v in col)
                cv2.circle(over, (int(xx * W), int(yy * H)), int(3 * s + 2 * b), c, -1, cv2.LINE_AA)
            else:  # dust
                yy = (y - t * 0.012 * s) % 1.0
                xx = x + 0.015 * math.sin(t * 0.6 + ph)
                cv2.circle(over, (int(xx * W), int(yy * H)), int(3 * s), col, -1, cv2.LINE_AA)
        cv2.addWeighted(over, 0.55 * a, img, 1 - 0.55 * a, 0, dst=img)


# ------------------------------------------------------------------ texto
def font(path, size):
    return ImageFont.truetype(path, size)


def text_layer(parts, fnt, stroke=8, shadow=True, max_w=940, line_gap=1.08, align="center"):
    """parts: lista de (palabra, rgba). Devuelve RGBA con las líneas ya cortadas."""
    sp = fnt.getlength(" ")
    lines, cur, cw = [], [], 0
    for word, col in parts:
        ww = fnt.getlength(word)
        if cur and cw + sp + ww > max_w:
            lines.append(cur); cur, cw = [], 0
        cur.append((word, col, ww)); cw += (sp if len(cur) > 1 else 0) + ww
    if cur:
        lines.append(cur)
    asc, desc = fnt.getmetrics()
    lh = int((asc + desc) * line_gap)
    wmax = max(sum(w for _, _, w in l) + sp * (len(l) - 1) for l in lines)
    pad = stroke + 18
    img = Image.new("RGBA", (int(wmax + pad * 2), int(lh * len(lines) + pad * 2)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pos = []
    for i, l in enumerate(lines):
        lw = sum(w for _, _, w in l) + sp * (len(l) - 1)
        x = pad + (wmax - lw) / 2 if align == "center" else pad
        y = pad + i * lh
        for word, col, ww in l:
            pos.append((x, y, word, col)); x += ww + sp
    if shadow:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ds = ImageDraw.Draw(sh)
        for x, y, word, col in pos:
            ds.text((x, y + 7), word, font=fnt, fill=(0, 0, 0, 150), stroke_width=stroke, stroke_fill=(0, 0, 0, 150))
        sh = sh.filter(ImageFilter.GaussianBlur(6))
        img.alpha_composite(sh)
    for x, y, word, col in pos:
        d.text((x, y), word, font=fnt, fill=col, stroke_width=stroke, stroke_fill=(16, 16, 22, 255))
    return np.array(img)


def pill_layer(text, bg, fg=(16, 20, 26), size=46, pad=(30, 12)):
    f = font(F_SUB, size)
    tw = f.getlength(text)
    asc, desc = f.getmetrics()
    w, h = int(tw + pad[0] * 2), int(asc + desc * 0.4 + pad[1] * 2)
    S = 3
    img = Image.new("RGBA", ((w + 20) * S, (h + 20) * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([10 * S, 14 * S, (10 + w) * S, (14 + h) * S], radius=h * S // 2, fill=(0, 0, 0, 90))
    d.rounded_rectangle([10 * S, 10 * S, (10 + w) * S, (10 + h) * S], radius=h * S // 2, fill=bg + (255,))
    img = img.resize((w + 20, h + 20), Image.LANCZOS)
    d = ImageDraw.Draw(img)
    d.text((10 + pad[0], 10 + pad[1] - desc * 0.15), text, font=f, fill=fg)
    return np.array(img)


def badge_layer(value, accent):
    f = font(F_BLACK, 104 if len(value) <= 9 else 84)
    tw = f.getlength(value)
    asc, desc = f.getmetrics()
    w, h = int(tw + 90), int(asc + desc * 0.3 + 40)
    S = 3
    img = Image.new("RGBA", ((w + 30) * S, (h + 30) * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([15 * S, 22 * S, (15 + w) * S, (22 + h) * S], radius=40 * S, fill=(0, 0, 0, 110))
    d.rounded_rectangle([15 * S, 15 * S, (15 + w) * S, (15 + h) * S], radius=40 * S, fill=(255, 255, 255, 255), outline=accent + (255,), width=9 * S)
    img = img.resize((w + 30, h + 30), Image.LANCZOS)
    d = ImageDraw.Draw(img)
    d.text((15 + 45, 15 + 14 - desc * 0.1), value, font=f, fill=(22, 26, 40))
    return np.array(img)


# ------------------------------------------------------------------ subtítulos
NUMW = set("uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince veinte treinta cuarenta cincuenta sesenta setenta ochenta noventa cien ciento doscientos trescientos cuatrocientos quinientos seiscientos setecientos ochocientos novecientos mil millones millon".split())
STOP = set("el la los las un una unos unas de del al y o que en con por para su sus es era como se lo le mas muy tan sin sobre entre hasta este esta estos estas ese esa pero aunque".split())


class Subs:
    def __init__(self, ws, keys):
        self.f = font(F_SUB, 74)
        self.ws = ws
        self.keys = keys
        phrases, cur = [], []
        for i, w in enumerate(ws):
            cur.append(i)
            txt = w["text"]
            nchar = sum(len(ws[j]["text"]) + 1 for j in cur)
            if re.search(r"[.,:;?!]$", txt) or len(cur) >= 7 or nchar > 40:
                phrases.append(cur); cur = []
        if cur:
            phrases.append(cur)
        self.ph = phrases
        self.cache = {}

    def is_key(self, i):
        n = norm(self.ws[i]["text"])
        return n in self.keys or n in NUMW or n.isdigit()

    def layer(self, p, k):
        key = (p, k)
        if key not in self.cache:
            parts = []
            for j, i in enumerate(self.ph[p]):
                w = self.ws[i]["text"]
                if j < k:
                    col = YELLOW + (255,) if self.is_key(i) else (255, 255, 255, 255)
                else:
                    col = (175, 175, 182, 150)
                parts.append((w, col))
            self.cache[key] = text_layer(parts, self.f)
        return self.cache[key]

    def draw(self, img, t):
        cur = None
        for p, idx in enumerate(self.ph):
            st = self.ws[idx[0]]["start"] - 0.05
            nxt = self.ws[self.ph[p + 1][0]]["start"] - 0.05 if p + 1 < len(self.ph) else 1e9
            if st <= t < nxt and t < self.ws[idx[-1]]["end"] + 1.2:
                cur = (p, st)
        if cur is None:
            return
        p, st = cur
        k = sum(1 for i in self.ph[p] if self.ws[i]["start"] <= t + 0.02)
        L = self.layer(p, k)
        u = ease((t - st) / 0.12)
        y = int(1500 - L.shape[0] / 2 + 18 * (1 - u))
        blend(img, L, (W - L.shape[1]) // 2, y, u)


# ------------------------------------------------------------------ mapa
def map_frame(regions, v0, v1, pins, u, t, hero_icon):
    import cairo
    import world as Wd
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    k = ease(min(1, u * 1.8))
    lon0 = v0[0] + (v1[0] - v0[0]) * k
    lat0 = v0[1] + (v1[1] - v0[1]) * k
    kk = math.exp(math.log(v0[2]) + (math.log(v1[2]) - math.log(v0[2])) * k)
    v = (lon0, lat0, kk, W / 2, 880)
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgb(0, 0.10, 0.25, 0.45); g.add_color_stop_rgb(1, 0.03, 0.09, 0.2)
    ctx.rectangle(0, 0, W, H); ctx.set_source(g); ctx.fill()
    hl = set()
    for h in regions:
        hl.update(Wd.CONT.get(h, [h]))
    hk = ease((u - 0.3) * 3)
    pulse = 0.5 + 0.5 * math.sin(t * 5)
    for name, polys in Wd.world().items():
        if name == "Antarctica" and v[1] > -30:
            continue
        on = name in hl
        base = (0.45, 0.74, 0.42)
        hc = (1.0, 0.82, 0.25)
        m = hk if on else 0
        col = tuple(base[i] * (1 - m) + hc[i] * m for i in range(3))
        if on:
            col = tuple(c + (1 - c) * 0.15 * pulse * hk for c in col)
        for ring in polys:
            lons = [lo for lo, la in ring]
            if max(lons) - min(lons) > 180:
                ring = [((lo + 360) if lo < 0 else lo, la) for lo, la in ring]
            pts = [Wd.project(lo, la, v) for lo, la in ring]
            if all(p[0] < -300 or p[0] > W + 300 or p[1] < -300 or p[1] > H + 300 for p in pts[::4]):
                continue
            ctx.move_to(*pts[0])
            for p in pts[1:]:
                ctx.line_to(*p)
            ctx.close_path()
            ctx.set_source_rgb(*col); ctx.fill_preserve()
            ctx.set_source_rgb(0.06, 0.12, 0.1); ctx.set_line_width(2.6 if on else 1.6); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()
    for i, (lon, lat) in enumerate(pins):
        x, y = Wd.project(lon, lat, v)
        d = ease((u - 0.45 - i * 0.08) * 4)
        if d > 0:
            Wd.map_pin(ctx, x, y, 1.3, t, drop=d)
    surf.flush()
    a = np.ndarray((H, W, 4), np.uint8, surf.get_data())
    img = a[..., [2, 1, 0]].copy()
    if hero_icon is not None and u > 0.5:
        lon, lat = pins[0] if pins else (v1[0], v1[1])
        x, y = Wd.project(lon, lat, v)
        s = back((u - 0.5) * 3.5)
        if s > 0.02:
            ic = cv2.resize(hero_icon, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
            blend(img, ic, x - ic.shape[1] / 2 + 150, y - ic.shape[0] / 2 + 150)
    return img


def circle_icon(spr, d=300, ring=(255, 255, 255)):
    h, w = spr.shape[:2]
    s = d * 0.86 / max(w, h)
    sm = cv2.resize(spr, (int(w * s), int(h * s)), interpolation=cv2.INTER_AREA)
    out = np.zeros((d + 20, d + 20, 4), np.uint8)
    c = (d + 20) // 2
    cv2.circle(out, (c, c + 6), d // 2, (0, 0, 0, 110), -1, cv2.LINE_AA)
    cv2.circle(out, (c, c), d // 2, (30, 52, 86, 255), -1, cv2.LINE_AA)
    blend_rgba(out, sm, c - sm.shape[1] // 2, c - sm.shape[0] // 2)
    cv2.circle(out, (c, c), d // 2, ring + (255,), 10, cv2.LINE_AA)
    return out


def blend_rgba(dst, src, x, y):
    h, w = src.shape[:2]
    d = dst[y:y + h, x:x + w]
    a = src[..., 3:4].astype(np.float32) / 255
    d[..., :3] = (src[..., :3] * a + d[..., :3] * (1 - a)).astype(np.uint8)
    d[..., 3] = np.maximum(d[..., 3], src[..., 3])


# ------------------------------------------------------------------ logo
def logo_layer(scale=1.0):
    import cairo
    S = 2
    w, h = int(900 * scale), int(820 * scale)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w * S, h * S)
    ctx = cairo.Context(surf)
    ctx.scale(S * scale, S * scale)

    def rr(x, y, ww, hh, r):
        ctx.new_sub_path()
        ctx.arc(x + ww - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + ww - r, y + hh - r, r, 0, math.pi / 2)
        ctx.arc(x + r, y + hh - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); ctx.close_path()
    cx, top, side = 450, 30, 400
    x0 = cx - side / 2
    rr(x0, top + 14, side, side, 90); ctx.set_source_rgba(0, 0, 0, 0.35); ctx.fill()
    rr(x0, top, side, side, 90); ctx.set_source_rgb(1.0, 0.824, 0.247); ctx.fill()
    k = side / 200 * 0.7
    ox, oy = x0 + side * 0.15 - 5 * k, top + side * 0.15 + 3 * k
    ctx.set_source_rgb(0.043, 0.063, 0.125)
    for (x, y, ww, hh) in ((38, 28, 34, 144), (38, 138, 134, 34), (88, 98, 34, 56), (138, 66, 34, 88)):
        rr(ox + x * k, oy + y * k, ww * k, hh * k, 8 * k); ctx.fill()
    ctx.arc(ox + 155 * k, oy + 38 * k, 15 * k, 0, 2 * math.pi); ctx.fill()
    surf.flush()
    a = np.ndarray((h * S, w * S, 4), np.uint8, surf.get_data())
    rgba = a[..., [2, 1, 0, 3]].copy()
    # despremultiplicar
    al = rgba[..., 3:4].astype(np.float32)
    rgba[..., :3] = np.where(al > 0, np.clip(rgba[..., :3] * 255.0 / np.maximum(al, 1), 0, 255), 0).astype(np.uint8)
    img = Image.fromarray(rgba).resize((w, h), Image.LANCZOS)
    # wordmark
    f = ImageFont.truetype(F_LOGO, int(150 * scale)); f.set_variation_by_name("Bold")
    d = ImageDraw.Draw(img)
    t1, t2 = "Logi", "Datos"
    w1, w2 = f.getlength(t1), f.getlength(t2)
    x = (w - (w1 + w2)) / 2
    y = (top + side + 40) * scale
    for (tx, txt, col) in ((x, t1, (245, 243, 234)), (x + w1, t2, (255, 210, 63))):
        d.text((tx, y + 8 * scale), txt, font=f, fill=(0, 0, 0, 110))
        d.text((tx, y), txt, font=f, fill=col, stroke_width=int(4 * scale), stroke_fill=(11, 16, 32))
    return np.array(img)


# ------------------------------------------------------------------ escenas
class Video:
    def __init__(self, vid, fast=False):
        self.vid = vid
        self.vdir = os.path.join(ROOT, "videos", vid)
        self.mdir = os.path.join(self.vdir, "ml")
        self.spec = json.load(open(os.path.join(self.vdir, "spec.json"), encoding="utf-8"))
        self.plan = json.load(open(os.path.join(self.mdir, "plan.json"), encoding="utf-8"))
        words = json.load(open(os.path.join(self.vdir, "words.json"), encoding="utf-8"))
        self.vo = os.path.join(self.vdir, "vo.mp3")
        vo_dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", self.vo]))
        from engine import segment_times
        self.segs, self.ws, self.total = segment_times(self.spec, words, vo_dur, FPS)
        env = self.plan.get("env", self.spec.get("env", "forest"))
        if env not in ENVS:
            env = "forest"
        c0, c1, pk, pc = ENVS[env]
        self.env = env
        self.bg = radial_bg(c0, c1)
        self.parts = Particles(pk, pc)
        self.vig = vignette_mask()
        self.glow = glow(520, tuple(min(255, int(v * 1.9 + 40)) for v in c0), 0.45)
        hero = os.path.join(self.mdir, "hero.png")
        self.hero = np.array(Image.open(hero).convert("RGBA")) if os.path.exists(hero) else None
        if self.hero is not None:
            ys, xs = np.where(self.hero[..., 3] > 20)
            self.hero = self.hero[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()
            self.icon = circle_icon(self.hero)
        self.imgs = {}
        for k in ("s1", "s2", "s3", "s4", "s5"):
            for ext in (".jpg", ".png", ".webp"):
                p = os.path.join(self.mdir, k + ext)
                if os.path.exists(p):
                    self.imgs[k] = self.cover(np.array(Image.open(p).convert("RGB")))
        keys = set()
        for sg in self.spec["segments"]:
            lab = sg.get("label", {})
            for t in [lab.get("pill", "")] + list(lab.get("data", [])):
                for w in t.split():
                    n = norm(w)
                    if len(n) >= 4 and n not in STOP:
                        keys.add(n)
        for w in self.spec["title"].split():
            if len(norm(w)) >= 3:
                keys.add(norm(w))
        keys |= set(norm(w) for w in self.plan.get("keys", []))
        self.subs = Subs(self.ws, keys)
        self.pills, self.badges = {}, {}
        for i, sg in enumerate(self.spec["segments"]):
            lab = sg.get("label", {})
            col = PILLS[i % len(PILLS)]
            if "data" in lab:
                self.pills[i] = pill_layer(lab["data"][0], col)
                self.badges[i] = badge_layer(lab["data"][1], col)
            elif lab.get("pill"):
                self.pills[i] = pill_layer(lab["pill"], col)
        self.wm = text_layer([("LogiDatos", (255, 255, 255, 190))], font(F_BOLD, 34), stroke=0, shadow=False)
        self.follow = pill_layer("SÍGUENOS +", (56, 189, 248), size=50)
        self.logo = logo_layer(0.95)
        self.stars = Particles("star", (255, 255, 230), n=60, seed=9)
        self.human = None
        hp = os.path.join(ROOT, "assets", "ml", "human.png")
        if os.path.exists(hp):
            hh = np.array(Image.open(hp).convert("RGBA"))
            ys, xs = np.where(hh[..., 3] > 20)
            self.human = hh[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()
        try:
            from catalog2d import CAT
            c = CAT.get(vid)
            self.real = c[2] if c else None
        except Exception:
            self.real = None
        self.follow_t = next((w["start"] for w in self.ws if norm(w["text"]).startswith("siguenos") or norm(w["text"]).startswith("sigue")), None)

    def cover(self, im):
        h, w = im.shape[:2]
        s = max(W * 1.18 / w, H * 1.18 / h)
        return cv2.resize(im, (int(w * s), int(h * s)), interpolation=cv2.INTER_CUBIC if s > 1 else cv2.INTER_AREA)

    # --- tipos de segmento
    def seg_hero(self, img, t, u, T, p, i):
        img[:] = self.bg
        self.parts.draw(img, t)
        hs = self.hero
        h, w = hs.shape[:2]
        fl = p.get("flip", False)
        fit = min(860 / w, 860 / h) * p.get("scale", 1.0)
        pop = back(min(1, (t - self.segs[i][0]) / 0.35)) if p.get("pop", i == 0) else 1.0
        s0 = fit * (1.0 + 0.06 * u)
        cx0, by0 = W / 2, 1190
        zx, zy, zz = p.get("zoom", [0.5, 0.5, 1.0])
        k = ease((u - 0.05) / 0.45) if zz != 1.0 else 0.0
        Z = 1 + (zz - 1) * k
        Px = cx0 + (zx - 0.5) * w * s0 * (-1 if fl else 1)
        Py = by0 - (1 - zy) * h * s0
        Ax, Ay = W / 2, 820
        cx = Px + (cx0 - Px) * Z + (Ax - Px) * k
        by = Py + (by0 - Py) * Z + (Ay - Py) * k
        s = s0 * Z * pop
        fx = p.get("fx")
        if fx == "shake" and 0.15 < u < 0.85:
            cx += 9 * math.sin(t * 61); by += 7 * math.sin(t * 47)
        bob = 6 * math.sin(t * 2.6)
        blend(img, self.glow, cx - 520, by - h * s * 0.55 - 520, 0.9)
        if zz == 1.0:
            sh = np.zeros((90, 760, 4), np.uint8)
            cv2.ellipse(sh, (380, 45), (int(min(370, w * s * 0.45)), 24), 0, 0, 360, (0, 0, 0, 120), -1, cv2.LINE_AA)
            blend(img, cv2.GaussianBlur(sh, (0, 0), 9), cx - 380, by - 42)
        gray = ease((u - 0.25) * 2) * 0.85 if fx == "gray" else 0
        a = 1.0
        if fx == "ghost":
            a = 1 - 0.5 * ease((u - 0.2) * 2.5) * (0.6 + 0.4 * math.sin(t * 3))
        sprite_on(img, hs, cx, by + bob, s * (1 + 0.012 * math.sin(t * 2.6)), rot=0.015 * math.sin(t * 1.3), flip=fl, a=a, gray=gray)
        if fx == "ghost":
            ov = img.copy()
            for k2 in range(7):
                x = int(-200 + k2 * 220 + 40 * math.sin(t * 0.6 + k2))
                pts = np.array([[x, 0], [x + 90, 0], [x + 420, H], [x + 260, H]], np.int32)
                cv2.fillPoly(ov, [pts], (0, 0, 0), cv2.LINE_AA)
            q = 0.3 * ease((u - 0.15) * 3)
            cv2.addWeighted(ov, q, img, 1 - q, 0, dst=img)
        if fx == "shake":
            for r in range(3):
                ph = (t * 1.6 + r / 3) % 1
                rr = int(ph * 380) + 120
                ov = img.copy()
                hx = int(cx + (-1 if fl else 1) * w * s * 0.3)
                cv2.ellipse(ov, (hx, int(by - h * s * 0.7)), (rr, int(rr * 0.8)), 0, -40, 40, (255, 255, 255), 8, cv2.LINE_AA)
                cv2.addWeighted(ov, 0.6 * (1 - ph), img, 1 - 0.6 * (1 - ph), 0, dst=img)
        if zz != 1.0 and p.get("ring", True):
            rx = int(cx + (zx - 0.5) * w * s * (-1 if fl else 1))
            ry = int(by - (1 - zy) * h * s)
            kr = ease((u - 0.35) * 4)
            if kr > 0:
                ov = img.copy()
                R = max(2, int(p.get("ring_r", 170) * kr + 10 * math.sin(t * 6) * kr))
                cv2.circle(ov, (rx, ry), R, YELLOW, 10, cv2.LINE_AA)
                cv2.addWeighted(ov, 0.85, img, 0.15, 0, dst=img)
        if fx == "sparkle":
            self.sparkles(img, t, cx, by - h * s * 0.5, 380)

    def sparkles(self, img, t, x, y, R):
        for k in range(10):
            ph = k * 2.39
            a = 0.5 + 0.5 * math.sin(t * 4 + ph)
            px, py = x + R * math.cos(ph + t * 0.3), y + R * 0.8 * math.sin(ph * 1.7 + t * 0.2)
            r = int(10 + 14 * a)
            pts = np.array([[px, py - r * 2], [px + r * 0.45, py - r * 0.45], [px + r * 2, py], [px + r * 0.45, py + r * 0.45], [px, py + r * 2], [px - r * 0.45, py + r * 0.45], [px - r * 2, py], [px - r * 0.45, py - r * 0.45]], np.int32)
            cv2.fillPoly(img, [pts], (255, 248, 200), cv2.LINE_AA)

    def seg_img(self, img, t, u, T, p, i):
        src = self.imgs[p["img"]]
        h, w = src.shape[:2]
        pan = p.get("pan", ["in", "right", "out", "left", "up"][i % 5])
        z0, z1 = 1.0 / 1.18, 1.0 / 1.18 * 1.1
        if pan == "out":
            z0, z1 = z1, z0
        k = ease(u) * 0.7 + u * 0.3
        z = z0 + (z1 - z0) * k
        fx, fy = p.get("focus", [0.5, 0.42])
        dx = {"left": 1, "right": -1}.get(pan, 0) * 40 * (k - 0.5)
        dy = {"up": 1, "down": -1}.get(pan, 0) * 50 * (k - 0.5)
        s = z * (W * 1.18 / w if w / h < W / H else H * 1.18 / h) * (w / src.shape[1])
        s = max(W / w, H / h) * (z * 1.18)
        cxs, cys = fx * w, fy * h
        M = np.float32([[s, 0, W / 2 - cxs * s + dx], [0, s, H * 0.45 - cys * s + dy]])
        # mantener dentro
        M[0, 2] = min(0, max(W - w * s, M[0, 2])); M[1, 2] = min(0, max(H - h * s, M[1, 2]))
        cv2.warpAffine(src, M, (W, H), dst=img, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        self.parts.draw(img, t, 0.5)

    def seg_map(self, img, t, u, T, p, i):
        import world as Wd
        v1 = Wd.map_view(p["view"]) if isinstance(p["view"], str) else tuple(p["view"]) + (W / 2, 880)
        zf = p.get("zoom_from", "world")
        v0 = Wd.map_view(zf) if zf else v1
        img[:] = map_frame(p.get("regions", []), v0, v1, [tuple(x) for x in p.get("pins", [])], u, t, self.icon if self.hero is not None else None)

    def seg_size(self, img, t, u, T, p, i):
        img[:] = self.bg
        self.parts.draw(img, t)
        hs = self.hero
        h, w = hs.shape[:2]
        L = (self.real or {}).get("len", 2.0)
        Ht = (self.real or {}).get("h", 1.5)
        hum_h = 1.75
        aspect = h / w
        big = max(L * 1.0, hum_h * 0.5)
        area_w, area_h = 860, 820
        ppm = min(area_w * 0.78 / L, area_h / max(L * aspect, hum_h))
        sw = L * ppm
        s = sw / w
        by = 1240
        hx = 120 + 0
        k = ease(u / 0.25)
        cx = W / 2 + 70
        blend(img, self.glow, cx - 520, by - h * s * 0.5 - 520, 0.8)
        sprite_on(img, hs, cx, by, s * (0.92 + 0.08 * back(min(1, u / 0.3))), flip=p.get("flip", False))
        if self.human is not None:
            hh, hw = self.human.shape[:2]
            hs2 = hum_h * ppm / hh
            hx = cx - sw / 2 - hw * hs2 / 2 - 30
            hx = max(hw * hs2 / 2 + 30, hx)
            sprite_on(img, self.human, hx, by, hs2 * back(min(1, max(0, (u - 0.1) / 0.3))))
        # regla
        dim = p.get("dim", "len")
        kk = ease((u - 0.25) * 3)
        if kk > 0:
            if dim == "len":
                y = int(by + 50)
                x0, x1 = int(cx - sw / 2), int(cx - sw / 2 + sw * kk)
                cv2.line(img, (x0, y), (x1, y), (255, 255, 255), 8, cv2.LINE_AA)
                for xx in (x0, x1):
                    cv2.line(img, (xx, y - 22), (xx, y + 22), (255, 255, 255), 8, cv2.LINE_AA)
            else:
                x = int(cx + sw / 2 + 50)
                hh_px = h * s
                y0, y1 = int(by), int(by - hh_px * kk)
                cv2.line(img, (x, y0), (x, y1), (255, 255, 255), 8, cv2.LINE_AA)
                for yy in (y0, y1):
                    cv2.line(img, (x - 22, yy), (x + 22, yy), (255, 255, 255), 8, cv2.LINE_AA)

    def seg_logo(self, img, t, u, T, p, i):
        img[:] = self.logo_bg
        self.stars.draw(img, t)
        a = self.segs[i][0]
        k = back(min(1, (t - a) / 0.5))
        L = self.logo
        s = max(0.05, k) * (1 + 0.015 * math.sin(t * 2.2))
        Ls = cv2.resize(L, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LINEAR)
        g = self.logo_glow
        blend(img, g, W / 2 - g.shape[1] / 2, 760 - g.shape[0] / 2, 0.6 + 0.2 * math.sin(t * 2.5))
        blend(img, Ls, W / 2 - Ls.shape[1] / 2, 800 - Ls.shape[0] / 2 - 8 * math.sin(t * 2.0))
        if self.follow_t is not None and t >= self.follow_t:
            kk = back(min(1, (t - self.follow_t) / 0.35))
            F = cv2.resize(self.follow, None, fx=max(0.05, kk), fy=max(0.05, kk))
            blend(img, F, W / 2 - F.shape[1] / 2, 1240 - F.shape[0] / 2)

    # --- frame
    def seg_at(self, t):
        for i, (a, b) in enumerate(self.segs):
            if a <= t < b:
                return i
        return len(self.segs) - 1

    def draw_seg(self, img, i, t):
        a, b = self.segs[i]
        u = min(1.0, max(0.0, (t - a) / (b - a)))
        p = self.plan["segs"][i]
        v = p["v"]
        getattr(self, "seg_" + v)(img, t, u, b - a, p, i)
        if v in ("img", "hero", "size"):
            cv2.multiply(img, self.vig, dst=img, scale=1 / 255)
        elif v == "map":
            cv2.multiply(img, self.vig_soft, dst=img, scale=1 / 255)

    def overlays(self, img, i, t):
        a, b = self.segs[i]
        if i in self.pills and self.plan["segs"][i]["v"] != "logo":
            P = self.pills[i]
            k = back(min(1, (t - a - 0.05) / 0.3))
            if k > 0.02:
                Ps = cv2.resize(P, None, fx=k, fy=k) if abs(k - 1) > 0.01 else P
                blend(img, Ps, W / 2 - Ps.shape[1] / 2, 205 - Ps.shape[0] / 2)
        if i in self.badges:
            B = self.badges[i]
            k = back(min(1, (t - a - 0.3) / 0.35))
            if k > 0.02:
                Bs = cv2.resize(B, None, fx=k, fy=k) if abs(k - 1) > 0.01 else B
                blend(img, Bs, W / 2 - Bs.shape[1] / 2, 360 - Bs.shape[0] / 2 + 6 * math.sin(t * 2))
        blend(img, self.wm, 22, 50)
        self.subs.draw(img, t)

    def frame(self, img, t, scratch):
        i = self.seg_at(t)
        a = self.segs[i][0]
        self.draw_seg(img, i, t)
        if i > 0 and t - a < XF:
            self.draw_seg(scratch, i - 1, t)
            k = ease((t - a) / XF)
            cv2.addWeighted(img, k, scratch, 1 - k, 0, dst=img)
        self.overlays(img, i, t)

    def prepare(self):
        self.vig_soft = vignette_mask(0.45, 0.4)
        self.logo_bg = radial_bg((24, 40, 84), (6, 10, 24), 0.4)
        self.logo_glow = glow(480, (60, 140, 255), 0.5)


def main():
    vid = sys.argv[1]
    V = Video(vid)
    V.prepare()
    img = np.zeros((H, W, 3), np.uint8)
    scratch = np.zeros_like(img)
    work = os.path.join(ROOT, "out", vid + "-ml")
    os.makedirs(work, exist_ok=True)
    if "--still" in sys.argv:
        for i, (a, b) in enumerate(V.segs):
            for frac in (0.3, 0.8):
                t = a + (b - a) * frac
                V.frame(img, t, scratch)
                Image.fromarray(img).save(os.path.join(work, f"still_{i}_{int(frac * 100)}.jpg"), quality=88)
        print(work)
        return
    music = os.path.join(ROOT, "assets", "music.mp3")
    out = os.path.join(ROOT, "out", f"{vid}-ml.mp4")
    tmp = out + ".tmp.mp4"
    total = V.total
    fc = (f"[1:a]apad,atrim=0:{total:.3f}[vo];"
          f"[2:a]atrim=0:{total:.3f},volume=0.16,afade=t=out:st={total - 1.7:.3f}:d=1.7[mu];"
          f"[vo][mu]amix=inputs=2:normalize=0,alimiter=limit=0.95[aout]")
    preset = "veryfast" if "--fast" in sys.argv else "medium"
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", V.vo, "-stream_loop", "-1", "-i", music, "-filter_complex", fc, "-map", "0:v", "-map", "[aout]",
           "-c:v", "libx264", "-preset", preset, "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS), "-c:a", "aac", "-b:a", "192k",
           "-movflags", "+faststart", "-t", f"{total:.3f}", tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(round(total * FPS))
    for f in range(n):
        V.frame(img, f / FPS, scratch)
        p.stdin.write(img.tobytes())
        if f % 600 == 0:
            print(f"[{vid}] frame {f}/{n}", flush=True)
    p.stdin.close()
    if p.wait() != 0:
        raise SystemExit("ffmpeg failed")
    os.replace(tmp, out)
    print(f"[{vid}] wrote {out}", flush=True)


if __name__ == "__main__":
    main()
