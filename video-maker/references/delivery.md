# Check and deliver

```bash
python3 ~/.claude/skills/video-maker/scripts/check.py out/brand-v1.mp4 --cuts 3.4,9.6
```

It prints size, frames, duration, loudness and the level of each second, and writes a contact sheet taken from the MP4 itself.

1. **Look at the sheet, then at the frames of each state change and each cut in full size.** Overlaps, text cut off, a jump, a number that doesn't add up, a scene where nothing moves.
2. **Look at it at phone size.** Can everything be read?
3. **Sound:** about -14 LUFS with speech or music, about -20 with only the quiet bed. A hole or a peak shows up in the list. You measured it, you didn't hear it: say so.
4. **Speech:** transcribe the final MP4 and compare it with the approved script.
5. **Facts:** price, address and conditions match the source. Made-up data says so on screen.
6. Found a defect? Fix it and start again from 1.

Deliver the absolute path, the length and the format, and say what was not checked. Mention anything that needs a decision before publishing, such as the license of the music or the voice, or a platform's rule about labelling AI-generated people.

When the user approves, copy the file to an `approved/` folder with a clear name, like `brand-commercial-9x16.mp4`. Keep the other versions until they ask you to remove them.
