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


PAL = {
    ramp: [hex_to_rgba(c) for c in shades]
    for ramp, shades in PALETTE_HEX.items()
}

VALID_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for shades in PAL.values()
    for rgba in shades
}


class PixelCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def set(self, x, y, color):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            self.px[ix, iy] = color

    def get(self, x, y):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            return self.px[ix, iy]
        return (0, 0, 0, 0)

    def rect(self, x0, y0, x1, y1, color):
        self.draw.rectangle([int(x0), int(y0), int(x1), int(y1)], fill=color)

    def poly(self, pts, color):
        self.draw.polygon([(int(x), int(y)) for x, y in pts], fill=color)

    def bridge_and_stamp(self, layer, outline_color, shadow_offset=None, shadow_target_fn=None):
        bridged = dict(layer)
        for (x, y), col in list(layer.items()):
            if (x + 1, y + 1) in bridged and (x + 1, y) not in bridged and (x, y + 1) not in bridged:
                if 1 <= x + 1 <= self.w - 2:
                    bridged[(x + 1, y)] = col
            if (x - 1, y + 1) in bridged and (x - 1, y) not in bridged and (x, y + 1) not in bridged:
                if 1 <= x - 1 <= self.w - 2:
                    bridged[(x - 1, y)] = col

        full_shape = set(bridged.keys())
        outline_pts = set()
        for (x, y) in bridged:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.w and 0 <= ny < self.h and (nx, ny) not in full_shape:
                    outline_pts.add((nx, ny))

        all_pts = full_shape | outline_pts
        if shadow_offset is not None and shadow_target_fn is not None:
            sx_off, sy_off = shadow_offset
            for (x, y) in all_pts:
                tx, ty = x + sx_off, y + sy_off
                if 0 <= tx < self.w and 0 <= ty < self.h and (tx, ty) not in all_pts:
                    cur = self.get(tx, ty)
                    if cur[3] == 255:
                        new_col = shadow_target_fn(cur)
                        if new_col is not None:
                            self.set(tx, ty, new_col)

        for (nx, ny) in outline_pts:
            self.set(nx, ny, outline_color)
        for (x, y), col in bridged.items():
            self.set(x, y, col)


def quad_bezier(p0, p1, p2, t):
    mt = 1.0 - t
    return (
        mt * mt * p0[0] + 2.0 * mt * t * p1[0] + t * t * p2[0],
        mt * mt * p0[1] + 2.0 * mt * t * p1[1] + t * t * p2[1],
    )


def quad_tangent(p0, p1, p2, t):
    mt = 1.0 - t
    dx = 2.0 * mt * (p1[0] - p0[0]) + 2.0 * t * (p2[0] - p1[0])
    dy = 2.0 * mt * (p1[1] - p0[1]) + 2.0 * t * (p2[1] - p1[1])
    length = math.hypot(dx, dy)
    if length < 1e-6:
        return (0.0, -1.0)
    return (dx / length, dy / length)


def sample_curve_field(w, h, p0, p1, p2, steps=64):
    samples = []
    for i in range(steps + 1):
        t = i / steps
        pt = quad_bezier(p0, p1, p2, t)
        tan = quad_tangent(p0, p1, p2, t)
        # Normal pointing toward upper-left when possible, or consistent left normal (-ty, tx)
        nx, ny = -tan[1], tan[0]
        samples.append((t, pt[0], pt[1], nx, ny))
    return samples


def closest_on_samples(px, py, samples):
    best_d2 = 1e9
    best_t = 0.0
    best_signed = 0.0
    best_nx, best_ny = 0.0, -1.0
    for t, sx, sy, nx, ny in samples:
        dx = px - sx
        dy = py - sy
        d2 = dx * dx + dy * dy
        if d2 < best_d2:
            best_d2 = d2
            best_t = t
            best_signed = dx * nx + dy * ny
            best_nx, best_ny = nx, ny
    return math.sqrt(best_d2), best_t, best_signed, best_nx, best_ny


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: size must be {(expected_w, expected_h)}, got {img.size}")
    px = img.load()
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


# ---------------------------------------------------------------------------
# Sprite 1: fa-bleached-leek-collars (32x32)
# ---------------------------------------------------------------------------
def build_leek_blade(w, h, p0, p1, p2, max_hw, is_back=False):
    teal = PAL["teal"]
    samples = sample_curve_field(w, h, p0, p1, p2, steps=60)
    xs = [s[1] for s in samples]
    ys = [s[2] for s in samples]
    x0 = max(1, int(math.floor(min(xs) - max_hw - 1)))
    x1 = min(w - 2, int(math.ceil(max(xs) + max_hw + 1)))
    y0 = max(1, int(math.floor(min(ys) - max_hw - 1)))
    y1 = min(h - 2, int(math.ceil(max(ys) + max_hw + 1)))

    layer = {}
    for py in range(y0, y1 + 1):
        for px in range(x0, x1 + 1):
            dist, t, signed_d, nx, ny = closest_on_samples(px, py, samples)
            if t < 0.15:
                hw = max_hw * (0.72 + 0.28 * (t / 0.15))
            elif t < 0.65:
                hw = max_hw
            else:
                rem = (1.0 - t) / 0.35
                hw = max(0.52, max_hw * (rem ** 0.78))

            if t > 0.96 and dist > 0.62:
                continue

            if dist <= hw:
                # Light vector from top-left (-0.707, -0.707)
                n_dot_l = nx * (-0.707) + ny * (-0.707)
                lit_side = signed_d if n_dot_l >= 0 else -signed_d
                rel = lit_side / max(0.5, hw)

                if is_back:
                    if rel > 0.25 and t > 0.22:
                        col = teal[4] if (t > 0.45 and t < 0.82) else teal[3]
                    elif rel >= -0.2:
                        col = teal[2]
                    else:
                        col = teal[1]
                else:
                    # V-crease shadow near base center
                    if abs(signed_d) < 0.38 and t < 0.42:
                        col = teal[2]
                    elif rel > 0.30:
                        col = teal[5] if (0.28 < t < 0.75) else teal[4]
                    elif rel >= -0.15:
                        col = teal[4] if (0.30 < t < 0.65 and py < 9) else teal[3]
                    else:
                        col = teal[2] if t > 0.3 else teal[1]
                layer[(px, py)] = col
    return layer


def draw_bleached_leek_collars():
    c = PixelCanvas(32, 32)
    ink = PAL["ink"]
    soil = PAL["soil"]
    brick = PAL["brick"]
    cream = PAL["cream"]
    teal = PAL["teal"]
    midori = PAL["midori"]

    # 1. Soft opaque contact shadow under the soil mound
    for y in range(24, 31):
        for x in range(2, 30):
            dx = (x - 16.0) / 13.5
            dy = (y - 26.8) / 3.8
            d = dx * dx + dy * dy
            if d <= 1.0:
                c.set(x, y, ink[0] if d < 0.72 else ink[1])

    # 2. Single mound of soil (3/4 top-down oval earthen bed)
    soil_layer = {}
    clod_bumps = [
        (5.5, 24.5, 3.2, 2.2),
        (10.0, 26.8, 4.2, 2.0),
        (15.8, 27.2, 4.5, 2.1),
        (21.5, 26.8, 4.2, 2.0),
        (26.2, 24.8, 3.0, 2.2),
        (15.5, 20.5, 4.0, 2.0),
    ]
    for y in range(18, 30):
        for x in range(2, 30):
            dx = (x - 15.5) / 13.2
            dy = (y - 23.8) / 4.6
            in_mound = (dx * dx + dy * dy) <= 1.0
            for bx, by, brx, bry in clod_bumps:
                if ((x - bx) / brx) ** 2 + ((y - by) / bry) ** 2 <= 1.0:
                    in_mound = True
                    break
            if in_mound:
                # 3D mound shading with top-left light
                nx = (x - 15.5) / 13.5
                ny = (y - 23.5) / 5.0
                light = -0.55 * nx - 0.75 * ny + 0.35
                # Granular soil texture
                tex = (((x * 7 + y * 13) % 5) - 2) * 0.08
                val = light + tex
                if val > 0.62:
                    col = soil[4]
                elif val > 0.36:
                    col = soil[3]
                elif val > 0.12:
                    col = soil[2]
                else:
                    col = soil[1]
                soil_layer[(x, y)] = col

    # Cast shadows on soil to the bottom-right of each sunken collar
    for cx_col, cy_col in ((9.5, 22.2), (21.5, 22.8)):
        for y in range(19, 28):
            for x in range(4, 29):
                if (x, y) in soil_layer:
                    sdx = (x - (cx_col + 1.4)) / 5.2
                    sdy = (y - (cy_col + 0.9)) / 2.5
                    if sdx * sdx + sdy * sdy <= 1.0:
                        soil_layer[(x, y)] = soil[1] if sdx * sdx + sdy * sdy > 0.55 else soil[0]

    # Small soil pebble/clod highlights on top-left and front
    soil_pebbles = [
        (4, 22, soil[5]), (5, 22, soil[4]), (4, 23, soil[2]),
        (15, 20, soil[4]), (15, 24, soil[4]), (16, 24, soil[3]), (16, 25, soil[1]),
        (8, 25, soil[4]), (9, 25, soil[3]), (9, 26, soil[1]),
        (20, 26, soil[3]), (21, 26, soil[2]),
        (26, 23, soil[3]), (27, 24, soil[1]),
    ]
    for px, py, pcol in soil_pebbles:
        if (px, py) in soil_layer:
            soil_layer[(px, py)] = pcol

    c.bridge_and_stamp(soil_layer, soil[0])

    # 3. Back rim & dark hollow interior of both short red clay collars
    collars = [
        (9.5, 16.5, 22.0),   # Left collar: cx, top_cy, bot_cy
        (21.5, 17.0, 22.5),  # Right collar: side-by-side in same mound
    ]
    for cx_c, top_cy, _ in collars:
        back_rim = {}
        for y in range(int(top_cy) - 2, int(top_cy) + 2):
            for x in range(int(cx_c - 5), int(cx_c + 6)):
                dx = (x - cx_c) / 4.4
                dy = (y - top_cy) / 1.75
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    in_dx = (x - cx_c) / 2.9
                    in_dy = (y - (top_cy + 0.25)) / 0.95
                    if in_dx * in_dx + in_dy * in_dy <= 1.0:
                        back_rim[(x, y)] = brick[1] if x < cx_c else brick[0]
                    else:
                        if x < cx_c - 1.0 and y <= top_cy:
                            back_rim[(x, y)] = brick[6]
                        elif x < cx_c + 1.0:
                            back_rim[(x, y)] = brick[5]
                        else:
                            back_rim[(x, y)] = brick[4]
        c.bridge_and_stamp(back_rim, brick[0])

    # 4. Bleached leek stems rising from inside the collars + two blue-green leaf fans
    # Left bleached stalk
    for idx, (sx_center, s_bot) in enumerate(((9.5, 18), (21.5, 18))):
        x_start = int(sx_center - 1.5)  # 4px wide interior shaft: 8..11 and 20..23
        stalk_layer = {}
        for y in range(11, s_bot + 1):
            for i in range(4):
                px = x_start + i
                if y >= 14:
                    # Bleached creamy-white pseudostem emerging from collar
                    if i == 0:
                        col = cream[4]
                    elif i == 1:
                        col = cream[6]
                    elif i == 2:
                        col = cream[5]
                    else:
                        col = cream[2]
                elif y == 13:
                    # Gradual blanch transition to pale celadon
                    col = [midori[6], midori[7], midori[6], midori[5]][i]
                else:
                    # Sheath base joining blue-green fan
                    col = [teal[3], teal[5], teal[4], teal[2]][i]
                stalk_layer[(px, y)] = col
        # Outline bleached base softly with cream[0] only below leaves
        for (px, py), col in stalk_layer.items():
            c.set(px, py, col)
        for py in range(14, s_bot):
            c.set(x_start - 1, py, cream[0])
            c.set(x_start + 4, py, cream[0])

    # Left leek leaf fan (5 arching blue-green strap blades, back-to-front)
    left_blades = [
        # (p0, p1, p2, max_hw, is_back)
        ((9.0, 12.0), (6.0, 5.5), (2.2, 3.8), 1.35, True),    # Upper-left blade
        ((10.2, 12.0), (12.2, 5.5), (14.2, 2.5), 1.30, True), # Upper-right blade
        ((9.5, 11.8), (8.6, 5.5), (7.5, 1.5), 1.45, False),   # Tall center blade
        ((8.6, 12.5), (4.2, 8.2), (1.5, 11.2), 1.45, False),  # Front-left arching ribbon
        ((10.5, 12.5), (13.6, 8.5), (15.2, 10.8), 1.35, False),  # Front-right arching ribbon
    ]
    for p0, p1, p2, hw, is_back in left_blades:
        blade = build_leek_blade(32, 32, p0, p1, p2, hw, is_back=is_back)
        c.bridge_and_stamp(blade, teal[0])

    # Right leek leaf fan (5 arching blue-green strap blades, slightly varied pose)
    right_blades = [
        ((20.8, 12.5), (18.2, 6.2), (16.5, 3.2), 1.30, True),   # Upper-left blade
        ((22.2, 12.5), (25.8, 5.8), (28.8, 4.0), 1.35, True),   # Upper-right blade
        ((21.5, 12.2), (21.6, 6.0), (22.2, 1.8), 1.45, False),  # Tall center blade
        ((20.6, 13.0), (17.5, 9.2), (16.2, 11.8), 1.35, False), # Front-left arching ribbon
        ((22.5, 13.0), (27.2, 8.8), (29.8, 12.2), 1.45, False), # Front-right arching ribbon
    ]
    for p0, p1, p2, hw, is_back in right_blades:
        blade = build_leek_blade(32, 32, p0, p1, p2, hw, is_back=is_back)
        c.bridge_and_stamp(blade, teal[0])

    # Refine V-sheath fold lines at junction so fans flow seamlessly into stems
    for sx_base, sy_base in ((9, 12), (21, 13)):
        c.set(sx_base, sy_base, teal[4])
        c.set(sx_base + 1, sy_base, teal[3])
        c.set(sx_base, sy_base + 1, teal[5])
        c.set(sx_base + 1, sy_base + 1, midori[6])

    # 5. Front half of both short red clay collars (occluding lower stem inside collar)
    for cx_c, top_cy, bot_cy in collars:
        front_collar = {}
        x_min = int(math.ceil(cx_c - 4.3))
        x_max = int(math.floor(cx_c + 4.3))
        span = max(1, x_max - x_min)
        for x in range(x_min, x_max + 1):
            dx = (x - cx_c) / 4.4
            arc_y = math.sqrt(max(0.0, 1.0 - dx * dx))
            y_rim_top = int(round(top_cy + 0.65 * arc_y))
            y_bot = int(round(bot_cy + 1.45 * arc_y))
            u = (x - x_min) / span  # 0.0 (left) .. 1.0 (right)

            for y in range(y_rim_top, y_bot + 1):
                if y == y_rim_top:
                    # Front top rim highlight edge
                    if u < 0.35:
                        col = brick[6]
                    elif u < 0.72:
                        col = brick[5]
                    else:
                        col = brick[3]
                elif y == y_rim_top + 1:
                    # Slight recessed groove right under collar lip
                    if u < 0.38:
                        col = brick[4]
                    elif u < 0.75:
                        col = brick[3]
                    else:
                        col = brick[2]
                else:
                    # Cylindrical terracotta body shaded top-left to bottom-right
                    if u < 0.14:
                        col = brick[4]
                    elif u < 0.38:
                        col = brick[6] if y == y_rim_top + 2 else brick[5]
                    elif u < 0.64:
                        col = brick[4]
                    elif u < 0.84:
                        col = brick[3]
                    else:
                        col = brick[2] if y < y_bot - 1 else brick[1]
                front_collar[(x, y)] = col

        # Outline left, right, and bottom of front collar cylinder with brick[0]
        for (fx, fy), col in front_collar.items():
            c.set(fx, fy, col)
        for (fx, fy) in front_collar:
            for dx_n, dy_n in ((-1, 0), (1, 0), (0, 1)):
                nx, ny = fx + dx_n, fy + dy_n
                if (nx, ny) not in front_collar:
                    c.set(nx, ny, brick[0])

    # 6. Foreground soil clods overlapping bottom rim of collars so they sit sunk into mound
    sunk_clods = [
        # Left collar base overlaps
        (6, 23, soil[0]), (7, 23, soil[0]), (6, 24, soil[4]), (7, 24, soil[3]),
        (11, 23, soil[0]), (12, 23, soil[0]), (11, 24, soil[3]), (12, 24, soil[2]),
        (14, 22, soil[0]), (15, 22, soil[3]), (14, 23, soil[2]),
        # Right collar base overlaps
        (18, 23, soil[0]), (19, 24, soil[0]), (18, 24, soil[3]), (19, 25, soil[3]),
        (23, 24, soil[0]), (24, 23, soil[0]), (23, 25, soil[2]), (24, 24, soil[2]),
    ]
    for sx, sy, scol in sunk_clods:
        c.set(sx, sy, scol)

    validate_sprite(c.img, 32, 32, "fa-bleached-leek-collars")
    return c.img


# ---------------------------------------------------------------------------
# Sprite 2: fa-rhubarb-leaf-mulch-basket (32x32)
# ---------------------------------------------------------------------------
def build_rhubarb_leaf(w, h, base_pt, tip_pt, half_width, phase=0.0, is_back=False):
    foliage = PAL["foliage"]
    pink = PAL["pink"]
    ax = tip_pt[0] - base_pt[0]
    ay = tip_pt[1] - base_pt[1]
    length = math.hypot(ax, ay)
    ux, uy = ax / length, ay / length
    vx, vy = -uy, ux

    layer = {}
    for py in range(1, h - 1):
        for px in range(1, w - 1):
            dx = px - base_pt[0]
            dy = py - base_pt[1]
            u = (dx * ux + dy * uy) / length
            v = dx * vx + dy * vy

            if u < -0.14 or u > 1.0:
                continue
            # Cordate heart indentation at leaf base where stalk attaches
            if u < 0.07 - 0.16 * abs(v):
                continue

            t = max(0.0, min(1.0, (u + 0.14) / 1.14))
            envelope = (math.sin((t ** 0.62) * math.pi)) ** 0.72
            ruffle = 1.0 + 0.09 * math.sin(t * 15.0 + phase + (0.6 if v > 0 else -0.6))
            max_v = half_width * envelope * ruffle

            if abs(v) <= max_v:
                # Top-left directional lighting + pillowy lobes
                lx = (px - (base_pt[0] + 0.42 * ax)) / max(1.0, half_width)
                ly = (py - (base_pt[1] + 0.42 * ay)) / max(1.0, half_width)
                light = -0.52 * lx - 0.58 * ly

                # Midrib & branching rhubarb lateral veins
                on_midrib = abs(v) < 0.62 and 0.0 <= u <= 0.86
                u_v1 = 0.22 + 0.34 * (abs(v) / max(1.0, half_width))
                u_v2 = 0.52 + 0.28 * (abs(v) / max(1.0, half_width))
                on_lat_vein = (
                    (abs(u - u_v1) * length < 0.62 and abs(v) < max_v * 0.78)
                    or (abs(u - u_v2) * length < 0.58 and abs(v) < max_v * 0.74)
                )
                in_crease = (
                    (-0.95 < (u - u_v1) * length <= -0.55 and abs(v) < max_v * 0.75)
                    or (-0.95 < (u - u_v2) * length <= -0.55 and abs(v) < max_v * 0.70)
                )

                if on_midrib and u < 0.10 and not is_back:
                    col = pink[3]
                elif on_midrib:
                    col = foliage[5] if is_back else (foliage[6] if light > -0.1 else foliage[5])
                elif on_lat_vein:
                    col = foliage[4] if is_back else foliage[5]
                elif in_crease:
                    col = foliage[1] if is_back else foliage[2]
                else:
                    if is_back:
                        if light > 0.28:
                            col = foliage[4]
                        elif light > -0.15:
                            col = foliage[3]
                        else:
                            col = foliage[2]
                    else:
                        if light > 0.45:
                            col = foliage[5]
                        elif light > 0.05:
                            col = foliage[4]
                        elif light > -0.35:
                            col = foliage[3]
                        else:
                            col = foliage[2] if light > -0.7 else foliage[1]
                layer[(px, py)] = col
    return layer


def build_rhubarb_stalk(w, h, p0, p1, p2, hw_base=1.55):
    pink = PAL["pink"]
    maple = PAL["maple"]
    kinari = PAL["kinari"]
    samples = sample_curve_field(w, h, p0, p1, p2, steps=50)
    layer = {}

    for py in range(1, h - 1):
        for px in range(1, w - 1):
            dist, t, signed_d, nx, ny = closest_on_samples(px, py, samples)
            hw = hw_base * (0.90 + 0.15 * t)
            if dist <= hw:
                n_dot_l = nx * (-0.707) + ny * (-0.707)
                lit_side = signed_d if n_dot_l >= 0 else -signed_d
                rel = lit_side / max(0.5, hw)

                if t > 0.87:
                    # Fleshy pale cross-section cut end projecting forward
                    col = pink[5] if rel >= -0.1 else kinari[3]
                elif t < 0.16:
                    # Deep rosy-crimson junction under leaf base
                    col = pink[3] if rel > 0.25 else (maple[3] if rel < -0.1 else pink[2])
                else:
                    # Thick ribbed pink rhubarb stalk with specular ridge over rim
                    over_rim = 0.25 <= t <= 0.58
                    if rel > 0.30:
                        col = pink[5] if over_rim else pink[4]
                    elif rel >= -0.15:
                        col = pink[4] if over_rim else pink[3]
                    else:
                        col = pink[2] if rel > -0.55 else pink[1]
                layer[(px, py)] = col
    return layer


def draw_rhubarb_leaf_mulch_basket():
    c = PixelCanvas(32, 32)
    ink = PAL["ink"]
    cedar = PAL["cedar"]
    foliage = PAL["foliage"]
    pink = PAL["pink"]

    # 1. Soft opaque contact shadow under shallow wicker basket
    for y in range(24, 31):
        for x in range(4, 28):
            dx = (x - 16.0) / 11.2
            dy = (y - 26.8) / 3.6
            d = dx * dx + dy * dy
            if d <= 1.0:
                c.set(x, y, ink[0] if d < 0.70 else ink[1])

    # 2. Shallow wicker basket (side handles, woven tapered front wall, braided rim)
    # Side woven ear handles
    left_handle = {}
    right_handle = {}
    for y in range(13, 18):
        for x in range(1, 4):
            if not (x == 3 and 14 <= y <= 16):
                left_handle[(x, y)] = cedar[5] if y <= 14 else (cedar[4] if y <= 16 else cedar[2])
        for x in range(28, 31):
            if not (x == 28 and 14 <= y <= 16):
                right_handle[(x, y)] = cedar[4] if y <= 14 else (cedar[2] if y <= 16 else cedar[1])
    c.bridge_and_stamp(left_handle, cedar[0])
    c.bridge_and_stamp(right_handle, cedar[0])

    # Tapered shallow basket body (top ellipse cy=14.0, rx=12.6, ry=6.2 -> base cy=23.2, rx=9.8, ry=4.2)
    basket_wall = {}
    for y in range(13, 28):
        for x in range(3, 29):
            # Interpolate horizontal half-width between rim y=14 and base y=23.2
            v_frac = max(0.0, min(1.0, (y - 14.0) / 9.2))
            cur_rx = 12.6 * (1.0 - v_frac) + 9.8 * v_frac
            nx = (x - 15.5) / cur_rx
            if abs(nx) <= 1.0:
                arc = math.sqrt(max(0.0, 1.0 - nx * nx))
                y_rim_front = 14.0 + 6.2 * arc
                y_bot_front = 23.2 + 4.1 * arc
                if y <= y_bot_front and y >= 14.0 - 6.0 * arc:
                    if y < y_rim_front - 1.2:
                        # Interior basket hollow (mostly covered by leaves)
                        basket_wall[(x, y)] = cedar[1]
                    else:
                        # Curved horizontal/vertical wicker weave along front face
                        y_rel = int(round(y - y_rim_front))
                        row_band = y_rel % 2
                        stitch = (x + row_band * 2) % 4
                        # Base cylindrical shading from top-left
                        if nx < -0.45:
                            base_idx = 4
                        elif nx < 0.10:
                            base_idx = 4 if y_rel < 4 else 3
                        elif nx < 0.55:
                            base_idx = 3
                        else:
                            base_idx = 2

                        if stitch == 0:
                            idx = max(1, base_idx - 1)
                        elif stitch in (1, 2):
                            idx = min(5, base_idx + (1 if row_band == 0 and nx < 0.35 else 0))
                        else:
                            idx = base_idx
                        if y >= y_bot_front - 0.9:
                            idx = max(1, idx - 1)
                        basket_wall[(x, y)] = cedar[idx]

    c.bridge_and_stamp(basket_wall, cedar[0])

    # Braided rolled wicker rim ring
    rim_layer = {}
    for y in range(7, 22):
        for x in range(2, 30):
            dx_o = (x - 15.5) / 13.0
            dy_o = (y - 14.0) / 6.5
            dx_i = (x - 15.5) / 10.7
            dy_i = (y - 14.0) / 4.8
            if dx_o * dx_o + dy_o * dy_o <= 1.0 and dx_i * dx_i + dy_i * dy_i > 1.0:
                braid = (x + y) % 3
                if x < 14 and y < 19:
                    col = cedar[6] if braid == 1 else (cedar[5] if braid == 2 else cedar[3])
                elif x < 21:
                    col = cedar[5] if braid == 1 else (cedar[4] if braid == 2 else cedar[2])
                else:
                    col = cedar[4] if braid == 1 else (cedar[3] if braid == 2 else cedar[1])
                rim_layer[(x, y)] = col

    # Stamp front & outer braided rim cleanly with cedar[0] outline
    c.bridge_and_stamp(rim_layer, cedar[0])

    # 3. Shingled broad green rhubarb leaves lying across the basket opening
    foliage_set = set(foliage)
    cedar_set = set(cedar)

    def darken_under_leaf(col):
        if col in foliage_set:
            idx = foliage.index(col)
            return foliage[max(0, idx - 2)]
        if col in cedar_set:
            idx = cedar.index(col)
            return cedar[max(0, idx - 2)]
        return None

    shingled_leaves = [
        # (base_pt, tip_pt, half_width, phase, is_back)
        ((12.0, 12.5), (5.0, 3.2), 5.2, 0.4, True),    # Back-left broad leaf
        ((19.5, 12.5), (26.5, 3.8), 5.2, 1.7, True),   # Back-right broad leaf
        ((10.2, 16.0), (3.2, 9.2), 5.4, 2.5, False),   # Mid-left shingled leaf (feeds stalk 1)
        ((21.0, 16.0), (28.0, 9.8), 5.3, 0.9, False),  # Mid-right shingled leaf (feeds stalk 3)
        ((15.5, 16.5), (15.0, 4.5), 5.8, 3.4, False),  # Center top shingled leaf (feeds stalk 2)
    ]
    for base_pt, tip_pt, hw, phase, is_back in shingled_leaves:
        leaf = build_rhubarb_leaf(32, 32, base_pt, tip_pt, hw, phase=phase, is_back=is_back)
        c.bridge_and_stamp(
            leaf,
            foliage[0],
            shadow_offset=(1, 1),
            shadow_target_fn=darken_under_leaf,
        )

    # 4. Three thick pink rhubarb stalks projecting forward over the near rim
    def darken_under_stalk(col):
        if col in cedar_set:
            idx = cedar.index(col)
            return cedar[max(0, idx - 2)]
        if col in foliage_set:
            idx = foliage.index(col)
            return foliage[max(0, idx - 2)]
        return None

    stalks = [
        # Left stalk projecting over front-left rim
        ((10.2, 15.8), (8.0, 19.8), (6.2, 25.5), 1.50),
        # Center thick stalk projecting over lowest near rim
        ((15.5, 16.4), (15.0, 21.0), (14.5, 27.6), 1.62),
        # Right stalk projecting over front-right rim
        ((21.0, 15.8), (22.8, 19.8), (24.5, 25.6), 1.50),
    ]
    for p0, p1, p2, hw in stalks:
        stalk_layer = build_rhubarb_stalk(32, 32, p0, p1, p2, hw_base=hw)
        c.bridge_and_stamp(
            stalk_layer,
            pink[0],
            shadow_offset=(1, 2),
            shadow_target_fn=darken_under_stalk,
        )

    validate_sprite(c.img, 32, 32, "fa-rhubarb-leaf-mulch-basket")
    return c.img


# ---------------------------------------------------------------------------
# Sprite 3: fa-potted-bird-of-paradise (32x48)
# ---------------------------------------------------------------------------
def build_paddle_leaf(w, h, stalk_pt, base_pt, ctrl_pt, tip_pt, max_hw, tier="front"):
    green = PAL["green"]
    blade_samples = sample_curve_field(w, h, base_pt, ctrl_pt, tip_pt, steps=64)
    stalk_samples = sample_curve_field(
        w, h,
        stalk_pt,
        ((stalk_pt[0] + base_pt[0]) * 0.5, (stalk_pt[1] + base_pt[1]) * 0.5),
        base_pt,
        steps=20,
    )

    layer = {}
    # Petiole stalk rising from pot soil into paddle base
    for py in range(1, h - 1):
        for px in range(1, w - 1):
            dist_s, _, signed_s, nxs, nys = closest_on_samples(px, py, stalk_samples)
            if dist_s <= 0.95:
                lit_s = signed_s if (nxs * -0.707 + nys * -0.707) >= 0 else -signed_s
                if tier == "back":
                    layer[(px, py)] = green[2] if lit_s >= 0 else green[1]
                else:
                    layer[(px, py)] = green[4] if lit_s >= 0 else green[2]

    # Broad oblong upright paddle blade
    for py in range(1, h - 1):
        for px in range(1, w - 1):
            dist, t, signed_d, nx, ny = closest_on_samples(px, py, blade_samples)
            if t < 0.20:
                u = t / 0.20
                profile = 0.26 + 0.74 * math.sin(u * math.pi * 0.5)
            elif t <= 0.78:
                profile = 1.0
            else:
                u = (t - 0.78) / 0.22
                profile = max(0.0, math.cos(u * math.pi * 0.5)) ** 0.70

            hw = max_hw * profile
            if t > 0.97 and dist > 0.65:
                continue

            if dist <= hw:
                n_dot_l = nx * (-0.707) + ny * (-0.707)
                lit_side = signed_d if n_dot_l >= 0 else -signed_d
                rel = lit_side / max(0.5, hw)

                on_midrib = abs(signed_d) < 0.52 and t < 0.88
                # Subtle lateral feather striations characteristic of Bird of Paradise paddles
                stripe = int(round(t * 14.0 - (abs(signed_d) / max(1.0, max_hw)) * 1.8)) % 3 == 0

                if tier == "back":
                    if on_midrib:
                        col = green[3]
                    elif rel >= 0.0:
                        col = green[3] if (t > 0.35 and not stripe) else green[2]
                    else:
                        col = green[1]
                elif tier == "mid":
                    if on_midrib:
                        col = green[4]
                    elif rel > 0.45 and 0.25 < t < 0.80:
                        col = green[5] if py < 22 else green[4]
                    elif rel >= 0.0:
                        col = green[3] if stripe else green[4]
                    else:
                        col = green[2] if t > 0.25 else green[1]
                else:
                    # Front lush paddle leaves
                    if on_midrib:
                        col = green[5] if t > 0.22 else green[4]
                    elif rel > 0.42 and 0.20 < t < 0.84:
                        col = green[5]
                    elif rel >= 0.0:
                        col = green[3] if stripe else green[4]
                    elif rel > -0.55:
                        col = green[3] if t > 0.45 else green[2]
                    else:
                        col = green[2] if t > 0.30 else green[1]
                layer[(px, py)] = col
    return layer


def draw_bop_flower_left(c):
    """Tall Bird-of-Paradise flower on upper left-center (y=1..10, x=2..15)."""
    orange = PAL["orange"]
    blue = PAL["blue"]
    green = PAL["green"]
    maple = PAL["maple"]
    pink = PAL["pink"]

    # 1. Orange fan-shaped crest: 4 distinct pointed petals with notched silhouette
    fan = {
        # Far-left petal peaking at (4,3) outline / (4,4) core
        (4, 4): orange[5],
        (5, 4): orange[4], (5, 5): orange[5],
        (6, 5): orange[4], (6, 6): orange[4],
        (7, 6): orange[3], (7, 7): orange[2],
        # Mid-left tall petal peaking at (8,1) outline / (8,2) core
        (8, 2): orange[5], (8, 3): orange[5],
        (8, 4): orange[5], (9, 4): orange[3],
        (8, 5): orange[4], (9, 5): orange[3],
        (8, 6): orange[4], (9, 6): orange[2],
        (8, 7): orange[3], (9, 7): orange[1],
        # Mid-right tall petal peaking at (11,1) outline / (11,2) core
        (11, 2): orange[5], (11, 3): orange[4],
        (10, 4): orange[4], (11, 4): orange[3],
        (10, 5): orange[4], (11, 5): orange[3],
        (10, 6): orange[3], (11, 6): orange[2],
        (10, 7): orange[2], (11, 7): orange[1],
        # Far-right petal peaking at (14,3) outline / (14,4) core
        (14, 4): orange[4],
        (13, 4): orange[5], (13, 5): orange[3],
        (12, 5): orange[4], (12, 6): orange[3],
        (12, 7): orange[2],
    }
    # Direct 4-connected outline in orange[0] preserving intentional notches
    fan_keys = set(fan.keys())
    for (fx, fy) in fan_keys:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = fx + dx, fy + dy
            if (nx, ny) not in fan_keys:
                c.set(nx, ny, orange[0])
    for (fx, fy), col in fan.items():
        c.set(fx, fy, col)

    # 2. Iconic cobalt-blue dart petal ("tongue") jutting out-left above beak
    tongue = {
        (3, 6): blue[4],
        (4, 6): blue[4], (4, 7): blue[3],
        (5, 7): blue[3], (6, 7): blue[2],
    }
    t_keys = set(tongue.keys())
    for (tx, ty) in t_keys:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = tx + dx, ty + dy
            if (nx, ny) not in t_keys and (nx, ny) not in fan_keys:
                c.set(nx, ny, blue[0])
    for (tx, ty), col in tongue.items():
        c.set(tx, ty, col)

    # 3. Horizontal boat-shaped spathe ("beak") pointing left with crimson upper margin
    beak = {
        (4, 8): pink[3], (5, 8): pink[2], (6, 8): maple[3], (7, 8): maple[3],
        (8, 8): pink[2], (9, 8): maple[3], (10, 8): maple[3], (11, 8): green[4],
        (12, 8): green[4], (13, 8): green[3],
        (6, 9): green[4], (7, 9): green[4], (8, 9): green[3], (9, 9): green[3],
        (10, 9): green[3], (11, 9): green[2], (12, 9): green[2], (13, 9): green[1],
    }
    b_keys = set(beak.keys())
    for (bx, by) in b_keys:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = bx + dx, by + dy
            if (nx, ny) not in b_keys and (nx, ny) not in fan_keys and (nx, ny) not in t_keys:
                if by >= 8 and ny >= 8:
                    c.set(nx, ny, green[0])
    for (bx, by), col in beak.items():
        c.set(bx, by, col)


def draw_bop_flower_right(c):
    """Lower Bird-of-Paradise flower on mid-right (y=6..15, x=17..30)."""
    orange = PAL["orange"]
    blue = PAL["blue"]
    green = PAL["green"]
    maple = PAL["maple"]
    pink = PAL["pink"]

    # 1. Orange fan-shaped crest rising 5px lower than left flower (y=6..13)
    fan = {
        # Left petal peaking at (18,8) outline / (18,9) core
        (18, 9): orange[5],
        (19, 9): orange[4], (19, 10): orange[5],
        (20, 10): orange[4], (20, 11): orange[3],
        (20, 12): orange[2],
        # Mid-left tall petal peaking at (21,6) outline / (21,7) core
        (21, 7): orange[5], (21, 8): orange[5],
        (21, 9): orange[5], (22, 9): orange[3],
        (21, 10): orange[4], (22, 10): orange[3],
        (21, 11): orange[3], (22, 11): orange[2],
        (21, 12): orange[2], (22, 12): orange[1],
        # Mid-right tall petal peaking at (24,6) outline / (24,7) core
        (24, 7): orange[5], (24, 8): orange[4],
        (23, 9): orange[4], (24, 9): orange[3],
        (23, 10): orange[4], (24, 10): orange[3],
        (23, 11): orange[3], (24, 11): orange[2],
        (23, 12): orange[1], (24, 12): orange[2],
        # Far-right petal peaking at (27,8) outline / (27,9) core
        (27, 9): orange[4],
        (26, 9): orange[5], (26, 10): orange[3],
        (25, 10): orange[4], (25, 11): orange[3],
        (25, 12): orange[2],
    }
    fan_keys = set(fan.keys())
    for (fx, fy) in fan_keys:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = fx + dx, fy + dy
            if (nx, ny) not in fan_keys:
                c.set(nx, ny, orange[0])
    for (fx, fy), col in fan.items():
        c.set(fx, fy, col)

    # 2. Cobalt-blue dart petal pointing out-right above beak tip
    tongue = {
        (29, 11): blue[4],
        (28, 11): blue[4], (28, 12): blue[3],
        (27, 12): blue[3], (26, 12): blue[2],
    }
    t_keys = set(tongue.keys())
    for (tx, ty) in t_keys:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = tx + dx, ty + dy
            if (nx, ny) not in t_keys and (nx, ny) not in fan_keys:
                c.set(nx, ny, blue[0])
    for (tx, ty), col in tongue.items():
        c.set(tx, ty, col)

    # 3. Horizontal boat-shaped spathe ("beak") pointing right
    beak = {
        (19, 13): green[4], (20, 13): green[4], (21, 13): maple[3], (22, 13): pink[2],
        (23, 13): maple[3], (24, 13): maple[3], (25, 13): pink[2], (26, 13): maple[3],
        (27, 13): pink[2], (28, 13): green[3],
        (19, 14): green[4], (20, 14): green[3], (21, 14): green[3], (22, 14): green[3],
        (23, 14): green[2], (24, 14): green[2], (25, 14): green[2], (26, 14): green[1],
    }
    b_keys = set(beak.keys())
    for (bx, by) in b_keys:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = bx + dx, by + dy
            if (nx, ny) not in b_keys and (nx, ny) not in fan_keys and (nx, ny) not in t_keys:
                if by >= 13 and ny >= 13:
                    c.set(nx, ny, green[0])
    for (bx, by), col in beak.items():
        c.set(bx, by, col)


def draw_potted_bird_of_paradise():
    c = PixelCanvas(32, 48)
    ink = PAL["ink"]
    brick = PAL["brick"]
    soil = PAL["soil"]
    green = PAL["green"]

    # 1. Soft opaque contact shadow under the squat red clay pot
    for y in range(42, 48):
        for x in range(6, 27):
            dx = (x - 16.0) / 9.8
            dy = (y - 44.6) / 2.6
            d = dx * dx + dy * dy
            if d <= 1.0:
                c.set(x, y, ink[0] if d < 0.68 else ink[1])

    # 2. Squat red clay pot: back rim + potting soil top plane (y=32..37, x=5..26)
    pot_top = {}
    for y in range(32, 38):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.2
            dy = (y - 34.6) / 2.8
            if dx * dx + dy * dy <= 1.0:
                idx_s = (x - 15.5) / 8.3
                idy_s = (y - 34.9) / 1.85
                if idx_s * idx_s + idy_s * idy_s <= 1.0:
                    # Rich potting soil visible inside 3/4 rim
                    tex = (x * 5 + y * 9) % 4
                    if x < 14 and tex == 0:
                        pot_top[(x, y)] = soil[3]
                    elif tex in (1, 2) and x < 19:
                        pot_top[(x, y)] = soil[2]
                    else:
                        pot_top[(x, y)] = soil[1]
                else:
                    if x < 12:
                        pot_top[(x, y)] = brick[6] if y <= 34 else brick[5]
                    elif x < 19:
                        pot_top[(x, y)] = brick[5]
                    else:
                        pot_top[(x, y)] = brick[4] if y <= 34 else brick[3]
    c.bridge_and_stamp(pot_top, brick[0])

    # 3. Back tier of broad upright paddle leaves
    back_paddles = [
        # (stalk_pt, base_pt, ctrl_pt, tip_pt, max_hw, tier)
        ((14.0, 35.0), (12.8, 30.5), (10.5, 22.0), (9.2, 13.8), 3.1, "back"),
        ((17.2, 35.0), (18.2, 30.8), (20.2, 24.0), (21.2, 16.8), 3.1, "back"),
    ]
    for s_pt, b_pt, c_pt, t_pt, hw, tier in back_paddles:
        leaf = build_paddle_leaf(32, 48, s_pt, b_pt, c_pt, t_pt, hw, tier=tier)
        c.bridge_and_stamp(leaf, green[0])

    # 4. Two sturdy flower scapes (stems) rising to different heights (y=9 vs y=14)
    # Left tall flower stem (x=12..13, y=9..34)
    for y in range(9, 34):
        sx = 13 if y < 22 else 14
        c.set(sx - 1, y, green[0])
        c.set(sx, y, green[4])
        c.set(sx + 1, y, green[2])
        c.set(sx + 2, y, green[0])

    # Right lower flower stem (x=18..19, y=14..34)
    for y in range(14, 34):
        sx = 19 if y < 23 else 18
        c.set(sx - 1, y, green[0])
        c.set(sx, y, green[4] if y < 20 else green[3])
        c.set(sx + 1, y, green[2])
        c.set(sx + 2, y, green[0])

    # 5. Mid & front tiers of broad upright paddle leaves
    mid_front_paddles = [
        # Left wide upright-angled paddle
        ((12.5, 35.2), (9.8, 30.5), (5.8, 23.0), (3.2, 15.8), 3.6, "mid"),
        # Right wide upright-angled paddle
        ((18.5, 35.2), (21.2, 31.0), (25.5, 24.8), (28.0, 18.8), 3.6, "mid"),
        # Center upright broad paddle framing the flower stems
        ((15.5, 35.5), (15.5, 30.5), (15.2, 23.8), (15.0, 16.5), 3.5, "front"),
        # Front-left lower 3/4 paddle
        ((13.2, 35.5), (10.5, 32.8), (6.8, 28.5), (3.8, 24.2), 3.4, "front"),
        # Front-right lower 3/4 paddle
        ((17.8, 35.5), (20.5, 33.0), (24.2, 29.5), (27.2, 25.8), 3.3, "front"),
    ]
    for s_pt, b_pt, c_pt, t_pt, hw, tier in mid_front_paddles:
        leaf = build_paddle_leaf(32, 48, s_pt, b_pt, c_pt, t_pt, hw, tier=tier)
        c.bridge_and_stamp(leaf, green[0])

    # Dark soil tuck crevices around base of stalks at y=34..35
    for sx in range(11, 21):
        if c.get(sx, 35) in PAL["soil"]:
            c.set(sx, 35, soil[0])

    # 6. Squat red clay pot front rim collar & tapered body (occluding stem bases inside pot)
    pot_front = {}
    for y in range(35, 46):
        for x in range(5, 27):
            if y <= 38:
                # Thick rolled terracotta rim collar
                rx = 10.2
                nx = (x - 15.5) / rx
                if abs(nx) <= 1.0:
                    arc = math.sqrt(max(0.0, 1.0 - nx * nx))
                    y_top_front = 34.6 + 2.4 * arc
                    y_lip_bot = 36.6 + 2.4 * arc
                    if y_top_front - 0.5 <= y <= y_lip_bot:
                        u = (nx + 1.0) * 0.5
                        if y <= y_top_front + 0.6:
                            col = brick[6] if u < 0.42 else (brick[5] if u < 0.75 else brick[4])
                        else:
                            col = brick[5] if u < 0.22 else (
                                brick[6] if u < 0.45 else (
                                    brick[4] if u < 0.72 else (brick[3] if u < 0.88 else brick[2])
                                )
                            )
                        pot_front[(x, y)] = col
            if y >= 37:
                # Squat tapered terracotta body below rim lip
                t_body = max(0.0, min(1.0, (y - 38.0) / 6.5))
                rx_body = 9.0 * (1.0 - t_body) + 7.4 * t_body
                nx = (x - 15.5) / rx_body
                if abs(nx) <= 1.0:
                    arc = math.sqrt(max(0.0, 1.0 - nx * nx))
                    y_lip_under = 36.7 + 2.3 * arc
                    y_pot_bot = 43.2 + 1.9 * arc
                    if y > y_lip_under and y <= y_pot_bot:
                        u = (nx + 1.0) * 0.5
                        under_shadow = y <= y_lip_under + 1.05
                        if under_shadow:
                            col = brick[3] if u < 0.48 else (brick[2] if u < 0.78 else brick[1])
                        else:
                            if u < 0.14:
                                col = brick[4]
                            elif u < 0.42:
                                col = brick[6] if y < 42 else brick[5]
                            elif u < 0.66:
                                col = brick[4]
                            elif u < 0.84:
                                col = brick[3]
                            else:
                                col = brick[2] if y < 43 else brick[1]
                        pot_front[(x, y)] = col

    # Cast tiny foliage shadow on far-left & far-right of pot rim under low arching paddles
    for (fx, fy) in list(pot_front.keys()):
        if fy <= 39 and (fx <= 8 or fx >= 23):
            cur = pot_front[(fx, fy)]
            idx = brick.index(cur)
            pot_front[(fx, fy)] = brick[max(1, idx - 1)]

    # Stamp front pot cleanly with brick[0] outline on exterior & under-collar lip
    for (fx, fy), col in pot_front.items():
        c.set(fx, fy, col)
    for (fx, fy) in pot_front:
        for dx, dy in ((-1, 0), (1, 0), (0, 1)):
            nx, ny = fx + dx, fy + dy
            if (nx, ny) not in pot_front:
                c.set(nx, ny, brick[0])
        if (fx, fy - 1) not in pot_front and fy >= 36:
            c.set(fx, fy - 1, brick[0])

    # 7. Two orange fan-shaped Bird of Paradise flowers at different heights
    draw_bop_flower_left(c)
    draw_bop_flower_right(c)

    validate_sprite(c.img, 32, 48, "fa-potted-bird-of-paradise")
    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-bleached-leek-collars", 32, 32, draw_bleached_leek_collars),
        ("fa-rhubarb-leaf-mulch-basket", 32, 32, draw_rhubarb_leaf_mulch_basket),
        ("fa-potted-bird-of-paradise", 32, 48, draw_potted_bird_of_paradise),
    ]

    for sprite_id, w, h, builder in sprites:
        img = builder()
        validate_sprite(img, w, h, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()