import json, os, shutil, sys, time, urllib.request

HOST = "http://127.0.0.1:8188"
COMFY_OUT = r"D:\AI\ComfyUI_windows_portable\ComfyUI\output"
DEST = sys.argv[1]

CEL = ("Video game character concept art, stylish adult animation style, crisp ink linework, cel shading, "
       "full body from head to shoes, standing, plain warm light grey studio background, single character. ")
RENDER = ("Video game character concept art, stylized 3D render like a late-2000s console game, slightly exaggerated "
          "proportions, detailed materials, full body from head to shoes, plain dark grey studio background, single character. ")
CAR = ("Video game vehicle concept art, three-quarter front view of a single car, whole car in frame, "
       "polished digital painting, glossy reflections, ")

JOBS = {
 "postava_A_fialovy_gentleman": (832, 1216, CEL +
   "An original fictional pimp taxi driver, a tall lanky man with a round face, shaved sides, thick sideburns and a handlebar moustache. "
   "Deep purple wide-lapel 1970s suit, yellow silk shirt, purple wide-brim fedora with a yellow feather, amber aviator glasses, "
   "a golden cane with a tiny taxi-roof-sign as its handle, two-tone purple shoes. Confident smirk, tipping the hat."),
 "postava_B_teplakovy_frajer": (832, 1216, RENDER +
   "An original fictional street hustler taxi driver, a slim young man with a shaggy brown mullet, thin moustache and a crooked grin. "
   "Cream tracksuit with thin vertical stripes, unzipped jacket with sleeves pushed up, black tank top, two gold chains, "
   "a dark paisley bandana hanging from the pocket, navy sneakers with white laces, spinning car keys on one finger."),
 "postava_C_zluty_kral": (832, 1216, CEL +
   "An original fictional pimp taxi driver, a big heavyset man with a bald head, grey goatee and a gold tooth. "
   "Bright taxi-yellow three-piece suit, black shirt, long white fur coat with black-and-yellow checker lining, "
   "black fedora with a checkered band, many gold rings, white patent leather shoes. Arms open in a grand welcoming pose."),
 "postava_D_mix": (832, 1216, RENDER +
   "An original fictional pimp taxi driver, a wiry middle-aged man with long wavy black hair, a pointed goatee and a scar through one eyebrow. "
   "Purple velvet blazer with black lapels worn open over a black tank top, cream pinstriped track pants, gold chain, "
   "yellow-framed tinted glasses, leopard-print flat cap, white sneakers, leaning on a golden cane."),
 "auto_A_lowrider": (1344, 768, CAR +
   "a long 1970s American-style sedan turned into a pimp taxi, candy metallic yellow paint, lowrider stance, gold wire wheels with whitewall tyres, "
   "black vinyl roof, black checker stripe, gold grille, an illuminated roof sign reading \"YELLOW PIMP\", "
   "purple velvet interior, night city street with neon lights."),
 "auto_B_limuzina": (1344, 768, CAR +
   "an extravagant stretched yellow taxi limousine, chrome and gold trim, purple tinted windows, purple underglow, fur-trimmed dashboard visible, "
   "a golden hood ornament shaped like a crown, roof sign reading \"YELLOW PIMP\", wet asphalt outside a glowing nightclub."),
 "auto_C_muscle": (1344, 768, CAR +
   "an aggressive widebody retro muscle car built as a taxi, matte-and-gloss yellow paint, supercharger sticking out of the hood, "
   "side exhaust pipes, deep-dish gold wheels, leopard-print seats, black roof sign reading \"YELLOW PIMP\", sunset over a gritty boulevard."),
 "auto_D_boxy_80s": (1344, 768, CAR +
   "a boxy 1980s luxury sedan taxi with a huge chrome grille, pale banana yellow with gold pinstripes, checkered side band, "
   "curb feelers, white leather landau roof, big roof sign in the shape of a golden crown with the words \"YELLOW PIMP\", "
   "rainy downtown at night, film noir mood with neon."),
}

def workflow(name, w, h, text, seed):
    return {
      "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "z_image_turbo_int8_convrot.safetensors", "weight_dtype": "default"}},
      "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_4b_fp8_mixed.safetensors", "type": "lumina2"}},
      "3": {"class_type": "VAELoader", "inputs": {"vae_name": "ae.safetensors"}},
      "4": {"class_type": "ModelSamplingAuraFlow", "inputs": {"model": ["1", 0], "shift": 3.0}},
      "5": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["2", 0], "text": text}},
      "6": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["5", 0]}},
      "7": {"class_type": "EmptySD3LatentImage", "inputs": {"width": w, "height": h, "batch_size": 1}},
      "8": {"class_type": "KSampler", "inputs": {"model": ["4", 0], "positive": ["5", 0], "negative": ["6", 0], "latent_image": ["7", 0],
            "seed": seed, "steps": 8, "cfg": 1.0, "sampler_name": "res_multistep", "scheduler": "simple", "denoise": 1.0}},
      "9": {"class_type": "VAEDecode", "inputs": {"samples": ["8", 0], "vae": ["3", 0]}},
      "10": {"class_type": "SaveImage", "inputs": {"images": ["9", 0], "filename_prefix": "yellow_pimp/" + name}},
    }

def get(path):
    with urllib.request.urlopen(HOST + path, timeout=30) as r:
        return json.load(r)

for _ in range(120):
    try:
        get("/system_stats"); break
    except OSError:
        time.sleep(2)

os.makedirs(DEST, exist_ok=True)
for i, (name, (w, h, text)) in enumerate(JOBS.items()):
    body = json.dumps({"prompt": workflow(name, w, h, text, 1000 + i)}).encode()
    req = urllib.request.Request(HOST + "/prompt", body, {"Content-Type": "application/json"})
    pid = json.load(urllib.request.urlopen(req))["prompt_id"]
    deadline = time.time() + 600
    while True:
        hist = get("/history/" + pid)
        if pid in hist: break
        if time.time() > deadline: sys.exit("timeout " + name)
        time.sleep(2)
    if hist[pid]["status"]["status_str"] != "success":
        sys.exit(name + " failed: " + json.dumps(hist[pid]["status"])[:3000])
    img = hist[pid]["outputs"]["10"]["images"][0]
    shutil.copy(os.path.join(COMFY_OUT, img["subfolder"], img["filename"]), os.path.join(DEST, name + ".png"))
    print("ok", name, flush=True)
