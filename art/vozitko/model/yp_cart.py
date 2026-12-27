"""Vozik C: high poly model built part by part, baked onto a game-ready low poly for Unreal, then animated.
usage: blender --background --factory-startup --python yp_cart.py -- <model dir> [frames]
Cart faces +X. Units metres. Pivots: wheels on their axle, front axle on the kingpin, brake on its bolt."""
import math, os, sys
import numpy as np
import bpy, bmesh
from mathutils import Matrix, Vector

args = sys.argv[sys.argv.index("--") + 1:]
OUT = args[0]
FRAMES = int(args[1]) if len(args) > 1 else 90
TEX = os.path.join(OUT, "textury")
os.makedirs(os.path.join(OUT, "unreal"), exist_ok=True)

R = 0.26                                  # wheel radius
FRONT_X, REAR_X, TRACK = 0.50, -0.50, 0.45
KING = Vector((FRONT_X, 0, 0.47))
BRAKE = Vector((0.02, -0.55, 0.64))
FLOOR, PLANK = 0.55, 0.14

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


# ---------------------------------------------------------------- materials
def mat(name, colour=(0.5, 0.5, 0.5), rough=0.6):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*colour, 1)
    b.inputs["Roughness"].default_value = rough
    return m


def noisy(name, dark, light, scale, stretch=(1, 1, 1), rough=0.65, bump=0.3):
    m = mat(name, light, rough)
    t = m.node_tree
    b = t.nodes["Principled BSDF"]
    co = t.nodes.new("ShaderNodeTexCoord")
    mp = t.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = stretch
    n = t.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = 9
    n.inputs["Roughness"].default_value = 0.65
    ramp = t.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.38, 0.66
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (*dark, 1), (*light, 1)
    bp = t.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump
    bp.inputs["Distance"].default_value = 0.004
    t.links.new(co.outputs["Object"], mp.inputs["Vector"])
    t.links.new(mp.outputs["Vector"], n.inputs["Vector"])
    t.links.new(n.outputs["Fac"], ramp.inputs["Fac"])
    t.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    t.links.new(n.outputs["Fac"], bp.inputs["Height"])
    t.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def photo(name, file, scale, offset, rough=0.6, bump=0.5):
    """Box-projected crop of the approved concept picture."""
    m = mat(name, rough=rough)
    t = m.node_tree
    b = t.nodes["Principled BSDF"]
    co = t.nodes.new("ShaderNodeTexCoord")
    mp = t.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale
    mp.inputs["Location"].default_value = offset
    img = t.nodes.new("ShaderNodeTexImage")
    img.image = bpy.data.images.load(os.path.join(TEX, file))
    img.projection, img.projection_blend, img.extension = "BOX", 0.15, "MIRROR"
    bp = t.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump
    bp.inputs["Distance"].default_value = 0.004
    t.links.new(co.outputs["Object"], mp.inputs["Vector"])
    t.links.new(mp.outputs["Vector"], img.inputs["Vector"])
    t.links.new(img.outputs["Color"], b.inputs["Base Color"])
    t.links.new(img.outputs["Color"], bp.inputs["Height"])
    t.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


paint = [photo(f"paint{i}", f"prkno{i + 1}.png", (0.85, 0.85, 1 / PLANK), (0.5, 0.5, -(FLOOR + i * PLANK) / PLANK))
         for i in range(3)]
paint_post = photo("paint_post", "prkno2.png", (2.0, 2.0, 1.4), (0.3, 0.3, 0.1))
wood = noisy("raw_wood", (0.085, 0.05, 0.028), (0.27, 0.18, 0.10), 14, (0.25, 1, 1.6), 0.7, 0.6)
wheel_wood = noisy("wheel_wood", (0.10, 0.065, 0.038), (0.30, 0.21, 0.12), 22, (1, 1, 1), 0.7, 0.6)
tyre = noisy("tyre", (0.045, 0.045, 0.048), (0.17, 0.17, 0.18), 40, rough=0.55, bump=0.35)
iron = noisy("rusty_iron", (0.035, 0.022, 0.016), (0.20, 0.085, 0.035), 60, rough=0.5, bump=0.5)
cushion = photo("cushion", "polstar.png", (1.8, 1.8, 1.8), (0.2, 0.2, 0.1), rough=0.95, bump=0.9)
leather = noisy("leather", (0.055, 0.022, 0.009), (0.20, 0.085, 0.032), 35, rough=0.42, bump=0.35)
sole = mat("sole", (0.02, 0.012, 0.008), 0.8)


# ---------------------------------------------------------------- geometry
def obj(name, bm, material, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(40))
    me.materials.append(material)
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    return o


def box(hi, size, at, material, rot=(0, 0, 0), bevel=0.008, wobble=True):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bevel, min(size) * 0.3), segments=4 if hi else 1,
                    affect="EDGES", profile=0.5)
    if hi and wobble:
        # worn, slightly uneven timber
        bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 0.05], cuts=14, use_grid_fill=True)
        bm.normal_update()
        for v in bm.verts:
            p = v.co * 37.0 + Vector(at) * 11.0
            v.co += v.normal * 0.0016 * (math.sin(p.x * 1.3 + p.y) * math.sin(p.y * 1.7 + p.z) + 0.4 * math.sin(p.z * 3.1 + p.x * 2.3))
    bmesh.ops.transform(bm, matrix=Matrix.Translation(at) @ Matrix.Rotation(rot[2], 4, "Z") @ Matrix.Rotation(rot[1], 4, "Y") @ Matrix.Rotation(rot[0], 4, "X"), verts=bm.verts)
    bm.normal_update()
    return obj("box", bm, material)


def cyl(hi, radius, length, at, axis, material, seg=(48, 10), bevel=0.003):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg[0] if hi else seg[1], radius1=radius, radius2=radius, depth=length)
    if hi:
        rim = [e for e in bm.edges if not e.is_boundary and e.calc_face_angle(0) > 1.0]
        bmesh.ops.bevel(bm, geom=rim, offset=min(bevel, radius * 0.3), segments=3, affect="EDGES", profile=0.5)
    q = Vector(axis).normalized().to_track_quat("Z", "Y")
    bmesh.ops.transform(bm, matrix=Matrix.Translation(at) @ q.to_matrix().to_4x4(), verts=bm.verts)
    bm.normal_update()
    return obj("cyl", bm, material)


def rod(hi, a, b, radius, material, seg=(32, 8)):
    a, b = Vector(a), Vector(b)
    return cyl(hi, radius, (b - a).length, (a + b) / 2, b - a, material, seg)


def torus(hi, radius, width, thick, material, seg_hi=(128, 24), seg_lo=(28, 6)):
    """Ring in the XZ plane with a rounded rectangular cross section."""
    n, m = seg_hi if hi else seg_lo
    bm = bmesh.new()
    rings = []
    for i in range(n):
        a = 2 * math.pi * i / n
        ring = []
        for j in range(m):
            b = 2 * math.pi * (j + 0.5) / m
            c, s = math.cos(b), math.sin(b)
            r = radius + thick / 2 * math.copysign(abs(c) ** 0.5, c)
            y = width / 2 * math.copysign(abs(s) ** 0.5, s)
            ring.append(bm.verts.new((r * math.cos(a), y, r * math.sin(a))))
        rings.append(ring)
    for i in range(n):
        for j in range(m):
            p, q = rings[i], rings[(i + 1) % n]
            bm.faces.new((p[j], p[(j + 1) % m], q[(j + 1) % m], q[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj("torus", bm, material)


def bolt(at, axis, r=0.011):
    return cyl(True, r, 0.012, at, axis, iron, seg=(16, 8))


def wheel(hi):
    parts = [torus(hi, R - 0.012, 0.058, 0.024, tyre),
             torus(hi, R - 0.045, 0.05, 0.042, wheel_wood)]
    for i in range(10):
        a = 2 * math.pi * i / 10
        d = Vector((math.cos(a), 0, math.sin(a)))
        parts.append(rod(hi, d * 0.045, d * (R - 0.062), 0.015, wheel_wood, (32, 6)))
        if hi:
            parts += [cyl(True, 0.019, 0.02, d * 0.066, d, wheel_wood),
                      bolt(d * (R - 0.045) + Vector((0, 0.027, 0)), (0, 1, 0), 0.007),
                      bolt(d * (R - 0.045) - Vector((0, 0.027, 0)), (0, 1, 0), 0.007)]
    parts += [cyl(hi, 0.06, 0.085, (0, 0, 0), (0, 1, 0), wheel_wood, (64, 12), 0.008),
              cyl(hi, 0.034, 0.12, (0, 0, 0), (0, 1, 0), iron, (48, 8)),
              cyl(hi, 0.014, 0.145, (0, 0, 0), (0, 1, 0), iron, (24, 6))]
    if hi:
        parts += [torus(True, 0.055, 0.012, 0.012, iron, (64, 10))]
        parts[-1].data.transform(Matrix.Translation((0, 0.04, 0)))
        parts += [torus(True, 0.055, 0.012, 0.012, iron, (64, 10))]
        parts[-1].data.transform(Matrix.Translation((0, -0.04, 0)))
    return parts


def body(hi):
    p = []
    x0, x1, half = -0.60, 0.55, 0.37
    cx, lx = (x0 + x1) / 2, x1 - x0
    for i in range(3):
        z = FLOOR + PLANK / 2 + i * PLANK
        for s in (-1, 1):
            p.append(box(hi, (lx - 0.06, 0.03, PLANK - 0.008), (cx, s * (half - 0.015), z), paint[i]))
        for x in (x0 + 0.015, x1 - 0.015):
            p.append(box(hi, (0.03, 2 * half - 0.06, PLANK - 0.008), (x, 0, z), paint[i]))
    for x in (x0 + 0.02, x1 - 0.02):
        for s in (-1, 1):
            p.append(box(hi, (0.062, 0.062, 3 * PLANK + 0.07), (x, s * (half - 0.005), FLOOR + 1.5 * PLANK + 0.012), paint_post))
            if hi:
                for i in range(3):
                    p.append(bolt((x, s * (half + 0.028), FLOOR + PLANK / 2 + i * PLANK), (0, 1, 0)))
    for k in range(5):
        p.append(box(hi, (lx - 0.02, 0.138, 0.025), (cx, -0.284 + k * 0.142, FLOOR - 0.006), wood))
    for s in (-1, 1):
        p.append(box(hi, (1.08, 0.06, 0.05), (cx, s * 0.24, FLOOR - 0.042), wood))
    # rear bolster and fixed axle
    p.append(box(hi, (0.09, 0.56, 0.06), (REAR_X, 0, FLOOR - 0.095), wood))
    for s in (-1, 1):
        p.append(box(hi, (0.08, 0.055, 0.20), (REAR_X, s * 0.24, 0.335), wood))
    p.append(box(hi, (0.085, 0.60, 0.07), (REAR_X, 0, R), wood))
    p.append(cyl(hi, 0.014, 2 * TRACK, (REAR_X, 0, R), (0, 1, 0), iron, (24, 8)))
    # upper half of the turntable and the brake bolt
    p.append(cyl(hi, 0.14, 0.025, (FRONT_X, 0, KING.z + 0.02), (0, 0, 1), iron, (64, 12)))
    p.append(box(hi, (0.09, 0.56, 0.03), (FRONT_X, 0, FLOOR - 0.05), wood))
    p.append(cyl(hi, 0.016, abs(BRAKE.y) - half + 0.05, (BRAKE.x, -(abs(BRAKE.y) + half - 0.02) / 2, BRAKE.z), (0, 1, 0), iron, (24, 6)))
    # cushions
    for size, at, rot in (((0.62, 0.64, 0.10), (-0.14, 0, FLOOR + 0.058), (0, 0, 0)),
                          ((0.15, 0.64, 0.46), (-0.47, 0, FLOOR + 0.33), (0, -0.14, 0))):
        c = box(False, size, at, cushion, rot, bevel=0.048, wobble=False)
        bm = bmesh.new()
        bm.from_mesh(c.data)
        bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=1, use_grid_fill=True)
        bm.to_mesh(c.data)
        bm.free()
        m = c.modifiers.new("s", "SUBSURF")
        m.levels = m.render_levels = 4 if hi else 2
        p.append(c)
    return p


def front_axle(hi):
    p = [cyl(hi, 0.13, 0.025, (FRONT_X, 0, KING.z - 0.006), (0, 0, 1), iron, (64, 12)),
         box(hi, (0.10, 0.56, 0.06), (FRONT_X, 0, KING.z - 0.048), wood)]
    for s in (-1, 1):
        p.append(box(hi, (0.085, 0.055, 0.13), (FRONT_X, s * 0.22, 0.335), wood))
    p += [box(hi, (0.085, 0.60, 0.07), (FRONT_X, 0, R), wood),
          cyl(hi, 0.014, 2 * TRACK, (FRONT_X, 0, R), (0, 1, 0), iron, (24, 8))]
    a, b = Vector((FRONT_X, 0, 0.29)), Vector((1.30, 0, 0.43))
    d = b - a
    p.append(box(hi, (d.length, 0.07, 0.05), (a + b) / 2, wood, (0, -math.atan2(d.z, d.x), 0)))
    p.append(cyl(hi, 0.022, 0.34, b, (0, 1, 0), wheel_wood, (48, 10), 0.008))
    if hi:
        for s in (-1, 1):
            p += [bolt((FRONT_X, s * 0.22, 0.303), (0, 0, 1)),
                  cyl(True, 0.026, 0.05, b + Vector((0, s * 0.155, 0)), (0, 1, 0), leather)]
    return p


def brake(hi):
    """Lever built around the brake bolt, released position: shoe hangs back and clear of the ground."""
    ang = math.radians(40)
    down = Vector((-math.sin(ang), 0, -math.cos(ang)))
    end = BRAKE + down * 0.55
    top = BRAKE - down * 0.42
    mid = (end + top) / 2
    p = [box(hi, (0.05, 0.035, (top - end).length), mid, wood, (0, ang, 0)),
         cyl(hi, 0.024, 0.13, top + Vector((0, 0, 0.0)), (0, 1, 0), wheel_wood, (48, 8), 0.008),
         cyl(hi, 0.028, 0.05, BRAKE, (0, 1, 0), iron, (32, 8))]
    sub = 4 if hi else 1

    def soft(size, at, material, bev):
        c = box(False, size, at, material, bevel=bev, wobble=False)
        m = c.modifiers.new("s", "SUBSURF")
        m.levels = m.render_levels = sub
        return c

    s = end + Vector((0.03, 0, -0.005))
    p += [soft((0.21, 0.10, 0.065), s + Vector((0.02, 0, -0.012)), leather, 0.03),
          soft((0.11, 0.095, 0.075), s + Vector((-0.025, 0, 0.028)), leather, 0.028),
          box(hi, (0.215, 0.108, 0.022), s + Vector((0.02, 0, -0.052)), sole, bevel=0.008, wobble=False),
          box(hi, (0.065, 0.11, 0.03), s + Vector((-0.055, 0, -0.07)), sole, bevel=0.006, wobble=False)]
    if hi:
        for k in range(4):
            x = 0.012 + k * 0.022
            z = 0.042 - k * 0.011
            p += [rod(True, s + Vector((x, -0.035, z)), s + Vector((x + 0.016, 0.035, z - 0.004)), 0.0032, sole),
                  rod(True, s + Vector((x, 0.035, z)), s + Vector((x + 0.016, -0.035, z - 0.004)), 0.0032, sole)]
        for dx in (-0.01, 0.02):
            p.append(bolt(end + Vector((dx, -0.022, 0.06)), (0, 1, 0), 0.008))
    return p


def join(name, parts, pivot):
    bpy.ops.object.select_all(action="DESELECT")
    deps = bpy.context.evaluated_depsgraph_get()
    for o in parts:
        if o.modifiers:
            me = bpy.data.meshes.new_from_object(o.evaluated_get(deps))
            o.modifiers.clear()
            o.data = me
            for poly in me.polygons:
                poly.use_smooth = True
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = o.data.name = name
    o.data.transform(Matrix.Translation(-Vector(pivot)))
    o.location = pivot
    return o


# object-space textures were authored in world space, so build at world position and move the mapping with the pivot
PIVOTS = {"Korba": Vector((0, 0, 0)), "Naprava": KING, "Kolo": Vector((0, 0, 0)), "Brzda": BRAKE}
BUILD = {"Korba": body, "Naprava": front_axle, "Kolo": wheel, "Brzda": brake}
TEXSIZE = {"Korba": 2048, "Naprava": 1024, "Kolo": 1024, "Brzda": 1024}
high = {k: join(f"HP_{k}", f(True), PIVOTS[k]) for k, f in BUILD.items()}
low = {k: join(f"SM_Vozik_{k}", f(False), PIVOTS[k]) for k, f in BUILD.items()}
for k in BUILD:
    print("TRIS", k, "high", sum(len(p.vertices) - 2 for p in high[k].data.polygons),
          "low", sum(len(p.vertices) - 2 for p in low[k].data.polygons), flush=True)

# ---------------------------------------------------------------- bake high onto low
bpy.context.preferences.filepaths.save_version = 0
scene.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "OPTIX"
prefs.get_devices()
for d in prefs.devices:
    d.use = d.type == "OPTIX"
scene.cycles.device = "GPU"
scene.cycles.samples = 8
baked = {}
for k in BUILD:
    lo, hp = low[k], high[k]
    bpy.ops.object.select_all(action="DESELECT")
    lo.select_set(True)
    bpy.context.view_layer.objects.active = lo
    lo.data.materials.clear()
    for poly in lo.data.polygons:
        poly.material_index = 0
    while lo.data.uv_layers:
        lo.data.uv_layers.remove(lo.data.uv_layers[0])
    lo.data.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.004)
    bpy.ops.object.mode_set(mode="OBJECT")
    m = mat(f"M_Vozik_{k}")
    lo.data.materials.append(m)
    node = m.node_tree.nodes.new("ShaderNodeTexImage")
    m.node_tree.nodes.active = node
    for o in scene.collection.objects:
        o.hide_render = o not in (lo, hp)
    hp.select_set(True)
    imgs = {}
    for kind, suffix, extra in (("DIFFUSE", "BaseColor", {"pass_filter": {"COLOR"}}), ("ROUGHNESS", "Roughness", {}),
                                ("NORMAL", "NormalGL", {})):
        img = bpy.data.images.new(f"T_Vozik_{k}_{suffix}", TEXSIZE[k], TEXSIZE[k], alpha=False)
        if kind != "DIFFUSE":
            img.colorspace_settings.name = "Non-Color"
        node.image = img
        bpy.ops.object.bake(type=kind, use_selected_to_active=True, cage_extrusion=0.018, max_ray_distance=0.045,
                            margin=8, **extra)
        img.filepath_raw = os.path.join(OUT, "unreal", img.name + ".png")
        img.file_format = "PNG"
        img.save()
        imgs[suffix] = img
    # Unreal expects DirectX normals: same map with the green channel flipped
    gl = imgs["NormalGL"]
    px = np.empty(len(gl.pixels), np.float32)
    gl.pixels.foreach_get(px)
    px[1::4] = 1 - px[1::4]
    dx = bpy.data.images.new(f"T_Vozik_{k}_Normal", TEXSIZE[k], TEXSIZE[k], alpha=False)
    dx.colorspace_settings.name = "Non-Color"
    dx.pixels.foreach_set(px)
    dx.filepath_raw = os.path.join(OUT, "unreal", dx.name + ".png")
    dx.file_format = "PNG"
    dx.save()
    imgs["Normal"] = dx
    baked[k] = (m, imgs)
    print("BAKED", k, flush=True)


def wire(k, normal_key):
    m, imgs = baked[k]
    t = m.node_tree
    t.nodes.clear()
    out = t.nodes.new("ShaderNodeOutputMaterial")
    b = t.nodes.new("ShaderNodeBsdfPrincipled")
    t.links.new(b.outputs[0], out.inputs[0])
    for key, socket in (("BaseColor", "Base Color"), ("Roughness", "Roughness"), (normal_key, "Normal")):
        n = t.nodes.new("ShaderNodeTexImage")
        n.image = imgs[key]
        if socket == "Normal":
            nm = t.nodes.new("ShaderNodeNormalMap")
            t.links.new(n.outputs["Color"], nm.inputs["Color"])
            t.links.new(nm.outputs[0], b.inputs[socket])
        else:
            t.links.new(n.outputs["Color"], b.inputs[socket])


def fbx(path, objects, anim=False):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.hide_set(False)
        o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, path_mode="COPY", embed_textures=True,
                             mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=anim, use_tspace=True)


# one static mesh per movable part, pivot at the origin
for k in BUILD:
    wire(k, "Normal")
    keep = low[k].location.copy()
    low[k].location = (0, 0, 0)
    fbx(os.path.join(OUT, "unreal", f"SM_Vozik_{k}.fbx"), [low[k]])
    low[k].location = keep
for k in BUILD:
    wire(k, "NormalGL")


# ---------------------------------------------------------------- assemble and animate
def empty(name, at=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None)
    scene.collection.objects.link(e)
    e.location = at
    if parent:
        e.parent = parent
    return e


def attach(o, parent, at):
    o.parent = parent
    o.location = at


def assemble(parts, prefix):
    root = empty(prefix + "Vozik")
    attach(parts["Korba"], root, (0, 0, 0))
    steer = empty(prefix + "Rizeni", KING, root)
    attach(parts["Naprava"], steer, (0, 0, 0))
    attach(parts["Brzda"], root, BRAKE)
    wheels = []
    for label, x, y in (("PL", FRONT_X, TRACK), ("PP", FRONT_X, -TRACK), ("ZL", REAR_X, TRACK), ("ZP", REAR_X, -TRACK)):
        w = parts["Kolo"] if not wheels else parts["Kolo"].copy()
        if wheels:
            scene.collection.objects.link(w)
        w.name = f"{prefix}Kolo_{label}"
        front = label[0] == "P"
        attach(w, steer if front else root, Vector((x, y, R)) - (KING if front else Vector()))
        wheels.append(w)
    return root, steer, wheels, parts["Brzda"]


rig = assemble(low, "")
rig_hp = assemble(high, "HP_")
for o in scene.collection.objects:
    o.hide_render = o.name.startswith("HP_")

scene.frame_start, scene.frame_end, scene.render.fps = 1, FRAMES, 18
x, v = -1.6, 1.3
root, steer, wheels, lever = rig
travel = 0.0
for f in range(1, FRAMES + 1):
    t = (f - 1) / (FRAMES - 1)
    steering = math.radians(22) * math.sin(2 * math.pi * min(t / 0.6, 1.0))
    braking = min(1.0, max(0.0, (t - 0.6) / 0.12))
    if t > 0.68:
        v = max(0.0, v - 1.3 / (0.24 * (FRAMES - 1)))
    step = v / scene.render.fps
    x += step
    travel += step
    root.location = (x, 0, 0)
    root.keyframe_insert("location", frame=f)
    steer.rotation_euler = (0, 0, steering)
    steer.keyframe_insert("rotation_euler", frame=f)
    for w in wheels:
        w.rotation_euler = (0, travel / R, 0)
        w.keyframe_insert("rotation_euler", frame=f)
    lever.rotation_euler = (0, -math.radians(40) * braking, 0)
    lever.keyframe_insert("rotation_euler", frame=f)
scene.frame_set(1)
fbx(os.path.join(OUT, "Vozik_C_animace.fbx"), [root, steer, lever, low["Korba"], low["Naprava"], *wheels], anim=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "Vozik_C.blend"))

# ---------------------------------------------------------------- studio and renders
floor = mat("floor", (0.11, 0.12, 0.14), 0.45)
stripe = mat("stripe", (0.3, 0.31, 0.33), 0.5)
box(False, (16, 8, 0.02), (0, 0, -0.0125), floor, bevel=0.001, wobble=False)
for i in range(-14, 15):
    box(False, (0.04, 3.0, 0.002), (i * 0.5, 0, -0.0015), stripe, bevel=0.0005, wobble=False)
world = bpy.data.worlds.new("w")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.25, 0.28, 0.33, 1)
scene.world = world
for name, at, energy, colour, size in (("key", (2.5, -3, 3.5), 220, (1, 0.93, 0.82), 2.0),
                                       ("fill", (-3, -1.5, 1.5), 70, (0.75, 0.83, 1), 3.0),
                                       ("rim", (-1, 3, 2.5), 160, (0.8, 0.7, 1), 1.5)):
    l = bpy.data.lights.new(name, "AREA")
    l.energy, l.color, l.size = energy, colour, size
    o = bpy.data.objects.new(name, l)
    scene.collection.objects.link(o)
    o.location = at
    o.rotation_euler = (-Vector(at) + Vector((0, 0, 0.5))).to_track_quat("-Z", "Y").to_euler()
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.lens = 60
scene.collection.objects.link(cam)
scene.camera = cam


def aim(at, target):
    cam.location = at
    cam.rotation_euler = (Vector(target) - Vector(at)).to_track_quat("-Z", "Y").to_euler()


def shoot(path, w, h, samples):
    scene.render.resolution_x, scene.render.resolution_y = w, h
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def show(hp):
    for o in scene.collection.objects:
        if o.name.startswith(("SM_", "Kolo_")):
            o.hide_render = hp
        elif o.name.startswith("HP_"):
            o.hide_render = not hp


# stills: the cart standing at the origin
for r, s, ws, lv in (rig, rig_hp):
    r.animation_data_clear()
    r.location = (0, 0, 0)
for hp, tag in ((True, "high"), (False, "unreal")):
    show(hp)
    for view, at in (("predni", (3.0, -2.7, 1.7)), ("zadni", (-2.9, -2.7, 1.6))):
        aim(at, (0.15, 0, 0.55))
        shoot(os.path.join(OUT, f"render_{tag}_{view}.png"), 1100, 800, 48)
print("STILLS", flush=True)

# animation frames, camera follows the cart
show(False)
x, v, travel = -1.6, 1.3, 0.0
for f in range(1, FRAMES + 1):
    t = (f - 1) / (FRAMES - 1)
    if t > 0.68:
        v = max(0.0, v - 1.3 / (0.24 * (FRAMES - 1)))
    x += v / scene.render.fps
    travel += v / scene.render.fps
    root.location = (x, 0, 0)
    steer.rotation_euler = (0, 0, math.radians(22) * math.sin(2 * math.pi * min(t / 0.6, 1.0)))
    for w in wheels:
        w.animation_data_clear()
        w.rotation_euler = (0, travel / R, 0)
    steer.animation_data_clear()
    lever.animation_data_clear()
    lever.rotation_euler = (0, -math.radians(40) * min(1.0, max(0.0, (t - 0.6) / 0.12)), 0)
    aim((x + 2.2, -3.4, 1.6), (x + 0.15, 0, 0.5))
    shoot(os.path.join(OUT, "snimky", f"{f:03d}.png"), 720, 480, 12)
print("FINISHED", flush=True)
