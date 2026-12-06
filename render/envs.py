"""Environments: grass, savanna, snow, forest, jungle, desert, swamp, coast, river, ocean (+ sunset lighting)."""
import math, random
import bpy
from lib import *

FISH_Z = 1.8  # swimming height above the sea floor

KINDS = {
    #          ground colour,          variation,           sky,        clump colour,        trees,     n_trees
    "grass":   ((0.30, 0.52, 0.10), (0.62, 0.56, 0.20), "day",      (0.62, 0.60, 0.18), "round",    26),
    "savanna": ((0.62, 0.50, 0.22), (0.70, 0.58, 0.30), "day",      (0.75, 0.62, 0.28), "acacia",   16),
    "snow":    ((0.90, 0.94, 1.00), (0.80, 0.86, 0.95), "overcast", None,               "snowpine", 40),
    "forest":  ((0.20, 0.38, 0.10), (0.35, 0.42, 0.15), "day",      (0.30, 0.5, 0.12),  "pine",     45),
    "jungle":  ((0.12, 0.30, 0.06), (0.25, 0.38, 0.10), "jungle",   (0.15, 0.45, 0.1),  "jungle",   60),
    "desert":  ((0.80, 0.62, 0.38), (0.88, 0.72, 0.48), "day",      (0.55, 0.5, 0.25),  "none",     0),
    "swamp":   ((0.22, 0.28, 0.10), (0.30, 0.32, 0.14), "overcast", (0.35, 0.45, 0.15), "round",    20),
    "coast":   ((0.82, 0.74, 0.55), (0.88, 0.8, 0.62),  "day",      None,               "none",     0),
    "river":   ((0.30, 0.52, 0.10), (0.50, 0.55, 0.20), "day",      (0.45, 0.6, 0.18),  "round",    22),
    "ocean":   ((0.72, 0.66, 0.48), (0.6, 0.55, 0.4),   "ocean",    None,               "none",     0),
}


def coll(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


def hide(c):
    bpy.context.view_layer.layer_collection.children[c.name].exclude = True


def inst(col, loc, s, rz=0.0):
    o = bpy.data.objects.new("I", None)
    o.instance_type = 'COLLECTION'; o.instance_collection = col
    bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.scale = (s, s, s); o.rotation_euler = (0, 0, rz)
    return o


def tree_collection(kind, M):
    c = coll("Tree_" + kind)
    if kind == "round":
        cylinder("TT", (0, 0, 1.2), 0.25, 2.4, M['bark'], coll=c, verts=10)
        for k, (x, y, z, s) in enumerate([(0, 0, 3.1, 1.6), (0.8, 0.3, 2.7, 1.1), (-0.7, -0.2, 2.8, 1.2)]):
            sphere(f"TL{k}", (x, y, z), (s, s, s * 0.8), M['leaf'], coll=c, seg=16, rings=8)
    elif kind == "acacia":
        cylinder("TT", (0, 0, 1.6), 0.2, 3.2, M['bark'], coll=c, verts=10)
        sphere("TL", (0, 0, 3.5), (2.6, 2.6, 0.55), M['leaf'], coll=c, seg=20, rings=8)
    elif kind in ("pine", "snowpine"):
        cylinder("TT", (0, 0, 0.6), 0.28, 1.2, M['bark'], coll=c, verts=10)
        for i, (z, r, d) in enumerate([(1.0, 2.6, 2.8), (2.3, 2.1, 2.5), (3.5, 1.6, 2.2), (4.6, 1.05, 1.9)]):
            cone(f"PT{i}", (0, 0, z + d / 2), r, d, M['pine'], coll=c, verts=16)
            if kind == "snowpine":
                cone(f"PS{i}", (0, 0, z + d / 2 + d * 0.22), r * 0.72, d * 0.62, M['snow'], coll=c, verts=16)
    elif kind == "jungle":
        cylinder("TT", (0, 0, 2.5), 0.35, 5.0, M['bark'], coll=c, verts=10)
        for k, (x, y, z, s) in enumerate([(0, 0, 5.6, 2.4), (1.3, 0.5, 4.8, 1.6), (-1.2, -0.4, 5.0, 1.7), (0.2, 1.2, 5.2, 1.5)]):
            sphere(f"TL{k}", (x, y, z), (s, s, s * 0.7), M['leaf'], coll=c, seg=16, rings=8)
    hide(c)
    return c


def build(kind, M, rng, sunset=False, cams=()):
    """Builds the environment. cams: list of (x, y) camera positions kept clear of trees and clumps."""
    gcol, gvar, sky, clump_col, trees, ntrees = KINDS[kind]
    world("sunset" if sunset and kind != "ocean" else sky)
    if kind == "ocean":
        sun((20, 0, 10), energy=2.6, color=(0.75, 0.9, 1.0), angle=0.2)
    elif sunset:
        sun((84, 0, 190), energy=2.4, color=(1.0, 0.58, 0.3), angle=0.05)
        sun((60, 0, -20), energy=1.4, color=(1.0, 0.7, 0.5))
    else:
        sun((50, 0, 30), energy=3.3 if kind != "snow" else 2.8, color=(1.0, 0.95, 0.86))
    gm = principled("Ground", gcol, rough=0.9, var=gvar, var_scale=0.18, bump_scale=25, bump_str=0.15)
    bpy.ops.mesh.primitive_plane_add(size=400 if kind != "ocean" else 160)
    g = bpy.context.active_object; g.data.materials.append(gm)

    def clear(x, y, r):
        return all((x - cx) ** 2 + (y - cy) ** 2 > r * r for cx, cy in cams) and x * x + y * y > 6

    # trees
    if trees != "none":
        tc = tree_collection(trees, M)
        n = 0; tries = 0
        while n < ntrees and tries < 5000:
            tries += 1
            a = rng.uniform(0, 6.28); r = rng.uniform(13, 60)
            x, y = math.cos(a) * r, math.sin(a) * r
            if not clear(x, y, 7):
                continue
            inst(tc, (x, y, 0), rng.uniform(0.9, 1.7) * (1.4 if trees in ("pine", "snowpine") else 1.0), rng.uniform(0, 6.3)); n += 1
    # grass clumps / reeds / seaweed
    if clump_col:
        cm = principled("Clump", clump_col, rough=0.8, var=tuple(c * 0.7 for c in clump_col), var_scale=4)
        gc = coll("Clump")
        tall = kind in ("swamp", "jungle")
        for i in range(7):
            a = i / 7 * 6.28
            b = cone(f"GB{i}", (math.cos(a) * 0.1, math.sin(a) * 0.1, 0.3 * (2 if tall else 1)), 0.05, 0.6 * (2 if tall else 1),
                     cm, coll=gc, verts=5)
            b.rotation_euler = (math.cos(a) * 0.35, math.sin(a) * 0.35, 0)
        hide(gc)
        n = 0; tries = 0
        while n < 500 and tries < 8000:
            tries += 1
            x, y = rng.uniform(-25, 25), rng.uniform(-25, 40)
            if not clear(x, y, 2.2):
                continue
            inst(gc, (x, y, 0), rng.uniform(0.7, 1.5), rng.uniform(0, 6.3)); n += 1
    # snow mounds
    if kind == "snow":
        for i in range(25):
            a = rng.uniform(0, 6.28); r = rng.uniform(9, 30); s = rng.uniform(0.6, 1.8)
            x, y = math.cos(a) * r, math.sin(a) * r
            if clear(x, y, 4):
                sphere(f"Mound{i}", (x, y, -0.15 * s), (s * 1.4, s, s * 0.55), M['snow'], seg=16, rings=8)
    # rocks
    rk = M['rock']
    for i in range(10 if kind in ("desert", "coast", "ocean") else 5):
        x, y = rng.uniform(-14, 14), rng.uniform(-14, 20)
        if not clear(x, y, 3) or x * x + y * y < 16:
            continue
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=rng.uniform(0.3, 1.1), location=(x, y, 0))
        r = bpy.context.active_object; r.scale = (1.3, 1, 0.6); r.data.materials.append(rk)
    # water bodies
    if kind in ("swamp", "river", "coast"):
        wm = principled("Water", (0.03, 0.12, 0.16) if kind != "swamp" else (0.06, 0.08, 0.05), rough=0.06,
                        bump_scale=2, bump_str=0.15)
        if kind == "coast":
            bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 210, 0.03))
        elif kind == "river":
            bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 14, 0.03)); bpy.context.active_object.scale = (200, 9, 1)
        else:
            for i in range(6):
                x, y = rng.uniform(-20, 20), rng.uniform(8, 35)
                bpy.ops.mesh.primitive_circle_add(vertices=24, radius=rng.uniform(3, 7), fill_type='NGON', location=(x, y, 0.03))
                bpy.context.active_object.data.materials.append(wm)
        if kind != "swamp":
            bpy.context.active_object.data.materials.append(wm)
    # far hills (land)
    if kind not in ("ocean",):
        hm = principled("Hill", tuple(c * 0.85 for c in gcol) if kind != "snow" else (0.85, 0.88, 0.95), rough=0.9)
        for i in range(10):
            a = rng.uniform(0, 6.28)
            sphere(f"Hill{i}", (math.cos(a) * 110, math.sin(a) * 110, -6), (rng.uniform(25, 45), 25, rng.uniform(12, 20)), hm,
                   seg=16, rings=8, subsurf=0)
    else:
        # seaweed + coral
        sw = principled("Seaweed", (0.1, 0.45, 0.15), rough=0.6)
        co = [principled("Coral1", (0.95, 0.45, 0.35), rough=0.6), principled("Coral2", (0.95, 0.75, 0.3), rough=0.6),
              principled("Coral3", (0.7, 0.35, 0.75), rough=0.6)]
        for i in range(70):
            x, y = rng.uniform(-22, 22), rng.uniform(-15, 40)
            if not clear(x, y, 2.5):
                continue
            if rng.random() < 0.55:
                h = rng.uniform(1.2, 4.0)
                cone(f"Kelp{i}", (x, y, h / 2), 0.15, h, sw, verts=6, rot=(rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), 0))
            else:
                s = rng.uniform(0.3, 0.9)
                sphere(f"Coral{i}", (x, y, s * 0.4), (s, s, s * 0.8), co[i % 3], seg=12, rings=6)


def car(M, loc, k=1.0, rz=0.0):
    root = empty("Car", loc, rot=(0, 0, rz), scale=(k, k, k))
    box("CarBody", (0, 0, 0.75), (1.65, 3.9, 0.75), M['car'], root, bevel=0.15)
    box("CarCab", (0, 0.25, 1.38), (1.45, 2.0, 0.7), M['car'], root, bevel=0.15)
    box("CarWin", (0, 0.25, 1.4), (1.5, 1.8, 0.5), M['glass'], root, bevel=0.15)
    for x in (-0.82, 0.82):
        for y in (-1.25, 1.25):
            cylinder("Wheel", (x, y, 0.36), 0.36, 0.28, M['tire'], root, verts=20, rot=(0, math.pi / 2, 0))
            cylinder("Hub", (x * 1.1, y, 0.36), 0.18, 0.06, M['hub'], root, verts=12, rot=(0, math.pi / 2, 0))
    for x in (-0.55, 0.55):
        sphere("Lamp", (x, -1.95, 0.85), (0.16, 0.05, 0.12), M['lamp'], root, seg=10, rings=5, subsurf=0)
    return root


def base_materials():
    return {
        'bark': principled("Bark", (0.2, 0.12, 0.07), rough=0.9),
        'leaf': principled("Leaf", (0.12, 0.32, 0.08), rough=0.8, sheen=0.4, var=(0.08, 0.22, 0.05), var_scale=3),
        'pine': principled("Pine", (0.03, 0.16, 0.07), rough=0.8, var=(0.02, 0.1, 0.05), var_scale=3),
        'snow': principled("Snow", (0.9, 0.94, 1.0), rough=0.5),
        'rock': principled("Rock", (0.4, 0.38, 0.36), rough=0.8, bump_scale=6, bump_str=0.3),
        'grass': principled("Grass", (0.62, 0.6, 0.18), rough=0.8, var=(0.3, 0.45, 0.1), var_scale=4),
        'car': principled("Car", (0.8, 0.1, 0.08), rough=0.25, coat=1.0),
        'glass': principled("Glass", (0.25, 0.45, 0.6), rough=0.1),
        'tire': principled("Tire", (0.03, 0.03, 0.03), rough=0.7),
        'hub': principled("Hub", (0.75, 0.75, 0.78), rough=0.25),
        'lamp': principled("Lamp", (1, 0.95, 0.8), emission=(1, 0.95, 0.8), estr=2),
    }
