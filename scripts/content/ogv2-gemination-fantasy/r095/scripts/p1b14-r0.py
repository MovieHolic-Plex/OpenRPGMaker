import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

random.seed(42)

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


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()
}
VALID_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_tambourine_footrest() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    red = PAL["red"]
    cream = PAL["cream"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # Ground contact shadow (opaque dark ramp shades)
    hspan(img, 6, 25, 12, asphalt[0])
    hspan(img, 3, 28, 13, pavement[0])
    hspan(img, 6, 25, 13, asphalt[0])
    hspan(img, 6, 25, 14, pavement[0])
    hspan(img, 8, 23, 14, asphalt[0])
    hspan(img, 7, 12, 15, pavement[0])
    hspan(img, 19, 24, 15, pavement[0])
    hspan(img, 13, 18, 15, pavement[0])

    # Rear-left wooden foot (x=3..6, y=10..12)
    draw.rectangle([3, 10, 5, 12], fill=wood[0])
    px(img, 4, 10, wood[4])
    px(img, 5, 10, wood[2])
    px(img, 4, 11, wood[5])
    px(img, 5, 11, wood[3])
    px(img, 6, 11, wood[0])

    # Rear-right wooden foot (x=25..28, y=10..12)
    draw.rectangle([26, 10, 28, 12], fill=wood[0])
    px(img, 26, 10, wood[3])
    px(img, 27, 10, wood[1])
    px(img, 25, 11, wood[0])
    px(img, 26, 11, wood[2])
    px(img, 27, 11, wood[1])

    # Cylindrical front wall of red tambourine frame
    col_bottom = {}
    for x in range(3, 29):
        if x in (3, 28):
            col_bottom[x] = 9
        elif x in (4, 5, 26, 27):
            col_bottom[x] = 10
        elif x in (6, 7, 8, 23, 24, 25):
            col_bottom[x] = 11
        else:
            col_bottom[x] = 12

    for x in range(3, 29):
        yb = col_bottom[x]
        y_start = 4 if x in (3, 28) else (3 if x in (4, 27) else 6)
        for y in range(y_start, yb + 1):
            if x in (3, 28) or y == yb:
                px(img, x, y, red[0])
            else:
                if x <= 10:
                    shade = red[4] if y <= 8 else red[3]
                elif x <= 19:
                    shade = red[3] if y <= 8 else red[2]
                elif x <= 25:
                    shade = red[2] if y <= 8 else red[1]
                else:
                    shade = red[1]
                px(img, x, y, shade)

    # Dark recessed slot band wrapping around the front edge
    for x in range(4, 28):
        if x in (4, 5, 26, 27):
            band_ys = (8, 9)
        elif x in (6, 7, 8, 23, 24, 25):
            band_ys = (8, 9, 10)
        else:
            band_ys = (9, 10)
        for idx, by in enumerate(band_ys):
            if by < col_bottom[x]:
                px(img, x, by, darkwood[0] if idx == 0 else darkwood[1])

    # Elliptical skin-up top plane (y=1..7)
    # y=1: top red hoop outline
    hspan(img, 9, 22, 1, red[0])

    # y=2: upper hoop & top skin edge
    px(img, 6, 2, red[0])
    px(img, 7, 2, red[5])
    px(img, 8, 2, red[4])
    px(img, 9, 2, cream[1])
    hspan(img, 10, 16, 2, cream[6])
    hspan(img, 17, 21, 2, cream[5])
    px(img, 22, 2, cream[2])
    px(img, 23, 2, red[3])
    px(img, 24, 2, red[2])
    px(img, 25, 2, red[0])

    # y=3: wide upper drumhead
    px(img, 4, 3, red[0])
    px(img, 5, 3, red[5])
    px(img, 6, 3, cream[1])
    hspan(img, 7, 15, 3, cream[6])
    hspan(img, 16, 21, 3, cream[5])
    hspan(img, 22, 24, 3, cream[4])
    px(img, 25, 3, cream[2])
    px(img, 26, 3, red[2])
    px(img, 27, 3, red[0])

    # y=4: full width drumhead
    px(img, 3, 4, red[0])
    px(img, 4, 4, red[5])
    px(img, 5, 4, cream[2])
    hspan(img, 6, 13, 4, cream[6])
    hspan(img, 14, 20, 4, cream[5])
    hspan(img, 21, 25, 4, cream[4])
    px(img, 26, 4, cream[3])
    px(img, 27, 4, red[2])
    px(img, 28, 4, red[0])

    # Subtle minstrel strike wear/grain on taut skin center
    px(img, 14, 4, cream[4])
    px(img, 16, 4, cream[4])
    px(img, 15, 3, cream[5])

    # y=5: lower-mid drumhead
    px(img, 3, 5, red[0])
    px(img, 4, 5, red[4])
    hspan(img, 5, 14, 5, cream[5])
    hspan(img, 15, 22, 5, cream[4])
    hspan(img, 23, 26, 5, cream[3])
    px(img, 27, 5, red[2])
    px(img, 28, 5, red[0])

    # y=6: front inner skin curve & front hoop sides
    px(img, 3, 6, red[0])
    px(img, 4, 6, red[4])
    px(img, 5, 6, red[5])
    px(img, 6, 6, red[4])
    hspan(img, 7, 16, 6, cream[4])
    hspan(img, 17, 22, 6, cream[3])
    hspan(img, 23, 24, 6, cream[2])
    px(img, 25, 6, red[3])
    px(img, 26, 6, red[2])
    px(img, 27, 6, red[1])
    px(img, 28, 6, red[0])

    # y=7: front hoop top lip across center
    hspan(img, 7, 13, 7, red[5])
    hspan(img, 14, 19, 7, red[4])
    hspan(img, 20, 24, 7, red[3])

    # Three broad brass jingles breaking the dark band around front edge
    # Left broad brass jingle (x=5..8, y=8..10)
    px(img, 5, 8, yellow[4])
    px(img, 6, 8, yellow[5])
    px(img, 7, 8, yellow[5])
    px(img, 8, 8, yellow[3])
    px(img, 5, 9, yellow[1])
    px(img, 6, 9, yellow[3])
    px(img, 7, 9, yellow[4])
    px(img, 8, 9, yellow[0])
    px(img, 5, 10, yellow[3])
    px(img, 6, 10, yellow[4])
    px(img, 7, 10, yellow[2])
    px(img, 8, 10, yellow[0])

    # Center broad brass jingle (x=14..17, y=9..11)
    px(img, 14, 9, yellow[4])
    px(img, 15, 9, yellow[5])
    px(img, 16, 9, yellow[5])
    px(img, 17, 9, yellow[3])
    px(img, 14, 10, yellow[1])
    px(img, 15, 10, yellow[3])
    px(img, 16, 10, yellow[4])
    px(img, 17, 10, yellow[1])
    px(img, 14, 11, yellow[3])
    px(img, 15, 11, yellow[4])
    px(img, 16, 11, yellow[2])
    px(img, 17, 11, yellow[0])

    # Right broad brass jingle (x=23..26, y=8..10)
    px(img, 23, 8, yellow[4])
    px(img, 24, 8, yellow[5])
    px(img, 25, 8, yellow[3])
    px(img, 26, 8, yellow[2])
    px(img, 23, 9, yellow[1])
    px(img, 24, 9, yellow[3])
    px(img, 25, 9, yellow[2])
    px(img, 26, 9, yellow[0])
    px(img, 23, 10, yellow[2])
    px(img, 24, 10, yellow[3])
    px(img, 25, 10, yellow[1])
    px(img, 26, 10, yellow[0])

    # Front-left wooden foot (x=8..11, y=12..14)
    draw.rectangle([8, 12, 11, 14], fill=wood[0])
    px(img, 9, 12, wood[5])
    px(img, 10, 12, wood[3])
    px(img, 9, 13, wood[6])
    px(img, 10, 13, wood[4])

    # Front-right wooden foot (x=20..23, y=12..14)
    draw.rectangle([20, 12, 23, 14], fill=wood[0])
    px(img, 21, 12, wood[4])
    px(img, 22, 12, wood[2])
    px(img, 21, 13, wood[5])
    px(img, 22, 13, wood[2])

    return img


def draw_roll_of_tablecloths() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    red = PAL["red"]
    aka = PAL["aka"]
    maple = PAL["maple"]
    cream = PAL["cream"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    def gingham_barrel(x: int, y: int, light_bias: int) -> tuple[int, int, int, int]:
        gx = (x // 2) % 2
        gy = y % 2
        if gx == 0 and gy == 0:
            idx = max(2, min(6, 5 + light_bias))
            return cream[idx]
        elif gx != gy:
            idx = max(2, min(6, 5 + light_bias))
            return aka[idx]
        else:
            idx = max(1, min(4, 3 + light_bias))
            return red[idx]

    def draw_squat_roll(ox: int, oy_front: int, oy_back: int, bias_base: int) -> None:
        # Receding cylindrical checked barrel top (width 12: ox..ox+11)
        for y in range(oy_back, oy_front + 3):
            if y == oy_back:
                x0, x1 = ox + 3, ox + 8
            elif y == oy_back + 1:
                x0, x1 = ox + 1, ox + 10
            else:
                x0, x1 = ox, ox + 11
            for x in range(x0, x1 + 1):
                if y == oy_back or x == x0 or x == x1:
                    px(img, x, y, red[0])
                elif y == oy_back + 1 and x in (x0 + 1, x1 - 1):
                    px(img, x, y, red[0])
                else:
                    rel_x = x - ox
                    local_bias = bias_base + (1 if rel_x <= 4 else (0 if rel_x <= 7 else -1))
                    px(img, x, y, gingham_barrel(x, y, local_bias))

        # Front cream spiral end (12x7 oval: ox..ox+11, oy_front..oy_front+6)
        spans = [
            (3, 8),
            (1, 10),
            (0, 11),
            (0, 11),
            (0, 11),
            (1, 10),
            (3, 8),
        ]
        for dy, (sx0, sx1) in enumerate(spans):
            y = oy_front + dy
            for dx in range(sx0, sx1 + 1):
                x = ox + dx
                is_edge = (
                    dy in (0, 6)
                    or dx in (sx0, sx1)
                    or (dy in (1, 5) and dx in (sx0 + 1, sx1 - 1))
                )
                if is_edge:
                    if dy <= 2:
                        px(img, x, y, red[0])
                    elif dy <= 4 and dx in (sx0, sx1):
                        px(img, x, y, red[0] if dx == sx0 else cream[0])
                    else:
                        px(img, x, y, cream[0])
                else:
                    if dx + dy <= 5:
                        c_idx = 6 + min(0, bias_base)
                    elif dx + dy <= 9:
                        c_idx = 5 + min(0, bias_base)
                    elif dx + dy <= 12:
                        c_idx = 4 + min(0, bias_base)
                    else:
                        c_idx = 3
                    px(img, x, y, cream[max(2, min(6, c_idx))])

        # True open Archimedes cloth-roll spiral inside 12x7 oval
        spiral_dark = [
            (9, 5, cream[0]),
            (9, 4, cream[1]),
            (9, 3, aka[2]),
            (8, 2, aka[2]),
            (7, 2, cream[1]),
            (6, 2, cream[1]),
            (5, 2, aka[3]),
            (4, 2, cream[1]),
            (3, 3, cream[1]),
            (4, 4, cream[1]),
            (5, 4, aka[3]),
            (6, 4, cream[1]),
            (6, 3, cream[0]),
        ]
        for dx, dy, scol in spiral_dark:
            px(img, ox + dx, oy_front + dy, scol)

    # Soft contact shadow beneath bundle
    hspan(img, 3, 28, 14, pavement[0])
    hspan(img, 5, 26, 14, asphalt[0])
    hspan(img, 5, 26, 15, pavement[0])
    hspan(img, 13, 18, 15, asphalt[0])

    # Bottom-left roll & bottom-right roll
    draw_squat_roll(ox=4, oy_front=8, oy_back=5, bias_base=0)
    draw_squat_roll(ox=16, oy_front=8, oy_back=5, bias_base=-1)

    # Center crevice shadow between bottom rolls
    px(img, 15, 11, maple[0])
    px(img, 16, 11, maple[0])
    px(img, 15, 12, cream[0])
    px(img, 16, 12, cream[0])

    # Top roll nestled in saddle (ox=10, front oval y=4..10, back top y=1..4)
    # Saddle contact shadow onto lower rolls
    hspan(img, 11, 14, 10, cream[1])
    hspan(img, 17, 20, 10, cream[0])
    draw_squat_roll(ox=10, oy_front=4, oy_back=1, bias_base=1)

    # Loose checked corner folded diagonally over the top-right of the bundle
    flap_rows = {
        1: (15, 19),
        2: (16, 21),
        3: (17, 23),
        4: (18, 24),
        5: (19, 25),
        6: (20, 24),
        7: (21, 23),
        8: (22, 22),
    }
    # Subtle drop shadow under draping triangular corner tip
    px(img, 20, 7, cream[1])
    px(img, 21, 8, cream[0])
    px(img, 22, 9, cream[0])
    px(img, 23, 8, red[0])
    px(img, 24, 7, red[0])
    px(img, 25, 6, red[0])

    for y, (fx0, fx1) in flap_rows.items():
        for x in range(fx0, fx1 + 1):
            if y in (1, 8) or x in (fx0, fx1):
                px(img, x, y, red[0])
            else:
                # Diagonal rotated gingham checks on the folded corner flap
                u = ((x + y) // 2) % 2
                v = ((x - y) // 2) % 2
                if u == 0 and v == 0:
                    col = cream[6] if y <= 4 else cream[5]
                elif u != v:
                    col = red[4] if y <= 4 else aka[4]
                else:
                    col = red[3] if y <= 4 else red[2]
                px(img, x, y, col)

    # Fold highlight along top-left crease of loose flap
    px(img, 17, 2, cream[6])
    px(img, 18, 3, aka[6])
    px(img, 19, 4, cream[6])

    return img


def draw_pumpernickel_loaf_safe() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    cha = PAL["cha"]
    earth = PAL["earth"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # Ground contact shadow
    px(img, 2, 14, pavement[0])
    px(img, 29, 14, pavement[0])
    hspan(img, 3, 28, 15, pavement[0])
    hspan(img, 5, 26, 15, asphalt[0])

    # Flat dark walnut base plinth (x=3..28, y=13..14)
    px(img, 3, 13, darkwood[0])
    hspan(img, 4, 12, 13, darkwood[5])
    hspan(img, 13, 20, 13, darkwood[4])
    hspan(img, 21, 27, 13, darkwood[2])
    px(img, 28, 13, darkwood[0])
    hspan(img, 3, 28, 14, darkwood[0])

    # Squat dark walnut cashbox front face (x=4..27, y=8..12)
    for y in range(8, 13):
        px(img, 4, y, darkwood[0])
        px(img, 27, y, darkwood[0])
        for x in range(5, 27):
            if y == 8:
                # Overhang shadow under domed rye-loaf lid
                col = darkwood[3] if x in (5, 6) else darkwood[1]
            elif x in (5, 6):
                # Lit left walnut corner stile
                col = darkwood[5] if (x == 5 and y <= 11) else darkwood[4]
            elif x in (25, 26):
                # Shaded right walnut corner stile
                col = darkwood[2] if x == 25 else darkwood[1]
            else:
                # Recessed front dark walnut panel with subtle horizontal woodgrain
                if y == 9:
                    col = darkwood[4] if x <= 14 else darkwood[3]
                elif y == 10:
                    col = darkwood[3] if x <= 18 else darkwood[2]
                elif y == 11:
                    col = darkwood[4] if (x <= 11 and x % 3 != 0) else (darkwood[3] if x <= 16 else darkwood[2])
                else:
                    col = darkwood[2] if x <= 17 else darkwood[1]
            px(img, x, y, col)

    # Vertical panel groove accents inside corner stiles
    for y in range(9, 13):
        px(img, 7, y, darkwood[1])
        px(img, 24, y, darkwood[0] if y == 12 else darkwood[1])

    # Domed rye-loaf lid (y=1..7, x=3..28)
    # y=1: domed top outline
    hspan(img, 7, 24, 1, wood[0])

    # y=2: upper loaf crown
    hspan(img, 5, 6, 2, wood[0])
    hspan(img, 7, 14, 2, cha[5])
    hspan(img, 15, 21, 2, cha[4])
    hspan(img, 22, 24, 2, cha[3])
    hspan(img, 25, 26, 2, wood[0])

    # y=3: upper-mid domed pumpernickel crust
    px(img, 4, 3, wood[0])
    hspan(img, 5, 13, 3, cha[5])
    hspan(img, 14, 21, 3, cha[4])
    hspan(img, 22, 25, 3, cha[3])
    px(img, 26, 3, cha[2])
    px(img, 27, 3, wood[0])

    # y=4: widest domed belly
    px(img, 3, 4, wood[0])
    hspan(img, 4, 12, 4, cha[4])
    hspan(img, 13, 20, 4, cha[3])
    hspan(img, 21, 26, 4, cha[2])
    px(img, 27, 4, cha[1])
    px(img, 28, 4, wood[0])

    # y=5: lower front curve of domed loaf
    px(img, 3, 5, wood[0])
    hspan(img, 4, 11, 5, cha[3])
    hspan(img, 12, 20, 5, cha[2])
    hspan(img, 21, 27, 5, cha[1])
    px(img, 28, 5, wood[0])

    # y=6: overhanging baked crust rim
    px(img, 3, 6, wood[0])
    hspan(img, 4, 10, 6, cha[2])
    hspan(img, 11, 21, 6, cha[1])
    hspan(img, 22, 27, 6, cha[0])
    px(img, 28, 6, wood[0])

    # y=7: lid-to-cashbox seam
    hspan(img, 4, 27, 7, darkwood[0])

    # Subtle flour-dusted rye crust highlights & baked dimples
    px(img, 6, 3, earth[5])
    px(img, 8, 2, earth[5])
    px(img, 13, 2, earth[5])
    px(img, 25, 5, cha[0])

    # Three deep diagonal scores across the domed rye-loaf lid
    score_anchors = [10, 16, 22]
    for idx, sx in enumerate(score_anchors):
        lit_top = cha[6] if idx < 2 else cha[5]
        lit_mid = cha[7] if idx < 2 else cha[6]
        lit_low = cha[5] if idx < 2 else cha[4]

        # y=2 top tip of diagonal score
        px(img, sx, 2, wood[0])
        px(img, sx + 1, 2, lit_top)

        # y=3 deep wide middle of score
        px(img, sx - 1, 3, wood[0])
        px(img, sx, 3, cha[1])
        px(img, sx + 1, 3, lit_mid)

        # y=4 deep middle-lower of score
        px(img, sx - 2, 4, wood[0])
        px(img, sx - 1, 4, cha[0])
        px(img, sx, 4, lit_top)

        # y=5 lower taper of score
        px(img, sx - 3, 5, cha[0])
        px(img, sx - 2, 5, lit_low)

    # Broad brass hasp across the front (x=13..18, y=6..12)
    # Cast shadow from brass hasp onto dark walnut front
    for y in range(8, 13):
        px(img, 19, y, darkwood[0])

    # Top hinge strap mounted to front rim of loaf lid (y=6)
    px(img, 13, 6, yellow[0])
    px(img, 14, 6, yellow[5])
    px(img, 15, 6, yellow[5])
    px(img, 16, 6, yellow[4])
    px(img, 17, 6, yellow[3])
    px(img, 18, 6, yellow[0])

    # Hinge knuckle over lid seam (y=7)
    px(img, 13, 7, yellow[0])
    hspan(img, 14, 17, 7, yellow[2])
    px(img, 18, 7, yellow[0])

    # Broad front hasp plate (y=8..11) with staple clasp & keyhole
    px(img, 13, 8, yellow[0])
    px(img, 14, 8, yellow[5])
    px(img, 15, 8, yellow[4])
    px(img, 16, 8, yellow[4])
    px(img, 17, 8, yellow[3])
    px(img, 18, 8, yellow[0])

    px(img, 13, 9, yellow[0])
    px(img, 14, 9, yellow[4])
    px(img, 15, 9, darkwood[0])
    px(img, 16, 9, yellow[5])
    px(img, 17, 9, yellow[3])
    px(img, 18, 9, yellow[0])

    px(img, 13, 10, yellow[0])
    px(img, 14, 10, yellow[4])
    px(img, 15, 10, darkwood[0])
    px(img, 16, 10, yellow[3])
    px(img, 17, 10, yellow[2])
    px(img, 18, 10, yellow[0])

    px(img, 13, 11, yellow[0])
    px(img, 14, 11, yellow[3])
    px(img, 15, 11, yellow[3])
    px(img, 16, 11, yellow[2])
    px(img, 17, 11, yellow[1])
    px(img, 18, 11, yellow[0])

    # Chamfered lower edge of broad hasp (y=12)
    hspan(img, 14, 17, 12, yellow[0])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-minstrels-tambourine-footrest": (draw_tambourine_footrest(), (32, 16)),
        "fa-tavern-roll-of-tablecloths": (draw_roll_of_tablecloths(), (32, 16)),
        "fa-pumpernickel-loaf-safe": (draw_pumpernickel_loaf_safe(), (32, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()