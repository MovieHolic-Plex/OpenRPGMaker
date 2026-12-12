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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put(img, x, y, color)


def clamp_idx(val, ramp_len, lo=0):
    return max(lo, min(ramp_len - 1, int(round(val))))


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: non-palette color {(r, g, b)} at ({x}, {y})")


# ---------------------------------------------------------------------------
# 1. fa-rum-barrel-slit-gong (48x32)
# ---------------------------------------------------------------------------
def draw_rum_barrel_slit_gong():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = random.Random(101)

    red = PAL["red"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]
    cream = PAL["cream"]
    kuro = PAL["kuro"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # Soft opaque contact shadow under wedges and barrel belly
    hline(img, 5, 19, 29, pavement[0])
    hline(img, 6, 18, 30, pavement[0])
    hline(img, 7, 17, 29, asphalt[0])
    hline(img, 18, 29, 27, pavement[0])
    hline(img, 19, 28, 26, asphalt[0])
    hline(img, 28, 42, 29, pavement[0])
    hline(img, 29, 41, 30, pavement[0])
    hline(img, 30, 40, 29, asphalt[0])

    # Back upper tips of the two chunky wooden cradle wedges peeking behind cask
    for x in range(6, 11):
        put(img, x, 20, wood[0])
        put(img, x, 21, wood[5] if x < 9 else wood[4])
    for x in range(37, 42):
        put(img, x, 20, wood[0])
        put(img, x, 21, wood[3])

    # Barrel silhouette curves (long horizontal rum cask bulging in middle)
    def barrel_bounds_y(x):
        dx = abs(x - 23.5) / 20.0
        c = dx * dx
        ty = int(round(3.0 + 3.0 * c))
        by = int(round(25.0 - 3.0 * c))
        return ty, by

    def barrel_bounds_x(y):
        dy = abs(y - 14.0) / 11.0
        m = int(round(3.4 + 3.2 * (dy ** 2.2)))
        return m, 47 - m

    # Fill red rum cask body with 3/4 top-down cylindrical shading + stave lines
    stave_fracs = [0.20, 0.41, 0.62, 0.82]
    barrel_mask = set()
    for x in range(3, 45):
        ty, by = barrel_bounds_y(x)
        for y in range(ty, by + 1):
            lx, rx = barrel_bounds_x(y)
            if lx <= x <= rx:
                barrel_mask.add((x, y))

    for (x, y) in barrel_mask:
        ty, by = barrel_bounds_y(x)
        lx, rx = barrel_bounds_x(y)
        is_border = (
            (x - 1, y) not in barrel_mask
            or (x + 1, y) not in barrel_mask
            or (x, y - 1) not in barrel_mask
            or (x, y + 1) not in barrel_mask
        )
        if is_border:
            put(img, x, y, red[0])
            continue

        # Slight recessed 3/4 barrel head on left end (x=4..6)
        if x <= lx + 2 and 7 <= y <= 21:
            if x == lx + 2:
                put(img, x, y, red[0])
            else:
                put(img, x, y, wood[2] if y < 14 else wood[1])
            continue

        t = (y - ty) / max(1.0, float(by - ty))
        # Top plane (t < 0.42) vs curved front face (t >= 0.42), top-left lit
        x_shade = -0.35 if x > 35 else (0.18 if x < 22 else 0.0)
        if t < 0.14:
            shade = 4.0 + x_shade
        elif t < 0.34:
            shade = 4.6 + x_shade
        elif t < 0.46:
            shade = 3.7 + x_shade
        elif t < 0.64:
            shade = 2.9 + x_shade
        elif t < 0.82:
            shade = 2.0 + x_shade
        else:
            shade = 1.2 + x_shade

        # Subtle wood grain dither along staves
        if ((x * 3 + y * 7) % 11 == 0) and 0.15 < t < 0.78:
            shade += 0.35 if rng.random() > 0.45 else -0.35

        # Stave seams
        is_seam = False
        is_below_seam = False
        for sf in stave_fracs:
            sy = ty + int(round(sf * (by - ty)))
            if y == sy:
                is_seam = True
            elif y == sy + 1 and sf <= 0.45:
                is_below_seam = True

        if is_seam:
            idx = clamp_idx(shade - 1.3, len(red), lo=1 if t < 0.65 else 0)
        elif is_below_seam:
            idx = clamp_idx(shade + 0.6, len(red), lo=1)
        else:
            idx = clamp_idx(shade, len(red), lo=1)

        put(img, x, y, red[idx])

    # Chunky wooden cradle wedges in front/underneath left & right sides of cask
    def draw_wedge(x0, x1, is_left):
        for x in range(x0, x1 + 1):
            # Wedge tapers toward center of barrel
            if is_left:
                frac = (x - x0) / float(x1 - x0)  # 0 outer, 1 inner
                top_w = 22 + int(round(2.6 * frac))
            else:
                frac = (x1 - x) / float(x1 - x0)  # 0 outer, 1 inner
                top_w = 22 + int(round(2.6 * frac))
            bot_w = 28

            for y in range(top_w, bot_w + 1):
                if x == x0 or x == x1 or y == top_w or y == bot_w:
                    put(img, x, y, wood[0])
                elif y == top_w + 1:
                    # Angled top bevel of chunky wedge
                    c = wood[6] if (is_left and x < x0 + 5) else (wood[5] if is_left else wood[4])
                    put(img, x, y, c)
                else:
                    base = 4 if is_left else 3
                    if y >= bot_w - 1:
                        base -= 2
                    elif y >= top_w + 4:
                        base -= 1
                    if not is_left and x >= x1 - 2:
                        base -= 1
                    # Woodgrain streak
                    if (x + y * 2) % 5 == 0:
                        base = max(1, base - 1)
                    put(img, x, y, wood[max(1, min(6, base))])

    draw_wedge(6, 17, True)
    draw_wedge(30, 41, False)

    # Helper to draw one vertical curved steel barrel hoop
    def draw_hoop(base_x, curve_dir):
        for y in range(2, 27):
            # Curve slightly around cylinder depth
            dy = (y - 14.0) / 11.0
            shift = int(round(curve_dir * (1.0 - dy * dy) * 0.9))
            hx = base_x + shift
            ty, by = barrel_bounds_y(hx)
            hy0 = ty - 1
            hy1 = by
            # Don't overwrite front face of wooden wedges below y=22
            if (6 <= hx <= 17 or 30 <= hx <= 41) and y >= 22:
                continue
            if hy0 <= y <= hy1:
                if y == hy0 or y == hy1:
                    put(img, hx, y, steel[0])
                    put(img, hx + 1, y, steel[0])
                else:
                    t = (y - hy0) / max(1.0, float(hy1 - hy0))
                    if t < 0.22:
                        c0, c1 = steel[5], steel[4]
                    elif t < 0.36:
                        c0, c1 = steel[6], steel[5]
                    elif t < 0.58:
                        c0, c1 = steel[4], steel[3]
                    elif t < 0.78:
                        c0, c1 = steel[3], steel[2]
                    else:
                        c0, c1 = steel[2], steel[1]
                    put(img, hx, y, c0)
                    put(img, hx + 1, y, c1)
                    # Cast 1px shadow on red stave to the right of hoop
                    if (hx + 2, y) in barrel_mask and y > hy0 + 1 and y < hy1 - 1:
                        put(img, hx + 2, y, red[1] if t < 0.5 else red[0])
                # Rivet detail on front face
                if y == 13:
                    put(img, hx, y, steel[6])
                    put(img, hx + 1, y + 1, steel[1])

    draw_hoop(7, -1)
    draw_hoop(11, -1)
    draw_hoop(35, 1)
    draw_hoop(39, 1)

    # Wide black sound slit across the top plane (x=14..33, y=6..9)
    slit_x0, slit_x1 = 14, 33
    # Upper dark rim & lower lit raw-wood carved bevel
    hline(img, slit_x0, slit_x1, 5, red[0])
    for x in range(slit_x0, slit_x1 + 1):
        put(img, x, 10, cedar[5] if x < 26 else cedar[4])
        put(img, x, 11, red[4] if x < 28 else red[3])
    vline(img, slit_x0 - 1, 6, 9, red[0])
    vline(img, slit_x1 + 1, 6, 9, cedar[3])

    # Deep black resonant slit interior (with stepped slit-gong end notches)
    for y in range(6, 10):
        for x in range(slit_x0, slit_x1 + 1):
            # Slight gong-lip narrowing in middle row y=6 so ends look like gong keyholes
            if y == 6 and (18 <= x <= 29):
                put(img, x, y, wood[0])
            else:
                put(img, x, y, kuro[0] if (y <= 7 or x <= 16 or x >= 31) else ink[0])

    # Padded mallet on front face, handle tucked under the front-right hoop (hx ~ 35..36)
    # 1) Mallet wooden handle (x=22..39)
    for x in range(22, 40):
        sy = 16 if x < 31 else 17
        # 1px shadow on cask stave below shaft
        if x < 39:
            put(img, x, sy + 3, red[0])
        put(img, x, sy - 1, wood[0])
        put(img, x, sy, cedar[6] if x < 29 else cedar[5])
        put(img, x, sy + 1, cedar[4] if x < 32 else cedar[3])
        put(img, x, sy + 2, wood[0])
    # Rounded handle tip sticking out past the hoop at x=39..40
    vline(img, 40, 17, 18, wood[0])

    # 2) Re-draw the front hoop strap (hx=36..37 at y=15..20) OVER the mallet handle!
    hx = 36
    for y in range(15, 20):
        # Crease shadow where handle ducks under hoop
        put(img, hx - 1, y, steel[0] if y in (16, 19) else wood[0])
        if y == 15 or y == 19:
            put(img, hx, y, steel[4])
            put(img, hx + 1, y, steel[3])
        else:
            # Raised highlight where metal hoop bridges over shaft
            put(img, hx, y, steel[6])
            put(img, hx + 1, y, steel[5])
    vline(img, hx + 2, 16, 19, steel[0])

    # 3) Padded cream mallet head (x=15..21, y=13..19) + cord neck tie at x=22
    vline(img, 22, 15, 18, wood[0])
    put(img, 22, 16, red[4])
    put(img, 22, 17, red[2])

    cx, cy = 18.0, 16.0
    for y in range(12, 21):
        for x in range(14, 23):
            dist = math.hypot(x - cx, y - cy)
            if dist <= 3.6:
                if dist >= 2.75:
                    put(img, x, y, cream[0])
                else:
                    # Spherical top-left lit soft padding
                    ld = math.hypot(x - (cx - 1.1), y - (cy - 1.1))
                    if ld < 1.1:
                        c = cream[6]
                    elif ld < 2.0:
                        c = cream[5]
                    elif ld < 2.9:
                        c = cream[4]
                    elif ld < 3.7:
                        c = cream[2]
                    else:
                        c = cream[1]
                    put(img, x, y, c)
            elif 3.6 < dist <= 4.3 and y >= 18 and x >= 17:
                put(img, x, y, red[0])

    return img


# ---------------------------------------------------------------------------
# 2. fa-pirate-flag-quilt (48x32)
# ---------------------------------------------------------------------------
def draw_pirate_flag_quilt():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    navy = PAL["navy"]
    cream = PAL["cream"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 3/4 perspective floor trapezoid bounds + organic heavy-fabric edge wave
    def left_edge(y):
        t = (y - 3.0) / 23.0
        wave = 0.45 * math.sin(y * 0.55)
        return int(round(6.0 - 3.0 * t + wave))

    def right_edge(y):
        t = (y - 3.0) / 23.0
        wave = 0.45 * math.sin(y * 0.5 + 1.2)
        return int(round(41.0 + 3.0 * t + wave))

    def top_edge(x):
        return 3 + (1 if (14 <= x <= 20 or 31 <= x <= 36) else 0)

    # Bottom foot contour of quilt top plane: two swallowtail points separated by deep V-notch
    def foot_top_y(x):
        if x <= 6:
            return 25 if x <= 4 else 26
        elif x >= 41:
            return 25 if x >= 43 else 26
        elif x <= 23:
            # Left slope of deep V-notch up to apex y=14 at x=23..24
            frac = (x - 6.0) / 17.5
            return int(round(26.0 - 12.0 * frac))
        else:
            # Right slope of deep V-notch
            frac = (41.0 - x) / 17.5
            return int(round(26.0 - 12.0 * frac))

    # Draw 1-2px contact shadow along right edge and under swallowtail points & notch
    for y in range(4, 27):
        rx = right_edge(y)
        if y <= foot_top_y(rx) + 3:
            put(img, rx + 1, y + 1, pavement[0])

    for x in range(3, 45):
        fy = foot_top_y(x)
        # Heavy quilt has 3px thick front face (fy+1 .. fy+3), contact shadow at fy+4
        put(img, x, fy + 4, asphalt[0] if (x < 10 or x > 37 or 21 <= x <= 26) else pavement[0])
        if x < 9 or x > 38:
            put(img, x, fy + 5, pavement[0])

    # Signal flag pattern evaluator in perspective UV space: returns True for cream, False for navy
    def is_cream_signal_flag(col, row, lu, lv):
        if row == 0 and col == 0:
            # "Papa" (Blue Peter): navy outer border, bold cream inner rectangle
            return 0.24 <= lu <= 0.76 and 0.25 <= lv <= 0.75
        elif row == 0 and col == 1:
            # "Victor": cream field with bold navy diagonal saltire X
            d1 = abs(lu - lv)
            d2 = abs(lu - (1.0 - lv))
            return not (d1 < 0.19 or d2 < 0.19)
        elif row == 0 and col == 2:
            # "Uniform": 4-quadrant quartered navy & cream flag
            return (lu >= 0.5) ^ (lv >= 0.5)
        elif row == 1 and col == 0:
            # "Charlie": 5 horizontal navy & cream signal bars
            band = int(lv * 5.0)
            return band in (1, 3)
        elif row == 1 and col == 1:
            # "November": 4x3 checkered navy & cream signal flag
            cx = min(3, int(lu * 4.0))
            cy = min(2, int(lv * 3.0))
            return (cx + cy) % 2 == 1
        elif row == 1 and col == 2:
            # "Oscar": diagonal split flag (cream upper-right, navy lower-left)
            return lu > lv
        elif row == 2 and col == 0:
            # Left swallowtail leg ("Alfa"-style vertical split + inner cream border stripe)
            return lu < 0.48
        elif row == 2 and col == 2:
            # Right swallowtail leg ("Mike"-style navy field with bold cream saltire X)
            d1 = abs(lu - lv)
            d2 = abs(lu - (1.0 - lv))
            return d1 < 0.20 or d2 < 0.20
        else:
            # Center notch saddle below checkerboard
            return 0.25 <= lu <= 0.75 and lv < 0.45

    # Draw top plane of the heavy signal-flag quilt
    top_pixels = set()
    for y in range(3, 27):
        lx = left_edge(y)
        rx = right_edge(y)
        for x in range(lx, rx + 1):
            ty = top_edge(x)
            by = foot_top_y(x)
            if ty <= y <= by:
                top_pixels.add((x, y))

    u_splits = [0.0, 0.33, 0.67, 1.0]
    v_splits = [0.0, 0.33, 0.66, 1.0]

    for (x, y) in top_pixels:
        lx = left_edge(y)
        rx = right_edge(y)
        ty = top_edge(x)
        by = foot_top_y(x)

        # Outer outline along top, left, right edges
        if x == lx or x == rx or y == ty:
            put(img, x, y, navy[0])
            continue

        # 1px corded navy quilt binding frame around perimeter & along V-notch rim
        if x == lx + 1 or x == rx - 1 or y == ty + 1 or y >= by - 1:
            # Running cream quilting stitch every 4th pixel on the inner binding
            if (x + y) % 5 == 0 and y != ty + 1 and x != rx - 1:
                put(img, x, y, cream[4] if x < 30 else cream[3])
            else:
                light_b = 3 if (x < 28 and y < by) else 2
                put(img, x, y, navy[light_b])
            continue

        # Perspective UV coordinates inside the binding frame
        v = (y - 4.5) / 21.5
        v = max(0.0, min(0.999, v))
        in_lx = lx + 2.0
        in_rx = rx - 2.0
        u = (x - in_lx) / max(1.0, (in_rx - in_lx))
        u = max(0.0, min(0.999, u))

        col = 0 if u < 0.33 else (1 if u < 0.67 else 2)
        row = 0 if v < 0.33 else (1 if v < 0.66 else 2)

        u0, u1 = u_splits[col], u_splits[col + 1]
        v0, v1 = v_splits[row], v_splits[row + 1]
        lu = (u - u0) / (u1 - u0)
        lv = (v - v0) / (v1 - v0)

        # Detect stitched quilt seams between signal flags
        on_v_seam = (col > 0 and abs(u - u0) < 0.016)
        on_h_seam = (row > 0 and abs(v - v0) < 0.022)

        is_cream = is_cream_signal_flag(col, row, lu, lv)

        # Compute 3D quilted puff + fabric ripple + top-left directional light
        # Puff dome inside each stitched flag block
        center_dist = math.hypot(lu - 0.5, lv - 0.5)
        puff = 0.45 - 0.9 * center_dist
        # Top-left bevel highlight inside each patch
        if lu < 0.16 or lv < 0.18:
            puff += 0.35
        elif lu > 0.84 or lv > 0.82:
            puff -= 0.40

        # Diagonal soft floor fold ripples
        ripple = 0.42 * math.sin(x * 0.27 + y * 0.34)
        # Top-left global lighting
        dir_light = (24.0 - x) * 0.018 + (14.0 - y) * 0.024

        lum = puff + ripple + dir_light

        if on_v_seam or on_h_seam:
            # Recessed quilted seam trench with tiny stitch dashes
            if (x + y) % 3 == 0:
                put(img, x, y, cream[3] if not is_cream else navy[2])
            else:
                put(img, x, y, cream[1] if is_cream else navy[1])
        else:
            if is_cream:
                idx = clamp_idx(4.3 + lum * 1.45, len(cream), lo=2)
                put(img, x, y, cream[idx])
            else:
                idx = clamp_idx(3.1 + lum * 1.35, len(navy), lo=1)
                put(img, x, y, navy[idx])

    # Draw 3px thick heavy-quilt 3D front face across both swallowtail points and deep V-notch
    for x in range(3, 45):
        fy = foot_top_y(x)
        if (x, fy) not in top_pixels and (x, fy - 1) not in top_pixels:
            continue
        # Left side of V-notch faces down-right (away from top-left light -> shaded),
        # Right side of V-notch (x >= 24) faces down-left (partially catches top-left light!)
        lit_edge = (x <= 7) or (24 <= x <= 39)
        is_tuck = (x % 4 == 0)

        # Row fy+1: upper navy piped quilt trim
        put(img, x, fy + 1, navy[1] if is_tuck else (navy[3] if lit_edge else navy[2]))
        # Row fy+2: thick cream quilted batting edge with vertical quilting tucks
        if x == 3 or x == 44:
            put(img, x, fy + 2, navy[0])
        else:
            put(img, x, fy + 2, cream[1] if is_tuck else (cream[4] if lit_edge else cream[2]))
        # Row fy+3: bottom dark outline of heavy quilt
        put(img, x, fy + 3, navy[0])

    # Clean vertical thickness closure on outer tips
    for tip_x in (3, 44):
        fy = foot_top_y(tip_x)
        vline(img, tip_x, fy, fy + 3, navy[0])

    return img


# ---------------------------------------------------------------------------
# 3. fa-lobster-pot-parcel-box (32x32)
# ---------------------------------------------------------------------------
def draw_lobster_pot_parcel_box():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    straw = PAL["straw"]
    darkwood = PAL["darkwood"]
    red = PAL["red"]
    cream = PAL["cream"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1) Soft opaque contact shadow under runners, parcel, and open flap
    hline(img, 2, 25, 29, pavement[0])
    hline(img, 3, 8, 30, pavement[0])
    hline(img, 18, 24, 30, pavement[0])
    hline(img, 3, 24, 28, asphalt[0])
    hline(img, 7, 15, 27, asphalt[0])
    hline(img, 21, 28, 25, pavement[0])

    # 2) Back tips of flat wooden runners peeking behind pot corners (3/4 depth)
    for rx0, shade in ((1, 4), (24, 3)):
        for x in range(rx0, rx0 + 2):
            put(img, x, 17, wood[0])
            put(img, x, 18, wood[shade])
            put(img, x, 19, wood[0])

    # 3) Flat wooden skid runners under left & right sides + base cross-sill
    def draw_runner(x0, x1, top_idx, front_idx):
        for x in range(x0, x1 + 1):
            for y in range(24, 30):
                if x == x0 or x == x1 or y == 24 or y == 29:
                    put(img, x, y, wood[0])
                elif y in (25, 26):
                    c = wood[min(6, top_idx + (1 if x == x0 + 1 and y == 25 else 0))]
                    put(img, x, y, c)
                elif y == 27:
                    put(img, x, y, wood[front_idx])
                else:
                    put(img, x, y, wood[max(1, front_idx - 1)])

    draw_runner(2, 7, 5, 3)
    draw_runner(19, 24, 4, 2)
    # Flat bottom sill plank between the two runners
    hline(img, 7, 19, 24, wood[3])
    hline(img, 7, 19, 25, wood[2])
    hline(img, 7, 19, 26, wood[0])

    # 4) Half-round wicker lobster pot body (x=2..24, cx=13, 3/4 vaulted cylinder)
    cx = 13.0
    rx = 11.0

    def arch_height(x):
        dx = (x - cx) / rx
        if abs(dx) > 1.0:
            return -1.0
        return math.sqrt(max(0.0, 1.0 - dx * dx))

    def y_back_arch(x):
        ah = arch_height(x)
        return 17 - int(round(15.0 * ah))

    def y_front_arch(x):
        ah = arch_height(x)
        return 24 - int(round(15.0 * ah))

    pot_mask = set()
    for x in range(2, 25):
        yb = y_back_arch(x)
        for y in range(yb, 25):
            pot_mask.add((x, y))

    for (x, y) in pot_mask:
        yb = y_back_arch(x)
        yf = y_front_arch(x)
        dx = (x - cx) / rx

        is_outer = (
            (x - 1, y) not in pot_mask
            or (x + 1, y) not in pot_mask
            or (x, y - 1) not in pot_mask
            or (x, y + 1) not in pot_mask
        )
        if is_outer:
            put(img, x, y, cedar[0] if y < 24 else wood[0])
            continue

        # Top vaulted wicker plane (yb < y < yf)
        if y < yf:
            # Curved structural bent-wood ribs at back, middle, and front arch
            ymid = (yb + yf) // 2
            is_rib = (y == yb + 1) or (y == ymid)
            # Top-left lighting across curved half-round vault
            if dx < -0.30:
                base = 5
            elif dx < 0.15:
                base = 4
            elif dx < 0.55:
                base = 3
            else:
                base = 2

            if is_rib:
                put(img, x, y, wood[min(6, base + 1)])
            else:
                # Woven wicker lath pattern running front-to-back
                weave = (x + (y // 2)) % 2
                if weave == 0:
                    c = straw[5] if base >= 5 else cedar[min(6, base + 1)]
                else:
                    c = cedar[max(1, base - 1)]
                put(img, x, y, c)

        # Thick 2px bent-wood front gable arch rim (y == yf or y == yf + 1)
        elif y in (yf, yf + 1):
            if y == yf:
                c = straw[5] if dx < -0.15 else (cedar[5] if dx < 0.35 else cedar[3])
            else:
                c = cedar[3] if dx < 0.1 else wood[2]
            put(img, x, y, c)

        # Front D-shaped woven wicker end-wall (y > yf + 1)
        else:
            weave = (x + y) % 2
            if dx < -0.1:
                c = cedar[3] if weave == 0 else cedar[2]
            elif dx < 0.45:
                c = cedar[2] if weave == 0 else cedar[1]
            else:
                c = cedar[1] if weave == 0 else wood[1]
            put(img, x, y, c)

    # 5) Round front hatch opening in the front D-wall (center 13, 18, radius 4.7)
    hx_c, hy_c = 13.0, 18.0
    for y in range(12, 24):
        for x in range(7, 20):
            d = math.hypot(x - hx_c, y - hy_c)
            if d <= 3.9:
                # Deep dark interior of wicker lobster pot
                if y <= 15:
                    put(img, x, y, darkwood[0])
                elif y <= 18:
                    put(img, x, y, darkwood[1] if (x + y) % 2 == 0 else darkwood[0])
                else:
                    put(img, x, y, darkwood[2] if (x + y) % 2 == 0 else darkwood[1])
            elif d <= 5.0:
                # Braided round wicker doorway rim (bottom-right inner edge catches top-left light)
                if (x - hx_c) + (y - hy_c) > 0.5:
                    put(img, x, y, cedar[4] if d < 4.5 else cedar[2])
                else:
                    put(img, x, y, cedar[0] if d < 4.5 else cedar[3])

    # 6) Open round front wicker flap swung outward to the right (x=20..29, y=13..23)
    # Cast shadow on right pillar of pot behind open flap
    vline(img, 19, 15, 22, wood[0])

    fx_c, fy_c = 24.5, 18.0
    frx, fry = 4.6, 5.2
    for y in range(12, 24):
        for x in range(20, 30):
            nd = math.hypot((x - fx_c) / frx, (y - fy_c) / fry)
            if nd <= 1.04:
                if nd >= 0.84:
                    put(img, x, y, cedar[0])
                elif nd >= 0.66:
                    # Braided outer hoop of the round wicker flap
                    top_left_arc = (x - fx_c) + (y - fy_c) < 0.5
                    put(img, x, y, cedar[5] if top_left_arc else cedar[2])
                else:
                    # Open cross-woven wicker hatch grid
                    if x % 2 == 0 and y % 2 == 0:
                        put(img, x, y, darkwood[1])
                    elif (x + y) % 2 == 0:
                        put(img, x, y, straw[4] if y < 18 else cedar[4])
                    else:
                        put(img, x, y, cedar[3] if y < 19 else cedar[2])

    # Two cream rope hinge loops connecting round flap to right rim of round opening
    for hy in (16, 20):
        put(img, 19, hy, cream[4])
        put(img, 20, hy, cream[5])
        put(img, 20, hy + 1, cream[1])
    # Small rope latch loop on outer edge of open flap
    put(img, 29, 18, cream[4])
    put(img, 30, 18, cream[0])

    # 7) Single red parcel wedged halfway out of the round opening (x=6..16, y=16..26)
    # Top plane of 3D red parcel angling forward-left out of the dark pot interior
    top_rows = {
        16: (9, 15),
        17: (8, 15),
        18: (8, 14),
        19: (7, 14),
        20: (7, 13),
    }
    for y, (x0, x1) in top_rows.items():
        put(img, x0 - 1, y, red[0])
        for x in range(x0, x1 + 1):
            if y == 16:
                # Recessed inside doorway shadow
                c = red[2] if x >= 14 else red[3]
            elif y == 20:
                # Front upper bevel highlight
                c = red[5]
            else:
                c = red[5] if (x <= 11 and y >= 18) else red[4]
            put(img, x, y, c)

    # Front face of red parcel (x=7..13, y=21..25) + red[0] outline
    for y in range(21, 26):
        put(img, 6, y, red[0])
        for x in range(7, 14):
            if y <= 22:
                c = red[3] if x <= 11 else red[2]
            elif y <= 24:
                c = red[2]
            else:
                c = red[1] if x >= 11 else red[2]
            put(img, x, y, c)
    hline(img, 6, 13, 26, red[0])

    # Right side face of red parcel receding back into the round doorway (x=14..16)
    side_cols = {
        14: (19, 25),
        15: (18, 23),
        16: (17, 21),
    }
    for x, (y0, y1) in side_cols.items():
        for y in range(y0, y1):
            put(img, x, y, red[1] if x < 16 else red[0])
        put(img, x, y1, red[0])

    # Crisp cream parcel twine cross + bow knot on top, wrapping down front & side faces
    # Lengthwise twine
    put(img, 12, 16, cream[3])
    put(img, 11, 17, cream[5])
    put(img, 11, 18, cream[6])
    put(img, 10, 19, cream[5])
    put(img, 10, 20, cream[6])
    for y in range(21, 26):
        put(img, 10, y, cream[4] if y < 24 else cream[3])

    # Crosswise twine
    for x in range(8, 15):
        put(img, x, 18, cream[6] if x == 11 else cream[5])
    for y in range(19, 24):
        put(img, 14, y, cream[2])

    # Tiny bow loops on top knot
    put(img, 10, 17, cream[5])
    put(img, 12, 19, cream[4])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-rum-barrel-slit-gong", (48, 32), draw_rum_barrel_slit_gong()),
        ("fa-pirate-flag-quilt", (48, 32), draw_pirate_flag_quilt()),
        ("fa-lobster-pot-parcel-box", (32, 32), draw_lobster_pot_parcel_box()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()