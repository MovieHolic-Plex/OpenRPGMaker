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


RAMPS = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE.items()}
VALID_RGBS = {hex_to_rgba(c)[:3] for v in PALETTE.values() for c in v}
TRANSPARENT = (0, 0, 0, 0)


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def fill_rect(img, x1, y1, x2, y2, color):
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, color)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_single_sugarloaf(img, x_left, x_right, y_top, y_base, waist_y):
    C = RAMPS["cream"]
    W = RAMPS["white"]
    B = RAMPS["blue"]
    S = RAMPS["straw"]

    cx_f = 0.5 * (x_left + x_right)
    max_w = x_right - x_left + 1

    # 1. Conical ivory sugarloaf body + lower cobalt wrapper cylinder
    bounds = {}
    for y in range(y_top, y_base + 1):
        dy = y - y_top
        if dy == 0:
            shrink = 3 if max_w >= 9 else 2
        elif dy == 1:
            shrink = 2 if max_w >= 9 else 1
        elif dy <= 3:
            shrink = 1
        else:
            shrink = 0
        xl = x_left + shrink
        xr = x_right - shrink
        bounds[y] = (xl, xr)

    cone_mask = set()
    for y, (xl, xr) in bounds.items():
        for x in range(xl, xr + 1):
            cone_mask.add((x, y))

    for y in range(y_top, y_base + 1):
        xl, xr = bounds[y]
        span = max(1, xr - xl)
        for x in range(xl, xr + 1):
            # V-shaped slit at front waist exposing ivory sugar down to waist_y + 3
            dist_c = abs(x - cx_f)
            in_ivory = (y < waist_y) or (y == waist_y and dist_c <= 2.2) or (
                y == waist_y + 1 and dist_c <= 1.5
            ) or (y == waist_y + 2 and dist_c <= 0.6)

            is_edge = (
                (x - 1, y) not in cone_mask
                or (x + 1, y) not in cone_mask
                or (x, y - 1) not in cone_mask
                or (x, y + 1) not in cone_mask
            )
            t = (x - xl) / span

            if in_ivory:
                if is_edge and y < waist_y:
                    col = C[0]
                elif x == xl or x == xr:
                    col = C[0]
                else:
                    if t < 0.22:
                        col = C[5]
                    elif t < 0.48:
                        col = W[6] if (y_top + 2 <= y <= y_top + 5 and t < 0.36) else C[6]
                    elif t < 0.70:
                        col = C[4]
                    elif t < 0.86:
                        col = C[3]
                    else:
                        col = C[2]
                    # Subtle crystal grain texture
                    if (x * 7 + y * 13) % 11 == 0 and y > y_top + 2 and 0.3 < t < 0.8:
                        col = C[5] if col == C[4] else C[3]
                px(img, x, y, col)
            else:
                if x == xl or x == xr or y == y_base:
                    col = B[0]
                else:
                    if t < 0.22:
                        col = B[3]
                    elif t < 0.48:
                        col = B[4]
                    elif t < 0.72:
                        col = B[3]
                    elif t < 0.88:
                        col = B[2]
                    else:
                        col = B[1]
                px(img, x, y, col)

    # 2. Snug twine tie below the flaps, curved 1px downward in front for 3/4 view
    tie_y = min(y_base - 2, waist_y + 6)
    xl, xr = bounds[tie_y]
    for x in range(xl, xr + 1):
        ty = tie_y + (1 if abs(x - cx_f) <= 1.6 else 0)
        if x == xl or x == xr:
            px(img, x, ty, S[0])
        else:
            t = (x - xl) / max(1, xr - xl)
            if t < 0.35:
                px(img, x, ty, S[4])
            elif t < 0.68:
                px(img, x, ty, S[3])
            else:
                px(img, x, ty, S[1])

    # 3. Broad triangular cobalt paper flaps folded outward and downward around waist
    ic_left = int(math.floor(cx_f)) - 1
    ic_right = int(math.ceil(cx_f)) + 1

    # Cast shadow under the flaps onto the wrapped base
    hline(img, x_left + 1, ic_left, waist_y + 4, B[0])
    hline(img, ic_right, x_right - 1, waist_y + 4, B[0])

    # Left triangular flap rows (broad pointed wing jutting 2px past left waist)
    left_rows = [
        (waist_y - 1, x_left, x_left + 1),
        (waist_y, x_left - 1, ic_left - 1),
        (waist_y + 1, x_left - 2, ic_left),
        (waist_y + 2, x_left - 2, ic_left),
        (waist_y + 3, x_left - 1, ic_left - 1),
    ]
    left_mask = set()
    for ry, rxl, rxr in left_rows:
        for rx in range(rxl, rxr + 1):
            left_mask.add((rx, ry))

    for ry, rxl, rxr in left_rows:
        for rx in range(rxl, rxr + 1):
            edge = (
                (rx - 1, ry) not in left_mask
                or (rx + 1, ry) not in left_mask
                or (rx, ry - 1) not in left_mask
                or (rx, ry + 1) not in left_mask
            )
            if edge:
                # Bright upper-left fold crease highlight inside the outline
                if (rx, ry - 1) not in left_mask and rx > rxl and rx < rxr and ry <= waist_y + 1:
                    px(img, rx, ry, B[0])
                else:
                    px(img, rx, ry, B[0])
            else:
                if ry <= waist_y + 1 and rx <= rxl + 2:
                    px(img, rx, ry, B[5])
                elif ry <= waist_y + 1:
                    px(img, rx, ry, B[4])
                else:
                    px(img, rx, ry, B[3])
    # Extra crisp fold-crease glint on left flap interior
    px(img, x_left - 1, waist_y + 1, B[5])
    px(img, x_left, waist_y, B[5])
    px(img, x_left, waist_y + 1, B[4])

    # Right triangular flap rows (broad pointed wing jutting 2px past right waist)
    right_rows = [
        (waist_y - 1, x_right - 1, x_right),
        (waist_y, ic_right + 1, x_right + 1),
        (waist_y + 1, ic_right, x_right + 2),
        (waist_y + 2, ic_right, x_right + 2),
        (waist_y + 3, ic_right + 1, x_right + 1),
    ]
    right_mask = set()
    for ry, rxl, rxr in right_rows:
        for rx in range(rxl, rxr + 1):
            right_mask.add((rx, ry))

    for ry, rxl, rxr in right_rows:
        for rx in range(rxl, rxr + 1):
            edge = (
                (rx - 1, ry) not in right_mask
                or (rx + 1, ry) not in right_mask
                or (rx, ry - 1) not in right_mask
                or (rx, ry + 1) not in right_mask
            )
            if edge:
                px(img, rx, ry, B[0])
            else:
                if ry <= waist_y + 1 and rx <= rxl + 2:
                    px(img, rx, ry, B[4])
                elif rx >= rxr - 1:
                    px(img, rx, ry, B[2])
                else:
                    px(img, rx, ry, B[3])
    px(img, x_right, waist_y, B[4])
    px(img, x_right + 1, waist_y + 1, B[3])


def make_sugarloaf_cargo():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    A = RAMPS["asphalt"]
    WD = RAMPS["wood"]
    ST = RAMPS["steel"]
    SW = RAMPS["straw"]

    # 1. Soft opaque contact shadow
    hline(img, 4, 27, 27, A[1])
    hline(img, 3, 28, 28, A[1])
    hline(img, 5, 26, 28, A[0])
    hline(img, 4, 27, 29, A[1])
    hline(img, 6, 25, 29, A[0])
    hline(img, 7, 24, 30, A[1])

    # 2. Low wooden shoe back rim, angled 3/4 side walls & interior bed
    hline(img, 6, 25, 16, WD[0])
    px(img, 5, 17, WD[0])
    hline(img, 6, 15, 17, WD[5])
    hline(img, 16, 25, 17, WD[4])
    px(img, 26, 17, WD[0])

    for y in range(18, 23):
        dx = (23 - y) // 2
        xl = 3 + dx
        xr = 28 - dx
        # Dark recessed interior tray with straw packing flecks
        for x in range(xl + 2, xr - 1):
            col = WD[1] if y < 20 else WD[2]
            if (x + y) % 5 == 0:
                col = SW[1] if x > 16 else SW[2]
            px(img, x, y, col)
        # Left angled rim (top-left lit)
        px(img, xl, y, WD[0])
        px(img, xl + 1, y, WD[6])
        px(img, xl + 2, y, WD[2])
        # Right angled rim
        px(img, xr - 2, y, WD[3])
        px(img, xr - 1, y, WD[4])
        px(img, xr, y, WD[0])

    # 3. Three tall ivory sugarloaves clustered in 3/4 depth
    # Back-center tall loaf
    draw_single_sugarloaf(img, x_left=11, x_right=20, y_top=2, y_base=21, waist_y=10)
    # Front-left tall loaf
    draw_single_sugarloaf(img, x_left=5, x_right=13, y_top=5, y_base=23, waist_y=13)
    # Front-right tall loaf
    draw_single_sugarloaf(img, x_left=18, x_right=26, y_top=5, y_base=23, waist_y=13)

    # 4. Front plank face & rim of the low wooden shoe enclosing loaf bases
    # Top thickness lip of front shoe wall
    px(img, 3, 22, WD[0])
    hline(img, 4, 15, 22, WD[6])
    hline(img, 16, 23, 22, WD[5])
    hline(img, 24, 27, 22, WD[4])
    px(img, 28, 22, WD[0])

    # Front wooden plank apron (y=23..27)
    for y in range(23, 27):
        px(img, 3, y, WD[0])
        px(img, 28, y, WD[0])
        for x in range(4, 28):
            if y == 25:
                # Plank seam
                col = WD[2] if x < 18 else WD[1]
            elif y == 23:
                col = WD[5] if x < 14 else (WD[4] if x < 22 else WD[3])
            elif y == 24:
                col = WD[4] if x < 15 else (WD[3] if x < 23 else WD[2])
            else:
                col = WD[3] if x < 14 else (WD[2] if x < 22 else WD[1])
            # Wood grain detail
            if y in (23, 26) and x in (9, 17, 21):
                col = WD[3] if col == WD[4] else WD[2]
            px(img, x, y, col)

    hline(img, 4, 27, 27, WD[0])

    # Low wooden skid feet at left and right corners of shoe
    for fx in (5, 23):
        px(img, fx, 27, WD[0])
        px(img, fx + 1, 27, WD[4] if fx < 15 else WD[3])
        px(img, fx + 2, 27, WD[3] if fx < 15 else WD[2])
        px(img, fx + 3, 27, WD[0])
        hline(img, fx, fx + 3, 28, WD[0])

    # Forged iron corner brackets on front shoe corners
    for bx, lit in ((4, True), (26, False)):
        for by in range(23, 27):
            px(img, bx, by, ST[4] if lit else ST[2])
            px(img, bx + 1, by, ST[2] if lit else ST[1])
        px(img, bx, 24, ST[5] if lit else ST[4])

    return img


def make_scallop_dredge():
    img = Image.new("RGBA", (48, 32), TRANSPARENT)
    A = RAMPS["asphalt"]
    ST = RAMPS["steel"]
    BR = RAMPS["brick"]
    WD = RAMPS["wood"]

    # 1. Soft opaque contact shadow under collapsed bag and front iron frame
    for y in range(13, 23):
        xl = 8 if y < 18 else 6
        xr = 43 if y < 20 else 41
        hline(img, xl, xr, y, A[1])
        hline(img, xl + 2, xr - 2, y, A[0])

    for y in range(25, 30):
        hline(img, 4, 40, y, A[1])
        hline(img, 6, 38, y, A[0])
    hline(img, 6, 37, 30, A[1])

    # 2. Rear wooden club-stick / dumping bar at tail of collapsed bag (y=5..7)
    hline(img, 12, 35, 5, WD[0])
    px(img, 11, 6, ST[0])
    px(img, 12, 6, ST[5])
    px(img, 13, 6, ST[3])
    hline(img, 14, 25, 6, WD[5])
    hline(img, 26, 32, 6, WD[4])
    px(img, 33, 6, ST[3])
    px(img, 34, 6, ST[2])
    px(img, 35, 6, ST[0])
    hline(img, 12, 34, 7, WD[2])

    # 3. Collapsed russet mesh bag behind the dredge mouth (3/4 top plane)
    bag_spans = {
        7: (11, 36),
        8: (10, 39),
        9: (9, 41),
        10: (8, 42),
        11: (7, 43),
        12: (7, 43),
        13: (7, 43),
        14: (7, 43),
        15: (7, 43),
        16: (8, 43),
        17: (8, 43),
        18: (9, 43),
        19: (10, 42),
        20: (12, 41),
        21: (37, 40),
    }
    bag_mask = set()
    for y, (xl, xr) in bag_spans.items():
        for x in range(xl, xr + 1):
            bag_mask.add((x, y))

    for y, (xl, xr) in bag_spans.items():
        for x in range(xl, xr + 1):
            edge = (
                (x - 1, y) not in bag_mask
                or (x + 1, y) not in bag_mask
                or (x, y - 1) not in bag_mask
                or (x, y + 1) not in bag_mask
            )
            if edge:
                px(img, x, y, BR[0])
                continue

            # Three collapsed transverse bag folds + top-left directional light
            in_trough = y in (10, 13, 17)
            right_shade = 1 if x > 33 else (2 if x > 39 else 0)

            d1 = (x + y) % 3 == 0
            d2 = (x - y) % 3 == 0
            if d1 and d2:
                # Russet ring/knot intersection highlight
                idx = 6 if (not in_trough and x < 28) else (4 if in_trough else 5)
                idx = max(2, idx - right_shade)
                px(img, x, y, BR[idx])
            elif d1 or d2:
                # Diagonal russet mesh strand
                idx = 3 if in_trough else (5 if x < 22 else 4)
                idx = max(2, idx - right_shade)
                px(img, x, y, BR[idx])
            else:
                # Dark diamond mesh opening showing interior/dock shadow
                px(img, x, y, BR[0] if (in_trough or x > 35) else BR[1])

    # 4. Squat dredge mouth interior (cavernous shaded throat leading into bag)
    for y in range(16, 23):
        for x in range(8, 36):
            d1 = (x + y) % 3 == 0
            d2 = (x - y) % 3 == 0
            if y <= 18:
                col = BR[1] if (d1 and d2) else BR[0]
            elif y <= 20:
                col = BR[2] if (d1 or d2) else BR[0]
            else:
                col = BR[3] if (d1 and d2) else (BR[2] if (d1 or d2) else BR[1])
            px(img, x, y, col)

    # 5. Squat iron mouth frame (x=4..39, y=13..27)
    # Upper pressure-plate / mouth bar with 2px visible top plane (y=14..15)
    hline(img, 5, 38, 13, ST[0])
    # Russet lashing rings binding mesh throat to back of upper iron bar
    for lx in range(8, 36, 4):
        px(img, lx, 13, BR[5] if lx < 24 else BR[4])

    px(img, 4, 14, ST[0])
    hline(img, 5, 22, 14, ST[5])
    hline(img, 23, 33, 14, ST[4])
    hline(img, 34, 38, 14, ST[3])
    px(img, 39, 14, ST[0])

    px(img, 4, 15, ST[0])
    hline(img, 5, 18, 15, ST[4])
    hline(img, 19, 31, 15, ST[3])
    hline(img, 32, 38, 15, ST[2])
    px(img, 39, 15, ST[0])

    hline(img, 4, 39, 16, ST[0])

    # Squat left iron upright & forward skid shoe (x=3..7, y=15..27)
    for y in range(15, 26):
        px(img, 4, y, ST[0])
        px(img, 5, y, ST[5] if y < 22 else ST[4])
        px(img, 6, y, ST[3] if y < 23 else ST[2])
        px(img, 7, y, ST[0])
    # Left skid shoe
    px(img, 3, 25, ST[0])
    px(img, 4, 24, ST[5])
    px(img, 4, 25, ST[4])
    px(img, 5, 26, ST[3])
    px(img, 6, 26, ST[2])
    hline(img, 3, 6, 27, ST[0])
    px(img, 3, 26, ST[0])

    # Squat right iron upright & forward skid shoe (x=36..40, y=15..27)
    for y in range(15, 26):
        px(img, 36, y, ST[0])
        px(img, 37, y, ST[4] if y < 21 else ST[3])
        px(img, 38, y, ST[2] if y < 23 else ST[1])
        px(img, 39, y, ST[0])
    # Right skid shoe
    px(img, 40, 25, ST[0])
    px(img, 39, 24, ST[3])
    px(img, 39, 25, ST[2])
    px(img, 37, 26, ST[2])
    px(img, 38, 26, ST[1])
    hline(img, 37, 40, 27, ST[0])
    px(img, 40, 26, ST[0])

    # Lower forged tooth-bar (y=23..25)
    px(img, 4, 23, ST[0])
    hline(img, 5, 22, 23, ST[5])
    hline(img, 23, 34, 23, ST[4])
    hline(img, 35, 38, 23, ST[3])
    px(img, 39, 23, ST[0])

    px(img, 4, 24, ST[0])
    hline(img, 5, 19, 24, ST[3])
    hline(img, 20, 32, 24, ST[2])
    hline(img, 33, 38, 24, ST[1])
    px(img, 39, 24, ST[0])
    hline(img, 4, 39, 25, ST[0])

    # 8 stout blunt iron teeth resting along the bottom tooth-bar
    tooth_xs = [7, 11, 15, 19, 23, 27, 31, 35]
    for tx in tooth_xs:
        # Rivet on scraper bar above each tooth
        px(img, tx, 24, ST[5] if tx < 25 else ST[4])
        lit_col = ST[5] if tx < 24 else ST[4]
        mid_col = ST[4] if tx < 24 else ST[3]
        shd_col = ST[2] if tx < 26 else ST[1]
        for ty in range(25, 29):
            px(img, tx - 1, ty, ST[0])
            px(img, tx, ty, lit_col if ty <= 26 else mid_col)
            px(img, tx + 1, ty, ST[3] if (ty == 25 and tx < 24) else shd_col)
            px(img, tx + 2, ty, ST[0])
        # Squared-off blunt bottom edge (y=29), leaving 2px notched gaps between teeth
        px(img, tx, 29, ST[0])
        px(img, tx + 1, 29, ST[0])

    # 6. Triangular towing yoke rising above the opening (pivots at x=6 and x=37, y=15)
    # Left diagonal iron arm: (6, 15) -> (20, 6)
    for x in range(6, 21):
        yf = 15.0 - (x - 6) * (9.0 / 14.0)
        y = int(round(yf))
        px(img, x, y - 1, ST[0])
        px(img, x, y, ST[6] if x < 14 else ST[5])
        px(img, x, y + 1, ST[3])
        px(img, x, y + 2, ST[0])

    # Right diagonal iron arm: (23, 6) -> (37, 15)
    for x in range(23, 38):
        yf = 6.0 + (x - 23) * (9.0 / 14.0)
        y = int(round(yf))
        px(img, x, y - 1, ST[0])
        px(img, x, y, ST[5] if x < 30 else ST[4])
        px(img, x, y + 1, ST[2])
        px(img, x, y + 2, ST[0])

    # Pivot brackets with bright bolt heads where yoke meets frame corners
    fill_rect(img, 5, 14, 7, 16, ST[0])
    px(img, 5, 15, ST[4])
    px(img, 6, 15, ST[6])
    fill_rect(img, 36, 14, 38, 16, ST[0])
    px(img, 37, 15, ST[5])
    px(img, 38, 15, ST[2])

    # Forged apex gusset collar (x=19..24, y=6..8)
    hline(img, 20, 23, 8, ST[0])
    px(img, 19, 7, ST[0])
    px(img, 20, 7, ST[5])
    px(img, 21, 7, ST[4])
    px(img, 22, 7, ST[3])
    px(img, 23, 7, ST[2])
    px(img, 24, 7, ST[0])
    px(img, 19, 6, ST[0])
    px(img, 20, 6, ST[5])
    px(img, 21, 6, ST[4])
    px(img, 22, 6, ST[3])
    px(img, 23, 6, ST[2])
    px(img, 24, 6, ST[0])

    # Hollow iron towing ring at apex (x=18..25, y=1..5)
    hline(img, 20, 23, 1, ST[0])
    px(img, 19, 2, ST[0])
    px(img, 20, 2, ST[6])
    px(img, 21, 2, ST[6])
    px(img, 22, 2, ST[5])
    px(img, 23, 2, ST[3])
    px(img, 24, 2, ST[0])

    for ry, left_c, right_c in ((3, ST[6], ST[3]), (4, ST[5], ST[2])):
        px(img, 18, ry, ST[0])
        px(img, 19, ry, left_c)
        px(img, 20, ry, ST[0])
        px(img, 21, ry, TRANSPARENT)
        px(img, 22, ry, TRANSPARENT)
        px(img, 23, ry, ST[0])
        px(img, 24, ry, right_c)
        px(img, 25, ry, ST[0])

    px(img, 19, 5, ST[0])
    px(img, 20, 5, ST[4])
    px(img, 21, 5, ST[0])
    px(img, 22, 5, ST[0])
    px(img, 23, 5, ST[2])
    px(img, 24, 5, ST[0])

    return img


def draw_cocoa_pod(img, x0, x1, cy, kind):
    if kind == "maroon":
        R = RAMPS["maple"]
        furrow_dark = R[1]
        furrow_mid = R[2]
    else:
        R = RAMPS["yellow"]
        OR = RAMPS["orange"]
        furrow_dark = OR[1]
        furrow_mid = R[1]

    WD = RAMPS["wood"]
    SW = RAMPS["straw"]

    length = max(1, x1 - x0)
    col_spans = {}
    pod_mask = set()

    for x in range(x0, x1 + 1):
        u = (x - x0) / length
        # Slight natural downward nod near the pointed right apex
        yc = cy + (1 if u > 0.84 else 0)
        if u <= 0.04:
            hh = 1
        elif u <= 0.13:
            hh = 2
        elif u <= 0.24:
            hh = 3
        elif u <= 0.68:
            hh = 4
        elif u <= 0.81:
            hh = 3
        elif u <= 0.93:
            hh = 2
        else:
            hh = 1
        col_spans[x] = (yc, hh, u)
        for y in range(yc - hh, yc + hh + 1):
            pod_mask.add((x, y))

    # Short woody stem peduncle at left blunt end
    stem_y = cy
    px(img, x0 - 2, stem_y - 1, WD[0])
    px(img, x0 - 1, stem_y - 1, WD[0])
    px(img, x0 - 2, stem_y, SW[3])
    px(img, x0 - 1, stem_y, WD[5])
    px(img, x0 - 2, stem_y + 1, WD[0])
    px(img, x0 - 1, stem_y + 1, WD[0])

    for x, (yc, hh, u) in col_spans.items():
        for y in range(yc - hh, yc + hh + 1):
            edge = (
                (x - 1, y) not in pod_mask
                or (x + 1, y) not in pod_mask
                or (x, y - 1) not in pod_mask
                or (x, y + 1) not in pod_mask
            )
            if edge:
                px(img, x, y, R[0])
                continue

            dy = y - yc
            bump = (x % 3 == 0) and (0.20 <= u <= 0.66)
            right_taper = u > 0.68

            if hh >= 4:
                if dy == -3:
                    # Upper-back lit longitudinal rib
                    col = R[3] if right_taper else (R[5] if bump else R[4])
                elif dy == -2:
                    # Deep upper longitudinal furrow
                    col = furrow_mid if u < 0.35 else furrow_dark
                elif dy == -1:
                    # Main crown rib (top-left lit crest)
                    col = R[4] if right_taper else (R[5] if (bump or u < 0.42) else R[4])
                elif dy == 0:
                    # Main crown rib lower flank
                    col = R[2] if right_taper else (R[4] if u < 0.38 else R[3])
                elif dy == 1:
                    # Deep lower longitudinal furrow
                    col = furrow_dark
                elif dy == 2:
                    # Front-belly longitudinal rib
                    col = R[2] if right_taper else (R[4] if (bump and u < 0.45) else R[3])
                else:
                    # Shaded underside core
                    col = R[1]
            elif hh == 3:
                if dy == -2:
                    col = R[3] if right_taper else R[4]
                elif dy == -1:
                    col = furrow_mid if u < 0.3 else furrow_dark
                elif dy == 0:
                    col = R[3] if right_taper else (R[5] if bump else R[4])
                elif dy == 1:
                    col = furrow_dark
                else:
                    col = R[2]
            else:
                if dy <= 0:
                    col = R[3] if right_taper else R[4]
                else:
                    col = R[2] if not right_taper else R[1]

            px(img, x, y, col)


def make_cocoa_pod_sledge():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    A = RAMPS["asphalt"]
    WD = RAMPS["wood"]
    SW = RAMPS["straw"]
    ST = RAMPS["steel"]

    # 1. Soft opaque ground contact shadow under sledge, rope handle, and projecting pod
    for y in range(24, 29):
        hline(img, 3, 25, y, A[1])
        hline(img, 5, 23, y, A[0])
    hline(img, 8, 19, 29, A[1])
    hline(img, 10, 17, 29, A[0])
    hline(img, 10, 17, 30, A[1])
    # Cast shadow on dock beneath the overhanging golden cocoa pod on the right
    hline(img, 25, 29, 16, A[1])
    hline(img, 25, 30, 17, A[1])
    hline(img, 26, 29, 17, A[0])
    hline(img, 26, 29, 18, A[1])

    # 2. Rear braided rope handle loop peeking from back edge of loading board (y=3..7)
    hline(img, 12, 16, 3, SW[0])
    px(img, 11, 4, SW[0])
    px(img, 12, 4, SW[5])
    px(img, 13, 4, SW[4])
    px(img, 14, 4, SW[5])
    px(img, 15, 4, SW[3])
    px(img, 16, 4, SW[4])
    px(img, 17, 4, SW[0])
    for ry in (5, 6):
        px(img, 10, ry, SW[0])
        px(img, 11, ry, SW[4] if ry == 5 else SW[3])
        px(img, 12, ry, SW[0])
        px(img, 16, ry, SW[0])
        px(img, 17, ry, SW[3] if ry == 5 else SW[2])
        px(img, 18, ry, SW[0])
    hline(img, 13, 15, 5, SW[0])

    # 3. Short wooden loading board (sledge deck y=7..23, front apron y=23..25, runners y=25..27)
    hline(img, 4, 24, 7, WD[0])
    for y in range(8, 23):
        px(img, 3, y, WD[0])
        px(img, 25, y, WD[0])
        for x in range(4, 25):
            if y in (12, 17):
                # Cross-plank seams
                col = WD[2] if x < 16 else WD[1]
            else:
                if x < 11:
                    col = WD[6] if y < 12 else WD[5]
                elif x < 19:
                    col = WD[5] if y < 13 else WD[4]
                else:
                    col = WD[4] if y < 13 else WD[3]
                if (x * 5 + y * 3) % 13 == 0:
                    col = WD[3] if col == WD[4] else WD[4]
            px(img, x, y, col)
        # Iron deck nails over runners
        if y in (9, 15, 20):
            px(img, 6, y, ST[4])
            px(img, 22, y, ST[3])

    # Front thickness apron of loading board (y=23..25)
    px(img, 3, 23, WD[0])
    hline(img, 4, 14, 23, WD[5])
    hline(img, 15, 24, 23, WD[4])
    px(img, 25, 23, WD[0])

    px(img, 3, 24, WD[0])
    hline(img, 4, 13, 24, WD[3])
    hline(img, 14, 24, 24, WD[2])
    px(img, 25, 24, WD[0])

    hline(img, 3, 25, 25, WD[0])

    # Two low wooden sledge runners under the board (x=5..8 and x=20..23, y=25..27)
    for rx, c_lit, c_shd in ((5, WD[4], WD[2]), (20, WD[3], WD[1])):
        for ry in (25, 26):
            px(img, rx, ry, WD[0])
            px(img, rx + 1, ry, c_lit)
            px(img, rx + 2, ry, c_shd)
            px(img, rx + 3, ry, WD[0])
        hline(img, rx, rx + 3, 27, WD[0])

    # 4. Three deeply ribbed cocoa pods lying crosswise
    # Back golden pod projecting right beyond both the board and the two maroon pods in front
    draw_cocoa_pod(img, x0=8, x1=30, cy=9, kind="golden")
    # Two maroon pods in front
    draw_cocoa_pod(img, x0=4, x1=22, cy=14, kind="maroon")
    draw_cocoa_pod(img, x0=3, x1=21, cy=19, kind="maroon")

    # 5. Front braided rope handle loop emerging from front of loading board (x=9..19, y=24..29)
    px(img, 10, 24, WD[0])
    px(img, 18, 24, WD[0])

    for ry, lc, rc in ((25, SW[5], SW[3]), (26, SW[4], SW[3]), (27, SW[5], SW[2])):
        px(img, 9, ry, SW[0])
        px(img, 10, ry, lc)
        px(img, 11, ry, SW[0])
        px(img, 17, ry, SW[0])
        px(img, 18, ry, rc)
        px(img, 19, ry, SW[0])

    hline(img, 12, 16, 27, SW[0])
    px(img, 10, 28, SW[0])
    px(img, 11, 28, SW[4])
    px(img, 12, 28, SW[5])
    px(img, 13, 28, SW[3])
    px(img, 14, 28, SW[5])
    px(img, 15, 28, SW[4])
    px(img, 16, 28, SW[3])
    px(img, 17, 28, SW[2])
    px(img, 18, 28, SW[0])
    hline(img, 11, 17, 29, SW[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Output directory required as sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-sugarloaf-cargo", (32, 32), make_sugarloaf_cargo()),
        ("fa-harbor-scallop-dredge", (48, 32), make_scallop_dredge()),
        ("fa-harbor-cocoa-pod-sledge", (32, 32), make_cocoa_pod_sledge()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()