"""Original ambient bed, synthesised — an Fmaj9 pad, room air, and struck-steel accents."""
import numpy as np, wave

SR = 48000

def _pad(t, freqs, detune=0.6):
    out = np.zeros_like(t)
    for i, fq in enumerate(freqs):
        for d in (-detune, 0.0, detune):
            lfo = 1 + 0.0016 * np.sin(2 * np.pi * (0.055 + 0.013 * i) * t + i)
            out += np.sin(2 * np.pi * (fq + d) * t * lfo + i * 1.7) / (1.6 + i * 0.75)
    return out / len(freqs)

def _lowpass_fast(x, cutoff):
    n = len(x)
    X = np.fft.rfft(x)
    fr = np.fft.rfftfreq(n, 1 / SR)
    X *= 1.0 / (1.0 + (fr / cutoff) ** 2)
    return np.fft.irfft(X, n)

def _strike(t0, freq, dur, amp, t):
    """A struck-metal partial: damped sine with a touch of inharmonicity."""
    env = np.where(t >= t0, np.exp(-(t - t0) / dur), 0.0)
    env = np.where(t >= t0, env, 0.0)
    sig = np.zeros_like(t)
    for k, (mul, w) in enumerate([(1.0, 1.0), (2.76, 0.45), (5.4, 0.18), (8.9, 0.08)]):
        sig += w * np.sin(2 * np.pi * freq * mul * (t - t0)) * np.exp(-(t - t0) / (dur / (1 + k * 0.9)))
    return np.where(t >= t0, sig, 0.0) * amp * 0.25

def make_bed(duration, accents=(), swells=(), seed=3):
    n = int(SR * duration)
    t = np.arange(n) / SR
    rng = np.random.default_rng(seed)

    # Fmaj9 — warm, unresolved, no minor third
    chord = _pad(t, [87.31, 130.81, 174.61, 220.00, 261.63, 329.63, 392.00])
    chord = _lowpass_fast(chord, 900)

    air = _lowpass_fast(rng.normal(0, 1, n), 1600) * 0.055
    air *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.041 * t)

    sub = np.sin(2 * np.pi * 43.65 * t) * 0.22

    env = 0.55 + 0.18 * np.sin(2 * np.pi * 0.032 * t - 1.2)
    for st, amt, wide in swells:
        env += amt * np.exp(-((t - st) ** 2) / (2 * wide ** 2))

    mix = chord * env + air + sub * (0.35 * env)

    for at, fq, dur, amp in accents:
        mix += _strike(at, fq, dur, amp, t)

    fi = int(SR * 1.6); fo = int(SR * 2.2)
    mix[:fi] *= np.linspace(0, 1, fi) ** 1.5
    mix[-fo:] *= np.linspace(1, 0, fo) ** 1.4
    mix = np.tanh(mix * 1.1) * 0.9
    mix /= max(1e-9, np.abs(mix).max())
    mix *= 0.52
    return mix

def write_wav(path, mono):
    st = np.stack([mono, mono], 1)
    d = (np.clip(st, -1, 1) * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(d.tobytes())
