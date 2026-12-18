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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def C(ramp, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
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


def draw_ellipse_shadow(img, cx, cy, rx, ry, outer_col, inner_col):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / max(0.5, rx)
            dy = (y - cy) / max(0.5, ry)
            d2 = dx * dx + dy * dy
            if d2 <= 0.52:
                put(img, x, y, inner_col)
            elif d2 <= 1.0:
                put(img, x, y, outer_col)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")


def draw_slipper_bath():
    """fa-elven-beech-leaf-slipper-bath (48x32):
    Pale green bathing tub curling up to a slipper point at the left end,
    broad beech-leaf-shaped opening with clear bathwater, and a gold midrib
    running down its near side.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # 1. Floor contact shadow (opaque dark ramp shades)
    draw_ellipse_shadow(img, 25.0, 27.6, 15.5, 2.1, C("pavement", 0), C("ink", 0))

    # Column geometry x -> (y_back, y_front, y_bot)
    # Includes subtle beech-leaf margin scallops along the broad opening
    cols = {
        2: (4, 5, 6),
        3: (3, 5, 8),
        4: (3, 6, 11),
        5: (4, 8, 14),
        6: (4, 9, 16),
        7: (5, 11, 18),
        8: (5, 12, 20),
        9: (6, 13, 22),
        10: (6, 14, 23),
        11: (6, 14, 24),
        12: (6, 15, 25),
        13: (6, 15, 25),
        14: (5, 16, 26),
        15: (6, 16, 26),
        16: (6, 16, 26),
        17: (6, 16, 26),
        18: (5, 17, 26),
        19: (5, 17, 26),
        20: (5, 17, 27),
        21: (6, 17, 27),
        22: (6, 17, 27),
        23: (5, 18, 27),
        24: (5, 18, 27),
        25: (6, 17, 27),
        26: (6, 17, 27),
        27: (6, 17, 27),
        28: (5, 18, 27),
        29: (6, 18, 27),
        30: (6, 17, 27),
        31: (6, 17, 27),
        32: (6, 17, 27),
        33: (6, 17, 26),
        34: (7, 17, 26),
        35: (7, 16, 26),
        36: (7, 16, 25),
        37: (8, 16, 25),
        38: (8, 15, 24),
        39: (9, 15, 23),
        40: (10, 14, 22),
        41: (10, 14, 20),
        42: (11, 13, 18),
        43: (12, 13, 16),
    }

    # 2. Interior basin, back rim, slipper slope, and bathwater
    for x in range(2, 44):
        yb, yf, ybot = cols[x]
        # Back rim top outline & rolled highlight
        put(img, x, yb, C("midori", 0))
        if yb + 1 <= yf:
            rim_col = C("midori", 7) if x <= 25 else (C("midori", 6) if x <= 37 else C("midori", 5))
            put(img, x, yb + 1, rim_col)

        # Interior between back rim and front rim
        for y in range(yb + 2, yf):
            # Inner back wall overhang above water
            water_y = max(yb + 3, 9)
            if x < 11:
                # Sloping pale-green ceramic slipper backrest
                t = (y - (yb + 2)) / max(1.0, (yf - (yb + 2)))
                if y == yb + 2:
                    col = C("midori", 3)
                elif abs(y - ((yb + yf) // 2)) == 0 and x >= 5:
                    col = C("midori", 4)  # subtle inner leaf center crease
                elif t < 0.55:
                    col = C("midori", 6) if x <= 8 else C("midori", 5)
                else:
                    col = C("midori", 5) if x <= 8 else C("midori", 4)
                put(img, x, y, col)
            else:
                # Curved meniscus where water laps against the left slipper backrest
                meniscus_x = 11 + int(max(0, 11 - y) * 0.8)
                if y < water_y or x < meniscus_x:
                    if y == yb + 2:
                        put(img, x, y, C("midori", 2) if x > 28 else C("midori", 3))
                    else:
                        put(img, x, y, C("midori", 4) if x <= 22 else C("midori", 3))
                else:
                    # Clear bathwater inside leaf opening
                    if y == water_y or x == meniscus_x:
                        put(img, x, y, C("glass", 5) if x < 34 else C("glass", 4))
                    elif y == water_y + 1:
                        put(img, x, y, C("glass", 2) if x > 24 else C("glass", 3))
                    elif y >= yf - 1:
                        put(img, x, y, C("glass", 4))
                    else:
                        put(img, x, y, C("glass", 3) if (x + y) % 5 != 0 else C("glass", 4))

    # Crisp bathwater surface sparkles
    for sx, sy, l in [(15, 11, 5), (24, 11, 6), (19, 14, 5), (31, 13, 4)]:
        for dx in range(l):
            if cols[sx + dx][0] + 3 <= sy < cols[sx + dx][1] - 1:
                put(img, sx + dx, sy, C("glass", 6) if dx in (1, 2) else C("glass", 5))

    # 3. Near-side pale-green leaf hull and rolled front rim
    for x in range(2, 44):
        yb, yf, ybot = cols[x]
        prev_top, _, prev_bot = cols.get(x - 1, (ybot + 1, ybot + 1, yb - 1))
        next_top, _, next_bot = cols.get(x + 1, (ybot + 1, ybot + 1, yb - 1))

        for y in range(yf, ybot + 1):
            # Watertight outer hull outline check
            is_outer = (
                y == ybot
                or x == 2
                or x == 43
                or y > prev_bot
                or y > next_bot
                or y < prev_top
                or y < next_top
            )
            if is_outer and y > yf:
                # Top-left slipper curve gets dark-mid outline, bottom/right gets darkest midori[0]
                if x <= 6 and y < ybot - 1 and y > prev_bot:
                    put(img, x, y, C("midori", 0))
                else:
                    put(img, x, y, C("midori", 0))
                continue

            if y == yf:
                # Top of near rolled leaf rim (catches bright top-left light)
                if x == 2 or x == 43:
                    put(img, x, y, C("midori", 0))
                elif x <= 26:
                    put(img, x, y, C("midori", 7))
                elif x <= 38:
                    put(img, x, y, C("midori", 6))
                else:
                    put(img, x, y, C("midori", 5))
            elif y == yf + 1:
                # Lower lip of rolled rim
                if x <= 18:
                    put(img, x, y, C("midori", 6))
                elif x <= 34:
                    put(img, x, y, C("midori", 5))
                else:
                    put(img, x, y, C("midori", 4))
            else:
                # Convex pale-green exterior tub wall
                span = max(1, ybot - (yf + 2))
                vt = (y - (yf + 2)) / span  # 0 at top under rim, 1 at bottom
                ht = (x - 3) / 40.0         # 0 at left slipper, 1 at right stem

                if y == ybot - 1:
                    shade = 1 if ht > 0.45 else 2
                elif y == yf + 2 and 11 <= x <= 38:
                    # Subtle undercut crease right beneath rolled leaf rim
                    shade = 4 if ht < 0.55 else 3
                else:
                    lum = 1.0 - 0.52 * vt - 0.48 * ht
                    if x <= 10 and vt < 0.45:
                        shade = 7 if lum > 0.78 else 6
                    elif lum > 0.70:
                        shade = 6
                    elif lum > 0.50:
                        shade = 5
                    elif lum > 0.34:
                        shade = 4
                    elif lum > 0.18:
                        shade = 3
                    else:
                        shade = 2
                put(img, x, y, C("midori", shade))

    # 4. Subtle beech-leaf lateral ribs branching diagonally off the midrib line
    y_mid = {}
    for x in range(3, 44):
        _, yf, ybot = cols[x]
        y_mid[x] = int(round(0.46 * yf + 0.54 * ybot))

    for rx in (14, 20, 26, 32, 37):
        my = y_mid[rx]
        # Upper lateral vein angling up-left toward leaf rim scallops
        for step in range(1, 5):
            vx = rx - step
            vy = my - 1 - step
            if vx in cols and cols[vx][1] + 2 <= vy < y_mid.get(vx, 99) - 1:
                put(img, vx, vy, C("midori", 6) if vx < 28 else C("midori", 5))
                if vy + 1 < y_mid.get(vx, 99) - 1:
                    put(img, vx, vy + 1, C("midori", 3) if vx < 30 else C("midori", 2))
        # Short lower lateral vein angling down-left
        for step in range(1, 4):
            vx = rx - step
            vy = my + 1 + (step // 2)
            if vx in cols and y_mid.get(vx, 0) + 1 < vy <= cols[vx][2] - 2:
                put(img, vx, vy, C("midori", 4) if vx < 28 else C("midori", 3))

    # 5. Sculpted gold leaf-scroll feet under the tub belly
    for fx, dir_sign in [(15, -1), (34, 1)]:
        # Small curled golden paw/tendril foot
        hline(img, fx - 2, fx + 2, 28, C("yellow", 0))
        put(img, fx - 2, 27, C("yellow", 0))
        put(img, fx + 2, 27, C("yellow", 0))
        put(img, fx - 1, 27, C("yellow", 4) if dir_sign < 0 else C("yellow", 3))
        put(img, fx, 27, C("yellow", 3))
        put(img, fx + 1, 27, C("yellow", 2) if dir_sign > 0 else C("yellow", 3))
        put(img, fx + dir_sign * 2, 26, C("yellow", 4) if dir_sign < 0 else C("yellow", 2))
        put(img, fx + dir_sign * 3, 27, C("yellow", 0))

    # 6. Bold gold midrib running continuously down the near side from slipper point to petiole stem
    put(img, 2, 5, C("yellow", 0))
    put(img, 3, 5, C("yellow", 5))
    put(img, 3, 6, C("yellow", 3))

    for x in range(3, 44):
        ym = y_mid[x]
        prev_ym = y_mid.get(x - 1, ym)
        y_top_rib = min(ym - 1, prev_ym)
        _, yf, ybot = cols[x]

        hi_idx = 5 if x <= 19 else (4 if x <= 34 else 3)
        lo_idx = 3 if x <= 23 else (2 if x <= 38 else 1)

        for ry in range(max(yf + 1, y_top_rib), min(ybot, ym) + 1):
            if ry < ym:
                put(img, x, ry, C("yellow", hi_idx))
            else:
                put(img, x, ry, C("yellow", lo_idx))

        # Crisp relief shadow directly beneath gold midrib
        if ym + 1 < ybot:
            put(img, x, ym + 1, C("yellow", 0) if x >= 34 else C("midori", 2))
        elif ym == ybot:
            put(img, x, ym, C("yellow", 0))

    # Protruding golden leaf-petiole stem finial on the right end (x = 43..45)
    put(img, 43, 13, C("yellow", 0))
    put(img, 44, 13, C("yellow", 0))
    put(img, 45, 13, C("yellow", 0))
    put(img, 43, 14, C("yellow", 4))
    put(img, 44, 14, C("yellow", 3))
    put(img, 45, 14, C("yellow", 1))
    put(img, 46, 14, C("yellow", 0))
    put(img, 43, 15, C("yellow", 2))
    put(img, 44, 15, C("yellow", 1))
    put(img, 45, 15, C("yellow", 0))
    put(img, 44, 16, C("yellow", 0))

    return img


def draw_linen_cart():
    """fa-elven-split-pod-linen-cart (48x32):
    Two curved green pod halves forming the sides of a low birch cart,
    framing three cream linen rolls above a pair of solid wooden wheels.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # 1. Floor contact shadow under wheels & chassis
    draw_ellipse_shadow(img, 25.0, 28.2, 17.5, 2.0, C("pavement", 0), C("ink", 0))

    # 2. Far-side solid wooden wheel peeks (3/4 depth behind birch chassis)
    for fcx in (18, 38):
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if dx * dx + dy * dy <= 5:
                    col = C("wood", 0) if (dx * dx + dy * dy >= 3 or dy == 2) else C("wood", 1)
                    put(img, fcx + dx, 24 + dy, col)

    # 3. Back curved green pod half (far side wall of the split seed pod)
    back_pod_top = {}
    for x in range(5, 45):
        if x in (5, 44):
            back_pod_top[x] = 8
        elif x in (6, 43):
            back_pod_top[x] = 7
        elif x in (7, 8, 41, 42):
            back_pod_top[x] = 6
        elif x in (9, 10, 11, 38, 39, 40):
            back_pod_top[x] = 5
        else:
            back_pod_top[x] = 4

    for x, yt in back_pod_top.items():
        put(img, x, yt, C("foliage", 0))
        rim_shade = 6 if x <= 28 else 5
        put(img, x, yt + 1, C("foliage", rim_shade))
        # Concave shaded interior of the back green pod half
        for y in range(yt + 2, 15):
            if y == yt + 2:
                put(img, x, y, C("foliage", 3) if x <= 24 else C("foliage", 2))
            else:
                put(img, x, y, C("foliage", 2) if x <= 20 else C("foliage", 1))

    # 4. Three plump cream linen rolls nestled side-by-side inside the pod halves
    roll_centers = [15, 25, 35]
    for idx, cx in enumerate(roll_centers):
        # Back rounded end of cylinder (y = 5..6)
        hline(img, cx - 2, cx + 2, 5, C("cream", 0))
        put(img, cx - 3, 6, C("cream", 0))
        put(img, cx - 2, 6, C("cream", 5))
        put(img, cx - 1, 6, C("cream", 6))
        put(img, cx, 6, C("cream", 6))
        put(img, cx + 1, 6, C("cream", 5))
        put(img, cx + 2, 6, C("cream", 4))
        put(img, cx + 3, 6, C("cream", 0))

        # Top cylindrical cloth barrel sloping forward in 3/4 view (y = 7..10)
        barrel_shades = [0, 5, 6, 6, 5, 4, 3, 2, 0]
        for y in range(7, 11):
            for i, dx in enumerate(range(-4, 5)):
                s = barrel_shades[i]
                # Soften inner left seam slightly except at outer silhouette
                if dx == -4 and idx > 0:
                    s = 1
                # Subtle woven band / linen texture fold at y == 8
                if y == 8 and dx in (-1, 1) and s >= 4:
                    s -= 1
                put(img, cx + dx, y, C("cream", s))

        # Front circular spiral-rolled end face (y = 10..14) peeking above front pod wall
        # Row y=10: soft front bevel separating top plane from spiral end face
        spiral_rows = {
            10: [(-3, 2), (-2, 3), (-1, 4), (0, 4), (1, 3), (2, 2), (3, 1)],
            11: [(-4, 0), (-3, 4), (-2, 6), (-1, 2), (0, 1), (1, 2), (2, 5), (3, 3), (4, 0)],
            12: [(-4, 0), (-3, 5), (-2, 5), (-1, 1), (0, 6), (1, 5), (2, 1), (3, 3), (4, 0)],
            13: [(-4, 0), (-3, 4), (-2, 4), (-1, 5), (0, 2), (1, 1), (2, 4), (3, 2), (4, 0)],
            14: [(-3, 3), (-2, 3), (-1, 4), (0, 3), (1, 2), (2, 3), (3, 1)],
        }
        for y, row_pts in spiral_rows.items():
            for dx, s in row_pts:
                if dx == -4 and idx > 0:
                    s = 1
                put(img, cx + dx, y, C("cream", s))

    # 5. Low pale-birch cart handle on left (drawn before front pod tip overlaps joint)
    # Far handle bar (3/4 upper-back strut)
    far_handle = [(8, 15), (7, 14), (6, 13), (5, 12), (4, 11), (3, 11)]
    for hx, hy in far_handle:
        put(img, hx, hy - 1, C("stone", 0))
        put(img, hx, hy, C("stone", 5))
        put(img, hx, hy + 1, C("stone", 0))

    # Near handle bar & crossbar grip (3/4 lower-front strut)
    near_handle = [(8, 18), (7, 17), (6, 16), (5, 15), (4, 14), (3, 13), (2, 13)]
    for hx, hy in near_handle:
        put(img, hx, hy - 1, C("stone", 0))
        put(img, hx, hy, C("stone", 6))
        put(img, hx, hy + 1, C("stone", 4))
        put(img, hx, hy + 2, C("stone", 0))

    # Crossbar connecting far & near birch shafts at x = 1..3
    put(img, 2, 11, C("stone", 0))
    put(img, 3, 12, C("stone", 5))
    put(img, 2, 12, C("stone", 6))
    put(img, 1, 12, C("stone", 0))
    put(img, 1, 13, C("stone", 0))
    put(img, 1, 14, C("stone", 0))

    # 6. Low birch cart deck / cradle rail beneath the pod halves (x = 7..42, y = 17..23)
    for x in range(7, 43):
        y_rail_top = 19
        if x <= 10:
            y_rail_top = 16 + (x - 7)
        elif x >= 39:
            y_rail_top = 19 - (x - 39)

        y_rail_bot = 22
        if x in (7, 42):
            y_rail_bot = 20
        elif x in (8, 41):
            y_rail_bot = 21

        for y in range(y_rail_top, y_rail_bot + 1):
            if y == y_rail_top or y == y_rail_bot or x in (7, 42):
                put(img, x, y, C("stone", 0))
            elif y == y_rail_top + 1:
                put(img, x, y, C("stone", 6) if x <= 26 else C("stone", 5))
            else:
                put(img, x, y, C("stone", 5) if x <= 24 else C("stone", 4))

    # Characteristic dark horizontal birch-bark lenticel flecks along the birch side rail
    for lx, ly in [(11, 21), (18, 20), (23, 21), (28, 20), (37, 21)]:
        put(img, lx, ly, C("stone", 1))
        put(img, lx + 1, ly, C("stone", 2))

    # Birch axle brackets above each near wheel
    for ax in (15, 35):
        hline(img, ax - 3, ax + 3, 22, C("stone", 4))
        hline(img, ax - 2, ax + 2, 23, C("stone", 3))

    # 7. Front curved green pod half (near side wall framing the three cream rolls)
    fp_cols = {}
    for x in range(4, 46):
        if x == 4:
            fp_cols[x] = (8, 9)
        elif x == 5:
            fp_cols[x] = (8, 11)
        elif x == 6:
            fp_cols[x] = (9, 13)
        elif x == 7:
            fp_cols[x] = (10, 15)
        elif x == 8:
            fp_cols[x] = (11, 16)
        elif x == 9:
            fp_cols[x] = (12, 17)
        elif x in (10, 11):
            fp_cols[x] = (13, 18)
        elif 12 <= x <= 37:
            # Gentle crescent dip in middle, plus 1px botanical seed-chamber swell at bottom
            yt = 14 if 14 <= x <= 35 else 13
            yb = 19 if (13 <= x <= 36 and x not in (20, 30)) else 18
            fp_cols[x] = (yt, yb)
        elif x in (38, 39):
            fp_cols[x] = (13, 18)
        elif x == 40:
            fp_cols[x] = (12, 17)
        elif x == 41:
            fp_cols[x] = (11, 16)
        elif x == 42:
            fp_cols[x] = (10, 15)
        elif x == 43:
            fp_cols[x] = (9, 13)
        elif x == 44:
            fp_cols[x] = (8, 11)
        elif x == 45:
            fp_cols[x] = (7, 9)

    for x in range(4, 46):
        yt, yb = fp_cols[x]
        p_top, p_bot = fp_cols.get(x - 1, (yb + 1, yt - 1))
        n_top, n_bot = fp_cols.get(x + 1, (yb + 1, yt - 1))

        for y in range(yt, yb + 1):
            is_border = (
                y == yt
                or y == yb
                or x in (4, 45)
                or y > p_bot
                or y > n_bot
                or y < p_top
                or y < n_top
            )
            if is_border:
                put(img, x, y, C("foliage", 0))
            elif y == yt + 1:
                # Gleaming rolled green pod rim right beneath the dark separator edge
                put(img, x, y, C("foliage", 6) if x <= 30 else C("foliage", 5))
            else:
                # Convex green pod belly with 3 subtle seed-pocket ribs matching the 3 rolls
                vt = (y - (yt + 1)) / max(1.0, yb - (yt + 1))
                ht = (x - 5) / 40.0
                in_crease = x in (20, 30)
                if y == yb - 1:
                    shade = 2 if ht < 0.6 else 1
                elif in_crease:
                    shade = 3 if vt < 0.6 else 2
                else:
                    # Slight local highlight on left side of each pod bulge
                    local_boost = 0.12 if (x in (13, 14, 23, 24, 33, 34)) else 0.0
                    lum = 1.0 - 0.50 * vt - 0.38 * ht + local_boost
                    if lum > 0.72:
                        shade = 5
                    elif lum > 0.48:
                        shade = 4
                    elif lum > 0.25:
                        shade = 3
                    else:
                        shade = 2
                put(img, x, y, C("foliage", shade))

    # Curled green pod-stem tendril finial on the right pointed tip (x = 45..46)
    put(img, 46, 7, C("foliage", 0))
    put(img, 45, 8, C("foliage", 5))
    put(img, 46, 8, C("foliage", 0))

    # 8. Pair of solid wooden wheels on the near side (centered at x=15 and x=35, y=25)
    row_half_widths = {
        -4: 1,
        -3: 3,
        -2: 4,
        -1: 4,
        0: 4,
        1: 4,
        2: 4,
        3: 3,
        4: 1,
    }
    for wcx in (15, 35):
        wcy = 25
        # 3D rim thickness on the right flank of each solid wooden disc
        for dy in range(-3, 4):
            hw = row_half_widths[dy]
            tx = wcx + hw + 1
            if dy in (-3, 3):
                put(img, tx, wcy + dy, C("wood", 0))
            else:
                put(img, tx, wcy + dy, C("wood", 2) if dy < 0 else C("wood", 1))
                put(img, tx + 1, wcy + dy, C("wood", 0))

        # Solid wooden disc face (9x9 pixel circle, zero holes)
        for dy, hw in row_half_widths.items():
            for dx in range(-hw, hw + 1):
                x = wcx + dx
                y = wcy + dy
                is_edge = (
                    abs(dy) == 4
                    or abs(dx) == hw
                    or abs(dx) > row_half_widths.get(dy - 1, -1)
                    or abs(dx) > row_half_widths.get(dy + 1, -1)
                )
                if is_edge:
                    put(img, x, y, C("wood", 0))
                else:
                    # Top-left lit solid carved wood face with concentric grain ring
                    r2 = dx * dx + dy * dy
                    illum = (-dx - dy) / 6.0
                    if r2 >= 7:
                        # Outer bevel ring
                        s = 6 if illum > 0.2 else (5 if illum > -0.15 else (3 if illum > -0.5 else 2))
                    else:
                        # Inner wood plank face
                        s = 5 if illum > 0.15 else (4 if illum > -0.25 else 3)
                    put(img, x, y, C("wood", s))

        # Central protruding wooden axle hub peg
        put(img, wcx - 1, wcy - 1, C("cedar", 6))
        put(img, wcx, wcy - 1, C("wood", 6))
        put(img, wcx - 1, wcy, C("wood", 6))
        put(img, wcx, wcy, C("wood", 5))
        put(img, wcx + 1, wcy, C("wood", 2))
        put(img, wcx, wcy + 1, C("wood", 2))
        put(img, wcx + 1, wcy + 1, C("wood", 1))

    return img


def draw_fire_screen():
    """fa-elven-maple-seed-fire-screen (48x32):
    Two broad copper maple-seed wings angling upward from paired round bosses,
    with a recessed dark mesh panel between them and two curled feet spread
    across the floor in 3/4 perspective.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # 1. Floor contact shadows under splayed curled feet and central base
    draw_ellipse_shadow(img, 11.5, 28.0, 5.8, 1.8, C("pavement", 0), C("ink", 0))
    draw_ellipse_shadow(img, 35.5, 28.0, 5.8, 1.8, C("pavement", 0), C("ink", 0))
    draw_ellipse_shadow(img, 23.5, 26.2, 8.5, 1.6, C("pavement", 0), C("ink", 0))

    # 2. Rear stabilizer scroll feet extending backward along the floor (3/4 depth)
    for rx_list in ([12, 13, 14, 15], [32, 33, 34, 35]):
        for rx in rx_list:
            put(img, rx, 21, C("orange", 0))
            put(img, rx, 22, C("orange", 2))
            put(img, rx, 23, C("orange", 1))
            put(img, rx, 24, C("orange", 0))

    # 3. Central hearth frame & recessed dark spark-guard mesh panel (x = 14..33)
    for x in range(14, 34):
        yt = 5 if 19 <= x <= 28 else 6
        # 3/4 visible top surface on arched upper copper crossbar
        put(img, x, yt, C("orange", 0))
        put(img, x, yt + 1, C("orange", 5) if x <= 25 else C("orange", 4))
        put(img, x, yt + 2, C("orange", 3) if x <= 26 else C("orange", 2))
        put(img, x, yt + 3, C("orange", 0))

        # Recessed dark iron mesh panel between the two wings (y = yt+4 .. 20)
        for y in range(yt + 4, 21):
            # Cast shadow from top bar overhang and left wing inner thickness
            if y == yt + 4 or x <= 16:
                put(img, x, y, C("kuro", 0) if (x + y) % 2 == 1 else C("kuro", 1))
            else:
                if (x + y) % 2 == 0:
                    # Fine woven wire lattice catching soft top-left glint
                    if 18 <= x <= 25 and 10 <= y <= 16 and (x - y) in (6, 7):
                        put(img, x, y, C("kuro", 4))
                    elif x <= 27 and y <= 17:
                        put(img, x, y, C("kuro", 3))
                    else:
                        put(img, x, y, C("kuro", 2))
                else:
                    put(img, x, y, C("kuro", 0))

        # Lower horizontal copper hearth rail with visible 2px top ledge (y = 21..25)
        put(img, x, 21, C("orange", 4) if x <= 26 else C("orange", 3))
        put(img, x, 22, C("orange", 3) if x <= 26 else C("orange", 2))
        put(img, x, 23, C("orange", 2) if x <= 25 else C("orange", 1))
        put(img, x, 24, C("orange", 1))
        put(img, x, 25, C("orange", 0))

    # 4. Two broad copper maple-seed (samara) wings angling upward from the bosses
    # Left wing defined for x = 2..18; Right wing mirrored at xr = 47 - x (x = 29..45)
    left_wing = {
        2: (6, 11),
        3: (4, 14),
        4: (3, 15),
        5: (2, 16),
        6: (2, 17),
        7: (2, 18),
        8: (2, 19),
        9: (2, 19),
        10: (3, 20),
        11: (3, 20),
        12: (4, 21),
        13: (5, 21),
        14: (6, 21),
        15: (8, 22),
        16: (11, 22),
        17: (14, 22),
        18: (17, 22),
    }

    for side in ("left", "right"):
        wing_cols = {}
        for lx, bounds in left_wing.items():
            wx = lx if side == "left" else (47 - lx)
            wing_cols[wx] = bounds

        xs = sorted(wing_cols.keys())
        x_min, x_max = xs[0], xs[-1]

        for x in xs:
            yt, yb = wing_cols[x]
            p_top, p_bot = wing_cols.get(x - 1, (yb + 1, yt - 1))
            n_top, n_bot = wing_cols.get(x + 1, (yb + 1, yt - 1))

            for y in range(yt, yb + 1):
                is_border = (
                    y == yt
                    or y == yb
                    or x == x_min
                    or x == x_max
                    or y > p_bot
                    or y > n_bot
                    or y < p_top
                    or y < n_top
                )
                if is_border:
                    put(img, x, y, C("orange", 0))
                    continue

                # 3/4 top thickness plane along the broad upper crest of each samara wing
                if y == yt + 1:
                    if side == "left":
                        put(img, x, y, C("orange", 5) if x <= 12 else C("orange", 4))
                    else:
                        put(img, x, y, C("orange", 5) if 33 <= x <= 39 else C("orange", 4))
                elif y == yt + 2 and (yb - yt >= 6):
                    put(img, x, y, C("orange", 4) if side == "left" else C("orange", 3))
                elif y == yt + 3 and (yb - yt >= 8):
                    # Bevel seam separating horizontal top thickness from front wing blade
                    put(img, x, y, C("orange", 2))
                # Inner edge 3/4 thickness bevel next to the mesh window
                elif side == "left" and x >= 15 and x == x_max - 1:
                    put(img, x, y, C("orange", 1))
                elif side == "right" and x <= 32 and (y < p_top + 2 or x == x_min + 1):
                    put(img, x, y, C("orange", 4))
                # Thickened rolled outer/lower samara rib along bottom curve
                elif y == yb - 1:
                    put(img, x, y, C("orange", 1))
                elif y == yb - 2 and (yb - yt >= 6):
                    put(img, x, y, C("orange", 4) if side == "left" else C("orange", 3))
                else:
                    # Hammered copper wing blade shading (top-left light source)
                    vt = (y - yt) / max(1.0, yb - yt)
                    if side == "left":
                        ht = (x - 2) / 16.0
                        shade = 4 if (vt < 0.42 and ht < 0.45) else (3 if vt < 0.75 else 2)
                    else:
                        ht = (x - 29) / 16.0
                        shade = 3 if (ht < 0.55 and vt < 0.65) else (2 if ht < 0.82 else 1)
                    put(img, x, y, C("orange", shade))

        # Fanning botanical samara veins radiating from each boss across the copper blade
        vein_paths_left = [
            [(16, 15), (15, 13), (13, 11), (11, 9), (9, 7), (7, 6), (5, 5)],
            [(16, 17), (14, 15), (12, 14), (10, 12), (8, 11), (6, 10), (4, 9)],
            [(15, 19), (13, 18), (11, 17), (9, 16), (7, 14), (5, 13)],
        ]
        for path in vein_paths_left:
            for lx, ly in path:
                vx = lx if side == "left" else (47 - lx)
                yt, yb = wing_cols[vx]
                if yt + 3 <= ly <= yb - 3:
                    hi = 5 if (side == "left" and lx <= 10) else 4
                    put(img, vx, ly, C("orange", hi))
                    if ly + 1 <= yb - 3:
                        put(img, vx, ly + 1, C("orange", 2 if side == "left" else 1))

    # 5. Paired round copper bosses at lower-center (cx=20 and cx=27, cy=20, 7x7 domes)
    boss_hw = {-3: 1, -2: 2, -1: 3, 0: 3, 1: 3, 2: 2, 3: 1}
    for bcx in (20, 27):
        bcy = 20
        for dy, hw in boss_hw.items():
            for dx in range(-hw, hw + 1):
                x = bcx + dx
                y = bcy + dy
                is_edge = (
                    abs(dy) == 3
                    or abs(dx) == hw
                    or abs(dx) > boss_hw.get(dy - 1, -1)
                    or abs(dx) > boss_hw.get(dy + 1, -1)
                )
                if is_edge:
                    put(img, x, y, C("orange", 0))
                else:
                    if (dx, dy) in ((-1, -1), (0, -2), (-1, -2)):
                        s = 5
                    elif dx + dy <= -1:
                        s = 4
                    elif dx + dy <= 1:
                        s = 3
                    elif dx + dy == 2:
                        s = 2
                    else:
                        s = 1
                    put(img, x, y, C("orange", s))

    # Central double-seed pedicel clasp joining the paired bosses to the base plinth
    for y in range(22, 26):
        put(img, 22, y, C("orange", 0))
        put(img, 23, y, C("orange", 4 if y < 24 else 2))
        put(img, 24, y, C("orange", 2 if y < 24 else 1))
        put(img, 25, y, C("orange", 0))
    hline(img, 22, 25, 25, C("orange", 0))

    # 6. Two curled copper feet spreading forward and outward across the floor
    # Defined for left foot (x = 6..16, y = 23..29) and mirrored for right foot (x = 31..41)
    left_foot_pixels = [
        # Strut sweeping down-forward from base
        (15, 23, 0), (16, 23, 0),
        (14, 24, 0), (15, 24, 4), (16, 24, 2), (17, 24, 0),
        (13, 25, 0), (14, 25, 4), (15, 25, 3), (16, 25, 0),
        (12, 26, 0), (13, 26, 4), (14, 26, 2), (15, 26, 0),
        (11, 27, 0), (12, 27, 4), (13, 27, 2), (14, 27, 0),
        # Floor runner & upward spiral scroll curl at outer end
        (7, 24, 0), (8, 24, 0), (9, 24, 0),
        (6, 25, 0), (7, 25, 5), (8, 25, 4), (9, 25, 3), (10, 25, 0),
        (6, 26, 0), (7, 26, 4), (8, 26, 0), (9, 26, 4), (10, 26, 0),
        (6, 27, 0), (7, 27, 3), (8, 27, 2), (9, 27, 0), (10, 27, 4),
        (7, 28, 0), (8, 28, 3), (9, 28, 3), (10, 28, 3), (11, 28, 2), (12, 28, 1), (13, 28, 0),
        (8, 29, 0), (9, 29, 0), (10, 29, 0), (11, 29, 0), (12, 29, 0),
    ]

    for lx, ly, shade in left_foot_pixels:
        put(img, lx, ly, C("orange", shade))
        # Mirror to right foot with adjusted top-left lighting
        rx = 47 - lx
        r_shade = shade
        if shade == 5:
            r_shade = 4
        elif shade == 4 and lx <= 8:
            r_shade = 2
        put(img, rx, ly, C("orange", r_shade))

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-elven-beech-leaf-slipper-bath": (draw_slipper_bath(), (48, 32)),
        "fa-elven-split-pod-linen-cart": (draw_linen_cart(), (48, 32)),
        "fa-elven-maple-seed-fire-screen": (draw_fire_screen(), (48, 32)),
    }

    for sprite_id, (img, size) in sprites.items():
        validate_sprite(img, size)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()