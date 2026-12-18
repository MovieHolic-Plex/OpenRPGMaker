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


def hex_to_rgba(hex_str, alpha=255):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


PALETTE = {
    name: [hex_to_rgba(c) for c in shades]
    for name, shades in PALETTE_HEX.items()
}

ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for shades in PALETTE.values()
    for rgba in shades
}


class Canvas:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, color):
        if 0 <= x < self.width and 0 <= y < self.height:
            self.img.putpixel((x, y), color)

    def hline(self, x1, x2, y, color):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, color)

    def vline(self, x, y1, y2, color):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, color)

    def rect(self, x1, y1, x2, y2, color):
        self.draw.rectangle([x1, y1, x2, y2], fill=color)

    def poly(self, pts, fill=None, outline=None):
        self.draw.polygon(pts, fill=fill, outline=outline)


def draw_desert_fox_statue():
    c = Canvas(32, 32)
    # Honey sandstone ramp ("yellow") and desert ground shadow ("soil")
    Y0, Y1, Y2, Y3, Y4, Y5 = PALETTE["yellow"]
    S0, S1 = PALETTE["soil"][0], PALETTE["soil"][1]

    # 1. Soft opaque contact shadow cast slightly down-right
    c.hline(7, 26, 30, S1)
    c.hline(8, 25, 30, S0)
    c.px(5, 28, S1)
    c.px(5, 29, S0)
    c.px(6, 30, S1)
    c.px(26, 22, S1)
    c.vline(26, 23, 29, S0)
    c.vline(27, 24, 29, S1)

    # 2. Square honey-sandstone plinth in strict 3/4 view (y=20..29, x=6..25)
    c.hline(7, 24, 20, Y0)
    c.vline(6, 21, 29, Y0)
    c.vline(25, 21, 29, Y0)
    c.hline(6, 25, 29, Y0)

    # Plinth top plane (y=21..24)
    c.rect(7, 21, 16, 24, Y4)
    c.rect(17, 21, 24, 24, Y3)
    c.vline(7, 21, 24, Y5)
    c.hline(7, 12, 21, Y5)
    c.rect(10, 21, 22, 23, Y2)
    c.rect(19, 21, 24, 24, Y2)
    c.px(8, 23, Y3)
    c.px(9, 22, Y4)
    c.px(24, 21, Y1)

    # Plinth front bevel (y=25)
    c.hline(7, 12, 25, Y5)
    c.hline(13, 19, 25, Y4)
    c.hline(20, 24, 25, Y3)

    # Plinth front face with carved tablet and masonry grooves (y=26..28)
    c.hline(7, 14, 26, Y3)
    c.hline(15, 21, 26, Y2)
    c.hline(22, 24, 26, Y1)

    c.hline(7, 11, 27, Y4)
    c.hline(12, 18, 27, Y3)
    c.hline(19, 22, 27, Y2)
    c.hline(23, 24, 27, Y1)

    # Chisel joints and carved front cartouche
    c.px(10, 26, Y2)
    c.px(10, 27, Y2)
    c.px(20, 26, Y1)
    c.px(20, 27, Y1)
    c.hline(13, 18, 27, Y2)
    c.px(13, 27, Y1)
    c.px(15, 27, Y4)
    c.px(16, 27, Y4)

    c.hline(7, 13, 28, Y2)
    c.hline(14, 24, 28, Y1)
    c.px(7, 28, Y3)

    # 3. Seated fennec torso, shoulders, haunches, and front legs (y=12..24)
    # Upper back / shoulders
    c.vline(9, 12, 15, Y0)
    c.vline(22, 12, 15, Y0)
    c.rect(10, 12, 15, 15, Y4)
    c.rect(16, 12, 21, 15, Y3)
    c.vline(21, 13, 15, Y2)
    c.px(10, 13, Y5)
    c.px(10, 14, Y5)

    # Left tucked haunch
    c.vline(8, 16, 21, Y0)
    c.px(9, 22, Y0)
    c.px(10, 22, Y1)
    c.vline(9, 16, 19, Y5)
    c.px(9, 20, Y4)
    c.px(9, 21, Y3)
    c.vline(10, 16, 20, Y4)
    c.px(10, 21, Y3)
    c.vline(11, 18, 21, Y2)

    # Right tucked haunch
    c.rect(20, 16, 22, 20, Y2)
    c.vline(22, 16, 18, Y1)
    c.vline(23, 16, 17, Y0)

    # Carved chest ruff
    c.hline(12, 15, 14, Y4)
    c.hline(16, 19, 14, Y3)
    c.hline(12, 15, 15, Y5)
    c.hline(16, 18, 15, Y3)
    c.px(19, 15, Y2)
    c.hline(13, 15, 16, Y4)
    c.hline(16, 18, 16, Y3)
    c.px(13, 17, Y2)
    c.px(14, 17, Y3)
    c.px(15, 18, Y1)
    c.px(16, 18, Y1)
    c.px(17, 17, Y2)
    c.px(18, 17, Y2)

    # Seated front legs & paws carved onto plinth
    c.rect(12, 17, 14, 21, Y4)
    c.vline(12, 18, 21, Y5)
    c.vline(14, 19, 21, Y3)
    c.px(10, 22, Y0)
    c.px(10, 23, Y0)
    c.hline(11, 14, 22, Y5)
    c.px(14, 22, Y4)
    c.hline(11, 14, 23, Y4)
    c.px(12, 23, Y2)
    c.px(14, 23, Y3)
    c.hline(11, 14, 24, Y1)

    # Groove separating front legs
    c.px(15, 19, Y1)
    c.vline(15, 20, 24, Y0)
    c.vline(16, 19, 21, Y2)

    # Right front leg & paw
    c.rect(17, 17, 19, 21, Y3)
    c.vline(19, 18, 21, Y2)
    c.hline(16, 19, 22, Y4)
    c.px(19, 22, Y3)
    c.hline(16, 18, 23, Y3)
    c.px(17, 23, Y1)
    c.hline(16, 18, 24, Y1)

    # 4. Curled tail wrapping from right haunch and joined directly to plinth top
    c.px(24, 17, Y0)
    c.vline(25, 18, 22, Y0)
    c.px(24, 23, Y0)

    c.px(22, 17, Y3)
    c.px(23, 17, Y3)
    c.px(22, 18, Y4)
    c.px(23, 18, Y4)
    c.px(24, 18, Y3)
    c.px(22, 19, Y4)
    c.px(23, 19, Y4)
    c.px(24, 19, Y2)
    c.px(22, 20, Y4)
    c.px(23, 20, Y3)
    c.px(24, 20, Y2)

    # Inner curl crease
    c.px(21, 19, Y1)
    c.px(21, 20, Y0)
    c.px(20, 21, Y0)
    c.px(19, 21, Y1)

    # Curled tail front tip resting on and fused to plinth top plane
    c.px(21, 21, Y4)
    c.px(22, 21, Y4)
    c.px(23, 21, Y3)
    c.px(24, 21, Y2)

    c.px(19, 22, Y5)
    c.px(20, 22, Y5)
    c.px(21, 22, Y4)
    c.px(22, 22, Y3)
    c.px(23, 22, Y2)
    c.px(24, 22, Y1)

    c.px(19, 23, Y3)
    c.px(20, 23, Y3)
    c.px(21, 23, Y2)
    c.px(22, 23, Y2)
    c.px(23, 23, Y1)

    c.px(19, 24, Y2)
    c.hline(20, 23, 24, Y1)

    # 5. Two oversized triangular ears (y=1..11)
    # Left ear (x=2..12)
    left_ear_rows = {
        1: [(2, Y0), (3, Y0)],
        2: [(2, Y0), (3, Y5), (4, Y5), (5, Y0)],
        3: [(2, Y0), (3, Y5), (4, Y4), (5, Y5), (6, Y5), (7, Y0)],
        4: [(3, Y0), (4, Y4), (5, Y1), (6, Y4), (7, Y5), (8, Y0)],
        5: [(3, Y0), (4, Y4), (5, Y1), (6, Y1), (7, Y2), (8, Y4), (9, Y5), (10, Y0)],
        6: [(4, Y0), (5, Y4), (6, Y1), (7, Y1), (8, Y2), (9, Y3), (10, Y4), (11, Y0)],
        7: [(4, Y0), (5, Y4), (6, Y1), (7, Y2), (8, Y2), (9, Y3), (10, Y2), (11, Y4), (12, Y0)],
        8: [(5, Y0), (6, Y4), (7, Y2), (8, Y3), (9, Y3), (10, Y4), (11, Y3)],
        9: [(6, Y0), (7, Y3), (8, Y2), (9, Y4), (10, Y4)],
        10: [(7, Y0), (8, Y0), (9, Y3), (10, Y3)],
        11: [(9, Y0)],
    }
    for y, row in left_ear_rows.items():
        for x, col in row:
            c.px(x, y, col)

    # Right ear (x=19..29)
    right_ear_rows = {
        1: [(28, Y0), (29, Y0)],
        2: [(26, Y0), (27, Y4), (28, Y4), (29, Y0)],
        3: [(24, Y0), (25, Y4), (26, Y4), (27, Y3), (28, Y2), (29, Y0)],
        4: [(23, Y0), (24, Y4), (25, Y3), (26, Y1), (27, Y2), (28, Y0)],
        5: [(21, Y0), (22, Y4), (23, Y3), (24, Y1), (25, Y1), (26, Y1), (27, Y2), (28, Y0)],
        6: [(20, Y0), (21, Y4), (22, Y2), (23, Y1), (24, Y1), (25, Y1), (26, Y2), (27, Y0)],
        7: [(19, Y0), (20, Y3), (21, Y2), (22, Y3), (23, Y1), (24, Y1), (25, Y2), (26, Y2), (27, Y0)],
        8: [(20, Y3), (21, Y3), (22, Y2), (23, Y2), (24, Y1), (25, Y2), (26, Y0)],
        9: [(21, Y3), (22, Y2), (23, Y2), (24, Y2), (25, Y0)],
        10: [(21, Y2), (22, Y2), (23, Y0), (24, Y0)],
        11: [(22, Y0)],
    }
    for y, row in right_ear_rows.items():
        for x, col in row:
            c.px(x, y, col)

    # 6. Fennec head, 3/4 skull top plane, almond eyes, and pointed snout (y=5..14)
    c.hline(13, 18, 5, Y0)

    c.px(12, 6, Y0)
    c.hline(13, 15, 6, Y5)
    c.hline(16, 18, 6, Y4)
    c.px(19, 6, Y0)

    c.px(11, 7, Y1)
    c.hline(12, 15, 7, Y5)
    c.hline(16, 18, 7, Y4)
    c.px(19, 7, Y3)
    c.px(20, 7, Y1)

    c.px(11, 8, Y2)
    c.hline(12, 16, 8, Y4)
    c.hline(17, 19, 8, Y3)
    c.px(20, 8, Y1)

    c.px(10, 9, Y2)
    c.hline(11, 14, 9, Y4)
    c.hline(15, 16, 9, Y5)
    c.hline(17, 19, 9, Y3)
    c.px(20, 9, Y2)
    c.px(21, 9, Y1)

    # Almond eyes & lit nose bridge (y=10)
    c.px(10, 10, Y2)
    c.px(11, 10, Y4)
    c.px(12, 10, Y1)
    c.px(13, 10, Y0)
    c.px(14, 10, Y4)
    c.px(15, 10, Y5)
    c.px(16, 10, Y4)
    c.px(17, 10, Y3)
    c.px(18, 10, Y0)
    c.px(19, 10, Y1)
    c.px(20, 10, Y2)
    c.px(21, 10, Y1)

    # Lower cheeks & muzzle taper (y=11..14)
    c.px(10, 11, Y0)
    c.hline(11, 14, 11, Y4)
    c.px(15, 11, Y5)
    c.px(16, 11, Y4)
    c.hline(17, 19, 11, Y3)
    c.px(20, 11, Y2)
    c.px(21, 11, Y0)

    c.px(11, 12, Y1)
    c.px(12, 12, Y2)
    c.px(13, 12, Y4)
    c.px(14, 12, Y4)
    c.px(15, 12, Y5)
    c.px(16, 12, Y4)
    c.px(17, 12, Y3)
    c.px(18, 12, Y2)
    c.px(19, 12, Y1)
    c.px(20, 12, Y1)

    c.px(13, 13, Y1)
    c.px(14, 13, Y3)
    c.px(15, 13, Y0)
    c.px(16, 13, Y1)
    c.px(17, 13, Y2)
    c.px(18, 13, Y1)

    c.px(14, 14, Y1)
    c.px(15, 14, Y0)
    c.px(16, 14, Y0)
    c.px(17, 14, Y1)

    return c.img


def draw_mancala_log_board():
    c = Canvas(32, 16)
    W0, W1, W2, W3, W4, W5, W6 = PALETTE["wood"]
    D0, D1, D2 = PALETTE["darkwood"][0], PALETTE["darkwood"][1], PALETTE["darkwood"][2]
    T0, T1, T2, T3, T4, T5 = PALETTE["teal"]
    S0, S1 = PALETTE["soil"][0], PALETTE["soil"][1]

    # Boat-shaped log hull vertical bounds per column x in 0..31
    def bounds(x):
        d = min(x, 31 - x)
        if d == 0:
            return (5, 6, 9)
        if d == 1:
            return (4, 7, 11)
        if d == 2:
            return (3, 7, 12)
        if d in (3, 4):
            return (2, 8, 12)
        return (1, 8, 13)

    # 1. Contact shadow beneath boat hull on sand
    for x in range(1, 31):
        _, _, bot_y = bounds(x)
        sy = bot_y + 1
        if sy < 16:
            c.px(x, sy, S0 if 4 <= x <= 27 else S1)
    c.px(31, 10, S1)
    c.px(30, 12, S1)
    c.px(28, 13, S0)

    # 2. Thick boat-shaped wooden log body (top plane + curved thick front hull)
    for x in range(32):
        top_y, front_y, bot_y = bounds(x)
        if x in (0, 31):
            c.vline(x, top_y, bot_y, W0)
            c.px(x, 6, W5 if x == 0 else W3)
            c.px(x, 7, W3 if x == 0 else W2)
            c.px(x, 8, W2 if x == 0 else W1)
            c.px(x, top_y, W0)
            c.px(x, bot_y, W0)
            continue

        # Top & bottom outline
        c.px(x, top_y, W0)
        c.px(x, bot_y, W0)

        # Top plane fill
        for y in range(top_y + 1, front_y):
            if y == top_y + 1:
                c.px(x, y, W6 if x < 20 else W5)
            else:
                c.px(x, y, W5 if x < 22 else W4)

        # 3/4 front rim bevel highlight
        if x < 18:
            c.px(x, front_y, W6)
        elif x < 27:
            c.px(x, front_y, W5)
        else:
            c.px(x, front_y, W4)

        # Thick log front face (front_y+1 .. bot_y-1)
        for y in range(front_y + 1, bot_y):
            rel = y - (front_y + 1)
            if rel == 0:
                col = W4 if x < 14 else (W3 if x < 24 else W2)
            elif rel == 1:
                col = W3 if x < 16 else (W2 if x < 26 else W1)
            elif rel == 2:
                col = W2 if x < 15 else W1
            else:
                col = W1
            c.px(x, y, col)

    # Carved wood grain lines on thick front face
    c.hline(6, 11, 10, W4)
    c.hline(14, 20, 11, W1)
    c.hline(8, 13, 12, W1)
    c.px(15, 9, W2)
    c.px(16, 9, W2)
    c.px(15, 5, W6)
    c.px(16, 5, W4)

    # 3. Two rows of 6 dark hollows (2x2 px each)
    pit_cols = [(7, 8), (10, 11), (13, 14), (17, 18), (20, 21), (23, 24)]
    pit_rows = [(3, 4), (6, 7)]
    for y0, y1 in pit_rows:
        for x0, x1 in pit_cols:
            c.px(x0, y0, D0)
            c.px(x1, y0, D0)
            c.px(x0, y1, D1)
            c.px(x1, y1, D2)
            # Subtle lit right/bottom lip on wood dividers
            if x1 + 1 not in (15, 25):
                c.px(x1 + 1, y1, W6 if x1 < 19 else W5)

    # 4. Wide end cups (x=2..5 and x=26..29, y=3..7) with heaped turquoise counters
    # Dark cup interiors first
    for x in range(2, 6):
        for y in range(3, 8):
            if (x == 2 and y in (3, 7)):
                continue
            c.px(x, y, D0 if y <= 4 or x == 2 else D1)

    for x in range(26, 30):
        for y in range(3, 8):
            if (x == 29 and y in (3, 7)):
                continue
            c.px(x, y, D0 if y <= 4 or x == 26 else D1)

    # Left wide cup heaped turquoise counters (cresting at y=1..2 above rim)
    left_counters = [
        (3, 1, T0), (4, 1, T0),
        (2, 2, T0), (3, 2, T5), (4, 2, T3), (5, 2, T0),
        (3, 3, T4), (4, 3, T2), (5, 3, T4),
        (2, 4, T4), (3, 4, T1), (4, 4, T5), (5, 4, T2),
        (2, 5, T2), (3, 5, T5), (4, 5, T3), (5, 5, T1),
        (2, 6, T1), (3, 6, T3), (4, 6, T4), (5, 6, T2),
        (3, 7, T1), (4, 7, T2),
    ]
    for x, y, col in left_counters:
        c.px(x, y, col)

    # Right wide cup heaped turquoise counters (cresting at y=1..2 above rim)
    right_counters = [
        (27, 1, T0), (28, 1, T0),
        (26, 2, T0), (27, 2, T5), (28, 2, T3), (29, 2, T0),
        (26, 3, T4), (27, 3, T2), (28, 3, T4),
        (26, 4, T2), (27, 4, T5), (28, 4, T1), (29, 4, T3),
        (26, 5, T4), (27, 5, T3), (28, 5, T4), (29, 5, T2),
        (26, 6, T1), (27, 6, T2), (28, 6, T3), (29, 6, T1),
        (27, 7, T1), (28, 7, T2),
    ]
    for x, y, col in right_counters:
        c.px(x, y, col)

    return c.img


def draw_sand_sailing_board():
    c = Canvas(32, 16)
    F0, F1, F2, F3, F4, F5 = PALETTE["floorwood"]
    N0, N1, N2, N3, N4, N5 = PALETTE["navy"]
    G0, G1, G2, G3, G4, G5 = PALETTE["darkwood"]
    S0, S1 = PALETTE["soil"][0], PALETTE["soil"][1]

    # 1. Soft ground contact shadow under wide belly and lifted crescent nose
    c.px(2, 13, S1)
    c.px(3, 14, S1)
    c.hline(4, 24, 14, S0)
    c.hline(25, 28, 13, S0)
    c.px(25, 14, S1)
    c.px(29, 13, S1)
    c.px(29, 12, S1)

    # 2. Wide datewood sandboard tail & main belly (x=1..23, y=4..13)
    # Rounded tail (x=1..3)
    c.vline(1, 6, 11, F0)

    c.px(2, 5, F0)
    c.vline(2, 6, 9, F5)
    c.px(2, 10, F4)
    c.px(2, 11, F2)
    c.px(2, 12, F0)

    c.px(3, 4, F0)
    c.vline(3, 5, 9, F5)
    c.px(3, 10, F5)
    c.px(3, 11, F3)
    c.px(3, 12, F2)
    c.px(3, 13, F0)

    # Main wide deck & belly thickness (x=4..23)
    c.hline(4, 23, 4, F0)
    c.rect(4, 5, 23, 9, F4)
    c.hline(4, 17, 5, F5)
    # Datewood longitudinal plank grain
    c.hline(3, 23, 7, F3)
    c.px(4, 6, F5)
    c.px(16, 6, F5)
    c.px(16, 8, F5)
    c.px(20, 8, F3)

    # 3/4 deck front bevel (y=10)
    c.hline(4, 18, 10, F5)
    c.hline(19, 23, 10, F4)

    # Thick wooden belly side/front resting on sand (y=11..13)
    c.hline(4, 14, 11, F3)
    c.hline(15, 23, 11, F2)
    c.px(9, 11, F2)
    c.px(17, 11, F1)

    c.hline(4, 11, 12, F2)
    c.hline(12, 23, 12, F1)

    c.hline(4, 23, 13, F0)

    # 3. Upturned crescent nose at the front (x=24..30, y=2..12)
    crescent_rows = {
        2: [(28, F0), (29, F0), (30, F0)],
        3: [(25, F0), (26, F0), (27, F0), (28, F5), (29, F5), (30, F0)],
        4: [(24, F0), (25, F5), (26, F5), (27, F5), (28, F5), (29, F4), (30, F0)],
        5: [(24, F3), (25, F4), (26, F4), (27, F5), (28, F2), (29, F0)],
        6: [(24, F3), (25, F4), (26, F5), (27, F2), (28, F0)],
        7: [(24, F2), (25, F3), (26, F4), (27, F1), (28, F0)],
        8: [(24, F4), (25, F3), (26, F4), (27, F4), (28, F3), (29, F0)],
        9: [(24, F4), (25, F3), (26, F4), (27, F4), (28, F5), (29, F3), (30, F0)],
        10: [(24, F4), (25, F4), (26, F3), (27, F2), (28, F2), (29, F1), (30, F0)],
        11: [(24, F2), (25, F2), (26, F1), (27, F1), (28, F0), (29, F0), (30, F0)],
        12: [(24, F1), (25, F0), (26, F0), (27, F0)],
    }
    for y, row in crescent_rows.items():
        for x, col in row:
            c.px(x, y, col)

    # 4. Single indigo kneeling pad on rear-center deck (x=5..14, y=5..9)
    # Subtle deck shadow cast by pad
    c.vline(15, 6, 9, F3)
    c.hline(6, 14, 10, F4)

    c.hline(6, 13, 5, N0)
    c.vline(5, 6, 8, N0)
    c.vline(14, 6, 8, N0)
    c.hline(6, 13, 9, N0)

    # Top padded bolster & molded kneeling recess
    c.px(6, 6, N5)
    c.hline(7, 11, 6, N4)
    c.hline(12, 13, 6, N3)

    c.px(6, 7, N4)
    c.hline(7, 12, 7, N2)
    c.px(9, 7, N3)
    c.px(10, 7, N3)
    c.px(13, 7, N3)

    # Front thickness of indigo pad
    c.px(6, 8, N3)
    c.hline(7, 11, 8, N2)
    c.hline(12, 13, 8, N1)

    # 5. High loop grip at the front (x=17..24, y=0..9) with visible 3D hollow arch
    # Shadow cast by loop grip across wooden foredeck
    c.px(19, 6, F2)
    c.px(20, 6, F2)
    c.px(20, 7, F2)
    c.px(21, 7, F2)
    c.px(21, 8, F3)

    # Back post rising from upper foredeck (x=17..19, y=1..5)
    c.px(17, 5, G0)
    c.px(18, 5, G3)
    c.px(19, 5, G0)
    c.vline(17, 1, 4, G0)
    c.vline(18, 1, 3, G5)
    c.px(18, 4, G4)
    c.vline(19, 2, 4, G0)

    # High top loop crossbar (y=0..2, x=18..23), leaving x=20..21 open below y=2
    c.hline(18, 23, 0, G0)
    c.hline(18, 21, 1, G5)
    c.px(22, 1, G4)
    c.px(23, 1, G3)
    c.px(24, 1, G0)
    c.px(20, 2, G0)
    c.px(21, 2, G0)

    # Front post descending to near side of foredeck (x=22..24, y=2..9)
    c.vline(22, 2, 8, G0)
    c.px(23, 2, G4)
    c.vline(23, 3, 6, G4)
    c.px(23, 7, G3)
    c.px(23, 8, G2)
    c.vline(24, 2, 8, G0)
    c.hline(22, 24, 9, G0)

    return c.img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    width, height = img.size
    opaque_count = 0
    for y in range(height):
        for x in range(width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite contains no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-desert-fox-statue", (32, 32), draw_desert_fox_statue()),
        ("fa-mancala-log-board", (32, 16), draw_mancala_log_board()),
        ("fa-sand-sailing-board", (32, 16), draw_sand_sailing_board()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()