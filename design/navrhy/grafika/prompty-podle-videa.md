# Prompty podle videa

Posílej je do Claude Code postupně, další až po dokončení předchozího.

## 0. Příprava

Není z videa. Když jsi ho už poslal ze stránky s 10 prompty, přeskoč ho.

```text
Goal: make my existing driving game look photorealistic: a rainy night city street with wet reflections, warm light beams and neon, at GTA 6 level of graphics quality (quality only, not its city or style). If I attached a reference image, match its light, road and air. Ignore any car, captions and buttons in it.

Rules: keep the engine, gameplay, controls, physics, scoring and UI. Keep my car's type and colour. The city must feel alive and inviting, never scary. No filter over old graphics. Use only assets licensed for a released game. Ask before buying or big downloads. Work on a new git branch.

Now only inspect: engine and exact version, renderer, GPU, FPS, how road, city, car and lights are made. Take "before" screenshots from 3 fixed cameras. Save goal, rules and findings to docs/graphics-target.md. Tell me the plan and how close we can get. If there is no playable game here, stop and ask for the folder.
```

## 1. Celé město z dílů

Bod 1/6 z videa: Procedural instancing.

```text
Read docs/graphics-target.md. Use procedural instancing to fill the whole city along my existing roads. Keep the road layout, width and collisions.

Make a kit of modular parts: ground floors, middle floors, roofs, shopfronts, street lamps, signs, cables, footbridges, kerbs, barriers. Generate buildings from it with rules and a fixed random seed, so the city is the same on every start. Vary height, width, facade, colour and set-backs. Neighbouring buildings must not look the same, and the street needs no empty gaps.

Draw repeated parts with instancing: PCG with Nanite or HISM in Unreal, MultiMesh in Godot, InstancedMesh in Three.js. Load the city in blocks around the car, with LODs and culling, and no visible popping at top speed.

Shapes and scale matter now, materials come next. Compare building, door and lane size with the car. Take the 3 screenshots, show FPS and draw calls before and after.
```

## 2. Skutečné materiály

Bod 2/6 z videa: PBR textures.

```text
Read docs/graphics-target.md. Replace all flat colours with PBR materials: base colour, normal, roughness, metallic and ambient occlusion maps. Use CC0 textures from Poly Haven or ambientCG.

Asphalt: grain, cracks, patches, worn lane markings. Buildings: concrete, brick, metal and glass with rain streaks and slight wear, windows set into the wall, some with lit rooms behind them. Lamps, signs and barriers: painted metal with worn edges.

My car: keep its type, colour and shape, but give it clear coat paint, real glass, rubber and carbon, panel gaps and small details. If its model is too simple for that, tell me what model to get.

Use the same texture density everywhere, hide tiling with decals and large-scale variation, and keep colours natural, not grey. Wear should look lived-in, not ruined or scary. Compress textures and share materials so instancing still works. Compare the 3 screenshots.
```

## 3. Silnice jako zrcadlo

Bod 3/6 z videa: Planar reflections.

```text
Read docs/graphics-target.md. Make the road wet, with planar reflections of buildings, signs, lamps, traffic and my car.

Render the scene mirrored by the road plane, at half resolution, without tiny objects and with a distance limit. Three.js: Reflector as a base. Godot: mirrored camera in a SubViewport. Unreal: try Lumen reflections first, use Planar Reflection only if it looks better at an acceptable cost. If my road has hills, a single plane won't fit: use screen-space or ray-traced reflections with probes instead.

Blend the reflection by a wetness mask: sharp in puddles and wheel tracks, blurry and stretched on damp asphalt, weak on dry patches. Distort it with the asphalt normal map and rain ripples. Make it stronger at low viewing angles.

It must not look like a perfect mirror or ice. Grip and physics stay the same. Check for flicker at full speed and tell me the FPS cost.
```

## 4. Noc, neony a záře

Bod 4/6 z videa: Emissive bloom.

```text
Read docs/graphics-target.md. Switch the city to night and let emissive lights with bloom bring it to life.

Make these glow with HDR emissive materials: vertical neon signs and shop signs with invented names (pink, red, cyan, green, warm white), shop windows, a random part of the room windows, street lamps, traffic lights, and all car lights. My car's taillights should be clearly red.

Glow alone is not enough: the nearest signs and lamps need real lights that colour the walls, wet road and car. Limit how many are active and fade them with distance.

Bloom only on values above white, with a small bright core and a soft wide halo. Sign shapes must stay readable, not turn into white blobs. Keep a soft sky fill so buildings stay visible. The street should feel busy and inviting, never scary. Every sign must show up in the road reflection. Compare the 3 screenshots.
```

## 5. Paprsky ve vzduchu

Bod 5/6 z videa: Volumetric light.

```text
Read docs/graphics-target.md. Add volumetric light, so I can see the beams in the air.

Street lamps cast wide, soft, warm cones down to the road. Bright signs colour the haze around them pink, yellow or cyan. Headlights get faint beams. Far down the street, all the light merges into a warm golden glow above the wet road.

Unreal: volumetric fog with scattering set per light. Godot: volumetric fog in Forward+. Three.js: soft cone meshes with noise and depth fade, or a low-resolution raymarch pass. Let slow noise move through the haze, and let rain sparkle inside the beams.

Keep the density low: the next few hundred metres, traffic and building outlines must stay clear. No grey wall of fog, no horror mood. Avoid banding, noise and hard cone edges. Compare on and off, and tell me the FPS cost.
```

## 6. Filmové barvy

Bod 6/6 z videa: Color grading.

```text
Read docs/graphics-target.md. Finish the look with colour grading, together with filmic tonemapping (AgX or ACES) and fixed exposure.

Direction: rich golden light from the lamps, slightly cool cyan-green shadows, deep blacks that still show detail in buildings and road. More contrast between the bright end of the street and the dark sides. Neon pink, cyan and red stay pure. My car's own colour must stay true and stand out from the street.

Use the engine's grading controls or a LUT saved in the project, so I can adjust it. Add a very light vignette and fine film grain. Do not tint everything yellow, crush the shadows or make the city gloomy. The UI must not be affected.

Show me 3 variants of the same view: natural, golden and strong neon. Recommend one, I will choose. Then take the 3 screenshots and compare them with the very first ones.
```
