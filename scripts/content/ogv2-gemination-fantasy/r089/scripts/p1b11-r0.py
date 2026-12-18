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


P = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGBS = {
    (c[0], c[1], c[2]) for cols in P.values() for c in cols
}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), (0, 0, 0, 0) if color is None else color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_grid(img, x0, y0, rows, token_map, skip_transparent=True):
    for dy, row in enumerate(rows):
        tokens = row.split()
        for dx, tok in enumerate(tokens):
            if tok == ".":
                if not skip_transparent:
                    px(img, x0 + dx, y0 + dy, None)
            else:
                px(img, x0 + dx, y0 + dy, token_map[tok])


def draw_sea_trunk():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    B = P["blue"]
    C = P["cream"]
    Y = P["yellow"]
    W = P["wood"]
    S = P["steel"]
    INK = P["ink"]

    # 1. Soft opaque contact shadow
    hline(img, 4, 27, 45, INK[1])
    hline(img, 5, 26, 45, INK[0])
    hline(img, 6, 25, 46, INK[1])
    hline(img, 8, 23, 46, INK[0])

    # 2. Upright blue travel trunk - top lid plane (y=9..20, ~35% of trunk height)
    hline(img, 6, 25, 9, B[0])
    px(img, 5, 10, B[0])
    px(img, 26, 10, B[0])
    vline(img, 4, 11, 43, B[0])
    vline(img, 27, 11, 43, B[0])
    hline(img, 5, 26, 44, B[0])
    px(img, 5, 43, B[0])
    px(img, 26, 43, B[0])

    hline(img, 6, 11, 10, B[5])
    hline(img, 12, 20, 10, B[4])
    hline(img, 21, 25, 10, B[3])

    for y in range(11, 20):
        for x in range(5, 27):
            if x == 5:
                col = B[4] if y < 17 else B[3]
            elif x == 26:
                col = B[1]
            elif x + y < 29:
                col = B[4] if (x < 9 and y < 14) else B[3]
            elif x < 21:
                col = B[3] if y < 17 else B[2]
            else:
                col = B[2]
            px(img, x, y, col)

    # Subtle lid plank detail & cast shadow under shell handle
    hline(img, 6, 25, 14, B[2])
    hline(img, 6, 11, 15, B[4])
    hline(img, 11, 23, 15, B[1])
    hline(img, 19, 23, 16, B[1])

    # Front top-plane bevel highlight
    hline(img, 5, 13, 20, B[5])
    hline(img, 14, 21, 20, B[4])
    hline(img, 22, 26, 20, B[3])

    # Lid overhang lip (y=21..23)
    hline(img, 5, 13, 21, B[4])
    hline(img, 14, 21, 21, B[3])
    hline(img, 22, 26, 21, B[2])
    hline(img, 5, 13, 22, B[3])
    hline(img, 14, 21, 22, B[2])
    hline(img, 22, 26, 22, B[1])
    hline(img, 5, 26, 23, B[0])

    # 3. Front face framing and recessed blue panels (y=24..43)
    rect(img, 5, 24, 26, 42, B[2])
    hline(img, 5, 26, 24, B[1])
    hline(img, 6, 25, 43, B[1])

    # Left and right stiles
    vline(img, 5, 25, 34, B[4])
    vline(img, 5, 35, 42, B[3])
    vline(img, 6, 25, 42, B[3])
    vline(img, 25, 25, 42, B[2])
    vline(img, 26, 25, 42, B[1])

    # Horizontal mid-rail and bottom rail
    hline(img, 6, 12, 33, B[3])
    hline(img, 19, 25, 33, B[2])
    hline(img, 6, 25, 34, B[1])
    hline(img, 6, 12, 42, B[3])
    hline(img, 19, 25, 42, B[2])

    # Four recessed blue chest panels
    # Left upper (x=7..11, y=26..32)
    rect(img, 7, 26, 11, 32, B[3])
    hline(img, 7, 11, 26, B[1])
    vline(img, 7, 26, 31, B[1])
    hline(img, 8, 11, 29, B[2])
    hline(img, 8, 11, 32, B[4])
    px(img, 8, 27, B[4])

    # Left lower (x=7..11, y=35..41)
    rect(img, 7, 35, 11, 41, B[2])
    hline(img, 7, 11, 35, B[1])
    vline(img, 7, 35, 40, B[1])
    hline(img, 8, 10, 36, B[3])
    hline(img, 8, 11, 41, B[3])

    # Right upper (x=20..24, y=26..32)
    rect(img, 20, 26, 24, 32, B[2])
    hline(img, 20, 24, 26, B[1])
    vline(img, 20, 26, 31, B[1])
    hline(img, 21, 24, 29, B[1])
    hline(img, 21, 24, 32, B[3])

    # Right lower (x=20..24, y=35..41)
    rect(img, 20, 35, 24, 41, B[1])
    hline(img, 20, 24, 35, B[0])
    vline(img, 20, 35, 40, B[0])
    hline(img, 21, 23, 36, B[2])
    hline(img, 21, 24, 41, B[2])

    # Small chest frame studs
    px(img, 5, 29, B[5])
    px(img, 5, 38, B[4])
    px(img, 25, 29, B[3])
    px(img, 25, 38, B[2])

    # 4. Single broad leather strap down the front (x=12..19, y=16..44)
    vline(img, 20, 16, 43, B[1])
    px(img, 20, 23, B[0])
    hline(img, 12, 19, 16, W[0])
    vline(img, 12, 16, 44, W[0])
    vline(img, 19, 16, 44, W[0])
    hline(img, 12, 19, 44, W[0])

    # Top-plane strap portion (y=17..20)
    for y in range(17, 20):
        px(img, 13, y, W[6])
        hline(img, 14, 16, y, W[5])
        hline(img, 17, 18, y, W[4])
    hline(img, 13, 16, 20, W[6])
    hline(img, 17, 18, 20, W[5])

    # Front-face strap portion (y=21..43)
    for y in range(21, 44):
        px(img, 13, y, W[5] if y < 36 else W[4])
        hline(img, 14, 15, y, W[4] if y < 35 else W[3])
        hline(img, 16, 17, y, W[3] if y < 35 else W[2])
        px(img, 18, y, W[2])
        if y in (22, 25, 33, 35, 37, 39, 41):
            px(img, 13, y, W[6])
            px(img, 18, y, W[4])

    # Lid lip fold across leather strap
    hline(img, 13, 18, 23, W[1])
    hline(img, 13, 17, 24, W[5])

    # Iron/steel clasp buckle on the broad strap (y=26..31)
    hline(img, 12, 19, 26, S[0])
    hline(img, 12, 19, 31, S[0])
    vline(img, 11, 27, 30, S[0])
    vline(img, 20, 27, 30, S[0])
    hline(img, 12, 18, 27, S[5])
    px(img, 12, 27, S[6])
    px(img, 19, 27, S[4])
    vline(img, 12, 28, 30, S[5])
    vline(img, 19, 28, 30, S[3])
    hline(img, 13, 18, 30, S[3])
    px(img, 19, 30, S[2])
    hline(img, 13, 18, 28, W[2])
    hline(img, 13, 18, 29, W[4])
    px(img, 15, 28, S[6])
    px(img, 16, 28, S[4])
    px(img, 15, 29, S[5])
    px(img, 16, 29, S[3])

    # Punched strap holes
    for hy in (35, 38, 41):
        px(img, 15, hy, W[0])
        px(img, 16, hy, W[1])

    # 5. Two projecting brass corner caps (x=2..8 and x=23..29, y=16..25)
    cap_tokens = {f"y{i}": Y[i] for i in range(6)}
    left_cap = [
        ". . y0 y0 y0 y0 .",
        ". y0 y4 y4 y4 y4 y0",
        "y0 y5 y5 y4 y4 y4 y0",
        "y0 y5 y4 y4 y4 y3 y0",
        "y0 y5 y5 y5 y4 y3 y0",
        "y0 y4 y3 y3 y3 y2 y0",
        "y0 y3 y5 y3 y2 y2 y0",
        "y0 y2 y2 y2 y2 y1 y0",
        ". y0 y1 y1 y1 y0 .",
        ". . y0 y0 y0 . .",
    ]
    right_cap = [
        ". y0 y0 y0 y0 . .",
        "y0 y3 y3 y3 y3 y0 .",
        "y0 y4 y3 y3 y3 y2 y0",
        "y0 y4 y4 y3 y3 y2 y0",
        "y0 y4 y4 y3 y2 y2 y0",
        "y0 y3 y3 y2 y2 y2 y0",
        "y0 y2 y2 y2 y4 y1 y0",
        "y0 y2 y1 y1 y1 y1 y0",
        ". y0 y1 y1 y1 y0 .",
        ". . y0 y0 y0 . .",
    ]
    draw_grid(img, 2, 16, left_cap, cap_tokens)
    draw_grid(img, 23, 16, right_cap, cap_tokens)
    hline(img, 5, 7, 26, B[1])
    hline(img, 24, 26, 26, B[1])

    # 6. Large ivory spiral shell handle on top (x=8..23, y=2..15)
    shell_tokens = {f"c{i}": C[i] for i in range(7)}
    shell_tokens["b0"] = B[0]
    shell_tokens["b1"] = B[1]
    shell_grid = [
        ". . . . c0 c0 c0 c0 c0 c0 c0 . . . . .",
        ". . c0 c0 c5 c6 c6 c6 c5 c5 c4 c0 c0 . . .",
        ". c0 c5 c6 c6 c5 c4 c4 c4 c5 c4 c3 c3 c0 . .",
        ". c0 c6 c5 c4 c1 c1 c1 c4 c5 c4 c3 c3 c2 c0 .",
        "c0 c5 c6 c4 c1 c5 c6 c5 c1 c3 c4 c1 c3 c2 c0 .",
        "c0 c5 c5 c4 c1 c5 c0 c1 c4 c4 c4 c1 c3 c2 c2 c0",
        "c0 c4 c5 c3 c1 c4 c4 c4 c4 c3 c1 c3 c4 c3 c2 c0",
        "c0 c4 c4 c3 c2 c1 c3 c4 c3 c1 c3 c4 c3 c2 c1 c0",
        ". c0 c4 c3 c3 c2 c1 c1 c1 c3 c4 c3 c3 c2 c1 c0",
        ". c0 c4 c4 c3 c3 c2 c2 c3 c4 c4 c3 c2 c1 c0 .",
        ". c0 c4 c4 c3 c2 c2 c3 c3 c3 c3 c2 c2 c1 c0 .",
        ". c0 c4 c3 c2 c0 c0 c0 c0 c0 c3 c3 c2 c1 c0 .",
        ". c0 c3 c2 c1 c0 b0 b1 b1 c0 c3 c2 c1 c0 . .",
        ". . c0 c0 c0 . . . . . c0 c0 c0 . . .",
    ]
    draw_grid(img, 8, 2, shell_grid, shell_tokens)

    return img


def draw_coconut_grill():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    K = P["kuro"]
    R = P["red"]
    W = P["wood"]
    WH = P["white"]
    INK = P["ink"]

    # 1. Soft opaque contact shadow
    hline(img, 5, 26, 28, INK[1])
    hline(img, 6, 25, 28, INK[0])
    hline(img, 7, 24, 29, INK[1])
    hline(img, 9, 22, 29, INK[0])

    # 2. Black oval charcoal pan in 3/4 top-down view (x=1..30, y=7..27)
    cx, cy_top = 15.5, 13.0
    rx_top, ry_top = 13.6, 6.1

    # Pan front wall & lower bowl volume
    for x in range(2, 30):
        nx = (x - cx) / rx_top
        if abs(nx) <= 1.0:
            dy_top = ry_top * math.sqrt(max(0.0, 1.0 - nx * nx))
            y_rim = int(round(cy_top + dy_top))
            y_bot = int(round(20.0 + 7.2 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            for y in range(y_rim, y_bot + 1):
                if x in (2, 29) or y == y_bot:
                    col = K[0]
                elif y == y_bot - 1:
                    col = K[1]
                elif x < 7:
                    col = K[3] if x in (4, 5) else K[2]
                elif x < 16:
                    col = K[2]
                elif x < 24:
                    col = K[2] if y < y_bot - 2 else K[1]
                else:
                    col = K[1]
                px(img, x, y, col)

    # Small cast-iron side lug handles
    vline(img, 1, 12, 15, K[0])
    px(img, 2, 12, K[0])
    px(img, 2, 13, K[5])
    px(img, 2, 14, K[3])
    px(img, 2, 15, K[0])

    vline(img, 30, 12, 15, K[0])
    px(img, 29, 12, K[0])
    px(img, 29, 13, K[3])
    px(img, 29, 14, K[1])
    px(img, 29, 15, K[0])

    # Oval top plane: rolled rim and charcoal bed (y=7..19)
    for y in range(7, 20):
        for x in range(2, 30):
            dx = (x - cx) / rx_top
            dy = (y - cy_top) / ry_top
            d = dx * dx + dy * dy
            if d <= 1.0:
                dx_o = (x - cx) / (rx_top - 1.15)
                dy_o = (y - cy_top) / (ry_top - 1.05)
                dx_i = (x - cx) / (rx_top - 2.3)
                dy_i = (y - cy_top) / (ry_top - 1.95)
                if dx_o * dx_o + dy_o * dy_o > 1.0:
                    px(img, x, y, K[0])
                elif dx_i * dx_i + dy_i * dy_i > 1.0:
                    if x + y < 25:
                        col = K[6] if (5 <= x <= 11 and y <= 9) else K[5]
                    elif x < 18:
                        col = K[4]
                    elif x < 25:
                        col = K[3]
                    else:
                        col = K[2]
                    px(img, x, y, col)
                else:
                    # Charcoal lump texture inside bed
                    v = (x * 7 + y * 13) % 7
                    if v in (0, 1):
                        col = K[0]
                    elif v in (2, 3, 4):
                        col = K[1]
                    else:
                        col = K[2]
                    px(img, x, y, col)

    # Warm ember crevices visible between charcoal lumps inside pan
    ember_spots = [
        (14, 13, R[2]), (15, 14, R[3]), (16, 14, R[2]), (15, 15, R[4]),
        (16, 15, R[3]), (14, 16, R[3]), (17, 16, R[2]), (9, 16, R[2]),
        (10, 17, R[3]), (12, 17, R[4]), (13, 17, R[3]), (15, 17, R[4]),
        (18, 17, R[3]), (20, 17, R[2]), (22, 16, R[2]), (16, 11, R[1]),
        (15, 12, R[2]), (7, 15, R[1]), (24, 15, R[1]),
    ]
    for ex, ey, ecol in ember_spots:
        px(img, ex, ey, ecol)

    # 3. Wide notch in the front wall revealing fiery red glowing coals (x=9..22, y=18..25)
    vline(img, 9, 19, 23, K[0])
    px(img, 10, 24, K[0])
    vline(img, 22, 19, 23, K[0])
    px(img, 21, 24, K[0])
    hline(img, 11, 20, 25, R[1])
    hline(img, 10, 21, 26, K[1])
    hline(img, 10, 21, 27, K[0])

    notch_tokens = {f"r{i}": R[i] for i in range(6)}
    notch_tokens["k0"] = K[0]
    notch_grid = [
        "r1 r2 r3 r4 r3 r4 r4 r3 r4 r3 r2 r0",
        "r1 r3 r4 r5 r4 r2 r1 r4 r5 r3 r2 r0",
        "r1 r3 r5 r5 r4 r4 r3 r5 r5 r4 r3 r0",
        "r1 r2 r4 r5 r4 r5 r4 r4 r4 r2 r1 r0",
        "r1 r1 r3 r4 r3 r1 r3 r4 r3 r2 r1 r0",
        ". r2 r2 r3 r3 r2 r2 r3 r2 r2 r1 .",
    ]
    draw_grid(img, 10, 19, notch_grid, notch_tokens)

    # 4. Two white-rimmed coconut halves sitting cut-side up on the charcoal bed
    coco_tokens = {f"w{i}": W[i] for i in range(7)}
    for i in range(7):
        coco_tokens[f"H{i}"] = WH[i]

    coconut_left = [
        ". . . w0 w0 w0 w0 w0 . . .",
        ". w0 H6 H6 H6 H5 H5 H4 H3 w0 .",
        "w0 H6 H6 H1 H0 H0 H1 H2 H4 H3 w0",
        "w0 H6 H5 H0 H1 H1 H2 H2 H4 H3 w0",
        "w0 H5 H5 H4 H1 H2 H2 H4 H4 H3 w0",
        "w0 w3 H5 H5 H4 H4 H4 H3 H3 w1 w0",
        "w0 w4 w3 w3 w2 w2 w2 w2 w1 w1 w0",
        ". w0 w5 w4 w3 w3 w2 w2 w1 w0 .",
        ". w0 w4 w5 w4 w3 w2 w1 w1 w0 .",
        ". . w0 w4 w3 w2 w2 w1 w0 . .",
        ". . . w0 w0 w0 w0 w0 . . .",
    ]
    coconut_right = [
        ". . . w0 w0 w0 w0 w0 . . .",
        ". w0 H6 H6 H5 H5 H5 H4 H3 w0 .",
        "w0 H6 H5 H1 H0 H0 H1 H2 H4 H3 w0",
        "w0 H5 H5 H0 H1 H2 H2 H3 H4 H3 w0",
        "w0 H5 H4 H4 H1 H2 H3 H4 H3 H3 w0",
        "w0 w3 H5 H4 H4 H4 H3 H3 H3 w1 w0",
        "w0 w4 w3 w2 w2 w2 w2 w1 w1 w1 w0",
        ". w0 w4 w4 w3 w2 w2 w2 w1 w0 .",
        ". w0 w4 w3 w4 w3 w2 w1 w1 w0 .",
        ". . w0 w3 w3 w2 w1 w1 w0 . .",
        ". . . w0 w0 w0 w0 w0 . . .",
    ]

    # Contact shadows of coconuts nestled into the coals
    hline(img, 6, 11, 15, K[0])
    px(img, 12, 15, R[1])
    hline(img, 19, 25, 16, K[0])
    px(img, 18, 16, R[1])

    draw_grid(img, 4, 4, coconut_left, coco_tokens)
    draw_grid(img, 17, 5, coconut_right, coco_tokens)

    return img


def draw_coin_purse_bellows():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    tokens = {}
    for i in range(6):
        tokens[f"y{i}"] = P["yellow"][i]
        tokens[f"c{i}"] = P["straw"][i]
        tokens[f"r{i}"] = P["red"][i]
        tokens[f"d{i}"] = P["darkwood"][i]
    tokens["s0"] = P["ink"][0]
    tokens["s1"] = P["ink"][1]

    bellows_grid = [
        ". . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .",
        ". . . . . . . . . . . r0 r0 r0 r0 r0 r0 r0 r0 r0 r0 . . d0 d0 d0 d0 d0 d0 . . .",
        ". . . . . . . . . r0 r0 r4 r4 r5 r5 r5 r4 r4 r3 r3 r2 r0 d0 d4 d5 d5 d4 d4 d3 d0 . .",
        ". . . . . . . . r0 r4 r4 r5 r5 r5 r4 r4 r4 r3 r3 r3 r2 r2 r0 d3 d4 d4 d4 d3 d2 d0 . .",
        ". . . . . . c0 r0 r4 r1 r4 r4 r5 r4 r4 r3 r3 r3 r3 r2 r2 r2 r1 d0 d2 d2 d2 d1 d1 d0 . .",
        ". . . . y0 y0 c4 r4 r1 r3 r4 r4 r4 r3 r3 r3 r3 r3 r2 r2 r2 r1 r1 d0 d1 d0 d0 d0 d0 . . .",
        ". y0 y0 y0 y5 y4 c5 r1 r4 r2 r3 r3 r3 r3 r3 r3 r2 r2 r2 r2 r2 r1 r1 d0 d2 d0 . . . . . .",
        ". y4 y5 y4 y4 y3 c3 r4 r1 r1 r4 r4 r4 r4 r4 r3 r3 r3 r3 r3 r2 r2 r1 d0 d1 d0 . . . . . .",
        ". y0 y3 y3 y3 y2 c2 r3 r3 r2 r1 r1 r1 r1 r1 r1 r1 r1 r1 r1 r1 r1 r1 d0 d3 d0 d0 d0 d0 d0 . .",
        ". y0 y1 y1 y2 y1 c1 r1 r1 r3 r4 r4 r4 r4 r3 r3 r3 r3 r2 r2 r2 r2 r1 d0 d4 d5 d5 d4 d3 d2 d0 .",
        ". . y0 y0 y1 y1 c0 r2 r2 r2 r1 r1 r1 r0 r0 r0 r0 r0 r0 r1 r1 r1 r0 d3 d4 d4 d3 d3 d3 d2 d0 .",
        ". . . . y0 y0 c3 r0 r3 r3 r3 r3 r3 r3 r3 r3 r2 r2 r2 r2 r2 r1 d0 d2 d2 d2 d2 d1 d1 d1 d0 .",
        ". . . . . . c0 . r0 r1 r2 r1 r1 r1 r1 r1 r1 r1 r1 r1 r1 r0 d0 d1 d1 d1 d1 d1 d1 d0 . .",
        ". . . . . . . . . r0 r0 r0 r0 r0 r0 r0 r0 r0 r0 r0 r0 . . d0 d0 d0 d0 d0 d0 . . .",
        ". . s1 s0 s0 s0 s0 s0 s1 s1 s0 s0 s0 s0 s0 s0 s0 s0 s0 s0 s1 s1 s1 s0 s0 s0 s0 s0 s1 . . .",
        ". . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .",
    ]
    draw_grid(img, 0, 0, bellows_grid, tokens)
    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} not in locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    random.seed(42)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-shell-handled-sea-trunk", (32, 48), draw_sea_trunk()),
        ("fa-galley-coconut-grill", (32, 32), draw_coconut_grill()),
        ("fa-pirate-coin-purse-bellows", (32, 16), draw_coin_purse_bellows()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()