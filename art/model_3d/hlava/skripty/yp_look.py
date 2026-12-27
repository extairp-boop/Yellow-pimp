"""Real size, per-surface PBR materials, ray traced studio renders and GLB/FBX export.
usage: blender --background --factory-startup --python yp_look.py -- <dir>   (dir holds test/<name>_t3_1536.glb)"""
import math, os, sys
import numpy as np
import bpy
from mathutils import Vector

folder = sys.argv[sys.argv.index("--") + 1]
here = os.path.dirname(os.path.abspath(__file__))
# reuse loading, scaling and the roof sign from the first finishing script
src = open(os.path.join(here, "yp_finish.py"), encoding="utf-8").read()
helpers = src[src.index("def material("):src.index("def export(")]
from mathutils import Matrix
exec(helpers.replace("top.z + h / 2 - 0.01", "top.z + h / 2 - 0.045"))


def face_data(ob):
    """Per-face HSV sampled from the base colour texture, plus face centres."""
    me = ob.data
    tree = me.materials[0].node_tree
    bsdf = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
    node = bsdf.inputs["Base Color"].links[0].from_node
    while node.type != "TEX_IMAGE":
        node = next(i for i in node.inputs if i.is_linked).links[0].from_node
    img = node.image
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)
    uv = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers.active.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    start = np.array([p.loop_start for p in me.polygons])
    mid = (uv[start] + uv[start + 1] + uv[start + 2]) / 3
    rgb = px[(np.clip(mid[:, 1], 0, 1) * (h - 1)).astype(int), (np.clip(mid[:, 0], 0, 1) * (w - 1)).astype(int), :3]
    mx, mn = rgb.max(1), rgb.min(1)
    d = np.maximum(mx - mn, 1e-6)
    r, g, b = rgb.T
    hue = np.where(mx == r, (g - b) / d % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) / 6
    sat = (mx - mn) / np.maximum(mx, 1e-6)
    cen = np.array([p.center for p in me.polygons])
    return hue, sat, mx, cen


def variant(ob, name, **values):
    """Copy of the textured material with some inputs replaced by constants."""
    m = ob.data.materials[0].copy()
    m.name = f"{ob.name}_{name}"
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    for key, val in values.items():
        sock = bsdf.inputs[key.replace("_", " ")]
        for link in list(sock.links):
            m.node_tree.links.remove(link)
        sock.default_value = val
    ob.data.materials.append(m)
    return len(ob.data.materials) - 1


def assign(ob, masks):
    idx = np.zeros(len(ob.data.polygons), np.int32)
    for slot, mask in masks:
        idx[mask] = slot
        print("MAT", ob.data.materials[slot].name, int(mask.sum()))
    ob.data.polygons.foreach_set("material_index", idx)
    ob.data.update()


def car_materials(ob):
    hue, sat, val, c = face_data(ob)
    x, y, z = c.T
    H = z.max()
    wheel = np.zeros(len(z), bool)
    low = z < 0.04
    for side in (y < 0, y >= 0):
        wy = np.median(y[low & side])
        wheel |= (np.hypot(y - wy, z - 0.39) < 0.42) & (np.abs(x) > 0.6 * np.abs(x).max())
    yellow = (hue > 0.08) & (hue < 0.19) & (sat > 0.45) & (val > 0.3)
    dark = val < 0.28
    base = variant(ob, "base", Metallic=0.0, Roughness=0.5)
    paint = variant(ob, "paint", Metallic=0.15, Roughness=0.3, Coat_Weight=1.0, Coat_Roughness=0.02)
    gold = variant(ob, "gold", Metallic=1.0, Roughness=0.2)
    chrome = variant(ob, "chrome", Metallic=1.0, Roughness=0.1)
    glass = variant(ob, "glass", Metallic=0.0, Roughness=0.02, IOR=1.52, Coat_Weight=1.0, Coat_Roughness=0.0)
    rubber = variant(ob, "rubber", Metallic=0.0, Roughness=0.85)
    lens = variant(ob, "lens", Metallic=0.0, Roughness=0.05, Coat_Weight=1.0)
    red = ((hue < 0.04) | (hue > 0.95)) & (sat > 0.6) & (val > 0.3)
    assign(ob, [(base, np.ones(len(z), bool)), (paint, yellow & ~wheel), (gold, yellow & wheel),
                (chrome, (sat < 0.22) & (val > 0.35)), (glass, dark & (z > 0.62 * H) & ~wheel),
                (rubber, dark & wheel), (lens, red)])


def man_materials(ob):
    hue, sat, val, c = face_data(ob)
    z = c[:, 2]
    H = z.max()
    purple = (hue > 0.7) & (hue < 0.93) & (sat > 0.3)
    skin = ((hue < 0.09) | (hue > 0.97)) & (sat > 0.2) & (sat < 0.7) & (val > 0.3) & (((z > 0.8 * H) & (z < 0.92 * H)) | ((z > 0.42 * H) & (z < 0.52 * H)))
    hair = (val < 0.2) & (z > 0.8 * H)
    cloth = variant(ob, "cloth", Metallic=0.0, Roughness=0.8)
    velvet = variant(ob, "velvet", Metallic=0.0, Roughness=0.75, Sheen_Weight=0.6, Sheen_Roughness=0.35,
                     Sheen_Tint=(0.35, 0.08, 0.6, 1.0))
    flesh = variant(ob, "skin", Metallic=0.0, Roughness=0.48, Subsurface_Weight=0.35, Subsurface_Scale=0.006)
    locks = variant(ob, "hair", Metallic=0.0, Roughness=0.4)
    shoes = variant(ob, "shoes", Metallic=0.0, Roughness=0.35, Coat_Weight=0.4)
    assign(ob, [(cloth, np.ones(len(z), bool)), (velvet, purple), (flesh, skin), (locks, hair), (shoes, z < 0.055 * H)])


def studio(target, size, view_dir, out, res=(1600, 900), exposure=0.8):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for dev in prefs.devices:
        dev.use = dev.type == "OPTIX"
    scene.cycles.device = "GPU"
    scene.cycles.samples = 160
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.view_settings.exposure = exposure
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    world = bpy.data.worlds.new("w")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.05, 0.055, 0.065, 1)
    extra = []
    bpy.ops.mesh.primitive_plane_add(size=200)
    floor = bpy.context.object
    floor.data.materials.append(material("floor", (0.035, 0.035, 0.04, 1)))
    floor.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.22
    extra.append(floor)
    for pos, power, width, color in (((-1.0, -1.0, 1.3), 55, 1.0, (1, 0.93, 0.85)), ((1.3, -0.3, 0.6), 22, 0.7, (0.8, 0.87, 1)),
                                     ((0.3, 1.2, 0.9), 45, 0.5, (1, 0.75, 0.5)), ((0.0, 0.0, 1.7), 30, 1.4, (1, 1, 1))):
        lamp = bpy.data.lights.new("a", "AREA")
        lamp.energy, lamp.size, lamp.color = power * size * size / 4, width * size, color
        ob = bpy.data.objects.new("a", lamp)
        ob.location = target + Vector(pos) * size
        ob.rotation_euler = (target - ob.location).to_track_quat("-Z", "Y").to_euler()
        scene.collection.objects.link(ob)
        extra.append(ob)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    cam.data.lens = 70
    scene.collection.objects.link(cam)
    scene.camera = cam
    extra.append(cam)
    d = Vector(view_dir).normalized()
    cam.location = target + d * size * (2.15 if res[0] > res[1] else 3.3)
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = out
    bpy.ops.render.render(write_still=True)
    for ob in extra:
        bpy.data.objects.remove(ob)


def export(name):
    bpy.ops.file.pack_all()
    bpy.ops.export_scene.gltf(filepath=f"{folder}/YellowPimp_{name}.glb", export_format="GLB")
    bpy.ops.export_scene.fbx(filepath=f"{folder}/YellowPimp_{name}.fbx", path_mode="COPY", embed_textures=True,
                             mesh_smooth_type="FACE", add_leaf_bones=False)


car = load(f"{folder}/test/auto_t3_1536.glb")
normalize(car, 1, 5.0)
car_materials(car[0])
add_sign(car[0])
export("auto")
studio(Vector((0, 0, 0.75)), 5.0, (0.75, -1, 0.28), f"{folder}/render_auto.png")
studio(Vector((0, 0, 0.75)), 5.0, (-0.8, 1, 0.3), f"{folder}/render_auto_zezadu.png")
man = load(f"{folder}/test/postava_t3_1536.glb")
normalize(man, 2, 1.8)
man_materials(man[0])
export("postava")
studio(Vector((0, 0, 0.92)), 1.9, (0.35, -1, 0.06), f"{folder}/render_postava.png", (900, 1400), 1.8)
studio(Vector((0, 0, 1.6)), 0.6, (0.2, -1, 0.02), f"{folder}/render_hlava.png", (900, 900), 1.8)
print("FINISHED")
