import math
import os
import random
import sys
from PIL import Image, ImageDraw

PALETTE = {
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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    rgba[:3] for shades in RAMPS.values() for rgba in shades
}
CLEAR = (0, 0, 0, 0)


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return RAMPS[ramp][idx]


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def draw_birch_log(
    img: Image.Image,
    cx_back: float,
    cy_back: float,
    cx_front: float,
    cy_front: float,
    r: float,
    right_shaded: bool = False,
) -> None:
    # Draw receding 3/4 birch bark cylinder from back to front
    steps = 22
    for s in range(steps + 1):
        t = s / steps
        cx = cx_back + (cx_front - cx_back) * t
        cy = cy_back + (cy_front - cy_back) * t
        x_min = int(math.floor(cx - r - 1))
        x_max = int(math.ceil(cx + r + 1))
        y_min = int(math.floor(cy - r - 1))
        y_max = int(math.ceil(cy + r + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / r
                dy = (y - cy) / r
                dist = math.hypot(dx, dy)
                if dist <= 1.0:
                    if dist >= 0.80 or (s == 0 and dist >= 0.72):
                        outline_col = C("stone", 0) if (dx + dy > 0.45) else C("white", 0)
                        px(img, x, y, outline_col)
                    else:
                        light = dx * 0.75 + dy * 0.55 + (0.18 if right_shaded else 0.0)
                        if light < -0.35:
                            col = C("white", 6)
                        elif light < 0.05:
                            col = C("white", 5)
                        elif light < 0.35:
                            col = C("white", 4)
                        elif light < 0.62:
                            col = C("white", 3)
                        else:
                            col = C("white", 2)
                        px(img, x, y, col)

    # Draw characteristic dark horizontal birch-bark lenticels on the visible top plane
    for lx_off, ly_off in [(-1.8, -1.6), (0.8, -0.5), (-1.2, 0.9), (1.3, -2.1)]:
        t_mark = 0.25 + (ly_off + 2.2) * 0.16
        t_mark = max(0.15, min(0.75, t_mark))
        mx = int(round(cx_back + (cx_front - cx_back) * t_mark + lx_off))
        my = int(round(cy_back + (cy_front - cy_back) * t_mark - r * 0.55 + ly_off * 0.4))
        for ox, col in [(0, C("stone", 0)), (1, C("stone", 0)), (2, C("white", 1))]:
            tx = mx + ox
            dx = (tx - (cx_back + (cx_front - cx_back) * t_mark)) / r
            if abs(dx) < 0.72:
                px(img, tx, my, col)

    # Draw pale round cut wood end facing forward
    x_min = int(math.floor(cx_front - r - 1))
    x_max = int(math.ceil(cx_front + r + 1))
    y_min = int(math.floor(cy_front - r - 1))
    y_max = int(math.ceil(cy_front + r + 1))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = x - cx_front
            dy = y - cy_front
            dist = math.hypot(dx, dy)
            if dist <= r:
                if dist >= r - 0.95:
                    # Cut end outline: papery bark cuff hint on upper-left, dark wood/cream rim around
                    if dy < -r * 0.45 and dx < 0:
                        px(img, x, y, C("cream", 0))
                    else:
                        px(img, x, y, C("cedar", 0))
                else:
                    nd = dist / max(0.1, r - 0.95)
                    light = (dx / r) * 0.65 + (dy / r) * 0.65 + (0.12 if right_shaded else 0.0)
                    if nd < 0.24:
                        # Central heartwood pith
                        col = C("cedar", 3)
                    else:
                        if light < -0.35:
                            idx = 6
                        elif light < 0.05:
                            idx = 5
                        elif light < 0.42:
                            idx = 4
                        else:
                            idx = 3
                        # Subtle concentric growth ring
                        if 0.50 <= nd <= 0.68 and ((x + y) % 2 == 0):
                            idx = max(2, idx - 2)
                        col = C("cream", idx)
                    px(img, x, y, col)


def draw_felt_log_carrier() -> Image.Image:
    img = Image.new("RGBA", (32, 32), CLEAR)
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque ground contact shadow
    hline(img, 8, 23, 28, C("asphalt", 1))
    hline(img, 6, 25, 29, C("asphalt", 1))
    hline(img, 8, 23, 29, C("asphalt", 0))
    hline(img, 9, 22, 30, C("asphalt", 1))

    # 2. Left & right stiff red felt wings standing open above the logs
    def build_wing(is_left: bool) -> None:
        for y in range(2, 16):
            if y == 2:
                x0, x1 = (5, 10) if is_left else (21, 26)
            elif y == 3:
                x0, x1 = (3, 12) if is_left else (19, 28)
            elif y == 4:
                x0, x1 = (2, 12) if is_left else (19, 29)
            else:
                x0, x1 = (2, 12) if is_left else (19, 29)

            for x in range(x0, x1 + 1):
                if y == 2 or x == x0 or x == x1:
                    px(img, x, y, C("red", 0))
                elif y == 3:
                    col = C("red", 5) if (is_left and x <= 9) else C("red", 4)
                    if not is_left and x >= 26:
                        col = C("red", 3)
                    px(img, x, y, col)
                else:
                    if is_left:
                        if x == x0 + 1 and y <= 11:
                            col = C("red", 5) if y <= 7 else C("red", 4)
                        elif x <= 8 and y <= 9:
                            col = C("red", 3)
                        elif x <= 10:
                            col = C("red", 2)
                        else:
                            col = C("red", 1)
                    else:
                        if x == x0 + 1 and y <= 10:
                            col = C("red", 4) if y <= 7 else C("red", 3)
                        elif x <= 25 and y <= 10:
                            col = C("red", 2)
                        else:
                            col = C("red", 1)
                    px(img, x, y, col)

        # Broad cutout handle slot in each upper felt wing
        hx0, hx1 = (5, 10) if is_left else (21, 26)
        hline(img, hx0, hx1, 5, C("red", 0))
        hline(img, hx0, hx1, 9, C("red", 0))
        for hy in (6, 7, 8):
            px(img, hx0 - 1, hy, C("red", 0))
            px(img, hx1 + 1, hy, C("red", 0))
        # Bottom inner thickness catchlight of stiff felt cutout
        bevel_col = C("red", 4) if is_left else C("red", 3)
        hline(img, hx0, hx1, 8, bevel_col)
        # Right inner wall of cutout
        px(img, hx1, 6, C("red", 2 if is_left else 1))
        px(img, hx1, 7, C("red", 2 if is_left else 1))
        # Open transparent cutout hole
        for hy in (6, 7):
            for hx in range(hx0, hx1):
                px(img, hx, hy, CLEAR)

    build_wing(is_left=True)
    build_wing(is_left=False)

    # 3. Deep interior U-cradle felt shadow behind the logs
    draw.polygon([(3, 14), (28, 14), (26, 26), (5, 26)], fill=C("maple", 1), outline=C("red", 0))
    draw.polygon([(6, 15), (25, 15), (24, 25), (7, 25)], fill=C("maple", 0))

    # 4. Three birch logs (two lower logs + one stacked above/between them)
    draw_birch_log(img, 11.5, 14.5, 10.5, 21.5, 4.3, right_shaded=False)
    draw_birch_log(img, 19.5, 14.5, 20.5, 21.5, 4.3, right_shaded=True)
    draw_birch_log(img, 15.5, 7.8, 15.5, 15.3, 4.4, right_shaded=False)

    # 5. Foreground stiff red felt cradle wrapping around sides and bottom of logs
    # Left side felt wrap
    for y in range(13, 26):
        x_outer = 2 if y <= 20 else (3 if y <= 23 else 4)
        px(img, x_outer, y, C("red", 0))
        px(img, x_outer + 1, y, C("red", 3 if y <= 19 else 2))
        px(img, x_outer + 2, y, C("red", 5 if y <= 18 else 4))
        if y >= 22:
            px(img, x_outer + 3, y, C("red", 3))

    # Right side felt wrap
    for y in range(13, 26):
        x_outer = 29 if y <= 20 else (28 if y <= 23 else 27)
        px(img, x_outer, y, C("red", 0))
        px(img, x_outer - 1, y, C("red", 1))
        px(img, x_outer - 2, y, C("red", 3 if y <= 19 else 2))
        if y >= 22:
            px(img, x_outer - 3, y, C("red", 2))

    # Bottom thick felt sling rim hugging under the two lower round log ends
    for x in range(5, 27):
        y_base = 28 if 7 <= x <= 24 else 27
        px(img, x, y_base, C("red", 0))
        px(img, x, y_base - 1, C("red", 2 if x < 16 else 1))
        # Thick cut-felt top front bevel
        bevel = C("red", 4) if x < 15 else (C("red", 3) if x < 22 else C("red", 2))
        px(img, x, y_base - 2, bevel)

    # Felt blanket-stitch detail dots along the stiff outer wings
    for sy in (11, 14, 17, 20):
        px(img, 3, sy, C("red", 5))
        px(img, 28, sy, C("red", 3))

    return img


def draw_snowbound_cabbage() -> Image.Image:
    img = Image.new("RGBA", (16, 16), CLEAR)

    cmap = {
        ".": CLEAR,
        # Snow ramp (coolwhite + sunlit peak white[6])
        "S": C("coolwhite", 0),
        "s": C("coolwhite", 1),
        "c": C("coolwhite", 2),
        "m": C("coolwhite", 3),
        "w": C("coolwhite", 4),
        "W": C("coolwhite", 5),
        "H": C("white", 6),
        # Dark green tightly-folded cabbage leaves (foliage)
        "G": C("foliage", 0),
        "d": C("foliage", 1),
        "g": C("foliage", 2),
        "l": C("foliage", 3),
        "L": C("foliage", 4),
        "v": C("foliage", 5),
        # Winter contact shadow
        "k": C("tile", 0),
        "p": C("tile", 1),
    }

    rows = [
        "....SSSSS.......",
        "..SSHHWWWSS.....",
        ".SHHHWWWWwmS....",
        ".SHWWWwwmcsSGG..",
        ".SWWwmccsSSGllG.",
        ".SwmcsSSGGdLlggG",
        ".SssSSGllgGLlggG",
        "..GGdLvllgGglgdG",
        "..GlLllgGgLllgdG",
        "..GllggdGlgglgdG",
        ".SSGlgdgGgggdgGS",
        "SHWSGdgggddgdGmS",
        "SHWWwSSGGGGSSmcS",
        "SwWwwwwmmmmmmcsS",
        ".SSsccccccccsSS.",
        "..SpkkkkkkkkpS..",
    ]

    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            px(img, x, y, cmap[ch])

    return img


def draw_cocoa_samovar() -> Image.Image:
    img = Image.new("RGBA", (32, 48), CLEAR)

    # 1. Soft opaque contact shadows under tripod stance and front drip bowl
    for y in range(38, 42):
        for x in range(8, 24):
            dx = (x - 15.5) / 8.0
            dy = (y - 39.5) / 2.2
            d = math.hypot(dx, dy)
            if d <= 1.0:
                px(img, x, y, C("asphalt", 0 if d < 0.6 else 1))

    # Contact shadow pads under each of the 3 feet and the front drip bowl
    for sx0, sx1, sy in [(3, 7, 39), (24, 28, 39), (19, 23, 43), (8, 17, 45)]:
        hline(img, sx0, sx1, sy, C("asphalt", 1))
        hline(img, sx0 + 1, sx1 - 1, sy, C("asphalt", 0))
    hline(img, 10, 15, 46, C("asphalt", 1))

    # 2. Foot 3 (back-right tripod foot)
    foot3_pixels = [
        (24, 32, 0), (25, 32, 0),
        (24, 33, 2), (25, 33, 5), (26, 33, 0),
        (24, 34, 0), (25, 34, 4), (26, 34, 5), (27, 34, 0),
        (25, 35, 0), (26, 35, 3), (27, 35, 4), (28, 35, 0),
        (25, 36, 0), (26, 36, 2), (27, 36, 3), (28, 36, 0),
        (24, 37, 0), (25, 37, 4), (26, 37, 3), (27, 37, 2), (28, 37, 0),
        (24, 38, 0), (25, 38, 0), (26, 38, 0), (27, 38, 0), (28, 38, 0),
    ]
    for fx, fy, si in foot3_pixels:
        px(img, fx, fy, C("cha", si))

    # 3. Broad curled side handles (antique bronze ribbon scrolls with open curl holes)
    left_handle = [
        "  0000",
        " 077650",
        "07650430",
        "0650  00",
        "0650",
        "0540",
        "0540 00",
        "05400650",
        "04356420",
        " 034320",
        "  0000",
    ]
    for ry, row in enumerate(left_handle):
        for rx, ch in enumerate(row):
            if ch != " ":
                px(img, 1 + rx, 17 + ry, C("cha", int(ch)))

    right_handle = [
        "  0000",
        " 056650",
        "03405540",
        "00  0430",
        "    0430",
        "    0320",
        " 00 0320",
        "05400320",
        "02343210",
        " 023210",
        "  0000",
    ]
    for ry, row in enumerate(right_handle):
        for rx, ch in enumerate(row):
            if ch != " ":
                px(img, 23 + rx, 16 + ry, C("cha", int(ch)))

    # 4. Barrel-bellied copper dispenser body
    cx = 15.5
    for y in range(13, 36):
        if y <= 32:
            t = (y - 22.8) / 10.2
            rx = 10.0 - 2.2 * (t * t)
        else:
            dy = (y - 32.0) / 3.3
            if dy > 1.0:
                continue
            rx = 7.9 * math.sqrt(max(0.0, 1.0 - dy * dy))

        x0 = int(math.ceil(cx - rx))
        x1 = int(math.floor(cx + rx))
        for x in range(x0, x1 + 1):
            u = (x - cx) / max(1.0, rx)
            if x == x0 or x == x1 or y == 35 or (y == 34 and abs(u) > 0.72):
                px(img, x, y, C("orange", 0))
            else:
                # 3/4 top-left barrel lighting: bright upper-left shoulder & vertical curved sheen
                shoulder_boost = -0.18 if y <= 19 else (0.12 if y >= 30 else 0.0)
                if -0.58 <= u <= -0.28 and y <= 27:
                    col = C("orange", 5 if (y <= 24 and -0.50 <= u <= -0.34) else 4)
                else:
                    s_val = u + shoulder_boost
                    if s_val < -0.35:
                        col = C("orange", 4)
                    elif s_val < 0.22:
                        col = C("orange", 3)
                    elif s_val < 0.56:
                        col = C("orange", 2)
                    elif u > 0.75 and y <= 29:
                        # Subtle warm rim bounce on far right edge
                        col = C("orange", 2)
                    else:
                        col = C("orange", 1)
                px(img, x, y, col)

    # Two 3/4 elliptical embossed copper barrel hoops + lower bronze base ring
    for x in range(7, 25):
        u1 = (x - cx) / 9.2
        if abs(u1) <= 1.0:
            yh1 = int(round(16.6 + 2.3 * math.sqrt(1.0 - u1 * u1)))
            c_top = C("orange", 5 if u1 < -0.15 else (4 if u1 < 0.35 else 3))
            c_bot = C("orange", 1 if u1 < 0.35 else 0)
            px(img, x, yh1, c_top)
            px(img, x, yh1 + 1, c_bot)

        u2 = (x - cx) / 9.5
        if abs(u2) <= 1.0:
            yh2 = int(round(26.8 + 2.3 * math.sqrt(1.0 - u2 * u2)))
            c_top = C("orange", 5 if u2 < -0.2 else (4 if u2 < 0.3 else 2))
            c_bot = C("orange", 1 if u2 < 0.25 else 0)
            px(img, x, yh2, c_top)
            px(img, x, yh2 + 1, c_bot)

        ub = (x - cx) / 8.0
        if abs(ub) <= 1.0:
            yb = int(round(31.5 + 2.4 * math.sqrt(1.0 - ub * ub)))
            cb = C("cha", 6 if ub < -0.25 else (4 if ub < 0.25 else 2))
            px(img, x, yb, cb)
            px(img, x, yb + 1, C("cha", 0))

    # Handle rivet brackets on left and right barrel flanks
    for hy in (19, 24):
        px(img, 6, hy, C("cha", 0))
        px(img, 7, hy, C("cha", 5))
    for hy in (18, 23):
        px(img, 25, hy, C("cha", 0))
        px(img, 24, hy, C("cha", 3))

    # 5. Pointed silver lid (wide 3/4 top-plane ellipse, stepped dome, pointed finial spire)
    # Wide lid rim ellipse
    for y in range(9, 17):
        for x in range(7, 25):
            dx = (x - cx) / 8.2
            dy = (y - 12.5) / 3.4
            d = math.hypot(dx, dy)
            if d <= 1.0:
                if d >= 0.82:
                    px(img, x, y, C("steel", 0))
                else:
                    light = dx * 0.7 + dy * 0.5
                    if light < -0.38:
                        col = C("steel", 6)
                    elif light < -0.05:
                        col = C("steel", 5)
                    elif light < 0.28:
                        col = C("steel", 4)
                    elif light < 0.55:
                        col = C("steel", 3)
                    else:
                        col = C("steel", 2)
                    px(img, x, y, col)

    # Inner stepped conical silver dome
    for y in range(7, 14):
        t_dome = (y - 7) / 6.0
        rx_d = 2.2 + 3.6 * math.sqrt(max(0.0, t_dome))
        x0 = int(math.ceil(cx - rx_d))
        x1 = int(math.floor(cx + rx_d))
        for x in range(x0, x1 + 1):
            u = (x - cx) / max(1.0, rx_d)
            if (x == x0 or x == x1) and y <= 10:
                px(img, x, y, C("steel", 0))
            elif y == 13 and abs(u) < 0.85:
                px(img, x, y, C("steel", 1))
            else:
                if u < -0.32:
                    col = C("steel", 6)
                elif u < 0.08:
                    col = C("steel", 5)
                elif u < 0.42:
                    col = C("steel", 4)
                elif u < 0.72:
                    col = C("steel", 2)
                else:
                    col = C("steel", 1)
                px(img, x, y, col)

    # Pointed silver spire / finial
    spire_rows = [
        (2, 15, [0, 0]),
        (3, 14, [0, 6, 3, 0]),
        (4, 14, [0, 6, 4, 0]),
        (5, 13, [0, 6, 5, 3, 1, 0]),
        (6, 13, [0, 5, 4, 2, 1, 0]),
        (7, 14, [0, 5, 3, 0]),
    ]
    for sy, sx0, shades in spire_rows:
        for i, si in enumerate(shades):
            px(img, sx0 + i, sy, C("steel", si))

    # 6. Foot 1 (left tripod foot) and Foot 2 (front-right tripod foot)
    foot1_pixels = [
        (7, 32, 0), (8, 32, 0),
        (6, 33, 0), (7, 33, 6), (8, 33, 4), (9, 33, 0),
        (5, 34, 0), (6, 34, 6), (7, 34, 4), (8, 34, 0),
        (4, 35, 0), (5, 35, 5), (6, 35, 3), (7, 35, 0),
        (4, 36, 0), (5, 36, 5), (6, 36, 2), (7, 36, 0),
        (3, 37, 0), (4, 37, 6), (5, 37, 4), (6, 37, 2), (7, 37, 0),
        (3, 38, 0), (4, 38, 0), (5, 38, 0), (6, 38, 0), (7, 38, 0),
    ]
    for fx, fy, si in foot1_pixels:
        px(img, fx, fy, C("cha", si))

    foot2_pixels = [
        (19, 34, 0), (20, 34, 4), (21, 34, 0),
        (19, 35, 0), (20, 35, 5), (21, 35, 3), (22, 35, 0),
        (19, 36, 0), (20, 36, 5), (21, 36, 3), (22, 36, 0),
        (19, 37, 0), (20, 37, 4), (21, 37, 2), (22, 37, 0),
        (19, 38, 0), (20, 38, 4), (21, 38, 2), (22, 38, 0),
        (19, 39, 0), (20, 39, 4), (21, 39, 2), (22, 39, 0),
        (19, 40, 0), (20, 40, 5), (21, 40, 3), (22, 40, 2), (23, 40, 0),
        (19, 41, 0), (20, 41, 4), (21, 41, 2), (22, 41, 1), (23, 41, 0),
        (19, 42, 0), (20, 42, 0), (21, 42, 0), (22, 42, 0), (23, 42, 0),
    ]
    for fx, fy, si in foot2_pixels:
        px(img, fx, fy, C("cha", si))

    # 7. Dark cast-iron spout & spigot valve overhanging the front drip bowl
    spout_map = [
        " 0000 ",
        "054320",
        "003100",
        " 0320 ",
        "032120",
        "043120",
        "042100",
        "0320  ",
        "0310  ",
        "0310  ",
        "0210  ",
        " 00   ",
    ]
    for ry, row in enumerate(spout_map):
        for rx, ch in enumerate(row):
            if ch != " ":
                px(img, 10 + rx, 24 + ry, C("kuro", int(ch)))

    # Rich dark cocoa droplet poised below the spout tip
    px(img, 12, 36, C("darkwood", 0))
    px(img, 12, 37, C("darkwood", 2))

    # 8. Front drip bowl directly underneath the dark spout
    # Lower copper bowl exterior
    bowl_body = [
        (42, 9, [0, 5, 4, 3, 3, 2, 1, 0]),
        (43, 9, [0, 4, 3, 3, 2, 1, 1, 0]),
        (44, 10, [0, 0, 0, 0, 0, 0]),
    ]
    for by, bx0, shades in bowl_body:
        for i, si in enumerate(shades):
            px(img, bx0 + i, by, C("orange", si))

    # 3/4 oval silver rim and dark hot-cocoa interior pool
    hline(img, 9, 16, 39, C("steel", 0))
    rim_y40 = [
        (8, C("steel", 0)), (9, C("steel", 6)),
        (10, C("darkwood", 2)), (11, C("cedar", 4)), (12, C("darkwood", 3)),
        (13, C("darkwood", 2)), (14, C("darkwood", 1)), (15, C("darkwood", 1)),
        (16, C("steel", 3)), (17, C("steel", 0)),
    ]
    for rx, col in rim_y40:
        px(img, rx, 40, col)

    rim_y41 = [
        (8, C("steel", 0)), (9, C("steel", 5)),
        (10, C("darkwood", 2)), (11, C("darkwood", 3)), (12, C("darkwood", 2)),
        (13, C("darkwood", 2)), (14, C("darkwood", 1)), (15, C("darkwood", 1)),
        (16, C("steel", 2)), (17, C("steel", 0)),
    ]
    for rx, col in rim_y41:
        px(img, rx, 41, col)

    rim_y42 = [
        (9, C("steel", 0)), (10, C("steel", 5)), (11, C("steel", 5)),
        (12, C("steel", 4)), (13, C("steel", 4)), (14, C("steel", 3)),
        (15, C("steel", 2)), (16, C("steel", 0)),
    ]
    for rx, col in rim_y42:
        px(img, rx, 42, col)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, _ = expected_size
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % w, idx // w
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x, y = idx % w, idx // w
            raise ValueError(f"{sprite_id}: off-palette RGB ({r}, {g}, {b}) at ({x}, {y})")


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    specs = [
        ("fa-winter-felt-log-carrier", (32, 32), draw_felt_log_carrier),
        ("fa-winter-snowbound-cabbage", (16, 16), draw_snowbound_cabbage),
        ("fa-winter-cocoa-samovar", (32, 48), draw_cocoa_samovar),
    ]

    for sprite_id, size, fn in specs:
        sprite = fn()
        validate_sprite(sprite, size, sprite_id)
        sprite.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()