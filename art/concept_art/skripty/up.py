import json, os, shutil, sys, time, urllib.request
HOST="http://127.0.0.1:8188"; ROOT=r"D:\AI\ComfyUI_windows_portable\ComfyUI"
src, dest = sys.argv[1], sys.argv[2]
shutil.copy(src, os.path.join(ROOT,"input","yp_D_source.png"))
text=("t3chnic4lly photorealistic cinematic film still with a subtle painterly concept art finish. A wiry middle-aged pimp taxi driver with long wavy "
 "black hair and goatee, purple velvet blazer, black top, cream pinstriped trousers, yellow tinted glasses, leopard flat cap, white sneakers, standing by "
 "the open door of a boxy 1980s pale yellow luxury taxi with a huge chrome grille, checker stripe and a golden crown roof sign reading \"YELLOW PIMP\". "
 "A glamorous adult woman in her thirties in a red corset, black vinyl mini skirt, fishnet stockings, black patent boots and black fur coat walks "
 "towards the camera. Rainy downtown street, wet reflections, film noir lighting, neon glow, rich colour grading, fine detail.")
def get(p):
    with urllib.request.urlopen(HOST+p,timeout=30) as r: return json.load(r)
wf={
"1":{"class_type":"UNETLoader","inputs":{"unet_name":"z_image_turbo_int8_convrot.safetensors","weight_dtype":"default"}},
"11":{"class_type":"LoraLoaderModelOnly","inputs":{"model":["1",0],"lora_name":"technically_color\\Technically_Color_Z_Image_Turbo_v1_renderartist_2000.safetensors","strength_model":0.6}},
"2":{"class_type":"CLIPLoader","inputs":{"clip_name":"qwen_3_4b_fp8_mixed.safetensors","type":"lumina2"}},
"3":{"class_type":"VAELoader","inputs":{"vae_name":"ae.safetensors"}},
"4":{"class_type":"ModelSamplingAuraFlow","inputs":{"model":["11",0],"shift":3.0}},
"5":{"class_type":"CLIPTextEncode","inputs":{"clip":["2",0],"text":text}},
"6":{"class_type":"ConditioningZeroOut","inputs":{"conditioning":["5",0]}},
"12":{"class_type":"LoadImage","inputs":{"image":"yp_D_source.png"}},
"13":{"class_type":"ImageScale","inputs":{"image":["12",0],"upscale_method":"lanczos","width":2304,"height":1536,"crop":"disabled"}},
"14":{"class_type":"VAEEncodeTiled","inputs":{"pixels":["13",0],"vae":["3",0],"tile_size":1024,"overlap":128,"temporal_size":64,"temporal_overlap":8}},
"8":{"class_type":"KSampler","inputs":{"model":["4",0],"positive":["5",0],"negative":["6",0],"latent_image":["14",0],"seed":4242,"steps":10,"cfg":1.0,"sampler_name":"res_multistep","scheduler":"simple","denoise":0.4}},
"9":{"class_type":"VAEDecodeTiled","inputs":{"samples":["8",0],"vae":["3",0],"tile_size":1024,"overlap":128,"temporal_size":64,"temporal_overlap":8}},
"10":{"class_type":"SaveImage","inputs":{"images":["9",0],"filename_prefix":"yellow_pimp/D_cinematic"}}}
req=urllib.request.Request(HOST+"/prompt",json.dumps({"prompt":wf}).encode(),{"Content-Type":"application/json"})
pid=json.load(urllib.request.urlopen(req))["prompt_id"]
end=time.time()+600
while True:
    h=get("/history/"+pid)
    if pid in h: break
    if time.time()>end: sys.exit("timeout")
    time.sleep(2)
if h[pid]["status"]["status_str"]!="success": sys.exit(json.dumps(h[pid]["status"])[:3000])
i=h[pid]["outputs"]["10"]["images"][0]
shutil.copy(os.path.join(ROOT,"output",i["subfolder"],i["filename"]),dest); print("ok")
