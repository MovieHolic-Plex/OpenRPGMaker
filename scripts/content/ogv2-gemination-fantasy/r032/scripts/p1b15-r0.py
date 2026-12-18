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
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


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
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y}) not in palette"
                )


def draw_sheaf_loaf():
    """32x32: A single golden offering loaf shaped like a sheaf lies on a low dark board,
    with three plump wheat ears above a pinched braided waist."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    dw = PAL["darkwood"]
    yl = PAL["yellow"]
    og = PAL["orange"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow under the low dark board & trestle feet
    for x in range(5, 28):
        put_px(img, x, 29, ink[0] if 6 <= x <= 25 else ink[1])
    for x in range(7, 26):
        put_px(img, x, 30, ink[1])
    for x in range(11, 21):
        put_px(img, x, 28, ink[0])
    for y in range(25, 29):
        put_px(img, 29, y, ink[1] if y < 28 else ink[0])

    # 2. Low dark offering board in 3/4 top-down perspective (top plane y=8..23, front face y=24..28)
    def in_board_top(x, y):
        if not (3 <= x <= 28 and 8 <= y <= 23):
            return False
        if (x in (3, 28) and y in (8, 9, 23)) or (x in (4, 27) and y == 8):
            return False
        return True

    for y in range(8, 24):
        for x in range(3, 29):
            if not in_board_top(x, y):
                continue
            is_edge = (
                not in_board_top(x - 1, y)
                or not in_board_top(x + 1, y)
                or not in_board_top(x, y - 1)
            )
            if is_edge:
                put_px(img, x, y, dw[0])
            elif y == 23:
                # Crisp front bevel lip separating top plane from front vertical plank
                put_px(img, x, y, dw[4] if x < 17 else dw[3])
            elif y == 9 or x == 4:
                # Top-left lit bevel
                put_px(img, x, y, dw[5] if (x + y) < 16 else dw[4])
            else:
                # Wood top plane with subtle horizontal grain & top-left lighting
                base = dw[3] if (x + (y - 8) * 1.1) < 28 else dw[2]
                if y in (11, 15, 19) and (x + y) % 5 != 0:
                    base = dw[4] if x < 14 and y < 16 else (dw[2] if base == dw[3] else dw[1])
                put_px(img, x, y, base)

    # Front thickness of the low dark board (y=24..27) + two low wide shrine feet (y=27..28)
    for y in range(24, 28):
        for x in range(3, 29):
            if y == 27 and x in (3, 28):
                continue
            if x in (3, 28) or (y == 27 and not (5 <= x <= 10 or 21 <= x <= 26)):
                put_px(img, x, y, dw[0])
            elif y == 24:
                put_px(img, x, y, dw[2] if x < 18 else dw[1])
            else:
                c = dw[3] if (y == 25 and 5 <= x <= 13) else (dw[2] if x < 17 else dw[1])
                if x in (8, 15, 23) and y == 26:
                    c = dw[1]
                put_px(img, x, y, c)

    # Two low feet protruding at y=27..28
    for fx0, fx1, shade in ((5, 10, dw[2]), (21, 26, dw[1])):
        for x in range(fx0, fx1 + 1):
            put_px(img, x, 28, dw[0])
            if x in (fx0, fx1):
                put_px(img, x, 27, dw[0])
            else:
                put_px(img, x, 27, shade)

    # Precompute sheaf loaf mask for cast shadow onto the dark board
    loaf_mask = set()

    # Helper to build & paint the lower sheaf skirt (flared dough stalks below the pinched waist)
    skirt_pixels = {}
    for y in range(16, 26):
        if y <= 21:
            t_y = (y - 16) / 5.0
            hw = 5.4 + 3.2 * (t_y ** 0.85)
        elif y == 22:
            hw = 8.6
        elif y == 23:
            hw = 7.8
        elif y == 24:
            hw = 6.2
        else:
            hw = 4.0
        for x in range(32):
            dx = x - 15.5
            if abs(dx) <= hw:
                skirt_pixels[(x, y)] = (dx, hw)
                loaf_mask.add((x, y))

    # Helper to rasterize a plump 3/4 wheat ear with individual golden kernel lobes
    def build_wheat_ear(x0, y0, x1, y1, max_r, side_bias):
        ear = {}
        vx, vy = x1 - x0, y1 - y0
        seg_len = math.hypot(vx, vy)
        ux, uy = vx / seg_len, vy / seg_len
        px_v, py_v = -uy, ux  # perpendicular right-hand normal (points up-right / right)
        if px_v < 0:
            px_v, py_v = -px_v, -py_v

        for y in range(1, 17):
            for x in range(3, 29):
                rx, ry = x - x0, y - y0
                along = rx * ux + ry * uy
                if along < -1.0 or along > seg_len + 1.2:
                    continue
                s = max(0.0, min(1.0, along / seg_len))
                perp = rx * px_v + ry * py_v
                env = max_r * (math.sin(math.pi * (0.12 + 0.82 * s)) ** 0.62)
                if along > seg_len:
                    env *= max(0.0, 1.0 - (along - seg_len) / 1.2)
                if abs(perp) <= env + 0.75:
                    ear[(x, y)] = (along, perp, env, s, side_bias)
                    loaf_mask.add((x, y))
        return ear

    left_ear = build_wheat_ear(11.8, 13.8, 6.6, 4.2, 3.05, -1)
    right_ear = build_wheat_ear(19.2, 13.8, 24.4, 4.2, 3.05, 1)
    center_ear = build_wheat_ear(15.5, 13.8, 15.5, 2.5, 3.65, 0)

    for y in range(13, 18):
        for x in range(10, 22):
            loaf_mask.add((x, y))

    # Cast shadow of the loaf onto the darkwood board top plane (offset +1..+2 right, +1 down)
    for (lx, ly) in loaf_mask:
        for ox, oy, col in ((2, 1, dw[1]), (1, 1, dw[0]), (1, 2, dw[0])):
            sx, sy = lx + ox, ly + oy
            if in_board_top(sx, sy) and sy < 23 and sx > 3 and sx < 28 and sy > 8:
                put_px(img, sx, sy, col)

    # 3A. Paint lower sheaf skirt (top plane y=16..20 + thick 3/4 baked front crust wall y=20..25)
    grooves = (-0.60, -0.20, 0.20, 0.60)
    for (x, y), (dx, hw) in skirt_pixels.items():
        is_outline = (
            (x - 1, y) not in skirt_pixels
            or (x + 1, y) not in skirt_pixels
            or (x, y + 1) not in skirt_pixels
            or (y == 16 and (x, y - 1) not in loaf_mask)
        )
        if is_outline:
            put_px(img, x, y, yl[0])
            continue

        t = dx / max(1.0, hw)
        min_g = min(abs(t - g) for g in grooves)
        is_groove = min_g < 0.085

        # Local front-crust height follows rounded sheaf curve
        front_lip_y = 20.3 + 1.1 * (1.0 - t * t)
        if y == 17:
            # Shadow directly beneath the overhanging braided waist
            put_px(img, x, y, og[1] if x > 15 else yl[1])
        elif y < front_lip_y:
            # Top plane of scored sheaf stalks
            if is_groove:
                put_px(img, x, y, og[2] if t < 0 else yl[1])
            else:
                if t < -0.35:
                    c = yl[5] if (y == 19 and min_g > 0.14) else yl[4]
                elif t < 0.18:
                    c = yl[4] if y < 19.5 else yl[3]
                elif t < 0.55:
                    c = yl[3] if y < 19.2 else og[3]
                else:
                    c = og[3] if y < 19.0 else yl[2]
                put_px(img, x, y, c)
        else:
            # 3/4 vertical front crust wall (plump baked sheaf ends)
            depth_front = y - front_lip_y
            if is_groove:
                put_px(img, x, y, yl[0] if depth_front > 1.8 else og[1])
            else:
                if depth_front < 1.0:
                    c = yl[4] if t < -0.25 else (yl[3] if t < 0.3 else og[3])
                elif depth_front < 2.1:
                    c = og[3] if t < 0.2 else og[2]
                else:
                    c = yl[1] if t < 0.0 else og[1]
                put_px(img, x, y, c)

    # 3B. Paint the three plump wheat ears (outer left & right first, center ear nestled in front)
    def paint_ear(ear_dict):
        for (x, y), (along, perp, env, s, side_bias) in ear_dict.items():
            is_border = (
                (x - 1, y) not in ear_dict
                or (x + 1, y) not in ear_dict
                or (x, y - 1) not in ear_dict
                or (x, y + 1) not in ear_dict
            )
            if is_border:
                # Crisp dark toasted bread outline
                put_px(img, x, y, yl[0])
                continue

            # Central furrow and diagonal chevron wheat-kernel pockets
            chevron = (along - 0.45 * abs(perp)) % 2.35
            is_furrow = abs(perp) < 0.48 and 0.15 < s < 0.90
            is_kernel_crease = chevron < 0.58 and 0.10 < s < 0.92

            # 3/4 bottom/right crust thickness on each ear
            right_edge_dist = (env + 0.75) - perp
            is_under_crust = (side_bias >= 0 and right_edge_dist < 1.55) or (
                side_bias == -1 and perp > env * 0.48
            )

            if is_under_crust:
                put_px(img, x, y, og[1] if side_bias == 1 else yl[1])
            elif is_furrow or is_kernel_crease:
                put_px(img, x, y, og[2] if (perp < 0 and side_bias <= 0) else yl[1])
            else:
                # Plump lit wheat-berry lobe
                lit = -perp * 0.55 - side_bias * 0.75 + (1.0 - s) * 0.2
                if lit > 0.75 and chevron > 1.25:
                    c = yl[5]
                elif lit > 0.15:
                    c = yl[4]
                elif lit > -0.55:
                    c = yl[3] if chevron > 1.1 else og[3]
                else:
                    c = og[3] if chevron > 1.2 else yl[2]
                put_px(img, x, y, c)

    paint_ear(left_ear)
    paint_ear(right_ear)
    paint_ear(center_ear)

    # Crisp wheat tip awns on the three ears
    put_px(img, 6, 3, yl[0])
    put_px(img, 15, 2, yl[0])
    put_px(img, 16, 2, yl[0])
    put_px(img, 25, 3, yl[0])

    # 3C. Pinched braided waist (x=10..21, y=13..17) with 3 plump interlocking glazed knots
    for y in range(13, 18):
        for x in range(10, 22):
            if (x in (10, 21) and y in (13, 17)):
                continue
            is_edge = (
                y in (13, 17)
                or x in (10, 21)
                or (y == 14 and x in (10, 21))
                or (y == 16 and x in (10, 21))
            )
            if is_edge:
                if (x in (10, 21)) or y in (13, 17):
                    put_px(img, x, y, yl[0])
                    continue

            # Three distinct diagonal braid twists across x=11..20
            knot_crease = (x + (y - 14)) in (14, 18)
            if knot_crease:
                put_px(img, x, y, yl[1] if y == 14 else og[1])
            elif y == 14:
                # Top-lit glazed braid roll
                if x in (11, 12, 15, 16):
                    put_px(img, x, y, yl[5] if x in (12, 15) else yl[4])
                else:
                    put_px(img, x, y, yl[4] if x == 19 else yl[3])
            elif y == 15:
                if x in (11, 12, 15):
                    put_px(img, x, y, yl[4])
                elif x in (16, 19):
                    put_px(img, x, y, yl[3])
                else:
                    put_px(img, x, y, og[3])
            else:  # y == 16 lower front roll of braid
                put_px(img, x, y, og[2] if x < 17 else og[1])

    return img


def draw_robe_chest():
    """48x32: A red lacquer robe chest stands open under a scalloped fan-shaped lid,
    with a broad white ceremonial sash trailing over the front lip."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    mp = PAL["maple"]
    rd = PAL["red"]
    yl = PAL["yellow"]
    wh = PAL["white"]
    cw = PAL["coolwhite"]
    dw = PAL["darkwood"]
    st = PAL["straw"]
    ink = PAL["ink"]

    # 1. Grounded contact shadow under bracket feet and recessed apron
    for x in range(6, 42):
        put_px(img, x, 29, ink[0])
    for x in range(5, 43):
        put_px(img, x, 30, ink[0] if (6 <= x <= 12 or 35 <= x <= 41) else ink[1])
    for x in range(13, 35):
        put_px(img, x, 28, ink[0])
    for y in range(24, 30):
        put_px(img, 42, y, ink[1] if y < 28 else ink[0])

    # 2. Scalloped fan-shaped lid standing open behind the back rim (y=1..13, x=3..44)
    cx, cy = 23.5, 14.5
    rx_fan, ry_fan = 21.0, 13.0
    max_ang = 1.12
    num_scallops = 7
    scallop_w = (2.0 * max_ang) / num_scallops

    lid_mask = {}
    for y in range(1, 14):
        for x in range(2, 46):
            dx = (x - cx) / rx_fan
            dy = (y - cy) / ry_fan
            if dy >= 0:
                continue
            r = math.hypot(dx, dy)
            ang = math.atan2(dx, -dy)
            if abs(ang) > max_ang:
                continue
            idx_f = (ang + max_ang) / scallop_w
            s_idx = min(num_scallops - 1, max(0, int(idx_f)))
            u_s = idx_f - s_idx  # 0..1 across individual scallop
            r_outer = 0.87 + 0.13 * (math.sin(math.pi * u_s) ** 0.72)
            if r <= r_outer:
                lid_mask[(x, y)] = (r, r_outer, ang, s_idx, u_s)

    for (x, y), (r, r_outer, ang, s_idx, u_s) in lid_mask.items():
        is_outline = (
            (x - 1, y) not in lid_mask
            or (x + 1, y) not in lid_mask
            or (x, y - 1) not in lid_mask
        )
        if is_outline:
            put_px(img, x, y, mp[0])
            continue

        # 3/4 top rim bevel just beneath the scalloped upper outline
        is_top_bevel = (x, y - 2) not in lid_mask and r > r_outer - 0.12
        # Gold maki-e scalloped trim arc & radial fan ribs
        is_gold_arc = abs(r - (r_outer - 0.17)) < 0.048 and r > 0.45
        is_rib = (u_s < 0.085 or u_s > 0.915) and 0.24 < r < (r_outer - 0.19)

        # Central golden fan-hinge half-medallion at base of fan
        med_d = math.hypot((x - 23.5) / 4.2, (y - 13.0) / 2.4)
        if med_d <= 1.0:
            if med_d > 0.78:
                put_px(img, x, y, yl[0])
            elif x < 23.5:
                put_px(img, x, y, yl[5] if y < 12 else yl[4])
            else:
                put_px(img, x, y, yl[3] if y < 12 else yl[2])
            continue

        if is_top_bevel:
            put_px(img, x, y, rd[5] if ang < -0.25 else (rd[4] if ang < 0.4 else rd[3]))
        elif is_gold_arc:
            put_px(img, x, y, yl[4] if ang < -0.15 else (yl[3] if ang < 0.45 else yl[2]))
        elif is_rib:
            put_px(img, x, y, yl[3] if ang < 0.1 else yl[2])
        else:
            # Fluted 3D fan pleat shading + global top-left to bottom-right lighting
            pleat_light = (0.5 - u_s) * 0.9 - ang * 0.75 + (r_outer - r) * 0.2
            if pleat_light > 0.62:
                c = rd[4]
            elif pleat_light > 0.12:
                c = rd[3]
            elif pleat_light > -0.35:
                c = rd[2]
            else:
                c = mp[2] if ang > 0.35 else mp[3]
            put_px(img, x, y, c)

    # 3. Open Chest Top Plane & Recessed Interior Cavity (x=6..41, y=12..19)
    fill_rect(img, 6, 12, 41, 19, mp[0])

    # Back lacquer hinge rim (y=13) + left/right thick walls + front lip (y=18)
    for x in range(7, 41):
        put_px(img, x, 13, rd[3] if x < 24 else rd[2])
        put_px(img, x, 18, rd[5] if x < 16 else (rd[4] if x < 28 else rd[3]))

    for y in range(13, 19):
        for x in (7, 8, 9):
            c = rd[5] if (x == 7 and y < 16) else (rd[4] if x < 9 else rd[3])
            put_px(img, x, y, c)
        for x in (38, 39, 40):
            c = rd[3] if x == 38 else (rd[2] if y < 16 else mp[3])
            put_px(img, x, y, c)

    # Two golden hinge plates along the back rim
    for hx0 in (13, 32):
        for x in range(hx0, hx0 + 3):
            put_px(img, x, 12, yl[0])
            put_px(img, x, 13, yl[4] if x == hx0 else (yl[3] if hx0 < 24 else yl[2]))

    # Recessed open chest interior (x=10..37, y=14..17) holding folded ceremonial robes
    fill_rect(img, 10, 14, 37, 17, dw[0])
    for x in range(10, 38):
        put_px(img, x, 14, mp[0])

    # Left folded under-robe stack (x=11..17, y=15..17)
    for y in range(15, 18):
        for x in range(11, 18):
            if x == 11 or y == 15:
                put_px(img, x, y, cw[1] if x > 11 else cw[0])
            elif y == 16:
                put_px(img, x, y, cw[4] if x < 15 else cw[3])
            else:
                put_px(img, x, y, yl[3] if x in (13, 16) else cw[2])

    # Right folded crimson & gold brocade robe stack (x=29..36, y=15..17)
    for y in range(15, 18):
        for x in range(29, 37):
            if x == 36 or y == 15:
                put_px(img, x, y, mp[1] if y == 15 else dw[1])
            elif y == 16:
                put_px(img, x, y, mp[3] if x < 33 else mp[2])
            else:
                put_px(img, x, y, st[3] if x in (31, 34) else mp[2])

    # 4. Red Lacquer Chest Front Face, Recessed Panels, Gold Fittings & Bracket Feet (y=20..29)
    fill_rect(img, 6, 20, 41, 27, mp[0])
    # Bracket feet left (x=6..12, y=27..29) and right (x=35..41, y=27..29)
    fill_rect(img, 6, 27, 12, 29, mp[0])
    fill_rect(img, 35, 27, 41, 29, mp[0])

    for y in range(20, 27):
        for x in range(7, 41):
            if y == 20:
                # Overhang shadow under the chest front lip
                put_px(img, x, y, mp[1] if x < 28 else mp[0])
            else:
                if x < 18:
                    put_px(img, x, y, rd[3] if (x + y) < 38 else rd[2])
                elif x > 28:
                    put_px(img, x, y, rd[2] if x < 34 and y < 24 else mp[2])
                else:
                    put_px(img, x, y, mp[2])

    # Carved bracket feet interior fill
    for x in range(7, 12):
        put_px(img, x, 27, rd[2] if x < 10 else mp[2])
        put_px(img, x, 28, mp[2] if x < 10 else mp[1])
    for x in range(36, 41):
        put_px(img, x, 27, mp[2])
        put_px(img, x, 28, mp[1])

    # Left & Right recessed lacquer cabinet panels
    def draw_recessed_panel(px0, px1, is_left):
        for y in range(22, 26):
            for x in range(px0, px1 + 1):
                if y == 22 or x == px0:
                    put_px(img, x, y, mp[1] if is_left else mp[0])
                elif y == 25 or x == px1:
                    put_px(img, x, y, rd[4] if is_left else rd[2])
                else:
                    put_px(img, x, y, rd[2] if is_left else mp[1])

    draw_recessed_panel(10, 16, True)
    draw_recessed_panel(31, 37, False)

    # Golden temple corner brackets (upper & lower corners of the chest front)
    def draw_gold_corner(gx, gy, dx_dir, dy_dir, bright):
        c_hi = yl[5] if bright else yl[3]
        c_mid = yl[4] if bright else yl[2]
        c_lo = yl[2] if bright else yl[1]
        put_px(img, gx, gy, c_hi)
        put_px(img, gx + dx_dir, gy, c_mid)
        put_px(img, gx + 2 * dx_dir, gy, yl[0])
        put_px(img, gx, gy + dy_dir, c_mid)
        put_px(img, gx, gy + 2 * dy_dir, c_lo)
        put_px(img, gx + dx_dir, gy + dy_dir, yl[0])

    draw_gold_corner(7, 21, 1, 1, True)
    draw_gold_corner(7, 26, 1, -1, True)
    draw_gold_corner(40, 21, -1, 1, False)
    draw_gold_corner(40, 26, -1, -1, False)

    # 5. Broad White Ceremonial Sash emerging from open chest & trailing over front lip
    # Cast shadow of the trailing sash onto the red lacquer front face to its right
    for y in range(20, 28):
        sx = 29 if y < 22 else 30
        put_px(img, sx, y, mp[0] if y < 25 else mp[1])

    # A. Top plane of sash folded inside the open chest (x=18..28, y=14..17)
    for y in range(14, 18):
        for x in range(18, 29):
            if x in (18, 28) or y == 14:
                put_px(img, x, y, wh[0])
            else:
                if x in (21, 25):
                    c = wh[2] if y < 17 else wh[3]
                elif y == 15:
                    c = wh[2] if x > 24 else wh[3]
                elif y == 16:
                    c = wh[4] if x < 24 else wh[3]
                else:
                    c = wh[5] if x < 24 else wh[4]
                put_px(img, x, y, c)

    # B. Sash rolling up and over the front chest lip (x=18..28, y=18..19)
    for y in (18, 19):
        for x in range(18, 29):
            if x in (18, 28):
                put_px(img, x, y, wh[0])
            elif x == 24:
                put_px(img, x, y, wh[4])
            elif x == 20:
                put_px(img, x, y, wh[5])
            else:
                put_px(img, x, y, wh[6] if (x < 25 or y == 18) else wh[5])

    # C. Broad vertical sash drape trailing down the front face (y=20..29, flaring to x=17..29)
    for y in range(20, 30):
        x_left = 18 if y < 22 else 17
        x_right = 28 if y < 22 else 29
        for x in range(x_left, x_right + 1):
            if y == 29 and x in (17, 29):
                continue
            is_edge = (
                x in (x_left, x_right)
                or y == 29
                or (y == 28 and x in (17, 29))
                or (y == 22 and x in (17, 29))
            )
            if is_edge:
                put_px(img, x, y, wh[0])
                continue

            # Ceremonial crimson-and-gold woven temple band near bottom hem (y=26)
            if y == 26:
                if x in (20, 24):
                    put_px(img, x, y, yl[2])
                elif x in (19, 22, 26):
                    put_px(img, x, y, rd[3] if x < 25 else rd[2])
                else:
                    put_px(img, x, y, yl[4] if x < 24 else yl[3])
                continue

            # Subtle silk tassel slits at y=28
            if y == 28:
                put_px(img, x, y, wh[2] if x % 2 == 0 else (wh[5] if x < 24 else wh[4]))
                continue

            # Sculpted vertical cloth folds with top-left illumination
            if y == 20:
                # Slight crease right beneath the curved lip bend
                c = wh[4] if x in (19, 21, 22, 23) else (wh[2] if x in (20, 24, 27) else wh[3])
            else:
                if x in (18, 19):
                    c = wh[6] if (x == 19 and y < 25) else wh[5]
                elif x == 20:
                    c = wh[3]
                elif x in (21, 22, 23):
                    c = wh[6] if (x in (21, 22) and y < 26) else wh[5]
                elif x == 24:
                    c = wh[2] if y > 23 else wh[3]
                elif x in (25, 26):
                    c = wh[5] if (x == 25 and y < 24) else wh[4]
                else:  # x in (27, 28)
                    c = wh[3] if x == 27 else wh[2]
            put_px(img, x, y, c)

    return img


def draw_sunflower_oil_lamp():
    """32x32: A squat bronze oil lamp spreads eight blunt sunflower petals around a dark
    central well, with one thick wick burning at the front."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ch = PAL["cha"]
    yl = PAL["yellow"]
    og = PAL["orange"]
    cr = PAL["cream"]
    dw = PAL["darkwood"]
    ink = PAL["ink"]

    # 1. Soft grounded contact shadow beneath the squat ring foot
    for x in range(8, 24):
        put_px(img, x, 29, ink[0] if 10 <= x <= 21 else ink[1])
    for x in range(10, 22):
        put_px(img, x, 30, ink[1])
    for x in (7, 8, 23, 24):
        put_px(img, x, 28, ink[1])

    # 2. Squat bronze reservoir bowl & moulded base ring (y=20..28, x=6..25)
    for y in range(20, 29):
        if y <= 22:
            hw = 9.6
        elif y == 23:
            hw = 9.2
        elif y == 24:
            hw = 8.4
        elif y == 25:
            hw = 7.2
        elif y == 26:
            hw = 5.8
        elif y == 27:
            hw = 6.6  # flared bronze foot ring
        else:
            hw = 5.6

        for x in range(32):
            dx = x - 15.5
            if abs(dx) > hw:
                continue
            is_edge = (
                abs(dx - (-hw)) < 1.0
                or abs(dx - hw) < 1.0
                or y == 28
                or (y == 26 and abs(dx) > 5.0)
            )
            if is_edge:
                put_px(img, x, y, ch[0])
            elif y == 27:
                # Moulded foot ring catching top-left light
                t = dx / hw
                if t < -0.35:
                    c = ch[6]
                elif t < 0.15:
                    c = ch[5]
                elif t < 0.55:
                    c = ch[3]
                else:
                    c = ch[2]
                put_px(img, x, y, c)
            else:
                # Rounded squat bronze belly shaded under the overhanging petals
                t = dx / hw
                if y <= 22:
                    c = ch[2] if t < 0 else ch[1]
                elif t < -0.45:
                    c = ch[6] if y == 24 else ch[5]
                elif t < -0.05:
                    c = ch[5] if y == 24 else ch[4]
                elif t < 0.38:
                    c = ch[3]
                else:
                    c = ch[2] if t < 0.7 else ch[1]
                put_px(img, x, y, c)

    # 3. Eight blunt sunflower petals + raised seeded collar + dark central well (3/4 top plane)
    cx, cy = 15.5, 13.0
    y_aspect = 0.52

    top_plane = {}
    for y in range(4, 24):
        for x in range(1, 31):
            u = x - cx
            v = (y - cy) / y_aspect
            r = math.hypot(u, v)

            if r <= 6.8:
                top_plane[(x, y)] = ("center", r, u, v, -1, 0.0, 0.0)
                continue

            # Test against the 8 radial blunt sunflower petals
            best_k = -1
            best_along = 0.0
            best_across = 0.0
            for k in range(8):
                th = k * (math.pi / 4.0)
                ct, st_a = math.cos(th), math.sin(th)
                along = u * ct + v * st_a
                across = -u * st_a + v * ct
                if along < 5.5 or along > 13.35:
                    continue
                w_allow = 2.45 + 0.78 * min(1.0, (along - 5.5) / 3.8)
                if along <= 9.6:
                    in_p = abs(across) <= w_allow * (0.76 + 0.24 * ((along - 5.5) / 4.1))
                else:
                    # Superellipse blunt tip so every sunflower ray has a broad, blunt cap
                    val = ((along - 9.6) / 3.65) ** 3.2 + (abs(across) / w_allow) ** 3.2
                    in_p = val <= 1.0
                if in_p:
                    if best_k == -1 or abs(across) < abs(best_across):
                        best_k = k
                        best_along = along
                        best_across = across

            if best_k != -1:
                top_plane[(x, y)] = ("petal", r, u, v, best_k, best_along, best_across)

    # Extrude petals downward by 2px for 3/4 thick cast-bronze petal walls
    petal_wall = {}
    for (x, y) in list(top_plane.keys()):
        for dy in (1, 2):
            ny = y + dy
            if (x, ny) not in top_plane:
                if (x, ny) not in petal_wall or dy < petal_wall[(x, ny)][0]:
                    petal_wall[(x, ny)] = (dy, top_plane[(x, y)][4])

    for (x, y), (dy, k) in petal_wall.items():
        is_bottom_edge = (x, y + 1) not in top_plane and (x, y + 1) not in petal_wall
        is_side_edge = (
            ((x - 1, y) not in top_plane and (x - 1, y) not in petal_wall)
            or ((x + 1, y) not in top_plane and (x + 1, y) not in petal_wall)
        )
        if is_bottom_edge or is_side_edge or dy == 2:
            put_px(img, x, y, ch[0])
        else:
            if x < 11:
                put_px(img, x, y, ch[4])
            elif x < 18:
                put_px(img, x, y, ch[3])
            elif x < 23:
                put_px(img, x, y, ch[2])
            else:
                put_px(img, x, y, ch[1])

    # Render top plane: 8 blunt petals, beaded sunflower collar, and dark central oil well
    for (x, y), (kind, r, u, v, k, along, across) in top_plane.items():
        is_top_outline = (
            ((x - 1, y) not in top_plane and (x - 1, y) not in petal_wall)
            or ((x + 1, y) not in top_plane and (x + 1, y) not in petal_wall)
            or ((x, y - 1) not in top_plane)
            or ((x, y + 1) not in top_plane and (x, y + 1) not in petal_wall)
        )
        if is_top_outline:
            put_px(img, x, y, ch[0])
            continue

        if kind == "petal":
            # Notch separation crease between adjacent petals near the collar
            notch_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (nx, ny) not in top_plane and r < 9.5:
                    notch_edge = True
                    break
            if notch_edge and y <= cy + 2:
                put_px(img, x, y, ch[0])
                continue

            # Directional top-left light + central embossed petal groove + warm front candlelight
            sun_lit = (-u * 0.65 - v * 0.65) / 13.0
            rib_groove = abs(across) < 0.62 and 7.4 < along < 11.8
            candle_warmth = (y >= 15 and abs(x - 15.5) <= 6.5 and along < 10.5)

            if rib_groove:
                c = ch[3] if sun_lit > 0 else ch[2]
            elif candle_warmth and sun_lit > -0.35:
                c = yl[3] if abs(x - 15.5) < 4.5 else ch[6]
            elif sun_lit > 0.42:
                c = ch[7] if across < -0.6 else ch[6]
            elif sun_lit > 0.08:
                c = ch[6] if across < 0 else ch[5]
            elif sun_lit > -0.28:
                c = ch[5] if across < 0 else ch[4]
            else:
                c = ch[3] if across < 0 else ch[2]
            put_px(img, x, y, c)

        else:
            # Central sunflower collar (5.2 <= r <= 6.8) and dark central oil well (r < 5.2)
            if r >= 5.15:
                # Seeded bronze sunflower collar ring
                ang = math.atan2(v, u)
                bead = int(round((ang + math.pi) / (math.pi / 10.0))) % 2 == 0
                if y >= 15 and abs(x - 15.5) <= 4.5:
                    c = yl[4] if bead else ch[5]
                elif u + v < -1.5:
                    c = ch[7] if bead else ch[5]
                elif u + v < 3.0:
                    c = ch[6] if bead else ch[3]
                else:
                    c = ch[4] if bead else ch[2]
                put_px(img, x, y, c)
            else:
                # Dark central oil well!
                if y == 10:
                    # Recessed inner back bronze wall under the collar overhang
                    put_px(img, x, y, ch[1] if x < 16 else ch[2])
                elif r > 4.45 and y == 11:
                    put_px(img, x, y, dw[1] if x < 16 else ch[1])
                else:
                    # Deep dark oil pool with subtle warm flame glint near front
                    if y in (14, 15) and 13 <= x <= 18:
                        put_px(img, x, y, og[2] if (y == 15 and 14 <= x <= 17) else og[1])
                    elif (x + y) % 4 == 0 and x < 15:
                        put_px(img, x, y, dw[1])
                    else:
                        put_px(img, x, y, dw[0] if y < 13 else ink[0])

    # 4. One thick braided wick resting at the front lip onto the front petal (x=13..18, y=18..21)
    for y in range(18, 22):
        for x in range(13, 19):
            if y == 21 and x in (13, 18):
                continue
            if x in (13, 18) or y == 21:
                put_px(img, x, y, cr[0])
            elif y == 18:
                # Charred burning neck of the thick wick
                put_px(img, x, y, og[2] if x in (15, 16) else dw[1])
            elif y == 19:
                put_px(img, x, y, dw[0] if x == 17 else (cr[3] if x == 15 else cr[2]))
            else:  # y == 20 braided oil-soaked cotton front tip
                put_px(img, x, y, cr[4] if x in (14, 16) else cr[3])

    # 5. Bright teardrop flame burning on the front wick (y=12..18, leaving dark well y=10..15 clearly visible behind/around it)
    flame_rows = {
        12: [(15, og[0])],
        13: [(14, og[0]), (15, yl[4]), (16, og[0])],
        14: [(14, og[0]), (15, yl[5]), (16, og[3]), (17, og[0])],
        15: [(13, og[0]), (14, og[3]), (15, yl[5]), (16, yl[4]), (17, og[0])],
        16: [(13, og[0]), (14, og[4]), (15, cr[6]), (16, yl[5]), (17, og[3]), (18, og[0])],
        17: [(13, og[0]), (14, og[3]), (15, cr[6]), (16, cr[6]), (17, og[4]), (18, og[0])],
        18: [(14, og[1]), (15, yl[4]), (16, og[3]), (17, og[1])],
    }
    for fy, row in flame_rows.items():
        for fx, col in row:
            put_px(img, fx, fy, col)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-sheaf-loaf", (32, 32), draw_sheaf_loaf()),
        ("fa-temple-robe-chest", (48, 32), draw_robe_chest()),
        ("fa-temple-sunflower-oil-lamp", (32, 32), draw_sunflower_oil_lamp()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()