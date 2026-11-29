#!/usr/bin/env python3
"""
object-gen-v2 Carbon Medium 1-Pass generator — Wave 8: Interior Armory, Smithy & Barracks Props
Generates 6 1x RGBA PNGs into tiledata/ogv2-fallen-p2/pieces/ locked strictly to fable-city.json:
  1. fs-p2-hi-armor-bench.png    (32x32)
  2. fs-p2-hi-armor-stand.png    (16x32)
  3. fs-p2-hi-shield-wall.png    (32x32)
  4. fs-p2-hi-bow-rack.png       (32x32)
  5. fs-p2-hi-training-dummy.png (16x32)
  6. fs-p2-hi-grindstone.png     (16x16)
"""

import json
import os
import sys
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PALETTE_PATH = os.path.join(ROOT, "harness/object-gen-v2/palettes/fable-city.json")
OUT_DIR = os.path.join(ROOT, "tiledata/ogv2-fallen-p2/pieces")

with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    PAL_DATA = json.load(f)["ramps"]

ALLOWED_RGB = set()
for ramp_cols in PAL_DATA.values():
    for hx in ramp_cols:
        h = hx.lstrip("#")
        ALLOWED_RGB.add((int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)))


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    hx = PAL_DATA[ramp][idx].lstrip("#")
    return (int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16), 255)


def put(im: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), col)


def hline(im: Image.Image, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(im, x, y, col)


def vline(im: Image.Image, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        put(im, x, y, col)


def rect(im: Image.Image, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(im, x, y, col)


# ---------------------------------------------------------------------------
# 1. fs-p2-hi-armor-bench.png (32x32)
# Armory wooden gear bench holding two gleaming steel knight helms & folded
# crimson cloak/gauntlets neatly arranged on a warm 3/4 oak benchtop.
# ---------------------------------------------------------------------------
def build_armor_bench() -> Image.Image:
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Opaque ground contact shadows beneath timber legs
    hline(im, 4, 7, 24, C("asphalt", 0))
    hline(im, 25, 28, 24, C("asphalt", 0))
    put(im, 3, 22, C("asphalt", 0))
    put(im, 29, 22, C("asphalt", 0))

    # Recessed back legs (3/4 depth cue)
    for bx in (2, 28):
        vline(im, bx, 19, 21, C("darkwood", 0))
        vline(im, bx + 1, 19, 21, C("wood", 1))
        put(im, bx, 22, C("darkwood", 0))

    # Horizontal stretcher rail between front legs (matching fs-p0-bench-2)
    hline(im, 6, 15, 21, C("wood", 4))
    hline(im, 16, 25, 21, C("wood", 3))
    hline(im, 6, 25, 22, C("darkwood", 0))

    # Sturdy front timber legs
    # Left front leg (x=3..6, y=19..23)
    vline(im, 3, 19, 23, C("darkwood", 0))
    vline(im, 6, 19, 23, C("darkwood", 0))
    put(im, 4, 19, C("wood", 2))
    put(im, 5, 19, C("wood", 1))
    put(im, 4, 20, C("cedar", 4))
    put(im, 5, 20, C("wood", 4))
    put(im, 4, 21, C("wood", 5))
    put(im, 5, 21, C("wood", 3))
    put(im, 4, 22, C("wood", 4))
    put(im, 5, 22, C("wood", 2))
    hline(im, 3, 6, 23, C("darkwood", 0))

    # Right front leg (x=25..28, y=19..23)
    vline(im, 25, 19, 23, C("darkwood", 0))
    vline(im, 28, 19, 23, C("darkwood", 0))
    put(im, 26, 19, C("wood", 2))
    put(im, 27, 19, C("wood", 1))
    put(im, 26, 20, C("wood", 4))
    put(im, 27, 20, C("wood", 3))
    put(im, 26, 21, C("wood", 4))
    put(im, 27, 21, C("wood", 2))
    put(im, 26, 22, C("wood", 3))
    put(im, 27, 22, C("wood", 1))
    hline(im, 25, 28, 23, C("darkwood", 0))

    # Warm 3/4 oak benchtop (x=1..30, y=10..19)
    hline(im, 2, 29, 10, C("darkwood", 0))
    vline(im, 1, 11, 18, C("darkwood", 0))
    vline(im, 30, 11, 18, C("darkwood", 0))

    # Top back bevel (y=11)
    hline(im, 2, 9, 11, C("cedar", 6))
    hline(im, 10, 21, 11, C("cedar", 5))
    hline(im, 22, 29, 11, C("cedar", 4))

    # Upper oak plank (y=12..13)
    for y in (12, 13):
        for x in range(2, 30):
            if x < 9:
                col = C("cedar", 5) if (x + y) % 5 != 0 else C("cedar", 4)
            elif x < 21:
                col = C("cedar", 4) if (x + y) % 6 != 0 else C("wood", 5)
            else:
                col = C("wood", 5) if (x + y) % 5 != 0 else C("wood", 4)
            put(im, x, y, col)

    # Center plank join seam & dowels (y=14)
    hline(im, 2, 20, 14, C("wood", 3))
    hline(im, 21, 29, 14, C("wood", 2))
    for dx in (3, 28):
        put(im, dx, 13, C("wood", 2))
        put(im, dx, 15, C("wood", 2))

    # Front oak plank (y=15..16)
    for y in (15, 16):
        for x in range(2, 30):
            if x < 10:
                col = C("cedar", 5) if y == 15 else C("cedar", 4)
            elif x < 22:
                col = C("cedar", 4) if y == 15 else C("wood", 5)
            else:
                col = C("wood", 5) if y == 15 else C("wood", 4)
            put(im, x, y, col)

    # Front top lip highlight (y=17)
    hline(im, 2, 11, 17, C("cedar", 5))
    hline(im, 12, 22, 17, C("cedar", 4))
    hline(im, 23, 29, 17, C("wood", 5))

    # Front vertical apron (y=18) & bottom border (y=19)
    hline(im, 2, 10, 18, C("wood", 3))
    hline(im, 11, 21, 18, C("wood", 2))
    hline(im, 22, 29, 18, C("wood", 1))
    hline(im, 2, 29, 19, C("darkwood", 0))

    # Helper: draw one gleaming steel knight helm (8x11 + crest, hx..hx+7, y=3..14)
    def draw_helm(hx: int) -> None:
        # Bench contact shadow under gorget
        hline(im, hx + 1, hx + 6, 14, C("wood", 1))
        put(im, hx + 7, 14, C("darkwood", 1))

        # Crimson crest plume (y=3..5)
        put(im, hx + 3, 3, C("red", 3))
        put(im, hx + 4, 3, C("red", 1))
        put(im, hx + 2, 4, C("red", 4))
        put(im, hx + 3, 4, C("red", 3))
        put(im, hx + 4, 4, C("red", 2))
        put(im, hx + 5, 4, C("red", 0))

        # Upper dome (y=5..7)
        put(im, hx + 1, 5, C("steel", 0))
        put(im, hx + 2, 5, C("steel", 6))
        put(im, hx + 3, 5, C("red", 3))
        put(im, hx + 4, 5, C("red", 2))
        put(im, hx + 5, 5, C("steel", 4))
        put(im, hx + 6, 5, C("steel", 0))

        put(im, hx + 1, 6, C("steel", 0))
        put(im, hx + 2, 6, C("coolwhite", 5))
        put(im, hx + 3, 6, C("steel", 6))
        put(im, hx + 4, 6, C("steel", 5))
        put(im, hx + 5, 6, C("steel", 3))
        put(im, hx + 6, 6, C("steel", 0))

        put(im, hx + 0, 7, C("steel", 0))
        put(im, hx + 1, 7, C("steel", 6))
        put(im, hx + 2, 7, C("coolwhite", 4))
        put(im, hx + 3, 7, C("steel", 5))
        put(im, hx + 4, 7, C("yellow", 4))
        put(im, hx + 5, 7, C("steel", 3))
        put(im, hx + 6, 7, C("steel", 2))
        put(im, hx + 7, 7, C("steel", 0))

        # Brass brow band (y=8)
        put(im, hx + 0, 8, C("steel", 0))
        put(im, hx + 1, 8, C("steel", 5))
        put(im, hx + 2, 8, C("yellow", 4))
        put(im, hx + 3, 8, C("yellow", 4))
        put(im, hx + 4, 8, C("yellow", 5))
        put(im, hx + 5, 8, C("yellow", 3))
        put(im, hx + 6, 8, C("steel", 2))
        put(im, hx + 7, 8, C("steel", 0))

        # Dark T-visor eye slits & brass nasal bar (y=9)
        put(im, hx + 0, 9, C("steel", 0))
        put(im, hx + 1, 9, C("steel", 4))
        put(im, hx + 2, 9, C("kuro", 0))
        put(im, hx + 3, 9, C("kuro", 0))
        put(im, hx + 4, 9, C("yellow", 3))
        put(im, hx + 5, 9, C("kuro", 0))
        put(im, hx + 6, 9, C("kuro", 0))
        put(im, hx + 7, 9, C("steel", 0))

        # Faceplate / bevor (y=10..11)
        put(im, hx + 0, 10, C("steel", 0))
        put(im, hx + 1, 10, C("steel", 6))
        put(im, hx + 2, 10, C("steel", 5))
        put(im, hx + 3, 10, C("steel", 4))
        put(im, hx + 4, 10, C("yellow", 3))
        put(im, hx + 5, 10, C("steel", 3))
        put(im, hx + 6, 10, C("steel", 1))
        put(im, hx + 7, 10, C("steel", 0))

        put(im, hx + 0, 11, C("steel", 0))
        put(im, hx + 1, 11, C("steel", 5))
        put(im, hx + 2, 11, C("steel", 5))
        put(im, hx + 3, 11, C("steel", 4))
        put(im, hx + 4, 11, C("steel", 3))
        put(im, hx + 5, 11, C("steel", 2))
        put(im, hx + 6, 11, C("steel", 1))
        put(im, hx + 7, 11, C("steel", 0))

        # Flared steel gorget collar & rivets (y=12..13)
        put(im, hx + 0, 12, C("steel", 0))
        put(im, hx + 1, 12, C("steel", 6))
        put(im, hx + 2, 12, C("yellow", 4))
        put(im, hx + 3, 12, C("steel", 4))
        put(im, hx + 4, 12, C("steel", 3))
        put(im, hx + 5, 12, C("yellow", 3))
        put(im, hx + 6, 12, C("steel", 2))
        put(im, hx + 7, 12, C("steel", 0))

        hline(im, hx + 1, hx + 6, 13, C("steel", 0))

    draw_helm(3)
    draw_helm(11)

    # Folded crimson cloak (x=19..28, y=10..15) + Bench shadow (y=16)
    hline(im, 20, 28, 16, C("wood", 2))
    hline(im, 20, 27, 10, C("red", 0))
    # 3/4 top surface of folded crimson wool cloak (y=11..12)
    put(im, 19, 11, C("red", 0))
    hline(im, 20, 24, 11, C("red", 4))
    hline(im, 25, 27, 11, C("red", 3))
    put(im, 28, 11, C("red", 0))

    put(im, 19, 12, C("red", 0))
    put(im, 20, 12, C("red", 5))
    hline(im, 21, 25, 12, C("red", 4))
    hline(im, 26, 27, 12, C("red", 3))
    put(im, 28, 12, C("red", 0))

    # Gold-trimmed upper fold edge (y=13) & stacked lower fold (y=14..15)
    put(im, 19, 13, C("red", 0))
    hline(im, 20, 23, 13, C("yellow", 4))
    hline(im, 24, 27, 13, C("yellow", 3))
    put(im, 28, 13, C("red", 0))

    put(im, 19, 14, C("red", 0))
    hline(im, 20, 22, 14, C("red", 3))
    hline(im, 23, 25, 14, C("red", 2))
    hline(im, 26, 27, 14, C("red", 1))
    put(im, 28, 14, C("red", 0))

    hline(im, 20, 27, 15, C("red", 0))

    # Pair of steel knight gauntlets resting atop the cloak (x=21..27, y=8..11)
    # Left gauntlet (x=21..23, y=8..11)
    hline(im, 21, 23, 8, C("steel", 0))
    put(im, 20, 9, C("steel", 0))
    put(im, 21, 9, C("coolwhite", 4))
    put(im, 22, 9, C("steel", 5))
    put(im, 23, 9, C("steel", 3))
    put(im, 20, 10, C("steel", 0))
    put(im, 21, 10, C("steel", 6))
    put(im, 22, 10, C("yellow", 4))
    put(im, 23, 10, C("steel", 2))
    hline(im, 21, 23, 11, C("steel", 0))

    # Right gauntlet (x=24..27, y=9..12)
    hline(im, 24, 26, 9, C("steel", 0))
    put(im, 24, 10, C("steel", 6))
    put(im, 25, 10, C("steel", 5))
    put(im, 26, 10, C("steel", 3))
    put(im, 27, 10, C("steel", 0))
    put(im, 24, 11, C("steel", 4))
    put(im, 25, 11, C("yellow", 3))
    put(im, 26, 11, C("steel", 2))
    put(im, 27, 11, C("steel", 0))
    hline(im, 24, 26, 12, C("steel", 0))

    return im


# ---------------------------------------------------------------------------
# 2. fs-p2-hi-armor-stand.png (16x32)
# Indoor wooden display stand holding a tailored medieval steel cuirass &
# steel helm with brass buckle trim, mounted on a turned oak pedestal base.
# ---------------------------------------------------------------------------
def build_armor_stand() -> Image.Image:
    im = Image.new("RGBA", (16, 32), (0, 0, 0, 0))

    # Opaque ground shadow (y=31)
    hline(im, 3, 14, 31, C("asphalt", 0))

    # Turned oak pedestal base (y=21..30) matching fs-p0-lectern
    # Wide lower plinth (y=28..30, x=2..13)
    hline(im, 2, 13, 30, C("darkwood", 0))
    vline(im, 2, 28, 30, C("darkwood", 0))
    vline(im, 13, 28, 30, C("darkwood", 0))
    # 3/4 top rim of plinth (y=28)
    hline(im, 3, 6, 28, C("cedar", 6))
    hline(im, 7, 10, 28, C("cedar", 5))
    hline(im, 11, 12, 28, C("cedar", 4))
    # Front face of plinth (y=29)
    hline(im, 3, 5, 29, C("wood", 5))
    hline(im, 6, 9, 29, C("wood", 4))
    hline(im, 10, 12, 29, C("wood", 2))

    # Upper stepped moulding (y=26..27, x=4..11)
    vline(im, 4, 26, 27, C("darkwood", 0))
    vline(im, 11, 26, 27, C("darkwood", 0))
    hline(im, 5, 7, 26, C("cedar", 5))
    hline(im, 8, 10, 26, C("cedar", 4))
    hline(im, 5, 7, 27, C("wood", 4))
    hline(im, 8, 10, 27, C("wood", 2))

    # Turned central oak post (y=20..25, x=6..9) + collar ring (y=23, x=5..10)
    for y in range(20, 26):
        put(im, 6, y, C("darkwood", 0))
        put(im, 7, y, C("cedar", 4) if y != 21 else C("wood", 3))
        put(im, 8, y, C("wood", 3) if y != 21 else C("wood", 1))
        put(im, 9, y, C("darkwood", 0))
    # Decorative turned ring at y=23
    put(im, 5, 23, C("darkwood", 0))
    put(im, 6, 23, C("cedar", 5))
    put(im, 7, 23, C("cedar", 4))
    put(im, 8, 23, C("wood", 4))
    put(im, 9, 23, C("wood", 2))
    put(im, 10, 23, C("darkwood", 0))

    # Articulated steel tassets / hip lames (y=18..20, x=4..6 & x=9..11)
    for y in (18, 19):
        # Left tasset
        put(im, 4, y, C("steel", 0))
        put(im, 5, y, C("steel", 6) if y == 18 else C("steel", 5))
        put(im, 6, y, C("steel", 4) if y == 18 else C("yellow", 3))
        # Center dark gambeson/post recess
        put(im, 7, y, C("wood", 2))
        put(im, 8, y, C("darkwood", 1))
        # Right tasset
        put(im, 9, y, C("steel", 3) if y == 18 else C("yellow", 2))
        put(im, 10, y, C("steel", 2) if y == 18 else C("steel", 1))
        put(im, 11, y, C("steel", 0))
    hline(im, 4, 6, 20, C("steel", 0))
    hline(im, 9, 11, 20, C("steel", 0))

    # Leather belt with gleaming brass buckle trim (y=17, x=4..11)
    put(im, 4, 17, C("darkwood", 0))
    put(im, 5, 17, C("wood", 4))
    put(im, 6, 17, C("wood", 3))
    put(im, 7, 17, C("yellow", 5))
    put(im, 8, 17, C("yellow", 4))
    put(im, 9, 17, C("wood", 2))
    put(im, 10, 17, C("wood", 1))
    put(im, 11, 17, C("darkwood", 0))

    # Tailored medieval steel cuirass & layered pauldrons (y=9..16, x=2..13)
    # Shoulder top contour (y=9)
    hline(im, 3, 5, 9, C("steel", 0))
    put(im, 6, 9, C("steel", 5))
    put(im, 7, 9, C("yellow", 4))
    put(im, 8, 9, C("yellow", 3))
    put(im, 9, 9, C("steel", 3))
    hline(im, 10, 12, 9, C("steel", 0))

    # Pauldrons + sculpted breastplate (y=10..13)
    rows_cuirass = [
        # y=10
        [
            (2, C("steel", 0)), (3, C("coolwhite", 4)), (4, C("steel", 6)),
            (5, C("yellow", 4)), (6, C("steel", 6)), (7, C("steel", 5)),
            (8, C("steel", 4)), (9, C("steel", 3)), (10, C("yellow", 3)),
            (11, C("steel", 4)), (12, C("steel", 3)), (13, C("steel", 0)),
        ],
        # y=11
        [
            (2, C("steel", 0)), (3, C("steel", 6)), (4, C("steel", 5)),
            (5, C("steel", 6)), (6, C("coolwhite", 5)), (7, C("steel", 5)),
            (8, C("steel", 4)), (9, C("steel", 3)), (10, C("steel", 2)),
            (11, C("steel", 3)), (12, C("steel", 2)), (13, C("steel", 0)),
        ],
        # y=12
        [
            (2, C("steel", 0)), (3, C("steel", 5)), (4, C("steel", 3)),
            (5, C("steel", 6)), (6, C("steel", 5)), (7, C("steel", 5)),
            (8, C("steel", 3)), (9, C("steel", 3)), (10, C("steel", 2)),
            (11, C("steel", 1)), (12, C("steel", 2)), (13, C("steel", 0)),
        ],
        # y=13
        [
            (2, C("steel", 0)), (3, C("steel", 4)), (4, C("steel", 0)),
            (5, C("steel", 5)), (6, C("steel", 5)), (7, C("steel", 4)),
            (8, C("steel", 3)), (9, C("steel", 2)), (10, C("steel", 1)),
            (11, C("steel", 0)), (12, C("steel", 1)), (13, C("steel", 0)),
        ],
    ]
    for dy, row in enumerate(rows_cuirass):
        for x, col in row:
            put(im, x, 10 + dy, col)

    # Pauldron bottom edge & tapered waist plackart (y=14..16)
    put(im, 3, 14, C("steel", 0))
    put(im, 12, 14, C("steel", 0))
    for y, cols in (
        (14, [C("steel", 5), C("steel", 6), C("steel", 4), C("steel", 3), C("steel", 2), C("steel", 1)]),
        (15, [C("steel", 5), C("steel", 4), C("steel", 4), C("steel", 3), C("steel", 2), C("steel", 1)]),
        (16, [C("steel", 4), C("steel", 5), C("steel", 4), C("steel", 3), C("steel", 2), C("steel", 1)]),
    ):
        put(im, 4, y, C("steel", 0))
        for i, col in enumerate(cols):
            put(im, 5 + i, y, col)
        put(im, 11, y, C("steel", 0))

    # Wooden neck post peek (y=8)
    put(im, 5, 8, C("darkwood", 0))
    put(im, 6, 8, C("cedar", 4))
    put(im, 7, 8, C("wood", 4))
    put(im, 8, 8, C("wood", 3))
    put(im, 9, 8, C("wood", 1))
    put(im, 10, 8, C("darkwood", 0))

    # Gleaming medieval steel helm (y=1..7, x=4..11)
    hline(im, 6, 9, 1, C("steel", 0))
    put(im, 5, 2, C("steel", 0))
    put(im, 6, 2, C("coolwhite", 4))
    put(im, 7, 2, C("steel", 6))
    put(im, 8, 2, C("steel", 5))
    put(im, 9, 2, C("steel", 3))
    put(im, 10, 2, C("steel", 0))

    put(im, 4, 3, C("steel", 0))
    put(im, 5, 3, C("steel", 6))
    put(im, 6, 3, C("coolwhite", 5))
    put(im, 7, 3, C("steel", 5))
    put(im, 8, 3, C("yellow", 4))
    put(im, 9, 3, C("steel", 3))
    put(im, 10, 3, C("steel", 2))
    put(im, 11, 3, C("steel", 0))

    # Brass brow trim (y=4)
    put(im, 4, 4, C("steel", 0))
    put(im, 5, 4, C("yellow", 4))
    put(im, 6, 4, C("yellow", 5))
    put(im, 7, 4, C("yellow", 4))
    put(im, 8, 4, C("yellow", 4))
    put(im, 9, 4, C("yellow", 3))
    put(im, 10, 4, C("steel", 2))
    put(im, 11, 4, C("steel", 0))

    # Visor slits (y=5)
    put(im, 4, 5, C("steel", 0))
    put(im, 5, 5, C("steel", 4))
    put(im, 6, 5, C("kuro", 0))
    put(im, 7, 5, C("yellow", 3))
    put(im, 8, 5, C("kuro", 0))
    put(im, 9, 5, C("kuro", 0))
    put(im, 10, 5, C("steel", 1))
    put(im, 11, 5, C("steel", 0))

    # Bevor / chin guard (y=6..7)
    put(im, 4, 6, C("steel", 0))
    put(im, 5, 6, C("steel", 5))
    put(im, 6, 6, C("steel", 5))
    put(im, 7, 6, C("steel", 4))
    put(im, 8, 6, C("steel", 3))
    put(im, 9, 6, C("steel", 2))
    put(im, 10, 6, C("steel", 1))
    put(im, 11, 6, C("steel", 0))

    hline(im, 5, 10, 7, C("steel", 0))
    return im


# ---------------------------------------------------------------------------
# Shared helper: Wall-mounted bevelled oak plaque (x=0..31, y=2..17)
# Matches upper-wall occupancy of before/fs-p2-hi-shield-wall & bow-rack.
# ---------------------------------------------------------------------------
def draw_wall_plaque(im: Image.Image, dark_interior: bool = False) -> None:
    # 1px crisp opaque bottom wall-cast shadow (y=17)
    hline(im, 2, 30, 17, C("kuro", 0))

    # Outer darkwood frame (y=2..16, x=0..31 with 1px chamfered corners)
    hline(im, 1, 30, 2, C("darkwood", 0))
    hline(im, 1, 30, 16, C("darkwood", 0))
    vline(im, 0, 3, 15, C("darkwood", 0))
    vline(im, 31, 3, 15, C("darkwood", 0))

    # 3/4 top wood bevel thickness (y=3)
    hline(im, 1, 14, 3, C("cedar", 5))
    hline(im, 15, 25, 3, C("cedar", 4))
    hline(im, 26, 30, 3, C("wood", 5))

    # Left/right inner frame bevels & lower rail (y=4..15)
    vline(im, 1, 4, 15, C("wood", 4))
    vline(im, 30, 4, 15, C("darkwood", 2))
    hline(im, 2, 16, 15, C("wood", 3))
    hline(im, 17, 29, 15, C("wood", 2))

    # Recessed oak backboard panel (x=2..29, y=4..14)
    hline(im, 2, 29, 4, C("darkwood", 1))
    for y in range(5, 15):
        for x in range(2, 30):
            if x in (8, 15, 23):
                col = C("darkwood", 2)
            elif dark_interior:
                col = C("darkwood", 3) if (x + y) % 5 != 0 else C("darkwood", 4)
            else:
                col = C("wood", 2) if (x + y) % 4 != 0 else C("wood", 3)
            put(im, x, y, col)

    # Brass corner mounting studs
    for sx, sy in ((2, 5), (29, 5), (2, 14), (29, 14)):
        put(im, sx, sy, C("yellow", 4) if sx < 15 else C("yellow", 3))


# ---------------------------------------------------------------------------
# 3. fs-p2-hi-shield-wall.png (32x32)
# Wall-mounted oak heraldic shield display plaque: darkwood framed backboard
# displaying twin crossed medieval heater/round shields (crimson/gold &
# navy/steel crests) with brass bosses.
# ---------------------------------------------------------------------------
def build_shield_wall() -> Image.Image:
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw_wall_plaque(im, dark_interior=True)

    # Crossed ceremonial steel broadswords diagonally behind each shield
    for cx in (9, 22):
        # Upper-left & upper-right sword pommels + crossguards peeking out
        put(im, cx - 5, 3, C("yellow", 4))
        put(im, cx - 4, 4, C("steel", 5))
        put(im, cx + 5, 3, C("yellow", 3))
        put(im, cx + 4, 4, C("steel", 4))
        # Lower crossed steel blade tips peeking out at y=13..15
        put(im, cx - 4, 14, C("steel", 5))
        put(im, cx - 5, 15, C("steel", 6))
        put(im, cx + 4, 14, C("steel", 4))
        put(im, cx + 5, 15, C("steel", 3))
    # Central crossed steel blades linking the pair (x=15..16, y=7..10)
    put(im, 15, 7, C("steel", 5))
    put(im, 16, 8, C("steel", 4))
    put(im, 16, 7, C("steel", 3))
    put(im, 15, 8, C("steel", 6))

    # Helper: draw 11x13 medieval heater shield at (sx..sx+10, y=3..15)
    def draw_heater_shield(sx: int, mode: str) -> None:
        # Row spans (dx0, dx1) for y=3..15
        spans = {
            3: (2, 8),
            4: (1, 9),
            5: (0, 10),
            6: (0, 10),
            7: (0, 10),
            8: (0, 10),
            9: (0, 10),
            10: (1, 9),
            11: (1, 9),
            12: (2, 8),
            13: (2, 8),
            14: (3, 7),
            15: (4, 6),
        }
        for y, (d0, d1) in spans.items():
            for dx in range(d0, d1 + 1):
                x = sx + dx
                # Outer steel contour
                if y == 3 or y == 15 or dx == d0 or dx == d1:
                    if y == 3 and d0 < dx < d1:
                        put(im, x, y, C("steel", 0))
                    else:
                        put(im, x, y, C("steel", 0))
                    continue

                # Inner bevelled steel rim
                prev_d0, prev_d1 = spans[y - 1]
                next_d0, next_d1 = spans[y + 1]
                is_rim = (
                    y == 4
                    or y == 14
                    or dx == d0 + 1
                    or dx == d1 - 1
                    or dx < prev_d0 + 1
                    or dx > prev_d1 - 1
                    or dx < next_d0 + 1
                    or dx > next_d1 - 1
                )
                if is_rim:
                    if dx <= 4 and y <= 9:
                        col = C("steel", 6) if (dx + y) <= 8 else C("steel", 5)
                    elif dx >= 7 and y >= 9:
                        col = C("steel", 2)
                    else:
                        col = C("steel", 4) if dx < 6 else C("steel", 3)
                    put(im, x, y, col)
                    continue

                # Heraldic quartered field around (cx=5, cy=8)
                if mode == "crimson_gold":
                    if dx == 5 or y == 8:
                        col = C("yellow", 4) if (dx + y) <= 13 else C("yellow", 3)
                    elif (dx < 5 and y < 8) or (dx > 5 and y > 8):
                        if dx < 5 and y < 8:
                            col = C("red", 4) if (dx + y) <= 9 else C("red", 3)
                        else:
                            col = C("red", 2) if (dx + y) >= 16 else C("red", 3)
                    else:
                        if y < 8:
                            col = C("yellow", 4) if y <= 6 else C("yellow", 3)
                        else:
                            col = C("yellow", 3) if dx <= 3 else C("yellow", 2)
                else:  # navy_steel
                    if dx == 5 or y == 8:
                        col = C("steel", 6) if (dx + y) <= 13 else C("steel", 4)
                    elif (dx < 5 and y < 8) or (dx > 5 and y > 8):
                        if dx < 5 and y < 8:
                            col = C("navy", 4) if (dx + y) <= 9 else C("navy", 3)
                        else:
                            col = C("navy", 2) if (dx + y) >= 16 else C("navy", 3)
                    else:
                        if y < 8:
                            col = C("coolwhite", 4) if y <= 6 else C("steel", 5)
                        else:
                            col = C("steel", 5) if dx <= 3 else C("steel", 4)
                put(im, x, y, col)

        # Raised central 3x3 Brass Boss (dx=4..6, y=7..9)
        put(im, sx + 4, 7, C("yellow", 5))
        put(im, sx + 5, 7, C("yellow", 4))
        put(im, sx + 6, 7, C("yellow", 2))
        put(im, sx + 4, 8, C("yellow", 4))
        put(im, sx + 5, 8, C("yellow", 5))
        put(im, sx + 6, 8, C("yellow", 2))
        put(im, sx + 4, 9, C("yellow", 2))
        put(im, sx + 5, 9, C("yellow", 2))
        put(im, sx + 6, 9, C("yellow", 1))

    draw_heater_shield(4, "crimson_gold")
    draw_heater_shield(17, "navy_steel")
    return im


# ---------------------------------------------------------------------------
# 4. fs-p2-hi-bow-rack.png (32x32)
# Wall-mounted oak bow & quiver rack: bevelled wooden mounting plaque holding
# 3 strung recurve yew hunting bows & a leather arrow quiver in 3/4 depth.
# ---------------------------------------------------------------------------
def build_bow_rack() -> Image.Image:
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw_wall_plaque(im, dark_interior=False)

    # Horizontal rack peg-bars across bow section (x=2..23, y=6 & y=12)
    hline(im, 2, 23, 6, C("darkwood", 4))
    hline(im, 2, 23, 12, C("darkwood", 4))

    # Draw 3 strung recurve yew hunting bows at bx = 3, 10, 17 (each 6px wide, y=3..15)
    for bx in (3, 10, 17):
        # Taut linen bowstring (x = bx+5, y=4..14)
        for y in range(4, 15):
            scol = C("cream", 5) if y <= 9 else C("cream", 4)
            put(im, bx + 5, y, scol)

        # Upper recurve tip (y=3..4)
        put(im, bx + 3, 3, C("cedar", 6))
        put(im, bx + 4, 3, C("cedar", 4))
        put(im, bx + 5, 3, C("wood", 0))

        put(im, bx + 2, 4, C("cedar", 6))
        put(im, bx + 3, 4, C("cedar", 4))
        put(im, bx + 4, 4, C("darkwood", 0))

        # Upper yew limb & wooden peg (y=5..7)
        put(im, bx + 1, 5, C("cedar", 5))
        put(im, bx + 2, 5, C("wood", 5))
        put(im, bx + 3, 5, C("darkwood", 0))

        put(im, bx + 0, 6, C("darkwood", 0))
        put(im, bx + 1, 6, C("cedar", 5))
        put(im, bx + 2, 6, C("wood", 4))
        put(im, bx + 3, 6, C("cedar", 6))  # wooden mounting peg

        put(im, bx + 0, 7, C("darkwood", 0))
        put(im, bx + 1, 7, C("cedar", 5))
        put(im, bx + 2, 7, C("wood", 4))

        # Brass-bound leather handle riser (y=8..10)
        put(im, bx + 0, 8, C("darkwood", 0))
        put(im, bx + 1, 8, C("yellow", 5))
        put(im, bx + 2, 8, C("yellow", 3))

        put(im, bx + 0, 9, C("darkwood", 0))
        put(im, bx + 1, 9, C("cha", 5))
        put(im, bx + 2, 9, C("cha", 3))
        put(im, bx + 3, 9, C("darkwood", 0))

        put(im, bx + 0, 10, C("darkwood", 0))
        put(im, bx + 1, 10, C("yellow", 4))
        put(im, bx + 2, 10, C("yellow", 2))

        # Lower yew limb & wooden peg (y=11..13)
        put(im, bx + 0, 11, C("darkwood", 0))
        put(im, bx + 1, 11, C("cedar", 4))
        put(im, bx + 2, 11, C("wood", 3))

        put(im, bx + 0, 12, C("darkwood", 0))
        put(im, bx + 1, 12, C("cedar", 4))
        put(im, bx + 2, 12, C("wood", 3))
        put(im, bx + 3, 12, C("cedar", 5))  # lower mounting peg

        put(im, bx + 1, 13, C("wood", 5))
        put(im, bx + 2, 13, C("wood", 3))
        put(im, bx + 3, 13, C("darkwood", 0))

        # Lower recurve tip (y=14..15)
        put(im, bx + 2, 14, C("cedar", 4))
        put(im, bx + 3, 14, C("wood", 3))
        put(im, bx + 4, 14, C("darkwood", 0))

        put(im, bx + 3, 15, C("cedar", 4))
        put(im, bx + 4, 15, C("wood", 3))
        put(im, bx + 5, 15, C("wood", 0))

    # Leather arrow quiver on right (x=24..29, y=3..15)
    # Feathered arrow fletchings fanning out at top (y=3..5)
    put(im, 24, 3, C("cream", 6))
    put(im, 25, 3, C("red", 4))
    put(im, 27, 3, C("cream", 6))
    put(im, 28, 3, C("red", 3))

    put(im, 25, 4, C("cream", 5))
    put(im, 26, 4, C("cedar", 5))
    put(im, 27, 4, C("cream", 5))
    put(im, 28, 4, C("cedar", 4))
    put(im, 29, 4, C("red", 3))

    put(im, 25, 5, C("cedar", 5))
    put(im, 26, 5, C("wood", 4))
    put(im, 27, 5, C("cedar", 5))
    put(im, 28, 5, C("wood", 3))

    # 3/4 oval mouth of leather quiver (y=6)
    put(im, 24, 6, C("darkwood", 0))
    put(im, 25, 6, C("cha", 6))
    put(im, 26, 6, C("darkwood", 1))
    put(im, 27, 6, C("darkwood", 1))
    put(im, 28, 6, C("cha", 4))
    put(im, 29, 6, C("darkwood", 0))

    # Cylindrical leather quiver tube (y=7..14)
    for y in range(7, 15):
        put(im, 24, y, C("darkwood", 0))
        put(im, 29, y, C("darkwood", 0))
        if y in (9, 10):  # Brass strap ring
            put(im, 25, y, C("yellow", 5) if y == 9 else C("yellow", 4))
            put(im, 26, y, C("yellow", 4) if y == 9 else C("yellow", 3))
            put(im, 27, y, C("yellow", 3) if y == 9 else C("yellow", 2))
            put(im, 28, y, C("yellow", 1))
        elif y == 14:  # Brass-reinforced base cap
            put(im, 25, y, C("yellow", 4))
            put(im, 26, y, C("yellow", 3))
            put(im, 27, y, C("yellow", 2))
            put(im, 28, y, C("wood", 1))
        else:
            put(im, 25, y, C("cha", 5))
            put(im, 26, y, C("wood", 4))
            put(im, 27, y, C("wood", 3))
            put(im, 28, y, C("wood", 1))
    hline(im, 25, 28, 15, C("darkwood", 0))

    return im


# ---------------------------------------------------------------------------
# 5. fs-p2-hi-training-dummy.png (16x32)
# Barracks woven-straw fencing training dummy. Bound golden-straw torso & head
# wrapped in leather straps & linen target cross, wooden cross-arm stick,
# mounted on a sturdy wooden X-stand pedestal.
# ---------------------------------------------------------------------------
def build_training_dummy() -> Image.Image:
    im = Image.new("RGBA", (16, 32), (0, 0, 0, 0))

    # Sturdy wooden X-stand pedestal in 3/4 perspective (y=25..31)
    # Opaque ground contact shadows under the 4 X-legs
    hline(im, 2, 5, 31, C("asphalt", 0))
    hline(im, 11, 14, 31, C("asphalt", 0))
    put(im, 2, 27, C("asphalt", 0))
    put(im, 14, 27, C("asphalt", 0))

    # Back X-legs (top-left x=2..6 & top-right x=9..13, y=25..27)
    hline(im, 2, 5, 25, C("darkwood", 0))
    hline(im, 10, 13, 25, C("darkwood", 0))
    put(im, 1, 26, C("darkwood", 0))
    hline(im, 2, 5, 26, C("cedar", 5))
    hline(im, 10, 13, 26, C("cedar", 4))
    put(im, 14, 26, C("darkwood", 0))

    put(im, 1, 27, C("darkwood", 0))
    hline(im, 2, 4, 27, C("wood", 3))
    hline(im, 11, 13, 27, C("wood", 2))
    put(im, 14, 27, C("darkwood", 0))

    # Center iron/wood X-hub & vertical oak post (x=6..9, y=21..28)
    for y in range(21, 28):
        put(im, 6, y, C("darkwood", 0))
        put(im, 7, y, C("cedar", 4) if y < 26 else C("steel", 5))
        put(im, 8, y, C("wood", 3) if y < 26 else C("steel", 3))
        put(im, 9, y, C("darkwood", 0))

    # Front X-legs splaying forward-left (x=1..6) & forward-right (x=9..14), y=28..30
    # y=28: 3/4 top bevel of front beams + center join
    put(im, 2, 28, C("darkwood", 0))
    hline(im, 3, 6, 28, C("cedar", 5))
    put(im, 7, 28, C("wood", 4))
    put(im, 8, 28, C("wood", 3))
    hline(im, 9, 12, 28, C("cedar", 4))
    put(im, 13, 28, C("darkwood", 0))

    # y=29: front vertical faces of splayed X-feet
    put(im, 1, 29, C("darkwood", 0))
    put(im, 2, 29, C("cedar", 5))
    hline(im, 3, 5, 29, C("wood", 4))
    put(im, 6, 29, C("darkwood", 0))
    hline(im, 7, 8, 29, C("darkwood", 0))
    put(im, 9, 29, C("darkwood", 0))
    hline(im, 10, 12, 29, C("wood", 3))
    put(im, 13, 29, C("wood", 2))
    put(im, 14, 29, C("darkwood", 0))

    # y=30: solid darkwood undersides of front X-feet (center x=6..9 open!)
    hline(im, 1, 5, 30, C("darkwood", 0))
    hline(im, 10, 14, 30, C("darkwood", 0))

    # Wooden cross-arm stick & bound straw arm cuffs (y=10..15, x=0..15)
    # Cross-arm spar (y=12..14)
    hline(im, 0, 15, 12, C("cedar", 5))
    hline(im, 0, 15, 13, C("wood", 3))
    hline(im, 0, 15, 14, C("darkwood", 0))

    # Bound golden-straw arm-pad rolls on left (x=0..2) & right (x=13..15)
    for ax, lit in ((0, True), (13, False)):
        hline(im, ax, ax + 2, 10, C("straw", 0))
        for y in range(11, 15):
            if ax == 0:
                put(im, 0, y, C("straw", 0))
                put(im, 1, y, C("straw", 5) if y <= 12 else C("straw", 4))
                put(im, 2, y, C("straw", 3) if y != 13 else C("wood", 2))
            else:
                put(im, 13, y, C("straw", 3) if y != 13 else C("wood", 2))
                put(im, 14, y, C("straw", 3) if y <= 12 else C("straw", 2))
                put(im, 15, y, C("straw", 0))
        hline(im, ax, ax + 2, 15, C("straw", 0))

    # Bound golden-straw torso (y=9..21, x=3..12)
    hline(im, 4, 11, 9, C("straw", 0))
    for y in range(10, 21):
        put(im, 3, y, C("straw", 0))
        put(im, 12, y, C("straw", 0))
        for x in range(4, 12):
            if y == 10:  # 3/4 shoulder bevel
                col = C("straw", 5) if x <= 7 else C("straw", 4)
            elif x <= 5:
                col = C("straw", 5) if (x + y) % 2 == 0 else C("straw", 4)
            elif x <= 8:
                col = C("straw", 4) if (x + y) % 2 == 0 else C("straw", 3)
            elif x <= 10:
                col = C("straw", 3) if (x + y) % 2 == 0 else C("straw", 2)
            else:
                col = C("straw", 1)
            put(im, x, y, col)

    # Leather harness straps wrapping torso (y=11 & y=18) with brass buckles
    for sy in (11, 18):
        put(im, 4, sy, C("wood", 4))
        put(im, 5, sy, C("wood", 3))
        put(im, 6, sy, C("wood", 3))
        put(im, 7, sy, C("yellow", 5))
        put(im, 8, sy, C("yellow", 3))
        put(im, 9, sy, C("wood", 2))
        put(im, 10, sy, C("wood", 2))
        put(im, 11, sy, C("wood", 1))

    # Linen target patch with crimson target cross on chest (x=5..10, y=12..17)
    for y in range(12, 18):
        for x in range(5, 11):
            if (x in (7, 8) and 13 <= y <= 16) or (y in (14, 15) and 6 <= x <= 9):
                col = C("red", 4) if (x + y) <= 21 else C("red", 2)
            else:
                if x == 5 or y == 12:
                    col = C("cream", 6)
                elif x == 10 or y == 17:
                    col = C("cream", 3)
                else:
                    col = C("cream", 5)
            put(im, x, y, col)

    # Frayed straw waist fringe (y=20..21)
    for x in range(4, 12):
        if x % 2 == 0:
            put(im, x, 20, C("straw", 4) if x < 8 else C("straw", 2))
            put(im, x, 21, C("straw", 0))
        else:
            put(im, x, 20, C("straw", 0))

    # Bound golden-straw head & top knot (y=0..8, x=4..11)
    # Tied straw tuft (y=0..2)
    put(im, 6, 0, C("straw", 0))
    put(im, 9, 0, C("straw", 0))
    put(im, 6, 1, C("straw", 5))
    put(im, 7, 1, C("straw", 4))
    put(im, 8, 1, C("straw", 3))
    put(im, 9, 1, C("straw", 0))
    put(im, 5, 2, C("straw", 0))
    put(im, 6, 2, C("wood", 3))  # top tie cord
    put(im, 7, 2, C("wood", 4))
    put(im, 8, 2, C("wood", 2))
    put(im, 9, 2, C("straw", 2))
    put(im, 10, 2, C("straw", 0))

    # Woven straw head bundle (y=3..7)
    for y in range(3, 8):
        put(im, 4, y, C("straw", 0))
        put(im, 11, y, C("straw", 0))
        for x in range(5, 11):
            if y == 3:
                col = C("straw", 5) if x <= 8 else C("straw", 3)
            elif x <= 6:
                col = C("straw", 5) if (x + y) % 2 == 0 else C("straw", 4)
            elif x <= 8:
                col = C("straw", 4) if (x + y) % 2 == 0 else C("straw", 3)
            elif x == 9:
                col = C("straw", 2)
            else:
                col = C("straw", 1)
            put(im, x, y, col)
    # Stitched cross-strap on face (y=5)
    put(im, 6, 5, C("wood", 3))
    put(im, 9, 5, C("wood", 2))

    # Tight leather neck cinch (y=8)
    put(im, 4, 8, C("darkwood", 0))
    put(im, 5, 8, C("wood", 4))
    put(im, 6, 8, C("wood", 3))
    put(im, 7, 8, C("wood", 3))
    put(im, 8, 8, C("wood", 2))
    put(im, 9, 8, C("wood", 1))
    put(im, 10, 8, C("darkwood", 0))

    return im


# ---------------------------------------------------------------------------
# 6. fs-p2-hi-grindstone.png (16x16)
# Blacksmith's sharpening grindstone wheel. Thick round grey sandstone grinding
# wheel (clear 3/4 bevel thickness!) mounted on a sturdy oak A-frame trough
# with a small crank handle on the right.
# ---------------------------------------------------------------------------
def build_grindstone() -> Image.Image:
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))

    # Thick round grey sandstone wheel (front disc x=2..8, y=2..8 extruded +2,-1 to x=4..10, y=1..7)
    # y=0: top stone silhouette
    hline(im, 5, 9, 0, C("concrete", 0))

    # y=1: bright 3/4 cylindrical sandstone top tread!
    hline(im, 3, 4, 1, C("concrete", 0))
    hline(im, 5, 8, 1, C("concrete", 6))
    put(im, 9, 1, C("concrete", 5))
    put(im, 10, 1, C("concrete", 0))

    # y=2: front bevel highlight + upper-right 3/4 stone rim thickness
    put(im, 2, 2, C("concrete", 0))
    hline(im, 3, 4, 2, C("concrete", 6))
    hline(im, 5, 6, 2, C("concrete", 5))
    put(im, 7, 2, C("concrete", 6))  # crisp bevel edge between front disc & side tread
    hline(im, 8, 9, 2, C("concrete", 4))
    put(im, 10, 2, C("concrete", 3))
    put(im, 11, 2, C("concrete", 0))

    # y=3: round front sandstone face + 3px wide 3/4 tread on right
    put(im, 1, 3, C("concrete", 0))
    hline(im, 2, 4, 3, C("concrete", 5))
    hline(im, 5, 6, 3, C("concrete", 4))
    put(im, 7, 3, C("concrete", 5))  # front disc rim ridge
    hline(im, 8, 9, 3, C("concrete", 3))
    put(im, 10, 3, C("concrete", 2))
    put(im, 11, 3, C("concrete", 0))

    # y=4: upper axle hub + 3/4 side tread
    put(im, 1, 4, C("concrete", 0))
    hline(im, 2, 3, 4, C("concrete", 5))
    put(im, 4, 4, C("concrete", 4))
    put(im, 5, 4, C("steel", 5))
    put(im, 6, 4, C("steel", 2))
    put(im, 7, 4, C("concrete", 3))
    put(im, 8, 4, C("concrete", 4))  # front disc rim ridge
    hline(im, 9, 10, 4, C("concrete", 2))
    put(im, 11, 4, C("concrete", 0))

    # y=5: iron axle pin + 3/4 side tread
    put(im, 1, 5, C("concrete", 0))
    put(im, 2, 5, C("concrete", 5))
    hline(im, 3, 4, 5, C("concrete", 4))
    put(im, 5, 5, C("steel", 3))
    put(im, 6, 5, C("steel", 0))
    put(im, 7, 5, C("concrete", 3))
    put(im, 8, 5, C("concrete", 4))  # front disc rim ridge
    hline(im, 9, 10, 5, C("concrete", 2))
    put(im, 11, 5, C("concrete", 0))

    # y=6: lower sandstone face + shaded 3/4 side tread
    put(im, 1, 6, C("concrete", 0))
    put(im, 2, 6, C("concrete", 4))
    hline(im, 3, 5, 6, C("concrete", 3))
    put(im, 6, 6, C("concrete", 2))
    put(im, 7, 6, C("concrete", 3))  # front disc rim ridge
    hline(im, 8, 10, 6, C("concrete", 1))
    put(im, 11, 6, C("concrete", 0))

    # y=7: wheel dipping into oak trough
    put(im, 2, 7, C("concrete", 0))
    hline(im, 3, 5, 7, C("concrete", 3))
    hline(im, 6, 7, 7, C("concrete", 2))
    hline(im, 8, 9, 7, C("concrete", 1))
    put(im, 10, 7, C("concrete", 0))

    # Small iron & oak crank handle on the right (x=11..15, y=5..8)
    put(im, 11, 5, C("steel", 5))
    put(im, 12, 5, C("steel", 4))
    put(im, 13, 5, C("steel", 0))
    put(im, 12, 6, C("steel", 3))
    put(im, 13, 6, C("steel", 0))
    put(im, 12, 7, C("steel", 1))
    put(im, 13, 7, C("cedar", 5))
    put(im, 14, 7, C("cedar", 4))
    put(im, 15, 7, C("darkwood", 0))
    hline(im, 13, 14, 8, C("darkwood", 0))

    # Sturdy oak A-frame water trough (x=1..12, y=8..15)
    # y=8: back rim of trough + water glint beside sandstone wheel
    put(im, 1, 8, C("darkwood", 0))
    put(im, 2, 8, C("glass", 4))
    hline(im, 3, 7, 8, C("concrete", 2))
    put(im, 8, 8, C("concrete", 1))
    put(im, 9, 8, C("glass", 3))
    hline(im, 10, 11, 8, C("wood", 4))
    put(im, 12, 8, C("darkwood", 0))

    # y=9: warm 3/4 front oak lip of trough
    put(im, 1, 9, C("darkwood", 0))
    hline(im, 2, 5, 9, C("cedar", 6))
    hline(im, 6, 9, 9, C("cedar", 5))
    hline(im, 10, 11, 9, C("cedar", 4))
    put(im, 12, 9, C("darkwood", 0))

    # y=10..11: front oak trough planks + wrought-iron corner brackets
    for y in (10, 11):
        put(im, 1, y, C("darkwood", 0))
        put(im, 2, y, C("steel", 4) if y == 10 else C("steel", 2))
        hline(im, 3, 6, y, C("wood", 5) if y == 10 else C("wood", 4))
        hline(im, 7, 9, y, C("wood", 4) if y == 10 else C("wood", 3))
        put(im, 10, y, C("wood", 3) if y == 10 else C("wood", 2))
        put(im, 11, y, C("steel", 3) if y == 10 else C("steel", 1))
        put(im, 12, y, C("darkwood", 0))

    # y=12: trough base border & A-frame cross-tie
    hline(im, 1, 12, 12, C("darkwood", 0))

    # y=13..15: sturdy splayed oak A-frame legs + opaque ground shadows
    # Left A-leg
    put(im, 1, 13, C("darkwood", 0))
    put(im, 2, 13, C("cedar", 4))
    put(im, 3, 13, C("wood", 3))
    put(im, 4, 13, C("darkwood", 0))

    put(im, 1, 14, C("darkwood", 0))
    put(im, 2, 14, C("wood", 4))
    put(im, 3, 14, C("darkwood", 0))

    hline(im, 1, 3, 15, C("darkwood", 0))
    put(im, 4, 15, C("asphalt", 0))

    # Under-trough stretcher shadow (y=13, x=5..8) leaving y=14..15 open!
    hline(im, 5, 8, 13, C("wood", 1))

    # Right A-leg
    put(im, 9, 13, C("darkwood", 0))
    put(im, 10, 13, C("wood", 3))
    put(im, 11, 13, C("wood", 2))
    put(im, 12, 13, C("darkwood", 0))

    put(im, 10, 14, C("darkwood", 0))
    put(im, 11, 14, C("wood", 2))
    put(im, 12, 14, C("darkwood", 0))

    hline(im, 10, 12, 15, C("darkwood", 0))
    put(im, 13, 15, C("asphalt", 0))

    return im


def verify_sprite(path: str, expected_size: tuple[int, int]) -> dict:
    im = Image.open(path).convert("RGBA")
    if im.size != expected_size:
        raise AssertionError(f"{path}: expected size {expected_size}, got {im.size}")

    pv = 0
    av = 0
    pb = 0
    opaque = 0
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = im.getpixel((x, y))
            if a not in (0, 255):
                av += 1
            if a > 0:
                opaque += 1
                if (r, g, b) == (0, 0, 0):
                    pb += 1
                if (r, g, b) not in ALLOWED_RGB:
                    pv += 1
    return {
        "file": os.path.basename(path),
        "size": f"{im.width}x{im.height}",
        "opaque_px": opaque,
        "palette_violations": pv,
        "alpha_violations": av,
        "pure_black": pb,
    }


def main() -> int:
    os.makedirs(OUT_DIR, exist_ok=True)
    specs = [
        ("fs-p2-hi-armor-bench.png", (32, 32), build_armor_bench),
        ("fs-p2-hi-armor-stand.png", (16, 32), build_armor_stand),
        ("fs-p2-hi-shield-wall.png", (32, 32), build_shield_wall),
        ("fs-p2-hi-bow-rack.png", (32, 32), build_bow_rack),
        ("fs-p2-hi-training-dummy.png", (16, 32), build_training_dummy),
        ("fs-p2-hi-grindstone.png", (16, 16), build_grindstone),
    ]

    failed = False
    for filename, expected_size, builder in specs:
        out_path = os.path.join(OUT_DIR, filename)
        img = builder()
        img.save(out_path, "PNG")
        res = verify_sprite(out_path, expected_size)
        print(
            f"{res['file']:28s} | size={res['size']:5s} | opaque={res['opaque_px']:3d} | "
            f"pv={res['palette_violations']} | av={res['alpha_violations']} | pure_black={res['pure_black']}"
        )
        if res["palette_violations"] or res["alpha_violations"] or res["pure_black"]:
            failed = True

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
