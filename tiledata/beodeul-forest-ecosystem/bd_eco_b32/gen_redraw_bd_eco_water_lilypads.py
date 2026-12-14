#!/usr/bin/env python3
"""Standalone blank-slate 3/4 pixel-art generator for bd-eco-water-lilypads (32x32).

Sculpts 3 foreshortened 3/4 elliptical green lilypads (14x9, 12x8, 10x7) with crisp
diagonal V-notch slices, sunlit top-left blade clusters, and 1px darker green front
thickness rims, overlapping naturally across a continuous dark-teal/azure water shadow
aura with 2 subtle curved 3px pale-blue water ripple arcs hugging the pad rims, crowned
by an open 3/4 5-petal pointed cream lotus blossom (9x7) with a golden-amber stamen center.
"""

from collections import deque
import json
from pathlib import Path
from PIL import Image


HERE = Path(__file__).resolve().parent
PALETTE_PATH = HERE.parent / "palette_oak_ecosystem_24.json"
OUT_PATH = HERE / "pieces" / "bd-eco-water-lilypads.png"

# Exact palette tokens locked 100% to palette_oak_ecosystem_24.json
TOKENS = {
    ".": None,
    # Green lilypad foliage ramp (5 steps)
    "L": "#94b353",  # sunlit top-left highlight
    "G": "#587937",  # sunlit upper-left blade
    "M": "#366324",  # mid forest green leaf body
    "D": "#254d2c",  # lower-right shaded blade & notch wall
    "R": "#133120",  # 1px darker green front thickness rim
    # Water shadow aura & subtle ripple arcs (3 steps)
    "T": "#1c4a44",  # dark forest-teal water shadow (under pads & inside V-notches)
    "B": "#5088c4",  # continuous mid-azure water aura
    "P": "#80b0dc",  # pale sky-blue ripple highlight (only 2 curved 3px arcs)
    # 5-petal cream lotus blossom & golden-amber stamen (4 steps)
    "W": "#fff0c0",  # sunlit pointed cream petal tips & upper facets
    "C": "#d9d2be",  # shaded ivory-cream petal facets
    "Y": "#dc9f5c",  # golden-amber stamen center highlight
    "A": "#a25a30",  # deep amber stamen core shadow
}

# 32x32 hand-sculpted pixel grid:
# - Pad 2 (upper-right, 12x8): x=15..26, y=5..12, diagonal V-notch on right (y=8..9)
# - Pad 1 (main mid-left, 14x9): x=3..16, y=11..19, diagonal V-notch on left (y=15..16)
# - Lotus (atop Pad 1, 9x7): x=6..14, y=8..14, 5 pointed radiating cream petals + amber center
# - Pad 3 (lower-right, 10x7): x=15..24, y=17..23, diagonal V-notch on right (y=20)
# - Continuous curved water aura (T/B) + ONLY 2 subtle curved 3px pale-blue ripple arcs (P)
GRID = [
    "................................",  # y=00
    "................................",  # y=01
    "................................",  # y=02
    "................................",  # y=03
    "................................",  # y=04
    "..................LLLGG.........",  # y=05  Pad 2 top (x=18..22, open top-left sel-out)
    "................GGLLGGMMM.......",  # y=06  Pad 2 row 2 (x=16..24)
    "...............GGLLGGGMMDD......",  # y=07  Pad 2 row 3 (x=15..25, upper lobe tip)
    "..........W....GGGMMMDTTT.......",  # y=08  Lotus apex (10,8); Pad 2 V-notch apex (x=21)
    ".......W.WWW.W.MMGMMMDDDTT......",  # y=09  Lotus 3 upper points; Pad 2 lower lobe slopes out (x=24)
    "......WWCCYAWWWDMMMMDDDDDDD.....",  # y=10  Lotus side wing tips (6..14); Pad 2 full width (x=15..26)
    ".....GLCCYYACCDDDMMMDDDDRRTT....",  # y=11  Pad 1 top (x=5..16); Lotus golden stamen; Pad 2 front curve
    "....GGLWWCCWWCDDRRRRRRRRTTTT....",  # y=12  Lotus cup + front petals; Pad 2 1px dark front rim
    "...LLLGWCCDWCCDDRTTTTTBBPP......",  # y=13  Pad 1 upper lobe reaches x=3; Ripple Arc #1 (2px)
    "...LLGGMCDDDCDDDRTTTBBBBP.......",  # y=14  Lotus front tips (8,14)&(12,14); Ripple #1 (3rd px)
    "....TTDMMMMDDMMDRTTTBBBB........",  # y=15  Pad 1 left V-notch apex cuts in to x=6
    "....TDDGGMMMMMDDRTTTBBB.........",  # y=16  Pad 1 lower lobe slopes out to x=5
    "....GGGGMMMDDDRRRGGLLMM.........",  # y=17  Pad 1 lower lobe reaches x=4; Pad 3 top (x=17..22)
    "....TRRRDDDDRRRRGLLGGMMD........",  # y=18  Pad 1 front curve; Pad 3 row 2 (x=16..23)
    "....TTTRRRRRRTTGGLLGGMMDD.......",  # y=19  Pad 1 1px front rim (y=19); Pad 3 full 10px width (x=15..24)
    ".....BBPPTTTTTTGGGMMMDTT........",  # y=20  Ripple Arc #2 (2px) hugs Pad 1; Pad 3 V-notch apex (x=21)
    "......BBPBBBBBTDDMMMMDDD........",  # y=21  Ripple Arc #2 (3rd px); curved azure cradle; Pad 3 lower lobe
    "............BBTTRRDDDDRRT.......",  # y=22  Continuous azure bridge (x=12..13) into Pad 3 front curve
    ".............BBTTTRRRRRTT.......",  # y=23  Pad 3 1px darker green front thickness rim
    "...............BBBTTTTTBB.......",  # y=24  Soft dark-teal/azure water shadow under Pad 3
    ".................BBBBBBB........",  # y=25  Soft curved outer azure water taper
    "................................",  # y=26
    "................................",  # y=27
    "................................",  # y=28
    "................................",  # y=29
    "................................",  # y=30
    "................................",  # y=31
]


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def audit_clusters(grid: list[str]) -> list[tuple[int, int, str]]:
    """Return any orthogonally isolated 1px same-color clusters."""
    h = len(grid)
    w = len(grid[0])
    seen = [[False] * w for _ in range(h)]
    singles: list[tuple[int, int, str]] = []
    for y in range(h):
        for x in range(w):
            ch = grid[y][x]
            if ch == "." or seen[y][x]:
                continue
            q = deque([(x, y)])
            seen[y][x] = True
            comp = []
            while q:
                cx, cy = q.popleft()
                comp.append((cx, cy))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = cx + dx, cy + dy
                    if 0 <= nx < w and 0 <= ny < h and not seen[ny][nx] and grid[ny][nx] == ch:
                        seen[ny][nx] = True
                        q.append((nx, ny))
            if len(comp) == 1:
                singles.append((x, y, ch))
    return singles


def verify_dimensions(grid: list[str]) -> None:
    lotus_xs = [x for y in range(32) for x in range(32) if grid[y][x] in "WCYA"]
    lotus_ys = [y for y in range(32) for x in range(32) if grid[y][x] in "WCYA"]
    lw = max(lotus_xs) - min(lotus_xs) + 1
    lh = max(lotus_ys) - min(lotus_ys) + 1
    assert (lw, lh) == (9, 7), f"Lotus size {lw}x{lh} != 9x7"

    p2_xs = [x for y in range(5, 13) for x in range(15, 32) if grid[y][x] in "LGMDR"]
    p2_ys = [y for y in range(5, 13) for x in range(15, 32) if grid[y][x] in "LGMDR"]
    assert (max(p2_xs) - min(p2_xs) + 1, max(p2_ys) - min(p2_ys) + 1) == (12, 8), (
        f"Pad 2 bounds: x={min(p2_xs)}..{max(p2_xs)}, y={min(p2_ys)}..{max(p2_ys)}"
    )

    p1_xs = [x for y in range(11, 20) for x in range(0, 17) if grid[y][x] in "LGMDRWCYA"]
    p1_ys = [y for y in range(11, 20) for x in range(0, 17) if grid[y][x] in "LGMDR"]
    assert (max(p1_xs) - min(p1_xs) + 1, max(p1_ys) - min(p1_ys) + 1) == (14, 9), (
        f"Pad 1 bounds: x={min(p1_xs)}..{max(p1_xs)}, y={min(p1_ys)}..{max(p1_ys)}"
    )

    p3_xs = [x for y in range(17, 24) for x in range(15, 32) if grid[y][x] in "LGMDR"]
    p3_ys = [y for y in range(17, 24) for x in range(15, 32) if grid[y][x] in "LGMDR"]
    assert (max(p3_xs) - min(p3_xs) + 1, max(p3_ys) - min(p3_ys) + 1) == (10, 7), (
        f"Pad 3 bounds: x={min(p3_xs)}..{max(p3_xs)}, y={min(p3_ys)}..{max(p3_ys)}"
    )


def main() -> None:
    palette_data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    allowed = {c.lower() for c in palette_data["colors"]}
    for tok, hx in TOKENS.items():
        if hx is not None and hx.lower() not in allowed:
            raise ValueError(f"Token {tok}={hx} is not in {PALETTE_PATH.name}")

    for idx, row in enumerate(GRID):
        if len(row) != 32:
            raise ValueError(f"Row {idx} has length {len(row)} != 32: {row!r}")
    if len(GRID) != 32:
        raise ValueError("GRID must have 32 rows")

    verify_dimensions(GRID)
    singles = audit_clusters(GRID)
    if singles:
        print(f"[audit] 1px orthogonal clusters ({len(singles)}): {singles}")
    else:
        print("[audit] 0 single-pixel orthogonal clusters (100% >=2px clusters)")

    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(GRID):
        for x, ch in enumerate(row):
            hx = TOKENS[ch]
            if hx is not None:
                px[x, y] = hex_to_rgba(hx)

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT_PATH)
    print(f"[ok] wrote {OUT_PATH} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
