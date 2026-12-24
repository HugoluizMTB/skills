"""Mixes the sound from .cache/timeline.json into .cache/mix.wav. render.mjs calls it.

Layers: speech from the clips, narration files, music (a file, or a quiet synthesized bed) and three
interface sounds. Music drops while somebody speaks.
"""
import json
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
SR = 48000
T = json.loads((HERE / '.cache/timeline.json').read_text())
AUDIO = T['audio']
N = round(T['duration'] * SR)
speech, music, effects = (np.zeros((N, 2)) for _ in range(3))
rng = np.random.default_rng(7)


def load(name, start=0.0, length=None):
    path = HERE / name
    if not path.exists():
        sys.exit(f'{name} not found')
    cut = ['-t', str(length)] if length else []
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(start), '-i', str(path), *cut, '-vn', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'],
                         capture_output=True)
    if raw.returncode or not raw.stdout:
        sys.exit(f'{name}: no readable audio. For a silent clip, set "sound": false in its scene.')
    return np.frombuffer(raw.stdout, np.float32).reshape(-1, 2).astype(float)


def put(track, at, sound, gain=1.0):
    i = max(0, round(at * SR))
    if i >= N:
        return
    sound = sound[:N - i]
    track[i:i + len(sound)] += (sound if sound.ndim == 2 else sound[:, None]) * gain


def level(sound, db):
    """Sets the loudness of the parts that are not silence."""
    size = SR // 20
    blocks = np.sqrt(np.mean(sound[:len(sound) // size * size].reshape(-1, size, 2) ** 2, axis=(1, 2)))
    loud = blocks[blocks > blocks.max(initial=0) * 0.1]
    return sound * (10 ** (db / 20) / np.sqrt(np.mean(loud ** 2))) if loud.size and loud.max() > 1e-5 else sound


def tone(freq, seconds, decay):
    t = np.arange(round(seconds * SR)) / SR
    return (np.sin(2 * np.pi * freq * t) + 0.2 * np.sin(4 * np.pi * freq * t)) * np.exp(-t / decay) * np.minimum(1, t / 0.004)


def tap():
    t = np.arange(round(0.07 * SR)) / SR
    return np.sin(2 * np.pi * 210 * t) * np.exp(-t / 0.014) + 0.25 * rng.standard_normal(len(t)) * np.exp(-t / 0.003)


for s in T['scenes']:
    if s['type'] == 'clip' and s.get('src') and s.get('sound', True):
        voice = level(load(s['src'], s.get('from', 0), s['duration']), -17)
        edge = min(len(voice) // 2, SR // 20)
        voice[:edge] *= np.linspace(0, 1, edge)[:, None]
        voice[-edge:] *= np.linspace(1, 0, edge)[:, None]
        put(speech, s['start'], voice)
for v in AUDIO.get('voice') or []:
    put(speech, v['at'], level(load(v['file']), -17))

if AUDIO.get('music'):
    put(music, 0, level(load(AUDIO['music'], AUDIO.get('musicStart', 0), T['duration']), -21))
elif AUDIO.get('bed'):
    t = np.arange(N) / SR
    for i, f in enumerate((73.42, 110.0, 146.83, 185.0, 220.0)):          # D major, low and still
        swell = 0.75 + 0.25 * np.sin(2 * np.pi * t / (7 + 1.7 * i) + i)
        pan = np.sqrt([0.5 + 0.12 * (i - 2), 0.5 - 0.12 * (i - 2)])
        music += (np.sin(2 * np.pi * f * t) * swell / (1 + i))[:, None] * pan
    music = level(music, -24)

for e in T['events']:
    if e['sound'] == 'tap':
        put(effects, e['t'], tap(), 0.16)
    elif e['sound'] == 'arrive':
        put(effects, e['t'], tone(660, 0.25, 0.06), 0.025)
    elif e['sound'] == 'done':
        put(effects, e['t'], tone(880, 0.7, 0.16), 0.045)
        put(effects, e['t'] + 0.11, tone(1174.66, 1.0, 0.26), 0.05)
    elif e['sound'] == 'end':
        for i, f in enumerate((293.66, 440.0, 587.33)):
            put(effects, e['t'] + 0.09 * i, tone(f, 2.2, 0.7), 0.04)

window = round(0.3 * SR)
talking = (np.abs(speech).max(axis=1) > 0.01).astype(float)
total = np.cumsum(np.concatenate([[0.0], np.pad(talking, (window // 2, window - window // 2), 'edge')]))
duck = np.clip((total[window:window + N] - total[:N]) / window * 1.5, 0, 1)
music *= 10 ** (-10 * duck[:, None] / 20)
fade_in, fade_out = min(N, SR // 3), min(N, SR // 2)
music[:fade_in] *= np.linspace(0, 1, fade_in)[:, None]
mix = speech + music + effects
mix[-fade_out:] *= np.linspace(1, 0, fade_out)[:, None]
peak = np.abs(mix).max()
if peak > 0.8:
    mix = np.tanh(mix / peak * 1.1) / np.tanh(1.1) * 0.8
with wave.open(str(HERE / '.cache/mix.wav'), 'wb') as f:
    f.setnchannels(2)
    f.setsampwidth(2)
    f.setframerate(SR)
    f.writeframes((mix * 32767).astype('<i2').tobytes())
