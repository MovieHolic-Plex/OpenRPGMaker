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
VALID_RGBS = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put_px(px, x, y, color):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = color


def validate_sprite(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA image, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def draw_giants_lantern_cap():
    """
    fa-giants-lantern-cap (32x32):
    Big iron lantern cap in 3/4 top-down view: dome-shaped metal lid with a ring
    handle on top, broad flared rim resting flat, and evenly spaced small round
    vent holes all around its rim collar, with NO holes in the middle dome.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    kuro = PAL["kuro"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque ground contact shadow under the flared lid base
    for y in range(21, 31):
        for x in range(2, 31):
            d = ((x - 16.2) / 13.8) ** 2 + ((y - 24.4) / 5.8) ** 2
            if d <= 1.0:
                put_px(px, x, y, asphalt[0] if d > 0.80 else kuro[0])

    # Precompute solid lid body mask (flange + rim skirt + upper dome) for crisp 1px silhouette outline
    in_flange_bot = [[False] * 32 for _ in range(32)]
    in_flange_top = [[False] * 32 for _ in range(32)]
    in_skirt = [[False] * 32 for _ in range(32)]
    in_dome = [[False] * 32 for _ in range(32)]
    dome_norm = [[None] * 32 for _ in range(32)]

    # Broad flared base flange
    for y in range(16, 30):
        for x in range(2, 30):
            db = ((x - 15.5) / 13.5) ** 2 + ((y - 23.0) / 5.5) ** 2
            dt = ((x - 15.5) / 13.2) ** 2 + ((y - 21.9) / 5.2) ** 2
            if db <= 1.0:
                in_flange_bot[y][x] = True
            if dt <= 1.0:
                in_flange_top[y][x] = True

    # Cylindrical/sloped lower rim skirt where vent holes sit
    skirt_bounds = {}
    for x in range(4, 28):
        dx = abs(x - 15.5)
        if dx <= 11.5:
            ub = min(1.0, dx / 11.5)
            yb = 21.6 + 4.6 * math.sqrt(1.0 - ub * ub)
            if dx <= 11.0:
                ut = dx / 11.0
                yt = 17.6 + 4.2 * math.sqrt(1.0 - ut * ut)
            else:
                yt = 17.6 + (21.6 - 17.6) * ((dx - 11.0) / 0.5)
            skirt_bounds[x] = (yt, yb)
            for y in range(17, 27):
                if yt - 0.2 <= y <= yb + 0.35:
                    in_skirt[y][x] = True

    # Smooth 3D solid upper iron dome sitting above the rim skirt (NO holes in middle)
    # Projection: sy = 17.6 + 4.2 * Y - 7.8 * Z on unit hemisphere X^2 + Y^2 + Z^2 = 1, Z >= 0
    A, B = 4.2, -7.8
    M2 = A * A + B * B
    for y in range(8, 23):
        for x in range(4, 28):
            X = (x - 15.5) / 11.0
            if abs(X) > 1.0:
                continue
            R2 = 1.0 - X * X
            dy = y - 17.6
            if dy * dy <= M2 * R2:
                t = math.sqrt(max(0.0, M2 * R2 - dy * dy))
                Y = (A * dy + 7.8 * t) / M2
                Z = (B * dy + 4.2 * t) / M2
                if Z >= -0.02:
                    in_dome[y][x] = True
                    dome_norm[y][x] = (X, Y, max(0.0, Z))

    in_lid = [
        [
            in_flange_bot[y][x] or in_flange_top[y][x] or in_skirt[y][x] or in_dome[y][x]
            for x in range(32)
        ]
        for y in range(32)
    ]

    # 2. Render broad flared base flange
    for y in range(16, 30):
        for x in range(2, 30):
            if not (in_flange_bot[y][x] or in_flange_top[y][x]):
                continue
            lx = (15.5 - x) / 13.5
            dt = ((x - 15.5) / 13.2) ** 2 + ((y - 21.9) / 5.2) ** 2
            if in_flange_top[y][x]:
                if lx > 0.18 and y >= 21:
                    col = kuro[6] if dt > 0.72 else kuro[5]
                elif lx > -0.15:
                    col = kuro[5] if dt > 0.75 else kuro[4]
                elif lx > -0.55:
                    col = kuro[3]
                else:
                    col = kuro[2]
            else:
                # Front vertical thickness of the broad metal lip
                if lx > 0.20:
                    col = kuro[4]
                elif lx > -0.20:
                    col = kuro[3]
                elif lx > -0.55:
                    col = kuro[2]
                else:
                    col = kuro[1]
            put_px(px, x, y, col)

    # 3. Render rim skirt collar
    for x, (yt, yb) in skirt_bounds.items():
        for y in range(17, 27):
            if not in_skirt[y][x]:
                continue
            # Bottom junction crease where skirt meets horizontal base lip
            if y >= yb - 0.55:
                col = kuro[1] if x <= 19 else kuro[0]
            else:
                if x <= 6:
                    col = kuro[4]
                elif x <= 12:
                    col = kuro[5]
                elif x <= 17:
                    col = kuro[4]
                elif x <= 21:
                    col = kuro[3]
                elif x <= 24:
                    col = kuro[2]
                else:
                    col = kuro[1]
            put_px(px, x, y, col)

    # 4. Render smooth solid upper dome with top-left lighting (zero holes in dome)
    Lx, Ly, Lz = -0.52, 0.35, 0.78
    Llen = math.sqrt(Lx * Lx + Ly * Ly + Lz * Lz)
    Lx, Ly, Lz = Lx / Llen, Ly / Llen, Lz / Llen

    for y in range(8, 23):
        for x in range(4, 28):
            if not in_dome[y][x]:
                continue
            nx, ny, nz = dome_norm[y][x]
            ndotl = nx * Lx + ny * Ly + nz * Lz

            # Rolled seam collar separating solid dome from lower vent rim
            yt_seam = skirt_bounds[x][0] if x in skirt_bounds else 18.0
            if y >= yt_seam - 0.55 and ny > 0.15:
                col = kuro[2] if x <= 18 else kuro[1]
            elif y >= yt_seam - 1.45 and ny > 0.15 and 7 <= x <= 15:
                col = kuro[6] if x <= 12 else kuro[5]
            else:
                if ndotl > 0.89:
                    col = kuro[7]
                elif ndotl > 0.74:
                    col = kuro[6]
                elif ndotl > 0.50:
                    col = kuro[5]
                elif ndotl > 0.22:
                    col = kuro[4]
                elif ndotl > -0.06:
                    col = kuro[3]
                elif ndotl > -0.34:
                    col = kuro[2]
                else:
                    col = kuro[1]
            put_px(px, x, y, col)

    # Apply crisp 1px outer silhouette outline in darkest iron shade (kuro[0])
    for y in range(8, 30):
        for x in range(2, 30):
            if not in_lid[y][x]:
                continue
            is_edge = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if not (0 <= nx < 32 and 0 <= ny < 32) or not in_lid[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                put_px(px, x, y, kuro[0])

    # 5. Evenly spaced small round vent holes all around the lower rim skirt
    # 7 holes curving around the front arc (foreshortened 1x2 at far sides, 2x2 across front)
    # Far-left foreshortened rim hole (x=5)
    put_px(px, 5, 20, kuro[0])
    put_px(px, 5, 21, kuro[0])
    put_px(px, 6, 21, kuro[5])

    # 5 front-arc 2x2 round vent holes evenly spaced around the rim curve
    front_vent_holes = [
        (7, 22, kuro[6]),
        (11, 23, kuro[6]),
        (15, 23, kuro[5]),
        (19, 23, kuro[4]),
        (23, 22, kuro[3]),
    ]
    for hx, hy, glint in front_vent_holes:
        put_px(px, hx, hy, kuro[0])
        put_px(px, hx + 1, hy, kuro[0])
        put_px(px, hx, hy + 1, kuro[0])
        put_px(px, hx + 1, hy + 1, kuro[1])  # inner rim thickness catching faint light
        put_px(px, hx + 1, hy + 2, glint)    # subtle lower rim highlight

    # Far-right foreshortened rim hole (x=26)
    put_px(px, 26, 20, kuro[0])
    put_px(px, 26, 21, kuro[0])

    # 6. Raised circular top mounting boss at dome crown (cx=15.5, cy=10.2)
    for y in range(9, 13):
        for x in range(12, 20):
            db = ((x - 15.5) / 3.8) ** 2 + ((y - 10.3) / 1.7) ** 2
            if db <= 1.0:
                if db > 0.72 and y >= 10:
                    put_px(px, x, y, kuro[1] if x <= 16 else kuro[0])
                elif x <= 14:
                    put_px(px, x, y, kuro[6])
                elif x <= 16:
                    put_px(px, x, y, kuro[5])
                elif x <= 18:
                    put_px(px, x, y, kuro[3])
                else:
                    put_px(px, x, y, kuro[2])

    # 7. Sturdy iron ring handle standing upright on top of the lid (x=11..20, y=1..9)
    # Row y=1: outer top outline
    for x in range(14, 18):
        put_px(px, x, 1, kuro[0])

    # Row y=2: upper arch of ring
    ring_row_2 = {
        12: kuro[0], 13: kuro[6], 14: kuro[7], 15: kuro[6],
        16: kuro[5], 17: kuro[5], 18: kuro[3], 19: kuro[0],
    }
    for x, c in ring_row_2.items():
        put_px(px, x, 2, c)

    # Row y=3: inner hole top outline
    ring_row_3 = {
        11: kuro[0], 12: kuro[6], 13: kuro[5],
        14: kuro[0], 15: kuro[0], 16: kuro[0], 17: kuro[0],
        18: kuro[4], 19: kuro[2], 20: kuro[0],
    }
    for x, c in ring_row_3.items():
        put_px(px, x, 3, c)

    # Rows y=4..6: left & right vertical ring sides with open transparent center hole (x=14..17)
    left_shades = [kuro[7], kuro[6], kuro[5]]
    right_shades = [kuro[4], kuro[3], kuro[2]]
    for idx, y in enumerate((4, 5, 6)):
        put_px(px, 11, y, kuro[0])
        put_px(px, 12, y, left_shades[idx])
        put_px(px, 13, y, kuro[0])
        for hx in range(14, 18):
            put_px(px, hx, y, (0, 0, 0, 0))
        put_px(px, 18, y, kuro[0])
        put_px(px, 19, y, right_shades[idx])
        put_px(px, 20, y, kuro[0])

    # Row y=7: inner hole bottom outline
    ring_row_7 = {
        11: kuro[0], 12: kuro[4], 13: kuro[3],
        14: kuro[0], 15: kuro[0], 16: kuro[0], 17: kuro[0],
        18: kuro[3], 19: kuro[2], 20: kuro[0],
    }
    for x, c in ring_row_7.items():
        put_px(px, x, 7, c)

    # Row y=8: lower ring curve & eye-bolt clamp collar
    ring_row_8 = {
        12: kuro[0], 13: kuro[3], 14: kuro[5], 15: kuro[5],
        16: kuro[4], 17: kuro[3], 18: kuro[2], 19: kuro[0],
    }
    for x, c in ring_row_8.items():
        put_px(px, x, 8, c)

    # Row y=9..10: iron bracket anchoring ring into top boss
    bracket_9 = {13: kuro[0], 14: kuro[6], 15: kuro[5], 16: kuro[4], 17: kuro[2], 18: kuro[0]}
    for x, c in bracket_9.items():
        put_px(px, x, 9, c)
    bracket_10 = {14: kuro[5], 15: kuro[4], 16: kuro[3], 17: kuro[1]}
    for x, c in bracket_10.items():
        put_px(px, x, 10, c)

    return img


def draw_guardroom_helmet_cubby():
    """
    fa-guardroom-helmet-cubby (32x32):
    Wooden bench in strict 3/4 top-down view with an open cubby under the seat
    holding a folded cloth and a pair of gloves; a plain round iron helmet sits
    on top of the bench seen from the side.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    steel = PAL["steel"]
    blue = PAL["blue"]
    straw = PAL["straw"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the bench legs and lower cubby
    draw.rectangle([3, 29, 29, 29], fill=asphalt[0])
    draw.rectangle([2, 30, 6, 30], fill=asphalt[0])
    draw.rectangle([25, 30, 29, 30], fill=asphalt[0])
    put_px(px, 2, 29, asphalt[1])
    put_px(px, 30, 29, asphalt[1])

    # 2. Wooden bench top seat plane (y=10..17, ~40% of bench height for clear 3/4 top-down view)
    # Subtle 1px 3/4 foreshortening from back edge (x=3..28 at y=10..12) to front (x=2..29 at y=13..17)
    for y in range(10, 18):
        x_left = 3 if y <= 12 else 2
        x_right = 28 if y <= 12 else 29
        for x in range(x_left, x_right + 1):
            if y == 10 or x == x_left or x == x_right:
                put_px(px, x, y, wood[0])
            elif y == 14:
                # Plank seam dividing rear and front oak seat boards
                put_px(px, x, y, wood[3] if x <= 18 else wood[2])
            elif y == 17:
                # Bright top-front bevel edge of the wooden bench seat
                if x <= 14:
                    put_px(px, x, y, cedar[5])
                elif x <= 22:
                    put_px(px, x, y, cedar[4])
                else:
                    put_px(px, x, y, wood[5])
            else:
                # Warm oak top planks shaded from top-left to right
                if x <= 11:
                    col = cedar[4] if y in (11, 15) else wood[6]
                elif x <= 20:
                    col = wood[6] if y in (11, 15) else wood[5]
                else:
                    col = wood[5] if y in (11, 15) else wood[4]
                put_px(px, x, y, col)

    # Subtle wood grain streaks on visible right & front seat boards
    for gx, gy, gc in [
        (21, 12, cedar[4]), (22, 12, cedar[4]), (24, 13, wood[4]), (25, 13, wood[4]),
        (21, 16, cedar[4]), (22, 16, cedar[4]), (26, 15, wood[3]), (27, 15, wood[3]),
        (4, 15, cedar[5]), (5, 15, cedar[5]), (9, 16, wood[5]), (10, 16, wood[5]),
    ]:
        put_px(px, gx, gy, gc)

    # 3. Bench seat overhanging front edge (y=18..19, x=2..29)
    for x in range(2, 30):
        if x in (2, 29):
            put_px(px, x, 18, wood[0])
            put_px(px, x, 19, wood[0])
        else:
            if x <= 14:
                put_px(px, x, 18, wood[5])
                put_px(px, x, 19, wood[1])
            elif x <= 22:
                put_px(px, x, 18, wood[4])
                put_px(px, x, 19, wood[0])
            else:
                put_px(px, x, 18, wood[3])
                put_px(px, x, 19, wood[0])
    put_px(px, 3, 18, cedar[4])

    # 4. Lower bench frame, sturdy side legs, and open cubby (y=20..29, x=3..28)
    # Left leg (x=3..5, y=20..29)
    for y in range(20, 30):
        put_px(px, 3, y, wood[0])
        if y == 29:
            put_px(px, 4, y, wood[0])
            put_px(px, 5, y, wood[0])
        elif y == 20:
            put_px(px, 4, y, wood[2])
            put_px(px, 5, y, wood[0])
        else:
            put_px(px, 4, y, wood[5] if y <= 26 else wood[4])
            put_px(px, 5, y, wood[1] if y <= 26 else wood[2])

    # Right leg (x=26..28, y=20..29)
    for y in range(20, 30):
        put_px(px, 28, y, wood[0])
        if y == 29:
            put_px(px, 26, y, wood[0])
            put_px(px, 27, y, wood[0])
        elif y == 20:
            put_px(px, 26, y, wood[0])
            put_px(px, 27, y, wood[1])
        else:
            put_px(px, 26, y, wood[0])
            put_px(px, 27, y, wood[3] if y <= 26 else wood[2])

    # Cubby bottom shelf front thickness (y=27..28, x=5..26)
    for x in range(6, 26):
        put_px(px, x, 27, wood[4] if x <= 16 else wood[3])
        put_px(px, x, 28, wood[0])
    put_px(px, 5, 28, wood[0])
    put_px(px, 26, 28, wood[0])

    # Open cubby recessed interior (x=6..25, y=20..26)
    for y in range(20, 27):
        for x in range(6, 26):
            if y == 20:
                col = darkwood[0]  # deep cast shadow directly under seat
            elif y <= 23:
                col = darkwood[1] if (y == 21 or x == 6) else darkwood[2]
            elif y == 24:
                col = darkwood[2] if x == 6 else darkwood[3]
            elif y == 25:
                col = darkwood[4]
            else:
                col = wood[3] if x <= 17 else wood[2]
            put_px(px, x, y, col)

    # 5. Items inside the open cubby:
    # (A) Folded blue cloth on the left side of the cubby (x=7..12, y=21..26)
    for x in range(8, 12):
        put_px(px, x, 21, blue[2])
    cloth_rows = {
        22: {7: blue[1], 8: blue[5], 9: blue[5], 10: blue[5], 11: blue[4], 12: blue[1]},
        23: {7: blue[0], 8: blue[4], 9: blue[4], 10: blue[4], 11: blue[3], 12: blue[0]},
        24: {7: blue[0], 8: blue[3], 9: blue[1], 10: blue[1], 11: blue[1], 12: blue[0]},
        25: {7: blue[0], 8: blue[4], 9: blue[4], 10: blue[3], 11: blue[2], 12: blue[0]},
        26: {8: blue[0], 9: blue[0], 10: blue[0], 11: blue[0]},
    }
    for y, row_map in cloth_rows.items():
        for x, c in row_map.items():
            put_px(px, x, y, c)

    # (B) Pair of tan leather gloves side by side on the right side of the cubby (x=14..24, y=21..26)
    # Left glove (x=14..18) and Right glove (x=20..24) separated by crisp outline at x=19
    glove_rows = {
        # Back cuff openings
        21: {
            15: straw[0], 16: straw[2], 17: straw[2], 18: straw[0],
            20: straw[0], 21: straw[2], 22: straw[2], 23: straw[0],
        },
        # Flared wrist cuffs
        22: {
            15: straw[0], 16: straw[5], 17: straw[4], 18: straw[3],
            19: straw[0],
            20: straw[4], 21: straw[4], 22: straw[3], 23: straw[0],
        },
        # Wrists & outer thumbs starting
        23: {
            14: straw[0], 15: straw[4], 16: straw[3], 17: straw[4], 18: straw[3],
            19: straw[0],
            20: straw[4], 21: straw[4], 22: straw[3], 23: straw[3], 24: straw[0],
        },
        # Hand backs + outer thumbs with thumb creases
        24: {
            14: straw[0], 15: straw[5], 16: straw[1], 17: straw[5], 18: straw[4],
            19: straw[0],
            20: straw[4], 21: straw[3], 22: straw[1], 23: straw[4], 24: straw[0],
        },
        # Extended fingers with finger split creases
        25: {
            15: straw[0], 16: straw[5], 17: straw[2], 18: straw[4],
            19: straw[0],
            20: straw[4], 21: straw[2], 22: straw[3], 23: straw[0],
        },
        # Fingertip outlines resting on cubby floor
        26: {
            16: straw[0], 17: straw[0], 18: straw[0],
            20: straw[0], 21: straw[0], 22: straw[0],
        },
    }
    for y, row_map in glove_rows.items():
        for x, c in row_map.items():
            put_px(px, x, y, c)

    # 6. Plain round iron helmet sitting on top of the bench, seen from the side (facing right)
    # Contact shadow of helmet on the oak bench seat top plane
    for x in range(7, 19):
        put_px(px, x, 14, wood[1] if x >= 15 else wood[2])
    for x in range(7, 17):
        put_px(px, x, 15, wood[3])
    for x in range(16, 19):
        put_px(px, x, 13, wood[2])

    # Side-profile round steel helmet (x=5..20, y=2..14):
    # Smooth solid dome above, lower rolled neck rim on back-left (y=13..14),
    # raised front brow visor rim on right (y=10..11) — unmistakable side silhouette, zero holes.
    helmet_rows = {
        2: {10: steel[0], 11: steel[0], 12: steel[0], 13: steel[0], 14: steel[0], 15: steel[0]},
        3: {
            8: steel[0], 9: steel[0], 10: steel[5], 11: steel[6], 12: steel[5],
            13: steel[5], 14: steel[4], 15: steel[4], 16: steel[0], 17: steel[0],
        },
        4: {
            7: steel[0], 8: steel[5], 9: steel[6], 10: steel[6], 11: steel[6], 12: steel[5],
            13: steel[5], 14: steel[4], 15: steel[4], 16: steel[3], 17: steel[3], 18: steel[0],
        },
        5: {
            6: steel[0], 7: steel[4], 8: steel[6], 9: steel[6], 10: steel[6], 11: steel[5],
            12: steel[5], 13: steel[4], 14: steel[4], 15: steel[3], 16: steel[3], 17: steel[2],
            18: steel[2], 19: steel[0],
        },
        6: {
            6: steel[0], 7: steel[4], 8: steel[5], 9: steel[5], 10: steel[5], 11: steel[4],
            12: steel[4], 13: steel[4], 14: steel[3], 15: steel[3], 16: steel[3], 17: steel[2],
            18: steel[2], 19: steel[0],
        },
        7: {
            6: steel[0], 7: steel[4], 8: steel[5], 9: steel[4], 10: steel[4], 11: steel[4],
            12: steel[4], 13: steel[3], 14: steel[3], 15: steel[3], 16: steel[2], 17: steel[2],
            18: steel[1], 19: steel[0],
        },
        8: {
            6: steel[0], 7: steel[4], 8: steel[4], 9: steel[4], 10: steel[3], 11: steel[3],
            12: steel[3], 13: steel[3], 14: steel[2], 15: steel[2], 16: steel[2], 17: steel[2],
            18: steel[1], 19: steel[0],
        },
        9: {
            6: steel[0], 7: steel[3], 8: steel[3], 9: steel[3], 10: steel[3], 11: steel[2],
            12: steel[2], 13: steel[2], 14: steel[2], 15: steel[3], 16: steel[4], 17: steel[4],
            18: steel[3], 19: steel[2], 20: steel[0],
        },
        10: {
            6: steel[0], 7: steel[2], 8: steel[2], 9: steel[2], 10: steel[2], 11: steel[3],
            12: steel[3], 13: steel[3], 14: steel[2], 15: steel[4], 16: steel[5], 17: steel[5],
            18: steel[4], 19: steel[3], 20: steel[0],
        },
        11: {
            5: steel[0], 6: steel[4], 7: steel[4], 8: steel[4], 9: steel[6], 10: steel[4],
            11: steel[4], 12: steel[5], 13: steel[3], 14: steel[3], 15: steel[4],
            16: steel[0], 17: steel[0], 18: steel[0], 19: steel[0], 20: steel[0],
        },
        12: {
            5: steel[0], 6: steel[5], 7: steel[4], 8: steel[4], 9: steel[4], 10: steel[3],
            11: steel[3], 12: steel[3], 13: steel[3], 14: steel[4], 15: steel[0],
            16: steel[1], 17: steel[1], 18: steel[0],
        },
        13: {
            5: steel[0], 6: steel[4], 7: steel[5], 8: steel[4], 9: steel[4], 10: steel[4],
            11: steel[3], 12: steel[3], 13: steel[2], 14: steel[2], 15: steel[0],
        },
        14: {
            6: steel[0], 7: steel[0], 8: steel[0], 9: steel[0], 10: steel[0],
            11: steel[0], 12: steel[0], 13: steel[0], 14: steel[0],
        },
    }
    for y, row_map in helmet_rows.items():
        for x, c in row_map.items():
            put_px(px, x, y, c)

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-giants-lantern-cap": draw_giants_lantern_cap(),
        "fa-guardroom-helmet-cubby": draw_guardroom_helmet_cubby(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, expected_size=(32, 32))
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()