#!/usr/bin/env python3
"""Blank-slate 32x32 pixel-art generator for wf-w03-fungi-hearty-truffle.

Sculpts a crystal-clear 3/4 cluster of 3 plump multi-lobed dark-brown/umber
woodland truffle mushrooms:
  1. Large main bulbous multi-lobed truffle cap (x=08..23, y=05..17) with warm
     tan/amber top-left 3/4 dome lobe highlights, downward-convex 3/4 front lip,
     and stout pale cream stalk visible underneath (y=18..24).
  2. Smaller front-left companion truffle staggered forward in 3/4 depth
     (x=04..12, y=14..25).
  3. Smaller back-right companion truffle staggered deeper in 3/4 depth
     (x=19..28, y=11..23).
All three emerge from an elliptical mossy oak-root soil bed with a curved 2px
grounded contact shadow (no straight horizontal bar, zero 1px blotches).
100% locked to fable-city.json palette.
"""

from pathlib import Path
from PIL import Image

OUT_PATH = (
    Path(__file__).resolve().parent
    / "pieces"
    / "wf-w03-fungi-hearty-truffle.png"
)

# Palette tokens strictly from harness/object-gen-v2/palettes/fable-city.json
PAL = {
    ".": (0, 0, 0, 0),
    # Curved 2px grounded contact shadow (ink)
    "s": (0x1A, 0x12, 0x26, 255),  # ink[0] #1a1226
    "z": (0x2B, 0x20, 0x3F, 255),  # ink[1] #2b203f
    # Truffle cap ramp (wood + cedar)
    "k": (0x1E, 0x14, 0x20, 255),  # wood[0] #1e1420 deep under-cap rim / bottom-right contour
    "d": (0x33, 0x20, 0x2A, 255),  # wood[1] #33202a dark sel-out / deep lobe crease
    "u": (0x4A, 0x2E, 0x2C, 255),  # wood[2] #4a2e2c open top-left sel-out & cap shadow
    "b": (0x63, 0x3F, 0x2E, 255),  # wood[3] #633f2e dark umber lower lobe / crease
    "m": (0x7E, 0x55, 0x36, 255),  # wood[4] #7e5536 rich brown cap midtone
    "t": (0x9B, 0x6F, 0x44, 255),  # wood[5] #9b6f44 warm amber-brown upper 3/4 dome
    "a": (0xB8, 0x8C, 0x5C, 255),  # wood[6] #b88c5c warm tan dome lobe plane
    "h": (0xD2, 0xAC, 0x78, 255),  # cedar[5] #d2ac78 warm amber-tan top-left highlight cluster
    # Pale cream mushroom stalks (cream)
    "w": (0xF2, 0xE8, 0xC4, 255),  # cream[5] #f2e8c4 bright lit cream stalk
    "c": (0xE4, 0xD6, 0xA8, 255),  # cream[4] #e4d6a8 cream stalk mid-lit
    "v": (0xCD, 0xBD, 0x92, 255),  # cream[3] #cdbd92 cream stalk cast/side shade
    "y": (0xAB, 0x9A, 0x78, 255),  # cream[2] #ab9a78 under-cap stalk cast lip
    "q": (0x85, 0x74, 0x66, 255),  # cream[1] #857466 stalk shadow contour
    # Elliptical mossy oak-root soil bed (moss + soil)
    "l": (0x98, 0xA8, 0x5E, 255),  # moss[4] #98a85e bright top-left moss highlight
    "g": (0x76, 0x86, 0x44, 255),  # moss[3] #768644 lit moss cluster
    "f": (0x56, 0x64, 0x32, 255),  # moss[2] #566432 mid forest moss
    "e": (0x3A, 0x45, 0x26, 255),  # moss[1] #3a4526 dark moss sel-out
    "r": (0x7E, 0x5C, 0x44, 255),  # soil[3] #7e5c44 lit curved oak-root ridge
    "o": (0x60, 0x40, 0x34, 255),  # soil[2] #604034 mid oak-root / woodland humus
    "n": (0x44, 0x28, 0x2A, 255),  # soil[1] #44282a dark humus soil
    "p": (0x2A, 0x1A, 0x24, 255),  # soil[0] #2a1a24 bottom soil edge contour
}

GRID = [
    "................................",  # 00
    "................................",  # 01
    "................................",  # 02
    "................................",  # 03
    "................................",  # 04
    "...........uuuuu................",  # 05  main crown upper-left lobe top
    ".........uutaaatuuuuu...........",  # 06  multi-lobed crown (left+right lobes)
    "........utahhhhattaatud.........",  # 07  warm tan/amber 3/4 dome lobe highlights
    "........uahhhhaamtaatmmud.......",  # 08  smooth 2-5px lobe highlight clusters
    ".......uutaattmmbmtttmmmbd......",  # 09  soft umber crease between upper & front lobes
    ".......uttaammmmmttttmmmbbd.....",  # 10  plump front-center 3rd lobe swells forward
    ".......utttmmmmbbmmmmmmmbbduuu..",  # 11  back-right companion crown (x=26..28)
    ".......ummmmmbbbbmmmmmbbduaatud.",  # 12  back-right top-left amber highlight
    "........ummbbbbbbmmmmbbduhaatmd.",  # 13  back-right plump dome (x=24..30)
    ".....uuuuubbbbbbbbbbbbkduaaatmb.",  # 14  front-left crown (x=05..09) + main lower belly
    "....utaaaudbbbbbbbbbbbkddmmtmmb.",  # 15  main cap rounds smoothly down to front rim
    "....uhhhatmdukkbbbbbbkkdummmbbk.",  # 16  main cap sides curve down (\_/)
    "....uhhaatmmbdukkkkkkkkdumbbbbk.",  # 17  main convex front lip overhangs stalk
    "....utaatmmmbbqyyyvvvqddubbbbbk.",  # 18  stout pale cream main stalk + back-right belly
    "....ummmmmmbbdqwwwcccvqdukkkkkk.",  # 19  back-right convex cap rim overhangs stalk
    "...eeubbbbbkkfqwwwcccvqeqwwcvqk.",  # 20  front-left cap sides + mossy back bed
    "..egllukkkkkkfgwwwcccvqggwwcvqk.",  # 21  front-left convex front lip (\_/)
    "..egllfqyvvvqffwwwccvvqggfcvvqno",  # 22  front-left cream stalk emerges + right root
    "..effgfqwwccqffwwccvvqqfgfrrronp",  # 23  3 cream stalks rooted in mossy oak-root bed
    "..effffqwwcvqrrrccvvqqoffrrrnnpz",  # 24  main stalk base flares into curved oak-root
    "...eppfqccvqrrrrooooonnnoopppszz",  # 25  front-left stalk base + rising right ellipse
    "....eppnnnnrrrooonnnnnpppppssz..",  # 26  curved oak-root humus contour
    ".....zssppppnnnnnppppppssszz....",  # 27  curved 2px grounded shadow follows ellipse
    ".......zzsssppppppppssszzz......",  # 28  2px grounded shadow curves around front-center
    "..........zzzssssssszzz.........",  # 29  smooth elliptical shadow bottom arc
    "................................",  # 30
    "................................",  # 31
]


def main() -> None:
    assert len(GRID) == 32, f"Expected 32 rows, got {len(GRID)}"
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(GRID):
        assert len(row) == 32, f"Row {y} length {len(row)} != 32"
        for x, ch in enumerate(row):
            px[x, y] = PAL[ch]

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT_PATH)
    print(f"Wrote {OUT_PATH} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
