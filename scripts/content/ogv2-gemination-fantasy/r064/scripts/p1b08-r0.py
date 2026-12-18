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


class PixelCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, color):
        if not (0 <= x < self.w and 0 <= y < self.h):
            raise ValueError(f"Pixel ({x}, {y}) out of bounds ({self.w}x{self.h})")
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

    def rect(self, x1, y1, x2, y2, fill=None, outline=None):
        self.draw.rectangle([x1, y1, x2, y2], fill=fill, outline=outline)

    def poly(self, pts, fill=None, outline=None):
        self.draw.polygon(pts, fill=fill, outline=outline)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def draw_tricorn_letter_rack():
    c = PixelCanvas(32, 32)
    INK = PAL["ink"]
    PAVE = PAL["pavement"]
    WOOD = PAL["wood"]
    FELT = PAL["kuro"]
    ENV = PAL["cream"]
    RED = PAL["red"]
    BRASS = PAL["yellow"]

    # 1. Opaque soft contact shadow
    c.hline(4, 27, 29, INK[0])
    c.px(3, 29, PAVE[0])
    c.px(28, 29, PAVE[0])
    c.hline(6, 25, 30, PAVE[0])
    c.hline(10, 21, 28, INK[0])

    # 2. Low teak stand (3/4 top deck + front apron + bracket feet)
    c.hline(5, 26, 19, WOOD[0])
    c.px(4, 20, WOOD[0])
    c.hline(5, 17, 20, WOOD[5])
    c.hline(18, 26, 20, WOOD[4])
    c.px(27, 20, WOOD[0])

    c.px(3, 21, WOOD[0])
    c.hline(4, 15, 21, WOOD[5])
    c.hline(16, 23, 21, WOOD[4])
    c.hline(24, 27, 21, WOOD[3])
    c.px(28, 21, WOOD[0])

    c.px(3, 22, WOOD[0])
    c.hline(4, 14, 22, WOOD[4])
    c.hline(15, 23, 22, WOOD[3])
    c.hline(24, 27, 22, WOOD[2])
    c.px(28, 22, WOOD[0])

    c.px(3, 23, WOOD[0])
    c.hline(4, 12, 23, WOOD[5])
    c.hline(13, 22, 23, WOOD[4])
    c.hline(23, 27, 23, WOOD[3])
    c.px(28, 23, WOOD[0])

    # Teak wood grain & cast shadow under tricorn base
    c.px(5, 22, WOOD[5])
    c.px(25, 21, WOOD[2])
    c.hline(7, 24, 22, WOOD[2])
    c.hline(10, 21, 23, WOOD[2])

    # Beveled front crest of teak top plane
    c.px(3, 24, WOOD[0])
    c.hline(4, 16, 24, WOOD[6])
    c.hline(17, 23, 24, WOOD[5])
    c.hline(24, 27, 24, WOOD[4])
    c.px(28, 24, WOOD[0])

    # Front thickness of stand
    c.px(3, 25, WOOD[0])
    c.hline(4, 14, 25, WOOD[4])
    c.hline(15, 22, 25, WOOD[3])
    c.hline(23, 27, 25, WOOD[2])
    c.px(28, 25, WOOD[0])
    c.hline(6, 10, 25, WOOD[5])

    c.px(3, 26, WOOD[0])
    c.hline(4, 12, 26, WOOD[3])
    c.hline(13, 22, 26, WOOD[2])
    c.hline(23, 27, 26, WOOD[1])
    c.px(28, 26, WOOD[0])
    c.hline(16, 20, 26, WOOD[3])

    # Bracket feet at y=27..28
    c.px(3, 27, WOOD[0])
    c.hline(4, 7, 27, WOOD[3])
    c.px(8, 27, WOOD[2])
    c.px(9, 27, WOOD[0])
    c.hline(10, 21, 27, WOOD[0])
    c.px(22, 27, WOOD[0])
    c.hline(23, 25, 27, WOOD[2])
    c.hline(26, 27, 27, WOOD[1])
    c.px(28, 27, WOOD[0])

    c.hline(4, 8, 28, WOOD[0])
    c.hline(23, 27, 28, WOOD[0])

    # 3. Rear upturned black felt brim (Brim 1) forming the rear pocket
    c.hline(4, 6, 5, FELT[0])
    c.hline(7, 24, 6, FELT[0])
    c.hline(25, 27, 5, FELT[0])

    c.vline(3, 6, 11, FELT[0])
    c.px(4, 12, FELT[0])
    c.vline(28, 6, 11, FELT[0])
    c.px(27, 12, FELT[0])

    # Highlighted upturned rim of rear brim
    c.hline(4, 6, 6, FELT[6])
    c.hline(7, 15, 7, FELT[5])
    c.hline(16, 24, 7, FELT[4])
    c.hline(25, 27, 6, FELT[5])

    # Rear pocket concave interior shadow
    for y in range(7, 13):
        for x in range(4, 28):
            if (y == 7 and 7 <= x <= 24) or (y == 12 and x in (4, 27)):
                continue
            if x in (4, 5):
                c.px(x, y, FELT[3] if y <= 8 else FELT[2])
            elif x in (26, 27):
                c.px(x, y, FELT[2] if y <= 8 else FELT[1])
            elif x in (6, 7, 24, 25):
                c.px(x, y, FELT[1])
            else:
                c.px(x, y, FELT[0])

    # 4. Cream envelopes sitting in the rear pocket & peeking above the rear brim
    # Envelope 1 (left-rear, tilted/stepped higher)
    c.hline(9, 14, 2, ENV[0])
    c.vline(8, 3, 10, ENV[0])
    c.vline(15, 3, 10, ENV[0])
    for y in range(3, 11):
        for x in range(9, 15):
            if y <= 4:
                col = ENV[6]
            elif y <= 8:
                col = ENV[5]
            else:
                col = ENV[4]
            c.px(x, y, col)
    # Envelope 1 V-flap seam
    c.px(9, 3, ENV[3])
    c.px(14, 3, ENV[2])
    c.px(10, 4, ENV[2])
    c.px(13, 4, ENV[2])
    c.px(11, 5, ENV[2])
    c.px(12, 5, ENV[2])

    # Envelope 2 (right-rear, overlapping 1px in front with a tiny red wax seal)
    c.hline(15, 21, 3, ENV[0])
    c.vline(14, 4, 10, ENV[0])
    c.vline(22, 4, 10, ENV[0])
    for y in range(4, 11):
        for x in range(15, 22):
            if y == 4:
                col = ENV[6] if x <= 18 else ENV[5]
            elif y <= 8:
                col = ENV[5] if x <= 18 else ENV[4]
            else:
                col = ENV[3]
            c.px(x, y, col)
    # Envelope 2 V-flap seam & wax seal
    c.px(15, 4, ENV[3])
    c.px(21, 4, ENV[2])
    c.px(16, 5, ENV[2])
    c.px(20, 5, ENV[2])
    c.px(17, 6, ENV[2])
    c.px(19, 6, ENV[2])
    c.px(18, 6, RED[4])
    c.px(18, 7, RED[2])

    # 5. Central tricorn felt crown / pocket divider forming the two front pockets
    c.hline(8, 23, 10, FELT[0])
    c.px(6, 11, FELT[0])
    c.px(7, 11, FELT[4])
    c.hline(8, 15, 11, FELT[5])
    c.hline(16, 23, 11, FELT[4])
    c.px(24, 11, FELT[3])
    c.px(25, 11, FELT[0])

    # Deep concave cavities of the front-left & front-right pockets
    for y in range(12, 18):
        for x in range(5, 27):
            if x in (15, 16) and y <= 15:
                # Center divider rib separating left and right front pockets
                c.px(x, y, FELT[3] if x == 15 else FELT[2])
            else:
                c.px(x, y, FELT[0] if y >= 14 else FELT[1])

    # 6. Front-left & front-right upturned black felt brims (Brims 2 & 3)
    rim_left = {
        4: 11, 5: 11,
        6: 12, 7: 12,
        8: 13, 9: 13,
        10: 14, 11: 14,
        12: 15, 13: 15,
        14: 16, 15: 16,
    }
    bot_left = {
        4: 15,
        5: 18,
        6: 20, 7: 20,
        8: 21, 9: 21, 10: 21,
        11: 22, 12: 22, 13: 22, 14: 22, 15: 22,
    }

    # Draw Front-Left Upturned Brim
    for x in range(4, 16):
        yr = rim_left[x]
        yb = bot_left[x]
        c.px(x, yr - 1, FELT[0])
        if x == 4:
            c.vline(4, yr, yb, FELT[0])
            continue
        c.px(x, yr, FELT[6] if x <= 8 else (FELT[5] if x <= 13 else FELT[4]))
        prev_b = bot_left[x - 1]
        for y in range(yr + 1, yb):
            if y > prev_b:
                c.px(x, y, FELT[0])
            elif x == 15:
                c.px(x, y, FELT[0])
            else:
                dy = y - yr
                if dy <= 2:
                    c.px(x, y, FELT[4])
                elif y >= yb - 1:
                    c.px(x, y, FELT[2])
                else:
                    c.px(x, y, FELT[3])
        c.px(x, yb, FELT[0])

    # Draw Front-Right Upturned Brim (mirror shape, shaded for top-left lighting)
    for x in range(16, 28):
        xm = 31 - x
        yr = rim_left[xm]
        yb = bot_left[xm]
        c.px(x, yr - 1, FELT[0])
        if x == 27:
            c.vline(27, yr, yb, FELT[0])
            continue
        c.px(x, yr, FELT[5] if xm <= 7 else (FELT[4] if xm <= 13 else FELT[3]))
        next_b = bot_left[xm - 1]
        for y in range(yr + 1, yb):
            if y > next_b:
                c.px(x, y, FELT[0])
            elif x == 16:
                c.px(x, y, FELT[0])
            else:
                dy = y - yr
                if dy <= 1:
                    c.px(x, y, FELT[3])
                elif y >= yb - 2 or x >= 23:
                    c.px(x, y, FELT[1])
                else:
                    c.px(x, y, FELT[2])
        c.px(x, yb, FELT[0])

    # 7. Brass clasp facing front (pinning the front brims together)
    c.hline(14, 17, 16, BRASS[0])
    c.px(13, 17, BRASS[0])
    c.px(14, 17, BRASS[5])
    c.px(15, 17, BRASS[5])
    c.px(16, 17, BRASS[4])
    c.px(17, 17, BRASS[3])
    c.px(18, 17, BRASS[0])

    c.px(13, 18, BRASS[0])
    c.px(14, 18, BRASS[5])
    c.px(15, 18, BRASS[1])
    c.px(16, 18, BRASS[1])
    c.px(17, 18, BRASS[3])
    c.px(18, 18, BRASS[0])

    c.px(13, 19, BRASS[0])
    c.px(14, 19, BRASS[4])
    c.px(15, 19, BRASS[5])
    c.px(16, 19, BRASS[3])
    c.px(17, 19, BRASS[2])
    c.px(18, 19, BRASS[0])

    c.px(13, 20, BRASS[0])
    c.px(14, 20, BRASS[4])
    c.px(15, 20, BRASS[1])
    c.px(16, 20, BRASS[0])
    c.px(17, 20, BRASS[2])
    c.px(18, 20, BRASS[0])

    c.px(13, 21, BRASS[0])
    c.px(14, 21, BRASS[3])
    c.px(15, 21, BRASS[3])
    c.px(16, 21, BRASS[2])
    c.px(17, 21, BRASS[1])
    c.px(18, 21, BRASS[0])

    c.hline(14, 17, 22, BRASS[0])

    return c.img


def draw_pineapple_deck_lamp():
    c = PixelCanvas(32, 32)
    INK = PAL["ink"]
    PAVE = PAL["pavement"]
    BRASS = PAL["yellow"]
    AMBER = PAL["orange"]
    COPPER = PAL["aka"]

    # 1. Opaque soft contact shadow
    c.hline(7, 23, 28, PAVE[0])
    c.hline(7, 23, 29, PAVE[0])
    c.hline(9, 21, 29, INK[0])
    c.hline(10, 20, 30, PAVE[0])
    c.hline(12, 18, 30, INK[0])

    # 2. Flared brass foot (centered at x=15, showing 3/4 top flare & front deck flange)
    c.px(10, 23, BRASS[0])
    c.hline(11, 14, 23, BRASS[4])
    c.hline(15, 17, 23, BRASS[3])
    c.hline(18, 19, 23, BRASS[2])
    c.px(20, 23, BRASS[0])

    c.px(9, 24, BRASS[0])
    c.px(10, 24, BRASS[5])
    c.hline(11, 14, 24, BRASS[4])
    c.hline(15, 17, 24, BRASS[3])
    c.hline(18, 20, 24, BRASS[2])
    c.px(21, 24, BRASS[0])

    c.px(8, 25, BRASS[0])
    c.hline(9, 13, 25, BRASS[5])
    c.hline(14, 16, 25, BRASS[4])
    c.hline(17, 19, 25, BRASS[3])
    c.hline(20, 21, 25, BRASS[2])
    c.px(22, 25, BRASS[0])

    c.px(7, 26, BRASS[0])
    c.px(8, 26, BRASS[4])
    c.hline(9, 12, 26, BRASS[5])
    c.hline(13, 16, 26, BRASS[4])
    c.hline(17, 19, 26, BRASS[3])
    c.hline(20, 21, 26, BRASS[2])
    c.px(22, 26, BRASS[1])
    c.px(23, 26, BRASS[0])

    c.px(7, 27, BRASS[0])
    c.px(8, 27, BRASS[3])
    c.px(9, 27, BRASS[1])  # left deck bolt recess
    c.hline(10, 13, 27, BRASS[4])
    c.hline(14, 17, 27, BRASS[3])
    c.hline(18, 20, 27, BRASS[2])
    c.px(21, 27, BRASS[0])  # right deck bolt recess
    c.px(22, 27, BRASS[1])
    c.px(23, 27, BRASS[0])

    c.hline(8, 9, 28, BRASS[0])
    c.hline(10, 13, 28, BRASS[3])
    c.hline(14, 17, 28, BRASS[2])
    c.hline(18, 20, 28, BRASS[1])
    c.hline(21, 22, 28, BRASS[0])

    c.hline(10, 20, 29, BRASS[0])

    # 3. Squat amber glass pineapple with broad 5x5 diamond panes
    glass_profile = {
        10: (9, 21),
        11: (7, 23),
        12: (6, 24),
        13: (5, 25),
        14: (5, 25),
        15: (5, 25),
        16: (5, 25),
        17: (5, 25),
        18: (5, 25),
        19: (5, 25),
        20: (6, 24),
        21: (7, 23),
        22: (8, 22),
        23: (10, 20),
        24: (12, 18),
    }

    def in_glass(gx, gy):
        if gy not in glass_profile:
            return False
        lo, hi = glass_profile[gy]
        return lo <= gx <= hi

    for y, (x_lo, x_hi) in glass_profile.items():
        for x in range(x_lo, x_hi + 1):
            # 4-connected self-colored amber outline
            if not (in_glass(x - 1, y) and in_glass(x + 1, y) and in_glass(x, y - 1) and in_glass(x, y + 1)):
                c.px(x, y, AMBER[0])
                continue

            u = (x - 15) + (y - 17)
            v = (x - 15) - (y - 17)

            # Diagonal diamond mullions (period 6 -> broad 5x5 diamond facets)
            if (u % 6 == 3) or (v % 6 == 3):
                if x >= 21 or y >= 22:
                    c.px(x, y, AMBER[0])
                elif x <= 10 and y <= 14:
                    c.px(x, y, AMBER[2])
                else:
                    c.px(x, y, AMBER[1])
                continue

            ru = ((u + 3) // 6) * 6
            rv = ((v + 3) // 6) * 6
            cx = 15 + (ru + rv) // 2
            cy = 17 + (ru - rv) // 2
            dx = x - cx
            dy = y - cy
            f = dx + dy  # ranges -2 (top-left bevel) to +2 (bottom-right bevel)

            if (cx, cy) in ((12, 14), (15, 17)):
                if f <= -1:
                    col = AMBER[5]
                elif f <= 1:
                    col = AMBER[4]
                else:
                    col = AMBER[3]
            elif cx <= 15 and cy <= 17:
                if f <= -1:
                    col = AMBER[5]
                elif dx == 0 and dy == 0:
                    col = AMBER[4]
                elif f <= 1:
                    col = AMBER[3]
                else:
                    col = AMBER[2]
            elif (cx, cy) in ((18, 14), (12, 20)):
                if f <= -1:
                    col = AMBER[4]
                elif dx == 0 and dy == 0:
                    col = AMBER[4]
                elif f <= 1:
                    col = AMBER[3]
                else:
                    col = AMBER[2]
            elif (cx, cy) in ((18, 20), (15, 23)):
                if f <= -1:
                    col = AMBER[4] if cx == 15 else AMBER[3]
                elif dx == 0 and dy == 0:
                    col = AMBER[3]
                elif f <= 1:
                    col = AMBER[2]
                else:
                    col = AMBER[1]
            else:
                # Shaded right-side wrap diamonds
                if f <= -1:
                    col = AMBER[3]
                elif f <= 1:
                    col = AMBER[2]
                else:
                    col = AMBER[1]

            # Contact shadow directly beneath overhanging copper leaves
            if y <= 12 and col in (AMBER[4], AMBER[5]):
                col = AMBER[3]
            c.px(x, y, col)

    # 4. Crown of folded copper leaves (3/4 top-down rosette of 8 creased leaves)
    # Leaf 1: Back-left upright folded leaf
    for x, y in [(10, 2), (11, 2), (9, 3), (12, 3), (9, 4), (13, 4), (9, 5), (14, 5), (10, 6)]:
        c.px(x, y, COPPER[0])
    c.px(10, 3, COPPER[7])
    c.px(10, 4, COPPER[6])
    c.px(10, 5, COPPER[6])
    c.px(11, 5, COPPER[5])
    c.px(11, 3, COPPER[4])
    c.px(11, 4, COPPER[4])
    c.px(12, 4, COPPER[4])
    c.px(12, 5, COPPER[3])
    c.px(13, 5, COPPER[3])
    c.hline(11, 13, 6, COPPER[2])

    # Leaf 2: Back-right upright folded leaf
    for x, y in [(19, 2), (20, 2), (18, 3), (21, 3), (17, 4), (21, 4), (16, 5), (21, 5), (20, 6)]:
        c.px(x, y, COPPER[0])
    c.px(19, 3, COPPER[6])
    c.px(18, 4, COPPER[5])
    c.px(19, 4, COPPER[5])
    c.px(17, 5, COPPER[4])
    c.px(18, 5, COPPER[4])
    c.px(20, 3, COPPER[3])
    c.px(20, 4, COPPER[3])
    c.px(19, 5, COPPER[2])
    c.px(20, 5, COPPER[2])
    c.hline(17, 19, 6, COPPER[2])

    # Leaf 3: Back-center tall folded leaf
    c.px(15, 1, COPPER[0])
    c.px(14, 2, COPPER[0])
    c.px(16, 2, COPPER[0])
    c.vline(13, 3, 6, COPPER[0])
    c.vline(17, 3, 6, COPPER[0])
    c.px(15, 2, COPPER[7])
    c.px(14, 3, COPPER[7])
    c.px(15, 3, COPPER[6])
    c.px(14, 4, COPPER[6])
    c.px(15, 4, COPPER[6])
    c.px(14, 5, COPPER[5])
    c.px(15, 5, COPPER[5])
    c.px(14, 6, COPPER[4])
    c.px(16, 3, COPPER[4])
    c.px(16, 4, COPPER[3])
    c.px(16, 5, COPPER[3])
    c.px(15, 6, COPPER[2])
    c.px(16, 6, COPPER[2])

    # Leaf 4: Mid-left splayed folded leaf
    c.hline(7, 11, 5, COPPER[0])
    c.px(6, 6, COPPER[0])
    c.px(7, 7, COPPER[0])
    c.hline(8, 11, 8, COPPER[0])
    c.hline(7, 9, 6, COPPER[7])
    c.hline(10, 12, 6, COPPER[6])
    c.hline(8, 10, 7, COPPER[4])
    c.hline(11, 12, 7, COPPER[3])

    # Leaf 5: Mid-right splayed folded leaf
    c.hline(19, 23, 5, COPPER[0])
    c.px(24, 6, COPPER[0])
    c.px(23, 7, COPPER[0])
    c.hline(19, 22, 8, COPPER[0])
    c.hline(18, 20, 6, COPPER[5])
    c.hline(21, 23, 6, COPPER[4])
    c.hline(18, 20, 7, COPPER[3])
    c.hline(21, 22, 7, COPPER[2])

    # Center rosette hub (visible top-plane depth)
    c.hline(12, 18, 6, COPPER[2])
    c.px(13, 6, COPPER[5])
    c.px(17, 6, COPPER[3])
    c.hline(12, 18, 7, COPPER[1])
    c.px(14, 7, COPPER[5])
    c.px(16, 7, COPPER[4])

    # Leaf 6: Front-left overhanging folded leaf
    for x, y in [(10, 7), (9, 8), (8, 9), (8, 10), (9, 11), (10, 11), (11, 10), (12, 10), (13, 9)]:
        c.px(x, y, COPPER[0])
    c.px(11, 7, COPPER[6])
    c.px(10, 8, COPPER[7])
    c.px(11, 8, COPPER[7])
    c.px(9, 9, COPPER[7])
    c.px(10, 9, COPPER[6])
    c.px(9, 10, COPPER[6])
    c.px(12, 8, COPPER[5])
    c.px(13, 8, COPPER[4])
    c.px(11, 9, COPPER[4])
    c.px(12, 9, COPPER[4])
    c.px(10, 10, COPPER[4])

    # Leaf 7: Front-right overhanging folded leaf
    for x, y in [(20, 7), (21, 8), (22, 9), (22, 10), (21, 11), (20, 11), (19, 10), (18, 10), (17, 9)]:
        c.px(x, y, COPPER[0])
    c.px(17, 8, COPPER[5])
    c.px(18, 8, COPPER[5])
    c.px(18, 9, COPPER[5])
    c.px(19, 9, COPPER[4])
    c.px(20, 10, COPPER[4])
    c.px(19, 7, COPPER[4])
    c.px(19, 8, COPPER[3])
    c.px(20, 8, COPPER[3])
    c.px(20, 9, COPPER[2])
    c.px(21, 9, COPPER[2])
    c.px(21, 10, COPPER[2])

    # Leaf 8: Front-center V-folded leaf overhanging center diamond
    for x, y in [
        (13, 7), (17, 7),
        (12, 8), (18, 8),
        (12, 9), (18, 9),
        (13, 10), (17, 10),
        (14, 11), (16, 11),
        (15, 12),
    ]:
        c.px(x, y, COPPER[0])
    c.hline(14, 16, 7, COPPER[1])
    c.px(13, 8, COPPER[6])
    c.px(14, 8, COPPER[6])
    c.px(15, 8, COPPER[7])
    c.px(13, 9, COPPER[6])
    c.px(14, 9, COPPER[7])
    c.px(15, 9, COPPER[7])
    c.px(14, 10, COPPER[6])
    c.px(15, 10, COPPER[6])
    c.px(15, 11, COPPER[6])
    c.px(16, 8, COPPER[4])
    c.px(17, 8, COPPER[4])
    c.px(16, 9, COPPER[4])
    c.px(17, 9, COPPER[3])
    c.px(16, 10, COPPER[3])

    return c.img


def draw_split_hull_bookends():
    c = PixelCanvas(48, 32)
    INK = PAL["ink"]
    PAVE = PAL["pavement"]
    BLUE = PAL["blue"]
    RED = PAL["red"]
    CREAM = PAL["cream"]
    FLOOR = PAL["floorwood"]
    MID = PAL["midori"]
    STR = PAL["straw"]
    BRASS = PAL["yellow"]
    GLASS = PAL["glass"]

    # 1. Opaque soft contact shadow along the floor
    c.hline(6, 8, 28, PAVE[0])
    c.px(43, 28, PAVE[0])
    c.hline(5, 44, 29, PAVE[0])
    c.hline(8, 42, 29, INK[0])
    c.hline(9, 41, 30, PAVE[0])

    # 2. Left Bookend: Blue Wooden Bow (x=2..16, y=12..28)
    bow_top = {
        2: 15, 3: 14, 4: 14, 5: 13, 6: 13, 7: 13,
        8: 12, 9: 12, 10: 12, 11: 12, 12: 12, 13: 12, 14: 12, 15: 12, 16: 12,
    }
    bow_gun = {
        2: 15, 3: 16, 4: 16, 5: 17, 6: 17, 7: 17,
        8: 18, 9: 18, 10: 18, 11: 18, 12: 18, 13: 18, 14: 18, 15: 18, 16: 18,
    }
    bow_bot = {
        2: 16, 3: 17, 4: 19, 5: 21, 6: 23, 7: 25,
        8: 27, 9: 28, 10: 28, 11: 28, 12: 28, 13: 28, 14: 28, 15: 28, 16: 28,
    }

    for x in range(2, 17):
        yt = bow_top[x]
        yg = bow_gun[x]
        yb = bow_bot[x]

        if x == 2:
            c.vline(2, yt, yb, BLUE[0])
            continue
        if x == 16:
            c.vline(16, yt, yb, BLUE[0])
            continue

        # 3/4 Top wooden deck of blue bow
        c.px(x, yt, BLUE[0])
        if yt + 1 < yg:
            c.px(x, yt + 1, BLUE[5] if x <= 12 else BLUE[4])
        for y in range(yt + 2, yg):
            if y == 15 and x >= 8:
                c.px(x, y, BLUE[2])  # deck plank seam
            else:
                c.px(x, y, BLUE[4] if x <= 9 else BLUE[3])
        c.px(x, yg, BLUE[5] if x <= 11 else BLUE[4])

        # Front hull face & curved stem outline
        prev_bot = bow_bot[x - 1]
        for y in range(yg + 1, yb):
            if y > prev_bot:
                c.px(x, y, BLUE[0])
            elif y == yg + 1:
                c.px(x, y, BLUE[4] if x <= 10 else BLUE[3])
            elif y in (21, 24):
                c.px(x, y, BLUE[1])  # horizontal hull plank seams (align with stern!)
            elif y == 27 and x >= 9:
                c.px(x, y, BLUE[3] if x <= 12 else BLUE[2])  # bookend foot molding
            elif y <= 20:
                c.px(x, y, BLUE[4] if x <= 8 else BLUE[3])
            elif y <= 23:
                c.px(x, y, BLUE[3] if x <= 12 else BLUE[2])
            else:
                c.px(x, y, BLUE[2] if x <= 11 else BLUE[1])
        c.px(x, yb, BLUE[0])

    # Carved hawsehole detail near bow tip
    c.px(7, 19, BLUE[1])
    c.px(7, 20, BLUE[4])

    # 3. Three Cream-Topped Books Upright Between Them (x=17..32)
    # Book 1 (x=17..21, y=10..28): Warm brown leather + 3/4 cream page top
    c.px(17, 10, FLOOR[0])
    c.hline(18, 20, 10, CREAM[0])
    c.px(21, 10, FLOOR[0])
    c.px(17, 11, FLOOR[0])
    c.vline(17, 12, 14, FLOOR[3])
    c.vline(21, 11, 14, FLOOR[1])
    for y, row_cols in [
        (11, (CREAM[6], CREAM[6], CREAM[5])),
        (12, (CREAM[6], CREAM[5], CREAM[4])),
        (13, (CREAM[5], CREAM[5], CREAM[3])),
        (14, (CREAM[6], CREAM[5], CREAM[4])),
    ]:
        for dx, col in enumerate(row_cols):
            c.px(18 + dx, y, col)
    c.px(17, 15, FLOOR[0])
    c.px(18, 15, FLOOR[5])
    c.px(19, 15, FLOOR[5])
    c.px(20, 15, FLOOR[4])
    c.px(21, 15, FLOOR[0])
    for y in range(16, 28):
        c.px(17, y, FLOOR[1])
        c.px(21, y, FLOOR[0])
        if y in (18, 24):
            c.px(18, y, BRASS[4])
            c.px(19, y, BRASS[3])
            c.px(20, y, BRASS[2])
        elif y in (19, 25):
            c.hline(18, 20, y, FLOOR[1])
        else:
            c.px(18, y, FLOOR[4])
            c.px(19, y, FLOOR[3])
            c.px(20, y, FLOOR[2])
    c.hline(17, 21, 28, FLOOR[0])

    # Book 2 (x=22..27, y=8..28): Sea-green cloth + wider/taller 3/4 cream page top
    c.px(22, 8, MID[0])
    c.hline(23, 26, 8, CREAM[0])
    c.px(27, 8, MID[0])
    c.px(22, 9, MID[0])
    c.px(27, 9, MID[0])
    c.vline(22, 10, 13, MID[4])
    c.vline(27, 10, 13, MID[1])
    for y, row_cols in [
        (9, (CREAM[6], CREAM[6], CREAM[5], CREAM[4])),
        (10, (CREAM[6], CREAM[5], CREAM[5], CREAM[4])),
        (11, (CREAM[5], CREAM[4], CREAM[5], CREAM[3])),
        (12, (CREAM[6], CREAM[5], CREAM[4], CREAM[4])),
        (13, (CREAM[6], CREAM[6], CREAM[5], CREAM[4])),
    ]:
        for dx, col in enumerate(row_cols):
            c.px(23 + dx, y, col)
    c.px(22, 14, MID[0])
    c.px(23, 14, MID[6])
    c.px(24, 14, MID[5])
    c.px(25, 14, MID[5])
    c.px(26, 14, MID[4])
    c.px(27, 14, MID[0])
    for y in range(15, 28):
        c.px(22, y, MID[1])
        c.px(27, y, MID[0])
        if y in (22, 25):
            c.px(23, y, MID[5])
            c.px(24, y, MID[5])
            c.px(25, y, MID[4])
            c.px(26, y, MID[3])
        elif y in (23, 26):
            c.hline(23, 26, y, MID[1])
        else:
            c.px(23, y, MID[5])
            c.px(24, y, MID[4])
            c.px(25, y, MID[3])
            c.px(26, y, MID[2])
    # Small cream spine label patch on Book 2
    c.px(24, 17, CREAM[5])
    c.px(25, 17, CREAM[4])
    c.px(24, 18, CREAM[4])
    c.px(25, 18, CREAM[3])
    c.hline(22, 27, 28, MID[0])

    # Book 3 (x=28..32, y=10..28): Olive-ochre buckram + 3/4 cream page top
    c.px(28, 10, STR[0])
    c.hline(29, 31, 10, CREAM[0])
    c.px(32, 10, STR[0])
    c.vline(28, 11, 14, STR[3])
    c.vline(32, 11, 14, STR[1])
    for y, row_cols in [
        (11, (CREAM[6], CREAM[5], CREAM[4])),
        (12, (CREAM[5], CREAM[5], CREAM[4])),
        (13, (CREAM[5], CREAM[4], CREAM[3])),
        (14, (CREAM[6], CREAM[5], CREAM[4])),
    ]:
        for dx, col in enumerate(row_cols):
            c.px(29 + dx, y, col)
    c.px(28, 15, STR[0])
    c.px(29, 15, STR[4])
    c.px(30, 15, STR[4])
    c.px(31, 15, STR[3])
    c.px(32, 15, STR[0])
    for y in range(16, 28):
        c.px(28, y, STR[1])
        c.px(32, y, STR[0])
        if y in (19, 23):
            c.px(29, y, STR[1])
            c.px(30, y, STR[1])
            c.px(31, y, STR[0])
        elif y in (20, 24):
            c.px(29, y, STR[4])
            c.px(30, y, STR[4])
            c.px(31, y, STR[3])
        else:
            c.px(29, y, STR[4])
            c.px(30, y, STR[3])
            c.px(31, y, STR[2])
    c.hline(28, 32, 28, STR[0])

    # 4. Right Bookend: High Red Stern (x=33..46, y=3..28)
    # Lower quarterdeck step adjacent to Book 3 (x=33..36, y=8..14)
    c.hline(33, 35, 8, RED[0])
    c.vline(33, 9, 28, RED[0])
    c.hline(34, 35, 9, RED[5])
    c.hline(34, 35, 10, RED[4])
    c.hline(34, 35, 11, RED[4])
    c.hline(34, 35, 12, RED[2])  # deck plank seam
    c.hline(34, 35, 13, RED[3])
    c.hline(34, 36, 14, RED[5])

    # High poop deck & taffrail (x=36..46, y=3..10)
    c.hline(38, 44, 3, RED[0])
    c.px(37, 4, RED[0])
    c.hline(38, 42, 4, RED[5])
    c.hline(43, 44, 4, RED[4])
    c.px(45, 4, RED[0])

    c.vline(36, 5, 8, RED[0])
    c.vline(36, 9, 13, RED[1])  # interior step riser crease

    c.px(37, 5, RED[5])
    c.hline(38, 42, 5, RED[4])
    c.hline(43, 44, 5, RED[3])
    c.px(45, 5, RED[0])

    c.px(37, 6, RED[5])
    c.hline(38, 41, 6, RED[4])
    c.hline(42, 44, 6, RED[3])
    c.px(45, 6, RED[2])
    c.px(46, 6, RED[0])

    c.px(37, 7, RED[4])
    c.hline(38, 44, 7, RED[2])  # poop deck plank seam
    c.px(45, 7, RED[2])
    c.px(46, 7, RED[0])

    c.px(37, 8, RED[5])
    c.hline(38, 42, 8, RED[4])
    c.hline(43, 44, 8, RED[3])
    c.px(45, 8, RED[2])
    c.px(46, 8, RED[0])

    c.px(37, 9, RED[4])
    c.hline(38, 41, 9, RED[3])
    c.hline(42, 44, 9, RED[2])
    c.px(45, 9, RED[2])
    c.px(46, 9, RED[0])

    # Front gunwale ridge of high poop deck
    c.hline(37, 42, 10, RED[5])
    c.hline(43, 44, 10, RED[4])
    c.px(45, 10, RED[3])
    c.px(46, 10, RED[0])

    # Front red hull & sloped right transom (y=11..28)
    stern_xmax = {
        11: 46, 12: 46, 13: 46, 14: 46, 15: 46,
        16: 45, 17: 45, 18: 45, 19: 45,
        20: 44, 21: 44, 22: 44,
        23: 43, 24: 43, 25: 43,
        26: 42, 27: 42, 28: 42,
    }

    for y in range(11, 28):
        xm = stern_xmax[y]
        x_start = 37 if y <= 14 else 34
        c.px(xm, y, RED[0])
        # Shaded right stern transom bevel
        c.px(xm - 1, y, RED[1])
        c.px(xm - 2, y, RED[1] if y >= 18 else RED[2])

        for x in range(x_start, xm - 2):
            if y == 11:
                c.px(x, y, RED[4] if x <= 40 else RED[3])
            elif y == 17:
                c.px(x, y, RED[1])
            elif y == 18:
                # Hull wale ridge aligned with bow's y=18 gunwale
                c.px(x, y, RED[5] if x <= 39 else RED[4])
            elif y in (21, 24):
                # Plank seams aligned directly with blue bow's y=21 & y=24 seams
                c.px(x, y, RED[1])
            elif y == 27:
                c.px(x, y, RED[3] if x <= 37 else RED[2])
            elif y <= 16:
                c.px(x, y, RED[4] if (x <= 38 and y <= 13) else RED[3])
            elif y <= 20:
                c.px(x, y, RED[4] if x <= 37 else RED[3])
            elif y <= 23:
                c.px(x, y, RED[3] if x <= 38 else RED[2])
            else:
                c.px(x, y, RED[2] if x <= 37 else RED[1])

    c.hline(33, 42, 28, RED[0])

    # Miniature stern cabin window on upper red stern hull
    c.px(39, 13, GLASS[5])
    c.px(40, 13, GLASS[3])
    c.px(41, 13, RED[1])
    c.px(39, 14, GLASS[3])
    c.px(40, 14, GLASS[2])
    c.px(41, 14, RED[1])
    c.hline(39, 41, 15, RED[5])

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-tricorn-letter-rack", (32, 32), draw_tricorn_letter_rack()),
        ("fa-pineapple-deck-lamp", (32, 32), draw_pineapple_deck_lamp()),
        ("fa-split-hull-bookends", (48, 32), draw_split_hull_bookends()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()