"""High poly: put the separate head (with glasses) on the body, material both models, render and export.
usage: blender --background --factory-startup --python yp_merge.py -- <high_poly dir>"""
import math, os, sys
import numpy as np
import bpy, bmesh
from mathutils import Matrix, Vector

folder = sys.argv[sys.argv.index("--") + 1]
here = os.path.dirname(os.path.abspath(__file__))


def take(filename, start, end):
    text = open(os.path.join(here, filename), encoding="utf-8").read()
    return text[text.index(start):text.rindex(end) if end else len(text)]


exec(take("yp_finish.py", "def material(", "def export("))
exec(take("yp_look.py", "def face_data(", "def export("))
head_src = open(os.path.join(here, "yp_head.py"), encoding="utf-8").read()
exec(head_src[head_src.index("def shade_skin():"):head_src.index("shade_skin()\nspecs")])


def raw_load(glb):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=glb)
    ob = [o for o in set(bpy.data.objects) - before if o.type == "MESH"][0]
    mw = ob.matrix_world.copy()
    ob.parent = None
    ob.data.transform(mw)
    ob.matrix_world = Matrix.Identity(4)
    return ob


def delete_faces(ob, mask):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(mask)[0]], context="FACES")
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()


def box_of(ob, keep):
    co = np.array([v.co for v in ob.data.vertices])
    co = co[keep(co)]
    return co.min(0), co.max(0)


def export(name, objects):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objects:
        o.select_set(True)
    bpy.ops.file.pack_all()
    bpy.ops.export_scene.gltf(filepath=f"{folder}/YellowPimp_{name}_HP.glb", export_format="GLB", use_selection=True)
    bpy.ops.export_scene.fbx(filepath=f"{folder}/YellowPimp_{name}_HP.fbx", path_mode="COPY", embed_textures=True,
                             mesh_smooth_type="FACE", add_leaf_bones=False, use_selection=True)
    for o in objects:
        print("TRIS", name, o.name, len(o.data.polygons))


# ---------- character ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
head = raw_load(f"{folder}/hlava_hp.glb")
head.name = "Head"
pts = [v.co for v in head.data.vertices]
lo, hi = Vector(map(min, zip(*pts))), Vector(map(max, zip(*pts)))
mid = (lo + hi) / 2
span = max(hi - lo)
bpy.context.view_layer.update()


def at(px, py):
    k = span * 1.15 / 768
    return mid.x + (px - 384) * k, mid.z - (py - 384) * k


def depth(x, z):
    hit, loc, *_ = head.ray_cast(Vector((x, lo.y - 1, z)), Vector((0, 1, 0)))
    return loc.y if hit else mid.y


eyes = [at(320, 336), at(443, 336)]
ex = [e[0] for e in eyes]
ez = sum(e[1] for e in eyes) / 2
cx = sum(ex) / 2
front = min(depth(x, ez) for x in (ex[0], ex[1], cx)) - 0.012
shade_skin()
specs = glasses()

body = raw_load(f"{folder}/postava_hp.glb")
body.name = "Body"
normalize([body], 2, 1.8)

# cut the bust off the head model: shoulders and clothes go, face, neck, beard and hair stay
head_mat = list(head.data.materials)
idx = np.array([p.material_index for p in head.data.polygons])
cen = np.array([p.center for p in head.data.polygons])
zr = (cen[:, 2] - lo.z) / (hi.z - lo.z)
side = np.abs(cen[:, 0] - mid.x) / (hi.x - lo.x)
names = np.array([head_mat[i].name.split("_")[-1] for i in idx])
nz = np.array([p.normal.z for p in head.data.polygons])
hu, sa, va, ce = face_data(head)
purple_h = (hu > 0.65) & (hu < 0.95) & (sa > 0.25)
# only clothes and the flat shoulder tops go; hanging hair stays
# flat cut under the beard, plus only the outer shoulder plates that stick out past the hair
delete_faces(head, (zr < 0.085) | ((zr < 0.2) & (side > 0.31)))


def drop_crumbs(ob, smallest):
    """Delete small loose pieces; vertices at the same position count as joined (UV seams split them)."""
    co = np.array([v.co for v in ob.data.vertices])
    _, weld = np.unique(np.round(co, 4), axis=0, return_inverse=True)
    weld = weld.reshape(-1)
    tri = weld[np.array([p.vertices[:3] for p in ob.data.polygons])]
    edges = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]]])
    label = np.arange(weld.max() + 1)
    while True:  # label propagation with pointer jumping
        before = label.copy()
        low = np.minimum(label[edges[:, 0]], label[edges[:, 1]])
        np.minimum.at(label, label[edges[:, 0]], low)
        np.minimum.at(label, label[edges[:, 1]], low)
        while True:
            jumped = label[label]
            if np.array_equal(jumped, label):
                break
            label = jumped
        if np.array_equal(before, label):
            break
    part = label[tri[:, 0]]
    size = np.bincount(part)
    mask = size[part] < smallest
    print("CRUMBS", int(mask.sum()))
    delete_faces(ob, mask)


drop_crumbs(head, 2500)

# match the two caps: same width, same top, same centre
h_lo, h_hi = box_of(head, lambda co: co[:, 2] > lo.z + 0.76 * (hi.z - lo.z))
b_lo, b_hi = box_of(body, lambda co: co[:, 2] > 0.945 * 1.8)
s = float((b_hi[0] - b_lo[0]) / (h_hi[0] - h_lo[0]))
h_c = Vector(((h_lo[0] + h_hi[0]) / 2, (h_lo[1] + h_hi[1]) / 2, h_hi[2]))
b_c = Vector(((b_lo[0] + b_hi[0]) / 2, (b_lo[1] + b_hi[1]) / 2, b_hi[2]))
move = Matrix.Translation(b_c) @ Matrix.Scale(s, 4) @ Matrix.Translation(-h_c)
for o in (head, specs):
    o.data.transform(move)
    o.data.update()
chin = (move @ Vector((mid.x, mid.y, lo.z + 0.27 * (hi.z - lo.z)))).z
print("FIT scale", round(s, 3), "chin", round(chin, 3), "body cap", np.round(b_hi - b_lo, 3))

# remove the old head and the old hair from the body
hue, sat, val, c = face_data(body)
near = np.hypot(c[:, 0] - b_c.x, c[:, 1] - b_c.y) < 0.2
purple = (hue > 0.68) & (hue < 0.95) & (sat > 0.3) & (val > 0.06)
delete_faces(body, ((c[:, 2] > chin) & near) | ((c[:, 2] > chin - 0.1) & (val < 0.2) & ~purple & near) | (c[:, 2] > chin + 0.08))

# match the skin of hands and chest to the head
def skin_colour(ob, mask_fn):
    hu, sa, va, ce = face_data(ob)
    img = None
    m = mask_fn(hu, sa, va, ce)
    tree = ob.data.materials[0].node_tree
    node = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].links[0].from_node
    while node.type != "TEX_IMAGE":
        node = next(i for i in node.inputs if i.is_linked).links[0].from_node
    img = node.image
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)
    uv = np.empty(len(ob.data.loops) * 2, np.float32)
    ob.data.uv_layers.active.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    start = np.array([p.loop_start for p in ob.data.polygons])
    mid_uv = (uv[start] + uv[start + 1] + uv[start + 2]) / 3
    rgb = px[(np.clip(mid_uv[:, 1], 0, 1) * (h - 1)).astype(int), (np.clip(mid_uv[:, 0], 0, 1) * (w - 1)).astype(int), :3]
    return np.median(rgb[m], axis=0)


def flesh_mask(hu, sa, va, ce):
    return ((hu < 0.1) | (hu > 0.95)) & (sa > 0.2) & (sa < 0.75) & (va > 0.3)


man_materials(body)
skin_slot = next(i for i, m in enumerate(body.data.materials) if m.name.endswith("_skin"))
hu, sa, va, ce = face_data(body)
chest = flesh_mask(hu, sa, va, ce) & (ce[:, 2] > 1.2) & (np.abs(ce[:, 0]) < 0.14) & (ce[:, 1] < b_c.y + 0.02)
for i in np.nonzero(chest)[0]:
    body.data.polygons[int(i)].material_index = skin_slot
# measure both skins in the same height band, right at the seam
hu, sa, va, ce = face_data(head)
neck = flesh_mask(hu, sa, va, ce) & (ce[:, 1] < b_c.y) & (np.abs(ce[:, 0]) < 0.09) & (ce[:, 2] < chin)
seam = float(np.percentile(ce[neck, 2], 3))
head_col = skin_colour(head, lambda hu, sa, va, ce: flesh_mask(hu, sa, va, ce) & (ce[:, 1] < b_c.y) & (np.abs(ce[:, 0]) < 0.07) & (ce[:, 2] < seam + 0.05))
body_col = skin_colour(body, lambda hu, sa, va, ce: flesh_mask(hu, sa, va, ce) & (np.abs(ce[:, 0]) < 0.07) & (ce[:, 2] < seam + 0.01) & (ce[:, 2] > seam - 0.07))
print("SEAM", round(seam, 3), np.round(head_col, 3), np.round(body_col, 3))
ratio = np.clip(head_col / body_col, 0.7, 1.25)
print("SKIN ratio", np.round(ratio, 3))
skin_mat = next(m for m in body.data.materials if m.name.endswith("_skin"))
tree = skin_mat.node_tree
bsdf = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
source = bsdf.inputs["Base Color"].links[0].from_socket
mix = tree.nodes.new("ShaderNodeMix")
mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
mix.inputs[0].default_value = 1.0
mix.inputs[7].default_value = (*[float(v) ** 2.2 for v in ratio], 1.0)
tree.links.new(source, mix.inputs[6])
tree.links.new(mix.outputs[2], bsdf.inputs["Base Color"])

export("postava", [body, head, specs])
studio(Vector((0, 0, 0.92)), 1.9, (0.35, -1, 0.06), f"{folder}/render_postava.png", (900, 1400), 1.8)
studio(Vector((0, 0, 1.52)), 0.62, (0.0, -1, 0.02), f"{folder}/render_hlava_predek.png", (900, 900), 2.0)
studio(Vector((0, 0, 1.52)), 0.62, (0.9, -1, 0.05), f"{folder}/render_hlava_bok.png", (900, 900), 2.0)

if os.environ.get('NO_CAR'):
    sys.exit(0)
# ---------- car ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
car = raw_load(f"{folder}/auto_hp.glb")
car.name = "Car"
normalize([car], 1, 5.0)
car_materials(car)
add_sign(car)
export("auto", [car])
studio(Vector((0, 0, 0.75)), 5.0, (0.75, -1, 0.28), f"{folder}/render_auto.png")
studio(Vector((0, 0, 0.75)), 5.0, (-0.8, 1, 0.3), f"{folder}/render_auto_zezadu.png")
print("FINISHED")
