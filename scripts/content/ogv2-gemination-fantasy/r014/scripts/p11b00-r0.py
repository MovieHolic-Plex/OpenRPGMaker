import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE = {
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


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE.values()
    for c in cols
}


def pset(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def pget(img, x, y):
    if 0 <= x < img.width and 0 <= y < img.height:
        return img.getpixel((x, y))
    return (0, 0, 0, 0)


def bresenham(x0, y0, x1, y1):
    pts = []
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        pts.append((x, y))
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy
    return pts


def draw_desert_rose_stone():
    """32x32 3/4 top-down desert rose gypsum rosette: many thin flat sandy-pink
    crystal blades standing on edge in an asymmetric rosette with bright top edges
    and deep rust clefts between overlapping plates."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    brick = RAMP["brick"]
    aka = RAMP["aka"]
    kinari = RAMP["kinari"]
    soil = RAMP["soil"]
    ink = RAMP["ink"]

    # Ground contact shadow (jagged stepped silhouette beneath front plates)
    draw.polygon(
        [(5, 26), (10, 24), (22, 24), (28, 26), (26, 29), (19, 30), (9, 29), (4, 28)],
        fill=soil[0],
    )
    draw.polygon(
        [(8, 26), (23, 26), (24, 28), (16, 29), (7, 28)],
        fill=ink[0],
    )
    shadow_cols = {soil[0], ink[0]}

    ridge_pixels = set()

    def draw_plate_blade(x0, y0, xm, ym, x1, y1, depth, lit):
        """Draws a flat tabular crystal blade standing on edge from x0..x1."""
        face_ramps = {
            2: [aka[6], brick[6], brick[5], brick[4], brick[3], brick[2]],
            1: [brick[6], aka[5], brick[5], brick[4], brick[2], brick[1]],
            0: [aka[5], brick[5], brick[4], brick[3], brick[2], brick[1]],
        }
        shades = face_ramps[lit]
        span = max(1, x1 - x0)

        for x in range(x0, x1 + 1):
            if x <= xm:
                t = (x - x0) / max(1, xm - x0)
                yt = int(round(y0 + (ym - y0) * t))
            else:
                t = (x - xm) / max(1, x1 - xm)
                yt = int(round(ym + (y1 - ym) * t))

            dist_edge = min(x - x0, x1 - x)
            if dist_edge == 0:
                col_h = max(3, depth - 2)
            elif dist_edge == 1 and span >= 6:
                col_h = max(4, depth - 1)
            else:
                col_h = depth

            # Outline or deep rust cleft immediately above this blade's bright rim
            above = pget(img, x, yt - 1)
            if above[3] == 0 or above in shadow_cols:
                pset(img, x, yt - 1, brick[0])
            elif (x, yt - 1) not in ridge_pixels:
                cleft_col = brick[0] if (x + yt) % 3 == 0 else brick[1]
                pset(img, x, yt - 1, cleft_col)

            # Side outline columns
            if x == x0 or x == x1:
                rim_tip = aka[6] if lit >= 1 else brick[5]
                pset(img, x, yt, rim_tip)
                for dy in range(1, col_h):
                    existing = pget(img, x, yt + dy)
                    c_edge = brick[0] if (existing[3] == 0 or existing in shadow_cols or dy == col_h - 1) else brick[1]
                    pset(img, x, yt + dy, c_edge)
                continue

            # Razor-sharp 1px bright crystal top edge
            rel_x = (x - x0) / span
            if lit == 2:
                edge_col = kinari[5] if rel_x < 0.55 else kinari[4]
            elif lit == 1:
                edge_col = kinari[4] if abs(x - xm) <= 1 else (aka[7] if rel_x < 0.6 else aka[6])
            else:
                edge_col = aka[7] if rel_x < 0.4 else aka[6]

            pset(img, x, yt, edge_col)
            ridge_pixels.add((x, yt))

            # Flat sandy-pink / russet crystal face with diagonal cleavage shading
            for dy in range(1, col_h - 1):
                idx = min(len(shades) - 1, (dy * (len(shades) - 1)) // max(1, col_h - 2))
                if rel_x > 0.68:
                    idx = min(len(shades) - 1, idx + 1)
                if (x - yt - dy) % 4 == 0 and dy == 1 and lit >= 1:
                    idx = max(0, idx - 1)
                pset(img, x, yt + dy, shades[idx])

            # Bottom outline / recessed base cleft
            bot_prev = pget(img, x, yt + col_h - 1)
            bot_col = brick[0] if (bot_prev[3] == 0 or bot_prev in shadow_cols) else brick[1]
            pset(img, x, yt + col_h - 1, bot_col)

    def draw_steep_fin(x0, y0, x1, y1, cleft_dx, drop_h, lit):
        """Draws a steep radial blade standing nearly edge-on toward the viewer."""
        pts = bresenham(x0, y0, x1, y1)
        for i, (x, y) in enumerate(pts):
            above = pget(img, x, y - 1)
            if above[3] == 0 or above in shadow_cols:
                pset(img, x, y - 1, brick[0])
            elif (x, y - 1) not in ridge_pixels:
                pset(img, x, y - 1, brick[1])

            # Deep rust gap right beside the steep blade
            cx = x + cleft_dx
            for cy in (y, y + 1, y + 2):
                adj = pget(img, cx, cy)
                if adj[3] == 255 and adj not in shadow_cols and (cx, cy) not in ridge_pixels:
                    pset(img, cx, cy, brick[1] if cy > y else brick[0])

            # Bright 1px top edge along the radial fin
            if i == 0 or i == len(pts) - 1:
                e_col = aka[6] if lit >= 1 else brick[5]
            else:
                e_col = kinari[5] if lit == 2 else (aka[7] if lit == 1 else aka[6])
            pset(img, x, y, e_col)
            ridge_pixels.add((x, y))

            # Narrow side plane dropping down from the fin
            h_loc = max(2, drop_h - (1 if (i == 0 or i == len(pts) - 1) else 0))
            for dy in range(1, h_loc):
                c_face = aka[6] if (dy == 1 and lit >= 1) else (brick[5] if dy == 1 else brick[3])
                if lit == 0:
                    c_face = brick[4] if dy == 1 else brick[2]
                pset(img, x, y + dy, c_face)
            bot = pget(img, x, y + h_loc)
            pset(img, x, y + h_loc, brick[0] if (bot[3] == 0 or bot in shadow_cols) else brick[1])

    # 1. Back rim crystal blades (jagged asymmetric angular peaks, y=4..14)
    draw_plate_blade(7, 6, 11, 4, 15, 7, depth=6, lit=2)
    draw_plate_blade(15, 7, 21, 5, 25, 8, depth=6, lit=1)
    draw_plate_blade(3, 10, 6, 8, 11, 10, depth=6, lit=2)
    draw_plate_blade(21, 9, 26, 8, 29, 11, depth=6, lit=0)

    # 2. Upper-mid radial fins and rosette ring
    draw_steep_fin(7, 6, 13, 10, cleft_dx=1, drop_h=4, lit=2)
    draw_steep_fin(23, 7, 17, 10, cleft_dx=-1, drop_h=4, lit=1)
    draw_plate_blade(2, 14, 6, 12, 12, 14, depth=6, lit=2)
    draw_plate_blade(19, 12, 25, 11, 30, 14, depth=6, lit=0)

    # 3. Tight raised rosette center (asymmetric pinwheel core around x=14..17, y=8..13)
    draw_plate_blade(11, 9, 15, 8, 18, 9, depth=5, lit=2)
    draw_steep_fin(10, 12, 14, 9, cleft_dx=1, drop_h=4, lit=2)
    draw_steep_fin(16, 9, 20, 13, cleft_dx=-1, drop_h=4, lit=1)
    draw_plate_blade(12, 11, 15, 10, 18, 12, depth=4, lit=2)
    draw_plate_blade(10, 13, 14, 12, 17, 13, depth=4, lit=1)

    # 4. Mid-lower intersecting rosette blades and edge-on fins
    draw_steep_fin(11, 13, 5, 17, cleft_dx=1, drop_h=5, lit=2)
    draw_plate_blade(7, 16, 11, 14, 16, 16, depth=6, lit=2)
    draw_plate_blade(15, 16, 20, 14, 24, 17, depth=6, lit=1)
    draw_steep_fin(20, 14, 27, 18, cleft_dx=-1, drop_h=5, lit=0)
    draw_plate_blade(2, 18, 5, 16, 10, 19, depth=6, lit=2)
    draw_plate_blade(22, 19, 26, 17, 29, 20, depth=6, lit=0)

    # 5. Broad outer front plates with deep rust clefts between overlapping petals (y=18..28)
    draw_plate_blade(4, 20, 8, 18, 14, 20, depth=7, lit=2)
    draw_plate_blade(17, 21, 22, 19, 27, 22, depth=7, lit=0)

    # Deep vertical rust cleft pocket between left and right front plates + inner cross-fin
    for cy in range(18, 25):
        for cx in (14, 15, 16, 17):
            cur = pget(img, cx, cy)
            if cur[3] == 255 and cur not in shadow_cols and (cx, cy) not in ridge_pixels:
                pset(img, cx, cy, brick[0] if cx in (15, 16) else brick[1])
    draw_steep_fin(15, 17, 12, 23, cleft_dx=1, drop_h=4, lit=1)

    # Asymmetric front-center overlapping gypsum blade flanked by deep rust clefts
    draw_plate_blade(11, 22, 16, 20, 21, 23, depth=7, lit=1)

    # Ensure outer silhouette of the crystal cluster (excluding ground shadow) is cleanly outlined in brick[0]
    w, h = img.size
    to_outline = []
    for y in range(h):
        for x in range(w):
            c = pget(img, x, y)
            if c[3] == 255 and c not in shadow_cols and c != brick[0]:
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    nc = pget(img, nx, ny)
                    if nc[3] == 0:
                        to_outline.append((x, y))
                        break
    for x, y in to_outline:
        pset(img, x, y, brick[0])

    return img


def draw_water_skin_cradle():
    """32x32 3/4 top-down plump round russet leather waterskin lying across a
    crossed-leg wooden stand, heavy stitched seam across near side, tied neck
    pointing downward at right end with a cork stopper."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = RAMP["wood"]
    cedar = RAMP["cedar"]
    aka = RAMP["aka"]
    brick = RAMP["brick"]
    cream = RAMP["cream"]
    straw = RAMP["straw"]
    soil = RAMP["soil"]
    ink = RAMP["ink"]

    # 1. Ground contact shadow under wooden trestle feet and overhanging corked end
    draw.polygon(
        [(3, 27), (6, 24), (22, 24), (28, 25), (29, 27), (23, 29), (18, 30), (5, 30)],
        fill=soil[0],
    )
    draw.polygon(
        [(5, 26), (21, 25), (22, 28), (15, 29), (6, 29)],
        fill=ink[0],
    )

    def draw_wood_beam(x_start, y_start, x_end, y_end, is_back=False):
        """Draws a sturdy diagonal or perspective wooden beam with wood[0] outline."""
        span = max(1, abs(x_end - x_start))
        step = 1 if x_end >= x_start else -1
        for x in range(x_start, x_end + step, step):
            t = abs(x - x_start) / span
            yc = int(round(y_start + (y_end - y_start) * t))
            pset(img, x, yc - 1, wood[0])
            if is_back:
                pset(img, x, yc, wood[4] if t < 0.5 else wood[3])
                pset(img, x, yc + 1, wood[2] if t < 0.5 else wood[1])
            else:
                top_c = cedar[5] if x < 14 else cedar[4]
                mid_c = wood[5] if x < 14 else wood[4]
                pset(img, x, yc, top_c)
                pset(img, x, yc + 1, mid_c)
            pset(img, x, yc + 2, wood[0])

    # 2. Back crossed-leg X-frame & 3/4 receding foot stretchers (drawn behind bag)
    draw_wood_beam(21, 11, 6, 24, is_back=True)
    draw_wood_beam(6, 11, 21, 24, is_back=True)
    for y_cap in range(10, 14):
        pset(img, 5, y_cap, wood[0])
        pset(img, 22, y_cap, wood[0])
    for y_ft in range(23, 27):
        pset(img, 5, y_ft, wood[0])
        pset(img, 22, y_ft, wood[0])

    # Foot stretcher bars connecting back feet (y=24) to front feet (y=27)
    for i, (fx, fy) in enumerate(bresenham(6, 24, 4, 27)):
        pset(img, fx - 1, fy, wood[0])
        pset(img, fx, fy, wood[4])
        pset(img, fx + 1, fy, wood[2])
        pset(img, fx + 2, fy, wood[0])
    for i, (fx, fy) in enumerate(bresenham(21, 24, 20, 27)):
        pset(img, fx - 1, fy, wood[0])
        pset(img, fx, fy, wood[3])
        pset(img, fx + 1, fy, wood[1])
        pset(img, fx + 2, fy, wood[0])

    # Upper right side-rail connecting back-right cradle tip (21, 10) to front-right post (20, 15)
    for rx, ry in bresenham(21, 10, 20, 15):
        pset(img, rx - 1, ry, wood[0])
        pset(img, rx, ry, cedar[4])
        pset(img, rx + 1, ry, wood[3])
        pset(img, rx + 2, ry, wood[0])
    pset(img, 21, 9, wood[0])
    pset(img, 22, 9, wood[0])

    # Upper left side-rail connecting back-left cradle tip (6, 10) to front-left post (4, 15)
    for lx, ly in bresenham(6, 10, 4, 15):
        pset(img, lx - 1, ly, wood[0])
        pset(img, lx, ly, cedar[5])
        pset(img, lx + 1, ly, wood[4])
        pset(img, lx + 2, ly, wood[0])

    # 3. Plump round russet leather water bag (x=3..28, widest fat oval at x=3..21,
    #    tapering smoothly downward at x=22..28 into a tied neck pointing down-right)
    bag_profile = {
        3: (11, 16, 13),
        4: (9, 18, 13),
        5: (8, 19, 13),
        6: (7, 20, 13),
        7: (6, 20, 13),
        8: (6, 21, 13),
        9: (5, 21, 13),
        10: (5, 21, 13),
        11: (5, 21, 13),
        12: (5, 21, 13),
        13: (5, 21, 13),
        14: (5, 21, 13),
        15: (5, 21, 13),
        16: (6, 21, 13),
        17: (6, 20, 13),
        18: (7, 20, 13),
        19: (7, 20, 13),
        20: (8, 20, 13),
        21: (9, 20, 14),
        22: (11, 20, 15),
        23: (12, 20, 16),
        24: (14, 20, 17),
        25: (15, 20, 18),  # pinched neck wrapped in twine
        26: (16, 21, 18),  # pinched neck wrapped in twine
        27: (16, 22, 19),  # flared leather nozzle mouth pointing down-right
        28: (17, 22, 20),  # flared nozzle rim around cork
    }

    for x, (yt, yb, ys) in bag_profile.items():
        if x == 3:
            for y in range(yt, yb + 1):
                pset(img, x, y, aka[0])
            continue

        # Top & bottom leather outlines (aka[0])
        pset(img, x, yt, aka[0])
        pset(img, x, yb, aka[0])

        # Connect 1px vertical step outlines cleanly
        prev_yt, prev_yb, _ = bag_profile[x - 1]
        for y_step in range(min(yt, prev_yt), max(yt, prev_yt)):
            pset(img, x if yt < prev_yt else x - 1, y_step, aka[0])
        for y_step in range(min(yb, prev_yb) + 1, max(yb, prev_yb) + 1):
            pset(img, x if yb > prev_yb else x - 1, y_step, aka[0])

        for y in range(yt + 1, yb):
            if y < ys:
                # 3/4 visible top plane of the plump russet leather bag (~40% height)
                if 7 <= x <= 13 and yt + 2 <= y <= yt + 3:
                    col = aka[7]
                elif 5 <= x <= 17 and y <= yt + 4:
                    col = aka[6]
                elif x <= 19 and y <= ys - 2:
                    col = aka[5] if (x + y) % 5 != 0 else brick[5]
                else:
                    # Gathered leather folds tapering toward the tied neck
                    col = aka[4] if (x - y) % 3 != 0 else aka[3]
                pset(img, x, y, col)
            elif y == ys:
                # Dark recessed leather welt of the heavy near-side seam
                pset(img, x, y, aka[1])
            elif y == ys + 1 and x <= 24:
                # Lower raised lip of the leather seam welt
                pset(img, x, y, aka[3] if x < 19 else aka[2])
            else:
                # Bulging lower front face shaded cylindrically
                frac = (y - ys) / max(1, yb - ys)
                if frac < 0.42:
                    col = aka[4] if x < 18 else brick[3]
                elif frac < 0.72:
                    col = aka[3] if x < 17 else aka[2]
                else:
                    col = aka[2] if x < 13 else aka[1]
                pset(img, x, y, col)

    # Heavy rawhide cross-stitches along the near-side seam (x=5..23)
    for sx in (5, 7, 9, 11, 13, 15, 17, 19, 21, 23):
        _, _, ys = bag_profile[sx]
        pset(img, sx, ys - 1, cream[5] if sx <= 17 else cream[4])
        pset(img, sx, ys, cream[3] if sx <= 17 else cream[2])

    # Small gathered leather pucker detail on the rounded left butt
    pset(img, 4, 13, aka[1])
    pset(img, 5, 12, aka[2])

    # Twine tie cord tightly cinching the downward-pointing neck at x=25..26
    pset(img, 25, 15, straw[0])
    pset(img, 26, 15, straw[0])
    pset(img, 25, 16, straw[5])
    pset(img, 26, 16, straw[4])
    pset(img, 25, 17, straw[4])
    pset(img, 26, 17, straw[3])
    pset(img, 25, 18, straw[3])
    pset(img, 26, 18, straw[2])
    pset(img, 25, 19, straw[2])
    pset(img, 26, 19, straw[1])
    pset(img, 25, 20, straw[0])
    pset(img, 26, 20, straw[1])
    pset(img, 26, 21, straw[0])
    # Tiny hanging twine knot tail below the neck
    pset(img, 25, 21, straw[3])
    pset(img, 25, 22, straw[0])
    pset(img, 24, 21, straw[0])

    # Flared leather mouth rim at x=27..28 pointing down-right
    pset(img, 27, 16, aka[0])
    pset(img, 27, 17, aka[5])
    pset(img, 27, 18, aka[4])
    pset(img, 27, 19, aka[2])
    pset(img, 27, 20, aka[1])
    pset(img, 27, 21, aka[0])
    pset(img, 28, 17, aka[0])
    pset(img, 28, 18, aka[1])
    pset(img, 28, 22, aka[0])

    # Cork stopper plugged into the downward-angled nozzle (x=28..30, y=18..23)
    cork_pixels = [
        (28, 19, cedar[6]),
        (28, 20, cedar[5]),
        (28, 21, cedar[3]),
        (29, 18, cedar[0]),
        (29, 19, cedar[6]),
        (29, 20, cedar[5]),
        (29, 21, cedar[4]),
        (29, 22, cedar[2]),
        (29, 23, cedar[0]),
        (30, 19, cedar[0]),
        (30, 20, cedar[5]),
        (30, 21, cedar[3]),
        (30, 22, cedar[0]),
        (31, 20, cedar[0]),
        (31, 21, cedar[0]),
    ]
    # Shift cork 1px inner-tight so right margin at x=31 stays transparent
    for cx, cy, cc in cork_pixels:
        if cx == 31:
            pset(img, 30, cy, cedar[0])
        else:
            pset(img, cx, cy, cc)
    pset(img, 30, 20, cedar[5])
    pset(img, 30, 21, cedar[0])
    pset(img, 28, 22, cedar[0])

    # 4. Front crossed-leg wooden X-frame (centered at x=12, y=21, cradling lower belly)
    # Draw '/' beam first, then '\' beam across it with a lap-joint peg at (12, 21)
    draw_wood_beam(20, 16, 4, 27, is_back=False)
    draw_wood_beam(4, 16, 20, 27, is_back=False)

    # Crisp square end-caps & 3/4 top end-grain facets on front wooden X-posts
    # Top-left front post cap (x=3..5, y=14..17)
    pset(img, 3, 15, wood[0])
    pset(img, 3, 16, wood[0])
    pset(img, 3, 17, wood[0])
    pset(img, 4, 14, wood[0])
    pset(img, 5, 14, wood[0])
    pset(img, 4, 15, cedar[6])
    pset(img, 5, 15, cedar[5])

    # Top-right front post cap (x=19..21, y=14..17)
    pset(img, 21, 15, wood[0])
    pset(img, 21, 16, wood[0])
    pset(img, 21, 17, wood[0])
    pset(img, 19, 14, wood[0])
    pset(img, 20, 14, wood[0])
    pset(img, 19, 15, cedar[5])
    pset(img, 20, 15, cedar[6])

    # Bottom-left & bottom-right front feet vertical end outlines (x=3 and x=21)
    for yf in (26, 27, 28):
        pset(img, 3, yf, wood[0])
        pset(img, 21, yf, wood[0])

    # Wooden dowel pin at the center X lap-joint (12, 21..22)
    pset(img, 12, 21, cream[5])
    pset(img, 12, 22, straw[3])
    pset(img, 13, 22, wood[3])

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
                        f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-desert-rose-stone": draw_desert_rose_stone(),
        "fa-water-skin-cradle": draw_water_skin_cradle(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()