import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

RAW_PALETTE = {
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in RAW_PALETTE.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


class PixelCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def set_px(self, x, y, color):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            self.px[ix, iy] = color

    def get_px(self, x, y):
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            return self.px[ix, iy]
        return (0, 0, 0, 0)

    def rect(self, x0, y0, x1, y1, color):
        self.draw.rectangle([int(x0), int(y0), int(x1), int(y1)], fill=color)

    def line(self, x0, y0, x1, y1, color, width=1):
        self.draw.line([int(x0), int(y0), int(x1), int(y1)], fill=color, width=width)


def point_in_quad(px, py, pts):
    inside = False
    n = len(pts)
    j = n - 1
    for i in range(n):
        xi, yi = pts[i]
        xj, yj = pts[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def bezier2(p0, p1, p2, t):
    u = 1.0 - t
    return (
        u * u * p0[0] + 2.0 * u * t * p1[0] + t * t * p2[0],
        u * u * p0[1] + 2.0 * u * t * p1[1] + t * t * p2[1],
    )


def has_outside_neighbor(mask_set, x, y, w, h):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nx, ny = x + dx, y + dy
        if nx < 0 or nx >= w or ny < 0 or ny >= h or (nx, ny) not in mask_set:
            return True
    return False


def draw_rosewater_sprinkler():
    c = PixelCanvas(32, 32)
    pink = PAL["pink"]
    gold = PAL["yellow"]
    glass = PAL["glass"]
    white = PAL["white"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Contact shadow under tripod feet and vessel
    for y in range(25, 31):
        for x in range(4, 28):
            dx = (x - 15.5) / 10.8
            dy = (y - 28.0) / 2.5
            d = dx * dx + dy * dy
            if d <= 1.0:
                c.set_px(x, y, ink[0] if d <= 0.48 else pave[0])

    # 2. Left and Right Gold Feet (back-side pair of tripod)
    left_foot = {
        (9, 23): gold[0], (10, 23): gold[3],
        (8, 24): gold[0], (9, 24): gold[4], (10, 24): gold[2],
        (7, 25): gold[0], (8, 25): gold[5], (9, 25): gold[3], (10, 25): gold[1],
        (6, 26): gold[0], (7, 26): gold[5], (8, 26): gold[3], (9, 26): gold[0],
        (5, 27): gold[0], (6, 27): gold[4], (7, 27): gold[3], (8, 27): gold[2], (9, 27): gold[0],
        (5, 28): gold[0], (6, 28): gold[0], (7, 28): gold[0], (8, 28): gold[0],
    }
    for (fx, fy), col in left_foot.items():
        c.set_px(fx, fy, col)

    right_foot = {
        (21, 23): gold[2], (22, 23): gold[0],
        (21, 24): gold[2], (22, 24): gold[3], (23, 24): gold[0],
        (21, 25): gold[1], (22, 25): gold[3], (23, 25): gold[4], (24, 25): gold[0],
        (22, 26): gold[0], (23, 26): gold[2], (24, 26): gold[3], (25, 26): gold[0],
        (22, 27): gold[0], (23, 27): gold[2], (24, 27): gold[3], (25, 27): gold[2], (26, 27): gold[0],
        (23, 28): gold[0], (24, 28): gold[0], (25, 28): gold[0], (26, 28): gold[0],
    }
    for (fx, fy), col in right_foot.items():
        c.set_px(fx, fy, col)

    # 3. Unified pink-glazed vessel silhouette (squat body + neck + left/right thick spouts)
    vessel_mask = {}

    # Squat belly
    for y in range(11, 26):
        for x in range(5, 27):
            dx = (x - 15.5) / 9.6
            dy = (y - 18.4) / 7.0
            if dx * dx + dy * dy <= 1.0:
                vessel_mask[(x, y)] = ("body", dx, dy)

    # Left and right thick pouring spouts spreading from shoulders
    for side in (-1, 1):
        p0 = (15.5 + side * 6.0, 17.0)
        p1 = (15.5 + side * 10.2, 15.8)
        p2 = (15.5 + side * 13.0, 11.8)
        samples = []
        for i in range(81):
            t = i / 80.0
            bx, by = bezier2(p0, p1, p2, t)
            rad = 2.6 - 0.45 * math.sin(math.pi * t) + 0.25 * (t ** 2)
            samples.append((bx, by, rad, t))
        for y in range(8, 21):
            for x in range(1, 31):
                best_d = 99.0
                best_ny = 0.0
                best_t = 0.0
                for bx, by, rad, t in samples:
                    dist = math.hypot(x - bx, y - by) / rad
                    if dist < best_d:
                        best_d = dist
                        best_ny = (y - by) / rad
                        best_t = t
                if best_d <= 1.0:
                    tag = "spout_l" if side < 0 else "spout_r"
                    if (x, y) not in vessel_mask or best_t > 0.32:
                        vessel_mask[(x, y)] = (tag, best_ny, best_t)

    # Wide neck column and flared lip base
    for y in range(3, 13):
        if y >= 9:
            hw = 5.2 + (y - 9) * 0.35
        else:
            hw = 5.2 + (9 - y) * 0.45
        for x in range(8, 24):
            if y >= 6 and abs(x - 15.5) <= hw:
                if (x, y) not in vessel_mask or y <= 11:
                    vessel_mask[(x, y)] = ("neck", (x - 15.5) / hw, (y - 9.0) / 4.0)
            # Top rim ellipse
            rx, ry = 6.9, 3.3
            edx = (x - 15.5) / rx
            edy = (y - 6.2) / ry
            if edx * edx + edy * edy <= 1.0:
                vessel_mask[(x, y)] = ("rim", edx, edy)

    mask_coords = set(vessel_mask.keys())
    for (x, y), info in vessel_mask.items():
        if has_outside_neighbor(mask_coords, x, y, 32, 32):
            c.set_px(x, y, pink[0])
            continue
        kind, a, b = info
        if kind == "body":
            nx, ny = a, b
            nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))
            lit = -0.52 * nx - 0.58 * ny + 0.62 * nz
            if y == 12 and abs(x - 15.5) <= 5.4:
                col = pink[2] if x >= 15 else pink[3]
            elif lit > 0.68:
                col = pink[5]
            elif lit > 0.42:
                col = pink[4]
            elif lit > 0.12:
                col = pink[3]
            elif lit > -0.18:
                col = pink[2]
            else:
                col = pink[2] if ny > 0.78 else pink[1]
            c.set_px(x, y, col)
        elif kind == "spout_l":
            ny_val = a
            if ny_val < -0.35:
                col = pink[5]
            elif ny_val < 0.15:
                col = pink[4]
            elif ny_val < 0.55:
                col = pink[3]
            else:
                col = pink[2]
            c.set_px(x, y, col)
        elif kind == "spout_r":
            ny_val = a
            if ny_val < -0.38:
                col = pink[4]
            elif ny_val < 0.12:
                col = pink[3]
            elif ny_val < 0.52:
                col = pink[2]
            else:
                col = pink[1]
            c.set_px(x, y, col)
        elif kind == "neck":
            nx = a
            if nx < -0.45:
                col = pink[5]
            elif nx < 0.05:
                col = pink[4]
            elif nx < 0.48:
                col = pink[3]
            else:
                col = pink[2]
            c.set_px(x, y, col)
        elif kind == "rim":
            edx, edy = a, b
            if edx + edy < -0.2:
                col = pink[5]
            elif edx < 0.35:
                col = pink[4]
            else:
                col = pink[3]
            c.set_px(x, y, col)

    # 4. Wide Open Neck Interior & Rosewater Surface
    for y in range(4, 9):
        for x in range(10, 22):
            edx = (x - 15.5) / 5.0
            edy = (y - 6.1) / 2.0
            if edx * edx + edy * edy <= 1.0:
                if y <= 5:
                    c.set_px(x, y, pink[1] if x < 17 else pink[2])
                elif y == 6:
                    if 13 <= x <= 16:
                        c.set_px(x, y, glass[6])
                    elif 12 <= x <= 18:
                        c.set_px(x, y, glass[5])
                    else:
                        c.set_px(x, y, glass[3])
                else:
                    c.set_px(x, y, glass[4] if 13 <= x <= 18 else glass[3])

    # Crisp inner front lip under the water opening
    for x in range(11, 21):
        if c.get_px(x, 8) != pink[0]:
            c.set_px(x, 8, pink[5] if x <= 15 else (pink[4] if x <= 18 else pink[3]))

    # 5. Open Pouring Mouths on Left and Right Spouts
    # Left spout bore
    c.set_px(2, 10, pink[5])
    c.set_px(3, 10, pink[5])
    c.set_px(1, 11, pink[0])
    c.set_px(2, 11, pink[0])
    c.set_px(3, 11, glass[3])
    c.set_px(4, 11, pink[4])
    c.set_px(1, 12, pink[0])
    c.set_px(2, 12, glass[4])
    c.set_px(3, 12, pink[0])
    c.set_px(4, 12, pink[4])
    c.set_px(2, 13, pink[4])
    c.set_px(3, 13, pink[3])

    # Right spout bore
    c.set_px(28, 10, pink[4])
    c.set_px(29, 10, pink[4])
    c.set_px(27, 11, pink[3])
    c.set_px(28, 11, glass[3])
    c.set_px(29, 11, pink[0])
    c.set_px(30, 11, pink[0])
    c.set_px(27, 12, pink[3])
    c.set_px(28, 12, pink[0])
    c.set_px(29, 12, glass[4])
    c.set_px(30, 12, pink[0])
    c.set_px(28, 13, pink[2])
    c.set_px(29, 13, pink[3])

    # 6. Third (Front-Center) Thick Pouring Spout projecting from front shoulder
    # Soft cast shadow below front spout onto lower belly
    for x in range(14, 18):
        c.set_px(x, 22, pink[1])

    # Top barrel bridge from shoulder (y=15..17)
    for y in range(15, 18):
        c.set_px(13, y, pink[2])
        c.set_px(14, y, pink[5])
        c.set_px(15, y, pink[5] if y == 15 else pink[4])
        c.set_px(16, y, pink[4])
        c.set_px(17, y, pink[3])
        c.set_px(18, y, pink[1])

    # Foreshortened thick circular mouth of front-center spout (x=12..19, y=17..21)
    for y in range(17, 22):
        for x in range(12, 20):
            dx = (x - 15.5) / 3.2
            dy = (y - 19.2) / 2.4
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d >= 0.66:
                    if y >= 19 or x in (12, 19):
                        c.set_px(x, y, pink[0])
                    else:
                        c.set_px(x, y, pink[5] if x <= 15 else pink[3])
                else:
                    c.set_px(x, y, pink[5] if x <= 15 else pink[4])

    # Bore inside front-center spout
    c.set_px(15, 19, pink[0])
    c.set_px(16, 19, pink[0])
    c.set_px(15, 20, glass[4])
    c.set_px(16, 20, glass[3])

    # 7. Glaze specular highlight on upper-left shoulder
    c.set_px(10, 15, white[6])
    c.set_px(11, 15, white[6])
    c.set_px(10, 16, pink[5])

    # 8. Third (Front-Center) Gold Foot
    front_foot = {
        (14, 24): gold[0], (15, 24): gold[4], (16, 24): gold[3], (17, 24): gold[0],
        (14, 25): gold[0], (15, 25): gold[5], (16, 25): gold[3], (17, 25): gold[0],
        (14, 26): gold[0], (15, 26): gold[5], (16, 26): gold[4], (17, 26): gold[0],
        (13, 27): gold[0], (14, 27): gold[4], (15, 27): gold[5], (16, 27): gold[3], (17, 27): gold[2], (18, 27): gold[0],
        (13, 28): gold[0], (14, 28): gold[3], (15, 28): gold[4], (16, 28): gold[2], (17, 28): gold[1], (18, 28): gold[0],
        (14, 29): gold[0], (15, 29): gold[0], (16, 29): gold[0], (17, 29): gold[0],
    }
    for (fx, fy), col in front_foot.items():
        c.set_px(fx, fy, col)

    return c.img


def draw_cherry_pie_stool():
    c = PixelCanvas(32, 32)
    steel = PAL["steel"]
    cwhite = PAL["coolwhite"]
    dwood = PAL["darkwood"]
    cha = PAL["cha"]
    red = PAL["red"]
    maple = PAL["maple"]
    pink = PAL["pink"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Ground contact shadow under three legs
    for y in range(26, 31):
        for x in range(3, 29):
            dx = (x - 15.5) / 11.8
            dy = (y - 28.3) / 2.3
            d = dx * dx + dy * dy
            if d <= 1.0:
                c.set_px(x, y, pave[0])
    for cx_s, cy_s in ((5.5, 28.0), (16.0, 29.2), (25.5, 28.0)):
        for y in range(26, 31):
            for x in range(3, 29):
                if (x - cx_s) ** 2 / 5.5 + (y - cy_s) ** 2 / 1.5 <= 1.0:
                    c.set_px(x, y, ink[0])

    # 2. Three Dark Curved Legs (cabriole S-curves)
    leg_specs = [
        ((8.8, 18.0), (3.5, 23.2), (6.2, 28.0), (4.6, 27.8)),
        ((22.2, 18.0), (27.5, 23.2), (24.8, 28.0), (26.4, 27.8)),
        ((15.5, 19.2), (13.0, 24.5), (16.6, 29.0), (17.6, 28.4)),
    ]
    for p0, p1, p2, toe in leg_specs:
        leg_pts = {}
        samples = []
        for i in range(61):
            t = i / 60.0
            bx, by = bezier2(p0, p1, p2, t)
            rad = 1.75 - 0.2 * math.sin(math.pi * t)
            samples.append((bx, by, rad))
        samples.append((toe[0], toe[1], 1.35))
        for y in range(17, 31):
            for x in range(2, 30):
                best_d = 99.0
                best_dx = 0.0
                for bx, by, rad in samples:
                    dist = math.hypot(x - bx, y - by) / rad
                    if dist < best_d:
                        best_d = dist
                        best_dx = (x - bx) / rad
                if best_d <= 1.0:
                    leg_pts[(x, y)] = best_dx
        coords = set(leg_pts.keys())
        for (x, y), dx_n in leg_pts.items():
            if has_outside_neighbor(coords, x, y, 32, 32):
                c.set_px(x, y, dwood[0])
            else:
                if dx_n < -0.25:
                    c.set_px(x, y, dwood[5] if y < 25 else dwood[4])
                elif dx_n < 0.25:
                    c.set_px(x, y, dwood[3])
                else:
                    c.set_px(x, y, dwood[2] if y < 25 else dwood[1])

    # 3. Low Scalloped Silver Table
    def scallop_eval(x, y, cy):
        dx = (x - 15.5) / 13.5
        dy = (y - cy) / 6.3
        dist = math.hypot(dx, dy)
        theta = math.atan2(dy, dx)
        wave = math.cos(12.0 * theta)
        limit = 1.0 + 0.075 * wave
        return dist <= limit, dist, theta, wave

    table_all = set()
    table_top = {}
    for y in range(6, 24):
        for x in range(1, 31):
            in0, d0, th0, w0 = scallop_eval(x, y, 13.8)
            in1, _, th1, w1 = scallop_eval(x, y, 14.8)
            in2, _, th2, w2 = scallop_eval(x, y, 15.8)
            if in0 or in1 or in2:
                table_all.add((x, y))
            if in0:
                table_top[(x, y)] = (d0, th0, w0)

    for (x, y) in table_all:
        if has_outside_neighbor(table_all, x, y, 32, 32):
            c.set_px(x, y, steel[0])
        elif (x, y) in table_top:
            d0, th0, w0 = table_top[(x, y)]
            # Metallic sheen across silver surface
            sheen = (x - 15.5) * 0.65 + (y - 13.8) * 1.1
            if -6.5 <= sheen <= -3.2:
                col = cwhite[5]
            elif -9.5 <= sheen < -6.5 or -3.2 < sheen <= 0.8:
                col = steel[6]
            elif sheen <= 5.5:
                col = steel[5]
            else:
                col = steel[4]
            # Pie base ambient shadow on platter (including open slice floor)
            pdx = (x - 15.5) / 10.9
            pdy = (y - 13.3) / 5.1
            if pdx * pdx + pdy * pdy <= 1.0:
                col = steel[3] if x > 14 else steel[2]
            c.set_px(x, y, col)
        else:
            # Scalloped vertical drop rim (3D lobe highlights & cleft shadows)
            _, _, th_r, w_r = scallop_eval(x, y, 15.2)
            if x < 16:
                col = steel[6] if w_r > 0.25 else (steel[4] if w_r > -0.25 else steel[2])
            else:
                col = steel[4] if w_r > 0.25 else (steel[3] if w_r > -0.25 else steel[1])
            c.set_px(x, y, col)

    # 4. Deep Cherry Pie with One Wedge Lifted Out (front-center cut)
    cx_p = 15.5
    cy_top = 7.6
    cy_bot = 12.8
    rx_p = 10.2
    ry_p = 4.7
    a1 = math.radians(50.0)   # right cut angle
    a2 = math.radians(120.0)  # left cut angle

    # 4a. Outer golden-brown deep pie crust cylinder wall (outside missing sector)
    crust_side = {}
    for y in range(7, 19):
        for x in range(4, 28):
            nx = (x - cx_p) / rx_p
            if abs(nx) <= 1.0:
                ang = math.acos(max(-1.0, min(1.0, nx)))  # front arc angle in [0, pi]
                if not (a1 < ang < a2):
                    y_rim_top = cy_top + ry_p * math.sin(ang)
                    y_rim_bot = cy_bot + ry_p * math.sin(ang)
                    if y_rim_top - 0.5 <= y <= y_rim_bot + 0.3:
                        crust_side[(x, y)] = (nx, y - y_rim_bot)

    for (x, y), (nx, dbot) in crust_side.items():
        if dbot > -0.8 or abs(nx) > 0.92:
            c.set_px(x, y, cha[1])
        else:
            flute = (x % 2 == 0)
            if nx < -0.2:
                c.set_px(x, y, cha[6] if flute else cha[5])
            elif nx < 0.4:
                c.set_px(x, y, cha[5] if flute else cha[4])
            else:
                c.set_px(x, y, cha[4] if flute else cha[3])

    # 4b. Exposed Red Triangular Cut (two deep inner walls meeting at center apex)
    p_top_c = (cx_p, cy_top)
    p_bot_c = (cx_p, cy_bot)
    p_top_l = (cx_p + rx_p * math.cos(a2), cy_top + ry_p * math.sin(a2))
    p_bot_l = (cx_p + rx_p * math.cos(a2), cy_bot + ry_p * math.sin(a2))
    p_top_r = (cx_p + rx_p * math.cos(a1), cy_top + ry_p * math.sin(a1))
    p_bot_r = (cx_p + rx_p * math.cos(a1), cy_bot + ry_p * math.sin(a1))

    quad_left = [p_top_l, p_top_c, p_bot_c, p_bot_l]
    quad_right = [p_top_c, p_top_r, p_bot_r, p_bot_c]

    # Paint silver slice floor cleanly inside triangular base
    tri_floor = [p_bot_l, p_bot_c, p_bot_r]
    for y in range(12, 19):
        for x in range(10, 23):
            if point_in_quad(x + 0.2, y + 0.2, tri_floor):
                c.set_px(x, y, steel[2] if x <= 14 else (steel[5] if x >= 17 else steel[4]))

    # Left inner cherry wall (shaded crimson/wine)
    for y in range(7, 19):
        for x in range(9, 17):
            if point_in_quad(x + 0.1, y + 0.1, quad_left):
                y_base = p_bot_c[1] + (p_bot_l[1] - p_bot_c[1]) * ((15.5 - x) / max(0.1, 15.5 - p_bot_l[0]))
                if y >= y_base - 0.7:
                    c.set_px(x, y, cha[4])
                elif x <= int(p_top_l[0]) + 1:
                    c.set_px(x, y, cha[5])
                else:
                    berry = ((x * 3 + y * 5) % 4)
                    if berry == 0:
                        c.set_px(x, y, red[3])
                    elif berry in (1, 2):
                        c.set_px(x, y, red[2])
                    else:
                        c.set_px(x, y, maple[1])

    # Right inner cherry wall (lit bright ruby red, facing top-left light)
    for y in range(7, 19):
        for x in range(15, 24):
            if point_in_quad(x + 0.1, y + 0.1, quad_right):
                y_base = p_bot_c[1] + (p_bot_r[1] - p_bot_c[1]) * ((x - 15.5) / max(0.1, p_bot_r[0] - 15.5))
                if x == 15:
                    c.set_px(x, y, maple[0] if y < 13 else cha[2])
                elif y >= y_base - 0.7:
                    c.set_px(x, y, cha[5])
                elif x >= int(p_top_r[0]):
                    c.set_px(x, y, cha[5])
                else:
                    berry = ((x * 5 + y * 3) % 5)
                    if berry == 0:
                        c.set_px(x, y, red[5] if y <= 12 else red[4])
                    elif berry in (1, 2):
                        c.set_px(x, y, red[4])
                    elif berry == 3:
                        c.set_px(x, y, red[3])
                    else:
                        c.set_px(x, y, red[2])

    # Extra glossy cherry highlights inside the red triangular cut
    c.set_px(17, 11, pink[5])
    c.set_px(19, 12, red[5])
    c.set_px(13, 12, red[3])

    # 4c. Pie Top Plane (crimped golden rim + foreshortened lattice + ruby cherry holes)
    top_pts = {}
    for y in range(2, 14):
        for x in range(4, 28):
            nx = (x - cx_p) / rx_p
            ny = (y - cy_top) / ry_p
            r2 = nx * nx + ny * ny
            if r2 <= 1.0:
                ang = math.atan2(ny, nx)
                if not (a1 < ang < a2):
                    top_pts[(x, y)] = (math.sqrt(r2), ang, nx, ny)

    top_coords = set(top_pts.keys())
    ux1, uy1 = math.cos(a1) * rx_p, math.sin(a1) * ry_p
    ux2, uy2 = math.cos(a2) * rx_p, math.sin(a2) * ry_p

    def seg_dist(px, py, vx, vy):
        l2 = vx * vx + vy * vy
        t = max(0.0, min(1.0, ((px - cx_p) * vx + (py - cy_top) * vy) / l2))
        qx = cx_p + t * vx
        qy = cy_top + t * vy
        return math.hypot(px - qx, py - qy)

    for (x, y), (r, ang, nx, ny) in top_pts.items():
        d_cut = min(seg_dist(x, y, ux1, uy1), seg_dist(x, y, ux2, uy2))
        if r >= 0.90 and y <= 8 and has_outside_neighbor(top_coords, x, y, 32, 32):
            c.set_px(x, y, cha[1])
        elif r >= 0.72:
            # Crimped outer crust ring
            crimp = math.cos(16.0 * ang)
            if nx + ny < 0.0:
                c.set_px(x, y, cha[7] if crimp > 0 else cha[6])
            else:
                c.set_px(x, y, cha[6] if crimp > 0 else cha[5])
        elif d_cut <= 1.05:
            # Clean golden crust edge along the lifted wedge slice lines
            c.set_px(x, y, cha[6] if x >= 15 else cha[5])
        else:
            # Foreshortened diagonal lattice crust strips over bubbling red cherries
            u1 = (x + 2 * y) % 4
            u2 = (x - 2 * y) % 4
            if u1 == 0 or u2 == 0:
                if u1 == 0 and u2 != 0 and ((x + y) % 2 == 1):
                    c.set_px(x, y, cha[5])
                else:
                    c.set_px(x, y, cha[7] if (nx + ny < 0.1) else cha[6])
            else:
                c.set_px(x, y, red[4] if (u1 == 1 and u2 == 1) else (red[3] if nx < 0.2 else maple[2]))

    return c.img


def draw_lute_duet_rack():
    c = PixelCanvas(32, 48)
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    dwood = PAL["darkwood"]
    fwood = PAL["floorwood"]
    cream = PAL["cream"]
    kinari = PAL["kinari"]
    gold = PAL["yellow"]
    maple = PAL["maple"]
    red = PAL["red"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Ground contact shadow under low cradle trestle feet
    for y in range(42, 47):
        for x in range(1, 31):
            dx = (x - 15.5) / 14.2
            dy = (y - 44.3) / 2.2
            d = dx * dx + dy * dy
            if d <= 1.0:
                c.set_px(x, y, ink[0] if (d <= 0.58 or x <= 6 or x >= 25) else pave[0])

    # 2. Back Wooden Cradle Bar & Velvet Back-Cushion (behind lutes)
    c.rect(3, 27, 28, 27, wood[0])
    c.rect(3, 28, 28, 28, wood[5])
    c.rect(3, 29, 28, 29, maple[0])
    for y in range(30, 35):
        for x in range(4, 28):
            c.set_px(x, y, red[3] if y == 30 else (maple[3] if y == 31 else maple[2]))

    # Back 3/4 trestle foot extensions
    for x0, x1 in ((2, 6), (25, 29)):
        c.rect(x0, 39, x1, 41, wood[0])
        c.rect(x0 + 1, 40, x1 - 1, 40, wood[4])

    # Helper for pear-shaped lute silhouette (y in 19..37)
    def pear_hw(y):
        t = max(0.0, min(1.0, (y - 19.0) / 18.0))
        return 1.55 + 4.35 * math.sin(math.pi * (t ** 1.24))

    # 3. Left Lute: Diverging Left Neck + Bent Pegbox + Pale Soundboard
    # 3a. Bent-back pegbox 1 (top-left, x=1..6, y=2..8)
    pegbox_l = [
        (4, 2, wood[0]), (5, 2, cream[5]),
        (3, 3, wood[0]), (4, 3, wood[5]), (5, 3, wood[0]),
        (2, 4, cream[5]), (3, 4, wood[5]), (4, 4, wood[3]), (5, 4, wood[0]),
        (2, 5, wood[0]), (3, 5, wood[4]), (4, 5, wood[2]), (5, 5, gold[4]),
        (1, 6, gold[4]), (2, 6, wood[4]), (3, 6, wood[2]), (4, 6, wood[0]),
        (2, 7, wood[0]), (3, 7, wood[0]),
    ]
    for px_x, px_y, col in pegbox_l:
        c.set_px(px_x, px_y, col)

    # 3b. Diverging Neck 1 (tilts up-left from (9.8, 19) to (4.8, 7))
    for y in range(7, 20):
        t = (y - 7.0) / 12.0
        ncx = 4.8 + t * 5.0
        ix = int(round(ncx))
        c.set_px(ix - 2, y, wood[0])
        c.set_px(ix - 1, y, cream[6] if y == 7 else wood[4])
        fret = (y in (7, 10, 13, 16, 18))
        c.set_px(ix, y, cream[5] if y == 7 else (cream[4] if fret else dwood[2]))
        c.set_px(ix + 1, y, cream[4] if y == 7 else (cream[3] if fret else dwood[1]))
        c.set_px(ix + 2, y, dwood[0])

    # 3c. Left Lute 3D bowl thickness visible on right edge + Pale Soundboard
    lute1_side = set()
    lute1_face = {}
    for y in range(19, 38):
        t = (y - 19.0) / 18.0
        cx1 = 10.0 - 0.85 * t
        hw = pear_hw(y)
        for x in range(2, 18):
            if abs(x - (cx1 + 1.1)) <= hw:
                lute1_side.add((x, y))
            if abs(x - cx1) <= hw:
                lute1_face[(x, y)] = ((x - cx1) / hw, t)

    for (x, y) in lute1_side:
        if has_outside_neighbor(lute1_side, x, y, 32, 48):
            c.set_px(x, y, wood[0])
        else:
            c.set_px(x, y, wood[4] if y < 29 else wood[3])

    face1_coords = set(lute1_face.keys())
    for (x, y), (u, t) in lute1_face.items():
        if has_outside_neighbor(face1_coords, x, y, 32, 48):
            c.set_px(x, y, wood[1] if u < 0.2 else wood[0])
        else:
            lit = -0.55 * u - 0.45 * (t - 0.4)
            if lit > 0.22:
                c.set_px(x, y, cream[6])
            elif lit > -0.12:
                c.set_px(x, y, cream[5])
            elif lit > -0.36:
                c.set_px(x, y, kinari[4])
            else:
                c.set_px(x, y, cream[4])

    # Soundhole carved rosette centered at (9, 26)
    rosette = {
        (9, 24): cream[3],
        (8, 25): dwood[1], (9, 25): cream[3], (10, 25): dwood[1],
        (7, 26): cream[3], (8, 26): cream[3], (9, 26): dwood[0], (10, 26): cream[3], (11, 26): cream[2],
        (8, 27): dwood[1], (9, 27): cream[3], (10, 27): dwood[1],
        (9, 28): cream[2],
    }
    for (rx, ry), col in rosette.items():
        c.set_px(rx, ry, col)

    # Tie-bridge below rosette (y=32, x=6..12)
    c.set_px(6, 32, dwood[2])
    for bx in range(7, 12):
        c.set_px(bx, 32, dwood[0] if bx in (7, 11) else dwood[1])
        if 8 <= bx <= 10:
            c.set_px(bx, 31, cream[4])
    c.set_px(12, 32, dwood[2])

    # Delicate string shimmer from bridge toward neck
    for sy in range(20, 31):
        if sy not in (25, 26, 27):
            sx = int(round(9.4 - (31 - sy) * 0.04))
            c.set_px(sx, sy, cream[4] if sy % 2 == 0 else cream[6])

    # 4. Right Lute: Diverging Right Neck + Bent Pegbox + Striped Walnut Back
    # 4a. Bent-back pegbox 2 (top-right, x=25..30, y=2..8)
    pegbox_r = [
        (26, 2, cream[5]), (27, 2, wood[0]),
        (26, 3, wood[0]), (27, 3, cedar[5]), (28, 3, wood[0]),
        (26, 4, wood[0]), (27, 4, cedar[4]), (28, 4, wood[3]), (29, 4, cream[5]),
        (26, 5, gold[4]), (27, 5, wood[4]), (28, 5, wood[2]), (29, 5, wood[0]),
        (27, 6, wood[0]), (28, 6, wood[3]), (29, 6, wood[1]), (30, 6, gold[4]),
        (28, 7, wood[0]), (29, 7, wood[0]),
    ]
    for px_x, px_y, col in pegbox_r:
        c.set_px(px_x, px_y, col)

    # 4b. Diverging Neck 2 (rounded wooden back of neck, tilting up-right from (21.2, 19) to (26.2, 7))
    for y in range(7, 20):
        t = (y - 7.0) / 12.0
        ncx = 26.2 - t * 5.0
        ix = int(round(ncx))
        c.set_px(ix - 2, y, wood[0])
        c.set_px(ix - 1, y, cedar[5])
        c.set_px(ix, y, cedar[4] if y < 15 else wood[4])
        c.set_px(ix + 1, y, wood[2])
        c.set_px(ix + 2, y, wood[0])

    # 4c. Right Lute Pear Body: Vaulted Striped Walnut Back (5 converging curved ribs)
    lute2_back = {}
    for y in range(19, 38):
        t = (y - 19.0) / 18.0
        cx2 = 21.0 + 0.85 * t
        hw = pear_hw(y)
        for x in range(15, 30):
            if abs(x - cx2) <= hw:
                lute2_back[(x, y)] = ((x - cx2) / hw, t)

    back2_coords = set(lute2_back.keys())
    for (x, y), (u, t) in lute2_back.items():
        if has_outside_neighbor(back2_coords, x, y, 32, 48):
            c.set_px(x, y, dwood[0])
        elif y <= 20 and abs(u) <= 0.65:
            # Walnut neck-heel cap
            c.set_px(x, y, cedar[5] if u < 0 else dwood[3])
        else:
            # 5 longitudinal curved walnut ribs (0..4: dark, light, dark, light, dark)
            rib = int(min(4, max(0, math.floor((u + 1.0) * 2.5))))
            dome_lit = -0.55 * u - 0.42 * (t - 0.35)
            if rib % 2 == 0:
                # Dark walnut rib
                if dome_lit > 0.25:
                    col = dwood[5]
                elif dome_lit > -0.05:
                    col = dwood[4]
                elif dome_lit > -0.32:
                    col = dwood[3]
                else:
                    col = dwood[1]
            else:
                # Pale/golden walnut rib
                if dome_lit > 0.22:
                    col = cedar[6]
                elif dome_lit > -0.05:
                    col = cedar[5]
                elif dome_lit > -0.30:
                    col = cedar[4]
                else:
                    col = cedar[2]
            c.set_px(x, y, col)

    # 5. Front Low Velvet-Lined Cradle Frame (embracing lower lute bowls in 3/4 view)
    # Double-U velvet saddle profile across x=5..26
    for x in range(5, 27):
        if x <= 13:
            # Left saddle scoop centered at x=9
            norm = abs(x - 9.0) / 4.5
            y_vel = int(round(36.3 - 2.6 * (norm ** 1.6)))
        elif x >= 18:
            # Right saddle scoop centered at x=22
            norm = abs(x - 22.0) / 4.5
            y_vel = int(round(36.3 - 2.6 * (norm ** 1.6)))
        else:
            # Center padded divider horn between the two lutes (x=14..17)
            y_vel = 32 if x in (15, 16) else 33

        # Plush crimson velvet roll (top seam + 2px velvet cushion)
        c.set_px(x, y_vel - 1, maple[0])
        c.set_px(x, y_vel, red[4] if x in (6, 7, 15, 19, 20) else (red[3] if x < 23 else maple[4]))
        c.set_px(x, y_vel + 1, maple[3] if x in (7, 8, 15, 16, 20, 21) else maple[2])

        # Carved wooden cradle apron beneath the velvet cushion
        y_bot = 40 if (7 <= x <= 11 or 20 <= x <= 24) else 41
        for y in range(y_vel + 2, y_bot + 1):
            if y == y_vel + 2:
                c.set_px(x, y, wood[5] if x < 21 else wood[4])
            elif y == y_bot:
                c.set_px(x, y, wood[0])
            else:
                if x in (15, 16):
                    c.set_px(x, y, fwood[4])
                elif x < 15:
                    c.set_px(x, y, wood[4] if y < 39 else wood[3])
                else:
                    c.set_px(x, y, wood[3] if y < 39 else wood[2])

    # Left & Right 3/4 Wooden Side Posts and Trestle Feet
    # Left post (x=1..5, y=28..44)
    c.rect(2, 28, 5, 28, wood[0])
    c.rect(2, 29, 5, 30, wood[0])
    c.set_px(3, 29, wood[6])
    c.set_px(4, 29, wood[5])
    c.set_px(3, 30, wood[5])
    c.set_px(4, 30, wood[4])
    for y in range(31, 42):
        c.set_px(2, y, wood[0])
        c.set_px(3, y, wood[5])
        c.set_px(4, y, wood[4] if y < 38 else wood[3])
        c.set_px(5, y, wood[0] if y >= 35 else wood[2])
    # Left front foot
    for fx, fy, col in [
        (1, 42, wood[0]), (2, 42, wood[6]), (3, 42, wood[5]), (4, 42, wood[3]), (5, 42, wood[0]),
        (1, 43, wood[0]), (2, 43, wood[4]), (3, 43, wood[3]), (4, 43, wood[2]), (5, 43, wood[0]),
        (1, 44, wood[0]), (2, 44, wood[0]), (3, 44, wood[0]), (4, 44, wood[0]),
    ]:
        c.set_px(fx, fy, col)

    # Right post (x=26..30, y=28..44)
    c.rect(26, 28, 29, 28, wood[0])
    c.rect(26, 29, 29, 30, wood[0])
    c.set_px(27, 29, wood[5])
    c.set_px(28, 29, wood[4])
    c.set_px(27, 30, wood[4])
    c.set_px(28, 30, wood[3])
    for y in range(31, 42):
        c.set_px(26, y, wood[0] if y >= 35 else wood[2])
        c.set_px(27, y, wood[4])
        c.set_px(28, y, wood[2])
        c.set_px(29, y, wood[0])
    # Right front foot
    for fx, fy, col in [
        (26, 42, wood[0]), (27, 42, wood[5]), (28, 42, wood[4]), (29, 42, wood[2]), (30, 42, wood[0]),
        (26, 43, wood[0]), (27, 43, wood[3]), (28, 43, wood[2]), (29, 43, wood[1]), (30, 43, wood[0]),
        (27, 44, wood[0]), (28, 44, wood[0]), (29, 44, wood[0]), (30, 44, wood[0]),
    ]:
        c.set_px(fx, fy, col)

    return c.img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: non-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-court-rosewater-sprinkler", (32, 32), draw_rosewater_sprinkler()),
        ("fa-court-cherry-pie-stool", (32, 32), draw_cherry_pie_stool()),
        ("fa-court-lute-duet-rack", (32, 48), draw_lute_duet_rack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()