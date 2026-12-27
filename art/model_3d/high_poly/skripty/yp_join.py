"""Join the head (with glasses) onto the new hairless body, render and export.
usage: blender --background --factory-startup --python yp_join.py -- <high_poly dir> <height ratio>"""
import math, os, sys
import numpy as np
import bpy, bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

folder, ratio = sys.argv[sys.argv.index("--") + 1:]
here = os.path.dirname(os.path.abspath(__file__))
# head preparation, fitting landmarks, helpers and studio are the ones already proven in yp_merge.py
src = open(os.path.join(here, "yp_merge.py"), encoding="utf-8").read()
exec(src[src.index("def take("):src.index("# remove the old head and the old hair from the body")])
# from here `head`, `specs` and `body` (the OLD body, only used to place the head) exist
bpy.data.objects.remove(body)

body = raw_load(f"{folder}/telo_hp.glb")
body.name = "Body"
normalize([body], 2, 1.8 * float(ratio))


# the new body was generated with the same framing as the old one, so the head stays where it was fitted;
# face profiles differ by less than 1 cm
delta = Vector((0, 0, 0.008))
shift = Matrix.Translation(delta)
for o in (head, specs):
    o.data.transform(shift)
    o.data.update()
b_c = b_c + delta
cut = min(v.co.z for v in head.data.vertices if abs(v.co.x - b_c.x) < 0.04 and v.co.y < b_c.y)
band = 0.04
print("PLACE cut", round(cut, 3), "body top", round(1.8 * float(ratio), 3))

# keep the new body's own neck, drop only the bald head and its chin
c = np.array([p.center for p in body.data.polygons])
delete_faces(body, (np.abs(c[:, 0]) < 0.2) & ((c[:, 2] > 1.565) | ((c[:, 2] > 1.515) & (c[:, 1] < b_c.y - 0.055)) | ((c[:, 2] > 1.522) & (np.abs(c[:, 0] - b_c.x) > 0.048))))
drop_crumbs(body, 2500)
man_materials(body)

# skin: whole chest and neck of the body gets the skin material, tone matched to the head at the seam
skin_slot = next(i for i, m in enumerate(body.data.materials) if m.name.endswith("_skin"))


def flesh_mask(hu, sa, va, ce):
    return ((hu < 0.1) | (hu > 0.95)) & (sa > 0.15) & (sa < 0.75) & (va > 0.3)


hu, sa, va, ce = face_data(body)
for i in np.nonzero(flesh_mask(hu, sa, va, ce) & (ce[:, 2] > 1.2) & (np.abs(ce[:, 0]) < 0.14))[0]:
    body.data.polygons[int(i)].material_index = skin_slot


def skin_colour(ob, mask_fn):
    tree = ob.data.materials[0].node_tree
    node = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].links[0].from_node
    while node.type != "TEX_IMAGE":
        node = next(i for i in node.inputs if i.is_linked).links[0].from_node
    w, h = node.image.size
    px = np.empty(w * h * 4, np.float32)
    node.image.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)
    uv = np.empty(len(ob.data.loops) * 2, np.float32)
    ob.data.uv_layers.active.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    start = np.array([p.loop_start for p in ob.data.polygons])
    mid_uv = (uv[start] + uv[start + 1] + uv[start + 2]) / 3
    rgb = px[(np.clip(mid_uv[:, 1], 0, 1) * (h - 1)).astype(int), (np.clip(mid_uv[:, 0], 0, 1) * (w - 1)).astype(int), :3]
    m = mask_fn(*face_data(ob))
    return np.median(rgb[m], axis=0)


head_col = skin_colour(head, lambda hu, sa, va, ce: flesh_mask(hu, sa, va, ce) & (np.abs(ce[:, 0]) < 0.05) & (ce[:, 1] < b_c.y) & (ce[:, 2] < cut + 0.05))
body_col = skin_colour(body, lambda hu, sa, va, ce: flesh_mask(hu, sa, va, ce) & (np.abs(ce[:, 0]) < 0.05) & (ce[:, 2] < cut + 0.01) & (ce[:, 2] > cut - 0.07))
assert np.isfinite(head_col).all() and np.isfinite(body_col).all(), (head_col, body_col)
tone = np.clip(head_col / body_col, 0.4, 1.3)
print("SKIN ratio", np.round(tone, 3))
tree = body.data.materials[skin_slot].node_tree
bsdf = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
source = bsdf.inputs["Base Color"].links[0].from_socket
mix = tree.nodes.new("ShaderNodeMix")
mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
mix.inputs[0].default_value = 1.0
mix.inputs[7].default_value = (*[float(v) ** 2.2 for v in tone], 1.0)
tree.links.new(source, mix.inputs[6])
tree.links.new(mix.outputs[2], bsdf.inputs["Base Color"])

# lower neck of the head: same skin material, then laid onto the body's neck all the way round
hu, sa, va, ce = face_data(head)
skin_i = next(i for i, m in enumerate(head.data.materials) if m.name.endswith("_skin"))
idx = np.array([p.material_index for p in head.data.polygons])
idx[(ce[:, 2] < cut + 0.06) & (np.abs(ce[:, 0]) < 0.075) & flesh_mask(hu, sa, va, ce)] = skin_i
head.data.polygons.foreach_set("material_index", idx.astype(np.int32))
head.data.update()
c = np.array([p.center for p in head.data.polygons])
low = (idx == skin_i) & (c[:, 2] < 1.522 + 0.045 * np.clip((c[:, 1] - (b_c.y - 0.09)) / 0.09, 0, 1)) & (np.abs(c[:, 0]) < 0.09) & (c[:, 1] < b_c.y + 0.05)
print("NECK removed", int(low.sum()))
delete_faces(head, low)
drop_crumbs(head, 800)

# jacket: one even velvet, the generated texture had grey patches and a dark band
velvet = bpy.data.materials.new("jacket_velvet")
velvet.use_nodes = True
v = velvet.node_tree.nodes["Principled BSDF"]
v.inputs["Base Color"].default_value = (0.045, 0.008, 0.11, 1)
v.inputs["Roughness"].default_value = 0.8
v.inputs["Sheen Weight"].default_value = 0.6
v.inputs["Sheen Roughness"].default_value = 0.35
v.inputs["Sheen Tint"].default_value = (0.35, 0.08, 0.6, 1)
body.data.materials.append(velvet)
hue, sat, val, c = face_data(body)
idx_b = np.array([p.material_index for p in body.data.polygons])
purple = (hue > 0.66) & (hue < 0.95) & (sat > 0.25)
jacket = (c[:, 2] > 0.95) & (c[:, 2] < 1.56) & (idx_b != skin_slot) & (purple | (np.abs(c[:, 0]) > 0.125) | (c[:, 1] > b_c.y + 0.02))
idx_b[jacket] = len(body.data.materials) - 1
# hem and cuffs below the waist: dark or purple cloth that is not the belt in the middle of the front
jacket = jacket | ((c[:, 2] > 0.80) & (c[:, 2] <= 0.95) & (idx_b != skin_slot) & (purple | ((val < 0.35) & ((np.abs(c[:, 0]) > 0.13) | (c[:, 1] > b_c.y + 0.03)))))
idx_b[jacket] = len(body.data.materials) - 1


def plain(name, colour, rough):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n = m.node_tree.nodes["Principled BSDF"]
    n.inputs["Base Color"].default_value = (*colour, 1)
    n.inputs["Roughness"].default_value = rough
    body.data.materials.append(m)
    return len(body.data.materials) - 1


flesh_px = (idx_b == skin_slot)
# the top wins over the jacket in the middle of the front, whatever colour the texture had there
top = ~flesh_px & (c[:, 2] > 1.02) & (c[:, 2] < 1.43) & (np.abs(c[:, 0]) < 0.078) & (c[:, 1] < b_c.y) & ((val < 0.45) | purple)
idx_b[top] = plain("tank_top", (0.006, 0.005, 0.007), 0.75)
# pale specks on the upper chest belong to the skin
flesh_px = flesh_px | ((c[:, 2] > 1.43) & (c[:, 2] < 1.53) & (np.abs(c[:, 0]) < 0.07) & (c[:, 1] < b_c.y) & ~purple & (val > 0.45))
cheek = skin_colour(head, lambda hu, sa, va, ce: flesh_mask(hu, sa, va, ce) & (np.abs(ce[:, 0] - b_c.x) < 0.06) & (ce[:, 1] < b_c.y - 0.04) & (ce[:, 2] > 1.58) & (ce[:, 2] < 1.66))
bare = plain("neck_skin", tuple(float(x) ** 2.2 for x in cheek * 0.92), 0.55)
idx_b[flesh_px] = bare
n = body.data.materials[bare].node_tree.nodes["Principled BSDF"]
n.inputs["Subsurface Weight"].default_value = 0.35
n.inputs["Subsurface Scale"].default_value = 0.006
print("TOP faces", int(top.sum()), "cheek", np.round(cheek, 2))
body.data.polygons.foreach_set("material_index", idx_b.astype(np.int32))
body.data.update()
print("JACKET faces", int(jacket.sum()))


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


export("postava_v2", [body, head, specs])
studio(Vector((0, 0, 0.92)), 1.9, (0.35, -1, 0.06), f"{folder}/v2_postava.png", (900, 1400), 1.8)
studio(Vector((0, 0, 1.52)), 0.62, (0.0, -1, 0.02), f"{folder}/v2_hlava_predek.png", (900, 900), 2.0)
studio(Vector((0, 0, 1.52)), 0.62, (0.9, -1, 0.05), f"{folder}/v2_hlava_bok.png", (900, 900), 2.0)
studio(Vector((0, 0, 1.50)), 0.62, (-0.4, 1, 0.1), f"{folder}/v2_hlava_zezadu.png", (900, 900), 2.0)
print("FINISHED")
