#!/usr/bin/env python3
"""Joins two AI clips that should look like one shot, morphing a few frames with optical flow.

  uv run --no-project --with numpy --with opencv-python-headless stitch.py scene.mp4 move.mp4 joined.mp4 \\
      [--scene-end 178] [--move-start 8] [--move-end 64] [--morph 4] [--speed-up 24]

--scene-end / --move-start / --move-end are frame numbers. --speed-up plays that many first frames of the
move at double speed. Sound comes from the first clip. Also writes joined-seam.png: look at it.
"""
import argparse
import subprocess
import sys

import cv2
import numpy as np

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument('scene')
p.add_argument('move')
p.add_argument('out')
p.add_argument('--scene-end', type=int)
p.add_argument('--move-start', type=int, default=0)
p.add_argument('--move-end', type=int)
p.add_argument('--morph', type=int, default=4)
p.add_argument('--speed-up', type=int, default=0)
a = p.parse_args()


def read(name):
    c, frames = cv2.VideoCapture(name), []
    while True:
        ok, f = c.read()
        if not ok:
            break
        frames.append(f)
    if not frames:
        sys.exit(f'cannot read {name}')
    return frames, c.get(cv2.CAP_PROP_FPS)


def morph(x, y, n):
    g = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in (x, y)]
    flow = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    there, back = (cv2.GaussianBlur(flow.calc(*pair, None), (0, 0), 14) for pair in (g, g[::-1]))
    h, w = g[0].shape
    X, Y = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    for i in range(1, n + 1):
        k = i / (n + 1)
        k = k * k * (3 - 2 * k)
        A = cv2.remap(x, X - there[..., 0] * k, Y - there[..., 1] * k, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        B = cv2.remap(y, X - back[..., 0] * (1 - k), Y - back[..., 1] * (1 - k), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        yield cv2.addWeighted(A, 1 - k, B, k, 0)


(one, fps), (two, fps2) = read(a.scene), read(a.move)
if one[0].shape != two[0].shape or abs(fps - fps2) > 0.01:
    sys.exit('the clips need the same size and frame rate')
one, two = one[:a.scene_end], two[a.move_start:a.move_end]
if not one or not two:
    sys.exit('the frame numbers leave a clip empty')
two = two[:a.speed_up:2] + two[a.speed_up:] if a.speed_up else two
frames = one + list(morph(one[-1], two[0], a.morph)) + two
h, w = one[0].shape[:2]
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-n', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{w}x{h}', '-r', str(fps), '-i', '-', '-i', a.scene,
                        '-map', '0:v', '-map', '1:a?', '-af', 'apad', '-t', str(len(frames) / fps), '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', '-c:a', 'aac', a.out], stdin=subprocess.PIPE)
try:
    for f in frames:
        enc.stdin.write(f.tobytes())
    enc.stdin.close()
except BrokenPipeError:
    pass
if enc.wait():
    sys.exit('ffmpeg failed (does the output file already exist?)')
near = frames[max(0, len(one) - 3):len(one) + a.morph + 3]
cv2.imwrite(a.out.rsplit('.', 1)[0] + '-seam.png', np.hstack([cv2.resize(f, (round(400 * w / h), 400)) for f in near]))
print(f'{len(one)} + {a.morph} + {len(two)} = {len(frames)} frames, {len(frames) / fps:.2f} s')
