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


RAMPS = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
VALID_RGB = {
    (c[0], c[1], c[2])
    for shades in RAMPS.values()
    for c in shades
}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_mask_outlined(img, mask, outline_color, shade_fn):
    h = len(mask)
    w = len(mask[0])
    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            is_edge = (
                x == 0
                or x == w - 1
                or y == 0
                or y == h - 1
                or not mask[y - 1][x]
                or not mask[y + 1][x]
                or not mask[y][x - 1]
                or not mask[y][x + 1]
            )
            if is_edge:
                put_px(img, x, y, outline_color)
            else:
                put_px(img, x, y, shade_fn(x, y))


def draw_contact_shadow(img, cx, cy, rx, ry):
    pave = RAMPS["pavement"]
    for y in range(img.height):
        for x in range(img.width):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.48:
                put_px(img, x, y, pave[0])
            elif d <= 1.0:
                put_px(img, x, y, pave[1])


def stamp_template(img, ox, oy, rows, ramp):
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != " ":
                put_px(img, ox + dx, oy + dy, ramp[int(ch)])


def make_woolly_rocking_bassinet():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    maple = RAMPS["maple"]
    cream = RAMPS["cream"]
    wood = RAMPS["wood"]

    # Ground contact shadow under four wheels and pram body
    draw_contact_shadow(img, 14.8, 28.2, 11.8, 2.1)

    # 7x7 spoked wooden wheel templates (back slightly darker for depth, front brighter)
    wheel_back = [
        "  000  ",
        " 04320 ",
        "0413120",
        "0334220",
        "0312110",
        " 02210 ",
        "  000  ",
    ]
    wheel_front = [
        "  000  ",
        " 06540 ",
        "0625230",
        "0556430",
        "0424220",
        " 03320 ",
        "  000  ",
    ]

    # Back-left and back-right wooden wheels in 3/4 oblique projection
    stamp_template(img, 9, 21, wheel_back, wood)
    stamp_template(img, 20, 21, wheel_back, wood)

    # Wooden axle & carriage rail under the cap
    draw.rectangle([7, 21, 22, 23], fill=wood[3], outline=wood[0])
    for x in range(8, 22):
        put_px(img, x, 22, wood[4] if x < 15 else wood[2])

    # Upturned crimson knit cap body tapering to a curled toe on the right
    toe_pts = []
    for i in range(40):
        t = i / 39.0
        tx = 19.0 + 7.6 * t
        ty = 16.5 - 0.6 * t - 2.6 * (t ** 2)
        tr = 5.0 * (1.0 - 0.60 * t)
        toe_pts.append((tx, ty, tr))

    cap_mask = [[False] * 32 for _ in range(32)]
    for y in range(8, 24):
        for x in range(2, 30):
            in_bowl = y >= 9 and (((x - 13.5) / 10.2) ** 2 + ((y - 14.5) / 8.0) ** 2 <= 1.0)
            in_toe = False
            for tx, ty, tr in toe_pts:
                if (x - tx) ** 2 + (y - ty) ** 2 <= tr * tr:
                    in_toe = True
                    break
            if in_bowl or in_toe:
                cap_mask[y][x] = True

    def shade_crimson_cap(x, y):
        # Cast shadow band directly under the rolled cream cuff
        cuff_edge_y = 9.0 + 5.1 * math.sqrt(max(0.0, 1.0 - ((x - 13.5) / 10.7) ** 2))
        if x <= 23 and y <= cuff_edge_y + 1.3:
            return maple[1]

        nx = (x - 13.0) / 11.0
        ny = (y - 13.5) / 8.5
        lit = -0.58 * nx - 0.55 * ny + 0.22

        # Curved vertical knit rib stitches following the cap contour
        rib_pos = x + 0.20 * (y - 14.0)
        rib_mod = int(round(rib_pos)) % 3
        if rib_mod == 0:
            lit -= 0.22
        elif rib_mod == 1 and ((y + int(x // 3)) % 2 == 0):
            lit += 0.16

        if lit > 0.44:
            return maple[5]
        if lit > 0.20:
            return maple[4]
        if lit > -0.06:
            return maple[3]
        if lit > -0.32:
            return maple[2]
        return maple[1]

    fill_mask_outlined(img, cap_mask, maple[0], shade_crimson_cap)

    # Rolled cream cuff around the top opening (3/4 top plane)
    cuff_mask = [[False] * 32 for _ in range(32)]
    open_mask = [[False] * 32 for _ in range(32)]
    for y in range(3, 16):
        for x in range(2, 26):
            if ((x - 13.5) / 10.6) ** 2 + ((y - 9.0) / 5.0) ** 2 <= 1.0:
                cuff_mask[y][x] = True
            if ((x - 13.5) / 7.1) ** 2 + ((y - 8.5) / 2.4) ** 2 <= 1.0:
                open_mask[y][x] = True

    def shade_cuff(x, y):
        # Ribbed wool roll shading with top-left light
        nx = (x - 13.5) / 10.6
        ny = (y - 9.0) / 5.0
        lit = -0.55 * nx - 0.50 * ny + 0.18
        if y >= 11:
            # Front cuff roll volume: bright upper crest, shaded underside
            if y == 11:
                lit += 0.28
            elif y >= 13:
                lit -= 0.34
        # Wool cuff rib grooves every 3px
        if int(x) % 3 == 0:
            lit -= 0.20
        elif int(x) % 3 == 1:
            lit += 0.10

        if lit > 0.46:
            return cream[6]
        if lit > 0.24:
            return cream[5]
        if lit > 0.02:
            return cream[4]
        if lit > -0.20:
            return cream[3]
        if lit > -0.40:
            return cream[2]
        return cream[1]

    fill_mask_outlined(img, cuff_mask, cream[0], shade_cuff)

    # Hollow upturned cap interior inside the rolled cream cuff
    for y in range(5, 13):
        for x in range(5, 23):
            if not open_mask[y][x]:
                continue
            is_inner_rim = (
                not open_mask[y - 1][x]
                or not open_mask[y + 1][x]
                or not open_mask[y][x - 1]
                or not open_mask[y][x + 1]
            )
            if is_inner_rim:
                put_px(img, x, y, cream[0])
            else:
                # Deep crimson knit interior shadowed under back cuff lip
                if y <= 7:
                    put_px(img, x, y, maple[0] if x < 15 else maple[1])
                elif y == 8:
                    put_px(img, x, y, maple[1] if (x % 3 == 0) else maple[2])
                else:
                    put_px(img, x, y, maple[2] if (x % 3 == 0) else maple[3])

    # Fluffy cream pompom at the curled toe
    pom_mask = [[False] * 32 for _ in range(32)]
    for y in range(7, 16):
        for x in range(23, 31):
            d2 = (x - 27.0) ** 2 + (y - 11.2) ** 2
            fluff = 0.45 * math.sin(x * 2.3 + y * 1.7)
            if d2 <= (3.15 + fluff * 0.35) ** 2:
                pom_mask[y][x] = True

    def shade_pompom(x, y):
        lit = -0.60 * ((x - 27.0) / 3.2) - 0.65 * ((y - 11.2) / 3.2)
        if (x + y) % 2 == 0:
            lit += 0.12
        if lit > 0.32:
            return cream[6]
        if lit > 0.08:
            return cream[5]
        if lit > -0.18:
            return cream[4]
        if lit > -0.42:
            return cream[3]
        return cream[2]

    fill_mask_outlined(img, pom_mask, cream[0], shade_pompom)

    # Foreground wooden wheels
    stamp_template(img, 5, 23, wheel_front, wood)
    stamp_template(img, 16, 23, wheel_front, wood)

    return img


def draw_copper_tube(img, samples, ramp):
    mask = [[False] * 32 for _ in range(32)]
    info = [[None] * 32 for _ in range(32)]

    for y in range(32):
        for x in range(32):
            best_norm = 999.0
            best_data = None
            for cx, cy, r in samples:
                dx = x - cx
                dy = y - cy
                dist = math.hypot(dx, dy)
                norm = dist / r
                if norm <= 1.0 and norm < best_norm:
                    best_norm = norm
                    best_data = (dx / r, dy / r, norm)
            if best_data is not None:
                mask[y][x] = True
                info[y][x] = best_data

    def shade_tube(x, y):
        nx, ny, d = info[y][x]
        lit = -0.64 * nx - 0.74 * ny
        if 0.42 <= lit <= 0.72 and d < 0.66:
            return ramp[5]
        if 0.22 <= lit <= 0.82 and d < 0.84:
            return ramp[4]
        if lit > 0.04:
            return ramp[3]
        if lit > -0.34:
            return ramp[2]
        if lit > -0.74:
            return ramp[1]
        return ramp[2]

    fill_mask_outlined(img, mask, ramp[0], shade_tube)


def make_snowy_copper_tuba():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    copper = RAMPS["orange"]
    steel = RAMPS["steel"]
    cw = RAMPS["coolwhite"]
    white = RAMPS["white"]

    # Ground contact shadow beneath resting broad coil & forward bell
    draw_contact_shadow(img, 15.6, 27.0, 12.2, 2.3)

    # 1. Lower resting turn of the broad horizontal copper coil (3/4 ellipse on ground)
    lower_coil = []
    for i in range(90):
        ang = 2.0 * math.pi * i / 90.0
        cx = 15.8 + 10.4 * math.cos(ang)
        cy = 19.2 + 5.6 * math.sin(ang)
        lower_coil.append((cx, cy, 2.45))
    draw_copper_tube(img, lower_coil, copper)

    # 2. Inner valve tubing & small loop visible inside the broad coil top plane
    inner_coil = []
    for i in range(72):
        ang = 2.0 * math.pi * i / 72.0
        cx = 13.5 + 4.8 * math.cos(ang)
        cy = 14.2 + 3.4 * math.sin(ang)
        inner_coil.append((cx, cy, 1.85))
    draw_copper_tube(img, inner_coil, copper)

    # Three gleaming silver rotary valve caps inside the coil bay
    for vx, vy in [(9, 13), (11, 12), (13, 11)]:
        draw.rectangle([vx, vy, vx + 2, vy + 3], fill=steel[3], outline=steel[0])
        put_px(img, vx + 1, vy + 1, steel[6])
        put_px(img, vx + 1, vy + 2, steel[4])

    # 3. Upper main stacked turn of the broad copper coil
    upper_coil = []
    for i in range(96):
        ang = 2.0 * math.pi * i / 96.0
        cx = 15.3 + 10.0 * math.cos(ang)
        cy = 14.0 + 6.2 * math.sin(ang)
        r = 2.75 + 0.25 * max(0.0, -math.cos(ang))
        upper_coil.append((cx, cy, r))
    draw_copper_tube(img, upper_coil, copper)

    # 4. Conical bell trunk expanding forward from the top-back coil into the forward-facing bell
    bell_cx, bell_cy = 17.5, 19.8
    bell_rx, bell_ry = 8.1, 7.6

    trunk_pts = []
    for i in range(36):
        t = i / 35.0
        cx = 13.8 + (bell_cx - 13.8) * (t ** 0.85)
        cy = 8.8 + (bell_cy - 1.4 - 8.8) * t
        r = 3.2 + 3.8 * (t ** 1.15)
        trunk_pts.append((cx, cy, r))

    bell_mask = [[False] * 32 for _ in range(32)]
    trunk_info = [[None] * 32 for _ in range(32)]
    for y in range(32):
        for x in range(32):
            in_flare = ((x - bell_cx) / bell_rx) ** 2 + ((y - bell_cy) / bell_ry) ** 2 <= 1.0
            best_norm = 999.0
            best_d = None
            for cx, cy, r in trunk_pts:
                dx = x - cx
                dy = y - cy
                norm = math.hypot(dx, dy) / r
                if norm <= 1.0 and norm < best_norm:
                    best_norm = norm
                    best_d = (dx / r, dy / r, norm)
            if in_flare or best_d is not None:
                bell_mask[y][x] = True
                trunk_info[y][x] = best_d

    def shade_bell_exterior(x, y):
        flare_d = math.sqrt(((x - bell_cx) / bell_rx) ** 2 + ((y - bell_cy) / bell_ry) ** 2)
        if flare_d <= 1.0:
            # Rolled forward-facing bell rim torus
            nx = (x - bell_cx) / bell_rx
            ny = (y - bell_cy) / bell_ry
            lit = -0.65 * nx - 0.72 * ny
            if flare_d >= 0.88 and y < 16:
                # Subtle flare neck crease separating cone slope from rolled rim
                if lit > 0.25:
                    return copper[4]
                return copper[2]
            if lit > 0.45:
                return copper[5]
            if lit > 0.16:
                return copper[4]
            if lit > -0.22:
                return copper[3]
            if lit > -0.64:
                return copper[1]
            return copper[2]

        # Upper conical copper trunk top plane
        nx, ny, d = trunk_info[y][x]
        lit = -0.68 * nx - 0.68 * ny
        if 0.36 <= lit <= 0.72 and d < 0.72:
            return copper[5]
        if lit > 0.18:
            return copper[4]
        if lit > -0.18:
            return copper[3]
        if lit > -0.55:
            return copper[2]
        return copper[1]

    fill_mask_outlined(img, bell_mask, copper[0], shade_bell_exterior)

    # 5. Forward-facing bell interior opening (dark copper upper throat)
    open_rx, open_ry = 6.0, 5.6
    open_cx, open_cy = 17.5, 20.0
    open_mask = [[False] * 32 for _ in range(32)]
    for y in range(13, 28):
        for x in range(10, 26):
            if ((x - open_cx) / open_rx) ** 2 + ((y - open_cy) / open_ry) ** 2 <= 1.0:
                open_mask[y][x] = True

    for y in range(13, 28):
        for x in range(10, 26):
            if not open_mask[y][x]:
                continue
            is_rim = (
                not open_mask[y - 1][x]
                or not open_mask[y + 1][x]
                or not open_mask[y][x - 1]
                or not open_mask[y][x + 1]
            )
            if is_rim:
                put_px(img, x, y, copper[0] if (x + y < 38) else copper[1])
                continue
            # Deep throat off-center toward upper-left, warm metallic reflection on inner-right wall
            td = math.hypot((x - 16.6) / 2.7, (y - 17.7) / 2.1)
            if td <= 1.0:
                put_px(img, x, y, copper[0])
            elif td <= 1.65:
                put_px(img, x, y, copper[1])
            else:
                put_px(img, x, y, copper[3] if x >= 20 else copper[2])

    # 6. Crescent of packed snow filling the lower half of the bell opening
    snow_mask = [[False] * 32 for _ in range(32)]
    for y in range(16, 28):
        for x in range(11, 25):
            in_lower_bell = ((x - 17.5) / 6.3) ** 2 + ((y - 20.3) / 5.9) ** 2 <= 1.0
            crescent_top = 20.3 - 0.105 * ((x - 17.5) ** 2)
            if in_lower_bell and y >= crescent_top:
                snow_mask[y][x] = True

    def shade_packed_snow(x, y):
        crescent_top = 20.3 - 0.105 * ((x - 17.5) ** 2)
        depth_from_lip = y - crescent_top
        # 3/4 top snow shelf along the concave crescent curve
        if depth_from_lip <= 2.1:
            return white[6] if x <= 19 else cw[5]
        lit = -0.55 * ((x - 17.5) / 6.0) - 0.45 * ((y - 22.5) / 3.5)
        if lit > 0.22:
            return white[6]
        if lit > 0.02:
            return cw[5]
        if lit > -0.22:
            return cw[4]
        if lit > -0.45:
            return cw[3]
        return cw[2]

    fill_mask_outlined(img, snow_mask, cw[0], shade_packed_snow)

    return img


def make_ice_mushroom_stool():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    blue = RAMPS["blue"]
    cw = RAMPS["coolwhite"]
    white = RAMPS["white"]

    # Ground contact shadow beneath short stem and wide ice overhang
    draw_contact_shadow(img, 15.5, 27.4, 9.8, 2.2)

    # 1. Short white mushroom stem centered under overhanging cap
    stem_mask = [[False] * 32 for _ in range(32)]
    for y in range(16, 28):
        if y <= 21:
            x0, x1 = 11, 20
        elif y <= 26:
            x0, x1 = 10, 21
        else:
            x0, x1 = 12, 19
        for x in range(x0, x1 + 1):
            stem_mask[y][x] = True

    def shade_white_stem(x, y):
        # Cast shadow under overhanging ice cap and behind center icicle
        if y <= 19:
            return cw[2] if x <= 15 else cw[1]
        if 15 <= x <= 18 and y <= 24:
            return cw[2] if x >= 17 else cw[3]
        if x <= 12:
            return white[6] if y <= 24 else cw[5]
        if x <= 14:
            return cw[5]
        if x <= 16:
            return cw[4]
        if x <= 18:
            return cw[3]
        return cw[2] if y <= 23 else cw[1]

    fill_mask_outlined(img, stem_mask, cw[0], shade_white_stem)

    # 2. Three blunt icicles hanging beneath the wide blue ice cap
    # Left blunt icicle (overhanging left of stem with 1px air gap at x=10)
    icicle_left = [
        "02310",
        "05420",
        "05420",
        "05320",
        " 0530",
        " 0420",
        "  00 ",
    ]
    # Center blunt icicle (hanging down in front of white stem)
    icicle_center = [
        "02310",
        "05420",
        "05420",
        "05320",
        " 0530",
        " 0420",
        "  00 ",
    ]
    # Right blunt icicle (overhanging right of stem with 1px air gap at x=21)
    icicle_right = [
        "01210",
        "04310",
        "04310",
        "04210",
        "0420 ",
        "0320 ",
        " 00  ",
    ]
    stamp_template(img, 5, 17, icicle_left, blue)
    stamp_template(img, 14, 18, icicle_center, blue)
    stamp_template(img, 22, 17, icicle_right, blue)

    # 3. Wide overhanging blue ice cap with flattened sitting patch on top plane
    cap_rows = {
        3: (9, 22),
        4: (7, 24),
        5: (5, 26),
        6: (4, 27),
        7: (3, 28),
        8: (3, 28),
        9: (3, 28),
        10: (3, 28),
        11: (3, 28),
        12: (3, 28),
        13: (3, 28),
        14: (3, 28),
        15: (4, 27),
        16: (5, 26),
        17: (10, 21),
    }
    cap_mask = [[False] * 32 for _ in range(32)]
    for y, (x0, x1) in cap_rows.items():
        for x in range(x0, x1 + 1):
            cap_mask[y][x] = True

    def in_flat_seat(x, y):
        return ((x - 15.5) / 7.6) ** 2 + ((y - 7.0) / 3.0) ** 2 <= 1.0

    def shade_ice_cap(x, y):
        # Flattened oval sitting patch on the 3/4 top plane (y=4..10)
        if in_flat_seat(x, y):
            on_seat_rim = (
                not in_flat_seat(x - 1, y)
                or not in_flat_seat(x + 1, y)
                or not in_flat_seat(x, y - 1)
                or not in_flat_seat(x, y + 1)
            )
            if on_seat_rim:
                # Recessed bevel step at back-top edge, crisp frost ridge along front edge
                if y <= 5:
                    return blue[3] if x <= 17 else blue[2]
                if y >= 9:
                    return cw[5] if x <= 18 else blue[5]
                return blue[5] if x < 15 else blue[3]

            # Smooth planar diagonal ice sheen across the flat seat
            diag = x + 2 * y
            if diag in (22, 23):
                return cw[5] if x <= 15 else blue[5]
            if diag == 27:
                return blue[5]
            if x >= 20 and y <= 6:
                return blue[3]
            return blue[4]

        # Sloped outer top-plane shoulder surrounding the flattened seat (y <= 11)
        if y <= 11:
            if y == 11:
                # Front-top facet edge between top plane and front vertical wall
                if x <= 14:
                    return cw[5] if 7 <= x <= 11 else blue[5]
                if x <= 21:
                    return blue[4]
                return blue[3]
            if x <= 8:
                if x <= 6 and 6 <= y <= 8:
                    return cw[5]
                return blue[5]
            if x >= 23:
                return blue[3] if y <= 8 else blue[2]
            return blue[4]

        # Thick crystalline front face overhanging the stem (y=12..16)
        if y >= 15 and not cap_mask[y + 1][x]:
            return blue[2] if x <= 14 else blue[1]

        if x <= 7:
            return blue[5] if x == 4 and y <= 13 else blue[4]
        if x <= 13:
            if x in (8, 9) and y <= 14:
                return blue[5]
            return blue[4] if y <= 14 else blue[3]
        if x <= 19:
            if x == 14 and y <= 14:
                return blue[4]
            return blue[3] if y <= 14 else blue[2]
        if x <= 24:
            if x == 20 and y <= 13:
                return blue[3]
            return blue[2]
        return blue[1]

    fill_mask_outlined(img, cap_mask, blue[0], shade_ice_cap)

    return img


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{sprite_id}: invalid mode/size {img.mode} {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-woolly-rocking-bassinet": make_woolly_rocking_bassinet(),
        "fa-snowy-copper-tuba": make_snowy_copper_tuba(),
        "fa-ice-mushroom-stool": make_ice_mushroom_stool(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()