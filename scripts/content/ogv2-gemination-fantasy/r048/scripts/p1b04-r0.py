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
ALLOWED_RGBS = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


class SpriteCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def set_px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def hline(self, x0, x1, y, color):
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set_px(x, y, color)

    def vline(self, x, y0, y1, color):
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set_px(x, y, color)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set_px(x, y, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def render_region(self, mask, outline_color, shader_fn):
        for x, y in mask:
            if not (0 <= x < self.w and 0 <= y < self.h):
                continue
            is_border = (
                (x - 1, y) not in mask
                or (x + 1, y) not in mask
                or (x, y - 1) not in mask
                or (x, y + 1) not in mask
            )
            if is_border:
                self.px[x, y] = outline_color
            else:
                self.px[x, y] = shader_fn(x, y)


def ellipse_points(cx, cy, rx, ry, w, h):
    pts = set()
    for y in range(h):
        for x in range(w):
            val = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if val <= 1.0:
                pts.add((x, y))
    return pts


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGBS:
                    raise ValueError(f"Disallowed RGB {(r, g, b)} at ({x}, {y})")
    if opaque_count == 0:
        raise ValueError("Sprite has no opaque pixels")


def build_sycamore_corner_shelf():
    c = SpriteCanvas(32, 48)
    cream = PAL["cream"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    pave = PAL["pavement"]
    asph = PAL["asphalt"]

    # 1. Soft opaque contact shadow beneath squat central cabinet
    for x, y in ellipse_points(15.5, 44.8, 10.6, 2.1, 32, 48):
        c.set_px(x, y, pave[1])
    for x, y in ellipse_points(15.5, 44.5, 8.8, 1.5, 32, 48):
        c.set_px(x, y, pave[0])
    for x, y in ellipse_points(15.5, 44.3, 6.8, 1.0, 32, 48):
        c.set_px(x, y, asph[0])

    # 2. Two pale wooden seed wings spreading upward and outward
    wing_spans = {
        3: (6, 9),
        4: (4, 11),
        5: (3, 12),
        6: (3, 12),
        7: (2, 13),
        8: (2, 13),
        9: (2, 14),
        10: (2, 14),
        11: (2, 14),
        12: (2, 15),
        13: (3, 15),
        14: (3, 15),
        15: (3, 15),
        16: (3, 15),
        17: (3, 15),
        18: (3, 15),
        19: (4, 15),
        20: (5, 15),
        21: (6, 15),
        22: (7, 15),
        23: (8, 15),
        24: (8, 15),
        25: (9, 15),
        26: (9, 15),
    }

    left_wing = set()
    right_wing = set()
    for y, (x0, x1) in wing_spans.items():
        for x in range(x0, x1 + 1):
            left_wing.add((x, y))
            right_wing.add((31 - x, y))

    def shade_left_wing(x, y):
        # 2px 3/4 top bevel plane along upper curved rim of the seed wing
        if y <= 12 and ((x, y - 1) not in left_wing or (x, y - 2) not in left_wing):
            return cream[6] if x <= 10 else cream[5]
        # Lower carved strut bevel beneath shelf
        if y >= 19 and (x - 1, y) not in left_wing:
            return cream[5]
        score = (15 - x) * 0.5 + (24 - y) * 0.45
        if score > 11.5:
            return cream[5]
        if score > 7.5:
            return cream[4]
        if score > 4.0:
            return cream[3]
        return cream[2]

    def shade_right_wing(x, y):
        if y <= 12 and ((x, y - 1) not in right_wing or (x, y - 2) not in right_wing):
            return cream[5] if x <= 25 else cream[4]
        if y >= 19 and (x + 1, y) not in right_wing:
            return cream[2]
        score = (30 - x) * 0.35 + (24 - y) * 0.4
        if score > 9.5:
            return cream[4]
        if score > 5.5:
            return cream[3]
        return cream[2]

    c.render_region(left_wing, cream[0], shade_left_wing)
    c.render_region(right_wing, cream[0], shade_right_wing)

    # Branching samara seed-wing veins on the pale wood blades
    c.line(13, 12, 6, 5, cream[2])
    c.line(13, 11, 7, 5, cream[5])
    c.line(13, 13, 4, 8, cream[2])
    c.line(13, 12, 4, 7, cream[5])
    c.line(12, 14, 4, 11, cream[3])

    c.line(18, 12, 25, 5, cream[2])
    c.line(18, 11, 24, 5, cream[4])
    c.line(18, 13, 27, 8, cream[2])
    c.line(18, 12, 27, 7, cream[4])
    c.line(19, 14, 27, 11, cream[2])

    # Carved central stem/finial joining the two wings
    spine_mask = set()
    for y in range(11, 26):
        x0, x1 = (15, 16) if y == 11 else (14, 17)
        for x in range(x0, x1 + 1):
            spine_mask.add((x, y))

    def shade_spine(x, y):
        if y <= 13:
            return cedar[6] if x == 15 else cedar[5]
        return cedar[5] if x == 15 else cedar[3]

    c.render_region(spine_mask, cedar[0], shade_spine)

    # 3. Triangular shelves carried by each wing (3/4 top-down top plane + front lip)
    left_shelf = set()
    right_shelf = set()
    shelf_bounds = {}
    for x in range(4, 15):
        y_back = int(round(15.0 - 2.0 * (x - 4) / 10.0))
        y_front = int(round(17.0 + 4.0 * (x - 4) / 10.0))
        shelf_bounds[x] = (y_back, y_front)
        for y in range(y_back, y_front + 4):
            left_shelf.add((x, y))
            right_shelf.add((31 - x, y))

    def shade_left_shelf(x, y):
        yb, yf = shelf_bounds[x]
        if y <= yf:
            if y == yf:
                return cedar[6]
            if y == yb + 1:
                return cedar[4]
            return cedar[5] if (x + y) % 5 != 0 else cedar[6]
        return cedar[3] if x <= 9 else cedar[2]

    def shade_right_shelf(x, y):
        mx = 31 - x
        yb, yf = shelf_bounds[mx]
        if y <= yf:
            if y == yf:
                return cedar[5]
            if y == yb + 1:
                return cedar[3]
            return cedar[4] if (x + y) % 5 != 0 else cedar[5]
        return cedar[2] if x <= 22 else cedar[1]

    c.render_region(left_shelf, cedar[0], shade_left_shelf)
    c.render_region(right_shelf, cedar[0], shade_right_shelf)

    # Crispen diagonal bevel highlight where horizontal shelf plane meets vertical front lip
    for x in range(5, 14):
        _, yf = shelf_bounds[x]
        c.set_px(x, yf, cedar[6])
        c.set_px(x, yf + 1, cedar[3])
        rx = 31 - x
        c.set_px(rx, yf, cedar[5])
        c.set_px(rx, yf + 1, cedar[2])

    # 4. Rounded 3D seed bulges at the outer tips of each wing/shelf
    left_bulge = ellipse_points(3.5, 16.0, 2.9, 3.4, 32, 48)
    right_bulge = {(31 - x, y) for (x, y) in left_bulge}

    def shade_left_bulge(x, y):
        dx = x - 2.4
        dy = y - 14.6
        d = math.hypot(dx, dy)
        if d < 1.2:
            return cedar[6]
        if d < 2.2:
            return cedar[5]
        if d < 3.1:
            return cedar[4]
        if y >= 17 and x >= 4:
            return cedar[1]
        return cedar[2]

    def shade_right_bulge(x, y):
        dx = x - 26.5
        dy = y - 14.6
        d = math.hypot(dx, dy)
        if d < 1.1:
            return cedar[6]
        if d < 2.1:
            return cedar[5]
        if d < 3.0:
            return cedar[3]
        if y >= 17 or x >= 29:
            return cedar[1]
        return cedar[2]

    c.render_region(left_bulge, cedar[0], shade_left_bulge)
    c.render_region(right_bulge, cedar[0], shade_right_bulge)
    # Subtle carved seed-pod ridge detail
    c.set_px(3, 17, cedar[3])
    c.set_px(4, 16, cedar[3])
    c.set_px(27, 16, cedar[2])
    c.set_px(28, 17, cedar[2])

    # 5. Squat central cabinet (3/4 top plane y=24..32 + squat double-door front y=33..45)
    cab_top_spans = {
        24: (9, 22),
        25: (8, 23),
        26: (8, 23),
        27: (7, 24),
        28: (7, 24),
        29: (6, 25),
        30: (6, 25),
        31: (6, 25),
        32: (6, 25),
    }
    cab_mask = set()
    for y, (x0, x1) in cab_top_spans.items():
        for x in range(x0, x1 + 1):
            cab_mask.add((x, y))
    for y in range(33, 44):
        for x in range(7, 25):
            cab_mask.add((x, y))
    for y in (44, 45):
        for x in range(7, 11):
            cab_mask.add((x, y))
        for x in range(21, 25):
            cab_mask.add((x, y))

    def shade_cabinet(x, y):
        if y <= 29:
            if x <= 14:
                return wood[6] if (x + y) % 4 != 0 else wood[5]
            if x <= 20:
                return wood[5]
            return wood[4]
        if y == 30:
            return wood[6] if x <= 17 else wood[5]
        if y == 31:
            return wood[4] if x <= 14 else (wood[3] if x <= 20 else wood[2])
        if y == 32:
            return wood[0]
        if y == 33:
            return wood[2] if x <= 18 else wood[1]
        if y >= 43:
            return wood[4] if x <= 10 else wood[2]
        if x <= 9:
            return wood[5] if x == 8 else wood[4]
        if x >= 22:
            return wood[2] if x == 22 else wood[1]
        return wood[3]

    c.render_region(cab_mask, wood[0], shade_cabinet)

    # Stem collar molding on back-center of cabinet top
    c.hline(13, 18, 25, cedar[4])
    c.set_px(14, 25, cedar[5])
    c.hline(14, 17, 26, wood[3])

    # Squat cabinet front doors, center seam, and pale-wood seed pulls
    c.vline(16, 33, 42, wood[0])
    c.vline(15, 34, 41, wood[3])

    # Left arched door (x=10..14, y=34..41)
    c.hline(11, 13, 34, wood[2])
    c.set_px(10, 35, wood[2])
    c.set_px(14, 35, wood[2])
    c.vline(10, 36, 41, wood[2])
    c.hline(10, 14, 41, wood[2])
    for yy in range(35, 41):
        for xx in range(11, 15):
            if not (yy == 35 and xx == 14):
                c.set_px(xx, yy, wood[5] if xx <= 12 and yy <= 38 else wood[4])

    # Right arched door (x=17..21, y=34..41)
    c.hline(18, 20, 34, wood[1])
    c.set_px(17, 35, wood[1])
    c.set_px(21, 35, wood[1])
    c.vline(21, 36, 41, wood[1])
    c.hline(17, 21, 41, wood[1])
    for yy in range(35, 41):
        for xx in range(17, 21):
            if not (yy == 35 and xx == 17):
                c.set_px(xx, yy, wood[3] if xx <= 19 and yy <= 38 else wood[2])

    # Seed-shaped wooden door knobs
    c.set_px(14, 38, cedar[6])
    c.set_px(14, 39, wood[1])
    c.set_px(17, 38, cedar[5])
    c.set_px(17, 39, wood[1])

    return c.img


def build_tulip_sewing_seat():
    c = SpriteCanvas(32, 32)
    pink = PAL["pink"]
    cream = PAL["cream"]
    wood = PAL["wood"]
    red = PAL["red"]
    teal = PAL["teal"]
    yellow = PAL["yellow"]
    blue = PAL["blue"]
    pave = PAL["pavement"]
    asph = PAL["asphalt"]

    # 1. Soft opaque contact shadow under chair legs and pulled-out drawer
    for x, y in ellipse_points(15.5, 27.6, 11.8, 2.2, 32, 32):
        c.set_px(x, y, pave[1])
    for x, y in ellipse_points(15.5, 28.5, 8.2, 1.9, 32, 32):
        c.set_px(x, y, pave[1])
    for x, y in ellipse_points(15.5, 27.5, 9.8, 1.5, 32, 32):
        c.set_px(x, y, pave[0])
    for x, y in ellipse_points(15.5, 28.0, 6.8, 1.3, 32, 32):
        c.set_px(x, y, asph[0])

    # 2. Rear peeking low chair legs
    back_legs = set()
    for y in range(20, 26):
        for x in (4, 5, 6):
            back_legs.add((x, y))
        for x in (25, 26, 27):
            back_legs.add((x, y))
    c.render_region(back_legs, wood[0], lambda x, y: wood[3] if x < 16 else wood[1])

    # 3. Three upright plum-colored tulip petals forming the backrest
    # Center upright petal (furthest back)
    center_petal_spans = {
        1: (15, 16),
        2: (13, 18),
        3: (12, 19),
        4: (11, 20),
        5: (11, 20),
        6: (11, 20),
        7: (11, 20),
        8: (11, 20),
        9: (11, 20),
        10: (11, 20),
        11: (11, 20),
        12: (11, 20),
        13: (12, 19),
        14: (12, 19),
    }
    center_petal = set()
    for y, (x0, x1) in center_petal_spans.items():
        for x in range(x0, x1 + 1):
            center_petal.add((x, y))

    def shade_center_petal(x, y):
        # 3/4 top rim thickness along cupped petal edge
        if (x, y - 1) not in center_petal or (x, y - 2) not in center_petal:
            return pink[4] if x <= 16 else pink[3]
        if x == 15 and 4 <= y <= 11:
            return pink[3]
        if x == 16 and 4 <= y <= 11:
            return pink[1]
        if y >= 10:
            return pink[1]
        return pink[2] if x <= 15 else pink[3]

    c.render_region(center_petal, pink[0], shade_center_petal)

    # Left and right upright petals wrapping around the seat corners
    side_petal_spans = {
        3: (5, 7),
        4: (4, 9),
        5: (4, 10),
        6: (3, 11),
        7: (3, 12),
        8: (3, 12),
        9: (3, 12),
        10: (3, 12),
        11: (3, 12),
        12: (3, 12),
        13: (3, 11),
        14: (3, 10),
        15: (3, 8),
        16: (4, 8),
        17: (4, 7),
        18: (5, 7),
    }
    left_petal = set()
    right_petal = set()
    for y, (x0, x1) in side_petal_spans.items():
        for x in range(x0, x1 + 1):
            left_petal.add((x, y))
            right_petal.add((31 - x, y))

    def shade_left_petal(x, y):
        # Lit outer-left convex side and thick upper tulip lip
        if (x, y - 1) not in left_petal or (x, y - 2) not in left_petal:
            return pink[5] if x <= 6 and y <= 5 else pink[4]
        if x <= 5:
            return pink[4] if y <= 12 else pink[3]
        if x == 6:
            return pink[3] if y <= 14 else pink[2]
        # Concave inner petal cup turning away from top-left light
        return pink[2] if y <= 8 else pink[1]

    def shade_right_petal(x, y):
        # Upper lip and inner-left concave surface facing top-left light
        if (x, y - 1) not in right_petal or (x, y - 2) not in right_petal:
            return pink[4] if x <= 25 else pink[3]
        if x <= 23:
            return pink[3] if y <= 10 else pink[2]
        if x <= 25:
            return pink[2]
        # Shaded outer-right convex flank
        return pink[1]

    c.render_region(left_petal, pink[0], shade_left_petal)
    c.render_region(right_petal, pink[0], shade_right_petal)

    # 4. Plump cream seat cushion (generous 3/4 top plane y=11..18 + front roll y=19..20)
    seat_spans = {
        11: (9, 22),
        12: (7, 24),
        13: (6, 25),
        14: (6, 25),
        15: (6, 25),
        16: (6, 25),
        17: (6, 25),
        18: (6, 25),
        19: (7, 24),
        20: (8, 23),
    }
    seat_mask = set()
    for y, (x0, x1) in seat_spans.items():
        for x in range(x0, x1 + 1):
            seat_mask.add((x, y))

    def shade_seat(x, y):
        if y == 19:
            return cream[3] if x <= 14 else (cream[2] if x <= 20 else cream[1])
        if y == 18:
            return cream[4] if x <= 16 else cream[3]
        if y == 12 and 11 <= x <= 20:
            return cream[4]
        # Quilted cushion dimples on top surface
        if y == 15 and x in (13, 18):
            return cream[3]
        if y == 16 and x in (13, 18):
            return cream[6]
        if x <= 16 and y <= 16:
            return cream[6]
        if x <= 21 and y <= 17:
            return cream[5]
        return cream[4]

    c.render_region(seat_mask, cream[0], shade_seat)
    # Soft quilted stitch groove between cushion tufts
    c.hline(14, 17, 15, cream[4])

    # 5. Low wooden chair front legs and apron
    front_left_leg = set()
    front_right_leg = set()
    for y in range(19, 28):
        for x in range(5, 9):
            if not (y == 27 and x == 8):
                front_left_leg.add((x, y))
        for x in range(23, 27):
            if not (y == 27 and x == 23):
                front_right_leg.add((x, y))

    c.render_region(
        front_left_leg,
        wood[0],
        lambda x, y: wood[5] if x == 6 and y <= 24 else (wood[4] if x == 6 else wood[3]),
    )
    c.render_region(
        front_right_leg,
        wood[0],
        lambda x, y: wood[3] if x == 24 and y <= 24 else wood[2],
    )

    # 6. Shallow thread drawer pulled out forward beneath the seat
    drawer_mask = set()
    for y in range(20, 29):
        for x in range(8, 24):
            drawer_mask.add((x, y))

    def shade_drawer(x, y):
        # Open top interior of pulled-out drawer (y=21..23)
        if y <= 23:
            if x == 9:
                return wood[5]
            if x == 22:
                return wood[3]
            return wood[1]
        # Top edge of shallow drawer front face (y=24)
        if y == 24:
            return wood[6] if x <= 15 else wood[5]
        # Shallow drawer front face (y=25..27)
        if x <= 13:
            return wood[4]
        if x <= 18:
            return wood[3]
        return wood[2]

    c.render_region(drawer_mask, wood[0], shade_drawer)

    # Re-establish clean under-cushion shadow line at top of pulled-out drawer cavity
    c.hline(9, 22, 20, wood[0])
    c.set_px(9, 21, wood[5])
    c.set_px(22, 21, wood[3])

    # Miniature colorful spools of sewing thread inside the open drawer (x=10..21, y=21..23)
    spools = [
        (10, 12, red),
        (13, 15, teal),
        (16, 18, yellow),
        (19, 21, blue),
    ]
    for x0, x1, ramp in spools:
        c.set_px(x0, 21, cream[4])
        c.set_px(x0, 22, cream[3])
        c.set_px(x0, 23, wood[1])
        c.set_px(x0 + 1, 21, ramp[5])
        c.set_px(x0 + 1, 22, ramp[3])
        c.set_px(x0 + 1, 23, ramp[1])
        c.set_px(x1, 21, ramp[4])
        c.set_px(x1, 22, ramp[2])
        c.set_px(x1, 23, wood[1])

    # Small golden pull knob on the shallow drawer front
    c.set_px(15, 26, yellow[5])
    c.set_px(16, 26, yellow[3])
    c.set_px(16, 27, wood[1])

    return c.img


def build_canoe_tea_tray():
    c = SpriteCanvas(48, 32)
    foliage = PAL["foliage"]
    cream = PAL["cream"]
    dwood = PAL["darkwood"]
    pave = PAL["pavement"]
    asph = PAL["asphalt"]

    # 1. Soft opaque contact shadow beneath the low table and root feet
    for x, y in ellipse_points(23.5, 27.6, 16.5, 2.1, 48, 32):
        c.set_px(x, y, pave[1])
    for x, y in ellipse_points(14.0, 27.6, 6.2, 1.8, 48, 32):
        c.set_px(x, y, pave[0])
    for x, y in ellipse_points(33.0, 27.6, 6.2, 1.8, 48, 32):
        c.set_px(x, y, pave[0])
    for x, y in ellipse_points(13.8, 27.4, 4.5, 1.2, 48, 32):
        c.set_px(x, y, asph[0])
    for x, y in ellipse_points(33.2, 27.4, 4.5, 1.2, 48, 32):
        c.set_px(x, y, asph[0])
    for x, y in ellipse_points(23.5, 27.2, 7.5, 1.0, 48, 32):
        c.set_px(x, y, pave[0])

    # 2. Two gnarled dark root feet showing underneath
    left_root_rows = {
        21: [(12, 18)],
        22: [(11, 18)],
        23: [(10, 19)],
        24: [(10, 19)],
        25: [(9, 14), (15, 19)],
        26: [(8, 13), (16, 19)],
        27: [(8, 12), (16, 18)],
        28: [(9, 11)],
    }
    left_root = set()
    right_root = set()
    for y, segs in left_root_rows.items():
        for x0, x1 in segs:
            for x in range(x0, x1 + 1):
                left_root.add((x, y))
                right_root.add((47 - x, y))

    def shade_left_root(x, y):
        if y <= 24 and x <= 13:
            return dwood[5] if x <= 12 else dwood[4]
        if x <= 11 and y <= 26:
            return dwood[4]
        if x == 16 and y <= 25:
            return dwood[4]
        if y >= 26 or x >= 17:
            return dwood[1]
        return dwood[3] if x <= 14 else dwood[2]

    def shade_right_root(x, y):
        if y <= 24 and x <= 32:
            return dwood[4]
        if x <= 34 and y <= 25:
            return dwood[3]
        if y >= 26 or x >= 36:
            return dwood[1]
        return dwood[2]

    c.render_region(left_root, dwood[0], shade_left_root)
    c.render_region(right_root, dwood[0], shade_right_root)

    # 3. Long green canoe leaf curling upward and inward at both ends
    leaf_mask = set()

    # Middle canoe cradle (x=9..38)
    for x in range(9, 39):
        dx = abs(x - 23.5)
        y_top = 7 if dx < 9.0 else 8
        y_bot = 23 if dx < 11.0 else (22 if dx < 13.5 else 21)
        for y in range(y_top, y_bot + 1):
            leaf_mask.add((x, y))

    # Upward-curling leaf ends (left end x=2..11, mirrored to right end x=36..45)
    left_curl_rows = {
        3: (4, 6),
        4: (3, 8),
        5: (2, 8),
        6: (2, 8),
        7: (2, 6),
        8: (2, 7),
        9: (2, 9),
        10: (2, 10),
        11: (2, 10),
        12: (2, 10),
        13: (3, 10),
        14: (3, 10),
        15: (4, 10),
        16: (4, 10),
        17: (5, 10),
        18: (6, 10),
        19: (7, 10),
        20: (8, 10),
    }
    for y, (x0, x1) in left_curl_rows.items():
        for x in range(x0, x1 + 1):
            leaf_mask.add((x, y))
            leaf_mask.add((47 - x, y))

    def shade_leaf(x, y):
        # Left upward curl (x <= 10): outer-left dorsal curve lit brightly from top-left
        if x <= 10:
            if y <= 5:
                return foliage[6] if x <= 5 else foliage[5]
            if x <= 4:
                return foliage[6] if y <= 11 else foliage[5]
            if x <= 6 and y <= 13:
                return foliage[5] if y != 7 else foliage[3]
            if y >= 18:
                return foliage[2]
            return foliage[3] if x >= 7 else foliage[4]

        # Right upward curl (x >= 37): inner-left concave blade lit, outer-right back shaded
        if x >= 37:
            if y <= 5:
                return foliage[6] if x <= 42 else foliage[4]
            if (x - 1, y) not in leaf_mask or (x, y - 1) not in leaf_mask:
                if x <= 42:
                    return foliage[6] if y <= 12 else foliage[5]
            if x >= 43:
                return foliage[1] if y >= 11 else foliage[2]
            if x == 42:
                return foliage[2] if y >= 13 else foliage[3]
            return foliage[5] if y <= 13 else foliage[4]

        # Back leaf rim visible above pale oval tray (y <= 10)
        if y <= 10:
            if y == 8:
                return foliage[5] if x <= 26 else foliage[4]
            return foliage[4] if x <= 24 else foliage[3]

        # Front canoe-leaf hull visible below pale oval tray (y >= 18)
        if y == 18 or y == 19:
            return foliage[5] if x <= 27 else foliage[4]
        if y == 20:
            return foliage[4] if x <= 28 else foliage[3]
        if y == 21:
            return foliage[3] if x <= 24 else foliage[2]
        return foliage[1]

    c.render_region(leaf_mask, foliage[0], shade_leaf)

    # Organic leaf venation: swept canoe midrib + diagonal lateral leaf veins
    for x in range(10, 38):
        yk = 20 if 13 <= x <= 34 else 19
        c.set_px(x, yk, foliage[6] if x <= 24 else foliage[5])
        if (x, yk + 1) in leaf_mask and (x, yk + 2) in leaf_mask:
            c.set_px(x, yk + 1, foliage[2])

    for vx in (13, 18, 23, 28, 33):
        c.set_px(vx, 19, foliage[6] if vx <= 23 else foliage[5])
        c.set_px(vx - 1, 21, foliage[4] if vx <= 23 else foliage[3])

    # Highlight veins curling up into both leaf tips
    c.line(4, 5, 4, 11, foliage[6])
    c.line(5, 12, 8, 17, foliage[5])
    c.line(41, 5, 39, 12, foliage[5])
    c.line(39, 13, 37, 17, foliage[4])

    # 4. Pale oval serving surface nestled horizontally inside the leaf cradle
    tray_mask = ellipse_points(23.5, 14.0, 14.1, 4.3, 48, 32)

    def shade_tray(x, y):
        # 1px raised oval serving rim just inside the outline
        is_rim = (
            (x - 2, y) not in tray_mask
            or (x + 2, y) not in tray_mask
            or (x, y - 2) not in tray_mask
            or (x, y + 2) not in tray_mask
        )
        if is_rim:
            if y <= 13 and x <= 28:
                return cream[6]
            if y >= 16 and x >= 18:
                return cream[5]
            return cream[5] if x <= 26 else cream[4]

        # Shallow recessed inner lip shadow right beneath top-left rim
        if (x, y - 3) not in tray_mask and y <= 13:
            return cream[3] if x <= 26 else cream[2]

        # Subtle horizontal pale wood-grain across the flat serving plane
        if y == 14 and 15 <= x <= 23:
            return cream[6]
        if y == 15 and 24 <= x <= 31:
            return cream[4]

        if x <= 23 and y <= 15:
            return cream[6]
        if x <= 31:
            return cream[5]
        return cream[4]

    c.render_region(tray_mask, cream[0], shade_tray)

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-sycamore-corner-shelf", (32, 48), build_sycamore_corner_shelf()),
        ("fa-elven-tulip-sewing-seat", (32, 32), build_tulip_sewing_seat()),
        ("fa-elven-canoe-tea-tray", (48, 32), build_canoe_tea_tray()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()