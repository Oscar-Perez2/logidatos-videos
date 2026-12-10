"""LogiDatos animal video in the low-poly 3D 'survival guide' style.

Usage: python3 renderlp/video_lp.py VIDEO_ID [--test] [--fps 60]
Reads videos/VIDEO_ID/{spec.json,vo.mp3,words.json}; writes out/VIDEO_ID-lp.mp4
"""
import sys, os, json, math, re, subprocess, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from engine import *
from creature_lp import Creature
from envs_lp import build_env, env_light, eat_plant
from person_lp import person_meshes, person_items, ZERO

W, H = 1080, 1920
TAIL_PAD = 1.4
FA = os.path.join(ROOT, 'assets', 'fonts', 'Anton-Regular.ttf')

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lerp(a, b, t): return a + (b - a) * t
def ease(t): t = clamp(t); return t * t * (3 - 2 * t)
def pop(t, t0, d=0.25):
    u = (t - t0) / d
    if u <= 0: return 0.0
    if u >= 1: return 1.0
    c1 = 2.0; c3 = c1 + 1
    return 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2

def segment_times(spec, words, vo_dur, fps):
    ws = [w for w in words if not w['text'].startswith('[') and w['text'].strip() and w.get('type', 'word') == 'word']
    counts = [len(s['text'].split()) for s in spec['segments']]
    starts = []
    if sum(counts) == len(ws):
        i = 0
        for c in counts: starts.append(ws[i]['start']); i += c
    else:
        chars = [len(s['text']) for s in spec['segments']]; tot = sum(chars); acc = 0
        for c in chars: starts.append(vo_dur * acc / tot); acc += c
    starts[0] = 0.0
    total = vo_dur + TAIL_PAD
    bounds = [max(0.0, s - 0.06) if i else 0.0 for i, s in enumerate(starts)] + [total]
    fr = [round(b * fps) for b in bounds]
    return [(fr[i] / fps, fr[i + 1] / fps) for i in range(len(fr) - 1)], ws, total

_f = {}
def F(size):
    if size not in _f: _f[size] = ImageFont.truetype(FA, size)
    return _f[size]
GOLD = (246, 196, 66); BROWN = (92, 26, 16)

def caption(img, text, t, t0, y=250):
    s = pop(t, t0, 0.22)
    if s <= 0: return
    d = ImageDraw.Draw(img); size = 104
    while size > 50 and d.textlength(text, font=F(size)) > W - 120: size -= 4
    f = F(int(size * (0.6 + 0.4 * s)))
    d.text((W / 2 + 5, y + 7), text, font=f, fill=(30, 10, 5), anchor='mm', stroke_width=9, stroke_fill=(30, 10, 5))
    d.text((W / 2, y), text, font=f, fill=GOLD, anchor='mm', stroke_width=9, stroke_fill=BROWN)

def small_label(img, text, t, t0, y=140):
    s = pop(t, t0, 0.22)
    if s <= 0: return
    d = ImageDraw.Draw(img); f = F(int(52 * max(0.3, s))); tw = d.textlength(text, font=f)
    d.rounded_rectangle([W / 2 - tw / 2 - 26, y - 38 * s, W / 2 + tw / 2 + 26, y + 38 * s], 22, fill=(28, 38, 58), outline=(12, 16, 26), width=5)
    d.text((W / 2, y + 2), text, font=f, fill=(255, 255, 255), anchor='mm')

def tag(img, text, anchor, t, t0, style='yellow', dy=-190, dx=0):
    if anchor is None: return
    s = pop(t, t0, 0.25)
    if s <= 0: return
    ax, ay = anchor
    if not (-200 < ax < W + 200 and -200 < ay < H + 200): return
    d = ImageDraw.Draw(img); bx, by = ax + dx, max(380, ay + dy * s)
    d.line([(ax, ay), (bx, by)], fill=(20, 15, 10), width=8)
    d.line([(ax, ay), (bx, by)], fill=(255, 230, 120) if style == 'yellow' else (255, 255, 255), width=4)
    f = F(int(64 * max(0.3, s))); tw = d.textlength(text, font=f)
    fill, fg = ((246, 196, 66), (25, 18, 10)) if style == 'yellow' else ((216, 54, 47), (255, 255, 255))
    bx = min(max(bx, tw / 2 + 50), W - tw / 2 - 50)
    d.rounded_rectangle([bx - tw / 2 - 26, by - 46 * s, bx + tw / 2 + 26, by + 46 * s], radius=int(40 * s), fill=fill, outline=(20, 15, 10), width=6)
    d.text((bx, by + 2), text, font=f, fill=fg, anchor='mm')

def red_pill(img, text, t, t0, y=1560):
    s = pop(t, t0, 0.25)
    if s <= 0: return
    d = ImageDraw.Draw(img); f = F(int(70 * max(0.3, s))); tw = d.textlength(text, font=f)
    d.rounded_rectangle([W / 2 - tw / 2 - 34, y - 52 * s, W / 2 + tw / 2 + 34, y + 52 * s], 30, fill=(216, 54, 47), outline=(30, 10, 10), width=6)
    d.text((W / 2, y + 2), text, font=f, fill=(255, 255, 255), anchor='mm')

class Video:
    def __init__(self, vid, fps=60):
        self.vid, self.fps = vid, fps
        vdir = os.path.join(ROOT, 'videos', vid)
        self.spec = json.load(open(os.path.join(vdir, 'spec.json'), encoding='utf-8'))
        words = json.load(open(os.path.join(vdir, 'words.json'), encoding='utf-8'))
        words = words if isinstance(words, list) else words.get('words', words)
        self.vo = os.path.join(vdir, 'vo.mp3')
        vo_dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', self.vo]).decode().strip())
        self.segs, self.ws, self.total = segment_times(self.spec, words, vo_dur, fps)
        self.R = Renderer(W, H, samples=4, smap=2048)
        self.cr = Creature(self.spec['creature'], name='cr'); self.cr.register(self.R, 'cr_')
        self.fish = self.cr.p['type'] == 'fish'
        self.cr.pose()
        lo, hi = self.cr.bounds(np.eye(4, dtype=np.float32))
        self.lo, self.hi = lo, hi
        self.Wd, self.Hd, self.Ld = hi - lo
        self.E = max(self.Ld, 2.5) / 3.5
        self.env = self.spec.get('env', 'grass')
        self.fz = (1.6 * self.Hd + 0.8) if self.fish else 0.0
        scen, self.hf = build_env(self.env, self.E, seed=abs(hash(vid)) % 1000)
        self.R.add('scen', scen)
        self.R.add('plant', eat_plant(self.env, self.E))
        for k, v in person_meshes().items(): self.R.add('p_' + k, v)
        real = float(self.cr.p.get('real_len', 3.0))
        self.k_m = self.Ld / max(real, 0.2)    # model units per metre
        self.light = env_light(self.env)
        self.warm = env_light(self.env, warm=True)
        self.name = self.spec.get('title', vid).upper()
        self.follow = next((w['start'] for w in self.ws if w['text'].lower().startswith('síguenos')), None)

    # -------- helpers --------
    def place(self, x=0.0, z=0.0, yaw=0.0, y=None):
        yy = (self.fz if self.fish else 0.0) if y is None else y
        return chain(T(x, yy, z), Ry(yaw))
    def head_pt(self, M): return self.cr.point(M, self.cr.head, self.cr.hc)
    def center(self, M):
        c = (self.lo + self.hi) / 2
        return (M @ np.array([c[0], c[1], c[2], 1.0], np.float32))[:3]

    def d_fit(self, w, h, fov=40):
        tv = math.tan(math.radians(fov / 2)); th = tv * W / H
        return max(w / 2 / th, h / 2 / tv)

    # -------- shots: return (items, cam dict, info) --------
    def shot(self, kind, t, a, b):
        T_ = b - a; u = (t - a) / max(T_, 1e-3); cr = self.cr; L, Hh, Wd = self.Ld, self.Hd, self.Wd
        fz = self.fz; items = [dict(mesh='scen', M=np.eye(4, dtype=np.float32))]
        info = {}; light = self.light
        blink = 1.0 if (t * 0.6) % 1 < 0.05 else 0.0
        idle = dict(tail=0.25 * math.sin(t * 2.2), bob=0.012 * math.sin(t * 1.6), blink=blink, t=t)
        hand = np.array([0.03 * math.sin(t * 0.9), 0.02 * math.sin(t * 1.3 + 1), 0.03 * math.cos(t * 0.7)]) * self.E
        if kind == 'walk':
            v = L * 0.16; z = v * (t - a - T_ / 2)
            ph = (t - a) * 2 * math.pi * 0.95
            if self.fish: cr.pose(tail=0.9 * math.sin(t * 6), head=(0, 0, 0.06 * math.sin(t * 3)), roll=0.04 * math.sin(t * 3), blink=blink, t=t)
            else: cr.pose(walk=ph, head=(0.04 * math.sin(2 * ph), 0, 0.07 * math.sin(ph)), tail=0.3 * math.sin(ph), trunk=0.3 + 0.2 * math.sin(ph), blink=blink, bob=0.025 * math.sin(2 * ph), t=t)
            M = self.place(0, z); c = self.center(M)
            d = self.d_fit(Wd * 1.9, Hh * 1.5) + L * 0.5
            eye = c + np.array([L * 0.45 - 0.2 * u * L, Hh * 0.25, d]) + hand
            cam = dict(cam_eye=eye, cam_target=c + np.array([0, -Hh * 0.05, 0]), fov=40)
            info['name_anchor'] = self.head_pt(M)
        elif kind == 'size':
            cr.pose(head=(0, 0, 0.35 * ease((t - a - 0.8) / 0.6)), trunk=0.4, **idle)
            M = self.place(0, 0, 0.0); c = self.center(M)
            hgt = 1.8 * self.k_m; s = hgt / 1.8
            gap = max(0.35 * L, 0.6 * s)
            px = self.hi[0] + gap + 0.3 * s
            py = (self.hf(px, 0.3 * L) if not self.fish else fz - hgt * 0.5)
            p = dict(ZERO); p.update(px=0, py=0, pz=0, yaw=-0.25, lsh=0.15, rsh=0.15)
            pM = chain(T(px, py, 0.3 * L), S(s))
            items += [dict(mesh=it['mesh'], M=chain(pM, it['M'])) for it in person_items('p_', p)]
            top = max(self.hi[1] + fz, py + hgt)
            x0, x1 = self.lo[0], px + 0.4 * s
            mid = np.array([(x0 + x1) / 2, (min(fz, py) + top) / 2, 0.2 * L])
            cap = top - min(fz, py)
            d = self.d_fit((x1 - x0) * 1.25, cap * 1.35)
            if hgt > 4 * Hh:      # tiny animal: frame the animal, the explorer's boots stand beside it
                mid = np.array([(self.lo[0] + px) / 2, fz + Hh * 0.8, 0.2 * L]); d = self.d_fit((px - self.lo[0]) * 1.6, Hh * 4)
            eye = mid + np.array([-0.15 * u * L, 0.15 * cap, d + 0.4 * u]) + hand
            cam = dict(cam_eye=eye, cam_target=mid, fov=40)
            info['you'] = (pM @ np.array([0, 1.95, 0, 1.0]))[:3]
        elif kind in ('side', 'orbit'):
            cr.pose(head=(0.05 * math.sin(t * 1.3), 0, 0.12 * math.sin(t * 0.9)), trunk=0.4 + 0.2 * math.sin(t), **idle)
            if self.fish: cr.pose(tail=0.6 * math.sin(t * 4), t=t)
            M = self.place(); c = self.center(M)
            a0, a1 = (math.radians(50), math.radians(68)) if kind == 'side' else (math.radians(-35), math.radians(80))
            ang = lerp(a0, a1, ease(u))
            d = self.d_fit(max(L, Wd) * (0.95 if self.fish else 1.15), Hh * 1.6)
            eye = c + np.array([math.sin(ang) * d, Hh * 0.35 + 0.1 * d, math.cos(ang) * d]) + hand
            cam = dict(cam_eye=eye, cam_target=c, fov=40)
        elif kind == 'body':
            cr.pose(head=(0, 0, 0.1 * math.sin(t)), trunk=0.4, **idle)
            M = self.place(); c = self.center(M)
            d = Wd * 0.5 + max(Hh * 1.5, 2.6 * self.E)
            za, zb = self.hi[2] - L * 0.25, self.lo[2] + L * 0.3
            zz = lerp(za, zb, ease(u))
            eye = np.array([d, c[1] + Hh * 0.35, zz + 0.6]) + hand
            cam = dict(cam_eye=eye, cam_target=np.array([0, c[1] + Hh * 0.1, zz - 0.4]), fov=42)
        elif kind == 'head':
            cr.pose(head=(0.06 * math.sin(t * 2), 0.06 * math.sin(t * 1.3), 0.15 * math.sin(t * 1.1)), mouth=0.2 + 0.2 * math.sin(t * 2.5),
                    trunk=0.5 + 0.3 * math.sin(t * 1.5), tail=0.25 * math.sin(t * 2.2), blink=blink, t=t)
            M = self.place(); hp = self.head_pt(M)
            hw, hl, hh = cr.p['head']; hs = max(hw, hl, hh) * 2 + cr.p['snout_len']
            d = max(hs * 2.4, 1.4 * self.E * 0.6)
            eye = hp + np.array([d * (0.45 - 0.3 * ease(u)), d * 0.18, d * (1 - 0.1 * ease(u))]) + hand * 0.4
            cam = dict(cam_eye=eye, cam_target=hp, fov=40)
        elif kind == 'tail':
            cr.pose(head=(0, 0, 0.1 * math.sin(t)), tail=0.85 * math.sin(t * 4.2), trunk=0.4, bob=0.01 * math.sin(t * 1.6), t=t)
            M = self.place()
            tp = cr.point(M, cr.tail[len(cr.tail) // 2]) if cr.tail else self.center(M)
            d = max(Wd * 1.2, Hh * 1.1, 2.6 * self.E)
            eye = tp + np.array([d * (0.75 - 0.2 * ease(u)), d * 0.3, -d * 0.9]) + hand
            cam = dict(cam_eye=eye, cam_target=tp + np.array([0, 0, 0.3 * L]), fov=42)
        elif kind == 'eat':
            chew = 0.5 + 0.5 * math.sin(t * 7)
            cr.pose(neck=0.35 * ease((t - a) / 0.6), head=(0.25 * ease((t - a) / 0.6), 0, 0), mouth=0.35 * chew, trunk=0.8, **idle)
            M = self.place(); hp = self.head_pt(M)
            py = self.hf(hp[0], hp[2] + 0.2 * L) if not self.fish else fz - Hh * 0.6
            items.append(dict(mesh='plant', M=T(hp[0], py, hp[2] + 0.15 * L)))
            c = self.center(M)
            d = self.d_fit(L * 0.9, Hh * 1.4)
            eye = c + np.array([d * 0.55, Hh * 0.2, d * 0.85]) + hand
            cam = dict(cam_eye=eye, cam_target=(c + hp) / 2, fov=40)
        elif kind == 'roar':
            k = ease((t - a) / 0.5)
            cr.pose(neck=-0.25 * k, head=(-0.3 * k, 0, 0.05 * math.sin(t * 9)), mouth=1.0 * k, tail=0.6 * math.sin(t * 5), blink=0, t=t)
            M = self.place(); c = self.center(M); hp = self.head_pt(M)
            d = self.d_fit(Wd * 1.8, Hh * 1.6) + L * 0.4
            sh = 0.03 * self.E * math.sin(t * 60) * k
            eye = c + np.array([L * 0.3, -Hh * 0.2, d]) + np.array([sh, sh, 0])
            cam = dict(cam_eye=eye, cam_target=(c + hp) / 2, fov=40)
            info['shake'] = True
        elif kind == 'sunset':
            light = self.warm
            v = L * 0.1; ph = (t - a) * 2 * math.pi * 0.8
            if self.fish: cr.pose(tail=0.7 * math.sin(t * 4), t=t)
            else: cr.pose(walk=ph, tail=0.3 * math.sin(ph), bob=0.02 * math.sin(2 * ph), t=t)
            M = self.place(0, -v * (t - a), math.pi * 0.85); c = self.center(M)
            d = self.d_fit(L * 1.6, Hh * 2.0)
            eye = c + np.array([d * 0.5, Hh * 0.1, d * 0.85]) + hand
            cam = dict(cam_eye=eye, cam_target=c + np.array([0, Hh * 0.2, 0]), fov=40)
        else:  # end
            cr.pose(head=(0.05, 0.08 * math.sin(t * 1.2), 0.1 * math.sin(t * 0.8)), mouth=0.15, trunk=0.5, **idle)
            M = self.place(0, 0, 0); c = self.center(M); hp = self.head_pt(M)
            d = self.d_fit(Wd * 1.6, Hh * 1.3) + L * 0.3
            eye = c + np.array([0.1 * L, Hh * 0.15, d * (1 - 0.12 * ease(u))]) + hand
            cam = dict(cam_eye=eye, cam_target=(c * 0.6 + hp * 0.4), fov=40)
        items += cr.items(M)
        cam['shadow_size'] = max(L, Hh) * 1.8 + 2
        cam['focus'] = self.center(M)
        cam['cam_eye'] = np.array(cam['cam_eye'], np.float32)
        if not self.fish:  # keep the camera above the ground
            gy = self.hf(float(cam['cam_eye'][0]), float(cam['cam_eye'][2])) + 0.35 * self.E
            cam['cam_eye'][1] = max(cam['cam_eye'][1], gy)
        return items, cam, info, light

    def frame(self, t):
        for i, (a, b) in enumerate(self.segs):
            if a <= t < b or i == len(self.segs) - 1: break
        seg = self.spec['segments'][i]
        items, cam, info, light = self.shot(seg['shot'], t, a, b)
        arr = self.R.render(items, **cam, **light)
        img = Image.fromarray(arr.copy())
        lab = seg.get('label') or {}
        t0 = a + 0.12
        if 'pill' in lab and not (i == 0 and lab['pill'].upper() == self.name): caption(img, lab['pill'].upper(), t, t0)
        if 'data' in lab:
            small_label(img, lab['data'][0].upper(), t, t0, y=150)
            caption(img, lab['data'][1].upper(), t, t0 + 0.05, y=265)
        if i == 0 and 'name_anchor' in info:
            tag(img, self.name, self.R.project(info['name_anchor']), t, a + 0.6, 'yellow', dy=-220)
        if 'you' in info:
            tag(img, 'TÚ', self.R.project(info['you']), t, a + 0.3, 'red', dy=-160)
        if self.follow is not None and t >= self.follow:
            red_pill(img, 'SÍGUENOS', t, self.follow)
        return img

    def ambience(self, path):
        SR = 44100; N = int(self.total * SR); rng = np.random.default_rng(1); t = np.arange(N) / SR
        from scipy.signal import butter, sosfilt
        def bp(x, a, b): return sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
        env = self.env
        if env == 'ocean':
            amb = bp(rng.standard_normal(N), 80, 600) * 0.12
            for k in range(int(self.total * 3)):
                t0 = rng.uniform(0, self.total - 0.2); n = int(SR * 0.06); tt = np.arange(n) / SR
                f = rng.uniform(500, 1400) * (1 + 3 * tt)
                s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.02); i0 = int(t0 * SR); amb[i0:i0 + n] += 0.05 * s[:N - i0]
        elif env in ('desert', 'snow', 'savanna'):
            amb = bp(rng.standard_normal(N), 200, 1200) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.12 * t)) * 0.07
        else:
            amb = bp(rng.standard_normal(N), 4000, 9000) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.3 * t)) * 0.03
            for k in range(int(self.total * 0.8)):
                t0 = rng.uniform(0, self.total - 1); n = int(SR * rng.uniform(0.08, 0.2)); tt = np.arange(n) / SR
                f = rng.uniform(2500, 4200) + 800 * np.sin(2 * np.pi * rng.uniform(8, 20) * tt)
                ch = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / tt[-1]) ** 2
                for r in range(rng.integers(1, 4)):
                    i0 = int((t0 + r * 0.25) * SR); amb[i0:i0 + n] += 0.05 * ch[:max(0, min(n, N - i0))]
        import wave
        a2 = np.clip(amb, -1, 1)
        with wave.open(path, 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a2 * 32767).astype(np.int16).tobytes())

    def render(self, out, a=0.0, b=None):
        b = self.total if b is None else b
        tmpv = out + '.video.mp4'
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(self.fps), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', tmpv], stdin=subprocess.PIPE)
        t0 = time.time(); n = round((b - a) * self.fps)
        for f in range(n):
            p.stdin.write(self.frame(a + f / self.fps).tobytes())
            if f % 300 == 0: print(f'[{self.vid}] frame {f}/{n} {time.time() - t0:.0f}s', flush=True)
        p.stdin.close(); p.wait()
        return tmpv

    def mux(self, video, out):
        amb = out + '.amb.wav'; self.ambience(amb)
        music = os.path.join(ROOT, 'assets', 'music.mp3'); tot = self.total
        fc = (f'[1:a]apad,atrim=0:{tot:.3f}[vo];[2:a]atrim=0:{tot:.3f},volume=0.12,afade=t=out:st={tot - 1.7:.3f}:d=1.7[mu];'
              f'[3:a]atrim=0:{tot:.3f},volume=0.9[am];[vo][mu][am]amix=inputs=3:normalize=0,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.0[aout]')
        tmp = out + '.tmp.mp4'
        subprocess.check_call(['ffmpeg', '-v', 'error', '-y', '-i', video, '-i', self.vo, '-stream_loop', '-1', '-i', music, '-i', amb,
                               '-filter_complex', fc, '-map', '0:v', '-map', '[aout]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                               '-ar', '44100', '-movflags', '+faststart', '-t', f'{tot:.3f}', tmp])
        os.replace(tmp, out)
        for f in (amb, video):
            try: os.remove(f)
            except OSError: pass

def main():
    vid = sys.argv[1]
    fps = int(sys.argv[sys.argv.index('--fps') + 1]) if '--fps' in sys.argv else 60
    v = Video(vid, fps)
    os.makedirs(os.path.join(ROOT, 'out'), exist_ok=True)
    if '--test' in sys.argv:
        ims = []
        for (a, b) in v.segs:
            ims.append(v.frame((a + b) / 2).resize((270, 480)))
        sh = Image.new('RGB', (270 * min(6, len(ims)), 480 * ((len(ims) + 5) // 6)))
        for k, im in enumerate(ims): sh.paste(im, ((k % 6) * 270, (k // 6) * 480))
        sh.save(os.path.join(ROOT, 'out', f'{vid}-lp-test.jpg'), quality=88)
        print('test sheet written'); return
    out = os.path.join(ROOT, 'out', f'{vid}-lp.mp4')
    video = v.render(out)
    v.mux(video, out)
    print(f'[{vid}] wrote {out} ({v.total:.1f}s)', flush=True)

if __name__ == '__main__':
    main()
