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
    "coolwhite": ["#5c6480", "#8088a0", "#a4acbe", "#c4cad6", "#dde2e8", "#eef2e2"[0:5] + "2"],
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
PALETTE_HEX["coolwhite"][-1] = "#eef2f2"


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PALETTE = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {rgb for cols in PALETTE.values() for rgb in cols}


def col(ramp, idx):
    r, g, b = PALETTE[ramp][idx]
    return (r, g, b, 255)


def put_px(img, x, y, rgba):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def has_missing_cardinal(x, y, region):
    return (
        ((x - 1, y) not in region)
        or ((x + 1, y) not in region)
        or ((x, y - 1) not in region)
        or ((x, y + 1) not in region)
    )


def has_neighbor_in(x, y, region):
    return (
        ((x - 1, y) in region)
        or ((x + 1, y) in region)
        or ((x, y - 1) in region)
        or ((x, y + 1) in region)
    )


def seg_dist_t(px, py, ax, ay, bx, by, y_scale=1.0):
    vx = bx - ax
    vy = (by - ay) * y_scale
    wx = px - ax
    wy = (py - ay) * y_scale
    len_sq = vx * vx + vy * vy
    if len_sq <= 1e-9:
        return math.hypot(wx, wy), 0.0
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / len_sq))
    dx = wx - t * vx
    dy = wy - t * vy
    return math.hypot(dx, dy), t


def add_contact_shadow(img, min_y=0):
    w, h = img.size
    shadow_inner = col("asphalt", 0)
    shadow_outer = col("pavement", 0)
    to_inner = []
    to_outer = []

    for y in range(max(0, min_y), h):
        for x in range(w):
            if img.getpixel((x, y))[3] == 255:
                if y + 1 < h and img.getpixel((x, y + 1))[3] == 0:
                    to_inner.append((x, y + 1))
                    if x + 1 < w and img.getpixel((x + 1, y + 1))[3] == 0:
                        to_outer.append((x + 1, y + 1))
                if (
                    x + 1 < w
                    and y + 1 < h
                    and img.getpixel((x + 1, y))[3] == 0
                    and img.getpixel((x, y + 1))[3] == 0
                    and img.getpixel((x + 1, y + 1))[3] == 0
                ):
                    to_outer.append((x + 1, y + 1))

    for x, y in to_outer:
        if img.getpixel((x, y))[3] == 0:
            img.putpixel((x, y), shadow_outer)
    for x, y in to_inner:
        cur = img.getpixel((x, y))
        if cur[3] == 0 or cur == shadow_outer:
            img.putpixel((x, y), shadow_inner)


def draw_iron_wafer_tongs():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Two splayed flower-shaped black iron wafer plates in 3/4 top-down view
    plates = [
        (7.8, 7.8),
        (23.2, 7.8),
    ]
    plate_top = set()
    plate_info = {}

    for pid, (cx, cy) in enumerate(plates):
        for y in range(1, 18):
            for x in range(0, 32):
                dx = (x - cx) / 5.85
                dy = (y - cy) / 4.45
                r = math.hypot(dx, dy)
                ang = math.atan2(dy, dx)
                limit = 1.0 + 0.19 * math.cos(6.0 * ang)
                if r <= limit:
                    plate_top.add((x, y))
                    plate_info[(x, y)] = (pid, cx, cy, dx, dy, r, ang, limit)

    plate_body = set(plate_top)
    for (x, y) in list(plate_top):
        for ext in range(1, 5):
            if y + ext < h:
                plate_body.add((x, y + ext))

    # 2. Iron shanks and thick forged banquet handles meeting at central hinge
    handle_top = set()
    handle_t_map = {}

    shanks = [
        (10.8, 10.8, 14.8, 15.2),
        (20.2, 10.8, 16.2, 15.2),
    ]
    for ax, ay, bx, by in shanks:
        for y in range(9, 20):
            for x in range(8, 24):
                d, t = seg_dist_t(x, y, ax, ay, bx, by, y_scale=1.15)
                if d <= 1.65:
                    handle_top.add((x, y))
                    handle_t_map[(x, y)] = ("shank", t, x < 15.5)

    handles = [
        (14.2, 16.2, 3.6, 24.6, True),
        (16.8, 16.2, 27.4, 24.6, False),
    ]
    for ax, ay, bx, by, is_left in handles:
        for y in range(14, 29):
            for x in range(1, 31):
                d, t = seg_dist_t(x, y, ax, ay, bx, by, y_scale=1.15)
                rad = 1.75 + 0.72 * t
                if t > 0.86:
                    rad += 0.30
                if d <= rad:
                    handle_top.add((x, y))
                    handle_t_map[(x, y)] = ("handle", t, is_left)

    handle_body = set(handle_top)
    for (x, y) in list(handle_top):
        for ext in range(1, 4):
            if y + ext < h:
                handle_body.add((x, y + ext))

    iron_all = plate_body | handle_body

    # Extruded vertical side/front faces of handles
    for (x, y) in sorted(handle_body):
        if (x, y) in handle_top:
            continue
        if has_missing_cardinal(x, y, iron_all):
            put_px(img, x, y, col("kuro", 0))
        else:
            depth = 1
            while depth < 4 and (x, y - depth) not in handle_top:
                depth += 1
            shade = 2 if (depth == 1 and x < 16) else 1
            put_px(img, x, y, col("kuro", shade))

    # Top planes of shanks and thick handles
    for (x, y) in sorted(handle_top):
        if has_missing_cardinal(x, y, iron_all):
            put_px(img, x, y, col("kuro", 0))
            continue

        kind, t, is_left = handle_t_map[(x, y)]
        near_tl = ((x - 1, y) not in handle_top) or ((x, y - 1) not in handle_top)
        near_front = (x, y + 1) not in handle_top

        if kind == "shank":
            shade = 4 if near_tl else 2
        else:
            band = abs(t - 0.42) < 0.055 or abs(t - 0.67) < 0.055 or abs(t - 0.90) < 0.06
            groove = abs(t - 0.49) < 0.04 or abs(t - 0.74) < 0.04
            if groove:
                shade = 1
            elif band:
                shade = 6 if near_tl else (5 if is_left else 4)
            else:
                if near_tl:
                    shade = 5 if is_left else 4
                elif near_front:
                    shade = 3 if is_left else 2
                else:
                    shade = 4 if is_left else 3
        put_px(img, x, y, col("kuro", shade))

    # Front extruded walls of the two flower plates
    for (x, y) in sorted(plate_body):
        if (x, y) in plate_top:
            continue
        if has_missing_cardinal(x, y, iron_all):
            put_px(img, x, y, col("kuro", 0))
            continue

        cx = 7.8 if x < 15.5 else 23.2
        rel_x = x - cx
        ang_approx = math.atan2(3.5, rel_x)
        flute = math.cos(6.0 * ang_approx)
        if rel_x < -1.5 and flute > 0.2:
            shade = 3
        elif flute < -0.35 or rel_x > 2.5:
            shade = 1
        else:
            shade = 2
        put_px(img, x, y, col("kuro", shade))

    # Top planes of the two flower-shaped black iron plates
    for (x, y) in sorted(plate_top):
        pid, cx, cy, dx, dy, r, ang, limit = plate_info[(x, y)]
        if has_missing_cardinal(x, y, iron_all):
            put_px(img, x, y, col("kuro", 0))
            continue

        is_front_lip = (x, y + 1) not in plate_top
        is_back_rim = (
            ((x, y - 1) not in plate_top)
            or ((x - 1, y) not in plate_top)
            or ((x + 1, y) not in plate_top)
        )

        norm_r = r / limit
        if is_front_lip:
            shade = 5 if dx < 0.1 else 4
            put_px(img, x, y, col("kuro", shade))
        elif is_back_rim or norm_r >= 0.74:
            if dx + dy < -0.25:
                shade = 5
            elif dx + dy < 0.35:
                shade = 4
            else:
                shade = 3
            put_px(img, x, y, col("kuro", shade))
        else:
            ix = round(x - cx)
            iy = round(y - cy)
            petal_ray = math.cos(6.0 * ang)
            if r <= 0.20:
                shade = 6 if (ix <= 0 and iy <= 0) else 4
            elif 0.23 < norm_r < 0.68 and petal_ray > 0.32:
                shade = 4 if (dx + dy < 0.15) else 3
            else:
                if dx + dy < -0.35:
                    shade = 1
                else:
                    shade = 1 if ((x + y) % 2 == 0) else 2
            put_px(img, x, y, col("kuro", shade))

    # 3. Copper hinge joint at center (x=13..18, y=13..19)
    draw.rectangle([14, 13, 17, 19], fill=col("orange", 0))
    draw.rectangle([13, 14, 18, 18], fill=col("orange", 0))

    hinge_pixels = {
        (14, 14): col("orange", 5),
        (15, 14): col("orange", 4),
        (16, 14): col("orange", 3),
        (17, 14): col("orange", 2),
        (14, 15): col("orange", 4),
        (15, 15): col("orange", 3),
        (16, 15): col("orange", 2),
        (17, 15): col("orange", 1),
        (14, 16): col("orange", 5),
        (15, 16): col("orange", 4),
        (16, 16): col("orange", 3),
        (17, 16): col("orange", 1),
        (14, 17): col("orange", 2),
        (15, 17): col("orange", 1),
        (16, 17): col("orange", 0),
        (17, 17): col("orange", 0),
        (14, 18): col("orange", 4),
        (15, 18): col("orange", 3),
        (16, 18): col("orange", 2),
        (17, 18): col("orange", 1),
    }
    for (hx, hy), rgba in hinge_pixels.items():
        put_px(img, hx, hy, rgba)

    put_px(img, 4, 23, col("kuro", 6))
    put_px(img, 26, 23, col("kuro", 5))

    add_contact_shadow(img, min_y=14)
    return img


def draw_split_copper_bathtub():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Figure-eight top plane (y=2..13)
    cx1, cx2, cy = 13.0, 34.0, 7.6
    rx, ry = 11.0, 5.6

    top_outer = set()
    for y in range(1, 16):
        for x in range(1, 47):
            r1_sq = ((x - cx1) / rx) ** 2 + ((y - cy) / ry) ** 2
            r2_sq = ((x - cx2) / rx) ** 2 + ((y - cy) / ry) ** 2
            pot = math.exp(-2.3 * r1_sq) + math.exp(-2.3 * r2_sq)
            if pot >= 0.100:
                top_outer.add((x, y))

    # Raised center partition crest across the pinched waist
    for x in range(22, 26):
        for y in range(4, 10):
            top_outer.add((x, y))

    # Two deep wash bowl hollows inside the figure-eight rim
    cav_left = set()
    cav_right = set()
    for (x, y) in top_outer:
        if ((x - 12.6) / 7.8) ** 2 + ((y - 7.7) / 3.45) ** 2 <= 1.0 and x <= 20:
            cav_left.add((x, y))
        elif ((x - 34.4) / 7.8) ** 2 + ((y - 7.7) / 3.45) ** 2 <= 1.0 and x >= 27:
            cav_right.add((x, y))

    col_rim_bot = {}
    col_rim_top = {}
    for x in range(2, 46):
        ys = [y for (px, y) in top_outer if px == x]
        if ys:
            col_rim_bot[x] = max(ys)
            col_rim_top[x] = min(ys)

    # 2. Deep copper front body sharing the pinched waist
    body_pixels = {}
    for x in range(3, 45):
        if x not in col_rim_bot:
            continue
        y_start = col_rim_bot[x] + 1
        if x < 23.5:
            norm_end = max(0.0, (7.0 - x) / 4.0)
        else:
            norm_end = max(0.0, (x - 40.0) / 4.0)
        wall_h = int(round(15.0 - 3.2 * (norm_end ** 1.4)))
        y_end = min(28, y_start + wall_h - 1)
        if y_end < y_start:
            continue

        for y in range(y_start, y_end + 1):
            if (x == 3 or x == 44) and (y - y_start) >= 6:
                continue
            if (x == 4 or x == 43) and (y - y_start) >= 11:
                continue
            body_pixels[(x, y)] = (y_start, y_end)

    all_copper = top_outer | set(body_pixels)

    for (x, y), (y_start, y_end) in body_pixels.items():
        is_left_edge = (x - 1, y) not in all_copper
        is_right_edge = (x + 1, y) not in all_copper
        is_bot_edge = (x, y + 1) not in body_pixels
        if is_left_edge or is_right_edge or is_bot_edge:
            put_px(img, x, y, col("orange", 0))
            continue

        dy = y - y_start
        is_foot_ring = y == y_end - 1
        is_band_hi = dy == 7
        is_band_lo = dy == 6

        if x <= 23:
            if x <= 5:
                base_s = 2
            elif x <= 9:
                base_s = 4
            elif x <= 15:
                base_s = 3
            elif x <= 19:
                base_s = 2
            elif x <= 22:
                base_s = 1
            else:
                base_s = 0
        else:
            if x == 24:
                base_s = 1
            elif x <= 27:
                base_s = 2
            elif x <= 32:
                base_s = 4 if x <= 30 else 3
            elif x <= 36:
                base_s = 3 if x <= 34 else 2
            else:
                base_s = 1

        if dy == 0:
            rgba = col("orange", 0) if base_s <= 1 else col("orange", 1)
        elif dy == 1 and base_s >= 2:
            rgba = col("orange", max(1, base_s - 1))
        elif is_foot_ring:
            rgba = col("orange", min(4, base_s + 1)) if base_s >= 2 else col("orange", 1)
        elif is_band_lo:
            rgba = col("orange", max(0, base_s - 1))
        elif is_band_hi:
            if x in (7, 13, 19, 28, 34, 40):
                rgba = col("orange", min(5, base_s + 2))
            else:
                rgba = col("orange", min(4, base_s + 1))
        else:
            if x in (7, 8) and 3 <= dy <= 10 and dy != 6:
                rgba = col("orange", 5)
            elif x == 29 and 3 <= dy <= 9 and dy != 6:
                rgba = col("orange", 5)
            elif x >= 40 and dy >= 3:
                rgba = col("cha", 1) if ((x + y) % 2 == 0) else col("brick", 2)
            elif base_s == 3 and ((x * 3 + y * 5) % 11 == 0):
                rgba = col("orange", 4)
            elif base_s == 2 and ((x * 5 + y * 3) % 13 == 0):
                rgba = col("orange", 3)
            else:
                rgba = col("orange", base_s)

        put_px(img, x, y, rgba)

    # 3. Two deep copper wash bowl interiors
    for cav, bcx in ((cav_left, 12.6), (cav_right, 34.4)):
        for (x, y) in cav:
            if ((x, y - 1) not in cav) or ((x - 1, y) not in cav):
                put_px(img, x, y, col("orange", 0))
                continue

            dx = (x - bcx) / 7.8
            dy = (y - 7.7) / 3.45
            illum = 0.65 * dx + 0.45 * dy
            if bcx > 25 and x <= 29:
                illum -= 0.35

            if illum < -0.32:
                rgba = col("cha", 1)
            elif illum < -0.05:
                rgba = col("orange", 1)
            elif illum < 0.28:
                rgba = col("brick", 2) if ((x + y) % 3 == 0) else col("orange", 2)
            elif illum < 0.58:
                rgba = col("orange", 3)
            else:
                rgba = col("orange", 4)
            put_px(img, x, y, rgba)

    # 4. Single continuous rolled figure-eight rim and raised center partition
    rim_set = top_outer - cav_left - cav_right
    both_cavs = cav_left | cav_right
    for (x, y) in sorted(rim_set):
        is_front_overhang = (x, y + 1) not in top_outer
        if has_missing_cardinal(x, y, all_copper) or is_front_overhang:
            put_px(img, x, y, col("orange", 0))
            continue

        y_bot_here = col_rim_bot[x] if x in col_rim_bot else 11
        y_top_here = col_rim_top[x] if x in col_rim_top else 3
        is_front_rim_band = y >= y_bot_here - 2

        if 21 <= x <= 26 and not is_front_rim_band:
            if x == 21 or x == 26:
                rgba = col("orange", 0)
            elif x == 22:
                rgba = col("orange", 5) if y <= 6 else col("orange", 4)
            elif x == 23:
                rgba = col("orange", 4) if y <= 6 else col("orange", 3)
            elif x == 24:
                rgba = col("orange", 3) if y <= 6 else col("orange", 2)
            else:
                rgba = col("orange", 1)
            put_px(img, x, y, rgba)
            continue

        adj_cav = has_neighbor_in(x, y, both_cavs)
        is_crown_front = y == y_bot_here - 1
        is_crown_back = y == y_top_here + 1

        if is_crown_front:
            if x in (7, 8, 9, 10, 11, 29, 30, 31, 32):
                rgba = col("orange", 5)
            elif x >= 41:
                rgba = col("orange", 2)
            elif x >= 37:
                rgba = col("orange", 3)
            else:
                rgba = col("orange", 4)
        elif is_crown_back:
            if x in (7, 8, 9, 10, 11, 12, 29, 30, 31):
                rgba = col("orange", 5)
            elif x >= 39:
                rgba = col("orange", 3)
            else:
                rgba = col("orange", 4)
        elif adj_cav:
            if y < 8:
                rgba = col("orange", 2)
            else:
                rgba = col("orange", 3) if x < 38 else col("orange", 2)
        else:
            rgba = col("orange", 4) if x < 24 else col("orange", 3)

        put_px(img, x, y, rgba)

    for wx in range(20, 28):
        wy = col_rim_bot[wx] - 1
        put_px(img, wx, wy, col("orange", 4 if wx <= 24 else 3))

    add_contact_shadow(img, min_y=21)
    return img


def draw_braided_leg(img, x_top, y_top, x_bot, y_bot, shade_bias=0):
    length = max(1, y_bot - y_top)
    for i, y in enumerate(range(y_top, y_bot + 1)):
        t = i / float(length)
        cx = int(round(x_top + (x_bot - x_top) * t))
        phase = i % 4

        def s(v):
            return col("kuro", max(0, min(7, v + shade_bias)))

        if phase == 0:
            row = [
                (cx - 3, col("kuro", 0)),
                (cx - 2, s(5)),
                (cx - 1, s(3)),
                (cx + 0, s(1)),
                (cx + 1, s(4)),
                (cx + 2, col("kuro", 0)),
            ]
        elif phase == 1:
            row = [
                (cx - 3, col("kuro", 0)),
                (cx - 2, s(4)),
                (cx - 1, s(6)),
                (cx + 0, s(3)),
                (cx + 1, col("kuro", 0)),
            ]
        elif phase == 2:
            row = [
                (cx - 3, col("kuro", 0)),
                (cx - 2, s(2)),
                (cx - 1, s(4)),
                (cx + 0, s(5)),
                (cx + 1, s(3)),
                (cx + 2, col("kuro", 0)),
            ]
        else:
            row = [
                (cx - 2, col("kuro", 0)),
                (cx - 1, s(5)),
                (cx + 0, s(3)),
                (cx + 1, s(2)),
                (cx + 2, col("kuro", 0)),
            ]

        for px, rgba in row:
            put_px(img, px, y, rgba)

    fcx = int(round(x_bot))
    hi = max(1, min(6, 5 + shade_bias))
    mid = max(1, min(6, 3 + shade_bias))
    lo = max(1, min(6, 2 + shade_bias))

    for dx in range(-4, 4):
        px = fcx + dx
        if dx in (-4, 3):
            put_px(img, px, y_bot, col("kuro", 0))
        elif dx < 0:
            put_px(img, px, y_bot, col("kuro", hi if dx <= -2 else mid))
        else:
            put_px(img, px, y_bot, col("kuro", mid if dx == 0 else lo))

    for dx in range(-4, 4):
        put_px(img, fcx + dx, y_bot + 1, col("kuro", 0))
    put_px(img, fcx - 3, y_bot - 1, col("kuro", 0))
    put_px(img, fcx + 2, y_bot - 1, col("kuro", 0))


def draw_smiths_braided_kettle_stand():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Back-left and back-right broad twisted iron legs
    draw_braided_leg(img, 6.2, 9, 4.8, 24, shade_bias=0)
    draw_braided_leg(img, 25.8, 9, 27.2, 24, shade_bias=-1)

    # 2. Square blackened kettle rest with central diamond cutout
    top_solid = set()
    diamond_hole_top = set()

    for y in range(3, 13):
        t = (y - 3) / 9.0
        xl = int(round(6.0 - 2.0 * t))
        xr = int(round(25.0 + 2.0 * t))
        for x in range(xl, xr + 1):
            d_diam = abs(x - 15.5) / 6.8 + abs(y - 7.5) / 3.25
            if d_diam < 1.0:
                diamond_hole_top.add((x, y))
            else:
                top_solid.add((x, y))

    frame_extruded = set()
    for (x, y) in top_solid:
        for ext in (1, 2):
            ny = y + ext
            if (x, ny) not in top_solid:
                frame_extruded.add((x, ny))

    frame_all = top_solid | frame_extruded

    for (x, y) in diamond_hole_top:
        if (x, y) not in frame_all:
            img.putpixel((x, y), (0, 0, 0, 0))

    for (x, y) in sorted(frame_extruded):
        is_bottom_edge = (x, y + 1) not in frame_all
        is_side_edge = ((x - 1, y) not in frame_all) or ((x + 1, y) not in frame_all)

        if (x, y) in diamond_hole_top:
            if is_bottom_edge:
                put_px(img, x, y, col("kuro", 0))
            else:
                shade = 1 if x < 15.5 else 3
                put_px(img, x, y, col("kuro", shade))
        else:
            if is_bottom_edge or is_side_edge:
                put_px(img, x, y, col("kuro", 0))
            else:
                if x < 13:
                    shade = 3
                elif x < 21:
                    shade = 2
                else:
                    shade = 1
                put_px(img, x, y, col("kuro", shade))

    for (x, y) in sorted(top_solid):
        t = (y - 3) / 9.0
        xl = int(round(6.0 - 2.0 * t))
        xr = int(round(25.0 + 2.0 * t))

        if y == 3 or x == xl or x == xr:
            put_px(img, x, y, col("kuro", 0))
            continue

        if y == 12:
            shade = 5 if x < 16 else 4
            if 5 <= x <= 8:
                shade = 6
            put_px(img, x, y, col("kuro", shade))
            continue

        if has_neighbor_in(x, y, diamond_hole_top):
            if y <= 7:
                shade = 0 if (x, y + 1) in diamond_hole_top else 3
            else:
                shade = 5 if x >= 16 else 4
            put_px(img, x, y, col("kuro", shade))
            continue

        if (x, y) in ((7, 5), (24, 5), (6, 10), (25, 10)):
            put_px(img, x, y, col("kuro", 5 if x < 16 else 4))
        elif (x, y) in ((7, 6), (24, 6), (6, 11), (25, 11)):
            put_px(img, x, y, col("kuro", 1))
        elif y == 4:
            put_px(img, x, y, col("kuro", 4 if x < 18 else 3))
        elif x == xl + 1:
            put_px(img, x, y, col("kuro", 4))
        else:
            if x + y < 22:
                shade = 2 if ((x * 3 + y) % 4 != 0) else 3
            else:
                shade = 1 if ((x + y * 3) % 3 == 0) else 2
            put_px(img, x, y, col("kuro", shade))

    # 3. Front-center broad twisted leg and forged collar bracket
    for cx_off, s_idx in ((-3, 0), (-2, 5), (-1, 4), (0, 3), (1, 3), (2, 2), (3, 0)):
        put_px(img, 16 + cx_off, 14, col("kuro", s_idx))
        put_px(img, 16 + cx_off, 15, col("kuro", 0 if s_idx == 0 else max(1, s_idx - 1)))

    draw_braided_leg(img, 16.0, 16, 16.0, 28, shade_bias=0)

    add_contact_shadow(img, min_y=23)
    return img


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")

    opaque_count = 0
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_folder>")

    target_folder = sys.argv[1]
    os.makedirs(target_folder, exist_ok=True)

    sprites = [
        ("fa-iron-wafer-tongs", 32, 32, draw_iron_wafer_tongs),
        ("fa-split-copper-bathtub", 48, 32, draw_split_copper_bathtub),
        ("fa-smiths-braided-kettle-stand", 32, 32, draw_smiths_braided_kettle_stand),
    ]

    for sprite_id, w, h, builder in sprites:
        img = builder()
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(target_folder, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()