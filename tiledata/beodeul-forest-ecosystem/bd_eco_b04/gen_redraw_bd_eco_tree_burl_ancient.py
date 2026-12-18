#!/usr/bin/env python3
"""Blank-slate fresh 1x pixel-art redraw of bd-eco-tree-burl-ancient (48x64 px = 3x4 tiles).

Sculpts an ancient Beodeul woodland burl-trunk oak in 3/4 RPG projection:
- Crown (y=03..36): 6 deeply notched, broad horizontally-tiered Keyaki/Oak leaf-tuft canopy
  shelves built strictly from jagged stepped 2-5px leaf clusters (zero blobs/ellipses/radial
  fields, zero pillow-shading, horizontally-tiered serrated value planes lit from 45-deg
  top-left, open top-left sel-out with zero dark outline ring on sunlit edges, and 2 subtle
  glimpsed wooden branch knuckles).
- Trunk & Base (y=32..61): heavy gnarled bough V-fork uniting into a thick ancient trunk
  with 3 swollen 3/4 cylindrical wooden burls, velvety 3/4 moss cushions, an arched 3/4
  dark hollow root pocket (with lit inner-right wall thickness), and 4 splayed cylindrical
  3/4 root flares grounded by a tapered 2px dark base contact shadow.
- 100% locked to palette_oak_ecosystem_24.json (pv=0, av=0, #000000=0).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
PALETTE_PATH = HERE.parent / "palette_oak_ecosystem_24.json"
OUT_PATH = HERE / "pieces" / "bd-eco-tree-burl-ancient.png"

# Exact colors from palette_oak_ecosystem_24.json
TOKENS: dict[str, tuple[int, int, int, int]] = {
    ".": (0, 0, 0, 0),
    # Foliage & moss ramp (6 steps: sunlit top-left -> deepest underside/shadow ink)
    "L": (0x94, 0xB3, 0x53, 255),  # #94b353 sunlit top-left leaf tufts & moss highlights
    "G": (0x58, 0x79, 0x37, 255),  # #587937 warm mid-light olive leaf clusters
    "M": (0x36, 0x63, 0x24, 255),  # #366324 rich woodland mid-green tufts
    "D": (0x25, 0x4D, 0x2C, 255),  # #254d2c cool shaded green crevices & side turns
    "S": (0x13, 0x31, 0x20, 255),  # #133120 deep forest underside shelf shade
    "K": (0x07, 0x1D, 0x1B, 255),  # #071d1b bottom-right overhang lip, hollow vault & 2px foot shadow
    # Bark & burl wood ramp (4 steps: 45-deg top-left ridge -> deep bark shadow)
    "W": (0x96, 0x70, 0x42, 255),  # #967042 sunlit left bark ridge, burl upper dome & root spine
    "B": (0x70, 0x50, 0x2E, 255),  # #70502e mid-brown cylindrical trunk, burl swirl & root flank
    "C": (0x4C, 0x36, 0x20, 255),  # #4c3620 shaded right bark, diagonal fissures & burl lower turn
    "N": (0x2E, 0x20, 0x16, 255),  # #2e2016 canopy cast shadow, deep burl crease & hollow walls
}

# 48x64 hand-sculpted pixel grid (x=00..47, y=00..63)
# Ruler:    012345678901234567890123456789012345678901234567
GRID: list[str] = [
    "................................................",  # y=00
    "................................................",  # y=01
    "................................................",  # y=02
    ".................LLLLL..GGGG....................",  # y=03 Shelf 1 (Apex) serrated top leaf teeth
    "...............LLLLLLLLLGGGGGMM.................",  # y=04 broad horizontal sunlit cap
    ".............LLLLLLLLLLLLGGGGMMMM...............",  # y=05 horizontally-tiered serrated leaf tufts
    "............LLLLGGGGLLLLLGGGGGMMMMDD............",  # y=06 jagged vertical teeth between L, G, M
    "............LLGGGGGGGMMMGGGGMMMMMDDDD...........",  # y=07
    ".............GGGMMMMMMMDDDDMMMMDDDDDSS..........",  # y=08 Outer left & right notches indent below Shelf 1
    "..............MMMMDDDDDSSSSDDDDDSSSSS...........",  # y=09 Deep sky notches at x=0..13 and x=37..47
    ".......LLLLL...MMDDDDSSSSKKKKSSSSSSKK..LLL.GG...",  # y=10 Shelf 2 peak (x=7..11) + serrated Shelf 3 teeth
    ".....LLLLLLLLGGGDDDDSSSSKKKKKKSSSSS..LLLLLLGGGG.",  # y=11 Deep V-notches flank Shelf 1's dark overhang lip
    "....LLLLLLLLLLLLGGSSSSSKKKKKKKSSSDD.LLLLLLLLGGG.",  # y=12 Broad horizontal sunlit caps on Shelf 2 & Shelf 3
    "...LLLLLLLLLLLLLGGGMMSSSKKKKSSSSDDDLLLLLLLLGGMM.",  # y=13 Dark valley (SSSDDD) keeps Shelf 2 & Shelf 3 distinct
    "..LLLLLGGGLLLLLLGGGGMMDDSSSSSSDDDDLLLGGGGLLGGGMM",  # y=14 Serrated horizontal teeth + outer Keyaki serrations
    "...LLGGGGGGGMMMGGGGMMMDDDDDDDDDDDGGGGGGMMMMGGGMM",  # y=15 Jagged outer-left indent at x=2!
    "..LLLGGMMMMMMMDDDDMMMMDDDDDSSSSSSGGGMMMMMMMDDDMM",  # y=16 Second outer-left leaf tooth on Shelf 2 (x=2..4)
    "...MMMMDDDDDDSSSSDDDDDDSSLLLL..GGGMMMMDDDDDDDDS.",  # y=17 Shelf 5 serrated crown teeth rise!
    "....MMDDDDSSSSSSSDDDDSSLLLLLLLLGGGGMMDDDDSSSDDS.",  # y=18 Shelf 5 (Central Fore-Crown) stepped sunlit cap
    ".....DDDDSSSSKKKKKSSSLLLLLLLLLLLGGGGDDDDSSSSSKK.",  # y=19 Deep left notch (x=0..4) + right notch indents
    "......DDSSSSKKKKKKKSSLLLLGGGLLLLLGGGGDDSSSSKKK..",  # y=20 Shelf 3 bottom overhang + right outer V-notch
    "...LLLLLSSSSKKKKKKSSSLLGGGGGGGMMGGGGGSSSSKKKK...",  # y=21 Shelf 4 juts left (x=3..7); deep right V-notch
    "..LLLLLLLLGGKKKKSSSSSGGGGMMMMMMMGGGMMKKKK..LLL..",  # y=22 Shelf 6 serrated peak emerges below right V-notch
    ".LLLLLLLLLLLLGGMMSSSSGGGMMMMDDDDDDMMMDD..LLLLGG.",  # y=23 Broad Shelf 4 cap + broad Shelf 6 sunlit shoulder
    ".LLLLGGGLLLLLGGGGMDDSGGMMMMDDDDSSDDMMSSLLLLLLGGG",  # y=24 Shelf 6 jagged outer tooth at x=47
    "..LLGGGGGGMMMGGGGMMMDDMMMMDDDDSSSSSSSKLLLLGGGGM.",  # y=25 Serrated step-in at x=47 -> jagged Keyaki teeth
    "...GGGMMMMMMMDDDDMMMDDDMMDDDDSSSSKKSSKGGGLLGGGMM",  # y=26 Second jagged outer-right tooth at x=47
    "..LLGGGMMMMDDDDDDDMMMDDDDDDDSSSSKKKKSSGGGGMMMMDD",  # y=27 Shelf 4 second serrated tooth (x=2)
    "..GGGGMMMMDDDDSSSSDDDDSSDDDSSSSKKKKKSSGGMMMMMDD.",  # y=28
    "...MMMMMDDDDSSSSBBCCDDSSSDDSSSSKKKKKSKMMMMDDDDD.",  # y=29 Subtle 2x2 glimpsed left branch knuckle (BBCC at x=16..19)
    "....MMMDDDDSSSSSKBCCSSSSSSSKKKKKKKKKSSBBCCDDDDS.",  # y=30 Subtle 2x2 glimpsed right branch knuckle (BBCC at x=38..41)
    ".....MMDDDDSSSSSKKKKKSSSSKKKKKKKKKKKSSBCCDDDDSS.",  # y=31 Solid dark foliage overhang (zero collar bar above trunk!)
    "......DDDDSSSSKKKK.KKKKNNBBCCKKKKKKKSSSDDDDDSSS.",  # y=32 Cast canopy shadow (NNBBCC) where left bough emerges
    ".......DDSSSSKKK....WWBBBCCNNNKKKK..KKSSSDDSSSS.",  # y=33 Sunlit W ridge opens below canopy cast shadow
    "........SSSKKK......WWBBBCCNNN....NNCCCSSSSSSKK.",  # y=34 Sturdy left & right boughs frame V-fork gap (x=26..29)
    "....................WWBBBBCCNN...NNBBCCCKKKKKKK.",  # y=35 Right main bough emerges solidly under Shelf 6 overhang
    "....................WWWBBBCCNNNNNNBBBCCC..KKKK..",  # y=36 Shelf 6 serrated bottom-right overhang finishes cleanly
    "...................WWWWBBBBCCNNNNBBBBCCCN.......",  # y=37 Boughs unite into massive ancient trunk with cast shadow
    "..................WWWWWBBBBCCCBBBBBCCCCN........",  # y=38 Strong 3/4 cylindrical bark shading (W -> B -> C -> N)
    "............LLL..WWWWWBBBBCCCCBBBBCCCCN.........",  # y=39 Moss Cushion 1 crown (x=12..14) perched on Left Burl
    "...........LLLLGGWWWWBBBBCCCBBBBBCCCCN..........",  # y=40
    "...........GGGGMMWWWBBBBCCCBBBBCCCCCCN..........",  # y=41 Stepped 3/4 moss pad on upper-left burl shelf
    "..........WWWWDDMMWWBBBBCCBBBBCCCCWWBB..........",  # y=42 Burl 1 swells left (x=10) + Burl 2 top-left rim glint (WWBB)
    "..........WWWWWWBBBBBBCCCBBBBCCCCWWBBBB.........",  # y=43 Burl 2 (right flank) 3/4 upper shelf catches top-left light
    "..........WWWWWBBBBCCCBBCCBBBBCCBBBBBCCC........",  # y=44 Swirling curved burl grain & diagonal bark fissures
    "..........WWWWBBBBCCBBBBCCBBBBCCBBBBCCCCN.......",  # y=45 Burl 2 swells out to x=40 with dark cylindrical turn
    "...........WWWBBBCCCBBBBCCCKBBCCCBBBBCCCCN......",  # y=46 Thick wooden arch bridge above Hollow Root Pocket (K at x=27)
    "...........CCCBBBBBBBBCCCCKKNBCCCCBBBCCCCNN.....",  # y=47 Burl 1 lower turn + Hollow arch widens (KKN)
    "............NNNCCCCBBBBCCKKKNNBCCBBBBCCCCNN.....",  # y=48 Burl 1 deep tucked under-crease (NNNCCCC)
    "..............WWWBBBBBBCCKKKNNBCCCCCCCNNNN......",  # y=49 Burl 3 (lower-left knee burl) + lit inner-right hollow lip (B)
    ".............WWWWWWBBBCCKKKKNNBCCCNNNNNNN.......",  # y=50 Burl 2 deep bottom-right overhang crease (NNNNNNN)
    ".............WWWWBBBBCCKKKKNNNBCCCCGGGG.........",  # y=51 Moss Cushion 3 crown on shaded right root collar
    "..........LLLWWWWBBBBCCKKKNNNNBCCCGGMMMM........",  # y=52 Moss Cushion 2 crown (x=10..12) on left root collar
    ".........LLLLGGGGWBBBCCKKKNNNNBCCCMMMMDD........",  # y=53
    "........GGGGMMMMWWBBBCCKKNNNNNBCCCCDDDSSCC......",  # y=54 4 splayed 3/4 root flares sweep outward across floor
    "......WWWWDDMMMWWWBBCCCKKNNNNNNBBCCCCCBBBCCC....",  # y=55 Cylindrical 3/4 root ridges (lit top-left, shaded base)
    ".....WWWWBBBB..WWWBBCCKNNNNNNNNBBBCCCCBBBBCCCN..",  # y=56 Arched hollow root pocket opens onto shaded soil bay
    "....WWWWBBBCC..WWWBBBCCNNNNNNNNBBBBCCC..BBBCCNN.",  # y=57 Far-left & far-right roots splay at higher 3/4 y-plane
    "....BBBBCCCC..WWWWBBBCCKKKKKKKKBBBBCCNN..CCCCNN.",  # y=58 Hollow bay 2px ground shadow + outer roots contact soil
    ".....KKKKKK...WWWBBBBCCKKKKKKKKBBBCCCN...KKKKKK.",  # y=59 Tapered 2px grounded contact shadow under outer roots & bay
    "......KKKK.....BBBBCCCC........CCCCNN.....KKKK..",  # y=60 Front-left & front-right buttress root toes land at y=60
    "................KKKKKK..........KKKKK...........",  # y=61 Tapered 2px grounded contact shadow under front buttress toes
    "................................................",  # y=62
    "................................................",  # y=63
]


def clean_and_audit(grid: list[str]) -> list[list[str]]:
    assert len(grid) == 64, f"Expected 64 rows, got {len(grid)}"
    mat = []
    for y, row in enumerate(grid):
        assert len(row) == 48, f"Row y={y} has len={len(row)} != 48: {row!r}"
        for ch in row:
            assert ch in TOKENS, f"Unknown token {ch!r} at y={y}"
        mat.append(list(row))

    # Merge any accidental 1px orthogonal-isolated color pixel into its dominant
    # orthogonal neighbor so 100% of pixels form >=2px clusters (zero 1px noise).
    changed = True
    passes = 0
    while changed and passes < 8:
        changed = False
        passes += 1
        for y in range(64):
            for x in range(48):
                c = mat[y][x]
                if c == ".":
                    continue
                orth = []
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < 48 and 0 <= ny < 64:
                        orth.append(mat[ny][nx])
                if c not in orth:
                    non_empty = [n for n in orth if n != "."]
                    if non_empty:
                        replacement = max(set(non_empty), key=non_empty.count)
                        mat[y][x] = replacement
                        changed = True
                    else:
                        mat[y][x] = "."
                        changed = True
    return mat


def main() -> None:
    pal_data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    allowed_hex = {c.lower() for c in pal_data["colors"]}

    mat = clean_and_audit(GRID)
    im = Image.new("RGBA", (48, 64), (0, 0, 0, 0))
    px = im.load()

    used_colors: set[str] = set()
    isolated_count = 0
    for y in range(64):
        for x in range(48):
            ch = mat[y][x]
            rgba = TOKENS[ch]
            px[x, y] = rgba
            if rgba[3] == 255:
                hx = f"#{rgba[0]:02x}{rgba[1]:02x}{rgba[2]:02x}"
                assert hx in allowed_hex, f"Color {hx} not in locked palette!"
                used_colors.add(hx)
                orth_same = sum(
                    1
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= x + dx < 48 and 0 <= y + dy < 64 and mat[y + dy][x + dx] == ch
                )
                if orth_same == 0:
                    isolated_count += 1

    assert isolated_count == 0, f"Found {isolated_count} isolated 1px speckles"
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT_PATH, format="PNG")
    print(f"Wrote {OUT_PATH} (48x64, {len(used_colors)} locked palette colors, 0 isolated 1px speckles)")


if __name__ == "__main__":
    main()
