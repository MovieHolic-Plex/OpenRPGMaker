#!/usr/bin/env python3
"""
object-gen-v2 Carbon Medium 1-Pass generator:
Fallen Star P1 Wave 5 — Snowy Harbor & Frontier Village Props (Frostford & Frost Road)

Generates 5 1x RGBA PNGs into tiledata/ogv2-fallen-p1/pieces/:
  1. fs-p1-snowfield-ice-hole.png   (32x16)
  2. fs-p1-snowfield-sled.png       (32x16)
  3. fs-p1-snowfield-stool.png      (16x32, y=0..15 transparent)
  4. fs-p1-snowfield-bollard.png    (16x16)
  5. fs-p1-snowfield-fishcrates.png (32x16)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parents[1] / "pieces"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def load_palette(path: Path) -> tuple[dict[str, list[str]], set[str]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[str]] = data["ramps"]
    allowed = {c.lower() for cols in ramps.values() for c in cols}
    return ramps, allowed


def build_tokens(ramps: dict[str, list[str]]) -> dict[str, tuple[int, int, int, int]]:
    tok: dict[str, tuple[int, int, int, int]] = {"..": (0, 0, 0, 0)}

    def bind(prefix: str, ramp_name: str) -> None:
        for idx, hx in enumerate(ramps[ramp_name]):
            tok[f"{prefix}{idx}"] = hex_to_rgba(hx)

    bind("i", "ink")        # i0..i2
    bind("k", "kuro")       # k0..k7
    bind("s", "steel")      # s0..s6
    bind("t", "tile")       # t0..t6
    bind("g", "glass")      # g0..g6
    bind("n", "navy")       # n0..n5
    bind("W", "white")      # W0..W6
    bind("C", "coolwhite")  # C0..C5
    bind("w", "wood")       # w0..w6
    bind("c", "cedar")      # c0..c6
    bind("d", "darkwood")   # d0..d5
    bind("r", "straw")      # r0..r5
    bind("m", "cream")      # m0..m6
    bind("K", "kinari")     # K0..K5
    bind("R", "red")        # R0..R5
    bind("Y", "yellow")     # Y0..Y5
    return tok


# ---------------------------------------------------------------------------
# 1. fs-p1-snowfield-ice-hole.png (32x16)
#    3/4 chipped frozen-lake fishing hole with vertical pale-cyan north ice wall,
#    deep navy/glass arctic water, slush flecks, ripple gleam, ice chunks,
#    and wooden jigging rod + red/white float bobber.
# ---------------------------------------------------------------------------
ICE_HOLE_GRID = [
    # 0  1  2  3  4  5  6  7  8  9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31
    ".. .. .. .. .. .. .. .. .. C1 C3 W6 W6 C5 C4 C3 C2 C1 .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 0
    ".. .. .. .. .. .. C1 C3 C5 W6 W6 W6 C5 W6 W6 C5 C4 C4 C3 C1 .. .. .. .. .. .. C1 g6 C0 .. .. ..",  # 1
    ".. .. .. .. C1 C4 W6 W6 g6 W6 g6 g6 W6 g6 g6 g6 W6 g6 C5 C4 C2 C1 .. .. .. C1 W6 g5 g4 t3 .. ..",  # 2
    ".. .. .. C1 C4 W6 g6 g6 g5 g6 g5 g4 g6 g5 g4 g5 g6 g5 g4 g5 g6 W6 C4 C1 .. t3 g4 C0 .. .. .. ..",  # 3
    ".. .. C1 C4 W6 g6 g5 g5 g4 g3 g4 g3 g5 g4 g3 g4 g5 g4 g3 g3 g4 g5 W6 C4 C1 .. .. .. .. .. .. ..",  # 4
    ".. C1 C4 W6 g5 g4 g3 g2 g1 g0 n0 g0 g0 n0 g1 g0 n0 g0 g1 g2 g3 g4 g5 C4 C2 C0 .. .. .. .. .. ..",  # 5
    ".. C1 C5 W6 g5 g3 g0 n0 n0 n1 g0 g5 g6 n0 n0 g0 n1 c6 c5 g1 g2 g3 g5 W6 C3 C1 .. .. .. .. .. ..",  # 6
    ".. C0 C4 W6 g4 g2 n0 n0 n1 g1 n0 g3 g1 n1 n0 n0 C3 n1 w4 c5 g2 g4 W6 C4 C2 C0 .. .. .. .. .. ..",  # 7
    ".. .. C2 C5 g5 g2 n1 g1 g3 g5 g6 g4 g2 n1 n1 g1 g5 n1 g1 w4 c4 w3 C4 C2 C0 .. .. .. .. .. .. ..",  # 8
    ".. C1 W6 C4 g5 g2 g1 n1 n1 g2 g2 n1 n2 n1 g3 R4 W6 g3 g2 g3 w1 c5 w3 C1 .. .. .. .. .. .. .. ..",  # 9
    "C1 W6 g5 C0 C5 g4 g2 n2 g2 g6 g4 n2 g2 n2 g2 R2 g3 g2 g3 g5 C5 s5 s2 c5 w3 w1 .. .. .. .. .. ..",  # 10
    "t3 g4 C0 .. C2 W6 g6 g3 g2 g2 n2 g2 g2 g2 g3 g2 g3 g4 g6 W6 C4 w1 s3 c5 c4 w3 w1 .. .. .. .. ..",  # 11
    ".. .. .. .. C1 C4 W6 W6 g6 W6 W6 C5 g6 W6 W6 C5 g6 W6 C5 C4 C2 C1 .. w1 w2 c4 w2 d0 .. .. .. ..",  # 12
    ".. .. .. .. .. C0 C2 C4 C5 C4 C4 C3 C4 C4 C3 C4 C3 C3 C2 C1 t3 .. .. .. .. k0 w1 d0 k0 .. .. ..",  # 13
    ".. .. .. .. .. .. .. C0 C1 C2 C2 C1 C1 C2 C1 C1 C0 .. .. .. .. .. C1 g6 C0 .. .. k0 k0 .. .. ..",  # 14
    ".. .. .. .. .. .. .. .. .. .. C1 g5 C0 .. .. .. .. .. .. .. .. .. .. C0 .. .. .. .. .. .. .. ..",  # 15
]


# ---------------------------------------------------------------------------
# 2. fs-p1-snowfield-sled.png (32x16)
#    3/4 wooden winter cargo sled facing left: dual upturned curved iron-shod
#    front runner horns, visible slatted oak deck, strapped fur-trimmed canvas
#    bundle + coiled hemp rope, steel under-deck struts with open gaps, iron shoe.
# ---------------------------------------------------------------------------
SLED_GRID = [
    # 0  1  2  3  4  5  6  7  8  9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. C1 W6 W6 C5 m5 m4 w1 .. .. .. .. .. .. .. .. .. ..",  # 0
    ".. .. .. .. s2 s4 .. .. .. .. .. .. .. w1 K5 W6 C5 m5 d1 m5 m4 d1 K4 w1 .. .. .. W6 C4 w1 .. ..",  # 1
    ".. .. .. s2 s5 w3 w1 w0 c5 c5 c4 c5 w1 K5 m6 m5 m4 m4 d1 m4 m3 d1 m3 K4 w1 c5 c4 c5 c4 d0 .. ..",  # 2
    ".. .. .. s1 w3 s3 w0 s4 c6 c5 r4 r5 r3 K4 m5 m4 m3 m3 Y4 m4 m3 Y3 m2 K3 d0 c5 c4 c5 s4 d0 .. ..",  # 3
    ".. .. .. .. s1 d1 w0 c5 w2 r4 r5 m6 r3 K3 m4 m3 m3 m2 d1 m3 m2 d1 m2 K2 d0 w2 w1 w2 c4 d0 .. ..",  # 4
    ".. s3 s5 .. .. s3 w0 c6 c5 r3 r4 r2 r4 w2 m3 m2 m2 m1 d0 m2 m1 d0 m1 w2 d0 c5 c5 c4 w3 d0 .. ..",  # 5
    "s2 s6 w4 s2 .. .. w0 w2 w1 r2 r3 r1 w1 c5 c5 c4 c4 c4 d1 c5 c4 d1 c4 c4 w3 w2 w1 w2 w3 d0 .. ..",  # 6
    "s1 s5 c4 w2 s3 .. w0 s5 c6 c6 c5 c5 c5 c5 c5 c5 c5 s4 d1 c5 c5 d1 s4 c4 c4 c4 c4 s4 w3 d0 .. ..",  # 7
    ".. s1 s5 w4 w1 .. w0 w3 w4 w4 w3 w3 w4 w3 w3 w4 w3 w3 d0 w3 w4 d0 w3 w3 w2 w3 w2 w2 d2 d0 .. ..",  # 8
    ".. .. s1 s5 c4 w3 d0 d1 d2 d1 d1 d2 d1 d1 d1 d2 d1 d1 d0 d1 d2 d0 d1 d1 d1 d1 d1 d2 d1 d0 .. ..",  # 9
    ".. .. .. s1 s5 w3 d0 s2 s4 .. .. .. .. s1 s4 s2 .. .. .. .. s1 s4 .. .. .. .. s1 s3 .. .. s3 ..",  # 10
    ".. .. .. .. s1 s5 w3 s1 s3 .. .. .. .. s1 s3 .. .. .. .. .. s1 s3 .. .. .. .. s1 s3 .. w3 s5 ..",  # 11
    ".. .. .. .. .. s1 s5 s4 c4 w4 w3 w4 w4 s4 w4 w4 w3 w4 w4 w3 s4 w4 w4 w3 w3 w3 s4 w3 w2 s5 s2 ..",  # 12
    ".. .. .. .. C1 W6 s0 s4 s6 s5 s5 s4 s5 s5 s4 s5 s5 s4 s4 s5 s4 s4 s4 s3 s4 s3 s3 s2 s1 s0 .. ..",  # 13
    ".. .. .. .. .. C2 C0 k0 k0 C0 k0 k0 k0 k0 C0 k0 k0 k0 k0 C0 k0 k0 k0 k0 C0 k0 k0 k0 k0 .. .. ..",  # 14
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 15
]


# ---------------------------------------------------------------------------
# 3. fs-p1-snowfield-stool.png (16x32)
#    CRITICAL: top tile y=0..15 is 100% transparent matching before footprint!
#    Lower tile y=17..31 holds a stout 3/4 round hewn oak tavern/dock stool
#    with snow dusting on upper-left seat, 4 splayed legs, and cross-rungs.
# ---------------------------------------------------------------------------
STOOL_GRID = [
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 0
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 1
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 2
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 3
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 4
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 5
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 6
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 7
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 8
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 9
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 10
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 11
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 12
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 13
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 14
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 15
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 16
    ".. .. .. .. C1 W6 W6 C5 w0 w0 w0 w0 .. .. .. ..",  # 17
    ".. .. .. C1 W6 W6 C5 C3 c6 c5 c4 w3 d0 .. .. ..",  # 18
    ".. .. C0 W6 C5 C3 c6 c6 c5 w4 c5 c4 w3 d0 .. ..",  # 19
    ".. .. w0 C3 c6 c5 c5 c4 w3 c5 c4 w4 w2 d0 .. ..",  # 20
    ".. .. w0 c4 c6 c6 c5 c5 c5 c4 w4 w3 d2 d0 .. ..",  # 21
    ".. .. w0 w3 w4 c4 c4 w4 w4 w3 w3 w2 d2 d0 .. ..",  # 22
    ".. .. .. w0 w2 w3 w3 w3 w2 w2 w2 d2 d0 .. .. ..",  # 23
    ".. .. .. w0 c4 d1 d2 .. .. d2 d0 w3 d0 .. .. ..",  # 24
    ".. .. w0 c5 w3 d1 d2 d2 d1 d1 d0 w4 w2 d0 .. ..",  # 25
    ".. .. w0 c5 w2 d1 d0 .. .. d2 d0 w4 w2 d0 .. ..",  # 26
    ".. .. w0 c5 c4 c5 c4 c4 w4 w3 w3 w4 w2 d0 .. ..",  # 27
    ".. .. w0 c4 w2 k0 .. .. .. .. k0 w3 w2 d0 .. ..",  # 28
    ".. w0 c5 w3 .. .. .. .. .. .. .. .. w3 w2 d0 ..",  # 29
    ".. w0 w3 d0 .. .. .. .. .. .. .. .. d2 d0 k0 ..",  # 30
    ".. .. k0 k0 .. .. .. .. .. .. .. .. .. k0 k0 ..",  # 31
]


# ---------------------------------------------------------------------------
# 4. fs-p1-snowfield-bollard.png (16x16)
#    Stout weathered dark timber/iron pier post (rounded 3/4 cap with snow drift
#    & iron ring, zero hat brim), wrapped tightly with 3 chunky twisted hemp
#    mooring rope coils and trailing whipped rope tail on ground.
# ---------------------------------------------------------------------------
BOLLARD_GRID = [
    ".. .. .. .. .. C1 W6 W6 C4 .. .. .. .. .. .. ..",  # 0
    ".. .. .. .. C1 W6 W6 C5 C3 s4 s2 .. .. .. .. ..",  # 1
    ".. .. .. .. C0 W6 C5 C3 s5 s4 s2 s0 .. .. .. ..",  # 2
    ".. .. .. .. s1 C3 s4 s3 s2 s1 s2 s0 .. .. .. ..",  # 3
    ".. .. .. .. d0 d4 d5 d3 d2 s5 s3 d0 .. .. .. ..",  # 4
    ".. .. .. w1 r4 d4 d5 d3 d2 s3 s1 r2 d0 .. .. ..",  # 5
    ".. .. .. w1 m6 m5 r4 r3 r4 r2 r1 w1 d0 .. .. ..",  # 6
    ".. .. .. w1 r3 m6 m5 r4 r3 r3 r2 r1 d0 .. .. ..",  # 7
    ".. .. .. w1 r2 r1 m6 m5 r4 r3 r2 w2 d0 .. .. ..",  # 8
    ".. .. .. .. w1 m5 m6 r4 r4 r3 r2 r1 d0 .. .. ..",  # 9
    ".. .. .. .. d0 w2 r2 r3 r2 r1 m5 r4 w1 .. .. ..",  # 10
    ".. .. .. .. d0 d4 d5 d3 d2 d1 w1 m5 r4 w1 .. ..",  # 11
    ".. .. .. C1 W6 C4 s4 d3 d2 s3 d0 w1 m5 r3 w1 ..",  # 12
    ".. .. C0 W6 C5 C3 d2 d1 d1 d0 .. .. w1 R3 m6 w1",  # 13
    ".. .. .. C0 C2 k0 k0 k0 k0 k0 k0 .. .. k0 k0 ..",  # 14
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 15
]


# ---------------------------------------------------------------------------
# 5. fs-p1-snowfield-fishcrates.png (32x16)
#    Pair of adjacent open-top slatted oak harbor fish crates (matching P0 crate
#    wood + steel stud craft), packed with sparkling crushed ice and silvery-blue
#    caught fish (crisp ink[0] eyes, forked tails, silver flanks).
# ---------------------------------------------------------------------------
FISHCRATES_GRID = [
    # 0  1  2  3  4  5  6  7  8  9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31
    ".. .. .. .. .. .. .. .. .. .. .. t2 .. t4 .. .. .. t2 .. t4 .. .. .. .. .. .. .. .. .. .. .. ..",  # 0
    ".. .. w0 w0 t2 t4 w0 w0 w0 w0 w0 t2 s5 t4 d0 .. .. w0 t3 s5 w0 t2 .. t4 w0 w0 w0 w0 w0 d0 .. ..",  # 1
    ".. w0 s4 c5 t1 t4 t5 c5 W6 g6 c5 t3 s5 t3 w1 d0 w0 s4 t2 s6 t4 t2 s5 t3 g6 W6 t1 t3 c5 s3 d0 ..",  # 2
    ".. w0 c5 t2 C5 i0 s6 t4 t3 g6 W6 C5 g5 W6 w2 d0 w0 c5 W6 g6 t3 s6 t4 g6 W6 t4 s6 i0 C5 w2 d0 ..",  # 3
    ".. w0 c4 g6 W6 s5 W6 g5 W6 t2 t5 i0 C5 g6 w2 d0 w0 c4 g5 W6 C5 s5 W6 g6 g5 W6 s5 W6 g6 w2 d0 ..",  # 4
    ".. w0 w3 W6 g6 C4 g5 W6 C5 g4 g6 W6 C4 g4 w2 d0 w0 w3 C5 g5 W6 C4 g6 g4 W6 C5 g5 W6 g4 w2 d0 ..",  # 5
    ".. w0 s5 c6 c6 c5 g6 c5 c5 c5 c5 c4 C4 s3 w2 d0 w0 s5 c6 c5 c5 c5 c5 g6 C5 c4 c4 c4 s3 w2 d0 ..",  # 6
    ".. w0 s2 w3 d2 d2 g5 d2 d2 d2 d2 d2 d1 w2 s2 d0 w0 s2 w3 d2 d2 d2 d2 g5 d2 d2 d2 d1 w2 s2 d0 ..",  # 7
    ".. w0 c5 w3 c5 c5 c4 c4 w4 w4 c4 w4 w3 w2 w2 d0 w0 c5 w3 c5 c4 w4 d0 d0 d0 w4 c4 w3 w2 w2 d0 ..",  # 8
    ".. w0 c5 w3 w4 w4 c4 w3 w3 w3 w3 w3 d3 w2 w2 d0 w0 c5 w3 w4 w4 w3 c5 c4 w4 w3 w3 d3 w2 w2 d0 ..",  # 9
    ".. w0 c4 w2 d0 d1 g4 d1 d0 d1 g5 d1 d0 w2 w2 d0 w0 c4 w2 d0 d1 d0 g5 d1 d0 d1 g4 d0 w2 w2 d0 ..",  # 10
    ".. w0 c5 w3 c5 c5 c4 c4 w4 c4 w4 w3 w3 w2 w2 d0 w0 c5 w3 c5 c4 c4 w4 w4 c4 w4 w3 w3 w2 w2 d0 ..",  # 11
    ".. w0 c4 w3 s4 w3 w3 w3 d3 w3 d3 d3 s3 w2 w2 d0 w0 c4 w3 s4 w3 w3 d3 w3 w3 d3 d3 s3 w2 w2 d0 ..",  # 12
    ".. w0 s4 C4 C3 w3 w3 w3 w2 w2 w2 w2 w2 s2 w2 d0 w0 s4 c4 w3 w3 w3 w3 w2 w2 w2 w2 C3 C4 s2 d0 ..",  # 13
    ".. w0 C2 d1 d1 d1 d1 d1 d1 d1 d1 d1 d1 d1 d0 d0 d0 d1 d1 d1 d1 d1 d1 d1 d1 d1 d1 d1 C2 d0 d0 ..",  # 14
    ".. .. k0 k0 k0 k0 k0 k0 k0 k0 k0 k0 k0 k0 k0 k0 .. k0 k0 k0 k0 k0 k0 k0 k0 k0 k0 k0 k0 k0 k0 ..",  # 15
]


def render_grid(
    name: str,
    grid: list[str],
    expected_size: tuple[int, int],
    tokens: dict[str, tuple[int, int, int, int]],
) -> Image.Image:
    w, h = expected_size
    if len(grid) != h:
        raise ValueError(f"{name}: expected {h} rows, got {len(grid)}")
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y, line in enumerate(grid):
        cols = line.split()
        if len(cols) != w:
            raise ValueError(f"{name} row {y}: expected {w} cols, got {len(cols)}")
        for x, code in enumerate(cols):
            if code not in tokens:
                raise KeyError(f"{name} ({x},{y}): unknown token '{code}'")
            px[x, y] = tokens[code]
    return img


def verify_png(path: Path, expected_size: tuple[int, int], allowed_hex: set[str]) -> dict[str, int]:
    im = Image.open(path).convert("RGBA")
    if im.size != expected_size:
        raise AssertionError(f"{path.name}: size {im.size} != expected {expected_size}")

    palette_violations = 0
    alpha_violations = 0
    pure_black = 0
    opaque_pixels = 0

    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = im.getpixel((x, y))
            if a not in (0, 255):
                alpha_violations += 1
            if a == 255:
                opaque_pixels += 1
                hx = f"#{r:02x}{g:02x}{b:02x}"
                if hx == "#000000":
                    pure_black += 1
                if hx not in allowed_hex:
                    palette_violations += 1

    if path.name == "fs-p1-snowfield-stool.png":
        top_tile_opaque = sum(
            1
            for y in range(16)
            for x in range(im.width)
            if im.getpixel((x, y))[3] != 0
        )
        if top_tile_opaque != 0:
            raise AssertionError(
                f"{path.name}: top tile y=0..15 must be transparent, found {top_tile_opaque} opaque px"
            )

    if palette_violations != 0 or alpha_violations != 0 or pure_black != 0:
        raise AssertionError(
            f"{path.name} failed checks: pv={palette_violations}, av={alpha_violations}, pb={pure_black}"
        )

    return {
        "width": im.width,
        "height": im.height,
        "opaque_pixels": opaque_pixels,
        "palette_violations": palette_violations,
        "alpha_violations": alpha_violations,
        "pure_black": pure_black,
    }


def main() -> None:
    ramps, allowed_hex = load_palette(PALETTE_PATH)
    tokens = build_tokens(ramps)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    specs = [
        ("fs-p1-snowfield-ice-hole.png", ICE_HOLE_GRID, (32, 16)),
        ("fs-p1-snowfield-sled.png", SLED_GRID, (32, 16)),
        ("fs-p1-snowfield-stool.png", STOOL_GRID, (16, 32)),
        ("fs-p1-snowfield-bollard.png", BOLLARD_GRID, (16, 16)),
        ("fs-p1-snowfield-fishcrates.png", FISHCRATES_GRID, (32, 16)),
    ]

    for filename, grid, expected_size in specs:
        img = render_grid(filename, grid, expected_size, tokens)
        out_path = OUT_DIR / filename
        img.save(out_path, format="PNG")
        stats = verify_png(out_path, expected_size, allowed_hex)
        print(
            f"PASS {out_path} ({stats['width']}x{stats['height']}, "
            f"opaque={stats['opaque_pixels']}, "
            f"pv={stats['palette_violations']}, "
            f"av={stats['alpha_violations']}, "
            f"pb={stats['pure_black']})"
        )


if __name__ == "__main__":
    main()
