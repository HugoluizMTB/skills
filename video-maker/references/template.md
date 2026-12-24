# The template

```bash
cp -r ~/.claude/skills/video-maker/template my-video && cd my-video
node render.mjs proof                 # out/proof.png: three moments of each scene
node render.mjs proof 6.5 6.7         # chosen seconds, also saved full size
node render.mjs preview               # out/preview.html: play and scrub, no sound
node render.mjs final brand-v1.mp4    # frames, sound and MP4
```

`final` takes `--workers` (parallel browsers, default 4) and `--samples` (instants averaged per frame for motion blur, default 3; use 1 for a quick draft). Lower the workers if the computer gets hot. With an NVIDIA card, `VIDEO_GPU=1` encodes on it.

## `film.json`

Everything a normal edit needs. All times inside a scene count from the start of that scene.

- `format`: `9:16`, `4:5`, `1:1` or `16:9`. `fps`: match your clips (24 for most video models), or 30.
- `note`: small line under made-up data. Empty string to hide it, only when the data is real.
- `brand`: name, url, logo (an SVG; use `currentColor` to take the accent color), font (a TTF, variable if you want all weights) and colors.
- `audio`: `music` is a file, `musicStart` skips into it, `voice` is a list of `{ "file", "at" }` with `at` in seconds of the film. With no music, `bed: true` synthesizes a quiet one.

| Scene | Fields |
|---|---|
| `clip` | `src` (null shows a placeholder with `describe`), `from`, `sound`, `captions: [{ at, text }]`, `focus: [x, y]`, `exit: "push"` to dive into that point. Empty text hides the caption. |
| `chat` | `title`, `status`, `messages: [{ at, from: "user" or "app", text, title, value, approve: { at, label, done } }]` |
| `list` | `rows: [[name, value]]`, `before`, `after`, `counter: [singular, plural]` |
| `title` | `lines` |
| `end` | `line`; the name, logo and url come from the brand |

Every scene has `type` and `duration`.

## Beyond the scenes

The five scenes cover the common cases, and films made only of them look alike. For the scene that carries the idea, write a new one:

1. In `page.html`, add a function to `build`. It gets the scene, its element and the film, creates the elements once, and returns `t => { ... }`, which places everything for second `t`.
2. Add its name to `TYPES` in `timeline.js`, and push its sounds into `events` there.
3. Style it with the brand variables (`--accent`, `--surface`...).

**A frame depends only on `t`.** No state between frames, no CSS transitions, no clock, no unseeded random. That is why frames render in parallel, in any order, and why any second can be inspected alone.

## Limits

- The preview has no sound. Only the MP4 does.
- A clip shorter than its scene freezes on the last frame, with a warning.
- Changing only the sound of a finished film doesn't need new frames: mix it and use FFmpeg with `-c:v copy`.
