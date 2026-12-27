"""Pixal3D multiview -> textured GLB, following ComfyUI's official template 3d_pixal3d_multi_views.
usage: yp_pixal.py <name> <out_dir> [upsample_resolution] [final_faces]"""
import json, os, shutil, sys, time, urllib.request

HOST = "http://127.0.0.1:8188"
ROOT = r"D:\AI\ComfyUI_windows_portable\ComfyUI"
VIEWS = r"C:\Users\extai\Desktop\ART yellow pimp\pohledy_v2\pro_pixal3d"
name, out_dir = sys.argv[1], sys.argv[2]
res = int(sys.argv[3]) if len(sys.argv) > 3 else 1024
faces = int(sys.argv[4]) if len(sys.argv) > 4 else 150000
os.makedirs(out_dir, exist_ok=True)

wf = {}


def node(key, class_type, **inputs):
    wf[key] = {"class_type": class_type, "inputs": inputs}


def ks(key, model, pos, neg, latent, seed, steps, cfg, scheduler):
    node(key, "KSampler", model=model, positive=pos, negative=neg, latent_image=latent, seed=seed, steps=steps,
         cfg=cfg, sampler_name="euler", scheduler=scheduler, denoise=1.0)


node("unet", "UNETLoader", unet_name="pixal3d\\pixal3d_multiview_int8_convrot.safetensors", weight_dtype="default")
node("clipv", "CLIPVisionLoader", clip_name="pixal3d\\dino_v3_L_naf_fp32.safetensors")
node("vae_s", "VAELoader", vae_name="pixal3d\\trellis_2_shape_vae_bf16.safetensors")
node("vae_t", "VAELoader", vae_name="pixal3d\\trellis_2_texture_vae_bf16.safetensors")
views = {}
for v in (sys.argv[5].split(",") if len(sys.argv) > 5 else ("front", "left", "back", "right")):
    fn = f"yp_px2_{name}_{v}.png"
    shutil.copy(os.path.join(VIEWS, f"{name}_{v}.png"), os.path.join(ROOT, "input", fn))
    node("img_" + v, "LoadImage", image=fn)
    views[v] = ["img_" + v, 0]
node("cond", "Pixal3DMultiViewConditioning", clip_vision_model=["clipv", 0], fov=20.0, **views)

# 1) coarse structure
node("o1", "CFGOverride", model=["unet", 0], cfg=1.0, start_percent=0.667, end_percent=1.0)
node("r1", "RescaleCFG", model=["o1", 0], multiplier=0.7)
node("m1", "ModelSamplingSD3", model=["r1", 0], shift=5.0)
node("empty", "EmptyTrellis2LatentStructure", batch_size=1)
ks("k1", ["m1", 0], ["cond", 0], ["cond", 1], ["empty", 0], 56, 12, 7.5, "normal")
node("voxel", "VaeDecodeStructureTrellis2", samples=["k1", 0], vae=["vae_s", 0], resolution="32")
# 2) shape
node("o2", "CFGOverride", model=["unet", 0], cfg=1.0, start_percent=0.769, end_percent=1.0)
node("r2", "RescaleCFG", model=["o2", 0], multiplier=0.5)
node("shape", "Trellis2ShapeStage", positive=["cond", 0], negative=["cond", 1], voxel=["voxel", 0])
ks("k2", ["r2", 0], ["shape", 0], ["shape", 1], ["shape", 2], 42, 20, 7.5, "normal")
node("up", "Trellis2UpsampleStage", positive=["shape", 0], negative=["shape", 1], shape_latent=["k2", 0],
     vae=["vae_s", 0], target_resolution=res)
ks("k3", ["r2", 0], ["up", 0], ["up", 1], ["up", 2], 42, 12, 7.5, "simple")
node("mesh", "VaeDecodeShapeTrellis", samples=["k3", 0], vae=["vae_s", 0])
# 3) texture
node("tex", "Trellis2TextureStage", positive=["up", 0], negative=["up", 1], shape_latent=["k3", 0])
ks("k4", ["unet", 0], ["tex", 0], ["tex", 1], ["tex", 2], 43, 12, 1.0, "normal")
node("colors", "VaeDecodeTextureTrellis", samples=["k4", 0], vae=["vae_t", 0], shape_subdivides=["mesh", 1])
# 4) clean the mesh, bake textures, save
node("remesh", "RemeshMesh", mesh=["mesh", 0], resolution=int(sys.argv[7]), sign_mode="solid",
     **{"sign_mode.fill": 20.0, "sign_mode.qef": False}, band=1.0, project_back=0.0, fix_poles=False,
     smooth_iters=20, drop_small_components=0.01, precluster_max_verts=20000000)
node("dec", "DecimateMesh", mesh=["remesh", 0], target_face_count=faces, placement_mode="midpoint")
node("sm", "MeshSmoothNormals", mesh=["dec", 0], crease_angle=180.0)
node("uv", "UnwrapMesh", mesh=["sm", 0], segmenter="pec", resolution=4096, padding=1, weld_distance=0.0002)
node("bake", "BakeTextureFromVoxel", mesh=["uv", 0], voxel_colors=["colors", 0], reference_mesh=["mesh", 0], texture_size=4096)
node("nrm", "BakeNormalMapFromMesh", low_poly=["uv", 0], high_poly=["remesh", 0], resolution=4096,
     cage_distance=0.05, ignore_backfaces=True)
node("apply", "ApplyTextureToMesh", mesh=["uv", 0], base_color=["bake", 0], metallic=["bake", 1],
     roughness=["bake", 2], normal_map=["nrm", 0])
node("file", "MeshToFile3D", mesh=["apply", 0])
node("save", "Save3DAdvanced", model_3d=["file", 0], filename_prefix=f"yellow_pimp/v2_{name}", viewport_state="",
     width=1024, height=1024)

start = time.time()
req = urllib.request.Request(HOST + "/prompt", json.dumps({"prompt": wf}).encode(), {"Content-Type": "application/json"})
try:
    pid = json.load(urllib.request.urlopen(req, timeout=120))["prompt_id"]
except urllib.error.HTTPError as e:
    sys.exit(e.read().decode()[:4000])
while True:
    try:
        with urllib.request.urlopen(HOST + "/history/" + pid, timeout=600) as r:
            hist = json.load(r)
    except TimeoutError:
        continue
    if pid in hist:
        break
    if time.time() - start > 5400:
        sys.exit("timeout")
    time.sleep(5)
if hist[pid]["status"]["status_str"] != "success":
    sys.exit(json.dumps(hist[pid]["status"])[-4000:])
# take the newest GLB this run wrote
folder = os.path.join(ROOT, "output", "yellow_pimp")
new = [os.path.join(folder, f) for f in os.listdir(folder) if f.startswith("v2_" + name) and f.endswith(".glb")]
glb = max(new, key=os.path.getmtime)
assert os.path.getmtime(glb) >= start - 5, "no new GLB written"
dest = os.path.join(out_dir, f"{name}_{sys.argv[6] if len(sys.argv) > 6 else 'pixal3d'}.glb")
shutil.copy(glb, dest)
print("DONE", dest, f"{(time.time() - start) / 60:.1f} min")
