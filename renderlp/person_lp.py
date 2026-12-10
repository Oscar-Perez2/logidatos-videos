import math
import numpy as np
from engine import *

# ---------------- person rig ----------------
SKIN = hexc('#dcb38c'); SKIN_D = hexc('#c99c74')
def person_meshes(shirt='#2fb3a5', pants='#3f63a8', cap='#d8362f', pack='#3557a8', hair='#3a2a1e'):
    sh, pa, cp, pk = hexc(shirt), hexc(pants), hexc(cap), hexc(pack)
    m = {}
    m['pelvis'] = box(0.36, 0.2, 0.22, pa)
    m['thigh'] = cyl(0.085, 0.075, 0.46, 7, pa, y0=-0.46)
    m['shin'] = merge(cyl(0.07, 0.065, 0.42, 7, pa, y0=-0.42), xform(box(0.12, 0.08, 0.26, hexc('#5d5d5d')), T(0, -0.44, 0.05)), xform(box(0.13, 0.03, 0.27, hexc('#efefef')), T(0, -0.475, 0.05)))
    m['torso'] = merge(xform(box(0.42, 0.56, 0.24, sh), T(0, 0.28, 0)),
                       xform(box(0.05, 0.5, 0.03, hexc('#26304a')), T(0.12, 0.3, 0.125)), xform(box(0.05, 0.5, 0.03, hexc('#26304a')), T(-0.12, 0.3, 0.125)))
    m['pack'] = merge(xform(box(0.36, 0.46, 0.2, pk), T(0, 0.3, -0.22)), xform(box(0.3, 0.14, 0.06, pk * 0.85), T(0, 0.18, -0.34)))
    m['head'] = merge(xform(cyl(0.065, 0.065, 0.1, 6, SKIN_D), T(0, 0, 0)), xform(icosphere(0.155, SKIN, sub=2, sy=1.1), T(0, 0.21, 0.0)),
                      xform(box(0.03, 0.035, 0.01, hexc('#2a2420')), T(0.055, 0.23, 0.148)), xform(box(0.03, 0.035, 0.01, hexc('#2a2420')), T(-0.055, 0.23, 0.148)),
                      xform(box(0.05, 0.01, 0.01, hexc('#3a2a1e')), T(0.055, 0.27, 0.145)), xform(box(0.05, 0.01, 0.01, hexc('#3a2a1e')), T(-0.055, 0.27, 0.145)),
                      xform(box(0.04, 0.012, 0.01, hexc('#9a5a4a')), T(0, 0.135, 0.15)), xform(box(0.03, 0.05, 0.04, SKIN_D), T(0, 0.185, 0.157)),
                      xform(box(0.03, 0.06, 0.05, SKIN), T(0.155, 0.21, 0)), xform(box(0.03, 0.06, 0.05, SKIN), T(-0.155, 0.21, 0)))
    m['cap'] = merge(xform(icosphere(0.165, cp, sub=2, sy=0.62), T(0, 0.31, -0.005)), xform(box(0.22, 0.02, 0.15, cp * 0.9), T(0, 0.3, 0.17)))
    m['uarm'] = merge(cyl(0.072, 0.067, 0.15, 7, sh, y0=-0.15), cyl(0.052, 0.048, 0.31, 6, SKIN, y0=-0.31))
    m['farm'] = cyl(0.046, 0.04, 0.26, 6, SKIN, y0=-0.26)
    m['hand'] = xform(box(0.07, 0.1, 0.04, SKIN), T(0, -0.05, 0))
    return m

ZERO = dict(px=0, py=0, pz=0, yaw=0, bob=0, hipy=0.98, spine=0, twist=0, npitch=0, nyaw=0, nroll=0,
            lsh=0, lab=0.08, lel=0, rsh=0, rab=0.08, rel=0, lwr=0, rwr=0, lhip=0, lkn=0, rhip=0, rkn=0, ltw=0, rtw=0)

def walk_pose(t, speed=1.0, amp=1.0):
    ph = t * 2 * math.pi * 0.95 * speed
    s = math.sin(ph)
    p = dict(ZERO)
    p.update(lhip=-0.45 * s * amp, rhip=0.45 * s * amp, lkn=0.5 * max(0, math.sin(ph + 1.2)) * amp, rkn=0.5 * max(0, -math.sin(ph + 1.2)) * amp,
             lsh=0.4 * s * amp, rsh=-0.4 * s * amp, lel=-0.25, rel=-0.25, bob=0.03 * abs(math.cos(ph)) * amp, twist=0.06 * s * amp)
    return p

def person_items(prefix, p, ghost=0.0, tint=None, hide_pack=False):
    root = chain(T(p['px'], p['py'], p['pz']), Ry(p['yaw']))
    Mp = chain(root, T(0, p['hipy'] + p['bob'], 0), Ry(p.get('twist', 0) * 0.5))
    Mt = chain(Mp, T(0, 0.08, 0), Rx(p['spine']), Ry(p.get('twist', 0)))
    Mh = chain(Mt, T(0, 0.55, 0), Rx(p['npitch']), Ry(p['nyaw']), Rz(p['nroll']))
    items = []
    def add(mesh, M): items.append(dict(mesh=prefix + mesh, M=M, ghost=ghost, **({'tint': tint} if tint else {})))
    add('pelvis', Mp); add('torso', Mt)
    if not hide_pack: add('pack', Mt)
    add('head', Mh); add('cap', Mh)
    for side, sh, ab, el, wr in ((1, 'lsh', 'lab', 'lel', 'lwr'), (-1, 'rsh', 'rab', 'rel', 'rwr')):
        Mu = chain(Mt, T(side * 0.27, 0.5, 0), Rz(side * p[ab]), Rx(-p[sh]))
        Mf = chain(Mu, T(0, -0.3, 0), Rx(p[el]))
        Mhd = chain(Mf, T(0, -0.26, 0), Rx(p[wr]))
        add('uarm', Mu); add('farm', Mf); add('hand', Mhd)
        p['_hand_' + ('l' if side > 0 else 'r')] = (Mhd @ np.array([0, -0.06, 0, 1.0]))[:3]
    for side, hp, kn in ((1, 'lhip', 'lkn'), (-1, 'rhip', 'rkn')):
        Mth = chain(Mp, T(side * 0.1, -0.03, 0), Rx(p[hp]))
        Msh = chain(Mth, T(0, -0.46, 0), Rx(p[kn]))
        add('thigh', Mth); add('shin', Msh)
    p['_head'] = (Mh @ np.array([0, 0.22, 0, 1.0]))[:3]
    p['_neck'] = (Mt @ np.array([0, 0.5, 0, 1.0]))[:3]
    p['_chest'] = (Mt @ np.array([0.08, 0.38, 0.12, 1.0]))[:3]
    p['_uarm_l'] = (chain(Mt, T(0.27, 0.5, 0), Rz(p['lab']), Rx(-p['lsh'])) @ np.array([0, -0.25, 0, 1.0]))[:3]
    return items

