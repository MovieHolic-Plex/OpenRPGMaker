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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def is_boundary_4(pixel_set, x, y):
    return (
        (x - 1, y) not in pixel_set
        or (x + 1, y) not in pixel_set
        or (x, y - 1) not in pixel_set
        or (x, y + 1) not in pixel_set
    )


def project_to_polyline(px, py, pts):
    best_dist = 1e9
    best_s = 0.0
    best_v = 0.0
    best_hw = 1.0
    cum = 0.0
    for i in range(len(pts) - 1):
        x0, y0, hw0 = pts[i]
        x1, y1, hw1 = pts[i + 1]
        dx = x1 - x0
        dy = y1 - y0
        seg_len_sq = dx * dx + dy * dy
        seg_len = math.sqrt(seg_len_sq)
        if seg_len < 1e-6:
            continue
        t = ((px - x0) * dx + (py - y0) * dy) / seg_len_sq
        t = max(0.0, min(1.0, t))
        qx = x0 + t * dx
        qy = y0 + t * dy
        dist = math.hypot(px - qx, py - qy)
        if dist < best_dist:
            best_dist = dist
            best_s = cum + t * seg_len
            best_hw = hw0 + t * (hw1 - hw0)
            nx = -dy / seg_len
            ny = dx / seg_len
            best_v = ((px - qx) * nx + (py - qy) * ny) / max(0.5, best_hw)
        cum += seg_len
    return best_dist, best_s, best_v, best_hw


def draw_wool_ball(img, cx, cy, rx, ry):
    red = PAL["red"]
    ball_pixels = set()
    for y in range(32):
        for x in range(32):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            angle = math.atan2(dy, dx)
            plump = 1.0 + 0.03 * math.cos(7 * angle)
            if dx * dx + dy * dy <= plump * plump:
                ball_pixels.add((x, y))

    for x, y in ball_pixels:
        if is_boundary_4(ball_pixels, x, y):
            put(img, x, y, red[0])
            continue
        nx = (x - cx) / rx
        ny = (y - cy) / ry
        nz = math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx + ny * ny)))
        lit = -0.55 * nx - 0.58 * ny + 0.60 * nz

        if lit > 0.70:
            shade = 4
        elif lit > 0.36:
            shade = 3
        elif lit > 0.04:
            shade = 2
        else:
            shade = 1

        # Crossing curved yarn bundle grooves & lit strands
        if nx + 0.55 * ny < 0.08:
            u = (x - cx) * 0.78 - (y - cy) * 0.85
        else:
            u = (x - cx) * 0.85 + (y - cy) * 0.78
        phase = u % 2.7
        if phase < 0.72:
            shade = max(1, shade - 1)
        elif phase < 1.55 and lit > 0.44:
            shade = min(5, shade + 1)

        put(img, x, y, red[shade])


def draw_scarf_segment(img, pts, s_offset, is_floor_pool=False):
    cream = PAL["cream"]
    red = PAL["red"]
    seg_pixels = {}
    for y in range(32):
        for x in range(32):
            dist, s, v, hw = project_to_polyline(x, y, pts)
            if dist <= hw:
                seg_pixels[(x, y)] = (s + s_offset, v)

    pset = set(seg_pixels.keys())
    for (x, y), (s, v) in seg_pixels.items():
        # Repeating cream-striped pattern knitted from the red wool
        is_cream = (int(round(s)) % 4) in (0, 1)
        ramp = cream if is_cream else red

        if is_boundary_4(pset, x, y):
            put(img, x, y, ramp[0])
            continue

        stitch = ((x + y) % 2) == 0
        if is_floor_pool:
            # Top plane of pooled floor folds lit from top-left
            if v > 0.15:
                shade = 6 if (is_cream and stitch) else (5 if is_cream else 4)
            elif v > -0.35:
                shade = 5 if is_cream else (4 if stitch else 3)
            else:
                shade = 3 if is_cream else 2
            if x > 22:
                shade = max(2 if is_cream else 1, shade - 1)
        else:
            # Pouring up over front rim (y=14..17) then hanging down front face
            if y <= 17:
                shade = 6 if (is_cream and v > -0.2) else (5 if is_cream else 4)
                if not is_cream and v > 0.1 and stitch:
                    shade = 5
            elif y <= 22:
                if v > 0.25:
                    shade = 5 if is_cream else 4
                elif v > -0.25:
                    shade = (5 if stitch else 4) if is_cream else (4 if stitch else 3)
                else:
                    shade = 3 if is_cream else 2
            else:
                shade = 4 if is_cream else 3
                if v < -0.15:
                    shade = 2 if is_cream else 1

        put(img, x, y, ramp[shade])


def build_scarf_knitting_basket():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cedar = PAL["cedar"]
    pavement = PAL["pavement"]
    cream = PAL["cream"]

    # 1. Soft opaque contact shadow under basket and pooled scarf
    for y in range(19, 31):
        for x in range(2, 31):
            db = ((x - 14.5) / 10.6) ** 2 + ((y - 22.8) / 4.2) ** 2
            ds1 = ((x - 16.0) / 6.2) ** 2 + ((y - 27.2) / 2.6) ** 2
            ds2 = ((x - 23.2) / 6.2) ** 2 + ((y - 27.6) / 2.5) ** 2
            d = min(db, ds1, ds2)
            if d <= 1.0:
                put(img, x, y, pavement[0] if d < 0.72 else pavement[1])

    # 2. Willow basket dark interior & back braided rim
    for y in range(7, 19):
        for x in range(2, 28):
            di = ((x - 14.5) / 10.8) ** 2 + ((y - 13.0) / 4.1) ** 2
            if di <= 1.0:
                if y < 12 and (x + y) % 3 == 0:
                    put(img, x, y, cedar[2] if x < 14 else cedar[1])
                else:
                    put(img, x, y, cedar[1] if y < 13 else cedar[0])

    back_rim = set()
    for y in range(7, 14):
        for x in range(2, 28):
            do = ((x - 14.5) / 12.2) ** 2 + ((y - 13.0) / 5.0) ** 2
            di = ((x - 14.5) / 10.0) ** 2 + ((y - 13.0) / 3.5) ** 2
            if do <= 1.0 and di >= 1.0:
                back_rim.add((x, y))

    for x, y in back_rim:
        if is_boundary_4(back_rim, x, y) and y < 13:
            put(img, x, y, cedar[0])
        else:
            twist = (x + y) % 3 == 0
            if x < 14:
                put(img, x, y, cedar[3] if twist else cedar[5])
            else:
                put(img, x, y, cedar[2] if twist else cedar[4])

    # 3. Two oversized balls of red wool sitting inside the basket
    draw_wool_ball(img, 19.5, 10.4, 5.8, 5.6)
    draw_wool_ball(img, 10.2, 9.5, 6.4, 6.1)

    # 4. Low willow basket woven front wall
    front_wall = set()
    for step in range(1, 32):
        s = step / 31.0
        cy_s = 13.2 + 7.2 * s
        rx_s = 11.4 - 2.0 * s
        ry_s = 4.5 - 0.6 * s
        for y in range(13, 26):
            for x in range(2, 28):
                if ((x - 14.5) / rx_s) ** 2 + ((y - cy_s) / ry_s) ** 2 <= 1.0:
                    if ((x - 14.5) / 10.6) ** 2 + ((y - 13.0) / 3.9) ** 2 > 1.0:
                        front_wall.add((x, y))

    for x, y in front_wall:
        if is_boundary_4(front_wall, x, y):
            put(img, x, y, cedar[0])
            continue
        nx = (x - 14.5) / 11.2
        if nx < -0.35:
            shade = 4
        elif nx < 0.15:
            shade = 3
        elif nx < 0.55:
            shade = 2
        else:
            shade = 1

        band = (y - 13) % 2
        over = (((x + band * 2) // 2) % 2) == 0
        if over:
            shade = min(5, shade + 1)
        else:
            shade = max(1, shade - 1)
        put(img, x, y, cedar[shade])

    # Small braided willow side handles
    for hy in range(11, 16):
        put(img, 2, hy, cedar[0])
        put(img, 27, hy, cedar[0])
    put(img, 3, 11, cedar[0])
    put(img, 3, 15, cedar[0])
    put(img, 3, 12, cedar[5])
    put(img, 3, 13, cedar[4])
    put(img, 3, 14, cedar[3])
    put(img, 26, 11, cedar[0])
    put(img, 26, 15, cedar[0])
    put(img, 26, 12, cedar[3])
    put(img, 26, 13, cedar[2])
    put(img, 26, 14, cedar[1])

    # 5. Front braided willow rim tucking wool balls cleanly into the basket
    front_rim = set()
    for y in range(13, 19):
        for x in range(2, 28):
            do = ((x - 14.5) / 12.2) ** 2 + ((y - 13.0) / 5.1) ** 2
            di = ((x - 14.5) / 10.1) ** 2 + ((y - 13.0) / 3.5) ** 2
            if do <= 1.0 and di >= 1.0:
                front_rim.add((x, y))

    full_rim = back_rim | front_rim
    for x, y in front_rim:
        if is_boundary_4(full_rim, x, y):
            put(img, x, y, cedar[0])
        else:
            twist = (x - y) % 3 == 0
            if x < 11:
                put(img, x, y, cedar[4] if twist else cedar[6])
            elif x < 19:
                put(img, x, y, cedar[3] if twist else cedar[5])
            else:
                put(img, x, y, cedar[1] if twist else cedar[3])

    # 6. Cream-striped scarf pooling on floor + pouring over front rim
    floor_pool_pts = [
        (12.2, 25.4, 2.7),
        (17.5, 27.3, 3.0),
        (23.5, 27.2, 2.8),
        (26.2, 26.6, 2.4),
    ]
    draw_scarf_segment(img, floor_pool_pts, s_offset=13.0, is_floor_pool=True)

    # Knit cream fringe tassels at pooled end on floor
    for ty, shade in ((25, 5), (27, 4), (29, 3)):
        put(img, 28, ty, cream[shade])
        put(img, 29, ty, cream[0])
        put(img, 28, ty - 1 if ty == 25 else ty, cream[shade])
    put(img, 28, 24, cream[0])
    put(img, 28, 26, cream[0])
    put(img, 28, 28, cream[0])
    put(img, 28, 30, pavement[0])

    # Cast shadow of hanging scarf onto willow basket front wall
    for sy in range(18, 24):
        if (19, sy) in front_wall:
            put(img, 19, sy, cedar[0])
        if (20, sy) in front_wall:
            put(img, 20, sy, cedar[1])

    upper_cascade_pts = [
        (14.6, 13.8, 2.7),
        (15.4, 16.5, 3.0),
        (15.8, 20.5, 3.0),
        (13.8, 24.8, 2.9),
    ]
    draw_scarf_segment(img, upper_cascade_pts, s_offset=0.5, is_floor_pool=False)

    return img


def draw_snowflake_cookie(img, cx, cy):
    cha = PAL["cha"]
    white = PAL["white"]
    coolwhite = PAL["coolwhite"]

    cmap = {
        "O": cha[1],
        "S": cha[3],
        "s": cha[2],
        "G": cha[6],
        "B": cha[5],
        "b": cha[4],
        "W": white[6],
        "w": white[5],
        "i": coolwhite[4],
    }

    # 11x9 broad scalloped golden biscuit with crisp 8-spoke white icing snowflake
    template = [
        "....OOO....",  # dy = -4
        "..OOGWGOO..",  # dy = -3
        ".OGWGWBiBO.",  # dy = -2
        "OGBBWWiBBbO",  # dy = -1
        "OGWWWWWiibO",  # dy =  0
        "OBBBwWiBbbO",  # dy = +1
        ".OBwBWbibO.",  # dy = +2
        "..OSSSssO..",  # dy = +3
        "...OOOOO...",  # dy = +4
    ]

    for r_idx, row in enumerate(template):
        dy = r_idx - 4
        for c_idx, ch in enumerate(row):
            if ch == ".":
                continue
            dx = c_idx - 5
            put(img, cx + dx, cy + dy, cmap[ch])


def build_snowflake_cookie_tin():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    steel = PAL["steel"]
    blue = PAL["blue"]
    tile = PAL["tile"]
    pavement = PAL["pavement"]
    cha = PAL["cha"]

    # 1. Contact shadow beneath open biscuit tin
    for y in range(20, 31):
        for x in range(3, 29):
            d = ((x - 16.0) / 12.4) ** 2 + ((y - 25.0) / 4.8) ** 2
            if d <= 1.0:
                put(img, x, y, pavement[0] if d < 0.75 else pavement[1])

    # 2. Scalloped silver lid propped upright behind the open tin
    lid_pixels = {}
    for y in range(1, 18):
        for x in range(3, 29):
            dx = (x - 16.0) / 11.2
            dy = (y - 9.5) / 7.5
            r = math.hypot(dx, dy)
            theta = math.atan2(dy, dx)
            scallop_max = 1.0 + 0.115 * math.cos(14 * (theta + math.pi / 2.0))
            if r <= scallop_max:
                lid_pixels[(x, y)] = (r, dx, dy)

    lid_set = set(lid_pixels.keys())
    for (x, y), (r, dx, dy) in lid_pixels.items():
        if is_boundary_4(lid_set, x, y):
            put(img, x, y, steel[0])
            continue

        if r > 0.74:
            # Scalloped outer bevel flange
            if dx + dy < -0.15:
                shade = 6
            elif dx + dy < 0.35:
                shade = 5
            else:
                shade = 3
        elif r > 0.64:
            # Stamped inner circular groove
            shade = 2 if (dx + dy < 0.0) else 5
        else:
            # Brushed silver center disc with diagonal metallic reflections
            shade = 5 if (dx + 0.5 * dy < 0.1) else 4
            diag = x + y - 22
            if -3 <= diag <= -1 or diag == 2:
                shade = 6
            if y >= 11:
                shade = max(2, shade - 1)

        put(img, x, y, steel[shade])

    # 3. Open blue biscuit tin body, lined cavity, and back rolled rim
    tin_wall = set()
    for step in range(0, 25):
        s = step / 24.0
        cy_s = 18.2 + 5.4 * s
        rx_s = 12.3 - 0.3 * s
        ry_s = 5.6 - 0.3 * s
        for y in range(18, 30):
            for x in range(3, 29):
                if ((x - 16.0) / rx_s) ** 2 + ((y - cy_s) / ry_s) ** 2 <= 1.0:
                    tin_wall.add((x, y))

    # Precompute bottom y per column for decorative embossed winter trim
    col_max_y = {}
    for x, y in tin_wall:
        if x not in col_max_y or y > col_max_y[x]:
            col_max_y[x] = y

    for x, y in tin_wall:
        if is_boundary_4(tin_wall, x, y) and y >= 19:
            put(img, x, y, blue[0])
            continue
        nx = (x - 16.0) / 12.0
        if nx < -0.82:
            shade = 3
        elif nx < -0.42:
            shade = 5 if x in (7, 8) else 4
        elif nx < 0.22:
            shade = 3
        elif nx < 0.62:
            shade = 2
        else:
            shade = 1

        dy_bot = col_max_y[x] - y
        if dy_bot == 2:
            shade = min(5, shade + 1)
        elif dy_bot == 4 and (x - 6) % 4 == 0:
            shade = min(5, shade + 2)

        put(img, x, y, blue[shade])

    # Dark fluted interior cavity of the biscuit tin
    for y in range(12, 24):
        for x in range(4, 28):
            di = ((x - 16.0) / 11.4) ** 2 + ((y - 18.2) / 4.8) ** 2
            if di <= 1.0:
                if y <= 17 and x <= 19:
                    put(img, x, y, tile[2] if (x % 2 == 0) else tile[1])
                else:
                    put(img, x, y, blue[1] if x < 12 else blue[0])

    # Rolled rim (full set for clean boundary checks; draw back half first)
    full_rim = set()
    for y in range(12, 25):
        for x in range(3, 29):
            do = ((x - 16.0) / 12.5) ** 2 + ((y - 18.2) / 5.8) ** 2
            di = ((x - 16.0) / 11.2) ** 2 + ((y - 18.2) / 4.6) ** 2
            if do <= 1.0 and di >= 1.0:
                full_rim.add((x, y))

    for x, y in full_rim:
        if y <= 19:
            if is_boundary_4(full_rim, x, y):
                put(img, x, y, blue[0])
            elif x < 15:
                put(img, x, y, blue[5])
            elif x < 22:
                put(img, x, y, blue[4])
            else:
                put(img, x, y, blue[3])

    # 4. Three broad snowflake cookies nestled inside the open tin
    draw_snowflake_cookie(img, 10, 16)
    draw_snowflake_cookie(img, 22, 16)

    # Subtle ambient overlap shadow behind front-center cookie
    for sx in range(11, 22):
        if sx in (11, 12, 13, 19, 20, 21):
            put(img, sx, 16, cha[0])

    draw_snowflake_cookie(img, 16, 19)

    # 5. Front rolled lip of the blue tin cradling the cookies inside
    for x, y in full_rim:
        if y >= 19:
            if is_boundary_4(full_rim, x, y):
                put(img, x, y, blue[0])
            elif x < 12:
                put(img, x, y, blue[5])
            elif x < 21:
                put(img, x, y, blue[4])
            else:
                put(img, x, y, blue[2])

    return img


def build_winter_earmuffs():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    red = PAL["red"]
    cream = PAL["cream"]
    coolwhite = PAL["coolwhite"]
    pavement = PAL["pavement"]

    cmap = {
        "R": red[0],
        "5": red[5],
        "4": red[4],
        "3": red[3],
        "2": red[2],
        "1": red[1],
        "C": cream[0],
        "6": cream[6],
        "f": cream[5],
        "e": cream[4],
        "d": cream[3],
        "c": cream[2],
        "b": cream[1],
        "S": coolwhite[0],
        "s": coolwhite[1],
        "m": coolwhite[2],
        "n": coolwhite[3],
        "w": coolwhite[4],
        "W": coolwhite[5],
        "p": pavement[1],
    }

    # Exact 32x16 3/4 view: curved red headband with wide open gap under crest,
    # two thick plush ivory fur pads resting together in a soft snow drift.
    grid = [
        "...........RRRRRRRRRR...........",  # y = 0
        "........RRR5555544443RRR........",  # y = 1
        "......RR5543333332222432RR......",  # y = 2
        ".....R543RRRRRRRRRRRRRR321R.....",  # y = 3
        "....R543R..............R321R....",  # y = 4
        "....R43R................R21R....",  # y = 5
        "....R42R................R21R....",  # y = 6
        "....R32RCCCCCC....CCCCCCR21R....",  # y = 7
        "....R32C666fffC..CfffeefC21R....",  # y = 8
        ".....RRC6fffeefCCfffeefdCRR.....",  # y = 9
        "...SSSCf6efeefdbCefeefddcCSSS...",  # y = 10
        "..SWwwCeededcdcCCdedcdccbCwnmS..",  # y = 11
        ".SWWwsCdedcdccbCbdcdccbbbCswnmS.",  # y = 12
        ".SWWwwsCccWWcbbCsWccwwbbCswwnmS.",  # y = 13
        "..SwwWnnsWWWWnnsmWWwnnmssnnmmS..",  # y = 14
        "...SSSSpppppppSSSSpppppppSSSS...",  # y = 15
    ]

    draw = ImageDraw.Draw(img)
    for y, row in enumerate(grid):
        if len(row) != 32:
            raise ValueError(f"Row {y} length {len(row)} != 32")
        for x, ch in enumerate(row):
            if ch != ".":
                draw.point((x, y), fill=cmap[ch])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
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
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-scarf-knitting-basket", (32, 32), build_scarf_knitting_basket()),
        ("fa-snowflake-cookie-tin", (32, 32), build_snowflake_cookie_tin()),
        ("fa-winter-earmuffs", (32, 16), build_winter_earmuffs()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()