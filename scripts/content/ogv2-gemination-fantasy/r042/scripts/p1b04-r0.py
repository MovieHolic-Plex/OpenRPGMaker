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
ALLOWED_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def draw_v_trough():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    oak = PAL["cedar"]
    blue = PAL["blue"]
    navy = PAL["navy"]
    red = PAL["red"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # Contact shadows under squat end supports and low trough keel
    hline(img, 3, 11, 29, pave[0])
    hline(img, 4, 10, 29, ink[0])
    hline(img, 4, 10, 30, pave[0])

    hline(img, 36, 44, 29, pave[0])
    hline(img, 37, 43, 29, ink[0])
    hline(img, 37, 43, 30, pave[0])

    hline(img, 14, 33, 29, pave[1])
    hline(img, 18, 29, 29, pave[0])

    # Squat end supports (rear cradle shoulders peeking behind the back board)
    rect(img, 4, 10, 8, 14, oak[0])
    hline(img, 5, 7, 11, oak[4])
    rect(img, 5, 12, 7, 13, oak[2])

    rect(img, 39, 10, 43, 14, oak[0])
    hline(img, 40, 42, 11, oak[3])
    rect(img, 40, 12, 42, 13, oak[1])

    # Squat end supports (lower cradles & chunky twin feet under the V-boards)
    # Left squat support (x=4..10, y=21..28)
    for y in range(22, 28):
        px(img, 4, y, oak[0])
        px(img, 10, y, oak[0])
        px(img, 5, y, oak[4] if y < 26 else oak[3])
        px(img, 6, y, oak[4] if y < 25 else oak[3])
        px(img, 7, y, oak[3] if y < 26 else oak[2])
        px(img, 8, y, oak[3] if y < 25 else oak[2])
        px(img, 9, y, oak[2] if y < 26 else oak[1])
    px(img, 5, 22, oak[5])
    px(img, 6, 25, oak[5])
    px(img, 7, 25, oak[1])  # joinery dowel
    hline(img, 4, 6, 28, oak[0])
    hline(img, 8, 10, 28, oak[0])
    px(img, 7, 27, oak[0])
    px(img, 7, 28, ink[0])

    # Right squat support (x=37..43, y=21..28)
    for y in range(22, 28):
        px(img, 37, y, oak[0])
        px(img, 43, y, oak[0])
        px(img, 38, y, oak[3] if y < 26 else oak[2])
        px(img, 39, y, oak[3] if y < 25 else oak[2])
        px(img, 40, y, oak[2])
        px(img, 41, y, oak[2] if y < 25 else oak[1])
        px(img, 42, y, oak[1])
    px(img, 38, 22, oak[4])
    px(img, 39, 25, oak[4])
    px(img, 40, 25, oak[0])  # joinery dowel
    hline(img, 37, 39, 28, oak[0])
    hline(img, 41, 43, 28, oak[0])
    px(img, 40, 27, oak[0])
    px(img, 40, 28, ink[0])

    # Back oak board sloping down into the deep V (y=5..13)
    # Tapered ends show the V-profile notch between back and front boards
    hline(img, 3, 44, 5, oak[0])
    # Top thickness bevel of back board
    px(img, 2, 6, oak[0])
    px(img, 45, 6, oak[0])
    hline(img, 3, 18, 6, oak[6])
    hline(img, 19, 35, 6, oak[5])
    hline(img, 36, 44, 6, oak[4])

    px(img, 2, 7, oak[0])
    px(img, 45, 7, oak[0])
    hline(img, 3, 16, 7, oak[5])
    hline(img, 17, 37, 7, oak[4])
    hline(img, 38, 44, 7, oak[3])

    # Sloping inner face of back board plunging into the deep V seam
    back_bounds = {
        8: (3, 44, oak[4], oak[3]),
        9: (3, 44, oak[4], oak[3]),
        10: (3, 44, oak[3], oak[2]),
        11: (3, 44, oak[3], oak[2]),
        12: (4, 43, oak[2], oak[1]),
        13: (4, 43, oak[1], oak[1]),
    }
    for y, (xl, xr, c_left, c_right) in back_bounds.items():
        px(img, xl, y, oak[0])
        px(img, xr, y, oak[0])
        for x in range(xl + 1, xr):
            px(img, x, y, c_left if x < 34 else c_right)
    # Wood grain details visible on open right end of back board
    hline(img, 35, 40, 8, oak[4])
    hline(img, 32, 37, 10, oak[3])
    hline(img, 38, 42, 11, oak[1])
    hline(img, 30, 42, 13, oak[0])  # deep V vertex shadow

    # Slanted row of 5 chunky blue books packed on the left/mid (x=6..29)
    blue_books = [
        (8, 3, blue, [7, 11], yellow[4], yellow[3]),
        (12, 4, navy, [8, 11], cream[5], cream[4]),
        (16, 2, blue, [6, 10], yellow[4], yellow[3]),
        (20, 4, blue, [8, 12], cream[5], cream[4]),
        (24, 3, navy, [7, 11], yellow[4], yellow[3]),
    ]
    for idx, (x_bot, y_top, ramp, bands, b_hi, b_lo) in enumerate(blue_books):
        is_last = idx == len(blue_books) - 1
        for y in range(y_top, 14):
            sx = x_bot - ((13 - y) // 4)
            if y == y_top:
                hline(img, sx, sx + 4, y, ramp[0])
            elif y in (y_top + 1, y_top + 2):
                # 3/4 top page block framed by blue covers
                px(img, sx, y, ramp[0])
                px(img, sx + 1, y, cream[6] if y == y_top + 1 else cream[5])
                px(img, sx + 2, y, cream[5] if y == y_top + 1 else cream[4])
                px(img, sx + 3, y, cream[4] if y == y_top + 1 else cream[3])
                px(img, sx + 4, y, ramp[0])
            elif y == y_top + 3:
                # Top headband of tilted spine
                px(img, sx, y, ramp[0])
                px(img, sx + 1, y, ramp[5])
                px(img, sx + 2, y, ramp[4])
                px(img, sx + 3, y, ramp[3])
                px(img, sx + 4, y, ramp[0])
            else:
                px(img, sx, y, ramp[0])
                if y in bands:
                    px(img, sx + 1, y, b_hi)
                    px(img, sx + 2, y, b_hi)
                    px(img, sx + 3, y, b_lo)
                else:
                    dark_step = 1 if y >= 12 else 0
                    px(img, sx + 1, y, ramp[4 - dark_step])
                    px(img, sx + 2, y, ramp[3 - dark_step])
                    px(img, sx + 3, y, ramp[2 - dark_step])
                px(img, sx + 4, y, ramp[0])

            # Visible side plane of the rightmost blue book facing the open end
            if is_last and y >= y_top + 2:
                px(img, sx + 5, y, blue[2] if y < 11 else blue[1])
                px(img, sx + 6, y, blue[0])

    # One red volume leaning diagonally across the open right end (x=29..41, y=5..13)
    hline(img, 36, 39, 5, red[0])
    # y=6: top spine corner & lit cream top page block
    px(img, 35, 6, red[0])
    px(img, 36, 6, red[5])
    px(img, 37, 6, cream[6])
    px(img, 38, 6, cream[5])
    px(img, 39, 6, cream[4])
    px(img, 40, 6, red[0])
    # y=7
    px(img, 34, 7, red[0])
    px(img, 35, 7, red[5])
    px(img, 36, 7, red[4])
    px(img, 37, 7, red[4])
    px(img, 38, 7, cream[5])
    px(img, 39, 7, cream[4])
    px(img, 40, 7, cream[3])
    px(img, 41, 7, red[0])

    # y=8..13: diagonal spine, wide leaning red front cover & fore-edge pages
    red_rows = [
        (8, 33, 39, True),
        (9, 32, 38, True),
        (10, 31, 38, True),
        (11, 30, 37, True),
        (12, 30, 36, False),
        (13, 29, 35, False),
    ]
    for y, lx, rx_cov, has_pages in red_rows:
        px(img, lx, y, red[0])
        is_band = y in (9, 11)
        px(img, lx + 1, y, yellow[4] if is_band else red[5])
        px(img, lx + 2, y, yellow[3] if is_band else red[3])
        for cx in range(lx + 3, rx_cov + 1):
            shade = red[4] if (cx - lx <= 4 and y <= 11) else red[3]
            if y == 13:
                shade = red[2]
            px(img, cx, y, shade)
        if has_pages:
            px(img, rx_cov + 1, y, cream[3] if y <= 9 else cream[2])
            px(img, rx_cov + 2, y, red[0])
        else:
            px(img, rx_cov + 1, y, red[0])

    # Gold emblem on the leaning red volume's front cover
    px(img, 35, 10, yellow[4])
    px(img, 36, 10, yellow[3])
    px(img, 34, 11, yellow[3])

    # Front oak board of the deep V (y=14..24)
    # Inner lip outline at y=14
    hline(img, 3, 44, 14, oak[0])

    # Bright lit top thickness bevel of front board (y=15..16)
    px(img, 2, 15, oak[0])
    px(img, 45, 15, oak[0])
    hline(img, 3, 20, 15, oak[6])
    hline(img, 21, 37, 15, oak[5])
    hline(img, 38, 44, 15, oak[4])

    px(img, 2, 16, oak[0])
    px(img, 45, 16, oak[0])
    hline(img, 3, 17, 16, oak[5])
    hline(img, 18, 36, 16, oak[4])
    hline(img, 37, 44, 16, oak[3])

    # Outer front face of front oak board sloping down to the lower V-keel (y=17..24)
    front_bounds = [
        (17, 2, 45, oak[4], oak[3]),
        (18, 3, 44, oak[4], oak[3]),
        (19, 3, 44, oak[3], oak[2]),
        (20, 3, 44, oak[3], oak[2]),
        (21, 4, 43, oak[2], oak[2]),
        (22, 4, 43, oak[2], oak[1]),
        (23, 4, 43, oak[1], oak[1]),
    ]
    for y, xl, xr, c_left, c_right in front_bounds:
        px(img, xl, y, oak[0])
        px(img, xr, y, oak[0])
        for x in range(xl + 1, xr):
            px(img, x, y, c_left if x < 31 else c_right)

    # Oak wood grain texture across front board
    hline(img, 8, 15, 17, oak[5])
    hline(img, 22, 28, 18, oak[5])
    hline(img, 13, 21, 19, oak[4])
    hline(img, 33, 39, 18, oak[4])
    hline(img, 6, 12, 21, oak[3])
    hline(img, 25, 32, 20, oak[2])
    px(img, 31, 20, oak[1])  # small oak knot
    px(img, 30, 20, oak[4])

    # Bottom V-keel outline
    hline(img, 5, 42, 24, oak[0])

    return img


def draw_book_tunnel_seat():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    walnut = PAL["wood"]
    dwood = PAL["darkwood"]
    green = PAL["green"]
    cream = PAL["cream"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # Contact shadow at base (y=29..30)
    hline(img, 3, 28, 29, ink[0])
    px(img, 3, 29, pave[0])
    px(img, 28, 29, pave[0])
    hline(img, 4, 27, 30, pave[0])
    hline(img, 8, 23, 30, pave[1])

    # Single curved walnut shell: top curved dome/arch plane (y=4..12)
    top_arch_spans = {
        4: (8, 23),
        5: (6, 25),
        6: (5, 26),
        7: (4, 27),
        8: (4, 27),
        9: (4, 27),
        10: (3, 28),
        11: (3, 28),
        12: (3, 28),
    }
    for y, (xl, xr) in top_arch_spans.items():
        if y == 4:
            hline(img, xl, xr, y, walnut[0])
            continue
        for x in range(xl, xr + 1):
            prev_xl, prev_xr = top_arch_spans[y - 1]
            if x == xl or x == xr or x < prev_xl or x > prev_xr:
                px(img, x, y, walnut[0])
            else:
                # Smooth cylindrical shading from bright top-left to shaded right curve
                if x <= 7:
                    c = walnut[6] if y <= 9 else walnut[5]
                elif x <= 14:
                    c = walnut[5]
                elif x <= 21:
                    c = walnut[4]
                elif x <= 25:
                    c = walnut[3]
                else:
                    c = walnut[2]
                px(img, x, y, c)

    # Subtle bent-walnut wood grain on visible top shoulders & front bend
    hline(img, 5, 7, 8, walnut[5])
    hline(img, 24, 26, 9, walnut[2])
    hline(img, 6, 13, 12, walnut[5])
    hline(img, 14, 21, 12, walnut[4])
    hline(img, 22, 26, 12, walnut[3])

    # Front laminated arch & curved side legs descending to floor (y=13..28)
    for y in range(13, 29):
        xl, xr = (4, 27) if y == 28 else (3, 28)
        for x in range(xl, xr + 1):
            # Tunnel opening cutout (x=8..23 with curved inner upper corners)
            in_tunnel = False
            if y == 16 and 10 <= x <= 21:
                in_tunnel = True
            elif y == 17 and 9 <= x <= 22:
                in_tunnel = True
            elif y >= 18 and 8 <= x <= 23:
                in_tunnel = True

            if in_tunnel:
                # Deep recessed shadow inside the walnut book tunnel
                px(img, x, y, dwood[0] if y <= 18 else dwood[1])
                continue

            # Walnut arch outlines (outer border & inner tunnel arch border)
            is_outline = False
            if x == xl or x == xr:
                is_outline = True
            elif y == 28 and (x <= 7 or x >= 24):
                is_outline = True
            elif y == 15 and 10 <= x <= 21:
                is_outline = True
            elif y == 16 and x in (9, 22):
                is_outline = True
            elif y == 17 and x in (8, 23):
                is_outline = True
            elif y >= 18 and x in (7, 24):
                is_outline = True

            if is_outline:
                px(img, x, y, walnut[0])
            else:
                # Laminated bent-plywood edge + outer curved cheek highlights/shadows
                if x == 4:
                    c = walnut[5] if y < 25 else walnut[4]
                elif x in (5, 6):
                    c = walnut[4] if x == 5 else walnut[3]
                    if y >= 26:
                        c = walnut[3] if x == 5 else walnut[2]
                elif x in (25, 26):
                    c = walnut[3] if x == 25 else walnut[2]
                    if y >= 25:
                        c = walnut[2] if x == 25 else walnut[1]
                elif x == 27:
                    c = walnut[2] if y < 20 else walnut[1]
                else:
                    # Upper front arch thickness (y=13..16)
                    if y == 13:
                        c = walnut[4] if x < 18 else walnut[3]
                    else:
                        c = walnut[3] if x < 19 else walnut[2]
                px(img, x, y, c)

    # Row of 6 upright colorful books inside the open front tunnel (x=8..23, y=16..28)
    books = [
        (8, 10, 19, PAL["red"], [21, 26], PAL["yellow"][4]),
        (11, 12, 18, PAL["yellow"], [20, 25], PAL["red"][2]),
        (13, 15, 17, PAL["blue"], [19, 24], cream[5]),
        (16, 18, 19, PAL["teal"], [22, 26], PAL["yellow"][3]),
        (19, 20, 18, PAL["orange"], [20, 25], cream[4]),
        (21, 23, 19, PAL["pink"], [21, 26], PAL["yellow"][4]),
    ]
    for x1, x2, y_spine, ramp, bands, band_col in books:
        # Recessed cream top page edges peeking inside the tunnel shadow
        for x in range(x1, x2 + 1):
            if x == x2:
                px(img, x, y_spine - 1, ramp[0])
            else:
                px(img, x, y_spine - 1, cream[3] if x == x1 else cream[2])

        # Upright colorful spine
        for y in range(y_spine, 29):
            if y == 28:
                hline(img, x1, x2, y, ramp[0])
                continue
            for x in range(x1, x2 + 1):
                if x == x2:
                    px(img, x, y, ramp[0])
                elif y == y_spine:
                    # Top crown tucked under arch shadow
                    px(img, x, y, ramp[2] if x == x1 else ramp[1])
                elif y in bands:
                    px(img, x, y, band_col)
                else:
                    if x == x1:
                        px(img, x, y, ramp[4] if y < 26 else ramp[3])
                    else:
                        px(img, x, y, ramp[3] if y < 26 else ramp[2])

    # Cast shadow of the green seat pad onto the top walnut shell
    hline(img, 9, 23, 11, walnut[2])
    hline(img, 10, 22, 11, walnut[1])

    # Plush green seat pad resting on top of the walnut shell (x=7..24, y=2..10)
    pad_spans = {
        2: (10, 21),
        3: (8, 23),
        4: (7, 24),
        5: (7, 24),
        6: (7, 24),
        7: (7, 24),
        8: (7, 24),
        9: (8, 23),
        10: (9, 22),
    }
    for y, (xl, xr) in pad_spans.items():
        if y in (2, 10):
            hline(img, xl, xr, y, green[0])
            continue
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                px(img, x, y, green[0])
            elif y == 3 and (x < 10 or x > 21):
                px(img, x, y, green[0])
            elif y == 9 and x in (8, 23):
                px(img, x, y, green[0])
            elif y <= 7:
                # Top plane of green cushion
                if y <= 4 and x <= 17:
                    c = green[5] if (x <= 14 and y == 3) else green[4]
                elif x <= 19:
                    c = green[4]
                else:
                    c = green[3]
                px(img, x, y, c)
            elif y == 8:
                # Rounded front lip bevel of cushion
                if x in (8, 23):
                    px(img, x, y, green[0])
                else:
                    px(img, x, y, green[4] if x <= 14 else green[3])
            elif y == 9:
                # Plump front vertical edge of cushion
                px(img, x, y, green[2] if x <= 16 else green[1])

    # Tufted button dimples on green seat pad
    px(img, 12, 5, green[2])
    px(img, 13, 5, green[5])
    px(img, 19, 5, green[2])
    px(img, 20, 5, green[4])

    return img


def draw_fan_pages():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    cream = PAL["cream"]
    red = PAL["red"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # Contact shadow matching the notched semicircular standing footprint
    hline(img, 3, 12, 14, pave[0])
    hline(img, 6, 11, 14, ink[0])
    hline(img, 19, 28, 14, pave[0])
    hline(img, 20, 25, 14, ink[0])
    px(img, 2, 13, pave[0])
    px(img, 29, 13, pave[0])
    px(img, 13, 12, pave[0])
    px(img, 18, 12, pave[0])
    hline(img, 14, 17, 11, ink[0])

    # Semicircular fan outer back arc y_top(x) and front notched boundary y_front(x)
    y_top_map = {}
    for x in range(2, 30):
        dx = abs(x - 15.5)
        if dx <= 3.6:
            y_top_map[x] = 1
        elif dx <= 6.6:
            y_top_map[x] = 2
        elif dx <= 9.6:
            y_top_map[x] = 3
        elif dx <= 11.6:
            y_top_map[x] = 4
        elif dx <= 12.6:
            y_top_map[x] = 5
        else:
            y_top_map[x] = 6

    # Front boundary of the pale page fan with a deep V-notch at the near spine (x=12..19)
    y_front_map = {}
    for x in range(2, 30):
        if x in (2, 3, 28, 29):
            y_front_map[x] = 6
        elif x in (4, 5, 26, 27):
            y_front_map[x] = 6
        elif x in (6, 7, 8, 9, 10, 11, 20, 21, 22, 23, 24, 25):
            y_front_map[x] = 7
        elif x in (12, 19):
            y_front_map[x] = 6
        elif x in (13, 18):
            y_front_map[x] = 5
        else:
            # Deep center V-notch apex at x=14..17
            y_front_map[x] = 4

    # Draw pale semicircular fan top plane (cream ramp)
    for x in range(2, 30):
        yt = y_top_map[x]
        yf = y_front_map[x]
        for y in range(yt, yf + 1):
            if y == yt:
                px(img, x, y, cream[0])
            else:
                # Top-left lighting across the fanned pages
                if x <= 14:
                    c = cream[6] if y <= yt + 2 else cream[5]
                elif x <= 17:
                    c = cream[5] if y == yt + 1 else cream[4]
                else:
                    c = cream[5] if (y == yt + 1 and x <= 22) else cream[4]
                px(img, x, y, c)

    # Radial fan page crease lines radiating from the near spine notch (15.5, 5)
    radial_rays = [
        [(13, 4), (11, 3), (9, 3)],
        [(14, 3), (12, 2)],
        [(12, 5), (9, 5), (6, 4)],
        [(11, 6), (7, 6), (5, 5)],
        [(17, 3), (19, 2)],
        [(18, 4), (20, 3), (22, 3)],
        [(19, 5), (22, 5), (25, 4)],
        [(20, 6), (24, 6), (26, 5)],
    ]
    for ray in radial_rays:
        for rx, ry in ray:
            if ry > y_top_map.get(rx, 99) and ry <= y_front_map.get(rx, -1):
                px(img, rx, ry, cream[3] if rx < 16 else cream[2])

    # Standing vertical lower/outer page edges on far left (x=2..3) & far right (x=28..29)
    vline(img, 2, 6, 12, cream[0])
    for y in range(7, 12):
        px(img, 3, y, cream[5] if (y % 2 == 1) else cream[4])
    px(img, 3, 12, cream[0])

    for y in range(7, 12):
        px(img, 28, y, cream[3] if (y % 2 == 1) else cream[2])
    px(img, 28, 12, cream[0])
    vline(img, 29, 6, 12, cream[0])

    # Both red covers spread wide across front-left (x=4..14) and front-right (x=17..27)
    # Left red cover wing
    for x in range(4, 15):
        yc_top = y_front_map[x] + 1
        if x in (4, 5):
            yc_bot = 12
        elif x <= 11:
            yc_bot = 13
        elif x == 12:
            yc_bot = 12
        else:
            yc_bot = 11

        for y in range(yc_top, yc_bot + 1):
            if y == yc_bot or x == 4:
                px(img, x, y, red[0])
            elif x == 14:
                px(img, x, y, red[2] if y == yc_top else red[1])
            elif y == yc_top:
                px(img, x, y, red[5] if x <= 11 else red[4])
            else:
                px(img, x, y, red[4] if y <= yc_top + 2 else red[3])

    # Gold embossed accent on left red cover
    hline(img, 6, 10, 10, yellow[4])
    px(img, 6, 11, yellow[3])

    # Right red cover wing (shaded slightly darker on right side)
    for x in range(17, 28):
        yc_top = y_front_map[x] + 1
        if x in (26, 27):
            yc_bot = 12
        elif x >= 20:
            yc_bot = 13
        elif x == 19:
            yc_bot = 12
        else:
            yc_bot = 11

        for y in range(yc_top, yc_bot + 1):
            if y == yc_bot or x == 27:
                px(img, x, y, red[0])
            elif x == 17:
                px(img, x, y, red[1] if y > yc_top else red[2])
            elif y == yc_top:
                px(img, x, y, red[4] if x <= 23 else red[3])
            else:
                px(img, x, y, red[3] if y <= yc_top + 1 else red[2])

    # Gold embossed accent on right red cover
    hline(img, 21, 25, 10, yellow[3])
    px(img, 25, 11, yellow[2])

    # Deep notch at the near spine (x=15..16, y=4..10)
    hline(img, 15, 16, 4, red[0])
    for y in range(5, 10):
        if y in (6, 8):
            px(img, 15, y, yellow[3])
            px(img, 16, y, yellow[2])
        else:
            px(img, 15, y, red[2])
            px(img, 16, y, red[1])
    hline(img, 14, 17, 10, red[0])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: invalid alpha {a} at pixel index {idx}")
        if a == 255 and (r, g, b) not in ALLOWED_RGBS:
            raise ValueError(
                f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at pixel index {idx} not in palette"
            )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-v-trough", (48, 32), draw_v_trough()),
        ("fa-library-book-tunnel-seat", (32, 32), draw_book_tunnel_seat()),
        ("fa-library-fan-pages", (32, 16), draw_fan_pages()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()