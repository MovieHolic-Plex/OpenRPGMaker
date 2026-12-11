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
VALID_RGBS = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put_px(img, x, y, rgba):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def get_px(img, x, y):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        return img.getpixel((x, y))
    return (0, 0, 0, 0)


def mask_border_4(mask, w, h):
    border = set()
    for (x, y) in mask:
        if (
            x == 0
            or x == w - 1
            or y == 0
            or y == h - 1
            or (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        ):
            border.add((x, y))
    return border


def draw_pointed_leaf(img, cx, cy, angle_deg, length, half_w, y_scale, ramp, cast_shadow_ramp=None):
    w, h = img.size
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    leaf_pixels = {}

    for y in range(h):
        for x in range(w):
            dx = x - cx
            dy = (y - cy) / y_scale
            u = dx * ca + dy * sa
            v = -dx * sa + dy * ca
            if -0.6 <= u <= length:
                t = max(0.0, min(1.0, (u + 0.6) / (length + 0.6)))
                profile = half_w * (math.sin(math.pi * (t ** 0.68)) * 0.94 + 0.24 * ((1.0 - t) ** 1.8))
                if t >= 0.98:
                    profile = min(profile, 0.45)
                if abs(v) <= profile:
                    leaf_pixels[(x, y)] = (u, v, t, profile)

    if not leaf_pixels:
        return

    mask = set(leaf_pixels.keys())
    if cast_shadow_ramp is not None:
        valid_target = {c[:3] for c in cast_shadow_ramp}
        for (x, y) in mask:
            for sx, sy in ((x, y + 1), (x + 1, y + 1)):
                if (sx, sy) not in mask:
                    cur = get_px(img, sx, sy)
                    if cur[3] == 255 and cur[:3] in valid_target:
                        put_px(img, sx, sy, cast_shadow_ramp[1])

    border = mask_border_4(mask, w, h)
    dir_light = -(ca * 0.7 + sa * y_scale * 0.7)
    norm_light = (-sa * 0.7 + ca * y_scale * 0.7)

    for (x, y), (u, v, t, profile) in leaf_pixels.items():
        if (x, y) in border:
            put_px(img, x, y, ramp[0])
            continue
        side_term = (1.0 if v >= 0 else -1.0) * norm_light * 0.55
        val = 0.52 + 0.26 * dir_light + side_term + 0.14 * (t - 0.35)
        if abs(v) < 0.48 and 0.15 < t < 0.78:
            idx = 2 if val > 0.45 else 1
        else:
            if val > 0.78:
                idx = min(len(ramp) - 1, 6)
            elif val > 0.60:
                idx = min(len(ramp) - 1, 5)
            elif val > 0.44:
                idx = 4
            elif val > 0.28:
                idx = 3
            else:
                idx = 2
        put_px(img, x, y, ramp[idx])


def draw_poinsettia_star(img, cx, cy, outer_angles, inner_angles, outer_len, half_w, y_scale):
    w, h = img.size
    red = PAL["red"]
    yel = PAL["yellow"]
    fol = PAL["foliage"]

    # Outer 6-pointed scarlet bract rosette
    outer_data = {}
    for y in range(h):
        for x in range(w):
            dx = x - cx
            dy = (y - cy) / y_scale
            dist = math.hypot(dx, dy)
            best = None
            for p_idx, ang in enumerate(outer_angles):
                rad = math.radians(ang)
                ca, sa = math.cos(rad), math.sin(rad)
                u = dx * ca + dy * sa
                v = -dx * sa + dy * ca
                if -0.8 <= u <= outer_len:
                    t = max(0.0, min(1.0, (u + 0.8) / (outer_len + 0.8)))
                    prof = half_w * (math.sin(math.pi * (t ** 0.66)) * 0.96 + 0.32 * ((1.0 - t) ** 2.0))
                    if abs(v) <= prof:
                        score = abs(v) / max(0.25, prof)
                        if best is None or score < best[0]:
                            best = (score, p_idx, ang, u, v, t, prof)
            if best is not None:
                outer_data[(x, y)] = best
            elif dist <= 2.1:
                outer_data[(x, y)] = (0.0, 0, outer_angles[0], 0.5, 0.0, 0.1, half_w)

    outer_mask = set(outer_data.keys())
    outer_border = mask_border_4(outer_mask, w, h)

    for (x, y), (score, p_idx, ang, u, v, t, prof) in outer_data.items():
        if (x, y) in outer_border:
            put_px(img, x, y, red[0])
            continue
        rad = math.radians(ang)
        ca, sa = math.cos(rad), math.sin(rad)
        dir_l = -(ca * 0.72 + sa * y_scale * 0.72)
        norm_l = (-sa * 0.72 + ca * y_scale * 0.72)
        blade_l = (1.0 if v >= 0 else -1.0) * norm_l * 0.45
        val = 0.50 + 0.30 * dir_l + blade_l + 0.12 * (t - 0.3)

        if abs(v) < 0.42 and 0.18 < t < 0.74:
            col = red[2] if val >= 0.45 else red[1]
        elif score > 0.78 and t < 0.55:
            col = red[2] if val >= 0.50 else red[1]
        else:
            if val > 0.76:
                col = red[5]
            elif val > 0.53:
                col = red[4]
            elif val > 0.33:
                col = red[3]
            else:
                col = red[2]
        put_px(img, x, y, col)

    # Inner smaller scarlet star petals for layered depth
    inner_len = outer_len * 0.57
    inner_hw = half_w * 0.68
    inner_data = {}
    for y in range(h):
        for x in range(w):
            if (x, y) in outer_border:
                continue
            dx = x - cx
            dy = (y - cy) / y_scale
            best = None
            for p_idx, ang in enumerate(inner_angles):
                rad = math.radians(ang)
                ca, sa = math.cos(rad), math.sin(rad)
                u = dx * ca + dy * sa
                v = -dx * sa + dy * ca
                if 0.0 <= u <= inner_len:
                    t = u / inner_len
                    prof = inner_hw * math.sin(math.pi * (t ** 0.68))
                    if abs(v) <= prof:
                        score = abs(v) / max(0.2, prof)
                        if best is None or score < best[0]:
                            best = (score, ang, u, v, t)
            if best is not None:
                inner_data[(x, y)] = best

    inner_mask = set(inner_data.keys())
    inner_border = mask_border_4(inner_mask, w, h)

    for (x, y), (score, ang, u, v, t) in inner_data.items():
        rad = math.radians(ang)
        ca, sa = math.cos(rad), math.sin(rad)
        dir_l = -(ca * 0.72 + sa * y_scale * 0.72)
        if (x, y) in inner_border and t > 0.35:
            col = red[2] if dir_l > 0.0 else red[1]
        else:
            if dir_l > 0.25:
                col = red[5] if t > 0.35 else red[4]
            elif dir_l > -0.2:
                col = red[4]
            else:
                col = red[3]
        put_px(img, x, y, col)

    # Central golden-yellow & green cyathia buds
    icx, icy = int(round(cx)), int(round(cy))
    bud_offsets = [
        (-1, -1, yel[5]),
        (0, -1, yel[4]),
        (1, -1, fol[5]),
        (-1, 0, yel[4]),
        (0, 0, fol[3]),
        (1, 0, yel[3]),
        (0, 1, yel[0]),
        (1, 1, red[1]),
    ]
    for ox, oy, col in bud_offsets:
        put_px(img, icx + ox, icy + oy, col)


def draw_poinsettia_tub():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wh = PAL["white"]
    st = PAL["steel"]
    so = PAL["soil"]
    fol = PAL["foliage"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow under the square tub
    for x in range(6, 26):
        put_px(img, x, 29, pav[0])
    put_px(img, 5, 29, pav[1])
    put_px(img, 26, 29, pav[1])
    for x in range(7, 25):
        put_px(img, x, 30, pav[1])

    # 2. Square whitewashed wooden tub (3/4 top-down)
    # Top plane rim & dark potting soil
    draw.rectangle([6, 11, 25, 15], fill=wh[4], outline=wh[0])
    draw.rectangle([8, 12, 23, 15], fill=so[1])
    for x in range(9, 22, 2):
        put_px(img, x, 13, so[0])
        put_px(img, x + 1, 14, so[2])

    # Chunky overhanging square rim lip (y=15..17, x=5..26)
    for x in range(5, 27):
        if x in (5, 26):
            put_px(img, x, 15, wh[0])
            put_px(img, x, 16, wh[0])
            put_px(img, x, 17, wh[0])
        else:
            put_px(img, x, 15, wh[6] if x < 16 else wh[5])
            put_px(img, x, 16, wh[5] if x < 14 else (wh[4] if x < 21 else wh[3]))
            put_px(img, x, 17, wh[2] if x < 13 else wh[1])
    put_px(img, 6, 15, wh[0])
    put_px(img, 25, 15, wh[0])

    # Front whitewashed plank face (y=18..28, x=6..25)
    for y in range(18, 29):
        for x in range(6, 26):
            # Recessed bottom apron between square corner feet (x=10..21 at y=28)
            if y == 28 and 10 <= x <= 21:
                put_px(img, x, y, pav[0])
                continue
            if x in (6, 25) or y == 28 or (y == 27 and 10 <= x <= 21) or (y == 28 and x in (9, 22)):
                put_px(img, x, y, wh[0])
                continue

            # Vertical stave plank seams
            if x in (10, 14, 18, 22):
                col = wh[2] if x <= 14 else wh[1]
            elif x < 10:
                col = wh[6] if y < 21 and x == 7 else wh[5]
            elif x < 14:
                col = wh[5] if y < 23 else wh[4]
            elif x < 18:
                col = wh[4] if y < 25 else wh[3]
            elif x < 22:
                col = wh[3] if y < 25 else wh[2]
            else:
                col = wh[2] if x == 23 else wh[1]
            put_px(img, x, y, col)

    # Subtle weathered whitewash wood grain flecks
    for gx, gy, gc in [
        (8, 21, wh[4]),
        (12, 20, wh[3]),
        (12, 25, wh[3]),
        (16, 19, wh[5]),
        (16, 26, wh[2]),
        (20, 21, wh[2]),
        (7, 26, wh[4]),
    ]:
        put_px(img, gx, gy, gc)

    # Horizontal steel hoop strap with rivets (y=23..24)
    for x in range(6, 26):
        if x in (6, 25):
            put_px(img, x, 23, st[0])
            put_px(img, x, 24, st[0])
        else:
            put_px(img, x, 23, st[4] if x < 14 else (st[3] if x < 20 else st[2]))
            put_px(img, x, 24, st[2] if x < 12 else (st[1] if x < 19 else st[0]))
    for rx in (8, 13, 19, 23):
        put_px(img, rx, 23, st[5] if rx < 20 else st[4])

    # 3. Deep foliage bed & upper/side green leaves
    for y in range(7, 16):
        for x in range(6, 26):
            dx = (x - 15.5) / 9.8
            dy = (y - 11.5) / 4.3
            if dx * dx + dy * dy <= 1.0:
                put_px(img, x, y, fol[1] if dx + dy > 0.2 else fol[2])

    upper_leaves = [
        (7.5, 9.5, 196, 6.8, 2.2),
        (7.0, 7.5, 232, 6.2, 2.0),
        (15.2, 7.8, 268, 6.6, 2.3),
        (23.5, 8.2, 315, 6.5, 2.1),
        (24.2, 10.8, 344, 6.6, 2.2),
        (15.6, 14.2, 88, 5.4, 2.0),
    ]
    for lx, ly, ang, length, hw in upper_leaves:
        draw_pointed_leaf(img, lx, ly, ang, length, hw, 0.85, fol)

    # 4. Lower green leaves overlapping the front corners of the whitewashed tub
    corner_leaves = [
        # Front-left corner overlapping leaves
        (9.2, 14.6, 145, 8.2, 2.35),
        (10.5, 15.0, 114, 7.5, 2.15),
        # Front-right corner overlapping leaves
        (21.8, 14.8, 36, 8.2, 2.35),
        (20.6, 15.2, 68, 7.4, 2.15),
    ]
    for lx, ly, ang, length, hw in corner_leaves:
        draw_pointed_leaf(img, lx, ly, ang, length, hw, 0.88, fol, cast_shadow_ramp=wh)

    # 5. Two broad stars of scarlet poinsettia leaves spreading over the tub
    star1_outer = [12, 72, 132, 192, 252, 312]
    star1_inner = [42, 118, 210, 290]
    draw_poinsettia_star(img, 10.2, 9.5, star1_outer, star1_inner, 7.8, 2.42, 0.82)

    star2_outer = [32, 92, 152, 212, 272, 332]
    star2_inner = [62, 138, 232, 310]
    draw_poinsettia_star(img, 21.2, 10.9, star2_outer, star2_inner, 7.6, 2.38, 0.82)

    return img


def draw_gift_sack():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    red = PAL["red"]
    blu = PAL["blue"]
    cwh = PAL["coolwhite"]
    grn = PAL["green"]
    yel = PAL["yellow"]
    pav = PAL["pavement"]

    # 1. Wide opaque contact shadow under the slumped base
    for x in range(5, 27):
        put_px(img, x, 29, pav[0])
    put_px(img, 4, 29, pav[1])
    put_px(img, 27, 29, pav[1])
    for x in range(6, 26):
        put_px(img, x, 30, pav[1])
    for x in (4, 27):
        put_px(img, x, 28, pav[1])

    # 2. Back rim and dark open hollow of the red sack (3/4 top-down ellipse)
    back_mask = set()
    for y in range(8, 17):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.3
            dy = (y - 12.8) / 4.2
            if dx * dx + dy * dy <= 1.0:
                back_mask.add((x, y))
    back_border = mask_border_4(back_mask, 32, 32)
    for (x, y) in back_mask:
        if (x, y) in back_border:
            put_px(img, x, y, red[0])
        elif y <= 10:
            put_px(img, x, y, red[4] if x < 16 else red[3])
        elif y == 11:
            put_px(img, x, y, red[1])
        else:
            put_px(img, x, y, red[0])

    # 3. Tall blue parcel rising on the left inside the open sack mouth
    blue_mask = set()
    blue_face = {}
    for x in range(7, 18):
        if x <= 10:
            y_top = 5 - (x - 7)
        elif x <= 13:
            y_top = 2
        else:
            y_top = 3

        if x <= 10:
            y_ridge = 5
        elif x <= 14:
            y_ridge = 6
        else:
            y_ridge = 6 - (x - 14)

        y_bot = 16 if x <= 14 else 15
        for y in range(y_top, y_bot + 1):
            blue_mask.add((x, y))
            if y <= y_ridge:
                blue_face[(x, y)] = "top"
            elif x <= 14:
                blue_face[(x, y)] = "front"
            else:
                blue_face[(x, y)] = "side"

    blue_border = mask_border_4(blue_mask, 32, 32)
    for (x, y) in blue_mask:
        face = blue_face[(x, y)]
        if (x, y) in blue_border:
            put_px(img, x, y, blu[0])
        elif face == "top":
            put_px(img, x, y, blu[5] if x + y <= 14 else blu[4])
        elif face == "front":
            if (x <= 10 and y == 6) or (11 <= x <= 13 and y == 7):
                put_px(img, x, y, blu[5])
            elif x == 14:
                put_px(img, x, y, blu[2])
            elif x <= 9 and y <= 11:
                put_px(img, x, y, blu[4])
            else:
                put_px(img, x, y, blu[3])
        else:
            put_px(img, x, y, blu[2] if y <= 9 else blu[1])

    # Silver-white wrapping ribbon on the tall blue parcel
    for y in range(6, 16):
        put_px(img, 10, y, cwh[4] if y < 12 else cwh[3])
        put_px(img, 11, y, cwh[3] if y < 12 else cwh[2])
    for rx, ry, rc in [
        (10, 5, cwh[5]),
        (11, 5, cwh[5]),
        (11, 4, cwh[5]),
        (12, 3, cwh[4]),
        (13, 3, cwh[4]),
        (9, 4, cwh[4]),
        (12, 4, cwh[4]),
        (13, 5, cwh[4]),
        (14, 5, cwh[3]),
        (15, 5, cwh[3]),
        (15, 6, cwh[2]),
        (15, 7, cwh[2]),
        (15, 8, cwh[2]),
        (15, 9, cwh[1]),
        (15, 10, cwh[1]),
        (15, 11, cwh[1]),
        (10, 2, blu[0]),
    ]:
        if (rx, ry) in blue_mask and (rx, ry) not in blue_border:
            put_px(img, rx, ry, rc)

    # 4. Shorter emerald parcel on the right breaking the rim
    short_mask = set()
    short_face = {}
    for x in range(14, 26):
        if x <= 17:
            y_top = 13 - (x - 14)
        elif x <= 21:
            y_top = 10
        else:
            y_top = 11

        if x <= 18:
            y_ridge = 12
        elif x <= 22:
            y_ridge = 13
        else:
            y_ridge = 13 - (x - 22)

        y_bot = 17
        for y in range(y_top, y_bot + 1):
            short_mask.add((x, y))
            if y <= y_ridge:
                short_face[(x, y)] = "top"
            elif x <= 22:
                short_face[(x, y)] = "front"
            else:
                short_face[(x, y)] = "side"

    short_border = mask_border_4(short_mask, 32, 32)
    for (x, y) in short_mask:
        face = short_face[(x, y)]
        if (x, y) in short_border:
            put_px(img, x, y, grn[0])
        elif face == "top":
            put_px(img, x, y, grn[4] if x <= 19 else grn[3])
        elif face == "front":
            put_px(img, x, y, grn[3] if x <= 19 else grn[2])
        else:
            put_px(img, x, y, grn[1])

    # Gold ribbon stripe wrapping the shorter parcel
    for y in range(11, 17):
        if (19, y) in short_mask and (19, y) not in short_border:
            put_px(img, 19, y, yel[4])
        if (20, y) in short_mask and (20, y) not in short_border:
            put_px(img, 20, y, yel[3])

    # 5. Slumped red sack front body & rolled open front rim
    row_spans = {
        13: (5, 26),
        14: (5, 26),
        15: (5, 26),
        16: (5, 26),
        17: (4, 27),
        18: (4, 27),
        19: (3, 27),
        20: (3, 28),
        21: (3, 28),
        22: (3, 28),
        23: (3, 28),
        24: (3, 28),
        25: (3, 28),
        26: (4, 27),
        27: (5, 26),
        28: (6, 25),
    }

    def front_rim_top(x):
        if x in (5, 26):
            return 12
        if x in (6, 25):
            return 13
        if x in (7, 8, 23, 24):
            return 14
        return 15

    sack_mask = set()
    for y, (xl, xr) in row_spans.items():
        for x in range(xl, xr + 1):
            if y >= front_rim_top(x):
                sack_mask.add((x, y))

    sack_border = mask_border_4(sack_mask, 32, 32)
    for (x, y) in sack_mask:
        rtop = front_rim_top(x)
        if (x, y) in sack_border:
            put_px(img, x, y, red[0])
            continue

        # Rolled front cuff (2px thick rounded lip + crease line beneath)
        if y == rtop + 1:
            col = red[5] if 7 <= x <= 14 else (red[4] if x <= 21 else red[3])
        elif y == rtop + 2:
            col = red[3] if x <= 17 else red[2]
        elif y == rtop + 3:
            col = red[1] if 7 <= x <= 23 else red[2]
        else:
            # Slumped wide cloth belly shading (top-left light, right/bottom shadow)
            nx = (x - 15.5) / 12.5
            ny = (y - 21.5) / 7.5
            light = -0.62 * nx - 0.45 * ny
            if light > 0.34:
                col = red[5] if (x <= 9 and 19 <= y <= 22) else red[4]
            elif light > 0.04:
                col = red[3]
            elif light > -0.28:
                col = red[2]
            else:
                col = red[1]
        put_px(img, x, y, col)

    # Organic fabric slump creases across the heavy sack belly
    fold1 = [(6, 21), (7, 21), (8, 22), (9, 22), (10, 22), (11, 23), (12, 23), (13, 23), (14, 22)]
    for fx, fy in fold1:
        put_px(img, fx, fy, red[2])
        put_px(img, fx, fy - 1, red[4] if fx <= 11 else red[3])

    fold2 = [(17, 25), (18, 25), (19, 24), (20, 24), (21, 24), (22, 23), (23, 23), (24, 22)]
    for fx, fy in fold2:
        put_px(img, fx, fy, red[1])
        put_px(img, fx, fy - 1, red[3] if fx <= 20 else red[2])

    fold3 = [(8, 25), (9, 26), (10, 26), (11, 26), (12, 26)]
    for fx, fy in fold3:
        put_px(img, fx, fy, red[2])

    # 6. Broad gold bow of the shorter parcel breaking & draping over the rim
    bow_mask = set()
    # Left broad loop (x=13..19, y=7..12)
    for y in range(7, 13):
        for x in range(13, 20):
            dx = (x - 16.0) / 3.3
            dy = (y - 9.6) / 2.7
            if dx * dx + dy * dy <= 1.0:
                bow_mask.add((x, y))
    # Right broad loop (x=21..27, y=7..12)
    for y in range(7, 13):
        for x in range(21, 28):
            dx = (x - 24.0) / 3.3
            dy = (y - 9.6) / 2.7
            if dx * dx + dy * dy <= 1.0:
                bow_mask.add((x, y))
    # Central knot (x=19..21, y=8..11)
    for y in range(8, 12):
        for x in range(19, 22):
            bow_mask.add((x, y))
    # Two notched ribbon tails breaking over the front red sack rim
    left_tail = [
        (17, 12), (18, 12), (19, 12),
        (16, 13), (17, 13), (18, 13),
        (16, 14), (17, 14), (18, 14),
        (15, 15), (16, 15), (17, 15),
        (15, 16), (16, 16), (17, 16),
        (15, 17), (17, 17),
    ]
    right_tail = [
        (21, 12), (22, 12), (23, 12),
        (21, 13), (22, 13), (23, 13),
        (22, 14), (23, 14), (24, 14),
        (22, 15), (23, 15), (24, 15),
        (22, 16), (23, 16), (24, 16),
        (22, 17), (24, 17),
    ]
    for pt in left_tail + right_tail:
        bow_mask.add(pt)

    # Drop shadow on the red sack directly under the ribbon tails
    for tx, ty in [(15, 18), (16, 17), (17, 18), (22, 18), (23, 17), (24, 18)]:
        if (tx, ty) in sack_mask and (tx, ty) not in sack_border:
            put_px(img, tx, ty, red[1])

    bow_border = mask_border_4(bow_mask, 32, 32)
    loop_hollows = {(15, 9), (16, 9), (16, 10), (17, 10), (23, 10), (24, 9), (24, 10), (25, 9)}
    knot_seams = {(18, 9), (18, 10), (22, 9), (22, 10), (19, 11), (20, 11), (21, 11)}

    for (x, y) in bow_mask:
        if (x, y) in bow_border:
            put_px(img, x, y, yel[0])
        elif (x, y) in loop_hollows:
            put_px(img, x, y, yel[0] if x in (16, 24) and y == 10 else yel[1])
        elif (x, y) in knot_seams:
            put_px(img, x, y, yel[1])
        elif 19 <= x <= 21 and 8 <= y <= 10:
            put_px(img, x, y, yel[5] if (x == 19 and y == 9) else yel[4])
        elif y <= 8:
            put_px(img, x, y, yel[5] if x in (15, 16, 23, 24) else yel[4])
        elif y <= 11:
            put_px(img, x, y, yel[4] if x < 20 else yel[3])
        else:
            # Draped gold ribbon tails
            if x <= 18:
                put_px(img, x, y, yel[4] if y <= 14 else yel[3])
            else:
                put_px(img, x, y, yel[3] if y <= 14 else yel[2])

    return img


def draw_wool_slipper_bed():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    red = PAL["red"]
    crm = PAL["cream"]
    kur = PAL["kuro"]
    pav = PAL["pavement"]

    # Smooth profile tables from left high rounded toe (x=3..24) to forward right heel (x=24..45)
    sole_bot_table = {
        3: 19, 4: 21, 5: 22, 6: 23, 7: 23, 8: 24, 9: 24, 10: 24,
        11: 24, 12: 24, 13: 24, 14: 24, 15: 25, 16: 25, 17: 25, 18: 25,
        19: 26, 20: 26, 21: 26, 22: 27, 23: 27, 24: 27, 25: 28, 26: 28,
        27: 28, 28: 28, 29: 29, 30: 29, 31: 29, 32: 29, 33: 29, 34: 29,
        35: 29, 36: 29, 37: 29, 38: 29, 39: 28, 40: 28, 41: 28, 42: 27,
        43: 26, 44: 24, 45: 21,
    }

    upper_top_table = {
        3: 14, 4: 10, 5: 8, 6: 6, 7: 5, 8: 4, 9: 4, 10: 3,
        11: 3, 12: 2, 13: 2, 14: 2, 15: 2, 16: 2, 17: 2, 18: 3,
        19: 3, 20: 4, 21: 4, 22: 5, 23: 6, 24: 7, 25: 7, 26: 7,
        27: 8, 28: 8, 29: 8, 30: 8, 31: 8, 32: 9, 33: 9, 34: 9,
        35: 9, 36: 10, 37: 10, 38: 10, 39: 11, 40: 11, 41: 11, 42: 12,
        43: 13, 44: 15, 45: 17,
    }

    sole_top_table = {}
    for x, yb in sole_bot_table.items():
        if x in (3, 45):
            sole_top_table[x] = yb - 2
        elif x in (4, 5, 43, 44):
            sole_top_table[x] = yb - 3
        else:
            sole_top_table[x] = yb - 4

    # 1. Soft opaque contact shadow following the toe-to-forward-heel base
    for x in range(4, 45):
        yb = sole_bot_table[x]
        if yb + 1 < h:
            put_px(img, x, yb + 1, pav[0] if 6 <= x <= 42 else pav[1])
        if yb + 2 < h and 8 <= x <= 40:
            put_px(img, x, yb + 2, pav[1])
    put_px(img, 3, 20, pav[1])
    put_px(img, 45, 22, pav[1])

    # 2. Giant red felt slipper upper (high rounded toe dome + heel-forward counter & sidewall)
    upper_mask = set()
    for x in range(3, 46):
        yt = upper_top_table[x]
        ys = sole_top_table[x]
        for y in range(yt, ys + 1):
            upper_mask.add((x, y))

    upper_border = mask_border_4(upper_mask, w, h)
    for (x, y) in upper_mask:
        if (x, y) in upper_border:
            put_px(img, x, y, red[0])
            continue

        if x <= 24:
            # Spherical 3D dome shading on the high rounded toe (top-left key light)
            dx = (x - 11.5) / 10.5
            dy = (y - 7.0) / 8.5
            dist = math.hypot(dx, dy)
            # Subtle wool-felt matte dither
            felt_tex = 0.05 if ((x * 3 + y * 5) % 7 == 0) else (-0.04 if ((x * 5 + y * 2) % 9 == 0) else 0.0)
            val = 1.0 - dist * 0.58 + felt_tex
            if y >= sole_top_table[x] - 1:
                col = red[1] if x > 14 else red[2]
            elif val > 0.77:
                col = red[5]
            elif val > 0.55:
                col = red[4]
            elif val > 0.32:
                col = red[3]
            elif val > 0.12:
                col = red[2]
            else:
                col = red[1]
        else:
            # Heel-forward sidewall & right rounded heel counter shading
            hx = (x - 24.0) / 21.0
            hy = (y - 16.0) / 10.0
            felt_tex = 0.04 if ((x + y * 3) % 6 == 0) else 0.0
            val = 0.62 - 0.52 * hx - 0.22 * hy + felt_tex
            if y >= sole_top_table[x] - 1 and x >= 32:
                col = red[1]
            elif val > 0.45:
                col = red[3]
            elif val > 0.20:
                col = red[2]
            else:
                col = red[1]
        put_px(img, x, y, col)

    # Raised 3/4 felted center seam arching over the high rounded toe dome
    toe_seam = [
        (5, 13), (6, 11), (7, 10), (8, 9), (9, 8), (10, 8), (11, 7),
        (12, 7), (13, 7), (14, 8), (15, 8), (16, 9), (17, 9), (18, 10),
    ]
    for sx, sy in toe_seam:
        if (sx, sy) in upper_mask and (sx, sy) not in upper_border:
            put_px(img, sx, sy, red[2] if sx >= 13 else red[3])
        if (sx, sy - 1) in upper_mask and (sx, sy - 1) not in upper_border:
            put_px(img, sx, sy - 1, red[5] if sx <= 14 else red[4])

    # 3. Thick dark sole (4px thick wrapping toe to forward heel)
    sole_mask = set()
    for x in range(3, 46):
        for y in range(sole_top_table[x], sole_bot_table[x] + 1):
            sole_mask.add((x, y))

    sole_border = mask_border_4(sole_mask, w, h)
    for (x, y) in sole_mask:
        yt = sole_top_table[x]
        yb = sole_bot_table[x]
        if (x, y) in sole_border:
            # Tread notches along bottom & crisp welt outline
            put_px(img, x, y, kur[0])
            continue
        if y == yt + 1:
            # Top welt ridge + subtle whip-stitch dashes
            if x % 3 == 0 and 6 <= x <= 41:
                col = kur[5] if x <= 28 else kur[4]
            else:
                col = kur[4] if x <= 22 else (kur[3] if x <= 35 else kur[2])
        elif y == yb - 1 and x % 4 == 1:
            # Rubber tread groove notch
            col = kur[1]
        else:
            col = kur[3] if x <= 20 else (kur[2] if x <= 35 else kur[1])
        put_px(img, x, y, col)

    # 4. Cream fleece rolled cuff & deep concave sleeping hollow
    tilt = math.radians(11.5)
    ct, st_sin = math.cos(tilt), math.sin(tilt)
    ocx, ocy = 30.4, 14.7

    cuff_mask = set()
    hollow_mask = set()
    hollow_coords = {}

    for y in range(6, 24):
        for x in range(16, 44):
            dx = x - ocx
            dy = y - ocy
            u = dx * ct + dy * st_sin
            v = -dx * st_sin + dy * ct
            ang = math.atan2(v, u)
            # Subtle wool-cloud scallop puffs around the outer fleece cuff
            puff = 0.05 * math.sin(7.0 * ang) + 0.03 * math.cos(11.0 * ang)
            r_out = math.hypot(u / 13.0, v / 6.3)
            if r_out <= 1.0 + puff:
                cuff_mask.add((x, y))
            # Recessed inner sleeping bowl
            u_in = u + 0.4
            v_in = v - 0.3
            r_in = math.hypot(u_in / 10.1, v_in / 4.0)
            if r_in <= 1.0:
                hollow_mask.add((x, y))
                hollow_coords[(x, y)] = (u_in, v_in, r_in)

    # Cast 1px soft shadow onto the red felt sidewall directly under the fluffy cream fleece cuff
    for (x, y) in cuff_mask:
        if (x, y + 1) not in cuff_mask and (x, y + 1) in upper_mask and (x, y + 1) not in upper_border:
            put_px(img, x, y + 1, red[1] if x >= 26 else red[2])

    cuff_border = mask_border_4(cuff_mask, w, h)
    hollow_border = mask_border_4(hollow_mask, w, h)

    # Render puffy rolled cream fleece collar
    for (x, y) in cuff_mask:
        if (x, y) in hollow_mask:
            continue
        if (x, y) in cuff_border:
            put_px(img, x, y, crm[0])
            continue
        # Rolled cuff 3D shading: top-left puffs brightest, lower-right shaded
        dx = (x - 30.4) / 13.0
        dy = (y - 14.7) / 6.5
        puff_bump = 0.08 * math.sin(x * 1.3 + y * 0.7)
        val = 0.56 - 0.28 * dx - 0.34 * dy + puff_bump
        if val > 0.66:
            col = crm[6]
        elif val > 0.50:
            col = crm[5]
        elif val > 0.36:
            col = crm[4]
        else:
            col = crm[3]
        put_px(img, x, y, col)

    # Render concave cream fleece sleeping hollow (deep toe-cave shadow on left, plush sunlit cushion on right)
    for (x, y) in hollow_mask:
        u_in, v_in, r_in = hollow_coords[(x, y)]
        if (x, y) in hollow_border:
            # Inner crease separating rolled cuff from recessed hollow
            if u_in < -4.5:
                put_px(img, x, y, crm[0])
            elif v_in < 0:
                put_px(img, x, y, crm[2])
            else:
                put_px(img, x, y, crm[3])
            continue

        # Left side tucks deep underneath the overhanging high rounded toe dome
        if u_in < -6.8:
            col = crm[0]
        elif u_in < -4.6:
            col = crm[1]
        elif u_in < -2.3:
            col = crm[2] if v_in < 0.8 else crm[3]
        else:
            # Concave bowl lighting: back-top inner wall shaded, floor & right wall catch top-left sun
            bowl_val = 0.44 + 0.035 * u_in + 0.08 * v_in
            if bowl_val > 0.64:
                col = crm[5]
            elif bowl_val > 0.44:
                col = crm[4]
            else:
                col = crm[3]
        put_px(img, x, y, col)

    # Cozy curly fleece tuft highlights & dimples on the sleeping cushion
    fleece_tufts = [
        (28, 15, crm[5]), (29, 15, crm[6]), (28, 16, crm[3]),
        (32, 14, crm[6]), (33, 14, crm[5]), (32, 15, crm[3]),
        (35, 16, crm[6]), (36, 16, crm[6]), (35, 17, crm[3]),
        (38, 15, crm[6]), (37, 16, crm[4]),
        (30, 17, crm[6]), (31, 17, crm[5]),
    ]
    for tx, ty, tc in fleece_tufts:
        if (tx, ty) in hollow_mask and (tx, ty) not in hollow_border:
            put_px(img, tx, ty, tc)

    return img


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected size {(expected_w, expected_h)}, got {img.size}")
    px = img.load()
    opaque_count = 0
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) is not in palette")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def main():
    random.seed(202612)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-winter-poinsettia-tub", (32, 32), draw_poinsettia_tub),
        ("fa-winter-gift-sack", (32, 32), draw_gift_sack),
        ("fa-winter-wool-slipper-bed", (48, 32), draw_wool_slipper_bed),
    ]

    for sprite_id, (ew, eh), builder in sprites:
        img = builder()
        validate_sprite(img, ew, eh, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()