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
VALID_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


def put(px, x, y, color):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = color


def hline(px, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        put(px, x, y, color)


def vline(px, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        put(px, x, y, color)


def rect(px, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(px, x, y, color)


def draw_guardroom_helmet_cubby():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    w = PAL["wood"]
    s = PAL["steel"]
    ink = PAL["ink"]

    # Soft opaque ground contact shadow under legs and cubby
    hline(px, 3, 28, 29, ink[1])
    hline(px, 4, 27, 29, ink[0])
    hline(px, 5, 26, 30, ink[1])
    hline(px, 7, 24, 30, ink[0])

    # --- 1. Notched Oak Backrest (y=2..11, x=5..26) ---
    # Top contour per x with central watch-notch dipping at x=13..18
    top_y = {}
    for x in range(5, 27):
        if x <= 8 or x >= 23:
            top_y[x] = 2
        elif x <= 12 or x >= 19:
            top_y[x] = 3
        elif x in (13, 18):
            top_y[x] = 4
        else:
            top_y[x] = 5

    for x in range(5, 27):
        ty = top_y[x]
        put(px, x, ty, w[0])
        if x in (5, 26):
            vline(px, x, ty, 11, w[0])
            continue

        # 3/4 top plane thickness of backrest (2px deep)
        if x < 14:
            top_c = w[6] if x in (6, 7, 10, 11) else w[5]
            bev_c = w[5] if x < 12 else w[4]
        elif x <= 17:
            top_c = w[5] if x <= 15 else w[4]
            bev_c = w[4] if x <= 15 else w[3]
        elif x == 18:
            # Inner right slope of notch catches top-left light
            top_c = w[6]
            bev_c = w[5]
        else:
            top_c = w[5] if x in (19, 20, 24) else w[4]
            bev_c = w[4] if x < 24 else w[3]

        put(px, x, ty + 1, top_c)
        put(px, x, ty + 2, bev_c)

        # Front face of backrest down to y=11
        for y in range(ty + 3, 12):
            if x in (6, 7):
                c = w[5] if (x == 6 and y < 10) else w[4]
            elif x == 8:
                c = w[2]  # Left post inner seam
            elif x == 23:
                c = w[2]  # Right post inner seam
            elif x in (24, 25):
                c = w[4] if (x == 24 and y < 9) else w[3]
            else:
                # Recessed planked center panel
                if x in (12, 19):
                    c = w[2]
                elif y == 11:
                    c = w[1]
                elif x < 15 and y < 9:
                    c = w[4]
                elif x < 19 and y < 10:
                    c = w[3]
                else:
                    c = w[2]
            put(px, x, y, c)

    # Crisp outline along stepped notch sides
    put(px, 8, 3, w[2])
    put(px, 23, 3, w[2])
    put(px, 12, 4, w[0])
    put(px, 13, 5, w[0])
    put(px, 18, 5, w[0])
    put(px, 19, 4, w[0])
    hline(px, 6, 25, 11, w[1])

    # --- 2. Broad Square Oak Seat in 3/4 Perspective (y=11..20) ---
    # Slight perspective widening from rear (x=5..26) to front (x=3..28)
    seat_bounds = {
        11: (5, 26),
        12: (5, 26),
        13: (4, 27),
        14: (4, 27),
        15: (4, 27),
        16: (3, 28),
        17: (3, 28),
        18: (3, 28),
        19: (3, 28),
        20: (3, 28),
    }
    for y in range(12, 19):
        lx, rx = seat_bounds[y]
        put(px, lx, y, w[0])
        put(px, rx, y, w[0])
        for x in range(lx + 1, rx):
            if y == 18:
                # Bright top-front bevel edge of broad square seat
                if x < 16:
                    c = w[6]
                elif x < 23:
                    c = w[5]
                else:
                    c = w[4]
            else:
                # Planked top surface with top-left lighting
                if x in (9, 15, 21):
                    c = w[3] if (x < 16 and y > 13) else w[2]
                else:
                    light_val = (18 - x) * 0.45 + (17 - y) * 0.35
                    if y == 12 and 6 <= x <= 25:
                        c = w[2] if x > 17 else w[3]
                    elif light_val > 4.2:
                        c = w[6]
                    elif light_val > 1.2:
                        c = w[5]
                    elif light_val > -2.5:
                        c = w[4]
                    else:
                        c = w[3]
            put(px, x, y, c)

    # Subtle oak wood grain & corner pegs on seat top
    put(px, 6, 16, w[3])
    put(px, 25, 16, w[2])
    hline(px, 6, 8, 14, w[6])
    hline(px, 11, 13, 15, w[6])
    hline(px, 17, 19, 16, w[5])

    # Seat front apron thickness (y=19..20)
    put(px, 3, 19, w[0])
    put(px, 28, 19, w[0])
    for x in range(4, 28):
        if x < 14:
            put(px, x, 19, w[4])
        elif x < 22:
            put(px, x, 19, w[3])
        else:
            put(px, x, 19, w[2])

    put(px, 3, 20, w[0])
    put(px, 28, 20, w[0])
    hline(px, 9, 22, 20, w[0])  # Upper frame of open cubby

    # --- 3. Stout Front Legs & Open Cubby Frame (y=20..29) ---
    # Left front leg (x=3..8, y=20..29)
    for y in range(20, 29):
        put(px, 3, y, w[0])
        put(px, 8, y, w[0])
        if y == 20:
            hline(px, 4, 7, 20, w[2])
        elif y == 28:
            put(px, 4, y, w[4])
            put(px, 5, y, w[3])
            put(px, 6, y, w[2])
            put(px, 7, y, w[1])
        else:
            put(px, 4, y, w[5])
            put(px, 5, y, w[5] if y < 25 else w[4])
            put(px, 6, y, w[4] if y < 26 else w[3])
            put(px, 7, y, w[2])
    hline(px, 3, 8, 29, w[0])

    # Right front leg (x=23..28, y=20..29)
    for y in range(20, 29):
        put(px, 23, y, w[0])
        put(px, 28, y, w[0])
        if y == 20:
            hline(px, 24, 27, 20, w[1])
        elif y == 28:
            put(px, 24, y, w[3])
            put(px, 25, y, w[2])
            put(px, 26, y, w[1])
            put(px, 27, y, w[1])
        else:
            put(px, 24, y, w[4] if y < 25 else w[3])
            put(px, 25, y, w[3])
            put(px, 26, y, w[2])
            put(px, 27, y, w[1])
    hline(px, 23, 28, 29, w[0])

    # Recessed open cubby interior & base board between front legs (x=9..22, y=21..29)
    rect(px, 9, 21, 22, 27, w[1])
    vline(px, 9, 21, 27, w[0])
    vline(px, 22, 21, 27, w[0])
    hline(px, 9, 22, 28, w[2])
    put(px, 9, 28, w[1])
    put(px, 21, 28, w[1])
    put(px, 22, 28, w[1])
    hline(px, 9, 22, 29, w[0])

    # --- 4. Round Iron Helmet Filling the Open Cubby (x=9..22, y=20..28) ---
    helmet_rows = {
        20: [(12, 19, s[0])],
        21: [(10, 11, s[0]), (12, 14, s[5]), (15, 17, s[4]), (18, 19, s[3]), (20, 21, s[0])],
        22: [
            (9, 9, s[0]), (10, 10, s[3]), (11, 11, s[5]), (12, 13, s[6]),
            (14, 15, s[5]), (16, 17, s[4]), (18, 19, s[3]), (20, 20, s[2]),
            (21, 21, s[1]), (22, 22, s[0]),
        ],
        23: [
            (9, 9, s[0]), (10, 10, s[4]), (11, 12, s[5]), (13, 15, s[4]),
            (16, 17, s[3]), (18, 19, s[2]), (20, 21, s[1]), (22, 22, s[0]),
        ],
        # Riveted brow band
        24: [
            (9, 9, s[0]), (10, 10, s[4]), (11, 11, s[6]), (12, 14, s[5]),
            (15, 15, s[6]), (16, 16, s[4]), (17, 18, s[3]), (19, 19, s[5]),
            (20, 21, s[2]), (22, 22, s[0]),
        ],
        # Brow underside & nasal bridge
        25: [
            (9, 9, s[0]), (10, 11, s[3]), (12, 14, s[2]), (15, 15, s[5]),
            (16, 16, s[3]), (17, 19, s[1]), (20, 21, s[2]), (22, 22, s[0]),
        ],
        # Dark eye slits, nasal guard, and cheek plates
        26: [
            (9, 9, s[0]), (10, 10, s[4]), (11, 11, s[3]), (12, 14, s[0]),
            (15, 15, s[5]), (16, 16, s[3]), (17, 19, s[0]), (20, 20, s[2]),
            (21, 21, s[1]), (22, 22, s[0]),
        ],
        27: [
            (10, 10, s[0]), (11, 11, s[4]), (12, 12, s[3]), (13, 14, s[1]),
            (15, 15, s[4]), (16, 16, s[2]), (17, 18, s[1]), (19, 19, s[2]),
            (20, 20, s[1]), (21, 21, s[0]),
        ],
        28: [(11, 20, s[0])],
    }
    for y, spans in helmet_rows.items():
        for x0, x1, col in spans:
            hline(px, x0, x1, y, col)

    return img


def draw_rock_polygon(px, mask_fn, top_fn, ramp, light_bias=0.0):
    inside = set()
    for y in range(32):
        for x in range(32):
            if mask_fn(x, y):
                inside.add((x, y))
    for (x, y) in inside:
        is_edge = any(
            (x + dx, y + dy) not in inside
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(px, x, y, ramp[0])
        else:
            is_top = top_fn(x, y)
            if is_top:
                # 3/4 top plane of dark rock
                if (x + y) % 5 == 0 and x < 25:
                    c = ramp[5]
                elif x < 16 + light_bias:
                    c = ramp[4]
                else:
                    c = ramp[3]
            else:
                # Faceted front face of dark rock
                ridge = (x * 2 - y) % 7
                if y > 25:
                    c = ramp[1]
                elif ridge in (0, 1) and y < 24:
                    c = ramp[3]
                elif ridge in (2, 3, 4):
                    c = ramp[2]
                else:
                    c = ramp[1]
            put(px, x, y, c)


def draw_giants_travel_canteen():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    c = PAL["aka"]    # Copper canteen
    b = PAL["cha"]    # Bronze/brass squat screw cap
    r = PAL["kuro"]   # Two dark rocks
    ink = PAL["ink"]

    # Ground contact shadow
    hline(px, 2, 29, 29, ink[1])
    hline(px, 4, 27, 29, ink[0])
    hline(px, 5, 26, 30, ink[1])
    hline(px, 8, 23, 30, ink[0])

    # --- 1. Back/Upper Bracing Portions of the Two Dark Rocks ---
    # Left dark rock main mass (x=1..10, y=13..28)
    def left_rock_back(x, y):
        if y < 13 or y > 28 or x < 1 or x > 10:
            return False
        if y == 13 and not (3 <= x <= 7):
            return False
        if y == 14 and not (2 <= x <= 8):
            return False
        if y == 15 and not (2 <= x <= 9):
            return False
        if y >= 27 and (x == 1 or x == 10):
            return False
        return True

    def left_rock_top(x, y):
        return y <= 17 - (x - 4) // 3

    draw_rock_polygon(px, left_rock_back, left_rock_top, r, light_bias=0.0)
    # Extra top-plane highlight ridge on left rock
    hline(px, 3, 7, 14, r[5])
    hline(px, 3, 8, 17, r[4])
    hline(px, 2, 8, 18, r[1])

    # Right dark rock main mass (x=21..30, y=11..29)
    def right_rock_back(x, y):
        if y < 11 or y > 29 or x < 21 or x > 30:
            return False
        if y == 11 and not (24 <= x <= 28):
            return False
        if y == 12 and not (23 <= x <= 29):
            return False
        if y in (13, 14) and x < 22:
            return False
        if y == 29 and (x < 22 or x > 28):
            return False
        return True

    def right_rock_top(x, y):
        return y <= 16 + (x - 25) // 4

    draw_rock_polygon(px, right_rock_back, right_rock_top, r, light_bias=10.0)
    hline(px, 24, 27, 12, r[5])
    hline(px, 23, 28, 16, r[4])
    hline(px, 22, 29, 17, r[1])

    # --- 2. Flattened Copper Canteen Wedged at a ~16 deg Slant ---
    # Constructive 3/4 geometry: extruded slanted rounded-slab
    theta = math.radians(16.0)
    cos_t = math.cos(theta)
    sin_t = math.sin(theta)

    def in_slab(x, y, cx, cy, hu=7.4, hv=8.6):
        dx = x - cx
        dy = y - cy
        u = dx * cos_t + dy * sin_t
        v = -dx * sin_t + dy * cos_t
        val = (abs(u) / hu) ** 2.8 + (abs(v) / hv) ** 2.8
        return val <= 1.0, u, v, val

    # Extrude from back plane (15.8, 14.3) down to front face (15.4, 18.6)
    canteen_pts = {}
    front_pts = {}
    for y in range(5, 30):
        for x in range(6, 26):
            in_f, uf, vf, val_f = in_slab(x, y, 15.4, 18.6, 7.3, 8.7)
            if in_f:
                front_pts[(x, y)] = (uf, vf, val_f)
            hit = in_f
            if not hit:
                for step in range(1, 9):
                    t = step / 8.0
                    cx_i = 15.8 * (1.0 - t) + 15.4 * t
                    cy_i = 14.3 * (1.0 - t) + 18.6 * t
                    ok, _, _, _ = in_slab(x, y, cx_i, cy_i, 7.3, 8.7)
                    if ok:
                        hit = True
                        break
            if hit:
                canteen_pts[(x, y)] = True

    for (x, y) in canteen_pts:
        is_edge = any(
            (x + dx, y + dy) not in canteen_pts
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(px, x, y, c[0])
            continue

        if (x, y) not in front_pts:
            # 3/4 Top & Side Shoulder Thickness Plane (clearly visible 4-5px top band)
            dx = x - 15.6
            dy = y - 15.5
            u = dx * cos_t + dy * sin_t
            # Check if right next to the front-face bevel ridge
            near_front = (x, y + 1) in front_pts or (x - 1, y + 1) in front_pts
            if near_front:
                col = c[7] if u < 1.5 else c[6]
            else:
                if u < -2.0:
                    col = c[7]
                elif u < 2.8:
                    col = c[6]
                elif u < 5.5:
                    col = c[5]
                else:
                    col = c[3]
            put(px, x, y, col)
        else:
            # Exposed Flattened Front Face of Copper Canteen
            uf, vf, val_f = front_pts[(x, y)]
            # Top bevel rim of front face
            if (x, y - 1) not in front_pts and (x, y - 1) in canteen_pts:
                col = c[6] if uf < 2.0 else c[5]
            # Stamped perimeter seam inset on flattened canteen face
            elif 0.68 <= val_f <= 0.84:
                col = c[5] if (uf + vf < 1.0) else c[2]
            else:
                # Base convex copper shading (top-left lit)
                light = -uf * 0.55 - vf * 0.5
                if light > 3.2:
                    col = c[6]
                elif light > 0.8:
                    col = c[5]
                elif light > -2.2:
                    col = c[4]
                elif light > -4.8:
                    col = c[3]
                else:
                    col = c[2]

            # Broad concave dent across the exposed middle front face
            # Slanted slightly counter to canteen tilt so it cuts boldly across the front
            du = (uf + 0.2) / 4.7
            dv = (vf + 0.1 - uf * 0.12) / 2.35
            d2 = du * du + dv * dv
            if d2 <= 1.0:
                # Inverted lighting inside concave dent: dark upper-left wall, bright lower-right catch-light
                if dv < -0.25:
                    col = c[1] if du < 0.35 else c[2]
                elif dv < 0.30:
                    col = c[2] if du < -0.1 else c[3]
                else:
                    col = c[7] if (-0.35 <= du <= 0.55) else c[6]
            elif 1.0 < d2 <= 1.38:
                # Sharp outer rim crease around the broad dent
                if dv < -0.45 and abs(du) < 0.85:
                    col = c[6]
                elif dv > 0.55 and abs(du) < 0.85:
                    col = c[2]

            put(px, x, y, col)

    # --- 3. Squat Screw Cap Above the Left Shoulder (x=10..16, y=2..7) ---
    # Copper neck collar seated on the elevated left shoulder
    hline(px, 11, 16, 7, c[2])
    put(px, 11, 7, c[0])
    put(px, 12, 7, c[5])
    put(px, 13, 7, c[4])
    put(px, 16, 7, c[0])

    # Squat bronze/brass screw cap with 3/4 elliptical top plane and vertical grip ribs
    hline(px, 11, 15, 2, b[0])
    put(px, 10, 3, b[0])
    hline(px, 11, 13, 3, b[7])
    hline(px, 14, 15, 3, b[6])
    put(px, 16, 3, b[0])

    put(px, 10, 4, b[0])
    hline(px, 11, 12, 4, b[6])
    hline(px, 13, 15, 4, b[5])
    put(px, 16, 4, b[0])

    # Knurled vertical screw-cap grip ridges (y=5..6)
    cap_ribs = [b[0], b[6], b[3], b[5], b[2], b[4], b[0]]
    for idx, x in enumerate(range(10, 17)):
        put(px, x, 5, cap_ribs[idx])
        put(px, x, 6, b[0] if idx in (0, 6) else (b[1] if idx in (2, 4, 5) else b[3]))
    hline(px, 11, 15, 6, b[0])
    put(px, 11, 5, b[6])
    put(px, 12, 6, b[4])
    put(px, 13, 6, b[2])
    put(px, 14, 6, b[3])
    put(px, 15, 6, b[1])
    hline(px, 11, 15, 7, c[1])
    put(px, 10, 6, b[0])
    put(px, 16, 6, b[0])

    # --- 4. Foreground Rock Wedge Overlaps (pinching lower flanks, keeping front & dent clear) ---
    # Left dark rock lower-front jaw overlapping x=7..10, y=21..28
    def left_wedge(x, y):
        if y < 21 or y > 28 or x < 5 or x > 10:
            return False
        if y == 21 and x > 8:
            return False
        if y in (22, 23) and x > 9:
            return False
        if y == 28 and x == 10:
            return False
        return True

    draw_rock_polygon(px, left_wedge, lambda x, y: y <= 22 and x <= 8, r)
    put(px, 7, 22, r[4])
    put(px, 8, 23, r[3])

    # Right dark rock lower-front jaw overlapping x=20..25, y=21..29
    def right_wedge(x, y):
        if y < 21 or y > 29 or x < 20 or x > 26:
            return False
        if y == 21 and x < 22:
            return False
        if y in (22, 23) and x < 21:
            return False
        if y == 29 and (x < 21 or x > 25):
            return False
        return True

    draw_rock_polygon(px, right_wedge, lambda x, y: y <= 22 and x >= 22, r, light_bias=8.0)
    put(px, 22, 22, r[4])
    put(px, 21, 24, r[3])

    return img


def draw_mushroom_map_stool():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    yel = PAL["yellow"]  # Squat ochre mushroom cap
    crm = PAL["cream"]   # Unfolded cream map & draping corners
    stn = PAL["stone"]   # Thick ribbed mushroom stem
    tea = PAL["teal"]    # Map river detail
    mos = PAL["moss"]    # Map forest detail
    red = PAL["red"]     # Map landmark X
    ink = PAL["ink"]

    # Ground contact shadow under thick stem
    hline(px, 8, 23, 29, ink[1])
    hline(px, 10, 21, 29, ink[0])
    hline(px, 9, 22, 30, ink[1])
    hline(px, 11, 20, 30, ink[0])

    # --- 1. Thick Ribbed Stem (x=10..21, y=18..29) ---
    stem_bounds = {
        18: (10, 21),
        19: (11, 20),
        20: (11, 20),
        21: (11, 20),
        22: (11, 20),
        23: (11, 20),
        24: (10, 21),
        25: (10, 21),
        26: (10, 21),
        27: (10, 21),
        28: (11, 20),
        29: (12, 19),
    }
    for y, (lx, rx) in stem_bounds.items():
        if y == 29:
            hline(px, lx, rx, y, stn[0])
            continue
        put(px, lx, y, stn[0])
        put(px, rx, y, stn[0])
        for x in range(lx + 1, rx):
            if y == 28 and x in (11, 20):
                put(px, x, y, stn[0])
                continue
            # Deep vertical ribs with under-cap shadow at y=18..19
            if x in (13, 16, 19):
                # Rib grooves
                base_idx = 2 if x < 18 else 1
            elif x in (11, 12):
                base_idx = 5 if x == 11 else 4
            elif x in (14, 15):
                base_idx = 5 if x == 14 else 4
            elif x in (17, 18):
                base_idx = 4 if x == 17 else 3
            else:
                base_idx = 2

            if y == 18:
                idx = max(1, base_idx - 3)
            elif y == 19:
                idx = max(1, base_idx - 2)
            elif y >= 27:
                idx = max(1, base_idx - 1)
            else:
                idx = base_idx
            put(px, x, y, stn[idx])

    # --- 2. Squat Ochre Mushroom Stool Cap (x=2..29, y=3..18) ---
    cap_pts = set()
    for y in range(3, 19):
        for x in range(2, 30):
            dx = (x - 15.5) / 13.6
            if y <= 12:
                dy = (y - 11.2) / 7.8
            else:
                dy = (y - 11.2) / 6.8
            if dx * dx + dy * dy <= 1.0:
                cap_pts.add((x, y))

    for (x, y) in cap_pts:
        is_edge = any(
            (x + dx, y + dy) not in cap_pts
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(px, x, y, yel[0])
        else:
            # Top-left lit ochre dome + thick lower rim
            dist_hl = math.hypot((x - 9.0) / 1.2, (y - 7.5) / 1.0)
            if y >= 17:
                col = yel[1]
            elif y == 16 and x > 14:
                col = yel[2]
            elif dist_hl < 4.2:
                col = yel[5]
            elif dist_hl < 8.5:
                col = yel[4]
            elif dist_hl < 14.0 and y < 16:
                col = yel[3]
            elif x < 23 and y < 16:
                col = yel[2]
            else:
                col = yel[1]
            put(px, x, y, col)

    # Natural pale ochre mushroom speckles on visible left/right flanks and front rim
    put(px, 4, 10, yel[5])
    put(px, 5, 10, yel[5])
    put(px, 4, 13, yel[4])
    put(px, 26, 10, yel[4])
    put(px, 27, 13, yel[3])
    put(px, 14, 16, yel[4])

    # --- 3. Unfolded Cream Map Draped Across Cap & Framing Stem ---
    map_pts = set()

    # Top unfolded map sheet resting across cap dome (x=6..25, y=5..14)
    for y in range(5, 15):
        for x in range(6, 26):
            if y == 5 and x in (6, 15, 16, 25):
                continue  # Slight crease dip at top center fold & rounded shoulder start
            if y == 14 and (12 <= x <= 19):
                # Front-center map border sits at y=14, exposing ochre cap front rim y=15..18
                map_pts.add((x, y))
            elif y < 14:
                map_pts.add((x, y))

    # Subtle upper-left and upper-right corner overhang ticks (y=5..7)
    for y in range(6, 8):
        map_pts.add((5, y))
        map_pts.add((26, y))

    # Broad Front-Left Cream Corner draping down (x=4..10, y=13..24) framing left of stem
    left_drape = {
        13: (5, 11),
        14: (4, 11),
        15: (4, 10),
        16: (4, 10),
        17: (4, 10),
        18: (4, 10),
        19: (5, 9),
        20: (5, 9),
        21: (5, 8),
        22: (5, 8),
        23: (6, 8),
        24: (6, 7),
    }
    for y, (x0, x1) in left_drape.items():
        for x in range(x0, x1 + 1):
            map_pts.add((x, y))

    # Broad Front-Right Cream Corner draping down (x=21..27, y=13..24) framing right of stem
    right_drape = {
        13: (20, 26),
        14: (20, 27),
        15: (21, 27),
        16: (21, 27),
        17: (21, 27),
        18: (21, 27),
        19: (22, 26),
        20: (22, 26),
        21: (23, 26),
        22: (23, 26),
        23: (23, 25),
        24: (24, 25),
    }
    for y, (x0, x1) in right_drape.items():
        for x in range(x0, x1 + 1):
            map_pts.add((x, y))

    # Cast shadow from map onto ochre mushroom cap rim
    hline(px, 11, 20, 15, yel[2])
    hline(px, 16, 20, 15, yel[1])
    put(px, 3, 14, yel[1])
    put(px, 28, 14, yel[1])

    # Shade the map (top plane + draped broad corners + fold creases)
    for (x, y) in map_pts:
        is_edge = any(
            (x + dx, y + dy) not in map_pts
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(px, x, y, crm[0])
            continue

        if y <= 13 and 6 <= x <= 25:
            # Top unfolded map plane
            if x == 15 or y == 9:
                # Crisp unfold crease lines
                col = crm[3] if x < 19 else crm[2]
            elif (x == 16 and y != 9) or (y == 10 and x < 16):
                col = crm[6]
            elif x + y < 22:
                col = crm[6]
            elif x + y < 30:
                col = crm[5]
            else:
                col = crm[4]

            # Highlight along the rounded drape bend over the front-left & front-right cap edge
            if y == 13 and (x <= 10 or x >= 21):
                col = crm[6] if x <= 10 else crm[5]
        elif x <= 11:
            # Broad left draped corner (lit from top-left)
            if y == 14:
                col = crm[6] if x <= 8 else crm[5]
            elif x >= 9:
                col = crm[3]
            elif y < 19:
                col = crm[5] if x <= 7 else crm[4]
            else:
                col = crm[4] if x <= 6 else crm[3]
        else:
            # Broad right draped corner (shaded right side)
            if y == 14:
                col = crm[5] if x >= 23 else crm[4]
            elif x <= 22:
                col = crm[2]
            elif y < 19:
                col = crm[4] if x >= 24 else crm[3]
            else:
                col = crm[3] if x >= 25 else crm[2]

        put(px, x, y, col)

    # --- 4. Cartography Markings Across Unfolded Map & Onto Draped Corners ---
    # Winding river flowing across left half and draping over the front-left corner fold
    river_pts = [
        (11, 6, tea[2]), (11, 7, tea[3]), (12, 8, tea[3]), (12, 9, tea[2]),
        (11, 10, tea[3]), (10, 11, tea[3]), (9, 12, tea[2]), (8, 13, tea[3]),
        (7, 14, tea[3]), (7, 15, tea[2]), (6, 16, tea[2]), (6, 17, tea[2]),
    ]
    for rx, ry, rc in river_pts:
        put(px, rx, ry, rc)

    # Forest hills on upper-right map quadrant and continuing onto right corner drape
    forest_pts = [
        (18, 7, mos[3]), (19, 7, mos[2]), (20, 7, mos[3]),
        (19, 8, mos[3]), (21, 8, mos[2]),
        (23, 12, mos[3]), (24, 13, mos[2]), (24, 15, mos[3]), (25, 16, mos[2]),
    ]
    for fx, fy, fc in forest_pts:
        put(px, fx, fy, fc)

    # Dotted trail & red destination X marker on map top
    put(px, 13, 11, crm[1])
    put(px, 15, 11, crm[1])
    put(px, 17, 11, crm[1])
    put(px, 19, 10, red[2])
    put(px, 21, 10, red[3])
    put(px, 20, 11, red[2])
    put(px, 19, 12, red[3])
    put(px, 21, 12, red[2])

    return img


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: size must be (32, 32), got {img.size}")
    px = img.load()
    opaque_count = 0
    for y in range(32):
        for x in range(32):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-guardroom-helmet-cubby": draw_guardroom_helmet_cubby(),
        "fa-giants-travel-canteen": draw_giants_travel_canteen(),
        "fa-mushroom-map-stool": draw_mushroom_map_stool(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()