#!/usr/bin/env python3
"""
1-Pass Carbon Medium pixel-art generator for Fallen Star (atlas_biome_interior P0):
  1. fs-p0-bench-2.png   (32x16)
  2. fs-p0-bench-3.png   (48x16)
  3. fs-p0-sofa.png      (32x16)
  4. fs-p0-child-bed.png (16x32)
  5. fs-p0-bed-blue.png  (16x48)
  6. fs-p0-bed-green.png (16x48)

Locked palette: harness/object-gen-v2/palettes/fable-city.json
Zero pure black (#000000), binary alpha (0 or 255), zero palette violations.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-21e49eb0-3f143b003b1db009")
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = ROOT / "tiledata/atlas-biome-interior/ogv2-fallen-p0/pieces"

T = (0, 0, 0, 0)


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed_rgb: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols = [hex_to_rgba(h) for h in hex_list]
        ramps[name] = cols
        for r, g, b, _ in cols:
            allowed_rgb.add((r, g, b))
    return ramps, allowed_rgb


def px(img: Image.Image, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def hline(img: Image.Image, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px(img, x, y, c)


def put_row(img: Image.Image, x0: int, y: int, cols: list[tuple[int, int, int, int]]) -> None:
    for i, c in enumerate(cols):
        px(img, x0 + i, y, c)


def make_oak_bench(width: int, R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """Generate 2-tile (32x16) or 3-tile (48x16) medieval oak tavern/hallway trestle bench."""
    img = Image.new("RGBA", (width, 16), T)
    wood = R["wood"]
    cedar = R["cedar"]
    dw = R["darkwood"]
    sh = R["asphalt"][0]

    x_left = 1
    x_right = width - 2
    inner_l = 2
    inner_r = width - 3

    if width == 32:
        leg_starts = [4, 24]
    else:
        leg_starts = [4, 22, 40]

    # y=2: Soft rounded top outline of rear oak plank (corners at x_left/x_right left open)
    for x in range(inner_l, inner_r + 1):
        px(img, x, 2, wood[1] if x <= (width * 3) // 5 else wood[0])

    # y=3: Sunlit top bevel of rear plank (top-left daylight gradient + subtle grain)
    px(img, x_left, 3, wood[1])
    px(img, x_right, 3, wood[0])
    for x in range(inner_l, inner_r + 1):
        t = (x - inner_l) / max(1, (inner_r - inner_l))
        if t < 0.22:
            c = cedar[6] if x % 5 != 0 else cedar[5]
        elif t < 0.55:
            c = cedar[5] if x % 7 != 2 else cedar[4]
        elif t < 0.82:
            c = cedar[4] if x % 6 != 1 else wood[5]
        else:
            c = wood[5] if x % 4 != 0 else wood[4]
        px(img, x, 3, c)

    # y=4: Rear plank body + oak grain streaks + wedged mortise tenon pegs over legs
    px(img, x_left, 4, wood[1])
    px(img, x_right, 4, wood[0])
    for x in range(inner_l, inner_r + 1):
        t = (x - inner_l) / max(1, (inner_r - inner_l))
        if t < 0.30:
            c = cedar[4] if (x + 1) % 6 != 0 else wood[5]
        elif t < 0.70:
            c = wood[5] if (x + 2) % 5 != 0 else wood[4]
        else:
            c = wood[4] if x % 5 != 0 else wood[3]
        px(img, x, 4, c)
    for lx in leg_starts:
        px(img, lx + 1, 4, wood[2])
        px(img, lx + 2, 4, wood[3])

    # y=5: Center plank seam between the two heavy oak boards
    px(img, x_left, 5, wood[1])
    px(img, x_right, 5, wood[0])
    for x in range(inner_l, inner_r + 1):
        t = (x - inner_l) / max(1, (inner_r - inner_l))
        if x in (9, 19, 33):
            c = wood[3]
        elif t < 0.65:
            c = wood[2]
        else:
            c = wood[1]
        px(img, x, 5, c)

    # y=6: Front plank top sunlit ridge + mortise pegs
    px(img, x_left, 6, wood[1])
    px(img, x_right, 6, wood[0])
    for x in range(inner_l, inner_r + 1):
        t = (x - inner_l) / max(1, (inner_r - inner_l))
        if t < 0.25:
            c = cedar[5] if x % 6 != 3 else cedar[4]
        elif t < 0.62:
            c = cedar[4] if x % 5 != 1 else wood[5]
        elif t < 0.86:
            c = wood[5] if x % 6 != 0 else wood[4]
        else:
            c = wood[4]
        px(img, x, 6, c)
    for lx in leg_starts:
        px(img, lx + 1, 6, wood[2])
        px(img, lx + 2, 6, wood[3])

    # y=7: Front plank chamfered lip highlight
    px(img, x_left, 7, wood[0])
    px(img, x_right, 7, wood[0])
    for x in range(inner_l, inner_r + 1):
        t = (x - inner_l) / max(1, (inner_r - inner_l))
        if t < 0.35:
            c = cedar[4] if x % 7 != 0 else wood[5]
        elif t < 0.72:
            c = wood[5] if x % 4 != 0 else wood[4]
        else:
            c = wood[4] if x % 3 != 0 else wood[3]
        px(img, x, 7, c)

    # y=8: Thick vertical front face of the oak slab
    px(img, x_left, 8, wood[0])
    px(img, x_right, 8, dw[0])
    for x in range(inner_l, inner_r + 1):
        t = (x - inner_l) / max(1, (inner_r - inner_l))
        if t < 0.40:
            c = wood[3]
        elif t < 0.78:
            c = wood[2]
        else:
            c = wood[1]
        px(img, x, 8, c)

    # y=9: Deep recessed underside shadow under slab overhang
    for x in range(inner_l, inner_r + 1):
        px(img, x, 9, wood[0] if x < width // 2 else dw[0])

    # y=10: Shaped trestle corbel brackets under the seat
    for i, lx in enumerate(leg_starts):
        is_right = i == len(leg_starts) - 1
        put_row(
            img,
            lx - 1,
            10,
            [
                wood[0],
                wood[3] if not is_right else wood[2],
                wood[2],
                wood[1],
                dw[1],
                dw[0],
            ],
        )

    # y=11: Stout vertical trestle posts (open air between legs)
    for i, lx in enumerate(leg_starts):
        is_right = i == len(leg_starts) - 1
        put_row(
            img,
            lx,
            11,
            [
                wood[0],
                cedar[3] if i == 0 else (wood[4] if not is_right else wood[3]),
                wood[3] if not is_right else wood[2],
                dw[0],
            ],
        )

    # y=12..13: Lower horizontal stretcher beam + wedged tusk-tenons + flared trestle feet
    rail_l = leg_starts[0] + 4
    rail_r = leg_starts[-1] - 1
    for x in range(rail_l, rail_r + 1):
        t = (x - rail_l) / max(1, (rail_r - rail_l))
        top_c = wood[4] if t < 0.45 else (wood[3] if t < 0.80 else wood[2])
        bot_c = wood[1] if t < 0.50 else dw[0]
        # Slight shadow next to leg mortises
        for lx in leg_starts:
            if x in (lx - 1, lx + 4):
                top_c = wood[2]
                bot_c = dw[0]
        px(img, x, 12, top_c)
        px(img, x, 13, bot_c)

    # Outer tusk-tenon nubs protruding 1px outside outer trestles at y=12
    px(img, leg_starts[0] - 1, 12, wood[2])
    px(img, leg_starts[-1] + 4, 12, dw[1])

    # Overlay trestle legs at y=12..15 with flared medieval feet
    for i, lx in enumerate(leg_starts):
        is_right = i == len(leg_starts) - 1
        # y=12: leg shaft with bright pegged tenon highlight
        put_row(
            img,
            lx,
            12,
            [
                wood[0],
                cedar[4] if not is_right else wood[4],
                wood[3] if not is_right else wood[2],
                dw[0],
            ],
        )
        # y=13: flared foot shoulder (6px wide: lx-1 .. lx+4)
        put_row(
            img,
            lx - 1,
            13,
            [
                wood[0],
                wood[4] if not is_right else wood[3],
                wood[3] if not is_right else wood[2],
                wood[2] if not is_right else wood[1],
                dw[1],
                dw[0],
            ],
        )
        # y=14: stout foot block
        put_row(
            img,
            lx - 1,
            14,
            [
                wood[0],
                cedar[4] if i == 0 else wood[4],
                wood[4] if not is_right else wood[3],
                wood[2],
                wood[1],
                dw[0],
            ],
        )
        # y=15: grounded base + opaque contact shadow to bottom-right
        put_row(
            img,
            lx - 1,
            15,
            [
                dw[0],
                wood[1],
                wood[1],
                dw[0],
                dw[0],
                sh,
                sh,
            ],
        )

    return img


def make_sofa(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """Generate 32x16 medieval noble parlour sofa facing South (burgundy velvet + carved walnut + brass studs)."""
    img = Image.new("RGBA", (32, 16), T)
    wood = R["wood"]
    cedar = R["cedar"]
    dw = R["darkwood"]
    brick = R["brick"]
    aka = R["aka"]
    maple = R["maple"]
    brass = R["yellow"]
    sh = R["asphalt"][0]

    # y=1: Carved dark walnut crest rail outline (gentle noble crown)
    hline(img, 5, 26, 1, dw[1])
    hline(img, 13, 18, 1, wood[1])
    hline(img, 20, 26, 1, dw[0])

    # y=2: Lit carved walnut top crest rail
    px(img, 4, 2, dw[0])
    put_row(
        img,
        5,
        2,
        [
            wood[4], wood[5], cedar[4], cedar[4], wood[5], wood[5], wood[4], wood[4],
            wood[5], cedar[5], cedar[4], wood[5],
            wood[4], wood[4], dw[5], dw[5], wood[3], dw[4], dw[4], dw[3], dw[3], dw[2],
        ],
    )
    px(img, 27, 2, dw[0])

    # y=3: Walnut frame shoulders + plush wine-velvet backrest top roll (2-cushion split at x=15..16)
    px(img, 3, 3, dw[0])
    px(img, 4, 3, wood[4])
    put_row(
        img,
        5,
        3,
        [
            brick[2], brick[4], brick[5], aka[5], brick[5], brick[4], maple[4], brick[4], brick[3], brick[2],
            maple[1], aka[1],
            brick[2], brick[4], maple[4], brick[4], brick[4], maple[3], brick[3], brick[3], brick[2], aka[1],
        ],
    )
    px(img, 27, 3, dw[4])
    px(img, 28, 3, dw[0])

    # y=4: Upper velvet backrest with soft sheen above diamond tufts
    px(img, 3, 4, dw[0])
    px(img, 4, 4, wood[3])
    put_row(
        img,
        5,
        4,
        [
            aka[2], brick[3], brick[4], maple[4], brick[3], brick[3], brick[4], maple[4], brick[3], aka[2],
            maple[0], aka[1],
            aka[2], brick[3], maple[4], brick[3], brick[3], brick[3], maple[4], brick[3], aka[2], aka[1],
        ],
    )
    px(img, 27, 4, dw[3])
    px(img, 28, 4, dw[0])

    # y=5: Rolled walnut arm tops (x=2..4, 27..29) + deep tufted backrest dimples (x=8,12 and x=19,23)
    put_row(img, 2, 5, [dw[0], wood[4], cedar[4]])
    put_row(
        img,
        5,
        5,
        [
            aka[2], maple[3], brick[3], maple[0], aka[2], maple[3], brick[3], maple[0], aka[2], maple[2],
            maple[0], maple[1],
            aka[1], brick[2], maple[0], aka[2], brick[3], brick[2], maple[0], aka[2], maple[2], aka[1],
        ],
    )
    put_row(img, 27, 5, [wood[3], dw[4], dw[0]])

    # y=6: Plush rolled velvet armrest pads (x=1..4, 27..30) + vertical velvet pleats
    put_row(img, 1, 6, [dw[0], brick[4], brick[5], wood[3]])
    put_row(
        img,
        5,
        6,
        [
            aka[1], maple[2], brick[3], aka[2], brick[3], brick[3], aka[2], aka[2], maple[2], aka[1],
            maple[0], maple[0],
            aka[1], maple[2], aka[2], brick[3], brick[2], maple[2], aka[2], brick[2], aka[1], maple[0],
        ],
    )
    put_row(img, 27, 6, [dw[3], brick[3], brick[2], dw[0]])

    # y=7: Rolled arm front curve + deep shadow crease separating backrest from seat cushions
    put_row(img, 1, 7, [dw[0], brick[3], maple[3], dw[2]])
    put_row(
        img,
        5,
        7,
        [
            maple[0], aka[1], aka[1], maple[0], aka[1], aka[1], maple[0], aka[1], maple[0], maple[0],
            dw[0], maple[0],
            maple[0], aka[1], maple[0], aka[1], aka[1], maple[0], maple[0], aka[1], maple[0], maple[0],
        ],
    )
    put_row(img, 27, 7, [dw[2], brick[2], aka[1], dw[0]])

    # y=8: Carved walnut scroll arm faces w/ brass studs + 3/4 seat cushion top surfaces
    put_row(img, 1, 8, [dw[0], wood[4], brass[4], dw[2]])
    put_row(
        img,
        5,
        8,
        [
            brick[2], brick[3], maple[4], brick[4], brick[4], maple[4], brick[3], brick[3], brick[2], aka[2],
            maple[0], aka[1],
            aka[2], brick[3], brick[3], maple[4], brick[3], brick[3], maple[3], brick[2], aka[2], aka[1],
        ],
    )
    put_row(img, 27, 8, [dw[2], brass[3], dw[4], dw[0]])

    # y=9: Puffy front crown of the two burgundy velvet cushions + lower scroll brass studs
    put_row(img, 1, 9, [dw[0], brass[3], wood[3], dw[1]])
    put_row(
        img,
        5,
        9,
        [
            aka[2], maple[4], brick[5], aka[5], brick[5], brick[4], maple[4], brick[4], brick[3], aka[2],
            maple[0], maple[1],
            aka[1], brick[3], brick[4], maple[4], brick[4], brick[3], maple[3], brick[3], aka[2], aka[1],
        ],
    )
    put_row(img, 27, 9, [dw[1], dw[4], brass[2], dw[0]])

    # y=10: Seat cushion vertical front face
    put_row(img, 1, 10, [dw[0], dw[4], wood[3], dw[1]])
    put_row(
        img,
        5,
        10,
        [
            aka[1], brick[2], maple[3], brick[3], brick[3], maple[3], brick[2], brick[2], aka[2], aka[1],
            maple[0], maple[0],
            aka[1], aka[2], brick[2], maple[3], brick[2], brick[2], aka[2], aka[2], aka[1], maple[0],
        ],
    )
    put_row(img, 27, 10, [dw[1], dw[3], dw[2], dw[0]])

    # y=11: Stepped arm base & deep cushion welt tuck
    put_row(img, 2, 11, [dw[0], wood[3], dw[2]])
    hline(img, 5, 26, 11, maple[0])
    px(img, 15, 11, dw[0])
    px(img, 16, 11, dw[0])
    put_row(img, 27, 11, [dw[2], dw[3], dw[0]])

    # y=12: Carved dark walnut front rail accented with brass tacks & center wood rosette
    px(img, 2, 12, dw[0])
    for x in range(3, 29):
        px(img, x, 12, wood[3] if x < 15 else dw[4] if x < 23 else dw[3])
    for bx, bc in [(6, brass[4]), (10, brass[3]), (13, brass[3]), (18, brass[3]), (21, brass[3]), (25, brass[2])]:
        px(img, bx, 12, bc)
    px(img, 15, 12, cedar[4])
    px(img, 16, 12, wood[4])
    px(img, 29, 12, dw[0])

    # y=13: Lower walnut molding & carved center drop
    px(img, 2, 13, dw[0])
    hline(img, 3, 14, 13, dw[1])
    hline(img, 17, 28, 13, dw[0])
    px(img, 3, 13, wood[2])
    px(img, 4, 13, dw[2])
    px(img, 15, 13, wood[2])
    px(img, 16, 13, dw[2])
    px(img, 27, 13, dw[2])
    px(img, 28, 13, dw[1])
    px(img, 29, 13, dw[0])

    # y=14: Short turned walnut legs + opaque grounded floor shadow under low skirt
    put_row(img, 2, 14, [dw[0], wood[4], wood[3], dw[0]])
    hline(img, 6, 25, 14, sh)
    put_row(img, 26, 14, [dw[0], dw[4], dw[2], dw[0]])

    # y=15: Turned bun foot tips + subtle right-cast contact shadow
    put_row(img, 3, 15, [dw[0], wood[2], sh])
    put_row(img, 27, 15, [dw[0], dw[1], sh])

    return img


def make_child_bed(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """Generate 16x32 cozy 1x2 wooden child's bed (cedar arched headboard, cream pillow, coral/terracotta quilt)."""
    img = Image.new("RGBA", (16, 32), T)
    wood = R["wood"]
    cedar = R["cedar"]
    dw = R["darkwood"]
    cream = R["cream"]
    kin = R["kinari"]
    white = R["white"]
    brick = R["brick"]
    aka = R["aka"]
    gold = R["yellow"]
    sh = R["asphalt"][0]

    # y=1..8: Warm cedar/oak arched headboard with rounded corner posts (x=1..14)
    hline(img, 5, 10, 1, wood[1])

    put_row(
        img,
        1,
        2,
        [
            wood[1], cedar[5],
            wood[1], wood[1],
            cedar[5], cedar[6], cedar[6], cedar[5], cedar[5], cedar[4],
            wood[1], wood[1],
            cedar[4], wood[1],
        ],
    )
    put_row(
        img,
        1,
        3,
        [
            wood[1], cedar[6],
            cedar[4], cedar[5], cedar[4], cedar[3], cedar[3], cedar[3], cedar[3], cedar[3], cedar[4], wood[4],
            cedar[4], wood[0],
        ],
    )
    # y=4..6: Recessed warm cedar panel with charming small carved golden-wood star inlay
    put_row(
        img,
        1,
        4,
        [
            wood[1], cedar[4],
            wood[3], wood[2], wood[2], cedar[3], cedar[5], gold[4], cedar[3], wood[2], wood[2], wood[3],
            wood[4], wood[0],
        ],
    )
    put_row(
        img,
        1,
        5,
        [
            wood[1], cedar[4],
            wood[3], cedar[3], cedar[3], cedar[5], gold[5], cedar[6], cedar[4], cedar[2], cedar[2], wood[3],
            wood[4], wood[0],
        ],
    )
    put_row(
        img,
        1,
        6,
        [
            wood[1], cedar[3],
            wood[3], cedar[3], cedar[2], cedar[3], cedar[4], cedar[5], cedar[2], cedar[2], wood[4], wood[3],
            wood[3], wood[0],
        ],
    )
    # y=7..8: Lower headboard rail & shadow onto mattress
    put_row(
        img,
        1,
        7,
        [
            wood[1], cedar[4],
            cedar[4], cedar[4], cedar[3], cedar[3], cedar[3], cedar[3], wood[5], wood[4], wood[4], wood[4],
            wood[3], wood[0],
        ],
    )
    put_row(
        img,
        1,
        8,
        [
            wood[1], cedar[3],
            wood[1], wood[1], wood[1], wood[1], wood[1], wood[1], wood[1], wood[1], wood[1], wood[1],
            wood[3], wood[0],
        ],
    )

    # y=9..13: Fluffy cream pillow nestled between warm cedar side rails
    pillow_rows = [
        [cream[2], cream[5], cream[6], cream[6], cream[6], cream[5], cream[5], cream[5], cream[4], kin[2]],
        [cream[4], cream[6], white[6], cream[6], cream[6], cream[5], cream[5], cream[5], cream[4], kin[3]],
        [cream[4], cream[6], cream[5], cream[4], kin[3], kin[3], cream[4], cream[5], cream[4], kin[2]],
        [cream[3], cream[5], cream[5], cream[5], cream[4], cream[4], cream[4], kin[4], kin[3], kin[2]],
        [kin[2], cream[2], kin[1], kin[1], kin[1], kin[1], kin[1], kin[1], kin[2], kin[1]],
    ]
    for dy, prow in enumerate(pillow_rows):
        y = 9 + dy
        px(img, 1, y, wood[1])
        px(img, 2, y, cedar[4] if dy < 3 else cedar[3])
        put_row(img, 3, y, prow)
        px(img, 13, y, wood[4] if dy < 3 else wood[3])
        px(img, 14, y, wood[0])

    # y=14..15: Crisp folded-over cream top sheet cuff
    put_row(
        img,
        1,
        14,
        [
            wood[1],
            cream[4], cream[6], white[6], cream[6], cream[6], cream[6], cream[5], cream[5], cream[5], cream[4], cream[4], kin[3],
            wood[0],
        ],
    )
    put_row(
        img,
        1,
        15,
        [
            wood[1],
            cream[3], cream[5], cream[5], cream[4], cream[4], cream[4], cream[4], kin[4], kin[3], kin[3], kin[2], kin[1],
            wood[0],
        ],
    )

    # y=16..25: Warm coral/terracotta quilted blanket (draping softly over rails at x=1..14)
    quilt_rows = [
        # y=16: soft shadow under folded sheet cuff
        [aka[1], brick[2], brick[3], brick[3], aka[2], brick[2], brick[2], aka[2], aka[2], brick[2], aka[1], aka[1], aka[1], aka[0]],
        # y=17..22: plush quilted coral/terracotta puffs with diagonal soft drape & stitch channels
        [aka[1], brick[4], brick[6], aka[6], brick[5], brick[4], brick[5], aka[5], brick[5], brick[4], aka[4], brick[3], brick[2], aka[0]],
        [aka[1], brick[4], brick[5], aka[5], brick[5], aka[3], brick[5], brick[5], aka[4], aka[3], brick[4], brick[3], brick[2], aka[0]],
        [aka[1], brick[3], aka[3], brick[4], aka[4], brick[3], aka[3], brick[4], brick[4], brick[3], aka[3], brick[3], aka[2], aka[0]],
        [aka[1], brick[4], brick[5], aka[5], brick[4], brick[5], brick[6], aka[5], brick[4], brick[4], aka[4], brick[3], aka[2], aka[0]],
        [aka[1], brick[4], brick[5], brick[4], aka[3], brick[5], aka[5], brick[4], aka[3], brick[4], brick[3], aka[3], aka[2], aka[0]],
        [aka[1], brick[3], aka[4], brick[4], brick[3], aka[4], brick[4], aka[4], brick[3], aka[3], brick[3], brick[2], aka[1], aka[0]],
        # y=23: cozy warm cream-terracotta woven border band near foot
        [aka[1], aka[5], aka[6], aka[6], aka[5], aka[5], aka[6], aka[5], aka[5], brick[5], aka[4], brick[4], aka[2], aka[0]],
        # y=24: lower blanket edge
        [aka[1], brick[3], brick[4], brick[4], aka[3], brick[4], brick[4], aka[3], brick[3], brick[3], aka[2], brick[2], aka[1], aka[0]],
        # y=25: blanket tuck shadow before footboard
        [wood[1], aka[1], brick[1], brick[2], aka[1], brick[1], brick[1], aka[1], aka[1], brick[1], aka[1], aka[1], aka[1], wood[0]],
    ]
    for dy, qrow in enumerate(quilt_rows):
        put_row(img, 1, 16 + dy, qrow)

    # y=26..29: Rounded cedar/oak footboard
    put_row(
        img,
        1,
        26,
        [
            wood[1], cedar[6],
            cedar[5], cedar[5], cedar[5], cedar[5], cedar[4], cedar[4], cedar[4], cedar[4], wood[5], wood[4],
            cedar[4], wood[0],
        ],
    )
    put_row(
        img,
        1,
        27,
        [
            wood[1], cedar[4],
            wood[3], wood[2], wood[2], wood[2], wood[2], wood[2], wood[2], wood[2], wood[2], wood[3],
            wood[3], wood[0],
        ],
    )
    put_row(
        img,
        1,
        28,
        [
            wood[1], cedar[3],
            wood[3], cedar[4], cedar[4], cedar[3], cedar[3], cedar[3], cedar[3], wood[4], wood[4], wood[2],
            wood[3], wood[0],
        ],
    )
    put_row(
        img,
        1,
        29,
        [
            wood[0], wood[2],
            wood[1], wood[1], wood[1], wood[1], wood[1], wood[1], wood[1], wood[1], wood[1], wood[1],
            wood[1], dw[0],
        ],
    )

    # y=30..31: Short sturdy wooden corner legs + grounded floor shadow
    put_row(img, 1, 30, [wood[0], cedar[3], wood[2]])
    hline(img, 4, 11, 30, sh)
    put_row(img, 12, 30, [wood[1], wood[3], dw[0]])

    put_row(img, 1, 31, [dw[0], wood[1], sh])
    put_row(img, 12, 31, [dw[0], dw[0], sh])

    return img


def make_full_bed(variant: str, R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """Generate 16x48 1x3 full medieval inn/home bed ('blue' or 'green' quilt) with 14px cozy width."""
    img = Image.new("RGBA", (16, 48), T)
    wood = R["wood"]
    cedar = R["cedar"]
    dw = R["darkwood"]
    cream = R["cream"]
    kin = R["kinari"]
    white = R["white"]
    sh = R["asphalt"][0]

    # -------------------------------------------------------------------------
    # TOP TILE (y=3..14): Carved Oak Headboard with Turned Corner Finials
    # -------------------------------------------------------------------------
    # y=3: Acorn finial tips at x=1..2 and x=13..14
    put_row(img, 1, 3, [wood[1], cedar[5]])
    put_row(img, 13, 3, [wood[5], wood[1]])

    # y=4: Finial bulbs + arched center crest outline
    put_row(img, 1, 4, [wood[1], cedar[6]])
    hline(img, 5, 10, 4, wood[1])
    put_row(img, 13, 4, [cedar[4], wood[0]])

    # y=5: Finial collars + sunlit oak crest rail
    put_row(
        img,
        1,
        5,
        [
            wood[1], wood[3],
            wood[1], wood[1],
            cedar[5], cedar[6], cedar[5], cedar[5], cedar[4], wood[5],
            wood[1], wood[1],
            wood[2], wood[0],
        ],
    )
    # y=6: Continuous upper headboard rail
    put_row(
        img,
        1,
        6,
        [
            wood[1], cedar[4],
            cedar[5], cedar[5], cedar[4], cedar[4], wood[5], wood[5], wood[5], wood[4], wood[4], wood[4],
            wood[4], wood[0],
        ],
    )
    # y=7..12: Two-panel carved medieval oak headboard (recessed panels at x=3..6 and x=9..12, center stile x=7..8)
    put_row(
        img,
        1,
        7,
        [
            wood[1], cedar[4],
            wood[2], wood[2], wood[2], wood[3],
            wood[5], wood[4],
            wood[2], wood[2], wood[2], wood[3],
            wood[4], wood[0],
        ],
    )
    for y in range(8, 12):
        p_hi = cedar[4] if y >= 10 else wood[5]
        p_mid = wood[4] if y < 10 else wood[5]
        put_row(
            img,
            1,
            y,
            [
                wood[1], wood[5] if y < 10 else wood[4],
                wood[2], p_mid, p_mid, p_hi,
                wood[5], wood[4],
                wood[2], wood[4], wood[4], wood[5] if y >= 10 else wood[4],
                wood[3], wood[0],
            ],
        )
    # y=12: Panel bottom bevel
    put_row(
        img,
        1,
        12,
        [
            wood[1], wood[4],
            wood[3], cedar[4], cedar[4], cedar[4],
            wood[4], wood[3],
            wood[3], wood[5], wood[5], wood[5],
            wood[3], wood[0],
        ],
    )
    # y=13: Heavy lower headboard rail
    put_row(
        img,
        1,
        13,
        [
            wood[1], wood[4],
            wood[4], wood[4], wood[4], wood[3], wood[3], wood[3], wood[3], wood[3], wood[3], wood[2],
            wood[3], wood[0],
        ],
    )
    # y=14: Deep shadow under headboard
    put_row(
        img,
        1,
        14,
        [
            wood[1], wood[3],
            dw[1], dw[1], dw[1], dw[1], dw[1], dw[1], dw[1], dw[1], dw[1], dw[0],
            wood[2], wood[0],
        ],
    )

    # -------------------------------------------------------------------------
    # PILLOW & FOLDED SHEET ZONE (y=15..24)
    # -------------------------------------------------------------------------
    # y=15: Crisp mattress linen behind pillow
    put_row(
        img,
        1,
        15,
        [
            wood[1], wood[5],
            kin[1], cream[3], cream[4], cream[4], cream[4], cream[4], cream[3], cream[3], cream[2], kin[1],
            wood[4], wood[0],
        ],
    )

    # y=16..21: Plump cream/kinari pillow (10x6) inside oak side rails
    if variant == "blue":
        pillow_rows = [
            [kin[3], cream[5], cream[6], white[6], cream[6], cream[6], cream[5], cream[5], cream[4], kin[2]],
            [cream[4], cream[6], white[6], white[6], cream[6], cream[5], cream[5], cream[5], cream[4], kin[3]],
            [cream[4], cream[6], cream[5], cream[4], kin[3], kin[3], cream[4], cream[5], kin[4], kin[3]],
            [cream[4], cream[5], cream[5], cream[5], cream[4], cream[4], kin[4], kin[4], kin[3], kin[2]],
            [kin[3], cream[4], cream[4], cream[3], kin[3], kin[3], kin[3], kin[2], kin[2], kin[1]],
            [kin[2], kin[1], cream[1], cream[1], kin[1], kin[1], kin[1], kin[1], cream[1], kin[1]],
        ]
    else:
        pillow_rows = [
            [kin[3], cream[5], cream[6], cream[6], white[6], cream[6], cream[5], cream[5], cream[4], kin[2]],
            [cream[4], cream[6], white[6], cream[6], cream[6], cream[6], cream[5], cream[4], cream[4], kin[3]],
            [cream[4], cream[6], cream[5], kin[3], kin[3], cream[4], cream[4], cream[5], kin[4], kin[3]],
            [cream[4], cream[5], cream[5], cream[4], cream[5], cream[4], kin[4], kin[4], kin[3], kin[2]],
            [kin[3], cream[4], cream[4], cream[3], kin[3], kin[3], kin[3], kin[2], kin[2], kin[1]],
            [kin[2], kin[1], cream[1], kin[1], kin[1], kin[1], kin[1], cream[1], cream[1], kin[1]],
        ]

    for dy, prow in enumerate(pillow_rows):
        y = 16 + dy
        px(img, 1, y, wood[1])
        px(img, 2, y, wood[5] if dy < 3 else wood[4])
        put_row(img, 3, y, prow)
        px(img, 13, y, wood[4] if dy < 3 else wood[3])
        px(img, 14, y, wood[0])

    # y=22..24: Folded-down cream top sheet cuff (wrapping x=2..13)
    put_row(
        img,
        1,
        22,
        [
            wood[1],
            cream[4], cream[6], white[6], white[6], cream[6], cream[6], cream[5], cream[5], cream[5], cream[4], kin[3],
            wood[0],
        ],
    )
    put_row(
        img,
        1,
        23,
        [
            wood[1],
            cream[4], cream[5], cream[6], cream[5], cream[5], cream[5], cream[4], cream[4], kin[4], kin[3], kin[2],
            wood[0],
        ],
    )
    put_row(
        img,
        1,
        24,
        [
            wood[1],
            kin[2], cream[3], cream[4], cream[3], cream[3], kin[3], kin[3], kin[2], kin[2], kin[2], kin[1],
            wood[0],
        ],
    )

    # -------------------------------------------------------------------------
    # QUILTED BLANKET ZONE (y=25..40, full 14px width x=1..14)
    # -------------------------------------------------------------------------
    if variant == "blue":
        navy = R["navy"]
        blue = R["blue"]
        tile = R["tile"]
        # Rich slate-navy / indigo quilted blanket with soft 3D puffs, diagonal fold & woven foot stripe
        quilt_rows = [
            # y=25: shadow directly beneath folded cream sheet cuff
            [navy[0], navy[1], blue[1], tile[2], blue[1], navy[1], navy[1], tile[1], navy[1], navy[1], navy[1], blue[1], navy[1], navy[0]],
            # y=26..29: upper quilted puff row + soft top-left daylight sheen
            [navy[0], blue[2], blue[4], blue[5], blue[4], navy[4], blue[3], blue[4], tile[4], blue[3], navy[3], tile[2], navy[2], navy[0]],
            [navy[0], blue[2], blue[4], blue[4], navy[4], tile[2], blue[4], blue[4], navy[4], tile[2], blue[3], navy[3], navy[2], navy[0]],
            [navy[0], navy[2], blue[3], navy[3], tile[2], navy[2], blue[3], navy[3], tile[2], navy[2], navy[3], tile[2], navy[1], navy[0]],
            [navy[0], navy[2], tile[2], navy[2], blue[2], tile[3], navy[2], tile[2], navy[2], blue[2], tile[2], navy[2], navy[1], navy[0]],
            # y=30..33: middle quilted puffs with gentle natural diagonal fold ridge
            [navy[0], blue[2], tile[3], blue[4], blue[4], navy[4], blue[3], tile[3], blue[4], navy[4], blue[3], tile[2], navy[2], navy[0]],
            [navy[0], blue[2], blue[3], blue[4], navy[4], blue[3], tile[2], blue[4], navy[4], blue[3], tile[2], navy[2], navy[1], navy[0]],
            [navy[0], navy[2], tile[2], blue[3], navy[3], tile[2], navy[2], blue[3], navy[3], tile[2], navy[2], tile[1], navy[1], navy[0]],
            [navy[0], navy[2], navy[2], tile[2], navy[2], blue[2], tile[3], navy[2], tile[2], navy[2], blue[2], navy[2], navy[1], navy[0]],
            # y=34..37: lower quilted puffs shading softly toward footboard
            [navy[0], blue[2], blue[3], blue[4], navy[4], blue[3], blue[3], tile[3], blue[3], navy[3], tile[2], navy[2], navy[1], navy[0]],
            [navy[0], navy[2], blue[3], navy[4], blue[3], tile[2], blue[3], navy[3], blue[3], tile[2], navy[2], tile[1], navy[1], navy[0]],
            [navy[0], navy[2], tile[2], navy[3], tile[2], navy[2], tile[2], navy[3], tile[2], navy[2], tile[2], navy[1], navy[1], navy[0]],
            [navy[0], navy[1], navy[2], tile[2], navy[2], navy[2], navy[2], tile[2], navy[2], navy[2], navy[2], navy[1], blue[0], navy[0]],
            # y=38: woven slate-sky border band near the foot of the quilt
            [navy[0], tile[3], tile[4], blue[4], tile[4], tile[3], tile[4], tile[4], tile[3], tile[3], tile[2], tile[2], navy[1], navy[0]],
            # y=39: lower quilt hem
            [navy[0], navy[2], blue[2], navy[3], blue[2], navy[2], blue[2], navy[2], tile[2], navy[2], navy[2], navy[1], blue[0], navy[0]],
            # y=40: deep tuck crease against wooden footboard
            [wood[1], navy[0], navy[1], blue[1], navy[1], navy[0], navy[1], navy[1], navy[0], navy[1], navy[0], navy[0], blue[0], wood[0]],
        ]
    else:
        moss = R["moss"]
        mid = R["midori"]
        fol = R["foliage"]
        # Refined forest / woodland-sage quilted blanket (moss + midori + foliage ramps)
        quilt_rows = [
            # y=25: shadow directly beneath folded cream sheet cuff
            [fol[0], mid[1], mid[2], moss[2], mid[2], mid[1], mid[1], moss[1], mid[1], mid[1], mid[1], fol[1], mid[1], fol[0]],
            # y=26..29: upper sage-forest quilted puffs + sunlit top-left sheen
            [fol[0], mid[3], moss[4], mid[6], mid[5], moss[3], mid[4], mid[5], moss[4], mid[4], moss[2], mid[3], mid[2], fol[0]],
            [fol[0], mid[3], mid[5], moss[4], mid[4], moss[2], mid[5], mid[5], moss[3], mid[2], mid[4], mid[3], mid[2], fol[0]],
            [fol[0], mid[2], mid[4], moss[3], mid[3], mid[2], mid[4], moss[3], mid[3], mid[2], moss[2], mid[2], mid[1], fol[0]],
            [fol[0], mid[2], moss[2], mid[2], mid[3], moss[3], mid[2], moss[2], mid[2], mid[3], mid[2], mid[2], mid[1], fol[0]],
            # y=30..33: middle quilted puffs with gentle diagonal drape
            [fol[0], mid[3], mid[5], mid[5], moss[4], mid[4], moss[3], mid[5], moss[4], mid[4], moss[2], mid[3], mid[2], fol[0]],
            [fol[0], mid[3], mid[4], moss[4], mid[4], moss[2], mid[4], mid[5], moss[3], mid[3], mid[2], mid[2], mid[1], fol[0]],
            [fol[0], mid[2], moss[2], mid[4], mid[3], mid[2], mid[3], moss[3], mid[3], mid[2], moss[2], mid[2], mid[1], fol[0]],
            [fol[0], mid[2], mid[2], mid[3], moss[2], mid[3], mid[2], mid[2], moss[2], mid[3], mid[2], mid[1], mid[1], fol[0]],
            # y=34..37: lower quilted puffs shading toward footboard
            [fol[0], mid[3], mid[4], mid[5], moss[3], mid[4], mid[4], moss[3], mid[4], moss[2], mid[3], mid[2], mid[1], fol[0]],
            [fol[0], mid[2], mid[4], moss[3], mid[4], mid[2], mid[4], moss[3], mid[3], mid[2], mid[2], mid[2], mid[1], fol[0]],
            [fol[0], mid[2], moss[2], mid[3], mid[3], mid[2], moss[2], mid[3], mid[2], mid[2], moss[1], mid[1], mid[1], fol[0]],
            [fol[0], mid[1], mid[2], moss[2], mid[2], mid[2], mid[2], moss[2], mid[2], mid[2], mid[2], mid[1], fol[1], fol[0]],
            # y=38: woven sage-olive border band near foot of quilt
            [fol[0], moss[3], moss[4], mid[6], moss[4], mid[5], moss[4], mid[5], moss[3], mid[4], moss[2], mid[2], mid[1], fol[0]],
            # y=39: lower quilt hem
            [fol[0], mid[2], mid[3], moss[2], mid[3], mid[2], mid[3], mid[2], moss[2], mid[2], mid[2], mid[1], fol[1], fol[0]],
            # y=40: deep tuck crease against wooden footboard
            [wood[1], fol[0], mid[1], fol[1], mid[1], mid[0], mid[1], mid[1], mid[0], mid[1], mid[0], mid[0], fol[0], wood[0]],
        ]

    for dy, qrow in enumerate(quilt_rows):
        put_row(img, 1, 25 + dy, qrow)

    # -------------------------------------------------------------------------
    # BOTTOM TILE FOOT (y=41..47): Solid Carved Oak Footboard & Corner Legs
    # -------------------------------------------------------------------------
    # y=41: Thick oak footboard top rail + corner post caps
    put_row(
        img,
        1,
        41,
        [
            wood[1], cedar[6],
            cedar[5], cedar[5], cedar[5], cedar[4], cedar[4], cedar[4], wood[5], wood[5], wood[5], wood[4],
            cedar[4], wood[0],
        ],
    )
    # y=42: Chamfered rail lip
    put_row(
        img,
        1,
        42,
        [
            wood[1], cedar[4],
            wood[5], wood[4], wood[4], wood[4], wood[4], wood[4], wood[4], wood[3], wood[3], wood[3],
            wood[4], wood[0],
        ],
    )
    # y=43..44: Two-panel carved oak footboard front face
    put_row(
        img,
        1,
        43,
        [
            wood[1], wood[4],
            wood[2], wood[2], wood[2], wood[3],
            wood[4], wood[3],
            wood[2], wood[2], wood[2], wood[3],
            wood[3], wood[0],
        ],
    )
    put_row(
        img,
        1,
        44,
        [
            wood[1], wood[4],
            wood[3], wood[5], wood[5], cedar[4],
            wood[4], wood[3],
            wood[3], wood[4], wood[4], wood[5],
            wood[3], wood[0],
        ],
    )
    # y=45: Heavy lower footboard molding
    put_row(
        img,
        1,
        45,
        [
            wood[0], wood[2],
            wood[1], wood[1], wood[1], wood[1], wood[1], wood[1], wood[1], wood[1], wood[1], dw[1],
            wood[1], dw[0],
        ],
    )
    # y=46..47: Stout oak corner feet + opaque grounded floor shadow
    put_row(img, 1, 46, [wood[0], wood[4], wood[2]])
    hline(img, 4, 11, 46, sh)
    put_row(img, 12, 46, [wood[1], wood[3], dw[0]])

    put_row(img, 1, 47, [dw[0], wood[1], sh])
    put_row(img, 12, 47, [dw[0], dw[0], sh])

    return img


def verify_sprite(
    path: Path,
    expected_size: tuple[int, int],
    allowed_rgb: set[tuple[int, int, int]],
) -> dict[str, int | str]:
    img = Image.open(path).convert("RGBA")
    if img.size != expected_size:
        raise AssertionError(f"{path.name}: expected size {expected_size}, got {img.size}")

    palette_violations = 0
    alpha_violations = 0
    pure_black = 0
    opaque_pixels = 0

    for r, g, b, a in img.getdata():
        if a not in (0, 255):
            alpha_violations += 1
        if a > 0:
            opaque_pixels += 1
            if (r, g, b) == (0, 0, 0):
                pure_black += 1
            if (r, g, b) not in allowed_rgb:
                palette_violations += 1

    if palette_violations != 0 or alpha_violations != 0 or pure_black != 0:
        raise AssertionError(
            f"{path.name} failed checks: pv={palette_violations}, av={alpha_violations}, pb={pure_black}"
        )

    return {
        "file": path.name,
        "size": f"{img.width}x{img.height}",
        "opaque_pixels": opaque_pixels,
        "palette_violations": palette_violations,
        "alpha_violations": alpha_violations,
        "pure_black": pure_black,
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps, allowed_rgb = load_palette()

    specs: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fs-p0-bench-2.png", (32, 16), make_oak_bench(32, ramps)),
        ("fs-p0-bench-3.png", (48, 16), make_oak_bench(48, ramps)),
        ("fs-p0-sofa.png", (32, 16), make_sofa(ramps)),
        ("fs-p0-child-bed.png", (16, 32), make_child_bed(ramps)),
        ("fs-p0-bed-blue.png", (16, 48), make_full_bed("blue", ramps)),
        ("fs-p0-bed-green.png", (16, 48), make_full_bed("green", ramps)),
    ]

    print("Generating & verifying 6 Fallen Star W3 beds & benches sprites...")
    for filename, expected_size, sprite in specs:
        out_path = OUT_DIR / filename
        sprite.save(out_path, format="PNG")
        res = verify_sprite(out_path, expected_size, allowed_rgb)
        print(
            f"  PASS  {res['file']:<20} size={res['size']:<6} "
            f"opaque={res['opaque_pixels']:<4} pv={res['palette_violations']} "
            f"av={res['alpha_violations']} pb={res['pure_black']}"
        )
    print("ALL 6 SPRITES PASSED STRICT 1-PASS VERIFICATION.")


if __name__ == "__main__":
    main()
