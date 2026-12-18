import math
import os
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


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img, y, x1, x2, color):
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def draw_onion_skin(img, p0, p1, p2, w0, bright_tier=1):
    w, h = img.size
    mask = [[False] * w for _ in range(h)]
    meta = {}

    steps = 160
    prev_px, prev_py = None, None
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        cx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        cy = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]

        tx = 2 * mt * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
        ty = 2 * mt * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
        tlen = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / tlen, tx / tlen
        if nx < 0:
            nx, ny = -nx, -ny

        swell = math.sin(min(1.0, t * 1.15) * math.pi * 0.85) * 0.45 + (1.0 - t) * 0.75
        hw = max(0.0, w0 * swell * ((1.0 - t) ** 0.55))

        if hw < 0.55:
            px, py = int(round(cx)), int(round(cy))
            if 0 <= px < w and 0 <= py < h:
                mask[py][px] = True
                meta[(px, py)] = (0.0, t)
            if prev_px is not None and (abs(px - prev_px) + abs(py - prev_py) == 2):
                mx, my = prev_px, py
                if 0 <= mx < w and 0 <= my < h:
                    mask[my][mx] = True
                    meta.setdefault((mx, my), (0.0, t))
            prev_px, prev_py = px, py
        else:
            r_bound = int(math.ceil(hw + 1.0))
            icx, icy = int(round(cx)), int(round(cy))
            for py in range(max(0, icy - r_bound), min(h, icy + r_bound + 1)):
                for px in range(max(0, icx - r_bound), min(w, icx + r_bound + 1)):
                    dx, dy = px - cx, py - cy
                    along = (dx * tx + dy * ty) / tlen
                    across = dx * nx + dy * ny
                    if abs(along) <= 0.85 and abs(across) <= hw:
                        mask[py][px] = True
                        u = across / max(0.5, hw)
                        if (px, py) not in meta or t > meta[(px, py)][1]:
                            meta[(px, py)] = (u, t)
            prev_px, prev_py = icx, icy

    tip_x, tip_y = int(round(p2[0])), int(round(p2[1]))
    if 0 <= tip_x < w and 0 <= tip_y < h:
        mask[tip_y][tip_x] = True
        meta[(tip_x, tip_y)] = (-0.3, 1.0)

    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            is_edge = False
            left_open = (x == 0) or (not mask[y][x - 1])
            top_open = (y == 0) or (not mask[y - 1][x])
            right_open = (x == w - 1) or (not mask[y][x + 1])
            bot_open = (y == h - 1) or (not mask[y + 1][x])
            if left_open or top_open or right_open or bot_open:
                is_edge = True

            u, t = meta.get((x, y), (0.0, 0.5))
            if (x == tip_x and y == tip_y):
                put(img, x, y, PAL["orange"][0] if bright_tier == 0 else PAL["orange"][1])
                continue

            if is_edge:
                if t > 0.88 and (left_open or top_open) and bright_tier > 0:
                    put(img, x, y, PAL["orange"][2])
                elif (left_open or top_open) and not right_open and not bot_open:
                    put(img, x, y, PAL["orange"][1] if bright_tier > 0 else PAL["brick"][1])
                else:
                    put(img, x, y, PAL["orange"][0] if bright_tier > 0 else PAL["brick"][0])
            else:
                light = -u * 0.65 + (t - 0.3) * 0.45
                rib = abs((u + 1.0) * 2.5 - round((u + 1.0) * 2.5)) < 0.16
                if bright_tier == 0:
                    if light > 0.35:
                        col = PAL["orange"][3]
                    elif light > 0.0:
                        col = PAL["brick"][4] if rib else PAL["orange"][2]
                    elif light > -0.35:
                        col = PAL["brick"][2]
                    else:
                        col = PAL["orange"][1]
                else:
                    if light > 0.52 and t > 0.55:
                        col = PAL["orange"][5]
                    elif light > 0.25:
                        col = PAL["orange"][4]
                    elif light > -0.1:
                        col = PAL["brick"][5] if rib else PAL["orange"][3]
                    elif light > -0.4:
                        col = PAL["orange"][2]
                    else:
                        col = PAL["brick"][2]
                put(img, x, y, col)


def build_dyers_onion_sack():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Soft opaque ground contact shadow
    hspan(img, 30, 7, 24, PAL["pavement"][0])
    hspan(img, 30, 9, 22, PAL["ink"][0])
    hspan(img, 29, 5, 26, PAL["pavement"][0])
    hspan(img, 29, 7, 24, PAL["ink"][0])
    hspan(img, 28, 4, 27, PAL["pavement"][0])

    # Back rim and dark open mouth interior
    for y in range(8, 16):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.2
            dy = (y - 12.0) / 3.6
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d > 0.76 and y <= 13:
                    col = PAL["yellow"][0] if y == 8 or x in (5, 26) else PAL["yellow"][2]
                    if x < 14 and d < 0.92:
                        col = PAL["yellow"][3]
                    put(img, x, y, col)
                else:
                    put(img, x, y, PAL["darkwood"][1] if y < 12 else PAL["wood"][1])

    # Fan of broad copper-colored onion skins curling to points above the rim
    # Back tier skins
    draw_onion_skin(img, (9.5, 14.5), (6.0, 9.5), (3.0, 7.0), 2.7, bright_tier=0)
    draw_onion_skin(img, (21.5, 14.5), (25.0, 9.5), (28.0, 7.0), 2.7, bright_tier=0)
    draw_onion_skin(img, (12.5, 14.0), (10.5, 6.5), (8.0, 3.0), 3.1, bright_tier=0)
    draw_onion_skin(img, (18.5, 14.0), (20.5, 6.5), (23.0, 3.0), 3.1, bright_tier=0)

    # Front tier broad skins
    draw_onion_skin(img, (11.0, 15.5), (8.8, 9.2), (6.0, 5.0), 3.3, bright_tier=1)
    draw_onion_skin(img, (20.0, 15.5), (22.2, 9.2), (25.0, 5.0), 3.3, bright_tier=1)
    draw_onion_skin(img, (15.5, 16.0), (14.8, 7.0), (17.0, 2.0), 3.8, bright_tier=1)

    # Extra crisp copper highlight glints near upper curls
    put(img, 15, 5, PAL["orange"][5])
    put(img, 15, 6, PAL["orange"][4])
    put(img, 9, 7, PAL["orange"][4])
    put(img, 21, 7, PAL["orange"][3])

    # Ochre sack body contours below the rolled front cuff
    body_spans = {
        14: (5, 26),
        15: (5, 26),
        16: (5, 26),
        17: (5, 26),
        18: (5, 26),
        19: (5, 26),
        20: (4, 27),
        21: (4, 27),
        22: (4, 27),
        23: (4, 27),
        24: (4, 27),
        25: (4, 27),
        26: (4, 27),
        27: (4, 27),
        28: (5, 26),
        29: (8, 23),
    }

    def cuff_top_y(x):
        dx = (x - 15.5) / 10.5
        return int(round(15.2 - 3.2 * dx * dx))

    for y in range(15, 30):
        x_left, x_right = body_spans[y]
        for x in range(x_left, x_right + 1):
            ct = cuff_top_y(x)
            cb = ct + 3
            if y <= cb:
                continue

            is_outline = (
                x == x_left
                or x == x_right
                or y == 29
                or (y == 28 and (x < 8 or x > 23))
                or (y == 20 and x in (4, 27))
                or (y == 27 and x in (4, 27))
            )
            if is_outline:
                put(img, x, y, PAL["yellow"][0] if (x < 16 and y < 27) else PAL["straw"][0])
                continue

            # Cast shadow directly beneath rolled front cuff
            if y == cb + 1:
                put(img, x, y, PAL["yellow"][0] if x >= 18 else PAL["yellow"][1])
                continue
            if y == cb + 2 and 9 <= x <= 23:
                put(img, x, y, PAL["yellow"][1] if x >= 15 else PAL["yellow"][2])
                continue

            nx = (x - 15.5) / 11.5
            ny = (y - 22.0) / 7.5
            lit = -nx * 0.68 - ny * 0.42

            # Diagonal sack folds and woven texture
            fold1 = (x + y == 31 and 19 <= y <= 25)
            fold2 = (y - x == 9 and 19 <= y <= 25)
            fold3 = (x + y == 42 and 20 <= y <= 26)
            weave = ((x + y) % 2 == 0) and ((x * 3 + y * 5) % 7 == 0)

            if fold1 or fold3:
                col = PAL["yellow"][1] if nx > 0 else PAL["yellow"][2]
            elif fold2:
                col = PAL["yellow"][2]
            elif lit > 0.36:
                col = PAL["yellow"][3] if weave else PAL["yellow"][4]
            elif lit > 0.02:
                col = PAL["straw"][3] if weave else PAL["yellow"][3]
            elif lit > -0.34:
                col = PAL["straw"][2] if weave else PAL["yellow"][2]
            else:
                col = PAL["straw"][1] if lit < -0.56 else PAL["yellow"][1]
            put(img, x, y, col)

    # Bottom corner sack "ears" detail
    put(img, 4, 28, PAL["yellow"][0])
    put(img, 5, 27, PAL["yellow"][2])
    put(img, 27, 28, PAL["straw"][0])
    put(img, 26, 27, PAL["straw"][1])

    # Plump front cuff rolled low across x = 5..26
    for x in range(5, 27):
        ct = cuff_top_y(x)
        cb = ct + 3
        nx = (x - 15.5) / 10.5
        crease = x in (9, 14, 19, 23)

        for y in range(ct, cb + 1):
            if x in (5, 26):
                put(img, x, y, PAL["yellow"][0] if x == 5 else PAL["straw"][0])
                continue
            if y == ct:
                put(img, x, y, PAL["yellow"][0])
            elif y == ct + 1:
                if crease:
                    col = PAL["yellow"][2] if nx < 0.2 else PAL["yellow"][1]
                elif nx < -0.15:
                    col = PAL["cream"][4] if -0.55 < nx < -0.25 else PAL["yellow"][4]
                elif nx < 0.35:
                    col = PAL["yellow"][4]
                elif nx < 0.7:
                    col = PAL["yellow"][3]
                else:
                    col = PAL["yellow"][2]
                put(img, x, y, col)
            elif y == ct + 2:
                if crease and x != 14:
                    col = PAL["yellow"][1]
                elif nx < 0.0:
                    col = PAL["yellow"][3]
                elif nx < 0.48:
                    col = PAL["yellow"][2]
                else:
                    col = PAL["yellow"][1]
                put(img, x, y, col)
            else:
                put(img, x, y, PAL["yellow"][0] if nx < 0.2 else PAL["straw"][0])

    return img


def draw_squat_flask(img, fx, fy, ramp_name):
    ramp = PAL[ramp_name]
    out_col = PAL["maple"][0] if ramp_name == "red" else ramp[0]

    # Squat wide bulbous belly (12px wide, 8px tall)
    rx, ry = 5.6, 3.8
    belly = set()
    for y in range(int(fy - 5), int(fy + 6)):
        for x in range(int(fx - 7), int(fx + 8)):
            dx = (x - fx) / rx
            dy = (y - fy) / ry
            # Slightly flatter bottom and broad high shoulders
            if dy < 0:
                d = dx * dx + (dy * 1.05) ** 2
            else:
                d = (dx * 1.04) ** 2 + (dy * 1.08) ** 2
            if d <= 1.0:
                belly.add((x, y))

    for (x, y) in belly:
        is_edge = (
            (x - 1, y) not in belly
            or (x + 1, y) not in belly
            or (x, y - 1) not in belly
            or (x, y + 1) not in belly
        )
        dx = (x - fx) / rx
        dy = (y - fy) / ry

        if is_edge:
            if dy < -0.55:
                put(img, x, y, PAL["glass"][1])
            else:
                put(img, x, y, out_col)
            continue

        # Upper empty glass dome vs colored potion fill
        if dy < -0.52:
            put(img, x, y, PAL["coolwhite"][3] if dx < 0 else PAL["glass"][4])
        elif -0.52 <= dy < -0.26:
            # Bright liquid meniscus across the squat shoulders
            put(img, x, y, ramp[5] if dx < 0.35 else ramp[4])
        else:
            lit = -dx * 0.65 - dy * 0.45
            if lit > 0.35:
                col = ramp[4]
            elif lit > 0.0:
                col = ramp[3]
            elif lit > -0.35:
                col = ramp[2]
            else:
                col = PAL["orange"][2] if ramp_name == "yellow" and lit > -0.55 else ramp[1]
            put(img, x, y, col)

    # Crisp glass specular highlight on top-left shoulder
    sx = int(round(fx - 3.0))
    sy = int(round(fy - 1.5))
    put(img, sx, sy, PAL["white"][6])
    put(img, sx + 1, sy - 1, PAL["white"][6])
    put(img, sx, sy + 1, PAL["coolwhite"][4])

    # Short narrow glass neck, flared lip, and cork stopper
    ix = int(math.floor(fx - 1.5))
    ny = int(round(fy - 4.0))
    ly = ny - 1

    # Neck (4px wide)
    put(img, ix, ny, PAL["glass"][1])
    put(img, ix + 1, ny, PAL["coolwhite"][4])
    put(img, ix + 2, ny, PAL["glass"][5])
    put(img, ix + 3, ny, PAL["glass"][1])

    # Flared glass lip (6px wide)
    put(img, ix - 1, ly, PAL["glass"][1])
    put(img, ix, ly, PAL["white"][6])
    put(img, ix + 1, ly, PAL["coolwhite"][4])
    put(img, ix + 2, ly, PAL["coolwhite"][3])
    put(img, ix + 3, ly, PAL["glass"][4])
    put(img, ix + 4, ly, PAL["glass"][1])

    # Cork stopper (4px wide, 2px tall)
    for cy_off, cols in [
        (ly - 1, [PAL["cedar"][0], PAL["cedar"][4], PAL["cedar"][2], PAL["cedar"][0]]),
        (ly - 2, [PAL["cedar"][1], PAL["cedar"][5], PAL["cedar"][4], PAL["cedar"][1]]),
    ]:
        for k, col in enumerate(cols):
            put(img, ix + k, cy_off, col)


def build_potion_sample_carousel():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    cx, cy = 15.5, 18.0
    rx, ry = 11.5, 6.5

    # Soft ground contact shadow beneath pedestal and turntable overhang
    for y in range(26, 31):
        for x in range(4, 28):
            dx = (x - 15.5) / 11.2
            dy = (y - 26.8) / 3.6
            d = dx * dx + dy * dy
            if d <= 1.0:
                put(img, x, y, PAL["ink"][0] if d < 0.68 else PAL["pavement"][0])

    # Low wooden carousel pedestal foot beneath center
    for y in range(27, 30):
        for x in range(10, 22):
            dx = (x - 15.5) / 5.6
            dy = (y - 27.5) / 2.0
            if dx * dx + dy * dy <= 1.0:
                if x in (10, 21) or y == 29:
                    put(img, x, y, PAL["wood"][0])
                elif x < 15:
                    put(img, x, y, PAL["wood"][3])
                else:
                    put(img, x, y, PAL["wood"][1])

    notches = [
        (15.5, 11.5, 5.0, 3.2),   # Back notch (Yellow flask)
        (6.8, 20.2, 4.8, 3.4),    # Front-left notch (Red flask)
        (24.2, 20.2, 4.8, 3.4),   # Front-right notch (Blue flask)
    ]

    def in_disk(x, u, s=1.0):
        return ((x - cx) / (rx * s)) ** 2 + ((u - cy) / (ry * s)) ** 2 <= 1.0

    def disk_r(x, u):
        return math.sqrt(((x - cx) / rx) ** 2 + ((u - cy) / ry) ** 2)

    def in_any_notch(x, u):
        for ncx, ncy, nrx, nry in notches:
            if ((x - ncx) / nrx) ** 2 + ((u - ncy) / nry) ** 2 < 1.0:
                return True
        return False

    def back_notch_split_u(x):
        ncx, ncy, nrx, nry = notches[0]
        rem = 1.0 - ((x - ncx) / nrx) ** 2
        if rem <= 0:
            return -1.0
        return ncy + nry * math.sqrt(rem)

    def render_turntable_pass(pass_mode):
        # Extrude layers from bottom (dy=4) up to top plane (dy=0)
        for dy in range(4, -1, -1):
            for u in range(10, 26):
                split_u = back_notch_split_u
                for x in range(3, 29):
                    su = split_u(x)
                    in_back_zone = (su > 0 and u <= su)
                    if pass_mode == "back_notch" and not in_back_zone:
                        continue
                    if pass_mode == "main" and in_back_zone:
                        continue

                    sy = u + dy
                    if dy == 4:
                        # Recessed lower wooden cradle ledge at bottom of turntable
                        if not in_disk(x, u, 0.96):
                            continue
                        r = disk_r(x, u)
                        if r > 0.87 or not in_disk(x, u + 1, 0.96):
                            col = PAL["wood"][0]
                        else:
                            col = PAL["darkwood"][1] if in_any_notch(x, u) else PAL["wood"][2]
                        put(img, x, sy, col)
                    elif dy in (1, 2, 3):
                        # Thick vertical wall of notched wooden disk + brass perimeter hoop
                        if not in_disk(x, u) or in_any_notch(x, u):
                            continue
                        r = disk_r(x, u)
                        nx = (x - cx) / rx
                        is_outer_rim = r >= 0.84
                        if is_outer_rim and dy in (1, 2):
                            # Brass perimeter rim band
                            if x in (4, 27) or (dy == 2 and not in_disk(x, u + 1)):
                                col = PAL["straw"][0]
                            elif nx < -0.25:
                                col = PAL["straw"][5] if dy == 1 else PAL["straw"][4]
                            elif nx < 0.25:
                                col = PAL["straw"][4] if dy == 1 else PAL["straw"][3]
                            elif nx < 0.65:
                                col = PAL["straw"][2]
                            else:
                                col = PAL["straw"][1]
                        else:
                            # Carved thick wood notch walls and lower wood edge
                            if not in_disk(x, u + 1) and dy == 3:
                                col = PAL["wood"][0]
                            elif nx < -0.1:
                                col = PAL["wood"][3] if dy < 3 else PAL["wood"][2]
                            else:
                                col = PAL["wood"][2] if dy < 3 else PAL["wood"][1]
                        put(img, x, sy, col)
                    else:
                        # Top plane (dy == 0)
                        if not in_disk(x, u) or in_any_notch(x, u):
                            continue
                        r = disk_r(x, u)
                        nx = (x - cx) / rx
                        ny = (u - cy) / ry

                        # Check if bordering a notch or outer edge
                        notch_border = (
                            in_any_notch(x - 1, u)
                            or in_any_notch(x + 1, u)
                            or in_any_notch(x, u - 1)
                            or in_any_notch(x, u + 1)
                        )
                        outer_edge = (
                            not in_disk(x - 1, u)
                            or not in_disk(x + 1, u)
                            or not in_disk(x, u - 1)
                            or not in_disk(x, u + 1)
                        )

                        if outer_edge:
                            col = PAL["straw"][0]
                        elif r >= 0.82:
                            # Gleaming top bevel of brass perimeter rim
                            lit = -nx * 0.6 - ny * 0.5
                            if lit > 0.35:
                                col = PAL["straw"][5]
                            elif lit > 0.0:
                                col = PAL["straw"][4]
                            elif lit > -0.35:
                                col = PAL["straw"][3]
                            else:
                                col = PAL["straw"][2]
                        elif notch_border:
                            col = PAL["wood"][1] if ny < 0 else PAL["wood"][2]
                        else:
                            # Thick wooden turntable deck with horizontal wood grain
                            lit = -nx * 0.45 - ny * 0.45
                            grain = (u % 3 == 0) and ((x + u) % 4 != 0)
                            if lit > 0.22:
                                col = PAL["wood"][4] if grain else PAL["wood"][6]
                            elif lit > -0.12:
                                col = PAL["wood"][3] if grain else PAL["wood"][5]
                            else:
                                col = PAL["wood"][3] if grain else PAL["wood"][4]
                        put(img, x, sy, col)

    # 1. Back notch socket interior
    render_turntable_pass("back_notch")

    # 2. Back squat flask (Yellow shoulders projecting beyond back brass rim)
    draw_squat_flask(img, 15.5, 9.5, "yellow")

    # 3. Main thick wooden turntable and brass perimeter rim
    render_turntable_pass("main")

    # 4. Central turned brass-and-wood carousel handle spindle
    hspan(img, 19, 14, 17, PAL["wood"][1])
    for sy, cols in [
        (18, [PAL["wood"][0], PAL["wood"][4], PAL["wood"][2], PAL["wood"][0]]),
        (17, [PAL["wood"][0], PAL["wood"][5], PAL["wood"][3], PAL["wood"][0]]),
        (16, [PAL["straw"][0], PAL["straw"][5], PAL["straw"][3], PAL["straw"][0]]),
        (15, [PAL["straw"][1], PAL["straw"][4], PAL["straw"][2], PAL["straw"][0]]),
    ]:
        for k, col in enumerate(cols):
            put(img, 14 + k, sy, col)

    # 5. Front-left (Red) and Front-right (Blue) squat flasks sitting in deep notches
    draw_squat_flask(img, 6.5, 20.0, "red")
    draw_squat_flask(img, 24.5, 20.0, "blue")

    return img


def build_poultice_leaf_stack():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # Soft opaque contact shadow along y = 14
    hspan(img, 14, 5, 26, PAL["pavement"][0])
    hspan(img, 14, 7, 24, PAL["ink"][0])
    put(img, 5, 13, PAL["pavement"][0])
    put(img, 26, 13, PAL["pavement"][0])

    # =========================================================
    # LAYER 1 (Bottom): Folded from LEFT around square pad 1,
    # pale stem projecting LEFT, square pad peeking RIGHT
    # =========================================================
    # Square pad 1 right end (x = 20..25, y = 11..13)
    hspan(img, 11, 20, 24, PAL["cream"][4])
    put(img, 24, 11, PAL["cream"][3])
    put(img, 25, 11, PAL["cream"][0])
    hspan(img, 12, 19, 23, PAL["cream"][2])
    put(img, 24, 12, PAL["cream"][1])
    put(img, 25, 12, PAL["cream"][0])
    hspan(img, 13, 19, 25, PAL["cream"][0])

    # Bottom folded waxy green leaf (x = 6..21, y = 10..13)
    hspan(img, 13, 6, 20, PAL["green"][0])
    put(img, 6, 11, PAL["green"][0])
    put(img, 6, 12, PAL["green"][0])
    for x in range(7, 22):
        # Upper folded rim of bottom leaf (y = 11)
        if x in (8, 9, 10):
            put(img, x, 11, PAL["green"][5])  # waxy glint
        elif x < 15:
            put(img, x, 11, PAL["green"][3])
        elif x < 20:
            put(img, x, 11, PAL["green"][2])
        else:
            put(img, x, 11, PAL["green"][0])

        # Lower front thickness of bottom leaf (y = 12)
        if x < 13:
            put(img, x, 12, PAL["green"][2])
        elif x < 19:
            put(img, x, 12, PAL["green"][1])
        elif x == 19:
            put(img, x, 12, PAL["green"][0])

    # Pale stem 1 projecting from LEFT end (x = 1..5, y = 10..13)
    hspan(img, 10, 3, 5, PAL["moss"][1])
    put(img, 2, 11, PAL["moss"][1])
    put(img, 3, 11, PAL["cream"][5])
    put(img, 4, 11, PAL["straw"][5])
    put(img, 5, 11, PAL["moss"][5])
    put(img, 1, 12, PAL["moss"][0])
    put(img, 2, 12, PAL["straw"][5])
    hspan(img, 12, 3, 5, PAL["moss"][0])
    put(img, 2, 13, PAL["moss"][0])

    # =========================================================
    # LAYER 2 (Middle): Folded from RIGHT around square pad 2,
    # pale stem projecting RIGHT, square pad peeking LEFT
    # =========================================================
    # Square pad 2 left end (x = 6..12, y = 8..10)
    put(img, 6, 8, PAL["cream"][0])
    hspan(img, 8, 7, 10, PAL["cream"][5])
    put(img, 11, 8, PAL["cream"][4])
    put(img, 6, 9, PAL["cream"][0])
    hspan(img, 9, 7, 9, PAL["cream"][3])
    hspan(img, 9, 10, 11, PAL["cream"][2])
    hspan(img, 10, 6, 11, PAL["cream"][0])

    # Middle folded waxy green leaf (x = 10..25, y = 8..10)
    hspan(img, 10, 10, 25, PAL["foliage"][0])
    put(img, 25, 8, PAL["green"][0])
    put(img, 25, 9, PAL["green"][0])
    put(img, 10, 8, PAL["green"][0])
    put(img, 11, 9, PAL["green"][0])
    for x in range(11, 25):
        if x in (13, 14, 15):
            put(img, x, 8, PAL["green"][5])  # waxy glint
        elif x < 18:
            put(img, x, 8, PAL["green"][4])
        elif x < 22:
            put(img, x, 8, PAL["green"][3])
        else:
            put(img, x, 8, PAL["green"][2])

        if x >= 12:
            if x < 18:
                put(img, x, 9, PAL["green"][2])
            else:
                put(img, x, 9, PAL["green"][1])

    # Pale stem 2 projecting from RIGHT end (x = 26..30, y = 7..9)
    hspan(img, 7, 26, 29, PAL["moss"][1])
    put(img, 26, 8, PAL["moss"][5])
    put(img, 27, 8, PAL["straw"][5])
    put(img, 28, 8, PAL["cream"][5])
    put(img, 29, 8, PAL["straw"][5])
    put(img, 30, 8, PAL["moss"][0])
    hspan(img, 9, 26, 29, PAL["moss"][0])

    # =========================================================
    # LAYER 3 (Top): Clear 3/4 top plane (y = 1..7), broad waxy leaf
    # folded from LEFT over top square pad (corners visible on RIGHT),
    # pale stem projecting LEFT
    # =========================================================
    # Top square pad (x = 18..25, y = 2..7) showing both right square corners
    hspan(img, 2, 19, 24, PAL["cream"][1])
    put(img, 25, 2, PAL["cream"][0])
    for y in range(3, 6):
        for x in range(19, 25):
            put(img, x, y, PAL["cream"][5] if (x + y < 27) else PAL["cream"][4])
        put(img, 25, y, PAL["cream"][0])
    hspan(img, 6, 19, 23, PAL["cream"][2])
    put(img, 24, 6, PAL["cream"][1])
    put(img, 25, 6, PAL["cream"][0])
    hspan(img, 7, 19, 24, PAL["cream"][0])

    # Top broad waxy green leaf folded over the square pad (x = 6..22, y = 1..7)
    top_leaf_spans = {
        1: (8, 18),
        2: (7, 20),
        3: (6, 21),
        4: (6, 22),
        5: (6, 21),
        6: (6, 19),
        7: (7, 18),
    }

    for y, (xl, xr) in top_leaf_spans.items():
        for x in range(xl, xr + 1):
            if y == 1 or y == 7 or x == 6 or x == xr:
                if y == 1 and 9 <= x <= 15:
                    put(img, x, y, PAL["foliage"][1])
                else:
                    put(img, x, y, PAL["green"][0])
                continue

            if y == 6:
                # Front folded cuff of top leaf
                if x == 7:
                    col = PAL["green"][3]
                elif x < 14:
                    col = PAL["green"][2]
                else:
                    col = PAL["green"][1]
                put(img, x, y, col)
                continue

            # 3/4 Top plane of broad waxy leaf (y = 2..5)
            if y == 4 and 7 <= x <= 20:
                # Central pale midrib vein continuous with left stem
                if x < 11:
                    col = PAL["moss"][5]
                elif x < 16:
                    col = PAL["foliage"][6]
                else:
                    col = PAL["green"][4]
            elif (y == 2 and 9 <= x <= 14) or (y == 3 and 8 <= x <= 11):
                # Glossy waxy cuticle highlight on top-left fold
                col = PAL["teal"][5] if (y == 3 and x in (9, 10)) else PAL["green"][5]
            elif (y == 3 and x in (13, 16)) or (y == 5 and x in (11, 15)):
                # Subtle lateral veins
                col = PAL["foliage"][5] if y == 3 else PAL["green"][2]
            elif y <= 3:
                col = PAL["green"][4] if x < 17 else PAL["green"][3]
            else:
                col = PAL["green"][4] if x == 7 else (PAL["green"][3] if x < 16 else PAL["green"][2])
            put(img, x, y, col)

    # Pale stem 3 projecting from LEFT end (x = 1..5, y = 3..5)
    hspan(img, 3, 2, 5, PAL["moss"][1])
    put(img, 1, 4, PAL["moss"][0])
    put(img, 2, 4, PAL["cream"][5])
    put(img, 3, 4, PAL["cream"][5])
    put(img, 4, 4, PAL["straw"][5])
    put(img, 5, 4, PAL["moss"][5])
    hspan(img, 5, 2, 5, PAL["moss"][0])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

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
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dyers-onion-sack", (32, 32), build_dyers_onion_sack()),
        ("fa-potion-sample-carousel", (32, 32), build_potion_sample_carousel()),
        ("fa-poultice-leaf-stack", (32, 16), build_poultice_leaf_stack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()