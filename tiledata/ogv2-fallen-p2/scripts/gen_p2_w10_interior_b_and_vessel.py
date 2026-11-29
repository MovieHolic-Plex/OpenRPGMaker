#!/usr/bin/env python3
"""1-Pass Carbon Medium generator for Fallen Star (P2-W10): interior props B & hero vessel.

Renders 4 1x RGBA PNG sprites directly into ../pieces/ locked to fable-city.json:
  1. fs-p2-hi-old-doll.png           (16x16, 1x1 tile, bbox x=3..13, y=1..15)
  2. fs-p2-hi-cheese-wheels.png      (16x16, 1x1 tile, bbox x=1..15, y=3..15)
  3. fs-p2-hi-drip-puddle.png        (16x16, 1x1 tile, bbox x=1..15, y=4..14)
  4. fs-p2-ws-fallen-star-vessel.png (48x32, 3x2 tiles, bbox x=1..46, y=5..30)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = ROOT / "tiledata/ogv2-fallen-p2/pieces"


def hex_to_rgb(hex_str: str) -> tuple[int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def load_palette(path: Path) -> tuple[dict[str, list[str]], set[tuple[int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[str]] = data["ramps"]
    allowed: set[tuple[int, int, int]] = set()
    for colors in ramps.values():
        for c in colors:
            rgb = hex_to_rgb(c)
            assert rgb != (0, 0, 0), f"Pure black found in palette: {c}"
            allowed.add(rgb)
    return ramps, allowed


def build_tokens(ramps: dict[str, list[str]]) -> dict[str, tuple[int, int, int, int]]:
    tokens: dict[str, tuple[int, int, int, int]] = {"..": (0, 0, 0, 0)}
    prefix_map = {
        "k": "kuro",
        "i": "ink",
        "n": "navy",
        "s": "steel",
        "v": "kawara",
        "q": "coolwhite",
        "w": "white",
        "t": "tile",
        "g": "glass",
        "e": "teal",
        "b": "blue",
        "y": "yellow",
        "o": "orange",
        "c": "cream",
        "r": "kinari",
        "p": "pink",
        "h": "cha",
        "d": "cedar",
        "u": "wood",
        "m": "darkwood",
    }
    for prefix, ramp_name in prefix_map.items():
        for idx, hex_color in enumerate(ramps[ramp_name]):
            r_val, g_val, b_val = hex_to_rgb(hex_color)
            tokens[f"{prefix}{idx}"] = (r_val, g_val, b_val, 255)
    return tokens


SPRITES: dict[str, dict[str, object]] = {
    # 1. Antique handmade cloth/porcelain doll seated upright in 3/4 view (16x16, x=3..13, y=1..15)
    "fs-p2-hi-old-doll.png": {
        "expected_size": (16, 16),
        "expected_bbox": (3, 1, 13, 15),
        "rows": [
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. h1 h4 h6 p3 h4 h1 .. .. .. .. ..",
            ".. .. .. .. h1 h5 h6 h5 p4 h4 h3 h1 .. .. .. ..",
            ".. .. .. h1 h4 h5 r5 h5 r4 h4 h3 h2 h1 .. .. ..",
            ".. .. .. h1 h5 h3 r5 r5 r5 r4 r3 h3 h1 .. .. ..",
            ".. .. .. h0 h3 r4 i0 r5 r4 i0 r3 h2 h0 .. .. ..",
            ".. .. .. .. h1 p4 r5 r4 r4 r3 p3 h0 .. .. .. ..",
            ".. .. .. .. p1 c5 w6 c5 c4 c3 p1 k1 .. .. .. ..",
            ".. .. .. p1 p4 p3 w6 c5 c4 p2 p3 p1 k1 .. .. ..",
            ".. .. .. r1 r4 p2 w5 c5 c4 p2 p1 r3 r0 .. .. ..",
            ".. .. .. p0 p3 p4 w6 w5 c5 c3 t3 p2 p1 k1 .. ..",
            ".. .. .. p0 p3 p2 c5 w5 c4 c2 t4 t2 p1 k0 .. ..",
            ".. .. .. p0 p2 p1 p2 c3 c2 p1 t2 p1 k1 k0 .. ..",
            ".. .. .. k1 u1 r5 r3 p1 p0 u1 r4 r2 u1 k0 .. ..",
            ".. .. .. .. u0 h4 h3 u1 k1 u0 h3 h2 u0 k0 .. ..",
            ".. .. .. .. .. k0 k0 k1 k0 k0 k0 k1 .. .. .. ..",
        ],
    },
    # 2. Pantry cluster of aged golden-amber wax cheese wheel + tilted cut wedge on board (16x16, x=1..15, y=3..15)
    "fs-p2-hi-cheese-wheels.png": {
        "expected_size": (16, 16),
        "expected_bbox": (1, 3, 15, 15),
        "rows": [
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. o1 o3 y4 o2 .. .. .. ..",
            ".. .. .. .. .. .. .. o1 y4 y5 o4 o3 o2 .. .. ..",
            ".. .. .. .. o1 o2 o1 c6 c6 c5 y5 o4 o2 o1 .. ..",
            ".. .. .. o1 y5 y5 y4 o2 c6 y2 c5 c5 o3 o1 .. ..",
            ".. .. o1 y5 y4 y4 y3 o4 o1 c6 c5 c5 y2 o2 .. ..",
            ".. .. o1 y4 y5 y4 y3 o3 o1 c5 y2 c4 c4 o1 .. ..",
            ".. .. o1 o4 y4 y3 o4 o3 o1 c5 c4 c3 c2 d2 .. ..",
            ".. u2 o0 o4 o4 o3 o3 o2 o0 c3 c3 c2 u2 d4 u1 ..",
            ".. u1 d5 o0 o3 o3 o2 o1 o0 u2 d4 d5 d4 d3 u1 u0",
            ".. u0 d4 d5 o0 o1 o1 o0 u2 d5 d6 d5 d4 d3 u2 u0",
            ".. m0 u3 d4 d5 d5 d4 d4 d5 d4 d3 u4 u3 u2 m1 m0",
            ".. .. m0 u1 u2 u2 u3 u2 u2 u1 u1 m1 m0 k0 .. ..",
            ".. .. .. .. k0 k0 m0 m0 m0 m0 k0 k0 .. .. .. ..",
        ],
    },
    # 3. Crisp flat 3/4 cellar ceiling-drip water puddle with concentric sky-blue ripples (16x16, x=1..15, y=4..14)
    "fs-p2-hi-drip-puddle.png": {
        "expected_size": (16, 16),
        "expected_bbox": (1, 4, 15, 14),
        "rows": [
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
            ".. .. .. .. .. k2 t0 t1 t1 t0 k2 .. .. .. .. ..",
            ".. .. .. k2 t0 g2 g3 g4 g4 g3 g2 t0 k2 .. .. ..",
            ".. .. t0 g2 g4 g5 g3 g2 g2 g3 g5 g4 g2 t0 .. ..",
            ".. k2 g1 g4 g3 g2 g4 g5 g5 g4 g2 g3 g5 g2 k2 ..",
            ".. t0 g3 g5 g2 g5 g3 w6 g6 g5 g2 g3 g4 g3 t1 k2",
            ".. t0 g2 g4 g2 g5 g4 g6 g4 g5 g2 g4 g5 g3 t0 k1",
            ".. k2 t1 g3 g4 g3 g5 g5 g5 g3 g4 g3 g4 g2 t0 k1",
            ".. .. t0 g2 g4 g5 g4 g3 g4 g5 g4 g3 g2 t0 .. ..",
            ".. .. .. k1 t0 g2 g3 g4 g4 g3 g2 g1 t0 k1 .. ..",
            ".. .. .. .. k1 t0 g1 g2 g2 g1 t0 t0 k1 .. .. ..",
            ".. .. .. .. .. .. k1 k2 t0 t0 k2 k1 .. .. .. ..",
            ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ],
    },
    # 4. HERO GAME-TITLE PROP: Fallen Star Vessel (48x32, 3x2 tiles, x=1..46, y=5..30)
    "fs-p2-ws-fallen-star-vessel.png": {
        "expected_size": (48, 32),
        "expected_bbox": (1, 5, 46, 30),
        "rows": [
            # y=0..4
            " ".join([".."] * 48),
            " ".join([".."] * 48),
            " ".join([".."] * 48),
            " ".join([".."] * 48),
            " ".join([".."] * 48),
            # y=5 (x=11..19: sleek dorsal crown of forward capsule)
            ".. .. .. .. .. .. .. .. "
            ".. .. .. n0 v1 v2 v3 v3 "
            "v3 v2 v1 n0 .. .. .. .. "
            ".. .. .. .. .. .. .. .. "
            ".. .. .. .. .. .. .. .. "
            ".. .. .. .. .. .. .. ..",
            # y=6 (x=8..25: sunlit cool-ivory dorsal bevel + forward brass collar top at x=20..21)
            ".. .. .. .. .. .. .. .. "
            "n0 v1 v3 q2 q3 q4 q4 q3 "
            "q3 q2 v5 q2 y3 y2 v3 v2 "
            "v1 n0 .. .. .. .. .. .. "
            ".. .. .. .. .. .. .. .. "
            ".. .. .. .. .. .. .. ..",
            # y=7 (x=6..30: bright moonlight ridge highlight catching top-left light)
            ".. .. .. .. .. .. n0 v1 "
            "v3 q3 q5 w6 w6 q5 q5 q4 "
            "v4 q4 q4 q3 y4 y3 q3 q3 "
            "q2 v6 v5 v4 v3 v1 n0 .. "
            ".. .. .. .. .. .. .. .. "
            ".. .. .. .. .. .. .. ..",
            # y=8 (x=5..34: gleaming silver-ivory spine + brass collar specular glint)
            ".. .. .. .. .. n0 v2 q3 "
            "q4 q5 w6 w6 w6 q5 q4 q3 "
            "v4 q4 q5 q4 y5 y4 q4 q4 "
            "q3 q3 q2 v4 q2 v6 v5 v3 "
            "v2 v1 n0 .. .. .. .. .. "
            ".. .. .. .. .. .. .. ..",
            # y=9 (x=4..37: dorsal armor plates + aft brass engine collar at x=34..35)
            ".. .. .. .. n0 v2 q3 q5 "
            "q5 q4 q4 q3 q3 q2 q2 v6 "
            "v3 q3 q4 q3 y4 y3 q3 q4 "
            "q4 q3 q2 v4 q3 q2 v6 v5 "
            "v5 v4 y3 y2 v2 n0 .. .. "
            ".. .. .. .. .. .. .. ..",
            # y=10 (x=3..40: recess above cockpit + thruster upper shoulder cowling)
            ".. .. .. n0 v2 q3 q5 q4 "
            "q3 v5 v4 v4 v4 v4 v4 v5 "
            "v3 v6 q3 q2 y3 y2 v6 q3 "
            "q3 q2 v6 v3 v6 q2 v6 v5 "
            "v5 v4 y4 y3 s2 s3 s2 s1 "
            "k1 .. .. .. .. .. .. ..",
            # y=11 (x=2..42: cockpit upper bronze bezel x=9..15 + dark-iron cooling fin #1 ridge x=36..42)
            ".. .. n0 v2 q3 q5 q4 v6 "
            "v5 o2 y3 y4 y3 y2 o2 v5 "
            "v3 v5 v6 v5 y3 y2 v5 v6 "
            "v6 v5 v5 v3 v5 v6 v5 v5 "
            "v4 v3 y3 y2 s1 k4 s4 s3 "
            "s2 s1 k1 .. .. .. .. ..",
            # y=12 (x=2..44: cockpit recessed crystal top x=8..16 + cooling vent slot #1 x=36..44)
            ".. .. n0 v3 q4 q4 q3 y3 "
            "y3 g0 g1 e1 e1 g1 g0 y2 "
            "o2 v4 v6 v5 y3 y2 v5 v5 "
            "v5 v5 v4 v3 v4 v5 v5 v4 "
            "v4 v3 y3 o2 s1 k0 g0 b2 "
            "g0 k0 s2 s1 k1 .. .. ..",
            # y=13 (x=1..45: cockpit upper-left white-cyan reflection glint + cooling fin #2 ridge)
            ".. n0 v2 q3 q5 q4 v6 y4 "
            "g0 w6 w6 q5 e2 e2 e1 g1 "
            "g0 o2 v5 v4 y2 o3 v4 v4 "
            "v4 v4 v3 v2 v3 v4 v4 v3 "
            "v3 v2 y2 o2 s1 k4 s4 s4 "
            "k4 s3 s2 s2 s1 k1 .. ..",
            # y=14 (x=1..45: glowing cockpit + mid-hull star-conduit recessed bezel x=22..33 + cooling slot #2)
            ".. n0 v3 q4 q5 q3 v5 y3 "
            "g1 w6 g6 e4 e3 e2 e2 g2 "
            "g0 o2 v5 v4 y2 o2 n1 g0 "
            "g1 v2 g1 g1 v2 g1 g1 v2 "
            "g1 n1 y2 o2 s1 k0 g0 b3 "
            "b2 g0 k0 s2 s1 k1 .. ..",
            # y=15 (x=1..46: turquoise star-core cockpit + azure-cyan rune conduit w/ ribs + cooling fin #3)
            ".. n0 v3 q4 q4 q3 v5 y3 "
            "g1 g6 e4 e5 g6 e4 e3 g3 "
            "g1 o2 v4 v4 y2 o2 g1 b4 "
            "g5 v4 g5 b5 v4 g5 b4 v3 "
            "g4 g1 y2 o1 s1 k4 s4 k4 "
            "s3 s3 s2 s2 s1 k1 k0 ..",
            # y=16 (x=1..46: brightest star-core & rune-conduit core luminescence + cooling slot #3)
            ".. n0 v3 q3 q4 q3 v5 y2 "
            "g1 e3 e4 e5 e5 e4 e3 g3 "
            "g1 o1 v4 v3 o3 o2 g1 g6 "
            "w6 v5 e5 w6 v5 g6 e5 v4 "
            "g5 g1 o3 o1 s1 k0 g0 b3 "
            "b3 g2 k0 s2 s2 s1 k0 ..",
            # y=17 (x=1..46: cockpit lower curve + conduit lower glow + angled exhaust cowling upper rim)
            ".. n0 v2 q3 q4 q4 q2 o2 "
            "g0 g2 e3 e4 e4 e3 g3 g2 "
            "g0 o1 v4 v3 o2 y1 g0 b3 "
            "g4 v3 g4 b4 v3 g4 b3 v2 "
            "g3 g0 o2 y1 s1 s3 s4 k4 "
            "s3 s3 s2 s2 s1 k1 k0 ..",
            # y=18 (x=1..46: nose brass clasp + cockpit lower rim + conduit lit bevel lip + exhaust cavity top)
            ".. n0 v2 y3 y4 q4 q3 v5 "
            "o2 g0 g2 g3 e3 g3 g2 g0 "
            "y2 v4 v5 q2 y3 y2 v3 q3 "
            "q4 v5 q4 q3 v4 q3 q2 v3 "
            "v5 v3 y3 y2 s2 s2 k1 g0 "
            "b2 g3 g2 k0 s2 s1 k0 ..",
            # y=19 (x=2..46: cockpit lower bronze sill + chine highlight + blue-silver thruster exhaust glow)
            ".. .. n0 v2 y3 y4 y3 q3 "
            "v5 o1 y2 y3 y4 y3 y2 o1 "
            "v4 q3 q3 v6 y3 o3 q3 q2 "
            "v6 v6 v5 v3 v5 v5 v4 v4 "
            "v4 v3 o3 o2 s2 k1 g0 b4 "
            "g5 b5 g4 g1 s2 s1 k0 ..",
            # y=20 (x=2..45: sweeping warm bronze/brass chine belt + rear exhaust glow core)
            ".. .. n0 v2 v4 y2 y3 y4 "
            "y3 y2 o2 o2 o3 y2 y2 o2 "
            "o3 y3 y3 o3 o2 o1 v2 v4 "
            "v5 v4 v4 v1 v4 v4 v3 v3 "
            "v3 v2 o2 y1 s1 k0 g2 g5 "
            "b5 g4 b3 k0 s1 k0 .. ..",
            # y=21 (x=3..45: lower cheek bronze trim + segmented vertical silver-slate skirt w/ rivets)
            ".. .. .. n0 v2 v5 v4 v2 "
            "v1 y2 y3 y3 y3 y2 o2 v1 "
            "v4 q3 v5 v4 o2 y1 v4 q2 "
            "v4 v4 v3 v1 v4 q2 v3 v3 "
            "v3 v2 o1 y0 s1 k0 g1 b3 "
            "g3 b2 k0 s2 s1 k0 .. ..",
            # y=22 (x=3..44: sculpted lower armor plates w/ dark-navy seams & rivets + thruster lower lip)
            ".. .. .. n0 v2 q2 v5 v4 "
            "v1 v4 q2 v5 v4 v4 v3 v1 "
            "v4 v4 v4 v3 o2 y1 v4 v4 "
            "v3 v3 v3 v1 v3 v3 v3 v2 "
            "v2 v1 o1 y0 s1 k1 k0 g0 "
            "g1 g0 k1 s2 s1 .. .. ..",
            # y=23 (x=4..43: curved belly armor + brass belly straps + heavy iron thruster underside)
            ".. .. .. .. n0 v2 v4 v4 "
            "v1 v4 v4 v4 v4 v3 v3 v1 "
            "v3 v4 v3 v3 o1 y0 v3 v3 "
            "v3 v3 v2 v1 v3 v2 v2 v2 "
            "v2 v1 o0 k1 s1 s1 k1 s2 "
            "s2 s1 k1 k0 .. .. .. ..",
            # y=24 (x=5..42: lower hull curvature + thruster base contact)
            ".. .. .. .. .. n0 v2 v3 "
            "v1 v3 v4 v4 v3 v3 v2 v1 "
            "v3 v3 v3 v2 o1 k1 v2 v3 "
            "v2 v2 v2 v1 v2 v2 v2 v1 "
            "v1 k1 k1 k0 s1 s1 k1 k1 "
            "k0 n0 k0 .. .. .. .. ..",
            # y=25 (x=6..40: deep keel armor plates + aft grounded shadow transition)
            ".. .. .. .. .. .. n0 v2 "
            "v1 v3 v3 v3 v3 v2 v2 v1 "
            "v2 v3 v2 v2 o0 k1 v2 v2 "
            "v2 v2 v1 k1 v1 v2 v1 v1 "
            "v1 k1 k0 n0 k0 k0 n0 k0 "
            "k0 .. .. .. .. .. .. ..",
            # y=26 (x=7..38: forward/mid keel rim + aft forest-floor shadow)
            ".. .. .. .. .. .. .. n0 "
            "v1 v2 v3 v3 v2 v2 v1 k1 "
            "v2 v2 v2 v1 k1 k0 v1 v2 "
            "v1 v1 v1 k0 v1 v1 v1 k1 "
            "k1 n0 k0 k0 n0 k0 k1 .. "
            ".. .. .. .. .. .. .. ..",
            # y=27 (x=8..36: grounded dark shadow rim begins along keel)
            ".. .. .. .. .. .. .. .. "
            "n0 v1 v2 v2 v2 v1 v1 k1 "
            "v1 v2 v1 v1 k0 n0 v1 v1 "
            "v1 k1 k1 n0 k1 k1 n0 k0 "
            "k0 k0 n0 k1 k1 .. .. .. "
            ".. .. .. .. .. .. .. ..",
            # y=28 (x=9..33: heavy grounded contact shadow under mid/forward hull)
            ".. .. .. .. .. .. .. .. "
            ".. n0 v1 v1 v1 v1 k1 n0 "
            "k1 v1 k1 k1 n0 k0 k1 k1 "
            "n0 k0 k0 n0 k0 k0 k1 k1 "
            "k1 k0 .. .. .. .. .. .. "
            ".. .. .. .. .. .. .. ..",
            # y=29 (x=11..29: grounded forest-clearing shadow rim)
            ".. .. .. .. .. .. .. .. "
            ".. .. .. k1 n0 k0 k0 k0 "
            "n0 k0 k0 n0 k0 k0 n0 k0 "
            "k0 k1 k1 k1 k0 k1 .. .. "
            ".. .. .. .. .. .. .. .. "
            ".. .. .. .. .. .. .. ..",
            # y=30 (x=14..24: deepest grounded contact shadow rim under capsule nose)
            ".. .. .. .. .. .. .. .. "
            ".. .. .. .. .. .. k1 k1 "
            "k0 k0 n0 k0 k0 k0 k1 k1 "
            "k1 .. .. .. .. .. .. .. "
            ".. .. .. .. .. .. .. .. "
            ".. .. .. .. .. .. .. ..",
            # y=31
            " ".join([".."] * 48),
        ],
    },
}


def render_sprite(
    rows: list[str],
    expected_size: tuple[int, int],
    tokens: dict[str, tuple[int, int, int, int]],
) -> Image.Image:
    exp_w, exp_h = expected_size
    if len(rows) != exp_h:
        raise ValueError(f"Expected {exp_h} rows, got {len(rows)}")
    img = Image.new("RGBA", (exp_w, exp_h), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(rows):
        cells = row.split()
        if len(cells) != exp_w:
            raise ValueError(f"Row {y} has {len(cells)} tokens, expected {exp_w}")
        for x, tok in enumerate(cells):
            if tok not in tokens:
                raise KeyError(f"Unknown token '{tok}' at ({x}, {y})")
            px[x, y] = tokens[tok]
    return img


def verify_png(path: Path, allowed_rgb: set[tuple[int, int, int]]) -> dict[str, object]:
    with Image.open(path) as im:
        mode = im.mode
        w, h = im.size
        rgba = im.convert("RGBA")
        px = rgba.load()

        palette_violations = 0
        alpha_violations = 0
        pure_black = 0
        opaque_pixels = 0
        floating_1px = 0
        unique_colors: set[tuple[int, int, int]] = set()
        min_x, min_y = w, h
        max_x, max_y = -1, -1

        for y in range(h):
            for x in range(w):
                r, g, b, a = px[x, y]
                if a not in (0, 255):
                    alpha_violations += 1
                if a > 0:
                    opaque_pixels += 1
                    unique_colors.add((r, g, b))
                    min_x = min(min_x, x)
                    min_y = min(min_y, y)
                    max_x = max(max_x, x)
                    max_y = max(max_y, y)
                    if (r, g, b) == (0, 0, 0):
                        pure_black += 1
                    if (r, g, b) not in allowed_rgb:
                        palette_violations += 1
                    has_neighbor = False
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] > 0:
                            has_neighbor = True
                            break
                    if not has_neighbor:
                        floating_1px += 1

    return {
        "name": path.name,
        "path": str(path),
        "size": (w, h),
        "mode": mode,
        "bbox": (min_x, min_y, max_x, max_y),
        "opaque": opaque_pixels,
        "colors": len(unique_colors),
        "pv": palette_violations,
        "av": alpha_violations,
        "pb": pure_black,
        "floating_1px": floating_1px,
    }


def main() -> None:
    ramps, allowed_rgb = load_palette(PALETTE_PATH)
    tokens = build_tokens(ramps)
    import shutil
    import tempfile

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    header = (
        f"{'Sprite':<34} | {'Size':<7} | {'BBox (x0..x1, y0..y1)':<22} | "
        f"{'Opaque':>6} | {'Cols':>4} | {'pv':>2} | {'av':>2} | {'pb':>2} | {'flt':>3}"
    )
    print(header)
    print("-" * len(header))

    all_ok = True
    staged: list[tuple[Path, Path]] = []
    with tempfile.TemporaryDirectory(dir=OUT_DIR) as tmp_dir:
        tmp_root = Path(tmp_dir)
        for filename, spec in SPRITES.items():
            expected_size = spec["expected_size"]  # type: ignore[assignment]
            expected_bbox = spec["expected_bbox"]  # type: ignore[assignment]
            rows = spec["rows"]  # type: ignore[assignment]

            img = render_sprite(rows, expected_size, tokens)
            tmp_path = tmp_root / filename
            img.save(tmp_path, format="PNG")
            st = verify_png(tmp_path, allowed_rgb)

            bx0, by0, bx1, by1 = st["bbox"]  # type: ignore[misc]
            w, h = st["size"]  # type: ignore[misc]
            bbox_str = f"x={bx0}..{bx1}, y={by0}..{by1}"
            print(
                f"{st['name']:<34} | {f'{w}x{h}':<7} | {bbox_str:<22} | "
                f"{st['opaque']:>6} | {st['colors']:>4} | {st['pv']:>2} | "
                f"{st['av']:>2} | {st['pb']:>2} | {st['floating_1px']:>3}"
            )

            if (
                st["size"] != expected_size
                or st["bbox"] != expected_bbox
                or st["mode"] != "RGBA"
                or st["pv"] != 0
                or st["av"] != 0
                or st["pb"] != 0
                or st["floating_1px"] != 0
            ):
                all_ok = False
                print(f"  [FAIL] expected size={expected_size}, expected bbox={expected_bbox}, got {st}")
            else:
                staged.append((tmp_path, OUT_DIR / filename))

        if not all_ok:
            raise SystemExit("Verification failed! Existing pieces were left untouched.")
        for src_p, dst_p in staged:
            shutil.move(str(src_p), str(dst_p))
    print("-" * len(header))
    print("ALL 4 P2-W10 SPRITES PASSED 1-PASS GATE (pv=0, av=0, pb=0, floating_1px=0).")


if __name__ == "__main__":
    main()
