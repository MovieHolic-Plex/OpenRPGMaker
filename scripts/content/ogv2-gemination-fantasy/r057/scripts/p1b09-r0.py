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

PAL = {}
VALID_RGB = set()
for ramp_name, hex_list in PALETTE_HEX.items():
    rgba_list = []
    for h in hex_list:
        rgb = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
        VALID_RGB.add(rgb)
        rgba_list.append((rgb[0], rgb[1], rgb[2], 255))
    PAL[ramp_name] = rgba_list


def col(ramp, idx):
    return PAL[ramp][idx]


def put(img, x, y, c):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), c)


def hline(img, x0, x1, y, c):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put(img, x, y, c)


def vline(img, x, y0, y1, c):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put(img, x, y, c)


def fill_ellipse(img, cx, cy, rx, ry, c):
    w, h = img.size
    for y in range(max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                img.putpixel((x, y), c)


def draw_broad_leaflet(img, cx, cy, lit_level):
    """Draws a crisp 3x3 / 4x3 rounded broad watercress leaflet with dark under-rim."""
    if lit_level == 3:
        hi, mid, sh, out = col("foliage", 6), col("foliage", 5), col("foliage", 3), col("foliage", 0)
    elif lit_level == 2:
        hi, mid, sh, out = col("foliage", 5), col("foliage", 4), col("foliage", 2), col("foliage", 0)
    elif lit_level == 1:
        hi, mid, sh, out = col("green", 4), col("foliage", 3), col("foliage", 1), col("foliage", 0)
    else:
        hi, mid, sh, out = col("foliage", 3), col("foliage", 2), col("foliage", 1), col("foliage", 0)

    # Outer dark outline / under-shadow
    for dx in (-1, 0, 1):
        put(img, cx + dx, cy - 2, out)
        put(img, cx + dx, cy + 2, out)
    for dy in (-1, 0, 1):
        put(img, cx - 2, cy + dy, out)
        put(img, cx + 2, cy + dy, out)

    # Broad rounded interior
    put(img, cx - 1, cy - 1, hi)
    put(img, cx, cy - 1, hi)
    put(img, cx + 1, cy - 1, mid)
    put(img, cx - 1, cy, hi)
    put(img, cx, cy, mid)
    put(img, cx + 1, cy, sh)
    put(img, cx - 1, cy + 1, mid)
    put(img, cx, cy + 1, sh)
    put(img, cx + 1, cy + 1, sh)


def make_watercress_yoke():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadows under both baskets
    for cx in (12.0, 35.0):
        fill_ellipse(img, cx, 28.6, 10.2, 2.5, col("pavement", 0))
        fill_ellipse(img, cx, 28.4, 8.8, 1.9, col("asphalt", 0))
    hline(img, 21, 26, 29, col("pavement", 0))

    # 2. Back basket rims & dark basket interior
    for cx in (12, 35):
        fill_ellipse(img, cx, 19.5, 10.2, 4.0, col("wood", 0))
        fill_ellipse(img, cx, 19.8, 9.2, 3.2, col("wood", 2))
        fill_ellipse(img, cx, 20.3, 8.6, 2.7, col("foliage", 0))

    # 3. Back mass of upward-fanning watercress bunches
    for idx, cx in enumerate((12, 35)):
        fill_ellipse(img, cx, 15.5, 9.4, 6.2, col("foliage", 0))
        fill_ellipse(img, cx, 15.5, 8.4, 5.3, col("foliage", 1))
        fill_ellipse(img, cx - 1, 14.8, 6.8, 4.6, col("foliage", 2))

        back_leaves = [
            (-7, 13, 2), (-4, 10, 3), (0, 9, 2), (4, 10, 1), (7, 13, 0),
            (-8, 16, 2), (8, 16, 0), (-2, 11, 2), (2, 11, 1),
        ]
        if idx == 1:
            back_leaves = [
                (-7, 12, 2), (-3, 9, 3), (1, 9, 2), (5, 11, 1), (7, 14, 0),
                (-8, 15, 2), (8, 16, 0), (-1, 11, 2), (3, 12, 1),
            ]
        for dx, y_pos, lit in back_leaves:
            draw_broad_leaflet(img, cx + dx, y_pos, lit)

    # 4. Rope slings from carrying pole to basket side handles
    rope_pairs = [
        (4, 7, 2, 19, True),
        (19, 6, 21, 19, False),
        (28, 6, 26, 19, True),
        (43, 7, 45, 19, False),
    ]
    for x0, y0, x1, y1, lean_left in rope_pairs:
        steps = y1 - y0
        for s in range(steps + 1):
            t = s / float(steps)
            rx = int(round(x0 + (x1 - x0) * t))
            ry = y0 + s
            c_lit = col("straw", 4) if (ry % 2 == 0) else col("straw", 3)
            put(img, rx, ry, c_lit)
            if lean_left:
                put(img, rx - 1, ry, col("straw", 0))
                put(img, rx + 1, ry, col("straw", 1))
            else:
                put(img, rx - 1, ry, col("straw", 1))
                put(img, rx + 1, ry, col("straw", 0))

    # 5. Curved wooden carrying pole arching above both baskets
    for x in range(1, 47):
        u = (x - 23.5) / 22.5
        yc = int(round(2.8 + 7.2 * (u ** 2) - 5.2 * (u ** 4)))
        if x in (1, 46):
            # Upturned tapered pole tips
            put(img, x, yc - 1, col("wood", 0))
            put(img, x, yc, col("floorwood", 4) if x == 1 else col("floorwood", 2))
            put(img, x, yc + 1, col("wood", 0))
        else:
            top_hi = col("floorwood", 5) if x < 30 else col("floorwood", 4)
            mid_sh = col("floorwood", 3) if x < 34 else col("floorwood", 2)
            # Bamboo/wood joint nodes & rope lashings
            if x in (4, 5, 19, 20, 27, 28, 42, 43):
                put(img, x, yc - 1, col("straw", 0))
                put(img, x, yc, col("straw", 5) if x % 2 == 0 else col("straw", 4))
                put(img, x, yc + 1, col("straw", 3))
                put(img, x, yc + 2, col("straw", 0))
            elif x in (13, 24, 34):
                put(img, x, yc - 1, col("wood", 0))
                put(img, x, yc, col("floorwood", 4))
                put(img, x, yc + 1, col("floorwood", 1))
                put(img, x, yc + 2, col("wood", 0))
            else:
                put(img, x, yc - 1, col("wood", 0))
                put(img, x, yc, top_hi)
                put(img, x, yc + 1, mid_sh)
                put(img, x, yc + 2, col("wood", 0))
    put(img, 0, 4, col("wood", 0))
    put(img, 47, 4, col("wood", 0))

    # 6. Lush foreground broad watercress bunches fanning upward
    for idx, cx in enumerate((12, 35)):
        # Inner pale branching stems rising into the canopy
        stem_offsets = [-5, -2, 1, 4] if idx == 0 else [-4, -1, 2, 5]
        for sx in stem_offsets:
            vline(img, cx + sx, 16, 21, col("moss", 4))
            put(img, cx + sx + 1, 18, col("moss", 2))

        front_leaves = [
            (-5, 13, 3), (-1, 12, 3), (3, 13, 2), (6, 15, 1),
            (-6, 17, 3), (-3, 16, 2), (1, 16, 2), (4, 17, 1),
            (-4, 19, 2), (0, 19, 1), (3, 19, 1), (-2, 9, 3), (2, 10, 2),
        ]
        if idx == 1:
            front_leaves = [
                (-6, 14, 3), (-2, 12, 3), (2, 12, 2), (6, 15, 1),
                (-5, 17, 2), (-1, 16, 2), (3, 16, 1), (5, 18, 0),
                (-3, 19, 2), (1, 19, 1), (4, 19, 0), (-1, 9, 3), (3, 10, 1),
            ]
        for dx, y_pos, lit in front_leaves:
            draw_broad_leaflet(img, cx + dx, y_pos, lit)

    # 7. Low oval wicker baskets (front woven wall + braided rim + side rope ears)
    for cx in (12, 35):
        for dx in range(-10, 11):
            x = cx + dx
            norm = abs(dx) / 10.5
            y_rim = int(round(19.3 + 3.2 * math.sqrt(max(0.0, 1.0 - norm ** 2))))
            y_bot = int(round(22.8 + 5.7 * math.sqrt(max(0.0, 1.0 - (dx / 10.2) ** 2))))
            light_t = (dx + 10) / 20.0

            # Woven basket bowl body
            for y in range(y_rim + 1, y_bot + 1):
                if abs(dx) == 10 or y == y_bot:
                    c_out = col("cedar", 0) if (dx <= -7 and y < y_bot) else col("wood", 0)
                    put(img, x, y, c_out)
                else:
                    weave_alt = ((x + (y % 2) * 2) % 4) < 2
                    if y == y_rim + 1:
                        # Under-rim shadow crease
                        c_w = col("cedar", 2) if light_t < 0.45 else col("wood", 1)
                    elif y == y_bot - 1:
                        c_w = col("wood", 3) if light_t < 0.4 else col("wood", 1)
                    else:
                        if light_t < 0.32:
                            c_w = col("cedar", 5) if weave_alt else col("cedar", 3)
                        elif light_t < 0.68:
                            c_w = col("cedar", 4) if weave_alt else col("wood", 4)
                        else:
                            c_w = col("wood", 3) if weave_alt else col("wood", 2)
                    put(img, x, y, c_w)

            # Thick braided front oval rim
            if abs(dx) == 10:
                put(img, x, y_rim - 1, col("wood", 0))
                put(img, x, y_rim, col("cedar", 3) if dx < 0 else col("wood", 2))
            else:
                put(img, x, y_rim - 1, col("wood", 0))
                twist = (dx % 3 == 0)
                if light_t < 0.35:
                    rc = col("cedar", 4) if twist else col("cedar", 6)
                elif light_t < 0.7:
                    rc = col("cedar", 3) if twist else col("cedar", 5)
                else:
                    rc = col("wood", 2) if twist else col("cedar", 3)
                put(img, x, y_rim, rc)

        # Rattan rope-loop ears on basket sides
        for ex, is_left in ((cx - 10, True), (cx + 9, False)):
            put(img, ex, 18, col("straw", 0))
            put(img, ex, 19, col("straw", 4) if is_left else col("straw", 2))
            put(img, ex + (0 if is_left else 1), 19, col("straw", 0))

    # 8. Pale watercress stems spilling gracefully over front basket rims
    left_stems = [
        [(6, 20), (6, 21), (5, 22), (5, 23), (5, 24), (4, 25)],
        [(9, 21), (9, 22), (8, 23), (8, 24), (8, 25), (7, 26)],
        [(11, 21), (11, 22), (11, 23), (12, 24), (12, 25), (12, 26), (13, 27)],
        [(14, 21), (14, 22), (15, 23), (15, 24), (16, 25)],
        [(17, 20), (17, 21), (18, 22), (18, 23), (18, 24)],
    ]
    right_stems = [
        [(29, 20), (29, 21), (28, 22), (28, 23), (28, 24), (27, 25)],
        [(32, 21), (32, 22), (31, 23), (31, 24), (31, 25), (31, 26)],
        [(34, 21), (35, 22), (35, 23), (35, 24), (36, 25), (36, 26), (36, 27)],
        [(37, 21), (38, 22), (38, 23), (39, 24), (39, 25)],
        [(40, 20), (41, 21), (41, 22), (41, 23), (42, 24)],
    ]
    for group in (left_stems, right_stems):
        for pts in group:
            for i, (sx, sy) in enumerate(pts):
                # Cast contact shadow onto wicker basket
                if sy >= 22:
                    put(img, sx + 1, sy, col("wood", 1))
                if i <= 1:
                    sc = col("straw", 5)
                elif i < len(pts) - 1:
                    sc = col("moss", 5) if (i % 2 == 0) else col("straw", 4)
                else:
                    sc = col("moss", 4)
                put(img, sx, sy, sc)
            # Dark crisp stem tip outline touch
            tx, ty = pts[-1]
            put(img, tx, ty + 1, col("wood", 0))

    # Small overhanging leaflets right at the rim base of spilling stems
    for lx, ly, lit in ((7, 20, 3), (15, 20, 2), (30, 20, 3), (38, 20, 1)):
        put(img, lx - 1, ly, col("foliage", 5) if lit >= 2 else col("foliage", 4))
        put(img, lx, ly, col("foliage", 6) if lit == 3 else col("foliage", 4))
        put(img, lx, ly + 1, col("foliage", 2))

    return img


def draw_pear_bottle(img, cx, stopper_top_y, neck_rows):
    """Draws a pear-shaped green glass juice bottle with a broad amber stopper."""
    # 1. Broad amber stopper (7px wide, 3/4 oval top plane + front cylinder)
    sy = stopper_top_y
    hline(img, cx - 2, cx + 2, sy, col("orange", 0))
    # 3/4 top face of broad amber stopper
    put(img, cx - 3, sy + 1, col("orange", 0))
    put(img, cx - 2, sy + 1, col("yellow", 5))
    put(img, cx - 1, sy + 1, col("yellow", 4))
    put(img, cx, sy + 1, col("yellow", 4))
    put(img, cx + 1, sy + 1, col("orange", 4))
    put(img, cx + 2, sy + 1, col("orange", 3))
    put(img, cx + 3, sy + 1, col("orange", 0))
    # Front cylinder of broad amber stopper
    put(img, cx - 3, sy + 2, col("orange", 0))
    put(img, cx - 2, sy + 2, col("orange", 4))
    put(img, cx - 1, sy + 2, col("orange", 3))
    put(img, cx, sy + 2, col("orange", 3))
    put(img, cx + 1, sy + 2, col("orange", 2))
    put(img, cx + 2, sy + 2, col("orange", 1))
    put(img, cx + 3, sy + 2, col("orange", 0))
    # Tapered lower plug inside glass lip
    put(img, cx - 2, sy + 3, col("orange", 0))
    put(img, cx - 1, sy + 3, col("orange", 3))
    put(img, cx, sy + 3, col("orange", 2))
    put(img, cx + 1, sy + 3, col("orange", 1))
    put(img, cx + 2, sy + 3, col("orange", 0))

    # 2. Flared glass mouth lip around stopper base
    ly = sy + 3
    put(img, cx - 3, ly, col("green", 0))
    put(img, cx + 3, ly, col("green", 0))
    put(img, cx - 3, ly + 1, col("green", 0))
    put(img, cx - 2, ly + 1, col("coolwhite", 5))
    put(img, cx - 1, ly + 1, col("green", 4))
    put(img, cx, ly + 1, col("green", 3))
    put(img, cx + 1, ly + 1, col("green", 2))
    put(img, cx + 2, ly + 1, col("green", 1))
    put(img, cx + 3, ly + 1, col("green", 0))

    # 3. Narrow tapered neck + plump pear-shaped belly down to y=22
    y_cur = ly + 2
    profile = []
    for _ in range(neck_rows):
        profile.append(2)  # half-width 2 -> 5px wide neck
    profile.extend([3, 4, 4, 5, 5, 5, 5, 5, 4, 4])

    meniscus_idx = neck_rows + 2
    for i, hw in enumerate(profile):
        y = y_cur + i
        if y > 22:
            break
        for dx in range(-hw, hw + 1):
            x = cx + dx
            if dx == -hw:
                put(img, x, y, col("green", 0))
            elif dx == hw:
                put(img, x, y, col("foliage", 0))
            else:
                if i < meniscus_idx:
                    # Upper empty green glass neck/shoulder
                    if dx == -hw + 1:
                        c = col("green", 5) if i % 2 == 0 else col("midori", 6)
                    elif dx <= 0:
                        c = col("midori", 4)
                    else:
                        c = col("green", 1)
                elif i == meniscus_idx:
                    # 3/4 elliptical juice meniscus surface inside glass
                    if dx == -hw + 1:
                        c = col("coolwhite", 5)
                    elif abs(dx) <= hw - 2:
                        c = col("green", 4)
                    else:
                        c = col("green", 2)
                else:
                    # Plump pear belly filled with glowing green juice
                    if dx == -hw + 1 and i <= meniscus_idx + 4:
                        c = col("coolwhite", 5) if i in (meniscus_idx + 1, meniscus_idx + 2) else col("green", 5)
                    elif dx == -hw + 2 and i == meniscus_idx + 1:
                        c = col("green", 5)
                    elif dx >= 1 and dx <= hw - 2 and i >= meniscus_idx + 2 and i <= meniscus_idx + 5:
                        # Subsurface translucent liquid bounce glow on lower right
                        c = col("foliage", 5) if (dx == 2 and i == meniscus_idx + 4) else col("green", 4)
                    elif dx <= 0:
                        c = col("green", 3)
                    elif dx == hw - 1:
                        c = col("green", 1)
                    else:
                        c = col("green", 2)
                put(img, x, y, c)


def make_pear_bottle_pair():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow under wooden carrier
    draw.rectangle([3, 28, 28, 29], fill=col("asphalt", 0))
    hline(img, 4, 27, 30, col("pavement", 0))
    put(img, 2, 29, col("pavement", 0))
    put(img, 29, 29, col("pavement", 0))

    # 2. Wooden carrier back wall, side walls (3/4 top plane), and dark interior
    hline(img, 3, 28, 15, col("wood", 0))
    hline(img, 4, 15, 16, col("cedar", 4))
    hline(img, 16, 27, 16, col("wood", 5))
    draw.rectangle([3, 17, 28, 22], fill=col("darkwood", 0))
    hline(img, 4, 27, 17, col("wood", 1))

    # Receding 3/4 side rims of carrier
    for step, y in enumerate(range(16, 21)):
        # Left side wall bevel
        put(img, 2, y + 1, col("wood", 0))
        put(img, 3, y, col("cedar", 5) if step < 3 else col("cedar", 4))
        # Right side wall bevel
        put(img, 29, y + 1, col("wood", 0))
        put(img, 28, y, col("wood", 4) if step < 3 else col("wood", 3))

    # Back leg of curved center handle rising from back wall / divider
    vline(img, 16, 5, 16, col("floorwood", 2))
    vline(img, 17, 5, 16, col("wood", 0))

    # 3. Two pear-shaped green glass bottles with broad amber stoppers at different heights
    # Left bottle: taller (stopper top at y=4, 2 neck rows)
    draw_pear_bottle(img, cx=9, stopper_top_y=4, neck_rows=2)
    # Right bottle: shorter stopper height (stopper top at y=7, 1 neck row)
    draw_pear_bottle(img, cx=22, stopper_top_y=7, neck_rows=1)

    # 4. Curved handle arch & front center post rising between the two bottles
    # Top arch spanning x=13..18, y=2..5 in 3/4 perspective
    hline(img, 14, 17, 2, col("wood", 0))
    put(img, 13, 3, col("wood", 0))
    put(img, 14, 3, col("floorwood", 5))
    put(img, 15, 3, col("floorwood", 5))
    put(img, 16, 3, col("floorwood", 4))
    put(img, 17, 3, col("floorwood", 3))
    put(img, 18, 3, col("wood", 0))

    put(img, 13, 4, col("wood", 0))
    put(img, 14, 4, col("floorwood", 4))
    put(img, 15, 4, col("floorwood", 3))
    put(img, 16, 4, col("wood", 0))
    put(img, 17, 4, col("floorwood", 2))
    put(img, 18, 4, col("wood", 0))

    # Front leg descending between the bottles down to front carrier wall (leaving x=16 open arch gap)
    for y in range(5, 15):
        put(img, 13, y, col("wood", 0))
        put(img, 14, y, col("floorwood", 5) if y < 9 else col("floorwood", 4))
        put(img, 15, y, col("wood", 0))
    # Lower center divider post joining front wall
    for y in range(15, 21):
        put(img, 14, y, col("wood", 0))
        put(img, 15, y, col("floorwood", 4))
        put(img, 16, y, col("wood", 1))

    # 5. Low wooden carrier front wall (y=20..28, overlapping bottom of bottle bellies)
    hline(img, 3, 13, 20, col("wood", 0))
    hline(img, 17, 28, 20, col("wood", 0))
    put(img, 14, 20, col("wood", 0))
    put(img, 15, 20, col("floorwood", 4))
    put(img, 16, 20, col("wood", 0))

    # Top lit thickness bevel of front carrier board (y=21)
    put(img, 2, 21, col("wood", 0))
    hline(img, 3, 14, 21, col("cedar", 5))
    put(img, 15, 21, col("floorwood", 5))
    hline(img, 16, 23, 21, col("cedar", 4))
    hline(img, 24, 28, 21, col("cedar", 3))
    put(img, 29, 21, col("wood", 0))

    # Front wooden slats & joinery (y=22..26)
    for y in range(22, 27):
        put(img, 2, y, col("wood", 0))
        put(img, 29, y, col("wood", 0))
        for x in range(3, 29):
            if y == 24:
                # Plank horizontal groove
                c = col("wood", 2) if x < 16 else col("wood", 1)
            elif x in (3, 4):
                c = col("cedar", 4) if y != 26 else col("cedar", 3)
            elif x in (27, 28):
                c = col("wood", 2) if y != 22 else col("wood", 3)
            elif x == 15:
                # Center divider tenon joint
                c = col("floorwood", 3) if y < 26 else col("wood", 3)
            elif x in (14, 16):
                c = col("wood", 3) if x == 14 else col("wood", 2)
            else:
                # Smooth horizontal plank shading left-to-right
                if x < 10:
                    c = col("cedar", 4) if y in (22, 25) else col("cedar", 3)
                elif x < 19:
                    c = col("wood", 6) if y in (22, 25) else col("wood", 5)
                elif x < 25:
                    c = col("wood", 5) if y in (22, 25) else col("wood", 4)
                else:
                    c = col("wood", 3) if y in (22, 25) else col("wood", 2)
            put(img, x, y, c)

    # Steel corner brads/nails on carrier front
    put(img, 4, 23, col("steel", 5))
    put(img, 4, 26, col("steel", 4))
    put(img, 27, 23, col("steel", 3))
    put(img, 27, 26, col("steel", 2))

    # Bottom bevel & sturdy corner wooden feet
    hline(img, 2, 29, 27, col("wood", 0))
    hline(img, 3, 7, 27, col("wood", 3))
    hline(img, 24, 28, 27, col("wood", 1))
    hline(img, 3, 7, 28, col("wood", 0))
    hline(img, 24, 28, 28, col("wood", 0))
    put(img, 2, 28, col("wood", 0))
    put(img, 29, 28, col("wood", 0))

    return img


def draw_nested_cap_tier(img, cx, cy_top, rx, ry_oval, band_h, show_cream_lip=True):
    """Draws one red felt cap band in 3/4 view with soft felt shading and optional cream lip."""
    for dx in range(-rx, rx + 1):
        x = cx + dx
        norm = abs(dx) / float(rx + 0.4)
        arc = math.sqrt(max(0.0, 1.0 - norm ** 2))
        y_upper = int(round(cy_top + ry_oval * arc))
        y_lower = y_upper + band_h
        light_t = (dx + rx) / float(2 * rx)

        for y in range(y_upper, y_lower + 1):
            if abs(dx) == rx or y == y_lower:
                put(img, x, y, col("red", 0))
            elif y == y_upper and show_cream_lip:
                # Subtle cream wool lining edge peeking at the nested cap rim
                c_lip = col("cream", 5) if light_t < 0.4 else (col("cream", 4) if light_t < 0.75 else col("cream", 2))
                put(img, x, y, c_lip)
            else:
                if light_t < 0.28:
                    c_f = col("red", 5) if y == y_upper + 1 else col("red", 4)
                elif light_t < 0.60:
                    c_f = col("red", 4) if y == y_upper + 1 else col("red", 3)
                elif light_t < 0.82:
                    c_f = col("red", 2)
                else:
                    c_f = col("red", 1)
                put(img, x, y, c_f)


def make_felt_cap_nest():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under round wicker basket
    fill_ellipse(img, 15.5, 28.5, 10.5, 2.3, col("pavement", 0))
    fill_ellipse(img, 15.5, 28.3, 8.8, 1.7, col("asphalt", 0))

    # 2. Round wicker basket back/side rim & dark interior cavity
    fill_ellipse(img, 15.5, 17.5, 13.5, 4.2, col("wood", 0))
    fill_ellipse(img, 15.5, 17.7, 12.5, 3.4, col("cedar", 3))
    fill_ellipse(img, 15.5, 18.2, 11.4, 2.8, col("darkwood", 0))

    # 3. Cap #1 (Bottom nested red felt cap resting inside the basket)
    draw_nested_cap_tier(img, cx=15, cy_top=14.2, rx=11, ry_oval=2.6, band_h=4, show_cream_lip=True)
    draw_nested_cap_tier(img, cx=16, cy_top=14.2, rx=11, ry_oval=2.6, band_h=4, show_cream_lip=True)

    # 4. Cap #2 (Middle nested red felt cap)
    draw_nested_cap_tier(img, cx=15, cy_top=10.3, rx=10, ry_oval=2.6, band_h=4, show_cream_lip=True)
    draw_nested_cap_tier(img, cx=16, cy_top=10.3, rx=10, ry_oval=2.6, band_h=4, show_cream_lip=True)

    # 5. Cap #3 (Top nested red felt cap + thick plush cream wool lining at the top)
    # Outer red felt body of top cap
    fill_ellipse(img, 15.5, 6.2, 9.8, 4.3, col("red", 0))
    draw_nested_cap_tier(img, cx=15, cy_top=6.4, rx=9, ry_oval=2.6, band_h=4, show_cream_lip=False)
    draw_nested_cap_tier(img, cx=16, cy_top=6.4, rx=9, ry_oval=2.6, band_h=4, show_cream_lip=False)

    # Thick plush cream wool lining showing prominently across the top 3/4 oval plane (y=2..9)
    for y in range(2, 10):
        for x in range(6, 26):
            nx = (x - 15.5) / 9.2
            ny = (y - 5.5) / 3.6
            d2 = nx * nx + ny * ny
            if d2 <= 1.05:
                if d2 > 0.80:
                    # Outer fluffy edge outline (dark cream at top, red felt hug along front/lower lip)
                    if y <= 4:
                        put(img, x, y, col("cream", 0))
                    elif y == 9:
                        put(img, x, y, col("red", 3) if x < 18 else col("red", 2))
                    else:
                        put(img, x, y, col("cream", 1) if x > 21 else col("cream", 3))
                elif d2 > 0.28:
                    # Thick rolled plush cream wool collar (2-3px wide ring)
                    wool_tex = ((x * 3 + y * 5) % 4 == 0)
                    if x < 14 and y >= 5:
                        c_cr = col("cream", 5) if wool_tex else col("cream", 6)
                    elif x < 19:
                        c_cr = col("cream", 4) if wool_tex else col("cream", 5)
                    else:
                        c_cr = col("cream", 3) if wool_tex else col("cream", 4)
                    put(img, x, y, c_cr)
                else:
                    # Shaded cozy wool-lined interior hollow of top cap
                    if nx < -0.15 and ny < 0.0:
                        put(img, x, y, col("cream", 1))
                    elif ny < 0.1:
                        put(img, x, y, col("cream", 2))
                    else:
                        put(img, x, y, col("cream", 3))

    # Ensure crisp nested dark separation creases between the 3 red felt caps
    for cx_seam, y_base, rx_s in ((15.5, 9.8, 9.0), (15.5, 13.7, 10.0)):
        for x in range(int(cx_seam - rx_s), int(cx_seam + rx_s) + 1):
            norm = abs(x - cx_seam) / (rx_s + 0.5)
            ys = int(round(y_base + 2.4 * math.sqrt(max(0.0, 1.0 - norm ** 2))))
            put(img, x, ys, col("red", 0))

    # 6. Round wicker basket front woven bowl & thick braided front rim
    for x in range(2, 30):
        dx = x - 15.5
        norm_rim = abs(dx) / 13.8
        if norm_rim > 1.0:
            continue
        y_rim = int(round(17.5 + 3.1 * math.sqrt(max(0.0, 1.0 - norm_rim ** 2))))
        y_bot = int(round(20.6 + 7.6 * math.sqrt(max(0.0, 1.0 - (dx / 13.2) ** 2))))
        light_t = (x - 2) / 27.0

        # Tapered round basket bowl (x narrows slightly toward bottom)
        for y in range(y_rim + 1, y_bot + 1):
            row_half_w = 13.0 - 0.52 * max(0, y - 20)
            if abs(dx) > row_half_w + 0.6:
                continue
            if abs(dx) >= row_half_w - 0.4 or y == y_bot:
                c_out = col("cedar", 0) if (dx < -8 and y < 24) else col("wood", 0)
                put(img, x, y, c_out)
            else:
                weave = ((x + (y % 2) * 2) % 4) < 2
                if y == y_rim + 1:
                    c_w = col("cedar", 2) if light_t < 0.48 else col("wood", 1)
                elif y == y_bot - 1:
                    c_w = col("wood", 3) if light_t < 0.4 else col("wood", 1)
                else:
                    if light_t < 0.34:
                        c_w = col("cedar", 5) if weave else col("cedar", 3)
                    elif light_t < 0.68:
                        c_w = col("cedar", 4) if weave else col("wood", 4)
                    else:
                        c_w = col("wood", 3) if weave else col("wood", 2)
                put(img, x, y, c_w)

        # Thick braided front rim sweeping across basket front
        if x in (2, 29):
            put(img, x, y_rim - 1, col("wood", 0))
            put(img, x, y_rim, col("wood", 0))
        else:
            put(img, x, y_rim - 1, col("wood", 0))
            braid = (x % 3 == 0)
            if light_t < 0.35:
                rc = col("cedar", 4) if braid else col("cedar", 6)
            elif light_t < 0.70:
                rc = col("cedar", 3) if braid else col("cedar", 5)
            else:
                rc = col("wood", 2) if braid else col("cedar", 3)
            put(img, x, y_rim, rc)

    # 7. Two long red felt earflaps (with cream lining trim) folded over the front basket rim
    # Left earflap (x=6..11, y=17..27)
    for y in range(17, 28):
        if y == 17:
            hline(img, 7, 10, y, col("red", 4))
            put(img, 6, y, col("red", 0))
            put(img, 11, y, col("red", 0))
        elif y in (18, 19):
            # Bright top bend where earflap folds over the braided wicker rim
            put(img, 6, y, col("red", 0))
            put(img, 7, y, col("red", 5))
            put(img, 8, y, col("red", 5))
            put(img, 9, y, col("red", 4))
            put(img, 10, y, col("cream", 5))
            put(img, 11, y, col("cream", 0))
            put(img, 12, y, col("wood", 1))
        elif y <= 25:
            put(img, 6, y, col("red", 0))
            put(img, 7, y, col("red", 4) if y < 23 else col("red", 3))
            put(img, 8, y, col("red", 3))
            put(img, 9, y, col("red", 3) if y < 24 else col("red", 2))
            put(img, 10, y, col("cream", 5) if y < 23 else col("cream", 4))
            put(img, 11, y, col("red", 0))
            put(img, 12, y, col("wood", 1))  # Cast shadow onto wicker
        elif y == 26:
            put(img, 7, y, col("red", 0))
            put(img, 8, y, col("red", 2))
            put(img, 9, y, col("cream", 3))
            put(img, 10, y, col("red", 0))
            put(img, 11, y, col("wood", 0))
        elif y == 27:
            hline(img, 8, 9, y, col("red", 0))
            put(img, 10, y, col("wood", 0))

    # Right earflap (x=20..25, y=17..27)
    for y in range(17, 28):
        if y == 17:
            hline(img, 21, 24, y, col("red", 3))
            put(img, 20, y, col("red", 0))
            put(img, 25, y, col("red", 0))
        elif y in (18, 19):
            # Fold highlight over front-right basket rim
            put(img, 20, y, col("cream", 0))
            put(img, 21, y, col("cream", 4))
            put(img, 22, y, col("red", 4))
            put(img, 23, y, col("red", 4))
            put(img, 24, y, col("red", 3))
            put(img, 25, y, col("red", 0))
            put(img, 26, y, col("wood", 1))
        elif y <= 25:
            put(img, 20, y, col("red", 0))
            put(img, 21, y, col("cream", 4) if y < 23 else col("cream", 3))
            put(img, 22, y, col("red", 3) if y < 23 else col("red", 2))
            put(img, 23, y, col("red", 2))
            put(img, 24, y, col("red", 1))
            put(img, 25, y, col("red", 0))
            put(img, 26, y, col("wood", 0))  # Cast shadow onto wicker
        elif y == 26:
            put(img, 21, y, col("red", 0))
            put(img, 22, y, col("cream", 2))
            put(img, 23, y, col("red", 1))
            put(img, 24, y, col("red", 0))
            put(img, 25, y, col("wood", 0))
        elif y == 27:
            hline(img, 22, 23, y, col("red", 0))
            put(img, 24, y, col("wood", 0))

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-watercress-yoke", (48, 32), make_watercress_yoke()),
        ("fa-market-pear-bottle-pair", (32, 32), make_pear_bottle_pair()),
        ("fa-market-felt-cap-nest", (32, 32), make_felt_cap_nest()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()