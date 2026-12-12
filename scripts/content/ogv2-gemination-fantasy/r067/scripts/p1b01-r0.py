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
TRANSPARENT = (0, 0, 0, 0)


def put_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def fill_rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put_px(img, x, y, col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(img.width - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(img.height - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                put_px(img, x, y, col)


def cubic_bezier(p0, p1, p2, p3, t):
    u = 1.0 - t
    x = (u ** 3) * p0[0] + 3 * (u ** 2) * t * p1[0] + 3 * u * (t ** 2) * p2[0] + (t ** 3) * p3[0]
    y = (u ** 3) * p0[1] + 3 * (u ** 2) * t * p1[1] + 3 * u * (t ** 2) * p2[1] + (t ** 3) * p3[1]
    return (x, y)


def draw_tilted_bean_pot():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    kuro = PAL["kuro"]
    stone = PAL["stone"]
    brick = PAL["brick"]
    asphalt = PAL["asphalt"]

    # Soft opaque ground contact shadows under pot, feet, and stone chocks
    fill_ellipse(img, 15.5, 27.2, 11.5, 3.0, asphalt[1])
    fill_ellipse(img, 5.0, 24.5, 4.2, 2.0, asphalt[1])
    fill_ellipse(img, 26.0, 24.5, 4.2, 2.0, asphalt[1])
    fill_ellipse(img, 15.5, 27.4, 9.0, 2.2, asphalt[0])
    fill_ellipse(img, 5.0, 24.7, 3.0, 1.3, asphalt[0])
    fill_ellipse(img, 26.0, 24.7, 3.0, 1.3, asphalt[0])

    # Raised loop handle arching above the pot mouth (leaves open space y=5..6 beneath arch)
    handle_mask = set()
    handle_angle = {}
    steps = 240
    for i in range(steps + 1):
        t = math.pi * (i / steps)
        hx = 15.5 - 9.7 * math.cos(t)
        hy = 12.6 - 9.6 * math.sin(t)
        for py in range(max(0, int(hy - 3)), min(32, int(hy + 4))):
            for px in range(max(0, int(hx - 3)), min(32, int(hx + 4))):
                if math.hypot(px - hx, py - hy) <= 1.52:
                    handle_mask.add((px, py))
                    if (px, py) not in handle_angle:
                        handle_angle[(px, py)] = t

    for (px, py) in handle_mask:
        is_edge = any((px + dx, py + dy) not in handle_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put_px(img, px, py, kuro[0])
        else:
            t = handle_angle[(px, py)]
            if 0.85 <= t <= 1.55:
                put_px(img, px, py, kuro[6])
            elif t < 1.95:
                put_px(img, px, py, kuro[5])
            elif t < 2.45:
                put_px(img, px, py, kuro[3])
            else:
                put_px(img, px, py, kuro[2])

    # Bulbous black iron pot belly (tilted forward)
    belly_mask = set()
    bcx, bcy, brx, bry = 15.5, 17.6, 9.7, 8.6
    for y in range(11, 28):
        for x in range(4, 28):
            if ((x - bcx) / brx) ** 2 + ((y - bcy) / bry) ** 2 <= 1.0:
                belly_mask.add((x, y))

    for (x, y) in belly_mask:
        is_edge = any((x + dx, y + dy) not in belly_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put_px(img, x, y, kuro[0])
        else:
            nx = (x - bcx) / brx
            ny = (y - bcy) / bry
            nz = math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx + ny * ny)))
            dot = -0.58 * nx - 0.50 * ny + 0.64 * nz
            if dot > 0.74:
                col = kuro[5]
            elif dot > 0.52:
                col = kuro[4]
            elif dot > 0.25:
                col = kuro[3]
            elif dot > -0.05:
                col = kuro[2]
            else:
                col = kuro[1]
            # Subtle bottom-left ground bounce reflection so belly reads spherical
            if ny > 0.55 and nx < 0.0 and col == kuro[2]:
                col = kuro[3]
            put_px(img, x, y, col)

    # Two wedge stone chocks bracing the left and right flanks of the tilted pot
    draw = ImageDraw.Draw(img)

    # Left stone chock (x=1..7, y=16..25): tall outer shoulder, sloped wedge under pot
    left_chock_poly = [(1, 18), (2, 16), (4, 16), (7, 18), (7, 24), (5, 25), (2, 25), (1, 23)]
    draw.polygon(left_chock_poly, fill=stone[3], outline=stone[0])
    # 3/4 top face + inward wedge plane
    for x in range(2, 5):
        put_px(img, x, 17, stone[6])
        put_px(img, x, 18, stone[5])
        put_px(img, x, 19, stone[5])
    put_px(img, 5, 18, stone[5])
    put_px(img, 5, 19, stone[4])
    put_px(img, 6, 19, stone[4])
    put_px(img, 5, 20, stone[4])
    put_px(img, 6, 20, stone[3])
    # Front vertical face shading & stone texture
    for y in range(20, 25):
        for x in range(2, 7):
            if img.getpixel((x, y)) != stone[0] and not (y == 20 and x >= 5):
                col = stone[3] if x <= 4 else stone[2]
                if y == 24:
                    col = stone[2] if x <= 3 else stone[1]
                put_px(img, x, y, col)
    put_px(img, 2, 20, stone[4])
    put_px(img, 3, 20, stone[4])
    put_px(img, 4, 22, stone[1])

    # Right stone chock (x=24..30, y=16..25): symmetrical wedge shaded from top-left light
    right_chock_poly = [(30, 18), (29, 16), (27, 16), (24, 18), (24, 24), (26, 25), (29, 25), (30, 23)]
    draw.polygon(right_chock_poly, fill=stone[2], outline=stone[0])
    # Inward wedge slope catches top-left light; outer flat top is mid-lit
    put_px(img, 25, 19, stone[5])
    put_px(img, 26, 18, stone[5])
    put_px(img, 26, 19, stone[5])
    put_px(img, 25, 20, stone[4])
    put_px(img, 26, 20, stone[4])
    for x in range(27, 30):
        put_px(img, x, 17, stone[5] if x == 27 else stone[4])
        put_px(img, x, 18, stone[4])
        put_px(img, x, 19, stone[3])
    for y in range(20, 25):
        for x in range(25, 30):
            if img.getpixel((x, y)) != stone[0] and not (y == 20 and x <= 26):
                col = stone[2] if x <= 27 else stone[1]
                if y == 24:
                    col = stone[1]
                put_px(img, x, y, col)
    put_px(img, 27, 22, stone[1])

    # Three blunt cast-iron feet protruding from the forward-tilted lower belly
    # 1. Left-front blunt foot (x=8..11, y=23..27)
    fill_rect(img, 8, 24, 11, 27, kuro[0])
    put_px(img, 8, 27, asphalt[0])
    put_px(img, 11, 27, kuro[0])
    put_px(img, 9, 24, kuro[5])
    put_px(img, 9, 25, kuro[4])
    put_px(img, 9, 26, kuro[3])
    put_px(img, 10, 24, kuro[3])
    put_px(img, 10, 25, kuro[2])
    put_px(img, 10, 26, kuro[2])
    put_px(img, 11, 23, kuro[1])

    # 2. Center-bottom blunt foot (x=14..17, y=25..29)
    fill_rect(img, 14, 26, 17, 29, kuro[0])
    put_px(img, 15, 25, kuro[1])
    put_px(img, 16, 25, kuro[1])
    put_px(img, 15, 26, kuro[5])
    put_px(img, 15, 27, kuro[4])
    put_px(img, 15, 28, kuro[3])
    put_px(img, 16, 26, kuro[3])
    put_px(img, 16, 27, kuro[2])
    put_px(img, 16, 28, kuro[1])

    # 3. Right-front blunt foot (x=20..23, y=23..27)
    fill_rect(img, 20, 24, 23, 27, kuro[0])
    put_px(img, 23, 27, asphalt[0])
    put_px(img, 20, 23, kuro[1])
    put_px(img, 21, 24, kuro[4])
    put_px(img, 21, 25, kuro[3])
    put_px(img, 21, 26, kuro[2])
    put_px(img, 22, 24, kuro[2])
    put_px(img, 22, 25, kuro[1])
    put_px(img, 22, 26, kuro[1])

    # Side handle lugs attached to the rim
    fill_rect(img, 5, 11, 6, 14, kuro[0])
    put_px(img, 6, 12, kuro[5])
    put_px(img, 6, 13, kuro[3])
    fill_rect(img, 25, 11, 26, 14, kuro[0])
    put_px(img, 25, 12, kuro[3])
    put_px(img, 25, 13, kuro[2])

    # Forward-tilted pot rim & open mouth showing russet stew surface
    rcx, rcy, orx, ory = 15.5, 13.0, 9.6, 5.9
    irx, iry = 7.5, 4.3
    outer_rim = set()
    inner_mouth = set()
    for y in range(6, 21):
        for x in range(5, 27):
            if ((x - rcx) / orx) ** 2 + ((y - rcy) / ory) ** 2 <= 1.0:
                outer_rim.add((x, y))
            if ((x - rcx) / irx) ** 2 + ((y - (rcy + 0.2)) / iry) ** 2 <= 1.0:
                inner_mouth.add((x, y))

    rim_only = outer_rim - inner_mouth
    for (x, y) in rim_only:
        out_edge = any((x + dx, y + dy) not in outer_rim for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        in_edge = any((x + dx, y + dy) in inner_mouth for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if out_edge or in_edge:
            put_px(img, x, y, kuro[0])
        else:
            if x < 15 and y < 13:
                col = kuro[6] if (9 <= x <= 12 and y <= 9) else kuro[5]
            elif x < 17 and y >= 13:
                col = kuro[4]
            elif x >= 15 and y < 13:
                col = kuro[3]
            else:
                col = kuro[2]
            put_px(img, x, y, col)

    # Interior pot wall crescent + warm russet bean stew surface
    for (x, y) in inner_mouth:
        stew_meniscus = 10.1 + 0.035 * ((x - 15.5) ** 2)
        if y < stew_meniscus:
            put_px(img, x, y, kuro[1] if x < 16 else kuro[2])
        elif y < stew_meniscus + 0.85:
            put_px(img, x, y, brick[1])
        else:
            # Base russet broth gradient (lit front-left, richer/deeper toward back-right)
            if x <= 14 and y >= 12:
                col = brick[4]
            elif x <= 19 and y >= 11:
                col = brick[3]
            else:
                col = brick[2]
            put_px(img, x, y, col)

    # Distinct plump beans & glossy stew highlights on the russet surface
    beans = [
        (10, 12, brick[6], brick[5], brick[2]),
        (14, 11, brick[5], brick[4], brick[2]),
        (18, 12, brick[5], brick[4], brick[1]),
        (12, 15, brick[6], brick[5], brick[2]),
        (16, 14, brick[5], brick[4], brick[2]),
        (20, 14, brick[4], brick[3], brick[1]),
    ]
    for bx, by, hi, mid, sh in beans:
        if (bx, by) in inner_mouth:
            put_px(img, bx, by, hi)
        if (bx + 1, by) in inner_mouth:
            put_px(img, bx + 1, by, mid)
        if (bx, by + 1) in inner_mouth and (bx, by + 2) in inner_mouth:
            put_px(img, bx, by + 1, sh)
        if (bx + 1, by + 1) in inner_mouth and (bx + 1, by + 2) in inner_mouth:
            put_px(img, bx + 1, by + 1, sh)

    return img


def draw_rush_rain_cape():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    straw = PAL["straw"]
    yellow = PAL["yellow"]
    cha = PAL["cha"]
    asphalt = PAL["asphalt"]

    # Polar cone projection from virtual apex for natural flared 3/4 cape lying on ground
    ax, ay = 15.5, -7.4
    theta_max = 0.405

    def pixel_polar(x, y):
        dx = x - ax
        dy = y - ay
        if dy <= 0:
            return (0.0, 99.0)
        theta = math.atan2(dx, dy)
        r = math.hypot(dx, dy * 1.08)
        return (r, theta)

    # Three broad tiers: (r_min, r_base, num_bundles, tier_id)
    tiers = [
        (28.0, 38.2, 15, 2),  # Tier 3: lower broad flared hem fringe
        (20.0, 30.8, 13, 1),  # Tier 2: middle broad straw fringe
        (11.0, 23.4, 11, 0),  # Tier 1: upper shoulder/mantle fringe
    ]

    tier_masks = []
    tier_info = []
    for r_min, r_base, n_bun, t_id in tiers:
        mask = set()
        info = {}
        for y in range(4, 31):
            for x in range(1, 31):
                r, theta = pixel_polar(x, y)
                u = theta / theta_max
                if abs(u) <= 1.0 and y >= 5:
                    b_pos = (u + 1.0) * 0.5 * n_bun
                    b_idx = min(n_bun - 1, max(0, int(math.floor(b_pos))))
                    b_frac = b_pos - b_idx
                    tuft = 1.45 * (1.0 - abs(2.0 * b_frac - 1.0))
                    jit = (((b_idx * 7 + t_id * 5) % 3) - 1) * 0.35
                    r_lim = r_base + tuft + jit
                    if r_min <= r <= r_lim:
                        mask.add((x, y))
                        info[(x, y)] = (r, r_lim, u, b_idx, b_frac)
        tier_masks.append(mask)
        tier_info.append(info)

    # Soft ground contact shadow beneath the bottom flared hem and shaded right edge
    for (x, y) in tier_masks[0]:
        for sy in (1, 2):
            if y + sy < 32:
                col = asphalt[0] if sy == 1 else asphalt[1]
                if img.getpixel((x, y + sy)) == TRANSPARENT or col == asphalt[0]:
                    put_px(img, x, y + sy, col)
        if x + 1 < 32 and x > 22 and y + 1 < 32:
            if img.getpixel((x + 1, y + 1)) == TRANSPARENT:
                put_px(img, x + 1, y + 1, asphalt[1])

    # Render tiers bottom-to-top so upper tiers cleanly overlap and cast overhang shadows
    for idx in range(3):
        mask = tier_masks[idx]
        info = tier_info[idx]

        # Cast 2px overhang thickness shadow from the tier above onto this tier
        if idx > 0:
            pass

        for (x, y) in mask:
            is_edge = any((x + dx, y + dy) not in mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            r, r_lim, u, b_idx, b_frac = info[(x, y)]
            if is_edge:
                # Darkest ramp outline: yellow[0] on lit upper-left slope, straw[0] everywhere else
                if u < -0.82 and y < 22 and (x, y + 1) in mask:
                    put_px(img, x, y, yellow[0])
                else:
                    put_px(img, x, y, straw[0])
            else:
                # Top-left directional lighting across curved cape loft + individual bundle ridges
                light = 1.0 - 0.72 * abs(u + 0.32)
                if b_frac < 0.16 or b_frac > 0.86:
                    light -= 0.24  # Groove between adjacent rush bundles
                elif 0.34 <= b_frac <= 0.60:
                    light += 0.16  # Crown of individual straw bundle

                # 3/4 cut-end straw thickness along bottom 1.5px of each fringe tier
                if r > r_lim - 1.7:
                    light -= 0.25

                grain_alt = ((int(r) + b_idx) % 4 == 0)
                if light > 0.96:
                    col = straw[5] if grain_alt else yellow[5]
                elif light > 0.76:
                    col = straw[4] if grain_alt else yellow[4]
                elif light > 0.54:
                    col = straw[3] if grain_alt else yellow[3]
                elif light > 0.32:
                    col = straw[2] if grain_alt else yellow[2]
                else:
                    col = straw[1] if grain_alt else yellow[1]
                put_px(img, x, y, col)

        # Draw crisp drop shadow onto the already-drawn lower tier right beneath this tier's fringe
        if idx > 0:
            lower_mask = tier_masks[idx - 1]
            for (x, y) in mask:
                if (x, y + 1) not in mask and (x, y + 1) in lower_mask:
                    put_px(img, x, y + 1, straw[0])
                    if (x, y + 2) not in mask and (x, y + 2) in lower_mask:
                        _, _, u_low, _, _ = tier_info[idx - 1][(x, y + 2)]
                        put_px(img, x, y + 2, yellow[1] if u_low < 0.25 else straw[1])

    # Braided collar & round neck opening at the narrow top end (cx=15.5, cy=5.4)
    ncx, ncy = 15.5, 5.4
    orx, ory = 5.6, 3.3
    irx, iry = 2.9, 1.75
    collar_outer = set()
    collar_hole = set()
    for y in range(1, 11):
        for x in range(8, 24):
            if ((x - ncx) / orx) ** 2 + ((y - ncy) / ory) ** 2 <= 1.0:
                collar_outer.add((x, y))
            if ((x - ncx) / irx) ** 2 + ((y - ncy) / iry) ** 2 <= 1.0:
                collar_hole.add((x, y))

    # Drop shadow of braided collar onto Tier 1 shoulders
    for (x, y) in collar_outer:
        if (x, y + 1) not in collar_outer and (x, y + 1) in tier_masks[2]:
            put_px(img, x, y + 1, straw[0])

    collar_ring = collar_outer - collar_hole
    for (x, y) in collar_ring:
        out_e = any((x + dx, y + dy) not in collar_outer for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        in_e = any((x + dx, y + dy) in collar_hole for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if out_e or in_e:
            put_px(img, x, y, cha[0])
        else:
            twist = (x + y) % 2 == 0
            if x < 16 and y <= 5:
                col = cha[6] if twist else yellow[4]
            elif x < 16 or y <= 5:
                col = cha[5] if twist else cha[4]
            else:
                col = cha[3] if twist else cha[2]
            put_px(img, x, y, col)

    # Inside the round neck opening: 3/4 back collar thickness at top row, clear opening below
    for (x, y) in collar_hole:
        if y <= 4:
            put_px(img, x, y, cha[1] if x >= 15 else cha[2])
        else:
            put_px(img, x, y, TRANSPARENT)

    # Small braided tie knot & cords below front of neck opening
    put_px(img, 15, 8, cha[5])
    put_px(img, 16, 8, cha[3])
    put_px(img, 14, 9, cha[4])
    put_px(img, 15, 9, cha[0])
    put_px(img, 16, 9, cha[0])
    put_px(img, 17, 9, cha[2])
    put_px(img, 14, 10, cha[2])
    put_px(img, 17, 10, cha[1])

    return img


def build_runner_mask(samples, width, height):
    mask = set()
    meta = {}
    for sx, sy, rad in samples:
        x0 = max(0, int(math.floor(sx - rad - 1)))
        x1 = min(width - 1, int(math.ceil(sx + rad + 1)))
        y0 = max(0, int(math.floor(sy - rad - 1)))
        y1 = min(height - 1, int(math.ceil(sy + rad + 1)))
        for py in range(y0, y1 + 1):
            for px in range(x0, x1 + 1):
                if math.hypot(px - sx, py - sy) <= rad:
                    mask.add((px, py))
                    meta[(px, py)] = (sx, sy)
    return mask, meta


def draw_trail_biscuit_sledge():
    img = Image.new("RGBA", (48, 32), TRANSPARENT)
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    steel = PAL["steel"]
    red = PAL["red"]
    orange = PAL["orange"]
    floorwood = PAL["floorwood"]
    yellow = PAL["yellow"]
    darkwood = PAL["darkwood"]
    asphalt = PAL["asphalt"]

    # Ground contact shadows under far runner, sled frame, and near runner
    fill_rect(img, 4, 14, 37, 15, asphalt[1])
    fill_rect(img, 6, 14, 35, 14, asphalt[0])
    fill_ellipse(img, 22.5, 28.0, 19.5, 2.4, asphalt[1])
    fill_rect(img, 5, 27, 38, 29, asphalt[0])
    put_px(img, 39, 28, asphalt[1])
    put_px(img, 40, 27, asphalt[1])

    # 1. Far upturned ash runner (y~12.5 rail, sweeping up to curled prow at x=41, y=4..6)
    far_samples = []
    for i in range(40):
        t = i / 39.0
        pt = cubic_bezier((3.5, 10.6), (4.5, 12.5), (5.5, 12.5), (7.0, 12.5), t)
        far_samples.append((pt[0], pt[1], 1.55))
    for i in range(110):
        t = i / 109.0
        far_samples.append((7.0 + t * 26.5, 12.5, 1.65))
    for i in range(120):
        t = i / 119.0
        pt = cubic_bezier((33.5, 12.5), (37.8, 12.5), (41.3, 9.8), (41.5, 5.2), t)
        far_samples.append((pt[0], pt[1], 1.65 - 0.22 * t))
    for i in range(30):
        t = i / 29.0
        far_samples.append((41.5 - 1.1 * t, 5.2 - 0.6 * t, 1.38))

    far_mask, _ = build_runner_mask(far_samples, 48, 32)
    for (x, y) in far_mask:
        is_edge = any((x + dx, y + dy) not in far_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put_px(img, x, y, cedar[0])
        else:
            top_open = (x, y - 2) not in far_mask or (x > 36 and (x - 2, y) not in far_mask)
            if top_open:
                put_px(img, x, y, cream[4] if x < 30 else cedar[6])
            else:
                put_px(img, x, y, cedar[3] if x < 35 else cedar[2])

    # 2. Ash cross-beams & slatted sled deck connecting far runner and near runner
    # Left/rear cross-beam (x=7..11, y=13..24)
    fill_rect(img, 7, 13, 11, 24, cedar[0])
    for y in range(14, 24):
        put_px(img, 8, y, cream[4] if y < 19 else cedar[5])
        put_px(img, 9, y, cedar[5] if y % 3 != 0 else cedar[4])
        put_px(img, 10, y, cedar[3])
    # Right/front cross-beam (x=34..38, y=13..24)
    fill_rect(img, 34, 13, 38, 24, cedar[0])
    for y in range(14, 24):
        put_px(img, 35, y, cedar[6] if y < 18 else cedar[5])
        put_px(img, 36, y, cedar[4])
        put_px(img, 37, y, cedar[2])

    # 3. Squat square biscuit tin riding snugly between the two ash runners (x=12..33, y=2..24)
    # Front face of steel tin (x=12..33, y=15..24)
    fill_rect(img, 12, 15, 33, 24, steel[0])
    for y in range(16, 24):
        for x in range(13, 33):
            if y == 16:
                col = steel[6] if x <= 18 else (steel[5] if x <= 28 else steel[4])
            else:
                if x <= 18:
                    col = steel[5] if (x + y) % 7 == 0 else steel[4]
                elif x <= 27:
                    col = steel[3]
                elif x <= 31:
                    col = steel[2]
                else:
                    col = steel[1]
            put_px(img, x, y, col)
    # Stamped vertical tin corner seam lines
    for y in range(17, 24):
        put_px(img, 14, y, steel[5])
        put_px(img, 31, y, steel[1])

    # Open tin top mouth & side rims (x=12..33, y=8..15)
    fill_rect(img, 12, 8, 33, 15, steel[0])
    fill_rect(img, 14, 9, 31, 14, darkwood[0])
    for y in range(9, 15):
        put_px(img, 13, y, steel[5] if y <= 12 else steel[6])
        put_px(img, 32, y, steel[3] if y <= 12 else steel[4])

    # Plump round golden trail biscuits packed inside the tin under the half-open lid
    def draw_round_biscuit(cx, cy, rx, ry):
        b_mask = set()
        for py in range(9, 15):
            for px in range(14, 32):
                if ((px - cx) / rx) ** 2 + ((py - cy) / ry) ** 2 <= 1.0:
                    b_mask.add((px, py))
        for (px, py) in b_mask:
            if (px, py + 1) not in b_mask or (px + 1, py) not in b_mask:
                put_px(img, px, py, orange[2] if py < 14 else orange[1])
            elif px <= cx - 0.4 and py <= cy:
                put_px(img, px, py, orange[5])
            elif px >= cx + 0.8 or py >= cy + 0.7:
                put_px(img, px, py, orange[3])
            else:
                put_px(img, px, py, orange[4])
        # Classic biscuit docker pinhole dot in center
        icx, icy = int(round(cx)), int(round(cy))
        if (icx, icy) in b_mask:
            put_px(img, icx, icy, orange[2])

    # Back row of round biscuits
    for bcx in (17.2, 22.5, 27.8):
        draw_round_biscuit(bcx, 10.6, 2.5, 1.65)
    # Overlapping front row of 4 round biscuits clearly visible under lid
    for bcx in (16.0, 20.3, 24.7, 29.1):
        draw_round_biscuit(bcx, 12.7, 2.35, 1.75)

    # Warm shadow cast directly beneath the lifted front lip of the red lid onto biscuit tops
    for x in range(14, 32):
        cur = img.getpixel((x, 10))
        if cur in (orange[4], orange[5]):
            put_px(img, x, 10, orange[3])
        elif cur in (orange[2], orange[3]):
            put_px(img, x, 10, orange[1])

    # Half-open red tin lid angled upward (x=12..33, y=2..9)
    # Back hinge edge at y=2 (x=13..32), flaring slightly to lifted front lip at y=8..9 (x=12..33)
    for y in range(2, 10):
        x_left = 13 if y == 2 else 12
        x_right = 32 if y == 2 else 33
        for x in range(x_left, x_right + 1):
            if y == 2 or y == 9 or x == x_left or x == x_right:
                put_px(img, x, y, red[0])
            elif y == 8:
                # Lifted front vertical overhang lip of the red lid
                put_px(img, x, y, red[2] if x < 24 else red[1])
            elif y == 7:
                # Crisp lit front ridge of the half-open lid
                put_px(img, x, y, red[5] if x < 20 else (red[4] if x < 28 else red[3]))
            else:
                # 3/4 angled top plane of the red lid with embossed rectangular tin border
                if y == 3:
                    col = red[5] if x < 22 else red[4]
                elif (x in (14, 31) and 4 <= y <= 6) or (y in (4, 6) and 14 <= x <= 31):
                    col = red[2] if (y == 4 or x == 14) else red[4]
                else:
                    col = red[4] if (x + y < 29) else (red[3] if x < 29 else red[2])
                put_px(img, x, y, col)

    # 4. Wide leather strap cinching across the front face of the tin (x=11..34, y=18..21)
    fill_rect(img, 11, 18, 34, 21, floorwood[0])
    for x in range(12, 34):
        if x <= 18:
            top_c, bot_c = floorwood[4], floorwood[2]
        elif x <= 27:
            top_c, bot_c = floorwood[3], floorwood[2]
        else:
            top_c, bot_c = floorwood[2], floorwood[1]
        put_px(img, x, 19, top_c)
        put_px(img, x, 20, bot_c)

    # Center brass buckle on the wide leather strap (x=21..24, y=17..22)
    fill_rect(img, 21, 17, 24, 22, yellow[0])
    put_px(img, 21, 18, yellow[5])
    put_px(img, 22, 18, yellow[5])
    put_px(img, 23, 18, yellow[4])
    put_px(img, 24, 18, yellow[3])
    put_px(img, 21, 19, yellow[5])
    put_px(img, 21, 20, yellow[4])
    put_px(img, 24, 19, yellow[3])
    put_px(img, 24, 20, yellow[2])
    put_px(img, 21, 21, yellow[3])
    put_px(img, 22, 21, yellow[3])
    put_px(img, 23, 21, yellow[2])
    put_px(img, 24, 21, yellow[2])
    # Buckle prong and leather center
    put_px(img, 22, 19, yellow[4])
    put_px(img, 22, 20, yellow[3])
    put_px(img, 23, 19, floorwood[2])
    put_px(img, 23, 20, floorwood[1])

    # 5. Near upturned ash runner in foreground (y~25.0 rail, sweeping up to curled prow at x=44, y=11..14)
    near_samples = []
    for i in range(45):
        t = i / 44.0
        pt = cubic_bezier((4.0, 23.0), (5.2, 25.0), (6.4, 25.0), (8.0, 25.0), t)
        near_samples.append((pt[0], pt[1], 1.95))
    for i in range(130):
        t = i / 129.0
        near_samples.append((8.0 + t * 27.0, 25.0, 2.1))
    for i in range(140):
        t = i / 139.0
        pt = cubic_bezier((35.0, 25.0), (40.2, 25.0), (44.3, 21.2), (44.6, 13.0), t)
        near_samples.append((pt[0], pt[1], 2.1 - 0.35 * t))
    for i in range(35):
        t = i / 34.0
        near_samples.append((44.6 - 1.2 * t, 13.0 - 1.2 * t, 1.7))

    near_mask, _ = build_runner_mask(near_samples, 48, 32)
    for (x, y) in near_mask:
        is_edge = any((x + dx, y + dy) not in near_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put_px(img, x, y, cedar[0])
        else:
            # 3/4 top wood plane along upper/inner-left edge of the pale ash runner
            is_top_plane = ((x, y - 2) not in near_mask and x <= 39) or (x > 38 and (x - 2, y) not in near_mask)
            is_bot_shade = (x, y + 2) not in near_mask or (x > 40 and (x + 2, y) not in near_mask)
            if is_top_plane:
                if x < 28 or (x > 38 and y < 19):
                    col = cream[5] if (x % 5 != 0) else cedar[6]
                else:
                    col = cedar[6]
            elif is_bot_shade:
                col = cedar[3] if x < 34 else cedar[2]
            else:
                col = cedar[4] if (x + y) % 6 != 0 else cedar[5]
                if x > 38:
                    col = cedar[3]
            put_px(img, x, y, col)

    # Mortise dowel pins joining cross-beams to the near ash runner
    put_px(img, 9, 25, cedar[1])
    put_px(img, 36, 25, cedar[1])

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
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) not in locked palette")


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-tilted-bean-pot", (32, 32), draw_tilted_bean_pot()),
        ("fa-rush-rain-cape", (32, 32), draw_rush_rain_cape()),
        ("fa-trail-biscuit-sledge", (48, 32), draw_trail_biscuit_sledge()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()