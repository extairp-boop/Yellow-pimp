# Yellow Pimp - kde jsme skončili (2026-12-27)

Hra: taxikářská hra pro Unreal Engine 3, hlavní postava je pasák s výrazným žlutým taxíkem.

## Vybraný obrázek
`YellowPimp_mesto_C_varianta2.png` (2304x1536). Z něj chce uživatel udělat kvalitnější verzi.
Vznikl img2img z `D_mesto_nahled_3.png` (skript `skripty/up2.py`, denoise 0.55, seed 222, 12 kroků).

Nabídnuté, ale neschválené úpravy: vrátit síťované punčochy, vyčistit zkomolené nápisy (dveře, SPZ),
přidat logo YELLOW PIMP (nápis na střeše zakrývá rameno řidiče).

## Nastavení
- ComfyUI: `D:\AI\ComfyUI_windows_portable` (start `run_nvidia_gpu.bat`, port 8188), RTX 4070 12 GB
- Model: z_image_turbo_int8_convrot + qwen_3_4b_fp8_mixed (typ lumina2) + ae.safetensors, shift 3, cfg 1, res_multistep/simple
- LoRA: `technically_color\Technically_Color_Z_Image_Turbo_v1_renderartist_2000.safetensors`, síla 0.6, spouštěcí slovo `t3chnic4lly`

## Pravidlo
Nejdřív malé náhledy, zvětšovat jen vybrané.

## Spuštění skriptu
`python_embeded\python.exe skripty\up2.py <zdroj.png> <výstup.png> <denoise> <seed>`
Prompt je uvnitř skriptu.
