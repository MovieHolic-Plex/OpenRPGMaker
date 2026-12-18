import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE = {
    "ink": ["#1a1226", "#2b203f", "#3d2f52"],
    "concrete": [
        "#3a3452",
        "#544c68",
        "#706a80",
        "#908a94",
        "#b0aaa6",
        "#cdc8ba",
        "#e6e2d0",
    ],
    "pavement": [
        "#2a2640",
        "#403a56",
        "#5a546c",
        "#767084",
        "#948e98",
        "#b2aca8",
        "#cec8bc",
    ],
    "asphalt": [
        "#1c1a2c",
        "#2a2838",
        "#3a3848",
        "#4c4a5a",
        "#615f6e",
        "#787684",
    ],
    "steel": [
        "#1c1c2c",
        "#30303f",
        "#484a58",
        "#646874",
        "#848a92",
        "#a8aeb0",
        "#cdd2d0",
    ],
    "tile": [
        "#1e2440",
        "#2c3858",
        "#3e5070",
        "#546a88",
        "#7088a0",
        "#92a8b8",
        "#b8c8d0",
    ],
    "glass": [
        "#0e1630",
        "#162a4a",
        "#224868",
        "#346a86",
        "#5490a8",
        "#86b8c8",
        "#c4e0e4",
    ],
    "white": [
        "#6e6a84",
        "#9490a4",
        "#b4b0be",
        "#d0ccd4",
        "#e4e0e2",
        "#f2eeea",
        "#fcfaf4",
    ],
    "coolwhite": [
        "#5c6480",
        "#8088a0",
        "#a4acbe",
        "#c4cad6",
        "#dde2e8",
        "#eef2f2",
    ],
    "cream": [
        "#5e4f5c",
        "#857466",
        "#ab9a78",
        "#cdbd92",
        "#e4d6a8",
        "#f2e8c4",
        "#faf3dc",
    ],
    "kinari": [
        "#6e5a6a",
        "#94808a",
        "#b8a49e",
        "#d6c4b4",
        "#ecd6c6",
        "#f6ead8",
    ],
    "stone": [
        "#2b203f",
        "#4a3a52",
        "#6d6363",
        "#928484",
        "#aa9a94",
        "#c4b8ac",
        "#dcd4c4",
    ],
    "flagstone": [
        "#2a2a30",
        "#44443e",
        "#605f52",
        "#7e7c68",
        "#9c9a82",
        "#bab8a0",
    ],
    "wood": [
        "#1e1420",
        "#33202a",
        "#4a2e2c",
        "#633f2e",
        "#7e5536",
        "#9b6f44",
        "#b88c5c",
    ],
    "cedar": [
        "#3b2634",
        "#5a3b38",
        "#7a543e",
        "#9a7048",
        "#b88e5c",
        "#d2ac78",
        "#e6c898",
    ],
    "darkwood": [
        "#140c14",
        "#22141c",
        "#331e22",
        "#462a28",
        "#5c3a30",
        "#744e3c",
    ],
    "floorwood": [
        "#3c1e24",
        "#5c3020",
        "#804818",
        "#a4662c",
        "#c48a48",
        "#dcb070",
    ],
    "rooftile": [
        "#2b203f",
        "#562945",
        "#7a3440",
        "#a04a38",
        "#c67832",
        "#e0a04c",
        "#ecdb95",
    ],
    "brick": [
        "#2e1830",
        "#4a2236",
        "#6b2c2b",
        "#893437",
        "#a8503e",
        "#c47452",
        "#dc9c74",
    ],
    "soil": ["#2a1a24", "#44282a", "#604034", "#7e5c44", "#9c7a5a", "#b89a78"],
    "straw": ["#3c3020", "#5f5230", "#857644", "#aa9c5c", "#cabe7c", "#e4dca4"],
    "foliage": [
        "#0e2024",
        "#163428",
        "#204c2c",
        "#2f6a36",
        "#4b8c3c",
        "#73b83e",
        "#a4d468",
    ],
    "moss": ["#232a1c", "#3a4526", "#566432", "#768644", "#98a85e", "#bcc884"],
    "red": ["#3a1030", "#641a30", "#8e2a30", "#b84434", "#d86a44", "#ee9a6a"],
    "orange": [
        "#4a2028",
        "#783420",
        "#a85420",
        "#d07a2c",
        "#e8a448",
        "#f6cc7c",
    ],
    "yellow": [
        "#4a3020",
        "#7a5420",
        "#aa8024",
        "#d4ac38",
        "#ecd060",
        "#f8eca0",
    ],
    "green": [
        "#0e2a2c",
        "#164838",
        "#247048",
        "#3c9858",
        "#68bc74",
        "#a0dca0",
    ],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": [
        "#2c1024",
        "#4c1428",
        "#701c2c",
        "#942c30",
        "#b44c3c",
        "#d07850",
    ],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": [
        "#604034",
        "#7e5c44",
        "#8d6b4f",
        "#9c7a5a",
        "#a98866",
        "#b89a78",
    ],
    "tarmac": [
        "#2a2838",
        "#3a3848",
        "#434151",
        "#4c4a5a",
        "#565464",
        "#615f6e",
    ],
    "lane": ["#6f6a7c", "#7c7786", "#85808d", "#8d8894", "#969199", "#a09ba1"],
    "kawara": [
        "#1b1a33",
        "#2a2c4a",
        "#3b4263",
        "#51597c",
        "#6a7592",
        "#8a94a8",
        "#adb3ba",
        "#d2d2cc",
    ],
    "ibushi": [
        "#1f1c2e",
        "#302e42",
        "#464558",
        "#5f5f70",
        "#7c7d88",
        "#9c9ca0",
        "#bdbcb6",
        "#dcd9cc",
    ],
    "kuro": [
        "#14121f",
        "#201e30",
        "#2f2e42",
        "#414257",
        "#575a6c",
        "#727685",
        "#949aa2",
        "#b9bdbc",
    ],
    "cha": [
        "#24142a",
        "#3d1f30",
        "#5a2e33",
        "#77423a",
        "#95593f",
        "#b47a4c",
        "#d0a068",
        "#e8c890",
    ],
    "midori": [
        "#12222c",
        "#1c3638",
        "#2a4e48",
        "#3d6a5a",
        "#588868",
        "#7ea67e",
        "#a8c49a",
        "#d0dcb8",
    ],
    "aka": [
        "#2b1430",
        "#4a1c34",
        "#6e2a36",
        "#8e3c38",
        "#ac5640",
        "#c87850",
        "#e0a070",
        "#f0cc9c",
    ],
}


def hex_to_rgb(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RAMP_RGBA = {
    name: [(*hex_to_rgb(hx), 255) for hx in shades]
    for name, shades in PALETTE.items()
}

ALLOWED_RGB = {
    hex_to_rgb(hx) for shades in PALETTE.values() for hx in shades
}


def col(ramp, idx):
    return RAMP_RGBA[ramp][idx]


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(
            f"{sprite_id}: expected size {expected_size}, got {img.size}"
        )
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(
                    f"{sprite_id}: invalid alpha {a} at ({x}, {y})"
                )
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: non-palette RGB ({r}, {g}, {b}) at ({x}, {y})"
                )


def draw_badger_statue():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Opaque contact shadow under plinth
    hline(img, 3, 28, 30, col("asphalt", 0))
    px(img, 2, 30, col("asphalt", 1))
    px(img, 29, 30, col("asphalt", 1))
    vline(img, 29, 27, 29, col("asphalt", 1))

    # Single rectangular granite plinth (x=2..28, y=19..29)
    # Top plane (y=19..23, 5px visible depth)
    hline(img, 2, 20, 19, col("pavement", 1))
    hline(img, 21, 28, 19, col("pavement", 0))
    vline(img, 2, 20, 23, col("pavement", 1))
    vline(img, 28, 20, 23, col("pavement", 0))
    rect(img, 3, 20, 27, 22, col("pavement", 4))
    rect(img, 3, 20, 14, 21, col("pavement", 5))
    px(img, 4, 21, col("pavement", 3))
    px(img, 26, 20, col("pavement", 3))
    # Cast shadow on plinth top under statue and ball
    rect(img, 6, 21, 26, 22, col("pavement", 2))
    hline(img, 8, 25, 22, col("pavement", 1))
    # Front bevel lip of plinth top
    hline(img, 3, 13, 23, col("pavement", 6))
    hline(img, 14, 22, 23, col("pavement", 5))
    hline(img, 23, 27, 23, col("pavement", 4))

    # Front face of plinth (y=24..29, 6px height)
    vline(img, 2, 24, 29, col("pavement", 0))
    vline(img, 28, 24, 29, col("pavement", 0))
    hline(img, 2, 28, 29, col("pavement", 0))
    hline(img, 3, 10, 24, col("pavement", 3))
    hline(img, 11, 21, 24, col("pavement", 2))
    hline(img, 22, 27, 24, col("pavement", 1))

    # Recessed dwarven frieze band (y=25..27)
    rect(img, 3, 25, 4, 27, col("pavement", 4))
    vline(img, 4, 25, 27, col("pavement", 3))
    rect(img, 26, 25, 27, 27, col("pavement", 2))
    vline(img, 27, 25, 27, col("pavement", 1))
    rect(img, 5, 25, 25, 27, col("pavement", 1))
    for kx in (6, 11, 16, 21):
        rect(img, kx, 25, kx + 3, 27, col("pavement", 3))
        px(img, kx, 25, col("pavement", 4))
        px(img, kx + 1, 25, col("pavement", 4))
        px(img, kx + 1, 26, col("pavement", 1))
        px(img, kx + 2, 26, col("pavement", 1))

    # Lower plinth step molding (y=28)
    hline(img, 3, 11, 28, col("pavement", 4))
    hline(img, 12, 21, 28, col("pavement", 3))
    hline(img, 22, 27, 28, col("pavement", 2))

    # Pale granite ball on right side of plinth (x=18..27, y=12..21)
    ball_spans = {
        12: (21, 24),
        13: (19, 26),
        14: (18, 27),
        15: (18, 27),
        16: (18, 27),
        17: (18, 27),
        18: (18, 27),
        19: (18, 27),
        20: (19, 26),
        21: (21, 24),
    }
    for y, (x0, x1) in ball_spans.items():
        for x in range(x0, x1 + 1):
            is_border = (
                x == x0
                or x == x1
                or y in (12, 21)
                or (y == 13 and x in (19, 20, 25, 26))
                or (y == 20 and x in (19, 20, 25, 26))
            )
            if is_border:
                if x <= 23 and y <= 16:
                    px(img, x, y, col("concrete", 1))
                else:
                    px(img, x, y, col("concrete", 0))
            else:
                dist = math.hypot(x - 20.6, y - 14.4)
                if dist < 1.6:
                    shade = 6
                elif dist < 3.1:
                    shade = 5
                elif dist < 4.7:
                    shade = 4
                elif dist < 6.0:
                    shade = 3
                else:
                    shade = 2
                px(img, x, y, col("concrete", shade))

    # Granite mineral flecks on ball
    px(img, 22, 15, col("concrete", 3))
    px(img, 23, 14, col("concrete", 6))
    px(img, 21, 18, col("concrete", 4))
    px(img, 24, 18, col("concrete", 1))

    # Far bronze foreleg reaching onto upper-left of granite ball
    hline(img, 16, 19, 13, col("cha", 1))
    hline(img, 16, 20, 14, col("cha", 4))
    px(img, 19, 13, col("cha", 5))
    px(img, 20, 13, col("cha", 6))
    px(img, 21, 13, col("cha", 6))
    px(img, 21, 14, col("concrete", 2))

    # Bronze badger body (low stepped arch on left-center of plinth)
    # Stubby tail (x=3..5, y=16..19)
    px(img, 3, 17, col("cha", 0))
    px(img, 3, 18, col("cha", 0))
    px(img, 4, 16, col("cha", 1))
    px(img, 4, 17, col("cha", 5))
    px(img, 4, 18, col("cha", 3))
    px(img, 4, 19, col("cha", 0))

    body_cols = {
        5: (13, 19),
        6: (11, 20),
        7: (9, 20),
        8: (8, 19),
        9: (8, 19),
        10: (8, 19),
        11: (8, 19),
        12: (8, 19),
        13: (9, 18),
        14: (10, 18),
        15: (11, 17),
    }
    for x, (y0, y1) in body_cols.items():
        for y in range(y0, y1 + 1):
            if y == y0:
                px(img, x, y, col("cha", 1 if x <= 12 else 0))
            elif y == y1:
                px(img, x, y, col("cha", 0))
            elif y <= y0 + 2:
                px(img, x, y, col("cha", 6 if 8 <= x <= 12 else 5))
            elif y <= 13:
                px(img, x, y, col("cha", 5 if x <= 11 else 4))
            elif y <= 16:
                px(img, x, y, col("cha", 4 if x <= 10 else 3))
            else:
                px(img, x, y, col("cha", 2 if y < y1 - 1 else 1))

    # Shoulder specular sheen and sculpted bronze fur texture
    px(img, 9, 9, col("cha", 7))
    px(img, 10, 9, col("cha", 7))
    px(img, 11, 10, col("cha", 7))
    px(img, 7, 13, col("cha", 5))
    px(img, 9, 14, col("cha", 5))
    px(img, 8, 16, col("cha", 2))

    # Stout hind leg and planted paw on plinth (x=6..11, y=15..22)
    vline(img, 5, 14, 19, col("cha", 0))
    rect(img, 6, 15, 8, 19, col("cha", 4))
    vline(img, 6, 16, 20, col("cha", 0))
    px(img, 7, 15, col("cha", 5))
    px(img, 8, 18, col("cha", 2))
    px(img, 9, 19, col("cha", 3))
    hline(img, 7, 10, 20, col("cha", 4))
    hline(img, 7, 11, 21, col("cha", 5))
    px(img, 7, 21, col("cha", 2))
    px(img, 9, 21, col("cha", 6))
    px(img, 10, 21, col("cha", 7))
    px(img, 11, 21, col("cha", 6))
    hline(img, 7, 11, 22, col("cha", 0))

    # Near foreleg and splayed forepaw leaning on granite ball (x=12..20, y=14..18)
    hline(img, 13, 19, 15, col("cha", 1))
    hline(img, 12, 16, 15, col("cha", 5))
    hline(img, 13, 19, 16, col("cha", 5))
    hline(img, 14, 19, 17, col("cha", 4))
    px(img, 13, 17, col("cha", 3))
    hline(img, 14, 19, 18, col("cha", 0))
    # Bronze claws gripping front-left of ball
    px(img, 20, 16, col("cha", 7))
    px(img, 20, 17, col("cha", 6))
    px(img, 19, 18, col("cha", 5))
    px(img, 21, 16, col("concrete", 2))
    px(img, 21, 17, col("concrete", 1))
    px(img, 20, 18, col("concrete", 1))

    # Sculpted bronze badger head with classic striped mask (x=12..19, y=7..13)
    # Far ear tip
    px(img, 16, 7, col("cha", 0))
    px(img, 16, 8, col("cha", 4))
    # Near rounded badger ear
    px(img, 12, 7, col("cha", 1))
    px(img, 13, 7, col("cha", 1))
    px(img, 12, 8, col("cha", 6))
    px(img, 13, 8, col("cha", 2))

    # Head base outline
    hline(img, 14, 15, 7, col("cha", 1))
    px(img, 17, 8, col("cha", 0))
    px(img, 18, 9, col("cha", 0))
    px(img, 19, 10, col("cha", 0))
    hline(img, 14, 17, 13, col("cha", 0))

    # Bright polished medial head/snout stripe
    px(img, 14, 8, col("cha", 6))
    px(img, 15, 8, col("cha", 7))
    px(img, 15, 9, col("cha", 6))
    px(img, 16, 9, col("cha", 7))
    px(img, 17, 9, col("cha", 5))
    px(img, 17, 10, col("cha", 6))
    px(img, 18, 10, col("cha", 6))

    # Dark patinated bronze eye-mask stripe + glinting eye
    px(img, 13, 9, col("cha", 2))
    px(img, 14, 9, col("cha", 1))
    px(img, 13, 10, col("cha", 3))
    px(img, 14, 10, col("cha", 1))
    px(img, 15, 10, col("cha", 7))
    px(img, 16, 10, col("cha", 1))
    px(img, 16, 11, col("cha", 1))
    px(img, 17, 11, col("cha", 2))

    # Bright polished bronze cheek stripe
    px(img, 13, 11, col("cha", 5))
    px(img, 14, 11, col("cha", 6))
    px(img, 15, 11, col("cha", 7))
    px(img, 14, 12, col("cha", 5))
    px(img, 15, 12, col("cha", 6))
    px(img, 16, 12, col("cha", 6))
    px(img, 17, 12, col("cha", 4))

    # Dark bronze nose tip
    px(img, 18, 11, col("cha", 1))
    px(img, 19, 11, col("cha", 0))
    px(img, 19, 12, col("cha", 0))
    px(img, 18, 12, col("cha", 1))

    return img


def draw_bread_drawer_table():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # Opaque contact shadow under squat iron pedestal
    hline(img, 9, 38, 30, col("asphalt", 0))
    px(img, 8, 30, col("asphalt", 1))
    px(img, 39, 30, col("asphalt", 1))
    px(img, 39, 29, col("asphalt", 1))

    # Squat iron pedestal (x=9..38, y=16..29)
    # Flared base top bevels (y=25..26)
    hline(img, 10, 15, 25, col("steel", 5))
    px(img, 10, 25, col("steel", 0))
    hline(img, 32, 37, 25, col("steel", 4))
    px(img, 37, 25, col("steel", 0))

    hline(img, 9, 38, 26, col("steel", 2))
    px(img, 9, 26, col("steel", 0))
    px(img, 38, 26, col("steel", 0))
    hline(img, 10, 15, 26, col("steel", 4))
    hline(img, 32, 36, 26, col("steel", 3))
    px(img, 37, 26, col("steel", 1))

    # Heavy pedestal base block (y=27..29)
    rect(img, 9, 27, 38, 29, col("steel", 2))
    vline(img, 9, 27, 29, col("steel", 0))
    vline(img, 38, 27, 29, col("steel", 0))
    hline(img, 9, 38, 29, col("steel", 0))

    rect(img, 10, 27, 15, 28, col("steel", 3))
    vline(img, 10, 27, 28, col("steel", 4))
    px(img, 12, 27, col("steel", 6))

    # Recessed central iron cross-beam under overhanging drawer
    hline(img, 16, 31, 27, col("steel", 0))
    hline(img, 16, 31, 28, col("steel", 1))
    px(img, 19, 28, col("steel", 3))
    px(img, 28, 28, col("steel", 3))

    rect(img, 32, 27, 37, 28, col("steel", 2))
    vline(img, 37, 27, 28, col("steel", 1))
    px(img, 35, 27, col("steel", 5))

    # Squat vertical iron column cheeks flanking the drawer (y=16..24)
    for y in range(16, 25):
        px(img, 10, y, col("steel", 0))
        px(img, 11, y, col("steel", 4))
        px(img, 12, y, col("steel", 3))
        px(img, 13, y, col("steel", 1))

        px(img, 34, y, col("steel", 1))
        px(img, 35, y, col("steel", 3))
        px(img, 36, y, col("steel", 2))
        px(img, 37, y, col("steel", 0))

    for ry in (19, 22):
        px(img, 11, ry, col("steel", 6))
        px(img, 12, ry, col("steel", 1))
        px(img, 35, ry, col("steel", 5))
        px(img, 36, ry, col("steel", 0))

    # Octagonal oak tabletop top-plane scanlines (y=2..14, x=4..43)
    top_spans = {
        2: (13, 34),
        3: (11, 36),
        4: (9, 38),
        5: (7, 40),
        6: (5, 42),
        7: (4, 43),
        8: (4, 43),
        9: (4, 43),
        10: (5, 42),
        11: (7, 40),
        12: (9, 38),
        13: (11, 36),
        14: (13, 34),
    }

    # Compute front-edge y_top for each column x=4..43 to extrude 4px thick oak rim
    front_y = {}
    for y, (x0, x1) in top_spans.items():
        for x in range(x0, x1 + 1):
            if x not in front_y or y > front_y[x]:
                front_y[x] = y

    for x in range(4, 44):
        yt = front_y[x]
        for dy in range(1, 5):
            yy = yt + dy
            if x == 4 or x == 43 or dy == 4:
                px(img, x, yy, col("wood", 0))
            elif x < 13:
                # Left-front octagonal facet (medium-lit oak)
                px(img, x, yy, col("wood", 4 if dy <= 2 else 3))
            elif x <= 34:
                # Center-front octagonal facet
                px(img, x, yy, col("wood", 3 if dy <= 2 else 2))
            else:
                # Right-front octagonal facet (shaded oak)
                px(img, x, yy, col("wood", 2 if dy <= 2 else 1))

    # Iron corner brackets on octagonal rim vertices (x=12..13 and x=34..35)
    vline(img, 12, 14, 16, col("steel", 4))
    vline(img, 13, 15, 17, col("steel", 2))
    vline(img, 34, 15, 17, col("steel", 2))
    vline(img, 35, 14, 16, col("steel", 1))

    # Draw octagonal oak top plane (y=2..14)
    for y, (x0, x1) in top_spans.items():
        for x in range(x0, x1 + 1):
            if y == 2:
                px(img, x, y, col("wood", 1 if x <= 28 else 0))
            elif x == x0:
                px(img, x, y, col("wood", 1 if y <= 10 else 0))
            elif x == x1:
                px(img, x, y, col("wood", 0))
            elif y == front_y[x]:
                # Crisp front-top bevel highlight above the thick apron
                if x < 13:
                    px(img, x, y, col("cedar", 5))
                elif x <= 34:
                    px(img, x, y, col("wood", 6))
                else:
                    px(img, x, y, col("wood", 4))
            elif y == 3 or x == x0 + 1:
                px(img, x, y, col("wood", 6))
            else:
                if x < 20:
                    shade = 5
                elif x < 34:
                    shade = 4
                else:
                    shade = 3
                px(img, x, y, col("wood", shade))

    # Horizontal oak plank seams and woodgrain texture across top plane
    for sy in (5, 8, 11):
        x0, x1 = top_spans[sy]
        for x in range(x0 + 2, x1 - 1):
            if sy < front_y[x]:
                px(img, x, sy, col("wood", 2))
                if sy + 1 < front_y[x] and x < 31:
                    px(img, x, sy + 1, col("wood", 6 if x < 20 else 5))

    # Staggered vertical plank joints and subtle woodgrain streaks
    for jx, jy0, jy1 in ((19, 3, 4), (31, 6, 7), (16, 9, 10), (29, 12, 13)):
        vline(img, jx, jy0, jy1, col("wood", 2))
    hline(img, 10, 14, 7, col("wood", 6))
    hline(img, 22, 27, 10, col("wood", 5))
    hline(img, 33, 38, 7, col("wood", 2))

    # Flush iron corner studs around octagonal top perimeter
    for sx, sy in (
        (14, 3),
        (33, 3),
        (6, 7),
        (41, 7),
        (6, 9),
        (41, 9),
        (14, 13),
        (33, 13),
    ):
        px(img, sx, sy, col("steel", 4 if sx < 30 else 3))

    # Broad drawer pulled forward from center apron (x=14..33, y=15..21)
    vline(img, 14, 15, 20, col("wood", 0))
    vline(img, 15, 15, 20, col("wood", 5))
    px(img, 15, 15, col("wood", 2))
    vline(img, 32, 15, 20, col("wood", 3))
    px(img, 32, 15, col("wood", 1))
    vline(img, 33, 15, 20, col("wood", 0))
    rect(img, 16, 15, 31, 20, col("darkwood", 0))
    hline(img, 16, 31, 16, col("darkwood", 1))

    # Two domed rye loaves nestled side by side inside the pulled-out drawer
    def draw_rye_loaf(lx):
        loaf_rows = {
            15: (lx + 2, lx + 5),
            16: (lx + 1, lx + 6),
            17: (lx, lx + 7),
            18: (lx, lx + 7),
            19: (lx, lx + 7),
            20: (lx, lx + 7),
        }
        for y, (x0, x1) in loaf_rows.items():
            for x in range(x0, x1 + 1):
                if x == x1:
                    px(img, x, y, col("cha", 0))
                elif (
                    y == 15
                    or (y == 16 and x in (x0, x1 - 1))
                    or (x == x0 and y >= 17)
                ):
                    px(img, x, y, col("cha", 1 if x < lx + 5 else 0))
                else:
                    dx = x - (lx + 2.5)
                    dy = y - 16.8
                    d = math.hypot(dx, dy)
                    if d < 1.9:
                        px(img, x, y, col("floorwood", 4))
                    elif d < 3.2:
                        px(img, x, y, col("floorwood", 3))
                    else:
                        px(img, x, y, col("floorwood", 2))

        # Diagonal flour-dusted rye score slashes across each domed crust
        px(img, lx + 2, 17, col("cream", 4))
        px(img, lx + 3, 16, col("cream", 4))
        px(img, lx + 2, 16, col("floorwood", 5))

        px(img, lx + 4, 18, col("cream", 4))
        px(img, lx + 5, 17, col("cream", 4))
        px(img, lx + 4, 17, col("floorwood", 5))

    draw_rye_loaf(16)
    draw_rye_loaf(24)

    # Drawer front board (x=13..34, y=21..26) overlapping bottom of loaves
    px(img, 13, 21, col("wood", 0))
    hline(img, 14, 25, 21, col("cedar", 5))
    hline(img, 26, 33, 21, col("wood", 5))
    px(img, 34, 21, col("wood", 0))

    rect(img, 13, 22, 34, 26, col("wood", 3))
    vline(img, 13, 22, 26, col("wood", 0))
    vline(img, 34, 22, 26, col("wood", 0))
    hline(img, 13, 34, 26, col("wood", 0))
    hline(img, 14, 26, 22, col("wood", 5))
    hline(img, 27, 33, 22, col("wood", 4))
    rect(img, 14, 23, 21, 24, col("wood", 4))
    hline(img, 14, 33, 25, col("wood", 2))

    # Corner iron pins and forged iron drawer pull (x=21..26, y=23..25)
    px(img, 15, 23, col("steel", 4))
    px(img, 32, 23, col("steel", 3))
    px(img, 21, 23, col("steel", 3))
    px(img, 26, 23, col("steel", 2))
    hline(img, 21, 26, 24, col("steel", 5))
    px(img, 22, 24, col("steel", 6))
    px(img, 23, 24, col("steel", 6))
    hline(img, 21, 26, 25, col("steel", 0))

    return img


def draw_rivet_mirror():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Opaque contact shadow under washstand piers and central arch
    hline(img, 3, 28, 30, col("asphalt", 0))
    px(img, 2, 30, col("asphalt", 1))
    px(img, 29, 30, col("asphalt", 1))
    px(img, 29, 29, col("asphalt", 1))
    hline(img, 11, 20, 29, col("asphalt", 0))

    # Low granite washstand (x=2..29, y=18..29)
    # Top plane with clipped rear corners (y=18..22)
    hline(img, 4, 27, 18, col("concrete", 1))
    px(img, 27, 18, col("concrete", 0))
    hline(img, 3, 28, 19, col("concrete", 4))
    px(img, 3, 19, col("concrete", 1))
    px(img, 28, 19, col("concrete", 0))

    rect(img, 2, 20, 29, 22, col("concrete", 4))
    vline(img, 2, 20, 22, col("concrete", 1))
    vline(img, 29, 20, 22, col("concrete", 0))
    rect(img, 3, 20, 9, 21, col("concrete", 5))

    # Shallow carved rectangular wash-basin tray on washstand top (x=9..22, y=19..21)
    hline(img, 9, 22, 19, col("concrete", 1))
    rect(img, 9, 20, 22, 21, col("concrete", 3))
    vline(img, 9, 20, 21, col("concrete", 2))
    vline(img, 22, 20, 21, col("concrete", 4))
    hline(img, 10, 17, 21, col("concrete", 4))

    # Front lip highlight of granite washstand top (y=22)
    hline(img, 3, 13, 22, col("concrete", 6))
    hline(img, 14, 23, 22, col("concrete", 5))
    hline(img, 24, 28, col("concrete", 4)[0] if False else 22, col("concrete", 4))

    # Countertop front fascia and underside shadow (y=23..24)
    hline(img, 3, 14, 23, col("concrete", 4))
    hline(img, 15, 24, 23, col("concrete", 3))
    hline(img, 25, 28, 23, col("concrete", 2))
    px(img, 2, 23, col("concrete", 0))
    px(img, 29, 23, col("concrete", 0))

    hline(img, 4, 27, 24, col("concrete", 1))
    px(img, 3, 24, col("concrete", 0))
    px(img, 28, 24, col("concrete", 0))

    # Low sculpted granite stand piers and arched dwarven apron (y=25..29)
    # Left pier (x=3..10)
    rect(img, 3, 25, 10, 29, col("concrete", 3))
    vline(img, 3, 25, 29, col("concrete", 0))
    hline(img, 3, 10, 29, col("concrete", 0))
    vline(img, 10, 28, 29, col("concrete", 0))
    rect(img, 4, 25, 6, 28, col("concrete", 4))
    hline(img, 4, 9, 27, col("concrete", 2))

    # Right pier (x=21..28)
    rect(img, 21, 25, 28, 29, col("concrete", 2))
    vline(img, 28, 25, 29, col("concrete", 0))
    hline(img, 21, 28, 29, col("concrete", 0))
    vline(img, 21, 28, 29, col("concrete", 0))
    rect(img, 22, 25, 24, 28, col("concrete", 3))
    hline(img, 22, 27, 27, col("concrete", 1))

    # Center carved granite apron above toe-kick arch (x=10..21, y=25..28)
    rect(img, 10, 25, 21, 27, col("concrete", 2))
    hline(img, 11, 20, 28, col("concrete", 0))
    rect(img, 12, 25, 19, 26, col("concrete", 3))
    rect(img, 14, 25, 17, 26, col("concrete", 4))
    px(img, 15, 26, col("concrete", 1))
    px(img, 16, 26, col("concrete", 1))

    # Tilted square mirror with clipped corners (x=7..24, y=2..18)
    # Top thickness plane of backward-tilted frame (y=2 and upper corner bevels)
    px(img, 10, 2, col("kuro", 1))
    hline(img, 11, 16, 2, col("kuro", 5))
    hline(img, 17, 20, 2, col("kuro", 4))
    px(img, 21, 2, col("kuro", 0))
    px(img, 9, 3, col("kuro", 4))
    px(img, 8, 4, col("kuro", 4))

    mirror_spans = {
        3: (10, 21),
        4: (9, 22),
        5: (8, 23),
        6: (7, 24),
        7: (7, 24),
        8: (7, 24),
        9: (7, 24),
        10: (7, 24),
        11: (7, 24),
        12: (7, 24),
        13: (7, 24),
        14: (7, 24),
        15: (7, 24),
        16: (8, 23),
        17: (9, 22),
        18: (10, 21),
    }
    for y, (x0, x1) in mirror_spans.items():
        for x in range(x0, x1 + 1):
            if y == 3:
                px(img, x, y, col("kuro", 2 if x <= 17 else 1))
            elif y == 18 or x == x1:
                px(img, x, y, col("kuro", 0))
            elif x == x0:
                px(img, x, y, col("kuro", 1 if y <= 14 else 0))
            else:
                if x <= 14 and y <= 10:
                    px(img, x, y, col("kuro", 4))
                elif x >= 19 or y >= 15:
                    px(img, x, y, col("kuro", 2))
                else:
                    px(img, x, y, col("kuro", 3))

    # Inner bevel ledge around glass catching top-left light
    hline(img, 12, 19, 15, col("kuro", 5))
    vline(img, 21, 8, 13, col("kuro", 4))

    # Reflective tilted mirror glass (x=11..20, y=7..14 with clipped inner corners)
    for y in range(7, 15):
        gx0, gx1 = (12, 19) if y in (7, 14) else (11, 20)
        for x in range(gx0, gx1 + 1):
            if y == 7 or x == 11:
                px(img, x, y, col("glass", 0 if (x + y) < 22 else 1))
            elif x + y <= 22:
                px(img, x, y, col("glass", 3))
            elif x + y <= 27:
                px(img, x, y, col("glass", 2))
            else:
                px(img, x, y, col("glass", 1))

    # Diagonal upward-tilted sky reflection bands on glass
    for rx, ry in ((12, 10), (13, 9), (14, 8), (14, 11), (15, 10), (16, 9), (17, 8)):
        px(img, rx, ry, col("glass", 5))
    for rx, ry in ((12, 11), (13, 10), (14, 9), (15, 8)):
        px(img, rx, ry, col("glass", 6))
    for rx, ry in ((13, 11), (14, 10), (15, 9), (16, 8)):
        px(img, rx, ry, col("coolwhite", 5))

    for rx, ry in ((16, 13), (17, 12), (18, 11), (19, 10)):
        px(img, rx, ry, col("glass", 5))
    px(img, 17, 13, col("glass", 4))
    px(img, 18, 12, col("glass", 4))

    # Four prominent 2x2 iron rivets at the clipped corners
    for rx, ry in ((9, 5), (21, 5), (9, 15), (21, 15)):
        px(img, rx, ry, col("steel", 6))
        px(img, rx + 1, ry, col("steel", 5))
        px(img, rx, ry + 1, col("steel", 4))
        px(img, rx + 1, ry + 1, col("steel", 2))
        # Crisp 1px seating shadow below each prominent rivet
        px(img, rx, ry + 2, col("kuro", 0))
        px(img, rx + 1, ry + 2, col("kuro", 0))

    # Two chunky copper pivots mounted on washstand top (left x=3..7, right x=24..28)
    # Left chunky copper pivot (y=9..20)
    hline(img, 3, 6, 9, col("aka", 1))
    px(img, 3, 10, col("aka", 1))
    px(img, 4, 10, col("aka", 7))
    px(img, 5, 10, col("aka", 6))
    px(img, 6, 10, col("aka", 0))
    for y in range(11, 19):
        px(img, 3, y, col("aka", 0))
        px(img, 4, y, col("aka", 6 if y <= 14 else 5))
        px(img, 5, y, col("aka", 4 if y <= 14 else 3))
        px(img, 6, y, col("aka", 0))
    # Left base flange on washstand
    px(img, 2, 19, col("aka", 0))
    px(img, 3, 19, col("aka", 6))
    px(img, 4, 19, col("aka", 6))
    px(img, 5, 19, col("aka", 4))
    px(img, 6, 19, col("aka", 0))
    hline(img, 2, 6, 20, col("aka", 0))
    # Left copper axle trunnion clamping mirror frame
    hline(img, 5, 7, 11, col("aka", 6))
    px(img, 6, 11, col("aka", 7))
    hline(img, 5, 7, 12, col("aka", 4))
    hline(img, 5, 7, 13, col("aka", 1))
    vline(img, 8, 11, 12, col("aka", 0))

    # Right chunky copper pivot (y=9..20)
    hline(img, 25, 28, 9, col("aka", 1))
    px(img, 28, 9, col("aka", 0))
    px(img, 25, 10, col("aka", 1))
    px(img, 26, 10, col("aka", 6))
    px(img, 27, 10, col("aka", 5))
    px(img, 28, 10, col("aka", 0))
    for y in range(11, 19):
        px(img, 25, y, col("aka", 0))
        px(img, 26, y, col("aka", 5 if y <= 14 else 4))
        px(img, 27, y, col("aka", 3 if y <= 14 else 2))
        px(img, 28, y, col("aka", 0))
    # Right base flange on washstand
    px(img, 25, 19, col("aka", 0))
    px(img, 26, 19, col("aka", 5))
    px(img, 27, 19, col("aka", 4))
    px(img, 28, 19, col("aka", 3))
    px(img, 29, 19, col("aka", 0))
    hline(img, 25, 29, 20, col("aka", 0))
    # Right copper axle trunnion clamping mirror frame
    hline(img, 24, 26, 11, col("aka", 6))
    hline(img, 24, 26, 12, col("aka", 4))
    hline(img, 24, 26, 13, col("aka", 1))
    vline(img, 23, 11, 12, col("aka", 0))

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-badger-statue", (32, 32), draw_badger_statue()),
        ("fa-dwarven-bread-drawer-table", (48, 32), draw_bread_drawer_table()),
        ("fa-dwarven-rivet-mirror", (32, 32), draw_rivet_mirror()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()