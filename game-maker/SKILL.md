---
name: game-maker
description: Builds realistic, cinematic 3D games and scenes that run in the browser (WebGPU/WebGL). Use when the user wants to make a browser game or 3D scene, or improve the look, animation, physics, sound or feel of one.
---

# game-maker

Realism comes from three things, in this order: **correct light, nothing perfectly straight or repeated, and many rounds of looking at the picture and fixing it**. The engine and the polygon count matter less.

## 0. Before coding
- Close a small scope: one place, one time of day, one character, one action. Quality drops as the map grows.
- Pick the base. Default: an existing library (Three.js, WebGPU or WebGL2). Write your own WebGPU + WGSL renderer only if the request needs the top level and there is time for many rounds.
- List the assets: scanned PBR textures, a rigged model with animations, recorded sounds. Use free licences (e.g. CC0) and note the source of each. Without good assets, say so up front: code does not make up for them.

## 1. Order of work
Each phase ends playable and checked with screenshots.
1. Blocked-out world, camera and controls that feel good.
2. Sky, sun, shadows, fog, tonemapping.
3. Materials and terrain.
4. Vegetation, props, detail.
5. Animation and physics.
6. Post-processing.
7. Sound.
8. Performance.

## 2. Light
- A low sun pays off most: long shadows, backlight, warm colour.
- Ambient light comes from the sky, precomputed: an environment map plus probes along the path (colour per direction) for whatever moves.
- Precompute offline what never changes (per-vertex light or lightmaps).
- Shadow edges soften with distance from the caster. One wide cascade and one fine one near the camera, snapped to texels so they do not crawl.
- Contact shadows under feet and wheels. For cars and bodies, occlude with simple shapes (boxes, capsules) in the shader.
- Backlight: a thin lit rim on hair, cloth and leaves; leaves and skin let light through.
- Push shade toward warm so it does not go blue or green.
- Fog coloured by the sky itself, stronger toward the sun; volumetric sun shafts at low resolution.

## 3. Materials
- PBR everywhere. Each part has its own material: stitching, weave, wear, stickers, scratches.
- Lay detail out in rest-pose coordinates so it does not slide over an animated body.
- Fade detail out smoothly once it is smaller than a pixel (no shimmering).
- Dirt and wear build up from what happens (falls, earth).

## 4. World
- Break every straight line: gravel and earth creeping over the road edge, loose stones, grass in tufts.
- Road: lanes of different ages, tyre tracks, stains, patches, cracks, worn paint.
- Terrain blends materials by slope and noise; project steep faces from the side so they do not stretch.
- Vary scale, rotation and colour per instance; trees in groves, not on a grid.
- Ambient life: grass in the wind and flattened by whatever passes, birds, dust, insects against the sun.

## 5. Camera and post
- A camera held by someone following: spring lag, slight shake, looks into the bend early. The character drifts around the frame but never leaves it.
- Field of view opens with speed.
- Pipeline: temporal anti-aliasing with jitter, per-pixel motion blur (character stays sharp), multi-level bloom, gentle auto exposure, ACES tonemap, light sharpening, subtle aberration and grain.
- Reversed depth for large worlds.
- If an effect reads as an effect, it is too strong.

## 6. Animation and physics
- Recorded or posed clips as the base, with a live layer on top: springs make hips lead, shoulders follow and arms arrive last.
- Small variations at irregular intervals; nothing loops perfectly.
- Inverse kinematics: feet stay where they stand, a hand on the ground stays there, joints have real limits.
- Falls: a ragdoll with weight, joint limits and muscles that still react (guards the head, braces with an arm), not a limp doll.
- Loose clothing: a coarse simulated net that drives the fine mesh.
- Fixed physics step, independent of frame rate.

## 7. Sound
- Real recordings, normalised, loops crossfaded.
- Volume, pitch and filter follow speed and effort; two layers per sound and gusts with no fixed rhythm.
- Never play the same sample twice in a row at the same pitch.
- In an impact, only a few main hits are heard; the rest becomes scraping.
- Compressor and limiter on the output; duck the background when something important plays.

## 8. A game that feels good
- Open already in motion; the first seconds steer themselves.
- The first response to a key shows in the same frame, even if the body takes longer.
- Danger is felt before it hits (shake, sound) without text.
- Write an autopilot: it serves the demo, the tests and repeatable screenshots.
- Restart is instant.

## 9. Performance
- Time the GPU per pass and switch parts off one at a time to learn what each costs.
- Cull what is off screen, use distance levels of detail, instance.
- Draw foliage in two steps (cut out first, colour second).
- Update the far shadow map a little at a time.
- Steady pacing beats peaks: a stable 30 is better than a stuttering 60. Render smaller and rebuild with temporal anti-aliasing.
- Warm up shaders and places behind the loading screen.

## 10. The loop that makes the difference
For each improvement:
1. Make a deterministic mode: same position, same time, same picture, set by a URL parameter.
2. Capture the screen at several points and really look, zoomed in.
3. Name the worst flaw (jagged, repeating, floating, plastic, too dark, too straight).
4. Fix only that and compare before and after.
5. Repeat.

Keep a switch for every effect to find the culprit. If the screen cannot be captured, say the visuals were not checked.

## Delivery
- Handle loading (progress, retry, a readable error with the GPU model) and unsupported browsers.
- Deliver the playable build and a short list of what still looks fake.
