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


def set_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        set_px(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        set_px(img, x, y, color)


def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, color)


def line_points(x0, y0, x1, y1):
    pts = []
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        pts.append((x, y))
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy
    return pts


def draw_line(img, x0, y0, x1, y1, color):
    for x, y in line_points(x0, y0, x1, y1):
        set_px(img, x, y, color)


def point_in_tri(px, py, a, b, c):
    def sign(p1, p2, p3):
        return (p1[0] - p3[0]) * (p2[1] - p3[1]) - (p2[0] - p3[0]) * (p1[1] - p3[1])

    p = (px, py)
    d1 = sign(p, a, b)
    d2 = sign(p, b, c)
    d3 = sign(p, c, a)
    has_neg = (d1 < 0) or (d2 < 0) or (d3 < 0)
    has_pos = (d1 > 0) or (d2 > 0) or (d3 > 0)
    return not (has_neg and has_pos)


def draw_sailbook():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    blue = PAL["blue"]
    cream = PAL["cream"]
    white = PAL["white"]
    yellow = PAL["yellow"]
    red = PAL["red"]
    asphalt = PAL["asphalt"]

    # Ground contact shadow
    hline(img, 3, 29, 29, asphalt[0])
    hline(img, 5, 28, 30, asphalt[1])
    hline(img, 14, 17, 30, asphalt[0])
    vline(img, 30, 21, 28, asphalt[1])
    set_px(img, 29, 29, asphalt[0])

    # Open blue floor folio cover boards (slightly tapered toward back for 3/4 view)
    for y in range(15, 29):
        lx = 3 if y < 20 else 2
        rx = 28 if y < 20 else 29
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y == 15 or y == 28:
                set_px(img, x, y, blue[0])
            elif y == 27:
                c = blue[3] if x < 14 else (blue[1] if x > 17 else blue[2])
                set_px(img, x, y, c)
            else:
                c = blue[4] if x < 8 else (blue[3] if x < 16 else blue[2])
                set_px(img, x, y, c)

    # Top-left rim highlight on left blue folio board
    vline(img, 3, 16, 19, blue[5])
    vline(img, 2, 20, 26, blue[4])
    set_px(img, 3, 20, blue[5])

    # Spine hinge hub at front center
    fill_rect(img, 14, 27, 17, 28, blue[1])
    hline(img, 14, 17, 29, blue[0])
    set_px(img, 15, 27, blue[3])
    set_px(img, 15, 28, yellow[3])
    set_px(img, 16, 28, yellow[2])

    # Brass folio corner mounts
    for cx, cy, hi, mid in [
        (2, 26, yellow[4], yellow[3]),
        (28, 26, yellow[3], yellow[2]),
    ]:
        set_px(img, cx, cy, yellow[0])
        set_px(img, cx + 1, cy, hi)
        set_px(img, cx, cy + 1, hi)
        set_px(img, cx + 1, cy + 1, mid)
        set_px(img, cx, cy + 2, yellow[0])
        set_px(img, cx + 1, cy + 2, yellow[0])

    for cx, hi in [(3, yellow[4]), (27, yellow[3])]:
        set_px(img, cx, 15, yellow[0])
        set_px(img, cx + 1, 15, yellow[0])
        set_px(img, cx, 16, hi)

    # Thick cream page block (open left & right arched wings + layered front edges)
    def page_profile(x):
        if x in (15, 16):
            return 17, 23, 27
        d = x - 4 if x < 15 else 27 - x
        if d == 0:
            return 16, 22, 26
        if d in (1, 2):
            return 15, 22, 26
        if 3 <= d <= 7:
            return 15, 21, 26
        if d in (8, 9):
            return 15, 22, 26
        return 16, 23, 27

    for x in range(4, 28):
        yb, yft, yfb = page_profile(x)
        # Back outline
        set_px(img, x, yb, cream[0])
        # Top open page surface
        for y in range(yb + 1, yft):
            if x in (15, 16):
                c = cream[1] if x == 15 else cream[2]
            elif x == 14:
                c = cream[3]
            elif x == 17:
                c = cream[2]
            elif x < 14:
                c = cream[6] if 6 <= x <= 11 else cream[5]
            else:
                c = cream[5] if 19 <= x <= 23 else cream[4]
            set_px(img, x, y, c)

        # Front upper page crease/lip
        if x in (15, 16):
            set_px(img, x, yft, cream[0])
        elif x < 15:
            set_px(img, x, yft - 1, cream[6] if 6 <= x <= 12 else cream[5])
            set_px(img, x, yft, cream[2])
        else:
            set_px(img, x, yft - 1, cream[5] if 18 <= x <= 24 else cream[4])
            set_px(img, x, yft, cream[1])

        # Thick front page stack with horizontal page striations
        for y in range(yft + 1, yfb):
            if x in (15, 16):
                c = blue[1] if x == 16 else blue[2]
            elif x < 15:
                c = cream[4] if (y % 2 == 0) else cream[2]
                if x >= 13:
                    c = cream[2] if (y % 2 == 0) else cream[1]
            else:
                c = cream[3] if (y % 2 == 0) else cream[1]
                if x >= 25:
                    c = cream[2] if (y % 2 == 0) else cream[1]
            set_px(img, x, y, c)

        # Bottom outline of page block
        set_px(img, x, yfb, blue[0] if x in (15, 16) else cream[0])

    # Outer vertical outlines of the page block
    vline(img, 4, 16, 26, cream[0])
    vline(img, 27, 16, 26, cream[0])

    # Subtle illuminated initial & script hints on visible front page corners
    set_px(img, 6, 19, blue[3])
    set_px(img, 7, 19, red[3])
    hline(img, 8, 11, 19, cream[3])
    hline(img, 21, 25, 19, cream[2])

    # Crimson & gold bookmark ribbon draping over the front center gutter
    set_px(img, 15, 24, red[3])
    set_px(img, 16, 24, red[1])
    set_px(img, 15, 25, red[4])
    set_px(img, 16, 25, red[2])
    set_px(img, 15, 26, red[3])
    set_px(img, 16, 26, red[0])
    set_px(img, 15, 27, yellow[4])

    # Cast shadows from the two sails onto the open cream pages
    for x in range(7, 15):
        set_px(img, x, 18, cream[2])
        if x >= 10:
            set_px(img, x, 19, cream[2])
    for x in range(17, 25):
        sy = 22 - (x - 16) // 2
        set_px(img, x, sy + 1, cream[1])
        if sy + 2 < 23:
            set_px(img, x, sy + 2, cream[2])

    # SAIL 1: Tall stiff triangular paper sail rising from upper-back center fold
    a1 = (13, 1)
    b1 = (5, 16)
    c1 = (15, 19)
    for y in range(1, 20):
        for x in range(5, 16):
            if point_in_tri(x + 0.2, y + 0.2, a1, b1, c1) or point_in_tri(x, y, a1, b1, c1):
                crease_x = 13.0 - (y - 1) * 0.14
                if x < crease_x - 0.5:
                    col = white[6] if x <= 8 else white[5]
                elif x < crease_x + 0.5:
                    col = white[6]
                else:
                    col = white[4] if x <= 13 else white[3]
                set_px(img, x, y, col)

    # Subtle paper script lines on Sail 1
    hline(img, 9, 11, 10, white[3])
    hline(img, 8, 11, 13, white[3])
    hline(img, 12, 14, 14, white[2])

    # Crisp outline of Sail 1 in white[0], tucking cleanly into center fold
    draw_line(img, a1[0], a1[1], b1[0], b1[1], white[0])
    draw_line(img, b1[0], b1[1], c1[0], c1[1], white[0])
    draw_line(img, a1[0], a1[1], c1[0], c1[1], white[0])
    # Highlight bevel right inside left leech of Sail 1
    for x, y in line_points(a1[0], a1[1] + 2, b1[0] + 1, b1[1] - 1):
        if img.getpixel((x + 1, y))[3] == 255 and img.getpixel((x + 1, y)) != white[0]:
            set_px(img, x + 1, y, white[6])

    # SAIL 2: Second stiff triangular paper sail rising from front-center fold
    a2 = (19, 4)
    c2 = (16, 22)
    b2 = (26, 17)
    for y in range(4, 23):
        for x in range(16, 27):
            if point_in_tri(x, y, a2, c2, b2):
                crease_x = 19.0
                if x < crease_x:
                    col = white[6] if x == 17 else white[5]
                elif x == int(crease_x):
                    col = white[5]
                else:
                    col = white[4] if x <= 21 else (white[3] if x <= 23 else white[2])
                set_px(img, x, y, col)

    # Subtle paper script lines on Sail 2
    hline(img, 20, 22, 12, white[2])
    hline(img, 20, 23, 15, white[2])

    # Crisp outline of Sail 2 in white[0]
    draw_line(img, a2[0], a2[1], c2[0], c2[1], white[0])
    draw_line(img, a2[0], a2[1], b2[0], b2[1], white[0])
    draw_line(img, c2[0], c2[1], b2[0], b2[1], white[0])
    # Center fold insertion shadow at gutter base
    vline(img, 15, 17, 19, cream[0])
    vline(img, 16, 20, 22, cream[0])

    return img


def draw_v_bookcase():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    steel = PAL["steel"]
    yellow = PAL["yellow"]
    blue = PAL["blue"]
    brick = PAL["brick"]
    cream = PAL["cream"]
    asphalt = PAL["asphalt"]

    def wing_dy(x):
        d = (23 - x) if x <= 23 else (x - 24)
        return (d + 2) // 5

    # Ground contact shadow following the V-footprint
    for x in range(3, 45):
        dy = wing_dy(x)
        yb = 25 + dy
        set_px(img, x, yb + 1, asphalt[0])
        if 4 <= x <= 43:
            set_px(img, x, yb + 2, asphalt[1])
    vline(img, 45, 22, 29, asphalt[1])

    # Oak cabinet body & top planes of both hinged wings
    for x in range(3, 45):
        dy = wing_dy(x)
        y_top = 1 + dy
        y_lip = 8 + dy
        y_bot = 25 + dy
        is_left = x <= 23

        # Top plane (7-8 px deep shallow trunk top)
        set_px(img, x, y_top, wood[0])
        for y in range(y_top + 1, y_lip):
            if x in (3, 44):
                col = wood[0]
            elif x in (23, 24):
                col = wood[0]
            elif y == y_lip - 1:
                col = wood[6] if is_left else wood[5]
            elif y == y_top + 1:
                col = wood[6] if is_left else wood[4]
            elif y == y_top + 3:
                col = wood[4] if is_left else wood[3]
            else:
                col = wood[5] if is_left else wood[4]
            set_px(img, x, y, col)

        # Molding groove separating top plane from front elevation
        set_px(img, x, y_lip, wood[0] if x in (3, 23, 24, 44) else wood[1])

        # Front elevation oak framing (fascia, stiles, middle shelf, bottom rail)
        for off in range(1, 18):
            y = y_lip + off
            if off == 17:
                set_px(img, x, y, wood[0])
            elif x in (3, 44):
                set_px(img, x, y, wood[0])
            elif x in (23, 24):
                set_px(img, x, y, wood[0])
            elif x == 4:
                set_px(img, x, y, wood[5])
            elif x == 5:
                set_px(img, x, y, wood[3] if off in (1, 8, 9, 16) else wood[1])
            elif x == 22:
                set_px(img, x, y, wood[3])
            elif x == 25:
                set_px(img, x, y, wood[2])
            elif x == 42:
                set_px(img, x, y, wood[4] if off in (1, 8, 9, 16) else wood[3])
            elif x == 43:
                set_px(img, x, y, wood[2])
            elif off == 1:
                set_px(img, x, y, wood[4] if is_left else wood[3])
            elif off == 8:
                set_px(img, x, y, wood[5] if is_left else wood[4])
            elif off == 9:
                set_px(img, x, y, wood[2] if is_left else wood[1])
            elif off == 16:
                set_px(img, x, y, wood[4] if is_left else wood[3])
            else:
                # Recessed interior cavity (upper shelf: off 2..7, lower shelf: off 10..15)
                if off in (2, 10):
                    set_px(img, x, y, darkwood[0])
                elif off in (7, 15):
                    set_px(img, x, y, wood[3] if is_left else wood[2])
                else:
                    is_side_shadow = (x == 6) or (x == 26)
                    set_px(img, x, y, darkwood[0] if is_side_shadow else darkwood[1])

    # Subtle oak grain ticks on top planes
    for gx, gy in [(9, 6), (10, 6), (15, 4), (16, 4), (31, 4), (32, 4), (37, 6), (38, 6)]:
        set_px(img, gx, gy, wood[3])

    # Short rows of blue and russet book spines inside both wings
    def draw_book_row(books, shelf_off, is_left):
        for bx, bw, bh, ramp_name, band_off in books:
            ramp = blue if ramp_name == "blue" else brick
            hi_idx = 4 if is_left else 3
            mid_idx = 3 if is_left else 2
            sh_idx = 2 if is_left else 1
            for dx in range(bw):
                x = bx + dx
                y_lip = 8 + wing_dy(x)
                y_bot_book = y_lip + shelf_off + 5
                y_top_book = y_bot_book - bh + 1
                # Cream page top peeking in 3/4 view
                if dx == bw - 1:
                    set_px(img, x, y_top_book, ramp[0])
                else:
                    set_px(img, x, y_top_book, cream[5] if is_left else cream[4])
                # Vertical book spine
                for y in range(y_top_book + 1, y_bot_book + 1):
                    if dx == bw - 1:
                        col = ramp[0]
                    elif dx == 0:
                        col = ramp[hi_idx]
                    else:
                        col = ramp[mid_idx]
                    if dx < bw - 1 and (y - y_top_book) == band_off:
                        col = yellow[4] if (dx == 0 and is_left) else yellow[3]
                    elif dx == 0 and bw == 2 and (y - y_top_book) == bh - 1:
                        col = ramp[sh_idx]
                    set_px(img, x, y, col)

    # Left wing upper shelf (x=6..21): short row of 5 books (x=9..21), recessed nook at x=6..8
    draw_book_row(
        [
            (9, 3, 5, "brick", 2),
            (12, 2, 4, "blue", 2),
            (14, 3, 5, "brick", 3),
            (17, 3, 5, "blue", 2),
            (20, 2, 4, "brick", 2),
        ],
        2,
        True,
    )

    # Left wing lower shelf (x=6..21): short row of 5 books (x=6..18), recessed nook at x=19..21
    draw_book_row(
        [
            (6, 3, 5, "blue", 2),
            (9, 3, 4, "brick", 2),
            (12, 2, 5, "blue", 3),
            (14, 2, 5, "blue", 2),
            (16, 3, 5, "brick", 2),
        ],
        10,
        True,
    )

    # Right wing upper shelf (x=26..41): short row of 5 books (x=26..38), recessed nook at x=39..41
    draw_book_row(
        [
            (26, 3, 5, "blue", 2),
            (29, 2, 4, "brick", 2),
            (31, 3, 5, "blue", 3),
            (34, 3, 5, "brick", 2),
            (37, 2, 4, "blue", 2),
        ],
        2,
        False,
    )

    # Right wing lower shelf (x=26..41): short row of 5 books (x=29..41), recessed nook at x=26..28
    draw_book_row(
        [
            (29, 3, 4, "brick", 2),
            (32, 3, 5, "blue", 2),
            (35, 2, 5, "brick", 3),
            (37, 2, 4, "brick", 2),
            (39, 3, 5, "blue", 2),
        ],
        10,
        False,
    )

    # Center trunk hinges (two steel straps on top plane + two front hinge knuckles)
    for hy in (2, 5):
        hline(img, 21, 26, hy, steel[0])
        set_px(img, 21, hy + 1, steel[0])
        set_px(img, 22, hy + 1, steel[4])
        set_px(img, 23, hy + 1, steel[6])
        set_px(img, 24, hy + 1, steel[5])
        set_px(img, 25, hy + 1, steel[3])
        set_px(img, 26, hy + 1, steel[0])

    for ky in (12, 19):
        set_px(img, 23, ky, steel[0])
        set_px(img, 24, ky, steel[0])
        set_px(img, 23, ky + 1, steel[5])
        set_px(img, 24, ky + 1, steel[3])
        set_px(img, 23, ky + 2, steel[4])
        set_px(img, 24, ky + 2, steel[2])
        set_px(img, 23, ky + 3, steel[0])
        set_px(img, 24, ky + 3, steel[0])

    # Brass travel-trunk corner brackets (outer left & right, top & bottom)
    # Left outer corners (x=3..5, dy=4 -> y_top=5, y_lip=12, y_bot=29)
    for bx, by, c1, c2 in [
        (3, 5, yellow[5], yellow[4]),
        (3, 11, yellow[5], yellow[4]),
        (3, 27, yellow[4], yellow[3]),
    ]:
        set_px(img, bx, by, yellow[0])
        set_px(img, bx + 1, by, c1)
        set_px(img, bx + 2, by, yellow[0])
        set_px(img, bx, by + 1, yellow[0])
        set_px(img, bx + 1, by + 1, c2)

    # Right outer corners (x=42..44, dy=4)
    for bx, by, c1, c2 in [
        (42, 5, yellow[4], yellow[3]),
        (42, 11, yellow[4], yellow[3]),
        (42, 27, yellow[3], yellow[2]),
    ]:
        set_px(img, bx, by, yellow[0])
        set_px(img, bx + 1, by, c1)
        set_px(img, bx + 2, by, yellow[0])
        set_px(img, bx + 1, by + 1, c2)
        set_px(img, bx + 2, by + 1, yellow[0])

    # Protruding metal travel-trunk side clasps on left (x=2..3) and right (x=44..45)
    vline(img, 2, 18, 22, steel[0])
    vline(img, 3, 19, 21, steel[5])
    set_px(img, 3, 18, steel[0])
    set_px(img, 3, 22, steel[0])
    set_px(img, 4, 20, steel[3])

    vline(img, 45, 18, 22, steel[0])
    vline(img, 44, 19, 21, steel[3])
    set_px(img, 44, 18, steel[0])
    set_px(img, 44, 22, steel[0])
    set_px(img, 43, 20, steel[4])

    return img


def draw_scroll_sled():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    cream = PAL["cream"]
    red = PAL["red"]
    steel = PAL["steel"]
    wood = PAL["wood"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]

    # Ground contact shadow beneath runners
    hline(img, 6, 43, 29, asphalt[0])
    hline(img, 8, 41, 30, asphalt[1])
    hline(img, 6, 10, 23, asphalt[1])

    # FAR (BACK) CURVED RUNNER (left prow curl + right rear kickup)
    far_curl = [
        (9, 20, red[1]), (8, 20, red[0]), (9, 19, red[2]),
        (8, 19, red[2]), (7, 19, red[0]),
        (8, 18, red[2]), (7, 18, red[3]), (6, 18, red[0]),
        (7, 17, red[3]), (6, 17, red[0]),
        (7, 16, red[3]), (6, 16, red[0]),
        (7, 15, red[0]), (6, 15, red[3]), (5, 15, red[0]),
        (7, 14, red[0]), (6, 14, red[3]), (5, 14, red[0]),
        (8, 13, red[0]), (7, 13, red[2]), (6, 13, red[4]), (5, 13, red[0]),
        (8, 12, red[0]), (7, 12, red[3]), (6, 12, red[0]),
        (9, 13, red[0]), (8, 14, red[2]), (9, 14, red[0]),
    ]
    for px, py, col in far_curl:
        set_px(img, px, py, col)

    # Diagonal red crossbar linking far prow curl to near prow curl
    draw_line(img, 3, 17, 6, 14, red[0])
    draw_line(img, 3, 18, 6, 15, red[4])
    draw_line(img, 4, 18, 7, 15, red[2])

    # Far runner rear curved tail peeking on the right
    for px, py, col in [
        (43, 20, red[2]), (44, 20, red[0]),
        (43, 19, red[0]), (44, 19, red[2]), (45, 19, red[0]),
        (44, 18, red[0]), (45, 18, red[3]), (46, 18, red[0]),
        (45, 17, red[0]), (46, 17, red[0]),
    ]:
        set_px(img, px, py, col)

    # LOW RED SLED PLATFORM / DECK (x=6..43, top bed y=16..20, front rail y=21..23)
    for y in range(17, 21):
        lx = 8 - (y - 17) // 2
        rx = 42 + (y - 17) // 2
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y == 17:
                set_px(img, x, y, red[0])
            else:
                set_px(img, x, y, red[4] if x < 24 else red[3])
    hline(img, 8, 10, 18, red[5])

    # Front rail of low red sled deck (y=21..23)
    hline(img, 6, 43, 21, red[4])
    hline(img, 30, 43, 21, red[3])
    set_px(img, 6, 21, red[0])
    set_px(img, 43, 21, red[0])
    for x in range(6, 44):
        if x in (6, 43):
            set_px(img, x, 22, red[0])
        elif x in (14, 25, 36):
            set_px(img, x, 22, yellow[4])
        else:
            set_px(img, x, 22, red[3] if x < 28 else red[2])
    hline(img, 6, 43, 23, red[0])

    # Three short sled stanchions/struts (y=24..25) leaving clean daylight slots
    for sx, mid_col in [(13, red[3]), (24, red[3]), (35, red[2])]:
        for y in (24, 25):
            set_px(img, sx, y, red[0])
            set_px(img, sx + 1, y, mid_col)
            set_px(img, sx + 2, y, red[0])

    # NEAR (FRONT) CURVED RUNNER: horizontal glide rail (x=8..41, y=26..28)
    for x in range(8, 42):
        set_px(img, x, 26, red[0])
        set_px(img, x, 27, red[4] if x < 24 else red[3])
        # Steel runner glide shoe along ground edge
        set_px(img, x, 28, steel[4] if 10 <= x <= 20 else (steel[3] if x < 34 else steel[1]))
    set_px(img, 8, 28, steel[0])
    set_px(img, 41, 28, steel[0])

    # Smooth curved front-left gooseneck prow of near runner (x=1..8, y=15..28)
    near_prow = [
        # (x, y, color)
        (7, 25, red[0]), (7, 26, red[4]), (7, 27, red[3]), (7, 28, steel[0]),
        (6, 25, red[0]), (6, 26, red[4]), (6, 27, steel[3]), (6, 28, steel[0]),
        (5, 24, red[0]), (5, 25, red[5]), (5, 26, red[3]), (5, 27, steel[0]),
        (4, 23, red[0]), (4, 24, red[5]), (4, 25, red[4]), (4, 26, steel[3]), (4, 27, steel[0]),
        (3, 21, red[0]), (3, 22, red[5]), (3, 23, red[4]), (3, 24, steel[4]), (3, 25, steel[0]),
        (1, 18, red[0]), (1, 19, red[0]), (1, 20, red[0]), (1, 21, red[0]), (1, 22, steel[0]),
        (2, 16, red[0]), (2, 17, red[5]), (2, 18, red[5]), (2, 19, red[5]), (2, 20, red[4]), (2, 21, red[3]), (2, 22, steel[3]), (2, 23, steel[0]),
        (3, 15, red[0]), (3, 16, red[5]), (3, 17, red[4]), (3, 18, red[0]), (3, 19, red[0]), (3, 20, red[0]),
        (4, 15, red[0]), (4, 16, red[4]), (4, 17, red[0]),
        (5, 15, red[0]), (5, 16, red[3]), (5, 17, red[4]), (5, 18, red[0]),
        (6, 16, red[0]), (6, 17, red[0]), (6, 18, red[0]),
    ]
    for px, py, col in near_prow:
        set_px(img, px, py, col)

    # Smooth curved rear-right tail of near runner (x=41..45, y=22..27)
    near_tail = [
        (41, 25, red[0]), (41, 26, red[3]), (41, 27, steel[2]),
        (42, 25, red[0]), (42, 26, red[3]), (42, 27, steel[0]),
        (43, 24, red[0]), (43, 25, red[3]), (43, 26, steel[2]), (43, 27, steel[0]),
        (44, 23, red[0]), (44, 24, red[4]), (44, 25, steel[0]),
        (45, 22, red[0]), (45, 23, red[3]), (45, 24, red[0]),
    ]
    for px, py, col in near_tail:
        set_px(img, px, py, col)

    # THREE FAT PARCHMENT ROLLS LYING CROSSWISE (x0 = 10, 21, 32; each 11px wide)
    base_spiral_outer = {
        (8, 8),
        (7, 8), (6, 8), (5, 8), (4, 8), (3, 8),
        (2, 7), (2, 6), (2, 5), (2, 4), (2, 3),
        (3, 2), (4, 2), (5, 2), (6, 2), (7, 2),
        (8, 3), (8, 4), (8, 5),
    }
    base_spiral_inner = {
        (7, 6), (6, 6), (5, 6), (4, 6),
        (4, 5), (4, 4), (5, 4), (6, 4),
    }

    circle_spans = {
        0: (3, 7),
        1: (2, 8),
        2: (1, 9),
        3: (0, 10),
        4: (0, 10),
        5: (0, 10),
        6: (0, 10),
        7: (0, 10),
        8: (1, 9),
        9: (2, 8),
        10: (3, 7),
    }

    for idx, x0 in enumerate((10, 21, 32)):
        # 1) Cylindrical top plane extending back in 3/4 perspective (y=2..16)
        for rx in range(11):
            x = x0 + rx
            if 3 <= rx <= 7:
                yb = 2
            elif rx in (2, 8):
                yb = 3
            elif rx in (1, 9):
                yb = 4
            else:
                yb = 5

            set_px(img, x, yb, cream[0])
            for y in range(yb + 1, 17):
                if rx in (0, 10):
                    col = cream[0]
                elif rx == 1:
                    col = cream[4] if idx < 2 else cream[3]
                elif rx == 2:
                    col = cream[6]
                elif rx == 3:
                    col = cream[6] if (y <= 8 and idx < 2) else cream[5]
                elif rx in (4, 5):
                    col = cream[5] if idx < 2 else cream[4]
                elif rx in (6, 7):
                    col = cream[4] if idx < 2 else cream[3]
                elif rx == 8:
                    col = cream[3] if idx < 2 else cream[2]
                else:
                    col = cream[2] if idx < 2 else cream[1]
                set_px(img, x, y, col)

            # Leather tie-down strap arching over each fat parchment cylinder
            ys = yb + 5
            if 1 <= rx <= 9:
                set_px(img, x, ys - 1, wood[0])
                if rx == 4:
                    sc = yellow[4]
                elif rx <= 3:
                    sc = wood[5]
                elif rx <= 6:
                    sc = wood[4]
                else:
                    sc = wood[2]
                set_px(img, x, ys, sc)
                set_px(img, x, ys + 1, wood[0])

        # Subtle parchment sheet overlap seam on top cylinder
        seam_rx = 6 if idx != 1 else 4
        vline(img, x0 + seam_rx, 3, 6, cream[3])
        vline(img, x0 + seam_rx, 9, 11, cream[3])

        # 2) Forward-facing 11x11 cream spiral end (y=12..22)
        if idx == 0:
            sp_outer = base_spiral_outer
            sp_inner = base_spiral_inner
        elif idx == 1:
            sp_outer = {(10 - sx, sy) for sx, sy in base_spiral_outer}
            sp_inner = {(10 - sx, sy) for sx, sy in base_spiral_inner}
        else:
            sp_outer = {(sx, 10 - sy) for sx, sy in base_spiral_outer}
            sp_inner = {(sx, 10 - sy) for sx, sy in base_spiral_inner}

        for ry in range(11):
            y = 12 + ry
            rmin, rmax = circle_spans[ry]
            for rx in range(rmin, rmax + 1):
                x = x0 + rx
                is_border = (
                    ry in (0, 10)
                    or rx in (rmin, rmax)
                )
                if is_border:
                    if ry == 0 and 3 <= rx <= 7:
                        # Crisp beveled front edge between top cylinder and spiral face
                        set_px(img, x, y, cream[2] if rx <= 4 else cream[1])
                    else:
                        set_px(img, x, y, cream[0])
                elif (rx, ry) in sp_inner:
                    set_px(img, x, y, cream[0])
                elif (rx, ry) in sp_outer:
                    set_px(img, x, y, cream[1])
                else:
                    s = rx + ry
                    if s <= 8 and idx < 2:
                        set_px(img, x, y, cream[6])
                    elif s <= 13:
                        set_px(img, x, y, cream[5])
                    else:
                        set_px(img, x, y, cream[4])

        # Contact shadow under each round scroll end on the red sled rail
        hline(img, x0 + 3, x0 + 7, 23, red[0])
        set_px(img, x0 + 2, 22, red[1])
        set_px(img, x0 + 8, 22, red[1])

    # Tie-down strap anchor ends fastening onto left and right edges of sled bed
    vline(img, 9, 10, 17, wood[0])
    vline(img, 43, 10, 18, wood[0])
    set_px(img, 9, 16, yellow[3])
    set_px(img, 43, 17, yellow[3])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x = idx % expected_size[0]
                y = idx // expected_size[0]
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-library-sailbook", (32, 32), draw_sailbook()),
        ("fa-library-v-bookcase", (48, 32), draw_v_bookcase()),
        ("fa-library-scroll-sled", (48, 32), draw_scroll_sled()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()