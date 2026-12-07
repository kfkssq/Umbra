"""Audition approved 14/12 one-shots with bounded random silence after playback.

Not a runtime implementation. No loop asset is produced or bound to gameplay.
"""
from pathlib import Path
import argparse
import json
import random
import sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'Saved/AudioTools'))
import numpy as np
import soundfile as sf

parser = argparse.ArgumentParser()
parser.add_argument('--interval-min', type=float, default=.8)
parser.add_argument('--interval-max', type=float, default=2.4)
parser.add_argument('--seed', type=int, default=27)
args = parser.parse_args()
if not 0 <= args.interval_min <= args.interval_max:
    parser.error('Require 0 <= interval-min <= interval-max (seconds).')
out = root / 'Saved/PoisonEnchantmentAudio'
clips = {}
for number, suffix in [(14, '014_14882'), (12, '012_14880')]:
    clip, sr = sf.read(out / 'Source' / f'zapsplat_horror_acid_burn_{suffix}.mp3', always_2d=True)
    assert sr == 48000
    # Preserve source timing, pitch, relative level and tail; only a 5 ms edge fade.
    edge = 240
    clip[:edge] *= np.linspace(0, 1, edge)[:, None]
    clip[-edge:] *= np.linspace(1, 0, edge)[:, None]
    clips[number] = clip
    sf.write(out / f'Poison_Sizzle_{number:02d}_OneShot.wav', clip, sr, subtype='PCM_24')
rng = random.Random(args.seed)
chunks, events, cursor = [], [], 0
for _ in range(10):
    gap = rng.uniform(args.interval_min, args.interval_max)
    silence = np.zeros((round(gap * sr), 2))
    number = rng.choice([14, 12])
    events.append(dict(number=number, gap_seconds=len(silence)/sr,
                       start_seconds=(cursor+len(silence))/sr))
    chunks.extend([silence, clips[number]])
    cursor += len(silence) + len(clips[number])
preview = np.concatenate(chunks)
assert np.isfinite(preview).all() and np.max(np.abs(preview)) < 1
assert all(args.interval_min <= e['gap_seconds'] + 1/sr and
           e['gap_seconds'] <= args.interval_max + 1/sr for e in events)
sf.write(out / 'Poison_Random_14_12_Preview.wav', preview, sr, subtype='PCM_16')
report = dict(active_sounds=[14,12], excluded_sounds=[1],
    interval_min_seconds=args.interval_min, interval_max_seconds=args.interval_max,
    interval_measured_from='previous clip end; initial clip also delayed',
    selection='uniform random, repeats allowed', seed=args.seed,
    status='Audition only; runtime configuration and gameplay binding pending', events=events)
(out / 'random_audition.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
print(json.dumps(report, indent=2))
