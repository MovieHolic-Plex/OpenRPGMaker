import os
import sys
import math
import random
from PIL import Image, ImageDraw

PALETTE_RAW = {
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


def hex_to_rgba(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
VALID_RGBS = {c[:3] for ramp in P.values() for c in ramp}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def validate_and_save(img, path):
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x},{y}) in {path}")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Invalid RGB {(r,g,b)} at ({x},{y}) in {path}")
    img.save(path, "PNG")


def draw_frost_flower(img, cx, cy, size):
    cw = P["coolwhite"]
    wh = P["white"]

    # Soft shadow / frosty base outline on the ice plate
    base_pts = [
        (cx - 2, cy - 1), (cx - 1, cy - 1), (cx, cy - 1), (cx + 1, cy - 1), (cx + 2, cy - 1),
        (cx - 3, cy), (cx - 2, cy), (cx - 1, cy), (cx, cy), (cx + 1, cy), (cx + 2, cy), (cx + 3, cy),
        (cx - 2, cy + 1), (cx - 1, cy + 1), (cx, cy + 1), (cx + 1, cy + 1), (cx + 2, cy + 1),
    ]
    if size == "large":
        base_pts += [
            (cx - 4, cy), (cx + 4, cy),
            (cx - 3, cy - 1), (cx + 3, cy - 1),
            (cx - 3, cy + 1), (cx + 3, cy + 1),
            (cx - 1, cy - 2), (cx, cy - 2), (cx + 1, cy - 2),
            (cx - 1, cy + 2), (cx, cy + 2), (cx + 1, cy + 2),
        ]

    for bx, by in base_pts:
        put(img, bx, by, cw[0])

    # Feathery crystalline fronds radiating in 3/4 foreshortened perspective
    if size == "large":
        fronds_dark = [
            (cx - 3, cy), (cx + 3, cy), (cx - 2, cy + 1), (cx + 2, cy + 1),
            (cx, cy + 2), (cx + 1, cy + 1), (cx + 2, cy)
        ]
        fronds_mid = [
            (cx - 2, cy - 1), (cx + 2, cy - 1), (cx - 2, cy), (cx + 1, cy),
            (cx - 1, cy + 1), (cx, cy + 1), (cx - 3, cy - 1), (cx + 3, cy - 1)
        ]
        fronds_light = [
            (cx - 1, cy - 1), (cx, cy - 1), (cx + 1, cy - 1),
            (cx - 1, cy), (cx, cy - 2), (cx - 2, cy - 2), (cx + 2, cy - 2)
        ]
        tips = [
            (cx, cy), (cx - 1, cy - 1), (cx, cy - 1), (cx - 3, cy - 1), (cx + 2, cy - 1)
        ]
    else:
        fronds_dark = [
            (cx - 2, cy), (cx + 2, cy), (cx - 1, cy + 1), (cx + 1, cy + 1), (cx, cy + 1)
        ]
        fronds_mid = [
            (cx - 1, cy), (cx + 1, cy), (cx - 2, cy - 1), (cx + 2, cy - 1), (cx + 1, cy - 1)
        ]
        fronds_light = [
            (cx - 1, cy - 1), (cx, cy - 1), (cx, cy - 2), (cx - 2, cy)
        ]
        tips = [
            (cx, cy), (cx - 1, cy - 1), (cx, cy - 1)
        ]

    for fx, fy in fronds_dark:
        put(img, fx, fy, cw[2])
    for fx, fy in fronds_mid:
        put(img, fx, fy, cw[4])
    for fx, fy in fronds_light:
        put(img, fx, fy, cw[5])
    for fx, fy in tips:
        put(img, fx, fy, wh[6])


def build_frost_flowers():
    # 32x16 px: Three feathery white frost flowers spread across a low slate-blue ice plate,
    # with a thin turquoise fracture along its exposed front edge.
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    tl = P["tile"]
    gl = P["glass"]
    tl_teal = P["teal"]
    ink = P["ink"]

    # Row-by-row horizontal bounds for the low slate-blue ice plate
    plate_rows = {
        2: (7, 24),
        3: (4, 27),
        4: (2, 29),
        5: (1, 30),
        6: (1, 30),
        7: (1, 30),
        8: (1, 30),
        9: (2, 29),
        10: (3, 28),
        11: (5, 26),
        12: (7, 24),
        13: (9, 22),
        14: (11, 20),
    }

    # 1. Soft opaque contact shadow beneath the front & right rim of the ice plate
    for y in range(11, 15):
        x0, x1 = plate_rows[y]
        for x in range(x0 + 1, x1 + 2):
            if y + 1 < 16:
                put(img, x, y + 1, ink[0])
        put(img, x1 + 1, y, ink[0])

    # 2. Ice plate top plane (y = 2..10) and exposed front edge (y = 10..14)
    for y, (x0, x1) in plate_rows.items():
        for x in range(x0, x1 + 1):
            # Outer perimeter outline in tile[0]
            is_top_edge = (y == 2) or (x < plate_rows.get(y - 1, (99, -1))[0]) or (x > plate_rows.get(y - 1, (99, -1))[1])
            is_bot_edge = (y == 14) or (x < plate_rows.get(y + 1, (99, -1))[0]) or (x > plate_rows.get(y + 1, (99, -1))[1])
            is_side_edge = (x == x0) or (x == x1)

            if is_top_edge or is_bot_edge or is_side_edge:
                put(img, x, y, tl[0])
                continue

            # Front vertical thickness / exposed edge of the ice slab
            front_depth = 0
            for fy in range(y + 1, 15):
                fx0, fx1 = plate_rows[fy]
                if fx0 <= x <= fx1:
                    front_depth += 1
                else:
                    break

            if front_depth <= 3:
                # Exposed front cliff face of the slate-blue ice plate
                if x < 12:
                    put(img, x, y, tl[2])
                elif x < 21:
                    put(img, x, y, tl[1])
                else:
                    put(img, x, y, gl[1])
            else:
                # Top surface of the slate-blue ice plate (lit from top-left)
                light_val = (30 - x) + (12 - y) * 2
                if light_val > 36:
                    put(img, x, y, tl[5])
                elif light_val > 25:
                    put(img, x, y, tl[4])
                elif light_val > 16:
                    put(img, x, y, tl[3])
                else:
                    put(img, x, y, tl[2])

    # Rim highlight along the upper-left bevel and front lip where top plane meets front face
    for x in range(5, 26):
        # Upper-left specular catch
        if x < 18:
            put(img, x, 3 if x >= 6 else 4, tl[6])
        # Front lip bevel highlight
        for y in range(7, 12):
            fx0, fx1 = plate_rows.get(y + 4, (99, -1))
            if not (fx0 <= x <= fx1):
                put(img, x, y, tl[5] if x < 18 else tl[4])
                break

    # Subtle internal ice facets on the top plate
    facet_coords = [
        (6, 5, tl[5]), (7, 5, tl[5]), (14, 4, tl[5]), (15, 4, tl[6]),
        (20, 6, tl[3]), (21, 6, tl[2]), (24, 8, tl[2]), (11, 8, tl[4]),
    ]
    for fx, fy, col in facet_coords:
        put(img, fx, fy, col)

    # 3. Thin turquoise fracture running along the exposed front edge
    fracture_main = [
        (4, 10, tl_teal[3]),
        (5, 10, tl_teal[4]),
        (6, 11, tl_teal[4]),
        (7, 11, tl_teal[5]),
        (8, 11, gl[6]),
        (9, 12, tl_teal[5]),
        (10, 12, tl_teal[4]),
        (11, 12, tl_teal[5]),
        (12, 12, gl[6]),
        (13, 13, tl_teal[5]),
        (14, 13, tl_teal[4]),
        (15, 12, tl_teal[5]),
        (16, 12, gl[6]),
        (17, 12, tl_teal[5]),
        (18, 13, tl_teal[4]),
        (19, 13, tl_teal[5]),
        (20, 12, tl_teal[4]),
        (21, 12, tl_teal[4]),
        (22, 11, tl_teal[3]),
        (23, 11, tl_teal[4]),
        (24, 11, tl_teal[3]),
        (25, 10, tl_teal[2]),
        (26, 10, tl_teal[2]),
    ]
    # Darker turquoise/glass recess border directly bordering the glowing fracture
    for fx, fy, col in fracture_main:
        put(img, fx, fy - 1, gl[2])
        if fy + 1 < 14:
            put(img, fx, fy + 1, tl_teal[1])
    for fx, fy, col in fracture_main:
        put(img, fx, fy, col)

    # Tiny branching hairline micro-cracks off the front fracture
    put(img, 9, 11, tl_teal[3])
    put(img, 15, 11, tl_teal[4])
    put(img, 20, 11, tl_teal[3])

    # 4. Three feathery white frost flowers spread across the top plane
    # Left flower (medium, upper-left), Center flower (large, slightly forward), Right flower (medium, mid-right)
    draw_frost_flower(img, 8, 6, "small")
    draw_frost_flower(img, 16, 7, "large")
    draw_frost_flower(img, 23, 6, "small")

    return img


def build_ice_auger():
    # 16x32 px: A hand auger stands planted in snow with a bent crank and red wooden grip
    # above a broad iron spiral packed with white shavings on its forward turns.
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    st = P["steel"]
    rd = P["red"]
    cw = P["coolwhite"]
    wh = P["white"]
    tl = P["tile"]

    # 1. Planted snow mound & contact shadow at the bottom (y = 22..30)
    snow_rows = {
        22: (4, 11),
        23: (2, 13),
        24: (1, 14),
        25: (1, 14),
        26: (1, 14),
        27: (1, 14),
        28: (2, 13),
        29: (3, 12),
        30: (5, 10),
    }

    # Contact shadow under snow mound
    for x in range(4, 12):
        put(img, x, 30, cw[0])
    for x in range(2, 14):
        put(img, x, 29, cw[0])

    for y, (x0, x1) in snow_rows.items():
        for x in range(x0, x1 + 1):
            is_edge = (
                x == x0 or x == x1 or y == 22 or y == 30
                or x < snow_rows.get(y - 1, (99, -1))[0]
                or x > snow_rows.get(y - 1, (99, -1))[1]
                or x < snow_rows.get(y + 1, (99, -1))[0]
                or x > snow_rows.get(y + 1, (99, -1))[1]
            )
            if is_edge:
                put(img, x, y, cw[0] if (y >= 28 or x >= 12) else cw[1])
            else:
                # 3/4 top-left lit snow mound with central borehole depression
                if 6 <= x <= 9 and 24 <= y <= 26:
                    # Borehole shadow where the auger enters the ice/snow
                    put(img, x, y, tl[2] if x >= 8 else cw[1])
                elif y <= 25 and x <= 7:
                    put(img, x, y, wh[6])
                elif y <= 26 and x <= 10:
                    put(img, x, y, cw[5])
                elif y <= 27:
                    put(img, x, y, cw[3])
                else:
                    put(img, x, y, cw[2])

    # Fresh ice/snow chunks kicked up on top of the mound around the auger bit
    chunk_pixels = [
        (3, 24, wh[6]), (4, 24, wh[6]), (4, 25, cw[5]),
        (11, 24, cw[5]), (12, 25, cw[4]), (10, 26, cw[5]),
        (5, 27, wh[6]), (6, 27, cw[5]), (9, 27, cw[4]),
    ]
    for cx, cy, col in chunk_pixels:
        put(img, cx, cy, col)

    # 2. Central vertical iron shaft through the spiral core (x = 7..8, y = 11..25)
    for y in range(11, 26):
        put(img, 6, y, st[0])
        put(img, 7, y, st[4] if y % 2 == 0 else st[3])
        put(img, 8, y, st[1])
        put(img, 9, y, st[0])

    # 3. Broad iron spiral flights (3 prominent helical turns: y=13..16, y=17..20, y=21..24)
    # Plus white ice shavings packed onto the top plane of the forward turns.
    spiral_turns = [14, 18, 22]
    for ty in spiral_turns:
        # Back/under flange of the blade turn (darker steel)
        for x in range(4, 12):
            put(img, x, ty + 2, st[0])
        for x in range(3, 13):
            if x in (3, 12):
                put(img, x, ty + 1, st[0])
            elif x < 7:
                put(img, x, ty + 1, st[3])
            elif x < 10:
                put(img, x, ty + 1, st[2])
            else:
                put(img, x, ty + 1, st[1])

        # Broad forward blade edge (widest span x = 2..13)
        put(img, 2, ty, st[0])
        put(img, 3, ty, st[5])
        put(img, 4, ty, st[5])
        put(img, 5, ty, st[4])
        put(img, 6, ty, st[3])
        put(img, 7, ty, st[3])
        put(img, 8, ty, st[2])
        put(img, 9, ty, st[2])
        put(img, 10, ty, st[1])
        put(img, 11, ty, st[1])
        put(img, 12, ty, st[0])

        # Packed white ice shavings resting on the top-facing plane of the forward turn
        put(img, 3, ty - 1, cw[0])
        put(img, 4, ty - 1, wh[6])
        put(img, 5, ty - 1, wh[6])
        put(img, 6, ty - 1, cw[5])
        put(img, 7, ty - 1, wh[6])
        put(img, 8, ty - 1, cw[5])
        put(img, 9, ty - 1, cw[4])
        put(img, 10, ty - 1, cw[3])
        put(img, 11, ty - 1, cw[0])

        # Extra tuft of packed snow shavings mounded on the left/center forward turn
        put(img, 4, ty - 2, cw[1])
        put(img, 5, ty - 2, wh[6])
        put(img, 6, ty - 2, cw[5])
        put(img, 8, ty - 2, cw[4])
        put(img, 9, ty - 2, cw[1])

    # 4. Bent iron crank above the spiral (y = 4..12)
    # Lower collar joining shaft at (7..8, 11..12), bending right to x=11..12,
    # rising vertically on right (x=11..12, y=7..10), bending left across (x=4..12, y=6..7),
    # and rising on left (x=3..5, y=4..6) into the top red wooden grip.
    crank_pixels = [
        # Collar at top of spiral shaft
        (6, 11, st[0]), (7, 11, st[5]), (8, 11, st[2]), (9, 11, st[0]),
        # Lower horizontal bend to the right
        (7, 10, st[0]), (8, 10, st[4]), (9, 10, st[4]), (10, 10, st[3]), (11, 10, st[2]), (12, 10, st[0]),
        (8, 11, st[1]), (9, 11, st[1]), (10, 11, st[0]), (11, 11, st[0]),
        # Right vertical crank arm (y = 7..9)
        (10, 9, st[0]), (11, 9, st[4]), (12, 9, st[1]), (13, 9, st[0]),
        (10, 8, st[0]), (11, 8, st[4]), (12, 8, st[1]), (13, 8, st[0]),
        (10, 7, st[0]), (11, 7, st[5]), (12, 7, st[2]), (13, 7, st[0]),
        # Upper horizontal crank arm sweeping left (y = 5..7)
        (4, 6, st[0]), (5, 6, st[6]), (6, 6, st[5]), (7, 6, st[5]), (8, 6, st[4]), (9, 6, st[4]), (10, 6, st[3]), (11, 6, st[2]), (12, 6, st[0]),
        (4, 7, st[0]), (5, 7, st[2]), (6, 7, st[2]), (7, 7, st[1]), (8, 7, st[1]), (9, 7, st[0]), (10, 7, st[0]),
        # Upper-left elbow rising to wooden handle
        (3, 5, st[0]), (4, 5, st[5]), (5, 5, st[2]), (6, 5, st[0]),
    ]
    for cx, cy, col in crank_pixels:
        put(img, cx, cy, col)

    # Secondary lower red wooden hand-sleeve on the right vertical crank arm (x=10..13, y=7..9)
    # Wait: prompt says "with a bent crank and red wooden grip", so let's make the prominent
    # top/upper-left red wooden grip in 3/4 view (showing oval top plane and cylindrical front face)
    # and keep the iron crank bend crisp and unmistakable.
    grip_pixels = [
        # Top outline of the red wooden grip (y = 1)
        (4, 1, rd[0]), (5, 1, rd[0]), (6, 1, rd[0]), (7, 1, rd[0]), (8, 1, rd[0]), (9, 1, rd[0]),
        # Top plane of the horizontal/angled red wooden grip (3/4 view, y = 2)
        (3, 2, rd[0]), (4, 2, rd[5]), (5, 2, rd[5]), (6, 2, rd[4]), (7, 2, rd[4]), (8, 2, rd[3]), (9, 2, rd[2]), (10, 2, rd[0]),
        # Upper front cylinder highlight & body (y = 3)
        (3, 3, rd[0]), (4, 3, rd[4]), (5, 3, rd[4]), (6, 3, rd[3]), (7, 3, rd[3]), (8, 3, rd[2]), (9, 3, rd[1]), (10, 3, rd[0]),
        # Lower front cylinder shaded underside (y = 4)
        (3, 4, rd[0]), (4, 4, rd[2]), (5, 4, rd[2]), (6, 4, rd[1]), (7, 4, rd[1]), (8, 4, rd[0]), (9, 4, rd[0]),
    ]
    for gx, gy, col in grip_pixels:
        put(img, gx, gy, col)

    # Steel bolt cap pinning the left end of the red wooden grip
    put(img, 3, 3, st[4])
    put(img, 2, 3, st[0])

    return img


def main():
    random.seed(42)
    out_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-winter-frost-flowers": build_frost_flowers(),
        "fa-winter-ice-auger": build_ice_auger(),
    }

    for sprite_id, img in sprites.items():
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        validate_and_save(img, out_path)


if __name__ == "__main__":
    main()