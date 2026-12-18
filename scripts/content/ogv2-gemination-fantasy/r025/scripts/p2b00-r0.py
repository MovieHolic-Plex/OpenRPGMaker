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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


class PixelCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)
        self.pix = self.img.load()

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = color

    def hline(self, x1, x2, y, color):
        if 0 <= y < self.h:
            xa = max(0, min(x1, x2))
            xb = min(self.w - 1, max(x1, x2))
            for x in range(xa, xb + 1):
                self.pix[x, y] = color

    def vline(self, x, y1, y2, color):
        if 0 <= x < self.w:
            ya = max(0, min(y1, y2))
            yb = min(self.h - 1, max(y1, y2))
            for y in range(ya, yb + 1):
                self.pix[x, y] = color

    def rect(self, x1, y1, x2, y2, color):
        self.draw.rectangle([x1, y1, x2, y2], fill=color)

    def poly(self, pts, color):
        self.draw.polygon(pts, fill=color)


def draw_apothecary_dropper_flask():
    c = PixelCanvas(32, 48)
    fw = PAL["floorwood"]
    orng = PAL["orange"]
    yel = PAL["yellow"]
    strw = PAL["straw"]
    crm = PAL["cream"]
    kuro = PAL["kuro"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow (offset slightly down-right)
    c.hline(26, 27, 42, pav[0])
    c.hline(6, 28, 43, pav[0])
    c.hline(8, 26, 43, ink[0])
    c.hline(6, 28, 44, pav[0])
    c.hline(8, 27, 44, ink[0])
    c.hline(7, 27, 45, pav[0])
    c.hline(9, 25, 45, ink[0])
    c.hline(9, 25, 46, pav[0])

    # 2. Square amber bottle with clipped shoulders (y = 17..45, x = 5..26)
    bottle_bounds = {
        17: (9, 22),
        18: (8, 23),
        19: (7, 24),
        20: (6, 25),
    }
    for y in range(21, 43):
        bottle_bounds[y] = (5, 26)
    bottle_bounds[43] = (6, 25)
    bottle_bounds[44] = (7, 24)
    bottle_bounds[45] = (8, 23)

    # Base fill and material outline
    for y, (xl, xr) in bottle_bounds.items():
        if y in (17, 45):
            c.hline(xl, xr, y, fw[0])
        else:
            c.hline(xl + 1, xr - 1, y, orng[2])
            left_out = orng[0] if y <= 25 else fw[0]
            c.px(xl, y, left_out)
            c.px(xr, y, fw[0])

    # Top deck & clipped 3/4 shoulder planes (y = 18..25)
    for y in range(18, 22):
        xl, xr = bottle_bounds[y]
        # Flat upper shoulder deck around neck
        c.hline(9, 15, y, orng[4])
        c.hline(16, 22, y, orng[3])
        # Left clipped shoulder slope (bright top-left light)
        if xl + 1 <= 8:
            c.hline(xl + 1, 8, y, orng[5])
        # Right clipped shoulder slope (shaded)
        if 23 <= xr - 1:
            c.hline(23, xr - 1, y, orng[2])
            if xr - 1 >= 24:
                c.px(xr - 1, y, orng[1])

    # Front & corner clipped shoulder facets sloping into vertical walls (y = 22..25)
    c.hline(6, 8, 22, orng[5])
    c.hline(9, 16, 22, orng[5])
    c.hline(17, 22, 22, orng[4])
    c.hline(23, 24, 22, orng[2])
    c.px(25, 22, orng[1])

    for y in (23, 24):
        c.hline(6, 7, y, orng[5])
        c.hline(8, 16, y, orng[4])
        c.hline(17, 22, y, orng[3])
        c.hline(23, 24, y, orng[2])
        c.px(25, y, orng[1])

    # Specular glints on top-left clipped shoulder facet
    c.px(7, 21, crm[6])
    c.px(7, 22, crm[6])
    c.px(8, 22, crm[6])

    # Crisp horizontal shoulder crease ridge at y = 25 where vertical front face starts
    c.px(6, 25, orng[4])
    c.px(7, 25, crm[6])
    c.hline(8, 12, 25, crm[6])
    c.hline(13, 17, 25, orng[5])
    c.hline(18, 22, 25, orng[4])
    c.px(23, 25, orng[2])
    c.px(24, 25, orng[1])
    c.px(25, 25, fw[1])

    # Collar cast shadow onto amber top deck
    c.hline(12, 21, 21, orng[2])
    c.hline(19, 21, 20, orng[1])

    # Vertical bottle body walls & clipped vertical corner chamfers (y = 26..42)
    for y in range(26, 43):
        # Left corner chamfer (lit)
        c.px(6, y, orng[3] if y < 37 else orng[2])
        c.px(7, y, orng[5] if y < 36 else orng[4])
        # Right corner chamfer (deep amber shadow)
        c.px(24, y, orng[1])
        c.px(25, y, fw[1])

    # Specular vertical glass streak on left chamfer
    c.vline(7, 27, 32, crm[6])

    # Upper inner glass cavity above liquid (y = 26..29)
    for y in range(26, 30):
        c.hline(8, 14, y, orng[3])
        c.hline(15, 20, y, orng[2])
        c.hline(21, 23, y, orng[1])

    # 3/4 elliptical medicine meniscus inside amber bottle (y = 28..30)
    c.hline(10, 21, 28, orng[3])
    c.hline(9, 15, 29, orng[4])
    c.hline(16, 22, 29, orng[3])
    c.hline(8, 14, 30, orng[5])
    c.hline(15, 20, 30, orng[4])
    c.hline(21, 23, 30, orng[2])

    # Deep amber medicine volume & internal golden glow (y = 31..41)
    for y in range(31, 42):
        c.hline(8, 9, y, orng[3] if y < 39 else orng[2])
        c.hline(10, 17, y, orng[2])
        c.hline(18, 21, y, orng[1])
        c.hline(22, 23, y, fw[1])

    # Internal amber transmission glow in lower-left belly
    c.rect(10, 36, 17, 40, orng[3])
    c.hline(11, 16, 39, orng[4])
    c.hline(11, 17, 40, orng[4])
    c.hline(12, 15, 40, orng[5])

    # Faint submerged glass dropper pipette stem visible through amber glass
    for y in range(26, 38):
        c.px(15, y, orng[1] if y >= 30 else orng[2])
        c.px(16, y, fw[1] if y >= 30 else orng[1])
    c.px(15, 38, orng[4])
    c.px(16, 38, orng[1])
    c.px(15, 39, fw[1])

    # Thick glass base (y = 42..44)
    c.hline(7, 9, 42, orng[2])
    c.hline(10, 18, 42, orng[4])
    c.hline(19, 24, 42, orng[1])
    c.hline(7, 24, 43, fw[1])
    c.hline(9, 15, 43, orng[1])
    c.hline(8, 23, 44, fw[1])

    # 3. Knurled brass collar around bottle neck (y = 14..20, x = 10..21)
    c.hline(12, 19, 20, yel[0])
    c.px(11, 19, yel[0])
    c.px(20, 19, yel[0])
    collar_row_19 = [yel[3], yel[4], yel[3], yel[2], yel[3], yel[2], yel[1], strw[1]]
    for i, col in enumerate(collar_row_19):
        c.px(12 + i, 19, col)

    collar_knurl = [yel[3], yel[5], yel[4], yel[2], yel[4], yel[3], yel[2], yel[2], yel[1], strw[1]]
    for y in range(16, 19):
        c.px(10, y, yel[0])
        c.px(21, y, yel[0])
        for i, col in enumerate(collar_knurl):
            c.px(11 + i, y, col)

    # Top rolled 3/4 rim of brass collar (y = 14..15)
    c.px(10, 15, yel[0])
    c.px(21, 15, yel[0])
    c.hline(11, 14, 15, yel[5])
    c.hline(15, 17, 15, yel[4])
    c.hline(18, 19, 15, yel[3])
    c.px(20, 15, yel[1])
    c.px(11, 14, yel[0])
    c.px(20, 14, yel[0])

    # 4. Large pear-shaped black rubber bulb rising from neck (y = 2..15, x = 8..23)
    bulb_bounds = {
        2: (13, 18),
        3: (11, 20),
        4: (10, 21),
        5: (9, 22),
        6: (9, 22),
        7: (8, 23),
        8: (8, 23),
        9: (8, 23),
        10: (8, 23),
        11: (9, 22),
        12: (10, 21),
        13: (11, 20),
        14: (11, 20),
        15: (12, 19),
    }
    for y, (xl, xr) in bulb_bounds.items():
        if y in (2, 15):
            c.hline(xl, xr, y, kuro[0])
        else:
            c.px(xl, y, kuro[0])
            c.px(xr, y, kuro[0])
            for x in range(xl + 1, xr):
                # Smooth 3/4 top-left spherical/pear shading
                dx = (x - 13.0) / 4.8
                dy = (y - 6.0) / 3.8
                d2 = dx * dx + dy * dy
                if x >= xr - 2 or (y >= 12 and x >= 15):
                    col = kuro[1]
                elif d2 < 0.22:
                    col = kuro[5]
                elif d2 < 0.58:
                    col = kuro[4]
                elif d2 < 1.15:
                    col = kuro[3]
                elif x >= xr - 3 or y >= 11:
                    col = kuro[1]
                else:
                    col = kuro[2]
                c.px(x, y, col)

    # Molded rubber ring bead where bulb grips inside the brass collar (y = 13..14)
    c.hline(12, 15, 13, kuro[3])
    c.hline(16, 18, 13, kuro[2])
    c.hline(12, 16, 14, kuro[2])
    c.hline(17, 19, 14, kuro[1])

    # Crisp satin rubber specular glint on upper-left dome
    c.px(12, 5, kuro[6])
    c.px(13, 5, kuro[6])
    c.px(12, 6, kuro[6])

    return c.img


def draw_ginger_root():
    c = PixelCanvas(32, 16)
    yel = PAL["yellow"]
    ced = PAL["cedar"]
    cha = PAL["cha"]
    crm = PAL["cream"]
    pnk = PAL["pink"]
    brk = PAL["brick"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow under the three knuckles
    c.hline(4, 8, 14, pav[0])
    c.hline(12, 18, 14, pav[0])
    c.hline(21, 28, 14, pav[0])
    c.hline(3, 9, 13, ink[0])
    c.hline(10, 11, 13, pav[0])
    c.hline(12, 17, 13, ink[0])
    c.hline(18, 19, 13, pav[0])
    c.hline(20, 29, 13, ink[0])
    c.hline(3, 9, 12, ink[0])
    c.hline(20, 29, 12, ink[0])

    # 2. Three blunt ochre knuckles lying lengthwise (x = 1..30)
    col_spans = {
        # Knuckle 1 (left blunt lobe)
        1: (6, 10),
        2: (5, 11),
        3: (4, 12),
        4: (4, 12),
        5: (4, 12),
        6: (4, 12),
        7: (4, 12),
        8: (4, 12),
        9: (5, 11),
        # Knuckle 2 (plump center blunt lobe)
        10: (4, 12),
        11: (3, 12),
        12: (3, 13),
        13: (3, 13),
        14: (3, 13),
        15: (3, 13),
        16: (3, 13),
        17: (3, 12),
        18: (4, 11),
        # Knuckle 3 + right cut stem
        19: (4, 12),
        20: (3, 12),
        21: (3, 12),
        22: (3, 12),
        23: (3, 12),
        24: (4, 12),
        25: (5, 12),
        26: (5, 12),
    }

    for x, (yt, yb) in col_spans.items():
        if x == 1:
            c.vline(x, yt, yb, yel[0])
            continue
        c.px(x, yt, yel[0])
        c.px(x, yb, yel[0])
        for y in range(yt + 1, yb):
            rel = y - yt
            if rel == 1:
                col = ced[5]
            elif rel == 2:
                col = ced[5] if x in (3, 4, 5, 6, 12, 13, 14, 15, 20, 21, 22) else cha[6]
            elif rel == 3:
                col = ced[4]
            elif y == yb - 1:
                col = yel[1]
            elif y == yb - 2:
                col = yel[2]
            else:
                col = ced[3]
            c.px(x, y, col)

    # Top-plane highlights on each of the three blunt knuckles (3/4 top view)
    for hx in (4, 5, 6):
        c.px(hx, 5, ced[6])
    c.px(5, 6, ced[6])

    for hx in (12, 13, 14, 15):
        c.px(hx, 4, ced[6])
    c.px(13, 5, ced[6])
    c.px(14, 5, ced[6])

    for hx in (20, 21, 22):
        c.px(hx, 4, ced[6])
    c.px(21, 5, ced[6])

    # Blunt left tip rounding highlight
    c.px(2, 6, ced[5])
    c.px(2, 7, ced[4])
    c.px(2, 10, yel[1])

    # Creases separating the three blunt knuckles + papery ginger growth rings
    # Crease 1 (between Knuckle 1 and Knuckle 2)
    c.px(9, 6, ced[3])
    c.px(9, 8, yel[1])
    c.px(9, 9, yel[1])
    c.px(9, 10, yel[0])
    c.px(10, 10, yel[1])
    c.px(10, 11, yel[0])

    # Crease 2 (between Knuckle 2 and Knuckle 3)
    c.px(18, 6, ced[3])
    c.px(18, 8, yel[1])
    c.px(18, 9, yel[1])
    c.px(18, 10, yel[0])
    c.px(19, 10, yel[1])
    c.px(19, 11, yel[0])

    # Papery nodal rings curving over the top and front belly
    c.px(5, 7, ced[3])
    c.px(5, 8, yel[2])
    c.px(5, 9, yel[1])

    c.px(13, 6, ced[4])
    c.px(13, 7, ced[3])
    c.px(13, 8, yel[2])
    c.px(13, 9, yel[1])
    c.px(13, 10, yel[1])

    c.px(16, 6, ced[4])
    c.px(16, 7, ced[3])
    c.px(16, 8, yel[1])
    c.px(16, 9, yel[1])

    c.px(22, 6, ced[3])
    c.px(22, 7, yel[2])
    c.px(22, 8, yel[1])
    c.px(22, 9, yel[1])

    # 3. Pink buds along the upper edge of the three knuckles (outlined with pink[0])
    # Bud 1 (x = 4..7, y = 2..4)
    c.px(5, 2, pnk[0])
    c.px(6, 2, pnk[0])
    c.px(4, 3, pnk[0])
    c.px(7, 3, pnk[0])
    c.px(5, 3, pnk[5])
    c.px(6, 3, pnk[4])
    c.px(4, 4, pnk[1])
    c.px(5, 4, pnk[4])
    c.px(6, 4, pnk[3])
    c.px(7, 4, pnk[2])
    c.px(5, 5, brk[5])

    # Bud 2 (x = 12..16, y = 1..3)
    c.hline(13, 15, 1, pnk[0])
    c.px(12, 2, pnk[0])
    c.px(16, 2, pnk[0])
    c.px(13, 2, pnk[5])
    c.px(14, 2, pnk[4])
    c.px(15, 2, pnk[3])
    c.px(12, 3, pnk[1])
    c.px(13, 3, pnk[4])
    c.px(14, 3, pnk[3])
    c.px(15, 3, pnk[2])
    c.px(16, 3, brk[4])
    c.px(14, 4, brk[5])

    # Bud 3 (x = 20..23, y = 1..3)
    c.px(21, 1, pnk[0])
    c.px(22, 1, pnk[0])
    c.px(20, 2, pnk[0])
    c.px(23, 2, pnk[0])
    c.px(21, 2, pnk[5])
    c.px(22, 2, pnk[4])
    c.px(20, 3, pnk[1])
    c.px(21, 3, pnk[4])
    c.px(22, 3, pnk[3])
    c.px(23, 3, pnk[2])
    c.px(21, 4, brk[5])

    # 4. Angled 3/4 elliptical butter-yellow cut end (x = 25..30, y = 5..12)
    # Outer cut rim outline
    c.hline(26, 29, 5, yel[0])
    c.vline(30, 6, 10, yel[0])
    c.px(29, 11, yel[0])
    c.hline(26, 28, 12, yel[0])

    # Inner peel bevel separating ochre skin from cut cross-section
    c.px(26, 6, yel[1])
    c.vline(25, 7, 10, yel[1])
    c.px(26, 11, yel[1])

    # Moist butter-yellow interior flesh + subtle fibrous vascular ring
    c.px(27, 6, crm[6])
    c.px(28, 6, yel[5])
    c.px(29, 6, yel[4])

    c.px(26, 7, yel[5])
    c.px(27, 7, crm[6])
    c.px(28, 7, yel[5])
    c.px(29, 7, yel[5])

    c.px(26, 8, yel[5])
    c.px(27, 8, yel[4])
    c.px(28, 8, yel[4])
    c.px(29, 8, yel[5])

    c.px(26, 9, yel[5])
    c.px(27, 9, yel[4])
    c.px(28, 9, yel[4])
    c.px(29, 9, yel[4])

    c.px(26, 10, yel[4])
    c.px(27, 10, yel[5])
    c.px(28, 10, yel[4])
    c.px(29, 10, yel[3])

    c.px(27, 11, yel[4])
    c.px(28, 11, yel[3])

    return c.img


def draw_poppy_oil_dispenser():
    c = PixelCanvas(32, 48)
    wood = PAL["wood"]
    soil = PAL["soil"]
    ced = PAL["cedar"]
    yel = PAL["yellow"]
    orng = PAL["orange"]
    fw = PAL["floorwood"]
    strw = PAL["straw"]
    crm = PAL["cream"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow under oak cradle feet & front tap
    c.hline(6, 27, 43, pav[0])
    c.hline(5, 27, 44, pav[0])
    c.hline(6, 11, 44, ink[0])
    c.hline(20, 26, 44, ink[0])
    c.hline(6, 27, 45, pav[0])
    c.hline(6, 11, 45, ink[0])
    c.hline(21, 26, 45, ink[0])
    c.hline(7, 11, 46, pav[0])
    c.hline(14, 18, 46, pav[0])
    c.hline(21, 26, 46, pav[0])

    # 2. Back wings of short oak cradle (wrapping behind glass lower belly)
    # Left back wing
    c.rect(5, 31, 8, 35, wood[0])
    c.hline(6, 8, 32, wood[6])
    c.hline(6, 8, 33, wood[5])
    # Right back wing
    c.rect(23, 31, 26, 35, wood[0])
    c.hline(23, 25, 32, wood[5])
    c.hline(23, 25, 33, wood[4])

    # 3. Tall teardrop of honey-colored glass (y = 8..37)
    glass_bounds = {
        8: (11, 20),
        9: (10, 21),
        10: (11, 20),
        11: (12, 19),
        12: (12, 19),
        13: (11, 20),
        14: (11, 20),
        15: (10, 21),
        16: (10, 21),
        17: (9, 22),
        18: (9, 22),
        19: (8, 23),
        20: (8, 23),
        21: (7, 24),
        22: (7, 24),
    }
    for y in range(23, 32):
        glass_bounds[y] = (6, 25)
    glass_bounds[32] = (7, 24)
    glass_bounds[33] = (7, 24)
    glass_bounds[34] = (8, 23)
    glass_bounds[35] = (8, 23)
    glass_bounds[36] = (10, 21)
    glass_bounds[37] = (12, 19)

    for y, (xl, xr) in glass_bounds.items():
        c.px(xl, y, yel[0])
        c.px(xr, y, fw[0] if y >= 19 else yel[0])
        for x in range(xl + 1, xr):
            if y <= 10:
                # Flared glass mouth collar
                col = yel[5] if x <= 14 else (yel[4] if x <= 17 else yel[2])
            elif y <= 12:
                # Cork plug faintly visible through honey glass neck
                col = orng[3] if x <= 15 else orng[2]
            elif y <= 16:
                # Airy upper honey-glass cone above oil level
                if x >= xr - 2:
                    col = yel[2]
                elif x <= xl + 2:
                    col = yel[5]
                else:
                    col = crm[4] if x <= 16 else yel[4]
            else:
                # Plump lower teardrop filled with golden-honey poppy oil
                dx = (x - 13.0) / 6.5
                dy = (y - 24.0) / 7.5
                d2 = dx * dx + dy * dy
                if x >= xr - 2 or y >= 35:
                    col = yel[1]
                elif x >= xr - 4:
                    col = orng[2]
                elif d2 < 0.35:
                    col = yel[4]
                elif d2 < 0.85:
                    col = orng[4]
                elif d2 < 1.35:
                    col = yel[3]
                else:
                    col = orng[3]
            c.px(x, y, col)

    # Flared glass mouth lip front highlight (y = 9..10)
    c.hline(11, 13, 9, crm[6])
    c.hline(14, 16, 9, yel[5])
    c.hline(12, 15, 10, yel[4])

    # 3/4 elliptical top plane of the honey oil inside the teardrop (y = 16..19)
    c.hline(11, 20, 16, orng[4])
    c.hline(10, 15, 17, yel[5])
    c.hline(16, 19, 17, yel[4])
    c.hline(20, 21, 17, orng[4])
    c.hline(10, 15, 18, yel[5])
    c.hline(16, 19, 18, yel[4])
    c.hline(20, 21, 18, orng[3])
    # Crisp front meniscus rim
    c.hline(10, 12, 19, crm[6])
    c.hline(13, 17, 19, yel[5])
    c.hline(18, 20, 19, yel[4])
    c.hline(21, 22, 19, orng[3])

    # Subsurface golden honey refraction bounce on lower-right curve
    for ry, rx in ((29, 22), (30, 22), (31, 22), (32, 21), (33, 21), (33, 20), (34, 19), (34, 20)):
        c.px(rx, ry, yel[4])

    # Curved teardrop specular window following left contour
    for sx, sy in ((11, 14), (10, 15), (10, 16), (9, 17), (9, 18), (8, 20), (8, 21), (7, 24), (7, 25), (7, 26), (7, 27), (7, 28), (7, 29), (8, 30), (8, 31)):
        c.px(sx, sy, yel[5])
    for sx, sy in ((9, 18), (8, 21), (8, 22), (8, 23), (8, 24), (8, 25), (8, 26), (8, 27), (8, 28)):
        c.px(sx, sy, crm[6])

    # 4. Cork crown stopper at top of neck (y = 2..8, x = 11..20, outlined with soil[0])
    c.hline(13, 18, 2, soil[0])
    for y in (3, 4):
        c.px(11, y, soil[0])
        c.px(20, y, soil[0])
        c.hline(12, 15, y, ced[6])
        c.hline(16, 18, y, ced[5])
        c.px(19, y, ced[4])
    c.px(16, 4, soil[3])
    c.px(13, 3, crm[5])

    # Front lip of cork crown top plane (y = 5)
    c.px(11, 5, soil[0])
    c.px(20, 5, soil[0])
    c.hline(12, 15, 5, ced[6])
    c.hline(16, 18, 5, ced[5])
    c.px(19, 5, soil[4])

    # Flared crown vertical ribs (y = 6..7)
    c.px(11, 6, soil[0])
    c.px(20, 6, soil[0])
    crown_rib_row = [ced[5], soil[3], ced[5], ced[4], soil[3], ced[4], soil[3], soil[2]]
    for i, col in enumerate(crown_rib_row):
        c.px(12 + i, 6, col)

    c.px(12, 7, soil[0])
    c.px(19, 7, soil[0])
    c.hline(13, 14, 7, ced[4])
    c.hline(15, 16, 7, soil[4])
    c.px(17, 7, soil[3])
    c.px(18, 7, soil[2])

    # Seated junction line inside glass lip (y = 8)
    c.hline(13, 18, 8, soil[0])

    # 5. Short oak cradle front structure (posts, 3/4 top ledge, front rail & feet)
    # Left stout corner post (x = 5..9, y = 32..45)
    c.hline(6, 8, 32, wood[0])
    for y in (33, 34):
        c.px(5, y, wood[0])
        c.px(9, y, wood[0])
        c.hline(6, 8, y, wood[6])
    for y in range(35, 45):
        c.px(5, y, wood[0])
        c.px(6, y, wood[5] if y < 42 else wood[4])
        c.px(7, y, wood[4] if y < 43 else wood[3])
        c.px(8, y, wood[3])
        c.px(9, y, wood[3] if y < 42 else wood[2])
    c.vline(10, 42, 44, wood[0])
    c.hline(5, 10, 45, wood[0])

    # Right stout corner post (x = 22..26, y = 32..45)
    c.hline(23, 25, 32, wood[0])
    for y in (33, 34):
        c.px(22, y, wood[0])
        c.px(26, y, wood[0])
        c.hline(23, 25, y, wood[5])
    for y in range(35, 45):
        c.px(22, y, wood[3] if y < 42 else wood[2])
        c.px(23, y, wood[4] if y < 41 else wood[3])
        c.px(24, y, wood[3] if y < 42 else wood[2])
        c.px(25, y, wood[1])
        c.px(26, y, wood[0])
    c.vline(21, 42, 44, wood[0])
    c.hline(21, 26, 45, wood[0])

    # Front curved oak cradle rail hugging lower glass bulb (x = 9..22, y = 34..42)
    c.px(9, 34, wood[0])
    c.px(10, 34, wood[0])
    c.px(21, 34, wood[0])
    c.px(22, 34, wood[0])
    c.hline(11, 20, 35, wood[0])

    # 3/4 flat top thickness ledge of front oak rail
    c.hline(9, 10, 35, wood[6])
    c.hline(21, 22, 35, wood[5])
    c.hline(9, 14, 36, wood[6])
    c.hline(15, 19, 36, wood[5])
    c.hline(20, 22, 36, wood[4])

    # Wood-grained front apron of oak cradle (y = 37..41)
    c.hline(9, 13, 37, wood[5])
    c.hline(14, 19, 37, wood[4])
    c.hline(20, 22, 37, wood[3])

    c.hline(9, 15, 38, wood[4])
    c.hline(16, 22, 38, wood[3])
    c.hline(10, 12, 38, wood[5])

    c.hline(9, 14, 39, wood[3])
    c.hline(15, 22, 39, wood[2])
    c.hline(18, 20, 39, wood[3])

    c.hline(9, 13, 40, wood[3])
    c.hline(14, 22, 40, wood[2])

    c.hline(10, 21, 41, wood[1])
    c.hline(11, 20, 42, wood[0])

    # Cast shadow of protruding front tap onto glass & oak rail
    for sy in range(32, 35):
        c.px(19, sy, fw[1])
        c.px(20, sy, orng[1])
    for sy in range(36, 41):
        c.px(18, sy, wood[1])
        c.px(19, sy, wood[1])
    c.hline(15, 18, 41, wood[1])

    # 6. Broad downturned brass tap at the front (x = 12..19, y = 25..40, outlined in straw[0])
    # Escutcheon collar on lower front glass belly (y = 29..34)
    c.hline(13, 18, 29, strw[0])
    for y in range(30, 34):
        c.px(12, y, strw[0])
        c.px(19, y, strw[0])
        c.px(13, y, strw[4])
        c.hline(14, 17, y, strw[3])
        c.px(18, y, strw[1])
    c.hline(13, 18, 34, strw[0])

    # Top T-handle valve key (y = 25..28) showing 3/4 top face
    c.hline(13, 18, 25, strw[0])
    c.px(12, 26, strw[0])
    c.px(19, 26, strw[0])
    c.hline(13, 15, 26, strw[5])
    c.hline(16, 17, 26, strw[4])
    c.px(18, 26, strw[3])

    c.px(12, 27, strw[0])
    c.px(19, 27, strw[0])
    c.hline(13, 14, 27, strw[3])
    c.hline(15, 16, 27, strw[4])
    c.hline(17, 18, 27, strw[1])

    c.hline(12, 13, 28, strw[0])
    c.hline(18, 19, 28, strw[0])
    c.px(14, 28, strw[0])
    c.px(15, 28, strw[5])
    c.px(16, 28, strw[2])
    c.px(17, 28, strw[0])

    # Broad curved elbow & downturned brass spout (x = 13..18, y = 31..40)
    c.px(13, 31, strw[0])
    c.px(18, 31, strw[0])
    c.hline(14, 15, 31, crm[6])
    c.px(16, 31, strw[5])
    c.px(17, 31, strw[3])

    for y in (32, 33):
        c.px(13, y, strw[0])
        c.px(18, y, strw[0])
        c.px(14, y, strw[5])
        c.px(15, y, strw[5])
        c.px(16, y, strw[4])
        c.px(17, y, strw[2])

    for y in range(34, 38):
        c.px(13, y, strw[0])
        c.px(18, y, strw[0])
        c.px(14, y, strw[5])
        c.px(15, y, strw[4])
        c.px(16, y, strw[3])
        c.px(17, y, strw[1])

    # Rolled brass nozzle lip & downturned bore opening (y = 38..40)
    c.px(13, 38, strw[0])
    c.px(18, 38, strw[0])
    c.px(14, 38, crm[6])
    c.px(15, 38, strw[5])
    c.px(16, 38, strw[4])
    c.px(17, 38, strw[2])

    c.px(13, 39, strw[0])
    c.px(18, 39, strw[0])
    c.px(14, 39, strw[1])
    c.px(15, 39, strw[0])
    c.px(16, 39, strw[0])
    c.px(17, 39, strw[1])

    c.hline(14, 17, 40, strw[0])

    return c.img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    pix = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-apothecary-dropper-flask", (32, 48), draw_apothecary_dropper_flask()),
        ("fa-ginger-root", (32, 16), draw_ginger_root()),
        ("fa-poppy-oil-dispenser", (32, 48), draw_poppy_oil_dispenser()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()