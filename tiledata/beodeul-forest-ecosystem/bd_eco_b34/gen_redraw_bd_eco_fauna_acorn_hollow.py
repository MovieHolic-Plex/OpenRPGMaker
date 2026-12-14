#!/usr/bin/env python3
"""Blank-slate fresh 3/4 redraw for bd-eco-fauna-acorn-hollow (32x32 px = 2x2 tiles).

Sculpts a natural 45-deg top-down 3/4 U-shaped mossy slate-boulder & oak-root
squirrel cache locked 100% to palette_oak_ecosystem_24.json:
- Broad 8-9px deep sunlit 3/4 mossy slate-rock top plane wrapping back, left, and right
- Continuous shadowed inner north cliff wall (y=12..13) dropping into a wide foreshortened
  oval 3/4 bowl depression (x=08..23, y=12..21), bounded in front by a sunlit 3/4 low stone
  and moss sill + vertical front rock wall (y=21..27)
- Gnarled brown oak surface root curving diagonally over the left boulder shoulder and
  forking into two root toes clutching the left slate rock flank
- 4 varied-angle chunky ~5x6px acorns nestled inside the bowl in an asymmetric organic heap
  (staggered X and Y centers, each with dark-brown scaly cupule cap + sunlit golden-amber nut)
- 1 spilled acorn lying on the lush front-right moss apron (x=18..23, y=24..27)
- Opaque 2px grounded base contact shadow at y=28..29, open top-left sel-out, zero #000000
"""

from pathlib import Path
from PIL import Image

OUT_PATH = (
    Path(__file__).resolve().parent / "pieces" / "bd-eco-fauna-acorn-hollow.png"
)

PALETTE = {
    "..": (0, 0, 0, 0),
    # Moss / Foliage ramp (6)
    "M5": (0x94, 0xB3, 0x53, 255),  # #94b353 sunlit chartreuse moss
    "M4": (0x58, 0x79, 0x37, 255),  # #587937 mid-light olive moss
    "M3": (0x36, 0x63, 0x24, 255),  # #366324 mid lush green moss
    "M2": (0x25, 0x4D, 0x2C, 255),  # #254d2c shaded deep moss
    "M1": (0x13, 0x31, 0x20, 255),  # #133120 dark pine moss shadow
    "M0": (0x07, 0x1D, 0x1B, 255),  # #071d1b deepest forest ink / 2px ground shadow
    # Oak Bark / Cupule Cap ramp (4)
    "B3": (0x96, 0x70, 0x42, 255),  # #967042 sunlit tan root ridge
    "B2": (0x70, 0x50, 0x2E, 255),  # #70502e mid brown bark / sunlit cupule cap
    "B1": (0x4C, 0x36, 0x20, 255),  # #4c3620 shaded dark bark / cupule cap body
    "B0": (0x2E, 0x20, 0x16, 255),  # #2e2016 deepest bark contour / cap rim / nest shadow
    # Mossy Slate Boulder Stone ramp (5)
    "S4": (0xD9, 0xD2, 0xBE, 255),  # #d9d2be bright sunlit warm-pale slate top plane
    "S3": (0xB4, 0xC8, 0xB0, 255),  # #b4c8b0 sunlit sage-slate top plane
    "S2": (0x92, 0x94, 0x91, 255),  # #929491 mid cool-grey slate bevel / upper facet
    "S1": (0x6F, 0x7C, 0x78, 255),  # #6f7c78 shaded vertical slate rock face
    "S0": (0x2B, 0x39, 0x34, 255),  # #2b3934 deep slate crevice / bowl overhang shadow
    # Golden-Amber Acorn Nut ramp (3 from fungi warm amber)
    "A3": (0xFF, 0xF0, 0xC0, 255),  # #fff0c0 sunlit cream-gold nut specular highlight
    "A2": (0xDC, 0x9F, 0x5C, 255),  # #dc9f5c warm golden-amber nut body
    "A1": (0xA2, 0x5A, 0x30, 255),  # #a25a30 rich russet-amber shaded nut underside
}

# 32x32 explicit pixel grid (each row has 32 two-char tokens)
GRID_ROWS = [
    # 00..04: top transparent margin
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 00
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 01
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 02
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 03
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 04
    # 05..12: broad 8px-deep sunlit 3/4 mossy slate-boulder top plane wrapping back, left, & right
    ".. .. .. .. .. .. .. .. .. .. M5 M5 M4 M4 S4 S4 S4 S3 M4 M5 M4 .. .. .. .. .. .. .. .. .. .. ..",  # 05
    ".. .. .. .. .. .. .. M4 M5 M5 M5 M4 M4 M3 M3 S4 S4 S4 M4 M5 M4 M3 S3 S2 .. .. .. .. .. .. .. ..",  # 06
    ".. .. .. .. .. M4 M5 M5 M4 M4 M3 M3 M4 M3 M2 S3 S4 S4 S3 M3 M3 M2 S4 S3 S2 S2 .. .. .. .. .. ..",  # 07
    ".. .. .. .. M4 M4 M4 M3 M3 M2 M2 S3 M3 M2 S3 S3 S3 S4 S4 S3 S2 S3 S4 S4 S3 S2 S1 .. .. .. .. ..",  # 08
    ".. .. .. B2 B3 B2 M3 M2 M2 S3 S4 S4 S3 S3 S3 S4 S4 S4 S3 S3 S3 S3 S3 S4 S3 S2 S1 S1 .. .. .. ..",  # 09
    ".. .. B2 B3 B3 B2 B1 S3 S4 S4 S4 S3 S3 S2 S2 S3 S3 S3 S3 S3 S4 S4 S3 S3 M4 M4 M3 S1 S1 .. .. ..",  # 10
    ".. .. B1 B2 B3 B3 B2 B0 S3 S4 S3 S2 S2 S1 S1 S1 S1 S2 S2 S2 S3 S4 S3 M5 M5 M4 M3 M2 S1 .. .. ..",  # 11
    ".. .. .. B1 B2 B3 B3 B2 B0 S2 S1 S0 S0 S0 S0 S0 S0 S0 S0 S1 S2 S3 S4 S3 M5 M4 M3 M2 M1 .. .. ..",  # 12
    # 13..21: recessed 3/4 oval bowl depression (x=08..23, y=12..21) with 4 staggered varied-angle acorns:
    #   Acorn 1 (left-back x=09..12, y=13..18, tilted down-right: cap top-left, nut x=10..12, y=15..18)
    #   Acorn 2 (center-back x=14..19, y=13..16, horizontal-right: cap x=14..16, nut x=17..19)
    #   Acorn 3 (right-mid x=19..23, y=16..20, tilted down-left: cap top-right x=21..23, nut x=19..22)
    #   Acorn 4 (front-center x=13..18, y=17..21, horizontal-left: cap right x=16..18, nut x=13..16)
    ".. .. .. S3 B1 B2 B3 B2 B0 B2 B2 B1 S0 S0 B2 B2 B0 A3 A3 S0 S1 S2 S3 S4 S4 S3 M3 M2 M1 .. .. ..",  # 13
    ".. .. S3 S3 S2 B1 B3 B3 B1 B2 B1 B1 B0 S0 B1 B1 B0 A2 A2 A2 S0 S1 S3 S4 S4 S3 S2 M2 M1 .. .. ..",  # 14
    ".. .. S3 S2 B2 B3 B3 B2 B1 B0 A3 A3 B0 B0 B1 B0 B0 A2 A2 A1 S0 S1 S2 S3 S4 S3 S2 S1 S0 .. .. ..",  # 15
    ".. .. S2 B2 B3 B2 B1 B2 B2 B0 A2 A2 A2 B0 B0 B0 B0 A1 A1 B0 B0 B2 B2 S2 S3 S3 S2 S1 S1 S0 .. ..",  # 16
    ".. .. B2 B3 B2 B1 S2 B2 B3 B1 A2 A2 A1 B0 B0 B0 B2 B2 B0 A3 A3 B2 B1 B1 S3 S3 S2 S1 S1 S0 .. ..",  # 17
    ".. .. B2 B3 B1 S2 S2 S1 B2 B1 B0 A1 A1 A3 A3 B0 B2 B1 B0 A2 A2 A2 B0 B1 S3 S2 S2 S1 S0 S0 .. ..",  # 18
    ".. .. B2 B1 B0 S2 S1 S1 B2 B1 S0 B0 B0 A2 A2 A2 B1 B1 B0 A2 A2 A1 B0 S1 S2 S2 S1 S1 S0 S0 .. ..",  # 19
    ".. .. B1 B1 B0 S1 S1 S0 B2 B1 S1 S1 B0 A2 A2 A1 B0 B0 B0 B0 A1 A1 S1 S2 S2 S1 S1 S0 S0 .. .. ..",  # 20
    # 21..27: 3/4 sunlit front stone-and-moss basin rim + front rock wall + front moss apron + 1 spilled acorn
    ".. .. B1 B0 S1 S1 S0 B2 B1 S2 S3 S3 S2 A1 A1 A1 S3 S3 S2 M4 M5 M5 S3 S2 S2 S1 S1 S0 S0 .. .. ..",  # 21
    ".. .. B1 B0 S1 S0 S0 B1 B1 S2 S3 S3 S3 S3 S2 S3 S3 S2 M4 M5 M5 M4 M3 S2 S1 S1 S1 S0 S0 .. .. ..",  # 22
    ".. .. B0 B0 S0 S0 .. B1 B0 S1 S2 S2 S2 S2 S2 M4 M5 M5 M4 M4 M3 M3 M2 S1 S1 S0 S0 S0 .. .. .. ..",  # 23
    ".. .. .. B0 B0 .. .. B1 B0 S1 S1 S1 S1 S1 M3 M4 M5 M4 B2 B1 B0 A3 A3 M3 M2 S1 S0 S0 .. .. .. ..",  # 24
    ".. .. .. .. .. .. .. B1 B0 S0 S1 S1 S0 M2 M3 M4 M3 M3 B2 B1 B0 A2 A2 A2 M2 M1 S0 .. .. .. .. ..",  # 25
    ".. .. .. .. .. .. .. B0 B0 .. S0 S0 S0 M1 M2 M3 M2 M2 B0 B0 B0 A2 A1 A1 M2 M1 S0 .. .. .. .. ..",  # 26
    ".. .. .. .. .. .. .. .. B0 B0 .. .. S0 M1 M1 M2 M2 M1 M1 M1 B0 A1 A1 M1 M1 M1 .. .. .. .. .. ..",  # 27
    # 28..29: opaque 2px grounded base contact shadow
    ".. .. .. .. .. .. M0 M0 M0 M0 M0 M0 M0 M0 M0 M0 M0 M0 M0 M0 M0 M0 M0 M0 M0 M0 .. .. .. .. .. ..",  # 28
    ".. .. .. .. .. .. .. .. M0 M0 M0 M0 M0 M0 M0 M0 M0 M0 M0 M0 M0 M0 M0 M0 .. .. .. .. .. .. .. ..",  # 29
    # 30..31: bottom transparent margin
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 30
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 31
]


def build_image() -> Image.Image:
    assert len(GRID_ROWS) == 32, f"Expected 32 rows, got {len(GRID_ROWS)}"
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    for y, row_str in enumerate(GRID_ROWS):
        tokens = row_str.split()
        assert len(tokens) == 32, f"Row {y} has {len(tokens)} tokens, expected 32"
        for x, tok in enumerate(tokens):
            assert tok in PALETTE, f"Unknown token {tok!r} at ({x}, {y})"
            rgba = PALETTE[tok]
            assert rgba[:3] != (0, 0, 0) or rgba[3] == 0, f"Pure black at ({x}, {y})"
            px[x, y] = rgba

    return img


def main() -> None:
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    img = build_image()
    img.save(OUT_PATH, format="PNG")
    print(f"Saved {OUT_PATH} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
