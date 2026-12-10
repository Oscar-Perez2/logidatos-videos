"""Tiny low-poly 3D renderer (moderngl on llvmpipe): flat shading, sun + sky light, shadow map, fog, MSAA."""
import math
import numpy as np
import moderngl

# ---------------- math ----------------
def perspective(fovy, aspect, near, far):
    f = 1 / math.tan(math.radians(fovy) / 2)
    m = np.zeros((4, 4), np.float32)
    m[0, 0] = f / aspect; m[1, 1] = f; m[2, 2] = (far + near) / (near - far); m[2, 3] = 2 * far * near / (near - far); m[3, 2] = -1
    return m
def ortho(l, r, b, t, n, f):
    m = np.eye(4, dtype=np.float32)
    m[0, 0] = 2 / (r - l); m[1, 1] = 2 / (t - b); m[2, 2] = -2 / (f - n)
    m[0, 3] = -(r + l) / (r - l); m[1, 3] = -(t + b) / (t - b); m[2, 3] = -(f + n) / (f - n)
    return m
def look_at(eye, target, up=(0, 1, 0)):
    eye = np.array(eye, np.float32); target = np.array(target, np.float32); up = np.array(up, np.float32)
    f = target - eye; f /= np.linalg.norm(f)
    s = np.cross(f, up); s /= np.linalg.norm(s)
    u = np.cross(s, f)
    m = np.eye(4, dtype=np.float32)
    m[0, :3] = s; m[1, :3] = u; m[2, :3] = -f
    m[0, 3] = -s @ eye; m[1, 3] = -u @ eye; m[2, 3] = f @ eye
    return m
def T(x, y, z):
    m = np.eye(4, dtype=np.float32); m[:3, 3] = (x, y, z); return m
def S(x, y=None, z=None):
    if y is None: y = z = x
    return np.diag([x, y, z, 1]).astype(np.float32)
def Rx(a):
    c, s = math.cos(a), math.sin(a); m = np.eye(4, dtype=np.float32); m[1, 1] = c; m[1, 2] = -s; m[2, 1] = s; m[2, 2] = c; return m
def Ry(a):
    c, s = math.cos(a), math.sin(a); m = np.eye(4, dtype=np.float32); m[0, 0] = c; m[0, 2] = s; m[2, 0] = -s; m[2, 2] = c; return m
def Rz(a):
    c, s = math.cos(a), math.sin(a); m = np.eye(4, dtype=np.float32); m[0, 0] = c; m[0, 1] = -s; m[1, 0] = s; m[1, 1] = c; return m
def chain(*ms):
    r = np.eye(4, dtype=np.float32)
    for m in ms: r = r @ m
    return r

# ---------------- geometry (flat shaded triangle soups) ----------------
def hexc(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)

def soup(verts, faces, col, jitter=0.0, rng=None):
    v = np.asarray(verts, np.float32); f = np.asarray(faces, np.int32)
    tri = v[f]  # (F,3,3)
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)
    col = np.asarray(col, np.float32)
    if col.ndim == 1: col = np.tile(col, (len(f), 1))
    if jitter and rng is not None:
        col = np.clip(col * (1 + rng.uniform(-jitter, jitter, (len(f), 1))), 0, 1).astype(np.float32)
    pos = tri.reshape(-1, 3)
    nrm = np.repeat(n, 3, axis=0)
    cl = np.repeat(col, 3, axis=0)
    return [pos, nrm, cl]

def merge(*parts):
    return [np.concatenate([p[i] for p in parts]).astype(np.float32) for i in range(3)]

def xform(part, m):
    pos = part[0] @ m[:3, :3].T + m[:3, 3]
    nm = np.linalg.inv(m[:3, :3]).T
    nrm = part[1] @ nm.T; nrm /= (np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-9)
    return [pos.astype(np.float32), nrm.astype(np.float32), part[2]]

def box(w, h, d, col, cy=0.0, jitter=0.0, rng=None):
    x, y, z = w / 2, h / 2, d / 2
    v = [(-x, -y + cy, -z), (x, -y + cy, -z), (x, y + cy, -z), (-x, y + cy, -z), (-x, -y + cy, z), (x, -y + cy, z), (x, y + cy, z), (-x, y + cy, z)]
    f = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (3, 7, 6), (3, 6, 2), (0, 4, 7), (0, 7, 3), (1, 2, 6), (1, 6, 5)]
    return soup(v, f, col, jitter, rng)

def cyl(r0, r1, h, seg, col, y0=0.0, caps=True, jitter=0.0, rng=None):
    v = []; f = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        v.append((r0 * math.cos(a), y0, r0 * math.sin(a))); v.append((r1 * math.cos(a), y0 + h, r1 * math.sin(a)))
    for i in range(seg):
        a, b = 2 * i, 2 * ((i + 1) % seg)
        f += [(a, a + 1, b + 1), (a, b + 1, b)]
    if caps:
        c0 = len(v); v.append((0, y0, 0)); c1 = len(v); v.append((0, y0 + h, 0))
        for i in range(seg):
            a, b = 2 * i, 2 * ((i + 1) % seg)
            f += [(c0, b, a), (c1, a + 1, b + 1)]
    return soup(v, f, col, jitter, rng)

_ICO = None
def icosphere(r, col, sub=1, jitter=0.0, rng=None, noise=0.0, sy=1.0):
    global _ICO
    t = (1 + 5 ** 0.5) / 2
    v = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
         (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    v = [np.array(p, float) / np.linalg.norm(p) for p in v]
    for _ in range(sub):
        cache = {}; nf = []
        def mid(a, b):
            k = (min(a, b), max(a, b))
            if k not in cache:
                m = (v[a] + v[b]) / 2; v.append(m / np.linalg.norm(m)); cache[k] = len(v) - 1
            return cache[k]
        for a, b, c in f:
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
            nf += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        f = nf
    vv = []
    for p in v:
        k = 1 + (rng.uniform(-noise, noise) if (noise and rng is not None) else 0)
        vv.append((p[0] * r * k, p[1] * r * k * sy, p[2] * r * k))
    return soup(vv, f, col, jitter, rng)

def tube(path, radii, cols, seg=8):
    """path: (N,3) points, radii: (N,), cols: (N,3) ring colors."""
    P = np.asarray(path, np.float32); N = len(P)
    tang = np.gradient(P, axis=0); tang /= (np.linalg.norm(tang, axis=1, keepdims=True) + 1e-9)
    up = np.array([0, 1, 0], np.float32)
    v = []; f = []; fc = []
    prev_n = None
    for i in range(N):
        tt = tang[i]
        nn = np.cross(tt, up)
        if np.linalg.norm(nn) < 1e-4: nn = np.cross(tt, [1, 0, 0])
        nn /= np.linalg.norm(nn); bb = np.cross(nn, tt)
        for k in range(seg):
            a = 2 * math.pi * k / seg
            v.append(P[i] + radii[i] * (math.cos(a) * nn + math.sin(a) * bb))
    for i in range(N - 1):
        for k in range(seg):
            a = i * seg + k; b = i * seg + (k + 1) % seg; c = a + seg; d = b + seg
            f += [(a, c, d), (a, d, b)]; fc += [cols[i], cols[i]]
    # caps
    for end, sign in ((0, -1), (N - 1, 1)):
        ci = len(v); v.append(P[end])
        for k in range(seg):
            a = end * seg + k; b = end * seg + (k + 1) % seg
            f.append((ci, b, a) if sign < 0 else (ci, a, b)); fc.append(cols[end])
    return soup(v, f, np.array(fc, np.float32))

# ---------------- renderer ----------------
VS = """
#version 330
uniform mat4 M; uniform mat3 NM; uniform mat4 VP; uniform mat4 LVP;
in vec3 in_pos; in vec3 in_nrm; in vec3 in_col;
out vec3 v_col; out vec3 v_nrm; out vec3 v_wpos; out vec4 v_lpos;
void main(){ vec4 w = M*vec4(in_pos,1.0); v_wpos=w.xyz; v_nrm=normalize(NM*in_nrm); v_col=in_col; v_lpos=LVP*w; gl_Position=VP*w; }
"""
FS = """
#version 330
uniform vec3 sun_dir; uniform vec3 sun_col; uniform vec3 sky_col; uniform vec3 gnd_col;
uniform sampler2DShadow smap; uniform vec3 cam_pos; uniform vec3 fog_col; uniform float fog_near; uniform float fog_far;
uniform vec4 tint; uniform float ghost; uniform float emissive;
in vec3 v_col; in vec3 v_nrm; in vec3 v_wpos; in vec4 v_lpos;
out vec4 f_col;
void main(){
  vec3 n = normalize(v_nrm); if(!gl_FrontFacing) n = -n;
  vec3 lp = v_lpos.xyz / v_lpos.w * 0.5 + 0.5;
  float sh = 0.0; float texel = 1.0/2048.0;
  for(int i=-1;i<=1;i++) for(int j=-1;j<=1;j++){
    sh += texture(smap, vec3(lp.xy + vec2(i,j)*texel*1.5, lp.z - 0.0015));
  }
  sh /= 9.0;
  if(lp.x<0.0||lp.x>1.0||lp.y<0.0||lp.y>1.0) sh = 1.0;
  float diff = max(dot(n, -sun_dir), 0.0);
  vec3 amb = mix(gnd_col, sky_col, n.y*0.5+0.5);
  vec3 base = mix(v_col, tint.rgb, tint.a);
  vec3 c = base * (amb + sun_col*diff*sh);
  c = mix(c, base, emissive);
  float d = length(v_wpos - cam_pos);
  float fg = clamp((d - fog_near)/(fog_far - fog_near), 0.0, 1.0);
  c = mix(c, fog_col, fg*0.85);
  if (ghost > 0.0) { float l = 0.55 + 0.45*diff; f_col = vec4(vec3(1.0,0.22,0.2)*l, ghost); return; }
  f_col = vec4(c, 1.0);
}
"""
SVS = """
#version 330
uniform mat4 M; uniform mat4 LVP;
in vec3 in_pos;
void main(){ gl_Position = LVP*M*vec4(in_pos,1.0); }
"""
SFS = """
#version 330
void main(){}
"""

class Renderer:
    def __init__(self, W, H, samples=4, smap=2048):
        self.W, self.H = W, H
        self.ctx = moderngl.create_standalone_context(backend='egl')
        ctx = self.ctx
        self.prog = ctx.program(vertex_shader=VS, fragment_shader=FS)
        self.sprog = ctx.program(vertex_shader=SVS, fragment_shader=SFS)
        self.shadow_tex = ctx.depth_texture((smap, smap))
        self.shadow_tex.compare_func = '<='
        self.shadow_tex.repeat_x = False; self.shadow_tex.repeat_y = False
        self.shadow_fbo = ctx.framebuffer(depth_attachment=self.shadow_tex)
        self.msaa = ctx.framebuffer(color_attachments=[ctx.renderbuffer((W, H), 4, samples=samples)],
                                    depth_attachment=ctx.depth_renderbuffer((W, H), samples=samples))
        self.out = ctx.framebuffer(color_attachments=[ctx.renderbuffer((W, H), 4)])
        self.meshes = {}
        self.smap = smap

    def add(self, name, part):
        pos, nrm, col = part
        data = np.hstack([pos, nrm, col]).astype('f4')
        vbo = self.ctx.buffer(data.tobytes())
        vao = self.ctx.vertex_array(self.prog, [(vbo, '3f 3f 3f', 'in_pos', 'in_nrm', 'in_col')])
        svao = self.ctx.vertex_array(self.sprog, [(vbo, '3f 12x 12x', 'in_pos')])
        self.meshes[name] = (vao, svao, vbo)

    def render(self, items, cam_eye, cam_target, fov=40, sun_dir=(-0.45, -0.8, -0.35), focus=None, shadow_size=14.0,
               sky=(0.78, 0.86, 0.82), fog=(0.66, 0.78, 0.70), fog_near=12.0, fog_far=60.0, sun_col=(1.0, 0.93, 0.8),
               sky_col=(0.62, 0.70, 0.66), gnd_col=(0.36, 0.38, 0.26), roll=0.0):
        ctx = self.ctx
        sd = np.array(sun_dir, np.float32); sd /= np.linalg.norm(sd)
        focus = np.array(focus if focus is not None else cam_target, np.float32)
        L = look_at(focus - sd * 30, focus, (0, 1, 0) if abs(sd[1]) < 0.99 else (0, 0, 1))
        LP = ortho(-shadow_size, shadow_size, -shadow_size, shadow_size, 1, 70)
        LVP = (LP @ L)
        # shadow pass
        self.shadow_fbo.use(); self.shadow_fbo.clear(depth=1.0)
        ctx.enable(moderngl.DEPTH_TEST); ctx.disable(moderngl.CULL_FACE); ctx.disable(moderngl.BLEND)
        self.sprog['LVP'].write(LVP.T.tobytes())
        for it in items:
            if it.get('ghost', 0) > 0 or it.get('noshadow'): continue
            self.sprog['M'].write(it['M'].T.astype('f4').tobytes())
            self.meshes[it['mesh']][1].render()
        # main pass
        self.msaa.use(); self.msaa.clear(*sky, 1.0)
        V = look_at(cam_eye, cam_target)
        if roll: V = Rz(roll) @ V
        P = perspective(fov, self.W / self.H, 0.1, 200)
        VP = P @ V
        pr = self.prog
        pr['VP'].write(VP.T.tobytes()); pr['LVP'].write(LVP.T.tobytes())
        pr['sun_dir'].value = tuple(sd); pr['sun_col'].value = sun_col; pr['sky_col'].value = sky_col; pr['gnd_col'].value = gnd_col
        pr['cam_pos'].value = tuple(cam_eye); pr['fog_col'].value = fog; pr['fog_near'].value = fog_near; pr['fog_far'].value = fog_far
        self.shadow_tex.use(location=0); pr['smap'].value = 0
        ghosts = []
        for it in items:
            if it.get('ghost', 0) > 0: ghosts.append(it); continue
            self._draw(it)
        if ghosts:
            ctx.enable(moderngl.BLEND); ctx.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA
            ctx.depth_mask = False
            for it in ghosts: self._draw(it)
            ctx.depth_mask = True; ctx.disable(moderngl.BLEND)
        ctx.copy_framebuffer(self.out, self.msaa)
        data = self.out.read(components=3)
        img = np.frombuffer(data, np.uint8).reshape(self.H, self.W, 3)[::-1]
        self.VP = VP
        return img

    def _draw(self, it):
        pr = self.prog; M = it['M'].astype('f4')
        pr['M'].write(M.T.tobytes())
        NM = np.linalg.inv(M[:3, :3]).T.astype('f4')
        pr['NM'].write(NM.T.tobytes())
        pr['tint'].value = tuple(it.get('tint', (0, 0, 0, 0)))
        pr['ghost'].value = float(it.get('ghost', 0))
        pr['emissive'].value = float(it.get('emissive', 0))
        self.meshes[it['mesh']][0].render()

    def project(self, p):
        v = self.VP @ np.array([p[0], p[1], p[2], 1.0], np.float32)
        if v[3] <= 0: return None
        x = (v[0] / v[3] * 0.5 + 0.5) * self.W; y = (1 - (v[1] / v[3] * 0.5 + 0.5)) * self.H
        return (x, y)
