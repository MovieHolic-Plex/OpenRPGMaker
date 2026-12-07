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


def hex_to_rgba(hex_str, alpha=255):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


def col(ramp, idx):
    return hex_to_rgba(PALETTE[ramp][idx], 255)


VALID_RGBS = {
    (int(h.lstrip("#")[0:2], 16), int(h.lstrip("#")[2:4], 16), int(h.lstrip("#")[4:6], 16))
    for shades in PALETTE.values()
    for h in shades
}


class Layer:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.px = [[None for _ in range(w)] for _ in range(h)]

    def set(self, x, y, rgba):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = rgba

    def hline(self, x1, x2, y, rgba):
        if 0 <= y < self.h:
            lo, hi = min(x1, x2), max(x1, x2)
            for x in range(max(0, lo), min(self.w - 1, hi) + 1):
                self.px[y][x] = rgba

    def vline(self, x, y1, y2, rgba):
        if 0 <= x < self.w:
            lo, hi = min(y1, y2), max(y1, y2)
            for y in range(max(0, lo), min(self.h - 1, hi) + 1):
                self.px[y][x] = rgba

    def rect(self, x1, y1, x2, y2, rgba):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.hline(x1, x2, y, rgba)

    def line(self, x0, y0, x1, y1, rgba):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, rgba)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def outline_4way(self, outline_rgba):
        to_add = []
        for y in range(self.h):
            for x in range(self.w):
                if self.px[y][x] is None:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and self.px[ny][nx] is not None:
                            to_add.append((x, y))
                            break
        for x, y in to_add:
            self.px[y][x] = outline_rgba

    def stamp_grid(self, ox, oy, grid, cmap):
        for dy, row in enumerate(grid):
            for dx, token in enumerate(row):
                if token != "." and token in cmap:
                    self.set(ox + dx, oy + dy, cmap[token])

    def blit_onto(self, target):
        for y in range(min(self.h, target.h)):
            for x in range(min(self.w, target.w)):
                c = self.px[y][x]
                if c is not None:
                    target.px[y][x] = c

    def to_image(self):
        img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        for y in range(self.h):
            for x in range(self.w):
                c = self.px[y][x]
                if c is not None:
                    draw.point((x, y), fill=c)
        return img


def make_spiky_silver_leaf(w, h, x0, y0, x1, y1, width_px, shade_bias=0):
    lyr = Layer(w, h)
    vx = x1 - x0
    vy = y1 - y0
    length = math.hypot(vx, vy)
    if length == 0:
        return lyr
    ux, uy = vx / length, vy / length
    # Perpendicular vector pointing toward upper-left when possible
    px, py = -uy, ux
    if px + py > 0:
        px, py = -px, -py

    c_rib_bright = col("coolwhite", 4)
    c_rib_mid = col("steel", 6)
    c_lit_hi = col("midori", 7)
    c_lit = col("steel", 5)
    c_mid = col("midori", 6)
    c_shd = col("steel", 4)
    c_deep = col("midori", 3)

    steps = int(length * 2) + 2
    for i in range(steps + 1):
        t = i / steps
        cx = x0 + vx * t
        cy = y0 + vy * t
        # Pinnatifid spiky cardoon profile along the leaf blade
        envelope = math.sin(math.pi * (0.12 + 0.88 * t))
        tooth = 0.65 + 0.45 * abs(math.sin(t * math.pi * 3.2))
        half_w = max(0.5, width_px * envelope * tooth * (1.0 - 0.35 * t))

        span = int(math.ceil(half_w)) + 1
        for d_int in range(-span, span + 1):
            d = d_int * 0.6
            if abs(d) <= half_w:
                lx = int(round(cx + px * d))
                ly = int(round(cy + py * d))
                # Clamp 1px inside canvas so 4-way outline never clips
                lx = max(1, min(w - 2, lx))
                ly = max(1, min(h - 2, ly))

                if abs(d) <= 0.45:
                    c = c_rib_bright if (t > 0.25 and shade_bias >= 0) else c_rib_mid
                elif d > 0:
                    if shade_bias > 0 and t > 0.35:
                        c = c_lit_hi if abs(d) > half_w * 0.55 else c_lit
                    else:
                        c = c_lit if shade_bias >= 0 else c_mid
                else:
                    if t < 0.28 or shade_bias < 0:
                        c = c_deep if abs(d) > half_w * 0.5 else c_shd
                    else:
                        c = c_shd if abs(d) > half_w * 0.45 else c_mid
                lyr.set(lx, ly, c)

    # Sharp silver tip pixel inside outline
    tx = max(1, min(w - 2, int(round(x1))))
    ty = max(1, min(h - 2, int(round(y1))))
    lyr.set(tx, ty, c_rib_bright if shade_bias >= 0 else c_rib_mid)

    lyr.outline_4way(col("midori", 0))
    return lyr


def build_cardoon():
    w, h = 32, 32
    canvas = Layer(w, h)

    # 1. Soft opaque ground contact shadow under the rosette
    sh_core = col("ink", 0)
    sh_rim = col("asphalt", 1)
    for y in range(25, 31):
        half = {25: 10, 26: 12, 27: 12, 28: 11, 29: 9, 30: 6}[y]
        x_lo = 16 - half
        x_hi = 15 + half
        canvas.hline(x_lo, x_hi, y, sh_rim)
        if x_hi - x_lo >= 2:
            canvas.hline(x_lo + 1, x_hi - 1, y, sh_core)

    # 2. Radial 3/4 rosette of spiky silver cardoon leaves (back to front)
    leaves = [
        # Back ring
        (14, 19, 3, 12, 2.2, 1),
        (17, 19, 28, 13, 2.2, -1),
        (15, 18, 13, 10, 1.8, 0),
        (16, 18, 18, 10, 1.8, -1),
        # Wide lateral spiky leaves
        (13, 21, 2, 18, 2.7, 1),
        (18, 21, 29, 19, 2.7, -1),
        # Lower diagonal broad spiky leaves
        (13, 22, 3, 25, 2.8, 1),
        (18, 22, 28, 25, 2.8, -1),
        # Front draping rosette leaves under the largest front head
        (14, 23, 8, 29, 2.5, 0),
        (17, 23, 23, 29, 2.5, -1),
        (15, 24, 15, 29, 2.1, 0),
    ]
    for x0, y0, x1, y1, wd, bias in leaves:
        lf = make_spiky_silver_leaf(w, h, x0, y0, x1, y1, wd, bias)
        lf.blit_onto(canvas)

    # 3. Sturdy silvery-sage stalks rising to the two back artichoke heads
    stalk_l = Layer(w, h)
    stalk_l.line(13, 18, 7, 11, col("midori", 6))
    stalk_l.line(14, 18, 8, 11, col("midori", 4))
    stalk_l.outline_4way(col("midori", 0))
    stalk_l.blit_onto(canvas)

    stalk_r = Layer(w, h)
    stalk_r.line(17, 18, 23, 12, col("midori", 5))
    stalk_r.line(18, 18, 24, 12, col("midori", 3))
    stalk_r.outline_4way(col("midori", 0))
    stalk_r.blit_onto(canvas)

    # Shared color map for violet florets & chunky overlapping green scales
    head_cmap = {
        "I0": col("ink", 0),
        "I1": col("ink", 1),
        "I2": col("ink", 2),
        "N3": col("navy", 3),
        "N4": col("navy", 4),
        "N5": col("navy", 5),
        "P1": col("pink", 1),
        "P2": col("pink", 2),
        "P3": col("pink", 3),
        "W2": col("white", 2),
        "F0": col("foliage", 0),
        "F1": col("foliage", 1),
        "F2": col("foliage", 2),
        "F3": col("foliage", 3),
        "F4": col("foliage", 4),
        "F5": col("foliage", 5),
        "F6": col("foliage", 6),
    }

    # 4. Back-Left fist-sized violet artichoke head (9x11 at x=3, y=2)
    back_left_grid = [
        [".", ".", "I1", "I1", ".", "I1", "I1", ".", "."],
        [".", "I1", "W2", "N5", "I1", "N5", "P3", "I1", "."],
        [".", "I1", "N5", "P3", "N5", "P2", "N4", "I1", "."],
        [".", "I1", "N4", "P2", "N4", "P1", "I2", "I1", "."],
        ["F0", "F0", "I1", "N3", "P1", "I2", "I1", "F0", "F0"],
        ["F0", "F6", "F0", "F5", "F4", "F3", "F0", "F4", "F0"],
        ["F0", "F5", "F1", "F4", "F0", "F3", "F1", "F3", "F0"],
        ["F0", "F5", "F4", "F1", "F5", "F4", "F3", "F2", "F0"],
        [".", "F0", "F4", "F3", "F1", "F3", "F2", "F0", "."],
        [".", ".", "F0", "F3", "F2", "F1", "F0", ".", "."],
        [".", ".", ".", "F0", "F0", "F0", ".", ".", "."],
    ]
    canvas.stamp_grid(3, 2, back_left_grid, head_cmap)

    # 5. Back-Right fist-sized violet artichoke head (9x11 at x=20, y=3)
    back_right_grid = [
        [".", ".", "I1", "I1", ".", "I1", "I1", ".", "."],
        [".", "I1", "N5", "P3", "I1", "N4", "P2", "I1", "."],
        [".", "I1", "N5", "N4", "P2", "N4", "N3", "I1", "."],
        [".", "I1", "N4", "P2", "N3", "P1", "I2", "I1", "."],
        ["F0", "F0", "I1", "N3", "P1", "I2", "I1", "F0", "F0"],
        ["F0", "F5", "F0", "F5", "F4", "F3", "F0", "F3", "F0"],
        ["F0", "F4", "F1", "F4", "F0", "F3", "F1", "F2", "F0"],
        ["F0", "F5", "F4", "F1", "F4", "F3", "F2", "F1", "F0"],
        [".", "F0", "F3", "F2", "F1", "F3", "F1", "F0", "."],
        [".", ".", "F0", "F2", "F2", "F1", "F0", ".", "."],
        [".", ".", ".", "F0", "F0", "F0", ".", ".", "."],
    ]
    canvas.stamp_grid(20, 3, back_right_grid, head_cmap)

    # 6. Largest Front hero violet artichoke head (14x16 at x=9, y=9)
    # Prominent violet floret brush + 3 tiers of chunky overlapping green scales
    front_hero_grid = [
        [".", ".", ".", "I1", "I1", ".", "I1", "I1", ".", "I1", "I1", ".", ".", "."],
        [".", ".", "I1", "W2", "N5", "I1", "N5", "P3", "I1", "N4", "P2", "I1", ".", "."],
        [".", "I1", "W2", "N5", "P3", "N5", "W2", "N4", "P2", "N4", "P1", "I2", "I1", "."],
        [".", "I1", "N5", "P3", "N4", "P2", "N5", "P2", "N3", "P1", "N3", "I2", "I1", "."],
        [".", "I1", "N4", "P2", "N4", "N3", "P2", "N3", "P1", "I2", "P1", "I2", "I1", "."],
        [".", "F0", "F0", "I1", "F0", "F0", "N3", "P1", "F0", "F0", "I1", "F0", "F0", "."],
        ["F0", "F5", "F6", "F0", "F6", "F5", "F1", "F1", "F5", "F4", "F0", "F4", "F3", "F0"],
        ["F0", "F4", "F5", "F1", "F5", "F4", "F0", "F0", "F4", "F3", "F1", "F3", "F2", "F0"],
        ["F0", "F5", "F6", "F4", "F0", "F6", "F6", "F5", "F4", "F0", "F4", "F3", "F2", "F0"],
        ["F0", "F4", "F5", "F4", "F1", "F5", "F5", "F4", "F3", "F1", "F4", "F3", "F2", "F0"],
        ["F0", "F3", "F1", "F0", "F3", "F4", "F1", "F1", "F3", "F2", "F0", "F1", "F1", "F0"],
        [".", "F0", "F5", "F4", "F1", "F5", "F4", "F3", "F1", "F4", "F3", "F2", "F0", "."],
        [".", "F0", "F4", "F3", "F1", "F4", "F4", "F3", "F1", "F3", "F2", "F1", "F0", "."],
        [".", ".", "F0", "F3", "F2", "F3", "F3", "F2", "F1", "F2", "F1", "F0", ".", "."],
        [".", ".", ".", "F0", "F0", "F2", "F2", "F1", "F1", "F0", "F0", ".", ".", "."],
        [".", ".", ".", ".", ".", "F0", "F0", "F0", "F0", ".", ".", ".", ".", "."],
    ]
    canvas.stamp_grid(9, 9, front_hero_grid, head_cmap)

    return canvas.to_image()


def build_pumpkin_vine():
    w, h = 32, 16
    canvas = Layer(w, h)

    cmap = {
        "K0": col("ink", 0),
        "A1": col("asphalt", 1),
        "E0": col("soil", 0),
        "F0": col("foliage", 0),
        "F1": col("foliage", 1),
        "F2": col("foliage", 2),
        "F3": col("foliage", 3),
        "F4": col("foliage", 4),
        "F5": col("foliage", 5),
        "F6": col("foliage", 6),
        "O0": col("orange", 0),
        "O1": col("orange", 1),
        "O2": col("orange", 2),
        "O3": col("orange", 3),
        "O4": col("orange", 4),
        "O5": col("orange", 5),
        "C0": col("cream", 0),
        "C1": col("cream", 1),
        "C2": col("cream", 2),
        "C3": col("cream", 3),
        "C4": col("cream", 4),
        "C5": col("cream", 5),
        "C6": col("cream", 6),
        "S0": col("straw", 0),
        "S1": col("straw", 1),
        "S2": col("straw", 2),
        "S3": col("straw", 3),
        "S4": col("straw", 4),
        "S5": col("straw", 5),
    }

    # 1. Ground contact shadow under both pumpkins
    canvas.hline(3, 28, 13, cmap["E0"])
    canvas.hline(2, 29, 14, cmap["E0"])
    canvas.hline(3, 28, 14, cmap["K0"])
    canvas.hline(3, 15, 15, cmap["A1"])
    canvas.hline(4, 14, 15, cmap["K0"])
    canvas.hline(19, 28, 15, cmap["A1"])
    canvas.hline(20, 27, 15, cmap["K0"])

    # 2. Trailing side vine curls on far left and far right
    left_tendril = [
        [".", "F0", "."],
        ["F0", "F4", "F0"],
        ["F0", "F2", "F3"],
        [".", "F0", "F0"],
    ]
    canvas.stamp_grid(0, 10, left_tendril, cmap)

    right_tendril = [
        [".", "F0", "."],
        ["F0", "F3", "F0"],
        ["F2", "F1", "F0"],
        ["F0", "F0", "."],
    ]
    canvas.stamp_grid(29, 10, right_tendril, cmap)

    # 3. Squat orange pumpkin on left (16x10 at x=1, y=5) with 5 lobes & 4 deep ribs
    orange_pumpkin = [
        [".", ".", ".", "O0", "O0", "O0", "O0", "O0", "O0", "O0", "O0", "O0", "O0", ".", ".", "."],
        [".", "O0", "O0", "O4", "O5", "O5", "O2", "O1", "O1", "O2", "O3", "O3", "O2", "O0", "O0", "."],
        ["O0", "O4", "O4", "O2", "O5", "O5", "O1", "O4", "O4", "O3", "O1", "O3", "O3", "O1", "O2", "O0"],
        ["O0", "O4", "O3", "O1", "O5", "O4", "O1", "O5", "O4", "O3", "O1", "O4", "O3", "O1", "O2", "O0"],
        ["O0", "O4", "O3", "O1", "O5", "O4", "O1", "O4", "O4", "O3", "O1", "O3", "O2", "O1", "O2", "O0"],
        ["O0", "O4", "O3", "O1", "O4", "O3", "O1", "O4", "O3", "O2", "O1", "O3", "O2", "O1", "O1", "O0"],
        ["O0", "O3", "O2", "O1", "O4", "O3", "O1", "O4", "O3", "O2", "O1", "O3", "O2", "O0", "O1", "O0"],
        ["O0", "O2", "O2", "O1", "O3", "O2", "O1", "O3", "O3", "O2", "O1", "O2", "O1", "O0", "O1", "O0"],
        [".", "O0", "O0", "O0", "O2", "O2", "O0", "O2", "O2", "O2", "O0", "O1", "O1", "O0", "O0", "."],
        [".", ".", ".", ".", "O0", "O0", ".", "O0", "O0", "O0", ".", "O0", "O0", ".", ".", "."],
    ]
    canvas.stamp_grid(1, 5, orange_pumpkin, cmap)

    # 4. Smaller cream pumpkin on right (13x9 at x=17, y=6) with 4 lobes & 3 deep ribs
    cream_pumpkin = [
        [".", ".", ".", "C0", "C0", "C0", "C0", "C0", "C0", "C0", ".", ".", "."],
        [".", "C0", "C0", "C5", "C6", "C3", "C2", "C2", "C3", "C4", "C0", "C0", "."],
        ["C0", "C5", "C5", "C2", "C6", "C6", "C1", "C5", "C5", "C1", "C3", "C3", "C0"],
        ["C0", "C5", "C4", "C1", "C6", "C5", "C1", "C5", "C4", "C1", "C3", "C2", "C0"],
        ["C0", "C5", "C4", "C1", "C5", "C4", "C1", "C4", "C3", "C1", "C3", "C2", "C0"],
        ["C0", "C4", "C3", "C1", "C5", "C4", "C1", "C4", "C3", "C1", "C3", "C2", "C0"],
        ["C0", "C3", "C2", "C1", "C4", "C3", "C1", "C3", "C2", "C1", "C2", "C1", "C0"],
        [".", "C0", "C0", "C0", "C3", "C3", "C0", "C2", "C2", "C0", "C0", "C0", "."],
        [".", ".", ".", ".", "C0", "C0", ".", "C0", "C0", ".", ".", ".", "."],
    ]
    canvas.stamp_grid(17, 6, cream_pumpkin, cmap)

    # Subtle cast shadow where the broad leaf overhangs the inner pumpkin shoulders
    canvas.hline(10, 13, 6, cmap["O2"])
    canvas.hline(13, 14, 7, cmap["O1"])
    canvas.hline(19, 21, 7, cmap["C3"])

    # 5. One broad palmate vine leaf canopying over both pumpkins (18x8 at x=8, y=0)
    broad_vine_leaf = [
        [".", ".", ".", "F0", "F0", "F0", "F0", "F0", ".", "F0", "F0", "F0", "F0", "F0", ".", ".", ".", "."],
        [".", "F0", "F0", "F5", "F5", "F5", "F4", "F4", "F0", "F4", "F4", "F4", "F3", "F3", "F0", "F0", ".", "."],
        ["F0", "F5", "F5", "F5", "F6", "F4", "F4", "F4", "F6", "F4", "F4", "F4", "F5", "F3", "F3", "F3", "F0", "."],
        ["F0", "F4", "F4", "F6", "F4", "F4", "F4", "F4", "F5", "F3", "F3", "F3", "F3", "F5", "F2", "F2", "F2", "F0"],
        [".", "F0", "F3", "F3", "F4", "F4", "F4", "F4", "F5", "F3", "F3", "F3", "F2", "F2", "F2", "F1", "F0", "."],
        [".", ".", "F0", "F0", "F0", "F0", "F3", "F3", "F5", "F2", "F2", "F0", "F0", "F0", "F0", "F0", ".", "."],
        [".", ".", ".", ".", ".", ".", "F0", "F3", "F4", "F2", "F0", ".", ".", ".", ".", ".", ".", "."],
        [".", ".", ".", ".", ".", ".", ".", "F0", "F0", "F0", ".", ".", ".", ".", ".", ".", ".", "."],
    ]
    canvas.stamp_grid(8, 0, broad_vine_leaf, cmap)

    # 6. Hooked woody stems above each pumpkin's crown
    # Left hooked stem (above orange pumpkin, x=4..10, y=1..6)
    orange_stem = [
        [".", ".", "S0", "S0", "S0", ".", "."],
        [".", "S0", "S5", "S4", "S3", "S0", "."],
        ["S0", "S4", "S0", "S1", "S4", "S2", "S0"],
        [".", "S0", ".", "S0", "S4", "S2", "S0"],
        [".", ".", ".", "S0", "S3", "S1", "S0"],
        [".", ".", ".", ".", "S2", "S1", "."],
    ]
    canvas.stamp_grid(4, 1, orange_stem, cmap)

    # Right hooked stem (above cream pumpkin, x=22..27, y=3..7)
    cream_stem = [
        [".", ".", "S0", "S0", "S0", "."],
        [".", "S0", "S5", "S4", "S3", "S0"],
        ["S0", "S4", "S2", "S0", "S3", "S0"],
        ["S0", "S3", "S1", "S0", "S0", "."],
        [".", "S2", "S1", ".", ".", "."],
    ]
    canvas.stamp_grid(22, 3, cream_stem, cmap)

    return canvas.to_image()


def build_foxglove():
    w, h = 16, 32
    canvas = Layer(w, h)

    cmap = {
        "K0": col("ink", 0),
        "A0": col("asphalt", 0),
        "A1": col("asphalt", 1),
        "F0": col("foliage", 0),
        "F1": col("foliage", 1),
        "F2": col("foliage", 2),
        "F3": col("foliage", 3),
        "F4": col("foliage", 4),
        "F5": col("foliage", 5),
        "F6": col("foliage", 6),
        "P0": col("pink", 0),
        "P1": col("pink", 1),
        "P2": col("pink", 2),
        "P3": col("pink", 3),
        "P4": col("pink", 4),
        "P5": col("pink", 5),
        "M0": col("maple", 0),
        "M1": col("maple", 1),
    }

    # 1. Soft opaque contact shadow at ground base
    canvas.hline(2, 13, 29, cmap["A0"])
    canvas.hline(1, 14, 30, cmap["A1"])
    canvas.hline(2, 13, 30, cmap["K0"])
    canvas.hline(4, 11, 31, cmap["K0"])

    # 2. Low green basal rosette in 3/4 view (x=0..15, y=23..30)
    rosette_grid = [
        [".", ".", "F0", "F0", "F0", ".", ".", "F0", "F0", ".", ".", "F0", "F0", "F0", ".", "."],
        [".", "F0", "F4", "F5", "F3", "F0", "F0", "F3", "F2", "F0", "F0", "F3", "F4", "F2", "F0", "."],
        ["F0", "F5", "F6", "F5", "F4", "F2", "F1", "F1", "F1", "F1", "F2", "F3", "F4", "F3", "F2", "F0"],
        ["F0", "F4", "F5", "F4", "F0", "F1", "F1", "F1", "F1", "F1", "F1", "F0", "F3", "F3", "F1", "F0"],
        ["F0", "F3", "F4", "F0", "F5", "F4", "F3", "F0", "F0", "F4", "F3", "F2", "F0", "F2", "F1", "F0"],
        [".", "F0", "F0", "F0", "F4", "F5", "F4", "F2", "F3", "F4", "F3", "F1", "F0", "F0", "F0", "."],
        [".", ".", ".", "F0", "F3", "F4", "F3", "F0", "F0", "F3", "F2", "F1", "F0", ".", ".", "."],
        [".", ".", ".", ".", "F0", "F0", "F0", ".", ".", "F0", "F0", "F0", ".", ".", ".", "."],
    ]
    canvas.stamp_grid(0, 23, rosette_grid, cmap)

    # 3. Central green flower spike stalk connecting rosette through tiers to apex
    canvas.vline(6, 5, 24, cmap["F0"])
    canvas.vline(7, 4, 25, cmap["F4"])
    canvas.vline(8, 4, 25, cmap["F2"])
    canvas.vline(9, 5, 24, cmap["F0"])

    # Oversized 6x7 rose bell templates (40% 3/4 top hood + 2x2 dark plum throat + lower rose lip)
    bell_lit = [
        [".", "P0", "F3", "F2", "P0", "."],
        ["P0", "P5", "P4", "P3", "P2", "P0"],
        ["P0", "P4", "P3", "P3", "P1", "P0"],
        ["P0", "P3", "M0", "M0", "P2", "P0"],
        ["P0", "P4", "M1", "M0", "P2", "P0"],
        ["P0", "P4", "P5", "P3", "P2", "P0"],
        [".", "P0", "P0", "P0", "P0", "."],
    ]

    bell_shaded_right = [
        [".", "P0", "F3", "F1", "P0", "."],
        ["P0", "P4", "P4", "P3", "P1", "P0"],
        ["P0", "P4", "P3", "P2", "P1", "P0"],
        ["P0", "P3", "M0", "M0", "P1", "P0"],
        ["P0", "P3", "M1", "M0", "P1", "P0"],
        ["P0", "P3", "P4", "P2", "P1", "P0"],
        [".", "P0", "P0", "P0", "P0", "."],
    ]

    # 4. Tier 3 (lowest, widest tier: 3 oversized rose bells across x=0..15, y=18..25)
    canvas.stamp_grid(0, 18, bell_lit, cmap)
    canvas.stamp_grid(10, 18, bell_shaded_right, cmap)
    canvas.stamp_grid(5, 19, bell_lit, cmap)

    # 5. Tier 2 (middle tier: 2 oversized rose bells across x=2..13, y=12..18)
    # Small green calyx bracts flanking upper shoulders
    canvas.set(2, 12, cmap["F0"])
    canvas.set(13, 12, cmap["F0"])
    canvas.stamp_grid(2, 12, bell_lit, cmap)
    canvas.stamp_grid(8, 12, bell_shaded_right, cmap)

    # 6. Tier 1 (upper tier: 1 oversized hero rose bell + flanking calyx bracts, x=4..11, y=6..12)
    flank_calyx = [
        ["F0", ".", ".", ".", ".", ".", ".", "F0"],
        ["F0", "F4", ".", ".", ".", ".", "F2", "F0"],
        [".", "F0", ".", ".", ".", ".", "F0", "."],
    ]
    canvas.stamp_grid(4, 6, flank_calyx, cmap)
    canvas.stamp_grid(5, 6, bell_lit, cmap)

    # 7. Tapering pink bud apex at top of spike (x=5..10 -> x=7..8, y=1..6)
    bud_apex = [
        [".", ".", "P0", "P0", ".", "."],
        [".", "P0", "P5", "P3", "P0", "."],
        [".", "P0", "P4", "P2", "P0", "."],
        ["P0", "P4", "F4", "F2", "P3", "P0"],
        ["F0", "P3", "F3", "F1", "P2", "F0"],
        [".", "F0", "F4", "F2", "F0", "."],
    ]
    canvas.stamp_grid(5, 1, bud_apex, cmap)

    return canvas.to_image()


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-garden-cardoon", (32, 32), build_cardoon()),
        ("fa-garden-pumpkin-vine", (32, 16), build_pumpkin_vine()),
        ("fa-garden-foxglove", (16, 32), build_foxglove()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()