import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE_RAW = {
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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {ramp: [hex_to_rgba(c) for c in shades] for ramp, shades in PALETTE_RAW.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for shades in PAL.values() for c in shades}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(img, x, y, color)


def put_many(img, coords, color):
    for x, y in coords:
        put(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: invalid alpha {a} at pixel index {idx}")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB {(r, g, b)} at pixel index {idx}"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def build_coal_button_snowman():
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Soft opaque contact shadow under the bottom snowball
    draw.rectangle([3, 28, 10, 29], fill=PAL["tile"][1])
    hline(img, 2, 11, 29, PAL["tile"][1])
    put(img, 2, 29, PAL["coolwhite"][0])
    put(img, 11, 29, PAL["coolwhite"][0])
    hline(img, 4, 9, 29, PAL["tile"][0])
    hline(img, 4, 9, 30, PAL["coolwhite"][0])
    hline(img, 5, 8, 30, PAL["tile"][1])

    # Lower snowball (blue-shadowed belly)
    belly_spans = {
        17: (2, 11),
        18: (2, 11),
        19: (1, 12),
        20: (1, 12),
        21: (1, 12),
        22: (1, 12),
        23: (1, 12),
        24: (1, 12),
        25: (2, 11),
        26: (2, 11),
        27: (3, 10),
        28: (4, 9),
    }
    for y, (x0, x1) in belly_spans.items():
        for x in range(x0, x1 + 1):
            is_outline = (x == x0) or (x == x1) or (y == 28)
            if is_outline:
                if x + y <= 24:
                    c = PAL["coolwhite"][0]
                elif x + y <= 31:
                    c = PAL["blue"][1]
                else:
                    c = PAL["blue"][0]
                put(img, x, y, c)
            else:
                d = math.hypot(x - 3.8, (y - 19.2) * 1.05)
                if d < 2.2:
                    c = PAL["white"][6]
                elif d < 3.7:
                    c = PAL["coolwhite"][5]
                elif d < 5.1:
                    c = PAL["blue"][5]
                elif d < 6.9:
                    c = PAL["blue"][4]
                else:
                    c = PAL["blue"][3]
                put(img, x, y, c)

    # Shadow cast under scarf onto top of belly + subtle bottom rim bounce
    hline(img, 3, 6, 17, PAL["blue"][4])
    hline(img, 7, 10, 17, PAL["blue"][3])
    put(img, 5, 27, PAL["blue"][4])

    # Two large faceted coal buttons on the blue-shadowed belly
    # Upper coal button (y = 19..21, x = 5..7)
    put(img, 6, 19, PAL["kuro"][4])
    put(img, 7, 19, PAL["kuro"][1])
    put(img, 5, 20, PAL["kuro"][3])
    put(img, 6, 20, PAL["kuro"][2])
    put(img, 7, 20, PAL["kuro"][0])
    put(img, 6, 21, PAL["kuro"][1])
    put(img, 7, 21, PAL["kuro"][0])
    put(img, 6, 22, PAL["blue"][3])
    put(img, 7, 22, PAL["blue"][2])

    # Lower coal button (y = 23..25, x = 5..7)
    put(img, 5, 23, PAL["kuro"][4])
    put(img, 6, 23, PAL["kuro"][2])
    put(img, 5, 24, PAL["kuro"][2])
    put(img, 6, 24, PAL["kuro"][1])
    put(img, 7, 24, PAL["kuro"][0])
    put(img, 6, 25, PAL["kuro"][0])
    put(img, 7, 25, PAL["kuro"][0])
    put(img, 6, 26, PAL["blue"][2])
    put(img, 7, 26, PAL["blue"][2])

    # Upper snowball (head)
    head_spans = {
        8: (3, 10),
        9: (2, 11),
        10: (2, 11),
        11: (2, 11),
        12: (2, 11),
        13: (3, 10),
        14: (4, 9),
    }
    for y, (x0, x1) in head_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                c = PAL["coolwhite"][0] if x <= 5 else PAL["blue"][1]
                if x >= 10 and y >= 11:
                    c = PAL["blue"][0]
                put(img, x, y, c)
            else:
                if y == 9:
                    c = PAL["blue"][4] if x <= 6 else PAL["blue"][3]
                else:
                    d = math.hypot(x - 4.3, y - 10.5)
                    if d < 1.9:
                        c = PAL["white"][6]
                    elif d < 3.3:
                        c = PAL["coolwhite"][5]
                    elif d < 4.7:
                        c = PAL["blue"][5]
                    else:
                        c = PAL["blue"][4]
                put(img, x, y, c)

    # Small coal eyes on upper snowball
    put(img, 4, 11, PAL["kuro"][0])
    put(img, 8, 11, PAL["kuro"][0])

    # Red scarf wrapping neck (y = 14..17) and jutting sideways right (x = 10..15)
    # Neck band
    put(img, 2, 14, PAL["red"][0])
    hline(img, 3, 6, 14, PAL["red"][1])
    hline(img, 7, 10, 14, PAL["red"][0])

    put(img, 2, 15, PAL["red"][0])
    put(img, 3, 15, PAL["red"][4])
    put(img, 4, 15, PAL["red"][5])
    put(img, 5, 15, PAL["red"][4])
    hline(img, 6, 8, 15, PAL["red"][3])
    put(img, 9, 15, PAL["red"][4])
    put(img, 10, 15, PAL["red"][3])

    put(img, 3, 16, PAL["red"][0])
    hline(img, 4, 6, 16, PAL["red"][2])
    hline(img, 7, 9, 16, PAL["red"][1])
    hline(img, 4, 9, 17, PAL["red"][0])

    # Sideways jutting scarf tails (x = 10..15, y = 13..18)
    hline(img, 11, 14, 13, PAL["red"][0])
    put(img, 11, 14, PAL["red"][4])
    put(img, 12, 14, PAL["red"][5])
    put(img, 13, 14, PAL["red"][4])
    put(img, 14, 14, PAL["red"][3])
    put(img, 15, 14, PAL["red"][0])

    put(img, 11, 15, PAL["red"][2])
    put(img, 12, 15, PAL["red"][3])
    put(img, 13, 15, PAL["red"][2])
    put(img, 14, 15, PAL["red"][0])
    put(img, 15, 15, PAL["red"][0])

    put(img, 10, 16, PAL["red"][3])
    put(img, 11, 16, PAL["red"][4])
    put(img, 12, 16, PAL["red"][3])
    put(img, 13, 16, PAL["red"][2])
    put(img, 14, 16, PAL["red"][0])

    put(img, 10, 17, PAL["red"][0])
    put(img, 11, 17, PAL["red"][2])
    put(img, 12, 17, PAL["red"][1])
    put(img, 13, 17, PAL["red"][0])
    put(img, 14, 17, PAL["red"][0])
    hline(img, 11, 13, 18, PAL["red"][0])

    # Squat black top hat in 3/4 perspective (visible flat top plane + short crown + curved brim)
    hline(img, 4, 9, 1, PAL["kuro"][0])
    # Top plane of crown (y = 2..3)
    draw.polygon([(4, 2), (9, 2), (9, 3), (4, 3)], fill=PAL["kuro"][3])
    put(img, 3, 2, PAL["kuro"][0])
    put(img, 10, 2, PAL["kuro"][0])
    hline(img, 4, 6, 2, PAL["kuro"][4])
    put(img, 3, 3, PAL["kuro"][0])
    put(img, 10, 3, PAL["kuro"][0])
    hline(img, 4, 6, 3, PAL["kuro"][5])
    hline(img, 7, 8, 3, PAL["kuro"][4])

    # Squat crown cylinder (y = 4..5)
    for y in (4, 5):
        put(img, 3, y, PAL["kuro"][0])
        put(img, 10, y, PAL["kuro"][0])
    hline(img, 4, 5, 4, PAL["kuro"][3])
    hline(img, 6, 7, 4, PAL["kuro"][2])
    hline(img, 8, 9, 4, PAL["kuro"][1])
    hline(img, 4, 5, 5, PAL["kuro"][2])
    hline(img, 6, 9, 5, PAL["kuro"][1])

    # Curved hat brim wrapping head in 3/4 view (y = 6..8)
    put(img, 2, 6, PAL["kuro"][0])
    put(img, 3, 6, PAL["kuro"][4])
    hline(img, 4, 5, 6, PAL["kuro"][3])
    hline(img, 6, 8, 6, PAL["kuro"][2])
    hline(img, 9, 10, 6, PAL["kuro"][1])
    put(img, 11, 6, PAL["kuro"][0])

    put(img, 2, 7, PAL["kuro"][0])
    put(img, 3, 7, PAL["kuro"][5])
    hline(img, 4, 5, 7, PAL["kuro"][4])
    hline(img, 6, 8, 7, PAL["kuro"][3])
    hline(img, 9, 10, 7, PAL["kuro"][2])
    put(img, 11, 7, PAL["kuro"][0])

    hline(img, 3, 10, 8, PAL["kuro"][0])

    return img


def build_upright_snowshoes():
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Soft ground contact shadow under both tapered tails
    hline(img, 2, 7, 27, PAL["pavement"][1])
    draw.rectangle([1, 28, 12, 29], fill=PAL["pavement"][1])
    hline(img, 3, 10, 28, PAL["pavement"][0])
    hline(img, 2, 13, 29, PAL["coolwhite"][0])
    hline(img, 6, 11, 29, PAL["pavement"][0])
    hline(img, 7, 12, 30, PAL["coolwhite"][0])

    # Back willow snowshoe (offset up-left: rounded top at y = 1..4, tapered tail at y = 22..28)
    hline(img, 3, 7, 1, PAL["cedar"][0])
    # 3/4 top rim plane of back willow bow
    put(img, 2, 2, PAL["cedar"][0])
    hline(img, 3, 5, 2, PAL["cedar"][5])
    hline(img, 6, 7, 2, PAL["cedar"][4])
    put(img, 8, 2, PAL["cedar"][0])

    put(img, 2, 3, PAL["cedar"][0])
    hline(img, 3, 7, 3, PAL["cedar"][2])
    put(img, 8, 3, PAL["cedar"][0])

    back_spans = {
        4: (1, 9),
        5: (1, 9),
        6: (1, 9),
        7: (1, 9),
        8: (1, 9),
        9: (1, 9),
        10: (1, 9),
        11: (1, 9),
        12: (1, 9),
        13: (2, 8),
        14: (2, 8),
        15: (2, 8),
        16: (2, 7),
        17: (2, 7),
        18: (2, 7),
        19: (3, 6),
        20: (3, 6),
        21: (3, 6),
    }
    for y, (x0, x1) in back_spans.items():
        put(img, x0, y, PAL["cedar"][0])
        put(img, x0 + 1, y, PAL["cedar"][4] if y <= 10 else PAL["cedar"][3])
        put(img, x1 - 1, y, PAL["cedar"][2])
        put(img, x1, y, PAL["wood"][0])
        for x in range(x0 + 2, x1 - 1):
            if y == 8:
                put(img, x, y, PAL["cedar"][2])
            elif y in (9, 10):
                put(img, x, y, PAL["darkwood"][2] if (x + y) % 2 == 0 else PAL["darkwood"][1])
            else:
                put(img, x, y, PAL["yellow"][2] if (x + y) % 2 == 0 else PAL["yellow"][1])

    # Tapered tail of back snowshoe resting on ground
    for y in (22, 24):
        put(img, 3, y, PAL["cedar"][0])
        put(img, 4, y, PAL["cedar"][2])
        put(img, 5, y, PAL["wood"][0])
    # Rawhide tail lashing on back shoe
    put(img, 3, 23, PAL["darkwood"][0])
    put(img, 4, 23, PAL["darkwood"][2])
    put(img, 5, 23, PAL["darkwood"][0])
    for y in (25, 26):
        put(img, 3, y, PAL["cedar"][0])
        put(img, 4, y, PAL["cedar"][2])
        put(img, 5, y, PAL["wood"][0])
    put(img, 3, 27, PAL["cedar"][0])
    put(img, 4, 27, PAL["wood"][0])
    put(img, 3, 28, PAL["wood"][0])

    # Front broad willow snowshoe (offset down-right: rounded top at y = 4..6, tail at y = 23..29)
    hline(img, 7, 10, 4, PAL["cedar"][0])
    put(img, 11, 4, PAL["wood"][0])

    # 3/4 top plane of rounded bent-willow front bow (y = 5..6)
    put(img, 5, 5, PAL["cedar"][0])
    hline(img, 6, 9, 5, PAL["cedar"][6])
    hline(img, 10, 11, 5, PAL["cedar"][5])
    put(img, 12, 5, PAL["cedar"][4])
    put(img, 13, 5, PAL["wood"][0])

    put(img, 5, 6, PAL["cedar"][0])
    put(img, 6, 6, PAL["cedar"][5])
    hline(img, 7, 11, 6, PAL["cedar"][2])
    put(img, 12, 6, PAL["cedar"][3])
    put(img, 13, 6, PAL["wood"][0])

    front_spans = {
        7: (4, 14),
        8: (4, 14),
        9: (4, 14),
        10: (4, 14),
        11: (4, 14),
        12: (4, 14),
        13: (4, 14),
        14: (4, 14),
        15: (4, 14),
        16: (5, 13),
        17: (5, 13),
        18: (5, 13),
        19: (6, 12),
        20: (6, 12),
        21: (7, 11),
        22: (7, 11),
    }
    for y, (x0, x1) in front_spans.items():
        put(img, x0, y, PAL["cedar"][0])
        put(img, x0 + 1, y, PAL["cedar"][5] if y <= 11 else PAL["cedar"][4])
        put(img, x1 - 1, y, PAL["cedar"][3] if y <= 11 else PAL["cedar"][2])
        put(img, x1, y, PAL["wood"][0])

        # Ochre woven lattice inside front willow frame
        for x in range(x0 + 2, x1 - 1):
            if y == 11:
                put(img, x, y, PAL["cedar"][4] if x <= 9 else PAL["cedar"][3])
            elif y == 20:
                put(img, x, y, PAL["cedar"][3] if x <= 9 else PAL["cedar"][2])
            elif y == 22:
                put(img, x, y, PAL["wood"][1])
            else:
                if (x + y) % 2 == 0:
                    c = PAL["yellow"][4] if x <= 9 else PAL["yellow"][3]
                else:
                    c = PAL["yellow"][2] if x <= 9 else PAL["yellow"][1]
                if x == x1 - 2 and y >= 8:
                    c = PAL["yellow"][1] if (x + y) % 2 == 0 else PAL["yellow"][0]
                put(img, x, y, c)

    # Subtle shadow under top bow onto upper ochre lattice
    hline(img, 7, 11, 7, PAL["yellow"][1])
    put(img, 8, 7, PAL["yellow"][2])
    put(img, 10, 7, PAL["yellow"][2])

    # Dark hide binding + toe-hole crossing the ochre lattice of the front shoe (y = 11..15)
    put_many(img, [(8, 11), (9, 11), (8, 12), (9, 12)], PAL["darkwood"][0])
    # Frame wrap anchors left and right
    put(img, 4, 12, PAL["darkwood"][0])
    put(img, 4, 13, PAL["darkwood"][0])
    put(img, 5, 12, PAL["darkwood"][3])
    put(img, 5, 13, PAL["darkwood"][2])
    put(img, 13, 12, PAL["darkwood"][2])
    put(img, 13, 13, PAL["darkwood"][1])
    put(img, 14, 12, PAL["darkwood"][0])
    put(img, 14, 13, PAL["darkwood"][0])

    # Leather harness straps crossing lattice horizontally and diagonally
    put(img, 6, 12, PAL["darkwood"][4])
    put(img, 7, 12, PAL["darkwood"][3])
    put(img, 10, 12, PAL["darkwood"][3])
    put(img, 11, 12, PAL["darkwood"][2])
    put(img, 12, 12, PAL["darkwood"][1])

    put(img, 6, 13, PAL["darkwood"][2])
    put(img, 7, 13, PAL["darkwood"][4])
    put(img, 8, 13, PAL["darkwood"][4])
    put(img, 9, 13, PAL["darkwood"][3])
    put(img, 10, 13, PAL["darkwood"][3])
    put(img, 11, 13, PAL["darkwood"][2])
    put(img, 12, 13, PAL["darkwood"][0])

    put(img, 6, 14, PAL["darkwood"][0])
    put(img, 7, 14, PAL["darkwood"][1])
    put(img, 8, 14, PAL["darkwood"][2])
    put(img, 9, 14, PAL["darkwood"][2])
    put(img, 10, 14, PAL["darkwood"][1])
    put(img, 11, 14, PAL["darkwood"][0])

    # Crossed diagonal hide ties onto lower ochre lattice
    put(img, 6, 15, PAL["darkwood"][2])
    put(img, 7, 15, PAL["darkwood"][0])
    put(img, 9, 15, PAL["yellow"][0])
    put(img, 11, 15, PAL["darkwood"][0])
    put(img, 12, 15, PAL["darkwood"][1])

    # Tapered tail of front snowshoe resting on ground (y = 23..29)
    put(img, 7, 23, PAL["cedar"][0])
    put(img, 8, 23, PAL["cedar"][4])
    put(img, 9, 23, PAL["wood"][1])
    put(img, 10, 23, PAL["cedar"][2])
    put(img, 11, 23, PAL["wood"][0])

    put(img, 8, 24, PAL["cedar"][0])
    put(img, 9, 24, PAL["cedar"][3])
    put(img, 10, 24, PAL["cedar"][2])
    put(img, 11, 24, PAL["wood"][0])

    # Dark hide tail-lashing band
    put(img, 8, 25, PAL["darkwood"][0])
    put(img, 9, 25, PAL["darkwood"][3])
    put(img, 10, 25, PAL["darkwood"][2])
    put(img, 11, 25, PAL["darkwood"][0])

    for y, shade in ((26, 3), (27, 2)):
        put(img, 8, y, PAL["cedar"][0])
        put(img, 9, y, PAL["cedar"][shade])
        put(img, 10, y, PAL["wood"][0])
    put(img, 9, 28, PAL["cedar"][2])
    put(img, 10, 28, PAL["wood"][0])
    put(img, 9, 29, PAL["wood"][0])
    put(img, 10, 29, PAL["wood"][0])

    return img


def build_ice_block_tongs():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Soft opaque contact shadow under the ice block
    hline(img, 3, 28, 28, PAL["tile"][1])
    hline(img, 5, 26, 28, PAL["tile"][0])
    hline(img, 3, 28, 29, PAL["coolwhite"][0])
    hline(img, 5, 26, 29, PAL["tile"][1])
    hline(img, 8, 23, 29, PAL["tile"][0])
    hline(img, 6, 25, 30, PAL["coolwhite"][0])

    # Outer outline of the square lake-ice block using glass[0]
    ice_poly = [
        (5, 5), (26, 5),
        (28, 7), (28, 26),
        (26, 28), (5, 28),
        (3, 26), (3, 7),
    ]
    draw.polygon(ice_poly, fill=PAL["glass"][3], outline=PAL["glass"][0])
    hline(img, 5, 26, 5, PAL["glass"][0])
    hline(img, 5, 26, 28, PAL["glass"][0])
    vline(img, 3, 7, 26, PAL["glass"][0])
    vline(img, 28, 7, 26, PAL["glass"][0])
    put_many(img, [(4, 6), (27, 6), (4, 27), (27, 27)], PAL["glass"][0])

    # Pale top plane of the ice block (y = 6..13, ~40% of block height)
    for y in range(6, 14):
        x0, x1 = (5, 26) if y == 6 else (4, 27)
        for x in range(x0, x1 + 1):
            u = x + (y - 6) * 1.35
            if u < 14.5:
                c = PAL["coolwhite"][5]
            elif u < 22.5:
                c = PAL["glass"][6]
            elif u < 29.5:
                c = PAL["coolwhite"][4]
            else:
                c = PAL["glass"][5]
            put(img, x, y, c)

    # Frost highlights and right rim shading on pale top plane
    hline(img, 5, 17, 6, PAL["white"][6])
    vline(img, 4, 7, 13, PAL["white"][6])
    vline(img, 27, 7, 13, PAL["glass"][5])
    put_many(
        img,
        [(7, 8), (8, 8), (9, 7), (19, 7), (20, 7), (8, 12), (9, 12), (21, 12), (22, 12)],
        PAL["white"][6],
    )

    # Front specular ridge separating pale top plane from blue front face (y = 14)
    hline(img, 4, 19, 14, PAL["white"][6])
    hline(img, 20, 25, 14, PAL["coolwhite"][5])
    hline(img, 26, 27, 14, PAL["glass"][6])
    put(img, 12, 14, PAL["glass"][6])
    put(img, 22, 14, PAL["glass"][5])

    # Blue front face of lake-ice block (y = 15..27)
    for y in range(15, 27):
        for x in range(4, 28):
            depth = (y - 15) * 1.15 + (x - 4) * 0.34
            if depth < 4.4:
                c = PAL["blue"][4]
            elif depth < 8.2:
                c = PAL["glass"][4] if (x in (8, 9, 16)) else PAL["blue"][3]
            elif depth < 11.8:
                c = PAL["glass"][3]
            elif depth < 15.2:
                c = PAL["glass"][2]
            else:
                c = PAL["glass"][1]
            put(img, x, y, c)

    # Subtle internal vertical ice-crystal columns & edge refraction
    vline(img, 4, 15, 20, PAL["glass"][5])
    vline(img, 4, 21, 25, PAL["glass"][4])
    put(img, 4, 26, PAL["glass"][2])
    vline(img, 27, 15, 26, PAL["glass"][1])
    put_many(img, [(6, 15), (7, 15), (13, 15)], PAL["coolwhite"][5])
    vline(img, 9, 15, 19, PAL["blue"][5])
    vline(img, 21, 18, 24, PAL["glass"][2])

    # Translucent bottom bounce refraction line & base bevel
    hline(img, 6, 17, 26, PAL["glass"][3])
    hline(img, 18, 24, 26, PAL["glass"][2])
    hline(img, 5, 26, 27, PAL["glass"][1])

    # Trapped white bubble streak crossing the blue front face
    spine = [
        (6, 17), (7, 17), (8, 18), (9, 18), (10, 18),
        (11, 19), (12, 19), (13, 20), (14, 20), (15, 20),
        (16, 21), (17, 21), (18, 22), (19, 22), (20, 22),
        (21, 23), (22, 23), (23, 24), (24, 24), (25, 24),
    ]
    for sx, sy in spine:
        halo = PAL["blue"][5] if sx < 16 else PAL["glass"][5]
        put(img, sx, sy - 1, halo)
        put(img, sx, sy + 1, halo)
    for sx, sy in spine:
        put(img, sx, sy, PAL["glass"][6])
    put_many(img, [(10, 19), (11, 18), (15, 21), (16, 20), (20, 23)], PAL["coolwhite"][5])
    put_many(
        img,
        [
            (6, 17), (7, 17), (9, 18), (10, 18), (11, 19),
            (13, 20), (14, 20), (15, 20), (16, 21),
            (18, 22), (19, 22), (21, 23), (22, 23), (24, 24),
        ],
        PAL["white"][6],
    )
    # Discrete trapped micro-bubbles beside main streak
    put(img, 9, 16, PAL["white"][6])
    put(img, 10, 16, PAL["blue"][5])
    put(img, 13, 18, PAL["coolwhite"][5])
    put(img, 17, 23, PAL["white"][6])
    put(img, 16, 23, PAL["glass"][5])
    put(img, 23, 22, PAL["coolwhite"][5])

    # Cool shadow cast by the heavy tongs onto the pale top plane
    hline(img, 5, 13, 11, PAL["glass"][5])
    hline(img, 6, 12, 12, PAL["coolwhite"][3])
    hline(img, 14, 18, 10, PAL["glass"][4])
    hline(img, 14, 17, 11, PAL["glass"][5])
    hline(img, 18, 26, 11, PAL["glass"][4])
    hline(img, 19, 26, 12, PAL["glass"][5])

    # Heavy black lifting tongs straddling the pale top (kuro ramp)
    # Top iron lifting ring (y = 1..5, x = 12..19) with open center hole at (15..16, 4)
    hline(img, 13, 18, 1, PAL["kuro"][0])
    put(img, 12, 2, PAL["kuro"][0])
    put(img, 13, 2, PAL["kuro"][4])
    put(img, 14, 2, PAL["kuro"][6])
    put(img, 15, 2, PAL["kuro"][4])
    put(img, 16, 2, PAL["kuro"][3])
    put(img, 17, 2, PAL["kuro"][3])
    put(img, 18, 2, PAL["kuro"][2])
    put(img, 19, 2, PAL["kuro"][0])

    put(img, 12, 3, PAL["kuro"][0])
    put(img, 13, 3, PAL["kuro"][3])
    hline(img, 14, 17, 3, PAL["kuro"][0])
    put(img, 18, 3, PAL["kuro"][1])
    put(img, 19, 3, PAL["kuro"][0])

    put(img, 12, 4, PAL["kuro"][0])
    put(img, 13, 4, PAL["kuro"][2])
    put(img, 14, 4, PAL["kuro"][0])
    put(img, 17, 4, PAL["kuro"][0])
    put(img, 18, 4, PAL["kuro"][1])
    put(img, 19, 4, PAL["kuro"][0])
    hline(img, 14, 17, 5, PAL["kuro"][0])

    # Upper scissor handle shanks with open center diamond showing pale ice
    put(img, 11, 5, PAL["kuro"][0])
    put(img, 12, 5, PAL["kuro"][4])
    put(img, 13, 5, PAL["kuro"][2])

    put(img, 10, 6, PAL["kuro"][0])
    put(img, 11, 6, PAL["kuro"][4])
    put(img, 12, 6, PAL["kuro"][2])
    put(img, 13, 6, PAL["kuro"][0])

    put(img, 11, 7, PAL["kuro"][0])
    put(img, 12, 7, PAL["kuro"][3])
    put(img, 13, 7, PAL["kuro"][2])

    put(img, 18, 5, PAL["kuro"][3])
    put(img, 19, 5, PAL["kuro"][2])
    put(img, 20, 5, PAL["kuro"][0])

    put(img, 18, 6, PAL["kuro"][0])
    put(img, 19, 6, PAL["kuro"][3])
    put(img, 20, 6, PAL["kuro"][1])
    put(img, 21, 6, PAL["kuro"][0])

    put(img, 18, 7, PAL["kuro"][2])
    put(img, 19, 7, PAL["kuro"][1])
    put(img, 20, 7, PAL["kuro"][0])

    # Central hinge boss & iron rivet on top plane (x = 13..18, y = 7..10)
    hline(img, 14, 17, 7, PAL["kuro"][0])
    put(img, 14, 8, PAL["kuro"][3])
    put(img, 15, 8, PAL["kuro"][6])
    put(img, 16, 8, PAL["kuro"][4])
    put(img, 17, 8, PAL["kuro"][2])

    put(img, 13, 9, PAL["kuro"][3])
    put(img, 14, 9, PAL["kuro"][2])
    put(img, 15, 9, PAL["kuro"][4])
    put(img, 16, 9, PAL["kuro"][1])
    put(img, 17, 9, PAL["kuro"][2])
    put(img, 18, 9, PAL["kuro"][1])
    hline(img, 14, 17, 10, PAL["kuro"][0])

    # Left heavy straddling jaw arm & inward hooked claw (x = 1..13, y = 8..17)
    hline(img, 7, 13, 8, PAL["kuro"][0])
    hline(img, 4, 6, 9, PAL["kuro"][0])
    hline(img, 7, 12, 9, PAL["kuro"][4])
    put(img, 8, 9, PAL["kuro"][6])
    hline(img, 4, 6, 10, PAL["kuro"][4])
    put(img, 5, 10, PAL["kuro"][6])
    hline(img, 7, 13, 10, PAL["kuro"][2])
    hline(img, 7, 13, 11, PAL["kuro"][0])
    hline(img, 4, 6, 11, PAL["kuro"][2])
    hline(img, 4, 6, 12, PAL["kuro"][0])

    put_many(img, [(2, 10), (3, 10)], PAL["kuro"][0])
    put(img, 1, 11, PAL["kuro"][0])
    put(img, 2, 11, PAL["kuro"][4])
    put(img, 3, 11, PAL["kuro"][3])
    put(img, 1, 12, PAL["kuro"][0])
    put(img, 2, 12, PAL["kuro"][4])
    put(img, 3, 12, PAL["kuro"][2])
    for y in (13, 14):
        put(img, 1, y, PAL["kuro"][0])
        put(img, 2, y, PAL["kuro"][3])
        put(img, 3, y, PAL["kuro"][0])
    put(img, 1, 15, PAL["kuro"][0])
    put(img, 2, 15, PAL["kuro"][2])
    put(img, 3, 15, PAL["kuro"][0])
    put(img, 4, 15, PAL["kuro"][0])

    put(img, 1, 16, PAL["kuro"][0])
    put(img, 2, 16, PAL["kuro"][2])
    put(img, 3, 16, PAL["kuro"][3])
    put(img, 4, 16, PAL["kuro"][4])
    put(img, 5, 16, PAL["kuro"][0])
    hline(img, 2, 4, 17, PAL["kuro"][0])

    # Crushed ice chips at left claw bite point
    put(img, 5, 15, PAL["white"][6])
    put(img, 6, 16, PAL["glass"][6])
    put(img, 5, 17, PAL["coolwhite"][5])

    # Right heavy straddling jaw arm & inward hooked claw (x = 18..30, y = 8..17)
    hline(img, 18, 24, 8, PAL["kuro"][0])
    hline(img, 19, 24, 9, PAL["kuro"][3])
    put(img, 19, 9, PAL["kuro"][4])
    hline(img, 25, 27, 9, PAL["kuro"][0])
    hline(img, 18, 24, 10, PAL["kuro"][1])
    hline(img, 25, 27, 10, PAL["kuro"][3])
    hline(img, 18, 24, 11, PAL["kuro"][0])
    hline(img, 25, 27, 11, PAL["kuro"][1])
    hline(img, 25, 27, 12, PAL["kuro"][0])

    put_many(img, [(28, 10), (29, 10)], PAL["kuro"][0])
    put(img, 28, 11, PAL["kuro"][2])
    put(img, 29, 11, PAL["kuro"][3])
    put(img, 30, 11, PAL["kuro"][0])
    put(img, 28, 12, PAL["kuro"][1])
    put(img, 29, 12, PAL["kuro"][2])
    put(img, 30, 12, PAL["kuro"][0])
    for y, shade in ((13, 2), (14, 1)):
        put(img, 28, y, PAL["kuro"][0])
        put(img, 29, y, PAL["kuro"][shade])
        put(img, 30, y, PAL["kuro"][0])
    put(img, 27, 15, PAL["kuro"][0])
    put(img, 28, 15, PAL["kuro"][0])
    put(img, 29, 15, PAL["kuro"][1])
    put(img, 30, 15, PAL["kuro"][0])

    put(img, 26, 16, PAL["kuro"][0])
    put(img, 27, 16, PAL["kuro"][3])
    put(img, 28, 16, PAL["kuro"][2])
    put(img, 29, 16, PAL["kuro"][1])
    put(img, 30, 16, PAL["kuro"][0])
    hline(img, 27, 29, 17, PAL["kuro"][0])

    # Crushed ice chips at right claw bite point
    put(img, 26, 15, PAL["coolwhite"][5])
    put(img, 25, 16, PAL["glass"][5])
    put(img, 26, 17, PAL["glass"][6])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    random.seed(1632)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-coal-button-snowman", (16, 32), build_coal_button_snowman()),
        ("fa-upright-snowshoes", (16, 32), build_upright_snowshoes()),
        ("fa-ice-block-tongs", (32, 32), build_ice_block_tongs()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()