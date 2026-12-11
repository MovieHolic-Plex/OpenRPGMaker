import math
import os
import random
import sys
from PIL import Image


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


def hex_to_rgb(hex_str):
    return (int(hex_str[1:3], 16), int(hex_str[3:5], 16), int(hex_str[5:7], 16))


PALETTE = {
    ramp: [hex_to_rgb(c) for c in colors]
    for ramp, colors in PALETTE_HEX.items()
}

ALLOWED_RGB = {rgb for colors in PALETTE.values() for rgb in colors}


def c_rgba(ramp, idx):
    r, g, b = PALETTE[ramp][idx]
    return (r, g, b, 255)


def set_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def is_boundary(mask, x, y, w, h):
    if (x, y) not in mask:
        return False
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or (nx, ny) not in mask:
            return True
    return False


def dist_to_segment(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    seg_len2 = vx * vx + vy * vy
    if seg_len2 == 0.0:
        return math.hypot(px - ax, py - ay), 0.0
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / seg_len2))
    proj_x = ax + t * vx
    proj_y = ay + t * vy
    return math.hypot(px - proj_x, py - proj_y), t


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_snow_cushion_stool():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under the stool and feet
    for y in range(13, 16):
        for x in range(5, 27):
            d = ((x - 15.5) / 10.4) ** 2 + ((y - 14.3) / 1.35) ** 2
            if d <= 1.0:
                if d <= 0.48:
                    set_px(img, x, y, c_rgba("asphalt", 0))
                else:
                    set_px(img, x, y, c_rgba("asphalt", 1))

    # 2. Low braided-straw stool body & golden rim
    def curve_offset(x):
        dx = abs(x - 15.5)
        if dx >= 9.0:
            return 0
        if dx >= 6.0:
            return 1
        return 2

    stool_mask = set()
    for x in range(5, 27):
        off = curve_offset(x)
        y_top = 5 + off
        y_bot = (10 + off) if x in (5, 26) else (11 + off)
        for y in range(y_top, y_bot + 1):
            stool_mask.add((x, y))

    for (x, y) in stool_mask:
        off = curve_offset(x)
        is_rim = y <= (7 + off)
        if is_boundary(stool_mask, x, y, w, h):
            if is_rim:
                set_px(img, x, y, c_rgba("yellow", 0))
            else:
                set_px(img, x, y, c_rgba("straw", 0))
        else:
            if is_rim:
                if x <= 10:
                    base = 5
                elif x <= 15:
                    base = 4
                elif x <= 20:
                    base = 3
                else:
                    base = 2
                if (x + y) % 3 == 0:
                    idx = max(1, base - 1)
                else:
                    idx = base
                set_px(img, x, y, c_rgba("yellow", idx))
            else:
                if x <= 10:
                    base = 4
                elif x <= 16:
                    base = 3
                elif x <= 21:
                    base = 2
                else:
                    base = 1
                ry = y - (8 + off)
                plait = (x + ry) % 3
                if plait == 0:
                    idx = min(5, base + 1)
                elif plait == 1:
                    idx = base
                else:
                    idx = max(1, base - 1)
                if ry >= 2 and x >= 18:
                    idx = max(1, idx - 1)
                set_px(img, x, y, c_rgba("straw", idx))

    # 3. Two short black feet on left and right
    left_foot = {
        (x, y)
        for x in range(7, 11)
        for y in range(11, 15)
        if not (y == 14 and x in (7, 10))
    }
    right_foot = {
        (x, y)
        for x in range(21, 25)
        for y in range(11, 15)
        if not (y == 14 and x in (21, 24))
    }

    for foot_mask, is_left in ((left_foot, True), (right_foot, False)):
        for (x, y) in foot_mask:
            if is_boundary(foot_mask, x, y, w, h):
                set_px(img, x, y, c_rgba("kuro", 0))
            else:
                lx = (x - 8) if is_left else (x - 22)
                ly = y - 12
                if is_left:
                    idx = 4 if (lx == 0 and ly == 0) else (3 if lx == 0 or ly == 0 else 2)
                else:
                    idx = 3 if (lx == 0 and ly == 0) else (2 if lx == 0 else 1)
                set_px(img, x, y, c_rgba("kuro", idx))

    # 4. Flattened dome of fresh snow capping and overhanging the golden rim
    snow_mask = set()
    for x in range(3, 29):
        dx = abs(x - 15.5)
        if dx <= 5.5:
            y_top = 0
        elif dx <= 8.5:
            y_top = 1
        elif dx <= 10.5:
            y_top = 2
        elif dx <= 11.5:
            y_top = 3
        else:
            y_top = 4

        if x in (3, 28):
            y_bot = 6
        elif x in (4, 27):
            y_bot = 7
        elif x in (5, 6, 25, 26):
            y_bot = 6
        elif x in (11, 12, 13, 17, 18, 19):
            y_bot = 8
        else:
            y_bot = 7

        for y in range(y_top, y_bot + 1):
            snow_mask.add((x, y))

    for (x, y) in snow_mask:
        if is_boundary(snow_mask, x, y, w, h):
            set_px(img, x, y, c_rgba("coolwhite", 0))
        else:
            nx = (x - 15.5) / 13.0
            ny = (y - 3.5) / 4.6
            shade_val = nx * 0.52 + ny * 0.78
            if y in (1, 2) and 8 <= x <= 15 and shade_val < -0.25:
                set_px(img, x, y, c_rgba("white", 6))
            elif y <= 4 and x <= 21 and shade_val < 0.16:
                set_px(img, x, y, c_rgba("coolwhite", 5))
            elif y <= 5 and shade_val < 0.48:
                set_px(img, x, y, c_rgba("coolwhite", 4))
            elif shade_val < 0.78:
                set_px(img, x, y, c_rgba("coolwhite", 3))
            elif x >= 21 and is_boundary(snow_mask, x, y + 1, w, h):
                set_px(img, x, y, c_rgba("coolwhite", 1))
            else:
                set_px(img, x, y, c_rgba("coolwhite", 2))

    return img


def draw_yarn_ball(img, cx, cy, rx, ry, w, h, seed_angle):
    ball_mask = set()
    for y in range(max(0, int(cy - ry - 2)), min(h, int(cy + ry + 3))):
        for x in range(max(0, int(cx - rx - 2)), min(w, int(cx + rx + 3))):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                ball_mask.add((x, y))

    ca = math.cos(seed_angle)
    sa = math.sin(seed_angle)

    for (x, y) in ball_mask:
        if is_boundary(ball_mask, x, y, w, h):
            set_px(img, x, y, c_rgba("cream", 0))
        else:
            u = (x - cx) / rx
            v = (y - cy) / ry
            z = math.sqrt(max(0.0, 1.0 - u * u - v * v))
            dot = -0.52 * u - 0.58 * v + 0.62 * z

            if dot > 0.72:
                idx = 6
            elif dot > 0.48:
                idx = 5
            elif dot > 0.22:
                idx = 4
            elif dot > -0.05:
                idx = 3
            elif dot > -0.32:
                idx = 2
            else:
                idx = 1

            ru = u * ca - v * sa
            rv = u * sa + v * ca
            if ru + 0.35 * rv > 0.08:
                strand = int(round((ru * 0.85 - rv * 0.75 + 0.25 * z) * 5.2))
            else:
                strand = int(round((ru * 0.75 + rv * 0.85 - 0.2 * z) * 5.2))

            if strand % 2 == 0:
                idx = max(1, idx - 1)
            elif dot > 0.66 and idx >= 5:
                idx = 6

            set_px(img, x, y, c_rgba("cream", idx))


def draw_knitted_teapot_basket():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Contact shadow
    for y in range(27, 31):
        for x in range(6, 24):
            d = ((x - 14.5) / 8.8) ** 2 + ((y - 29.0) / 1.75) ** 2
            if d <= 1.0:
                set_px(img, x, y, c_rgba("asphalt", 0 if d <= 0.45 else 1))

    # 2. Back rim and dark interior of open wicker basket mouth
    back_mouth = set()
    for y in range(8, 16):
        for x in range(5, 24):
            if ((x - 14.5) / 8.8) ** 2 + ((y - 11.8) / 3.6) ** 2 <= 1.0:
                back_mouth.add((x, y))
    for (x, y) in back_mouth:
        if is_boundary(back_mouth, x, y, w, h):
            set_px(img, x, y, c_rgba("cha", 0))
        else:
            set_px(img, x, y, c_rgba("cha", 1 if x >= 15 else 2))

    # 3. Three large cream yarn balls nestled in the basket top
    draw_yarn_ball(img, 10.6, 7.6, 4.7, 4.6, w, h, 0.35)
    draw_yarn_ball(img, 18.4, 7.6, 4.7, 4.6, w, h, -0.45)
    draw_yarn_ball(img, 14.5, 10.4, 5.1, 4.8, w, h, 0.15)

    # 4. Build masks for belly, stubby left spout, and broad right loop handle
    belly_mask = set()
    for y in range(11, 29):
        t = max(0.0, min(1.0, (y - 12.0) / 14.0))
        rx_y = 8.6 + 1.55 * math.sin(t * math.pi * 0.82) - 1.75 * (t ** 2.1)
        for x in range(4, 26):
            if abs(x - 14.5) <= rx_y:
                norm_x = min(1.0, abs(x - 14.5) / max(1.0, rx_y))
                y_front_rim = 11.4 + 3.4 * math.sqrt(max(0.0, 1.0 - norm_x * norm_x))
                y_bot_curve = 25.4 + 2.3 * math.sqrt(max(0.0, 1.0 - (abs(x - 14.5) / 7.8) ** 2))
                if y >= int(round(y_front_rim)) and y <= int(round(y_bot_curve)):
                    belly_mask.add((x, y))

    spout_mask = set()
    spout_mouth = set()
    for y in range(10, 23):
        for x in range(1, 9):
            dist, t = dist_to_segment(x, y, 2.8, 13.6, 7.2, 18.8)
            radius = 2.25 + 0.85 * t
            if dist <= radius:
                spout_mask.add((x, y))
            if ((x - 2.6) / 2.1) ** 2 + ((y - 13.2) / 1.9) ** 2 <= 1.0:
                spout_mask.add((x, y))
                spout_mouth.add((x, y))

    handle_mask = set()
    for y in range(11, 26):
        for x in range(21, 31):
            d_out = ((x - 23.4) / 6.9) ** 2 + ((y - 18.0) / 7.1) ** 2
            d_in = ((x - 23.3) / 3.6) ** 2 + ((y - 18.2) / 4.0) ** 2
            if d_out <= 1.0 and d_in > 1.0:
                handle_mask.add((x, y))

    wicker_union = belly_mask | spout_mask | handle_mask

    # Render broad right loop handle
    for (x, y) in handle_mask - belly_mask:
        if is_boundary(wicker_union, x, y, w, h):
            set_px(img, x, y, c_rgba("cha", 0))
        else:
            ny = (y - 18.0) / 7.0
            nx = (x - 25.5) / 5.0
            lit = -0.45 * nx - 0.7 * ny + 0.25
            if lit > 0.55:
                base = 7
            elif lit > 0.30:
                base = 6
            elif lit > 0.05:
                base = 5
            elif lit > -0.20:
                base = 4
            else:
                base = 2
            if (x + y) % 3 == 0:
                base = max(1, base - 1)
            set_px(img, x, y, c_rgba("cha", base))

    # Render stubby woven spout on the left
    for (x, y) in spout_mask - belly_mask:
        if is_boundary(wicker_union, x, y, w, h):
            set_px(img, x, y, c_rgba("cha", 0))
        elif (x, y) in ((2, 13), (3, 13)):
            set_px(img, x, y, c_rgba("cha", 0 if x == 3 else 1))
        elif (x, y) in spout_mouth and y <= 12:
            set_px(img, x, y, c_rgba("cha", 7))
        elif (x, y) in spout_mouth and y == 14 and x in (2, 3):
            set_px(img, x, y, c_rgba("cha", 6))
        else:
            cross = (x - 2.8) * 0.55 + (y - 13.6) * (-0.45)
            rib = (x + y) % 2
            if cross < -0.3:
                idx = 6 - rib
            elif cross < 0.8:
                idx = 5 - rib
            else:
                idx = 3 - rib
            set_px(img, x, y, c_rgba("cha", max(1, min(7, idx))))

    # Render plump teapot wicker basket belly, rolled front rim, and foot ring
    for (x, y) in belly_mask:
        norm_x = min(1.0, abs(x - 14.5) / 9.5)
        y_rim_top = int(round(11.4 + 3.4 * math.sqrt(max(0.0, 1.0 - norm_x * norm_x))))
        y_bot_curve = int(round(25.4 + 2.3 * math.sqrt(max(0.0, 1.0 - (abs(x - 14.5) / 7.8) ** 2))))

        if is_boundary(wicker_union, x, y, w, h) or y == y_rim_top:
            set_px(img, x, y, c_rgba("cha", 0))
            continue

        # Subtle structural seam where spout/handle meet belly
        if ((x - 1, y) in spout_mask and x == 5) or ((x + 1, y) in handle_mask and x >= 23):
            set_px(img, x, y, c_rgba("cha", 1))
            continue

        nx = (x - 14.5) / 9.8
        ny = (y - 19.0) / 8.5
        nz = math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx * 0.85 + ny * ny * 0.45)))
        dot = -0.58 * nx - 0.38 * ny + 0.65 * nz

        # Rolled braided front rim
        if y in (y_rim_top + 1, y_rim_top + 2):
            if dot > 0.58:
                base = 7
            elif dot > 0.35:
                base = 6
            elif dot > 0.12:
                base = 5
            else:
                base = 3
            if (x + y) % 2 == 0:
                base = max(2, base - 1)
            set_px(img, x, y, c_rgba("cha", base))
        elif y == y_rim_top + 3:
            # Shadow crease directly beneath rolled rim
            set_px(img, x, y, c_rgba("cha", 2 if nx < 0.1 else 1))
        elif y == y_bot_curve - 1:
            # Coiled foot ring at base
            base = 5 if nx < -0.2 else (4 if nx < 0.25 else 2)
            if x % 2 == 0:
                base = max(1, base - 1)
            set_px(img, x, y, c_rgba("cha", base))
        else:
            # 3D curved wicker basket weave across teapot belly
            y_rel = y - y_rim_top
            course = y_rel // 2
            is_course_groove = (y_rel % 2 == 1)
            cell = (x + 2 * (course % 2)) % 4

            if dot > 0.62:
                base = 6
            elif dot > 0.40:
                base = 5
            elif dot > 0.16:
                base = 4
            elif dot > -0.08:
                base = 3
            else:
                base = 2

            if cell == 0:
                idx = max(1, base - 2)
            elif is_course_groove:
                idx = max(1, base - 1)
            elif cell == 2 and dot > 0.50:
                idx = min(7, base + 1)
            else:
                idx = base

            set_px(img, x, y, c_rgba("cha", idx))

    return img


def draw_ice_cake_stand():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Cool dark contact shadow under flared ice foot
    for y in range(27, 31):
        for x in range(8, 24):
            d = ((x - 15.5) / 7.8) ** 2 + ((y - 29.0) / 1.7) ** 2
            if d <= 1.0:
                set_px(img, x, y, c_rgba("tile", 0 if d <= 0.48 else 1))

    # 2. Flared blue ice foot (pedestal stem + 3/4 flared base)
    foot_mask = set()
    for y in range(18, 29):
        for x in range(8, 24):
            if y <= 21:
                if abs(x - 15.5) <= 2.6:
                    foot_mask.add((x, y))
            elif y <= 25:
                flare_rx = 2.6 + (y - 21) * 1.05
                if abs(x - 15.5) <= flare_rx:
                    foot_mask.add((x, y))
            if ((x - 15.5) / 6.9) ** 2 + ((y - 25.8) / 2.35) ** 2 <= 1.0:
                foot_mask.add((x, y))

    for (x, y) in foot_mask:
        if is_boundary(foot_mask, x, y, w, h):
            set_px(img, x, y, c_rgba("glass", 0))
        else:
            nx = (x - 15.5) / 6.5
            if y <= 21:
                idx = 2 if nx < -0.15 else 1
            else:
                if nx < -0.45:
                    idx = 6
                elif nx < -0.10:
                    idx = 5
                elif nx < 0.22:
                    idx = 4
                elif nx < 0.55:
                    idx = 3
                else:
                    idx = 2
                if is_boundary(foot_mask, x, y + 1, w, h) and nx < 0.25:
                    idx = min(6, idx + 1)
            set_px(img, x, y, c_rgba("glass", idx))

    # 3. Scalloped blue ice platter
    top_platter = set()
    cx, cy = 15.5, 12.8
    rx, ry = 13.1, 5.2
    for y in range(7, 20):
        for x in range(2, 30):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            r = math.hypot(dx, dy)
            theta = math.atan2(dy, dx)
            r_limit = 0.89 + 0.12 * abs(math.sin(5.0 * theta))
            if r <= r_limit:
                top_platter.add((x, y))

    platter_mask = set(top_platter)
    for (x, y) in top_platter:
        platter_mask.add((x, y + 1))
        platter_mask.add((x, y + 2))

    for (x, y) in platter_mask:
        if is_boundary(platter_mask, x, y, w, h):
            set_px(img, x, y, c_rgba("glass", 0))
        elif (x, y) in top_platter:
            # Front lip bevel of the scalloped top plane
            if (x, y + 1) not in top_platter:
                set_px(img, x, y, c_rgba("glass", 6 if x < 21 else 5))
                continue

            # Cast shadow on ice platter beneath white ring cake
            in_cake_shadow = (((x - 16.4) / 9.6) ** 2 + ((y - 11.7) / 4.3) ** 2) <= 1.0
            if in_cake_shadow:
                set_px(img, x, y, c_rgba("glass", 2 if x >= 16 else 3))
            else:
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                sheen = (x + 2 * y)
                if sheen in (35, 36, 37, 44, 45) and nx < 0.55:
                    idx = 6
                elif nx * 0.6 + ny * 0.35 < -0.15:
                    idx = 5
                elif nx * 0.6 + ny * 0.35 < 0.35:
                    idx = 4
                else:
                    idx = 3
                set_px(img, x, y, c_rgba("glass", idx))
        else:
            # Scalloped front vertical ice thickness
            if x < 10:
                idx = 5 if x % 3 != 0 else 4
            elif x < 19:
                idx = 4 if x % 3 != 0 else 3
            elif x < 25:
                idx = 3
            else:
                idx = 2
            set_px(img, x, y, c_rgba("glass", idx))

    # 4. Three short icicles hanging along the near scalloped rim
    def add_icicle(x_left, taper_right=False):
        y_candidates = [y for (px, y) in platter_mask if px in (x_left, x_left + 1)]
        if not y_candidates:
            return
        y0 = max(y_candidates)
        # Fuse root seamlessly into near ice rim
        set_px(img, x_left, y0, c_rgba("glass", 6))
        set_px(img, x_left + 1, y0, c_rgba("glass", 4))
        if (x_left - 1, y0) not in platter_mask:
            set_px(img, x_left - 1, y0, c_rgba("glass", 0))
        if (x_left + 2, y0) not in platter_mask:
            set_px(img, x_left + 2, y0, c_rgba("glass", 0))

        # Upper icicle body (2px core + 1px glass[0] outline on both sides)
        set_px(img, x_left - 1, y0 + 1, c_rgba("glass", 0))
        set_px(img, x_left, y0 + 1, c_rgba("glass", 6))
        set_px(img, x_left + 1, y0 + 1, c_rgba("glass", 3))
        set_px(img, x_left + 2, y0 + 1, c_rgba("glass", 0))

        # Lower tapered shaft & sharp tip
        xc = (x_left + 1) if taper_right else x_left
        set_px(img, xc - 1, y0 + 2, c_rgba("glass", 0))
        set_px(img, xc, y0 + 2, c_rgba("glass", 5))
        set_px(img, xc + 1, y0 + 2, c_rgba("glass", 0))
        if not taper_right:
            set_px(img, x_left + 2, y0 + 1, c_rgba("glass", 0))

        set_px(img, xc - 1, y0 + 3, c_rgba("glass", 0))
        set_px(img, xc, y0 + 3, c_rgba("glass", 4))
        set_px(img, xc + 1, y0 + 3, c_rgba("glass", 0))

        set_px(img, xc, y0 + 4, c_rgba("glass", 0))

    add_icicle(8, taper_right=False)
    add_icicle(15, taper_right=False)
    add_icicle(21, taper_right=True)

    # 5. White ring cake on top (true 3D ring extrusion with visible central hole)
    cake_cx, cake_cy = 15.5, 7.3
    outer_rx, outer_ry = 9.1, 4.1
    hole_rx, hole_ry = 3.9, 2.15

    top_ring = set()
    hole_top = set()
    for y in range(2, 13):
        for x in range(6, 26):
            odx = (x - cake_cx) / outer_rx
            ody = (y - cake_cy) / outer_ry
            o_theta = math.atan2(ody, odx)
            o_limit = 0.97 + 0.04 * abs(math.cos(6.0 * o_theta))
            in_outer = math.hypot(odx, ody) <= o_limit

            in_hole = (((x - cake_cx) / hole_rx) ** 2 + ((y - cake_cy) / hole_ry) ** 2) <= 1.0
            if in_outer and not in_hole:
                top_ring.add((x, y))
            elif in_hole:
                hole_top.add((x, y))

    cake_mask = set()
    for (x, y) in top_ring:
        for dy in range(0, 4):
            cake_mask.add((x, y + dy))

    for (x, y) in cake_mask:
        if is_boundary(cake_mask, x, y, w, h):
            set_px(img, x, y, c_rgba("white", 0))
            continue

        if (x, y) in hole_top:
            # Inner cylindrical wall inside the central ring hole
            if (x, y - 1) in top_ring:
                set_px(img, x, y, c_rgba("white", 0))
            else:
                # Inner left wall faces away from top-left light; inner right wall catches light
                if x <= 14:
                    idx = 1
                elif x <= 16:
                    idx = 2
                else:
                    idx = 4
                set_px(img, x, y, c_rgba("white", idx))
        elif (x, y) in top_ring:
            # Front inner rim outline around central hole
            if (x, y - 1) in hole_top and (x, y - 1) not in cake_mask:
                set_px(img, x, y, c_rgba("white", 0))
                continue

            nx = (x - cake_cx) / outer_rx
            ny = (y - cake_cy) / outer_ry
            angle = math.atan2(ny, nx)
            flute = math.cos(10.0 * angle)

            # Crisp specular crest along front-left rim of top ring plane
            if (x, y + 1) not in top_ring and (x, y + 1) not in hole_top and nx < 0.25:
                set_px(img, x, y, c_rgba("white", 6))
                continue

            lit = -0.55 * nx - 0.50 * ny + 0.45
            if lit > 0.62:
                idx = 6
            elif lit > 0.35:
                idx = 5
            else:
                idx = 4

            if flute < -0.45:
                idx = max(3, idx - 1)
            set_px(img, x, y, c_rgba("white", idx))
        else:
            # Fluted front outer wall of the white ring cake
            nx = (x - cake_cx) / outer_rx
            flute = math.cos(10.0 * math.atan2(0.6, nx))
            if nx < -0.45:
                idx = 5
            elif nx < 0.05:
                idx = 4
            elif nx < 0.48:
                idx = 3
            else:
                idx = 2

            if flute < -0.35:
                idx = max(1, idx - 1)
            set_px(img, x, y, c_rgba("white", idx))

    return img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-winter-snow-cushion-stool", 32, 16, draw_snow_cushion_stool()),
        ("fa-winter-knitted-teapot-basket", 32, 32, draw_knitted_teapot_basket()),
        ("fa-winter-ice-cake-stand", 32, 32, draw_ice_cake_stand()),
    ]

    for sprite_id, exp_w, exp_h, img in sprites:
        validate_sprite(img, exp_w, exp_h, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()