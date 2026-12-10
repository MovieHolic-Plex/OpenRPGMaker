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

TRANSPARENT = (0, 0, 0, 0)


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def draw_heel_loaf_cradle() -> Image.Image:
    """32x32: Dark rye loaf between two low oak cheeks, three thick leaning slices showing pale crumb."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    ink = PAL["ink"]
    cedar = PAL["cedar"]
    rye = PAL["darkwood"]
    crumb = PAL["cream"]
    soil = PAL["soil"]

    # 1. Soft opaque contact shadow under oak cradle base & side cheek feet
    hline(img, 2, 29, 29, ink[1])
    hline(img, 3, 7, 29, ink[0])
    hline(img, 24, 28, 29, ink[0])
    hline(img, 9, 22, 28, ink[0])
    hline(img, 3, 7, 30, ink[1])
    hline(img, 24, 28, 30, ink[1])

    # 2. Oak cradle horizontal base deck & front rail (between x=6..25)
    hline(img, 6, 25, 23, cedar[0])
    for y in (24, 25):
        for x in range(7, 25):
            if x <= 10:
                c = cedar[4]
            elif x <= 19:
                c = cedar[2]
            else:
                c = cedar[3] if x >= 22 and y == 24 else cedar[2]
            px(img, x, y, c)
    # Front vertical edge of horizontal cradle plank (y=26, bottom arch outline y=27)
    for x in range(7, 25):
        if x <= 9:
            c = cedar[4]
        elif x <= 21:
            c = cedar[2] if x <= 16 else cedar[1]
        else:
            c = cedar[2]
        px(img, x, 26, c)
    hline(img, 7, 24, 27, cedar[0])

    # 3. Uncut back half of dark rye heel loaf (x=7..24, y=2..13)
    for x in range(7, 25):
        dx = abs(x - 15.5)
        arch_top = int(round(2.0 + 4.8 * ((dx / 8.5) ** 2.1)))
        for y in range(arch_top, 14):
            if y == arch_top or ((x == 7 or x == 24) and y < 12):
                px(img, x, y, rye[0])
            else:
                lit = (15.5 - x) * 0.085 + (7.5 - y) * 0.12
                if lit > 0.52:
                    c = rye[5]
                elif lit > 0.18:
                    c = rye[4]
                elif lit > -0.18:
                    c = rye[3]
                elif lit > -0.52:
                    c = rye[2]
                else:
                    c = rye[1]
                px(img, x, y, c)

    # Diagonal baker's score slashes + light flour/baked crust lip on the rye dome
    slash1 = [(10, 5), (11, 5), (12, 6), (13, 6)]
    for sx, sy in slash1:
        px(img, sx, sy, rye[2])
        px(img, sx, sy + 1, soil[3])
    px(img, 11, 6, soil[4])

    slash2 = [(15, 4), (16, 4), (17, 5), (18, 5)]
    for sx, sy in slash2:
        px(img, sx, sy, rye[2])
        px(img, sx, sy + 1, soil[3])
    px(img, 16, 5, soil[4])
    px(img, 9, 6, rye[5])
    px(img, 13, 4, rye[5])

    # 4. Three thick slices leaning forward in cascade (Slice 1 -> Slice 2 -> Slice 3)
    # Slice 1 (rear leaning slice: crust arch y=8..13, pale crumb exposed below crust before Slice 2)
    for x in range(7, 25):
        dx = abs(x - 15.5)
        top_c = int(round(8.0 + 4.0 * ((dx / 8.5) ** 2.0)))
        for y in range(top_c, 16):
            if y == top_c:
                px(img, x, y, rye[0])
            elif y == top_c + 1:
                # Thick top crust rim of Slice 1
                if x <= 8:
                    px(img, x, y, rye[3])
                elif x <= 14:
                    px(img, x, y, rye[5])
                elif x <= 18:
                    px(img, x, y, rye[4])
                elif x <= 21:
                    px(img, x, y, rye[3])
                else:
                    px(img, x, y, rye[2])
            else:
                # Side crust at x=7,24; pale rye crumb across x=8..23
                if x == 7:
                    px(img, x, y, rye[3])
                elif x == 24:
                    px(img, x, y, rye[1])
                else:
                    if x <= 13:
                        c = crumb[4] if y == top_c + 2 else crumb[3]
                    elif x <= 19:
                        c = crumb[3] if y == top_c + 2 else crumb[2]
                    else:
                        c = crumb[2]
                    px(img, x, y, c)
    px(img, 12, 10, crumb[1])
    px(img, 18, 11, crumb[1])

    # Slice 2 (middle leaning slice: crust arch y=12..17, pale crumb exposed below crust before Slice 3)
    for x in range(7, 25):
        dx = abs(x - 15.5)
        top_c = int(round(12.0 + 4.0 * ((dx / 8.5) ** 2.0)))
        for y in range(top_c, 21):
            if y == top_c:
                px(img, x, y, rye[0])
            elif y == top_c + 1:
                if x <= 8:
                    px(img, x, y, rye[3])
                elif x <= 14:
                    px(img, x, y, rye[5])
                elif x <= 18:
                    px(img, x, y, rye[4])
                elif x <= 21:
                    px(img, x, y, rye[3])
                else:
                    px(img, x, y, rye[2])
            else:
                if x == 7:
                    px(img, x, y, rye[3])
                elif x == 24:
                    px(img, x, y, rye[1])
                else:
                    if x <= 13:
                        c = crumb[4] if y == top_c + 2 else crumb[3]
                    elif x <= 19:
                        c = crumb[3] if y == top_c + 2 else crumb[2]
                    else:
                        c = crumb[2]
                    px(img, x, y, c)
    px(img, 11, 15, crumb[1])
    px(img, 16, 14, crumb[1])
    px(img, 20, 16, crumb[1])

    # Slice 3 (frontmost thick slice leaning forward onto the front lip of the oak cradle, x=8..23, y=16..25)
    for x in range(8, 24):
        dx = abs(x - 15.5)
        top_c = int(round(16.0 + 3.6 * ((dx / 7.5) ** 2.0)))
        for y in range(top_c, 26):
            if y == top_c or x == 8 or x == 23 or y == 25:
                if y == 25 and 9 <= x <= 22:
                    px(img, x, y, rye[0])
                elif (x == 8 or x == 23) and y > top_c:
                    px(img, x, y, rye[0])
                else:
                    px(img, x, y, rye[0])
            elif y == top_c + 1:
                # Domed crust thickness of front leaning slice
                if x <= 14:
                    px(img, x, y, rye[5])
                elif x <= 18:
                    px(img, x, y, rye[4])
                elif x <= 20:
                    px(img, x, y, rye[3])
                else:
                    px(img, x, y, rye[2])
            elif x == 9:
                px(img, x, y, rye[3] if y <= 22 else rye[2])
            elif x == 22:
                px(img, x, y, rye[2] if y <= 21 else rye[1])
            elif y == 24 and (x == 10 or x == 21):
                px(img, x, y, rye[1])
            else:
                # Broad pale crumb face of the front leaning slice
                lit = (15.5 - x) * 0.12 + (21.0 - y) * 0.16
                if lit > 0.55:
                    c = crumb[5]
                elif lit > 0.12:
                    c = crumb[4]
                elif lit > -0.35:
                    c = crumb[3]
                else:
                    c = crumb[2]
                px(img, x, y, c)

    # Crumb air-pocket pores on Slice 3
    for cx, cy, cc in [
        (12, 20, crumb[2]),
        (13, 22, crumb[1]),
        (16, 19, crumb[2]),
        (17, 22, crumb[1]),
        (19, 20, crumb[1]),
        (11, 23, crumb[2]),
        (15, 23, crumb[2]),
    ]:
        px(img, cx, cy, cc)

    # Cast shadow of front leaning slice onto cradle deck corners (x=7,24 at y=24..25)
    px(img, 7, 24, cedar[2])
    px(img, 7, 25, cedar[2])
    px(img, 8, 25, cedar[1])
    px(img, 23, 25, cedar[1])
    px(img, 24, 24, cedar[1])
    px(img, 24, 25, cedar[1])

    # 5. Two low oak cheeks flanking left (x=2..6) and right (x=25..29), y=12..28
    # Left low oak cheek
    hline(img, 3, 5, 12, cedar[0])
    vline(img, 2, 13, 27, cedar[0])
    vline(img, 6, 13, 27, cedar[0])
    hline(img, 2, 6, 28, cedar[0])
    # Left cheek 3/4 top plane (y=13..16)
    for y in range(13, 17):
        px(img, 3, y, cedar[6] if y in (13, 16) else cedar[5])
        px(img, 4, y, cedar[5])
        px(img, 5, y, cedar[5] if y == 16 else cedar[4])
    # Left cheek front face (y=17..27) with oak grain & mortise dowel
    hline(img, 3, 5, 17, cedar[2])
    for y in range(18, 28):
        px(img, 3, y, cedar[4])
        px(img, 4, y, cedar[3])
        px(img, 5, y, cedar[2])
    px(img, 3, 21, cedar[3])
    px(img, 4, 23, cedar[2])
    px(img, 4, 25, cedar[1])  # dowel joint

    # Right low oak cheek
    hline(img, 26, 28, 12, cedar[0])
    vline(img, 25, 13, 27, cedar[0])
    vline(img, 29, 13, 27, cedar[0])
    hline(img, 25, 29, 28, cedar[0])
    # Right cheek 3/4 top plane (y=13..16)
    for y in range(13, 17):
        px(img, 26, y, cedar[5] if y == 16 else cedar[4])
        px(img, 27, y, cedar[4])
        px(img, 28, y, cedar[4] if y == 16 else cedar[3])
    # Right cheek front face (y=17..27) shaded darker on right
    hline(img, 26, 28, 17, cedar[1])
    for y in range(18, 28):
        px(img, 26, y, cedar[3])
        px(img, 27, y, cedar[2])
        px(img, 28, y, cedar[1])
    px(img, 26, 20, cedar[2])
    px(img, 27, 23, cedar[1])
    px(img, 27, 25, cedar[1])  # dowel joint

    return img


def draw_pewter_flagon_tub() -> Image.Image:
    """32x32: Broad pewter flagon tilted in a low blue cooling tub, hinged lid raised, thick loop handle clear of rim."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    ink = PAL["ink"]
    blue = PAL["blue"]
    navy = PAL["navy"]
    glass = PAL["glass"]
    steel = PAL["steel"]

    # 1. Soft opaque contact shadow under the round low blue cooling tub
    for y in range(26, 31):
        for x in range(2, 30):
            d = ((x - 15.8) / 12.6) ** 2 + ((y - 27.6) / 3.1) ** 2
            if d <= 0.76:
                px(img, x, y, ink[0])
            elif d <= 1.0:
                px(img, x, y, ink[1])

    # 2. Low blue cooling tub exterior wall (tapered staved tub from rim y=19.2 to base y=26.2)
    cx_tub = 15.5
    for x in range(2, 30):
        dx = x - cx_tub
        if abs(dx) > 13.5:
            continue
        # Compute bottom curve at x using tapered radius
        norm_bot = min(1.0, abs(dx) / 11.9)
        y_bot = int(round(26.1 + 2.8 * math.sqrt(max(0.0, 1.0 - norm_bot * norm_bot))))
        for y in range(19, y_bot + 1):
            t = max(0.0, min(1.0, (y - 19.0) / 7.2))
            rx_y = 13.4 * (1.0 - t) + 11.9 * t
            if abs(dx) > rx_y:
                continue
            is_side_outline = abs(dx) >= rx_y - 0.95
            is_bot_outline = y == y_bot
            if is_side_outline or is_bot_outline:
                px(img, x, y, blue[0])
                continue

            # Horizontal molded hoop band around mid-tub
            y_hoop = int(round(23.2 + 2.2 * math.sqrt(max(0.0, 1.0 - (dx / 12.6) ** 2))))
            if y == y_hoop or y == y_hoop + 1:
                if dx < -5.5:
                    c = navy[4] if y == y_hoop else navy[3]
                elif dx < 1.5:
                    c = navy[3] if y == y_hoop else navy[2]
                elif dx < 7.5:
                    c = navy[2] if y == y_hoop else navy[1]
                else:
                    c = navy[1]
                px(img, x, y, c)
                continue

            # Vertical blue painted oak staves
            stave_seam = x in (7, 12, 17, 22, 26)
            if dx < -7.5:
                idx = 4
            elif dx < -3.0:
                idx = 5 if (y <= 23 and not stave_seam) else 4
            elif dx < 2.5:
                idx = 3
            elif dx < 7.5:
                idx = 2
            else:
                idx = 1
            if stave_seam:
                idx = max(1, idx - 1)
            px(img, x, y, blue[idx])

    # 3. Tub top rim ellipse + back inner wall + chilled water pool
    for y in range(15, 24):
        for x in range(2, 30):
            dx = x - cx_tub
            d_outer = (dx / 13.4) ** 2 + ((y - 19.1) / 3.4) ** 2
            d_inner = (dx / 11.5) ** 2 + ((y - 19.3) / 2.35) ** 2
            if d_inner <= 1.0:
                # Inside tub opening: upper strip is dark inner blue wall, below is chilled water
                d_water = (dx / 11.4) ** 2 + ((y - 19.8) / 2.05) ** 2
                if d_water <= 1.0 and y >= 18:
                    if dx < -4.0:
                        px(img, x, y, glass[4])
                    elif dx < 3.5:
                        px(img, x, y, glass[3])
                    else:
                        px(img, x, y, glass[2])
                else:
                    px(img, x, y, blue[1] if dx > 2.0 else blue[2])
            elif d_outer <= 1.0:
                # Rim ring
                d_outer_up = (dx / 13.4) ** 2 + ((y - 1 - 19.1) / 3.4) ** 2
                d_outer_left = ((dx - 1) / 13.4) ** 2 + ((y - 19.1) / 3.4) ** 2
                d_outer_right = ((dx + 1) / 13.4) ** 2 + ((y - 19.1) / 3.4) ** 2
                if y <= 19 and (d_outer_up > 1.0 or d_outer_left > 1.0 or d_outer_right > 1.0):
                    px(img, x, y, blue[0])
                elif y >= 20 and ((dx / 13.4) ** 2 + ((y + 1 - 19.1) / 3.4) ** 2 > 1.0):
                    # Under-rim shadow separating front rim from vertical staves
                    px(img, x, y, blue[1] if abs(dx) < 12.3 else blue[0])
                else:
                    if dx < -3.0:
                        px(img, x, y, blue[5])
                    elif dx < 4.5:
                        px(img, x, y, blue[4])
                    else:
                        px(img, x, y, blue[3])

    # 4. Broad pewter flagon standing tilted (~16 deg left) in the cooling water
    tilt_rad = 0.275
    cos_t = math.cos(tilt_rad)
    sin_t = math.sin(tilt_rad)
    mx, my = 11.3, 9.2  # Center of tilted flagon mouth

    for y in range(6, 22):
        for x in range(4, 23):
            dx = x - mx
            dy = y - my
            u = dx * cos_t - dy * sin_t   # Across flagon axis (-left, +right)
            s = dx * sin_t + dy * cos_t   # Down flagon axis (0 at mouth, ~11.2 in water)

            # Submerged cutoff curve inside the cooling water
            water_cut = 19.9 + 1.15 * math.sqrt(max(0.0, 1.0 - ((x - 14.3) / 7.0) ** 2))
            if y > water_cut:
                continue

            # Cylindrical broad body below the mouth plane
            hw = 5.15 + 0.105 * max(0.0, s)
            # Decorative raised pewter girdle molding mid-belly
            s_curve = s - 1.15 * math.sqrt(max(0.0, 1.0 - min(1.0, (u / max(1.0, hw)) ** 2)))
            in_girdle = 4.6 <= s_curve <= 5.9
            if in_girdle:
                hw += 0.35

            d_mouth = (u / 5.45) ** 2 + (s / 2.05) ** 2
            # Pouring spout lip flare on the left of the mouth
            in_spout = (-6.3 <= u <= -4.6) and (-0.9 <= s <= 1.05)

            if d_mouth <= 1.0 or in_spout:
                # 3/4 open elliptical mouth of the tilted flagon
                d_hole = ((u + 0.1) / 3.95) ** 2 + ((s + 0.05) / 1.15) ** 2
                if d_hole <= 1.0 and not in_spout:
                    # Open dark pewter interior
                    px(img, x, y, steel[1] if u < 0.8 else steel[2])
                else:
                    # Check outer mouth outline
                    is_edge = False
                    for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        du = (dx + ox) * cos_t - (dy + oy) * sin_t
                        ds = (dx + ox) * sin_t + (dy + oy) * cos_t
                        dm2 = (du / 5.45) ** 2 + (ds / 2.05) ** 2
                        sp2 = (-6.3 <= du <= -4.6) and (-0.9 <= ds <= 1.05)
                        if dm2 > 1.0 and not sp2 and (ds < 0.4 or abs(du) > hw):
                            is_edge = True
                            break
                    if is_edge:
                        px(img, x, y, steel[0])
                    elif s > 0.7 and abs(u) < 4.5:
                        # Front lip bevel of mouth
                        px(img, x, y, steel[6] if u < 0.0 else steel[5])
                    else:
                        px(img, x, y, steel[6] if u < -1.0 else (steel[5] if u < 2.5 else steel[4]))
            elif 0.0 <= s <= 12.2 and abs(u) <= hw:
                if abs(u) >= hw - 0.95:
                    px(img, x, y, steel[0])
                else:
                    nu = u / hw
                    if -0.68 <= nu <= -0.32:
                        idx = 6
                    elif nu < -0.68:
                        idx = 5
                    elif nu <= 0.10:
                        idx = 5 if in_girdle else 4
                    elif nu <= 0.48:
                        idx = 4 if in_girdle else 3
                    elif nu <= 0.78:
                        idx = 2
                    else:
                        idx = 1
                    # Subtle dark groove immediately beneath the molded waist girdle
                    if 5.9 < s_curve <= 6.65 and idx > 1:
                        idx -= 1
                    px(img, x, y, steel[idx])

    # 5. Thick pewter loop handle on right side (x=17..25, y=7..14), completely clear of tub rim (y>=16)
    hline(img, 18, 23, 7, steel[0])
    # y=8: upper handle arch
    px(img, 17, 8, steel[5])
    px(img, 18, 8, steel[6])
    px(img, 19, 8, steel[6])
    px(img, 20, 8, steel[6])
    px(img, 21, 8, steel[5])
    px(img, 22, 8, steel[5])
    px(img, 23, 8, steel[4])
    px(img, 24, 8, steel[0])
    # y=9: top of inner hole + thick outer bend
    px(img, 18, 9, steel[4])
    px(img, 19, 9, steel[3])
    px(img, 20, 9, steel[0])
    px(img, 21, 9, steel[0])
    px(img, 22, 9, steel[0])
    px(img, 23, 9, steel[5])
    px(img, 24, 9, steel[3])
    px(img, 25, 9, steel[0])
    # y=10..11: clean 2x2 transparent window inside loop at x=20..21, flanked by thick 2px solid strap x=23..24
    for hy in (10, 11):
        px(img, 19, hy, steel[0])
        px(img, 20, hy, TRANSPARENT)
        px(img, 21, hy, TRANSPARENT)
        px(img, 22, hy, steel[0])
        px(img, 23, hy, steel[5] if hy == 10 else steel[4])
        px(img, 24, hy, steel[3] if hy == 10 else steel[2])
        px(img, 25, hy, steel[0])
    # y=12: bottom of inner hole
    px(img, 19, 12, steel[3])
    px(img, 20, 12, steel[0])
    px(img, 21, 12, steel[0])
    px(img, 22, 12, steel[4])
    px(img, 23, 12, steel[3])
    px(img, 24, 12, steel[2])
    px(img, 25, 12, steel[0])
    # y=13..14: thick lower return bar of handle (y=14 bottom outline leaves y=15 pure transparent gap above tub rim!)
    px(img, 18, 13, steel[3])
    px(img, 19, 13, steel[3])
    px(img, 20, 13, steel[3])
    px(img, 21, 13, steel[2])
    px(img, 22, 13, steel[2])
    px(img, 23, 13, steel[2])
    px(img, 24, 13, steel[0])
    hline(img, 19, 23, 14, steel[0])

    # 6. Raised hinged pewter lid (swung open upward from hinge at (16..17, 6..7) into y=1..6, x=14..22)
    # Hinge knuckle & thumb-purchase lever
    px(img, 16, 7, steel[5])
    px(img, 17, 7, steel[4])
    px(img, 18, 7, steel[0])
    px(img, 16, 6, steel[5])
    px(img, 17, 6, steel[6])
    px(img, 18, 6, steel[3])
    px(img, 19, 6, steel[0])

    # Open domed lid silhouette (y=1..5)
    hline(img, 15, 19, 1, steel[0])
    # y=2
    px(img, 14, 2, steel[0])
    px(img, 15, 2, steel[4])
    px(img, 16, 2, steel[6])
    px(img, 17, 2, steel[6])
    px(img, 18, 2, steel[5])
    px(img, 19, 2, steel[4])
    px(img, 20, 2, steel[0])
    px(img, 21, 2, steel[0])
    # y=3 (with finial knob at x=20..21)
    px(img, 14, 3, steel[0])
    px(img, 15, 3, steel[3])
    px(img, 16, 3, steel[5])
    px(img, 17, 3, steel[6])
    px(img, 18, 3, steel[5])
    px(img, 19, 3, steel[4])
    px(img, 20, 3, steel[6])
    px(img, 21, 3, steel[3])
    px(img, 22, 3, steel[0])
    # y=4
    px(img, 14, 4, steel[0])
    px(img, 15, 4, steel[3])
    px(img, 16, 4, steel[4])
    px(img, 17, 4, steel[5])
    px(img, 18, 4, steel[4])
    px(img, 19, 4, steel[3])
    px(img, 20, 4, steel[0])
    px(img, 21, 4, steel[0])
    # y=5
    px(img, 15, 5, steel[0])
    px(img, 16, 5, steel[4])
    px(img, 17, 5, steel[5])
    px(img, 18, 5, steel[3])
    px(img, 19, 5, steel[0])

    # 7. Cold water ripples, floating ice chunks, and front tub rim overlapping submerged flagon base
    # Waterline ripples hugging submerged pewter base
    for wx, wy, wc in [
        (8, 19, glass[5]),
        (9, 20, glass[6]),
        (10, 20, glass[5]),
        (11, 21, glass[5]),
        (12, 21, glass[6]),
        (13, 21, glass[4]),
        (14, 21, glass[5]),
        (15, 21, glass[4]),
        (16, 21, glass[3]),
        (17, 21, glass[4]),
        (18, 20, glass[2]),
        (19, 20, glass[1]),
        (20, 19, glass[2]),
    ]:
        px(img, wx, wy, wc)

    # Floating ice chunk left (x=5..7, y=18..19) & right (x=22..24, y=18..19)
    px(img, 6, 18, glass[6])
    px(img, 7, 18, glass[5])
    px(img, 5, 19, glass[5])
    px(img, 6, 19, glass[4])

    px(img, 22, 18, glass[6])
    px(img, 23, 18, glass[6])
    px(img, 24, 18, glass[5])
    px(img, 22, 19, glass[5])
    px(img, 23, 19, glass[4])
    px(img, 24, 19, glass[3])

    # Redraw front arc of the blue tub rim (y=21..23) in front of water/flagon base
    for y in range(20, 24):
        for x in range(3, 29):
            dx = x - cx_tub
            d_outer = (dx / 13.4) ** 2 + ((y - 19.1) / 3.4) ** 2
            d_inner = (dx / 11.5) ** 2 + ((y - 19.3) / 2.35) ** 2
            if y >= 20 and d_inner > 1.0 and d_outer <= 1.0:
                if (dx / 13.4) ** 2 + ((y + 1 - 19.1) / 3.4) ** 2 > 1.0:
                    px(img, x, y, blue[1] if abs(dx) < 12.3 else blue[0])
                else:
                    if dx < -3.0:
                        px(img, x, y, blue[5])
                    elif dx < 4.5:
                        px(img, x, y, blue[4])
                    else:
                        px(img, x, y, blue[3])

    return img


def draw_covered_pasty_sled() -> Image.Image:
    """32x16: Single golden half-moon pasty on a short wooden delivery board, thick crimped ridge, handholds at both ends."""
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    ink = PAL["ink"]
    wood = PAL["wood"]
    pasty = PAL["orange"]

    # 1. Soft opaque contact shadow under the wooden delivery board & sled runners
    hline(img, 2, 29, 13, ink[1])
    hline(img, 5, 26, 14, ink[0])
    px(img, 4, 14, ink[1])
    px(img, 27, 14, ink[1])
    hline(img, 7, 10, 15, ink[1])
    hline(img, 21, 24, 15, ink[1])

    # 2. Short wooden delivery board with sled runners & carved handholds at both ends (x=1..30)
    # Main board body (x=5..26, y=5..13)
    hline(img, 6, 25, 5, wood[0])
    for y in range(6, 12):
        for x in range(5, 27):
            if x <= 9:
                c = wood[6] if (y <= 7 and x <= 7) else wood[5]
            elif x <= 17:
                c = wood[4]
            elif x <= 23:
                c = wood[4] if y <= 8 else wood[3]
            else:
                c = wood[3]
            # Subtle horizontal oak grain lines on visible deck corners
            if (y == 9 and x in (6, 7, 23, 24)) or (y == 10 and x in (8, 9)):
                c = wood[4] if x < 16 else wood[2]
            px(img, x, y, c)

    # Front vertical edge thickness of main board (y=12) + bottom outline & sled cleats (y=13..14)
    for x in range(6, 26):
        if x <= 11:
            c = wood[3]
        elif x <= 20:
            c = wood[2]
        else:
            c = wood[1]
        px(img, x, 12, c)
    px(img, 5, 12, wood[0])
    px(img, 26, 12, wood[0])
    hline(img, 6, 25, 13, wood[0])

    # Low sled cleats/runners under left and right of main board (x=7..10 and x=21..24)
    for x in range(7, 11):
        px(img, x, 13, wood[0] if x in (7, 10) else wood[2])
    hline(img, 7, 10, 14, wood[0])
    for x in range(21, 25):
        px(img, x, 13, wood[0] if x in (21, 24) else wood[1])
    hline(img, 21, 24, 14, wood[0])

    # Left end handhold ear (x=1..5, y=6..12) with 3/4 cutout finger-slot at x=3..4, y=8..9
    hline(img, 2, 5, 6, wood[0])
    vline(img, 1, 7, 11, wood[0])
    hline(img, 2, 5, 12, wood[0])
    px(img, 2, 7, wood[6])
    px(img, 3, 7, wood[6])
    px(img, 4, 7, wood[5])
    px(img, 5, 7, wood[5])
    for hy in (8, 9, 10):
        px(img, 2, hy, wood[5] if hy < 10 else wood[4])
        px(img, 5, hy, wood[5] if hy == 8 else wood[4])
    hline(img, 2, 5, 10, wood[4])
    px(img, 2, 10, wood[5])
    hline(img, 2, 5, 11, wood[2])
    px(img, 5, 11, wood[3])
    # Open 3/4 cutout slot (y=8 shows inner cut wood edge, y=9 is see-through opening)
    px(img, 3, 8, wood[1])
    px(img, 4, 8, wood[1])
    px(img, 3, 9, TRANSPARENT)
    px(img, 4, 9, TRANSPARENT)

    # Right end handhold ear (x=26..30, y=6..12) with 3/4 cutout finger-slot at x=27..28, y=8..9
    hline(img, 26, 29, 6, wood[0])
    vline(img, 30, 7, 11, wood[0])
    hline(img, 26, 29, 12, wood[0])
    px(img, 26, 7, wood[4])
    px(img, 27, 7, wood[4])
    px(img, 28, 7, wood[3])
    px(img, 29, 7, wood[3])
    for hy in (8, 9, 10):
        px(img, 26, hy, wood[4] if hy == 8 else wood[3])
        px(img, 29, hy, wood[3] if hy < 10 else wood[2])
    hline(img, 26, 29, 10, wood[3])
    px(img, 29, 10, wood[2])
    hline(img, 26, 29, 11, wood[1])
    # Open 3/4 cutout slot
    px(img, 27, 8, wood[1])
    px(img, 28, 8, wood[1])
    px(img, 27, 9, TRANSPARENT)
    px(img, 28, 9, TRANSPARENT)

    # 3. Single golden half-moon pasty filling the center board (x=6..25, y=1..11)
    # Exact monotonic half-moon curves (back folded spine y_top, front curved crimped edge y_bot)
    y_top_map = {
        6: 4, 7: 3, 8: 2, 9: 2,
        10: 1, 11: 1, 12: 1, 13: 1, 14: 1, 15: 1,
        16: 1, 17: 1, 18: 1, 19: 1, 20: 1, 21: 1,
        22: 2, 23: 2, 24: 3, 25: 4,
    }
    y_bot_map = {
        6: 6,
        7: 7,
        8: 8,
        9: 9, 10: 9,
        11: 10, 12: 10, 13: 10,
        14: 11, 15: 11, 16: 11, 17: 11,
        18: 10, 19: 10, 20: 10,
        21: 9, 22: 9,
        23: 8,
        24: 7,
        25: 6,
    }

    # Cast shadow from curved pasty onto visible right-front wooden board deck
    for x in range(18, 26):
        yb = y_bot_map[x]
        if yb + 1 <= 11:
            px(img, x, yb + 1, wood[1] if x >= 21 else wood[2])

    # Plump golden pastry dome + thick scalloped crimped ridge along the entire front curved edge
    pinch_cols = {9, 12, 15, 18, 21, 23}
    crest_cols = {7, 10, 13, 16, 19, 22}

    for x in range(6, 26):
        yt = y_top_map[x]
        yb = y_bot_map[x]

        if x in (6, 25):
            # Tapered half-moon end tips
            for y in range(yt, yb + 1):
                px(img, x, y, pasty[0])
            continue

        for y in range(yt, yb + 1):
            if y == yt or y == yb:
                px(img, x, y, pasty[0])
                continue

            # Determine boundary between plump filled dome and 3px-thick front crimped ridge
            crimp_top = yb - 2
            if x in crest_cols and yb - 3 > yt:
                crimp_top = yb - 3

            if y >= crimp_top:
                # Thick crimped ridge along curved edge (7 distinct plump dough twists + toasted pinch notches)
                if x in pinch_cols:
                    if y == yb - 1:
                        px(img, x, y, pasty[1])
                    else:
                        px(img, x, y, pasty[2] if x <= 12 else pasty[1])
                else:
                    if y == yb - 1:
                        # Front vertical thickness of crimped edge
                        if x <= 11:
                            px(img, x, y, pasty[4])
                        elif x <= 18:
                            px(img, x, y, pasty[3])
                        else:
                            px(img, x, y, pasty[2])
                    else:
                        # Raised bright golden twist crest of the crimp
                        if x <= 14:
                            px(img, x, y, pasty[5])
                        elif x <= 20:
                            px(img, x, y, pasty[4])
                        else:
                            px(img, x, y, pasty[3])
            elif y == crimp_top - 1:
                # Toasted tuck crease directly behind the thick crimped ridge
                px(img, x, y, pasty[2] if x <= 16 else pasty[1])
            else:
                # Plump baked golden half-moon dome (lit from top-left)
                lit = (15.0 - x) * 0.11 + (4.2 - y) * 0.22
                if lit > 0.45:
                    c = pasty[5]
                elif lit > -0.15:
                    c = pasty[4]
                elif lit > -0.65:
                    c = pasty[3]
                else:
                    c = pasty[2]
                px(img, x, y, c)

    # End-pinch detail & two baker's steam slits in the golden dome
    px(img, 7, 4, pasty[3])
    px(img, 24, 4, pasty[2])
    # Steam vent 1
    px(img, 12, 3, pasty[1])
    px(img, 13, 4, pasty[1])
    px(img, 12, 4, pasty[5])
    # Steam vent 2
    px(img, 16, 3, pasty[1])
    px(img, 17, 4, pasty[1])
    px(img, 16, 4, pasty[4])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-heel-loaf-cradle", (32, 32), draw_heel_loaf_cradle()),
        ("fa-pewter-flagon-tub", (32, 32), draw_pewter_flagon_tub()),
        ("fa-covered-pasty-sled", (32, 16), draw_covered_pasty_sled()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()