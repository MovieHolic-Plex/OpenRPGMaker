import math
import os
import pathlib
import random
import sys
from PIL import Image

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


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, col)


def fill_rect(img, x1, y1, x2, y2, col):
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, col)


def draw_shadow_ellipse(img, cx, cy, rx, ry, outer_col, inner_col):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                put(img, x, y, inner_col if d2 <= 0.55 else outer_col)


def draw_wood_beam(img, x0, y0, x1, y1, ramp, radius=1.08, light_bias=0):
    w, h = img.size
    vx = x1 - x0
    vy = y1 - y0
    seg_len2 = max(1e-6, vx * vx + vy * vy)
    seg_len = math.sqrt(seg_len2)
    nx = -vy / seg_len
    ny = vx / seg_len
    if nx + ny > 0:
        nx, ny = -nx, -ny

    core = {}
    for y in range(h):
        for x in range(w):
            px = x - x0
            py = y - y0
            t = max(0.0, min(1.0, (px * vx + py * vy) / seg_len2))
            cx = x0 + t * vx
            cy = y0 + t * vy
            dist = math.hypot(x - cx, y - cy)
            if dist <= radius:
                side = (x - cx) * nx + (y - cy) * ny
                if side > 0.30:
                    idx = min(len(ramp) - 1, 5 + light_bias - (1 if t > 0.7 else 0))
                elif side >= -0.25:
                    idx = max(1, min(len(ramp) - 1, 4 + light_bias - (1 if t > 0.65 else 0)))
                else:
                    idx = max(1, min(len(ramp) - 1, 2 + light_bias - (1 if t > 0.75 else 0)))
                core[(x, y)] = ramp[idx]

    outline = set()
    for (x, y) in core:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nb = (x + dx, y + dy)
            if nb not in core:
                outline.add(nb)

    for (x, y) in outline:
        put(img, x, y, ramp[0])
    for (x, y), col in core.items():
        put(img, x, y, col)


def build_laced_water_trough():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    asphalt = PAL["asphalt"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    blue = PAL["blue"]
    cream = PAL["cream"]
    straw = PAL["straw"]

    # Soft opaque contact shadow under the two X-supports and sagging trough center
    draw_shadow_ellipse(img, 6.0, 27.2, 5.4, 2.2, asphalt[1], asphalt[0])
    draw_shadow_ellipse(img, 41.0, 27.2, 5.4, 2.2, asphalt[1], asphalt[0])
    draw_shadow_ellipse(img, 23.5, 28.2, 14.5, 2.1, asphalt[1], asphalt[0])

    # Back beams of left & right crossed-wood supports (front-top corner down to back foot)
    draw_wood_beam(img, 9.2, 11.5, 2.5, 25.0, cedar, radius=1.05, light_bias=0)
    draw_wood_beam(img, 37.8, 11.5, 44.5, 25.0, cedar, radius=1.05, light_bias=-1)

    # Geometry functions for the sagging leather trough
    def y_back(x):
        u = (x - 23.5) / 19.5
        return int(round(5.0 + 2.3 * max(0.0, 1.0 - u * u)))

    def y_front(x):
        uf = (x - 23.5) / 14.5
        return int(round(11.0 + 4.0 * max(0.0, 1.0 - uf * uf)))

    def y_bot_open(x):
        if x < 9:
            return int(round(5.0 + (x - 4) * 6.0 / 5.0))
        if x > 38:
            return int(round(5.0 + (43 - x) * 6.0 / 5.0))
        return y_front(x)

    def y_belly_bot(x):
        ub = (x - 23.5) / 14.8
        return int(round(13.0 + 13.0 * math.sqrt(max(0.0, 1.0 - ub * ub))))

    # 1. Back rim, inner leather basin wall, and blue water pool
    for x in range(4, 44):
        yb = y_back(x)
        ybo = y_bot_open(x)
        # Back rim dark outline & lit top edge of back leather lip
        put(img, x, yb, wood[0])
        if yb + 1 < ybo:
            rim_col = wood[5] if x < 24 else (wood[4] if x < 36 else wood[3])
            put(img, x, yb + 1, rim_col)

        # Interior rows between back rim and front lip
        for y in range(yb + 2, ybo):
            # Water horizontal level starts at y=8..9 across the basin
            water_top = 8 if 14 <= x <= 33 else 9
            if y < water_top or x <= 6 or x >= 41:
                # Dry inner back/side leather wall
                w_col = wood[2] if x < 28 else wood[1]
                put(img, x, y, w_col)
            else:
                # Blue water visible above the laced front lip
                depth_from_back = y - water_top
                dist_to_front = (ybo - 1) - y
                if depth_from_back == 0:
                    col = blue[1] if (x > 33 or x < 11) else blue[2]
                elif dist_to_front == 0:
                    col = blue[4] if x < 32 else blue[3]
                elif depth_from_back == 1:
                    col = blue[3] if x < 31 else blue[2]
                else:
                    col = blue[4] if x < 29 else blue[3]
                put(img, x, y, col)

        # Sloped left/right leather end edges
        if x in (4, 43):
            for y in range(yb, ybo + 1):
                put(img, x, y, wood[0])
        elif x < 9 or x > 38:
            put(img, x, ybo, wood[0])
            put(img, x, ybo + 1, wood[3] if x < 9 else wood[2])
            put(img, x, ybo + 2, wood[0])

    # Crisp water surface highlights / ripples
    for rx, ry in (
        (12, 10), (13, 10), (14, 10), (15, 10),
        (20, 11), (21, 11), (22, 11), (23, 11), (24, 11),
        (29, 10), (30, 10), (31, 10),
        (17, 13), (18, 13), (25, 13), (26, 13), (27, 13),
    ):
        if ry < y_bot_open(rx):
            put(img, rx, ry, blue[5])

    # Water dark edge separation at left/right water corners
    put(img, 7, 9, blue[0])
    put(img, 40, 9, blue[0])

    # 2. Sagging brown leather belly & laced front lip
    belly_pixels = {}
    for x in range(9, 39):
        yf = y_front(x)
        ybot = y_belly_bot(x)

        # Laced front lip (3px thick rolled rim: yf .. yf+2) + under-lip crease yf+3
        belly_pixels[(x, yf)] = wood[5] if x < 27 else wood[4]
        belly_pixels[(x, yf + 1)] = wood[6] if x < 18 else (wood[5] if x < 30 else wood[4])
        belly_pixels[(x, yf + 2)] = wood[3] if x < 28 else wood[2]
        if yf + 3 <= ybot:
            belly_pixels[(x, yf + 3)] = wood[1] if x > 26 else wood[2]

        # Sagging leather belly below the lip crease
        span = max(1.0, float(ybot - (yf + 3)))
        vx = (x - 9) / 29.0
        for y in range(yf + 4, ybot + 1):
            vy = (y - (yf + 3)) / span
            light = (1.0 - vx * 0.65) * (1.0 - vy * 0.85)
            if 0.14 <= vy <= 0.38 and 0.10 <= vx <= 0.45:
                col = wood[5]
            elif light > 0.52:
                col = wood[4]
            elif light > 0.34:
                col = wood[3]
            elif light > 0.18:
                col = wood[2]
            else:
                col = wood[1]
            belly_pixels[(x, y)] = col

    # Watertight leather outline on lower/side edges of sagging belly
    for (x, y), col in list(belly_pixels.items()):
        put(img, x, y, col)
    for x in range(9, 39):
        ybot = y_belly_bot(x)
        put(img, x, ybot, wood[0])
        if x > 9:
            prev_bot = y_belly_bot(x - 1)
            if ybot > prev_bot:
                for yy in range(prev_bot, ybot + 1):
                    put(img, x - 1, yy, wood[0])
            elif prev_bot > ybot:
                for yy in range(ybot, prev_bot + 1):
                    put(img, x, yy, wood[0])
    vline(img, 9, y_front(9), y_belly_bot(9), wood[0])
    vline(img, 38, y_front(38), y_belly_bot(38), wood[0])

    # Subtle diagonal stretch creases on leather belly
    for cx, cy, ccol in (
        (12, 16, wood[3]), (13, 17, wood[2]), (14, 18, wood[2]), (15, 19, wood[3]),
        (34, 17, wood[1]), (33, 18, wood[1]), (32, 19, wood[1]),
        (21, 23, wood[2]), (22, 23, wood[2]), (25, 24, wood[1]), (26, 24, wood[1]),
    ):
        if cy < y_belly_bot(cx):
            put(img, cx, cy, ccol)

    # Distinct whip-stitch leather lacing along the front lip
    for lx in (11, 14, 17, 20, 23, 26, 29, 32, 35):
        yf = y_front(lx)
        bright = cream[5] if lx < 27 else cream[4]
        mid = cream[4] if lx < 27 else cream[3]
        put(img, lx, yf, bright)
        put(img, lx, yf + 1, mid)
        put(img, lx + 1, yf + 1, bright)
        put(img, lx + 1, yf + 2, wood[0])  # dark punched eyelet
        put(img, lx, yf + 2, cream[2])

    # 3. Front crossing beams of left & right X-supports (back-top down to front foot)
    draw_wood_beam(img, 3.0, 5.5, 9.5, 27.5, cedar, radius=1.08, light_bias=0)
    draw_wood_beam(img, 44.0, 5.5, 37.5, 27.5, cedar, radius=1.08, light_bias=-1)

    # Rope lashings at the X intersections and trough corner ties
    for cx, cy in ((6, 17), (41, 17)):
        fill_rect(img, cx - 1, cy - 1, cx + 1, cy + 1, straw[0])
        put(img, cx - 1, cy, straw[4])
        put(img, cx, cy - 1, straw[4])
        put(img, cx, cy, straw[3])
        put(img, cx + 1, cy, straw[2])
    for tx, ty in ((9, 11), (9, 12), (38, 11), (38, 12)):
        put(img, tx, ty, straw[3] if tx < 24 else straw[2])

    return img


def build_ember_brick_carrier():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    asphalt = PAL["asphalt"]
    steel = PAL["steel"]
    red = PAL["red"]
    orange = PAL["orange"]

    # Contact shadow under iron carrier
    draw_shadow_ellipse(img, 15.5, 28.8, 13.0, 1.9, asphalt[1], asphalt[0])

    # Back iron rim of shallow carrier tray (visible at corners & brick gaps)
    hline(img, 4, 27, 13, steel[0])
    hline(img, 4, 27, 14, steel[2])
    fill_rect(img, 5, 15, 26, 21, red[0])

    # Receding side rims of shallow carrier tray (3/4 top-down walls)
    for i, y in enumerate(range(14, 22)):
        # Left side wall
        put(img, 3, y, steel[0])
        put(img, 4, y, steel[5] if i < 5 else steel[4])
        put(img, 5, y, steel[2])
        # Right side wall
        put(img, 26, y, steel[1])
        put(img, 27, y, steel[4] if i < 4 else steel[3])
        put(img, 28, y, steel[0])

    # Glowing furnace seams between the three fuel bricks (x=12 and x=19)
    for sx in (12, 19):
        put(img, sx, 13, steel[0])
        put(img, sx, 14, red[0])
        put(img, sx, 15, red[1])
        put(img, sx, 16, red[2])
        put(img, sx, 17, red[3])
        put(img, sx, 18, orange[3])
        put(img, sx, 19, orange[4])
        put(img, sx, 20, orange[4])

    # Three glowing red fuel bricks rising well above the low front rim (y=11..20)
    brick_starts = (6, 13, 20)
    for b_idx, bx in enumerate(brick_starts):
        # Top-back outline of brick (distinct per brick so 3 blocks read cleanly)
        hline(img, bx, bx + 5, 11, red[0])

        # Vertical brick side edges
        left_edge = red[0] if b_idx == 0 else red[1]
        vline(img, bx, 12, 20, left_edge)
        vline(img, bx + 5, 12, 20, red[0])

        # Top 3/4 plane of brick (y=12..15, 4px tall)
        top_rows = [
            [red[3], red[4], red[4], red[3]],
            [red[4], orange[4], red[2], red[3]],  # briquette core vent with ember glow
            [red[4], red[5], orange[4], red[3]],
            [red[5], orange[5], red[5], red[4]],  # glowing front-top bevel edge
        ]
        for dy, row_cols in enumerate(top_rows):
            for dx, col in enumerate(row_cols):
                put(img, bx + 1 + dx, 12 + dy, col)

        # Front face of brick rising above the y=21 low front iron rim (y=16..20, 5px tall)
        front_rows = [
            [red[3], red[4], red[3], red[2]],
            [red[3], orange[4], red[4], red[2]],
            [red[4], orange[5], red[5], red[3]],
            [red[4], orange[5], orange[4], red[3]],
            [red[3], red[5], red[4], red[2]],
        ]
        for dy, row_cols in enumerate(front_rows):
            for dx, col in enumerate(row_cols):
                put(img, bx + 1 + dx, 16 + dy, col)

    # Shallow iron carrier low front rim & base (y=21..28)
    hline(img, 3, 28, 21, steel[0])  # inner rim separation
    for x in range(3, 29):
        if x in (3, 28):
            put(img, x, 22, steel[0])
        elif x < 18:
            put(img, x, 22, steel[5])  # 3/4 top lip of low front rim
        else:
            put(img, x, 22, steel[4])

    for y in range(23, 27):
        put(img, 3, y, steel[0])
        put(img, 28, y, steel[0])
        for x in range(4, 28):
            if y == 23:
                col = steel[3] if x < 20 else steel[2]
            elif y in (24, 25):
                col = steel[2] if x < 19 else steel[1]
            else:
                col = steel[1]
            put(img, x, y, col)

    # Rivets along the low front iron wall
    for rx in (8, 15, 23):
        put(img, rx, 24, steel[5])
        put(img, rx + 1, 25, steel[0])

    hline(img, 3, 28, 27, steel[0])

    # Short sturdy iron corner feet
    for fx in (4, 24):
        hline(img, fx, fx + 3, 28, steel[0])
        put(img, fx + 1, 27, steel[2] if fx < 16 else steel[1])
        put(img, fx + 2, 27, steel[1])

    # Thick square handle arching over the carrier (x=2..29, y=2..23)
    # Left upright post (x=2..5, y=2..23)
    for y in range(2, 24):
        put(img, 2, y, steel[0])
        put(img, 3, y, steel[5] if y < 16 else steel[4])
        put(img, 4, y, steel[3] if y < 18 else steel[2])
        if y >= 6:
            put(img, 5, y, steel[0])

    # Right upright post (x=26..29, y=2..23)
    for y in range(2, 24):
        if y >= 6:
            put(img, 26, y, steel[0])
        put(img, 27, y, steel[4] if y < 15 else steel[3])
        put(img, 28, y, steel[2] if y < 17 else steel[1])
        put(img, 29, y, steel[0])

    # Top horizontal square bar of handle (3/4 top plane y=3..4 + front plane y=5)
    hline(img, 2, 29, 2, steel[0])
    for x in range(3, 29):
        put(img, x, 3, steel[4] if x < 23 else steel[3])
        if 4 <= x <= 14:
            put(img, x, 4, steel[6])
        elif x < 24:
            put(img, x, 4, steel[5])
        else:
            put(img, x, 4, steel[4])
        put(img, x, 5, steel[3] if x < 20 else steel[2])
    hline(img, 5, 26, 6, steel[0])

    # Handle side mounting brackets & rivets on carrier sides
    fill_rect(img, 2, 20, 5, 24, steel[0])
    fill_rect(img, 3, 21, 4, 23, steel[3])
    put(img, 3, 21, steel[6])

    fill_rect(img, 26, 20, 29, 24, steel[0])
    fill_rect(img, 27, 21, 28, 23, steel[2])
    put(img, 27, 21, steel[5])

    return img


def build_camp_skipping_sack():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    asphalt = PAL["asphalt"]
    cream = PAL["cream"]
    blue = PAL["blue"]
    leather = PAL["floorwood"]
    ink = PAL["ink"]

    # Broad flat contact shadow under the sack's flat base
    draw_shadow_ellipse(img, 15.5, 28.8, 11.2, 2.0, asphalt[1], asphalt[0])

    def is_blue_stripe(x, crease_shift=0):
        sx = x + crease_shift
        # Alternating 3px vertical stripes across the sack width
        return ((sx - 6) // 3) % 2 == 1

    # 1. Sack body standing upright on a broad flat bottom (y=13..28)
    row_bounds = {
        13: (8, 23),
        14: (8, 23),
        15: (7, 24),
        16: (7, 24),
        17: (6, 25),
        18: (6, 25),
        19: (6, 25),
        20: (6, 25),
        21: (5, 26),
        22: (5, 26),
        23: (5, 26),
        24: (5, 26),
        25: (5, 26),
        26: (5, 26),
        27: (6, 25),
        28: (7, 24),
    }

    for y, (xl, xr) in row_bounds.items():
        for x in range(xl, xr + 1):
            # Subtle fabric gather shift near the broad flat bottom folds
            shift = 0
            if 23 <= y <= 25:
                shift = 1 if x < 14 else (-1 if x > 18 else 0)

            b_stripe = is_blue_stripe(x, shift)
            ramp = blue if b_stripe else cream

            # Material-locked outline on outer edges and flat bottom edge
            is_edge = (x == xl or x == xr or y == 28)
            if y == 27 and (x == 6 or x == 25):
                is_edge = True
            if y == 26 and (x == 5 or x == 26):
                is_edge = True
            if y == 20 and (x == 5 or x == 26):
                is_edge = True

            if is_edge:
                put(img, x, y, ramp[0])
                continue

            # Cylindrical top-left shading + rim overhang shadow + bottom flat-base crease
            nx = (x - xl) / max(1.0, float(xr - xl))
            if y <= 14:
                # Overhang shadow directly under rolled rim
                shade = 1 if nx > 0.6 else 2
            elif y == 26:
                # Stitched flat-bottom base seam crease
                shade = 1 if nx > 0.55 else 2
            elif y == 27:
                # Broad flat bottom base welt
                shade = 2 if nx > 0.6 else 3
            else:
                if nx < 0.14:
                    shade = 4
                elif nx < 0.44:
                    shade = 5 if y < 22 else 4
                elif nx < 0.70:
                    shade = 4 if y < 21 else 3
                elif nx < 0.86:
                    shade = 2
                else:
                    shade = 1

                # Soft diagonal sackcloth fold creases
                if (x + y == 34 and 18 <= y <= 23) or (y - x == 6 and 21 <= y <= 25):
                    shade = max(1, shade - 1)
                elif (x + y == 33 and 18 <= y <= 22):
                    shade = min(len(ramp) - 1, shade + 1)

                # Woven canvas texture highlights on upper-left bulge
                if not b_stripe and shade == 5 and 16 <= y <= 20 and (x + y) % 3 == 0:
                    shade = 6

            shade = max(1, min(len(ramp) - 1, shade))
            put(img, x, y, ramp[shade])

    # Ensure transitions where body widens by 1px have sealed outlines
    for y_step, x_out_l, x_out_r in ((15, 7, 24), (17, 6, 25), (21, 5, 26)):
        for xx in (x_out_l, x_out_r):
            ramp = blue if is_blue_stripe(xx) else cream
            put(img, xx, y_step, ramp[0])

    # 2. Two large flaring leather hand loops (drawn with open interior holes)
    # Left hand loop (x=1..8, y=5..14), open hole at x=4..6, y=8..11
    hline(img, 3, 6, 5, leather[0])
    put(img, 2, 6, leather[0])
    hline(img, 3, 5, 6, leather[5])
    hline(img, 6, 7, 6, leather[4])
    put(img, 1, 7, leather[0])
    put(img, 2, 7, leather[5])
    put(img, 3, 7, leather[4])
    hline(img, 4, 6, 7, leather[0])
    put(img, 7, 7, leather[3])

    for y in range(8, 12):
        put(img, 1, y, leather[0])
        put(img, 2, y, leather[4] if y < 10 else leather[3])
        put(img, 3, y, leather[0])
        # x=4..6 remains transparent (alpha=0) for the open hand loop!

    put(img, 1, 12, leather[0])
    put(img, 2, 12, leather[3])
    put(img, 3, 12, leather[2])
    hline(img, 4, 7, 12, leather[0])
    put(img, 2, 13, leather[0])
    hline(img, 3, 5, 13, leather[2])
    hline(img, 6, 8, 13, leather[3])
    hline(img, 3, 7, 14, leather[0])

    # Right hand loop (x=23..30, y=5..14), open hole at x=25..27, y=8..11
    hline(img, 25, 28, 5, leather[0])
    hline(img, 24, 25, 6, leather[4])
    hline(img, 26, 28, 6, leather[3])
    put(img, 29, 6, leather[0])
    put(img, 24, 7, leather[2])
    hline(img, 25, 27, 7, leather[0])
    put(img, 28, 7, leather[3])
    put(img, 29, 7, leather[2])
    put(img, 30, 7, leather[0])

    for y in range(8, 12):
        # x=25..27 remains transparent (alpha=0) for the open hand loop!
        put(img, 28, y, leather[0])
        put(img, 29, y, leather[3] if y < 10 else leather[2])
        put(img, 30, y, leather[0])

    hline(img, 24, 27, 12, leather[0])
    put(img, 28, 12, leather[2])
    put(img, 29, 12, leather[1])
    put(img, 30, 12, leather[0])
    hline(img, 23, 25, 13, leather[2])
    hline(img, 26, 28, 13, leather[1])
    put(img, 29, 13, leather[0])
    hline(img, 24, 28, 14, leather[0])

    # 3. Plump rolled rim & open dark mouth in 3/4 view (y=3..13, x=7..24)
    rim_mask = set()
    mouth_mask = set()
    for y in range(3, 14):
        for x in range(6, 26):
            # Outer ellipse of rolled rim (clamped to x=7..24 so loops stay clear)
            dx_o = (x - 15.5) / 9.1
            dy_o = (y - 8.0) / 5.1
            if 7 <= x <= 24 and (dx_o * dx_o + dy_o * dy_o <= 1.0):
                rim_mask.add((x, y))
            # Inner ellipse of open sack mouth
            dx_i = (x - 15.5) / 6.7
            dy_i = (y - 7.7) / 2.5
            if dx_i * dx_i + dy_i * dy_i <= 1.0:
                mouth_mask.add((x, y))

    for (x, y) in rim_mask:
        b_stripe = is_blue_stripe(x)
        ramp = blue if b_stripe else cream

        if (x, y) in mouth_mask:
            # Deep hollow interior of the open sack
            if y <= 6:
                col = ink[0]
            elif y == 7:
                col = blue[0] if b_stripe else ink[1]
            else:
                col = blue[1] if b_stripe else cream[0]
            put(img, x, y, col)
            continue

        # Check if on outer or inner boundary of rolled torus rim
        is_outer_border = any(
            (x + dx, y + dy) not in rim_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        is_inner_border = any(
            (x + dx, y + dy) in mouth_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )

        if is_outer_border:
            put(img, x, y, ramp[0])
        elif is_inner_border and y >= 9:
            # Front inner lip crest catching top-left light
            shade = (5 if not b_stripe else 4) if x < 19 else 3
            put(img, x, y, ramp[shade])
        elif is_inner_border and y < 8:
            put(img, x, y, ramp[1])
        else:
            # Plump rolled collar volume
            if y <= 4 or (10 <= y <= 11 and x < 20):
                shade = len(ramp) - 1 if x < 16 else len(ramp) - 2
            elif y == 12:
                shade = 3 if x < 18 else 2
            else:
                shade = 4 if x < 16 else 2
            put(img, x, y, ramp[max(1, min(len(ramp) - 1, shade))])

    # Leather strap attachment tabs & stitches where hand loops meet the rolled rim
    put(img, 7, 6, leather[3])
    put(img, 7, 7, cream[5])   # bright stitch on left upper strap tab
    put(img, 8, 13, cream[5])  # bright stitch on left lower strap tab

    put(img, 24, 6, leather[2])
    put(img, 24, 7, cream[4])  # stitch on right upper strap tab
    put(img, 23, 13, cream[4]) # stitch on right lower strap tab

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({r}, {g}, {b}) at ({x}, {y}) not in locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-laced-water-trough", (48, 32), build_laced_water_trough()),
        ("fa-ember-brick-carrier", (32, 32), build_ember_brick_carrier()),
        ("fa-camp-skipping-sack", (32, 32), build_camp_skipping_sack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()