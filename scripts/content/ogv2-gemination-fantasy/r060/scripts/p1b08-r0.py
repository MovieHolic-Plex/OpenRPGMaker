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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PALETTE = {
    name: [(*hex_to_rgb(c), 255) for c in shades]
    for name, shades in PALETTE_HEX.items()
}
ALLOWED_RGB = {hex_to_rgb(c) for shades in PALETTE_HEX.values() for c in shades}


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return PALETTE[ramp][idx]


def pset(img: Image.Image, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def draw_line(
    img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    rgba: tuple[int, int, int, int],
) -> None:
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        pset(img, x0, y0, rgba)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def draw_unspilling_water_jug() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    def in_puddle(x: int, y: int) -> bool:
        e1 = ((x - 17.5) / 11.8) ** 2 + ((y - 26.2) / 3.4) ** 2 <= 1.0
        e2 = ((x - 7.0) / 4.3) ** 2 + ((y - 27.2) / 1.9) ** 2 <= 1.0
        e3 = ((x - 25.8) / 3.8) ** 2 + ((y - 25.3) / 1.8) ** 2 <= 1.0
        return e1 or e2 or e3

    # 1. Soft opaque contact shadow under the puddle
    for y in range(22, 31):
        for x in range(2, 31):
            if not in_puddle(x, y):
                if in_puddle(x, y - 1) or in_puddle(x - 1, y - 1):
                    tone = C("ink", 0) if in_puddle(x, y - 1) else C("pavement", 0)
                    pset(img, x, y, tone)

    # 2. Puddle on the floor (3/4 top-down ellipse with organic lobes & ripples)
    for y in range(22, 31):
        for x in range(2, 31):
            if not in_puddle(x, y):
                continue
            is_border = not (
                in_puddle(x - 1, y)
                and in_puddle(x + 1, y)
                and in_puddle(x, y - 1)
                and in_puddle(x, y + 1)
            )
            if is_border:
                pset(img, x, y, C("glass", 0))
                continue

            # Interior water plane shading
            if (x - 17.5) + (y - 26.0) * 1.8 < 1.5:
                col = C("glass", 3)
            else:
                col = C("glass", 2)

            if ((x - 17.0) / 9.2) ** 2 + ((y - 26.0) / 2.3) ** 2 <= 1.0:
                col = C("glass", 4)

            d_rip = math.sqrt(((x - 17.5) / 1.0) ** 2 + ((y - 25.8) / 0.32) ** 2)
            if 7.1 <= d_rip <= 8.3 and (x + y) % 3 != 0:
                col = C("glass", 5)
            elif 4.4 <= d_rip <= 5.6:
                col = C("glass", 6)
            pset(img, x, y, col)

    # Specular puddle highlights
    for sx, sy in [(6, 27), (7, 27), (25, 25), (12, 26), (22, 26), (16, 28), (18, 28)]:
        pset(img, sx, sy, C("white", 6))

    # 3. Thick clear column of water planted in the puddle (x=13..21, y=17..26)
    for y in range(17, 27):
        xl, xr = (12, 22) if y >= 25 else (13, 21)
        for x in range(xl, xr + 1):
            if (x == xl or x == xr) and y <= 24:
                pset(img, x, y, C("glass", 0))
            elif (x == xl or x == xr) and y == 25:
                pset(img, x, y, C("glass", 2))
            else:
                if x <= 14:
                    col = C("glass", 5)
                elif x == 15:
                    col = C("white", 6) if y in (19, 20, 21, 23, 24) else C("glass", 6)
                elif x == 16:
                    col = C("glass", 6) if y in (20, 21, 24) else C("glass", 4)
                elif x == 17:
                    col = C("glass", 5) if y in (19, 22, 23, 25) else C("glass", 4)
                elif x == 18:
                    col = C("glass", 5) if y in (21, 22, 25) else C("glass", 3)
                elif x == 19:
                    col = C("glass", 2)
                else:
                    col = C("glass", 4) if 20 <= y <= 24 else C("glass", 3)
                pset(img, x, y, col)

    # Frothy meniscus where the water column meets the puddle
    for x in range(13, 22):
        pset(img, x, 26, C("glass", 6) if x % 2 == 0 else C("white", 6))
    for fx, fy in [(13, 25), (15, 26), (17, 26), (19, 26), (21, 25)]:
        pset(img, fx, fy, C("white", 6))

    # 4. White loop handle projecting to the left (x=3..12, y=5..15)
    def in_handle(x: int, y: int) -> bool:
        if x > 12 or x < 3 or y < 5 or y > 15:
            return False
        outer = ((x - 8.4) / 5.5) ** 2 + ((y - 10.2) / 5.1) ** 2 <= 1.0
        hole = ((x - 8.6) / 2.2) ** 2 + ((y - 10.2) / 2.5) ** 2 <= 1.0
        return outer and not hole

    for y in range(5, 16):
        for x in range(3, 13):
            if not in_handle(x, y):
                continue
            is_border = not (
                in_handle(x - 1, y)
                and in_handle(x + 1, y)
                and in_handle(x, y - 1)
                and in_handle(x, y + 1)
            )
            if is_border and x < 11:
                pset(img, x, y, C("white", 0))
            else:
                if y <= 7:
                    col = C("white", 6) if y == 6 else C("white", 5)
                elif y >= 13:
                    col = C("white", 2) if y == 13 else C("white", 1)
                else:
                    col = C("white", 6) if x <= 4 else C("white", 4)
                pset(img, x, y, col)

    # Ensure crisp highlight along top/left arch of handle inside outline
    for hx, hy in [(6, 6), (7, 6), (8, 6), (9, 6), (5, 7), (4, 8), (4, 9), (4, 10), (4, 11)]:
        pset(img, hx, hy, C("white", 6))
    for hx, hy in [(5, 8), (5, 9), (5, 10), (5, 11), (5, 12), (6, 13), (7, 14), (8, 14), (9, 14)]:
        pset(img, hx, hy, C("white", 3))

    # 5. Upside-down blue pitcher with flat heel uppermost (y=1..19)
    pitcher_spans: dict[int, tuple[int, int]] = {
        1: (14, 21),
        2: (12, 23),
        3: (12, 23),
        4: (12, 23),
        5: (12, 23),
        6: (11, 24),
        7: (10, 25),
        8: (10, 25),
        9: (10, 25),
        10: (10, 25),
        11: (10, 25),
        12: (11, 24),
        13: (12, 23),
        14: (13, 22),
        15: (13, 22),
        16: (12, 24),
        17: (12, 25),
        18: (13, 24),
        19: (20, 23),  # Inverted pouring spout lip dipping down on the right
    }

    def in_pitcher(x: int, y: int) -> bool:
        if y not in pitcher_spans:
            return False
        xl, xr = pitcher_spans[y]
        return xl <= x <= xr

    for y, (xl, xr) in pitcher_spans.items():
        for x in range(xl, xr + 1):
            is_border = not (
                in_pitcher(x - 1, y)
                and in_pitcher(x + 1, y)
                and in_pitcher(x, y - 1)
                and in_pitcher(x, y + 1)
            )
            if is_border:
                pset(img, x, y, C("blue", 0))
                continue

            # Top plane: flat heel of the upside-down pitcher (y=2..4)
            if y <= 4:
                if y == 2:
                    col = C("blue", 5) if x <= 18 else C("blue", 4)
                elif y == 3:
                    if x in (13, 14):
                        col = C("blue", 5)
                    elif x in (21, 22):
                        col = C("blue", 3)
                    else:
                        # Recessed flat inner heel disc
                        col = C("blue", 2) if x <= 17 else C("blue", 3)
                else:  # y == 4: front raised ceramic heel foot-ring
                    if x <= 18:
                        col = C("blue", 5)
                    elif x <= 20:
                        col = C("blue", 4)
                    else:
                        col = C("blue", 3)
                pset(img, x, y, col)
                continue

            # Step right under the flat heel ring
            if y == 5:
                col = C("blue", 3) if x <= 15 else (C("blue", 2) if x <= 19 else C("blue", 1))
                pset(img, x, y, col)
                continue

            # Main spherical/cylindrical belly, inverted neck, and flared spout
            nx = (x - 17.5) / 7.5
            if nx < -0.55:
                col = C("blue", 3)
            elif nx < -0.10:
                col = C("blue", 4)
            elif nx < 0.30:
                col = C("blue", 3)
            elif nx < 0.68:
                col = C("blue", 2)
            else:
                col = C("blue", 2) if 15 <= y <= 17 else C("blue", 1)

            # Curved 3/4 ceramic glaze band around widest belly
            y_band = int(round(9.4 + 1.3 * math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx)))))
            if y in (y_band, y_band + 1):
                if nx < -0.15:
                    col = C("white", 5) if y == y_band else C("blue", 5)
                elif nx < 0.30:
                    col = C("blue", 5)
                elif nx < 0.68:
                    col = C("blue", 3)
                else:
                    col = C("blue", 2)

            # Flared inverted collar & right spout highlight
            if y == 17 and x <= 18:
                col = C("blue", 4) if x <= 15 else C("blue", 3)
            if y in (17, 18) and x >= 21:
                col = C("blue", 3) if x == 21 else C("blue", 2)

            pset(img, x, y, col)

    # Specular ceramic glints on top-left heel ring and upper-left belly
    for gx, gy in [(14, 2), (15, 2), (13, 3), (13, 7), (14, 7), (13, 8)]:
        pset(img, gx, gy, C("white", 5))
    for gx, gy in [(14, 8), (15, 8), (13, 9), (14, 9)]:
        pset(img, gx, gy, C("blue", 5))

    return img


def draw_book_wing_butterfly_stand() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # Violet material ramp built strictly from palette shades (dark to light)
    v_out = C("ink", 0)       # #1a1226
    v_dark = C("ink", 1)      # #2b203f
    v_plum = C("rooftile", 1) # #562945
    v_mid = C("ink", 2)       # #3d2f52
    v_soft = C("concrete", 1) # #544c68
    v_lit = C("white", 0)     # #6e6a84
    v_hi = C("white", 1)      # #9490a4

    # 1. Ground contact shadow under low desk & four feet
    for y in range(23, 31):
        for x in range(4, 44):
            in_main_sh = ((x - 23.5) / 13.5) ** 2 + ((y - 28.2) / 2.0) ** 2 <= 1.0
            in_bl_sh = ((x - 7.0) / 3.4) ** 2 + ((y - 24.4) / 1.3) ** 2 <= 1.0
            in_br_sh = ((x - 40.0) / 3.4) ** 2 + ((y - 24.4) / 1.3) ** 2 <= 1.0
            in_fl_sh = ((x - 15.0) / 3.5) ** 2 + ((y - 29.0) / 1.3) ** 2 <= 1.0
            in_fr_sh = ((x - 32.0) / 3.5) ** 2 + ((y - 29.0) / 1.3) ** 2 <= 1.0
            if in_main_sh or in_bl_sh or in_br_sh or in_fl_sh or in_fr_sh:
                core = (
                    ((x - 23.5) / 11.0) ** 2 + ((y - 28.2) / 1.3) ** 2 <= 1.0
                    or in_bl_sh
                    or in_br_sh
                    or in_fl_sh
                    or in_fr_sh
                )
                pset(img, x, y, C("ink", 0) if core else C("pavement", 0))

    # 2. Four short brass feet (2 outer/rear under lifted wings, 2 inner/front)
    def draw_brass_foot(cx_f: int, y_top_f: int, flare: int) -> None:
        # 6px tall turned brass claw/scroll foot
        rows = [
            (0, -2, 2),
            (1, -2, 2),
            (2, -1, 1),
            (3, -1 + (0 if flare > 0 else -1), 1 + (1 if flare > 0 else 0)),
            (4, -2 + flare, 2 + flare),
            (5, -2 + flare, 2 + flare),
        ]
        foot_pixels: set[tuple[int, int]] = set()
        for dy, dx0, dx1 in rows:
            for dx in range(dx0, dx1 + 1):
                foot_pixels.add((cx_f + dx, y_top_f + dy))

        for fx, fy in foot_pixels:
            ry = fy - y_top_f
            is_b = not (
                (fx - 1, fy) in foot_pixels
                and (fx + 1, fy) in foot_pixels
                and ((fx, fy - 1) in foot_pixels or ry == 0)
                and (fx, fy + 1) in foot_pixels
            )
            if is_b:
                pset(img, fx, fy, C("yellow", 0))
            else:
                rel_x = fx - (cx_f + (flare if ry >= 4 else 0))
                if rel_x <= -1:
                    col = C("yellow", 5) if ry in (1, 4) else C("yellow", 4)
                elif rel_x == 0:
                    col = C("yellow", 4) if ry in (1, 3, 4) else C("yellow", 3)
                else:
                    col = C("yellow", 2) if ry in (1, 4) else C("yellow", 1)
                pset(img, fx, fy, col)

    draw_brass_foot(7, 19, -1)   # Back-left brass foot
    draw_brass_foot(40, 19, 1)   # Back-right brass foot
    draw_brass_foot(15, 24, -1)  # Front-left brass foot
    draw_brass_foot(32, 24, 1)   # Front-right brass foot

    # 3. Butterfly-wing open book & curling page-block profile per column x
    def wing_bounds(x: int) -> tuple[int, int]:
        d = abs(x - 23.5)
        if d <= 1.0:
            return (7, 19)
        if d <= 8.5:
            return (6, 18)
        # Smooth upward wing curl from d=8.5 out to d=21.5
        t = (d - 8.5) / 13.0
        y_top = max(2, int(round(6.0 - 4.3 * (t ** 1.15))))
        y_front = int(round(18.0 - 10.5 * (t ** 1.25)))
        if d >= 21.0:
            y_top = 3
            y_front = 8
        return (y_top, y_front)

    # Outer hardcover border tips at x=1 and x=46
    for y in range(4, 14):
        for side_x, is_left in [(1, True), (46, False)]:
            if y in (4, 13):
                pset(img, side_x, y, v_out)
            else:
                pset(img, side_x, y, v_lit if is_left else v_dark)

    # Draw column-by-column across x=2..45: back cover rim, open pages, thick page blocks, front violet cover/desk apron
    for x in range(2, 46):
        d = abs(x - 23.5)
        is_left = x < 24
        y_top, y_front = wing_bounds(x)
        page_thick = 4 if d < 20.0 else 3
        cover_thick = 3

        # (a) Upper/rear violet hardcover rim peeking 2px above open pages
        pset(img, x, y_top - 2, v_out)
        if is_left:
            pset(img, x, y_top - 1, v_hi if d > 12.0 else v_lit)
        else:
            pset(img, x, y_top - 1, v_lit if d < 8.0 else v_soft)

        # (b) Top plane: open book writing surface with upward-curling outer wings
        for y in range(y_top, y_front + 1):
            if d < 1.0:
                # Central spine gutter
                col = C("cream", 1) if y % 2 == 0 else C("cream", 2)
            elif d < 2.2:
                col = C("cream", 3) if is_left else C("cream", 4)
            elif d < 4.0:
                col = C("cream", 5) if is_left else C("cream", 6)
            elif d <= 13.5:
                # Main writing desk page plane
                col = C("cream", 6) if is_left else C("cream", 5)
                if not is_left and y <= y_top + 3:
                    col = C("cream", 6)
            else:
                # Upward-curling outer page wing tips
                if is_left:
                    # Left wing curls up toward the right: trough shade then bright curled lip
                    if d < 16.5:
                        col = C("cream", 4)
                    elif d < 19.5:
                        col = C("cream", 5)
                    else:
                        col = C("white", 6) if y <= y_top + 2 else C("cream", 6)
                else:
                    # Right wing curls up facing top-left light: gleaming inner slope, shaded outer crest
                    if d < 18.5:
                        col = C("cream", 6)
                    elif d < 20.5:
                        col = C("cream", 5)
                    else:
                        col = C("cream", 3)

            # Front crisp edge ridge of the top page sheet
            if y == y_front and d >= 1.5:
                col = C("white", 6) if is_left else C("cream", 6)
            # Top page border outline against violet cover
            if y == y_top and d >= 1.5:
                col = C("cream", 3) if is_left else C("cream", 2)

            pset(img, x, y, col)

        # (c) Thick front page-block face (striated paper layers curling upward)
        for k in range(1, page_thick + 1):
            y = y_front + k
            if d < 1.0:
                # Central spine hollow between the two thick page blocks
                pset(img, x, y, v_dark if x == 24 else v_plum)
                continue
            if d < 2.0 or d >= 21.0 or k == page_thick:
                if k == page_thick:
                    pset(img, x, y, C("cream", 0))
                else:
                    pset(img, x, y, C("cream", 0))
                continue

            # Horizontal page striations
            if is_left:
                col = C("cream", 4) if k % 2 == 1 else C("cream", 3)
                if d > 16.5:
                    col = C("cream", 5) if k == 1 else C("cream", 3)
            else:
                col = C("cream", 3) if k % 2 == 1 else C("cream", 2)
                if d > 17.5:
                    col = C("cream", 2) if k == 1 else C("cream", 1)
            pset(img, x, y, col)

        # (d) Violet hardcover & low desk apron directly under the thick page blocks
        y_cov_start = y_front + page_thick + 1
        extra_spine = 2 if d < 2.8 else (1 if d < 4.5 else 0)
        total_cov = cover_thick + extra_spine
        for k in range(total_cov):
            y = y_cov_start + k
            if k == total_cov - 1 or d >= 21.0:
                pset(img, x, y, v_out)
            elif k == 0:
                pset(img, x, y, v_lit if is_left else v_soft)
            else:
                if d < 2.8:
                    pset(img, x, y, v_plum if is_left else v_dark)
                else:
                    pset(img, x, y, v_mid if is_left else v_dark)

    # 4. Rolled inward curl detail at the extreme wing tips (left x=3..6, right x=41..44)
    for cx_tip, cy_tip, col in [
        (3, 2, C("cream", 0)), (4, 2, C("cream", 0)), (5, 2, C("cream", 0)),
        (3, 3, C("white", 6)), (4, 3, C("white", 6)), (5, 3, C("cream", 6)),
        (4, 4, C("cream", 2)), (5, 4, C("cream", 2)),  # Overhang curl shadow
        (44, 2, C("cream", 0)), (43, 2, C("cream", 0)), (42, 2, C("cream", 0)),
        (44, 3, C("cream", 5)), (43, 3, C("cream", 6)), (42, 3, C("cream", 6)),
        (43, 4, C("cream", 2)), (42, 4, C("cream", 2)),
    ]:
        pset(img, cx_tip, cy_tip, col)

    # 5. Writing lines, illuminated violet initial, brass spine bands, and bookmark ribbon
    for x in range(10, 21):
        yt, _ = wing_bounds(x)
        for off in (3, 6, 9):
            if (x + off) % 4 != 0:
                pset(img, x, yt + off, C("cream", 2) if off == 3 else C("cream", 3))
    for x in range(27, 38):
        yt, _ = wing_bounds(x)
        for off in (3, 6, 9):
            if (x + off) % 4 != 1:
                pset(img, x, yt + off, C("cream", 2) if off == 3 else C("cream", 3))

    # Tiny violet & gold illuminated drop-cap on upper-left page
    for ix in range(10, 13):
        for iy in range(8, 11):
            pset(img, ix, iy, v_plum)
    pset(img, 11, 9, C("yellow", 4))

    # Brass corner mounts & central spine bands tying book desk to brass feet
    for bx, by in [(22, 24), (23, 24), (24, 24), (25, 24), (22, 26), (25, 26)]:
        pset(img, bx, by, C("yellow", 3))
    pset(img, 22, 24, C("yellow", 4))
    for bx, by in [(3, 13), (4, 14), (44, 13), (43, 14)]:
        pset(img, bx, by, C("yellow", 3))

    # Violet-rose silk bookmark ribbon with gold tip draping from spine
    for ry, rcol in [
        (20, C("pink", 2)),
        (21, C("pink", 3)),
        (22, C("pink", 2)),
        (23, C("pink", 1)),
        (24, C("pink", 2)),
        (25, C("yellow", 4)),
    ]:
        pset(img, 23, ry, rcol)

    return img


def draw_crescent_cello() -> Image.Image:
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow on floor
    for y in range(39, 47):
        for x in range(3, 29):
            d = ((x - 15.5) / 12.2) ** 2 + ((y - 43.2) / 3.1) ** 2
            if d <= 1.0:
                pset(img, x, y, C("ink", 0) if d <= 0.72 else C("asphalt", 0))

    # 2. Forked floor cradle — 3/4 wooden base platform (y=36..45, x=4..27)
    def in_base_top(x: int, y: int) -> bool:
        return ((x - 15.5) / 10.6) ** 2 + ((y - 39.8) / 3.1) ** 2 <= 1.0

    # Front vertical thickness of wooden cradle base (2px deep below top plane)
    for y in range(37, 46):
        for x in range(4, 28):
            if not in_base_top(x, y) and (in_base_top(x, y - 1) or in_base_top(x, y - 2)):
                is_bot = not (in_base_top(x, y) or in_base_top(x, y - 1))
                is_side = not (in_base_top(x - 1, y - 1) and in_base_top(x + 1, y - 1))
                if is_bot or is_side:
                    pset(img, x, y, C("wood", 0))
                else:
                    col = C("floorwood", 3) if x < 13 else (C("floorwood", 2) if x < 20 else C("floorwood", 1))
                    pset(img, x, y, col)

    # Top plane of wooden cradle base
    for y in range(36, 44):
        for x in range(4, 28):
            if not in_base_top(x, y):
                continue
            is_top_b = not (
                in_base_top(x - 1, y)
                and in_base_top(x + 1, y)
                and in_base_top(x, y - 1)
            )
            is_front_lip = not in_base_top(x, y + 1)
            if is_top_b and not is_front_lip:
                pset(img, x, y, C("wood", 0))
            elif is_front_lip:
                if not (in_base_top(x - 1, y) and in_base_top(x + 1, y)):
                    pset(img, x, y, C("wood", 0))
                else:
                    pset(img, x, y, C("floorwood", 5) if x < 18 else C("floorwood", 4))
            else:
                # Woodgrain top plane + shadow cast by cello body
                if 10 <= x <= 20 and 38 <= y <= 40:
                    col = C("floorwood", 1)
                elif x < 13:
                    col = C("floorwood", 5) if (x + y) % 4 == 0 else C("floorwood", 4)
                elif x < 20:
                    col = C("floorwood", 4) if y == 41 else C("floorwood", 3)
                else:
                    col = C("floorwood", 2)
                pset(img, x, y, col)

    # Rear yoke stem of the forked cradle rising from base
    for y in range(34, 40):
        for x in range(7, 24):
            if (7 <= x <= 11 or 19 <= x <= 23) and y <= 38:
                if x in (7, 23):
                    pset(img, x, y, C("wood", 0))
                else:
                    pset(img, x, y, C("floorwood", 3) if x < 12 else C("floorwood", 2))

    # 3. Deep blue gold-edged cello body with deep right-side crescent bite
    body_spans: dict[int, tuple[int, int]] = {
        11: (10, 18),
        12: (8, 21),
        13: (7, 23),
        14: (6, 24),  # Upper gold-tipped crescent horn
        15: (6, 22),  # Crescent bite begins
        16: (6, 20),
        17: (7, 19),
        18: (8, 18),
        19: (8, 17),  # Deepest crescent bite inward on right side
        20: (8, 17),
        21: (8, 17),
        22: (7, 18),
        23: (6, 19),
        24: (5, 20),
        25: (4, 22),
        26: (4, 24),
        27: (4, 25),  # Lower gold-tipped crescent horn
        28: (4, 25),
        29: (4, 25),
        30: (4, 25),
        31: (5, 24),
        32: (6, 23),
        33: (7, 21),
        34: (9, 19),
        35: (11, 17),
    }

    def in_soundboard(x: int, y: int) -> bool:
        if y not in body_spans:
            return False
        xl, xr = body_spans[y]
        return xl <= x <= xr

    # 3D extruded cello ribs (+1..3 px downward in 3/4 view, exposing bottom & upper-crescent rib thickness)
    def in_rib(x: int, y: int) -> bool:
        return (
            in_soundboard(x, y - 1)
            or in_soundboard(x, y - 2)
            or in_soundboard(x, y - 3)
        )

    for y in range(12, 39):
        for x in range(3, 27):
            if in_soundboard(x, y) or not in_rib(x, y):
                continue
            is_rib_b = not (
                (in_rib(x - 1, y) or in_soundboard(x - 1, y))
                and (in_rib(x + 1, y) or in_soundboard(x + 1, y))
                and (in_rib(x, y + 1) or in_soundboard(x, y + 1))
            )
            if is_rib_b:
                pset(img, x, y, C("navy", 0))
            else:
                pset(img, x, y, C("blue", 1) if x < 14 else C("navy", 1))

    # Cello metal endpin resting in brass socket on the wooden cradle base
    pset(img, 13, 38, C("yellow", 0))
    pset(img, 14, 38, C("yellow", 4))
    pset(img, 15, 38, C("yellow", 2))
    pset(img, 14, 39, C("steel", 5))
    pset(img, 15, 39, C("steel", 1))
    pset(img, 14, 40, C("steel", 4))
    pset(img, 15, 40, C("steel", 1))
    pset(img, 13, 41, C("yellow", 1))
    pset(img, 14, 41, C("yellow", 4))
    pset(img, 15, 41, C("yellow", 2))

    # Soundboard outer dark outline (1px around top/sides where no dark rib already borders it)
    for y in range(10, 37):
        for x in range(3, 27):
            if in_soundboard(x, y) or in_rib(x, y):
                continue
            if (
                in_soundboard(x - 1, y)
                or in_soundboard(x + 1, y)
                or in_soundboard(x, y - 1)
                or in_soundboard(x, y + 1)
            ):
                pset(img, x, y, C("blue", 0))

    # Soundboard interior: gold-edged body rim (including crescent bite!) + deep blue varnish
    for y, (xl, xr) in body_spans.items():
        for x in range(xl, xr + 1):
            is_edge = not (
                in_soundboard(x - 1, y)
                and in_soundboard(x + 1, y)
                and in_soundboard(x, y - 1)
                and in_soundboard(x, y + 1)
            )
            if is_edge:
                # Gleaming gold trim around entire perimeter & crescent bite
                if y <= 14 and x <= 18:
                    gcol = C("yellow", 5) if x <= 13 else C("yellow", 4)
                elif x <= xl + 1 and y <= 29:
                    gcol = C("yellow", 4) if y <= 25 else C("yellow", 3)
                elif 15 <= y <= 27 and x >= xr - 1:
                    # Gold crescent-bite rim! Lower upward-facing arc catches top-left light
                    if (x, y) in ((24, 14), (25, 27)):
                        gcol = C("yellow", 5)
                    elif 21 <= y <= 27:
                        gcol = C("yellow", 5) if y >= 23 else C("yellow", 4)
                    else:
                        gcol = C("yellow", 3)
                else:
                    gcol = C("yellow", 3) if x < 14 else C("yellow", 2)
                pset(img, x, y, gcol)
                continue

            # Deep sapphire-blue cello soundboard shading
            if x <= 11 and 13 <= y <= 17:
                col = C("blue", 5) if (x in (8, 9) and y in (14, 15)) else C("blue", 4)
            elif x <= 11 and 24 <= y <= 30:
                col = C("blue", 4) if (x <= 7 and y <= 27) else C("blue", 3)
            elif x + (y - 18) * 0.45 < 15.5:
                col = C("blue", 2)
            elif x + (y - 18) * 0.45 < 20.5:
                col = C("blue", 1)
            else:
                col = C("navy", 2) if y <= 29 else C("navy", 1)
            pset(img, x, y, col)

    # Classic f-hole on the left bout
    for fy in range(19, 24):
        fx = 9 if fy in (19, 20) else 8
        pset(img, fx, fy, C("navy", 0))
    pset(img, 10, 19, C("navy", 0))
    pset(img, 7, 23, C("navy", 0))
    pset(img, 9, 21, C("blue", 4))

    # 4. Scroll (3/4 top plane visible), pegbox, tuning pegs, fingerboard, and tailpiece
    # Scroll head (y=1..5, x=12..16)
    scroll_pts = {
        (13, 1): C("blue", 0), (14, 1): C("blue", 0), (15, 1): C("blue", 0),
        (12, 2): C("blue", 0), (13, 2): C("blue", 5), (14, 2): C("yellow", 4), (15, 2): C("blue", 4), (16, 2): C("blue", 0),
        (12, 3): C("blue", 0), (13, 3): C("blue", 4), (14, 3): C("blue", 3), (15, 3): C("blue", 2), (16, 3): C("blue", 0),
        (12, 4): C("blue", 0), (13, 4): C("blue", 3), (14, 4): C("navy", 1), (15, 4): C("blue", 2), (16, 4): C("blue", 0),
    }
    for (sx, sy), scol in scroll_pts.items():
        pset(img, sx, sy, scol)

    # Pegbox & 4 gold tuning pegs (y=5..8)
    for y in range(5, 9):
        pset(img, 12, y, C("blue", 0))
        pset(img, 13, y, C("blue", 3))
        pset(img, 14, y, C("kuro", 0))
        pset(img, 15, y, C("blue", 1))
        pset(img, 16, y, C("blue", 0))

    for py in (5, 7):
        pset(img, 10, py, C("yellow", 0))
        pset(img, 11, py, C("yellow", 4))
        pset(img, 10, py + 1, C("yellow", 0))
        pset(img, 17, py, C("yellow", 3))
        pset(img, 18, py, C("yellow", 0))
        pset(img, 18, py + 1, C("yellow", 0))

    # Ebony fingerboard (y=8..22, x=12..16)
    for y in range(8, 23):
        pset(img, 12, y, C("kuro", 2))
        pset(img, 13, y, C("kuro", 1))
        pset(img, 14, y, C("kuro", 1))
        pset(img, 15, y, C("kuro", 0))
        pset(img, 16, y, C("kuro", 0))

    # Ebony tailpiece (y=31..35, x=12..16)
    for x in range(12, 17):
        pset(img, x, 31, C("yellow", 4) if x < 15 else C("yellow", 2))
    for y in range(32, 36):
        xl = 12 if y <= 33 else 13
        xr = 16 if y <= 33 else 15
        for x in range(xl, xr + 1):
            pset(img, x, y, C("kuro", 2) if x == xl else C("kuro", 0))

    # 5. Broad ivory bridge across the front (x=6..19, y=24..29)
    # Cast shadow right below bridge
    for x in range(7, 20):
        pset(img, x, 29, C("navy", 0))

    # Top outline & 3/4 top thickness plane of broad ivory bridge
    for x in range(7, 19):
        pset(img, x, 24, C("cream", 0))
        pset(img, x, 25, C("white", 6) if x <= 13 else C("cream", 6))
    pset(img, 6, 25, C("cream", 0))
    pset(img, 19, 25, C("cream", 0))

    # Sculpted broad front face of ivory bridge (y=26..27, x=6..19)
    for y in (26, 27):
        pset(img, 6, y, C("cream", 0))
        pset(img, 19, y, C("cream", 0))
        for x in range(7, 19):
            if y == 27 and x in (10, 15):
                # Decorative carved luthier bridge cutouts
                col = C("cream", 1)
            elif x <= 10:
                col = C("cream", 5)
            elif x <= 15:
                col = C("cream", 4)
            else:
                col = C("cream", 3)
            pset(img, x, y, col)

    # Three broad arched ivory bridge feet resting on soundboard (y=28..29)
    for x in range(6, 20):
        if x in (6, 9, 12, 14, 16, 19):
            pset(img, x, 28, C("cream", 0))
        elif x in (7, 8):
            pset(img, x, 28, C("cream", 4))
            pset(img, x, 29, C("cream", 0))
        elif x == 13:
            pset(img, x, 28, C("cream", 3))
            pset(img, x, 29, C("cream", 0))
        elif x in (17, 18):
            pset(img, x, 28, C("cream", 2))
            pset(img, x, 29, C("cream", 0))
        else:
            # Arched bridge span openings
            pset(img, x, 28, C("navy", 0))

    # 6. Four strings fanning over the broad ivory bridge from pegbox to tailpiece
    string_routes = [
        (13, 9, 12),
        (13, 11, 13),
        (15, 14, 14),
        (15, 17, 15),
    ]
    for sx_top, sx_bridge, sx_tail in string_routes:
        scol = C("coolwhite", 4) if sx_bridge <= 12 else C("steel", 5)
        draw_line(img, sx_top, 8, sx_bridge, 24, scol)
        draw_line(img, sx_bridge, 29, sx_tail, 31, scol)
        pset(img, sx_bridge, 25, C("white", 6))

    # 7. Forked floor cradle — front/outer fork arms embracing the lower bouts
    # Left fork arm (x=2..7, y=27..38)
    left_fork: dict[int, tuple[int, int]] = {
        27: (2, 5),
        28: (2, 5),
        29: (2, 5),
        30: (2, 5),
        31: (2, 5),
        32: (3, 6),
        33: (3, 7),
        34: (4, 8),
        35: (5, 9),
        36: (6, 10),
        37: (7, 11),
    }
    for y, (xl, xr) in left_fork.items():
        for x in range(xl, xr + 1):
            is_b = (
                x == xl
                or x == xr
                or y == 27
                or (y == 37 and x <= 8)
            )
            if is_b:
                pset(img, x, y, C("wood", 0))
            elif y == 28:
                # 3/4 top bevel plane of left fork tip
                pset(img, x, y, C("floorwood", 5))
            else:
                pset(img, x, y, C("floorwood", 4) if x == xl + 1 else C("floorwood", 3))
    # Velvet cushion lining inside left fork prong
    for vy in range(29, 33):
        pset(img, 5, vy, C("red", 2) if vy <= 30 else C("red", 1))

    # Right fork arm (x=23..29, y=29..38), cradling lower bout right below crescent horn
    right_fork: dict[int, tuple[int, int]] = {
        29: (26, 29),
        30: (26, 29),
        31: (26, 29),
        32: (25, 29),
        33: (24, 28),
        34: (23, 27),
        35: (22, 26),
        36: (21, 25),
        37: (20, 24),
    }
    for y, (xl, xr) in right_fork.items():
        for x in range(xl, xr + 1):
            is_b = (
                x == xl
                or x == xr
                or y == 29
                or (y == 37 and x >= 23)
            )
            if is_b:
                pset(img, x, y, C("wood", 0))
            elif y == 30:
                # 3/4 top bevel plane of right fork tip
                pset(img, x, y, C("floorwood", 4))
            else:
                pset(img, x, y, C("floorwood", 3) if x == xl + 1 else C("floorwood", 2))
    # Velvet cushion lining inside right fork prong
    for vy in range(30, 33):
        pset(img, 26, vy, C("red", 1))

    return img


def validate_sprite(img: Image.Image, expected_w: int, expected_h: int, sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected size {(expected_w, expected_h)}, got {img.size}")

    opaque_count = 0
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"{sprite_id}: forbidden #000000 at ({x}, {y})")
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main() -> None:
    random.seed(16034)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-unspilling-water-jug", (32, 32), draw_unspilling_water_jug()),
        ("fa-book-wing-butterfly-stand", (48, 32), draw_book_wing_butterfly_stand()),
        ("fa-crescent-cello", (32, 48), draw_crescent_cello()),
    ]

    for sprite_id, (ew, eh), img in sprites:
        validate_sprite(img, ew, eh, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()