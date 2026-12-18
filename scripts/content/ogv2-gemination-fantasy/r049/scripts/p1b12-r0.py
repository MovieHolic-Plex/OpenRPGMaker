import math
import os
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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(h):
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


class PixelCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x, y, hex_color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = hex_to_rgba(hex_color)

    def clear(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0)

    def filled(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y][3] == 255
        return False


def dist_to_segment(px, py, x0, y0, x1, y1):
    dx = x1 - x0
    dy = y1 - y0
    if dx == 0 and dy == 0:
        return math.hypot(px - x0, py - y0)
    t = max(0.0, min(1.0, ((px - x0) * dx + (py - y0) * dy) / (dx * dx + dy * dy)))
    cx = x0 + t * dx
    cy = y0 + t * dy
    return math.hypot(px - cx, py - cy)


def draw_snowbound_butterfly_net():
    c = PixelCanvas(32, 32)
    cw = PALETTE["coolwhite"]
    wh = PALETTE["white"]
    wd = PALETTE["wood"]
    st = PALETTE["steel"]
    bl = PALETTE["blue"]
    tl = PALETTE["tile"]

    # 1. Packed snow drift (3/4 top plane y=18..25, shaded front face y=25..29, contact shadow y=29..30)
    snow_mask = set()
    snow_bounds = {}
    for x in range(2, 30):
        nx = (x - 15.5) / 14.0
        if abs(nx) <= 1.0:
            arc = math.sqrt(max(0.0, 1.0 - nx * nx))
            y_top = int(round(22.0 - 3.8 * arc + 0.4 * math.sin(x * 0.55)))
            y_mid = int(round(23.0 + 2.8 * arc + 0.35 * math.cos(x * 0.65)))
            y_bot = min(29, int(round(25.4 + 3.8 * arc)))
            snow_bounds[x] = (y_top, y_mid, y_bot)
            for y in range(y_top, y_bot + 1):
                snow_mask.add((x, y))

    # Contact shadow under packed snow
    for x, (_, _, y_bot) in snow_bounds.items():
        if y_bot + 1 <= 30:
            c.set(x, y_bot + 1, tl[1] if 6 <= x <= 25 else cw[0])

    for (x, y) in snow_mask:
        y_top, y_mid, y_bot = snow_bounds[x]
        is_edge = any((x + dx, y + dy) not in snow_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            c.set(x, y, cw[0])
        elif y <= y_mid:
            # 3/4 visible top plane of packed snow
            if 13 <= x <= 25 and 20 <= y <= 24:
                c.set(x, y, cw[2] if x >= 18 else cw[3])
            elif x <= 14 and y <= y_top + 2:
                c.set(x, y, wh[6])
            elif x <= 20 and y <= y_mid - 1:
                c.set(x, y, cw[5])
            else:
                c.set(x, y, cw[4])
        else:
            # Front depth face of packed snow mound
            if y == y_mid + 1:
                c.set(x, y, cw[3] if x < 16 else cw[2])
            elif x < 12 and y < y_bot - 1:
                c.set(x, y, cw[2])
            else:
                c.set(x, y, cw[1])

    # 2. Sagging blue mesh pocket (bulging slightly back-right and sagging inside the tilted hoop)
    theta = -0.26
    cos_t = math.cos(theta)
    sin_t = math.sin(theta)
    hx, hy = 16.5, 11.6

    def hoop_uv(x, y):
        dx = x - hx
        dy = y - hy
        u = dx * cos_t + dy * sin_t
        v = -dx * sin_t + dy * cos_t
        return u, v

    # Outer sagging bag behind right side of hoop
    pouch_mask = set()
    for y in range(6, 20):
        for x in range(11, 30):
            u, v = hoop_uv(x, y)
            in_inner = (u / 6.8) ** 2 + ((v - 0.2) / 7.1) ** 2 <= 1.05
            # Trailing sagging pouch offset down-right
            pu = (x - 19.6) / 9.2
            pv = (y - 13.4) / 6.2
            in_pouch = (pu * pu + pv * pv <= 1.0) and (x >= 16) and (y <= 19)
            if in_inner or in_pouch:
                pouch_mask.add((x, y))

    for (x, y) in pouch_mask:
        is_edge = any((x + dx, y + dy) not in pouch_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            c.set(x, y, bl[0])
        else:
            # Warped catenary weave to convey downward sagging mesh fabric
            sag_shift = int(round(2.1 * math.sin(max(0.0, min(1.0, (x - 9.0) / 18.0)) * math.pi)))
            weave = (x + (y - sag_shift)) % 2 == 0
            fold_line = (y - sag_shift) in (10, 14)

            if y <= 6:
                col = bl[2] if weave else bl[1]
            elif x >= 25:
                # Exterior bulging mesh pocket behind the right wooden rim
                if y <= 11:
                    col = bl[4] if weave else bl[3]
                elif y <= 15:
                    col = bl[3] if weave else bl[2]
                else:
                    col = bl[2] if weave else bl[1]
            else:
                # Interior concave sagging pocket catching top-left light on its lower-center bowl
                lit_bowl = (12 <= x <= 20) and (9 <= y <= 15)
                deep_tuck = (y >= 16) or (x >= 21 and y >= 14)
                if fold_line:
                    col = bl[2] if lit_bowl else bl[1]
                elif lit_bowl:
                    col = bl[5] if (weave and x <= 17 and y <= 13) else (bl[4] if weave else bl[3])
                elif deep_tuck:
                    col = bl[2] if weave else bl[1]
                else:
                    col = bl[4] if weave else bl[2]
            c.set(x, y, col)

    # 3. Large tilted oval wooden hoop (3/4 perspective with top thickness)
    hoop_mask = set()
    for y in range(1, 23):
        for x in range(6, 28):
            u, v = hoop_uv(x, y)
            d_out_main = (u / 9.7) ** 2 + (v / 10.0) ** 2
            d_out_top = (u / 9.7) ** 2 + ((v + 0.75) / 10.0) ** 2
            d_in = (u / 6.5) ** 2 + ((v - 0.25) / 6.8) ** 2
            if min(d_out_main, d_out_top) <= 1.0 and d_in >= 1.0:
                hoop_mask.add((x, y))

    for (x, y) in hoop_mask:
        u, v = hoop_uv(x, y)
        d_in = (u / 6.5) ** 2 + ((v - 0.25) / 6.8) ** 2
        has_out_neighbor = False
        has_in_neighbor = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx_p, ny_p = x + dx, y + dy
            if (nx_p, ny_p) not in hoop_mask:
                nu, nv = hoop_uv(nx_p, ny_p)
                if (nu / 6.5) ** 2 + ((nv - 0.25) / 6.8) ** 2 < 1.0:
                    has_in_neighbor = True
                else:
                    has_out_neighbor = True

        if has_out_neighbor:
            c.set(x, y, wd[0])
        elif has_in_neighbor:
            c.set(x, y, wd[0] if (y <= 11 or x <= 13) else wd[1])
        else:
            # Top-left directional wood shading + grain
            light_score = -(x - hx) * 0.55 - (y - hy) * 0.85
            if light_score > 5.0:
                c.set(x, y, wd[6] if (x + y) % 3 != 0 else wd[5])
            elif light_score > 1.0:
                c.set(x, y, wd[5])
            elif light_score > -3.5:
                c.set(x, y, wd[4])
            elif light_score > -7.5:
                c.set(x, y, wd[3])
            else:
                c.set(x, y, wd[2])

    # 4. Wooden handle & steel ferrule planted at a tilt into the left side of the packed snow
    handle_mask = set()
    for y in range(15, 24):
        for x in range(2, 11):
            d = dist_to_segment(x, y, 8.2, 16.5, 3.8, 21.8)
            if d <= 1.75:
                handle_mask.add((x, y))

    for (x, y) in handle_mask:
        is_edge = any((x + dx, y + dy) not in handle_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        is_ferrule = (x + y >= 23) and (x >= 6) and (y <= 19)
        if is_ferrule:
            if is_edge:
                c.set(x, y, st[0])
            elif y <= 17:
                c.set(x, y, st[5])
            else:
                c.set(x, y, st[3])
        else:
            if is_edge:
                c.set(x, y, wd[0])
            elif (x - y) >= -14:
                c.set(x, y, wd[6] if x <= 5 else wd[5])
            else:
                c.set(x, y, wd[3])

    # Snow collar lapping over the planted base of the wooden handle
    for px, py, col in (
        (2, 22, cw[0]), (3, 22, wh[6]), (4, 22, cw[5]), (5, 22, cw[4]),
        (3, 23, cw[3]), (4, 23, cw[2]), (5, 23, cw[3]), (6, 22, cw[0]),
    ):
        c.set(px, py, col)

    # 5. Thick white snow ridge piled onto and weighing down the lower wooden rim
    ridge_mask = set()
    ridge_cols = {}
    for x in range(11, 25):
        t = (x - 17.2) / 6.6
        y_center = int(round(20.6 - 2.1 * (t * t)))
        y_r_top = y_center - 2
        y_r_bot = y_center + 1
        ridge_cols[x] = (y_r_top, y_r_bot)
        for y in range(y_r_top, y_r_bot + 1):
            ridge_mask.add((x, y))

    for (x, y) in ridge_mask:
        y_r_top, y_r_bot = ridge_cols[x]
        is_edge = any((x + dx, y + dy) not in ridge_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge and (y == y_r_top or x in (11, 24)):
            c.set(x, y, cw[0])
        elif y == y_r_bot:
            c.set(x, y, cw[1] if x >= 18 else cw[2])
        elif y == y_r_top + 1:
            c.set(x, y, wh[6] if x <= 19 else wh[5])
        else:
            c.set(x, y, wh[5] if x <= 17 else cw[4])

    # Crisp dark snow crease directly beneath the heavy white ridge
    for x in range(12, 24):
        _, y_r_bot = ridge_cols[x]
        c.set(x, y_r_bot + 1, cw[0] if 14 <= x <= 21 else cw[1])

    return c.img


def draw_ice_harp_seal():
    c = PixelCanvas(32, 32)
    gl = PALETTE["glass"]
    tl = PALETTE["teal"]
    cw = PALETTE["coolwhite"]
    ti = PALETTE["tile"]

    # 1. Contact shadow beneath rectangular ice plinth
    for x in range(4, 28):
        c.set(x, 30, ti[0] if 6 <= x <= 25 else ti[1])
    c.set(28, 29, ti[1])
    c.set(29, 28, ti[1])

    # 2. Rectangular ice plinth in 3/4 top-down view (top plane y=18..22, turquoise bevel + front y=23..29)
    # Top plane (y=18..22, x=3..28 with 1px back corner chamfers)
    for y in range(18, 23):
        x0 = 4 if y == 18 else 3
        x1 = 27 if y == 18 else 28
        for x in range(x0, x1 + 1):
            if y == 18 or x == x0 or x == x1:
                c.set(x, y, gl[0])
            elif y == 19:
                c.set(x, y, cw[5] if x <= 15 else gl[6])
            else:
                if 10 <= x <= 25 and y in (20, 21):
                    c.set(x, y, gl[3] if 13 <= x <= 23 else gl[4])
                elif x <= 11 or (x + y) % 5 == 0:
                    c.set(x, y, gl[6])
                else:
                    c.set(x, y, gl[5])

    # Deep turquoise bevel along the front + translucent front face (y=23..29, x=3..28)
    for y in range(23, 30):
        for x in range(3, 29):
            if (x == 3 or x == 28) and y == 29:
                continue
            if x == 3 or x == 28 or y == 29:
                c.set(x, y, tl[0])
            elif y == 23:
                # Prominent upper turquoise chamfer edge along the entire front
                if x <= 11:
                    c.set(x, y, tl[4])
                elif x <= 22:
                    c.set(x, y, tl[3])
                else:
                    c.set(x, y, tl[2])
            elif y == 24:
                # Lower facet of the front turquoise bevel
                if x <= 8:
                    c.set(x, y, tl[3])
                elif x <= 21:
                    c.set(x, y, tl[2])
                else:
                    c.set(x, y, tl[1])
            elif y == 28:
                c.set(x, y, tl[2] if x <= 9 else tl[1])
            elif x in (4, 5):
                c.set(x, y, tl[3] if x == 4 else tl[2])
            elif x in (26, 27):
                c.set(x, y, tl[1])
            else:
                # Inner faceted front face of ice plinth with crystalline refraction streaks
                diag = x - y
                if diag in (-16, -15):
                    c.set(x, y, gl[5] if diag == -16 else tl[3])
                elif diag == -9:
                    c.set(x, y, tl[3])
                elif x >= 21:
                    c.set(x, y, gl[2])
                else:
                    c.set(x, y, gl[3])

    # 3. Pale blue ice statue of a plump seated harp seal raising one flipper
    seal_mask = set()
    for y in range(1, 21):
        for x in range(5, 27):
            # Round head + cute snout
            in_head = ((x - 14.0) / 4.7) ** 2 + ((y - 5.2) / 3.6) ** 2 <= 1.0
            in_snout = ((x - 12.8) / 2.6) ** 2 + ((y - 6.2) / 1.9) ** 2 <= 1.0
            # Plump neck & seated belly
            in_neck = ((x - 14.5) / 4.8) ** 2 + ((y - 9.4) / 3.6) ** 2 <= 1.0
            in_belly = ((x - 15.2) / 5.9) ** 2 + ((y - 14.4) / 5.3) ** 2 <= 1.0 and y <= 20
            in_seat = ((x - 16.5) / 6.0) ** 2 + ((y - 18.2) / 2.4) ** 2 <= 1.0 and y <= 20
            # Tucked hindquarter & split tail flippers resting on right of plinth
            in_rump = ((x - 20.5) / 3.9) ** 2 + ((y - 17.6) / 2.4) ** 2 <= 1.0 and y <= 20
            in_tail = ((x - 23.6) / 2.8) ** 2 + ((y - 18.3) / 1.8) ** 2 <= 1.0 and y <= 20 and not (x == 26 and y == 18)
            # Raised flipper on viewer's left (sweeping high above the plinth)
            d_flip_lo = dist_to_segment(x, y, 10.4, 11.4, 7.6, 8.2)
            d_flip_hi = dist_to_segment(x, y, 7.6, 8.2, 6.6, 4.8)
            in_raised_flipper = (d_flip_lo <= 1.85) or (d_flip_hi <= 1.55)

            if in_head or in_snout or in_neck or in_belly or in_seat or in_rump or in_tail or in_raised_flipper:
                seal_mask.add((x, y))

    for (x, y) in seal_mask:
        is_edge = any((x + dx, y + dy) not in seal_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            c.set(x, y, gl[1] if (y == 20 and 11 <= x <= 23) else gl[0])
        else:
            # Crystalline pale-blue ice volume shading (top-left light + internal facet glints)
            in_raised_region = x <= 10 and y <= 12
            if in_raised_region:
                if y <= 6 or (x - y) <= -1:
                    c.set(x, y, cw[5] if y <= 5 else gl[6])
                else:
                    c.set(x, y, gl[4] if x <= 8 else gl[5])
            elif y <= 4:
                # Top plane of seal skull
                c.set(x, y, cw[5] if (12 <= x <= 14 and y == 3) else gl[6])
            elif y <= 8:
                c.set(x, y, gl[6] if x <= 14 else (gl[5] if x <= 16 else gl[4]))
            else:
                # Plump torso + tail shading + subtle harp-pattern darker ice band on back
                harp_band = (17 <= x <= 19 and 10 <= y <= 15) and ((x + y) % 2 == 0)
                ice_gleam = (x + y in (22, 26)) and (11 <= x <= 16)
                if ice_gleam:
                    c.set(x, y, cw[5] if x <= 13 else gl[6])
                elif harp_band:
                    c.set(x, y, gl[3])
                elif x <= 13 and y <= 16:
                    c.set(x, y, gl[6])
                elif x <= 16 and y <= 18:
                    c.set(x, y, gl[5])
                elif y == 17 and 21 <= x <= 24:
                    # Top plane of tail flipper
                    c.set(x, y, gl[5])
                elif x <= 19 and y <= 18:
                    c.set(x, y, gl[4])
                else:
                    c.set(x, y, gl[3] if y <= 18 else gl[2])

    # Resting right-side flipper draped against plump side onto the plinth
    for y in range(13, 20):
        c.set(17, y, gl[2] if y < 19 else gl[1])
        c.set(18, y, gl[5] if y <= 16 else gl[4])
        c.set(19, y, gl[4] if y <= 15 else gl[3])
    c.set(20, 18, gl[4])
    c.set(20, 19, gl[1])
    c.set(18, 12, gl[3])

    # Sculpted ice harp seal eyes, frost muzzle highlight, and nose
    c.set(11, 5, gl[0])
    c.set(15, 5, gl[0])
    c.set(13, 5, cw[5])
    c.set(12, 6, gl[6])
    c.set(13, 6, gl[0])
    c.set(12, 7, gl[4])
    c.set(14, 7, gl[4])

    return c.img


def draw_winter_felt_bellows_seat():
    c = PixelCanvas(32, 16)
    cr = PALETTE["cream"]
    cd = PALETTE["cedar"]
    rd = PALETTE["red"]
    pv = PALETTE["pavement"]

    # 1. Soft opaque contact shadow along the floor (y=14..15)
    for x in range(4, 28):
        c.set(x, 15, pv[1] if x in (4, 13, 18, 27) else pv[0])
    for x in (4, 8, 13, 18, 23, 27):
        c.set(x, 14, pv[0])

    # 2. Left oval birch end plate (x=3..8, y=6..14) in 3/4 view
    left_plate_spans = {
        6: (4, 8),
        7: (3, 8),
        8: (3, 8),
        9: (3, 8),
        10: (3, 8),
        11: (3, 8),
        12: (3, 8),
        13: (4, 8),
        14: (5, 7),
    }
    for y, (x0, x1) in left_plate_spans.items():
        for x in range(x0, x1 + 1):
            if y == 14 or x == x0 or (x == 8 and y in (6, 7, 12, 13)):
                c.set(x, y, cd[0])
            elif x == 8:
                c.set(x, y, cd[2])
            elif y <= 7:
                c.set(x, y, cd[3] if x <= 5 else cd[2])
            elif y <= 10:
                c.set(x, y, cd[6] if x <= 5 else cd[5])
            elif y <= 12:
                c.set(x, y, cd[5] if x <= 5 else cd[4])
            else:
                c.set(x, y, cd[4] if x == 5 else cd[3])
    # Fine birch bark grain flecks on left plate
    c.set(5, 9, cd[4])
    c.set(6, 11, cd[3])

    # 3. Right oval birch end plate (x=23..28, y=6..14)
    right_plate_spans = {
        6: (23, 27),
        7: (23, 28),
        8: (23, 28),
        9: (23, 28),
        10: (23, 28),
        11: (23, 28),
        12: (23, 28),
        13: (23, 27),
        14: (24, 26),
    }
    for y, (x0, x1) in right_plate_spans.items():
        for x in range(x0, x1 + 1):
            if y == 14 or x == x1 or (x == 23 and y in (6, 7, 12, 13)):
                c.set(x, y, cd[0])
            elif x == 23:
                c.set(x, y, cd[2])
            elif y <= 7:
                c.set(x, y, cd[2])
            elif y <= 10:
                if x <= 25:
                    c.set(x, y, cd[5])
                elif x == 26:
                    c.set(x, y, cd[4])
                else:
                    c.set(x, y, cd[3])
            elif y <= 12:
                c.set(x, y, cd[4] if x <= 25 else cd[3])
            else:
                c.set(x, y, cd[3] if x == 24 else cd[2])
    c.set(25, 10, cd[3])
    c.set(26, 12, cd[2])

    # 4. Three deep accordion/bellows folds of red felt between the birch end plates (x=9..22, y=6..14)
    fold_starts = (9, 14, 19)
    for idx, fx in enumerate(fold_starts):
        for dx in range(4):
            x = fx + dx
            y_bot = 14 if dx in (1, 2) else 13
            for y in range(6, y_bot + 1):
                if y == y_bot:
                    c.set(x, y, rd[0])
                elif y <= 7:
                    # Shadow cast by the overhanging cream fleece pad
                    c.set(x, y, rd[2] if dx in (0, 1) else (rd[1] if dx == 2 else rd[0]))
                else:
                    if dx == 0:
                        col = rd[3] if idx == 2 else rd[4]
                    elif dx == 1:
                        if y in (8, 9) and idx < 2:
                            col = rd[5]
                        elif y in (8, 9) and idx == 2:
                            col = rd[4]
                        else:
                            col = rd[3] if (y >= 12 or idx == 2) else rd[4]
                    elif dx == 2:
                        col = rd[2] if y >= 11 else rd[3] if idx == 0 else rd[2]
                    else:
                        col = rd[1]
                    c.set(x, y, col)

    # Two deep recessed bellows valley creases between the three felt folds (x=13 and x=18)
    for cx_valley in (13, 18):
        for y in range(6, 13):
            if y in (6, 7, 8, 11, 12):
                c.set(cx_valley, y, rd[0])
            else:
                c.set(cx_valley, y, rd[1])
        c.set(cx_valley, 13, pv[0])

    # 5. Thick cream fleece pad overhanging the top (x=2..29, y=1..7; 3/4 top plane y=1..5)
    fleece_spans = {
        1: (5, 26),
        2: (3, 28),
        3: (2, 29),
        4: (2, 29),
        5: (2, 29),
        6: (3, 28),
    }
    tuft_dips = {5, 6, 10, 11, 15, 16, 20, 21, 25, 26}

    for y, (x0, x1) in fleece_spans.items():
        for x in range(x0, x1 + 1):
            if y == 1:
                c.set(x, y, cr[0])
            elif y == 2 and (x <= 4 or x >= 27):
                c.set(x, y, cr[0])
            elif x == x0 or x == x1:
                c.set(x, y, cr[0])
            elif y in (2, 3):
                # Visible 3/4 top plane of fluffy cream fleece cushion
                is_dimple = ((x * 3 + y * 5) % 7 == 0)
                if is_dimple:
                    c.set(x, y, cr[4] if x <= 20 else cr[3])
                elif x <= 18:
                    c.set(x, y, cr[6])
                elif x <= 25:
                    c.set(x, y, cr[5])
                else:
                    c.set(x, y, cr[4])
            elif y == 4:
                # Plump rounded front-top crest of the overhanging fleece pad
                if x in tuft_dips and x <= 21:
                    c.set(x, y, cr[6])
                elif x <= 23:
                    c.set(x, y, cr[5])
                else:
                    c.set(x, y, cr[4])
            elif y == 5:
                # Thick overhanging front fleece roll
                if x in (7, 13, 19, 24):
                    c.set(x, y, cr[2])
                elif x in tuft_dips:
                    c.set(x, y, cr[4] if x <= 21 else cr[3])
                else:
                    c.set(x, y, cr[3] if x <= 18 else cr[2])
            elif y == 6:
                if x in tuft_dips:
                    c.set(x, y, cr[3] if x <= 16 else cr[2])
                else:
                    c.set(x, y, cr[0])

    # Scalloped bottom outline under overhanging wool tufts at y=7
    for x in tuft_dips:
        c.set(x, 7, cr[0])

    return c.img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    px = img.load()
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-snowbound-butterfly-net", (32, 32), draw_snowbound_butterfly_net()),
        ("fa-ice-harp-seal", (32, 32), draw_ice_harp_seal()),
        ("fa-winter-felt-bellows-seat", (32, 16), draw_winter_felt_bellows_seat()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()