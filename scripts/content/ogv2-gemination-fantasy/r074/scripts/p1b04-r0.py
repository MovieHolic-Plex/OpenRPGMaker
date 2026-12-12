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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for cols in PAL.values() for rgb in cols}


class SpriteCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def set_px(self, x, y, rgb):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (rgb[0], rgb[1], rgb[2], 255)

    def clear_px(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0)

    def hline(self, x1, x2, y, rgb):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            self.set_px(x, y, rgb)

    def fill_ellipse(self, cx, cy, rx, ry, rgb):
        for y in range(self.h):
            for x in range(self.w):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.set_px(x, y, rgb)

    def render_layer(self, mask_fn, shade_fn, outline_fn):
        mask = [[bool(mask_fn(x, y)) for x in range(self.w)] for y in range(self.h)]
        for y in range(self.h):
            for x in range(self.w):
                if not mask[y][x]:
                    continue
                is_edge = (
                    x == 0
                    or x == self.w - 1
                    or y == 0
                    or y == self.h - 1
                    or not (mask[y][x - 1] and mask[y][x + 1] and mask[y - 1][x] and mask[y + 1][x])
                )
                if is_edge:
                    self.set_px(x, y, outline_fn(x, y))
                else:
                    self.set_px(x, y, shade_fn(x, y))


def dist_to_segment(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    l2 = vx * vx + vy * vy
    if l2 == 0.0:
        return math.hypot(px - ax, py - ay), 0.0
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    proj_x = ax + t * vx
    proj_y = ay + t * vy
    return math.hypot(px - proj_x, py - proj_y), t


def draw_peapod_zipper_purse():
    c = SpriteCanvas(32, 16)
    fol = PAL["foliage"]
    crm = PAL["cream"]
    wd = PAL["wood"]
    ylw = PAL["yellow"]
    asp = PAL["asphalt"]

    # Soft opaque contact shadow on ground
    c.hline(4, 27, 14, asp[1])
    c.hline(6, 25, 14, asp[0])
    c.hline(5, 26, 15, asp[1])
    c.hline(6, 11, 15, asp[0])
    c.hline(20, 25, 15, asp[0])

    # Two flat wooden/leather travel-case feet (left x=5..11, right x=20..26)
    for fx, shade_shift in ((5, 0), (20, -1)):
        c.hline(fx, fx + 6, 14, wd[0])
        c.set_px(fx, 13, wd[0])
        c.set_px(fx + 6, 13, wd[0])
        foot_shades = [
            wd[max(1, 6 + shade_shift)],
            wd[max(1, 5 + shade_shift)],
            wd[max(1, 4 + shade_shift)],
            wd[max(1, 3 + shade_shift)],
            wd[max(1, 2 + shade_shift)],
        ]
        for i, col in enumerate(foot_shades):
            c.set_px(fx + 1 + i, 13, col)
            c.set_px(fx + 1 + i, 12, wd[max(1, 4 - i // 2)])
        c.set_px(fx, 12, wd[0])
        c.set_px(fx + 6, 12, wd[0])

    # Exact plump peapod silhouette bounds with 3-pea swell
    bounds = {
        1: (5, 6),
        2: (5, 8),
        3: (4, 9),
        4: (4, 10),
        5: (4, 11),
        6: (3, 12),
        7: (3, 12),
        8: (3, 12),
        9: (3, 12),
        10: (3, 12),
        11: (3, 12),
        12: (3, 12),
        13: (3, 13),
        14: (3, 13),
        15: (3, 13),
        16: (3, 13),
        17: (3, 13),
        18: (3, 13),
        19: (3, 12),
        20: (3, 12),
        21: (3, 12),
        22: (3, 12),
        23: (3, 12),
        24: (3, 12),
        25: (3, 12),
        26: (4, 11),
        27: (4, 10),
        28: (4, 9),
        29: (5, 8),
        30: (5, 6),
    }

    def pod_mask(x, y):
        if x not in bounds:
            return False
        y0, y1 = bounds[x]
        return y0 <= y <= y1

    bulge_centers = (8.5, 15.5, 22.5)

    def pod_shade(x, y):
        # 3/4 Top plane above the cream zipper seam (y = 4..5)
        if y <= 5:
            min_dx = min(abs(x - bx) for bx in bulge_centers)
            on_left_crest = any(-1.8 <= (x - bx) <= 0.4 for bx in bulge_centers)
            if y == 4:
                if on_left_crest and x < 24:
                    return fol[6]
                if min_dx < 2.2 and x < 26:
                    return fol[5]
                return fol[4] if x < 25 else fol[3]
            else:
                if on_left_crest and x < 21:
                    return fol[5]
                return fol[4] if x < 25 else fol[3]

        # Front face below zipper seam with 3 distinct round pea bulges (y = 8..12)
        if x <= 4:
            return fol[4] if y <= 7 else (fol[3] if y <= 8 else fol[2])
        if x >= 27:
            return fol[3] if y <= 6 else (fol[2] if y <= 8 else fol[1])

        # Vertical dimple valleys between the 3 round bulges
        if x in (12, 19):
            return fol[2] if y <= 9 else fol[1]

        # Closest spherical pea bulge shading
        bx = min(bulge_centers, key=lambda b: abs(x - b))
        nx = (x - bx) / 3.4
        ny = (y - 9.3) / 3.0
        r2 = nx * nx + ny * ny
        nz = math.sqrt(max(0.05, 1.0 - min(0.95, r2)))
        light = -0.52 * nx - 0.60 * ny + 0.61 * nz
        if x > 20:
            light -= 0.08
        if light > 0.74:
            return fol[6]
        if light > 0.50:
            return fol[5]
        if light > 0.24:
            return fol[4]
        if light > -0.02:
            return fol[3]
        if light > -0.25:
            return fol[2]
        return fol[1]

    c.render_layer(pod_mask, pod_shade, lambda x, y: fol[0])

    # Cream-edged zipper seam across the 3/4 upper-front plane (x = 3..28, y = 6..7)
    c.set_px(3, 6, crm[2])
    c.set_px(4, 6, crm[4])
    c.set_px(27, 6, crm[3])
    c.set_px(28, 6, crm[1])
    for x in range(5, 27):
        on_bulge = any(abs(x - bx) <= 2.1 for bx in bulge_centers)
        tooth = (x % 2) == 0
        if x in (5, 26):
            c.set_px(x, 6, crm[3] if x == 5 else crm[2])
            c.set_px(x, 7, crm[1] if x == 26 else crm[2])
        else:
            top_col = crm[6] if (on_bulge and tooth and x < 23) else (crm[5] if x < 23 else crm[4])
            bot_col = crm[4] if tooth else (crm[3] if x < 22 else crm[2])
            c.set_px(x, 6, top_col)
            c.set_px(x, 7, bot_col)
        # Subtle dark seam stitch/lip directly under cream binding in valleys
        if x in (12, 19):
            c.set_px(x, 7, crm[1])

    # Small golden zipper slider & pull tab on left-front of the cream seam
    c.set_px(6, 6, ylw[5])
    c.set_px(7, 6, ylw[3])
    c.set_px(6, 7, ylw[4])
    c.set_px(7, 7, ylw[2])
    c.set_px(6, 8, ylw[3])
    c.set_px(7, 8, ylw[0])

    # Crisp specular dots on the 3 round pea bulges directly along the cream seam
    for bx_int in (8, 15, 22):
        c.set_px(bx_int - 1, 8, fol[6])
        c.set_px(bx_int, 8, fol[6] if bx_int < 22 else fol[5])

    # Vine loop handle on top (y = 0..3, x = 10..23) with clear interior loop hole
    c.hline(12, 19, 0, fol[0])
    vine_row1 = [fol[0], fol[6], fol[6], fol[5], fol[5], fol[4], fol[4], fol[3], fol[2], fol[0]]
    for i, col in enumerate(vine_row1):
        c.set_px(11 + i, 1, col)
    # Left & right loop pillars at y=2 with hollow gap x=13..18
    c.set_px(10, 2, fol[0])
    c.set_px(11, 2, fol[5])
    c.set_px(12, 2, fol[0])
    c.set_px(19, 2, fol[0])
    c.set_px(20, 2, fol[3])
    c.set_px(21, 2, fol[0])
    # Attachment bases onto the 3/4 top plane of the pod at y=3
    c.set_px(10, 3, fol[0])
    c.set_px(11, 3, fol[5])
    c.set_px(12, 3, fol[4])
    c.set_px(19, 3, fol[3])
    c.set_px(20, 3, fol[3])
    c.set_px(21, 3, fol[2])
    # Tiny curling vine tendril spur on right side of loop
    c.set_px(21, 1, fol[0])
    c.set_px(22, 1, fol[5])
    c.set_px(23, 1, fol[0])
    c.set_px(22, 2, fol[0])

    return c.img


def draw_pear_pin(c, cx, y_top, shade_bias=0.0):
    ylw = PAL["yellow"]
    fol = PAL["foliage"]
    strw = PAL["straw"]

    # 22-row pear-shaped bowling pin profile (head -> narrow neck -> fat pear belly)
    radii = [
        1.7,  # 0: top crown edge
        2.7,  # 1: 3/4 top plane of knob
        3.2,  # 2: widest head knob
        3.2,  # 3: head front
        2.7,  # 4: head taper
        2.3,  # 5: narrow green neck top
        2.1,  # 6: narrowest green neck waist
        2.2,  # 7: narrow green neck
        2.5,  # 8: lower green neck
        3.1,  # 9: neck-to-pear flare
        3.8,  # 10: upper pear shoulder (3/4 top plane)
        4.5,  # 11: broad pear shoulder (3/4 top plane)
        5.1,  # 12: upper pear belly
        5.5,  # 13: pear belly
        5.8,  # 14: fattest pear belly
        5.8,  # 15: fattest pear belly
        5.6,  # 16: lower pear belly
        5.3,  # 17: rounding down
        4.8,  # 18: lower curve
        4.0,  # 19: 3/4 rounded base
        2.9,  # 20: 3/4 base bottom curve
        1.7,  # 21: bottom tip edge
    ]
    h = len(radii)

    def pin_mask(x, y):
        t = y - y_top
        if t < 0 or t >= h:
            return False
        return abs(x - cx) <= radii[t] + 0.05

    def is_green_neck(x, y):
        t = y - y_top
        dx = abs(x - cx)
        # Downward U-curve in 3/4 top-down cylindrical perspective
        curve = 1 if dx <= 1.2 else 0
        return (5 + curve) <= t <= (8 + curve)

    def outline_fn(x, y):
        return fol[0] if is_green_neck(x, y) else ylw[0]

    def shade_fn(x, y):
        t = y - y_top
        dx = x - cx
        rx = max(1.0, radii[t])
        nx = dx / rx

        if is_green_neck(x, y):
            # Cylindrical green neck shading + 3/4 collar rim
            light = -0.62 * nx + 0.45 + shade_bias * 0.5
            if t == (5 + (1 if abs(dx) <= 1.2 else 0)):
                light -= 0.12
            if light > 0.78:
                return fol[6]
            if light > 0.52:
                return fol[5]
            if light > 0.25:
                return fol[4]
            if light > 0.02:
                return fol[3]
            return fol[2] if light > -0.2 else fol[1]

        # Head knob (t = 1..4) with distinct 3/4 top cap plane
        if t <= 4:
            if t <= 2:
                # Lit elliptical top plane of pin head
                if dx <= 0:
                    return ylw[5] if shade_bias >= -0.05 else ylw[4]
                return ylw[4] if dx <= 1 else ylw[3]
            light = -0.60 * nx + (0.35 if t == 3 else 0.18) + shade_bias
            if light > 0.62:
                return ylw[4]
            if light > 0.28:
                return ylw[3]
            if light > -0.05:
                return ylw[2]
            return ylw[1]

        # Swelling pear-shaped yellow wooden body (t = 9..20)
        # Strong upward-facing normal on the flaring pear shoulder (t = 9..13)
        if t <= 13:
            ny = -0.65 + 0.10 * (t - 9)
        else:
            ny = -0.15 + 0.13 * (t - 13)
        nz = math.sqrt(max(0.08, 1.0 - min(0.92, nx * nx * 0.75 + ny * ny * 0.45)))
        light = -0.54 * nx - 0.56 * ny + 0.62 * nz + shade_bias

        # Subtle vertical turned-wood grain texture line
        if (dx == 1 and 13 <= t <= 17) or (dx == -2 and 16 <= t <= 18):
            light -= 0.14

        if light > 0.80:
            return ylw[5]
        if light > 0.54:
            return ylw[4]
        if light > 0.26:
            return ylw[3]
        if light > -0.02:
            return strw[2] if (dx == 1 and 14 <= t <= 16) else ylw[2]
        return ylw[1]

    c.render_layer(pin_mask, shade_fn, outline_fn)

    # Turned-wood top-plane pith accent dot to accentuate 3/4 top view
    c.set_px(cx, y_top + 2, ylw[3])
    c.set_px(cx - 1, y_top + 1, ylw[5])


def draw_fairy_pear_skipping_rope():
    c = SpriteCanvas(32, 32)
    asp = PAL["asphalt"]
    pnk = PAL["pink"]
    rft = PAL["rooftile"]
    ink = PAL["ink"]

    # Ground contact shadow beneath the triangle of 3 pins and front ball
    for sx, sy, rx, ry in ((16, 22, 6.5, 2.4), (8, 26, 6.2, 2.4), (24, 26, 6.2, 2.4), (16, 28, 6.8, 2.5)):
        c.fill_ellipse(sx, sy, rx, ry, asp[1])
    for sx, sy, rx, ry in ((8, 26, 4.6, 1.6), (24, 26, 4.6, 1.6), (16, 28, 5.0, 1.8)):
        c.fill_ellipse(sx, sy, rx, ry, asp[0])

    # Three pear-shaped yellow wooden bowling pins in a tight 3/4 triangle
    # 1. Back-center pin
    draw_pear_pin(c, 16, 1, shade_bias=-0.08)
    # 2. Front-left and Front-right pins flanking tightly
    draw_pear_pin(c, 8, 5, shade_bias=0.03)
    draw_pear_pin(c, 24, 5, shade_bias=-0.03)

    # One plum-colored bowling ball nestled snugly in front (cx=16, cy=24.2, r=5.3)
    bcx, bcy, br = 16.0, 24.2, 5.35

    def ball_mask(x, y):
        dx = x - bcx
        dy = y - bcy
        return (dx * dx + dy * dy) <= (br * br)

    def ball_shade(x, y):
        nx = (x - bcx) / br
        ny = (y - bcy) / br
        nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))
        light = -0.55 * nx - 0.58 * ny + 0.60 * nz
        if light > 0.84:
            return pnk[5]
        if light > 0.64:
            return pnk[4]
        if light > 0.38:
            return pnk[3]
        if light > 0.10:
            return pnk[2]
        if light > -0.18:
            return pnk[1]
        return rft[1]

    c.render_layer(ball_mask, ball_shade, lambda x, y: pnk[0])

    # Crisp specular highlight & 3 bowling-ball finger holes on upper-front hemisphere
    c.set_px(13, 21, pnk[5])
    c.set_px(14, 21, pnk[5])
    c.set_px(13, 22, pnk[4])
    for hx, hy in ((17, 22), (19, 23), (17, 24)):
        c.set_px(hx, hy, ink[0])

    return c.img


def draw_poppy_parasol_seat():
    c = SpriteCanvas(32, 48)
    asp = PAL["asphalt"]
    wd = PAL["wood"]
    fol = PAL["foliage"]
    mos = PAL["moss"]
    grn = PAL["green"]
    red = PAL["red"]
    ink = PAL["ink"]
    ylw = PAL["yellow"]
    crm = PAL["cream"]

    # 1. Soft opaque contact shadow under the pair of root feet and seat
    for sx, sy, rx, ry in ((9.5, 45.2, 5.8, 1.8), (22.5, 45.2, 5.8, 1.8), (16.0, 44.5, 8.2, 2.0)):
        c.fill_ellipse(sx, sy, rx, ry, asp[1])
    for sx, sy, rx, ry in ((9.0, 45.2, 4.2, 1.2), (23.0, 45.2, 4.2, 1.2), (16.0, 44.5, 5.5, 1.2)):
        c.fill_ellipse(sx, sy, rx, ry, asp[0])

    # 2. Pair of gnarled wooden root feet splaying from the lower back stem (y = 38..46)
    root_segments = [
        # Left outer root foot & inner root toe
        (14.8, 39.0, 10.2, 42.6, 2.5, 2.1),
        (10.2, 42.6, 5.5, 44.5, 2.1, 1.85),
        (10.8, 42.4, 10.2, 45.2, 1.95, 1.8),
        # Right outer root foot & inner root toe
        (17.2, 39.0, 21.8, 42.6, 2.5, 2.1),
        (21.8, 42.6, 26.5, 44.5, 2.1, 1.85),
        (21.2, 42.4, 21.8, 45.2, 1.95, 1.8),
    ]

    def root_field(x, y):
        best_ratio = 999.0
        best_dy = 0.0
        best_dx = 0.0
        for ax, ay, bx, by, ra, rb in root_segments:
            d, t = dist_to_segment(x, y, ax, ay, bx, by)
            r = ra + (rb - ra) * t
            ratio = d / r
            if ratio < best_ratio:
                best_ratio = ratio
                px_proj = ax + t * (bx - ax)
                py_proj = ay + t * (by - ay)
                best_dx = (x - px_proj) / r
                best_dy = (y - py_proj) / r
        return best_ratio, best_dx, best_dy

    def root_mask(x, y):
        if y < 38 or y > 46:
            return False
        ratio, _, _ = root_field(x, y)
        return ratio <= 1.0

    def root_shade(x, y):
        _, nx, ny = root_field(x, y)
        light = -0.45 * nx - 0.68 * ny + 0.35
        if x > 17:
            light -= 0.08
        if light > 0.72:
            return wd[6]
        if light > 0.48:
            return wd[5]
        if light > 0.22:
            return wd[4]
        if light > -0.05:
            return wd[3]
        return wd[2] if light > -0.28 else wd[1]

    c.render_layer(root_mask, root_shade, lambda x, y: wd[0])

    # 3. Thick green stem bending down from behind the poppy head, behind the seat, to the root feet
    stem_pts = [
        (16.2, 14.5, 2.4),
        (19.6, 18.5, 2.6),
        (21.0, 23.0, 2.6),
        (20.0, 28.5, 2.6),
        (17.5, 34.0, 2.7),
        (16.0, 39.8, 2.9),
    ]

    def stem_field(x, y):
        best_ratio = 999.0
        best_nx = 0.0
        for i in range(len(stem_pts) - 1):
            ax, ay, ra = stem_pts[i]
            bx, by, rb = stem_pts[i + 1]
            d, t = dist_to_segment(x, y, ax, ay, bx, by)
            r = ra + (rb - ra) * t
            ratio = d / r
            if ratio < best_ratio:
                best_ratio = ratio
                px_proj = ax + t * (bx - ax)
                best_nx = (x - px_proj) / r
        return best_ratio, best_nx

    def stem_mask(x, y):
        if y < 14 or y > 40:
            return False
        ratio, _ = stem_field(x, y)
        return ratio <= 1.0

    def stem_shade(x, y):
        _, nx = stem_field(x, y)
        # Organic transition to mossy wood collar at root flare (y = 39..40)
        if y >= 39:
            return mos[3] if nx < -0.15 else (mos[2] if nx < 0.35 else mos[1])
        # Under-seat cast shadow (y = 35..37) & under-canopy shadow (y = 16..18)
        shadow = -0.25 if (35 <= y <= 37 or y <= 18) else 0.0
        light = -0.65 * nx + 0.38 + shadow
        if light > 0.72:
            return fol[5]
        if light > 0.42:
            return fol[4]
        if light > 0.14:
            return fol[3]
        if light > -0.14:
            return fol[2]
        return fol[1]

    c.render_layer(stem_mask, stem_shade, lambda x, y: fol[0])

    # Small green calyx cup at top of stem behind the poppy petals
    c.fill_ellipse(16.5, 16.0, 3.2, 2.0, fol[2])
    c.set_px(15, 16, fol[4])
    c.set_px(14, 16, fol[0])

    # 4. Round green seat in 3/4 top-down view (top ellipse + cushioned front cylinder rim)
    scx, top_cy, bot_cy = 15.0, 28.8, 32.3
    srx, sry = 11.0, 3.8

    def in_top_seat(x, y):
        dx = (x - scx) / (srx - 0.8)
        dy = (y - top_cy) / (sry - 0.5)
        return (dx * dx + dy * dy) <= 1.0

    def seat_mask(x, y):
        dx_t = (x - scx) / srx
        dy_t = (y - top_cy) / sry
        if dx_t * dx_t + dy_t * dy_t <= 1.0:
            return True
        dx_b = (x - scx) / (srx - 0.3)
        dy_b = (y - bot_cy) / (sry - 0.2)
        if dx_b * dx_b + dy_b * dy_b <= 1.0:
            return True
        if top_cy <= y <= bot_cy and abs(x - scx) <= (srx - 0.2):
            return True
        return False

    def seat_shade(x, y):
        nx = (x - scx) / srx
        if in_top_seat(x, y):
            ny = (y - top_cy) / sry
            # Soft cast parasol shadow on the back-right quadrant of the seat top plane
            if x >= 15 and y <= 29:
                return grn[2] if (x >= 18 or y <= 27) else grn[3]
            # Bright front-left and top-left rim of the 3/4 seat top plane
            edge_dist = nx * nx + ny * ny
            if edge_dist > 0.62 and nx < 0.25:
                return grn[5] if nx < -0.25 else grn[4]
            if nx < -0.15 or ny < -0.2:
                return grn[4]
            return grn[3]
        else:
            # Front cylindrical cushion rim showing thickness and volume
            if nx < -0.45:
                return grn[4] if y <= 32 else grn[3]
            if nx < 0.15:
                return grn[3] if y <= 32 else grn[2]
            return grn[2] if (nx < 0.55 and y <= 32) else grn[1]

    c.render_layer(seat_mask, seat_shade, lambda x, y: grn[0])

    # Subtle tufted center dimple & radial leaf-cushion accent on the 3/4 seat top plane
    c.set_px(14, 28, grn[2])
    c.set_px(15, 28, grn[2])
    c.set_px(14, 29, grn[4])
    c.set_px(15, 29, grn[4])

    # 5. Broad red poppy parasol canopy bending forward over the seat (4 overlapping petals + center)
    # 5a. Upper-back broad scalloped petal
    def back_petal_mask(x, y):
        dx = (x - 15.5) / 10.6
        dy = (y - 6.2) / 5.1
        ang = math.atan2(dy, dx)
        scallop = 1.0 + 0.06 * math.cos(3.0 * ang)
        return (dx * dx + dy * dy) <= (scallop * scallop)

    def back_petal_shade(x, y):
        dist_center = math.hypot((x - 15.5) / 7.5, (y - 9.2) / 4.5)
        if dist_center < 0.55:
            return red[1]
        nx = (x - 15.5) / 10.6
        ny = (y - 6.2) / 5.1
        light = -0.45 * nx - 0.65 * ny + 0.30
        if light > 0.72:
            return red[5]
        if light > 0.45:
            return red[4]
        if light > 0.18:
            return red[3]
        return red[2]

    c.render_layer(back_petal_mask, back_petal_shade, lambda x, y: red[0])

    # 5b. Right broad wing petal
    def right_petal_mask(x, y):
        dx = (x - 22.4) / 7.8
        dy = (y - 10.0) / 5.8
        u = dx * 0.94 + dy * 0.34
        v = -dx * 0.34 + dy * 0.94
        ang = math.atan2(v, u)
        scallop = 1.0 + 0.05 * math.cos(3.0 * ang)
        return (u * u + v * v) <= (scallop * scallop)

    def right_petal_shade(x, y):
        if math.hypot((x - 16.0) / 5.5, (y - 9.2) / 3.8) < 0.85:
            return red[1]
        nx = (x - 22.4) / 7.8
        ny = (y - 10.0) / 5.8
        light = -0.52 * nx - 0.55 * ny + 0.22
        # Delicate radial poppy petal rib
        if (x + y) % 4 == 0 and nx > -0.2:
            light -= 0.10
        if light > 0.55:
            return red[4]
        if light > 0.25:
            return red[3]
        if light > -0.12:
            return red[2]
        return red[1]

    c.render_layer(right_petal_mask, right_petal_shade, lambda x, y: red[0])

    # 5c. Left broad wing petal (catches strong top-left light)
    def left_petal_mask(x, y):
        dx = (x - 8.6) / 7.8
        dy = (y - 10.0) / 5.8
        u = dx * 0.94 - dy * 0.34
        v = dx * 0.34 + dy * 0.94
        ang = math.atan2(v, u)
        scallop = 1.0 + 0.05 * math.cos(3.0 * ang)
        return (u * u + v * v) <= (scallop * scallop)

    def left_petal_shade(x, y):
        if math.hypot((x - 15.0) / 5.5, (y - 9.2) / 3.8) < 0.85:
            return red[1]
        nx = (x - 8.6) / 7.8
        ny = (y - 10.0) / 5.8
        light = -0.55 * nx - 0.55 * ny + 0.42
        if (x - y) % 4 == 0 and ny > -0.1:
            light -= 0.09
        if light > 0.74:
            return red[5]
        if light > 0.46:
            return red[4]
        if light > 0.16:
            return red[3]
        return red[2]

    c.render_layer(left_petal_mask, left_petal_shade, lambda x, y: red[0])

    # 5d. Velvety dark poppy center, pollen-tipped stamen ring, and green seed-capsule crown
    c.fill_ellipse(15.5, 9.2, 4.8, 2.9, red[0])
    c.fill_ellipse(15.5, 9.2, 3.8, 2.3, ink[0])
    c.fill_ellipse(15.5, 9.2, 2.9, 1.8, ink[1])
    # Green poppy stigma disk in the center of the bowl
    for gx in range(14, 18):
        for gy in range(8, 11):
            c.set_px(gx, gy, mos[3])
    c.set_px(14, 8, mos[5])
    c.set_px(15, 8, mos[4])
    c.set_px(15, 9, mos[1])
    c.set_px(16, 9, mos[1])
    c.set_px(17, 10, mos[2])
    # Golden/cream pollen dots ringing the dark stamens
    for px_dot, py_dot, pcol in (
        (12, 9, ylw[4]),
        (13, 7, crm[5]),
        (15, 7, ylw[5]),
        (18, 7, ylw[4]),
        (19, 9, crm[4]),
        (13, 10, ylw[4]),
        (18, 10, ylw[3]),
    ):
        c.set_px(px_dot, py_dot, pcol)

    # 5e. Broad front parasol petal draping over the front, cradling the dark poppy center above
    def front_petal_mask(x, y):
        cup_dip = 1.4 * math.exp(-(((x - 15.5) / 5.2) ** 2))
        dx = (x - 15.5) / 11.4
        dy = (y - (14.4 + cup_dip * 0.45)) / 4.3
        if y < (10.3 + cup_dip):
            return False
        ang = math.atan2(dy, dx)
        scallop = 1.0 + 0.05 * math.cos(4.0 * ang)
        return (dx * dx + dy * dy) <= (scallop * scallop)

    def front_petal_shade(x, y):
        nx = (x - 15.5) / 11.4
        ny = (y - 14.6) / 4.3
        # Upturned front-left crinkled petal lip catches bright highlight
        light = -0.46 * nx - 0.58 * ny + 0.30
        if abs(x - 15.5) in (2, 6, 9) and y >= 14:
            light -= 0.12
        if light > 0.68:
            return red[5]
        if light > 0.40:
            return red[4]
        if light > 0.12:
            return red[3]
        if light > -0.18:
            return red[2]
        return red[1]

    c.render_layer(front_petal_mask, front_petal_shade, lambda x, y: red[0])

    return c.img


def validate_sprite(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-peapod-zipper-purse", (32, 16), draw_peapod_zipper_purse()),
        ("fa-fairy-pear-skipping-rope", (32, 32), draw_fairy_pear_skipping_rope()),
        ("fa-poppy-parasol-seat", (32, 48), draw_poppy_parasol_seat()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()