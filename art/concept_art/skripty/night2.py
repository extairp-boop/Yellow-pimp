import json, os, shutil, sys, time, urllib.request
HOST="http://127.0.0.1:8188"; ROOT=r"D:\AI\ComfyUI_windows_portable\ComfyUI"; dest=sys.argv[1]
BASE=("t3chnic4lly cinematic video game key art, high-end game cover render with a painterly concept art finish, dramatic low camera angle, night, "
 "neon pink, cyan and purple rim lights, wet reflective asphalt, light rain, steam, intensely saturated colours. ")
MAN=("A wiry middle-aged pimp taxi driver with long wavy black hair and goatee, purple velvet blazer, black tank top, cream pinstriped trousers, "
 "leopard flat cap, yellow tinted glasses pulled down his nose, white sneakers")
WOMAN=("a stunning sexy adult blonde woman in her thirties with long glamorous platinum hair, tight red satin corset, short black vinyl mini skirt, "
 "fishnet stockings, black patent thigh-high boots, bare shoulders and arms, no coat, confident hip-swaying walk")
CAR=("a boxy 1980s luxury taxi in deeply saturated bright taxi yellow, huge chrome grille, black and white checker stripe, golden crown roof sign "
 "reading \"YELLOW PIMP\"")
SCENES=[
 f"{MAN}, stands by the open door of {CAR}. In the foreground {WOMAN} has just walked past him. He twists his head sharply over his shoulder, staring after her with raised eyebrows.",
 f"Side view. {MAN}, leans on {CAR} facing left, his head turned fully to the right, gawking at {WOMAN}, who walks away to the right and glances back at him with a smile.",
 f"View from behind {WOMAN}, seen from the back and side as she strolls past in the foreground. Beyond her {MAN}, beside {CAR}, turns his head to follow her, mouth open in admiration.",
 f"Wide shot. {WOMAN} struts in front of {CAR}. {MAN}, has walked the opposite way and stops mid-step, looking back over his shoulder at her.",
]
SCENES=[s+" A second gorgeous adult woman in her thirties with long wavy red hair, in a black corset top, sits inside the taxi on the seat, clearly visible through the open window, smiling at the viewer." for s in SCENES]
def get(p):
    with urllib.request.urlopen(HOST+p,timeout=30) as r: return json.load(r)
for n,scene in enumerate(SCENES,1):
    wf={
    "1":{"class_type":"UNETLoader","inputs":{"unet_name":"z_image_turbo_int8_convrot.safetensors","weight_dtype":"default"}},
    "11":{"class_type":"LoraLoaderModelOnly","inputs":{"model":["1",0],"lora_name":"technically_color\\Technically_Color_Z_Image_Turbo_v1_renderartist_2000.safetensors","strength_model":0.55}},
    "2":{"class_type":"CLIPLoader","inputs":{"clip_name":"qwen_3_4b_fp8_mixed.safetensors","type":"lumina2"}},
    "3":{"class_type":"VAELoader","inputs":{"vae_name":"ae.safetensors"}},
    "4":{"class_type":"ModelSamplingAuraFlow","inputs":{"model":["11",0],"shift":3.0}},
    "5":{"class_type":"CLIPTextEncode","inputs":{"clip":["2",0],"text":BASE+scene}},
    "6":{"class_type":"ConditioningZeroOut","inputs":{"conditioning":["5",0]}},
    "7":{"class_type":"EmptySD3LatentImage","inputs":{"width":768,"height":512,"batch_size":1}},
    "8":{"class_type":"KSampler","inputs":{"model":["4",0],"positive":["5",0],"negative":["6",0],"latent_image":["7",0],"seed":7000+n,"steps":8,"cfg":1.0,"sampler_name":"res_multistep","scheduler":"simple","denoise":1.0}},
    "9":{"class_type":"VAEDecode","inputs":{"samples":["8",0],"vae":["3",0]}},
    "10":{"class_type":"SaveImage","inputs":{"images":["9",0],"filename_prefix":f"yellow_pimp/D_noc_zrzka_{n}"}}}
    req=urllib.request.Request(HOST+"/prompt",json.dumps({"prompt":wf}).encode(),{"Content-Type":"application/json"})
    pid=json.load(urllib.request.urlopen(req))["prompt_id"]
    end=time.time()+600
    while True:
        h=get("/history/"+pid)
        if pid in h: break
        if time.time()>end: sys.exit("timeout")
        time.sleep(1)
    if h[pid]["status"]["status_str"]!="success": sys.exit(json.dumps(h[pid]["status"])[:3000])
    i=h[pid]["outputs"]["10"]["images"][0]
    shutil.copy(os.path.join(ROOT,"output",i["subfolder"],i["filename"]),os.path.join(dest,f"D_noc_se_zrzkou_{n}.png")); print("ok",n,flush=True)
