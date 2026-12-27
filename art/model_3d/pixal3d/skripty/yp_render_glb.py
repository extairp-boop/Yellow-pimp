"""Import a GLB, print stats and render four views into one folder.
usage: blender --background --factory-startup --python yp_render_glb.py -- <glb> <out_prefix>"""
import math, sys
import bpy
from mathutils import Vector

glb, prefix = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
lo = Vector(map(min, zip(*pts)))
hi = Vector(map(max, zip(*pts)))
center, size = (lo + hi) / 2, max(hi - lo)
print("STATS triangles", sum(len(p.vertices) - 2 for o in meshes for p in o.data.polygons),
      "size", [round(v, 3) for v in hi - lo])
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x = scene.render.resolution_y = 768
scene.view_settings.view_transform = "Standard"
world = bpy.data.worlds.new("w")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.22, 0.23, 0.25, 1)
for rot, energy in (((50, 0, 30), 2.5), ((60, 0, -140), 1.5)):
    sun = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN"))
    sun.data.energy = energy
    sun.rotation_euler = [math.radians(a) for a in rot]
    scene.collection.objects.link(sun)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
cam.data.type = "ORTHO"
cam.data.ortho_scale = size * 1.15
scene.collection.objects.link(cam)
scene.camera = cam
# azimuth measured from the glTF front (-Y in Blender)
for name, az, el in (("predek", 0, 5), ("bok", 90, 5), ("zadek", 180, 5), ("tricetvrt", 40, 18)):
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam.location = center + d * size * 4
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = f"{prefix}_{name}.png"
    bpy.ops.render.render(write_still=True)
