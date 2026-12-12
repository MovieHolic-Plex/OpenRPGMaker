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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in RAMPS.values() for c in ramp}


class PixelCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set_px(self, x, y, rgba):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = rgba

    def hline(self, x1, x2, y, rgba):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set_px(x, y, rgba)

    def vline(self, x, y1, y2, rgba):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set_px(x, y, rgba)

    def line(self, x0, y0, x1, y1, rgba):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set_px(x0, y0, rgba)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def make_mask(self, pred):
        return [[bool(pred(x, y)) for x in range(self.w)] for y in range(self.h)]

    def poly_mask(self, pts):
        m_img = Image.new("1", (self.w, self.h), 0)
        draw = ImageDraw.Draw(m_img)
        draw.polygon(pts, fill=1)
        mp = m_img.load()
        return [[bool(mp[x, y]) for x in range(self.w)] for y in range(self.h)]

    def paint_masked(self, mask, outline_rgba, shade_fn):
        for y in range(self.h):
            for x in range(self.w):
                if not mask[y][x]:
                    continue
                is_edge = (
                    x == 0
                    or x == self.w - 1
                    or y == 0
                    or y == self.h - 1
                    or not mask[y - 1][x]
                    or not mask[y + 1][x]
                    or not mask[y][x - 1]
                    or not mask[y][x + 1]
                )
                if is_edge:
                    self.set_px(x, y, outline_rgba)
                else:
                    self.set_px(x, y, shade_fn(x, y))


def draw_cherry_stone_castanets():
    c = PixelCanvas(48, 32)
    wood = RAMPS["wood"]
    straw = RAMPS["straw"]
    red = RAMPS["red"]
    brick = RAMPS["brick"]
    kinari = RAMPS["kinari"]
    cream = RAMPS["cream"]
    foliage = RAMPS["foliage"]
    pavement = RAMPS["pavement"]
    ink = RAMPS["ink"]

    # 1. Soft opaque contact shadow under curved rocker
    for y in range(27, 31):
        for x in range(5, 43):
            d_outer = ((x - 23.5) / 18.2) ** 2 + ((y - 28.9) / 1.8) ** 2
            d_inner = ((x - 23.5) / 13.0) ** 2 + ((y - 28.8) / 1.15) ** 2
            if d_inner <= 1.0:
                c.set_px(x, y, ink[0])
            elif d_outer <= 1.0:
                c.set_px(x, y, pavement[0])

    # 2. Single curved wooden/cherry-stone rocker base (3/4 top deck + curved front rail)
    def yc_fn(x):
        return 25.0 - 0.0135 * ((x - 23.5) ** 2)

    def rocker_pred(x, y):
        if x < 2 or x > 45:
            return False
        yc = yc_fn(x)
        y_top = int(round(yc - 3.0))
        y_bot = int(round(yc + 4.0))
        if x in (2, 45):
            return (y_top + 1) <= y <= (y_bot - 2)
        if x in (3, 44):
            return y_top <= y <= (y_bot - 1)
        return y_top <= y <= y_bot

    rocker_mask = c.make_mask(rocker_pred)

    def rocker_shade(x, y):
        yc = yc_fn(x)
        y_ridge = int(round(yc))
        if y < y_ridge:
            # Top deck of the curved rocker
            if (7 <= x <= 21) or (26 <= x <= 40):
                # Under-seat cast shadow on deck
                return wood[3] if x < 24 else wood[2]
            if x < 10:
                return wood[6]
            if x < 26:
                return wood[5]
            return wood[4]
        elif y == y_ridge:
            # 3/4 bevel ridge
            if x < 16:
                return wood[6]
            if x < 34:
                return wood[5]
            return wood[4]
        else:
            # Curved front vertical thickness with carved wood grain
            dy = y - y_ridge
            if dy == 1:
                return wood[4] if x < 24 else wood[3]
            if dy == 2:
                if (x + y) % 7 == 0:
                    return wood[4] if x < 26 else wood[3]
                return wood[3] if x < 22 else wood[2]
            return wood[2] if x < 16 else wood[1]

    c.paint_masked(rocker_mask, wood[0], rocker_shade)

    # Scroll end highlights & anchor dowel pins on rocker front
    c.set_px(3, 18, wood[6])
    c.set_px(4, 18, wood[6])
    c.set_px(43, 18, wood[5])
    for px_pin in (13, 14, 33, 34):
        py_pin = int(round(yc_fn(px_pin))) + 2
        c.set_px(px_pin, py_pin, straw[4] if px_pin in (13, 33) else wood[1])

    # 3. Joined green stems rising from back of both cherries into a shared handle
    stem_pts_left = [(13, 12), (16, 12), (18, 8), (20, 5), (22, 4), (19, 3), (16, 6), (14, 9)]
    stem_pts_right = [(31, 12), (34, 12), (33, 9), (31, 6), (28, 3), (25, 4), (27, 5), (29, 8)]
    mask_sl = c.poly_mask(stem_pts_left)
    mask_sr = c.poly_mask(stem_pts_right)

    def handle_bar_pred(x, y):
        if 17 <= x <= 30 and 1 <= y <= 4:
            if y == 1 and (x < 19 or x > 28):
                return False
            if y == 4 and (x == 17 or x == 30):
                return False
            return True
        return False

    mask_hb = c.make_mask(handle_bar_pred)

    # Small sprout leaf at handle right knot
    leaf_pts = [(30, 3), (33, 2), (36, 3), (35, 5), (32, 5)]
    mask_leaf = c.poly_mask(leaf_pts)

    stem_mask = [
        [mask_sl[y][x] or mask_sr[y][x] or mask_hb[y][x] or mask_leaf[y][x] for x in range(48)]
        for y in range(32)
    ]

    def stem_shade(x, y):
        if x >= 31 and y <= 5:
            return foliage[5] if y <= 3 else foliage[3]
        if y <= 2:
            return foliage[6] if x <= 25 else foliage[5]
        if y == 3:
            return foliage[5] if x <= 26 else foliage[4]
        if x < 24:
            return foliage[5] if x <= 18 else foliage[4]
        return foliage[4] if x <= 29 else foliage[3]

    c.paint_masked(stem_mask, foliage[0], stem_shade)
    # Crisp bright highlight core along the arched stems and shared handle bar
    c.hline(19, 27, 2, foliage[6])
    c.hline(18, 28, 3, foliage[4])
    c.line(15, 10, 19, 4, foliage[5])
    c.line(32, 10, 28, 4, foliage[4])
    c.set_px(33, 3, foliage[6])
    c.set_px(34, 4, foliage[4])

    # 4. Two hollow red cherries forming side-by-side bucket seats
    for cx in (13.5, 33.5):
        def cherry_pred(x, y, cx=cx):
            top_rim = ((x - cx) / 8.5) ** 2 + ((y - 13.0) / 3.3) ** 2 <= 1.0
            lobe_l = ((x - (cx - 2.1)) / 6.5) ** 2 + ((y - 18.0) / 6.7) ** 2 <= 1.0
            lobe_r = ((x - (cx + 2.1)) / 6.5) ** 2 + ((y - 18.0) / 6.7) ** 2 <= 1.0
            return top_rim or lobe_l or lobe_r

        ch_mask = c.make_mask(cherry_pred)

        def cherry_shade(x, y, cx=cx):
            # Front bucket-seat dip in rim
            front_dip = 0.45 if abs(x - cx) < 3.2 and y > 13 else 0.0
            d_hollow = ((x - cx) / 6.2) ** 2 + ((y - (12.9 + front_dip)) / 2.15) ** 2
            d_rim = ((x - cx) / 7.9) ** 2 + ((y - (13.0 + front_dip)) / 3.05) ** 2

            # Hollow seat scoop (concave interior: shaded top-left under back rim, lit bottom-right)
            if d_hollow <= 1.0:
                nx = (x - cx) / 6.2
                ny = (y - 12.9) / 2.15
                if ny < -0.35 or (nx < -0.35 and ny < 0.25):
                    return red[0]
                if ny < 0.1 and nx < 0.2:
                    return brick[2]
                if ny < 0.45 and nx < 0.45:
                    return brick[4]
                if nx > 0.25 and ny > 0.2:
                    return cream[4]
                return kinari[3]

            # 1px dark rim-to-cavity lip edge
            if d_hollow <= 1.28 and y <= 15:
                return red[0] if y <= 13 else red[1]

            # Thick glossy top rim around seat opening
            if d_rim <= 1.0 and y <= 16:
                if x < cx - 1 and y <= 14:
                    return red[5]
                if x < cx + 3:
                    return red[4]
                return red[3]

            # Plump outer cherry shell with double-lobe cleft and top-left lighting
            dx = x - cx
            dy = y - 17.5
            # Center cherry cleft crease on front face
            if abs(dx) < 0.7 and 17 <= y <= 23:
                return red[2] if y <= 19 else red[1]

            if dx < -2.5 and 15 <= y <= 19:
                if -6.0 <= dx <= -4.0 and 16 <= y <= 18:
                    return red[5]
                return red[4]
            if 1.0 <= dx <= 3.0 and 16 <= y <= 18:
                return red[4]
            if dy > 4.8 or dx > 5.5:
                return red[1]
            if dy > 2.2 or dx > 2.5:
                return red[2]
            return red[3]

        c.paint_masked(ch_mask, red[0], cherry_shade)

        # Stem socket tucked cleanly behind back rim of each cherry seat
        sx = 15 if cx < 24 else 32
        c.set_px(sx, 10, foliage[0])
        c.set_px(sx, 11, foliage[3])
        c.set_px(sx - 1 if cx < 24 else sx + 1, 11, foliage[0])

    return c.img


def draw_thimble_hot_air_stove():
    c = PixelCanvas(32, 32)
    pink = RAMPS["pink"]
    yellow = RAMPS["yellow"]
    steel = RAMPS["steel"]
    orange = RAMPS["orange"]
    red = RAMPS["red"]
    cream = RAMPS["cream"]
    pavement = RAMPS["pavement"]
    ink = RAMPS["ink"]

    # 1. Soft opaque contact shadow under the three stove feet
    for y in range(26, 31):
        for x in range(3, 25):
            in_band = ((x - 13.5) / 10.5) ** 2 + ((y - 28.0) / 2.2) ** 2 <= 1.0
            f1 = ((x - 5.2) / 2.5) ** 2 + ((y - 27.2) / 1.3) ** 2 <= 1.0
            f2 = ((x - 13.5) / 3.0) ** 2 + ((y - 29.0) / 1.3) ** 2 <= 1.0
            f3 = ((x - 21.8) / 2.5) ** 2 + ((y - 27.2) / 1.3) ** 2 <= 1.0
            if f1 or f2 or f3:
                c.set_px(x, y, ink[0])
            elif in_band and y >= 27:
                c.set_px(x, y, pavement[0])

    # 2. Loop handle on the right side of the pink teacup (with crisp transparent inner loop)
    def handle_pred(x, y):
        if not (23 <= x <= 30 and 11 <= y <= 20):
            return False
        outer = ((x - 26.2) / 4.1) ** 2 + ((y - 15.5) / 4.8) ** 2 <= 1.0
        hole = 26 <= x <= 27 and 14 <= y <= 17
        return outer and not hole

    handle_mask = c.make_mask(handle_pred)

    def handle_shade(x, y):
        if y <= 12:
            return pink[5] if x <= 27 else pink[4]
        if y <= 14:
            return pink[4] if x <= 28 else pink[3]
        if y >= 19:
            return pink[1]
        return pink[3] if x <= 28 else pink[2]

    c.paint_masked(handle_mask, pink[0], handle_shade)
    c.set_px(27, 12, pink[5])
    c.set_px(28, 12, pink[4])
    c.vline(29, 14, 17, pink[3])
    c.set_px(27, 19, pink[2])

    # 3. Wide pink teacup body (3/4 top rim + wide rounded cup bowl)
    cx_cup = 13.5

    def cup_pred(x, y):
        if y < 3 or y > 25:
            return False
        rim = ((x - cx_cup) / 11.6) ** 2 + ((y - 8.5) / 5.2) ** 2 <= 1.0
        if rim:
            return True
        if 8 <= y <= 25:
            t = max(0.0, (y - 8.5) / 17.0)
            if t <= 1.0:
                hw = 11.6 * math.sqrt(max(0.0, 1.0 - (t ** 2.25)))
                return abs(x - cx_cup) <= hw
        return False

    cup_mask = c.make_mask(cup_pred)

    def cup_shade(x, y):
        d_rim_outer = ((x - cx_cup) / 11.6) ** 2 + ((y - 8.5) / 5.2) ** 2
        # Top porcelain rim ring
        if d_rim_outer <= 1.0:
            if x < cx_cup and y <= 10:
                return pink[5] if x < cx_cup - 3 else pink[4]
            if x < cx_cup + 3 and y > 10:
                return pink[4]
            return pink[3] if y <= 9 else pink[2]

        # Cup front wall with top-left shading
        dx = x - cx_cup
        if dx < -5.5 and y <= 20:
            if -8.5 <= dx <= -6.5 and 13 <= y <= 18:
                return pink[5]
            return pink[4]
        if dx < -1.0 and y <= 22:
            return pink[4] if y <= 17 else pink[3]
        if dx < 4.5 and y <= 23:
            return pink[3] if y <= 20 else pink[2]
        if dx < 8.0 and y <= 22:
            return pink[2]
        return pink[1]

    c.paint_masked(cup_mask, pink[0], cup_shade)

    # Subtle thimble-like dimple texture on the pink porcelain sides
    for dx_d, dy_d, dark_s, light_s in (
        (6, 15, pink[3], pink[5]),
        (8, 17, pink[3], pink[5]),
        (6, 19, pink[2], pink[4]),
        (20, 15, pink[1], pink[3]),
        (22, 17, pink[1], pink[3]),
        (19, 19, pink[1], pink[3]),
    ):
        c.set_px(dx_d, dy_d, dark_s)
        c.set_px(dx_d + 1, dy_d + 1, light_s)

    # 4. Perforated brass steaming tray seated across the teacup rim
    def tray_pred(x, y):
        return ((x - cx_cup) / 9.6) ** 2 + ((y - 8.5) / 3.7) ** 2 <= 1.0

    tray_mask = c.make_mask(tray_pred)

    def tray_shade(x, y):
        d_inner = ((x - cx_cup) / 8.2) ** 2 + ((y - 8.5) / 2.9) ** 2
        if d_inner > 1.0:
            # Recessed brass tray rim bevel
            return yellow[2] if (x < cx_cup and y <= 8) else yellow[4]
        # Flat brass steaming plate
        val = (x - cx_cup) * 0.45 + (y - 8.5) * 0.9
        if val < -2.2:
            return yellow[5]
        if val < 0.8:
            return yellow[4]
        if val < 3.2:
            return yellow[3]
        return yellow[2]

    c.paint_masked(tray_mask, yellow[0], tray_shade)

    # Staggered steam perforations across the brass tray
    holes = [
        (10, 6), (13, 6), (16, 6),
        (7, 8), (10, 8), (13, 8), (16, 8), (19, 8),
        (9, 10), (12, 10), (15, 10), (18, 10),
    ]
    for hx, hy in holes:
        c.set_px(hx, hy, yellow[0])
        if tray_mask[hy][hx + 1]:
            c.set_px(hx + 1, hy, yellow[5])

    # 5. Three squat cast-iron stove feet (left, center-front, right)
    feet_polys = [
        # Left squat foot
        [(5, 21), (8, 22), (7, 27), (3, 27), (3, 25)],
        # Center-front squat foot
        [(11, 24), (16, 24), (16, 29), (11, 29)],
        # Right squat foot
        [(19, 22), (22, 21), (24, 25), (24, 27), (20, 27)],
    ]
    for idx, f_pts in enumerate(feet_polys):
        f_mask = c.poly_mask(f_pts)

        def foot_shade(x, y, idx=idx):
            if idx == 0:
                return steel[4] if x <= 5 and y <= 25 else (steel[3] if x <= 6 else steel[1])
            if idx == 1:
                return steel[4] if x <= 12 and y <= 26 else (steel[3] if x <= 14 else steel[1])
            return steel[3] if x <= 21 and y <= 25 else (steel[2] if x <= 22 else steel[1])

        c.paint_masked(f_mask, steel[0], foot_shade)

    # Explicit highlight pixels on squat feet knees
    c.set_px(4, 25, steel[4])
    c.set_px(5, 23, steel[4])
    c.set_px(12, 25, steel[4])
    c.set_px(13, 25, steel[3])
    c.set_px(21, 23, steel[3])
    c.set_px(22, 25, steel[2])

    # 6. Arched stove firebox opening on front with glowing hot coals/fire
    def bezel_pred(x, y):
        if 8 <= x <= 19 and 22 <= y <= 23:
            return True
        if 9 <= x <= 18 and 17 <= y <= 22:
            return True
        if 10 <= x <= 17 and y == 16:
            return True
        if 11 <= x <= 16 and y == 15:
            return True
        return False

    bezel_mask = c.make_mask(bezel_pred)

    def bezel_shade(x, y):
        if y == 22 and 9 <= x <= 18:
            # Warm fire bounce-light on hearth lip
            return orange[3] if 12 <= x <= 15 else steel[4]
        if x <= 12 and y <= 18:
            return steel[4]
        if x <= 15:
            return steel[3]
        return steel[2]

    c.paint_masked(bezel_mask, steel[0], bezel_shade)

    # Glowing interior fire core
    for y in range(17, 22):
        for x in range(11, 17):
            if y == 17 and x in (11, 16):
                continue
            dist = math.hypot(x - 13.5, (y - 20.3) * 1.15)
            if dist < 1.15:
                col = cream[6]
            elif dist < 1.9:
                col = yellow[5]
            elif dist < 2.55:
                col = yellow[4]
            elif dist < 3.1:
                col = orange[4]
            elif dist < 3.6:
                col = orange[3]
            else:
                col = red[2]
            c.set_px(x, y, col)
    # Bright licking flame tip
    c.set_px(13, 18, yellow[5])
    c.set_px(14, 18, orange[4])

    return c.img


def draw_acorn_shuttlecock():
    c = PixelCanvas(32, 32)
    white = RAMPS["white"]
    coolwhite = RAMPS["coolwhite"]
    cream = RAMPS["cream"]
    straw = RAMPS["straw"]
    wood = RAMPS["wood"]
    cha = RAMPS["cha"]
    cedar = RAMPS["cedar"]
    pavement = RAMPS["pavement"]
    ink = RAMPS["ink"]

    # 1. Ground contact shadow under weighted acorn nose and resting lower feather
    for y in range(25, 30):
        for x in range(3, 27):
            nose_core = ((x - 7.5) / 3.8) ** 2 + ((y - 26.5) / 1.2) ** 2 <= 1.0
            tail_core = ((x - 21.5) / 3.8) ** 2 + ((y - 27.6) / 1.1) ** 2 <= 1.0
            band = ((x - 14.8) / 12.0) ** 2 + ((y - 27.3) / 1.9) ** 2 <= 1.0
            if nose_core or tail_core:
                c.set_px(x, y, ink[0])
            elif band and y >= 26:
                c.set_px(x, y, pavement[0])

    # 2. Five broad white feathers flaring from the acorn cup (shingled bottom-to-top: 5 -> 1)
    feathers = [
        # (index_from_top, polygon_pts, quill_start, quill_end)
        (
            5,
            [(11, 22), (16, 21), (23, 22), (26, 24), (25, 26), (22, 27), (15, 26), (11, 24)],
            (12, 23),
            (23, 25),
        ),
        (
            4,
            [(11, 20), (16, 17), (25, 17), (29, 19), (28, 21), (24, 22), (16, 22), (11, 21)],
            (12, 20),
            (26, 19),
        ),
        (
            3,
            [(11, 18), (16, 12), (26, 11), (30, 13), (30, 15), (26, 17), (16, 17), (11, 19)],
            (12, 18),
            (27, 14),
        ),
        (
            2,
            [(11, 16), (16, 8), (24, 6), (28, 8), (28, 10), (24, 12), (16, 13), (11, 17)],
            (12, 16),
            (25, 9),
        ),
        (
            1,
            [(10, 15), (14, 5), (21, 2), (24, 3), (24, 6), (20, 8), (15, 10), (10, 16)],
            (11, 15),
            (21, 4),
        ),
    ]

    for f_idx, pts, q0, q1 in feathers:
        f_mask = c.poly_mask(pts)
        outline_col = white[0] if f_idx <= 3 else coolwhite[0]

        def feather_shade(x, y, f_idx=f_idx):
            # Upper feathers catch strong top-left light; lower feathers turn into cool shadow
            if f_idx == 1:
                return white[6] if y <= 5 else white[5]
            if f_idx == 2:
                if y <= 7:
                    return white[3]
                return white[6] if y <= 9 else white[5]
            if f_idx == 3:
                if y <= 12:
                    return white[3]
                return white[6] if y <= 14 else white[4]
            if f_idx == 4:
                if y <= 17:
                    return coolwhite[2]
                return white[5] if y <= 19 else coolwhite[3]
            # Feather 5 (bottom-most resting feather)
            if y <= 22:
                return coolwhite[1]
            return white[4] if y <= 24 else coolwhite[2]

        c.paint_masked(f_mask, outline_col, feather_shade)

        # Central feather quill / rachis running down each broad blade
        rachis_col = white[6] if f_idx <= 3 else white[5]
        c.line(q0[0], q0[1], q1[0], q1[1], rachis_col)
        # Warm ivory quill shaft near the acorn collar
        qx_mid = (q0[0] * 2 + q1[0]) // 3
        qy_mid = (q0[1] * 2 + q1[1]) // 3
        c.line(q0[0], q0[1], qx_mid, qy_mid, cream[4] if f_idx <= 3 else cream[3])

    # Shuttlecock woven rib/thread binding ring linking the 5 quills outside the acorn cup
    bind_pts = [(14, 11), (15, 13), (15, 15), (16, 17), (16, 19), (15, 21), (15, 23)]
    for bx, by in bind_pts:
        c.set_px(bx, by, straw[4] if by <= 17 else straw[2])
        c.set_px(bx + 1, by, straw[5] if by <= 16 else straw[3])

    # 3. Inner smooth acorn nut/cork plug seated in the cup collar where quills insert
    def plug_pred(x, y):
        dx = x - 11.2
        dy = y - 19.0
        # Tilted slightly perpendicular to shuttlecock axis
        u = dx * 0.96 - dy * 0.25
        v = dx * 0.25 + dy * 0.96
        return (u / 2.3) ** 2 + (v / 5.2) ** 2 <= 1.0

    plug_mask = c.make_mask(plug_pred)

    def plug_shade(x, y):
        if y <= 16:
            return cedar[6]
        if y <= 19:
            return cedar[5]
        if y <= 22:
            return cedar[4]
        return cedar[2]

    c.paint_masked(plug_mask, cedar[0], plug_shade)

    # 4. Brown scaly acorn cup forming the weighted nose on the left (3/4 top-down dome + rolled rim)
    def acorn_cup_pred(x, y):
        # Woody stem nub at apex on far left
        if 1 <= x <= 3 and 19 <= y <= 21:
            if x == 1 and y == 19:
                return False
            return True
        # Tilted hemispherical acorn cupule covering left side of plug
        dx = x - 8.2
        dy = y - 19.2
        u = dx * 0.96 - dy * 0.26
        v = dx * 0.26 + dy * 0.96
        if u > 2.6:
            return False
        return (u / 5.8) ** 2 + (v / 6.0) ** 2 <= 1.0

    cup_mask = c.make_mask(acorn_cup_pred)

    def acorn_cup_shade(x, y):
        # Woody stem tip on far left
        if x <= 2:
            return wood[5] if y <= 20 else wood[2]

        # Rolled acorn cup collar rim along right edge of cup
        dx = x - 8.2
        dy = y - 19.2
        u = dx * 0.96 - dy * 0.26
        if u > 1.15:
            if y <= 16:
                return cha[6]
            if y <= 19:
                return cha[5]
            if y <= 22:
                return wood[4]
            return wood[2]
        if u > 0.35:
            # Subtle crease behind the rolled acorn cup rim
            return wood[3] if y <= 18 else wood[1]

        # Cross-hatched scaly acorn cupule texture with top-left lighting
        is_scale_peak = ((x + y) % 2 == 0) and ((x - y) % 3 != 0)
        is_scale_groove = ((x + y) % 2 == 1) and (x % 2 == 0)

        if y <= 16 and x <= 9:
            if is_scale_peak:
                return cha[6]
            return wood[4] if is_scale_groove else cha[5]
        if y <= 19:
            if is_scale_peak:
                return cha[5]
            return wood[3] if is_scale_groove else wood[4]
        if y <= 22:
            if is_scale_peak:
                return wood[4]
            return wood[1] if is_scale_groove else wood[2]
        return wood[1]

    c.paint_masked(cup_mask, wood[0], acorn_cup_shade)

    # Extra crisp specular scale highlights on top-left dome of the acorn cup
    c.set_px(5, 15, cha[6])
    c.set_px(7, 15, cha[6])
    c.set_px(6, 16, cha[5])
    c.set_px(9, 15, cha[6])

    return c.img


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Invalid image mode {img.mode}; expected RGBA")
    if img.size != expected_size:
        raise ValueError(f"Invalid size {img.size}; expected {expected_size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Disallowed RGB {(r, g, b)} at ({x}, {y})")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cherry-stone-castanets", (48, 32), draw_cherry_stone_castanets),
        ("fa-thimble-hot-air-stove", (32, 32), draw_thimble_hot_air_stove),
        ("fa-acorn-shuttlecock", (32, 32), draw_acorn_shuttlecock),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()