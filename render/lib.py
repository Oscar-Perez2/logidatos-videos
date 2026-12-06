"""Shared Blender helpers: primitives, materials, lights, camera, render settings."""
import bpy, bmesh, math

FPS = 60
RES = (540, 960)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def lerp(a, b, x):
    return tuple(p + (q - p) * x for p, q in zip(a, b))


def blink_at(t, times, dur=0.16):
    for b in times:
        if b <= t < b + dur:
            return math.sin((t - b) / dur * math.pi)
    return 0.0


def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0), scale=(1, 1, 1)):
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler, o.scale = loc, rot, scale
    if parent:
        o.parent = parent
    return o


def to_coll(o, coll):
    if coll is None:
        return
    for c in o.users_collection:
        c.objects.unlink(o)
    coll.objects.link(o)


def _finish(o, name, loc, mat, parent, subsurf, coll, smooth=True):
    o.name = name
    o.location = loc
    if smooth:
        bpy.ops.object.shade_smooth()
    if subsurf:
        m = o.modifiers.new("S", 'SUBSURF'); m.levels = 1; m.render_levels = subsurf
    if mat:
        o.data.materials.append(mat)
    if parent:
        o.parent = parent
    to_coll(o, coll)
    return o


def sphere(name, loc, scale, mat, parent=None, seg=24, rings=12, subsurf=1, coll=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings)
    o = bpy.context.active_object
    o.scale = scale
    o.rotation_euler = rot
    return _finish(o, name, loc, mat, parent, subsurf, coll)


def cylinder(name, loc, r, depth, mat, parent=None, verts=16, subsurf=0, coll=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth)
    o = bpy.context.active_object
    o.rotation_euler = rot
    return _finish(o, name, loc, mat, parent, subsurf, coll)


def cone(name, loc, r1, depth, mat, parent=None, verts=12, r2=0.0, coll=None, rot=(0, 0, 0), scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth)
    o = bpy.context.active_object
    o.rotation_euler = rot
    o.scale = scale
    return _finish(o, name, loc, mat, parent, 0, coll)


def box(name, loc, scale, mat, parent=None, bevel=0.1, coll=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.active_object
    o.scale = scale
    o.rotation_euler = rot
    if bevel:
        b = o.modifiers.new("B", 'BEVEL'); b.width = bevel; b.segments = 3
    return _finish(o, name, loc, mat, parent, 0, coll, smooth=False)


def tube(name, pts, radii, bevel, mat, parent=None, coll=None, order=3):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = bevel
    cu.bevel_resolution = 4
    cu.use_fill_caps = True
    cu.resolution_u = 8
    sp = cu.splines.new('NURBS')
    sp.points.add(len(pts) - 1)
    for p, c, r in zip(sp.points, pts, radii):
        p.co = (c[0], c[1], c[2], 1)
        p.radius = r
    sp.order_u = min(order, len(pts))
    sp.use_endpoint_u = True
    o = bpy.data.objects.new(name, cu)
    (coll or bpy.context.scene.collection).objects.link(o)
    o.data.materials.append(mat)
    if parent:
        o.parent = parent
    return o


def dome(name, loc, scale, mat, parent=None, cut=0.0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20)
    o = bpy.context.active_object
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < cut - 1e-4], context='VERTS')
    bm.to_mesh(o.data); bm.free()
    so = o.modifiers.new("T", 'SOLIDIFY'); so.thickness = 0.05
    o.scale = scale
    return _finish(o, name, loc, mat, parent, 1, None)


# ------------------------------------------------------------------ materials
def principled(name, color, rough=0.6, sheen=0.0, emission=None, estr=0.0, var=None, var_scale=4.0,
               bump_scale=None, bump_str=0.2, coat=0.0, metal=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if sheen:
        b.inputs["Sheen Weight"].default_value = sheen
        b.inputs["Sheen Roughness"].default_value = 0.35
    if coat:
        b.inputs["Coat Weight"].default_value = coat
    if emission:
        b.inputs["Emission Color"].default_value = (*emission, 1)
        b.inputs["Emission Strength"].default_value = estr
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    if var:
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = var_scale
        r = nt.nodes.new("ShaderNodeValToRGB")
        r.color_ramp.elements[0].color = (*var, 1); r.color_ramp.elements[0].position = 0.35
        r.color_ramp.elements[1].color = (*color, 1); r.color_ramp.elements[1].position = 0.65
        nt.links.new(n.outputs["Fac"], r.inputs["Fac"])
        nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
    if bump_scale:
        n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = bump_scale
        n2.inputs["Detail"].default_value = 4
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump_str
        nt.links.new(n2.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def skin_mat(name, color, belly=None, pattern=None, pcolor=(0.05, 0.04, 0.03), pscale=3.0, fur=False, scales=False):
    """Creature skin: base colour, optional lighter belly (by object Z), stripes/spots/plates pattern."""
    import colorsys
    h_, s_, v_ = colorsys.rgb_to_hsv(*color)
    color = colorsys.hsv_to_rgb(h_, min(1.0, s_ * 1.3), v_)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.8 if fur else 0.6
    if fur:
        b.inputs["Sheen Weight"].default_value = 0.35
        b.inputs["Sheen Roughness"].default_value = 0.4
        b.inputs["Sheen Tint"].default_value = (*[min(1.0, c * 1.6 + 0.1) for c in color], 1)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 5
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    base = nt.nodes.new("ShaderNodeValToRGB")
    dark = tuple(c * 0.72 for c in color)
    base.color_ramp.elements[0].color = (*dark, 1); base.color_ramp.elements[0].position = 0.35
    base.color_ramp.elements[1].color = (*color, 1); base.color_ramp.elements[1].position = 0.65
    nt.links.new(noise.outputs["Fac"], base.inputs["Fac"])
    col = base.outputs["Color"]
    if belly:
        # lighter underside: world-space Z normal pointing down
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Normal"], sep.inputs[0])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = -0.75; mr.inputs["From Max"].default_value = -0.2
        mr.inputs["To Min"].default_value = 1.0; mr.inputs["To Max"].default_value = 0.0
        nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = 'RGBA'
        nt.links.new(mr.outputs["Result"], mix.inputs["Factor"])
        nt.links.new(col, mix.inputs["A"])
        mix.inputs["B"].default_value = (*belly, 1)
        col = mix.outputs["Result"]
    if pattern in ("stripes", "spots", "plates", "scales"):
        if pattern == "stripes":
            tex = nt.nodes.new("ShaderNodeTexWave")
            tex.wave_type = 'BANDS'; tex.bands_direction = 'Y'
            tex.inputs["Scale"].default_value = pscale
            tex.inputs["Distortion"].default_value = 4
            nt.links.new(tc.outputs["Object"], tex.inputs["Vector"])
            fac = tex.outputs["Fac"]
            ramp = nt.nodes.new("ShaderNodeValToRGB")
            ramp.color_ramp.elements[0].position = 0.18; ramp.color_ramp.elements[1].position = 0.3
            nt.links.new(fac, ramp.inputs["Fac"])
            fac = ramp.outputs["Color"]
        else:
            tex = nt.nodes.new("ShaderNodeTexVoronoi")
            tex.inputs["Scale"].default_value = pscale
            nt.links.new(tc.outputs["Object"], tex.inputs["Vector"])
            ramp = nt.nodes.new("ShaderNodeValToRGB")
            if pattern == "spots":
                tex.feature = 'F1'
                nt.links.new(tex.outputs["Distance"], ramp.inputs["Fac"])
                ramp.color_ramp.elements[0].position = 0.22; ramp.color_ramp.elements[1].position = 0.27
                ramp.color_ramp.elements[0].color = (0, 0, 0, 1); ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
            else:
                tex.feature = 'DISTANCE_TO_EDGE'
                nt.links.new(tex.outputs["Distance"], ramp.inputs["Fac"])
                ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[1].position = 0.08
                ramp.color_ramp.elements[0].color = (0, 0, 0, 1); ramp.color_ramp.elements[1].color = (1, 1, 1, 1)
                bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.7
                mn = nt.nodes.new("ShaderNodeMath"); mn.operation = 'MINIMUM'; mn.inputs[1].default_value = 0.08
                nt.links.new(tex.outputs["Distance"], mn.inputs[0])
                nt.links.new(mn.outputs[0], bump.inputs["Height"])
                nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
            fac = ramp.outputs["Color"]
        mix2 = nt.nodes.new("ShaderNodeMix"); mix2.data_type = 'RGBA'
        nt.links.new(fac, mix2.inputs["Factor"])
        mix2.inputs["A"].default_value = (*pcolor, 1)
        nt.links.new(col, mix2.inputs["B"])
        col = mix2.outputs["Result"]
    nt.links.new(col, b.inputs["Base Color"])
    if fur and pattern not in ("plates", "scales"):
        n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 60
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35
        nt.links.new(n2.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


# ------------------------------------------------------------------ world, lights, camera
def world(kind="day"):
    w = bpy.data.worlds.new("W")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    els = ramp.color_ramp.elements
    presets = {
        "day": [(0.0, (0.86, 0.92, 0.98)), (0.35, (0.22, 0.48, 0.95))],
        "sunset": [(0.0, (1.0, 0.6, 0.22)), (0.12, (1.0, 0.4, 0.28)), (0.45, (0.25, 0.22, 0.5))],
        "ocean": [(-0.6, (0.0, 0.05, 0.12)), (0.4, (0.05, 0.35, 0.55))],
        "jungle": [(0.0, (0.75, 0.9, 0.8)), (0.35, (0.3, 0.6, 0.85))],
        "overcast": [(0.0, (0.85, 0.88, 0.92)), (0.35, (0.5, 0.62, 0.82))],
    }
    p = presets.get(kind, presets["day"])
    els[0].position, els[0].color = p[0][0], (*p[0][1], 1)
    els[1].position, els[1].color = p[1][0], (*p[1][1], 1)
    for pos, c in p[2:]:
        e = els.new(pos); e.color = (*c, 1)
    bg.inputs["Strength"].default_value = 1.1


def sun(rot, energy=3.2, color=(1.0, 0.95, 0.87), angle=0.08):
    l = bpy.data.lights.new("Sun", 'SUN'); l.energy = energy; l.color = color; l.angle = angle
    o = bpy.data.objects.new("Sun", l)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = [math.radians(a) for a in rot]
    return o


def camera(lens=30):
    cd = bpy.data.cameras.new("Cam"); cd.lens = lens
    cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36
    cd.clip_start = 0.05; cd.clip_end = 500
    cam = bpy.data.objects.new("Cam", cd)
    bpy.context.scene.collection.objects.link(cam)
    tgt = empty("CamTarget")
    con = cam.constraints.new('TRACK_TO'); con.target = tgt
    con.track_axis = 'TRACK_NEGATIVE_Z'; con.up_axis = 'UP_Y'
    bpy.context.scene.camera = cam
    return cam, tgt


def key_cam(cam, tgt, f, loc, target):
    cam.location = loc; cam.keyframe_insert("location", frame=f)
    tgt.location = target; tgt.keyframe_insert("location", frame=f)


def render_setup(samples=3):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = False
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 3
    sc.cycles.diffuse_bounces = 1
    sc.cycles.glossy_bounces = 1
    sc.cycles.transmission_bounces = 1
    sc.cycles.volume_bounces = 0
    sc.cycles.transparent_max_bounces = 2
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.render.resolution_x, sc.render.resolution_y = RES
    sc.render.fps = FPS
    sc.render.use_persistent_data = True
    sc.render.image_settings.file_format = 'JPEG'
    sc.render.image_settings.quality = 94
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = 'AgX - Punchy'
    except Exception:
        pass
