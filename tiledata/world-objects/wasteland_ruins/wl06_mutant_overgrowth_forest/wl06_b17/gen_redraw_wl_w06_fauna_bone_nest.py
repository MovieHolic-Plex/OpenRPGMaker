#!/usr/bin/env python3
"""Blank-slate fresh redraw of wl-w06-fauna-bone-nest (32x32 px = 2x2 tiles).

Sculpts a foreshortened 3/4 elliptical bowl nest (28x20 body + 2px grounded
base shadow) woven from chunky 2-4px olive-brown branches and curved pale
bone/scrap ribs wrapping around the 3/4 rim (no vertical 0-deg spike), holding
3 plump 6x7 cream-and-amber eggs inside a dark recessed cavity, paired with a
foreground 3/4 mossy stone. 100% locked to wasteland-ruins.json.
"""

from collections import deque
import json
from pathlib import Path
from PIL import Image


PALETTE_PATH = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/"
    "harness/object-gen-v2/palettes/wasteland-ruins.json"
)
OUT_PATH = Path(
    "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/"
    "tiledata/world-objects/wasteland_ruins/wl06_mutant_overgrowth_forest/"
    "wl06_b17/pieces/wl-w06-fauna-bone-nest.png"
)

# 100% locked to wasteland-ruins.json
TOKENS = {
    "..": None,
    # Grounded 2px base shadow (ink ramp, zero #000000)
    "S0": "#101722",  # ink[0]
    "S1": "#1f2734",  # ink[1]
    # Dark recessed nest bowl cavity (darkwood ramp)
    "C0": "#120d13",  # darkwood[0]
    "C1": "#1e161d",  # darkwood[1]
    "C2": "#2c2127",  # darkwood[2]
    # Chunky olive-brown woven branches (soil + yellow ramps)
    "W0": "#271c24",  # soil[0] lower/right dark sel-out & deep weave groove
    "W1": "#3d3534",  # yellow[0] dark olive-umber branch shadow
    "W2": "#574345",  # soil[2] warm umber weave strand & open top-left sel-out
    "W3": "#655a51",  # yellow[1] mid olive-brown chunky branch core
    "W4": "#918674",  # yellow[2] lit olive-tan upper branch bevel
    "W5": "#bab199",  # yellow[3] bleached olive-straw top-left highlight
    # Curved pale bone / scrap ribs wrapping around the 3/4 rim (pavement + kinari)
    "B0": "#37404a",  # pavement[1] lower-right dark bone contour
    "B1": "#5c626a",  # kinari[0] shaded bone underside
    "B2": "#81878e",  # kinari[1] cool ash bone mid-shadow & top-left sel-out
    "B3": "#c3c8ce",  # kinari[3] weathered pale bone body
    "B4": "#e9ecf0",  # kinari[5] bleached bone top-left highlight
    # 3 plump 6x7 cream-and-amber eggs (yellow[5] + cha ramp, 4 clean steps)
    "E2": "#95593f",  # cha[4] shaded rich amber lower-right belly
    "E3": "#d0a068",  # cha[6] warm golden-amber midtone
    "E4": "#e8c890",  # cha[7] warm cream-gold upper-left body
    "E5": "#ecebd9",  # yellow[5] 45-deg top-left bright cream highlight
    # Foreground 3/4 mossy stone & rim moss accents (stone + midori ramps)
    "R0": "#202831",  # stone[0] dark slate base/right sel-out
    "R1": "#3a424b",  # stone[1] shaded right rock facet
    "R2": "#5f6770",  # stone[2] mid slate front rock face
    "R3": "#818992",  # stone[3] lit front-left rock bevel
    "M1": "#2a4e48",  # midori[2] dark moss lip shadow
    "M2": "#3d6a5a",  # midori[3] mid mutant moss pad
    "M3": "#588868",  # midori[4] lit moss cap
    "M4": "#7ea67e",  # midori[5] top-left moss highlight
}

# 32x32 pixel grid:
# - Foreshortened 3/4 elliptical bowl nest + 3/4 mossy stone spans x=2..29 (28px), y=8..27 (20px)
# - 2px grounded base shadow at y=28..29
GRID_ROWS = [
    # 00 01 02 03 04 05 06 07 08 09 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 00
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 01
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 02
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 03
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 04
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 05
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 06
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 07
    ".. .. .. .. .. .. .. .. .. .. B2 B2 B4 B4 B3 B3 W3 W3 W5 W5 W4 W4 .. .. .. .. .. .. .. .. .. ..",  # 08
    ".. .. .. .. .. .. .. B2 B2 B2 B4 B4 B3 B3 B2 B2 W3 W5 W5 W4 W4 W3 W3 W2 W2 .. .. .. .. .. .. ..",  # 09
    ".. .. .. .. .. B2 B2 B2 B4 B4 B3 B3 B2 B2 B1 B1 W1 W1 W4 W4 W1 W1 W3 W3 W2 W1 W1 .. .. .. .. ..",  # 10
    ".. .. .. .. W3 W4 B2 B4 B4 B3 C0 C0 E4 E4 C0 C0 C1 C1 W1 W1 C0 C0 E4 E4 C0 W1 W3 W3 .. .. .. ..",  # 11
    ".. .. .. W3 W5 W4 B2 B3 B3 E5 E5 E4 E4 C0 C0 C0 C1 C1 C0 C0 E5 E5 E4 E4 C0 C1 W4 W3 W1 .. .. ..",  # 12
    ".. .. W3 W5 W5 W4 B2 B2 C0 E5 E5 E4 E3 C1 C1 E4 E4 C0 C1 C1 E5 E5 E4 E3 C1 C1 W4 W3 W1 W0 .. ..",  # 13
    ".. .. W3 W4 W4 W3 W1 C0 E4 E4 E4 E4 E3 E2 C1 E5 E5 E4 E4 C1 E4 E4 E4 E4 E3 E2 B3 B4 B2 W0 .. ..",  # 14
    ".. .. W2 W3 W3 W1 W1 C0 E4 E4 E3 E3 E3 E2 C1 E5 E5 E4 E3 C1 E4 E4 E3 E3 E3 E2 B3 B4 B2 B0 .. ..",  # 15
    ".. .. .. W2 W3 M3 M2 C1 E3 E3 E3 E2 E2 E2 E4 E4 E4 E4 E3 E2 E3 E3 E3 E2 E2 E2 B3 B3 B2 B0 .. ..",  # 16
    ".. .. .. W2 M3 M3 M2 M1 C1 E2 E2 E2 E2 C1 E4 E4 E3 E3 E3 E2 C1 E2 E2 E2 E2 B4 B4 B3 B1 B0 .. ..",  # 17
    ".. .. .. W2 W2 M2 M1 M1 C1 C1 C1 C1 C1 E3 E3 E3 E2 E2 E2 C1 C1 C2 C2 C2 B4 B4 B3 B1 B1 B0 .. ..",  # 18
    ".. .. .. .. W2 W5 W4 W4 W3 W3 C1 C2 C2 C2 E2 E2 E2 E2 C2 C2 C2 C2 B4 B4 B4 B3 B3 B1 B1 W0 .. ..",  # 19
    ".. .. .. .. W2 W5 W5 W4 W4 W4 W5 W5 W5 W4 W4 W4 W4 W3 B3 B4 B4 B3 B2 B2 B1 B1 W3 W3 W1 W0 .. ..",  # 20
    ".. .. .. .. M4 M4 M3 M3 W3 W3 W5 W5 W4 W4 W3 W3 W3 W3 B3 B3 B3 B2 B1 B1 W3 W3 W3 W1 W0 .. .. ..",  # 21
    ".. .. .. M2 M4 M4 M3 M2 M2 W1 W3 W3 W3 W3 W1 W1 W1 W4 W4 B1 B1 W4 W4 W3 W3 W1 W1 W0 .. .. .. ..",  # 22
    ".. .. M2 M2 M3 M3 M2 M1 M1 W1 W4 W4 W4 W3 W3 W1 W4 W4 W4 W4 W4 W3 W3 W3 W1 W1 W0 .. .. .. .. ..",  # 23
    ".. .. R3 R3 R3 M2 M2 R1 R0 W0 W4 W4 W3 W3 W3 W3 W3 W3 W3 W3 W3 W1 W1 W1 W1 W0 S1 S1 .. .. .. ..",  # 24
    ".. .. R3 R3 R2 R2 R1 R1 R0 W0 W1 W3 W3 W1 W1 W1 W3 W3 W3 W1 W1 W1 W0 W0 W0 S0 S0 S1 .. .. .. ..",  # 25
    ".. .. .. R2 R2 R2 R1 R1 R0 W0 W0 W1 W1 W1 W4 W4 W3 W3 W1 W1 W0 W0 W0 S0 S0 S1 S1 .. .. .. .. ..",  # 26
    ".. .. .. .. R0 R0 R1 R0 R0 S0 W0 W0 W0 W1 W3 W3 W1 W1 W0 W0 W0 S0 S0 S1 S1 .. .. .. .. .. .. ..",  # 27
    ".. .. .. S1 S1 S0 S0 S0 S0 S0 S0 S0 S0 S0 S0 S0 S0 S0 S0 S0 S0 S0 S1 S1 .. .. .. .. .. .. .. ..",  # 28
    ".. .. .. .. S1 S1 S1 S1 S1 S1 S1 S1 S1 S1 S1 S1 S1 S1 S1 S1 S1 S1 .. .. .. .. .. .. .. .. .. ..",  # 29
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 30
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 31
]


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def load_allowed_palette() -> set[str]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    allowed: set[str] = set()
    for colors in data["ramps"].values():
        for c in colors:
            allowed.add(c.lower())
    return allowed


def build_and_check() -> None:
    allowed = load_allowed_palette()
    for tok, hx in TOKENS.items():
        if hx is not None:
            assert hx.lower() in allowed, f"Token {tok} ({hx}) not in wasteland-ruins.json!"
            assert hx.lower() != "#000000", f"Pure black forbidden: {tok}"

    assert len(GRID_ROWS) == 32, f"Expected 32 rows, got {len(GRID_ROWS)}"

    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    grid_hex: list[list[str | None]] = []

    for y, row_str in enumerate(GRID_ROWS):
        cols = row_str.split()
        assert len(cols) == 32, f"Row {y} has {len(cols)} cols, expected 32"
        row_hex: list[str | None] = []
        for x, tok in enumerate(cols):
            assert tok in TOKENS, f"Unknown token {tok} at ({x}, {y})"
            hx = TOKENS[tok]
            row_hex.append(hx)
            if hx is not None:
                px[x, y] = hex_to_rgba(hx)
        grid_hex.append(row_hex)

    # Check 8-connected cluster sizes to catch any isolated 1px hash noise
    visited8 = [[False] * 32 for _ in range(32)]
    singletons8: list[tuple[int, int, str]] = []
    for y in range(32):
        for x in range(32):
            hx = grid_hex[y][x]
            if hx is None or visited8[y][x]:
                continue
            q = deque([(x, y)])
            visited8[y][x] = True
            comp = []
            while q:
                cx, cy = q.popleft()
                comp.append((cx, cy))
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        if dx == 0 and dy == 0:
                            continue
                        nx, ny = cx + dx, cy + dy
                        if 0 <= nx < 32 and 0 <= ny < 32 and not visited8[ny][nx] and grid_hex[ny][nx] == hx:
                            visited8[ny][nx] = True
                            q.append((nx, ny))
            if len(comp) == 1:
                singletons8.append((x, y, hx))

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT_PATH, "PNG")
    print(f"Saved {OUT_PATH} ({img.size[0]}x{img.size[1]})")
    if singletons8:
        print(f"WARNING: {len(singletons8)} 8-connected 1px noise pixels found:")
        for sx, sy, shx in singletons8:
            print(f"  ({sx}, {sy}) -> {shx}")
    else:
        print("Cluster check: ZERO 1px isolated noise pixels! Every pixel belongs to a >=2px cluster.")


if __name__ == "__main__":
    build_and_check()
