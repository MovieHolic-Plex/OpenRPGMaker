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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for ramp in PAL.values() for rgb in ramp}


def pset(px, w, h, x, y, rgb):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = (rgb[0], rgb[1], rgb[2], 255)


def paint_outlined_layer(px, w, h, pixel_map, outline_rgb, eight_way=False):
    neighbors = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    if eight_way:
        neighbors += [(-1, -1), (1, -1), (-1, 1), (1, 1)]
    for (x, y) in pixel_map:
        for dx, dy in neighbors:
            nx, ny = x + dx, y + dy
            if (nx, ny) not in pixel_map:
                pset(px, w, h, nx, ny, outline_rgb)
    for (x, y), rgb in pixel_map.items():
        pset(px, w, h, x, y, rgb)


def point_seg_info(px_x, px_y, x0, y0, x1, y1):
    vx, vy = x1 - x0, y1 - y0
    wx, wy = px_x - x0, px_y - y0
    seg_len2 = vx * vx + vy * vy
    if seg_len2 == 0:
        return math.hypot(wx, wy), 0.0, 0.0
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / seg_len2))
    proj_x = x0 + t * vx
    proj_y = y0 + t * vy
    dist = math.hypot(px_x - proj_x, px_y - proj_y)
    seg_len = math.sqrt(seg_len2)
    nx, ny = -vy / seg_len, vx / seg_len
    signed_d = (px_x - proj_x) * nx + (px_y - proj_y) * ny
    return dist, t, signed_d


def sample_polyline(pts, steps_per_seg=12):
    out = []
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        for s in range(steps_per_seg + 1):
            t = s / steps_per_seg
            out.append((x0 + t * (x1 - x0), y0 + t * (y1 - y0)))
    return out


def draw_split_horse_chestnut():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    soil = PAL["soil"]
    moss = PAL["moss"]
    cream = PAL["cream"]
    aka = PAL["aka"]

    # 1. Textured earth bed and soft opaque contact shadow underneath flaps & conker
    for y in range(10, 15):
        for x in range(2, 30):
            d_left = ((x - 7.5) / 6.2) ** 2 + ((y - 12.2) / 2.2) ** 2
            d_mid = ((x - 15.5) / 7.5) ** 2 + ((y - 12.8) / 2.3) ** 2
            d_right = ((x - 23.5) / 6.2) ** 2 + ((y - 12.2) / 2.2) ** 2
            d = min(d_left, d_mid, d_right)
            if d <= 1.0:
                if d < 0.58 or (10 <= x <= 21 and y <= 13):
                    col = soil[0]
                elif d < 0.82:
                    col = soil[1]
                else:
                    col = soil[2] if (x + y) % 2 == 0 else soil[1]
                pset(px, w, h, x, y, col)

    # Small sunlit earth crumbs on upper-left & front earth rim
    for ex, ey, ec in [
        (3, 12, soil[3]), (4, 13, soil[2]), (9, 14, soil[2]),
        (11, 14, soil[1]), (20, 14, soil[1]), (27, 13, soil[2]),
    ]:
        pset(px, w, h, ex, ey, ec)

    # 2. Back husk flap (Flap #1: upper-center arching behind the conker)
    back_flap = {}
    for y in range(2, 7):
        for x in range(9, 23):
            dx = (x - 15.5) / 6.8
            dy = (y - 5.2) / 3.4
            if dx * dx + dy * dy <= 1.0:
                if y >= 4 and abs(x - 15.5) <= 4.8:
                    back_flap[(x, y)] = cream[4] if x < 16 else cream[3]
                else:
                    if x < 14 and y <= 3:
                        back_flap[(x, y)] = moss[5]
                    elif x < 17:
                        back_flap[(x, y)] = moss[4]
                    elif x < 20:
                        back_flap[(x, y)] = moss[3]
                    else:
                        back_flap[(x, y)] = moss[2]

    # Blunt spines along the upper ridge of the back flap
    for sx in (11, 15, 19):
        back_flap[(sx, 2)] = moss[5] if sx <= 15 else moss[4]
        back_flap[(sx + 1, 2)] = moss[4] if sx <= 15 else moss[3]
    paint_outlined_layer(px, w, h, back_flap, moss[0])

    # 3. Left splayed husk flap (Flap #2)
    left_flap = {}
    for y in range(5, 13):
        for x in range(3, 12):
            dx = (x - 7.3) / 4.6
            dy = (y - 8.8) / 3.6
            if dx * dx + dy * dy <= 1.0:
                # Inner concave creamy bowl facing top-right toward conker
                if x >= 6 and 6 <= y <= 10 and (x - 9.5) ** 2 + (y - 7.8) ** 2 <= 13.5:
                    if y <= 7 and x <= 8:
                        left_flap[(x, y)] = cream[5]
                    elif y <= 9:
                        left_flap[(x, y)] = cream[4]
                    else:
                        left_flap[(x, y)] = cream[2]
                else:
                    if x <= 5 and y <= 7:
                        left_flap[(x, y)] = moss[5]
                    elif y <= 8 or x <= 5:
                        left_flap[(x, y)] = moss[4]
                    elif y <= 10:
                        left_flap[(x, y)] = moss[3]
                    else:
                        left_flap[(x, y)] = moss[2] if x <= 7 else moss[1]

    # Three blunt spines protruding from left flap exterior
    for sx, sy, sc in [
        (4, 4, moss[5]), (5, 4, moss[4]),
        (2, 7, moss[5]), (2, 8, moss[4]),
        (3, 10, moss[4]), (3, 11, moss[3]),
    ]:
        left_flap[(sx, sy)] = sc
    paint_outlined_layer(px, w, h, left_flap, moss[0])

    # Blunt surface spine nubs on left flap front face
    pset(px, w, h, 5, 9, moss[5])
    pset(px, w, h, 6, 10, moss[1])
    pset(px, w, h, 8, 11, moss[4])
    pset(px, w, h, 9, 11, moss[1])

    # 4. Right splayed husk flap (Flap #3)
    right_flap = {}
    for y in range(5, 13):
        for x in range(20, 29):
            dx = (x - 23.7) / 4.6
            dy = (y - 8.8) / 3.6
            if dx * dx + dy * dy <= 1.0:
                # Inner concave creamy bowl catching top-left light
                if x <= 25 and 6 <= y <= 10 and (x - 21.5) ** 2 + (y - 7.8) ** 2 <= 13.5:
                    if x >= 23 and y <= 8:
                        right_flap[(x, y)] = cream[5]
                    elif y <= 9:
                        right_flap[(x, y)] = cream[4] if x >= 22 else cream[3]
                    else:
                        right_flap[(x, y)] = cream[2]
                else:
                    if y <= 6 and x <= 26:
                        right_flap[(x, y)] = moss[4]
                    elif y <= 8:
                        right_flap[(x, y)] = moss[3]
                    elif y <= 10 and x <= 26:
                        right_flap[(x, y)] = moss[2]
                    else:
                        right_flap[(x, y)] = moss[1]

    # Three blunt spines protruding from right flap exterior
    for sx, sy, sc in [
        (26, 4, moss[4]), (27, 4, moss[3]),
        (29, 7, moss[4]), (29, 8, moss[2]),
        (28, 10, moss[3]), (28, 11, moss[1]),
    ]:
        right_flap[(sx, sy)] = sc
    paint_outlined_layer(px, w, h, right_flap, moss[0])

    # Blunt surface spine nubs on right flap front face
    pset(px, w, h, 25, 9, moss[4])
    pset(px, w, h, 26, 10, moss[1])
    pset(px, w, h, 23, 11, moss[3])
    pset(px, w, h, 24, 11, moss[1])

    # 5. Glossy mahogany conker nested in the center with broad cream patch
    conker = {}
    cx, cy = 15.5, 8.4
    rx, ry = 4.9, 4.1
    for y in range(5, 13):
        for x in range(11, 21):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            r2 = nx * nx + ny * ny
            if r2 <= 1.0:
                # Broad cream patch (hilum) across lower-front cheek of the conker
                in_patch = (
                    y >= 9
                    and 12 <= x <= 18
                    and ((x - 15.0) / 3.5) ** 2 + ((y - 10.4) / 2.1) ** 2 <= 1.0
                )
                if in_patch:
                    light = -0.55 * nx - 0.65 * (ny - 0.3)
                    if light > 0.15:
                        conker[(x, y)] = cream[5]
                    elif light > -0.08:
                        conker[(x, y)] = cream[4]
                    elif light > -0.28:
                        conker[(x, y)] = cream[3]
                    else:
                        conker[(x, y)] = cream[2]
                else:
                    light = -0.62 * nx - 0.72 * ny + 0.25 * (1.0 - r2)
                    if light > 0.52:
                        conker[(x, y)] = aka[4]
                    elif light > 0.20:
                        conker[(x, y)] = aka[3]
                    elif light > -0.14:
                        conker[(x, y)] = aka[2]
                    else:
                        conker[(x, y)] = aka[1]

    # Sharp specular highlight on top-left mahogany dome for unmistakable gloss
    conker[(13, 5)] = aka[6]
    conker[(14, 5)] = aka[5]
    conker[(12, 6)] = aka[7]
    conker[(13, 6)] = aka[6]
    conker[(12, 7)] = aka[5]

    paint_outlined_layer(px, w, h, conker, aka[0])

    # Tiny husk seam pinch at lower left/right base cradling the conker
    pset(px, w, h, 10, 12, moss[2])
    pset(px, w, h, 10, 13, moss[0])
    pset(px, w, h, 11, 13, moss[0])
    pset(px, w, h, 21, 12, moss[1])
    pset(px, w, h, 21, 13, moss[0])
    pset(px, w, h, 20, 13, moss[0])

    return img


def add_paddle_leaf(px, w, h, x0, y0, angle_deg, length, tone_bias):
    foliage = PAL["foliage"]
    moss = PAL["moss"]
    rad = math.radians(angle_deg)
    ux, uy = math.cos(rad), math.sin(rad)
    nx, ny = -uy, ux

    min_x = max(2, int(math.floor(min(x0, x0 + ux * length) - 3)))
    max_x = min(w - 3, int(math.ceil(max(x0, x0 + ux * length) + 3)))
    min_y = max(2, int(math.floor(min(y0, y0 + uy * length) - 3)))
    max_y = min(h - 4, int(math.ceil(max(y0, y0 + uy * length) + 3)))

    leaf_px = {}
    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            wx, wy = x - x0, y - y0
            s = wx * ux + wy * uy
            d = wx * nx + wy * ny
            if -0.15 <= s <= length:
                t = max(0.0, min(1.0, s / length))
                # Spatulate paddle profile: narrow petiole widening to plump rounded tip
                hw = 0.42 + 0.98 * math.sin(math.pi * (t ** 1.25))
                if abs(d) <= hw:
                    local_light = (-0.65 * (x - 15.5) - 0.75 * (y - 11.2)) / 12.0
                    edge_light = -0.18 * (d if ny + nx > 0 else -d)
                    score = tone_bias + 0.65 * local_light + edge_light + 0.18 * t
                    if score > 0.78:
                        col = moss[5] if (x + y) % 3 == 0 else foliage[6]
                    elif score > 0.42:
                        col = foliage[5]
                    elif score > 0.08:
                        col = foliage[4]
                    elif score > -0.25:
                        col = foliage[3]
                    else:
                        col = foliage[2]
                    leaf_px[(x, y)] = col

    # Outline paddle blade: darkest shade on bottom/right & outer edges, soft dark on upper overlaps
    for (x, y) in leaf_px:
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            ox, oy = x + dx, y + dy
            if (ox, oy) not in leaf_px and 0 <= ox < w and 0 <= oy < h:
                existing = px[ox, oy]
                dist_center = math.hypot((ox - 15.5) / 11.0, (oy - 11.5) / 10.0)
                if existing[3] == 0 or dist_center >= 0.88 or (dx + dy > 0):
                    pset(px, w, h, ox, oy, foliage[0])
                else:
                    pset(px, w, h, ox, oy, foliage[1])

    for (x, y), col in leaf_px.items():
        pset(px, w, h, x, y, col)


def add_ivory_berry(px, w, h, bx, by, bright=True):
    cream = PAL["cream"]
    white = PAL["white"]
    foliage = PAL["foliage"]

    # Crisp dark nestling shadow on right/bottom perimeter
    for sx, sy in [(bx - 1, by), (bx, by - 1), (bx + 2, by), (bx + 2, by + 1), (bx, by + 2), (bx + 1, by + 2)]:
        if 0 <= sx < w and 0 <= sy < h:
            cur = px[sx, sy]
            if cur[3] == 255 and cur[:3] not in (white[6], cream[6], cream[5], cream[4]):
                pset(px, w, h, sx, sy, cream[0] if sx >= bx + 1 or sy >= by + 1 else foliage[0])

    # 2x2 plump ivory pearl
    pset(px, w, h, bx, by, white[6] if bright else cream[6])
    pset(px, w, h, bx + 1, by, cream[5])
    pset(px, w, h, bx, by + 1, cream[5] if bright else cream[4])
    pset(px, w, h, bx + 1, by + 1, cream[3] if bright else cream[2])


def draw_wild_mistletoe_fork():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    soil = PAL["soil"]
    foliage = PAL["foliage"]
    moss = PAL["moss"]

    # Branch segments: (x0, y0, x1, y1, r0, r1)
    limbs = [
        (15.0, 22.5, 3.0, 18.5, 2.3, 1.3),   # Left fork arm
        (7.5, 20.5, 3.5, 24.0, 1.4, 1.0),    # Left secondary spur
        (15.5, 22.5, 28.5, 19.5, 2.3, 1.3),  # Right fork arm
        (23.0, 21.5, 27.0, 25.0, 1.4, 1.0),  # Right secondary spur
        (15.2, 22.0, 15.2, 27.2, 2.8, 2.6),  # Front snapped stem leading to pale broken end
    ]

    # 1. Opaque ground contact shadow beneath fallen forked branch
    for y in range(19, 31):
        for x in range(1, 31):
            for x0, y0, x1, y1, r0, r1 in limbs:
                dist, t, _ = point_seg_info(x, y - 1.8, x0, y0, x1, y1)
                rad = r0 + t * (r1 - r0)
                if dist <= rad + 0.55 and y >= 21:
                    col = soil[0] if dist <= rad - 0.1 else wood[0]
                    pset(px, w, h, x, y, col)

    # 2. Fallen forked branch bark body
    branch_px = {}
    for y in range(16, 29):
        for x in range(2, 30):
            best_margin = -999.0
            best_sd = 0.0
            for x0, y0, x1, y1, r0, r1 in limbs:
                dist, t, sd = point_seg_info(x, y, x0, y0, x1, y1)
                rad = r0 + t * (r1 - r0)
                margin = rad - dist
                if margin > best_margin:
                    best_margin = margin
                    best_sd = sd / max(0.8, rad)
            if best_margin >= 0.0:
                # 3/4 top-left cylinder lighting + rough bark grain streaks
                grain = 0.16 if ((x * 3 + y * 5) % 7 in (0, 1)) else (-0.12 if (x + y * 2) % 6 == 0 else 0.0)
                light = -0.65 * best_sd - 0.25 * ((x - 15.0) / 14.0) + grain
                if light > 0.42:
                    col = wood[5]
                elif light > 0.12:
                    col = wood[4]
                elif light > -0.18:
                    col = wood[3]
                elif light > -0.45:
                    col = wood[2]
                else:
                    col = wood[1]
                branch_px[(x, y)] = col

    # Sculpt the jagged pale broken end at front-bottom of the snapped stem (x=13..17, y=25..28)
    broken_end = {
        (13, 25): wood[2], (14, 25): cedar[6], (15, 25): cedar[5], (16, 25): cedar[4], (17, 25): wood[1],
        (13, 26): cream[5], (14, 26): cedar[6], (15, 26): cedar[5], (16, 26): cedar[3], (17, 26): cedar[2],
        (13, 27): cedar[6], (14, 27): cedar[5], (15, 27): cedar[4], (16, 27): cedar[3], (17, 27): cedar[2],
        (13, 28): cedar[5], (15, 28): cedar[4], (17, 28): cedar[2],
    }
    for pos, col in broken_end.items():
        branch_px[pos] = col

    paint_outlined_layer(px, w, h, branch_px, wood[0])

    # 3. Dense round mistletoe tuft core propped in the fork above the pale broken end
    core_px = {}
    cx, cy = 15.5, 11.4
    rx, ry = 9.4, 8.4
    for y in range(3, 21):
        for x in range(6, 26):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if nx * nx + ny * ny <= 1.0:
                light = -0.6 * nx - 0.7 * ny
                if light > 0.25:
                    core_px[(x, y)] = foliage[3]
                elif light > -0.20:
                    core_px[(x, y)] = foliage[2]
                else:
                    core_px[(x, y)] = foliage[1]

    # Short thick green mistletoe basal stalk rooted directly into the fork crotch (y=20..22)
    for sx, sy, sc in [
        (14, 20, moss[3]), (15, 20, moss[2]), (16, 20, foliage[2]),
        (14, 21, moss[3]), (15, 21, moss[2]), (16, 21, moss[1]),
        (15, 22, moss[2]),
    ]:
        core_px[(sx, sy)] = sc
    paint_outlined_layer(px, w, h, core_px, foliage[0])

    # 4. Outer ring of paired paddle leaves forming unmistakable V-ears around the round silhouette
    outer_pairs = [
        (15.5, 6.2, -90, 4.4, 0.45),
        (11.0, 7.2, -132, 4.5, 0.52),
        (20.0, 7.2, -48, 4.5, 0.22),
        (8.8, 10.5, -172, 4.5, 0.35),
        (22.2, 10.5, -8, 4.5, 0.02),
        (9.0, 14.5, 152, 4.5, 0.12),
        (22.0, 14.5, 28, 4.5, -0.18),
        (11.8, 17.2, 122, 4.2, -0.05),
        (19.2, 17.2, 58, 4.2, -0.25),
        (15.5, 17.8, 90, 4.0, -0.12),
    ]
    for nx, ny, ang, length, bias in outer_pairs:
        add_paddle_leaf(px, w, h, nx, ny, ang - 32, length, bias + 0.06)
        add_paddle_leaf(px, w, h, nx, ny, ang + 32, length, bias - 0.06)

    # 5. Mid-dome layer of paired paddle leaves for lush 3/4 round volume
    mid_pairs = [
        (12.2, 9.5, -115, 4.3, 0.48),
        (18.8, 9.5, -65, 4.3, 0.22),
        (10.8, 13.2, 165, 4.2, 0.25),
        (20.2, 13.2, 15, 4.2, -0.05),
        (13.5, 15.2, 115, 4.1, 0.10),
        (17.8, 15.2, 65, 4.1, -0.10),
    ]
    for nx, ny, ang, length, bias in mid_pairs:
        add_paddle_leaf(px, w, h, nx, ny, ang - 33, length, bias + 0.05)
        add_paddle_leaf(px, w, h, nx, ny, ang + 33, length, bias - 0.05)

    # 6. Top-left lit crown of paired paddle leaves (top plane clearly visible)
    crown_pairs = [
        (13.5, 7.8, -105, 4.2, 0.65),
        (16.8, 8.2, -70, 4.1, 0.45),
        (13.0, 11.8, 145, 4.1, 0.48),
        (16.5, 12.2, 45, 4.0, 0.28),
    ]
    for nx, ny, ang, length, bias in crown_pairs:
        add_paddle_leaf(px, w, h, nx, ny, ang - 34, length, bias + 0.06)
        add_paddle_leaf(px, w, h, nx, ny, ang + 34, length, bias - 0.04)

    # 7. Clusters of ivory berries nestled at paired-leaf V-junctions
    berry_clusters = [
        # Top-left bright cluster (3 berries)
        [(11, 6, True), (13, 6, True), (12, 8, True)],
        # Upper-right cluster (2 berries)
        [(18, 7, True), (20, 8, False)],
        # Mid-left cluster (2 berries)
        [(7, 12, True), (9, 13, True)],
        # Center-front hero cluster directly above fork & broken end (3 berries)
        [(14, 12, True), (16, 12, True), (15, 14, True)],
        # Mid-right cluster (2 berries)
        [(21, 13, False), (22, 15, False)],
        # Lower-front-left cluster (2 berries)
        [(11, 16, True), (13, 17, False)],
    ]
    for cluster in berry_clusters:
        for bx, by, bright in cluster:
            add_ivory_berry(px, w, h, bx, by, bright=bright)

    return img


def point_in_poly(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi + 1e-9) + xi):
            inside = not inside
        j = i
    return inside


def stamp_chunky_bluebell(px, w, h, cx, top_y):
    blue = PAL["blue"]
    navy = PAL["navy"]
    green = PAL["green"]
    cream = PAL["cream"]

    # Green calyx cap at top of bell
    pset(px, w, h, cx - 1, top_y, green[0])
    pset(px, w, h, cx, top_y, green[4])
    pset(px, w, h, cx + 1, top_y, green[0])

    # Plump 5px-to-7px flared chunky blue bell body
    rows = [
        # dy=1: rounded upper bell dome (width 5)
        (1, [(-2, blue[0]), (-1, blue[5]), (0, blue[4]), (1, blue[2]), (2, blue[0])]),
        # dy=2: thick bell waist (width 5)
        (2, [(-2, blue[0]), (-1, blue[5]), (0, blue[3]), (1, blue[2]), (2, blue[0])]),
        # dy=3: flaring chunky skirt (width 7)
        (3, [(-3, blue[0]), (-2, blue[4]), (-1, blue[3]), (0, blue[3]), (1, blue[2]), (2, blue[1]), (3, blue[0])]),
        # dy=4: flared bell rim with pale stamen clapper (width 7)
        (4, [(-3, blue[0]), (-2, blue[5]), (-1, blue[4]), (0, cream[5]), (1, blue[2]), (2, blue[1]), (3, blue[0])]),
        # dy=5: rounded dark bell mouth base (width 5)
        (5, [(-2, blue[0]), (-1, blue[0]), (0, navy[0]), (1, blue[0]), (2, blue[0])]),
    ]
    for dy, spans in rows:
        for dx, col in spans:
            pset(px, w, h, cx + dx, top_y + dy, col)


def draw_bluebell_boulder():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    ibushi = PAL["ibushi"]
    pavement = PAL["pavement"]
    green = PAL["green"]

    # 1. Soft opaque ground contact shadow under both halves of the split gray stone
    for y in range(26, 31):
        for x in range(5, 27):
            d_l = ((x - 10.5) / 5.5) ** 2 + ((y - 28.2) / 2.2) ** 2
            d_r = ((x - 21.0) / 5.5) ** 2 + ((y - 28.8) / 2.2) ** 2
            d = min(d_l, d_r)
            if d <= 1.0:
                # Slight notch at the bottom cleft (x=15..16, y=30)
                if y == 30 and 15 <= x <= 16:
                    continue
                pset(px, w, h, x, y, ibushi[0] if d < 0.68 else pavement[0])

    # 2. Deep dark cleft core behind & between the two split rock halves
    for y in range(13, 29):
        for x in range(13, 18):
            pset(px, w, h, x, y, ibushi[0] if 14 <= x <= 16 else ibushi[1])

    # 3. Left boulder half (3/4 view: distinct top plane y=12..17 + craggy front face y=17..27)
    left_poly = [(8, 12), (13, 12), (14, 14), (14, 27), (10, 28), (6, 26), (6, 16)]
    left_top_poly = [(8, 12), (13, 12), (14, 14), (13, 17), (9, 17), (6, 16)]
    left_rock = {}
    for y in range(12, 29):
        for x in range(6, 15):
            if point_in_poly(x + 0.2, y + 0.2, left_poly):
                if point_in_poly(x + 0.2, y + 0.2, left_top_poly):
                    # Top plane (~33% of boulder height)
                    if y <= 13 and x <= 11:
                        col = ibushi[7]
                    elif x <= 11 and y <= 15:
                        col = ibushi[6]
                    else:
                        col = ibushi[5]
                else:
                    # Front cliff face with bevel ridge & stone facets
                    if y == 17 and x <= 12:
                        col = ibushi[6] if x <= 9 else ibushi[5]
                    elif x <= 9 and y <= 23:
                        col = ibushi[4]
                    elif x <= 11 and y <= 25:
                        col = ibushi[3]
                    elif x <= 13 and y <= 26:
                        col = ibushi[2]
                    else:
                        col = ibushi[1]
                    # Subtle diagonal rock fracture line
                    if x + y == 29 and 8 <= x <= 12:
                        col = ibushi[2]
                left_rock[(x, y)] = col
    paint_outlined_layer(px, w, h, left_rock, ibushi[0])

    # 4. Right boulder half (offset 1px lower for natural fracture asymmetry)
    right_poly = [(17, 15), (18, 13), (23, 13), (25, 16), (25, 27), (21, 28), (17, 28)]
    right_top_poly = [(17, 15), (18, 13), (23, 13), (25, 16), (22, 18), (18, 18)]
    right_rock = {}
    for y in range(13, 29):
        for x in range(17, 26):
            if point_in_poly(x + 0.2, y + 0.2, right_poly):
                if point_in_poly(x + 0.2, y + 0.2, right_top_poly):
                    # Top plane catching top-left light along its fractured cleft rim
                    if x <= 19 and y <= 15:
                        col = ibushi[6]
                    elif x <= 22 and y <= 17:
                        col = ibushi[5]
                    else:
                        col = ibushi[4]
                else:
                    # Shaded front & right rock face
                    if y == 18 and x <= 21:
                        col = ibushi[5] if x <= 19 else ibushi[4]
                    elif x <= 20 and y <= 23:
                        col = ibushi[3]
                    elif x <= 22 and y <= 26:
                        col = ibushi[2]
                    else:
                        col = ibushi[1]
                    if x - y == -3 and 18 <= x <= 22:
                        col = ibushi[1]
                right_rock[(x, y)] = col
    paint_outlined_layer(px, w, h, right_rock, ibushi[0])

    # 5. Upright strap leaves wedged tightly inside the cleft & rising straight above
    strap_specs = [
        # Back-left upright strap
        ([(14.2, 20.0), (13.2, 11.5), (12.4, 4.5)], 0.15),
        # Back-right upright strap
        ([(16.6, 20.5), (17.8, 12.0), (18.8, 4.5)], -0.10),
        # Tallest center upright strap
        ([(15.2, 22.0), (14.8, 11.5), (14.6, 3.0)], 0.25),
        # Mid-right upright strap
        ([(16.0, 23.0), (16.4, 12.5), (16.8, 3.5)], 0.05),
        # Shorter foreground strap wedged deep in the lower cleft
        ([(15.4, 25.0), (14.8, 17.0), (13.6, 9.5)], 0.30),
    ]

    for pts, bias in strap_specs:
        sampled = sample_polyline(pts, steps_per_seg=14)
        leaf_map = {}
        total = len(sampled) - 1
        for idx, (sx, sy) in enumerate(sampled):
            t = idx / max(1, total)
            # Linear ribbon/strap width (~2px blade tapering cleanly at very tip)
            hw = 0.85 if t < 0.82 else 0.85 * (1.0 - (t - 0.82) / 0.22)
            for y in range(max(2, int(sy - 2)), min(h - 2, int(sy + 3))):
                for x in range(max(2, int(sx - 2)), min(w - 2, int(sx + 3))):
                    if math.hypot(x - sx, y - sy) <= hw:
                        # Shade strap blade: brighter on upper tip & left edge, darker deep in cleft
                        cleft_shade = -0.35 if y >= 17 else (0.20 if y <= 8 else 0.0)
                        side_shade = 0.18 if x <= sx else -0.15
                        sc = bias + cleft_shade + side_shade
                        if sc > 0.35:
                            col = green[5] if y <= 5 else green[4]
                        elif sc > 0.05:
                            col = green[3]
                        elif sc > -0.25:
                            col = green[2]
                        else:
                            col = green[1]
                        leaf_map[(x, y)] = col
        paint_outlined_layer(px, w, h, leaf_map, green[0])

    # Pinch the lower rock cheeks tightly against the wedged strap leaf bases
    for rx_p, ry_p, rcol in [
        (14, 20, ibushi[2]), (14, 21, ibushi[2]), (14, 22, ibushi[1]), (14, 23, ibushi[1]), (14, 24, ibushi[0]),
        (17, 21, ibushi[3]), (17, 22, ibushi[2]), (17, 23, ibushi[2]), (17, 24, ibushi[1]), (17, 25, ibushi[0]),
    ]:
        pset(px, w, h, rx_p, ry_p, rcol)

    # 6. Two curved stems arching out of the cleft and spilling over opposite sides of the stone
    left_stem_pts = [(14.0, 14.0), (12.8, 9.0), (10.8, 5.2), (8.0, 3.2), (4.8, 4.4), (2.8, 7.5), (2.2, 11.5), (2.2, 15.2), (3.5, 16.8)]
    right_stem_pts = [(17.0, 14.8), (18.2, 9.8), (20.2, 6.0), (23.0, 4.0), (26.2, 5.2), (28.2, 8.2), (28.8, 12.2), (28.8, 16.0), (27.5, 17.8)]

    for stem_pts, is_left in [(left_stem_pts, True), (right_stem_pts, False)]:
        sampled = sample_polyline(stem_pts, steps_per_seg=10)
        stem_map = {}
        for sx, sy in sampled:
            ix, iy = int(round(sx)), int(round(sy))
            ix = max(2, min(w - 3, ix))
            iy = max(2, min(h - 3, iy))
            col = green[4] if (iy <= 7 and is_left) else (green[3] if iy <= 11 else green[2])
            stem_map[(ix, iy)] = col
        # Add short pedicels connecting arch to each bell's calyx
        if is_left:
            for px_p, py_p in [(8, 4), (4, 10), (5, 10), (4, 16)]:
                stem_map[(px_p, py_p)] = green[3]
        else:
            for px_p, py_p in [(23, 5), (27, 11), (26, 11), (27, 17)]:
                stem_map[(px_p, py_p)] = green[2]
        paint_outlined_layer(px, w, h, stem_map, green[0])

    # Subtle cast shadows on boulder shoulders directly under spilling bells
    for sx, sy in [(7, 17), (8, 17), (7, 23), (23, 18), (24, 18), (24, 24)]:
        if px[sx, sy][3] == 255:
            pset(px, w, h, sx, sy, ibushi[1])

    # 7. Six chunky blue bells (3 spilling down left side, 3 spilling down right side)
    for cx_b, top_y in [
        (8, 4), (5, 11), (4, 17),     # Left cascading bells
        (23, 5), (26, 12), (27, 18),  # Right cascading bells
    ]:
        stamp_chunky_bluebell(px, w, h, cx_b, top_y)

    return img


def validate_sprite(name, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{name}: non-binary alpha {a} at pixel {idx}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(f"{name}: RGB {(r, g, b)} at pixel {idx} not in locked palette")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-split-horse-chestnut", (32, 16), draw_split_horse_chestnut()),
        ("fa-wild-mistletoe-fork", (32, 32), draw_wild_mistletoe_fork()),
        ("fa-bluebell-boulder", (32, 32), draw_bluebell_boulder()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()