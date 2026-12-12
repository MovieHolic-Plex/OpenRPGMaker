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


RAMPS = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for shades in RAMPS.values()
    for rgba in shades
}


def pick(ramp, idx):
    return ramp[max(0, min(len(ramp) - 1, idx))]


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set_px(self, x, y, rgba):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[int(x), int(y)] = rgba

    def get_px(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[int(x), int(y)]
        return (0, 0, 0, 0)

    def fill_ellipse(self, cx, cy, rx, ry, rgba):
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.set_px(x, y, rgba)


class Part:
    def __init__(self, w, h, outline_rgba):
        self.w = w
        self.h = h
        self.outline_rgba = outline_rgba
        self.core = {}

    def set_px(self, x, y, rgba):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            self.core[(ix, iy)] = rgba

    def composite_onto(self, canvas, add_outline=True, inner_outline_rgba=None, same_ramp_set=None):
        if add_outline and self.outline_rgba is not None:
            for (x, y) in list(self.core.keys()):
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= nx < self.w and 0 <= ny < self.h and (nx, ny) not in self.core:
                        existing = canvas.get_px(nx, ny)
                        if (
                            inner_outline_rgba is not None
                            and same_ramp_set is not None
                            and existing in same_ramp_set
                        ):
                            canvas.set_px(nx, ny, inner_outline_rgba)
                        else:
                            canvas.set_px(nx, ny, self.outline_rgba)
        for (x, y), rgba in self.core.items():
            canvas.set_px(x, y, rgba)


def validate_image(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    px = img.load()
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette color {(r, g, b)} at ({x}, {y})")


def draw_bottle_gourd(canvas, ux, uy, ur, lx, ly, lr, waist_r, cream_ramp):
    part = Part(canvas.w, canvas.h, cream_ramp[0])
    steps = 36
    spine = []
    for i in range(steps + 1):
        t = i / steps
        cx = ux + (lx - ux) * t
        cy = uy + (ly - uy) * t
        if t < 0.36:
            u = t / 0.36
            rad = ur * (1.0 - u) + waist_r * u + 0.25 * math.sin(u * math.pi)
        else:
            u = (t - 0.36) / 0.64
            rad = waist_r * (1.0 - u) + lr * math.sin(min(1.0, u * 0.82 + 0.18) * (math.pi / 2.0))
        spine.append((t, cx, cy, rad))

    x_min = max(1, int(min(ux - ur, lx - lr) - 2))
    x_max = min(canvas.w - 2, int(max(ux + ur, lx + lr) + 2))
    y_min = max(1, int(min(uy - ur, ly - lr) - 2))
    y_max = min(canvas.h - 2, int(max(uy + ur, ly + lr) + 2))

    lx_vec, ly_vec, lz_vec = -0.56, -0.56, 0.61

    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            best = None
            best_norm = 999.0
            for t, cx, cy, rad in spine:
                d = math.hypot(x - cx, y - cy) / max(0.5, rad)
                if d < best_norm:
                    best_norm = d
                    best = (t, cx, cy, rad)
            if best is not None and best_norm <= 1.0:
                t, cx, cy, rad = best
                if t < 0.38:
                    nx = (x - ux) / max(1.0, ur)
                    ny = (y - uy) / max(1.0, ur)
                else:
                    nx = (x - lx) / max(1.0, lr)
                    ny = (y - ly) / max(1.0, lr)
                nx = max(-0.95, min(0.95, nx))
                ny = max(-0.95, min(0.95, ny))
                nz = math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx + ny * ny)))
                dot = nx * lx_vec + ny * ly_vec + nz * lz_vec

                if 0.30 <= t <= 0.45 and nx > -0.1:
                    dot -= 0.18

                if dot > 0.85:
                    sh = 6
                elif dot > 0.64:
                    sh = 5
                elif dot > 0.36:
                    sh = 4
                elif dot > 0.06:
                    sh = 3
                elif dot > -0.24:
                    sh = 2
                else:
                    sh = 1
                part.set_px(x, y, pick(cream_ramp, sh))

    part.composite_onto(canvas, add_outline=True)


def draw_broad_leaf(canvas, bx, by, tx, ty, half_w, droop, brightness_bias, foliage_ramp, foliage_set):
    part = Part(canvas.w, canvas.h, foliage_ramp[0])
    dx = tx - bx
    dy = ty - by
    length = max(1.0, math.hypot(dx, dy))
    ux, uy = dx / length, dy / length
    px_v, py_v = -uy, ux

    steps = int(length * 4) + 8
    samples = []
    for i in range(steps + 1):
        t = i / steps
        cx = bx + dx * t
        cy = by + dy * t + droop * (t * t)
        if t < 0.25:
            env = math.sin((t / 0.25) * (math.pi / 2.0))
        else:
            env = math.cos(((t - 0.25) / 0.75) * (math.pi / 2.0)) ** 0.75
        lobe = 1.0 + 0.12 * math.sin(t * 3.0 * math.pi)
        w_here = max(0.55, half_w * env * lobe)
        samples.append((t, cx, cy, w_here))

    for y in range(1, canvas.h - 1):
        for x in range(1, canvas.w - 1):
            best_d = 999.0
            best_info = None
            for t, cx, cy, w_here in samples:
                dist = math.hypot(x - cx, y - cy)
                norm = dist / w_here
                if norm < best_d:
                    best_d = norm
                    s = ((x - cx) * px_v + (y - cy) * py_v) / max(0.5, w_here)
                    best_info = (t, s, cx, cy)
            if best_info is not None and best_d <= 1.0:
                t, s, cx, cy = best_info
                top_left_score = -(x - 14.0) * 0.045 - (y - 9.0) * 0.065 + brightness_bias
                fold = -abs(s) * 0.22
                score = top_left_score + fold
                if abs(s) < 0.20 and 0.12 < t < 0.82:
                    sh = min(6, 5 + (1 if brightness_bias >= 0.2 else 0))
                else:
                    if score > 0.42:
                        sh = 6
                    elif score > 0.18:
                        sh = 5
                    elif score > -0.06:
                        sh = 4
                    elif score > -0.30:
                        sh = 3
                    else:
                        sh = 2
                part.set_px(x, y, pick(foliage_ramp, sh))

    part.composite_onto(
        canvas,
        add_outline=True,
        inner_outline_rgba=foliage_ramp[1],
        same_ramp_set=foliage_set,
    )


def draw_vine_segment(canvas, pts, radius, moss_ramp):
    part = Part(canvas.w, canvas.h, moss_ramp[0])
    dense = []
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        seg_steps = max(4, int(math.hypot(x1 - x0, y1 - y0) * 4))
        for s in range(seg_steps + 1):
            u = s / seg_steps
            dense.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u))

    for y in range(1, canvas.h - 1):
        for x in range(1, canvas.w - 1):
            min_d = 999.0
            near_pt = None
            for px_c, py_c in dense:
                d = math.hypot(x - px_c, y - py_c)
                if d < min_d:
                    min_d = d
                    near_pt = (px_c, py_c)
            if near_pt is not None and min_d <= radius:
                ox = x - near_pt[0]
                oy = y - near_pt[1]
                lit = (-ox - oy) / max(0.6, radius)
                if lit > 0.45:
                    sh = 5
                elif lit > 0.0:
                    sh = 4
                elif lit > -0.45:
                    sh = 3
                else:
                    sh = 2
                part.set_px(x, y, pick(moss_ramp, sh))

    part.composite_onto(canvas, add_outline=True)


def build_oasis_gourd_dipper_tree():
    w, h = 32, 48
    c = Canvas(w, h)
    soil = RAMPS["soil"]
    cedar = RAMPS["cedar"]
    wood = RAMPS["wood"]
    moss = RAMPS["moss"]
    foliage = RAMPS["foliage"]
    cream = RAMPS["cream"]
    foliage_set = set(foliage)

    # 1. Soft opaque contact shadow
    c.fill_ellipse(16.5, 44.3, 11.2, 2.3, soil[1])
    c.fill_ellipse(16.5, 44.0, 9.5, 1.6, soil[0])

    # 2. Small warm 3/4 desert sand mound under stake and bottom gourd
    sand = Part(w, h, cedar[0])
    for y in range(39, 45):
        for x in range(6, 27):
            d1 = ((x - 14.0) / 7.2) ** 2 + ((y - 42.2) / 2.1) ** 2
            d2 = ((x - 21.5) / 5.4) ** 2 + ((y - 42.4) / 2.0) ** 2
            if min(d1, d2) <= 1.0:
                lit = -(x - 16.0) * 0.08 - (y - 41.8) * 0.45
                if lit > 0.35:
                    sh = 6
                elif lit > 0.05:
                    sh = 5
                elif lit > -0.35:
                    sh = 4
                else:
                    sh = 3
                if (x + y * 3) % 7 == 0 and sh >= 4:
                    sh -= 1
                sand.set_px(x, y, pick(cedar, sh))
    sand.composite_onto(c, add_outline=True)

    # 3. Back vine segments passing behind the forked stake
    draw_vine_segment(c, [(17.5, 34.5), (14.5, 32.0), (11.5, 29.8)], 1.05, moss)
    draw_vine_segment(c, [(10.5, 18.0), (8.0, 18.5), (7.0, 20.0)], 0.75, moss)
    draw_vine_segment(c, [(20.0, 17.5), (22.8, 17.8), (23.5, 19.2)], 0.75, moss)

    # 4. Back canopy broad leaves
    draw_broad_leaf(c, 14.5, 11.5, 5.5, 4.0, 3.3, 0.4, 0.25, foliage, foliage_set)
    draw_broad_leaf(c, 16.0, 11.5, 25.0, 4.5, 3.3, 0.4, 0.0, foliage, foliage_set)

    # 5. Forked wooden stake (planted in sand, splitting into a sturdy Y-fork)
    stake = Part(w, h, wood[0])
    # Main trunk x=13..15, y=23..41
    for y in range(23, 42):
        for x in range(13, 16):
            if x == 13:
                sh = 5 if (y % 5 != 0) else 6
            elif x == 14:
                sh = 4 if (y % 4 != 1) else 3
            else:
                sh = 2 if (y % 6 != 2) else 1
            if y >= 40:
                sh = max(1, sh - 1)
            stake.set_px(x, y, pick(wood, sh))

    # Left fork prong from (13.5, 23.5) to (9.5, 12.5)
    for step in range(45):
        t = step / 44.0
        cx = 13.5 + (9.5 - 13.5) * t
        cy = 23.5 + (12.5 - 23.5) * t
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                px_x, px_y = round(cx + dx * 0.55), round(cy + dy * 0.55)
                if math.hypot(px_x - cx, px_y - cy) <= 1.05:
                    sh = 5 if px_x <= cx else 3
                    if cy < 15.5:
                        sh = max(2, sh - 1)
                    stake.set_px(px_x, px_y, pick(wood, sh))

    # Right fork prong from (14.8, 23.5) to (20.5, 12.5)
    for step in range(45):
        t = step / 44.0
        cx = 14.8 + (20.5 - 14.8) * t
        cy = 23.5 + (12.5 - 23.5) * t
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                px_x, px_y = round(cx + dx * 0.55), round(cy + dy * 0.55)
                if math.hypot(px_x - cx, px_y - cy) <= 1.05:
                    sh = 4 if px_x <= cx else 2
                    if cy < 15.5:
                        sh = max(1, sh - 1)
                    stake.set_px(px_x, px_y, pick(wood, sh))

    # 3/4 cut top faces on fork tips
    stake.set_px(9, 12, wood[6])
    stake.set_px(10, 12, wood[5])
    stake.set_px(20, 12, wood[5])
    stake.set_px(21, 12, wood[4])
    stake.composite_onto(c, add_outline=True)
    # Sand contact shadow crease around stake base
    c.set_px(12, 42, cedar[2])
    c.set_px(13, 42, cedar[1])
    c.set_px(14, 42, cedar[1])
    c.set_px(15, 42, cedar[1])
    c.set_px(16, 42, cedar[2])

    # 6. Two pale bottle gourds bulging below the crown + one touching the sand
    # Upper-left hanging bottle gourd
    draw_bottle_gourd(c, 7.0, 21.0, 2.0, 7.0, 26.8, 3.2, 1.45, cream)
    # Upper-right hanging bottle gourd
    draw_bottle_gourd(c, 23.8, 20.0, 2.0, 23.8, 25.8, 3.1, 1.45, cream)
    # Lower bottle gourd resting directly on the sand mound
    c.set_px(20, 43, cedar[1])
    c.set_px(21, 43, cedar[1])
    c.set_px(22, 43, cedar[1])
    c.set_px(23, 43, cedar[1])
    c.set_px(24, 43, cedar[1])
    c.set_px(25, 43, cedar[2])
    draw_bottle_gourd(c, 19.6, 34.8, 1.9, 22.6, 39.2, 3.15, 1.40, cream)

    # 7. Front stout vine winding up the forked stake & connecting to gourds
    # Lower coil crossing in front of trunk + branch to sand gourd
    draw_vine_segment(c, [(11.5, 41.2), (13.0, 38.5), (16.5, 35.2), (17.5, 34.5)], 1.15, moss)
    draw_vine_segment(c, [(16.5, 35.2), (18.4, 34.0)], 0.80, moss)
    # Upper coil crossing in front of trunk up into Y-fork crotch
    draw_vine_segment(c, [(11.5, 29.5), (13.8, 26.5), (15.8, 22.8), (14.8, 19.5)], 1.12, moss)
    draw_vine_segment(c, [(14.8, 20.2), (11.5, 18.2)], 0.85, moss)
    draw_vine_segment(c, [(15.6, 21.2), (19.2, 18.0)], 0.85, moss)

    # 8. Lush 3/4 top-down crown of broad leaves (leaving Y-fork crotch visible below y=15)
    draw_broad_leaf(c, 13.5, 11.5, 3.0, 11.5, 3.5, 2.2, 0.15, foliage, foliage_set)
    draw_broad_leaf(c, 17.0, 11.5, 28.0, 11.5, 3.5, 2.2, -0.10, foliage, foliage_set)
    draw_broad_leaf(c, 12.2, 11.8, 7.5, 17.8, 3.0, 0.5, 0.05, foliage, foliage_set)
    draw_broad_leaf(c, 18.2, 11.8, 23.0, 17.2, 3.0, 0.5, -0.15, foliage, foliage_set)
    # Top-most sunlit central broad leaf forming the clear 3/4 top plane
    draw_broad_leaf(c, 15.2, 12.0, 15.0, 2.2, 4.3, 0.0, 0.35, foliage, foliage_set)

    return c.img


def build_sandstone_hedgehog_statue():
    w, h = 32, 32
    c = Canvas(w, h)
    soil = RAMPS["soil"]
    ochre = RAMPS["floorwood"]
    sandstone = RAMPS["cream"]

    # 1. Soft opaque contact shadow under the rectangular plinth
    for y in range(27, 31):
        for x in range(1, 31):
            if 2 <= x <= 29 and 28 <= y <= 29:
                c.set_px(x, y, soil[0])
            elif 3 <= x <= 29 and y == 30:
                c.set_px(x, y, soil[1])
            elif x == 30 and 23 <= y <= 29:
                c.set_px(x, y, soil[1])
            elif x == 1 and 27 <= y <= 29:
                c.set_px(x, y, soil[1])

    # 2. Rectangular ochre plinth in 3/4 top-down view (top plane y=18..22, front face y=23..28)
    plinth = Part(w, h, ochre[0])
    for y in range(19, 28):
        if y == 19:
            x0, x1 = 5, 26
        elif y == 20:
            x0, x1 = 4, 27
        else:
            x0, x1 = 3, 28
        for x in range(x0, x1 + 1):
            if y <= 21:
                # 3/4 Top plane of plinth
                sh = 4 if x <= 19 else 3
                if y == 19 and x <= 18:
                    sh = 5
                # Cast shadow from hedgehog statue on plinth top plane
                if 6 <= x <= 27 and y in (20, 21):
                    sh = 2 if x <= 12 else 1
                plinth.set_px(x, y, pick(ochre, sh))
            elif y == 22:
                # Bright bevel edge between top plane and front face
                sh = 5 if x <= 20 else 4
                plinth.set_px(x, y, pick(ochre, sh))
            else:
                # Front face showing depth and carved stone masonry detail
                sh = 3 if x <= 19 else 2
                if y == 27:
                    sh = 2 if x <= 16 else 1
                # Carved recessed rectangular panel on front face
                if 6 <= x <= 25 and 24 <= y <= 26:
                    if y == 24:
                        sh = 1
                    elif y == 25:
                        sh = 3 if x <= 15 else 2
                        if x in (12, 19):
                            sh = 1
                    elif y == 26:
                        sh = 4 if x <= 18 else 3
                # Vertical block seams outside panel
                if x in (4, 27) and y in (24, 25):
                    sh = max(1, sh - 1)
                plinth.set_px(x, y, pick(ochre, sh))

    plinth.composite_onto(c, add_outline=True)

    # 3. Squat sandstone hedgehog statue (pointed snout on left + 5 chunky sawtooth spines)
    hedge = Part(w, h, sandstone[0])

    # Top core y-coordinate per column x=4..27:
    # Snout x=4..7, then 5 chunky sawtooth spines (4 px wide each across x=8..27)
    c_top = {
        4: 14,
        5: 13,
        6: 11,
        7: 10,
        # Spine 1
        8: 8,
        9: 7,
        10: 6,
        11: 9,
        # Spine 2
        12: 8,
        13: 6,
        14: 5,
        15: 9,
        # Spine 3
        16: 8,
        17: 6,
        18: 5,
        19: 9,
        # Spine 4
        20: 8,
        21: 6,
        22: 5,
        23: 9,
        # Spine 5
        24: 8,
        25: 7,
        26: 6,
        27: 10,
    }

    c_bot = {
        4: 15,
        5: 16,
        6: 17,
        7: 18,
        8: 19,
        9: 19,
        10: 19,
        11: 18,
        12: 18,
        13: 18,
        14: 18,
        15: 18,
        16: 18,
        17: 18,
        18: 18,
        19: 18,
        20: 18,
        21: 19,
        22: 19,
        23: 19,
        24: 19,
        25: 18,
        26: 18,
        27: 17,
    }

    notch_cols = (11, 15, 19, 23)

    for x in range(4, 28):
        yt = c_top[x]
        yb = c_bot[x]
        for y in range(yt, yb + 1):
            if x <= 7:
                # Pointed snout & head wedge in 3/4 view
                if y <= yt + 1:
                    sh = 6 if x <= 6 else 5
                elif y <= 15:
                    sh = 4
                else:
                    sh = 3 if x <= 6 else 2
            elif y <= 12:
                # Broad 3/4 dorsal top plane of the 5 chunky sawtooth spine ridges
                spine_idx = (x - 8) // 4
                local_x = (x - 8) % 4
                if local_x in (0, 1):
                    sh = 5 if y <= yt + 2 else 4
                    if y == yt and spine_idx <= 3:
                        sh = 6
                elif local_x == 2:
                    sh = 6 if y == yt else (5 if y <= yt + 2 else 4)
                    if spine_idx == 4 and y > yt + 1:
                        sh = 3
                else:
                    # Steep right drop face / carved transverse notch groove
                    sh = 2
                # Transverse 3/4 groove lines running forward-left across the back
                for nc in notch_cols:
                    gx = nc - (y - 8) // 2
                    if y >= 8 and x == gx:
                        sh = 1 if y <= 10 else 2
                    elif y >= 8 and x == gx + 1 and sh < 5:
                        sh = 5
            else:
                # Front face / sculpted sandstone flank, brow ridge, and squat paws
                if y == 13 and 9 <= x <= 25:
                    # Shadow crease directly beneath the 3/4 spiky mantle overhang
                    sh = 2 if x <= 19 else 1
                else:
                    if x <= 14:
                        sh = 4
                    elif x <= 21:
                        sh = 3
                    else:
                        sh = 2 if x <= 25 else 1
                    if y == yb and x not in (8, 9, 21, 22):
                        sh = max(1, sh - 1)
            hedge.set_px(x, y, pick(sandstone, sh))

    # Overhang lip highlight along front edge of dorsal spine mantle (y=12)
    for x in range(9, 25):
        if (x - 8) % 4 != 3:
            hedge.set_px(x, 12, sandstone[5] if x <= 18 else sandstone[4])

    # Carved sandstone facial features, ear relief, paws, and weathering marks
    hedge.set_px(5, 15, sandstone[2])  # carved nostril/mouth line
    hedge.set_px(7, 13, sandstone[0])  # deep carved eye socket
    hedge.set_px(7, 14, sandstone[5])  # lit lower eyelid ridge
    hedge.set_px(9, 11, sandstone[5])  # carved ear top rim
    hedge.set_px(9, 12, sandstone[1])  # carved ear hollow
    # Squat front paw & hind paw knuckles
    hedge.set_px(8, 18, sandstone[5])
    hedge.set_px(9, 19, sandstone[2])
    hedge.set_px(10, 18, sandstone[3])
    hedge.set_px(21, 18, sandstone[4])
    hedge.set_px(22, 19, sandstone[2])
    hedge.set_px(23, 18, sandstone[3])
    hedge.set_px(24, 19, sandstone[1])
    # Subtle sandstone chisel/weathering texture
    hedge.set_px(14, 15, sandstone[2])
    hedge.set_px(15, 16, sandstone[4])
    hedge.set_px(19, 15, sandstone[2])

    hedge.composite_onto(c, add_outline=True)
    return c.img


def draw_polo_mallet(canvas, sx0, sy0, sx1, sy1, hcx, hcy, evx, evy, cap_sign, cedar_ramp, head_ramp, cream_ramp):
    # 1. Bamboo/cane shaft
    shaft = Part(canvas.w, canvas.h, cedar_ramp[0])
    steps = 56
    pts = [(sx0 + (sx1 - sx0) * (i / steps), sy0 + (sy1 - sy0) * (i / steps)) for i in range(steps + 1)]
    for y in range(1, canvas.h - 1):
        for x in range(1, canvas.w - 1):
            min_d = 999.0
            near = None
            for px_c, py_c in pts:
                d = math.hypot(x - px_c, y - py_c)
                if d < min_d:
                    min_d = d
                    near = (px_c, py_c)
            if near is not None and min_d <= 0.88:
                lit = -(x - near[0]) - (y - near[1])
                sh = 6 if lit > 0.25 else (5 if lit >= -0.15 else 3)
                shaft.set_px(x, y, pick(cedar_ramp, sh))
    shaft.composite_onto(canvas, add_outline=True)

    # 2. Hardwood T-head cylinder in 3/4 view
    head = Part(canvas.w, canvas.h, head_ramp[0])
    nx_v, ny_v = -evy, evx
    if nx_v + ny_v > 0:
        nx_v, ny_v = -nx_v, -ny_v  # ensure normal points toward top-left light

    for y in range(1, 13):
        for x in range(2, canvas.w - 2):
            dx = x - hcx
            dy = y - hcy
            along = dx * evx + dy * evy
            across = dx * nx_v + dy * ny_v
            if -4.2 <= along <= 4.2 and abs(across) <= 1.68:
                # Slightly taper/round the extreme ends of the cylinder
                if abs(along) > 3.6 and abs(across) > 1.25:
                    continue
                is_cap = (along * cap_sign) > 2.75
                is_cap_crease = 2.05 < (along * cap_sign) <= 2.75
                if is_cap:
                    sh = 5 if across >= -0.3 else 4
                elif is_cap_crease:
                    sh = 2 if across < 0.6 else 3
                else:
                    if across > 0.65:
                        sh = 5
                    elif across > -0.15:
                        sh = 4
                    elif across > -0.85:
                        sh = 3
                    else:
                        sh = 2 if (along < 1.8) else 1
                head.set_px(x, y, pick(head_ramp, sh))

    # Whipped binding collar at the T-junction
    bx, by = round(hcx), round(hcy)
    head.set_px(bx, by, cream_ramp[5])
    head.set_px(bx, by + 1, cream_ramp[3])
    head.composite_onto(canvas, add_outline=True)


def build_desert_polo_saddlebag():
    w, h = 32, 48
    c = Canvas(w, h)
    soil = RAMPS["soil"]
    wood = RAMPS["wood"]
    brick = RAMPS["brick"]
    cedar = RAMPS["cedar"]
    head_wood = RAMPS["floorwood"]
    cream = RAMPS["cream"]
    brass = RAMPS["yellow"]

    # 1. Soft opaque contact shadow under the broad flat base
    c.fill_ellipse(15.5, 44.6, 13.5, 2.0, soil[1])
    c.fill_ellipse(15.5, 44.2, 11.8, 1.4, soil[0])

    # 2. Broad flat dark-leather/wood base platform (wider than bag: x=3..28, y=37..45)
    base = Part(w, h, wood[0])
    for y in range(38, 45):
        for x in range(4, 28):
            if y == 38 and (x <= 5 or x >= 26):
                continue
            if y == 44 and (x <= 6 or x >= 25):
                continue
            if y <= 40:
                # Visible 3/4 top ledge of the broad flat base
                if x <= 11:
                    sh = 6 if y <= 39 else 5
                elif x <= 19:
                    sh = 5 if y == 38 else 4
                else:
                    sh = 3 if x <= 24 else 2
            elif y == 41:
                # Lit front bevel edge of flat base
                sh = 5 if x <= 15 else (4 if x <= 22 else 3)
            else:
                # Thick flat front sole/rim
                if x <= 12:
                    sh = 4 if y == 42 else 3
                elif x <= 20:
                    sh = 3 if y == 42 else 2
                else:
                    sh = 2 if y == 42 else 1
            base.set_px(x, y, pick(wood, sh))
    base.composite_onto(c, add_outline=True)

    # 3. Tall rust-red leather bag body + 3/4 open mouth cavity at top
    bag = Part(w, h, brick[0])
    for y in range(15, 41):
        for x in range(7, 25):
            if y <= 18:
                # Upper elliptical mouth back arc
                edx = (x - 15.5) / 8.8
                edy = (y - 18.0) / 3.4
                if edx * edx + edy * edy > 1.0:
                    continue
            if y == 40 and (x == 7 or x == 24):
                continue

            # Cylindrical 3/4 top-left shading across the tall leather body
            if x == 7:
                sh = 4
            elif 8 <= x <= 11:
                sh = 5 if (x + y) % 9 != 0 else 6
            elif 12 <= x <= 16:
                sh = 4 if x >= 14 else 5
            elif 17 <= x <= 20:
                sh = 3
            elif 21 <= x <= 22:
                sh = 2
            else:
                sh = 1

            # Side leather piping seam & welt stitching at base
            if x == 22 and 21 <= y <= 38 and y % 2 == 0:
                sh = 3
            if y == 40:
                sh = max(1, sh - 1)

            bag.set_px(x, y, pick(brick, sh))

    # Rolled back rim highlight & dark open mouth interior cavity (cx=15.5, cy=17.8)
    for y in range(15, 21):
        for x in range(7, 25):
            if (x, y) not in bag.core:
                continue
            cdx = (x - 15.5) / 6.8
            cdy = (y - 17.8) / 2.1
            if cdx * cdx + cdy * cdy <= 1.0:
                # Deep shaded interior inside the bag's open mouth
                if x <= 14 or y <= 17:
                    bag.set_px(x, y, brick[0])
                elif x <= 19:
                    bag.set_px(x, y, brick[1])
                else:
                    bag.set_px(x, y, brick[2])
            elif y <= 17:
                # Top-lit back rolled leather collar
                bag.set_px(x, y, brick[6] if x <= 14 else (brick[5] if x <= 20 else brick[3]))

    bag.composite_onto(c, add_outline=True)

    # Welt stitches where bag meets broad flat base + side brass D-rings
    for sx in range(9, 23, 3):
        c.set_px(sx, 40, cream[3] if sx <= 17 else cream[2])
    c.set_px(6, 24, brass[4])
    c.set_px(6, 25, brass[2])
    c.set_px(25, 24, brass[3])
    c.set_px(25, 25, brass[1])

    # 4. Two T-headed wooden polo mallets emerging from mouth and crossed above it
    # Back mallet: left-inside mouth (11.5, 18.5) -> crosses (15.5, 11.5) -> top-right T-head (20.8, 5.0)
    draw_polo_mallet(
        c,
        11.5,
        18.5,
        20.8,
        5.0,
        20.8,
        5.0,
        0.824,
        0.567,
        -1.0,
        cedar,
        head_wood,
        cream,
    )
    # Front mallet: right-inside mouth (19.5, 18.5) -> crosses OVER at (15.5, 11.5) -> top-left T-head (10.2, 5.0)
    draw_polo_mallet(
        c,
        19.5,
        18.5,
        10.2,
        5.0,
        10.2,
        5.0,
        0.824,
        -0.567,
        -1.0,
        cedar,
        head_wood,
        cream,
    )

    # 5. Redraw front curved rolled leather lip of the bag mouth OVER the lower mallet shafts
    for x in range(7, 25):
        edx = abs(x - 15.5) / 8.8
        lip_top = 19 if edx < 0.65 else 18
        lip_bot = 21 if edx < 0.72 else 20
        for y in range(lip_top, lip_bot + 1):
            if y == lip_top:
                col = brick[6] if x <= 14 else (brick[5] if x <= 20 else brick[4])
            else:
                col = brick[5] if x <= 13 else (brick[4] if x <= 19 else brick[2])
            c.set_px(x, y, col)
        # Under-collar shadow crease on front of bag
        if 8 <= x <= 23:
            c.set_px(x, lip_bot + 1, brick[2] if x <= 16 else brick[1])
        # Crisp top edge separating front lip from dark cavity/shafts
        if 9 <= x <= 22:
            c.set_px(x, lip_top - 1, brick[0])

    # 6. Polo ball nestled inside the top of the front pouch
    # Dark interior pocket opening behind the ball
    for x in range(11, 21):
        c.set_px(x, 27, brick[1])
        c.set_px(x, 28, brick[0])

    ball = Part(w, h, cream[0])
    bcx, bcy, br = 15.5, 26.8, 2.75
    for y in range(23, 31):
        for x in range(12, 20):
            dx = (x - bcx) / br
            dy = (y - bcy) / br
            if dx * dx + dy * dy <= 1.0:
                nz = math.sqrt(max(0.0, 1.0 - dx * dx - dy * dy))
                dot = dx * (-0.55) + dy * (-0.55) + nz * 0.62
                if dot > 0.82:
                    sh = 6
                elif dot > 0.56:
                    sh = 5
                elif dot > 0.22:
                    sh = 4
                else:
                    sh = 3 if dot > -0.15 else 2
                ball.set_px(x, y, pick(cream, sh))
    ball.composite_onto(c, add_outline=True)

    # 7. Bulging 3/4 front leather pouch cradling the polo ball
    pouch = Part(w, h, brick[0])
    for y in range(28, 39):
        for x in range(10, 22):
            # Curved 3/4 U-shaped top lip dipping at center so ball peeks out clearly
            if y == 28 and 12 <= x <= 19:
                continue
            if y == 38 and (x == 10 or x == 21):
                continue

            # Bulging 3D pouch shading
            dx = (x - 14.0) / 5.5
            dy = (y - 32.0) / 5.0
            bulge = -(dx * 0.55 + dy * 0.35)
            if y == 28 or (y == 29 and 12 <= x <= 19):
                # Sunlit top rim of front pouch
                sh = 6 if x <= 15 else (5 if x <= 19 else 4)
            else:
                if bulge > 0.35:
                    sh = 6
                elif bulge > 0.08:
                    sh = 5
                elif bulge > -0.22:
                    sh = 4
                elif bulge > -0.52:
                    sh = 3
                else:
                    sh = 2
                if x == 21 or y == 38:
                    sh = max(1, sh - 1)
            pouch.set_px(x, y, pick(brick, sh))

    pouch.composite_onto(c, add_outline=True)

    # Brass corner rivets and vertical front strap buckle on the ball pouch
    c.set_px(11, 29, brass[4])
    c.set_px(20, 29, brass[3])
    for sy in range(30, 38):
        c.set_px(15, sy, brick[3] if sy != 34 else brass[5])
        c.set_px(16, sy, brick[2] if sy != 34 else brass[3])
    c.set_px(14, 33, brass[4])
    c.set_px(17, 33, brass[2])
    c.set_px(14, 34, brass[5])
    c.set_px(17, 34, brass[1])
    c.set_px(14, 35, brass[3])
    c.set_px(15, 35, brass[2])
    c.set_px(16, 35, brass[2])
    c.set_px(17, 35, brass[1])

    return c.img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-oasis-gourd-dipper-tree", 32, 48, build_oasis_gourd_dipper_tree),
        ("fa-sandstone-hedgehog-statue", 32, 32, build_sandstone_hedgehog_statue),
        ("fa-desert-polo-saddlebag", 32, 48, build_desert_polo_saddlebag),
    ]

    for sprite_id, w, h, builder in sprites:
        img = builder()
        validate_image(img, w, h, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()