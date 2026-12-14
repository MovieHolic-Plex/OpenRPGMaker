#!/usr/bin/env python3
"""Standalone blank-slate 3/4 pixel-art generator for wf-w03-tree-gerudo-date (48x64).

Sculpts an asymmetric 3/4 Gerudo desert oasis date palm (Phoenix dactylifera):
- Sturdy palm trunk with a gentle organic curve and cylindrical 45-deg top-left
  shading across staggered overlapping 3/4 diamond leaf-scar plates.
- 8 asymmetric layered 3/4 feather fronds with distinct sky V-notches, sunlit
  rachis ridges, foreshortened forward-arching 3/4 center frond, and chunky
  2-4px leaflet clusters (zero symmetrical starburst, zero solid dome blobs).
- 2 asymmetric multi-clump golden-amber date bunches tucked beneath the crown
  (lush lower front-left cluster + smaller higher right cluster).
- Elliptical 3/4 sandy-mossy stone & root mound with opaque 2px base shadow.
- 100% locked to fable-city.json palette, open top-left sel-out, zero #000000.
"""

from pathlib import Path
from PIL import Image

WIDTH = 48
HEIGHT = 64

# 100% locked to harness/object-gen-v2/palettes/fable-city.json
PALETTE = {
    ".": (0, 0, 0, 0),
    # Foliage ramp (foliage[6..1])
    "L": (0xA4, 0xD4, 0x68, 255),  # #a4d468 foliage[6] sun crest highlight
    "g": (0x73, 0xB8, 0x3E, 255),  # #73b83e foliage[5] lit upper leaflet plane
    "G": (0x4B, 0x8C, 0x3C, 255),  # #4b8c3c foliage[4] mid frond body
    "m": (0x2F, 0x6A, 0x36, 255),  # #2f6a36 foliage[3] shaded/back frond mid
    "d": (0x20, 0x4C, 0x2C, 255),  # #204c2c foliage[2] deep underside pinnae
    "k": (0x16, 0x34, 0x28, 255),  # #163428 foliage[1] foliage dark sel-out
    # Golden-amber date clusters (yellow[4], orange[4..1])
    "Y": (0xEC, 0xD0, 0x60, 255),  # #ecd060 yellow[4] bright sun-kissed date glint
    "y": (0xE8, 0xA4, 0x48, 255),  # #e8a448 orange[4] warm honey-gold lit dates
    "o": (0xD0, 0x7A, 0x2C, 255),  # #d07a2c orange[3] rich amber mid dates
    "O": (0xA8, 0x54, 0x20, 255),  # #a85420 orange[2] russet-amber shaded dates
    "r": (0x78, 0x34, 0x20, 255),  # #783420 orange[1] deep date cluster crevice
    # Palm trunk diamond plates & roots (cedar[5..3], wood[3..1])
    "H": (0xD2, 0xAC, 0x78, 255),  # #d2ac78 cedar[5] sunlit diamond top-left bevel
    "c": (0xB8, 0x8E, 0x5C, 255),  # #b88e5c cedar[4] warm tan-ochre lit left plane
    "C": (0x9A, 0x70, 0x48, 255),  # #9a7048 cedar[3] mid brown trunk center
    "w": (0x63, 0x3F, 0x2E, 255),  # #633f2e wood[3] diagonal scar groove / core shade
    "W": (0x4A, 0x2E, 0x2C, 255),  # #4a2e2c wood[2] dark shaded right trunk plane
    "x": (0x33, 0x20, 0x2A, 255),  # #33202a wood[1] wood dark sel-out contour
    # 3/4 sandy sandstone & desert earth mound (cream[3], soil[5..1])
    "s": (0xCD, 0xBD, 0x92, 255),  # #cdbd92 cream[3] sunlit sandstone boulder top
    "e": (0xB8, 0x9A, 0x78, 255),  # #b89a78 soil[5] warm sandy top bevel
    "E": (0x9C, 0x7A, 0x5A, 255),  # #9c7a5a soil[4] mid sandy mound top/front
    "t": (0x7E, 0x5C, 0x44, 255),  # #7e5c44 soil[3] shaded sandstone/earth bevel
    "T": (0x60, 0x40, 0x34, 255),  # #604034 soil[2] dark earth lower lip
    "u": (0x44, 0x28, 0x2A, 255),  # #44282a soil[1] deep base contour lip
    # Grounded 2px contact shadow (ink[0])
    "S": (0x1A, 0x12, 0x26, 255),  # #1a1226 ink[0] opaque 2px grounded shadow
}

# 48 columns x 64 rows hand-sculpted 3/4 pixel grid (clean 2px side margins x=2..45)
#         012345678901234567890123456789012345678901234567
GRID = [
    "................................................",  # 00
    "................................................",  # 01
    "................................................",  # 02
    ".........................gggGG..................",  # 03 B2 off-center apex (x=25..29)
    ".......................ggggGGGGm................",  # 04 B2 upper feather arch
    ".............gggGG....gggGGGGmmm....ggGG........",  # 05 B1 left + B2 center + B3 right
    "...........ggggGGGGd..ggGGGGGmmmd.gggGGGGm......",  # 06 3 distinct back fronds w/ V-gaps
    ".........ggggGGGGmmddggLLLGGGmmddgggGGGGGmmm....",  # 07 crown spear catches top-left sun
    "........ggGGGGmmmmddkkLLLLGGGkddggGGGGmmmmddd...",  # 08 deep interior pocket behind heart
    "........GGmmdd.gggLLLggLLLLGGkkgGGGGGGmmmmmddk..",  # 09 sky gap under B1; M1 rises front
    "........ddkk.gggggLLLLLLLLGGGGGggGGGGmmmdddkkk..",  # 10 B1 tip ends; M1 & M2 crests start
    "...........ggggggLLLLLLGGGLLLLGggggGGGGGmm...kk.",  # 11 B3 right tip separates cleanly!
    ".........gggggggLLLLggGGGLLLLLLgggggGGGGGGmm....",  # 12 M2 sweeps out right w/ lit spine
    ".......gggggggLLLggggGGGLLLLLLGGdggggGGGGGGmmm..",  # 13 F1 3/4 front frond arches forward
    ".....ggggggggggGGGGGGddLLLLggggGdgggGGGGGGGmmmm.",  # 14 stepped 3/4 crown top planes
    "....ggggggGGGGGGmmmmddLLLgggggGGddkgGGGGGmmmmdd.",  # 15 serrated leaflet clusters
    "...ggggGGGGGGmmmmdddkk.ggggGGGmmddkkgGGGGmmmmdd.",  # 16 F1 overhangs crown center
    "..gggGGGGGmmmdddkk..gggGGgggGGGddkkoOgGGGmmmddk.",  # 17 M4 shoulder + high right stalk
    "..ggGGGmmmddkkk...gggGGGGgGGGddkkyyoOOgGGGm.ddk.",  # 18 right date bunch starts higher!
    "..GGGmmddkk.....gggGGGGGddkkyyodkyyooOgGGGmm.kk.",  # 19 left golden stalk + M2 tip ends
    "..GGddkk.......gggGGGGmdkkYYyyooWxyooOrgGGGmm...",  # 20 shaded trunk top + right dates
    "...dkk........ggGGGGGmdkYYYyyoOoWxooOrrgGGGmmm..",  # 21 textured multi-clump drupelets
    ".............ggGGGGmddk.YYyyooOrrWxxOrr.GGGGmmm.",  # 22 trunk edge visible between dates!
    "............ggGGGGmddk..yyooOYYyyWWxxrr.GGGmmmm.",  # 23 2nd sub-clump glint on left dates
    "...........ggGGGmmddk...yooOyyooCCWWxx...GGmmmm.",  # 24 right bunch finished (y=24)
    "..........ggGGGmmddk....ooOrooOOHcwwWxx..GGmmmd.",  # 25 left bunch hangs lower over trunk
    ".........gGGGGmmddk.....OOrr.oOHHccwWWx..Gmmmdd.",  # 26 distinct hanging date strands
    ".........GGGmmddkk.......rr.OOrrHccwwWxx..mmmdd.",  # 27 sunlit left trunk emerges cleanly
    "........GGGmmddk............OOrrHcccCWWx..mmmdd.",  # 28 lower date strand tip
    "........GGmddkk..............rr.cccCCwWxx..mmdd.",  # 29 left date bunch ends (y=29)
    "........Gmddk..................HHcccCwWWx...mdd.",  # 30 sturdy trunk curves gently left
    ".........mdkk..................HcccCCwwWx...ddk.",  # 31 M4 left frond winds down
    ".........dkk...................ccCCwwWWxx....dk.",  # 32 M4 ends at y=32
    "..............................cccCwwwWWx.....kk.",  # 33 M3 right frond ends lower (y=33)
    ".............................HHcccCCWWxx........",  # 34 staggered 3/4 diamond course 1
    ".............................HcccCCwWWx.........",  # 35 cylindrical 45-deg shading
    ".............................ccCCwwWWxx.........",  # 36 diagonal scar groove
    "............................cccCwwwWWx..........",  # 37 overlapping petiole step-out
    "...........................HHcccCCWWxx..........",  # 38 diamond plate course 2
    "...........................HcccCCwWWx...........",  # 39 open top-left cedar[5..4] edge
    "...........................ccCCwwWWxx...........",  # 40 3-6px stepped bark facets
    "..........................cccCwwwWWx............",  # 41 gentle mid-lower curve bow
    "..........................HHcccCCWWx............",  # 42 diamond plate course 3
    "..........................HcccCCwWxx............",  # 43 warm tan-ochre -> mid -> darkwood
    "..........................ccCCwwWWxx............",  # 44 zero 1px hash noise
    "..........................ccCwwwWWx.............",  # 45 curved 3/4 under-plate groove
    "..........................HHccCCWWxx............",  # 46 counter-flare toward root mound
    "..........................HcccCCwWxx............",  # 47 diamond plate course 4
    "...........................ccCCwwWWxx...........",  # 48 lower trunk thickens to 9px
    "...........................ccCwwwWWxx...........",  # 49 sturdy oasis base shaft
    "...........................HHccCCWWxx...........",  # 50 diamond plate course 5
    "...........................HcccCCwWWxx..........",  # 51 root collar flares into mound
    "....................eeEE...ccCCwwWWWxx.ggGG.....",  # 52 3/4 mound back rim + moss tuft
    "............sssee..eeEEEccHHccCCwwWWxxggGGGk....",  # 53 sunlit sandstone top + back moss
    "...........ssssseeeeEEEEcccHccCCwwWWWxxdGGddk...",  # 54 flat 3/4 boulder top plane
    ".........ggGsssseeeeEEEccCCcCCwwWWxWWxxddkkk....",  # 55 left moss + roots + right moss
    "........ggGGGttteeeEEEccCCwwCCwwWxwWWxxEEEtt....",  # 56 3 distinct root toes on mound
    "........ddGGddktttEEEEccCwwxCCwwxxwWxxttEEttTT..",  # 57 stepped 3/4 boulder/earth faces
    ".........ddkkkuttTTTeeEttxxxggGGddxttTTttTTtuu..",  # 58 front lip + low moss accent
    "..........SSSuuuTTTTTTttgggGGGddTTTuuuuuuuSSSS..",  # 59 mound front base + 2px shadow
    "...........SSSSSSSSSSSSSddkkkkddSSSSSSSSSSSSS...",  # 60 continuous 2px grounded shadow
    "..............SSSSSSSSSSSSSSSSSSSSSSSSSSS.......",  # 61 crisp 2px shadow bottom edge
    "................................................",  # 62
    "................................................",  # 63
]


def check_no_isolated_1px(grid: list[str]) -> None:
    """Verify every non-transparent pixel connects (8-way) to >=1 same-color neighbor."""
    isolates = []
    for y in range(HEIGHT):
        for x in range(WIDTH):
            ch = grid[y][x]
            if ch == ".":
                continue
            has_same = False
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if dx == 0 and dy == 0:
                        continue
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < HEIGHT and 0 <= nx < WIDTH and grid[ny][nx] == ch:
                        has_same = True
                        break
                if has_same:
                    break
            if not has_same:
                isolates.append((x, y, ch))
    if isolates:
        raise ValueError(f"Found isolated 1px speckles: {isolates}")


def build_image() -> Image.Image:
    if len(GRID) != HEIGHT:
        raise ValueError(f"Expected {HEIGHT} rows, got {len(GRID)}")
    for idx, row in enumerate(GRID):
        if len(row) != WIDTH:
            raise ValueError(f"Row {idx} length {len(row)} != {WIDTH}: {row!r}")

    check_no_isolated_1px(GRID)

    img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(GRID):
        for x, ch in enumerate(row):
            rgba = PALETTE[ch]
            if rgba[3] not in (0, 255):
                raise ValueError(f"Non-binary alpha at ({x},{y})")
            if rgba[:3] == (0, 0, 0) and rgba[3] != 0:
                raise ValueError(f"Pure black forbidden at ({x},{y})")
            px[x, y] = rgba
    return img


def main() -> None:
    out_path = (
        Path(__file__).resolve().parent / "pieces" / "wf-w03-tree-gerudo-date.png"
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img = build_image()
    img.save(out_path, format="PNG")
    print(f"Wrote {out_path} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
