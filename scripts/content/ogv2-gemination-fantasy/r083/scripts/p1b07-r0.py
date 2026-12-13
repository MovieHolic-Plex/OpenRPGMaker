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


PAL = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.draw = ImageDraw.Draw(self.img)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]):
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]):
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]):
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, col)


def validate_image(img: Image.Image, expected_size: tuple[int, int], sprite_id: str):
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
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


# ---------------------------------------------------------------------------
# Sprite 1: fa-petal-fan-quilt-rack (48x32)
# ---------------------------------------------------------------------------
def draw_petal_quilt(
    c: Canvas,
    cx: int,
    y_top: int,
    y_bend: int,
    y_tip: int,
    bright_bias: int = 0,
):
    pk = PAL["pink"]
    kn = PAL["kinari"]

    for y in range(y_top, y_tip + 1):
        d = y_tip - y
        if y == y_top:
            hw = 4
        elif y <= y_bend + 1:
            hw = 5
        else:
            if d >= 5:
                hw = 6
            elif d == 4:
                hw = 5
            elif d == 3:
                hw = 4
            elif d == 2:
                hw = 3
            elif d == 1:
                hw = 2
            else:
                hw = 1

        x0 = cx - hw
        x1 = cx + hw

        if y == y_top or d == 0:
            c.hline(x0, x1, y, pk[0])
            continue

        # Material outline
        c.set(x0, y, pk[0])
        c.set(x1, y, pk[0])

        # Over-the-rail horizontal/3-4 top plane
        if y <= y_bend:
            for x in range(x0 + 1, x1):
                dx = x - cx
                if y == y_bend:
                    # Sunlit front fold highlight over the rail
                    col = kn[5] if dx < 0 and bright_bias >= 0 else pk[5]
                    if dx >= 3:
                        col = pk[4]
                elif y == y_top + 1:
                    col = pk[4] if dx <= 1 else pk[3]
                else:
                    col = pk[5] if (dx <= 0 and bright_bias >= 0) else pk[4]
                    if dx >= 3 and bright_bias < 0:
                        col = pk[3]
                    # Subtle top-plane quilt stitch & fold crease
                    if dx == 0 and y in (y_top + 2, y_top + 3):
                        col = pk[3]
                    elif (dx == -2 and y == y_bend - 2) or (dx == 2 and y == y_bend - 1):
                        col = kn[5] if dx < 0 else pk[3]
                c.set(x, y, col)
            continue

        # Rounded pink tip bottom rows
        if d == 1:
            c.set(cx - 1, y, pk[5] if bright_bias >= 0 else pk[4])
            c.set(cx, y, pk[4])
            c.set(cx + 1, y, pk[3] if bright_bias < 0 else pk[4])
            continue

        if d == 2:
            c.set(cx - 2, y, pk[5])
            c.set(cx - 1, y, pk[5] if bright_bias >= 0 else pk[4])
            c.set(cx, y, pk[4])
            c.set(cx + 1, y, pk[4] if bright_bias >= 0 else pk[3])
            c.set(cx + 2, y, pk[2])
            continue

        # Main front hanging petal body
        for x in range(x0 + 1, x1):
            dx = x - cx
            # Inset piping border around the petal
            if x == x0 + 1:
                col = pk[5] if bright_bias >= 0 else pk[4]
            elif x == x1 - 1:
                col = pk[2]
            elif y == y_bend + 1:
                # Roll-under crease shadow right below the rail fold
                col = pk[3] if dx < 0 else pk[2]
            else:
                if bright_bias > 0:
                    col = pk[4] if dx <= 1 else pk[3]
                elif bright_bias == 0:
                    col = pk[4] if dx <= -1 else pk[3]
                else:
                    col = pk[3] if dx <= 0 else pk[2]

                # Central petal rib and quilted diamond stitches
                if dx == 0 and d >= 4:
                    col = pk[2] if (y % 2 == 0) else pk[3]
                elif dx == -2 and d >= 5 and (y - y_bend) % 3 == 2:
                    col = kn[4] if bright_bias < 0 else kn[5]
                elif dx == 2 and d >= 5 and (y - y_bend) % 3 == 0:
                    col = pk[2] if bright_bias >= 0 else pk[1]

                # Brighten lower pink petal tip cushion slightly
                if d == 3 and abs(dx) <= 2:
                    col = pk[4] if dx <= 0 else pk[3]
                    if bright_bias > 0 and dx <= 0:
                        col = pk[5]

            c.set(x, y, col)


def build_petal_fan_quilt_rack() -> Image.Image:
    c = Canvas(48, 32)
    ink = PAL["ink"]
    pav = PAL["pavement"]
    crm = PAL["cream"]
    ced = PAL["cedar"]
    fol = PAL["foliage"]
    pk = PAL["pink"]

    # 1. Opaque soft contact shadows under feet & hanging quilts
    c.hline(3, 8, 24, pav[0])
    c.hline(39, 44, 24, pav[0])
    c.hline(12, 35, 28, pav[1])
    c.hline(3, 44, 29, pav[0])
    c.hline(2, 8, 29, ink[0])
    c.hline(39, 45, 29, ink[0])
    c.hline(19, 27, 29, ink[0])
    c.hline(3, 8, 30, pav[0])
    c.hline(20, 26, 30, pav[0])
    c.hline(39, 44, 30, pav[0])

    # 2. Back pointed green feet (3/4 rear pair)
    # Left back pointed foot
    c.hline(3, 6, 20, fol[0])
    c.set(1, 21, fol[0])
    c.set(2, 21, fol[4])
    c.set(3, 21, fol[4])
    c.set(4, 21, fol[3])
    c.set(5, 21, fol[3])
    c.set(6, 21, fol[2])
    c.set(2, 22, fol[0])
    c.hline(3, 5, 22, fol[2])
    c.set(6, 22, fol[1])
    c.hline(3, 6, 23, fol[0])

    # Right back pointed foot
    c.hline(41, 44, 20, fol[0])
    c.set(41, 21, fol[2])
    c.set(42, 21, fol[3])
    c.set(43, 21, fol[3])
    c.set(44, 21, fol[3])
    c.set(45, 21, fol[4])
    c.set(46, 21, fol[0])
    c.set(41, 22, fol[1])
    c.hline(42, 44, 22, fol[2])
    c.set(45, 22, fol[0])
    c.hline(41, 44, 23, fol[0])

    # 3. Low ashwood side posts
    for y in range(10, 26):
        # Left post (x=6..9)
        c.set(6, y, ced[0])
        c.set(7, y, crm[4] if y in (15, 20) else crm[5])
        c.set(8, y, crm[2] if y <= 12 else crm[3])
        c.set(9, y, ced[0])
        # Right post (x=38..41)
        c.set(38, y, ced[0])
        c.set(39, y, crm[2] if y <= 12 else crm[4])
        c.set(40, y, crm[2] if y not in (16, 21) else crm[1])
        c.set(41, y, ced[0])

    # 4. Low ashwood horizontal rail (3/4 top plane y=6..8, front face y=9..10)
    c.hline(6, 41, 5, ced[0])
    for y in range(6, 11):
        c.set(5, y, ced[0])
        c.set(42, y, ced[0])
    c.hline(6, 26, 6, crm[6])
    c.hline(27, 41, 6, crm[5])
    c.hline(6, 30, 7, crm[5])
    c.hline(31, 41, 7, crm[4])
    c.hline(6, 28, 8, crm[5])
    c.hline(29, 41, 8, crm[4])
    c.hline(6, 34, 9, crm[4])
    c.hline(35, 41, 9, crm[3])
    c.hline(6, 34, 10, crm[2])
    c.hline(35, 41, 10, crm[1])
    c.hline(6, 41, 11, ced[0])

    # Carved end finials on the low ashwood rail
    c.hline(3, 4, 7, ced[0])
    c.set(2, 8, ced[0])
    c.set(3, 8, crm[6])
    c.set(4, 8, crm[5])
    c.set(2, 9, ced[0])
    c.set(3, 9, crm[3])
    c.set(4, 9, crm[2])
    c.hline(3, 4, 10, ced[0])

    c.hline(43, 44, 7, ced[0])
    c.set(43, 8, crm[4])
    c.set(44, 8, crm[5])
    c.set(45, 8, ced[0])
    c.set(43, 9, crm[2])
    c.set(44, 9, crm[1])
    c.set(45, 9, ced[0])
    c.hline(43, 44, 10, ced[0])

    # 5. Front pointed green feet (sweeping leaf-pointed bases)
    # Left front pointed green foot
    c.hline(6, 9, 23, fol[0])
    c.set(5, 24, fol[0])
    c.set(6, 24, fol[5])
    c.set(7, 24, fol[4])
    c.set(8, 24, fol[3])
    c.set(9, 24, fol[0])

    c.set(4, 25, fol[0])
    c.hline(5, 6, 25, fol[5])
    c.hline(7, 8, 25, fol[4])
    c.set(9, 25, fol[2])
    c.set(10, 25, fol[0])

    c.set(3, 26, fol[0])
    c.hline(4, 6, 26, fol[5])
    c.hline(7, 8, 26, fol[3])
    c.set(9, 26, fol[4])
    c.set(10, 26, fol[2])
    c.set(11, 26, fol[0])

    c.set(2, 27, fol[0])
    c.hline(3, 5, 27, fol[4])
    c.hline(6, 8, 27, fol[3])
    c.set(9, 27, fol[2])
    c.hline(10, 11, 27, fol[0])

    c.set(1, 28, fol[0])
    c.set(2, 28, fol[5])
    c.set(3, 28, fol[4])
    c.hline(4, 7, 28, fol[2])
    c.hline(8, 9, 28, fol[0])
    c.hline(2, 7, 29, fol[0])

    # Right front pointed green foot
    c.hline(38, 41, 23, fol[0])
    c.set(38, 24, fol[0])
    c.set(39, 24, fol[4])
    c.set(40, 24, fol[3])
    c.set(41, 24, fol[2])
    c.set(42, 24, fol[0])

    c.set(37, 25, fol[0])
    c.set(38, 25, fol[4])
    c.hline(39, 40, 25, fol[3])
    c.hline(41, 42, 25, fol[4])
    c.set(43, 25, fol[0])

    c.set(36, 26, fol[0])
    c.set(37, 26, fol[3])
    c.set(38, 26, fol[2])
    c.hline(39, 40, 26, fol[3])
    c.hline(41, 43, 26, fol[4])
    c.set(44, 26, fol[0])

    c.hline(36, 37, 27, fol[0])
    c.set(38, 27, fol[2])
    c.hline(39, 41, 27, fol[2])
    c.hline(42, 44, 27, fol[3])
    c.set(45, 27, fol[0])

    c.hline(38, 39, 28, fol[0])
    c.hline(40, 43, 28, fol[2])
    c.set(44, 28, fol[3])
    c.set(45, 28, fol[4])
    c.set(46, 28, fol[0])
    c.hline(40, 45, 29, fol[0])

    # 6. Three overlapping petal-shaped quilts folded over the rail
    # Right quilt (back layer, shortest rounded tip at y=21)
    draw_petal_quilt(c, cx=31, y_top=4, y_bend=10, y_tip=21, bright_bias=-1)

    # Left quilt (middle layer, medium rounded tip at y=25)
    draw_petal_quilt(c, cx=16, y_top=4, y_bend=10, y_tip=25, bright_bias=0)

    # Soft overlap cast shadows from the topmost center petal quilt onto left & right quilts
    for y in range(5, 23):
        if c.get(16, y)[3] == 255 and c.get(16, y) != pk[0]:
            c.set(16, y, pk[1])
    for y in range(5, 20):
        if c.get(30, y)[3] == 255 and c.get(30, y) != pk[0]:
            c.set(30, y, pk[1])

    # Center quilt (top overlapping layer, longest rounded tip at y=28)
    draw_petal_quilt(c, cx=23, y_top=3, y_bend=10, y_tip=28, bright_bias=1)

    return c.img


# ---------------------------------------------------------------------------
# Sprite 2: fa-acorn-pommel-gym-bench (48x32)
# ---------------------------------------------------------------------------
def draw_acorn_grip(c: Canvas, cx: int):
    wd = PAL["wood"]
    dw = PAL["darkwood"]
    fw = PAL["floorwood"]
    ced = PAL["cedar"]

    # Base pommel collar socket on bench top (y=13)
    c.set(cx - 3, 13, wd[0])
    c.set(cx - 2, 13, ced[5])
    c.set(cx - 1, 13, ced[4])
    c.set(cx, 13, ced[3])
    c.set(cx + 1, 13, wd[3])
    c.set(cx + 2, 13, wd[2])
    c.set(cx + 3, 13, wd[0])

    # Smooth thick acorn nut body (y=8..12, width 7)
    c.set(cx - 3, 12, wd[0])
    c.set(cx - 2, 12, fw[4])
    c.set(cx - 1, 12, fw[3])
    c.set(cx, 12, fw[3])
    c.set(cx + 1, 12, fw[2])
    c.set(cx + 2, 12, fw[1])
    c.set(cx + 3, 12, wd[0])

    for y in (9, 10, 11):
        c.set(cx - 3, y, wd[0])
        c.set(cx - 2, y, ced[6] if y <= 10 else fw[5])
        c.set(cx - 1, y, fw[5] if y == 9 else fw[4])
        c.set(cx, y, fw[4] if y <= 10 else fw[3])
        c.set(cx + 1, y, fw[3] if y <= 10 else fw[2])
        c.set(cx + 2, y, fw[1])
        c.set(cx + 3, y, wd[0])

    # Cap overhang shadow across upper nut (y=8)
    c.set(cx - 3, 8, wd[0])
    c.set(cx - 2, 8, fw[3])
    c.set(cx - 1, 8, fw[2])
    c.set(cx, 8, fw[1])
    c.set(cx + 1, 8, wd[2])
    c.set(cx + 2, 8, wd[1])
    c.set(cx + 3, 8, wd[0])

    # Overhanging scaly acorn cap / cupule (y=3..7, width up to 9)
    # y=7 lower cap rim
    c.set(cx - 4, 7, dw[0])
    c.set(cx - 3, 7, wd[4])
    c.set(cx - 2, 7, wd[2])
    c.set(cx - 1, 7, wd[3])
    c.set(cx, 7, dw[3])
    c.set(cx + 1, 7, wd[2])
    c.set(cx + 2, 7, dw[2])
    c.set(cx + 3, 7, dw[1])
    c.set(cx + 4, 7, dw[0])

    # y=6 scaly cap band
    row6 = [dw[0], wd[3], wd[5], wd[2], wd[4], dw[3], wd[2], dw[1], dw[0]]
    for i, col in enumerate(row6):
        c.set(cx - 4 + i, 6, col)

    # y=5 scaly cap band
    row5 = [dw[0], wd[5], wd[3], wd[5], wd[3], wd[4], dw[3], dw[2], dw[0]]
    for i, col in enumerate(row5):
        c.set(cx - 4 + i, 5, col)

    # y=4 upper cap dome
    row4 = [dw[0], wd[6], wd[4], wd[5], wd[3], dw[3], dw[0]]
    for i, col in enumerate(row4):
        c.set(cx - 3 + i, 4, col)

    # y=3 cap crown
    row3 = [dw[0], wd[5], dw[3], wd[3], dw[0]]
    for i, col in enumerate(row3):
        c.set(cx - 2 + i, 3, col)

    # y=1..2 stem nib at top
    c.set(cx - 1, 2, dw[0])
    c.set(cx, 2, wd[5])
    c.set(cx + 1, 2, dw[0])
    c.set(cx, 1, dw[0])


def build_acorn_pommel_gym_bench() -> Image.Image:
    c = Canvas(48, 32)
    ink = PAL["ink"]
    pav = PAL["pavement"]
    crm = PAL["cream"]
    wd = PAL["wood"]
    grn = PAL["green"]
    fol = PAL["foliage"]

    # 1. Opaque ground contact shadow
    c.hline(10, 17, 26, ink[0])
    c.hline(30, 37, 26, ink[0])
    c.hline(8, 39, 27, pav[0])
    c.hline(6, 41, 28, pav[1])
    c.hline(12, 35, 28, pav[0])
    c.hline(2, 45, 29, pav[0])
    c.hline(2, 6, 29, ink[0])
    c.hline(8, 11, 29, ink[0])
    c.hline(36, 39, 29, ink[0])
    c.hline(41, 45, 29, ink[0])
    c.hline(3, 10, 30, pav[0])
    c.hline(37, 44, 30, pav[0])

    # 2. Back two pale spreading root feet (y=22..26)
    # Back-left pale root foot (x=10..17)
    c.hline(13, 16, 22, crm[0])
    c.set(12, 23, crm[0])
    c.set(13, 23, crm[3])
    c.set(14, 23, crm[2])
    c.set(15, 23, crm[1])
    c.set(16, 23, crm[0])

    c.set(11, 24, crm[0])
    c.set(12, 24, crm[4])
    c.set(13, 24, crm[3])
    c.set(14, 24, crm[2])
    c.set(15, 24, crm[2])
    c.set(16, 24, crm[1])
    c.set(17, 24, crm[0])

    c.set(10, 25, crm[0])
    c.set(11, 25, crm[4])
    c.set(12, 25, crm[2])
    c.set(13, 25, crm[0])
    c.set(14, 25, crm[0])
    c.set(15, 25, crm[3])
    c.set(16, 25, crm[1])
    c.set(17, 25, crm[0])
    c.hline(10, 12, 26, crm[0])
    c.hline(15, 17, 26, crm[0])

    # Back-right pale root foot (x=30..37)
    c.hline(31, 34, 22, crm[0])
    c.set(31, 23, crm[0])
    c.set(32, 23, crm[2])
    c.set(33, 23, crm[2])
    c.set(34, 23, crm[3])
    c.set(35, 23, crm[0])

    c.set(30, 24, crm[0])
    c.set(31, 24, crm[2])
    c.set(32, 24, crm[1])
    c.set(33, 24, crm[2])
    c.set(34, 24, crm[3])
    c.set(35, 24, crm[3])
    c.set(36, 24, crm[0])

    c.set(30, 25, crm[0])
    c.set(31, 25, crm[3])
    c.set(32, 25, crm[1])
    c.set(33, 25, crm[0])
    c.set(34, 25, crm[0])
    c.set(35, 25, crm[2])
    c.set(36, 25, crm[3])
    c.set(37, 25, crm[0])
    c.hline(30, 32, 26, crm[0])
    c.hline(35, 37, 26, crm[0])

    # 3. Dark wooden bench under-frame / rail (y=21..23)
    c.set(5, 21, wd[0])
    c.hline(6, 36, 21, wd[3])
    c.hline(37, 41, 21, wd[2])
    c.set(42, 21, wd[0])

    c.set(5, 22, wd[0])
    c.hline(6, 34, 22, wd[2])
    c.hline(35, 41, 22, wd[1])
    c.set(42, 22, wd[0])
    c.hline(6, 41, 23, wd[0])

    # 4. Front two pale spreading root feet (y=22..29)
    # Front-left pale root foot (forked organic root toes spreading to x=1..11)
    c.hline(6, 9, 22, crm[0])
    c.set(5, 23, crm[0])
    c.set(6, 23, crm[5])
    c.set(7, 23, crm[4])
    c.set(8, 23, crm[3])
    c.set(9, 23, crm[0])

    c.set(4, 24, crm[0])
    c.set(5, 24, crm[6])
    c.set(6, 24, crm[5])
    c.set(7, 24, crm[4])
    c.set(8, 24, crm[3])
    c.set(9, 24, crm[0])

    c.set(3, 25, crm[0])
    c.set(4, 25, crm[6])
    c.set(5, 25, crm[5])
    c.set(6, 25, crm[4])
    c.set(7, 25, crm[3])
    c.set(8, 25, crm[4])
    c.set(9, 25, crm[2])
    c.set(10, 25, crm[0])

    c.set(2, 26, crm[0])
    c.set(3, 26, crm[6])
    c.set(4, 26, crm[5])
    c.set(5, 26, crm[3])
    c.set(6, 26, crm[2])
    c.set(7, 26, crm[0])
    c.set(8, 26, crm[5])
    c.set(9, 26, crm[3])
    c.set(10, 26, crm[0])

    c.set(2, 27, crm[0])
    c.set(3, 27, crm[5])
    c.set(4, 27, crm[4])
    c.set(5, 27, crm[2])
    c.set(6, 27, crm[0])
    c.set(8, 27, crm[0])
    c.set(9, 27, crm[4])
    c.set(10, 27, crm[2])
    c.set(11, 27, crm[0])

    c.set(1, 28, crm[0])
    c.set(2, 28, crm[5])
    c.set(3, 28, crm[4])
    c.set(4, 28, crm[2])
    c.set(5, 28, crm[0])
    c.set(8, 28, crm[0])
    c.set(9, 28, crm[4])
    c.set(10, 28, crm[2])
    c.set(11, 28, crm[0])

    c.hline(2, 4, 29, crm[0])
    c.hline(9, 10, 29, crm[0])

    # Front-right pale root foot (forked organic root toes spreading to x=36..46)
    c.hline(38, 41, 22, crm[0])
    c.set(38, 23, crm[0])
    c.set(39, 23, crm[4])
    c.set(40, 23, crm[3])
    c.set(41, 23, crm[2])
    c.set(42, 23, crm[0])

    c.set(38, 24, crm[0])
    c.set(39, 24, crm[4])
    c.set(40, 24, crm[4])
    c.set(41, 24, crm[3])
    c.set(42, 24, crm[4])
    c.set(43, 24, crm[0])

    c.set(37, 25, crm[0])
    c.set(38, 25, crm[4])
    c.set(39, 25, crm[3])
    c.set(40, 25, crm[2])
    c.set(41, 25, crm[4])
    c.set(42, 25, crm[5])
    c.set(43, 25, crm[3])
    c.set(44, 25, crm[0])

    c.set(37, 26, crm[0])
    c.set(38, 26, crm[4])
    c.set(39, 26, crm[2])
    c.set(40, 26, crm[0])
    c.set(41, 26, crm[2])
    c.set(42, 26, crm[4])
    c.set(43, 26, crm[4])
    c.set(44, 26, crm[3])
    c.set(45, 26, crm[0])

    c.set(36, 27, crm[0])
    c.set(37, 27, crm[4])
    c.set(38, 27, crm[2])
    c.set(39, 27, crm[0])
    c.set(41, 27, crm[0])
    c.set(42, 27, crm[2])
    c.set(43, 27, crm[4])
    c.set(44, 27, crm[3])
    c.set(45, 27, crm[0])

    c.set(36, 28, crm[0])
    c.set(37, 28, crm[4])
    c.set(38, 28, crm[2])
    c.set(39, 28, crm[0])
    c.set(42, 28, crm[0])
    c.set(43, 28, crm[2])
    c.set(44, 28, crm[4])
    c.set(45, 28, crm[3])
    c.set(46, 28, crm[0])

    c.hline(37, 38, 29, crm[0])
    c.hline(43, 45, 29, crm[0])

    # 5. Long padded green exercise bench cushion (x=4..43, y=9..21)
    # Top plane: y=9..15, front padded bolster face: y=16..21
    c.hline(6, 41, 9, grn[0])

    # y=10 back top bevel
    c.set(5, 10, grn[0])
    c.hline(6, 28, 10, grn[5])
    c.hline(29, 41, 10, grn[4])
    c.set(42, 10, grn[0])

    # y=11..14 broad padded top plane
    for y in range(11, 15):
        c.set(4, y, grn[0])
        c.set(43, y, grn[0])
        for x in range(5, 43):
            if x <= 6:
                col = grn[5]
            elif x == 8:
                col = grn[2]  # Left bolster end piping seam
            elif x == 39:
                col = grn[2]  # Right bolster end piping seam
            elif x >= 41:
                col = grn[2]
            else:
                col = grn[4] if (x <= 24 and y <= 12) else grn[3]
            c.set(x, y, col)

    # Subtle tufted dimples on cushion top
    for tx in (11, 23, 24, 36):
        c.set(tx, 12, grn[2])

    # y=15 front rollover ridge separating 3/4 top plane from front cushion face
    c.set(4, 15, grn[0])
    c.hline(5, 34, 15, grn[4])
    c.hline(35, 41, 15, grn[3])
    c.set(42, 15, grn[2])
    c.set(43, 15, grn[0])

    # y=16..20 front bolster face
    for y in range(16, 20):
        c.set(4, y, grn[0])
        c.set(43, y, grn[0])
        for x in range(5, 43):
            if y == 16:
                col = grn[3] if x <= 36 else grn[2]
            elif y == 17:
                col = grn[2] if x <= 37 else grn[1]
                if 9 <= x <= 38 and x % 3 == 0:
                    col = grn[3]  # Upholstery stitch line
            elif y == 18:
                col = grn[2] if x <= 20 else grn[1]
            else:
                col = grn[1] if x <= 36 else fol[1]
            if x in (8, 39) and y <= 18:
                col = grn[1]
            c.set(x, y, col)

    c.set(5, 20, grn[0])
    c.hline(6, 32, 20, grn[1])
    c.hline(33, 41, 20, fol[1])
    c.set(42, 20, grn[0])
    c.hline(6, 41, 21, grn[0])

    # Cast shadows from the two acorn grips onto the green bench top plane
    for cx in (16, 31):
        c.hline(cx + 2, cx + 5, 13, grn[2])
        c.hline(cx - 1, cx + 5, 14, grn[2])
        c.set(cx + 4, 13, grn[1])
        c.set(cx + 3, 14, grn[1])

    # 6. Two thick acorn-shaped grips rising from the bench top
    draw_acorn_grip(c, cx=16)
    draw_acorn_grip(c, cx=31)

    return c.img


# ---------------------------------------------------------------------------
# Sprite 3: fa-ginkgo-leaf-firewood-sled (48x16)
# ---------------------------------------------------------------------------
def draw_birch_log(c: Canvas, cx: int, variant: int):
    wt = PAL["white"]
    st = PAL["stone"]
    crm = PAL["cream"]

    # y=1 rounded back rim of birch cylinder
    c.hline(cx - 2, cx + 2, 1, st[0])

    # y=2..5 white birch bark 3/4 top cylinder surface
    for y in range(2, 6):
        c.set(cx - 3, y, st[1])
        c.set(cx - 2, y, wt[6])
        c.set(cx - 1, y, wt[5])
        c.set(cx, y, wt[4])
        c.set(cx + 1, y, wt[3])
        c.set(cx + 2, y, wt[1])
        c.set(cx + 3, y, st[0])

    # Signature dark horizontal birch bark lenticel dashes
    if variant == 0:
        c.hline(cx - 2, cx - 1, 3, st[1])
        c.set(cx + 1, 2, st[2])
        c.hline(cx, cx + 1, 4, st[1])
    elif variant == 1:
        c.hline(cx - 2, cx - 1, 2, st[1])
        c.set(cx, 3, wt[0])
        c.hline(cx + 1, cx + 2, 4, st[1])
    else:
        c.hline(cx - 1, cx, 2, st[1])
        c.set(cx - 2, 4, st[2])
        c.hline(cx + 1, cx + 2, 3, st[1])

    # y=6..11 oval pale cut end facing forward (7x6 cross-section)
    # y=6 upper bark collar wrapping over the cut face
    c.set(cx - 3, 6, st[1])
    c.set(cx - 2, 6, wt[3])
    c.set(cx - 1, 6, wt[2])
    c.set(cx, 6, st[3])
    c.set(cx + 1, 6, st[2])
    c.set(cx + 2, 6, st[1])
    c.set(cx + 3, 6, st[0])

    # y=7 upper pale wood core
    c.set(cx - 3, 7, st[1])
    c.set(cx - 2, 7, crm[3])
    c.set(cx - 1, 7, crm[6])
    c.set(cx, 7, crm[5])
    c.set(cx + 1, 7, crm[4])
    c.set(cx + 2, 7, crm[2])
    c.set(cx + 3, 7, st[0])

    # y=8 center wood core + heartwood pith
    c.set(cx - 3, 8, st[1])
    c.set(cx - 2, 8, crm[6])
    c.set(cx - 1, 8, crm[5])
    c.set(cx, 8, crm[2])  # Heartwood center pith
    c.set(cx + 1, 8, crm[4])
    c.set(cx + 2, 8, crm[3])
    c.set(cx + 3, 8, st[0])

    # y=9 lower-mid wood core + subtle annual ring
    c.set(cx - 3, 9, st[1])
    c.set(cx - 2, 9, crm[5])
    c.set(cx - 1, 9, crm[4])
    c.set(cx, 9, crm[3])
    c.set(cx + 1, 9, crm[3])
    c.set(cx + 2, 9, crm[2])
    c.set(cx + 3, 9, st[0])

    # y=10 lower cambium bevel
    c.set(cx - 3, 10, st[0])
    c.set(cx - 2, 10, crm[2])
    c.set(cx - 1, 10, crm[4])
    c.set(cx, 10, crm[4])
    c.set(cx + 1, 10, crm[3])
    c.set(cx + 2, 10, crm[1])
    c.set(cx + 3, 10, st[0])

    # y=11 rounded bottom bark edge resting on sled
    c.hline(cx - 2, cx + 2, 11, st[0])


def build_ginkgo_leaf_firewood_sled() -> Image.Image:
    c = Canvas(48, 16)
    ink = PAL["ink"]
    pav = PAL["pavement"]
    yl = PAL["yellow"]
    org = PAL["orange"]

    # 1. Opaque ground contact shadow under sled runners (y=14..15)
    c.hline(6, 8, 14, pav[0])
    c.hline(9, 42, 14, ink[0])
    c.hline(43, 44, 14, pav[0])
    c.hline(10, 41, 15, pav[0])

    # 2. Fan-shaped golden ginkgo sled
    # Left upturned ginkgo stem / petiole sled hitch (x=1..9)
    c.hline(1, 2, 5, yl[0])
    c.set(1, 6, yl[0])
    c.set(2, 6, yl[5])
    c.set(3, 6, yl[0])

    c.set(1, 7, yl[0])
    c.set(2, 7, yl[3])
    c.set(3, 7, yl[4])
    c.set(4, 7, yl[0])

    c.set(2, 8, yl[0])
    c.set(3, 8, yl[3])
    c.set(4, 8, yl[5])
    c.set(5, 8, yl[4])
    c.set(6, 8, yl[0])

    c.set(3, 9, yl[0])
    c.set(4, 9, yl[3])
    c.set(5, 9, yl[4])
    c.set(6, 9, yl[5])
    c.set(7, 9, yl[4])

    # Fan widening on left side leading into the log bed (x=5..9)
    c.set(7, 6, yl[0])
    c.set(8, 5, yl[0])
    c.set(9, 4, yl[0])

    c.set(7, 7, yl[4])
    c.set(8, 6, yl[5])
    c.set(8, 7, yl[4])
    c.set(9, 5, yl[5])
    c.hline(8, 9, 8, yl[4])
    c.hline(8, 9, 9, yl[3])

    c.set(4, 10, yl[0])
    c.set(5, 10, org[2])
    c.set(6, 10, yl[3])
    c.hline(7, 9, 10, yl[4])

    c.set(5, 11, yl[0])
    c.set(6, 11, org[2])
    c.hline(7, 9, 11, yl[5])

    c.hline(6, 7, 12, yl[0])
    c.hline(8, 9, 12, org[2])
    c.hline(8, 9, 13, yl[0])

    # Mid sled bed & runner rim under the 3 birch logs (x=10..30)
    c.hline(10, 30, 10, yl[3])
    c.hline(10, 30, 11, yl[4])
    c.hline(10, 30, 12, org[2])
    for rx in (12, 19, 26):
        c.set(rx, 12, org[3])
    c.hline(10, 30, 13, yl[0])

    # Projecting golden split ginkgo leaf tip (x=31..46)
    # Upper/back lobe of the ginkgo fan (above the split V-notch, x=31..45, y=2..6)
    upper_bounds = {
        31: (3, 6),
        32: (3, 6),
        33: (2, 6),
        34: (2, 6),
        35: (2, 6),
        36: (2, 6),
        37: (2, 6),
        38: (2, 6),
        39: (2, 5),
        40: (2, 5),
        41: (2, 5),
        42: (2, 5),
        43: (2, 5),
        44: (3, 5),
        45: (3, 5),
    }
    for x, (yt, yb) in upper_bounds.items():
        for y in range(yt, yb + 1):
            if y == yt:
                col = yl[0]
            elif x == 45:
                col = yl[0]
            elif x >= 39 and y == yb:
                col = yl[0]  # Crisp outline forming upper lip of the split notch
            elif x == 38 and y == 6:
                col = yl[0]  # Apex of V-split
            else:
                if x <= 32:
                    col = yl[2] if y == 3 else org[2]  # Log cast shadow
                else:
                    col = yl[5] if y == yt + 1 and x <= 42 else yl[4]
                    if x >= 41 and y == yb - 1:
                        col = yl[3]
            c.set(x, y, col)

    # Lower/front lobe of the ginkgo fan (below the split V-notch, x=31..46, y=7..13)
    # Note: at x=39..45, y=6 (and y=7 for x=40..45) remain TRANSPARENT, creating a crisp open split tip!
    lower_bounds = {
        31: (7, 13),
        32: (7, 13),
        33: (7, 13),
        34: (7, 13),
        35: (7, 13),
        36: (7, 13),
        37: (7, 13),
        38: (7, 13),
        39: (7, 13),
        40: (8, 13),
        41: (8, 13),
        42: (8, 13),
        43: (8, 13),
        44: (8, 13),
        45: (8, 12),
        46: (9, 11),
    }
    for x, (yt, yb) in lower_bounds.items():
        for y in range(yt, yb + 1):
            if y == yb:
                col = yl[0]  # Bottom sled runner outline
            elif x == 46:
                col = yl[0]  # Far-right rounded lobe tip outline
            elif x >= 39 and y == yt:
                col = yl[0]  # Lower lip outline of the split V-notch
            elif y == yb - 1:
                # 3D front edge thickness of the golden leaf sled
                col = org[2] if x <= 41 else yl[1]
                if x == 45:
                    col = yl[3]
            else:
                if x <= 32:
                    col = org[2] if y <= 9 else yl[2]  # Cast shadow next to Log 3
                elif y == yb - 2:
                    col = yl[5] if x <= 42 else yl[4]  # Bright front bevel highlight
                else:
                    col = yl[4] if (x + y) % 5 != 0 else yl[3]
                    if x >= 43 and y == yt + 1:
                        col = yl[5]
            c.set(x, y, col)

    # Radiating golden ginkgo fan veins across the projecting leaf top plane
    for vx, vy in ((34, 4), (36, 4), (38, 3), (40, 3)):
        c.set(vx, vy, yl[2])
    for vx, vy in ((34, 8), (36, 8), (38, 9), (40, 9), (42, 10)):
        c.set(vx, vy, org[3])
    for vx, vy in ((34, 10), (37, 10), (40, 11)):
        c.set(vx, vy, yl[2])

    # 3. Three birch logs crosswise on the sled with pale cut ends facing forward
    draw_birch_log(c, cx=13, variant=0)
    draw_birch_log(c, cx=20, variant=1)
    draw_birch_log(c, cx=27, variant=2)

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-petal-fan-quilt-rack", (48, 32), build_petal_fan_quilt_rack),
        ("fa-acorn-pommel-gym-bench", (48, 32), build_acorn_pommel_gym_bench),
        ("fa-ginkgo-leaf-firewood-sled", (48, 16), build_ginkgo_leaf_firewood_sled),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_image(img, expected_size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()