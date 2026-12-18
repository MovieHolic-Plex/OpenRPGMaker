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
ALLOWED_RGB = {hex_to_rgba(c)[:3] for cols in PALETTE_HEX.values() for c in cols}


class SpriteCanvas:
    def __init__(self, w=32, h=32):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def pset(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((x, y), color)

    def pget(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.img.getpixel((x, y))
        return (0, 0, 0, 0)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.img.putpixel((x, y), color)

    def hline(self, x0, x1, y, color):
        self.rect(x0, y, x1, y, color)

    def vline(self, x, y0, y1, color):
        self.rect(x, y0, x, y1, color)

    def poly(self, pts, fill=None, outline=None):
        self.draw.polygon(pts, fill=fill, outline=outline)


def draw_paddle_blade_coat_chair():
    c = SpriteCanvas(32, 32)
    P = PAL["cedar"]      # Warm light pine wood ramp (7 shades)
    G = PAL["green"]      # Rich green leather ramp (6 shades)
    Y = PAL["yellow"]     # Brass upholstery tacks
    SH = PAL["asphalt"]   # Contact shadow

    # 1. Soft opaque contact shadow under the low chair and legs
    c.hline(7, 24, 26, SH[1])
    c.hline(8, 23, 27, SH[0])
    c.rect(4, 28, 9, 29, SH[1])
    c.rect(5, 29, 8, 30, SH[0])
    c.pset(4, 30, SH[1])
    c.pset(9, 30, SH[1])
    c.rect(22, 28, 27, 29, SH[1])
    c.rect(23, 29, 26, 30, SH[0])
    c.pset(22, 30, SH[1])
    c.pset(27, 30, SH[1])

    # 2. Rear pine legs & side stretchers (shaded deeper for 3/4 depth)
    c.rect(8, 23, 10, 26, P[0])
    c.vline(9, 24, 25, P[2])
    c.rect(21, 23, 23, 26, P[0])
    c.vline(22, 24, 25, P[1])
    # Side stretcher bars linking front legs to rear legs
    c.hline(7, 8, 24, P[2])
    c.hline(7, 8, 25, P[0])
    c.hline(23, 24, 24, P[1])
    c.hline(23, 24, 25, P[0])

    # 3. Short square pine back (x=8..23, y=2..13)
    # Top plane (y=2..4)
    c.hline(8, 23, 2, P[0])
    c.pset(8, 3, P[0])
    c.hline(9, 11, 3, P[6])
    c.hline(12, 19, 3, P[5])
    c.hline(20, 22, 3, P[5])
    c.pset(23, 3, P[0])

    c.pset(8, 4, P[0])
    c.hline(9, 10, 4, P[5])
    c.hline(11, 21, 4, P[4])
    c.pset(22, 4, P[3])
    c.pset(23, 4, P[0])

    # Front face of square back (y=5..13)
    for y in range(5, 14):
        # Left post
        c.pset(8, y, P[0])
        c.pset(9, y, P[5] if y <= 9 else P[4])
        c.pset(10, y, P[3])
        # Right post
        c.pset(21, y, P[4] if y <= 8 else P[3])
        c.pset(22, y, P[2])
        c.pset(23, y, P[0])

    # Top coat-hanger rail & slot shadow
    c.hline(11, 17, 5, P[4])
    c.hline(18, 20, 5, P[3])
    c.hline(11, 20, 6, P[2])
    c.hline(11, 20, 7, P[0])

    # Recessed vertical pine slats inside square back (y=8..11)
    for y in range(8, 12):
        c.pset(11, y, P[1])
        c.pset(12, y, P[4])
        c.pset(13, y, P[3])
        c.pset(14, y, P[1])
        c.pset(15, y, P[4])
        c.pset(16, y, P[3])
        c.pset(17, y, P[1])
        c.pset(18, y, P[3])
        c.pset(19, y, P[2])
        c.pset(20, y, P[1])

    # Lower back rail
    c.hline(11, 16, 12, P[4])
    c.hline(17, 20, 12, P[3])
    c.hline(8, 23, 13, P[0])

    # 4. Green leather seat cushion (x=8..23, y=13..22) + low pine front apron (y=23..24)
    c.hline(9, 22, 13, G[0])
    for y in range(14, 20):
        for x in range(9, 23):
            if x <= 14 and y <= 16:
                col = G[4] if (x <= 12 and y <= 15) else G[3]
            elif x <= 17:
                col = G[3]
            elif x <= 20:
                col = G[2]
            else:
                col = G[1]
            c.pset(x, y, col)
    # Specular leather sheen top-left
    c.pset(10, 14, G[5])
    c.pset(11, 14, G[5])
    # Tufted leather cushion buttons
    for bx, by in ((13, 16), (18, 16), (13, 18), (18, 18)):
        c.pset(bx, by, G[0])
        c.pset(bx + 1, by, G[4] if bx < 16 else G[3])

    # Front rounded roll and vertical studded leather band
    c.hline(9, 13, 20, G[4])
    c.hline(14, 18, 20, G[3])
    c.hline(19, 22, 20, G[2])
    c.hline(9, 17, 21, G[1])
    c.hline(18, 22, 21, G[0])
    c.hline(8, 23, 22, G[0])
    # Brass upholstery tacks along seat front
    c.pset(10, 21, Y[5])
    c.pset(13, 21, Y[4])
    c.pset(16, 21, Y[3])
    c.pset(19, 21, Y[3])
    c.pset(21, 21, Y[2])

    # Low pine front seat rail / apron
    c.hline(8, 14, 23, P[4])
    c.hline(15, 19, 23, P[3])
    c.hline(20, 23, 23, P[2])
    c.hline(8, 23, 24, P[0])

    # 5. Sturdy low front pine legs (under paddle arms)
    for y in range(22, 29):
        # Front-left leg (x=4..7)
        c.pset(4, y, P[0])
        c.pset(5, y, P[5] if y <= 25 else P[4])
        c.pset(6, y, P[3])
        c.pset(7, y, P[0])
        # Front-right leg (x=24..27)
        c.pset(24, y, P[0])
        c.pset(25, y, P[4] if y <= 25 else P[3])
        c.pset(26, y, P[2])
        c.pset(27, y, P[0])
    c.hline(4, 7, 29, P[0])
    c.hline(24, 27, 29, P[0])

    # 6. Two broad paddle-blade arms (T-grip -> narrow shaft -> flaring throat -> broad flat blade with central ridge)
    # Left paddle blade arm (x=1..9, y=8..22)
    c.hline(4, 8, 8, P[0])
    c.pset(4, 9, P[0])
    c.hline(5, 7, 9, P[6])
    c.pset(8, 9, P[0])
    # Narrow paddle shaft (y=10..11)
    for y in (10, 11):
        c.pset(4, y, P[0] if y == 10 else (0, 0, 0, 0))
        if y == 11:
            c.pset(4, y, (0, 0, 0, 0))
        c.pset(5, y, P[0])
        c.pset(6, y, P[6])
        c.pset(7, y, P[4])
        c.pset(8, y, P[0])
    # Flaring throat (y=12..13)
    c.hline(3, 4, 12, P[0])
    c.pset(5, 12, P[5])
    c.pset(6, 12, P[6])
    c.pset(7, 12, P[4])
    c.pset(8, 12, P[0])

    c.pset(2, 13, P[0])
    c.hline(3, 4, 13, P[5])
    c.pset(5, 13, P[6])
    c.pset(6, 13, P[3])
    c.hline(7, 8, 13, P[4])
    c.pset(9, 13, P[0])

    # Broad flat paddle blade body (y=14..18, width 9px: x=1..9)
    for y in range(14, 19):
        c.pset(1, y, P[0])
        c.pset(2, y, P[6] if y <= 17 else P[5])
        c.pset(3, y, P[5])
        c.pset(4, y, P[5])
        if y <= 17:
            c.pset(5, y, P[6])  # Raised central paddle ridge highlight
            c.pset(6, y, P[3])  # Ridge right shadow
        else:
            c.pset(5, y, P[5])
            c.pset(6, y, P[5])
        c.pset(7, y, P[4])
        c.pset(8, y, P[4])
        c.pset(9, y, P[0])

    # Rounded front tip & 3/4 vertical edge thickness of left paddle blade (y=19..22)
    c.pset(1, 19, P[0])
    c.pset(2, 19, P[3])
    c.hline(3, 6, 19, P[5])
    c.hline(7, 8, 19, P[4])
    c.pset(9, 19, P[0])

    c.pset(1, 20, P[0])
    c.pset(2, 20, P[2])
    c.hline(3, 6, 20, P[4])
    c.pset(7, 20, P[3])
    c.pset(8, 20, P[2])
    c.pset(9, 20, P[0])

    c.pset(2, 21, P[0])
    c.hline(3, 5, 21, P[3])
    c.hline(6, 7, 21, P[2])
    c.pset(8, 21, P[0])

    c.hline(3, 7, 22, P[0])

    # Right paddle blade arm (x=22..30, y=8..22)
    c.hline(23, 27, 8, P[0])
    c.pset(23, 9, P[0])
    c.hline(24, 26, 9, P[5])
    c.pset(27, 9, P[0])
    # Narrow shaft (y=10..11)
    for y in (10, 11):
        c.pset(23, y, P[0])
        c.pset(24, y, P[5])
        c.pset(25, y, P[3])
        c.pset(26, y, P[0])
    # Flaring throat (y=12..13)
    c.pset(23, 12, P[0])
    c.pset(24, 12, P[5])
    c.pset(25, 12, P[5])
    c.pset(26, 12, P[3])
    c.hline(27, 28, 12, P[0])

    c.pset(22, 13, P[0])
    c.hline(23, 24, 13, P[5])
    c.pset(25, 13, P[6])
    c.pset(26, 13, P[2])
    c.hline(27, 28, 13, P[4])
    c.pset(29, 13, P[0])

    # Broad flat paddle blade body (y=14..18, width 9px: x=22..30)
    for y in range(14, 19):
        c.pset(22, y, P[0])
        c.pset(23, y, P[5])
        c.pset(24, y, P[5])
        if y <= 17:
            c.pset(25, y, P[6] if y <= 16 else P[5])  # Central paddle ridge highlight
            c.pset(26, y, P[2])                       # Ridge right shadow
        else:
            c.pset(25, y, P[4])
            c.pset(26, y, P[4])
        c.pset(27, y, P[4])
        c.pset(28, y, P[4])
        c.pset(29, y, P[3])
        c.pset(30, y, P[0])

    # Rounded front tip & 3/4 vertical edge thickness of right paddle blade (y=19..22)
    c.pset(22, 19, P[0])
    c.hline(23, 25, 19, P[5])
    c.hline(26, 28, 19, P[4])
    c.pset(29, 19, P[2])
    c.pset(30, 19, P[0])

    c.pset(22, 20, P[0])
    c.pset(23, 20, P[3])
    c.hline(24, 27, 20, P[4])
    c.pset(28, 20, P[2])
    c.pset(29, 20, P[1])
    c.pset(30, 20, P[0])

    c.pset(23, 21, P[0])
    c.hline(24, 25, 21, P[2])
    c.hline(26, 27, 21, P[1])
    c.pset(28, 21, P[0])

    c.hline(24, 28, 22, P[0])

    return c.img


def draw_hunting_horn_case():
    c = SpriteCanvas(32, 32)
    L = PAL["wood"]       # Fitted saddle-leather case exterior (7 shades)
    V = PAL["green"]      # Deep hunter-green velvet case lining (6 shades)
    B = PAL["yellow"]     # Curled brass hunting horn & clasps (6 shades)
    SH = PAL["asphalt"]   # Floor contact shadow

    # 1. Open Crescent-Shaped Lid standing tilted open at back (x=3..28, y=2..13)
    for x in range(3, 29):
        u = (x - 15.5) / 12.5
        y_top = int(round(2.0 + 8.5 * u * u))
        y_bot = int(round(9.2 + 3.8 * u * u))
        for y in range(y_top, y_bot + 1):
            if x in (3, 28) or y == y_top or y == y_bot:
                c.pset(x, y, L[0])
            elif y == y_top + 1 or (x in (4, 5, 26, 27) and y == y_bot - 1):
                if x <= 13:
                    c.pset(x, y, L[6])
                elif x <= 20:
                    c.pset(x, y, L[5])
                else:
                    c.pset(x, y, L[4])
            elif y == y_top + 2:
                c.pset(x, y, V[0])
            elif y == y_bot - 1:
                c.pset(x, y, L[3] if x <= 16 else L[2])
            else:
                # Moulded crescent recess inside velvet lid
                if y == y_top + 4 and 9 <= x <= 22:
                    c.pset(x, y, V[2])
                else:
                    c.pset(x, y, V[1])

    # Open lid top brass clasp loops
    for cx_clasp, hi_c, mid_c in ((9, B[5], B[3]), (21, B[4], B[2])):
        u = (cx_clasp - 15.5) / 12.5
        yt = int(round(2.0 + 8.5 * u * u))
        c.pset(cx_clasp, yt - 1, B[0])
        c.pset(cx_clasp + 1, yt - 1, B[0])
        c.pset(cx_clasp, yt, hi_c)
        c.pset(cx_clasp + 1, yt, mid_c)

    # 2. Lower Fitted Leather Case lying flat on floor (x=2..29, y=10..29)
    # Profile tailored to cradle the circular coil on left and wide flared bell on right
    y_mid_map = {
        2: 18, 3: 20, 4: 22, 5: 23,
        6: 24, 7: 24, 8: 25, 9: 25, 10: 25, 11: 25, 12: 25, 13: 24, 14: 24,
        15: 23, 16: 23, 17: 23, 18: 24,
        19: 25, 20: 25, 21: 25, 22: 25, 23: 25, 24: 25, 25: 25,
        26: 24, 27: 23, 28: 21, 29: 18,
    }

    for x in range(2, 30):
        u = (x - 15.5) / 12.5
        if x in (2, 29):
            y_top = 15
            y_bot = 21
        elif x in (3, 28):
            y_top = 13
            y_bot = 24
        else:
            y_top = int(round(10.0 + 3.2 * u * u))
            y_bot = y_mid_map[x] + 4

        y_mid = y_mid_map[x]

        # Contact shadow under front/right base of case
        if 4 <= x <= 28 and y_bot + 1 < 32:
            c.pset(x, y_bot + 1, SH[0] if 7 <= x <= 26 else SH[1])

        for y in range(y_top, y_bot + 1):
            if x in (2, 29) or y == y_top or y == y_bot:
                c.pset(x, y, L[0])
            elif x == 3:
                c.pset(x, y, L[5] if y <= y_mid else L[3])
            elif x == 28:
                c.pset(x, y, L[3] if y <= y_mid else L[1])
            elif y == y_top + 1:
                c.pset(x, y, L[4] if x <= 15 else L[3])
            elif y < y_mid - 1:
                # Fitted dark green velvet cavity
                if y == y_top + 2 or x == 4:
                    c.pset(x, y, V[0])
                elif y >= 19 and 7 <= x <= 24:
                    c.pset(x, y, V[2])
                else:
                    c.pset(x, y, V[1])
            elif y == y_mid - 1:
                # Inner shadow directly behind front leather lip
                c.pset(x, y, V[0])
            elif y == y_mid:
                # Lit top edge of front leather case wall
                if x <= 12:
                    c.pset(x, y, L[6])
                elif x <= 20:
                    c.pset(x, y, L[5])
                else:
                    c.pset(x, y, L[4])
            else:
                # 3px vertical front leather exterior wall showing depth & stitching tone
                dy = y - y_mid
                if x <= 12:
                    cols = (L[4], L[3], L[2])
                elif x <= 20:
                    cols = (L[3], L[2], L[1])
                else:
                    cols = (L[2], L[1], L[1])
                c.pset(x, y, cols[min(2, dy - 1)])

    # Brass hinges along inner back seam
    for hx in (10, 20):
        c.pset(hx, 10, B[4])
        c.pset(hx + 1, 10, B[2])

    # Brass snap latches on front leather wall
    for lx, c_top, c_mid in ((9, B[5], B[3]), (21, B[4], B[2])):
        ym = y_mid_map[lx]
        c.pset(lx, ym, c_top)
        c.pset(lx + 1, ym, B[3])
        c.pset(lx, ym + 1, c_mid)
        c.pset(lx + 1, ym + 1, B[2])
        c.pset(lx, ym + 2, B[0])
        c.pset(lx + 1, ym + 2, B[0])

    # 3. Curled Brass Hunting Horn resting inside fitted velvet cavity
    # 3a. Circular coiled brass loop on left-center (cx=11.0, cy=18.0) with open velvet center
    for y in range(13, 24):
        for x in range(5, 18):
            dx = (x - 11.0) / 5.2
            dy = (y - 18.0) / 4.2
            d = math.hypot(dx, dy)
            if 0.48 <= d <= 1.05:
                if d >= 0.87 or d <= 0.59:
                    c.pset(x, y, B[0])
                else:
                    # Top-left directional tube shading
                    lit = -dx * 0.65 - dy * 0.75
                    if lit > 0.35:
                        c.pset(x, y, B[5])
                    elif lit > 0.0:
                        c.pset(x, y, B[4])
                    elif lit > -0.35:
                        c.pset(x, y, B[3])
                    else:
                        c.pset(x, y, B[2])

    # 3b. Tapered brass mouthpiece emerging at top-left of coil (x=4..8, y=13..15)
    c.pset(4, 14, B[0])
    c.pset(5, 13, B[0])
    c.pset(5, 14, B[5])
    c.pset(5, 15, B[0])
    c.pset(6, 13, B[0])
    c.pset(6, 14, B[4])
    c.pset(6, 15, B[2])
    c.pset(6, 16, B[0])
    c.pset(7, 13, B[0])
    c.pset(7, 14, B[4])
    c.pset(7, 15, B[3])

    # 3c. Front overlapping lower wrap sweeping right into the wide flared bell (x=12..25)
    for x in range(12, 26):
        if x <= 16:
            yc = 20.8 - (x - 12) * 0.18
            hh = 1.55
        elif x <= 18:
            yc = 20.0 - (x - 16) * 0.45
            hh = 1.6 + (x - 16) * 0.35
        else:
            yc = 18.6
            # Rapid trumpet/horn bell flare up to 10px tall
            t = (x - 18) / 6.0
            hh = 2.3 + 2.55 * (t ** 0.85)

        y0 = int(round(yc - hh))
        y1 = int(round(yc + hh))
        span = max(1, y1 - y0)
        for y in range(y0, y1 + 1):
            if y == y0 or y == y1:
                c.pset(x, y, B[0])
            else:
                rel = (y - y0) / float(span)
                if rel < 0.28:
                    c.pset(x, y, B[5] if x >= 18 else B[4])
                elif rel < 0.52:
                    c.pset(x, y, B[4] if x >= 19 else B[3])
                elif rel < 0.76:
                    c.pset(x, y, B[3] if x <= 20 else B[2])
                else:
                    c.pset(x, y, B[1])

    # 3d. Foreshortened oval opening of the wide flared bell (x=23..26, y=14..23)
    for y in range(14, 24):
        for x in range(23, 27):
            dx = (x - 24.7) / 1.85
            dy = (y - 18.5) / 4.6
            d = math.hypot(dx, dy)
            if d <= 1.08:
                if d >= 0.82:
                    if x == 26 or y in (14, 23):
                        c.pset(x, y, B[0])
                    else:
                        c.pset(x, y, B[5] if (x <= 24 and y <= 19) else B[4])
                elif d >= 0.52:
                    c.pset(x, y, B[4] if y <= 16 else B[2])
                else:
                    # Deep shaded brass interior throat of the flared bell
                    c.pset(x, y, B[0] if x == 24 else B[1])

    return c.img


def draw_berry_strip_drying_wheel():
    c = SpriteCanvas(32, 32)
    W = PAL["cha"]        # Warm handcrafted wood ramp (8 shades)
    P = PAL["pink"]       # Plum berry ramp (P[0]=#3c1c38 outline .. P[3]=#c47088 highlight)
    PL_DARK = PAL["rooftile"][1]  # #562945 deep damson plum sag shadow
    SH = PAL["asphalt"]   # Contact shadow pads under the three legs

    # 1. Contact shadows directly beneath each of the three legs (keeping air between legs transparent)
    c.hline(3, 6, 25, SH[0])
    c.pset(2, 25, SH[1])
    c.pset(7, 25, SH[1])

    c.hline(25, 28, 25, SH[0])
    c.pset(24, 25, SH[1])
    c.pset(29, 25, SH[1])

    c.hline(14, 17, 30, SH[0])
    c.pset(13, 30, SH[1])
    c.pset(18, 30, SH[1])

    # 2. Left and Right wooden tripod legs (x=3..6 and x=25..28, y=14..24)
    for y in range(14, 24):
        # Left leg
        c.pset(3, y, W[0])
        c.pset(4, y, W[5] if y >= 16 else W[3])
        c.pset(5, y, W[3] if y >= 16 else W[2])
        c.pset(6, y, W[0])
        # Right leg
        c.pset(25, y, W[0])
        c.pset(26, y, W[4] if y >= 16 else W[2])
        c.pset(27, y, W[2] if y >= 16 else W[1])
        c.pset(28, y, W[0])
    c.hline(3, 6, 24, W[0])
    c.hline(25, 28, 24, W[0])

    # 3. Six wooden spokes positioned at 15, 90, 165, 215, 270, 325 deg so open gaps & spokes both read cleanly
    cx, cy = 15.5, 10.5
    spoke_core = {}
    for deg in (15, 90, 165, 215, 270, 325):
        rad = math.radians(deg)
        for step in range(4, 23):
            t = step / 20.0
            sx = cx + math.cos(rad) * 10.8 * t
            sy = cy + math.sin(rad) * 4.7 * t
            ix, iy = int(round(sx)), int(round(sy))
            spoke_core[(ix, iy)] = W[5]
            if deg in (90, 270):
                spoke_core[(ix + 1, iy)] = W[3]
            else:
                spoke_core[(ix, iy + 1)] = W[3]

    for (sx, sy), col in spoke_core.items():
        c.pset(sx, sy, col)
    # Crisp dark wood outline where spokes border open transparent gaps
    for sx, sy in list(spoke_core.keys()):
        for nx, ny in ((sx - 1, sy), (sx + 1, sy), (sx, sy - 1), (sx, sy + 1)):
            if c.pget(nx, ny)[3] == 0:
                c.pset(nx, ny, W[0])

    # 4. Inner back vertical wall of the hollow wooden wheel rim (visible through upper gaps)
    def d_out(px, py):
        return ((px - cx) / 13.6) ** 2 + ((py - cy) / 6.6) ** 2

    def d_in(px, py):
        return ((px - cx) / 10.2) ** 2 + ((py - cy) / 4.3) ** 2

    for y in range(6, 11):
        for x in range(4, 28):
            if d_in(x, y) < 1.0 and c.pget(x, y)[3] == 0:
                if d_in(x, y - 1) >= 1.0:
                    c.pset(x, y, W[2] if x < 16 else W[3])
                elif d_in(x, y - 2) >= 1.0:
                    c.pset(x, y, W[0])

    # 5. Front-Center wooden tripod leg (x=14..17, y=20..29)
    for y in range(20, 29):
        c.pset(14, y, W[0])
        c.pset(15, y, W[5] if y >= 22 else W[3])
        c.pset(16, y, W[3] if y >= 22 else W[2])
        c.pset(17, y, W[0])
    c.hline(14, 17, 29, W[0])

    # 6. Flat Wooden Wheel Rim Top Plane + 3px Front Rim Depth
    rim_top = set()
    front_max_y = {}
    for y in range(3, 19):
        for x in range(2, 30):
            if d_out(x, y) <= 1.0 and d_in(x, y) >= 1.0:
                rim_top.add((x, y))
                if x not in front_max_y or y > front_max_y[x]:
                    front_max_y[x] = y

    for x, y in rim_top:
        # Directional top-left lighting across flat wooden rim
        lit = -(x - cx) / 13.6 * 0.6 - (y - cy) / 6.6 * 0.5
        if lit > 0.35:
            col = W[6]
        elif lit > -0.1:
            col = W[5]
        else:
            col = W[4]
        c.pset(x, y, col)

    # Outline back outer edge & inner opening edge of top rim
    for x, y in rim_top:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in rim_top:
                if d_out(nx, ny) > 1.0 and ny <= 11:
                    c.pset(x, y, W[0])
                elif d_in(nx, ny) < 1.0 and ny >= 9:
                    c.pset(x, y, W[0])
                elif d_in(nx, ny) < 1.0 and ny < 9 and y <= 6:
                    c.pset(x, y, W[3])

    # 3px vertical front thickness around the near wooden rim
    for x, ym in front_max_y.items():
        if x in (2, 29):
            depth = 2
        elif x in (3, 28):
            depth = 2
        else:
            depth = 3

        # Lit front bevel lip at ym
        if x in (2, 29):
            c.pset(x, ym, W[0])
        else:
            c.pset(x, ym, W[6] if x <= 11 else (W[5] if x <= 20 else W[4]))

        for dy in range(1, depth + 1):
            yy = ym + dy
            if dy == depth or x in (2, 29):
                c.pset(x, yy, W[0])
            else:
                if x <= 11:
                    c.pset(x, yy, W[4] if dy == 1 else W[3])
                elif x <= 20:
                    c.pset(x, yy, W[3] if dy == 1 else W[2])
                else:
                    c.pset(x, yy, W[2] if dy == 1 else W[1])

    # 7. Raised Central Wooden Hub (x=13..18, y=9..12)
    c.hline(14, 17, 8, W[0])
    c.pset(13, 9, W[0])
    c.hline(14, 15, 9, W[6])
    c.hline(16, 17, 9, W[5])
    c.pset(18, 9, W[0])

    c.pset(13, 10, W[0])
    c.hline(14, 16, 10, W[5])
    c.pset(17, 10, W[4])
    c.pset(18, 10, W[0])

    c.pset(13, 11, W[0])
    c.hline(14, 15, 11, W[3])
    c.hline(16, 17, 11, W[2])
    c.pset(18, 11, W[0])
    c.hline(14, 17, 12, W[0])

    # 8. Broad Plum-Colored Strips of Fruit Leather
    # 8a. Strip C: Transverse broad strip laid across upper spokes (x=9..22), sagging +1px into both back spoke gaps
    for x in range(9, 23):
        if x in (9, 10, 21, 22):
            y_base = 6   # Crests over 215° and 325° spokes
            is_crest = True
        elif x in (15, 16):
            y_base = 5   # Crests over 270° top spoke
            is_crest = True
        else:
            y_base = 7   # Sags down into open gaps between spokes
            is_crest = False

        if x in (9, 22):
            c.vline(x, y_base, y_base + 2, P[0])
        else:
            c.pset(x, y_base, P[0])
            if is_crest:
                c.pset(x, y_base + 1, P[3] if x <= 16 else P[2])
                c.pset(x, y_base + 2, P[2])
            else:
                c.pset(x, y_base + 1, P[1])
                c.pset(x, y_base + 2, PL_DARK)
            c.pset(x, y_base + 3, P[0])

    # 8b. Strip A: Front-left broad strip (x=8..12) sagging between spokes (y=12..14) & draping over near rim to y=24
    c.hline(8, 12, 9, P[0])
    for y in range(10, 24):
        c.pset(8, y, P[0])
        c.pset(12, y, P[0])
        if y in (10, 11):
            # Cresting over 165° left spoke
            c.pset(9, y, P[3])
            c.pset(10, y, P[3] if y == 10 else P[2])
            c.pset(11, y, P[2])
        elif y in (12, 13, 14):
            # Sagging deep into front-left open gap between spokes
            if y == 13:
                c.pset(9, y, PL_DARK)
                c.pset(10, y, PL_DARK)
                c.pset(11, y, P[1])
            else:
                c.pset(9, y, P[1])
                c.pset(10, y, PL_DARK)
                c.pset(11, y, P[1])
        elif y in (15, 16):
            # Cresting brightly over the near wooden rim
            c.pset(9, y, P[3])
            c.pset(10, y, P[3] if y == 15 else P[2])
            c.pset(11, y, P[2])
        elif y <= 21:
            # Hanging vertically down over near rim front face
            c.pset(9, y, P[2] if y == 17 else P[1])
            c.pset(10, y, P[1])
            c.pset(11, y, PL_DARK)
        else:
            # Free-hanging chewy fruit leather flap below rim
            c.pset(9, y, P[2])
            c.pset(10, y, P[1])
            c.pset(11, y, PL_DARK)
    c.pset(8, 23, (0, 0, 0, 0))
    c.pset(8, 22, P[0])
    c.pset(9, 23, P[0])
    c.pset(12, 23, (0, 0, 0, 0))
    c.pset(11, 23, P[0])
    c.pset(10, 23, P[1])
    c.pset(10, 24, P[0])
    c.pset(9, 24, P[0])
    c.pset(11, 24, P[0])

    # 8c. Strip B: Front-right broad strip (x=19..23) sagging between spokes (y=12..14) & draping over near rim to y=25
    c.hline(19, 23, 9, P[0])
    for y in range(10, 25):
        c.pset(19, y, P[0])
        c.pset(23, y, P[0])
        if y in (10, 11):
            # Cresting over 15° right spoke
            c.pset(20, y, P[3] if y == 10 else P[2])
            c.pset(21, y, P[2])
            c.pset(22, y, P[1])
        elif y in (12, 13, 14):
            # Sagging deep into front-right open gap between spokes
            if y == 13:
                c.pset(20, y, PL_DARK)
                c.pset(21, y, PL_DARK)
                c.pset(22, y, PL_DARK)
            else:
                c.pset(20, y, P[1])
                c.pset(21, y, PL_DARK)
                c.pset(22, y, P[1])
        elif y in (15, 16):
            # Cresting over the near-right wooden rim
            c.pset(20, y, P[3])
            c.pset(21, y, P[2])
            c.pset(22, y, P[2] if y == 15 else P[1])
        elif y <= 22:
            # Hanging vertically down over near rim front face
            c.pset(20, y, P[2] if y == 17 else P[1])
            c.pset(21, y, P[1] if y <= 19 else PL_DARK)
            c.pset(22, y, PL_DARK)
        else:
            # Free-hanging fruit leather end below rim
            c.pset(20, y, P[2])
            c.pset(21, y, P[1])
            c.pset(22, y, PL_DARK)
    c.pset(19, 24, (0, 0, 0, 0))
    c.pset(23, 24, (0, 0, 0, 0))
    c.pset(20, 24, P[0])
    c.pset(21, 24, P[1])
    c.pset(22, 24, P[0])
    c.hline(20, 22, 25, P[0])

    return c.img


def validate_sprite(sprite_id, img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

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
                        f"{sprite_id}: RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y}) not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-paddle-blade-coat-chair": draw_paddle_blade_coat_chair(),
        "fa-hunting-horn-case": draw_hunting_horn_case(),
        "fa-berry-strip-drying-wheel": draw_berry_strip_drying_wheel(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(sprite_id, img, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()