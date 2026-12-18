import math
import os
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
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, col)


def vline(img, x, y0, y1, col):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, col)


def fill_rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, col)


def draw_book_34(img, x0, w, y_top, y_bot, scheme):
    cream = PAL["cream"]
    white = PAL["white"]
    blue = PAL["blue"]
    navy = PAL["navy"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]

    if scheme == "blue":
        c_out = blue[0]
        c_dark = blue[1]
        c_mid = blue[2]
        c_lit = blue[3]
        c_hi = blue[4]
        c_top = blue[5]
        band_a, band_b = yellow[4], yellow[3]
    elif scheme == "navy":
        c_out = navy[0]
        c_dark = navy[1]
        c_mid = blue[2]
        c_lit = blue[3]
        c_hi = blue[4]
        c_top = blue[5]
        band_a, band_b = yellow[4], orange[3]
    elif scheme == "ochre":
        c_out = yellow[0]
        c_dark = yellow[1]
        c_mid = yellow[2]
        c_lit = yellow[3]
        c_hi = yellow[4]
        c_top = yellow[5]
        band_a, band_b = orange[2], yellow[5]
    else:  # amber-ochre
        c_out = orange[0]
        c_dark = orange[1]
        c_mid = orange[2]
        c_lit = orange[3]
        c_hi = yellow[4]
        c_top = yellow[5]
        band_a, band_b = yellow[5], blue[2]

    x1 = x0 + w - 1
    # 3/4 visible top of book (2 rows showing cover boards + cream page block)
    px(img, x0, y_top, c_lit)
    for x in range(x0 + 1, x1):
        px(img, x, y_top, cream[4])
    px(img, x1, y_top, c_dark)

    px(img, x0, y_top + 1, c_top)
    for x in range(x0 + 1, x1):
        px(img, x, y_top + 1, white[5] if x == x0 + 1 else cream[5])
    px(img, x1, y_top + 1, c_out)

    # Broad spine face
    for y in range(y_top + 2, y_bot + 1):
        for x in range(x0, x1 + 1):
            if x == x1:
                col = c_out
            elif x == x0:
                col = c_hi
            elif x == x0 + 1:
                col = c_lit
            elif x == x1 - 1 and w >= 5:
                col = c_dark
            else:
                col = c_mid
            px(img, x, y, col)

    # Decorative spine bands
    by1 = y_top + 3
    by2 = y_bot - 1
    if by1 <= y_bot:
        for x in range(x0, x1):
            px(img, x, by1, band_a if x <= x0 + 1 else band_b)
    if by2 > by1 + 1:
        for x in range(x0, x1):
            px(img, x, by2, band_a if x <= x0 + 1 else band_b)


def draw_open_scissor_shelf():
    # 32x48 px: Two oversized oak scissor handles form open loops above a narrow bookcase,
    # with crossed blades framing two shelves of broad blue and ochre books.
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    floorwood = PAL["floorwood"]
    darkwood = PAL["darkwood"]
    steel = PAL["steel"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft contact shadow under bookcase
    hline(img, 4, 28, 45, ink[0])
    px(img, 29, 45, asphalt[0])
    hline(img, 5, 28, 46, asphalt[0])
    hline(img, 7, 26, 46, ink[0])

    # 2. Narrow oak bookcase in 3/4 top-down view (x=3..28, y=17..45)
    # Top 3/4 plane of bookcase cornice (y=17..23, 7px deep top structure)
    hline(img, 5, 26, 17, wood[0])
    for y, x0, x1 in [(18, 4, 27), (19, 4, 27), (20, 3, 28), (21, 3, 28)]:
        px(img, x0, y, wood[0])
        px(img, x1, y, wood[0])
        for x in range(x0 + 1, x1):
            if y == 21:
                col = cedar[6] if x < 14 else (cedar[5] if x < 22 else wood[5])
            elif x < 12:
                col = cedar[5]
            elif x < 21:
                col = wood[6] if y == 18 else cedar[4]
            else:
                col = wood[5]
            px(img, x, y, col)
    # Wood grain details on top plane
    hline(img, 6, 10, 19, cedar[6])
    hline(img, 14, 18, 19, wood[4])
    hline(img, 19, 24, 20, wood[4])
    hline(img, 7, 11, 20, wood[5])

    # Cornice front vertical edge & underside shadow molding
    px(img, 3, 22, wood[0])
    px(img, 28, 22, wood[0])
    for x in range(4, 28):
        px(img, x, 22, wood[4] if x < 14 else (wood[3] if x < 22 else wood[2]))
    px(img, 4, 23, wood[0])
    px(img, 27, 23, wood[0])
    hline(img, 5, 26, 23, wood[1])

    # Bookcase side stiles & dark interior recess (x=4..27, y=24..44)
    fill_rect(img, 7, 24, 24, 42, darkwood[1])
    fill_rect(img, 7, 24, 24, 25, darkwood[0])
    fill_rect(img, 7, 35, 24, 36, darkwood[0])

    for y in range(24, 44):
        # Left oak stile (lit from top-left)
        px(img, 4, y, wood[0])
        px(img, 5, y, cedar[5] if y < 31 else wood[5])
        px(img, 6, y, wood[2] if y in (24, 35) else wood[3])
        # Right oak stile (shaded right side)
        px(img, 25, y, wood[2] if y in (24, 35) else wood[3])
        px(img, 26, y, wood[2] if y < 34 else wood[1])
        px(img, 27, y, wood[0])

    # Middle shelf board (y=33..34, showing 3/4 front-top lip)
    for x in range(6, 26):
        px(img, x, 33, cedar[5] if x < 13 else (wood[5] if x < 20 else wood[4]))
        px(img, x, 34, wood[2] if x < 17 else wood[1])

    # Bottom shelf & carved bracket base (y=43..45)
    px(img, 4, 43, wood[0])
    px(img, 27, 43, wood[0])
    for x in range(5, 27):
        px(img, x, 43, cedar[5] if x < 13 else (wood[4] if x < 21 else wood[3]))
    px(img, 4, 44, wood[0])
    px(img, 27, 44, wood[0])
    for x in range(5, 8):
        px(img, x, 44, wood[3])
    px(img, 8, 44, wood[0])
    hline(img, 9, 22, 44, wood[0])
    px(img, 23, 44, wood[0])
    for x in range(24, 27):
        px(img, x, 44, wood[1])
    hline(img, 4, 8, 45, wood[0])
    hline(img, 23, 27, 45, wood[0])

    # Small central oak mount/saddle on top back for scissor pivot
    fill_rect(img, 13, 16, 18, 19, wood[3])
    hline(img, 13, 18, 15, wood[0])
    hline(img, 14, 17, 16, cedar[5])
    vline(img, 13, 16, 18, wood[0])
    vline(img, 18, 16, 18, wood[0])

    # 3. Two shelves of broad blue and ochre books (x=7..24)
    # Upper shelf (y_bot=32): 4+5+4+5 = 18px
    draw_book_34(img, 7, 4, 25, 32, "blue")
    draw_book_34(img, 11, 5, 24, 32, "ochre")
    draw_book_34(img, 16, 4, 25, 32, "navy")
    draw_book_34(img, 20, 5, 24, 32, "amber")

    # Lower shelf (y_bot=42): 5+4+5+4 = 18px
    draw_book_34(img, 7, 5, 35, 42, "ochre")
    draw_book_34(img, 12, 4, 36, 42, "blue")
    draw_book_34(img, 16, 5, 35, 42, "navy")
    draw_book_34(img, 21, 4, 36, 42, "amber")

    # 4. Crossed steel blades framing the two shelves of books
    # Subtle drop shadow where blades pass over bookcase frame
    for y in range(18, 41):
        t = (y - 16.5) / 24.5
        xl = int(round(15.5 - t * 13.0))
        xr = int(round(15.5 + t * 13.0))
        if 18 <= y <= 23:
            px(img, xl + 2, y + 1, wood[2])
            px(img, xr + 2, y + 1, wood[2])
        elif 24 <= y <= 40:
            if 4 <= xl + 2 <= 6:
                px(img, xl + 2, y + 1, wood[1])
            if 25 <= xr + 1 <= 26:
                px(img, xr + 1, y + 1, wood[1])

    def draw_blade(x_start, y_start, x_end, y_end, over_side):
        steps = 80
        pts = {}
        for i in range(steps + 1):
            t = i / steps
            cx = x_start + (x_end - x_start) * t
            cy = y_start + (y_end - y_start) * t
            # Taper smoothly toward blade tip at y=41
            if cy <= 17.0:
                hw = 1.45
            else:
                tf = min(1.0, (cy - 17.0) / 24.5)
                hw = 1.65 * (1.0 - 0.72 * (tf ** 1.35))
            iy = int(round(cy))
            x_min = int(math.floor(cx - hw))
            x_max = int(math.ceil(cx + hw))
            for ix in range(x_min, x_max + 1):
                if abs(ix - cx) <= hw + 0.15:
                    pts[(ix, iy)] = (cx, hw)

        for (ix, iy), (cx, hw) in pts.items():
            is_edge = False
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                if (ix + dx, iy + dy) not in pts:
                    is_edge = True
                    break
            rel = ix - cx
            if iy >= 40 and hw < 0.7:
                col = steel[0] if iy == 41 else steel[5]
            elif is_edge:
                # Inner cutting edge gleams bright steel on inner-top side, outer back is steel[0]
                if over_side == "left" and rel > 0.25 and (ix + 1, iy) not in pts and iy < 39:
                    col = steel[1]
                else:
                    col = steel[0]
            else:
                if over_side == "left":
                    col = steel[6] if rel < 0.0 else steel[4]
                else:
                    col = steel[5] if rel < 0.0 else steel[3]
            px(img, ix, iy, col)

        # Clean gleaming bevel line along the center of each blade
        for iy in range(13, 40):
            t = (iy - y_start) / (y_end - y_start)
            cx = int(round(x_start + (x_end - x_start) * t))
            col = steel[6] if over_side == "left" else steel[5]
            if (cx, iy) in pts:
                px(img, cx, iy, col)
            if iy < 34 and over_side == "left" and (cx - 1, iy) in pts:
                px(img, cx, iy, steel[4])
                px(img, cx - 1, iy, steel[6])

    # Blade from left handle -> crosses behind -> down-right framing right side
    draw_blade(11.8, 12.0, 28.6, 41.0, "right")
    # Blade from right handle -> crosses in front -> down-left framing left side
    draw_blade(19.2, 12.0, 2.4, 41.0, "left")

    # Brass pivot bolt at crossing (x=14..17, y=15..18)
    for dx in range(4):
        for dy in range(4):
            bx, by = 14 + dx, 15 + dy
            if dx in (0, 3) and dy in (0, 3):
                continue
            if dx in (0, 3) or dy in (0, 3):
                px(img, bx, by, yellow[0])
            else:
                px(img, bx, by, yellow[5] if (dx == 1 and dy == 1) else (yellow[4] if dx + dy <= 3 else orange[2]))

    # 5. Two oversized oak scissor handles forming open loops above the bookcase (y=1..15)
    cos_a = math.cos(math.radians(38.0))
    sin_a = math.sin(math.radians(38.0))

    def build_handle_loop(side):
        top_set = set()
        for y in range(1, 15):
            for x in range(1, 31):
                if side == "left":
                    if x > 14:
                        continue
                    lx = x - 7.3
                else:
                    if x < 17:
                        continue
                    lx = (31 - x) - 7.3
                ly = y - 6.3
                u = lx * cos_a + ly * sin_a
                v = -lx * sin_a + ly * cos_a

                d_out = (u / 5.9) ** 2 + (v / 4.5) ** 2
                d_in = ((u + 0.15) / 3.15) ** 2 + (v / 2.25) ** 2

                # Thick shank boss connecting oak handle to blade tang
                d_shank = ((lx - 4.3) / 2.1) ** 2 + ((ly - 5.0) / 2.1) ** 2

                if (d_out <= 1.0 or d_shank <= 1.0) and d_in >= 1.0:
                    top_set.add((x, y))

        # Extrude 2px downward for 3/4 top-down depth (1px inside top arch of hole to keep open hole crisp)
        front_set = set()
        for (x, y) in list(top_set):
            for edy in (1, 2):
                ny = y + edy
                if (x, ny) not in top_set and ny <= 15:
                    # Keep inner hole wide open
                    lx = (x - 7.3) if side == "left" else ((31 - x) - 7.3)
                    ly = ny - 6.3
                    u = lx * cos_a + ly * sin_a
                    v = -lx * sin_a + ly * cos_a
                    d_in_ny = ((u + 0.15) / 2.65) ** 2 + ((v - 0.35) / 1.85) ** 2
                    if edy == 2 and d_in_ny < 1.0:
                        continue
                    front_set.add((x, ny))

        solid = top_set | front_set
        for (x, y) in solid:
            is_border = False
            for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                if (x + dx, y + dy) not in solid:
                    is_border = True
                    break
            if is_border:
                px(img, x, y, wood[0])
            elif (x, y) in top_set:
                # Lit from top-left across both handles
                local_x = (x - 2) if side == "left" else (x - 18)
                if y <= 4 and local_x <= 7:
                    col = cedar[6]
                elif local_x <= 5:
                    col = cedar[5]
                elif local_x <= 9:
                    col = floorwood[5] if y <= 7 else cedar[4]
                else:
                    col = cedar[4] if side == "left" else wood[5]
                px(img, x, y, col)
            else:
                # 3/4 vertical front thickness of oak loop
                local_x = (x - 2) if side == "left" else (x - 18)
                col = wood[4] if local_x <= 5 else (wood[3] if local_x <= 9 else wood[2])
                px(img, x, y, col)

        # Add oak ferrule collar at handle-to-blade junction
        fx0, fx1 = (10, 13) if side == "left" else (18, 21)
        hline(img, fx0, fx1, 13, wood[0])
        hline(img, fx0 + 1, fx1 - 1, 12, floorwood[4] if side == "left" else wood[4])

    build_handle_loop("left")
    build_handle_loop("right")

    return img


def draw_bookbinder_cloth_basket():
    # 32x32 px: A low square wicker basket holds three stiff folded lengths of book cloth
    # that fan above the rim, with the foremost green fold spilling over the front.
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    straw = PAL["straw"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    red = PAL["red"]
    brick = PAL["brick"]
    blue = PAL["blue"]
    tile = PAL["tile"]
    green = PAL["green"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft contact shadow under square wicker basket
    hline(img, 4, 28, 28, ink[0])
    px(img, 29, 28, asphalt[0])
    hline(img, 4, 29, 29, asphalt[0])
    hline(img, 6, 27, 29, ink[0])
    hline(img, 6, 27, 30, asphalt[0])

    # 2. Basket back rim & 3/4 open top plane interior (y=10..18, x=2..29)
    hline(img, 6, 25, 10, straw[0])
    for x in range(5, 27):
        px(img, x, 11, straw[0] if x in (5, 26) else (straw[5] if x < 16 else straw[4]))
        px(img, x, 12, straw[0] if x in (5, 26) else cedar[3])

    # Dark recessed interior of the square basket
    for y in range(12, 18):
        xl = 5 - (y - 12) // 2
        xr = 26 + (y - 12) // 2
        hline(img, xl, xr, y, darkwood[0] if y <= 14 else wood[0])

    # Left and right braided side rims in 3/4 perspective (y=11..18)
    for y in range(11, 18):
        shift = (y - 11) // 2
        lx = 4 - shift
        rx = 25 + shift
        # Left rim (3px wide + outlines, lit from top-left)
        px(img, lx, y, straw[0])
        px(img, lx + 1, y, straw[5] if y % 2 == 0 else straw[4])
        px(img, lx + 2, y, cedar[4] if y % 2 == 0 else straw[5])
        px(img, lx + 3, y, straw[1])
        # Right rim (shaded slightly)
        px(img, rx - 1, y, straw[1])
        px(img, rx, y, straw[4] if y % 2 == 0 else cedar[3])
        px(img, rx + 1, y, straw[3] if y % 2 == 0 else straw[2])
        px(img, rx + 2, y, straw[0])

    # 3. Back-left stiff folded length of crimson book cloth (fanning up-left, y=2..17, x=4..15)
    for y in range(2, 18):
        lean = (10 - y) // 4
        x0 = 5 - max(0, lean)
        x1 = 15 - max(0, (8 - y) // 5)
        y_top_col = 2 if x0 <= 9 else 3
        for x in range(x0, x1 + 1):
            top_edge = 2 + (x - x0) // 4
            if y < top_edge:
                continue
            if y == top_edge or x == x0 or x == x1:
                px(img, x, y, red[0])
            elif y <= top_edge + 2:
                # 3/4 top folded crease plane
                if y == top_edge + 1:
                    px(img, x, y, red[5] if x < x1 - 2 else red[4])
                else:
                    px(img, x, y, red[1] if (x0 + 2 <= x <= x1 - 2 and y == top_edge + 2 and x == x0 + 2) else red[4])
            else:
                # Left edge shows stiff folded double-ply layers
                if x == x0 + 1:
                    px(img, x, y, red[4])
                elif x == x0 + 2 and y <= 15:
                    px(img, x, y, red[1])  # inner fold slot between plies
                elif x == x0 + 3:
                    px(img, x, y, red[4] if y < 11 else red[3])
                else:
                    # Stiff buckram weave texture
                    if y >= 13:
                        col = red[2]
                    elif (x + y) % 4 == 0 and y < 11:
                        col = brick[5]
                    else:
                        col = red[3]
                    px(img, x, y, col)

    # 4. Back-right stiff folded length of sapphire-blue book cloth (fanning up-right, y=1..17, x=15..27)
    for y in range(1, 18):
        shift = max(0, (12 - y) // 4)
        x0 = 15 + shift // 2
        x1 = 26 + (1 if y <= 9 else 0)
        for x in range(x0, x1 + 1):
            top_edge = 3 - (x - x0) // 4
            if top_edge < 1:
                top_edge = 1
            if y < top_edge:
                continue
            if y == top_edge or x == x0 or x == x1:
                px(img, x, y, blue[0])
            elif y <= top_edge + 2:
                # 3/4 top folded plane
                px(img, x, y, blue[5] if y == top_edge + 1 else blue[4])
            else:
                # Right edge shows folded multi-ply thickness
                if x == x1 - 1:
                    px(img, x, y, blue[2])
                elif x == x1 - 2 and y <= 15:
                    px(img, x, y, blue[0])  # dark fold slot
                elif x == x1 - 3:
                    px(img, x, y, blue[3])
                else:
                    if y >= 13:
                        col = blue[2]
                    elif x <= x0 + 2 and y < 11:
                        col = blue[4]
                    elif (x + y) % 4 == 1 and y < 12:
                        col = tile[4]
                    else:
                        col = blue[3]
                    px(img, x, y, col)

    # 5. Low square wicker basket front face & front braided rim (y=17..28, x=2..29)
    # Woven body (y=19..28)
    for y in range(19, 29):
        taper = 1 if y >= 25 else 0
        x0 = 3 + taper
        x1 = 28 - taper
        if y == 28:
            hline(img, x0 + 1, x1 - 1, y, straw[0])
            continue
        px(img, x0, y, straw[0])
        px(img, x1, y, straw[0])
        band = (y - 19) // 2
        offset = (band % 2) * 2
        for x in range(x0 + 1, x1):
            if y == 19:
                px(img, x, y, cedar[1] if x < 20 else wood[1])
                continue
            cell = (x + offset) % 4
            on_right = x >= 21
            on_bot = y >= 26
            if cell == 0:
                # Vertical wicker stake
                col = cedar[1] if (on_right or on_bot) else cedar[2]
            elif cell == 1:
                col = straw[3] if not (on_right or on_bot) else straw[2]
            elif cell == 2:
                col = straw[4] if (x < 14 and not on_bot) else (straw[3] if not on_right else straw[2])
            else:
                col = cedar[3] if not (on_right or on_bot) else straw[1]
            px(img, x, y, col)

    # Front thick braided rim (y=17..18, x=2..29)
    for y in (17, 18):
        px(img, 2, y, straw[0])
        px(img, 29, y, straw[0])
        for x in range(3, 29):
            twist = (x + y) % 3
            if y == 17:
                if x < 20:
                    col = straw[5] if twist != 0 else straw[4]
                else:
                    col = straw[4] if twist != 0 else cedar[3]
            else:
                if x < 20:
                    col = straw[4] if twist == 1 else (cedar[3] if twist == 0 else straw[3])
                else:
                    col = straw[2] if twist != 1 else straw[3]
            px(img, x, y, col)

    # 6. Foremost green folded book cloth: fans above rim (y=6..16) AND spills over front (y=15..25)
    # Upper standing green fold inside basket (y=6..15, x=9..21)
    for y in range(6, 16):
        x0, x1 = 9, 21
        for x in range(x0, x1 + 1):
            top_edge = 6 + (x - x0) // 7
            if y < top_edge:
                continue
            if y == top_edge or x == x0 or x == x1:
                px(img, x, y, green[0])
            elif y <= top_edge + 2:
                px(img, x, y, green[5] if (y == top_edge + 1 and x < 18) else green[4])
            else:
                if x == x1 - 1:
                    px(img, x, y, green[2])
                elif x == x1 - 2 and y <= 14:
                    px(img, x, y, green[1])
                elif y >= 14:
                    px(img, x, y, green[2])
                elif (x + y) % 4 == 0:
                    px(img, x, y, green[4])
                else:
                    px(img, x, y, green[3])

    # Cast shadow of spilling green cloth onto front wicker basket
    vline(img, 21, 18, 25, straw[0])
    vline(img, 20, 25, 26, straw[0])
    hline(img, 9, 20, 26, straw[0])
    hline(img, 10, 19, 25, wood[0])

    # Foremost green fold bending horizontally over the rim (y=15..17) and hanging down front (y=18..25)
    for y in range(15, 26):
        x0 = 8 if y >= 16 else 9
        x1 = 20
        if y == 25:
            hline(img, x0 + 1, x1 - 1, y, green[0])
            continue
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or (y == 15 and x in (x0, x1)):
                px(img, x, y, green[0])
            elif y == 15:
                # Subtle crease line where front flap peels forward from upright fold
                px(img, x, y, green[1] if x > 11 else green[4])
            elif y in (16, 17):
                # Bright upward-facing 3/4 bend resting over the basket rim
                if x == x1 - 1:
                    px(img, x, y, green[3])
                else:
                    px(img, x, y, green[5] if (y == 16 or x < 15) else green[4])
            else:
                # Stiff hanging front flap with visible double-fold thickness on right edge
                if x == x1 - 1:
                    px(img, x, y, green[2])
                elif x == x1 - 2 and y <= 23:
                    px(img, x, y, green[0])  # folded ply edge
                elif x == x0 + 1:
                    px(img, x, y, green[4] if y < 23 else green[3])
                elif y == 18:
                    px(img, x, y, green[4] if x < 16 else green[3])
                elif y >= 23:
                    px(img, x, y, green[2])
                else:
                    px(img, x, y, green[4] if (x + y) % 5 == 0 and x < 16 else green[3])

    return img


def draw_accordion_river_atlas():
    # 48x32 px: A long cream atlas stands on its folded lower edges in a pronounced zigzag,
    # with a broad blue river crossing each panel between two thick green end covers.
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    cream = PAL["cream"]
    white = PAL["white"]
    green = PAL["green"]
    blue = PAL["blue"]
    yellow = PAL["yellow"]
    red = PAL["red"]
    moss = PAL["moss"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]
    asphalt = PAL["asphalt"]

    # Pronounced 3/4 top-down zigzag offset dy(x) across x=1..46 (0=back peak, 7=front peak)
    dy_map = {}
    dy_map[1] = 1
    for x in range(2, 9):
        dy_map[x] = x - 1          # 1..7 (Left thick green cover, facing front-left)
    for x in range(9, 17):
        dy_map[x] = max(0, 15 - x) # 6..0 (Panel 1, shaded right-facing)
    for x in range(17, 25):
        dy_map[x] = min(7, x - 16) # 1..7 (Panel 2, lit left-facing)
    for x in range(25, 33):
        dy_map[x] = max(0, 31 - x) # 6..0 (Panel 3, shaded right-facing)
    for x in range(33, 41):
        dy_map[x] = min(7, x - 32) # 1..7 (Panel 4, lit left-facing)
    for x in range(41, 47):
        dy_map[x] = max(1, 47 - x) # 6..1 (Right thick green cover, facing front-right)

    # 1. Soft contact shadow following the standing zigzag lower edges
    for x in range(2, 47):
        d = dy_map[x]
        is_cover = (x <= 8) or (x >= 40)
        y_bot = (22 + d) if is_cover else (21 + d)
        px(img, x, y_bot + 1, ink[0])
        if y_bot + 2 < 31:
            px(img, min(46, x + 1), y_bot + 2, pavement[0] if not is_cover else asphalt[0])
        # Deeper shadow pocket under the recessed V-valleys
        if 12 <= x <= 19 or 28 <= x <= 35:
            px(img, x, y_bot + 2, ink[0])
            if y_bot + 3 < 31:
                px(img, x, y_bot + 3, pavement[0])

    # 2. Left Thick Green End Cover (x=1..8, 3px thick 3/4 top board + 2px fore-edge + lit outer face)
    vline(img, 1, 2, 22, green[0])
    for x in range(2, 9):
        d = dy_map[x]
        y_top_out = 1 + d
        y_bot_out = 22 + d
        px(img, x, y_top_out, green[0])
        # 3px thick 3/4 top plane of hardcover board
        px(img, x, y_top_out + 1, green[5])
        px(img, x, y_top_out + 2, green[5] if x <= 5 else green[4])
        px(img, x, y_top_out + 3, green[4])
        # Front/outer face of left green cover (y = 5+d .. 21+d)
        for y in range(y_top_out + 4, y_bot_out):
            y_rel = y - (y_top_out + 4)
            if x == 2:
                # 2px thick left board fore-edge
                col = green[4] if y_rel < 10 else green[3]
            elif x == 8:
                # Protruding front hinge thickness of the cover board
                col = green[1] if y_rel in (0, 16) else green[2]
            else:
                # Gold-stamped atlas border/motif on outer green cover
                if x in (4, 6) and 3 <= y_rel <= 12:
                    col = yellow[4] if x == 4 else yellow[3]
                elif x == 5 and y_rel in (3, 7, 8, 12):
                    col = yellow[4]
                else:
                    col = green[3] if y_rel < 10 else green[2]
            px(img, x, y, col)
        px(img, x, y_bot_out, green[0])

    # 3. Four Cream Zigzag Map Panels with Broad Blue River Crossing Each Panel (x=9..39)
    for x in range(9, 40):
        d = dy_map[x]
        lit = (17 <= x <= 24) or (33 <= x <= 39)
        is_valley = x in (15, 16, 31, 32)
        is_ridge = (x == 24)

        y_top_out = 3 + d
        y_bot_out = 21 + d

        # Top outline & 2px thick 3/4 top edge of stiff folded cream atlas card
        px(img, x, y_top_out, cream[0])
        if is_ridge:
            px(img, x, y_top_out + 1, white[6])
            px(img, x, y_top_out + 2, cream[6])
        elif lit:
            px(img, x, y_top_out + 1, cream[6])
            px(img, x, y_top_out + 2, cream[5])
        else:
            px(img, x, y_top_out + 1, cream[5] if not is_valley else cream[4])
            px(img, x, y_top_out + 2, cream[4] if not is_valley else cream[3])

        # Broad blue river position (4-5px tall continuously across all 4 panels)
        r_mid = 7.2 + 1.35 * math.sin((x - 9) * 0.27)
        r_top = int(round(r_mid - 2.0))
        r_bot = r_top + 4  # 5px broad river channel (r_top .. r_bot inclusive)

        for y_rel in range(0, 15):
            y = y_top_out + 3 + y_rel

            if r_top <= y_rel <= r_bot:
                # Broad blue river crossing each panel
                r_pos = y_rel - r_top  # 0..4
                if is_ridge:
                    col = blue[4] if r_pos in (0, 4) else blue[5]
                elif x in (16, 32):
                    col = blue[1] if r_pos in (0, 4) else blue[2]
                elif lit:
                    if r_pos == 0:
                        col = blue[2]
                    elif r_pos == 4:
                        col = blue[3]
                    elif r_pos == 2:
                        col = blue[5]
                    else:
                        col = blue[4]
                else:
                    if r_pos == 0:
                        col = blue[1]
                    elif r_pos == 4:
                        col = blue[2]
                    elif r_pos == 2 and x % 2 == 0:
                        col = blue[4]
                    else:
                        col = blue[3]
            else:
                # Cream atlas map surface + neatlines & subtle cartographic features
                if is_ridge:
                    col = white[6] if y_rel < 9 else cream[6]
                elif x in (16, 32):
                    col = cream[2]
                elif x in (9, 25):
                    col = cream[3]
                elif y_rel in (1, 13):
                    # Cartographic neatline border along top & bottom of map panels
                    col = cream[3] if lit else cream[2]
                else:
                    if lit:
                        col = cream[6] if y_rel < 7 else cream[5]
                    else:
                        col = cream[4] if y_rel < 8 else cream[3]

                # Small map terrain hills & route landmarks around the river
                if not is_ridge and x not in (16, 32):
                    if (x in (11, 12) and y_rel == 3) or (x in (20, 21) and y_rel == 11):
                        col = moss[4] if lit else moss[3]
                    elif (x in (27, 28) and y_rel == 11) or (x in (35, 36) and y_rel == 3):
                        col = moss[4] if lit else moss[3]
                    elif (x == 19 and y_rel == r_top - 2) or (x == 37 and y_rel == r_bot + 2):
                        col = red[3]

            px(img, x, y, col)

        # Tiny cartographic ochre bridge tick on Panel 2
        if x == 21:
            px(img, x, y_top_out + 3 + r_top, yellow[3])
            px(img, x, y_top_out + 3 + r_bot, yellow[3])

        px(img, x, y_bot_out, cream[0])

    # 4. Right Thick Green End Cover (x=40..46, thick front-facing board edge + shaded outer cover)
    for x in range(40, 46):
        d = dy_map[x]
        y_top_out = 1 + d
        y_bot_out = 22 + d
        px(img, x, y_top_out, green[0])
        # 3px thick 3/4 top board plane catching top-left light
        px(img, x, y_top_out + 1, green[5] if x <= 42 else green[4])
        px(img, x, y_top_out + 2, green[4])
        px(img, x, y_top_out + 3, green[4] if x <= 41 else green[3])

        for y in range(y_top_out + 4, y_bot_out):
            y_rel = y - (y_top_out + 4)
            if x == 40:
                # Lit front-left facing 2px board thickness edge of right hardcover
                col = green[4] if y_rel < 10 else green[3]
            elif x == 41:
                col = green[3] if y_rel < 10 else green[2]
            else:
                # Shaded right-facing outer green cover board
                if x in (43, 44) and y_rel in (4, 11):
                    col = yellow[2]
                else:
                    col = green[2] if y_rel < 9 else green[1]
            px(img, x, y, col)
        px(img, x, y_bot_out, green[0])

    vline(img, 46, 2, 22, green[0])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % img.width
            y = idx // img.width
            raise ValueError(
                f"{sprite_id}: RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y}) not in locked palette"
            )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-open-scissor-shelf", (32, 48), draw_open_scissor_shelf()),
        ("fa-bookbinder-cloth-basket", (32, 32), draw_bookbinder_cloth_basket()),
        ("fa-accordion-river-atlas", (48, 32), draw_accordion_river_atlas()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()