# Vozík C v Unrealu

Import do Unrealu 5.9 je **vyzkoušený** (27. 12. 2026): měřítko v centimetrech i strany sedí, +X je dopředu a brzda je na +Y.

## Soubory

| Model | Trojúhelníky | Textury (BaseColor, Normal, Roughness) |
|---|---|---|
| `SM_Vozik_Korba` | 7 468 | 2048 px |
| `SM_Vozik_Naprava` (s ojí) | 328 | 1024 px |
| `SM_Vozik_Kolo` (použít 4×) | 964 | 1024 px |
| `SM_Vozik_Brzda` | 572 | 1024 px |

Celý vozík se čtyřmi koly má asi 12 000 trojúhelníků.

- Použijte `..._Normal.png` (DirectX). `..._NormalGL.png` je jen pro Blender.
- U textur Normal a Roughness vypněte sRGB.

## Sestavení (centimetry, +X dopředu)

Počátek každého dílu je v jeho ose otáčení.

| Díl | Rodič | Pozice vůči rodiči (X, Y, Z) | Otáčí se kolem |
|---|---|---|---|
| Korba | kořen | 0, 0, 0 | |
| Řízení (prázdná Scene komponenta) | kořen | 50, 0, 47 | Z (yaw), do ±22° |
| Naprava | Řízení | 0, 0, 0 | |
| Kolo přední levé / pravé | Řízení | 0, -45 / 45, -21 | Y (pitch) |
| Kolo zadní levé / pravé | kořen | -50, -45 / 45, 26 | Y (pitch) |
| Brzda | kořen | 2, 55, 64 | Y (pitch), do 40° |

- Poloměr kola je 26 cm. Úhel kola ve stupních = ujetá dráha / 26 × 57,3.
- Při 40° se bota na brzdě dotkne země. Směr otáčení si ověřte v editoru.

`../Vozik_C_animace.fbx` je ukázka pohybu (jízda, zatáčení, brzda). Ve hře pohyb řiďte kódem.
