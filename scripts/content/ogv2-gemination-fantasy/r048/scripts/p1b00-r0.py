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


def hex_to_rgba(hex_str, alpha=255):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


PALETTE = {
    ramp: [hex_to_rgba(c) for c in shades]
    for ramp, shades in PALETTE_HEX.items()
}

VALID_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for shades in PALETTE.values()
    for rgba in shades
}

TRANSPARENT = (0, 0, 0, 0)


def col(ramp, idx):
    return PALETTE[ramp][idx]


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(draw, x0, x1, y, color):
    if x1 < x0:
        x0, x1 = x1, x0
    draw.line([(x0, y), (x1, y)], fill=color)


def vline(draw, x, y0, y1, color):
    if y1 < y0:
        y0, y1 = y1, y0
    draw.line([(x, y0), (x, y1)], fill=color)


def rect(draw, x0, y0, x1, y1, fill, outline=None):
    draw.rectangle([x0, y0, x1, y1], fill=fill, outline=outline)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_keystone_rocker():
    """32x32: Wedge-shaped granite back leaning above a square oxblood leather seat,
    with two thick crescent iron runners curling forward beneath it."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow beneath runners and chair footprint
    hline(draw, 3, 28, 29, col("asphalt", 1))
    hline(draw, 4, 11, 30, col("asphalt", 0))
    hline(draw, 12, 19, 30, col("asphalt", 1))
    hline(draw, 20, 27, 30, col("asphalt", 0))

    # 2. Recessed iron cross-stretcher under the seat connecting the two runners
    hline(draw, 8, 23, 24, col("kuro", 0))
    hline(draw, 8, 14, 25, col("kuro", 3))
    hline(draw, 15, 23, 25, col("kuro", 2))
    hline(draw, 8, 23, 26, col("kuro", 0))

    # 3. Rear upward-sweeping crescent runner horns peeking behind seat corners
    # Left rear horn
    hline(draw, 3, 4, 18, col("kuro", 0))
    for y in (19, 20):
        px(img, 2, y, col("kuro", 0))
        px(img, 3, y, col("kuro", 5))
        px(img, 4, y, col("kuro", 3))
        px(img, 5, y, col("kuro", 0))
    px(img, 2, 21, col("kuro", 0))
    px(img, 3, 21, col("kuro", 4))
    px(img, 4, 21, col("kuro", 2))
    px(img, 5, 21, col("kuro", 0))
    px(img, 3, 22, col("kuro", 0))
    px(img, 4, 22, col("kuro", 4))
    px(img, 5, 22, col("kuro", 2))
    for y in (23, 24):
        px(img, 3, y, col("kuro", 0))
        px(img, 4, y, col("kuro", 4))
        px(img, 5, y, col("kuro", 3))
        px(img, 6, y, col("kuro", 1))

    # Right rear horn
    hline(draw, 27, 28, 18, col("kuro", 0))
    for y in (19, 20):
        px(img, 26, y, col("kuro", 0))
        px(img, 27, y, col("kuro", 3))
        px(img, 28, y, col("kuro", 2))
        px(img, 29, y, col("kuro", 0))
    px(img, 26, 21, col("kuro", 0))
    px(img, 27, 21, col("kuro", 3))
    px(img, 28, 21, col("kuro", 1))
    px(img, 29, 21, col("kuro", 0))
    px(img, 26, 22, col("kuro", 2))
    px(img, 27, 22, col("kuro", 2))
    px(img, 28, 22, col("kuro", 0))
    for y in (23, 24):
        px(img, 25, y, col("kuro", 2))
        px(img, 26, y, col("kuro", 2))
        px(img, 27, y, col("kuro", 1))
        px(img, 28, y, col("kuro", 0))

    # 4. Wedge-shaped granite keystone back (top plane y=1..4 + front wedge y=5..14)
    # Stepped keystone crown top plane
    hline(draw, 9, 22, 1, col("pavement", 0))
    hline(draw, 5, 8, 2, col("pavement", 0))
    hline(draw, 9, 16, 2, col("pavement", 6))
    hline(draw, 17, 22, 2, col("pavement", 5))
    hline(draw, 23, 26, 2, col("pavement", 0))

    px(img, 4, 3, col("pavement", 0))
    hline(draw, 5, 17, 3, col("pavement", 6))
    hline(draw, 18, 24, 3, col("pavement", 5))
    hline(draw, 25, 26, 3, col("pavement", 4))
    px(img, 27, 3, col("pavement", 0))

    px(img, 4, 4, col("pavement", 0))
    hline(draw, 5, 14, 4, col("pavement", 6))
    hline(draw, 15, 16, 4, col("pavement", 4))  # central keystone groove
    hline(draw, 17, 22, 4, col("pavement", 5))
    hline(draw, 23, 26, 4, col("pavement", 4))
    px(img, 27, 4, col("pavement", 0))

    # Front crown bevel ridge (y=5)
    px(img, 4, 5, col("pavement", 0))
    hline(draw, 5, 14, 5, col("pavement", 5))
    hline(draw, 15, 16, 5, col("pavement", 3))
    hline(draw, 17, 23, 5, col("pavement", 4))
    hline(draw, 24, 26, 5, col("pavement", 3))
    px(img, 27, 5, col("pavement", 0))

    # Wedge-shaped front granite face tapering inward from 24px wide down to 18px wide
    wedge_bounds = {
        6: (4, 27),
        7: (5, 26),
        8: (5, 26),
        9: (6, 25),
        10: (6, 25),
        11: (6, 25),
        12: (7, 24),
        13: (7, 24),
        14: (7, 24),
    }
    for y, (xl, xr) in wedge_bounds.items():
        px(img, xl, y, col("pavement", 0))
        px(img, xr, y, col("pavement", 0))
        # Chiseled side bevels
        px(img, xl + 1, y, col("pavement", 5 if y <= 10 else 4))
        px(img, xr - 1, y, col("pavement", 1))
        for x in range(xl + 2, xr - 1):
            if y >= 13:
                shade = 3 if x <= 14 else (2 if x <= 19 else 1)
            else:
                shade = 4 if x <= 15 else (3 if x <= 20 else 2)
            px(img, x, y, col("pavement", shade))

    # Carved inner keystone relief border & central dwarven keystone boss
    hline(draw, 8, 23, 7, col("pavement", 2))
    for y in range(8, 12):
        xl, xr = wedge_bounds[y]
        px(img, xl + 3, y, col("pavement", 2))
        px(img, xr - 3, y, col("pavement", 4))
    hline(draw, 10, 15, 12, col("pavement", 5))
    hline(draw, 16, 21, 12, col("pavement", 4))

    # Central raised keystone boss (x=14..17, y=8..11)
    px(img, 15, 8, col("pavement", 6))
    px(img, 16, 8, col("pavement", 5))
    px(img, 14, 9, col("pavement", 6))
    px(img, 15, 9, col("pavement", 5))
    px(img, 16, 9, col("pavement", 3))
    px(img, 17, 9, col("pavement", 2))
    px(img, 14, 10, col("pavement", 5))
    px(img, 15, 10, col("pavement", 4))
    px(img, 16, 10, col("pavement", 3))
    px(img, 17, 10, col("pavement", 2))
    px(img, 15, 11, col("pavement", 2))
    px(img, 16, 11, col("pavement", 2))

    # Subtle granite mineral speckles
    granite_flecks = [
        (7, 3, col("concrete", 5)),
        (13, 3, col("concrete", 4)),
        (21, 3, col("concrete", 3)),
        (9, 6, col("concrete", 5)),
        (21, 6, col("concrete", 2)),
        (11, 9, col("concrete", 5)),
        (20, 9, col("concrete", 2)),
        (10, 11, col("stone", 3)),
        (19, 11, col("concrete", 2)),
    ]
    for fx, fy, fc in granite_flecks:
        px(img, fx, fy, fc)

    # Heavy iron corner brackets bolting granite wedge into seat rear
    for y in range(12, 15):
        px(img, 6, y, col("kuro", 0))
        px(img, 7, y, col("kuro", 5 if y == 12 else 4))
        px(img, 8, y, col("kuro", 0))
        px(img, 23, y, col("kuro", 0))
        px(img, 24, y, col("kuro", 4 if y == 12 else 2))
        px(img, 25, y, col("kuro", 0))

    # 5. Square oxblood leather seat (top surface y=14..19 + studded front apron y=20..23)
    px(img, 6, 14, col("maple", 0))
    px(img, 7, 14, col("maple", 3))
    hline(draw, 8, 23, 14, col("maple", 1))  # cast shadow at base of backrest
    px(img, 24, 14, col("maple", 1))
    px(img, 25, 14, col("maple", 0))

    for y in range(15, 19):
        px(img, 5, y, col("maple", 0))
        px(img, 6, y, col("maple", 4))  # lit left bolster
        for x in range(7, 25):
            if y >= 17 and x <= 14:
                shade = 4
            elif x <= 19:
                shade = 3
            else:
                shade = 2
            px(img, x, y, col("maple", shade))
        px(img, 25, y, col("maple", 1))
        px(img, 26, y, col("maple", 0))

    # Four leather cushion button-tuft dimples on square seat top
    for tx, ty, hi in [(11, 16, 4), (19, 16, 3), (10, 18, 5), (20, 18, 3)]:
        px(img, tx, ty, col("maple", 1))
        px(img, tx + 1, ty, col("maple", hi))

    # Plump front-top cushion roll highlight (y=19)
    px(img, 5, 19, col("maple", 0))
    hline(draw, 6, 13, 19, col("maple", 5))
    hline(draw, 14, 20, 19, col("maple", 4))
    hline(draw, 21, 24, 19, col("maple", 3))
    px(img, 25, 19, col("maple", 2))
    px(img, 26, 19, col("maple", 0))

    # Seat front apron (y=20..23)
    px(img, 5, 20, col("maple", 0))
    hline(draw, 6, 15, 20, col("maple", 2))
    hline(draw, 16, 25, 20, col("maple", 1))
    px(img, 26, 20, col("maple", 0))

    px(img, 5, 21, col("maple", 0))
    hline(draw, 6, 13, 21, col("maple", 3))
    hline(draw, 14, 21, 21, col("maple", 2))
    hline(draw, 22, 25, 21, col("maple", 1))
    px(img, 26, 21, col("maple", 0))

    # Copper upholstery tacks across leather front apron
    for sx, sc in [(8, 5), (12, 4), (16, 4), (19, 3), (23, 2)]:
        px(img, sx, 21, col("orange", sc))

    px(img, 5, 22, col("maple", 0))
    hline(draw, 6, 12, 22, col("maple", 2))
    hline(draw, 13, 25, 22, col("maple", 1))
    px(img, 26, 22, col("maple", 0))
    hline(draw, 5, 26, 23, col("maple", 0))

    # 6. Two thick crescent iron runners curling forward beneath the seat
    # Left crescent runner & front scroll curl (x=4..12, y=23..29)
    px(img, 5, 24, col("kuro", 4))
    px(img, 6, 24, col("kuro", 3))
    px(img, 7, 24, col("kuro", 0))

    hline(draw, 9, 10, 23, col("kuro", 0))
    px(img, 8, 24, col("kuro", 0))
    px(img, 9, 24, col("kuro", 6))
    px(img, 10, 24, col("kuro", 5))
    px(img, 11, 24, col("kuro", 0))

    px(img, 4, 25, col("kuro", 0))
    px(img, 5, 25, col("kuro", 4))
    px(img, 6, 25, col("kuro", 3))
    px(img, 7, 25, col("kuro", 0))
    px(img, 9, 25, col("kuro", 0))  # curl inner eye
    px(img, 10, 25, col("kuro", 5))
    px(img, 11, 25, col("kuro", 4))
    px(img, 12, 25, col("kuro", 0))

    px(img, 4, 26, col("kuro", 0))
    px(img, 5, 26, col("kuro", 5))
    px(img, 6, 26, col("kuro", 4))
    px(img, 7, 26, col("kuro", 2))
    px(img, 8, 26, col("kuro", 0))
    px(img, 9, 26, col("kuro", 0))
    px(img, 10, 26, col("kuro", 5))
    px(img, 11, 26, col("kuro", 3))
    px(img, 12, 26, col("kuro", 0))

    px(img, 4, 27, col("kuro", 0))
    px(img, 5, 27, col("kuro", 4))
    hline(draw, 6, 9, 27, col("kuro", 5))
    px(img, 10, 27, col("kuro", 4))
    px(img, 11, 27, col("kuro", 2))
    px(img, 12, 27, col("kuro", 0))

    px(img, 5, 28, col("kuro", 0))
    px(img, 6, 28, col("kuro", 3))
    hline(draw, 7, 8, 28, col("kuro", 4))
    px(img, 9, 28, col("kuro", 3))
    px(img, 10, 28, col("kuro", 2))
    px(img, 11, 28, col("kuro", 0))
    hline(draw, 6, 10, 29, col("kuro", 0))

    # Right crescent runner & front scroll curl (x=19..27, y=23..29)
    px(img, 24, 24, col("kuro", 0))
    px(img, 25, 24, col("kuro", 3))
    px(img, 26, 24, col("kuro", 2))

    hline(draw, 21, 22, 23, col("kuro", 0))
    px(img, 20, 24, col("kuro", 0))
    px(img, 21, 24, col("kuro", 5))
    px(img, 22, 24, col("kuro", 4))
    px(img, 23, 24, col("kuro", 0))

    px(img, 19, 25, col("kuro", 0))
    px(img, 20, 25, col("kuro", 5))
    px(img, 21, 25, col("kuro", 3))
    px(img, 22, 25, col("kuro", 0))  # curl inner eye
    px(img, 24, 25, col("kuro", 0))
    px(img, 25, 25, col("kuro", 3))
    px(img, 26, 25, col("kuro", 2))
    px(img, 27, 25, col("kuro", 0))

    px(img, 19, 26, col("kuro", 0))
    px(img, 20, 26, col("kuro", 4))
    px(img, 21, 26, col("kuro", 2))
    px(img, 22, 26, col("kuro", 0))
    px(img, 23, 26, col("kuro", 0))
    px(img, 24, 26, col("kuro", 3))
    px(img, 25, 26, col("kuro", 3))
    px(img, 26, 26, col("kuro", 2))
    px(img, 27, 26, col("kuro", 0))

    px(img, 19, 27, col("kuro", 0))
    hline(draw, 20, 23, 27, col("kuro", 4))
    hline(draw, 24, 25, 27, col("kuro", 3))
    px(img, 26, 27, col("kuro", 1))
    px(img, 27, 27, col("kuro", 0))

    px(img, 20, 28, col("kuro", 0))
    hline(draw, 21, 22, 28, col("kuro", 3))
    hline(draw, 23, 24, 28, col("kuro", 2))
    px(img, 25, 28, col("kuro", 1))
    px(img, 26, 28, col("kuro", 0))
    hline(draw, 21, 25, 29, col("kuro", 0))

    return img


def draw_copper_lunch_carrier():
    """32x32: Three wide copper stew pans nest in a low iron carrier, their stepped
    rims and broad square lifting handle visible above two heavy feet."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    # 1. Ground contact shadow beneath feet and carrier bridge
    hline(draw, 5, 26, 29, col("asphalt", 1))
    hline(draw, 4, 12, 30, col("asphalt", 0))
    hline(draw, 13, 18, 30, col("asphalt", 1))
    hline(draw, 19, 27, 30, col("asphalt", 0))

    def c_off(x):
        if x in (6, 25):
            return 0
        if x in (7, 8, 9, 22, 23, 24):
            return 1
        return 2

    def rim_lip(x):
        if x in (6, 25):
            return col("orange", 0)
        if x in (7, 8):
            return col("orange", 4)
        if 9 <= x <= 14:
            return col("orange", 5)
        if 15 <= x <= 19:
            return col("orange", 4)
        if 20 <= x <= 22:
            return col("orange", 3)
        return col("orange", 2)

    def rim_lower(x):
        if x in (6, 25):
            return col("orange", 0)
        if x in (7, 8):
            return col("orange", 3)
        if 9 <= x <= 14:
            return col("orange", 4)
        if 15 <= x <= 18:
            return col("orange", 3)
        if 19 <= x <= 22:
            return col("orange", 2)
        return col("orange", 1)

    def belly_shade(x):
        if x in (7, 24):
            return col("orange", 0)
        if x == 8:
            return col("orange", 2)
        if x in (9, 10):
            return col("orange", 4)
        if x == 11:
            return col("orange", 5)
        if x == 12:
            return col("orange", 4)
        if 13 <= x <= 17:
            return col("orange", 3)
        if 18 <= x <= 21:
            return col("orange", 2)
        return col("orange", 1)

    # 2. Top plane of top copper stew pan lid (3/4 oval ellipse y=5..11)
    hline(draw, 11, 20, 5, col("orange", 0))

    hline(draw, 8, 10, 6, col("orange", 0))
    hline(draw, 11, 16, 6, col("orange", 4))
    hline(draw, 17, 20, 6, col("orange", 3))
    hline(draw, 21, 23, 6, col("orange", 0))

    hline(draw, 6, 7, 7, col("orange", 0))
    hline(draw, 8, 10, 7, col("orange", 4))
    hline(draw, 11, 19, 7, col("orange", 1))  # stepped lid inner recess
    hline(draw, 20, 21, 7, col("orange", 2))
    hline(draw, 22, 23, 7, col("orange", 3))
    hline(draw, 24, 25, 7, col("orange", 0))

    for y in (8, 9):
        px(img, 6, y, col("orange", 0))
        px(img, 7, y, col("orange", 5))
        px(img, 8, y, col("orange", 4 if y == 8 else 3))
        hline(draw, 9, 13, y, col("orange", 3))
        hline(draw, 18, 22, y, col("orange", 2))
        px(img, 23, y, col("orange", 2 if y == 8 else 1))
        px(img, 24, y, col("orange", 1 if y == 8 else 2))
        px(img, 25, y, col("orange", 0))

    # Flat riveted iron lid vent medallion in center of top lid
    px(img, 14, 8, col("kuro", 0))
    px(img, 15, 8, col("kuro", 5))
    px(img, 16, 8, col("kuro", 4))
    px(img, 17, 8, col("kuro", 0))
    px(img, 14, 9, col("kuro", 0))
    px(img, 15, 9, col("kuro", 3))
    px(img, 16, 9, col("kuro", 2))
    px(img, 17, 9, col("kuro", 0))

    px(img, 6, 10, col("orange", 0))
    hline(draw, 7, 14, 10, col("orange", 4))
    hline(draw, 15, 20, 10, col("orange", 3))
    hline(draw, 21, 23, 10, col("orange", 2))
    px(img, 24, 10, col("orange", 1))
    px(img, 25, 10, col("orange", 0))

    hline(draw, 9, 15, 11, col("orange", 3))
    hline(draw, 16, 22, 11, col("orange", 2))

    # 3. Three nested wide copper stew pans with protruding stepped rims
    for x in range(6, 26):
        c = c_off(x)
        # Stepped Rim 1 (top pan)
        px(img, x, 10 + c, rim_lip(x))
        px(img, x, 11 + c, rim_lower(x))
        # Stepped Rim 2 (middle pan)
        px(img, x, 15 + c, rim_lip(x))
        px(img, x, 16 + c, rim_lower(x))
        # Stepped Rim 3 (bottom pan)
        px(img, x, 20 + c, rim_lip(x))
        px(img, x, 21 + c, rim_lower(x))

        if 7 <= x <= 24:
            under_sh = (
                col("orange", 0)
                if x in (7, 22, 23, 24)
                else (col("orange", 2) if x in (10, 11) else col("orange", 1))
            )
            # Pan 1 belly + nesting seam
            px(img, x, 12 + c, under_sh)
            px(img, x, 13 + c, belly_shade(x))
            px(img, x, 14 + c, col("orange", 0))

            # Pan 2 belly + nesting seam
            px(img, x, 17 + c, under_sh)
            px(img, x, 18 + c, belly_shade(x))
            px(img, x, 19 + c, col("orange", 0))

            # Pan 3 belly nesting down into low iron carrier
            px(img, x, 22 + c, under_sh)
            px(img, x, 23 + c, belly_shade(x))
            px(img, x, 24 + c, belly_shade(x))

    # 4. Broad square lifting handle arching cleanly above top pan and down sides
    # Top square horizontal bar (y=1..3, x=3..28) with forged central grip
    hline(draw, 4, 27, 1, col("kuro", 0))
    px(img, 3, 2, col("kuro", 0))
    hline(draw, 4, 10, 2, col("kuro", 5))
    hline(draw, 11, 17, 2, col("kuro", 6))
    hline(draw, 18, 21, 2, col("kuro", 5))
    hline(draw, 22, 27, 2, col("kuro", 4))
    px(img, 28, 2, col("kuro", 0))

    px(img, 3, 3, col("kuro", 0))
    px(img, 4, 3, col("kuro", 5))
    hline(draw, 5, 10, 3, col("kuro", 0))
    hline(draw, 11, 16, 3, col("kuro", 3))
    hline(draw, 17, 20, 3, col("kuro", 2))
    hline(draw, 21, 26, 3, col("kuro", 0))
    px(img, 27, 3, col("kuro", 4))
    px(img, 28, 3, col("kuro", 0))
    hline(draw, 11, 20, 4, col("kuro", 0))

    # Left & right vertical arms of the square lifting handle / side carrier straps
    for y in range(4, 25):
        px(img, 3, y, col("kuro", 0))
        px(img, 4, y, col("kuro", 5 if y <= 14 else 4))
        px(img, 5, y, col("kuro", 0))

        px(img, 26, y, col("kuro", 0))
        px(img, 27, y, col("kuro", 4 if y <= 12 else (3 if y <= 20 else 2)))
        px(img, 28, y, col("kuro", 0))

    # Side pivot rivets where handle locks into carrier frame
    px(img, 4, 21, col("kuro", 6))
    px(img, 27, 21, col("kuro", 5))

    # 5. Low iron carrier cradle wrapping bottom pan (y=23..28)
    for x in range(4, 28):
        if x in (4, 5, 26, 27):
            cb = 0
        elif x in (6, 7, 8, 9, 22, 23, 24, 25):
            cb = 1
        else:
            cb = 2

        px(img, x, 23 + cb, col("kuro", 0))
        if x in (4, 27):
            top_c = col("kuro", 4 if x == 4 else 2)
            low_c = col("kuro", 3 if x == 4 else 1)
        elif x <= 14:
            top_c = col("kuro", 5)
            low_c = col("kuro", 3)
        elif x <= 21:
            top_c = col("kuro", 4)
            low_c = col("kuro", 2)
        else:
            top_c = col("kuro", 3)
            low_c = col("kuro", 1)
        px(img, x, 24 + cb, top_c)
        px(img, x, 25 + cb, low_c)
        px(img, x, 26 + cb, col("kuro", 0))

    px(img, 3, 24, col("kuro", 0))
    px(img, 3, 25, col("kuro", 0))
    px(img, 28, 24, col("kuro", 0))
    px(img, 28, 25, col("kuro", 0))

    # Central vertical iron clasp on the low carrier
    for y in range(24, 28):
        px(img, 14, y, col("kuro", 0))
        px(img, 17, y, col("kuro", 0))
    px(img, 15, 24, col("kuro", 5))
    px(img, 16, 24, col("kuro", 4))
    px(img, 15, 25, col("kuro", 6))  # clasp rivet
    px(img, 16, 25, col("kuro", 3))
    px(img, 15, 26, col("kuro", 3))
    px(img, 16, 26, col("kuro", 2))
    px(img, 15, 27, col("kuro", 2))
    px(img, 16, 27, col("kuro", 1))

    # 6. Two heavy forged iron feet beneath the low carrier
    # Left heavy foot (x=5..11, y=26..29)
    px(img, 6, 26, col("kuro", 0))
    hline(draw, 7, 9, 26, col("kuro", 5))
    px(img, 10, 26, col("kuro", 3))
    px(img, 11, 26, col("kuro", 0))

    px(img, 5, 27, col("kuro", 0))
    hline(draw, 6, 8, 27, col("kuro", 5))
    hline(draw, 9, 10, 27, col("kuro", 3))
    px(img, 11, 27, col("kuro", 0))

    px(img, 5, 28, col("kuro", 0))
    hline(draw, 6, 8, 28, col("kuro", 4))
    hline(draw, 9, 10, 28, col("kuro", 2))
    px(img, 11, 28, col("kuro", 0))
    hline(draw, 5, 11, 29, col("kuro", 0))

    # Right heavy foot (x=20..26, y=26..29)
    px(img, 20, 26, col("kuro", 0))
    px(img, 21, 26, col("kuro", 4))
    hline(draw, 22, 24, 26, col("kuro", 3))
    px(img, 25, 26, col("kuro", 0))

    px(img, 20, 27, col("kuro", 0))
    hline(draw, 21, 22, 27, col("kuro", 4))
    hline(draw, 23, 25, 27, col("kuro", 2))
    px(img, 26, 27, col("kuro", 0))

    px(img, 20, 28, col("kuro", 0))
    hline(draw, 21, 22, 28, col("kuro", 3))
    hline(draw, 23, 25, 28, col("kuro", 1))
    px(img, 26, 28, col("kuro", 0))
    hline(draw, 20, 26, 29, col("kuro", 0))

    return img


def draw_bellows_mattress():
    """32x16: Low wedge-shaped floor cushion with a broad oxblood leather top
    and three deep bellows folds along its tapering front edge."""
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    # 1. Soft floor contact shadow at y=15
    px(img, 2, 15, col("asphalt", 1))
    hline(draw, 3, 28, 15, col("asphalt", 0))
    px(img, 29, 15, col("asphalt", 1))

    # 2. Wedge body across x=3..28 (tapering downward from left head to right foot)
    # Zone A: x=3..11 (thick left bolster end, top y=1..5, 3 folds y=6..14)
    for x in range(3, 12):
        # Broad oxblood leather top plane
        px(img, x, 1, col("maple", 0))
        px(img, x, 2, col("maple", 4 if x <= 8 else 3))
        px(img, x, 3, col("maple", 3))
        px(img, x, 4, col("maple", 4 if x <= 9 else 3))
        px(img, x, 5, col("maple", 5 if x <= 9 else 4))  # stitched front welt lip

        # Tapering front face with 3 deep bellows folds
        px(img, x, 6, col("maple", 1))  # recessed crease under top lip
        px(img, x, 7, col("maple", 5 if x <= 7 else 4))  # Fold 1 upper lit ridge
        px(img, x, 8, col("maple", 3 if x <= 8 else 2))  # Fold 1 lower slope
        px(img, x, 9, col("maple", 0))  # Deep bellows groove 1
        px(img, x, 10, col("maple", 4 if x <= 9 else 3))  # Fold 2 upper lit ridge
        px(img, x, 11, col("maple", 2))  # Fold 2 lower slope
        px(img, x, 12, col("maple", 0))  # Deep bellows groove 2
        px(img, x, 13, col("maple", 4 if x <= 7 else 3))  # Fold 3 lit ridge
        px(img, x, 14, col("maple", 0))  # bottom outline

    # Zone B: x=12..20 (middle wedge slope, top y=2..6, 3 folds y=7..14)
    for x in range(12, 21):
        px(img, x, 2, col("maple", 0))
        px(img, x, 3, col("maple", 3))
        px(img, x, 4, col("maple", 3))
        px(img, x, 5, col("maple", 4 if x <= 16 else 3))
        px(img, x, 6, col("maple", 4))  # front welt lip

        px(img, x, 7, col("maple", 1))  # recessed crease under top lip
        px(img, x, 8, col("maple", 4))  # Fold 1 ridge (tapered to 1px)
        px(img, x, 9, col("maple", 0))  # Deep bellows groove 1
        px(img, x, 10, col("maple", 4 if x <= 16 else 3))  # Fold 2 upper lit ridge
        px(img, x, 11, col("maple", 2 if x <= 17 else 1))  # Fold 2 lower slope
        px(img, x, 12, col("maple", 0))  # Deep bellows groove 2
        px(img, x, 13, col("maple", 3 if x <= 17 else 2))  # Fold 3 ridge
        px(img, x, 14, col("maple", 0))  # bottom outline

    # Zone C: x=21..28 (tapering right foot end, top y=3..7, 3 folds y=8..14)
    for x in range(21, 29):
        px(img, x, 3, col("maple", 0))
        px(img, x, 4, col("maple", 3 if x <= 24 else 2))
        px(img, x, 5, col("maple", 2))
        px(img, x, 6, col("maple", 3 if x <= 25 else 2))
        px(img, x, 7, col("maple", 4 if x <= 24 else 3))  # front welt lip

        px(img, x, 8, col("maple", 1))  # recessed crease under top lip
        px(img, x, 9, col("maple", 4 if x <= 24 else 3))  # Fold 1 ridge
        px(img, x, 10, col("maple", 0))  # Deep bellows groove 1
        px(img, x, 11, col("maple", 3 if x <= 25 else 2))  # Fold 2 ridge (tapered)
        px(img, x, 12, col("maple", 0))  # Deep bellows groove 2
        px(img, x, 13, col("maple", 3 if x <= 23 else 2))  # Fold 3 ridge
        px(img, x, 14, col("maple", 0))  # bottom outline

    # 3. Accordion zig-zag bellows teeth along left (x=2..3) and right (x=28..29) profiles
    # Left profile: top board overhang + 3 protruding pleat ridges + 2 indented deep creases
    vline(draw, 2, 2, 5, col("maple", 0))
    px(img, 3, 2, col("maple", 5))
    px(img, 3, 3, col("maple", 4))
    px(img, 3, 4, col("maple", 5))
    px(img, 3, 6, col("maple", 0))  # under-lip indent
    px(img, 2, 7, col("maple", 0))  # Fold 1 tooth out
    px(img, 2, 8, col("maple", 0))
    px(img, 3, 9, col("maple", 0))  # Groove 1 indent
    px(img, 2, 10, col("maple", 0))  # Fold 2 tooth out
    px(img, 2, 11, col("maple", 0))
    px(img, 3, 12, col("maple", 0))  # Groove 2 indent
    px(img, 2, 13, col("maple", 0))  # Fold 3 tooth out

    # Right profile: tapered top board + forged iron bellows clasp + 3 pleat teeth
    vline(draw, 29, 4, 7, col("maple", 0))
    px(img, 28, 8, col("maple", 0))  # under-lip indent
    px(img, 29, 9, col("maple", 0))  # Fold 1 tooth out
    px(img, 28, 10, col("maple", 0))  # Groove 1 indent
    px(img, 29, 11, col("maple", 0))  # Fold 2 tooth out
    px(img, 28, 12, col("maple", 0))  # Groove 2 indent
    px(img, 29, 13, col("maple", 0))  # Fold 3 tooth out

    # Forged iron bellows nozzle-strap clasp on the tapered right end
    px(img, 29, 5, col("kuro", 4))
    px(img, 29, 6, col("kuro", 3))
    px(img, 30, 5, col("kuro", 0))
    px(img, 30, 6, col("kuro", 0))
    px(img, 29, 4, col("kuro", 0))
    px(img, 29, 7, col("kuro", 0))

    # 4. Top oxblood leather detailing: quilted button tufts & copper bellows rivets
    for tx, ty, hi in [(7, 3, 4), (15, 4, 4), (23, 5, 3)]:
        px(img, tx, ty, col("maple", 1))
        px(img, tx + 1, ty, col("maple", hi))

    # Corner copper studs along the oxblood bellows board
    px(img, 4, 2, col("orange", 5))
    px(img, 4, 4, col("orange", 4))
    px(img, 27, 4, col("orange", 4))
    px(img, 27, 6, col("orange", 3))

    return img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-keystone-rocker", (32, 32), draw_keystone_rocker()),
        ("fa-dwarven-copper-lunch-carrier", (32, 32), draw_copper_lunch_carrier()),
        ("fa-dwarven-bellows-mattress", (32, 16), draw_bellows_mattress()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()