# People: generated actors, screens in code

People talking come from a video model. The product's screen, captions, price and logo come from the template. Everyone is fictional.

Use the video tool the user already has. Models, prices and terms change often: check the current price, the longest clip, and whether the plan allows commercial use. Say the total **counting the camera move into the screen for each scene, and a few retakes**.

## Order

1. Approved script.
2. Balance and total cost, approved.
3. One scene at a time, shown to the user before going on.
4. The camera move into the screen, made from the approved scene. A new take of the scene means a new move.
5. Clips into `film.json`, captions, sound, proof, render.

## What makes it look real

| Looks generated | Looks real |
|---|---|
| Facing the camera, perfect framing | A phone left on a shelf, three-quarter angle, slightly crooked |
| Reactions scripted every second | "Not acting", a dull workday, a nearly still face, eyes on the screen |
| Large office, people in the background | A small room: crooked calendar, half a cup of coffee, cables |
| Smooth clothes and perfect skin | Creased cotton, pores, uneven stubble |
| Commercial lighting, blurred background | Uneven window light, everything in focus, slight phone noise |

- Short lines, the way people talk.
- Give each line a start and an end, and say who keeps their lips closed.
- Name the accent and the place. Write hard names the way they sound.
- Don't ask for "underexposed": it comes out too dark.
- Say which way the laptop faces. If its screen points at the camera, people end up reading from behind it.
- Transcribe each clip and compare it with the script.

## Prompt: one person

```text
Fixed camera, one continuous take, ordinary vertical phone video, medium close-up, filmed from a phone resting on [a car dashboard]. The camera does not move.

[A woman of about 35, short description, plain clothes], in [an ordinary parked car on a residential street in CITY], engine off, soft daylight.

Performance: she is [sending a quick voice message after finishing a job]. Ordinary, unposed, a little distracted. She blinks at irregular moments, her eyebrows lift slightly on the question, her eyes drift aside while she remembers the amount, then come back. Small movements only. She never looks into the camera.

0-0.4s: she already holds the phone at chest height and is starting to speak.
0.4-3.8s: she says in casual [LANGUAGE, ACCENT], normal speaking volume: "[LINE]"
3.8-5.4s: she glances aside, remembering, and says: "[LINE]"
5.4-7s: she stops speaking, lips closed, and reads the screen.

Real skin with visible pores, a few loose hairs, ordinary phone exposure, deep focus. Audio: her natural voice recorded by a phone in a quiet closed car, precise lip sync. The phone screen faces away from the camera. One adult woman, two hands. No music, no subtitles, no on-screen text, no logos, no beauty filter, no background blur, no exaggerated expressions.
```

With a reference image, add what it controls and nothing else: "@Image1 controls only the woman's identity. Do not copy its background, pose or smile."

## Prompt: two people at a desk

```text
One continuous take, unedited vertical phone video. A colleague left the phone propped on a shelf beside the desk and forgot about it. The camera is still. Three-quarter side angle, slightly imperfect framing, medium two-shot, both faces visible from the chest up.

A small, ordinary office in [CITY], mid-afternoon: plain wall, slightly crooked paper calendar, filing cabinet, half-empty coffee cup, tangled cables. Flat daylight from one side window. Nobody else in the room.
Two fictional coworkers share one desk and one open dark laptop, whose plain dark lid faces the camera.
PERSON A, on the left: [description]. PERSON B, on the right: [description]. They never swap sides.

Performance: not acting. Two people in the middle of a dull workday, low energy, talking quietly. Faces mostly relaxed. They look at the screen and only glance at each other. They never look at the camera.

0.3-3.6s: PERSON A, eyes on the screen, says: "[LINE]" PERSON B keeps reading, lips closed.
3.9-7.4s: PERSON B answers in an even, everyday tone: "[LINE]" PERSON A leans in to read, lips closed.
7.7-8.6s: PERSON A says, low and simple: "[LINE]"
8.6-11s: nobody speaks. B clicks the mouse once.

Real uneven skin, asymmetrical faces, irregular blinking, creased clothes, hands with five fingers. Mild phone noise, muted colors, deep focus. Two clearly different voices with a little room echo, lip sync for the person speaking only. No music, no subtitles, no on-screen text, no logos, no cinematic lighting, no exaggerated expressions.
```

## Entering the screen

The simple way costs nothing: `"exit": "push"` in the clip, with `focus` on the phone or laptop. The film dives into that point and the interface appears.

The full way uses a model that extends a video and accepts a reference image:

1. Trim the scene about 1.5 s after the last word.
2. Take a proof of the first interface frame. That image is the reference for the screen.
3. Generate about 4 s:

```text
Continue @Video1 seamlessly from its last frame as one unbroken shot: same person, same clothes, same room, same light, same laptop. They stay still and silent, lips closed, looking at the screen.
0.0-0.4s: nothing moves except natural breathing.
0.4-2.0s: the camera leaves its position and moves in one smooth arc to their side of the desk, until we see the front of the same laptop with its lit screen.
2.0-3.0s: the camera accelerates straight into the screen, with natural motion blur, until the screen content fills the whole frame and the laptop and room are out of frame.
3.0-4.0s: only the screen content is visible, flat, sharp and still, exactly as @Image1.
@Image1 controls only what the laptop screen shows. Exactly one laptop in the whole shot. No cuts, no dissolve, no speech, no music, no added text.
```

4. The last frame of the scene and the first of the move must be almost equal. Pick the closest pair and join them:

```bash
uv run --no-project --with numpy --with opencv-python-headless \
  ~/.claude/skills/video-maker/scripts/stitch.py scene.mp4 move.mp4 joined.mp4 --scene-end 178 --speed-up 24
```

5. Look at `joined-seam.png`. If a face bends, choose frames that are closer or lower `--morph`.
6. Cut on the frame where the screen stops, and use the joined file as the `src` of the clip, without `exit`.
