#!/usr/bin/env python3
"""Bespoke pixel-level generator for gold-v2 batch jp_city-b03 (10 items).

Every sprite is authored as an explicit 16px-wide token grid mapped directly
to locked ramps in harness/object-gen-v2/palettes/fable-city.json.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
SPEC_PATH = Path(__file__).resolve().with_suffix(".json")
OUT_DIR = Path(__file__).resolve().parent / "jp_city-b03_out"


def load_token_map(palette_path: Path) -> dict[str, tuple[int, int, int, int]]:
    data = json.loads(palette_path.read_text(encoding="utf-8"))
    ramps: dict[str, list[str]] = data["ramps"]

    prefixes = {
        "I": "ink",
        "K": "kuro",
        "A": "asphalt",
        "P": "pavement",
        "C": "concrete",
        "S": "steel",
        "W": "white",
        "Q": "coolwhite",
        "M": "cream",
        "N": "kinari",
        "D": "cedar",
        "O": "wood",
        "F": "floorwood",
        "T": "rooftile",
        "R": "brick",
        "r": "red",
        "o": "orange",
        "y": "yellow",
        "g": "green",
        "b": "blue",
        "n": "navy",
        "t": "teal",
        "G": "glass",
        "a": "aka",
        "c": "cha",
    }

    tmap: dict[str, tuple[int, int, int, int]] = {"..": (0, 0, 0, 0), ".": (0, 0, 0, 0)}
    for pfx, ramp_name in prefixes.items():
        cols = ramps[ramp_name]
        for idx, hx in enumerate(cols):
            h = hx.lstrip("#")
            rgba = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
            tmap[f"{pfx}{idx}"] = rgba
    return tmap


SPRITES: dict[str, tuple[int, int, list[str]]] = {
    # 1. jp-in-cs-ramp-arrow (16x16, flat ground north-pointing painted epoxy arrow — worn)
    "jp-in-cs-ramp-arrow": (
        16,
        16,
        [
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. C0 C0 .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. C0 W6 W5 C0 .. .. .. .. .. ..",
            ".. .. .. .. .. C0 W6 W6 W5 W4 C1 .. .. .. .. ..",
            ".. .. .. .. C0 W6 W5 W5 W4 W3 W2 C1 .. .. .. ..",
            ".. .. .. C0 W6 W5 W4 W4 W2 W1 W3 W2 C1 .. .. ..",
            ".. .. C0 W6 W5 W3 C1 W5 W4 W3 C1 W2 W1 C0 .. ..",
            ".. .. C1 W2 W1 C0 .. W5 W4 W2 .. C0 W1 C0 .. ..",
            ".. .. .. .. .. .. C1 W4 W2 W1 C1 .. .. .. .. ..",
            ".. .. .. .. .. .. C1 W2 W1 C2 .. .. .. .. .. ..",
            ".. .. .. .. .. .. C0 W5 W3 W2 C1 .. .. .. .. ..",
            ".. .. .. .. .. .. C0 W6 W5 W3 C1 .. .. .. .. ..",
            ".. .. .. .. .. .. C1 W5 W3 W1 C0 .. .. .. .. ..",
            ".. .. .. .. .. .. .. C1 W2 W1 C1 .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. C0 C0 .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ],
    ),
    # 2. jp-in-cs-ramp-arrow-e (16x16, flat ground east-pointing painted epoxy arrow)
    "jp-in-cs-ramp-arrow-e": (
        16,
        16,
        [
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. C0 C1 .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. C0 W6 C0 .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. C1 W6 W5 C0 .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. C0 W6 W5 C0 .. .. ..",
            ".. C0 C0 C1 C0 C0 C0 C1 C0 W6 W5 W4 W4 C0 .. ..",
            ".. C0 W6 W5 W5 W3 W5 W5 W6 W5 W5 W4 W3 W3 C0 ..",
            ".. C1 W5 W4 W3 W2 W4 W4 W4 W4 W3 W3 W2 W2 C0 ..",
            ".. C0 C1 C1 C0 C1 C0 C0 C1 W4 W3 W2 W2 C0 .. ..",
            ".. .. .. .. .. .. .. .. .. C0 W4 W2 C0 .. .. ..",
            ".. .. .. .. .. .. .. .. C1 W4 W2 C0 .. .. .. ..",
            ".. .. .. .. .. .. .. .. C0 W2 C0 .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. C0 C0 .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ],
    ),
    # 3. jp-in-cs-cable-drum (16x32, orthographic 3/4 wooden spool: equal-diameter back & front flanges + coiled black wire core)
    "jp-in-cs-cable-drum": (
        16,
        32,
        [
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. I0 I0 I0 I0 I0 I0 I0 I0 .. .. .. ..",
            ".. .. I0 I0 D6 D6 D5 D5 D5 D4 D4 D3 I0 I0 .. ..",
            ".. I0 D6 D5 D5 D4 D4 D3 D3 D3 D2 D2 D1 O2 I0 ..",
            "I0 D5 D4 D3 I0 I0 I0 I0 I0 I0 I0 I0 D2 D1 O1 I0",
            "I0 D4 D3 I0 K2 K4 K5 K6 K5 K4 K3 K2 I0 D1 O1 I0",
            "I0 D4 O3 K2 K4 K5 K6 K5 K4 K3 K2 K1 K1 O2 O1 I0",
            "I0 D3 O3 K1 K2 K1 K1 K1 K1 K1 K0 K0 K0 O2 O1 I0",
            "I0 o4 K3 K4 K5 K6 K5 K4 K4 K3 K2 K1 K1 O2 O1 I0",
            "I0 D3 O3 K1 K2 K2 K1 K1 K1 K1 K0 K0 K0 O2 O0 I0",
            ".. I0 O2 K3 K5 K6 K5 K5 K4 K3 K2 K1 K1 O1 I0 ..",
            ".. I0 K2 K2 I0 I0 I0 I0 I0 I0 I0 I0 K1 K1 I0 ..",
            ".. I0 I0 I0 D6 D6 D6 D5 D5 D5 D4 D3 I0 I0 I0 ..",
            "I0 D6 D6 D5 D5 D4 D4 D4 D3 D3 D3 D2 D2 D1 O2 I0",
            "I0 D5 D5 D4 D4 O4 D4 D4 D4 D3 O3 D2 D2 D1 O1 I0",
            "I0 D5 D4 S6 S3 O4 D4 D3 D3 D3 O3 S5 S2 D1 O1 I0",
            "I0 D5 D4 D4 D3 O4 D3 D3 D2 D2 O3 D2 D2 D1 O1 I0",
            "I0 D4 D4 D3 D3 O4 S5 S5 S4 S3 O3 D2 D1 D1 O1 I0",
            "I0 D4 D3 D3 D3 S5 S4 K0 K0 S3 S2 D2 D1 O2 O1 I0",
            "I0 D4 D3 D3 D2 S5 S3 K0 K0 S2 S1 D1 D1 O2 O1 I0",
            "I0 D3 D3 D2 D2 O4 S4 S3 S2 S1 O2 D1 O2 O2 O1 I0",
            "I0 D3 D3 D2 D2 O4 D2 D2 D1 D1 O2 D1 O2 O1 O1 I0",
            "I0 D3 D2 S5 S2 O3 D2 D2 D1 D1 O2 S4 S1 O1 O0 I0",
            "I0 O3 D2 D2 D1 O3 D2 D1 D1 O2 O2 O2 O2 O1 O0 I0",
            ".. I0 D2 D2 D1 O3 D1 D1 O2 O2 O2 O2 O1 O0 I0 ..",
            ".. I0 F5 F4 I0 O2 O2 O2 O2 O1 O1 I0 F3 F2 I0 ..",
            ".. I0 F4 F3 F2 I0 I0 I0 I0 I0 I0 F3 F2 O1 I0 ..",
            ".. K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 ..",
            ".. .. .. K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ],
    ),
    # 4. jp-in-cs-cone (16x32, red traffic cone on black square base with 2 white reflective bands)
    "jp-in-cs-cone": (
        16,
        32,
        [
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. I0 I0 I0 I0 .. .. .. .. .. ..",
            ".. .. .. .. .. I0 r5 r5 r4 r3 I0 .. .. .. .. ..",
            ".. .. .. .. .. I0 r5 r2 r1 r3 I0 .. .. .. .. ..",
            ".. .. .. .. .. I0 r5 r4 r3 r2 I0 .. .. .. .. ..",
            ".. .. .. .. I0 r5 r4 r3 r3 r2 r1 I0 .. .. .. ..",
            ".. .. .. .. I0 W6 W5 r3 r2 W2 W1 I0 .. .. .. ..",
            ".. .. .. .. I0 W6 W5 W5 W4 W3 W1 I0 .. .. .. ..",
            ".. .. .. I0 r4 W5 W6 W5 W4 W3 W1 r1 I0 .. .. ..",
            ".. .. .. I0 r5 r4 r4 r3 r3 r2 r2 r1 I0 .. .. ..",
            ".. .. .. I0 r5 r4 r4 r3 r3 r2 r1 r0 I0 .. .. ..",
            ".. .. .. I0 W6 W5 r4 r3 r2 r2 W2 W1 I0 .. .. ..",
            ".. .. I0 W6 W6 W5 W5 W4 W4 W3 W2 W1 W0 I0 .. ..",
            ".. .. I0 W5 W6 W5 W5 W4 W3 W3 W2 W1 W0 I0 .. ..",
            ".. .. I0 r5 r4 W5 W4 W4 W3 W2 W1 r1 r0 I0 .. ..",
            ".. .. I0 r5 r4 r4 r3 r3 r3 r2 r2 r1 r0 I0 .. ..",
            ".. I0 K3 I0 r5 r4 r3 r3 r2 r2 r1 r0 I0 K2 I0 ..",
            "I0 K4 K5 K3 r4 r4 r3 r3 r2 r2 r1 r1 K2 K3 K1 I0",
            "I0 K4 K4 K3 K2 r3 r3 r2 r2 r1 r0 K1 K2 K2 K1 I0",
            "I0 K5 K4 K4 K4 K3 K3 K3 K2 K2 K2 K2 K2 K1 K1 I0",
            "I0 K2 K2 K1 K1 K1 K1 K1 K1 K1 K1 K1 K0 K0 K0 I0",
            ".. K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 ..",
            ".. .. K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ],
    ),
    # 5. jp-in-cs-exit-light (16x32, ceiling-hung glowing green exit sign — white right-arrow ONLY)
    "jp-in-cs-exit-light": (
        16,
        32,
        [
            ".. .. .. I0 S5 S3 I0 .. .. I0 S5 S3 I0 .. .. ..",
            ".. .. .. .. I0 S4 I0 .. .. .. I0 S3 I0 .. .. ..",
            ".. .. .. .. I0 S4 I0 .. .. .. I0 S3 I0 .. .. ..",
            ".. .. .. .. I0 S5 I0 .. .. .. I0 S4 I0 .. .. ..",
            ".. I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 ..",
            "I0 Q5 Q4 Q4 Q4 Q4 Q3 Q3 Q3 Q3 Q3 Q3 Q2 Q2 S3 I0",
            "I0 Q4 Q3 Q3 Q3 Q3 Q3 Q2 Q2 Q2 Q2 Q2 Q1 S3 S2 I0",
            "I0 Q5 Q5 Q4 Q4 Q4 Q4 Q3 Q3 Q3 Q3 Q2 Q2 S4 S2 I0",
            "I0 S5 g1 g2 g2 g3 g3 g3 g3 g3 g2 g2 g2 g1 S2 I0",
            "I0 S5 g2 g3 g3 g4 g4 g4 g5 g4 g3 g3 g2 g1 S2 I0",
            "I0 S4 g2 g3 g4 g4 g4 g5 W6 g5 g4 g3 g2 g1 S2 I0",
            "I0 S4 g2 g3 g4 g5 g5 g5 W6 W6 g5 g4 g3 g1 S2 I0",
            "I0 S4 g2 g4 W6 W6 W6 W6 W6 W6 W6 g5 g3 g1 S1 I0",
            "I0 S4 g2 g4 W5 W5 W5 W5 W6 W6 W6 g5 g3 g1 S1 I0",
            "I0 S3 g2 g3 g4 g4 g4 g5 W5 W6 g5 g4 g3 g1 S1 I0",
            "I0 S3 g2 g3 g3 g4 g4 g5 W5 g4 g3 g3 g2 g1 S1 I0",
            "I0 S3 g1 g2 g3 g3 g3 g4 g4 g3 g3 g2 g2 g0 S1 I0",
            "I0 S3 S2 S2 g4 S2 S3 g3 g3 S2 S2 S2 S1 S1 S0 I0",
            ".. I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ],
    ),
    # 6. jp-in-cs-item-car-trunk (16x32, open black suitcase on floor: red lining/straps, flashlight/docs/cloth, front handle)
    "jp-in-cs-item-car-trunk": (
        16,
        32,
        [
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 ..",
            "I0 S5 K5 K4 K4 K3 K3 K3 K3 K3 K2 K2 K2 S4 K1 I0",
            "I0 K4 K2 r2 r3 r3 r3 r2 r2 r2 r2 r1 r1 K1 K1 I0",
            "I0 K4 K2 M5 r3 r3 r3 r3 r2 r2 r2 M4 r1 K1 K1 I0",
            "I0 K3 K2 r2 M5 r3 r3 r2 r2 r2 M4 r2 r1 K1 K1 I0",
            "I0 K3 K2 r2 r2 M4 S6 S5 M4 M3 r2 r1 r1 K1 K0 I0",
            "I0 K3 K1 r2 r2 M4 M3 S4 M4 r2 r2 r1 r0 K1 K0 I0",
            "I0 K3 K1 r2 M4 r2 r2 r2 r2 M3 r1 r1 r0 K1 K0 I0",
            "I0 K2 K1 M4 r2 r2 r2 r1 r1 r1 M2 r0 r0 K1 K0 I0",
            "I0 S4 K2 K2 r1 r1 r1 r1 r0 r0 r0 K1 K1 S3 K0 I0",
            "I0 K1 S3 K1 K1 S4 K1 K1 K1 S3 K1 K1 S2 K0 K0 I0",
            "I0 K4 b4 b5 b4 b3 b2 K1 W6 W6 W5 W5 M4 K2 K1 I0",
            "I0 K4 b5 b4 b3 b3 b2 K1 W6 Q2 W5 Q2 W4 K2 K1 I0",
            "I0 K3 b3 b2 K1 K1 S5 y4 K2 W6 W5 W4 M3 K2 K1 I0",
            "I0 K3 S5 S6 S5 S4 S6 y5 W6 K2 W5 Q2 W3 K1 K1 I0",
            "I0 K3 S2 S2 S1 S1 S3 y4 y3 K1 M4 M3 r0 K1 K0 I0",
            "I0 K3 r1 K1 K1 K1 K1 K1 r1 r1 r0 r0 r0 K1 K0 I0",
            "I0 S6 K5 S6 K4 K4 K4 K3 K3 K3 K2 K2 S5 K2 S4 I0",
            "I0 K3 K2 S5 K2 K2 K2 K2 K2 K2 K1 K1 S4 K1 K1 I0",
            "I0 K3 K2 K2 K2 S6 K0 K0 K0 S5 K1 K1 K1 K1 K0 I0",
            "I0 K2 K2 K1 K1 S5 K5 K5 K4 S4 K1 K1 K1 K0 K0 I0",
            "I0 K2 K1 K1 K1 K0 K0 K0 K0 K0 K1 K0 K0 K0 K0 I0",
            "I0 S4 K1 K1 K1 K1 K1 K1 K1 K1 K1 K0 K0 S2 K0 I0",
            ".. K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 ..",
            ".. .. K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ],
    ),
    # 7. jp-in-cs-pay-machine (16x32, gray parking payment kiosk — 3/4 top, dark screen, color dot buttons, slots, coin cup)
    "jp-in-cs-pay-machine": (
        16,
        32,
        [
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 ..",
            "I0 S6 Q4 Q4 Q3 Q3 Q3 Q3 Q3 Q2 S5 S5 S4 S4 S3 I0",
            "I0 Q4 Q4 Q3 Q3 Q3 Q3 Q2 Q2 S5 S5 S4 S4 S4 S3 I0",
            "I0 Q4 Q3 Q3 Q2 Q2 Q2 S5 S5 S5 S4 S4 S4 S3 S2 I0",
            "I0 S6 S5 S5 S5 S5 S4 S4 S4 S4 S4 S3 S3 S3 S2 I0",
            "I0 Q5 Q4 Q4 Q4 Q3 Q3 Q3 S5 S5 S5 S4 S4 S3 S2 I0",
            "I0 S3 b3 b4 b3 b3 b3 b2 b2 b2 b2 n2 n1 S2 S1 I0",
            "I0 S5 S3 S2 S2 S2 S2 S2 S2 S3 S4 S4 S3 S3 S2 I0",
            "I0 S5 S3 G0 G1 G2 G1 G0 S2 S4 g4 S3 y4 S3 S2 I0",
            "I0 S5 S3 G0 G1 G1 G0 G0 S2 S4 S3 S3 S3 S3 S2 I0",
            "I0 S5 S3 G0 G0 G1 G2 G0 S2 S4 b4 S3 r4 S3 S2 I0",
            "I0 S4 S3 G0 G0 G0 G1 G0 S2 S3 S3 S3 S3 S3 S2 I0",
            "I0 S4 S4 S4 S5 S5 S4 S4 S3 S4 S3 S6 S2 S3 S2 I0",
            "I0 S4 S4 g4 g4 g3 S4 S4 S4 o4 o4 S3 S3 S3 S2 I0",
            "I0 S4 S3 K0 K0 K0 K0 S3 S3 K0 K0 K0 S3 S2 S1 I0",
            "I0 S4 S4 S6 S5 S5 S5 S4 S3 S5 S5 S4 S3 S3 S1 I0",
            "I0 S4 S4 S4 S4 S4 S3 S3 S3 S3 S3 S3 S2 S2 S1 I0",
            "I0 S2 S1 S1 S1 S1 S1 S1 S1 S1 S1 S1 S1 S1 S0 I0",
            "I0 S5 S6 S5 S5 S5 S5 S4 S4 S4 S4 S4 S3 S3 S2 I0",
            "I0 S5 S4 S4 S4 S4 S4 S4 S3 S3 S3 S3 S3 S2 S1 I0",
            "I0 S4 S4 S2 S1 S1 S1 S1 S1 S2 S3 S6 S2 S2 S1 I0",
            "I0 S4 S4 S2 K0 K0 K0 K0 S0 S2 S3 S1 S3 S2 S1 I0",
            "I0 S4 S3 S2 K0 S0 S1 S1 S0 S2 S3 S3 S3 S2 S1 I0",
            "I0 S4 S3 S3 S6 S6 S5 S5 S4 S3 S3 S3 S2 S2 S1 I0",
            "I0 S4 S3 S3 S3 S3 S3 S3 S3 S3 S2 S2 S2 S1 S1 I0",
            "I0 K3 K2 K2 K2 K2 K2 K2 K2 K1 K1 K1 K1 K1 K0 I0",
            "I0 K2 K1 K1 K1 K1 K1 K1 K1 K1 K0 K0 K0 K0 K0 I0",
            ".. K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 ..",
            ".. .. K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ],
    ),
    # 8. jp-in-cs-rubble (16x32, angular tilted concrete ceiling slab, fractured cross-section, protruding bent rusty rebar, chunks & grit)
    "jp-in-cs-rubble": (
        16,
        32,
        [
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. I0 I0 I0 .. .. ..",
            ".. .. .. .. .. I0 I0 I0 I0 .. I0 T4 T3 I0 .. ..",
            ".. .. .. .. I0 C6 C6 C5 C5 I0 I0 T3 I0 .. .. ..",
            ".. .. .. I0 C6 C6 C5 C5 C4 C4 T4 R2 I0 .. .. ..",
            ".. .. I0 C6 C5 C5 C4 C2 C4 C4 C4 C3 C2 I0 .. ..",
            ".. I0 C6 C5 C5 C4 C2 C5 C4 C4 C3 C2 C1 C0 I0 ..",
            ".. I0 C5 C5 C4 C4 C5 C4 C3 C2 C2 C1 R2 T4 I0 ..",
            ".. I0 C3 C4 C4 C4 C3 C3 C2 C1 C1 C0 I0 T3 R1 I0",
            ".. I0 C2 C3 C3 C3 C2 C2 C1 C1 C0 I0 .. I0 I0 ..",
            "I0 T4 R2 C2 C2 C2 C1 C1 C0 I0 I0 C5 C4 I0 .. ..",
            "I0 R1 I0 I0 C1 C1 C0 I0 I0 C6 C6 C5 C4 C3 I0 ..",
            ".. .. I0 C6 C5 I0 I0 C5 C6 C5 C4 C4 C3 C2 I0 ..",
            ".. I0 C6 C6 C5 C4 I0 C4 C5 C4 C3 C2 C2 C1 I0 ..",
            "I0 C6 C5 C5 C4 C3 I0 I0 C2 C2 C1 C1 C1 C0 I0 ..",
            "I0 C5 C4 C3 C2 C2 C1 I0 C5 C4 I0 C0 C0 K0 I0 ..",
            "I0 C3 C2 C2 C1 C1 C0 I0 C6 C5 C4 I0 K0 I0 .. ..",
            ".. I0 C1 C1 C0 K0 I0 C5 C5 C4 C3 C2 I0 .. C4 I0",
            ".. I0 K0 K0 I0 .. I0 C3 C2 C2 C1 C0 I0 I0 C2 K0",
            "I0 C5 C3 I0 .. .. .. I0 C1 C1 C0 K0 I0 .. K0 ..",
            "K0 C2 K0 .. .. .. .. .. K0 K0 K0 K0 .. C4 K0 ..",
            ".. .. .. C5 K0 .. .. .. .. .. .. .. .. K0 .. ..",
            ".. .. .. K0 .. .. C3 K0 .. .. C2 K0 .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ],
    ),
    # 9. jp-in-cs-shutter (16x48, half-open rolled steel shutter doorway: top box, side rails, slats, bottom bar, open gap, floor sill)
    "jp-in-cs-shutter": (
        16,
        48,
        [
            "I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0",
            "I0 S6 S6 S5 S5 S5 S5 S5 S5 S5 S4 S4 S4 S4 S3 I0",
            "I0 S6 S5 S5 S5 S5 S5 S4 S4 S4 S4 S4 S3 S3 S3 I0",
            "I0 S5 S5 S5 S4 S4 S4 S4 S4 S3 S3 S3 S3 S3 S2 I0",
            "I0 S5 S4 S4 S4 S4 S4 S3 S3 S3 S3 S3 S2 S2 S2 I0",
            "I0 S6 S6 S6 S5 S5 S5 S5 S5 S4 S4 S4 S4 S3 S3 I0",
            "I0 S5 S4 S4 S4 S4 S3 S3 S3 S3 S3 S2 S2 S2 S1 I0",
            "I0 S6 S4 S3 S3 S3 S3 S3 S3 S2 S2 S2 S2 S5 S1 I0",
            "I0 S4 S3 S3 S2 S2 S2 S2 S2 S2 S2 S1 S1 S1 S1 I0",
            "I0 S2 S1 S0 K0 K0 K0 K0 K0 K0 K0 K0 K0 S0 S1 I0",
            "I0 S5 S2 S5 S6 S5 S5 S5 S4 S4 S4 S3 S2 I0 S3 I0",
            "I0 S5 S2 S4 S5 S4 S4 S4 S3 S3 S3 S2 S1 I0 S3 I0",
            "I0 S4 S1 S1 S2 S2 S1 S1 S1 S1 S1 S0 S0 I0 S2 I0",
            "I0 S5 S2 S5 S6 S5 S5 S4 S4 S4 S3 S3 S2 I0 S3 I0",
            "I0 S6 S2 S4 S4 S4 D2 S4 S3 S3 S2 S2 S1 I0 S5 I0",
            "I0 S4 S1 S1 S2 S2 S1 S1 S1 S1 S1 S0 S0 I0 S2 I0",
            "I0 S5 S2 S5 S6 S5 S5 S4 S4 S4 S3 S3 S2 I0 S3 I0",
            "I0 S4 S2 S4 S5 S4 S4 S3 S3 C2 S2 S2 S1 I0 S2 I0",
            "I0 S4 S1 S1 S2 S2 S1 S1 S1 S1 S1 S0 S0 I0 S2 I0",
            "I0 S5 S2 S5 S6 S5 S5 S4 S4 S4 S3 S3 S2 I0 S3 I0",
            "I0 S4 S2 S4 S5 S4 S4 S3 S3 S3 S2 S2 S1 I0 S2 I0",
            "I0 S4 S1 S1 S2 S2 S1 S1 S1 S1 S1 S0 S0 I0 S2 I0",
            "I0 S5 S2 S5 S6 S5 S5 S4 S4 S4 S3 S3 S2 I0 S3 I0",
            "I0 S4 S2 S4 S4 S4 S3 S3 S3 S2 S2 S2 S1 I0 S2 I0",
            "I0 S6 S1 S1 S2 S2 S1 S1 S1 S1 S1 S0 S0 I0 S5 I0",
            "I0 S5 S2 S6 S6 S5 S5 S5 S5 S4 S4 S3 S2 I0 S3 I0",
            "I0 S4 S2 S4 S5 S4 y4 y3 S6 S4 S3 S3 S2 I0 S2 I0",
            "I0 S4 S1 K1 K2 K2 K3 K4 K3 K2 K1 K1 K0 I0 S2 I0",
            "I0 S4 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 S2 I0",
            "I0 S4 I0 .. .. .. .. .. .. .. .. .. .. I0 S1 I0",
            "I0 S5 I0 .. .. .. .. .. .. .. .. .. .. I0 S2 I0",
            "I0 S4 I0 .. .. .. .. .. .. .. .. .. .. I0 S2 I0",
            "I0 S4 I0 .. .. .. .. .. .. .. .. .. .. I0 S2 I0",
            "I0 S4 I0 .. .. .. .. .. .. .. .. .. .. I0 S2 I0",
            "I0 S6 I0 .. .. .. .. .. .. .. .. .. .. I0 S5 I0",
            "I0 S4 I0 .. .. .. .. .. .. .. .. .. .. I0 S2 I0",
            "I0 S4 I0 .. .. .. .. .. .. .. .. .. .. I0 S2 I0",
            "I0 S4 I0 .. .. .. .. .. .. .. .. .. .. I0 S2 I0",
            "I0 S4 I0 .. .. .. .. .. .. .. .. .. .. I0 S2 I0",
            "I0 S4 I0 .. .. .. .. .. .. .. .. .. .. I0 S2 I0",
            "I0 S4 I0 .. .. .. .. .. .. .. .. .. .. I0 S2 I0",
            "I0 S3 I0 .. .. .. .. .. .. .. .. .. .. I0 S2 I0",
            "I0 S3 I0 .. .. .. .. .. .. .. .. .. .. I0 S1 I0",
            "I0 S5 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 S3 I0",
            "I0 S6 S5 S5 S5 S5 S5 S4 S4 S4 S4 S4 S3 S3 S3 I0",
            "I0 S4 S2 S1 S1 S1 S1 S1 S1 S1 S1 S1 S1 S1 S2 I0",
            "I0 S3 S4 S4 S3 S3 S3 S3 S3 S2 S2 S2 S2 S2 S1 I0",
            "K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0",
        ],
    ),
    # 10. jp-in-cs-work-light (16x48, tripod floodlight stand — dark 3/4 hood, glowing yellow face + wire mesh cage, smooth dangling cord)
    "jp-in-cs-work-light": (
        16,
        48,
        [
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. I0 I0 I0 I0 I0 I0 .. .. .. .. ..",
            ".. .. .. .. .. I0 K5 K4 K3 K2 I0 .. .. .. .. ..",
            ".. .. I0 I0 I0 I0 K3 I0 I0 K2 I0 I0 I0 I0 .. ..",
            ".. I0 K5 K4 K2 K4 K2 K4 K2 K3 K1 K3 K2 K1 I0 ..",
            ".. I0 K4 K3 K3 K3 K3 K3 K2 K2 K2 K2 K1 K1 I0 ..",
            ".. I0 y5 y5 y4 y4 y4 y4 y4 y3 y3 y3 y2 y2 I0 ..",
            ".. I0 y4 o4 y5 S3 y5 y5 y5 S2 y5 o4 y3 y2 I0 ..",
            "I0 r4 y4 y5 W6 S3 W6 W6 W6 S2 W6 y5 y3 r2 I0 ..",
            "I0 r2 S5 S3 S3 S4 S3 S3 S3 S3 S2 S2 S3 r1 I0 ..",
            ".. I0 S5 y5 W6 S3 W6 W6 W6 S2 W6 y5 S3 I0 .. ..",
            ".. I0 y3 y5 y5 S3 y5 W6 y5 S2 y5 y4 y2 I0 .. ..",
            ".. I0 S4 y4 o4 S2 y4 y5 y4 S2 o4 y3 S2 I0 .. ..",
            ".. I0 S5 y3 y3 y3 y3 y2 y2 y2 y2 y1 S3 I0 .. ..",
            ".. .. I0 S5 I0 I0 I0 I0 I0 I0 I0 S3 I0 .. .. ..",
            ".. .. I0 S5 S4 K2 K3 K3 K2 S3 S2 K1 I0 .. .. ..",
            ".. .. .. I0 I0 I0 y4 y3 I0 I0 K2 K0 .. .. .. ..",
            ".. .. .. .. .. I0 y4 y3 I0 .. K2 K0 .. .. .. ..",
            ".. .. .. .. .. I0 y4 y3 I0 .. .. K2 K0 .. .. ..",
            ".. .. .. .. .. I0 y4 y3 I0 .. .. K2 K0 .. .. ..",
            ".. .. .. .. .. I0 K4 K2 I0 .. .. K2 K0 .. .. ..",
            ".. .. .. .. .. I0 r4 r2 I0 .. K2 K0 .. .. .. ..",
            ".. .. .. .. .. I0 K3 K1 I0 .. K2 K0 .. .. .. ..",
            ".. .. .. .. .. I0 y5 y3 I0 K2 K0 .. .. .. .. ..",
            ".. .. .. .. .. I0 y4 y3 I0 K2 K0 .. .. .. .. ..",
            ".. .. .. .. .. I0 y4 y2 I0 .. K2 K0 .. .. .. ..",
            ".. .. .. .. .. I0 y4 y2 I0 .. K2 K0 .. .. .. ..",
            ".. .. .. .. .. I0 y4 y2 I0 .. .. K2 K0 .. .. ..",
            ".. .. .. .. .. I0 K4 K2 I0 .. .. K2 K0 .. .. ..",
            ".. .. .. .. I0 K4 K3 K2 K1 I0 K2 K0 .. .. .. ..",
            ".. .. .. .. I0 y4 K2 y3 K1 I0 K2 K0 .. .. .. ..",
            ".. .. .. I0 y4 y3 I0 y3 I0 y3 y2 K0 .. .. .. ..",
            ".. .. .. I0 y4 I0 I0 y3 I0 I0 y2 K1 I0 .. .. ..",
            ".. .. I0 y4 y3 I0 I0 y2 I0 I0 y3 y2 K0 .. .. ..",
            ".. .. I0 y4 S4 S4 S5 y3 S4 S3 S2 y2 K1 I0 .. ..",
            ".. I0 y4 y3 I0 .. I0 y3 I0 .. I0 y3 y2 K0 .. ..",
            ".. I0 y4 I0 .. .. I0 y2 I0 .. .. I0 y2 K1 I0 ..",
            "I0 y4 y3 I0 .. .. I0 y2 I0 .. K2 K0 I0 y2 I0 ..",
            "I0 K4 K2 I0 .. .. I0 K3 I0 K2 K0 .. I0 K3 K1 I0",
            "I0 K2 K1 I0 .. .. I0 K2 I0 K2 K1 K2 K0 K2 K1 I0",
            ".. K0 K0 K0 .. .. I0 K1 I0 .. K0 K2 K3 K2 K0 ..",
            ".. .. .. .. .. .. K0 K0 K0 .. .. K0 K0 K0 .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ],
    ),
}


def build_all() -> None:
    tmap = load_token_map(PALETTE_PATH)
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    expected_ids = [item["id"] for item in spec["items"]]
    if sorted(SPRITES.keys()) != sorted(expected_ids):
        raise ValueError(f"Sprite IDs mismatch: {sorted(SPRITES.keys())} vs {sorted(expected_ids)}")

    for item in spec["items"]:
        sid = item["id"]
        exp_w = item["w"] * 16
        exp_h = item["h"] * 16
        w, h, rows = SPRITES[sid]
        if (w, h) != (exp_w, exp_h):
            raise ValueError(f"{sid}: declared {(w, h)} != spec {(exp_w, exp_h)}")
        if len(rows) != h:
            raise ValueError(f"{sid}: len(rows)={len(rows)} != {h}")

        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        px = img.load()
        for y, row in enumerate(rows):
            toks = row.split()
            if len(toks) != w:
                raise ValueError(f"{sid} row {y}: got {len(toks)} tokens, expected {w}: {row!r}")
            for x, tok in enumerate(toks):
                if tok not in tmap:
                    raise KeyError(f"{sid} ({x},{y}): unknown palette token {tok!r}")
                px[x, y] = tmap[tok]

        out_path = OUT_DIR / f"{sid}.png"
        img.save(out_path)
        print(f"Wrote {out_path.relative_to(ROOT)} ({w}x{h})")


if __name__ == "__main__":
    build_all()
