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
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for cols in PAL.values()
    for rgba in cols
}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def validate_image(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Invalid mode {img.mode}, expected RGBA")
    if img.size != expected_size:
        raise ValueError(f"Invalid size {img.size}, expected {expected_size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_scroll_end_table():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    blue = PAL["blue"]
    cream = PAL["cream"]
    dwood = PAL["darkwood"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow on ground plane
    shadow_spans = {
        26: (8, 23, pave[1]),
        27: (5, 26, pave[1]),
        28: (4, 27, pave[0]),
        29: (4, 27, pave[0]),
        30: (6, 25, pave[1]),
        31: (10, 21, pave[1]),
    }
    for y, (x1, x2, col) in shadow_spans.items():
        hline(img, x1, x2, y, col)
    hline(img, 6, 25, 27, pave[0])
    hline(img, 4, 4, 28, pave[1])
    hline(img, 27, 27, 28, pave[1])
    hline(img, 4, 4, 29, pave[1])
    hline(img, 27, 27, 29, pave[1])
    hline(img, 8, 23, 30, pave[0])

    # 2. Single dark wooden foot (chunky oval/beveled plinth, y=23..29, x=6..25)
    hline(img, 9, 22, 23, dwood[0])
    # y=24: back top plane
    hline(img, 7, 24, 24, dwood[0])
    hline(img, 8, 15, 24, dwood[4])
    hline(img, 16, 23, 24, dwood[3])
    # y=25: mid top plane
    hline(img, 6, 25, 25, dwood[0])
    hline(img, 7, 13, 25, dwood[5])
    hline(img, 14, 19, 25, dwood[4])
    hline(img, 20, 24, 25, dwood[3])
    # y=26: front bevel of top plane
    hline(img, 6, 25, 26, dwood[0])
    hline(img, 7, 12, 26, dwood[5])
    hline(img, 13, 18, 26, dwood[4])
    hline(img, 19, 24, 26, dwood[3])
    # y=27: vertical front face of wooden foot
    hline(img, 6, 25, 27, dwood[0])
    hline(img, 7, 11, 27, dwood[3])
    hline(img, 12, 18, 27, dwood[2])
    hline(img, 19, 24, 27, dwood[1])
    # y=28: lower molded face
    hline(img, 7, 24, 28, dwood[0])
    hline(img, 8, 12, 28, dwood[2])
    hline(img, 13, 23, 28, dwood[1])
    # y=29: bottom outline
    hline(img, 9, 22, 29, dwood[0])

    # Cast shadow of scroll legs onto wooden foot top plane
    hline(img, 7, 13, 25, dwood[2])
    hline(img, 18, 24, 25, dwood[2])

    # 3. Two chunky parchment-scroll legs with coiled rolled ends facing forward
    # Mapped across x=4..27, y=12..25
    scroll_rows = [
        ".0000000........0000000.",  # y=12
        "023321220......022123210",  # y=13
        "0554143220....0334134430",  # y=14
        "065313220......023124430",  # y=15
        "06542000........00024420",  # y=16
        "06543000........00034320",  # y=17
        "065555430......055444430",  # y=18
        "0541114320....0444111330",  # y=19
        "0541651320....0541551320",  # y=20
        "0541514320....0444141320",  # y=21
        "0442143210....0333412210",  # y=22
        ".044333200....003333320.",  # y=23
        ".05400000......00000320.",  # y=24
        "..000..............000..",  # y=25
    ]
    for dy, row_str in enumerate(scroll_rows):
        y = 12 + dy
        for dx, ch in enumerate(row_str):
            if ch != ".":
                put(img, 4 + dx, y, cream[int(ch)])

    # 4. Blue oval tabletop (top plane y=1..11, front rim thickness y=7..14)
    top_spans = {
        1: (10, 21),
        2: (7, 24),
        3: (5, 26),
        4: (3, 28),
        5: (2, 29),
        6: (2, 29),
        7: (2, 29),
        8: (3, 28),
        9: (5, 26),
        10: (7, 24),
        11: (10, 21),
    }

    # Draw front vertical apron/thickness first (3 px drop below top plane)
    for y_top in range(6, 12):
        x1, x2 = top_spans[y_top]
        for x in range(x1, x2 + 1):
            for drop in (1, 2, 3):
                yr = y_top + drop
                if x == x1 or x == x2 or drop == 3:
                    put(img, x, yr, blue[0])
                else:
                    if x < 10:
                        put(img, x, yr, blue[3] if drop == 1 else blue[2])
                    elif x < 19:
                        put(img, x, yr, blue[2])
                    else:
                        put(img, x, yr, blue[1])

    # Draw top oval plane over the rim so the front edge is crisp
    for y, (x1, x2) in top_spans.items():
        prev_span = top_spans.get(y - 1)
        next_span = top_spans.get(y + 1)
        for x in range(x1, x2 + 1):
            is_top_border = (prev_span is None) or (x < prev_span[0] or x > prev_span[1])
            is_bot_border = (next_span is None) or (x < next_span[0] or x > next_span[1])
            is_side_border = (x == x1 or x == x2)

            if is_top_border or is_side_border:
                put(img, x, y, blue[0])
            elif is_bot_border:
                # Front bevel highlight of top plane before vertical drop
                if x < 14:
                    put(img, x, y, blue[4])
                elif x < 22:
                    put(img, x, y, blue[3])
                else:
                    put(img, x, y, blue[2])
            else:
                # Smooth top-left lighting across the oval top surface
                d = (x - 10) * 0.45 + (y - 3.5) * 1.1
                if d < 1.8:
                    put(img, x, y, blue[5])
                elif d < 5.5:
                    put(img, x, y, blue[4])
                elif d < 9.2:
                    put(img, x, y, blue[3])
                else:
                    put(img, x, y, blue[2])

    # Subtle inset decorative oval ring on the blue tabletop
    inset_pts_light = [(9, 9), (10, 9), (11, 10), (12, 10), (13, 10), (14, 10), (15, 10)]
    inset_pts_shade = [(16, 3), (17, 3), (18, 3), (19, 3), (20, 4), (21, 4), (22, 5)]
    for x, y in inset_pts_light:
        put(img, x, y, blue[4])
    for x, y in inset_pts_shade:
        put(img, x, y, blue[3])

    # Under-tabletop cast shadow onto tops of parchment legs right below blue[0] rim
    for x in range(2, 30):
        for y in range(11, 16):
            if img.getpixel((x, y)) == blue[0] and y + 1 < 32:
                below = img.getpixel((x, y + 1))
                if below in (cream[4], cream[5], cream[6]):
                    put(img, x, y + 1, cream[2])

    return img


def draw_open_book_clock():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    blue = PAL["blue"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    pave = PAL["pavement"]

    # 1. Ground contact shadow (y=43..47)
    hline(img, 3, 28, 43, pave[1])
    hline(img, 2, 29, 44, pave[0])
    hline(img, 1, 30, 45, pave[0])
    put(img, 1, 45, pave[1])
    put(img, 30, 45, pave[1])
    hline(img, 1, 11, 46, pave[0])
    hline(img, 12, 19, 46, pave[1])
    hline(img, 20, 30, 46, pave[0])
    put(img, 1, 46, pave[1])
    put(img, 30, 46, pave[1])
    hline(img, 3, 9, 47, pave[1])
    hline(img, 22, 28, 47, pave[1])

    # 2. Carved wooden bracket feet (y=41..45)
    # Left bracket foot (x=2..10)
    left_foot = [
        "000000000",  # y=41
        "054433320",  # y=42
        "05432200.",  # y=43
        "043200...",  # y=44
        "00000....",  # y=45
    ]
    for dy, row in enumerate(left_foot):
        for dx, ch in enumerate(row):
            if ch != ".":
                put(img, 2 + dx, 41 + dy, wood[int(ch)])

    # Right bracket foot (x=21..29)
    right_foot = [
        "000000000",  # y=41
        "033223210",  # y=42
        ".00222210",  # y=43
        "...002210",  # y=44
        "....00000",  # y=45
    ]
    for dy, row in enumerate(right_foot):
        for dx, ch in enumerate(row):
            if ch != ".":
                put(img, 21 + dx, 41 + dy, wood[int(ch)])

    # Gull-wing wave offset for open book pages (x=4..27)
    def page_wave(x):
        if x in (8, 9, 10, 11, 20, 21, 22, 23):
            return -2
        if x in (6, 7, 12, 13, 18, 19, 24, 25):
            return -1
        if x in (15, 16):
            return 1
        return 0

    # 3. Blue open-book case outer body & side boards (x=1..30, y=2..41)
    # Left blue cover wall (x=1..3) and right blue cover wall (x=28..30)
    for y in range(5, 41):
        # Left cover thickness (3/4 top bevel slopes from y=5..15, front edge y=15..40)
        put(img, 1, y, blue[0])
        if y <= 15:
            put(img, 2, y, blue[5] if y < 11 else blue[4])
            put(img, 3, y, blue[4] if y < 13 else blue[3])
        else:
            put(img, 2, y, blue[4] if y < 30 else blue[3])
            put(img, 3, y, blue[2])

        # Right cover thickness
        put(img, 30, y, blue[0])
        if y <= 15:
            put(img, 28, y, blue[3])
            put(img, 29, y, blue[3] if y < 11 else blue[2])
        else:
            put(img, 28, y, blue[1])
            put(img, 29, y, blue[2] if y < 28 else blue[1])

    # Top corners of side covers
    put(img, 2, 4, blue[0])
    put(img, 3, 4, blue[0])
    put(img, 28, 4, blue[0])
    put(img, 29, 4, blue[0])

    # Bottom blue cover base board (y=39..41) + center spine binding cuff (x=14..17, y=40..42)
    hline(img, 2, 13, 40, blue[3])
    hline(img, 18, 29, 40, blue[2])
    put(img, 1, 40, blue[0])
    put(img, 30, 40, blue[0])
    hline(img, 2, 29, 41, blue[0])
    # Center spine hinge cuff at bottom
    hline(img, 14, 17, 40, blue[2])
    hline(img, 14, 17, 41, blue[1])
    put(img, 13, 41, blue[0])
    put(img, 18, 41, blue[0])
    hline(img, 14, 17, 42, blue[0])

    # 4. Back blue cover wall + 3/4 top cream page-block plane + front open cream pages
    for x in range(4, 28):
        w = page_wave(x)
        yb = 4 + w       # Back outline of blue book cover (y=2..5)
        yp_top = yb + 2  # Start of cream page-block top plane (y=4..7)
        yf = 15 + w      # Front upper brow of open cream pages (y=13..16)
        y_bot = 39 + min(0, w)  # Bottom curve of cream pages (y=37..39)

        # Back blue hardcover rim
        put(img, x, yb, blue[0])
        if x < 14:
            put(img, x, yb + 1, blue[5] if x in (7, 8, 9, 10) else blue[4])
        elif x in (15, 16):
            put(img, x, yb + 1, blue[2])
        else:
            put(img, x, yb + 1, blue[3] if x < 24 else blue[2])
        put(img, x, yb + 2, cream[0] if x in (15, 16) else blue[1])

        # 3/4 Top plane of thick cream page block (yp_top+1 .. yf-1)
        for y in range(yp_top + 1, yf):
            if x == 15:
                col = cream[2]
            elif x == 16:
                col = cream[3]
            elif x < 15:
                if x in (7, 8, 9, 10, 11):
                    col = cream[6] if (x + y) % 3 != 0 else cream[5]
                elif x in (5, 6, 12):
                    col = cream[5]
                else:
                    col = cream[4]
            else:
                if x in (20, 21, 22):
                    col = cream[5] if (x + y) % 3 != 0 else cream[4]
                elif x < 25:
                    col = cream[4]
                else:
                    col = cream[3]
            put(img, x, y, col)

        # Front upper page brow highlight
        if x == 15:
            put(img, x, yf, cream[1])
        elif x == 16:
            put(img, x, yf, cream[2])
        elif x < 15:
            put(img, x, yf, cream[6] if 6 <= x <= 12 else cream[5])
        else:
            put(img, x, yf, cream[5] if 19 <= x <= 24 else cream[4])

        # Vertical front open pages (yf+1 .. y_bot)
        for y in range(yf + 1, y_bot + 1):
            if x == 15:
                col = cream[1] if y % 4 == 0 else cream[2]
            elif x == 16:
                col = cream[2] if y % 5 == 0 else cream[3]
            elif x < 15:
                if x == 4:
                    col = cream[3]
                elif x >= 13:
                    col = cream[4] if x == 13 else cream[3]
                else:
                    col = cream[5] if (x + y < 38) else cream[4]
            else:
                if x == 27:
                    col = cream[2]
                elif x >= 25:
                    col = cream[3]
                else:
                    col = cream[4] if y < 30 else cream[3]
            put(img, x, y, col)

        # Bottom thickness of layered pages above bottom blue cover (y_bot+1 .. 39)
        put(img, x, y_bot, cream[2] if x < 15 else cream[1])
        for y in range(y_bot + 1, 40):
            put(img, x, y, cream[1] if x < 16 else cream[0])

    # Subtle ruled page / text lines on the open cream pages for scale & texture
    hline(img, 6, 12, 31, cream[3])
    hline(img, 7, 11, 33, cream[3])
    hline(img, 6, 12, 35, cream[3])
    hline(img, 19, 24, 17, cream[3])

    # 5. Plain brass dial on left cream page (9x9 circle at x=5..13, y=19..27)
    dial_spans = {
        19: (7, 11),
        20: (6, 12),
        21: (5, 13),
        22: (5, 13),
        23: (5, 13),
        24: (5, 13),
        25: (5, 13),
        26: (6, 12),
        27: (7, 11),
    }
    # Soft cast shadow behind right/bottom of brass dial
    for y in range(21, 27):
        put(img, dial_spans[y][1] + 1, y + 1, cream[2])
    hline(img, 8, 12, 28, cream[2])

    for y, (x1, x2) in dial_spans.items():
        for x in range(x1, x2 + 1):
            is_edge = (
                y in (19, 27)
                or x == x1
                or x == x2
                or (y == 20 and x in (6, 12))
                or (y == 26 and x in (6, 12))
            )
            if is_edge:
                put(img, x, y, yellow[0])
            else:
                d = (x - 7) + (y - 21)
                if d <= 1:
                    put(img, x, y, yellow[5])
                elif d <= 3:
                    put(img, x, y, yellow[4])
                elif d <= 6:
                    put(img, x, y, yellow[3])
                else:
                    put(img, x, y, yellow[2])

    # Crisp clock hands on the plain brass dial (center at 9, 23)
    put(img, 9, 21, yellow[0])
    put(img, 9, 22, yellow[0])
    put(img, 9, 23, yellow[0])
    put(img, 10, 23, yellow[0])
    put(img, 11, 24, yellow[0])

    # 6. Recessed aperture & round brass pendulum on right cream page (x=18..26, y=19..35)
    # Arch cutout into the right cream page block
    hline(img, 20, 23, 19, cream[0])
    hline(img, 19, 24, 20, dwood[0])
    put(img, 18, 20, cream[0])
    put(img, 25, 20, cream[0])

    for y in range(21, 35):
        put(img, 17, y, cream[1])      # Left page cut edge
        for x in range(18, 26):
            put(img, x, y, dwood[0])   # Deep dark interior clock recess
        put(img, 26, y, cream[2] if y % 2 == 0 else cream[3])  # Lit 3/4 inner cut-page wall

    # Bottom inner cut-page sill catching top-left light
    hline(img, 18, 25, 35, cream[2])
    put(img, 17, 35, cream[0])
    put(img, 26, 35, cream[1])
    hline(img, 18, 25, 36, cream[1])

    # Subtle interior vertical clockwork backplate strip
    vline(img, 20, 21, 27, dwood[1])

    # Brass pendulum rod (x=21..22, y=20..27)
    vline(img, 21, 20, 27, yellow[4])
    vline(img, 22, 20, 27, yellow[1])

    # Round brass pendulum bob (6x6 circle at x=19..24, y=28..33, surrounded by dark cavity)
    bob_rows = [
        ".0000.",  # y=28
        "055430",  # y=29
        "054430",  # y=30
        "043320",  # y=31
        "032210",  # y=32
        ".0000.",  # y=33
    ]
    for dy, row in enumerate(bob_rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                put(img, 19 + dx, 28 + dy, yellow[int(ch)])

    return img


def draw_ribbon_tail_stool():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    green = PAL["green"]
    cream = PAL["cream"]
    red = PAL["red"]
    wood = PAL["wood"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow on floor (y=12..15)
    hline(img, 2, 29, 12, pave[1])
    hline(img, 1, 30, 13, pave[0])
    put(img, 1, 13, pave[1])
    put(img, 30, 13, pave[1])
    hline(img, 2, 29, 14, pave[0])
    put(img, 2, 14, pave[1])
    put(img, 29, 14, pave[1])
    hline(img, 4, 27, 15, pave[1])
    hline(img, 9, 13, 15, pave[0])
    hline(img, 18, 22, 15, pave[0])

    # 2. Four wooden block feet (two back corner feet + two front corner feet)
    # Back-left block foot (x=1..3, y=9..12)
    rect(img, 1, 9, 3, 12, wood[0])
    vline(img, 2, 9, 11, wood[3])
    vline(img, 3, 9, 11, wood[2])

    # Back-right block foot (x=28..30, y=9..12)
    rect(img, 28, 9, 30, 12, wood[0])
    vline(img, 28, 9, 11, wood[2])
    vline(img, 29, 9, 11, wood[1])

    # Front-left block foot (x=4..7, y=11..14)
    rect(img, 4, 11, 7, 14, wood[0])
    vline(img, 5, 11, 13, wood[5])
    put(img, 5, 13, wood[4])
    vline(img, 6, 11, 13, wood[3])

    # Front-right block foot (x=24..27, y=11..14)
    rect(img, 24, 11, 27, 14, wood[0])
    vline(img, 25, 11, 13, wood[4])
    put(img, 25, 13, wood[3])
    vline(img, 26, 11, 13, wood[2])

    # 3. Closed green folio body (padded top cover y=1..6, cream page edge y=7..9, lower board y=10..11)
    # Back spine binding wraps down at back corners (x=2..3 and x=28..29, y=3..9)
    vline(img, 1, 3, 8, green[0])
    vline(img, 2, 3, 9, green[3])
    put(img, 2, 9, green[0])
    vline(img, 30, 3, 8, green[0])
    vline(img, 29, 3, 9, green[1])
    put(img, 29, 9, green[0])

    # Padded green top cover (y=1..6)
    hline(img, 3, 28, 1, green[0])

    # y=2: rounded back book-spine ridge with subtle raised spine bands
    hline(img, 2, 29, 2, green[0])
    hline(img, 3, 15, 2, green[5])
    hline(img, 16, 28, 2, green[4])
    for bx in (8, 13, 18, 23):
        put(img, bx, 2, green[3])

    # y=3: hinge groove + top-left cushion dome highlight
    hline(img, 2, 16, 3, green[4])
    hline(img, 17, 29, 3, green[3])
    hline(img, 5, 13, 3, green[5])

    # y=4: plush padded folio top with 3 tufted footstool dimples
    hline(img, 3, 18, 4, green[4])
    hline(img, 19, 28, 4, green[3])
    hline(img, 5, 11, 4, green[5])
    for tx in (9, 15, 21):
        put(img, tx, 4, green[2])
        put(img, tx + 1, 4, green[5] if tx < 20 else green[4])

    # y=5: front padded slope of green cover
    put(img, 3, 5, green[2])
    hline(img, 4, 17, 5, green[4])
    hline(img, 18, 27, 5, green[3])
    put(img, 28, 5, green[2])
    for tx in (9, 15, 21):
        put(img, tx, 5, green[5] if tx < 20 else green[4])

    # y=6: overhanging upper green cover front rim
    put(img, 3, 6, cream[3])  # Left page bevel peek
    put(img, 4, 6, green[0])
    hline(img, 5, 15, 6, green[3])
    hline(img, 16, 26, 6, green[2])
    put(img, 27, 6, green[0])
    put(img, 28, 6, cream[2])  # Right page bevel peek

    # Side bevel of cream page block (x=3 and x=28, y=7..8)
    vline(img, 3, 7, 8, cream[4])
    vline(img, 28, 7, 8, cream[2])

    # Front cream page edge (x=4..27, y=7..9) with horizontal layered-page texture
    for y in (7, 8, 9):
        put(img, 4, y, cream[0])
        put(img, 27, y, cream[0])
        for x in range(5, 27):
            if y == 7:
                col = cream[4] if x < 16 else cream[3]
                if x % 4 == 0:
                    col = cream[3] if x < 16 else cream[2]
            elif y == 8:
                col = cream[6] if x < 16 else cream[5]
                if x % 3 == 1:
                    col = cream[5] if x < 16 else cream[4]
            else:
                col = cream[5] if x < 15 else cream[4]
                if x % 3 == 0:
                    col = cream[4] if x < 15 else cream[3]
            put(img, x, y, col)

    # Lower green folio board (y=10..11)
    put(img, 3, 9, green[0])
    put(img, 28, 9, green[0])
    put(img, 3, 10, green[0])
    hline(img, 4, 15, 10, green[2])
    hline(img, 16, 27, 10, green[1])
    put(img, 28, 10, green[0])
    hline(img, 4, 27, 11, green[0])

    # 4. Two broad red bookmarks (5px wide each at x=9..13 and x=18..22)
    # Emerging from between the cream pages at y=8 and trailing down to y=14 with forked tails
    def draw_bookmark(x0, shade_shift=0):
        # Page pinch shadow at y=8 where ribbon slips out between cream sheets
        put(img, x0, 8, cream[2])
        put(img, x0 + 4, 8, cream[1])
        put(img, x0 + 1, 8, red[3 - shade_shift])
        put(img, x0 + 2, 8, red[3 - shade_shift])
        put(img, x0 + 3, 8, red[2])

        # y=9..10: bright top bend curving out over the lower green board
        for y in (9, 10):
            put(img, x0, y, red[0])
            put(img, x0 + 1, y, red[5 - shade_shift])
            put(img, x0 + 2, y, red[4 - shade_shift])
            put(img, x0 + 3, y, red[3])
            put(img, x0 + 4, y, red[0])

        # y=11..12: broad ribbon trailing forward/down
        for y, s_hi, s_mid, s_lo in ((11, 4, 3, 2), (12, 4, 3, 2)):
            put(img, x0, y, red[0])
            put(img, x0 + 1, y, red[max(1, s_hi - shade_shift)])
            put(img, x0 + 2, y, red[s_mid])
            put(img, x0 + 3, y, red[s_lo])
            put(img, x0 + 4, y, red[0])

        # y=13..14: swallowtail V-notched ribbon tail
        put(img, x0, 13, red[0])
        put(img, x0 + 1, 13, red[3])
        put(img, x0 + 2, 13, red[0])
        put(img, x0 + 3, 13, red[2])
        put(img, x0 + 4, 13, red[0])

        put(img, x0, 14, red[0])
        put(img, x0 + 1, 14, red[0])
        put(img, x0 + 2, 14, pave[0])
        put(img, x0 + 3, 14, red[0])
        put(img, x0 + 4, 14, red[0])

    draw_bookmark(9, shade_shift=0)
    draw_bookmark(18, shade_shift=0)

    return img


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-scroll-end-table", (32, 32), draw_scroll_end_table()),
        ("fa-library-open-book-clock", (32, 48), draw_open_book_clock()),
        ("fa-library-ribbon-tail-stool", (32, 16), draw_ribbon_tail_stool()),
    ]

    for sprite_id, size, img in sprites:
        validate_image(img, size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()