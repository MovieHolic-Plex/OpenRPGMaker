import math
import os
import pathlib
import random
import sys
from PIL import Image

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
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()

    def set_px(self, x, y, color):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            self.px[ix, iy] = color

    def get_px(self, x, y):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            return self.px[ix, iy]
        return (0, 0, 0, 0)

    def hline(self, x0, x1, y, color):
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(int(x0), int(x1) + 1):
            self.set_px(x, y, color)

    def vline(self, x, y0, y1, color):
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(int(y0), int(y1) + 1):
            self.set_px(x, y, color)

    def rect(self, x0, y0, x1, y1, color):
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(int(y0), int(y1) + 1):
            for x in range(int(x0), int(x1) + 1):
                self.set_px(x, y, color)

    def box(self, x0, y0, x1, y1, color):
        self.hline(x0, x1, y0, color)
        self.hline(x0, x1, y1, color)
        self.vline(x0, y0, y1, color)
        self.vline(x1, y0, y1, color)

    def line(self, x0, y0, x1, y1, color):
        x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set_px(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def fill_ellipse(self, cx, cy, rx, ry, color):
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    self.set_px(x, y, color)

    def fill_poly(self, pts, color):
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            scan_y = y + 0.01
            xs = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= scan_y < y2) or (y2 <= scan_y < y1):
                    t = (scan_y - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[j] - 0.5))
                xb = int(math.floor(xs[j + 1] + 0.5))
                for x in range(xa, xb + 1):
                    self.set_px(x, y, color)


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected size {(expected_w, expected_h)}, got {img.size}")
    px = img.load()
    opaque_count = 0
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def draw_robe_sleeve_chest():
    # 48x32: A low black lacquer chest stands open with a saffron robe folded across
    # the top and its two broad sleeves spilling over opposite corners.
    c = PixelCanvas(48, 32)
    kuro = RAMPS["kuro"]
    aka = RAMPS["aka"]
    orange = RAMPS["orange"]
    yellow = RAMPS["yellow"]
    asphalt = RAMPS["asphalt"]

    # 1. Soft opaque contact shadow under chest and low-hanging sleeves
    c.rect(4, 28, 43, 29, asphalt[1])
    c.rect(6, 27, 41, 29, asphalt[0])
    c.hline(3, 14, 29, asphalt[0])
    c.hline(4, 13, 30, asphalt[1])
    c.rect(34, 26, 44, 27, asphalt[1])

    # 2. Raised open black lacquer lid at the back (y: 2..10, x: 7..40)
    c.rect(7, 2, 40, 10, kuro[0])
    c.hline(8, 39, 3, kuro[3])
    c.hline(9, 25, 3, kuro[4])
    c.hline(11, 18, 3, kuro[6])
    c.hline(19, 23, 3, kuro[5])
    c.vline(8, 4, 9, kuro[3])
    c.vline(9, 4, 9, kuro[1])
    c.vline(38, 4, 9, kuro[1])
    c.vline(39, 4, 9, kuro[2])

    # Vermilion/crimson inner lacquer panel of the open lid
    c.rect(10, 4, 37, 9, aka[2])
    c.hline(10, 37, 4, aka[0])
    c.rect(11, 5, 22, 7, aka[3])
    c.hline(12, 18, 5, aka[4])
    c.hline(13, 16, 6, aka[4])
    c.rect(29, 6, 37, 9, aka[1])
    c.hline(10, 37, 9, aka[0])

    # Gold corner kanagu clasps & hinges on lid
    c.set_px(8, 2, yellow[0])
    c.set_px(8, 3, yellow[5])
    c.set_px(9, 3, yellow[3])
    c.set_px(8, 4, yellow[3])
    c.set_px(39, 2, yellow[0])
    c.set_px(38, 3, yellow[3])
    c.set_px(39, 3, yellow[4])
    c.set_px(39, 4, yellow[2])
    # Hinges
    c.rect(13, 9, 14, 10, yellow[2])
    c.set_px(13, 9, yellow[4])
    c.rect(33, 9, 34, 10, yellow[2])
    c.set_px(33, 9, yellow[3])

    # 3. Chest lower box: 3/4 top plane (y: 10..17, x: 6..41)
    c.rect(6, 10, 41, 17, kuro[0])
    # Back inner rim
    c.hline(7, 40, 10, kuro[2])
    # Left & right lacquer rim walls
    c.rect(7, 11, 8, 16, kuro[4])
    c.vline(7, 11, 14, kuro[6])
    c.vline(7, 15, 16, kuro[5])
    c.rect(39, 11, 40, 16, kuro[2])
    c.vline(40, 13, 16, kuro[1])
    # Open chest interior cavity (visible around the folded robe)
    c.rect(9, 11, 38, 15, aka[1])
    c.hline(9, 38, 11, aka[0])
    c.vline(9, 11, 15, aka[0])
    c.rect(10, 12, 15, 14, aka[2])
    # Front chest rim bevel (top of front wall)
    c.hline(7, 40, 16, kuro[4])
    c.hline(14, 26, 16, kuro[5])
    c.hline(16, 22, 16, kuro[6])
    c.hline(7, 40, 17, kuro[0])

    # 4. Chest front face & low carved bracket feet (y: 18..28, x: 6..41)
    c.rect(6, 18, 41, 26, kuro[0])
    # Bracket feet left & right
    c.rect(6, 26, 12, 28, kuro[0])
    c.rect(7, 26, 11, 27, kuro[2])
    c.rect(35, 26, 41, 28, kuro[0])
    c.rect(36, 26, 40, 27, kuro[1])
    # Front lacquer body shading
    c.rect(7, 18, 40, 25, kuro[1])
    c.hline(7, 30, 18, kuro[3])
    c.hline(31, 40, 18, kuro[2])
    # Glossy lacquer horizontal sheen & subtle recessed molding
    c.hline(8, 38, 20, kuro[2])
    c.hline(15, 28, 20, kuro[3])
    c.hline(16, 21, 21, kuro[2])
    c.rect(33, 21, 40, 25, kuro[0])
    c.rect(34, 19, 39, 23, kuro[1])
    c.hline(7, 40, 25, kuro[2])
    c.hline(28, 40, 25, kuro[1])

    # Gold corner mount on visible front-right foot
    c.rect(38, 25, 41, 28, yellow[0])
    c.rect(39, 26, 40, 27, yellow[3])
    c.set_px(39, 26, yellow[5])
    c.set_px(40, 27, yellow[2])

    # Ornate gold center lock plate (escutcheon) at x: 21..26, y: 17..23
    c.rect(21, 17, 26, 23, yellow[0])
    c.rect(22, 18, 25, 22, yellow[3])
    c.set_px(22, 18, yellow[5])
    c.set_px(23, 18, yellow[4])
    c.set_px(22, 19, yellow[4])
    c.set_px(25, 21, yellow[2])
    c.set_px(25, 22, yellow[1])
    # Latch keyhole & drop pin
    c.rect(23, 20, 24, 21, yellow[0])
    c.set_px(23, 22, yellow[4])

    # 5. Saffron robe folded across the open top of the chest (x: 11..36, y: 8..17)
    # Base mass of folded robe
    c.fill_poly([(13, 8), (33, 8), (36, 12), (35, 17), (12, 17), (11, 12)], orange[0])
    c.fill_poly([(14, 9), (32, 9), (35, 12), (34, 16), (13, 16), (12, 12)], orange[3])

    # Top-most folded cloth layer catching top-left light
    c.hline(15, 31, 9, orange[5])
    c.hline(14, 32, 10, orange[4])
    c.hline(16, 26, 10, orange[5])
    c.hline(14, 33, 11, orange[3])
    # Horizontal fold crease
    c.hline(15, 32, 12, orange[1])
    c.hline(17, 29, 12, orange[2])

    # Middle stacked fold & overlapping monk-robe collar lapel
    c.rect(13, 13, 34, 15, orange[4])
    c.hline(15, 27, 13, orange[5])
    c.hline(14, 33, 16, orange[2])
    c.hline(19, 28, 16, orange[3])
    # Diagonal robe collar crease across the folded torso
    c.line(17, 9, 26, 15, orange[1])
    c.line(18, 9, 27, 15, orange[5])
    c.line(29, 9, 23, 13, orange[1])
    c.line(28, 9, 22, 13, orange[4])

    # 6. Broad Sleeve 1: spilling over the front-left corner (x: 2..16, y: 12..28)
    # Contact shadow cast by left sleeve onto black lacquer front wall
    c.vline(16, 18, 26, kuro[0])
    c.vline(15, 25, 27, kuro[0])

    left_sleeve_poly = [
        (11, 12),
        (16, 13),
        (16, 17),
        (15, 23),
        (13, 28),
        (4, 28),
        (2, 25),
        (2, 18),
        (5, 14),
    ]
    c.fill_poly(left_sleeve_poly, orange[0])
    left_sleeve_inner = [
        (11, 13),
        (15, 14),
        (15, 17),
        (14, 23),
        (12, 27),
        (5, 27),
        (3, 25),
        (3, 18),
        (6, 15),
    ]
    c.fill_poly(left_sleeve_inner, orange[3])

    # Top plane of left sleeve bending forward over the chest corner (y: 13..17)
    c.fill_poly([(10, 13), (15, 13), (14, 17), (5, 17), (7, 14)], orange[4])
    c.hline(8, 14, 14, orange[5])
    c.hline(6, 13, 15, orange[5])
    c.hline(6, 12, 16, orange[4])

    # Vertical hanging pouch pleats on left broad sleeve
    c.line(6, 17, 6, 26, orange[4])
    c.line(5, 18, 5, 25, orange[5])
    c.line(9, 17, 8, 26, orange[2])
    c.line(10, 17, 9, 27, orange[4])
    c.line(13, 17, 11, 26, orange[1])
    c.line(14, 18, 13, 25, orange[2])
    c.hline(5, 12, 27, orange[1])
    c.hline(6, 11, 26, orange[2])

    # Open broad cuff slit on the outer-left edge of left sleeve
    c.vline(3, 19, 25, orange[0])
    c.vline(4, 19, 25, orange[1])
    c.set_px(4, 18, orange[2])

    # Seamless bridge from folded top into left sleeve
    c.rect(11, 12, 15, 15, orange[4])
    c.hline(12, 15, 12, orange[5])
    c.set_px(11, 11, orange[0])

    # 7. Broad Sleeve 2: spilling over the opposite (back-right / right) corner (x: 32..45, y: 10..25)
    # Contact shadow cast onto chest right rim & front-right face
    c.vline(33, 18, 22, kuro[0])
    c.hline(34, 38, 25, kuro[0])

    right_sleeve_poly = [
        (32, 10),
        (39, 10),
        (43, 13),
        (45, 16),
        (45, 23),
        (42, 25),
        (35, 25),
        (34, 19),
        (32, 15),
    ]
    c.fill_poly(right_sleeve_poly, orange[0])
    right_sleeve_inner = [
        (33, 11),
        (39, 11),
        (42, 13),
        (44, 16),
        (44, 22),
        (41, 24),
        (36, 24),
        (35, 19),
        (33, 15),
    ]
    c.fill_poly(right_sleeve_inner, orange[2])

    # Top shoulder of right sleeve spilling across the opposite upper-right corner
    c.fill_poly([(32, 11), (39, 11), (42, 14), (35, 15), (32, 14)], orange[4])
    c.hline(33, 38, 11, orange[5])
    c.hline(34, 40, 12, orange[4])
    c.hline(35, 41, 13, orange[3])

    # Broad hanging rectangular sleeve folds (shaded slightly darker on right side)
    c.line(36, 15, 36, 23, orange[3])
    c.line(37, 15, 37, 23, orange[4])
    c.line(39, 15, 38, 23, orange[1])
    c.line(40, 14, 40, 23, orange[3])
    c.line(41, 15, 41, 23, orange[2])
    c.hline(36, 42, 24, orange[1])

    # Broad open cuff slit on the outer-right edge of right sleeve
    c.vline(43, 16, 22, orange[1])
    c.vline(44, 16, 22, orange[0])
    c.vline(42, 15, 22, orange[3])

    # Clean bridge from folded robe top into right sleeve
    c.rect(31, 11, 35, 14, orange[4])
    c.hline(31, 34, 13, orange[3])
    c.hline(32, 34, 15, orange[2])

    return c.img


def draw_leaf_blade(c, x0, y0, x1, y1, half_w, fol, bright=True):
    dx = x1 - x0
    dy = y1 - y0
    length = math.hypot(dx, dy)
    if length < 1e-5:
        return
    # Normal pointing toward top-left light (-1, -1)
    nx, ny = -dy / length, dx / length
    if nx * (-1.0) + ny * (-1.0) < 0:
        nx, ny = -nx, -ny

    pad = int(math.ceil(half_w + 2))
    xmin = max(0, int(min(x0, x1)) - pad)
    xmax = min(c.w - 1, int(max(x0, x1)) + pad)
    ymin = max(0, int(min(y0, y1)) - pad)
    ymax = min(c.h - 1, int(max(y0, y1)) + pad)

    for py in range(ymin, ymax + 1):
        for px in range(xmin, xmax + 1):
            t = ((px - x0) * dx + (py - y0) * dy) / (length * length)
            if -0.04 <= t <= 1.04:
                tc = max(0.0, min(1.0, t))
                profile = (math.sin(math.pi * tc) ** 0.78) * half_w
                s = (px - x0) * nx + (py - y0) * ny
                if abs(s) <= profile + 0.52:
                    if abs(s) > profile - 0.42 or t < 0.07 or t > 0.92:
                        c.set_px(px, py, fol[0])
                    else:
                        if s >= 0.35:
                            c.set_px(px, py, fol[6] if (bright and t < 0.72) else fol[5])
                        elif s >= -0.2:
                            c.set_px(px, py, fol[4] if bright else fol[3])
                        else:
                            c.set_px(px, py, fol[2] if bright else fol[1])


def draw_crowned_pomegranate_tree():
    # 32x48: A short forked tree in a white square planter bears one oversized red
    # pomegranate between two sprays of leaves, with its pointed crown facing outward.
    rng = random.Random(20261212)
    c = PixelCanvas(32, 48)
    white = RAMPS["white"]
    soil = RAMPS["soil"]
    moss = RAMPS["moss"]
    wood = RAMPS["wood"]
    fol = RAMPS["foliage"]
    red = RAMPS["red"]
    straw = RAMPS["straw"]
    pavement = RAMPS["pavement"]
    asphalt = RAMPS["asphalt"]

    # 1. Soft opaque contact shadow under the square planter
    c.rect(5, 44, 26, 45, pavement[0])
    c.rect(7, 45, 24, 46, pavement[0])
    c.rect(7, 43, 24, 45, asphalt[0])

    # 2. White square planter in strict 3/4 top-down view
    # Top rim plane (y: 29..35, x: 6..25) -> 7px top plane above 9px front body (43%)
    c.rect(6, 29, 25, 35, white[0])
    # Top rim ledges
    c.hline(7, 17, 30, white[5])
    c.hline(18, 24, 30, white[4])
    c.rect(7, 30, 8, 34, white[6])
    c.vline(8, 31, 33, white[5])
    c.rect(23, 30, 24, 34, white[3])
    c.vline(24, 30, 33, white[4])
    c.hline(7, 16, 34, white[6])
    c.hline(17, 22, 34, white[5])
    c.hline(23, 24, 34, white[4])
    # Front thickness of overhanging rim lip at y = 35
    c.hline(7, 17, 35, white[4])
    c.hline(18, 24, 35, white[3])
    c.set_px(6, 35, white[0])
    c.set_px(25, 35, white[0])

    # Dark potting soil inside planter opening (x: 9..22, y: 31..33)
    c.rect(9, 31, 22, 33, soil[1])
    c.hline(9, 22, 31, soil[0])
    for _ in range(10):
        sx = rng.randint(9, 21)
        sy = rng.randint(32, 33)
        c.set_px(sx, sy, soil[2] if sx < 16 else soil[0])
    c.set_px(10, 32, moss[2])
    c.set_px(11, 33, moss[3])
    c.set_px(20, 32, moss[1])
    c.set_px(21, 33, moss[2])

    # Planter square front face (y: 36..44, x: 7..24)
    c.rect(7, 36, 24, 43, white[0])
    # Corner feet at y = 44
    c.rect(7, 43, 11, 44, white[0])
    c.rect(8, 43, 10, 43, white[3])
    c.rect(20, 43, 24, 44, white[0])
    c.rect(21, 43, 23, 43, white[2])
    # Front wall fill & top-left lighting
    c.rect(8, 36, 23, 42, white[4])
    c.hline(8, 16, 36, white[2])
    c.hline(17, 23, 36, white[1])
    c.vline(8, 37, 42, white[6])
    c.vline(9, 37, 42, white[5])
    c.vline(22, 37, 42, white[3])
    c.vline(23, 37, 42, white[2])
    # Recessed square decorative panel on planter front
    c.hline(10, 21, 38, white[2])
    c.vline(10, 38, 41, white[2])
    c.hline(11, 21, 41, white[5])
    c.vline(21, 39, 41, white[5])
    c.rect(11, 39, 20, 40, white[3])
    c.rect(11, 39, 15, 40, white[4])

    # 3. Back upper crown leaves behind stem (subtle dark tuft so tree has 3D depth)
    draw_leaf_blade(c, 15, 8, 11, 2, 1.8, fol, bright=False)
    draw_leaf_blade(c, 16, 8, 20, 2, 1.8, fol, bright=False)
    draw_leaf_blade(c, 15, 7, 15, 1, 1.7, fol, bright=True)

    # 4. Short forked tree trunk & Y-branches (clearly visible above soil & below fruit)
    # Root flare & main short trunk (x: 13..18, y: 23..33)
    trunk_poly = [
        (12, 33),
        (19, 33),
        (18, 29),
        (18, 24),
        (13, 24),
        (13, 29),
    ]
    c.fill_poly(trunk_poly, wood[0])
    c.rect(14, 25, 17, 32, wood[3])
    c.vline(14, 25, 32, wood[5])
    c.vline(15, 26, 32, wood[4])
    c.vline(17, 25, 32, wood[1])
    c.set_px(13, 32, wood[4])
    c.set_px(18, 32, wood[1])
    c.set_px(16, 28, wood[2])
    c.set_px(15, 30, wood[2])

    # Left fork limb (arching up-left from trunk y=25 to (7, 17))
    left_branch = [(14, 26), (16, 24), (10, 17), (7, 18), (12, 25)]
    c.fill_poly(left_branch, wood[0])
    c.line(13, 25, 8, 18, wood[4])
    c.line(14, 25, 9, 18, wood[5])
    c.line(14, 26, 9, 19, wood[2])

    # Right fork limb (arching up-right from trunk y=25 to (24, 17))
    right_branch = [(17, 26), (15, 24), (21, 17), (24, 18), (19, 25)]
    c.fill_poly(right_branch, wood[0])
    c.line(17, 24, 22, 18, wood[4])
    c.line(18, 25, 23, 18, wood[3])
    c.line(18, 26, 23, 19, wood[1])

    # Clean Y-crotch outline at center of fork (x: 15..16, y: 23..24)
    c.set_px(15, 24, wood[0])
    c.set_px(16, 24, wood[0])
    c.set_px(15, 25, wood[4])
    c.set_px(16, 25, wood[2])

    # 5. Two lush sprays of pointed pomegranate leaves (left spray & right spray)
    # Back blades of left spray
    draw_leaf_blade(c, 9, 16, 2, 22, 2.0, fol, bright=False)
    draw_leaf_blade(c, 10, 13, 3, 4, 2.0, fol, bright=False)
    # Foreground sunlit blades of left spray
    draw_leaf_blade(c, 9, 15, 1, 16, 2.2, fol, bright=True)
    draw_leaf_blade(c, 9, 14, 1, 10, 2.3, fol, bright=True)
    draw_leaf_blade(c, 10, 11, 5, 3, 2.0, fol, bright=True)
    draw_leaf_blade(c, 9, 18, 4, 24, 1.8, fol, bright=True)

    # Back blades of right spray
    draw_leaf_blade(c, 22, 16, 29, 22, 2.0, fol, bright=False)
    draw_leaf_blade(c, 21, 13, 28, 4, 2.0, fol, bright=False)
    # Foreground blades of right spray
    draw_leaf_blade(c, 22, 15, 30, 16, 2.2, fol, bright=False)
    draw_leaf_blade(c, 22, 14, 30, 10, 2.3, fol, bright=True)
    draw_leaf_blade(c, 21, 11, 26, 3, 2.0, fol, bright=True)
    draw_leaf_blade(c, 22, 18, 27, 24, 1.8, fol, bright=False)

    # Short woody stem at top of oversized pomegranate
    c.rect(15, 5, 16, 7, wood[0])
    c.set_px(15, 6, wood[4])
    c.set_px(16, 6, wood[2])

    # 6. Oversized red pomegranate right between the two sprays (x: 9..22, y: 7..19)
    cx, cy = 15.5, 13.2
    rx, ry = 6.7, 6.4
    for py in range(6, 21):
        for px in range(8, 24):
            nx = abs(px - cx) / rx
            ny = abs(py - cy) / ry
            # Slightly faceted/shouldered pomegranate superellipse
            dist = (nx ** 2.25 + ny ** 2.25) ** (1.0 / 2.25)
            if dist <= 1.0:
                if dist > 0.84:
                    c.set_px(px, py, red[0])
                else:
                    # Top-left spherical shading
                    lx = (px - 12.2) / 7.5
                    ly = (py - 9.5) / 7.5
                    ld = math.hypot(lx, ly)
                    if ld < 0.32:
                        c.set_px(px, py, red[5])
                    elif ld < 0.62:
                        c.set_px(px, py, red[4])
                    elif ld < 0.98:
                        c.set_px(px, py, red[3])
                    elif ld < 1.28:
                        c.set_px(px, py, red[2])
                    else:
                        c.set_px(px, py, red[1])

    # Extra glossy highlight crescent on top-left shoulder of pomegranate
    c.set_px(12, 8, red[5])
    c.set_px(13, 8, red[5])
    c.set_px(11, 9, red[5])
    c.set_px(12, 9, red[5])
    c.set_px(11, 10, red[4])

    # 7. Pointed calyx crown facing outward (centered on lower-front face x: 11..20, y: 11..20)
    # Map legend: '.' = keep fruit pixel, '0'..'5' = red[0..5], 'S' = golden stamen
    crown_rows = [
        "..0.55.0..",  # y=11: sharp upper crown tooth catching top light
        ".54043043.",  # y=12: upper-left & upper-right outward crown spikes
        "0431001320",  # y=13: flared crown collar around dark recessed blossom cup
        ".030S0020.",  # y=14: dark inner throat + stamen
        "053000S230",  # y=15: mid-left & mid-right pointed spikes + stamen
        ".0310S020.",  # y=16: lower throat + stamen
        ".43211223.",  # y=17: lower-left & lower-right outward crown spikes
        "0320430210",  # y=18: lower spikes + projecting front-center tooth
        ".00.42.00.",  # y=19: lower-front pointed tip jutting outward past rind
        "....00....",  # y=20: crisp red[0] outline on protruding crown point
    ]
    for dy_idx, row in enumerate(crown_rows):
        py = 11 + dy_idx
        for dx_idx, ch in enumerate(row):
            if ch == ".":
                continue
            px = 11 + dx_idx
            if ch == "S":
                c.set_px(px, py, straw[4])
            else:
                c.set_px(px, py, red[int(ch)])

    return c.img


def draw_pearl_oyster_gong():
    # 32x32: A round ivory gong with a raised gold boss sits between the broad
    # upturned halves of a bronze oyster-shell stand.
    c = PixelCanvas(32, 32)
    cha = RAMPS["cha"]
    cream = RAMPS["cream"]
    yellow = RAMPS["yellow"]
    asphalt = RAMPS["asphalt"]

    # 1. Soft opaque contact shadow under the bronze oyster-shell stand
    c.rect(5, 28, 26, 29, asphalt[1])
    c.rect(8, 28, 23, 30, asphalt[1])
    c.rect(7, 27, 24, 29, asphalt[0])

    # 2. Broad upturned halves of the bronze oyster-shell stand (left & right valves)
    # Drawn with scalloped oyster lobes, 3/4 concave inner cup, and radial fluted ribs

    # Left upturned oyster-shell half (x: 1..10, y: 7..26)
    left_lobes = [
        (4.2, 9.2, 2.6, 2.2),
        (4.0, 12.5, 3.2, 2.6),
        (4.5, 16.5, 3.6, 2.8),
        (6.2, 20.5, 3.6, 2.8),
        (8.5, 23.5, 3.2, 2.4),
    ]
    # Right upturned oyster-shell half (x: 21..30, y: 7..26)
    right_lobes = [(31.0 - lx, ly, rx, ry) for (lx, ly, rx, ry) in left_lobes]

    def inside_lobes(px, py, lobes, shrink=0.0):
        for lx, ly, rx, ry in lobes:
            erx = max(0.5, rx - shrink)
            ery = max(0.5, ry - shrink)
            if ((px - lx) / erx) ** 2 + ((py - ly) / ery) ** 2 <= 1.0:
                return True
        return False

    # Paint left upturned bronze shell valve
    for py in range(6, 27):
        for px in range(0, 12):
            if inside_lobes(px, py, left_lobes, 0.0):
                if not inside_lobes(px, py, left_lobes, 0.95):
                    c.set_px(px, py, cha[0])
                else:
                    # Radial angle from hinge (9, 25) for fluted oyster ribs
                    ang = math.atan2(py - 25.0, px - 10.0)
                    rib = math.sin(ang * 9.5)
                    # Outer-left scalloped lip catches top-left light; inner bowl curves deeper
                    if px <= 3 and py <= 15:
                        c.set_px(px, py, cha[6] if rib > 0.0 else cha[5])
                    elif px <= 5 and py <= 11:
                        c.set_px(px, py, cha[7] if rib > 0.2 else cha[6])
                    elif px >= 6 and py <= 20:
                        # 3/4 concave inner shell cup facing slightly right (shaded)
                        c.set_px(px, py, cha[3] if rib > 0.25 else cha[2])
                    else:
                        if rib > 0.35:
                            c.set_px(px, py, cha[5])
                        elif rib > -0.25:
                            c.set_px(px, py, cha[4] if py < 19 else cha[3])
                        else:
                            c.set_px(px, py, cha[2] if py < 21 else cha[1])

    # Specular metallic bronze glints along top-left scalloped crests of left half
    c.set_px(3, 8, cha[7])
    c.set_px(4, 8, cha[7])
    c.set_px(2, 11, cha[7])
    c.set_px(2, 15, cha[6])

    # Paint right upturned bronze shell valve
    for py in range(6, 27):
        for px in range(20, 32):
            if inside_lobes(px, py, right_lobes, 0.0):
                if not inside_lobes(px, py, right_lobes, 0.95):
                    c.set_px(px, py, cha[0])
                else:
                    ang = math.atan2(py - 25.0, 21.0 - px)
                    rib = math.sin(ang * 9.5)
                    # Inner 3/4 concave cup (px: 23..27, py: 8..19) faces top-left light!
                    if px <= 26 and py <= 18:
                        if rib > 0.2:
                            c.set_px(px, py, cha[5] if py < 14 else cha[4])
                        else:
                            c.set_px(px, py, cha[4] if py < 13 else cha[3])
                    elif py <= 10 and px <= 28:
                        c.set_px(px, py, cha[6] if rib > 0.0 else cha[5])
                    else:
                        # Outer right/lower shell wall shaded darker
                        if rib > 0.35:
                            c.set_px(px, py, cha[3])
                        elif rib > -0.2:
                            c.set_px(px, py, cha[2])
                        else:
                            c.set_px(px, py, cha[1])

    # Top-lit inner rim glint on right upturned oyster shell
    c.set_px(27, 8, cha[6])
    c.set_px(28, 11, cha[5])

    # Inner 3/4 concave bronze floor connecting the two shell halves (y: 20..24, x: 9..22)
    c.rect(9, 20, 22, 24, cha[1])
    c.hline(9, 22, 20, cha[0])
    c.hline(10, 21, 21, cha[2])

    # 3. Round ivory gong sitting between the upturned halves (x: 7..24, y: 2..22)
    # 3/4 top cylindrical thickness of the ivory gong (visible curved top edge at y: 2..5)
    gx, gy = 15.5, 13.2
    grx, gry = 8.4, 8.4

    # Draw upper 3/4 rim thickness offset 2px up
    for py in range(2, 14):
        for px in range(7, 25):
            nx = (px - gx) / grx
            ny = (py - (gy - 1.8)) / (gry * 0.94)
            d = math.hypot(nx, ny)
            if d <= 1.0:
                if d > 0.87:
                    c.set_px(px, py, cream[0])
                else:
                    c.set_px(px, py, cream[6] if px < 17 else cream[5])

    # Main circular front face of the round ivory gong (cx=15.5, cy=13.5, r=8.4)
    fcx, fcy = 15.5, 13.5
    for py in range(5, 23):
        for px in range(7, 25):
            nx = (px - fcx) / grx
            ny = (py - fcy) / gry
            d = math.hypot(nx, ny)
            if d <= 1.0:
                if d > 0.88:
                    c.set_px(px, py, cream[0])
                elif 0.72 < d <= 0.88:
                    # Turned outer ivory bevel rim
                    if px + py < 26:
                        c.set_px(px, py, cream[6])
                    elif px + py < 31:
                        c.set_px(px, py, cream[5])
                    else:
                        c.set_px(px, py, cream[3] if px < 21 else cream[2])
                elif 0.63 < d <= 0.72:
                    # Subtle carved concentric groove ring on gong face
                    c.set_px(px, py, cream[3] if (px + py < 29) else cream[1])
                else:
                    # Smooth pearlescent ivory disc interior
                    lx = (px - 11.5) / 10.0
                    ly = (py - 9.5) / 10.0
                    ld = math.hypot(lx, ly)
                    if ld < 0.42:
                        c.set_px(px, py, cream[6])
                    elif ld < 0.78:
                        c.set_px(px, py, cream[5])
                    elif ld < 1.12:
                        c.set_px(px, py, cream[4])
                    else:
                        c.set_px(px, py, cream[3])

    # Crisp 1px top-face boundary sheen where 3/4 top edge meets front gong face
    c.hline(12, 18, 4, cream[6])
    c.hline(10, 12, 5, cream[6])

    # Bronze mounting pins/clasps holding the gong sides to the upturned shell wings
    c.rect(6, 12, 8, 13, cha[0])
    c.set_px(6, 12, cha[6])
    c.set_px(7, 12, cha[5])
    c.set_px(7, 13, cha[3])

    c.rect(23, 12, 25, 13, cha[0])
    c.set_px(24, 12, cha[5])
    c.set_px(25, 12, cha[4])
    c.set_px(24, 13, cha[2])

    # 4. Raised gold boss in the center of the ivory gong (x: 12..19, y: 10..17)
    # Cast shadow from the raised boss onto lower-right ivory gong face
    for sx, sy in [(19, 13), (19, 14), (19, 15), (18, 16), (17, 17), (16, 17), (15, 17)]:
        c.set_px(sx + 1, sy + 1, cream[1])
    c.set_px(19, 17, cream[2])
    c.set_px(14, 18, cream[2])

    bcx, bcy = 15.5, 13.5
    br = 3.85
    for py in range(9, 19):
        for px in range(11, 21):
            d = math.hypot(px - bcx, py - bcy)
            if d <= br:
                if d > br - 0.95:
                    c.set_px(px, py, yellow[0])
                else:
                    lx = (px - 13.6) / 4.2
                    ly = (py - 11.6) / 4.2
                    ld = math.hypot(lx, ly)
                    if ld < 0.34:
                        c.set_px(px, py, yellow[5])
                    elif ld < 0.65:
                        c.set_px(px, py, yellow[4])
                    elif ld < 0.98:
                        c.set_px(px, py, yellow[3])
                    elif ld < 1.25:
                        c.set_px(px, py, yellow[2])
                    else:
                        c.set_px(px, py, yellow[1])

    # Specular gold highlight dot on top-left of raised boss dome
    c.set_px(14, 11, yellow[5])
    c.set_px(13, 12, yellow[5])
    c.set_px(14, 12, yellow[5])
    c.set_px(17, 15, yellow[2])

    # 5. Scalloped bronze oyster hinge base cradling the bottom of the gong (y: 22..28)
    hinge_lobes = [
        (9.5, 25.5, 3.0, 2.5),
        (15.5, 26.0, 4.2, 2.8),
        (21.5, 25.5, 3.0, 2.5),
    ]
    for py in range(22, 30):
        for px in range(6, 26):
            if inside_lobes(px, py, hinge_lobes, 0.0):
                if not inside_lobes(px, py, hinge_lobes, 0.95):
                    c.set_px(px, py, cha[0])
                else:
                    if py <= 24:
                        # Top bevel of scalloped bronze hinge plinth
                        c.set_px(px, py, cha[6] if px < 17 else cha[5])
                    elif py == 25:
                        c.set_px(px, py, cha[5] if px < 16 else cha[4])
                    elif py == 26:
                        c.set_px(px, py, cha[3] if px < 17 else cha[2])
                    else:
                        c.set_px(px, py, cha[1])

    # Deep bronze crease lines separating the 3 scalloped hinge knuckles
    c.vline(12, 24, 27, cha[1])
    c.set_px(12, 23, cha[0])
    c.vline(19, 24, 27, cha[1])
    c.set_px(19, 23, cha[0])
    c.hline(13, 16, 24, cha[6])
    c.set_px(14, 24, cha[7])

    return c.img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-robe-sleeve-chest", 48, 32, draw_robe_sleeve_chest),
        ("fa-temple-crowned-pomegranate-tree", 32, 48, draw_crowned_pomegranate_tree),
        ("fa-temple-pearl-oyster-gong", 32, 32, draw_pearl_oyster_gong),
    ]

    for sprite_id, w, h, builder in sprites:
        img = builder()
        validate_sprite(img, w, h, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()