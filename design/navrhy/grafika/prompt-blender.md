# Prompty pro Blender

## 1. Vytvořit ulici od nuly

```text
Build a photorealistic city street in Blender for my driving game. We have no scene yet, so create it from scratch in a new .blend. Use the Blender MCP or background Python scripts.

First ask me for the engine, road width and car size. Work in metres.

1. Blockout: 150 m of straight road, pavements, buildings on both sides. Render it from behind the car and wait for my OK.
2. Modular kit of separate named objects: road, kerb, ground floors with shops, middle floors, roofs, street lamp, neon signs with invented names, traffic light, barrier, bin, tree.
3. Detail: bevels, deep windows, ledges, pipes. PBR textures from Poly Haven or ambientCG.
4. Assemble the street from linked copies. Vary heights and facades.
5. Preview: rainy night, warm lamps, neon, wet road. Lively, not scary. Render in Cycles, fix the 5 fakest things, repeat 3 times.
6. Bake materials, make LODs and simple collision, export the kit as GLB or FBX and test the import.

Save a new version after each step.
```

## 2. Vylepšit auto a další hotové modely

```text
Improve my game's 3D assets in Blender to photorealistic AAA quality. Start with: MY CAR. Then buildings, road and street props, one at a time.

Use the Blender MCP or background Python scripts. Work only on a copy of the .blend. First inspect scale, topology, UVs and materials, and tell me the plan.

Keep each asset's type, colour, size, origin, object names and collision mesh. Wheels stay separate objects.

Geometry: correct proportions, bevelled edges, clean normals, panel gaps, real depth in windows and facades. If the base is too simple, suggest a licensed model.

Materials: Principled BSDF with PBR maps, coat on car paint, real glass, rubber, metal, light wear. Bake procedural materials to textures.

Render 4 angles in Cycles under a night street HDRI. Fix the 5 fakest things, repeat 3 times and show me before and after.

Then make LODs and export GLB or FBX for my engine and test the import. Wet reflections, fog, bloom and colour grading belong in the engine, not here.
```
