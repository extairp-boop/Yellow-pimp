# 10 promptů k realistické grafice

Posílej je do Claude Code postupně, další až po dokončení předchozího.

## 1. Průzkum a pravidla

Claude pozná hru, engine a tvůj počítač. Zatím nic nemění.

```text
Goal: make my existing driving game look photorealistic: a rainy night city street with wet reflections, warm light beams and neon, at GTA 6 level of graphics quality (quality only, not its city or style). If I attached a reference image, match its light, road and air. Ignore any car, captions and buttons in it.

Rules: keep the engine, gameplay, controls, physics, scoring and UI. Keep my car's type and colour. The city must feel alive and inviting, never scary. No filter over old graphics. Use only assets licensed for a released game. Ask before buying or big downloads. Work on a new git branch.

Now only inspect: engine and exact version, renderer, GPU, FPS, how road, city, car and lights are made. Take "before" screenshots from 3 fixed cameras. Save goal, rules and findings to docs/graphics-target.md. Tell me the plan and how close we can get. If there is no playable game here, stop and ask for the folder.
```

## 2. Světlo a expozice

Základ všeho. Když nesedí světlo, nepomůžou ani drahé modely.

```text
Read docs/graphics-target.md. Set up the lighting on ONE test street, before any new models.

Check the current docs for my exact engine version, then turn on the best it offers and my GPU can run. Unreal 5: Lumen, Virtual Shadow Maps, MegaLights, TSR. Godot 4: Forward+, SDFGI, SSAO, SSIL, reflection probes, AgX. Three.js: HDR environment map, soft shadows, ambient occlusion, AgX or ACES. Other engine: its equivalents.

Make it night: soft blue-grey sky fill so shadows keep detail, warm golden street lamps in two rows down the street as the main light, light spilling from shop windows. Use realistic light values and fixed exposure. Lamps must light the road, buildings and car, not just glow.

Take the 3 screenshots, look at them, fix what looks fake. The street must be clearly readable and welcoming, not black.
```

## 3. Mokrá silnice a odlesky

Největší část toho vzhledu z obrázku.

```text
Read docs/graphics-target.md. Make the road on the test street look like real wet asphalt.

Use a scanned PBR asphalt texture (Poly Haven or ambientCG, both CC0) with normal and roughness maps. Add lane markings, cracks, patches, drains and kerbs. Hide texture tiling.

Wetness must vary: smooth puddles with sharp reflections in low spots and wheel tracks, rougher damp asphalt between them. Lamps, neon signs and headlights must make long vertical reflections that stretch towards the camera and break up on the rough surface. Not a uniform mirror. Add rain ripples in puddles.

Use the best reflections my engine and GPU can run, with a fallback for objects outside the screen, so reflections don't vanish at the screen edges. Keep road collision and grip unchanged.

Check screenshots standing still and at full speed. Fix flicker, noise and tiling.
```

## 4. Paprsky světla a opar

Světlo lamp viditelné ve vzduchu.

```text
Read docs/graphics-target.md. Add volumetric light to the test street.

Each street lamp should cast a visible soft cone of warm light in the damp air. Headlights get faint beams. Far down the street the lamps and signs merge into a bright golden glow, so the road leads the eye towards light, not into darkness.

Use the engine's volumetric fog with low density. If it is missing or too slow, use soft light cone meshes with depth fade. Haze gets slightly thicker with distance to add depth, but buildings, traffic and the road ahead must stay readable. No thick grey fog and no horror mood.

Let neon signs tint the air around them slightly. Avoid banding, flicker and hard cone edges.

Compare screenshots with the fog on and off, tune it, and tell me the FPS cost.
```

## 5. Budovy, neony a život

Aby město působilo živě, ne děsivě.

```text
Read docs/graphics-target.md. Replace the simple buildings on the test street with realistic ones.

Use modular, high-quality licensed assets, not boxes made in code. Facades need real depth: window frames, ledges, balconies, pipes, rooftop units. Windows vary in brightness and colour and show interiors (interior mapping is fine). Put the most detail at street level: lit shopfronts, awnings, entrances.

Add vertical neon signs and glowing shop signs on both sides, in cyan, blue, orange and red, with invented names. They must light nearby walls and reflect in the road.

Make it alive: moving and parked cars with lights, trees, traffic lights, benches, people on the pavements if FPS allows.

If you can't download an asset, give me a list: link, licence, target folder. Use a clean placeholder until then. Keep all collisions and road width.
```

## 6. Auto

Zůstane vaše auto, jen v realistické podobě.

```text
Read docs/graphics-target.md. Rebuild the look of the player's current car. Keep its type, colour and recognisable shape. Don't use a real brand or another game's car.

Use a detailed licensed or custom model, not basic shapes in code: panel gaps, glass, simple interior, mirrors, treaded tyres, detailed rims, brake discs. If you need a model from me, tell me exactly what to look for.

Paint: metallic flakes under a glossy clear coat that reflects lamps and neon moving over the body. Separate materials for glass, rubber, carbon and metal. Water drops on paint and glass.

LED headlights and taillights must really light the wet road. Brake lights get brighter when braking. Small exhaust flames only on boost or gear change.

Keep collision, size, wheel positions and handling exactly as they are. Test driving afterwards.
```

## 7. Déšť a pocit rychlosti

Pohyb, kapky a kamera.

```text
Read docs/graphics-target.md. Add rain and a sense of speed.

Rain: fine streaks at different depths, brighter where lamps light them, small splashes on the road, spray behind the tyres that grows with speed. Rain must not block the view.

Camera: keep the current third-person view and controls. With speed, slightly widen the field of view, add a very subtle shake and a small smooth lag.

Motion blur: road, buildings and wheels blur with speed, while the player's car stays sharp. Check whether my engine version has motion blur built in. If not, write it as a post-process effect using motion vectors.

Add settings to turn off motion blur and camera shake. Test at low, medium and top speed. The road ahead must always be easy to read and controls must feel the same as before.
```

## 8. Filmové barvy

Poslední vrstva. Dřív nemá smysl.

```text
Read docs/graphics-target.md. Do the final colour and post-processing on the test street. Don't use it to hide problems in lights or materials: fix those at the source.

Look: warm golden lamps against cool cyan and blue neon, small accents of red and orange. Deep blacks that keep shadow detail, bright signs that keep their colour instead of turning white, natural saturation.

Use filmic tonemapping, gentle bloom only on real light sources, soft ambient occlusion, clean antialiasing, a very light vignette and film grain. No strong chromatic aberration, heavy blur or lens dirt.

The UI must stay sharp and unaffected. The street must feel lively and inviting, not gloomy.

Compare before and after screenshots from the 3 cameras and show me both.
```

## 9. Kritika a opravy

Tenhle pošli klidně třikrát. Právě opakování dělá kvalitu.

```text
Read docs/graphics-target.md. Run the game, take new screenshots from the 3 cameras and one at full speed. Look at them as a strict art director and compare them with the reference image, if I gave you one, and the goal.

List the 5 things that look most fake, worst first. Check: texture tiling, everything equally shiny, missing contact shadows, wrong scale, perfectly sharp edges, identical windows, lights that don't light anything, too much bloom or fog, black areas with no detail, flickering reflections, leftover low-poly objects.

Fix all 5 at the source, then take the same screenshots again and show me before and after. Say honestly what is still not good and whether it needs better assets from me.

If you can't run the game or see screenshots, say so and ask me for them. Never say it looks good without looking.
```

## 10. Celé město a výkon

Až když je jedna ulice hotová.

```text
Read docs/graphics-target.md. The test street is approved. Extend the same quality to the whole city with modular, reusable pieces. Vary buildings, signs and window lights so streets don't look copied.

Then optimise for a stable 60 FPS at 1080p on this computer. Measure first and find the real bottleneck. Use LODs, culling, instancing, texture streaming and limited shadow distance. Reduce distant detail, shadow resolution and fog quality before touching road reflections, the car or lighting.

Add Low, Medium, High and Ultra presets.

Test that driving, controls, physics, scoring, speed and UI work as before and the log has no new errors. List every asset with source and licence in CREDITS.md.

Report: FPS before and after, what changed, what is missing and what would improve the look most next.
```
