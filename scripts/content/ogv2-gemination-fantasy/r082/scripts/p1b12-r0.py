import math
import os
import sys
from PIL import Image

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
VALID_RGBS = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            px(img, x, y, color)


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: size must be {(expected_w, expected_h)}, got {img.size}")
    opaque = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255:
                opaque += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x},{y})")
    if opaque == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def draw_heron_preening_statue():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    stone = PAL["stone"]
    moss = PAL["moss"]
    ink = PAL["ink"]

    # Soft opaque contact shadow beneath square plinth
    hline(img, 5, 28, 45, ink[0])
    hline(img, 7, 26, 46, ink[0])
    px(img, 4, 45, stone[0])
    rect(img, 27, 41, 28, 44, ink[0])
    px(img, 29, 43, ink[0])

    # Square limestone plinth in 3/4 top-down view (top plane y=28..35, front face y=36..44)
    # Top plane (y=28..34)
    hline(img, 6, 25, 28, stone[0])
    for y in range(29, 35):
        px(img, 5, y, stone[0])
        px(img, 26, y, stone[0])
        for x in range(6, 26):
            if x + (y - 29) < 22:
                c = stone[6] if (x < 15 and y < 33) else stone[5]
            else:
                c = stone[4]
            px(img, x, y, c)

    # Subtle weathered stone seams & cast shadow of heron on plinth top
    hline(img, 18, 24, 30, stone[4])
    vline(img, 10, 32, 34, stone[4])
    rect(img, 13, 31, 22, 33, stone[3])
    rect(img, 15, 31, 21, 32, stone[2])

    # Front cornice lip (y=35..36)
    px(img, 5, 35, stone[0])
    hline(img, 6, 17, 35, stone[6])
    hline(img, 18, 23, 35, stone[5])
    hline(img, 24, 25, 35, stone[4])
    px(img, 26, 35, stone[0])

    px(img, 5, 36, stone[0])
    hline(img, 6, 15, 36, stone[3])
    hline(img, 16, 25, 36, stone[1])
    px(img, 26, 36, stone[0])

    # Recessed front dado body (y=37..41, x=6..25)
    for y in range(37, 42):
        px(img, 6, y, stone[0])
        px(img, 25, y, stone[0])
        px(img, 7, y, stone[4])
        px(img, 8, y, stone[4] if y < 40 else stone[3])
        px(img, 23, y, stone[2])
        px(img, 24, y, stone[1])

    hline(img, 9, 22, 37, stone[1])
    for y in range(38, 41):
        px(img, 9, y, stone[1])
        hline(img, 10, 15, y, stone[3])
        hline(img, 16, 21, y, stone[2])
        px(img, 22, y, stone[3])
    # Tiny weathered limestone cracks
    px(img, 13, 38, stone[2])
    px(img, 13, 39, stone[1])
    px(img, 19, 39, stone[1])
    px(img, 20, 40, stone[1])
    hline(img, 9, 16, 41, stone[4])
    hline(img, 17, 22, 41, stone[3])

    # Stepped wider plinth base foot (y=42..44, x=4..27)
    px(img, 4, 42, stone[0])
    hline(img, 5, 16, 42, stone[5])
    hline(img, 17, 23, 42, stone[4])
    hline(img, 24, 26, 42, stone[3])
    px(img, 27, 42, stone[0])

    px(img, 4, 43, stone[0])
    hline(img, 5, 13, 43, stone[4])
    hline(img, 14, 20, 43, stone[3])
    hline(img, 21, 26, 43, stone[2])
    px(img, 27, 43, stone[0])

    hline(img, 4, 27, 44, stone[0])

    # Moss edging around plinth top corners, cornice lips, and base crevices
    moss_pixels = [
        # Top-left & front-left moss edge
        (5, 29, 0), (6, 28, 0), (7, 28, 0), (8, 28, 0), (9, 28, 0),
        (6, 29, 4), (7, 29, 5), (8, 29, 4), (9, 29, 3), (10, 29, 2),
        (5, 30, 0), (6, 30, 5), (7, 30, 4), (8, 30, 3), (9, 30, 1),
        (5, 31, 0), (6, 31, 4), (7, 31, 3),
        (5, 33, 0), (6, 33, 3), (7, 33, 2),
        (5, 34, 0), (6, 34, 5), (7, 34, 4), (8, 34, 3), (9, 34, 2),
        (5, 35, 0), (6, 35, 4), (7, 35, 5), (8, 35, 3), (9, 35, 2), (10, 35, 1),
        (6, 36, 1), (7, 36, 3), (8, 36, 2), (9, 36, 0),
        (7, 37, 0), (8, 37, 1),
        # Top-right & front-right moss edge
        (22, 28, 0), (23, 28, 0), (24, 28, 0), (25, 28, 0),
        (22, 29, 2), (23, 29, 4), (24, 29, 4), (25, 29, 3), (26, 29, 0),
        (23, 30, 2), (24, 30, 3), (25, 30, 2), (26, 30, 0),
        (24, 33, 3), (25, 33, 2), (26, 33, 0),
        (22, 34, 2), (23, 34, 4), (24, 34, 3), (25, 34, 2), (26, 34, 0),
        (21, 35, 1), (22, 35, 3), (23, 35, 4), (24, 35, 2), (25, 35, 1), (26, 35, 0),
        (22, 36, 0), (23, 36, 2), (24, 36, 1), (25, 36, 0),
        (23, 37, 0),
        # Base corner moss tufts
        (4, 42, 0), (5, 42, 4), (6, 42, 5), (7, 42, 3), (8, 42, 2),
        (4, 43, 0), (5, 43, 3), (6, 43, 4), (7, 43, 2), (8, 43, 1), (9, 43, 2),
        (4, 44, 0), (5, 44, 0), (6, 44, 0), (7, 44, 0), (8, 44, 0), (9, 44, 0),
        (23, 42, 2), (24, 42, 3), (25, 42, 3), (26, 42, 2), (27, 42, 0),
        (22, 43, 1), (23, 43, 2), (24, 43, 2), (25, 43, 1), (26, 43, 1), (27, 43, 0),
        (22, 44, 0), (23, 44, 0), (24, 44, 0), (25, 44, 0), (26, 44, 0), (27, 44, 0),
    ]
    for mx, my, mi in moss_pixels:
        px(img, mx, my, moss[mi])

    # Limestone heron statue (x=4..27, y=2..31)
    # Bends long neck left & back to raised right wing, leaving a dark opening ('D') inside curve
    heron_rows = [
        ".................0000...",  # y=2
        "....00000.......066540..",  # y=3
        "..006666500....06654320.",  # y=4
        ".06655456540..0654325420",  # y=5
        ".065400056540.065324530.",  # y=6
        "065401DD0415300653254320",  # y=7
        "06530DDDD05432064245420.",  # y=8
        "06530DDDDD05430544530...",  # y=9
        "06530DDDDDD053053254320.",  # y=10
        "06530DDDDDDD04043245420.",  # y=11
        "06530DDDDDDD104234530...",  # y=12
        "06540DDDDDDD1053245320..",  # y=13
        "06540DDDDDD1105432430...",  # y=14
        ".06540DDDDD1055432320...",  # y=15
        ".066540DDD110654322320..",  # y=16
        "..06655000006654321320..",  # y=17
        "...0666555566554322120..",  # y=18
        "....0666555554433221320.",  # y=19
        ".....056555444332212320.",  # y=20
        "......04554443322112310.",  # y=21
        ".......0344433221102210.",  # y=22
        "........0044313200.0210.",  # y=23
        ".........05411320...00..",  # y=24
        ".........05411320.......",  # y=25
        ".........05411320.......",  # y=26
        ".........05411320.......",  # y=27
        ".........05411320.......",  # y=28
        "........055412320.......",  # y=29
        ".......06554234320......",  # y=30
        ".......00000000000......",  # y=31
    ]
    cmap = {
        "0": stone[0],
        "1": stone[1],
        "2": stone[2],
        "3": stone[3],
        "4": stone[4],
        "5": stone[5],
        "6": stone[6],
        "D": ink[0],
    }
    for dy, row in enumerate(heron_rows):
        if len(row) != 24:
            raise ValueError(f"Row {dy} length mismatch: {len(row)}")
        y = 2 + dy
        for dx, ch in enumerate(row):
            if ch != ".":
                px(img, 4 + dx, y, cmap[ch])

    return img


def draw_pear_blossom_bell():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cream = PAL["cream"]
    dwood = PAL["darkwood"]
    green = PAL["green"]
    ink = PAL["ink"]

    # Contact shadow under dark wooden pad
    for y in range(25, 31):
        for x in range(4, 30):
            dx = (x - 16.3) / 12.6
            dy = (y - 26.2) / 4.2
            if dx * dx + dy * dy <= 1.0:
                px(img, x, y, ink[0])

    # Dark wooden pad in 3/4 top-down view (top ellipse cy=21.5, bottom rim cy=24.8)
    cx_pad = 15.5
    rx_pad = 12.4
    ry_top = 4.6
    ry_bot = 4.4

    pad_mask = set()
    top_mask = set()
    for y in range(16, 30):
        for x in range(3, 29):
            dx = (x - cx_pad) / rx_pad
            in_top = (dx * dx + ((y - 21.3) / ry_top) ** 2) <= 1.0
            in_bot = (dx * dx + ((y - 24.6) / ry_bot) ** 2) <= 1.0
            in_mid = (abs(x - cx_pad) <= rx_pad) and (21.3 <= y <= 24.6)
            if in_top or in_bot or in_mid:
                pad_mask.add((x, y))
            if in_top:
                top_mask.add((x, y))

    for x, y in pad_mask:
        is_border = any(
            (x + ox, y + oy) not in pad_mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            px(img, x, y, dwood[0])
            continue

        if (x, y) in top_mask:
            is_front_rim = (x, y + 1) not in top_mask
            if is_front_rim:
                # Front bevel lip of the wooden pad top plane
                if x < 14:
                    c = dwood[5]
                elif x < 21:
                    c = dwood[4]
                else:
                    c = dwood[3]
            else:
                # Top plane wood shading + subtle wood grain
                val = (15.5 - x) * 0.12 + (21.5 - y) * 0.35
                if (y % 2 == 0) and ((x + y) % 5 == 0):
                    val += 0.4
                if val > 1.0:
                    c = dwood[5]
                elif val > 0.0:
                    c = dwood[4]
                elif val > -1.0:
                    c = dwood[3]
                else:
                    c = dwood[2]
            px(img, x, y, c)
        else:
            # Vertical front thickness of dark wooden pad
            if x < 10:
                c = dwood[4]
            elif x < 17:
                c = dwood[3]
            elif x < 23:
                c = dwood[2]
            else:
                c = dwood[1]
            if y >= 27 and x > 14:
                c = dwood[1]
            px(img, x, y, c)

    # Cast shadow on wooden pad directly under/around the 5-lobed bell skirt
    for y in range(20, 26):
        for x in range(6, 27):
            if (x, y) in top_mask and (x + 1, y) in pad_mask and (x - 1, y) in pad_mask:
                dx = (x - 16.0) / 10.8
                dy = (y - 22.3) / 3.4
                if dx * dx + dy * dy <= 1.0:
                    px(img, x, y, dwood[1] if x < 13 else dwood[0])

    # Cream bronze bell body with 5 broad pear-blossom petal lobes around its skirt
    # Columns x=5..26: (y_top, y_bot) defining the bell dome & 5-petal scalloped skirt
    # Lobes: 1=Back-Left (5..7), 2=Front-Left (9..11), 3=Center-Front (13..18),
    #        4=Front-Right (20..22), 5=Back-Right (24..26), with notches at x=8, 12, 19, 23
    bell_cols = {
        5: (18, 20),
        6: (16, 21),
        7: (14, 21),
        8: (12, 20),
        9: (10, 23),
        10: (8, 24),
        11: (7, 24),
        12: (7, 22),
        13: (6, 24),
        14: (6, 25),
        15: (6, 25),
        16: (6, 25),
        17: (6, 25),
        18: (6, 24),
        19: (7, 22),
        20: (7, 24),
        21: (8, 24),
        22: (10, 23),
        23: (12, 20),
        24: (14, 21),
        25: (16, 21),
        26: (18, 20),
    }
    bell_mask = set()
    for x, (yt, yb) in bell_cols.items():
        for y in range(yt, yb + 1):
            bell_mask.add((x, y))

    for x, y in bell_mask:
        yt, yb = bell_cols[x]
        is_outline = any(
            (x + ox, y + oy) not in bell_mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outline:
            px(img, x, y, cream[0])
            continue

        # 3/4 Top-down lighting (top-left bright, right/lower shaded)
        nx = (x - 15.5) / 10.5
        ny = (y - 14.0) / 10.0

        # Upper dome / top shoulder plane (y <= 13)
        if y <= 12:
            light = -nx * 0.65 - (y - 10.0) * 0.14
            if light > 0.42:
                c = cream[6]
            elif light > 0.08:
                c = cream[5]
            elif light > -0.28:
                c = cream[4]
            else:
                c = cream[3]
        else:
            # Lower bell body & flaring petal skirt
            light = -nx * 0.78 - ny * 0.18
            if light > 0.48:
                c = cream[6]
            elif light > 0.18:
                c = cream[5]
            elif light > -0.15:
                c = cream[4]
            elif light > -0.48:
                c = cream[3]
            else:
                c = cream[2]

        # Flared skirt petal rim specular highlight 1px above bottom outline
        if y == yb - 1:
            if x <= 11:
                c = cream[6]
            elif x <= 17:
                c = cream[5]
            elif x <= 22:
                c = cream[4]
            else:
                c = cream[3]

        px(img, x, y, c)

    # 3/4 Top-plane decorative bronze shoulder ring & crown calyx band
    ring_y = {
        9: 12, 10: 13, 11: 13, 12: 14, 13: 14, 14: 14,
        15: 14, 16: 14, 17: 14, 18: 14, 19: 14, 20: 13, 21: 13, 22: 12,
    }
    for rx, ry in ring_y.items():
        if (rx, ry) in bell_mask:
            px(img, rx, ry, cream[2] if rx < 18 else cream[1])
        if (rx, ry + 1) in bell_mask:
            px(img, rx, ry + 1, cream[6] if rx < 15 else (cream[5] if rx < 20 else cream[3]))

    # Five radial petal lobe creases rising from the 4 visible notches
    petal_creases = [
        # Crease 1 (between Back-Left and Front-Left lobes)
        (8, 19, cream[1]), (8, 18, cream[2]), (9, 17, cream[2]), (9, 19, cream[5]),
        # Crease 2 (between Front-Left and Center-Front lobes)
        (12, 21, cream[1]), (12, 20, cream[1]), (12, 19, cream[2]), (12, 18, cream[2]), (13, 17, cream[3]),
        (13, 21, cream[6]), (13, 20, cream[6]), (13, 19, cream[5]),
        # Crease 3 (between Center-Front and Front-Right lobes)
        (19, 21, cream[1]), (19, 20, cream[1]), (19, 19, cream[1]), (19, 18, cream[2]), (18, 17, cream[2]),
        (20, 21, cream[4]), (20, 20, cream[4]),
        # Crease 4 (between Front-Right and Back-Right lobes)
        (23, 19, cream[1]), (23, 18, cream[1]), (22, 17, cream[2]),
    ]
    for cx, cy, col in petal_creases:
        px(img, cx, cy, col)

    # Top crown plateau ring around loop base (y=7..10, x=11..20)
    hline(img, 12, 15, 10, cream[6])
    hline(img, 16, 19, 10, cream[4])
    hline(img, 13, 18, 9, cream[2])

    # Thick green loop on top (x=11..20, y=2..8) with open 2x2 center hole
    loop_rows = [
        "..000000..",  # y=2
        ".05554430.",  # y=3
        "0554003320",  # y=4
        "0540..0320",  # y=5 (2px wide open hole at x=15..16)
        "0430..0310",  # y=6 (2px wide open hole at x=15..16)
        "0432003210",  # y=7
        ".03200210.",  # y=8
    ]
    gmap = {
        "0": green[0],
        "1": green[1],
        "2": green[2],
        "3": green[3],
        "4": green[4],
        "5": green[5],
    }
    for dy, row in enumerate(loop_rows):
        y = 2 + dy
        for dx, ch in enumerate(row):
            if ch != ".":
                px(img, 11 + dx, y, gmap[ch])

    # Small cast shadow from green loop onto right side of cream bell crown
    px(img, 20, 8, cream[2])
    px(img, 21, 8, cream[3])
    px(img, 20, 9, cream[2])

    return img


def draw_sunrise_hymn_chest():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    yellow = PAL["yellow"]
    cedar = PAL["cedar"]
    maple = PAL["maple"]
    cream = PAL["cream"]
    dwood = PAL["darkwood"]
    ink = PAL["ink"]

    # Contact shadow beneath low cedar chest
    hline(img, 4, 28, 29, ink[0])
    hline(img, 6, 26, 30, ink[0])
    hline(img, 10, 21, 28, ink[0])
    vline(img, 29, 25, 28, ink[0])

    # Semicircular gold lid rising behind chest (x=4..27, y=2..12)
    lid_cx = 15.5
    lid_cy = 12.2
    lid_rx = 11.5
    lid_ry = 10.3

    lid_mask = set()
    for y in range(2, 13):
        for x in range(4, 28):
            dx = (x - lid_cx) / lid_rx
            dy = (y - lid_cy) / lid_ry
            if dx * dx + dy * dy <= 1.0:
                lid_mask.add((x, y))

    for x, y in lid_mask:
        is_outline = (
            (x - 1, y) not in lid_mask
            or (x + 1, y) not in lid_mask
            or (x, y - 1) not in lid_mask
        )
        if is_outline:
            px(img, x, y, yellow[0])
            continue

        dx = (x - lid_cx) / lid_rx
        dy = (y - lid_cy) / lid_ry
        r_norm = math.sqrt(dx * dx + dy * dy)

        # 3/4 Top-plane gold rim thickness (outer 2px bevel band)
        if r_norm > 0.78:
            if x < 16:
                c = yellow[5]
            elif x < 22:
                c = yellow[4]
            else:
                c = yellow[3]
        elif r_norm > 0.70:
            # Recessed inner molding groove
            c = yellow[1] if x < 19 else yellow[2]
        else:
            # Recessed gold field with embossed rising half-sun & sunbeams
            sdx = x - 15.5
            sdy = y - 11.5
            s_dist = math.sqrt(sdx * sdx + sdy * sdy)
            angle = math.degrees(math.atan2(-sdy, sdx))  # 0..180 deg across upper semicircle
            is_ray = any(abs(angle - a) < 9.5 for a in (22, 56, 90, 124, 158))
            if s_dist <= 2.7:
                c = yellow[5] if x <= 16 else yellow[4]
            elif s_dist <= 3.6:
                c = yellow[2]
            elif is_ray and s_dist <= 7.2:
                c = yellow[4] if x < 18 else yellow[3]
            else:
                c = yellow[3] if x < 15 else yellow[2]
        px(img, x, y, c)

    # Low cedar chest back hinge bar & dark interior cavity (y=11..23, x=3..28)
    hline(img, 4, 27, 11, cedar[0])
    rect(img, 5, 12, 26, 23, dwood[0])

    # Left & right cedar side walls showing 3/4 top-plane thickness (y=12..19)
    for y in range(12, 20):
        # Left side wall (x=3..5)
        px(img, 3, y, cedar[0])
        px(img, 4, y, cedar[6] if y < 17 else cedar[5])
        px(img, 5, y, cedar[4] if y < 17 else cedar[3])
        # Right side wall (x=26..28)
        px(img, 26, y, cedar[2])
        px(img, 27, y, cedar[5] if y < 16 else cedar[4])
        px(img, 28, y, cedar[0])

    # Three crimson hymnals inside the chest (x=6..11, x=13..18, x=20..25)
    # Angled in 3/4 view: crimson top covers (y=11..17) + pale page edges (y=18..20)
    # clearly exposed above the scooped front!
    book_xs = [6, 13, 20]
    for bx in book_xs:
        # Top spine outline
        hline(img, bx, bx + 5, 11, maple[0])

        # Rounded crimson spine ridge (y=12)
        px(img, bx, 12, maple[0])
        px(img, bx + 1, 12, maple[5])
        px(img, bx + 2, 12, maple[4])
        px(img, bx + 3, 12, maple[4])
        px(img, bx + 4, 12, maple[3])
        px(img, bx + 5, 12, maple[0])

        # Crimson front/top hardcover (y=13..16)
        for y in range(13, 17):
            px(img, bx, y, maple[0])
            px(img, bx + 1, y, maple[4])
            px(img, bx + 2, y, maple[3] if y > 14 else maple[4])
            px(img, bx + 3, y, maple[3])
            px(img, bx + 4, y, maple[2])
            px(img, bx + 5, y, maple[0])

        # Tiny embossed gold sunrise dot on each crimson hymnal cover
        px(img, bx + 2, 14, yellow[5])
        px(img, bx + 3, 14, yellow[3])
        px(img, bx + 2, 15, maple[2])
        px(img, bx + 3, 15, maple[1])

        # Front crimson cover board lip overhanging pages (y=17)
        px(img, bx, 17, maple[0])
        px(img, bx + 1, 17, maple[4])
        px(img, bx + 2, 17, maple[3])
        px(img, bx + 3, 17, maple[2])
        px(img, bx + 4, 17, maple[1])
        px(img, bx + 5, 17, maple[0])

        # Pale page edges showing above the scooped front (y=18..20)
        px(img, bx, 18, maple[1])
        px(img, bx + 1, 18, cream[6])
        px(img, bx + 2, 18, cream[6])
        px(img, bx + 3, 18, cream[5])
        px(img, bx + 4, 18, cream[4])
        px(img, bx + 5, 18, maple[0])

        px(img, bx, 19, maple[1])
        px(img, bx + 1, 19, cream[5])
        px(img, bx + 2, 19, cream[4])
        px(img, bx + 3, 19, cream[5])
        px(img, bx + 4, 19, cream[3])
        px(img, bx + 5, 19, maple[0])

        px(img, bx, 20, maple[0])
        px(img, bx + 1, 20, cream[6])
        px(img, bx + 2, 20, cream[5])
        px(img, bx + 3, 20, cream[4])
        px(img, bx + 4, 20, cream[3])
        px(img, bx + 5, 20, maple[0])

        # Bottom crimson back-cover edge resting inside chest (y=21)
        px(img, bx, 21, maple[0])
        hline(img, bx + 1, bx + 3, 21, maple[2])
        px(img, bx + 4, 21, maple[1])
        px(img, bx + 5, 21, maple[0])

    # Dark slot dividers between the three hymnals
    vline(img, 12, 12, 22, dwood[0])
    vline(img, 19, 12, 22, dwood[0])

    # Low cedar chest front wall with wide scooped front (x=3..28, y=19..28)
    scoop_top = {}
    for x in range(3, 29):
        if x <= 5 or x >= 26:
            scoop_top[x] = 19
        elif x in (6, 25):
            scoop_top[x] = 21
        elif x in (7, 8, 23, 24):
            scoop_top[x] = 22
        else:
            scoop_top[x] = 23

    for x in range(3, 29):
        yt = scoop_top[x]
        # Bracket feet on left (3..9) and right (22..28) extend to y=28; center spans to y=27
        yb = 28 if (x <= 9 or x >= 22) else 27

        for y in range(yt, yb + 1):
            if x in (3, 28) or y == yb:
                px(img, x, y, cedar[0])
                continue

            # Inner scoop outline against hymnals (for the scooped section x=6..25)
            if 6 <= x <= 25 and y == yt:
                px(img, x, y, cedar[0])
                continue

            # Bright upward-facing bevel of the scooped rim & corner posts
            if (6 <= x <= 25 and y == yt + 1) or ((x <= 5 or x >= 26) and y == yt):
                if x < 16:
                    c = cedar[6]
                elif x < 23:
                    c = cedar[5]
                else:
                    c = cedar[4]
                px(img, x, y, c)
                continue

            # Vertical step outline where scoop drops next to left/right posts
            if (x == 5 and y in (20, 21)) or (x == 26 and y in (20, 21)):
                px(img, x, y, cedar[1] if x == 26 else cedar[3])
                continue

            # Cedar wood front face shading & horizontal wood grain texture
            if x < 9:
                c = cedar[5] if (y == 24 and x < 7) else cedar[4]
            elif x < 18:
                c = cedar[4] if (y % 2 == 1 and (x + y) % 3 != 0) else cedar[3]
            elif x < 24:
                c = cedar[3] if y == 24 else cedar[2]
            else:
                c = cedar[2] if y < 24 else cedar[1]

            # Carved lower chest molding groove at y=26
            if y == 26:
                c = cedar[2] if x < 17 else cedar[1]

            px(img, x, y, c)

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-heron-preening-statue", (32, 48), draw_heron_preening_statue),
        ("fa-temple-pear-blossom-bell", (32, 32), draw_pear_blossom_bell),
        ("fa-temple-sunrise-hymn-chest", (32, 32), draw_sunrise_hymn_chest),
    ]

    for sprite_id, (w, h), builder in sprites:
        img = builder()
        validate_sprite(img, w, h, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()