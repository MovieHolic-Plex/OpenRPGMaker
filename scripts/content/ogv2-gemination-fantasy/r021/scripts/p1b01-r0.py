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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGBS = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


def set_px(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h and col is not None:
        px[x, y] = col


def fill_rect(px, w, h, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            set_px(px, w, h, x, y, col)


def fill_ellipse(px, w, h, cx, cy, rx, ry, col):
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                set_px(px, w, h, x, y, col)


def stamp_template(px, w, h, x0, y0, rows, cmap, shear=0):
    width = len(rows[0])
    mid = width // 2
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch == "." or ch not in cmap:
                continue
            sy = 0
            if shear > 0 and dx >= mid:
                sy = 1
            elif shear < 0 and dx < mid:
                sy = 1
            set_px(px, w, h, x0 + dx, y0 + dy + sy, cmap[ch])


def build_chain_coil():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    k = PAL["kuro"]
    st = PAL["steel"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # Contact shadow under oval coil and loose front link
    fill_ellipse(px, w, h, 14.2, 9.2, 13.0, 4.8, ink[0])
    fill_ellipse(px, w, h, 14.0, 8.5, 11.6, 4.0, asp[0])
    fill_rect(px, w, h, 20, 15, 28, 15, ink[0])
    fill_rect(px, w, h, 19, 14, 29, 14, asp[0])

    cmap_lit = {
        "O": k[0],
        "k": k[1],
        "d": k[2],
        "m": k[3],
        "c": k[4],
        "s": k[5],
        "g": k[6],
        "S": k[7],
        "H": st[6],
        "e": asp[0],
        "f": asp[1],
    }
    cmap_shaded = {
        "O": k[0],
        "k": k[1],
        "d": k[1],
        "m": k[2],
        "c": k[3],
        "s": k[4],
        "g": k[5],
        "S": k[6],
        "H": k[7],
        "e": ink[0],
        "f": asp[0],
    }

    link_10x6 = [
        "..OOOOOO..",
        ".OHSSSgcO.",
        "OScOOOOmdO",
        "OdmSggmdkO",
        ".OddkkkkO.",
        "..OOOOOO..",
    ]
    link_9x6 = [
        "..OOOOO..",
        ".OHSSgcO.",
        "OScOOOmdO",
        "OdmSggmdO",
        ".OddkkkO.",
        "..OOOOO..",
    ]
    link_9x5 = [
        "..OOOOO..",
        ".OSSsgcO.",
        "OSmOOOmdO",
        ".OdmggdO.",
        "..OOOOO..",
    ]
    turn_left_8x7 = [
        "..OOOO..",
        ".OHSSgO.",
        "OHcOOmdO",
        "OSdOOmdO",
        "OdmSgmdO",
        ".OddkkO.",
        "..OOOO..",
    ]
    turn_right_8x7 = [
        "..OOOO..",
        ".OSSgcO.",
        "OSmOOmdO",
        "OcmOOdkO",
        "OdmgsdkO",
        ".OdkkkO.",
        "..OOOO..",
    ]
    loose_13x7 = [
        "..OOOOOOOOO..",
        ".OHHSSSsgmcO.",
        "OScOOOOOOOmdO",
        "OSdOfffeeOmdO",
        "OdmHSSSgsmdkO",
        ".OddmmddddkO.",
        "..OOOOOOOOO..",
    ]

    # Back outer arc of links
    stamp_template(px, w, h, 10, 1, link_10x6, cmap_lit, shear=0)
    stamp_template(px, w, h, 4, 2, link_9x6, cmap_lit, shear=-1)
    stamp_template(px, w, h, 17, 2, link_9x6, cmap_shaded, shear=1)

    # Inner coiled tier
    stamp_template(px, w, h, 7, 4, link_9x5, cmap_shaded, shear=0)
    stamp_template(px, w, h, 14, 4, link_9x5, cmap_shaded, shear=0)

    # Left and right turnaround links
    stamp_template(px, w, h, 1, 4, turn_left_8x7, cmap_lit, shear=0)
    stamp_template(px, w, h, 21, 4, turn_right_8x7, cmap_shaded, shear=0)

    # Inner front coil link
    stamp_template(px, w, h, 10, 6, link_9x5, cmap_lit, shear=0)

    # Interlocking bridges along back/sides
    set_px(px, w, h, 11, 3, k[6])
    set_px(px, w, h, 11, 4, k[3])
    set_px(px, w, h, 18, 3, k[5])
    set_px(px, w, h, 18, 4, k[2])

    # Front arc of the oval coil
    stamp_template(px, w, h, 3, 7, link_10x6, cmap_lit, shear=1)
    stamp_template(px, w, h, 9, 8, link_10x6, cmap_lit, shear=0)
    stamp_template(px, w, h, 15, 7, link_9x6, cmap_shaded, shear=1)

    # Interlocking overlaps on front coil
    fill_rect(px, w, h, 4, 8, 5, 9, k[5])
    set_px(px, w, h, 4, 8, k[7])
    fill_rect(px, w, h, 10, 10, 11, 10, k[6])
    set_px(px, w, h, 10, 11, k[3])

    # Loose heavy link lying flat in front
    stamp_template(px, w, h, 18, 8, loose_13x7, cmap_lit, shear=0)

    # Feed clasp hooking from coil into the left end of the loose front link
    set_px(px, w, h, 18, 10, k[0])
    set_px(px, w, h, 19, 10, k[6])
    set_px(px, w, h, 20, 10, k[5])
    set_px(px, w, h, 21, 10, k[3])
    set_px(px, w, h, 19, 11, k[3])
    set_px(px, w, h, 20, 11, k[2])
    set_px(px, w, h, 21, 11, k[0])

    # Extra contact shadow touches along front lower rim
    for x in range(5, 18):
        if px[x, 14][3] == 0:
            set_px(px, w, h, x, 14, ink[0])

    return img


def build_farriers_vise():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    draw = ImageDraw.Draw(img)

    st = PAL["steel"]
    wd = PAL["wood"]
    cd = PAL["cedar"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # 1. Floor contact shadow under splayed feet
    fill_rect(px, w, h, 2, 43, 11, 45, ink[0])
    fill_rect(px, w, h, 20, 43, 29, 45, ink[0])
    fill_rect(px, w, h, 10, 44, 21, 46, ink[0])
    fill_rect(px, w, h, 4, 42, 27, 44, asp[0])

    # 2. Thick oak post top crown (visible behind/between jaws) & main trunk
    fill_rect(px, w, h, 9, 5, 22, 12, wd[0])
    fill_rect(px, w, h, 10, 6, 21, 9, wd[5])
    fill_rect(px, w, h, 10, 6, 15, 7, wd[6])
    fill_rect(px, w, h, 17, 7, 21, 9, wd[4])

    # Main squared oak trunk (x: 9..22, y: 22..39)
    fill_rect(px, w, h, 9, 22, 22, 39, wd[0])
    for y in range(23, 39):
        set_px(px, w, h, 10, y, wd[5] if y < 31 else wd[4])
        for x in range(11, 18):
            col = wd[4]
            if x in (12, 15) and (y % 4 != 0):
                col = wd[3]
            elif x == 11 and y < 30:
                col = wd[5]
            elif x == 16 and y > 26:
                col = wd[3]
            set_px(px, w, h, x, y, col)
        # 3/4 corner edge and darker right side face
        set_px(px, w, h, 18, y, wd[3])
        set_px(px, w, h, 19, y, wd[2])
        set_px(px, w, h, 20, y, wd[2] if y < 29 else wd[1])
        set_px(px, w, h, 21, y, wd[1])

    # Oak wood knot and grain check on front face
    set_px(px, w, h, 14, 28, wd[2])
    set_px(px, w, h, 14, 29, wd[1])
    set_px(px, w, h, 13, 29, wd[2])
    set_px(px, w, h, 13, 28, wd[5])

    # Forged steel clamping strap around lower post (y: 31..33)
    fill_rect(px, w, h, 9, 31, 22, 33, st[0])
    for x in range(10, 22):
        col = st[4] if x < 14 else (st[3] if x < 18 else st[1])
        set_px(px, w, h, x, 32, col)
    set_px(px, w, h, 12, 32, st[5])
    set_px(px, w, h, 16, 32, st[5])

    # 3. Splayed oak feet (left, right, and front center)
    # Left splayed foot (x: 3..11, y: 35..44)
    draw.polygon([(10, 35), (3, 39), (3, 44), (10, 44), (11, 41)], fill=wd[0])
    # 3/4 sloped top plane of left foot
    draw.polygon([(10, 36), (4, 39), (4, 40), (10, 38)], fill=wd[5])
    set_px(px, w, h, 5, 39, cd[5])
    set_px(px, w, h, 6, 38, cd[5])
    set_px(px, w, h, 7, 38, wd[6])
    set_px(px, w, h, 8, 37, wd[6])
    # Front vertical face of left foot
    for x in range(4, 11):
        top_y = 41 if x < 7 else (40 if x < 9 else 39)
        for y in range(top_y, 44):
            set_px(px, w, h, x, y, wd[3] if y < 43 else wd[2])
    set_px(px, w, h, 4, 40, wd[4])
    set_px(px, w, h, 5, 40, wd[4])

    # Right splayed foot (x: 20..28, y: 35..44)
    draw.polygon([(21, 35), (28, 39), (28, 44), (21, 44), (20, 41)], fill=wd[0])
    # 3/4 sloped top plane of right foot
    draw.polygon([(21, 36), (27, 39), (27, 40), (21, 38)], fill=wd[4])
    set_px(px, w, h, 22, 37, wd[5])
    set_px(px, w, h, 23, 37, wd[4])
    set_px(px, w, h, 26, 39, wd[3])
    # Shaded front/right face of right foot
    for x in range(21, 28):
        top_y = 39 if x < 23 else (40 if x < 25 else 41)
        for y in range(top_y, 44):
            set_px(px, w, h, x, y, wd[2] if x < 25 and y < 43 else wd[1])

    # Front-center splayed foot projecting forward (x: 11..20, y: 37..45)
    fill_rect(px, w, h, 11, 37, 20, 45, wd[0])
    # Top 3/4 step plane of front foot (y: 38..40)
    for y in range(38, 41):
        for x in range(12, 20):
            col = wd[5] if x < 16 else wd[4]
            if y == 38 and x < 17:
                col = wd[6]
            set_px(px, w, h, x, y, col)
    # Front end-grain face of front foot (y: 41..44)
    for y in range(41, 45):
        for x in range(12, 20):
            col = wd[3] if x < 17 else wd[2]
            if y == 44 or (x in (14, 17) and y > 41):
                col = wd[2] if x < 17 else wd[1]
            set_px(px, w, h, x, y, col)
    # Iron anchor pins at splayed leg joints
    set_px(px, w, h, 10, 38, st[4])
    set_px(px, w, h, 21, 38, st[3])
    set_px(px, w, h, 13, 36, st[4])
    set_px(px, w, h, 18, 36, st[2])

    # 4. Internal clamping throat & heavy screw threads between jaws (x: 14..17, y: 8..14)
    fill_rect(px, w, h, 14, 8, 17, 14, st[0])
    for x in range(14, 18):
        set_px(px, w, h, x, 9, st[5] if x % 2 == 0 else st[2])
        set_px(px, w, h, x, 10, st[3] if x % 2 == 0 else st[1])
        set_px(px, w, h, x, 11, st[1])
        set_px(px, w, h, x, 13, st[2])

    # 5. Two blunt steel jaws crowning the post (y: 1..14)
    # Left blunt jaw (x: 5..14, y: 1..14)
    draw.polygon([(5, 1), (14, 1), (14, 14), (7, 14), (5, 10)], fill=st[0])
    # Left jaw 3/4 top plane (y: 2..6, x: 6..13)
    for y in range(2, 7):
        for x in range(6, 14):
            if y == 2 or x == 6:
                col = st[6]
            elif x + y < 13:
                col = st[5]
            else:
                col = st[4]
            set_px(px, w, h, x, y, col)
    # Left jaw front ridge & blunt front cheek (y: 7..13)
    for x in range(6, 14):
        set_px(px, w, h, x, 7, st[6] if x < 11 else st[5])
    for y in range(8, 14):
        x_start = 6 if y <= 10 else (7 if y <= 12 else 8)
        for x in range(x_start, 14):
            if x == x_start:
                col = st[4]
            elif y < 11:
                col = st[3] if x < 12 else st[2]
            else:
                col = st[2] if x < 12 else st[1]
            set_px(px, w, h, x, y, col)

    # Right blunt jaw (x: 17..26, y: 1..14)
    draw.polygon([(17, 1), (26, 1), (26, 10), (24, 14), (17, 14)], fill=st[0])
    # Right jaw 3/4 top plane (y: 2..6, x: 18..25)
    for y in range(2, 7):
        for x in range(18, 26):
            if x == 18 or (y == 2 and x < 23):
                col = st[5] if x > 18 else st[6]
            elif x < 23:
                col = st[4]
            else:
                col = st[3]
            set_px(px, w, h, x, y, col)
    # Right jaw front ridge & blunt front/right cheek (y: 7..13)
    for x in range(18, 26):
        set_px(px, w, h, x, 7, st[5] if x < 22 else st[4])
    for y in range(8, 14):
        x_end = 25 if y <= 10 else (24 if y <= 12 else 23)
        for x in range(18, x_end + 1):
            if x >= x_end - 1:
                col = st[1]
            elif y < 11:
                col = st[3] if x < 21 else st[2]
            else:
                col = st[2] if x < 21 else st[1]
            set_px(px, w, h, x, y, col)

    # 6. Broad screw housing (x: 7..24, y: 14..24)
    fill_rect(px, w, h, 7, 14, 24, 24, st[0])
    # Shadow cast by housing onto oak post below
    fill_rect(px, w, h, 10, 25, 21, 25, wd[0])
    # 3/4 top shelf of broad screw housing (y: 15..16)
    for x in range(8, 24):
        set_px(px, w, h, x, 15, st[5] if x < 15 else (st[4] if x < 20 else st[3]))
        set_px(px, w, h, x, 16, st[6] if x < 14 else (st[4] if x < 20 else st[3]))
    # Front face of broad screw housing (y: 17..23)
    for y in range(17, 24):
        for x in range(8, 24):
            if x < 12:
                col = st[4] if y < 20 else st[3]
            elif x < 20:
                col = st[3] if y < 21 else st[2]
            else:
                col = st[2] if x < 22 and y < 20 else st[1]
            set_px(px, w, h, x, y, col)
    # Housing corner bolts
    for bx, by in ((9, 17), (22, 17), (9, 23), (22, 23)):
        set_px(px, w, h, bx, by, st[5] if bx < 16 else st[3])

    # Central raised screw boss hub (x: 12..19, y: 16..24)
    fill_rect(px, w, h, 12, 16, 19, 24, st[0])
    for y in range(17, 24):
        for x in range(13, 19):
            if y == 17 or x == 13:
                col = st[5] if x + y < 34 else st[4]
            elif x < 17 and y < 22:
                col = st[4]
            else:
                col = st[2] if x < 18 else st[1]
            set_px(px, w, h, x, y, col)

    # 7. Horizontal sliding bar across the front (x: 1..30, y: 18..22)
    # Shadow of sliding bar on housing
    fill_rect(px, w, h, 8, 23, 23, 23, st[0])
    # Main horizontal bar shaft
    fill_rect(px, w, h, 3, 19, 28, 22, st[0])
    for x in range(4, 28):
        set_px(px, w, h, x, 20, st[6] if x < 18 else st[5])
        set_px(px, w, h, x, 21, st[3] if x < 19 else st[2])

    # Central screw-eye collar ring holding the sliding bar (x: 14..17, y: 18..23)
    fill_rect(px, w, h, 14, 18, 17, 19, st[0])
    fill_rect(px, w, h, 14, 22, 17, 23, st[0])
    set_px(px, w, h, 15, 18, st[6])
    set_px(px, w, h, 16, 18, st[5])
    set_px(px, w, h, 15, 23, st[2])
    set_px(px, w, h, 16, 23, st[1])

    # Forged end stop-knobs on left (x: 1..4) and right (x: 27..30)
    for kx, lit in ((1, True), (27, False)):
        fill_rect(px, w, h, kx + 1, 18, kx + 2, 22, st[0])
        fill_rect(px, w, h, kx, 19, kx + 3, 21, st[0])
        set_px(px, w, h, kx + 1, 19, st[6] if lit else st[5])
        set_px(px, w, h, kx + 2, 19, st[5] if lit else st[4])
        set_px(px, w, h, kx + 1, 20, st[4] if lit else st[3])
        set_px(px, w, h, kx + 2, 20, st[3] if lit else st[2])
        set_px(px, w, h, kx + 1, 21, st[2] if lit else st[1])
        set_px(px, w, h, kx + 2, 21, st[1])

    return img


def build_wire_spool():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    wd = PAL["wood"]
    cd = PAL["cedar"]
    dw = PAL["darkwood"]
    cp = PAL["orange"]
    st = PAL["steel"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # 1. Floor contact shadow under both floor wedges and spool bottom
    fill_rect(px, w, h, 1, 29, 30, 30, ink[0])
    fill_ellipse(px, w, h, 15.5, 28.5, 13.5, 2.2, asp[0])
    set_px(px, w, h, 1, 30, (0, 0, 0, 0))
    set_px(px, w, h, 30, 30, (0, 0, 0, 0))

    # 2. Rear 3/4 depth of the two floor chock wedges (beside the drum)
    # Left rear wedge top ramp (x: 1..6, y: 16..23)
    for y in range(16, 24):
        x_left = 1 if y >= 18 else 2
        for x in range(x_left, 7):
            if x == x_left or y == 16:
                col = dw[0]
            elif x <= x_left + 1:
                col = wd[4]
            else:
                col = dw[5] if (x + y) % 2 == 0 else dw[4]
            set_px(px, w, h, x, y, col)

    # Right rear wedge top ramp (x: 25..30, y: 16..23)
    for y in range(16, 24):
        x_right = 30 if y >= 18 else 29
        for x in range(25, x_right + 1):
            if x == x_right or y == 16:
                col = dw[0]
            elif x < x_right - 1:
                col = wd[4] if y < 20 else dw[5]
            else:
                col = dw[3]
            set_px(px, w, h, x, y, col)

    # 3. Far wooden disc (rear flange of the spool)
    cx = 15.5
    rx_disc, ry_disc = 11.6, 8.6
    cy_far_back = 9.8
    cy_far_front = 11.4
    for y in range(1, 21):
        for x in range(3, 29):
            dx = (x - cx) / rx_disc
            d_back = dx * dx + ((y - cy_far_back) / ry_disc) ** 2
            d_front = dx * dx + ((y - cy_far_front) / ry_disc) ** 2
            if d_back <= 1.0 or d_front <= 1.0:
                # Outer perimeter outline
                d_back_out = ((x - cx) / (rx_disc - 1.0)) ** 2 + ((y - cy_far_back) / (ry_disc - 1.0)) ** 2
                d_front_out = ((x - cx) / (rx_disc - 1.0)) ** 2 + ((y - cy_far_front) / (ry_disc - 1.0)) ** 2
                if (d_back <= 1.0 and d_back_out > 1.0 and y <= cy_far_front) or (
                    d_front <= 1.0 and d_front_out > 1.0 and y > cy_far_back
                ):
                    set_px(px, w, h, x, y, wd[0])
                elif d_front > 1.0:
                    # Visible 3/4 upper rim thickness of far wooden disc
                    if x < 13:
                        col = cd[6]
                    elif x < 19:
                        col = cd[5]
                    else:
                        col = cd[4] if x < 23 else cd[3]
                    set_px(px, w, h, x, y, col)
                else:
                    # Inner face of far disc mostly covered by copper drum
                    set_px(px, w, h, x, y, cd[2] if x < 18 else cd[1])

    # 4. Bright copper windings across the wide top drum
    rx_wire, ry_wire = 10.3, 7.4
    cy_wire_start = 11.2
    cy_wire_end = 20.0
    for y in range(3, 22):
        for x in range(4, 28):
            nx = (x - cx) / rx_wire
            if abs(nx) > 1.0:
                continue
            arc_h = ry_wire * math.sqrt(max(0.0, 1.0 - nx * nx))
            cy_surf = y + arc_h
            if cy_wire_start <= cy_surf <= cy_wire_end:
                # Dark copper outline along cylinder sides and rear flange crease
                if abs(nx) > 0.90 or cy_surf < cy_wire_start + 0.75:
                    set_px(px, w, h, x, y, cp[0])
                    continue
                coil_idx = int(round((cy_surf - cy_wire_start) * 1.45))
                is_peak = (coil_idx % 2) == 0
                # Cylindrical metallic copper shading + strand shimmer
                if -0.44 <= nx <= -0.14:
                    col = cp[5] if is_peak else cp[4]
                    if (x + y) % 5 == 0:
                        col = cp[5]
                elif -0.76 <= nx < -0.44 or -0.14 < nx <= 0.18:
                    col = cp[4] if is_peak else cp[3]
                elif -0.90 <= nx < -0.76 or 0.18 < nx <= 0.54:
                    col = cp[3] if is_peak else cp[2]
                else:
                    col = cp[2] if is_peak else cp[1]
                set_px(px, w, h, x, y, col)

    # 5. Near wooden disc (front flange) with 3/4 rim thickness
    cy_near_back = 19.0
    cy_near_front = 20.4
    rx_near, ry_near = 11.6, 8.8

    # First draw the 3/4 rim thickness behind the front face (upper arc y: 10..20)
    for y in range(10, 22):
        for x in range(3, 29):
            dx = (x - cx) / rx_near
            d_back = dx * dx + ((y - cy_near_back) / ry_near) ** 2
            d_front = dx * dx + ((y - cy_near_front) / ry_near) ** 2
            if d_back <= 1.0 and d_front > 1.0 and y < cy_near_front:
                d_back_inner = ((x - cx) / (rx_near - 0.95)) ** 2 + ((y - cy_near_back) / (ry_near - 0.95)) ** 2
                if d_back_inner > 1.0:
                    set_px(px, w, h, x, y, wd[0])
                else:
                    if x < 13:
                        col = cd[6]
                    elif x < 19:
                        col = cd[5]
                    elif x < 23:
                        col = cd[4]
                    else:
                        col = cd[3]
                    set_px(px, w, h, x, y, col)

    # Front flat planked face of the near wooden disc
    for y in range(11, 30):
        for x in range(3, 29):
            dx = (x - cx) / rx_near
            dy = (y - cy_near_front) / ry_near
            dist2 = dx * dx + dy * dy
            if dist2 <= 1.0:
                d_inner = ((x - cx) / (rx_near - 1.0)) ** 2 + ((y - cy_near_front) / (ry_near - 1.0)) ** 2
                if d_inner > 1.0:
                    # Dark wood outline on outer/lower boundary; crisp rim bevel on upper lip
                    if y >= cy_near_front - 2 or x <= 5 or x >= 26:
                        set_px(px, w, h, x, y, wd[0])
                    else:
                        set_px(px, w, h, x, y, cd[2] if x >= 18 else cd[3])
                else:
                    # Radial + top-left directional wood shading with horizontal plank seams
                    light = -0.55 * dx - 0.65 * dy
                    if light > 0.35:
                        col = cd[5]
                    elif light > 0.0:
                        col = cd[4]
                    elif light > -0.38:
                        col = cd[3]
                    else:
                        col = cd[2] if light > -0.68 else cd[1]

                    # Plank seams & subtle wood grain
                    if y in (16, 24):
                        col = cd[2] if x < 19 else cd[1]
                    elif y in (17, 25) and light > -0.2:
                        col = cd[5] if x < 15 else cd[4]
                    elif (x + y * 3) % 7 == 0 and -0.3 < light < 0.35:
                        col = cd[3] if col == cd[4] else col

                    set_px(px, w, h, x, y, col)

    # Small iron flange bolts on near wooden disc
    for bx, by in ((9, 18), (22, 18), (9, 23), (22, 23)):
        set_px(px, w, h, bx, by, st[1])
        set_px(px, w, h, bx, by - 1, st[4])

    # Square axle hole in the center of the near wooden disc (x: 13..18, y: 17..22)
    # Recessed wooden bevel frame around the square cutout
    for x in range(12, 20):
        set_px(px, w, h, x, 16, cd[2])
        set_px(px, w, h, x, 23, cd[6] if x < 18 else cd[5])
    for y in range(16, 24):
        set_px(px, w, h, 12, y, cd[2])
        set_px(px, w, h, 19, y, cd[5] if y < 22 else cd[6])

    # Crisp 6x6 square axle hole showing 3/4 interior tunnel depth
    for y in range(17, 23):
        for x in range(13, 19):
            if x == 13 or y == 17 or x == 18 or y == 22:
                set_px(px, w, h, x, y, dw[0])
            elif y == 18 or x == 14:
                set_px(px, w, h, x, y, dw[0] if (x == 14 and y == 18) else dw[1])
            else:
                # Recessed inner bottom/right wall of the square axle shaft
                if y == 21 and x >= 15:
                    set_px(px, w, h, x, y, dw[3])
                elif x == 17 and y >= 19:
                    set_px(px, w, h, x, y, dw[2])
                else:
                    set_px(px, w, h, x, y, dw[2] if (x + y) >= 35 else dw[1])

    # 6. Foreground triangular chock wedges holding the spool captive (left & right)
    # Left floor wedge (x: 1..10, y: 21..29)
    for x in range(1, 11):
        y_ramp = int(round(21.5 + (x - 1) * 0.72))
        for y in range(y_ramp - 1, 30):
            if x == 1 or y == 29 or (x == 10 and y >= y_ramp):
                col = dw[0]
            elif y == y_ramp - 1:
                col = dw[0]
            elif y <= y_ramp + 1:
                # 3/4 sloped top plane of left wedge pressing against spool
                col = wd[5] if x < 5 else wd[4]
            else:
                # Front triangular block face of left wedge
                if y == 28:
                    col = dw[1]
                elif x <= 3:
                    col = dw[4] if y < 26 else dw[3]
                else:
                    col = dw[3] if (y % 2 == 0) else dw[2]
            set_px(px, w, h, x, y, col)

    # Right floor wedge (x: 21..30, y: 21..29)
    for x in range(21, 31):
        y_ramp = int(round(21.5 + (30 - x) * 0.72))
        for y in range(y_ramp - 1, 30):
            if x == 30 or y == 29 or (x == 21 and y >= y_ramp):
                col = dw[0]
            elif y == y_ramp - 1:
                col = dw[0]
            elif y <= y_ramp + 1:
                # 3/4 sloped top plane facing top-left light directly
                col = wd[5] if x < 28 else wd[4]
            else:
                # Shaded front triangular face of right wedge
                if y == 28 or x >= 28:
                    col = dw[1]
                else:
                    col = dw[2] if (y % 2 == 0) else dw[1]
            set_px(px, w, h, x, y, col)

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-chain-coil", (32, 16), build_chain_coil()),
        ("fa-farriers-vise", (32, 48), build_farriers_vise()),
        ("fa-wire-spool", (32, 32), build_wire_spool()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()