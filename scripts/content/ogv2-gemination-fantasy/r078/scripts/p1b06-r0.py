import math
import os
import pathlib
import random
import sys
from PIL import Image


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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


class Layer:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.grid = [[None for _ in range(w)] for _ in range(h)]

    def set_px(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.grid[y][x] = col

    def get_px(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.grid[y][x]
        return None

    def hline(self, x1, x2, y, col):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set_px(x, y, col)

    def vline(self, x, y1, y2, col):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set_px(x, y, col)

    def line(self, x0, y0, x1, y1, col):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set_px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def add_outline(self, outline_col):
        to_add = []
        for y in range(self.h):
            for x in range(self.w):
                if self.grid[y][x] is None:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and self.grid[ny][nx] is not None:
                            to_add.append((x, y))
                            break
        for x, y in to_add:
            self.grid[y][x] = outline_col

    def blit_to(self, img):
        px = img.load()
        for y in range(self.h):
            for x in range(self.w):
                c = self.grid[y][x]
                if c is not None:
                    px[x, y] = c


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in palette")


def draw_inverted_tulip_goblet(layer, cx, ty):
    g = PAL["glass"]
    # 11x15 upside-down oversized tulip goblet:
    # 3/4 flat circular foot at top, slender stem, bulbous tulip bowl, 3-petal flared downward rim.
    rows = [
        # dy=0: top edge of upturned foot ellipse
        (-2, [0, 0, 0, 0, 0]),
        # dy=1: 3/4 top plane of upturned foot
        (-3, [0, 6, 5, 5, 4, 3, 0]),
        # dy=2: front rim depth of upturned foot
        (-3, [0, 4, 3, 3, 2, 1, 0]),
        # dy=3: underside closure of foot + upper stem neck
        (-2, [0, 0, 5, 0, 0]),
        # dy=4: slender glass stem
        (-1, [0, 5, 0]),
        # dy=5: stem flare into tulip calyx
        (-2, [0, 5, 6, 3, 0]),
        # dy=6: upper rounded tulip shoulder
        (-3, [0, 4, 6, 5, 4, 2, 0]),
        # dy=7: full tulip belly
        (-4, [0, 4, 6, 5, 4, 3, 2, 1, 0]),
        # dy=8: full tulip belly
        (-4, [0, 4, 6, 5, 3, 3, 2, 1, 0]),
        # dy=9: lower belly subtle tulip waist (hinting internal peg refraction)
        (-4, [0, 3, 5, 4, 2, 2, 2, 1, 0]),
        # dy=10: flaring tulip petals (11px wide)
        (-5, [0, 4, 6, 5, 4, 2, 3, 2, 2, 1, 0]),
        # dy=11: broad flared tulip bell mouth
        (-5, [0, 5, 6, 5, 4, 3, 2, 2, 2, 1, 0]),
        # dy=12: 3 tulip-petal lobes separated by notches at dx=-2 and dx=+2
        (-5, [0, 5, 4, 0, 5, 4, 3, 0, 2, 1, 0]),
    ]
    for dy, (dx_start, indices) in enumerate(rows):
        for i, idx in enumerate(indices):
            layer.set_px(cx + dx_start + i, ty + dy, g[idx])

    # dy=13: three scalloped tulip-petal tips curving downward around the branch opening
    for dx, idx in ((-4, 0), (-3, 0), (-1, 0), (0, 4), (1, 0), (3, 0), (4, 0)):
        layer.set_px(cx + dx, ty + 13, g[idx])
    # dy=14: center-front tulip petal apex dipping lowest in 3/4 view
    layer.set_px(cx, ty + 14, g[0])


def make_tulip_goblet_rack():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ced = PAL["cedar"]
    asp = PAL["asphalt"]

    # 1. Contact shadow beneath splayed root feet
    shadow = Layer(w, h)
    for x in range(4, 28):
        shadow.set_px(x, 38 if x < 8 or x > 23 else 42, asp[1])
    shadow.hline(11, 20, 42, asp[0])
    shadow.hline(12, 19, 43, asp[0])
    # Under front-left root
    for x, y in ((3, 45), (4, 45), (5, 45), (6, 44), (7, 44), (8, 44), (9, 43), (10, 43)):
        shadow.set_px(x, y, asp[0])
    shadow.set_px(2, 45, asp[1])
    # Under front-right root
    for x, y in ((21, 43), (22, 43), (23, 44), (24, 44), (25, 44), (26, 45), (27, 45), (28, 45)):
        shadow.set_px(x, y, asp[0])
    shadow.set_px(29, 45, asp[1])
    # Under center-front root toe
    for x, y in ((13, 45), (14, 46), (15, 46), (16, 45)):
        shadow.set_px(x, y, asp[0])
    # Under back roots
    shadow.hline(5, 11, 39, asp[0])
    shadow.hline(20, 26, 39, asp[0])

    # 2. Pale wooden rack (central sapling trunk, 3 stubby branches, 5 splayed root feet)
    rack = Layer(w, h)

    # Central organic trunk (slight graceful elven curve)
    for y in range(13, 41):
        if y < 20:
            # Upper stubby branch peg entering top goblet
            rack.set_px(15, y, ced[6])
            rack.set_px(16, y, ced[4])
            if y >= 17:
                rack.set_px(17, y, ced[2])
        elif y < 27:
            rack.set_px(14, y, ced[6])
            rack.set_px(15, y, ced[5])
            rack.set_px(16, y, ced[3])
        elif y < 35:
            rack.set_px(14, y, ced[6])
            rack.set_px(15, y, ced[5])
            rack.set_px(16, y, ced[4])
            rack.set_px(17, y, ced[2])
        else:
            # Flaring root crown
            rack.set_px(13, y, ced[6])
            rack.set_px(14, y, ced[5])
            rack.set_px(15, y, ced[4])
            rack.set_px(16, y, ced[4])
            rack.set_px(17, y, ced[3])
            rack.set_px(18, y, ced[2])

    # Small pruned knot on upper trunk
    rack.set_px(18, 19, ced[3])

    # Left stubby branch: extends from trunk at y=30..32 out to x=6..8 and turns up into left goblet
    for x in range(7, 14):
        yb = 31 if x >= 10 else 32
        rack.set_px(x, yb - 1, ced[6])
        rack.set_px(x, yb, ced[4])
        rack.set_px(x, yb + 1, ced[2])
    # Vertical stub peg entering left goblet mouth (cx=7, mouth around y=27..29)
    for y in range(26, 32):
        rack.set_px(6, y, ced[6])
        rack.set_px(7, y, ced[4])
        rack.set_px(8, y, ced[2])
    rack.set_px(5, 32, ced[5])  # stubby bark nub

    # Right stubby branch: extends from trunk at y=32..34 out to x=23..25 and turns up into right goblet
    for x in range(18, 25):
        yb = 33 if x <= 21 else 34
        rack.set_px(x, yb - 1, ced[5])
        rack.set_px(x, yb, ced[4])
        rack.set_px(x, yb + 1, ced[1])
    # Vertical stub peg entering right goblet mouth (cx=24, mouth around y=29..31)
    for y in range(28, 34):
        rack.set_px(23, y, ced[5])
        rack.set_px(24, y, ced[4])
        rack.set_px(25, y, ced[2])
    rack.set_px(26, 34, ced[3])  # stubby bark nub

    # Back-left root foot (higher Y for 3/4 depth)
    for x, y in ((12, 37), (11, 37), (10, 37), (9, 36), (8, 36), (7, 37), (6, 37), (5, 37)):
        rack.set_px(x, y, ced[4])
        rack.set_px(x, y + 1, ced[2])

    # Back-right root foot
    for x, y in ((19, 37), (20, 37), (21, 37), (22, 36), (23, 36), (24, 37), (25, 37), (26, 37)):
        rack.set_px(x, y, ced[3])
        rack.set_px(x, y + 1, ced[1])

    # Front-left splayed root foot (sweeping forward-left in 3/4 space)
    fl_pts = [
        (12, 39), (11, 40), (10, 40), (9, 41), (8, 41),
        (7, 42), (6, 42), (5, 43), (4, 43), (3, 44),
    ]
    for i, (x, y) in enumerate(fl_pts):
        rack.set_px(x, y, ced[6] if i < 7 else ced[5])
        if i < 8:
            rack.set_px(x + 1, y + 1, ced[4])
            rack.set_px(x, y + 1, ced[3])

    # Front-right splayed root foot (sweeping forward-right in 3/4 space)
    fr_pts = [
        (19, 39), (20, 40), (21, 40), (22, 41), (23, 41),
        (24, 42), (25, 42), (26, 43), (27, 43), (28, 44),
    ]
    for i, (x, y) in enumerate(fr_pts):
        rack.set_px(x, y, ced[5] if i < 5 else ced[4])
        if i < 8:
            rack.set_px(x - 1, y + 1, ced[3])
            rack.set_px(x, y + 1, ced[1])

    # Center-front root spur anchoring the 3/4 foreground
    for y in range(41, 45):
        ox = 0 if y < 43 else -1
        rack.set_px(15 + ox, y, ced[6])
        rack.set_px(16 + ox, y, ced[4])
        if y < 44:
            rack.set_px(17 + ox, y, ced[2])

    rack.add_outline(ced[0])

    # Subtle bark grain & root separation creases
    for x, y in ((15, 23), (16, 29), (15, 35), (12, 39), (19, 39)):
        rack.set_px(x, y, ced[2])
    for x, y in ((13, 39), (18, 39), (17, 41)):
        rack.set_px(x, y, ced[1])

    # 3. Three oversized upside-down tulip goblets resting on the stubby branches
    goblets = Layer(w, h)
    draw_inverted_tulip_goblet(goblets, 16, 1)   # Top goblet
    draw_inverted_tulip_goblet(goblets, 7, 15)   # Mid-left goblet
    draw_inverted_tulip_goblet(goblets, 24, 17)  # Mid-right goblet

    shadow.blit_to(img)
    rack.blit_to(img)
    goblets.blit_to(img)
    return img


def make_moonleaf_dog_bed():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    st = PAL["steel"]
    ms = PAL["moss"]
    asp = PAL["asphalt"]

    # 1. Ground contact shadow under oval leaf bed
    shadow = Layer(w, h)
    for y in range(18, 31):
        for x in range(3, 29):
            dx = (x - 15.8) / 12.6
            dy = (y - 23.6) / 6.6
            d = dx * dx + dy * dy
            if d <= 0.92:
                shadow.set_px(x, y, asp[0])
            elif d <= 1.06 and y >= 24:
                shadow.set_px(x, y, asp[1])

    # 2. Back & outer curled silver leaf cradle + rising pointed tip
    leaf_back = Layer(w, h)

    # Rising pointed tip behind the cushion (sweeping organically up to (19, 3) + 1px outline = (19, 2))
    tip_spans = {
        3: (19, 19),
        4: (17, 20),
        5: (15, 21),
        6: (13, 22),
        7: (11, 23),
        8: (9, 24),
        9: (7, 25),
        10: (6, 26),
        11: (5, 27),
        12: (4, 27),
        13: (3, 28),
        14: (3, 28),
    }
    for y, (x1, x2) in tip_spans.items():
        for x in range(x1, x2 + 1):
            if x <= x1 + 1:
                col = st[6] if y < 12 else st[5]  # Bright top-left rolled leaf margin
            elif x >= x2 - 1:
                col = st[5] if y < 9 else st[4]   # Rolled right leaf margin
            else:
                # Concave inner silver leaf face
                col = st[5] if x < (x1 + x2) // 2 else st[4]
                if y >= 11:
                    col = st[4] if x < 16 else st[3]
            leaf_back.set_px(x, y, col)

    # Lower oval leaf bowl base
    for y in range(14, 28):
        for x in range(3, 29):
            dx = (x - 15.5) / 12.8
            dy = (y - 20.2) / 7.3
            if dx * dx + dy * dy <= 1.0:
                if x < 9:
                    col = st[6] if y < 20 else st[5]
                elif x > 22:
                    col = st[3] if y < 20 else st[2]
                else:
                    col = st[4] if x < 16 else st[3]
                leaf_back.set_px(x, y, col)

    # Central silver midrib & delicate lateral leaf veins on rising tip
    midrib = [(16, 13), (16, 11), (17, 9), (17, 7), (18, 5), (19, 3)]
    for x, y in midrib:
        leaf_back.set_px(x, y, st[6])
        if leaf_back.get_px(x + 1, y) is not None:
            leaf_back.set_px(x + 1, y, st[2])
    # Lateral branching veins
    for vx, vy, c in (
        (14, 11, st[5]), (12, 10, st[5]), (10, 9, st[6]),
        (15, 8, st[5]), (13, 7, st[6]),
        (19, 10, st[4]), (21, 9, st[4]), (23, 9, st[3]),
        (19, 7, st[4]), (21, 6, st[3]),
    ):
        if leaf_back.get_px(vx, vy) is not None:
            leaf_back.set_px(vx, vy, c)

    leaf_back.add_outline(st[0])

    # Rolled rim crease inside the rising back leaf margin
    for x, y in ((15, 6), (13, 7), (11, 8), (9, 9), (7, 11), (6, 12), (22, 7), (24, 9), (25, 11)):
        if y == 7 and x == 13:
            continue
        leaf_back.set_px(x, y, st[3])

    # 3. Plump moss-green oval cushion (broad 3/4 top plane + visible plush front thickness)
    cushion = Layer(w, h)
    for y in range(13, 25):
        for x in range(7, 25):
            dx = (x - 15.5) / 9.2
            dy = (y - 18.8) / 5.6
            d = dx * dx + dy * dy
            if d <= 1.0:
                # Concave cozy sleeping hollow in center vs plump outer bolster
                hdx = (x - 15.5) / 5.2
                hdy = (y - 18.0) / 2.4
                hd = hdx * hdx + hdy * hdy
                if y >= 22:
                    # Front face thickness of plush cushion visible above dipped leaf edge
                    col = ms[2] if x < 16 else ms[1]
                elif hd <= 1.0:
                    # Sunken sleeping center (top-left inner slope shaded, lower-right inner slope lit)
                    if y <= 17 and x <= 17:
                        col = ms[2]
                    elif y >= 19 and x >= 15:
                        col = ms[4]
                    else:
                        col = ms[3]
                else:
                    # Plump rounded upper bolster
                    if x + y < 29:
                        col = ms[5]
                    elif x + y < 34:
                        col = ms[4]
                    elif x < 21:
                        col = ms[3]
                    else:
                        col = ms[2]
                cushion.set_px(x, y, col)

    # Two subtle stitched cushion tuft dimples
    cushion.set_px(13, 18, ms[1])
    cushion.set_px(14, 18, ms[4])
    cushion.set_px(18, 18, ms[1])
    cushion.set_px(19, 18, ms[4])

    cushion.add_outline(ms[0])

    # 4. Curled silver leaf sidewalls & low dipped front threshold lip
    leaf_front = Layer(w, h)

    # Left curled sidewall embracing the cushion
    for y in range(14, 26):
        max_x = 6 if y < 20 else (7 if y < 23 else 9)
        for x in range(3, max_x + 1):
            dx = (x - 15.5) / 12.8
            dy = (y - 20.2) / 7.3
            if dx * dx + dy * dy <= 1.04:
                if x <= 4:
                    col = st[5] if y < 22 else st[4]
                elif x == max_x:
                    col = st[6] if y < 22 else st[5]  # Bright rolled inner lip
                else:
                    col = st[6] if y < 19 else st[5]
                leaf_front.set_px(x, y, col)

    # Right curled sidewall embracing the cushion (shaded on outer right-bottom flank)
    for y in range(14, 26):
        min_x = 25 if y < 20 else (24 if y < 23 else 22)
        for x in range(min_x, 29):
            dx = (x - 15.5) / 12.8
            dy = (y - 20.2) / 7.3
            if dx * dx + dy * dy <= 1.04:
                if x == min_x:
                    col = st[5] if y < 21 else st[4]  # Rolled top-facing lip
                elif x >= 27:
                    col = st[2] if y < 21 else st[1]  # Shaded outer right side
                else:
                    col = st[3] if y < 21 else st[2]
                leaf_front.set_px(x, y, col)

    # Front edge dipping smoothly down to the floor (y=25..27 interior -> y=28 floor outline)
    for x in range(7, 25):
        if 11 <= x <= 20:
            y_top = 26
            y_bot = 27
        elif 9 <= x <= 22:
            y_top = 25
            y_bot = 27
        else:
            y_top = 24
            y_bot = 26
        for y in range(y_top, y_bot + 1):
            if y == y_top:
                col = st[6] if x < 14 else (st[5] if x < 19 else st[4])
            else:
                col = st[4] if x < 15 else (st[3] if x < 20 else st[2])
            leaf_front.set_px(x, y, col)

    leaf_front.add_outline(st[0])

    shadow.blit_to(img)
    leaf_back.blit_to(img)
    cushion.blit_to(img)
    leaf_front.blit_to(img)
    return img


def draw_broad_scoop_net_and_frame(net_layer, wood_layer, cx, cy, angle_deg, w_rad, l_rad, sag_x, sag_y):
    pav = PAL["pavement"]
    cha = PAL["cha"]
    rad = math.radians(angle_deg)
    ax, ay = math.cos(rad), math.sin(rad)
    px, py = -ay, ax

    # 1. Woven cord netting pocket (slightly sagging for 3/4 bowl volume)
    for y in range(2, 30):
        for x in range(1, 31):
            dx = x - (cx + sag_x)
            dy = y - (cy + sag_y)
            v = dx * ax + dy * ay
            u = dx * px + dy * py
            vn = v / l_rad
            if -1.05 <= vn <= 1.05:
                w_scale = 0.78 + 0.24 * vn
                dist = math.sqrt((u / (w_rad * w_scale)) ** 2 + vn ** 2)
                if dist <= 0.88:
                    # Open criss-cross diamond cord mesh
                    if (x + y) % 2 == 0:
                        if u + vn < -0.2:
                            col = pav[6]
                        elif u < 1.2:
                            col = pav[4]
                        else:
                            col = pav[3]
                    else:
                        col = pav[2] if u < 0 else pav[1]
                    net_layer.set_px(x, y, col)
    net_layer.add_outline(pav[0])

    # 2. Broad bentwood teardrop scoop hoop
    for y in range(2, 30):
        for x in range(1, 31):
            dx = x - cx
            dy = y - cy
            v = dx * ax + dy * ay
            u = dx * px + dy * py
            vn = v / l_rad
            if -1.1 <= vn <= 1.1:
                w_scale = 0.78 + 0.24 * vn
                dist = math.sqrt((u / (w_rad * w_scale)) ** 2 + vn ** 2)
                if 0.74 <= dist <= 1.03:
                    # Top-left lighting across the bentwood hoop
                    light = -(x - cx) * 0.7 - (y - cy) * 0.7
                    if light > 2.2:
                        col = cha[6]
                    elif light > 0.2:
                        col = cha[5]
                    elif light > -2.0:
                        col = cha[4]
                    else:
                        col = cha[2]
                    wood_layer.set_px(x, y, col)


def make_willow_lacrosse_basket():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    stw = PAL["straw"]
    cha = PAL["cha"]
    pav = PAL["pavement"]
    crm = PAL["cream"]
    asp = PAL["asphalt"]

    # 1. Contact shadow under low willow basket
    shadow = Layer(w, h)
    for y in range(40, 47):
        for x in range(5, 27):
            dx = (x - 15.8) / 10.8
            dy = (y - 43.3) / 3.0
            d = dx * dx + dy * dy
            if d <= 0.92:
                shadow.set_px(x, y, asp[0])
            elif d <= 1.08 and y >= 43:
                shadow.set_px(x, y, asp[1])

    # 2. Basket back braided rim & dark woven interior cavity (3/4 top opening plane)
    basket_back = Layer(w, h)
    for y in range(26, 36):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.8
            dy = (y - 30.5) / 4.2
            d = dx * dx + dy * dy
            if d <= 1.0:
                idx_in = ((x - 15.5) / 8.8) ** 2 + ((y - 31.0) / 2.8) ** 2
                if idx_in <= 1.0:
                    # Dark interior weave of the basket
                    if y <= 29 or x <= 10:
                        col = stw[0]
                    elif (x + y) % 2 == 0 and x >= 15:
                        col = stw[2]
                    else:
                        col = stw[1]
                else:
                    # Braided upper back willow rim
                    braid = (x + y) % 2
                    if x < 13:
                        col = stw[5] if braid == 0 else stw[4]
                    elif x < 20:
                        col = stw[4] if braid == 0 else stw[3]
                    else:
                        col = stw[3] if braid == 0 else stw[2]
                basket_back.set_px(x, y, col)
    basket_back.add_outline(stw[0])

    # 3. Farther stick (left-leaning broad netted stick rising from inside basket)
    stick1_net = Layer(w, h)
    stick1_wood = Layer(w, h)
    draw_broad_scoop_net_and_frame(
        stick1_net, stick1_wood,
        cx=6.8, cy=9.8, angle_deg=-112.0,
        w_rad=4.9, l_rad=6.3, sag_x=-0.3, sag_y=0.9
    )
    # Shaft descending into basket cavity
    for y in range(15, 34):
        t = (y - 15) / 18.0
        xc = int(round(9.0 + t * 6.0))
        stick1_wood.set_px(xc, y, cha[5])
        stick1_wood.set_px(xc + 1, y, cha[3])
    stick1_wood.add_outline(cha[0])

    # 4. Nearer stick (right-leaning broad netted stick + wedged large cream ball)
    stick2_net = Layer(w, h)
    stick2_wood = Layer(w, h)
    draw_broad_scoop_net_and_frame(
        stick2_net, stick2_wood,
        cx=24.0, cy=13.0, angle_deg=-67.0,
        w_rad=5.4, l_rad=6.8, sag_x=0.4, sag_y=1.1
    )
    # Nearer shaft crossing in front inside the basket cavity
    for y in range(18, 35):
        t = (y - 18) / 16.0
        xc = int(round(21.0 - t * 8.0))
        stick2_wood.set_px(xc, y, cha[6] if y < 26 else cha[5])
        stick2_wood.set_px(xc + 1, y, cha[3])
    stick2_wood.add_outline(cha[0])

    # Single large cream ball (7x7 sphere) wedged snugly into the nearer scoop
    ball = Layer(w, h)
    bx, by = 24, 13
    ball_rows = [
        (-1, [0, 0, 0]),
        (-2, [0, 6, 5, 4, 0]),
        (-3, [0, 6, 6, 5, 4, 3, 0]),
        (-3, [0, 5, 5, 4, 3, 2, 0]),
        (-3, [0, 4, 4, 3, 2, 1, 0]),
        (-2, [0, 3, 2, 1, 0]),
        (-1, [0, 0, 0]),
    ]
    for dy, (dx0, cols) in enumerate(ball_rows):
        for i, cidx in enumerate(cols):
            ball.set_px(bx + dx0 + i, by - 3 + dy, crm[cidx])

    # Stretched front pocket cords & lower scoop rim overlapping 1-2px of ball base so it sits wedged inside
    wedge_front = Layer(w, h)
    for x, y, col in (
        (25, 16, pav[4]),
        (26, 15, pav[3]),
        (26, 16, pav[0]),
        (23, 16, pav[4]),
        (22, 16, pav[0]),
        (27, 15, cha[4]),
        (27, 16, cha[3]),
        (28, 15, cha[2]),
        (28, 16, cha[0]),
    ):
        wedge_front.set_px(x, y, col)

    # 5. Low willow basket front braided rim, woven body, and side handles (drawn over stick bases)
    basket_front = Layer(w, h)

    # Woven front wall tapering slightly toward braided base ring
    for y in range(32, 45):
        t = (y - 32) / 12.0
        half_w = 10.8 - t * 1.9
        x_min = int(round(15.5 - half_w))
        x_max = int(round(15.5 + half_w))
        for x in range(x_min, x_max + 1):
            norm_x = max(-1.0, min(1.0, (x - 15.5) / max(1.0, half_w)))
            sag = int(round(2.3 * math.sqrt(max(0.0, 1.0 - norm_x * norm_x))))
            yc = y - sag

            # Cylindrical top-left lighting base shade
            if x < 10:
                base = 4
            elif x < 16:
                base = 3
            elif x < 21:
                base = 2
            else:
                base = 1

            if y >= 43:
                # Sturdy braided bottom base ring
                col = stw[min(5, base + ((x + y) % 2))]
            else:
                # 3/4 curved wicker basketweave texture
                over = ((x // 2) + (yc // 2)) % 2
                crevice = (yc % 2 == 1) and (x % 2 == 1)
                if crevice:
                    col = stw[max(0, base - 1)]
                elif over == 0:
                    col = stw[min(5, base + 1)]
                else:
                    col = stw[base]
            basket_front.set_px(x, y, col)

    # Front half of the thick braided top willow rim (curving down across front at y=31..35)
    for x in range(5, 27):
        dx = (x - 15.5) / 10.8
        if abs(dx) <= 1.0:
            y_arc = int(round(30.5 + 3.8 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            braid = x % 2
            if x < 12:
                c_hi, c_lo = stw[5], stw[4]
            elif x < 19:
                c_hi, c_lo = stw[4], stw[3]
            else:
                c_hi, c_lo = stw[3], stw[2]
            basket_front.set_px(x, y_arc - 1, c_hi if braid == 0 else c_lo)
            basket_front.set_px(x, y_arc, c_lo if braid == 0 else stw[max(1, (3 if x < 16 else 1))])
            # Dark under-rim crease separating rim collar from woven wall
            if y_arc + 1 <= 43:
                basket_front.set_px(x, y_arc + 1, stw[1] if x < 15 else stw[0])

    # Woven side ear handles on left and right of basket
    for y in range(31, 36):
        basket_front.set_px(4, y, stw[5] if y < 34 else stw[4])
        if y in (31, 35):
            basket_front.set_px(5, y, stw[4])
        basket_front.set_px(27, y, stw[3] if y < 34 else stw[2])
        if y in (31, 35):
            basket_front.set_px(26, y, stw[2])

    basket_front.add_outline(stw[0])
    # Re-open hollow gap inside side loop handles if filled
    basket_front.set_px(4, 33, stw[5])
    basket_front.set_px(27, 33, stw[2])

    shadow.blit_to(img)
    basket_back.blit_to(img)
    stick1_net.blit_to(img)
    stick1_wood.blit_to(img)
    stick2_net.blit_to(img)
    stick2_wood.blit_to(img)
    ball.blit_to(img)
    wedge_front.blit_to(img)
    basket_front.blit_to(img)
    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-tulip-goblet-rack", (32, 48), make_tulip_goblet_rack()),
        ("fa-elven-moonleaf-dog-bed", (32, 32), make_moonleaf_dog_bed()),
        ("fa-elven-willow-lacrosse-basket", (32, 48), make_willow_lacrosse_basket()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()