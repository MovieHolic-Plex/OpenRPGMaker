import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE = {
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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(c) for shades in PALETTE.values() for c in shades}


def px(img: Image.Image, x: int, y: int, color: str | tuple[int, int, int, int] | None) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        if color is None:
            img.putpixel((x, y), (0, 0, 0, 0))
        elif isinstance(color, str):
            img.putpixel((x, y), hex_to_rgba(color))
        else:
            img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: str) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: str) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, color)


def rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, color: str) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=hex_to_rgba(color))


def put_row(img: Image.Image, x_start: int, y: int, colors: list[str | None]) -> None:
    for idx, c in enumerate(colors):
        px(img, x_start + idx, y, c)


def draw_twin_axle_cradle() -> Image.Image:
    random.seed(101)
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    W = PALETTE["wood"]
    DW = PALETTE["darkwood"]
    K = PALETTE["kuro"]
    S = PALETTE["steel"]
    CW = PALETTE["coolwhite"]
    WH = PALETTE["white"]
    SH0 = PALETTE["asphalt"][0]
    SH1 = PALETTE["pavement"][0]

    axles = [15, 32]

    # 1. Ground contact shadows (opaque dark ramp shades)
    hline(img, 5, 42, 16, SH0)
    hline(img, 6, 41, 17, SH1)
    rect(img, 4, 16, 10, 27, SH1)
    rect(img, 5, 16, 9, 27, SH0)
    rect(img, 37, 16, 43, 27, SH1)
    rect(img, 38, 16, 42, 27, SH0)
    hline(img, 3, 44, 28, SH0)
    px(img, 2, 28, SH1)
    px(img, 45, 28, SH1)
    hline(img, 5, 42, 29, SH1)
    for cx in axles:
        hline(img, cx - 2, cx + 2, 30, SH1)
        hline(img, cx - 1, cx + 1, 30, SH0)

    # 2. Rear stepped silver axle ends (behind back block, y=1..6)
    for cx in axles:
        hline(img, cx - 1, cx + 1, 1, S[0])
        put_row(img, cx - 2, 2, [S[0], CW[5], S[5], S[3], S[0]])
        put_row(img, cx - 2, 3, [S[0], S[6], S[4], S[2], S[0]])
        put_row(img, cx - 3, 4, [S[0], S[5], CW[5], S[6], S[4], S[2], S[0]])
        put_row(img, cx - 3, 5, [S[0], S[4], S[6], S[5], S[3], S[1], S[0]])
        put_row(img, cx - 4, 6, [K[0], K[4], K[5], K[4], K[3], K[3], K[2], K[1], K[0]])

    # 3. Back squat oak block (x=4..43, y=6..16)
    hline(img, 5, 42, 6, W[0])
    for y in range(7, 11):
        px(img, 4, y, W[0])
        px(img, 43, y, W[0])
        for x in range(5, 43):
            shade = W[5] if x < 34 else W[4]
            if x == 5:
                shade = W[6]
            elif (x + y * 3) % 11 == 0:
                shade = W[6] if x < 30 else W[5]
            elif (x * 2 + y) % 9 == 0:
                shade = W[4] if x < 34 else W[3]
            px(img, x, y, shade)
    # Wood knot on back block top
    px(img, 23, 8, W[3])
    px(img, 24, 8, W[4])
    px(img, 23, 9, W[6])
    # Top-front chamfer bevel (y=11)
    px(img, 4, 11, W[0])
    hline(img, 5, 34, 11, W[6])
    hline(img, 35, 42, 11, W[5])
    px(img, 43, 11, W[0])
    # Front face of back block (y=12..15)
    for y in range(12, 16):
        px(img, 4, y, W[0])
        px(img, 43, y, W[0])
        base_idx = 4 if y == 12 else (3 if y in (13, 14) else 2)
        for x in range(5, 43):
            idx = base_idx - (1 if x > 35 and base_idx > 1 else 0)
            if y == 14 and x in (9, 10, 22, 23, 24, 37, 38):
                idx = max(1, idx - 1)
            if y == 13 and x in (20, 21, 25):
                idx = min(5, idx + 1)
            px(img, x, y, W[idx])
    hline(img, 4, 43, 16, W[0])

    # Iron corner straps on back block
    for sx in (6, 40):
        hline(img, sx, sx + 1, 6, K[0])
        for y in range(7, 11):
            px(img, sx, y, K[5] if sx < 20 else K[4])
            px(img, sx + 1, y, K[4] if sx < 20 else K[3])
        px(img, sx, 11, K[6])
        px(img, sx + 1, 11, K[5])
        for y in range(12, 16):
            px(img, sx, y, K[3])
            px(img, sx + 1, y, K[2])
        px(img, sx, 13, S[5])
        hline(img, sx, sx + 1, 16, K[0])

    # Carved U-notches in back block
    for cx in axles:
        for y in range(7, 13):
            px(img, cx - 4, y, W[1] if y >= 10 else W[2])
            px(img, cx + 4, y, W[6] if y <= 10 else W[5])
        hline(img, cx - 3, cx + 3, 13, W[0])

    # 4. Low oak side cradle ties connecting back and front blocks
    for lx in (5, 38):
        for y in range(15, 18):
            px(img, lx, y, W[0])
            px(img, lx + 1, y, W[5] if y > 15 else W[2])
            px(img, lx + 2, y, W[4] if y > 15 else W[2])
            px(img, lx + 3, y, W[3] if y > 15 else W[1])
            px(img, lx + 4, y, W[0])

    # 5. Dark front squat oak block (x=3..44, y=17..27)
    hline(img, 4, 43, 17, DW[0])
    for y in range(18, 21):
        px(img, 3, y, DW[0])
        px(img, 44, y, DW[0])
        for x in range(4, 44):
            shade = DW[4] if x < 34 else DW[3]
            if x == 4:
                shade = DW[5]
            elif (x * 3 + y) % 8 == 0:
                shade = DW[5] if x < 32 else DW[4]
            elif (x + y * 2) % 7 == 0:
                shade = DW[3] if x < 34 else DW[2]
            px(img, x, y, shade)
    px(img, 23, 19, DW[2])
    px(img, 24, 19, DW[5])
    # Top-front bevel edge (y=21)
    px(img, 3, 21, DW[0])
    hline(img, 4, 33, 21, DW[5])
    hline(img, 34, 43, 21, DW[4])
    for gx in (7, 8, 21, 22, 23):
        px(img, gx, 21, W[3])
    px(img, 44, 21, DW[0])
    # Front vertical face of dark front block (y=22..26)
    for y in range(22, 27):
        px(img, 3, y, DW[0])
        px(img, 44, y, DW[0])
        base_idx = 3 if y == 22 else (2 if y in (23, 24) else 1)
        for x in range(4, 44):
            idx = base_idx - (1 if x > 36 and base_idx > 1 else 0)
            if y == 24 and x in (8, 9, 22, 23, 24, 25, 38, 39):
                idx = max(1, idx - 1)
            if y == 23 and x in (21, 22, 26):
                idx = min(4, idx + 1)
            px(img, x, y, DW[idx])
    hline(img, 3, 44, 27, DW[0])

    # Iron corner straps on dark front block
    for sx in (5, 41):
        hline(img, sx, sx + 1, 17, K[0])
        for y in range(18, 21):
            px(img, sx, y, K[4])
            px(img, sx + 1, y, K[3])
        px(img, sx, 21, K[5])
        px(img, sx + 1, 21, K[4])
        for y in range(22, 27):
            px(img, sx, y, K[2])
            px(img, sx + 1, y, K[1])
        px(img, sx, 24, S[4])
        hline(img, sx, sx + 1, 27, K[0])

    # Carved U-notches in dark front block
    for cx in axles:
        for y in range(18, 24):
            px(img, cx - 4, y, DW[1])
            px(img, cx + 4, y, DW[5] if y <= 21 else DW[4])
        hline(img, cx - 4, cx + 4, 24, DW[0])

    # 6. Two forged iron cart axles lying across both blocks (y=7..22)
    for cx in axles:
        for y in range(7, 21):
            glint = K[6] if y in (9, 10, 18, 19) else K[5]
            put_row(img, cx - 3, y, [K[0], glint, K[4], K[4], K[3], K[2], K[0]])

        # Forged spring-seat bolster flanges in middle span (y=13..16)
        px(img, cx - 4, 13, K[0])
        px(img, cx + 4, 13, K[0])
        put_row(img, cx - 4, 14, [K[0], K[6], K[5], K[4], K[4], K[3], K[2], K[5], K[0]])
        put_row(img, cx - 4, 15, [K[0], K[4], K[4], K[3], K[3], K[2], K[2], K[3], K[0]])
        put_row(img, cx - 4, 16, [K[0], K[0], K[2], K[2], K[2], K[1], K[1], K[0], K[0]])

        # Heavy forged iron front shoulder collar against dark front block (y=20..22, 11px wide)
        hline(img, cx - 4, cx + 4, 20, K[0])
        put_row(img, cx - 5, 21, [K[0], K[5], K[6], K[5], K[4], K[4], K[3], K[3], K[2], K[1], K[0]])
        put_row(img, cx - 5, 22, [K[0], K[3], K[4], K[3], K[2], K[2], K[2], K[1], K[1], K[1], K[0]])

        # 7. Stepped silver ends projecting past the dark front block (y=23..30)
        # Step 1: 9px wide bright turned silver journal (y=23..25)
        put_row(img, cx - 4, 23, [S[0], S[5], CW[5], WH[6], S[6], S[5], S[4], S[2], S[0]])
        put_row(img, cx - 4, 24, [S[0], S[4], S[6], CW[5], S[5], S[4], S[3], S[1], S[0]])
        put_row(img, cx - 4, 25, [S[0], S[2], S[4], S[5], S[4], S[3], S[2], S[1], S[0]])

        # Step 2: 7px wide medium turned silver spindle (y=26..27)
        put_row(img, cx - 3, 26, [S[0], S[5], WH[6], S[6], S[4], S[2], S[0]])
        put_row(img, cx - 3, 27, [S[0], S[3], CW[5], S[5], S[3], S[1], S[0]])

        # Step 3: 5px wide narrow silver end tip + 3/4 end cap (y=28..30)
        put_row(img, cx - 2, 28, [S[0], WH[6], S[6], S[3], S[0]])
        put_row(img, cx - 2, 29, [S[0], S[5], S[3], S[2], S[0]])
        hline(img, cx - 1, cx + 1, 30, S[0])

    return img


def draw_copper_watering_can() -> Image.Image:
    random.seed(202)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    C = PALETTE["orange"]  # ["#4a2028","#783420","#a85420","#d07a2c","#e8a448","#f6cc7c"]
    CD = PALETTE["brick"][0]  # "#2e1830" deepest interior pit shadow
    SH0 = PALETTE["asphalt"][0]
    SH1 = PALETTE["pavement"][0]

    # 1. Soft opaque contact shadow under copper vessel & spout base
    for y in range(26, 31):
        for x in range(6, 28):
            d = ((x - 17.5) / 9.2) ** 2 + ((y - 28.0) / 2.4) ** 2
            if d <= 1.0:
                px(img, x, y, SH0 if d < 0.58 else SH1)
    hline(img, 6, 9, 26, SH1)

    # 2. Two empty handle tabs on the back (right side x=25..30, upper y=9..14, lower y=19..24)
    for ty in (9, 19):
        put_row(img, 25, ty + 0, [C[0], C[0], C[0], C[0], C[0]])
        put_row(img, 25, ty + 1, [C[3], C[4], C[5], C[4], C[3], C[0]])
        put_row(img, 25, ty + 2, [C[2], C[3], C[0], C[3], C[2], C[0]])
        put_row(img, 25, ty + 3, [C[1], C[0], None, C[0], C[3], C[0]])
        put_row(img, 25, ty + 4, [C[1], C[2], C[0], C[3], C[1], C[0]])
        put_row(img, 25, ty + 5, [C[0], C[0], C[0], C[0], C[0]])

    # 3. Hammered copper body (3/4 cylindrical slightly flared pot, x=9..25, y=9..28)
    for y in range(9, 29):
        if y <= 24:
            x_left = 10 if y <= 15 else 9
            x_right = 25
            y_bot_curve = False
        else:
            dy = (y - 24.2) / 4.0
            span = math.sqrt(max(0.0, 1.0 - dy * dy))
            half_w = 8.4 * span
            cx_b = 17.0
            x_left = int(round(cx_b - half_w))
            x_right = int(round(cx_b + half_w))
            y_bot_curve = True
            if x_left > x_right:
                continue

        for x in range(x_left, x_right + 1):
            if x == x_left or x == x_right or y == 28:
                px(img, x, y, C[0])
                continue

            # Check if next row drops inward so bottom contour is fully outlined in C[0]
            if y >= 24:
                dy_next = (y + 1 - 24.2) / 4.0
                if dy_next >= 1.0:
                    px(img, x, y, C[0])
                    continue
                half_next = 8.4 * math.sqrt(max(0.0, 1.0 - dy_next * dy_next))
                nl = int(round(17.0 - half_next))
                nr = int(round(17.0 + half_next))
                if x < nl or x > nr:
                    px(img, x, y, C[0])
                    continue

            u = (x - 17.0) / 8.0
            if u < -0.68:
                s = 2
            elif u < -0.44:
                s = 4
            elif u < -0.10:
                s = 5
            elif u < 0.25:
                s = 3
            elif u < 0.60:
                s = 2
            else:
                s = 1

            if y_bot_curve and s == 5:
                s = 4

            # Staggered hammered copper planishing facets
            rc = (y - 10) // 2
            cx_cell = (x + (rc % 2) * 2) % 3
            cy_cell = (y - 10) % 2
            if cx_cell == 0 and cy_cell == 0:
                s = max(1, s - 1)
            elif cx_cell == 2 and cy_cell == 1:
                max_s = 3 if u > 0.42 else 5
                s = min(max_s, s + 1)

            px(img, x, y, C[s])

    # Rolled bottom chime groove & highlight bead
    for x in range(10, 25):
        y_chime = 27 if 12 <= x <= 22 else 26
        if img.getpixel((x, y_chime))[3] == 255 and img.getpixel((x, y_chime))[:3] != hex_to_rgb(C[0]):
            px(img, x, y_chime, C[4] if x < 17 else (C[3] if x < 21 else C[2]))
            px(img, x, y_chime - 1, C[1])

    # Riveted back-tab mounting plates on right side of body
    for ry in (10, 13, 20, 23):
        px(img, 24, ry, C[4])
    vline(img, 25, 10, 13, C[1])
    vline(img, 25, 20, 23, C[1])
    # Ensure empty tab holes stay crisp transparent
    px(img, 27, 12, None)
    px(img, 27, 22, None)

    # 4. Wide open 3/4 elliptical top mouth (cx=17.5, cy=9.2, rx=7.7, ry=4.0 -> y=5..13)
    cx_t, cy_t, rx_t, ry_t = 17.5, 9.2, 7.7, 4.0
    for y in range(5, 15):
        for x in range(9, 26):
            dx = (x - cx_t) / rx_t
            dy = (y - cy_t) / ry_t
            d = math.sqrt(dx * dx + dy * dy)
            if d <= 1.03:
                if d > 0.87:
                    # Outer edge of rolled top rim
                    if y >= 11 and 11 <= x <= 24:
                        px(img, x, y, C[4] if x < 18 else (C[3] if x < 22 else C[2]))
                        if y + 1 <= 15:
                            px(img, x, y + 1, C[1] if x >= 17 else C[2])
                    else:
                        px(img, x, y, C[0])
                elif d > 0.67:
                    # Rolled copper rim top surface
                    if x < 16:
                        px(img, x, y, C[5] if y >= 8 else C[4])
                    elif x < 21:
                        px(img, x, y, C[4] if y >= 10 else C[3])
                    else:
                        px(img, x, y, C[3] if y >= 10 else C[2])
                elif d > 0.54:
                    # Inner rim shadow outline framing the open mouth
                    px(img, x, y, C[0])
                else:
                    # Deep hollow copper interior (cast shadow on left, warm bounce on far-right wall)
                    if x <= 15 or (y <= 7 and x <= 18):
                        px(img, x, y, CD if x <= 14 else C[0])
                    elif x <= 18:
                        px(img, x, y, C[1])
                    elif x <= 21:
                        px(img, x, y, C[3] if (x == 20 and y == 9) else C[2])
                    else:
                        px(img, x, y, C[1])

    # Clean outer left/right rim connection pixels
    px(img, 10, 8, C[0])
    px(img, 10, 9, C[0])
    px(img, 10, 10, C[0])
    px(img, 25, 8, C[0])
    px(img, 25, 9, C[0])

    # 5. Rising copper spout with blunt unfinished open tip (left side, x=1..12, y=7..23)
    spout_rows: list[tuple[int, int, list[str]]] = [
        (2, 7, [C[0], C[0], C[0]]),
        (1, 8, [C[0], C[4], CD, CD, C[0]]),
        (1, 9, [C[0], C[3], C[5], C[5], C[4], C[0]]),
        (2, 10, [C[0], C[2], C[4], C[5], C[0]]),
        (2, 11, [C[0], C[1], C[3], C[5], C[4], C[0]]),
        (3, 12, [C[0], C[1], C[3], C[5], C[0]]),
        (3, 13, [C[0], C[1], C[3], C[5], C[4], C[0]]),
        (4, 14, [C[0], C[1], C[3], C[5], C[0]]),
        (4, 15, [C[0], C[1], C[3], C[4], C[5], C[0]]),
        (5, 16, [C[0], C[1], C[3], C[4], C[5]]),
        (5, 17, [C[0], C[1], C[2], C[4], C[5], C[1]]),
        (6, 18, [C[0], C[1], C[3], C[4], C[3], C[1]]),
        (6, 19, [C[0], C[1], C[2], C[4], C[3], C[1]]),
        (7, 20, [C[0], C[1], C[2], C[3], C[4], C[1]]),
        (7, 21, [C[0], C[1], C[2], C[3], C[2], C[1]]),
        (8, 22, [C[0], C[1], C[2], C[4], C[1]]),
        (8, 23, [C[0], C[0], C[1], C[1]]),
    ]
    for sx, sy, cols in spout_rows:
        put_row(img, sx, sy, cols)

    return img


def draw_ring_handle_sled() -> Image.Image:
    random.seed(303)
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    B = PALETTE["yellow"]  # ["#4a3020","#7a5420","#aa8024","#d4ac38","#ecd060","#f8eca0"]
    W = PALETTE["wood"]    # ["#1e1420","#33202a","#4a2e2c","#633f2e","#7e5536","#9b6f44","#b88c5c"]
    I = PALETTE["kuro"]    # ["#14121f","#201e30","#2f2e42","#414257","#575a6c","#727685","#949aa2","#b9bdbc"]
    SH0 = PALETTE["asphalt"][0]
    SH1 = PALETTE["pavement"][0]

    ring_centers = [12, 24, 36]

    # 1. Ground contact shadows under runners and sled frame
    hline(img, 6, 42, 29, SH0)
    px(img, 5, 29, SH1)
    px(img, 43, 29, SH1)
    hline(img, 9, 39, 30, SH1)
    hline(img, 4, 6, 27, SH1)
    hline(img, 42, 44, 27, SH1)
    hline(img, 12, 21, 25, SH0)
    hline(img, 27, 36, 25, SH0)

    # 2. Far (rear) iron runner upturned horns (3/4 offset depth, peaking at y=11)
    # Left far horn
    put_row(img, 4, 11, [I[0], I[0], I[0]])
    put_row(img, 4, 12, [I[0], I[5], I[4], I[0]])
    put_row(img, 4, 13, [I[0], I[4], I[0]])
    put_row(img, 5, 14, [I[0], I[4]])
    for y in range(15, 19):
        put_row(img, 5, y, [I[0], I[3]])
    vline(img, 6, 19, 21, I[0])

    # Right far horn
    put_row(img, 42, 11, [I[0], I[0], I[0]])
    put_row(img, 41, 12, [I[0], I[4], I[3], I[0]])
    put_row(img, 42, 13, [I[0], I[3], I[0]])
    put_row(img, 42, 14, [I[3], I[0]])
    for y in range(15, 19):
        put_row(img, 42, y, [I[2], I[0]])
    vline(img, 42, 19, 21, I[0])

    # 3. Slotted wooden rack bed inside the sled (x=7..41, y=13..21)
    hline(img, 8, 40, 13, W[0])
    for y in range(14, 18):
        px(img, 7, y, W[0])
        px(img, 41, y, W[0])
        for x in range(8, 41):
            shade = W[5] if x < 33 else W[4]
            if x == 8:
                shade = W[6]
            elif (x + y * 2) % 7 == 0:
                shade = W[4] if x < 33 else W[3]
            px(img, x, y, shade)

    # Carved dark wooden slots on top deck (y=14..16)
    for cx in ring_centers:
        for y in range(14, 17):
            px(img, cx - 4, y, W[1])
            for sx in range(cx - 3, cx + 3):
                px(img, sx, y, W[0] if y < 16 else W[1])
            px(img, cx + 3, y, W[4])
            px(img, cx + 4, y, W[5])

    # Raised wooden divider blocks between slots (x=17..19 and x=29..31)
    for dx in (17, 29):
        hline(img, dx, dx + 2, 13, W[0])
        put_row(img, dx, 14, [W[6], W[5], W[4]])
        put_row(img, dx, 15, [W[6], W[5], W[4]])
        put_row(img, dx, 16, [W[5], W[4], W[3]])
        put_row(img, dx, 17, [W[6], W[6], W[5]])

    # 4. Three thick brass ring handles standing upright in the wooden slots (y=3..16)
    # Open 3x3 transparent centers sit at y=7..9, clearly above the upturned runners (y=11..15)
    for cx in ring_centers:
        put_row(img, cx - 2, 3, [B[0], B[0], B[0], B[0], B[0]])
        put_row(img, cx - 3, 4, [B[0], B[4], B[5], B[5], B[4], B[3], B[0]])
        put_row(img, cx - 4, 5, [B[0], B[4], B[5], B[4], B[3], B[3], B[3], B[2], B[0]])
        put_row(img, cx - 5, 6, [B[0], B[4], B[5], B[3], B[0], B[0], B[0], B[3], B[2], B[1], B[0]])
        put_row(img, cx - 5, 7, [B[0], B[4], B[5], B[0], None, None, None, B[0], B[3], B[1], B[0]])
        put_row(img, cx - 5, 8, [B[0], B[4], B[3], B[0], None, None, None, B[0], B[2], B[1], B[0]])
        put_row(img, cx - 5, 9, [B[0], B[3], B[2], B[0], None, None, None, B[0], B[2], B[1], B[0]])
        put_row(img, cx - 5, 10, [B[0], B[3], B[2], B[3], B[0], B[0], B[0], B[2], B[1], B[1], B[0]])
        put_row(img, cx - 4, 11, [B[0], B[2], B[3], B[4], B[5], B[4], B[2], B[1], B[0]])
        put_row(img, cx - 3, 12, [B[0], B[2], B[3], B[3], B[2], B[1], B[0]])
        put_row(img, cx - 2, 13, [B[0], B[3], B[4], B[2], B[0]])
        put_row(img, cx - 3, 14, [B[0], B[3], B[4], B[3], B[2], B[1], B[0]])
        put_row(img, cx - 2, 15, [B[0], B[2], B[3], B[1], B[0]])
        put_row(img, cx - 2, 16, [B[0], B[1], B[2], B[1], B[0]])

    # Front lip of wooden slots overlapping bottom tangs of brass rings (y=17..21)
    for cx in ring_centers:
        hline(img, cx - 3, cx + 2, 17, W[6])
        px(img, cx + 3, 17, W[5])
    px(img, 7, 18, W[0])
    hline(img, 8, 32, 18, W[6])
    hline(img, 33, 40, 18, W[5])
    px(img, 41, 18, W[0])

    for y in range(19, 22):
        px(img, 7, y, W[0])
        px(img, 41, y, W[0])
        base_idx = 4 if y == 19 else (3 if y == 20 else 2)
        for x in range(8, 41):
            idx = base_idx - (1 if x > 34 and base_idx > 1 else 0)
            if x in (18, 30):
                idx = max(1, idx - 1)
            elif x in (19, 31) and y == 19:
                idx = min(5, idx + 1)
            px(img, x, y, W[idx])

    # 5. Low iron sled frame, stanchions, and upturned near runner
    # Iron sled side rail (x=6..42, y=22..24)
    px(img, 6, 22, I[0])
    hline(img, 7, 28, 22, I[5])
    hline(img, 29, 41, 22, I[4])
    px(img, 42, 22, I[0])

    px(img, 6, 23, I[0])
    hline(img, 7, 32, 23, I[3])
    hline(img, 33, 41, 23, I[2])
    px(img, 42, 23, I[0])
    for rx in (9, 18, 24, 30, 39):
        px(img, rx, 23, I[7] if rx < 32 else I[6])

    hline(img, 6, 42, 24, I[0])

    # Short forged iron sled knees/stanchions (y=25)
    for kx in (9, 23, 36):
        put_row(img, kx, 25, [I[0], I[4], I[3], I[0]])

    # Horizontal bottom near runner bar (x=7..41, y=26..28)
    hline(img, 8, 28, 26, I[6])
    hline(img, 29, 40, 26, I[5])
    for kx in (9, 23, 36):
        hline(img, kx + 1, kx + 2, 26, I[4])
    hline(img, 8, 31, 27, I[3])
    hline(img, 32, 40, 27, I[2])
    hline(img, 7, 41, 28, I[0])

    # Left upturned near runner horn + 3/4 nose tie-bar (x=1..8, y=13..28)
    put_row(img, 4, 13, [I[0], I[5]])
    put_row(img, 2, 14, [I[0], I[0], I[0], I[3], I[0]])
    put_row(img, 1, 15, [I[0], I[6], I[5], I[3], I[0]])
    put_row(img, 1, 16, [I[0], I[5], I[3], I[0], I[0]])
    put_row(img, 1, 17, [I[0], I[6], I[3], I[0]])
    put_row(img, 2, 18, [I[0], I[6], I[3], I[0]])
    put_row(img, 2, 19, [I[0], I[5], I[3], I[0]])
    put_row(img, 2, 20, [I[0], I[5], I[2], I[0]])
    put_row(img, 3, 21, [I[0], I[5], I[3], I[0]])
    put_row(img, 3, 22, [I[0], I[5], I[3], I[0]])
    put_row(img, 4, 23, [I[0], I[5], I[3], I[0]])
    put_row(img, 4, 24, [I[0], I[4], I[2], I[0]])
    put_row(img, 5, 25, [I[0], I[5], I[3], I[2]])
    put_row(img, 6, 26, [I[0], I[5], I[6]])
    put_row(img, 6, 27, [I[0], I[3], I[3]])
    put_row(img, 7, 28, [I[0], I[0]])

    # Right upturned near runner horn + 3/4 nose tie-bar (x=40..46, y=13..28)
    put_row(img, 43, 13, [I[4], I[0]])
    put_row(img, 42, 14, [I[0], I[3], I[0], I[0]])
    put_row(img, 43, 15, [I[0], I[5], I[4], I[0]])
    put_row(img, 43, 16, [I[0], I[0], I[4], I[0]])
    put_row(img, 44, 17, [I[0], I[4], I[0]])
    put_row(img, 43, 18, [I[0], I[4], I[2], I[0]])
    put_row(img, 43, 19, [I[0], I[4], I[2], I[0]])
    put_row(img, 43, 20, [I[0], I[4], I[2], I[0]])
    put_row(img, 42, 21, [I[0], I[4], I[2], I[0]])
    put_row(img, 42, 22, [I[0], I[4], I[2], I[0]])
    put_row(img, 41, 23, [I[0], I[4], I[2], I[0]])
    put_row(img, 41, 24, [I[0], I[3], I[1], I[0]])
    put_row(img, 40, 25, [I[2], I[3], I[2], I[0]])
    put_row(img, 40, 26, [I[4], I[3], I[0]])
    put_row(img, 40, 27, [I[2], I[1], I[0]])
    put_row(img, 40, 28, [I[0], I[0]])

    return img


def validate_sprite(sprite_id: str, img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-forge-twin-axle-cradle", (48, 32), draw_twin_axle_cradle()),
        ("fa-forge-copper-watering-can", (32, 32), draw_copper_watering_can()),
        ("fa-forge-ring-handle-sled", (48, 32), draw_ring_handle_sled()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()