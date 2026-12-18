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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


P = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for cols in P.values() for (r, g, b, _) in cols}


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put(img, x, y, col)


def vline(img: Image.Image, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put(img, x, y, col)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    d = ImageDraw.Draw(img)
    d.rectangle([min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)], fill=col)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int] = (32, 32)) -> None:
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


def draw_washbasin_stump() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    st = P["steel"]
    cw = P["coolwhite"]
    gl = P["glass"]
    ink = P["ink"]
    asp = P["asphalt"]
    ms = P["moss"]

    # Opaque ground contact shadow beneath the two stump halves and central split
    for y in range(26, 31):
        for x in range(2, 30):
            dx_l = (x - 8.5) / 7.5
            dx_r = (x - 22.5) / 7.5
            dy = (y - 28.0) / 2.6
            in_l = (dx_l * dx_l + dy * dy) <= 1.0
            in_r = (dx_r * dx_r + dy * dy) <= 1.0
            in_mid = 12 <= x <= 19 and 26 <= y <= 29
            if in_l or in_r or in_mid:
                put(img, x, y, asp[0] if y == 30 else ink[0])

    # Deep dark hollow recess behind the front split
    for y in range(18, 28):
        hline(img, 12, 19, y, dw[0])
    for y in range(20, 27):
        hline(img, 14, 17, y, ink[0])

    # Left stump half: jagged peaks on left shoulder + flaring dark bark root base
    left_top_peaks = {
        3: 12,
        4: 7,
        5: 5,
        6: 3,
        7: 6,
        8: 4,
        9: 7,
        10: 5,
        11: 8,
        12: 11,
        13: 18,
    }
    left_bottom = {
        2: (25, 28),
        3: (12, 29),
        4: (7, 29),
        5: (5, 28),
        6: (3, 28),
        7: (6, 28),
        8: (4, 29),
        9: (7, 29),
        10: (5, 29),
        11: (8, 28),
        12: (11, 28),
        13: (19, 27),
    }

    for x, (y0, y1) in left_bottom.items():
        for y in range(y0, y1 + 1):
            if x == 2:
                col = dw[0] if (y in (y0, y1)) else dw[3]
            elif y == y0 or y == y1 or (x == 3 and y >= 13):
                col = dw[0]
            else:
                if y <= left_top_peaks.get(x, 12) + 3 and x in (4, 5, 6, 7, 8, 9, 10):
                    col = cd[4] if (x % 2 == 0) else cd[3]
                else:
                    if x in (4, 5):
                        col = dw[5] if (y % 4 != 0) else dw[4]
                    elif x in (6, 7):
                        col = dw[4] if (y % 5 != 1) else dw[2]
                    elif x in (8, 9):
                        col = dw[3] if (y % 3 != 0) else dw[1]
                    elif x in (10, 11):
                        col = dw[2] if (y % 4 != 2) else dw[1]
                    else:
                        col = wd[1] if (y % 2 == 0) else dw[1]
            put(img, x, y, col)

    jagged_left_split = {19: 13, 20: 14, 21: 13, 22: 12, 23: 13, 24: 13, 25: 12, 26: 12, 27: 12, 28: 11}
    for y, xr in jagged_left_split.items():
        put(img, xr - 1, y, wd[2])
        put(img, xr, y, dw[0])

    # Right stump half: jagged peaks on right shoulder + lit inner split wood + shaded outer bark
    right_top_peaks = {
        18: 18,
        19: 11,
        20: 8,
        21: 4,
        22: 7,
        23: 5,
        24: 8,
        25: 3,
        26: 6,
        27: 8,
        28: 13,
    }
    right_bottom = {
        18: (19, 27),
        19: (11, 28),
        20: (8, 29),
        21: (4, 29),
        22: (7, 29),
        23: (5, 28),
        24: (8, 28),
        25: (3, 28),
        26: (6, 29),
        27: (8, 29),
        28: (13, 29),
        29: (25, 28),
    }

    for x, (y0, y1) in right_bottom.items():
        for y in range(y0, y1 + 1):
            if x == 29:
                col = dw[0]
            elif y == y0 or y == y1 or (x == 28 and y >= 14):
                col = dw[0]
            else:
                if y <= right_top_peaks.get(x, 12) + 3 and x in (21, 22, 23, 24, 25, 26):
                    col = cd[3] if (x % 2 == 1) else cd[2]
                else:
                    if x in (19, 20):
                        col = cd[4] if (x == 19 and y % 3 != 0) else wd[4]
                    elif x in (21, 22):
                        col = dw[4] if (y % 4 == 1) else dw[3]
                    elif x in (23, 24):
                        col = dw[2] if (y % 3 != 0) else dw[1]
                    else:
                        col = dw[1] if (y % 4 != 0) else dw[2]
            put(img, x, y, col)

    jagged_right_split = {19: 18, 20: 17, 21: 18, 22: 19, 23: 18, 24: 17, 25: 18, 26: 19, 27: 19, 28: 20}
    for y, xl in jagged_right_split.items():
        put(img, xl, y, wd[0])
        put(img, xl + 1, y, cd[4] if y < 25 else cd[3])
        put(img, xl + 2, y, wd[4] if (y % 2 == 0) else cd[2])

    # Carve out deep front split gap below the wedged tin washbasin
    for y in range(20, 29):
        xl_edge = jagged_left_split[y]
        xr_edge = jagged_right_split[y]
        for x in range(xl_edge + 1, xr_edge):
            if y >= 27:
                put(img, x, y, asp[0])
            elif y >= 24:
                put(img, x, y, ink[0])
            else:
                put(img, x, y, dw[0] if x in (xl_edge + 1, xr_edge - 1) else ink[0])

    # Woodland moss detail near base roots
    put(img, 4, 26, ms[3])
    put(img, 5, 26, ms[4])
    put(img, 5, 27, ms[2])
    put(img, 24, 27, ms[1])
    put(img, 25, 27, ms[2])

    # Bright tin washbasin wedged between the two halves
    cx, cy_top = 15.5, 11.2
    rx_outer, ry_outer = 9.6, 5.2
    for y in range(12, 21):
        t = (y - 12.0) / 8.0
        half_w = 8.6 - 2.4 * (t * t)
        for x in range(int(math.ceil(cx - half_w)), int(math.floor(cx + half_w)) + 1):
            nx = (x - cx) / max(half_w, 1.0)
            y_bot = 17.8 + 2.3 * math.sqrt(max(0.0, 1.0 - nx * nx))
            if y <= y_bot:
                is_bottom_edge = (y + 1 > y_bot) or abs(nx) > 0.88
                if is_bottom_edge:
                    put(img, x, y, st[0])
                else:
                    if nx < -0.55:
                        col = st[5]
                    elif nx < -0.20:
                        col = cw[5] if y <= 16 else cw[4]
                    elif nx < 0.15:
                        col = st[6]
                    elif nx < 0.48:
                        col = st[4]
                    elif nx < 0.75:
                        col = st[3]
                    else:
                        col = st[2]
                    put(img, x, y, col)

    # Top 3/4 oval rolled tin rim + oval water surface
    for y in range(5, 18):
        for x in range(5, 27):
            dx = (x - cx) / rx_outer
            dy = (y - cy_top) / ry_outer
            d = math.sqrt(dx * dx + dy * dy)
            if d <= 1.03:
                if d >= 0.90:
                    put(img, x, y, st[0] if (dx > 0.2 or dy > 0.2) else st[1])
                elif d >= 0.74:
                    angle_light = -dx * 0.7 - dy * 0.7
                    if angle_light > 0.35:
                        put(img, x, y, cw[5])
                    elif angle_light > -0.1:
                        put(img, x, y, st[6])
                    elif angle_light > -0.45:
                        put(img, x, y, st[5])
                    else:
                        put(img, x, y, st[3])
                else:
                    wdx = (x - cx) / 7.3
                    wdy = (y - (cy_top + 0.85)) / 3.7
                    wd_dist = math.sqrt(wdx * wdx + wdy * wdy)
                    if wd_dist <= 1.0 and y >= 8:
                        if wd_dist > 0.85 and (wdx < 0.2 and wdy < 0.1):
                            put(img, x, y, gl[2])
                        elif wdx + wdy < -0.45:
                            put(img, x, y, gl[3])
                        elif wdx + wdy < 0.25:
                            put(img, x, y, gl[4])
                        else:
                            put(img, x, y, gl[5])
                    else:
                        if dx < -0.25:
                            put(img, x, y, st[2])
                        elif dx < 0.15:
                            put(img, x, y, st[4])
                        elif dx < 0.55:
                            put(img, x, y, st[6])
                        else:
                            put(img, x, y, cw[4])

    # Specular water surface ripples
    hline(img, 11, 14, 10, gl[6])
    put(img, 12, 10, cw[5])
    put(img, 10, 11, gl[6])
    hline(img, 15, 19, 13, gl[6])
    put(img, 17, 13, cw[5])
    put(img, 20, 12, gl[6])

    # Tin side handles resting against the stump shoulders
    rect(img, 5, 10, 6, 12, st[0])
    put(img, 5, 11, cw[5])
    put(img, 6, 11, st[5])
    rect(img, 25, 10, 26, 12, st[0])
    put(img, 25, 11, st[4])
    put(img, 26, 11, st[2])

    # Overlapping front stump splinters wedging the tin basin tightly
    vline(img, 6, 13, 16, dw[0])
    vline(img, 5, 13, 17, dw[4])
    put(img, 7, 15, dw[0])
    put(img, 6, 15, cd[3])
    vline(img, 25, 13, 16, dw[0])
    vline(img, 26, 13, 17, dw[2])
    put(img, 24, 15, dw[0])
    put(img, 25, 15, wd[2])

    return img


def draw_single_lantern(img: Image.Image, cx_l: float) -> None:
    ak = P["aka"]
    og = P["orange"]
    yl = P["yellow"]
    cr = P["cream"]

    x_left = int(round(cx_l - 4.5))
    x_right = x_left + 9

    # Squat amber glass globe (y=12..23)
    for y in range(12, 24):
        if y in (12, 13, 22, 23):
            gx0, gx1 = x_left + 1, x_right - 1
        else:
            gx0, gx1 = x_left, x_right
        for x in range(gx0, gx1 + 1):
            is_border = (x == gx0 or x == gx1 or y == 12 or y == 23)
            if is_border:
                put(img, x, y, og[0])
            else:
                dx = (x - (cx_l - 0.3)) / 4.2
                dy = (y - 18.0) / 4.8
                dist = math.sqrt(dx * dx + dy * dy)
                if abs(x - cx_l) <= 0.8 and 16 <= y <= 19:
                    col = cr[6] if y <= 17 else yl[5]
                elif dist < 0.44:
                    col = yl[5]
                elif dist < 0.68:
                    col = yl[4]
                elif dist < 0.88:
                    col = og[4]
                elif dx + dy < 0.2:
                    col = og[3]
                else:
                    col = og[2]
                put(img, x, y, col)

    # Vertical wick burner base & protective wire guard ribs so each globe reads as a lantern
    bx = int(round(cx_l - 0.5))
    put(img, bx, 20, og[2])
    put(img, bx + 1, 20, og[1])
    put(img, bx, 21, ak[2])
    put(img, bx + 1, 21, ak[1])
    put(img, x_left + 2, 14, cr[5])
    put(img, x_left + 1, 15, cr[5])
    for y in range(13, 22):
        put(img, x_left + 2, y, cr[5] if y in (14, 15) else og[3])
        put(img, x_right - 2, y, og[1])

    # Copper base collar seated inside carrier well
    for x in range(x_left + 1, x_right):
        nx = (x - cx_l) / 4.0
        if x in (x_left + 1, x_right - 1):
            put(img, x, 22, ak[0])
            put(img, x, 23, ak[0])
        else:
            put(img, x, 22, ak[5] if nx < -0.2 else (ak[3] if nx < 0.3 else ak[1]))
            put(img, x, 23, ak[1])

    # Flat copper cap (wide flat disc in 3/4 view: y=8..12)
    for y in range(8, 13):
        for x in range(x_left, x_right + 1):
            dx = (x - cx_l) / 5.1
            dy = (y - 10.0) / 2.4
            d = math.sqrt(dx * dx + dy * dy)
            if d <= 1.05:
                if y == 12:
                    if x in (x_left, x_right):
                        put(img, x, y, ak[0])
                    elif dx < -0.2:
                        put(img, x, y, ak[4])
                    elif dx < 0.3:
                        put(img, x, y, ak[2])
                    else:
                        put(img, x, y, ak[0])
                elif d >= 0.84 or (y == 8 and abs(dx) > 0.55):
                    put(img, x, y, ak[0])
                else:
                    light = -dx * 0.65 - dy * 0.55
                    if light > 0.30:
                        col = ak[6]
                    elif light > 0.0:
                        col = ak[5]
                    elif light > -0.30:
                        col = ak[4]
                    else:
                        col = ak[2]
                    put(img, x, y, col)

    # Low flat center vent button on the copper cap
    put(img, bx, 9, ak[7])
    put(img, bx + 1, 9, ak[4])
    put(img, bx, 10, ak[3])
    put(img, bx + 1, 10, ak[1])


def draw_lantern_cradle() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    dw = P["darkwood"]
    wd = P["wood"]
    ak = P["aka"]
    ink = P["ink"]
    asp = P["asphalt"]

    # Ground contact shadow
    for y in range(27, 31):
        x_pad = 4 if y == 30 else (3 if y == 29 else 2)
        for x in range(x_pad, 32 - x_pad):
            put(img, x, y, asp[0] if y == 30 else ink[0])

    # Back rim and dark tray interior of bentwood carrier
    rect(img, 3, 14, 28, 26, dw[0])
    hline(img, 4, 27, 13, dw[0])
    hline(img, 4, 27, 14, dw[3])
    rect(img, 4, 15, 27, 25, dw[1])

    # Curved bentwood outer end hoops
    for y in range(14, 28):
        if y in (14, 27):
            put(img, 3, y, dw[0])
            put(img, 4, y, dw[0])
        else:
            put(img, 2, y, dw[0])
            put(img, 3, y, dw[5] if y < 19 else dw[4])
            put(img, 4, y, dw[3] if y < 22 else dw[2])
        if y in (14, 27):
            put(img, 27, y, dw[0])
            put(img, 28, y, dw[0])
        else:
            put(img, 29, y, dw[0])
            put(img, 28, y, dw[2] if y < 19 else dw[1])
            put(img, 27, y, dw[3] if y < 18 else dw[2])

    # Two squat amber lanterns sitting side by side
    draw_single_lantern(img, 8.5)
    draw_single_lantern(img, 22.5)

    # Central wooden divider partition between the two lanterns
    for y in range(9, 27):
        put(img, 14, y, dw[0] if y < 13 else wd[3])
        put(img, 15, y, dw[4] if y < 16 else dw[3])
        put(img, 16, y, dw[3] if y < 16 else dw[2])
        put(img, 17, y, dw[0] if y < 13 else wd[2])
    for y in range(16, 20):
        put(img, 14, y, wd[5])
        put(img, 17, y, wd[4])

    # One stout bentwood handle rising cleanly between the flat copper caps
    for y in range(2, 10):
        for x in range(12, 20):
            if y in (2, 9) and x in (12, 19):
                continue
            if 14 <= x <= 17 and 5 <= y <= 6:
                img.putpixel((x, y), (0, 0, 0, 0))
                continue

            is_top_out = (y == 2) or (y == 3 and x in (12, 19))
            is_side_out = x in (12, 19) or (y == 9 and x in (13, 18))
            is_hole_border = (
                (y == 4 and 14 <= x <= 17)
                or (y == 7 and 14 <= x <= 17)
                or (y in (5, 6) and x in (13, 18))
            )

            if is_top_out or is_side_out or is_hole_border:
                if y == 3 and 13 <= x <= 17:
                    put(img, x, y, wd[5])
                else:
                    put(img, x, y, dw[0])
            else:
                if y == 3:
                    put(img, x, y, wd[5] if x <= 16 else dw[5])
                elif x <= 15:
                    put(img, x, y, dw[4])
                else:
                    put(img, x, y, dw[3])

    hline(img, 13, 17, 3, wd[5])
    put(img, 18, 3, dw[4])
    hline(img, 14, 17, 8, dw[4])

    # Front bentwood cradle rail wrapping across lower portion of lanterns
    for x in range(2, 30):
        if 5 <= x <= 12 or 19 <= x <= 26:
            y_rim = 24
        elif 14 <= x <= 17:
            y_rim = 22
        else:
            y_rim = 23

        y_bot = 27 if x in (2, 29) else 28
        for y in range(y_rim, y_bot + 1):
            if y == y_rim or y == y_bot or x in (2, 29):
                put(img, x, y, dw[0])
            elif y == y_rim + 1:
                if 6 <= x <= 11 or 20 <= x <= 25:
                    put(img, x, y, wd[5] if x < 16 else wd[4])
                elif x < 16:
                    put(img, x, y, dw[5])
                else:
                    put(img, x, y, dw[4])
            elif y == y_rim + 2:
                put(img, x, y, dw[3] if x < 18 else dw[2])
            else:
                put(img, x, y, dw[2] if x < 15 else dw[1])

    # Copper pins on bentwood frame corners and center post
    put(img, 4, 25, ak[6])
    put(img, 15, 24, ak[6])
    put(img, 16, 24, ak[4])
    put(img, 27, 25, ak[4])

    return img


def draw_bread_ring_tin() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    bl = P["blue"]
    tl = P["tile"]
    fw = P["floorwood"]
    og = P["orange"]
    cr = P["cream"]
    ink = P["ink"]
    asp = P["asphalt"]

    # Ground contact shadow beneath flat travel tin
    for y in range(25, 31):
        for x in range(3, 29):
            dx = (x - 15.5) / 13.2
            dy = (y - 26.8) / 3.8
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, asp[0] if y >= 29 else ink[0])

    # Circular blue lid leaning against the back of the tin
    lid_cx, lid_cy = 15.5, 8.2
    lid_rx, lid_ry = 9.6, 7.0
    for y in range(1, 15):
        for x in range(6, 26):
            dx_b = (x - (lid_cx - 0.5)) / lid_rx
            dy_b = (y - (lid_cy - 0.6)) / lid_ry
            db = math.sqrt(dx_b * dx_b + dy_b * dy_b)
            if db <= 1.0:
                if db >= 0.86:
                    put(img, x, y, bl[0])
                else:
                    put(img, x, y, tl[6] if (dx_b + dy_b < -0.2) else bl[4])

    for y in range(2, 16):
        for x in range(6, 26):
            dx = (x - lid_cx) / lid_rx
            dy = (y - lid_cy) / lid_ry
            d = math.sqrt(dx * dx + dy * dy)
            if d <= 1.0:
                if d >= 0.89:
                    put(img, x, y, bl[0])
                elif d >= 0.75:
                    put(img, x, y, bl[5] if (dx + dy < 0.0) else bl[3])
                elif d >= 0.64:
                    put(img, x, y, bl[1] if (dx + dy < 0.1) else bl[4])
                else:
                    if y >= 10:
                        col = bl[1]
                    elif -0.35 <= (dx * 0.8 + dy * 0.6) <= 0.10:
                        col = bl[4]
                    elif dx + dy < -0.35:
                        col = bl[3]
                    else:
                        col = bl[2]
                    put(img, x, y, col)

    # Flat blue travel tin pan lying uncovered around the loaf
    tin_cx, tin_cy = 15.5, 17.6
    tin_rx, tin_ry = 13.6, 6.8
    wall_h = 4

    for y in range(10, 26):
        for x in range(2, 30):
            dx = (x - tin_cx) / tin_rx
            dy = (y - tin_cy) / tin_ry
            d = math.sqrt(dx * dx + dy * dy)
            if d <= 1.02:
                if d >= 0.91:
                    put(img, x, y, bl[0])
                elif d >= 0.80:
                    put(img, x, y, bl[5] if (dx + dy < -0.1) else bl[3])
                else:
                    if dy < -0.45 and dx < 0.2:
                        put(img, x, y, bl[1])
                    elif dx > 0.45:
                        put(img, x, y, tl[4])
                    else:
                        put(img, x, y, bl[1] if ((x + y) % 5 == 0) else tl[1])

    # Single large golden-brown ring loaf resting inside the flat blue tin
    loaf_cx, loaf_cy = 15.5, 17.2
    outer_rx, outer_ry = 10.6, 6.2
    hole_rx, hole_ry = 3.2, 1.9

    for y in range(10, 25):
        for x in range(4, 27):
            dx_o = (x - loaf_cx) / outer_rx
            dy_o = (y - loaf_cy) / outer_ry
            r_o = math.sqrt(dx_o * dx_o + dy_o * dy_o)

            dx_h = (x - loaf_cx) / hole_rx
            dy_h = (y - (loaf_cy + 0.2)) / hole_ry
            r_h = math.sqrt(dx_h * dx_h + dy_h * dy_h)

            if r_o <= 1.02 and r_h >= 0.88:
                if r_o >= 0.91 or r_h <= 1.05:
                    put(img, x, y, fw[0])
                else:
                    ang = math.atan2(y - loaf_cy, x - loaf_cx)
                    cos_a, sin_a = math.cos(ang), math.sin(ang)
                    r_inner_px = 1.0 / math.sqrt((cos_a / hole_rx) ** 2 + (sin_a / hole_ry) ** 2)
                    r_outer_px = 1.0 / math.sqrt((cos_a / outer_rx) ** 2 + (sin_a / outer_ry) ** 2)
                    r_px = math.sqrt((x - loaf_cx) ** 2 + (y - loaf_cy) ** 2)
                    u = (r_px - r_inner_px) / max(0.5, (r_outer_px - r_inner_px))
                    u = max(0.0, min(1.0, u))

                    tube_nx = math.cos(math.pi * (1.0 - u)) * (-cos_a)
                    tube_ny = math.cos(math.pi * (1.0 - u)) * (-sin_a)
                    tube_nz = math.sin(math.pi * u)

                    illum = -0.50 * (-tube_nx) - 0.55 * (-tube_ny) + 0.72 * tube_nz
                    global_bias = -0.18 * dx_o - 0.20 * dy_o
                    score = illum + global_bias

                    if score > 0.72:
                        col = fw[5]
                    elif score > 0.52:
                        col = og[4]
                    elif score > 0.30:
                        col = fw[4]
                    elif score > 0.08:
                        col = fw[3]
                    elif score > -0.15:
                        col = fw[2]
                    else:
                        col = fw[1]
                    put(img, x, y, col)

    # Ring loaf center hole showing shaded inner crust wall and dark blue tin floor
    for x in range(13, 19):
        if x in (14, 15, 16, 17):
            put(img, x, 15, fw[0])
            put(img, x, 16, fw[1] if x < 16 else fw[2])
            put(img, x, 17, bl[1] if x > 14 else bl[0])
            put(img, x, 18, bl[0])
    put(img, 13, 16, fw[0])
    put(img, 18, 16, fw[0])
    put(img, 13, 17, fw[0])
    put(img, 18, 17, fw[0])

    # Diagonal score slashes across the golden crust
    slashes = [
        [(9, 13), (10, 12), (11, 12)],
        [(15, 11), (16, 11), (17, 12)],
        [(21, 13), (22, 14), (23, 15)],
        [(7, 18), (8, 17), (9, 17)],
        [(20, 20), (21, 19), (22, 19)],
        [(11, 21), (12, 20), (13, 20)],
    ]
    for pts in slashes:
        for i, (sx, sy) in enumerate(pts):
            put(img, sx, sy, cr[5] if i == 1 else cr[4])
            put(img, sx, sy + 1, fw[2])

    put(img, 8, 15, cr[5])
    put(img, 13, 12, cr[5])
    put(img, 19, 13, cr[4])

    # Shallow front tin wall and front rim featuring a U-shaped finger notch
    for x in range(2, 30):
        dx = (x - tin_cx) / tin_rx
        if abs(dx) <= 1.0:
            y_rim_f = tin_cy + tin_ry * math.sqrt(max(0.0, 1.0 - dx * dx))
            y_rim = int(round(y_rim_f))
            y_bot = y_rim + wall_h - (1 if abs(dx) > 0.82 else 0)

            notch_depth = 0
            if x in (13, 18):
                notch_depth = 1
            elif x in (14, 17):
                notch_depth = 2
            elif x in (15, 16):
                notch_depth = 3

            y_actual_rim = y_rim + notch_depth

            for yn in range(y_rim - 1, y_actual_rim):
                if 13 <= x <= 18 and yn >= 22:
                    if yn == y_actual_rim - 1:
                        put(img, x, yn, fw[2] if x < 16 else fw[1])
                    else:
                        put(img, x, yn, fw[3] if x < 16 else fw[2])

            for y in range(y_actual_rim, y_bot + 1):
                if y == y_bot or x in (2, 29):
                    put(img, x, y, bl[0])
                elif y == y_actual_rim:
                    if 13 <= x <= 18:
                        put(img, x, y, tl[6] if x <= 16 else bl[5])
                    elif dx < -0.55:
                        put(img, x, y, bl[5])
                    elif dx < 0.15:
                        put(img, x, y, tl[6])
                    elif dx < 0.60:
                        put(img, x, y, bl[4])
                    else:
                        put(img, x, y, bl[3])
                else:
                    if y == y_actual_rim + 1 and 13 <= x <= 18:
                        put(img, x, y, bl[3] if x <= 16 else bl[2])
                    elif dx < -0.45:
                        put(img, x, y, bl[4] if y == y_actual_rim + 1 else bl[3])
                    elif dx < 0.15:
                        put(img, x, y, bl[3] if y < y_bot - 1 else bl[2])
                    elif dx < 0.60:
                        put(img, x, y, bl[2])
                    else:
                        put(img, x, y, bl[1])

            if x == 13:
                put(img, 12, y_rim + 1, bl[0])
                put(img, 13, y_rim, bl[0])
            elif x == 18:
                put(img, 19, y_rim + 1, tl[6])
                put(img, 18, y_rim, bl[0])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Missing output directory argument")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-camp-washbasin-stump": draw_washbasin_stump(),
        "fa-trail-lantern-cradle": draw_lantern_cradle(),
        "fa-camp-bread-ring-tin": draw_bread_ring_tin(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()