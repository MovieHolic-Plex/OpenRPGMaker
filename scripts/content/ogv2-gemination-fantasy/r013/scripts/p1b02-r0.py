import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE_HEX = {
    "ink": ["#1a1226", "#2b203f", "#3d2f52"],
    "concrete": ["#3a3452", "#544c68", "#706a80", "#908a94", "#b0aaa6", "#cdc8ba", "#e6e2d0"],
    "pavement": ["#2a2640", "#403a56", "#5a546c", "#767084", "#948e98", "#b2aca8", "#cec8bc"],
    "asphalt": ["#1c1a2c", "#2a2838", "#3a3848", "#4c4a5a", "#615f6e", "#787684"],
    "steel": ["#1c1c2c", "#30303f", "#484a58", "#646874", "#848a92", "#a8aeb0", "#cdd2d0"],
    "tile": ["#1e2440", "#2c3858", "#3e5070", "#546a88", "#7088a0", "#92a8b8", "#b8c8d0"],
    "glass": ["#0e1630", "#162a4a", "#224868", "#346a86", "#5490a8", "#86b8c8", "#c4e0e4"],
    "white": ["#6e6a84", "#9490a4", "#b4b0be", "#d0ccd4", "#e4e0e2", "#f2eeea", "#fcfaf4"],
    "coolwhite": ["#5c6480", "#8088a0", "#a4acbe", "#c4cad6", "#dde2e8", "#eef2f2"],
    "cream": ["#5e4f5c", "#857466", "#ab9a78", "#cdbd92", "#e4d6a8", "#f2e8c4", "#faf3dc"],
    "kinari": ["#6e5a6a", "#94808a", "#b8a49e", "#d6c4b4", "#ecd6c6", "#f6ead8"],
    "stone": ["#2b203f", "#4a3a52", "#6d6363", "#928484", "#aa9a94", "#c4b8ac", "#dcd4c4"],
    "flagstone": ["#2a2a30", "#44443e", "#605f52", "#7e7c68", "#9c9a82", "#bab8a0"],
    "wood": ["#1e1420", "#33202a", "#4a2e2c", "#633f2e", "#7e5536", "#9b6f44", "#b88c5c"],
    "cedar": ["#3b2634", "#5a3b38", "#7a543e", "#9a7048", "#b88e5c", "#d2ac78", "#e6c898"],
    "darkwood": ["#140c14", "#22141c", "#331e22", "#462a28", "#5c3a30", "#744e3c"],
    "floorwood": ["#3c1e24", "#5c3020", "#804818", "#a4662c", "#c48a48", "#dcb070"],
    "rooftile": ["#2b203f", "#562945", "#7a3440", "#a04a38", "#c67832", "#e0a04c", "#ecdb95"],
    "brick": ["#2e1830", "#4a2236", "#6b2c2b", "#893437", "#a8503e", "#c47452", "#dc9c74"],
    "soil": ["#2a1a24", "#44282a", "#604034", "#7e5c44", "#9c7a5a", "#b89a78"],
    "straw": ["#3c3020", "#5f5230", "#857644", "#aa9c5c", "#cabe7c", "#e4dca4"],
    "foliage": ["#0e2024", "#163428", "#204c2c", "#2f6a36", "#4b8c3c", "#73b83e", "#a4d468"],
    "moss": ["#232a1c", "#3a4526", "#566432", "#768644", "#98a85e", "#bcc884"],
    "red": ["#3a1030", "#641a30", "#8e2a30", "#b84434", "#d86a44", "#ee9a6a"],
    "orange": ["#4a2028", "#783420", "#a85420", "#d07a2c", "#e8a448", "#f6cc7c"],
    "yellow": ["#4a3020", "#7a5420", "#aa8024", "#d4ac38", "#ecd060", "#f8eca0"],
    "green": ["#0e2a2c", "#164838", "#247048", "#3c9858", "#68bc74", "#a0dca0"],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": ["#2c1024", "#4c1428", "#701c2c", "#942c30", "#b44c3c", "#d07850"],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": ["#604034", "#7e5c44", "#8d6b4f", "#9c7a5a", "#a98866", "#b89a78"],
    "tarmac": ["#2a2838", "#3a3848", "#434151", "#4c4a5a", "#565464", "#615f6e"],
    "lane": ["#6f6a7c", "#7c7786", "#85808d", "#8d8894", "#969199", "#a09ba1"],
    "kawara": ["#1b1a33", "#2a2c4a", "#3b4263", "#51597c", "#6a7592", "#8a94a8", "#adb3ba", "#d2d2cc"],
    "ibushi": ["#1f1c2e", "#302e42", "#464558", "#5f5f70", "#7c7d88", "#9c9ca0", "#bdbcb6", "#dcd9cc"],
    "kuro": ["#14121f", "#201e30", "#2f2e42", "#414257", "#575a6c", "#727685", "#949aa2", "#b9bdbc"],
    "cha": ["#24142a", "#3d1f30", "#5a2e33", "#77423a", "#95593f", "#b47a4c", "#d0a068", "#e8c890"],
    "midori": ["#12222c", "#1c3638", "#2a4e48", "#3d6a5a", "#588868", "#7ea67e", "#a8c49a", "#d0dcb8"],
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"],
}


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def poly(img, pts, color):
    draw = ImageDraw.Draw(img)
    draw.polygon(pts, fill=color)


def draw_coal_scuttle():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    st = PAL["steel"]
    ku = PAL["kuro"]
    yl = PAL["yellow"]
    ink = PAL["ink"]

    # Soft opaque contact shadow under and slightly down-right of broad heel
    hline(img, 8, 25, 30, ink[0])
    px(img, 7, 30, ink[1])
    px(img, 26, 30, ink[1])
    hline(img, 24, 26, 29, ink[0])
    px(img, 26, 28, ink[1])

    # Broad flared forged-iron heel (y=25..29, x=6..25)
    hline(img, 7, 24, 25, st[0])
    rect(img, 6, 26, 25, 28, st[0])
    hline(img, 7, 24, 29, st[0])

    # Broad heel lit top flange bevel (y=26)
    hline(img, 7, 10, 26, st[4])
    hline(img, 11, 15, 26, st[3])
    hline(img, 16, 20, 26, st[2])
    hline(img, 21, 24, 26, st[1])

    # Broad heel sturdy vertical band (y=27..28) with rivets
    hline(img, 7, 10, 27, st[3])
    hline(img, 11, 16, 27, st[2])
    hline(img, 17, 22, 27, st[1])
    hline(img, 23, 24, 27, st[0])

    hline(img, 7, 11, 28, st[2])
    hline(img, 12, 19, 28, st[1])
    hline(img, 20, 24, 28, st[0])

    # Rivets on broad heel
    px(img, 9, 27, st[4])
    px(img, 10, 27, st[1])
    px(img, 15, 27, st[3])
    px(img, 16, 27, st[1])
    px(img, 21, 27, st[2])
    px(img, 22, 27, st[0])

    # Recessed lower body / waist beneath overhanging shovel lip (y=20..25)
    throat_bounds = {
        20: (6, 25),
        21: (6, 25),
        22: (7, 24),
        23: (8, 23),
        24: (8, 23),
        25: (9, 22),
    }
    for y, (lx, rx) in throat_bounds.items():
        hline(img, lx, rx, y, st[0])
        for x in range(lx + 1, rx):
            if y <= 21:
                c = st[2] if x <= 9 else st[1] if x <= 14 else st[0]
            elif y == 22:
                c = st[3] if x <= 10 else st[2] if x <= 13 else st[1] if x <= 19 else st[0]
            else:
                if x <= 9:
                    c = st[2]
                elif x <= 12:
                    c = st[3]
                elif x <= 16:
                    c = st[2]
                elif x <= 20:
                    c = st[1]
                else:
                    c = st[0]
            px(img, x, y, c)

    # Vertical forged center seam & rivet on lower belly
    vline(img, 15, 22, 25, st[1])
    px(img, 14, 23, st[3])
    px(img, 14, 25, st[3])

    # Tilted open hopper flaring forward into a wide shovel-shaped lip (y=6..21)
    # Outer bounds per row
    scoop_bounds = {
        6: (8, 23),
        7: (7, 24),
        8: (7, 24),
        9: (6, 25),
        10: (6, 25),
        11: (5, 26),
        12: (5, 26),
        13: (4, 27),
        14: (4, 27),
        15: (3, 28),
        16: (3, 28),
        17: (3, 28),
        18: (4, 27),
        19: (6, 25),
        20: (10, 21),
    }

    # Draw thick rolled front edge of the overhanging shovel-shaped lip first
    lip_front_edge = [
        (3, 18), (4, 19), (5, 19),
        (6, 20), (7, 20), (8, 20), (9, 20),
        (10, 21), (11, 21), (12, 21), (13, 21), (14, 21), (15, 21),
        (16, 21), (17, 21), (18, 21), (19, 21), (20, 21), (21, 21),
        (22, 20), (23, 20), (24, 20), (25, 20),
        (26, 19), (27, 19), (28, 18),
    ]
    for lx, ly in lip_front_edge:
        px(img, lx, ly, st[0])
        if 5 <= lx <= 16:
            px(img, lx, ly - 1, st[2])
        else:
            px(img, lx, ly - 1, st[1])

    # Fill scoop cavity and inner metallic shovel apron
    for y, (lx, rx) in scoop_bounds.items():
        if y == 6:
            # Raised side hood ears with low open-back dip in center
            hline(img, 8, 11, 6, st[0])
            hline(img, 20, 23, 6, st[0])
            continue

        px(img, lx, y, st[0])
        px(img, rx, y, st[0])

        for x in range(lx + 1, rx):
            # Rim highlight thickness on left and right scoop walls
            if x == lx + 1:
                px(img, x, y, st[4] if y <= 16 else st[3])
            elif x == rx - 1:
                px(img, x, y, st[2] if y <= 15 else st[3])
            else:
                # Inner scoop wall shading: left inner wall shaded, right inner flare lit by top-left light
                if x <= lx + 3:
                    px(img, x, y, st[1] if y < 15 else st[2])
                elif x >= rx - 3:
                    px(img, x, y, st[3] if y < 17 else st[2])
                else:
                    # Shovel floor apron (brighter slate on left-center, darker on right-center)
                    if y >= 15:
                        px(img, x, y, st[3] if x <= 16 else st[2])
                    else:
                        px(img, x, y, ku[0])

    # Open-back dipped rear rim at y=7
    hline(img, 11, 20, 7, st[0])
    hline(img, 9, 11, 7, st[3])
    hline(img, 12, 16, 8, st[2])
    hline(img, 17, 20, 8, st[1])
    hline(img, 20, 22, 7, st[2])

    # Gleaming bevel along the curved wide shovel-shaped front lip
    shovel_bevel = [
        (4, 17, st[4]), (5, 18, st[4]), (6, 18, st[4]),
        (7, 19, st[4]), (8, 19, st[5]), (9, 19, st[5]),
        (10, 20, st[5]), (11, 20, st[5]), (12, 20, st[4]), (13, 20, st[4]),
        (14, 20, st[4]), (15, 20, st[4]), (16, 20, st[3]), (17, 20, st[3]),
        (18, 20, st[3]), (19, 20, st[3]), (20, 20, st[2]), (21, 20, st[2]),
        (22, 19, st[3]), (23, 19, st[3]), (24, 19, st[2]),
        (25, 18, st[3]), (26, 18, st[2]), (27, 17, st[2]),
    ]
    for bx, by, bc in shovel_bevel:
        px(img, bx, by, bc)

    # Helper to draw an angular faceted coal lump
    def coal_lump(outline_pts, lit_pts, mid_pts, glint_pt=None):
        poly(img, outline_pts, ku[0])
        # Shrink/fill dark shadow facet inside
        for mx, my in mid_pts:
            px(img, mx, my, ku[1])
        for lx, ly in lit_pts:
            px(img, lx, ly, ku[2])
        if glint_pt is not None:
            gx, gy, gc = glint_pt
            px(img, gx, gy, gc)

    # High heaped angular coal lumps in the open back (y=6..11)
    # Rear-left lump
    coal_lump(
        [(9, 8), (11, 6), (14, 7), (13, 10), (9, 10)],
        [(10, 7), (11, 7), (10, 8), (11, 8)],
        [(12, 8), (10, 9), (11, 9), (12, 9)],
        (11, 7, ku[3]),
    )
    # Rear-center tall peak lump visible right in the open back under brass arch
    coal_lump(
        [(13, 7), (16, 6), (19, 7), (18, 10), (14, 10)],
        [(15, 7), (16, 7), (14, 8), (15, 8)],
        [(17, 7), (16, 8), (17, 8), (15, 9), (16, 9), (17, 9)],
        (15, 7, ku[4]),
    )
    # Rear-right lump
    coal_lump(
        [(18, 8), (20, 7), (22, 8), (22, 11), (18, 10)],
        [(19, 8), (20, 8)],
        [(21, 8), (19, 9), (20, 9), (21, 9), (20, 10)],
        (19, 8, ku[3]),
    )

    # Mid-slope angular coal lumps cascading forward (y=10..15)
    # Mid-left angular wedge
    coal_lump(
        [(7, 11), (10, 9), (12, 11), (11, 14), (7, 13)],
        [(9, 10), (8, 11), (9, 11), (8, 12)],
        [(10, 11), (11, 11), (9, 12), (10, 12), (9, 13), (10, 13)],
        (9, 10, ku[4]),
    )
    # Mid-center large fractured block
    coal_lump(
        [(11, 11), (15, 9), (18, 11), (17, 14), (12, 14)],
        [(13, 10), (14, 10), (12, 11), (13, 11), (14, 11), (12, 12)],
        [(15, 10), (15, 11), (16, 11), (13, 12), (14, 12), (15, 12), (16, 12), (13, 13), (14, 13), (15, 13)],
        (13, 10, ku[4]),
    )
    px(img, 14, 10, ku[3])
    px(img, 13, 11, ku[3])

    # Mid-right angular lump
    coal_lump(
        [(17, 11), (20, 10), (23, 12), (22, 15), (18, 14)],
        [(19, 11), (20, 11), (18, 12), (19, 12)],
        [(21, 11), (20, 12), (21, 12), (22, 12), (19, 13), (20, 13), (21, 13)],
        (19, 11, ku[3]),
    )

    # Forward coal lumps sloping down onto the exposed wide shovel-shaped lip (y=13..18)
    # Cast shadows from forward lumps onto iron shovel blade
    hline(img, 9, 13, 17, st[1])
    hline(img, 14, 18, 19, st[1])
    hline(img, 19, 22, 17, st[1])

    # Front-left shard on shovel apron (leaves left wing x=4..7 exposed!)
    coal_lump(
        [(8, 14), (11, 13), (13, 15), (11, 17), (8, 16)],
        [(10, 14), (9, 15), (10, 15)],
        [(11, 14), (11, 15), (12, 15), (10, 16), (11, 16)],
        (10, 14, ku[4]),
    )
    # Front-right shard on shovel apron (leaves right wing x=23..27 exposed!)
    coal_lump(
        [(17, 14), (20, 13), (22, 15), (21, 17), (18, 16)],
        [(19, 14), (18, 15), (19, 15)],
        [(20, 14), (20, 15), (21, 15), (19, 16), (20, 16)],
        (19, 14, ku[3]),
    )
    # Leading center angular chunk near shovel tip (leaves y=19..20 shovel bevel gleaming ahead)
    coal_lump(
        [(12, 15), (15, 14), (18, 16), (16, 18), (13, 18)],
        [(14, 15), (15, 15), (13, 16), (14, 16)],
        [(16, 15), (15, 16), (16, 16), (17, 16), (14, 17), (15, 17), (16, 17)],
        (14, 15, ku[4]),
    )
    px(img, 15, 15, ku[3])

    # Brass handle arching over the open back (y=1..11)
    # Riveted brass side trunnion brackets on upper back sides
    rect(img, 5, 8, 6, 11, yl[0])
    px(img, 6, 9, yl[5])
    px(img, 6, 10, yl[3])

    rect(img, 25, 8, 26, 11, yl[0])
    px(img, 25, 9, yl[3])
    px(img, 25, 10, yl[1])

    # Left arched brass bail arm
    for bx, by, bc in [
        (5, 7, yl[0]), (6, 7, yl[4]), (7, 7, yl[0]),
        (5, 6, yl[0]), (6, 6, yl[4]), (7, 6, yl[0]),
        (6, 5, yl[0]), (7, 5, yl[4]), (8, 5, yl[0]),
        (7, 4, yl[0]), (8, 4, yl[4]), (9, 4, yl[2]), (10, 4, yl[0]),
        (8, 3, yl[0]), (9, 3, yl[5]), (10, 3, yl[4]),
        (9, 2, yl[0]), (10, 2, yl[0]),
    ]:
        px(img, bx, by, bc)

    # Right arched brass bail arm
    for bx, by, bc in [
        (24, 7, yl[0]), (25, 7, yl[2]), (26, 7, yl[0]),
        (24, 6, yl[0]), (25, 6, yl[2]), (26, 6, yl[0]),
        (23, 5, yl[0]), (24, 5, yl[2]), (25, 5, yl[0]),
        (21, 4, yl[0]), (22, 4, yl[1]), (23, 4, yl[2]), (24, 4, yl[0]),
        (21, 3, yl[2]), (22, 3, yl[3]), (23, 3, yl[0]),
        (21, 2, yl[0]), (22, 2, yl[0]),
    ]:
        px(img, bx, by, bc)

    # Turned brass top grip sleeve arching cleanly over the open back (y=1..4, x=11..20)
    hline(img, 11, 20, 1, yl[0])
    hline(img, 11, 14, 2, yl[5])
    hline(img, 15, 18, 2, yl[4])
    hline(img, 19, 20, 2, yl[3])
    hline(img, 11, 15, 3, yl[3])
    hline(img, 16, 19, 3, yl[2])
    px(img, 20, 3, yl[1])
    hline(img, 11, 20, 4, yl[0])

    return img


def draw_ingot_mold():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ku = PAL["kuro"]
    og = PAL["orange"]
    ink = PAL["ink"]

    # Soft opaque ground contact shadow
    hline(img, 3, 29, 14, ink[0])
    px(img, 2, 14, ink[1])
    px(img, 30, 14, ink[1])
    px(img, 30, 13, ink[0])
    px(img, 30, 10, ink[0])

    # Forged side lifting lugs (x=1..2 and x=29..30, y=4..9)
    rect(img, 1, 4, 2, 9, ku[0])
    px(img, 2, 5, ku[4])
    px(img, 2, 6, ku[3])
    px(img, 2, 7, ku[2])
    px(img, 2, 8, ku[1])

    rect(img, 29, 4, 30, 9, ku[0])
    px(img, 29, 5, ku[3])
    px(img, 29, 6, ku[2])
    px(img, 29, 7, ku[1])
    px(img, 29, 8, ku[1])

    # Main low soot-black cast-iron mold block (x=2..29, y=1..13)
    hline(img, 3, 28, 1, ku[0])
    rect(img, 2, 2, 29, 12, ku[0])
    hline(img, 3, 28, 13, ku[0])

    # Top plane flat deck (y=2..6, ~40% of object height)
    for y in range(2, 7):
        for x in range(3, 29):
            if y == 2:
                c = ku[4] if x <= 12 else ku[3] if x <= 22 else ku[2]
            elif y == 6:
                # Crisp lit front top lip
                c = ku[5] if x <= 7 else ku[4] if x <= 19 else ku[3]
            else:
                c = ku[4] if x <= 5 else ku[3] if x <= 16 else ku[2]
            px(img, x, y, c)

    # Two deep tapered oblong troughs cut into top plane:
    # Left trough (outer mouth x=4..14 at y=3..4, tapering inward to x=5..13 at y=5)
    # Right trough (outer mouth x=17..27 at y=3..4, tapering inward to x=18..26 at y=5)
    def carve_tapered_trough(x0, x1):
        # y=3: steep overhanging north wall in deep soot shadow, east slope catching light
        hline(img, x0, x1 - 1, 3, ku[0])
        px(img, x1, 3, ku[3])

        # y=4: west sloped wall in shadow, deep narrow bottom floor, east tapered draft wall lit
        px(img, x0, 4, ku[0])
        px(img, x0 + 1, 4, ku[0])
        hline(img, x0 + 2, x1 - 2, 4, ku[1])
        px(img, x1 - 1, 4, ku[3])
        px(img, x1, 4, ku[4])

        # y=5: trapezoidal plan taper (narrows by 1px each end) + south sloped wall rising to lip
        px(img, x0 + 1, 5, ku[1])
        hline(img, x0 + 2, x1 - 3, 5, ku[2])
        px(img, x1 - 2, 5, ku[3])
        px(img, x1 - 1, 5, ku[3])

    carve_tapered_trough(4, 14)
    carve_tapered_trough(17, 27)

    # Center bridge highlight between the two troughs (x=15..16, y=3..5)
    vline(img, 15, 3, 5, ku[4])
    vline(img, 16, 3, 5, ku[3])

    # Front face of soot-black casting mold (y=7..12, bottom outline at y=13)
    for y in range(7, 13):
        for x in range(3, 29):
            if y == 7:
                c = ku[3] if x <= 7 else ku[2] if x <= 19 else ku[1]
            elif y in (8, 9):
                c = ku[2] if x <= 14 else ku[1]
            elif y == 10:
                c = ku[2] if x <= 8 else ku[1] if x <= 23 else ku[0]
            elif y == 11:
                # Subtle cast base plinth bevel on left
                c = ku[3] if 4 <= x <= 7 else ku[2] if x <= 14 else ku[1] if x <= 24 else ku[0]
            else:
                c = ku[1] if x <= 16 else ku[0]
            px(img, x, y, c)

    # Cast vertical center rib & soot pitting details on front wall
    vline(img, 15, 7, 11, ku[3])
    vline(img, 16, 7, 11, ku[1])
    px(img, 5, 9, ku[1])
    px(img, 6, 9, ku[3])
    px(img, 22, 8, ku[2])
    px(img, 23, 9, ku[0])
    px(img, 25, 10, ku[0])

    # Cast shadow of the copper overflow bead on the soot-black front face
    px(img, 12, 10, ku[0])
    hline(img, 10, 12, 11, ku[0])
    hline(img, 10, 11, 12, ku[0])

    # ONE bright copper overflow bead hardened across the front lip (x=8..12, y=5..11)
    # Overflowing out of the left trough's front edge (y=5)
    px(img, 8, 5, og[0])
    px(img, 9, 5, og[3])
    px(img, 10, 5, og[2])
    px(img, 11, 5, og[0])

    # Cresting brightly across the front lip (y=6)
    px(img, 8, 6, og[0])
    px(img, 9, 6, og[5])
    px(img, 10, 6, og[4])
    px(img, 11, 6, og[0])

    # Swelling into a plump rounded hardened copper droplet on the front face (y=7..10)
    copper_rows = [
        (7, [(8, og[0]), (9, og[4]), (10, og[3]), (11, og[1]), (12, og[0])]),
        (8, [(8, og[0]), (9, og[5]), (10, og[4]), (11, og[2]), (12, og[0])]),
        (9, [(8, og[0]), (9, og[3]), (10, og[2]), (11, og[1]), (12, og[0])]),
        (10, [(9, og[0]), (10, og[0]), (11, og[0])]),
    ]
    for cy, row_pts in copper_rows:
        for cx, cc in row_pts:
            px(img, cx, cy, cc)

    return img


def draw_stone_boot_scraper():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    pv = PAL["pavement"]
    br = PAL["brick"]
    yl = PAL["yellow"]
    ink = PAL["ink"]

    # Soft opaque ground contact shadow
    hline(img, 3, 29, 14, ink[0])
    px(img, 2, 14, ink[1])
    px(img, 30, 14, ink[1])
    px(img, 30, 13, ink[0])

    # Carved granite slab (x=1..30, y=2..13) with boot-wide center channel (x=12..19)
    # Left granite bolster (x=1..7, y=2..13) & right granite bolster (x=24..30, y=2..13)
    hline(img, 2, 29, 2, pv[0])
    rect(img, 1, 3, 30, 12, pv[0])
    hline(img, 2, 29, 13, pv[0])

    # Left granite bolster top plane (y=3..6, x=2..6)
    for y in range(3, 7):
        for x in range(2, 7):
            c = pv[6] if (y == 3 or x == 2) else pv[5]
            px(img, x, y, c)
    # Granite mineral flecks on left top plane
    px(img, 4, 4, pv[4])
    px(img, 5, 5, pv[3])
    px(img, 3, 5, pv[6])

    # Right granite bolster top plane (y=3..6, x=25..29)
    for y in range(3, 7):
        for x in range(25, 30):
            c = pv[5] if (y == 3 or x == 25) else pv[4]
            px(img, x, y, c)
    px(img, 25, 3, pv[6])
    px(img, 27, 4, pv[3])
    px(img, 28, 5, pv[5])
    px(img, 26, 5, pv[3])

    # Left granite bolster front face (y=7..12, x=2..6)
    hline(img, 2, 6, 7, pv[5])
    for y in range(8, 13):
        for x in range(2, 7):
            c = pv[3] if y <= 9 else pv[2] if y <= 11 else pv[1]
            px(img, x, y, c)
    px(img, 3, 9, pv[4])
    px(img, 5, 10, pv[1])
    px(img, 2, 8, pv[4])

    # Right granite bolster front face (y=7..12, x=25..29)
    hline(img, 25, 29, 7, pv[4])
    for y in range(8, 13):
        for x in range(25, 30):
            c = pv[2] if y <= 9 else pv[1]
            px(img, x, y, c)
    px(img, 26, 8, pv[3])
    px(img, 28, 9, pv[0])
    px(img, 27, 11, pv[2])

    # Continuous granite base plinth under the bristle sockets (y=11..12, x=7..11 & x=20..24)
    for x in range(7, 12):
        px(img, x, 11, pv[3])
        px(img, x, 12, pv[2])
    for x in range(20, 25):
        px(img, x, 11, pv[2])
        px(img, x, 12, pv[1])

    # Recessed boot-wide granite channel floor (x=12..19, y=3..11)
    hline(img, 12, 19, 3, pv[1])
    for y in range(4, 11):
        for x in range(12, 20):
            # Shadow cast onto left edge of channel floor by left bristle block
            if x <= 13:
                c = pv[1] if x == 12 else pv[2]
            elif x <= 17:
                c = pv[4] if y <= 6 else pv[3]
            else:
                c = pv[3]
            px(img, x, y, c)
    # Speckled granite grains in clean rear half of channel floor
    px(img, 15, 5, pv[5])
    px(img, 17, 6, pv[2])
    px(img, 14, 6, pv[3])

    # Low open front granite threshold at y=11..12 (x=12..19) before mud caking
    hline(img, 12, 19, 11, pv[2])
    hline(img, 12, 19, 12, pv[1])

    # Two thick blocks of rust-colored bristles facing each other across channel
    # Left bristle block (x=7..12, y=1..10): anchored against left granite bolster, bristles facing right
    hline(img, 7, 11, 1, br[0])
    vline(img, 7, 2, 10, br[0])
    hline(img, 7, 11, 10, br[0])

    # Left block top plane (y=2..5, x=8..12) - striated horizontal rust bristle bundles
    left_top_rows = {
        2: [br[6], br[5], br[5], br[4], br[3]],
        3: [br[4], br[3], br[4], br[2], None],
        4: [br[5], br[5], br[4], br[4], br[3]],
        5: [br[3], br[4], br[3], br[2], None],
    }
    for y, cols in left_top_rows.items():
        for i, c in enumerate(cols):
            x = 8 + i
            if c is not None:
                px(img, x, y, c)
            else:
                px(img, x, y, br[0])

    # Left block front face (y=6..9, x=8..12) - dense layered rust fibers jutting right
    left_front_rows = {
        6: [br[5], br[4], br[4], br[3], br[2]],
        7: [br[3], br[2], br[3], br[1], br[0]],
        8: [br[4], br[3], br[3], br[2], br[2]],
        9: [br[2], br[1], br[2], br[1], br[0]],
    }
    for y, cols in left_front_rows.items():
        for i, c in enumerate(cols):
            px(img, 8 + i, y, c)

    # Right bristle block (x=19..24, y=1..10): anchored against right granite bolster, bristles facing left
    hline(img, 20, 24, 1, br[0])
    vline(img, 24, 2, 10, br[0])
    hline(img, 20, 24, 10, br[0])

    # Right block top plane (y=2..5, x=19..23) - left-facing bristle tips catch warm top-left light!
    right_top_rows = {
        2: [None, br[5], br[5], br[4], br[3]],
        3: [br[6], br[5], br[4], br[3], br[3]],
        4: [None, br[4], br[4], br[3], br[2]],
        5: [br[5], br[4], br[3], br[3], br[2]],
    }
    for y, cols in right_top_rows.items():
        for i, c in enumerate(cols):
            x = 19 + i
            if c is not None:
                px(img, x, y, c)
            else:
                px(img, x, y, pv[2] if y >= 4 else br[0])

    # Right block front & inner-left bristle tips (y=6..9, x=19..23)
    right_front_rows = {
        6: [br[0], br[3], br[3], br[2], br[1]],
        7: [br[5], br[4], br[2], br[2], br[1]],
        8: [br[0], br[2], br[2], br[1], br[1]],
        9: [br[4], br[3], br[1], br[1], br[0]],
    }
    for y, cols in right_front_rows.items():
        for i, c in enumerate(cols):
            px(img, 19 + i, y, c)

    # Ochre mud caked around the open front end of the channel (x=9..22, y=8..14)
    # Scraped mud tracks inside front half of channel floor (y=8..10)
    mud_pixels = [
        # Inner channel front scrape smears
        (14, 8, yl[0]), (15, 8, yl[2]), (16, 8, yl[1]), (17, 8, yl[0]),
        (13, 9, yl[0]), (14, 9, yl[3]), (15, 9, yl[2]), (16, 9, yl[2]), (17, 9, yl[1]), (18, 9, yl[0]),
        (12, 10, yl[0]), (13, 10, yl[3]), (14, 10, yl[4]), (15, 10, yl[3]),
        (16, 10, yl[2]), (17, 10, yl[3]), (18, 10, yl[1]), (19, 10, yl[0]),
        # Thick caked mud clumps lapping onto front threshold & inner bolster/bristle corners (y=10..13)
        (10, 10, yl[0]), (11, 10, yl[2]),
        (20, 10, yl[1]), (21, 10, yl[0]),
        (9, 11, yl[0]), (10, 11, yl[3]), (11, 11, yl[4]), (12, 11, yl[3]),
        (13, 11, yl[2]), (14, 11, yl[3]), (15, 11, yl[2]), (16, 11, yl[1]),
        (17, 11, yl[2]), (18, 11, yl[3]), (19, 11, yl[2]), (20, 11, yl[2]), (21, 11, yl[1]), (22, 11, yl[0]),
        (9, 12, yl[0]), (10, 12, yl[2]), (11, 12, yl[3]), (12, 12, yl[2]),
        (13, 12, yl[1]), (14, 12, yl[2]), (15, 12, yl[1]), (16, 12, yl[1]),
        (17, 12, yl[1]), (18, 12, yl[2]), (19, 12, yl[1]), (20, 12, yl[1]), (21, 12, yl[0]),
        # Lower caked ridge along open front base (y=13..14)
        (10, 13, yl[0]), (11, 13, yl[0]), (12, 13, yl[2]), (13, 13, yl[2]),
        (14, 13, yl[1]), (15, 13, yl[0]), (16, 13, yl[1]), (17, 13, yl[2]),
        (18, 13, yl[1]), (19, 13, yl[0]), (20, 13, yl[0]),
        (12, 14, yl[0]), (13, 14, yl[0]), (14, 14, yl[0]),
        (16, 14, yl[0]), (17, 14, yl[0]), (18, 14, yl[0]),
    ]
    for mx, my, mc in mud_pixels:
        px(img, mx, my, mc)

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise RuntimeError("Output directory must be passed as sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-coal-scuttle", (32, 32), draw_coal_scuttle()),
        ("fa-dwarven-ingot-mold", (32, 16), draw_ingot_mold()),
        ("fa-dwarven-stone-boot-scraper", (32, 16), draw_stone_boot_scraper()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()