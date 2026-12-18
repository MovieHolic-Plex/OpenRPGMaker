import math
import os
import random
import sys
from pathlib import Path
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
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for cols in PAL.values()
    for rgba in cols
}


def put(px, w: int, h: int, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def hspan(px, w: int, h: int, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= y < h:
        for x in range(max(0, x0), min(w - 1, x1) + 1):
            px[x, y] = color


def draw_ochre_pigment_pastels() -> Image.Image:
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    red = PAL["red"]
    brick = PAL["brick"]
    ink = PAL["ink"]

    # Soft opaque contact shadows (shifted slightly down-right from top-left light)
    put(px, w, h, 2, 15, ink[1])
    hspan(px, w, h, 3, 22, 15, ink[0])
    put(px, w, h, 23, 15, ink[1])

    hspan(px, w, h, 26, 29, 15, ink[0])
    put(px, w, h, 30, 15, ink[1])
    put(px, w, h, 30, 14, ink[1])

    # Open flat wooden pastel box (x=1..23, y=1..14)
    # Outer material-dark outline (wood[1] on top-left lit edges, wood[0] on right/bottom)
    hspan(px, w, h, 1, 14, 1, wood[1])
    hspan(px, w, h, 15, 23, 1, wood[0])
    for y in range(2, 9):
        put(px, w, h, 1, y, wood[1])
    for y in range(9, 15):
        put(px, w, h, 1, y, wood[0])
    for y in range(2, 15):
        put(px, w, h, 23, y, wood[0])
    hspan(px, w, h, 1, 23, 14, wood[0])

    # Top plane of wooden box rim (back, left, right walls)
    hspan(px, w, h, 2, 3, 2, cedar[6])
    hspan(px, w, h, 4, 9, 2, cedar[5])
    hspan(px, w, h, 10, 16, 2, cedar[4])
    hspan(px, w, h, 17, 22, 2, cedar[3])

    for y in range(3, 6):
        put(px, w, h, 2, y, cedar[5])
        put(px, w, h, 22, y, cedar[3])
    for y in range(6, 9):
        put(px, w, h, 2, y, cedar[4])
        put(px, w, h, 22, y, cedar[2])

    # Recessed interior bed & divider shadows (x=3..21, y=3..8)
    for y in range(3, 5):
        hspan(px, w, h, 3, 21, y, wood[0])
    for y in range(5, 9):
        hspan(px, w, h, 3, 21, y, wood[1])

    # Four chunky pastel sticks lying side by side inside the open box
    # Alternating bright yellow, deep rust, warm ochre, and burnt terracotta-rust for high 1x contrast
    stick_specs = [
        (3, [yellow[0], yellow[1], yellow[2], yellow[3], yellow[4], yellow[5]]),
        (8, [red[0], red[1], red[2], red[3], red[4], red[5]]),
        (13, [orange[0], orange[1], orange[2], orange[3], orange[4], orange[5]]),
        (18, [brick[1], brick[2], brick[3], brick[4], brick[5], brick[6]]),
    ]

    for x0, sh in stick_specs:
        # Rounded back tip inside shaded tray recess (y=3)
        put(px, w, h, x0, 3, wood[0])
        put(px, w, h, x0 + 1, 3, sh[4])
        put(px, w, h, x0 + 2, 3, sh[3])
        put(px, w, h, x0 + 3, 3, wood[0])

        # Cylindrical chunky stick body (y=4..7)
        for y in range(4, 8):
            put(px, w, h, x0, y, sh[4])
            put(px, w, h, x0 + 1, y, sh[5] if y <= 6 else sh[4])
            put(px, w, h, x0 + 2, y, sh[4] if y == 5 else sh[3])
            put(px, w, h, x0 + 3, y, sh[2] if y <= 5 else sh[1])

        # Blunt front rim of each stick peeking above front wooden lip (y=8)
        put(px, w, h, x0, 8, sh[3])
        put(px, w, h, x0 + 1, 8, sh[5])
        put(px, w, h, x0 + 2, 8, sh[4])
        put(px, w, h, x0 + 3, 8, sh[1])

    # Front wooden box wall top bevel (y=9)
    hspan(px, w, h, 2, 9, 9, cedar[5])
    put(px, w, h, 10, 9, cedar[4])
    hspan(px, w, h, 14, 18, 9, cedar[4])
    hspan(px, w, h, 19, 22, 9, cedar[3])

    # Front face of flat wooden box (y=10..13) showing depth, grain, box-joints & brass catch
    hspan(px, w, h, 2, 10, 10, wood[6])
    hspan(px, w, h, 11, 17, 10, wood[5])
    hspan(px, w, h, 18, 22, 10, wood[4])

    hspan(px, w, h, 2, 13, 11, wood[5])
    hspan(px, w, h, 14, 22, 11, wood[4])

    hspan(px, w, h, 2, 11, 12, wood[4])
    hspan(px, w, h, 12, 22, 12, wood[3])

    hspan(px, w, h, 2, 9, 13, wood[3])
    hspan(px, w, h, 10, 22, 13, wood[2])

    # Wood grain streaks
    hspan(px, w, h, 6, 8, 11, wood[4])
    hspan(px, w, h, 15, 18, 12, wood[2])
    hspan(px, w, h, 5, 7, 13, wood[2])

    # Dovetail / finger-joint corner details
    put(px, w, h, 2, 10, wood[4])
    put(px, w, h, 3, 10, wood[5])
    put(px, w, h, 2, 11, wood[3])
    put(px, w, h, 3, 11, wood[2])
    put(px, w, h, 2, 12, wood[5])
    put(px, w, h, 3, 12, wood[4])
    put(px, w, h, 2, 13, wood[2])
    put(px, w, h, 3, 13, wood[1])

    put(px, w, h, 21, 10, wood[3])
    put(px, w, h, 22, 10, wood[2])
    put(px, w, h, 21, 11, wood[2])
    put(px, w, h, 22, 11, wood[1])
    put(px, w, h, 21, 12, wood[3])
    put(px, w, h, 22, 12, wood[2])
    put(px, w, h, 21, 13, wood[1])
    put(px, w, h, 22, 13, wood[1])

    # Small brass clasp centered on front face (x=11..13, y=9..11)
    put(px, w, h, 11, 9, yellow[5])
    put(px, w, h, 12, 9, yellow[4])
    put(px, w, h, 13, 9, yellow[2])
    put(px, w, h, 11, 10, yellow[4])
    put(px, w, h, 12, 10, yellow[3])
    put(px, w, h, 13, 10, yellow[1])
    put(px, w, h, 11, 11, yellow[2])
    put(px, w, h, 12, 11, yellow[1])
    put(px, w, h, 13, 11, wood[1])

    # One chunky ochre-yellow pastel stick lying outside the box on the right (x=25..30, y=5..14)
    # Material-matched dark outline (yellow[0])
    hspan(px, w, h, 26, 29, 5, yellow[0])
    for y in range(6, 14):
        put(px, w, h, 25, y, yellow[0])
        put(px, w, h, 30, y, yellow[0])
    hspan(px, w, h, 26, 29, 14, yellow[0])

    # Rounded back tip (y=6)
    put(px, w, h, 26, 6, yellow[4])
    put(px, w, h, 27, 6, yellow[5])
    put(px, w, h, 28, 6, yellow[3])
    put(px, w, h, 29, 6, yellow[2])

    # Cylindrical ochre-yellow barrel (y=7..10)
    for y in range(7, 11):
        put(px, w, h, 26, y, yellow[4])
        put(px, w, h, 27, y, yellow[5] if y <= 9 else yellow[4])
        put(px, w, h, 28, y, orange[3] if y in (8, 9) else yellow[3])
        put(px, w, h, 29, y, yellow[2] if y <= 8 else yellow[1])

    # Blunt oval front end facing forward (y=11..13)
    put(px, w, h, 26, 11, yellow[5])
    put(px, w, h, 27, 11, yellow[5])
    put(px, w, h, 28, 11, yellow[4])
    put(px, w, h, 29, 11, yellow[2])

    put(px, w, h, 26, 12, yellow[4])
    put(px, w, h, 27, 12, yellow[3])
    put(px, w, h, 28, 12, orange[3])
    put(px, w, h, 29, 12, yellow[1])

    put(px, w, h, 26, 13, yellow[2])
    put(px, w, h, 27, 13, yellow[3])
    put(px, w, h, 28, 13, yellow[2])
    put(px, w, h, 29, 13, yellow[1])

    return img


def draw_purple_cabbage_dye_pot() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    aka = PAL["aka"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    ink = PAL["ink"]
    rooftile = PAL["rooftile"]
    pink = PAL["pink"]
    white = PAL["white"]

    # 1. Soft elliptical ground contact shadow under the clay pot (shifted down-right)
    for y in range(27, 31):
        for x in range(5, 27):
            dx = (x - 15.8) / 9.8
            dy = (y - 28.6) / 2.1
            d2 = dx * dx + dy * dy
            if d2 <= 0.62:
                put(px, w, h, x, y, ink[0])
            elif d2 <= 1.0:
                put(px, w, h, x, y, ink[1])

    # 2. Big clay pot profile spans (monotonic hand-tuned spans for crisp silhouette)
    pot_spans = {
        3: (11, 19),
        4: (8, 22),
        5: (6, 24),
        6: (5, 25),
        7: (4, 26),
        8: (4, 26),
        9: (4, 26),
        10: (4, 26),
        11: (5, 25),
        12: (5, 25),
        13: (4, 26),
        14: (4, 26),
        15: (3, 27),
        16: (3, 27),
        17: (3, 27),
        18: (3, 27),
        19: (3, 27),
        20: (3, 27),
        21: (4, 26),
        22: (4, 26),
        23: (5, 25),
        24: (5, 25),
        25: (6, 24),
        26: (7, 23),
        27: (8, 22),
        28: (10, 20),
        29: (12, 18),
    }

    # Bottom edge of the front rolled clay rim across x
    def front_rim_bottom(x: int) -> int:
        adx = abs(x - 15)
        if adx <= 4:
            return 14
        if adx <= 7:
            return 13
        if adx <= 9:
            return 12
        return 11

    pot_mask = set()
    for y, (x0, x1) in pot_spans.items():
        for x in range(x0, x1 + 1):
            pot_mask.add((x, y))

    # Shade clay pot belly & neck (y=11..29) with top-left 3D lighting
    lx, ly, lz = -0.58, -0.54, 0.61
    for (x, y) in pot_mask:
        if y < 11:
            continue
        nx = (x - 15.0) / 12.5
        ny = (y - 19.0) / 10.8
        nz2 = max(0.06, 1.0 - min(0.94, nx * nx * 0.85 + ny * ny * 0.72))
        nz = math.sqrt(nz2)
        dot = nx * lx + ny * ly + nz * lz

        if dot > 0.74:
            idx = 6
        elif dot > 0.54:
            idx = 5
        elif dot > 0.30:
            idx = 4
        elif dot > 0.06:
            idx = 3
        elif dot > -0.18:
            idx = 2
        else:
            idx = 1

        # Specular earthenware sheen cluster on top-left belly
        if (x, y) in {(7, 16), (8, 16), (7, 17), (8, 17), (9, 17)}:
            idx = 7

        # Subtle reflected bounce light inside lower-right core shadow
        if x >= 21 and 20 <= y <= 25 and (x + 1, y) in pot_mask and (x, y + 1) in pot_mask:
            if idx == 1:
                idx = 2

        # Incised potter's shoulder groove curving across the upper belly
        t_groove = max(0.0, 1.0 - ((x - 15.0) / 12.2) ** 2)
        y_groove = int(round(15.3 + 2.1 * math.sqrt(t_groove)))
        if 5 <= x <= 25:
            if y == y_groove:
                idx = max(1, idx - 2)
            elif y == y_groove + 1 and x <= 18:
                idx = min(6, idx + 1)

        # Overhang cast shadow right underneath the rolled front rim
        rbot = front_rim_bottom(x)
        if y == rbot + 1:
            idx = 1 if x >= 15 else 2
        elif y == rbot + 2 and x >= 17:
            idx = max(1, idx - 1)

        # Grounded base foot ring shading
        if y >= 27:
            idx = max(1, idx - 1)

        put(px, w, h, x, y, aka[idx])

    # 3. Thick rolled clay rim torus (y=3..14)
    inner_mouth = {
        5: (10, 20),
        6: (8, 22),
        7: (7, 23),
        8: (6, 24),
        9: (6, 24),
        10: (7, 23),
        11: (8, 22),
        12: (11, 19),
    }
    mouth_mask = set()
    for y, (x0, x1) in inner_mouth.items():
        for x in range(x0, x1 + 1):
            mouth_mask.add((x, y))

    for (x, y) in pot_mask:
        rbot = front_rim_bottom(x)
        if y <= rbot and (x, y) not in mouth_mask:
            # Shade thick rolled rim from top-left
            if y <= 5:
                if x <= 13:
                    c = aka[6]
                elif x <= 19:
                    c = aka[5]
                else:
                    c = aka[4]
            elif y < rbot:
                if x <= 9:
                    c = aka[6]
                elif x <= 15:
                    c = aka[6] if y == rbot - 1 else aka[5]
                elif x <= 20:
                    c = aka[5]
                else:
                    c = aka[3]
            else:
                # Rounded lower lip edge of front rim
                if x <= 11:
                    c = aka[5]
                elif x <= 17:
                    c = aka[4]
                elif x <= 21:
                    c = aka[3]
                else:
                    c = aka[2]
            put(px, w, h, x, y, c)

    # Top-left rim highlights
    for hx, hy in [(9, 4), (10, 4), (11, 4), (7, 5), (8, 5), (8, 12), (9, 12), (10, 13), (11, 13)]:
        if (hx, hy) in pot_mask and (hx, hy) not in mouth_mask:
            put(px, w, h, hx, hy, aka[7])

    # Crisp outer material outline around the clay pot (aka[1] top-left, aka[0] right/bottom)
    for (x, y) in pot_mask:
        is_edge = any(
            (x + dx, y + dy) not in pot_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            if x + y <= 23 and y <= 19 and x <= 16:
                put(px, w, h, x, y, aka[1])
            else:
                put(px, w, h, x, y, aka[0])

    # 4. Inner clay wall above liquid level + deep purple dye liquid pool inside mouth
    for (x, y) in mouth_mask:
        # Inner clay wall visible along the upper/back arc (1-2px) before liquid starts
        is_back_wall = (y == 5) or (y == 6 and (x <= 9 or x >= 21))
        if is_back_wall:
            if (x, y - 1) not in mouth_mask and x <= 15:
                put(px, w, h, x, y, aka[1])
            elif x <= 13:
                put(px, w, h, x, y, aka[2])
            elif x <= 19:
                put(px, w, h, x, y, aka[3])
            else:
                put(px, w, h, x, y, aka[4])
        else:
            # Deep purple dye liquid seen from above at an angle
            dx = (x - 15.5) / 9.0
            dy = (y - 9.4) / 3.4
            dist = dx * dx + dy * dy
            if y == 6 or (y == 7 and (x <= 8 or x >= 22)) or x == 6:
                # Meniscus shadow below inner clay overhang
                put(px, w, h, x, y, ink[0] if x <= 14 else ink[1])
            elif dist < 0.35:
                put(px, w, h, x, y, rooftile[1])
            elif x >= 15 and y >= 9 and dist < 0.72:
                # Subtle deep plum-magenta glow where top-left light enters dye
                put(px, w, h, x, y, pink[0])
            elif dist < 0.78:
                put(px, w, h, x, y, ink[2] if (x + y) % 3 == 0 else rooftile[1])
            else:
                put(px, w, h, x, y, ink[1])

    # Inner rim liquid line & front inner rim edge separation
    for x in range(11, 20):
        if (x, 12) in mouth_mask:
            put(px, w, h, x, 12, ink[1] if x >= 15 else ink[0])

    # Subtle purple dye surface ripples
    for rx, ry, rc in [
        (7, 9, white[0]),
        (8, 11, pink[1]),
        (14, 11, pink[1]),
        (15, 11, white[0]),
        (22, 9, pink[1]),
    ]:
        if (rx, ry) in mouth_mask:
            put(px, w, h, rx, ry, rc)

    # 5. Floating crinkled purple cabbage leaves inside the dye pool (with pale veins)
    # Leaf A: broad crinkled cabbage leaf floating on left-center (x=8..13, y=7..10)
    leaf_a = [
        (9, 7, pink[3]), (10, 7, pink[2]), (11, 7, pink[3]),
        (8, 8, pink[3]), (9, 8, pink[2]), (10, 8, pink[5]), (11, 8, pink[4]), (12, 8, pink[2]), (13, 8, pink[1]),
        (8, 9, pink[2]), (9, 9, pink[5]), (10, 9, pink[2]), (11, 9, pink[4]), (12, 9, pink[2]), (13, 9, pink[1]),
        (9, 10, pink[1]), (10, 10, pink[2]), (11, 10, pink[1]), (12, 10, ink[0]),
    ]
    for lx_p, ly_p, lc in leaf_a:
        put(px, w, h, lx_p, ly_p, lc)

    # Leaf B: curled purple cabbage leaf floating on lower-right (x=16..21, y=10..12)
    leaf_b = [
        (17, 10, pink[2]), (18, 10, pink[3]), (19, 10, pink[3]), (20, 10, pink[2]),
        (16, 11, pink[2]), (17, 11, pink[4]), (18, 11, pink[5]), (19, 11, pink[2]), (20, 11, pink[4]), (21, 11, pink[1]),
        (17, 12, pink[1]), (18, 12, pink[1]), (19, 12, pink[0]),
    ]
    for lx_p, ly_p, lc in leaf_b:
        put(px, w, h, lx_p, ly_p, lc)

    # Leaf C: smaller half-submerged cabbage piece near back-center (x=13..15, y=6..7)
    leaf_c = [
        (13, 6, pink[2]), (14, 6, pink[3]),
        (13, 7, pink[1]), (14, 7, pink[4]), (15, 7, pink[2]),
    ]
    for lx_p, ly_p, lc in leaf_c:
        put(px, w, h, lx_p, ly_p, lc)

    # 6. Wooden stirring stick leaning on the upper-right rim (2:1 clean diagonal)
    # Cast shadow & tiny dye smudge on the clay rim beneath the stick
    put(px, w, h, 21, 7, rooftile[1])
    put(px, w, h, 22, 6, pink[1])
    put(px, w, h, 23, 6, aka[1])
    put(px, w, h, 24, 6, aka[1])
    put(px, w, h, 25, 5, aka[1])

    # Liquid meniscus wrapping around the submerged end of the stick (x=15..18, y=9)
    put(px, w, h, 15, 9, pink[3])
    put(px, w, h, 16, 9, pink[2])
    put(px, w, h, 17, 9, pink[2])
    put(px, w, h, 18, 9, white[0])

    # Dye-stained wet lower section emerging from purple liquid (y=7..8)
    put(px, w, h, 15, 8, ink[0])
    put(px, w, h, 16, 8, pink[2])
    put(px, w, h, 17, 8, pink[1])
    put(px, w, h, 18, 8, pink[0])

    put(px, w, h, 17, 7, wood[1])
    put(px, w, h, 18, 7, pink[3])
    put(px, w, h, 19, 7, pink[1])
    put(px, w, h, 20, 7, wood[0])

    # Wooden shaft leaning across the clay rim and extending out top-right (y=1..6)
    stick_pixels = [
        (19, 6, wood[1]), (20, 6, cedar[5]), (21, 6, wood[4]), (22, 6, wood[0]),
        (21, 5, wood[1]), (22, 5, cedar[6]), (23, 5, cedar[4]), (24, 5, wood[0]),
        (23, 4, wood[1]), (24, 4, cedar[6]), (25, 4, cedar[4]), (26, 4, wood[0]),
        (25, 3, wood[1]), (26, 3, cedar[6]), (27, 3, cedar[4]), (28, 3, wood[2]), (29, 3, wood[0]),
        (27, 2, wood[1]), (28, 2, cedar[5]), (29, 2, cedar[3]), (30, 2, wood[0]),
        (28, 1, wood[1]), (29, 1, wood[0]),
    ]
    for sx, sy, sc in stick_pixels:
        put(px, w, h, sx, sy, sc)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-ochre-pigment-pastels", (32, 16), draw_ochre_pigment_pastels()),
        ("fa-purple-cabbage-dye-pot", (32, 32), draw_purple_cabbage_dye_pot()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()