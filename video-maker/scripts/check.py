#!/usr/bin/env python3
"""Checks a finished video: streams, loudness second by second, and a contact sheet taken from the MP4 itself.

  python3 check.py film.mp4 [--cuts 3.4,9.6]     writes film-check.png next to the video
--cuts adds the frames right before and after each cut. Needs ffmpeg, ffprobe and numpy.
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument('video', type=Path)
p.add_argument('--cuts', default='')
a = p.parse_args()


def run(*cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True)
    if r.returncode:
        sys.exit(f'{cmd[0]} failed: {r.stderr.decode()[-800:]}')
    return r


def db(v):
    return 20 * np.log10(max(float(v), 1e-6))


info = json.loads(run('ffprobe', '-v', 'error', '-count_frames', '-show_streams', '-show_format', '-of', 'json', a.video).stdout)
seconds = float(info['format']['duration'])
video = next((s for s in info['streams'] if s['codec_type'] == 'video'), None) or sys.exit('no video stream')
audio = next((s for s in info['streams'] if s['codec_type'] == 'audio'), None)
num, den = map(int, video['r_frame_rate'].split('/'))
fps = num / den
print(f"{video['width']}x{video['height']} {video['codec_name']} {fps:g} fps, {video['nb_read_frames']} frames, {seconds:.2f} s")

if audio:
    x = np.frombuffer(run('ffmpeg', '-v', 'error', '-i', a.video, '-vn', '-ac', '1', '-ar', 48000, '-f', 'f32le', '-').stdout, np.float32)
    loud = run('ffmpeg', '-hide_banner', '-nostats', '-i', a.video, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-').stderr.decode()
    summary = loud[loud.rfind('Summary:'):].split()
    print(f"audio {audio['codec_name']}: {summary[summary.index('I:') + 1]} LUFS, true peak {summary[summary.index('Peak:') + 1]} dBFS")
    for s in range(0, len(x), 48000):
        v = db(np.sqrt(np.mean(x[s:s + 48000] ** 2)))
        print(f'{s // 48000:4d}s {v:6.1f} dB ' + '#' * max(0, int((v + 60) / 2)))
else:
    print('no audio stream')

times = [seconds * (i + 0.5) / 12 for i in range(12)]
for c in filter(None, a.cuts.split(',')):
    times += [max(0, float(c) - 1 / fps), min(seconds - 1 / fps, float(c) + 0.5 / fps)]
with tempfile.TemporaryDirectory() as d:
    for i, t in enumerate(times):
        run('ffmpeg', '-v', 'error', '-ss', f'{t:.4f}', '-i', a.video, '-frames:v', 1, '-vf', 'scale=300:-2:in_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int', f'{d}/{i:03d}.png')
    sheet = a.video.with_name(a.video.stem + '-check.png')
    run('ffmpeg', '-v', 'error', '-y', '-i', f'{d}/%03d.png', '-vf', f'tile=6x{-(-len(times) // 6)}:padding=8:color=0x808080', '-frames:v', 1, sheet)
print(sheet, ' '.join(f'{t:.1f}' for t in times))
