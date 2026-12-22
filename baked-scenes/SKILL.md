---
name: baked-scenes
description: Makes photo-like interactive 3D scenes for the browser. The set is path traced in Blender/Cycles from Python code, and insects, dust, water or a flashlight move live on top in Three.js, all in one offline HTML file plus PNGs. Use when the user wants realistic interactive scenes, dioramas, illustrated cards or product and explainer visuals, or says a 3D scene looks like a cheap asset. For a game with a free camera use game-maker.
---

# baked-scenes

A real-time scene looks cheap because its light is cheap. Here the set is a **path-traced photo** (bounced light, glass, lens blur) and only what moves is drawn live, **lit by the light read from that same render**. The price is a fixed camera: small pan and zoom only.

`template/` is a complete project with three scenes that cover the main cases: `ants` (daylight, creatures on a path), `baseboard` (dark room, flashlight), `bucket` (water with ripples and refraction).

## Start

```bash
cp -r <this skill>/template my-scenes && cd my-scenes
./run.sh setup              # venv with bpy, npm packages, CC0 HDRIs (needs uv, node, ~1.5 GB)
./run.sh preview            # small, noisy renders of every scene -> preview.jpg
./run.sh render             # final renders; ./run.sh render ants for one
./run.sh build              # dist/index.html, a single offline file
./run.sh shots png          # 1080x1440 card images; also: desktop, zoom, mobile
```

`#cena=2` opens a scene, `#cena=2&limpo` shows only the picture. `TITLE="..."` before `build` sets the page title. `DEVICE=CPU` turns the GPU off.

## A scene lives in three places, under one id

| File | What it holds |
|---|---|
| `blender/scenes.py` | A function that models, lights and calls `camera()`. Returns `()` or the light groups, such as `('amb','lan')` |
| `scenes.json` | Each group's exposure; `sky` when there is water; `frames` to choose the captured moment |
| `web/scenes.js` | The interaction, the title, the text and the hint |

Metres, Z up, the same in Blender and in the browser. The camera is exported by itself.

## Order of work

1. **Choose the interaction before the set.** It should be the subject itself: what appears, flees, falls or is revealed. One gesture per scene. Vary them across a series.
2. **Model it like a photographer.** One subject, camera close (45-60 mm), real sizes, something cropped at the edges, blur behind.
3. **`preview`, look, fix the worst thing, repeat.** Do every scene in low resolution before any final render.
4. **Write the interaction over the previews.** `build` works with them, so the slow render comes last.
5. **`render` in the background**, then `build` and `shots`. Open the images. Look at `zoom` too: that is where bad insects and wrong shadows show.
6. Test on a real phone; the tools here only prove it works, not that it is smooth.

## Making the set look real

- **Light first.** A low warm sun through a window (`solj`, with mullions and leaf shadows) plus a weak cool fill (`area`) and a dim HDRI (`mundo`). For night, two groups: `amb` (bluish, dim) and `lan` (the lamp).
- **Bevel every edge** (`caixa` and `rbox` already do), and vary colour, angle and position per piece (`m.rnd()`, `rd.gauss`).
- **Roughness is never constant.** Drive it with noise: that is what makes stone, metal and glazed tile believable.
- Crumbs, drops, dry leaves, a folded cloth: small disorder sells the scale.
- Keep brands, logos and readable text out of the props.

Main pieces: `Mat` (shader nodes in short form), `caixa` box, `rbox` rounded box, `torno` lathe, `curvo` rounds a lathe profile, `tubo` tube, `folha` leaf, `inst` instances, `merge`, `madeira` wood, `metal`, `parede` plaster, `barro` clay, `vidro` glass, `tecido` fabric, `papelao` cardboard; and in `kit.py` `assoalho` floorboards, `rodape` baseboard, `azulejo` tiles, `almofada` cushion, `pote` jar, `vaso` potted plant, `rasgo` torn hole, `pelotas` pellets, `lant` flashlight.

## Live layer

- `insetos` walks creatures on a surface: `trilha` (path) or `casa` (home areas), `medo` (scare radius), `foge` (escape speed), `abrigo` (hiding place), `salta` (hops). Types: `formiga` ant, `besouro` beetle, `barata` cockroach, `percevejo` bedbug, `traca` silverfish. Surfaces: `chao(z)` floor, `dobra(z,y)` counter that turns up into a wall.
- `graos` is dust, flour, chips or wings that pile up, get swept and keep falling (`fontes`, `taxa`, `raio`, `leve`).
- `voadores` flies and lands; `asa` paints the wing. `lanterna` aims the light over the planes in `pls`.
- `tampa` adds an invisible volume where the render has an object, so live things pass **behind** it. Copy the size and position from `scenes.py`.
- `matSombra` projects shadows on a plane. `U.L` must point to the same light as the render.
- Every scene returns `{cena, sombras, raio, sinal, lado, zoom, passo}`; `sinal` is the point the zoom frames.

## Traps already paid for

- **Camera matrix is the identity** unless `view_layer.update()` runs first. Symptom: the live objects vanish.
- **One render per light group.** Cycles only denoises the combined image; the light-group passes come out speckled.
- **Things inside glass go black** with caustics off. `vidro()` lets shadow and diffuse rays through; use `claro()` on any other transmissive material.
- **Moire on fabric** comes from regular wave textures. Use stretched noise.
- **Nodes: inputs and outputs by index** where names repeat, such as in Mix.
- **8-bit renders band in the dark.** They are stored as `(x/3)^(1/2.4)` and decoded in the shader; tone mapping is done once, at the end, over set and live objects together.
- **Shadows cut into rectangles**: the shadow uses the mesh, not the texture's alpha. Give wings their real outline (`asaGeo`).
- **Small insects in sunlight turn orange.** Start from colours much darker than the real ones.
- **Phone memory**: `app.js` keeps only the four latest scenes on the GPU. Keep it that way.
- Without a GPU, `capture.py` freezes the page clock, steps the frames without drawing and draws only the last one.

## Card around the picture

Keep the picture clean: no gradient and no text on top. Text goes on a plain panel, dark on light, with one highlight colour. Change the palette in `:root` in `web/shell.html`, and look at the PNG at phone size before delivering.

## Time

On 2 CPU cores a preview takes 10-30 s and a 1440x1152 render 2-5 min per light group; a GPU is much faster. Tell the user before a long batch, and run it in the background.
