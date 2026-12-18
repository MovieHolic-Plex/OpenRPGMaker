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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(h):
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def c(ramp, idx):
    return hex_to_rgba(PALETTE[ramp][idx])


def put_px(img, x, y, rgba):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def draw_line_px(img, x0, y0, x1, y1, rgba, clip_mask=None):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        if clip_mask is None or (x, y) in clip_mask:
            put_px(img, x, y, rgba)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def mask_ellipse(w, h, cx, cy, rx, ry):
    pts = set()
    x_min = max(0, int(math.floor(cx - rx - 1)))
    x_max = min(w - 1, int(math.ceil(cx + rx + 1)))
    y_min = max(0, int(math.floor(cy - ry - 1)))
    y_max = min(h - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            val = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if val <= 1.0:
                pts.add((x, y))
    return pts


def mask_poly(w, h, vertices):
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    d.polygon(vertices, fill=255)
    pts = set()
    px = m.load()
    for y in range(h):
        for x in range(w):
            if px[x, y] > 0:
                pts.add((x, y))
    return pts


def boundary_of(mask):
    out = set()
    for x, y in mask:
        if (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        ):
            out.add((x, y))
    return out


def eval_cubic_bezier(p0, p1, p2, p3, t):
    u = 1.0 - t
    x = (u**3) * p0[0] + 3 * (u**2) * t * p1[0] + 3 * u * (t**2) * p2[0] + (t**3) * p3[0]
    y = (u**3) * p0[1] + 3 * (u**2) * t * p1[1] + 3 * u * (t**2) * p2[1] + (t**3) * p3[1]
    return (x, y)


def build_calla_reading_lamp():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Contact shadow under the two spreading floor base leaves
    shadow = (
        mask_ellipse(w, h, 9.5, 42.2, 7.6, 2.5)
        | mask_ellipse(w, h, 19.8, 43.0, 8.6, 2.7)
        | mask_ellipse(w, h, 14.0, 41.8, 5.5, 3.0)
    )
    sh_bound = boundary_of(shadow)
    for x, y in shadow:
        put_px(img, x, y, c("kuro", 1) if (x, y) in sh_bound else c("kuro", 0))

    # 2. Left pointed bronze floor leaf (3/4 top blade + front edge bevel)
    left_cols = {
        2: (40, 40, 40),
        3: (39, 40, 41),
        4: (38, 40, 41),
        5: (37, 40, 42),
        6: (36, 40, 42),
        7: (36, 40, 42),
        8: (35, 40, 42),
        9: (35, 40, 42),
        10: (35, 40, 42),
        11: (36, 39, 41),
        12: (36, 39, 41),
        13: (37, 39, 41),
        14: (37, 39, 40),
    }
    left_leaf = set()
    for x, (yt, _, yb) in left_cols.items():
        for y in range(yt, yb + 1):
            left_leaf.add((x, y))
    left_bound = boundary_of(left_leaf)
    for x, y in left_leaf:
        if (x, y) in left_bound:
            put_px(img, x, y, c("cha", 0))
        else:
            yt, ys, yb = left_cols[x]
            if y > ys:
                put_px(img, x, y, c("cha", 2))
            elif y <= yt + 2:
                put_px(img, x, y, c("cha", 7) if 7 <= x <= 10 and y == yt + 1 else c("cha", 6))
            else:
                put_px(img, x, y, c("cha", 5) if x < 10 else c("cha", 4))
    draw_line_px(img, 4, 40, 12, 38, c("cha", 3), clip_mask=left_leaf - left_bound)

    # 3. Right pointed bronze floor leaf (slightly forward in 3/4 space)
    right_cols = {
        14: (38, 41, 42),
        15: (37, 41, 43),
        16: (37, 42, 43),
        17: (36, 42, 44),
        18: (36, 42, 44),
        19: (36, 43, 44),
        20: (36, 43, 44),
        21: (37, 43, 44),
        22: (37, 43, 44),
        23: (37, 43, 44),
        24: (38, 42, 44),
        25: (38, 42, 43),
        26: (39, 42, 43),
        27: (40, 42, 43),
        28: (41, 42, 43),
        29: (42, 42, 42),
    }
    right_leaf = set()
    for x, (yt, _, yb) in right_cols.items():
        for y in range(yt, yb + 1):
            right_leaf.add((x, y))
    right_bound = boundary_of(right_leaf)
    for x, y in right_leaf:
        if (x, y) in right_bound:
            put_px(img, x, y, c("cha", 0))
        else:
            yt, ys, yb = right_cols[x]
            if y > ys:
                put_px(img, x, y, c("cha", 1) if x > 21 else c("cha", 2))
            elif y <= yt + 2:
                put_px(img, x, y, c("cha", 6) if x <= 21 else c("cha", 5))
            else:
                put_px(img, x, y, c("cha", 5) if x <= 19 else c("cha", 4))
    draw_line_px(img, 15, 39, 27, 42, c("cha", 3), clip_mask=right_leaf - right_bound)
    put_px(img, 17, 37, c("cha", 7))
    put_px(img, 18, 37, c("cha", 7))

    # Central bronze stem collar/hub
    hub = set()
    for y in range(36, 42):
        xl, xr = (12, 15) if y in (36, 41) else (11, 16)
        for x in range(xl, xr + 1):
            hub.add((x, y))
    hub_bound = boundary_of(hub)
    for x, y in hub:
        if (x, y) in hub_bound:
            put_px(img, x, y, c("cha", 0))
        elif y == 37:
            put_px(img, x, y, c("cha", 7) if x <= 13 else c("cha", 5))
        else:
            sh = 6 if x == 12 else (5 if x == 13 else (4 if x == 14 else 2))
            put_px(img, x, y, c("cha", sh))

    # 4. Broad ivory calla shade + golden light inside
    hood_dome = mask_ellipse(w, h, 18.5, 13.5, 6.8, 5.2)
    left_curl = mask_ellipse(w, h, 14.8, 18.2, 3.8, 5.2)
    throat_cone = mask_poly(
        w,
        h,
        [
            (15, 8),
            (21, 9),
            (26, 15),
            (29, 21),
            (26, 23),
            (21, 25),
            (16, 25),
            (13, 22),
            (12, 15),
        ],
    )
    spathe = hood_dome | left_curl | throat_cone
    spathe_bound = boundary_of(spathe)
    spathe_inner = spathe - spathe_bound

    def mouth_coords(x, y):
        u = (x - 20.4) * 0.88 + (y - 20.0) * 0.47
        v = -(x - 20.4) * 0.47 + (y - 20.0) * 0.88
        return u, v

    for x, y in spathe:
        if (x, y) in spathe_bound:
            put_px(img, x, y, c("cream", 0))
            continue
        u, v = mouth_coords(x, y)
        mouth_norm = (u / 5.7) ** 2 + (v / 3.7) ** 2
        if mouth_norm <= 1.0 and v >= -2.9:
            # Illuminated inner funnel of the calla spathe
            dist_bulb = math.hypot(x - 19.8, y - 18.6)
            if dist_bulb < 3.6:
                put_px(img, x, y, c("cream", 6))
            elif dist_bulb < 5.0:
                put_px(img, x, y, c("cream", 5))
            else:
                put_px(img, x, y, c("cream", 4))
        elif v > 2.4:
            # Rolled lower lip and pointed right petal tip
            put_px(img, x, y, c("cream", 5) if x < 24 else c("cream", 4))
        else:
            # Broad 3/4 top hood dome and left curled wing
            light_score = (x - 15.0) * 0.65 + (y - 11.0) * 0.75
            if light_score < 1.8:
                put_px(img, x, y, c("cream", 6))
            elif light_score < 5.2:
                put_px(img, x, y, c("cream", 5))
            elif light_score < 8.5:
                put_px(img, x, y, c("cream", 4))
            else:
                put_px(img, x, y, c("cream", 3))

    # Golden glowing spadix / bulb tucked under the overhanging hood
    bulb = set()
    for y in range(15, 23):
        for x in range(16, 24):
            u, v = mouth_coords(x, y)
            # Angled spadix axis
            su = (x - 19.7) * 0.72 + (y - 18.4) * 0.69
            sv = -(x - 19.7) * 0.69 + (y - 18.4) * 0.72
            if (su / 3.1) ** 2 + (sv / 2.3) ** 2 <= 1.0 and v >= -2.7 and (x, y) in spathe_inner:
                bulb.add((x, y))

    # Warm golden bounce on inner ivory petal around the spadix
    for x, y in spathe_inner - bulb:
        u, v = mouth_coords(x, y)
        if (u / 5.7) ** 2 + (v / 3.7) ** 2 <= 1.0 and v >= -2.7:
            d_b = math.hypot(x - 19.8, y - 18.6)
            if d_b <= 4.1:
                put_px(img, x, y, c("orange", 5))

    bulb_bound = boundary_of(bulb)
    for x, y in bulb:
        d_core = math.hypot(x - 19.8, y - 18.5)
        if (x, y) in bulb_bound:
            put_px(img, x, y, c("yellow", 0) if y >= 19 or x >= 21 else c("yellow", 1))
        elif d_core <= 1.45:
            put_px(img, x, y, c("yellow", 5))
        elif d_core <= 2.2:
            put_px(img, x, y, c("yellow", 4))
        else:
            put_px(img, x, y, c("orange", 4))

    # Overhanging curled hood arch & spiral petal wrap crease
    overhang_pts = [
        (14, 22),
        (14, 20),
        (15, 18),
        (16, 17),
        (17, 16),
        (18, 16),
        (19, 16),
        (20, 16),
        (21, 16),
        (22, 16),
        (23, 17),
        (24, 18),
    ]
    for ox, oy in overhang_pts:
        if (ox, oy) in spathe_inner:
            put_px(img, ox, oy, c("cream", 0) if 16 <= ox <= 22 else c("cream", 1))
            if (ox, oy - 1) in spathe_inner:
                put_px(img, ox, oy - 1, c("cream", 4) if ox > 19 else c("cream", 5))

    # Spiral wrap crease on upper-left hood showing the petal curling around
    for sx, sy in [(17, 11), (16, 12), (15, 14), (14, 16), (14, 18)]:
        if (sx, sy) in spathe_inner:
            put_px(img, sx, sy, c("cream", 2))
    # Bright rolled lower lip highlight
    for lx, ly in [(17, 24), (18, 24), (19, 24), (20, 24), (21, 24), (25, 22), (26, 21), (27, 21)]:
        if (lx, ly) in spathe_inner:
            put_px(img, lx, ly, c("cream", 6))

    # 5. Bent green stem + calyx clasping top-back of the calla shade
    stem_samples = []
    for i in range(90):
        t = i / 89.0
        bx, by = eval_cubic_bezier((13.5, 37.0), (8.5, 32.0), (5.0, 23.0), (6.0, 14.5), t)
        rad = 2.25 - 0.25 * t
        stem_samples.append((bx, by, rad))
    for i in range(70):
        t = i / 69.0
        bx, by = eval_cubic_bezier((6.0, 14.5), (6.8, 6.0), (13.5, 3.8), (17.8, 8.8), t)
        rad = 2.0 + 0.65 * (t**2)
        stem_samples.append((bx, by, rad))

    stem_mask = set()
    stem_closest = {}
    for y in range(2, 40):
        for x in range(2, 24):
            best_d = 999.0
            best_pt = None
            for bx, by, rad in stem_samples:
                d = math.hypot(x - bx, y - by)
                if d <= rad and d < best_d:
                    best_d = d
                    best_pt = (bx, by, rad)
            if best_pt is not None:
                stem_mask.add((x, y))
                stem_closest[(x, y)] = best_pt

    # Add green calyx cup & sepal tips onto stem mask
    calyx = mask_ellipse(w, h, 18.2, 9.4, 3.0, 2.5) | {(16, 12), (17, 12), (21, 10), (21, 11)}
    for px_pt in calyx:
        stem_mask.add(px_pt)
        if px_pt not in stem_closest:
            stem_closest[px_pt] = (18.2, 9.4, 3.0)

    stem_bound = boundary_of(stem_mask)
    for x, y in stem_mask:
        if (x, y) in stem_bound:
            put_px(img, x, y, c("foliage", 0))
        else:
            bx, by, _ = stem_closest[(x, y)]
            offset = (x - bx) + (y - by)
            if offset < -0.55:
                put_px(img, x, y, c("foliage", 6) if y < 18 else c("foliage", 5))
            elif offset < 0.35:
                put_px(img, x, y, c("foliage", 4))
            elif offset < 1.15:
                put_px(img, x, y, c("foliage", 3))
            else:
                put_px(img, x, y, c("foliage", 2))

    return img


def build_oak_leaf_letter_sled():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Contact shadow beneath sled runners and belly
    shadow = set()
    for x in range(7, 42):
        for y in range(26, 30):
            if (x in (7, 8, 40, 41) and y in (26, 29)):
                continue
            shadow.add((x, y))
    shadow |= mask_ellipse(w, h, 39.5, 19.5, 4.5, 1.6)
    sh_bound = boundary_of(shadow)
    for x, y in shadow:
        put_px(img, x, y, c("kuro", 1) if (x, y) in sh_bound else c("kuro", 0))

    # 2. Two pale runners (visible clearly beneath the upturned nose & sinuses)
    # Far pale runner (peeking under upper-right edge of the lifted nose)
    far_runner_cols = {
        35: (14, 16),
        36: (14, 16),
        37: (14, 16),
        38: (13, 16),
        39: (13, 16),
        40: (14, 16),
        41: (13, 16),
        42: (12, 15),
        43: (11, 14),
        44: (10, 13),
        45: (9, 12),
    }
    far_runner = set()
    for x, (yt, yb) in far_runner_cols.items():
        for y in range(yt, yb + 1):
            far_runner.add((x, y))
    far_bound = boundary_of(far_runner)
    for x, y in far_runner:
        if (x, y) in far_bound:
            put_px(img, x, y, c("stone", 0))
        else:
            put_px(img, x, y, c("stone", 6) if x >= 41 else c("stone", 5))
    # Ensure bright pale core along curled tip of far runner
    for fx, fy in [(42, 13), (43, 12), (44, 11), (44, 12)]:
        put_px(img, fx, fy, c("stone", 6))

    # Near pale runner (gliding below front sinuses and curling up beneath the nose)
    near_runner_cols = {}
    for x in range(9, 37):
        near_runner_cols[x] = (25, 27)
    near_runner_cols.update(
        {
            36: (24, 27),
            37: (23, 26),
            38: (22, 25),
            39: (21, 24),
            40: (19, 23),
            41: (18, 21),
            42: (16, 19),
            43: (15, 18),
        }
    )
    near_runner = set()
    for x, (yt, yb) in near_runner_cols.items():
        for y in range(yt, yb + 1):
            near_runner.add((x, y))
    # Runner struts linking near runner up to sled underside
    for sx in (15, 16):
        for sy in range(20, 26):
            near_runner.add((sx, sy))
    for sx in (35, 36):
        for sy in range(18, 25):
            near_runner.add((sx, sy))

    near_bound = boundary_of(near_runner)
    for x, y in near_runner:
        if (x, y) in near_bound:
            put_px(img, x, y, c("stone", 0))
        elif x in (15, 16, 35, 36) and y < 24:
            put_px(img, x, y, c("stone", 4))
        else:
            put_px(img, x, y, c("stone", 6) if x >= 37 else c("stone", 5))
    for nx, ny in [(39, 22), (40, 21), (41, 19), (42, 17), (42, 18)]:
        put_px(img, nx, ny, c("stone", 6))

    # 3. Russet oak-leaf sled body with 3 pairs of deep lobes, stem tail & upturned nose
    leaf_cols = {
        2: (15, 16, 17),
        3: (14, 16, 17),
        4: (14, 15, 16),
        5: (13, 15, 16),
        6: (13, 15, 17),
        7: (11, 17, 19),
        8: (9, 19, 21),
        9: (7, 20, 23),
        10: (6, 21, 24),
        11: (5, 22, 25),
        12: (5, 22, 25),
        13: (6, 21, 24),
        14: (8, 20, 22),
        15: (9, 18, 20),
        16: (10, 17, 19),
        17: (9, 18, 20),
        18: (7, 20, 23),
        19: (5, 21, 24),
        20: (4, 22, 25),
        21: (3, 22, 25),
        22: (3, 22, 25),
        23: (4, 22, 25),
        24: (5, 21, 24),
        25: (7, 20, 23),
        26: (9, 18, 20),
        27: (10, 17, 19),
        28: (9, 18, 20),
        29: (7, 20, 22),
        30: (6, 21, 24),
        31: (5, 21, 24),
        32: (5, 21, 24),
        33: (6, 20, 23),
        34: (8, 18, 21),
        35: (9, 16, 19),
        36: (8, 14, 17),
        37: (6, 13, 16),
        38: (5, 11, 14),
        39: (4, 10, 13),
        40: (4, 9, 12),
        41: (5, 8, 10),
        42: (6, 7, 9),
    }
    leaf_mask = set()
    for x, (ybk, _, yfb) in leaf_cols.items():
        for y in range(ybk, yfb + 1):
            leaf_mask.add((x, y))

    leaf_bound = boundary_of(leaf_mask)
    leaf_inner = leaf_mask - leaf_bound
    for x, y in leaf_mask:
        if (x, y) in leaf_bound:
            put_px(img, x, y, c("brick", 0))
            continue
        ybk, yft, yfb = leaf_cols[x]
        if x <= 6:
            put_px(img, x, y, c("brick", 5) if y <= ybk + 1 else c("brick", 2))
        elif y > yft:
            # 3/4 thick front/underside face of oak lobes and upturned prow
            put_px(img, x, y, c("brick", 1) if (y == yfb - 1 or x >= 36) else c("brick", 2))
        elif y == yft:
            # Rim bevel separating top plane from front thickness
            put_px(img, x, y, c("brick", 5) if x < 34 else c("brick", 4))
        else:
            # Broad top plane of the oak leaf sled
            if x >= 36 and y <= ybk + 3:
                put_px(img, x, y, c("brick", 6))
            elif y <= ybk + 2 and (9 <= x <= 13 or 19 <= x <= 23 or 30 <= x <= 32):
                put_px(img, x, y, c("brick", 6))
            elif y <= 11:
                put_px(img, x, y, c("brick", 5))
            elif y <= 17:
                put_px(img, x, y, c("brick", 4))
            else:
                put_px(img, x, y, c("brick", 4) if x < 24 else c("brick", 3))

    # Oak leaf midrib and branching lateral lobe veins
    draw_line_px(img, 7, 14, 34, 14, c("brick", 2), clip_mask=leaf_inner)
    draw_line_px(img, 34, 14, 40, 7, c("brick", 3), clip_mask=leaf_inner)
    veins = [
        (9, 13, 11, 7),
        (9, 15, 11, 21),
        (19, 13, 21, 5),
        (19, 15, 21, 21),
        (29, 13, 31, 6),
        (29, 15, 31, 20),
    ]
    for vx0, vy0, vx1, vy1 in veins:
        draw_line_px(img, vx0, vy0, vx1, vy1, c("brick", 3), clip_mask=leaf_inner)

    # 4. One cream envelope resting on the leaf bed (3/4 top plane + 2px front thickness)
    env_mask = set()
    for x in range(12, 32):
        for y in range(10, 19):
            env_mask.add((x, y))
    env_bound = boundary_of(env_mask)
    for x, y in env_mask:
        if (x, y) in env_bound:
            put_px(img, x, y, c("cream", 0))
        elif y == 17:
            # Front edge thickness of the letter packet
            put_px(img, x, y, c("cream", 3) if x < 22 else c("cream", 2))
        else:
            # Top face of the cream envelope
            if x <= 17 and y <= 13:
                put_px(img, x, y, c("cream", 6))
            elif x >= 27 and y >= 14:
                put_px(img, x, y, c("cream", 4))
            else:
                put_px(img, x, y, c("cream", 5))

    # Envelope diagonal flap seams and bottom fold creases (visible on both sides of strap)
    for fx, fy in [(13, 16), (15, 15), (17, 14), (30, 16), (28, 15), (26, 14)]:
        put_px(img, fx, fy, c("cream", 3))
    for fx, fy in [(13, 11), (15, 12), (17, 13), (18, 14), (30, 11), (28, 12), (26, 13), (25, 14)]:
        put_px(img, fx, fy, c("cream", 2))
        if fy - 1 >= 11:
            put_px(img, fx, fy - 1, c("cream", 6))

    # 5. Wide green strap cinching across the envelope and sled width
    strap_mask = set()
    for x in range(19, 25):
        for y in range(4, 26):
            strap_mask.add((x, y))
    strap_bound = boundary_of(strap_mask)
    for x, y in strap_mask:
        if (x, y) in strap_bound:
            put_px(img, x, y, c("green", 0))
        elif y in (17, 18):
            # Vertical step down front edge of the envelope
            put_px(img, x, y, c("green", 2) if x <= 21 else c("green", 1))
        elif y >= 23:
            # Front wrap over the lower oak lobe rim
            put_px(img, x, y, c("green", 2) if x <= 21 else c("green", 1))
        elif 9 <= y <= 16:
            # Raised strap top plane crossing the envelope
            if x == 20:
                put_px(img, x, y, c("green", 5))
            elif x in (21, 22):
                put_px(img, x, y, c("green", 5) if y in (10, 11, 16) else c("green", 4))
            else:
                put_px(img, x, y, c("green", 3))
        else:
            # Strap crossing the back and front leaf deck planes
            if x == 20:
                put_px(img, x, y, c("green", 4))
            elif x in (21, 22):
                put_px(img, x, y, c("green", 4) if y < 20 else c("green", 3))
            else:
                put_px(img, x, y, c("green", 2))

    return img


def build_lily_valet_chair():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Floor contact shadow
    shadow = (
        mask_ellipse(w, h, 15.5, 42.2, 10.2, 3.4)
        | mask_ellipse(w, h, 7.0, 44.5, 3.0, 1.6)
        | mask_ellipse(w, h, 24.0, 44.5, 3.0, 1.6)
    )
    sh_bound = boundary_of(shadow)
    for x, y in shadow:
        put_px(img, x, y, c("kuro", 1) if (x, y) in sh_bound else c("kuro", 0))

    # 2. Rear ivory legs & cross-stretcher bar
    back_frame = set()
    for y in range(35, 42):
        for x in (10, 11, 12, 19, 20, 21):
            back_frame.add((x, y))
    for x in range(8, 24):
        for y in (38, 39, 40):
            back_frame.add((x, y))
    bf_bound = boundary_of(back_frame)
    for x, y in back_frame:
        if (x, y) in bf_bound:
            put_px(img, x, y, c("cream", 0))
        elif y == 39 and 12 < x < 19:
            put_px(img, x, y, c("cream", 4) if x < 16 else c("cream", 3))
        else:
            put_px(img, x, y, c("cream", 3) if x < 16 else c("cream", 2))

    # 3. Backrest uprights (outer stiles + central splat with airy open cutouts)
    backrest = set()
    for y in range(16, 27):
        for x in range(8, 12):
            backrest.add((x, y))
        for x in range(20, 24):
            backrest.add((x, y))
        splat_xl, splat_xr = (13, 18) if y in (16, 17, 25, 26) else (14, 17)
        for x in range(splat_xl, splat_xr + 1):
            backrest.add((x, y))
    br_bound = boundary_of(backrest)
    for x, y in backrest:
        if (x, y) in br_bound:
            put_px(img, x, y, c("cream", 0))
        elif x < 12:
            put_px(img, x, y, c("cream", 5) if x == 9 else c("cream", 4))
        elif x > 19:
            put_px(img, x, y, c("cream", 4) if x == 21 else c("cream", 2))
        else:
            put_px(img, x, y, c("cream", 5) if x <= 15 else c("cream", 3))

    # 4. Broad shoulder-shaped coat-hanger arms (28px wide span above backrest)
    shoulder_profile = {
        0: (12, 14, 16),
        1: (12, 14, 16),
        2: (12, 14, 16),
        3: (12, 14, 17),
        4: (13, 15, 17),
        5: (13, 15, 17),
        6: (13, 15, 18),
        7: (14, 16, 18),
        8: (14, 16, 19),
        9: (14, 17, 19),
        10: (15, 17, 20),
        11: (15, 18, 20),
        12: (16, 18, 20),
        13: (17, 18, 19),
    }
    shoulders = set()
    sh_cols = {}
    for dx, bounds in shoulder_profile.items():
        xl = 15 - dx
        xr = 16 + dx
        sh_cols[xl] = bounds
        sh_cols[xr] = bounds
        for y in range(bounds[0], bounds[2] + 1):
            shoulders.add((xl, y))
            shoulders.add((xr, y))

    sh_arm_bound = boundary_of(shoulders)
    for x, y in shoulders:
        if (x, y) in sh_arm_bound:
            put_px(img, x, y, c("cream", 0))
        else:
            yt, yr, yb = sh_cols[x]
            if y <= yr:
                # 3/4 top bevel plane of hanger shoulders
                put_px(img, x, y, c("cream", 6) if x <= 16 else c("cream", 5))
            else:
                # Front sculpted face of hanger shoulders
                if x < 12:
                    put_px(img, x, y, c("cream", 4))
                elif x < 20:
                    put_px(img, x, y, c("cream", 4) if y == yr + 1 else c("cream", 3))
                else:
                    put_px(img, x, y, c("cream", 3) if y == yr + 1 else c("cream", 2))

    # 5. Tall central lily bud rising from top center of the backrest + green sepal calyx
    bud_rows = {
        2: (15, 16),
        3: (14, 17),
        4: (13, 18),
        5: (12, 19),
        6: (12, 19),
        7: (12, 19),
        8: (12, 19),
        9: (13, 18),
        10: (13, 18),
        11: (14, 17),
    }
    bud_mask = set()
    for y, (xl, xr) in bud_rows.items():
        for x in range(xl, xr + 1):
            bud_mask.add((x, y))
    bud_bound = boundary_of(bud_mask)
    for x, y in bud_mask:
        if (x, y) in bud_bound:
            put_px(img, x, y, c("kinari", 0))
        else:
            # Furled overlapping lily bud petals with top-left illumination
            if x == 14 and 5 <= y <= 8:
                put_px(img, x, y, c("kinari", 2))
            elif x == 17 and 5 <= y <= 8:
                put_px(img, x, y, c("kinari", 1))
            elif x <= 15:
                put_px(img, x, y, c("kinari", 5))
            elif x == 16:
                put_px(img, x, y, c("kinari", 4))
            else:
                put_px(img, x, y, c("kinari", 3))

    # Green sepal calyx cradling the base of the tall lily bud
    calyx_pts = {
        (12, 9),
        (12, 10),
        (12, 11),
        (13, 10),
        (13, 11),
        (13, 12),
        (14, 11),
        (14, 12),
        (14, 13),
        (15, 10),
        (15, 11),
        (15, 12),
        (15, 13),
        (16, 10),
        (16, 11),
        (16, 12),
        (16, 13),
        (17, 11),
        (17, 12),
        (17, 13),
        (18, 10),
        (18, 11),
        (18, 12),
        (19, 9),
        (19, 10),
        (19, 11),
    }
    cx_bound = boundary_of(calyx_pts)
    for x, y in calyx_pts:
        if (x, y) in cx_bound:
            put_px(img, x, y, c("foliage", 0))
        elif x <= 14:
            put_px(img, x, y, c("foliage", 5))
        elif x <= 16:
            put_px(img, x, y, c("foliage", 4))
        else:
            put_px(img, x, y, c("foliage", 2))

    # 6. Ivory front seat apron
    apron = set()
    for x in range(8, 24):
        yb = 37 if 14 <= x <= 17 else 36
        for y in range(33, yb + 1):
            apron.add((x, y))
    ap_bound = boundary_of(apron)
    for x, y in apron:
        if (x, y) in ap_bound:
            put_px(img, x, y, c("cream", 0))
        else:
            put_px(img, x, y, c("cream", 5) if x < 14 else (c("cream", 4) if x < 19 else c("cream", 3)))

    # 7. Upholstered green seat (deep 3/4 top cushion plane + plump front face)
    seat_rows = {
        25: (9, 22),
        26: (8, 23),
        27: (8, 23),
        28: (7, 24),
        29: (7, 24),
        30: (6, 25),
        31: (6, 25),
        32: (6, 25),
        33: (7, 24),
        34: (8, 23),
    }
    seat_mask = set()
    for y, (xl, xr) in seat_rows.items():
        for x in range(xl, xr + 1):
            seat_mask.add((x, y))
    seat_bound = boundary_of(seat_mask)
    for x, y in seat_mask:
        if (x, y) in seat_bound:
            put_px(img, x, y, c("green", 0))
        elif y >= 32:
            # Front vertical cushion face
            put_px(img, x, y, c("green", 2) if x < 17 else c("green", 1))
        elif y == 31:
            # Front roll edge separating top plane from front face
            put_px(img, x, y, c("green", 5) if x < 13 else (c("green", 4) if x < 20 else c("green", 3)))
        else:
            # Broad 3/4 top plane of green seat
            if x <= 13 and y <= 27:
                put_px(img, x, y, c("green", 5))
            elif x >= 21 or (x >= 19 and y == 26):
                put_px(img, x, y, c("green", 3))
            else:
                put_px(img, x, y, c("green", 4))

    # Subtle upholstered button tufts on the top cushion plane
    put_px(img, 12, 28, c("green", 2))
    put_px(img, 12, 29, c("green", 5))
    put_px(img, 19, 28, c("green", 2))
    put_px(img, 19, 29, c("green", 4))

    # 8. Curved ivory front cabriole legs
    left_leg_rows = {
        32: (6, 8),
        33: (5, 9),
        34: (5, 9),
        35: (5, 9),
        36: (5, 9),
        37: (6, 9),
        38: (6, 9),
        39: (6, 9),
        40: (6, 9),
        41: (6, 9),
        42: (6, 9),
        43: (5, 9),
        44: (5, 9),
        45: (6, 8),
    }
    for side in ("left", "right"):
        leg = set()
        row_bounds = {}
        for y, (xl, xr) in left_leg_rows.items():
            if side == "left":
                b = (xl, xr)
            else:
                b = (31 - xr, 31 - xl)
            row_bounds[y] = b
            for x in range(b[0], b[1] + 1):
                leg.add((x, y))
        leg_bound = boundary_of(leg)
        for x, y in leg:
            if (x, y) in leg_bound:
                put_px(img, x, y, c("cream", 0))
            else:
                xl, xr = row_bounds[y]
                rel = x - (xl + 1)
                if side == "left":
                    shades = [6, 5, 3] if (xr - xl >= 4) else [5, 4]
                else:
                    shades = [5, 3, 2] if (xr - xl >= 4) else [4, 2]
                put_px(img, x, y, c("cream", shades[min(rel, len(shades) - 1)]))

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x = idx % expected_size[0]
                y = idx // expected_size[0]
                raise ValueError(
                    f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Output directory argument sys.argv[1] is required.")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-elven-calla-reading-lamp", (32, 48), build_calla_reading_lamp()),
        ("fa-elven-oak-leaf-letter-sled", (48, 32), build_oak_leaf_letter_sled()),
        ("fa-elven-lily-valet-chair", (32, 48), build_lily_valet_chair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()