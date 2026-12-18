import math
import os
import random
import sys
from PIL import Image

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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [(*hex_to_rgb(c), 255) for c in cols] for name, cols in PALETTE.items()
}
ALLOWED_RGBS: set[tuple[int, int, int]] = {
    hex_to_rgb(c) for cols in PALETTE.values() for c in cols
}


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return RAMPS[ramp][idx]


def put(img: Image.Image, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def hline(img: Image.Image, x0: int, x1: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(img, x, y, rgba)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, rgba: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, rgba)


def draw_forked_pan_rest() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Opaque contact shadow beneath stakes and foot block
    hline(img, 2, 6, 26, col("pavement", 0))
    hline(img, 20, 25, 26, col("pavement", 0))
    hline(img, 1, 26, 27, col("pavement", 0))
    hline(img, 3, 5, 27, col("ink", 0))
    hline(img, 7, 19, 27, col("ink", 0))
    hline(img, 21, 24, 27, col("ink", 0))
    hline(img, 2, 6, 28, col("pavement", 0))
    hline(img, 6, 20, 28, col("pavement", 0))
    hline(img, 8, 18, 28, col("ink", 0))
    hline(img, 21, 25, 28, col("pavement", 0))
    hline(img, 7, 19, 29, col("pavement", 0))
    hline(img, 9, 17, 29, col("ink", 0))

    # 2. Back prongs of the two forked stakes (behind skillet)
    # Left back prong (x=4..7, y=4..14)
    hline(img, 4, 7, 4, col("wood", 0))
    put(img, 4, 5, col("wood", 0))
    put(img, 5, 5, col("wood", 6))
    put(img, 6, 5, col("wood", 5))
    put(img, 7, 5, col("wood", 0))
    for y in range(6, 15):
        put(img, 4, y, col("wood", 0))
        put(img, 5, y, col("wood", 4))
        put(img, 6, y, col("wood", 2))
        put(img, 7, y, col("wood", 0))

    # Right back prong (x=19..22, y=4..14)
    hline(img, 19, 22, 4, col("wood", 0))
    put(img, 19, 5, col("wood", 0))
    put(img, 20, 5, col("wood", 6))
    put(img, 21, 5, col("wood", 5))
    put(img, 22, 5, col("wood", 0))
    for y in range(6, 15):
        put(img, 19, y, col("wood", 0))
        put(img, 20, y, col("wood", 4))
        put(img, 21, y, col("wood", 2))
        put(img, 22, y, col("wood", 0))

    # 3. Main lower posts of both stakes (y=14..26)
    for y in range(14, 26):
        # Left stake post (x=2..5)
        put(img, 2, y, col("wood", 0))
        put(img, 3, y, col("wood", 5 if y in (16, 17, 18) else (3 if y >= 24 else 4)))
        put(img, 4, y, col("wood", 1 if y >= 22 else 2))
        put(img, 5, y, col("wood", 0))

        # Right stake post (x=21..24)
        put(img, 21, y, col("wood", 0))
        put(img, 22, y, col("wood", 2 if y <= 16 else (3 if y >= 23 else 4)))
        put(img, 23, y, col("wood", 1 if y >= 21 else 2))
        put(img, 24, y, col("wood", 0))
    hline(img, 2, 5, 26, col("wood", 0))
    hline(img, 21, 24, 26, col("wood", 0))

    # 4. Back ridge and groove channel of the wooden foot block (x=7..19, y=20..23)
    hline(img, 8, 18, 20, col("cedar", 0))
    put(img, 7, 21, col("cedar", 0))
    hline(img, 8, 13, 21, col("cedar", 5))
    hline(img, 14, 18, 21, col("cedar", 4))
    put(img, 19, 21, col("cedar", 0))
    # Deep horizontal groove exiting left and right sides of the block
    hline(img, 7, 19, 22, col("cedar", 0))
    put(img, 7, 23, col("cedar", 0))
    hline(img, 8, 18, 23, col("cedar", 1))
    put(img, 19, 23, col("cedar", 0))

    # 5. Thick cast-iron handle tilted sideways (x=20..30)
    for x in range(20, 31):
        yc = 11.8 - 0.38 * (x - 20)
        hh = 1.4 if x == 30 else (1.9 if x == 29 else 2.2)
        y_top = int(round(yc - hh))
        y_bot = int(round(yc + hh))
        for y in range(y_top, y_bot + 1):
            if x == 30 or y == y_top or y == y_bot:
                put(img, x, y, col("kuro", 0))
            elif y == y_top + 1:
                put(img, x, y, col("kuro", 6 if 22 <= x <= 27 else 5))
            elif y == y_top + 2:
                put(img, x, y, col("kuro", 4 if x < 29 else 3))
            else:
                put(img, x, y, col("kuro", 1 if x >= 25 else 2))

    # Hanging eyelet hole near tip of handle
    put(img, 28, 8, (0, 0, 0, 0))
    put(img, 27, 8, col("kuro", 1))
    put(img, 29, 8, col("kuro", 0))
    put(img, 28, 7, col("kuro", 0))
    put(img, 28, 9, col("kuro", 3))

    # 6. Broad black skillet held upright (3/4 top rim + forward hollow)
    # Back/top wall thickness (cy=13.3, rx=9.1, ry=8.7)
    def in_back(px: int, py: int) -> bool:
        return ((px - 13.0) / 9.1) ** 2 + ((py - 13.3) / 8.7) ** 2 <= 1.0

    def in_front(px: int, py: int) -> bool:
        return ((px - 13.0) / 9.0) ** 2 + ((py - 14.8) / 8.4) ** 2 <= 1.0

    for y in range(4, 24):
        for x in range(3, 23):
            if in_back(x, y) and not in_front(x, y):
                edge = not (
                    in_back(x - 1, y)
                    and in_back(x + 1, y)
                    and in_back(x, y - 1)
                    and (in_back(x, y + 1) or in_front(x, y + 1))
                )
                if edge:
                    put(img, x, y, col("kuro", 0))
                else:
                    shade = 6 if x <= 12 else (5 if x <= 16 else 4)
                    put(img, x, y, col("kuro", shade))

    # Left pour-spout notch
    put(img, 3, 13, col("kuro", 0))
    put(img, 3, 14, col("kuro", 0))
    put(img, 3, 15, col("kuro", 0))
    put(img, 4, 13, col("kuro", 6))
    put(img, 4, 14, col("kuro", 5))
    put(img, 4, 15, col("kuro", 2))

    # Front rim and recessed hollow facing forward
    for y in range(6, 24):
        for x in range(4, 23):
            if not in_front(x, y):
                continue
            df = math.hypot((x - 13.0) / 9.0, (y - 14.8) / 8.4)
            outer_edge = not (
                (in_front(x - 1, y) or in_back(x - 1, y) or (x <= 5 and 13 <= y <= 15))
                and (in_front(x + 1, y) or in_back(x + 1, y) or (x >= 20 and 9 <= y <= 14))
                and (in_front(x, y - 1) or in_back(x, y - 1))
                and in_front(x, y + 1)
            )
            if outer_edge:
                put(img, x, y, col("kuro", 0))
            elif df >= 0.76:
                # Front circular rim face
                if y <= 8:
                    put(img, x, y, col("kuro", 3 if x <= 14 else 2))
                elif x <= 9 and y <= 17:
                    put(img, x, y, col("kuro", 5 if y <= 13 else 4))
                elif y >= 21 or x >= 19:
                    put(img, x, y, col("kuro", 1 if (x >= 16 and y >= 18) else 2))
                else:
                    put(img, x, y, col("kuro", 3))
            else:
                # Forward-facing hollow interior
                d_fl = math.hypot((x - 13.5) / 6.6, (y - 15.8) / 5.9)
                if d_fl >= 0.92 and (y <= 14 or x <= 8):
                    # Overhanging top-left inner wall shadow
                    put(img, x, y, col("kuro", 0 if df >= 0.65 else 1))
                elif d_fl >= 0.88 and y >= 17:
                    # Upward-facing bottom-right inner curve catching top-left light
                    put(img, x, y, col("kuro", 5 if 10 <= x <= 16 else 4))
                else:
                    # Flat seasoned cast-iron basin floor
                    t = (x - 8) * 0.55 + (y - 10) * 0.75
                    if 9 <= x <= 12 and 11 <= y <= 14 and abs((x - 9) - (y - 11)) <= 1:
                        put(img, x, y, col("kuro", 5))
                    elif t < 4.3:
                        put(img, x, y, col("kuro", 4))
                    elif t < 8.0:
                        put(img, x, y, col("kuro", 3))
                    else:
                        put(img, x, y, col("kuro", 2))

    # 7. Front prongs of both forked stakes cradling the upright skillet
    # Left front prong (x=1..4, y=9..15)
    hline(img, 1, 4, 9, col("wood", 0))
    put(img, 1, 10, col("wood", 0))
    put(img, 2, 10, col("wood", 6))
    put(img, 3, 10, col("wood", 5))
    put(img, 4, 10, col("wood", 0))
    for y in range(11, 15):
        put(img, 1, y, col("wood", 0))
        put(img, 2, y, col("wood", 5))
        put(img, 3, y, col("wood", 3))
        put(img, 4, y, col("wood", 0))
    put(img, 2, 15, col("wood", 0))
    put(img, 3, 15, col("wood", 5))
    put(img, 4, 15, col("wood", 3))

    # Right front prong cradling beneath handle neck (x=22..25, y=11..15)
    hline(img, 22, 25, 11, col("wood", 0))
    put(img, 22, 12, col("wood", 0))
    put(img, 23, 12, col("wood", 6))
    put(img, 24, 12, col("wood", 5))
    put(img, 25, 12, col("wood", 0))
    for y in range(13, 15):
        put(img, 22, y, col("wood", 0))
        put(img, 23, y, col("wood", 4))
        put(img, 24, y, col("wood", 2))
        put(img, 25, y, col("wood", 0))
    put(img, 22, 15, col("wood", 4))
    put(img, 23, 15, col("wood", 2))
    put(img, 24, 15, col("wood", 0))

    # 8. Front ridge and front face of grooved foot block overlapping bottom rim
    put(img, 7, 24, col("cedar", 0))
    hline(img, 8, 13, 24, col("cedar", 6))
    hline(img, 14, 18, 24, col("cedar", 5))
    put(img, 19, 24, col("cedar", 0))

    for y in range(25, 28):
        put(img, 7, y, col("cedar", 0))
        put(img, 19, y, col("cedar", 0))
    hline(img, 8, 12, 25, col("cedar", 4))
    hline(img, 13, 16, 25, col("cedar", 3))
    hline(img, 17, 18, 25, col("cedar", 2))

    hline(img, 8, 10, 26, col("cedar", 3))
    hline(img, 11, 14, 26, col("cedar", 4))
    hline(img, 15, 17, 26, col("cedar", 2))
    put(img, 18, 26, col("cedar", 1))

    hline(img, 8, 13, 27, col("cedar", 2))
    hline(img, 14, 18, 27, col("cedar", 1))
    hline(img, 7, 19, 28, col("cedar", 0))

    return img


def draw_camp_squeeze_box() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Ground contact shadow under both chest halves and suspended bellows
    hline(img, 10, 21, 26, col("pavement", 0))
    hline(img, 11, 20, 26, col("ink", 0))
    hline(img, 2, 10, 27, col("ink", 0))
    hline(img, 10, 21, 27, col("pavement", 0))
    hline(img, 21, 30, 27, col("ink", 0))
    hline(img, 3, 10, 28, col("pavement", 0))
    hline(img, 22, 30, 28, col("pavement", 0))

    # 2. Deep red pleated accordion bellows stretched between the two halves (x=10..21)
    # 3 bold 4-px pleats showing 3/4 top pleated plane (y=6..14) and front pleated face (y=14..25)
    for dx in range(12):
        x = 10 + dx
        m = dx % 4
        if m == 0:
            # Rising left-facing fold from valley
            put(img, x, 7, col("maple", 0))
            for y in range(8, 13):
                put(img, x, y, col("red", 3 if dx > 0 else 2))
            put(img, x, 13, col("red", 4 if dx > 0 else 3))
            for y in range(14, 24):
                put(img, x, y, col("red", 2) if y < 20 else col("maple", 2))
            put(img, x, 24, col("maple", 0))
        elif m == 1:
            # Protruding ridge peak, left-facing lit bevel
            put(img, x, 6, col("maple", 0))
            for y in range(7, 13):
                put(img, x, y, col("red", 4))
            put(img, x, 12, col("red", 5))
            put(img, x, 13, col("red", 5))
            put(img, x, 14, col("red", 4))
            for y in range(15, 25):
                put(img, x, y, col("red", 3) if y < 20 else col("maple", 3))
            put(img, x, 25, col("maple", 0))
        elif m == 2:
            # Protruding ridge peak, right-facing shaded bevel
            put(img, x, 6, col("maple", 0))
            for y in range(7, 14):
                put(img, x, y, col("maple", 3))
            put(img, x, 14, col("maple", 4))
            for y in range(15, 25):
                put(img, x, y, col("maple", 2) if y < 20 else col("maple", 1))
            put(img, x, 25, col("maple", 0))
        else:
            # Recessed right-facing valley crease
            put(img, x, 7, col("maple", 0))
            for y in range(8, 13):
                put(img, x, y, col("maple", 2 if dx < 11 else 1))
            put(img, x, 13, col("maple", 1))
            for y in range(14, 24):
                put(img, x, y, col("maple", 1) if y < 19 else col("maple", 0))
            put(img, x, 24, col("maple", 0))

    # Subtle leather bellows frame shadow along top and bottom margins
    for dx in range(12):
        x = 10 + dx
        m = dx % 4
        y_top_inner = 7 if m in (1, 2) else 8
        y_bot_inner = 24 if m in (1, 2) else 23
        if m in (0, 1):
            put(img, x, y_top_inner, col("maple", 3))
            put(img, x, y_bot_inner, col("maple", 2))

    # 3. Left pine travel-chest half (x=2..9, y=5..26)
    # Pine wood top plane (y=5..13)
    hline(img, 2, 9, 5, col("cedar", 0))
    for y in range(6, 13):
        put(img, 2, y, col("cedar", 0))
        for x in range(3, 9):
            if y == 6 or x == 3:
                put(img, x, y, col("cedar", 6))
            elif y == 9:
                put(img, x, y, col("cedar", 3))
            elif y == 10:
                put(img, x, y, col("cedar", 6))
            else:
                put(img, x, y, col("cedar", 5))
    put(img, 2, 13, col("cedar", 0))
    hline(img, 3, 8, 13, col("cedar", 6))

    # Pine wood front face (y=14..26)
    for y in range(14, 26):
        put(img, 2, y, col("cedar", 0))
        for x in range(3, 9):
            if y == 20:
                put(img, x, y, col("cedar", 2))
            elif y < 19:
                put(img, x, y, col("cedar", 4))
            elif y < 24:
                put(img, x, y, col("cedar", 3))
            else:
                put(img, x, y, col("cedar", 2))
    hline(img, 2, 9, 26, col("cedar", 0))

    # Decorative carved sound slots on left pine front
    for y in range(16, 19):
        put(img, 5, y, col("cedar", 0 if y == 16 else 1))
        put(img, 6, y, col("cedar", 5))

    # Brass bindings on left chest half (outer corners + inner split frame + open clasp)
    # Back-left brass corner
    hline(img, 2, 4, 5, col("yellow", 0))
    put(img, 2, 6, col("yellow", 0))
    put(img, 3, 6, col("yellow", 5))
    put(img, 4, 6, col("yellow", 4))
    put(img, 2, 7, col("yellow", 0))
    put(img, 3, 7, col("yellow", 4))
    # Front-left bevel brass corner
    for y in range(12, 16):
        put(img, 2, y, col("yellow", 0))
    put(img, 3, 12, col("yellow", 4))
    put(img, 3, 13, col("yellow", 5))
    put(img, 4, 13, col("yellow", 4))
    put(img, 3, 14, col("yellow", 4))
    put(img, 4, 14, col("yellow", 3))
    put(img, 3, 15, col("yellow", 3))
    # Bottom-left brass corner foot
    for y in range(23, 27):
        put(img, 2, y, col("yellow", 0))
    hline(img, 2, 4, 26, col("yellow", 0))
    put(img, 3, 24, col("yellow", 3))
    put(img, 3, 25, col("yellow", 4))
    put(img, 4, 25, col("yellow", 2))
    # Inner split-seam continuous brass binding (x=9) + corner tabs & open clasp
    put(img, 9, 5, col("yellow", 0))
    for y in range(6, 13):
        put(img, 9, y, col("yellow", 4))
    put(img, 8, 6, col("yellow", 4))
    put(img, 8, 12, col("yellow", 4))
    put(img, 8, 13, col("yellow", 5))
    put(img, 9, 13, col("yellow", 5))
    put(img, 8, 14, col("yellow", 3))
    for y in range(14, 26):
        put(img, 9, y, col("yellow", 3 if y < 23 else 2))
    put(img, 8, 25, col("yellow", 2))
    put(img, 9, 26, col("yellow", 0))
    # Open left brass clasp plate (x=7..9, y=18..20)
    rect(img, 7, 18, 9, 20, col("yellow", 3))
    put(img, 7, 18, col("yellow", 5))
    put(img, 8, 18, col("yellow", 4))
    put(img, 8, 19, col("yellow", 0))

    # Left leather strap handle (x=1, y=16..21)
    put(img, 1, 16, col("wood", 0))
    put(img, 1, 17, col("wood", 4))
    put(img, 1, 18, col("wood", 5))
    put(img, 1, 19, col("wood", 4))
    put(img, 1, 20, col("wood", 2))
    put(img, 1, 21, col("wood", 0))

    # 4. Right pine travel-chest half (x=22..29, y=5..26)
    # Pine wood top plane (y=5..13)
    hline(img, 22, 29, 5, col("cedar", 0))
    for y in range(6, 13):
        put(img, 29, y, col("cedar", 0))
        for x in range(23, 29):
            if y == 6 and x < 27:
                put(img, x, y, col("cedar", 6))
            elif y == 9:
                put(img, x, y, col("cedar", 3))
            elif y == 10:
                put(img, x, y, col("cedar", 5))
            elif x >= 27:
                put(img, x, y, col("cedar", 4))
            else:
                put(img, x, y, col("cedar", 5))
    hline(img, 23, 28, 13, col("cedar", 5))
    put(img, 29, 13, col("cedar", 0))

    # Pine wood front face (y=14..26)
    for y in range(14, 26):
        put(img, 29, y, col("cedar", 0))
        for x in range(23, 29):
            if y == 20:
                put(img, x, y, col("cedar", 1))
            elif x == 28 and y >= 21:
                put(img, x, y, col("cedar", 1))
            elif y < 19:
                put(img, x, y, col("cedar", 3 if x >= 27 else 4))
            elif y < 24:
                put(img, x, y, col("cedar", 2 if x >= 26 else 3))
            else:
                put(img, x, y, col("cedar", 1 if x >= 26 else 2))
    hline(img, 22, 29, 26, col("cedar", 0))

    # Ivory/bone melody buttons on right pine half
    for by in (16, 18, 21):
        put(img, 26, by, col("cream", 5))
        put(img, 26, by + 1, col("cedar", 1))

    # Brass bindings on right chest half
    # Back-right brass corner
    hline(img, 27, 29, 5, col("yellow", 0))
    put(img, 27, 6, col("yellow", 4))
    put(img, 28, 6, col("yellow", 3))
    put(img, 29, 6, col("yellow", 0))
    put(img, 28, 7, col("yellow", 3))
    put(img, 29, 7, col("yellow", 0))
    # Front-right bevel brass corner
    for y in range(12, 16):
        put(img, 29, y, col("yellow", 0))
    put(img, 28, 12, col("yellow", 3))
    put(img, 27, 13, col("yellow", 4))
    put(img, 28, 13, col("yellow", 4))
    put(img, 27, 14, col("yellow", 2))
    put(img, 28, 14, col("yellow", 3))
    put(img, 28, 15, col("yellow", 2))
    # Bottom-right brass corner foot
    for y in range(23, 27):
        put(img, 29, y, col("yellow", 0))
    hline(img, 27, 29, 26, col("yellow", 0))
    put(img, 28, 24, col("yellow", 2))
    put(img, 27, 25, col("yellow", 2))
    put(img, 28, 25, col("yellow", 1))
    # Inner split-seam continuous brass binding (x=22) + corner tabs & open latch hook
    put(img, 22, 5, col("yellow", 0))
    for y in range(6, 13):
        put(img, 22, y, col("yellow", 4 if y < 10 else 3))
    put(img, 23, 6, col("yellow", 4))
    put(img, 23, 12, col("yellow", 4))
    put(img, 22, 13, col("yellow", 5))
    put(img, 23, 13, col("yellow", 4))
    put(img, 23, 14, col("yellow", 3))
    for y in range(14, 26):
        put(img, 22, y, col("yellow", 3 if y < 21 else 2))
    put(img, 23, 25, col("yellow", 2))
    put(img, 22, 26, col("yellow", 0))
    # Open right brass clasp latch (x=22..24, y=18..20)
    rect(img, 22, 18, 24, 20, col("yellow", 2))
    put(img, 22, 18, col("yellow", 4))
    put(img, 23, 18, col("yellow", 4))
    put(img, 23, 19, col("yellow", 0))

    # Right leather strap handle (x=30, y=16..21)
    put(img, 30, 16, col("wood", 0))
    put(img, 30, 17, col("wood", 3))
    put(img, 30, 18, col("wood", 2))
    put(img, 30, 19, col("wood", 2))
    put(img, 30, 20, col("wood", 1))
    put(img, 30, 21, col("wood", 0))

    return img


def draw_round_flap_duffel() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # 1. Ground contact shadow under fat duffel and open circular end flap
    hline(img, 2, 21, 14, col("pavement", 0))
    hline(img, 4, 19, 14, col("ink", 0))
    hline(img, 20, 30, 14, col("pavement", 0))
    hline(img, 22, 28, 14, col("ink", 0))
    hline(img, 22, 29, 15, col("pavement", 0))
    hline(img, 24, 27, 15, col("ink", 0))

    # 2. Large circular end flap folded flat onto the ground (x=20..30, y=7..14)
    def in_flap(px: int, py: int) -> bool:
        return ((px - 25.0) / 5.3) ** 2 + ((py - 10.1) / 3.1) ** 2 <= 1.0

    # 1px front/bottom thickness rim resting on ground
    for y in range(8, 15):
        for x in range(20, 31):
            if in_flap(x, y - 1) and not in_flap(x, y):
                put(img, x, y, col("yellow", 0))

    for y in range(7, 14):
        for x in range(20, 31):
            if not in_flap(x, y):
                continue
            d = math.hypot((x - 25.0) / 5.3, (y - 10.1) / 3.1)
            edge = not (
                in_flap(x - 1, y) and in_flap(x + 1, y) and in_flap(x, y - 1) and in_flap(x, y + 1)
            )
            if edge:
                if y >= 12:
                    put(img, x, y, col("yellow", 1))
                else:
                    put(img, x, y, col("yellow", 0))
            elif d >= 0.72:
                # Raised circular piped rim with metal zipper teeth dots
                if (x + y) % 3 == 0 and x >= 23:
                    put(img, x, y, col("steel", 5))
                elif y <= 9:
                    put(img, x, y, col("yellow", 4))
                else:
                    put(img, x, y, col("yellow", 3))
            else:
                # Flat circular inner canvas face on ground (shadowed on left by coat/bag)
                if x <= 23:
                    put(img, x, y, col("yellow", 1 if x <= 22 else 2))
                elif y == 9 and x <= 27:
                    put(img, x, y, col("straw", 4))
                else:
                    put(img, x, y, col("straw", 3) if (x + y) % 2 == 0 else col("yellow", 3))

    # Canvas hinge connecting duffel bottom mouth to the folded circular flap
    hline(img, 18, 21, 11, col("yellow", 2))
    hline(img, 18, 21, 12, col("yellow", 1))
    hline(img, 18, 21, 13, col("yellow", 0))

    # 3. Dark interior cavity of the open duffel mouth (x=16..20, y=2..11)
    rect(img, 16, 2, 20, 11, col("ink", 0))

    # 4. Rolled blue coat visible inside the open duffel mouth (x=17..23, y=3..10)
    # Cylindrical coat body emerging from inside bag (x=17..20)
    hline(img, 17, 21, 3, col("blue", 0))
    hline(img, 17, 20, 4, col("blue", 5))
    put(img, 17, 4, col("blue", 4))
    hline(img, 17, 20, 5, col("blue", 4))
    put(img, 19, 5, col("blue", 2))  # Coat lapel/roll seam
    hline(img, 17, 20, 6, col("blue", 3))
    put(img, 18, 6, col("blue", 2))
    hline(img, 17, 20, 7, col("blue", 3))
    put(img, 18, 7, col("yellow", 5))  # Tiny brass coat button
    hline(img, 17, 20, 8, col("blue", 2))
    hline(img, 17, 20, 9, col("blue", 1))
    hline(img, 17, 21, 10, col("blue", 0))

    # Spiral-rolled right end of the blue coat (x=20..23, y=4..9)
    put(img, 20, 4, col("blue", 4))
    put(img, 21, 4, col("blue", 5))
    put(img, 22, 4, col("blue", 0))

    put(img, 20, 5, col("blue", 4))
    put(img, 21, 5, col("blue", 1))  # Spiral fold groove
    put(img, 22, 5, col("blue", 4))
    put(img, 23, 5, col("blue", 0))

    put(img, 20, 6, col("blue", 1))  # Spiral fold groove
    put(img, 21, 6, col("blue", 5))  # Bright spiral center core
    put(img, 22, 6, col("blue", 3))
    put(img, 23, 6, col("blue", 0))

    put(img, 20, 7, col("blue", 1))  # Spiral fold groove
    put(img, 21, 7, col("blue", 4))  # Spiral center core
    put(img, 22, 7, col("blue", 1))  # Spiral fold groove
    put(img, 23, 7, col("blue", 0))

    put(img, 20, 8, col("blue", 3))
    put(img, 21, 8, col("blue", 1))  # Spiral fold groove
    put(img, 22, 8, col("blue", 2))
    put(img, 23, 8, col("blue", 0))

    put(img, 20, 9, col("blue", 2))
    put(img, 21, 9, col("blue", 1))
    put(img, 22, 9, col("blue", 0))

    # 5. Fat ochre duffel body lying on its side (x=1..19, y=1..13)
    # Rounded closed left end cap (x=1..3)
    for y in range(4, 11):
        put(img, 1, y, col("yellow", 0))
    put(img, 2, 2, col("yellow", 0))
    put(img, 2, 3, col("yellow", 3))
    put(img, 2, 4, col("yellow", 4))
    put(img, 2, 5, col("yellow", 4))
    put(img, 2, 6, col("yellow", 3))
    put(img, 2, 7, col("yellow", 2))
    put(img, 2, 8, col("yellow", 2))
    put(img, 2, 9, col("yellow", 1))
    put(img, 2, 10, col("yellow", 1))
    put(img, 2, 11, col("yellow", 0))

    put(img, 3, 1, col("yellow", 0))
    put(img, 3, 2, col("yellow", 4))
    for y in range(3, 7):
        put(img, 3, y, col("yellow", 2))  # Stitched left end-seam piping groove
    for y in range(7, 12):
        put(img, 3, y, col("yellow", 1))
    put(img, 3, 12, col("yellow", 0))

    # Main stuffed ochre canvas barrel (x=4..16, y=1..13)
    for x in range(4, 17):
        put(img, x, 1, col("yellow", 0))
        # Top plane (y=2..6, ~38% of height)
        put(img, x, 2, col("yellow", 5 if x in (4, 5, 9, 10, 14) else 4))
        put(img, x, 3, col("yellow", 4))
        put(img, x, 4, col("yellow", 4 if x in (4, 8, 9, 10, 14, 15) else 3))
        put(img, x, 5, col("yellow", 3))
        put(img, x, 6, col("yellow", 3 if x < 12 else 2))
        # Front curved face (y=7..12)
        put(img, x, 7, col("yellow", 3 if x in (8, 9, 10) else 2))
        put(img, x, 8, col("yellow", 2))
        put(img, x, 9, col("yellow", 2 if x < 11 else 1))
        put(img, x, 10, col("yellow", 1))
        put(img, x, 11, col("yellow", 1))
        put(img, x, 12, col("yellow", 1 if x in (5, 8, 9, 10, 15) else 0))
        put(img, x, 13, col("yellow", 0))

    # Soft canvas fold creases on fat ochre barrel
    put(img, 9, 5, col("yellow", 2))
    put(img, 10, 6, col("yellow", 2))
    put(img, 10, 9, col("yellow", 1))
    put(img, 15, 5, col("yellow", 2))

    # Overhanging upper & front-left rim cuff of the open duffel mouth (x=16..20)
    hline(img, 17, 19, 1, col("yellow", 0))
    hline(img, 17, 19, 2, col("yellow", 4))
    put(img, 20, 2, col("yellow", 0))
    for y in range(2, 13):
        if y <= 5:
            put(img, 16, y, col("yellow", 4 if y <= 3 else 3))
        elif y <= 9:
            put(img, 16, y, col("yellow", 2))
        else:
            put(img, 16, y, col("yellow", 1))
    # Zipper teeth along open mouth lip (x=17)
    put(img, 17, 3, col("yellow", 3))
    put(img, 17, 4, col("steel", 5))
    put(img, 17, 5, col("yellow", 3))
    put(img, 17, 7, col("steel", 4))
    put(img, 17, 8, col("yellow", 2))
    put(img, 17, 10, col("steel", 4))
    put(img, 17, 11, col("yellow", 1))
    put(img, 17, 12, col("yellow", 1))
    put(img, 17, 13, col("yellow", 0))

    # Two dark leather cinch straps wrapping the fat duffel (x=6..7 and x=12..13)
    for sx in (6, 12):
        hline(img, sx, sx + 1, 1, col("wood", 0))
        for y in range(2, 6):
            put(img, sx, y, col("wood", 5 if y <= 3 else 4))
            put(img, sx + 1, y, col("wood", 3))
        # Brass strap buckles on front
        put(img, sx, 6, col("yellow", 5))
        put(img, sx + 1, 6, col("yellow", 3))
        put(img, sx, 7, col("yellow", 3))
        put(img, sx + 1, 7, col("wood", 1))
        for y in range(8, 13):
            put(img, sx, y, col("wood", 2 if y <= 10 else 1))
            put(img, sx + 1, y, col("wood", 1 if y <= 10 else 0))
        hline(img, sx, sx + 1, 13, col("wood", 0))

    # Arched leather carry handle bridging between the two straps
    hline(img, 8, 11, 4, col("wood", 5))
    hline(img, 8, 11, 5, col("wood", 2))
    hline(img, 8, 11, 6, col("yellow", 1))  # Cast shadow under handle on ochre canvas

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-forked-pan-rest", (32, 32), draw_forked_pan_rest()),
        ("fa-camp-squeeze-box", (32, 32), draw_camp_squeeze_box()),
        ("fa-round-flap-duffel", (32, 16), draw_round_flap_duffel()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()