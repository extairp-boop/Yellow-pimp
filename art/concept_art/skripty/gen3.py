import json, os, shutil, sys, time, urllib.request

HOST = "http://127.0.0.1:8188"
COMFY_OUT = r"D:\AI\ComfyUI_windows_portable\ComfyUI\output"
DEST = sys.argv[1]

STYLE = ("Photorealistic cinematic photograph with a subtle painterly concept art finish, key art for a video game, "
         "one person standing right beside his own car, full body from head to shoes, whole car in frame, both clearly visible, rich colour grading. ")

JOBS = {
 "navrh_A_fialovy_gentleman": (1344, 896, STYLE +
   "A tall lanky fictional pimp taxi driver with a round face, thick sideburns and handlebar moustache, deep purple wide-lapel 1970s suit, "
   "yellow silk shirt, purple fedora with a yellow feather, amber aviators, golden cane. He leans on a long 1970s candy-yellow lowrider taxi "
   "with gold wire wheels, black vinyl roof and an illuminated roof sign reading \"YELLOW PIMP\". Neon-lit city street at night."),
 "navrh_B_teplakovy_frajer": (1344, 896, STYLE +
   "A slim young fictional street hustler with a shaggy brown mullet and thin moustache, cream tracksuit with thin vertical stripes, "
   "black tank top, two gold chains, dark paisley bandana in the pocket, navy sneakers. He sits against the hood of an aggressive retro "
   "widebody yellow muscle car taxi with a supercharger, gold deep-dish wheels and a black roof sign reading \"YELLOW PIMP\". Sunset boulevard."),
 "navrh_C_zluty_kral": (1344, 896, STYLE +
   "A big heavyset bald fictional pimp with a grey goatee and gold tooth, bright yellow three-piece suit, long white fur coat, black fedora "
   "with checkered band. He proudly opens the rear door of an extravagant stretched yellow taxi limousine with gold trim, purple underglow "
   "and a roof sign reading \"YELLOW PIMP\". Outside a glowing nightclub, wet asphalt."),
 "navrh_D_noir_mix": (1344, 896, STYLE +
   "A wiry middle-aged fictional pimp with long wavy black hair and pointed goatee, purple velvet blazer over a black tank top, cream pinstriped "
   "track pants, yellow-tinted glasses, leopard flat cap, white sneakers. He stands by the open driver door of a boxy 1980s pale-yellow luxury "
   "sedan taxi with huge chrome grille, checker band and a golden crown-shaped roof sign reading \"YELLOW PIMP\". Rainy downtown night, film noir."),
}


import re
OUTFITS = {'navrh_A_fialovy_gentleman': 'a black lace-up corset top, red leather mini skirt, fishnet stockings, black thigh-high boots and a white faux-fur jacket', 'navrh_B_teplakovy_frajer': 'a leopard-print crop top, black leather mini skirt, fishnet tights, red platform heels and a cropped red jacket', 'navrh_C_zluty_kral': 'a purple satin corset, short gold sequin skirt, black stockings, high stiletto heels and a fur stole', 'navrh_D_noir_mix': 'a red corset top, black vinyl mini skirt, fishnet stockings, patent leather thigh-high boots and an open black fur coat'}
for key in list(JOBS):
    w, h, text = JOBS.pop(key)
    text = text.replace("one person standing right beside his own car", "a man beside his own car and a woman walking past")
    text += (" In the foreground a gorgeous glamorous adult woman in her thirties, a courtesan, walks past wearing " + OUTFITS[key] +
             ". The man has turned his head over his shoulder to look back at her, lowering his glasses, impressed.")
    JOBS[key.replace("navrh", "ohlednuti")] = (w, h, text)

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
