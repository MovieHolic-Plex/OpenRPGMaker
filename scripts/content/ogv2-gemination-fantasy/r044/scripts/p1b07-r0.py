import math
import os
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


PAL = {
    name: [hex_to_rgb(c) + (255,) for c in shades]
    for name, shades in PALETTE_HEX.items()
}
ALLOWED_RGB = {hex_to_rgb(c) for shades in PALETTE_HEX.values() for c in shades}


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def put(self, x, y, color):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            self.px[ix, iy] = color

    def hline(self, x1, x2, y, color):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(int(x1), int(x2) + 1):
            self.put(x, y, color)

    def vline(self, x, y1, y2, color):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(int(y1), int(y2) + 1):
            self.put(x, y, color)

    def line(self, x0, y0, x1, y1, color):
        x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.put(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def paint_region(self, region, outline_color, shader_fn):
        for (x, y) in region:
            if 0 <= x < self.w and 0 <= y < self.h:
                is_edge = (
                    (x - 1, y) not in region
                    or (x + 1, y) not in region
                    or (x, y - 1) not in region
                    or (x, y + 1) not in region
                )
                if is_edge:
                    self.px[x, y] = outline_color
                else:
                    self.px[x, y] = shader_fn(x, y)


def dist_point_to_segment(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    l2 = vx * vx + vy * vy
    if l2 == 0.0:
        return math.hypot(px - ax, py - ay), 0.0
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    proj_x = ax + t * vx
    proj_y = ay + t * vy
    return math.hypot(px - proj_x, py - proj_y), t


def ellipse_region(cx, cy, rx, ry):
    pts = set()
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if nx * nx + ny * ny <= 1.0:
                pts.add((x, y))
    return pts


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected size {(expected_w, expected_h)}, got {img.size}")
    px = img.load()
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} not in locked palette"
                )


# ---------------------------------------------------------------------------
# Sprite 1: fa-rosebud-pawn-stool (32x32)
# ---------------------------------------------------------------------------
def build_arched_leaf(x0, y0, x1, y1, half_w, arch_dy):
    region = set()
    centerline = []
    steps = 48
    for i in range(steps + 1):
        t = i / steps
        cx = x0 + (x1 - x0) * t
        cy = y0 + (y1 - y0) * t - arch_dy * math.sin(math.pi * t)
        r = half_w * (math.sin(math.pi * (t ** 0.72)))
        centerline.append((cx, cy, t))
        ir = int(math.ceil(r + 1))
        for py in range(int(cy) - ir, int(cy) + ir + 1):
            for px in range(int(cx) - ir, int(cx) + ir + 1):
                if (px - cx) ** 2 + (py - cy) ** 2 <= r * r + 0.08:
                    region.add((px, py))
    return region, centerline


def draw_rosebud_pawn_stool():
    c = Canvas(32, 32)
    fol = PAL["foliage"]
    mos = PAL["moss"]
    pnk = PAL["pink"]
    pav = PAL["pavement"]

    # 0. Soft contact shadow under four-leaf foot
    shadow_outer = ellipse_region(15.5, 25.8, 7.6, 3.0)
    shadow_inner = ellipse_region(15.5, 25.6, 5.8, 2.2)
    for (ax, ay, bx, by, rad) in [
        (14, 25, 4.0, 29.0, 2.3),
        (17, 25, 27.5, 29.0, 2.5),
        (14, 23, 5.0, 20.5, 1.8),
        (17, 23, 26.5, 20.5, 2.0),
    ]:
        for y in range(18, 31):
            for x in range(2, 30):
                d, _ = dist_point_to_segment(x, y, ax, ay, bx, by)
                if d <= rad:
                    shadow_outer.add((x, y))
                if d <= rad - 0.85:
                    shadow_inner.add((x, y))
    for (x, y) in shadow_outer:
        c.put(x, y, pav[1])
    for (x, y) in shadow_inner:
        c.put(x, y, pav[0])

    # Helper to paint each foot leaf with veins and top-left lighting
    def paint_foot_leaf(x0, y0, x1, y1, half_w, arch_dy, light_bias):
        reg, cline = build_arched_leaf(x0, y0, x1, y1, half_w, arch_dy)

        def shade(x, y):
            best_d = 999.0
            best_cy = y
            best_t = 0.5
            for (cx, cy, t) in cline:
                d = (x - cx) ** 2 + (y - cy) ** 2
                if d < best_d:
                    best_d = d
                    best_cy = cy
                    best_t = t
            dy = y - best_cy
            if abs(dy) <= 0.48 and 0.15 < best_t < 0.88:
                return fol[3] if light_bias >= 0 else fol[2]
            score = -dy * 1.15 - (x - 15.5) * 0.08 + light_bias
            if score > 1.15:
                return fol[6] if (best_t < 0.65 and x < 16) else fol[5]
            if score > 0.25:
                return fol[5] if light_bias >= 0 else fol[4]
            if score > -0.65:
                return fol[4] if light_bias >= 0 else fol[3]
            return fol[2] if light_bias >= 0 else fol[1]

        c.paint_region(reg, fol[0], shade)

    # 1. Back two leaves of the wide four-leaf foot
    paint_foot_leaf(14.0, 23.0, 3.8, 19.2, 2.75, 1.1, 0.35)
    paint_foot_leaf(17.0, 23.0, 27.2, 19.2, 2.75, 1.1, -0.35)

    # Central hub connecting the 4 leaves
    hub_reg = ellipse_region(15.5, 24.0, 4.6, 2.4)
    c.paint_region(
        hub_reg,
        fol[0],
        lambda x, y: fol[4] if x < 15 else (fol[3] if x < 18 else fol[2]),
    )

    # Front two wide leaves of the four-leaf foot
    paint_foot_leaf(13.8, 24.0, 2.8, 28.2, 3.25, 1.35, 0.55)
    paint_foot_leaf(17.2, 24.0, 28.2, 28.2, 3.25, 1.35, -0.25)

    # Re-knit central stem seat collar over inner leaf roots
    collar_reg = ellipse_region(15.5, 23.4, 4.3, 1.8)
    c.paint_region(
        collar_reg,
        mos[0],
        lambda x, y: mos[4] if x <= 14 else (mos[3] if x <= 17 else mos[2]),
    )

    # 2. Thick spiral stem (y = 13..23)
    stem_reg = set()
    for y in range(13, 24):
        twist = 0.65 * math.sin((y - 13) * 1.15)
        t_h = (y - 13) / 10.0
        base_r = 3.6 + 0.7 * (t_h ** 1.4)
        cx = 15.5 + 0.35 * math.sin((y - 13) * 0.95)
        for x in range(10, 22):
            if abs(x - (cx + twist * 0.25)) <= base_r:
                stem_reg.add((x, y))

    def shade_stem(x, y):
        # Diagonal helical phase wrapping top-left to bottom-right
        phase = ((x - 11) * 0.58 + (y - 13) * 0.92) % 3.8
        nx = (x - 15.5) / 4.0
        if phase < 0.85:
            return mos[1] if nx < 0.2 else mos[0]
        if phase < 2.05:
            if nx < -0.25:
                return mos[5]
            if nx < 0.35:
                return mos[4]
            return mos[3]
        if nx < -0.2:
            return mos[4]
        if nx < 0.35:
            return mos[3]
        return mos[2] if nx < 0.65 else mos[1]

    c.paint_region(stem_reg, mos[0], shade_stem)

    # 3. Calyx base cup under cushion
    calyx_reg = ellipse_region(15.5, 13.6, 6.4, 2.2)
    c.paint_region(
        calyx_reg,
        fol[0],
        lambda x, y: fol[4] if x < 14 else (fol[3] if x < 18 else fol[2]),
    )

    # 4. Round rose-pink cushion (3/4 top plane y=2..7, curved front face y=8..14)
    cushion_reg = set()
    for y in range(2, 15):
        for x in range(7, 25):
            nx = (x - 15.5) / 8.7
            # Slightly fuller top dome + plump pouf bottom
            ny = (y - 8.2) / (6.1 if y <= 8 else 5.8)
            if nx * nx + ny * ny <= 1.0:
                cushion_reg.add((x, y))

    def shade_cushion(x, y):
        # Top plane ellipse centered at (15.5, 5.5)
        tnx = (x - 15.5) / 7.1
        tny = (y - 5.4) / 2.9
        in_top = (tnx * tnx + tny * tny) <= 1.0
        if in_top:
            if tnx + tny < -0.35:
                return pnk[5]
            if tnx + tny < 0.55:
                return pnk[4]
            return pnk[3]
        # Front rounded face of the rose cushion
        light = -(x - 15.5) * 0.14 - (y - 8.0) * 0.18
        if light > 0.45:
            return pnk[4]
        if light > -0.22:
            return pnk[3]
        if light > -0.85:
            return pnk[2]
        return pnk[1]

    c.paint_region(cushion_reg, pnk[0], shade_cushion)

    # Rosebud spiral petal creases & soft petal rim highlights on top plane + cheeks
    for (px, py) in [(14, 5), (15, 4), (16, 4), (17, 5), (16, 6), (15, 6)]:
        c.put(px, py, pnk[3])
    for (px, py) in [(15, 5), (18, 5), (17, 6), (13, 6)]:
        c.put(px, py, pnk[2])
    for (px, py) in [(13, 4), (14, 3), (15, 3), (12, 5), (14, 6), (11, 6), (10, 7)]:
        c.put(px, py, pnk[5])
    # Subtle rose petal overlap curves on cushion front cheeks
    for (px, py) in [(10, 9), (11, 10), (12, 11)]:
        c.put(px, py, pnk[2])
    for (px, py) in [(21, 9), (20, 10), (19, 11)]:
        c.put(px, py, pnk[1])

    # 5. Three upright sepals cradling the rose-pink cushion (left, right, front-center)
    # Left upright sepal
    left_sepal = set()
    for y in range(3, 15):
        t = (14 - y) / 11.0  # 0 at base y=14, 1 at tip y=3
        cx = 9.3 - 3.0 * math.sin(math.pi * (t ** 0.75) * 0.75)
        hw = 2.3 * (1.0 - t ** 1.65) + 0.45
        for x in range(4, 13):
            if abs(x - cx) <= hw:
                left_sepal.add((x, y))
    left_sepal.add((6, 3))

    def shade_left_sepal(x, y):
        if x <= 6 and y <= 9:
            return fol[6]
        return fol[5] if x <= 7 else fol[4]

    c.paint_region(left_sepal, fol[0], shade_left_sepal)
    c.put(6, 4, fol[5])
    for y in range(8, 12):
        if (9, y) in cushion_reg and (9, y) not in left_sepal:
            c.put(9, y, pnk[2])

    # Right upright sepal
    right_sepal = {(31 - x, y) for (x, y) in left_sepal}

    def shade_right_sepal(x, y):
        if x <= 24:
            return fol[4]
        return fol[3] if y <= 10 else fol[2]

    c.paint_region(right_sepal, fol[0], shade_right_sepal)
    c.put(25, 4, fol[3])
    for y in range(8, 12):
        if (22, y) in cushion_reg and (22, y) not in right_sepal:
            c.put(22, y, pnk[1])

    # Front-center upright sepal rising from calyx base
    center_sepal = set()
    for y in range(7, 16):
        t = (15 - y) / 8.0  # 0 at base y=15, 1 at tip y=7
        hw = 3.4 * (1.0 - t ** 1.35) + 0.55
        for x in range(11, 21):
            if abs(x - 15.5) <= hw:
                center_sepal.add((x, y))
    # Bridge base into left/right sepals along calyx rim y=13..15
    for x in range(10, 22):
        center_sepal.add((x, 14))
        if 11 <= x <= 20:
            center_sepal.add((x, 13))

    def shade_center_sepal(x, y):
        if x <= 14:
            return fol[5]
        if x == 15:
            return fol[5] if y <= 11 else fol[4]
        if x == 16:
            return fol[3]
        return fol[2] if x <= 18 else fol[1]

    c.paint_region(center_sepal, fol[0], shade_center_sepal)
    c.put(15, 8, fol[5])
    c.put(16, 8, fol[3])
    # Contact shadow from center sepal onto right side of pink cushion
    for (sx, sy) in [(18, 9), (18, 10), (19, 11), (19, 12)]:
        c.put(sx, sy, pnk[1])

    return c.img


# ---------------------------------------------------------------------------
# Sprite 2: fa-poppy-seed-shaker-cart (32x32)
# ---------------------------------------------------------------------------
def draw_disc_wheel(c, cx, cy, rx, ry, rim_dx, rim_dy, shade_offset=0):
    ced = PAL["cedar"]
    front_reg = ellipse_region(cx, cy, rx, ry)
    back_reg = ellipse_region(cx + rim_dx, cy + rim_dy, rx, ry)
    full_reg = front_reg | back_reg

    def s_idx(i):
        return max(1, min(6, i - shade_offset))

    def shade(x, y):
        in_front = (x, y) in front_reg
        if not in_front:
            # 3/4 visible top/side wooden rim thickness plane
            light = -(x - cx) * 0.2 - (y - cy) * 0.25
            return ced[s_idx(6 if light > 0.3 else 5)]
        # Front wooden disc face
        dx = x - cx
        dy = y - cy
        r = math.hypot(dx / rx, dy / ry)
        # Rim bevel separating top thickness from front disc face
        if (x - 1, y - 1) not in front_reg and (x - 1, y - 1) in full_reg:
            return ced[s_idx(3)]
        grain = int(round(r * 4.2)) % 2
        light = -dx * 0.22 - dy * 0.25
        if light > 0.55:
            base = 5
        elif light > -0.15:
            base = 4
        elif light > -0.85:
            base = 3
        else:
            base = 2
        if grain == 1 and r > 0.42:
            base = max(1, base - 1)
        return ced[s_idx(base)]

    c.paint_region(full_reg, ced[0], shade)


def draw_poppy_seed_shaker_cart():
    c = Canvas(32, 32)
    mid = PAL["midori"]
    strw = PAL["straw"]
    ced = PAL["cedar"]
    wd = PAL["wood"]
    pav = PAL["pavement"]
    kur = PAL["kuro"]

    # 0. Ground contact shadow under wheels, pod belly, and resting forked handle tips
    shadow_pts_outer = set()
    shadow_pts_inner = set()
    for (cx, cy, rx, ry) in [
        (14.5, 27.6, 5.4, 2.0),  # near wheel shadow
        (11.0, 24.6, 5.2, 2.0),  # low tipped pod shadow
        (28.2, 21.3, 2.2, 1.3),  # far fork tip ground shadow
        (27.2, 27.3, 2.6, 1.4),  # near fork tip ground shadow
    ]:
        shadow_pts_outer |= ellipse_region(cx, cy, rx, ry)
        shadow_pts_inner |= ellipse_region(cx, cy, max(1.0, rx - 1.1), max(0.7, ry - 0.6))
    # Shadow line under resting near fork arm
    for x in range(21, 28):
        sy = int(round(20 + (x - 21) * 1.05))
        shadow_pts_outer.add((x, sy + 1))
    for (x, y) in shadow_pts_outer:
        c.put(x, y, pav[1])
    for (x, y) in shadow_pts_inner:
        c.put(x, y, pav[0])

    # Tiny spilled poppy seeds on the ground beneath the tipped shaker crown
    for (sx, sy, col) in [(2, 24, kur[1]), (4, 25, kur[2]), (3, 26, kur[1])]:
        c.put(sx, sy, col)

    # 1. Far wooden disc wheel (peeking clearly above/behind the pod in 3/4 view)
    draw_disc_wheel(c, cx=14.2, cy=9.0, rx=4.6, ry=4.8, rim_dx=0.7, rim_dy=-1.3, shade_offset=1)

    # 2. Forked wooden push handle resting on the ground behind the pod (right side)
    handle_reg = set()
    # Main stem from pod cradle (17.5, 15.5) to fork split (21.5, 17.5),
    # branching into far prong -> (29.2, 20.0) and near prong -> (27.5, 26.5)
    segments = [
        (17.2, 15.2, 21.5, 17.3, 1.85),  # central handle neck behind pod
        (21.5, 17.0, 29.3, 19.8, 1.65),  # far fork prong resting at y=20..21
        (21.3, 17.6, 27.6, 26.4, 1.72),  # near fork prong resting at y=26..27
    ]
    for y in range(12, 30):
        for x in range(15, 31):
            for (ax, ay, bx, by, rad) in segments:
                d, _ = dist_point_to_segment(x, y, ax, ay, bx, by)
                if d <= rad:
                    handle_reg.add((x, y))
                    break

    def shade_handle(x, y):
        # Determine local upper vs lower side of whichever branch is closest
        best_dy = 0.0
        best_d = 99.0
        for (ax, ay, bx, by, _) in segments:
            d, t = dist_point_to_segment(x, y, ax, ay, bx, by)
            if d < best_d:
                best_d = d
                cy = ay + t * (by - ay)
                best_dy = y - cy
        # Top plane of handle branches lit from top-left
        if best_dy < -0.15:
            return wd[6] if x < 25 else wd[5]
        if best_dy < 0.45:
            return wd[4]
        return wd[3] if x < 24 else wd[2]

    c.paint_region(handle_reg, wd[0], shade_handle)

    # 3. Fat crowned poppy pod tipping forward-left between the two wheels
    # Pod axis from rear (18.8, 12.6) tipping forward-down to neck (6.8, 16.4)
    ax0, ay0 = 19.2, 12.5
    ax1, ay1 = 6.4, 16.5
    adx, ady = ax1 - ax0, ay1 - ay0
    alen = math.hypot(adx, ady)
    ux, uy = adx / alen, ady / alen  # forward unit vector (down-left)
    px_u, py_u = -uy, ux  # perpendicular upward-left normal: (-0.298, -0.954) -> flip so up is negative y
    if py_u > 0:
        px_u, py_u = -px_u, -py_u

    pod_reg = set()
    for y in range(6, 24):
        for x in range(5, 22):
            vx, vy = x - ax0, y - ay0
            s = (vx * ux + vy * uy) / alen  # 0 at rear, 1 at constricted neck
            v = vx * px_u + vy * py_u  # signed perpendicular distance (<0 bottom, >0 top)
            if -0.10 <= s <= 1.04:
                sc = max(0.0, min(1.0, s))
                # Fat bulbous poppy capsule profile tapering into neck at s=0.92..1.0
                if sc < 0.86:
                    bulb = math.sin(math.pi * (0.08 + 0.84 * (sc / 0.86)))
                    rad = 2.6 + 4.35 * (bulb ** 0.65)
                else:
                    nt = (sc - 0.86) / 0.14
                    rad = 3.7 - 0.5 * math.sin(math.pi * nt)
                if abs(v) <= rad:
                    pod_reg.add((x, y))

    def shade_pod(x, y):
        vx, vy = x - ax0, y - ay0
        s = max(0.0, min(1.0, (vx * ux + vy * uy) / alen))
        v = vx * px_u + vy * py_u
        bulb = math.sin(math.pi * (0.1 + 0.8 * min(1.0, s / 0.88)))
        rad = max(2.8, 2.6 + 4.35 * (bulb ** 0.65))
        nv = v / rad  # +1 at top edge, -1 at bottom belly

        # Longitudinal poppy ribs curving from rear stem to neck
        rib_wave = math.sin(nv * 7.8)
        is_groove = abs(nv) < 0.78 and rib_wave < -0.72 and 0.12 < s < 0.86
        is_crest = abs(nv) < 0.82 and rib_wave > 0.65 and 0.15 < s < 0.84

        # Neck shadow right behind overhanging crown
        if s > 0.87:
            return mid[4] if nv > 0.25 else (mid[3] if nv > -0.3 else mid[2])

        # Clear 3/4 top plane of pod (nv > 0.22) + shaded lower belly
        light = nv * 1.15 + (0.25 - s * 0.3)
        if light > 0.72:
            idx = 7 if is_crest else 6
        elif light > 0.30:
            idx = 6 if is_crest else 5
        elif light > -0.12:
            idx = 4
        elif light > -0.52:
            idx = 3
        else:
            idx = 2 if light > -0.82 else 1

        if is_groove:
            idx = max(1, idx - 1)
        return mid[idx]

    c.paint_region(pod_reg, mid[0], shade_pod)

    # Dark poppy-seed shaker pores tucked along the neck right behind the crown
    for (hx, hy) in [(7, 13), (7, 15), (7, 18), (8, 20)]:
        c.put(hx, hy, mid[0])
        if (hx + 1, hy) in pod_reg:
            c.put(hx + 1, hy, mid[5] if hy <= 16 else mid[3])

    # 4. Flared scalloped starry poppy crown at the tipped front-left end (x=2..7, y=11..22)
    crown_cx, crown_cy = 4.4, 16.8
    crown_reg = set()
    for y in range(11, 23):
        for x in range(2, 8):
            dx = (x - crown_cx) / 2.35
            dy = (y - crown_cy) / 5.15
            ang = math.atan2(dy, dx)
            # Scalloped star lobes around the crown rim
            scallop = 1.0 + 0.12 * math.cos(ang * 6.0)
            if dx * dx + dy * dy <= scallop * scallop:
                crown_reg.add((x, y))

    def shade_crown(x, y):
        dy = y - crown_cy
        dx = x - crown_cx
        # Radiating dark stigma rays on the tilted crown face
        if abs(dx) <= 0.7 and int(round(dy)) in (-2, 0, 2):
            return strw[1]
        if dy < -1.5:
            return strw[5]
        if dy < 1.2:
            return strw[4] if dx <= 0.3 else strw[3]
        return strw[3] if dy < 3.0 else strw[2]

    c.paint_region(crown_reg, strw[0], shade_crown)
    # Crisp central crown button & top star highlight
    c.put(4, 17, strw[1])
    c.put(4, 13, strw[5])
    c.put(3, 15, strw[5])

    # 5. Near wooden disc wheel in foreground + protruding wooden axle hub
    draw_disc_wheel(c, cx=14.4, cy=22.8, rx=4.6, ry=4.8, rim_dx=0.7, rim_dy=-1.3, shade_offset=0)
    hub = {(13, 22), (14, 22), (15, 22), (13, 23), (14, 23), (15, 23), (14, 24)}
    for (hx, hy) in hub:
        c.put(hx, hy, ced[0])
    c.put(13, 22, ced[6])
    c.put(14, 22, ced[5])
    c.put(14, 23, ced[4])
    c.put(13, 23, ced[4])

    return c.img


# ---------------------------------------------------------------------------
# Sprite 3: fa-fairy-leaf-bunk (48x48)
# ---------------------------------------------------------------------------
def draw_twig_post(c, cx_base, y_top, y_bot, sway_sign, stub_side, stub_y, shade_bias=0):
    wd = PAL["wood"]
    ced = PAL["cedar"]

    post_reg = set()
    for y in range(y_top + 2, y_bot + 1):
        t = (y - y_top) / max(1.0, (y_bot - y_top))
        cx = cx_base + sway_sign * 0.45 * math.sin(math.pi * t)
        hw = 2.45 + 0.25 * (t ** 1.5)
        for x in range(int(cx - 4), int(cx + 5)):
            if abs(x - cx) <= hw:
                post_reg.add((x, y))

    # Small clipped twig branch stub on the post
    if stub_side != 0:
        for i in range(3):
            sx = int(round(cx_base + stub_side * (2.3 + i * 0.8)))
            sy = stub_y - (1 if i == 2 else 0)
            post_reg.add((sx, sy))
            post_reg.add((sx, sy + 1))

    def shade_bark(x, y):
        t = (y - y_top) / max(1.0, (y_bot - y_top))
        cx = cx_base + sway_sign * 0.45 * math.sin(math.pi * t)
        dx = x - cx
        grain = ((y // 4) + int(round(x))) % 3
        if dx < -0.7:
            idx = 5 if grain != 0 else 6
        elif dx < 0.35:
            idx = 4 if grain != 1 else 3
        elif dx < 1.3:
            idx = 3 if grain == 2 else 2
        else:
            idx = 1
        idx = max(1, min(6, idx + shade_bias))
        return wd[idx]

    c.paint_region(post_reg, wd[0], shade_bark)

    # 3/4 oval cut-wood top face of the stout twig post
    top_reg = ellipse_region(cx_base, y_top + 1.5, 2.6, 1.7)
    c.paint_region(
        top_reg,
        wd[0],
        lambda x, y: ced[6] if (x <= cx_base and y <= y_top + 1) else ced[5],
    )
    c.put(int(round(cx_base)), y_top + 2, wd[4])


def draw_cross_twig(c, x0, y0, x1, y1):
    wd = PAL["wood"]
    reg = set()
    for y in range(min(y0, y1) - 3, max(y0, y1) + 4):
        for x in range(min(x0, x1) - 3, max(x0, x1) + 4):
            d, _ = dist_point_to_segment(x, y, x0, y0, x1, y1)
            if d <= 1.65:
                reg.add((x, y))

    def shade(x, y):
        _, t = dist_point_to_segment(x, y, x0, y0, x1, y1)
        cy = y0 + t * (y1 - y0)
        return wd[5] if y <= cy else wd[3]

    c.paint_region(reg, wd[0], shade)


def draw_leaf_bunk_and_pillow(c, y_off, is_lower):
    fol = PAL["foliage"]
    lwn = PAL["lawn"]
    wht = PAL["white"]

    # Geometry curves across x = 6..41
    def back_rim_y(x):
        if x < 10:
            # High curled leaf tip hood on left
            return y_off + 2 + int(round(((x - 8.2) ** 2) * 0.22))
        u = (x - 10) / 30.0
        return y_off + 3 + int(round(3.2 * math.sin(math.pi * min(1.0, u)) + 1.5 * u))

    def front_rim_y(x):
        if x < 9:
            return y_off + 10 + (9 - x) // 2
        u = (x - 9) / 30.0
        return y_off + 10 + int(round(3.6 * math.sin(math.pi * min(1.0, u)) - 1.2 * (u ** 1.4)))

    def hull_bot_y(x):
        if x < 8:
            return y_off + 11
        if x > 39:
            return y_off + 9
        u = (x - 8) / 31.0
        return y_off + 11 + int(round(8.2 * (math.sin(math.pi * u) ** 0.78) - 2.0 * (u ** 1.6)))

    # 1. Full boat-shaped leaf silhouette (concave interior + curved boat front hull + petiole stem)
    leaf_reg = set()
    for x in range(6, 42):
        if x == 6:
            yt, yb = y_off + 4, y_off + 10
        elif x == 7:
            yt, yb = y_off + 3, y_off + 12
        elif x >= 40:
            yt, yb = y_off + 7, y_off + 9
        else:
            yt = back_rim_y(x)
            yb = max(front_rim_y(x) + 1, hull_bot_y(x))
        for y in range(yt, yb + 1):
            leaf_reg.add((x, y))

    def shade_leaf_interior_and_hull(x, y):
        fy = front_rim_y(x)
        by = back_rim_y(x)
        bot = hull_bot_y(x)

        # Rolled front rim separating concave top plane from front boat hull
        if y == fy and 8 <= x <= 38:
            if x < 20:
                return fol[6]
            if x < 32:
                return fol[5]
            return fol[4]

        # Concave 3/4 top sleeping plane inside the boat leaf
        if y < fy:
            # Curled tip hood on far left (x <= 10)
            if x <= 10 and y <= by + 3:
                return fol[5] if x <= 9 else fol[4]
            mid_y = (by + fy) // 2 + 1
            # Central midrib vein running lengthwise inside the boat leaf
            if y == mid_y and 16 <= x <= 37:
                return fol[5] if (not is_lower or x < 24) else fol[4]
            # Chevron lateral veins inside the concave leaf blade
            dy_m = y - mid_y
            if 17 <= x <= 35 and dy_m != 0 and (x - abs(dy_m) * 2) % 6 == 0:
                return lwn[4] if not is_lower else fol[4]
            # Concave inner trough shading (ambient occlusion on lower bunk)
            if y <= by + 1:
                return fol[2] if is_lower else fol[3]
            if is_lower and x > 18:
                return fol[3] if y < mid_y else lwn[2]
            return lwn[3] if y < mid_y else fol[4]

        # Curved 3D boat-hull outer front face (y > fy)
        hull_h = max(1, bot - fy)
        ht = (y - fy) / hull_h  # 0 just under rolled rim, 1 at bottom keel
        # Outer diagonal leaf veins on boat hull
        has_outer_vein = (12 <= x <= 35) and ((x + y) % 7 == 0) and (0.15 < ht < 0.8)
        light = (1.0 - ht) * 1.1 - ((x - 8) / 32.0) * 0.45
        if light > 0.68:
            col = fol[5] if has_outer_vein else fol[4]
        elif light > 0.30:
            col = fol[4] if has_outer_vein else lwn[2]
        elif light > -0.05:
            col = fol[2]
        else:
            col = fol[1]
        return col

    c.paint_region(leaf_reg, fol[0], shade_leaf_interior_and_hull)

    # 2. Fluffy white cotton pillow tucked snugly into the curled left tip
    pillow_reg = set()
    lobes = [
        (11.0, y_off + 7.2, 2.9, 2.6),
        (13.6, y_off + 7.8, 3.6, 3.1),
        (16.2, y_off + 8.6, 2.6, 2.4),
    ]
    for y in range(y_off + 4, y_off + 13):
        for x in range(8, 20):
            for (lx, ly, rx, ry) in lobes:
                if ((x - lx) / rx) ** 2 + ((y - ly) / ry) ** 2 <= 1.0:
                    pillow_reg.add((x, y))
                    break

    def shade_pillow(x, y):
        # Soft cotton puff tuft dimple
        if (x, y) in [(13, y_off + 8), (14, y_off + 9)]:
            return wht[2]
        light = -(x - 12.5) * 0.22 - (y - (y_off + 7.2)) * 0.35
        if light > 0.55:
            return wht[6]
        if light > 0.12:
            return wht[5]
        if light > -0.35:
            return wht[4]
        if light > -0.80:
            return wht[3]
        return wht[2]

    c.paint_region(pillow_reg, wht[0], shade_pillow)

    # 3. Re-draw curled left leaf hood overhang & front rolled leaf rim OVER the lower/left edge
    # of the cotton pillow so the pillow sits genuinely tucked INSIDE the curled boat tip!
    curl_overhang = set()
    for x in range(6, 11):
        top_y = y_off + (4 if x == 6 else (3 if x <= 8 else 3))
        bot_y = y_off + (10 if x == 6 else (11 if x == 7 else (9 if x == 8 else (6 if x == 9 else 5))))
        for y in range(top_y, bot_y + 1):
            curl_overhang.add((x, y))
    for (x, y) in curl_overhang:
        is_inner_lip = (x + 1, y) not in curl_overhang or (x, y + 1) not in curl_overhang
        is_outer = (x - 1, y) not in leaf_reg or (x, y - 1) not in leaf_reg
        if is_outer or (is_inner_lip and (x + 1, y) in pillow_reg):
            c.put(x, y, fol[0])
        else:
            c.put(x, y, fol[6] if y <= y_off + 5 else fol[5])

    # Front leaf rim and hull overlapping the bottom of the tucked pillow
    for x in range(8, 20):
        fy = front_rim_y(x)
        # Crisp dark leaf-rim outline right where green leaf lip crosses over white pillow
        if (x, fy - 1) in pillow_reg:
            c.put(x, fy - 1, fol[0])
        c.put(x, fy, fol[6] if x < 17 else fol[5])
        for y in range(fy + 1, hull_bot_y(x) + 1):
            if (x, y) in leaf_reg:
                if y == hull_bot_y(x):
                    c.put(x, y, fol[0])
                elif y == fy + 1:
                    c.put(x, y, fol[4])
                elif y < hull_bot_y(x) - 1:
                    c.put(x, y, lwn[2])
                else:
                    c.put(x, y, fol[1])


def draw_straw_lashing(c, cx, cy):
    strw = PAL["straw"]
    # Two diagonal twine wraps with crisp straw[0] border
    coords = [
        (cx - 2, cy - 1, strw[0]), (cx - 1, cy - 1, strw[0]), (cx, cy - 1, strw[0]), (cx + 1, cy - 1, strw[0]),
        (cx - 2, cy, strw[0]), (cx - 1, cy, strw[5]), (cx, cy, strw[4]), (cx + 1, cy, strw[3]), (cx + 2, cy, strw[0]),
        (cx - 2, cy + 1, strw[0]), (cx - 1, cy + 1, strw[4]), (cx, cy + 1, strw[5]), (cx + 1, cy + 1, strw[2]), (cx + 2, cy + 1, strw[0]),
        (cx - 1, cy + 2, strw[0]), (cx, cy + 2, strw[0]), (cx + 1, cy + 2, strw[0]),
    ]
    for (x, y, col) in coords:
        c.put(x, y, col)


def draw_fairy_leaf_bunk():
    c = Canvas(48, 48)
    pav = PAL["pavement"]

    # 0. Soft contact shadows under the 4 twig post bases and lower leaf boat hull
    shadow_outer = set()
    shadow_inner = set()
    for (cx, cy, rx, ry) in [
        (9.5, 36.2, 3.8, 1.6),   # back-left post foot shadow
        (37.5, 36.2, 3.8, 1.6),  # back-right post foot shadow
        (4.8, 44.5, 3.8, 1.8),   # front-left post foot shadow
        (42.5, 44.5, 4.0, 1.8),  # front-right post foot shadow
        (24.0, 42.2, 14.5, 2.3), # soft ground shadow under stacked leaf bunks
    ]:
        shadow_outer |= ellipse_region(cx, cy, rx, ry)
        shadow_inner |= ellipse_region(cx, cy, max(1.2, rx - 1.8), max(0.8, ry - 0.8))

    for (x, y) in shadow_outer:
        c.put(x, y, pav[1])
    for (x, y) in shadow_inner:
        c.put(x, y, pav[0])

    # 1. Back two stout twig posts (y = 1..36)
    draw_twig_post(c, cx_base=9.5, y_top=1, y_bot=36, sway_sign=1.0, stub_side=-1, stub_y=6, shade_bias=-1)
    draw_twig_post(c, cx_base=37.5, y_top=1, y_bot=36, sway_sign=-1.0, stub_side=1, stub_y=19, shade_bias=-1)

    # Side depth cross-twigs joining back posts forward-down to front posts
    draw_cross_twig(c, 9, 10, 5, 14)   # upper-left support twig
    draw_cross_twig(c, 9, 28, 5, 32)   # lower-left support twig
    draw_cross_twig(c, 38, 10, 42, 14) # upper-right support twig
    draw_cross_twig(c, 38, 28, 42, 32) # lower-right support twig

    # 2. Lower boat-shaped green leaf bunk + white cotton pillow in curled tip
    draw_leaf_bunk_and_pillow(c, y_off=21, is_lower=True)

    # 3. Upper boat-shaped green leaf bunk + white cotton pillow in curled tip
    draw_leaf_bunk_and_pillow(c, y_off=3, is_lower=False)

    # 4. Front two stout twig posts (y = 9..44) + straw twine lashings
    draw_twig_post(c, cx_base=4.5, y_top=9, y_bot=44, sway_sign=-1.0, stub_side=-1, stub_y=24, shade_bias=0)
    draw_twig_post(c, cx_base=42.5, y_top=9, y_bot=44, sway_sign=1.0, stub_side=1, stub_y=36, shade_bias=0)

    draw_straw_lashing(c, 5, 14)
    draw_straw_lashing(c, 5, 32)
    draw_straw_lashing(c, 42, 13)
    draw_straw_lashing(c, 42, 31)

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-rosebud-pawn-stool", (32, 32), draw_rosebud_pawn_stool()),
        ("fa-poppy-seed-shaker-cart", (32, 32), draw_poppy_seed_shaker_cart()),
        ("fa-fairy-leaf-bunk", (48, 48), draw_fairy_leaf_bunk()),
    ]

    for sprite_id, (w, h), img in sprites:
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()