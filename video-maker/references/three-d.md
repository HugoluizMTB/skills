# 3D and depth

## Studio object in Blender

One script per film, one shot per run. Separate shots keep motion blur from smearing across a cut, and a crash loses one shot instead of everything.

1. **Proof:** 3 to 5 frames per shot, half size, few samples. Look, list defects, fix. Order: errors, light, framing, material, detail.
2. **Measure** two full-size frames and tell the user the total time.
3. **Render** shot by shot from the command line, on the GPU when there is one, without opening the window. Join and add captions and sound afterwards.

A recipe to start from:

- Cycles, 48 samples, noise threshold 0.03, OpenImageDenoise, AgX. Raise the samples only if a proof shows the difference.
- 70 to 85 mm lens, f/2 to f/3.2, focus locked on what is being read. About f/5.6 on the logo card.
- A slightly warm key light from the side, and a wide cold light behind to draw the edge. An almost black world.
- Fine noise in the bump and a bevel on every edge. Perfectly smooth surfaces and sharp corners give 3D away.
- Text as mesh, in the brand's TTF, with a little emission on light letters.
- One key per frame, and motion blur from Cycles.

Defects to look for: the back light washing out the text, the key object cut by the frame at the moment of the action, no quiet area for the caption, text arriving before the logo has closed. Build what the camera sees, but check the movement too: one good frame can hide a broken animation.

Worth reading, all MIT:

- https://github.com/EL4CTEO/blender-skills
- https://github.com/promptbyprompt/claude-blender-skill
- https://github.com/LobzyJay/motion-design-with-claude-and-codex

## Product film in Three.js

Suits 10 to 20 s with one light object, moving type and a continuous path between scenes. Keep the template's contract: expose `draw(t)` that draws second `t` without depending on the previous frame, and reuse `render.mjs`. Preload fonts and textures before the first draw.

- Both sides of a transition share camera, position and speed. Check the frames before and after each one.
- To change product, change the object, the transaction, the proof of success and the ending.
- Another company's logo in an example stays out of your film.

## A still image that moves

1. Separate the subject from the background and rebuild the background behind it.
2. Move the background less than the subject, about 65%. A slow sway on the subject helps.
3. Vary the camera per shot (start and end zoom, position and rotation) and never let it stop.
4. For a series of generated images, repeat one fixed style block in every prompt and use the first image as the reference for the others.

## Screen recordings

Crop to the part that matters, zoom slowly, and draw marks in code on top. Remove notifications, personal data and the parts where nothing happens.

Simon Willison's write-up of a film made this way, with the code, is a good study: https://github.com/simonw/zero-likes
