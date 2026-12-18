#!/usr/bin/env python3
"""
Original CC0 Musical Scores for all 18 Astra OST tracks (14 BGM + 4 ME/Pinch).

Unifying "Wind & Stars" rising-5th leitmotif (5 -> 2' -> 3' -> 5' -> 4' -> 3' -> 2' -> 1')
threads across:
  - ah_bgm_title (D major heroic fanfare)
  - ah_bgm_route1 (F major Hoenn adventure anthem)
  - ah_bgm_gym (E minor / G major driving stadium brass)
  - ah_bgm_shrine (A minor / C major starlight hymn)
  - ah_bgm_ending (D major emotional grand reprise)
  - ah_me_victory_boss (D major triumphant brass reprise)
"""

from __future__ import annotations

from typing import Sequence
from gba_synth import NoteEvent, SongSpec, TrackLane, note_to_midi


# ---------------------------------------------------------------------------
# Musical Notation & Arrangement Helpers
# ---------------------------------------------------------------------------

def phrase(start_beat: float, tokens: Sequence[tuple[str | None, float] | tuple[str | None, float, float]],
           default_vel: float = 0.85, transpose: int = 0) -> list[NoteEvent]:
    """Build a list of NoteEvents from (pitch_or_None, dur_beats[, vel]) tuples."""
    events: list[NoteEvent] = []
    cur = start_beat
    for tok in tokens:
        if len(tok) == 2:
            p, d = tok
            v = default_vel
        else:
            p, d, v = tok
        if p is not None:
            m = int(round(note_to_midi(p))) + transpose
            events.append(NoteEvent(cur, max(0.08, d * 0.94), m, v))
        cur += d
    return events


def chord_block(start_beat: float, dur: float, notes: Sequence[str], vel: float = 0.65,
                strum: float = 0.0) -> list[NoteEvent]:
    return [NoteEvent(start_beat + i * strum, dur - i * strum * 0.5, p, vel) for i, p in enumerate(notes)]


def arp_bar(bar_beat: float, notes: Sequence[str], step: float = 0.5, vel: float = 0.68,
            pattern: Sequence[int] | None = None, beats: float = 4.0) -> list[NoteEvent]:
    """Arpeggiate chord tones across a bar."""
    out: list[NoteEvent] = []
    count = int(round(beats / step))
    pat = pattern if pattern is not None else list(range(len(notes)))
    for i in range(count):
        idx = pat[i % len(pat)] % len(notes)
        accent = 1.0 if i % 4 == 0 else (0.86 if i % 2 == 0 else 0.74)
        out.append(NoteEvent(bar_beat + i * step, step * 1.15, notes[idx], vel * accent))
    return out


def walking_bass(bar_beat: float, root: str, fifth: str, approach: str | None = None,
                 style: str = "walk", vel: float = 0.84) -> list[NoteEvent]:
    """Idiomatic GBA/DS bassline patterns per 4-beat bar."""
    r = int(round(note_to_midi(root)))
    f = int(round(note_to_midi(fifth)))
    app = int(round(note_to_midi(approach))) if approach else r + 2
    if style == "walk":
        return [
            NoteEvent(bar_beat + 0.0, 0.9, r, vel),
            NoteEvent(bar_beat + 1.0, 0.9, r + 4 if (f - r) % 12 == 7 else r + 3, vel * 0.84),
            NoteEvent(bar_beat + 2.0, 0.9, f, vel * 0.92),
            NoteEvent(bar_beat + 3.0, 0.9, app, vel * 0.86),
        ]
    if style == "bounce":
        return [
            NoteEvent(bar_beat + 0.0, 0.7, r, vel),
            NoteEvent(bar_beat + 0.75, 0.45, r + 12, vel * 0.74),
            NoteEvent(bar_beat + 1.5, 0.5, f, vel * 0.85),
            NoteEvent(bar_beat + 2.0, 0.7, r, vel * 0.94),
            NoteEvent(bar_beat + 2.75, 0.45, r + 12, vel * 0.76),
            NoteEvent(bar_beat + 3.5, 0.45, app, vel * 0.82),
        ]
    if style == "drive8":
        # Pumping 8th-note battle octave groove
        pts = [r, r + 12, r, r + 12, f, r + 12, r, app]
        return [NoteEvent(bar_beat + i * 0.5, 0.44, p, vel * (1.0 if i % 2 == 0 else 0.78)) for i, p in enumerate(pts)]
    if style == "gallop":
        # Dramatic boss gallop (1 - &a 2 - &a 3 - &a 4 &)
        return [
            NoteEvent(bar_beat + 0.0, 0.42, r, vel),
            NoteEvent(bar_beat + 0.5, 0.22, r, vel * 0.75),
            NoteEvent(bar_beat + 0.75, 0.22, r + 12, vel * 0.82),
            NoteEvent(bar_beat + 1.0, 0.42, r, vel * 0.92),
            NoteEvent(bar_beat + 1.5, 0.42, f, vel * 0.88),
            NoteEvent(bar_beat + 2.0, 0.42, r, vel),
            NoteEvent(bar_beat + 2.5, 0.22, r, vel * 0.75),
            NoteEvent(bar_beat + 2.75, 0.22, r + 12, vel * 0.84),
            NoteEvent(bar_beat + 3.0, 0.42, f, vel * 0.90),
            NoteEvent(bar_beat + 3.5, 0.42, app, vel * 0.88),
        ]
    if style == "sustain":
        return [
            NoteEvent(bar_beat + 0.0, 1.9, r, vel),
            NoteEvent(bar_beat + 2.0, 1.4, f, vel * 0.84),
            NoteEvent(bar_beat + 3.5, 0.45, app, vel * 0.78),
        ]
    # pulse2
    return [
        NoteEvent(bar_beat + 0.0, 1.4, r, vel),
        NoteEvent(bar_beat + 1.5, 0.45, f, vel * 0.78),
        NoteEvent(bar_beat + 2.0, 1.4, r, vel * 0.92),
        NoteEvent(bar_beat + 3.5, 0.45, app, vel * 0.80),
    ]


def drum_bar(bar_beat: float, style: str = "adventure", fill: bool = False,
             crash: bool = False, timpani_note: str | None = None) -> list[NoteEvent]:
    ev: list[NoteEvent] = []
    if crash:
        ev.append(NoteEvent(bar_beat, 1.0, "crash", 0.72))
    if timpani_note:
        ev.append(NoteEvent(bar_beat, 1.0, f"timpani:{timpani_note}", 0.82))

    if style == "adventure":
        ev += [
            NoteEvent(bar_beat + 0.0, 0.5, "kick", 0.92),
            NoteEvent(bar_beat + 1.0, 0.5, "snare", 0.82),
            NoteEvent(bar_beat + 1.5, 0.5, "kick", 0.68),
            NoteEvent(bar_beat + 2.0, 0.5, "kick", 0.86),
            NoteEvent(bar_beat + 2.5, 0.5, "kick", 0.70),
            NoteEvent(bar_beat + 3.0, 0.5, "snare", 0.88),
        ]
        for i in range(8):
            ev.append(NoteEvent(bar_beat + i * 0.5, 0.25, "hh_open" if i == 7 else "hh_closed", 0.55 if i % 2 == 0 else 0.36))
    elif style == "coastal":
        ev += [
            NoteEvent(bar_beat + 0.0, 0.5, "kick", 0.78),
            NoteEvent(bar_beat + 1.5, 0.5, "kick", 0.64),
            NoteEvent(bar_beat + 2.0, 0.5, "bongo_lo", 0.74),
            NoteEvent(bar_beat + 2.5, 0.5, "bongo_hi", 0.68),
            NoteEvent(bar_beat + 3.0, 0.5, "snare", 0.52),
            NoteEvent(bar_beat + 3.5, 0.5, "bongo_hi", 0.72),
        ]
        for i in range(8):
            ev.append(NoteEvent(bar_beat + i * 0.5, 0.25, "shaker", 0.58 if i % 2 == 0 else 0.34))
    elif style == "cozy":
        ev += [
            NoteEvent(bar_beat + 0.0, 0.5, "kick", 0.68),
            NoteEvent(bar_beat + 1.0, 0.5, "shaker", 0.48),
            NoteEvent(bar_beat + 2.0, 0.5, "kick", 0.60),
            NoteEvent(bar_beat + 2.5, 0.5, "shaker", 0.42),
            NoteEvent(bar_beat + 3.0, 0.5, "snare", 0.42),
            NoteEvent(bar_beat + 3.5, 0.5, "shaker", 0.50),
        ]
    elif style == "woods":
        ev += [
            NoteEvent(bar_beat + 0.0, 0.5, "bongo_lo", 0.72),
            NoteEvent(bar_beat + 0.75, 0.5, "bongo_hi", 0.58),
            NoteEvent(bar_beat + 1.5, 0.5, "shaker", 0.52),
            NoteEvent(bar_beat + 2.0, 0.5, "bongo_lo", 0.66),
            NoteEvent(bar_beat + 2.5, 0.5, "bongo_hi", 0.64),
            NoteEvent(bar_beat + 3.0, 0.5, "shaker", 0.60),
            NoteEvent(bar_beat + 3.5, 0.5, "bongo_hi", 0.52),
        ]
    elif style == "battle":
        ev += [
            NoteEvent(bar_beat + 0.0, 0.5, "kick", 0.98),
            NoteEvent(bar_beat + 0.5, 0.5, "kick", 0.68),
            NoteEvent(bar_beat + 1.0, 0.5, "snare", 0.92),
            NoteEvent(bar_beat + 1.75, 0.5, "kick", 0.78),
            NoteEvent(bar_beat + 2.0, 0.5, "kick", 0.95),
            NoteEvent(bar_beat + 2.5, 0.5, "kick", 0.72),
            NoteEvent(bar_beat + 3.0, 0.5, "snare", 0.96),
            NoteEvent(bar_beat + 3.5, 0.5, "kick", 0.68),
        ]
        for i in range(8):
            ev.append(NoteEvent(bar_beat + i * 0.5, 0.25, "hh_open" if i in (3, 7) else "hh_closed", 0.62 if i % 2 == 0 else 0.42))
    elif style == "boss":
        ev += [
            NoteEvent(bar_beat + 0.0, 0.5, "kick", 1.0),
            NoteEvent(bar_beat + 0.5, 0.5, "kick", 0.80),
            NoteEvent(bar_beat + 0.75, 0.5, "kick", 0.72),
            NoteEvent(bar_beat + 1.0, 0.5, "snare", 0.96),
            NoteEvent(bar_beat + 1.5, 0.5, "kick", 0.82),
            NoteEvent(bar_beat + 2.0, 0.5, "kick", 0.96),
            NoteEvent(bar_beat + 2.5, 0.5, "kick", 0.84),
            NoteEvent(bar_beat + 3.0, 0.5, "snare", 1.0),
            NoteEvent(bar_beat + 3.5, 0.5, "snare", 0.65),
        ]
        for i in range(8):
            ev.append(NoteEvent(bar_beat + i * 0.5, 0.25, "hh_open" if i % 4 == 2 else "hh_closed", 0.64))
    elif style == "pinch":
        ev += [
            NoteEvent(bar_beat + 0.0, 0.5, "kick", 1.0),
            NoteEvent(bar_beat + 0.5, 0.5, "kick", 0.86),
            NoteEvent(bar_beat + 1.0, 0.5, "snare", 0.98),
            NoteEvent(bar_beat + 1.5, 0.5, "kick", 0.88),
            NoteEvent(bar_beat + 2.0, 0.5, "kick", 1.0),
            NoteEvent(bar_beat + 2.5, 0.5, "kick", 0.90),
            NoteEvent(bar_beat + 3.0, 0.5, "snare", 1.0),
            NoteEvent(bar_beat + 3.75, 0.5, "kick", 0.84),
        ]
        for i in range(16):
            ev.append(NoteEvent(bar_beat + i * 0.25, 0.2, "hh_closed", 0.58 if i % 4 == 0 else (0.40 if i % 2 == 0 else 0.26)))
    elif style == "march":
        ev += [
            NoteEvent(bar_beat + 0.0, 0.5, "kick", 0.88),
            NoteEvent(bar_beat + 1.0, 0.5, "snare", 0.72),
            NoteEvent(bar_beat + 2.0, 0.5, "kick", 0.84),
            NoteEvent(bar_beat + 3.0, 0.5, "snare", 0.78),
            NoteEvent(bar_beat + 3.5, 0.5, "snare", 0.56),
        ]
        for i in range(4):
            ev.append(NoteEvent(bar_beat + i, 0.25, "hh_closed", 0.45))

    if fill:
        ev += [
            NoteEvent(bar_beat + 2.75, 0.25, "snare", 0.68),
            NoteEvent(bar_beat + 3.0, 0.25, "snare", 0.82),
            NoteEvent(bar_beat + 3.25, 0.25, "snare", 0.74),
            NoteEvent(bar_beat + 3.5, 0.25, "snare", 0.90),
            NoteEvent(bar_beat + 3.75, 0.25, "snare", 0.96),
        ]
    return ev


# ---------------------------------------------------------------------------
# 1. TITLE THEME — "Wind & Stars Overture" (D major, 122 BPM, 4 + 24 bars = 55.1s)
# ---------------------------------------------------------------------------

def score_title() -> SongSpec:
    # Unifying "Wind & Stars" rising-5th leitmotif in D major: A4 -> E5 -> F#5 -> A5 -> G5 -> F#5 -> E5 -> D5
    trumpet = TrackLane("trumpet", gain=0.72, pan=-0.12, reverb_send=0.38, chorus_send=0.18)
    horn = TrackLane("horn", gain=0.68, pan=0.22, reverb_send=0.42, chorus_send=0.22)
    strings = TrackLane("strings", gain=0.58, pan=0.0, reverb_send=0.48, chorus_send=0.30)
    glock = TrackLane("glock", gain=0.42, pan=0.35, reverb_send=0.45)
    harp = TrackLane("harp", gain=0.50, pan=-0.32, reverb_send=0.36)
    bass = TrackLane("bass_tri", gain=0.78, pan=0.0, reverb_send=0.08)
    drums = TrackLane("drum", gain=0.72, pan=0.0, reverb_send=0.24)

    # --- INTRO (4 bars = beats 0..16): Starlight harp & heroic rising-5th brass call ---
    intro_chords = [
        (["D4", "A4", "D5", "F#5"], "D2", "A2"),
        (["G4", "B4", "D5", "G5"], "G2", "D3"),
        (["A4", "C#5", "E5", "A5"], "A2", "E3"),
        (["A4", "D5", "E5", "A5"], "A2", "A2"),
    ]
    for i, (ch, br, bf) in enumerate(intro_chords):
        b = i * 4.0
        harp.notes += arp_bar(b, ch, step=0.5, vel=0.72)
        strings.notes += chord_block(b, 3.9, ch[:3], vel=0.62)
        bass.notes += walking_bass(b, br, bf, style="sustain", vel=0.80)
        drums.notes.append(NoteEvent(b, 1.0, f"timpani:{br.replace('2', '3')}", 0.85))
    drums.notes += [
        NoteEvent(14.0, 0.25, "snare", 0.55), NoteEvent(14.5, 0.25, "snare", 0.65),
        NoteEvent(15.0, 0.25, "snare", 0.78), NoteEvent(15.25, 0.25, "snare", 0.82),
        NoteEvent(15.5, 0.25, "snare", 0.90), NoteEvent(15.75, 0.25, "snare", 0.95),
    ]
    horn.notes += phrase(0.0, [
        ("A4", 1.5), ("E5", 2.5),
        ("G4", 1.5), ("D5", 2.5),
        ("E5", 1.5), ("F#5", 1.5), ("G5", 1.0),
        ("A5", 3.5), (None, 0.5),
    ], default_vel=0.86)
    glock.notes += phrase(0.0, [
        (None, 2.0), ("F#6", 0.5), ("A6", 1.5),
        (None, 2.0), ("G6", 0.5), ("B6", 1.5),
        ("A6", 1.0), ("G6", 1.0), ("F#6", 1.0), ("E6", 1.0),
        ("A6", 2.5), ("E6", 1.5),
    ], default_vel=0.62)

    # --- LOOP (24 bars = beats 16..112): Section A (8), Section A' (8), Section B Grand Bridge (8) ---
    prog = [
        # A (bars 0..7): D - A/C# - Bm - F#m - G - D/F# - Em7 - A7
        (["D4", "F#4", "A4", "D5"], "D2", "A2", "C#2"),
        (["C#4", "E4", "A4", "C#5"], "C#2", "A2", "B1"),
        (["B3", "D4", "F#4", "B4"], "B1", "F#2", "A1"),
        (["A3", "C#4", "F#4", "A4"], "F#2", "C#3", "G2"),
        (["G3", "B3", "D4", "G4"], "G2", "D3", "F#2"),
        (["F#3", "A3", "D4", "F#4"], "F#2", "D3", "E2"),
        (["E3", "G3", "B3", "D4"], "E2", "B2", "A2"),
        (["E3", "A3", "C#4", "G4"], "A2", "E3", "C#3"),
        # A' (bars 8..15): D - A - Bm - G - D - G - A - D
        (["D4", "F#4", "A4", "D5"], "D2", "A2", "A2"),
        (["E4", "A4", "C#5", "E5"], "A2", "E3", "B2"),
        (["B3", "D4", "F#4", "B4"], "B1", "F#2", "A1"),
        (["G3", "B3", "D4", "G4"], "G2", "D3", "F#2"),
        (["D4", "F#4", "A4", "D5"], "D2", "A2", "G2"),
        (["G3", "B3", "D4", "G4"], "G2", "D3", "A2"),
        (["E4", "A4", "C#5", "E5"], "A2", "E3", "A2"),
        (["D4", "F#4", "A4", "D5"], "D2", "A2", "Bb2"),
        # B (bars 16..23): Heroic Modulation Lift Bb - C - D - D - Bb - C - Asus4 - A7
        (["D4", "F4", "Bb4", "D5"], "Bb2", "F3", "C3"),
        (["E4", "G4", "C5", "E5"], "C3", "G3", "D3"),
        (["F#4", "A4", "D5", "F#5"], "D2", "A2", "C3"),
        (["F#4", "A4", "D5", "A5"], "D2", "A2", "Bb2"),
        (["D4", "F4", "Bb4", "D5"], "Bb2", "F3", "C3"),
        (["E4", "G4", "C5", "E5"], "C3", "G3", "A2"),
        (["E4", "A4", "D5", "E5"], "A2", "E3", "G2"),
        (["E4", "A4", "C#5", "G5"], "A2", "E3", "C#3"),
    ]
    for i, (ch, br, bf, bapp) in enumerate(prog):
        b = 16.0 + i * 4.0
        strings.notes += chord_block(b, 3.9, ch[:3], vel=0.58 if i < 16 else 0.72)
        harp.notes += arp_bar(b, ch, step=0.5, vel=0.64)
        bass.notes += walking_bass(b, br, bf, bapp, style="march" if i >= 16 else "bounce", vel=0.86)
        drums.notes += drum_bar(
            b,
            style="adventure" if i < 16 else "march",
            fill=(i in (7, 15, 23)),
            crash=(i in (0, 8, 16, 20)),
            timpani_note=(br.replace("1", "3").replace("2", "3") if i in (0, 8, 16, 18, 20, 22) else None),
        )

    # Trumpet Heroic Melody — opens with the signature "Wind & Stars" rising-5th motif!
    trumpet.notes += phrase(16.0, [
        # A (bars 0..7)
        ("A4", 0.75), ("E5", 1.25), ("F#5", 1.0), ("A5", 1.0),
        ("G5", 1.0), ("F#5", 0.5), ("E5", 1.5), ("C#5", 1.0),
        ("D5", 1.5), ("F#5", 0.5), ("B5", 1.0), ("A5", 1.0),
        ("F#5", 2.5), ("E5", 0.5), ("D5", 1.0),
        ("B4", 0.75), ("D5", 0.75), ("G5", 1.5), ("F#5", 1.0),
        ("A5", 1.5), ("F#5", 0.5), ("D5", 2.0),
        ("E5", 1.0), ("F#5", 1.0), ("G5", 1.0), ("B5", 1.0),
        ("A5", 3.0), (None, 1.0),
        # A' (bars 8..15)
        ("A4", 0.75), ("E5", 1.25), ("F#5", 1.0), ("A5", 1.0),
        ("C#6", 1.5), ("B5", 0.5), ("A5", 1.0), ("E5", 1.0),
        ("F#5", 1.0), ("B5", 1.0), ("A5", 1.0), ("F#5", 1.0),
        ("G5", 1.5), ("A5", 0.5), ("B5", 2.0),
        ("A5", 1.0), ("F#5", 1.0), ("D5", 1.0), ("A5", 1.0),
        ("B5", 1.5), ("G5", 0.5), ("E5", 2.0),
        ("A5", 1.0), ("G5", 0.5), ("F#5", 0.5), ("E5", 1.0), ("F#5", 1.0),
        ("D5", 3.0), (None, 1.0),
        # B (bars 16..23) — Bold Bb->C->D lift!
        ("F5", 1.0), ("Bb5", 1.5), ("A5", 0.5), ("F5", 1.0),
        ("G5", 1.0), ("C6", 1.5), ("B5", 0.5), ("G5", 1.0),
        ("A5", 1.5), ("D6", 1.5), ("C#6", 1.0),
        ("A5", 3.0), ("F#5", 1.0),
        ("Bb5", 1.5), ("A5", 0.5), ("G5", 1.0), ("F5", 1.0),
        ("C6", 1.5), ("B5", 0.5), ("A5", 1.0), ("G5", 1.0),
        ("A5", 2.0), ("D6", 2.0),
        ("E6", 2.5), ("C#6", 1.5),
    ], default_vel=0.90)

    # Warm Hoenn French Horn counter-melody
    horn.notes += phrase(16.0, [
        ("F#4", 2.0), ("A4", 2.0),
        ("E4", 2.0), ("A4", 2.0),
        ("F#4", 1.5), ("D4", 0.5), ("F#4", 2.0),
        ("C#4", 2.0), ("F#4", 2.0),
        ("G4", 2.0), ("B4", 2.0),
        ("A4", 2.0), ("F#4", 2.0),
        ("G4", 1.0), ("A4", 1.0), ("B4", 2.0),
        ("C#5", 2.5), ("E5", 1.5),
        # A'
        ("F#4", 1.5), ("A4", 0.5), ("D5", 2.0),
        ("E5", 2.0), ("C#5", 2.0),
        ("D5", 2.0), ("B4", 2.0),
        ("B4", 1.0), ("C#5", 1.0), ("D5", 2.0),
        ("F#4", 2.0), ("A4", 2.0),
        ("G4", 2.0), ("B4", 2.0),
        ("C#5", 2.0), ("A4", 2.0),
        ("F#4", 3.0), ("A4", 1.0),
        # B
        ("D5", 2.0), ("F5", 2.0),
        ("E5", 2.0), ("G5", 2.0),
        ("F#5", 2.0), ("A5", 2.0),
        ("D5", 2.0), ("F#5", 2.0),
        ("F5", 2.0), ("D5", 2.0),
        ("G5", 2.0), ("E5", 2.0),
        ("D5", 2.0), ("E5", 2.0),
        ("E5", 2.0), ("A4", 2.0),
    ], default_vel=0.76)

    # Glockenspiel starlight sparkles on phrase peaks
    for bar_i in (0, 2, 4, 7, 8, 11, 15, 18, 22):
        b = 16.0 + bar_i * 4.0
        glock.notes += phrase(b + 2.0, [("A6", 0.5), ("F#6", 0.5), ("D6", 1.0)], default_vel=0.52)

    return SongSpec(
        id="ah_bgm_title", title="Wind & Stars Overture", title_ko="바람과 별의 서곡 (타이틀)",
        kind="bgm", mood="모험·웅장·희망",
        brief="아스트라 메인 타이틀곡. 호엔풍 브라스와 하프, 글로켄슈필이 상승 5도 주제를 힘차게 연주한다.",
        bpm=122, beats_per_bar=4, intro_bars=4, loop_bars=24,
        lanes=[trumpet, horn, strings, glock, harp, bass, drums],
        reverb_rt60=1.7, reverb_wet=0.28,
    )


# ---------------------------------------------------------------------------
# 2. DAWNING PORT — "Sea Breeze & Sails" (G major, 112 BPM, 2 + 24 bars = 55.7s)
# ---------------------------------------------------------------------------

def score_port() -> SongSpec:
    flute = TrackLane("flute", gain=0.78, pan=-0.10, reverb_send=0.36, chorus_send=0.14)
    marimba = TrackLane("marimba", gain=0.66, pan=0.28, reverb_send=0.28)
    guitar = TrackLane("guitar", gain=0.68, pan=-0.30, reverb_send=0.26)
    epiano = TrackLane("epiano", gain=0.48, pan=0.18, reverb_send=0.32)
    bass = TrackLane("bass_tri", gain=0.76, pan=0.0, reverb_send=0.06)
    drums = TrackLane("drum", gain=0.62, pan=0.0, reverb_send=0.18)

    # Intro (2 bars): breezy guitar & marimba harbor pickup
    for i, ch in enumerate((["G3", "B3", "D4", "G4"], ["C4", "E4", "G4", "D5"])):
        b = i * 4.0
        guitar.notes += arp_bar(b, ch, step=0.5, vel=0.72)
        marimba.notes += arp_bar(b, [n.replace("3", "5").replace("4", "5") for n in ch], step=0.5, vel=0.58, pattern=[0, 2, 1, 3])
        bass.notes += walking_bass(b, "G2" if i == 0 else "C2", "D3" if i == 0 else "G2", style="sustain", vel=0.74)
        drums.notes += drum_bar(b, style="coastal", fill=(i == 1))

    # Loop (24 bars): A (8), A' (8), B (8)
    prog = [
        # A: G - Bm - C - D - Em - Bm - Am7 - D7
        (["G3", "B3", "D4", "G4"], "G2", "D3", "A2"),
        (["B3", "D4", "F#4", "B4"], "B2", "F#3", "C3"),
        (["C4", "E4", "G4", "C5"], "C3", "G3", "D3"),
        (["D4", "F#4", "A4", "D5"], "D3", "A3", "E3"),
        (["E3", "G3", "B3", "E4"], "E2", "B2", "D2"),
        (["B3", "D4", "F#4", "B4"], "B2", "F#3", "A2"),
        (["A3", "C4", "E4", "G4"], "A2", "E3", "D3"),
        (["D3", "F#3", "A3", "C4"], "D2", "A2", "F#2"),
        # A': G - D/F# - Em - G/D - C - G/B - Am7 - D7
        (["G3", "B3", "D4", "G4"], "G2", "D3", "F#2"),
        (["F#3", "A3", "D4", "F#4"], "F#2", "D3", "E2"),
        (["E3", "G3", "B3", "E4"], "E2", "B2", "D2"),
        (["D3", "G3", "B3", "D4"], "D2", "G2", "C2"),
        (["C3", "E3", "G3", "C4"], "C2", "G2", "B2"),
        (["B3", "D4", "G4", "B4"], "B2", "G3", "A2"),
        (["A3", "C4", "E4", "G4"], "A2", "E3", "D3"),
        (["D3", "F#3", "A3", "C4"], "D2", "A2", "C3"),
        # B (Sunny pier breeze): Cmaj7 - D6 - Bm7 - Em7 - Am7 - D7 - G - D7
        (["C4", "E4", "G4", "B4"], "C3", "G3", "D3"),
        (["D4", "F#4", "A4", "B4"], "D3", "A3", "B2"),
        (["B3", "D4", "F#4", "A4"], "B2", "F#3", "E2"),
        (["E3", "G3", "B3", "D4"], "E2", "B2", "A2"),
        (["A3", "C4", "E4", "G4"], "A2", "E3", "D3"),
        (["D4", "F#4", "A4", "C5"], "D3", "A3", "G2"),
        (["G3", "B3", "D4", "G4"], "G2", "D3", "A2"),
        (["D4", "F#4", "A4", "C5"], "D3", "A3", "F#2"),
    ]
    for i, (ch, br, bf, ba) in enumerate(prog):
        b = 8.0 + i * 4.0
        guitar.notes += arp_bar(b, ch, step=0.5, vel=0.66, pattern=[0, 1, 2, 3, 2, 1, 2, 3])
        epiano.notes += chord_block(b, 2.0, ch[:3], vel=0.44) + chord_block(b + 2.5, 1.4, ch[1:], vel=0.38)
        bass.notes += walking_bass(b, br, bf, ba, style="walk", vel=0.80)
        drums.notes += drum_bar(b, style="coastal", fill=(i in (7, 15, 23)), crash=(i in (0, 16)))

    flute.notes += phrase(8.0, [
        # A
        ("D5", 0.5), ("G5", 1.0), ("A5", 0.5), ("B5", 1.5), ("A5", 0.5),
        ("F#5", 1.5), ("D5", 0.5), ("F#5", 1.0), ("G5", 1.0),
        ("E5", 1.0), ("G5", 0.5), ("C6", 1.5), ("B5", 1.0),
        ("A5", 2.5), ("F#5", 0.5), ("D5", 1.0),
        ("G5", 1.0), ("B5", 0.5), ("E6", 1.5), ("D6", 1.0),
        ("B5", 1.5), ("A5", 0.5), ("F#5", 2.0),
        ("E5", 1.0), ("G5", 0.5), ("A5", 1.5), ("B5", 1.0),
        ("A5", 2.5), (None, 1.5),
        # A'
        ("B5", 1.0), ("G5", 0.5), ("D5", 1.5), ("G5", 1.0),
        ("A5", 1.5), ("F#5", 0.5), ("D5", 2.0),
        ("G5", 1.0), ("A5", 0.5), ("B5", 1.5), ("E6", 1.0),
        ("D6", 2.0), ("B5", 1.0), ("G5", 1.0),
        ("E5", 0.5), ("G5", 0.5), ("C6", 1.5), ("B5", 0.5), ("A5", 1.0),
        ("B5", 1.5), ("G5", 0.5), ("D5", 2.0),
        ("E5", 1.0), ("A5", 1.0), ("G5", 1.0), ("F#5", 1.0),
        ("G5", 2.5), (None, 1.5),
        # B
        ("E6", 1.5), ("D6", 0.5), ("C6", 1.0), ("B5", 1.0),
        ("A5", 1.5), ("B5", 0.5), ("A5", 1.0), ("F#5", 1.0),
        ("D6", 1.5), ("C6", 0.5), ("B5", 1.0), ("A5", 1.0),
        ("G5", 2.0), ("B5", 1.0), ("E5", 1.0),
        ("A5", 1.0), ("B5", 0.5), ("C6", 1.5), ("B5", 1.0),
        ("A5", 1.0), ("G5", 0.5), ("F#5", 1.5), ("D5", 1.0),
        ("G5", 1.5), ("B5", 0.5), ("D6", 2.0),
        ("A5", 2.5), (None, 1.5),
    ], default_vel=0.86)

    # Playful marimba syncopation
    for i in range(24):
        b = 8.0 + i * 4.0
        ch = prog[i][0]
        hi = [n.replace("3", "5").replace("4", "5") for n in ch]
        marimba.notes += [
            NoteEvent(b + 0.5, 0.4, hi[0], 0.52),
            NoteEvent(b + 1.5, 0.4, hi[2], 0.56),
            NoteEvent(b + 2.5, 0.4, hi[1], 0.50),
            NoteEvent(b + 3.25, 0.4, hi[3], 0.58),
        ]

    return SongSpec(
        id="ah_bgm_port", title="Dawning Port Breeze", title_ko="여명항의 바닷바람",
        kind="bgm", mood="항구·산들바람·평화",
        brief="어쿠스틱 기타 아르페지오와 플루트, 마림바, 봉고 리듬이 어우러진 밝은 해안 마을 테마.",
        bpm=112, beats_per_bar=4, intro_bars=2, loop_bars=24,
        lanes=[flute, marimba, guitar, epiano, bass, drums],
        reverb_rt60=1.35, reverb_wet=0.22,
    )


# ---------------------------------------------------------------------------
# 3. ORBIS LAB — "Curious Starlight" (C major, 120 BPM, 2 + 22 bars = 48.0s)
# ---------------------------------------------------------------------------

def score_lab() -> SongSpec:
    pulse = TrackLane("pulse25", gain=0.60, pan=-0.12, reverb_send=0.24, chorus_send=0.14)
    marimba = TrackLane("marimba", gain=0.68, pan=0.26, reverb_send=0.26)
    epiano = TrackLane("epiano", gain=0.60, pan=-0.24, reverb_send=0.28)
    glock = TrackLane("glock", gain=0.38, pan=0.35, reverb_send=0.35)
    bass = TrackLane("bass_tri", gain=0.78, pan=0.0, reverb_send=0.06)
    drums = TrackLane("drum", gain=0.56, pan=0.0, reverb_send=0.16)

    # Intro (2 bars): quirky bouncy lab marimba cadence
    for i, ch in enumerate((["C4", "E4", "G4", "B4"], ["F4", "A4", "C5", "G5"])):
        b = i * 4.0
        marimba.notes += arp_bar(b, ch, step=0.5, vel=0.72, pattern=[0, 2, 1, 3, 2, 3, 1, 2])
        epiano.notes += chord_block(b, 1.8, ch[:3], vel=0.55) + chord_block(b + 2.0, 1.8, ch[1:], vel=0.52)
        bass.notes += walking_bass(b, "C2" if i == 0 else "F2", "G2" if i == 0 else "C3", style="bounce", vel=0.78)
        drums.notes += drum_bar(b, style="cozy", fill=(i == 1))

    prog = [
        # A (8): C - G/B - Am7 - Em - F - C/E - Dm7 - G7
        (["C4", "E4", "G4", "C5"], "C2", "G2", "B2"),
        (["B3", "D4", "G4", "B4"], "B2", "G3", "A2"),
        (["A3", "C4", "E4", "G4"], "A2", "E3", "G2"),
        (["G3", "B3", "E4", "G4"], "E2", "B2", "F2"),
        (["F3", "A3", "C4", "F4"], "F2", "C3", "E2"),
        (["E3", "G3", "C4", "E4"], "E2", "C3", "D2"),
        (["D3", "F3", "A3", "C4"], "D2", "A2", "G2"),
        (["G3", "B3", "D4", "F4"], "G2", "D3", "B2"),
        # A' (8): C - E7 - Am - Gm7/C7 - F - Fm - C/G - G7
        (["C4", "E4", "G4", "C5"], "C2", "G2", "E2"),
        (["E4", "G#4", "B4", "D5"], "E2", "B2", "A2"),
        (["A3", "C4", "E4", "A4"], "A2", "E3", "G2"),
        (["G3", "Bb3", "C4", "E4"], "C2", "G2", "F2"),
        (["F3", "A3", "C4", "F4"], "F2", "C3", "F2"),
        (["F3", "Ab3", "C4", "F4"], "F2", "C3", "G2"),
        (["G3", "C4", "E4", "G4"], "G2", "E3", "G2"),
        (["G3", "B3", "D4", "F4"], "G2", "D3", "A2"),
        # B (6 bars quirky research bridge): Am7 - D7 - Fmaj7 - G6 - Dm7 - G7
        (["A3", "C4", "E4", "G4"], "A2", "E3", "D2"),
        (["D4", "F#4", "A4", "C5"], "D2", "A2", "F2"),
        (["F3", "A3", "C4", "E4"], "F2", "C3", "G2"),
        (["G3", "B3", "D4", "E4"], "G2", "D3", "D2"),
        (["D3", "F3", "A3", "C4"], "D2", "A2", "G2"),
        (["G3", "B3", "D4", "F4"], "G2", "D3", "B2"),
    ]
    for i, (ch, br, bf, ba) in enumerate(prog):
        b = 8.0 + i * 4.0
        epiano.notes += chord_block(b, 1.5, ch[:3], vel=0.56) + chord_block(b + 2.0, 1.5, ch[1:], vel=0.50)
        marimba.notes += arp_bar(b, ch, step=0.5, vel=0.60, pattern=[0, 1, 2, 1, 3, 2, 1, 0])
        bass.notes += walking_bass(b, br, bf, ba, style="walk", vel=0.82)
        drums.notes += drum_bar(b, style="cozy", fill=(i in (7, 15, 21)))

    pulse.notes += phrase(8.0, [
        # A
        ("E5", 0.5), ("G5", 0.5), ("C6", 1.0), ("B5", 0.5), ("G5", 0.5), ("E5", 1.0),
        ("D5", 0.5), ("G5", 0.5), ("B5", 1.5), ("A5", 0.5), ("G5", 1.0),
        ("E5", 0.5), ("A5", 1.0), ("G5", 0.5), ("E5", 1.0), ("C5", 1.0),
        ("B4", 0.5), ("E5", 1.5), ("G5", 1.0), ("E5", 1.0),
        ("F5", 0.5), ("A5", 0.5), ("C6", 1.0), ("B5", 0.5), ("A5", 1.5),
        ("G5", 1.0), ("E5", 0.5), ("C5", 1.5), ("E5", 1.0),
        ("F5", 0.5), ("D5", 0.5), ("A5", 1.0), ("G5", 0.5), ("F5", 0.5), ("E5", 1.0),
        ("D5", 2.5), (None, 1.5),
        # A'
        ("E5", 0.5), ("G5", 0.5), ("C6", 1.0), ("E6", 1.0), ("D6", 1.0),
        ("B5", 1.0), ("G#5", 0.5), ("E5", 1.5), ("B5", 1.0),
        ("C6", 1.0), ("A5", 0.5), ("E5", 1.5), ("A5", 1.0),
        ("Bb5", 1.0), ("A5", 0.5), ("G5", 1.5), ("E5", 1.0),
        ("F5", 0.5), ("A5", 0.5), ("C6", 1.5), ("A5", 1.5),
        ("Ab5", 1.0), ("F5", 0.5), ("C5", 1.5), ("Ab5", 1.0),
        ("G5", 1.0), ("E5", 0.5), ("C5", 1.0), ("E5", 0.5), ("G5", 1.0),
        ("D5", 2.5), (None, 1.5),
        # B (6 bars)
        ("C6", 0.5), ("A5", 0.5), ("E5", 1.0), ("A5", 1.0), ("G5", 1.0),
        ("F#5", 0.5), ("A5", 0.5), ("C6", 1.5), ("A5", 1.5),
        ("E5", 0.5), ("A5", 0.5), ("C6", 1.0), ("B5", 0.5), ("A5", 1.5),
        ("B5", 1.0), ("G5", 0.5), ("D5", 1.5), ("E5", 1.0),
        ("F5", 0.5), ("G5", 0.5), ("A5", 1.0), ("B5", 1.0), ("C6", 1.0),
        ("D6", 2.0), ("B5", 1.0), ("G5", 1.0),
    ], default_vel=0.80)

    for i in (0, 4, 8, 12, 16, 20):
        b = 8.0 + i * 4.0
        glock.notes += phrase(b, [("C6", 0.5), ("E6", 0.5), ("G6", 1.0)], default_vel=0.45)

    return SongSpec(
        id="ah_bgm_lab", title="Orbis Research Lab", title_ko="오르비스 연구소",
        kind="bgm", mood="호기심·경쾌·연구소",
        brief="통통 튀는 마림바와 로즈 피아노, 25% 펄스 선율로 모험의 시작을 알리는 박사 연구소 테마.",
        bpm=120, beats_per_bar=4, intro_bars=2, loop_bars=22,
        lanes=[pulse, marimba, epiano, glock, bass, drums],
        reverb_rt60=1.2, reverb_wet=0.20,
    )


# ---------------------------------------------------------------------------
# 4. MONSTER CENTER — "Warm Sanctuary" (Bb major, 106 BPM, 2 + 20 bars = 49.8s)
# ---------------------------------------------------------------------------

def score_center() -> SongSpec:
    epiano = TrackLane("epiano", gain=0.72, pan=-0.16, reverb_send=0.34, chorus_send=0.16)
    glock = TrackLane("glock", gain=0.58, pan=0.24, reverb_send=0.38)
    flute = TrackLane("flute", gain=0.70, pan=0.06, reverb_send=0.32)
    guitar = TrackLane("guitar", gain=0.46, pan=-0.28, reverb_send=0.22)
    bass = TrackLane("bass_tri", gain=0.74, pan=0.0, reverb_send=0.06)
    drums = TrackLane("drum", gain=0.48, pan=0.0, reverb_send=0.16)

    # Intro (2 bars): soothing bell + Rhodes welcome
    for i, ch in enumerate((["Bb3", "D4", "F4", "A4"], ["Eb4", "G4", "Bb4", "F5"])):
        b = i * 4.0
        epiano.notes += chord_block(b, 3.8, ch, vel=0.62, strum=0.06)
        glock.notes += arp_bar(b, [n.replace("3", "5").replace("4", "5") for n in ch], step=1.0, vel=0.60)
        bass.notes += walking_bass(b, "Bb2" if i == 0 else "Eb2", "F3" if i == 0 else "Bb2", style="sustain", vel=0.72)

    prog = [
        # A (8): Bb - F/A - Gm7 - Dm7 - Eb - Bb/D - Cm7 - F7
        (["Bb3", "D4", "F4", "Bb4"], "Bb2", "F3", "A2"),
        (["A3", "C4", "F4", "A4"], "A2", "F3", "G2"),
        (["G3", "Bb3", "D4", "F4"], "G2", "D3", "F2"),
        (["F3", "A3", "C4", "D4"], "D2", "A2", "Eb2"),
        (["Eb3", "G3", "Bb3", "Eb4"], "Eb2", "Bb2", "D2"),
        (["D3", "F3", "Bb3", "D4"], "D2", "Bb2", "C2"),
        (["C3", "Eb3", "G3", "Bb3"], "C2", "G2", "F2"),
        (["F3", "A3", "C4", "Eb4"], "F2", "C3", "A2"),
        # A' (8): Bb - D7 - Gm7 - Fm7/Bb7 - Eb - Ebm - Bb/F - F7
        (["Bb3", "D4", "F4", "Bb4"], "Bb2", "F3", "D2"),
        (["D4", "F#4", "A4", "C5"], "D2", "A2", "G2"),
        (["G3", "Bb3", "D4", "F4"], "G2", "D3", "F2"),
        (["F3", "Ab3", "Bb3", "D4"], "Bb2", "F3", "Eb2"),
        (["Eb3", "G3", "Bb3", "Eb4"], "Eb2", "Bb2", "Eb2"),
        (["Eb3", "Gb3", "Bb3", "Eb4"], "Eb2", "Bb2", "F2"),
        (["F3", "Bb3", "D4", "F4"], "F2", "D3", "F2"),
        (["F3", "A3", "C4", "Eb4"], "F2", "C3", "A2"),
        # B (4 bars comforting lullaby turnaround): Eb - Dm7 - Cm7 - F7
        (["Eb3", "G3", "Bb3", "D4"], "Eb2", "Bb2", "D2"),
        (["D3", "F3", "A3", "C4"], "D2", "A2", "C2"),
        (["C3", "Eb3", "G3", "Bb3"], "C2", "G2", "F2"),
        (["F3", "A3", "C4", "Eb4"], "F2", "C3", "A2"),
    ]
    for i, (ch, br, bf, ba) in enumerate(prog):
        b = 8.0 + i * 4.0
        epiano.notes += chord_block(b, 1.9, ch, vel=0.58, strum=0.04) + chord_block(b + 2.0, 1.9, ch, vel=0.50, strum=0.04)
        guitar.notes += arp_bar(b, ch, step=0.5, vel=0.46, pattern=[0, 2, 1, 3])
        bass.notes += walking_bass(b, br, bf, ba, style="pulse2", vel=0.74)
        drums.notes += drum_bar(b, style="cozy", fill=(i in (7, 15, 19)))

    flute.notes += phrase(8.0, [
        # A
        ("F5", 1.0), ("Bb5", 1.0), ("A5", 0.5), ("G5", 0.5), ("F5", 1.0),
        ("C6", 1.5), ("A5", 0.5), ("F5", 2.0),
        ("D5", 0.5), ("G5", 1.0), ("A5", 0.5), ("Bb5", 1.0), ("A5", 1.0),
        ("F5", 2.5), ("D5", 0.5), ("F5", 1.0),
        ("G5", 1.0), ("Bb5", 0.5), ("Eb6", 1.5), ("D6", 1.0),
        ("Bb5", 1.5), ("F5", 0.5), ("D5", 2.0),
        ("Eb5", 1.0), ("G5", 0.5), ("Bb5", 1.5), ("A5", 1.0),
        ("F5", 2.5), (None, 1.5),
        # A'
        ("F5", 1.0), ("Bb5", 1.0), ("D6", 1.0), ("C6", 1.0),
        ("A5", 1.5), ("F#5", 0.5), ("D5", 2.0),
        ("G5", 1.0), ("A5", 0.5), ("Bb5", 1.5), ("D6", 1.0),
        ("C6", 1.5), ("Bb5", 0.5), ("Ab5", 1.0), ("F5", 1.0),
        ("G5", 1.0), ("Bb5", 1.0), ("Eb6", 1.5), ("D6", 0.5),
        ("C6", 1.5), ("Bb5", 0.5), ("Gb5", 2.0),
        ("F5", 1.0), ("Bb5", 1.0), ("D6", 1.0), ("C6", 1.0),
        ("A5", 2.5), (None, 1.5),
        # B
        ("G5", 1.0), ("Bb5", 1.0), ("D6", 1.5), ("C6", 0.5),
        ("A5", 1.5), ("F5", 0.5), ("D5", 2.0),
        ("Eb5", 1.0), ("G5", 1.0), ("Bb5", 1.0), ("C6", 1.0),
        ("A5", 2.5), ("F5", 1.5),
    ], default_vel=0.80)

    # Gentle glockenspiel double on downbeats/cadences
    for i in range(0, 20, 2):
        b = 8.0 + i * 4.0
        ch = prog[i][0]
        hi = [n.replace("3", "5").replace("4", "5") for n in ch]
        glock.notes += [NoteEvent(b + 0.0, 0.8, hi[3], 0.50), NoteEvent(b + 2.0, 0.8, hi[2], 0.44)]

    return SongSpec(
        id="ah_bgm_center", title="Monster Center Haven", title_ko="몬스터 센터의 온기",
        kind="bgm", mood="따뜻함·안정·회복",
        brief="로즈 피아노와 글로켄슈필, 부드러운 플루트가 지친 동료를 맞이하는 포근한 회복 센터 테마.",
        bpm=106, beats_per_bar=4, intro_bars=2, loop_bars=20,
        lanes=[epiano, glock, flute, guitar, bass, drums],
        reverb_rt60=1.55, reverb_wet=0.26,
    )


# ---------------------------------------------------------------------------
# 5. ROUTE 1 — "Sunlit Trail" (F major, 134 BPM, 2 + 26 bars = 50.1s)
# ---------------------------------------------------------------------------

def score_route1() -> SongSpec:
    # Unifying "Wind & Stars" rising-5th leitmotif in F major: C5 -> G5 -> A5 -> C6 -> Bb5 -> A5 -> G5 -> F5
    trumpet = TrackLane("trumpet", gain=0.72, pan=-0.14, reverb_send=0.28, chorus_send=0.14)
    pulse = TrackLane("pulse25", gain=0.58, pan=0.20, reverb_send=0.22)
    horn = TrackLane("horn", gain=0.56, pan=0.28, reverb_send=0.30)
    guitar = TrackLane("guitar", gain=0.58, pan=-0.28, reverb_send=0.20)
    bass = TrackLane("bass_slap", gain=0.78, pan=0.0, reverb_send=0.06)
    drums = TrackLane("drum", gain=0.74, pan=0.0, reverb_send=0.18)

    # Intro (2 bars): energetic snare/brass road launch!
    for i, (ch, br, bf) in enumerate((
        (["F4", "A4", "C5", "F5"], "F2", "C3"),
        (["G4", "Bb4", "C5", "E5"], "C2", "G2"),
    )):
        b = i * 4.0
        guitar.notes += arp_bar(b, ch, step=0.5, vel=0.72)
        bass.notes += walking_bass(b, br, bf, style="bounce", vel=0.84)
        drums.notes += drum_bar(b, style="adventure", fill=(i == 1), crash=(i == 0))
    trumpet.notes += phrase(0.0, [
        ("C5", 0.5), ("F5", 0.5), ("G5", 0.5), ("A5", 1.5), ("G5", 1.0),
        ("A5", 0.5), ("Bb5", 0.5), ("C6", 2.0), (None, 1.0),
    ], default_vel=0.86)

    prog = [
        # A (8): F - C/E - Dm - Am - Bb - F/A - Gm7 - C7
        (["F4", "A4", "C5", "F5"], "F2", "C3", "E2"),
        (["E4", "G4", "C5", "E5"], "E2", "C3", "D2"),
        (["D4", "F4", "A4", "D5"], "D2", "A2", "C2"),
        (["C4", "E4", "A4", "C5"], "A2", "E3", "Bb2"),
        (["Bb3", "D4", "F4", "Bb4"], "Bb2", "F3", "A2"),
        (["A3", "C4", "F4", "A4"], "A2", "F3", "G2"),
        (["G3", "Bb3", "D4", "F4"], "G2", "D3", "C2"),
        (["G3", "Bb3", "C4", "E4"], "C2", "G2", "E2"),
        # A' (8): F - A7 - Dm - F7 - Bb - C - F - C7
        (["F4", "A4", "C5", "F5"], "F2", "C3", "A2"),
        (["E4", "A4", "C#5", "G5"], "A2", "E3", "D2"),
        (["D4", "F4", "A4", "D5"], "D2", "A2", "C2"),
        (["Eb4", "F4", "A4", "C5"], "F2", "C3", "Bb2"),
        (["Bb3", "D4", "F4", "Bb4"], "Bb2", "F3", "C3"),
        (["C4", "E4", "G4", "C5"], "C3", "G3", "F2"),
        (["F4", "A4", "C5", "F5"], "F2", "C3", "G2"),
        (["C4", "E4", "G4", "Bb4"], "C2", "G2", "Bb2"),
        # B (10 bars upbeat Hoenn bridge): Bb - C - Am7 - Dm7 - Gm7 - C7 - F - F7 - Bb - C7
        (["Bb3", "D4", "F4", "Bb4"], "Bb2", "F3", "C3"),
        (["C4", "E4", "G4", "C5"], "C3", "G3", "A2"),
        (["A3", "C4", "E4", "G4"], "A2", "E3", "D2"),
        (["D4", "F4", "A4", "C5"], "D2", "A2", "G2"),
        (["G3", "Bb3", "D4", "F4"], "G2", "D3", "C2"),
        (["C4", "E4", "G4", "Bb4"], "C2", "G2", "F2"),
        (["F4", "A4", "C5", "F5"], "F2", "C3", "Eb2"),
        (["Eb4", "F4", "A4", "C5"], "F2", "C3", "Bb2"),
        (["Bb3", "D4", "F4", "Bb4"], "Bb2", "F3", "C3"),
        (["C4", "E4", "G4", "Bb4"], "C3", "G3", "E2"),
    ]
    for i, (ch, br, bf, ba) in enumerate(prog):
        b = 8.0 + i * 4.0
        guitar.notes += arp_bar(b, ch, step=0.5, vel=0.62)
        bass.notes += walking_bass(b, br, bf, ba, style="bounce", vel=0.84)
        drums.notes += drum_bar(b, style="adventure", fill=(i in (7, 15, 25)), crash=(i in (0, 8, 16)))

    # Trumpet + Pulse lead featuring the "Wind & Stars" rising-5th hook in F!
    mel = phrase(8.0, [
        # A
        ("C5", 0.5), ("G5", 1.0), ("A5", 0.5), ("C6", 1.0), ("Bb5", 0.5), ("A5", 0.5),
        ("G5", 1.0), ("E5", 0.5), ("C5", 1.5), ("G5", 1.0),
        ("F5", 0.5), ("A5", 1.0), ("D6", 1.5), ("C6", 1.0),
        ("A5", 2.0), ("E5", 1.0), ("F5", 1.0),
        ("D5", 0.5), ("F5", 0.5), ("Bb5", 1.0), ("A5", 0.5), ("G5", 0.5), ("F5", 1.0),
        ("A5", 1.5), ("F5", 0.5), ("C5", 2.0),
        ("D5", 0.5), ("G5", 1.0), ("A5", 0.5), ("Bb5", 1.0), ("A5", 1.0),
        ("G5", 2.5), (None, 1.5),
        # A'
        ("C5", 0.5), ("G5", 1.0), ("A5", 0.5), ("C6", 1.5), ("F6", 0.5),
        ("E6", 1.0), ("C#6", 0.5), ("A5", 1.5), ("G5", 1.0),
        ("F5", 0.5), ("A5", 1.0), ("D6", 1.0), ("C6", 0.5), ("A5", 1.0),
        ("C6", 1.5), ("Eb6", 1.5), ("C6", 1.0),
        ("D6", 1.0), ("Bb5", 0.5), ("F5", 1.5), ("D6", 1.0),
        ("C6", 1.0), ("G5", 0.5), ("E5", 1.5), ("G5", 1.0),
        ("F5", 1.0), ("A5", 0.5), ("C6", 1.5), ("A5", 1.0),
        ("G5", 2.5), (None, 1.5),
        # B (10 bars)
        ("D6", 1.0), ("Bb5", 0.5), ("F5", 1.0), ("Bb5", 0.5), ("D6", 1.0),
        ("E6", 1.0), ("C6", 0.5), ("G5", 1.5), ("C6", 1.0),
        ("C6", 1.0), ("A5", 0.5), ("E5", 1.5), ("G5", 1.0),
        ("A5", 1.0), ("F5", 0.5), ("D5", 1.5), ("F5", 1.0),
        ("G5", 0.5), ("A5", 0.5), ("Bb5", 1.0), ("D6", 1.0), ("C6", 1.0),
        ("C6", 1.0), ("Bb5", 0.5), ("A5", 0.5), ("G5", 2.0),
        ("F5", 0.5), ("A5", 0.5), ("C6", 1.5), ("A5", 1.5),
        ("Eb6", 1.5), ("C6", 0.5), ("A5", 2.0),
        ("D6", 1.0), ("C6", 0.5), ("Bb5", 1.5), ("D6", 1.0),
        ("C6", 2.5), ("G5", 1.5),
    ], default_vel=0.88)
    trumpet.notes += mel
    # Pulse echoes/doubles in B & harmony phrases
    for ev in mel:
        if ev.beat >= 72.0 or (int(ev.beat // 4) % 2 == 1):
            pulse.notes.append(NoteEvent(ev.beat, ev.dur, ev.pitch, ev.vel * 0.72))

    # Warm horn backing chord stabs
    for i, (ch, _, _, _) in enumerate(prog):
        b = 8.0 + i * 4.0
        horn.notes += chord_block(b, 1.4, ch[:2], vel=0.54) + chord_block(b + 2.0, 1.4, ch[1:3], vel=0.50)

    return SongSpec(
        id="ah_bgm_route1", title="Sunlit Route 1", title_ko="햇살 1번 도로",
        kind="bgm", mood="모험·경쾌·들판",
        brief="호엔풍 브라스와 25% 펄스, 슬랩 베이스가 어우러져 모험심을 북돋우는 첫 필드 테마.",
        bpm=134, beats_per_bar=4, intro_bars=2, loop_bars=26,
        lanes=[trumpet, pulse, horn, guitar, bass, drums],
        reverb_rt60=1.25, reverb_wet=0.22,
    )


# ---------------------------------------------------------------------------
# 6. SILVANA TOWN — "Silver Leaf Meadow" (Eb major, 102 BPM, 2 + 20 bars = 51.8s)
# ---------------------------------------------------------------------------

def score_silvana() -> SongSpec:
    flute = TrackLane("flute", gain=0.78, pan=-0.10, reverb_send=0.40, chorus_send=0.14)
    horn = TrackLane("horn", gain=0.60, pan=0.22, reverb_send=0.40)
    harp = TrackLane("harp", gain=0.64, pan=-0.28, reverb_send=0.38)
    guitar = TrackLane("guitar", gain=0.52, pan=0.26, reverb_send=0.26)
    strings = TrackLane("strings", gain=0.46, pan=0.0, reverb_send=0.44)
    bass = TrackLane("bass_tri", gain=0.74, pan=0.0, reverb_send=0.08)

    # Intro (2 bars): pastoral harp breeze
    for i, ch in enumerate((["Eb4", "G4", "Bb4", "Eb5"], ["Ab4", "C5", "Eb5", "Bb5"])):
        b = i * 4.0
        harp.notes += arp_bar(b, ch, step=0.5, vel=0.70)
        strings.notes += chord_block(b, 3.8, ch[:3], vel=0.54)
        bass.notes += walking_bass(b, "Eb2" if i == 0 else "Ab2", "Bb2" if i == 0 else "Eb3", style="sustain", vel=0.72)

    prog = [
        # A (8): Eb - Bb/D - Cm - Gm - Ab - Eb/G - Fm7 - Bb7
        (["Eb4", "G4", "Bb4", "Eb5"], "Eb2", "Bb2", "D2"),
        (["D4", "F4", "Bb4", "D5"], "D2", "Bb2", "C2"),
        (["C4", "Eb4", "G4", "C5"], "C2", "G2", "Bb2"),
        (["Bb3", "D4", "G4", "Bb4"], "G2", "D3", "Ab2"),
        (["Ab3", "C4", "Eb4", "Ab4"], "Ab2", "Eb3", "G2"),
        (["G3", "Bb3", "Eb4", "G4"], "G2", "Eb3", "F2"),
        (["F3", "Ab3", "C4", "Eb4"], "F2", "C3", "Bb2"),
        (["F3", "Ab3", "Bb3", "D4"], "Bb2", "F3", "D2"),
        # A' (8): Eb - G7 - Cm - Bbm7/Eb7 - Ab - Gm7 - Fm7 - Bb7
        (["Eb4", "G4", "Bb4", "Eb5"], "Eb2", "Bb2", "G2"),
        (["D4", "G4", "B4", "F5"], "G2", "D3", "C2"),
        (["C4", "Eb4", "G4", "C5"], "C2", "G2", "Bb2"),
        (["Db4", "Eb4", "G4", "Bb4"], "Eb2", "Bb2", "Ab2"),
        (["Ab3", "C4", "Eb4", "Ab4"], "Ab2", "Eb3", "G2"),
        (["G3", "Bb3", "D4", "F4"], "G2", "D3", "F2"),
        (["F3", "Ab3", "C4", "Eb4"], "F2", "C3", "Bb2"),
        (["F3", "Ab3", "Bb3", "D4"], "Bb2", "F3", "Ab2"),
        # B (4 bars reflective countryside cadence): Abmaj7 - Gm7 - Fm7 - Bb7
        (["Ab3", "C4", "Eb4", "G4"], "Ab2", "Eb3", "G2"),
        (["G3", "Bb3", "D4", "F4"], "G2", "D3", "F2"),
        (["F3", "Ab3", "C4", "Eb4"], "F2", "C3", "Bb2"),
        (["F3", "Ab3", "Bb3", "D4"], "Bb2", "F3", "D2"),
    ]
    for i, (ch, br, bf, ba) in enumerate(prog):
        b = 8.0 + i * 4.0
        harp.notes += arp_bar(b, ch, step=0.5, vel=0.64)
        guitar.notes += [NoteEvent(b + 1.0, 1.4, ch[1], 0.48), NoteEvent(b + 3.0, 1.0, ch[2], 0.46)]
        strings.notes += chord_block(b, 3.8, ch[:3], vel=0.52)
        bass.notes += walking_bass(b, br, bf, ba, style="sustain", vel=0.78)

    flute.notes += phrase(8.0, [
        # A
        ("Bb4", 0.5), ("Eb5", 1.5), ("F5", 1.0), ("G5", 1.0),
        ("F5", 1.5), ("D5", 0.5), ("Bb4", 2.0),
        ("C5", 1.0), ("Eb5", 0.5), ("G5", 1.5), ("F5", 1.0),
        ("D5", 2.5), ("Bb4", 0.5), ("D5", 1.0),
        ("Eb5", 1.0), ("Ab5", 1.0), ("G5", 0.5), ("F5", 0.5), ("Eb5", 1.0),
        ("G5", 1.5), ("Eb5", 0.5), ("Bb4", 2.0),
        ("C5", 1.0), ("Eb5", 0.5), ("F5", 1.5), ("Ab5", 1.0),
        ("F5", 2.5), (None, 1.5),
        # A'
        ("Bb4", 0.5), ("Eb5", 1.5), ("G5", 1.0), ("Bb5", 1.0),
        ("B5", 1.5), ("G5", 0.5), ("D5", 2.0),
        ("C5", 1.0), ("G5", 1.0), ("F5", 1.0), ("Eb5", 1.0),
        ("G5", 1.5), ("Bb5", 1.5), ("Db6", 1.0),
        ("C6", 1.5), ("Ab5", 0.5), ("Eb5", 1.0), ("Ab5", 1.0),
        ("G5", 1.5), ("F5", 0.5), ("D5", 2.0),
        ("Eb5", 1.0), ("F5", 1.0), ("Ab5", 1.0), ("G5", 1.0),
        ("F5", 2.5), (None, 1.5),
        # B
        ("C6", 1.5), ("Bb5", 0.5), ("Ab5", 1.0), ("G5", 1.0),
        ("F5", 1.5), ("D5", 0.5), ("Bb4", 2.0),
        ("C5", 1.0), ("Eb5", 1.0), ("Ab5", 1.0), ("G5", 1.0),
        ("F5", 2.5), ("D5", 1.5),
    ], default_vel=0.82)

    horn.notes += phrase(8.0, [
        ("G4", 2.0), ("Bb4", 2.0), ("F4", 2.0), ("Bb4", 2.0),
        ("Eb4", 2.0), ("G4", 2.0), ("D4", 2.0), ("G4", 2.0),
        ("C4", 2.0), ("Eb4", 2.0), ("Eb4", 2.0), ("G4", 2.0),
        ("Ab4", 2.0), ("C5", 2.0), ("Bb4", 3.0), (None, 1.0),
        ("G4", 2.0), ("Bb4", 2.0), ("B4", 2.0), ("G4", 2.0),
        ("C5", 2.0), ("G4", 2.0), ("Bb4", 2.0), ("G4", 2.0),
        ("Ab4", 2.0), ("C5", 2.0), ("Bb4", 2.0), ("D5", 2.0),
        ("C5", 2.0), ("Ab4", 2.0), ("Bb4", 3.0), (None, 1.0),
        ("Eb4", 2.0), ("Ab4", 2.0), ("D4", 2.0), ("G4", 2.0),
        ("C4", 2.0), ("Ab4", 2.0), ("F4", 2.0), ("Bb4", 2.0),
    ], default_vel=0.66)

    return SongSpec(
        id="ah_bgm_silvana", title="Silvana Pastoral", title_ko="실바나 마을의 오후",
        kind="bgm", mood="전원·목가·평온",
        brief="하프 아르페지오와 목가적인 플루트, 따뜻한 프렌치 호른이 어우러지는 은빛 숲속 마을 테마.",
        bpm=102, beats_per_bar=4, intro_bars=2, loop_bars=20,
        lanes=[flute, horn, harp, guitar, strings, bass],
        reverb_rt60=1.7, reverb_wet=0.28,
    )


# ---------------------------------------------------------------------------
# 7. WHISPER WOODS — "Emerald Canopy" (D minor / F major, 110 BPM, 2 + 22 bars = 52.4s)
# ---------------------------------------------------------------------------

def score_woods() -> SongSpec:
    flute = TrackLane("flute", gain=0.76, pan=-0.12, reverb_send=0.38, chorus_send=0.14)
    marimba = TrackLane("marimba", gain=0.72, pan=0.26, reverb_send=0.30)
    harp = TrackLane("harp", gain=0.56, pan=-0.30, reverb_send=0.36)
    strings = TrackLane("strings", gain=0.44, pan=0.0, reverb_send=0.42)
    bass = TrackLane("bass_tri", gain=0.74, pan=0.0, reverb_send=0.08)
    drums = TrackLane("drum", gain=0.58, pan=0.0, reverb_send=0.22)

    # Intro (2 bars): forest marimba + soft bongo mystery
    for i, ch in enumerate((["D4", "F4", "A4", "C5"], ["E4", "G4", "Bb4", "D5"])):
        b = i * 4.0
        marimba.notes += arp_bar(b, ch, step=0.5, vel=0.66, pattern=[0, 2, 1, 3, 2, 0, 3, 1])
        bass.notes += walking_bass(b, "D2" if i == 0 else "G2", "A2" if i == 0 else "D3", style="pulse2", vel=0.72)
        drums.notes += drum_bar(b, style="woods")

    prog = [
        # A (8, Dorian/Natural minor sunlit mystery): Dm - C - Bb - A7 - Dm - F - Gm - A7
        (["D4", "F4", "A4", "C5"], "D2", "A2", "C2"),
        (["C4", "E4", "G4", "C5"], "C2", "G2", "Bb2"),
        (["Bb3", "D4", "F4", "A4"], "Bb2", "F3", "A2"),
        (["A3", "C#4", "E4", "G4"], "A2", "E3", "C#3"),
        (["D4", "F4", "A4", "D5"], "D2", "A2", "F2"),
        (["F4", "A4", "C5", "E5"], "F2", "C3", "G2"),
        (["G3", "Bb3", "D4", "F4"], "G2", "D3", "A2"),
        (["A3", "C#4", "E4", "G4"], "A2", "E3", "C#3"),
        # A' (8): Dm - Gm - C - F - Bb - Gm - Em7b5 - A7
        (["D4", "F4", "A4", "C5"], "D2", "A2", "G2"),
        (["G3", "Bb3", "D4", "F4"], "G2", "D3", "C2"),
        (["C4", "E4", "G4", "Bb4"], "C2", "G2", "F2"),
        (["F4", "A4", "C5", "E5"], "F2", "C3", "Bb2"),
        (["Bb3", "D4", "F4", "A4"], "Bb2", "F3", "G2"),
        (["G3", "Bb3", "D4", "F4"], "G2", "D3", "E2"),
        (["E3", "G3", "Bb3", "D4"], "E2", "Bb2", "A2"),
        (["A3", "C#4", "E4", "G4"], "A2", "E3", "Bb2"),
        # B (6 bars dappled clearing in F major!): Bbmaj7 - C - Am7 - Dm7 - Gm7 - A7
        (["Bb3", "D4", "F4", "A4"], "Bb2", "F3", "C3"),
        (["C4", "E4", "G4", "C5"], "C3", "G3", "A2"),
        (["A3", "C4", "E4", "G4"], "A2", "E3", "D2"),
        (["D4", "F4", "A4", "C5"], "D2", "A2", "G2"),
        (["G3", "Bb3", "D4", "F4"], "G2", "D3", "A2"),
        (["A3", "C#4", "E4", "G4"], "A2", "E3", "C#3"),
    ]
    for i, (ch, br, bf, ba) in enumerate(prog):
        b = 8.0 + i * 4.0
        marimba.notes += arp_bar(b, ch, step=0.5, vel=0.60, pattern=[0, 1, 3, 2, 1, 3, 2, 0])
        harp.notes += arp_bar(b, ch, step=1.0, vel=0.58)
        strings.notes += chord_block(b, 3.8, ch[:3], vel=0.46 if i < 16 else 0.58)
        bass.notes += walking_bass(b, br, bf, ba, style="pulse2", vel=0.76)
        drums.notes += drum_bar(b, style="woods")

    flute.notes += phrase(8.0, [
        # A
        ("A4", 0.5), ("D5", 1.0), ("E5", 0.5), ("F5", 1.0), ("A5", 1.0),
        ("G5", 1.5), ("E5", 0.5), ("C5", 2.0),
        ("D5", 1.0), ("F5", 0.5), ("A5", 1.5), ("G5", 1.0),
        ("E5", 2.5), ("C#5", 0.5), ("E5", 1.0),
        ("F5", 1.0), ("D5", 0.5), ("A5", 1.5), ("G5", 1.0),
        ("A5", 1.5), ("C6", 0.5), ("A5", 2.0),
        ("G5", 1.0), ("F5", 0.5), ("D5", 1.5), ("F5", 1.0),
        ("E5", 2.5), (None, 1.5),
        # A'
        ("A5", 1.0), ("F5", 0.5), ("D5", 1.5), ("A5", 1.0),
        ("Bb5", 1.5), ("G5", 0.5), ("D5", 2.0),
        ("G5", 1.0), ("E5", 0.5), ("C5", 1.5), ("G5", 1.0),
        ("A5", 2.0), ("F5", 1.0), ("C5", 1.0),
        ("D5", 0.5), ("F5", 0.5), ("Bb5", 1.5), ("A5", 0.5), ("G5", 1.0),
        ("F5", 1.5), ("D5", 0.5), ("G5", 2.0),
        ("G5", 1.0), ("F5", 0.5), ("E5", 1.5), ("D5", 1.0),
        ("E5", 2.5), (None, 1.5),
        # B (sunlit clearing)
        ("F5", 1.0), ("A5", 0.5), ("D6", 1.5), ("C6", 1.0),
        ("G5", 1.5), ("C6", 0.5), ("E5", 2.0),
        ("E5", 1.0), ("A5", 0.5), ("C6", 1.5), ("B5", 1.0),
        ("A5", 1.5), ("F5", 0.5), ("D5", 2.0),
        ("G5", 1.0), ("Bb5", 1.0), ("A5", 1.0), ("G5", 1.0),
        ("A5", 2.0), ("E5", 2.0),
    ], default_vel=0.84)

    return SongSpec(
        id="ah_bgm_woods", title="Whispering Woods", title_ko="속삭이는 숲",
        kind="bgm", mood="신비·숲·탐험",
        brief="나뭇잎 사이 햇살처럼 튀는 마림바와 신비로운 플루트, 봉고 리듬이 흐르는 숲 던전 테마.",
        bpm=110, beats_per_bar=4, intro_bars=2, loop_bars=22,
        lanes=[flute, marimba, harp, strings, bass, drums],
        reverb_rt60=1.6, reverb_wet=0.28,
    )


# ---------------------------------------------------------------------------
# 8. SILVANA GYM — "Challenge the Crown" (E minor / G major, 144 BPM, 4 + 28 bars = 53.3s)
# ---------------------------------------------------------------------------

def score_gym() -> SongSpec:
    # Includes syncopated rising-5th "Wind & Stars" leitmotif in the G major chorus!
    trumpet = TrackLane("trumpet", gain=0.74, pan=-0.15, reverb_send=0.28, chorus_send=0.14)
    pulse = TrackLane("pulse25", gain=0.64, pan=0.18, reverb_send=0.22)
    horn = TrackLane("horn", gain=0.64, pan=0.26, reverb_send=0.30)
    bass = TrackLane("bass_slap", gain=0.82, pan=0.0, reverb_send=0.06)
    drums = TrackLane("drum", gain=0.80, pan=0.0, reverb_send=0.18)

    # Intro (4 bars): Stadium horn & timpani entrance!
    intro_roots = [("E2", "B2", ["E4", "G4", "B4"]), ("D2", "A2", ["D4", "F#4", "A4"]),
                   ("C2", "G2", ["C4", "E4", "G4"]), ("B1", "F#2", ["B3", "D#4", "F#4"])]
    for i, (r, f, ch) in enumerate(intro_roots):
        b = i * 4.0
        bass.notes += walking_bass(b, r, f, style="drive8", vel=0.88)
        horn.notes += chord_block(b, 1.4, ch, vel=0.78) + chord_block(b + 2.0, 1.6, ch, vel=0.72)
        drums.notes += drum_bar(b, style="battle", fill=(i == 3), crash=(i == 0), timpani_note=r.replace("1", "3").replace("2", "3"))
    trumpet.notes += phrase(0.0, [
        ("E5", 0.5), ("B5", 1.5), ("A5", 0.5), ("G5", 1.5),
        ("F#5", 0.5), ("A5", 1.5), ("G5", 0.5), ("F#5", 1.5),
        ("E5", 0.5), ("G5", 1.0), ("C6", 1.5), ("B5", 1.0),
        ("B5", 3.0), (None, 1.0),
    ], default_vel=0.90)

    prog = [
        # A (8, energetic E minor gym floor): Em - D - C - B7 - Em - G - Am - B7
        (["E4", "G4", "B4"], "E2", "B2", "D2"),
        (["D4", "F#4", "A4"], "D2", "A2", "C2"),
        (["C4", "E4", "G4"], "C2", "G2", "B1"),
        (["B3", "D#4", "F#4"], "B1", "F#2", "D#2"),
        (["E4", "G4", "B4"], "E2", "B2", "G2"),
        (["G4", "B4", "D5"], "G2", "D3", "A2"),
        (["A4", "C5", "E5"], "A2", "E3", "B2"),
        (["B3", "D#4", "F#4"], "B1", "F#2", "D#2"),
        # A' (8): Em - C - D - G - C - Am - B7 - B7
        (["E4", "G4", "B4"], "E2", "B2", "C2"),
        (["C4", "E4", "G4"], "C2", "G2", "D2"),
        (["D4", "F#4", "A4"], "D2", "A2", "G2"),
        (["G4", "B4", "D5"], "G2", "D3", "C2"),
        (["C4", "E4", "G4"], "C2", "G2", "A2"),
        (["A4", "C5", "E5"], "A2", "E3", "B2"),
        (["B3", "D#4", "F#4"], "B1", "F#2", "A1"),
        (["B3", "F#4", "A4"], "B1", "F#2", "G2"),
        # B (12 bars heroic G major stadium chorus with rising-5th leitmotif!):
        # G - D/F# - Em - Bm - C - G/B - Am - D - G - C - Am7 - B7
        (["G4", "B4", "D5"], "G2", "D3", "F#2"),
        (["F#4", "A4", "D5"], "F#2", "D3", "E2"),
        (["E4", "G4", "B4"], "E2", "B2", "D2"),
        (["D4", "F#4", "B4"], "B1", "F#2", "C2"),
        (["C4", "E4", "G4"], "C2", "G2", "B1"),
        (["B3", "D4", "G4"], "B1", "G2", "A1"),
        (["A3", "C4", "E4"], "A1", "E2", "D2"),
        (["D4", "F#4", "A4"], "D2", "A2", "F#2"),
        (["G4", "B4", "D5"], "G2", "D3", "C2"),
        (["C4", "E4", "G4"], "C2", "G2", "A2"),
        (["A3", "C4", "E4"], "A1", "E2", "B1"),
        (["B3", "D#4", "F#4"], "B1", "F#2", "D#2"),
    ]
    for i, (ch, br, bf, ba) in enumerate(prog):
        b = 16.0 + i * 4.0
        bass.notes += walking_bass(b, br, bf, ba, style="drive8", vel=0.86)
        horn.notes += chord_block(b, 0.75, ch, vel=0.68) + chord_block(b + 1.5, 0.75, ch, vel=0.62) + chord_block(b + 2.5, 1.0, ch, vel=0.66)
        drums.notes += drum_bar(b, style="battle", fill=(i in (7, 15, 27)), crash=(i in (0, 8, 16, 24)))

    # Lead melody (Trumpet + Pulse trade & double)
    lead = phrase(16.0, [
        # A
        ("E5", 0.5), ("G5", 0.5), ("B5", 1.0), ("E6", 1.0), ("D6", 1.0),
        ("A5", 1.0), ("F#5", 0.5), ("D5", 1.5), ("A5", 1.0),
        ("G5", 0.5), ("C6", 1.0), ("B5", 0.5), ("A5", 1.0), ("G5", 1.0),
        ("F#5", 2.0), ("D#5", 1.0), ("F#5", 1.0),
        ("E5", 0.5), ("B5", 1.0), ("A5", 0.5), ("G5", 1.0), ("E5", 1.0),
        ("G5", 0.5), ("B5", 1.0), ("D6", 1.5), ("B5", 1.0),
        ("C6", 1.0), ("A5", 0.5), ("E5", 1.5), ("A5", 1.0),
        ("B5", 2.5), (None, 1.5),
        # A'
        ("E5", 0.5), ("G5", 0.5), ("B5", 1.5), ("G5", 0.5), ("E5", 1.0),
        ("C6", 1.0), ("G5", 0.5), ("E5", 1.5), ("C6", 1.0),
        ("D6", 1.0), ("A5", 0.5), ("F#5", 1.5), ("D6", 1.0),
        ("B5", 2.0), ("G5", 1.0), ("B5", 1.0),
        ("C6", 1.0), ("B5", 0.5), ("A5", 0.5), ("G5", 1.0), ("E5", 1.0),
        ("A5", 1.0), ("B5", 0.5), ("C6", 1.5), ("A5", 1.0),
        ("B5", 2.0), ("F#5", 1.0), ("A5", 1.0),
        ("B5", 3.0), (None, 1.0),
        # B — Rising-5th "Wind & Stars" anthem in G major! (D5 -> A5 -> B5 -> D6 -> C6 -> B5 -> A5 -> G5)
        ("D5", 0.75), ("A5", 1.25), ("B5", 1.0), ("D6", 1.0),
        ("C6", 1.0), ("B5", 0.5), ("A5", 1.5), ("F#5", 1.0),
        ("G5", 1.0), ("B5", 0.5), ("E6", 1.5), ("D6", 1.0),
        ("B5", 2.0), ("F#5", 1.0), ("B5", 1.0),
        ("C6", 1.0), ("G5", 0.5), ("E5", 1.5), ("C6", 1.0),
        ("B5", 1.0), ("G5", 0.5), ("D5", 1.5), ("G5", 1.0),
        ("A5", 0.5), ("B5", 0.5), ("C6", 1.0), ("E6", 1.0), ("C6", 1.0),
        ("D6", 2.5), ("A5", 1.5),
        ("G5", 0.5), ("B5", 0.5), ("D6", 1.5), ("B5", 1.5),
        ("E6", 1.0), ("C6", 0.5), ("G5", 1.5), ("C6", 1.0),
        ("A5", 1.0), ("B5", 0.5), ("C6", 1.5), ("A5", 1.0),
        ("B5", 2.5), ("F#5", 1.5),
    ], default_vel=0.90)
    trumpet.notes += lead
    for ev in lead:
        pulse.notes.append(NoteEvent(ev.beat, ev.dur, ev.pitch - (12 if ev.beat >= 80.0 else 0), ev.vel * 0.68))

    return SongSpec(
        id="ah_bgm_gym", title="Silvana Gym Challenge", title_ko="실바나 체육관의 열기",
        kind="bgm", mood="도전·열정·체육관",
        brief="드라이빙 슬랩 베이스와 브라스·펄스 합주가 체육관 배지 도전을 뜨겁게 달구는 테마.",
        bpm=144, beats_per_bar=4, intro_bars=4, loop_bars=28,
        lanes=[trumpet, pulse, horn, bass, drums],
        reverb_rt60=1.2, reverb_wet=0.22,
    )


# ---------------------------------------------------------------------------
# 9. STARSAND CAVE — "Crystal Depths" (F# minor, 98 BPM, 2 + 20 bars = 53.9s)
# ---------------------------------------------------------------------------

def score_cave() -> SongSpec:
    glock = TrackLane("glock", gain=0.64, pan=-0.26, reverb_send=0.52, chorus_send=0.18)
    harp = TrackLane("harp", gain=0.62, pan=0.28, reverb_send=0.46)
    pulse = TrackLane("pulse50", gain=0.56, pan=0.04, reverb_send=0.40, chorus_send=0.16)
    strings = TrackLane("strings", gain=0.56, pan=0.0, reverb_send=0.50)
    bass = TrackLane("bass_tri", gain=0.80, pan=0.0, reverb_send=0.14)
    drums = TrackLane("drum", gain=0.62, pan=0.0, reverb_send=0.42)

    # Intro (2 bars): echoing crystal droplets & deep cave timpani
    for i, ch in enumerate((["F#4", "A4", "C#5", "F#5"], ["E4", "G#4", "B4", "E5"])):
        b = i * 4.0
        glock.notes += arp_bar(b, [n.replace("4", "5").replace("5", "6") for n in ch], step=1.0, vel=0.62)
        harp.notes += arp_bar(b, ch, step=0.5, vel=0.58)
        drums.notes.append(NoteEvent(b, 1.0, f"timpani:{'F#2' if i == 0 else 'E2'}", 0.78))
        bass.notes += walking_bass(b, "F#2" if i == 0 else "E2", "C#3" if i == 0 else "B2", style="sustain", vel=0.78)

    prog = [
        # A (8): F#m - D - Bm - C#7 - F#m - E - D - C#7
        (["F#3", "A3", "C#4", "F#4"], "F#2", "C#3", "E2"),
        (["D3", "F#3", "A3", "D4"], "D2", "A2", "C#2"),
        (["B3", "D4", "F#4", "A4"], "B1", "F#2", "C#2"),
        (["C#4", "E#4", "G#4", "B4"], "C#2", "G#2", "E#2"),
        (["F#3", "A3", "C#4", "F#4"], "F#2", "C#3", "E2"),
        (["E3", "G#3", "B3", "E4"], "E2", "B2", "D2"),
        (["D3", "F#3", "A3", "C#4"], "D2", "A2", "C#2"),
        (["C#4", "E#4", "G#4", "B4"], "C#2", "G#2", "E#2"),
        # A' (8): F#m - A - Bm - E - D - Bm - G#m7b5 - C#7
        (["F#3", "A3", "C#4", "F#4"], "F#2", "C#3", "A2"),
        (["A3", "C#4", "E4", "A4"], "A2", "E3", "B2"),
        (["B3", "D4", "F#4", "B4"], "B1", "F#2", "E2"),
        (["E3", "G#3", "B3", "E4"], "E2", "B2", "D2"),
        (["D3", "F#3", "A3", "D4"], "D2", "A2", "B1"),
        (["B3", "D4", "F#4", "A4"], "B1", "F#2", "G#1"),
        (["G#3", "B3", "D4", "F#4"], "G#1", "D2", "C#2"),
        (["C#4", "E#4", "G#4", "B4"], "C#2", "G#2", "E#2"),
        # B (4 bars underground cavern swell): Dmaj7 - E - F#m - C#7
        (["D4", "F#4", "A4", "C#5"], "D2", "A2", "E2"),
        (["E4", "G#4", "B4", "E5"], "E2", "B2", "F#2"),
        (["F#4", "A4", "C#5", "F#5"], "F#2", "C#3", "E2"),
        (["C#4", "E#4", "G#4", "B4"], "C#2", "G#2", "E#2"),
    ]
    for i, (ch, br, bf, ba) in enumerate(prog):
        b = 8.0 + i * 4.0
        harp.notes += arp_bar(b, ch, step=0.5, vel=0.58, pattern=[0, 1, 2, 3, 2, 1, 3, 2])
        strings.notes += chord_block(b, 3.9, ch[:3], vel=0.56)
        bass.notes += walking_bass(b, br, bf, ba, style="sustain", vel=0.80)
        drums.notes.append(NoteEvent(b, 1.0, f"timpani:{br.replace('1', '2')}", 0.72))
        drums.notes.append(NoteEvent(b + 2.5, 0.5, "shaker", 0.36))
        if i % 2 == 1:
            drums.notes.append(NoteEvent(b + 3.0, 1.0, f"timpani:{bf.replace('3', '2')}", 0.62))

    # Hollow 50% pulse lead + shimmering crystal glockenspiel reply
    pulse.notes += phrase(8.0, [
        # A
        ("F#5", 1.5), ("A5", 0.5), ("C#6", 1.0), ("B5", 1.0),
        ("A5", 1.5), ("F#5", 0.5), ("D5", 2.0),
        ("B4", 1.0), ("D5", 0.5), ("F#5", 1.5), ("E5", 1.0),
        ("G#5", 2.5), ("E#5", 1.5),
        ("F#5", 1.5), ("C#6", 0.5), ("B5", 1.0), ("A5", 1.0),
        ("G#5", 1.5), ("E5", 0.5), ("B4", 2.0),
        ("D5", 1.0), ("F#5", 1.0), ("A5", 1.0), ("F#5", 1.0),
        ("G#5", 2.5), (None, 1.5),
        # A'
        ("C#6", 1.5), ("A5", 0.5), ("F#5", 2.0),
        ("E5", 1.0), ("A5", 1.0), ("C#6", 1.5), ("B5", 0.5),
        ("D6", 1.5), ("B5", 0.5), ("F#5", 2.0),
        ("E5", 1.0), ("G#5", 1.0), ("B5", 1.0), ("G#5", 1.0),
        ("A5", 1.5), ("F#5", 0.5), ("D5", 2.0),
        ("F#5", 1.0), ("D5", 1.0), ("B4", 2.0),
        ("B4", 1.0), ("D5", 1.0), ("F#5", 1.0), ("G#5", 1.0),
        ("E#5", 2.5), (None, 1.5),
        # B
        ("F#5", 1.0), ("A5", 1.0), ("C#6", 1.5), ("B5", 0.5),
        ("G#5", 1.5), ("E5", 0.5), ("B5", 2.0),
        ("C#6", 1.5), ("A5", 0.5), ("F#5", 2.0),
        ("G#5", 2.5), ("E#5", 1.5),
    ], default_vel=0.78)

    for i in range(20):
        b = 8.0 + i * 4.0
        ch = prog[i][0]
        glock.notes += [
            NoteEvent(b + 0.5, 0.8, note_to_midi(ch[3]) + 12, 0.48),
            NoteEvent(b + 2.5, 0.8, note_to_midi(ch[2]) + 12, 0.42),
        ]

    return SongSpec(
        id="ah_bgm_cave", title="Starsand Cavern", title_ko="별모래 동굴",
        kind="bgm", mood="신비·동굴·수정",
        brief="수정처럼 울리는 글로켄슈필과 하프, 깊은 팀파니가 어우러진 몽환적인 해안 동굴 테마.",
        bpm=98, beats_per_bar=4, intro_bars=2, loop_bars=20,
        lanes=[glock, harp, pulse, strings, bass, drums],
        reverb_rt60=2.1, reverb_wet=0.34,
    )


# ---------------------------------------------------------------------------
# 10. STARLIGHT SHRINE — "Hymn of the Astral Vault" (A minor / C major, 96 BPM, 4 + 20 bars = 60.0s)
# ---------------------------------------------------------------------------

def score_shrine() -> SongSpec:
    # Weaves the "Wind & Stars" rising-5th leitmotif in both A minor & luminous C major!
    horn = TrackLane("horn", gain=0.76, pan=-0.10, reverb_send=0.46, chorus_send=0.22)
    harp = TrackLane("harp", gain=0.66, pan=-0.30, reverb_send=0.46)
    glock = TrackLane("glock", gain=0.58, pan=0.32, reverb_send=0.50)
    strings = TrackLane("strings", gain=0.64, pan=0.0, reverb_send=0.52, chorus_send=0.24)
    flute = TrackLane("flute", gain=0.62, pan=0.14, reverb_send=0.42)
    bass = TrackLane("bass_tri", gain=0.76, pan=0.0, reverb_send=0.12)
    drums = TrackLane("drum", gain=0.58, pan=0.0, reverb_send=0.40)

    # Intro (4 bars): Sacred celestial harp & rising-5th horn call
    intro = [(["A3", "E4", "A4", "B4"], "A2"), (["F3", "C4", "F4", "A4"], "F2"),
             (["G3", "D4", "G4", "B4"], "G2"), (["E3", "B3", "E4", "G#4"], "E2")]
    for i, (ch, br) in enumerate(intro):
        b = i * 4.0
        harp.notes += arp_bar(b, ch, step=0.5, vel=0.66)
        strings.notes += chord_block(b, 3.9, ch[:3], vel=0.58)
        bass.notes += walking_bass(b, br, br, style="sustain", vel=0.74)
        drums.notes.append(NoteEvent(b, 1.2, f"timpani:{br}", 0.72))
    glock.notes += phrase(0.0, [
        ("E6", 1.5), ("B6", 2.5),
        ("C6", 1.5), ("A6", 2.5),
        ("D6", 1.5), ("G6", 2.5),
        ("E6", 3.5), (None, 0.5),
    ], default_vel=0.54)

    prog = [
        # A (8, mystical A minor hymn): Am - F - G - Em - F - C - Dm7 - E7
        (["A3", "C4", "E4", "A4"], "A2", "E3", "G2"),
        (["F3", "A3", "C4", "F4"], "F2", "C3", "G2"),
        (["G3", "B3", "D4", "G4"], "G2", "D3", "E2"),
        (["E3", "G3", "B3", "E4"], "E2", "B2", "F2"),
        (["F3", "A3", "C4", "F4"], "F2", "C3", "E2"),
        (["C4", "E4", "G4", "C5"], "C2", "G2", "D2"),
        (["D3", "F3", "A3", "C4"], "D2", "A2", "E2"),
        (["E3", "G#3", "B3", "D4"], "E2", "B2", "G#2"),
        # B (8, luminous C major "Wind & Stars" starlight revelation!):
        # C - G/B - Am - Em - F - C/E - Dm7 - G7
        (["C4", "E4", "G4", "C5"], "C2", "G2", "B2"),
        (["B3", "D4", "G4", "B4"], "B2", "G3", "A2"),
        (["A3", "C4", "E4", "A4"], "A2", "E3", "G2"),
        (["E3", "G3", "B3", "E4"], "E2", "B2", "F2"),
        (["F3", "A3", "C4", "F4"], "F2", "C3", "E2"),
        (["E3", "G3", "C4", "E4"], "E2", "C3", "D2"),
        (["D3", "F3", "A3", "C4"], "D2", "A2", "G2"),
        (["G3", "B3", "D4", "F4"], "G2", "D3", "F2"),
        # Coda turnaround (4 bars): Fmaj7 - G - Am - E7
        (["F3", "A3", "C4", "E4"], "F2", "C3", "G2"),
        (["G3", "B3", "D4", "G4"], "G2", "D3", "A2"),
        (["A3", "C4", "E4", "A4"], "A2", "E3", "G2"),
        (["E3", "G#3", "B3", "E4"], "E2", "B2", "G#2"),
    ]
    for i, (ch, br, bf, ba) in enumerate(prog):
        b = 16.0 + i * 4.0
        harp.notes += arp_bar(b, ch, step=0.5, vel=0.64)
        strings.notes += chord_block(b, 3.9, ch[:3], vel=0.62 if i < 8 else 0.70)
        bass.notes += walking_bass(b, br, bf, ba, style="sustain", vel=0.78)
        if i in (0, 4, 8, 12, 16, 18):
            drums.notes.append(NoteEvent(b, 1.2, f"timpani:{br}", 0.78))
        if i in (8, 16):
            drums.notes.append(NoteEvent(b, 1.0, "crash", 0.56))

    # Horn soaring hymn — rising-5th leitmotif in A minor then radiant C major!
    horn.notes += phrase(16.0, [
        # A (E5 -> B5 -> C6 -> E6 -> D6 -> C6 -> B5 -> A5)
        ("E4", 1.0), ("B4", 1.5), ("C5", 0.5), ("E5", 1.0),
        ("D5", 1.5), ("C5", 0.5), ("A4", 2.0),
        ("B4", 1.0), ("D5", 1.0), ("G5", 1.5), ("F#5", 0.5),
        ("E5", 3.0), ("B4", 1.0),
        ("C5", 1.5), ("A4", 0.5), ("F4", 1.0), ("A4", 1.0),
        ("G4", 1.5), ("E4", 0.5), ("C4", 2.0),
        ("F4", 1.0), ("A4", 1.0), ("C5", 1.0), ("A4", 1.0),
        ("B4", 2.5), ("G#4", 1.5),
        # B (C major Wind & Stars motif: G4 -> D5 -> E5 -> G5 -> F5 -> E5 -> D5 -> C5)
        ("G4", 1.0), ("D5", 1.5), ("E5", 0.5), ("G5", 1.0),
        ("F5", 1.0), ("E5", 0.5), ("D5", 1.5), ("B4", 1.0),
        ("C5", 1.5), ("E5", 0.5), ("A5", 1.0), ("G5", 1.0),
        ("E5", 2.5), ("D5", 0.5), ("C5", 1.0),
        ("A4", 1.0), ("C5", 1.0), ("F5", 1.5), ("E5", 0.5),
        ("G5", 1.5), ("E5", 0.5), ("C5", 2.0),
        ("D5", 1.0), ("E5", 1.0), ("F5", 1.0), ("A5", 1.0),
        ("G5", 3.0), (None, 1.0),
        # Coda
        ("E5", 1.5), ("C5", 0.5), ("A4", 2.0),
        ("D5", 1.5), ("B4", 0.5), ("G4", 2.0),
        ("C5", 1.5), ("E5", 0.5), ("A5", 2.0),
        ("G#5", 2.5), ("E5", 1.5),
    ], default_vel=0.84)

    # Ethereal flute octave halo on B & Coda
    for ev in horn.notes:
        if ev.beat >= 48.0:
            flute.notes.append(NoteEvent(ev.beat, ev.dur, ev.pitch + 12, ev.vel * 0.70))

    for i in range(0, 20, 2):
        b = 16.0 + i * 4.0
        ch = prog[i][0]
        glock.notes += [NoteEvent(b + 1.0, 1.2, note_to_midi(ch[3]) + 12, 0.46),
                        NoteEvent(b + 3.0, 1.0, note_to_midi(ch[2]) + 12, 0.40)]

    return SongSpec(
        id="ah_bgm_shrine", title="Starlight Shrine", title_ko="별빛 성소",
        kind="bgm", mood="신성·장엄·성소",
        brief="성스러운 하프와 글로켄슈필, 장엄한 프렌치 호른이 별빛 성소의 상승 5도 주제를 울리는 테마.",
        bpm=96, beats_per_bar=4, intro_bars=4, loop_bars=20,
        lanes=[horn, harp, glock, strings, flute, bass, drums],
        reverb_rt60=2.2, reverb_wet=0.35,
    )


# ---------------------------------------------------------------------------
# 11. WILD BATTLE — "Tall Grass Clash!" (C minor, 162 BPM, 4 + 28 bars = 47.4s)
# ---------------------------------------------------------------------------

def score_wild_battle() -> SongSpec:
    pulse = TrackLane("pulse25", gain=0.72, pan=-0.12, reverb_send=0.20, chorus_send=0.14)
    trumpet = TrackLane("trumpet", gain=0.68, pan=0.22, reverb_send=0.24)
    pulse50 = TrackLane("pulse50", gain=0.46, pan=-0.28, reverb_send=0.18)
    bass = TrackLane("bass_slap", gain=0.84, pan=0.0, reverb_send=0.06)
    drums = TrackLane("drum", gain=0.84, pan=0.0, reverb_send=0.16)

    # Intro (4 bars): Iconic urgent GBA encounter chromatic run + brass stab!
    run = [("C5", 0.25), ("Db5", 0.25), ("D5", 0.25), ("Eb5", 0.25), ("E5", 0.25), ("F5", 0.25), ("Gb5", 0.25), ("G5", 0.25)]
    pulse.notes += phrase(0.0, run + [("Ab5", 0.5), ("G5", 0.5), ("F5", 0.5), ("G5", 0.5)], default_vel=0.92)
    pulse.notes += phrase(4.0, run + [("Bb5", 0.5), ("Ab5", 0.5), ("G5", 0.5), ("F5", 0.5)], default_vel=0.94)
    pulse.notes += phrase(8.0, [("C6", 1.5), ("Bb5", 0.5), ("Ab5", 1.0), ("G5", 1.0),
                                ("F5", 0.5), ("G5", 0.5), ("Ab5", 0.5), ("Bb5", 0.5), ("G5", 2.0)], default_vel=0.95)
    for i, r in enumerate(("C2", "Db2", "D2", "G2")):
        b = i * 4.0
        bass.notes += walking_bass(b, r, "G2", style="drive8", vel=0.90)
        drums.notes += drum_bar(b, style="battle", fill=(i == 3), crash=(i in (0, 2)))
        trumpet.notes += chord_block(b, 0.8, ["C5", "Eb5", "G5"] if i < 3 else ["B4", "D5", "G5"], vel=0.78)

    prog = [
        # A (8): Cm - Bb - Ab - G7 - Cm - Eb - Fm - G7
        (["C4", "Eb4", "G4"], "C2", "G2", "Bb1"),
        (["Bb3", "D4", "F4"], "Bb1", "F2", "Ab1"),
        (["Ab3", "C4", "Eb4"], "Ab1", "Eb2", "G1"),
        (["G3", "B3", "D4"], "G1", "D2", "B1"),
        (["C4", "Eb4", "G4"], "C2", "G2", "Eb2"),
        (["Eb4", "G4", "Bb4"], "Eb2", "Bb2", "F2"),
        (["F4", "Ab4", "C5"], "F2", "C3", "G2"),
        (["G3", "B3", "D4"], "G1", "D2", "B1"),
        # A' (8): Cm - Fm - Bb - Eb - Ab - Fm - Ddim - G7
        (["C4", "Eb4", "G4"], "C2", "G2", "F2"),
        (["F4", "Ab4", "C5"], "F2", "C3", "Bb1"),
        (["Bb3", "D4", "F4"], "Bb1", "F2", "Eb2"),
        (["Eb4", "G4", "Bb4"], "Eb2", "Bb2", "Ab1"),
        (["Ab3", "C4", "Eb4"], "Ab1", "Eb2", "F1"),
        (["F4", "Ab4", "C5"], "F2", "C3", "D2"),
        (["D4", "F4", "Ab4"], "D2", "Ab2", "G1"),
        (["G3", "B3", "D4"], "G1", "D2", "Ab1"),
        # B (12 bars adrenaline rush): Ab - Bb - Cm - Cm - Ab - Bb - G7 - G7 - Fm - Gm - Ab - G7
        (["Ab3", "C4", "Eb4"], "Ab1", "Eb2", "Bb1"),
        (["Bb3", "D4", "F4"], "Bb1", "F2", "C2"),
        (["C4", "Eb4", "G4"], "C2", "G2", "Bb1"),
        (["C4", "Eb4", "G4"], "C2", "G2", "Ab1"),
        (["Ab3", "C4", "Eb4"], "Ab1", "Eb2", "Bb1"),
        (["Bb3", "D4", "F4"], "Bb1", "F2", "G1"),
        (["G3", "B3", "D4"], "G1", "D2", "F1"),
        (["G3", "B3", "F4"], "G1", "D2", "F2"),
        (["F4", "Ab4", "C5"], "F2", "C3", "G2"),
        (["G4", "Bb4", "D5"], "G2", "D3", "Ab2"),
        (["Ab4", "C5", "Eb5"], "Ab2", "Eb3", "G2"),
        (["G4", "B4", "D5"], "G2", "D3", "B2"),
    ]
    for i, (ch, br, bf, ba) in enumerate(prog):
        b = 16.0 + i * 4.0
        bass.notes += walking_bass(b, br, bf, ba, style="drive8", vel=0.88)
        pulse50.notes += arp_bar(b, ch, step=0.5, vel=0.52, pattern=[0, 2, 1, 2, 0, 2, 1, 2])
        drums.notes += drum_bar(b, style="battle", fill=(i in (7, 15, 23, 27)), crash=(i in (0, 8, 16, 24)))
        if i % 2 == 0:
            trumpet.notes += chord_block(b, 0.5, ch, vel=0.72) + chord_block(b + 1.5, 0.5, ch, vel=0.68)

    pulse.notes += phrase(16.0, [
        # A
        ("G5", 0.5), ("C6", 1.0), ("Bb5", 0.5), ("Ab5", 0.5), ("G5", 0.5), ("F5", 0.5), ("G5", 0.5),
        ("F5", 1.0), ("D5", 0.5), ("Bb4", 1.5), ("F5", 1.0),
        ("Eb5", 0.5), ("Ab5", 1.0), ("G5", 0.5), ("F5", 1.0), ("Eb5", 1.0),
        ("D5", 1.5), ("G5", 0.5), ("B5", 2.0),
        ("C6", 0.5), ("G5", 0.5), ("Eb5", 0.5), ("G5", 0.5), ("C6", 1.0), ("D6", 1.0),
        ("Eb6", 1.5), ("D6", 0.5), ("Bb5", 2.0),
        ("C6", 0.5), ("Ab5", 0.5), ("F5", 1.0), ("Ab5", 1.0), ("C6", 1.0),
        ("B5", 2.5), ("G5", 1.5),
        # A'
        ("G5", 0.5), ("C6", 1.0), ("D6", 0.5), ("Eb6", 1.0), ("C6", 1.0),
        ("F6", 1.0), ("C6", 0.5), ("Ab5", 1.5), ("F5", 1.0),
        ("D6", 1.0), ("Bb5", 0.5), ("F5", 1.5), ("D6", 1.0),
        ("Eb6", 1.5), ("Bb5", 0.5), ("G5", 2.0),
        ("C6", 1.0), ("Ab5", 0.5), ("Eb5", 1.5), ("Ab5", 1.0),
        ("F5", 0.5), ("Ab5", 0.5), ("C6", 1.0), ("D6", 1.0), ("C6", 1.0),
        ("Ab5", 1.0), ("F5", 0.5), ("D5", 1.5), ("F5", 1.0),
        ("G5", 2.5), (None, 1.5),
        # B
        ("Eb5", 0.5), ("Ab5", 1.0), ("C6", 1.5), ("Bb5", 1.0),
        ("F5", 0.5), ("Bb5", 1.0), ("D6", 1.5), ("C6", 1.0),
        ("Eb6", 1.5), ("D6", 0.5), ("C6", 1.0), ("G5", 1.0),
        ("C6", 2.0), ("G5", 1.0), ("Eb5", 1.0),
        ("Ab5", 1.0), ("G5", 0.5), ("F5", 0.5), ("Eb5", 1.0), ("Ab5", 1.0),
        ("Bb5", 1.0), ("A5", 0.5), ("G5", 0.5), ("F5", 1.0), ("Bb5", 1.0),
        ("B5", 1.5), ("G5", 0.5), ("D5", 2.0),
        ("G5", 1.0), ("B5", 1.0), ("D6", 1.0), ("F6", 1.0),
        ("C6", 1.0), ("Ab5", 0.5), ("F5", 1.5), ("C6", 1.0),
        ("D6", 1.0), ("Bb5", 0.5), ("G5", 1.5), ("D6", 1.0),
        ("Eb6", 1.0), ("C6", 0.5), ("Ab5", 1.5), ("Eb6", 1.0),
        ("D6", 2.5), ("B5", 1.5),
    ], default_vel=0.92)

    # Trumpet fiery call-and-response in B
    trumpet.notes += phrase(80.0, [
        (None, 2.0), ("C6", 0.5), ("Eb6", 1.5),
        (None, 2.0), ("D6", 0.5), ("F6", 1.5),
        ("G6", 1.5), ("F6", 0.5), ("Eb6", 2.0),
        ("C6", 2.0), (None, 2.0),
        ("C6", 1.0), ("Ab5", 1.0), ("Eb6", 2.0),
        ("D6", 1.0), ("Bb5", 1.0), ("F6", 2.0),
        ("G6", 2.0), ("D6", 2.0),
        ("B5", 1.0), ("D6", 1.0), ("G6", 2.0),
    ], default_vel=0.80)

    return SongSpec(
        id="ah_bgm_wild_battle", title="Wild Encounter!", title_ko="야생 몬스터 배틀!",
        kind="bgm", mood="전투·긴박·스피드",
        brief="162 BPM의 날카로운 25% 펄스 리드와 호엔 브라스, 슬랩 베이스가 질주하는 야생 전투곡.",
        bpm=162, beats_per_bar=4, intro_bars=4, loop_bars=28,
        lanes=[pulse, trumpet, pulse50, bass, drums],
        reverb_rt60=1.05, reverb_wet=0.18,
    )


# ---------------------------------------------------------------------------
# 12. TRAINER BATTLE — "Rival Spirit!" (D minor, 168 BPM, 4 + 32 bars = 51.4s)
# ---------------------------------------------------------------------------

def score_trainer_battle() -> SongSpec:
    trumpet = TrackLane("trumpet", gain=0.74, pan=-0.18, reverb_send=0.22, chorus_send=0.14)
    pulse = TrackLane("pulse25", gain=0.68, pan=0.20, reverb_send=0.20)
    horn = TrackLane("horn", gain=0.62, pan=0.28, reverb_send=0.26)
    bass = TrackLane("bass_synth", gain=0.84, pan=0.0, reverb_send=0.06)
    drums = TrackLane("drum", gain=0.84, pan=0.0, reverb_send=0.16)

    # Intro (4 bars): Bold trainer eye-contact brass & pulse riff!
    for i, (r, f) in enumerate((("D2", "A2"), ("C2", "G2"), ("Bb1", "F2"), ("A1", "E2"))):
        b = i * 4.0
        bass.notes += walking_bass(b, r, f, style="gallop", vel=0.90)
        drums.notes += drum_bar(b, style="battle", fill=(i == 3), crash=(i in (0, 2)))
    trumpet.notes += phrase(0.0, [
        ("D5", 0.5), ("A5", 1.0), ("G5", 0.5), ("F5", 0.5), ("E5", 0.5), ("D5", 1.0),
        ("C5", 0.5), ("G5", 1.0), ("F5", 0.5), ("E5", 0.5), ("D5", 0.5), ("C5", 1.0),
        ("Bb4", 0.5), ("F5", 1.0), ("G5", 0.5), ("A5", 1.0), ("Bb5", 1.0),
        ("A5", 2.5), ("E5", 1.5),
    ], default_vel=0.92)

    prog = [
        # A (8): Dm - C - Bb - A7 - Dm - F - Gm - A7
        (["D4", "F4", "A4"], "D2", "A2", "C2"),
        (["C4", "E4", "G4"], "C2", "G2", "Bb1"),
        (["Bb3", "D4", "F4"], "Bb1", "F2", "A1"),
        (["A3", "C#4", "E4"], "A1", "E2", "C#2"),
        (["D4", "F4", "A4"], "D2", "A2", "F2"),
        (["F4", "A4", "C5"], "F2", "C3", "G2"),
        (["G4", "Bb4", "D5"], "G2", "D3", "A2"),
        (["A3", "C#4", "E4"], "A1", "E2", "C#2"),
        # A' (8): Dm - Gm - C - F - Bb - Gm - E7 - A7
        (["D4", "F4", "A4"], "D2", "A2", "G2"),
        (["G4", "Bb4", "D5"], "G2", "D3", "C2"),
        (["C4", "E4", "G4"], "C2", "G2", "F2"),
        (["F4", "A4", "C5"], "F2", "C3", "Bb1"),
        (["Bb3", "D4", "F4"], "Bb1", "F2", "G1"),
        (["G4", "Bb4", "D5"], "G2", "D3", "E2"),
        (["E4", "G#4", "B4"], "E2", "B2", "A1"),
        (["A3", "C#4", "E4"], "A1", "E2", "C#2"),
        # B (8, competitive F major lift!): Bb - C - Am - Dm - Gm - C - F - A7
        (["Bb3", "D4", "F4"], "Bb1", "F2", "C2"),
        (["C4", "E4", "G4"], "C2", "G2", "A1"),
        (["A3", "C4", "E4"], "A1", "E2", "D2"),
        (["D4", "F4", "A4"], "D2", "A2", "G2"),
        (["G4", "Bb4", "D5"], "G2", "D3", "C2"),
        (["C4", "E4", "G4"], "C2", "G2", "F2"),
        (["F4", "A4", "C5"], "F2", "C3", "A1"),
        (["A3", "C#4", "E4"], "A1", "E2", "C#2"),
        # C (8, fierce dual-lead climax): Dm - Bb - C - Dm - Bb - Gm - A7 - A7
        (["D4", "F4", "A4"], "D2", "A2", "Bb1"),
        (["Bb3", "D4", "F4"], "Bb1", "F2", "C2"),
        (["C4", "E4", "G4"], "C2", "G2", "D2"),
        (["D4", "F4", "A4"], "D2", "A2", "Bb1"),
        (["Bb3", "D4", "F4"], "Bb1", "F2", "G1"),
        (["G4", "Bb4", "D5"], "G2", "D3", "A1"),
        (["A3", "C#4", "E4"], "A1", "E2", "G1"),
        (["A3", "E4", "G4"], "A1", "E2", "C#2"),
    ]
    for i, (ch, br, bf, ba) in enumerate(prog):
        b = 16.0 + i * 4.0
        bass.notes += walking_bass(b, br, bf, ba, style="gallop" if i >= 24 else "drive8", vel=0.88)
        horn.notes += chord_block(b, 0.75, ch, vel=0.66) + chord_block(b + 2.0, 0.75, ch, vel=0.62)
        drums.notes += drum_bar(b, style="boss" if i >= 24 else "battle", fill=(i in (7, 15, 23, 31)), crash=(i in (0, 8, 16, 24)))

    # Dual lead: Trumpet leads A & B, Pulse trades & soars in A' & C!
    trumpet.notes += phrase(16.0, [
        # A
        ("D5", 0.5), ("F5", 0.5), ("A5", 1.0), ("D6", 1.0), ("C6", 0.5), ("A5", 0.5),
        ("G5", 1.0), ("E5", 0.5), ("C5", 1.5), ("G5", 1.0),
        ("F5", 0.5), ("Bb5", 1.0), ("A5", 0.5), ("G5", 1.0), ("F5", 1.0),
        ("E5", 1.5), ("A5", 0.5), ("C#6", 2.0),
        ("D6", 1.0), ("A5", 0.5), ("F5", 1.5), ("A5", 1.0),
        ("C6", 1.0), ("A5", 0.5), ("F5", 1.5), ("C6", 1.0),
        ("Bb5", 0.5), ("A5", 0.5), ("G5", 1.0), ("Bb5", 1.0), ("D6", 1.0),
        ("C#6", 2.5), ("A5", 1.5),
        # A' (brass stabs/counter)
        ("D5", 1.0), (None, 1.0), ("A5", 1.0), (None, 1.0),
        ("G5", 1.0), (None, 1.0), ("Bb5", 1.0), (None, 1.0),
        ("C6", 1.0), (None, 1.0), ("G5", 1.0), (None, 1.0),
        ("A5", 2.0), ("F5", 2.0),
        ("Bb5", 1.5), ("F5", 0.5), ("D5", 2.0),
        ("G5", 1.5), ("Bb5", 0.5), ("D6", 2.0),
        ("B5", 1.5), ("G#5", 0.5), ("E5", 2.0),
        ("A5", 2.0), ("C#6", 2.0),
        # B
        ("F5", 0.5), ("Bb5", 1.0), ("D6", 1.5), ("C6", 1.0),
        ("G5", 0.5), ("C6", 1.0), ("E6", 1.5), ("D6", 1.0),
        ("C6", 1.0), ("A5", 0.5), ("E5", 1.5), ("C6", 1.0),
        ("D6", 1.5), ("A5", 0.5), ("F5", 2.0),
        ("Bb5", 1.0), ("G5", 0.5), ("D5", 1.5), ("Bb5", 1.0),
        ("C6", 1.0), ("G5", 0.5), ("E5", 1.5), ("C6", 1.0),
        ("A5", 1.5), ("C6", 0.5), ("F6", 2.0),
        ("E6", 2.5), ("C#6", 1.5),
        # C
        ("D6", 1.0), ("A5", 0.5), ("F5", 0.5), ("A5", 1.0), ("D6", 1.0),
        ("F6", 1.5), ("D6", 0.5), ("Bb5", 2.0),
        ("E6", 1.5), ("C6", 0.5), ("G5", 2.0),
        ("D6", 1.0), ("E6", 0.5), ("F6", 1.5), ("D6", 1.0),
        ("D6", 1.0), ("Bb5", 0.5), ("F5", 1.5), ("D6", 1.0),
        ("Bb5", 1.0), ("G5", 0.5), ("D5", 1.5), ("Bb5", 1.0),
        ("A5", 1.0), ("C#6", 1.0), ("E6", 2.0),
        ("A6", 2.5), ("E6", 1.5),
    ], default_vel=0.90)

    pulse.notes += phrase(16.0, [
        # A counter-arp accents
        (None, 2.0), ("A5", 0.5), ("F5", 0.5), ("A5", 1.0),
        (None, 2.0), ("G5", 0.5), ("E5", 0.5), ("G5", 1.0),
        (None, 2.0), ("F5", 0.5), ("D5", 0.5), ("F5", 1.0),
        (None, 2.0), ("E5", 0.5), ("G5", 0.5), ("A5", 1.0),
        (None, 2.0), ("D6", 0.5), ("A5", 0.5), ("F5", 1.0),
        (None, 2.0), ("C6", 0.5), ("A5", 0.5), ("F5", 1.0),
        (None, 2.0), ("D6", 0.5), ("Bb5", 0.5), ("G5", 1.0),
        ("A5", 0.5), ("C#6", 0.5), ("E6", 1.5), (None, 1.5),
        # A' (Pulse takes main blazing lead!)
        ("A5", 0.5), ("D6", 1.0), ("C6", 0.5), ("A5", 0.5), ("G5", 0.5), ("F5", 1.0),
        ("G5", 0.5), ("Bb5", 1.0), ("D6", 1.5), ("C6", 1.0),
        ("E6", 1.0), ("C6", 0.5), ("G5", 1.5), ("E5", 1.0),
        ("F5", 0.5), ("A5", 0.5), ("C6", 1.5), ("F6", 1.5),
        ("D6", 1.0), ("Bb5", 0.5), ("F5", 1.5), ("D6", 1.0),
        ("Bb5", 1.0), ("G5", 0.5), ("D5", 1.5), ("G5", 1.0),
        ("G#5", 0.5), ("B5", 0.5), ("E6", 1.5), ("D6", 1.5),
        ("C#6", 2.0), ("A5", 2.0),
        # B harmony
        ("D6", 1.5), ("Bb5", 0.5), ("F5", 2.0),
        ("E6", 1.5), ("C6", 0.5), ("G5", 2.0),
        ("E6", 1.5), ("C6", 0.5), ("A5", 2.0),
        ("F6", 1.5), ("D6", 0.5), ("A5", 2.0),
        ("D6", 1.5), ("Bb5", 0.5), ("G5", 2.0),
        ("E6", 1.5), ("C6", 0.5), ("G5", 2.0),
        ("F6", 2.0), ("C6", 2.0),
        ("C#6", 2.0), ("A5", 2.0),
        # C blazing unison + octave counterpoint
        ("D6", 0.5), ("F6", 0.5), ("A6", 1.0), ("F6", 1.0), ("D6", 1.0),
        ("Bb5", 0.5), ("D6", 0.5), ("F6", 1.5), ("D6", 1.5),
        ("C6", 0.5), ("E6", 0.5), ("G6", 1.5), ("E6", 1.5),
        ("F6", 1.0), ("E6", 0.5), ("D6", 1.5), ("A5", 1.0),
        ("Bb5", 1.0), ("D6", 1.0), ("F6", 2.0),
        ("G5", 1.0), ("Bb5", 1.0), ("D6", 2.0),
        ("C#6", 1.0), ("E6", 1.0), ("G6", 2.0),
        ("E6", 2.5), ("C#6", 1.5),
    ], default_vel=0.84)

    return SongSpec(
        id="ah_bgm_trainer_battle", title="Rival & Trainer Clash", title_ko="트레이너 승부!",
        kind="bgm", mood="승부·열정·트레이너",
        brief="168 BPM 브라스와 펄스 리드가 주거니 받거니 맞부딪히는 박진감 넘치는 트레이너 배틀 테마.",
        bpm=168, beats_per_bar=4, intro_bars=4, loop_bars=32,
        lanes=[trumpet, pulse, horn, bass, drums],
        reverb_rt60=1.1, reverb_wet=0.20,
    )


# ---------------------------------------------------------------------------
# 13. BOSS BATTLE — "Decisive Astral Clash" (E minor, 174 BPM, 4 + 32 bars = 49.7s)
# ---------------------------------------------------------------------------

def score_boss_battle() -> SongSpec:
    trumpet = TrackLane("trumpet", gain=0.76, pan=-0.16, reverb_send=0.28, chorus_send=0.16)
    pulse = TrackLane("pulse25", gain=0.70, pan=0.18, reverb_send=0.22)
    horn = TrackLane("horn", gain=0.70, pan=0.26, reverb_send=0.32, chorus_send=0.16)
    strings = TrackLane("strings", gain=0.54, pan=0.0, reverb_send=0.36)
    bass = TrackLane("bass_synth", gain=0.86, pan=0.0, reverb_send=0.06)
    drums = TrackLane("drum", gain=0.88, pan=0.0, reverb_send=0.20)

    # Intro (4 bars): Epic boss timpani + dramatic brass fanfare!
    intro_r = [("E2", ["E4", "B4", "E5"]), ("C2", ["C4", "G4", "C5"]),
               ("D2", ["D4", "A4", "D5"]), ("B1", ["B3", "F#4", "B4"])]
    for i, (r, ch) in enumerate(intro_r):
        b = i * 4.0
        bass.notes += walking_bass(b, r, "B2", style="gallop", vel=0.94)
        horn.notes += chord_block(b, 1.6, ch, vel=0.86) + chord_block(b + 2.0, 1.6, ch, vel=0.82)
        strings.notes += chord_block(b, 3.8, ch, vel=0.68)
        drums.notes += drum_bar(b, style="boss", fill=(i == 3), crash=(i in (0, 2)), timpani_note=r.replace("1", "3").replace("2", "3"))
    trumpet.notes += phrase(0.0, [
        ("E5", 0.5), ("B5", 1.5), ("C6", 0.5), ("B5", 0.5), ("G5", 1.0),
        ("C6", 1.5), ("G5", 0.5), ("E5", 2.0),
        ("D6", 1.5), ("A5", 0.5), ("F#5", 2.0),
        ("B5", 2.0), ("D#6", 2.0),
    ], default_vel=0.95)

    prog = [
        # A (8, intense E minor): Em - C - D - Em - C - Am - B7 - B7
        (["E4", "G4", "B4"], "E2", "B2", "C2"),
        (["C4", "E4", "G4"], "C2", "G2", "D2"),
        (["D4", "F#4", "A4"], "D2", "A2", "E2"),
        (["E4", "G4", "B4"], "E2", "B2", "C2"),
        (["C4", "E4", "G4"], "C2", "G2", "A1"),
        (["A3", "C4", "E4"], "A1", "E2", "B1"),
        (["B3", "D#4", "F#4"], "B1", "F#2", "A1"),
        (["B3", "F#4", "A4"], "B1", "F#2", "D#2"),
        # A' (8): Em - D - C - B7 - Em - G - Am - B7
        (["E4", "G4", "B4"], "E2", "B2", "D2"),
        (["D4", "F#4", "A4"], "D2", "A2", "C2"),
        (["C4", "E4", "G4"], "C2", "G2", "B1"),
        (["B3", "D#4", "F#4"], "B1", "F#2", "D#2"),
        (["E4", "G4", "B4"], "E2", "B2", "G2"),
        (["G4", "B4", "D5"], "G2", "D3", "A2"),
        (["A4", "C5", "E5"], "A2", "E3", "B2"),
        (["B3", "D#4", "F#4"], "B1", "F#2", "C2"),
        # B (8, heroic climactic modulation C - D - Em - G - C - D - B7 - B7)
        (["C4", "E4", "G4"], "C2", "G2", "D2"),
        (["D4", "F#4", "A4"], "D2", "A2", "E2"),
        (["E4", "G4", "B4"], "E2", "B2", "G2"),
        (["G4", "B4", "D5"], "G2", "D3", "C2"),
        (["C4", "E4", "G4"], "C2", "G2", "D2"),
        (["D4", "F#4", "A4"], "D2", "A2", "B1"),
        (["B3", "D#4", "F#4"], "B1", "F#2", "A1"),
        (["B3", "D#4", "A4"], "B1", "F#2", "D#2"),
        # C (8, dramatic Phrygian/minor boss fury): Em - F - Em - D - C - Am - B7 - B7
        (["E4", "G4", "B4"], "E2", "B2", "F2"),
        (["F4", "A4", "C5"], "F2", "C3", "E2"),
        (["E4", "G4", "B4"], "E2", "B2", "D2"),
        (["D4", "F#4", "A4"], "D2", "A2", "C2"),
        (["C4", "E4", "G4"], "C2", "G2", "A1"),
        (["A3", "C4", "E4"], "A1", "E2", "B1"),
        (["B3", "D#4", "F#4"], "B1", "F#2", "A1"),
        (["B3", "F#4", "A4"], "B1", "F#2", "D#2"),
    ]
    for i, (ch, br, bf, ba) in enumerate(prog):
        b = 16.0 + i * 4.0
        bass.notes += walking_bass(b, br, bf, ba, style="gallop", vel=0.90)
        strings.notes += chord_block(b, 3.8, ch, vel=0.60)
        horn.notes += chord_block(b, 1.0, ch, vel=0.72) + chord_block(b + 2.5, 1.0, ch, vel=0.68)
        drums.notes += drum_bar(
            b, style="boss", fill=(i in (7, 15, 23, 31)), crash=(i in (0, 8, 16, 24)),
            timpani_note=(br.replace("1", "3").replace("2", "3") if i in (0, 8, 16, 24, 28, 30) else None),
        )

    lead = phrase(16.0, [
        # A
        ("E5", 0.5), ("B5", 1.0), ("G5", 0.5), ("E5", 0.5), ("G5", 0.5), ("B5", 1.0),
        ("C6", 1.0), ("B5", 0.5), ("A5", 0.5), ("G5", 1.0), ("E5", 1.0),
        ("F#5", 0.5), ("A5", 1.0), ("D6", 1.5), ("C6", 1.0),
        ("B5", 2.0), ("G5", 1.0), ("E5", 1.0),
        ("C6", 1.0), ("G5", 0.5), ("E5", 1.5), ("C6", 1.0),
        ("A5", 1.0), ("E5", 0.5), ("C5", 1.5), ("A5", 1.0),
        ("B5", 1.5), ("F#5", 0.5), ("D#5", 2.0),
        ("F#5", 1.0), ("A5", 1.0), ("B5", 2.0),
        # A'
        ("E6", 1.0), ("D6", 0.5), ("B5", 1.5), ("G5", 1.0),
        ("D6", 1.0), ("C6", 0.5), ("A5", 1.5), ("F#5", 1.0),
        ("C6", 1.0), ("B5", 0.5), ("G5", 1.5), ("E5", 1.0),
        ("B5", 2.0), ("D#6", 1.0), ("B5", 1.0),
        ("E6", 1.5), ("B5", 0.5), ("G5", 2.0),
        ("G6", 1.5), ("D6", 0.5), ("B5", 2.0),
        ("E6", 1.0), ("C6", 0.5), ("A5", 1.5), ("C6", 1.0),
        ("B5", 2.5), (None, 1.5),
        # B (Heroic climax!)
        ("G5", 0.5), ("C6", 1.0), ("E6", 1.5), ("D6", 1.0),
        ("A5", 0.5), ("D6", 1.0), ("F#6", 1.5), ("E6", 1.0),
        ("G6", 1.5), ("F#6", 0.5), ("E6", 1.0), ("B5", 1.0),
        ("D6", 2.0), ("B5", 1.0), ("G5", 1.0),
        ("E6", 1.5), ("C6", 0.5), ("G5", 2.0),
        ("F#6", 1.5), ("D6", 0.5), ("A5", 2.0),
        ("B5", 1.0), ("D#6", 1.0), ("F#6", 2.0),
        ("A6", 2.5), ("F#6", 1.5),
        # C (Phrygian fury)
        ("E6", 1.0), ("B5", 0.5), ("G5", 1.5), ("E6", 1.0),
        ("F6", 1.5), ("C6", 0.5), ("A5", 2.0),
        ("E6", 1.0), ("B5", 0.5), ("G5", 1.5), ("E6", 1.0),
        ("D6", 1.5), ("A5", 0.5), ("F#5", 2.0),
        ("C6", 1.0), ("E6", 1.0), ("G6", 2.0),
        ("A5", 1.0), ("C6", 1.0), ("E6", 2.0),
        ("D#6", 1.5), ("B5", 0.5), ("F#5", 2.0),
        ("B5", 2.0), ("D#6", 2.0),
    ], default_vel=0.92)
    trumpet.notes += lead
    for ev in lead:
        pulse.notes.append(NoteEvent(ev.beat, ev.dur, ev.pitch, ev.vel * 0.78))

    return SongSpec(
        id="ah_bgm_boss_battle", title="Astral Boss Showdown", title_ko="결전! 보스 배틀",
        kind="bgm", mood="보스·결전·장엄",
        brief="174 BPM 팀파니와 갤럽 베이스, 강렬한 브라스·펄스 합주가 몰아치는 관장·보스 결전 테마.",
        bpm=174, beats_per_bar=4, intro_bars=4, loop_bars=32,
        lanes=[trumpet, pulse, horn, strings, bass, drums],
        reverb_rt60=1.35, reverb_wet=0.24,
    )


# ---------------------------------------------------------------------------
# 14. ENDING THEME — "Beneath the Same Stars" (D major, 98 BPM, 4 + 24 bars = 68.6s)
# ---------------------------------------------------------------------------

def score_ending() -> SongSpec:
    # Emotional grand reprise of the "Wind & Stars" rising-5th leitmotif in D major!
    epiano = TrackLane("epiano", gain=0.66, pan=-0.20, reverb_send=0.40, chorus_send=0.18)
    guitar = TrackLane("guitar", gain=0.58, pan=0.24, reverb_send=0.34)
    horn = TrackLane("horn", gain=0.72, pan=0.10, reverb_send=0.44, chorus_send=0.20)
    flute = TrackLane("flute", gain=0.68, pan=-0.12, reverb_send=0.42)
    strings = TrackLane("strings", gain=0.60, pan=0.0, reverb_send=0.50, chorus_send=0.24)
    glock = TrackLane("glock", gain=0.44, pan=0.34, reverb_send=0.48)
    bass = TrackLane("bass_tri", gain=0.74, pan=0.0, reverb_send=0.10)
    drums = TrackLane("drum", gain=0.48, pan=0.0, reverb_send=0.26)

    # Intro (4 bars): Nostalgic Rhodes + acoustic guitar sunset
    for i, (ch, br) in enumerate((
        (["D4", "F#4", "A4", "E5"], "D2"),
        (["G3", "B3", "D4", "A4"], "G2"),
        (["E3", "G3", "B3", "D4"], "E2"),
        (["A3", "C#4", "E4", "G4"], "A2"),
    )):
        b = i * 4.0
        epiano.notes += chord_block(b, 3.8, ch, vel=0.64, strum=0.06)
        guitar.notes += arp_bar(b, ch, step=0.5, vel=0.58)
        strings.notes += chord_block(b, 3.9, ch[:3], vel=0.48)
        bass.notes += walking_bass(b, br, br, style="sustain", vel=0.70)
    glock.notes += phrase(0.0, [
        ("A5", 1.5), ("E6", 2.5), ("D6", 1.5), ("B5", 2.5),
        ("G5", 1.5), ("B5", 2.5), ("A5", 3.5), (None, 0.5),
    ], default_vel=0.54)

    prog = [
        # A (8, tender flute): D - A/C# - Bm7 - F#m7 - G - D/F# - Em7 - A7
        (["D4", "F#4", "A4", "D5"], "D2", "A2", "C#2"),
        (["C#4", "E4", "A4", "C#5"], "C#2", "A2", "B1"),
        (["B3", "D4", "F#4", "A4"], "B1", "F#2", "A1"),
        (["A3", "C#4", "F#4", "A4"], "F#2", "C#3", "G2"),
        (["G3", "B3", "D4", "G4"], "G2", "D3", "F#2"),
        (["F#3", "A3", "D4", "F#4"], "F#2", "D3", "E2"),
        (["E3", "G3", "B3", "D4"], "E2", "B2", "A2"),
        (["E3", "A3", "C#4", "G4"], "A2", "E3", "C#3"),
        # B (8, grand warm horn reprise of "Wind & Stars"!):
        # D - G - A - Bm - G - D/F# - Em7 - A7
        (["D4", "F#4", "A4", "D5"], "D2", "A2", "G2"),
        (["G3", "B3", "D4", "G4"], "G2", "D3", "A2"),
        (["A3", "C#4", "E4", "A4"], "A2", "E3", "B2"),
        (["B3", "D4", "F#4", "B4"], "B1", "F#2", "G2"),
        (["G3", "B3", "D4", "G4"], "G2", "D3", "F#2"),
        (["F#3", "A3", "D4", "F#4"], "F#2", "D3", "E2"),
        (["E3", "G3", "B3", "D4"], "E2", "B2", "A2"),
        (["E3", "A3", "C#4", "G4"], "A2", "E3", "G2"),
        # C (8, emotional resolution): Gmaj7 - A6 - F#m7 - Bm7 - Em7 - A7 - D - Dmaj7
        (["G3", "B3", "D4", "F#4"], "G2", "D3", "A2"),
        (["A3", "C#4", "E4", "F#4"], "A2", "E3", "F#2"),
        (["F#3", "A3", "C#4", "E4"], "F#2", "C#3", "B1"),
        (["B3", "D4", "F#4", "A4"], "B1", "F#2", "E2"),
        (["E3", "G3", "B3", "D4"], "E2", "B2", "A2"),
        (["E3", "A3", "C#4", "G4"], "A2", "E3", "D2"),
        (["D4", "F#4", "A4", "D5"], "D2", "A2", "A2"),
        (["D4", "F#4", "A4", "C#5"], "D2", "A2", "A2"),
    ]
    for i, (ch, br, bf, ba) in enumerate(prog):
        b = 16.0 + i * 4.0
        epiano.notes += chord_block(b, 3.8, ch, vel=0.58, strum=0.05)
        guitar.notes += arp_bar(b, ch, step=0.5, vel=0.54)
        strings.notes += chord_block(b, 3.9, ch[:3], vel=0.54 if i < 8 else 0.68)
        bass.notes += walking_bass(b, br, bf, ba, style="sustain", vel=0.76)
        if i >= 8:
            drums.notes += drum_bar(b, style="cozy", fill=(i in (15, 23)), crash=(i in (8, 16)))

    # A: Tender flute sings the "Wind & Stars" rising-5th melody
    flute.notes += phrase(16.0, [
        ("A4", 1.0), ("E5", 1.5), ("F#5", 0.5), ("A5", 1.0),
        ("G5", 1.0), ("F#5", 0.5), ("E5", 1.5), ("C#5", 1.0),
        ("D5", 1.5), ("F#5", 0.5), ("B5", 1.0), ("A5", 1.0),
        ("F#5", 2.5), ("E5", 0.5), ("D5", 1.0),
        ("B4", 1.0), ("D5", 0.5), ("G5", 1.5), ("F#5", 1.0),
        ("A5", 1.5), ("F#5", 0.5), ("D5", 2.0),
        ("E5", 1.0), ("F#5", 1.0), ("G5", 1.0), ("B5", 1.0),
        ("A5", 3.0), (None, 1.0),
    ], default_vel=0.84)

    # B & C: Soaring warm French Horn takes over the grand reprise!
    horn.notes += phrase(48.0, [
        # B
        ("A4", 1.0), ("E5", 1.5), ("F#5", 0.5), ("A5", 1.0),
        ("B5", 1.5), ("A5", 0.5), ("G5", 1.0), ("D5", 1.0),
        ("E5", 1.5), ("A5", 0.5), ("C#6", 1.0), ("B5", 1.0),
        ("A5", 1.5), ("F#5", 0.5), ("D5", 2.0),
        ("G5", 1.5), ("A5", 0.5), ("B5", 1.0), ("G5", 1.0),
        ("A5", 1.5), ("F#5", 0.5), ("D5", 2.0),
        ("E5", 1.0), ("G5", 1.0), ("B5", 1.0), ("A5", 1.0),
        ("A5", 2.5), ("G5", 1.5),
        # C
        ("F#5", 1.5), ("G5", 0.5), ("A5", 1.0), ("B5", 1.0),
        ("C#6", 1.5), ("B5", 0.5), ("A5", 2.0),
        ("A5", 1.0), ("F#5", 0.5), ("C#5", 1.5), ("E5", 1.0),
        ("F#5", 1.5), ("D5", 0.5), ("B4", 2.0),
        ("G5", 1.0), ("F#5", 0.5), ("E5", 1.5), ("G5", 1.0),
        ("A5", 1.5), ("G5", 0.5), ("E5", 1.0), ("C#5", 1.0),
        ("D5", 2.5), ("F#5", 1.5),
        ("A5", 3.0), (None, 1.0),
    ], default_vel=0.86)

    # Flute joins horn an octave higher in C for emotional finale!
    for ev in horn.notes:
        if ev.beat >= 80.0:
            flute.notes.append(NoteEvent(ev.beat, ev.dur, ev.pitch + 12, ev.vel * 0.62))

    for i in (0, 4, 8, 12, 16, 20, 22):
        b = 16.0 + i * 4.0
        glock.notes += phrase(b + 2.0, [("A6", 0.5), ("F#6", 0.5), ("D6", 1.0)], default_vel=0.46)

    return SongSpec(
        id="ah_bgm_ending", title="Beneath the Same Stars", title_ko="같은 별빛 아래서 (엔딩)",
        kind="bgm", mood="감동·여운·엔딩",
        brief="로즈 피아노와 기타, 현악기, 프렌치 호른이 상승 5도 주제를 따뜻하게 되새기는 엔딩 크레딧 테마.",
        bpm=98, beats_per_bar=4, intro_bars=4, loop_bars=24,
        lanes=[epiano, guitar, horn, flute, strings, glock, bass, drums],
        reverb_rt60=1.95, reverb_wet=0.30,
    )


# ---------------------------------------------------------------------------
# 15. BOSS PINCH — "Final Stand!" (F minor, 186 BPM, 2 + 24 bars = 33.5s)
# ---------------------------------------------------------------------------

def score_boss_pinch() -> SongSpec:
    pulse = TrackLane("pulse25", gain=0.76, pan=-0.12, reverb_send=0.18, chorus_send=0.14)
    trumpet = TrackLane("trumpet", gain=0.76, pan=0.20, reverb_send=0.22)
    horn = TrackLane("horn", gain=0.64, pan=-0.26, reverb_send=0.24)
    bass = TrackLane("bass_synth", gain=0.88, pan=0.0, reverb_send=0.05)
    drums = TrackLane("drum", gain=0.90, pan=0.0, reverb_send=0.14)

    # Intro (2 bars): Blistering 186 BPM alarm ascent!
    for i, r in enumerate(("F2", "C2")):
        b = i * 4.0
        bass.notes += walking_bass(b, r, "C3", style="gallop", vel=0.95)
        drums.notes += drum_bar(b, style="pinch", fill=(i == 1), crash=(i == 0), timpani_note=r.replace("2", "3"))
    pulse.notes += phrase(0.0, [
        ("F5", 0.25), ("G5", 0.25), ("Ab5", 0.25), ("Bb5", 0.25), ("C6", 0.5), ("Db6", 0.5), ("C6", 1.0), ("Bb5", 1.0),
        ("C6", 0.5), ("Db6", 0.5), ("Eb6", 0.5), ("F6", 1.5), ("C6", 1.0),
    ], default_vel=0.96)

    prog = [
        # A (8, relentless F minor pinch): Fm - Eb - Db - C7 - Fm - Ab - Bbm - C7
        (["F4", "Ab4", "C5"], "F2", "C3", "Eb2"),
        (["Eb4", "G4", "Bb4"], "Eb2", "Bb2", "Db2"),
        (["Db4", "F4", "Ab4"], "Db2", "Ab2", "C2"),
        (["C4", "E4", "G4"], "C2", "G2", "E2"),
        (["F4", "Ab4", "C5"], "F2", "C3", "Ab2"),
        (["Ab4", "C5", "Eb5"], "Ab2", "Eb3", "Bb2"),
        (["Bb4", "Db5", "F5"], "Bb2", "F3", "C3"),
        (["C4", "E4", "G4"], "C2", "G2", "E2"),
        # B (8, heroic desperate counterattack): Db - Eb - Fm - Fm - Db - Eb - C7 - C7
        (["Db4", "F4", "Ab4"], "Db2", "Ab2", "Eb2"),
        (["Eb4", "G4", "Bb4"], "Eb2", "Bb2", "F2"),
        (["F4", "Ab4", "C5"], "F2", "C3", "Eb2"),
        (["F4", "Ab4", "C5"], "F2", "C3", "Db2"),
        (["Db4", "F4", "Ab4"], "Db2", "Ab2", "Eb2"),
        (["Eb4", "G4", "Bb4"], "Eb2", "Bb2", "C2"),
        (["C4", "E4", "G4"], "C2", "G2", "Bb2"),
        (["C4", "G4", "Bb4"], "C2", "G2", "E2"),
        # C (8, final sprint): Fm - Gb - Fm - Eb - Db - Bbm - C7 - C7
        (["F4", "Ab4", "C5"], "F2", "C3", "Gb2"),
        (["Gb4", "Bb4", "Db5"], "Gb2", "Db3", "F2"),
        (["F4", "Ab4", "C5"], "F2", "C3", "Eb2"),
        (["Eb4", "G4", "Bb4"], "Eb2", "Bb2", "Db2"),
        (["Db4", "F4", "Ab4"], "Db2", "Ab2", "Bb1"),
        (["Bb3", "Db4", "F4"], "Bb1", "F2", "C2"),
        (["C4", "E4", "G4"], "C2", "G2", "Bb1"),
        (["C4", "E4", "Bb4"], "C2", "G2", "E2"),
    ]
    for i, (ch, br, bf, ba) in enumerate(prog):
        b = 8.0 + i * 4.0
        bass.notes += walking_bass(b, br, bf, ba, style="gallop", vel=0.92)
        horn.notes += chord_block(b, 0.5, ch, vel=0.74) + chord_block(b + 1.0, 0.5, ch, vel=0.70) + chord_block(b + 2.5, 0.75, ch, vel=0.76)
        drums.notes += drum_bar(b, style="pinch", fill=(i in (7, 15, 23)), crash=(i in (0, 8, 16)))

    mel = phrase(8.0, [
        # A
        ("C6", 0.5), ("F6", 1.0), ("Eb6", 0.5), ("Db6", 0.5), ("C6", 0.5), ("Bb5", 0.5), ("C6", 0.5),
        ("Bb5", 1.0), ("G5", 0.5), ("Eb5", 1.5), ("Bb5", 1.0),
        ("Ab5", 0.5), ("Db6", 1.0), ("C6", 0.5), ("Bb5", 1.0), ("Ab5", 1.0),
        ("G5", 1.5), ("C6", 0.5), ("E6", 2.0),
        ("F6", 1.0), ("C6", 0.5), ("Ab5", 1.5), ("F6", 1.0),
        ("Eb6", 1.0), ("C6", 0.5), ("Ab5", 1.5), ("Eb6", 1.0),
        ("Db6", 0.5), ("C6", 0.5), ("Bb5", 1.0), ("Db6", 1.0), ("F6", 1.0),
        ("E6", 2.5), ("C6", 1.5),
        # B
        ("Ab5", 0.5), ("Db6", 1.0), ("F6", 1.5), ("Eb6", 1.0),
        ("Bb5", 0.5), ("Eb6", 1.0), ("G6", 1.5), ("F6", 1.0),
        ("Ab6", 1.5), ("G6", 0.5), ("F6", 1.0), ("C6", 1.0),
        ("F6", 2.0), ("C6", 1.0), ("Ab5", 1.0),
        ("F6", 1.5), ("Db6", 0.5), ("Ab5", 2.0),
        ("G6", 1.5), ("Eb6", 0.5), ("Bb5", 2.0),
        ("E6", 1.0), ("G6", 1.0), ("C6", 2.0),
        ("G6", 2.5), ("E6", 1.5),
        # C
        ("F6", 1.0), ("C6", 0.5), ("Ab5", 1.5), ("F6", 1.0),
        ("Gb6", 1.5), ("Db6", 0.5), ("Bb5", 2.0),
        ("F6", 1.0), ("C6", 0.5), ("Ab5", 1.5), ("F6", 1.0),
        ("Eb6", 1.5), ("Bb5", 0.5), ("G5", 2.0),
        ("Db6", 1.0), ("F6", 1.0), ("Ab6", 2.0),
        ("Bb5", 1.0), ("Db6", 1.0), ("F6", 2.0),
        ("E6", 1.5), ("C6", 0.5), ("G5", 2.0),
        ("C6", 2.0), ("E6", 2.0),
    ], default_vel=0.94)
    pulse.notes += mel
    trumpet.notes += mel

    return SongSpec(
        id="ah_bgm_boss_pinch", title="Boss Final Stand!", title_ko="보스전 클라이맥스!",
        kind="bgm", mood="위기·초고속·클라이맥스",
        brief="보스 마지막 에이스 몬스터에서 186 BPM으로 가속하는 초긴장 더블타임 브라스·펄스 테마.",
        bpm=186, beats_per_bar=4, intro_bars=2, loop_bars=24,
        lanes=[pulse, trumpet, horn, bass, drums],
        reverb_rt60=0.95, reverb_wet=0.16,
    )


# ---------------------------------------------------------------------------
# 16. VICTORY WILD (ME Intro + Loop) — (G major, 148 BPM, 2 + 12 bars = 22.7s)
# ---------------------------------------------------------------------------

def score_victory_wild() -> SongSpec:
    trumpet = TrackLane("trumpet", gain=0.76, pan=-0.12, reverb_send=0.28, chorus_send=0.14)
    pulse = TrackLane("pulse25", gain=0.62, pan=0.20, reverb_send=0.20)
    glock = TrackLane("glock", gain=0.44, pan=0.30, reverb_send=0.34)
    bass = TrackLane("bass_slap", gain=0.80, pan=0.0, reverb_send=0.06)
    drums = TrackLane("drum", gain=0.76, pan=0.0, reverb_send=0.18)

    # Intro (2 bars): Classic triumphant victory fanfare!
    trumpet.notes += phrase(0.0, [
        ("D5", 0.33), ("D5", 0.33), ("D5", 0.34), ("G5", 1.0), ("A5", 0.5), ("B5", 1.5),
        ("C6", 0.5), ("B5", 0.5), ("A5", 0.5), ("B5", 0.5), ("D6", 2.0),
    ], default_vel=0.95)
    pulse.notes += phrase(0.0, [
        ("B4", 0.33), ("B4", 0.33), ("B4", 0.34), ("D5", 1.0), ("F#5", 0.5), ("G5", 1.5),
        ("A5", 0.5), ("G5", 0.5), ("F#5", 0.5), ("G5", 0.5), ("B5", 2.0),
    ], default_vel=0.78)
    glock.notes += phrase(0.0, [(None, 4.0), ("G6", 0.5), ("B6", 0.5), ("D7", 3.0)], default_vel=0.58)
    bass.notes += walking_bass(0.0, "G2", "D3", style="bounce", vel=0.86) + walking_bass(4.0, "D2", "A2", style="bounce", vel=0.86)
    drums.notes += drum_bar(0.0, style="adventure", crash=True) + drum_bar(4.0, style="adventure", fill=True)

    # Loop (12 bars): Cheerful bouncy EXP/Level-Up loop so result screen never goes silent!
    prog = [
        (["G4", "B4", "D5"], "G2", "D3", "A2"),
        (["D4", "F#4", "A4"], "D2", "A2", "E2"),
        (["E4", "G4", "B4"], "E2", "B2", "D2"),
        (["C4", "E4", "G4"], "C2", "G2", "D2"),
        (["G4", "B4", "D5"], "G2", "D3", "C2"),
        (["C4", "E4", "G4"], "C2", "G2", "A2"),
        (["A4", "C5", "E5"], "A2", "E3", "D2"),
        (["D4", "F#4", "A4"], "D2", "A2", "F#2"),
        (["C4", "E4", "G4"], "C2", "G2", "D2"),
        (["D4", "F#4", "A4"], "D2", "A2", "B1"),
        (["G4", "B4", "D5"], "G2", "D3", "A2"),
        (["D4", "F#4", "A4"], "D2", "A2", "F#2"),
    ]
    for i, (ch, br, bf, ba) in enumerate(prog):
        b = 8.0 + i * 4.0
        bass.notes += walking_bass(b, br, bf, ba, style="bounce", vel=0.84)
        drums.notes += drum_bar(b, style="adventure", fill=(i in (7, 11)), crash=(i == 0))
        glock.notes += [NoteEvent(b + 0.0, 0.5, note_to_midi(ch[2]) + 12, 0.44)]

    mel = phrase(8.0, [
        ("G5", 0.5), ("B5", 0.5), ("D6", 1.0), ("B5", 0.5), ("G5", 0.5), ("B5", 1.0),
        ("A5", 1.0), ("F#5", 0.5), ("D5", 1.5), ("A5", 1.0),
        ("G5", 0.5), ("B5", 1.0), ("E6", 1.5), ("D6", 1.0),
        ("C6", 1.5), ("G5", 0.5), ("E5", 2.0),
        ("D5", 0.5), ("G5", 0.5), ("B5", 1.0), ("D6", 1.0), ("B5", 1.0),
        ("E6", 1.0), ("C6", 0.5), ("G5", 1.5), ("E6", 1.0),
        ("C6", 1.0), ("A5", 0.5), ("E5", 1.5), ("C6", 1.0),
        ("D6", 2.5), ("A5", 1.5),
        ("E6", 1.0), ("C6", 0.5), ("G5", 1.5), ("C6", 1.0),
        ("D6", 1.0), ("A5", 0.5), ("F#5", 1.5), ("A5", 1.0),
        ("G5", 0.5), ("B5", 0.5), ("D6", 1.5), ("G6", 1.5),
        ("F#6", 2.0), ("D6", 2.0),
    ], default_vel=0.88)
    trumpet.notes += mel
    pulse.notes += [NoteEvent(e.beat, e.dur, e.pitch - 12, e.vel * 0.65) for e in mel]

    return SongSpec(
        id="ah_me_victory_wild", title="Wild Victory Fanfare", title_ko="승리 팡파레 (야생)",
        kind="me", mood="승리·경쾌·축하",
        brief="인트로 팡파레 직후 밝은 축하 루프로 끊김 없이 이어지는 야생 전투 승리 테마.",
        bpm=148, beats_per_bar=4, intro_bars=2, loop_bars=12,
        lanes=[trumpet, pulse, glock, bass, drums],
        reverb_rt60=1.2, reverb_wet=0.22,
    )


# ---------------------------------------------------------------------------
# 17. VICTORY BOSS (ME Intro + Loop) — (D major, 152 BPM, 4 + 16 bars = 31.6s)
# ---------------------------------------------------------------------------

def score_victory_boss() -> SongSpec:
    # Grand D major boss victory echoing the "Wind & Stars" rising-5th leitmotif!
    trumpet = TrackLane("trumpet", gain=0.78, pan=-0.14, reverb_send=0.32, chorus_send=0.16)
    horn = TrackLane("horn", gain=0.70, pan=0.22, reverb_send=0.36)
    glock = TrackLane("glock", gain=0.50, pan=0.34, reverb_send=0.40)
    strings = TrackLane("strings", gain=0.54, pan=0.0, reverb_send=0.42)
    bass = TrackLane("bass_slap", gain=0.82, pan=0.0, reverb_send=0.06)
    drums = TrackLane("drum", gain=0.78, pan=0.0, reverb_send=0.20)

    # Intro (4 bars): Royal brass & timpani victory fanfare!
    trumpet.notes += phrase(0.0, [
        ("A4", 0.33), ("A4", 0.33), ("A4", 0.34), ("D5", 1.5), ("F#5", 0.5), ("A5", 1.0),
        ("Bb5", 1.0), ("A5", 0.5), ("G5", 0.5), ("A5", 2.0),
        ("B5", 0.5), ("C#6", 0.5), ("D6", 1.5), ("A5", 0.5), ("F#5", 1.0),
        ("E6", 1.0), ("D6", 3.0),
    ], default_vel=0.96)
    for i, (r, ch) in enumerate((
        ("D2", ["D4", "F#4", "A4"]), ("G2", ["G4", "Bb4", "D5"]),
        ("A2", ["A4", "D5", "F#5"]), ("D2", ["D4", "F#4", "A4"]),
    )):
        b = i * 4.0
        horn.notes += chord_block(b, 3.6, ch, vel=0.78)
        strings.notes += chord_block(b, 3.8, ch, vel=0.62)
        bass.notes += walking_bass(b, r, "A2", style="march", vel=0.88)
        drums.notes += drum_bar(b, style="adventure", fill=(i == 3), crash=(i in (0, 3)), timpani_note=r.replace("2", "3"))

    prog = [
        (["D4", "F#4", "A4"], "D2", "A2", "C#2"),
        (["A4", "C#5", "E5"], "A2", "E3", "B2"),
        (["B3", "D4", "F#4"], "B1", "F#2", "A1"),
        (["G3", "B3", "D4"], "G2", "D3", "A2"),
        (["D4", "F#4", "A4"], "D2", "A2", "G2"),
        (["G3", "B3", "D4"], "G2", "D3", "A2"),
        (["E4", "G4", "B4"], "E2", "B2", "A2"),
        (["A4", "C#5", "E5"], "A2", "E3", "C#3"),
        (["Bb3", "D4", "F4"], "Bb2", "F3", "C3"),
        (["C4", "E4", "G4"], "C3", "G3", "D3"),
        (["D4", "F#4", "A4"], "D2", "A2", "B1"),
        (["B3", "D4", "F#4"], "B1", "F#2", "G2"),
        (["G3", "B3", "D4"], "G2", "D3", "A2"),
        (["A4", "C#5", "E5"], "A2", "E3", "F#2"),
        (["D4", "F#4", "A4"], "D2", "A2", "G2"),
        (["A4", "C#5", "E5"], "A2", "E3", "C#3"),
    ]
    for i, (ch, br, bf, ba) in enumerate(prog):
        b = 16.0 + i * 4.0
        horn.notes += chord_block(b, 1.8, ch, vel=0.64) + chord_block(b + 2.0, 1.8, ch, vel=0.60)
        strings.notes += chord_block(b, 3.8, ch, vel=0.58)
        bass.notes += walking_bass(b, br, bf, ba, style="bounce", vel=0.86)
        drums.notes += drum_bar(b, style="adventure", fill=(i in (7, 15)), crash=(i in (0, 8)),
                                timpani_note=(br.replace("1", "3").replace("2", "3") if i in (0, 8, 10, 14) else None))
        glock.notes += [NoteEvent(b + 0.0, 0.7, note_to_midi(ch[2]) + 12, 0.48)]

    trumpet.notes += phrase(16.0, [
        # Echoes Wind & Stars rising-5th triumphantly!
        ("A4", 0.5), ("E5", 1.0), ("F#5", 0.5), ("A5", 1.0), ("D6", 1.0),
        ("C#6", 1.0), ("B5", 0.5), ("A5", 1.5), ("E5", 1.0),
        ("F#5", 0.5), ("B5", 1.0), ("A5", 0.5), ("F#5", 1.0), ("D5", 1.0),
        ("G5", 1.0), ("B5", 0.5), ("D6", 1.5), ("B5", 1.0),
        ("A5", 1.0), ("F#5", 0.5), ("D5", 1.5), ("A5", 1.0),
        ("B5", 1.0), ("G5", 0.5), ("D5", 1.5), ("B5", 1.0),
        ("G5", 0.5), ("A5", 0.5), ("B5", 1.0), ("D6", 1.0), ("B5", 1.0),
        ("C#6", 2.5), ("A5", 1.5),
        # Triumphant Bb->C->D cadence
        ("F5", 0.5), ("Bb5", 1.0), ("D6", 1.5), ("C6", 1.0),
        ("G5", 0.5), ("C6", 1.0), ("E6", 1.5), ("D6", 1.0),
        ("F#6", 1.5), ("E6", 0.5), ("D6", 1.0), ("A5", 1.0),
        ("B5", 1.5), ("A5", 0.5), ("F#5", 2.0),
        ("G5", 0.5), ("B5", 0.5), ("D6", 1.5), ("B5", 1.5),
        ("C#6", 1.0), ("A5", 0.5), ("E5", 1.5), ("A5", 1.0),
        ("D6", 1.5), ("A5", 0.5), ("F#5", 2.0),
        ("E6", 2.0), ("C#6", 2.0),
    ], default_vel=0.92)

    return SongSpec(
        id="ah_me_victory_boss", title="Champion Victory Fanfare", title_ko="대승리 팡파레 (보스·관장)",
        kind="me", mood="대승리·영광·팡파레",
        brief="웅장한 금관 팡파레 뒤 상승 5도 주제가 환희롭게 루프하는 보스·체육관 승리 테마.",
        bpm=152, beats_per_bar=4, intro_bars=4, loop_bars=16,
        lanes=[trumpet, horn, glock, strings, bass, drums],
        reverb_rt60=1.45, reverb_wet=0.26,
    )


# ---------------------------------------------------------------------------
# 18. CENTER HEAL JINGLE (One-shot ME) — Crisp 5-note Bell + Rhodes (~2.5s)
# ---------------------------------------------------------------------------

def score_center_heal() -> SongSpec:
    # Crisp, memorable original 5-note rising bell + warm Rhodes + sparkle harp jingle (C major)
    glock = TrackLane("glock", gain=0.88, pan=-0.10, reverb_send=0.40)
    epiano = TrackLane("epiano", gain=0.86, pan=0.12, reverb_send=0.34, chorus_send=0.18)
    harp = TrackLane("harp", gain=0.62, pan=-0.26, reverb_send=0.36)

    # 5 crisp, uplifting notes: G5 - G5 - B5 - D6 - G6 (bright, warm, totally original rhythm & harmony)
    mel5 = [
        ("G5", 0.45, 0.90),
        ("A5", 0.45, 0.92),
        ("C6", 0.50, 0.95),
        ("E6", 0.60, 0.96),
        ("G6", 2.40, 1.00),
    ]
    glock.notes += phrase(0.0, mel5, default_vel=0.95)
    epiano.notes += [
        *chord_block(0.0, 0.9, ["C4", "E4", "G4"], vel=0.76),
        *chord_block(0.9, 0.5, ["F4", "A4", "C5"], vel=0.80),
        *chord_block(1.4, 0.6, ["G4", "B4", "D5"], vel=0.84),
        *chord_block(2.0, 2.5, ["C4", "E4", "G4", "B4", "D5"], vel=0.92, strum=0.04),
    ]
    harp.notes += [
        NoteEvent(2.00, 1.8, "C5", 0.72),
        NoteEvent(2.14, 1.7, "E5", 0.76),
        NoteEvent(2.28, 1.6, "G5", 0.80),
        NoteEvent(2.42, 1.5, "B5", 0.84),
        NoteEvent(2.56, 1.5, "C6", 0.88),
    ]

    return SongSpec(
        id="ah_me_center_heal", title="Center Heal Jingle", title_ko="몬스터 센터 회복 징글",
        kind="me", mood="회복·맑음·징글",
        brief="글로켄슈필 5음과 따뜻한 로즈 피아노, 하프 반짝임이 어우러진 상쾌한 회복 징글.",
        bpm=132, beats_per_bar=4, intro_bars=0, loop_bars=0,
        lanes=[glock, epiano, harp],
        reverb_rt60=1.25, reverb_wet=0.24,
        target_rms_db=-13.8, peak_ceiling_db=-2.0,
    )


def all_scores() -> list[SongSpec]:
    return [
        score_title(),
        score_port(),
        score_lab(),
        score_center(),
        score_route1(),
        score_silvana(),
        score_woods(),
        score_gym(),
        score_cave(),
        score_shrine(),
        score_wild_battle(),
        score_trainer_battle(),
        score_boss_battle(),
        score_ending(),
        score_boss_pinch(),
        score_victory_wild(),
        score_victory_boss(),
        score_center_heal(),
    ]
