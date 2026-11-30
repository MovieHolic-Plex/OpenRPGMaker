#!/usr/bin/env python3
"""Track 1: 7 Modular Steampunk Exterior Walls, Brass Girder Band, Iron Parapet Railing,
and Wrought-Copper Exhibition Arcade Wall for steampunk-ogv2-v2.

Outputs into tiledata/steampunk-ogv2-v2/modular/:
  1. sp-v2-wall-victorian-brick.png   (64x48, 4x3 tiles: LeftQuoin, MidPlain, MidPilaster, RightQuoin)
  2. sp-v2-wall-brass-iron.png        (64x48, 4x3 tiles: dark riveted boiler-iron + warm brass angle-irons)
  3. sp-v2-wall-soot-ashlar.png       (64x48, 4x3 tiles: smoky London limestone ashlar + dressed quoins)
  4. sp-v2-wall-timber-industrial.png (64x48, 4x3 tiles: warm ochre plaster + iron/timber frame, NO mid-tile h-beams)
  5. sp-v2-wall-copper-arcade.png     (64x32, 4x2 tiles: wrought-copper & arched glass hall wall, 8px muntin phase)
  6. sp-v2-band-brass-girder.png      (48x16, 3x1 tiles: riveted brass/iron I-beam fascia corbel band)
  7. sp-v2-parapet-iron-rail.png      (48x16, 3x1 tiles: cast-iron & stone factory parapet railing)
"""
from __future__ import annotations

import sys
from pathlib import Path
from PIL import Image, ImageDraw

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from common import Canvas, R, RGBA, TRANSPARENT, darken_px, hash2d, save_png  # noqa: E402

STEM_VICTORIAN_BRICK = "sp-v2-wall-victorian-brick"
STEM_BRASS_IRON = "sp-v2-wall-brass-iron"
STEM_SOOT_ASHLAR = "sp-v2-wall-soot-ashlar"
STEM_TIMBER_INDUSTRIAL = "sp-v2-wall-timber-industrial"
STEM_COPPER_ARCADE = "sp-v2-wall-copper-arcade"
STEM_BATH_HONEY_STONE = "sp-v2-wall-bath-honey-stone"
STEM_OXBLOOD_GLAZED = "sp-v2-wall-oxblood-glazed"
STEM_PRUSSIAN_ENAMEL_IRON = "sp-v2-wall-prussian-enamel-iron"
STEM_RACING_GREEN_ARCADE = "sp-v2-wall-racing-green-arcade"
STEM_BURNISHED_COPPER_PLATE = "sp-v2-wall-burnished-copper-plate"
STEM_SAGE_HALF_TIMBER = "sp-v2-wall-sage-half-timber"
STEM_PORTLAND_IMPERIAL = "sp-v2-wall-portland-imperial"
STEM_BRASS_GIRDER = "sp-v2-band-brass-girder"
STEM_PARAPET_IRON_RAIL = "sp-v2-parapet-iron-rail"


# ---------------------------------------------------------------------------
# 1. sp-v2-wall-victorian-brick (64x48 = 4x3 tiles)
#    Warm Victorian red-burgundy running-bond brick + soot-dressed limestone
#    corner quoins + brick/stone pilaster + soot limestone plinth (y=40..47).
# ---------------------------------------------------------------------------
def build_victorian_brick() -> Image.Image:
    c = Canvas(64, 48, R("brick", 3))

    # 16px-periodic running-bond Victorian brick across y=0..39
    for y in range(40):
        ty = y % 16
        course = ty // 4
        cy = ty % 4
        shift = 0 if (course % 2 == 0) else 4

        for x in range(64):
            tx = x % 16
            col = x // 16
            u = (tx - shift) % 16
            bidx = u // 8
            bx = u % 8

            wraps_seam = (course % 2 == 1) and (bidx == 1)
            col_salt = 0 if wraps_seam else col
            bhash = hash2d(bidx + col_salt * 11, course, 101)
            ghash = hash2d(tx + col_salt * 5, ty, 109)

            if cy == 3 or bx == 7:
                # Lime/soot mortar joints
                if cy == 3 and bx == 7:
                    col_px = R("brick", 0)
                elif cy == 3:
                    col_px = R("stone", 2) if (ghash % 3 == 0) else R("brick", 1)
                else:
                    col_px = R("brick", 1) if cy > 0 else R("stone", 2)
            else:
                pick = bhash % 10
                if pick == 0:
                    # Coal-soot weathered header brick (cha 2..4)
                    if cy == 0:
                        col_px = R("cha", 4) if bx < 5 else R("cha", 3)
                    elif cy == 1:
                        col_px = R("cha", 3) if ghash % 3 != 0 else R("brick", 2)
                    else:
                        col_px = R("cha", 2)
                elif pick in (1, 2, 3):
                    # Rich Victorian crimson-terracotta brick (aka 3..6)
                    base_i = 3 if (bhash % 2 == 0) else 4
                    if cy == 0:
                        col_px = R("aka", min(6, base_i + 1)) if bx < 5 else R("aka", base_i)
                    elif cy == 1:
                        col_px = R("aka", base_i) if ghash % 3 != 0 else R("brick", 4)
                    else:
                        col_px = R("aka", max(2, base_i - 1))
                else:
                    # Classic warm London brick (brick 2..5)
                    base_i = 3 if (bhash % 3 != 0) else 2
                    if cy == 0:
                        col_px = R("brick", min(5, base_i + 2)) if bx < 5 else R("brick", base_i + 1)
                    elif cy == 1:
                        col_px = R("brick", base_i + 1) if ghash % 4 != 0 else R("brick", base_i)
                    else:
                        col_px = R("brick", max(1, base_i - (1 if bx >= 5 else 0)))

            if y in (38, 39) and (ghash % 3 == 0):
                col_px = darken_px(col_px, 1)
            c.set(x, y, col_px)

    # Soot-dressed limestone corner quoins on col 0 (x=0..4) & col 3 (x=59..63)
    for y in range(40):
        ty = y % 16
        if ty < 8:
            qy, qh, qw = ty, 8, 4
        elif ty < 12:
            qy, qh, qw = ty - 8, 4, 3
        else:
            qy, qh, qw = ty - 12, 4, 3

        c.set(0, y, R("kuro", 0))
        for dx in range(qw):
            px_x = 1 + dx
            gh = hash2d(px_x, y, 131)
            if qy == qh - 1:
                qcol = R("stone", 2) if dx < qw - 1 else R("brick", 1)
            elif dx == qw - 1 and qw == 4:
                qcol = R("stone", 3) if qy > 0 else R("stone", 5)
            elif qy == 0 or dx == 0:
                qcol = R("stone", 6) if (qy == 0 and dx < 2) else R("stone", 5)
            else:
                qcol = R("stone", 5) if (gh % 2 == 0) else R("stone", 4)
            c.set(px_x, y, qcol)

        c.set(63, y, R("kuro", 0))
        for dx in range(qw):
            px_x = 63 - qw + dx
            gh = hash2d(px_x, y, 137)
            if qy == qh - 1:
                qcol = R("brick", 1) if dx == 0 else R("stone", 1)
            elif dx == 0 and qw == 4:
                qcol = R("stone", 4) if qy < 2 else R("stone", 3)
            elif qy == 0:
                qcol = R("stone", 5) if dx < qw - 1 else R("stone", 4)
            elif dx == qw - 1:
                qcol = R("stone", 2)
            else:
                qcol = R("stone", 4) if (gh % 3 != 0) else R("stone", 3)
            c.set(px_x, y, qcol)

    # Col 2 (x=32..47): Projecting brick & limestone binder pilaster (x=38..41) + crease x=37 + shadow x=42
    for y in range(40):
        ty = y % 16
        cy = ty % 4
        gh = hash2d(39, y, 149)
        c.set(37, y, darken_px(c.get(37, y), 1))
        c.set(42, y, darken_px(c.get(42, y), 2))
        if y in (4, 5) or ty in (8, 9):
            top_b = (y == 4) or (ty == 8)
            c.set(38, y, R("stone", 6) if top_b else R("stone", 5))
            c.set(39, y, R("stone", 5) if top_b else R("stone", 4))
            c.set(40, y, R("stone", 4) if top_b else R("stone", 3))
            c.set(41, y, R("stone", 2))
        elif cy == 3:
            c.set(38, y, R("brick", 2))
            c.set(39, y, R("brick", 1))
            c.set(40, y, R("aka", 1))
            c.set(41, y, R("brick", 0))
        else:
            c.set(38, y, R("aka", 6) if cy == 0 else R("brick", 5))
            c.set(39, y, R("brick", 5) if cy == 0 else (R("aka", 4) if gh % 2 == 0 else R("brick", 4)))
            c.set(40, y, R("aka", 4) if cy == 0 else R("brick", 3))
            c.set(41, y, R("brick", 1) if cy > 0 else R("brick", 2))

    # Row 0 (y=0..3): Cast roof eave shadow (4px under-eave shadow band)
    for y in range(4):
        steps = 3 if y < 2 else (2 if y == 2 else 1)
        for x in range(64):
            c.set(x, y, R("kuro", 0) if x in (0, 63) else darken_px(c.get(x, y), steps))

    # Row 2 (y=40..47): Soot limestone water-table ledge (y=40) + ashlar plinth (y=41..46) + base (y=47)
    for x in range(64):
        tx = x % 16
        if x in (0, 63):
            c.set(x, 40, R("kuro", 0))
        elif tx in (7, 15):
            c.set(x, 40, R("pavement", 3))
        else:
            c.set(x, 40, R("stone", 5) if tx % 8 in (0, 1, 2) else R("pavement", 5))

    for y in range(41, 47):
        py = y - 41
        pcourse = py // 3
        pcy = py % 3
        pshift = 2 if pcourse == 0 else 6
        for x in range(64):
            if x in (0, 63):
                c.set(x, y, R("kuro", 0))
                continue
            tx = x % 16
            u = (tx - pshift) % 16
            bx = u % 8
            gh = hash2d(tx, y, 173)
            if y == 41:
                c.set(x, y, R("pavement", 1) if bx != 7 else R("kuro", 0))
            elif (pcy == 2 and y < 46) or bx == 7:
                c.set(x, y, R("pavement", 1))
            else:
                if pcy == 0:
                    c.set(x, y, R("stone", 4) if bx < 5 else R("pavement", 4))
                elif pcy == 1:
                    c.set(x, y, R("pavement", 3) if gh % 2 == 0 else R("ibushi", 3))
                else:
                    c.set(x, y, R("pavement", 2) if gh % 3 != 0 else R("kuro", 2))

    # Pilaster plinth projection on col 2 (x=37..42, y=40..46)
    for x in range(37, 43):
        c.set(x, 40, R("stone", 6) if x in (37, 38) else (R("stone", 5) if x < 41 else R("pavement", 3)))
    for y in range(41, 47):
        c.set(37, y, R("stone", 4) if y in (42, 45) else R("pavement", 3))
        c.set(38, y, R("stone", 4) if y != 41 else R("pavement", 2))
        c.set(39, y, R("pavement", 3))
        c.set(40, y, R("pavement", 2))
        c.set(41, y, R("pavement", 1))
        c.set(42, y, R("kuro", 0))

    for x in range(64):
        c.set(x, 47, R("kuro", 0))

    return c.im


# ---------------------------------------------------------------------------
# 2. sp-v2-wall-brass-iron (64x48 = 4x3 tiles)
#    Dark riveted boiler-iron plates (steel/kuro) with warm brass corner
#    angle-irons, riveted vertical I-stanchion pilaster, and bolted steel plinth.
# ---------------------------------------------------------------------------
def build_brass_iron() -> Image.Image:
    c = Canvas(64, 48, R("steel", 2))

    # 16x16-periodic riveted boiler-iron plates across y=0..39 (8px tall plates x 8px staggered width)
    for y in range(40):
        ty = y % 16
        prow = ty // 8  # 0 or 1
        py = ty % 8     # 0..7
        shift = 0 if prow == 0 else 8

        for x in range(64):
            tx = x % 16
            u = (tx - shift) % 16
            px_in = u % 16  # 16px wide staggered boiler plates!
            gh = hash2d(tx, ty, 211)

            if py == 7 or px_in == 15:
                # Recessed plate lap seam
                col_px = R("kuro", 0) if (py == 7 and px_in == 15) else R("kuro", 1)
            elif py == 0:
                # Bevelled top highlight of steel plate
                col_px = R("steel", 4) if (px_in < 11 and gh % 3 != 0) else R("steel", 3)
            elif px_in == 0:
                col_px = R("steel", 4) if py < 5 else R("steel", 3)
            elif py in (1, 5) and px_in in (2, 6, 10, 13):
                # Crisp boiler rivets along top & bottom plate edges
                col_px = R("steel", 5) if py == 1 else R("kuro", 4)
            else:
                # Brushed dark gunmetal boiler iron with subtle heat-patina variation
                if (gh % 11) == 0:
                    col_px = R("cha", 2) if py >= 4 else R("ibushi", 3)
                elif py <= 2:
                    col_px = R("steel", 3) if (gh % 3 != 0) else R("kuro", 4)
                elif py <= 4:
                    col_px = R("kuro", 3) if (gh % 2 == 0) else R("steel", 2)
                else:
                    col_px = R("kuro", 2) if (gh % 3 != 0) else R("steel", 1)

            c.set(x, y, col_px)

    # Russet copper & pewter corner angle-irons & bolted gusset plates on col 0 (x=0..3) & col 3 (x=60..63)
    for y in range(40):
        ty = y % 16
        gusset = ty in (0, 1, 2, 8, 9)
        rivet = ty in (1, 5, 9, 13)

        c.set(0, y, R("prussian_iron", 0))
        c.set(1, y, R("tarnished_silver", 11) if rivet else R("burnished_copper", 8))
        c.set(2, y, R("burnished_copper", 6) if not rivet else R("burnished_copper", 9))
        c.set(3, y, R("burnished_copper", 3) if ty % 8 != 7 else R("burnished_copper", 2))
        if gusset:
            c.set(4, y, R("burnished_copper", 5) if ty in (0, 8) else R("burnished_copper", 3))
            c.set(5, y, R("kuro", 1))

        c.set(63, y, R("prussian_iron", 0))
        c.set(62, y, R("burnished_copper", 3) if not rivet else R("burnished_copper", 5))
        c.set(61, y, R("burnished_copper", 5) if not rivet else R("burnished_copper", 7))
        c.set(60, y, R("burnished_copper", 7) if ty % 8 == 0 else R("burnished_copper", 5))
        if gusset:
            c.set(59, y, R("burnished_copper", 5) if ty in (0, 8) else R("burnished_copper", 3))
            c.set(58, y, R("kuro", 1))

    # Col 2 (x=32..47): Riveted copper-flanged I-beam pilaster at x=38..41 + shadow x=42
    for y in range(40):
        ty = y % 16
        rivet = (ty % 4 == 2)
        collar = ty in (7, 8)
        c.set(37, y, darken_px(c.get(37, y), 1))
        c.set(42, y, R("kuro", 0))
        if collar:
            c.set(37, y, R("burnished_copper", 7) if ty == 7 else R("burnished_copper", 5))
            c.set(38, y, R("burnished_copper", 9) if ty == 7 else R("burnished_copper", 7))
            c.set(39, y, R("burnished_copper", 7) if ty == 7 else R("burnished_copper", 5))
            c.set(40, y, R("burnished_copper", 5) if ty == 7 else R("burnished_copper", 3))
            c.set(41, y, R("burnished_copper", 2))
        else:
            c.set(38, y, R("tarnished_silver", 11) if rivet else R("burnished_copper", 7))
            c.set(39, y, R("steel", 4) if rivet else R("kuro", 3))
            c.set(40, y, R("kuro", 2))
            c.set(41, y, R("burnished_copper", 4) if rivet else R("burnished_copper", 2))

    # Row 0 (y=0..3): Cast roof eave shadow
    for y in range(4):
        steps = 3 if y < 2 else (2 if y == 2 else 1)
        for x in range(64):
            c.set(x, y, R("kuro", 0) if x in (0, 63) else darken_px(c.get(x, y), steps))

    # Row 2 (y=40..47): Copper-lipped water-table rail (y=40) + heavy bolted steel plinth (y=41..46) + base (y=47)
    for x in range(64):
        tx = x % 16
        if x in (0, 63):
            c.set(x, 40, R("kuro", 0))
        elif tx == 15:
            c.set(x, 40, R("burnished_copper", 4))
        else:
            c.set(x, 40, R("burnished_copper", 7) if tx % 8 in (0, 1, 2, 3) else R("burnished_copper", 5))

    for y in range(41, 47):
        for x in range(64):
            if x in (0, 63):
                c.set(x, y, R("kuro", 0))
                continue
            tx = x % 16
            bx = tx % 8
            if y == 41:
                c.set(x, y, R("kuro", 0) if bx == 7 else R("kuro", 1))
            elif bx == 7 or y == 46:
                c.set(x, y, R("kuro", 1))
            elif y in (42, 45) and bx in (1, 5):
                c.set(x, y, R("steel", 5) if y == 42 else R("steel", 3))
            elif y == 42:
                c.set(x, y, R("steel", 4) if bx < 4 else R("steel", 3))
            elif y in (43, 44):
                c.set(x, y, R("steel", 2) if bx < 5 else R("kuro", 2))
            else:
                c.set(x, y, R("kuro", 2))

    for x in range(37, 43):
        c.set(x, 40, R("burnished_copper", 8) if x < 40 else R("burnished_copper", 5))
    for y in range(41, 47):
        c.set(37, y, R("burnished_copper", 7) if y == 42 else R("burnished_copper", 5))
        c.set(38, y, R("steel", 4) if y == 42 else R("steel", 3))
        c.set(39, y, R("steel", 3) if y < 45 else R("kuro", 2))
        c.set(40, y, R("kuro", 2))
        c.set(41, y, R("burnished_copper", 3))
        c.set(42, y, R("kuro", 0))

    for x in range(64):
        c.set(x, 47, R("kuro", 0))

    return c.im


# ---------------------------------------------------------------------------
# 3. sp-v2-wall-soot-ashlar (64x48 = 4x3 tiles)
#    Smoky London limestone ashlar blocks (ibushi/stone/pavement) with
#    crisp dressed pale-stone quoins & classical Victorian pilaster.
# ---------------------------------------------------------------------------
def build_soot_ashlar() -> Image.Image:
    c = Canvas(64, 48, R("ibushi", 4))

    for y in range(40):
        ty = y % 16
        course = ty // 4
        cy = ty % 4
        shift = 0 if (course % 2 == 0) else 4

        for x in range(64):
            tx = x % 16
            col = x // 16
            u = (tx - shift) % 16
            bidx = u // 8
            bx = u % 8

            wraps_seam = (course % 2 == 1) and (bidx == 1)
            col_salt = 0 if wraps_seam else col
            bhash = hash2d(bidx + col_salt * 7, course, 307)
            ghash = hash2d(tx + col_salt * 3, ty, 313)

            warm_stone = (bhash % 5) == 0
            sooty_stone = (bhash % 4) == 1

            if cy == 3 or bx == 7:
                if cy == 3 and bx == 7:
                    col_px = R("ibushi", 1)
                elif cy == 3:
                    col_px = R("ibushi", 2) if (ghash % 3 != 0) else R("pavement", 2)
                else:
                    col_px = R("ibushi", 2) if cy > 0 else R("ibushi", 3)
            else:
                if warm_stone:
                    # Warm Portland limestone block (stone 3..5)
                    if cy == 0:
                        col_px = R("stone", 5) if bx < 5 else R("stone", 4)
                    elif cy == 1:
                        col_px = R("stone", 4) if (ghash % 3 != 0) else R("ibushi", 4)
                    else:
                        col_px = R("stone", 3)
                elif sooty_stone:
                    # Coal-smoke stained London ashlar (pavement 2..4 / ibushi 3..4)
                    if cy == 0:
                        col_px = R("pavement", 4) if bx < 5 else R("ibushi", 4)
                    elif cy == 1:
                        col_px = R("pavement", 3) if (ghash % 2 == 0) else R("ibushi", 3)
                    else:
                        col_px = R("pavement", 2)
                else:
                    # Dressed silver-grey London ashlar (ibushi 3..6)
                    if cy == 0:
                        col_px = R("ibushi", 6) if bx == 0 else (R("ibushi", 5) if bx < 5 else R("ibushi", 4))
                    elif cy == 1:
                        col_px = R("ibushi", 4) if (ghash % 3 != 0) else R("concrete", 4)
                    else:
                        col_px = R("ibushi", 3) if bx >= 4 else R("ibushi", 4)

            if y in (38, 39) and (ghash % 2 == 0):
                col_px = darken_px(col_px, 1)
            c.set(x, y, col_px)

    # Dressed Portland limestone corner quoins on col 0 & col 3
    for y in range(40):
        ty = y % 16
        if ty < 8:
            qy, qh, qw = ty, 8, 4
        elif ty < 12:
            qy, qh, qw = ty - 8, 4, 3
        else:
            qy, qh, qw = ty - 12, 4, 3

        c.set(0, y, R("kuro", 0))
        for dx in range(qw):
            px_x = 1 + dx
            gh = hash2d(px_x, y, 331)
            if qy == qh - 1:
                qcol = R("ibushi", 1) if dx >= qw - 2 else R("ibushi", 2)
            elif dx == qw - 1:
                qcol = R("ibushi", 2) if qy > 0 else R("ibushi", 3)
            elif qy == 0 or dx == 0:
                qcol = R("stone", 6) if dx == 0 else R("ibushi", 6)
            else:
                qcol = R("stone", 5) if (gh % 2 == 0) else R("ibushi", 5)
            c.set(px_x, y, qcol)

        c.set(63, y, R("kuro", 0))
        for dx in range(qw):
            px_x = 63 - qw + dx
            gh = hash2d(px_x, y, 337)
            if qy == qh - 1:
                qcol = R("ibushi", 1)
            elif dx == 0:
                qcol = R("ibushi", 2) if qy == qh - 2 else R("ibushi", 3)
            elif qy == 0:
                qcol = R("ibushi", 6) if dx < qw - 1 else R("ibushi", 5)
            elif dx == qw - 1:
                qcol = R("ibushi", 3)
            else:
                qcol = R("ibushi", 5) if (gh % 2 == 0) else R("stone", 4)
            c.set(px_x, y, qcol)

    # Col 2 (x=32..47): Dressed limestone pilaster at x=38..41 + crease x=37 + shadow x=42
    for y in range(40):
        ty = y % 16
        gh = hash2d(39, y, 349)
        c.set(37, y, darken_px(c.get(37, y), 1))
        c.set(42, y, darken_px(c.get(42, y), 2))
        if y in (4, 5):
            c.set(37, y, R("stone", 5) if y == 4 else R("ibushi", 3))
            c.set(38, y, R("stone", 6) if y == 4 else R("ibushi", 5))
            c.set(39, y, R("ibushi", 6) if y == 4 else R("ibushi", 4))
            c.set(40, y, R("ibushi", 5) if y == 4 else R("ibushi", 3))
            c.set(41, y, R("ibushi", 3) if y == 4 else R("ibushi", 1))
            c.set(42, y, R("kuro", 1))
        elif ty in (7, 15):
            c.set(38, y, R("ibushi", 4))
            c.set(39, y, R("ibushi", 3))
            c.set(40, y, R("ibushi", 2))
            c.set(41, y, R("ibushi", 1))
        else:
            top_g = ty in (0, 8)
            c.set(38, y, R("stone", 6) if top_g else R("stone", 5))
            c.set(39, y, R("ibushi", 6) if top_g else (R("stone", 5) if gh % 3 == 0 else R("ibushi", 5)))
            c.set(40, y, R("ibushi", 4) if top_g else R("ibushi", 3))
            c.set(41, y, R("ibushi", 2) if gh % 3 != 0 else R("ibushi", 1))

    # Row 0 (y=0..3): Cast roof eave shadow
    for y in range(4):
        steps = 3 if y < 2 else (2 if y == 2 else 1)
        for x in range(64):
            c.set(x, y, R("kuro", 0) if x in (0, 63) else darken_px(c.get(x, y), steps))

    # Row 2 (y=40..47): Dark granite/soot plinth
    for x in range(64):
        tx = x % 16
        if x in (0, 63):
            c.set(x, 40, R("kuro", 0))
        elif tx in (7, 15):
            c.set(x, 40, R("ibushi", 3))
        else:
            c.set(x, 40, R("stone", 5) if tx % 8 in (0, 1, 2) else R("ibushi", 5))

    for y in range(41, 47):
        py = y - 41
        pcourse = py // 3
        pcy = py % 3
        pshift = 2 if pcourse == 0 else 6
        for x in range(64):
            if x in (0, 63):
                c.set(x, y, R("kuro", 0))
                continue
            tx = x % 16
            u = (tx - pshift) % 16
            bx = u % 8
            gh = hash2d(tx, y, 367)
            if y == 41:
                c.set(x, y, R("kuro", 1) if bx != 7 else R("kuro", 0))
            elif (pcy == 2 and y < 46) or bx == 7:
                c.set(x, y, R("kuro", 1))
            else:
                if pcy == 0:
                    c.set(x, y, R("ibushi", 3) if bx < 5 else R("pavement", 2))
                elif pcy == 1:
                    c.set(x, y, R("pavement", 2) if gh % 2 == 0 else R("kuro", 3))
                else:
                    c.set(x, y, R("kuro", 2))

    for x in range(37, 43):
        c.set(x, 40, R("stone", 6) if x in (37, 38) else (R("ibushi", 5) if x < 41 else R("ibushi", 3)))
    for y in range(41, 47):
        c.set(37, y, R("ibushi", 4) if y in (42, 45) else R("ibushi", 3))
        c.set(38, y, R("ibushi", 4) if y != 41 else R("kuro", 2))
        c.set(39, y, R("ibushi", 3))
        c.set(40, y, R("kuro", 2))
        c.set(41, y, R("kuro", 1))
        c.set(42, y, R("kuro", 0))

    for x in range(64):
        c.set(x, 47, R("kuro", 0))

    return c.im


# ---------------------------------------------------------------------------
# 4. sp-v2-wall-timber-industrial (64x48 = 4x3 tiles)
#    Warm cream/ochre plaster (cream/straw) with dark iron & timber framing,
#    brass bolt gussets, and stone/brick foundation plinth.
#    CRITICAL: NO mid-tile horizontal beams so multi-row storeys stay unbroken!
# ---------------------------------------------------------------------------
def build_timber_industrial() -> Image.Image:
    c = Canvas(64, 48, R("portland_ivory", 8))

    # 16px-periodic crisp cool Portland lime-plaster infill across y=0..39 (0% yellow!)
    for y in range(40):
        ty = y % 16
        for x in range(64):
            tx = x % 16
            gh = hash2d(tx, ty, 409)
            patch = hash2d(tx // 2, ty // 2, 421)

            if y == 38:
                c.set(x, y, R("walnut_burl", 6) if (gh % 2 == 0) else R("darkwood", 4))
            elif y == 39:
                c.set(x, y, R("darkwood", 2) if (gh % 3 == 0) else R("kuro", 2))
            else:
                v = patch % 6
                if v == 0:
                    col_px = R("portland_ivory", 10) if (gh % 3 != 0) else R("portland_ivory", 8)
                elif v == 1:
                    col_px = R("lavender_ashlar", 9) if (gh % 2 == 0) else R("portland_ivory", 8)
                elif v == 2:
                    col_px = R("portland_ivory", 7) if (gh % 3 == 0) else R("portland_ivory", 8)
                elif v == 3:
                    col_px = R("coolwhite", 4) if (gh % 3 == 0) else R("portland_ivory", 9)
                else:
                    col_px = R("portland_ivory", 8)
                c.set(x, y, col_px)

    # Row 0 (y=0..3): Top riveted iron/timber wall-plate beam under roof eave shadow
    for x in range(64):
        gh = hash2d(x % 16, 1, 433)
        c.set(x, 0, R("darkwood", 0))
        c.set(x, 1, R("darkwood", 1) if gh % 2 == 0 else R("kuro", 2))
        c.set(x, 2, R("tarnished_silver", 10) if (x % 8 == 4) else R("darkwood", 2))
        c.set(x, 3, R("portland_ivory", 5) if gh % 2 == 0 else R("lavender_ashlar", 5))

    # Vertical iron-strapped timber corner posts on col 0 (x=0..3) & col 3 (x=60..63) + top-only iron gussets
    for y in range(40):
        gh = hash2d(2, y, 443)
        is_bolt = y in (6, 14, 22, 30, 36)

        c.set(0, y, R("darkwood", 0))
        if y < 2:
            c.set(1, y, R("darkwood", 1))
            c.set(2, y, R("darkwood", 1))
            c.set(3, y, R("darkwood", 0))
        else:
            c.set(1, y, R("walnut_burl", 6) if (gh % 3 != 0) else R("darkwood", 4))
            c.set(2, y, R("tarnished_silver", 10) if is_bolt else (R("darkwood", 3) if gh % 2 == 0 else R("walnut_burl", 5)))
            c.set(3, y, R("kuro", 1))
            if 3 < y < 38:
                c.set(4, y, R("portland_ivory", 6))

        c.set(63, y, R("darkwood", 0))
        if y < 2:
            c.set(60, y, R("darkwood", 1))
            c.set(61, y, R("darkwood", 1))
            c.set(62, y, R("darkwood", 0))
        else:
            c.set(60, y, R("walnut_burl", 5) if gh % 3 != 0 else R("darkwood", 4))
            c.set(61, y, R("tarnished_silver", 9) if is_bolt else R("darkwood", 2))
            c.set(62, y, R("kuro", 1))

        brace_step = (y - 3) if (3 <= y <= 4) else -1
        if brace_step in (0, 1):
            bw = 2 - brace_step
            for d in range(bw):
                c.set(4 + d, y, R("steel", 3) if d == 0 else R("kuro", 2))
                c.set(59 - d, y, R("steel", 3) if d == bw - 1 else R("kuro", 2))
            c.set(4 + bw, y, R("portland_ivory", 5))

    # Col 2 (x=32..47): Centered vertical iron-bolted timber stud post at x=38..41 + shadow x=42
    for y in range(40):
        gh = hash2d(39, y, 457)
        is_bolt = y in (6, 14, 22, 30, 36)
        brace_step = (y - 3) if (3 <= y <= 4) else -1
        if brace_step in (0, 1):
            off = 2 - brace_step
            lx, rx = 38 - off, 41 + off
            c.set(lx, y, R("steel", 3))
            if off == 2:
                c.set(lx + 1, y, R("kuro", 2))
            c.set(rx, y, R("kuro", 2))
            if off == 2:
                c.set(rx - 1, y, R("steel", 2))
            c.set(rx + 1, y, R("portland_ivory", 5))

        if y < 2:
            c.set(38, y, R("darkwood", 1))
            c.set(39, y, R("darkwood", 1))
            c.set(40, y, R("darkwood", 0))
            c.set(41, y, R("darkwood", 0))
        else:
            c.set(38, y, R("walnut_burl", 6) if (gh % 3 != 0) else R("darkwood", 4))
            c.set(39, y, R("tarnished_silver", 11) if is_bolt else R("darkwood", 3))
            c.set(40, y, R("darkwood", 2))
            c.set(41, y, R("kuro", 1))
            if 2 < y < 38:
                c.set(42, y, R("portland_ivory", 5) if brace_step >= 0 else R("portland_ivory", 6))

    # Row 2 (y=40..47): Stone water-table sill (y=40) + brick-and-stone workshop plinth (y=41..46) + base (y=47)
    for x in range(64):
        tx = x % 16
        if x in (0, 63):
            c.set(x, 40, R("kuro", 0))
        elif tx in (7, 15):
            c.set(x, 40, R("stone", 3))
        else:
            c.set(x, 40, R("stone", 5) if tx % 8 in (0, 1, 2) else R("stone", 4))

    for y in range(41, 47):
        py = y - 41
        pcourse = py // 3
        pcy = py % 3
        pshift = 0 if pcourse == 0 else 4
        for x in range(64):
            if x in (0, 63):
                c.set(x, y, R("kuro", 0))
                continue
            tx = x % 16
            u = (tx - pshift) % 16
            bx = u % 8
            gh = hash2d(tx, y, 467)
            if y == 41 and bx == 7:
                c.set(x, y, R("brick", 0))
            elif (pcy == 2 and y < 46) or bx == 7:
                c.set(x, y, R("stone", 2) if gh % 3 == 0 else R("brick", 1))
            else:
                if pcy == 0:
                    c.set(x, y, R("brick", 4) if bx < 4 else R("stone", 3))
                elif pcy == 1:
                    c.set(x, y, R("brick", 3) if gh % 2 == 0 else R("cha", 3))
                else:
                    c.set(x, y, R("brick", 2))

    for x in range(64):
        c.set(x, 47, R("kuro", 0))

    return c.im


# ---------------------------------------------------------------------------
# 5. sp-v2-wall-copper-arcade (64x32 = 4x2 tiles)
#    Victorian wrought-copper & arched glass Crystal-Palace exhibition hall wall.
#    CRITICAL: 8px muntin phase (sub_x in (0, 7)) matching sp-v2-roof-copper-vault!
# ---------------------------------------------------------------------------
def build_copper_arcade() -> Image.Image:
    c = Canvas(64, 32, R("glass", 2))

    # y=0..1: Wrought-copper & oxidized verdigris cornice rail with brass rivets
    for x in range(64):
        tx = x % 16
        if x in (0, 63):
            c.set(x, 0, R("kuro", 0))
            c.set(x, 1, R("kuro", 0))
        else:
            c.set(x, 0, R("teal", 3) if (tx % 8 in (2, 3)) else R("kuro", 1))
            c.set(x, 1, R("tarnished_silver", 9) if (tx % 8 == 3) else R("cha", 3))

    # y=2..22: Luminous exhibition hall glass + warm brass machinery/flora silhouettes + 8px copper muntins
    for y in range(2, 23):
        for x in range(64):
            tx = x % 16
            sub_x = tx % 8  # 0 and 7 are 2px copper/iron muntin bars -> exact 8px phase match!
            gh = hash2d(tx, y, 503)

            if y < 6:
                gcol = R("glass", 4) if (gh % 3 != 0) else R("glass", 3)
            elif y < 12:
                gcol = R("glass", 5) if (gh % 2 == 0) else R("teal", 3)
            elif y < 18:
                gcol = R("teal", 4) if (gh % 3 == 0) else R("glass", 3)
            else:
                # Cool sapphire/verdigris exhibition flywheel silhouettes inside lower glass (0% yellow!)
                wheel_1 = ((tx - 4) ** 2 + (y - 20) ** 2) <= 7
                wheel_2 = ((tx - 12) ** 2 + (y - 19) ** 2) <= 6
                if wheel_1 or wheel_2:
                    gcol = R("verdigris_mint", 7) if ((tx + y) % 2 == 0) else R("burnished_copper", 5)
                else:
                    gcol = R("teal", 2) if (gh % 2 == 0) else R("glass", 2)

            # Diagonal Crystal-Palace specular reflections
            diag1 = (tx + y) % 16
            diag2 = (tx + y - 6) % 16
            if diag1 == 4 and 3 <= y <= 19:
                gcol = R("coolwhite", 5) if y < 13 else R("coolwhite", 4)
            elif diag1 == 5 and 3 <= y <= 19:
                gcol = R("glass", 6) if y < 14 else R("glass", 5)
            elif diag2 == 11 and 4 <= y <= 16:
                gcol = R("glass", 6)

            # Victorian wrought-copper arch tracery at top of each 8px sub-pane (y=2..4)
            if 4 <= x <= 6:
                if y == 2:
                    gcol = R("orange", 3) if x == 5 else R("cha", 2)
                elif y == 3 and x in (4, 6):
                    gcol = R("cha", 3)
            elif 56 <= x <= 59:
                if y == 2:
                    gcol = R("orange", 3) if x in (57, 58) else R("cha", 2)
                elif y == 3 and x in (56, 59):
                    gcol = R("cha", 3)
            else:
                if y == 2:
                    gcol = R("orange", 4) if sub_x in (2, 3, 4) else R("cha", 2)
                elif y == 3 and sub_x in (1, 5):
                    gcol = R("orange", 3)
                elif y == 4 and sub_x in (1, 5):
                    gcol = R("cha", 2)

            # Horizontal copper/verdigris transom bars at y=11 and y=17
            if y == 11:
                gcol = R("verdigris_mint", 8) if sub_x == 0 else (R("burnished_copper", 6) if sub_x in (2, 3) else R("burnished_copper", 3))
            elif y == 17:
                gcol = R("burnished_copper", 6) if sub_x == 0 else R("burnished_copper", 3)
            elif y == 22:
                gcol = R("prussian_iron", 1)

            # Vertical 2px copper/iron muntin bar at sub_x in (0, 7) — exact 8px phase!
            if sub_x == 0:
                gcol = R("verdigris_mint", 8) if y in (6, 11, 17) else R("burnished_copper", 6)
            elif sub_x == 7:
                gcol = R("burnished_copper", 4) if y in (6, 11, 17) else R("prussian_iron", 1)

            c.set(x, y, gcol)

    # Outer wrought-copper & verdigris corner stanchions on col 0 (x=0..3) & col 3 (x=60..63)
    for y in range(0, 23):
        is_rivet = y in (4, 11, 18)
        c.set(0, y, R("prussian_iron", 0))
        c.set(1, y, R("tarnished_silver", 11) if is_rivet else R("burnished_copper", 7))
        c.set(2, y, R("verdigris_mint", 6) if not is_rivet else R("verdigris_mint", 8))
        c.set(3, y, R("burnished_copper", 2))

        c.set(60, y, R("burnished_copper", 5) if y > 1 else R("burnished_copper", 3))
        c.set(61, y, R("tarnished_silver", 9) if is_rivet else R("verdigris_mint", 4))
        c.set(62, y, R("burnished_copper", 2))
        c.set(63, y, R("prussian_iron", 0))

    # Col 2 (x=38..41, y=2..22): Cast-copper & verdigris exhibition column
    for y in range(2, 23):
        if y in (2, 3, 4, 11, 17, 21, 22):
            c.set(37, y, R("burnished_copper", 5))
            c.set(38, y, R("tarnished_silver", 11) if y in (3, 11) else R("verdigris_mint", 8))
            c.set(39, y, R("burnished_copper", 6))
            c.set(40, y, R("burnished_copper", 3))
            c.set(41, y, R("prussian_iron", 1))
        else:
            c.set(38, y, R("burnished_copper", 7))
            c.set(39, y, R("verdigris_mint", 6) if y % 2 == 0 else R("verdigris_mint", 4))
            c.set(40, y, R("burnished_copper", 3))
            c.set(41, y, R("prussian_iron", 1))

    # y=23: Dressed limestone sill
    for x in range(64):
        tx = x % 16
        if x in (0, 63):
            c.set(x, 23, R("prussian_iron", 0))
        elif tx in (7, 15):
            c.set(x, 23, R("stone", 4))
        else:
            c.set(x, 23, R("portland_ivory", 10) if tx % 8 in (0, 1) else R("stone", 5))

    # y=24..30: Victorian brick & riveted brass-plate dwarf wall
    for y in range(24, 31):
        dy = y - 24
        if y == 30:
            for x in range(64):
                c.set(x, y, R("kuro", 0) if x in (0, 63) else R("stone", 2))
            continue
        for x in range(64):
            if x in (0, 63):
                c.set(x, y, R("kuro", 0))
            elif 1 <= x <= 3 or 60 <= x <= 62 or 38 <= x <= 41:
                c.set(x, y, R("stone", 5 if (x in (1, 38) and dy < 4) else 3))
            else:
                tx = x % 16
                bx = tx % 8
                if bx in (0, 7) or dy in (0, 5):
                    c.set(x, y, R("cha", 2))
                elif dy == 1 and bx in (2, 5):
                    c.set(x, y, R("tarnished_silver", 9))
                else:
                    c.set(x, y, R("brick", 4 if dy < 3 else 3))

    for x in range(64):
        c.set(x, 31, R("kuro", 0))

    return c.im


# ---------------------------------------------------------------------------
# 5b. sp-v2-wall-bath-honey-stone (64x48 = 4x3 tiles)
#     Warm golden Bath oolitic ashlar (honey_bathstone + cotswold_limestone)
#     with carved rusticated Bath-stone corner quoins, fluted honey pilaster,
#     and yorkstone_buff water-table plinth.
# ---------------------------------------------------------------------------
def build_bath_honey_stone() -> Image.Image:
    """Cool Cotswold silver-lavender ashlar stone (0% yellow!)."""
    c = Canvas(64, 48, R("lavender_ashlar", 7))

    for y in range(40):
        ty = y % 16
        course = ty // 4
        cy = ty % 4
        shift = 0 if (course % 2 == 0) else 4

        for x in range(64):
            tx = x % 16
            col = x // 16
            u = (tx - shift) % 16
            bidx = u // 8
            bx = u % 8

            wraps_seam = (course % 2 == 1) and (bidx == 1)
            col_salt = 0 if wraps_seam else col
            bhash = hash2d(bidx + col_salt * 9, course, 601)
            ghash = hash2d(tx + col_salt * 5, ty, 607)

            if cy == 3 or bx == 7:
                if cy == 3 and bx == 7:
                    col_px = R("lavender_ashlar", 3)
                elif cy == 3:
                    col_px = R("lavender_ashlar", 4) if (ghash % 3 != 0) else R("portland_ivory", 5)
                else:
                    col_px = R("lavender_ashlar", 5) if cy == 0 else R("portland_ivory", 4)
            else:
                pick = bhash % 6
                if pick in (0, 1):
                    if cy == 0:
                        col_px = R("portland_ivory", 11 if bx < 3 else 10)
                    elif cy == 1:
                        col_px = R("portland_ivory", 9 if ghash % 3 != 0 else 8)
                    else:
                        col_px = R("portland_ivory", 7 if bx < 5 else 6)
                elif pick == 2:
                    if cy == 0:
                        col_px = R("stone", 6 if bx < 4 else 5)
                    elif cy == 1:
                        col_px = R("lavender_ashlar", 7 if ghash % 2 == 0 else 6)
                    else:
                        col_px = R("lavender_ashlar", 5)
                else:
                    if cy == 0:
                        col_px = R("lavender_ashlar", 10 if bx == 0 else (9 if bx < 5 else 8))
                    elif cy == 1:
                        col_px = R("lavender_ashlar", 8 if ghash % 3 != 0 else 7)
                    else:
                        col_px = R("lavender_ashlar", 6 if bx >= 4 else 7)

            if y in (38, 39) and (ghash % 2 == 0):
                col_px = darken_px(col_px, 1)
            c.set(x, y, col_px)

    for y in range(40):
        ty = y % 16
        if ty < 8:
            qy, qh, qw = ty, 8, 4
        elif ty < 12:
            qy, qh, qw = ty - 8, 4, 3
        else:
            qy, qh, qw = ty - 12, 4, 3

        c.set(0, y, R("lavender_ashlar", 0))
        for dx in range(qw):
            px_x = 1 + dx
            gh = hash2d(px_x, y, 613)
            if qy == qh - 1:
                qcol = R("lavender_ashlar", 3) if dx >= qw - 2 else R("lavender_ashlar", 4)
            elif dx == qw - 1:
                qcol = R("lavender_ashlar", 5) if qy > 0 else R("portland_ivory", 8)
            elif qy == 0 or dx == 0:
                qcol = R("portland_ivory", 11 if dx == 0 else 10)
            else:
                qcol = R("lavender_ashlar", 10 if gh % 2 == 0 else 9)
            c.set(px_x, y, qcol)

        c.set(63, y, R("lavender_ashlar", 0))
        for dx in range(qw):
            px_x = 63 - qw + dx
            gh = hash2d(px_x, y, 619)
            if qy == qh - 1:
                qcol = R("lavender_ashlar", 3)
            elif dx == 0:
                qcol = R("lavender_ashlar", 5) if qy < qh - 2 else R("lavender_ashlar", 4)
            elif qy == 0:
                qcol = R("portland_ivory", 10 if dx < qw - 1 else 8)
            elif dx == qw - 1:
                qcol = R("lavender_ashlar", 5)
            else:
                qcol = R("portland_ivory", 9) if gh % 2 == 0 else R("lavender_ashlar", 8)
            c.set(px_x, y, qcol)

    for y in range(40):
        ty = y % 16
        c.set(37, y, darken_px(c.get(37, y), 1))
        c.set(42, y, darken_px(c.get(42, y), 2))
        if y in (4, 5):
            c.set(37, y, R("tarnished_silver", 10 if y == 4 else 7))
            c.set(38, y, R("portland_ivory", 11) if y == 4 else R("tarnished_silver", 11))
            c.set(39, y, R("portland_ivory", 10) if y == 4 else R("tarnished_silver", 9))
            c.set(40, y, R("lavender_ashlar", 9) if y == 4 else R("tarnished_silver", 7))
            c.set(41, y, R("lavender_ashlar", 6) if y == 4 else R("pewter_zinc", 4))
            c.set(42, y, R("lavender_ashlar", 1))
        elif ty in (7, 15):
            c.set(38, y, R("lavender_ashlar", 7))
            c.set(39, y, R("lavender_ashlar", 6))
            c.set(40, y, R("lavender_ashlar", 5))
            c.set(41, y, R("lavender_ashlar", 3))
        else:
            top_g = ty in (0, 8)
            c.set(38, y, R("portland_ivory", 11 if top_g else 10))
            c.set(39, y, R("lavender_ashlar", 10 if top_g else 8))
            c.set(40, y, R("portland_ivory", 9 if top_g else 7))
            c.set(41, y, R("lavender_ashlar", 5 if top_g else 4))

    for y in range(4):
        steps = 3 if y < 2 else (2 if y == 2 else 1)
        for x in range(64):
            c.set(x, y, R("lavender_ashlar", 0) if x in (0, 63) else darken_px(c.get(x, y), steps))

    for x in range(64):
        tx = x % 16
        if x in (0, 63):
            c.set(x, 40, R("lavender_ashlar", 0))
        elif tx in (7, 15):
            c.set(x, 40, R("stone", 4))
        else:
            c.set(x, 40, R("portland_ivory", 10) if tx % 8 in (0, 1, 2) else R("stone", 5))

    for y in range(41, 47):
        py = y - 41
        pcourse = py // 3
        pcy = py % 3
        pshift = 2 if pcourse == 0 else 6
        for x in range(64):
            if x in (0, 63):
                c.set(x, y, R("lavender_ashlar", 0))
                continue
            tx = x % 16
            bx = ((tx - pshift) % 16) % 8
            gh = hash2d(tx, y, 631)
            if y == 41:
                c.set(x, y, R("stone", 2) if bx != 7 else R("stone", 1))
            elif (pcy == 2 and y < 46) or bx == 7:
                c.set(x, y, R("stone", 2))
            else:
                if pcy == 0:
                    c.set(x, y, R("stone", 5 if bx < 5 else 4))
                elif pcy == 1:
                    c.set(x, y, R("stone", 4) if gh % 2 == 0 else R("lavender_ashlar", 5))
                else:
                    c.set(x, y, R("stone", 3) if gh % 3 != 0 else R("lavender_ashlar", 3))

    for x in range(37, 43):
        c.set(x, 40, R("portland_ivory", 10) if x in (37, 38) else (R("stone", 5) if x < 41 else R("stone", 3)))
    for y in range(41, 47):
        c.set(37, y, R("stone", 5 if y in (42, 45) else 4))
        c.set(38, y, R("stone", 5 if y != 41 else 3))
        c.set(39, y, R("stone", 4))
        c.set(40, y, R("stone", 3))
        c.set(41, y, R("stone", 2))
        c.set(42, y, R("lavender_ashlar", 0))

    for x in range(64):
        c.set(x, 47, R("lavender_ashlar", 0))

    return c.im


# ---------------------------------------------------------------------------
# 5c. sp-v2-wall-oxblood-glazed (64x48 = 4x3 tiles)
#     Rich Manchester glazed claret/oxblood brick (oxblood_brick + crimson_enamel)
#     with crisp portland_ivory corner quoins, banded pilaster, and granite plinth.
# ---------------------------------------------------------------------------
def build_oxblood_glazed() -> Image.Image:
    c = Canvas(64, 48, R("oxblood_brick", 6))

    for y in range(40):
        ty = y % 16
        course = ty // 4
        cy = ty % 4
        shift = 0 if (course % 2 == 0) else 4

        for x in range(64):
            tx = x % 16
            col = x // 16
            u = (tx - shift) % 16
            bidx = u // 8
            bx = u % 8

            wraps_seam = (course % 2 == 1) and (bidx == 1)
            col_salt = 0 if wraps_seam else col
            bhash = hash2d(bidx + col_salt * 13, course, 641)
            ghash = hash2d(tx + col_salt * 7, ty, 647)

            if cy == 3 or bx == 7:
                if cy == 3 and bx == 7:
                    col_px = R("oxblood_brick", 1)
                elif cy == 3:
                    col_px = R("portland_ivory", 5) if (ghash % 3 == 0) else R("oxblood_brick", 3)
                else:
                    col_px = R("portland_ivory", 6) if cy == 0 else R("oxblood_brick", 2)
            else:
                pick = bhash % 8
                if pick in (0, 1, 2):
                    # High-gloss crimson_enamel glazed header brick with specular glint
                    if cy == 0:
                        col_px = R("crimson_enamel", 10 if bx == 1 else (8 if bx < 5 else 7))
                    elif cy == 1:
                        col_px = R("crimson_enamel", 7 if ghash % 3 != 0 else 6)
                    else:
                        col_px = R("crimson_enamel", 5 if bx < 5 else 4)
                elif pick == 3:
                    # Deep kiln-fired burgundy claret brick
                    if cy == 0:
                        col_px = R("burgundy_velvet", 7 if bx < 5 else 6)
                    elif cy == 1:
                        col_px = R("oxblood_brick", 6 if ghash % 2 == 0 else 5)
                    else:
                        col_px = R("oxblood_brick", 4)
                else:
                    # Rich Manchester oxblood glazed brick
                    if cy == 0:
                        col_px = R("oxblood_brick", 10 if bx == 0 else (9 if bx < 5 else 8))
                    elif cy == 1:
                        col_px = R("oxblood_brick", 8 if ghash % 3 != 0 else 7)
                    else:
                        col_px = R("oxblood_brick", 6 if bx < 5 else 5)

            if y in (38, 39) and (ghash % 2 == 0):
                col_px = darken_px(col_px, 1)
            c.set(x, y, col_px)

    # Crisp portland_ivory dressed stone corner quoins on col 0 & col 3
    for y in range(40):
        ty = y % 16
        if ty < 8:
            qy, qh, qw = ty, 8, 4
        elif ty < 12:
            qy, qh, qw = ty - 8, 4, 3
        else:
            qy, qh, qw = ty - 12, 4, 3

        c.set(0, y, R("oxblood_brick", 0))
        for dx in range(qw):
            px_x = 1 + dx
            gh = hash2d(px_x, y, 653)
            if qy == qh - 1:
                qcol = R("portland_ivory", 4) if dx < qw - 1 else R("oxblood_brick", 3)
            elif dx == qw - 1 and qw == 4:
                qcol = R("portland_ivory", 6) if qy > 0 else R("portland_ivory", 9)
            elif qy == 0 or dx == 0:
                qcol = R("portland_ivory", 11 if (qy == 0 and dx < 2) else 10)
            else:
                qcol = R("portland_ivory", 9 if gh % 2 == 0 else 8)
            c.set(px_x, y, qcol)

        c.set(63, y, R("oxblood_brick", 0))
        for dx in range(qw):
            px_x = 63 - qw + dx
            gh = hash2d(px_x, y, 659)
            if qy == qh - 1:
                qcol = R("portland_ivory", 3)
            elif dx == 0 and qw == 4:
                qcol = R("portland_ivory", 7 if qy < 2 else 5)
            elif qy == 0:
                qcol = R("portland_ivory", 10 if dx < qw - 1 else 8)
            elif dx == qw - 1:
                qcol = R("portland_ivory", 5)
            else:
                qcol = R("portland_ivory", 8 if gh % 3 != 0 else 7)
            c.set(px_x, y, qcol)

    # Col 2 (x=38..41): Banded oxblood/crimson & portland_ivory binder pilaster
    for y in range(40):
        ty = y % 16
        cy = ty % 4
        c.set(37, y, darken_px(c.get(37, y), 1))
        c.set(42, y, darken_px(c.get(42, y), 2))
        if y in (4, 5) or ty in (8, 9):
            top_b = (y == 4) or (ty == 8)
            c.set(38, y, R("portland_ivory", 11 if top_b else 9))
            c.set(39, y, R("portland_ivory", 10 if top_b else 8))
            c.set(40, y, R("portland_ivory", 8 if top_b else 6))
            c.set(41, y, R("portland_ivory", 4))
        elif cy == 3:
            c.set(38, y, R("portland_ivory", 6))
            c.set(39, y, R("oxblood_brick", 4))
            c.set(40, y, R("oxblood_brick", 2))
            c.set(41, y, R("oxblood_brick", 1))
        else:
            c.set(38, y, R("crimson_enamel", 9 if cy == 0 else 8))
            c.set(39, y, R("oxblood_brick", 9 if cy == 0 else 7))
            c.set(40, y, R("crimson_enamel", 6 if cy == 0 else 5))
            c.set(41, y, R("oxblood_brick", 3 if cy > 0 else 4))

    # Row 0 (y=0..3): 4px under-eave cast shadow
    for y in range(4):
        steps = 3 if y < 2 else (2 if y == 2 else 1)
        for x in range(64):
            c.set(x, y, R("oxblood_brick", 0) if x in (0, 63) else darken_px(c.get(x, y), steps))

    # Row 2 (y=40..47): Portland ivory water-table sill (y=40) + porphyry_rose / granite plinth (y=41..47)
    for x in range(64):
        tx = x % 16
        if x in (0, 63):
            c.set(x, 40, R("oxblood_brick", 0))
        elif tx in (7, 15):
            c.set(x, 40, R("portland_ivory", 5))
        else:
            c.set(x, 40, R("portland_ivory", 10 if tx % 8 in (0, 1, 2) else 8))

    for y in range(41, 47):
        py = y - 41
        pcourse = py // 3
        pcy = py % 3
        pshift = 2 if pcourse == 0 else 6
        for x in range(64):
            if x in (0, 63):
                c.set(x, y, R("oxblood_brick", 0))
                continue
            tx = x % 16
            bx = ((tx - pshift) % 16) % 8
            gh = hash2d(tx, y, 661)
            if y == 41:
                c.set(x, y, R("porphyry_rose", 2) if bx != 7 else R("porphyry_rose", 0))
            elif (pcy == 2 and y < 46) or bx == 7:
                c.set(x, y, R("porphyry_rose", 2))
            else:
                if pcy == 0:
                    c.set(x, y, R("porphyry_rose", 6 if bx < 5 else 5))
                elif pcy == 1:
                    c.set(x, y, R("porphyry_rose", 4) if gh % 2 == 0 else R("soot_mortar", 5))
                else:
                    c.set(x, y, R("porphyry_rose", 3))

    for x in range(37, 43):
        c.set(x, 40, R("portland_ivory", 11 if x in (37, 38) else (9 if x < 41 else 6)))
    for y in range(41, 47):
        c.set(37, y, R("portland_ivory", 8 if y in (42, 45) else 6))
        c.set(38, y, R("portland_ivory", 8 if y != 41 else 5))
        c.set(39, y, R("portland_ivory", 6))
        c.set(40, y, R("portland_ivory", 4))
        c.set(41, y, R("portland_ivory", 2))
        c.set(42, y, R("oxblood_brick", 0))

    for x in range(64):
        c.set(x, 47, R("oxblood_brick", 0))

    return c.im


# ---------------------------------------------------------------------------
# 5d. sp-v2-wall-prussian-enamel-iron (64x48 = 4x3 tiles)
#     Deep Prussian-blue & royal cobalt enameled riveted cast-iron plates
#     (prussian_iron + cobalt_enamel) with gilded_brass corner angle-irons,
#     I-beam pilaster, and gunmetal_blue foundation plinth.
# ---------------------------------------------------------------------------
def build_prussian_enamel_iron() -> Image.Image:
    c = Canvas(64, 48, R("prussian_iron", 5))

    for y in range(40):
        ty = y % 16
        prow = ty // 8
        py = ty % 8
        shift = 0 if prow == 0 else 8

        for x in range(64):
            tx = x % 16
            px_in = (tx - shift) % 16
            gh = hash2d(tx, ty, 701)

            if py == 7 or px_in == 15:
                col_px = R("prussian_iron", 0 if (py == 7 and px_in == 15) else 1)
            elif py == 0:
                col_px = R("cobalt_enamel", 8 if (px_in < 11 and gh % 3 != 0) else 6)
            elif px_in == 0:
                col_px = R("cobalt_enamel", 7 if py < 5 else 5)
            elif py in (1, 5) and px_in in (2, 6, 10, 13):
                col_px = R("tarnished_silver", 10 if py == 1 else 7)
            else:
                if py == 2 and 3 <= px_in <= 11:
                    col_px = R("cobalt_enamel", 7 if gh % 2 == 0 else 6)
                elif py in (3, 4) and 3 <= px_in <= 11:
                    col_px = R("cobalt_enamel", 5) if gh % 3 == 0 else R("prussian_iron", 6)
                elif py <= 2:
                    col_px = R("prussian_iron", 7 if gh % 3 != 0 else 6)
                elif py <= 4:
                    col_px = R("prussian_iron", 5 if gh % 2 == 0 else 4)
                else:
                    col_px = R("prussian_iron", 3 if gh % 3 != 0 else 2)
            c.set(x, y, col_px)

    # Gilded brass corner angle-irons & bolted gusset plates on col 0 & col 3
    for y in range(40):
        ty = y % 16
        gusset = ty in (0, 1, 2, 8, 9)
        rivet = ty in (1, 5, 9, 13)

        c.set(0, y, R("prussian_iron", 0))
        c.set(1, y, R("tarnished_silver", 12 if rivet else 10))
        c.set(2, y, R("tarnished_silver", 8 if not rivet else 11))
        c.set(3, y, R("tarnished_silver", 5 if ty % 8 != 7 else 3))
        if gusset:
            c.set(4, y, R("tarnished_silver", 7 if ty in (0, 8) else 5))
            c.set(5, y, R("prussian_iron", 1))

        c.set(63, y, R("prussian_iron", 0))
        c.set(62, y, R("tarnished_silver", 5 if not rivet else 7))
        c.set(61, y, R("tarnished_silver", 8 if not rivet else 10))
        c.set(60, y, R("tarnished_silver", 9 if ty % 8 == 0 else 7))
        if gusset:
            c.set(59, y, R("tarnished_silver", 7 if ty in (0, 8) else 5))
            c.set(58, y, R("prussian_iron", 1))

    # Col 2 (x=38..41): Riveted gilded_brass & prussian_iron I-beam pilaster
    for y in range(40):
        ty = y % 16
        rivet = (ty % 4 == 2)
        collar = ty in (7, 8)
        c.set(37, y, darken_px(c.get(37, y), 1))
        c.set(42, y, R("prussian_iron", 0))
        if collar:
            c.set(37, y, R("tarnished_silver", 9 if ty == 7 else 7))
            c.set(38, y, R("tarnished_silver", 12 if ty == 7 else 10))
            c.set(39, y, R("tarnished_silver", 10 if ty == 7 else 8))
            c.set(40, y, R("tarnished_silver", 7 if ty == 7 else 5))
            c.set(41, y, R("tarnished_silver", 3))
        else:
            c.set(38, y, R("tarnished_silver", 11 if rivet else 9))
            c.set(39, y, R("cobalt_enamel", 8) if rivet else R("prussian_iron", 6))
            c.set(40, y, R("prussian_iron", 3))
            c.set(41, y, R("tarnished_silver", 6 if rivet else 4))

    # Row 0 (y=0..3): 4px under-eave shadow
    for y in range(4):
        steps = 3 if y < 2 else (2 if y == 2 else 1)
        for x in range(64):
            c.set(x, y, R("prussian_iron", 0) if x in (0, 63) else darken_px(c.get(x, y), steps))

    # Row 2 (y=40..47): Gilded brass rail (y=40) + gunmetal_blue bolted steel plinth (y=41..47)
    for x in range(64):
        tx = x % 16
        if x in (0, 63):
            c.set(x, 40, R("prussian_iron", 0))
        elif tx == 15:
            c.set(x, 40, R("tarnished_silver", 5))
        else:
            c.set(x, 40, R("tarnished_silver", 10 if tx % 8 in (0, 1, 2, 3) else 7))

    for y in range(41, 47):
        for x in range(64):
            if x in (0, 63):
                c.set(x, y, R("prussian_iron", 0))
                continue
            bx = (x % 16) % 8
            if y == 41:
                c.set(x, y, R("gunmetal_blue", 0 if bx == 7 else 2))
            elif bx == 7 or y == 46:
                c.set(x, y, R("gunmetal_blue", 1))
            elif y in (42, 45) and bx in (1, 5):
                c.set(x, y, R("tarnished_silver", 9 if y == 42 else 6))
            elif y == 42:
                c.set(x, y, R("gunmetal_blue", 8 if bx < 4 else 6))
            elif y in (43, 44):
                c.set(x, y, R("gunmetal_blue", 5 if bx < 5 else 3))
            else:
                c.set(x, y, R("gunmetal_blue", 3))

    for x in range(37, 43):
        c.set(x, 40, R("tarnished_silver", 12 if x < 40 else 8))
    for y in range(41, 47):
        c.set(37, y, R("tarnished_silver", 9 if y == 42 else 7))
        c.set(38, y, R("gunmetal_blue", 8 if y == 42 else 6))
        c.set(39, y, R("gunmetal_blue", 6 if y < 45 else 4))
        c.set(40, y, R("gunmetal_blue", 3))
        c.set(41, y, R("tarnished_silver", 5))
        c.set(42, y, R("prussian_iron", 0))

    for x in range(64):
        c.set(x, 47, R("prussian_iron", 0))

    return c.im


# ---------------------------------------------------------------------------
# 5e. sp-v2-wall-racing-green-arcade (64x48 = 4x3 tiles, STANDARD 64x48 wall!)
#     Enameled Victorian market / tea-hall cast-iron coffered plates in
#     british_racing_green + glazed_emerald with gilded_brass rosettes & trim.
# ---------------------------------------------------------------------------
def build_racing_green_arcade() -> Image.Image:
    c = Canvas(64, 48, R("british_racing_green", 5))

    # 8x8-periodic enameled emerald/racing-green coffered Victorian market iron panels (y=0..39)
    for y in range(40):
        by = y % 8
        for x in range(64):
            bx = x % 8
            gh = hash2d(x % 16, y % 16, 733)

            if bx == 7 or by == 7:
                col_px = R("british_racing_green", 1 if (bx == 7 and by == 7) else 2)
            elif bx == 0 or by == 0:
                col_px = R("glazed_emerald", 9 if (bx + by < 6) else 7)
            elif (bx in (1, 6)) or (by in (1, 6)):
                if (bx, by) in ((1, 1), (6, 1)):
                    col_px = R("tarnished_silver", 10 if bx == 1 else 8)
                elif bx == 1 or by == 1:
                    col_px = R("british_racing_green", 7)
                else:
                    col_px = R("british_racing_green", 3)
            elif (bx, by) in ((3, 3), (4, 3), (3, 4), (4, 4)):
                # Central glazed emerald diamond boss inside coffer
                col_px = R("glazed_emerald", 10 if (bx == 3 and by == 3) else (8 if bx + by <= 7 else 6))
            else:
                col_px = R("british_racing_green", 6 if (gh % 3 == 0 and by <= 3) else (5 if by <= 4 else 4))

            if y in (38, 39):
                col_px = R("tarnished_silver", 8 if (x % 4 != 3) else 5) if y == 38 else R("british_racing_green", 1)
            c.set(x, y, col_px)

    # Fluted racing-green & gilded_brass Victorian market corner columns on col 0 & col 3
    for y in range(40):
        ty = y % 16
        ring = ty in (0, 8)
        c.set(0, y, R("british_racing_green", 0))
        c.set(1, y, R("tarnished_silver", 12) if ring else R("glazed_emerald", 9))
        c.set(2, y, R("tarnished_silver", 10 if ring else 8))
        c.set(3, y, R("british_racing_green", 4 if not ring else 7))
        c.set(4, y, R("british_racing_green", 1))

        c.set(63, y, R("british_racing_green", 0))
        c.set(62, y, R("british_racing_green", 3 if not ring else 6))
        c.set(61, y, R("tarnished_silver", 9 if ring else 7))
        c.set(60, y, R("glazed_emerald", 8) if not ring else R("tarnished_silver", 11))
        c.set(59, y, R("british_racing_green", 1))

    # Col 2 (x=38..41): Gilded-brass & enameled emerald Corinthian market pilaster
    for y in range(40):
        ty = y % 16
        ring = ty in (0, 7, 8, 15) or y in (4, 5)
        c.set(37, y, darken_px(c.get(37, y), 1))
        c.set(42, y, R("british_racing_green", 0))
        if ring:
            hi = (y == 4) or (ty in (0, 8))
            c.set(37, y, R("tarnished_silver", 10 if hi else 7))
            c.set(38, y, R("tarnished_silver", 12 if hi else 9))
            c.set(39, y, R("tarnished_silver", 10 if hi else 8))
            c.set(40, y, R("tarnished_silver", 8 if hi else 6))
            c.set(41, y, R("tarnished_silver", 5))
        else:
            c.set(38, y, R("glazed_emerald", 10))
            c.set(39, y, R("tarnished_silver", 9 if ty % 4 == 2 else 7))
            c.set(40, y, R("british_racing_green", 5))
            c.set(41, y, R("british_racing_green", 2))

    # Row 0 (y=0..3): 4px under-eave cast shadow
    for y in range(4):
        steps = 3 if y < 2 else (2 if y == 2 else 1)
        for x in range(64):
            c.set(x, y, R("british_racing_green", 0) if x in (0, 63) else darken_px(c.get(x, y), steps))

    # Row 2 (y=40..47): Gilded brass sill + cast_iron_olive & glazed_emerald plinth
    for x in range(64):
        tx = x % 16
        if x in (0, 63):
            c.set(x, 40, R("british_racing_green", 0))
        elif tx in (7, 15):
            c.set(x, 40, R("tarnished_silver", 6))
        else:
            c.set(x, 40, R("tarnished_silver", 11 if tx % 8 in (0, 1, 2) else 8))

    for y in range(41, 47):
        for x in range(64):
            if x in (0, 63):
                c.set(x, y, R("british_racing_green", 0))
                continue
            bx = (x % 16) % 8
            if y == 41:
                c.set(x, y, R("cast_iron_olive", 1 if bx == 7 else 2))
            elif bx == 7 or y == 46:
                c.set(x, y, R("cast_iron_olive", 2))
            elif y in (42, 45) and bx in (1, 5):
                c.set(x, y, R("tarnished_silver", 9 if y == 42 else 6))
            elif y == 42:
                c.set(x, y, R("glazed_emerald", 6) if bx < 4 else R("cast_iron_olive", 7))
            elif y in (43, 44):
                c.set(x, y, R("british_racing_green", 4) if bx < 5 else R("cast_iron_olive", 5))
            else:
                c.set(x, y, R("cast_iron_olive", 3))

    for x in range(37, 43):
        c.set(x, 40, R("tarnished_silver", 12 if x < 40 else 8))
    for y in range(41, 47):
        c.set(37, y, R("tarnished_silver", 9 if y == 42 else 7))
        c.set(38, y, R("glazed_emerald", 7 if y == 42 else 5))
        c.set(39, y, R("british_racing_green", 5))
        c.set(40, y, R("cast_iron_olive", 4))
        c.set(41, y, R("tarnished_silver", 5))
        c.set(42, y, R("british_racing_green", 0))

    for x in range(64):
        c.set(x, 47, R("british_racing_green", 0))

    return c.im


# ---------------------------------------------------------------------------
# 5f. sp-v2-wall-burnished-copper-plate (64x48 = 4x3 tiles)
#     Newly-forged russet-salmon boiler copper sheets (burnished_copper +
#     terracotta_ornament) with verdigris_mint oxidized rivet lap seams.
# ---------------------------------------------------------------------------
def build_burnished_copper_plate() -> Image.Image:
    c = Canvas(64, 48, R("burnished_copper", 6))

    for y in range(40):
        ty = y % 16
        prow = ty // 8
        py = ty % 8
        shift = 0 if prow == 0 else 8

        for x in range(64):
            tx = x % 16
            px_in = (tx - shift) % 16
            gh = hash2d(tx, ty, 761)

            if py == 7 or px_in == 15:
                # Oxidized verdigris_mint & dark copper lap seam
                if (px_in + py) % 3 == 0:
                    col_px = R("verdigris_mint", 4 if py == 7 else 5)
                else:
                    col_px = R("burnished_copper", 1 if (py == 7 and px_in == 15) else 2)
            elif py == 0:
                col_px = R("burnished_copper", 10 if (px_in < 10 and gh % 3 != 0) else 8)
            elif px_in == 0:
                col_px = R("burnished_copper", 9 if py < 5 else 7)
            elif py in (1, 5) and px_in in (2, 6, 10, 13):
                # Verdigris-haloed copper & brass boiler rivets
                col_px = R("verdigris_mint", 9) if (px_in in (6, 13) and py == 5) else R("tarnished_silver", 11 if py == 1 else 8)
            elif py == 6 and px_in in (5, 6, 7, 12, 13):
                col_px = R("verdigris_mint", 6 if px_in in (6, 13) else 4)
            else:
                if (gh % 7) == 0:
                    col_px = R("terracotta_ornament", 8 if py <= 3 else 6)
                elif py <= 2:
                    col_px = R("burnished_copper", 8 if gh % 3 != 0 else 9)
                elif py <= 4:
                    col_px = R("burnished_copper", 7) if gh % 2 == 0 else R("terracotta_ornament", 7)
                else:
                    col_px = R("burnished_copper", 5) if gh % 3 != 0 else R("terracotta_ornament", 5)
            c.set(x, y, col_px)

    # Verdigris-patinated & burnished-copper bolted corner straps on col 0 & col 3
    for y in range(40):
        ty = y % 16
        gusset = ty in (0, 1, 2, 8, 9)
        rivet = ty in (1, 5, 9, 13)

        c.set(0, y, R("burnished_copper", 0))
        c.set(1, y, R("burnished_copper", 11) if not rivet else R("tarnished_silver", 12))
        c.set(2, y, R("verdigris_mint", 8 if rivet else 6))
        c.set(3, y, R("burnished_copper", 4))
        if gusset:
            c.set(4, y, R("verdigris_mint", 7 if ty in (0, 8) else 5))
            c.set(5, y, R("burnished_copper", 2))

        c.set(63, y, R("burnished_copper", 0))
        c.set(62, y, R("burnished_copper", 4))
        c.set(61, y, R("verdigris_mint", 7 if rivet else 5))
        c.set(60, y, R("burnished_copper", 9) if not rivet else R("tarnished_silver", 10))
        if gusset:
            c.set(59, y, R("verdigris_mint", 6 if ty in (0, 8) else 4))
            c.set(58, y, R("burnished_copper", 2))

    # Col 2 (x=38..41): Burnished-copper & verdigris_mint flanged boiler stanchion pilaster
    for y in range(40):
        ty = y % 16
        rivet = (ty % 4 == 2)
        collar = ty in (7, 8)
        c.set(37, y, darken_px(c.get(37, y), 1))
        c.set(42, y, R("burnished_copper", 0))
        if collar:
            c.set(37, y, R("verdigris_mint", 8 if ty == 7 else 6))
            c.set(38, y, R("burnished_copper", 11 if ty == 7 else 9))
            c.set(39, y, R("verdigris_mint", 9 if ty == 7 else 7))
            c.set(40, y, R("burnished_copper", 7 if ty == 7 else 5))
            c.set(41, y, R("verdigris_mint", 4))
        else:
            c.set(38, y, R("tarnished_silver", 11) if rivet else R("burnished_copper", 10))
            c.set(39, y, R("verdigris_mint", 7) if rivet else R("burnished_copper", 7))
            c.set(40, y, R("terracotta_ornament", 5))
            c.set(41, y, R("verdigris_mint", 4) if rivet else R("burnished_copper", 3))

    # Row 0 (y=0..3): 4px under-eave cast shadow
    for y in range(4):
        steps = 3 if y < 2 else (2 if y == 2 else 1)
        for x in range(64):
            c.set(x, y, R("burnished_copper", 0) if x in (0, 63) else darken_px(c.get(x, y), steps))

    # Row 2 (y=40..47): Verdigris-copper water-table lip + boiler_soot / bronze plinth
    for x in range(64):
        tx = x % 16
        if x in (0, 63):
            c.set(x, 40, R("burnished_copper", 0))
        elif tx in (7, 15):
            c.set(x, 40, R("verdigris_mint", 5))
        else:
            c.set(x, 40, R("verdigris_mint", 9) if tx % 8 in (0, 1, 2) else R("burnished_copper", 9))

    for y in range(41, 47):
        for x in range(64):
            if x in (0, 63):
                c.set(x, y, R("burnished_copper", 0))
                continue
            bx = (x % 16) % 8
            if y == 41:
                c.set(x, y, R("boiler_soot", 1 if bx == 7 else 2))
            elif bx == 7 or y == 46:
                c.set(x, y, R("boiler_soot", 2))
            elif y in (42, 45) and bx in (1, 5):
                c.set(x, y, R("burnished_copper", 9 if y == 42 else 6))
            elif y == 42:
                c.set(x, y, R("burnished_copper", 7 if bx < 4 else 5))
            elif y in (43, 44):
                c.set(x, y, R("boiler_soot", 6 if bx < 5 else 4))
            else:
                c.set(x, y, R("boiler_soot", 3))

    for x in range(37, 43):
        c.set(x, 40, R("burnished_copper", 11 if x < 40 else 8))
    for y in range(41, 47):
        c.set(37, y, R("verdigris_mint", 8 if y == 42 else 6))
        c.set(38, y, R("burnished_copper", 9 if y == 42 else 7))
        c.set(39, y, R("burnished_copper", 6))
        c.set(40, y, R("boiler_soot", 4))
        c.set(41, y, R("verdigris_mint", 4))
        c.set(42, y, R("burnished_copper", 0))

    for x in range(64):
        c.set(x, 47, R("burnished_copper", 0))

    return c.im


# ---------------------------------------------------------------------------
# 5g. sp-v2-wall-sage-half-timber (64x48 = 4x3 tiles)
#     Celadon-sage lime plaster (sage_stucco) with walnut_burl dark timber
#     corner posts & pilaster, brass bolts, and red_sandstone workshop plinth.
#     CRITICAL: NO mid-tile horizontal beams just like timber-industrial!
# ---------------------------------------------------------------------------
def build_sage_half_timber() -> Image.Image:
    c = Canvas(64, 48, R("sage_stucco", 8))

    # 16px-periodic celadon-sage lime plaster across y=0..39 (NO mid-tile horizontal beams!)
    for y in range(40):
        ty = y % 16
        for x in range(64):
            tx = x % 16
            gh = hash2d(tx, ty, 809)
            patch = hash2d(tx // 2, ty // 2, 821)

            if y == 38:
                c.set(x, y, R("walnut_burl", 7 if gh % 2 == 0 else 6))
            elif y == 39:
                c.set(x, y, R("walnut_burl", 3 if gh % 3 == 0 else 2))
            else:
                v = patch % 6
                if v == 0:
                    col_px = R("sage_stucco", 10 if gh % 3 != 0 else 9)
                elif v == 1:
                    col_px = R("sage_stucco", 7 if gh % 2 == 0 else 8)
                elif v == 2:
                    col_px = R("sage_stucco", 9 if gh % 2 == 0 else 8)
                elif v == 3:
                    col_px = R("sage_stucco", 6 if gh % 3 == 0 else 8)
                else:
                    col_px = R("sage_stucco", 8)
                c.set(x, y, col_px)

    # Row 0 (y=0..3): Top walnut_burl & brass-bolted wall-plate beam under roof eave shadow
    for x in range(64):
        gh = hash2d(x % 16, 1, 827)
        c.set(x, 0, R("walnut_burl", 0))
        c.set(x, 1, R("walnut_burl", 2 if gh % 2 == 0 else 1))
        c.set(x, 2, R("tarnished_silver", 9) if (x % 8 == 4) else R("walnut_burl", 4))
        c.set(x, 3, R("sage_stucco", 4 if gh % 2 == 0 else 5))

    # Vertical walnut_burl timber corner posts on col 0 & col 3 + top-only knee-brace gussets
    for y in range(40):
        gh = hash2d(2, y, 839)
        is_bolt = y in (6, 14, 22, 30, 36)

        c.set(0, y, R("walnut_burl", 0))
        if y < 2:
            c.set(1, y, R("walnut_burl", 1))
            c.set(2, y, R("walnut_burl", 1))
            c.set(3, y, R("walnut_burl", 0))
        else:
            c.set(1, y, R("walnut_burl", 8 if gh % 3 != 0 else 9))
            c.set(2, y, R("tarnished_silver", 10) if is_bolt else R("walnut_burl", 6 if gh % 2 == 0 else 5))
            c.set(3, y, R("walnut_burl", 1))
            if 3 < y < 38:
                c.set(4, y, R("sage_stucco", 6))

        c.set(63, y, R("walnut_burl", 0))
        if y < 2:
            c.set(60, y, R("walnut_burl", 1))
            c.set(61, y, R("walnut_burl", 1))
            c.set(62, y, R("walnut_burl", 0))
        else:
            c.set(60, y, R("walnut_burl", 7 if gh % 3 != 0 else 6))
            c.set(61, y, R("tarnished_silver", 9) if is_bolt else R("walnut_burl", 4))
            c.set(62, y, R("walnut_burl", 1))

        brace_step = (y - 3) if (3 <= y <= 4) else -1
        if brace_step in (0, 1):
            bw = 2 - brace_step
            for d in range(bw):
                c.set(4 + d, y, R("walnut_burl", 6 if d == 0 else 3))
                c.set(59 - d, y, R("walnut_burl", 6 if d == bw - 1 else 3))
            c.set(4 + bw, y, R("sage_stucco", 5))

    # Col 2 (x=38..41): Centered vertical walnut_burl stud post + top knee braces
    for y in range(40):
        gh = hash2d(39, y, 853)
        is_bolt = y in (6, 14, 22, 30, 36)
        brace_step = (y - 3) if (3 <= y <= 4) else -1
        if brace_step in (0, 1):
            off = 2 - brace_step
            lx, rx = 38 - off, 41 + off
            c.set(lx, y, R("walnut_burl", 7))
            if off == 2:
                c.set(lx + 1, y, R("walnut_burl", 4))
            c.set(rx, y, R("walnut_burl", 3))
            if off == 2:
                c.set(rx - 1, y, R("walnut_burl", 5))
            c.set(rx + 1, y, R("sage_stucco", 5))

        if y < 2:
            for px_x in range(38, 42):
                c.set(px_x, y, R("walnut_burl", 1 if px_x < 40 else 0))
        else:
            c.set(38, y, R("walnut_burl", 8 if gh % 3 != 0 else 9))
            c.set(39, y, R("tarnished_silver", 11) if is_bolt else R("walnut_burl", 6))
            c.set(40, y, R("walnut_burl", 4))
            c.set(41, y, R("walnut_burl", 1))
            if 2 < y < 38:
                c.set(42, y, R("sage_stucco", 5 if brace_step >= 0 else 6))

    # Row 2 (y=40..47): Cotswold sill + warm red_sandstone & yorkstone workshop plinth
    for x in range(64):
        tx = x % 16
        if x in (0, 63):
            c.set(x, 40, R("walnut_burl", 0))
        elif tx in (7, 15):
            c.set(x, 40, R("pewter_zinc", 5))
        else:
            c.set(x, 40, R("tarnished_silver", 10 if tx % 8 in (0, 1, 2) else 8))

    for y in range(41, 47):
        py = y - 41
        pcourse = py // 3
        pcy = py % 3
        pshift = 0 if pcourse == 0 else 4
        for x in range(64):
            if x in (0, 63):
                c.set(x, y, R("walnut_burl", 0))
                continue
            tx = x % 16
            bx = ((tx - pshift) % 16) % 8
            gh = hash2d(tx, y, 859)
            if y == 41 and bx == 7:
                c.set(x, y, R("red_sandstone", 1))
            elif (pcy == 2 and y < 46) or bx == 7:
                c.set(x, y, R("pewter_zinc", 3) if gh % 3 == 0 else R("red_sandstone", 3))
            else:
                if pcy == 0:
                    c.set(x, y, R("red_sandstone", 8 if bx < 4 else 7))
                elif pcy == 1:
                    c.set(x, y, R("red_sandstone", 6) if gh % 2 == 0 else R("pewter_zinc", 6))
                else:
                    c.set(x, y, R("red_sandstone", 4))

    for x in range(64):
        c.set(x, 47, R("walnut_burl", 0))

    return c.im


# ---------------------------------------------------------------------------
# 5h. sp-v2-wall-portland-imperial (64x48 = 4x3 tiles)
#     Crisp cream-white Imperial Portland stone ashlar (portland_ivory +
#     lavender_ashlar subtle shade) with rusticated quoins and antique_bronze
#     fluted classical pilaster + granite_blue foundation plinth.
# ---------------------------------------------------------------------------
def build_portland_imperial() -> Image.Image:
    c = Canvas(64, 48, R("portland_ivory", 9))

    for y in range(40):
        ty = y % 16
        course = ty // 4
        cy = ty % 4
        shift = 0 if (course % 2 == 0) else 4

        for x in range(64):
            tx = x % 16
            col = x // 16
            u = (tx - shift) % 16
            bidx = u // 8
            bx = u % 8

            wraps_seam = (course % 2 == 1) and (bidx == 1)
            col_salt = 0 if wraps_seam else col
            bhash = hash2d(bidx + col_salt * 11, course, 907)
            ghash = hash2d(tx + col_salt * 5, ty, 911)

            if cy == 3 or bx == 7:
                if cy == 3 and bx == 7:
                    col_px = R("portland_ivory", 4)
                elif cy == 3:
                    col_px = R("portland_ivory", 6) if (ghash % 3 != 0) else R("lavender_ashlar", 7)
                else:
                    col_px = R("portland_ivory", 7 if cy == 0 else 6)
            else:
                pick = bhash % 6
                if pick == 0:
                    # Subtle cool lavender-marble ashlar block
                    if cy == 0:
                        col_px = R("lavender_ashlar", 11 if bx < 5 else 10)
                    elif cy == 1:
                        col_px = R("lavender_ashlar", 10 if ghash % 2 == 0 else 9)
                    else:
                        col_px = R("lavender_ashlar", 8)
                elif pick == 1:
                    # Warm cream-ivory Imperial block
                    if cy == 0:
                        col_px = R("tarnished_silver", 13 if bx < 4 else 12)
                    elif cy == 1:
                        col_px = R("portland_ivory", 10)
                    else:
                        col_px = R("portland_ivory", 8)
                else:
                    # Crisp bright Imperial Portland stone
                    if cy == 0:
                        col_px = R("portland_ivory", 11 if bx < 5 else 10)
                    elif cy == 1:
                        col_px = R("portland_ivory", 10 if ghash % 3 != 0 else 9)
                    else:
                        col_px = R("portland_ivory", 8 if bx >= 4 else 9)

            if y in (38, 39) and (ghash % 2 == 0):
                col_px = darken_px(col_px, 1)
            c.set(x, y, col_px)

    # Rusticated Imperial Portland quoins with antique_bronze corner fillet on col 0 & col 3
    for y in range(40):
        ty = y % 16
        if ty < 8:
            qy, qh, qw = ty, 8, 4
        elif ty < 12:
            qy, qh, qw = ty - 8, 4, 3
        else:
            qy, qh, qw = ty - 12, 4, 3

        c.set(0, y, R("portland_ivory", 0))
        for dx in range(qw):
            px_x = 1 + dx
            if qy == qh - 1:
                qcol = R("burnished_copper", 5) if dx == 0 else R("portland_ivory", 5)
            elif dx == qw - 1:
                qcol = R("portland_ivory", 6 if qy > 0 else 8)
            elif qy == 0 or dx == 0:
                qcol = R("portland_ivory", 11)
            else:
                qcol = R("portland_ivory", 10)
            c.set(px_x, y, qcol)

        c.set(63, y, R("portland_ivory", 0))
        for dx in range(qw):
            px_x = 63 - qw + dx
            if qy == qh - 1:
                qcol = R("portland_ivory", 4)
            elif dx == 0:
                qcol = R("portland_ivory", 6)
            elif qy == 0:
                qcol = R("portland_ivory", 11 if dx < qw - 1 else 9)
            elif dx == qw - 1:
                qcol = R("burnished_copper", 5)
            else:
                qcol = R("portland_ivory", 9)
            c.set(px_x, y, qcol)

    # Col 2 (x=38..41): Fluted antique_bronze & gilded_brass classical pilaster
    for y in range(40):
        ty = y % 16
        c.set(37, y, darken_px(c.get(37, y), 1))
        c.set(42, y, darken_px(c.get(42, y), 2))
        if y in (4, 5):
            # Classical Corinthian bronze & gold capital
            c.set(37, y, R("tarnished_silver", 11 if y == 4 else 8))
            c.set(38, y, R("tarnished_silver", 12 if y == 4 else 10))
            c.set(39, y, R("burnished_copper", 11 if y == 4 else 9))
            c.set(40, y, R("burnished_copper", 9 if y == 4 else 7))
            c.set(41, y, R("burnished_copper", 6 if y == 4 else 4))
            c.set(42, y, R("portland_ivory", 1))
        elif ty in (0, 8):
            c.set(38, y, R("burnished_copper", 11))
            c.set(39, y, R("tarnished_silver", 10))
            c.set(40, y, R("burnished_copper", 8))
            c.set(41, y, R("burnished_copper", 5))
        else:
            # Crisp vertical fluting in antique_bronze
            c.set(38, y, R("burnished_copper", 10))
            c.set(39, y, R("burnished_copper", 7 if ty % 2 == 0 else 8))
            c.set(40, y, R("burnished_copper", 9 if ty % 2 == 0 else 6))
            c.set(41, y, R("burnished_copper", 3))

    # Row 0 (y=0..3): 4px under-eave shadow
    for y in range(4):
        steps = 3 if y < 2 else (2 if y == 2 else 1)
        for x in range(64):
            c.set(x, y, R("portland_ivory", 0) if x in (0, 63) else darken_px(c.get(x, y), steps))

    # Row 2 (y=40..47): Antique bronze ledge + dressed granite_blue Imperial plinth
    for x in range(64):
        tx = x % 16
        if x in (0, 63):
            c.set(x, 40, R("portland_ivory", 0))
        elif tx in (7, 15):
            c.set(x, 40, R("burnished_copper", 6))
        else:
            c.set(x, 40, R("burnished_copper", 10 if tx % 8 in (0, 1, 2) else 8))

    for y in range(41, 47):
        py = y - 41
        pcourse = py // 3
        pcy = py % 3
        pshift = 2 if pcourse == 0 else 6
        for x in range(64):
            if x in (0, 63):
                c.set(x, y, R("portland_ivory", 0))
                continue
            tx = x % 16
            bx = ((tx - pshift) % 16) % 8
            gh = hash2d(tx, y, 919)
            if y == 41:
                c.set(x, y, R("granite_blue", 2 if bx != 7 else 1))
            elif (pcy == 2 and y < 46) or bx == 7:
                c.set(x, y, R("granite_blue", 3))
            else:
                if pcy == 0:
                    c.set(x, y, R("granite_blue", 8 if bx < 5 else 7))
                elif pcy == 1:
                    c.set(x, y, R("granite_blue", 6) if gh % 2 == 0 else R("pewter_zinc", 6))
                else:
                    c.set(x, y, R("granite_blue", 4))

    for x in range(37, 43):
        c.set(x, 40, R("tarnished_silver", 11) if x in (37, 38) else R("burnished_copper", 9 if x < 41 else 6))
    for y in range(41, 47):
        c.set(37, y, R("burnished_copper", 9 if y in (42, 45) else 7))
        c.set(38, y, R("burnished_copper", 8 if y != 41 else 5))
        c.set(39, y, R("burnished_copper", 6))
        c.set(40, y, R("burnished_copper", 4))
        c.set(41, y, R("burnished_copper", 2))
        c.set(42, y, R("portland_ivory", 0))

    for x in range(64):
        c.set(x, 47, R("portland_ivory", 0))

    return c.im


# ---------------------------------------------------------------------------
# 6. sp-v2-band-brass-girder (48x16 = 3x1 tiles: Left, MidRepeat, Right)
#    Riveted brass & dark-iron I-beam fascia corbel band between storeys.
# ---------------------------------------------------------------------------
def build_brass_girder() -> Image.Image:
    """Riveted gunmetal-steel & russet-copper I-beam fascia corbel band (0% yellow!)."""
    c = Canvas(48, 16, R("kuro", 2))

    for x in range(48):
        if x in (0, 47):
            for y in range(3):
                c.set(x, y, R("prussian_iron", 0))
            continue
        bx = x % 8
        c.set(x, 0, R("tarnished_silver", 11) if bx in (1, 2, 3, 4) else R("pewter_zinc", 8))
        c.set(x, 1, R("steel", 4) if bx != 7 else R("steel", 3))
        c.set(x, 2, R("prussian_iron", 1))

    for y in range(3, 10):
        for x in range(48):
            if x in (0, 47):
                c.set(x, y, R("prussian_iron", 0))
                continue
            if x == 1:
                c.set(x, y, R("burnished_copper", 7) if y in (4, 8) else R("steel", 4))
                continue
            if x == 46:
                c.set(x, y, R("burnished_copper", 4) if y in (4, 8) else R("steel", 2))
                continue

            bx = x % 8
            if bx in (2, 3, 4):
                if bx == 2:
                    col_px = R("tarnished_silver", 10) if y in (4, 7) else R("burnished_copper", 7)
                elif bx == 3:
                    col_px = R("burnished_copper", 5) if y != 6 else R("burnished_copper", 4)
                else:
                    col_px = R("prussian_iron", 2)
                c.set(x, y, col_px)
            else:
                if y == 3 or bx == 5:
                    col_px = R("prussian_iron", 0) if y == 3 else R("prussian_iron", 1)
                elif y in (5, 8) and bx in (0, 6):
                    col_px = R("steel", 5)
                else:
                    col_px = R("steel", 2) if y in (5, 6) else R("prussian_iron", 2)
                c.set(x, y, col_px)

    for x in range(48):
        if x in (0, 47):
            for y in (10, 11, 12):
                c.set(x, y, R("prussian_iron", 0))
            continue
        bx = x % 8
        c.set(x, 10, R("pewter_zinc", 9) if bx in (2, 3, 4) else R("steel", 4))
        c.set(x, 11, R("burnished_copper", 7) if bx in (1, 5) else R("steel", 3))
        c.set(x, 12, R("prussian_iron", 0))

    for y in range(13, 16):
        for x in range(48):
            if x in (0, 47):
                c.set(x, y, R("prussian_iron", 0))
            elif y == 13:
                c.set(x, y, R("prussian_iron", 0) if (x % 8 in (2, 3, 4, 5)) else R("ink", 0))
            elif y == 14:
                c.set(x, y, R("ink", 1) if (x % 8 not in (3, 4)) else R("kuro", 1))
            else:
                c.set(x, y, R("stone", 1) if (x % 2 == 0) else R("pavement", 1))

    return c.im


# ---------------------------------------------------------------------------
# 7. sp-v2-parapet-iron-rail (48x16 = 3x1 tiles: Left, MidRepeat, Right)
#    Cast-iron & stone factory parapet railing with brass finials!
#    - y=0..6: Ornate stone/brass corner & mid piers + wrought-iron balusters
#              with crisp sky gaps between balusters (binary alpha {0, 255}!)
#    - y=7..9: Continuous sunlit 3/4 stone & iron coping ledge (100% opaque!)
#    - y=10..15: Continuous riveted iron & stone factory cornice + corbel brackets (100% opaque!)
# ---------------------------------------------------------------------------
def build_parapet_iron_rail() -> Image.Image:
    c = Canvas(48, 16, TRANSPARENT)

    # Pier spans: Left corner (0..4), Mid pier (22..25), Right corner (43..47)
    def pier_info(x: int) -> tuple[bool, int, int]:
        for pl, pr in ((0, 4), (22, 25), (43, 47)):
            if pl <= x <= pr:
                return True, pl, pr
        return False, -1, -1

    # 1. Piers & wrought-iron railing (y=0..9)
    for x in range(48):
        is_p, pl, pr = pier_info(x)
        if is_p:
            # Brass ball finial cap on pier top (y=0..1)
            mid_p = (pl + pr) // 2
            if abs(x - mid_p) <= 1:
                c.set(x, 0, R("tarnished_silver", 11) if x <= mid_p else R("orange", 3))
                c.set(x, 1, R("orange", 4) if x <= mid_p else R("kuro", 0))
            # Stone & iron pier cap + body (y=2..9)
            for y in range(2, 10):
                if x in (0, 47) or x in (pl, pr) and y == 2:
                    c.set(x, y, R("kuro", 0))
                elif y in (2, 3):
                    c.set(x, y, R("stone", 6 if x < pr - 1 else 3))
                elif x == pr:
                    c.set(x, y, R("kuro", 1))
                else:
                    c.set(x, y, R("stone", 5 if x == pl + 1 else 4))
        else:
            # Top wrought-iron handrail with brass sheen at y=2..3
            c.set(x, 2, R("steel", 4) if (x % 4 != 0) else R("tarnished_silver", 9))
            c.set(x, 3, R("kuro", 0))
            # Vertical wrought-iron balusters every 3px (leaving 2px sky gaps at y=4..6!)
            if (x % 3) == 1:
                c.set(x, 4, R("steel", 3))
                c.set(x, 5, R("kuro", 2))
                c.set(x, 6, R("kuro", 0))
            elif (x % 3) == 2 and x in (8, 17, 31, 38):
                # Subtle decorative iron ring tie at y=5
                c.set(x, 5, R("kuro", 1))

            # Continuous 3/4 sunlit stone coping sill across y=7..9 (100% opaque!)
            c.set(x, 7, R("kuro", 1))
            c.set(x, 8, R("stone", 6) if (x % 8 < 5) else R("stone", 5))
            c.set(x, 9, R("stone", 4) if (x % 8 != 7) else R("stone", 3))

    # 2. Continuous factory cornice & riveted iron/stone corbel brackets (y=10..15, 100% opaque!)
    for y in range(10, 16):
        for x in range(48):
            if x in (0, 47):
                c.set(x, y, R("kuro", 0))
                continue
            if x in (45, 46):
                c.set(x, y, R("pavement", 2 if (x == 45 and y == 11) else 1))
                continue

            bx = x % 8
            if y == 10:
                c.set(x, y, R("tarnished_silver", 9) if bx in (1, 2, 3) else R("orange", 3))
            elif y == 11:
                c.set(x, y, R("kuro", 1))
            elif y == 12:
                c.set(x, y, R("stone", 5) if bx < 4 else R("pavement", 4))
            else:
                # y=13..15: 8px-periodic cast-iron & stone corbel brackets + shadow pockets
                if bx < 4:
                    if bx == 0:
                        c.set(x, y, R("steel", 4) if y < 15 else R("kuro", 1))
                    elif bx in (1, 2):
                        c.set(x, y, R("stone", 4 if y == 13 else 3))
                    else:
                        c.set(x, y, R("pavement", 2))
                else:
                    c.set(x, y, R("kuro", 0 if y == 13 else 1))

    return c.im


# ---------------------------------------------------------------------------
# Strict Verification & Preview Builder (/tmp/sp_v2_walls_preview.png)
# ---------------------------------------------------------------------------
def assert_invariants(im: Image.Image, stem: str, expected_size: tuple[int, int], *, is_parapet: bool = False) -> None:
    if im.size != expected_size:
        raise RuntimeError(f"{stem}: expected {expected_size}, got {im.size}")
    px = im.load()
    assert px is not None
    w, h = im.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise RuntimeError(f"{stem}: semi-transparent alpha={a} at ({x},{y})")
            if a == 255 and (r, g, b) == (0, 0, 0):
                raise RuntimeError(f"{stem}: pure black at ({x},{y})")
            if not is_parapet and a != 255:
                raise RuntimeError(f"{stem}: expected 100% opaque, got alpha=0 at ({x},{y})")
            if is_parapet and y >= 7 and a != 255:
                raise RuntimeError(f"{stem}: parapet y>=7 must be 100% opaque, got alpha=0 at ({x},{y})")


def main() -> None:
    specs: list[tuple[str, tuple[int, int], Image.Image, bool]] = [
        (STEM_VICTORIAN_BRICK, (64, 48), build_victorian_brick(), False),
        (STEM_BRASS_IRON, (64, 48), build_brass_iron(), False),
        (STEM_SOOT_ASHLAR, (64, 48), build_soot_ashlar(), False),
        (STEM_TIMBER_INDUSTRIAL, (64, 48), build_timber_industrial(), False),
        (STEM_COPPER_ARCADE, (64, 32), build_copper_arcade(), False),
        (STEM_BATH_HONEY_STONE, (64, 48), build_bath_honey_stone(), False),
        (STEM_OXBLOOD_GLAZED, (64, 48), build_oxblood_glazed(), False),
        (STEM_PRUSSIAN_ENAMEL_IRON, (64, 48), build_prussian_enamel_iron(), False),
        (STEM_RACING_GREEN_ARCADE, (64, 48), build_racing_green_arcade(), False),
        (STEM_BURNISHED_COPPER_PLATE, (64, 48), build_burnished_copper_plate(), False),
        (STEM_SAGE_HALF_TIMBER, (64, 48), build_sage_half_timber(), False),
        (STEM_PORTLAND_IMPERIAL, (64, 48), build_portland_imperial(), False),
        (STEM_BRASS_GIRDER, (48, 16), build_brass_girder(), False),
        (STEM_PARAPET_IRON_RAIL, (48, 16), build_parapet_iron_rail(), True),
    ]

    for stem, sz, im, is_parapet in specs:
        assert_invariants(im, stem, sz, is_parapet=is_parapet)
        out_path = save_png(im, f"{stem}.png")
        print(f"OK {out_path.name:38s} {im.width:2d}x{im.height:<2d} (pv=0, av=0, black=0)")


if __name__ == "__main__":
    main()
