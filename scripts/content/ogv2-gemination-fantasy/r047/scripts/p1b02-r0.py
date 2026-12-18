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
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def is_boundary(mask, x, y):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if (x + dx, y + dy) not in mask:
            return True
    return False


def set_px(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def validate_sprite(img, expected_size, sprite_id):
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})"
                )


def draw_kettle_pack():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    cop = PAL["orange"]
    ltr = PAL["wood"]
    stl = PAL["steel"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow under the upright kettle
    for y in range(26, 31):
        for x in range(7, 29):
            d = ((x - 17.5) / 10.6) ** 2 + ((y - 28.0) / 2.4) ** 2
            if d <= 1.0:
                px[x, y] = ink[0] if d < 0.62 else pav[0]

    # 2. Right side steel D-ring pack lug
    lug_pts = [
        (28, 13), (29, 13),
        (28, 14), (29, 14), (30, 14),
        (28, 15), (29, 15), (30, 15),
        (28, 16), (29, 16), (30, 16),
        (28, 17), (29, 17),
    ]
    lug_mask = set(lug_pts)
    for x, y in lug_mask:
        if is_boundary(lug_mask, x, y):
            px[x, y] = stl[0]
        else:
            px[x, y] = stl[4] if y <= 14 else stl[2]
    px[29, 14] = stl[5]
    px[29, 15] = cop[1]

    # 3. Broad upright copper kettle body (stack of 3/4 elliptical cross-sections)
    kettle_mask = set()
    slices = []
    for i in range(91):
        t = i / 90.0
        cy = 24.9 - 14.1 * t
        if t < 0.40:
            rx = 9.7 + 1.9 * math.sin((t / 0.40) * (math.pi / 2.0))
        elif t < 0.84:
            rx = 11.6 - 1.0 * ((t - 0.40) / 0.44)
        else:
            rx = 10.6 - 1.9 * (((t - 0.84) / 0.16) ** 1.35)
        ry = 0.375 * rx
        slices.append((t, cy, rx, ry))

    for y in range(6, 30):
        for x in range(5, 31):
            for _, cy, rx, ry in slices:
                if ((x - 17.5) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    kettle_mask.add((x, y))
                    break

    for x, y in kettle_mask:
        if is_boundary(kettle_mask, x, y):
            px[x, y] = cop[0]
            continue

        # Check if pixel lies on the 3/4 visible top shoulder plane
        in_shoulder = ((x - 17.5) / 10.1) ** 2 + ((y - 11.0) / 3.8) ** 2 <= 1.0
        nx = (x - 17.5) / 11.6

        if in_shoulder:
            d_light = math.hypot((x - 14.0) / 7.5, (y - 9.8) / 3.2)
            if d_light < 0.48:
                idx = 5
            elif d_light < 0.95:
                idx = 4
            elif nx < 0.42:
                idx = 3
            else:
                idx = 2
            # Bright shoulder rim highlight along front-left curve
            y_rim = 11.0 + 3.6 * math.sqrt(max(0.0, 1.0 - ((x - 17.5) / 10.1) ** 2))
            if abs(y - y_rim) < 0.75 and x <= 20:
                idx = min(5, idx + 1)
        else:
            if nx < -0.78:
                idx = 2
            elif nx < -0.58:
                idx = 3
            elif nx < -0.25:
                idx = 4
                if -0.48 <= nx <= -0.34 and 15 <= y <= 20:
                    idx = 5
            elif nx < 0.22:
                idx = 3
            elif nx < 0.62:
                idx = 2
            else:
                idx = 1

            # Bottom turnaround shading
            if (x, y + 2) not in kettle_mask:
                idx = max(1, idx - 1)

            # Rolled horizontal copper waist seam across the belly
            y_seam = round(
                17.8 + 2.8 * math.sqrt(max(0.0, 1.0 - min(1.0, abs(nx)) ** 2))
            )
            if y == y_seam - 1:
                idx = max(1, idx - 1)
            elif y == y_seam:
                idx = min(5, idx + 1) if nx < 0.55 else idx

        px[x, y] = cop[idx]

    # 4. Curved copper spout on the left side
    spout_samples = []
    p0 = (7.4, 20.5)
    p1 = (2.8, 20.0)
    p2 = (2.0, 14.2)
    p3 = (3.1, 9.8)
    for i in range(131):
        u = i / 130.0
        iu = 1.0 - u
        bx = (
            (iu ** 3) * p0[0]
            + 3 * (iu ** 2) * u * p1[0]
            + 3 * iu * (u ** 2) * p2[0]
            + (u ** 3) * p3[0]
        )
        by = (
            (iu ** 3) * p0[1]
            + 3 * (iu ** 2) * u * p1[1]
            + 3 * iu * (u ** 2) * p2[1]
            + (u ** 3) * p3[1]
        )
        rad = 2.35 * (1.0 - 0.36 * u)
        spout_samples.append((u, bx, by, rad))

    spout_mask = set()
    spout_meta = {}
    for y in range(8, 24):
        for x in range(1, 10):
            best_d = 999.0
            best_info = None
            for u, bx, by, rad in spout_samples:
                dist = math.hypot(x - bx, y - by)
                if dist <= rad and dist < best_d:
                    best_d = dist
                    best_info = (u, x - bx, y - by, rad)
            if best_info is not None:
                spout_mask.add((x, y))
                spout_meta[(x, y)] = best_info

    for x, y in spout_mask:
        if is_boundary(spout_mask, x, y):
            # Collar seam against kettle body uses dark copper shade cop[1]
            if x >= 7 and (x, y) in kettle_mask:
                px[x, y] = cop[1]
            else:
                px[x, y] = cop[0]
        else:
            u, dx, dy, rad = spout_meta[(x, y)]
            light_val = (-dx * 0.7 - dy * 0.7) / max(0.5, rad)
            if light_val > 0.32:
                px[x, y] = cop[5] if 0.30 <= u <= 0.75 else cop[4]
            elif light_val > -0.15:
                px[x, y] = cop[3]
            else:
                px[x, y] = cop[2] if light_val > -0.55 else cop[1]

    # Spout pouring opening at top-left tip
    px[2, 9] = cop[0]
    px[3, 9] = ink[0]
    px[2, 10] = ink[0]
    px[3, 10] = cop[4]
    px[4, 9] = cop[4]

    # 5. Squat copper lid & low steel loop knob on top center (x = 12..23)
    for y in range(7, 13):
        for x in range(12, 24):
            if ((x - 17.5) / 5.7) ** 2 + ((y - 10.1) / 2.3) ** 2 <= 1.0:
                px[x, y] = cop[1] if y < 11 else cop[0]

    lid_mask = set()
    for y in range(6, 13):
        for x in range(12, 24):
            c1 = ((x - 17.5) / 5.6) ** 2 + ((y - 9.3) / 2.25) ** 2 <= 1.0
            c2 = ((x - 17.5) / 4.9) ** 2 + ((y - 8.6) / 1.95) ** 2 <= 1.0
            if c1 or c2:
                lid_mask.add((x, y))

    for x, y in lid_mask:
        if is_boundary(lid_mask, x, y):
            px[x, y] = cop[0] if y <= 10 else cop[1]
        else:
            if x <= 16 and y <= 8:
                px[x, y] = cop[5]
            elif x <= 18:
                px[x, y] = cop[4]
            elif x <= 20:
                px[x, y] = cop[3]
            else:
                px[x, y] = cop[2]

    # Squat steel lid handle
    draw.rectangle([15, 5, 19, 7], fill=stl[0])
    px[16, 4] = stl[0]
    px[17, 4] = stl[0]
    px[18, 4] = stl[0]
    px[16, 5] = stl[5]
    px[17, 5] = stl[4]
    px[18, 5] = stl[3]
    px[15, 6] = stl[3]
    px[16, 6] = stl[2]
    px[17, 6] = cop[2]
    px[18, 6] = stl[1]
    px[19, 6] = stl[2]

    # 6. Two thick 4px leather pack straps down the front + steel buckles
    kettle_ys_by_x = {}
    for x in range(6, 30):
        ys = [y for (kx, y) in kettle_mask if kx == x]
        if ys:
            kettle_ys_by_x[x] = (min(ys), max(ys))

    strap_defs = [
        ("left", 8, 1),   # base x=8..11, wraps inward +1 at top/bottom
        ("right", 24, -1),  # base x=24..27, wraps inward -1 at top/bottom
    ]

    for side_name, x0, wrap_dir in strap_defs:
        y_min = min(kettle_ys_by_x[x][0] for x in range(x0, x0 + 4))
        y_max = max(kettle_ys_by_x[x][1] for x in range(x0, x0 + 4))

        for y in range(y_min, y_max + 1):
            shift = wrap_dir if (y <= y_min + 1 or y >= y_max - 1) else 0
            sx0 = x0 + shift

            # Cast shadow onto copper immediately to the right of each strap
            sh_x = sx0 + 4
            if (sh_x, y) in kettle_mask and y >= 12 and not is_boundary(kettle_mask, sh_x, y):
                px[sh_x, y] = cop[1] if side_name == "left" else cop[0]

            for dx in range(4):
                sx = sx0 + dx
                if (sx, y) not in kettle_mask:
                    continue
                if dx in (0, 3) or y in (y_min, y_max):
                    px[sx, y] = ltr[0]
                else:
                    is_left_core = dx == 1
                    if y <= 13:
                        # Top shoulder wrap catches strong overhead light
                        c_idx = (5 if is_left_core else 4) if side_name == "left" else (4 if is_left_core else 3)
                    elif y == 14:
                        c_idx = 5 if side_name == "left" and is_left_core else 4
                    elif y <= 17:
                        c_idx = (4 if is_left_core else 3) if side_name == "left" else (3 if is_left_core else 2)
                    elif y == 22:
                        c_idx = 1  # Shadow directly below buckle
                    elif y >= y_max - 2:
                        c_idx = 1
                    else:
                        c_idx = (3 if is_left_core else 2) if side_name == "left" else (2 if is_left_core else 1)

                    px[sx, y] = ltr[c_idx]

                    # Punched strap holes below buckle
                    if is_left_core and y in (24, 26) and y < y_max - 1:
                        px[sx, y] = ltr[0]

        # Crisp 4x4 steel buckle at y = 18..21
        bx = x0
        px[bx + 0, 18] = stl[0]
        px[bx + 1, 18] = stl[5]
        px[bx + 2, 18] = stl[4]
        px[bx + 3, 18] = stl[0]

        px[bx + 0, 19] = stl[4]
        px[bx + 1, 19] = ltr[1]
        px[bx + 2, 19] = stl[5]
        px[bx + 3, 19] = stl[2]

        px[bx + 0, 20] = stl[3]
        px[bx + 1, 20] = ltr[0]
        px[bx + 2, 20] = ltr[2]
        px[bx + 3, 20] = stl[1]

        px[bx + 0, 21] = stl[0]
        px[bx + 1, 21] = stl[4]
        px[bx + 2, 21] = stl[3]
        px[bx + 3, 21] = stl[0]

    return img


def draw_nest_bed():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    wil = PAL["straw"]
    flt = PAL["red"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow under the long oval wicker bed
    for y in range(21, 31):
        for x in range(3, 46):
            d = ((x - 24.0) / 20.2) ** 2 + ((y - 24.4) / 5.7) ** 2
            if d <= 1.0:
                px[x, y] = ink[0] if d < 0.74 else pav[0]

    # 2. Long oval wicker basket base
    basket_mask = set()
    bslices = []
    for i in range(61):
        t = i / 60.0
        cy = 22.3 - 7.7 * t
        rx = 18.8 + 2.4 * (t ** 0.72)
        ry = 5.8 + 0.6 * t
        bslices.append((t, cy, rx, ry))

    for y in range(7, 30):
        for x in range(2, 47):
            for _, cy, rx, ry in bslices:
                if ((x - 24.0) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    basket_mask.add((x, y))
                    break

    basket_ymax = {}
    for x in range(2, 47):
        ys = [y for (bx, y) in basket_mask if bx == x]
        if ys:
            basket_ymax[x] = max(ys)

    for x, y in basket_mask:
        if is_boundary(basket_mask, x, y):
            px[x, y] = wil[0]
            continue

        in_top_rim = ((x - 24.0) / 21.2) ** 2 + ((y - 14.6) / 6.4) ** 2 <= 1.0
        nx = (x - 24.0) / 21.2

        if in_top_rim:
            # Braided upper wicker rim (visible along back and right curve)
            twist = (x + y) % 3 == 0
            if nx < 0.25:
                idx = 5 if twist else 4
            elif nx < 0.72:
                idx = 4 if twist else 3
            else:
                idx = 3 if twist else 2
            px[x, y] = wil[idx]
        else:
            # Woven horizontal over-under wicker courses on front & right outer wall
            if nx < -0.55:
                base = 3
            elif nx < 0.12:
                base = 4
            elif nx < 0.60:
                base = 3
            else:
                base = 2

            weave = 0 if ((y % 2 == 0) ^ (((x // 3) + y) % 2 == 0)) else -1
            idx = base + weave
            if y >= basket_ymax.get(x, 28) - 1:
                idx -= 1
            idx = max(1, min(5, idx))
            px[x, y] = wil[idx]

    # 3. Rust-red felt interior nest lining
    basin_mask = set()
    for y in range(8, 22):
        for x in range(6, 44):
            if ((x - 24.3) / 19.0) ** 2 + ((y - 15.0) / 5.1) ** 2 <= 1.0:
                basin_mask.add((x, y))

    for x, y in basin_mask:
        # Back inner seam below wicker rim
        if (x, y - 1) not in basin_mask and y <= 14:
            px[x, y] = flt[0] if x <= 21 else flt[1]
            continue

        if x <= 18:
            idx = 0
        elif x <= 20:
            idx = 1
        elif x == 21:
            idx = 2
        else:
            # Inner back wall vs plush padded mattress floor
            y_back = 15.0 - 5.1 * math.sqrt(max(0.0, 1.0 - ((x - 24.3) / 19.0) ** 2))
            if y <= y_back + 2.0:
                idx = 3 if x < 37 else 2
            elif y <= y_back + 2.9:
                idx = 2  # Crease where inner wall meets cushion
            else:
                idx = 4 if x < 36 else 3
                # Soft quilted felt highlights and nest creases
                if (26 <= x <= 30 and y == 14) or (32 <= x <= 35 and y == 15):
                    idx = 5
                elif (25 <= x <= 29 and y == 16) or (31 <= x <= 36 and y == 17):
                    idx = 2

        px[x, y] = flt[idx]

    # Plump rolled rust-red felt bolster pillow tucked inside the hood mouth
    bolster_mask = set()
    for y in range(11, 20):
        for x in range(18, 25):
            if ((x - 21.0) / 2.7) ** 2 + ((y - 15.2) / 3.4) ** 2 <= 1.0 and (x, y) in basin_mask:
                bolster_mask.add((x, y))
    for x, y in bolster_mask:
        if x >= 23 or is_boundary(bolster_mask, x, y) and x >= 22:
            px[x, y] = flt[1]
        elif x <= 19:
            px[x, y] = flt[1]
        elif x == 20:
            px[x, y] = flt[2] if y >= 16 else flt[3]
        else:
            px[x, y] = flt[5] if 13 <= y <= 15 else flt[4]

    # 4A. Shadowed interior vault & back arch rim of the raised willow hood (3/4 depth)
    for y in range(4, 15):
        x_back = 21.8 - 0.085 * ((y - 9.2) ** 2)
        for x in range(17, 23):
            if x <= x_back:
                if x >= x_back - 0.95:
                    px[x, y] = wil[0]
                elif x >= x_back - 1.9:
                    px[x, y] = wil[3] if y <= 8 else wil[2]
                else:
                    px[x, y] = wil[0] if y <= 9 else wil[1]

    # 4B. Raised hood of woven willow at the head (left side x = 2..20)
    def hood_y_top(xf):
        if xf <= 13.0:
            return 2.0 + 13.5 * (((13.0 - xf) / 10.5) ** 2.1)
        return 2.0 + 2.2 * (((xf - 13.0) / 7.0) ** 1.8)

    def hood_x_arch(yf):
        u = max(0.0, min(1.0, (yf - 4.0) / 16.5))
        return 19.9 + 0.65 * math.sin(u * math.pi) - 2.0 * u

    def front_rim_y(xf):
        term = max(0.0, 1.0 - ((xf - 24.0) / 21.2) ** 2)
        return 14.6 + 6.4 * math.sqrt(term)

    hood_mask = set()
    for y in range(2, 22):
        xa = hood_x_arch(y)
        for x in range(2, 22):
            yt = hood_y_top(x)
            yb = front_rim_y(x)
            if y >= yt and y <= yb and x <= xa:
                hood_mask.add((x, y))

    px0, py0 = 17.5, 20.0
    rib_angles = (-112.0, -134.0, -154.0)

    for x, y in hood_mask:
        xa = hood_x_arch(y)
        yb = front_rim_y(x)
        boundary = is_boundary(hood_mask, x, y)

        if boundary:
            # Blend base of hood seamlessly into the wicker basket along y_rim
            if y >= yb - 0.9 and (x, y + 1) in basket_mask and x > 3 and x < xa - 1.0:
                px[x, y] = wil[1]
            else:
                px[x, y] = wil[0]
            continue

        # Thick braided willow front arch border along hood opening
        if x >= xa - 2.3:
            if x >= xa - 1.4:
                twist = (y % 2 == 0)
                if y <= 10:
                    px[x, y] = wil[5] if twist else wil[4]
                elif y <= 16:
                    px[x, y] = wil[4] if twist else wil[3]
                else:
                    px[x, y] = wil[3] if twist else wil[2]
            else:
                px[x, y] = wil[1]
            continue

        # Top-left directional lighting across the domed willow hood
        if y <= 7 and x <= 16:
            base = 5 if ((x + y) % 2 == 0) else 4
        elif y <= 11:
            base = 4 if ((x + y) % 2 == 0) else 3
        elif y <= 15:
            base = 3 if ((x + y) % 2 == 0) else 2
        else:
            base = 2 if ((x + y) % 2 == 0) else 1

        # Radial bent-willow fan ribs pivoting from side anchor (17.5, 20.0)
        dist_p = math.hypot(x - px0, y - py0)
        if dist_p < 3.6:
            idx = 4 if ((x + y) % 2 == 0) else 2
        else:
            ang = math.degrees(math.atan2(y - py0, x - px0))
            idx = base
            for ra in rib_angles:
                da = ang - ra
                if -2.6 <= da <= 2.6:
                    idx = min(5, base + 1)
                    break
                elif -5.2 <= da < -2.6:
                    idx = max(1, base - 1)
                    break

        px[x, y] = wil[idx]

    # 5. Rust-red felt folded generously over the low front lip (x = 18..41)
    felt_lip_mask = set()
    lip_bounds = {}
    for x in range(18, 42):
        yr = front_rim_y(x)
        if x <= 20:
            taper = 2.1 + 0.8 * (x - 18)
        elif x >= 39:
            taper = 2.1 + 0.8 * (41 - x)
        else:
            taper = 3.9
        wave = 0.45 * math.sin((x - 18) * 0.65)
        y_top_lip = round(yr - 1.4)
        y_bot_lip = round(yr + taper + wave)
        lip_bounds[x] = (yr, y_top_lip, y_bot_lip)
        for y in range(y_top_lip, y_bot_lip + 1):
            felt_lip_mask.add((x, y))

    for x in range(18, 42):
        yr, y_top_lip, y_bot_lip = lip_bounds[x]
        # Cast shadow onto the lower woven wicker front face right under the felt hem
        if (x, y_bot_lip + 1) in basket_mask and not is_boundary(basket_mask, x, y_bot_lip + 1):
            px[x, y_bot_lip + 1] = wil[0] if x >= 32 else wil[1]

        for y in range(y_top_lip, y_bot_lip + 1):
            # Bottom hem & outer side edges of the folded-over felt flap use dark red[0]
            if y == y_bot_lip or x in (18, 41):
                px[x, y] = flt[0]
                continue
            if (x - 1, y) not in felt_lip_mask or (x + 1, y) not in felt_lip_mask:
                if y > round(yr):
                    px[x, y] = flt[0]
                    continue

            y_roll = round(yr)
            if y <= y_roll - 1:
                # Inner transition rolling up onto lip
                px[x, y] = flt[4] if x < 36 else flt[3]
            elif y == y_roll:
                # Top lit fold ridge rolling over the low front wicker lip
                if x in (20, 21, 22, 23, 27, 28, 29, 33, 34):
                    px[x, y] = flt[5]
                elif x <= 38:
                    px[x, y] = flt[4]
                else:
                    px[x, y] = flt[3]
            elif y == y_bot_lip - 1:
                # Soft underside curve just above hem outline
                px[x, y] = flt[2] if x <= 34 else flt[1]
            else:
                # Hanging felt drape with soft cloth pleat creases
                if x in (25, 31, 36):
                    px[x, y] = flt[2] if x < 36 else flt[1]
                else:
                    px[x, y] = flt[3] if x <= 35 else flt[2]

    return img


def draw_biscuit_barrel_seat():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    blu = PAL["blue"]
    bis = PAL["cedar"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow under the square biscuit tin
    draw.rectangle([6, 28, 25, 29], fill=ink[0])
    draw.rectangle([7, 30, 24, 30], fill=pav[0])
    px[5, 28] = pav[0]
    px[26, 28] = pav[0]
    px[5, 29] = pav[0]
    px[26, 29] = pav[0]
    px[6, 30] = pav[0]
    px[25, 30] = pav[0]

    # 2. Square blue metal biscuit tin (x = 5..26, top plane y = 5..15, front face y = 15..28)
    tin_mask = set()
    for y in range(5, 29):
        for x in range(5, 27):
            if (x in (5, 26) and y in (5, 28)):
                continue
            tin_mask.add((x, y))

    for x, y in tin_mask:
        if is_boundary(tin_mask, x, y):
            px[x, y] = blu[0]
            continue

        if y <= 14:
            # Square top plane of the tin (back-left & back-right corners peek out behind round cushion)
            if y == 6 or x == 6:
                px[x, y] = blu[5] if x <= 14 else blu[4]
            elif x <= 16:
                px[x, y] = blu[4]
            else:
                px[x, y] = blu[3]
        else:
            # Flat blue metal front face of the square tin
            if x == 6:
                px[x, y] = blu[5] if y <= 21 else blu[4]
            elif x == 25:
                px[x, y] = blu[1]
            elif y == 27:
                # Rolled bottom blue metal lip
                if x <= 14:
                    px[x, y] = blu[4]
                elif x <= 21:
                    px[x, y] = blu[3]
                else:
                    px[x, y] = blu[2]
            else:
                base = 3 if x <= 15 else 2
                # Diagonal metallic sheen across the enameled blue front
                if 35 <= (x + y) <= 38 and x <= 21:
                    base = min(4, base + 1)
                px[x, y] = blu[base]

    # Pressed rectangular tin front panel (x = 8..23, y = 21..25)
    for x in range(8, 24):
        px[x, 21] = blu[1]
    for y in range(21, 26):
        px[8, y] = blu[1]
    for x in range(9, 24):
        px[x, 25] = blu[4] if x <= 17 else blu[3]
    for y in range(22, 25):
        px[23, y] = blu[3]
    px[9, 22] = blu[5]
    px[10, 22] = blu[4]
    px[22, 22] = blu[3]

    # 3. Precompute round tan scalloped biscuit cushion masks (shifted slightly forward to overhang front)
    cx, cy = 15.5, 9.3
    rx, ry = 11.8, 5.0
    top_mask = set()
    angle_map = {}
    rad_ratio_map = {}

    for y in range(2, 20):
        for x in range(2, 30):
            ex = (x - cx) / rx
            ey = (y - cy) / ry
            r = math.hypot(ex, ey)
            theta = math.atan2(ey, ex)
            r_lim = 1.0 + 0.088 * math.cos(12.0 * (theta - math.pi / 2.0))
            if r <= r_lim:
                top_mask.add((x, y))
                angle_map[(x, y)] = theta
                rad_ratio_map[(x, y)] = r / r_lim

    # Extrude 3px cushion thickness downward so scalloped front overhangs blue metal front
    cushion_mask = set(top_mask)
    for x, y in list(top_mask):
        for dy in (1, 2, 3):
            cushion_mask.add((x, y + dy))

    # 4. Scalloped cast shadow from overhanging cushion onto the blue metal front
    for x, y in tin_mask:
        if (x, y) in cushion_mask or is_boundary(tin_mask, x, y):
            continue
        if (x, y - 1) in cushion_mask:
            px[x, y] = blu[0]
        elif (x, y - 2) in cushion_mask or (x - 1, y - 2) in cushion_mask:
            px[x, y] = blu[1]

    # 5. Draw the round tan scalloped biscuit cushion
    for x, y in cushion_mask:
        if is_boundary(cushion_mask, x, y):
            px[x, y] = bis[0]
            continue

        if (x, y) not in top_mask:
            # Thick front overhanging scalloped edge of the biscuit cushion
            ex = (x - cx) / rx
            ey = max(0.05, (y - 2.0 - cy) / ry)
            theta = math.atan2(ey, ex)
            lobe_val = math.cos(12.0 * (theta - math.pi / 2.0))
            if lobe_val < -0.52:
                # Vertical pinch crease between biscuit scallops
                px[x, y] = bis[1] if x <= 18 else bis[0]
            else:
                if x <= 12:
                    px[x, y] = bis[4] if lobe_val > 0.25 else bis[3]
                elif x <= 19:
                    px[x, y] = bis[3] if lobe_val > 0.15 else bis[2]
                else:
                    px[x, y] = bis[2] if lobe_val > 0.2 else bis[1]
        else:
            ex = (x - cx) / rx
            ey = (y - cy) / ry
            theta = angle_map[(x, y)]
            rr = rad_ratio_map[(x, y)]
            lobe_val = math.cos(12.0 * (theta - math.pi / 2.0))

            # Front rim bevel where top surface meets overhanging vertical thickness
            if (x, y + 1) not in top_mask and y >= 9:
                if lobe_val < -0.45:
                    px[x, y] = bis[3] if x <= 16 else bis[2]
                else:
                    px[x, y] = bis[5] if x <= 17 else bis[4]
                continue

            d_light = math.hypot(ex + 0.32, ey + 0.30)
            if d_light < 0.38:
                idx = 6
            elif d_light < 0.80:
                idx = 5
            elif d_light < 1.18:
                idx = 4
            else:
                idx = 3

            # Subtle stamped inner biscuit ring inside the scallops
            if 0.72 <= rr <= 0.82:
                idx = max(3, idx - 1) if (ex + ey > 0.1) else idx

            px[x, y] = bis[idx]

    # Classic biscuit docking dimples across the top tan cushion plane
    dock_holes = [
        (15, 9),
        (11, 8), (19, 8),
        (9, 10), (22, 10),
        (12, 11), (19, 11),
    ]
    for hx, hy in dock_holes:
        if (hx, hy) in top_mask:
            px[hx, hy] = bis[2] if hx <= 17 else bis[1]
        if (hx, hy + 1) in top_mask and not is_boundary(cushion_mask, hx, hy + 1):
            px[hx, hy + 1] = bis[6] if hx <= 16 else bis[5]

    return img


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-upright-copper-kettle-pack", (32, 32), draw_kettle_pack()),
        ("fa-felt-lined-nest-bed", (48, 32), draw_nest_bed()),
        ("fa-camp-biscuit-barrel-seat", (32, 32), draw_biscuit_barrel_seat()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()