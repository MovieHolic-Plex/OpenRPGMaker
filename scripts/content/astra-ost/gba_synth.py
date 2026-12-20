#!/usr/bin/env python3
"""
44.1kHz Stereo GBA/DS Hybrid Synthesizer & Mastering Engine for Astra OST (CC0).

Features:
- Band-limited additive 25%/50% pulse leads with smooth delayed vibrato
- Warm Hoenn French horn & bright trumpet brass (multi-harmonic + swell envelope)
- Block-vectorized Karplus-Strong acoustic guitar & concert harp
- Warm Rhodes / electric piano (FM tine + bell harmonics + stereo tremolo)
- Marimba & glockenspiel / celesta bells
- Airy woodwind flute & lush detuned GBA string ensemble pad
- Punchy slap bass, warm GBA triangle/sub bass, driving octave synth bass
- Crisp 16-bit drum kit (kick, snare, closed/open hi-hat, crash, timpani, shaker, bongo)
- Stereo chorus + circular-wrapped stereo reverb (ZERO loop-boundary clicks or tail cutoff)
- Transparent soft-clipping limiter & loudness mastering (~-14 dB RMS, Peak <= -1.0 dBFS)
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Iterable, Optional
import numpy as np

SR = 44100
TWO_PI = 2.0 * math.pi

NOTE_OFFSETS = {
    "C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "Fb": 4, "E#": 5,
    "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9,
    "A#": 10, "Bb": 10, "B": 11, "Cb": -1, "B#": 12,
}


def note_to_midi(n: str | int | float) -> float:
    if isinstance(n, (int, float)):
        return float(n)
    s = n.strip()
    if len(s) >= 2 and s[1] in ("#", "b"):
        pitch, octave = s[:2], int(s[2:])
    else:
        pitch, octave = s[:1], int(s[1:])
    return float((octave + 1) * 12 + NOTE_OFFSETS[pitch])


def midi_to_hz(midi: float) -> float:
    return 440.0 * (2.0 ** ((midi - 69.0) / 12.0))


@dataclass(frozen=True)
class NoteEvent:
    beat: float          # start beat (0-based within section or track)
    dur: float           # duration in beats
    pitch: str | int     # e.g. "D5" or MIDI number, or drum name for instrument="drum"
    vel: float = 0.85    # 0.0 .. 1.0
    slide_to: Optional[str | int] = None


@dataclass
class TrackLane:
    instrument: str
    notes: list[NoteEvent] = field(default_factory=list)
    gain: float = 0.8
    pan: float = 0.0     # -1.0 (left) .. +1.0 (right)
    reverb_send: float = 0.28
    chorus_send: float = 0.0


@dataclass
class SongSpec:
    id: str
    title: str
    title_ko: str
    kind: str            # "bgm" | "me"
    mood: str
    brief: str
    bpm: float
    beats_per_bar: int
    intro_bars: int
    loop_bars: int       # 0 for one-shot ME
    lanes: list[TrackLane]
    reverb_rt60: float = 1.45
    reverb_wet: float = 0.24
    reverb_bright: float = 0.55
    target_rms_db: float = -14.0
    peak_ceiling_db: float = -2.0


# ---------------------------------------------------------------------------
# Envelope & DSP helpers
# ---------------------------------------------------------------------------

def adsr_env(n: int, a_s: float, d_s: float, s_lvl: float, r_s: float, gate_n: Optional[int] = None) -> np.ndarray:
    if n <= 0:
        return np.zeros(0, dtype=np.float64)
    g = n if gate_n is None else min(n, max(1, gate_n))
    a = max(1, int(a_s * SR))
    d = max(1, int(d_s * SR))
    r = max(1, int(r_s * SR))

    env = np.zeros(n, dtype=np.float64)
    # Attack
    a_end = min(g, a)
    if a_end > 0:
        env[:a_end] = np.linspace(0.0, 1.0, a_end, endpoint=False)
    # Decay
    d_end = min(g, a_end + d)
    if d_end > a_end:
        t = np.linspace(0.0, 1.0, d_end - a_end, endpoint=False)
        env[a_end:d_end] = s_lvl + (1.0 - s_lvl) * np.exp(-4.2 * t)
    # Sustain
    if g > d_end:
        env[d_end:g] = s_lvl
    # Release
    rel_start = g
    rel_len = min(r, n - rel_start)
    if rel_len > 0:
        start_val = env[rel_start - 1] if rel_start > 0 else s_lvl
        t = np.linspace(0.0, 1.0, rel_len, endpoint=True)
        env[rel_start:rel_start + rel_len] = start_val * ((1.0 - t) ** 1.6)
    elif g == n and r > 1:
        # Smooth release inside the tail of gate when no extra tail space
        fade = min(r, max(16, n // 4))
        env[n - fade:] *= np.linspace(1.0, 0.0, fade)
    return env


def one_pole_lowpass(x: np.ndarray, cutoff_hz: float) -> np.ndarray:
    """Fast FFT-domain gentle 1-pole / 2-pole lowpass (zero phase drift for synth pads/brass)."""
    if len(x) < 8 or cutoff_hz >= SR * 0.45:
        return x
    n = len(x)
    freqs = np.fft.rfftfreq(n, 1.0 / SR)
    h = 1.0 / np.sqrt(1.0 + (freqs / max(40.0, cutoff_hz)) ** 4)
    return np.fft.irfft(np.fft.rfft(x) * h, n=n)


def one_pole_highpass(x: np.ndarray, cutoff_hz: float) -> np.ndarray:
    if len(x) < 8 or cutoff_hz <= 1.0:
        return x
    n = len(x)
    freqs = np.fft.rfftfreq(n, 1.0 / SR)
    ratio = freqs / max(5.0, cutoff_hz)
    h = (ratio ** 2) / np.sqrt(1.0 + ratio ** 4)
    return np.fft.irfft(np.fft.rfft(x) * h, n=n)


def make_phase(freq_arr: np.ndarray) -> np.ndarray:
    return np.cumsum(TWO_PI * freq_arr / SR)


def vibrato_freq(base_hz: float, n: int, rate_hz: float = 5.4, depth_cents: float = 14.0, delay_s: float = 0.11,
                 slide_to_hz: Optional[float] = None) -> np.ndarray:
    t = np.arange(n, dtype=np.float64) / SR
    if slide_to_hz is not None and slide_to_hz > 0:
        ramp = np.clip(t / max(0.06, n / SR * 0.85), 0.0, 1.0)
        f = base_hz * ((slide_to_hz / base_hz) ** ramp)
    else:
        f = np.full(n, base_hz, dtype=np.float64)
    if depth_cents > 0.0:
        vib_env = np.clip((t - delay_s) / 0.14, 0.0, 1.0)
        semitones = (depth_cents / 100.0) * vib_env * np.sin(TWO_PI * rate_hz * t)
        f = f * (2.0 ** (semitones / 12.0))
    return f


# ---------------------------------------------------------------------------
# Instrument Synthesizers (all return stereo float64 array (N, 2))
# ---------------------------------------------------------------------------

def synth_pulse(freq: float, dur_s: float, vel: float, duty: float = 0.25,
                slide_to_hz: Optional[float] = None) -> np.ndarray:
    tail_s = 0.14
    gate_n = max(1, int(dur_s * SR))
    n = gate_n + int(tail_s * SR)
    f = vibrato_freq(freq, n, rate_hz=5.6, depth_cents=16.0, delay_s=0.10, slide_to_hz=slide_to_hz)
    ph = make_phase(f)

    # Anti-aliased additive pulse up to 12 kHz (smooth GBA sound without harsh aliasing)
    max_k = min(22, int(11500.0 / max(40.0, freq)))
    sig = np.zeros(n, dtype=np.float64)
    for k in range(1, max_k + 1):
        amp = (2.0 / (math.pi * k)) * math.sin(math.pi * k * duty)
        if abs(amp) < 1e-4:
            continue
        # Gentle high-frequency rolloff like GBA DAC
        roll = 1.0 / (1.0 + (k * freq / 5200.0) ** 2)
        sig += amp * roll * np.sin(k * ph)

    # Slight octave shimmer warmth
    env = adsr_env(n, 0.009, 0.09, 0.72, tail_s, gate_n=gate_n)
    out = sig * env * vel * 0.65
    # Subtle stereo width via tiny Haas/chorus offset
    return np.column_stack([out, out])


def synth_brass(freq: float, dur_s: float, vel: float, bright: bool = True,
                slide_to_hz: Optional[float] = None) -> np.ndarray:
    """Hoenn French horn (bright=False) or Trumpet (bright=True)."""
    tail_s = 0.18 if bright else 0.26
    gate_n = max(1, int(dur_s * SR))
    n = gate_n + int(tail_s * SR)
    t = np.arange(n, dtype=np.float64) / SR

    f1 = vibrato_freq(freq, n, rate_hz=5.2 if bright else 4.6, depth_cents=12.0 if bright else 9.0,
                      delay_s=0.12 if bright else 0.16, slide_to_hz=slide_to_hz)
    # Slight brass pitch scoop on attack
    scoop = 1.0 - (0.014 if bright else 0.010) * np.exp(-t / 0.022)
    ph1 = make_phase(f1 * scoop)
    ph2 = make_phase(f1 * scoop * 1.0032)  # subtle ensemble detune

    # Brass harmonic bloom: upper partials rise slightly slower than fundamental
    bloom_t = 0.045 if bright else 0.075
    bloom = 1.0 - 0.72 * np.exp(-t / bloom_t)
    max_k = min(16 if bright else 10, int(11000.0 / max(40.0, freq)))

    sig_l = np.zeros(n, dtype=np.float64)
    sig_r = np.zeros(n, dtype=np.float64)
    # Formant emphasis around 900-1800 Hz for trumpet, 550-950 Hz for French horn
    formant_hz = 1350.0 if bright else 720.0
    formant_bw = 750.0 if bright else 460.0

    for k in range(1, max_k + 1):
        kf = k * freq
        formant = 0.45 + 0.95 * math.exp(-0.5 * ((kf - formant_hz) / formant_bw) ** 2)
        base_amp = (1.0 / (k ** (0.82 if bright else 1.12))) * formant
        if k == 1:
            part_env = 1.0
        else:
            part_env = bloom * (vel ** 0.35)
        w1 = np.sin(k * ph1 + 0.15 * k)
        w2 = np.sin(k * ph2 - 0.12 * k)
        sig_l += base_amp * part_env * (0.65 * w1 + 0.35 * w2)
        sig_r += base_amp * part_env * (0.35 * w1 + 0.65 * w2)

    atk = 0.024 if bright else 0.058
    env = adsr_env(n, atk, 0.12, 0.80 if bright else 0.84, tail_s, gate_n=gate_n)
    scale = (0.42 if bright else 0.48) * vel
    return np.column_stack([sig_l * env * scale, sig_r * env * scale])


def synth_karplus_strong(freq: float, dur_s: float, vel: float, is_harp: bool = False) -> np.ndarray:
    """Fast block-vectorized Karplus-Strong plucked acoustic guitar or concert harp."""
    ring_s = max(dur_s + (0.65 if is_harp else 0.35), 0.32)
    n = int(ring_s * SR)
    period = max(4, int(round(SR / max(35.0, freq))))
    rng = np.random.default_rng(int(round(freq * 100)) & 0xFFFFFFFF)

    # Pluck excitation: shaped noise + warm fundamental body
    exc = rng.standard_normal(period)
    exc = exc - np.mean(exc)
    # Soften pluck spectrum (harp is purer, guitar has warm pick snap)
    if is_harp:
        exc = np.convolve(exc, np.array([0.15, 0.35, 0.35, 0.15]), mode="same")
        exc += 0.45 * np.sin(np.linspace(0.0, TWO_PI, period, endpoint=False))
    else:
        exc = np.convolve(exc, np.array([0.2, 0.6, 0.2]), mode="same")
        exc += 0.25 * np.sin(np.linspace(0.0, TWO_PI, period, endpoint=False))

    # Normalize excitation
    mx = np.max(np.abs(exc)) + 1e-9
    exc = exc / mx

    buf = np.zeros(n, dtype=np.float64)
    buf[:period] = exc

    # Block-vectorized KS recurrence per period (C-speed numpy!)
    damp = 0.9965 if is_harp else 0.9935
    bright = 0.42 if is_harp else 0.52  # lowpass blend
    # Pre-roll slightly faster damping for very high notes so they don't ring harshly
    if freq > 700:
        damp *= 0.997

    prev = buf[:period].copy()
    pos = period
    while pos < n:
        nxt = damp * (bright * prev + (1.0 - bright) * np.roll(prev, 1))
        take = min(period, n - pos)
        buf[pos:pos + take] = nxt[:take]
        prev = nxt
        pos += period

    # Soft body resonance + natural release at end of note
    gate_n = max(1, int(dur_s * SR))
    if not is_harp:
        # Guitar gently mutes after gate + small tail
        env = adsr_env(n, 0.002, 0.05, 0.92, 0.28, gate_n=gate_n)
    else:
        # Harp lets notes ring naturally with gentle fadeout
        env = adsr_env(n, 0.003, 0.08, 0.95, 0.55, gate_n=min(n - 1, gate_n + int(0.18 * SR)))

    out = one_pole_highpass(buf * env, 70.0) * vel * (0.62 if is_harp else 0.58)
    ramp = min(24, len(out))
    out[:ramp] *= np.linspace(0.0, 1.0, ramp)
    # Subtle stereo body spread
    delay = max(1, int(0.0007 * SR))
    right = np.roll(out, delay) * 0.94
    right[:delay] = 0.0
    return np.column_stack([out, right])


def synth_epiano(freq: float, dur_s: float, vel: float) -> np.ndarray:
    """Warm Rhodes / Electric Piano (FM tine + woody body + subtle stereo tremolo)."""
    tail_s = 0.34
    gate_n = max(1, int(dur_s * SR))
    n = gate_n + int(tail_s * SR)
    t = np.arange(n, dtype=np.float64) / SR
    ph = TWO_PI * freq * t

    # FM tine strike decays quickly
    tine_env = np.exp(-t / 0.14) * (0.45 + 0.55 * vel)
    mod = 1.65 * tine_env * np.sin(7.0 * ph)
    body = np.sin(ph + 0.32 * mod) * np.exp(-t / 1.85)
    warmth = 0.28 * np.sin(2.0 * ph) * np.exp(-t / 0.85) + 0.12 * np.sin(3.0 * ph) * np.exp(-t / 0.35)
    sig = body + warmth

    env = adsr_env(n, 0.004, 0.12, 0.78, tail_s, gate_n=gate_n)
    sig = sig * env * vel * 0.56

    # Gentle stereo Rhodes autopan tremolo
    trem = 0.14 * np.sin(TWO_PI * 3.6 * t)
    return np.column_stack([sig * (1.0 + trem), sig * (1.0 - trem)])


def synth_bell(freq: float, dur_s: float, vel: float, is_marimba: bool = False) -> np.ndarray:
    """Marimba (woody warm percussive) or Glockenspiel / Celesta bell (sparkling)."""
    tail_s = 0.22 if is_marimba else 0.55
    gate_n = max(1, int(dur_s * SR))
    n = gate_n + int(tail_s * SR)
    t = np.arange(n, dtype=np.float64) / SR
    ph = TWO_PI * freq * t

    if is_marimba:
        # Marimba: strong fundamental + 4th harmonic wooden overtone + short mallet click
        sig = (
            1.0 * np.sin(ph) * np.exp(-t / 0.28)
            + 0.28 * np.sin(3.98 * ph) * np.exp(-t / 0.055)
            + 0.08 * np.sin(9.2 * ph) * np.exp(-t / 0.016)
        )
        env = adsr_env(n, 0.002, 0.04, 0.85, tail_s, gate_n=gate_n)
        out = sig * env * vel * 0.62
        return np.column_stack([out, out * 0.96])
    else:
        # Glockenspiel / Starlight Bell: crystal partials
        sig = (
            1.0 * np.sin(ph) * np.exp(-t / 0.68)
            + 0.42 * np.sin(2.756 * ph) * np.exp(-t / 0.32)
            + 0.20 * np.sin(5.404 * ph) * np.exp(-t / 0.14)
            + 0.10 * np.sin(2.0 * ph) * np.exp(-t / 0.45)
        )
        env = adsr_env(n, 0.0015, 0.05, 0.85, tail_s, gate_n=gate_n)
        out = sig * env * vel * 0.44
        shimmer = 0.08 * np.sin(TWO_PI * 6.2 * t)
        return np.column_stack([out * (1.0 + shimmer), out * (1.0 - shimmer)])


def synth_strings(freq: float, dur_s: float, vel: float) -> np.ndarray:
    """Lush GBA/DS warm string ensemble pad (multi-detuned filtered saw)."""
    tail_s = 0.42
    gate_n = max(1, int(dur_s * SR))
    n = gate_n + int(tail_s * SR)
    t = np.arange(n, dtype=np.float64) / SR

    detunes = (-9.0, -3.5, 3.5, 9.0)  # cents
    sig_l = np.zeros(n, dtype=np.float64)
    sig_r = np.zeros(n, dtype=np.float64)
    max_k = min(10, int(6500.0 / max(40.0, freq)))

    for idx, cents in enumerate(detunes):
        df = freq * (2.0 ** (cents / 1200.0))
        vib = 1.0 + 0.0025 * np.sin(TWO_PI * (4.8 + idx * 0.3) * t + idx)
        ph = make_phase(df * vib)
        voice = np.zeros(n, dtype=np.float64)
        for k in range(1, max_k + 1):
            roll = 1.0 / (1.0 + (k * df / 2800.0) ** 2)
            voice += (1.0 / k) * roll * np.sin(k * ph + idx * 0.7)
        pan_w = idx / (len(detunes) - 1)
        sig_l += voice * (1.0 - 0.55 * pan_w)
        sig_r += voice * (0.45 + 0.55 * pan_w)

    env = adsr_env(n, 0.14, 0.18, 0.85, tail_s, gate_n=gate_n)
    scale = 0.18 * vel
    return np.column_stack([sig_l * env * scale, sig_r * env * scale])


def synth_flute(freq: float, dur_s: float, vel: float, slide_to_hz: Optional[float] = None) -> np.ndarray:
    """Airy pastoral GBA/DS flute / ocarina."""
    tail_s = 0.18
    gate_n = max(1, int(dur_s * SR))
    n = gate_n + int(tail_s * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f = vibrato_freq(freq, n, rate_hz=5.1, depth_cents=14.0, delay_s=0.14, slide_to_hz=slide_to_hz)
    ph = make_phase(f)

    sig = 1.0 * np.sin(ph) + 0.26 * np.sin(2.0 * ph) + 0.09 * np.sin(3.0 * ph) + 0.03 * np.sin(4.0 * ph)
    # Soft breath chiff on attack
    rng = np.random.default_rng(int(round(freq * 31)) & 0xFFFFFFFF)
    breath = one_pole_highpass(one_pole_lowpass(rng.standard_normal(n), 3200.0), 1100.0)
    breath *= np.exp(-t / 0.045) * 0.14

    env = adsr_env(n, 0.045, 0.10, 0.82, tail_s, gate_n=gate_n)
    out = (sig + breath) * env * vel * 0.52
    return np.column_stack([out, out])


def synth_bass(freq: float, dur_s: float, vel: float, style: str = "slap") -> np.ndarray:
    """Punchy slap bass, warm GBA triangle bass, or driving synth bass."""
    tail_s = 0.10
    gate_n = max(1, int(dur_s * SR))
    n = gate_n + int(tail_s * SR)
    t = np.arange(n, dtype=np.float64) / SR
    ph = TWO_PI * freq * t

    if style == "tri":
        # Classic warm GBA triangle + sub sine
        sig = (
            1.0 * np.sin(ph)
            + 0.20 * np.sin(2.0 * ph)
            - 0.11 * np.sin(3.0 * ph)
            + 0.04 * np.sin(5.0 * ph)
        )
        env = adsr_env(n, 0.006, 0.08, 0.82, tail_s, gate_n=gate_n)
        out = sig * env * vel * 0.78
    elif style == "synth":
        # Tight punchy battle octave bass
        bite = np.exp(-t / 0.065)
        sig = (
            1.0 * np.sin(ph)
            + (0.55 + 0.35 * bite) * np.sin(2.0 * ph)
            + (0.28 + 0.35 * bite) * np.sin(3.0 * ph)
            + (0.14 + 0.25 * bite) * np.sin(4.0 * ph)
            + 0.16 * bite * np.sin(5.0 * ph)
        )
        env = adsr_env(n, 0.004, 0.09, 0.70, tail_s, gate_n=gate_n)
        out = np.tanh(sig * 1.15) * env * vel * 0.66
    else:
        # Slap bass: woody low + thumb pop transient
        pop = np.exp(-t / 0.032)
        sig = (
            1.0 * np.sin(ph)
            + (0.48 + 0.55 * pop) * np.sin(2.0 * ph)
            + (0.22 + 0.50 * pop) * np.sin(3.0 * ph)
            + 0.35 * pop * np.sin(4.0 * ph)
            + 0.22 * pop * np.sin(6.0 * ph)
        )
        env = adsr_env(n, 0.003, 0.11, 0.68, tail_s, gate_n=gate_n)
        out = np.tanh(sig * 1.1) * env * vel * 0.68

    return np.column_stack([out, out])


# ---------------------------------------------------------------------------
# 16-bit Drum Kit
# ---------------------------------------------------------------------------

_DRUM_CACHE: dict[tuple[str, int], np.ndarray] = {}


def synth_drum(name: str, vel: float, pitch_midi: Optional[float] = None) -> np.ndarray:
    key = (name, int(round(pitch_midi)) if pitch_midi is not None else 0)
    if key in _DRUM_CACHE:
        return _DRUM_CACHE[key] * vel

    rng = np.random.default_rng(abs(hash(key)) & 0xFFFFFFFF)

    if name == "kick":
        n = int(0.24 * SR)
        t = np.arange(n, dtype=np.float64) / SR
        f = 46.0 + 115.0 * np.exp(-t / 0.022)
        ph = make_phase(f)
        body = np.sin(ph) * np.exp(-t / 0.085)
        click = one_pole_lowpass(rng.standard_normal(n), 3200.0) * np.exp(-t / 0.006) * 0.35
        out = np.tanh((body + click) * 1.45) * 0.92
        res = np.column_stack([out, out])
    elif name == "snare":
        n = int(0.24 * SR)
        t = np.arange(n, dtype=np.float64) / SR
        f = 175.0 + 55.0 * np.exp(-t / 0.015)
        tone = np.sin(make_phase(f)) * np.exp(-t / 0.048) * 0.55
        noise = one_pole_highpass(one_pole_lowpass(rng.standard_normal(n), 7600.0), 950.0)
        snare_env = np.exp(-t / 0.068)
        out = np.tanh((tone + noise * snare_env * 0.72) * 1.25) * 0.80
        res = np.column_stack([out, out * 0.96])
    elif name == "hh_closed":
        n = int(0.075 * SR)
        t = np.arange(n, dtype=np.float64) / SR
        noise = one_pole_highpass(rng.standard_normal(n), 6200.0)
        metal = np.sin(TWO_PI * 7820 * t) * 0.2 + np.sin(TWO_PI * 10460 * t) * 0.15
        out = (noise * 0.85 + metal) * np.exp(-t / 0.018) * 0.42
        res = np.column_stack([out, out * 0.92])
    elif name == "hh_open":
        n = int(0.28 * SR)
        t = np.arange(n, dtype=np.float64) / SR
        noise = one_pole_highpass(rng.standard_normal(n), 5800.0)
        metal = np.sin(TWO_PI * 7820 * t) * 0.18 + np.sin(TWO_PI * 9870 * t) * 0.14
        out = (noise * 0.82 + metal) * np.exp(-t / 0.095) * 0.44
        res = np.column_stack([out * 0.96, out])
    elif name == "crash":
        n = int(1.15 * SR)
        t = np.arange(n, dtype=np.float64) / SR
        nl = one_pole_highpass(rng.standard_normal(n), 3600.0)
        nr = one_pole_highpass(rng.standard_normal(n), 3600.0)
        env = np.exp(-t / 0.34) * (1.0 - np.exp(-t / 0.004))
        res = np.column_stack([nl * env * 0.44, nr * env * 0.44])
    elif name == "shaker":
        n = int(0.085 * SR)
        t = np.arange(n, dtype=np.float64) / SR
        noise = one_pole_highpass(one_pole_lowpass(rng.standard_normal(n), 9500.0), 4200.0)
        env = (t / 0.014) * np.exp(-(t / 0.018))
        env = env / (np.max(env) + 1e-9)
        out = noise * env * 0.34
        res = np.column_stack([out * 0.9, out])
    elif name in ("bongo_hi", "bongo_lo"):
        n = int(0.16 * SR)
        t = np.arange(n, dtype=np.float64) / SR
        base = 310.0 if name == "bongo_hi" else 205.0
        f = base + 85.0 * np.exp(-t / 0.016)
        out = (np.sin(make_phase(f)) + 0.22 * np.sin(2.4 * make_phase(f))) * np.exp(-t / 0.048) * 0.58
        res = np.column_stack([out, out * 0.94])
    elif name == "timpani":
        n = int(0.75 * SR)
        t = np.arange(n, dtype=np.float64) / SR
        base = midi_to_hz(pitch_midi) if pitch_midi is not None else 98.0
        f = base * (1.0 + 0.12 * np.exp(-t / 0.025))
        ph = make_phase(f)
        body = (
            1.0 * np.sin(ph) * np.exp(-t / 0.28)
            + 0.45 * np.sin(1.50 * ph) * np.exp(-t / 0.16)
            + 0.25 * np.sin(1.98 * ph) * np.exp(-t / 0.10)
        )
        mallet = one_pole_lowpass(rng.standard_normal(n), 900.0) * np.exp(-t / 0.012) * 0.40
        out = np.tanh((body + mallet) * 1.2) * 0.82
        res = np.column_stack([out, out])
    else:
        res = np.zeros((16, 2), dtype=np.float64)

    # Smooth 0.9ms de-click attack on sample 0 (preserves full punch, eliminates 1-sample step at loopStart)
    ramp = min(40, res.shape[0])
    if ramp > 1:
        res[:ramp] *= np.linspace(0.0, 1.0, ramp)[:, None]

    _DRUM_CACHE[key] = res
    return res * vel


def synth_note(instrument: str, ev: NoteEvent, sec_per_beat: float) -> np.ndarray:
    if instrument == "drum":
        p = str(ev.pitch)
        if ":" in p:
            dname, note_str = p.split(":", 1)
            return synth_drum(dname, ev.vel, note_to_midi(note_str))
        return synth_drum(p, ev.vel)

    freq = midi_to_hz(note_to_midi(ev.pitch))
    dur_s = max(0.035, ev.dur * sec_per_beat)
    slide_hz = midi_to_hz(note_to_midi(ev.slide_to)) if ev.slide_to is not None else None

    if instrument == "pulse25":
        return synth_pulse(freq, dur_s, ev.vel, duty=0.25, slide_to_hz=slide_hz)
    if instrument == "pulse50":
        return synth_pulse(freq, dur_s, ev.vel, duty=0.50, slide_to_hz=slide_hz)
    if instrument == "trumpet":
        return synth_brass(freq, dur_s, ev.vel, bright=True, slide_to_hz=slide_hz)
    if instrument == "horn":
        return synth_brass(freq, dur_s, ev.vel, bright=False, slide_to_hz=slide_hz)
    if instrument == "guitar":
        return synth_karplus_strong(freq, dur_s, ev.vel, is_harp=False)
    if instrument == "harp":
        return synth_karplus_strong(freq, dur_s, ev.vel, is_harp=True)
    if instrument == "epiano":
        return synth_epiano(freq, dur_s, ev.vel)
    if instrument == "marimba":
        return synth_bell(freq, dur_s, ev.vel, is_marimba=True)
    if instrument == "glock":
        return synth_bell(freq, dur_s, ev.vel, is_marimba=False)
    if instrument == "strings":
        return synth_strings(freq, dur_s, ev.vel)
    if instrument == "flute":
        return synth_flute(freq, dur_s, ev.vel, slide_to_hz=slide_hz)
    if instrument == "bass_slap":
        return synth_bass(freq, dur_s, ev.vel, style="slap")
    if instrument == "bass_tri":
        return synth_bass(freq, dur_s, ev.vel, style="tri")
    if instrument == "bass_synth":
        return synth_bass(freq, dur_s, ev.vel, style="synth")
    raise ValueError(f"Unknown instrument: {instrument}")


# ---------------------------------------------------------------------------
# Stereo Panning, Stereo Chorus & Circular-Wrapped Reverb
# ---------------------------------------------------------------------------

def apply_pan(stereo: np.ndarray, pan: float) -> np.ndarray:
    p = max(-1.0, min(1.0, pan))
    angle = (p + 1.0) * (math.pi / 4.0)
    gl = math.cos(angle) * math.sqrt(2.0)
    gr = math.sin(angle) * math.sqrt(2.0)
    out = np.empty_like(stereo)
    out[:, 0] = stereo[:, 0] * gl
    out[:, 1] = stereo[:, 1] * gr
    return out


def make_reverb_ir(rt60: float, brightness: float = 0.55) -> np.ndarray:
    """Lush algorithmic stereo reverb IR with early reflections + smooth diffuse tail."""
    ir_len = int(min(2.6, max(0.6, rt60 * 1.15)) * SR)
    rng = np.random.default_rng(20261216)
    t = np.arange(ir_len, dtype=np.float64) / SR
    decay = np.exp(-6.907755 * t / max(0.3, rt60))

    ir = np.zeros((ir_len, 2), dtype=np.float64)
    # Pre-delay 14ms + early reflections
    er_taps = [
        (0.014, 0.32, 0.14), (0.023, 0.18, 0.30), (0.035, 0.25, 0.20),
        (0.049, 0.16, 0.24), (0.067, 0.20, 0.15), (0.088, 0.14, 0.18),
    ]
    for sec, gl, gr in er_taps:
        idx = int(sec * SR)
        if idx < ir_len:
            ir[idx, 0] += gl
            ir[idx, 1] += gr

    # Smooth diffuse late tail (decorrelated L/R)
    predelay = int(0.018 * SR)
    diffuse_env = decay * (1.0 - np.exp(-t / 0.040))
    nl = rng.standard_normal(ir_len) * diffuse_env
    nr = rng.standard_normal(ir_len) * diffuse_env
    nl[:predelay] = 0.0
    nr[:predelay] = 0.0

    cutoff = 1800.0 + 4200.0 * brightness
    ir[:, 0] += one_pole_highpass(one_pole_lowpass(nl, cutoff), 140.0) * 0.22
    ir[:, 1] += one_pole_highpass(one_pole_lowpass(nr, cutoff), 140.0) * 0.22

    # Normalize IR energy so wet level is predictable across different RT60 values
    energy = math.sqrt(float(np.sum(ir ** 2)) / 2.0) + 1e-9
    ir /= energy
    return ir


def convolve_circular(stereo: np.ndarray, ir: np.ndarray) -> np.ndarray:
    """Exact circular stereo convolution via FFT (guarantees 100% seamless loop wrap!)."""
    n = stereo.shape[0]
    m = ir.shape[0]
    ir_fit = np.zeros((n, 2), dtype=np.float64)
    if m <= n:
        ir_fit[:m] = ir
    else:
        # Fold excess IR length modulo n
        for start in range(0, m, n):
            chunk = ir[start:min(m, start + n)]
            ir_fit[:len(chunk)] += chunk

    out = np.empty_like(stereo)
    for ch in range(2):
        S = np.fft.rfft(stereo[:, ch])
        H = np.fft.rfft(ir_fit[:, ch])
        out[:, ch] = np.fft.irfft(S * H, n=n)
    return out


def convolve_linear(stereo: np.ndarray, ir: np.ndarray) -> np.ndarray:
    """Linear stereo convolution via FFT."""
    n = stereo.shape[0]
    m = ir.shape[0]
    n_fft = 1 << (n + m - 1).bit_length()
    out = np.empty((n + m - 1, 2), dtype=np.float64)
    for ch in range(2):
        S = np.fft.rfft(stereo[:, ch], n=n_fft)
        H = np.fft.rfft(ir[:, ch], n=n_fft)
        out[:, ch] = np.fft.irfft(S * H, n=n_fft)[:n + m - 1]
    return out


def apply_stereo_chorus(stereo: np.ndarray, depth_ms: float = 1.8, rate_hz: float = 0.65,
                        circular: bool = True) -> np.ndarray:
    """Lush modulated stereo chorus (circularly wrapped when circular=True so loop seams match)."""
    n = stereo.shape[0]
    if n < 32:
        return stereo
    idx = np.arange(n, dtype=np.float64)
    # Quantize LFO cycles to integer number of cycles across n if circular!
    if circular:
        cycles = max(1, int(round(rate_hz * n / SR)))
        lfo_ph = TWO_PI * cycles * idx / n
    else:
        lfo_ph = TWO_PI * rate_hz * idx / SR

    base_delay = 0.008 * SR
    mod_amp = (depth_ms / 1000.0) * SR
    out = np.empty_like(stereo)
    for ch, ph_off in ((0, 0.0), (1, math.pi * 0.5)):
        d = base_delay + mod_amp * np.sin(lfo_ph + ph_off)
        read_pos = idx - d
        if circular:
            read_pos = np.mod(read_pos, n)
        else:
            read_pos = np.clip(read_pos, 0.0, n - 1.0001)
        i0 = np.floor(read_pos).astype(np.int64)
        frac = read_pos - i0
        i1 = (i0 + 1) % n if circular else np.minimum(i0 + 1, n - 1)
        wet = stereo[i0, ch] * (1.0 - frac) + stereo[i1, ch] * frac
        out[:, ch] = 0.72 * stereo[:, ch] + 0.36 * wet
    return out


# ---------------------------------------------------------------------------
# Full Song Renderer & Mastering
# ---------------------------------------------------------------------------

def mix_add_circular(dst: np.ndarray, src: np.ndarray, start_idx: int) -> None:
    """Add src into dst wrapping cleanly modulo len(dst)."""
    n = dst.shape[0]
    m = src.shape[0]
    if n == 0 or m == 0:
        return
    pos = start_idx % n
    rem = m
    src_off = 0
    while rem > 0:
        chunk = min(rem, n - pos)
        dst[pos:pos + chunk] += src[src_off:src_off + chunk]
        pos = (pos + chunk) % n
        src_off += chunk
        rem -= chunk


def mix_add_linear(dst: np.ndarray, src: np.ndarray, start_idx: int) -> None:
    n = dst.shape[0]
    if start_idx >= n or start_idx + src.shape[0] <= 0:
        return
    s0 = max(0, -start_idx)
    d0 = max(0, start_idx)
    count = min(n - d0, src.shape[0] - s0)
    if count > 0:
        dst[d0:d0 + count] += src[s0:s0 + count]


def master_audio(stereo: np.ndarray, target_rms_db: float = -14.0, peak_ceiling_db: float = -2.0,
                 loop_start_sample: Optional[int] = None) -> np.ndarray:
    """DC block (preserving circular loop continuity), loudness normalize, and soft-clip limit."""
    out = stereo.copy()
    if loop_start_sample is not None and 0 < loop_start_sample < len(out):
        for ch in range(2):
            out[:loop_start_sample, ch] = one_pole_highpass(out[:loop_start_sample, ch], 22.0)
            out[loop_start_sample:, ch] = one_pole_highpass(out[loop_start_sample:, ch], 22.0)
    else:
        for ch in range(2):
            out[:, ch] = one_pole_highpass(out[:, ch], 22.0)

    # Measure active RMS (use loop section if looping, otherwise full active body)
    ref = out[loop_start_sample:] if (loop_start_sample is not None and loop_start_sample < len(out) - 1000) else out
    rms = math.sqrt(float(np.mean(ref ** 2)) + 1e-12)
    target_rms = 10.0 ** (target_rms_db / 20.0)
    ceiling = 10.0 ** (peak_ceiling_db / 20.0)

    # Iterative gain + soft-knee saturation so final RMS lands right near target_rms_db
    # while peaks NEVER exceed ceiling (zero clipping!)
    gain = target_rms / rms
    for _ in range(3):
        driven = out * gain
        # Soft-knee limiter above 72% of ceiling
        knee = ceiling * 0.72
        mag = np.abs(driven)
        over = np.maximum(0.0, mag - knee)
        headroom = ceiling - knee
        limited = np.where(
            mag > knee,
            np.sign(driven) * (knee + headroom * np.tanh(over / max(1e-6, headroom))),
            driven,
        )
        ref_lim = limited[loop_start_sample:] if (loop_start_sample is not None and loop_start_sample < len(limited) - 1000) else limited
        cur_rms = math.sqrt(float(np.mean(ref_lim ** 2)) + 1e-12)
        gain *= (target_rms / cur_rms) ** 0.75

    # Final hard-safe safety clamp below ceiling
    driven = out * gain
    knee = ceiling * 0.72
    mag = np.abs(driven)
    over = np.maximum(0.0, mag - knee)
    headroom = ceiling - knee
    limited = np.where(
        mag > knee,
        np.sign(driven) * (knee + headroom * np.tanh(over / max(1e-6, headroom))),
        driven,
    )
    peak = float(np.max(np.abs(limited))) + 1e-12
    if peak > ceiling:
        limited *= (ceiling / peak)
    return limited


def render_song(spec: SongSpec) -> tuple[np.ndarray, Optional[int], Optional[int]]:
    """
    Render a SongSpec into 44.1kHz stereo float64 PCM plus exact (loop_start, loop_end) samples.
    For looping tracks, the loop section is rendered & reverbed with EXACT circular wrapping
    so looping back from loop_end -> loop_start has ZERO click and ZERO reverb tail cutoff.
    """
    sec_per_beat = 60.0 / spec.bpm
    intro_beats = spec.intro_bars * spec.beats_per_bar
    loop_beats = spec.loop_bars * spec.beats_per_bar
    intro_samples = int(round(intro_beats * sec_per_beat * SR))
    loop_samples = int(round(loop_beats * sec_per_beat * SR))

    ir = make_reverb_ir(spec.reverb_rt60, spec.reverb_bright)

    # Case 1: One-shot ME (loop_bars == 0)
    if spec.loop_bars <= 0:
        max_beat = max((ev.beat + ev.dur for lane in spec.lanes for ev in lane.notes), default=4.0)
        body_samples = int(round(max_beat * sec_per_beat * SR)) + int(0.45 * SR)
        dry = np.zeros((body_samples, 2), dtype=np.float64)
        send = np.zeros((body_samples, 2), dtype=np.float64)
        chor = np.zeros((body_samples, 2), dtype=np.float64)

        for lane in spec.lanes:
            for ev in lane.notes:
                clip = apply_pan(synth_note(lane.instrument, ev, sec_per_beat) * lane.gain, lane.pan)
                pos = int(round(ev.beat * sec_per_beat * SR))
                if lane.chorus_send > 0:
                    mix_add_linear(chor, clip * lane.chorus_send, pos)
                    mix_add_linear(dry, clip * (1.0 - 0.5 * lane.chorus_send), pos)
                else:
                    mix_add_linear(dry, clip, pos)
                if lane.reverb_send > 0:
                    mix_add_linear(send, clip * lane.reverb_send, pos)

        if np.any(chor):
            dry += apply_stereo_chorus(chor, circular=False)
        wet = convolve_linear(send, ir)[:body_samples]
        mixed = dry + wet * spec.reverb_wet
        # Tiny smooth fade-in/out to avoid edge clicks
        fade_in = min(128, body_samples // 10)
        fade_out = min(int(0.08 * SR), body_samples // 4)
        mixed[:fade_in] *= np.linspace(0.0, 1.0, fade_in)[:, None]
        mixed[-fade_out:] *= np.linspace(1.0, 0.0, fade_out)[:, None]
        mastered = master_audio(mixed, spec.target_rms_db, spec.peak_ceiling_db, loop_start_sample=None)
        return mastered, None, None

    # Case 2: Looping track (Intro + Circularly Wrapped Loop)
    intro_dry = np.zeros((intro_samples, 2), dtype=np.float64)
    intro_send = np.zeros((intro_samples, 2), dtype=np.float64)
    intro_chor = np.zeros((intro_samples, 2), dtype=np.float64)

    loop_dry = np.zeros((loop_samples, 2), dtype=np.float64)
    loop_send = np.zeros((loop_samples, 2), dtype=np.float64)
    loop_chor = np.zeros((loop_samples, 2), dtype=np.float64)

    for lane in spec.lanes:
        for ev in lane.notes:
            clip = apply_pan(synth_note(lane.instrument, ev, sec_per_beat) * lane.gain, lane.pan)
            if ev.beat < intro_beats:
                pos = int(round(ev.beat * sec_per_beat * SR))
                if lane.chorus_send > 0:
                    mix_add_linear(intro_chor, clip * lane.chorus_send, pos)
                    mix_add_linear(intro_dry, clip * (1.0 - 0.5 * lane.chorus_send), pos)
                else:
                    mix_add_linear(intro_dry, clip, pos)
                if lane.reverb_send > 0:
                    mix_add_linear(intro_send, clip * lane.reverb_send, pos)
            else:
                lpos = int(round((ev.beat - intro_beats) * sec_per_beat * SR))
                if lane.chorus_send > 0:
                    mix_add_circular(loop_chor, clip * lane.chorus_send, lpos)
                    mix_add_circular(loop_dry, clip * (1.0 - 0.5 * lane.chorus_send), lpos)
                else:
                    mix_add_circular(loop_dry, clip, lpos)
                if lane.reverb_send > 0:
                    mix_add_circular(loop_send, clip * lane.reverb_send, lpos)

    if np.any(loop_chor):
        loop_dry += apply_stereo_chorus(loop_chor, circular=True)
    loop_wet = convolve_circular(loop_send, ir)
    loop_mix = loop_dry + loop_wet * spec.reverb_wet

    if intro_samples > 0:
        if np.any(intro_chor):
            intro_dry += apply_stereo_chorus(intro_chor, circular=False)
        intro_wet = convolve_linear(intro_send, ir)[:intro_samples]
        intro_mix = intro_dry + intro_wet * spec.reverb_wet
        # Gentle 4ms fade at intro->loop boundary on the intro side so there is zero click
        # while keeping loop_mix[0] completely pure for exact loopEnd -> loopStart seamless wrap!
        seam = min(int(0.004 * SR), intro_samples // 4)
        if seam > 1:
            t = np.linspace(0.0, 1.0, seam)[:, None]
            # Blend final 4ms of intro smoothly toward loop_mix[-seam:] (which continues seamlessly into loop_mix[0]!)
            intro_mix[-seam:] = intro_mix[-seam:] * (1.0 - t) + loop_mix[-seam:] * t
        fade_in = min(128, intro_samples // 10)
        if fade_in > 1:
            intro_mix[:fade_in] *= np.linspace(0.0, 1.0, fade_in)[:, None]
        full = np.vstack([intro_mix, loop_mix])
    else:
        full = loop_mix

    mastered = master_audio(full, spec.target_rms_db, spec.peak_ceiling_db, loop_start_sample=intro_samples)
    loop_start = intro_samples
    loop_end = intro_samples + loop_samples
    return mastered, loop_start, loop_end
