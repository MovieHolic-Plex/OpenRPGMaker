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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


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


def verify_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x = idx % img.width
                y = idx // img.width
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is empty")


def draw_padded_flask_sled() -> Image.Image:
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    blue = PAL["blue"]
    orange = PAL["orange"]
    asphalt = PAL["asphalt"]

    # 1. Opaque contact shadow beneath sled & upturned front nose
    hline(img, 9, 43, 27, asphalt[0])
    hline(img, 10, 44, 28, asphalt[0])
    hline(img, 12, 42, 29, asphalt[1])
    px(img, 44, 26, asphalt[1])
    px(img, 45, 27, asphalt[1])

    hline(img, 4, 5, 22, asphalt[1])
    hline(img, 5, 6, 23, asphalt[1])
    px(img, 4, 24, asphalt[1])
    hline(img, 5, 7, 24, asphalt[0])
    px(img, 5, 25, asphalt[1])
    hline(img, 6, 8, 25, asphalt[0])
    px(img, 6, 26, asphalt[1])
    hline(img, 7, 9, 26, asphalt[0])
    px(img, 7, 27, asphalt[1])
    px(img, 8, 27, asphalt[0])

    # 2. Back broad oak runner (horizontal beam + upturned left nose)
    hline(img, 10, 42, 4, wood[0])
    hline(img, 10, 32, 5, wood[6])
    hline(img, 33, 42, 5, wood[5])
    px(img, 43, 5, wood[0])

    hline(img, 10, 36, 6, wood[5])
    hline(img, 37, 42, 6, wood[4])
    px(img, 43, 6, wood[2])
    px(img, 44, 6, wood[0])

    hline(img, 10, 38, 7, wood[4])
    hline(img, 39, 42, 7, wood[3])
    px(img, 43, 7, wood[2])
    px(img, 44, 7, wood[0])

    hline(img, 10, 42, 8, wood[2])
    px(img, 43, 8, wood[1])
    px(img, 44, 8, wood[0])
    hline(img, 10, 43, 9, wood[0])

    for gx in (14, 21, 28, 35):
        px(img, gx, 5, wood[5])
        px(img, gx + 1, 6, wood[4])
        px(img, gx + 2, 7, wood[3])
    px(img, 12, 6, wood[3])
    px(img, 40, 6, wood[3])

    # Back upturned nose (x = 3..9, y = 2..9)
    hline(img, 4, 6, 2, wood[0])
    px(img, 3, 3, wood[0])
    hline(img, 4, 6, 3, wood[6])
    px(img, 7, 3, wood[0])

    px(img, 3, 4, wood[0])
    hline(img, 4, 5, 4, wood[5])
    hline(img, 6, 7, 4, wood[6])
    hline(img, 8, 9, 4, wood[0])

    px(img, 3, 5, wood[0])
    hline(img, 4, 5, 5, wood[4])
    hline(img, 6, 8, 5, wood[5])
    px(img, 9, 5, wood[6])

    px(img, 4, 6, wood[0])
    hline(img, 5, 6, 6, wood[3])
    hline(img, 7, 9, 6, wood[5])

    px(img, 5, 7, wood[0])
    hline(img, 6, 7, 7, wood[2])
    hline(img, 8, 9, 7, wood[4])

    px(img, 6, 8, wood[0])
    hline(img, 7, 9, 8, wood[2])
    hline(img, 7, 9, 9, wood[0])

    # 3. Oak end-crossbars enclosing the quilted cradle
    rect(img, 7, 9, 9, 19, wood[3])
    vline(img, 6, 9, 14, wood[0])
    vline(img, 7, 9, 13, wood[4])
    vline(img, 8, 9, 19, wood[2])

    vline(img, 41, 9, 19, wood[1])
    vline(img, 42, 8, 19, wood[5])
    vline(img, 43, 8, 19, wood[3])
    vline(img, 44, 8, 20, wood[0])
    px(img, 42, 8, wood[6])
    px(img, 42, 13, wood[4])
    px(img, 42, 17, wood[4])

    # 4. Blue quilted hollow between the two runners (x = 9..40, y = 9..19)
    for y in range(9, 20):
        for x in range(9, 41):
            if y == 9 or y == 19 or x == 9 or x == 40:
                px(img, x, y, blue[0])
                continue
            if y in (10, 11):
                base = 3
            elif y in (12, 13, 14):
                base = 2
            elif y in (15, 16):
                base = 3
            else:
                base = 4

            if x == 10:
                base = max(2, base - 1)
            elif x == 39:
                base = min(4, base + 1)

            d1 = (x + y) % 4
            d2 = (x - y) % 4
            if d1 == 0 and d2 == 0:
                shade = 0
            elif d1 == 0 or d2 == 0:
                shade = max(1, base - 1)
            elif d1 == 1 and d2 in (1, 3) and y >= 15:
                shade = min(5, base + 1)
            elif d1 == 2 and d2 == 2:
                shade = min(4, base + 1)
            else:
                shade = base
            px(img, x, y, blue[shade])

    # 5. Long-necked amber flask lying lengthwise in the hollow
    spans: dict[int, tuple[int, int]] = {
        10: (11, 15),
        11: (10, 16),
        12: (11, 15),
    }
    for x in range(13, 22):
        spans[x] = (11, 15)
    spans[22] = (10, 16)
    spans[23] = (9, 17)
    spans[24] = (8, 17)
    spans[25] = (8, 18)
    spans[26] = (8, 18)
    for x in range(27, 36):
        spans[x] = (7, 18)
    spans[36] = (8, 18)
    spans[37] = (8, 18)
    spans[38] = (9, 17)
    spans[39] = (10, 16)

    # Cushion indentation crease under and behind the flask
    for x, (yt, yb) in spans.items():
        if 9 < x < 40 and yb + 1 <= 18:
            px(img, x, yb + 1, blue[0])
        if 23 <= x <= 38 and yb + 2 <= 18:
            px(img, x, yb + 2, blue[1])
    for y in range(11, 17):
        px(img, 40, y, blue[0])

    # Draw amber flask interior and material outline (orange[0])
    for x in range(10, 40):
        yt, yb = spans[x]
        prev_yt, prev_yb = spans.get(x - 1, (99, -1))
        next_yt, next_yb = spans.get(x + 1, (99, -1))
        for y in range(yt, yb + 1):
            is_edge = (
                y == yt
                or y == yb
                or x == 10
                or x == 39
                or y < prev_yt
                or y > prev_yb
                or y < next_yt
                or y > next_yb
            )
            if is_edge:
                if x == 10 and 12 <= y <= 14:
                    # Bore opening at flared glass mouth
                    px(img, x, y, orange[1] if y == 13 else orange[0])
                else:
                    px(img, x, y, orange[0])
                continue

            # Flared mouth rim (x = 11..12)
            if x == 11:
                rim_map = {11: 5, 12: 4, 13: 2, 14: 3, 15: 1}
                px(img, x, y, orange[rim_map.get(y, 3)])
            elif x == 12:
                col_map = {12: 4, 13: 2, 14: 1}
                px(img, x, y, orange[col_map.get(y, 2)])
            # Long slender neck (x = 13..22)
            elif x <= 22:
                if y == yt + 1:
                    px(img, x, y, orange[5] if 14 <= x <= 20 else orange[4])
                elif y == yt + 2:
                    px(img, x, y, orange[3])
                elif y == yt + 3:
                    px(img, x, y, orange[2])
                else:
                    px(img, x, y, orange[1])
            # Bulbous amber belly (x = 23..38)
            else:
                t = (y - yt) / float(yb - yt)
                if y == 8 and 27 <= x <= 33:
                    shade = 5
                elif y == 9 and 25 <= x <= 34:
                    shade = 5 if 26 <= x <= 31 else 4
                elif y == 10 and 25 <= x <= 29:
                    shade = 5 if 26 <= x <= 27 else 4
                elif y == 15 and 31 <= x <= 35:
                    # Internal amber glass bounce reflection
                    shade = 4
                elif y in (15, 16) and 29 <= x <= 36 and y < yb - 1:
                    shade = 3
                elif t < 0.42:
                    shade = 4 if x <= 34 else 3
                elif t < 0.68:
                    shade = 3 if x <= 35 else 2
                else:
                    shade = 1 if y >= yb - 1 or x >= 37 else 2
                px(img, x, y, orange[shade])

    # 6. Front broad oak runner + upturned left nose (foreground)
    hline(img, 10, 42, 19, wood[0])
    hline(img, 9, 34, 20, wood[6])
    hline(img, 35, 42, 20, wood[5])
    px(img, 43, 20, wood[0])

    hline(img, 9, 37, 21, wood[5])
    hline(img, 38, 42, 21, wood[4])
    px(img, 43, 21, wood[3])
    px(img, 44, 21, wood[0])

    hline(img, 9, 35, 22, wood[6])
    hline(img, 36, 42, 22, wood[5])
    px(img, 43, 22, wood[3])
    px(img, 44, 22, wood[0])

    hline(img, 9, 42, 23, wood[3])
    px(img, 43, 23, wood[2])
    px(img, 44, 23, wood[0])

    hline(img, 9, 42, 24, wood[2])
    px(img, 43, 24, wood[1])
    px(img, 44, 24, wood[0])

    hline(img, 9, 42, 25, wood[1])
    px(img, 43, 25, wood[0])
    hline(img, 9, 42, 26, wood[0])

    for gx in (13, 20, 27, 34):
        px(img, gx, 20, wood[5])
        px(img, gx + 1, 21, wood[4])
        px(img, gx + 2, 22, wood[5])
    hline(img, 16, 22, 23, wood[4])
    hline(img, 28, 33, 23, wood[4])
    hline(img, 13, 18, 24, wood[3])
    hline(img, 25, 31, 24, wood[3])
    px(img, 11, 23, wood[4])
    px(img, 11, 24, wood[1])
    px(img, 39, 23, wood[4])
    px(img, 39, 24, wood[1])

    # Front upturned nose sweeping upward (x = 2..9, y = 11..26)
    nose_cols: dict[int, list[tuple[int, int]]] = {
        9: [(18, 0), (19, 6), (20, 5), (21, 6), (22, 3), (23, 3), (24, 2), (25, 1), (26, 0)],
        8: [(17, 0), (18, 6), (19, 5), (20, 6), (21, 3), (22, 2), (23, 2), (24, 1), (25, 0)],
        7: [(15, 0), (16, 6), (17, 5), (18, 5), (19, 4), (20, 3), (21, 2), (22, 2), (23, 1), (24, 0)],
        6: [(13, 0), (14, 6), (15, 5), (16, 5), (17, 4), (18, 3), (19, 3), (20, 2), (21, 2), (22, 1), (23, 0)],
        5: [(11, 0), (12, 6), (13, 5), (14, 5), (15, 4), (16, 3), (17, 3), (18, 2), (19, 2), (20, 1), (21, 0), (22, 0)],
        4: [(11, 0), (12, 6), (13, 6), (14, 5), (15, 4), (16, 3), (17, 2), (18, 1), (19, 0), (20, 0)],
        3: [(11, 0), (12, 6), (13, 5), (14, 3), (15, 2), (16, 1), (17, 0), (18, 0)],
        2: [(12, 0), (13, 0), (14, 0), (15, 0), (16, 0)],
    }
    for x, entries in nose_cols.items():
        for y, shade in entries:
            px(img, x, y, wood[shade])

    return img


def draw_copper_bath_thermometer() -> Image.Image:
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    aka = PAL["aka"]
    yellow = PAL["yellow"]
    glass = PAL["glass"]
    maple = PAL["maple"]
    red = PAL["red"]
    white = PAL["white"]
    asphalt = PAL["asphalt"]

    # 1. Opaque contact shadow beneath the two copper fork prongs
    hline(img, 4, 11, 45, asphalt[0])
    hline(img, 5, 10, 46, asphalt[1])
    px(img, 3, 44, asphalt[1])
    px(img, 12, 44, asphalt[1])

    hline(img, 20, 27, 45, asphalt[0])
    hline(img, 21, 26, 46, asphalt[1])
    px(img, 19, 44, asphalt[1])
    px(img, 28, 44, asphalt[1])

    hline(img, 12, 19, 41, asphalt[1])

    # 2. Forked copper foot (two distinct forward/sideways prongs + central yoke)
    px(img, 10, 36, aka[0])
    hline(img, 11, 15, 36, aka[5])
    hline(img, 16, 20, 36, aka[3])
    px(img, 21, 36, aka[0])

    px(img, 8, 37, aka[0])
    px(img, 9, 37, aka[6])
    px(img, 10, 37, aka[5])
    hline(img, 11, 20, 37, aka[0])
    px(img, 21, 37, aka[4])
    px(img, 22, 37, aka[3])
    px(img, 23, 37, aka[0])

    px(img, 6, 38, aka[0])
    px(img, 7, 38, aka[7])
    hline(img, 8, 11, 38, aka[6])
    hline(img, 12, 15, 38, aka[5])
    hline(img, 16, 22, 38, aka[4])
    hline(img, 23, 24, 38, aka[2])
    px(img, 25, 38, aka[0])

    px(img, 4, 39, aka[0])
    px(img, 5, 39, aka[7])
    hline(img, 6, 11, 39, aka[6])
    hline(img, 12, 14, 39, aka[3])
    hline(img, 15, 16, 39, aka[2])
    hline(img, 17, 19, 39, aka[3])
    hline(img, 20, 25, 39, aka[5])
    px(img, 26, 39, aka[3])
    px(img, 27, 39, aka[0])

    # Row 40: prongs split apart around open central fork notch (x = 13..18)
    px(img, 3, 40, aka[0])
    px(img, 4, 40, aka[7])
    hline(img, 5, 9, 40, aka[5])
    hline(img, 10, 11, 40, aka[4])
    px(img, 12, 40, aka[0])
    hline(img, 13, 18, 40, aka[0])
    px(img, 19, 40, aka[0])
    px(img, 20, 40, aka[6])
    hline(img, 21, 25, 40, aka[4])
    hline(img, 26, 27, 40, aka[3])
    px(img, 28, 40, aka[0])

    # Row 41: top-to-front bevel highlight on both prongs
    px(img, 3, 41, aka[0])
    hline(img, 4, 8, 41, aka[7])
    hline(img, 9, 10, 41, aka[5])
    px(img, 11, 41, aka[3])
    px(img, 12, 41, aka[0])

    px(img, 19, 41, aka[0])
    hline(img, 20, 22, 41, aka[6])
    hline(img, 23, 26, 41, aka[5])
    px(img, 27, 41, aka[2])
    px(img, 28, 41, aka[0])

    # Rows 42..44: front vertical thickness of left & right copper prongs
    px(img, 3, 42, aka[0])
    hline(img, 4, 8, 42, aka[4])
    hline(img, 9, 11, 42, aka[3])
    px(img, 12, 42, aka[0])

    px(img, 19, 42, aka[0])
    hline(img, 20, 23, 42, aka[3])
    hline(img, 24, 27, 42, aka[2])
    px(img, 28, 42, aka[0])

    px(img, 3, 43, aka[0])
    hline(img, 4, 8, 43, aka[3])
    hline(img, 9, 10, 43, aka[2])
    px(img, 11, 43, aka[0])

    px(img, 20, 43, aka[0])
    hline(img, 21, 24, 43, aka[2])
    hline(img, 25, 27, 43, aka[1])
    px(img, 28, 43, aka[0])

    hline(img, 4, 10, 44, aka[0])
    hline(img, 21, 27, 44, aka[0])

    # Copper rivets on prong shoulders
    px(img, 8, 39, aka[7])
    px(img, 9, 39, aka[2])
    px(img, 22, 39, aka[6])
    px(img, 23, 39, aka[2])

    # 3. Tall glass tube (x = 11..20, 10px wide) + thick red column (x = 14..17, 4px wide)
    vline(img, 11, 10, 28, glass[0])
    vline(img, 20, 10, 28, glass[0])
    vline(img, 12, 11, 28, glass[6])
    vline(img, 13, 11, 28, glass[4])
    vline(img, 18, 11, 28, glass[4])
    vline(img, 19, 11, 28, glass[2])

    # Empty capillary bore just below cap (y = 11..12)
    hline(img, 14, 17, 11, glass[2])
    px(img, 14, 12, glass[5])
    px(img, 15, 12, glass[3])
    px(img, 16, 12, glass[2])
    px(img, 17, 12, glass[1])

    # Thick red column (4px wide: x = 14..17, y = 13..28) with 3/4 meniscus top
    px(img, 14, 13, red[5])
    px(img, 15, 13, red[5])
    px(img, 16, 13, red[4])
    px(img, 17, 13, maple[3])

    vline(img, 14, 14, 28, maple[4])
    vline(img, 14, 14, 16, red[4])
    vline(img, 15, 14, 28, maple[3])
    vline(img, 16, 14, 28, maple[2])
    vline(img, 17, 14, 28, maple[1])

    # Etched graduation tick marks along right side of glass tube
    for ty in (13, 16, 19, 22, 25):
        px(img, 18, ty, glass[0])
        px(img, 19, ty, glass[0])
        px(img, 18, ty + 1, glass[6])

    # 4. Cherry-red bulb (exact width 14px: x = 9..22, matching brass cap width)
    bulb_rows = {
        28: (10, 21),
        29: (9, 22),
        30: (9, 22),
        31: (9, 22),
        32: (9, 22),
        33: (9, 22),
        34: (9, 22),
        35: (10, 21),
        36: (11, 20),
        37: (12, 19),
    }
    for y, (xl, xr) in bulb_rows.items():
        for x in range(xl, xr + 1):
            is_border = (
                x == xl
                or x == xr
                or y == 37
                or (y == 28 and x in (10, 11, 20, 21))
                or (y == 29 and x in (9, 22))
                or (y == 35 and x in (10, 21))
                or (y == 36 and x in (11, 20))
            )
            if is_border:
                px(img, x, y, maple[0])
                continue

            if (x, y) in ((12, 30), (13, 30), (12, 31)):
                px(img, x, y, white[6])
                continue
            if (x, y) in ((14, 30), (13, 31), (11, 31), (12, 32)):
                px(img, x, y, red[5])
                continue
            if (x, y) in ((18, 34), (19, 33), (17, 35)):
                # Curved lower-right glass bounce reflection
                px(img, x, y, maple[3])
                continue

            d = math.hypot((x - 13.5) / 5.4, (y - 31.0) / 4.2)
            if d < 0.45:
                px(img, x, y, red[4])
            elif d < 0.68:
                px(img, x, y, maple[4])
            elif d < 0.95:
                px(img, x, y, maple[3])
            elif d < 1.18:
                px(img, x, y, maple[2])
            else:
                px(img, x, y, maple[1])

    # 5. Brass cap above thick red column (exact width 14px: x = 9..22, y = 2..11)
    # Visible 3/4 elliptical top plane (y = 2..6)
    hline(img, 12, 19, 2, yellow[0])

    hline(img, 10, 11, 3, yellow[0])
    hline(img, 12, 16, 3, yellow[5])
    hline(img, 17, 19, 3, yellow[4])
    hline(img, 20, 21, 3, yellow[0])

    px(img, 9, 4, yellow[0])
    hline(img, 10, 14, 4, yellow[5])
    hline(img, 15, 16, 4, yellow[3])
    hline(img, 17, 19, 4, yellow[4])
    hline(img, 20, 21, 4, yellow[3])
    px(img, 22, 4, yellow[0])

    px(img, 9, 5, yellow[0])
    hline(img, 10, 13, 5, yellow[5])
    hline(img, 14, 18, 5, yellow[4])
    hline(img, 19, 21, 5, yellow[3])
    px(img, 22, 5, yellow[0])

    px(img, 9, 6, yellow[0])
    px(img, 10, 6, yellow[4])
    hline(img, 11, 15, 6, yellow[5])
    hline(img, 16, 18, 6, yellow[4])
    hline(img, 19, 20, 6, yellow[3])
    px(img, 21, 6, yellow[2])
    px(img, 22, 6, yellow[0])

    # Front cylindrical brass band (y = 7..9, exact 14px width x = 9..22)
    for y in (7, 8, 9):
        px(img, 9, y, yellow[0])
        px(img, 10, y, yellow[3])
        px(img, 11, y, yellow[5])
        px(img, 12, y, yellow[5])
        px(img, 13, y, yellow[4])
        px(img, 14, y, yellow[4])
        hline(img, 15, 17, y, yellow[3])
        hline(img, 18, 19, y, yellow[2])
        hline(img, 20, 21, y, yellow[1])
        px(img, 22, y, yellow[0])

    # Curved 3/4 bottom brass collar overlapping top of glass tube
    px(img, 10, 10, yellow[0])
    px(img, 11, 10, yellow[2])
    hline(img, 12, 14, 10, yellow[4])
    hline(img, 15, 17, 10, yellow[2])
    hline(img, 18, 20, 10, yellow[1])
    px(img, 21, 10, yellow[0])
    hline(img, 12, 19, 11, yellow[0])

    return img


def draw_spouted_wax_block() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    yellow = PAL["yellow"]
    green = PAL["green"]
    cedar = PAL["cedar"]
    white = PAL["white"]
    asphalt = PAL["asphalt"]

    # 1. Opaque contact shadow beneath squat wax block
    hline(img, 6, 28, 28, asphalt[0])
    hline(img, 7, 29, 29, asphalt[1])
    px(img, 28, 26, asphalt[1])
    px(img, 28, 27, asphalt[0])
    px(img, 29, 27, asphalt[1])
    px(img, 29, 28, asphalt[1])

    # 2. Squat golden wax block (x = 5..27, y = 11..28)
    # 3/4 Top plane (y = 11..18)
    hline(img, 7, 25, 11, yellow[0])

    px(img, 6, 12, yellow[0])
    hline(img, 7, 17, 12, yellow[5])
    hline(img, 18, 25, 12, yellow[4])
    px(img, 26, 12, yellow[0])

    px(img, 5, 13, yellow[0])
    px(img, 6, 13, yellow[5])
    hline(img, 7, 19, 13, yellow[4])
    hline(img, 20, 26, 13, yellow[3])
    px(img, 27, 13, yellow[0])

    for y in range(14, 18):
        px(img, 5, y, yellow[0])
        px(img, 6, y, yellow[5])
        hline(img, 7, 20, y, yellow[4])
        hline(img, 21, 25, y, yellow[3])
        px(img, 26, y, yellow[2])
        px(img, 27, y, yellow[0])

    # Rounded waxy front bevel ridge (y = 18)
    px(img, 5, 18, yellow[0])
    hline(img, 6, 16, 18, yellow[5])
    hline(img, 17, 23, 18, yellow[4])
    hline(img, 24, 26, 18, yellow[3])
    px(img, 27, 18, yellow[0])

    # Molded wax pouring spout lip on upper-left edge (x = 2..7, y = 13..18)
    hline(img, 3, 5, 13, yellow[0])
    px(img, 2, 14, yellow[0])
    hline(img, 3, 6, 14, yellow[5])
    px(img, 2, 15, yellow[0])
    hline(img, 3, 7, 15, yellow[2])
    px(img, 8, 15, yellow[3])
    px(img, 2, 16, yellow[0])
    hline(img, 3, 5, 16, yellow[5])
    px(img, 6, 16, yellow[4])
    px(img, 2, 17, yellow[0])
    px(img, 3, 17, yellow[2])
    px(img, 4, 17, yellow[1])
    px(img, 5, 17, yellow[0])
    hline(img, 3, 4, 18, yellow[0])

    # Front face of squat golden wax block (y = 19..28)
    for y in range(19, 28):
        px(img, 5, y, yellow[0])
        px(img, 6, y, yellow[4] if y <= 23 else yellow[3])
        hline(img, 7, 14, y, yellow[3])
        hline(img, 15, 21, y, yellow[2] if y >= 24 else yellow[3])
        hline(img, 22, 24, y, yellow[2])
        hline(img, 25, 26, y, yellow[1])
        px(img, 27, y, yellow[0])

    hline(img, 6, 11, 19, yellow[4])
    hline(img, 20, 21, 19, yellow[4])
    vline(img, 8, 19, 23, yellow[4])
    px(img, 8, 24, yellow[5])
    px(img, 8, 25, yellow[2])
    vline(img, 22, 19, 22, yellow[3])
    px(img, 22, 23, yellow[4])
    px(img, 22, 24, yellow[1])

    hline(img, 6, 11, 27, yellow[2])
    hline(img, 12, 26, 27, yellow[1])
    px(img, 5, 27, yellow[0])
    px(img, 27, 27, yellow[0])
    hline(img, 6, 26, 28, yellow[0])

    # 3. Round patch of green glass exposed at the front (centered at x=14.5, y=22)
    # Sculpted golden wax grip rim around the circular window
    hline(img, 13, 16, 18, yellow[2])
    px(img, 12, 19, yellow[1])
    px(img, 17, 19, yellow[2])
    px(img, 11, 20, yellow[1])
    px(img, 18, 20, yellow[2])
    vline(img, 10, 21, 23, yellow[2])
    vline(img, 19, 21, 23, yellow[3])
    px(img, 11, 24, yellow[3])
    px(img, 18, 24, yellow[4])
    px(img, 12, 25, yellow[4])
    px(img, 17, 25, yellow[4])
    hline(img, 13, 16, 26, yellow[4])

    patch_rows = {
        19: (13, 16),
        20: (12, 17),
        21: (11, 18),
        22: (11, 18),
        23: (11, 18),
        24: (12, 17),
        25: (13, 16),
    }
    patch_set = {(x, y) for y, (xl, xr) in patch_rows.items() for x in range(xl, xr + 1)}
    for x, y in patch_set:
        if any((x + dx, y + dy) not in patch_set for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
            px(img, x, y, green[0])
        elif (x, y) == (13, 20):
            px(img, x, y, white[6])
        elif (x, y) in ((14, 20), (12, 21), (13, 21)):
            px(img, x, y, green[5])
        elif (x, y) in ((15, 20), (14, 21), (12, 22), (13, 22), (14, 22), (12, 23), (16, 23)):
            px(img, x, y, green[4])
        elif (x, y) in ((16, 20), (15, 21), (16, 21), (15, 22), (13, 23), (14, 23), (13, 24), (15, 24)):
            px(img, x, y, green[3])
        elif (x, y) in ((16, 22), (15, 23)):
            px(img, x, y, green[2])
        else:
            px(img, x, y, green[1])

    # 4. Raised golden wax collar on top plane gripping the tilted flask neck
    px(img, 14, 13, yellow[5])
    px(img, 14, 14, yellow[5])
    vline(img, 15, 12, 15, yellow[5])
    px(img, 16, 12, yellow[5])
    hline(img, 16, 19, 15, yellow[3])
    hline(img, 17, 20, 16, yellow[2])
    px(img, 20, 15, yellow[2])
    px(img, 21, 14, yellow[2])
    px(img, 21, 15, yellow[3])
    px(img, 22, 13, yellow[2])
    px(img, 22, 14, yellow[2])

    # 5. Tilted green glass flask neck + flared lip + cork stopper above the top
    hline(img, 17, 19, 15, green[0])
    neck_rows: dict[int, list[tuple[int, int]]] = {
        14: [(16, 0), (17, 4), (18, 3), (19, 1), (20, 0)],
        13: [(16, 0), (17, 5), (18, 4), (19, 3), (20, 1), (21, 0)],
        12: [(16, 0), (17, 5), (18, 4), (19, 3), (20, 2), (21, 0)],
        11: [(17, 0), (18, 5), (19, 4), (20, 3), (21, 1), (22, 0)],
        10: [(17, 0), (18, 5), (19, 4), (20, 3), (21, 2), (22, 0)],
        9: [(18, 0), (19, 5), (20, 4), (21, 3), (22, 2), (23, 1), (24, 0)],
        8: [(18, 0), (19, 5), (20, 4), (21, 5), (22, 4), (23, 3), (24, 2), (25, 0)],
    }
    for y, row_pixels in neck_rows.items():
        for x, shade in row_pixels:
            px(img, x, y, green[shade])

    # Upper flared green lip shoulders wrapping around inserted cork (y = 6..7)
    px(img, 19, 6, green[0])
    px(img, 20, 6, green[5])

    px(img, 18, 7, green[0])
    px(img, 19, 7, green[5])
    px(img, 20, 7, green[4])
    px(img, 25, 7, green[2])
    px(img, 26, 7, green[0])

    # Tilted cork stopper protruding from the neck (cedar ramp, y = 2..7)
    hline(img, 22, 25, 2, cedar[0])

    px(img, 21, 3, cedar[0])
    hline(img, 22, 24, 3, cedar[6])
    px(img, 25, 3, cedar[5])
    px(img, 26, 3, cedar[0])

    px(img, 20, 4, cedar[0])
    px(img, 21, 4, cedar[6])
    px(img, 22, 4, cedar[5])
    px(img, 23, 4, cedar[3])
    px(img, 24, 4, cedar[5])
    px(img, 25, 4, cedar[3])
    px(img, 26, 4, cedar[2])
    px(img, 27, 4, cedar[0])

    px(img, 20, 5, cedar[0])
    px(img, 21, 5, cedar[5])
    px(img, 22, 5, cedar[4])
    px(img, 23, 5, cedar[4])
    px(img, 24, 5, cedar[3])
    px(img, 25, 5, cedar[2])
    px(img, 26, 5, cedar[1])
    px(img, 27, 5, cedar[0])

    px(img, 21, 6, cedar[0])
    px(img, 22, 6, cedar[4])
    px(img, 23, 6, cedar[3])
    px(img, 24, 6, cedar[2])
    px(img, 25, 6, cedar[1])
    px(img, 26, 6, cedar[0])

    px(img, 21, 7, cedar[0])
    px(img, 22, 7, cedar[3])
    px(img, 23, 7, cedar[2])
    px(img, 24, 7, cedar[0])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-padded-flask-sled", (48, 32), draw_padded_flask_sled()),
        ("fa-copper-bath-thermometer", (32, 48), draw_copper_bath_thermometer()),
        ("fa-spouted-wax-block", (32, 32), draw_spouted_wax_block()),
    ]

    for sprite_id, expected_size, img in sprites:
        verify_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()