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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for shades in PAL.values() for (r, g, b, _) in shades}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: disallowed color #{r:02x}{g:02x}{b:02x} at ({x}, {y})")


def draw_incense_cone_tray() -> Image.Image:
    """32x16: Three stout cinnamon-brown incense cones of different heights in ash in a white stone dish."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    W = PAL["white"]
    ASH = PAL["concrete"]
    C = PAL["cha"]
    SH = PAL["pavement"]

    # Soft stepped ground contact shadow (opaque pixels only)
    hspan(img, 7, 25, 14, SH[1])
    hspan(img, 9, 23, 14, SH[0])
    hspan(img, 9, 23, 15, SH[1])
    hspan(img, 11, 21, 15, SH[0])

    # Back outline and thick oval rim of shallow white stone dish
    hspan(img, 9, 22, 5, W[0])

    # y = 6: back rim top surface
    hspan(img, 5, 8, 6, W[0])
    hspan(img, 9, 15, 6, W[6])
    hspan(img, 16, 20, 6, W[5])
    hspan(img, 21, 22, 6, W[4])
    hspan(img, 23, 26, 6, W[0])

    # y = 7: thick side-back rim + inner stone drop bevel
    hspan(img, 3, 4, 7, W[0])
    hspan(img, 5, 8, 7, W[6])
    put(img, 9, 7, W[3])
    hspan(img, 10, 17, 7, W[2])
    hspan(img, 18, 21, 7, W[3])
    put(img, 22, 7, W[4])
    hspan(img, 23, 25, 7, W[5])
    put(img, 26, 7, W[4])
    hspan(img, 27, 28, 7, W[0])

    # y = 8..10: thick left/right stone oval rim + recessed dappled ash bed
    # y = 8
    put(img, 2, 8, W[0])
    put(img, 3, 8, W[6])
    put(img, 4, 8, W[5])
    put(img, 5, 8, W[2])
    for x in range(6, 26):
        shade = ASH[2] if x < 12 else (ASH[3] if x < 21 else ASH[4])
        put(img, x, 8, shade)
    put(img, 26, 8, W[5])
    put(img, 27, 8, W[5])
    put(img, 28, 8, W[3])
    put(img, 29, 8, W[0])

    # y = 9
    put(img, 2, 9, W[0])
    put(img, 3, 9, W[6])
    put(img, 4, 9, W[5])
    put(img, 5, 9, W[3])
    ash_row9 = [
        ASH[3], ASH[4], ASH[4], ASH[3], ASH[4], ASH[2], ASH[4],
        ASH[5], ASH[4], ASH[3], ASH[4], ASH[3], ASH[2], ASH[3],
        ASH[5], ASH[4], ASH[4], ASH[3], ASH[2], ASH[4],
    ]
    for i, x in enumerate(range(6, 26)):
        put(img, x, 9, ash_row9[i])
    put(img, 26, 9, W[5])
    put(img, 27, 9, W[4])
    put(img, 28, 9, W[3])
    put(img, 29, 9, W[0])

    # y = 10: curving front-side rim & front ash bed
    put(img, 3, 10, W[0])
    put(img, 4, 10, W[5])
    put(img, 5, 10, W[6])
    put(img, 6, 10, W[5])
    for x in range(7, 25):
        put(img, x, 10, ASH[4] if (x % 3 != 0) else ASH[5])
    put(img, 25, 10, W[4])
    put(img, 26, 10, W[4])
    put(img, 27, 10, W[3])
    put(img, 28, 10, W[0])

    # Three stout cinnamon-brown incense cones of different heights rising from the ash:
    # 1) Left cone: medium height (y=3..10, 8px tall, 6px stout base x=6..11)
    left_cone = {
        3: (8, [0, 0]),
        4: (7, [0, 5, 3, 0]),
        5: (7, [0, 6, 4, 0]),
        6: (6, [0, 5, 6, 4, 2, 0]),
        7: (6, [0, 5, 5, 4, 2, 0]),
        8: (6, [0, 5, 4, 3, 1, 0]),
        9: (6, [0, 4, 4, 3, 1, 0]),
        10: (7, [2, 3, 2, 1]),
    }
    for y, (x_start, idxs) in left_cone.items():
        for dx, ci in enumerate(idxs):
            put(img, x_start + dx, y, C[ci])
    put(img, 6, 10, ASH[5])
    put(img, 11, 10, ASH[2])

    # 2) Center cone: tallest (y=1..10, 10px tall, 7px stout base x=13..19)
    center_cone = {
        1: (16, [0]),
        2: (15, [0, 5, 0]),
        3: (15, [0, 6, 0]),
        4: (14, [0, 6, 4, 2, 0]),
        5: (14, [0, 6, 5, 3, 0]),
        6: (13, [0, 5, 6, 4, 3, 1, 0]),
        7: (13, [0, 5, 5, 4, 3, 1, 0]),
        8: (13, [0, 5, 4, 4, 2, 1, 0]),
        9: (13, [0, 4, 4, 3, 2, 1, 0]),
        10: (14, [2, 4, 3, 2, 1]),
    }
    for y, (x_start, idxs) in center_cone.items():
        for dx, ci in enumerate(idxs):
            put(img, x_start + dx, y, C[ci])
    put(img, 13, 10, ASH[5])
    put(img, 19, 10, ASH[2])

    # 3) Right cone: shortest (y=5..10, 6px tall, 5px stout base x=21..25)
    right_cone = {
        5: (23, [0]),
        6: (22, [0, 5, 0]),
        7: (21, [0, 6, 4, 2, 0]),
        8: (21, [0, 5, 4, 2, 0]),
        9: (21, [0, 4, 3, 1, 0]),
        10: (22, [2, 3, 1]),
    }
    for y, (x_start, idxs) in right_cone.items():
        for dx, ci in enumerate(idxs):
            put(img, x_start + dx, y, C[ci])
    put(img, 21, 10, ASH[5])
    put(img, 24, 10, ASH[2])

    # Front thick white stone rim passing cleanly in front of ash bed & cone bases
    # y = 11: thick front rim top plane
    put(img, 4, 11, W[0])
    put(img, 5, 11, W[3])
    put(img, 6, 11, W[5])
    hspan(img, 7, 14, 11, W[6])
    hspan(img, 15, 20, 11, W[5])
    hspan(img, 21, 24, 11, W[4])
    put(img, 25, 11, W[3])
    put(img, 26, 11, W[2])
    put(img, 27, 11, W[0])

    # y = 12: shallow curved white stone front wall with stone texture
    put(img, 5, 12, W[0])
    put(img, 6, 12, W[3])
    hspan(img, 7, 11, 12, W[4])
    put(img, 9, 12, W[3])
    hspan(img, 12, 17, 12, W[3])
    put(img, 15, 12, W[2])
    hspan(img, 18, 22, 12, W[2])
    hspan(img, 23, 25, 12, W[1])
    put(img, 26, 12, W[0])

    # y = 13..14: curved lower stone dish base & outline
    hspan(img, 6, 8, 13, W[0])
    hspan(img, 9, 13, 13, W[2])
    hspan(img, 14, 22, 13, W[1])
    hspan(img, 23, 25, 13, W[0])
    hspan(img, 9, 22, 14, W[0])

    return img


def draw_watermelon_drum() -> Image.Image:
    """32x32: Squat green ceremonial drum on three block feet, broad cream hide top, deep alternating melon ribs."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    G = PAL["green"]
    CR = PAL["cream"]
    WD = PAL["wood"]
    SH = PAL["asphalt"]

    # 1. Ground contact shadow connecting the three block feet under the drum belly
    for y in range(27, 31):
        for x in range(4, 28):
            dx = (x - 15.5) / 12.0
            dy = (y - 28.2) / 2.2
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                put(img, x, y, SH[0] if d2 < 0.62 else SH[1])

    # 2. Left and right wooden block feet (tucked under the lower flanks of the drum)
    # Left block foot: x=4..8, y=23..28
    for y in range(23, 29):
        for x in range(4, 9):
            if x in (4, 8) or y in (23, 28):
                put(img, x, y, WD[0])
            elif y == 24:
                put(img, x, y, WD[2] if x < 7 else WD[1])
            else:
                if x == 5:
                    put(img, x, y, WD[5] if y < 27 else WD[4])
                elif x == 6:
                    put(img, x, y, WD[4] if y < 27 else WD[3])
                else:
                    put(img, x, y, WD[2])

    # Right block foot: x=23..27, y=23..28
    for y in range(23, 29):
        for x in range(23, 28):
            if x in (23, 27) or y in (23, 28):
                put(img, x, y, WD[0])
            elif y == 24:
                put(img, x, y, WD[1])
            else:
                if x in (24, 25):
                    put(img, x, y, WD[3] if (x == 24 and y < 27) else WD[2])
                else:
                    put(img, x, y, WD[1])

    # Center-front wooden block foot: x=13..18, y=25..29
    for y in range(25, 30):
        for x in range(13, 19):
            if x in (13, 18) or y in (25, 29):
                put(img, x, y, WD[0])
            elif y == 26:
                put(img, x, y, WD[2] if x < 17 else WD[1])
            else:
                if x == 14:
                    put(img, x, y, WD[5] if y == 27 else WD[4])
                elif x in (15, 16):
                    put(img, x, y, WD[4] if (x == 15 and y == 27) else WD[3])
                else:
                    put(img, x, y, WD[1])

    # 3. Squat bulging green melon-shaped drum sides with 7 deep alternating ribs
    hw_table = {
        9: 11.5,
        10: 12.0,
        11: 12.6,
        12: 13.2,
        13: 13.6,
        14: 13.9,
        15: 14.0,
        16: 14.0,
        17: 14.0,
        18: 13.9,
        19: 13.7,
        20: 13.3,
        21: 12.7,
        22: 11.8,
        23: 10.6,
        24: 9.1,
        25: 7.2,
    }
    u_grooves = [-0.75, -0.46, -0.18, 0.18, 0.46, 0.75]

    # Precompute cream hide collar bottom y per column x so ribs shade cleanly below it
    top_bevel_y = {}
    for x in range(5, 27):
        if x in (5, 26):
            top_bevel_y[x] = 8
        elif x in (6, 7, 24, 25):
            top_bevel_y[x] = 9
        elif x in (8, 9, 10, 21, 22, 23):
            top_bevel_y[x] = 10
        else:
            top_bevel_y[x] = 11
    collar_bot_y = {x: top_bevel_y[x] + 2 for x in range(5, 27)}
    collar_bot_y[4] = 9
    collar_bot_y[27] = 9

    groove_xs_by_y = {}
    span_by_y = {}
    for y, hw in hw_table.items():
        x_left = int(math.ceil(15.5 - hw))
        x_right = int(math.floor(15.5 + hw))
        span_by_y[y] = (x_left, x_right)
        groove_xs_by_y[y] = [int(round(15.5 + hw * ug)) for ug in u_grooves]

    for y, (x_left, x_right) in span_by_y.items():
        gxs = groove_xs_by_y[y]
        boundaries = [x_left] + gxs + [x_right]
        for x in range(x_left, x_right + 1):
            # Outer left/right outline of green drum shell
            if x == x_left or x == x_right:
                put(img, x, y, G[0])
                continue

            # Check if pixel falls on one of the 6 deep curved meridian grooves
            if x in gxs:
                g_color = G[1] if (x <= 13 and 13 <= y <= 19) else G[0]
                if x in collar_bot_y and y <= collar_bot_y[x] + 1:
                    g_color = G[0]
                put(img, x, y, g_color)
                continue

            # Determine which of the 7 ribs (0..6) this pixel belongs to
            rib_idx = 0
            for k in range(7):
                if boundaries[k] < x < boundaries[k + 1]:
                    rib_idx = k
                    break
            rib_l = boundaries[rib_idx] + 1
            rib_r = boundaries[rib_idx + 1] - 1
            rib_w = max(1, rib_r - rib_l + 1)
            local_pos = (x - rib_l) / max(1, rib_w - 1) if rib_w > 1 else 0.5

            # Alternating bright-green vs deep-green ribs + cylindrical & global top-left lighting
            is_bright_rib = (rib_idx % 2 == 1)
            if is_bright_rib:
                if rib_idx == 1:
                    base = 5 if (local_pos < 0.35 and 14 <= y <= 18) else (4 if local_pos < 0.7 else 3)
                elif rib_idx == 3:
                    base = 5 if (local_pos < 0.28 and 15 <= y <= 17) else (4 if local_pos < 0.55 else (3 if local_pos < 0.85 else 2))
                else:  # rib_idx == 5
                    base = 4 if (local_pos < 0.35 and 15 <= y <= 17) else (3 if local_pos < 0.55 else (2 if local_pos < 0.85 else 1))
            else:
                if rib_idx == 0:
                    base = 3 if (13 <= y <= 18 and local_pos < 0.6) else 2
                elif rib_idx == 2:
                    base = 4 if (local_pos < 0.3 and 15 <= y <= 16) else (3 if local_pos < 0.55 else (2 if local_pos < 0.85 else 1))
                elif rib_idx == 4:
                    base = 2 if local_pos < 0.5 else 1
                else:  # rib_idx == 6
                    base = 1

            # Vertical spherical falloff near bottom of squat melon
            if y >= 23:
                base = max(1, base - 1)
            if y >= 25:
                base = max(1, base - 1)

            # Cast shadow directly under the overhanging cream hide lip
            if x in collar_bot_y and y == collar_bot_y[x] + 1:
                base = max(1, base - 1)

            put(img, x, y, G[base])

    # Crisp green[0] curved lower contour + scalloped rib bulges along bottom of melon
    for y in range(20, 25):
        xl, xr = span_by_y[y]
        xl_next, xr_next = span_by_y[y + 1]
        for x in range(xl, xl_next):
            put(img, x, y, G[0])
        for x in range(xr_next + 1, xr + 1):
            put(img, x, y, G[0])

    xl25, xr25 = span_by_y[25]
    gxs25 = set(groove_xs_by_y[25])
    for x in range(xl25, xr25 + 1):
        if x in gxs25 or x in (xl25, xl25 + 1, xr25 - 1, xr25):
            put(img, x, 25, G[0])
        else:
            # 1px downward scalloped rib lobe at y=25 with green[0] outline at y=26
            put(img, x, 26, G[0])

    # 4. Broad cream hide top and stretched tacked collar
    top_rows = {
        3: (11, 20),
        4: (8, 23),
        5: (6, 25),
        6: (5, 26),
        7: (5, 26),
        8: (5, 26),
        9: (6, 25),
        10: (8, 23),
        11: (11, 20),
    }
    for y, (xl, xr) in top_rows.items():
        for x in range(xl, xr + 1):
            # Back and upper-side outline of cream hide
            if y == 3 or (y == 4 and (x <= 10 or x >= 21)) or (y == 5 and (x <= 7 or x >= 24)) or (y in (6, 7) and x in (5, 26)):
                put(img, x, y, CR[0])
                continue

            # Front bevel highlight where taut drumhead bends down into collar
            if y == top_bevel_y.get(x, -1):
                b_shade = CR[6] if x <= 15 else (CR[5] if x <= 21 else CR[4])
                put(img, x, y, b_shade)
                continue

            # Taut cream drumhead top plane with subtle concentric hide ring & top-left lighting
            dx = (x - 15.5) / 10.5
            dy = (y - 7.2) / 4.0
            r = math.sqrt(dx * dx + dy * dy)
            light = -0.65 * dx - 0.55 * dy
            if 0.48 <= r <= 0.64:
                shade = CR[5] if light > 0.15 else (CR[4] if light > -0.2 else CR[3])
            else:
                if light > 0.32:
                    shade = CR[6]
                elif light > -0.18:
                    shade = CR[5]
                elif light > -0.52:
                    shade = CR[4]
                else:
                    shade = CR[3]
            put(img, x, y, shade)

    # Stretched hide collar wrapping around upper drum rim with dark tack rivets
    for y in (7, 8, 9):
        put(img, 4, y, CR[0])
        put(img, 27, y, CR[0])

    tack_xs = {7, 11, 15, 20, 24}
    for x in range(5, 27):
        yb = top_bevel_y[x]
        # Vertical hide skirt row
        if x in tack_xs:
            put(img, x, yb + 1, CR[0])
        else:
            c_shade = CR[4] if x <= 9 else (CR[3] if x <= 16 else (CR[2] if x <= 21 else CR[1]))
            put(img, x, yb + 1, c_shade)
        # Hide collar bottom outline
        put(img, x, yb + 2, CR[0])

    return img


def draw_sandal(img: Image.Image, sx: int, sy: int, right_bay: bool = False) -> None:
    """Draw one 6x8 thick straw sandal facing toes forward (+y) at (sx..sx+5, sy..sy+7)."""
    ST = PAL["straw"]
    hi = ST[4] if right_bay else ST[5]
    mid_hi = ST[4]
    mid = ST[3]
    lo = ST[2]

    # Row 0 (sy): rounded heel back outline deep in cubby
    for dx in range(1, 5):
        put(img, sx + dx, sy, ST[0])

    # Row 1 (sy+1): shaded heel footbed emerging from cubby shadow
    row1 = [ST[0], lo, lo, lo, ST[1], ST[0]]
    for dx, col in enumerate(row1):
        put(img, sx + dx, sy + 1, col)

    # Row 2 (sy+2): woven midfoot sole
    row2 = [ST[0], mid, mid, mid, lo, ST[0]]
    for dx, col in enumerate(row2):
        put(img, sx + dx, sy + 2, col)

    # Row 3 (sy+3): V-strap side wings + bright woven footbed
    row3 = [ST[0], ST[1], mid_hi, mid, ST[1], ST[0]]
    for dx, col in enumerate(row3):
        put(img, sx + dx, sy + 3, col)

    # Row 4 (sy+4): V-strap converging forward toward toe post + lit front toe box
    row4 = [ST[0], hi, ST[1], ST[0], mid_hi, ST[0]]
    for dx, col in enumerate(row4):
        put(img, sx + dx, sy + 4, col)

    # Row 5 (sy+5): broad rounded straw toe bed in front of toe thong
    row5 = [ST[0], hi, mid_hi, mid_hi, mid, ST[0]]
    for dx, col in enumerate(row5):
        put(img, sx + dx, sy + 5, col)

    # Row 6 (sy+6): thick braided vertical front edge of straw sole
    row6 = [ST[0], mid, lo, mid, ST[1], ST[0]]
    for dx, col in enumerate(row6):
        put(img, sx + dx, sy + 6, col)

    # Row 7 (sy+7): rounded front toe bottom outline resting on shelf
    for dx in range(1, 5):
        put(img, sx + dx, sy + 7, ST[0])


def draw_pilgrim_sandal_bench() -> Image.Image:
    """48x32: Broad cedar bench with one upturned armrest end & two open lower spaces holding pairs of straw sandals."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    CD = PAL["cedar"]
    SH = PAL["pavement"]

    # 1. Soft opaque contact shadow under the bench feet and lower rail
    hspan(img, 5, 44, 29, SH[1])
    hspan(img, 8, 22, 29, SH[0])
    hspan(img, 26, 40, 29, SH[0])
    hspan(img, 5, 8, 30, SH[0])
    put(img, 9, 30, SH[1])
    hspan(img, 23, 26, 30, SH[0])
    put(img, 27, 30, SH[1])
    hspan(img, 41, 44, 30, SH[0])
    put(img, 45, 30, SH[1])

    # 2. Lower bench structure: two open cubby spaces (x=8..22 and x=26..40), three vertical supports, and bottom shelf
    # Fill recessed dark cedar interior & lower shelf floor of both open spaces (y=18..26)
    for bx0, bx1, is_right in ((8, 22, False), (26, 40, True)):
        for y in range(18, 27):
            for x in range(bx0, bx1 + 1):
                if y <= 19 or x == bx0 or x == bx1:
                    col = CD[0]
                elif y <= 22:
                    col = CD[1]
                elif y <= 24:
                    col = CD[1] if is_right else CD[2]
                else:
                    col = CD[2] if (not is_right or y == 26) else CD[1]
                put(img, x, y, col)

        # Front thickness of lower cedar shelf plank (y=27) + bottom outline (y=28)
        for x in range(bx0, bx1 + 1):
            put(img, x, 27, CD[2] if is_right else CD[3])
            put(img, x, 28, CD[0])

    # Three vertical cedar supports / legs extending down to feet at y=29:
    # Left leg: x=5..7 (y=13..29)
    for y in range(13, 30):
        put(img, 5, y, CD[0])
        if y == 29:
            put(img, 6, y, CD[0])
            put(img, 7, y, CD[0])
        elif y == 13:
            put(img, 6, y, CD[2])
            put(img, 7, y, CD[0])
        else:
            put(img, 6, y, CD[4] if y < 25 else CD[3])
            put(img, 7, y, CD[2] if y < 27 else (CD[3] if y == 27 else CD[0]))

    # Center divider support: x=23..25 (y=18..29)
    for y in range(18, 30):
        if y == 29:
            hspan(img, 23, 25, 29, CD[0])
        elif y == 18:
            put(img, 23, y, CD[0])
            put(img, 24, y, CD[2])
            put(img, 25, y, CD[0])
        else:
            put(img, 23, y, CD[2] if y < 28 else CD[0])
            put(img, 24, y, CD[4] if y < 24 else CD[3])
            put(img, 25, y, CD[0] if y < 27 else (CD[2] if y == 27 else CD[0]))

    # Right leg: x=41..43 (y=18..29)
    for y in range(18, 30):
        put(img, 43, y, CD[0])
        if y == 29:
            put(img, 41, y, CD[0])
            put(img, 42, y, CD[0])
        elif y == 18:
            put(img, 41, y, CD[0])
            put(img, 42, y, CD[1])
        else:
            put(img, 41, y, CD[1] if y < 27 else (CD[2] if y == 27 else CD[0]))
            put(img, 42, y, CD[3] if y < 24 else CD[2])

    # 3. Two pairs of thick straw sandals (toes forward) inside the two open spaces
    # Pair 1 in left open space (x=8..22, y=19..26)
    draw_sandal(img, 9, 19, right_bay=False)
    draw_sandal(img, 16, 19, right_bay=False)

    # Pair 2 in right open space (x=26..40, y=19..26)
    draw_sandal(img, 27, 19, right_bay=True)
    draw_sandal(img, 34, 19, right_bay=True)

    # 4. Broad 3-plank cedar bench seat (x=11..45) sweeping smoothly into upturned left armrest (x=2..10)
    def lift_at(x: int) -> int:
        if x >= 11:
            return 0
        return {10: 1, 9: 2, 8: 3, 7: 4, 6: 5, 5: 5, 4: 5}[x]

    # Outer left outline of upturned armrest at x=2 and rounded scroll column x=3
    for y in range(4, 12):
        put(img, 2, y, CD[0])

    put(img, 3, 3, CD[0])
    for y in range(4, 10):
        put(img, 3, y, CD[3] if y in (5, 8) else CD[5])
    put(img, 3, 10, CD[3])
    put(img, 3, 11, CD[2])
    put(img, 3, 12, CD[0])

    # Main upturned curve + broad horizontal 3-slat cedar seat across x=4..44
    grain_highlights = {(15, 9), (16, 9), (17, 9), (22, 11), (23, 11), (29, 8), (30, 8), (35, 12), (36, 12)}
    grain_midtones = {(19, 12), (20, 12), (26, 9), (27, 9), (32, 11), (33, 11), (39, 9), (40, 9), (41, 12)}

    for x in range(4, 45):
        L = lift_at(x)
        # Back outline of cedar seat/armrest
        put(img, x, 7 - L, CD[0])

        # 7px-deep top plane (3 broad cedar planks separated by 2 horizontal plank seams)
        for dy in range(8, 15):
            y = dy - L
            is_seam = (dy in (10, 13))
            is_front_bevel = (dy == 14)

            if x <= 6:
                # Top bolster crest of upturned armrest (catches direct top-left light)
                if is_seam:
                    col = CD[3]
                elif is_front_bevel or dy == 8:
                    col = CD[6]
                else:
                    col = CD[5]
            elif x <= 10:
                # Inner right-facing slope of upturned armrest curving into seat
                if is_seam:
                    col = CD[2]
                elif is_front_bevel:
                    col = CD[5]
                else:
                    col = CD[4] if dy >= 11 else CD[3]
            elif x <= 12:
                # Subtle crook transition at base of armrest
                if is_seam:
                    col = CD[2]
                elif is_front_bevel:
                    col = CD[5]
                else:
                    col = CD[4]
            elif x <= 28:
                # Well-lit left/center broad cedar seat
                if is_seam:
                    col = CD[3]
                elif is_front_bevel:
                    col = CD[6] if x <= 25 else CD[5]
                elif (x, y) in grain_highlights:
                    col = CD[6]
                elif (x, y) in grain_midtones:
                    col = CD[4]
                else:
                    col = CD[5]
            else:
                # Gently shaded right half of cedar seat
                if is_seam:
                    col = CD[2]
                elif is_front_bevel:
                    col = CD[5] if x <= 38 else CD[4]
                elif (x, y) in grain_highlights:
                    col = CD[5]
                elif (x, y) in grain_midtones:
                    col = CD[3]
                else:
                    col = CD[4]

            put(img, x, y, col)

        # 2px thick front plank apron + underside outline
        y_f1 = 15 - L
        y_f2 = 16 - L
        y_bot = 17 - L
        if x <= 6:
            put(img, x, y_f1, CD[4])
            put(img, x, y_f2, CD[3])
        elif x <= 28:
            put(img, x, y_f1, CD[3])
            put(img, x, y_f2, CD[2])
        else:
            put(img, x, y_f1, CD[2])
            put(img, x, y_f2, CD[1])
        put(img, x, y_bot, CD[0])

    # Rightmost vertical outline of overhanging cedar seat plank (x=45, y=8..16)
    for y in range(8, 17):
        put(img, 45, y, CD[0])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-incense-cone-tray", (32, 16), draw_incense_cone_tray()),
        ("fa-temple-watermelon-drum", (32, 32), draw_watermelon_drum()),
        ("fa-temple-pilgrim-sandal-bench", (48, 32), draw_pilgrim_sandal_bench()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()