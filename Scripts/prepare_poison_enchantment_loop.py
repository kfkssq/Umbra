"""HISTORICAL REJECTED MIX: render the former 14/12/1 overlapping audition.

Requires numpy/soundfile in Saved/AudioTools. Originals remain untouched.
Superseded by prepare_poison_random_audition.py. Not the current audio design.
"""
from pathlib import Path
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'Saved/AudioTools'))
import numpy as np
import soundfile as sf

OUT = ROOT / 'Saved/PoisonEnchantmentAudio'
SOURCES = [(14, '014_14882'), (12, '012_14880'), (1, '001_14869')]
rate = 48000
clips, records = [], []
for number, suffix in SOURCES:
    path = OUT / 'Source' / f'zapsplat_horror_acid_burn_{suffix}.mp3'
    data, sr = sf.read(path, always_2d=True)
    assert sr == rate and data.shape[1] == 2
    # Remove near-silent MP3 padding/tails so overlap is between audible sounds.
    active = np.flatnonzero(np.max(np.abs(data), axis=1) > 0.001)
    start = max(0, int(active[0]) - 480)
    end = min(len(data), int(active[-1]) + 481)
    clip = data[start:end].copy()
    overlap = min(int(rate * .65), len(clip) // 3)
    fade = np.linspace(0, np.pi / 2, overlap)
    clip[:overlap] *= np.sin(fade)[:, None]
    clip[-overlap:] *= np.cos(fade)[:, None]
    clips.append((clip, overlap))
    records.append(dict(number=number, filename=path.name,
        sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        original_seconds=len(data)/rate, trim_start_seconds=start/rate,
        trim_end_seconds=end/rate, overlap_seconds=overlap/rate,
        source_url='https://www.zapsplat.com/music/acid-burn-sizzle-' + ('1-2' if number == 1 else str(number)) + '/'))

# Place 14 -> 12 -> 1 on a circle; the last tail overlaps the first onset too.
period = sum(len(clip) - overlap for clip, overlap in clips)
mixed = np.zeros((period, 2), dtype=np.float64)
cursor = 0
for clip, overlap in clips:
    np.add.at(mixed, (np.arange(len(clip)) + cursor) % period, clip)
    cursor += len(clip) - overlap
gain = 10 ** (-3 / 20) / np.max(np.abs(mixed))
mixed *= gain
sf.write(OUT / 'Poison_Sizzle_Overlap_Loop.wav', mixed, rate, subtype='PCM_24')
preview = np.tile(mixed, (6, 1))
edge = int(.25 * rate)
preview[:edge] *= np.linspace(0, 1, edge)[:, None]
preview[-edge:] *= np.linspace(1, 0, edge)[:, None]
sf.write(OUT / 'Poison_Sizzle_Overlap_Preview.wav', preview, rate, subtype='PCM_16')
report = dict(author='ZapSplat', attribution='Sound effects obtained from https://www.zapsplat.com',
    license_url='https://www.zapsplat.com/license-type/standard-license/',
    status='Downloaded and rendered; not imported into Unreal or gameplay-tested',
    order=[14,12,1], sample_rate=rate, period_seconds=period/rate,
    peak_dbfs=float(20*np.log10(np.max(np.abs(mixed)))),
    seam_step=float(np.max(np.abs(mixed[0]-mixed[-1]))), sources=records)
assert np.isfinite(mixed).all() and np.max(np.abs(mixed)) < 1
(ROOT / 'Docs/PoisonEnchantmentAudioSources.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
print(json.dumps(report, indent=2))
