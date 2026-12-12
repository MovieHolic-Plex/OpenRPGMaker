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
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def is_border_4(mask, x, y):
    return (
        (x - 1, y) not in mask
        or (x + 1, y) not in mask
        or (x, y - 1) not in mask
        or (x, y + 1) not in mask
    )


def draw_ellipse_shadow(img, cx, cy, rx, ry, outer_col, inner_col):
    for y in range(img.height):
        for x in range(img.width):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 1.0:
                put(img, x, y, inner_col if d <= 0.45 else outer_col)


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA" or img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected RGBA {expected_size}, got {img.mode} {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_tulip_cup(img, left_x, top_y, lean=0):
    W = PAL["white"]
    F = PAL["foliage"]
    # 7x6 cup template with 3 distinct tulip petal prongs and left-lit shading
    rows_upright = [
        "..0.0.0",
        ".060503",
        "0664530",
        "0654320",
        "0554310",
        ".04320.",
    ]
    rows_left = [
        ".0.0.0.",
        "060503.",
        "0664530",
        "0654320",
        ".054310",
        "..0420.",
    ]
    rows_right = [
        "..0.0.0",
        ".060503",
        "0654530",
        "0554320",
        "054320.",
        ".0430..",
    ]
    grid = rows_left if lean < 0 else (rows_right if lean > 0 else rows_upright)
    for dy, row in enumerate(grid):
        for dx, ch in enumerate(row):
            if ch != ".":
                put(img, left_x + dx, top_y + dy, W[int(ch)])
    # Small green calyx base directly under tulip cup
    cx = left_x + 3
    by = top_y + 6
    put(img, cx - 1, by, F[0])
    put(img, cx, by, F[4])
    put(img, cx + 1, by, F[0])


def build_globe_flowerpot():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    Y = PAL["yellow"]
    B = PAL["blue"]
    F = PAL["foliage"]
    M = PAL["moss"]
    S = PAL["soil"]
    P = PAL["pavement"]

    # 1. Soft opaque contact shadow under pedestal foot
    draw_ellipse_shadow(img, 15.5, 29.0, 7.6, 1.7, P[1], P[0])

    # 2. Tilted brass half-ring (meridian cradle) & pivot pins
    arc_pts = []
    for deg_x2 in range(16, 397):
        rad = math.radians(deg_x2 * 0.5)
        ax = 15.5 + 9.4 * math.cos(rad)
        ay = 13.5 + 9.4 * math.sin(rad)
        arc_pts.append((ax, ay, deg_x2 * 0.5))

    ring_outer = set()
    ring_core = {}
    for y in range(8, 26):
        for x in range(3, 29):
            best_d2 = 999.0
            best_deg = 90.0
            for ax, ay, deg in arc_pts:
                d2 = (x - ax) ** 2 + (y - ay) ** 2
                if d2 < best_d2:
                    best_d2 = d2
                    best_deg = deg
            dist = math.sqrt(best_d2)
            if dist <= 1.82:
                ring_outer.add((x, y))
                if dist <= 0.92:
                    ring_core[(x, y)] = best_deg

    for x, y in ring_outer:
        put(img, x, y, Y[0])

    for (x, y), deg in ring_core.items():
        if deg > 150:
            shade = Y[5] if (x + y) % 3 == 0 else Y[4]
        elif deg > 105:
            shade = Y[4] if (x % 2 == 0) else Y[3]
        elif deg > 55:
            shade = Y[3] if (x % 3 != 0) else Y[2]
        else:
            shade = Y[2] if y < 17 else Y[1]
        put(img, x, y, shade)

    # Brass pivot pins connecting half-ring ends to tilted globe
    for px, py, col in [
        (7, 10, Y[0]), (8, 10, Y[0]),
        (7, 11, Y[4]), (8, 11, Y[3]),
        (7, 12, Y[0]), (8, 12, Y[0]),
        (23, 13, Y[0]), (24, 13, Y[0]),
        (23, 14, Y[3]), (24, 14, Y[2]),
        (23, 15, Y[0]), (24, 15, Y[0]),
    ]:
        put(img, px, py, col)

    # 3. Brass pedestal stem & flared oval foot
    pedestal_rows = {
        24: (13, [Y[0], Y[4], Y[3], Y[2], Y[1], Y[0]]),
        25: (11, [Y[0], Y[4], Y[5], Y[4], Y[3], Y[3], Y[2], Y[1], Y[1], Y[0]]),
        26: (9, [Y[0], Y[4], Y[5], Y[5], Y[4], Y[4], Y[3], Y[3], Y[2], Y[2], Y[1], Y[1], Y[1], Y[0]]),
        27: (9, [Y[0], Y[3], Y[4], Y[4], Y[3], Y[3], Y[2], Y[2], Y[2], Y[1], Y[1], Y[1], Y[0], Y[0]]),
        28: (11, [Y[0]] * 10),
    }
    for py, (sx, cols) in pedestal_rows.items():
        for i, col in enumerate(cols):
            put(img, sx + i, py, col)

    # 4. Open blue globe bowl (tilted ~12 degrees clockwise)
    tilt = math.radians(12.0)
    ct, st = math.cos(tilt), math.sin(tilt)
    ecx, ecy = 15.6, 11.7
    ea, eb = 7.25, 2.65
    gcx, gcy, gr = 15.5, 13.6, 7.35

    def rim_d2(px, py):
        dx, dy = px - ecx, py - ecy
        ux = dx * ct + dy * st
        uy = -dx * st + dy * ct
        return (ux / ea) ** 2 + (uy / eb) ** 2, ux, uy

    globe_mask = set()
    for y in range(8, 23):
        for x in range(7, 25):
            ed2, _, _ = rim_d2(x, y)
            in_rim = ed2 <= 1.04
            plane_y = ecy + (x - ecx) * math.tan(tilt)
            in_lower_sphere = ((x - gcx) ** 2 + (y - gcy) ** 2 <= gr ** 2) and (y >= plane_y)
            if in_rim or in_lower_sphere:
                globe_mask.add((x, y))

    # Paint exterior blue ocean + gold-edged map continents
    for x, y in globe_mask:
        if is_border_4(globe_mask, x, y):
            put(img, x, y, B[0])
            continue
        nx = (x - gcx) / gr
        ny = (y - gcy) / gr
        nz = math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx + ny * ny)))
        light = -0.58 * nx - 0.55 * ny + 0.60 * nz
        if light > 0.62:
            col = B[5]
        elif light > 0.35:
            col = B[4]
        elif light > 0.08:
            col = B[3]
        elif light > -0.18:
            col = B[2]
        else:
            col = B[1]
        put(img, x, y, col)

    # Painted map continents with subtle gold coastline pixels on visible globe front
    continents_land = [
        (11, 15), (12, 15), (13, 15),
        (11, 16), (12, 16), (13, 16), (14, 16),
        (12, 17), (13, 17),
        (18, 16), (19, 16), (20, 16),
        (18, 17), (19, 17), (20, 17),
        (19, 18),
    ]
    continents_gold = [
        (10, 15), (14, 15), (11, 17), (14, 17), (13, 18),
        (17, 16), (21, 16), (17, 17), (20, 18), (16, 18), (15, 19),
    ]
    for lx, ly in continents_gold:
        if (lx, ly) in globe_mask and not is_border_4(globe_mask, lx, ly):
            put(img, lx, ly, Y[3] if lx < 16 else Y[2])
    for lx, ly in continents_land:
        if (lx, ly) in globe_mask and not is_border_4(globe_mask, lx, ly):
            put(img, lx, ly, M[4] if lx < 15 else M[3])

    # 5. Open top plane: dark soil interior + back gold rim
    for y in range(8, 16):
        for x in range(8, 24):
            ed2, ux, uy = rim_d2(x, y)
            if ed2 <= 0.68:
                scol = S[2] if (ux < -1.0 and uy < 0) else (S[1] if ux < 2.5 else S[0])
                put(img, x, y, scol)
            elif ed2 <= 1.06:
                if ux < -2.0:
                    rcol = Y[4]
                elif ux < 2.0:
                    rcol = Y[3]
                else:
                    rcol = Y[2]
                if ed2 > 0.94 and uy < 0:
                    rcol = Y[0]
                put(img, x, y, rcol)

    # 6. Lush tulip leaves and stems emerging from the open bowl
    leaf_pixels = [
        # Arching left leaf
        (9, 11, F[3]), (8, 10, F[4]), (7, 10, F[5]), (6, 10, F[4]), (5, 11, F[0]),
        (9, 12, F[2]), (8, 11, F[3]), (7, 11, F[2]), (6, 11, F[0]), (8, 9, F[0]), (7, 9, F[0]), (6, 9, F[0]),
        # Center-left & center foliage fill
        (11, 11, F[2]), (12, 11, F[4]), (13, 11, F[5]), (14, 11, F[3]), (15, 11, F[2]),
        (12, 10, F[0]), (13, 10, F[4]), (14, 10, F[5]), (15, 10, F[2]), (14, 9, F[4]), (13, 9, F[0]),
        (11, 12, F[1]), (12, 12, F[3]), (13, 12, F[2]), (14, 12, F[2]), (15, 12, F[1]),
        # Center-right & arching right leaf
        (17, 12, F[2]), (18, 12, F[4]), (19, 12, F[3]), (20, 12, F[2]), (21, 13, F[1]),
        (18, 11, F[3]), (19, 11, F[4]), (20, 11, F[3]), (21, 11, F[4]), (22, 11, F[3]), (23, 12, F[2]), (24, 12, F[0]),
        (18, 10, F[0]), (19, 10, F[0]), (20, 10, F[0]), (21, 10, F[0]), (22, 10, F[0]), (23, 11, F[0]),
        (22, 12, F[1]), (23, 13, F[0]),
    ]
    for lx, ly, lcol in leaf_pixels:
        put(img, lx, ly, lcol)

    # Three crisp tulip stems (outlined on right/shadow side, bright green on left)
    # Left stem -> tulip at left_x=5, top_y=3 (base at x=8, y=9)
    for sy, sx in [(9, 9), (10, 10), (11, 10)]:
        put(img, sx - 1, sy, F[0])
        put(img, sx, sy, F[4])
        put(img, sx + 1, sy, F[1])
    # Center stem -> tulip at left_x=13, top_y=1 (base at x=16, y=7)
    for sy in range(7, 13):
        put(img, 15, sy, F[0])
        put(img, 16, sy, F[4] if sy < 10 else F[3])
        put(img, 17, sy, F[1] if sy < 10 else F[0])
    # Right stem -> tulip at left_x=21, top_y=4 (base at x=24, y=10 -> curves into x=20, y=13)
    for sy, sx in [(10, 23), (11, 22), (12, 21), (13, 20)]:
        put(img, sx - 1, sy, F[0])
        put(img, sx, sy, F[3])
        put(img, sx + 1, sy, F[0])

    # Re-stroke front gold-edged bowl rim over the soil/stem bases so plants emerge from inside
    for y in range(11, 16):
        for x in range(8, 24):
            ed2, ux, uy = rim_d2(x, y)
            if uy >= 0.35 and 0.66 <= ed2 <= 1.08:
                if ed2 > 0.96:
                    put(img, x, y, Y[0])
                else:
                    if ux < -2.2:
                        put(img, x, y, Y[5])
                    elif ux < 1.8:
                        put(img, x, y, Y[4])
                    elif ux < 4.5:
                        put(img, x, y, Y[3])
                    else:
                        put(img, x, y, Y[2])

    # 7. Three white tulips emerging above
    draw_tulip_cup(img, 5, 3, lean=-1)
    draw_tulip_cup(img, 13, 1, lean=0)
    draw_tulip_cup(img, 21, 4, lean=1)

    return img


def draw_inverted_trumpet_leg(img, cx, side_loop_dir):
    Y = PAL["yellow"]
    # Coiled herald-trumpet tubing bracket tucked under rail beside stem
    bx = int(cx + side_loop_dir * 4.5)
    for dy in range(18, 22):
        for dx in range(-2, 3):
            px = bx + dx
            if dy in (18, 21) or dx in (-2, 2):
                if not (abs(dx) == 2 and dy == 21):
                    put(img, px, dy, Y[0])
            else:
                put(img, px, dy, Y[3] if dx <= 0 else Y[2])
    # Open center hole of coiled trumpet tubing loop
    put(img, bx, 19, Y[0])
    put(img, bx, 20, (0, 0, 0, 0))

    # Exponentially flaring inverted trumpet bell rows: (y, half_width)
    bell_profile = [
        (18, 2.5),  # Top ferrule under gold rail (6 px)
        (19, 1.5),  # Narrow trumpet stem (4 px)
        (20, 2.0),  # Mid stem ferrule bead (5-6 px)
        (21, 2.5),  # Upper bell neck (6 px)
        (22, 3.5),  # Flaring bell (8 px)
        (23, 5.0),  # Flaring bell (11 px)
        (24, 6.5),  # Broad bell flare (14 px)
        (25, 7.5),  # Flared rim top (16 px)
        (26, 7.5),  # Rolled circular foot rim (16 px)
        (27, 5.5),  # Front 3/4 curved base edge (12 px)
    ]
    bell_mask = set()
    row_spans = {}
    for y, hw in bell_profile:
        x0 = int(math.floor(cx - hw + 0.5))
        x1 = int(math.ceil(cx + hw - 0.5))
        row_spans[y] = (x0, x1)
        for x in range(x0, x1 + 1):
            bell_mask.add((x, y))

    for y, (x0, x1) in row_spans.items():
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or is_border_4(bell_mask, x, y):
                put(img, x, y, Y[0])
                continue
            u = (x - x0) / float(span)
            # Rolled bottom rim bead highlight at y == 26
            if y == 26:
                if u < 0.38:
                    col = Y[5]
                elif u < 0.65:
                    col = Y[4]
                elif u < 0.84:
                    col = Y[3]
                else:
                    col = Y[2]
            elif y == 20:
                col = Y[5] if u < 0.45 else Y[3]
            else:
                # Polished conical brass reflection bands
                if u < 0.17:
                    col = Y[3]
                elif u < 0.36:
                    col = Y[5] if y >= 22 else Y[4]
                elif u < 0.56:
                    col = Y[4] if u < 0.45 else Y[3]
                elif u < 0.78:
                    col = Y[1]
                else:
                    col = Y[2]
            put(img, x, y, col)


def build_fanfare_bench():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    R = PAL["red"]
    Y = PAL["yellow"]
    P = PAL["pavement"]

    # 1. Grounded contact shadows under both broad flared trumpet feet + soft bridge
    draw.rectangle([16, 27, 31, 28], fill=P[1])
    draw_ellipse_shadow(img, 11.5, 27.6, 8.6, 2.0, P[1], P[0])
    draw_ellipse_shadow(img, 35.5, 27.6, 8.6, 2.0, P[1], P[0])

    # 2. Two inverted brass trumpet bells forming legs and broad circular feet
    draw_inverted_trumpet_leg(img, 11.5, side_loop_dir=1)
    draw_inverted_trumpet_leg(img, 35.5, side_loop_dir=-1)

    # 3. Straight gold front rail beneath the cushion (x: 4..43, y: 14..17) + end finials
    for fx in (3, 44):
        put(img, fx, 14, Y[0])
        put(img, fx, 15, Y[4] if fx == 3 else Y[2])
        put(img, fx, 16, Y[0])

    for x in range(4, 44):
        if x in (4, 43):
            for y in range(14, 18):
                put(img, x, y, Y[0])
            continue
        # y=14: bright upper gold rail molding
        put(img, x, 14, Y[5] if x < 18 else (Y[4] if x < 34 else Y[3]))
        # y=15: decorative royal frieze with fanfare relief studs
        if x in (9, 13, 18, 23, 28, 34, 38):
            put(img, x, 15, Y[5] if x < 28 else Y[4])
        elif x in (10, 14, 19, 24, 29, 35, 39):
            put(img, x, 15, Y[1])
        else:
            put(img, x, 15, Y[3] if x < 30 else Y[2])
        # y=16: lower rail shadow lip (with reinforced brass bosses over trumpet necks)
        if 9 <= x <= 14 or 33 <= x <= 38:
            put(img, x, 16, Y[3] if (x < 13 or (33 <= x <= 35)) else Y[2])
        else:
            put(img, x, 16, Y[2] if x < 24 else Y[1])
        # y=17: straight dark bronze bottom outline of front rail
        put(img, x, 17, Y[0])

    # 4. Narrow crimson bench cushion (3/4 top plane y: 4..10, front bolster face y: 10..13)
    cushion_mask = set()
    for y in range(4, 14):
        for x in range(4, 44):
            if y == 4 and (x <= 5 or x >= 42):
                continue
            if y == 5 and (x == 4 or x == 43):
                continue
            if y == 13 and (x == 4 or x == 43):
                continue
            cushion_mask.add((x, y))

    tuft_xs = (11, 19, 28, 36)
    for x, y in cushion_mask:
        if is_border_4(cushion_mask, x, y) or y == 13:
            put(img, x, y, R[0])
            continue
        # Top plane (y: 5..9)
        if y == 5:
            col = R[5] if 7 <= x <= 18 else (R[4] if x <= 35 else R[3])
        elif y <= 9:
            col = R[3] if x <= 33 else R[2]
            if y == 6 and x < 26:
                col = R[4]
        # Front bolster highlight ridge (y == 10)
        elif y == 10:
            col = R[4] if x <= 30 else R[3]
        # Plump front face of crimson cushion (y: 11..12)
        elif y == 11:
            col = R[2] if x <= 35 else R[1]
        else:
            col = R[1]
        put(img, x, y, col)

    # Tufted upholstery dimples, gold pips, and bolster gather creases
    for tx in tuft_xs:
        put(img, tx - 1, 7, R[1])
        put(img, tx + 1, 7, R[2])
        put(img, tx, 6, R[2])
        put(img, tx, 8, R[4])
        put(img, tx, 7, Y[4])  # Tiny gold upholstery button pip
        # Subtle bolster seam gather below each tuft
        put(img, tx, 10, R[2])
        put(img, tx, 11, R[1])

    return img


def draw_rocker_foot(img, x_start, x_end, strut_x, outer_left):
    Y = PAL["yellow"]
    # Vertical strut under bowl
    for sy in range(23, 27):
        put(img, strut_x - 1, sy, Y[0])
        put(img, strut_x, sy, Y[2] if sy <= 24 else Y[3])
        put(img, strut_x + 1, sy, Y[1] if sy <= 24 else Y[2])
        put(img, strut_x + 2, sy, Y[0])

    # Curved crescent rocker blade
    mid_x = 0.5 * (x_start + x_end)
    arc_samples = []
    for i in range(60):
        ax = x_start + (x_end - x_start) * (i / 59.0)
        dx = ax - mid_x
        # Asymmetric rocker curve: higher curled scroll on outer end
        if (outer_left and dx < 0) or ((not outer_left) and dx > 0):
            ay = 27.1 - 0.115 * (dx * dx)
        else:
            ay = 27.1 - 0.065 * (dx * dx)
        arc_samples.append((ax, ay))

    blade_outer = set()
    blade_core = set()
    for y in range(23, 29):
        for x in range(x_start - 1, x_end + 2):
            best = min((x - ax) ** 2 + (y - ay) ** 2 for ax, ay in arc_samples)
            dist = math.sqrt(best)
            if dist <= 1.45:
                blade_outer.add((x, y))
                if dist <= 0.72:
                    blade_core.add((x, y))

    for x, y in blade_outer:
        put(img, x, y, Y[0])
    for x, y in blade_core:
        put(img, x, y, Y[5] if x < 14 else Y[4] if x < 22 else Y[3])

    # Upturned outer scroll curl accent
    sx = x_start if outer_left else x_end
    put(img, sx, 24, Y[0])
    put(img, sx, 25, Y[5] if outer_left else Y[4])
    put(img, sx + (1 if outer_left else -1), 24, Y[4] if outer_left else Y[3])


def build_pearl_shell_bassinet():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    W = PAL["white"]
    PK = PAL["pink"]
    Y = PAL["yellow"]
    P = PAL["pavement"]

    # 1. Grounded contact shadows under both rocker feet
    draw_ellipse_shadow(img, 9.5, 29.0, 5.5, 1.5, P[1], P[0])
    draw_ellipse_shadow(img, 21.5, 29.0, 5.5, 1.5, P[1], P[0])
    for x in range(13, 19):
        put(img, x, 29, P[1])

    # 2. High ribbed pearl-white scallop shell headboard (y: 1..14, x: 5..26)
    hcx, hcy = 15.5, 15.2
    shell_mask = set()
    shell_polar = {}
    for y in range(1, 15):
        for x in range(4, 28):
            dx, dy = x - hcx, y - hcy
            r = math.hypot(dx, dy)
            deg = math.degrees(math.atan2(dy, dx))  # -90 is straight up
            if -162.0 <= deg <= -18.0:
                u = (deg + 90.0) / 66.0  # -1..+1 across the 7-lobed fan
                if abs(u) <= 1.05:
                    lobe_phase = 7.0 * math.pi * u
                    r_max = 13.3 - 2.3 * (u * u) + 0.85 * math.cos(lobe_phase)
                    if r <= r_max and y <= 14:
                        shell_mask.add((x, y))
                        shell_polar[(x, y)] = (u, lobe_phase, r)

    for x, y in shell_mask:
        if is_border_4(shell_mask, x, y):
            put(img, x, y, W[0])
            continue
        u, phase, r = shell_polar[(x, y)]
        wave = math.cos(phase)
        slope = -math.sin(phase)  # Positive on left-facing slope of each convex rib
        # 6 radiating rib grooves at wave troughs
        if wave < -0.68 and r > 4.0:
            col = W[2] if u < 0.0 else W[1]
        else:
            lit = 0.55 - 0.35 * u + 0.32 * slope - (0.18 if y >= 10 else 0.0)
            if lit > 0.72:
                col = W[6]
            elif lit > 0.48:
                col = W[5]
            elif lit > 0.25:
                col = W[4]
            elif lit > 0.05:
                col = W[3]
            else:
                col = W[2]
        put(img, x, y, col)

    # 3. Two curved gilded rocker feet underneath the shallow bowl
    draw_rocker_foot(img, 4, 13, strut_x=9, outer_left=True)
    draw_rocker_foot(img, 18, 27, strut_x=21, outer_left=False)

    # 4. Oval rose mattress (3/4 top plane y: 10..17, x: 5..26)
    mcx, mcy, mrx, mry = 15.5, 14.0, 10.6, 3.8
    mattress_mask = set()
    for y in range(10, 19):
        for x in range(5, 27):
            if ((x - mcx) / mrx) ** 2 + ((y - mcy) / mry) ** 2 <= 1.0:
                mattress_mask.add((x, y))

    for x, y in mattress_mask:
        if is_border_4(mattress_mask, x, y):
            put(img, x, y, PK[0])
            continue
        nx = (x - mcx) / mrx
        ny = (y - mcy) / mry
        if nx < -0.25 and ny < 0.15:
            col = PK[5] if ny < -0.2 else PK[4]
        elif nx < 0.35 and ny < 0.35:
            col = PK[4] if (nx < 0.05 and ny < 0.0) else PK[3]
        elif nx < 0.72:
            col = PK[2]
        else:
            col = PK[1]
        put(img, x, y, col)

    # Plump miniature oval rose pillow at head-left & soft coverlet fold
    for py in range(12, 16):
        for px in range(7, 13):
            d = ((px - 9.6) / 2.6) ** 2 + ((py - 13.6) / 1.7) ** 2
            if d <= 0.72:
                put(img, px, py, PK[5] if (px + py) <= 22 else PK[4])
            elif d <= 1.08 and px >= 10:
                put(img, px, py, PK[2])
    for py in range(12, 17):
        if (14, py) in mattress_mask and not is_border_4(mattress_mask, 14, py):
            put(img, 14, py, PK[2])
            put(img, 15, py, PK[4] if py <= 14 else PK[3])

    # 5. Shallow gilded shell bowl cradling the mattress (x: 3..28, y: 13..23)
    bowl_mask = set()
    for y in range(13, 24):
        for x in range(3, 29):
            nx = (x - 15.5) / 12.6
            if abs(nx) > 1.0:
                continue
            # Scalloped front upper rim dipping down across center, curling up at side wings
            scallop = 0.45 * math.cos(5.0 * math.pi * nx)
            top_edge = 16.3 - 3.1 * (nx ** 4) + scallop
            bot_edge = 23.3 - 6.6 * (nx ** 2)
            if top_edge <= y <= bot_edge:
                bowl_mask.add((x, y))

    for x, y in bowl_mask:
        if is_border_4(bowl_mask, x, y):
            put(img, x, y, Y[0])
            continue
        # Radial gilded shell flutes converging toward lower-center hinge (15.5, 23.5)
        dx = x - 15.5
        dy = 24.2 - y
        ang = math.atan2(dx, max(1.0, dy))  # negative on left, positive on right
        flute_wave = math.cos(7.5 * ang)
        nx = dx / 12.0

        # Upper scalloped rim bevel gleams brightest
        is_rim_highlight = (x, y - 1) in bowl_mask and is_border_4(bowl_mask, x, y - 1)
        if is_rim_highlight:
            col = Y[5] if nx < 0.15 else (Y[4] if nx < 0.65 else Y[3])
        elif flute_wave < -0.62:
            # Recessed radial shell flute line
            col = Y[2] if nx < 0.0 else Y[1]
        else:
            lit = 0.52 - 0.42 * nx - 0.15 * math.sin(7.5 * ang)
            if lit > 0.72:
                col = Y[5]
            elif lit > 0.46:
                col = Y[4]
            elif lit > 0.22:
                col = Y[3]
            elif lit > 0.0:
                col = Y[2]
            else:
                col = Y[1]
        put(img, x, y, col)

    # Small golden shell hinge volute accent at bottom-center of bowl
    put(img, 15, 22, Y[5])
    put(img, 16, 22, Y[3])

    return img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-court-globe-flowerpot", (32, 32), build_globe_flowerpot()),
        ("fa-court-fanfare-bench", (48, 32), build_fanfare_bench()),
        ("fa-court-pearl-shell-bassinet", (32, 32), build_pearl_shell_bassinet()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()