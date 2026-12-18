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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, col):
    x, y = int(x), int(y)
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(int(x1), int(x2) + 1):
        put_px(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(int(y1), int(y2) + 1):
        put_px(img, x, y, col)


def draw_line(img, x0, y0, x1, y1, col):
    x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put_px(img, x0, y0, col)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def fill_ellipse(img, cx, cy, rx, ry, col):
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x + 0.5 - cx) / rx
            dy = (y + 0.5 - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                put_px(img, x, y, col)


def point_in_poly(px, py, pts):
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


def fill_poly(img, pts, col):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    x0, x1 = int(math.floor(min(xs))), int(math.ceil(max(xs)))
    y0, y1 = int(math.floor(min(ys))), int(math.ceil(max(ys)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if point_in_poly(x + 0.5, y + 0.5, pts):
                put_px(img, x, y, col)


def dist_to_seg(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    l2 = vx * vx + vy * vy
    if l2 <= 1e-9:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    projx, projy = ax + t * vx, ay + t * vy
    return math.hypot(px - projx, py - projy)


def point_in_tri(px, py, a, b, c):
    def sign(p1, p2, p3):
        return (p1[0] - p3[0]) * (p2[1] - p3[1]) - (p2[0] - p3[0]) * (p1[1] - p3[1])

    d1 = sign((px, py), a, b)
    d2 = sign((px, py), b, c)
    d3 = sign((px, py), c, a)
    has_neg = (d1 < -1e-6) or (d2 < -1e-6) or (d3 < -1e-6)
    has_pos = (d1 > 1e-6) or (d2 > 1e-6) or (d3 > 1e-6)
    return not (has_neg and has_pos)


def draw_origami_star(img, cx, cy, r_out, r_in, angle_deg, scale_y=1.0):
    gold = PAL["yellow"]
    tips = []
    valleys = []
    for i in range(5):
        a_tip = math.radians(angle_deg + i * 72.0)
        a_val = math.radians(angle_deg + i * 72.0 + 36.0)
        tips.append((cx + r_out * math.cos(a_tip), cy + r_out * math.sin(a_tip) * scale_y))
        valleys.append((cx + r_in * math.cos(a_val), cy + r_in * math.sin(a_val) * scale_y))

    facets = []
    c2d = (cx, cy)
    c3d = (cx, cy, r_out * 0.55)
    lx, ly, lz = -0.62, -0.62, 0.48

    for i in range(5):
        v_prev = valleys[(i - 1) % 5]
        tip = tips[i]
        v_next = valleys[i]
        for p_a, p_b in ((v_prev, tip), (tip, v_next)):
            a3 = (p_a[0], p_a[1], 0.15 if p_a != tip else 0.0)
            b3 = (p_b[0], p_b[1], 0.15 if p_b != tip else 0.0)
            ux, uy, uz = a3[0] - c3d[0], a3[1] - c3d[1], a3[2] - c3d[2]
            vx, vy, vz = b3[0] - c3d[0], b3[1] - c3d[1], b3[2] - c3d[2]
            nx = uy * vz - uz * vy
            ny = uz * vx - ux * vz
            nz = ux * vy - uy * vx
            if nz < 0:
                nx, ny, nz = -nx, -ny, -nz
            norm = math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9
            dot = (nx * lx + ny * ly + nz * lz) / norm
            if dot > 0.55:
                col = gold[4]
            elif dot > 0.22:
                col = gold[3]
            elif dot > -0.10:
                col = gold[2]
            else:
                col = gold[1]
            facets.append((c2d, p_a, p_b, col, dot))

    w, h = img.size
    star_pixels = {}
    x0 = max(0, int(math.floor(cx - r_out - 2)))
    x1 = min(w - 1, int(math.ceil(cx + r_out + 2)))
    y0 = max(0, int(math.floor(cy - r_out * scale_y - 2)))
    y1 = min(h - 1, int(math.ceil(cy + r_out * scale_y + 2)))

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px, py = x + 0.5, y + 0.5
            for c_pt, pa, pb, col, dot in facets:
                if point_in_tri(px, py, c_pt, pa, pb):
                    star_pixels[(x, y)] = col
                    break

    for tx, ty in tips:
        for t in (0.82, 0.93):
            sx = int(math.floor(cx + (tx - cx) * t))
            sy = int(math.floor(cy + (ty - cy) * t))
            if 0 <= sx < w and 0 <= sy < h and (sx, sy) not in star_pixels:
                star_pixels[(sx, sy)] = gold[3]

    mask = set(star_pixels.keys())
    outline_px = set()
    for (x, y) in mask:
        if (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        ):
            outline_px.add((x, y))

    for (x, y), col in star_pixels.items():
        if (x, y) in outline_px:
            put_px(img, x, y, gold[0])
        else:
            put_px(img, x, y, col)

    # Crisp paper fold ridges from raised apex toward upper-left tips
    for tx, ty in tips:
        dx, dy = tx - cx, ty - cy
        is_lit_arm = (dx + dy) < 1.5
        steps = int(max(abs(dx), abs(dy)))
        for s in range(0, max(1, steps - 1)):
            t = s / max(1.0, float(steps))
            rx = int(math.floor(cx + dx * t))
            ry = int(math.floor(cy + dy * t))
            if (rx, ry) in mask and (rx, ry) not in outline_px:
                put_px(img, rx, ry, gold[5] if is_lit_arm or s <= 1 else gold[4])

    apex = (int(math.floor(cx)), int(math.floor(cy)))
    if apex in mask and apex not in outline_px:
        put_px(img, apex[0], apex[1], gold[5])


def build_cauldron_of_paper_stars():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    kuro = PAL["kuro"]
    steel = PAL["steel"]
    gold = PAL["yellow"]
    sh_outer = PAL["pavement"][0]
    sh_inner = PAL["asphalt"][0]

    # 1. Soft stepped opaque contact shadow on ground
    fill_ellipse(img, 16.0, 28.5, 11.5, 2.3, sh_outer)
    fill_ellipse(img, 16.0, 28.5, 8.5, 1.5, sh_inner)

    # 2. Cauldron back rim and dark interior mouth (3/4 oval top plane)
    fill_ellipse(img, 16.0, 11.8, 11.6, 4.1, kuro[0])
    for y in range(8, 16):
        for x in range(4, 28):
            dx = (x + 0.5 - 16.0) / 10.7
            dy = (y + 0.5 - 11.8) / 3.2
            if dx * dx + dy * dy <= 1.0:
                if x < 12 and y < 11:
                    put_px(img, x, y, kuro[4])
                elif y < 11:
                    put_px(img, x, y, kuro[3])
                else:
                    put_px(img, x, y, kuro[2])

    # Deep hollow interior of pot
    for y in range(9, 16):
        for x in range(6, 26):
            dx = (x + 0.5 - 16.0) / 9.1
            dy = (y + 0.5 - 12.2) / 2.4
            if dx * dx + dy * dy <= 1.0:
                put_px(img, x, y, kuro[1] if x > 19 else kuro[0])

    # Glimpse of extra tucked gold paper corner inside pot cavity
    hline(img, 13, 16, 12, gold[1])
    hline(img, 14, 15, 11, gold[2])

    # 3. Two large folded gold stars wedged in the open rim
    draw_origami_star(img, 10.6, 8.3, 6.4, 3.25, -108.0, scale_y=0.96)
    draw_origami_star(img, 20.6, 8.8, 6.3, 3.20, -72.0, scale_y=0.96)

    # 4. Cauldron side iron handles (left and right ears)
    for hx, col_lit, col_mid in ((3, kuro[4], kuro[2]), (28, kuro[3], kuro[1])):
        vline(img, hx, 16, 19, kuro[0])
        put_px(img, hx, 15, kuro[0])
        put_px(img, hx, 20, kuro[0])
        side_x = hx - 1 if hx < 16 else hx + 1
        vline(img, side_x, 16, 19, kuro[0])
        put_px(img, hx, 16, col_lit)
        put_px(img, hx, 17, col_mid)
        put_px(img, hx, 18, kuro[1])

    # 5. Cauldron bulbous front belly (overlapping lower bases of the 2 wedged rim stars)
    belly_spans = {
        14: (6, 25),
        15: (5, 26),
        16: (4, 27),
        17: (4, 27),
        18: (4, 27),
        19: (4, 27),
        20: (4, 27),
        21: (4, 27),
        22: (5, 26),
        23: (6, 25),
        24: (7, 24),
        25: (9, 22),
        26: (11, 20),
    }
    for y, (xl, xr) in belly_spans.items():
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 26:
                put_px(img, x, y, kuro[0])
            elif y == 25 and (x <= xl + 1 or x >= xr - 1):
                put_px(img, x, y, kuro[0])
            else:
                # 3D sphere shading from top-left highlight (10, 17.5)
                dist = math.hypot((x - 10.0) * 0.9, (y - 17.8) * 1.15)
                if y == 15:
                    # Neck shadow directly under rolled front lip
                    put_px(img, x, y, kuro[0] if x > 14 else kuro[1])
                elif dist < 2.2:
                    put_px(img, x, y, kuro[5])
                elif dist < 4.5:
                    put_px(img, x, y, kuro[4])
                elif dist < 7.5:
                    put_px(img, x, y, kuro[3])
                elif dist < 11.2:
                    put_px(img, x, y, kuro[2])
                else:
                    # Core dark iron with subtle right-edge bounce light
                    put_px(img, x, y, kuro[2] if x == xr - 1 and y < 23 else kuro[1])

    # Specular iron glint on top-left cauldron belly
    put_px(img, 9, 17, kuro[6])
    put_px(img, 10, 17, kuro[6])
    put_px(img, 9, 18, kuro[5])

    # Front rolled lip of the cauldron rim wrapping across the wedged stars
    for x in range(5, 27):
        dx = (x + 0.5 - 16.0) / 11.2
        y_front = int(round(11.9 + 3.6 * math.sqrt(max(0.0, 1.0 - dx * dx))))
        if y_front >= 13:
            top_col = kuro[5] if 7 <= x <= 13 else (kuro[4] if x < 19 else kuro[3])
            mid_col = kuro[3] if x < 16 else kuro[2]
            put_px(img, x, y_front - 2, kuro[0])
            put_px(img, x, y_front - 1, top_col)
            put_px(img, x, y_front, mid_col)
            put_px(img, x, y_front + 1, kuro[0])
    put_px(img, 9, 14, kuro[6])
    put_px(img, 10, 14, kuro[6])

    # 6. Three sturdy silver feet in 3/4 tripod arrangement
    # Left silver foot (x=4..7, y=23..28)
    left_foot = [
        (5, 23, steel[0]), (6, 23, steel[0]), (7, 23, steel[0]),
        (4, 24, steel[0]), (5, 24, steel[5]), (6, 24, steel[4]), (7, 24, steel[0]),
        (4, 25, steel[0]), (5, 25, steel[6]), (6, 25, steel[4]), (7, 25, steel[2]), (8, 25, steel[0]),
        (4, 26, steel[0]), (5, 26, steel[5]), (6, 26, steel[3]), (7, 26, steel[0]),
        (4, 27, steel[0]), (5, 27, steel[4]), (6, 27, steel[2]), (7, 27, steel[0]),
        (4, 28, steel[0]), (5, 28, steel[0]), (6, 28, steel[0]),
    ]
    # Center-front silver foot (x=11..14, y=25..30)
    mid_foot = [
        (11, 25, steel[0]), (12, 25, steel[0]), (13, 25, steel[0]), (14, 25, steel[0]),
        (11, 26, steel[0]), (12, 26, steel[5]), (13, 26, steel[3]), (14, 26, steel[0]),
        (11, 27, steel[0]), (12, 27, steel[6]), (13, 27, steel[4]), (14, 27, steel[0]),
        (11, 28, steel[0]), (12, 28, steel[5]), (13, 28, steel[3]), (14, 28, steel[0]),
        (11, 29, steel[0]), (12, 29, steel[4]), (13, 29, steel[2]), (14, 29, steel[0]),
        (11, 30, steel[0]), (12, 30, steel[0]), (13, 30, steel[0]),
    ]
    # Right silver foot (x=24..28, y=23..28)
    right_foot = [
        (24, 23, steel[0]), (25, 23, steel[0]), (26, 23, steel[0]),
        (24, 24, steel[0]), (25, 24, steel[5]), (26, 24, steel[3]), (27, 24, steel[0]),
        (24, 25, steel[0]), (25, 25, steel[4]), (26, 25, steel[3]), (27, 25, steel[0]),
        (25, 26, steel[0]), (26, 26, steel[4]), (27, 26, steel[2]), (28, 26, steel[0]),
        (25, 27, steel[0]), (26, 27, steel[3]), (27, 27, steel[2]), (28, 27, steel[0]),
        (25, 28, steel[0]), (26, 28, steel[0]), (27, 28, steel[0]),
    ]
    for fx, fy, fcol in left_foot + mid_foot + right_foot:
        put_px(img, fx, fy, fcol)

    # 7. Cast shadow of 3rd star onto cauldron lower-right belly
    for sy in range(19, 25):
        for sx in range(15, 22):
            if img.getpixel((sx, sy))[3] == 255:
                put_px(img, sx, sy, kuro[0])

    # 8. Third folded gold star leaning against the cauldron belly
    draw_origami_star(img, 19.6, 24.2, 5.5, 2.8, -82.0, scale_y=0.92)

    return img


def catmull_rom_chain(pts, samples_per_seg=20):
    ext = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for s in range(samples_per_seg):
            t = s / float(samples_per_seg)
            t2 = t * t
            t3 = t2 * t
            x = 0.5 * (
                (2.0 * p1[0])
                + (-p0[0] + p2[0]) * t
                + (2.0 * p0[0] - 5.0 * p1[0] + 4.0 * p2[0] - p3[0]) * t2
                + (-p0[0] + 3.0 * p1[0] - 3.0 * p2[0] + p3[0]) * t3
            )
            y = 0.5 * (
                (2.0 * p1[1])
                + (-p0[1] + p2[1]) * t
                + (2.0 * p0[1] - 5.0 * p1[1] + 4.0 * p2[1] - p3[1]) * t2
                + (-p0[1] + 3.0 * p1[1] - 3.0 * p2[1] + p3[1]) * t3
            )
            out.append((x, y))
    out.append(pts[-1])
    return out


def build_comet_tail_paintbrush():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    steel = PAL["steel"]
    ibushi = PAL["ibushi"]
    blue = PAL["blue"]
    glass = PAL["glass"]
    sh_outer = PAL["pavement"][0]
    sh_inner = PAL["asphalt"][0]

    # 1. Ground contact shadow beneath the curved rocker runner
    fill_ellipse(img, 26.5, 29.3, 15.0, 1.8, sh_outer)
    fill_ellipse(img, 26.5, 29.3, 11.0, 1.1, sh_inner)

    # 2. Curling silver handle & low rocker runner (3/4 ribbon geometry)
    # Spine traces from front of ferrule seat, forward-right, curling down beneath the front,
    # and sweeping back under the seat as the curved rocking-chair runner.
    handle_ctrl = [
        (31.5, 12.6),
        (39.5, 13.4),
        (44.6, 17.5),
        (43.2, 22.8),
        (36.0, 25.0),
        (25.0, 25.0),
        (15.8, 23.4),
        (11.8, 20.6),
    ]
    far_pts = catmull_rom_chain(handle_ctrl, samples_per_seg=18)
    n_pts = len(far_pts)
    near_pts = []
    for idx, (fx, fy) in enumerate(far_pts):
        u = idx / float(n_pts - 1)
        wx = -5.6 * (1.0 - 0.35 * u)
        wy = 4.2 * (1.0 - 0.35 * u)
        near_pts.append((fx + wx, fy + wy))

    def draw_handle_section(i_start, i_end):
        f_seg = far_pts[i_start : i_end + 1]
        n_seg = near_pts[i_start : i_end + 1]
        n_bot = [(x, y + 2.0) for (x, y) in n_seg]
        f_bot = [(x, y + 2.0) for (x, y) in f_seg]

        # Vertical thickness faces
        fill_poly(img, f_seg + list(reversed(f_bot)), ibushi[2])
        fill_poly(img, n_seg + list(reversed(n_bot)), ibushi[3])

        # Broad 3/4 ribbon surface
        for k in range(len(f_seg) - 1):
            gi = i_start + k
            u = gi / float(n_pts - 1)
            quad = [f_seg[k], f_seg[k + 1], n_seg[k + 1], n_seg[k]]
            if u < 0.24:
                col = ibushi[6]
            elif u < 0.36:
                col = ibushi[5]
            elif u < 0.48:
                col = ibushi[3]
            elif u < 0.85:
                # Top-inner plane of lower rocker visible beneath seat
                col = ibushi[4] if 0.56 < u < 0.78 else ibushi[5]
            else:
                col = ibushi[6]
            fill_poly(img, quad, col)

        # Crisp material outlines along handle ribbon boundaries
        for k in range(len(f_seg) - 1):
            gi = i_start + k
            u = gi / float(n_pts - 1)
            draw_line(img, f_seg[k][0], f_seg[k][1], f_seg[k + 1][0], f_seg[k + 1][1], ibushi[0])
            draw_line(img, n_bot[k][0], n_bot[k][1], n_bot[k + 1][0], n_bot[k + 1][1], ibushi[0])
            # Near top bevel gleam
            bevel_col = ibushi[7] if u < 0.30 else (ibushi[6] if u > 0.55 else ibushi[4])
            draw_line(img, n_seg[k][0], n_seg[k][1], n_seg[k + 1][0], n_seg[k + 1][1], bevel_col)
            if 0.25 <= u <= 0.52:
                draw_line(img, f_bot[k][0], f_bot[k][1], f_bot[k + 1][0], f_bot[k + 1][1], ibushi[0])

    # Draw lower rocker section first (sits beneath the silver ferrule seat)
    mid_split = int(n_pts * 0.40)
    draw_handle_section(mid_split, n_pts - 1)
    # Close upturned rear rocker tip cleanly
    draw_line(img, far_pts[-1][0], far_pts[-1][1], near_pts[-1][0], near_pts[-1][1], ibushi[0])
    draw_line(img, near_pts[-1][0], near_pts[-1][1], near_pts[-1][0], near_pts[-1][1] + 2, ibushi[0])

    # Decorative inward scroll tip curling neatly beneath the front nose
    scroll_pts = [(38, 22), (36, 21), (35, 19), (36, 18), (38, 18), (38, 20)]
    fill_poly(img, scroll_pts, ibushi[4])
    for si in range(len(scroll_pts) - 1):
        draw_line(
            img,
            scroll_pts[si][0],
            scroll_pts[si][1],
            scroll_pts[si + 1][0],
            scroll_pts[si + 1][1],
            ibushi[0],
        )
    put_px(img, 36, 19, ibushi[6])
    put_px(img, 37, 19, ibushi[5])

    # 3. Broad silver paintbrush ferrule forming the low contoured seat
    b_far = (21.0, 9.0)
    m_far = (27.0, 10.3)
    f_far = (33.5, 11.0)
    b_near = (13.0, 15.0)
    m_near = (19.0, 16.5)
    f_near = (25.5, 17.2)

    seat_top = [b_far, m_far, f_far, f_near, m_near, b_near]
    seat_side = [b_near, m_near, f_near, (25.5, 21.0), (19.0, 20.5), (13.0, 19.0)]
    seat_front = [f_near, f_far, (33.5, 14.8), (25.5, 21.0)]

    fill_poly(img, seat_side, steel[3])
    fill_poly(img, seat_front, steel[2])
    fill_poly(img, seat_top, steel[5])

    # Subtle top-plane lighting gradient across the broad silver seat
    fill_poly(img, [b_far, m_far, m_near, b_near], steel[6])
    fill_poly(img, [(24.0, 9.8), f_far, f_near, (16.0, 15.8)], steel[5])
    fill_poly(img, [(29.5, 10.6), f_far, f_near, (21.5, 16.8)], steel[4])

    # Ferrule crimped grooves across the top plane and down the near side wall
    for t_crimp in (0.28, 0.72):
        gx1 = b_far[0] + (f_far[0] - b_far[0]) * t_crimp
        gy1 = b_far[1] + (f_far[1] - b_far[1]) * t_crimp + 0.3
        gx2 = b_near[0] + (f_near[0] - b_near[0]) * t_crimp
        gy2 = b_near[1] + (f_near[1] - b_near[1]) * t_crimp + 0.3
        draw_line(img, gx1, gy1, gx2, gy2, steel[2])
        draw_line(img, gx1 + 1, gy1, gx2 + 1, gy2, steel[6])
        vline(img, int(round(gx2)), int(round(gy2)), int(round(gy2)) + 3, steel[1])
        vline(img, int(round(gx2)) + 1, int(round(gy2)), int(round(gy2)) + 3, steel[5])

    # Silver ferrule outlines & edge bevels
    draw_line(img, b_far[0], b_far[1], m_far[0], m_far[1], steel[0])
    draw_line(img, m_far[0], m_far[1], f_far[0], f_far[1], steel[0])
    draw_line(img, f_far[0], f_far[1], f_near[0], f_near[1], steel[2])
    draw_line(img, b_near[0], b_near[1], m_near[0], m_near[1], steel[6])
    draw_line(img, m_near[0], m_near[1], f_near[0], f_near[1], steel[6])
    draw_line(img, 13, 19, 19, 20, steel[0])
    draw_line(img, 19, 20, 25, 21, steel[0])
    draw_line(img, 25, 21, 33, 15, steel[0])
    vline(img, 13, 15, 19, steel[0])
    vline(img, 33, 11, 15, steel[0])

    # Ferrule rivets near bristle socket
    for rt in (0.20, 0.50, 0.80):
        rx = int(round(b_far[0] + (b_near[0] - b_far[0]) * rt + 1.8))
        ry = int(round(b_far[1] + (b_near[1] - b_far[1]) * rt + 0.8))
        put_px(img, rx, ry, steel[2])
        put_px(img, rx - 1, ry, PAL["coolwhite"][5])

    # 4. Upper-front handle neck emerging smoothly from front face of ferrule
    draw_handle_section(0, mid_split + 2)
    # Clean collar seam where handle meets ferrule front wall
    draw_line(img, far_pts[0][0], far_pts[0][1], near_pts[0][0], near_pts[0][1], steel[0])
    draw_line(img, far_pts[1][0], far_pts[1][1], near_pts[1][0], near_pts[1][1], steel[6])

    # 5. Sweeping blue comet-tail bristles forming the plush upward backrest
    bristle_outer = [
        (20.5, 9.2),
        (16.0, 7.2),
        (13.0, 3.8),
        (12.0, 1.0),
        (9.5, 2.2),
        (8.5, 3.2),
        (6.8, 2.5),
        (5.5, 4.4),
        (3.5, 4.0),
        (2.0, 6.2),
        (2.2, 11.2),
        (5.5, 15.8),
        (13.0, 18.8),
        (13.0, 15.0),
    ]
    fill_poly(img, bristle_outer, blue[2])

    # Shaded lower/back belly of the thick bristle bundle
    bristle_back_shade = [
        (2.2, 7.5),
        (2.2, 11.2),
        (5.5, 15.8),
        (13.0, 18.8),
        (13.0, 15.2),
        (7.5, 13.0),
        (4.0, 9.0),
    ]
    fill_poly(img, bristle_back_shade, blue[1])

    # Bright sweeping upper-inner bristle plane cradling the sitter
    bristle_lit_face = [
        (20.0, 9.4),
        (15.5, 7.4),
        (12.5, 3.8),
        (11.8, 1.4),
        (6.5, 3.4),
        (3.0, 5.8),
        (5.0, 10.2),
        (9.0, 13.2),
        (13.2, 15.0),
    ]
    fill_poly(img, bristle_lit_face, blue[3])

    # Comet-streak bristle highlights sweeping upward from ferrule to feathered tips
    streak_specs = [
        ([(18.5, 9.8), (14.5, 7.5), (12.0, 3.8), (11.2, 1.8)], blue[5]),
        ([(17.0, 10.8), (12.8, 8.4), (9.8, 4.8), (7.5, 3.0)], blue[4]),
        ([(15.5, 12.0), (11.0, 9.8), (7.8, 6.4), (5.8, 4.5)], blue[5]),
        ([(14.0, 13.4), (9.2, 11.2), (5.8, 8.0), (3.6, 5.4)], blue[4]),
    ]
    for s_ctrl, s_col in streak_specs:
        s_pts = catmull_rom_chain(s_ctrl, samples_per_seg=8)
        for px_f, py_f in s_pts:
            put_px(img, round(px_f), round(py_f), s_col)

    # Dark bristle part grooves for lush hair texture
    groove_specs = [
        [(17.8, 10.3), (13.6, 8.0), (10.5, 4.5)],
        [(14.8, 12.7), (10.0, 10.4), (6.8, 7.2)],
    ]
    for g_ctrl in groove_specs:
        g_pts = catmull_rom_chain(g_ctrl, samples_per_seg=8)
        for px_f, py_f in g_pts:
            put_px(img, round(px_f), round(py_f), blue[2])

    # Icy comet-sparkle highlights near the sweeping bristle tips
    for gx, gy in ((11, 2), (10, 3), (7, 3), (6, 4), (4, 5), (8, 5)):
        put_px(img, gx, gy, glass[6])

    # Clean blue[0] outline around the bristle plume (except along silver ferrule socket)
    bristle_outline_chain = [
        (20, 9), (16, 7), (13, 4), (12, 1), (9, 2), (8, 3),
        (7, 2), (5, 4), (3, 4), (2, 6), (2, 11), (5, 16), (12, 19),
    ]
    for bi in range(len(bristle_outline_chain) - 1):
        draw_line(
            img,
            bristle_outline_chain[bi][0],
            bristle_outline_chain[bi][1],
            bristle_outline_chain[bi + 1][0],
            bristle_outline_chain[bi + 1][1],
            blue[0],
        )
    # Crisp silver ferrule collar edge overlapping the base of the bristles
    draw_line(img, 21, 9, 13, 15, steel[0])
    draw_line(img, 21, 10, 14, 15, steel[6])

    return img


def draw_cream_envelope(img, x0, y0, height=10):
    cream = PAL["cream"]
    # 9px wide envelope with razor-sharp forward-facing triangular flap
    rows = [
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
        [0, 6, 6, 6, 6, 5, 5, 5, 0],
        [0, 1, 6, 6, 5, 5, 5, 1, 0],
        [0, 4, 1, 6, 5, 5, 1, 3, 0],
        [0, 4, 4, 1, 5, 1, 3, 3, 0],
        [0, 4, 4, 4, 1, 3, 3, 3, 0],
        [0, 4, 2, 4, 4, 3, 2, 3, 0],
        [0, 2, 4, 4, 3, 3, 3, 2, 0],
        [0, 4, 4, 4, 3, 3, 3, 3, 0],
        [0, 4, 4, 3, 3, 3, 3, 3, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0],
    ]
    for dy in range(min(height, len(rows))):
        row = rows[dy]
        for dx, shade_idx in enumerate(row):
            put_px(img, x0 + dx, y0 + dy, cream[shade_idx])


def build_wizard_sleeve_mailbag():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    plum_dark = PAL["rooftile"][1]   # #562945
    plum_mid = PAL["pink"][1]        # #6a3050
    plum_lit = PAL["pink"][2]        # #984c6a
    plum_glint = PAL["pink"][3]      # #c47088
    gold = PAL["yellow"]
    sh_outer = PAL["pavement"][0]
    sh_inner = PAL["asphalt"][0]

    # 1. Soft opaque contact shadow under the resting folded elbow & sleeve base
    fill_ellipse(img, 15.5, 28.8, 12.5, 2.1, sh_outer)
    fill_ellipse(img, 15.5, 28.8, 9.2, 1.3, sh_inner)

    # 2. Huge purple robe sleeve resting on its folded elbow
    # Upper-arm draped portion (left, x=2..11, y=13..25) bending into heavy resting elbow
    # and flaring upward-right into the huge bell forearm (x=6..29, y=14..29).
    sleeve_poly = [
        (3, 13), (7, 12), (10, 15), (10, 18),
        (7, 16), (28, 15), (29, 20), (27, 25),
        (23, 28), (15, 29), (8, 29), (4, 27),
        (2, 23), (2, 16),
    ]
    fill_poly(img, sleeve_poly, plum_dark)

    # Upper-left lit cloth planes (upper-arm fold & left elbow curve)
    lit_upper_arm = [(3, 14), (7, 13), (9, 16), (8, 21), (5, 23), (3, 20)]
    fill_poly(img, lit_upper_arm, plum_mid)
    lit_forearm_left = [(8, 18), (16, 18), (15, 25), (9, 27), (5, 25)]
    fill_poly(img, lit_forearm_left, plum_mid)

    # Shaded right & lower underside of the voluminous bell sleeve
    shade_right = [(18, 18), (28, 17), (28, 23), (24, 28), (15, 28), (17, 23)]
    fill_poly(img, shade_right, ink[2])
    deep_shade = [(21, 20), (28, 19), (27, 25), (22, 28), (16, 28), (19, 24)]
    fill_poly(img, deep_shade, ink[1])

    # Expressive cloth drapery highlights & deep inner-elbow fold creases
    # Top-left folded upper-arm highlights
    draw_line(img, 4, 14, 7, 17, plum_lit)
    draw_line(img, 3, 16, 6, 21, plum_lit)
    put_px(img, 4, 14, plum_glint)
    put_px(img, 5, 15, plum_glint)

    # Gathered upper-arm tail end crease on far left
    draw_line(img, 3, 17, 5, 19, ink[1])
    put_px(img, 3, 18, ink[0])

    # Sharp inner-elbow bend pinch & radiating tension folds
    draw_line(img, 8, 16, 11, 20, ink[0])
    draw_line(img, 8, 17, 6, 23, ink[1])
    draw_line(img, 9, 19, 8, 25, plum_lit)
    draw_line(img, 10, 20, 13, 26, ink[1])
    draw_line(img, 12, 20, 15, 26, plum_lit)
    put_px(img, 12, 21, plum_glint)
    draw_line(img, 16, 20, 18, 27, ink[2])
    draw_line(img, 20, 20, 22, 27, ink[0])
    draw_line(img, 21, 20, 23, 26, ink[2])

    # Outer purple robe outline (ink[0])
    sleeve_outline = [
        (3, 13), (7, 12), (9, 14), (10, 17),
        (2, 16), (2, 23), (4, 27), (8, 29),
        (15, 29), (23, 28), (27, 25), (29, 20), (29, 16),
    ]
    draw_line(img, 3, 13, 7, 12, ink[0])
    draw_line(img, 7, 12, 9, 14, ink[0])
    draw_line(img, 9, 14, 10, 17, ink[0])
    draw_line(img, 3, 13, 2, 16, ink[0])
    draw_line(img, 2, 16, 2, 23, ink[0])
    draw_line(img, 2, 23, 4, 27, ink[0])
    draw_line(img, 4, 27, 8, 29, ink[0])
    draw_line(img, 8, 29, 15, 29, ink[0])
    draw_line(img, 15, 29, 23, 28, ink[0])
    draw_line(img, 23, 28, 27, 25, ink[0])
    draw_line(img, 27, 25, 29, 20, ink[0])
    draw_line(img, 29, 20, 29, 15, ink[0])

    # 3. Back arch of the wide open gold cuff + dark sleeve cavity
    fill_ellipse(img, 17.5, 11.5, 12.2, 7.2, gold[0])
    for y in range(4, 19):
        for x in range(5, 30):
            dx = (x + 0.5 - 17.5) / 11.3
            dy = (y + 0.5 - 11.5) / 6.3
            if dx * dx + dy * dy <= 1.0:
                if x < 14 and y < 11:
                    put_px(img, x, y, gold[4])
                elif x < 22:
                    put_px(img, x, y, gold[3])
                else:
                    put_px(img, x, y, gold[2])

    # Dark purple sleeve interior held open inside the gold cuff
    for y in range(6, 18):
        for x in range(7, 28):
            dx = (x + 0.5 - 17.5) / 9.6
            dy = (y + 0.5 - 11.8) / 4.9
            if dx * dx + dy * dy <= 1.0:
                put_px(img, x, y, ink[1] if x > 20 else ink[0])

    # 4. Three large cream envelopes with forward-facing triangular flaps
    # Staggered inside the open cuff so all 3 triangular flaps are 100% unobstructed:
    # Back-left envelope
    draw_cream_envelope(img, 7, 2, height=11)
    # Back-right envelope
    draw_cream_envelope(img, 20, 3, height=11)
    # Front-center envelope
    draw_cream_envelope(img, 13, 7, height=11)

    # 5. Front lip & side cheeks of the thick gold cuff wrapping around the 3 envelopes
    for x in range(6, 30):
        dx = (x + 0.5 - 17.5) / 11.6
        if abs(dx) <= 1.0:
            arc = math.sqrt(max(0.0, 1.0 - dx * dx))
            y_top = int(round(11.4 + 4.8 * arc))
            if y_top >= 13:
                # Cast shadow right below gold cuff onto purple cloth
                put_px(img, x, y_top + 4, ink[0])
                # Gold cuff 4px band with top bevel, embroidered center & shaded bottom
                put_px(img, x, y_top, gold[0])
                top_gold = gold[5] if 8 <= x <= 15 else (gold[4] if x < 23 else gold[3])
                mid_gold = gold[3] if x < 21 else gold[2]
                bot_gold = gold[2] if x < 16 else gold[1]
                put_px(img, x, y_top + 1, top_gold)
                # Decorative wizard-cuff stitch pattern along center of gold band
                if x % 3 == 1 and 8 <= x <= 27:
                    put_px(img, x, y_top + 2, gold[4] if x < 20 else gold[3])
                elif x % 3 == 2 and 8 <= x <= 27:
                    put_px(img, x, y_top + 2, gold[1])
                else:
                    put_px(img, x, y_top + 2, mid_gold)
                put_px(img, x, y_top + 3, bot_gold)
                put_px(img, x, y_top + 4, gold[0])

    # Reinforce left and right gold cuff side cheeks curving around outer envelopes
    for cy in range(9, 15):
        put_px(img, 5, cy, gold[0])
        put_px(img, 6, cy, gold[4] if cy < 13 else gold[3])
        put_px(img, 7, cy, gold[0] if cy >= 13 else img.getpixel((7, cy)))

        put_px(img, 29, cy + 1, gold[0])
        if cy >= 13:
            put_px(img, 28, cy + 1, gold[2])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite contains no opaque pixels")


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cauldron-of-paper-stars", (32, 32), build_cauldron_of_paper_stars()),
        ("fa-comet-tail-paintbrush", (48, 32), build_comet_tail_paintbrush()),
        ("fa-wizard-sleeve-mailbag", (32, 32), build_wizard_sleeve_mailbag()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()