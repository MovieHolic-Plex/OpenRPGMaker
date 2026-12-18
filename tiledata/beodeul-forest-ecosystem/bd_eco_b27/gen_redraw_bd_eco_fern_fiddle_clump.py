#!/usr/bin/env python3
"""Blank-slate fresh redraw of bd-eco-fern-fiddle-clump (16x16, 1x1 tile).

3/4 radial fan of 3 bold, cleanly separated coiled fiddlehead fern shoots
emerging outward from a compact dark mossy soil clump (y=10..14) with a 2px
grounded base contact shadow (y=13..14) and open top-left sel-out.
Locked 100% to palette_oak_ecosystem_24.json.
"""

from pathlib import Path
from PIL import Image

OUT_PATH = (
    Path(__file__).resolve().parent
    / "pieces"
    / "bd-eco-fern-fiddle-clump.png"
)

# Palette tokens locked 100% to palette_oak_ecosystem_24.json
PALETTE = {
    ".": (0, 0, 0, 0),
    "0": (0x07, 0x1D, 0x1B, 255),  # #071d1b deepest shadow / 2px grounded base shadow
    "1": (0x13, 0x31, 0x20, 255),  # #133120 dark forest shadow / inner curl spiral notch
    "2": (0x25, 0x4D, 0x2C, 255),  # #254d2c deep mossy green / shaded stem & moss clump
    "3": (0x36, 0x63, 0x24, 255),  # #366324 mid forest green / stem transition & moss tuft
    "4": (0x58, 0x79, 0x37, 255),  # #587937 warm lit green / lit 2px stem spine & curl tip
    "5": (0x94, 0xB3, 0x53, 255),  # #94b353 bright sunlit lime-green / top-left spiral crown
    "b": (0x4C, 0x36, 0x20, 255),  # #4c3620 warm dark peat-soil clod
    "d": (0x2E, 0x20, 0x16, 255),  # #2e2016 deep shaded root-soil clod
}

# 16x16 pixel grid:
# - Central-back tall curled spiral shoot: head x=06..10, y=02..05; 2px stem x=07..08, y=06..10
# - Left outward-arching curled head:      head x=01..04, y=05..08; 2px stem x=04..05, y=08..10
# - Right forward-arching curled head:     head x=11..14, y=06..09; 2px stem x=10..11, y=08..10
# - Compact dark mossy soil clump:         x=03..12, y=10..14 (2px base shadow at y=13..14)
GRID = [
    "................",  # y=00
    "................",  # y=01
    ".......555......",  # y=02  central-back sunlit spiral crown (open top-left sel-out)
    "......55144.....",  # y=03  central back arch + dark curl eye (8,3) + curled right rim
    "......54114.....",  # y=04  central L-shaped dark spiral notch (8..9,4) + curl tip (10,4)
    "..554.4422......",  # y=05  left sunlit crown | gap | central neck + tucked coil base
    ".5514..42..555..",  # y=06  left spiral eye   | 2px gap | central stem | 2px gap | right crown
    ".5114..42..5144.",  # y=07  left L-groove     | 2px gap | central stem | 2px gap | right curl eye + tip
    "..3342.31.44114.",  # y=08  left coil lip + 2px stem | central stem | right 2px stem + L-groove
    "....42.31.4222..",  # y=09  3 separated 2px radial stems + right tucked coil base
    "....32331332....",  # y=10  3 stems rooting into stepped mossy cushions
    "...3322112211...",  # y=11  compact dark mossy clump hummocks
    "....22bbdd11....",  # y=12  organic mossy lobes flanking dark peat-soil core
    "....000dd000....",  # y=13  rounded front soil clod + 2px grounded base shadow (row 1)
    ".....000000.....",  # y=14  2px grounded base contact shadow (row 2)
    "................",  # y=15
]


def build_sprite() -> Image.Image:
    assert len(GRID) == 16, f"Expected 16 rows, got {len(GRID)}"
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(GRID):
        assert len(row) == 16, f"Row {y} length {len(row)} != 16"
        for x, ch in enumerate(row):
            px[x, y] = PALETTE[ch]
    return img


def main() -> None:
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    img = build_sprite()
    img.save(OUT_PATH)
    print(f"Wrote {OUT_PATH} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
