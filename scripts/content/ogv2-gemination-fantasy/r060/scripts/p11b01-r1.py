import math
import os
import random
import sys
from PIL import Image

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


def hex_to_rgba(hx):
    hx = hx.lstrip("#")
    return (int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16), 255)


ALLOWED_RGB = set()
C = {}
for ramp_name, hex_list in PALETTE.items():
    C[ramp_name] = [hex_to_rgba(h) for h in hex_list]
    for h in hex_list:
        rgba = hex_to_rgba(h)
        ALLOWED_RGB.add((rgba[0], rgba[1], rgba[2]))


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: size must be {(expected_w, expected_h)}, got {img.size}")
    pixels = img.load()
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_split_dye_log():
    """32x16 split dye log: rough brown bark cylinder exterior, split flat deep-red
    heartwood top plane with sapwood rim bending around a branch fork, and an angled
    circular/D-shaped cut right end showing concentric heartwood growth rings."""
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = random.Random(42)

    wood = C["wood"]
    darkwood = C["darkwood"]
    cream = C["cream"]
    red = C["red"]
    maple = C["maple"]
    aka = C["aka"]
    ink = C["ink"]

    def y_back_split(x):
        if x < 6:
            return 5 - int((x - 3) * 1.0)
        return 2 if x <= 16 else 3

    def y_front_split(x):
        if x <= 11:
            return 7
        return 8

    def y_bot_bark(x):
        if x <= 3:
            return 11
        if x <= 5:
            return 12
        if x <= 16:
            return 13 + (1 if x in (9, 10, 14, 15) else 0)
        if x <= 26:
            return 14
        return 13

    # 1. Soft opaque contact shadow underneath log
    for x in range(3, 29):
        yb = y_bot_bark(x)
        sy = min(15, yb + 1)
        put(img, x, sy, ink[1] if x in (3, 4, 27, 28) else ink[0])
        if 7 <= x <= 25 and yb + 2 <= 15:
            put(img, x, yb + 2, ink[1])

    # 2. Back rough brown bark ridge (wrapping over upper-back edge of split log)
    for x in range(5, 27):
        yb = y_back_split(x)
        put(img, x, yb - 2, wood[0])
        ridge_col = wood[5] if x <= 15 else wood[4]
        if x in (8, 14, 19, 23):
            ridge_col = wood[3]
        put(img, x, yb - 1, ridge_col)

    # Small branch fork stub protruding from upper-back bark around x=9..13
    fork_pixels = {
        (9, 1): wood[0],
        (10, 0): wood[0],
        (11, 0): wood[0],
        (12, 0): wood[0],
        (13, 1): wood[0],
        (10, 1): wood[5],
        (11, 1): cream[3],
        (12, 1): wood[3],
        (9, 2): wood[4],
        (10, 2): wood[2],
        (11, 2): maple[1],
        (12, 2): wood[3],
        (13, 2): wood[2],
    }
    for (fx, fy), col in fork_pixels.items():
        put(img, fx, fy, col)

    # 3. Left rounded bark end (x=1..5)
    left_bark = [
        (4, 2, wood[0]), (4, 3, wood[4]),
        (3, 3, wood[0]), (3, 4, wood[5]),
        (2, 4, wood[0]), (2, 5, wood[4]), (2, 6, wood[5]), (2, 7, wood[4]),
        (1, 6, wood[0]), (1, 7, wood[0]), (1, 8, wood[0]), (1, 9, wood[0]),
        (2, 8, wood[3]), (2, 9, wood[2]), (2, 10, darkwood[0]),
        (3, 11, darkwood[0]),
    ]
    for lx, ly, col in left_bark:
        put(img, lx, ly, col)

    # 4. Thick front cylindrical rough brown bark wall (y = y_front_split+1 .. y_bot_bark)
    fissure_set = {
        (6, 9), (7, 9), (11, 9), (16, 10), (17, 10), (20, 10),
        (5, 11), (9, 11), (10, 11), (14, 11), (15, 11), (19, 12),
        (8, 12), (12, 12), (13, 12), (18, 12),
    }
    highlight_plates = {
        (4, 8), (5, 8), (6, 8), (8, 8), (9, 8), (10, 8),
        (12, 9), (13, 9), (14, 9), (17, 9), (18, 9),
        (5, 9), (9, 10), (13, 10),
    }
    for x in range(3, 23):
        yf = y_front_split(x)
        yb = y_bot_bark(x)
        for y in range(yf + 1, yb + 1):
            if y == yb:
                put(img, x, y, darkwood[0])
            elif y == yb - 1:
                put(img, x, y, darkwood[1] if (x + y) % 3 == 0 else wood[1])
            elif (x, y) in fissure_set:
                put(img, x, y, wood[1] if y < yb - 2 else darkwood[1])
            elif (x, y) in highlight_plates:
                put(img, x, y, wood[5] if x < 14 else wood[4])
            else:
                depth = y - (yf + 1)
                if depth == 0:
                    put(img, x, y, wood[4] if x < 16 else wood[3])
                elif depth == 1:
                    put(img, x, y, wood[3] if (x + rng.randint(0, 1)) % 2 == 0 else wood[4])
                else:
                    put(img, x, y, wood[2])

    # 5. Split top/angled plane: rich deep red heartwood framed by thin cream sapwood
    def y_chord_right(x):
        return 8.3 - 0.92 * (x - 20.0)

    for x in range(3, 26):
        yb = y_back_split(x)
        yf = y_front_split(x)
        for y in range(yb, yf + 1):
            # Clip right side cleanly at the angled right cut face chord
            if x >= 20 and y >= y_chord_right(x):
                continue
            # Back sapwood streak that bends 1px around the fork knot at x=10..12
            if x in (10, 11, 12) and y == yb:
                put(img, x, y, maple[0] if x == 11 else wood[2])
            elif (x in (10, 11, 12) and y == yb + 1) or (x not in (10, 11, 12) and y == yb):
                put(img, x, y, cream[4] if x <= 16 else cream[3])
            elif y == yf:
                # Front split edge lip catching top-left light
                put(img, x, y, cream[3] if x % 3 != 0 else aka[5])
            else:
                # Deep red / bright red longitudinal heartwood face with wood grain
                rel_y = y - yb
                if rel_y == 1:
                    col = red[4] if x in (5, 6, 7, 8, 14, 15, 16, 17) else red[3]
                elif rel_y == 2:
                    # Central heartwood pith / dark grain line
                    col = maple[1] if x % 4 != 0 else red[1]
                elif rel_y == 3:
                    col = red[3] if x <= 15 else red[2]
                else:
                    col = red[2] if x % 2 == 0 else maple[3]
                put(img, x, y, col)

    # 6. Right angled cut cross-section face (x=20..30, y=2..14) with clear growth rings
    cx_e, cy_e = 24.7, 8.1
    rx_e, ry_e = 5.0, 5.9
    pith_x, pith_y = 24.3, 7.8

    end_mask = set()
    for y in range(1, 15):
        for x in range(19, 31):
            nd = math.hypot((x - cx_e) / rx_e, (y - cy_e) / ry_e)
            if nd <= 1.0 and y >= y_chord_right(x) - 0.15:
                end_mask.add((x, y))

    for (x, y) in end_mask:
        nd = math.hypot((x - cx_e) / rx_e, (y - cy_e) / ry_e)
        on_chord = abs(y - y_chord_right(x)) < 0.65
        is_outer_edge = any(
            (nx, ny) not in end_mask and ny >= y_chord_right(nx) - 0.15
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))
        )

        if is_outer_edge or nd >= 0.87:
            # Rough brown bark outer rim around the cut cross-section
            if is_outer_edge:
                put(img, x, y, darkwood[0] if (x >= 26 or y >= 10) else wood[0])
            else:
                put(img, x, y, wood[3] if y < 8 else wood[2])
        elif nd >= 0.71:
            # Distinct pale cream sapwood outer ring
            if on_chord:
                put(img, x, y, cream[5])
            else:
                put(img, x, y, cream[4] if (x + y) < 34 else cream[3])
        else:
            # Concentric circular heartwood growth rings around pith
            rd = math.hypot((x - pith_x) / 0.85, (y - pith_y) / 1.0)
            lit_half = (x - pith_x) + (y - pith_y) <= 0.5
            if rd < 0.72:
                col = maple[0]
            elif rd < 1.55:
                col = red[4] if lit_half else red[3]
            elif rd < 2.30:
                col = maple[1] if not on_chord else red[2]
            elif rd < 3.15:
                col = red[4] if (lit_half or on_chord) else red[3]
            else:
                col = red[1] if lit_half else maple[2]
            put(img, x, y, col)

    return img


def draw_blueing_paddle_tub():
    """32x32 wooden dye tub with iron hoops and rich blue dye water seen in 3/4 view,
    one long flat wooden paddle leaning diagonally across its rim with an indigo-stained
    broad blade, and a dark indigo dye splash dripping down the front stave."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    wood = C["wood"]
    cedar = C["cedar"]
    steel = C["steel"]
    blue = C["blue"]
    navy = C["navy"]
    ink = C["ink"]

    cx = 15.5
    cy0, rx0, ry0 = 12.0, 13.0, 5.2
    cy1, rx1, ry1 = 24.4, 10.4, 4.3

    # 1. Opaque ground contact shadow under the tub
    for y in range(24, 31):
        for x in range(3, 29):
            sd = math.hypot((x - 15.8) / 11.8, (y - 26.8) / 3.7)
            if sd <= 1.0:
                put(img, x, y, ink[1] if sd > 0.86 else ink[0])

    # 2. Coopered wooden tub front wall (frustum connecting top rim ellipse to bottom base)
    def y_front_curve(x_val, t):
        rx_t = rx0 + (rx1 - rx0) * t
        ry_t = ry0 + (ry1 - ry0) * t
        cy_t = cy0 + (cy1 - cy0) * t
        u = (x_val - cx) / rx_t
        if abs(u) > 1.0:
            return None
        return cy_t + ry_t * math.sqrt(max(0.0, 1.0 - u * u))

    wall_pixels = {}
    for x in range(2, 30):
        dx_abs = abs(x - cx)
        if dx_abs > rx0:
            continue
        if dx_abs <= rx1:
            t_max = 1.0
        else:
            t_max = (rx0 - dx_abs) / (rx0 - rx1)

        y_top_edge = y_front_curve(x, 0.0)
        y_bot_edge = y_front_curve(x, t_max)
        if y_top_edge is None or y_bot_edge is None:
            continue

        for y in range(int(math.floor(cy0)), int(math.ceil(y_bot_edge)) + 1):
            # Skip pixels inside top plane ellipse
            if math.hypot((x - cx) / rx0, (y - cy0) / ry0) <= 1.0:
                continue
            if y > y_bot_edge + 0.35:
                continue
            # Binary search height fraction t along stave wall
            lo, hi = 0.0, t_max
            for _ in range(14):
                mid = 0.5 * (lo + hi)
                ym = y_front_curve(x, mid)
                if ym is not None and ym < y:
                    lo = mid
                else:
                    hi = mid
            t = 0.5 * (lo + hi)
            rx_t = rx0 + (rx1 - rx0) * t
            u = max(-1.0, min(1.0, (x - cx) / rx_t))
            wall_pixels[(x, y)] = (u, t)

    stave_seams = (-0.70, -0.36, 0.0, 0.36, 0.70)
    for (x, y), (u, t) in wall_pixels.items():
        is_hoop = (0.22 <= t <= 0.36) or (0.67 <= t <= 0.81)
        is_side_or_bot_outline = any(
            (nx, ny) not in wall_pixels
            and math.hypot((nx - cx) / rx0, (ny - cy0) / ry0) > 1.0
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y + 1))
        )

        if is_hoop:
            if is_side_or_bot_outline or abs(u) > 0.92:
                col = steel[0]
            elif (0.33 <= t <= 0.36) or (0.78 <= t <= 0.81):
                col = steel[1] if u > -0.2 else steel[2]
            else:
                if abs(u + 0.36) < 0.05 or abs(u - 0.18) < 0.05:
                    col = steel[5] if u < 0 else steel[4]
                elif u < -0.58:
                    col = steel[2]
                elif u < -0.08:
                    col = steel[4]
                elif u < 0.38:
                    col = steel[3]
                elif u < 0.72:
                    col = steel[2]
                else:
                    col = steel[1]
            put(img, x, y, col)
        else:
            if is_side_or_bot_outline:
                col = wood[0]
            else:
                seam_dist = min(abs(u - s) for s in stave_seams)
                if seam_dist < 0.045:
                    col = wood[1] if u < 0.15 else wood[0]
                elif u < -0.72:
                    col = wood[3]
                elif u < -0.18:
                    # Bright top-left lit staves
                    near_right_of_seam = any(0.045 <= (u - s) <= 0.11 for s in stave_seams)
                    col = wood[6] if (near_right_of_seam and t < 0.65) else wood[5]
                elif u < 0.24:
                    col = wood[4]
                elif u < 0.62:
                    col = wood[3] if t < 0.55 else wood[2]
                else:
                    col = wood[1]
            put(img, x, y, col)

    # 3. Top wooden rim and hollow inner tub wall
    rx_in, ry_in, cy_in = 11.0, 3.8, 12.15
    top_mask = set()
    inner_mask = set()
    for y in range(6, 19):
        for x in range(2, 30):
            if math.hypot((x - cx) / rx0, (y - cy0) / ry0) <= 1.0:
                top_mask.add((x, y))
            if math.hypot((x - cx) / rx_in, (y - cy_in) / ry_in) <= 1.0:
                inner_mask.add((x, y))

    for (x, y) in top_mask:
        if (x, y) not in inner_mask:
            is_outer_rim = any(
                (nx, ny) not in top_mask and (nx, ny) not in wall_pixels
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            )
            is_inner_rim = any(
                (nx, ny) in inner_mask
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y + 1), (x, y - 1))
            )
            if is_outer_rim:
                put(img, x, y, wood[0])
            elif is_inner_rim and y < cy0:
                put(img, x, y, wood[1])
            else:
                light_score = (cx - x) / rx0 + (cy0 - y) / ry0
                if light_score > 0.45:
                    put(img, x, y, cedar[5])
                elif light_score > -0.15:
                    put(img, x, y, cedar[4])
                elif light_score > -0.65:
                    put(img, x, y, wood[4])
                else:
                    put(img, x, y, wood[3])
        else:
            # Exposed inner wooden staves above water line (lit on inside-right)
            u_in = (x - cx) / rx_in
            if any(abs(u_in - s) < 0.05 for s in stave_seams):
                put(img, x, y, wood[0])
            elif u_in < -0.2:
                put(img, x, y, wood[1])
            elif u_in < 0.35:
                put(img, x, y, wood[2])
            else:
                put(img, x, y, wood[3])

    # 4. Rich blue/indigo dye liquid inside the tub
    cy_w, rx_w, ry_w = 13.15, 11.0, 3.75
    water_mask = set()
    for (x, y) in inner_mask:
        if math.hypot((x - cx) / rx_w, (y - cy_w) / ry_w) <= 1.0:
            water_mask.add((x, y))

    for (x, y) in water_mask:
        wd = math.hypot((x - 15.0) / 9.2, (y - 12.9) / 2.9)
        on_meniscus = any(
            (nx, ny) not in water_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if on_meniscus:
            put(img, x, y, navy[0] if y <= 11 else blue[1])
        elif wd > 0.85:
            put(img, x, y, navy[2] if x > 18 else blue[1])
        elif 0.56 <= wd <= 0.68 and y <= 14:
            put(img, x, y, blue[4])
        elif 0.22 <= wd <= 0.34:
            put(img, x, y, blue[5] if x <= 15 and y <= 13 else blue[4])
        else:
            put(img, x, y, blue[3] if (x + y) < 29 else blue[2])

    # 5. Dark indigo dye splash spilling over front rim & dripping down front stave
    splash_pixels = {
        # Rim spill
        (17, 16): blue[2], (18, 16): blue[3], (19, 16): blue[1], (20, 16): navy[1],
        (17, 17): navy[1], (18, 17): blue[2], (19, 17): blue[1], (20, 17): navy[1], (21, 17): navy[0],
        # Upper stave splash body
        (16, 18): navy[0], (17, 18): navy[1], (18, 18): blue[1], (19, 18): blue[2], (20, 18): navy[1], (21, 18): navy[0],
        (17, 19): navy[0], (18, 19): navy[1], (19, 19): blue[1], (20, 19): navy[1], (21, 19): navy[1],
        # Vertical drip tongues across hoop & lower staves
        (17, 20): navy[1], (17, 21): navy[1], (17, 22): navy[0],
        (19, 20): blue[1], (19, 21): navy[1], (19, 22): navy[1], (19, 23): blue[1], (19, 24): navy[1], (19, 25): navy[0],
        (21, 20): navy[1], (21, 21): navy[0],
    }
    for (sx, sy), col in splash_pixels.items():
        if (sx, sy) in top_mask or (sx, sy) in wall_pixels:
            put(img, sx, sy, col)

    # 6. Long flat wooden paddle leaning diagonally across the tub rim at a ~27 deg slant
    x0, y0 = 3.0, 4.0
    x1, y1 = 28.0, 16.5
    dx_p, dy_p = x1 - x0, y1 - y0
    plen = math.hypot(dx_p, dy_p)
    ux, uy = dx_p / plen, dy_p / plen
    nx_v, ny_v = -uy, ux

    paddle_info = {}
    for y in range(0, h):
        for x in range(0, w):
            rx_p = x - x0
            ry_p = y - y0
            s = rx_p * ux + ry_p * uy
            p = rx_p * nx_v + ry_p * ny_v
            if -0.2 <= s <= 27.8:
                if s <= 2.4:
                    hw = 3.2  # T-bar grip handle
                elif s <= 14.0:
                    hw = 1.82  # Narrow wooden shaft
                elif s <= 17.2:
                    hw = 1.82 + (3.55 - 1.82) * ((s - 14.0) / 3.2)  # Flaring blade shoulder
                elif s <= 26.2:
                    hw = 3.55  # Broad flat rectangular stirring blade
                else:
                    frac = min(1.0, (s - 26.2) / 1.6)
                    hw = 3.55 * math.sqrt(max(0.0, 1.0 - frac * frac))

                if abs(p) <= hw:
                    paddle_info[(x, y)] = (s, p, hw)

    # Cast subtle shadow from suspended paddle shaft onto the dye water below
    for (px_i, py_i), (s, _p, _hw) in paddle_info.items():
        if 7.0 <= s <= 18.5:
            sh_pt = (px_i, py_i + 2)
            if sh_pt in water_mask and sh_pt not in paddle_info:
                put(img, sh_pt[0], sh_pt[1], navy[0])

    # Render the slanted flat paddle (dry cedar handle/shaft -> indigo-stained flat blade)
    for (x, y), (s, p, hw) in paddle_info.items():
        is_outline = any(
            (qx, qy) not in paddle_info
            for qx, qy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        stain_line = 18.4 + 0.65 * math.sin(p * 1.4)
        is_stained = s >= stain_line

        if is_outline:
            put(img, x, y, navy[0] if is_stained else wood[0])
        elif not is_stained:
            # Dry warm cedar wood handle, shaft, and upper blade shoulder
            if p < -0.35 * hw:
                put(img, x, y, cedar[5])
            elif p > 0.45 * hw:
                put(img, x, y, cedar[2])
            else:
                put(img, x, y, cedar[4] if int(s) % 4 != 0 else cedar[3])
        else:
            # Broad flat lower blade richly stained in indigo/blue dye
            if p < -0.42 * hw:
                put(img, x, y, blue[3])
            elif p > 0.48 * hw:
                put(img, x, y, navy[1])
            else:
                # Subtle wet wood grain & glint across flat stained blade face
                if 21.0 <= s <= 24.5 and abs(p + 0.5) < 0.55:
                    put(img, x, y, blue[4])
                elif abs(p - 0.6) < 0.45:
                    put(img, x, y, navy[2])
                else:
                    put(img, x, y, blue[2] if (x + y) % 3 != 0 else navy[3])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-split-dye-log", 32, 16, draw_split_dye_log()),
        ("fa-blueing-paddle-tub", 32, 32, draw_blueing_paddle_tub()),
    ]

    for sprite_id, w, h, img in sprites:
        validate_sprite(img, w, h, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()