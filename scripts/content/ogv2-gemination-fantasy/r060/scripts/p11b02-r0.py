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
ALLOWED_RGB = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_chamomile_balm_wheel():
    """
    32x16 px 3/4 top-down sprite:
    An open round wooden salve box on the left holding creamy pale-yellow balm,
    with its round wooden lid off and leaning beside it on the right, decorated
    with small painted white chamomile flowers.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    fw = PAL["floorwood"]
    wd = PAL["wood"]
    cd = PAL["cedar"]
    yl = PAL["yellow"]
    cr = PAL["cream"]
    wh = PAL["white"]
    fl = PAL["foliage"]
    pv = PAL["pavement"]

    # 1. Soft opaque contact shadows under salve box and leaning lid
    hspan(img, 3, 16, 13, pv[0])
    hspan(img, 2, 17, 14, pv[0])
    px(img, 2, 14, pv[1])
    px(img, 17, 14, pv[1])
    hspan(img, 5, 13, 15, pv[1])

    hspan(img, 17, 29, 13, pv[0])
    hspan(img, 19, 30, 14, pv[0])
    px(img, 30, 14, pv[1])
    hspan(img, 21, 28, 15, pv[1])

    # 2. Open squat round wooden salve box (x=1..16, y=2..13)
    # Front cylindrical body (y=6..13)
    for y in range(6, 12):
        for x in range(1, 17):
            if x == 1:
                c = wd[1]
            elif x == 16:
                c = wd[0]
            elif x == 2:
                c = fw[2]
            elif x in (3, 4):
                c = fw[4]
            elif x in (5, 6, 7):
                c = fw[5]
            elif x in (8, 9, 10):
                c = fw[4]
            elif x in (11, 12):
                c = fw[3]
            elif x in (13, 14):
                c = fw[2]
            else:
                c = fw[1]
            px(img, x, y, c)

    # Row y=12 curved lower wall
    px(img, 2, 12, wd[1])
    px(img, 3, 12, fw[2])
    hspan(img, 4, 7, 12, fw[4])
    hspan(img, 8, 10, 12, fw[3])
    hspan(img, 11, 13, 12, fw[2])
    px(img, 14, 12, fw[1])
    px(img, 15, 12, wd[0])

    # Row y=13 curved bottom outline of box
    hspan(img, 4, 8, 13, wd[1])
    hspan(img, 9, 13, 13, wd[0])

    # Turned horizontal lid-seating rabbet/seam curving across ochre front
    for x in (2, 3, 4):
        px(img, x, 9, fw[1])
    for x in range(5, 10):
        px(img, x, 10, fw[1])
    for x in (10, 11, 12):
        px(img, x, 10, fw[0])
    for x in (13, 14, 15):
        px(img, x, 9, fw[0])
    # Subtle wood grain highlight below seam
    px(img, 6, 11, fw[5])
    px(img, 9, 11, fw[3])

    # Top open wooden rim & pale yellow balm cavity (ellipse x=1..16, y=2..8)
    # y=2
    hspan(img, 5, 9, 2, wd[2])
    hspan(img, 10, 12, 2, wd[1])
    # y=3
    hspan(img, 3, 4, 3, wd[2])
    hspan(img, 5, 8, 3, fw[5])
    hspan(img, 9, 11, 3, fw[4])
    px(img, 12, 3, fw[3])
    hspan(img, 13, 14, 3, wd[1])
    # y=4: rim sides + recessed upper inner shadow over balm
    px(img, 2, 4, wd[2])
    hspan(img, 3, 4, 4, fw[5])
    hspan(img, 5, 7, 4, yl[2])
    hspan(img, 8, 10, 4, yl[3])
    hspan(img, 11, 12, 4, yl[4])
    hspan(img, 13, 14, 4, fw[3])
    px(img, 15, 4, wd[1])
    # y=5: pale yellow balm fill with creamy swirl
    px(img, 1, 5, wd[2])
    px(img, 2, 5, fw[5])
    px(img, 3, 5, yl[2])
    px(img, 4, 5, yl[4])
    hspan(img, 5, 11, 5, yl[5])
    hspan(img, 7, 9, 5, cr[6])
    hspan(img, 12, 13, 5, yl[4])
    px(img, 14, 5, yl[3])
    px(img, 15, 5, fw[3])
    px(img, 16, 5, wd[0])
    # y=6: pale yellow balm fill
    px(img, 1, 6, wd[1])
    px(img, 2, 6, fw[4])
    px(img, 3, 6, yl[3])
    hspan(img, 4, 8, 6, yl[5])
    hspan(img, 9, 10, 6, yl[4])
    hspan(img, 11, 12, 6, cr[5])
    hspan(img, 13, 14, 6, yl[4])
    px(img, 15, 6, fw[2])
    px(img, 16, 6, wd[0])
    # y=7: lower balm curve + front wooden rim
    px(img, 1, 7, wd[1])
    px(img, 2, 7, fw[4])
    hspan(img, 3, 4, 7, fw[5])
    px(img, 5, 7, yl[4])
    hspan(img, 6, 10, 7, yl[5])
    hspan(img, 11, 12, 7, yl[4])
    hspan(img, 13, 14, 7, fw[3])
    px(img, 15, 7, fw[2])
    px(img, 16, 7, wd[0])
    # y=8: front top rim lip of box
    px(img, 2, 8, fw[3])
    hspan(img, 3, 4, 8, fw[4])
    hspan(img, 5, 9, 8, fw[5])
    hspan(img, 10, 12, 8, fw[4])
    hspan(img, 13, 14, 8, fw[3])
    px(img, 15, 8, fw[1])

    # Cast shadow on right side of box where lid leans against it
    for y in range(6, 13):
        px(img, 15, y, fw[0])
        px(img, 16, y, wd[0])

    # 3. Round wooden lid off and leaning beside the box (x=16..30, y=1..13)
    # Draw 3D wooden edge thickness of the tilted disc first (shifted +2, +1)
    lid_rows = {
        1: (19, 24),
        2: (18, 26),
        3: (17, 27),
        4: (16, 27),
        5: (16, 28),
        6: (16, 28),
        7: (16, 28),
        8: (17, 28),
        9: (17, 28),
        10: (17, 28),
        11: (18, 27),
        12: (19, 26),
        13: (21, 25),
    }

    for y, (x0, x1) in lid_rows.items():
        ty = y + 1
        if ty <= 13:
            for tx in range(x0 + 2, x1 + 3):
                if tx <= 30:
                    if tx == x1 + 2 or ty == 13:
                        px(img, tx, ty, wd[0])
                    elif y <= 5:
                        px(img, tx, ty, fw[2])
                    elif y <= 9:
                        px(img, tx, ty, fw[1])
                    else:
                        px(img, tx, ty, wd[2])

    # Draw painted front wooden face of leaning lid
    for y, (x0, x1) in lid_rows.items():
        for x in range(x0, x1 + 1):
            is_top = (y == 1) or (y - 1 in lid_rows and (x < lid_rows[y - 1][0] or x > lid_rows[y - 1][1]))
            is_bot = (y == 13) or (y + 1 in lid_rows and (x < lid_rows[y + 1][0] or x > lid_rows[y + 1][1]))
            is_left = x == x0
            is_right = x == x1
            if is_top or is_left:
                px(img, x, y, wd[1])
            elif is_bot or is_right:
                px(img, x, y, wd[2])
            else:
                # Warm turned wood shading from top-left to bottom-right
                d = (x - 18) + (y - 3)
                if d <= 4:
                    c = cd[5]
                elif d <= 8:
                    c = cd[4]
                elif d <= 12:
                    c = cd[3]
                else:
                    c = cd[2]
                px(img, x, y, c)

    # Subtle turned inner decorative ring hint on lid wood
    px(img, 20, 2, cd[4])
    px(img, 25, 3, cd[2])
    px(img, 18, 8, cd[3])
    px(img, 26, 10, cd[1])

    # Painted small green chamomile stems & leaves on the wooden lid
    px(img, 21, 6, fl[4])
    px(img, 22, 7, fl[3])
    px(img, 20, 8, fl[4])
    px(img, 23, 9, fl[3])
    px(img, 24, 5, fl[3])

    # Three distinct small white painted chamomile flowers on the lid
    # Flower 1 (upper-left on lid)
    px(img, 20, 5, yl[4])
    px(img, 20, 4, wh[6])
    px(img, 19, 5, wh[6])
    px(img, 21, 5, wh[5])
    px(img, 20, 6, wh[4])

    # Flower 2 (middle-right on lid)
    px(img, 25, 7, yl[4])
    px(img, 25, 6, wh[6])
    px(img, 24, 7, wh[6])
    px(img, 26, 7, wh[5])
    px(img, 25, 8, wh[4])

    # Flower 3 (lower-center on lid)
    px(img, 22, 10, yl[3])
    px(img, 22, 9, wh[6])
    px(img, 21, 10, wh[6])
    px(img, 23, 10, wh[4])
    px(img, 22, 11, wh[3])

    draw.point([], fill=None)
    return img


def draw_purple_cabbage_dye_fan():
    """
    32x16 px 3/4 top-down sprite:
    Three separated purple cabbage leaves fanned out flat on a pale woven cloth,
    each leaf showing a clear straight white midrib and neat branching veins,
    with a small stoneware bowl of rich purple dye beside them on the right.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    kn = PAL["kinari"]
    pk = PAL["pink"]
    rt = PAL["rooftile"]
    mp = PAL["maple"]
    wh = PAL["white"]
    ms = PAL["moss"]
    fw = PAL["floorwood"]
    wd = PAL["wood"]
    st = PAL["stone"]
    ik = PAL["ink"]
    pv = PAL["pavement"]

    # 1. Ground contact shadows under cloth and dye bowl
    hspan(img, 2, 21, 14, pv[0])
    px(img, 1, 14, pv[1])
    hspan(img, 4, 19, 15, pv[1])

    hspan(img, 23, 29, 13, pv[0])
    hspan(img, 23, 30, 14, pv[0])
    px(img, 23, 14, pv[1])
    px(img, 30, 14, pv[1])
    hspan(img, 24, 28, 15, pv[1])

    # 2. Flat woven linen cloth mat in 3/4 perspective (x=1..21, y=3..13)
    draw.polygon([(3, 3), (18, 3), (20, 12), (1, 12)], fill=kn[4])

    # Cloth weave highlights & shading
    for y in range(4, 12):
        for x in range(2, 20):
            if img.getpixel((x, y))[3] == 255:
                if (x + y) <= 10:
                    px(img, x, y, kn[5])
                elif (x + y) % 4 == 0:
                    px(img, x, y, kn[3])

    # Cloth outline and 3/4 front folded hem thickness
    hspan(img, 3, 18, 3, kn[1])
    px(img, 2, 4, kn[1])
    px(img, 2, 5, kn[1])
    px(img, 2, 6, kn[1])
    px(img, 1, 7, kn[1])
    px(img, 1, 8, kn[1])
    px(img, 1, 9, kn[1])
    px(img, 1, 10, kn[1])
    px(img, 1, 11, kn[1])

    px(img, 19, 4, kn[1])
    px(img, 19, 5, kn[1])
    px(img, 19, 6, kn[0])
    px(img, 19, 7, kn[0])
    px(img, 20, 8, kn[0])
    px(img, 20, 9, kn[0])
    px(img, 20, 10, kn[0])
    px(img, 21, 11, kn[0])
    px(img, 21, 12, kn[0])

    # Thickened front cloth edge at y=12..13
    hspan(img, 1, 20, 12, kn[2])
    hspan(img, 3, 11, 12, kn[3])
    hspan(img, 1, 20, 13, kn[0])
    px(img, 21, 13, kn[0])

    # Soft cast shadows of leaves onto the pale cloth (preserving bright cloth notches!)
    for sx, sy in [(8, 6), (8, 7), (15, 6), (16, 6), (11, 12), (12, 12), (13, 12), (14, 12), (15, 12), (16, 12), (17, 12), (18, 12)]:
        px(img, sx, sy, kn[2])

    # 3. Three separated purple cabbage leaves fanned flat from stem base (4, 11)
    # --- LEAF 1: Upper-left paddle blade (x=2..7, y=1..10) ---
    leaf1_rows = {
        1: (4, 6),
        2: (3, 7),
        3: (2, 7),
        4: (2, 7),
        5: (2, 7),
        6: (2, 7),
        7: (3, 6),
        8: (3, 6),
        9: (3, 5),
        10: (4, 5),
    }
    for y, (x0, x1) in leaf1_rows.items():
        for x in range(x0, x1 + 1):
            if y == 1 or x == x0:
                px(img, x, y, pk[0])
            elif x == x1:
                px(img, x, y, mp[0])
            elif x <= 4 and y <= 6:
                px(img, x, y, pk[3])
            elif x <= 5:
                px(img, x, y, pk[2])
            else:
                px(img, x, y, rt[1])
    # Leaf 1 crisp straight white midrib & V-veins
    for y in range(3, 10):
        px(img, 5 if y <= 5 else 4, y, wh[6] if y >= 6 else wh[5])
    px(img, 3, 3, wh[4])
    px(img, 6, 3, wh[4])
    px(img, 3, 5, wh[4])
    px(img, 6, 5, wh[4])
    px(img, 5, 2, wh[4])

    # --- LEAF 2: Upper-right diagonal paddle blade (x=6..16, y=1..10) ---
    # Separated from Leaf 1 by a visible pale cloth notch at x=8, y=3..5
    leaf2_rows = {
        1: (11, 14),
        2: (10, 15),
        3: (9, 16),
        4: (9, 16),
        5: (9, 15),
        6: (8, 14),
        7: (7, 13),
        8: (6, 11),
        9: (6, 9),
        10: (5, 7),
    }
    for y, (x0, x1) in leaf2_rows.items():
        for x in range(x0, x1 + 1):
            is_top = (y == 1) or (y - 1 in leaf2_rows and x < leaf2_rows[y - 1][0])
            is_bot = (y == 10) or (y + 1 in leaf2_rows and x > leaf2_rows[y + 1][1])
            if is_top or x == x0:
                px(img, x, y, pk[0])
            elif is_bot or x == x1:
                px(img, x, y, mp[0])
            elif (x - x0) <= 2 and y <= 6:
                px(img, x, y, pk[3])
            elif (x1 - x) >= 2:
                px(img, x, y, pk[2])
            else:
                px(img, x, y, pk[1] if y <= 5 else rt[1])
    # Leaf 2 crisp diagonal white midrib & clean V-branches
    midrib2 = [(6, 9), (7, 8), (8, 7), (9, 6), (10, 5), (11, 4), (12, 3), (13, 3)]
    for i, (mx, my) in enumerate(midrib2):
        px(img, mx, my, wh[6] if i < 4 else wh[5])
    px(img, 10, 3, wh[4])
    px(img, 11, 2, wh[4])
    px(img, 12, 5, wh[4])
    px(img, 14, 4, wh[4])
    px(img, 10, 7, wh[4])

    # --- LEAF 3: Lower-right horizontal paddle blade (x=6..19, y=7..11) ---
    # Separated from Leaf 2 by a visible pale cloth notch at x=14..17, y=6..7
    leaf3_rows = {
        7: (13, 17),
        8: (10, 19),
        9: (7, 19),
        10: (6, 19),
        11: (6, 18),
    }
    for y, (x0, x1) in leaf3_rows.items():
        for x in range(x0, x1 + 1):
            is_top = (y == 7) or (y - 1 in leaf3_rows and (x < leaf3_rows[y - 1][0] or x > leaf3_rows[y - 1][1]))
            is_bot = y == 11
            if is_top or x == x0:
                px(img, x, y, pk[0])
            elif is_bot or x == x1:
                px(img, x, y, mp[0])
            elif y == 8:
                px(img, x, y, pk[3] if x <= 15 else pk[2])
            elif y == 9:
                px(img, x, y, pk[2])
            else:
                px(img, x, y, pk[1] if x <= 14 else rt[1])
    # Leaf 3 crisp horizontal white midrib & V-branches
    for x in range(6, 18):
        y_vein = 10 if x <= 10 else 9
        px(img, x, y_vein, wh[6] if x <= 11 else wh[5])
    px(img, 12, 8, wh[4])
    px(img, 15, 8, wh[4])
    px(img, 13, 10, wh[4])
    px(img, 16, 10, wh[4])

    # Gathered pale green-white cabbage stalk base & twine tie at bottom-left (x=3..6, y=10..12)
    px(img, 3, 10, ms[2])
    px(img, 4, 10, wh[5])
    px(img, 5, 10, wh[6])
    px(img, 3, 11, ms[4])
    px(img, 4, 11, ms[5])
    px(img, 5, 11, fw[3])  # twine tie
    px(img, 6, 10, wd[2])  # twine tie
    px(img, 3, 12, ms[1])
    px(img, 4, 12, ms[2])

    # 4. Small stoneware bowl of rich purple dye beside the cloth (x=22..30, y=5..13)
    # y=5: back ceramic rim
    px(img, 24, 5, st[1])
    hspan(img, 25, 27, 5, st[5])
    px(img, 28, 5, st[1])

    # y=6: upper rim + deep purple dye surface
    px(img, 23, 6, st[1])
    px(img, 24, 6, st[6])
    px(img, 25, 6, rt[1])
    px(img, 26, 6, pk[1])
    px(img, 27, 6, ik[2])
    px(img, 28, 6, st[4])
    px(img, 29, 6, st[0])

    # y=7: widest glossy purple dye pool
    px(img, 22, 7, st[1])
    px(img, 23, 7, st[6])
    px(img, 24, 7, pk[2])
    px(img, 25, 7, pk[4])  # glossy liquid sheen
    px(img, 26, 7, pk[3])
    px(img, 27, 7, pk[2])
    px(img, 28, 7, rt[1])
    px(img, 29, 7, st[4])
    px(img, 30, 7, st[0])

    # y=8: lower purple dye pool inside rim
    px(img, 22, 8, st[1])
    px(img, 23, 8, st[5])
    px(img, 24, 8, st[6])
    px(img, 25, 8, pk[2])
    px(img, 26, 8, pk[1])
    px(img, 27, 8, rt[1])
    px(img, 28, 8, st[4])
    px(img, 29, 8, st[3])
    px(img, 30, 8, st[0])

    # y=9: front lit ceramic bowl rim lip
    px(img, 22, 9, st[1])
    px(img, 23, 9, st[5])
    hspan(img, 24, 26, 9, st[6])
    px(img, 27, 9, st[5])
    px(img, 28, 9, st[4])
    px(img, 29, 9, st[2])
    px(img, 30, 9, st[0])

    # y=10: rounded front ceramic bowl wall
    px(img, 22, 10, st[1])
    px(img, 23, 10, st[5])
    px(img, 24, 10, st[6])
    hspan(img, 25, 26, 10, st[4])
    px(img, 27, 10, st[3])
    px(img, 28, 10, st[2])
    px(img, 29, 10, st[1])
    px(img, 30, 10, st[0])

    # y=11: lower bowl belly
    px(img, 23, 11, st[1])
    px(img, 24, 11, st[5])
    px(img, 25, 11, st[4])
    px(img, 26, 11, st[3])
    px(img, 27, 11, st[2])
    px(img, 28, 11, st[1])
    px(img, 29, 11, st[0])

    # y=12: ceramic foot ring
    px(img, 24, 12, st[1])
    px(img, 25, 12, st[3])
    px(img, 26, 12, st[2])
    px(img, 27, 12, st[1])
    px(img, 28, 12, st[0])

    # y=13: bottom outline of foot ring
    hspan(img, 24, 28, 13, st[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-chamomile-balm-wheel", (32, 16), draw_chamomile_balm_wheel()),
        ("fa-purple-cabbage-dye-fan", (32, 16), draw_purple_cabbage_dye_fan()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()