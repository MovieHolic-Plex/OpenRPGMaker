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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE.values()
    for c in cols
}


class PixelCanvas:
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


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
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
                        f"{sprite_id}: unauthorized RGB {(r, g, b)} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def draw_horn_helmet_umbrella_bin():
    c = PixelCanvas(32, 48)
    ink = RAMPS["ink"]
    wood = RAMPS["wood"]
    cedar = RAMPS["cedar"]
    steel = RAMPS["steel"]
    kuro = RAMPS["kuro"]
    cream = RAMPS["cream"]
    yellow = RAMPS["yellow"]
    orange = RAMPS["orange"]

    # 1. Soft opaque contact shadow under the square oak foot
    c.hline(9, 24, 46, ink[0])
    c.hline(6, 25, 45, ink[0])
    c.px(26, 45, ink[1])
    c.hline(6, 24, 44, ink[0])
    c.hline(25, 26, 44, ink[1])
    c.px(25, 43, ink[1])

    # 2. Square oak foot / cradle base (3/4 top-down: visible top plane y=33..37, front face y=38..45)
    # Top plane of square oak foot
    c.hline(9, 22, 33, wood[0])
    c.px(8, 34, wood[0])
    c.hline(9, 16, 34, wood[6])
    c.hline(17, 22, 34, wood[5])
    c.px(23, 34, wood[0])

    for y in (35, 36):
        c.px(7, y, wood[0])
        c.hline(8, 10, y, wood[6] if y == 35 else wood[5])
        c.hline(11, 20, y, wood[1])  # Recessed socket for the helmet dome
        c.hline(21, 23, y, wood[4])
        c.px(24, y, wood[0])

    # Beveled front top edge of the square oak foot
    c.px(7, 37, wood[0])
    c.hline(8, 14, 37, wood[6])
    c.hline(15, 20, 37, wood[5])
    c.hline(21, 23, 37, wood[4])
    c.px(24, 37, wood[0])

    # Front vertical face of square oak foot (y=38..43)
    c.rect(8, 38, 23, 43, wood[3])
    c.vline(7, 38, 44, wood[0])
    c.vline(24, 38, 44, wood[0])
    # Top crease below front bevel
    c.hline(8, 14, 38, wood[3])
    c.hline(15, 23, 38, wood[2])
    # Left & right vertical corner posts
    c.vline(8, 38, 43, wood[5])
    c.vline(9, 39, 43, wood[4])
    c.vline(22, 38, 43, wood[2])
    c.vline(23, 38, 43, wood[1])
    # Recessed front oak plank & grain
    c.hline(10, 21, 39, wood[1])
    c.hline(10, 15, 40, wood[4])
    c.hline(16, 21, 40, wood[3])
    c.hline(10, 13, 41, wood[3])
    c.hline(14, 18, 41, wood[4])
    c.hline(19, 21, 41, wood[2])
    c.hline(10, 16, 42, wood[3])
    c.hline(17, 21, 42, wood[2])
    c.hline(8, 15, 43, wood[3])
    c.hline(16, 23, 43, wood[1])
    # Copper corner studs on oak stand
    c.px(8, 39, orange[4])
    c.px(23, 39, orange[2])

    # Corner oak feet (y=44..45) with arched center cutout
    c.hline(8, 9, 44, wood[4])
    c.px(10, 44, wood[2])
    c.px(11, 44, wood[0])
    c.hline(12, 19, 44, wood[0])
    c.px(20, 44, wood[0])
    c.hline(21, 22, 44, wood[2])
    c.px(23, 44, wood[1])
    c.hline(7, 11, 45, wood[0])
    c.hline(20, 24, 45, wood[0])

    # 3. Upturned iron helmet bowl resting inside the oak foot (y=20..38)
    bowl_spans = {
        23: (7, 24),
        24: (7, 24),
        25: (7, 24),
        26: (7, 24),
        27: (7, 24),
        28: (7, 24),
        29: (7, 24),
        30: (7, 24),
        31: (8, 23),
        32: (8, 23),
        33: (9, 22),
        34: (9, 22),
        35: (10, 21),
        36: (11, 20),
        37: (12, 19),
    }
    for y, (xl, xr) in bowl_spans.items():
        c.px(xl, y, steel[0])
        c.px(xr, y, steel[0])
        for x in range(xl + 1, xr):
            # Directional top-left metallic shading across rounded dome
            t = (x - xl) / max(1, (xr - xl))
            dy = (y - 26) / 11.0
            if t < 0.25 and dy < 0.65:
                col = steel[5]
            elif t < 0.48 and dy < 0.8:
                col = steel[4]
            elif t < 0.72 and dy < 0.85:
                col = steel[3]
            elif t < 0.88:
                col = steel[2]
            else:
                col = steel[1]
            c.px(x, y, col)

    c.hline(13, 18, 38, steel[0])
    # Specular iron sheen on upper-left bowl
    c.rect(9, 28, 10, 30, steel[6])
    c.px(11, 29, steel[5])

    # Central vertical riveted dwarven ridge on upturned skull-cap
    for y in range(28, 37):
        c.px(15, y, steel[5] if y < 34 else steel[4])
        c.px(16, y, steel[2] if y < 34 else steel[1])
    c.px(15, 30, steel[6])
    c.px(15, 34, steel[6])

    # Open 3/4 elliptical mouth & dark interior cavity of upturned helmet (y=20..26)
    c.hline(11, 20, 20, steel[0])
    c.hline(9, 10, 21, steel[0])
    c.hline(11, 16, 21, steel[4])
    c.hline(17, 20, 21, steel[3])
    c.hline(21, 22, 21, steel[0])

    c.px(8, 22, steel[0])
    c.hline(9, 10, 22, steel[5])
    c.hline(11, 20, 22, kuro[0])
    c.hline(21, 22, 22, steel[3])
    c.px(23, 22, steel[0])

    for y in (23, 24, 25):
        c.px(7, y, steel[0])
        c.px(8, y, steel[5] if y < 25 else steel[6])
        c.hline(9, 19, y, kuro[0])
        c.hline(20, 21, y, kuro[1] if y == 24 else kuro[0])
        c.px(22, y, steel[2])
        c.px(23, y, steel[3])
        c.px(24, y, steel[0])

    # 4. Two folded ochre umbrellas tucked deep into the open helmet mouth
    # Left Umbrella Canopy (taller, y=12..25, x=9..16)
    c.px(10, 12, yellow[0])
    c.px(11, 12, yellow[5])
    c.px(12, 12, yellow[3])
    c.px(13, 12, yellow[0])

    for y in (13, 14):
        c.px(9, y, yellow[0])
        c.px(10, y, yellow[5])
        c.px(11, y, yellow[4])
        c.px(12, y, yellow[2])
        c.px(13, y, yellow[3])
        c.px(14, y, yellow[0])

    for y in (15, 16, 17):
        c.px(9, y, yellow[0])
        c.px(10, y, yellow[4])
        c.px(11, y, yellow[3])
        c.px(12, y, yellow[1])
        c.px(13, y, yellow[4])
        c.px(14, y, yellow[2])
        c.px(15, y, yellow[0])

    # Tie strap on left umbrella (y=18)
    c.px(9, 18, yellow[0])
    c.hline(10, 11, 18, orange[2])
    c.px(12, 18, yellow[5])
    c.hline(13, 14, 18, orange[1])
    c.px(15, 18, yellow[0])

    for y in range(19, 26):
        c.px(9, y, yellow[0])
        c.px(10, y, yellow[4])
        c.px(11, y, yellow[3])
        c.px(12, y, yellow[1])
        c.px(13, y, yellow[3])
        c.px(14, y, yellow[2])
        c.px(15, y, yellow[1])
        c.px(16, y, yellow[0])

    # Left Umbrella Wooden Shaft & Curved J-Grip rising well above horns (y=2..11)
    c.px(10, 11, orange[0])
    c.px(11, 11, orange[5])
    c.px(12, 11, orange[3])
    c.px(13, 11, orange[0])
    for y in range(7, 11):
        c.px(10, y, wood[0])
        c.px(11, y, wood[5] if y < 9 else wood[4])
        c.px(12, y, wood[0])
    # Curved J-hook arching left (x=5..12, y=2..7)
    c.hline(7, 10, 2, wood[0])
    c.px(6, 3, wood[0])
    c.hline(7, 9, 3, cedar[5])
    c.px(10, 3, wood[5])
    c.px(11, 3, wood[0])

    c.px(5, 4, wood[0])
    c.px(6, 4, cedar[5])
    c.px(7, 4, wood[3])
    c.hline(8, 9, 4, wood[0])
    c.px(10, 4, wood[5])
    c.px(11, 4, wood[3])
    c.px(12, 4, wood[0])

    c.px(5, 5, wood[0])
    c.px(6, 5, wood[5])
    c.px(7, 5, wood[0])
    c.px(10, 5, wood[0])
    c.px(11, 5, wood[5])
    c.px(12, 5, wood[0])

    c.px(5, 6, wood[0])
    c.px(6, 6, orange[4])
    c.px(7, 6, wood[0])
    c.px(10, 6, wood[0])
    c.px(11, 6, wood[5])
    c.px(12, 6, wood[0])
    c.px(6, 7, wood[0])

    # Right Umbrella Canopy (y=14..25, x=16..22)
    c.px(18, 14, yellow[0])
    c.px(19, 14, yellow[4])
    c.px(20, 14, yellow[3])
    c.px(21, 14, yellow[0])

    for y in (15, 16):
        c.px(17, y, yellow[0])
        c.px(18, y, yellow[4])
        c.px(19, y, yellow[2])
        c.px(20, y, yellow[3])
        c.px(21, y, yellow[1])
        c.px(22, y, yellow[0])

    for y in (17, 18, 19):
        c.px(16, y, yellow[0])
        c.px(17, y, yellow[4])
        c.px(18, y, yellow[3])
        c.px(19, y, yellow[1])
        c.px(20, y, yellow[3])
        c.px(21, y, yellow[1])
        c.px(22, y, yellow[0])

    # Tie strap on right umbrella (y=20)
    c.px(16, 20, yellow[0])
    c.hline(17, 18, 20, orange[2])
    c.px(19, 20, yellow[5])
    c.hline(20, 21, 20, orange[1])
    c.px(22, 20, yellow[0])

    for y in range(21, 26):
        c.px(16, y, yellow[0])
        c.px(17, y, yellow[3])
        c.px(18, y, yellow[2])
        c.px(19, y, yellow[1])
        c.px(20, y, yellow[2])
        c.px(21, y, yellow[1])
        c.px(22, y, yellow[0])

    # Right Umbrella Wooden Shaft & Curved J-Grip rising above right horn (y=4..13)
    c.px(18, 13, orange[0])
    c.px(19, 13, orange[5])
    c.px(20, 13, orange[3])
    c.px(21, 13, orange[0])
    for y in range(9, 13):
        c.px(18, y, wood[0])
        c.px(19, y, wood[4])
        c.px(20, y, wood[0])
    # Curved J-hook arching right (x=18..25, y=4..9)
    c.hline(20, 23, 4, wood[0])
    c.px(19, 5, wood[0])
    c.hline(20, 22, 5, cedar[5])
    c.px(23, 5, wood[5])
    c.px(24, 5, wood[0])

    c.px(18, 6, wood[0])
    c.px(19, 6, cedar[5])
    c.px(20, 6, wood[4])
    c.hline(21, 22, 6, wood[0])
    c.px(23, 6, wood[5])
    c.px(24, 6, wood[3])
    c.px(25, 6, wood[0])

    c.px(18, 7, wood[0])
    c.px(19, 7, wood[5])
    c.px(20, 7, wood[0])
    c.px(23, 7, wood[0])
    c.px(24, 7, wood[4])
    c.px(25, 7, wood[0])

    c.px(18, 8, wood[0])
    c.px(19, 8, wood[5])
    c.px(20, 8, wood[0])
    c.px(23, 8, wood[0])
    c.px(24, 8, orange[4])
    c.px(25, 8, wood[0])
    c.px(24, 9, wood[0])

    # 5. Front iron brow-band rim of upturned helmet overlapping the umbrella bases (y=25..28)
    c.hline(9, 13, 25, steel[6])
    c.hline(14, 17, 25, steel[5])
    c.hline(18, 22, 25, steel[4])
    # Upturned dwarven nose-guard tab at front center
    c.hline(15, 16, 24, steel[0])
    c.px(14, 25, steel[0])
    c.px(15, 25, steel[6])
    c.px(16, 25, steel[4])
    c.px(17, 25, steel[0])

    c.px(8, 26, steel[5])
    c.hline(9, 14, 26, steel[4])
    c.px(15, 26, steel[5])
    c.px(16, 26, steel[3])
    c.hline(17, 20, 26, steel[3])
    c.hline(21, 23, 26, steel[2])
    # Rim crease and rivets
    c.hline(8, 14, 27, steel[2])
    c.hline(15, 16, 27, steel[3])
    c.hline(17, 23, 27, steel[1])
    c.px(10, 26, steel[6])
    c.px(21, 26, steel[4])

    # 6. Outward-pointing horns mounted on side collars (y=18..30, x=1..7 and x=24..30)
    # Left iron horn collar (x=6..7, y=25..30)
    for x, hi, mid, lo in ((7, steel[5], steel[4], steel[2]), (6, steel[6], steel[3], steel[1])):
        c.px(x, 25, steel[0])
        c.px(x, 26, hi)
        c.px(x, 27, mid)
        c.px(x, 28, mid)
        c.px(x, 29, lo)
        c.px(x, 30, steel[0])

    # Left ivory horn sweeping outward-left to (1, 18)
    left_horn_cols = {
        5: (24, [cream[0], cream[5], cream[3], cream[2], cream[1], cream[0]]),
        4: (23, [cream[0], cream[6], cream[4], cream[3], cream[2], cream[0]]),
        3: (21, [cream[0], cream[6], cream[4], cream[3], cream[2], cream[0], cream[0]]),
        2: (19, [cream[0], cream[6], cream[4], cream[3], cream[1], cream[0]]),
        1: (18, [cream[0], cream[5], cream[3], cream[0]]),
    }
    for x, (y0, shades) in left_horn_cols.items():
        for i, col in enumerate(shades):
            c.px(x, y0 + i, col)

    # Right iron horn collar (x=24..25, y=25..30)
    for x, hi, mid, lo in ((24, steel[4], steel[3], steel[1]), (25, steel[4], steel[2], steel[1])):
        c.px(x, 25, steel[0])
        c.px(x, 26, hi)
        c.px(x, 27, mid)
        c.px(x, 28, mid)
        c.px(x, 29, lo)
        c.px(x, 30, steel[0])

    # Right ivory horn sweeping outward-right to (30, 18)
    right_horn_cols = {
        26: (24, [cream[0], cream[4], cream[3], cream[2], cream[1], cream[0]]),
        27: (23, [cream[0], cream[5], cream[3], cream[2], cream[1], cream[0]]),
        28: (21, [cream[0], cream[5], cream[3], cream[2], cream[1], cream[0], cream[0]]),
        29: (19, [cream[0], cream[5], cream[3], cream[2], cream[1], cream[0]]),
        30: (18, [cream[0], cream[4], cream[2], cream[0]]),
    }
    for x, (y0, shades) in right_horn_cols.items():
        for i, col in enumerate(shades):
            c.px(x, y0 + i, col)

    return c.img


def draw_copper_kettle_planter():
    c = PixelCanvas(32, 32)
    ink = RAMPS["ink"]
    orange = RAMPS["orange"]
    kuro = RAMPS["kuro"]
    cream = RAMPS["cream"]
    soil = RAMPS["soil"]
    moss = RAMPS["moss"]

    # 1. Soft opaque contact shadow under kettle belly
    c.hline(10, 21, 30, ink[0])
    c.hline(7, 23, 29, ink[0])
    c.px(24, 29, ink[1])
    c.hline(6, 24, 28, ink[0])
    c.px(25, 28, ink[1])

    # 2. Short copper spout pointing sideways right (x=23..30, y=15..23)
    c.hline(27, 29, 15, orange[0])
    c.px(26, 16, orange[0])
    c.px(27, 16, orange[5])
    c.hline(28, 29, 16, orange[0])  # 3/4 open spout hole
    c.px(30, 16, orange[0])

    c.px(25, 17, orange[0])
    c.px(26, 17, orange[4])
    c.px(27, 17, orange[3])
    c.hline(28, 29, 17, orange[2])
    c.px(30, 17, orange[0])

    c.hline(23, 24, 18, orange[0])
    c.hline(25, 26, 18, orange[4])
    c.hline(27, 28, 18, orange[2])
    c.px(29, 18, orange[0])

    c.hline(23, 25, 19, orange[3])
    c.hline(26, 27, 19, orange[2])
    c.px(28, 19, orange[1])
    c.px(29, 19, orange[0])

    c.hline(23, 24, 20, orange[3])
    c.hline(25, 26, 20, orange[2])
    c.px(27, 20, orange[1])
    c.px(28, 20, orange[0])

    c.hline(23, 24, 21, orange[2])
    c.hline(25, 26, 21, orange[1])
    c.px(27, 21, orange[0])

    c.hline(23, 25, 22, orange[1])
    c.px(26, 22, orange[0])
    c.hline(23, 24, 23, orange[0])

    # 3. Squat open copper kettle body (x=5..24, y=13..28)
    belly_spans = {
        17: (6, 23),
        18: (6, 23),
        19: (5, 24),
        20: (5, 24),
        21: (5, 24),
        22: (5, 24),
        23: (5, 24),
        24: (5, 24),
        25: (6, 23),
        26: (7, 22),
        27: (8, 21),
    }
    for y, (xl, xr) in belly_spans.items():
        c.px(xl, y, orange[0])
        if not (18 <= y <= 22 and xr == 24):
            c.px(xr, y, orange[0])
        else:
            c.px(xr, y, orange[1])  # Spout join contour
        for x in range(xl + 1, xr):
            t = (x - xl) / max(1, (xr - xl))
            if y >= 26:
                col = orange[2] if t < 0.4 else orange[1]
            elif t < 0.28:
                col = orange[4]
            elif t < 0.56:
                col = orange[3]
            elif t < 0.80:
                col = orange[2]
            else:
                col = orange[1]
            c.px(x, y, col)

    c.hline(10, 19, 28, orange[0])
    # Bright hammered copper specular cluster on upper-left belly
    c.rect(7, 20, 10, 22, orange[5])
    c.px(11, 21, orange[4])
    c.px(7, 23, orange[4])
    # Dwarven decorative belly seam & copper rivets at y=23
    c.hline(7, 22, 23, orange[1])
    for rx in (8, 12, 16, 20):
        c.px(rx, 23, orange[4] if rx < 16 else orange[3])
    # Subtle warm bounce light on lower-right curve
    c.hline(19, 21, 25, orange[2])

    # Open 3/4 top rim & dark potting soil bed (y=13..19, x=7..22)
    c.hline(10, 19, 13, orange[0])
    c.hline(8, 9, 14, orange[0])
    c.hline(10, 15, 14, orange[4])
    c.hline(16, 19, 14, orange[3])
    c.hline(20, 21, 14, orange[0])

    for y in (15, 16, 17, 18):
        c.px(7, y, orange[0])
        c.px(8, y, orange[5] if y >= 17 else orange[4])
        c.hline(9, 20, y, soil[1] if y < 17 else soil[2])
        c.px(21, y, orange[3] if y < 18 else orange[2])
        c.px(22, y, orange[0])

    # Soil texture & small moss tufts at kettle rim corners
    c.hline(10, 19, 15, soil[0])
    c.px(14, 17, soil[3])
    c.px(15, 18, soil[0])
    c.px(9, 17, moss[3])
    c.px(10, 18, moss[4])
    c.px(9, 18, moss[2])
    c.px(20, 17, moss[2])
    c.px(19, 18, moss[3])

    # 4. Two broad cream mushroom caps rising from the open kettle soil
    # Mushroom 1 (Back-left, broad cushion cap x=7..16, y=6..13, stem x=10..13, y=13..17)
    for y in range(13, 18):
        c.px(10, y, cream[0])
        c.px(11, y, cream[4])
        c.px(12, y, cream[2])
        c.px(13, y, cream[0])

    c.hline(10, 13, 6, cream[0])
    c.hline(8, 9, 7, cream[0])
    c.hline(10, 12, 7, cream[6])
    c.px(13, 7, cream[5])
    c.hline(14, 15, 7, cream[0])

    c.px(7, 8, cream[0])
    c.hline(8, 11, 8, cream[6])
    c.hline(12, 14, 8, cream[4])
    c.px(15, 8, cream[3])
    c.px(16, 8, cream[0])

    for y in (9, 10):
        c.px(7, y, cream[0])
        c.hline(8, 10, y, cream[5])
        c.hline(11, 13, y, cream[4])
        c.hline(14, 15, y, cream[3])
        c.px(16, y, cream[0])
    c.px(10, 9, cream[3])
    c.px(13, 10, cream[5])

    c.px(7, 11, cream[0])
    c.hline(8, 10, 11, cream[4])
    c.hline(11, 13, 11, cream[3])
    c.hline(14, 15, 11, cream[2])
    c.px(16, 11, cream[0])

    c.px(8, 12, cream[0])
    c.hline(9, 11, 12, cream[2])
    c.hline(12, 14, 12, cream[1])
    c.px(15, 12, cream[0])
    c.hline(9, 14, 13, cream[0])

    # Mushroom 2 (Front-right, broad cushion cap x=13..22, y=9..15, stem x=16..19, y=15..18)
    for y in range(15, 19):
        c.px(16, y, cream[0])
        c.px(17, y, cream[4])
        c.px(18, y, cream[2])
        c.px(19, y, cream[0])

    c.hline(16, 19, 9, cream[0])
    c.hline(14, 15, 10, cream[0])
    c.hline(16, 18, 10, cream[6])
    c.px(19, 10, cream[5])
    c.hline(20, 21, 10, cream[0])

    c.px(13, 11, cream[0])
    c.hline(14, 17, 11, cream[6])
    c.hline(18, 20, 11, cream[4])
    c.px(21, 11, cream[3])
    c.px(22, 11, cream[0])

    c.px(13, 12, cream[0])
    c.hline(14, 16, 12, cream[5])
    c.hline(17, 19, 12, cream[4])
    c.hline(20, 21, 12, cream[3])
    c.px(22, 12, cream[0])
    c.px(16, 12, cream[3])
    c.px(19, 11, cream[5])

    c.px(13, 13, cream[0])
    c.hline(14, 16, 13, cream[4])
    c.hline(17, 19, 13, cream[3])
    c.hline(20, 21, 13, cream[2])
    c.px(22, 13, cream[0])

    c.px(14, 14, cream[0])
    c.hline(15, 17, 14, cream[2])
    c.hline(18, 20, 14, cream[1])
    c.px(21, 14, cream[0])
    c.hline(15, 20, 15, cream[0])

    # Rolled front copper rim overlapping bottom of soil bed (y=19..20)
    c.hline(8, 13, 19, orange[5])
    c.hline(14, 17, 19, orange[4])
    c.hline(18, 21, 19, orange[3])
    c.hline(9, 14, 20, orange[2])
    c.hline(15, 20, 20, orange[1])

    # 5. Overarching forged black iron bail handle (y=1..18, x=4..25)
    c.hline(11, 18, 1, kuro[0])
    c.hline(9, 10, 2, kuro[0])
    c.hline(11, 15, 2, kuro[6])
    c.hline(16, 18, 2, kuro[4])
    c.hline(19, 20, 2, kuro[0])

    c.hline(7, 8, 3, kuro[0])
    c.hline(9, 10, 3, kuro[5])
    c.hline(11, 15, 3, kuro[3])
    c.hline(16, 18, 3, kuro[2])
    c.hline(19, 20, 3, kuro[4])
    c.hline(21, 22, 3, kuro[0])

    c.px(6, 4, kuro[0])
    c.hline(7, 8, 4, kuro[5])
    c.hline(9, 10, 4, kuro[2])
    c.hline(11, 18, 4, kuro[0])
    c.hline(19, 20, 4, kuro[1])
    c.hline(21, 22, 4, kuro[3])
    c.px(23, 4, kuro[0])

    c.px(5, 5, kuro[0])
    c.px(6, 5, kuro[5])
    c.px(7, 5, kuro[2])
    c.hline(8, 10, 5, kuro[0])
    c.hline(19, 21, 5, kuro[0])
    c.px(22, 5, kuro[3])
    c.px(23, 5, kuro[1])
    c.px(24, 5, kuro[0])

    # Vertical iron bail arms down to rim mounting lugs (y=6..18)
    for y in range(6, 15):
        c.px(5, y, kuro[0])
        c.px(6, y, kuro[5] if y < 11 else kuro[4])
        c.px(7, y, kuro[0])

        c.px(22, y, kuro[0])
        c.px(23, y, kuro[3] if y < 11 else kuro[2])
        c.px(24, y, kuro[0])

    # Left & right riveted iron mounting brackets on kettle sides (y=15..18)
    c.rect(4, 15, 7, 18, kuro[0])
    c.rect(5, 16, 6, 17, kuro[3])
    c.px(5, 16, kuro[6])

    c.rect(22, 15, 25, 18, kuro[0])
    c.rect(23, 16, 24, 17, kuro[2])
    c.px(23, 16, kuro[5])

    return c.img


def draw_hex_granite_block(c, x0, is_right_block=False):
    ibushi = RAMPS["ibushi"]
    concrete = RAMPS["concrete"]
    ink = RAMPS["ink"]

    # Contact shadow flat on ground under hexagonal footprint (x0..x0+13, y=12..14)
    c.hline(x0 + 3, x0 + 11, 14, ink[0])
    c.px(x0 + 12, 14, ink[1])
    c.px(x0 + 2, 13, ink[0])
    c.hline(x0 + 11, x0 + 12, 13, ink[0])
    c.px(x0 + 12, 12, ink[1])
    c.px(x0 + 13, 11, ink[1])

    # 1. Pale beveled hexagonal top face (y=1..6, 14px wide x 6px tall)
    # y=1: top-back horizontal edge
    c.hline(x0 + 3, x0 + 10, 1, ibushi[0])

    # y=2: bright upper bevel
    c.px(x0 + 2, 2, ibushi[0])
    c.hline(x0 + 3, x0 + 9, 2, concrete[6])
    c.px(x0 + 10, 2, ibushi[7])
    c.px(x0 + 11, 2, ibushi[0])

    # y=3: pale granite top table + left/right bevels
    c.px(x0 + 1, 3, ibushi[0])
    c.px(x0 + 2, 3, concrete[6])
    c.hline(x0 + 3, x0 + 8, 3, ibushi[7])
    c.hline(x0 + 9, x0 + 10, 3, ibushi[6])
    c.px(x0 + 11, 3, ibushi[5])
    c.px(x0 + 12, 3, ibushi[0])

    # y=4: widest span of hexagonal top face (14px: x0..x0+13)
    c.px(x0, 4, ibushi[0])
    c.px(x0 + 1, 4, concrete[6])
    c.hline(x0 + 2, x0 + 7, 4, ibushi[7])
    c.hline(x0 + 8, x0 + 10, 4, ibushi[6])
    c.px(x0 + 11, 4, ibushi[5])
    c.px(x0 + 12, 4, ibushi[5])
    c.px(x0 + 13, 4, ibushi[0])

    # y=5: lower half of top hexagon + upper corners of vertical side facets
    c.px(x0, 5, ibushi[0])
    c.px(x0 + 1, 5, ibushi[4] if not is_right_block else ibushi[3])
    c.px(x0 + 2, 5, concrete[6])
    c.hline(x0 + 3, x0 + 6, 5, ibushi[7])
    c.hline(x0 + 7, x0 + 9, 5, ibushi[6])
    c.px(x0 + 10, 5, ibushi[5])
    c.px(x0 + 11, 5, ibushi[5])
    c.px(x0 + 12, 5, ibushi[1])
    c.px(x0 + 13, 5, ibushi[0])

    # y=6: front pale beveled lip of the hexagonal top face
    c.px(x0, 6, ibushi[0])
    c.px(x0 + 1, 6, ibushi[4] if not is_right_block else ibushi[2])
    c.px(x0 + 2, 6, ibushi[3])
    c.hline(x0 + 3, x0 + 7, 6, concrete[6])
    c.hline(x0 + 8, x0 + 10, 6, ibushi[6])
    c.px(x0 + 11, 6, ibushi[2])
    c.px(x0 + 12, 6, ibushi[1])
    c.px(x0 + 13, 6, ibushi[0])

    # Subtle granite mineral speckles on pale top table
    c.px(x0 + 5, 3, ibushi[6])
    c.px(x0 + 8, 4, ibushi[5])
    c.px(x0 + 4, 4, concrete[6])
    c.px(x0 + 6, 5, ibushi[5])

    # 2. Dark 3-faceted vertical granite fronts (y=7..13)
    for y in range(7, 11):
        c.px(x0, y, ibushi[0])
        # Front-left angled vertical facet (x0+1..x0+2)
        left_col = ibushi[3] if y < 9 else ibushi[2]
        if is_right_block and 6 <= y <= 9:
            left_col = ibushi[2]  # Collar ambient occlusion
        c.px(x0 + 1, y, left_col)
        c.px(x0 + 2, y, ibushi[3] if y == 7 else ibushi[2])

        # Center flat dark front face (x0+3..x0+10)
        for dx in range(3, 11):
            if dx == 3:
                col = ibushi[3] if y < 10 else ibushi[2]
            elif dx < 8 and y < 11:
                col = ibushi[2]
            else:
                col = ibushi[1]
            c.px(x0 + dx, y, col)

        # Front-right dark angled vertical facet (x0+11..x0+12)
        c.px(x0 + 11, y, ibushi[1])
        c.px(x0 + 12, y, ibushi[1])
        c.px(x0 + 13, y, ibushi[0])

    # y=11: lower stepped hexagonal footprint edges
    c.px(x0 + 1, 11, ibushi[0])
    c.px(x0 + 2, 11, ibushi[2])
    c.hline(x0 + 3, x0 + 6, 11, ibushi[2])
    c.hline(x0 + 7, x0 + 10, 11, ibushi[1])
    c.px(x0 + 11, 11, ibushi[1])
    c.px(x0 + 12, 11, ibushi[0])

    # y=12: bottom row of dark center front face
    c.px(x0 + 2, 12, ibushi[0])
    c.hline(x0 + 3, x0 + 5, 12, ibushi[2])
    c.hline(x0 + 6, x0 + 10, 12, ibushi[1])
    c.px(x0 + 11, 12, ibushi[0])

    # y=13: flat ground-resting bottom outline
    c.hline(x0 + 3, x0 + 10, 13, ibushi[0])

    # Granite grain texture on dark front face
    c.px(x0 + 5, 8, ibushi[3])
    c.px(x0 + 7, 9, ibushi[1])
    c.px(x0 + 4, 10, ibushi[1])
    c.px(x0 + 9, 8, ibushi[2])


def draw_granite_barbell():
    c = PixelCanvas(48, 16)
    orange = RAMPS["orange"]
    ink = RAMPS["ink"]

    # 1. Left blocky hexagonal granite weight (x=2..15, y=1..13)
    draw_hex_granite_block(c, 2, is_right_block=False)

    # 2. Right blocky hexagonal granite weight (x=32..45, y=1..13)
    draw_hex_granite_block(c, 32, is_right_block=True)

    # Small inner contact shadow accents under collar sockets
    c.hline(15, 16, 12, ink[1])
    c.hline(31, 32, 12, ink[1])

    # 3. Thick horizontal copper bar (x=16..31, y=5..10) + forged end collars (y=4..11)
    # Main thick copper bar shaft (x=18..29, y=5..10)
    c.hline(18, 29, 5, orange[0])
    c.hline(18, 27, 6, orange[5])
    c.hline(28, 29, 6, orange[4])
    c.hline(18, 29, 7, orange[4])
    c.hline(18, 29, 8, orange[3])
    c.hline(18, 29, 9, orange[1])
    c.hline(18, 29, 10, orange[0])

    # Subtle dwarven diamond knurling texture on center grip (x=21..26)
    for gx in range(21, 27):
        if gx % 2 == 1:
            c.px(gx, 7, orange[3])
            c.px(gx, 8, orange[2])
        else:
            c.px(gx, 7, orange[4])
            c.px(gx, 8, orange[3])

    # Forged copper mounting collars bolting bar to inner faces of granite blocks
    for cx1, cx2 in ((16, 17), (30, 31)):
        c.hline(cx1, cx2, 4, orange[0])
        c.hline(cx1, cx2, 5, orange[5])
        c.hline(cx1, cx2, 6, orange[4])
        c.hline(cx1, cx2, 7, orange[3])
        c.hline(cx1, cx2, 8, orange[2])
        c.hline(cx1, cx2, 9, orange[1])
        c.hline(cx1, cx2, 10, orange[1])
        c.hline(cx1, cx2, 11, orange[0])

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-horn-helmet-umbrella-bin", (32, 48), draw_horn_helmet_umbrella_bin()),
        ("fa-dwarven-copper-kettle-planter", (32, 32), draw_copper_kettle_planter()),
        ("fa-dwarven-granite-barbell", (48, 16), draw_granite_barbell()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()