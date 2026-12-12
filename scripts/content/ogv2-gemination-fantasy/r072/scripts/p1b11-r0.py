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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


class SpriteCanvas:
    def __init__(self, w=32, h=32):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def put(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0, x1, y, col):
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put(x, y, col)

    def vline(self, x, y0, y1, col):
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.put(x, y, col)

    def rect(self, x0, y0, x1, y1, col):
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, col)

    def ellipse_fill(self, cx, cy, rx, ry, col):
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.put(x, y, col)


def point_in_poly(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-9) + xi):
            inside = not inside
        j = i
    return inside


def draw_dough_leaf(c, sx, sy, angle_deg, length, half_w):
    fol = PAL["foliage"]
    ang = math.radians(angle_deg)
    ux, uy = math.cos(ang), math.sin(ang)
    vx, vy = -uy, ux

    x0 = max(0, int(math.floor(sx - length - half_w - 2)))
    x1 = min(c.w - 1, int(math.ceil(sx + length + half_w + 2)))
    y0 = max(0, int(math.floor(sy - length - half_w - 2)))
    y1 = min(c.h - 1, int(math.ceil(sy + length + half_w + 2)))

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = x - sx
            dy = y - sy
            t = dx * ux + dy * uy
            p = dx * vx + dy * vy
            if t < -0.4 or t > length + 0.5:
                continue
            u = max(0.0, min(1.0, t / length))
            profile = half_w * math.sin(math.pi * (u ** 0.72))
            if u < 0.15:
                profile = max(profile, half_w * 0.36)
            dist = abs(p)
            if dist <= profile + 0.55:
                is_edge = (dist > profile - 0.38) or (t > length - 0.55) or (t < 0.2)
                if is_edge:
                    c.put(x, y, fol[0])
                elif dist < 0.42 and 0.18 < u < 0.78:
                    c.put(x, y, fol[2])
                else:
                    # Top-left illumination across the plump leaf lobes
                    nx = (p / max(0.8, profile)) * vx + (u - 0.45) * ux * 0.5
                    ny = (p / max(0.8, profile)) * vy + (u - 0.45) * uy * 0.5
                    light = -(nx * 0.72 + ny * 0.72)
                    if light > 0.36:
                        c.put(x, y, fol[6])
                    elif light > 0.10:
                        c.put(x, y, fol[5])
                    elif light > -0.18:
                        c.put(x, y, fol[4])
                    elif light > -0.45:
                        c.put(x, y, fol[3])
                    else:
                        c.put(x, y, fol[1])


def draw_carrot_loaf(c, tx, ty, bx, by, top_r, score_ts):
    org = PAL["orange"]
    ax = bx - tx
    ay = by - ty
    seg_len = math.hypot(ax, ay)
    ux, uy = ax / seg_len, ay / seg_len
    vx, vy = -uy, ux

    for y in range(max(0, int(ty - top_r - 2)), min(c.h, int(by + 3))):
        for x in range(0, c.w):
            dx = x - tx
            dy = y - ty
            t_px = dx * ux + dy * uy
            p_px = dx * vx + dy * vy
            t = t_px / seg_len

            if t < 0.0:
                # Rounded puffy bread crown above shoulder
                cap_ry = top_r * 0.62
                ell = (p_px / top_r) ** 2 + (t_px / cap_ry) ** 2
                if ell > 1.0:
                    continue
                is_outline = ell > 0.66
                norm_x = p_px / top_r
                norm_y = t_px / cap_ry
            elif t <= 1.0:
                rad = top_r * (1.0 - 0.70 * (t ** 0.88))
                if abs(p_px) > rad:
                    continue
                is_outline = (abs(p_px) > rad - 0.95) or (t > 0.94)
                norm_x = p_px / max(0.8, rad)
                norm_y = t * 0.4
            else:
                continue

            if is_outline:
                c.put(x, y, org[0])
                continue

            # Base cylindrical + dome bread shading (top-left light)
            if norm_x < -0.22 and norm_y < 0.18:
                col_idx = 5 if (norm_x > -0.68 and norm_y < 0.05) else 4
            elif norm_x < 0.08:
                col_idx = 4 if t < 0.45 else 3
            elif norm_x < 0.42:
                col_idx = 3
            elif norm_x < 0.72:
                col_idx = 2
            else:
                col_idx = 1

            # Horizontal carrot-bread score notches across the middle
            if 0.05 < t < 0.85 and -0.66 < norm_x < 0.58:
                curve_t = t - 0.04 * (1.0 - norm_x * norm_x)
                for st in score_ts:
                    if abs(curve_t - st) < 0.036:
                        col_idx = max(1, col_idx - 2)
                        break
                    elif 0.036 <= (curve_t - st) < 0.072:
                        col_idx = min(5, col_idx + 1)
                        break

            c.put(x, y, org[col_idx])

    # Small darkened dimple at crown center where dough leaves sprout
    cx_i, cy_i = int(round(tx)), int(round(ty - 1))
    c.put(cx_i, cy_i, PAL["foliage"][0])
    c.put(cx_i - 1, cy_i, org[1])
    c.put(cx_i + 1, cy_i, org[1])


def make_carrot_bread_bin():
    c = SpriteCanvas(32, 32)
    blu = PAL["blue"]
    nav = PAL["navy"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Opaque contact shadow beneath the short blue tub
    c.ellipse_fill(15.5, 28.0, 11.8, 2.5, pav[0])
    c.ellipse_fill(15.5, 28.0, 9.6, 1.8, ink[0])

    # 2. Back half of the short blue tub opening & dark interior cavity
    rim_cx, rim_cy, rim_rx, rim_ry = 15.5, 19.5, 12.2, 3.4
    for y in range(15, 24):
        for x in range(2, 30):
            dx = (x - rim_cx) / rim_rx
            dy = (y - rim_cy) / rim_ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.82:
                    c.put(x, y, blu[0])
                elif y <= 19:
                    c.put(x, y, blu[4] if x < 14 else blu[3] if x < 22 else blu[2])
                else:
                    c.put(x, y, blu[1])
    c.ellipse_fill(15.5, 19.8, 10.4, 2.3, blu[0])
    c.ellipse_fill(15.5, 20.1, 9.6, 1.9, nav[0])

    # 3. Center-back oversized carrot loaf + broad splaying dough leaves
    draw_dough_leaf(c, 15.0, 7.6, -132, 6.8, 2.4)
    draw_dough_leaf(c, 16.0, 7.6, -48, 6.8, 2.4)
    draw_dough_leaf(c, 15.5, 7.4, -90, 6.4, 2.6)
    draw_carrot_loaf(c, 15.5, 8.8, 15.5, 22.8, 4.6, [0.24, 0.50, 0.74])
    # Re-Stamp base stems overlapping crown dimple cleanly
    draw_dough_leaf(c, 15.5, 7.5, -90, 6.3, 2.5)

    # 4. Left tilted oversized carrot loaf + broad splaying dough leaves
    draw_dough_leaf(c, 8.2, 9.8, -163, 7.2, 2.5)
    draw_dough_leaf(c, 8.6, 9.5, -122, 6.9, 2.5)
    draw_dough_leaf(c, 9.3, 9.6, -76, 6.0, 2.2)
    draw_carrot_loaf(c, 8.8, 11.0, 11.8, 23.0, 4.4, [0.25, 0.53, 0.78])
    draw_dough_leaf(c, 8.2, 9.9, -163, 7.0, 2.4)
    draw_dough_leaf(c, 8.7, 9.6, -122, 6.7, 2.4)

    # 5. Right tilted oversized carrot loaf + broad splaying dough leaves
    draw_dough_leaf(c, 22.8, 9.8, -17, 7.2, 2.5)
    draw_dough_leaf(c, 22.4, 9.5, -58, 6.9, 2.5)
    draw_dough_leaf(c, 21.7, 9.6, -104, 6.0, 2.2)
    draw_carrot_loaf(c, 22.2, 11.0, 19.2, 23.0, 4.4, [0.25, 0.53, 0.78])
    draw_dough_leaf(c, 22.8, 9.9, -17, 7.0, 2.4)
    draw_dough_leaf(c, 22.3, 9.6, -58, 6.7, 2.4)

    # 6. Front wall and rolled front rim of the short blue tub (occludes lower tips)
    bot_cx, bot_cy, bot_rx, bot_ry = 15.5, 26.2, 10.6, 2.7
    for y in range(20, 30):
        t_wall = max(0.0, min(1.0, (y - 20.0) / 6.2))
        cur_rx = rim_rx * (1.0 - t_wall) + bot_rx * t_wall
        for x in range(3, 29):
            # Front arc y of top opening at this x
            dx_top = (x - rim_cx) / rim_rx
            if abs(dx_top) <= 1.0:
                y_rim_mid = rim_cy + rim_ry * math.sqrt(max(0.0, 1.0 - dx_top * dx_top))
            else:
                y_rim_mid = 99.0

            # Bottom arc y of tub floor at this x
            dx_bot = (x - bot_cx) / bot_rx
            if abs(dx_bot) <= 1.0:
                y_bot_edge = bot_cy + bot_ry * math.sqrt(max(0.0, 1.0 - dx_bot * dx_bot))
            else:
                y_bot_edge = -1.0

            # Side boundary check
            in_side = abs(x - 15.5) <= cur_rx + 0.25
            if not in_side:
                continue
            if y < y_rim_mid - 1.15:
                continue
            if y > y_bot_edge + 0.35 and y >= 26:
                continue
            if abs(dx_bot) > 1.0 and y > 25:
                continue

            # Rolled front rim band
            if y <= y_rim_mid + 1.15:
                if y < y_rim_mid - 0.35 or abs(x - 15.5) > cur_rx - 0.85:
                    c.put(x, y, blu[0])
                elif y < y_rim_mid + 0.45:
                    if x < 6:
                        c.put(x, y, blu[3])
                    elif x < 16:
                        c.put(x, y, blu[5])
                    elif x < 23:
                        c.put(x, y, blu[4])
                    else:
                        c.put(x, y, blu[3])
                else:
                    c.put(x, y, blu[2] if x < 21 else blu[1])
            else:
                # Short cylindrical blue tub wall
                is_border = (abs(x - 15.5) > cur_rx - 0.9) or (y > y_bot_edge - 0.65)
                if is_border:
                    c.put(x, y, blu[0])
                elif y < y_rim_mid + 2.05:
                    # Crease shadow directly beneath rolled rim
                    c.put(x, y, blu[1] if x > 18 else blu[2])
                else:
                    nx = (x - 15.5) / cur_rx
                    if nx < -0.72:
                        sh = 2
                    elif nx < -0.18:
                        sh = 4
                    elif nx < 0.30:
                        sh = 3
                    elif nx < 0.68:
                        sh = 2
                    else:
                        sh = 1
                    # Subtle horizontal hoop highlight & vertical tub rib accents
                    if abs(y - (y_rim_mid + 3.2)) < 0.55 and sh < 5:
                        sh = min(5, sh + 1)
                    if x in (9, 15, 21) and y < y_bot_edge - 1.2:
                        sh = max(1, sh - 1)
                    c.put(x, y, blu[sh])

    return c.img


def stamp_muffin_cup(c, x0, y0):
    kur = PAL["kuro"]
    # 7x6 deep concave round cup: top-left wall in deep shadow, lower-right basin lit
    pattern = [
        [-1,  0,  0,  0,  0,  1, -1],
        [ 0,  0,  1,  1,  2,  2,  1],
        [ 0,  1,  1,  2,  3,  3,  2],
        [ 0,  1,  2,  3,  4,  4,  2],
        [ 1,  1,  2,  3,  4,  5,  2],
        [-1,  1,  2,  3,  3,  2, -1],
    ]
    for dy in range(6):
        for dx in range(7):
            idx = pattern[dy][dx]
            if idx >= 0:
                c.put(x0 + dx, y0 + dy, kur[idx])

    # Crisp rim catchlight on the lower-right lip facing top-left light
    c.put(x0 + 2, y0 + 6, kur[4])
    c.put(x0 + 3, y0 + 6, kur[5])
    c.put(x0 + 4, y0 + 6, kur[5])
    c.put(x0 + 5, y0 + 6, kur[4])
    c.put(x0 + 6, y0 + 5, kur[5])
    c.put(x0 + 7, y0 + 3, kur[4])
    c.put(x0 + 7, y0 + 4, kur[4])


def make_muffin_pan_rack():
    c = SpriteCanvas(32, 32)
    kur = PAL["kuro"]
    wod = PAL["wood"]
    ced = PAL["cedar"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Contact shadow beneath squat oak rack
    c.rect(3, 28, 28, 29, pav[0])
    c.hline(4, 27, 30, pav[0])
    c.rect(4, 28, 27, 29, ink[0])

    # 2. Rear oak crossbar & rear upright cheeks of the squat oak rack
    c.rect(4, 10, 27, 14, wod[0])
    c.hline(5, 26, 11, ced[5])
    c.hline(5, 26, 12, ced[3])
    c.hline(5, 26, 13, wod[2])

    # Left & right rear oak posts (3/4 top planes at y=9..11)
    c.rect(3, 9, 6, 16, wod[0])
    c.rect(4, 10, 5, 11, ced[6])
    c.rect(4, 12, 5, 15, ced[4])

    c.rect(25, 9, 28, 16, wod[0])
    c.rect(26, 10, 27, 11, ced[5])
    c.rect(26, 12, 27, 15, ced[3])

    # 3. Back dark baking pan tilted upright (x=6..25, y=2..16)
    c.rect(7, 2, 24, 15, kur[0])
    c.rect(6, 3, 25, 15, kur[0])
    # Top thickness plane of tilted back pan
    c.hline(7, 16, 3, kur[6])
    c.hline(17, 24, 3, kur[5])
    # Upper dark pan face + top rims of 2 rear muffin cups peeking out
    c.rect(7, 4, 24, 9, kur[3])
    c.vline(7, 4, 9, kur[4])
    c.vline(24, 4, 9, kur[2])
    for cx0 in (8, 17):
        c.hline(cx0 + 1, cx0 + 5, 5, kur[0])
        c.hline(cx0, cx0 + 6, 6, kur[0])
        c.put(cx0 + 4, 6, kur[1])
        c.put(cx0 + 5, 6, kur[2])

    # 4. Middle oak slot divider teeth on left and right sides (separates the 2 pans)
    c.rect(2, 13, 6, 17, wod[0])
    c.rect(3, 14, 5, 15, ced[5])
    c.hline(3, 5, 16, ced[3])

    c.rect(25, 13, 29, 17, wod[0])
    c.rect(26, 14, 27, 15, ced[4])
    c.put(28, 14, ced[2])
    c.put(28, 15, wod[2])

    # 5. Front dark baking pan tilted upright (x=6..25, y=7..25)
    c.hline(7, 24, 7, kur[0])
    c.rect(6, 8, 25, 24, kur[0])
    c.hline(7, 24, 25, kur[0])

    # Visible top bevel edge of tilted front pan
    c.hline(7, 15, 8, kur[6])
    c.hline(16, 23, 8, kur[5])
    c.put(24, 8, kur[4])

    # Flat stamped-steel tray surface
    for y in range(9, 25):
        for x in range(7, 25):
            if x + y < 27:
                c.put(x, y, kur[4] if (x == 7 or y == 9) else kur[3])
            elif x + y < 38:
                c.put(x, y, kur[3])
            else:
                c.put(x, y, kur[2])
    c.vline(7, 9, 23, kur[5])
    c.vline(24, 9, 24, kur[1])

    # Four deep round muffin cups clearly visible in a 2x2 grid on the front pan
    stamp_muffin_cup(c, 8, 10)
    stamp_muffin_cup(c, 17, 10)
    stamp_muffin_cup(c, 8, 18)
    stamp_muffin_cup(c, 17, 18)

    # 6. Front squat oak rack cheeks, base skids, and front retainer rail
    # Front bottom rail (y=25..28) with clear 3/4 top ledge at y=25..26
    c.rect(3, 25, 28, 28, wod[0])
    c.hline(5, 17, 25, ced[5])
    c.hline(18, 26, 25, ced[4])
    c.hline(5, 15, 26, ced[4])
    c.hline(16, 26, 26, ced[3])
    c.hline(5, 26, 27, wod[4])
    # Subtle oak woodgrain streaks on front rail
    for gx in (8, 9, 14, 15, 21, 22):
        c.put(gx, 27, wod[3])

    # Left front squat oak cheek & skid foot (x=2..6, y=17..29)
    c.rect(2, 17, 6, 29, wod[0])
    # Top plane of front left cheek (y=18..19)
    c.rect(3, 18, 5, 19, ced[6])
    c.put(5, 19, ced[5])
    # Front face of left cheek (y=20..28)
    c.rect(3, 20, 5, 28, ced[4])
    c.vline(5, 20, 28, ced[3])
    c.vline(3, 21, 27, ced[5])
    c.put(4, 23, wod[4])
    c.put(4, 24, wod[4])
    c.put(4, 26, ced[6])  # Oak dowel pin

    # Right front squat oak cheek & skid foot (x=25..29, y=17..29)
    c.rect(25, 17, 29, 29, wod[0])
    # Top plane of front right cheek (y=18..19)
    c.rect(26, 18, 28, 19, ced[5])
    c.put(28, 19, ced[4])
    # Front face (x=26..27) and shaded right thickness plane (x=28)
    c.rect(26, 20, 27, 28, ced[3])
    c.vline(28, 20, 28, wod[3])
    c.put(27, 22, wod[4])
    c.put(27, 23, wod[4])
    c.put(27, 26, ced[5])  # Oak dowel pin

    return c.img


def make_scalloped_cake_carrier():
    c = SpriteCanvas(32, 32)
    crm = PAL["cream"]
    red = PAL["red"]
    yel = PAL["yellow"]
    wht = PAL["white"]
    stl = PAL["steel"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Contact shadow under scalloped red base and folded-down right flap
    c.ellipse_fill(13.5, 24.4, 12.0, 4.3, pav[0])
    c.ellipse_fill(13.5, 24.4, 10.0, 3.4, ink[0])
    c.ellipse_fill(23.5, 26.2, 6.8, 3.2, pav[0])
    c.ellipse_fill(23.2, 26.2, 5.2, 2.3, ink[0])

    # 2. Scalloped red base platter (cx=13.5, cy=20.4, rx=11.5, ry=4.3)
    base_cx, base_cy, base_rx, base_ry = 13.5, 20.4, 11.5, 4.3
    # Upper platter surface
    for y in range(15, 26):
        for x in range(2, 26):
            dx = (x - base_cx) / base_rx
            dy = (y - base_cy) / base_ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.84:
                    c.put(x, y, red[0])
                elif x + y < 31:
                    c.put(x, y, red[5] if d2 > 0.62 else red[4])
                elif x < 18:
                    c.put(x, y, red[3])
                else:
                    c.put(x, y, red[2])

    # Scalloped front/side skirt of the red base (distinct rounded wave lobes every 4px)
    for x in range(2, 25):
        dx = (x - base_cx) / base_rx
        if abs(dx) > 1.0:
            continue
        y_rim = base_cy + base_ry * math.sqrt(max(0.0, 1.0 - dx * dx))
        phase = ((x - 2) % 4)  # 0=cusp, 1,2,3=plump rounded scallop lobe
        lobe_drop = 2.2 if phase == 0 else (3.6 if phase in (1, 3) else 4.1)
        y_start = int(math.floor(y_rim - 0.4))
        y_end = int(math.floor(y_rim + lobe_drop))
        for y in range(y_start, y_end + 1):
            if x == 2 or x == 24 or y == y_end:
                c.put(x, y, red[0])
            elif y == y_start:
                c.put(x, y, red[5] if x < 13 else red[4])
            elif phase == 0:
                # Vertical scallop indentation crease
                c.put(x, y, red[1] if x > 12 else red[2])
            else:
                if x < 11:
                    c.put(x, y, red[5] if (phase == 1 and y < y_end - 1) else red[4])
                elif x < 18:
                    c.put(x, y, red[4] if phase == 1 else red[3])
                else:
                    c.put(x, y, red[2] if phase == 3 else red[3])

    # 3. Low cream cake carrier body with front-right wall open
    dome_cx, dome_rx = 13.5, 9.6
    top_cy, top_ry = 11.5, 3.4
    bot_cy, bot_ry = 19.6, 3.6

    # 3a. Hollow dark interior cavity visible inside the right-side cutaway
    for y in range(10, 21):
        for x in range(12, 24):
            dx = (x - dome_cx) / dome_rx
            if abs(dx) > 1.0:
                continue
            y_top_back = top_cy - top_ry * math.sqrt(max(0.0, 1.0 - dx * dx))
            y_bot_front = bot_cy + bot_ry * math.sqrt(max(0.0, 1.0 - dx * dx))
            if y_top_back + 1.0 <= y <= y_bot_front - 0.5:
                if y < 16:
                    c.put(x, y, crm[0] if x < 20 else crm[1])
                else:
                    # Red cake platter floor visible inside open section
                    c.put(x, y, red[3] if x < 19 else red[2])

    # Back-right inner pillar rim of carrier
    c.vline(22, 11, 18, crm[2])
    c.vline(23, 11, 19, crm[0])

    # 3b. Closed front-left vertical wall (x=4..12)
    for x in range(4, 13):
        dx = (x - dome_cx) / dome_rx
        if abs(dx) > 1.0:
            continue
        y_t = int(round(top_cy + top_ry * math.sqrt(max(0.0, 1.0 - dx * dx))))
        y_b = int(round(bot_cy + bot_ry * math.sqrt(max(0.0, 1.0 - dx * dx))))
        for y in range(y_t, y_b + 1):
            if x == 4 or x == 12 or y == y_b:
                c.put(x, y, crm[0])
            elif x == 11:
                c.put(x, y, crm[5])  # Crisp lit cut-edge thickness bevel
            elif x in (6, 7):
                c.put(x, y, crm[6] if y < y_b - 2 else crm[5])
            elif x in (5, 8, 9):
                c.put(x, y, crm[5] if y < y_b - 1 else crm[4])
            else:
                c.put(x, y, crm[4])

    # 3c. Low 3/4 top dome plane of the cream carrier (slightly recessed notch above open wedge)
    for y in range(8, 16):
        for x in range(4, 24):
            dx = (x - dome_cx) / (dome_rx - 0.2)
            dy = (y - top_cy) / top_ry
            d2 = dx * dx + dy * dy
            if d2 > 1.0:
                continue
            # Cut away front-right lip slightly so top of cake slice shows cleanly
            if x >= 13 and y >= 13 - (1 if (15 <= x <= 20) else 0):
                continue
            is_cut_lip = (x >= 13 and y == 12 - (1 if (15 <= x <= 20) else 0))
            if d2 > 0.81 or is_cut_lip or (x == 12 and y >= 13):
                c.put(x, y, crm[0])
            else:
                if x < 13 and y < 12:
                    c.put(x, y, crm[6])
                elif x < 18 and y < 13:
                    c.put(x, y, crm[5])
                else:
                    c.put(x, y, crm[4])

    # 4. Wedge of yellow layer cake sitting inside the open right side (x=13..22, y=12..20)
    # Contact shadow of cake slice on red platter
    c.hline(14, 21, 20, red[0])
    c.put(22, 19, red[0])

    # Triangular golden-yellow top frosting/sponge plane of the wedge
    top_wedge = [(13, 15), (19, 12), (22, 14)]
    for y in range(12, 16):
        for x in range(13, 23):
            if point_in_poly(x + 0.1, y + 0.1, top_wedge):
                c.put(x, y, yel[5] if x < 19 else yel[4])
    # Top back dark outline against interior shadow for crisp contrast
    c.put(18, 12, yel[0])
    c.put(19, 12, yel[0])
    c.put(20, 12, yel[0])
    c.put(21, 13, yel[0])
    c.put(22, 13, yel[0])

    # Sliced vertical front-facing side of the yellow layer cake (2 yellow layers + light filling)
    for x in range(13, 23):
        # Top edge slopes slightly from (13, 15) to (22, 14)
        y_slice_top = 15 if x <= 17 else 14
        if x == 13:
            c.vline(13, 15, 19, yel[0])
            continue
        if x == 22:
            c.vline(22, 14, 19, yel[0])
            continue
        # 5 rows of distinct layer cake: sponge (2px) + white cream filling (1px) + sponge (2px)
        c.put(x, y_slice_top + 0, yel[4] if x < 19 else yel[3])
        c.put(x, y_slice_top + 1, yel[3] if (x % 2 == 0) else yel[4])
        c.put(x, y_slice_top + 2, wht[6] if x < 19 else wht[4])
        c.put(x, y_slice_top + 3, yel[4] if x < 18 else yel[3])
        c.put(x, y_slice_top + 4, yel[3] if x < 18 else yel[2])
        c.put(x, y_slice_top + 5, yel[0])

    # 5. Folded-down cream side panel (hinged along front-right base, opening down-right)
    flap_poly = [(15, 23), (24, 20), (30, 24), (28, 27), (21, 29)]
    for y in range(20, 30):
        for x in range(15, 31):
            if point_in_poly(x, y, flap_poly):
                # Check 1px boundary outline
                is_edge = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    if not point_in_poly(x + ox, y + oy, flap_poly):
                        is_edge = True
                        break
                if is_edge:
                    c.put(x, y, crm[0])
                else:
                    # Concave inner cream wall facing upward
                    d_hinge = (y - 23) - (-3.0 / 9.0) * (x - 15)
                    if d_hinge < 1.3:
                        c.put(x, y, crm[3])
                    elif y >= 27 or x >= 28:
                        c.put(x, y, crm[2])  # Outer curved lip bevel
                    elif x < 23:
                        c.put(x, y, crm[5])
                    else:
                        c.put(x, y, crm[4])

    # Two small metal hinge clasps connecting the folded side flap to the carrier rim
    c.put(16, 22, stl[1])
    c.put(17, 22, stl[5])
    c.put(22, 20, stl[1])
    c.put(23, 20, stl[5])

    # 6. Broad upright handle arching across the top center of the cream dome (x=8..19, y=3..10)
    # Cast shadow on dome top underneath the handle arch
    c.hline(10, 17, 10, crm[3])
    c.hline(11, 16, 9, crm[4])

    # Clear transparent open window right beneath the raised grip bar at y=7 (above y=8 dome edge)
    for hx in range(11, 16):
        c.put(hx, 7, (0, 0, 0, 0))

    # Left and right upright handle posts + steel pivot mounts
    c.rect(8, 4, 10, 10, crm[0])
    c.vline(9, 5, 8, crm[5])
    c.put(9, 9, stl[5])
    c.put(9, 10, stl[1])

    c.rect(16, 4, 18, 10, crm[0])
    c.vline(17, 5, 8, crm[4])
    c.put(17, 9, stl[4])
    c.put(17, 10, stl[1])

    # Broad horizontal top handle bar (y=3..6, x=8..18)
    c.hline(9, 17, 3, crm[0])
    c.hline(10, 16, 6, crm[0])
    c.hline(9, 15, 4, crm[6])  # Bright 3/4 top surface of grip
    c.hline(16, 17, 4, crm[5])
    c.hline(9, 14, 5, crm[4])  # Front vertical face of grip
    c.hline(15, 17, 5, crm[3])

    return c.img


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: size must be (32, 32), got {img.size}")
    px = img.load()
    for y in range(32):
        for x in range(32):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: non-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(1632)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-market-carrot-bread-bin": make_carrot_bread_bin(),
        "fa-market-muffin-pan-rack": make_muffin_pan_rack(),
        "fa-market-scalloped-cake-carrier": make_scalloped_cake_carrier(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()