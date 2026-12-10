import math
import os
import pathlib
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
    (rgba[0], rgba[1], rgba[2]) for shades in RAMPS.values() for rgba in shades
}


class PixelCanvas:
    def __init__(self, width: int, height: int):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def put(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.put(x, y, color)

    def vline(self, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.put(x, y, color)

    def rect(self, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
        self.draw.rectangle([x1, y1, x2, y2], fill=color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def draw_whale_statue() -> Image.Image:
    c = PixelCanvas(48, 32)
    conc = RAMPS["concrete"]
    pave = RAMPS["pavement"]
    ink = RAMPS["ink"]
    tile = RAMPS["tile"]
    kaw = RAMPS["kawara"]

    # 1. Soft opaque contact shadow under rectangular plinth
    c.hline(5, 44, 30, ink[0])
    c.put(4, 30, pave[0])
    c.put(45, 30, pave[0])
    c.vline(44, 27, 29, pave[0])
    c.put(45, 29, pave[0])

    # 2. Rectangular stone plinth in 3/4 top-down view
    # Top plane (y = 18..23, x = 4..42)
    c.hline(5, 41, 18, conc[0])
    for y in range(19, 24):
        c.put(4, y, conc[0])
        c.put(42, y, conc[0])
        for x in range(5, 42):
            if y == 19 and x < 26:
                c.put(x, y, conc[5])
            elif x < 20:
                c.put(x, y, conc[4])
            elif x < 34:
                c.put(x, y, conc[3])
            else:
                c.put(x, y, conc[2])
        c.put(5, y, conc[5] if y < 23 else conc[6])

    # Plinth top-front bevel (y = 23)
    for x in range(5, 42):
        c.put(x, 23, conc[5] if x < 24 else (conc[4] if x < 36 else conc[3]))

    # Plinth front face (y = 24..27, x = 4..42)
    for y in range(24, 28):
        c.put(4, y, conc[0])
        c.put(42, y, conc[0])
        for x in range(5, 42):
            if y == 24:
                c.put(x, y, conc[1])
            else:
                c.put(x, y, conc[2] if x < 25 else conc[1])
        c.put(5, y, conc[3] if y > 24 else conc[2])

    # Recessed front carved panels on plinth
    for px1, px2 in ((7, 21), (25, 39)):
        c.hline(px1, px2, 25, conc[0])
        c.hline(px1, px2, 26, conc[1] if px1 < 20 else pave[1])
        c.hline(px1, px2, 27, conc[3] if px1 < 20 else conc[2])
        c.put(px1, 26, conc[0])
        c.put(px2, 26, conc[2])

    # Plinth stepped base foot molding (y = 28..29, x = 3..43)
    c.put(3, 28, conc[0])
    c.put(43, 28, conc[0])
    for x in range(4, 43):
        c.put(x, 28, conc[4] if x < 22 else (conc[3] if x < 36 else conc[2]))
    c.hline(3, 43, 29, conc[0])

    # Stone surface texture specks on plinth
    for sx, sy, col in (
        (36, 20, conc[1]), (39, 21, conc[3]), (33, 22, conc[2]),
        (11, 26, conc[2]), (16, 26, conc[0]), (31, 26, conc[0]), (36, 26, conc[2]),
    ):
        c.put(sx, sy, col)

    # Whale cast shadow on plinth top & front edge
    for y, (sx1, sx2) in {
        19: (10, 34),
        20: (9, 36),
        21: (8, 35),
        22: (8, 32),
        23: (9, 27),
    }.items():
        for x in range(sx1, sx2 + 1):
            c.put(x, y, pave[1] if x > 26 else conc[1])
    c.hline(10, 24, 24, conc[0])

    # 3. Blue-gray granite whale silhouette mask
    whale_mask: set[tuple[int, int]] = set()

    # Left/rear tail fluke curling high
    left_fluke_spans = {
        2: (29, 32),
        3: (28, 34),
        4: (29, 35),
        5: (31, 37),
        6: (33, 38),
    }
    for y, (x1, x2) in left_fluke_spans.items():
        for x in range(x1, x2 + 1):
            whale_mask.add((x, y))

    # Right/front tail fluke in 3/4 view (distinct V-notch at x = 36..38, y = 3..4)
    right_fluke_spans = {
        4: (39, 42),
        5: (37, 44),
        6: (36, 45),
        7: (35, 45),
        8: (35, 43),
        9: (35, 40),
    }
    for y, (x1, x2) in right_fluke_spans.items():
        for x in range(x1, x2 + 1):
            whale_mask.add((x, y))

    # Curling tail peduncle rising behind
    peduncle_spans = {
        7: (35, 40),
        8: (35, 40),
        9: (34, 40),
        10: (34, 40),
        11: (34, 40),
        12: (33, 40),
        13: (32, 40),
        14: (30, 39),
    }
    for y, (x1, x2) in peduncle_spans.items():
        for x in range(x1, x2 + 1):
            whale_mask.add((x, y))

    # Broad arched whale back & head nearly touching plinth front at y = 23
    body_spans = {
        10: (13, 23),
        11: (10, 26),
        12: (9, 28),
        13: (8, 30),
        14: (7, 34),
        15: (7, 39),
        16: (6, 38),
        17: (6, 37),
        18: (6, 36),
        19: (6, 34),
        20: (7, 32),
        21: (7, 29),
        22: (8, 26),
        23: (10, 24),
    }
    for y, (x1, x2) in body_spans.items():
        for x in range(x1, x2 + 1):
            whale_mask.add((x, y))

    # Small carved dorsal hump on rear back
    for x in range(26, 29):
        whale_mask.add((x, 10))

    # Shade interior & outline of whale
    for (x, y) in whale_mask:
        is_edge = any(
            (x + dx, y + dy) not in whale_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            c.put(x, y, tile[0])
            continue

        # Fluke top plane shading (y <= 8)
        if y <= 8:
            if y <= 4 or (y == 5 and x < 42):
                col = tile[6] if x < 34 or (39 <= x <= 41 and y == 5) else tile[5]
            elif y <= 6:
                col = tile[5] if x < 41 else tile[4]
            else:
                col = tile[2] if x > 38 else tile[3]
            c.put(x, y, col)
            continue

        # Curling tail stem shading (x >= 32 and y <= 18)
        if x >= 32 and y <= 18:
            if x <= 35:
                col = tile[5] if y <= 13 else tile[4]
            elif x <= 37:
                col = tile[3] if y <= 14 else tile[2]
            else:
                col = tile[1] if y >= 12 else tile[2]
            c.put(x, y, col)
            continue

        # Main broad head & back 3/4 top-down volume
        if y <= 12:
            col = tile[6] if 12 <= x <= 20 else tile[5]
        elif y <= 14:
            col = tile[5] if x <= 23 else tile[4]
        elif y <= 16:
            col = tile[4] if x <= 25 else tile[3]
        elif y <= 18:
            col = tile[3] if x <= 24 else tile[2]
        elif y <= 20:
            col = tile[2] if x <= 26 else tile[1]
        else:
            col = tile[1] if x >= 18 else tile[2]

        # Extra top-left brow gleam on rounded snout
        if 8 <= x <= 14 and 13 <= y <= 15:
            col = tile[5]
        if 11 <= x <= 17 and y == 11:
            col = tile[6]

        c.put(x, y, col)

    # Clean top-left rim highlights just inside outline on flukes & brow
    c.hline(30, 33, 3, tile[6])
    c.put(29, 4, tile[6])
    c.hline(39, 42, 5, tile[6])
    c.put(43, 6, tile[5])
    c.put(35, 6, tile[4])  # Fluke central keel
    c.put(36, 7, tile[3])

    # Carved blowhole on top plane of head
    c.put(15, 11, tile[2])
    c.put(16, 11, tile[2])
    c.put(15, 12, tile[6])

    # Curved whale mouth seam & lower jaw lip
    mouth_pts = [
        (7, 19), (8, 19), (9, 19), (10, 18), (11, 18),
        (12, 18), (13, 18), (14, 19), (15, 19), (16, 20),
    ]
    for mx, my in mouth_pts:
        c.put(mx, my, tile[0])
    for mx, my in ((8, 20), (9, 20), (10, 19), (11, 19), (12, 19)):
        c.put(mx, my, tile[4])

    # Ventral throat pleats along front chin/chest
    for gx in (9, 11, 13, 15):
        c.put(gx, 21, tile[1])
        c.put(gx + 1, 21, tile[3])
        c.put(gx + 1, 22, tile[1])

    # Carved granite eye & brow ridge
    c.put(16, 17, tile[5])
    c.put(17, 17, tile[4])
    c.put(17, 18, tile[0])

    # Sculpted pectoral flipper resting over front-center of plinth (x = 19..26, y = 19..23)
    c.hline(20, 24, 19, tile[5])
    c.hline(19, 25, 20, tile[4])
    c.hline(19, 26, 21, tile[3])
    c.hline(20, 26, 22, tile[2])
    c.put(18, 20, tile[1])
    c.put(18, 21, tile[0])
    c.put(19, 22, tile[0])
    c.hline(20, 25, 23, tile[0])
    c.put(26, 22, tile[0])
    c.put(26, 20, tile[1])

    # Deterministic granite mineral speckles
    rng = random.Random(101)
    speckle_candidates = [
        (12, 13), (18, 12), (22, 13), (14, 15), (20, 15), (25, 14),
        (11, 16), (23, 17), (28, 16), (31, 16), (34, 13), (36, 10),
        (32, 4), (41, 6), (27, 18), (16, 14),
    ]
    for sx, sy in speckle_candidates:
        cur = c.get(sx, sy)
        if cur == tile[5]:
            c.put(sx, sy, kaw[6] if rng.random() < 0.5 else tile[6])
        elif cur == tile[4]:
            c.put(sx, sy, kaw[4] if rng.random() < 0.5 else kaw[5])
        elif cur == tile[3]:
            c.put(sx, sy, kaw[3])

    return c.img


def draw_wheat_bell() -> Image.Image:
    c = PixelCanvas(32, 32)
    dw = RAMPS["darkwood"]
    wood = RAMPS["wood"]
    ink = RAMPS["ink"]
    cha = RAMPS["cha"]
    yel = RAMPS["yellow"]
    straw = RAMPS["straw"]

    # 1. Soft opaque contact shadow
    c.hline(4, 28, 30, dw[0])
    c.put(3, 30, ink[0])
    c.put(29, 30, ink[0])
    c.vline(29, 26, 29, ink[0])

    # 2. Dark wood block in 3/4 top-down view (x = 3..28, y = 17..29)
    # Top plane (y = 17..23)
    c.hline(5, 26, 17, dw[0])
    c.put(4, 18, dw[0])
    c.put(27, 18, dw[0])
    for y in range(18, 24):
        x_left = 4 if y == 18 else 3
        x_right = 27 if y == 18 else 28
        c.put(x_left, y, dw[0])
        c.put(x_right, y, dw[0])
        for x in range(x_left + 1, x_right):
            base = dw[4] if (x < 14 and y <= 20) else dw[3]
            if (y == 19 and x in (6, 7, 23, 24)) or (y == 21 and x in (5, 25)):
                base = dw[2]
            c.put(x, y, base)
        if y >= 19:
            c.put(4, y, dw[5] if y < 23 else wood[4])

    # Top-front wood bevel (y = 23)
    for x in range(4, 28):
        c.put(x, 23, dw[5] if x < 15 else (dw[4] if x < 23 else dw[3]))

    # Front face of dark wood block (y = 24..29, x = 3..28)
    for y in range(24, 29):
        c.put(3, y, dw[0])
        c.put(28, y, dw[0])
        for x in range(4, 28):
            if y == 24:
                col = dw[1]
            elif x < 16:
                col = dw[2]
            elif x < 23:
                col = dw[1] if y >= 27 else dw[2]
            else:
                col = dw[1]
            c.put(x, y, col)
        c.put(4, y, dw[3] if y < 28 else dw[2])

    # Wood grain highlights & joinery notches on front face
    c.hline(6, 13, 26, dw[3])
    c.hline(15, 21, 27, dw[3])
    c.hline(8, 15, 28, dw[1])
    c.vline(5, 25, 28, dw[1])
    c.vline(26, 25, 28, dw[0])
    c.hline(3, 28, 29, dw[0])

    # Cast shadow under bell mouth on wood block top
    for x in range(5, 27):
        c.put(x, 22, dw[1])
        c.put(x, 23, dw[1] if x < 10 else dw[0])
    c.hline(12, 21, 24, dw[0])

    # 3. Broad bronze bell body resting mouth-down (x = 5..26, y = 8..21)
    bell_spans = {
        8: (11, 20),
        9: (9, 22),
        10: (8, 23),
        11: (8, 23),
        12: (8, 23),
        13: (8, 23),
        14: (7, 24),
        15: (7, 24),
        16: (7, 24),
        17: (6, 25),
        18: (6, 25),
        19: (5, 26),
        20: (5, 26),
    }

    for y, (x1, x2) in bell_spans.items():
        c.put(x1, y, cha[0])
        c.put(x2, y, cha[0])
        if y == 8:
            for x in range(x1 + 1, x2):
                c.put(x, y, cha[0])
            continue

        width = max(1, x2 - x1 - 2)
        for x in range(x1 + 1, x2):
            t = (x - (x1 + 1)) / width
            # 3/4 Top crown plane of the bell (y = 9..12)
            if y <= 12:
                if y == 9:
                    col = cha[6] if t < 0.45 else (cha[5] if t < 0.75 else cha[3])
                elif y in (10, 11):
                    # Recessed inner crown plate
                    if 11 <= x <= 20:
                        col = cha[5] if t < 0.45 else (cha[4] if t < 0.75 else cha[2])
                    else:
                        col = cha[6] if t < 0.4 else cha[4]
                else:
                    # Front shoulder ridge of crown
                    col = cha[7] if 0.12 <= t <= 0.42 else (cha[6] if t < 0.65 else cha[4])
                c.put(x, y, col)
            else:
                # Cylindrical/conical bronze shading
                if t < 0.12:
                    col = cha[4]
                elif t < 0.30:
                    col = cha[7] if (0.16 <= t <= 0.24 and y <= 18) else cha[6]
                elif t < 0.50:
                    col = cha[5]
                elif t < 0.68:
                    col = cha[4]
                elif t < 0.86:
                    col = cha[2] if t < 0.78 else cha[1]
                else:
                    col = cha[3]  # subtle warm reflected light on far right
                c.put(x, y, col)

    # Engraved 3/4 curved bronze shoulder & waist band (curving down 1px in center)
    for x in range(8, 24):
        by = 16 if 11 <= x <= 20 else 15
        c.put(x, by, cha[2] if x < 18 else cha[1])
        if x in (10, 13, 16, 19, 21):
            c.put(x, by + 1, cha[7] if x < 15 else (cha[5] if x < 20 else cha[3]))

    # 4. Scalloped gold lip facing forward (symmetric 5 lobes across x = 4..27)
    # Map each x in 4..27 to (y_top, y_bottom, lobe_id)
    scallop_cols: dict[int, tuple[int, int, int]] = {
        4: (19, 21, 0), 5: (19, 22, 0), 6: (19, 22, 0), 7: (19, 21, 0),
        8: (18, 20, -1),
        9: (19, 22, 1), 10: (20, 23, 1), 11: (20, 23, 1), 12: (19, 22, 1),
        13: (19, 21, -1),
        14: (20, 23, 2), 15: (20, 23, 2), 16: (20, 23, 2), 17: (20, 23, 2),
        18: (19, 21, -1),
        19: (19, 22, 3), 20: (20, 23, 3), 21: (20, 23, 3), 22: (19, 22, 3),
        23: (18, 20, -1),
        24: (19, 21, 4), 25: (19, 22, 4), 26: (19, 22, 4), 27: (19, 21, 4),
    }

    for x, (yt, yb, lobe) in scallop_cols.items():
        # Outer edges at x = 4 and x = 27
        if x in (4, 27):
            for y in range(yt, yb + 1):
                c.put(x, y, yel[0])
            continue

        c.put(x, yt, yel[1] if x < 20 else yel[0])
        c.put(x, yb, yel[0])
        for y in range(yt + 1, yb):
            if lobe == -1:
                col = yel[2] if x < 18 else yel[1]
            elif lobe == 0:
                col = yel[4] if x == 5 else yel[3]
            elif lobe == 1:
                col = yel[5] if (x == 10 and y == yt + 1) else (yel[4] if x <= 11 else yel[3])
            elif lobe == 2:
                col = yel[5] if (x in (14, 15) and y == yt + 1) else (yel[4] if x <= 16 else yel[3])
            elif lobe == 3:
                col = yel[4] if (x == 20 and y == yt + 1) else (yel[3] if x <= 21 else yel[2])
            else:
                col = yel[2] if x == 25 else yel[1]
            c.put(x, y, col)

    # 5. Wheat-sheaf handle rising from crown (x = 7..24, y = 1..10)
    # Shadow at handle base on crown
    c.hline(11, 13, 10, cha[1])
    c.hline(18, 20, 10, cha[1])

    # Twin bundled stalk pillars rising from crown (leaving handle opening at x = 14..17, y = 7..8)
    for y in range(6, 10):
        # Left stalk pillar
        c.put(11, y, yel[0])
        c.put(12, y, yel[4] if y < 9 else yel[3])
        c.put(13, y, yel[3] if y < 8 else yel[1])
        # Right stalk pillar
        c.put(18, y, yel[1])
        c.put(19, y, yel[3] if y < 9 else yel[2])
        c.put(20, y, yel[0])

    # Dark outline around inner handle loop (x = 14..17, y = 7..8)
    c.hline(14, 17, 6, yel[0])
    c.hline(14, 17, 9, cha[2])
    for hx in range(14, 18):
        c.put(hx, 7, cha[1])
        c.put(hx, 8, cha[2] if hx < 16 else cha[1])

    # Bound golden sheaf waist & central bridge (x = 12..19, y = 3..5)
    for y in range(3, 6):
        for x in range(12, 20):
            c.put(x, y, yel[3])
    # Central binding cord wrap (x = 14..17, y = 3..5)
    c.vline(14, 3, 5, yel[1])
    c.vline(15, 3, 5, yel[5])
    c.vline(16, 3, 5, yel[4])
    c.vline(17, 3, 5, yel[1])
    c.hline(13, 18, 2, yel[0])

    # Fanning golden wheat ears & kernels arching left, center, and right
    # Left wheat head cluster (x = 7..13, y = 1..6)
    left_ears_outline = [
        (10, 1), (11, 1), (12, 1),
        (8, 2), (9, 2), (7, 3), (7, 4), (8, 5), (9, 6), (10, 6),
    ]
    for ox, oy in left_ears_outline:
        c.put(ox, oy, straw[0] if ox < 9 else yel[0])

    left_kernels = [
        (10, 2, yel[5]), (11, 2, yel[5]), (12, 2, yel[4]),
        (9, 3, yel[5]), (10, 3, straw[4]), (11, 3, yel[5]), (12, 3, yel[3]),
        (8, 4, yel[4]), (9, 4, yel[5]), (10, 4, yel[3]), (11, 4, yel[4]),
        (9, 5, straw[4]), (10, 5, yel[4]), (11, 5, yel[2]),
    ]
    for kx, ky, col in left_kernels:
        c.put(kx, ky, col)

    # Right wheat head cluster (x = 18..24, y = 1..6)
    right_ears_outline = [
        (19, 1), (20, 1), (21, 1),
        (22, 2), (23, 2), (24, 3), (24, 4), (23, 5), (22, 6), (21, 6),
    ]
    for ox, oy in right_ears_outline:
        c.put(ox, oy, straw[0] if ox > 22 else yel[0])

    right_kernels = [
        (19, 2, yel[4]), (20, 2, yel[4]), (21, 2, yel[3]),
        (19, 3, yel[2]), (20, 3, yel[4]), (21, 3, straw[3]), (22, 3, yel[3]),
        (20, 4, yel[3]), (21, 4, yel[2]), (22, 4, yel[4]), (23, 4, yel[2]),
        (20, 5, yel[1]), (21, 5, yel[3]), (22, 5, straw[3]),
    ]
    for kx, ky, col in right_kernels:
        c.put(kx, ky, col)

    # Center crown wheat tips (y = 1..2, x = 14..17)
    c.hline(14, 17, 1, yel[0])
    c.put(14, 2, yel[5])
    c.put(15, 2, straw[5])
    c.put(16, 2, yel[4])
    c.put(17, 2, yel[3])

    return c.img


def draw_petal_pew() -> Image.Image:
    c = PixelCanvas(48, 32)
    wood = RAMPS["wood"]
    dw = RAMPS["darkwood"]
    ink = RAMPS["ink"]
    pink = RAMPS["pink"]
    roof = RAMPS["rooftile"]
    cream = RAMPS["cream"]
    kin = RAMPS["kinari"]
    white = RAMPS["white"]

    # 1. Soft opaque contact shadow under slab feet and pew span
    c.hline(6, 15, 30, dw[0])
    c.put(5, 30, ink[0])
    c.hline(33, 42, 30, dw[0])
    c.put(43, 30, ink[0])
    c.vline(42, 27, 29, ink[0])
    c.hline(16, 32, 29, ink[0])

    # 2. Two solid walnut slab feet in 3/4 view (y = 24..29)
    # Left slab foot: front face x = 6..12, 3/4 inner depth side x = 13..14
    for y in range(24, 29):
        c.put(6, y, wood[0])
        c.put(7, y, wood[5] if y < 28 else wood[4])
        c.put(8, y, wood[4])
        c.put(9, y, wood[3] if y % 2 == 0 else wood[4])
        c.put(10, y, wood[3])
        c.put(11, y, wood[4] if y < 27 else wood[3])
        c.put(12, y, wood[2])
        # Visible inner depth slab wall
        c.put(13, y, wood[1])
        c.put(14, y, wood[0])
    c.hline(6, 14, 29, wood[0])

    # Right slab foot: inner depth bevel x = 33..34, front face x = 35..41
    for y in range(24, 29):
        c.put(33, y, wood[0])
        c.put(34, y, wood[2] if y < 27 else wood[1])
        c.put(35, y, wood[4] if y < 28 else wood[3])
        c.put(36, y, wood[3])
        c.put(37, y, wood[2] if y % 2 == 0 else wood[3])
        c.put(38, y, wood[2])
        c.put(39, y, wood[2])
        c.put(40, y, wood[1])
        c.put(41, y, wood[0])
    c.hline(33, 41, 29, wood[0])

    # Recessed walnut stretcher rail under seat between the two slab feet
    c.hline(15, 32, 24, wood[1])
    c.hline(15, 32, 25, wood[0])

    # 3. Walnut seat apron rail & short sculpted walnut side arms
    # Seat rail (x = 5..42, y = 22..23)
    c.put(5, 22, wood[0])
    c.put(42, 22, wood[0])
    c.put(5, 23, wood[0])
    c.put(42, 23, wood[0])
    for x in range(6, 42):
        c.put(x, 22, wood[5] if x < 24 else (wood[4] if x < 36 else wood[3]))
        c.put(x, 23, wood[3] if x < 22 else (wood[2] if x < 36 else wood[1]))
    c.hline(6, 41, 24, wood[0])  # crisp separation over slab feet & stretcher
    # Restore top inner continuity of feet below rail shadow line
    c.hline(7, 12, 24, wood[2])
    c.hline(35, 40, 24, wood[1])

    # Walnut upper back support rail tips peeking behind outer petals (y = 11..14)
    for y in range(11, 15):
        c.put(4, y, wood[0])
        c.put(5, y, wood[5] if y == 11 else wood[4])
        c.put(42, y, wood[3] if y == 11 else wood[2])
        c.put(43, y, wood[0])
    c.put(5, 10, wood[0])
    c.put(42, 10, wood[0])

    # Walnut 3/4 low side arms framing the plum seat (left x = 4..7, right x = 40..43, y = 14..21)
    for y in range(14, 22):
        # Left arm: top plane y = 14..17, front scroll face y = 18..21
        c.put(4, y, wood[0])
        c.put(7, y, wood[0] if y >= 17 else wood[2])
        if y == 14:
            c.put(5, y, wood[6])
            c.put(6, y, wood[5])
        elif y <= 17:
            c.put(5, y, wood[5])
            c.put(6, y, wood[4])
        else:
            c.put(5, y, wood[4] if y < 21 else wood[2])
            c.put(6, y, wood[3] if y < 21 else wood[1])

        # Right arm: top plane y = 14..17, front scroll face y = 18..21
        c.put(40, y, wood[0] if y >= 17 else wood[2])
        c.put(43, y, wood[0])
        if y == 14:
            c.put(41, y, wood[5])
            c.put(42, y, wood[4])
        elif y <= 17:
            c.put(41, y, wood[4])
            c.put(42, y, wood[3])
        else:
            c.put(41, y, wood[3] if y < 21 else wood[1])
            c.put(42, y, wood[2] if y < 21 else wood[1])

    # 4. Plum-colored upholstered seat in 3/4 view (x = 7..40, y = 15..21)
    # Top plane y = 15..19, rounded front cushion bolster y = 20..21
    for y in range(15, 22):
        c.put(7, y, pink[0])
        c.put(40, y, pink[0])
        for x in range(8, 40):
            if y == 15:
                col = pink[0]
            elif y == 16:
                col = roof[1] if x > 28 else pink[1]
            elif y in (17, 18):
                col = pink[2] if x < 28 else pink[1]
            elif y == 19:
                # Top-front bevel catching top-left light
                if x < 18:
                    col = pink[4] if 10 <= x <= 15 else pink[3]
                elif x < 31:
                    col = pink[3] if x < 25 else pink[2]
                else:
                    col = pink[1]
            elif y == 20:
                col = pink[2] if x < 24 else (pink[1] if x < 34 else roof[1])
            else:
                col = roof[1] if x < 26 else pink[0]
            c.put(x, y, col)

    # Tufted upholstery dimples on 3/4 plum seat top plane
    for tx in (14, 24, 33):
        c.put(tx, 17, pink[0])
        c.put(tx - 1, 17, pink[1])
        c.put(tx + 1, 17, pink[1])
        c.put(tx, 18, pink[3] if tx < 30 else pink[2])

    # 5. Three overlapping ivory magnolia petals forming the high back
    # Helper to draw a sculpted 3/4 obovate magnolia petal
    def draw_petal(spans: dict[int, tuple[int, int]], cx: int, is_right: bool, is_center: bool) -> None:
        y_min = min(spans.keys())
        y_max = max(spans.keys())
        for y, (x1, x2) in spans.items():
            c.put(x1, y, cream[0])
            c.put(x2, y, cream[0])
            if y == y_min:
                for x in range(x1 + 1, x2):
                    c.put(x, y, cream[0])
                continue

            for x in range(x1 + 1, x2):
                # Thick 2px top 3/4 rim plane of waxy magnolia petal
                if y <= y_min + 2:
                    if x <= cx:
                        col = white[6] if (is_center or not is_right) else cream[6]
                    else:
                        col = cream[6] if y == y_min + 1 else cream[5]
                    c.put(x, y, col)
                    continue

                # Concave front face with top-left light & subtle warm magnolia base blush
                rel = x - cx
                if y >= y_max - 1:
                    col = kin[2] if rel > 2 else (kin[3] if abs(rel) <= 2 else cream[3])
                elif y == y_max - 2:
                    col = cream[3] if rel > 3 else (kin[4] if abs(rel) <= 2 else cream[4])
                else:
                    if x == x1 + 1:
                        # Left inner rim catches top-left edge highlight
                        col = white[6] if is_center else cream[6]
                    elif x >= x2 - 2:
                        # Right outer turn falls into shadow
                        col = cream[2] if (x == x2 - 1 and is_right) else cream[3]
                    elif rel < -1:
                        # Concave cup gentle inner shadow on left half
                        col = cream[4] if not is_right else cream[3]
                    elif rel == 0:
                        # Sculpted central midrib groove
                        col = cream[3] if y > y_min + 4 else cream[4]
                    elif rel == 1:
                        # Midrib highlight ridge
                        col = white[6] if (is_center and y < y_max - 3) else cream[6]
                    else:
                        # Illuminated right-center belly of concave cup
                        col = cream[6] if (is_center and rel <= 3 and y <= 9) else cream[5]
                c.put(x, y, col)

        # Bottom seam tucked cleanly into plum seat cushion
        bx1, bx2 = spans[y_max]
        c.hline(bx1, bx2, y_max, cream[0])

    left_petal_spans = {
        3: (10, 16),
        4: (8, 18),
        5: (7, 19),
        6: (6, 20),
        7: (6, 20),
        8: (6, 20),
        9: (6, 20),
        10: (6, 20),
        11: (7, 19),
        12: (7, 19),
        13: (8, 19),
        14: (8, 19),
        15: (9, 18),
    }

    right_petal_spans = {
        y: (47 - x2, 47 - x1) for y, (x1, x2) in left_petal_spans.items()
    }

    center_petal_spans = {
        1: (22, 25),
        2: (19, 28),
        3: (17, 30),
        4: (16, 31),
        5: (16, 31),
        6: (16, 31),
        7: (16, 31),
        8: (16, 31),
        9: (16, 31),
        10: (16, 31),
        11: (17, 30),
        12: (17, 30),
        13: (18, 29),
        14: (18, 29),
        15: (19, 28),
    }

    # Draw outer left and right petals first
    draw_petal(left_petal_spans, cx=13, is_right=False, is_center=False)
    draw_petal(right_petal_spans, cx=34, is_right=True, is_center=False)

    # Cast top-left light overlap shadow from center petal onto right petal
    for y in range(4, 15):
        cx2 = center_petal_spans[y][1]
        rx2 = right_petal_spans[y][1]
        if cx2 + 1 < rx2:
            c.put(cx2 + 1, y, cream[1])
        if cx2 + 2 < rx2:
            c.put(cx2 + 2, y, cream[2])

    # Subtle ambient tuck shading on left petal next to center petal overlap
    for y in range(5, 15):
        cx1 = center_petal_spans[y][0]
        if cx1 - 1 > left_petal_spans[y][0]:
            c.put(cx1 - 1, y, cream[3])

    # Draw overlapping center hero magnolia petal in front
    draw_petal(center_petal_spans, cx=23, is_right=False, is_center=True)

    # Delicate lateral petal vein accents on center petal
    for vx, vy in ((20, 7), (21, 8), (27, 7), (26, 8), (20, 10), (21, 11), (27, 10), (26, 11)):
        c.put(vx, vy, cream[4])

    return c.img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-temple-whale-statue", (48, 32), draw_whale_statue()),
        ("fa-temple-wheat-bell", (32, 32), draw_wheat_bell()),
        ("fa-temple-petal-pew", (48, 32), draw_petal_pew()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()