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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected size {(expected_w, expected_h)}, got {img.size}")
    opaque_count = 0
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_squat_green_bottle(img, x0, y_top):
    gr = PAL["green"]
    cd = PAL["cedar"]

    # Cork stopper (4px wide centered on 8px bottle)
    hline(img, x0 + 3, x0 + 4, y_top, cd[0])
    row_c1 = [cd[0], cd[5], cd[4], cd[0]]
    row_c2 = [cd[0], cd[4], cd[2], cd[0]]
    for i, c in enumerate(row_c1):
        px(img, x0 + 2 + i, y_top + 1, c)
    for i, c in enumerate(row_c2):
        px(img, x0 + 2 + i, y_top + 2, c)

    # Lip & short neck
    lip = [gr[0], gr[4], gr[5], gr[3], gr[2], gr[0]]
    for i, c in enumerate(lip):
        px(img, x0 + 1 + i, y_top + 3, c)
    neck = [gr[0], gr[3], gr[2], gr[0]]
    for i, c in enumerate(neck):
        px(img, x0 + 2 + i, y_top + 4, c)

    # Squat rounded shoulder & wide 8px belly
    shoulder = [gr[0], gr[4], gr[5], gr[3], gr[2], gr[0]]
    for i, c in enumerate(shoulder):
        px(img, x0 + 1 + i, y_top + 5, c)

    belly_rows = [
        [gr[0], gr[4], gr[5], gr[4], gr[3], gr[2], gr[1], gr[0]],
        [gr[0], gr[4], gr[5], gr[3], gr[3], gr[2], gr[1], gr[0]],
        [gr[0], gr[3], gr[4], gr[3], gr[2], gr[2], gr[1], gr[0]],
        [gr[0], gr[3], gr[4], gr[3], gr[2], gr[3], gr[1], gr[0]],
        [gr[0], gr[3], gr[3], gr[2], gr[2], gr[2], gr[1], gr[0]],
        [gr[0], gr[2], gr[3], gr[2], gr[2], gr[1], gr[1], gr[0]],
        [gr[0], gr[2], gr[2], gr[2], gr[1], gr[1], gr[1], gr[0]],
    ]
    for dy, row in enumerate(belly_rows):
        for i, c in enumerate(row):
            px(img, x0 + i, y_top + 6 + dy, c)

    base = [gr[0], gr[2], gr[2], gr[1], gr[1], gr[0]]
    for i, c in enumerate(base):
        px(img, x0 + 1 + i, y_top + 13, c)


def make_braided_straw_cooler():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    st = PAL["straw"]
    pv = PAL["pavement"]
    cw = PAL["coolwhite"]

    # Soft opaque contact shadow under the slipper sole and curled toe overhang
    hline(img, 4, 7, 25, pv[1])
    hline(img, 7, 29, 26, pv[1])
    hline(img, 9, 30, 27, pv[1])
    hline(img, 10, 29, 28, pv[1])
    hline(img, 12, 27, 29, pv[1])
    hline(img, 10, 28, 27, pv[0])
    hline(img, 12, 26, 28, pv[0])

    # Slipper silhouette scanlines: curled upward toe on left (x=1..8, y=5..11),
    # covered forefoot vamp (x=6..15), and wide open heel basket on right (x=15..30)
    scanlines = {
        5: (4, 6),
        6: (3, 7),
        7: (2, 7),
        8: (2, 6),
        9: (1, 6),
        10: (1, 8),
        11: (1, 14),
        12: (1, 27),
        13: (2, 29),
        14: (2, 29),
        15: (2, 30),
        16: (3, 30),
        17: (3, 30),
        18: (4, 30),
        19: (4, 30),
        20: (5, 30),
        21: (6, 30),
        22: (7, 29),
        23: (8, 29),
        24: (9, 28),
        25: (11, 27),
        26: (13, 26),
        27: (15, 24),
    }

    inside = set()
    for y, (xl, xr) in scanlines.items():
        for x in range(xl, xr + 1):
            inside.add((x, y))

    def straw_braid_shade(x, y):
        # Base 3D volume lighting (top-left bright, bottom-right shaded)
        if y <= 9:
            base = 4 if x <= 4 else 3
        elif y <= 17 and x <= 14:
            # Top plane of curved vamp
            base = 4 if (x + y) <= 23 else 3
        else:
            # Front/side braided wall of the slipper
            if x <= 11 and y <= 21:
                base = 3
            elif x >= 24 or y >= 24:
                base = 2
            else:
                base = 3 if y <= 21 else 2

        # Herringbone braided plait modulation
        plait = (x + (y // 2) * 2) % 4
        if plait == 1:
            idx = min(5, base + 1)
        elif plait == 0:
            idx = max(1, base - 1)
        else:
            idx = base

        # Extra top-left sunlight crest along the curled toe and upper vamp
        if (y in (6, 7, 8, 9) and x in (2, 3, 4)) or (y in (12, 13) and 4 <= x <= 11):
            if plait != 0:
                idx = 5
        # Bottom-right deep curve shading above the sole outline
        if y >= 25 or (x >= 27 and y >= 20):
            idx = min(idx, 2)
            if plait == 0 or y == 26:
                idx = 1
        return st[idx]

    for (x, y) in inside:
        is_border = any(
            (nx, ny) not in inside for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_border:
            px(img, x, y, st[0])
        else:
            px(img, x, y, straw_braid_shade(x, y))

    # Open heel cavity in 3/4 view (x=15..28, y=13..19)
    cavity_rows = {
        13: (17, 26),
        14: (16, 27),
        15: (15, 28),
        16: (15, 28),
        17: (15, 28),
        18: (16, 28),
        19: (17, 26),
    }
    for y, (xl, xr) in cavity_rows.items():
        for x in range(xl, xr + 1):
            # Deep shaded interior under the vamp arch and back rim
            if y <= 14 or x <= 16:
                px(img, x, y, st[0])
            else:
                px(img, x, y, st[1])

    # Twisted braided collar rim framing the vamp opening (x=13..15, y=12..19)
    vamp_arch = [(15, 12), (14, 13), (14, 14), (13, 15), (13, 16), (14, 17), (14, 18), (15, 19)]
    for i, (ax, ay) in enumerate(vamp_arch):
        px(img, ax, ay, st[5] if i % 2 == 0 else st[4])
        px(img, ax + 1, ay, st[0] if ay <= 17 else st[2])

    # Back heel braided rim highlights
    for x in range(16, 28):
        px(img, x, 13, st[4] if x % 2 == 0 else st[3])

    # Subtle frosty ice chips tucked in the cooler heel around bottle bases
    px(img, 15, 16, cw[0])
    px(img, 15, 17, cw[4])
    px(img, 16, 17, cw[5])
    px(img, 16, 18, cw[2])
    px(img, 27, 17, cw[4])
    px(img, 28, 17, cw[2])

    # Two squat green drink bottles nestled inside the open heel
    draw_squat_green_bottle(img, 15, 3)
    draw_squat_green_bottle(img, 21, 5)

    # Re-draw the front braided heel rim & front basket wall OVER the bottle bases
    # so the bottles sit unmistakably nestled inside the open heel
    front_rim_top = {
        15: 18,
        16: 19,
        17: 19,
        18: 20,
        19: 20,
        20: 20,
        21: 20,
        22: 20,
        23: 20,
        24: 20,
        25: 20,
        26: 19,
        27: 19,
        28: 18,
        29: 17,
    }
    for x, y_rim in front_rim_top.items():
        # Dark inner tuck line where front rim meets the bottles/cavity
        px(img, x, y_rim - 1, st[0])
        # Braided rope highlight along the front heel rim
        px(img, x, y_rim, st[5] if (x % 2 == 0 and x <= 23) else (st[4] if x % 2 == 0 else st[3]))
        # Restore front basket wall below the rim
        for y in range(y_rim + 1, 28):
            if (x, y) in inside:
                is_border = any(
                    (nx, ny) not in inside
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                )
                px(img, x, y, st[0] if is_border else straw_braid_shade(x, y))

    # Crisp sole seam detail along the lower braided course
    for x in range(11, 26):
        y_sole = 25 if x >= 13 else 24
        if (x, y_sole) in inside and x % 2 == 1:
            px(img, x, y_sole, st[1])

    return img


def make_buckled_flour_bin():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cd = PAL["cedar"]
    wh = PAL["white"]
    wd = PAL["wood"]
    st = PAL["steel"]
    pv = PAL["pavement"]

    # Soft opaque contact shadow under the low chest
    hline(img, 2, 26, 28, pv[1])
    hline(img, 3, 25, 29, pv[1])
    hline(img, 3, 25, 27, pv[0])
    hline(img, 4, 24, 28, pv[0])

    # Main low birch chest box (x=2..25, y=8..26, with corner feet at y=27)
    rect(img, 2, 8, 25, 26, cd[0])
    hline(img, 2, 6, 27, cd[0])
    hline(img, 21, 25, 27, cd[0])
    hline(img, 3, 5, 26, cd[3])
    hline(img, 22, 24, 26, cd[2])

    # Open left half of the chest top plane (x=3..14, y=9..14)
    vline(img, 3, 9, 14, cd[6])
    hline(img, 3, 14, 9, cd[5])
    hline(img, 4, 14, 10, cd[2])  # Back sliding-lid groove rail
    rect(img, 4, 11, 14, 13, cd[1])  # Shaded chest interior
    px(img, 4, 11, cd[0])
    vline(img, 14, 11, 13, cd[0])
    hline(img, 3, 10, 14, cd[6])  # Lit front rim rail
    hline(img, 11, 14, 14, cd[5])
    hline(img, 3, 14, 15, cd[0])  # Top-to-front edge

    # White flour mound heaped up inside the open left half (peeking above y=8)
    mound_rows = {
        5: [(7, wh[0]), (8, wh[0]), (9, wh[0]), (10, wh[0])],
        6: [(6, wh[0]), (7, wh[6]), (8, wh[6]), (9, wh[6]), (10, wh[5]), (11, wh[0])],
        7: [(5, wh[0]), (6, wh[6]), (7, wh[6]), (8, wh[6]), (9, wh[5]), (10, wh[5]), (11, wh[4]), (12, wh[0])],
        8: [(5, wh[1]), (6, wh[6]), (7, wh[6]), (8, wh[6]), (9, wh[5]), (10, wh[5]), (11, wh[4]), (12, wh[3]), (13, wh[1])],
        9: [(4, wh[2]), (5, wh[6]), (6, wh[6]), (7, wh[6]), (8, wh[5]), (9, wh[5]), (10, wh[4]), (11, wh[4]), (12, wh[3]), (13, wh[2])],
        10: [(4, wh[3]), (5, wh[5]), (6, wh[5]), (7, wh[4]), (8, wh[5]), (9, wh[5]), (10, wh[4]), (11, wh[3]), (12, wh[3]), (13, wh[2])],
        11: [(4, wh[3]), (5, wh[5]), (6, wh[4]), (7, wh[4]), (8, wh[4]), (9, wh[4]), (10, wh[3]), (11, wh[3]), (12, wh[2]), (13, wh[2])],
        12: [(4, wh[2]), (5, wh[4]), (6, wh[4]), (7, wh[3]), (8, wh[3]), (9, wh[3]), (10, wh[3]), (11, wh[2]), (12, wh[2]), (13, wh[1])],
        13: [(5, wh[3]), (6, wh[3]), (7, wh[2]), (8, wh[2]), (9, wh[2]), (10, wh[2]), (11, wh[1]), (12, wh[1])],
    }
    for y, cols in mound_rows.items():
        for x, c in cols:
            px(img, x, y, c)

    # Small spilled flour dust flecks on the front birch rim
    px(img, 7, 14, wh[6])
    px(img, 8, 14, wh[4])

    # Birch front face (x=3..24, y=16..25)
    for y in range(16, 26):
        for x in range(3, 25):
            if x <= 4:
                c = cd[5] if x == 3 and y <= 22 else cd[4]
            elif x >= 23:
                c = cd[3] if x == 23 else cd[2]
            else:
                if y <= 18 and x <= 14:
                    c = cd[5]
                elif y >= 25 or x >= 20:
                    c = cd[3]
                else:
                    c = cd[4]
            px(img, x, y, c)

    # Corner stile joints & characteristic horizontal birch lenticel dashes
    vline(img, 5, 16, 25, cd[3])
    vline(img, 22, 16, 25, cd[3])
    for lx, ly in ((7, 17), (8, 17), (18, 18), (19, 18), (7, 25), (8, 25), (16, 25), (17, 25)):
        px(img, lx, ly, cd[2])
    px(img, 7, 18, cd[6])
    px(img, 18, 19, cd[5])

    # Half-slid birch top lid overhanging to the right (x=15..30, y=8..16)
    rect(img, 15, 8, 30, 16, cd[0])
    for y in range(9, 15):
        for x in range(16, 30):
            if y == 9 and x <= 25:
                c = cd[6]
            elif y <= 13 and x <= 25:
                c = cd[5]
            elif y == 14 and x >= 25:
                c = cd[3]
            else:
                c = cd[4]
            px(img, x, y, c)

    # Lid plank line, birch lenticel marks, and carved finger-pull groove
    hline(img, 16, 29, 11, cd[4])
    hline(img, 21, 23, 10, cd[2])
    px(img, 22, 9, cd[6])
    hline(img, 25, 27, 13, cd[2])
    vline(img, 17, 10, 13, cd[2])
    vline(img, 18, 10, 13, cd[6])

    # Front thickness lip of the slid lid & drop shadow on chest front
    hline(img, 16, 23, 15, cd[4])
    hline(img, 24, 29, 15, cd[3])
    hline(img, 15, 22, 17, cd[2])
    hline(img, 23, 24, 17, cd[1])

    # Broad brown leather carrying strap wrapping sides and buckled across front
    # Left side carrying loop (x=1..2, y=14..24)
    vline(img, 1, 15, 23, wd[0])
    px(img, 2, 14, wd[0])
    vline(img, 2, 15, 18, wd[4])
    vline(img, 2, 19, 22, wd[3])
    px(img, 2, 23, wd[2])
    px(img, 2, 24, wd[0])

    # Right side strap wrap below overhanging lid (x=25..26, y=17..24)
    vline(img, 26, 17, 23, wd[0])
    vline(img, 25, 17, 20, wd[2])
    vline(img, 25, 21, 23, wd[1])
    px(img, 25, 24, wd[0])

    # Broad horizontal strap band across front face (x=2..24, y=19..24)
    hline(img, 3, 24, 19, wd[0])
    hline(img, 3, 15, 20, wd[4])
    hline(img, 16, 24, 20, wd[3])
    for sx in (4, 6, 8):
        px(img, sx, 20, wd[5])
    hline(img, 3, 18, 21, wd[3])
    hline(img, 19, 24, 21, wd[2])
    hline(img, 3, 18, 22, wd[2])
    hline(img, 19, 24, 22, wd[1])
    hline(img, 3, 24, 23, wd[1])
    hline(img, 3, 24, 24, wd[0])

    # Punched adjustment holes & leather keeper loop on right half of strap
    for hx in (19, 21, 23):
        px(img, hx, 21, wd[0])
    vline(img, 16, 20, 22, wd[4])
    px(img, 16, 23, wd[2])
    vline(img, 17, 20, 23, wd[0])

    # Chunky beveled steel buckle (x=10..15, y=18..25)
    hline(img, 11, 14, 18, st[0])
    hline(img, 11, 14, 25, st[0])
    vline(img, 10, 19, 24, st[0])
    vline(img, 15, 19, 24, st[0])

    # Metal buckle frame
    px(img, 11, 19, st[6])
    px(img, 12, 19, st[6])
    px(img, 13, 19, st[5])
    px(img, 14, 19, st[5])
    hline(img, 11, 12, 24, st[3])
    hline(img, 13, 14, 24, st[2])
    vline(img, 11, 20, 21, st[5])
    px(img, 11, 22, st[4])
    px(img, 11, 23, st[3])
    px(img, 14, 20, st[4])
    vline(img, 14, 21, 22, st[3])
    px(img, 14, 23, st[2])

    # Inner buckle window & latching metal prong
    px(img, 12, 20, wd[2])
    px(img, 13, 20, wd[1])
    px(img, 12, 21, wd[0])
    px(img, 13, 21, st[6])
    px(img, 14, 21, st[5])
    px(img, 12, 22, st[4])
    px(img, 13, 22, st[3])
    px(img, 12, 23, wd[1])
    px(img, 13, 23, wd[0])

    return img


def draw_cream_envelope(img, x0, y0, y_bot):
    cr = PAL["cream"]
    wd = PAL["wood"]

    # Outer outline of envelope (sides & top)
    hline(img, x0, x0 + 7, y0, cr[0])
    vline(img, x0, y0, y_bot - 1, cr[0])
    vline(img, x0 + 7, y0, y_bot - 1, cr[0])

    # Interior fill with subtle top-left to bottom-right paper shading
    for y in range(y0 + 1, y_bot):
        for dx in range(1, 7):
            if dx <= 2:
                c = cr[5]
            elif dx <= 4:
                c = cr[4]
            else:
                c = cr[3]
            px(img, x0 + dx, y, c)

    # Folded triangular top V-flap
    px(img, x0 + 1, y0 + 1, cr[1])
    px(img, x0 + 2, y0 + 1, cr[6])
    px(img, x0 + 3, y0 + 1, cr[6])
    px(img, x0 + 4, y0 + 1, cr[5])
    px(img, x0 + 5, y0 + 1, cr[5])
    px(img, x0 + 6, y0 + 1, cr[1])

    px(img, x0 + 2, y0 + 2, cr[1])
    px(img, x0 + 3, y0 + 2, cr[6])
    px(img, x0 + 4, y0 + 2, cr[5])
    px(img, x0 + 5, y0 + 2, cr[1])

    px(img, x0 + 2, y0 + 3, cr[2])
    px(img, x0 + 3, y0 + 3, cr[1])
    px(img, x0 + 4, y0 + 3, cr[1])
    px(img, x0 + 5, y0 + 3, cr[2])

    # Soft shadow under the flap point & bottom diagonal envelope fold seams
    px(img, x0 + 3, y0 + 4, cr[2])
    px(img, x0 + 4, y0 + 4, cr[2])
    if y_bot - 2 > y0 + 4:
        px(img, x0 + 2, y_bot - 2, cr[3])
        px(img, x0 + 5, y_bot - 2, cr[2])
    px(img, x0 + 1, y_bot - 1, cr[3])
    px(img, x0 + 6, y_bot - 1, cr[2])

    # Pinch shadow where envelope wedges down into the dark wood split
    px(img, x0, y_bot, wd[0])
    px(img, x0 + 1, y_bot, cr[3])
    px(img, x0 + 2, y_bot, cr[3])
    px(img, x0 + 3, y_bot, cr[2])
    px(img, x0 + 4, y_bot, cr[2])
    px(img, x0 + 5, y_bot, cr[1])
    px(img, x0 + 6, y_bot, cr[1])
    px(img, x0 + 7, y_bot, wd[0])


def make_split_log_mailbox():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    wd = PAL["wood"]
    dw = PAL["darkwood"]
    cd = PAL["cedar"]
    cr = PAL["cream"]
    pv = PAL["pavement"]

    # Soft opaque contact shadow along the ground under the log
    hline(img, 1, 30, 14, pv[1])
    hline(img, 2, 29, 14, pv[0])
    hline(img, 3, 28, 15, pv[1])

    # Lengthwise bark-covered log body (x=6..30, y=5..13)
    hline(img, 8, 28, 5, wd[0])

    # Back top bark plane (y=6)
    px(img, 7, 6, wd[0])
    for x in range(8, 29):
        px(img, x, 6, wd[4] if x % 3 != 0 else wd[3])
    px(img, 29, 6, wd[0])

    # Deep lengthwise split down the top spine (y=7..8)
    for y in (7, 8):
        px(img, 7, y, wd[0])
        for x in range(8, 29):
            px(img, x, y, dw[0] if y == 7 else wd[0])
        px(img, 29, y, wd[3] if y == 7 else wd[2])
        px(img, 30, y, wd[0])

    # Three large folded cream envelopes wedged upright in the split (back-to-front)
    draw_cream_envelope(img, 22, 1, 8)
    draw_cream_envelope(img, 15, 0, 8)
    # 1px overlap shadow cast by middle envelope onto rightmost envelope
    vline(img, 23, 2, 7, cr[2])
    draw_cream_envelope(img, 8, 1, 8)
    # 1px overlap shadow cast by front-left envelope onto middle envelope
    vline(img, 16, 2, 7, cr[2])

    # Front split lip & rugged bark front cylinder face (y=9..13) drawn over the split base
    for x in range(7, 30):
        # Pale splintered inner wood edge along y=9 right below the split + lit top bark ridge
        if x in (10, 11, 17, 18, 25):
            px(img, x, 9, cd[4])
        else:
            px(img, x, 9, wd[5] if (x <= 18 and x % 4 == 1) else (wd[4] if x <= 24 else wd[3]))
    px(img, 30, 9, wd[0])

    # Textured horizontal bark plates and crevices on the curved front face (y=10..12)
    for x in range(7, 30):
        c10 = wd[4] if (x + 1) % 5 in (0, 1) and x <= 22 else wd[3]
        if x % 6 == 3:
            c10 = wd[2]
        px(img, x, 10, c10)

        c11 = wd[3] if x % 5 in (1, 2) and x <= 20 else wd[2]
        if (x + 2) % 6 == 0 or x >= 27:
            c11 = wd[1]
        px(img, x, 11, c11)

    px(img, 30, 10, wd[0])
    px(img, 30, 11, wd[0])

    for x in range(7, 29):
        px(img, x, 12, wd[2] if (x <= 16 and x % 4 == 0) else wd[1])
    px(img, 29, 12, wd[0])
    hline(img, 7, 28, 13, wd[0])

    # Pale cut end curving slightly forward on the left to face the viewer (x=1..8, y=6..14)
    # Shows pale sapwood, concentric growth ring, heartwood pith, and V-split crack at top
    cut_end_rows = {
        6: [(2, wd[0]), (3, wd[0]), (4, dw[0]), (5, wd[0]), (6, wd[0]), (7, wd[0])],
        7: [(1, wd[0]), (2, cd[6]), (3, cd[6]), (4, wd[0]), (5, dw[0]), (6, cd[5]), (7, cd[5]), (8, wd[0])],
        8: [(1, wd[0]), (2, cd[6]), (3, cd[5]), (4, wd[0]), (5, cd[5]), (6, cd[5]), (7, cd[4]), (8, wd[0])],
        9: [(1, wd[0]), (2, cd[6]), (3, cd[4]), (4, wd[0]), (5, cd[5]), (6, cd[4]), (7, cd[4]), (8, wd[0])],
        10: [(1, wd[0]), (2, cd[6]), (3, cd[4]), (4, cd[2]), (5, cd[3]), (6, cd[4]), (7, cd[4]), (8, wd[0])],
        11: [(1, wd[0]), (2, cd[5]), (3, cd[4]), (4, cd[5]), (5, cd[5]), (6, cd[4]), (7, cd[3]), (8, wd[0])],
        12: [(1, wd[0]), (2, cd[5]), (3, cd[5]), (4, cd[4]), (5, cd[4]), (6, cd[4]), (7, cd[3]), (8, wd[0])],
        13: [(2, wd[0]), (3, cd[4]), (4, cd[4]), (5, cd[3]), (6, cd[3]), (7, wd[0])],
        14: [(3, wd[0]), (4, wd[0]), (5, wd[0]), (6, wd[0])],
    }
    for y, cols in cut_end_rows.items():
        for x, c in cols:
            px(img, x, y, c)

    # Connect the cut end's V-split cleanly into the lengthwise trunk split
    px(img, 6, 7, dw[0])
    px(img, 7, 7, dw[0])
    px(img, 6, 6, wd[0])
    px(img, 7, 6, wd[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-camp-braided-straw-cooler", (32, 32), make_braided_straw_cooler()),
        ("fa-camp-buckled-flour-bin", (32, 32), make_buckled_flour_bin()),
        ("fa-camp-split-log-mailbox", (32, 16), make_split_log_mailbox()),
    ]

    for sprite_id, (w, h), img in sprites:
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()