"""Scale the Pixal3D meshes to real size, add the roof sign to the car, export FBX for Unreal.
usage: blender --background --factory-startup --python yp_finish.py -- <dir>"""
import math, sys
import bpy
from mathutils import Matrix, Vector

folder = sys.argv[sys.argv.index("--") + 1]


def material(name, color, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = color
    b.inputs["Roughness"].default_value = 0.4
    if emit:
        b.inputs["Emission Color"].default_value = color
        b.inputs["Emission Strength"].default_value = emit
    return m


def load(glb):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=glb)
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    for o in meshes:  # flatten hierarchy into world-space vertex data
        mw = o.matrix_world.copy()
        o.parent = None
        o.data.transform(mw)
        o.matrix_world = Matrix.Identity(4)
    return meshes


def normalize(meshes, axis, metres):
    pts = [v.co for o in meshes for v in o.data.vertices]
    lo = Vector(map(min, zip(*pts)))
    hi = Vector(map(max, zip(*pts)))
    s = metres / (hi - lo)[axis]
    shift = Vector((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z))  # stand on the ground, centred
    for o in meshes:
        o.data.transform(Matrix.Scale(s, 4) @ Matrix.Translation(shift))


def add_sign(car):
    bpy.context.view_layer.update()
    # roof = highest surface in the middle third of the car (the blower sits further forward)
    zs = [v.co for v in car.data.vertices if abs(v.co.x) < 0.3 and -0.6 < v.co.y < 1.2]
    top = max(zs, key=lambda c: c.z)
    roof_y = sum(c.y for c in zs if c.z > top.z - 0.04) / sum(1 for c in zs if c.z > top.z - 0.04)
    w, d, h = 1.05, 0.22, 0.2
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, roof_y, top.z + h / 2 - 0.045))
    box = bpy.context.object
    box.name = "RoofSign"
    box.scale = (w, d, h)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    box.data.materials.append(material("sign_black", (0.01, 0.01, 0.01, 1)))
    yellow = material("sign_yellow", (1.0, 0.72, 0.0, 1), emit=1.0)
    parts = [box]
    for side, turn in ((-1, 0), (1, 180)):
        cu = bpy.data.curves.new("t", "FONT")
        cu.body = "YELLOW PIMP"
        cu.align_x = cu.align_y = "CENTER"
        cu.size = 0.13
        cu.extrude = 0.004
        ob = bpy.data.objects.new("text", cu)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = (0, roof_y + side * (d / 2 + 0.004), box.location.z)
        ob.rotation_euler = (math.radians(90), 0, math.radians(turn))
        bpy.context.view_layer.update()
        if ob.dimensions.x > w * 0.92:
            ob.scale *= w * 0.92 / ob.dimensions.x
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.convert(target="MESH")
        ob.data.materials.append(yellow)
        parts.append(ob)
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = box
    bpy.ops.object.join()


def export(name):
    bpy.ops.file.pack_all()
    bpy.ops.export_scene.fbx(filepath=f"{folder}/YellowPimp_{name}.fbx", path_mode="COPY", embed_textures=True,
                             mesh_smooth_type="FACE", add_leaf_bones=False)
    bpy.ops.export_scene.gltf(filepath=f"{folder}/YellowPimp_{name}.glb", export_format="GLB")


car = load(f"{folder}/auto_pixal3d.glb")
normalize(car, 1, 5.0)
add_sign(car[0])
export("auto")
man = load(f"{folder}/postava_pixal3d.glb")
normalize(man, 2, 1.8)
export("postava")
print("FINISHED")
