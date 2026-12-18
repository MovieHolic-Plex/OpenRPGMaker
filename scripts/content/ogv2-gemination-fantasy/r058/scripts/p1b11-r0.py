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


ALLOWED_RGB = set()
for _ramp in PALETTE.values():
    for _c in _ramp:
        ALLOWED_RGB.add(hex_to_rgb(_c))


class PixelCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px_access = self.img.load()

    def set_px(self, x, y, hex_color):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            self.px_access[ix, iy] = hex_to_rgba(hex_color)

    def render_region(self, interior, outline_fn):
        for (x, y) in interior:
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (nx, ny) not in interior and 0 <= nx < self.w and 0 <= ny < self.h:
                    oc = outline_fn(nx, ny, x, y) if callable(outline_fn) else outline_fn
                    if oc is not None:
                        self.px_access[nx, ny] = hex_to_rgba(oc)
        for (x, y), c in interior.items():
            if 0 <= x < self.w and 0 <= y < self.h:
                self.px_access[x, y] = hex_to_rgba(c)


def add_leaf_blade(region, p0, p1, p2, max_hw, is_front=True):
    teal = PALETTE["teal"]
    midori = PALETTE["midori"]
    steps = 90
    samples = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        bx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        by = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        dx = 2 * mt * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
        dy = 2 * mt * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
        ln = math.hypot(dx, dy) or 1.0
        # Normal pointing toward top-left lit side
        nx, ny = -dy / ln, dx / ln
        if nx + ny > 0:
            nx, ny = -nx, -ny
        if t < 0.25:
            hw = max_hw * (0.62 + 0.38 * (t / 0.25))
        else:
            hw = max_hw * math.pow(max(0.0, 1.0 - (t - 0.25) / 0.77), 0.72)
        samples.append((t, bx, by, nx, ny, hw))

    min_x = max(1, int(min(s[1] - s[5] - 1 for s in samples)))
    max_x = min(30, int(max(s[1] + s[5] + 1 for s in samples)) + 1)
    min_y = max(1, int(min(s[2] - s[5] - 1 for s in samples)))
    max_y = min(46, int(max(s[2] + s[5] + 1 for s in samples)) + 1)

    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            best_d2 = 1e9
            best_s = None
            for s in samples:
                d2 = (x - s[1]) ** 2 + (y - s[2]) ** 2
                if d2 < best_d2:
                    best_d2 = d2
                    best_s = s
            t, bx, by, nx, ny, hw = best_s
            dist = math.sqrt(best_d2)
            if dist <= hw and hw > 0.15:
                # Signed offset across V-folded leaf blade (+ is top-left lit half)
                proj = (x - bx) * nx + (y - by) * ny
                v = proj / max(hw, 0.5)
                droop = t > 0.78 and p2[1] > p1[1] + 2
                if droop:
                    col = teal[2] if v > 0 else teal[1]
                elif is_front:
                    if abs(v) < 0.16 and t < 0.85:
                        col = teal[2]
                    elif v >= 0.16:
                        if t < 0.75 and v < 0.72:
                            col = teal[5]
                        else:
                            col = teal[4]
                    else:
                        col = teal[3] if v > -0.68 else teal[2]
                else:
                    if abs(v) < 0.18 and t < 0.82:
                        col = teal[1]
                    elif v >= 0.18:
                        col = teal[4] if (t < 0.68 and v < 0.65) else teal[3]
                    else:
                        col = teal[2] if v > -0.65 else midori[2]
                region[(x, y)] = col


def draw_prize_leek():
    c = PixelCanvas(32, 48)
    wood = PALETTE["wood"]
    cedar = PALETTE["cedar"]
    teal = PALETTE["teal"]
    midori = PALETTE["midori"]
    white = PALETTE["white"]
    cream = PALETTE["cream"]
    straw = PALETTE["straw"]
    ink = PALETTE["ink"]
    pavement = PALETTE["pavement"]

    # 1. Soft opaque contact shadow under the oak stand feet and stretcher
    for y in range(37, 47):
        for x in range(4, 29):
            d_front = ((x - 12.0) / 7.8) ** 2 + ((y - 44.2) / 2.3) ** 2
            d_rear = ((x - 21.5) / 6.6) ** 2 + ((y - 40.3) / 2.2) ** 2
            d_mid = ((x - 16.8) / 5.2) ** 2 + ((y - 42.3) / 1.9) ** 2
            m = min(d_front, d_rear, d_mid)
            if m <= 0.58:
                c.set_px(x, y, ink[0])
            elif m <= 1.0:
                c.set_px(x, y, pavement[0])

    # 2. Short forked oak stand (rear foot, stretcher, upright post, back prong, front foot)
    stand_back = {}

    # Rear oak crossbar foot (x=16..26, y=37..41)
    for x in range(16, 27):
        y0 = 37 + (x - 16) // 5
        stand_back[(x, y0)] = wood[6] if x < 20 else wood[5]
        stand_back[(x, y0 + 1)] = wood[5] if x < 22 else wood[4]
        stand_back[(x, y0 + 2)] = wood[3] if x < 22 else wood[2]
        stand_back[(x, y0 + 3)] = wood[2] if x < 23 else wood[1]

    # Diagonal oak stretcher connecting rear foot to front foot
    for step in range(11):
        sx = int(round(12 + step * 0.8))
        sy = int(round(41 - step * 0.3))
        stand_back[(sx, sy - 1)] = wood[5]
        stand_back[(sx + 1, sy - 1)] = wood[4]
        stand_back[(sx, sy)] = wood[3]
        stand_back[(sx + 1, sy)] = wood[2]

    # Short vertical oak post under the fork (x=19..21, y=31..38)
    for y in range(31, 39):
        stand_back[(19, y)] = wood[4]
        stand_back[(20, y)] = wood[3]
        stand_back[(21, y)] = wood[2]

    # Back/left prong of the oak fork curving up behind the leek neck
    for y in range(24, 32):
        shift = (31 - y) * 0.65
        px0 = int(round(18.5 - shift))
        if y <= 25:
            # 3/4 top plane of left fork prong
            stand_back[(px0, y)] = cedar[5]
            stand_back[(px0 + 1, y)] = wood[6]
            stand_back[(px0 + 2, y)] = wood[5]
        else:
            stand_back[(px0, y)] = wood[5]
            stand_back[(px0 + 1, y)] = wood[4]
            stand_back[(px0 + 2, y)] = wood[3]

    # Front oak foot with notched saddle where the thick white shank rests
    for x in range(6, 19):
        y_base = 44 + (1 if x >= 13 else 0)
        if x <= 8:
            # Left raised shoulder of front foot (top plane + front face)
            stand_back[(x, 39)] = cedar[5] if x == 6 else wood[6]
            stand_back[(x, 40)] = wood[5]
            stand_back[(x, 41)] = wood[4]
            stand_back[(x, 42)] = wood[3]
            stand_back[(x, 43)] = wood[2]
        elif x >= 15:
            # Right raised shoulder of front foot (top plane + front/right face)
            stand_back[(x, 40)] = wood[5]
            stand_back[(x, 41)] = wood[4] if x < 17 else wood[3]
            stand_back[(x, 42)] = wood[3] if x < 17 else wood[2]
            stand_back[(x, 43)] = wood[2]
            stand_back[(x, y_base)] = wood[1]
        else:
            # Saddle directly beneath the leek's white shank
            stand_back[(x, 41)] = wood[1]
            stand_back[(x, 42)] = wood[3] if x < 12 else wood[2]
            stand_back[(x, 43)] = wood[4] if x < 12 else wood[3]
            stand_back[(x, y_base)] = wood[2]

    c.render_region(stand_back, wood[0])

    # 3. Back layer of the broad blue-green leaf fan
    back_leaves = {}
    add_leaf_blade(back_leaves, (18.2, 22.0), (8.0, 12.0), (2.2, 16.0), 2.5, is_front=False)
    add_leaf_blade(back_leaves, (19.8, 22.0), (27.2, 13.0), (29.5, 19.0), 2.5, is_front=False)
    add_leaf_blade(back_leaves, (19.5, 21.0), (24.0, 10.5), (28.2, 5.2), 2.8, is_front=False)
    c.render_region(back_leaves, teal[0])

    # 4. Foreground broad folded blue-green leaf fan blades
    front_leaves = {}
    add_leaf_blade(front_leaves, (18.5, 21.2), (11.5, 11.0), (4.8, 4.2), 3.0, is_front=True)
    add_leaf_blade(front_leaves, (19.0, 21.2), (17.5, 11.0), (16.2, 2.5), 3.1, is_front=True)
    c.render_region(front_leaves, teal[0])

    # 5. Thick leaning white leek shank transitioning into leaf sheath collar
    ax, ay = 8.8, 38.6
    bx, by = 19.0, 20.8
    abx, aby = bx - ax, by - ay
    ab_len2 = abx * abx + aby * aby
    ab_len = math.sqrt(ab_len2)
    ux, uy = abx / ab_len, aby / ab_len
    # Perpendicular normal toward top-left lit side
    nx, ny = uy, -ux
    if nx + ny > 0:
        nx, ny = -nx, -ny

    shank = {}
    shank_t = {}
    for y in range(18, 43):
        for x in range(5, 25):
            px, py = x - ax, y - ay
            t = (px * abx + py * aby) / ab_len2
            proj_n = px * nx + py * ny
            if -0.10 <= t <= 1.03:
                if t < 0.0:
                    # Rounded 3/4 front-left bulb end resting on front foot
                    rad = 4.25 * math.sqrt(max(0.0, 1.0 - (t / 0.11) ** 2))
                elif t < 0.35:
                    rad = 4.25 + 0.15 * math.sin((t / 0.35) * math.pi)
                elif t < 0.82:
                    rad = 4.25 - 0.65 * ((t - 0.35) / 0.47)
                else:
                    rad = 3.60 + 0.45 * ((t - 0.82) / 0.21)

                if abs(proj_n) <= rad and rad > 0.2:
                    v = proj_n / rad  # +1 top-left sunlit, -1 bottom-right shaded
                    # Natural V-shaped leaf sheath chevron offset
                    t_sheath = t - 0.07 * (1.0 - abs(v))
                    shank_t[(x, y)] = t_sheath

                    if t_sheath < 0.56:
                        # Thick gleaming white shank
                        if v > 0.68:
                            col = white[5]
                        elif v > 0.12:
                            col = white[6]
                        elif v > -0.28:
                            col = white[5]
                        elif v > -0.68:
                            col = white[4]
                        else:
                            col = white[2] if v < -0.84 else white[3]
                        # Subtle longitudinal ribs & sheath ring lines
                        if abs(t_sheath - 0.36) < 0.028 or abs(t_sheath - 0.50) < 0.025:
                            col = white[4] if v > 0 else white[2]
                        elif int(round((v + 1.0) * 3.5)) % 3 == 0 and -0.55 < v < 0.15 and (x + y) % 2 == 0:
                            col = white[4]
                    elif t_sheath < 0.68:
                        # Cream to pale yellow-green transition
                        if v > 0.25:
                            col = cream[6] if t_sheath < 0.62 else midori[7]
                        elif v > -0.35:
                            col = midori[6]
                        else:
                            col = midori[5] if v > -0.72 else midori[4]
                    elif t_sheath < 0.80:
                        # Sage-green outer collar
                        if v > 0.25:
                            col = midori[6]
                        elif v > -0.30:
                            col = midori[5]
                        else:
                            col = midori[3]
                    else:
                        # Blue-green folded collar merging into fan
                        if abs(v) < 0.16:
                            col = teal[2]
                        elif v >= 0.16:
                            col = teal[5] if v < 0.72 else teal[4]
                        else:
                            col = teal[3] if v > -0.65 else teal[1]

                    shank[(x, y)] = col

    def shank_outline_fn(ox, oy, ix, iy):
        ts = shank_t.get((ix, iy), 0.0)
        if ts < 0.58:
            return white[0]
        if ts < 0.76:
            return midori[0]
        return teal[0]

    c.render_region(shank, shank_outline_fn)

    # Root plate & fibrous root whiskers projecting off the front-left bulb end
    roots = {
        (6, 38): cream[5],
        (7, 38): cream[4],
        (6, 39): cream[4],
        (7, 39): cream[3],
        (7, 40): cream[2],
    }
    c.render_region(roots, cream[0])
    # Crisp fibrous root tufts
    for rx, ry, rc in (
        (4, 38, straw[4]), (5, 38, cream[4]),
        (3, 40, cream[0]), (4, 40, straw[3]), (5, 40, cream[3]),
        (5, 41, cream[0]), (6, 41, straw[2]),
        (6, 42, cream[0]), (7, 42, straw[2]),
    ):
        c.set_px(rx, ry, rc)

    # 6. Front-right prong of the forked oak stand wrapping over the leek neck
    front_prong = {}
    for y in range(26, 33):
        shift = (32 - y) * 0.58
        px0 = int(round(20.0 + shift))
        if y == 26:
            # Crisp 3/4 top bevel of front-right fork prong
            front_prong[(px0, y)] = cedar[5]
            front_prong[(px0 + 1, y)] = wood[6]
            front_prong[(px0 + 2, y)] = wood[5]
        elif y == 27:
            front_prong[(px0, y)] = wood[5]
            front_prong[(px0 + 1, y)] = wood[4]
            front_prong[(px0 + 2, y)] = wood[3]
        else:
            front_prong[(px0, y)] = wood[4]
            front_prong[(px0 + 1, y)] = wood[3]
            front_prong[(px0 + 2, y)] = wood[2]

    c.render_region(front_prong, wood[0])

    # Crisp front cradle lip highlight where shank settles onto front oak foot
    c.set_px(10, 42, wood[0])
    c.set_px(11, 42, wood[0])
    c.set_px(10, 43, wood[4])
    c.set_px(11, 43, wood[4])

    return c.img


def draw_melon_topiary():
    c = PixelCanvas(32, 32)
    foliage = PALETTE["foliage"]
    moss = PALETTE["moss"]
    green = PALETTE["green"]
    wood = PALETTE["wood"]
    soil = PALETTE["soil"]
    ink = PALETTE["ink"]
    pavement = PALETTE["pavement"]

    # 1. Ground contact shadow under soil bed
    for y in range(25, 31):
        for x in range(5, 27):
            d = ((x - 15.5) / 10.6) ** 2 + ((y - 28.0) / 2.4) ** 2
            if d <= 0.60:
                c.set_px(x, y, ink[0])
            elif d <= 1.0:
                c.set_px(x, y, pavement[0])

    # 2. 3/4 oval garden soil mound at the base
    soil_reg = {}
    for y in range(24, 30):
        for x in range(6, 26):
            bump = 0.08 * math.sin(x * 1.3)
            d = ((x - 15.5) / 9.8) ** 2 + ((y - 26.6) / 2.6) ** 2 + bump
            if d <= 1.0:
                if abs(x - 15.5) <= 4.8 and y <= 27:
                    col = soil[0] if abs(x - 15.5) <= 2.5 else soil[1]
                elif x < 12 and y <= 26:
                    col = soil[5] if (x + y) % 3 == 0 else soil[4]
                elif x < 16:
                    col = soil[4] if (x * 3 + y) % 5 == 0 else soil[3]
                else:
                    col = soil[3] if (x + y) % 4 == 0 else soil[2]
                soil_reg[(x, y)] = col

    c.render_region(soil_reg, soil[0])

    # 3. Short woody trunk rising from soil center to underside of melon topiary
    trunk = {}
    for y in range(21, 27):
        x_lo = 13 if y == 26 else 14
        x_hi = 18 if y == 26 else 17
        for x in range(x_lo, x_hi + 1):
            if y <= 22:
                col = wood[2] if x <= 15 else wood[1]
            else:
                if x <= 14:
                    col = wood[5]
                elif x == 15:
                    col = wood[4]
                elif x == 16:
                    col = wood[3]
                else:
                    col = wood[2]
            trunk[(x, y)] = col

    c.render_region(trunk, wood[0])

    # 4. Clipped shrub forming a thick watermelon wedge:
    #    flat sloping top plane (~42% height) + curved front wedge face + rounded dark-green underside
    wedge = {}
    wedge_zone = {}
    for x in range(3, 29):
        u = (x - 15.5) / 13.0
        s = math.sqrt(max(0.0, 1.0 - u * u))
        # Flat top plane slopes steadily from upper-left down toward mid-right
        y_top_center = 6.8 + 2.2 * u
        top_half_h = 3.3 * s + 0.4
        y_back = int(round(y_top_center - top_half_h))
        y_front_lip = int(round(y_top_center + top_half_h))
        y_bot = int(round(y_top_center + 3.7 * s + 10.5 * math.pow(s, 1.15)))

        for y in range(y_back, y_bot + 1):
            is_top_plane = y <= y_front_lip
            if is_top_plane:
                v_front = 0.0
            else:
                v_front = (y - y_front_lip) / 10.5

            # Continuous semicircular radial coordinate (1.0 along rounded rind underside & both tips)
            rho = math.hypot(u, v_front)

            if rho >= 0.73:
                # Rounded dark-green underside & thick rind ends
                wedge_zone[(x, y)] = "rind"
                if is_top_plane:
                    col = green[3] if u < 0 else green[2]
                else:
                    angle = math.atan2(v_front, u)
                    stripe = math.sin(angle * 8.0) > 0.25
                    if y >= y_bot - 1 and u > -0.25:
                        col = green[0] if not stripe else green[1]
                    elif u < -0.25 and rho < 0.90:
                        col = green[3] if stripe else green[2]
                    elif u < 0.30:
                        col = green[2] if stripe else green[1]
                    else:
                        col = green[1] if stripe else green[0]
            elif rho >= 0.62:
                # Pale yellow-green inner rind band
                wedge_zone[(x, y)] = "inner_rind"
                if is_top_plane:
                    col = moss[5]
                else:
                    col = moss[5] if u < -0.15 else (moss[4] if u < 0.45 else moss[3])
            else:
                # Clipped inner wedge foliage
                wedge_zone[(x, y)] = "top" if is_top_plane else "front"
                if is_top_plane:
                    # Flat sloping sheared top plane catching top-left light
                    if y == y_front_lip:
                        col = moss[5] if u < 0.25 else foliage[6]
                    elif u < 0.05:
                        col = moss[5] if (x * 3 + y) % 7 == 0 else foliage[6]
                    else:
                        col = foliage[6] if (x + y * 2) % 5 == 0 else foliage[5]
                else:
                    # Shaded front face of clipped shrub wedge
                    leaf_tex = (x * 5 + y * 3) % 6
                    if u < -0.15:
                        col = foliage[5] if leaf_tex == 0 else foliage[4]
                    elif u < 0.35:
                        col = foliage[4] if leaf_tex < 4 else foliage[3]
                    else:
                        col = foliage[3] if leaf_tex < 4 else foliage[2]

            wedge[(x, y)] = col

    # Subtle clipped dark seed dimples arranged in an arc on the front wedge face
    for sx, sy in ((9, 11), (12, 13), (15, 14), (18, 15), (21, 14)):
        if (sx, sy) in wedge:
            wedge[(sx, sy)] = foliage[0]
        if (sx, sy + 1) in wedge and wedge_zone.get((sx, sy + 1)) == "front":
            wedge[(sx, sy + 1)] = foliage[5]

    # Small organic clipped leaf tufts on outer side edges
    for tx, ty, tc in ((7, 4, foliage[6]), (14, 3, foliage[6]), (22, 5, foliage[5])):
        wedge[(tx, ty)] = tc
        wedge_zone[(tx, ty)] = "top"

    def wedge_outline_fn(ox, oy, ix, iy):
        z = wedge_zone.get((ix, iy), "rind")
        if z == "rind":
            return green[0]
        return foliage[0]

    c.render_region(wedge, wedge_outline_fn)
    return c.img


def draw_picket_trug():
    c = PixelCanvas(32, 32)
    green = PALETTE["green"]
    midori = PALETTE["midori"]
    foliage = PALETTE["foliage"]
    moss = PALETTE["moss"]
    wood = PALETTE["wood"]
    cedar = PALETTE["cedar"]
    white = PALETTE["white"]
    yellow = PALETTE["yellow"]
    orange = PALETTE["orange"]
    ink = PALETTE["ink"]
    pavement = PALETTE["pavement"]

    # 1. Soft opaque contact shadow under the shallow trug and lowest spilling daisy
    for y in range(25, 30):
        for x in range(4, 28):
            d_base = ((x - 15.5) / 11.2) ** 2 + ((y - 26.8) / 2.2) ** 2
            d_flower = ((x - 16.0) / 3.8) ** 2 + ((y - 28.0) / 1.6) ** 2
            m = min(d_base, d_flower)
            if m <= 0.58:
                c.set_px(x, y, ink[0])
            elif m <= 1.0:
                c.set_px(x, y, pavement[0])

    # 2. Shallow green garden basket: back wall, interior cut stems, pointed slat ends, low front
    basket = {}

    # Back wall & interior cavity (3/4 top-down open top plane y=13..20)
    for x in range(8, 24):
        basket[(x, 13)] = midori[6] if x < 15 else midori[5]
        basket[(x, 14)] = green[2] if x < 16 else green[1]
        basket[(x, 15)] = midori[2] if x < 16 else midori[1]
        for y in range(16, 20):
            basket[(x, y)] = foliage[0] if (x + y) % 2 == 0 else midori[0]

    # Freshly cut green daisy stems & notched leaves nestled inside the open shallow basket
    interior_stems = [
        # Left daisy cut stem & leaf
        (13, 15, moss[5]), (12, 16, foliage[5]), (11, 17, foliage[4]), (10, 18, foliage[4]), (10, 19, foliage[5]),
        (8, 17, foliage[3]), (9, 17, foliage[4]), (9, 18, foliage[3]),
        # Center daisy cut stem & leaf
        (16, 15, moss[5]), (16, 16, foliage[5]), (16, 17, foliage[4]), (16, 18, foliage[4]), (16, 19, foliage[5]),
        (14, 17, foliage[4]), (15, 17, foliage[5]), (14, 18, foliage[3]),
        # Right daisy cut stem & leaf
        (19, 15, moss[4]), (20, 16, foliage[4]), (21, 17, foliage[4]), (21, 18, foliage[3]), (22, 19, foliage[4]),
        (18, 17, foliage[3]), (19, 18, foliage[4]), (23, 18, foliage[3]),
    ]
    for sx, sy, sc in interior_stems:
        basket[(sx, sy)] = sc

    # Left pointed slat end: 3 stepped vertical green picket slats with pointed tips
    # Picket L1 (back-left, x=3..4, peak at y=11)
    basket[(3, 11)] = midori[6]
    for y in range(12, 23):
        basket[(3, y)] = midori[6] if y < 16 else green[4]
        basket[(4, y)] = midori[1] if y >= 13 else green[4]

    # Picket L2 (center-left tallest, x=5..6, peak at y=9)
    basket[(5, 9)] = midori[6]
    basket[(5, 10)] = midori[6]
    basket[(6, 10)] = green[4]
    for y in range(11, 25):
        basket[(5, y)] = midori[6] if y < 14 else green[4]
        basket[(6, y)] = midori[1] if y >= 14 else green[3]

    # Picket L3 (front-left, x=7..8, peak at y=11)
    basket[(7, 11)] = midori[6]
    basket[(7, 12)] = midori[5]
    basket[(8, 12)] = green[4]
    for y in range(13, 26):
        basket[(7, y)] = green[4] if y < 20 else green[3]
        basket[(8, y)] = green[3] if y < 21 else green[2]

    # Right pointed slat end: 3 stepped vertical green picket slats with pointed tips
    # Picket R1 (back-right, x=23..24, peak at y=11)
    basket[(24, 11)] = midori[5]
    for y in range(12, 23):
        basket[(23, y)] = green[2]
        basket[(24, y)] = midori[0] if y >= 13 else green[3]

    # Picket R2 (center-right tallest, x=25..26, peak at y=9)
    basket[(26, 9)] = midori[5]
    basket[(25, 10)] = midori[5]
    basket[(26, 10)] = green[3]
    for y in range(11, 25):
        basket[(25, y)] = green[3] if y < 16 else green[2]
        basket[(26, y)] = midori[0] if y >= 14 else green[2]

    # Picket R3 (front-right, x=27..28, peak at y=11)
    basket[(28, 11)] = midori[4]
    basket[(27, 12)] = green[3]
    basket[(28, 12)] = green[2]
    for y in range(13, 26):
        basket[(27, y)] = green[2] if y < 20 else green[1]
        basket[(28, y)] = green[1] if y < 22 else midori[1]

    # Low front horizontal green slat wall (y=20..25, x=9..23)
    for x in range(9, 24):
        basket[(x, 20)] = midori[5] if x < 16 else midori[4]
        basket[(x, 21)] = green[3] if x < 16 else green[2]
        basket[(x, 22)] = green[3] if x < 14 else green[2]
        basket[(x, 23)] = midori[1] if x < 16 else midori[0]
        basket[(x, 24)] = green[2] if x < 15 else green[1]
        basket[(x, 25)] = green[2] if x < 12 else green[1]

    c.render_region(basket, green[0])

    # 3. One broad bentwood handle arching cleanly over the center cavity
    handle = {}
    for step in range(80):
        t = step / 79.0
        angle = math.pi * (1.0 - t)  # pi (left) -> 0 (right)
        hx = 15.5 + 7.2 * math.cos(angle)
        hy = 13.5 - 10.2 * math.sin(angle)
        ix = int(round(hx))
        iy = int(round(hy))
        # Broad 3px strap showing flat top plane + front/under thickness in 3/4 view
        top_c = cedar[6] if ix <= 15 else (cedar[5] if ix <= 19 else cedar[4])
        mid_c = cedar[5] if ix <= 14 else (cedar[4] if ix <= 19 else wood[4])
        bot_c = wood[4] if ix <= 13 else (wood[3] if ix <= 18 else wood[2])
        handle[(ix, iy)] = top_c
        handle[(ix, iy + 1)] = mid_c
        if 10 <= ix <= 21:
            handle[(ix, iy + 2)] = bot_c
        elif ix < 10:
            handle[(ix + 1, iy)] = mid_c
        else:
            handle[(ix - 1, iy)] = bot_c

    c.render_region(handle, wood[0])

    # Overhanging green stems & cast shadows on the low front slats before drawing daisies
    for sx, sy, sc in (
        (10, 19, foliage[4]), (10, 20, foliage[3]),
        (16, 19, foliage[5]), (16, 20, foliage[4]), (16, 21, foliage[3]),
        (21, 19, foliage[4]), (22, 20, foliage[3]),
        # Cast shadows from spilling petals onto green front slats
        (10, 24, green[0]), (11, 24, green[0]),
        (13, 25, green[0]), (19, 25, green[0]),
        (22, 24, green[0]), (23, 24, green[0]),
    ):
        c.set_px(sx, sy, sc)

    # 4. Three freshly cut white daisies spilling over the low front
    def make_daisy(cx, cy, tall=False):
        d = {}
        # Scalloped white petals lit from top-left
        petals = [
            (-1, -2, white[6]), (1, -2, white[5]),
            (-2, -1, white[6]), (-1, -1, white[6]), (0, -1, white[4]), (1, -1, white[5]), (2, -1, white[5]),
            (-3, 0, white[6]), (-2, 0, white[6]), (-1, 0, white[5]), (2, 0, white[5]), (3, 0, white[4]),
            (-2, 1, white[5]), (-1, 1, white[5]), (2, 1, white[4]), (3, 1, white[3]),
            (-1, 2, white[5]), (0, 2, white[3]), (1, 2, white[4]), (2, 2, white[3]),
        ]
        if tall:
            petals.extend([
                (-3, 1, white[5]),
                (-2, 2, white[5]),
                (-1, 3, white[4]), (1, 3, white[3]),
            ])
        for dx, dy, col in petals:
            d[(cx + dx, cy + dy)] = col
        # Warm golden-yellow button center (2x2)
        d[(cx, cy)] = yellow[5]
        d[(cx + 1, cy)] = yellow[4]
        d[(cx, cy + 1)] = yellow[3]
        d[(cx + 1, cy + 1)] = orange[3]
        return d

    c.render_region(make_daisy(10, 20, tall=False), white[0])
    c.render_region(make_daisy(21, 20, tall=False), white[0])
    c.render_region(make_daisy(16, 23, tall=True), white[0])

    return c.img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel index {idx}")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at index {idx} is not in locked palette"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    random.seed(2026)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-garden-prize-leek", (32, 48), draw_prize_leek()),
        ("fa-garden-melon-topiary", (32, 32), draw_melon_topiary()),
        ("fa-garden-picket-trug", (32, 32), draw_picket_trug()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()