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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


class PixelCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def put(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def composite_mask(self, mask, shade_fn, outline_color):
        for (x, y) in mask:
            if not (0 <= x < self.w and 0 <= y < self.h):
                continue
            is_edge = (
                (x - 1, y) not in mask
                or (x + 1, y) not in mask
                or (x, y - 1) not in mask
                or (x, y + 1) not in mask
            )
            if is_edge:
                self.px[x, y] = outline_color
            else:
                self.px[x, y] = shade_fn(x, y)

    def put_interior(self, mask, x, y, color):
        if (
            (x, y) in mask
            and (x - 1, y) in mask
            and (x + 1, y) in mask
            and (x, y - 1) in mask
            and (x, y + 1) in mask
        ):
            self.put(x, y, color)


def bresenham_points(x0, y0, x1, y1):
    pts = []
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        pts.append((x, y))
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy
    return pts


def sample_bezier_tubes(beziers, w, h):
    samples = []
    for p0, p1, p2, p3, steps in beziers:
        for i in range(steps + 1):
            t = i / steps
            mt = 1.0 - t
            x = (mt ** 3) * p0[0] + 3 * (mt ** 2) * t * p1[0] + 3 * mt * (t ** 2) * p2[0] + (t ** 3) * p3[0]
            y = (mt ** 3) * p0[1] + 3 * (mt ** 2) * t * p1[1] + 3 * mt * (t ** 2) * p2[1] + (t ** 3) * p3[1]
            r = (mt ** 3) * p0[2] + 3 * (mt ** 2) * t * p1[2] + 3 * mt * (t ** 2) * p2[2] + (t ** 3) * p3[2]
            samples.append((x, y, r, t))

    mask = set()
    info = {}
    for py in range(h):
        cy = py + 0.5
        for px in range(w):
            cx = px + 0.5
            best_norm = 999.0
            best_data = None
            for sx, sy, sr, st in samples:
                if sr <= 0:
                    continue
                dx = cx - sx
                dy = cy - sy
                if abs(dx) > sr + 0.5 or abs(dy) > sr + 0.5:
                    continue
                d = math.hypot(dx, dy)
                norm = d / sr
                if norm <= 1.0 and norm < best_norm:
                    best_norm = norm
                    best_data = (dx / sr, dy / sr, st, sr)
            if best_data is not None:
                mask.add((px, py))
                info[(px, py)] = best_data
    return mask, info


def draw_silverwood_bonsai():
    random.seed(101)
    c = PixelCanvas(32, 32)
    asphalt = PAL["asphalt"]
    midori = PAL["midori"]
    moss = PAL["moss"]
    soil = PAL["soil"]
    coolwhite = PAL["coolwhite"]
    teal = PAL["teal"]

    # 1. Opaque contact shadow under the jade dish
    for py in range(25, 31):
        for px in range(3, 29):
            x, y = px + 0.5, py + 0.5
            d = ((x - 16.3) / 12.2) ** 2 + ((y - 27.7) / 2.5) ** 2
            if d <= 0.65:
                c.put(px, py, asphalt[0])
            elif d <= 1.0:
                c.put(px, py, asphalt[1])

    # 2. Shallow jade dish in 3/4 top-down view
    dish_mask = set()
    for py in range(18, 30):
        for px in range(2, 30):
            x, y = px + 0.5, py + 0.5
            in_top = ((x - 16.0) / 13.0) ** 2 + ((y - 22.3) / 3.4) ** 2 <= 1.0
            in_mid = ((x - 16.0) / 12.2) ** 2 + ((y - 23.8) / 3.2) ** 2 <= 1.0
            in_bot = ((x - 16.0) / 11.2) ** 2 + ((y - 25.1) / 2.8) ** 2 <= 1.0
            in_foot_l = 6 <= px <= 9 and 27 <= py <= 29
            in_foot_r = 22 <= px <= 25 and 27 <= py <= 29
            if in_top or in_mid or in_bot or in_foot_l or in_foot_r:
                dish_mask.add((px, py))

    def shade_dish(px, py):
        x, y = px + 0.5, py + 0.5
        d_top = ((x - 16.0) / 13.0) ** 2 + ((y - 22.3) / 3.4) ** 2
        d_soil = ((x - 16.0) / 10.6) ** 2 + ((y - 22.4) / 2.15) ** 2

        if d_soil <= 1.0:
            # Soil & moss mound inside dish, shaded under trunk
            if x > 12.5 and y > 21.8:
                return soil[1] if (px + py) % 3 == 0 else soil[0]
            if x < 11.5 and y < 22.5:
                return moss[3] if (px * 3 + py) % 4 == 0 else moss[2]
            return moss[2] if (px + py) % 2 == 0 else moss[1]

        if d_top <= 1.0:
            # Visible 3/4 top rim lip of the shallow jade dish
            if y < 22.0:
                if x < 13.0:
                    return midori[6]
                elif x < 20.0:
                    return midori[5]
                return midori[4]
            else:
                if x < 11.0:
                    return midori[7] if x < 8.5 else midori[6]
                elif x < 19.0:
                    return midori[5]
                elif x < 24.0:
                    return midori[4]
                return midori[3]

        # Front vertical curved ceramic wall & feet
        if py >= 28:
            return midori[3] if px < 12 else midori[1]
        if x < 10.5:
            return midori[5] if py <= 25 else midori[4]
        elif x < 17.5:
            return midori[4] if py <= 25 else midori[3]
        elif x < 22.5:
            return midori[3] if py <= 25 else midori[2]
        else:
            return midori[2] if py <= 25 else midori[1]

    c.composite_mask(dish_mask, shade_dish, midori[0])

    # Extra crisp rim gleam on top-left front lip
    for gx in (7, 8, 9):
        c.put_interior(dish_mask, gx, 24, midori[7])

    # 3. Thick white silverwood trunk bending nearly sideways + gnarled front root
    trunk_beziers = [
        # Main thick trunk: rises left, then bends nearly sideways over the jade dish
        ((11.2, 22.6, 3.0), (4.6, 16.5, 2.8), (12.8, 14.8, 2.35), (23.8, 13.8, 1.75), 90),
        # Upper-left bough feeding Pad 1
        ((9.2, 16.0, 2.0), (8.4, 13.2, 1.75), (8.8, 10.5, 1.6), (9.4, 7.6, 1.45), 40),
        # Small back-left anchor root into moss
        ((10.3, 22.4, 1.9), (8.6, 22.5, 1.5), (7.5, 22.7, 1.2), (6.6, 22.9, 0.95), 25),
        # Gnarled root arching over front rim and gripping front wall of jade dish
        ((11.4, 22.5, 2.05), (12.6, 24.1, 1.95), (14.2, 25.4, 1.65), (14.8, 28.0, 1.15), 45),
        # Left gripping root claw hooking down front rim
        ((12.3, 24.3, 1.6), (10.7, 25.4, 1.4), (10.4, 26.8, 1.25), (10.5, 28.1, 1.05), 35),
        # Right gripping root knuckle on front rim
        ((13.8, 25.0, 1.45), (15.8, 25.6, 1.25), (16.8, 26.4, 1.1), (17.0, 27.4, 0.95), 30),
    ]
    trunk_mask, trunk_info = sample_bezier_tubes(trunk_beziers, 32, 32)

    # Cast contact shadow from gnarled root onto front wall of jade dish
    for (tx, ty) in trunk_mask:
        if ty >= 24:
            for sx, sy in ((tx + 1, ty), (tx + 1, ty + 1), (tx, ty + 1)):
                if (sx, sy) in dish_mask and (sx, sy) not in trunk_mask:
                    c.put_interior(dish_mask, sx, sy, midori[1])

    def shade_trunk(px, py):
        nx, ny, st, _ = trunk_info[(px, py)]
        light = nx * (-0.62) + ny * (-0.78)
        # Subtle twisted silverwood bark grain
        grain = 0.14 * math.sin(px * 0.85 - py * 0.65 + st * 5.0)
        v = light + grain
        if v > 0.42:
            return coolwhite[5]
        elif v > 0.12:
            return coolwhite[4]
        elif v > -0.20:
            return coolwhite[3]
        elif v > -0.52:
            return coolwhite[2]
        return coolwhite[1]

    c.composite_mask(trunk_mask, shade_trunk, coolwhite[0])

    # Crisp bark highlights along upper sideways bend and root knuckle
    for hx, hy in ((8, 15), (9, 15), (11, 14), (12, 14), (13, 14), (15, 14), (12, 24), (13, 25)):
        c.put_interior(trunk_mask, hx, hy, coolwhite[5])

    # 4. Two flat pads of turquoise foliage (strict 3/4 top plane + clustered front face)
    def build_foliage_pad(ellipses, y_top_plane, x_mid):
        pad_mask = set()
        for py in range(32):
            for px in range(32):
                x, y = px + 0.5, py + 0.5
                for cx, cy, rx, ry in ellipses:
                    if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                        pad_mask.add((px, py))
                        break

        def shade_pad(px, py):
            x, y = px + 0.5, py + 0.5
            tuft = ((px * 5 + py * 3) % 7 == 0)
            # Visible flat 3/4 top plane of foliage pad
            if y <= y_top_plane:
                if x < x_mid - 1.0:
                    return teal[5] if (y < y_top_plane - 1.0 or tuft) else teal[4]
                elif x < x_mid + 3.0:
                    return teal[5] if (y < y_top_plane - 1.6 and not tuft) else teal[4]
                else:
                    return teal[4] if y < y_top_plane - 0.8 else teal[3]
            # Front clustered leaf thickness & shaded underside
            elif y <= y_top_plane + 1.4:
                if x < x_mid:
                    return teal[4] if (px % 3 == 0) else teal[3]
                return teal[3] if (px % 3 != 0) else teal[2]
            else:
                if x < x_mid - 1.5:
                    return teal[2]
                return teal[1]

        return pad_mask, shade_pad

    # Pad 1: Upper-left flat foliage pad
    pad1_ellipses = [
        (4.8, 6.2, 3.8, 2.5),
        (8.8, 5.4, 5.0, 3.3),
        (12.6, 6.2, 3.6, 2.5),
        (8.7, 6.7, 6.4, 2.1),
    ]
    pad1_mask, shade_pad1 = build_foliage_pad(pad1_ellipses, y_top_plane=6.0, x_mid=8.5)
    c.composite_mask(pad1_mask, shade_pad1, teal[0])
    # Leaf cluster texture details inside Pad 1
    for tx, ty in ((5, 4), (6, 4), (8, 3), (9, 4), (11, 4)):
        c.put_interior(pad1_mask, tx, ty, teal[5])
    for tx, ty in ((6, 7), (10, 7), (13, 7)):
        c.put_interior(pad1_mask, tx, ty, teal[1])

    # Pad 2: Lower-right flat foliage pad poised over sideways trunk end
    pad2_ellipses = [
        (20.6, 12.0, 3.5, 2.4),
        (24.0, 11.2, 4.7, 3.2),
        (27.3, 12.0, 3.3, 2.4),
        (23.9, 12.5, 5.8, 2.0),
    ]
    pad2_mask, shade_pad2 = build_foliage_pad(pad2_ellipses, y_top_plane=11.8, x_mid=23.5)
    c.composite_mask(pad2_mask, shade_pad2, teal[0])
    for tx, ty in ((20, 10), (22, 9), (23, 10), (25, 10)):
        c.put_interior(pad2_mask, tx, ty, teal[5])
    for tx, ty in ((21, 13), (25, 13), (27, 13)):
        c.put_interior(pad2_mask, tx, ty, teal[1])

    return c.img


def draw_leaf_fan():
    random.seed(202)
    c = PixelCanvas(48, 32)
    asphalt = PAL["asphalt"]
    cream = PAL["cream"]
    wood = PAL["wood"]
    green = PAL["green"]
    yellow = PAL["yellow"]

    # 1. Opaque ground contact shadow
    for py in range(24, 31):
        for px in range(7, 41):
            x, y = px + 0.5, py + 0.5
            d1 = ((x - 24.3) / 15.2) ** 2 + ((y - 27.0) / 2.3) ** 2
            d2 = ((x - 24.2) / 7.8) ** 2 + ((y - 28.8) / 2.0) ** 2
            d = min(d1, d2)
            if d <= 0.65:
                c.put(px, py, asphalt[0])
            elif d <= 1.0:
                c.put(px, py, asphalt[1])

    # 2. Low forked stand (rear plinth + outward forked cradle horns)
    stand_beziers = [
        # Left forked cradle horn sweeping out and up
        ((16.0, 24.8, 2.3), (12.2, 24.2, 2.1), (9.8, 22.4, 1.85), (8.6, 19.6, 1.45), 40),
        # Right forked cradle horn sweeping out and up
        ((32.0, 24.8, 2.3), (35.8, 24.2, 2.1), (38.2, 22.4, 1.85), (39.4, 19.6, 1.45), 40),
    ]
    stand_mask, _ = sample_bezier_tubes(stand_beziers, 48, 32)
    for py in range(21, 28):
        for px in range(11, 37):
            x, y = px + 0.5, py + 0.5
            if ((x - 24.0) / 12.6) ** 2 + ((y - 24.4) / 2.8) ** 2 <= 1.0:
                stand_mask.add((px, py))
            if (11 <= px <= 14 or 33 <= px <= 36) and 25 <= py <= 27:
                stand_mask.add((px, py))

    def shade_stand(px, py):
        x, y = px + 0.5, py + 0.5
        # Recessed wooden cradle groove where the fan sits
        if 15 <= px <= 32 and 22 <= py <= 23:
            return wood[2] if px < 24 else wood[1]
        # 3/4 top plane of stand & fork horns
        if py <= 23 or (py <= 21 and (px <= 12 or px >= 35)):
            if x < 18.0:
                return cream[6] if py <= 20 else cream[5]
            elif x < 30.0:
                return cream[4]
            else:
                return cream[4] if py <= 20 else cream[3]
        # Front vertical face of low stand
        if x < 16.0:
            return cream[4] if py <= 25 else cream[3]
        elif x < 31.0:
            return cream[3] if py <= 25 else cream[2]
        return cream[2] if py <= 25 else cream[1]

    c.composite_mask(stand_mask, shade_stand, cream[0])

    # 3. Seven overlapping emerald leaf blades spreading from one pivot (3/4 tilted canopy)
    cx_piv, cy_piv = 24.0, 20.4
    foreshorten_y = 0.79
    blade_len = 22.8
    angles_deg = [-77.0, -51.3, -25.7, 0.0, 25.7, 51.3, 77.0]

    def build_blade(idx):
        ang = math.radians(angles_deg[idx])
        sin_a, cos_a = math.sin(ang), math.cos(ang)
        b_mask = set()
        b_uv = {}

        for py in range(1, 25):
            for px in range(1, 47):
                fx = (px + 0.5) - cx_piv
                fy = (cy_piv - (py + 0.5)) / foreshorten_y
                u = fx * sin_a + fy * cos_a
                v = -fx * cos_a + fy * sin_a
                if -0.8 <= u <= blade_len:
                    t = max(0.0, min(1.0, u / blade_len))
                    half_w = 4.95 * math.sin(math.pi * (t ** 0.76)) * (1.0 - 0.14 * t) + 1.55 * ((1.0 - t) ** 2)
                    if t > 0.88:
                        half_w = max(half_w, 0.75 * (1.0 - (t - 0.88) / 0.13))
                    # Subtle 3/4 lower-edge thickness on outer reclining blades
                    extra_bot = 0.0
                    if idx == 0 and v < 0:
                        extra_bot = 0.55 * math.sin(math.pi * t)
                    elif idx == 6 and v > 0:
                        extra_bot = 0.55 * math.sin(math.pi * t)

                    if -half_w - (extra_bot if idx == 0 else 0.0) <= v <= half_w + (extra_bot if idx == 6 else 0.0):
                        b_mask.add((px, py))
                        b_uv[(px, py)] = (t, v, half_w)

        # Ensure unbroken spine to crisp pointed tip
        tip_x = int(round(cx_piv + blade_len * sin_a - 0.5))
        tip_y = int(round(cy_piv - blade_len * cos_a * foreshorten_y - 0.5))
        piv_x = int(round(cx_piv - 0.5))
        piv_y = int(round(cy_piv - 0.5))
        for sx, sy in bresenham_points(piv_x, piv_y, tip_x, tip_y):
            if 0 <= sx < 48 and 0 <= sy < 32:
                b_mask.add((sx, sy))
                if (sx, sy) not in b_uv:
                    b_uv[(sx, sy)] = (0.95, 0.0, 1.0)

        def shade_blade(px, py):
            t, v, hw = b_uv.get((px, py), (0.5, 0.0, 3.0))
            # Central emerald leaf midrib
            if abs(v) <= 0.58 and 0.14 <= t <= 0.86:
                return green[5] if idx <= 4 else green[4]

            # Diagonal lateral leaf veins
            vein_wave = abs(((t * 11.0 - abs(v) * 0.45) % 2.2) - 1.1)
            is_vein = vein_wave < 0.22 and 0.22 <= t <= 0.80 and abs(v) < hw * 0.78

            # 3D keeled leaf facet normal combined with top-left global lighting
            # Left/upper half of each blade faces more toward top-left light than right/lower half
            facet_dir = -1.0 if v < 0 else 1.0
            # Rotate facet normal into screen space to check top-left light (-0.65, -0.76)
            nx = facet_dir * cos_a * 0.55 + sin_a * 0.35
            ny = facet_dir * sin_a * 0.55 - cos_a * 0.45
            light = nx * (-0.65) + ny * (-0.76) + (t - 0.35) * 0.28

            # Outer lower thickness bevel on horizontal blades
            if (idx == 0 and v < -hw * 0.72) or (idx == 6 and v > hw * 0.72):
                return green[1]

            if is_vein:
                return green[5] if light > 0.08 else green[4]

            if light > 0.34:
                return green[5] if t > 0.48 else green[4]
            elif light > 0.05:
                return green[4]
            elif light > -0.22:
                return green[3]
            elif light > -0.46:
                return green[2]
            return green[1]

        return b_mask, shade_blade

    # Draw in symmetric overlap order: outer pair (0,6) -> (1,5) -> (2,4) -> crown center blade (3)
    all_blades_mask = set()
    for layer_indices in ((0, 6), (1, 5), (2, 4), (3,)):
        for idx in layer_indices:
            b_mask, shade_b = build_blade(idx)
            # Cast 1px overlap shadow onto already-drawn underlying blades
            for (bx, by) in b_mask:
                for ox, oy in ((bx + 1, by + 1), (bx + 1, by), (bx, by + 1)):
                    if (ox, oy) in all_blades_mask and (ox, oy) not in b_mask:
                        if c.get(ox, oy) != green[0]:
                            c.put(ox, oy, green[1])
            c.composite_mask(b_mask, shade_b, green[0])
            all_blades_mask |= b_mask

    # 4. Front prongs of forked stand locking over outer leaf stems
    front_prongs = set()
    for py in range(20, 25):
        for px in range(11, 15):
            if ((px + 0.5 - 12.8) / 1.8) ** 2 + ((py + 0.5 - 22.3) / 2.3) ** 2 <= 1.0:
                front_prongs.add((px, py))
        for px in range(33, 37):
            if ((px + 0.5 - 35.2) / 1.8) ** 2 + ((py + 0.5 - 22.3) / 2.3) ** 2 <= 1.0:
                front_prongs.add((px, py))

    def shade_prong(px, py):
        if px < 24:
            return cream[6] if py <= 21 else cream[4]
        return cream[4] if py <= 21 else cream[2]

    c.composite_mask(front_prongs, shade_prong, cream[0])

    # 5. Prominent sculpted ivory front foot in 3/4 top-down view (top plane + carved front apron)
    foot_mask = set()
    for py in range(22, 30):
        for px in range(17, 31):
            x, y = px + 0.5, py + 0.5
            # Broad 3/4 top plane & front body widening slightly forward
            half_w = 5.6 + (y - 22.0) * 0.15
            if abs(x - 24.0) <= half_w:
                # Decorative carved bottom arch notch at front center
                if py == 29 and 22 <= px <= 25:
                    continue
                if py == 22 and (px <= 18 or px >= 29):
                    continue
                foot_mask.add((px, py))

    def shade_ivory_foot(px, py):
        x = px + 0.5
        # Visible 3/4 top plane of the ivory front foot (y = 23..25)
        if py <= 25:
            if py == 23 and 20 <= px <= 27:
                return cream[3]  # subtle contact shadow directly under gold pivot
            if x < 22.5:
                return cream[6]
            elif x < 26.5:
                return cream[5]
            return cream[4]
        # Front bevel ridge (y = 26)
        if py == 26:
            return cream[5] if x < 24.0 else cream[3]
        # Carved vertical front face (y = 27..28)
        if x < 21.5:
            return cream[4]
        elif x < 26.0:
            return cream[3]
        return cream[2] if py == 27 else cream[1]

    c.composite_mask(foot_mask, shade_ivory_foot, cream[0])

    # 6. One ornate gold pivot clasp above the stand's ivory front foot
    pivot_mask = set()
    for py in range(17, 24):
        for px in range(20, 28):
            x, y = px + 0.5, py + 0.5
            if ((x - 24.0) / 3.9) ** 2 + ((y - 20.3) / 3.1) ** 2 <= 1.0:
                pivot_mask.add((px, py))

    def shade_pivot(px, py):
        x, y = px + 0.5, py + 0.5
        # 3/4 domed top plane of gold pivot
        if y < 20.5:
            if x < 23.8 and y < 19.8:
                return yellow[5]
            elif x < 25.2:
                return yellow[4]
            return yellow[3]
        # Lower front cylinder rim of gold pivot
        if x < 22.8:
            return yellow[3]
        elif x < 25.2:
            return yellow[2]
        return yellow[1]

    c.composite_mask(pivot_mask, shade_pivot, yellow[0])
    c.put_interior(pivot_mask, 22, 18, yellow[5])
    c.put_interior(pivot_mask, 23, 18, yellow[5])

    return c.img


def draw_dew_catcher():
    random.seed(303)
    c = PixelCanvas(32, 48)
    asphalt = PAL["asphalt"]
    foliage = PAL["foliage"]
    blue = PAL["blue"]
    glass = PAL["glass"]
    steel = PAL["steel"]

    # 1. Opaque ground contact shadow
    for py in range(38, 47):
        for px in range(3, 29):
            x, y = px + 0.5, py + 0.5
            d1 = ((x - 16.3) / 12.3) ** 2 + ((y - 41.5) / 3.6) ** 2
            d2 = ((x - 16.2) / 10.2) ** 2 + ((y - 43.8) / 2.5) ** 2
            d = min(d1, d2)
            if d <= 0.68:
                c.put(px, py, asphalt[0])
            elif d <= 1.0:
                c.put(px, py, asphalt[1])

    # 2. Heavy green foot + spreading roots framing the front
    foot_beziers = [
        # Left thick front root curving around pot cavity
        ((8.5, 31.0, 3.2), (5.5, 35.5, 2.8), (5.4, 40.2, 2.4), (7.8, 43.6, 1.85), 45),
        # Left outer rootlet spur for heavy rooted base
        ((5.8, 37.8, 1.9), (4.4, 39.2, 1.6), (3.7, 40.5, 1.35), (3.5, 41.6, 1.1), 25),
        # Right thick front root curving around pot cavity
        ((23.5, 31.0, 3.2), (26.5, 35.5, 2.8), (26.6, 40.2, 2.4), (24.2, 43.6, 1.85), 45),
        # Right outer rootlet spur
        ((26.2, 37.8, 1.9), (27.6, 39.2, 1.6), (28.3, 40.5, 1.35), (28.5, 41.6, 1.1), 25),
    ]
    foot_mask, foot_info = sample_bezier_tubes(foot_beziers, 32, 48)

    # Heavy bulbous green pedestal rising beneath the silver leaf
    for py in range(22, 39):
        for px in range(4, 28):
            x, y = px + 0.5, py + 0.5
            in_stem = ((x - 16.0) / 8.2) ** 2 + ((y - 25.5) / 4.2) ** 2 <= 1.0
            in_bulb = ((x - 16.0) / 11.2) ** 2 + ((y - 31.5) / 5.6) ** 2 <= 1.0
            if in_stem or in_bulb:
                foot_mask.add((px, py))

    def shade_green_foot(px, py):
        x, y = px + 0.5, py + 0.5
        # Recessed dark cradle pocket behind the collecting pot
        if 10.5 <= x <= 21.5 and y >= 31.5:
            return foliage[1] if x > 15.5 else foliage[2]

        if (px, py) in foot_info:
            nx, ny, st, _ = foot_info[(px, py)]
            light = nx * (-0.65) + ny * (-0.75)
            if x > 18.0:
                light -= 0.25  # right root receives less global top-left light
            if light > 0.45:
                return foliage[6]
            elif light > 0.15:
                return foliage[5]
            elif light > -0.15:
                return foliage[4]
            elif light > -0.45:
                return foliage[3]
            elif light > -0.70:
                return foliage[2]
            return foliage[1]

        # Heavy bulbous pedestal shoulders under leaf
        nx = (x - 16.0) / 11.2
        ny = (y - 30.0) / 6.5
        light = nx * (-0.68) + ny * (-0.55)
        rib = 0.12 * math.sin(px * 1.1)
        v = light + rib
        if v > 0.48:
            return foliage[6]
        elif v > 0.20:
            return foliage[5]
        elif v > -0.08:
            return foliage[4]
        elif v > -0.35:
            return foliage[3]
        elif v > -0.60:
            return foliage[2]
        return foliage[1]

    c.composite_mask(foot_mask, shade_green_foot, foliage[0])

    # 3. Squat blue collecting pot nestled between the roots in front
    pot_mask = set()
    for py in range(33, 46):
        for px in range(9, 23):
            x, y = px + 0.5, py + 0.5
            in_rim = ((x - 16.0) / 5.7) ** 2 + ((y - 35.4) / 2.3) ** 2 <= 1.0
            in_belly = ((x - 16.0) / 6.7) ** 2 + ((y - 39.9) / 4.8) ** 2 <= 1.0 and py <= 44
            if in_rim or in_belly:
                pot_mask.add((px, py))

    def shade_blue_pot(px, py):
        x, y = px + 0.5, py + 0.5
        d_water = ((x - 16.0) / 4.2) ** 2 + ((y - 35.5) / 1.35) ** 2
        d_rim = ((x - 16.0) / 5.7) ** 2 + ((y - 35.4) / 2.3) ** 2

        # Collected dew pool inside 3/4 pot opening
        if d_water <= 1.0:
            r_rip = abs(math.hypot((x - 16.0) / 2.2, (y - 35.6) / 0.85) - 0.85)
            if r_rip < 0.28:
                return glass[6]
            return glass[5] if x < 16.5 else glass[4]

        # Open ceramic pot rim (3/4 top plane)
        if d_rim <= 1.0:
            if x < 14.5:
                return blue[5]
            elif x < 18.5:
                return blue[4] if y > 35.4 else blue[3]
            return blue[3] if y > 35.4 else blue[2]

        # Squat rounded ceramic belly (front face)
        if py == 38 and 11 <= px <= 20:
            return blue[2] if x < 16.0 else blue[1]  # subtle neck crease under rim

        nx = (x - 16.0) / 6.7
        ny = (y - 39.8) / 4.8
        light = nx * (-0.68) + ny * (-0.52)
        if light > 0.42:
            return blue[5]
        elif light > 0.14:
            return blue[4]
        elif light > -0.18:
            return blue[3]
        elif light > -0.48:
            return blue[2]
        return blue[1]

    c.composite_mask(pot_mask, shade_blue_pot, blue[0])
    # Specular ceramic gleam & bright water splash point
    c.put_interior(pot_mask, 11, 39, blue[5])
    c.put_interior(pot_mask, 12, 39, blue[5])
    c.put_interior(pot_mask, 15, 35, glass[6])
    c.put_interior(pot_mask, 16, 36, glass[5])

    # Re-assert front-most inner root toe tips hugging the lower sides of the pot
    front_toes = set()
    for py in range(41, 45):
        for px in range(5, 10):
            if ((px + 0.5 - 7.4) / 2.2) ** 2 + ((py + 0.5 - 43.0) / 1.8) ** 2 <= 1.0:
                front_toes.add((px, py))
        for px in range(22, 27):
            if ((px + 0.5 - 24.6) / 2.2) ** 2 + ((py + 0.5 - 43.0) / 1.8) ** 2 <= 1.0:
                front_toes.add((px, py))

    def shade_toes(px, py):
        if px < 16:
            return foliage[5] if py <= 42 else foliage[4]
        return foliage[3] if py <= 42 else foliage[2]

    c.composite_mask(front_toes, shade_toes, foliage[0])

    # 4. Broad cupped silver leaf rising above heavy green foot with low pointed tip
    leaf_mask = set()
    leaf_geom = {}
    max_dx = 13.4

    for py in range(1, 33):
        for px in range(2, 30):
            x, y = px + 0.5, py + 0.5
            dx = abs(x - 16.0)
            if dx > max_dx:
                continue
            un = dx / max_dx

            # Arched cordate back rim of broad leaf
            cleft = 1.6 * (max(0.0, 1.0 - dx / 3.8) ** 1.6)
            y_top = 1.8 + cleft + 10.6 * (un ** 2.25)

            # Front rim lip dipping down into low pointed funnel tip at (16.0, 31.4)
            y_lip = 31.4 - 18.0 * (un ** 0.72)

            # Visible 3D convex exterior underside wall thickness below front lip
            thick = 4.6 * math.sin(math.pi * (un ** 0.85))
            y_bot = y_lip + thick

            if y_top <= y <= y_bot:
                leaf_mask.add((px, py))
                leaf_geom[(px, py)] = (x, y, dx, un, y_top, y_lip, y_bot)

    # Guarantee sharp connected drip-tip at y=30..31 right above pot opening
    for ty in (28, 29, 30, 31):
        for tx in (15, 16):
            leaf_mask.add((tx, ty))
            if (tx, ty) not in leaf_geom:
                leaf_geom[(tx, ty)] = (tx + 0.5, ty + 0.5, 0.5, 0.04, 3.4, 31.4, 31.4)

    # Cast shadow from overhanging silver leaf onto upper green pedestal
    for (lx, ly) in leaf_mask:
        for sy in (ly + 1, ly + 2):
            if (lx, sy) in foot_mask and (lx, sy) not in leaf_mask and (lx, sy) not in pot_mask:
                c.put_interior(foot_mask, lx, sy, foliage[1])

    def shade_silver_leaf(px, py):
        x, y, dx, un, y_top, y_lip, y_bot = leaf_geom[(px, py)]
        signed_x = x - 16.0

        # Zone A: Upturned rolled back rim + concave cupped top basin (y <= y_lip)
        if y <= y_lip:
            # Rolled upper-back rim lip
            if y <= y_top + 1.5:
                return steel[6] if signed_x < 3.0 else steel[5]

            # Crisp front-lip ridge separating concave basin from convex underside
            if y >= y_lip - 1.25:
                return steel[6] if signed_x <= 0.8 else steel[4]

            # Central sunken dew channel running down into pointed tip
            if dx <= 0.95:
                if py in (20, 21, 25, 26) and px == 15:
                    return glass[5]  # trickling dew bead inside silver channel
                return steel[3] if y > 22.0 else steel[2]

            # Herringbone curved silver leaf veins inside concave bowl
            vein_phase = abs(((y * 0.24 - dx * 0.22) % 1.0) - 0.5)
            is_vein = vein_phase < 0.11 and dx > 1.8 and y < y_lip - 2.0

            # Concave shading: left inner slope tilts away from top-left light; right inner slope catches it!
            if signed_x < 0:
                if is_vein:
                    return steel[4]
                return steel[2] if (y < 14.0 and dx < 8.5) else steel[3]
            else:
                if is_vein:
                    return steel[4]
                if 2.2 <= dx <= 9.5 and y < y_lip - 2.5:
                    return steel[6]
                return steel[5]

        # Zone B: Convex exterior underside cheek of cupped silver leaf (y_lip < y <= y_bot)
        depth_t = (y - y_lip) / max(1.0, y_bot - y_lip)
        if signed_x < 0:
            # Left exterior cheek faces top-left light
            if depth_t < 0.42:
                return steel[5]
            elif depth_t < 0.78:
                return steel[4]
            return steel[3]
        else:
            # Right exterior cheek turns into bottom-right shadow
            if depth_t < 0.40:
                return steel[2]
            return steel[1]

    c.composite_mask(leaf_mask, shade_silver_leaf, steel[0])

    # Crisp silver ridge highlight down the low pointed spout tip
    c.put_interior(leaf_mask, 15, 28, steel[6])
    c.put_interior(leaf_mask, 15, 29, steel[6])
    c.put(15, 30, steel[5])

    # 5. Gleaming dew droplet falling from low pointed tip into the squat blue pot
    c.put(15, 32, glass[5])
    c.put(16, 32, glass[0])
    c.put(15, 33, glass[6])
    c.put(16, 33, glass[4])
    c.put(15, 34, glass[5])
    c.put(16, 34, glass[2])

    return c.img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({r}, {g}, {b}) at ({x}, {y}) is not in locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-silverwood-bonsai", (32, 32), draw_silverwood_bonsai()),
        ("fa-elven-leaf-fan", (48, 32), draw_leaf_fan()),
        ("fa-elven-dew-catcher", (32, 48), draw_dew_catcher()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()