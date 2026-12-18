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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def irange(a, b):
    return range(a, b + 1)


class SpriteCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def set(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def hline(self, x1, x2, y, col):
        for x in irange(min(x1, x2), max(x1, x2)):
            self.set(x, y, col)

    def vline(self, x, y1, y2, col):
        for y in irange(min(y1, y2), max(y1, y2)):
            self.set(x, y, col)

    def rect(self, x1, y1, x2, y2, col):
        for y in irange(min(y1, y2), max(y1, y2)):
            for x in irange(min(x1, x2), max(x1, x2)):
                self.set(x, y, col)

    def draw_layer(self, interior, outline_col, skip_outline=None):
        for (x, y) in interior:
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (nx, ny) not in interior and 0 <= nx < self.w and 0 <= ny < self.h:
                    if skip_outline is None or not skip_outline(nx, ny):
                        self.set(nx, ny, outline_col)
        for (x, y), col in interior.items():
            self.set(x, y, col)


def draw_kettle_pack():
    c = SpriteCanvas(32, 32)
    ink = RAMPS["ink"]
    cedar = RAMPS["cedar"]
    darkwood = RAMPS["darkwood"]
    kuro = RAMPS["kuro"]
    orange = RAMPS["orange"]
    yellow = RAMPS["yellow"]

    # 1. Soft opaque contact shadow
    c.hline(5, 24, 28, ink[0])
    c.set(4, 28, ink[1])
    c.set(25, 28, ink[1])
    c.hline(6, 23, 29, ink[0])
    c.set(5, 29, ink[1])
    c.set(24, 29, ink[1])
    c.hline(8, 21, 30, ink[1])

    # 2. Back-left shoulder strap hint
    strap_back = {
        (4, 12): darkwood[4],
        (5, 12): darkwood[4],
        (4, 13): darkwood[4],
        (4, 14): darkwood[3],
        (4, 15): darkwood[3],
        (4, 16): darkwood[2],
    }
    c.draw_layer(strap_back, darkwood[0])

    # 3. Tan backpack main body & open mouth back rim
    pack_interior = {}
    # Upper open collar back walls around kettle
    for x in irange(7, 9):
        pack_interior[(x, 10)] = cedar[5]
    for x in irange(20, 22):
        pack_interior[(x, 10)] = cedar[3]

    for y in irange(11, 15):
        for x in irange(6, 23):
            if 8 <= x <= 21:
                pack_interior[(x, y)] = cedar[0]
            elif x <= 7:
                pack_interior[(x, y)] = cedar[5] if y <= 13 else cedar[4]
            else:
                pack_interior[(x, y)] = cedar[3] if y <= 12 else cedar[2]

    # Lower pack canvas front & sides
    for y in irange(16, 25):
        for x in irange(6, 23):
            if x <= 9:
                col = cedar[5] if y <= 19 else cedar[4]
            elif x <= 17:
                col = cedar[4] if y <= 20 else cedar[3]
            elif x <= 21:
                col = cedar[3] if y <= 19 else cedar[2]
            else:
                col = cedar[2] if y <= 18 else cedar[1]
            pack_interior[(x, y)] = col

    # Subtle canvas texture stitches
    for tx, ty, tcol in [
        (7, 19, cedar[5]),
        (7, 23, cedar[3]),
        (21, 21, cedar[1]),
        (22, 24, cedar[1]),
    ]:
        pack_interior[(tx, ty)] = tcol

    c.draw_layer(pack_interior, cedar[0])

    # 4. Left side utility pouch
    pouch = {}
    for y in irange(18, 24):
        for x in irange(3, 5):
            if y == 18:
                pouch[(x, y)] = cedar[6] if x <= 4 else cedar[5]
            elif y == 19:
                pouch[(x, y)] = cedar[5] if x == 3 else cedar[4]
            elif y == 20:
                pouch[(x, y)] = cedar[1]
            else:
                pouch[(x, y)] = cedar[4] if x <= 4 else cedar[3]
    c.draw_layer(pouch, cedar[0], skip_outline=lambda nx, ny: nx >= 6)

    # 5. Bottom leather reinforcement boot
    boot = {}
    for x in irange(6, 23):
        if x <= 12:
            boot[(x, 26)] = darkwood[4]
        elif x <= 18:
            boot[(x, 26)] = darkwood[3]
        else:
            boot[(x, 26)] = darkwood[2]
    for x in irange(7, 22):
        if x <= 12:
            boot[(x, 27)] = darkwood[3]
        elif x <= 18:
            boot[(x, 27)] = darkwood[2]
        else:
            boot[(x, 27)] = darkwood[1]
    c.draw_layer(boot, darkwood[0], skip_outline=lambda nx, ny: ny == 25)
    for x in irange(6, 23):
        c.set(x, 25, darkwood[1] if x % 2 == 0 else darkwood[3])

    # 6. Squat black kettle sitting upright inside open backpack
    kettle = {}
    for y in irange(9, 17):
        if y == 9:
            x1, x2 = 11, 18
        elif y in (10, 17):
            x1, x2 = 10, 19
        else:
            x1, x2 = 9, 20
        for x in irange(x1, x2):
            d = math.hypot((x - 11.5) * 0.9, (y - 12.2) * 1.15)
            if d < 1.3:
                col = kuro[7]
            elif d < 2.5:
                col = kuro[6]
            elif d < 4.0:
                col = kuro[5]
            elif d < 5.7:
                col = kuro[4]
            elif d < 7.4:
                col = kuro[3]
            elif d < 9.0:
                col = kuro[2]
            else:
                col = kuro[1]
            if x == 19 and 13 <= y <= 15:
                col = kuro[2]
            kettle[(x, y)] = col

    # Kettle top rim & inset lid (3/4 top plane)
    for x in irange(11, 18):
        kettle[(x, 9)] = kuro[5] if x <= 14 else (kuro[4] if x <= 16 else kuro[3])
    kettle[(11, 10)] = kuro[5]
    kettle[(12, 10)] = kuro[1]
    kettle[(13, 10)] = kuro[5]
    kettle[(14, 10)] = kuro[4]
    kettle[(15, 10)] = kuro[4]
    kettle[(16, 10)] = kuro[3]
    kettle[(17, 10)] = kuro[1]
    kettle[(18, 10)] = kuro[2]
    for x in irange(11, 18):
        kettle[(x, 11)] = kuro[5] if x <= 13 else (kuro[4] if x <= 16 else kuro[2])
    for x in irange(13, 17):
        kettle[(x, 12)] = kuro[1]

    # Kettle lid knob
    kettle[(14, 7)] = kuro[6]
    kettle[(15, 7)] = kuro[4]
    kettle[(14, 8)] = kuro[2]
    kettle[(15, 8)] = kuro[1]

    c.draw_layer(kettle, kuro[0])

    # Raised bail arching clearly above the kettle rim with air gap at y=4..6
    bail = {}
    for x in irange(12, 17):
        bail[(x, 2)] = kuro[6] if x <= 14 else kuro[5]
    bail[(11, 3)] = kuro[5]
    bail[(10, 4)] = kuro[5]
    for y in irange(5, 9):
        bail[(9, y)] = kuro[5] if y <= 6 else kuro[4]
    bail[(18, 3)] = kuro[4]
    bail[(19, 4)] = kuro[4]
    for y in irange(5, 9):
        bail[(20, y)] = kuro[3] if y <= 7 else kuro[2]
    c.draw_layer(bail, kuro[0])

    # 7. Right side split gap & copper spout poking through
    c.rect(22, 13, 24, 17, cedar[0])
    c.set(21, 13, yellow[4])

    spout = {
        (21, 15): orange[2],
        (22, 15): orange[3],
        (23, 15): orange[2],
        (24, 15): orange[1],
        (21, 14): orange[3],
        (22, 14): orange[4],
        (23, 14): orange[3],
        (24, 14): orange[2],
        (25, 14): orange[1],
        (23, 13): orange[4],
        (24, 13): orange[4],
        (25, 13): orange[3],
        (26, 13): orange[1],
        (24, 12): orange[5],
        (25, 12): orange[5],
        (26, 12): orange[3],
        (27, 12): orange[2],
        (26, 11): orange[5],
        (27, 11): orange[4],
        (28, 11): orange[3],
        (27, 10): orange[5],
        (28, 10): orange[5],
        (29, 12): orange[3],
    }
    c.draw_layer(spout, orange[0], skip_outline=lambda nx, ny: nx <= 21)
    c.set(29, 11, orange[0])
    c.set(30, 11, orange[0])

    # 8. Front rolled tan collar wrapping across lower kettle belly
    for x in irange(7, 22):
        y_top = 16 if (x <= 8 or x >= 21) else 17
        c.set(x, y_top, cedar[0])
        if x <= 13:
            rim_col = cedar[6]
        elif x <= 18:
            rim_col = cedar[5]
        else:
            rim_col = cedar[4]
        c.set(x, y_top + 1, rim_col)
        c.set(x, y_top + 2, cedar[2] if x <= 15 else cedar[1])

    # Front utility pocket
    c.hline(9, 20, 20, cedar[5])
    c.hline(10, 14, 20, cedar[6])
    for x in irange(8, 21):
        c.set(x, 21, cedar[5] if x <= 14 else cedar[4])
        c.set(x, 22, cedar[1])
        for y in irange(23, 24):
            c.set(x, y, cedar[4] if x <= 13 else (cedar[3] if x <= 18 else cedar[2]))
    c.vline(7, 20, 24, cedar[2])
    c.vline(22, 20, 24, cedar[1])

    # Central leather strap & brass buckle on front pocket
    for y in irange(19, 25):
        c.set(13, y, darkwood[0])
        c.set(14, y, darkwood[4])
        c.set(15, y, darkwood[3])
        c.set(16, y, darkwood[0])
    c.hline(14, 15, 26, darkwood[0])

    buckle = {
        (13, 22): yellow[5],
        (14, 22): yellow[4],
        (15, 22): yellow[4],
        (16, 22): yellow[3],
        (13, 23): yellow[4],
        (14, 23): darkwood[1],
        (15, 23): yellow[5],
        (16, 23): yellow[2],
    }
    c.draw_layer(buckle, yellow[0])

    return c.img


def draw_boulder_picnic_table():
    c = SpriteCanvas(48, 32)
    ink = RAMPS["ink"]
    ibushi = RAMPS["ibushi"]
    fw = RAMPS["floorwood"]

    # 1. Separate boulder contact shadows + dark opening beneath tabletop
    c.hline(3, 15, 28, ink[0])
    c.set(2, 28, ink[1])
    c.set(16, 28, ink[1])
    c.hline(4, 14, 29, ink[0])
    c.set(3, 29, ink[1])
    c.set(15, 29, ink[1])

    c.hline(32, 44, 28, ink[0])
    c.set(31, 28, ink[1])
    c.set(45, 28, ink[1])
    c.hline(33, 43, 29, ink[0])
    c.set(32, 29, ink[1])
    c.set(44, 29, ink[1])

    # Deep dark opening directly beneath tabletop between the two separate boulders
    c.rect(15, 20, 32, 24, ink[0])
    c.hline(15, 18, 25, ink[0])
    c.hline(29, 32, 25, ink[0])
    c.hline(19, 28, 25, ink[1])
    c.hline(15, 17, 26, ink[1])
    c.hline(30, 32, 26, ink[1])

    # 2. Left gray boulder with rounded outer stone shoulder
    left_spans = {
        5: (4, 7),
        6: (3, 10),
        7: (2, 13),
        8: (2, 14),
        9: (2, 15),
        10: (2, 15),
        11: (2, 16),
        12: (2, 16),
        13: (2, 16),
        14: (2, 16),
        15: (2, 16),
        16: (2, 16),
        17: (2, 16),
        18: (2, 16),
        19: (2, 16),
        20: (2, 16),
        21: (2, 16),
        22: (2, 16),
        23: (2, 16),
        24: (2, 15),
        25: (2, 15),
        26: (3, 14),
        27: (4, 13),
    }
    left_boulder = {}
    for y, (x1, x2) in left_spans.items():
        for x in irange(x1, x2):
            if y <= 11 and x <= 8:
                d = math.hypot(x - 4.5, y - 7.0)
                if d < 1.5:
                    col = ibushi[7]
                elif d < 3.2:
                    col = ibushi[6]
                else:
                    col = ibushi[5]
            elif y <= 14 and x <= 8:
                col = ibushi[5] if (y == 13 and 3 <= x <= 6) else ibushi[4]
            elif x >= 13 and y >= 20:
                col = ibushi[1] if x >= 15 else ibushi[2]
            elif y in (20, 21) and x >= 8:
                col = ibushi[1]
            elif y >= 25:
                col = ibushi[2] if x <= 11 else ibushi[1]
            elif y >= 21:
                col = ibushi[3]
            else:
                col = ibushi[4] if x <= 7 else ibushi[3]
            left_boulder[(x, y)] = col

    # Facet crack on left boulder front
    for cx, cy in [(4, 19), (5, 20), (6, 21), (7, 21)]:
        left_boulder[(cx, cy)] = ibushi[1]
    left_boulder[(5, 21)] = ibushi[5]
    left_boulder[(6, 22)] = ibushi[4]
    # Contact shadow of plank ends on left boulder shoulder
    for cy in irange(14, 19):
        left_boulder[(7, cy)] = ibushi[2]

    c.draw_layer(left_boulder, ibushi[0])

    # 3. Right gray boulder with rounded outer stone shoulder (top-left lit)
    right_spans = {
        5: (40, 43),
        6: (38, 44),
        7: (34, 45),
        8: (33, 45),
        9: (32, 45),
        10: (32, 45),
        11: (31, 45),
        12: (31, 45),
        13: (31, 45),
        14: (31, 45),
        15: (31, 45),
        16: (31, 45),
        17: (31, 45),
        18: (31, 45),
        19: (31, 45),
        20: (31, 45),
        21: (31, 45),
        22: (31, 45),
        23: (31, 45),
        24: (32, 45),
        25: (32, 45),
        26: (33, 44),
        27: (34, 43),
    }
    right_boulder = {}
    for y, (x1, x2) in right_spans.items():
        for x in irange(x1, x2):
            if y <= 11 and x >= 39:
                d = math.hypot(x - 40.5, y - 6.8)
                if d < 1.3:
                    col = ibushi[7]
                elif d < 2.8:
                    col = ibushi[6]
                elif x <= 43:
                    col = ibushi[5]
                else:
                    col = ibushi[4]
            elif x >= 44:
                col = ibushi[2] if y <= 21 else ibushi[1]
            elif x <= 34 and y >= 20:
                col = ibushi[1] if x <= 32 else ibushi[2]
            elif y in (20, 21) and x <= 39:
                col = ibushi[1]
            elif y >= 25:
                col = ibushi[1] if x >= 40 else ibushi[2]
            elif y <= 19 and 39 <= x <= 42:
                col = ibushi[4]
            else:
                col = ibushi[3]
            right_boulder[(x, y)] = col

    # Facet crack & plank-end shadow on right boulder
    for cx, cy in [(38, 19), (39, 20), (40, 20), (41, 21)]:
        right_boulder[(cx, cy)] = ibushi[1]
    right_boulder[(39, 21)] = ibushi[4]
    for cy in irange(8, 19):
        right_boulder[(39, cy)] = ibushi[2]
        if cy >= 13:
            right_boulder[(40, cy)] = ibushi[2]

    c.draw_layer(right_boulder, ibushi[0])

    # 4. Two broad honey-colored planks resting across the boulders
    # Back plank (x=8..39, y=6..12)
    c.hline(9, 38, 6, fw[0])
    for y in irange(7, 11):
        c.set(8, y, fw[0])
        c.set(39, y, fw[0])
    for x in irange(9, 38):
        c.set(x, 7, fw[5] if x <= 32 else (fw[4] if x <= 36 else fw[3]))
        c.set(x, 8, fw[4] if x <= 36 else fw[3])
        c.set(x, 9, fw[4] if x <= 36 else fw[3])
        c.set(x, 10, fw[4] if x <= 33 else (fw[3] if x <= 37 else fw[2]))
        c.set(x, 11, fw[2] if x <= 29 else fw[1])

    # Back plank sunlit streaks, grain & knot
    c.hline(10, 17, 8, fw[5])
    c.hline(23, 28, 8, fw[5])
    c.hline(19, 22, 8, fw[3])
    c.hline(31, 35, 8, fw[3])
    c.hline(13, 16, 9, fw[3])
    c.set(26, 9, fw[2])
    c.set(25, 9, fw[3])
    c.set(27, 9, fw[3])
    c.vline(9, 7, 9, fw[5])

    # Distinct dark seam/gap between the two broad planks (with dark opening glimpse in middle)
    c.hline(8, 39, 12, fw[0])
    c.hline(18, 29, 12, ink[0])

    # Front plank (x=7..40, y=13..19: 4px broad top plane + 2px front face + outline)
    for y in irange(13, 18):
        c.set(7, y, fw[0])
        c.set(40, y, fw[0])
    c.hline(8, 39, 19, fw[0])

    for x in irange(8, 39):
        c.set(x, 13, fw[5] if x <= 33 else (fw[4] if x <= 37 else fw[3]))
        c.set(x, 14, fw[4] if x <= 37 else fw[3])
        c.set(x, 15, fw[4] if x <= 37 else fw[3])
        c.set(x, 16, fw[5] if x <= 28 else (fw[4] if x <= 37 else fw[3]))
        c.set(x, 17, fw[3] if x <= 22 else (fw[2] if x <= 35 else fw[1]))
        c.set(x, 18, fw[2] if x <= 18 else fw[1])

    # Front plank sunlit streaks, grain, knot & front-edge checks
    c.hline(9, 15, 14, fw[5])
    c.hline(21, 26, 14, fw[5])
    c.hline(16, 19, 14, fw[3])
    c.hline(29, 34, 14, fw[3])
    c.hline(23, 27, 15, fw[3])
    c.set(15, 15, fw[2])
    c.set(14, 15, fw[3])
    c.set(16, 15, fw[3])
    c.vline(8, 13, 16, fw[5])
    for gx in (10, 17, 28, 36):
        c.set(gx, 17, fw[1])

    return c.img


def draw_hooded_bedroll():
    c = SpriteCanvas(32, 32)
    ink = RAMPS["ink"]
    red = RAMPS["red"]
    cream = RAMPS["cream"]
    darkwood = RAMPS["darkwood"]
    steel = RAMPS["steel"]

    # 1. Ground contact shadows under flat hood and rolled cylinder
    c.vline(27, 7, 12, ink[1])
    c.hline(5, 26, 28, ink[0])
    c.set(4, 28, ink[1])
    c.set(27, 28, ink[1])
    c.hline(6, 25, 29, ink[0])
    c.set(5, 29, ink[1])
    c.set(26, 29, ink[1])
    c.hline(8, 23, 30, ink[1])

    # 2. Flat hood spread behind the cylinder — rust-red outer shell rim
    hood_spans = {
        3: (11, 20),
        4: (9, 22),
        5: (7, 24),
        6: (6, 25),
        7: (6, 25),
        8: (6, 25),
        9: (6, 25),
        10: (6, 25),
        11: (6, 25),
        12: (6, 25),
        13: (6, 25),
        14: (6, 25),
    }
    hood_shell = {}
    for y, (x1, x2) in hood_spans.items():
        for x in irange(x1, x2):
            if y <= 4 and x <= 16:
                col = red[5]
            elif x <= 8 and y <= 9:
                col = red[5] if x == 6 else red[4]
            elif x <= 17:
                col = red[4]
            elif x <= 23:
                col = red[3]
            else:
                col = red[2]
            hood_shell[(x, y)] = col
    c.draw_layer(hood_shell, red[0])

    # 3. Cream-lined hood interior spread flat behind cylinder
    cream_spans = {
        6: (11, 20),
        7: (9, 22),
        8: (9, 22),
        9: (9, 22),
        10: (9, 22),
        11: (9, 22),
        12: (9, 22),
        13: (9, 22),
    }
    hood_cream = {}
    for y, (x1, x2) in cream_spans.items():
        for x in irange(x1, x2):
            if y <= 7:
                col = cream[6] if x <= 16 else cream[5]
            elif y <= 9:
                col = cream[5] if x <= 15 else cream[4]
            elif y == 10:
                col = cream[4] if x <= 14 else cream[3]
            elif y == 11:
                col = cream[2]
            else:
                col = cream[1]
            # Quilted fleece stitching inside hood
            if x in (13, 18) and 7 <= y <= 10:
                col = cream[3] if y <= 9 else cream[2]
            elif x in (14, 19) and 7 <= y <= 9:
                col = cream[6] if x == 14 else cream[5]
            hood_cream[(x, y)] = col
    c.draw_layer(hood_cream, cream[0], skip_outline=lambda nx, ny: ny >= 14)

    # 4. Fat rust-red rolled cylinder in front
    cyl = {}
    for x in irange(3, 28):
        if x in (3, 28):
            y1, y2 = 16, 23
        elif x in (4, 27):
            y1, y2 = 14, 25
        elif x in (5, 26):
            y1, y2 = 13, 26
        elif 14 <= x <= 18:
            y1, y2 = 13, 26
        else:
            y1, y2 = 12, 27

        for y in irange(y1, y2):
            if y == 12:
                col = red[4] if x <= 24 else red[3]
            elif y in (13, 14):
                col = red[5] if x <= 24 else red[4]
            elif y <= 17:
                col = red[4] if x <= 23 else red[3]
            elif y <= 21:
                col = red[3] if x <= 24 else red[2]
            elif y <= 24:
                col = red[2] if x <= 25 else red[1]
            else:
                col = red[1]
                if y == 25 and (9 <= x <= 12 or 20 <= x <= 23):
                    col = red[2]
            cyl[(x, y)] = col

    # Curved quilted baffles & cinch pleats around fat cylinder
    for y in irange(12, 27):
        bx1 = 11 if 15 <= y <= 22 else 10
        bx2 = 23 if 15 <= y <= 22 else 22
        for bx in (bx1, bx2):
            if (bx, y) in cyl:
                cyl[(bx, y)] = red[3] if y <= 16 else (red[2] if y <= 21 else red[1])
            if (bx + 1, y) in cyl and 13 <= y <= 17:
                cyl[(bx + 1, y)] = red[5] if bx == bx1 else red[4]

    # Cinch gathers next to middle strap
    for px, py, pcol in [
        (12, 16, red[2]),
        (13, 16, red[2]),
        (13, 22, red[1]),
        (19, 16, red[2]),
        (20, 16, red[2]),
        (19, 22, red[1]),
    ]:
        if (px, py) in cyl:
            cyl[(px, py)] = pcol

    # Left elliptical end-cap rim & rolled cream-lining spiral
    for y in irange(13, 26):
        rx = 8 if 15 <= y <= 24 else 7
        if (rx, y) in cyl:
            cyl[(rx, y)] = red[2] if y <= 19 else red[1]
        for lx in irange(3, rx - 1):
            if (lx, y) in cyl:
                cyl[(lx, y)] = red[3] if y <= 19 else red[2]

    c.draw_layer(cyl, red[0])

    # Coiled cream lining swirl visible on left end-cap
    spiral_cream = {
        (5, 15): cream[5],
        (4, 16): cream[5],
        (4, 17): cream[5],
        (4, 18): cream[4],
        (4, 19): cream[4],
        (4, 20): cream[3],
        (4, 21): cream[3],
        (5, 22): cream[2],
        (6, 21): cream[3],
        (6, 20): cream[4],
        (6, 19): cream[4],
        (6, 18): cream[5],
        (5, 19): cream[5],
    }
    c.draw_layer(spiral_cream, cream[0])

    # 5. Broad middle strap & steel cinch buckle
    strap = {}
    for y in irange(13, 26):
        for x in irange(15, 17):
            if y <= 14:
                col = darkwood[5] if x <= 16 else darkwood[4]
            elif y <= 16:
                col = darkwood[4] if x <= 16 else darkwood[3]
            elif y <= 22:
                col = darkwood[1]
            elif y <= 24:
                col = darkwood[3] if x <= 16 else darkwood[2]
            else:
                col = darkwood[2] if x == 15 else darkwood[1]
            strap[(x, y)] = col
    c.draw_layer(strap, darkwood[0])

    buckle = {
        (14, 17): steel[6],
        (15, 17): steel[6],
        (16, 17): steel[5],
        (17, 17): steel[5],
        (18, 17): steel[4],
        (14, 18): steel[5],
        (15, 18): darkwood[2],
        (16, 18): steel[6],
        (17, 18): darkwood[1],
        (18, 18): steel[2],
        (14, 19): steel[5],
        (15, 19): darkwood[1],
        (16, 19): steel[4],
        (17, 19): darkwood[1],
        (18, 19): steel[2],
        (14, 20): steel[4],
        (15, 20): steel[4],
        (16, 20): steel[5],
        (17, 20): steel[2],
        (18, 20): steel[2],
    }
    c.draw_layer(buckle, steel[0])

    return c.img


def validate_sprite(img, expected_size, sprite_id):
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
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-kettle-pack", (32, 32), draw_kettle_pack()),
        ("fa-boulder-picnic-table", (48, 32), draw_boulder_picnic_table()),
        ("fa-hooded-bedroll", (32, 32), draw_hooded_bedroll()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()