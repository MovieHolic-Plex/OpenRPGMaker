#!/usr/bin/env python3
"""Blank-slate fresh 3/4 pixel-art redraw for wf-w03-rock-snow-boulder (32x32).

Sculpts an asymmetric faceted 3/4 alpine boulder + overlapping lower-right
companion rock with a thick sunlit 3/4 snow mantle (top-left cool-white highlight
stepping to pale ice-blue overhang lip), three angled slate facets below the
asymmetric snow lip, a base snowdrift cushion, and a 2px grounded contact shadow.
100% locked to fable-city.json with zero 1px isolated flecks and zero #000000.
"""

from collections import deque
from pathlib import Path
from PIL import Image

OUT_PATH = (
    Path(__file__).resolve().parent / "pieces" / "wf-w03-rock-snow-boulder.png"
)

# 100% locked to harness/object-gen-v2/palettes/fable-city.json
PALETTE: dict[str, tuple[int, int, int, int]] = {
    ".": (0, 0, 0, 0),
    # Snow mantle & base drift (white / coolwhite / blue / tile / kawara)
    "W": (0xFC, 0xFA, 0xF4, 255),  # #fcfaf4 white[6]     - sunlit peak highlight
    "S": (0xEE, 0xF2, 0xF2, 255),  # #eef2f2 coolwhite[5] - sunlit upper snow table
    "M": (0xDD, 0xE2, 0xE8, 255),  # #dde2e8 coolwhite[4] - mid 3/4 snow slope
    "B": (0xA0, 0xC0, 0xE0, 255),  # #a0c0e0 blue[5]      - pale ice-blue overhang bevel
    "I": (0x70, 0x88, 0xA0, 255),  # #7088a0 tile[4]      - cool ice-blue lip & open sel-out
    "U": (0x51, 0x59, 0x7C, 255),  # #51597c kawara[3]    - shaded snow right edge sel-out
    # Angled 3/4 slate rock facets (kuro ramp)
    "H": (0x94, 0x9A, 0xA2, 255),  # #949aa2 kuro[6]      - lit facet arris ridge bevel
    "L": (0x72, 0x76, 0x85, 255),  # #727685 kuro[5]      - lit mid-slate left facet
    "D": (0x57, 0x5A, 0x6C, 255),  # #575a6c kuro[4]      - mid-dark slate center facet
    "R": (0x41, 0x42, 0x57, 255),  # #414257 kuro[3]      - deep slate right facet
    "K": (0x2F, 0x2E, 0x42, 255),  # #2f2e42 kuro[2]      - core rock crevice & side sel-out
    # Grounded 2px base shadow (ink / kuro)
    "G": (0x1A, 0x12, 0x26, 255),  # #1a1226 ink[0]       - inner contact shadow
    "E": (0x20, 0x1E, 0x30, 255),  # #201e30 kuro[1]      - outer 2px grounded shadow
}

# 32x32 handcrafted pixel grid (x=0..31, y=0..31)
GRID: list[str] = [
    "................................",  # 00
    "................................",  # 01
    "................................",  # 02
    "................................",  # 03
    ".........IIIIIIIII..............",  # 04 chiseled alpine snow apex (open sel-out)
    ".......IIISSWWWWSSUUU...........",  # 05 sunlit top-left crest
    ".....IIISSSWWWWWWSSUUU..........",  # 06 broad 3/4 snow mantle
    "....IISSSSWWWWWSSSSMMUU.........",  # 07
    "....IISSSSSSSSSSSSMMMMUU........",  # 08 angular left snow shoulder
    "...IISSSSSSSSSSSMMMMMBBUU.......",  # 09
    "...IISSSSSSSSMMMMMMBBBBBU.......",  # 10
    "...IISSSSMMMMMMMBBBBBBBBU.......",  # 11
    "..IIBBBBBBMMMMBBBBBBBBBBU.......",  # 12 left snow overhang eave
    "...KIIIIIIBBBBBBBBBBBBBIUU......",  # 13 left lip ends high; right drapes lower
    "...KKDDDDIIIIIBBBBBBBBIIUU......",  # 14 lit left facet emerges below overhang
    "...KLLLLDDDIIIIBBBBBBIIKK.......",  # 15 sweeping single diagonal snow lip
    "..KKHHHLLLHHDDDIIIIIIIIRRK......",  # 16 3 angled facets: left(L/H), mid(D), right(R)
    "..KHHHLLLLHHDDDRRRRRRRRRRK......",  # 17
    "..KLLLLLLLLHHDDDDDDRRRRRKK......",  # 18
    "..KLLLLLLLLHHDDDDDDRRRIIIII.....",  # 19 side companion rock snow cap crown
    "..KKLLLLLLLLHHDDDDDKKIISSSUU....",  # 20
    "...KLLLLLLLLHHDDDRRRKIISSMMMUU..",  # 21
    "...KLLLLLLLDDDDRRRRRKIMMMMBBBU..",  # 22
    "...KLLLLIIIIIDDDRRRRKIIIIBBBII..",  # 23 banked base snowdrift crest peaks left
    "...KKLLIISSSSIIIRRRRKLLLIIIIIKK.",  # 24 asymmetric drift slopes down-right
    "....KKISWWWWMMIIRRRKLLLHHRRRRKK.",  # 25 sunlit drift + companion facets
    "....GGISSMMMMBBIIKKKLLLHHRRRRKK.",  # 26
    "....EEIIBBBBBBBIIIGGDDDDKKKKKK..",  # 27 pale ice-blue drift belly + 2px shadow
    ".....EEIIIIIIIIIGGGGGGGGGGGGG...",  # 28
    "......EGGGGGGGGGEEEEEEEEEEEEE...",  # 29
    ".......EEEEEEEEEE...............",  # 30
    "................................",  # 31
]


def check_no_1px_flecks(grid: list[str]) -> None:
    """Assert every 4-connected opaque color cluster has >= 2 pixels."""
    h = len(grid)
    w = len(grid[0])
    visited = [[False] * w for _ in range(h)]
    flecks: list[tuple[int, int, str]] = []
    for y in range(h):
        for x in range(w):
            ch = grid[y][x]
            if ch == "." or visited[y][x]:
                continue
            q = deque([(x, y)])
            visited[y][x] = True
            comp = []
            while q:
                cx, cy = q.popleft()
                comp.append((cx, cy))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = cx + dx, cy + dy
                    if 0 <= nx < w and 0 <= ny < h and not visited[ny][nx] and grid[ny][nx] == ch:
                        visited[ny][nx] = True
                        q.append((nx, ny))
            if len(comp) < 2:
                flecks.append((comp[0][0], comp[0][1], ch))
    if flecks:
        raise ValueError(f"Found isolated 1px 4-connected flecks: {flecks}")


def main() -> None:
    assert len(GRID) == 32, f"Expected 32 rows, got {len(GRID)}"
    for idx, row in enumerate(GRID):
        assert len(row) == 32, f"Row {idx} has length {len(row)}, expected 32"

    check_no_1px_flecks(GRID)

    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(GRID):
        for x, ch in enumerate(row):
            px[x, y] = PALETTE[ch]

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT_PATH, format="PNG")
    print(f"Wrote {OUT_PATH} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
