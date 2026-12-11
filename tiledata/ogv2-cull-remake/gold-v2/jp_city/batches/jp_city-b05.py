#!/usr/bin/env python3
"""Bespoke pixel-level generator for gold-v2 batch jp_city-b05 (10 items).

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
OUT_DIR = Path(__file__).resolve().parent / "jp_city-b05_out"


def load_token_map(palette_path: Path) -> dict[str, tuple[int, int, int, int]]:
    data = json.loads(palette_path.read_text(encoding="utf-8"))
    ramps: dict[str, list[str]] = data["ramps"]

    prefixes = {
        "I": "ink",
        "K": "kuro",
        "S": "steel",
        "W": "white",
        "Q": "coolwhite",
        "M": "cream",
        "N": "kinari",
        "G": "glass",
        "D": "cedar",
        "O": "wood",
        "d": "darkwood",
        "F": "floorwood",
        "c": "cha",
        "R": "brick",
        "r": "red",
        "o": "orange",
        "y": "yellow",
        "g": "green",
        "b": "blue",
        "n": "navy",
        "p": "pink",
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
    # 1. jp-in-desk-chair-n (16x16, study swivel chair facing North:
    #    3px plump blue seat cushion jutting North + armrests + contoured rear shell & black spine bar in foreground + 5-star caster base)
    "jp-in-desk-chair-n": (
        16,
        16,
        [
            ".. .. .. I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 .. .. ..",
            ".. .. I0 b5 b5 b5 b4 b4 b4 b3 b3 n4 I0 .. .. ..",
            ".. .. I0 b5 b4 b4 b4 b3 b3 b3 n3 n3 I0 .. .. ..",
            ".. I0 K3 b4 n2 K2 K2 K2 K2 K1 K1 n2 K2 I0 .. ..",
            ".. I0 S5 b4 I0 S6 S6 S5 S5 S4 S3 I0 n2 S3 I0 ..",
            ".. I0 K3 b3 I0 Q3 Q2 K4 K5 Q2 S3 I0 n2 K2 I0 ..",
            ".. .. I0 n3 I0 Q2 S4 K2 K1 S3 S2 I0 n1 I0 .. ..",
            ".. .. I0 n2 I0 S4 S3 K2 K1 S2 K3 I0 K1 I0 .. ..",
            ".. .. .. I0 I0 S3 K4 K2 K1 K3 K2 I0 I0 .. .. ..",
            ".. .. .. .. I0 I0 K3 K2 K1 K2 I0 I0 .. .. .. ..",
            ".. .. .. .. .. .. I0 K2 K1 I0 .. .. .. .. .. ..",
            ".. .. .. .. .. .. I0 S5 S3 I0 .. .. .. .. .. ..",
            ".. .. .. I0 K4 K5 S5 S4 S3 K4 K3 K2 I0 .. .. ..",
            ".. .. I0 K2 S4 I0 I0 S4 K2 I0 I0 K3 K1 I0 .. ..",
            ".. .. I0 K0 I0 .. I0 K1 K0 I0 .. I0 K0 I0 .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ],
    ),
    # 2. jp-in-desk-chair-w (16x16, study swivel chair facing West:
    #    3/4 view with tall curved East backrest + unobstructed 4px plump blue seat cushion top + sleek armrest loop + star caster base)
    "jp-in-desk-chair-w": (
        16,
        16,
        [
            ".. .. .. .. .. .. .. .. .. I0 I0 I0 I0 .. .. ..",
            ".. .. .. .. .. .. .. .. I0 b5 b4 S6 S4 I0 .. ..",
            ".. .. .. .. .. .. .. .. I0 b5 b4 S5 K3 I0 .. ..",
            ".. .. .. .. I0 K4 K4 K3 I0 b4 b3 S4 K2 I0 .. ..",
            ".. .. .. I0 b5 b5 b5 b4 b4 b3 n3 S3 K2 I0 .. ..",
            ".. .. I0 b5 b5 b4 b4 b4 b3 b3 n3 K2 K1 I0 .. ..",
            ".. .. I0 b4 b4 b3 S5 S5 S4 K3 n3 K2 I0 .. .. ..",
            ".. .. I0 b3 b3 n3 K2 b3 K2 n3 n2 K1 I0 .. .. ..",
            ".. .. I0 n2 n2 n2 n2 n1 n1 K2 K1 I0 .. .. .. ..",
            ".. .. .. I0 I0 I0 K2 K1 K1 I0 I0 .. .. .. .. ..",
            ".. .. .. .. .. .. I0 S5 S3 I0 .. .. .. .. .. ..",
            ".. .. .. .. .. .. I0 S5 S2 I0 .. .. .. .. .. ..",
            ".. .. .. I0 K5 S4 S5 S4 S3 K4 K3 K2 I0 .. .. ..",
            ".. .. I0 K2 K1 I0 I0 S3 K1 I0 I0 K2 K1 I0 .. ..",
            ".. .. I0 K0 I0 .. I0 K1 K0 I0 .. I0 K0 I0 .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ],
    ),
    # 3. jp-in-fd-cake-case (16x32, Kissaten glass cake showcase on wooden counter:
    #    brass-cornered 5px cedar top lid, upper shelf strawberry shortcake & chocolate gateau,
    #    lower shelf whole berry cream cake & caramel custard pudding)
    "jp-in-fd-cake-case": (
        16,
        32,
        [
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 ..",
            ".. I0 y5 D6 D5 D5 D5 D4 D5 D4 D4 D3 D3 y3 I0 ..",
            ".. I0 D6 D5 D5 D4 D3 D4 D4 D3 D3 D2 D2 O3 I0 ..",
            ".. I0 D5 D5 D4 D4 D4 D3 D3 D3 D2 O4 O3 O2 I0 ..",
            ".. I0 D5 D4 D4 D3 D3 D3 D2 O4 O3 O3 O2 O2 I0 ..",
            ".. I0 y5 D6 D6 D5 D5 D5 D4 D4 D3 D3 D2 y3 I0 ..",
            ".. I0 O1 O1 O1 O1 O1 O1 O1 O1 O1 O1 O1 O1 I0 ..",
            ".. I0 S5 G6 G5 G2 G1 G1 G1 G1 G2 G1 G1 S3 I0 ..",
            ".. I0 S5 G5 W6 r4 r3 G1 G1 O2 c3 y5 G1 S3 I0 ..",
            ".. I0 S4 W6 W6 W5 M5 W4 G1 c2 O1 c3 c2 S2 I0 ..",
            ".. I0 S4 G3 W6 r3 W5 M4 G1 O2 c4 O1 d2 S2 I0 ..",
            ".. I0 S4 Q5 Q5 Q4 Q4 Q3 S5 Q4 Q3 Q3 S4 S2 I0 ..",
            ".. I0 S5 G4 G5 G2 G1 G1 G1 G1 G1 G1 G1 S3 I0 ..",
            ".. I0 S4 G3 r4 W6 r3 W5 r4 G1 O1 c1 G1 S3 I0 ..",
            ".. I0 S4 G2 W6 W6 W5 W5 W4 G1 y5 y4 y3 S2 I0 ..",
            ".. I0 S3 G1 M5 W5 M4 W4 M3 G1 y5 y4 o3 S2 I0 ..",
            ".. I0 S3 Q4 S5 S5 S4 S4 G2 Q5 Q4 Q3 S3 S2 I0 ..",
            ".. I0 S5 S5 S4 S4 S4 S3 S3 S3 S2 S2 S2 S1 I0 ..",
            ".. I0 K2 g4 K1 S2 K1 S2 K1 S2 K1 G4 G3 K1 I0 ..",
            ".. I0 D6 D6 D5 D5 D5 D4 D4 D4 D3 D3 O4 O3 I0 ..",
            ".. I0 O1 O1 O2 O2 O2 O1 O1 O1 O1 O1 O1 O0 I0 ..",
            ".. I0 D4 O4 I0 D4 D3 O4 O4 I0 O4 O3 O2 O1 I0 ..",
            ".. I0 D4 O3 I0 D3 O4 O4 O3 I0 O3 O3 O2 O1 I0 ..",
            ".. I0 D3 O3 I0 O4 O4 O3 O2 I0 O3 O2 O2 O1 I0 ..",
            ".. I0 O4 O3 I0 O4 O3 O2 O2 I0 O2 O2 O1 O1 I0 ..",
            ".. I0 O3 O2 O2 O2 O2 O1 O1 O1 O1 O1 O1 O0 I0 ..",
            ".. I0 K1 K1 K1 K0 K0 K0 K0 K0 K0 K0 K0 I0 I0 ..",
            ".. .. I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ],
    ),
    # 4. jp-in-fd-chair-e (16x32, restaurant wooden chair facing East:
    #    3/4 view with stepped North-to-South slatted West backrest, 5px cedar-framed russet seat top, and 4 clearly separated legs)
    "jp-in-fd-chair-e": (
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
            ".. .. .. I0 I0 I0 .. .. .. .. .. .. .. .. .. ..",
            ".. .. I0 D6 D5 O4 I0 .. .. .. .. .. .. .. .. ..",
            ".. I0 D6 D5 O3 D4 I0 .. .. .. .. .. .. .. .. ..",
            ".. I0 D6 D4 I0 D4 I0 .. .. .. .. .. .. .. .. ..",
            ".. I0 D5 D4 D5 D3 I0 .. .. .. .. .. .. .. .. ..",
            ".. I0 D5 D3 D4 O3 I0 .. .. .. .. .. .. .. .. ..",
            ".. I0 D4 O3 I0 O3 I0 .. .. .. .. .. .. .. .. ..",
            ".. I0 D4 O3 D4 O2 I0 I0 I0 I0 I0 I0 I0 I0 .. ..",
            ".. I0 D4 O3 I0 D6 D6 D5 D5 D5 D4 D4 D3 O3 I0 ..",
            ".. I0 D4 O3 D4 R5 R5 R4 R4 R4 R3 R3 D3 O3 I0 ..",
            ".. I0 D3 O3 D3 R5 R4 R4 R3 R3 R3 R2 D2 O2 I0 ..",
            ".. I0 D4 O2 D4 R4 R4 R3 R3 R2 R2 R1 D2 O2 I0 ..",
            ".. I0 D4 O2 D6 D6 D5 D5 D5 D4 D4 D3 D2 O2 I0 ..",
            ".. I0 D3 O2 O4 O4 O4 O3 O3 O3 O3 O2 O2 O1 I0 ..",
            ".. I0 D3 O2 O2 O1 O1 O1 O1 O1 O2 O1 I0 O1 I0 ..",
            ".. I0 D4 O2 I0 O2 I0 .. .. I0 D4 O2 I0 O1 I0 ..",
            ".. I0 D4 O2 I0 O2 O3 O3 O2 I0 D4 O2 I0 O1 I0 ..",
            ".. I0 D3 O2 I0 O1 I0 I0 I0 I0 D3 O2 I0 O0 I0 ..",
            ".. I0 D3 O2 O3 O3 O3 O2 O2 I0 D3 O2 I0 I0 .. ..",
            ".. I0 D3 O2 I0 I0 I0 I0 I0 I0 D3 O1 I0 .. .. ..",
            ".. I0 D3 O1 I0 .. .. .. .. I0 D2 O1 I0 .. .. ..",
            ".. I0 O2 O1 I0 .. .. .. .. I0 O2 O0 I0 .. .. ..",
            ".. .. I0 I0 .. .. .. .. .. .. I0 I0 .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ],
    ),
    # 5. jp-in-fd-chair-n (16x32, restaurant wooden chair facing North:
    #    full-width 10px foreground backrest stiles (cols 3..4 & 11..12) running continuously to y=29,
    #    2px top rail, wide 6px open back window (cols 5..10) showing continuous cedar-rimmed russet seat pad
    #    projecting North + subtle 1px outer seat edges + North legs grounded higher at y=25)
    "jp-in-fd-chair-n": (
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
            ".. .. .. I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 .. .. ..",
            ".. .. .. I0 D6 D6 D5 D5 D5 D4 D4 D3 I0 .. .. ..",
            ".. .. .. I0 D5 O4 O4 O3 O3 O3 O2 O2 I0 .. .. ..",
            ".. .. I0 I0 D4 O2 I0 I0 I0 I0 O3 O1 I0 I0 .. ..",
            ".. I0 D5 O2 D4 O2 D6 D6 D5 D5 O3 O1 O2 D3 I0 ..",
            ".. I0 D5 O2 D4 O2 R5 R5 R4 R3 O3 O1 O2 D2 I0 ..",
            ".. I0 D4 O2 D3 O2 R5 R4 R3 R2 O2 O1 O1 O3 I0 ..",
            ".. I0 D4 O1 D3 O2 R4 R3 R2 R1 O2 O1 O1 O2 I0 ..",
            ".. I0 O3 O1 D4 O2 D5 D5 D4 D3 O2 O1 O1 O2 I0 ..",
            ".. I0 O2 O1 D3 O2 O4 O3 O3 O2 O2 O1 O1 O1 I0 ..",
            ".. .. I0 O1 D3 O2 O2 O2 O2 O1 O2 O1 O0 I0 .. ..",
            ".. .. I0 O2 D3 O2 O1 O1 O1 O1 O2 O1 O1 I0 .. ..",
            ".. .. I0 O2 D4 O2 I0 .. .. I0 D3 O1 O1 I0 .. ..",
            ".. .. I0 O2 D4 O2 I0 .. .. I0 D3 O1 O1 I0 .. ..",
            ".. .. I0 O1 D3 O2 O3 O3 O2 O2 D3 O1 O0 I0 .. ..",
            ".. .. I0 O1 D3 O2 I0 I0 I0 I0 D2 O1 O0 I0 .. ..",
            ".. .. .. I0 D3 O2 I0 .. .. I0 D2 O1 I0 .. .. ..",
            ".. .. .. I0 D3 O1 I0 .. .. I0 O3 O1 I0 .. .. ..",
            ".. .. .. I0 D2 O1 I0 .. .. I0 O2 O1 I0 .. .. ..",
            ".. .. .. I0 O2 O1 I0 .. .. I0 O2 O0 I0 .. .. ..",
            ".. .. .. .. I0 I0 .. .. .. .. I0 I0 .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ],
    ),
    # 6. jp-in-fd-chair-w (16x32, restaurant wooden chair facing West:
    #    3/4 view with stepped North-to-South slatted East backrest catching top-left light,
    #    5px cedar-framed russet seat top, and 4 clearly separated grounded legs)
    "jp-in-fd-chair-w": (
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
            ".. .. .. .. .. .. .. .. .. .. I0 I0 I0 .. .. ..",
            ".. .. .. .. .. .. .. .. .. I0 D6 D5 D4 I0 .. ..",
            ".. .. .. .. .. .. .. .. .. I0 D5 D5 D4 O3 I0 ..",
            ".. .. .. .. .. .. .. .. .. I0 D4 I0 D4 O3 I0 ..",
            ".. .. .. .. .. .. .. .. .. I0 D5 D5 D4 O3 I0 ..",
            ".. .. .. .. .. .. .. .. .. I0 D4 D4 D3 O2 I0 ..",
            ".. .. .. .. .. .. .. .. .. I0 O3 I0 D4 O2 I0 ..",
            ".. .. I0 I0 I0 I0 I0 I0 I0 I0 O3 D3 D4 O2 I0 ..",
            ".. I0 D6 D6 D5 D5 D5 D4 D4 D4 D3 I0 D4 O2 I0 ..",
            ".. I0 D6 D5 R5 R5 R4 R4 R4 R3 R3 D3 D3 O2 I0 ..",
            ".. I0 D5 D4 R5 R4 R4 R3 R3 R3 R2 O4 D3 O2 I0 ..",
            ".. I0 D5 D4 R4 R4 R3 R3 R2 R2 R1 O3 D3 O2 I0 ..",
            ".. I0 D6 D6 D5 D5 D5 D4 D4 D3 D3 O3 D3 O1 I0 ..",
            ".. I0 O4 O4 O4 O3 O3 O3 O3 O2 O2 O2 D2 O1 I0 ..",
            ".. I0 O2 I0 D3 O2 O1 O1 O1 O1 O1 O1 O2 O1 I0 ..",
            ".. I0 O2 I0 D4 O2 I0 .. .. I0 O2 I0 D3 O1 I0 ..",
            ".. I0 O2 I0 D4 O2 I0 O3 O3 O2 O2 I0 D3 O1 I0 ..",
            ".. I0 O1 I0 D3 O2 I0 I0 I0 I0 O1 I0 D2 O1 I0 ..",
            ".. .. I0 I0 D3 O2 I0 O3 O3 O2 O2 O2 D2 O1 I0 ..",
            ".. .. .. I0 D3 O1 I0 I0 I0 I0 I0 I0 O3 O1 I0 ..",
            ".. .. .. I0 D2 O1 I0 .. .. .. .. I0 O2 O1 I0 ..",
            ".. .. .. I0 O2 O1 I0 .. .. .. .. I0 O2 O0 I0 ..",
            ".. .. .. .. I0 I0 .. .. .. .. .. .. I0 I0 .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ],
    ),
    # 7. jp-in-fd-coffee-machine (16x32, commercial stainless espresso machine on counter:
    #    stacked white cups on top warmer, 5px steel top face, crimson red stripe, round pressure gauge,
    #    group head & steam wand with clean brew clearance above two crema-topped espresso cups, Kissaten counter base)
    "jp-in-fd-coffee-machine": (
        16,
        32,
        [
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. I0 I0 I0 I0 .. .. .. .. .. .. .. .. ..",
            ".. .. .. I0 W6 W5 Q3 I0 .. I0 I0 I0 .. .. .. ..",
            ".. I0 I0 I0 W6 W4 Q2 I0 I0 W6 W5 Q3 I0 I0 I0 ..",
            ".. I0 S6 S5 W6 Q3 Q2 S5 S4 W6 Q3 Q2 S4 S3 I0 ..",
            ".. I0 S6 S5 S5 S4 S4 S4 S4 S3 S3 S3 S2 S2 I0 ..",
            ".. I0 S5 S5 S4 S4 S3 S4 S3 S3 S2 S2 S2 S1 I0 ..",
            ".. I0 W6 S6 S6 S5 S5 S5 S4 S4 S3 S3 S2 S1 I0 ..",
            ".. I0 r5 r4 r4 r4 r3 r3 r3 r2 r2 r2 r1 r0 I0 ..",
            ".. I0 r4 r3 r3 r3 r2 r2 r2 r1 r1 r1 r0 I0 I0 ..",
            ".. I0 S5 S4 I0 I0 S4 S4 K2 r4 g4 S3 S2 S1 I0 ..",
            ".. I0 S5 I0 W6 r3 I0 S3 K1 K2 K1 S3 S2 S1 I0 ..",
            ".. I0 S4 I0 Q4 W5 I0 K1 K2 S4 K2 K1 S2 S1 I0 ..",
            ".. I0 S4 S3 I0 I0 K0 K1 S4 K1 S4 K1 K0 S1 I0 ..",
            ".. I0 S4 K0 K1 K0 K0 c3 K0 K0 c3 S5 K0 S1 I0 ..",
            ".. I0 S4 K0 W6 c5 W4 K0 W6 c5 W4 S5 K0 S1 I0 ..",
            ".. I0 S3 K0 W6 W5 Q3 K0 W6 W5 Q3 K1 K0 S1 I0 ..",
            ".. I0 S3 K1 Q4 Q3 Q2 K1 Q4 Q3 Q2 K1 K0 S1 I0 ..",
            ".. I0 S5 S4 K1 S4 K1 S4 K1 S3 K1 S3 K1 S2 I0 ..",
            ".. I0 S5 S5 S4 S4 S3 S3 S3 S2 S2 S2 S1 S0 I0 ..",
            ".. I0 K1 K1 K1 K1 K1 K0 K0 K0 K0 K0 K0 I0 I0 ..",
            ".. I0 D6 D6 D5 D5 D5 D4 D4 D4 D3 D3 O4 O3 I0 ..",
            ".. I0 O1 O1 O2 O2 O2 O1 O1 O1 O1 O1 O1 O0 I0 ..",
            ".. I0 D4 O4 I0 D4 D3 O4 O4 I0 O4 O3 O2 O1 I0 ..",
            ".. I0 D4 O3 I0 D3 O4 O4 O3 I0 O3 O3 O2 O1 I0 ..",
            ".. I0 D3 O3 I0 O4 O4 O3 O2 I0 O3 O2 O2 O1 I0 ..",
            ".. I0 O4 O3 I0 O4 O3 O2 O2 I0 O2 O2 O1 O1 I0 ..",
            ".. I0 O3 O2 O2 O2 O2 O1 O1 O1 O1 O1 O1 O0 I0 ..",
            ".. I0 K1 K1 K1 K0 K0 K0 K0 K0 K0 K0 K0 I0 I0 ..",
            ".. .. I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ],
    ),
    # 8. jp-in-fd-neta-case (16x32, horizontally-tileable sushi counter glass neta case:
    #    seamless horizontal hinoki slab & vertical wood slats across x=0..15,
    #    5px sloped glass top plane, ruby tuna / white tai / coral-striped ebi on bamboo sasa leaves)
    "jp-in-fd-neta-case": (
        16,
        32,
        [
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            "I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0",
            "D5 M5 M5 D6 D5 D5 M4 D5 D5 D4 D4 D5 D4 D4 D5 D5",
            "S4 G6 G5 G5 G4 G4 G4 G5 G6 G4 G4 G3 G3 G4 G3 S3",
            "S4 G5 W6 G5 G4 G4 G3 G4 G5 W6 G3 G3 G2 G3 G3 S3",
            "S4 G4 G5 W6 G4 G3 G3 G3 G4 G4 G3 G2 G2 G2 G3 S3",
            "S5 S6 S6 S5 S5 S5 S5 S4 S4 S4 S4 S4 S4 S4 S5 S4",
            "S3 G2 G1 G1 G1 G1 G1 G1 G1 G1 G1 G1 G0 G1 G1 S2",
            "S3 r4 r5 r3 r2 G1 W6 W6 N4 p3 G1 o5 W6 o4 r3 S2",
            "S3 r3 r4 r3 r1 G1 W5 W6 W5 N3 G1 W6 o4 W5 o3 S2",
            "S2 r2 r3 r2 r0 G2 Q4 W5 N3 N2 G1 o4 r3 o3 r2 S2",
            "S2 g3 g4 g3 g2 g3 g4 g3 g2 g3 g2 g3 g4 g2 g2 S2",
            "K2 S4 S4 S3 S3 S3 S3 S2 S2 S2 S2 S2 S2 S3 S3 K2",
            "M5 M6 M5 M5 M5 M4 M5 M4 M4 D6 D5 D5 D5 D6 M5 M5",
            "M4 M5 M4 M5 M4 D6 D5 D5 D5 D4 D5 D4 D4 D5 M4 M4",
            "D4 D5 D4 D4 D4 D3 D4 D3 D3 D3 D3 D3 D3 D4 D4 D4",
            "O1 O1 O1 O1 O1 O1 O1 O1 O1 O1 O1 O1 O1 O1 O1 O1",
            "D5 D4 D3 O3 D5 D4 D3 O3 D4 D4 D3 O3 D4 D4 D3 O3",
            "D5 D4 D3 O3 D4 D4 D3 O3 D4 D3 D3 O3 D4 D4 D3 O3",
            "D4 D4 D3 O3 D4 D3 D3 O2 D4 D3 D2 O2 D4 D3 D3 O3",
            "D4 D3 D3 O2 D4 D3 D2 O2 D3 D3 D2 O2 D4 D3 D2 O2",
            "D4 D3 D2 O2 D3 D3 D2 O2 D3 D2 D2 O1 D3 D3 D2 O2",
            "D3 D2 D2 O2 D3 D2 O3 O1 D2 D2 O3 O1 D3 D2 D2 O2",
            "O3 O2 O2 O1 O3 O2 O2 O1 O2 O2 O1 O1 O3 O2 O2 O1",
            "K1 K1 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K0 K1 K1",
            "I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ],
    ),
    # 9. jp-in-fd-noodle-boiler (16x32, commercial stainless ramen noodle boiler:
    #    delicate organic steam wisps, 7px deep stainless top deck, two boiling round tebo baskets with froth & yellow noodles,
    #    two warm wooden strainer handles jutting cleanly over front lip, brushed steel tank, flame window & dial knobs, sturdy legs)
    "jp-in-fd-noodle-boiler": (
        16,
        32,
        [
            ".. .. .. .. .. W6 .. .. .. .. .. Q5 .. .. .. ..",
            ".. .. .. .. Q5 W6 .. .. .. .. W6 Q4 .. .. .. ..",
            ".. .. .. .. .. Q4 .. .. .. .. Q4 .. .. .. .. ..",
            ".. .. .. .. W6 .. .. .. .. W6 .. .. .. .. .. ..",
            ".. .. I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 .. ..",
            ".. I0 S6 S6 S5 S5 S5 S4 S4 S4 S4 S3 S3 S2 I0 ..",
            ".. I0 S6 S5 K2 K1 K1 K2 S4 K2 K1 K1 K2 S2 I0 ..",
            ".. I0 S5 K2 W6 y5 W6 y4 K2 W6 Q5 y5 W6 K2 I0 ..",
            ".. I0 S5 K1 y4 W6 y5 Q4 K1 y5 W6 y4 Q4 K1 I0 ..",
            ".. I0 S5 S4 K2 S5 S5 K2 S3 K2 S4 S4 K2 S2 I0 ..",
            ".. I0 S5 S5 S4 D6 D5 S4 S4 S3 D6 D5 S3 S1 I0 ..",
            ".. I0 W6 S6 S5 D6 O3 S4 S4 S3 D5 O3 S2 S1 I0 ..",
            ".. I0 S4 S4 I0 D5 O3 I0 S3 I0 D4 O2 I0 S1 I0 ..",
            ".. I0 S5 S4 I0 O3 O1 I0 S3 I0 O2 O1 I0 S0 I0 ..",
            ".. I0 S5 S4 S3 K1 K0 S3 b4 b3 K1 K0 S1 S0 I0 ..",
            ".. I0 S5 S4 S4 S3 S3 S3 S5 S3 S2 S2 S1 S0 I0 ..",
            ".. I0 S4 S4 S3 S3 S3 S3 S2 S2 S2 S1 S1 S0 I0 ..",
            ".. I0 S4 S4 S3 S3 S2 S2 S2 S2 S1 S1 S0 K0 I0 ..",
            ".. I0 S5 S5 S4 S4 S3 S3 S3 S2 S2 S2 S1 S0 I0 ..",
            ".. I0 K2 K1 K1 K1 K1 K1 K1 K1 K1 K0 K0 K0 I0 ..",
            ".. I0 K2 S5 r4 K1 I0 o5 y5 o4 I0 S4 r3 K0 I0 ..",
            ".. I0 K2 K2 K1 K1 I0 r3 o4 r2 I0 K2 K1 K0 I0 ..",
            ".. I0 S4 S4 S3 S3 S3 S2 S2 S2 S2 S1 S1 K0 I0 ..",
            ".. I0 K1 K1 I0 I0 I0 I0 I0 I0 I0 I0 K1 K0 I0 ..",
            ".. I0 S5 S3 I0 .. .. .. .. .. .. I0 S3 K1 I0 ..",
            ".. I0 S5 S2 I0 .. .. .. .. .. .. I0 S3 K1 I0 ..",
            ".. I0 S4 S2 I0 I0 I0 I0 I0 I0 I0 I0 S2 K1 I0 ..",
            ".. I0 S4 S2 S3 S3 S2 S2 S2 S1 S1 S1 S2 K0 I0 ..",
            ".. I0 S4 S1 I0 .. .. .. .. .. .. I0 S2 K0 I0 ..",
            ".. I0 K1 K0 I0 .. .. .. .. .. .. I0 K1 K0 I0 ..",
            ".. .. I0 I0 .. .. .. .. .. .. .. .. I0 I0 .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ],
    ),
    # 10. jp-in-fd-siphon (16x32, dual Kissaten siphon coffee brewers on wooden counter:
    #     coaxially symmetric 5px-wide upper & lower glass flasks (cols 2..6 & 9..13) around central iron/brass stand (cols 7..8);
    #     Left siphon: brewed coffee UP in hopper + glowing alcohol lamp flame;
    #     Right siphon: clear upper hopper + dark coffee DOWN in lower round globe)
    "jp-in-fd-siphon": (
        16,
        32,
        [
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. I0 I0 I0 .. .. .. .. I0 I0 I0 .. .. ..",
            ".. .. I0 D6 M5 c5 I0 .. .. I0 G6 G5 G4 I0 .. ..",
            ".. .. I0 W6 c4 c2 I0 .. .. I0 W6 G5 G3 I0 .. ..",
            ".. .. I0 c4 O1 d2 I0 .. .. I0 G5 G4 G2 I0 .. ..",
            ".. .. I0 c3 O1 d1 I0 I0 I0 I0 G4 O2 d2 I0 .. ..",
            ".. .. .. I0 O1 I0 K3 K2 K1 I0 O2 d1 I0 .. .. ..",
            ".. .. .. I0 y4 y3 y3 K2 K1 y3 y3 y2 I0 .. .. ..",
            ".. .. I0 I0 G5 G4 I0 K2 K1 I0 c5 c3 I0 I0 .. ..",
            ".. .. I0 W6 G5 G3 I0 K2 K1 I0 W6 O1 d2 I0 .. ..",
            ".. .. I0 G5 G4 G2 I0 K2 K1 I0 c4 O1 d1 I0 .. ..",
            ".. .. I0 I0 G3 G2 I0 K2 K1 I0 O1 d1 I0 I0 .. ..",
            ".. .. .. I0 I0 I0 .. K2 K1 .. I0 I0 I0 .. .. ..",
            ".. .. .. .. y5 .. .. K2 K1 .. .. .. .. .. .. ..",
            ".. .. .. I0 W6 o5 I0 K2 K1 I0 y4 y2 I0 .. .. ..",
            ".. .. .. I0 y4 S4 y3 K2 K1 S4 S3 S1 I0 .. .. ..",
            ".. I0 I0 I0 O3 O2 O2 K1 K0 O2 O2 O1 I0 I0 I0 ..",
            ".. I0 D6 D5 D5 D4 D4 D4 D3 D4 D3 D3 D2 O3 I0 ..",
            ".. I0 D6 D5 D4 D4 D3 D3 D3 D3 D2 D2 O4 O3 I0 ..",
            ".. I0 D5 D4 D4 D3 D3 D2 O4 O4 O3 O3 O2 O2 I0 ..",
            ".. I0 D6 D6 D5 D5 D5 D4 D4 D4 D3 D3 O4 O3 I0 ..",
            ".. I0 O1 O1 O2 O2 O2 O1 O1 O1 O1 O1 O1 O0 I0 ..",
            ".. I0 D4 O4 I0 D4 D3 O4 O4 I0 O4 O3 O2 O1 I0 ..",
            ".. I0 D4 O3 I0 D3 O4 O4 O3 I0 O3 O3 O2 O1 I0 ..",
            ".. I0 D3 O3 I0 O4 O4 O3 O2 I0 O3 O2 O2 O1 I0 ..",
            ".. I0 O4 O3 I0 O4 O3 O2 O2 I0 O2 O2 O1 O1 I0 ..",
            ".. I0 O3 O3 I0 O3 O3 O2 O1 I0 O2 O1 O1 O0 I0 ..",
            ".. I0 O3 O2 O2 O2 O2 O1 O1 O1 O1 O1 O1 O0 I0 ..",
            ".. I0 K1 K1 K1 K0 K0 K0 K0 K0 K0 K0 K0 I0 I0 ..",
            ".. .. I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 I0 .. ..",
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
