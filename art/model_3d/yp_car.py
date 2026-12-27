"""Yellow Pimp muscle car blockout, built from the side view (768x512, 150 px = 1 m).
Run: blender --background --factory-startup --python yp_car.py -- <out_dir>
Front of the car is +X (Unreal forward), Z is up, units are metres."""
import math, os, sys
import bpy, bmesh
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def X(px): return (392 - px) / 150.0
def Z(py): return (408 - py) / 150.0


def mat(name, color, metal=0.0, rough=0.5, alpha=1.0, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["Alpha"].default_value = alpha
    if emit:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = emit
    if alpha < 1:
        m.surface_render_method = "BLENDED"
    return m


PAINT = mat("M_YellowPaint", (0.95, 0.55, 0.0), 0.25, 0.18)
CHROME = mat("M_Chrome", (0.75, 0.76, 0.78), 1.0, 0.12)
GOLD = mat("M_Gold", (0.80, 0.55, 0.12), 1.0, 0.22)
RUBBER = mat("M_Rubber", (0.012, 0.012, 0.012), 0.0, 0.75)
BLACK = mat("M_Black", (0.008, 0.008, 0.008), 0.0, 0.35)
GLASS = mat("M_Glass", (0.03, 0.05, 0.06), 0.0, 0.05, alpha=0.45)
LAMP = mat("M_Headlight", (0.8, 0.82, 0.85), 0.6, 0.08, emit=0.3)
RED = mat("M_Taillight", (0.5, 0.0, 0.0), 0.0, 0.15, emit=0.5)
AMBER = mat("M_Amber", (0.9, 0.25, 0.0), 0.0, 0.15, emit=0.4)
LEOPARD = mat("M_SeatLeopard", (0.45, 0.25, 0.06), 0.0, 0.8)
SIGNTEXT = mat("M_SignText", (1.0, 0.7, 0.0), 0.0, 0.4, emit=1.5)


def add(name, mesh, material, smooth=True):
    o = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(o)
    o.data.materials.append(material)
    if smooth:
        o.data.shade_smooth()
        o.data.set_sharp_from_angle(angle=math.radians(40))
    return o


def loft(name, sections, material, smooth=True):
    """Join closed cross sections (lists of 3D points with equal length) and cap both ends."""
    bm = bmesh.new()
    rings = [[bm.verts.new(p) for p in s] for s in sections]
    n = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return add(name, me, material, smooth)


def box(name, center, size, material, bevel=0.01, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect="EDGES")
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = add(name, me, material)
    o.location, o.rotation_euler = center, rot
    return o


def cyl(name, center, radius, depth, material, axis="Y", segments=40, bevel=0.008, radius2=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segments, radius1=radius,
                          radius2=radius if radius2 is None else radius2, depth=depth)
    if bevel:
        rim = [e for e in bm.edges if e.calc_face_angle(0) > 1.0]
        bmesh.ops.bevel(bm, geom=rim, offset=bevel, segments=2, affect="EDGES")
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = add(name, me, material)
    o.location = center
    o.rotation_euler = {"X": (0, math.pi / 2, 0), "Y": (math.pi / 2, 0, 0), "Z": (0, 0, 0)}[axis]
    return o


def tube(name, points, radius, material):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", radius, 4, True
    sp = cu.splines.new("POLY")
    sp.points.add(len(points) - 1)
    for p, co in zip(sp.points, points):
        p.co = (*co, 1)
    o = bpy.data.objects.new(name, cu)
    scene.collection.objects.link(o)
    cu.materials.append(material)
    return o


# ---------- lower body: (side view x, top y, bottom y, half width in metres)
STATIONS = [(40, 290, 338, .78), (48, 280, 346, .86), (65, 273, 355, .91), (100, 267, 366, .94), (162, 261, 372, .96),
            (230, 255, 376, .94), (290, 253, 376, .93), (380, 256, 376, .93), (470, 258, 376, .94), (540, 252, 374, .96),
            (600, 247, 368, .98), (660, 253, 358, .96), (715, 259, 350, .92), (742, 264, 340, .86)]


def body_section(px, top, bottom, w):
    x, zt, zb = X(px), Z(top), Z(bottom)
    half = [(w * .80, zb), (w * .95, zb + .05), (w, zb + .20), (w * 1.0, zt - .17), (w * .97, zt - .07),
            (w * .90, zt - .015), (w * .62, zt + .012), (w * .25, zt + .028)]
    return ([(x, y, z) for y, z in half] + [(x, -y, z) for y, z in reversed(half)])


body = loft("Body", [body_section(*s) for s in STATIONS], PAINT)

# wheel arches
WHEEL_X, WHEEL_Z, TYRE_R = (X(162), X(596)), Z(353), 0.365
for i, wx in enumerate(WHEEL_X):
    for side in (1, -1):
        cutter = cyl(f"cut{i}{side}", (wx, side * .93, WHEEL_Z), .435, .60, BLACK, bevel=0)
        mod = body.modifiers.new(f"arch{i}{side}", "BOOLEAN")
        mod.object, mod.operation, mod.solver = cutter, "DIFFERENCE", "EXACT"
        cutter.hide_render = cutter.hide_viewport = True
bpy.context.view_layer.objects.active = body
for mod in list(body.modifiers):
    bpy.ops.object.modifier_apply(modifier=mod.name)
for o in [o for o in scene.collection.objects if o.name.startswith("cut")]:
    bpy.data.objects.remove(o)

# ---------- greenhouse: glass shell, roof, pillars
BELT = 0.99
GH = [(292, 254), (325, 229), (358, 206), (395, 197), (445, 193), (515, 196), (565, 208), (608, 230), (650, 252)]


def gh_width(z):  # tumblehome: narrower towards the roof
    return .83 - (z - BELT) / (Z(193) - BELT) * .20


def gh_section(px, py, grow=0.0, floor=None):
    x, zt = X(px), Z(py) + grow
    zb = BELT - .02 if floor is None else floor
    zt = max(zt, zb + .012)
    wb, wt = gh_width(max(zb, BELT)) + grow, gh_width(zt) + grow
    return [(x, wb, zb), (x, wt + .015, zt - .05), (x, wt - .05, zt), (x, -wt + .05, zt),
            (x, -wt - .015, zt - .05), (x, -wb, zb)]


loft("Glass", [gh_section(*p) for p in GH], GLASS)
loft("Roof", [gh_section(px, py, .012, floor=Z(py) - .055) for px, py in GH[2:7]], PAINT)
for side in (1, -1):
    tube(f"PillarA{side}", [(X(293), side * .835, BELT), (X(358), side * (gh_width(Z(206)) + .01), Z(207))], .028, PAINT)
    tube(f"PillarB{side}", [(X(478), side * .835, BELT), (X(472), side * (gh_width(Z(196)) + .01), Z(198))], .022, BLACK)
    # fastback sail panel
    pts = [(X(528), side * .84, BELT - .01), (X(548), side * .66, Z(204)), (X(565), side * .655, Z(208)),
           (X(608), side * .73, Z(230)), (X(652), side * .84, BELT - .01)]
    bm = bmesh.new()
    face = bm.faces.new([bm.verts.new(p) for p in pts])
    ext = bmesh.ops.extrude_face_region(bm, geom=[face])
    bmesh.ops.translate(bm, vec=(0, side * .02, 0), verts=[v for v in ext["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("Sail")
    bm.to_mesh(me)
    bm.free()
    add(f"Sail{side}", me, PAINT, smooth=False)
    tube(f"Belt{side}", [(X(292), side * .845, BELT), (X(528), side * .85, BELT)], .012, CHROME)
    # door seams and handle
    for px in (272, 487):
        tube(f"Seam{px}{side}", [(X(px), side * .944, Z(262)), (X(px + 6), side * .946, Z(362))], .0045, BLACK)
    box(f"Handle{side}", (X(465), side * .955, Z(277)), (.19, .025, .03), CHROME)
    box(f"Mirror{side}", (X(318), side * .96, Z(243)), (.10, .17, .10), PAINT, .03)
    box(f"MirrorStem{side}", (X(322), side * .89, Z(255)), (.05, .10, .03), PAINT)
    box(f"Marker{side}", (X(75), side * .935, Z(305)), (.14, .02, .045), AMBER)
    # seats
    box(f"SeatBack{side}", (X(465), side * .36, 1.02), (.12, .42, .42), LEOPARD, .05)
    box(f"Headrest{side}", (X(468), side * .36, 1.28), (.09, .24, .14), LEOPARD, .04)

# ---------- wheels
for i, wx in enumerate(WHEEL_X):
    for side in (1, -1):
        y = side * .84
        n = f"Wheel_{'F' if i == 0 else 'R'}{'L' if side > 0 else 'R'}"
        cyl(n + "_Tyre", (wx, y, WHEEL_Z), TYRE_R, .29, RUBBER, bevel=.07)
        out = y + side * .146
        cyl(n + "_Lip", (wx, out, WHEEL_Z), .258, .02, CHROME)
        cyl(n + "_Dish", (wx, out + side * .006, WHEEL_Z), .225, .02, BLACK)
        for k in range(5):
            a = math.radians(90 + k * 72)
            box(f"{n}_Spoke{k}", (wx + math.cos(a) * .12, out + side * .022, WHEEL_Z + math.sin(a) * .12),
                (.21, .03, .072), GOLD, .012, rot=(0, -a, 0))
        cyl(n + "_Hub", (wx, out + side * .035, WHEEL_Z), .075, .05, GOLD)
        cyl(n + "_Cap", (wx, out + side * .066, WHEEL_Z), .032, .025, CHROME)

# ---------- front end
NOSE = X(40)
for side in (1, -1):
    box(f"Grille{side}", (NOSE + .012, side * .40, Z(307)), (.03, .66, .21), BLACK, .02)
    for k in range(5):
        box(f"GrilleBar{side}{k}", (NOSE + .032, side * .40, Z(307) - .07 + k * .035), (.008, .62, .006), CHROME, 0)
    for k, yy in enumerate((.66, .48)):
        cyl(f"HeadRing{side}{k}", (NOSE + .035, side * yy, Z(307)), .087, .03, CHROME, "X")
        cyl(f"HeadLamp{side}{k}", (NOSE + .052, side * yy, Z(307)), .068, .02, LAMP, "X", bevel=.009)
    cyl(f"FogLamp{side}", (NOSE + .03, side * .55, Z(346)), .04, .03, AMBER, "X")
tube("BumperFront", [(X(58), .92, Z(327)), (X(30), .80, Z(328)), (X(24), 0, Z(330)), (X(30), -.80, Z(328)),
                     (X(58), -.92, Z(327))], .045, CHROME)
box("Splitter", (X(62), 0, Z(357)), (.24, 1.45, .07), BLACK, .02)

# ---------- rear end
TAIL = X(742)
box("TailPanel", (TAIL - .012, 0, Z(292)), (.03, 1.50, .16), BLACK, .02)
for side in (1, -1):
    for k in range(2):
        box(f"TailLamp{side}{k}", (TAIL - .032, side * (.62 - k * .21), Z(292)), (.025, .17, .11), RED, .015)
    cyl(f"Exhaust{side}", (X(738), side * .55, Z(350)), .045, .26, CHROME, "X")
tube("BumperRear", [(X(722), .93, Z(315)), (X(746), .84, Z(316)), (X(750), 0, Z(316)), (X(746), -.84, Z(316)),
                    (X(722), -.93, Z(315))], .042, CHROME)
box("Spoiler", (X(728), 0, Z(256)), (.20, 1.62, .035), PAINT, .012, rot=(0, math.radians(8), 0))

# ---------- supercharger on the hood (side view x 165..232, y 213..257)
bx = X(197)
box("BlowerBase", (bx, 0, Z(253)), (.44, .40, .07), BLACK, .02)
box("BlowerBlock", (bx, 0, Z(243)), (.34, .28, .12), CHROME, .03)
cyl("BlowerDrum", (bx, 0, Z(229)), .075, .40, CHROME, "X")
for k in range(7):
    cyl(f"BlowerRib{k}", (bx - .16 + k * .053, 0, Z(229)), .083, .012, CHROME, "X", bevel=.003)
for side in (1, -1):
    for k in range(4):
        x0 = bx - .12 + k * .08
        tube(f"Runner{side}{k}", [(x0, side * .08, Z(238)), (x0, side * .19, Z(236)), (x0, side * .21, Z(256))], .018, CHROME)
for yy in (-.11, .11):
    cyl(f"Stack{yy}", (bx + .02, yy, Z(215)), .095, .40, CHROME, "X")
    cyl(f"StackHole{yy}", (bx + .222, yy, Z(215)), .072, .012, BLACK, "X", bevel=0)

# ---------- roof sign
sx, sz = X(406), Z(180)


def sign_ring(dz, half_len, half_w):
    return [(sx + half_len, half_w, sz + dz), (sx - half_len, half_w, sz + dz),
            (sx - half_len, -half_w, sz + dz), (sx + half_len, -half_w, sz + dz)]


loft("Sign", [sign_ring(-.085, .17, .50), sign_ring(.095, .10, .46)], BLACK, smooth=False)
for name, face, turn in (("SignTextFront", 1, math.pi / 2), ("SignTextRear", -1, -math.pi / 2)):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body, cu.align_x, cu.align_y, cu.size, cu.extrude = "YELLOW PIMP", "CENTER", "CENTER", .118, .004
    font = r"C:\Windows\Fonts\ariblk.ttf"
    if os.path.exists(font):
        cu.font = bpy.data.fonts.load(font)
    t = bpy.data.objects.new(name, cu)
    scene.collection.objects.link(t)
    cu.materials.append(SIGNTEXT)
    tilt = math.atan2(.07, .18)
    t.location = (sx + face * .142, 0, sz + .002)
    t.rotation_euler = (math.pi / 2 - tilt, 0, turn)

# ---------- turn curves and text into meshes, parent everything, save, export
for o in scene.collection.objects:
    o.select_set(o.type in {"CURVE", "FONT"})
bpy.context.view_layer.objects.active = next(o for o in scene.collection.objects if o.type in {"CURVE", "FONT"})
bpy.ops.object.convert(target="MESH")
parts = [o for o in scene.collection.objects if o.type == "MESH"]
root = bpy.data.objects.new("YellowPimp_Car", None)
scene.collection.objects.link(root)
for o in parts:
    o.parent = root
os.makedirs(OUT, exist_ok=True)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "YellowPimp_auto.fbx"), use_selection=True,
                         object_types={"MESH", "EMPTY"}, apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="FACE")
tris = sum(len(p.vertices) - 2 for o in parts for p in o.data.polygons)

# ---------- studio and preview renders
floor = box("StudioFloor", (0, 0, -.03), (40, 40, .04), mat("M_Floor", (.45, .46, .48), 0, .6), 0)
world = bpy.data.worlds.new("w")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (.55, .58, .62, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = .8
for loc, energy in (((4, -3, 5), 350), ((-4, 3, 4), 250), ((1, 5, 3), 150)):
    light = bpy.data.lights.new("a", "AREA")
    light.energy, light.size = energy, 4
    o = bpy.data.objects.new("a", light)
    scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = Vector((-loc[0], -loc[1], .5 - loc[2])).to_track_quat("-Z", "Y").to_euler()
cam = bpy.data.cameras.new("cam")
cam_o = bpy.data.objects.new("cam", cam)
scene.collection.objects.link(cam_o)
scene.camera = cam_o
scene.render.engine = "BLENDER_EEVEE"
scene.render.resolution_x, scene.render.resolution_y = 960, 640
for name, pos, lens in (("34", (6.2, -5.0, 2.3), 62), ("bok", (0, -10.5, 1.0), 72), ("predek", (10, 0, 1.2), 90),
                        ("zadek", (-7.0, 5.0, 2.4), 62)):
    cam.lens = lens
    cam_o.location = pos
    cam_o.rotation_euler = (Vector((0, 0, .72)) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = os.path.join(OUT, f"render_{name}.png")
    bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "YellowPimp_auto.blend"))
print("DONE triangles", tris, "objects", len(parts))
