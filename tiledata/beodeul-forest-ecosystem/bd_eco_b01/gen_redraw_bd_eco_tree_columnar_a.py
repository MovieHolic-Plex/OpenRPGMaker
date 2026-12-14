#!/usr/bin/env python3
"""Blank-slate fresh redraw of bd-eco-tree-columnar-a (32x64 px = 2x4 tiles).

Sculpts a tall narrow 3/4 Beodeul columnar oak/poplar tree built from 5 staggered,
asymmetric overlapping serrated leaf-tuft tiers (y=03..47) with 2-5px stepped
leaf clusters, jagged 2-4px outer silhouette notches, open top-left sel-out,
global + local 45-deg top-left lighting falloff, deep bottom-right overlap crevices,
a cylindrical 45-deg shaded root-flared bark trunk (y=46..60) with mossy splayed
root toes, and a 2px dark base contact shadow.
100% locked to palette_oak_ecosystem_24.json.
"""
from __future__ import annotations

import json
from collections import deque
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
OUT_PNG = HERE / "pieces" / "bd-eco-tree-columnar-a.png"
PALETTE_JSON = HERE.parent / "palette_oak_ecosystem_24.json"

# 100% locked to palette_oak_ecosystem_24.json (foliage/moss 6 + bark 4)
SYMBOL_TO_RGBA: dict[str, tuple[int, int, int, int]] = {
    ".": (0, 0, 0, 0),
    # Foliage & moss ramp (45-deg sunlit highlight -> deepest overhang/foot shadow)
    "L": (0x94, 0xB3, 0x53, 255),  # #94b353 sunlit top-left leaf cluster (open sel-out)
    "l": (0x58, 0x79, 0x37, 255),  # #587937 warm olive upper-mid leaf / lit moss
    "g": (0x36, 0x63, 0x24, 255),  # #366324 rich core leaf green / mid moss
    "d": (0x25, 0x4D, 0x2C, 255),  # #254d2c cool forest shadow green / shaded moss
    "D": (0x13, 0x31, 0x20, 255),  # #133120 deep foliage crevice & lower-right shade
    "S": (0x07, 0x1D, 0x1B, 255),  # #071d1b bottom-right overhang pocket & 2px foot shadow
    # Bark ramp (45-deg cylindrical left ridge -> shaded right bark)
    "B": (0x96, 0x70, 0x42, 255),  # #967042 sunlit left bark ridge & front root toe
    "b": (0x70, 0x50, 0x2E, 255),  # #70502e warm mid-brown furrowed bark
    "w": (0x4C, 0x36, 0x20, 255),  # #4c3620 shaded right-center bark furrow
    "W": (0x2E, 0x20, 0x16, 255),  # #2e2016 dark right bark sel-out & root cleft
}

# 32x64 hand-sculpted stepped pixel cluster grid (zero blob/ellipse radial fills)
# Ruler: 01234567890123456789012345678901
GRID: list[str] = [
    "................................",  # 00
    "................................",  # 01
    "................................",  # 02
    # Tier 5: Crown spire (y=03..11, x=09..23) - jagged twin-tuft pinnacle
    ".............LLL................",  # 03
    "...........LLLLLLl..............",  # 04
    "..........LLLLLLll.ll...........",  # 05: open sky V-notch at x=18 between crown tufts
    ".........LLLLLlllllllgg.........",  # 06
    ".........LLLLlllgggllggg........",  # 07: right tip juts to x=23
    "..........LLlllgggggggdd........",  # 08: left notches in to x=10
    "..........LLllgggddgggDD........",  # 09: open left tuck at x=10; lower-right shade DD
    ".......LL.lllggdddDDggDD........",  # 10: Tier 4 left tip rises at 07..08 (open V-notch 09)
    # Tier 4: Upper-mid right-staggered tier (y=10..19, x=06..27) - broad left + shaded right
    "......LLLLllDDDDddDDlllgg.......",  # 11: jagged crevice under Tier 5; right tuft emerges
    "......LLLLLLLllDDDllllgggg......",  # 12: broad sunlit Beodeul leaf plane on left-center
    "......LLLLLLllllggllllgggdd.....",  # 13: right juts to x=26
    "........LLLLllllgggddggggdd.....",  # 14: 2px left leaf notch in to x=08!
    "......LLLLLlllggggddDDgggddd....",  # 15: lower-left tuft juts to 06; right tip to 27
    "......LLLllllggggddDDDgggddDD...",  # 16: right tip reaches 28 with crisp lower-right DD
    "........lllggggdddSSDDggdddDD...",  # 17: left tucks to 08; deep interior pocket SS
    ".....LL..llgggdddSSDdddddDDSS...",  # 18: Tier 3 tip rises 05..06; Tier 4 bottom-right SS
    # Tier 3: Mid-crown left-staggered 3-tuft tier (y=18..29, x=04..27)
    "....LLLLllDDDDddDDDDlllggg......",  # 19: juts left to x=04; right notches sharply in to 25!
    "....LLLLLLLllDDDggLLLlllggg.....",  # 20: sunlit left cluster + forward center-left brow
    "....LLLLLLlllggggLLLLllllggd....",  # 21: forward tuft catches 45-deg light; right shaded
    "......LLLllllgggddLLllllggdd....",  # 22: 2px left leaf notch at x=04..05!
    "....LLLLllllgggddDDllllgggdd....",  # 23: second left leaf tuft juts back out to x=04
    "....LLLllllggggdDDDggggggdd.....",  # 24: 2px right notch in to x=26!
    ".....LLlllggggddDDggggggdddD....",  # 25: lower-right tuft juts back to x=27
    "......lllggggdddDDgggggdddDD....",  # 26
    ".......llgggdddDDbbWggddddDD....",  # 27: organic interior bough peek bbW tucked in pocket
    ".......llggddddDbbWWddddDDSS....",  # 28: diagonal twig bough + bottom-right overhang SS
    # Tier 2: Lower-mid right-staggered tier (y=29..38, x=06..28)
    "......LLLllDDDDDDWWDDllllgg.....",  # 29: Tier 2 sunlit left rim emerges at x=06; notch 26
    "......LLLLllDDDgggLLlllllggg....",  # 30: small 2x2 L glint on forward-right leaf brow
    "......LLLllllggggLLlllllggggd...",  # 31: sweeps out right to x=28!
    "........llllgggggdlllllggggdd...",  # 32: 2px left notch in to x=08!
    ".......LLLlllggggddgggggggddd...",  # 33: second left tuft juts to 07; right holds 28
    ".......LLlllggggddDDgggggdd.....",  # 34: 2px right leaf notch in from 28 to 26!
    "........lllggggdddDDgggggdddDD..",  # 35: lower-right serrated tuft juts out to x=29
    ".....LL..llgggdddSSDDgggdddDDD..",  # 36: Tier 1 left sunlit tip rises 05..06 (open notch)
    ".....LLLLllDDDDddSSDDddddDDSS...",  # 37: right steps in to 28 with bottom-right SS overhang
    # Tier 1: Basal 3/4 columnar skirt (y=36..47, x=05..27) - global vertical shade falloff
    ".....LLLLllggDDDggllllggggdd....",  # 38: right notches in to 27; sunlit upper-left tip
    ".....LLLllllggggglllllggggdd....",  # 39
    ".......llllgggggddllllgggddd....",  # 40: 2px left serration notch at x=05..06!
    "......lllggggggddDDggggggdd.....",  # 41: lower-left bough juts to 06; 2px right notch to 26
    "......llggggggdddDDgggggdddDD...",  # 42: lower-right bough juts to 28
    ".......gggggddddDDDggggddddDD...",  # 43
    ".......gggddddDDDSSDDggddDDSS...",  # 44: deep canopy arch + lower-right overhang SS
    "........ddDDDDbbwwSSdddddDDSS...",  # 45: cylindrical trunk top bbww tucked under canopy
    ".........DDDDSSbbwWWDDDDSS......",  # 46: left hanging scallop 09..12; trunk 15..19; right bough
    "..............BBbbwWWDDSS.......",  # 47: lit left bark BB clears overhang; right leaf tip 21..24
    # Cylindrical 45-deg top-left shaded bark trunk, mossy root toes & 2px base shadow
    "..............BBbwwWW...........",  # 48: diagonal bark furrow steps left
    ".............BBbbbwW............",  # 49: trunk flares 1px left
    ".............BBbbwwW............",  # 50
    ".............BBbbwwWW...........",  # 51: right shaded bark flares to x=20
    "............BBBbbwwWW...........",  # 52: lit left ridge flares to x=12
    "............BBBbbbwwWW..........",  # 53: right buttress flares to x=21
    "...........llBBBbbwwWW..........",  # 54: lit moss tuft ll clings to left root shoulder
    "..........lllggBBbbwwWW.........",  # 55: 3-step moss cushion (l->g->d) + trunk flare
    ".........BBgggBBBbbwwWgg........",  # 56: left root toe BB emerges; right root moss gg
    "........BBbbddBBbbwbbbdd........",  # 57: continuous bark bridge bbb into right root toe
    ".......BBbbbWWBBbbwwWWbbww......",  # 58: 3 splayed 3/4 root toes (x=07..25)
    ".......bbbbWWSSbbbbwwSSbbww.....",  # 59: left root tip grounded; center & right root toes
    "........SSSSSSSbbbbwwSSSSSS.....",  # 60: left & right shadow row 1; center root reaches y=60
    ".........SSSSSSSSSSSSSSSSDD.....",  # 61: full 2px shadow under left & right + center row 1
    "..............SSSSSSSS..........",  # 62: row 2 of 2px grounded shadow under center-front root
    "................................",  # 63
]


def _check_components(im: Image.Image) -> list[tuple[int, int, tuple[int, int, int, int]]]:
    """Return any 4-connected same-color opaque component of size 1 (1px noise guard)."""
    w, h = im.size
    px = im.load()
    seen = [[False] * w for _ in range(h)]
    singles: list[tuple[int, int, tuple[int, int, int, int]]] = []
    for y in range(h):
        for x in range(w):
            c = px[x, y]
            if c[3] == 0 or seen[y][x]:
                continue
            q = deque([(x, y)])
            seen[y][x] = True
            comp = [(x, y)]
            while q:
                cx, cy = q.popleft()
                for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                    if 0 <= nx < w and 0 <= ny < h and not seen[ny][nx] and px[nx, ny] == c:
                        seen[ny][nx] = True
                        q.append((nx, ny))
                        comp.append((nx, ny))
            if len(comp) == 1:
                singles.append((x, y, c))
    return singles


def _check_enclosed_holes(im: Image.Image) -> list[tuple[int, int]]:
    """Return any transparent pixel not 4-connected to the canvas border."""
    w, h = im.size
    px = im.load()
    ext = [[False] * w for _ in range(h)]
    q: deque[tuple[int, int]] = deque()
    for x in range(w):
        for y in (0, h - 1):
            if px[x, y][3] == 0 and not ext[y][x]:
                ext[y][x] = True
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if px[x, y][3] == 0 and not ext[y][x]:
                ext[y][x] = True
                q.append((x, y))
    while q:
        cx, cy = q.popleft()
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 0 <= nx < w and 0 <= ny < h and not ext[ny][nx] and px[nx, ny][3] == 0:
                ext[ny][nx] = True
                q.append((nx, ny))
    holes: list[tuple[int, int]] = []
    for y in range(h):
        for x in range(w):
            if px[x, y][3] == 0 and not ext[y][x]:
                holes.append((x, y))
    return holes


def build_sprite() -> Image.Image:
    if len(GRID) != 64:
        raise ValueError(f"Expected 64 rows, got {len(GRID)}")
    pal_data = json.loads(PALETTE_JSON.read_text(encoding="utf-8"))
    allowed = {
        (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
        for h in pal_data["colors"]
    }

    im = Image.new("RGBA", (32, 64), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(GRID):
        if len(row) != 32:
            raise ValueError(f"Row {y:02d} length is {len(row)}, expected 32: {row!r}")
        for x, ch in enumerate(row):
            rgba = SYMBOL_TO_RGBA[ch]
            if rgba[3] == 255 and rgba[:3] not in allowed:
                raise ValueError(f"Color {rgba[:3]} at ({x},{y}) not in locked palette")
            px[x, y] = rgba
    return im


def main() -> None:
    im = build_sprite()
    singles = _check_components(im)
    holes = _check_enclosed_holes(im)
    if singles:
        raise AssertionError(f"Found 1px isolated component(s): {singles}")
    if holes:
        raise AssertionError(f"Found enclosed transparent pinhole(s): {holes}")
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    im.save(OUT_PNG, format="PNG")
    print(f"Wrote {OUT_PNG} ({im.size[0]}x{im.size[1]}) singles=0 holes=0")


if __name__ == "__main__":
    main()
