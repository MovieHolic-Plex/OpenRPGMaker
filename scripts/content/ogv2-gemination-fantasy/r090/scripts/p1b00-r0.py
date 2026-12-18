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


def col(ramp, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(h) for shades in PALETTE.values() for h in shades}


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def dist_to_segment(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    l2 = vx * vx + vy * vy
    if l2 == 0.0:
        dx, dy = px - ax, py - ay
        return math.hypot(dx, dy), ax, ay
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    cx, cy = ax + t * vx, ay + t * vy
    return math.hypot(px - cx, py - cy), cx, cy


def closest_on_polyline(px, py, pts):
    best_d = 1e9
    best_cx, best_cy = pts[0]
    for i in range(len(pts) - 1):
        ax, ay = pts[i]
        bx, by = pts[i + 1]
        d, cx, cy = dist_to_segment(px, py, ax, ay, bx, by)
        if d < best_d:
            best_d = d
            best_cx, best_cy = cx, cy
    return best_d, best_cx, best_cy


def is_boundary(mask, x, y, w, h):
    if (x, y) not in mask:
        return False
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or (nx, ny) not in mask:
            return True
    return False


def draw_inward_neck_flask():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    # Soft opaque contact shadow under the flattened belly
    draw.ellipse([5, 27, 25, 30], fill=col("pavement", 0))
    draw.ellipse([7, 27, 23, 29], fill=col("ink", 0))

    # Round bulb mask with flattened resting belly at y = 28
    bulb_cx, bulb_cy = 14.8, 20.8
    bulb_rx = 10.8
    bulb_mask = set()
    for y in range(11, 29):
        ry = 8.0 if y <= bulb_cy else 8.6
        for x in range(3, 28):
            val = ((x - bulb_cx) / bulb_rx) ** 2 + ((y - bulb_cy) / ry) ** 2
            if val <= 1.0:
                bulb_mask.add((x, y))

    # Shoulder top lookup so the curling cork stops 1px shy of touching
    y_shoulder = {}
    for x in range(w):
        ys = [y for (bx, y) in bulb_mask if bx == x]
        if ys:
            y_shoulder[x] = min(ys)

    # Thick curling neck centerline arching over top and curling inward
    neck_pts = [
        (9.2, 15.2),
        (7.8, 11.4),
        (8.6, 7.2),
        (11.8, 4.5),
        (16.8, 4.3),
        (20.4, 5.8),
        (21.1, 8.4),
    ]
    mouth_x, mouth_y = 21.0, 8.6
    ux, uy = -0.45, 0.893
    vx, vy = 0.893, 0.45

    neck_mask = set()
    neck_center_map = {}
    for y in range(1, 18):
        for x in range(3, 27):
            d, cx, cy = closest_on_polyline(x, y, neck_pts)
            if d <= 3.05:
                u_coord = (x - mouth_x) * ux + (y - mouth_y) * uy
                if x >= 17 and y >= 7 and u_coord > 0.35:
                    continue
                neck_mask.add((x, y))
                neck_center_map[(x, y)] = (cx, cy, d)

    # Flared glass mouth collar at the inward-curled end of the neck
    collar_mask = set()
    for y in range(6, 13):
        for x in range(16, 26):
            u_coord = (x - mouth_x) * ux + (y - mouth_y) * uy
            v_coord = (x - mouth_x) * vx + (y - mouth_y) * vy
            if -0.65 <= u_coord <= 0.75 and abs(v_coord) <= 3.65:
                if y <= y_shoulder.get(x, 99) - 2:
                    collar_mask.add((x, y))

    glass_mask = bulb_mask | neck_mask | collar_mask

    # Shade unified teal glass vessel in 3/4 top-down perspective
    for (x, y) in glass_mask:
        if is_boundary(glass_mask, x, y, w, h):
            px[x, y] = col("teal", 0)
            continue

        if (x, y) in collar_mask:
            v_coord = (x - mouth_x) * vx + (y - mouth_y) * vy
            if v_coord < -1.4:
                px[x, y] = col("glass", 6)
            elif v_coord < 0.2:
                px[x, y] = col("teal", 5)
            elif v_coord < 1.6:
                px[x, y] = col("teal", 3)
            else:
                px[x, y] = col("teal", 2)
        elif (x, y) in neck_mask and ((x, y) not in bulb_mask or y < 14):
            cx, cy, d = neck_center_map[(x, y)]
            nx = (x - cx) / 3.05
            ny = (y - cy) / 3.05
            light = -0.58 * nx - 0.81 * ny
            if light > 0.58:
                px[x, y] = col("teal", 5)
            elif light > 0.18:
                px[x, y] = col("teal", 4)
            elif light > -0.22:
                px[x, y] = col("teal", 3)
            elif light > -0.62:
                px[x, y] = col("teal", 2)
            else:
                px[x, y] = col("teal", 1)
        else:
            # Bulb 3/4 top dome + internal liquid meniscus + shaded front belly
            liq_top_val = ((x - 14.8) / 8.8) ** 2 + ((y - 19.2) / 2.8) ** 2
            in_inner_bulb = ((x - bulb_cx) / (bulb_rx - 1.5)) ** 2 + ((y - bulb_cy) / 7.2) ** 2 <= 1.0

            if liq_top_val <= 1.0:
                # 3/4 elliptical top plane of teal potion seen inside the bulb
                if liq_top_val >= 0.68:
                    px[x, y] = col("teal", 5) if x < 18 else col("teal", 4)
                else:
                    px[x, y] = col("teal", 4) if x < 14 else col("teal", 3)
            elif y < 19:
                # Upper top-facing glass shoulder dome
                dist_hl = math.hypot(x - 10.2, y - 15.2)
                if dist_hl < 2.2:
                    px[x, y] = col("teal", 5)
                elif x < 17 and y < 17:
                    px[x, y] = col("teal", 4)
                elif x < 21:
                    px[x, y] = col("teal", 3)
                elif x < 23:
                    px[x, y] = col("teal", 2)
                else:
                    px[x, y] = col("teal", 1)
            else:
                # Lower front belly & flattened base refraction
                if y == 27 and 9 <= x <= 17:
                    px[x, y] = col("teal", 3) if x <= 14 else col("teal", 2)
                elif not in_inner_bulb:
                    px[x, y] = col("teal", 4) if x < 12 else col("teal", 1)
                else:
                    if x < 10:
                        px[x, y] = col("teal", 3)
                    elif x < 18 and y < 25:
                        px[x, y] = col("teal", 2)
                    else:
                        px[x, y] = col("teal", 1)

    # Crisp glass specular highlights on neck arch, dome, and lower left curve
    for gx, gy in ((11, 3), (12, 3), (13, 3), (8, 15), (9, 15), (8, 16)):
        if (gx, gy) in glass_mask and not is_boundary(glass_mask, gx, gy, w, h):
            px[gx, gy] = col("glass", 6)
    for gx, gy in ((8, 22), (8, 23), (9, 24)):
        if (gx, gy) in glass_mask and not is_boundary(glass_mask, gx, gy, w, h):
            px[gx, gy] = col("teal", 4)
    # Subtle shoulder ambient shade right underneath the hovering cork
    for sx, sy in ((19, 15), (20, 15)):
        if (sx, sy) in glass_mask and not is_boundary(glass_mask, sx, sy, w, h):
            px[sx, sy] = col("teal", 2)

    # Shoulder neck-join crease detail
    for jx, jy in ((10, 13), (11, 14)):
        if (jx, jy) in glass_mask and not is_boundary(glass_mask, jx, jy, w, h):
            px[jx, jy] = col("teal", 3)

    # Amber cork protruding inward from the curled mouth, stopping 1px above shoulder
    cork_mask = set()
    for y in range(8, 15):
        for x in range(17, 25):
            u_coord = (x - mouth_x) * ux + (y - mouth_y) * uy
            v_coord = (x - mouth_x) * vx + (y - mouth_y) * vy
            if 0.55 <= u_coord <= 4.55 and abs(v_coord) <= (2.55 - 0.11 * u_coord):
                if y <= y_shoulder.get(x, 99) - 2:
                    cork_mask.add((x, y))

    for (x, y) in cork_mask:
        u_coord = (x - mouth_x) * ux + (y - mouth_y) * uy
        v_coord = (x - mouth_x) * vx + (y - mouth_y) * vy
        if is_boundary(cork_mask, x, y, w, h):
            if u_coord < 1.05 and (x, y) in collar_mask:
                px[x, y] = col("orange", 1)
            else:
                px[x, y] = col("orange", 0)
        else:
            if v_coord < -0.7:
                px[x, y] = col("orange", 5) if u_coord < 2.3 else col("orange", 4)
            elif v_coord < 0.35:
                px[x, y] = col("orange", 4) if u_coord < 2.2 else col("orange", 3)
            elif v_coord < 1.15:
                px[x, y] = col("orange", 2)
            else:
                px[x, y] = col("orange", 1)

    return img


def draw_split_color_beaker():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    # Ground contact shadow underneath the broad beaker
    draw.ellipse([4, 26, 28, 30], fill=col("pavement", 1))
    draw.ellipse([5, 26, 27, 29], fill=col("pavement", 0))
    draw.ellipse([7, 26, 25, 28], fill=col("ink", 0))

    cx = 15.5
    top_cy, top_rx, top_ry = 7.5, 11.5, 4.5
    bot_cy, bot_rx, bot_ry = 24.5, 11.5, 3.5

    # Unified beaker silhouette mask including two symmetric pouring lips
    beaker_mask = set()
    for y in range(2, 29):
        for x in range(1, 31):
            in_top = ((x - cx) / top_rx) ** 2 + ((y - top_cy) / top_ry) ** 2 <= 1.0
            in_cyl = (4 <= x <= 27) and (8 <= y <= 24)
            in_bot = ((x - cx) / bot_rx) ** 2 + ((y - bot_cy) / bot_ry) ** 2 <= 1.0
            if in_top or in_cyl or in_bot:
                beaker_mask.add((x, y))

    # Left and right pouring lips flaring at the rim
    spout_rows = {
        6: (3, 5),
        7: (1, 5),
        8: (1, 5),
        9: (2, 5),
        10: (3, 5),
    }
    left_spout = set()
    right_spout = set()
    for sy, (x0, x1) in spout_rows.items():
        for sx in range(x0, x1 + 1):
            left_spout.add((sx, sy))
            right_spout.add((31 - sx, sy))
    beaker_mask |= left_spout | right_spout

    # Base clear glass shading + 1px dark glass outer outline
    for (x, y) in beaker_mask:
        if is_boundary(beaker_mask, x, y, w, h):
            px[x, y] = col("glass", 0)
        else:
            if x <= 6:
                px[x, y] = col("coolwhite", 4) if y < 18 else col("glass", 5)
            elif x <= 15:
                px[x, y] = col("glass", 5)
            elif x <= 24:
                px[x, y] = col("glass", 4)
            else:
                px[x, y] = col("glass", 3) if y < 18 else col("glass", 2)

    # Front chamber liquids (yellow left, blue right) leaving clear glass walls & thick floor
    for y in range(9, 27):
        for x in range(6, 26):
            if (x, y) not in beaker_mask or is_boundary(beaker_mask, x, y, w, h):
                continue
            # Thick refractive clear glass floor curve
            in_liq_floor = y <= 22.8 + 2.8 * math.sqrt(max(0.0, 1.0 - ((x - cx) / 10.5) ** 2))
            if not in_liq_floor:
                if x < 14:
                    px[x, y] = col("glass", 6) if x < 10 else col("glass", 5)
                elif x > 17:
                    px[x, y] = col("glass", 4) if x < 22 else col("glass", 3)
                else:
                    px[x, y] = col("coolwhite", 3)
                continue

            if 6 <= x <= 14:
                # Yellow liquid down the front
                if x <= 7:
                    px[x, y] = col("yellow", 4)
                elif x <= 11:
                    px[x, y] = col("yellow", 4) if y < 16 else col("yellow", 3)
                elif x <= 13:
                    px[x, y] = col("yellow", 3) if y < 15 else col("yellow", 2)
                else:
                    px[x, y] = col("yellow", 2) if y < 18 else col("yellow", 1)
            elif 17 <= x <= 25:
                # Blue liquid down the front
                if x <= 19:
                    px[x, y] = col("blue", 4) if y < 16 else col("blue", 3)
                elif x <= 22:
                    px[x, y] = col("blue", 3) if y < 15 else col("blue", 2)
                elif x <= 24:
                    px[x, y] = col("blue", 2)
                else:
                    px[x, y] = col("blue", 1)

    # Central clear glass partition running straight down the front
    for y in range(9, 27):
        for x in (15, 16):
            if (x, y) in beaker_mask and not is_boundary(beaker_mask, x, y, w, h):
                px[x, y] = col("coolwhite", 4) if x == 15 else col("glass", 4)

    # 3/4 Open top interior: clear inner back glass wall + yellow & blue top liquid surfaces
    for y in range(4, 12):
        for x in range(5, 27):
            in_open_top = ((x - cx) / 10.4) ** 2 + ((y - top_cy) / 3.5) ** 2 <= 1.0
            if not in_open_top:
                continue

            # Liquid top plane sits ~1.3px below back rim inside the open top
            liq_pool_val = ((x - cx) / 10.4) ** 2 + ((y - 8.6) / 3.3) ** 2
            if x in (15, 16):
                # Central glass partition dividing the open top
                if y == 4:
                    px[x, y] = col("white", 6)
                else:
                    px[x, y] = col("coolwhite", 5) if x == 15 else col("coolwhite", 2)
            elif liq_pool_val <= 1.0:
                is_meniscus = liq_pool_val >= 0.72
                if x <= 14:
                    if is_meniscus:
                        px[x, y] = col("yellow", 5)
                    else:
                        px[x, y] = col("yellow", 4) if x <= 12 else col("yellow", 3)
                else:
                    if is_meniscus:
                        px[x, y] = col("blue", 5)
                    else:
                        px[x, y] = col("blue", 4) if x <= 22 else col("blue", 3)
            else:
                # Clear inner back glass wall above liquid meniscus
                px[x, y] = col("coolwhite", 3) if x < 15 else col("glass", 4)

    # Crisp back & front clear glass elliptical rim highlights
    for x in range(5, 27):
        dx_norm = (x - cx) / 10.8
        if abs(dx_norm) <= 1.0:
            dy = 3.9 * math.sqrt(1.0 - dx_norm * dx_norm)
            y_back = int(round(top_cy - dy))
            y_front = int(round(top_cy + dy))
            if (x, y_back) in beaker_mask and not is_boundary(beaker_mask, x, y_back, w, h):
                px[x, y_back] = col("coolwhite", 5) if x < 16 else col("coolwhite", 3)
            if (x, y_front) in beaker_mask and not is_boundary(beaker_mask, x, y_front, w, h):
                px[x, y_front] = col("white", 6) if x < 17 else col("coolwhite", 4)
            if (x, y_front + 1) in beaker_mask and not is_boundary(beaker_mask, x, y_front + 1, w, h):
                if x not in (15, 16):
                    px[x, y_front + 1] = col("coolwhite", 2) if x < 15 else col("glass", 3)

    # Sculpt the left and right pouring lip channels & highlights
    left_lip_pixels = {
        (3, 7): col("coolwhite", 5),
        (4, 7): col("glass", 5),
        (5, 7): col("yellow", 4),
        (2, 8): col("white", 6),
        (3, 8): col("glass", 4),
        (4, 8): col("yellow", 5),
        (5, 8): col("yellow", 4),
        (3, 9): col("white", 6),
        (4, 9): col("coolwhite", 5),
    }
    for (lx, ly), rgba in left_lip_pixels.items():
        if (lx, ly) in beaker_mask and not is_boundary(beaker_mask, lx, ly, w, h):
            px[lx, ly] = rgba

    right_lip_pixels = {
        (28, 7): col("coolwhite", 3),
        (27, 7): col("glass", 4),
        (26, 7): col("blue", 4),
        (29, 8): col("coolwhite", 5),
        (28, 8): col("glass", 3),
        (27, 8): col("blue", 5),
        (26, 8): col("blue", 4),
        (28, 9): col("coolwhite", 4),
        (27, 9): col("coolwhite", 4),
    }
    for (rx, ry), rgba in right_lip_pixels.items():
        if (rx, ry) in beaker_mask and not is_boundary(beaker_mask, rx, ry, w, h):
            px[rx, ry] = rgba

    # Front vertical glass specular gleam & laboratory graduation tick marks
    for gy in range(14, 24):
        px[7, gy] = col("white", 6) if gy < 19 else col("yellow", 5)
    for ty in (15, 18, 21, 24):
        tick_w = 3 if ty in (15, 21) else 2
        for tx in range(21, 21 + tick_w):
            px[tx, ty] = col("coolwhite", 5)

    return img


def draw_spilled_indigo_sponge():
    w, h = 16, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    cmap = {
        ".": (0, 0, 0, 0),
        "0": col("yellow", 0),
        "1": col("yellow", 1),
        "2": col("yellow", 2),
        "3": col("yellow", 3),
        "4": col("yellow", 4),
        "5": col("yellow", 5),
        "a": col("navy", 0),
        "b": col("navy", 1),
        "c": col("navy", 2),
        "d": col("navy", 3),
        "e": col("navy", 4),
        "f": col("navy", 5),
        "s": col("pavement", 0),
        "t": col("pavement", 1),
    }

    rows = [
        ".... .... .... ....",
        "...0 0.00 00.0 0...",
        "..05 5055 5404 30..",
        ".055 4355 4424 320.",
        ".054 4444 4333 320.",
        ".043 2344 4322 310.",
        ".040 0333 3200 210.",
        ".031 4333 2213 210.",
        "..03 3300 3222 10..",
        "..03 3214 3221 10..",
        "..ae ed2e ddcc ba..",
        "..af eddd cccb ba..",
        ".aed ddcc ccbb bba.",
        ".aaa aaaa aaaa aaa.",
        "..ts ssss ssss st..",
        ".... .... .... ....",
    ]

    for y, row in enumerate(rows):
        clean = row.replace(" ", "")
        for x, ch in enumerate(clean):
            px[x, y] = cmap[ch]

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-inward-neck-flask", (32, 32), draw_inward_neck_flask()),
        ("fa-split-color-beaker", (32, 32), draw_split_color_beaker()),
        ("fa-spilled-indigo-sponge", (16, 16), draw_spilled_indigo_sponge()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()