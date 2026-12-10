import sys
import os
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

PALETTE_RAW = {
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


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def put(self, x, y, col):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            self.px[ix, iy] = col

    def get(self, x, y):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            return self.px[ix, iy]
        return (0, 0, 0, 0)

    def rect(self, x0, y0, x1, y1, fill, outline=None):
        self.draw.rectangle([int(x0), int(y0), int(x1), int(y1)], fill=fill, outline=outline)

    def ellipse(self, x0, y0, x1, y1, fill=None, outline=None):
        self.draw.ellipse([int(x0), int(y0), int(x1), int(y1)], fill=fill, outline=outline)

    def poly(self, pts, fill=None, outline=None):
        ipts = [(int(px), int(py)) for px, py in pts]
        self.draw.polygon(ipts, fill=fill, outline=outline)

    def line(self, x0, y0, x1, y1, col):
        self.draw.line([int(x0), int(y0), int(x1), int(y1)], fill=col)

    def hline(self, x0, x1, y, col):
        iy = int(y)
        for x in range(int(min(x0, x1)), int(max(x0, x1)) + 1):
            self.put(x, iy, col)

    def vline(self, x, y0, y1, col):
        ix = int(x)
        for y in range(int(min(y0, y1)), int(max(y0, y1)) + 1):
            self.put(ix, y, col)

    def disc(self, cx, cy, r, col):
        r2 = r * r
        for y in range(int(cy - r - 1), int(cy + r + 2)):
            for x in range(int(cx - r - 1), int(cx + r + 2)):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.put(x, y, col)


def validate_image(img, name):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: invalid RGB {(r, g, b)} at ({x},{y})")


# ---------------------------------------------------------------------------
# Sprite 1: fa-wizard-slipper-bench (48x32)
# Giant plum slipper resting on a thick gold sole, cushioned opening for seat,
# tall curled toe forming the backrest. Strict 3/4 top-down view.
# ---------------------------------------------------------------------------
def make_wizard_slipper_bench():
    c = Canvas(48, 32)
    plum = PAL["pink"]       # [0..5] dark plum (#3c1c38) -> light rose-plum
    gold = PAL["yellow"]     # [0..5] dark bronze-gold -> bright gold
    cush = PAL["cream"]      # [0..6] plush cream-gold seat cushion
    shad = PAL["asphalt"]    # [0..5] opaque ground contact shadow

    # 1. Soft opaque contact shadow on ground under sole
    c.ellipse(3, 24, 44, 30, fill=shad[1])
    c.ellipse(5, 25, 43, 30, fill=shad[0])
    c.ellipse(1, 22, 18, 28, fill=shad[1])

    # 2. Thick gold sole (3/4 top-down: visible welt top rim + 4px front thickness)
    for y in range(21, 29):
        for x in range(5, 44):
            nx = (x - 25) / 19.0
            ny = (y - 24.5) / 4.2
            if x < 18:
                ny = (y - (24.0 - (18 - x) * 0.14)) / 3.8
            if nx * nx + ny * ny <= 1.0:
                if y >= 27:
                    col = gold[0]
                elif y == 26:
                    col = gold[1] if x > 24 else gold[2]
                elif y == 25:
                    col = gold[2] if x > 28 else gold[3]
                else:
                    col = gold[3] if x > 30 else gold[4]
                c.put(x, y, col)

    # Top welt rim of gold sole (visible 3/4 top plane around slipper body)
    for y in range(16, 25):
        for x in range(5, 44):
            nx = (x - 25) / 19.0
            ny = (y - 20.5) / 4.2
            if x < 18:
                ny = (y - (20.0 - (18 - x) * 0.14)) / 3.8
            if nx * nx + ny * ny <= 1.0:
                col = gold[4] if (x + y < 44) else gold[3]
                if y <= 17 and x < 34:
                    col = gold[5]
                c.put(x, y, col)

    # Outline gold sole cleanly with gold[0]
    sole_mask = set()
    for y in range(15, 30):
        for x in range(4, 45):
            if c.get(x, y)[3] == 255 and c.get(x, y) in gold:
                sole_mask.add((x, y))
    for (x, y) in list(sole_mask):
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in sole_mask:
                c.put(x, y, gold[0])
                break

    # Carved gold studs / welt stitch details along front of sole
    for sx in range(11, 40, 4):
        sy = 25 if sx >= 18 else 24
        if c.get(sx, sy) in gold:
            c.put(sx, sy, gold[5])
            c.put(sx + 1, sy, gold[1])

    # 3. Giant Plum Slipper Body (plump vamp on left, low heel cup on right, wide open seat)
    body_mask = set()
    for y in range(10, 25):
        for x in range(6, 43):
            nx = (x - 24.5) / 17.8
            ny = (y - 18.2) / 5.6
            if x < 18:
                ny = (y - (17.2 - (18 - x) * 0.25)) / 5.4
            if nx * nx + ny * ny <= 1.0:
                body_mask.add((x, y))

    # Tall curled wizard toe backrest on the left (x=2..16, y=1..19)
    toe_centers = [
        (13.5, 16.5, 5.4),
        (11.0, 14.5, 5.0),
        (8.8,  12.2, 4.5),
        (7.2,  9.6,  4.0),
        (6.6,  7.2,  3.4),
        (7.4,  5.0,  2.9),
        (9.2,  3.6,  2.4),
        (11.4, 3.2,  2.0),
        (13.2, 3.8,  1.7),
        (14.3, 5.0,  1.4),
        (13.8, 6.2,  1.1),
    ]
    for cx, cy, r in toe_centers:
        r2 = r * r
        for y in range(int(cy - r - 1), int(cy + r + 2)):
            for x in range(int(cx - r - 1), int(cx + r + 2)):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    if 0 <= x < 48 and 0 <= y < 32:
                        body_mask.add((x, y))

    # Shade plum slipper body (rich deep plum shades [1..3], top-left crest highlights [4])
    for (x, y) in body_mask:
        ys = [yy for (xx, yy) in body_mask if xx == x]
        ymin, ymax = min(ys), max(ys)
        span = max(1, ymax - ymin)
        t = (y - ymin) / span

        if x < 15 and y < 13:
            if t < 0.26 and x < 13:
                col = plum[3] if x < 10 else plum[2]
            elif t < 0.58:
                col = plum[2]
            else:
                col = plum[1]
            if (x in (5, 6, 7) and 4 <= y <= 9) or (7 <= x <= 11 and y in (2, 3)):
                col = plum[3]
        else:
            if t < 0.28:
                col = plum[3] if x < 26 else plum[2]
            elif t < 0.62:
                col = plum[2]
            else:
                col = plum[1]
        c.put(x, y, col)

    # Outline plum body with darkest plum shade plum[0]
    for (x, y) in body_mask:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in body_mask:
                c.put(x, y, plum[0])
                break

    # Gold pom-pom / bell finial at the curled toe tip (x=13..15, y=6..8)
    c.rect(13, 6, 15, 8, fill=gold[3])
    c.put(13, 6, gold[5])
    c.put(14, 6, gold[4])
    c.put(15, 8, gold[0])
    c.put(13, 8, gold[1])
    c.put(15, 6, gold[1])

    # Decorative gold star embroidery motifs on the plum vamp & backrest
    c.put(14, 15, gold[5])
    c.put(13, 15, gold[4])
    c.put(15, 15, gold[3])
    c.put(14, 14, gold[4])
    c.put(14, 16, gold[3])

    c.put(8, 10, gold[5])
    c.put(7, 10, gold[3])
    c.put(9, 10, gold[3])
    c.put(8, 9, gold[4])
    c.put(8, 11, gold[2])

    # 4. Cushioned Seat Opening (3/4 top-plane ellipse occupying x=17..40, y=11..19)
    collar_pts = set()
    inner_pts = set()
    for y in range(11, 21):
        for x in range(16, 42):
            nx = (x - 29.0) / 11.8
            ny = (y - 15.5) / 4.2
            if nx * nx + ny * ny <= 1.0:
                collar_pts.add((x, y))
            if ((x - 29.0) / 9.8) ** 2 + ((y - 15.7) / 3.1) ** 2 <= 1.0:
                inner_pts.add((x, y))

    # Rolled plum velvet collar rim around cushion
    for (x, y) in collar_pts - inner_pts:
        if y <= 13:
            col = plum[3] if x < 34 else plum[2]
        elif y <= 17:
            col = plum[4] if x < 24 else plum[3]
        else:
            col = plum[2] if x < 30 else plum[1]
        c.put(x, y, col)

    for (x, y) in collar_pts:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in collar_pts:
                if y >= 18:
                    c.put(x, y, plum[1])
                elif y <= 12:
                    c.put(x, y, plum[0])
                break

    # Tufted cream-gold seat cushion inside the opening (clear 3/4 top plane)
    for (x, y) in inner_pts:
        if y == 13:
            col = cush[2]
        elif y == 14:
            col = cush[4] if 20 <= x <= 35 else cush[3]
        elif y in (15, 16):
            col = cush[5] if 20 <= x <= 34 else cush[4]
        elif y == 17:
            col = cush[4] if 21 <= x <= 33 else cush[3]
        else:
            col = cush[2]
        if x <= 20:
            col = cush[2] if y <= 15 else cush[3]
        c.put(x, y, col)

    for (x, y) in inner_pts:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in inner_pts:
                c.put(x, y, cush[0])
                break

    # Two diamond tuft buttons on the seat cushion
    for bx in (25, 32):
        by = 15
        c.put(bx, by, gold[2])
        c.put(bx - 1, by, cush[3])
        c.put(bx + 1, by, cush[3])
        c.put(bx, by + 1, cush[6])
        c.put(bx - 2, by - 1, cush[5])
        c.put(bx + 2, by - 1, cush[4])

    # Small specular velvet highlights on plum curl & vamp
    for hx, hy in [(7, 6), (7, 7), (8, 4), (9, 3), (12, 13), (13, 13)]:
        c.put(hx, hy, plum[4])
    c.put(22, 20, plum[3])
    c.put(23, 20, plum[3])

    return c.img


# ---------------------------------------------------------------------------
# Sprite 2: fa-enchanted-scissors-statue (32x48)
# Bronze statue of open tailor's shears standing blade tips down on a square
# plinth, with two large empty finger loops above a silver pivot.
# Strict 3/4 top-down view.
# ---------------------------------------------------------------------------
def make_enchanted_scissors_statue():
    c = Canvas(32, 48)
    stone = PAL["stone"]         # [0..6] carved square plinth
    bronze = PAL["floorwood"]    # [0..5] antique bronze-gold ramp
    brz_hi = PAL["yellow"]       # [4..5] specular bronze gleams
    silver = PAL["steel"]        # [0..6] silver pivot boss
    shad = PAL["asphalt"]        # [0..5] opaque contact shadow

    # 1. Ground contact shadow under square plinth
    c.ellipse(3, 41, 28, 46, fill=shad[1])
    c.ellipse(5, 42, 26, 46, fill=shad[0])

    # 2. Square Stone Plinth in strict 3/4 top-down view (top plane + front face)
    # Stepped lower base molding (x=5..26, y=39..44)
    c.rect(5, 39, 26, 44, fill=stone[2], outline=stone[0])
    c.hline(6, 25, 39, stone[5])
    c.hline(6, 25, 40, stone[4])
    c.hline(6, 25, 41, stone[3])
    c.hline(6, 25, 42, stone[2])
    c.hline(6, 25, 43, stone[1])
    for y in range(40, 44):
        for x in range(21, 26):
            c.put(x, y, stone[1] if y >= 42 else stone[2])

    # Upper square plinth block: visible top plane (y=31..36) + front face (y=36..40)
    c.rect(6, 31, 25, 36, fill=stone[5], outline=stone[0])
    c.rect(7, 32, 24, 35, fill=stone[5])
    c.hline(7, 23, 32, stone[6])
    c.vline(7, 32, 35, stone[6])
    c.hline(7, 24, 35, stone[4])

    c.rect(6, 36, 25, 40, fill=stone[3], outline=stone[0])
    c.hline(7, 24, 36, stone[6])
    c.hline(7, 24, 37, stone[3])
    c.hline(7, 24, 38, stone[2])
    c.hline(7, 24, 39, stone[2])

    # Recessed bronze plaque on plinth front face
    c.rect(11, 37, 20, 39, fill=stone[1])
    c.hline(12, 19, 38, bronze[3])
    c.put(12, 38, bronze[4])
    c.put(19, 38, bronze[1])

    # Anchor sockets & cast shadows where the two open blade tips stand on the plinth top plane
    c.ellipse(8, 33, 13, 35, fill=stone[2])
    c.ellipse(18, 33, 23, 35, fill=stone[2])
    c.line(11, 34, 15, 35, stone[3])
    c.line(21, 34, 24, 35, stone[3])

    # 3. Open Tailor's Shears Statue (Bronze blades standing tip-down + shanks)
    blade_left = set()
    blade_right = set()

    pts_bl = [(9, 34), (11, 34), (17, 23), (17, 20), (13, 21), (9, 32)]
    tmp = Canvas(32, 48)
    tmp.poly(pts_bl, fill=(255, 255, 255, 255))
    for y in range(19, 36):
        for x in range(7, 20):
            if tmp.get(x, y)[3] == 255:
                blade_left.add((x, y))

    pts_br = [(20, 34), (22, 34), (22, 32), (18, 21), (14, 20), (14, 23)]
    tmp2 = Canvas(32, 48)
    tmp2.poly(pts_br, fill=(255, 255, 255, 255))
    for y in range(19, 36):
        for x in range(12, 25):
            if tmp2.get(x, y)[3] == 255:
                blade_right.add((x, y))

    # Shade Left Blade
    for (x, y) in sorted(blade_left):
        xs = [xx for (xx, yy) in blade_left if yy == y]
        xmin, xmax = min(xs), max(xs)
        if x == xmin or x == xmax or y == 34:
            col = bronze[0]
        elif x == xmin + 1:
            col = bronze[4] if y < 30 else bronze[3]
        elif x == xmax - 1:
            col = brz_hi[4] if y < 31 else bronze[4]
        else:
            col = bronze[3] if y < 29 else bronze[2]
        c.put(x, y, col)

    # Shade Right Blade
    for (x, y) in sorted(blade_right):
        xs = [xx for (xx, yy) in blade_right if yy == y]
        xmin, xmax = min(xs), max(xs)
        if x == xmin or x == xmax or y == 34:
            col = bronze[0]
        elif x == xmin + 1:
            col = brz_hi[5] if y < 29 else brz_hi[4]
        elif x == xmax - 1:
            col = bronze[1]
        else:
            col = bronze[3] if x <= (xmin + xmax) // 2 else bronze[2]
        c.put(x, y, col)

    # Shanks connecting pivot up to the two large finger loops
    shank_pts = set()
    tmp3 = Canvas(32, 48)
    tmp3.poly([(10, 15), (13, 15), (16, 20), (13, 21)], fill=(255, 255, 255, 255))
    tmp3.poly([(18, 15), (21, 15), (18, 21), (15, 20)], fill=(255, 255, 255, 255))
    for y in range(14, 22):
        for x in range(8, 24):
            if tmp3.get(x, y)[3] == 255:
                shank_pts.add((x, y))

    for (x, y) in shank_pts:
        is_edge = any((x + dx, y + dy) not in shank_pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            c.put(x, y, bronze[0])
        else:
            c.put(x, y, bronze[4] if x < 16 else bronze[3])

    # 4. Two Large Empty Finger Loops above the pivot
    def draw_shear_loop(cx, cy, is_right=False):
        ring_pts = set()
        hole_pts = set()
        for y in range(2, 19):
            for x in range(1, 31):
                tilt = (y - cy) * (0.16 if not is_right else -0.16)
                dx = x - (cx + tilt)
                dy = y - cy
                d_out = (dx / 5.7) ** 2 + (dy / 7.2) ** 2
                d_in = (dx / 2.8) ** 2 + ((dy - 0.3) / 4.1) ** 2
                if d_out <= 1.0:
                    if d_in < 1.0:
                        hole_pts.add((x, y))
                    else:
                        ring_pts.add((x, y))

        if is_right:
            for sx, sy in [(28, 6), (29, 5), (29, 6), (30, 4), (30, 5), (28, 7)]:
                ring_pts.add((sx, sy))
        else:
            for sx, sy in [(3, 6), (2, 5), (2, 6), (1, 4), (1, 5), (3, 7)]:
                ring_pts.add((sx, sy))

        # Keep interior of each finger loop strictly empty (alpha = 0)
        for (x, y) in hole_pts:
            c.put(x, y, (0, 0, 0, 0))

        for (x, y) in ring_pts:
            is_outer_edge = any(
                (x + dx, y + dy) not in ring_pts and (x + dx, y + dy) not in hole_pts
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            is_inner_edge = any(
                (x + dx, y + dy) in hole_pts
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_outer_edge or is_inner_edge:
                c.put(x, y, bronze[0])
            else:
                if y <= cy - 3:
                    col = brz_hi[4] if x <= cx + 1 else bronze[4]
                elif y <= cy + 1:
                    col = bronze[4] if x < cx else bronze[3]
                elif y <= cy + 4:
                    col = bronze[3] if x < cx else bronze[2]
                else:
                    col = bronze[2] if x < cx else bronze[1]
                c.put(x, y, col)

        for (x, y) in ring_pts:
            if c.get(x, y) != bronze[0]:
                if y in (3, 4) and abs(x - cx) <= 2.5:
                    c.put(x, y, brz_hi[5])
                elif y in (14, 15) and abs(x - cx) <= 2.2:
                    c.put(x, y, bronze[5])

    draw_shear_loop(8.5, 9.8, is_right=False)
    draw_shear_loop(22.5, 9.8, is_right=True)

    for x in (11, 12):
        c.put(x, 16, bronze[4])
        c.put(x, 17, bronze[3])
    for x in (19, 20):
        c.put(x, 16, bronze[3])
        c.put(x, 17, bronze[2])

    # 5. Prominent Silver Pivot Boss at intersection (x=13..18, y=20..23)
    pivot_pts = [
        (14, 20), (15, 20), (16, 20), (17, 20),
        (13, 21), (14, 21), (15, 21), (16, 21), (17, 21), (18, 21),
        (13, 22), (14, 22), (15, 22), (16, 22), (17, 22), (18, 22),
        (14, 23), (15, 23), (16, 23), (17, 23),
    ]
    pivot_set = set(pivot_pts)
    for (x, y) in pivot_pts:
        edge = any((x + dx, y + dy) not in pivot_set for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        c.put(x, y, silver[0] if edge else silver[4])

    c.put(14, 21, silver[6])
    c.put(15, 21, silver[6])
    c.put(16, 21, silver[5])
    c.put(14, 22, silver[5])
    c.put(15, 22, silver[3])
    c.put(16, 22, silver[2])
    c.put(17, 22, silver[3])

    c.put(10, 33, bronze[4])
    c.put(21, 33, bronze[3])

    return c.img


# ---------------------------------------------------------------------------
# Sprite 3: fa-starfruit-spell-bough (32x48)
# A forked sapling in a navy tub bends under two large golden five-pointed
# fruits that project beyond its sparse green crown.
# Strict 3/4 top-down view.
# ---------------------------------------------------------------------------
def make_starfruit_spell_bough():
    c = Canvas(32, 48)
    navy = PAL["navy"]       # [0..5] navy planter tub
    gold = PAL["yellow"]     # [0..5] large golden five-pointed starfruits
    wood = PAL["wood"]       # [0..6] forked bending sapling trunk/boughs
    soil = PAL["soil"]       # [0..5] rich dark soil in tub top plane
    leaf = PAL["foliage"]    # [0..6] sparse green crown leaves
    shad = PAL["asphalt"]    # [0..5] opaque contact shadow

    # 1. Ground contact shadow under navy tub
    c.ellipse(5, 42, 27, 46, fill=shad[1])
    c.ellipse(7, 43, 26, 46, fill=shad[0])

    # 2. Navy Planter Tub in strict 3/4 top-down view (oval soil top plane + front body)
    tub_pts = set()
    for y in range(33, 46):
        t = (y - 33) / 12.0
        half_w = 8.6 - t * 1.8
        cx = 15.5
        for x in range(6, 26):
            dx = abs(x - cx)
            curve_y = 43.2 + math.sqrt(max(0.0, 1.0 - (dx / 7.2) ** 2)) * 1.8
            if dx <= half_w and y <= curve_y:
                tub_pts.add((x, y))

    for (x, y) in tub_pts:
        nx = (x - 15.5) / 8.5
        if nx < -0.55:
            idx = 3
        elif nx < -0.10:
            idx = 4
        elif nx < 0.35:
            idx = 3
        elif nx < 0.70:
            idx = 2
        else:
            idx = 1

        if x in (11, 16, 20) and 36 <= y <= 43:
            idx = max(1, idx - 1)

        if y == 38 or y == 42:
            if nx < -0.10:
                idx = 5
            elif nx < 0.45:
                idx = 4
            else:
                idx = 2
        c.put(x, y, navy[idx])

    for (x, y) in tub_pts:
        if any((x + dx, y + dy) not in tub_pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
            c.put(x, y, navy[0])

    # Top plane of tub: thick navy rim ellipse + visible dark soil bed inside
    rim_pts = set()
    soil_pts = set()
    for y in range(30, 38):
        for x in range(6, 26):
            d_rim = ((x - 15.5) / 9.2) ** 2 + ((y - 33.5) / 3.2) ** 2
            d_soil = ((x - 15.5) / 7.2) ** 2 + ((y - 33.6) / 2.0) ** 2
            if d_rim <= 1.0:
                rim_pts.add((x, y))
            if d_soil <= 1.0:
                soil_pts.add((x, y))

    for (x, y) in rim_pts - soil_pts:
        if y <= 32:
            col = navy[4] if x < 18 else navy[3]
        elif y <= 34:
            col = navy[5] if x < 16 else navy[4]
        else:
            col = navy[4] if x < 17 else navy[3]
        c.put(x, y, col)

    for (x, y) in rim_pts:
        if any((x + dx, y + dy) not in rim_pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
            c.put(x, y, navy[0])

    for (x, y) in soil_pts:
        if y <= 32:
            col = soil[1]
        elif (x + y) % 3 == 0:
            col = soil[3] if x < 16 else soil[2]
        else:
            col = soil[2] if x < 18 else soil[1]
        c.put(x, y, col)

    for (x, y) in soil_pts:
        if any((x + dx, y + dy) not in soil_pts for dx, dy in ((0, -1), (-1, 0), (1, 0))):
            if y <= 33:
                c.put(x, y, soil[0])

    # 3. Back-layer Sparse Green Crown Leaves
    def draw_leaf_cluster(cx, cy, pts_rel, bright_bias=0):
        lset = {(cx + dx, cy + dy) for dx, dy in pts_rel if 0 <= cx + dx < 32 and 0 <= cy + dy < 48}
        for (x, y) in lset:
            edge = any((x + dx, y + dy) not in lset for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if edge:
                if (x - 1, y) not in lset and (x, y - 1) not in lset:
                    c.put(x, y, leaf[1])
                else:
                    c.put(x, y, leaf[0])
            else:
                idx = 4 + bright_bias
                if y > cy:
                    idx -= 1
                if x > cx:
                    idx -= 1
                idx = max(2, min(6, idx))
                c.put(x, y, leaf[idx])

    tuft_a = [
        (-2, -1), (-1, -2), (0, -2), (1, -2), (2, -1),
        (-3, 0), (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0), (3, 0),
        (-2, 1), (-1, 1), (0, 1), (1, 1), (2, 1),
        (-1, 2), (0, 2), (1, 2),
    ]
    draw_leaf_cluster(14, 7, tuft_a, bright_bias=1)
    draw_leaf_cluster(10, 10, tuft_a, bright_bias=1)
    draw_leaf_cluster(19, 12, tuft_a, bright_bias=0)

    small_tuft = [
        (-1, -1), (0, -1), (1, -1),
        (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0),
        (-1, 1), (0, 1), (1, 1),
    ]
    draw_leaf_cluster(15, 15, small_tuft, bright_bias=0)

    # 4. Forked Sapling Trunk & Drooping Boughs
    trunk_pts = set()

    def add_seg(x0, y0, x1, y1, r0, r1):
        steps = int(math.ceil(max(abs(x1 - x0), abs(y1 - y0), 1.0) * 4))
        for i in range(steps + 1):
            t = i / steps
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t
            r = r0 + (r1 - r0) * t
            r2 = r * r
            for py in range(int(math.floor(y - r - 1)), int(math.ceil(y + r + 1)) + 1):
                for px in range(int(math.floor(x - r - 1)), int(math.ceil(x + r + 1)) + 1):
                    if 0 <= px < 32 and 0 <= py < 48:
                        if (px - x) ** 2 + (py - y) ** 2 <= r2:
                            trunk_pts.add((px, py))

    # Main sapling stem rising out of soil bed to fork
    add_seg(15.5, 34.0, 16.0, 28.0, 2.1, 1.8)
    add_seg(16.0, 28.0, 15.0, 21.0, 1.8, 1.6)
    add_seg(15.0, 21.0, 14.8, 17.5, 1.6, 1.4)

    # Left forked bough arching out and bending sharply down under heavy left starfruit
    add_seg(14.8, 18.5, 12.0, 13.0, 1.3, 1.1)
    add_seg(12.0, 13.0, 8.2, 12.2, 1.1, 0.9)
    add_seg(8.2, 12.2, 6.3, 15.5, 0.9, 0.8)

    # Right forked bough arching out and bending heavily down under heavy right starfruit
    add_seg(15.2, 19.0, 18.5, 14.2, 1.3, 1.1)
    add_seg(18.5, 14.2, 22.8, 14.5, 1.1, 0.9)
    add_seg(22.8, 14.5, 24.7, 18.5, 0.9, 0.8)

    # Top central twig shooting into upper leaf tuft
    add_seg(14.5, 17.5, 14.0, 9.5, 1.0, 0.6)

    for (x, y) in trunk_pts:
        edge = any((x + dx, y + dy) not in trunk_pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if edge:
            c.put(x, y, wood[0])
        else:
            left_open = (x - 2, y) not in trunk_pts
            if left_open:
                col = wood[5] if y < 24 else wood[4]
            else:
                col = wood[3] if (x + y) % 2 == 0 else wood[2]
            c.put(x, y, col)

    c.put(15, 33, wood[4])
    c.put(16, 33, wood[3])
    c.put(14, 34, soil[1])
    c.put(18, 34, soil[0])

    # Foreground sparse leaves overlapping branch fork
    fg_leaf_1 = [(-1, -1), (0, -1), (1, -1), (-2, 0), (-1, 0), (0, 0), (1, 0), (-1, 1), (0, 1)]
    draw_leaf_cluster(13, 11, fg_leaf_1, bright_bias=2)
    draw_leaf_cluster(18, 10, fg_leaf_1, bright_bias=1)
    for lx, ly in [(13, 6), (14, 6), (9, 9), (12, 10), (18, 9)]:
        if c.get(lx, ly) in leaf:
            c.put(lx, ly, leaf[6])

    # 5. Two Large Golden Five-Pointed Starfruits projecting beyond the sparse green crown
    def draw_golden_starfruit(cx, cy, radius_outer, radius_inner, rot_deg):
        star_pts = set()
        poly_verts = []
        for i in range(10):
            ang = math.radians(rot_deg + i * 36.0)
            r = radius_outer if i % 2 == 0 else radius_inner
            vx = cx + math.cos(ang) * r
            vy = cy + math.sin(ang) * (r * 1.04)
            poly_verts.append((vx, vy))

        tmp_s = Canvas(32, 48)
        tmp_s.poly([(int(round(vx)), int(round(vy))) for vx, vy in poly_verts], fill=(255, 255, 255, 255))
        for i in range(10):
            x0, y0 = int(round(poly_verts[i][0])), int(round(poly_verts[i][1]))
            x1, y1 = int(round(poly_verts[(i + 1) % 10][0])), int(round(poly_verts[(i + 1) % 10][1]))
            tmp_s.line(x0, y0, x1, y1, (255, 255, 255, 255))

        y_lo = max(0, int(math.floor(cy - radius_outer - 3)))
        y_hi = min(48, int(math.ceil(cy + radius_outer + 4)))
        x_lo = max(0, int(math.floor(cx - radius_outer - 3)))
        x_hi = min(32, int(math.ceil(cx + radius_outer + 4)))
        for y in range(y_lo, y_hi):
            for x in range(x_lo, x_hi):
                if tmp_s.get(x, y)[3] == 255:
                    star_pts.add((x, y))

        for (x, y) in star_pts:
            edge = any((x + dx, y + dy) not in star_pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if edge:
                c.put(x, y, gold[0])
            else:
                dx = x - cx
                dy = y - cy
                light = (-dx * 0.7 - dy * 0.85) / max(1.0, radius_outer)
                dist = math.hypot(dx, dy) / max(1.0, radius_outer)
                if light > 0.30:
                    col = gold[5]
                elif light > -0.05:
                    col = gold[4]
                elif light > -0.38:
                    col = gold[3]
                else:
                    col = gold[2] if dist < 0.7 else gold[1]
                c.put(x, y, col)

        icx, icy = int(round(cx)), int(round(cy))
        c.put(icx, icy, gold[5])
        c.put(icx - 1, icy - 1, gold[5])
        c.put(icx, icy - 1, gold[5])
        c.put(icx - 1, icy, gold[4])
        c.put(icx + 1, icy + 1, gold[2])

        cap_y = int(round(cy - radius_inner - 2))
        c.put(icx, cap_y, leaf[3])
        c.put(icx - 1, cap_y, leaf[4])
        c.put(icx + 1, cap_y, leaf[1])

    # Left large golden 5-pointed starfruit (projects far left beyond crown: x=1..12)
    draw_golden_starfruit(6.3, 19.8, radius_outer=5.6, radius_inner=2.5, rot_deg=-90)

    # Right large golden 5-pointed starfruit (projects far right beyond crown: x=19..30)
    draw_golden_starfruit(24.7, 22.8, radius_outer=5.6, radius_inner=2.5, rot_deg=-84)

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-wizard-slipper-bench": (make_wizard_slipper_bench(), (48, 32)),
        "fa-enchanted-scissors-statue": (make_enchanted_scissors_statue(), (32, 48)),
        "fa-starfruit-spell-bough": (make_starfruit_spell_bough(), (32, 48)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA":
            raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()