"""Reproducible review-only mixes; no Unreal imports or gameplay writes."""
from pathlib import Path
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'Saved/AudioTools'))
import numpy as np
import soundfile as sf

OUT = ROOT / 'Saved/PoisonFireAudioPreview'
RATE = 44100
SOURCES = [
    ('explosion', 'freesound_community-medium-explosion-40472.mp3',
     'JuveriSetila (Freesound), distributed by freesound_community',
     'https://pixabay.com/sound-effects/film-special-effects-medium-explosion-40472/'),
    ('fire', 'biww-big-fire-blast-whoosh-sound-effect-561961.mp3', 'biww',
     'https://pixabay.com/sound-effects/film-special-effects-big-fire-blast-whoosh-sound-effect-561961/'),
]


def resample(x, source_rate):
    """Windowed-sinc interpolation; avoid linear interpolation of the explosion."""
    if source_rate == RATE:
        return x.copy()
    n = round(len(x) * RATE / source_rate)
    y = np.empty((n, x.shape[1]), dtype=np.float64)
    radius = 32
    cutoff = min(1., RATE / source_rate) * .94
    for start in range(0, n, 4096):
        t = np.arange(start, min(start + 4096, n)) * source_rate / RATE
        indices = np.floor(t).astype(int)[:, None] + np.arange(-radius + 1, radius + 1)
        distance = t[:, None] - indices
        kernel = cutoff * np.sinc(distance * cutoff) * np.sinc(distance / radius)
        kernel[np.abs(distance) >= radius] = 0.
        kernel /= kernel.sum(axis=1, keepdims=True)
        valid = (indices >= 0) & (indices < len(x))
        samples = x[np.clip(indices, 0, len(x) - 1)] * valid[:, :, None]
        y[start:start + len(t)] = np.einsum('ij,ijk->ik', kernel, samples)
    return y


def stats(x):
    peak = float(np.max(np.abs(x)))
    return dict(peak=peak, peak_dbfs=float(20 * np.log10(max(peak, 1e-12))),
                rms=float(np.sqrt(np.mean(x * x))), frames=len(x), channels=x.shape[1])


report = dict(license='Pixabay Content License',
              license_url='https://pixabay.com/service/license-summary/',
              status='preview_only_pending_user_review', sample_rate=RATE,
              processing='Full source lengths; simultaneous file starts; no trim, pitch, EQ or compression. '
                         'Stereo preserved; sinc resampling; separate peak calibration; shared output gain.',
              sources=[], mixes=[])
signals = {}
for key, filename, author, url in SOURCES:
    path = OUT / 'Source' / filename
    x, sr = sf.read(path, dtype='float64', always_2d=True)
    assert np.isfinite(x).all() and x.shape[1] == 2
    y = resample(x, sr)
    # Calibrate each layer to the same sample peak before setting its mix balance.
    signals[key] = y / np.max(np.abs(y))
    report['sources'].append(dict(id=key, author=author, url=url, file=str(path),
                                 sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                                 sample_rate=sr, duration=len(x) / sr, **stats(x)))

length = max(map(len, signals.values()))
for key, value in list(signals.items()):
    signals[key] = np.pad(value, ((0, length - len(value)), (0, 0)))

for name, fire_db in [('01_Balanced', -4.), ('02_ExplosionForward', -8.)]:
    mix = signals['explosion'] + signals['fire'] * 10 ** (fire_db / 20.)
    # One constant gain preserves both transients, leaving 3 dB sample-peak headroom.
    gain = 10 ** (-3. / 20.) / np.max(np.abs(mix))
    mix *= gain
    assert np.isfinite(mix).all() and np.max(np.abs(mix)) < 1.
    path = OUT / (name + '.wav')
    sf.write(path, mix, RATE, subtype='PCM_16')
    reread, rate = sf.read(path, always_2d=True)
    assert rate == RATE and reread.shape == mix.shape and np.max(np.abs(reread)) < 1.
    assert np.max(np.abs(reread - mix)) < 1. / 32768 + 1e-10
    report['mixes'].append(dict(file=str(path), fire_relative_peak_db=fire_db,
                               explosion_relative_peak_db=0., common_output_gain=float(gain),
                               duration=len(reread) / rate,
                               sha256=hashlib.sha256(path.read_bytes()).hexdigest(), **stats(reread)))

(OUT / 'mix-report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(report['mixes'], indent=2))
