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
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for cols in PAL.values()
    for c in cols
}


def put(img, x, y, col, only_empty=False):
    if 0 <= x < img.width and 0 <= y < img.height:
        if only_empty and img.getpixel((x, y))[3] != 0:
            return
        img.putpixel((x, y), col)


def draw_ellipse_shadow(img, cx, cy, rx, ry, col_outer, col_inner):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 0.45:
                put(img, x, y, col_inner, only_empty=True)
            elif d2 <= 1.0:
                put(img, x, y, col_outer, only_empty=True)


def seg_closest_point(px, py, ax, ay, bx, by):
    vx = bx - ax
    vy = by - ay
    l2 = vx * vx + vy * vy
    if l2 <= 1e-9:
        return ax, ay, 0.0
    t = ((px - ax) * vx + (py - ay) * vy) / l2
    t = max(0.0, min(1.0, t))
    return ax + t * vx, ay + t * vy, t


def draw_shaded_tube(img, pts_r, ramp, light_dir=(-0.6, -0.65, 0.47)):
    """Draw a smooth 2D polyline tube with exact 1px ramp[0] outline and 3D cylindrical shading."""
    lx, ly, lz = light_dir
    lm = math.sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / lm, ly / lm, lz / lm

    for y in range(img.height):
        for x in range(img.width):
            best_d = 999.0
            best_cx = 0.0
            best_cy = 0.0
            best_rin = 1.0
            for i in range(len(pts_r) - 1):
                ax, ay, ra = pts_r[i]
                bx, by, rb = pts_r[i + 1]
                cx, cy, t = seg_closest_point(x, y, ax, ay, bx, by)
                d = math.hypot(x - cx, y - cy)
                rin = ra + (rb - ra) * t
                if d - rin < best_d - best_rin:
                    best_d = d
                    best_cx = cx
                    best_cy = cy
                    best_rin = rin
            rout = best_rin + 1.0
            if best_d <= best_rin:
                r_norm = max(best_rin, 0.5)
                nx = max(-1.0, min(1.0, (x - best_cx) / r_norm))
                ny = max(-1.0, min(1.0, (y - best_cy) / r_norm))
                nz = math.sqrt(max(0.0, 1.0 - nx * nx - ny * ny))
                ndotl = nx * lx + ny * ly + nz * lz
                if ndotl > 0.72:
                    c = ramp[min(len(ramp) - 1, 5)]
                elif ndotl > 0.42:
                    c = ramp[4]
                elif ndotl > 0.08:
                    c = ramp[3]
                elif ndotl > -0.25:
                    c = ramp[2]
                else:
                    c = ramp[1]
                put(img, x, y, c)
            elif best_d <= rout:
                put(img, x, y, ramp[0])


def build_farriers_knee_cradle():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    steel = PAL["steel"]
    wood = PAL["wood"]
    pave = PAL["pavement"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadows under the flared tripod feet & central post
    draw_ellipse_shadow(img, 22.0, 23.0, 3.2, 1.4, pave[1], pave[0])
    draw_ellipse_shadow(img, 15.5, 26.2, 3.8, 1.6, pave[1], pave[0])
    draw_ellipse_shadow(img, 5.5, 29.3, 3.6, 1.4, pave[1], ink[0])
    draw_ellipse_shadow(img, 25.5, 29.3, 3.6, 1.4, pave[1], ink[0])
    for sx in range(8, 13):
        put(img, sx, 28, pave[1], only_empty=True)
    for sx in range(19, 23):
        put(img, sx, 28, pave[1], only_empty=True)

    # 2. Rear tripod leg (extending back-right in 3/4 perspective)
    rear_leg = [
        (16.0, 24.5, 0.9),
        (19.5, 23.0, 0.9),
        (22.2, 22.0, 1.25),
    ]
    draw_shaded_tube(img, rear_leg, steel)
    # Flared flat pad highlight on rear foot
    put(img, 21, 21, steel[4])
    put(img, 22, 21, steel[4])
    put(img, 22, 22, steel[3])

    # 3. Front-left and front-right flared tripod legs
    left_leg = [
        (15.0, 24.5, 1.05),
        (10.0, 26.8, 1.05),
        (6.2, 28.2, 1.25),
        (4.5, 28.4, 1.35),
    ]
    right_leg = [
        (16.0, 24.5, 1.05),
        (21.0, 26.8, 1.05),
        (24.8, 28.2, 1.25),
        (26.5, 28.4, 1.35),
    ]
    draw_shaded_tube(img, left_leg, steel)
    draw_shaded_tube(img, right_leg, steel)

    # Extra crisp 3/4 top planes on the two front flared tripod pads
    for fx, fy, c in [
        (4, 28, steel[5]), (5, 28, steel[5]), (6, 28, steel[4]),
        (4, 29, steel[3]), (5, 29, steel[2]), (6, 29, steel[2]),
        (24, 28, steel[4]), (25, 28, steel[5]), (26, 28, steel[4]),
        (25, 29, steel[2]), (26, 29, steel[1]), (27, 29, steel[1]),
    ]:
        put(img, fx, fy, c)

    # 4. Curved iron yoke & two upright prongs
    left_yoke = [
        (14.5, 19.8, 1.15),
        (10.2, 18.5, 1.10),
        (7.4, 15.8, 1.10),
        (6.5, 11.5, 1.15),
        (6.5, 5.5, 1.35),
    ]
    right_yoke = [
        (16.5, 19.8, 1.15),
        (20.8, 18.5, 1.10),
        (23.6, 15.8, 1.10),
        (24.5, 11.5, 1.15),
        (24.5, 5.5, 1.35),
    ]
    draw_shaded_tube(img, left_yoke, steel)
    draw_shaded_tube(img, right_yoke, steel)

    # Central vertical post & locking height-collar
    for y in range(19, 26):
        put(img, 13, y, steel[0])
        put(img, 14, y, steel[4])
        put(img, 15, y, steel[5] if y < 23 else steel[4])
        put(img, 16, y, steel[3])
        put(img, 17, y, steel[1])
        put(img, 18, y, steel[0])
    for x in range(14, 18):
        put(img, x, 18, steel[0])
        put(img, x, 26, steel[0])
    put(img, 14, 19, steel[5])
    put(img, 15, 19, steel[4])
    put(img, 16, 19, steel[3])

    # Locking collar ring + thumb-screw on central post
    for x in range(12, 20):
        put(img, x, 20, steel[0])
        put(img, x, 23, steel[0])
    put(img, 12, 21, steel[0])
    put(img, 12, 22, steel[0])
    put(img, 13, 21, steel[5])
    put(img, 14, 21, steel[6])
    put(img, 15, 21, steel[5])
    put(img, 16, 21, steel[4])
    put(img, 17, 21, steel[3])
    put(img, 18, 21, steel[2])
    put(img, 13, 22, steel[3])
    put(img, 14, 22, steel[4])
    put(img, 15, 22, steel[3])
    put(img, 16, 22, steel[2])
    put(img, 17, 22, steel[1])
    put(img, 18, 22, steel[1])
    # Thumb-screw knob on right of collar
    put(img, 19, 21, steel[5])
    put(img, 20, 21, steel[4])
    put(img, 21, 21, steel[0])
    put(img, 19, 22, steel[2])
    put(img, 20, 22, steel[0])
    put(img, 20, 20, steel[0])

    # 5. Crisp 3/4 blunt iron prong top planes (left around x=4..9, right around x=22..27)
    for px0 in (4, 22):
        for x in range(px0 + 1, px0 + 5):
            put(img, x, 3, steel[0])
        put(img, px0, 4, steel[0])
        put(img, px0 + 5, 4, steel[0])
        put(img, px0, 5, steel[0])
        put(img, px0 + 5, 5, steel[0])
        put(img, px0, 6, steel[0])
        put(img, px0 + 5, 6, steel[0])
        # Oval 3/4 top cap plane
        put(img, px0 + 1, 4, steel[6])
        put(img, px0 + 2, 4, steel[5])
        put(img, px0 + 3, 4, steel[5])
        put(img, px0 + 4, 4, steel[4])
        put(img, px0 + 1, 5, steel[5])
        put(img, px0 + 2, 5, steel[5])
        put(img, px0 + 3, 5, steel[4])
        put(img, px0 + 4, 5, steel[3])
        # Front cylindrical rim of blunt cap
        put(img, px0 + 1, 6, steel[4])
        put(img, px0 + 2, 6, steel[3])
        put(img, px0 + 3, 6, steel[2])
        put(img, px0 + 4, 6, steel[1])

    # 6. Deep brown leather sling spanning the two prongs, empty dip facing forward
    # Left & right wrapped leather cuffs (x=4..8 and x=23..27, y=7..11)
    for cuff_x0, is_left in ((4, True), (22, False)):
        for y in range(7, 12):
            put(img, cuff_x0, y, wood[0])
            put(img, cuff_x0 + 5, y, wood[0])
        for x in range(cuff_x0 + 1, cuff_x0 + 5):
            put(img, x, 7, wood[0])
            put(img, x, 11, wood[0])
        for y in range(8, 11):
            shades = [wood[4], wood[5], wood[3], wood[2]] if is_left else [wood[4], wood[3], wood[2], wood[1]]
            if y == 10:
                shades = [wood[3], wood[4], wood[2], wood[1]] if is_left else [wood[3], wood[2], wood[1], wood[1]]
            for dx, sc in enumerate(shades):
                put(img, cuff_x0 + 1 + dx, y, sc)

    # Suspended U-shaped leather cradle between x=8 and x=23
    for x in range(8, 24):
        t = (x - 15.5) / 7.5
        sag = max(0.0, 1.0 - t * t)
        y_rear = int(round(7.0 + 3.8 * sag))
        y_lip = int(round(10.0 + 4.4 * sag))
        y_bot = y_lip + 2

        # Rear rim outline of empty sling
        put(img, x, y_rear, wood[0])

        # Visible concave inner/top cradle surface (3/4 perspective hollow)
        for y in range(y_rear + 1, y_lip):
            if t < -0.35:
                # Left inner slope tilts away from top-left light
                c = wood[1] if y == y_rear + 1 else wood[2]
            elif t < 0.15:
                # Center dip of the leather trough
                c = wood[2] if y == y_rear + 1 else wood[3]
            elif t < 0.60:
                # Right inner slope faces directly toward top-left light
                c = wood[4] if y > y_rear + 1 else wood[3]
            else:
                c = wood[5] if y > y_rear + 1 else wood[4]
            put(img, x, y, c)

        # Forward-facing front lip of the empty dip (catches top light)
        if t < -0.55:
            lip_c = wood[4]
        elif t < 0.35:
            lip_c = wood[5]
        elif t < 0.75:
            lip_c = wood[4]
        else:
            lip_c = wood[3]
        put(img, x, y_lip, lip_c)

        # Thick front leather belly underneath the front lip
        if t < -0.3:
            front_c = wood[3]
        elif t < 0.35:
            front_c = wood[2]
        else:
            front_c = wood[1]
        for y in range(y_lip + 1, y_bot):
            put(img, x, y, front_c)

        # Bottom outline of suspended leather sling
        put(img, x, y_bot, wood[0])

    # Iron rivets fastening the leather cuffs to the prongs
    put(img, 6, 9, steel[5])
    put(img, 7, 9, steel[2])
    put(img, 24, 9, steel[5])
    put(img, 25, 9, steel[1])

    return img


def build_iron_barrel_chair():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    kuro = PAL["kuro"]
    cedar = PAL["cedar"]
    pave = PAL["pavement"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow beneath barrel base
    draw_ellipse_shadow(img, 15.5, 28.4, 9.8, 2.3, pave[0], ink[0])

    # 2. Three broad strips of the rear rim flaring outward to form a scalloped back
    # Center broad flaring strip (x = 11..20, y = 2..13)
    center_top = {11: 4, 12: 3, 13: 2, 14: 2, 15: 2, 16: 2, 17: 2, 18: 2, 19: 3, 20: 4}
    for x in range(11, 21):
        yt = center_top[x]
        yb = 13
        for y in range(yt, yb + 1):
            if x == 11 and y >= 10:
                continue
            if x == 20 and y >= 10:
                continue
            is_left_edge = (x == 11 and y < 10) or (x == 12 and y >= 10)
            is_right_edge = (x == 20 and y < 10) or (x == 19 and y >= 10)
            if y == yt or is_left_edge or is_right_edge:
                put(img, x, y, kuro[0])
            elif y == yt + 1:
                # 3/4 flared top rim plane catching top-left light
                c = kuro[6] if x <= 16 else kuro[5]
                put(img, x, y, c)
            elif y == yt + 2:
                c = kuro[4] if x <= 15 else kuro[3]
                put(img, x, y, c)
            else:
                # Concave inner iron face
                if y >= 11:
                    c = kuro[1]
                elif x <= 14:
                    c = kuro[2]
                elif x <= 17:
                    c = kuro[3]
                else:
                    c = kuro[4]
                put(img, x, y, c)
    put(img, 13, 6, kuro[5])
    put(img, 18, 6, kuro[5])

    # Left broad flaring strip (x = 3..10, y = 4..14, open V-notch at x=10, y=4..8)
    left_top = {3: 6, 4: 5, 5: 4, 6: 4, 7: 4, 8: 4, 9: 5}
    for y in range(4, 15):
        if y <= 8:
            x_min, x_max = (3 if y >= 6 else (4 if y == 5 else 5)), (9 if y >= 5 else 8)
        elif y <= 11:
            x_min, x_max = 4, 10
        else:
            x_min, x_max = 5, 10
        for x in range(x_min, x_max + 1):
            yt = left_top.get(x, 6)
            if y < yt:
                continue
            if y == yt or x == x_min or (x == x_max and y <= 11):
                put(img, x, y, kuro[0])
            elif y == yt + 1:
                c = kuro[6] if x <= 6 else kuro[5]
                put(img, x, y, c)
            elif x == x_min + 1:
                # Outer left rolled rim highlight
                put(img, x, y, kuro[4])
            else:
                # Inner face tilted away from top-left light
                put(img, x, y, kuro[2] if y <= 9 else kuro[1])
    put(img, 7, 7, kuro[4])

    # Right broad flaring strip (x = 21..28, y = 4..14, open V-notch at x=21, y=4..8)
    right_top = {22: 5, 23: 4, 24: 4, 25: 4, 26: 4, 27: 5, 28: 6}
    for y in range(4, 15):
        if y <= 8:
            x_min, x_max = (22 if y >= 5 else 23), (28 if y >= 6 else (27 if y == 5 else 26))
        elif y <= 11:
            x_min, x_max = 21, 27
        else:
            x_min, x_max = 21, 26
        for x in range(x_min, x_max + 1):
            yt = right_top.get(x, 6)
            if y < yt:
                continue
            if y == yt or x == x_max or (x == x_min and y <= 11):
                put(img, x, y, kuro[0])
            elif y == yt + 1:
                c = kuro[5] if x <= 25 else kuro[4]
                put(img, x, y, c)
            elif x == x_max - 1:
                put(img, x, y, kuro[1])
            else:
                # Concave inner face turned toward top-left light
                put(img, x, y, kuro[4] if (y <= 10 and x <= 25) else kuro[3])
    put(img, 24, 7, kuro[5])

    # 3. Round tan seat nested inside the barrel cutaway (x = 7..24, y = 11..20)
    for y in range(11, 21):
        for x in range(7, 25):
            nx = (x - 15.5) / 8.2
            if abs(nx) > 1.0:
                continue
            y_rear_arc = 15.0 - 3.6 * math.sqrt(max(0.0, 1.0 - nx * nx))
            y_front_top = 15.0 + 3.5 * math.sqrt(max(0.0, 1.0 - nx * nx))
            y_front_bot = y_front_top + 1.8

            if y < int(round(y_rear_arc)):
                continue
            if y > int(round(y_front_bot)):
                continue

            if y == int(round(y_rear_arc)) or abs(nx) > 0.90:
                put(img, x, y, cedar[0])
            elif y <= int(round(y_front_top)):
                # Plush 3/4 round tan top plane
                ny = (y - 15.0) / 3.6
                lit = -(nx * 0.65 + ny * 0.55)
                if lit > 0.30:
                    c = cedar[6]
                elif lit > -0.05:
                    c = cedar[5]
                elif lit > -0.42:
                    c = cedar[4]
                else:
                    c = cedar[3]
                # Rear ambient crease right against the dark iron backrest
                if y == int(round(y_rear_arc)) + 1:
                    c = cedar[3] if x < 16 else cedar[2]
                put(img, x, y, c)
            else:
                # Thick cushioned front edge visible through the low cutaway
                if nx < -0.30:
                    c = cedar[4] if y == int(round(y_front_top)) + 1 else cedar[3]
                elif nx < 0.30:
                    c = cedar[3] if y == int(round(y_front_top)) + 1 else cedar[2]
                else:
                    c = cedar[2] if y == int(round(y_front_top)) + 1 else cedar[1]
                put(img, x, y, c)

    # Central button-tuft detail on round tan cushion
    put(img, 15, 15, cedar[2])
    put(img, 16, 15, cedar[3])
    put(img, 16, 16, cedar[6])
    put(img, 14, 14, cedar[4])
    put(img, 17, 14, cedar[3])

    # 4. Black iron barrel body cut low at the front (x = 5..26, y = 13..29)
    cut_profile = {
        6: 13, 7: 14, 8: 16, 9: 18, 10: 19,
        11: 20, 12: 20, 13: 20, 14: 20, 15: 20,
        16: 20, 17: 20, 18: 20, 19: 20, 20: 20,
        21: 19, 22: 18, 23: 16, 24: 14, 25: 13,
    }
    for x in range(6, 26):
        nx = (x - 15.5) / 9.8
        arc = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_cut = cut_profile[x]
        y_bot = int(round(26.2 + 2.8 * arc))
        y_hoop = int(round(22.2 + 2.2 * arc))

        # Base cylindrical shade across x
        if x == 6 or x == 25:
            base_idx = 0
        elif x == 7:
            base_idx = 2
        elif x in (8, 9):
            base_idx = 3
        elif x in (10, 11, 12):
            base_idx = 4
        elif x in (13, 14, 15, 16):
            base_idx = 3
        elif x in (17, 18, 19, 20):
            base_idx = 2
        else:
            base_idx = 1

        for y in range(y_cut, y_bot + 1):
            if x == 6 or x == 25 or y == y_bot:
                put(img, x, y, kuro[0])
            elif y == y_cut:
                # Crisp dark edge where cutaway meets cushion
                put(img, x, y, kuro[0] if x in (7, 8, 23, 24) else cedar[0])
            elif y == y_cut + 1:
                # Rolled top thickness of the low-cut front iron rim
                rim_idx = min(6, base_idx + 2) if x <= 18 else min(5, base_idx + 2)
                put(img, x, y, kuro[rim_idx])
            elif y == y_hoop - 1:
                # Upper lit ridge of middle rolled barrel hoop
                put(img, x, y, kuro[min(6, base_idx + 2)])
            elif y == y_hoop:
                # Underside shadow crease of rolled barrel hoop
                put(img, x, y, kuro[max(0, base_idx - 2)])
            elif y == y_bot - 1:
                # Bottom barrel chime rim highlight
                put(img, x, y, kuro[min(5, base_idx + 1)])
            else:
                put(img, x, y, kuro[base_idx])

    # Protruding barrel hoop bumps on left & right silhouette (x=5 and x=26)
    for y_bump, c_l, c_r in [
        (21, kuro[0], kuro[0]),
        (22, kuro[4], kuro[2]),
        (23, kuro[0], kuro[0]),
        (25, kuro[0], kuro[0]),
        (26, kuro[3], kuro[1]),
        (27, kuro[0], kuro[0]),
    ]:
        put(img, 5, y_bump, c_l)
        put(img, 26, y_bump, c_r)
    for y_out in (22, 26):
        put(img, 4, y_out, kuro[0])
        put(img, 27, y_out, kuro[0])

    # Subtle vertical barrel seam & rivets on front drum
    put(img, 18, 22, kuro[4])
    put(img, 18, 27, kuro[3])

    return img


def build_giants_corkscrew():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    aka = PAL["aka"]
    steel = PAL["steel"]
    pave = PAL["pavement"]
    ink = PAL["ink"]

    # 1. Ground contact shadows under the resting rear crosshandle and two foreground helix coils
    for i in range(18):
        t = i / 17.0
        sx = 3.8 + t * (18.4 - 3.8) + 0.5
        sy = 12.0 + t * (4.2 - 12.0) + 2.3
        draw_ellipse_shadow(img, sx, sy, 2.2, 1.2, pave[1], pave[0])

    draw_ellipse_shadow(img, 12.0, 20.5, 2.6, 1.3, pave[1], pave[0])
    draw_ellipse_shadow(img, 17.5, 22.8, 3.6, 1.5, pave[1], ink[0])
    draw_ellipse_shadow(img, 18.2, 26.2, 2.6, 1.3, pave[1], pave[0])
    draw_ellipse_shadow(img, 23.6, 28.6, 3.8, 1.5, pave[1], ink[0])

    # 2. Thick red oak crosshandle at the rear: axis from A=(3.8, 12.0) to B=(18.4, 4.2)
    ax, ay = 3.8, 12.0
    bx, by = 18.4, 4.2
    dx_ab, dy_ab = bx - ax, by - ay
    length = math.hypot(dx_ab, dy_ab)
    ux, uy = dx_ab / length, dy_ab / length
    # Perpendicular down-front vector
    vx, vy = -uy, ux

    for y in range(0, 18):
        for x in range(0, 24):
            rx = x - ax
            ry = y - ay
            s = rx * ux + ry * uy
            t = rx * vx + ry * vy

            # Slight lathe barrel swell toward center of crosshandle
            s_clamped = max(0.0, min(length, s))
            swell = 0.28 * math.sin(math.pi * s_clamped / length)
            r_in = 1.95 + swell
            r_out = r_in + 1.0

            # Left-front 3/4 elliptical end-grain cap centered near s=0.3
            end_l_d = ((s - 0.35) / 1.25) ** 2 + (t / max(r_in, 0.5)) ** 2
            end_l_out = ((s - 0.35) / 2.15) ** 2 + (t / max(r_out, 0.5)) ** 2

            # Right-rear rounded end cap near s=length-0.3
            end_r_d = ((s - (length - 0.35)) / 1.15) ** 2 + (t / max(r_in, 0.5)) ** 2
            end_r_out = ((s - (length - 0.35)) / 2.05) ** 2 + (t / max(r_out, 0.5)) ** 2

            in_body = (0.35 <= s <= length - 0.35) and (abs(t) <= r_in)
            in_outline = (
                ((0.35 <= s <= length - 0.35) and (abs(t) <= r_out))
                or (s < 1.2 and end_l_out <= 1.0)
                or (s > length - 1.2 and end_r_out <= 1.0)
            )

            if s < 1.35 and end_l_d <= 1.0:
                # Visible 3/4 circular oak end-grain face
                if end_l_d < 0.14:
                    c = aka[2]
                elif t < -0.4:
                    c = aka[5]
                elif t < 0.5:
                    c = aka[4]
                else:
                    c = aka[3]
                put(img, x, y, c)
            elif in_body or (s > length - 1.35 and end_r_d <= 1.0):
                nt = t / r_in
                # Turned decorative ring grooves near both handle ends
                is_groove = (2.1 < s < 2.95) or (length - 2.95 < s < length - 2.1)
                grain = ((int(round(s * 0.9 + t * 1.4))) % 5 == 0)
                if nt < -0.74:
                    idx = 4
                elif nt < -0.22:
                    idx = 6 if not grain else 5
                elif nt < 0.22:
                    idx = 5 if not grain else 4
                elif nt < 0.62:
                    idx = 3
                else:
                    idx = 1 if nt > 0.82 else 2

                if is_groove:
                    idx = max(1, idx - 1)
                put(img, x, y, aka[idx])
            elif in_outline:
                put(img, x, y, aka[0])

    # 3. Heavy forged iron eye/collar around center of the red oak crosshandle
    s_mid = length * 0.5
    collar_interior = set()
    # Rear finial button poking slightly behind the oak handle
    put(img, 9, 5, steel[0])
    put(img, 10, 4, steel[0])
    put(img, 10, 5, steel[5])
    put(img, 9, 6, steel[4])

    for y in range(3, 14):
        for x in range(7, 16):
            rx = x - ax
            ry = y - ay
            s = rx * ux + ry * uy
            t = rx * vx + ry * vy
            r_c_in = 2.40
            r_c_out = 3.35
            ds = abs(s - s_mid)
            if ds <= 1.35 and abs(t) <= r_c_in:
                nt = t / r_c_in
                if nt < -0.30:
                    c = steel[6] if nt > -0.70 else steel[5]
                elif nt < 0.20:
                    c = steel[4]
                elif nt < 0.65:
                    c = steel[2]
                else:
                    c = steel[1]
                put(img, x, y, c)
                collar_interior.add((x, y))
            elif ds <= 2.25 and abs(t) <= r_c_out:
                if (ds > 1.35 and abs(t) <= r_c_in + 0.6) or (abs(t) > r_c_in and ds <= 2.1):
                    put(img, x, y, steel[0])

    # 4. Two open turns of polished iron filling the foreground (true 3D depth-sorted tube)
    # Orthonormal 3/4 camera: screen_x = X, screen_y = Y*sin(a) - Z*cos(a), depth = Y*cos(a) + Z*sin(a)
    cam_a = math.radians(44.0)
    sa, ca = math.sin(cam_a), math.cos(cam_a)

    # Helix parameters in 3D ground coordinates
    # Axis along ground vector G = (0.61, 0.792), perpendicular ground vector P = (0.792, -0.61)
    gx, gy = 0.61, 0.792
    px_dir, py_dir = 0.792, -0.61

    def helix_3d(u):
        theta = 2.0 * math.pi * u
        # Gentle inward taper at the forged tip
        if u > 1.78:
            tf = (u - 1.78) / 0.28
            rh = 5.65 * (1.0 - 0.22 * tf)
        else:
            rh = 5.65
        if u > 1.70:
            rf = (u - 1.70) / 0.36
            rin = max(0.32, 1.22 * (1.0 - 0.74 * rf))
        else:
            rin = 1.22

        pitch = 9.45
        cx3 = 12.45 + (pitch * u) * gx
        cy3 = 25.0 + (pitch * u) * gy
        cz3 = 5.8 + rh * math.sin(theta)

        x3 = cx3 + rh * math.cos(theta) * px_dir
        y3 = cy3 + rh * math.cos(theta) * py_dir
        z3 = cz3
        sx = x3
        sy = y3 * sa - z3 * ca
        dep = y3 * ca + z3 * sa
        return sx, sy, dep, rin

    samples = []
    # Smooth curved forged neck from collar center into u=0.0 of Turn 1
    hx0, hy0, hdep0, hrin0 = helix_3d(0.0)
    hx1, hy1, _, _ = helix_3d(0.03)
    tx0, ty0 = (hx1 - hx0) / 0.03, (hy1 - hy0) / 0.03

    start_x, start_y = 11.4, 8.4
    start_tx, start_ty = 9.0, 9.0
    n_neck = 28
    for k in range(n_neck):
        s = k / float(n_neck)
        h00 = 2 * s ** 3 - 3 * s ** 2 + 1
        h10 = s ** 3 - 2 * s ** 2 + s
        h01 = -2 * s ** 3 + 3 * s ** 2
        h11 = s ** 3 - s ** 2
        sx = h00 * start_x + h10 * start_tx + h01 * hx0 + h11 * (tx0 * 0.45)
        sy = h00 * start_y + h10 * start_ty + h01 * hy0 + h11 * (ty0 * 0.45)
        dep = (hdep0 - 4.0) + 4.0 * s
        rin = 1.32 - 0.10 * s
        samples.append((sx, sy, dep, rin, -0.25 + 0.25 * s))

    n_coil = 250
    u_max = 2.06
    for k in range(n_coil + 1):
        u = (k / float(n_coil)) * u_max
        sx, sy, dep, rin = helix_3d(u)
        samples.append((sx, sy, dep, rin, u))

    lx, ly, lz = -0.55, -0.60, 0.58
    lm = math.sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / lm, ly / lm, lz / lm

    # Evaluate continuous frontmost crossing strand at each pixel
    for y in range(32):
        for x in range(32):
            hits = []
            for i in range(len(samples) - 1):
                ax_s, ay_s, adep, arin, au = samples[i]
                bx_s, by_s, bdep, brin, bu = samples[i + 1]
                # Fast bounding box reject
                rmax = max(arin, brin) + 1.05
                if (x < min(ax_s, bx_s) - rmax or x > max(ax_s, bx_s) + rmax or
                        y < min(ay_s, by_s) - rmax or y > max(ay_s, by_s) + rmax):
                    continue
                cx_p, cy_p, t = seg_closest_point(x, y, ax_s, ay_s, bx_s, by_s)
                d = math.hypot(x - cx_p, y - cy_p)
                rin = arin + (brin - arin) * t
                rout = rin + 1.0
                if d <= rout:
                    dep = adep + (bdep - adep) * t
                    u_val = au + (bu - au) * t
                    hits.append((i, d, cx_p, cy_p, rin, dep, u_val))

            if not hits:
                continue

            # Group hits into distinct crossing strands (index gap > 18 => separate turn)
            strands = []
            cur = [hits[0]]
            for h in hits[1:]:
                if h[0] - cur[-1][0] <= 18:
                    cur.append(h)
                else:
                    strands.append(cur)
                    cur = [h]
            strands.append(cur)

            # For each strand find its minimum-distance point; pick strand with largest 3D depth
            best_strand_hit = None
            best_strand_dep = -9999.0
            for st in strands:
                min_h = min(st, key=lambda item: item[1] - item[4])
                if min_h[5] > best_strand_dep:
                    best_strand_dep = min_h[5]
                    best_strand_hit = min_h

            _, d_min, cx_p, cy_p, rin, _, u_val = best_strand_hit
            if d_min <= rin:
                r_norm = max(rin, 0.45)
                nx = max(-1.0, min(1.0, (x - cx_p) / r_norm))
                ny = max(-1.0, min(1.0, (y - cy_p) / r_norm))
                nz = math.sqrt(max(0.0, 1.0 - nx * nx - ny * ny))
                ndotl = nx * lx + ny * ly + nz * lz
                # High-contrast polished iron shading
                if ndotl > 0.79:
                    c = steel[6]
                elif ndotl > 0.54:
                    c = steel[5]
                elif ndotl > 0.22:
                    c = steel[4]
                elif ndotl > -0.10:
                    c = steel[3]
                elif ndotl > -0.40:
                    c = steel[2]
                else:
                    c = steel[1]
                put(img, x, y, c)
            else:
                # Merge weld seamlessly into collar interior at the base of the shank
                if u_val < -0.05 and (x, y) in collar_interior:
                    continue
                put(img, x, y, steel[0])

    return img


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: size must be (32, 32), got {img.size}")

    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image contains no opaque pixels")


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-farriers-knee-cradle": build_farriers_knee_cradle(),
        "fa-iron-barrel-chair": build_iron_barrel_chair(),
        "fa-giants-corkscrew": build_giants_corkscrew(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()