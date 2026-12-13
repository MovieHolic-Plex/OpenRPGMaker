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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        put(img, x, y, color)


def rect_fill(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_spoked_wheel(img: Image.Image, cx: int, cy: int, is_back: bool) -> None:
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]

    for dy in range(-6, 7):
        for dx in range(-6, 7):
            adx, ady = abs(dx), abs(dy)
            if (
                (ady == 6 and adx > 2)
                or (ady == 5 and adx > 4)
                or (ady in (3, 4) and adx > 5)
                or (ady <= 2 and adx > 6)
            ):
                continue

            is_outline = (
                (ady == 6 and adx <= 2)
                or (ady == 5 and adx in (3, 4))
                or (ady in (3, 4) and adx == 5)
                or (ady <= 2 and adx == 6)
            )
            is_rim = (
                (ady == 5 and adx <= 2)
                or (ady == 4 and adx in (3, 4))
                or (ady == 3 and adx == 4)
                or (ady <= 2 and adx == 5)
            )
            is_hub = (adx + ady) <= 1
            is_spoke = (not is_outline) and (not is_rim) and (not is_hub) and (
                dx == 0 or dy == 0 or adx == ady
            )

            px_x, px_y = cx + dx, cy + dy
            s = dx + dy

            if is_outline:
                put(img, px_x, px_y, wood[0])
            elif is_rim:
                if is_back:
                    if s <= -2:
                        c = wood[4]
                    elif s <= 2:
                        c = wood[3]
                    else:
                        c = wood[2]
                else:
                    if s <= -4:
                        c = cedar[5]
                    elif s <= -1:
                        c = cedar[4]
                    elif s <= 2:
                        c = wood[5]
                    elif s <= 4:
                        c = wood[4]
                    else:
                        c = wood[2]
                put(img, px_x, px_y, c)
            elif is_spoke:
                if is_back:
                    c = wood[3] if s <= -1 else wood[2]
                else:
                    if s <= -1:
                        c = cedar[3]
                    elif s <= 1:
                        c = wood[4]
                    else:
                        c = wood[2]
                put(img, px_x, px_y, c)
            elif is_hub:
                if dx == 0 and dy == 0:
                    c = steel[3] if is_back else steel[5]
                elif dx <= 0 and dy <= 0:
                    c = steel[2] if is_back else steel[3]
                else:
                    c = steel[1]
                put(img, px_x, px_y, c)


def make_bluebell_handcart() -> Image.Image:
    """32x32 px: tiny wooden handcart with two wheels & long handles carrying one big blue bluebell flower."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    blue = PAL["blue"]
    navy = PAL["navy"]
    yellow = PAL["yellow"]
    foliage = PAL["foliage"]
    asphalt = PAL["asphalt"]

    # 1. Opaque ground contact shadow
    hline(img, 8, 13, 27, asphalt[1])
    hline(img, 9, 11, 27, asphalt[0])
    hline(img, 9, 14, 28, asphalt[1])
    hline(img, 13, 23, 28, asphalt[1])
    hline(img, 15, 21, 28, asphalt[0])
    hline(img, 14, 22, 29, asphalt[1])
    hline(img, 16, 20, 29, asphalt[0])
    hline(img, 16, 20, 30, asphalt[1])

    # 2. Back wooden spoked wheel (clearly peeking above & behind back rail)
    draw_spoked_wheel(img, cx=17, cy=10, is_back=True)

    # 3. Far wooden support leg & far long handle
    vline(img, 7, 13, 17, wood[0])
    vline(img, 8, 13, 16, wood[2])
    put(img, 8, 17, wood[0])

    put(img, 1, 11, wood[0])
    hline(img, 2, 9, 10, wood[0])
    hline(img, 2, 5, 11, wood[5])
    hline(img, 6, 9, 11, wood[4])
    hline(img, 2, 9, 12, wood[0])

    # 4. Cart wooden tray: back rail, interior bed floor, left/right side rims
    hline(img, 9, 29, 10, wood[0])
    hline(img, 10, 18, 11, cedar[4])
    hline(img, 19, 28, 11, wood[5])
    hline(img, 10, 28, 12, wood[2])
    hline(img, 10, 28, 13, wood[1])
    rect_fill(img, 10, 14, 28, 18, wood[2])
    hline(img, 11, 27, 16, wood[1])

    # Left and right 3/4 tray side walls
    vline(img, 9, 10, 23, wood[0])
    vline(img, 10, 11, 18, cedar[4])
    vline(img, 28, 11, 18, wood[4])
    vline(img, 29, 10, 23, wood[0])

    # 5. One big blue bluebell flower lying inside the cart bed
    # 5a. Bluebell corolla (plump bell dome + flared scalloped petal mouth + golden stamens)
    hline(img, 24, 26, 7, blue[0])

    put(img, 23, 8, blue[0])
    put(img, 24, 8, blue[5])
    hline(img, 25, 26, 8, blue[4])
    hline(img, 27, 28, 8, blue[0])

    hline(img, 17, 22, 9, blue[0])
    hline(img, 23, 25, 9, blue[4])
    put(img, 26, 9, blue[5])
    hline(img, 27, 28, 9, blue[1])
    put(img, 29, 9, blue[0])

    hline(img, 15, 16, 10, blue[0])
    put(img, 17, 10, blue[4])
    hline(img, 18, 22, 10, blue[5])
    hline(img, 23, 25, 10, blue[4])
    put(img, 26, 10, blue[5])
    hline(img, 27, 28, 10, navy[1])
    put(img, 29, 10, blue[2])
    put(img, 30, 10, blue[0])

    put(img, 14, 11, blue[0])
    hline(img, 15, 23, 11, blue[4])
    hline(img, 24, 25, 11, blue[5])
    put(img, 26, 11, blue[1])
    hline(img, 27, 28, 11, navy[0])
    put(img, 29, 11, blue[3])
    put(img, 30, 11, blue[0])

    put(img, 14, 12, blue[0])
    hline(img, 15, 22, 12, blue[3])
    hline(img, 23, 25, 12, blue[4])
    put(img, 26, 12, yellow[3])
    put(img, 27, 12, yellow[5])
    put(img, 28, 12, yellow[4])
    put(img, 29, 12, navy[0])
    put(img, 30, 12, blue[0])

    put(img, 14, 13, blue[0])
    put(img, 15, 13, blue[3])
    hline(img, 16, 22, 13, blue[2])
    put(img, 23, 13, blue[1])
    put(img, 24, 13, blue[3])
    put(img, 25, 13, blue[0])
    hline(img, 26, 28, 13, navy[0])
    put(img, 29, 13, blue[2])
    put(img, 30, 13, blue[0])

    put(img, 14, 14, blue[0])
    hline(img, 15, 22, 14, blue[3])
    hline(img, 23, 25, 14, blue[4])
    put(img, 26, 14, yellow[3])
    put(img, 27, 14, yellow[4])
    put(img, 28, 14, yellow[5])
    put(img, 29, 14, navy[0])
    put(img, 30, 14, blue[0])

    put(img, 14, 15, blue[0])
    hline(img, 15, 21, 15, blue[2])
    hline(img, 22, 25, 15, blue[3])
    put(img, 26, 15, blue[1])
    hline(img, 27, 28, 15, navy[0])
    put(img, 29, 15, blue[2])
    put(img, 30, 15, blue[0])

    put(img, 15, 16, blue[0])
    hline(img, 16, 22, 16, blue[2])
    hline(img, 23, 25, 16, blue[3])
    put(img, 26, 16, blue[4])
    put(img, 27, 16, navy[1])
    put(img, 28, 16, blue[1])
    put(img, 29, 16, blue[0])

    put(img, 16, 17, blue[0])
    hline(img, 17, 23, 17, blue[1])
    hline(img, 24, 26, 17, blue[3])
    put(img, 27, 17, blue[1])
    put(img, 28, 17, blue[0])

    # 5b. Green calyx sepals cupping the bell base
    hline(img, 13, 15, 10, foliage[0])

    put(img, 12, 11, foliage[0])
    hline(img, 13, 14, 11, foliage[5])
    hline(img, 15, 16, 11, foliage[4])
    put(img, 17, 11, foliage[0])

    put(img, 11, 12, foliage[0])
    hline(img, 12, 14, 12, foliage[5])
    put(img, 15, 12, foliage[3])
    put(img, 16, 12, foliage[0])

    hline(img, 11, 16, 13, foliage[4])
    put(img, 17, 13, foliage[0])

    hline(img, 11, 15, 14, foliage[3])
    put(img, 16, 14, foliage[0])

    put(img, 11, 15, foliage[0])
    hline(img, 12, 14, 15, foliage[2])
    put(img, 15, 15, foliage[3])
    put(img, 16, 15, foliage[0])

    put(img, 12, 16, foliage[0])
    hline(img, 13, 15, 16, foliage[1])
    put(img, 16, 16, foliage[0])

    hline(img, 13, 15, 17, foliage[0])

    # 5c. Bent green flower stalk resting forward over the front-left cart rim
    hline(img, 8, 10, 12, foliage[0])
    hline(img, 6, 7, 13, foliage[0])
    hline(img, 8, 10, 13, foliage[5])
    put(img, 5, 14, foliage[0])
    hline(img, 6, 7, 14, foliage[4])
    hline(img, 8, 10, 14, foliage[3])
    put(img, 5, 15, foliage[0])
    hline(img, 6, 7, 15, foliage[2])
    hline(img, 8, 10, 15, foliage[0])
    hline(img, 5, 7, 16, foliage[0])

    # 6. Front wooden wall of cart, front prop leg, near long handle
    hline(img, 9, 29, 18, wood[0])
    hline(img, 10, 15, 19, cedar[5])
    hline(img, 16, 22, 19, cedar[4])
    hline(img, 23, 28, 19, wood[5])
    hline(img, 10, 14, 20, wood[5])
    hline(img, 15, 27, 20, wood[4])
    put(img, 28, 20, wood[3])
    put(img, 10, 21, wood[3])
    hline(img, 11, 27, 21, wood[1])
    put(img, 28, 21, wood[3])
    hline(img, 10, 15, 22, wood[3])
    hline(img, 16, 28, 22, wood[2])
    hline(img, 9, 29, 23, wood[0])
    vline(img, 9, 18, 23, wood[0])
    vline(img, 29, 18, 23, wood[0])

    # Overhanging scalloped lower-front bluebell petal tip resting on top of the front rail
    hline(img, 24, 26, 17, blue[3])
    put(img, 27, 17, blue[0])
    put(img, 23, 18, blue[0])
    put(img, 24, 18, blue[4])
    hline(img, 25, 26, 18, blue[3])
    put(img, 27, 18, blue[0])
    hline(img, 24, 26, 19, blue[0])

    # Front wooden support leg
    vline(img, 9, 23, 27, wood[0])
    vline(img, 10, 24, 26, wood[4])
    put(img, 10, 27, wood[0])
    vline(img, 11, 24, 27, wood[0])

    # Near long wooden handle extending left
    put(img, 1, 19, wood[0])
    hline(img, 2, 9, 18, wood[0])
    hline(img, 2, 4, 19, cedar[5])
    hline(img, 5, 7, 19, cedar[4])
    hline(img, 8, 10, 19, wood[5])
    hline(img, 2, 9, 20, wood[0])

    # 7. Front wooden spoked wheel
    draw_spoked_wheel(img, cx=18, cy=22, is_back=False)

    return img


def make_lady_slipper_sofa() -> Image.Image:
    """48x32 px: two-seat sofa shaped like a pink lady's slipper orchid flower on two broad green leaves."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    pink = PAL["pink"]
    foliage = PAL["foliage"]
    asphalt = PAL["asphalt"]

    # 1. Opaque ground contact shadow
    hline(img, 6, 41, 27, asphalt[1])
    hline(img, 4, 43, 28, asphalt[1])
    hline(img, 11, 36, 28, asphalt[0])
    hline(img, 7, 40, 29, asphalt[1])
    hline(img, 13, 34, 29, asphalt[0])
    hline(img, 14, 33, 30, asphalt[1])

    # 2. Two broad green orchid leaves forming the base
    left_leaf_cols = {
        1: (25, 25),
        2: (24, 26),
        3: (23, 26),
        4: (22, 27),
        5: (22, 27),
        6: (21, 28),
        7: (21, 28),
        8: (21, 28),
        9: (21, 29),
        10: (21, 29),
        11: (21, 29),
        12: (21, 29),
        13: (21, 29),
        14: (21, 29),
        15: (21, 29),
        16: (22, 29),
        17: (22, 29),
        18: (22, 29),
        19: (22, 28),
        20: (23, 28),
        21: (23, 28),
        22: (24, 27),
    }

    def draw_leaf(col_bounds: dict[int, tuple[int, int]], is_left: bool) -> None:
        mask = set()
        for x, (y0, y1) in col_bounds.items():
            for y in range(y0, y1 + 1):
                mask.add((x, y))

        for x, y in mask:
            if (
                (x - 1, y) not in mask
                or (x + 1, y) not in mask
                or (x, y - 1) not in mask
                or (x, y + 1) not in mask
            ):
                put(img, x, y, foliage[0])
                continue

            y0, y1 = col_bounds[x]
            rel_y = y - y0
            if is_left:
                if x >= 15 and y <= 26:
                    c = foliage[1]
                elif rel_y == 1 and x <= 14:
                    c = foliage[6] if 7 <= x <= 10 else foliage[5]
                elif rel_y == 3 and 5 <= x <= 13:
                    c = foliage[5]
                elif rel_y == 4 and 4 <= x <= 15:
                    c = foliage[2]
                elif y >= y1 - 1 or x >= 14:
                    c = foliage[2]
                elif rel_y <= 3:
                    c = foliage[4]
                else:
                    c = foliage[3]
            else:
                if x <= 32 and y <= 26:
                    c = foliage[1]
                elif rel_y == 1 and 34 <= x <= 42:
                    c = foliage[5]
                elif rel_y == 3 and 34 <= x <= 42:
                    c = foliage[4]
                elif rel_y == 4 and 32 <= x <= 43:
                    c = foliage[2]
                elif y >= y1 - 1 or x <= 33:
                    c = foliage[1] if y >= y1 - 1 else foliage[2]
                elif rel_y <= 2:
                    c = foliage[4]
                else:
                    c = foliage[3]
            put(img, x, y, c)

    right_leaf_cols = {47 - x: bounds for x, bounds in left_leaf_cols.items()}
    draw_leaf(left_leaf_cols, is_left=True)
    draw_leaf(right_leaf_cols, is_left=False)

    # 3. Two-seat sofa backrest shaped like curved pink orchid dorsal petals
    back_y_top = {}
    for x in range(8, 40):
        mx = min(x, 47 - x)
        if mx == 8:
            back_y_top[x] = 8
        elif mx == 9:
            back_y_top[x] = 6
        elif mx == 10:
            back_y_top[x] = 5
        elif mx == 11:
            back_y_top[x] = 4
        elif mx in (12, 13):
            back_y_top[x] = 3
        elif 14 <= mx <= 20:
            back_y_top[x] = 2
        elif mx in (21, 22):
            back_y_top[x] = 3
        else:
            back_y_top[x] = 4

    back_mask = {(x, y) for x, yt in back_y_top.items() for y in range(yt, 15)}
    for x, y in back_mask:
        yt = back_y_top[x]
        if (x - 1, y) not in back_mask or (x + 1, y) not in back_mask or (x, y - 1) not in back_mask:
            put(img, x, y, pink[0])
            continue

        dy = y - yt
        if dy == 1:
            if 11 <= x <= 21 or 25 <= x <= 31:
                c = pink[5]
            elif x <= 36:
                c = pink[4]
            else:
                c = pink[3]
        elif dy == 2:
            c = pink[4] if x <= 32 else pink[3]
        elif y >= 12:
            c = pink[1]
        elif y >= 10:
            c = pink[1] if x == 23 else pink[2]
        else:
            if x == 23:
                c = pink[2]
            elif x == 24 and 6 <= y <= 9:
                c = pink[4]
            elif x in (14, 18, 28) and 5 <= y <= 9:
                c = pink[4]
            elif x >= 34:
                c = pink[2]
            else:
                c = pink[3]
        put(img, x, y, c)

    # 4. Plain pink two-seat sofa cushion (wide horizontal 3/4 seat deck divided by a center seam)
    # Row 13: rear cushion edge
    hline(img, 10, 37, 13, pink[4])
    put(img, 23, 13, pink[2])
    hline(img, 35, 37, 13, pink[3])

    # Row 14: soft linear upholstery highlight on top-left of each cushion half
    hline(img, 10, 21, 14, pink[5])
    put(img, 22, 14, pink[4])
    put(img, 23, 14, pink[2])
    hline(img, 24, 30, 14, pink[5])
    hline(img, 31, 35, 14, pink[4])
    hline(img, 36, 37, 14, pink[3])

    # Rows 15..17: smooth plain pastel-pink seat plane
    for y in range(15, 18):
        hline(img, 10, 22, y, pink[4])
        if y == 15:
            hline(img, 11, 15, y, pink[5])
        put(img, 23, y, pink[2])
        put(img, 24, y, pink[5] if y <= 16 else pink[4])
        hline(img, 25, 34, y, pink[4])
        hline(img, 35, 37, y, pink[3])

    # Row 18: rounded front cushion top bevel
    hline(img, 10, 22, 18, pink[3])
    hline(img, 12, 18, 18, pink[4])
    put(img, 23, 18, pink[1])
    hline(img, 24, 34, 18, pink[3])
    hline(img, 35, 37, 18, pink[2])

    # Row 19: plump front bolster edge of the plain pink seat cushions
    hline(img, 10, 22, 19, pink[2])
    hline(img, 12, 18, 19, pink[3])
    put(img, 23, 19, pink[1])
    hline(img, 24, 37, 19, pink[2])

    # Rows 20..21: lower front tuck of the cushions into the pouch lip
    hline(img, 10, 37, 20, pink[1])
    hline(img, 14, 21, 20, pink[2])
    hline(img, 25, 32, 20, pink[2])
    put(img, 23, 20, pink[0])
    hline(img, 19, 28, 21, pink[1])
    put(img, 23, 21, pink[0])

    # 5. Wide pouch-shaped seat base (lady's slipper labellum cradling the seat)
    pouch_spans = {
        18: (7, 40),
        19: (7, 40),
        20: (7, 40),
        21: (7, 40),
        22: (7, 40),
        23: (7, 40),
        24: (8, 39),
        25: (9, 38),
        26: (11, 36),
        27: (14, 33),
    }

    def pouch_lip_y(x: int) -> int:
        if x <= 11 or x >= 36:
            return 19
        if x in (12, 13, 34, 35):
            return 20
        if 14 <= x <= 19 or 28 <= x <= 33:
            return 21
        return 22

    pouch_mask = set()
    for y, (x0, x1) in pouch_spans.items():
        for x in range(x0, x1 + 1):
            if y >= pouch_lip_y(x):
                pouch_mask.add((x, y))

    for x, y in pouch_mask:
        ly = pouch_lip_y(x)
        is_left_edge = (x - 1, y) not in pouch_mask and x < 14
        is_right_edge = (x + 1, y) not in pouch_mask and x > 33
        is_bottom_edge = (x, y + 1) not in pouch_mask

        if is_left_edge or is_right_edge or is_bottom_edge:
            put(img, x, y, pink[0])
            continue

        # Rolled upper lip of the wide slipper pouch
        if y == ly:
            if 12 <= x <= 18:
                c = pink[5]
            elif 19 <= x <= 28:
                c = pink[4]
            else:
                c = pink[3]
            put(img, x, y, c)
            continue

        # Bulbous 3D shaded belly of the pouch
        if y >= 26 or (y == 25 and x >= 24) or x >= 35:
            c = pink[1]
        elif y == 25 and x < 24:
            c = pink[2]
        elif x <= 19 and y <= 24:
            if 9 <= x <= 15 and y <= 23:
                c = pink[4]
            else:
                c = pink[3]
        elif 20 <= x <= 29 and y == ly + 1:
            c = pink[3]
        else:
            c = pink[2]

        # Subtle botanical curved ribs along the slipper pouch
        if (x, y) in {(15, 23), (16, 24), (17, 25)}:
            c = pink[2]
        elif (x, y) in {(32, 23), (31, 24), (30, 25)}:
            c = pink[1]

        put(img, x, y, c)

    # Crisp shadow crease immediately above the rolled front lip of the pouch
    for x in range(12, 36):
        ly = pouch_lip_y(x)
        put(img, x, ly - 1, pink[0] if x in (23, 24) else pink[1])

    # 6. Petal-shaped armrests (broad lateral orchid petals scrolling forward on left & right)
    left_arm_spans = {
        8: (7, 10),
        9: (5, 11),
        10: (4, 11),
        11: (3, 11),
        12: (2, 11),
        13: (2, 11),
        14: (2, 11),
        15: (2, 11),
        16: (3, 11),
        17: (4, 11),
        18: (4, 11),
        19: (5, 10),
        20: (6, 9),
    }

    def draw_armrest(spans: dict[int, tuple[int, int]], is_left: bool) -> None:
        mask = {(x, y) for y, (x0, x1) in spans.items() for x in range(x0, x1 + 1)}
        for x, y in mask:
            on_left = (x - 1, y) not in mask
            on_right = (x + 1, y) not in mask
            on_top = (x, y - 1) not in mask
            on_bot = (x, y + 1) not in mask

            is_inner_seam = (is_left and on_right and 10 <= y <= 17) or (
                (not is_left) and on_left and 10 <= y <= 17
            )

            if is_inner_seam:
                put(img, x, y, pink[1])
                continue
            if on_left or on_right or on_top or on_bot:
                put(img, x, y, pink[0])
                continue

            if is_left:
                if y <= 15:
                    if 4 <= x <= 8 and 10 <= y <= 13:
                        c = pink[5]
                    elif x == 10:
                        c = pink[3]
                    else:
                        c = pink[4]
                elif y == 16:
                    c = pink[4] if 5 <= x <= 8 else pink[3]
                elif y == 17:
                    c = pink[3]
                elif y == 18:
                    c = pink[2]
                else:
                    c = pink[1]
            else:
                if y <= 15:
                    if 38 <= x <= 40 and 10 <= y <= 12:
                        c = pink[5]
                    elif x <= 41:
                        c = pink[4]
                    else:
                        c = pink[3]
                elif y == 16:
                    c = pink[3]
                elif y == 17:
                    c = pink[2]
                else:
                    c = pink[1]
            put(img, x, y, c)

    right_arm_spans = {y: (47 - x1, 47 - x0) for y, (x0, x1) in left_arm_spans.items()}
    draw_armrest(left_arm_spans, is_left=True)
    draw_armrest(right_arm_spans, is_left=False)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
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
                        f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite contains no opaque pixels")


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-fairy-bluebell-handcart", (32, 32), make_bluebell_handcart()),
        ("fa-fairy-lady-slipper-sofa", (48, 32), make_lady_slipper_sofa()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()