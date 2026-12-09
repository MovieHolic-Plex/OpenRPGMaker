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


def hex_to_rgba(hx):
    hx = hx.lstrip("#")
    return (int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16), 255)


PAL = {ramp: [hex_to_rgba(h) for h in shades] for ramp, shades in PALETTE_HEX.items()}
ALLOWED_RGB = {(rgba[0], rgba[1], rgba[2]) for shades in PAL.values() for rgba in shades}


def col(ramp, idx):
    return PAL[ramp][idx]


def put_px(img, x, y, rgba):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def fill_rect(img, x0, y0, x1, y1, rgba):
    if x0 > x1:
        x0, x1 = x1, x0
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put_px(img, x, y, rgba)


def hline(img, x0, x1, y, rgba):
    fill_rect(img, x0, y, x1, y, rgba)


def vline(img, x, y0, y1, rgba):
    fill_rect(img, x, y0, x, y1, rgba)


def bline(img, x0, y0, x1, y1, rgba):
    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put_px(img, x0, y0, rgba)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def point_in_poly(px_x, px_y, poly):
    x = px_x + 0.5
    y = px_y + 0.5
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


def draw_fan_bookcase():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Soft opaque contact shadow under the single low foot
    hline(img, 14, 33, 30, col("ink", 0))
    hline(img, 11, 36, 29, col("ink", 0))
    hline(img, 12, 35, 28, col("asphalt", 0))

    # Back arch (top plane back rim) and front arch (cubby mouth rim)
    B = [(4, 12), (10, 6), (18, 3), (29, 3), (37, 6), (43, 12)]
    P = [(3, 19), (9, 13), (18, 10), (29, 10), (38, 13), (44, 19)]

    # 3/4 Top plane of the 5 wedge-shaped oak compartments
    facet_fills = [
        col("cedar", 5),
        col("cedar", 4),
        col("cedar", 4),
        col("cedar", 3),
        col("wood", 4),
    ]
    facet_grains = [
        col("cedar", 4),
        col("cedar", 3),
        col("cedar", 3),
        col("wood", 4),
        col("wood", 3),
    ]
    for i in range(5):
        quad = [B[i], B[i + 1], P[i + 1], P[i]]
        draw.polygon(quad, fill=facet_fills[i])
        mx0 = (B[i][0] + P[i][0]) // 2
        my0 = (B[i][1] + P[i][1]) // 2
        mx1 = (B[i + 1][0] + P[i + 1][0]) // 2
        my1 = (B[i + 1][1] + P[i + 1][1]) // 2
        bline(img, mx0, my0, mx1, my1, facet_grains[i])

    # Top-left highlight gleam on left facets
    bline(img, B[0][0] + 1, B[0][1], B[1][0], B[1][1] + 1, col("cedar", 6))
    bline(img, B[1][0] + 1, B[1][1], B[2][0], B[2][1] + 1, col("cedar", 5))

    # Miter joinery lines between the 5 fanned top panels
    for i in range(1, 5):
        bline(img, B[i][0], B[i][1], P[i][0], P[i][1], col("wood", 2))

    # Outer oak outline along back arch and side cheeks
    for i in range(5):
        bline(img, B[i][0], B[i][1], B[i + 1][0], B[i + 1][1], col("wood", 0))
    bline(img, B[0][0], B[0][1], P[0][0], P[0][1], col("wood", 0))
    bline(img, B[5][0], B[5][1], P[5][0], P[5][1], col("wood", 0))

    # Outer bottom radial oak planks of far-left and far-right wedges
    draw.polygon([(3, 19), (14, 24), (14, 26), (3, 21)], fill=col("wood", 4))
    bline(img, 3, 21, 14, 26, col("wood", 0))
    put_px(img, 3, 20, col("wood", 0))

    draw.polygon([(44, 19), (33, 24), (33, 26), (44, 21)], fill=col("wood", 2))
    bline(img, 44, 21, 33, 26, col("wood", 0))
    put_px(img, 44, 20, col("wood", 0))

    # Deep recessed oak cubby interior cavity
    cavity_poly = [
        (3, 19), (9, 13), (18, 10), (29, 10), (38, 13), (44, 19),
        (33, 24), (29, 23), (18, 23), (14, 24),
    ]
    draw.polygon(cavity_poly, fill=col("darkwood", 0))
    for y in range(14, 24):
        for x in range(5, 43):
            if point_in_poly(x, y, cavity_poly) and (x + y) % 3 == 0 and y > 16:
                put_px(img, x, y, col("darkwood", 1))

    # Five thick books at progressively steeper angles around the upright center volume
    books = [
        (15.3, 23.3, -55.0, 2.25, 11.2, "rooftile"),
        (18.7, 23.0, -27.0, 2.35, 11.4, "green"),
        (23.5, 23.0, 0.0,   2.60, 11.8, "blue"),
        (28.3, 23.0, 27.0,  2.35, 11.4, "maple"),
        (31.7, 23.3, 55.0,  2.25, 11.2, "teal"),
    ]

    for bx, by, deg, hw, length, ramp in books:
        rad = math.radians(deg)
        ux = math.sin(rad)
        uy = -math.cos(rad)
        px_v = math.cos(rad)
        py_v = math.sin(rad)

        book_pixels = {}
        for y in range(9, 25):
            for x in range(3, 45):
                if not point_in_poly(x, y, cavity_poly):
                    continue
                dx = (x + 0.5) - bx
                dy = (y + 0.5) - by
                s = dx * ux + dy * uy
                d = dx * px_v + dy * py_v
                if 0.0 <= s <= length and abs(d) <= hw:
                    book_pixels[(x, y)] = (s, d)

        for (x, y), (s, d) in book_pixels.items():
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (nx, ny) not in book_pixels:
                    is_edge = True
                    break

            norm_d = d / hw

            if s >= length - 1.9 and abs(norm_d) < 0.78:
                if s >= length - 0.8:
                    put_px(img, x, y, col(ramp, 0))
                else:
                    put_px(img, x, y, col("cream", 5 if norm_d < 0 else 3))
                continue

            if is_edge and (norm_d > 0.45 or s >= length - 0.85 or norm_d < -0.68):
                put_px(img, x, y, col(ramp, 0))
                continue

            if abs(s - length * 0.34) < 0.58 or abs(s - length * 0.66) < 0.58:
                put_px(img, x, y, col("yellow", 4 if norm_d < 0.1 else 2))
                continue

            if ramp == "blue" and (length * 0.43 <= s <= length * 0.57) and abs(norm_d) < 0.55:
                put_px(img, x, y, col("red", 3 if norm_d < 0 else 2))
                continue

            if norm_d < -0.30:
                shade_idx = 4
            elif norm_d < 0.25:
                shade_idx = 3
            elif norm_d < 0.65:
                shade_idx = 2
            else:
                shade_idx = 1
            put_px(img, x, y, col(ramp, shade_idx))

    # Four inner radial oak divider walls
    dividers = [
        (9, 13, 17, 23, col("cedar", 4), col("wood", 2)),
        (18, 10, 20, 23, col("cedar", 4), col("wood", 2)),
        (29, 10, 27, 23, col("cedar", 3), col("wood", 1)),
        (38, 13, 30, 23, col("wood", 4), col("wood", 1)),
    ]
    for x0, y0, x1, y1, c_lit, c_shd in dividers:
        bline(img, x0, y0, x1, y1, c_lit)
        bline(img, x0 + 1, y0, x1 + 1, y1, c_shd)

    # Front oak arch molding along P0..P5
    bevel_top = [
        col("cedar", 5),
        col("cedar", 5),
        col("cedar", 4),
        col("cedar", 3),
        col("wood", 4),
    ]
    bevel_bot = [
        col("wood", 4),
        col("wood", 4),
        col("wood", 3),
        col("wood", 2),
        col("wood", 2),
    ]
    for i in range(5):
        bline(img, P[i][0], P[i][1], P[i + 1][0], P[i + 1][1], bevel_top[i])
        bline(img, P[i][0], P[i][1] + 1, P[i + 1][0], P[i + 1][1] + 1, bevel_bot[i])

    put_px(img, 3, 19, col("wood", 0))
    put_px(img, 44, 19, col("wood", 0))

    # Hub cradle beam uniting the 5 compartments above the single low foot
    fill_rect(img, 14, 23, 33, 24, col("wood", 3))
    hline(img, 15, 24, 23, col("cedar", 4))
    hline(img, 25, 32, 23, col("cedar", 3))
    put_px(img, 14, 23, col("wood", 0))
    put_px(img, 33, 23, col("wood", 0))

    # Single low sculpted oak foot (x=13..34, y=24..29)
    fill_rect(img, 13, 24, 34, 25, col("wood", 0))
    hline(img, 14, 23, 24, col("cedar", 4))
    hline(img, 24, 33, 24, col("cedar", 3))
    hline(img, 14, 22, 25, col("cedar", 5))
    hline(img, 23, 30, 25, col("cedar", 4))
    hline(img, 31, 33, 25, col("wood", 4))

    fill_rect(img, 13, 26, 34, 28, col("wood", 0))
    fill_rect(img, 14, 26, 23, 27, col("wood", 4))
    fill_rect(img, 24, 26, 33, 27, col("wood", 2))
    hline(img, 15, 21, 26, col("wood", 5))
    hline(img, 19, 28, 27, col("wood", 3))

    fill_rect(img, 13, 28, 18, 29, col("wood", 0))
    fill_rect(img, 14, 28, 17, 28, col("wood", 4))
    put_px(img, 14, 27, col("wood", 5))

    fill_rect(img, 29, 28, 34, 29, col("wood", 0))
    fill_rect(img, 30, 28, 33, 28, col("wood", 2))

    hline(img, 19, 28, 28, col("wood", 0))
    hline(img, 19, 28, 29, col("ink", 0))

    return img


def draw_quill_sculpture():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    # Opaque contact shadow beneath the broad stepped foot
    hline(img, 4, 22, 46, col("ink", 0))
    hline(img, 2, 24, 45, col("ink", 0))
    hline(img, 1, 25, 44, col("asphalt", 0))

    # Tier 1: Broad lower stepped foot (x=2..24, y=38..44)
    fill_rect(img, 2, 38, 24, 44, col("kuro", 0))
    fill_rect(img, 3, 39, 23, 40, col("kuro", 3))
    fill_rect(img, 3, 39, 9, 39, col("kuro", 4))
    hline(img, 3, 15, 40, col("kuro", 5))
    hline(img, 16, 23, 40, col("kuro", 4))
    put_px(img, 3, 40, col("kuro", 6))
    fill_rect(img, 3, 41, 16, 43, col("kuro", 2))
    fill_rect(img, 17, 41, 23, 43, col("kuro", 1))
    hline(img, 4, 11, 41, col("kuro", 3))
    vline(img, 3, 41, 43, col("kuro", 3))
    vline(img, 13, 41, 43, col("kuro", 1))

    # Tier 2: Second step of the broad stepped foot (x=4..22, y=34..39)
    fill_rect(img, 4, 34, 22, 38, col("kuro", 0))
    hline(img, 5, 22, 39, col("kuro", 1))
    fill_rect(img, 5, 35, 21, 36, col("kuro", 3))
    hline(img, 5, 14, 36, col("kuro", 5))
    hline(img, 15, 21, 36, col("kuro", 4))
    put_px(img, 5, 36, col("kuro", 6))
    fill_rect(img, 5, 37, 15, 38, col("kuro", 2))
    fill_rect(img, 16, 37, 21, 38, col("kuro", 1))
    vline(img, 5, 37, 38, col("kuro", 3))
    hline(img, 5, 21, 38, col("kuro", 0))

    # Tier 3: Square black stone inkwell main block (x=6..20, y=25..35)
    fill_rect(img, 6, 25, 20, 35, col("kuro", 0))
    hline(img, 7, 20, 35, col("kuro", 0))
    fill_rect(img, 7, 26, 19, 30, col("kuro", 4))
    fill_rect(img, 7, 26, 12, 27, col("kuro", 5))
    put_px(img, 7, 26, col("kuro", 6))
    put_px(img, 8, 26, col("kuro", 6))
    hline(img, 7, 14, 30, col("kuro", 5))
    hline(img, 15, 19, 30, col("kuro", 4))
    put_px(img, 7, 30, col("kuro", 6))

    fill_rect(img, 7, 31, 14, 34, col("kuro", 2))
    fill_rect(img, 15, 31, 19, 34, col("kuro", 1))
    vline(img, 7, 31, 34, col("kuro", 3))
    fill_rect(img, 9, 32, 17, 33, col("kuro", 1))
    fill_rect(img, 10, 33, 16, 33, col("kuro", 3))
    put_px(img, 12, 32, col("yellow", 3))
    put_px(img, 13, 32, col("yellow", 4))
    put_px(img, 12, 33, col("yellow", 2))
    put_px(img, 13, 33, col("yellow", 1))

    # Inkwell reservoir socket and sculpted brass collar on top plane
    fill_rect(img, 10, 27, 16, 29, col("kuro", 1))
    fill_rect(img, 11, 28, 15, 28, col("kuro", 0))
    put_px(img, 10, 28, col("yellow", 2))
    put_px(img, 16, 28, col("yellow", 1))
    hline(img, 11, 15, 27, col("yellow", 1))

    # Oversized diagonal brass quill with notched feather edge
    spine_pts = []
    steps = 260
    for i in range(steps + 1):
        t = i / steps
        arc = math.sin(math.pi * t)
        sx = 13.0 + 15.0 * t - 1.35 * arc
        sy = 28.2 - 26.2 * t - 0.75 * arc
        dt = 0.002
        t2 = min(1.0, t + dt)
        t1 = max(0.0, t - dt)
        dx = (15.0 * (t2 - t1)) - 1.35 * (math.sin(math.pi * t2) - math.sin(math.pi * t1))
        dy = (-26.2 * (t2 - t1)) - 0.75 * (math.sin(math.pi * t2) - math.sin(math.pi * t1))
        mag = math.hypot(dx, dy)
        tx, ty = dx / mag, dy / mag
        nx, ny = -ty, tx
        spine_pts.append((t, sx, sy, nx, ny))

    quill_pixels = {}
    for y in range(1, 29):
        for x in range(8, 31):
            px_c = x + 0.5
            py_c = y + 0.5
            best_dist_sq = 1e9
            best = None
            for t, sx, sy, nx, ny in spine_pts:
                ddx = px_c - sx
                ddy = py_c - sy
                dsq = ddx * ddx + ddy * ddy
                if dsq < best_dist_sq:
                    best_dist_sq = dsq
                    d_perp = ddx * nx + ddy * ny
                    best = (t, d_perp)

            t, d_perp = best
            if math.sqrt(best_dist_sq) > 8.0:
                continue

            if t < 0.20:
                w_ul = 1.55 + 0.25 * math.sin(t / 0.20 * math.pi)
                w_lr = 1.65 + 0.25 * math.sin(t / 0.20 * math.pi)
                barb = t
            else:
                u = (t - 0.20) / 0.80
                env = math.sin(math.pi * (u ** 0.72))
                tip_boost = 0.85 * max(0.0, 1.0 - abs(u - 0.92) / 0.10)
                w_ul = 1.2 + 4.35 * env + tip_boost * 0.4
                w_lr = 1.2 + 4.95 * env + tip_boost * 0.4
                if u > 0.96:
                    taper = (1.0 - u) / 0.04
                    w_ul *= max(0.35, taper)
                    w_lr *= max(0.35, taper)

                barb = u - 0.16 * abs(d_perp) / 5.0

                if d_perp > 0:
                    for nb, nw, depth_keep in ((0.30, 0.070, 1.25), (0.62, 0.068, 1.20)):
                        diff = abs(barb - nb)
                        if diff < nw:
                            w_lr = min(w_lr, depth_keep + (w_lr - depth_keep) * (diff / nw))
                else:
                    nb, nw, depth_keep = 0.47, 0.068, 1.25
                    diff = abs(barb - nb)
                    if diff < nw:
                        w_ul = min(w_ul, depth_keep + (w_ul - depth_keep) * (diff / nw))

            if -w_ul <= d_perp <= w_lr:
                quill_pixels[(x, y)] = (t, d_perp, w_ul, w_lr, barb)

    for (x, y), (t, d_perp, w_ul, w_lr, barb) in quill_pixels.items():
        is_outline = False
        for nx_p, ny_p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx_p, ny_p) not in quill_pixels:
                is_outline = True
                break

        if y >= 28 and 11 <= x <= 15:
            is_outline = False

        if is_outline:
            put_px(img, x, y, col("yellow", 0))
            continue

        if t < 0.20:
            if abs(d_perp) < 0.35 and 0.06 < t < 0.15:
                put_px(img, x, y, col("yellow", 0))
            elif d_perp < -0.2:
                put_px(img, x, y, col("yellow", 5))
            elif d_perp < 0.45:
                put_px(img, x, y, col("yellow", 3))
            else:
                put_px(img, x, y, col("yellow", 1))
            continue

        if -0.75 <= d_perp <= 0.15:
            put_px(img, x, y, col("yellow", 5))
            continue
        if 0.15 < d_perp <= 0.85:
            put_px(img, x, y, col("yellow", 2))
            continue

        barb_stripe = int(math.floor(barb * 26.0)) % 3

        if d_perp < -0.75:
            frac = abs(d_perp) / max(1.0, w_ul)
            if frac > 0.68 or barb_stripe == 0:
                put_px(img, x, y, col("yellow", 5))
            elif barb_stripe == 1:
                put_px(img, x, y, col("yellow", 4))
            else:
                put_px(img, x, y, col("yellow", 3))
        else:
            frac = d_perp / max(1.0, w_lr)
            if frac > 0.72:
                put_px(img, x, y, col("yellow", 1))
            elif barb_stripe == 0:
                put_px(img, x, y, col("yellow", 3))
            elif barb_stripe == 1:
                put_px(img, x, y, col("yellow", 2))
            else:
                put_px(img, x, y, col("yellow", 1))

    hline(img, 11, 13, 29, col("yellow", 3))
    hline(img, 14, 15, 29, col("yellow", 2))
    put_px(img, 11, 28, col("kuro", 6))

    return img


def draw_folio_satchel():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Opaque contact shadow under standing satchel sides and floor-spread front flap
    hline(img, 3, 28, 23, col("ink", 0))
    hline(img, 4, 27, 29, col("ink", 0))
    hline(img, 7, 24, 30, col("ink", 0))

    # Back upper chestnut leather wall and brass D-ring tabs behind mouth
    fill_rect(img, 5, 7, 26, 11, col("cha", 0))
    hline(img, 6, 17, 8, col("floorwood", 4))
    hline(img, 18, 25, 8, col("floorwood", 3))
    put_px(img, 7, 7, col("yellow", 4))
    put_px(img, 24, 7, col("yellow", 3))

    # Deep dark satchel interior cavity
    fill_rect(img, 5, 9, 26, 15, col("cha", 0))
    fill_rect(img, 6, 10, 25, 14, col("cha", 1))

    # Three tall blue-bound folios projecting above the gusseted sides
    folios = [
        (7, 12, 3, False),
        (13, 18, 1, False),
        (19, 24, 3, True),
    ]

    for idx, (x0, x1, yt, right_side) in enumerate(folios):
        fill_rect(img, x0, yt, x1, 15, col("navy", 0))

        back_c = col("blue", 3 if right_side else 4)
        front_c = col("blue", 4 if right_side else 5)
        page_hi = col("cream", 4 if right_side else 6)
        page_lo = col("cream", 3 if right_side else 4)

        hline(img, x0 + 1, x1 - 1, yt + 1, back_c)
        hline(img, x0 + 1, x1 - 1, yt + 2, page_hi)
        put_px(img, x1 - 1, yt + 2, page_lo)
        put_px(img, x0 + 1, yt + 2, col("blue", 4 if not right_side else 3))
        hline(img, x0 + 1, x1 - 1, yt + 3, front_c)
        put_px(img, x1 - 1, yt + 3, col("blue", 3))

        for y in range(yt + 4, 15):
            put_px(img, x0 + 1, y, col("blue", 3 if right_side else 4))
            for x in range(x0 + 2, x1 - 1):
                put_px(img, x, y, col("blue", 2 if right_side else 3))
            put_px(img, x1 - 1, y, col("blue", 1 if right_side else 2))

        band_y1 = yt + 5
        band_y2 = yt + 9
        hline(img, x0 + 1, x1 - 2, band_y1, col("yellow", 3 if right_side else 4))
        put_px(img, x1 - 1, band_y1, col("yellow", 2))
        if band_y2 < 14:
            hline(img, x0 + 1, x1 - 2, band_y2, col("yellow", 3 if right_side else 4))
            put_px(img, x1 - 1, band_y2, col("yellow", 2))
        if idx == 1:
            put_px(img, x0 + 2, yt + 7, col("yellow", 5))
            put_px(img, x0 + 3, yt + 7, col("yellow", 4))

    # Gusseted chestnut leather sides (left x=3..7, right x=24..28, y=9..22)
    fill_rect(img, 3, 10, 7, 22, col("cha", 0))
    put_px(img, 4, 9, col("cha", 0))
    put_px(img, 5, 9, col("cha", 0))
    put_px(img, 4, 10, col("floorwood", 5))
    put_px(img, 5, 10, col("floorwood", 2))
    put_px(img, 6, 10, col("cha", 1))
    put_px(img, 4, 11, col("floorwood", 5))
    put_px(img, 5, 11, col("cha", 1))
    put_px(img, 6, 11, col("floorwood", 4))
    put_px(img, 4, 12, col("floorwood", 4))
    put_px(img, 5, 12, col("floorwood", 1))
    put_px(img, 6, 12, col("floorwood", 4))
    vline(img, 4, 13, 21, col("floorwood", 4))
    vline(img, 5, 13, 21, col("floorwood", 1))
    vline(img, 6, 13, 21, col("floorwood", 3))
    put_px(img, 4, 13, col("floorwood", 5))
    put_px(img, 4, 14, col("floorwood", 5))

    fill_rect(img, 24, 10, 28, 22, col("cha", 0))
    put_px(img, 26, 9, col("cha", 0))
    put_px(img, 27, 9, col("cha", 0))
    put_px(img, 25, 10, col("cha", 1))
    put_px(img, 26, 10, col("floorwood", 2))
    put_px(img, 27, 10, col("floorwood", 3))
    put_px(img, 25, 11, col("floorwood", 3))
    put_px(img, 26, 11, col("cha", 1))
    put_px(img, 27, 11, col("floorwood", 2))
    put_px(img, 25, 12, col("floorwood", 2))
    put_px(img, 26, 12, col("floorwood", 0))
    put_px(img, 27, 12, col("floorwood", 2))
    vline(img, 25, 13, 21, col("floorwood", 2))
    vline(img, 26, 13, 21, col("cha", 1))
    vline(img, 27, 13, 21, col("floorwood", 1))

    # Standing front retaining wall of the chestnut satchel (x=7..24, y=14..21)
    hline(img, 7, 24, 13, col("cha", 0))
    hline(img, 7, 15, 14, col("floorwood", 5))
    hline(img, 16, 21, 14, col("floorwood", 4))
    hline(img, 22, 24, 14, col("floorwood", 3))
    fill_rect(img, 7, 15, 15, 20, col("floorwood", 3))
    fill_rect(img, 16, 15, 21, 20, col("floorwood", 2))
    fill_rect(img, 22, 15, 24, 20, col("floorwood", 1))
    vline(img, 7, 15, 21, col("floorwood", 1))
    vline(img, 24, 15, 21, col("cha", 1))

    for bx in (9, 20):
        fill_rect(img, bx, 16, bx + 2, 19, col("yellow", 0))
        put_px(img, bx, 17, col("yellow", 4))
        put_px(img, bx + 1, 17, col("yellow", 3))
        put_px(img, bx, 18, col("yellow", 3))
        put_px(img, bx + 1, 18, col("cha", 1))

    # Broad unfolded chestnut flap spread onto the floor (x=4..27, y=21..29)
    hline(img, 5, 26, 21, col("floorwood", 0))
    put_px(img, 4, 21, col("cha", 0))
    put_px(img, 27, 21, col("cha", 0))

    flap_rows = [
        (22, 4, 27),
        (23, 4, 27),
        (24, 4, 27),
        (25, 4, 27),
        (26, 4, 27),
        (27, 5, 26),
        (28, 6, 25),
    ]
    for y, lx, rx in flap_rows:
        hline(img, lx, rx, y, col("cha", 0))
        if y < 28:
            for x in range(lx + 1, rx):
                if x < 14 and y < 25:
                    c_flap = col("floorwood", 4)
                elif x < 20 and y < 27:
                    c_flap = col("floorwood", 3)
                else:
                    c_flap = col("floorwood", 2)
                put_px(img, x, y, c_flap)

    hline(img, 6, 13, 22, col("floorwood", 5))
    hline(img, 6, 11, 23, col("floorwood", 5))
    for x in range(6, 25, 2):
        put_px(img, x, 26, col("floorwood", 4 if x < 16 else 3))
    hline(img, 6, 17, 27, col("floorwood", 2))
    hline(img, 18, 25, 27, col("floorwood", 1))

    for sx in (9, 20):
        fill_rect(img, sx, 22, sx + 2, 29, col("cha", 0))
        for y in range(22, 27):
            put_px(img, sx + 1, y, col("floorwood", 4 if sx < 15 else 3))
        put_px(img, sx + 1, 27, col("yellow", 5))
        put_px(img, sx + 1, 28, col("yellow", 3))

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
                        f"{sprite_id}: illegal color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely blank")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Missing output directory argument in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-fan-bookcase", (48, 32), draw_fan_bookcase()),
        ("fa-library-quill-sculpture", (32, 48), draw_quill_sculpture()),
        ("fa-library-folio-satchel", (32, 32), draw_folio_satchel()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()