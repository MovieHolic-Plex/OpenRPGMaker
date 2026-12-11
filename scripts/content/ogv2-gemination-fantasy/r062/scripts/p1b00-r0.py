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


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for cols in RAMPS.values()
    for c in cols
}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def is_mask_boundary(mask, x, y):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if (x + dx, y + dy) not in mask:
            return True
    return False


def dist_point_to_seg(px, py, x0, y0, x1, y1):
    vx, vy = x1 - x0, y1 - y0
    wx, wy = px - x0, py - y0
    l2 = vx * vx + vy * vy
    if l2 <= 1e-9:
        return math.hypot(px - x0, py - y0), 0.0
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    cx = x0 + t * vx
    cy = y0 + t * vy
    return math.hypot(px - cx, py - cy), t


def draw_kettle():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    brick = RAMPS["brick"]
    cream = RAMPS["cream"]
    steel = RAMPS["steel"]
    pavement = RAMPS["pavement"]
    asphalt = RAMPS["asphalt"]

    # 1. Soft opaque contact shadow under kettle and three feet
    for y in range(24, 31):
        for x in range(6, 29):
            d = ((x - 17.5) / 10.6) ** 2 + ((y - 27.6) / 2.6) ** 2
            d_f1 = ((x - 10.5) / 2.4) ** 2 + ((y - 28.2) / 1.4) ** 2
            d_f2 = ((x - 17.5) / 2.5) ** 2 + ((y - 29.2) / 1.3) ** 2
            d_f3 = ((x - 24.5) / 2.4) ** 2 + ((y - 28.2) / 1.4) ** 2
            dm = min(d, d_f1 * 0.7, d_f2 * 0.7, d_f3 * 0.7)
            if dm <= 0.30:
                put_px(img, x, y, asphalt[0])
            elif dm <= 0.65:
                put_px(img, x, y, pavement[0])
            elif dm <= 1.0:
                put_px(img, x, y, pavement[1])

    # 2. Left & right outer blunt feet (drawn under lower belly edge)
    def draw_blunt_foot(x0, y0, y_bot, is_right=False, is_front=False):
        foot_mask = set()
        for fy in range(y0, y_bot + 1):
            for fx in range(x0, x0 + 4):
                if fy == y_bot and (fx == x0 or fx == x0 + 3):
                    continue
                foot_mask.add((fx, fy))
        for fx, fy in foot_mask:
            if is_mask_boundary(foot_mask, fx, fy) and fy >= y0 + 1:
                put_px(img, fx, fy, brick[0])
            else:
                if is_right:
                    c = brick[3] if fx == x0 + 1 else brick[1]
                elif is_front:
                    c = brick[4] if fx == x0 + 1 else brick[2]
                else:
                    c = brick[5] if fx == x0 + 1 else brick[3]
                if fy >= y_bot - 1:
                    c = brick[2] if not is_right else brick[1]
                put_px(img, fx, fy, c)

    draw_blunt_foot(9, 23, 28, is_right=False)
    draw_blunt_foot(23, 23, 28, is_right=True)

    # 3. Squat red-clay kettle belly + short upturned left spout + top rim collar
    clay_mask = set()
    spout_centers = []
    for i in range(41):
        s = i / 40.0
        bx = ((1 - s) ** 2) * 8.6 + 2 * (1 - s) * s * 4.2 + (s ** 2) * 3.5
        by = ((1 - s) ** 2) * 18.2 + 2 * (1 - s) * s * 18.0 + (s ** 2) * 11.8
        br = 2.65 * (1.0 - 0.30 * s)
        spout_centers.append((bx, by, br, s))

    for y in range(7, 27):
        for x in range(1, 30):
            in_belly = False
            if 10 <= y <= 25:
                ty = (y - 18.0) / 7.8
                if ty < 0:
                    rx = 10.3 - 2.3 * (ty * ty)
                else:
                    rx = 10.3 - 3.6 * (ty ** 2.2)
                if abs(x - 17.5) <= rx:
                    in_belly = True
            elif y == 26:
                if abs(x - 17.5) <= 4.8:
                    in_belly = True

            # Top clay rim collar
            d_rim = ((x - 17.5) / 7.9) ** 2 + ((y - 11.5) / 4.1) ** 2
            if d_rim <= 1.0:
                in_belly = True

            # Short upturned spout projecting left
            in_spout = False
            for bx, by, br, _ in spout_centers:
                if (x - bx) ** 2 + (y - by) ** 2 <= br * br:
                    in_spout = True
                    break

            if in_belly or in_spout:
                clay_mask.add((x, y))

    for x, y in clay_mask:
        if is_mask_boundary(clay_mask, x, y):
            put_px(img, x, y, brick[0])
            continue

        # Check if pixel belongs mainly to upturned spout
        d_rim = ((x - 17.5) / 7.9) ** 2 + ((y - 11.5) / 4.1) ** 2
        if x <= 8 and d_rim > 1.05:
            # Spout shading (top-left lit tube)
            min_d = 99.0
            best_by = y
            for bx, by, _, _ in spout_centers:
                dd = math.hypot(x - bx, y - by)
                if dd < min_d:
                    min_d = dd
                    best_by = by
            offset = (y - best_by) + (x - 4.5) * 0.15
            if offset < -0.6:
                c = brick[5]
            elif offset < 0.35:
                c = brick[4]
            elif offset < 1.1:
                c = brick[3]
            else:
                c = brick[2]
            if x == 8 and 15 <= y <= 20:
                c = brick[2]  # subtle join crease where spout meets belly
            put_px(img, x, y, c)
        elif d_rim <= 1.0 and y <= 15:
            # Raised red-clay rim around lid
            nx = (x - 17.5) / 7.9
            ny = (y - 11.5) / 4.1
            if nx + ny < -0.3:
                c = brick[6]
            elif nx < 0.15:
                c = brick[5]
            elif nx < 0.55:
                c = brick[4]
            else:
                c = brick[2]
            put_px(img, x, y, c)
        else:
            # Squat spherical kettle belly lit from top-left
            nx = (x - 17.5) / 10.3
            ny = (y - 18.0) / 8.0
            nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))
            lx, ly, lz = -0.58, -0.58, 0.57
            dot = nx * lx + ny * ly + nz * lz

            if dot > 0.78:
                idx = 6
            elif dot > 0.56:
                idx = 5
            elif dot > 0.28:
                idx = 4
            elif dot > -0.02:
                idx = 3
            elif dot > -0.32:
                idx = 2
            else:
                idx = 1

            # Subtle reflected bounce on far right edge
            if nx > 0.78 and idx == 1 and y <= 22:
                idx = 2

            # Hand-thrown horizontal decorative shoulder groove
            if y == 18 and 9 <= x <= 25:
                idx = max(1, idx - 1)
            elif y == 19 and 10 <= x <= 18:
                idx = min(6, idx + 1)

            # Slight shadow tuck directly under front collar lip
            if y == 16 and 12 <= x <= 23 and d_rim <= 1.32:
                idx = max(1, idx - 1)

            put_px(img, x, y, brick[idx])

    # Crisp upturned spout mouth details (3/4 oval opening at tip)
    put_px(img, 2, 11, brick[0])
    put_px(img, 3, 10, brick[0])
    put_px(img, 4, 10, brick[0])
    put_px(img, 5, 11, brick[0])
    put_px(img, 3, 11, brick[1])
    put_px(img, 4, 11, brick[0])
    put_px(img, 3, 12, brick[6])
    put_px(img, 4, 12, brick[5])

    # 4. Center-front blunt foot (projects slightly forward at bottom center)
    draw_blunt_foot(16, 25, 29, is_front=True)
    put_px(img, 17, 25, brick[4])
    put_px(img, 18, 25, brick[3])

    # 5. Cream lid nestled inside red-clay rim + lid knob
    lid_mask = set()
    for y in range(8, 16):
        for x in range(11, 25):
            if ((x - 17.5) / 6.1) ** 2 + ((y - 11.5) / 3.0) ** 2 <= 1.0:
                lid_mask.add((x, y))

    for x, y in lid_mask:
        if is_mask_boundary(lid_mask, x, y):
            put_px(img, x, y, cream[0])
        else:
            nx = (x - 17.5) / 6.1
            ny = (y - 11.5) / 3.0
            val = -nx * 0.65 - ny * 0.55
            if val > 0.32:
                c = cream[6]
            elif val > 0.05:
                c = cream[5]
            elif val > -0.25:
                c = cream[4]
            else:
                c = cream[3]
            put_px(img, x, y, c)

    # Cream knob on center of lid (x=16..19, y=8..10) with small drop shadow
    put_px(img, 18, 11, cream[2])
    put_px(img, 19, 11, cream[2])
    put_px(img, 17, 8, cream[0])
    put_px(img, 18, 8, cream[0])
    put_px(img, 16, 9, cream[0])
    put_px(img, 17, 9, cream[6])
    put_px(img, 18, 9, cream[4])
    put_px(img, 19, 9, cream[0])
    put_px(img, 17, 10, cream[3])
    put_px(img, 18, 10, cream[2])

    # 6. Broad iron loop handle arching over the cream lid (with clear air gap above knob)
    # Mounting lugs on left & right rim shoulders
    for lx in range(9, 12):
        for ly in range(10, 13):
            put_px(img, lx, ly, steel[0])
    put_px(img, 10, 11, steel[5])

    for rx in range(24, 27):
        for ry in range(10, 13):
            put_px(img, rx, ry, steel[0])
    put_px(img, 25, 11, steel[3])

    loop_mask = set()
    for y in range(1, 12):
        for x in range(8, 28):
            if y > 10:
                continue
            d_out = ((x - 17.5) / 8.9) ** 2 + ((y - 10.5) / 9.4) ** 2
            d_in = ((x - 17.5) / 6.1) ** 2 + ((y - 10.5) / 6.1) ** 2
            if d_out <= 1.0 and d_in >= 1.0:
                loop_mask.add((x, y))

    for x, y in loop_mask:
        if is_mask_boundary(loop_mask, x, y):
            put_px(img, x, y, steel[0])
        else:
            if x <= 14 and y <= 6:
                c = steel[6]
            elif x <= 18:
                c = steel[5]
            elif x <= 22:
                c = steel[4]
            else:
                c = steel[3] if y <= 6 else steel[2]
            put_px(img, x, y, c)

    # Reinforce continuous metallic core inside the broad strap arch
    for deg in range(12, 169, 3):
        rad = math.radians(deg)
        cx = int(round(17.5 - 7.5 * math.cos(rad)))
        cy = int(round(10.5 - 7.75 * math.sin(rad)))
        if (cx, cy) in loop_mask:
            if cx <= 14:
                put_px(img, cx, cy, steel[6] if cy <= 5 else steel[5])
            elif cx <= 19:
                put_px(img, cx, cy, steel[5])
            elif cx <= 22:
                put_px(img, cx, cy, steel[4])
            else:
                put_px(img, cx, cy, steel[3])

    return img


def draw_thick_trestle_leg(img, x0, y0, x1, y1, half_w, ramp, tones, shadow_y=15):
    w, h = img.size
    bar_mask = set()
    for y in range(max(0, int(min(y0, y1)) - 3), min(h, int(max(y0, y1)) + 4)):
        for x in range(max(0, int(min(x0, x1)) - 3), min(w, int(max(x0, x1)) + 4)):
            d, _ = dist_point_to_seg(x, y, x0, y0, x1, y1)
            if d <= half_w:
                bar_mask.add((x, y))

    dx_seg = x1 - x0
    dy_seg = y1 - y0
    seg_len = max(1e-6, math.hypot(dx_seg, dy_seg))
    # Normal pointing toward top-left light
    nx_l, ny_l = -dy_seg / seg_len, dx_seg / seg_len
    if nx_l * (-0.7) + ny_l * (-0.7) < 0:
        nx_l, ny_l = -nx_l, -ny_l

    for x, y in bar_mask:
        if is_mask_boundary(bar_mask, x, y):
            put_px(img, x, y, ramp[0])
        else:
            if y <= shadow_y:
                put_px(img, x, y, ramp[2] if y == shadow_y else ramp[1])
            else:
                _, t = dist_point_to_seg(x, y, x0, y0, x1, y1)
                cx = x0 + t * dx_seg
                cy = y0 + t * dy_seg
                side = (x - cx) * nx_l + (y - cy) * ny_l
                if side > 0.25:
                    put_px(img, x, y, ramp[tones[0]])
                elif side > -0.35:
                    put_px(img, x, y, ramp[tones[1]])
                else:
                    put_px(img, x, y, ramp[tones[2]])

    # Guarantee unbroken interior pale wood core along leg centerline
    steps = int(seg_len * 3) + 1
    for i in range(2, steps - 1):
        t = i / float(steps)
        cx = int(round(x0 + t * dx_seg))
        cy = int(round(y0 + t * dy_seg))
        if (cx, cy) in bar_mask:
            if cy <= shadow_y:
                put_px(img, cx, cy, ramp[2])
            else:
                put_px(img, cx, cy, ramp[tones[1]])


def draw_table():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cedar = RAMPS["cedar"]
    cream = RAMPS["cream"]
    blue = RAMPS["blue"]
    steel = RAMPS["steel"]
    pavement = RAMPS["pavement"]
    asphalt = RAMPS["asphalt"]

    # 1. Ground contact shadow under both trestles and table span
    feet_pts = [(5.5, 25.5), (11.5, 28.8), (41.5, 25.5), (35.5, 28.8)]
    for y in range(23, 31):
        for x in range(3, 45):
            d_main = ((x - 23.5) / 18.5) ** 2 + ((y - 27.3) / 2.5) ** 2
            d_feet = min(
                ((x - fx) / 3.0) ** 2 + ((y - fy) / 1.5) ** 2
                for fx, fy in feet_pts
            )
            dm = min(d_main, d_feet * 0.72)
            if d_feet <= 0.36:
                put_px(img, x, y, asphalt[0])
            elif dm <= 0.62:
                put_px(img, x, y, pavement[0])
            elif dm <= 1.0:
                put_px(img, x, y, pavement[1])

    # 2. Two pale X-trestles (cream wood ramp)
    # Longitudinal stretcher bar high under table connecting the two trestles
    draw_thick_trestle_leg(img, 9.0, 14.0, 38.0, 14.0, 1.3, cream, (3, 2, 1), shadow_y=15)

    # Left pale trestle: back-going leg first, then front-coming crossing leg
    draw_thick_trestle_leg(img, 12.5, 13.0, 5.5, 25.0, 1.65, cream, (4, 3, 2), shadow_y=15)
    draw_thick_trestle_leg(img, 6.5, 12.0, 11.5, 28.5, 1.65, cream, (6, 5, 4), shadow_y=15)
    put_px(img, 9, 19, steel[4])
    put_px(img, 9, 20, steel[1])

    # Right pale trestle: back-going leg first, then front-coming crossing leg
    draw_thick_trestle_leg(img, 34.5, 13.0, 41.5, 25.0, 1.65, cream, (3, 2, 1), shadow_y=15)
    draw_thick_trestle_leg(img, 40.5, 12.0, 35.5, 28.5, 1.65, cream, (5, 4, 3), shadow_y=15)
    put_px(img, 38, 19, steel[3])
    put_px(img, 38, 20, steel[1])

    # 3. Deep blue canvas pocket sagging beneath near edge (x=14..33)
    pocket_mask = set()
    lip_y_map = {}
    bot_y_map = {}
    for x in range(14, 34):
        u = (x - 23.5) / 9.8
        sag = max(0.0, 1.0 - u * u)
        y_top = 13
        y_lip = int(round(15.2 + 3.2 * sag))
        y_bot = int(round(16.0 + 9.0 * (sag ** 0.85)))
        lip_y_map[x] = y_lip
        bot_y_map[x] = y_bot
        for y in range(y_top, y_bot + 1):
            pocket_mask.add((x, y))

    for x, y in pocket_mask:
        y_lip = lip_y_map[x]
        y_bot = bot_y_map[x]
        u = (x - 23.5) / 9.8

        if is_mask_boundary(pocket_mask, x, y) and y >= 15:
            put_px(img, x, y, blue[0])
            continue

        if y < y_lip:
            # Dark recessed interior mouth of the sagging pocket beneath tabletop rim
            put_px(img, x, y, blue[0] if y <= y_lip - 2 else blue[1])
        elif y == y_lip:
            # Stitched rolled front hem of sagging canvas pocket
            if x in (14, 33):
                put_px(img, x, y, blue[0])
            elif u < -0.1:
                put_px(img, x, y, blue[5])
            elif u < 0.45:
                put_px(img, x, y, blue[4])
            else:
                put_px(img, x, y, blue[3])
        else:
            # Exterior sagging blue canvas pouch with catenary drape folds
            depth_t = (y - y_lip) / max(1.0, float(y_bot - y_lip))
            light_val = -u * 0.55 + (1.0 - depth_t) * 0.55
            # Catenary tension fold modulation
            fold = math.sin(depth_t * math.pi * 2.0 + abs(u) * 1.6) * 0.14
            v = light_val + fold
            if v > 0.55:
                idx = 4
            elif v > 0.22:
                idx = 3
            elif v > -0.12:
                idx = 2
            else:
                idx = 1
            put_px(img, x, y, blue[idx])

    # Metal corner grommets anchoring pocket beneath near edge
    put_px(img, 15, 16, steel[4])
    put_px(img, 32, 16, steel[3])

    # 4. Oval pine tabletop (top surface + front slab thickness)
    slab_mask = set()
    top_mask = set()
    for y in range(2, 17):
        for x in range(2, 46):
            d_top = ((x - 23.5) / 20.6) ** 2 + ((y - 8.0) / 5.5) ** 2
            d_bot = ((x - 23.5) / 20.6) ** 2 + ((y - 10.0) / 5.5) ** 2
            if d_top <= 1.0:
                top_mask.add((x, y))
                slab_mask.add((x, y))
            elif d_bot <= 1.0 and y >= 8:
                slab_mask.add((x, y))

    for x, y in slab_mask:
        if is_mask_boundary(slab_mask, x, y):
            put_px(img, x, y, cedar[0])
            continue

        nx = (x - 23.5) / 20.6
        ny = (y - 8.0) / 5.5

        if (x, y) not in top_mask:
            # Vertical front slab thickness of pine tabletop
            if nx < -0.45:
                c = cedar[4]
            elif nx < 0.05:
                c = cedar[3]
            elif nx < 0.50:
                c = cedar[2]
            else:
                c = cedar[1]
            put_px(img, x, y, c)
        else:
            # Check if on lower bevel edge between top plane and front thickness
            if (x, y + 1) not in top_mask and (x, y + 1) in slab_mask:
                if nx < 0.05:
                    put_px(img, x, y, cedar[6])
                elif nx < 0.55:
                    put_px(img, x, y, cedar[5])
                else:
                    put_px(img, x, y, cedar[4])
                continue

            # Top plane warm pine wood shading + plank seams & wood grain
            val = -nx * 0.48 - ny * 0.42
            if val > 0.22:
                idx = 6
            elif val > -0.18:
                idx = 5
            else:
                idx = 4

            # Horizontal pine plank seams at y=5, 8, 11
            if y in (5, 8, 11) and (x + y * 3) % 7 != 0:
                idx = max(2, idx - 2)
            elif y in (6, 9) and nx < 0.2 and (x + y) % 5 != 0:
                idx = min(6, idx + 1)
            # Subtle pine grain streaks
            elif (y == 4 and 13 <= x <= 19) or (y == 7 and 25 <= x <= 32) or (y == 10 and 16 <= x <= 24):
                idx = max(3, idx - 1)

            put_px(img, x, y, cedar[idx])

    # Two subtle pine wood knots on tabletop
    put_px(img, 15, 7, cedar[3])
    put_px(img, 16, 7, cedar[4])
    put_px(img, 31, 9, cedar[3])
    put_px(img, 30, 9, cedar[4])

    return img


def draw_stool():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cream = RAMPS["cream"]
    floorwood = RAMPS["floorwood"]
    wood = RAMPS["wood"]
    steel = RAMPS["steel"]
    pavement = RAMPS["pavement"]
    asphalt = RAMPS["asphalt"]

    # 1. Soft opaque contact shadow under barrel base
    for y in range(25, 31):
        for x in range(4, 28):
            d = ((x - 15.5) / 10.6) ** 2 + ((y - 27.9) / 2.3) ** 2
            if d <= 0.32:
                put_px(img, x, y, asphalt[0])
            elif d <= 0.66:
                put_px(img, x, y, pavement[0])
            elif d <= 1.0:
                put_px(img, x, y, pavement[1])

    # 2. Squat birch pack barrel (y=12..28, narrower than overhanging seat)
    barrel_mask = set()
    for y in range(12, 29):
        for x in range(4, 28):
            if y <= 25:
                ty = (y - 19.0) / 7.5
                rx = 10.5 - 1.25 * (ty * ty)
                if abs(x - 15.5) <= rx:
                    barrel_mask.add((x, y))
            else:
                d_bot = ((x - 15.5) / 9.65) ** 2 + ((y - 25.0) / 3.25) ** 2
                if d_bot <= 1.0:
                    barrel_mask.add((x, y))

    for x, y in barrel_mask:
        if is_mask_boundary(barrel_mask, x, y):
            put_px(img, x, y, cream[0])
            continue

        ty = (min(y, 25) - 19.0) / 7.5
        rx = 10.5 - 1.25 * (ty * ty)
        nx = (x - 15.5) / rx

        # Cylindrical pale birch shading (top-left light)
        if nx < -0.76:
            idx = 4
        elif nx < -0.25:
            idx = 6 if y < 21 else 5
        elif nx < 0.20:
            idx = 5 if y < 18 else 4
        elif nx < 0.56:
            idx = 3
        elif nx < 0.84:
            idx = 2
        else:
            idx = 1

        # Lower curved iron barrel hoop band around y=24..26
        y_hoop = 23.6 + 2.4 * math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx)))
        if abs(y - y_hoop) <= 0.85:
            if nx < -0.35:
                h_col = steel[5]
            elif nx < 0.15:
                h_col = steel[4]
            elif nx < 0.55:
                h_col = steel[3]
            else:
                h_col = steel[2]
            put_px(img, x, y, h_col)
            continue

        # Cast shadow directly under overhanging stuffed leather seat
        y_seat_edge = 8.2 + 5.1 * math.sqrt(max(0.0, 1.0 - min(1.0, ((x - 15.5) / 12.6) ** 2)))
        shadow_reach = 2.1 if nx < 0.2 else 2.7
        if y <= y_seat_edge + 1.1:
            idx = max(1, idx - 3)
        elif y <= y_seat_edge + shadow_reach:
            idx = max(1, idx - 2)

        put_px(img, x, y, cream[idx])

    # Authentic birch-bark horizontal dark lenticels on center & outer birch panels
    lenticels = [
        (14, 17, 3), (15, 20, 2), (13, 23, 3),
        (6, 18, 2), (7, 21, 2),
        (24, 17, 2), (24, 21, 2),
    ]
    for lx, ly, lw in lenticels:
        for dx in range(lw):
            if (lx + dx, ly) in barrel_mask and not is_mask_boundary(barrel_mask, lx + dx, ly):
                put_px(img, lx + dx, ly, cream[2] if lx < 20 else cream[1])
        if lx < 18 and (lx, ly + 1) in barrel_mask and not is_mask_boundary(barrel_mask, lx, ly + 1):
            put_px(img, lx, ly + 1, cream[6] if lx < 13 else cream[5])

    # 3. Two broad shoulder straps looping down the barrel front (wood ramp + steel hardware)
    # Cast shadows on birch behind the forward-bowing middle of each strap loop
    for sy in range(16, 24):
        put_px(img, 12, sy, cream[2] if sy < 20 else cream[1])
        put_px(img, 24, sy, cream[1])
    put_px(img, 11, 25, cream[1])
    put_px(img, 20, 25, cream[1])

    def draw_broad_strap(x_anchor, bow_dir, max_light):
        for sy in range(13, 26):
            if 16 <= sy <= 22:
                sx = x_anchor + bow_dir
            else:
                sx = x_anchor

            # 4px broad strap: outer leather borders + 2px rich shaded interior
            put_px(img, sx, sy, wood[0])
            put_px(img, sx + 3, sy, wood[0])

            # Smooth 8-connected shoulder transitions where loop bows out/in
            if sy == 16 or sy == 22:
                put_px(img, x_anchor if bow_dir > 0 else x_anchor + 3, sy, wood[0])

            if sy == 13:
                c1, c2 = wood[1], wood[1]
            elif sy == 14:
                c1 = steel[4] if max_light >= 6 else steel[3]
                c2 = steel[2]
            elif sy == 15:
                c1, c2 = wood[3], wood[2]
            elif sy == 16:
                c1, c2 = wood[max_light - 2], wood[max_light - 3]
            elif sy == 17:
                c1, c2 = wood[max_light - 1], wood[max_light - 2]
            elif 18 <= sy <= 20:
                c1, c2 = wood[max_light], wood[max_light - 1]
            elif sy == 21:
                c1, c2 = wood[max_light - 1], wood[max_light - 2]
            elif sy == 22:
                c1, c2 = wood[max_light - 2], wood[max_light - 3]
            elif sy == 23:
                # Metal keeper/buckle near bottom of loop
                c1 = steel[5] if max_light >= 6 else steel[4]
                c2 = steel[3] if max_light >= 6 else steel[2]
            elif sy == 24:
                # Dark curling underside of leather strap loop returning inward
                c1, c2 = wood[2], wood[1]
            else:
                c1, c2 = wood[0], wood[0]

            put_px(img, sx + 1, sy, c1)
            put_px(img, sx + 2, sy, c2)

    # Left broad strap (anchors x=9..12, bows forward-left to x=8..11)
    draw_broad_strap(x_anchor=9, bow_dir=-1, max_light=6)
    # Right broad strap (anchors x=19..22, bows forward-right to x=20..23)
    draw_broad_strap(x_anchor=19, bow_dir=1, max_light=5)

    # 4. Round stuffed leather seat overhanging the birch barrel (x=3..28, y=2..13)
    seat_mask = set()
    for y in range(2, 15):
        for x in range(2, 30):
            d_dome = ((x - 15.5) / 12.3) ** 2 + ((y - 7.0) / 5.0) ** 2
            d_bolster = ((x - 15.5) / 12.6) ** 2 + ((y - 8.2) / 5.1) ** 2
            if d_dome <= 1.0 or (d_bolster <= 1.0 and y >= 6):
                seat_mask.add((x, y))

    for x, y in seat_mask:
        if is_mask_boundary(seat_mask, x, y):
            put_px(img, x, y, floorwood[0])
            continue

        nx = (x - 15.5) / 12.5
        ny = (y - 7.2) / 5.2
        y_seam = int(round(9.3 + 2.0 * math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx)))))

        if y < y_seam:
            # Plush domed top surface of stuffed leather cushion
            dl = math.hypot(nx + 0.38, ny + 0.36)
            if dl < 0.42:
                idx = 5
            elif dl < 0.82:
                idx = 4
            elif dl < 1.22:
                idx = 3
            else:
                idx = 2
            # Extra pillow puff right above stitched piping seam on lit side
            if y == y_seam - 1 and -0.65 < nx < 0.15:
                idx = min(5, idx + 1)
            put_px(img, x, y, floorwood[idx])
        elif y == y_seam and abs(nx) < 0.86:
            # Stitched leather welting/piping seam around cushion rim
            if (x % 2) == 0:
                put_px(img, x, y, floorwood[2] if nx < 0.25 else floorwood[1])
            else:
                put_px(img, x, y, floorwood[3] if nx < 0.1 else floorwood[2])
        else:
            # Rolled overhanging lower leather bolster
            if nx < -0.25:
                c = floorwood[3]
            elif nx < 0.32:
                c = floorwood[2]
            else:
                c = floorwood[1]
            put_px(img, x, y, c)

    # Central tufted leather button dimple and soft pull creases on cushion top
    put_px(img, 15, 6, floorwood[1])
    put_px(img, 16, 6, floorwood[2])
    put_px(img, 14, 5, floorwood[3])
    put_px(img, 17, 5, floorwood[2])
    put_px(img, 14, 7, floorwood[3])
    put_px(img, 17, 7, floorwood[2])
    put_px(img, 15, 5, floorwood[5])
    put_px(img, 14, 6, floorwood[5])
    put_px(img, 15, 7, floorwood[4])
    put_px(img, 16, 7, floorwood[4])

    return img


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
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-clay-camp-kettle", (32, 32), draw_kettle),
        ("fa-sling-camp-table", (48, 32), draw_table),
        ("fa-barrel-pack-stool", (32, 32), draw_stool),
    ]

    for sprite_id, size, builder in sprites:
        img = builder()
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()