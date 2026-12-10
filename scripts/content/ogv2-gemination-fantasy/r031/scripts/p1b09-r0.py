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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


class PixelCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def put(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def hline(self, x1, x2, y, color):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.put(x, y, color)

    def vline(self, x, y1, y2, color):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.put(x, y, color)

    def rect(self, x1, y1, x2, y2, color):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.hline(x1, x2, y, color)

    def poly(self, pts, fill, outline=None):
        self.draw.polygon(pts, fill=fill, outline=outline)


def draw_hunters_moccasin_basket():
    c = PixelCanvas(32, 16)
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    cd = PAL["cedar"]
    cr = PAL["cream"]
    ch = PAL["cha"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow under the low bark basket
    c.hline(4, 27, 14, ink[1])
    c.hline(6, 25, 14, ink[0])
    c.hline(6, 25, 15, ink[1])
    c.hline(9, 22, 15, ink[0])
    c.put(3, 13, ink[1])
    c.put(28, 13, ink[1])

    # 2. Low bark basket geometry (back rim, interior cavity, dipped front rim, bark front/sides)
    for x in range(2, 30):
        dx = abs(x - 15.5)
        if dx <= 7.5:
            y_back = 2
        elif dx <= 10.5:
            y_back = 3
        elif dx <= 12.5:
            y_back = 4
        else:
            y_back = 5

        if dx <= 6.5:
            y_rim = 10
        elif dx <= 8.5:
            y_rim = 9
        elif dx <= 9.5:
            y_rim = 8
        elif dx <= 10.5:
            y_rim = 7
        elif dx <= 11.5:
            y_rim = 6
        else:
            y_rim = 5

        if dx <= 7.5:
            y_bot = 13
        elif dx <= 9.5:
            y_bot = 12
        elif dx <= 11.5:
            y_bot = 11
        elif dx <= 12.5:
            y_bot = 10
        else:
            y_bot = 8

        # Back rim & dark interior cavity
        c.put(x, y_back, dw[0])
        if y_back + 1 < y_rim:
            rim_col = wd[5] if x < 16 else wd[3]
            if x % 3 == 1:
                rim_col = cd[5] if x < 16 else cd[4]
            c.put(x, y_back + 1, rim_col)
            for y in range(y_back + 2, y_rim):
                if dx >= 10.5:
                    c.put(x, y, dw[2] if x < 16 else dw[1])
                else:
                    c.put(x, y, dw[1] if (x + y) % 3 == 0 else dw[0])

        # Dipped front/side wrapped rim
        if x in (2, 29):
            for y in range(y_back, y_bot + 1):
                c.put(x, y, dw[0])
        else:
            front_rim_col = wd[5] if x < 12 else (wd[4] if x < 21 else wd[3])
            if x % 3 == 0:
                front_rim_col = cd[5] if x < 16 else cd[3]
            c.put(x, y_rim, front_rim_col)

            # Exterior bark wall below front/side rim
            for y in range(y_rim + 1, y_bot):
                if x < 10:
                    col = wd[4] if (x + y) % 3 != 0 else wd[3]
                    if y == y_rim + 1 and x < 7:
                        col = wd[5]
                elif x < 22:
                    col = wd[3] if (x + y) % 2 == 0 else dw[3]
                else:
                    col = dw[3] if (x + y) % 3 != 0 else dw[2]
                if x in (5, 11, 16, 21, 26) and y < y_bot:
                    col = dw[2] if x < 16 else dw[1]
                c.put(x, y, col)

            # Basket bottom outline
            c.put(x, y_bot, dw[0])

    # Reinforce outer side outlines where bottom steps
    c.put(3, 9, dw[0])
    c.put(28, 9, dw[0])
    c.put(2, 5, dw[0])
    c.put(29, 5, dw[0])

    # 3. Two soft buckskin moccasins sitting toe-first inside, projecting over the dipped front rim
    left_map = [
        "..OOOOOO..",
        ".O65DD43O.",
        ".O6DDDD4O.",
        ".O565K43O.",
        ".O356L53O.",
        "O4S6654S2O",
        "O52665423O",
        "O5T5544S3O",
        "O542TS232O",
        "O45544332O",
        ".O344332O.",
        "..OOOOOO..",
    ]
    right_map = [
        "..OOOOOO..",
        ".O54DD32O.",
        ".O5DDDD3O.",
        ".O454L32O.",
        ".O345M42O.",
        "O3S5644R2O",
        "O42554322O",
        "O4S5443R2O",
        "O442SR232O",
        "O34543321O",
        ".O343321O.",
        "..OOOOOO..",
    ]
    legend = {
        "O": cd[0],
        "1": cd[1],
        "2": cd[2],
        "3": cd[3],
        "4": cd[4],
        "5": cd[5],
        "6": cd[6],
        "D": ch[0],
        "K": cr[6],
        "L": cr[5],
        "M": cr[4],
        "T": cr[6],
        "S": cr[5],
        "R": cr[4],
    }

    for row_idx, row in enumerate(left_map):
        y = 1 + row_idx
        for col_idx, ch_code in enumerate(row):
            if ch_code != ".":
                c.put(6 + col_idx, y, legend[ch_code])

    for row_idx, row in enumerate(right_map):
        y = 1 + row_idx
        for col_idx, ch_code in enumerate(row):
            if ch_code != ".":
                c.put(16 + col_idx, y, legend[ch_code])

    # Re-tuck outer raised basket side rims slightly in front of outer moccasin heels for 3D depth
    c.put(5, 7, wd[5])
    c.put(5, 8, wd[4])
    c.put(6, 6, dw[0])
    c.put(26, 7, wd[3])
    c.put(26, 8, dw[3])
    c.put(25, 6, dw[0])

    # Cast shadow from overhanging moccasin toes onto the lower front bark wall
    for x in range(8, 14):
        c.put(x, 13, dw[0])
    for x in range(18, 24):
        c.put(x, 13, dw[0])
    c.put(7, 12, dw[1])
    c.put(14, 12, dw[1])
    c.put(17, 12, dw[1])
    c.put(24, 12, dw[1])

    return c.img


def draw_ranger_map_satchel():
    c = PixelCanvas(32, 32)
    ak = PAL["aka"]
    fw = PAL["floorwood"]
    cd = PAL["cedar"]
    cr = PAL["cream"]
    yl = PAL["yellow"]
    tl = PAL["teal"]
    rd = PAL["red"]
    dw = PAL["darkwood"]
    ink = PAL["ink"]

    # 1. Ground contact shadow under satchel gusset base and pooled strap
    c.hline(3, 23, 28, ink[1])
    c.hline(5, 21, 28, ink[0])
    c.hline(5, 22, 29, ink[1])
    c.hline(7, 19, 29, ink[0])
    c.hline(20, 29, 25, ink[1])
    c.hline(21, 30, 26, ink[1])
    c.hline(21, 30, 27, ink[0])
    c.hline(19, 30, 28, ink[0])
    c.hline(19, 29, 29, ink[1])
    c.hline(21, 27, 29, ink[0])
    c.hline(22, 26, 30, ink[1])

    # 2. Left strap attachment loop peeking on left side of satchel
    c.put(3, 15, yl[4])
    c.put(3, 16, yl[2])
    for y in range(17, 26):
        c.put(1, y, fw[0])
        c.put(2, y, fw[4] if y < 22 else fw[3])
        c.put(3, y, fw[2])
    c.put(2, 16, fw[0])
    c.put(2, 26, fw[0])
    c.put(3, 26, fw[1])

    # 3. Open satchel flap thrown up-and-back behind the mouth
    # Rounded flap body tilted back-left (x=2..19, y=6..11)
    c.hline(4, 16, 6, ak[0])
    c.put(3, 7, ak[0])
    c.put(17, 7, ak[0])
    c.put(2, 8, ak[0])
    c.put(18, 8, ak[0])
    c.vline(2, 8, 11, ak[0])
    c.vline(19, 9, 11, ak[0])
    c.put(3, 12, ak[0])

    # Russet outer bound trim of open flap
    c.hline(4, 16, 7, ak[5])
    c.put(3, 8, ak[5])
    c.put(3, 9, ak[4])
    c.put(3, 10, ak[4])
    c.put(3, 11, ak[3])
    c.put(17, 8, ak[4])
    c.put(18, 9, ak[3])
    c.put(18, 10, ak[3])

    # Warm suede inner lining of open flap
    for y in range(8, 11):
        for x in range(4, 18):
            col = cd[5] if (x + y < 16) else (cd[4] if x < 13 else cd[3])
            if y == 10:
                col = cd[2]
            c.put(x, y, col)

    # Unbuckled flap billet strap & brass tip sticking up from the open flap edge
    c.vline(6, 4, 7, ak[0])
    c.vline(8, 4, 7, ak[0])
    c.put(7, 3, yl[0])
    c.put(7, 4, yl[5])
    c.put(7, 5, ak[5])
    c.put(7, 6, ak[1])  # empty buckle hole
    c.put(7, 7, ak[4])

    # 4. Open top compartment throat / hollow mouth
    c.rect(4, 10, 20, 12, dw[0])
    c.hline(5, 19, 10, ak[1])
    c.hline(5, 11, 11, ak[2])  # inner leather divider edge
    c.put(4, 11, ak[0])
    c.put(4, 12, ak[0])
    c.put(21, 11, ak[0])
    c.put(21, 12, ak[0])
    c.put(20, 10, ak[0])

    # 5. Stiff accordion-folded map projecting high above the open flap (x=9..20, y=2..12)
    # 3 crisp folded parchment panels with zig-zag top edge (/\/)
    # Outer left & right map outlines
    c.vline(9, 4, 12, cr[0])
    c.vline(20, 3, 12, cr[0])

    # Panel 1 (left, lit, x=10..12, top slants (10,4)->(12,2))
    p1_top = {10: 3, 11: 2, 12: 2}
    for x, yt in p1_top.items():
        c.put(x, yt, cr[0])
        for y in range(yt + 1, 13):
            c.put(x, y, cr[6] if x < 12 and y < 9 else cr[5])

    # Panel 2 (middle fold angled right/shaded, x=13..16, top slants (13,2)->(16,4))
    p2_top = {13: 2, 14: 3, 15: 3, 16: 4}
    for x, yt in p2_top.items():
        c.put(x, yt, cr[0])
        for y in range(yt + 1, 13):
            c.put(x, y, cr[3] if x in (13, 14) else cr[4])

    # Panel 3 (right fold angled back to light, x=17..19, top slants (17,4)->(19,2))
    p3_top = {17: 3, 18: 2, 19: 2}
    for x, yt in p3_top.items():
        c.put(x, yt, cr[0])
        for y in range(yt + 1, 13):
            c.put(x, y, cr[5] if x == 17 or y < 8 else cr[4])

    # Map cartography details (river, red trail & X landmark, contour ticks)
    for rx, ry, rcol in [
        (10, 6, tl[3]),
        (11, 6, tl[3]),
        (12, 7, tl[2]),
        (13, 7, tl[2]),
        (14, 8, tl[2]),
        (15, 8, tl[3]),
        (17, 8, tl[3]),
        (18, 9, tl[2]),
        (19, 9, tl[2]),
    ]:
        c.put(rx, ry, rcol)

    # Red ranger route & landmark X
    c.put(11, 9, rd[3])
    c.put(12, 10, rd[3])
    c.put(15, 10, rd[2])
    c.put(18, 5, rd[3])
    c.put(19, 6, rd[3])
    c.put(19, 5, rd[2])
    c.put(18, 6, rd[2])
    # Faint survey lines / mountains
    c.put(11, 4, cr[2])
    c.put(12, 4, cr[3])
    c.put(14, 5, cr[2])
    c.put(15, 6, cr[2])
    c.put(17, 11, cr[2])

    # 6. Square Russet Satchel Front Face (x=3..18, y=13..27)
    c.vline(3, 12, 26, ak[0])
    c.hline(4, 18, 27, ak[0])

    # Top lit rim of front compartment wall
    c.hline(4, 11, 13, ak[6])
    c.hline(12, 17, 13, ak[5])

    # Main russet leather front body
    for y in range(14, 27):
        for x in range(4, 18):
            if x + y < 23:
                col = ak[5]
            elif x + y < 34:
                col = ak[4]
            else:
                col = ak[3]
            c.put(x, y, col)

    # Front patch pocket (x=5..16, y=16..25) with recessed top shadow & saddle stitching
    c.hline(6, 15, 15, ak[2])
    c.hline(5, 12, 16, ak[6])
    c.hline(13, 16, 16, ak[5])
    for y in range(17, 25):
        c.put(5, y, ak[6] if y % 2 == 1 else ak[3])
        c.put(16, y, ak[4] if y % 2 == 1 else ak[2])
    for x in range(6, 16):
        c.put(x, 25, ak[4] if x % 2 == 0 else ak[2])
    c.hline(6, 15, 26, ak[2])

    # Lower front keeper strap & unbuckled brass buckle (x=9..12, y=20..26)
    c.rect(10, 24, 11, 26, ak[2])
    c.put(10, 25, ak[3])
    # Brass buckle frame
    c.rect(9, 20, 12, 23, yl[2])
    c.put(9, 20, yl[5])
    c.put(10, 20, yl[4])
    c.put(11, 20, yl[4])
    c.put(9, 21, yl[4])
    c.put(9, 22, yl[3])
    c.put(12, 23, yl[0])
    c.put(11, 23, yl[1])
    c.put(9, 23, yl[1])
    c.put(12, 20, yl[1])
    # Dark leather inside buckle + bright brass prong
    c.put(10, 21, ak[1])
    c.put(11, 21, ak[1])
    c.put(10, 22, ak[2])
    c.put(11, 22, yl[5])

    # 7. Thick Side Gusset on which the square satchel rests (x=18..22, y=11..27)
    # Front-right piped seam
    c.put(18, 12, ak[6])
    for y in range(13, 27):
        c.put(18, y, ak[5] if y < 20 else ak[4])
    # Recessed pleated gusset panels + center crease at x=20
    for y in range(12, 27):
        c.put(19, y, ak[2])
        c.put(20, y, ak[1] if y < 22 else ak[0])
        c.put(21, y, ak[3] if y < 21 else ak[2])
    # Rear-right outer gusset outline & flat bottom gusset base
    c.vline(22, 12, 26, ak[0])
    c.hline(18, 21, 27, ak[0])

    # Gusset strap tab & brass D-ring (x=19..21, y=13..15)
    c.put(20, 13, ak[4])
    c.put(19, 14, yl[4])
    c.put(20, 14, yl[5])
    c.put(21, 14, yl[2])
    c.put(19, 15, yl[3])
    c.put(21, 15, yl[1])

    # 8. Wide leather shoulder strap descending and pooled alongside (x=19..30, y=15..29)
    # Descending strap segment from gusset D-ring (x=20,y=15) sweeping right to (x=27,y=22)
    desc_rows = [
        (15, 20, 21),
        (16, 20, 22),
        (17, 21, 23),
        (18, 22, 24),
        (19, 23, 25),
        (20, 24, 26),
        (21, 25, 28),
    ]
    for y, x1, x2 in desc_rows:
        c.put(x1 - 1, y, fw[0])
        for x in range(x1, x2 + 1):
            c.put(x, y, fw[5] if x == x2 else (fw[4] if x == x1 else fw[3]))
        c.put(x2 + 1, y, fw[0])

    # Back pooled fold curving right then tucking inward (x=22..30, y=22..25)
    c.rect(23, 22, 29, 24, fw[2])
    c.hline(26, 29, 22, fw[4])
    c.put(30, 22, fw[0])
    c.put(30, 23, fw[0])
    c.put(30, 24, fw[0])
    c.hline(23, 28, 23, fw[1])  # dark inner fold crease of pooled strap
    c.put(22, 23, fw[0])
    c.put(22, 24, fw[0])

    # Front wide pooled ribbon coil sweeping across ground alongside satchel (x=19..29, y=24..28)
    c.hline(22, 28, 24, fw[0])
    c.hline(21, 29, 25, fw[5])
    c.put(20, 25, fw[0])
    c.put(30, 25, fw[0])

    c.hline(20, 29, 26, fw[4])
    c.put(19, 26, fw[0])
    c.put(30, 26, fw[0])

    c.hline(19, 28, 27, fw[3])
    c.put(18, 27, ak[0])
    c.put(29, 27, fw[0])
    c.put(19, 27, fw[4])  # rounded strap tip highlight

    c.hline(19, 28, 28, fw[0])

    # Brass adjustment slide buckle resting on the wide pooled strap (x=25..26, y=25..27)
    c.put(25, 25, yl[5])
    c.put(26, 25, yl[4])
    c.put(25, 26, yl[4])
    c.put(26, 26, fw[2])
    c.put(25, 27, yl[2])
    c.put(26, 27, yl[1])

    return c.img


def draw_log_slice_side_table():
    c = PixelCanvas(32, 32)
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    cd = PAL["cedar"]
    cr = PAL["cream"]
    ink = PAL["ink"]

    # 1. Ground contact shadows under each of the three splayed branch feet
    # Rear-center foot shadow (y=24..26)
    c.hline(13, 18, 25, ink[1])
    c.hline(14, 17, 25, ink[0])
    c.hline(14, 17, 26, ink[1])

    # Front-left foot shadow (y=27..29)
    c.hline(3, 8, 28, ink[1])
    c.hline(4, 7, 28, ink[0])
    c.hline(4, 7, 29, ink[1])
    c.put(5, 29, ink[0])

    # Front-right foot shadow (y=27..29)
    c.hline(23, 28, 28, ink[1])
    c.hline(24, 27, 28, ink[0])
    c.hline(24, 27, 29, ink[1])
    c.put(25, 29, ink[0])

    # 2. Three splayed branch legs (drawn before top slab so tops tuck cleanly underneath)
    # Leg 3: Rear-center branch leg (x=14..17, y=18..25)
    for y in range(18, 25):
        c.put(14, y, dw[0])
        if y < 21:
            c.put(15, y, dw[1])
            c.put(16, y, dw[1])
        else:
            c.put(15, y, dw[4] if y % 2 == 0 else wd[2])
            c.put(16, y, dw[2])
        c.put(17, y, dw[0])
    c.hline(14, 17, 25, dw[0])

    # Leg 1: Front-left splayed branch leg (top x~10.5 at y=17 -> foot x~5.5 at y=27)
    for y in range(17, 28):
        lx = 10.5 - (y - 17) * 0.5
        xl = int(math.floor(lx - 1.5))
        if y == 27:
            c.hline(xl, xl + 2, y, dw[0])
        else:
            c.put(xl, y, dw[0])
            if y < 20:
                c.put(xl + 1, y, dw[2])
                c.put(xl + 2, y, dw[1])
            else:
                lit_col = cd[4] if y in (21, 22, 24) else wd[5]
                mid_col = wd[3] if y % 3 != 0 else dw[4]
                c.put(xl + 1, y, lit_col)
                c.put(xl + 2, y, mid_col)
            c.put(xl + 3, y, dw[0])

    # Pruned twig knot on outer front-left leg
    c.put(5, 22, dw[0])
    c.put(5, 23, cd[5])
    c.put(4, 23, dw[0])
    c.put(5, 24, dw[0])

    # Leg 2: Front-right splayed branch leg (top x~20.5 at y=17 -> foot x~25.5 at y=27)
    for y in range(17, 28):
        rx = 20.5 + (y - 17) * 0.5
        xl = int(math.floor(rx - 1.5))
        if y == 27:
            c.hline(xl + 1, xl + 3, y, dw[0])
        else:
            c.put(xl, y, dw[0])
            if y < 20:
                c.put(xl + 1, y, dw[2])
                c.put(xl + 2, y, dw[1])
            else:
                lit_col = wd[5] if y in (21, 23) else wd[4]
                shd_col = dw[3] if y % 2 == 0 else dw[2]
                c.put(xl + 1, y, lit_col)
                c.put(xl + 2, y, shd_col)
            c.put(xl + 3, y, dw[0])

    # Small bark knot on outer front-right leg
    c.put(26, 22, dw[0])
    c.put(26, 23, wd[3])
    c.put(27, 23, dw[0])
    c.put(26, 24, dw[0])

    # 3. Thick oval slice of pine (top cut plane y=3..13 + rough bark front edge y=9..19)
    y_tops = {}
    y_lips = {}
    y_bots = {}
    for x in range(2, 30):
        nx = (x - 15.5) / 13.8
        lobe = 0.25 * math.sin(x * 0.7) + 0.15 * math.cos(x * 1.15)
        hh = (4.85 + lobe * 0.4) * math.sqrt(max(0.0, 1.0 - nx * nx))
        yt = int(round(8.2 - hh))
        yl_lip = int(round(8.2 + hh))
        thick = 6 if 6 <= x <= 25 else 5
        crag = 1 if x in (7, 11, 15, 16, 20, 24) else 0
        yb = yl_lip + thick + crag - (1 if x in (2, 29) else 0)
        y_tops[x] = yt
        y_lips[x] = yl_lip
        y_bots[x] = yb

    # Draw rough bark front edge & side walls first
    fissure_cols = {5, 9, 13, 17, 21, 25}
    for x in range(2, 30):
        yt = y_tops[x]
        yl_lip = y_lips[x]
        yb = y_bots[x]

        if x in (2, 29):
            c.vline(x, yt, yb, dw[0])
            continue

        # Connect outer bottom bark silhouette smoothly without gaps
        c.put(x, yb, dw[0])
        if x > 2 and y_bots[x - 1] < yb:
            c.vline(x, y_bots[x - 1], yb, dw[0])
        if x < 29 and y_bots[x + 1] < yb:
            c.vline(x, y_bots[x + 1], yb, dw[0])

        # Plated, vertically fissured pine bark across the front cylinder thickness
        for y in range(yl_lip, yb):
            shifted_x = x + ((y - yl_lip) // 3) % 2
            is_fissure = (shifted_x in fissure_cols) or ((y == yl_lip + 3) and (x % 4 == 2))

            if x == 3:
                col = wd[4] if y < yb - 1 else dw[3]
            elif x == 28:
                col = dw[1]
            elif is_fissure:
                col = dw[2] if x < 11 else (dw[1] if x < 21 else dw[0])
            else:
                local_top = (y == yl_lip + 1) or (y == yl_lip + 4 and x % 4 != 2)
                if x <= 11:
                    col = wd[5] if local_top else (wd[4] if y < yb - 2 else wd[3])
                elif x <= 19:
                    col = wd[4] if local_top else (wd[3] if (x + y) % 2 == 0 else dw[4])
                    if y == yb - 1:
                        col = dw[3]
                else:
                    col = dw[4] if local_top and x < 25 else (dw[3] if x < 25 else dw[2])
                    if y == yb - 1:
                        col = dw[1]
            c.put(x, y, col)

    # Draw oval pine top surface with dark bark crust perimeter & broad concentric growth rings
    for x in range(3, 29):
        yt = y_tops[x]
        yl_lip = y_lips[x]

        # Back bark outline
        c.put(x, yt, dw[0])
        if x > 3 and y_tops[x - 1] > yt:
            c.vline(x, yt, y_tops[x - 1], dw[0])
        if x < 28 and y_tops[x + 1] > yt:
            c.vline(x, yt, y_tops[x + 1], dw[0])

        # Front bark crust rim separating pine face from front bark wall
        front_crust = wd[4] if x < 12 else (wd[3] if x < 20 else dw[3])
        c.put(x, yl_lip, front_crust)

        # Interior cut pine wood face
        for y in range(yt + 1, yl_lip):
            if x in (3, 28):
                c.put(x, y, wd[3] if x == 3 else dw[2])
                continue

            dx = (x - 15.2) / 11.8
            dy = (y - 8.1) / 3.95
            angle = math.atan2(dy, dx)
            r = math.sqrt(dx * dx + dy * dy) + 0.025 * math.sin(angle * 4.0)
            light = -(dx * 0.65 + dy * 0.35)

            if r < 0.12:
                # Central pine pith
                col = cd[2]
            elif r < 0.29:
                # Warm golden heartwood
                col = cd[6] if light >= -0.05 else cd[5]
            elif r < 0.42:
                # Broad growth ring 1
                col = cd[3] if light >= 0.0 else cd[2]
            elif r < 0.63:
                # Pale creamy pine band 1
                col = cr[6] if light > 0.22 else (cr[5] if light > -0.2 else cr[4])
            elif r < 0.76:
                # Broad growth ring 2
                col = cd[4] if light > 0.22 else (cd[3] if light > -0.15 else cd[2])
            elif r < 0.94:
                # Outer pale sapwood + top-left cut bevel highlight
                col = cr[6] if light > 0.15 else (cr[5] if light > -0.22 else cd[6])
            else:
                # Thin cambium transition inside bark crust
                col = cd[4] if light > 0.0 else cd[3]

            # Bright bevel highlight along front-left cut edge
            if y == yl_lip - 1 and 6 <= x <= 14:
                col = cr[6]

            c.put(x, y, col)

    # Radial drying check (natural split from outer front-right bark inward)
    c.put(22, 12, dw[1])
    c.put(21, 11, dw[2])
    c.put(20, 11, wd[3])
    c.put(19, 10, cd[2])
    c.put(22, 11, cr[5])

    return c.img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-hunters-moccasin-basket", (32, 16), draw_hunters_moccasin_basket()),
        ("fa-ranger-map-satchel", (32, 32), draw_ranger_map_satchel()),
        ("fa-log-slice-side-table", (32, 32), draw_log_slice_side_table()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()