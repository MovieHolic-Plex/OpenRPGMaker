#!/usr/bin/env python3
"""Standalone fresh redraw for bd-eco-fungi-chanterelle (32x32, 2x2 tiles).

Walkable 3/4 golden chanterelle mushroom patch (decal=True) on a low
foreshortened dark-green moss mat (x=04..28, y=14..28) with 5 staggered
golden-amber trumpet chanterelles:
  - 2 larger back trumpets (y=04..16)
  - 3 medium/small foreground trumpets (y=11..26)
Each mushroom has a wavy sunlit cream-gold 3/4 concave funnel top rim and
warm amber fluted underside tapering smoothly into its chunky 3px golden stem.
Locked 100% to palette_oak_ecosystem_24.json.
"""
from __future__ import annotations

from pathlib import Path
from PIL import Image

OUT_PATH = (
    Path(__file__).resolve().parent / "pieces" / "bd-eco-fungi-chanterelle.png"
)

PALETTE: dict[str, tuple[int, int, int, int]] = {
    ".": (0, 0, 0, 0),
    # Coherent 3-tone golden-amber chanterelle ramp + warm dark umber sel-out
    "C": (0xFF, 0xF0, 0xC0, 255),  # #fff0c0 sunlit cream-gold wavy funnel rim
    "G": (0xDC, 0x9F, 0x5C, 255),  # #dc9f5c warm golden-amber bowl & lit stem
    "A": (0xA2, 0x5A, 0x30, 255),  # #a25a30 warm amber fluted underside & throat
    "U": (0x4C, 0x36, 0x20, 255),  # #4c3620 warm dark umber right/occlusion sel-out
    # Low foreshortened dark-green forest moss mat (4 value steps, 2-5px clusters)
    "L": (0x58, 0x79, 0x37, 255),  # #587937 sunlit olive-moss highlight tuft
    "M": (0x36, 0x63, 0x24, 255),  # #366324 mid forest-moss cluster
    "D": (0x25, 0x4D, 0x2C, 255),  # #254d2c dark-green moss mat body
    "K": (0x13, 0x31, 0x20, 255),  # #133120 deep moss cast shadow & tucked crevice
}

# Low foreshortened dark-green moss mat anchored at (x0=4, y0=14), 25x15 -> x=04..28, y=14..28.
# Upper-right stays completely clear until y=18 (tucked under Fore-Right Trumpet #5),
# eliminating any ambiguous green lump at upper-right.
MOSS_MAT_X0 = 4
MOSS_MAT_Y0 = 14
MOSS_MAT: list[str] = [
    ".........MMDDD...........",  # y=14: low central moss bridge between back stems
    ".......MMMDDDDDD.........",  # y=15: central moss bed
    ".LLMMMMDDDDDDDDDD........",  # y=16: sunlit top-left moss tufts (x=05..06)
    "LLLMMMDDDDDDDDDDDDD......",  # y=17: open top-left moss edge (x=04)
    "LLMMMDDDDDDDDDDDDDDDDD...",  # y=18: moss tucked below #5 funnel
    "MMMMDDDDDDDDDDDDDDDDDDMM.",  # y=19: moss mat widening to x=27
    "MMDDDDLLLMMDDDDDDLLDDDDMM",  # y=20: full foreshortened width x=04..28
    ".DDDKKKLLMMMDDDDLLLDDDDDD",  # y=21: cast shadow K under #3 stem + lit cushions
    ".DDDKKKLLMMMMDDKKKMMDDDDD",  # y=22: rich 2-5px moss clusters
    "..DDDKKMMMMDDDDKKMMMKKKK.",  # y=23: cast shadow K under #5 stem root
    "...DDDDLLMMMDDDDDDKKKK...",  # y=24: stepped organic lower flank
    "....KKKDDDMMMDDDDKKKK....",  # y=25: stepped lower rim (no dark box shadow)
    "......KKKDDDDDDDDDDD.....",  # y=26: foreground moss under #4 stem root
    "........DDDMMKKKKDDD.....",  # y=27: cast shadow K under #4 stem root
    "..........DDDKKDDD.......",  # y=28: soft stepped bottom moss tuft
]

# Back-Left Large Trumpet #1 at (x0=6, y0=4): width 10 (x=06..15), height 12 (y=04..15)
TRUMPET_10_BACK_LEFT: list[str] = [
    ".CCCGGCCC.",  # y=04: wavy sunlit top rim
    "CCGGGGGGCG",  # y=05: 10px flared golden funnel
    "CGGAAAAGGA",  # y=06: concave amber funnel throat
    ".CCCCCCGA.",  # y=07: sunlit wavy front lip
    "..GGCCGAU.",  # y=08: center front wave dip + underside start
    "...GGGAAU.",  # y=09: warm golden-amber fluted taper
    "....GGAAU.",  # y=10: smooth taper into stem
    "....GGAU..",  # y=11: chunky 3px golden stem (x=10..12) + U sel-out
    "....GGAU..",  # y=12: chunky 3px golden stem
    "....GGAU..",  # y=13: chunky 3px golden stem
    "....GGAU..",  # y=14: stem rooting into moss
    ".....GAU..",  # y=15: rounded stem foot
]

# Back-Right Large Trumpet #2 at (x0=17, y0=5): width 9 (x=17..25), height 12 (y=05..16)
TRUMPET_9_BACK_RIGHT: list[str] = [
    ".CCCGGCC.",  # y=05: wavy sunlit top rim
    "CCGGGGGCG",  # y=06: 9px flared golden funnel
    "CGGAAAGGA",  # y=07: concave amber funnel throat
    ".CCCCCGA.",  # y=08: sunlit wavy front lip
    "..GCCGAU.",  # y=09: center front wave dip + underside start
    "..GGGAAU.",  # y=10: warm golden-amber fluted taper
    "...GGAAU.",  # y=11: smooth taper into stem
    "...GGAU..",  # y=12: chunky 3px golden stem (x=20..22) + U sel-out
    "...GGAU..",  # y=13: chunky 3px golden stem
    "...GGAU..",  # y=14: stem above #4/#5 occlusion
    "...AAUU..",  # y=15: warm amber/umber cast occlusion behind #4 & #5 rims
    "....AUU..",  # y=16: occluded root tucked behind #4 & #5
]

# Fore-Left Medium Trumpet #3 at (x0=4, y0=11): width 7 (x=04..10), height 10 (y=11..20)
TRUMPET_7_FORE_LEFT: list[str] = [
    ".CCGCC.",  # y=11: wavy sunlit top rim
    "CCGGGGA",  # y=12: 7px flared golden funnel
    "CGGAAGA",  # y=13: concave amber funnel throat
    ".CCCCGU",  # y=14: sunlit front lip + U right occlusion against #1 stem
    ".GGGAAU",  # y=15: upper warm amber fluted underside
    "..GGAAU",  # y=16: lower fluted taper into stem
    "..GGAU.",  # y=17: chunky 3px golden stem (x=06..08) + U sel-out
    "..GGAU.",  # y=18: chunky 3px golden stem
    "..GGAU.",  # y=19: chunky 3px golden stem in moss
    "...GAU.",  # y=20: rounded stem foot in dark moss shadow
]

# Fore-Right Small/Medium Trumpet #5 at (x0=22, y0=13): width 7 (x=22..28), height 10 (y=13..22)
TRUMPET_7_FORE_RIGHT: list[str] = [
    ".CCGCC.",  # y=13: wavy sunlit top rim
    "CCGGGGA",  # y=14: 7px flared golden funnel
    "CGGAAGA",  # y=15: concave amber funnel throat
    ".CCCCGA",  # y=16: sunlit wavy front lip
    ".GGGAAU",  # y=17: upper warm amber fluted underside
    "..GGAAU",  # y=18: lower fluted taper into stem
    "..GGAU.",  # y=19: chunky 3px golden stem (x=24..26) + U sel-out
    "..GGAU.",  # y=20: chunky 3px golden stem
    "..GGAU.",  # y=21: chunky 3px golden stem in moss
    "...GAU.",  # y=22: rounded stem foot in dark moss shadow
]

# Fore-Center Hero Trumpet #4 at (x0=12, y0=15): width 9 (x=12..20), height 12 (y=15..26)
TRUMPET_9_FORE_CENTER: list[str] = [
    ".CCCGGCC.",  # y=15: wavy sunlit top rim
    "CCGGGGGCG",  # y=16: 9px flared golden funnel
    "CGGAAAGGA",  # y=17: concave amber funnel throat
    ".CCCCCGA.",  # y=18: sunlit wavy front lip
    "..GCCGAU.",  # y=19: center front wave dip + underside start
    "..GGGAAU.",  # y=20: warm golden-amber fluted taper
    "...GGAAU.",  # y=21: smooth taper into stem
    "...GGAU..",  # y=22: chunky 3px golden stem (x=15..17) + U sel-out
    "...GGAU..",  # y=23: chunky 3px golden stem
    "...GGAU..",  # y=24: chunky 3px golden stem in moss
    "...GGAU..",  # y=25: stem base in moss
    "....GAU..",  # y=26: rounded stem foot in foreground moss
]


def stamp(grid: list[list[str]], sprite: list[str], x0: int, y0: int) -> None:
    for dy, row in enumerate(sprite):
        y = y0 + dy
        if not (0 <= y < 32):
            raise ValueError(f"y={y} out of 32x32 bounds")
        for dx, ch in enumerate(row):
            if ch == ".":
                continue
            x = x0 + dx
            if not (0 <= x < 32):
                raise ValueError(f"x={x} out of 32x32 bounds")
            grid[y][x] = ch


def build_sprite() -> Image.Image:
    grid = [["." for _ in range(32)] for _ in range(32)]

    # Painter's order from low moss ground mat to foreground hero chanterelle
    stamp(grid, MOSS_MAT, MOSS_MAT_X0, MOSS_MAT_Y0)
    stamp(grid, TRUMPET_10_BACK_LEFT, 6, 4)
    stamp(grid, TRUMPET_9_BACK_RIGHT, 17, 5)
    stamp(grid, TRUMPET_7_FORE_LEFT, 4, 11)
    stamp(grid, TRUMPET_7_FORE_RIGHT, 22, 13)
    stamp(grid, TRUMPET_9_FORE_CENTER, 12, 15)

    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    for y in range(32):
        for x in range(32):
            ch = grid[y][x]
            if ch not in PALETTE:
                raise ValueError(f"Unknown palette symbol {ch!r} at ({x}, {y})")
            px[x, y] = PALETTE[ch]
    return img


def main() -> None:
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    img = build_sprite()
    img.save(OUT_PATH, format="PNG")
    print(f"Wrote {OUT_PATH} ({img.width}x{img.height})")


if __name__ == "__main__":
    main()
