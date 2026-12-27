"""Head: skin/hair/cap materials, separate glasses with real refracting amber lenses, renders, export.
usage: blender --background --factory-startup --python yp_head.py -- <dir>"""
import math, os, sys
import numpy as np
import bpy
from mathutils import Matrix, Vector

folder = sys.argv[sys.argv.index("--") + 1]
here = os.path.dirname(os.path.abspath(__file__))
# reuse the loader, texture sampling and studio lighting from the other scripts
first = open(os.path.join(here, "yp_finish.py"), encoding="utf-8").read()
exec(first[first.index("def material("):first.index("def normalize(")])
look = open(os.path.join(here, "yp_look.py"), encoding="utf-8").read()
exec(look[look.index("def face_data("):look.index("def car_materials(")])
exec(look[look.index("def studio("):look.rindex("def export(")])

head = load(f"{folder}/hlava_surova.glb")[0]
pts = [v.co for v in head.data.vertices]
lo, hi = Vector(map(min, zip(*pts))), Vector(map(max, zip(*pts)))
mid = (lo + hi) / 2
span = max(hi - lo)


def at(px, py):
    """Pixel of the 768 px orthographic front render -> model x, z."""
    k = span * 1.15 / 768
    return mid.x + (px - 384) * k, mid.z - (py - 384) * k


def depth(x, z):
    hit, loc, *_ = head.ray_cast(Vector((x, lo.y - 1, z)), Vector((0, 1, 0)))
    return loc.y if hit else mid.y


bpy.context.view_layer.update()
eyes = [at(320, 336), at(443, 336)]
ex = [e[0] for e in eyes]
ez = sum(e[1] for e in eyes) / 2
cx = sum(ex) / 2
front = min(depth(x, ez) for x in (ex[0], ex[1], cx)) - 0.012
print("EYES", [round(v, 3) for v in ex], round(ez, 3), "front", round(front, 3))


def shade_skin():
    hue, sat, val, c = face_data(head)
    z = (c[:, 2] - lo.z) / (hi.z - lo.z)
    skin = ((hue < 0.1) | (hue > 0.95)) & (sat > 0.18) & (sat < 0.8) & (val > 0.22) & (z < 0.68) & (c[:, 1] < mid.y)
    hair = (val < 0.16) & (z < 0.7)
    cap = z > 0.68
    cloth = variant(head, "cloth", Metallic=0.0, Roughness=0.8)
    flesh = variant(head, "skin", Metallic=0.0, Roughness=0.46, Subsurface_Weight=0.3, Subsurface_Scale=0.008)
    locks = variant(head, "hair", Metallic=0.0, Roughness=0.38)
    fabric = variant(head, "cap", Metallic=0.0, Roughness=0.85, Sheen_Weight=0.3)
    # the baked skin leans red: take a little saturation out of the skin only
    tree = head.data.materials[flesh].node_tree
    bsdf = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    source = bsdf.inputs["Base Color"].links[0].from_socket
    tone = tree.nodes.new("ShaderNodeHueSaturation")
    tone.inputs["Saturation"].default_value = 0.86
    tree.links.new(source, tone.inputs["Color"])
    tree.links.new(tone.outputs["Color"], bsdf.inputs["Base Color"])
    assign(head, [(cloth, np.ones(len(z), bool)), (flesh, skin), (locks, hair), (fabric, cap)])


def wire(name, points, radius, mat, closed=False):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = 4
    sp = cu.splines.new("POLY")
    sp.points.add(len(points) - 1)
    for p, co in zip(sp.points, points):
        p.co = (*co, 1)
    sp.use_cyclic_u = closed
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.data.materials.append(mat)
    return ob


def glasses():
    frame = material("frame", (0.012, 0.01, 0.01, 1))
    frame.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.18
    lens = material("lens_amber", (1.0, 0.55, 0.12, 1))
    b = lens.node_tree.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.0
    b.inputs["IOR"].default_value = 1.5
    b.inputs["Transmission Weight"].default_value = 1.0
    w, h, n = 0.07, 0.044, 48
    half = (ex[1] - ex[0]) / 2
    parts = []
    for side, x in ((-1, cx - half), (1, cx + half)):
        ring = []
        for i in range(n):
            a = 2 * math.pi * i / n
            # squared-off oval, wrapped slightly around the face
            px = w * math.copysign(abs(math.cos(a)) ** 0.7, math.cos(a))
            pz = h * math.copysign(abs(math.sin(a)) ** 0.7, math.sin(a))
            wrap = 0.012 * max(0.0, side * px / w) ** 2
            ring.append(Vector((x + px, front + wrap, ez + pz)))
        parts.append(wire("rim", ring, 0.0055, frame, closed=True))
        centre = Vector((x, front - 0.002, ez))
        me = bpy.data.meshes.new("lens")
        me.from_pydata([centre] + ring, [], [(0, i + 1, (i + 1) % n + 1) for i in range(n)])
        ob = bpy.data.objects.new("lens", me)
        bpy.context.scene.collection.objects.link(ob)
        me.materials.append(lens)
        solid = ob.modifiers.new("thick", "SOLIDIFY")
        solid.thickness, solid.offset = 0.004, 0
        parts.append(ob)
        outer = Vector((x + side * w, front + 0.012, ez + 0.012))
        ear = Vector((cx + side * 0.218, mid.y + 0.04, ez - 0.005))
        bend = outer.lerp(ear, 0.3) + Vector((side * 0.03, 0, 0.004))
        parts.append(wire("temple", [outer, bend, ear, ear + Vector((0, 0.05, -0.05))], 0.0048, frame))
    parts.append(wire("bridge", [Vector((cx - half + w, front, ez + 0.012)), Vector((cx, front - 0.008, ez + 0.022)),
                                 Vector((cx + half - w, front, ez + 0.012))], 0.0048, frame))
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.join()
    obj = bpy.context.object
    obj.name = "Glasses"
    return obj


shade_skin()
specs = glasses()
# real size: cap top to shoulder cut is about 42 cm; lift above the studio floor
s = 0.42 / (hi.z - lo.z)
move = Matrix.Translation((0, 0, 0.6)) @ Matrix.Scale(s, 4) @ Matrix.Translation((-mid.x, -mid.y, -lo.z))
for o in (head, specs):
    o.data.transform(move)
    o.data.update()
bpy.ops.file.pack_all()
bpy.ops.export_scene.gltf(filepath=f"{folder}/YellowPimp_hlava.glb", export_format="GLB")
bpy.ops.export_scene.fbx(filepath=f"{folder}/YellowPimp_hlava.fbx", path_mode="COPY", embed_textures=True,
                         mesh_smooth_type="FACE", add_leaf_bones=False)
target = Vector((0, 0, 0.81))
studio(target, 0.46, (0, -1, 0.02), f"{folder}/render_hlava_predek.png", (900, 900), 2.1)
studio(target, 0.46, (0.65, -1, 0.08), f"{folder}/render_hlava_tricetvrt.png", (900, 900), 2.1)
print("FINISHED")
