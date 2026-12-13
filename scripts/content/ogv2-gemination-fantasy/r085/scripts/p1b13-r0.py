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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}

VALID_RGBS: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


class PixelCanvas:
    def __init__(self, width: int, height: int) -> None:
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def set_px(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def get_px(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set_px(x, y, color)

    def vline(self, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set_px(x, y, color)

    def rect(self, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set_px(x, y, color)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set_px(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy


def draw_barley_sheaf(c: PixelCanvas, is_right: bool) -> None:
    """Draws one thick bound sheaf of barley with flared golden heads in 3/4 top-down view."""
    yel = PAL["yellow"]
    strw = PAL["straw"]
    rope = PAL["rooftile"]

    # Base scanline spans (x_left, x_right) designed for left sheaf (x in 1..16)
    spans = {
        2: (5, 12),
        3: (3, 14),
        4: (2, 15),
        5: (1, 16),
        6: (1, 16),
        7: (1, 16),
        8: (2, 16),
        9: (2, 15),
        10: (3, 15),
        11: (3, 14),
        12: (4, 14),
        13: (4, 13),
        14: (5, 13),
        15: (5, 13),
        16: (5, 13),
        17: (5, 13),
        18: (5, 13),
        19: (5, 13),
        20: (4, 13),
        21: (4, 14),
        22: (4, 14),
        23: (3, 14),
        24: (3, 14),
        25: (4, 14),
    }

    def map_span(y: int) -> tuple[int, int]:
        xl, xr = spans[y]
        if not is_right:
            return xl, xr
        return 47 - xr, 47 - xl

    # 1. Fill silhouette and material outlines
    for y in range(2, 26):
        xl, xr = map_span(y)
        out_col = yel[0] if y <= 15 else strw[0]
        c.hline(xl, xr, y, out_col)
        if xl + 1 <= xr - 1:
            width = max(1, (xr - 1) - (xl + 1))
            for x in range(xl + 1, xr):
                t = (x - (xl + 1)) / width  # 0.0 on left (lit) -> 1.0 on right (shaded)
                if y <= 15:
                    # Flared golden barley heads (3/4 top crown y=2..10, underside flare y=11..15)
                    if y <= 9:
                        base = yel[4] if t < 0.45 else (yel[3] if t < 0.78 else yel[2])
                    else:
                        base = yel[3] if t < 0.38 else (yel[2] if t < 0.72 else yel[1])
                    if is_right and t > 0.65:
                        base = yel[2] if y <= 8 else yel[1]
                    c.set_px(x, y, base)
                elif 16 <= y <= 18:
                    # Braided binding band around the waist
                    rc = rope[5] if t < 0.25 else (rope[4] if t < 0.55 else (rope[3] if t < 0.8 else rope[1]))
                    c.set_px(x, y, rc)
                else:
                    # Flared stalk base / skirt
                    sc = strw[4] if t < 0.3 else (strw[3] if t < 0.6 else (strw[2] if t < 0.85 else strw[1]))
                    if (x + (y // 2)) % 2 == 0 and t < 0.7:
                        sc = yel[3] if t < 0.35 else strw[3]
                    c.set_px(x, y, sc)

    # Top outline notches to carve distinct flared barley plume tips
    if not is_right:
        c.set_px(7, 2, (0, 0, 0, 0))
        c.set_px(10, 2, (0, 0, 0, 0))
        c.set_px(7, 3, yel[0])
        c.set_px(10, 3, yel[0])
        c.set_px(5, 2, yel[0])
        c.set_px(6, 2, yel[0])
        c.set_px(8, 2, yel[0])
        c.set_px(9, 2, yel[0])
        c.set_px(11, 2, yel[0])
        c.set_px(12, 2, yel[0])
        # Cut straw notches at bottom edge y=25
        for nx in (5, 7, 9, 11, 13):
            c.set_px(nx, 25, strw[0])
            c.set_px(nx, 24, strw[2] if nx < 10 else strw[1])
        c.set_px(6, 25, (0, 0, 0, 0))
        c.set_px(10, 25, (0, 0, 0, 0))
        c.set_px(6, 24, strw[0])
        c.set_px(10, 24, strw[0])
    else:
        c.set_px(37, 2, (0, 0, 0, 0))
        c.set_px(40, 2, (0, 0, 0, 0))
        c.set_px(37, 3, yel[0])
        c.set_px(40, 3, yel[0])
        c.set_px(35, 2, yel[0])
        c.set_px(36, 2, yel[0])
        c.set_px(38, 2, yel[0])
        c.set_px(39, 2, yel[0])
        c.set_px(41, 2, yel[0])
        c.set_px(42, 2, yel[0])
        for nx in (34, 36, 38, 40, 42):
            c.set_px(nx, 25, strw[0])
            c.set_px(nx, 24, strw[2] if nx < 38 else strw[1])
        c.set_px(37, 25, (0, 0, 0, 0))
        c.set_px(41, 25, (0, 0, 0, 0))
        c.set_px(37, 24, strw[0])
        c.set_px(41, 24, strw[0])

    # 2. Braided cord twist details & shadow under binding
    xl16, xr16 = map_span(16)
    c.hline(xl16 + 1, xr16 - 1, 16, rope[1])
    for x in range(xl16 + 1, xr16):
        if (x % 2) == 0:
            c.set_px(x, 17, rope[5] if x < (xl16 + xr16) // 2 else rope[4])
            c.set_px(x, 18, rope[2])
        else:
            c.set_px(x, 17, rope[3])
            c.set_px(x, 18, rope[1])
    c.hline(xl16 + 1, xr16 - 1, 19, strw[1])

    # 3. Plump radiating barley grain heads & awns on the 3/4 flared crown (y=3..14)
    if not is_right:
        # Radiating dark furrows separating individual barley ears
        furrows = [
            [(5, 13), (4, 10), (3, 8), (2, 6)],
            [(7, 14), (6, 11), (6, 8), (5, 5)],
            [(9, 14), (9, 11), (9, 7), (8, 4)],
            [(11, 14), (12, 11), (12, 8), (13, 5)],
        ]
        kernels_hi = [
            (3, 5), (4, 4), (5, 3), (6, 4), (4, 7), (5, 6),
            (7, 5), (8, 3), (8, 6), (7, 8), (10, 4), (11, 3),
            (10, 6), (11, 7), (13, 6), (14, 7), (6, 10), (8, 10),
        ]
        kernels_bright = [(5, 4), (6, 3), (8, 3), (4, 6), (7, 6), (11, 4), (14, 6)]
    else:
        furrows = [
            [(36, 14), (35, 11), (34, 8), (33, 5)],
            [(38, 14), (38, 11), (37, 7), (36, 4)],
            [(40, 14), (41, 11), (41, 8), (41, 5)],
            [(42, 13), (43, 10), (44, 8), (45, 6)],
        ]
        kernels_hi = [
            (33, 6), (34, 5), (35, 3), (36, 5), (35, 7),
            (38, 3), (39, 4), (38, 6), (39, 8), (41, 3),
            (42, 5), (40, 6), (42, 7), (43, 6), (36, 10), (39, 10),
        ]
        kernels_bright = [(33, 6), (35, 4), (38, 3), (36, 6), (39, 5), (41, 4)]

    for path in furrows:
        for fx, fy in path:
            c.set_px(fx, fy, yel[1])

    for kx, ky in kernels_hi:
        c.set_px(kx, ky, yel[4])
    for bx, by in kernels_bright:
        c.set_px(bx, by, yel[5])

    # Vertical stalk striations in lower skirt (y=20..24)
    base_xs = [5, 7, 9, 11, 12] if not is_right else [35, 37, 39, 41, 42]
    for idx, sx in enumerate(base_xs):
        col = strw[5] if idx == 0 else (yel[3] if idx == 1 else (strw[3] if idx == 2 else strw[1]))
        for sy in range(20, 24):
            c.set_px(sx, sy, col)


def build_barley_sheaf_bassinet() -> Image.Image:
    """fa-barley-sheaf-bassinet: 48x32 px."""
    c = PixelCanvas(48, 32)
    ink = PAL["ink"]
    asph = PAL["asphalt"]
    wood = PAL["wood"]
    crm = PAL["cream"]

    # 1. Soft opaque contact shadow on ground
    c.hline(6, 41, 27, asph[1])
    c.hline(4, 43, 28, asph[1])
    c.hline(5, 42, 29, asph[1])
    c.hline(6, 15, 30, asph[1])
    c.hline(32, 41, 30, asph[1])

    c.hline(8, 39, 27, ink[0])
    c.hline(6, 41, 28, ink[0])
    c.hline(6, 15, 29, ink[0])
    c.hline(17, 30, 29, asph[0])
    c.hline(32, 41, 29, ink[0])

    # 2. Rear wooden rocker tips (showing 3/4 depth behind sheaves)
    # Left rear rocker tip
    c.rect(2, 21, 4, 23, wood[0])
    c.set_px(3, 21, wood[4])
    c.set_px(3, 22, wood[3])
    # Right rear rocker tip
    c.rect(43, 21, 45, 23, wood[0])
    c.set_px(44, 21, wood[3])
    c.set_px(44, 22, wood[1])

    # 3. Cradle wooden back rim (y=8..10, x=13..34)
    c.hline(14, 33, 8, wood[0])
    c.hline(14, 24, 9, wood[5])
    c.hline(25, 33, 9, wood[4])
    c.set_px(13, 9, wood[0])
    c.set_px(34, 9, wood[0])
    c.hline(14, 33, 10, wood[2])

    # 4. Bassinet 3/4 interior bed filled with cozy cream blanket (x=14..33, y=10..18)
    for y in range(10, 19):
        for x in range(14, 34):
            # Soft rounded bolster/turned-back cuff on left (x=14..18), quilted blanket across x=18..33
            if x <= 17:
                col = crm[6] if (y <= 14 and x <= 16) else crm[5]
                if y == 10 or y == 18:
                    col = crm[4]
            elif x == 18:
                col = crm[2] if 11 <= y <= 17 else crm[3]
            else:
                # Quilted plump cream blanket top surface
                dist_edge = min(y - 10, 18 - y, 33 - x)
                if dist_edge == 0:
                    col = crm[3] if x < 27 else crm[2]
                elif x < 28 and y <= 15:
                    col = crm[5]
                else:
                    col = crm[4]
                # Soft diagonal fabric pleats
                if (x + y) % 5 == 0 and 11 <= y <= 17 and 20 <= x <= 31:
                    col = crm[3]
                elif (x + y) % 5 == 2 and 11 <= y <= 15 and 20 <= x <= 29:
                    col = crm[6]
            c.set_px(x, y, col)

    # Top interior tuck shadow right against back wooden rim
    c.hline(15, 32, 10, crm[3])
    c.hline(28, 33, 10, crm[2])

    # 5. Cradle front wooden trough (x=13..34, y=19..26)
    c.hline(13, 34, 19, wood[0])
    for y in range(20, 26):
        xl = 13 if y <= 23 else 14
        xr = 34 if y <= 23 else 33
        c.set_px(xl, y, wood[0])
        c.set_px(xr, y, wood[0])
        for x in range(xl + 1, xr):
            t = (x - 14) / 19.0
            if y == 20:
                col = wood[5] if t < 0.45 else (wood[4] if t < 0.8 else wood[3])
            elif y in (21, 22):
                col = wood[4] if t < 0.4 else (wood[3] if t < 0.75 else wood[2])
            elif y == 23:
                col = wood[1]  # Horizontal plank groove
            elif y == 24:
                col = wood[3] if t < 0.45 else (wood[2] if t < 0.8 else wood[1])
            else:
                col = wood[1]
            c.set_px(x, y, col)
    c.hline(14, 33, 26, wood[0])
    # Wooden dowels on front plank
    c.set_px(17, 21, wood[6])
    c.set_px(30, 21, wood[4])

    # Draped cream blanket flap folding softly over the front cradle rail (x=19..30, y=18..21)
    c.hline(19, 30, 18, crm[6])
    c.hline(26, 30, 18, crm[5])
    c.hline(19, 30, 19, crm[4])
    c.hline(27, 30, 19, crm[3])
    c.set_px(18, 19, crm[0])
    c.set_px(31, 19, crm[0])
    c.hline(20, 29, 20, crm[2])
    c.set_px(19, 20, crm[0])
    c.set_px(30, 20, crm[0])
    c.hline(20, 29, 21, crm[0])
    # Soft cast shadow under blanket drape onto wood plank
    c.hline(21, 30, 22, wood[1])

    # 6. Two thick sheaves of barley forming the left and right ends
    draw_barley_sheaf(c, is_right=False)
    draw_barley_sheaf(c, is_right=True)

    # 7. Front curved wooden rockers cradling the sheaf bases (y=25..29)
    # Left front curved rocker (x=4..16)
    c.rect(4, 25, 6, 27, wood[0])
    c.set_px(5, 25, wood[5])
    c.set_px(5, 26, wood[4])
    c.hline(6, 15, 26, wood[0])
    c.hline(6, 15, 27, wood[5])
    c.hline(11, 15, 27, wood[4])
    c.hline(7, 14, 28, wood[3])
    c.hline(7, 14, 29, wood[0])
    c.set_px(6, 28, wood[0])
    c.set_px(15, 28, wood[0])

    # Right front curved rocker (x=31..43)
    c.rect(41, 25, 43, 27, wood[0])
    c.set_px(42, 25, wood[4])
    c.set_px(42, 26, wood[2])
    c.hline(32, 41, 26, wood[0])
    c.hline(32, 37, 27, wood[4])
    c.hline(38, 41, 27, wood[3])
    c.hline(33, 40, 28, wood[2])
    c.hline(33, 40, 29, wood[0])
    c.set_px(32, 28, wood[0])
    c.set_px(41, 28, wood[0])

    return c.img


def build_ale_foam_firescreen() -> Image.Image:
    """fa-ale-foam-firescreen: 48x32 px."""
    c = PixelCanvas(48, 32)
    ink = PAL["ink"]
    asph = PAL["asphalt"]
    brs = PAL["yellow"]
    amb = PAL["orange"]
    crm = PAL["cream"]

    # 1. Contact shadow under splayed trestle feet & hearth base
    c.hline(3, 10, 28, asph[1])
    c.hline(3, 10, 29, asph[1])
    c.hline(4, 9, 30, asph[1])
    c.hline(32, 40, 28, asph[1])
    c.hline(32, 40, 29, asph[1])
    c.hline(33, 39, 30, asph[1])
    c.hline(7, 35, 28, asph[1])
    c.hline(8, 34, 29, asph[1])

    c.hline(4, 9, 29, ink[0])
    c.hline(9, 33, 28, ink[0])
    c.hline(33, 38, 29, ink[0])

    # 2. Rear brass trestle leg stubs (3/4 front-to-back depth)
    # Left rear leg
    c.rect(3, 21, 6, 24, brs[0])
    c.hline(4, 5, 22, brs[4])
    c.hline(4, 5, 23, brs[2])
    # Right rear leg (peeks out behind right post)
    c.rect(36, 21, 39, 24, brs[0])
    c.hline(37, 38, 22, brs[3])
    c.hline(37, 38, 23, brs[1])

    # 3. Amber mesh panel (x=8..34, y=10..24)
    c.rect(8, 10, 34, 24, amb[0])
    for y in range(11, 24):
        for x in range(9, 34):
            # Distance from glowing warm center (cx=21, cy=19)
            dist = math.hypot((x - 21) / 11.0, (y - 19) / 6.5)
            is_wire = ((x + y) % 2 == 0)
            if is_wire:
                if dist < 0.55:
                    col = amb[2]
                elif dist < 0.95:
                    col = amb[1]
                else:
                    col = amb[0]
                # Tiny brass/amber spark glints on top-left mesh knots
                if (x % 4 == 1) and (y % 4 == 1) and 13 <= y <= 21 and 11 <= x <= 27:
                    col = amb[4]
            else:
                if dist < 0.42:
                    col = amb[5]
                elif dist < 0.75:
                    col = amb[4]
                elif dist < 1.05:
                    col = amb[3]
                else:
                    col = amb[2]
            # Inner left & top recess shadow from frame overhang
            if x == 9:
                col = amb[0] if is_wire else amb[1]
            c.set_px(x, y, col)

    # 4. Brass vertical side posts (left x=5..8, right x=34..37)
    # Left brass post
    c.vline(5, 8, 26, brs[0])
    c.vline(6, 8, 25, brs[4])
    c.vline(6, 10, 16, brs[5])
    c.vline(7, 8, 25, brs[3])
    c.vline(8, 8, 24, brs[1])

    # Right brass post
    c.vline(34, 8, 24, brs[1])
    c.vline(34, 12, 22, brs[3])  # Inner left catchlight facing top-left light
    c.vline(35, 8, 25, brs[3])
    c.vline(36, 8, 25, brs[2])
    c.vline(36, 17, 25, brs[1])
    c.vline(37, 8, 26, brs[0])

    # 5. Deep brass bottom fender sill (x=6..36, y=24..28)
    # 3/4 top ledge of bottom rail (y=24..25)
    c.hline(8, 34, 23, brs[0])
    c.hline(7, 23, 24, brs[4])
    c.hline(9, 17, 24, brs[5])
    c.hline(24, 35, 24, brs[3])
    c.hline(7, 21, 25, brs[3])
    c.hline(22, 35, 25, brs[2])
    # Front face of bottom rail (y=26..27)
    c.hline(7, 24, 26, brs[2])
    c.hline(25, 35, 26, brs[1])
    c.hline(7, 35, 27, brs[1])
    c.hline(6, 36, 28, brs[0])
    # Brass rivets along bottom rail
    for rx in (12, 21, 30):
        c.set_px(rx, 26, brs[4])

    # Front splayed brass feet (left x=3..9, right x=33..39, y=25..29)
    # Left front scrolled foot
    c.rect(3, 26, 8, 29, brs[0])
    c.hline(5, 8, 25, brs[0])
    c.hline(4, 7, 26, brs[5])
    c.hline(4, 7, 27, brs[3])
    c.hline(4, 7, 28, brs[2])
    c.set_px(3, 26, brs[0])

    # Right front scrolled foot
    c.rect(34, 26, 39, 29, brs[0])
    c.hline(34, 37, 25, brs[0])
    c.hline(35, 38, 26, brs[4])
    c.hline(35, 38, 27, brs[2])
    c.hline(35, 38, 28, brs[1])
    c.set_px(39, 26, brs[0])

    # 6. Stout Brass Tankard Handle on right side (x=37..45, y=6..23)
    # Decorative thumb-rest spur at top (x=38..41, y=6..8)
    c.rect(38, 6, 41, 8, brs[0])
    c.set_px(39, 6, brs[5])
    c.set_px(40, 6, brs[4])
    c.set_px(39, 7, brs[4])
    c.set_px(40, 7, brs[3])

    # Upper horizontal handle arc with 3/4 top surface (y=8..11)
    c.hline(38, 43, 8, brs[0])
    c.hline(37, 43, 9, brs[5])
    c.set_px(43, 9, brs[4])
    c.set_px(44, 9, brs[0])
    c.hline(37, 43, 10, brs[4])
    c.set_px(44, 10, brs[3])
    c.set_px(45, 10, brs[0])
    c.hline(38, 41, 11, brs[0])  # Top outline of inner grip hole
    c.set_px(42, 11, brs[3])
    c.set_px(43, 11, brs[4])
    c.set_px(44, 11, brs[2])
    c.set_px(45, 11, brs[0])

    # Outer vertical curved grip strap (x=42..45, y=12..18); x=38..41 stays transparent hole
    for y in range(12, 19):
        c.set_px(42, y, brs[0])
        c.set_px(43, y, brs[4] if y <= 15 else brs[3])
        c.set_px(44, y, brs[2] if y <= 15 else brs[1])
        c.set_px(45, y, brs[0])

    # Lower return arc with 3/4 top surface on inner loop (y=19..23)
    c.hline(38, 41, 19, brs[0])
    c.set_px(42, 19, brs[3])
    c.set_px(43, 19, brs[3])
    c.set_px(44, 19, brs[1])
    c.set_px(45, 19, brs[0])

    c.hline(37, 42, 20, brs[4])
    c.set_px(43, 20, brs[2])
    c.set_px(44, 20, brs[0])

    c.hline(37, 42, 21, brs[2])
    c.set_px(42, 21, brs[1])
    c.set_px(43, 21, brs[0])

    c.hline(38, 42, 22, brs[0])
    # Lower scroll tail attachment on post
    c.set_px(38, 23, brs[0])
    c.set_px(39, 23, brs[0])
    c.set_px(37, 9, brs[3])
    c.set_px(37, 20, brs[3])

    # 7. Three broad foam-shaped scallops across the top (x=4..38, y=2..13)
    # Scallop centers: Left=9.5 (x=4..15), Center=21.0 (x=15..27), Right=32.5 (x=27..38)
    top_y: dict[int, int] = {}
    bot_y: dict[int, int] = {}
    for x in range(4, 39):
        if x <= 15:
            dx = abs(x - 9.5) / 5.8
            ty = 3 + int(dx * dx * 2.4)
            by = 12 - int(dx * dx * 2.2)
        elif x <= 27:
            dx = abs(x - 21.0) / 6.3
            ty = 2 + int(dx * dx * 2.8)
            by = 13 - int(dx * dx * 2.8)
        else:
            dx = abs(x - 32.5) / 5.8
            ty = 3 + int(dx * dx * 2.4)
            by = 12 - int(dx * dx * 2.2)
        top_y[x] = min(ty, 6)
        bot_y[x] = max(by, 10)

    # Cast scalloped shadow from overhanging foam onto top of amber mesh panel
    for x in range(9, 34):
        sy1 = bot_y[x] + 1
        sy2 = bot_y[x] + 2
        if sy1 <= 23:
            c.set_px(x, sy1, amb[0])
        if sy2 <= 23:
            c.set_px(x, sy2, amb[1] if ((x + sy2) % 2 == 1) else amb[0])

    # Fill the three broad 3/4 foam scallops (broad top domes y=2..9 + front scalloped overhang y=9..13)
    for x in range(4, 39):
        ty = top_y[x]
        by = bot_y[x]
        for y in range(ty, by + 1):
            if y == ty or y == by or x == 4 or x == 38:
                c.set_px(x, y, crm[0])
            else:
                # Valley creases at x=15 and x=27 separating the 3 broad scallops
                is_valley = x in (15, 27)
                near_valley = x in (14, 16, 26, 28)
                if is_valley:
                    col = crm[2] if y >= by - 3 else crm[3]
                elif y == by - 1:
                    col = crm[1] if (x > 30 or near_valley) else crm[2]
                elif y == by - 2:
                    col = crm[2] if near_valley else crm[3]
                elif y <= ty + 2:
                    # Lit 3/4 top-left crown of each scallop
                    in_left_half_of_lobe = (5 <= x <= 11) or (16 <= x <= 23) or (28 <= x <= 33)
                    col = crm[6] if in_left_half_of_lobe else crm[5]
                else:
                    # Broad pillowy 3/4 top surface
                    col = crm[4] if near_valley else crm[5]
                    if ((5 <= x <= 10) or (17 <= x <= 22) or (29 <= x <= 32)) and y <= by - 4:
                        col = crm[6]
                c.set_px(x, y, col)

    # Side outline closures where outer lobes step vertically
    for x in range(5, 38):
        for y in range(top_y[x], bot_y[x] + 1):
            if c.get_px(x - 1, y)[3] == 0 or c.get_px(x + 1, y)[3] == 0:
                c.set_px(x, y, crm[0])

    # Subtle frothy bubble dimples on the 3/4 foam top plane
    for bx, by_px, bcol in [
        (8, 7, crm[4]), (12, 6, crm[4]), (20, 6, crm[4]),
        (24, 5, crm[4]), (31, 7, crm[4]), (35, 6, crm[3]),
        (15, 5, crm[1]), (27, 5, crm[1]),
    ]:
        c.set_px(bx, by_px, bcol)

    # Small brass clasp finials gripping the foam crest at left & right posts
    c.set_px(5, 10, brs[4])
    c.set_px(6, 11, brs[5])
    c.set_px(36, 11, brs[3])
    c.set_px(37, 10, brs[2])

    return c.img


def draw_pie(c: PixelCanvas, cx: int, shelf_y: int, half_w: int, is_berry_lattice: bool) -> None:
    """Draws a 3/4 top-down baked pie in a sloped metal tin resting on shelf_y."""
    stl = PAL["steel"]
    org = PAL["orange"]
    yel = PAL["yellow"]
    red = PAL["red"]
    mpl = PAL["maple"]
    crm = PAL["cream"]

    # 1. Sloped metal pie tin base at y = shelf_y - 1
    ty = shelf_y - 1
    tin_l = cx - half_w + 1
    tin_r = cx + half_w - 1
    c.set_px(tin_l, ty, stl[0])
    c.set_px(tin_r, ty, stl[0])
    for x in range(tin_l + 1, tin_r):
        t = (x - tin_l) / max(1, tin_r - tin_l)
        c.set_px(x, ty, stl[5] if t < 0.3 else (stl[4] if t < 0.6 else (stl[2] if t < 0.85 else stl[1])))

    # 2. Front fluted golden crust rim (y = shelf_y - 2)
    ry = shelf_y - 2
    rim_l = cx - half_w
    rim_r = cx + half_w
    c.set_px(rim_l, ry, org[0])
    c.set_px(rim_r, ry, org[0])
    for x in range(rim_l + 1, rim_r):
        t = (x - rim_l) / max(1, rim_r - rim_l)
        flute = (x % 2 == 0)
        if t < 0.4:
            col = org[5] if flute else org[4]
        elif t < 0.75:
            col = org[4] if flute else org[3]
        else:
            col = org[2] if flute else org[1]
        c.set_px(x, ry, col)

    # 3. 3/4 Top surface of the pie (2-3 rows above front crust rim)
    top_rows = 2 if is_berry_lattice else 3
    for dy in range(1, top_rows + 1):
        py = ry - dy
        shrink = 1 if dy == top_rows else 0
        pl = rim_l + shrink
        pr = rim_r - shrink
        c.set_px(pl, py, org[0])
        c.set_px(pr, py, org[0])
        for x in range(pl + 1, pr):
            t = (x - pl) / max(1, pr - pl)
            if dy == top_rows:
                # Back crimped crust edge
                c.set_px(x, py, yel[4] if t < 0.5 else org[4])
            elif x == pl + 1:
                c.set_px(x, py, yel[4])
            elif x == pr - 1:
                c.set_px(x, py, org[3])
            else:
                if is_berry_lattice:
                    # Ruby berry filling peeking through golden pastry lattice
                    if (x + py) % 2 == 0:
                        c.set_px(x, py, crm[5] if t < 0.45 else org[4])
                    else:
                        c.set_px(x, py, red[3] if t < 0.55 else mpl[2])
                else:
                    # Plump golden double-crust pie dome with steam vent slits
                    col = org[5] if (t < 0.45 and dy == 2) else (org[4] if t < 0.75 else org[3])
                    c.set_px(x, py, col)

    if not is_berry_lattice:
        # Classic baked steam vent slits in center of lower pie dome
        c.set_px(cx - 1, ry - 1, org[1])
        c.set_px(cx + 1, ry - 1, org[1])
        c.set_px(cx, ry - 2, org[1])


def build_chopping_block_pie_safe() -> Image.Image:
    """fa-chopping-block-pie-safe: 32x48 px."""
    c = PixelCanvas(32, 48)
    ink = PAL["ink"]
    asph = PAL["asphalt"]
    ced = PAL["cedar"]
    flr = PAL["floorwood"]
    wood = PAL["wood"]
    dw = PAL["darkwood"]
    stl = PAL["steel"]

    # 1. Soft opaque contact shadow on floor (y=44..46)
    c.hline(3, 28, 44, asph[1])
    c.hline(2, 29, 45, asph[1])
    c.hline(3, 28, 46, asph[1])
    c.hline(4, 27, 45, ink[0])
    c.hline(4, 9, 46, ink[0])
    c.hline(22, 27, 46, ink[0])

    # 2. Tall wooden chopping block lower body & stout legs (x=3..28, y=21..45)
    for y in range(21, 43):
        c.set_px(3, y, wood[0])
        c.set_px(28, y, wood[0])
        for x in range(4, 28):
            t = (x - 4) / 23.0
            if y == 21:
                col = wood[1]  # Cast shadow directly under thick top slab overhang
            elif y == 41:
                col = wood[5] if t < 0.4 else (wood[4] if t < 0.75 else wood[2])
            elif y == 42:
                col = wood[2] if t < 0.6 else wood[1]
            else:
                if x == 4:
                    col = wood[5]
                elif x == 27:
                    col = wood[1]
                elif t < 0.35:
                    col = wood[4] if (x % 3 != 0) else wood[3]
                elif t < 0.72:
                    col = wood[3]
                else:
                    col = wood[2] if (x % 3 != 0) else wood[1]
            c.set_px(x, y, col)

    # Bottom outline & stout corner block feet (y=43..45)
    c.hline(9, 22, 43, wood[0])
    # Left foot (x=3..8, y=43..45)
    c.rect(3, 43, 8, 45, wood[0])
    c.rect(4, 43, 5, 44, wood[4])
    c.rect(6, 43, 7, 44, wood[3])
    # Right foot (x=23..28, y=43..45)
    c.rect(23, 43, 28, 45, wood[0])
    c.rect(24, 43, 25, 44, wood[3])
    c.rect(26, 43, 27, 44, wood[1])

    # 3. Wedge-shaped opening in front (y=22..40, flaring from narrow top apex down to wide base)
    def wedge_bounds(y: int) -> tuple[int, int]:
        # Smoothly flares from x=13..18 (6px wide at y=22) out to x=6..25 (20px wide at y=36..40)
        grow = min(7, (y - 22) // 2)
        return 13 - grow, 18 + grow

    for y in range(22, 41):
        wl, wr = wedge_bounds(y)
        # Outer wood bevel outlines framing the wedge opening
        c.set_px(wl - 1, y, wood[0])
        c.set_px(wr + 1, y, wood[0])
        for x in range(wl, wr + 1):
            if x == wl:
                # Left inner edge faces away from top-left light (deep shadow)
                c.set_px(x, y, dw[0])
            elif x >= wr - 1 and wr - wl >= 7:
                # Right inner thickness bevel faces top-left light (shows 3D carved wall thickness)
                c.set_px(x, y, wood[3] if x == wr - 1 else wood[2])
            else:
                # Deep darkwood pie-safe interior back wall
                plank = ((y % 5) == 0)
                c.set_px(x, y, dw[0] if (plank or y <= 24 or x <= wl + 2) else dw[1])

    # Top cap of wedge cutout at y=21
    c.hline(13, 18, 21, wood[0])
    c.hline(6, 25, 41, wood[4])
    c.hline(19, 25, 41, wood[3])

    # 4. Two dark wooden shelves inside the wedge-shaped opening
    # Upper dark wooden shelf (y=30..31)
    ul, ur = wedge_bounds(30)
    c.hline(ul + 1, ur - 1, 30, dw[4])
    c.hline(ul + 1, (ul + ur) // 2, 30, dw[5])
    ul31, ur31 = wedge_bounds(31)
    c.hline(ul31 + 1, (ul31 + ur31) // 2, 31, dw[3])
    c.hline((ul31 + ur31) // 2 + 1, ur31 - 1, 31, dw[2])
    ul32, ur32 = wedge_bounds(32)
    c.hline(ul32 + 1, ur32 - 2, 32, dw[0])

    # Lower dark wooden shelf (y=39..40)
    ll, lr = wedge_bounds(39)
    c.hline(ll + 1, (ll + lr) // 2, 38, dw[3])
    c.hline((ll + lr) // 2 + 1, lr - 2, 38, dw[2])
    c.hline(ll + 1, (ll + lr) // 2, 39, dw[4])
    c.hline((ll + lr) // 2 + 1, lr - 1, 39, dw[3])
    c.hline(ll + 1, (ll + lr) // 2, 40, dw[5])
    c.hline((ll + lr) // 2 + 1, lr - 1, 40, dw[3])

    # 5. Two baked pies sitting on the dark wooden shelves
    # Upper pie: berry lattice pie resting on upper shelf (y=30)
    draw_pie(c, cx=15, shelf_y=30, half_w=4, is_berry_lattice=True)
    # Lower pie: plump golden double-crust pie resting on lower shelf (y=39)
    draw_pie(c, cx=15, shelf_y=39, half_w=5, is_berry_lattice=False)

    # 6. Thick End-Grain Chopping Block Top (x=2..29, y=2..20)
    # 6a. 3/4 Top Plane (y=2..14) — 13px tall (~30% of sprite height)
    c.hline(3, 28, 2, ced[0])
    for y in range(3, 14):
        c.set_px(2, y, ced[0])
        c.set_px(29, y, ced[0])

    # Checkerboard end-grain wood tiles across x=3..28, y=3..13
    col_edges = [3, 7, 11, 15, 19, 23, 26, 29]
    row_edges = [3, 6, 9, 12, 14]
    for r_idx in range(len(row_edges) - 1):
        y0, y1 = row_edges[r_idx], row_edges[r_idx + 1] - 1
        for c_idx in range(len(col_edges) - 1):
            x0, x1 = col_edges[c_idx], col_edges[c_idx + 1] - 1
            is_light_tile = ((r_idx + c_idx) % 2 == 0)
            right_bias = 1 if c_idx >= 5 else 0
            if is_light_tile:
                fill_col = ced[5 - right_bias]
                ring_col = ced[6 - right_bias]
            else:
                fill_col = ced[4 - right_bias] if (c_idx + r_idx) % 3 != 0 else flr[4 - right_bias]
                ring_col = ced[3 - right_bias]
            c.rect(x0, y0, x1, y1, fill_col)
            # End-grain growth-ring pore speck inside each square
            c.set_px((x0 + x1) // 2, (y0 + y1) // 2, ring_col)

    # Top-left & front-edge bevel highlight on top plane
    c.hline(3, 25, 3, ced[6])
    c.vline(3, 3, 13, ced[6])
    c.hline(3, 21, 14, ced[6])
    c.hline(22, 28, 14, ced[5])
    c.set_px(2, 14, ced[0])
    c.set_px(29, 14, ced[0])

    # Subtle butcher cleaver chop marks in center of chopping surface
    c.hline(13, 16, 7, ced[2])
    c.hline(15, 17, 9, ced[2])

    # 6b. Thick End-Grain Slab Front Apron (y=15..20, 6px thick)
    for y in range(15, 20):
        c.set_px(2, y, ced[0])
        c.set_px(29, y, ced[0])
        for c_idx in range(len(col_edges) - 1):
            x0, x1 = col_edges[c_idx], col_edges[c_idx + 1] - 1
            # Vertical wood-block staves continuing down from front checkerboard row
            is_light_stave = ((3 + c_idx) % 2 == 0)
            shade = (4 if is_light_stave else 3) - (1 if c_idx >= 4 else 0)
            if y == 19:
                shade = max(1, shade - 1)
            for x in range(x0, x1 + 1):
                if x == x0 and c_idx > 0:
                    c.set_px(x, y, ced[2] if c_idx < 4 else ced[1])  # Stave glue seam
                else:
                    c.set_px(x, y, ced[shade])

    # Wrought-steel butcher-block corner binding straps & rivets on thick top slab
    # Left iron corner strap (x=2..6, y=16..18)
    c.rect(2, 16, 6, 18, stl[0])
    c.hline(3, 5, 17, stl[3])
    c.set_px(4, 17, stl[5])
    # Right iron corner strap (x=25..29, y=16..18)
    c.rect(25, 16, 29, 18, stl[0])
    c.hline(26, 28, 17, stl[2])
    c.set_px(27, 17, stl[4])

    c.hline(2, 29, 20, ced[0])

    return c.img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: unauthorized RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})"
                )


def main() -> None:
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-barley-sheaf-bassinet", (48, 32), build_barley_sheaf_bassinet()),
        ("fa-ale-foam-firescreen", (48, 32), build_ale_foam_firescreen()),
        ("fa-chopping-block-pie-safe", (32, 48), build_chopping_block_pie_safe()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()