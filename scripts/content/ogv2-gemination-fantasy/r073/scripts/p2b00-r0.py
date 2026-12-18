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
VALID_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def draw_contact_shadow(img, cx, cy, rx, ry):
    ink = PAL["ink"]
    for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 2))):
        for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 2))):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d = dx * dx + dy * dy
            if d <= 0.55:
                put(img, x, y, ink[0])
            elif d <= 1.0:
                put(img, x, y, ink[1])


def draw_agave_blade(img, p0, p1, p2, max_hw, shade_bias=0):
    teal = PAL["teal"]
    brick = PAL["brick"]
    steps = 64
    samples = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        bx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        by = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        tx = 2 * mt * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
        ty = 2 * mt * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
        tlen = math.hypot(tx, ty) or 1.0
        tx /= tlen
        ty /= tlen
        nx, ny = -ty, tx
        if nx * (-0.707) + ny * (-0.707) < 0:
            nx, ny = -nx, -ny
        samples.append((t, bx, by, nx, ny))

    def hw_at(t):
        if t <= 0.52:
            return max_hw * (0.76 + 0.24 * math.sin((t / 0.52) * (math.pi * 0.5)))
        u = (t - 0.52) / 0.48
        return max_hw * max(0.0, 1.0 - (u ** 1.32))

    inside = {}
    w, h = img.size
    for y in range(h):
        for x in range(w):
            best_d = 999.0
            best_info = None
            for t, bx, by, nx, ny in samples:
                dx = x - bx
                dy = y - by
                d = math.hypot(dx, dy)
                if d < best_d:
                    best_d = d
                    signed = dx * nx + dy * ny
                    best_info = (t, d, signed)
            if best_info is not None:
                t, d, signed = best_info
                hw = hw_at(t)
                if d <= hw + 0.15:
                    inside[(x, y)] = (t, d, signed, max(hw, 0.35))

    for (x, y), (t, d, signed, hw) in inside.items():
        is_border = False
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + ox, y + oy) not in inside:
                is_border = True
                break
        if is_border and t >= 0.06:
            put(img, x, y, teal[0])
        else:
            s = signed / hw
            if t < 0.16:
                idx = 1 if s < 0 else 2
            elif s >= 0.25:
                idx = 4 if (t < 0.85 and s < 0.78) else 3
                if 0.26 <= t <= 0.78 and 0.35 <= s <= 0.72 and shade_bias >= 0:
                    idx = 5
            elif s >= -0.22:
                idx = 3
            else:
                idx = 2
            idx = max(1, min(5, idx + shade_bias))
            put(img, x, y, teal[idx])

    tip_x, tip_y = int(round(p2[0])), int(round(p2[1]))
    put(img, tip_x, tip_y, brick[1])
    for t_tooth in (0.42, 0.68):
        idx_s = int(t_tooth * steps)
        _, bx, by, nx, ny = samples[idx_s]
        hw = hw_at(t_tooth)
        tx = int(round(bx + nx * (hw + 0.2)))
        ty = int(round(by + ny * (hw + 0.2)))
        if (tx, ty) in inside:
            put(img, tx, ty, teal[5])


def make_agave_pot():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    aka = PAL["aka"]
    soil = PAL["soil"]

    draw_contact_shadow(img, 15.5, 29.3, 8.2, 1.9)

    # Back rim and soil interior
    cx, cy = 15.5, 15.2
    for y in range(11, 20):
        for x in range(5, 27):
            dx = (x - cx) / 10.3
            dy = (y - cy) / 4.0
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d >= 0.74:
                    put(img, x, y, aka[0])
                else:
                    light = -dx * 0.7 - dy * 0.5
                    c = aka[6] if light > 0.2 else (aka[5] if light > -0.2 else aka[4])
                    put(img, x, y, c)

    for y in range(12, 19):
        for x in range(7, 24):
            dx = (x - cx) / 8.0
            dy = (y - 15.4) / 2.7
            if dx * dx + dy * dy <= 1.0:
                n = ((x * 7 + y * 13) % 5)
                if dx + dy < -0.3:
                    c = soil[2] if n < 3 else soil[3]
                elif dx > 0.3:
                    c = soil[0] if n < 2 else soil[1]
                else:
                    c = soil[1] if n < 3 else soil[2]
                put(img, x, y, c)

    # Rosette back and middle broad agave blades
    draw_agave_blade(img, (14.0, 14.5), (9.0, 6.5), (5.0, 2.0), 2.5, shade_bias=0)
    draw_agave_blade(img, (17.0, 14.5), (22.0, 6.5), (26.0, 2.0), 2.5, shade_bias=-1)
    draw_agave_blade(img, (15.5, 14.5), (15.2, 7.0), (15.0, 1.0), 2.6, shade_bias=0)
    draw_agave_blade(img, (13.0, 15.0), (6.0, 9.5), (1.0, 9.0), 2.7, shade_bias=0)
    draw_agave_blade(img, (18.0, 15.0), (25.0, 9.5), (30.0, 9.0), 2.7, shade_bias=-1)
    draw_agave_blade(img, (14.5, 15.0), (11.0, 9.5), (9.0, 5.0), 2.4, shade_bias=0)
    draw_agave_blade(img, (16.5, 15.0), (20.0, 9.5), (22.0, 5.0), 2.4, shade_bias=0)
    draw_agave_blade(img, (11.5, 15.2), (5.5, 14.2), (1.0, 16.0), 2.5, shade_bias=0)
    draw_agave_blade(img, (19.5, 15.2), (25.5, 14.2), (30.0, 16.0), 2.5, shade_bias=-1)

    # V-break profile in the front rim (x=10..20, vertex at x=15, y=23)
    v_break = {
        10: 18,
        11: 19,
        12: 20,
        13: 21,
        14: 22,
        15: 23,
        16: 22,
        17: 21,
        18: 20,
        19: 19,
        20: 18,
    }

    # Lower terracotta pot body (y=16..29)
    for y in range(16, 30):
        t_y = (y - 16) / 12.0
        half_w = 8.8 - 2.1 * min(1.0, t_y)
        if y == 28:
            half_w = 6.2
        elif y == 29:
            half_w = 4.6
        xl = int(round(15.5 - half_w))
        xr = int(round(15.5 + half_w))
        for x in range(xl, xr + 1):
            if x in v_break and y < v_break[x]:
                if y >= 16:
                    c_soil = soil[1] if ((x + y) % 2 == 0) else soil[0]
                    if x in (13, 14) and y < 19:
                        c_soil = soil[2]
                    put(img, x, y, c_soil)
                continue

            u = (x - 15.5) / max(half_w, 1.0)
            y_bot_curve = 27.6 + 1.5 * math.sqrt(max(0.0, 1.0 - u * u))
            if y > int(round(y_bot_curve)):
                continue

            is_edge = (x == xl or x == xr or y == int(round(y_bot_curve)))
            if is_edge:
                put(img, x, y, aka[0])
                continue

            if x in v_break and y == v_break[x]:
                put(img, x, y, aka[0])
                continue
            if x in v_break and y == v_break[x] + 1:
                # Chipped fracture thickness along V-break
                put(img, x, y, aka[6] if x >= 15 else aka[3])
                continue

            # Cylindrical terracotta shading from top-left
            if u < -0.68:
                c = aka[4]
            elif u < -0.25:
                c = aka[6] if y < 25 else aka[5]
            elif u < 0.15:
                c = aka[5]
            elif u < 0.52:
                c = aka[4]
            elif u < 0.78:
                c = aka[3]
            else:
                c = aka[2]

            # Subtle under-rim shadow on intact sides
            if x not in v_break and y == 19:
                c = aka[2] if u > 0 else aka[3]
            # Base foot ring highlight
            if y == int(round(y_bot_curve)) - 1 and -0.5 < u < 0.2:
                c = aka[5]
            put(img, x, y, c)

    # Intact front rolled rim shoulders on left (x=5..10) and right (x=20..26)
    for x in range(5, 27):
        if 10 < x < 20:
            continue
        u = (x - 15.5) / 10.3
        if abs(u) > 1.0:
            continue
        y_rim_center = 15.2 + 3.4 * math.sqrt(max(0.0, 1.0 - u * u))
        yt = int(round(y_rim_center)) - 1
        ym = int(round(y_rim_center))
        yb = int(round(y_rim_center)) + 1
        if x in (5, 26):
            put(img, x, ym, aka[0])
            continue
        put(img, x, yt, aka[0])
        if x == 10 or x == 20:
            put(img, x, ym, aka[0])
            put(img, x, yb, aka[0])
        else:
            if u < -0.2:
                put(img, x, ym, aka[7] if u > -0.75 else aka[6])
                put(img, x, yb, aka[5])
            else:
                put(img, x, ym, aka[4] if u < 0.65 else aka[3])
                put(img, x, yb, aka[2])
            put(img, x, yb + 1, aka[0])

    # Cast shadow on pot front under the low projecting blade
    for sx, sy in ((15, 24), (16, 24), (15, 25), (16, 25), (14, 26), (15, 26), (14, 27)):
        put(img, sx, sy, aka[1])

    # Low front agave blade projecting forward right through the wide V-break
    draw_agave_blade(img, (15.0, 17.2), (14.4, 22.0), (13.0, 27.0), 2.35, shade_bias=0)

    return img


def draw_lemon_cucumber(img, cx, cy, rx, ry):
    yel = PAL["yellow"]
    cream = PAL["cream"]
    inside = set()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                inside.add((x, y))

    for (x, y) in inside:
        is_border = False
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + ox, y + oy) not in inside:
                is_border = True
                break
        if is_border:
            put(img, x, y, yel[0])
        else:
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            light = -0.68 * dx - 0.68 * dy
            # Subtle lemon-cucumber longitudinal rib wave
            angle = math.atan2(dy, dx)
            rib = 0.08 * math.sin(angle * 5.0)
            val = light + rib
            if val > 0.52:
                c = cream[6] if (dx < -0.25 and dy < -0.25 and val > 0.68) else yel[5]
            elif val > 0.14:
                c = yel[4]
            elif val > -0.26:
                c = yel[3]
            else:
                c = yel[2]
            put(img, x, y, c)

    # Characteristic dark blossom-end scar dot on lower-right side
    bx = int(round(cx + rx * 0.35))
    by = int(round(cy + ry * 0.25))
    if (bx, by) in inside:
        put(img, bx, by, yel[1])


def make_lemon_cucumber_bowl():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    moss = PAL["moss"]
    grn = PAL["green"]

    draw_contact_shadow(img, 15.5, 14.3, 10.2, 1.3)
    for sx in range(18, 25):
        put(img, sx, 15, PAL["ink"][1])

    # Back half of green wicker bowl & dark woven interior
    cx, cy = 15.5, 6.4
    for y in range(2, 11):
        for x in range(2, 30):
            dx = (x - cx) / 13.6
            dy = (y - cy) / 3.8
            d = dx * dx + dy * dy
            if d <= 1.0:
                is_outer = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    ndx = (x + ox - cx) / 13.6
                    ndy = (y + oy - cy) / 3.8
                    if ndx * ndx + ndy * ndy > 1.0:
                        is_outer = True
                        break
                if is_outer:
                    put(img, x, y, moss[0])
                elif d >= 0.76 and y <= 7:
                    c = moss[5] if (dx < -0.2 and x % 2 == 0) else (moss[4] if dx < 0.3 else moss[3])
                    put(img, x, y, c)
                else:
                    weave = ((x // 2) + y) % 2
                    put(img, x, y, moss[2] if (weave == 0 and dx > 0.2) else moss[1])

    # Five distinct round lemon-yellow cucumbers (3 in back row, 2 in front row)
    draw_lemon_cucumber(img, 8.0, 4.9, 3.3, 3.0)
    draw_lemon_cucumber(img, 15.5, 4.0, 3.4, 3.0)
    draw_lemon_cucumber(img, 23.0, 4.9, 3.3, 3.0)
    draw_lemon_cucumber(img, 11.8, 6.4, 3.4, 3.0)
    draw_lemon_cucumber(img, 19.2, 6.4, 3.4, 3.0)

    # Shallow woven wicker front lip and curved bowl wall
    for x in range(2, 30):
        u = (x - 15.5) / 13.5
        if abs(u) > 1.0:
            continue
        y_lip = 6.3 + 3.4 * math.sqrt(max(0.0, 1.0 - u * u))
        y_bot = 6.6 + 7.5 * (max(0.0, 1.0 - (u * 0.97) ** 2) ** 0.62)
        yt = int(round(y_lip))
        yb = int(round(y_bot))
        if x in (2, 29):
            for yy in range(6, 9):
                put(img, x, yy, moss[0])
            continue

        # Inner/top dark border of front lip
        put(img, x, yt - 1, moss[0])

        # Braided rope lip row
        braid = (x % 2 == 0)
        if u < -0.25:
            lip_c = moss[5] if braid else moss[4]
        elif u < 0.35:
            lip_c = moss[4] if braid else moss[3]
        else:
            lip_c = moss[3] if braid else moss[2]
        put(img, x, yt, lip_c)

        # Checkered green wicker front face
        for yy in range(yt + 1, yb):
            weave = ((x // 2) + yy) % 2
            if u < -0.3:
                wc = moss[4] if weave == 0 else moss[3]
                if u < -0.55 and weave == 0 and yy == yt + 1:
                    wc = moss[5]
            elif u < 0.28:
                wc = moss[3] if weave == 0 else moss[2]
            else:
                wc = moss[2] if weave == 0 else moss[1]
            put(img, x, yy, wc)

        # Bottom outline
        if yb >= yt:
            put(img, x, yb, moss[0])

    # Subtle shadow cast on wicker front face by trailing vine
    for sx, sy in ((16, 11), (17, 11), (17, 12), (18, 12), (18, 13)):
        put(img, sx, sy, moss[1])

    # Thick curling vine trailing over the low front lip + small leaf
    thick_stem = [
        (13, 7), (14, 7),
        (14, 8), (15, 8),
        (14, 9), (15, 9),
        (15, 10), (16, 10),
        (15, 11), (16, 11),
        (16, 12), (17, 12),
        (17, 13), (18, 13),
        (18, 14), (19, 14), (20, 14),
    ]
    leaf_pixels = [
        (11, 9), (12, 8), (12, 9), (13, 9), (12, 10),
    ]
    vine_body = set(thick_stem) | set(leaf_pixels)

    # Outline around thick vine and leaf
    for (vx, vy) in vine_body:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = vx + ox, vy + oy
            if (nx, ny) not in vine_body:
                put(img, nx, ny, grn[0])

    # Shade thick vine stem (2px wide: top/left highlight, bottom/right mid-shade)
    lit_vine = {
        (13, 7), (14, 8), (14, 9), (15, 10), (15, 11), (16, 12), (17, 13), (18, 14), (19, 14)
    }
    for (vx, vy) in thick_stem:
        if (vx, vy) in ((14, 8), (14, 9), (15, 10)):
            put(img, vx, vy, grn[5])
        elif (vx, vy) in lit_vine:
            put(img, vx, vy, grn[4])
        else:
            put(img, vx, vy, grn[3] if vy < 13 else grn[2])

    # Shade small leaf near lip
    put(img, 12, 8, grn[5])
    put(img, 11, 9, grn[4])
    put(img, 12, 9, grn[4])
    put(img, 13, 9, grn[3])
    put(img, 12, 10, grn[2])

    # Open curling tendril spiral at front right (x=20..24, y=10..15)
    curl_outline = [
        (20, 15), (21, 15), (22, 15),
        (23, 14), (24, 13), (24, 12),
        (23, 11), (22, 10), (21, 10),
        (20, 11), (19, 12), (20, 13),
        (21, 12), (22, 13),
    ]
    for cx_p, cy_p in curl_outline:
        put(img, cx_p, cy_p, grn[0])

    curl_lit = [
        ((20, 14), grn[4]),
        ((21, 14), grn[4]),
        ((22, 14), grn[3]),
        ((23, 13), grn[3]),
        ((23, 12), grn[4]),
        ((22, 11), grn[5]),
        ((21, 11), grn[5]),
        ((20, 12), grn[4]),
        ((21, 13), grn[3]),
    ]
    for (cx_p, cy_p), col in curl_lit:
        put(img, cx_p, cy_p, col)

    return img


def make_sunhat_birdbath():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    conc = PAL["concrete"]
    stone = PAL["stone"]
    kinari = PAL["kinari"]
    blue = PAL["blue"]
    cwhite = PAL["coolwhite"]

    draw_contact_shadow(img, 15.5, 29.8, 9.2, 1.8)

    # 1. Short wooden tree stump (y=20..30)
    # Cut top surface of stump peeking around the balanced stone hat crown
    for y in range(20, 24):
        for x in range(9, 23):
            dx = (x - 15.5) / 6.6
            dy = (y - 21.8) / 1.7
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d >= 0.76:
                    put(img, x, y, wood[0])
                elif dx < -0.2:
                    put(img, x, y, cedar[6] if dx < -0.5 else cedar[5])
                else:
                    put(img, x, y, cedar[4])

    # Stump bark trunk & flaring root toes
    for y in range(22, 30):
        xl, xr = 9, 22
        if y == 28:
            xl, xr = 8, 23
        elif y == 29:
            xl, xr = 7, 24

        for x in range(xl, xr + 1):
            if y == 29 and x in (12, 19):
                continue
            is_bottom = (y == 29) or (y == 28 and x in (12, 19))
            if x == xl or x == xr or is_bottom:
                put(img, x, y, wood[0])
                continue

            # Vertical bark ridges lit from top-left
            if x in (8, 9):
                c = wood[5]
            elif x in (10, 11):
                c = wood[6] if (x == 11 and 24 <= y <= 27) else wood[5]
            elif x == 12:
                c = wood[3]
            elif x in (13, 14):
                c = wood[5] if x == 14 else wood[4]
            elif x == 15:
                c = wood[4]
            elif x == 16:
                c = wood[2]
            elif x in (17, 18):
                c = wood[3]
            elif x == 19:
                c = wood[2]
            else:
                c = wood[1]

            # Shadow directly beneath the balanced stone hat crown
            if y == 22 and 11 <= x <= 20:
                c = wood[1]
            elif y == 23 and 12 <= x <= 19:
                c = wood[2] if x < 16 else wood[1]
            put(img, x, y, c)

    # Extra root toe grounding outlines at y=30
    for rx_p in (8, 9, 10, 14, 15, 16, 17, 21, 22, 23):
        put(img, rx_p, 30, wood[0])
    for rx_p, rc in ((9, wood[4]), (15, wood[3]), (16, wood[2]), (22, wood[1])):
        put(img, rx_p, 29, rc)

    # 2. Upturned stone hat crown resting on the stump (y=13..22)
    crown_spans = {
        13: (8, 23),
        14: (8, 23),
        15: (8, 23),
        16: (8, 23),
        17: (9, 22),
        18: (9, 22),
        19: (10, 21),
        20: (10, 21),
        21: (11, 20),
        22: (12, 19),
    }
    for y, (xl, xr) in crown_spans.items():
        for x in range(xl, xr + 1):
            is_edge = (x == xl or x == xr or y == 22)
            if y == 21 and x in (11, 20):
                is_edge = True
            if is_edge:
                put(img, x, y, conc[0])
            else:
                u = (x - 15.5) / 7.5
                weave = (x + y) % 2
                if u < -0.35:
                    c = conc[5] if weave == 0 else conc[4]
                elif u < 0.25:
                    c = conc[4] if weave == 0 else conc[3]
                else:
                    c = conc[3] if weave == 0 else conc[2]
                if y <= 15:
                    c = conc[1] if u > 0 else conc[2]
                put(img, x, y, c)

    # 3. Carved stone ribbon band & sculpted bow at the front of the crown (y=16..21)
    # Ribbon band wrapping left and right sides of the crown
    for x in (9, 10, 11):
        put(img, x, 16, stone[1])
        put(img, x, 17, stone[6] if x == 10 else stone[5])
        put(img, x, 18, stone[4])
        put(img, x, 19, stone[0] if x == 9 else stone[1])
    for x in (20, 21, 22):
        put(img, x, 16, stone[1])
        put(img, x, 17, stone[3] if x < 22 else stone[0])
        put(img, x, 18, stone[2] if x < 22 else stone[0])
        put(img, x, 19, stone[0] if x == 22 else stone[1])

    # Carved front bow: left loop (x=11..14), center knot (x=15..16), right loop (x=17..20)
    bow_pixels = {
        # Left bow loop
        (12, 15): stone[1], (13, 15): stone[1],
        (11, 16): stone[5], (12, 16): kinari[4], (13, 16): stone[6], (14, 16): stone[2],
        (11, 17): stone[6], (12, 17): stone[5], (13, 17): stone[1], (14, 17): stone[1],
        (11, 18): stone[5], (12, 18): stone[2], (13, 18): stone[4], (14, 18): stone[1],
        (11, 19): stone[1], (12, 19): stone[3], (13, 19): stone[2], (14, 19): stone[1],
        # Center ribbon knot
        (15, 16): stone[1], (16, 16): stone[1],
        (15, 17): kinari[4], (16, 17): stone[5],
        (15, 18): stone[5], (16, 18): stone[3],
        (15, 19): stone[1], (16, 19): stone[1],
        # Right bow loop
        (18, 15): stone[1], (19, 15): stone[1],
        (17, 16): stone[2], (18, 16): stone[5], (19, 16): stone[4], (20, 16): stone[2],
        (17, 17): stone[1], (18, 17): stone[1], (19, 17): stone[4], (20, 17): stone[3],
        (17, 18): stone[1], (18, 18): stone[3], (19, 18): stone[1], (20, 18): stone[2],
        (17, 19): stone[1], (18, 19): stone[2], (19, 19): stone[1], (20, 19): stone[1],
        # Carved short ribbon tails
        (13, 20): stone[5], (14, 20): stone[3], (13, 21): stone[4], (14, 21): stone[1],
        (17, 20): stone[3], (18, 20): stone[4], (17, 21): stone[1], (18, 21): stone[2],
    }
    for (bx, by), bcol in bow_pixels.items():
        put(img, bx, by, bcol)

    # 4. Broad floppy stone sunhat brim (x=1..30, y=2..16)
    brim_top = {}
    col_bounds = {}
    for x in range(1, 31):
        u = (x - 15.5) / 14.5
        u_clamped = max(-1.0, min(1.0, u))
        y_center = (
            8.6
            - 0.95 * (u_clamped * u_clamped)
            + 0.30 * u_clamped
            - 0.52 * (1.0 - u_clamped * u_clamped) * math.cos(u_clamped * math.pi * 2.3)
        )
        base_span = math.sqrt(max(0.0, 1.0 - u_clamped * u_clamped))
        half_h = max(0.75, base_span * (5.35 - 0.55 * math.cos(u_clamped * math.pi * 2.2)))
        ybk = int(round(y_center - half_h))
        yfr = int(round(y_center + half_h))
        col_bounds[x] = (ybk, yfr)
        for y in range(ybk, yfr + 1):
            brim_top[(x, y)] = (u_clamped, y_center, half_h)

    # Stone brim top surface with carved concentric straw-hat weave ridges
    for (x, y), (u, y_center, half_h) in brim_top.items():
        is_border = False
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + ox, y + oy) not in brim_top:
                is_border = True
                break
        if is_border and y <= y_center:
            put(img, x, y, conc[0])
            continue

        rx_n = (x - 15.5) / 14.5
        ry_n = (y - 8.5) / 5.4
        r_ell = math.hypot(rx_n, ry_n)
        light = -0.65 * rx_n - 0.55 * ry_n
        braid = 0.22 * math.sin(r_ell * 20.0)
        stitch = 0.08 if ((x + y) % 3 == 0) else -0.04
        val = light + braid + stitch

        if val > 0.36:
            c = conc[6]
        elif val > 0.04:
            c = conc[5]
        elif val > -0.28:
            c = conc[4]
        else:
            c = conc[3]
        put(img, x, y, c)

    # Front floppy brim stone thickness bevel and crisp dark outline
    for x in range(1, 31):
        ybk, yfr = col_bounds[x]
        u = (x - 15.5) / 14.5
        if x in (1, 30):
            for yy in range(ybk, yfr + 2):
                put(img, x, yy, conc[0])
            continue
        # Bright upper front lip edge on lit left/center, mid stone on right
        put(img, x, yfr, conc[6] if u < -0.15 else (conc[5] if u < 0.35 else conc[4]))
        # Stone rim thickness row
        put(img, x, yfr + 1, conc[3] if u < 0.2 else conc[2])
        # Bottom outline of floppy front brim
        put(img, x, yfr + 2, conc[0])

    # 5. Enclosed blue water inside the upturned hat basin (cx=15.5, cy=8.4)
    wcx, wcy, wrx, wry = 15.5, 8.4, 8.0, 3.1
    water_set = set()
    for y in range(4, 13):
        for x in range(7, 25):
            dx = (x - wcx) / wrx
            dy = (y - wcy) / wry
            if dx * dx + dy * dy <= 1.0:
                water_set.add((x, y))

    for (x, y) in water_set:
        is_rim = False
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + ox, y + oy) not in water_set:
                is_rim = True
                break
        dx = (x - wcx) / wrx
        dy = (y - wcy) / wry
        if is_rim:
            # Chiseled inner stone basin wall around the water
            if dx + dy < -0.1:
                put(img, x, y, conc[1])
            elif dx + dy < 0.35:
                put(img, x, y, conc[2])
            else:
                put(img, x, y, conc[5])
        else:
            depth_shade = dx * 0.55 + dy * 0.65
            if depth_shade < -0.38:
                put(img, x, y, blue[1])
            elif depth_shade < -0.12:
                put(img, x, y, blue[2])
            elif depth_shade < 0.28:
                put(img, x, y, blue[3])
            else:
                put(img, x, y, blue[4])

    # Crisp water surface ripples and bright glints
    for rx_p, ry_p in ((11, 7), (12, 7), (13, 7), (14, 7), (15, 9), (16, 9), (17, 9), (18, 9), (19, 9), (20, 8)):
        if (rx_p, ry_p) in water_set:
            put(img, rx_p, ry_p, blue[5])
    for gx, gy in ((12, 7), (17, 9)):
        if (gx, gy) in water_set:
            put(img, gx, gy, cwhite[5])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in VALID_RGB:
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: off-palette color {(r, g, b)} at ({x}, {y})")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-garden-broken-rim-agave-pot", (32, 32), make_agave_pot()),
        ("fa-garden-lemon-cucumber-bowl", (32, 16), make_lemon_cucumber_bowl()),
        ("fa-garden-sunhat-birdbath", (32, 32), make_sunhat_birdbath()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()