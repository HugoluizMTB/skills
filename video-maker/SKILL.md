---
name: video-maker
description: Makes brand and product videos from idea to finished MP4. Reads the project, proposes three ideas with a recommendation, writes the script and waits for approval, then builds the film. Interfaces, text, prices and logos are drawn in code so they stay sharp; people come from an AI video model; FFmpeg joins everything. Use when the user asks for a video, reel, commercial, ad, launch film, teaser, demo or explainer, wants a feature animated, or wants an existing video fixed, checked or resized.
argument-hint: "[what the video needs to show]"
---

# video-maker

AI video models are good at people and bad at text. So **screens, words, prices and logos are drawn in code**, one frame at a time, and only people and places come from a video model. FFmpeg joins them.

`template/` is a working film: edit one JSON file and render. It needs no API key and no npm packages.

## Rules

1. **No generated clip and no final render before the user approves the script.** Still frames for checking are fine.
2. **Propose, don't only ask.** Bring ideas made for this project and say which one you would make.
3. **Anything paid:** check the balance, say the total cost, wait for a yes. If a new cost appears, stop and say so.
4. **Only facts from the user's material.** Prices, numbers and promises come from their site or from them. No real customer names. Invented data on screen carries "Illustrative data".
5. **The look belongs to the project.** Take colors, fonts and tone from the brand, not from this template or from a previous video.
6. **People are fictional** unless the real person agreed to appear. Same for cloned voices.
7. **API keys stay out** of the project, the skill and any render machine.
8. **Don't publish, commit or delete a version** unless asked. Every render gets a new name.

## What is being asked?

- **A new video:** follow the steps below.
- **A fix to an existing one:** skip the questions. Find the project, change only what was asked, check it, deliver.
- **A new format of an existing one:** change `format`, take a proof, and fix the layout before rendering. Don't crop the finished MP4.

## Steps for a new video

```
- [ ] 1. Read the project
- [ ] 2. Propose three ideas and ask
- [ ] 3. Script approved
- [ ] 4. Voices and people approved, if any
- [ ] 5. Build and proof
- [ ] 6. Final render
- [ ] 7. Check and deliver
```

**1. Read the project.** Site, files, brand and every link the user gave, to the end. Say what you couldn't read. Don't use an old photo or recording you happened to find.

**2. Propose and ask.** Read [references/ideas.md](references/ideas.md). Write three ideas, the recommended one first. Then ask, in a single `AskUserQuestion` call and skipping what is already answered:

1. Which idea? Each option states the first scene and the cost, because the user may only see the question.
2. Which look? Skip it if the idea settles it.
3. Where will it run? Reels, Stories, Shorts (9:16), feed (4:5 or 1:1), YouTube or LinkedIn (16:9).
4. Which sound? Narration, music with captions, or silent. With people talking, ask only about music.

If that tool isn't available, write the questions numbered and stop. If no idea lands, change direction instead of polishing the same one.

**3. Script.** Read [references/script.md](references/script.md). Deliver a table: second, what is on screen, what changes, speech, sound. **Stop and wait for approval.** If the speech changes later, it needs approval again.

**4. Voices and people.** Offer several voices reading a line of the real script. Generate one scene at a time and show it before building on it.

**5. Build and proof.** Read [references/direction.md](references/direction.md), then the guide for the chosen look:

| Look | Read |
|---|---|
| Chat, cards, lists, titles, clips with captions | [references/template.md](references/template.md) |
| People talking, camera flying into the screen | [references/people.md](references/people.md) and the template |
| Studio 3D object, product film in Three.js, photos with depth | [references/three-d.md](references/three-d.md) |

Work in a new folder inside the user's project, not in a temporary one. Take a proof, look at it, list the defects, fix, repeat. Render only after a proof with no defects.

**6. Final render.** Measure a few full-size frames first and tell the user how long the whole thing should take. One render at a time.

**7. Check and deliver.** Follow [references/delivery.md](references/delivery.md). You can measure sound but not hear it: say so.

## What it needs

- FFmpeg and ffprobe, Python 3 with NumPy, Node 22 or newer.
- A headless Chromium: `npx playwright install chromium-headless-shell`, or set `CHROME_PATH`.
- Only for some looks: Blender, OpenCV (`scripts/stitch.py`), a video model for people, a voice service for narration.

Check what the chosen look needs before promising it. If something is missing, say so and offer the closest alternative.
