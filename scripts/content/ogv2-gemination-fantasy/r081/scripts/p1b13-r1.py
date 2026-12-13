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


def hex_to_rgba(h):
    s = h[1:] if h.startswith("#") else h
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def pset(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def is_border_4(mask, x, y):
    return (
        (x - 1, y) not in mask
        or (x + 1, y) not in mask
        or (x, y - 1) not in mask
        or (x, y + 1) not in mask
    )


def rotated_ellipse_points(cx, cy, rx, ry, angle_rad, w, h):
    pts = set()
    ca = math.cos(angle_rad)
    sa = math.sin(angle_rad)
    rad = max(rx, ry) + 2
    x0 = max(0, int(math.floor(cx - rad)))
    x1 = min(w - 1, int(math.ceil(cx + rad)))
    y0 = max(0, int(math.floor(cy - rad)))
    y1 = min(h - 1, int(math.ceil(cy + rad)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = x - cx
            dy = y - cy
            ux = dx * ca + dy * sa
            uy = -dx * sa + dy * ca
            if (ux / rx) ** 2 + (uy / ry) ** 2 <= 1.0:
                pts.add((x, y))
    return pts


def catmull_rom(p0, p1, p2, p3, t):
    t2 = t * t
    t3 = t2 * t
    return 0.5 * (
        (2.0 * p1)
        + (-p0 + p2) * t
        + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
        + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3
    )


def sample_spline(ctrl_pts, steps_per_seg):
    n = len(ctrl_pts)
    samples = []
    for i in range(n - 1):
        p0 = ctrl_pts[max(0, i - 1)]
        p1 = ctrl_pts[i]
        p2 = ctrl_pts[i + 1]
        p3 = ctrl_pts[min(n - 1, i + 2)]
        for s in range(steps_per_seg):
            t = s / float(steps_per_seg)
            vals = [catmull_rom(p0[k], p1[k], p2[k], p3[k], t) for k in range(len(p1))]
            samples.append(tuple(vals))
    samples.append(ctrl_pts[-1])
    return samples


def validate_sprite(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    w, h = expected_size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: disallowed RGB {(r, g, b)} at ({x}, {y})")


def draw_prickly_pear():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    teal = PAL["teal"]
    midori = PAL["midori"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    cream = PAL["cream"]
    straw = PAL["straw"]
    soil = PAL["soil"]
    darkwood = PAL["darkwood"]

    # Ground contact shadow and small soil clumps beneath slanted paddle base
    draw.rectangle([10, 28, 18, 29], fill=soil[0])
    for y in range(26, 31):
        for x in range(7, 23):
            d = ((x - 14.0) / 7.2) ** 2 + ((y - 28.4) / 2.1) ** 2
            if d <= 1.0:
                if d < 0.48:
                    pset(img, x, y, darkwood[0])
                elif (x + y) % 2 == 0 or d < 0.82:
                    pset(img, x, y, soil[0])
    for px, py, c in [
        (8, 28, soil[1]), (9, 28, soil[2]), (9, 29, soil[0]),
        (19, 28, soil[2]), (20, 28, soil[1]), (18, 29, soil[1]),
    ]:
        pset(img, px, py, c)

    # Broad blue-green cactus paddle growing at a slant in 3/4 top-down perspective
    def pad_slice(bx, by, tx, ty, scale_w):
        pts = set()
        info = {}
        ax = tx - bx
        ay = ty - by
        length = math.hypot(ax, ay)
        ux, uy = ax / length, ay / length
        vx, vy = -uy, ux
        for y in range(5, 30):
            for x in range(2, 30):
                dx = x - bx
                dy = y - by
                s = (dx * ux + dy * uy) / length
                p = dx * vx + dy * vy
                if -0.04 <= s <= 1.04:
                    us = (s + 0.04) / 1.08
                    hw = scale_w * (4.7 + 6.4 * us) * (math.sin(math.pi * us) ** 0.52)
                    if abs(p) <= hw:
                        pts.add((x, y))
                        info[(x, y)] = (us, p, hw)
        return pts, info

    front_mask, front_info = pad_slice(13.2, 27.5, 17.4, 12.2, 1.0)
    top_back_mask, top_info = pad_slice(12.6, 26.8, 16.0, 8.8, 0.98)
    right_side_mask, _ = pad_slice(14.1, 27.8, 18.5, 12.8, 0.97)

    pad_mask = front_mask | top_back_mask | right_side_mask

    for (x, y) in pad_mask:
        if is_border_4(pad_mask, x, y):
            pset(img, x, y, teal[0])
            continue

        in_front = (x, y) in front_mask
        in_top = (x, y) in top_back_mask

        if in_top and not in_front:
            # Fleshy 3/4 top bevel plane above front face
            us, p, hw = top_info[(x, y)]
            rn = p / max(1.0, hw)
            near_front = (
                (x, y + 1) in front_mask
                or (x + 1, y + 1) in front_mask
                or (x, y + 2) in front_mask
            )
            if near_front and rn < 0.45:
                col = teal[5]
            elif rn < 0.28:
                col = teal[4]
            elif rn < 0.68:
                col = teal[3]
            else:
                col = teal[2]
            pset(img, x, y, col)
        elif in_front:
            us, p, hw = front_info[(x, y)]
            rn = p / max(1.0, hw)
            if us < 0.12:
                col = straw[2] if rn < 0.0 else straw[1]
            elif us < 0.18 and (x + y) % 2 == 0:
                col = midori[3] if rn < 0.1 else teal[1]
            else:
                light = (us * 0.62) - (rn * 0.58)
                if us > 0.88 and rn < 0.25:
                    col = teal[5]
                elif light > 0.48:
                    col = teal[4]
                elif light > 0.08:
                    col = teal[3]
                elif light > -0.32:
                    col = teal[2]
                else:
                    col = teal[1]
            pset(img, x, y, col)
        else:
            pset(img, x, y, teal[1])

    # Highlight ridge separating top bevel from front face
    for (x, y) in front_mask:
        if not is_border_4(pad_mask, x, y):
            us, p, hw = front_info[(x, y)]
            if (x, y - 1) in (top_back_mask - front_mask) and p < hw * 0.45:
                pset(img, x, y, teal[5] if p < hw * 0.05 else teal[4])

    # Round floral bud on upper-left shoulder of the paddle
    bud_cup = rotated_ellipse_points(8.4, 9.8, 2.9, 2.3, -0.25, w, h)
    for (x, y) in bud_cup:
        if is_border_4(bud_cup, x, y) and y <= 10:
            pset(img, x, y, teal[0])
        else:
            dx = x - 8.4
            if dx < -0.7:
                pset(img, x, y, teal[4])
            elif dx < 0.8:
                pset(img, x, y, midori[4])
            else:
                pset(img, x, y, teal[1])
    pset(img, 7, 9, midori[6])
    pset(img, 9, 10, teal[2])

    bud_top = rotated_ellipse_points(7.6, 6.4, 3.2, 3.0, -0.2, w, h)
    for (x, y) in bud_top:
        if is_border_4(bud_top, x, y):
            if y >= 8 and (x, y + 1) in bud_cup:
                pset(img, x, y, orange[1] if x >= 8 else yellow[1])
            else:
                pset(img, x, y, yellow[0])
        else:
            dx = x - 7.6
            dy = y - 6.4
            if dx <= -0.4 and dy <= -0.2:
                pset(img, x, y, yellow[5])
            elif dx + dy * 0.6 < 0.2:
                pset(img, x, y, yellow[4])
            elif dx < 0.9 and dy < 0.9:
                pset(img, x, y, orange[4])
            else:
                pset(img, x, y, orange[2])
    pset(img, 8, 6, orange[3])
    pset(img, 8, 5, orange[2])
    pset(img, 6, 5, yellow[5])

    # Large blooming yellow flower on upper-right shoulder of the paddle
    for sx, sy in [(18, 12), (19, 12), (20, 12), (21, 13), (22, 13), (23, 13), (24, 12)]:
        if (sx, sy) in pad_mask and not is_border_4(pad_mask, sx, sy):
            pset(img, sx, sy, teal[1])

    fl_cup = rotated_ellipse_points(21.5, 10.4, 3.2, 2.1, 0.2, w, h)
    for (x, y) in fl_cup:
        if is_border_4(fl_cup, x, y) and y >= 11:
            pset(img, x, y, teal[0])
        else:
            pset(img, x, y, midori[3] if x < 21.5 else teal[1])

    fcx, fcy = 21.6, 6.4
    petal_defs = []
    for k in range(8):
        ang = math.radians(k * 45 + 12)
        px = fcx + 3.6 * math.cos(ang)
        py = fcy + 2.4 * math.sin(ang)
        petal_defs.append((math.sin(ang), ang, px, py))
    petal_defs.sort()

    all_flower = set()
    petal_masks = []
    for s_val, ang, px, py in petal_defs:
        pm = rotated_ellipse_points(px, py, 3.4, 2.35, ang * 0.7, w, h)
        petal_masks.append((s_val, ang, px, py, pm))
        all_flower |= pm

    center_bowl = rotated_ellipse_points(fcx, fcy - 0.1, 3.2, 2.1, 0.08, w, h)
    all_flower |= center_bowl

    for s_val, ang, px, py, pm in petal_masks:
        for (x, y) in pm:
            if is_border_4(all_flower, x, y):
                pset(img, x, y, yellow[0])
                continue
            gx = x - fcx
            gy = y - fcy
            petal_edge = is_border_4(pm, x, y)
            if petal_edge and (gx > -1.0 or gy > 0.5):
                col = yellow[2] if (gx + gy < 2.5) else yellow[1]
            else:
                dist_c = math.hypot(gx / 6.5, gy / 4.5)
                lit = (-gx * 0.45 - gy * 0.55) / 5.0 + (dist_c * 0.35)
                if gy > 2.4 and dist_c > 0.72:
                    col = yellow[2] if gx < 1.0 else yellow[1]
                elif lit > 0.48:
                    col = yellow[5]
                elif lit > 0.12:
                    col = yellow[4]
                elif lit > -0.22:
                    col = yellow[3]
                else:
                    col = yellow[2]
            pset(img, x, y, col)

    # Sunken stamen bowl inside yellow blossom
    for (x, y) in center_bowl:
        gx = x - fcx
        gy = y - (fcy - 0.1)
        if gy < -0.9:
            pset(img, x, y, orange[1])
        elif abs(gx) <= 1.0 and abs(gy) <= 0.7:
            pset(img, x, y, cream[6] if gx <= 0 else yellow[5])
        else:
            if (x + y) % 2 == 0:
                pset(img, x, y, orange[4] if gx + gy > -0.5 else orange[3])
            else:
                pset(img, x, y, orange[2])

    for fx, fy, fc in [
        (20, 8, yellow[4]), (21, 8, yellow[4]), (22, 8, yellow[3]), (23, 8, yellow[3]),
        (19, 9, yellow[3]), (24, 9, yellow[2]),
    ]:
        pset(img, fx, fy, fc)

    # Prickly-pear areoles and pale 1px spines
    areoles = [
        (13, 12, -1, -1),
        (10, 15, -1, 0),
        (15, 16, -1, -1),
        (20, 17, 1, -1),
        (11, 20, -1, 0),
        (16, 21, 1, -1),
        (21, 21, 1, 0),
        (13, 24, -1, 0),
        (17, 25, 1, 0),
    ]
    for ax, ay, sx, sy in areoles:
        if (ax, ay) in pad_mask and (ax, ay) not in all_flower and (ax, ay) not in bud_cup:
            pset(img, ax, ay, teal[0])
            pset(img, ax + sx, ay + sy, cream[5] if ax < 17 else straw[4])

    return img


def draw_rams_horn_branch():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    darkwood = PAL["darkwood"]
    soil = PAL["soil"]

    # Fallen brown branch curling clockwise nearly a full circle on ground
    loop_ctrl = [
        (4.0, 11.0, 2.25),
        (3.5, 7.2, 2.15),
        (6.8, 3.8, 2.08),
        (13.0, 2.6, 2.02),
        (19.0, 3.6, 1.95),
        (21.8, 7.0, 1.88),
        (19.8, 10.8, 1.78),
        (14.8, 12.4, 1.68),
        (10.8, 11.3, 1.48),
        (10.2, 9.8, 1.28),
    ]

    # Thick exterior side limb outside the loop on upper-right
    arm_ctrl = [
        (19.2, 3.8, 1.92),
        (23.5, 3.6, 1.82),
        (27.2, 4.4, 1.68),
        (29.4, 5.2, 1.52),
    ]

    loop_samples = sample_spline(loop_ctrl, 22)
    arm_samples = sample_spline(arm_ctrl, 22)

    all_samples = []
    for idx, (sx, sy, sr) in enumerate(loop_samples):
        nxt = loop_samples[min(len(loop_samples) - 1, idx + 1)]
        prv = loop_samples[max(0, idx - 1)]
        tx, ty = nxt[0] - prv[0], nxt[1] - prv[1]
        tl = max(1e-6, math.hypot(tx, ty))
        all_samples.append((sx, sy, sr, tx / tl, ty / tl, idx * 0.15, False))

    for idx, (sx, sy, sr) in enumerate(arm_samples):
        nxt = arm_samples[min(len(arm_samples) - 1, idx + 1)]
        prv = arm_samples[max(0, idx - 1)]
        tx, ty = nxt[0] - prv[0], nxt[1] - prv[1]
        tl = max(1e-6, math.hypot(tx, ty))
        all_samples.append((sx, sy, sr, tx / tl, ty / tl, idx * 0.18 + 3.0, True))

    branch_mask = set()
    pix_data = {}

    for y in range(h):
        for x in range(w):
            # Maintain distinct separation gap between broken butt and curled inner tip
            if 7 <= x <= 8 and y >= 9:
                continue
            best_d = 999.0
            best_rec = None
            for sx, sy, sr, tx, ty, arc_s, is_arm in all_samples:
                dist = math.hypot(x - sx, y - sy) / sr
                if dist < best_d:
                    best_d = dist
                    best_rec = (sx, sy, sr, tx, ty, arc_s, is_arm)
            if best_d <= 1.0 and best_rec is not None:
                branch_mask.add((x, y))
                pix_data[(x, y)] = best_rec

    # Ground contact shadow beneath fallen branch and outer limb
    for (x, y) in branch_mask:
        if (x, y + 1) not in branch_mask and y + 1 < h:
            col = darkwood[0] if (x + y) % 2 == 0 else soil[0]
            pset(img, x, y + 1, col)
    for sx, sy in [(2, 14), (4, 14), (5, 14), (27, 7), (28, 7), (29, 7)]:
        if (sx, sy) not in branch_mask:
            pset(img, sx, sy, soil[0])

    # Brown bark cylinder shaded in 3/4 top-down light
    for (x, y) in branch_mask:
        if is_border_4(branch_mask, x, y):
            pset(img, x, y, wood[0])
            continue
        sx, sy, sr, tx, ty, arc_s, is_arm = pix_data[(x, y)]
        ny = (y - sy) / max(1.0, sr)
        nx = (x - sx) / max(1.0, sr)
        grain = math.sin(arc_s * 2.4 + ny * 3.1) * 0.14
        shade = -ny * 0.72 - nx * 0.24 + grain
        if shade > 0.36:
            col = wood[6] if (shade > 0.56 and (x + y) % 2 == 0) else wood[5]
        elif shade > 0.04:
            col = wood[4]
        elif shade > -0.26:
            col = wood[3]
        else:
            col = wood[2] if shade > -0.48 else wood[1]
        pset(img, x, y, col)

    # Top-plane bark ridge highlights and limb junction crease
    for hx, hy, hc in [
        (10, 2, wood[6]), (11, 2, wood[5]), (14, 2, wood[6]), (15, 2, wood[5]),
        (7, 3, wood[6]), (4, 6, wood[5]), (4, 7, wood[6]),
        (23, 3, wood[5]), (24, 3, wood[6]), (26, 4, wood[5]),
        (14, 12, wood[4]), (15, 12, wood[5]), (16, 12, wood[4]),
        (18, 4, wood[2]), (21, 5, wood[2]),
    ]:
        if (hx, hy) in branch_mask and not is_border_4(branch_mask, hx, hy):
            pset(img, hx, hy, hc)

    # Weathered outer tip of exterior side limb
    pset(img, 29, 5, cedar[5])
    pset(img, 30, 5, cedar[3])
    pset(img, 30, 6, wood[0])
    pset(img, 29, 6, cedar[2])

    # Pale broken butt at lower-left with jagged splintered wood fibers
    for bx, by, bc in [
        (3, 9, wood[0]), (4, 9, wood[0]), (5, 9, wood[2]),
        (6, 10, wood[2]), (6, 11, wood[1]), (6, 12, wood[0]),
        (5, 13, wood[0]), (4, 14, soil[0]),
    ]:
        pset(img, bx, by, bc)

    pale_butt_pixels = [
        (1, 10, cream[0]),
        (1, 11, cream[5]), (2, 10, cream[5]), (3, 10, cream[6]), (4, 10, cream[4]), (5, 10, cedar[5]),
        (1, 12, wood[0]),  (2, 11, cream[5]), (3, 11, cream[4]), (4, 11, cedar[3]), (5, 11, cream[3]),
        (2, 12, cream[4]), (3, 12, cream[3]), (4, 12, cedar[5]), (5, 12, cedar[3]),
        (2, 13, cream[0]), (3, 13, cream[4]), (4, 13, cream[2]),
        (3, 14, cream[0]),
    ]
    for px, py, pc in pale_butt_pixels:
        pset(img, px, py, pc)

    return img


def draw_copper_leaf(img, tip_x, top_y, side):
    fw = PAL["floorwood"]
    org = PAL["orange"]
    brk = PAL["brick"]

    if side == "L":
        rows = [
            "..OOO..",
            ".OHLLO.",
            "OHLMVMO",
            ".OSSSDO",
            "..OOOO.",
        ]
    else:
        rows = [
            "..OOO..",
            ".OHLLO.",
            "OLVMMSO",
            ".OSSDDO",
            ".OOOO..",
        ]

    cmap = {
        "O": fw[0],
        "H": org[5],
        "L": org[4],
        "M": org[3],
        "V": brk[4],
        "S": fw[2],
        "D": fw[1],
    }

    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                pset(img, tip_x + dx, top_y + dy, cmap[ch])


def draw_copper_leaf_compact(img, tip_x, top_y, side):
    fw = PAL["floorwood"]
    org = PAL["orange"]
    brk = PAL["brick"]

    if side == "L":
        rows = [
            ".OOOO.",
            "OHLLMO",
            ".OSVDO",
            "..OOO.",
        ]
    else:
        rows = [
            ".OOOO.",
            "OHLMMO",
            ".OVSDO",
            ".OOO..",
        ]

    cmap = {
        "O": fw[0],
        "H": org[5],
        "L": org[4],
        "M": org[3],
        "V": brk[4],
        "S": fw[2],
        "D": fw[1],
    }

    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                pset(img, tip_x + dx, top_y + dy, cmap[ch])


def draw_beech_nurse_log():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dw = PAL["darkwood"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    soil = PAL["soil"]
    moss = PAL["moss"]
    fw = PAL["floorwood"]
    org = PAL["orange"]
    cha = PAL["cha"]

    fx, fy, rx_f, ry_f = 15.5, 23.0, 8.2, 6.8
    bx, by, rx_b, ry_b = 35.5, 16.5, 7.3, 5.9

    # Ground contact shadow under short dark nurse log
    steps = 48
    shadow_pts = set()
    for i in range(steps + 1):
        t = i / float(steps)
        cx = fx + (bx - fx) * t
        cy = fy + (by - fy) * t + 1.4
        rx = rx_f + (rx_b - rx_f) * t + 0.8
        ry = ry_f + (ry_b - ry_f) * t
        for y in range(18, 32):
            for x in range(5, 45):
                if y >= cy + ry * 0.45:
                    if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.04:
                        shadow_pts.add((x, y))
    for (x, y) in shadow_pts:
        pset(img, x, y, dw[0] if (x + y) % 2 == 0 else soil[0])

    # Short dark log cylinder with round end facing forward and split top trough
    log_mask = set()
    front_face_mask = set()
    pixel_slice = {}

    for i in range(steps, -1, -1):
        t = i / float(steps)
        cx = fx + (bx - fx) * t
        cy = fy + (by - fy) * t
        rx = rx_f + (rx_b - rx_f) * t
        ry = ry_f + (ry_b - ry_f) * t

        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(h - 1, int(math.ceil(cy + ry + 1)))

        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = x - cx
                dy = y - cy
                nd2 = (dx / rx) ** 2 + (dy / ry) ** 2
                if nd2 <= 1.0:
                    ny = dy / ry
                    nx = dx / rx
                    v_half_w = max(0.0, (-ny - 0.08) * 0.36)
                    in_v_notch = (ny < -0.70) and (abs(nx) < v_half_w * 0.95)
                    if in_v_notch:
                        continue
                    log_mask.add((x, y))
                    in_split_trough = (ny < -0.10) and (abs(nx) <= v_half_w + 0.09)
                    pixel_slice[(x, y)] = (t, nx, ny, nd2, in_split_trough, v_half_w)
                    if i == 0:
                        front_face_mask.add((x, y))

    for (x, y) in log_mask:
        if is_border_4(log_mask, x, y):
            pset(img, x, y, dw[0])
            continue

        t, nx, ny, nd2, in_split, v_hw = pixel_slice[(x, y)]

        if (x, y) in front_face_mask:
            r = math.sqrt(nd2)
            if in_split:
                if abs(nx) < v_hw * 0.48:
                    col = dw[0] if ny > -0.45 else soil[0]
                elif nx > 0:
                    col = wood[4] if ny < -0.35 else dw[5]
                else:
                    col = dw[1]
            elif r > 0.82:
                col = dw[2] if (nx + ny < -0.2) else dw[1]
            else:
                ring_wave = math.sin(r * 17.5)
                lit = (-nx * 0.35 - ny * 0.45)
                radial_crack = (
                    (nx < -0.15 and abs(ny - 0.15) < 0.09)
                    or (abs(nx - 0.05) < 0.07 and 0.0 <= ny <= 0.45)
                )
                if r < 0.14 or radial_crack:
                    col = dw[1]
                elif ring_wave > 0.45:
                    col = soil[3] if lit > 0.05 else dw[4]
                elif ring_wave < -0.45:
                    col = dw[2] if lit < 0.0 else dw[3]
                else:
                    if lit > 0.18:
                        col = dw[5]
                    elif lit > -0.12:
                        col = dw[4]
                    else:
                        col = dw[3]
            pset(img, x, y, col)
        else:
            if in_split:
                if abs(nx) < v_hw * 0.46:
                    if (x + y) % 3 == 0 and ny < -0.45:
                        col = soil[1]
                    else:
                        col = soil[0] if (x % 2 == 0) else dw[0]
                elif nx > 0:
                    col = wood[4] if ny < -0.48 else dw[5]
                else:
                    col = dw[1]
            else:
                furrow = math.sin(t * 19.0 + ny * 11.0) * 0.16
                if nx < 0 and ny < -0.35:
                    col = dw[5] if furrow > 0.06 else dw[4]
                elif ny < -0.35:
                    col = dw[4] if furrow > 0.02 else dw[3]
                elif ny < 0.18:
                    col = dw[3] if furrow > -0.02 else dw[2]
                elif ny < 0.62:
                    col = dw[2] if furrow > 0.02 else dw[1]
                else:
                    col = dw[1] if furrow > 0.08 else dw[0]
            pset(img, x, y, col)

    # Crisp dark rim separating forward round face from receding bark flank
    for (x, y) in front_face_mask:
        if is_border_4(front_face_mask, x, y) and not is_border_4(log_mask, x, y):
            _, nx, ny, _, in_split, _ = pixel_slice[(x, y)]
            if not in_split:
                pset(img, x, y, dw[1] if (nx + ny < 0.0) else dw[0])

    # Damp moss flecks on dark nurse-log bark
    for mx, my, mc in [
        (26, 20, moss[2]), (27, 20, moss[3]), (27, 21, moss[1]), (28, 20, moss[2]),
        (35, 18, moss[2]), (36, 18, moss[1]),
        (11, 18, moss[2]), (10, 19, moss[1]),
    ]:
        if (mx, my) in log_mask and not is_border_4(log_mask, mx, my):
            pset(img, mx, my, mc)

    # Three beech shoots with paired copper leaves rising in a row along the split top
    # Front-left shoot
    pset(img, 14, 17, dw[0])
    pset(img, 16, 17, soil[1])
    pset(img, 15, 18, dw[0])

    shoot1_stem = [
        (15, 17), (14, 16), (13, 15), (12, 14),
        (11, 13), (11, 12), (11, 11), (11, 10), (11, 9), (11, 8), (11, 7), (11, 6), (11, 5),
    ]
    for sx, sy in shoot1_stem:
        pset(img, sx, sy, cedar[3])
        pset(img, sx + 1, sy, cha[1] if sy < 15 else dw[0])
    pset(img, 11, 4, org[4])
    pset(img, 12, 4, fw[0])
    pset(img, 11, 3, fw[0])
    draw_copper_leaf(img, 4, 11, "L")
    draw_copper_leaf(img, 12, 11, "R")
    draw_copper_leaf(img, 4, 5, "L")
    draw_copper_leaf(img, 12, 5, "R")
    pset(img, 10, 13, fw[2])
    pset(img, 12, 13, fw[2])
    pset(img, 10, 7, fw[2])
    pset(img, 12, 7, fw[2])

    # Middle shoot
    pset(img, 24, 14, dw[0])
    pset(img, 26, 14, soil[1])
    pset(img, 25, 15, dw[0])

    for sy in range(3, 15):
        pset(img, 25, sy, cedar[3])
        pset(img, 26, sy, cha[1] if sy < 13 else dw[0])
    pset(img, 25, 2, org[4])
    pset(img, 26, 2, fw[0])
    pset(img, 25, 1, fw[0])
    draw_copper_leaf(img, 18, 8, "L")
    draw_copper_leaf(img, 26, 8, "R")
    draw_copper_leaf(img, 18, 2, "L")
    draw_copper_leaf(img, 26, 2, "R")
    pset(img, 24, 10, fw[2])
    pset(img, 26, 10, fw[2])
    pset(img, 24, 4, fw[2])
    pset(img, 26, 4, fw[2])

    # Rear-right shoot
    pset(img, 34, 11, dw[0])
    pset(img, 36, 11, soil[1])
    pset(img, 35, 12, dw[0])

    shoot3_stem = [
        (35, 11), (36, 10), (37, 10), (38, 9),
        (39, 8), (39, 7), (39, 6), (39, 5), (39, 4), (39, 3), (39, 2),
    ]
    for sx, sy in shoot3_stem:
        pset(img, sx, sy, cedar[3])
        if sy >= 9:
            pset(img, sx, sy + 1, cha[1])
        else:
            pset(img, sx + 1, sy, cha[1])
    pset(img, 39, 1, org[4])
    pset(img, 40, 1, fw[0])
    pset(img, 39, 0, fw[0])
    draw_copper_leaf(img, 32, 6, "L")
    draw_copper_leaf(img, 40, 6, "R")
    draw_copper_leaf_compact(img, 33, 1, "L")
    draw_copper_leaf_compact(img, 40, 1, "R")
    pset(img, 38, 8, fw[2])
    pset(img, 40, 8, fw[2])
    pset(img, 38, 3, fw[2])
    pset(img, 40, 3, fw[2])

    return img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Missing output directory argument")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-yellow-pear-prickly-pear", (32, 32), draw_prickly_pear()),
        ("fa-rams-horn-branch", (32, 16), draw_rams_horn_branch()),
        ("fa-beech-nurse-log", (48, 32), draw_beech_nurse_log()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()