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
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


class SpriteCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def put(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def hline(self, x0, x1, y, color):
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put(x, y, color)

    def vline(self, x, y0, y1, color):
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.put(x, y, color)

    def rect(self, x0, y0, x1, y1, color):
        self.draw.rectangle([x0, y0, x1, y1], fill=color)


def is_edge(x, y, mask):
    return (
        (x - 1, y) not in mask
        or (x + 1, y) not in mask
        or (x, y - 1) not in mask
        or (x, y + 1) not in mask
    )


def draw_sower_statue():
    c = SpriteCanvas(32, 48)
    ink = PAL["ink"]
    stone = PAL["stone"]
    cream = PAL["cream"]
    cedar = PAL["cedar"]
    yellow = PAL["yellow"]
    straw = PAL["straw"]

    # Opaque soft contact shadow beneath plinth
    c.hline(6, 23, 46, ink[1])
    c.hline(8, 21, 46, ink[0])
    c.hline(4, 25, 45, ink[1])
    c.put(4, 44, ink[1])
    c.put(25, 44, ink[1])

    # --- Square Plinth (3/4 top-down: top plane Y=33..37, front face Y=38..45) ---
    # Lower base step (X=5..24, Y=43..45)
    c.rect(5, 43, 24, 45, stone[0])
    c.hline(6, 15, 43, stone[5])
    c.hline(16, 20, 43, stone[4])
    c.hline(21, 23, 43, stone[3])
    c.hline(6, 11, 44, stone[4])
    c.hline(12, 18, 44, stone[3])
    c.hline(19, 23, 44, stone[2])
    c.put(11, 44, stone[1])
    c.put(18, 44, stone[1])

    # Main square block (X=6..23, Y=33..42)
    c.rect(6, 33, 23, 42, stone[0])
    # Top plane fill (Y=34..37)
    for y in range(34, 37):
        c.hline(7, 16, y, stone[5])
        c.hline(17, 22, y, stone[4])
    c.put(7, 34, stone[6])
    c.put(7, 35, stone[6])
    c.put(7, 36, stone[6])
    c.hline(18, 22, 34, stone[3])
    c.vline(22, 34, 36, stone[3])
    # Front bevel of top plane (Y=37)
    c.hline(7, 15, 37, stone[6])
    c.hline(16, 20, 37, stone[5])
    c.hline(21, 22, 37, stone[4])

    # Plinth front face (Y=38..42)
    c.hline(7, 13, 38, stone[4])
    c.hline(14, 19, 38, stone[3])
    c.hline(20, 22, 38, stone[2])
    c.hline(7, 22, 39, stone[1])
    c.put(7, 39, stone[3])
    # Carved relief frieze panel (Y=40..41)
    for y in (40, 41):
        c.put(7, y, stone[4])
        c.put(8, y, stone[3])
        c.hline(9, 20, y, stone[2])
        c.put(21, y, stone[2])
        c.put(22, y, stone[1])
    for rx, ry in ((10, 40), (13, 40), (14, 41), (17, 40), (19, 41)):
        c.put(rx, ry, stone[4])
        c.put(rx + 1, ry, stone[1])
    c.hline(7, 14, 42, stone[2])
    c.hline(15, 22, 42, stone[1])

    # Cast shadow of goddess on plinth top surface
    c.hline(10, 21, 36, stone[2])
    c.hline(19, 21, 35, stone[3])
    c.hline(18, 21, 37, stone[3])

    # --- Sandstone Goddess (cream ramp) ---
    # Flowing pleated skirt / robes (Y=20..36)
    for y in range(20, 36):
        x_left = 10 if y <= 22 else 9
        x_right = 19 if y <= 28 else 20
        c.put(x_left, y, cream[0])
        c.put(x_right, y, cream[0])
        for x in range(x_left + 1, x_right):
            if x == 10:
                col = cream[6] if 23 <= y <= 27 else cream[5]
            elif x == 11:
                col = cream[5] if y <= 30 else cream[4]
            elif x == 12:
                col = cream[2] if y >= 22 else cream[4]
            elif x == 13:
                col = cream[5] if y <= 26 else cream[4]
            elif x == 14:
                col = cream[4] if y <= 28 else cream[3]
            elif x == 15:
                col = cream[1]
            elif x == 16:
                col = cream[3]
            elif x == 17:
                col = cream[2]
            else:
                col = cream[1]
            c.put(x, y, col)

    # Curved 3/4 robe hem & carved sandal tips (Y=35..36)
    c.put(12, 35, cream[5])
    c.put(13, 35, cream[4])
    c.put(16, 35, cream[3])
    c.put(17, 35, cream[2])
    c.hline(10, 19, 36, cream[0])

    # Upper torso & draped diagonal sash (Y=11..20)
    c.hline(10, 18, 11, cream[0])
    c.put(9, 12, cream[0])
    c.hline(10, 12, 12, cream[6])
    c.hline(13, 15, 12, cream[4])
    c.hline(16, 18, 12, cream[5])
    c.put(19, 12, cream[0])

    for y in range(13, 20):
        c.put(10, y, cream[0])
        c.put(19, y, cream[0])
        for x in range(11, 19):
            if x - 11 == y - 13 or x - 12 == y - 13:
                col = cream[5] if x <= 14 else cream[4]
            elif x - 10 == y - 13:
                col = cream[2]
            elif x <= 13:
                col = cream[5] if y <= 15 else cream[4]
            elif x <= 16:
                col = cream[4] if y <= 15 else cream[3]
            else:
                col = cream[2] if y <= 16 else cream[1]
            c.put(x, y, col)

    # Waist girdle (Y=19..20)
    c.hline(11, 13, 19, cream[5])
    c.hline(14, 16, 19, cream[4])
    c.hline(17, 18, 19, cream[2])
    c.hline(11, 18, 20, cream[2])
    c.hline(15, 18, 20, cream[1])

    # Extended sideways sowing arm (viewer-right, X=19..30, Y=11..17)
    c.hline(19, 22, 11, cream[0])
    c.hline(19, 21, 12, cream[5])
    c.put(22, 12, cream[4])
    c.hline(23, 28, 12, cream[0])

    c.hline(19, 21, 13, cream[3])
    c.hline(22, 26, 13, cream[5])
    c.hline(27, 28, 13, cream[6])
    c.hline(29, 30, 13, cream[0])

    c.hline(19, 22, 14, cream[2])
    c.hline(23, 26, 14, cream[3])
    c.hline(27, 29, 14, cream[4])
    c.put(30, 14, cream[0])

    c.hline(19, 22, 15, cream[1])
    c.hline(23, 26, 15, cream[0])
    c.hline(27, 28, 15, cream[2])
    c.put(29, 15, cream[0])

    c.put(19, 16, cream[0])
    c.hline(20, 21, 16, cream[1])
    c.put(22, 16, cream[0])
    c.hline(27, 28, 16, cream[0])

    c.hline(20, 21, 17, cream[0])

    # Head, braided harvest crown & veil (Y=1..11, X=10..19)
    c.hline(14, 15, 1, cream[0])
    c.hline(12, 13, 2, cream[0])
    c.hline(14, 15, 2, cream[6])
    c.hline(16, 17, 2, cream[0])

    c.put(11, 3, cream[0])
    c.hline(12, 14, 3, cream[6])
    c.hline(15, 17, 3, cream[5])
    c.put(18, 3, cream[0])

    c.put(11, 4, cream[0])
    c.hline(12, 13, 4, cream[5])
    c.hline(14, 16, 4, cream[4])
    c.put(17, 4, cream[3])
    c.put(18, 4, cream[0])

    # Carved grain diadem (Y=5)
    row5 = [cream[0], cream[4], cream[6], cream[3], cream[6], cream[3], cream[5], cream[2], cream[2], cream[0]]
    for i, col in enumerate(row5):
        c.put(10 + i, 5, col)

    # Serene face & side veil (Y=6..10)
    row6 = [cream[0], cream[4], cream[5], cream[5], cream[5], cream[4], cream[4], cream[2], cream[1], cream[0]]
    row7 = [cream[0], cream[3], cream[5], cream[1], cream[6], cream[4], cream[1], cream[2], cream[1], cream[0]]
    row8 = [cream[0], cream[3], cream[5], cream[5], cream[5], cream[3], cream[3], cream[1], cream[1], cream[0]]
    row9 = [cream[0], cream[2], cream[4], cream[4], cream[2], cream[2], cream[3], cream[1], cream[1], cream[0]]
    for y, row in ((6, row6), (7, row7), (8, row8), (9, row9)):
        for i, col in enumerate(row):
            c.put(10 + i, y, col)

    c.put(11, 10, cream[0])
    c.put(12, 10, cream[3])
    c.hline(13, 15, 10, cream[3])
    c.put(16, 10, cream[2])
    c.put(17, 10, cream[1])
    c.put(18, 10, cream[0])

    # Neck seamlessly joining torso (Y=11)
    c.hline(13, 14, 11, cream[3])
    c.hline(15, 16, 11, cream[2])

    # Left upper arm descending toward seed basket (X=5..10, Y=12..15)
    c.hline(8, 9, 12, cream[0])
    c.put(7, 13, cream[0])
    c.hline(8, 9, 13, cream[5])
    c.put(10, 13, cream[4])
    c.put(6, 14, cream[0])
    c.hline(7, 8, 14, cream[5])
    c.put(9, 14, cream[3])
    c.put(5, 15, cream[0])
    c.hline(6, 7, 15, cream[4])

    # Basket contact shadow against robes
    c.vline(13, 17, 24, cream[1])
    c.hline(10, 12, 25, cream[1])

    # --- Deep Seed Basket cradled against robes (X=4..12, Y=15..24) ---
    # 3/4 Top opening brimming with golden seeds (Y=15..18)
    c.hline(5, 11, 15, cedar[0])
    c.put(4, 16, cedar[0])
    c.put(5, 16, cedar[2])
    c.put(6, 16, yellow[5])
    c.put(7, 16, yellow[4])
    c.put(8, 16, yellow[5])
    c.put(9, 16, straw[4])
    c.put(10, 16, yellow[3])
    c.put(11, 16, cedar[1])
    c.put(12, 16, cedar[0])

    c.put(4, 17, cedar[0])
    c.put(5, 17, yellow[4])
    c.put(6, 17, straw[4])
    c.put(7, 17, yellow[5])
    c.put(8, 17, yellow[3])
    c.put(9, 17, yellow[4])
    c.put(10, 17, straw[3])
    c.put(11, 17, yellow[2])
    c.put(12, 17, cedar[0])

    # Front rim of deep basket (Y=18)
    c.put(4, 18, cedar[0])
    c.hline(5, 7, 18, cedar[5])
    c.hline(8, 9, 18, cedar[4])
    c.hline(10, 11, 18, cedar[3])
    c.put(12, 18, cedar[0])

    # Deep woven body of basket (Y=19..24)
    for y in range(19, 23):
        c.put(4, y, cedar[0])
        c.put(12, y, cedar[0])
        for x in range(5, 12):
            alt = (x + y) % 2
            if x <= 6:
                col = cedar[5] if alt == 0 else cedar[4]
            elif x <= 9:
                col = cedar[4] if alt == 0 else cedar[3]
            else:
                col = cedar[2] if alt == 0 else cedar[1]
            c.put(x, y, col)

    c.put(5, 23, cedar[0])
    c.hline(6, 7, 23, cedar[4])
    c.hline(8, 9, 23, cedar[2])
    c.put(10, 23, cedar[1])
    c.put(11, 23, cedar[0])
    c.hline(6, 10, 24, cedar[0])

    # Foreground cradling sandstone forearm & hand wrapping across basket (X=3..10, Y=16..22)
    c.put(3, 16, cream[0])
    c.put(4, 16, cream[5])
    c.put(3, 17, cream[0])
    c.put(4, 17, cream[5])
    c.put(3, 18, cream[0])
    c.put(4, 18, cream[5])
    c.put(5, 18, cream[4])

    c.put(3, 19, cream[0])
    c.put(4, 19, cream[5])
    c.put(5, 19, cream[4])
    c.hline(6, 9, 19, cream[0])

    c.put(3, 20, cream[0])
    c.hline(4, 6, 20, cream[5])
    c.hline(7, 8, 20, cream[4])
    c.put(9, 20, cream[5])
    c.put(10, 20, cream[0])

    c.put(4, 21, cream[0])
    c.hline(5, 7, 21, cream[3])
    c.hline(8, 9, 21, cream[4])
    c.put(10, 21, cream[0])

    c.hline(5, 9, 22, cream[0])

    return c.img


def draw_beaver_statue():
    c = SpriteCanvas(32, 32)
    ink = PAL["ink"]
    stone = PAL["stone"]
    midori = PAL["midori"]

    # Opaque soft contact shadow beneath plinth
    c.hline(6, 25, 30, ink[1])
    c.hline(8, 23, 30, ink[0])
    c.hline(3, 27, 29, ink[1])
    c.put(3, 28, ink[1])
    c.put(27, 28, ink[1])

    # --- Cut Stone Plinth (3/4 top-down: top plane Y=18..22, front face Y=23..29, X=4..26) ---
    # Top plane with cut corners at (4,18) and (26,18)
    c.hline(5, 25, 18, stone[0])
    for y in range(19, 22):
        c.put(4, y, stone[0])
        c.put(26, y, stone[0])
        c.put(5, y, stone[6])
        c.hline(6, 13, y, stone[5])
        c.hline(14, 20, y, stone[4])
        c.hline(21, 25, y, stone[3])
        # Cut stone ashlar top joints
        c.put(10, y, stone[3])
        c.put(20, y, stone[2])

    # Chiseled front top bevel (Y=22)
    c.put(4, 22, stone[0])
    c.hline(5, 15, 22, stone[6])
    c.hline(16, 22, 22, stone[5])
    c.hline(23, 25, 22, stone[4])
    c.put(26, 22, stone[0])

    # Front face of cut stone plinth (Y=23..29)
    for y in range(23, 29):
        c.put(4, y, stone[0])
        c.put(26, y, stone[0])

    # Upper course of dressed stone blocks (Y=23..25)
    c.hline(5, 14, 23, stone[4])
    c.put(15, 23, stone[1])
    c.hline(16, 25, 23, stone[3])

    c.hline(5, 9, 24, stone[4])
    c.hline(10, 14, 24, stone[3])
    c.put(15, 24, stone[1])
    c.put(16, 24, stone[3])
    c.hline(17, 25, 24, stone[2])

    c.hline(5, 8, 25, stone[3])
    c.hline(9, 14, 25, stone[2])
    c.put(15, 25, stone[1])
    c.hline(16, 21, 25, stone[2])
    c.hline(22, 25, 25, stone[1])

    # Horizontal mortar seam (Y=26)
    c.hline(5, 25, 26, stone[1])

    # Lower course of dressed stone blocks (Y=27..28)
    c.hline(5, 9, 27, stone[4])
    c.put(10, 27, stone[1])
    c.hline(11, 19, 27, stone[3])
    c.put(20, 27, stone[1])
    c.hline(21, 25, 27, stone[2])

    c.hline(5, 9, 28, stone[3])
    c.put(10, 28, stone[1])
    c.hline(11, 19, 28, stone[2])
    c.put(20, 28, stone[1])
    c.hline(21, 25, 28, stone[1])

    # Bottom outline with cut corners at (4,29) and (26,29)
    c.hline(5, 25, 29, stone[0])

    # Statue contact shadow on plinth top & front-right corner
    c.hline(7, 20, 21, stone[1])
    c.hline(18, 21, 20, stone[2])
    for sx, sy in ((18, 22), (19, 23), (20, 24), (21, 25), (22, 26), (23, 27), (24, 27), (25, 27)):
        c.put(sx, sy, stone[0] if sy >= 24 else stone[2])

    # --- Green Bronze Beaver Statue (midori ramp) ---
    # Upright plump body & haunches (Y=10..21, X=7..20)
    body_bounds = {
        10: (9, 18),
        11: (8, 19),
        12: (8, 19),
        13: (7, 19),
        14: (7, 19),
        15: (7, 20),
        16: (7, 20),
        17: (7, 20),
        18: (7, 20),
        19: (7, 20),
        20: (7, 19),
    }
    for y, (xl, xr) in body_bounds.items():
        c.put(xl, y, midori[0])
        c.put(xr, y, midori[0])
        for x in range(xl + 1, xr):
            if x <= 10:
                col = midori[6] if 14 <= y <= 17 and x >= 9 else midori[5]
            elif x <= 12:
                col = midori[6] if 14 <= y <= 16 else midori[5]
            elif x <= 15:
                col = midori[4] if y <= 16 else midori[3]
            elif x <= 17:
                col = midori[3] if y <= 14 else midori[2]
            else:
                col = midori[1]
            c.put(x, y, col)

    # Metallic bronze specular belly glint
    c.put(10, 15, midori[7])
    c.put(10, 16, midori[7])
    c.hline(12, 14, 20, midori[0])

    # Sturdy hind paws resting on plinth (Y=19..21)
    c.hline(8, 11, 19, midori[5])
    c.put(9, 19, midori[6])
    c.put(8, 20, midori[5])
    c.put(9, 20, midori[2])
    c.put(10, 20, midori[5])
    c.put(11, 20, midori[2])
    c.hline(8, 11, 21, midori[0])

    c.hline(15, 18, 19, midori[3])
    c.put(15, 20, midori[4])
    c.put(16, 20, midori[1])
    c.put(17, 20, midori[3])
    c.put(18, 20, midori[1])
    c.hline(15, 18, 21, midori[0])

    # Tucked forepaws held against chest (Y=11..13)
    c.hline(10, 12, 11, midori[6])
    c.hline(9, 11, 12, midori[5])
    c.put(11, 12, midori[3])
    c.put(12, 12, midori[6])
    c.hline(10, 12, 13, midori[1])

    c.hline(15, 17, 11, midori[5])
    c.hline(15, 16, 12, midori[4])
    c.put(16, 12, midori[2])
    c.hline(17, 18, 12, midori[3])
    c.hline(15, 17, 13, midori[1])

    # Broad beaver head, rounded ears, chubby muzzle & square incisors (Y=1..10)
    c.hline(11, 16, 1, midori[0])

    c.hline(8, 10, 2, midori[0])
    c.hline(11, 14, 2, midori[6])
    c.hline(15, 16, 2, midori[5])
    c.hline(17, 19, 2, midori[0])

    # Row 3: rounded ears & 3/4 skull crown
    row3 = [
        midori[0], midori[6], midori[2], midori[7], midori[7], midori[6], midori[6],
        midori[5], midori[4], midori[4], midori[4], midori[1], midori[4], midori[0],
    ]
    for i, col in enumerate(row3):
        c.put(7 + i, 3, col)

    row4 = [
        midori[0], midori[5], midori[3], midori[5], midori[5], midori[5], midori[5],
        midori[4], midori[4], midori[4], midori[3], midori[2], midori[2], midori[0],
    ]
    for i, col in enumerate(row4):
        c.put(7 + i, 4, col)

    # Row 5: sculpted eyes & wide snout bridge
    row5 = [
        midori[0], midori[5], midori[6], midori[0], midori[5], midori[5],
        midori[4], midori[4], midori[6], midori[0], midori[2], midori[0],
    ]
    for i, col in enumerate(row5):
        c.put(8 + i, 5, col)

    # Row 6..7: puffed cheeks & broad dark bronze nose
    row6 = [
        midori[0], midori[6], midori[6], midori[5], midori[5], midori[6],
        midori[1], midori[4], midori[3], midori[3], midori[2], midori[0],
    ]
    row7 = [
        midori[0], midori[5], midori[5], midori[4], midori[3], midori[0],
        midori[0], midori[2], midori[2], midori[2], midori[1], midori[0],
    ]
    for y, row in ((6, row6), (7, row7)):
        for i, col in enumerate(row):
            c.put(8 + i, y, col)

    # Row 8..10: prominent square beaver incisors
    c.put(9, 8, midori[0])
    c.hline(10, 11, 8, midori[4])
    c.put(12, 8, midori[1])
    c.put(13, 8, midori[7])
    c.put(14, 8, midori[6])
    c.put(15, 8, midori[1])
    c.hline(16, 17, 8, midori[2])
    c.put(18, 8, midori[0])

    c.hline(10, 11, 9, midori[0])
    c.put(12, 9, midori[1])
    c.put(13, 9, midori[7])
    c.put(14, 9, midori[6])
    c.put(15, 9, midori[1])
    c.hline(16, 17, 9, midori[0])

    c.hline(12, 15, 10, midori[1])

    # --- Thick Paddle Tail laid across the near front-right corner (X=18..29, Y=18..27) ---
    tail_rows = {
        18: (19, [midori[0], midori[0], midori[0]]),
        19: (18, [midori[1], midori[4], midori[4], midori[3], midori[0], midori[0], midori[0]]),
        20: (18, [midori[0], midori[2], midori[5], midori[3], midori[5], midori[4], midori[4], midori[0], midori[0]]),
        21: (18, [midori[0], midori[1], midori[3], midori[6], midori[3], midori[6], midori[3], midori[5], midori[4], midori[0]]),
        22: (19, [midori[0], midori[1], midori[3], midori[6], midori[3], midori[6], midori[3], midori[5], midori[4], midori[0]]),
        23: (20, [midori[0], midori[1], midori[2], midori[5], midori[3], midori[6], midori[3], midori[5], midori[3], midori[0]]),
        24: (21, [midori[0], midori[1], midori[2], midori[5], midori[2], midori[5], midori[3], midori[4], midori[0]]),
        25: (22, [midori[0], midori[1], midori[1], midori[4], midori[2], midori[4], midori[2], midori[0]]),
        26: (23, [midori[0], midori[0], midori[1], midori[1], midori[1], midori[2], midori[0]]),
        27: (25, [midori[0], midori[0], midori[0], midori[0]]),
    }
    for y, (x_start, cols) in tail_rows.items():
        for i, col in enumerate(cols):
            c.put(x_start + i, y, col)

    return c.img


def make_mango_mask(cx, cy, a, b, theta):
    cos_t = math.cos(theta)
    sin_t = math.sin(theta)
    pts = set()
    for y in range(0, 32):
        for x in range(0, 32):
            dx = x - cx
            dy = y - cy
            u = dx * cos_t + dy * sin_t
            v = -dx * sin_t + dy * cos_t
            if abs(u) <= a + 0.5:
                ua = max(-1.0, min(1.0, u / a))
                half_w = b * (1.0 - 0.22 * ua)
                v_curve = 0.65 * (ua * ua)
                val = (ua * ua) + (((v - v_curve) / max(0.5, half_w)) ** 2)
                if val <= 1.0:
                    pts.add((x, y))
    return pts


def paint_mango(c, mask, cx, cy, a, b, theta, clip_front_fn=None):
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    cos_t = math.cos(theta)
    sin_t = math.sin(theta)
    hx = cx - 0.36 * a * cos_t + 0.25 * b * sin_t
    hy = cy - 0.36 * a * sin_t - 0.25 * b * cos_t
    norm = max(1.0, math.hypot(a, b))

    for (x, y) in mask:
        if clip_front_fn is not None and y > clip_front_fn(x):
            continue
        if is_edge(x, y, mask) or (clip_front_fn is not None and y == clip_front_fn(x)):
            c.put(x, y, yellow[0])
            continue

        d = math.hypot(x - hx, (y - hy) * 1.25) / norm
        u = (x - cx) * cos_t + (y - cy) * sin_t
        if d < 0.23:
            col = yellow[5]
        elif d < 0.48:
            col = yellow[4]
        elif d < 0.74:
            col = yellow[3]
        elif d < 0.92:
            col = orange[4] if u < 0.1 * a else yellow[2]
        else:
            col = orange[3] if u < 0.0 else yellow[1]
        c.put(x, y, col)

    # Subtle stem dimple on plump shoulder
    sx = int(round(cx - 0.72 * a * cos_t))
    sy = int(round(cy - 0.72 * a * sin_t))
    if (sx, sy) in mask and not is_edge(sx, sy, mask):
        if clip_front_fn is None or sy < clip_front_fn(sx):
            c.put(sx, sy, yellow[1])


def draw_mango_offering():
    c = SpriteCanvas(32, 32)
    ink = PAL["ink"]
    red = PAL["red"]
    foliage = PAL["foliage"]

    # Opaque soft contact shadow beneath flared foot
    c.hline(10, 21, 30, ink[1])
    c.hline(12, 19, 30, ink[0])
    c.hline(8, 23, 29, ink[1])
    c.put(7, 28, ink[1])
    c.put(24, 28, ink[1])

    # --- Wide Vermilion Pedestal Dish & Flared Foot (red ramp) ---
    dish_mask = set()
    # Top 3/4 rim ellipse (X=2..29, Y=8..16)
    for y in range(7, 17):
        for x in range(2, 30):
            if ((x - 15.5) / 13.6) ** 2 + ((y - 11.8) / 4.2) ** 2 <= 1.0:
                dish_mask.add((x, y))

    # Wide shallow bowl underside curving down to stem (Y=12..20)
    for y in range(12, 21):
        t = (y - 12.0) / 8.0
        hw = 3.6 + 10.0 * (math.cos(t * math.pi * 0.5) ** 0.85)
        for x in range(2, 30):
            if abs(x - 15.5) <= hw:
                dish_mask.add((x, y))

    # Stem waist & flared foot (Y=21..29)
    foot_hw = {
        21: 2.6,
        22: 3.6,
        23: 4.6,
        24: 5.7,
        25: 6.7,
        26: 7.6,
        27: 7.6,
        28: 6.5,
        29: 4.6,
    }
    for y, hw in foot_hw.items():
        for x in range(6, 26):
            if abs(x - 15.5) <= hw:
                dish_mask.add((x, y))

    # Shade entire pedestal dish & flared foot
    for (x, y) in dish_mask:
        if is_edge(x, y, dish_mask):
            c.put(x, y, red[0])
            continue

        # Inner concave dish cavity
        in_cavity = ((x - 15.5) / 11.8) ** 2 + ((y - 11.5) / 2.9) ** 2 <= 1.0
        if in_cavity:
            if x < 13:
                col = red[1]
            elif x < 20:
                col = red[2]
            else:
                col = red[3]
            c.put(x, y, col)
            continue

        # Rim top plane (Y <= 15)
        if y <= 15:
            if x <= 13:
                col = red[5]
            elif x <= 21:
                col = red[4]
            else:
                col = red[3]
        # Bowl underside (Y=16..20)
        elif y <= 20:
            if y == 16 and 6 <= x <= 11:
                col = red[5]
            elif x <= 11:
                col = red[4]
            elif x <= 16:
                col = red[3]
            elif x <= 21:
                col = red[2]
            else:
                col = red[1]
        # Narrow waist / collar ring (Y=21..22)
        elif y == 21:
            col = red[1]
        elif y == 22:
            if x <= 14:
                col = red[5]
            elif x <= 16:
                col = red[3]
            else:
                col = red[2]
        # Flared foot (Y=23..28)
        else:
            if y == 28:
                col = red[3] if x <= 13 else (red[2] if x <= 17 else red[1])
            elif 10 <= x <= 12 and 24 <= y <= 27:
                col = red[5]
            elif y == 27 and 9 <= x <= 12:
                col = red[5]
            elif x <= 15:
                col = red[4]
            elif x <= 18:
                col = red[3]
            elif x <= 21:
                col = red[2]
            else:
                col = red[1]
        c.put(x, y, col)

    def front_inner_rim_y(x):
        nx = max(-1.0, min(1.0, (x - 15.5) / 12.2))
        return int(round(11.6 + 2.9 * math.sqrt(max(0.0, 1.0 - nx * nx))))

    # --- Mango 1: Back-Center Golden Mango ---
    m1 = make_mango_mask(15.0, 6.8, 6.2, 3.5, 0.10)
    paint_mango(c, m1, 15.0, 6.8, 6.2, 3.5, 0.10)

    # --- One Dark Leaf sticking past the rim above its flared foot (X=20..29, Y=13..20) ---
    # Subtle cast shadow of overhanging leaf on vermilion bowl underside
    c.put(21, 17, red[1])
    c.put(22, 17, red[0])
    c.put(23, 18, red[0])

    leaf_rows = {
        13: (21, [foliage[0], foliage[0], foliage[0]]),
        14: (20, [foliage[0], foliage[3], foliage[3], foliage[2], foliage[2], foliage[0]]),
        15: (20, [foliage[0], foliage[2], foliage[4], foliage[4], foliage[2], foliage[2], foliage[0]]),
        16: (21, [foliage[0], foliage[1], foliage[2], foliage[4], foliage[3], foliage[2], foliage[0]]),
        17: (22, [foliage[0], foliage[0], foliage[1], foliage[2], foliage[3], foliage[2], foliage[0]]),
        18: (24, [foliage[0], foliage[1], foliage[1], foliage[3], foliage[2], foliage[0]]),
        19: (26, [foliage[0], foliage[1], foliage[2], foliage[0]]),
        20: (28, [foliage[0], foliage[0]]),
    }
    for y, (x_start, cols) in leaf_rows.items():
        for i, col in enumerate(cols):
            c.put(x_start + i, y, col)

    # --- Mango 3 (Front-Right) & Mango 2 (Front-Left) filling the wide dish ---
    m3 = make_mango_mask(20.8, 10.4, 6.1, 3.5, -0.16)
    paint_mango(c, m3, 20.8, 10.4, 6.1, 3.5, -0.16, clip_front_fn=front_inner_rim_y)

    m2 = make_mango_mask(10.2, 10.6, 6.0, 3.5, 0.24)
    paint_mango(c, m2, 10.2, 10.6, 6.0, 3.5, 0.24, clip_front_fn=front_inner_rim_y)

    # Crisp lacquer rim highlight right along the front lip (excluding leaf overlap at X=21..26)
    for x in range(4, 28):
        if 21 <= x <= 26:
            continue
        ry = front_inner_rim_y(x) + 1
        if (x, ry) in dish_mask and not is_edge(x, ry, dish_mask):
            if x <= 14:
                c.put(x, ry, red[5])
            elif x <= 20:
                c.put(x, ry, red[4])
            else:
                c.put(x, ry, red[3])

    return c.img


def validate_sprite(sprite_id, img, expected_size):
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
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-sower-statue", (32, 48), draw_sower_statue()),
        ("fa-temple-beaver-statue", (32, 32), draw_beaver_statue()),
        ("fa-temple-mango-offering", (32, 32), draw_mango_offering()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()