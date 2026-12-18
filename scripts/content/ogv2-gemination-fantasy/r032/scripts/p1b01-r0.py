import math
import os
from pathlib import Path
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
VALID_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def is_border_4(mask: set[tuple[int, int]], x: int, y: int) -> bool:
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if (x + dx, y + dy) not in mask:
            return True
    return False


def draw_pack_drum() -> Image.Image:
    """32x32 squat birchwood packing barrel on end with fitted red cap and two bowed front leather straps."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    cream = PAL["cream"]
    cedar = PAL["cedar"]
    red = PAL["red"]
    wood = PAL["wood"]
    steel = PAL["steel"]
    yellow = PAL["yellow"]

    # 1. Soft opaque contact shadow at base
    for y in range(25, 31):
        for x in range(4, 29):
            d = ((x - 16.0) / 11.4) ** 2 + ((y - 27.2) / 3.4) ** 2
            if d <= 0.72:
                put(img, x, y, ink[0])
            elif d <= 1.0:
                put(img, x, y, ink[1])

    # 2. Squat birchwood barrel body mask (bulging sides, curved 3/4 bottom)
    barrel_mask: set[tuple[int, int]] = set()
    for y in range(10, 25):
        hw = 10.6 + 1.0 * math.sin(math.pi * (y - 10) / 15.0)
        x0 = int(math.floor(15.5 - hw + 0.5))
        x1 = int(math.ceil(15.5 + hw - 0.5))
        for x in range(x0, x1 + 1):
            barrel_mask.add((x, y))

    for x in range(5, 27):
        dx = abs(x - 15.5) / 11.0
        if dx < 1.0:
            y_bot = int(round(24.0 + 4.0 * math.sqrt(1.0 - dx * dx)))
            for y in range(24, y_bot + 1):
                barrel_mask.add((x, y))

    # Coopered wooden hoop vertical positions by column
    def hoop_rows(x: int) -> set[int]:
        dx = min(1.0, abs(x - 15.5) / 11.4)
        curve = 3.2 * math.sqrt(max(0.0, 1.0 - dx * dx))
        y_hi = int(round(13.2 + curve))
        y_lo = int(round(19.8 + curve))
        return {y_hi, y_hi + 1, y_lo, y_lo + 1}

    # Birchwood lenticel bark dashes
    lenticels = {
        (6, 19), (7, 19),
        (12, 18), (13, 18), (14, 18),
        (15, 21), (16, 21),
        (12, 25), (13, 25),
        (17, 15), (18, 15),
        (17, 20), (18, 20),
        (23, 18), (24, 18),
    }

    for (x, y) in sorted(barrel_mask):
        in_hoop = y in hoop_rows(x)
        if is_border_4(barrel_mask, x, y):
            put(img, x, y, cedar[0] if in_hoop else cream[0])
            continue

        if in_hoop:
            if x <= 7:
                c = cedar[3]
            elif x <= 13:
                c = cedar[5] if (y - 1) not in hoop_rows(x) else cedar[4]
            elif x <= 18:
                c = cedar[4] if (y - 1) not in hoop_rows(x) else cedar[3]
            elif x <= 22:
                c = cedar[2]
            else:
                c = cedar[1]
            put(img, x, y, c)
        else:
            # Cylindrical top-left birchwood shading
            if x <= 6:
                idx = 3
            elif x <= 8:
                idx = 4
            elif x <= 12:
                idx = 6 if (16 <= y <= 20 and 9 <= x <= 11) else 5
            elif x <= 16:
                idx = 4
            elif x <= 20:
                idx = 3
            elif x <= 23:
                idx = 2
            else:
                idx = 1

            # Subtle vertical stave grooves and bottom rounding shade
            if x in (8, 14, 20):
                idx = max(1, idx - 1)
            if (x, y + 1) not in barrel_mask:
                idx = max(1, idx - 1)
            if (x, y) in lenticels:
                idx = max(1, idx - 2)

            put(img, x, y, cream[idx])

    # 3. Fitted red cap (clear 3/4 oval top plane + 3px overlapping fitted collar)
    cap_top_mask: set[tuple[int, int]] = set()
    for y in range(2, 13):
        for x in range(4, 28):
            if ((x - 15.5) / 11.1) ** 2 + ((y - 6.5) / 4.4) ** 2 <= 1.0:
                cap_top_mask.add((x, y))

    cap_all_mask: set[tuple[int, int]] = set(cap_top_mask)
    for (x, y) in cap_top_mask:
        for dy in range(1, 4):
            cap_all_mask.add((x, y + dy))

    # Cast overhang shadow directly beneath the fitted cap onto the barrel
    for (x, y) in cap_all_mask:
        below = (x, y + 1)
        if below not in cap_all_mask and below in barrel_mask and not is_border_4(barrel_mask, x, y + 1):
            in_hoop = (y + 1) in hoop_rows(x)
            put(img, x, y + 1, cedar[1] if in_hoop else cream[1])

    for (x, y) in sorted(cap_all_mask):
        if is_border_4(cap_all_mask, x, y):
            put(img, x, y, red[0])
            continue

        if (x, y) in cap_top_mask:
            d_in = ((x - 15.5) / 8.2) ** 2 + ((y - 6.4) / 2.8) ** 2
            if d_in > 1.0:
                # Raised molded cap lip
                if x <= 13:
                    col = red[5]
                elif x <= 19:
                    col = red[4]
                else:
                    col = red[3]
            else:
                # Flat/slightly domed inner top plane
                if d_in > 0.70 and ((x - 15.5) * 0.4 + (y - 6.4)) < -0.4:
                    col = red[2]
                else:
                    light_val = (x - 6) + (y - 2) * 1.3
                    if light_val < 9.5:
                        col = red[4]
                    elif light_val < 16.5:
                        col = red[3]
                    else:
                        col = red[2]
            put(img, x, y, col)
        else:
            # Vertical skirt of fitted red cap
            if x <= 7:
                col = red[2]
            elif x <= 12:
                col = red[4]
            elif x <= 17:
                col = red[3]
            elif x <= 21:
                col = red[2]
            else:
                col = red[1]
            put(img, x, y, col)

    # 4. Cast shadows on the barrel behind/beside the two bowing front leather straps
    for y in range(15, 26):
        for sx in (10, 11, 24, 25):
            if (sx, y) in barrel_mask and (sx, y) not in cap_all_mask and not is_border_4(barrel_mask, sx, y):
                if (sx in (10, 11) and 16 <= y <= 25) or (sx in (24, 25) and 17 <= y <= 25):
                    in_hoop = y in hoop_rows(sx)
                    put(img, sx, y, cedar[1] if in_hoop else cream[1])

    # 5. Two thick leather shoulder straps bowing out along the front
    def draw_bowed_strap(is_left: bool) -> None:
        strap_core: set[tuple[int, int]] = set()
        strap_all: set[tuple[int, int]] = set()
        row_x0: dict[int, int] = {}

        for y in range(13, 27):
            t = max(0.0, min(1.0, (y - 13.5) / 13.0))
            bow = 2.9 * math.sin(math.pi * t)
            cx = (11.0 - bow) if is_left else (20.0 + bow)
            x0 = int(round(cx)) - 1
            row_x0[y] = x0
            for dx in range(3):
                px = x0 + dx
                if (px, y) not in cap_all_mask:
                    strap_core.add((px, y))
                    strap_all.add((px, y))
            for ox in (x0 - 1, x0 + 3):
                if (ox, y) not in cap_all_mask:
                    strap_all.add((ox, y))

        # Bottom anchor outline cap
        y_end = 27
        x0_end = row_x0[26]
        for dx in range(3):
            strap_all.add((x0_end + dx, y_end))

        for (x, y) in strap_all:
            if (x, y) not in strap_core:
                put(img, x, y, wood[0])

        for (x, y) in strap_core:
            dx = x - row_x0[y]
            if y <= 15:
                base = 4 if is_left else 3
            elif y <= 20:
                base = 6 if is_left else 5
            elif y <= 23:
                base = 4 if is_left else 3
            else:
                base = 2 if is_left else 1

            shade = max(1, min(6, base - (1 if dx == 2 else 0)))
            put(img, x, y, wood[shade])

        # Metal anchor rivets and brass adjustment buckle
        rx_top = row_x0[15] + 1
        if (rx_top, 15) in strap_core:
            put(img, rx_top, 15, steel[5] if is_left else steel[4])
        rx_bot = row_x0[25] + 1
        if (rx_bot, 25) in strap_core:
            put(img, rx_bot, 25, steel[4] if is_left else steel[3])

        bx = row_x0[22]
        for dx, col in ((0, yellow[4]), (1, yellow[2]), (2, yellow[3])):
            if (bx + dx, 22) in strap_core:
                put(img, bx + dx, 22, col)

    draw_bowed_strap(True)
    draw_bowed_strap(False)

    return img


def draw_maple_sugar_block() -> Image.Image:
    """16x16 loaf-sized amber block of maple sugar with domed top and broken pale crumbly front corner."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    K = PAL["ink"]
    O = PAL["orange"]
    C = PAL["cream"]

    grid = [
        "................",
        "....OOOOOOOO....",
        "..OO45554443OO..",
        ".O455555444332O.",
        ".O445554443332O.",
        ".O444444431ba2O.",
        ".O34444321cacdX.",
        ".O3332221bdcaeX.",
        ".O332221cacaedX.",
        ".O322221abdafX..",
        ".O222211bdadX...",
        ".O111111daefX...",
        "..OOOOOOXefX0...",
        "..1000000XX01...",
        "....100001......",
        "................",
    ]

    cmap = {
        "0": K[0],
        "1": K[1],  # overridden below per region where needed
        "O": O[0],
        "2": O[2],
        "3": O[3],
        "4": O[4],
        "5": O[5],
        "X": C[0],
        "f": C[1],
        "e": C[2],
        "d": C[3],
        "a": C[4],
        "b": C[5],
        "c": C[6],
    }

    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            if ch == "1":
                # Rows <= 11 use orange[1] deep amber shade; rows >= 13 use ink[1] soft shadow edge
                put(img, x, y, O[1] if y <= 11 else K[1])
            else:
                put(img, x, y, cmap[ch])

    return img


def draw_straw_food_safe() -> Image.Image:
    """32x32 oval green provision box with two thick straw wing-lids and three brown bread rolls."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    green = PAL["green"]
    straw = PAL["straw"]
    bread = PAL["floorwood"]

    # 1. Soft opaque contact shadow
    for y in range(25, 31):
        for x in range(6, 27):
            d = ((x - 16.0) / 9.8) ** 2 + ((y - 27.4) / 3.0) ** 2
            if d <= 0.72:
                put(img, x, y, ink[0])
            elif d <= 1.0:
                put(img, x, y, ink[1])

    # 2. Oval green provision box body & dark open interior
    box_mask: set[tuple[int, int]] = set()
    top_opening: set[tuple[int, int]] = set()

    for y in range(8, 18):
        for x in range(6, 26):
            d_out = ((x - 15.5) / 9.4) ** 2 + ((y - 12.6) / 4.3) ** 2
            if d_out <= 1.0:
                box_mask.add((x, y))
            d_in = ((x - 15.5) / 8.2) ** 2 + ((y - 12.4) / 3.3) ** 2
            if d_in <= 1.0:
                top_opening.add((x, y))

    for y in range(13, 25):
        t = (y - 13.0) / 11.0
        hw = 9.4 - 0.6 * t
        x0 = int(math.floor(15.5 - hw + 0.5))
        x1 = int(math.ceil(15.5 + hw - 0.5))
        for x in range(x0, x1 + 1):
            box_mask.add((x, y))

    y_bot_by_x: dict[int, int] = {}
    for x in range(7, 25):
        dx = abs(x - 15.5) / 8.9
        if dx < 1.0:
            yb = int(round(24.0 + 4.1 * math.sqrt(1.0 - dx * dx)))
            y_bot_by_x[x] = yb
            for y in range(24, yb + 1):
                box_mask.add((x, y))

    def front_rim_y(x: int) -> int:
        dx = min(1.0, abs(x - 15.5) / 9.2)
        return int(round(12.6 + 4.1 * math.sqrt(max(0.0, 1.0 - dx * dx))))

    def shade_green_wall(x: int, y: int) -> tuple[int, int, int, int]:
        yr = front_rim_y(x)
        yb = y_bot_by_x.get(x, 25)
        if x <= 7:
            idx = 2
        elif x <= 11:
            idx = 4
        elif x <= 16:
            idx = 3
        elif x <= 20:
            idx = 2
        else:
            idx = 1

        # Fitted top band, under-band shadow crease, bottom band, and shaker lap seam
        if yr <= y <= yr + 1:
            idx = min(5, idx + (1 if y == yr and 8 <= x <= 14 else 0))
        elif y == yr + 2:
            idx = max(1, idx - 1)
        elif yb - 2 <= y <= yb - 1:
            if y == yb - 2 and 9 <= x <= 15:
                idx = min(5, idx + 1)
        elif x == 14 and y > yr + 2:
            if y in (20, 24):
                idx = 5
            else:
                idx = max(1, idx - 1)

        return green[idx]

    for (x, y) in sorted(box_mask):
        if is_border_4(box_mask, x, y):
            put(img, x, y, green[0])
        elif (x, y) in top_opening:
            put(img, x, y, green[0] if x < 18 else green[1])
        else:
            put(img, x, y, shade_green_wall(x, y))

    # 3. Three plump brown bread rolls nestled inside the open oval top
    def draw_bread_roll(cx: float, cy: float, rx: float, ry: float, slash_pts: list[tuple[int, int]]) -> None:
        rmask: set[tuple[int, int]] = set()
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    rmask.add((x, y))

        for (x, y) in sorted(rmask):
            if is_border_4(rmask, x, y):
                put(img, x, y, bread[0])
                continue

            nx = (x - cx) / rx
            ny = (y - cy) / ry
            val = nx * 0.65 + ny * 0.85
            if val < -0.25:
                col = bread[4]
            elif val < 0.25:
                col = bread[3]
            elif val < 0.62:
                col = bread[2]
            else:
                col = bread[1]
            put(img, x, y, col)

        for sx, sy in slash_pts:
            if (sx, sy) in rmask and not is_border_4(rmask, sx, sy):
                put(img, sx, sy, bread[5])

    # Back-center roll first, then front-left and front-right rolls
    draw_bread_roll(15.5, 9.5, 3.8, 2.7, [(14, 8), (15, 8), (16, 9)])
    draw_bread_roll(11.8, 12.3, 3.6, 2.7, [(10, 11), (11, 11), (12, 12)])
    draw_bread_roll(19.2, 12.3, 3.6, 2.7, [(18, 11), (19, 11), (20, 12)])

    # 4. Redraw front lip of the oval green box so the bread rolls sit snugly inside
    for x in range(7, 25):
        y_inner_lip = front_rim_y(x) - 1
        for y in range(y_inner_lip, 29):
            if (x, y) not in box_mask:
                continue
            if y == y_inner_lip or is_border_4(box_mask, x, y):
                put(img, x, y, green[0])
            else:
                put(img, x, y, shade_green_wall(x, y))

    # 5. Two thick braided-straw lids folded back like wings on left and right
    left_wing_spans = {
        4: (3, 5),
        5: (2, 7),
        6: (1, 8),
        7: (1, 9),
        8: (1, 9),
        9: (1, 9),
        10: (1, 8),
        11: (2, 8),
        12: (2, 8),
        13: (3, 8),
        14: (4, 8),
        15: (5, 8),
    }

    def draw_straw_wing(is_left: bool) -> None:
        wmask: set[tuple[int, int]] = set()
        spans: dict[int, tuple[int, int]] = {}
        for y, (xs, xe) in left_wing_spans.items():
            if is_left:
                a, b = xs, xe
            else:
                a, b = 31 - xe, 31 - xs
            spans[y] = (a, b)
            for x in range(a, b + 1):
                wmask.add((x, y))

        for (x, y) in sorted(wmask):
            if is_border_4(wmask, x, y):
                put(img, x, y, straw[0])
                continue

            a, b = spans[y]
            dist_outer = (x - a) if is_left else (b - x)

            # Thick 2px braided outer/lower straw rim + highlight ridge + woven upper plane
            if dist_outer <= 2 or y >= 13:
                twist = (x + y) % 2
                if is_left:
                    col = straw[2] if twist == 0 else straw[1]
                else:
                    col = straw[1] if twist == 0 else straw[2]
            elif dist_outer == 3 or y == 12:
                col = straw[5] if is_left else straw[4]
            else:
                weave = ((x if is_left else (31 - x)) + y * 2) % 3
                if is_left:
                    col = straw[5] if weave == 0 else (straw[4] if weave == 1 else straw[3])
                else:
                    col = straw[4] if weave == 0 else (straw[3] if weave == 1 else straw[2])
            put(img, x, y, col)

        # Straw hinge loops binding wing-lids to the oval box rim
        hx = 8 if is_left else 23
        for hy in (10, 13):
            put(img, hx, hy, straw[4] if is_left else straw[3])

    draw_straw_wing(True)
    draw_straw_wing(False)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-camp-pack-drum", (32, 32), draw_pack_drum()),
        ("fa-camp-maple-sugar-block", (16, 16), draw_maple_sugar_block()),
        ("fa-camp-straw-food-safe", (32, 32), draw_straw_food_safe()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()