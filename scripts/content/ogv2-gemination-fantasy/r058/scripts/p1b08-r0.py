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
VALID_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def pset(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def pget(img, x, y):
    if 0 <= x < img.width and 0 <= y < img.height:
        return img.getpixel((x, y))
    return (0, 0, 0, 0)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        pset(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        pset(img, x, y, color)


def draw_thistle_ball(img, cx, cy, large=False):
    B = PAL["blue"]
    mask = set()
    if large:
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                if dx * dx + dy * dy <= 18:
                    mask.add((dx, dy))
        spikes = [
            (-2, -5), (0, -5), (2, -5),
            (-2, 5), (0, 5), (2, 5),
            (-5, -2), (-5, 0), (-5, 2),
            (5, -2), (5, 0), (5, 2),
            (-4, -4), (4, -4), (-4, 4), (4, 4),
        ]
        shafts = [
            (-3, -3), (3, -3), (-3, 3), (3, 3),
            (-2, -4), (0, -4), (2, -4),
            (-2, 4), (0, 4), (2, 4),
            (-4, -2), (-4, 0), (-4, 2),
            (4, -2), (4, 0), (4, 2),
        ]
        r_norm = 4.6
    else:
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                if abs(dx) == 3 and abs(dy) == 3:
                    continue
                mask.add((dx, dy))
        spikes = [
            (-2, -4), (0, -4), (2, -4),
            (-2, 4), (0, 4), (2, 4),
            (-4, -2), (-4, 0), (-4, 2),
            (4, -2), (4, 0), (4, 2),
            (-3, -3), (3, -3), (-3, 3), (3, 3),
        ]
        shafts = [
            (-2, -3), (0, -3), (2, -3),
            (-2, 3), (0, 3), (2, 3),
            (-3, -2), (-3, 0), (-3, 2),
            (3, -2), (3, 0), (3, 2),
            (-2, -2), (2, -2), (-2, 2), (2, 2),
        ]
        r_norm = 3.6

    for pt in spikes:
        mask.add(pt)

    for dx, dy in sorted(mask, key=lambda p: (p[1], p[0])):
        is_border = any(
            (dx + nx, dy + ny) not in mask
            for nx, ny in ((1, 0), (-1, 0), (0, 1), (0, -1))
        )
        if is_border:
            if (dx, dy) in spikes and (dx + dy <= -3):
                col = B[1]
            else:
                col = B[0]
        else:
            dist = math.hypot(dx + r_norm * 0.36, dy + r_norm * 0.38) / (r_norm * 1.45)
            bristle = ((dx * 3 + dy * 5) % 3 == 0)
            pit = ((dx - dy) % 3 == 0 and (dx + dy) > -2)
            if dist < 0.34:
                col = B[5] if not pit else B[4]
            elif dist < 0.56:
                col = B[5] if bristle else (B[3] if pit else B[4])
            elif dist < 0.78:
                col = B[4] if bristle else (B[2] if pit else B[3])
            else:
                col = B[3] if bristle else B[2]
        pset(img, cx + dx, cy + dy, col)

    for sx, sy in shafts:
        if sx + sy <= -3:
            pset(img, cx + sx, cy + sy, B[5])
        elif sx + sy <= 0:
            pset(img, cx + sx, cy + sy, B[4])
        elif sx + sy <= 3:
            pset(img, cx + sx, cy + sy, B[3])
        else:
            pset(img, cx + sx, cy + sy, B[2])


def draw_sawtooth_leaf(img, poly_pts, teeth_pts, vein_pts, pot_pixels, bright_bias=0):
    F = PAL["foliage"]
    M = PAL["midori"]
    O = PAL["orange"]

    tmp = Image.new("RGBA", img.size, (0, 0, 0, 0))
    tdraw = ImageDraw.Draw(tmp)
    tdraw.polygon(poly_pts, fill=(255, 255, 255, 255))
    mask = set()
    for y in range(img.height):
        for x in range(img.width):
            if tmp.getpixel((x, y))[3] > 0:
                mask.add((x, y))
    for tx, ty in teeth_pts:
        mask.add((tx, ty))

    for x, y in mask:
        if (x, y + 1) not in mask and (x, y + 1) in pot_pixels:
            pset(img, x, y + 1, O[0])

    min_y = min(y for _, y in mask)
    max_y = max(y for _, y in mask)
    min_x = min(x for x, _ in mask)
    max_x = max(x for x, _ in mask)

    for x, y in mask:
        is_border = any(
            (x + nx, y + ny) not in mask
            for nx, ny in ((1, 0), (-1, 0), (0, 1), (0, -1))
        )
        if is_border:
            pset(img, x, y, F[0])
        else:
            u = (x - min_x) / max(1, (max_x - min_x))
            v = (y - min_y) / max(1, (max_y - min_y))
            score = (1.0 - u * 0.55 - v * 0.45) + bright_bias * 0.15
            if score > 0.66:
                col = F[4]
            elif score > 0.44:
                col = F[3]
            else:
                col = F[2]
            pset(img, x, y, col)

    for i, (vx, vy) in enumerate(vein_pts):
        if (vx, vy) in mask:
            pset(img, vx, vy, M[6] if i < 2 else F[5])


def draw_globe_thistle_planter():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    A = PAL["asphalt"]
    Y = PAL["yellow"]
    O = PAL["orange"]
    SO = PAL["soil"]
    F = PAL["foliage"]
    M = PAL["midori"]

    # Soft opaque contact shadow under the low ochre pot
    draw.ellipse([6, 28, 25, 31], fill=A[1])
    draw.ellipse([8, 28, 23, 30], fill=A[0])

    # Low ochre pot body (y=20..29)
    pot_bounds = {
        20: (6, 25),
        21: (6, 25),
        22: (6, 25),
        23: (6, 25),
        24: (6, 25),
        25: (7, 24),
        26: (7, 24),
        27: (8, 23),
        28: (9, 22),
        29: (11, 20),
    }
    pot_pixels = set()
    for y, (x0, x1) in pot_bounds.items():
        for x in range(x0, x1 + 1):
            pot_pixels.add((x, y))
            is_edge = (
                x == x0
                or x == x1
                or y == 29
                or (y + 1 in pot_bounds and (x < pot_bounds[y + 1][0] or x > pot_bounds[y + 1][1]))
            )
            if is_edge:
                pset(img, x, y, O[0] if x > 18 else Y[0])
            else:
                u = (x - x0) / max(1, (x1 - x0))
                if u < 0.16:
                    col = Y[3]
                elif u < 0.40:
                    col = Y[4] if (24 <= y <= 26 and 0.20 <= u <= 0.33) else O[4]
                elif u < 0.64:
                    col = O[3] if y != 25 else Y[2]
                elif u < 0.84:
                    col = Y[1]
                else:
                    col = O[1]
                pset(img, x, y, col)

    # Elliptical top rim & soil opening of the low ochre pot (3/4 top-down view)
    rim_mask = set()
    soil_mask = set()
    for y in range(17, 24):
        for x in range(5, 27):
            d_outer = ((x - 15.5) / 10.6) ** 2 + ((y - 19.8) / 2.9) ** 2
            d_inner = ((x - 15.5) / 8.4) ** 2 + ((y - 19.6) / 1.75) ** 2
            if d_outer <= 1.0:
                rim_mask.add((x, y))
            if d_inner <= 1.0:
                soil_mask.add((x, y))

    # Collar crease shadow directly beneath front rim
    for x, y in rim_mask:
        if (x, y + 1) not in rim_mask and (x, y + 1) in pot_pixels and y >= 20:
            if 7 <= x <= 24:
                pset(img, x, y + 1, Y[1] if x < 16 else O[1])

    for x, y in rim_mask:
        is_outer = any(
            (x + nx, y + ny) not in rim_mask
            for nx, ny in ((1, 0), (-1, 0), (0, 1), (0, -1))
        )
        if (x, y) in soil_mask:
            if ((x * 5 + y * 3) % 4 == 0) and x < 19:
                pset(img, x, y, SO[2])
            elif y == 18 or x > 20:
                pset(img, x, y, SO[0])
            else:
                pset(img, x, y, SO[1])
        elif is_outer:
            pset(img, x, y, O[0] if (x > 19 and y >= 20) else Y[0])
        else:
            if x < 14:
                pset(img, x, y, Y[4])
            elif x < 19:
                pset(img, x, y, O[4])
            elif x < 23:
                pset(img, x, y, O[3])
            else:
                pset(img, x, y, Y[1])

    # Back rosette thistle leaves behind stems
    back_rosette = [
        (10, 17), (11, 16), (12, 17), (13, 16), (14, 17),
        (17, 17), (18, 16), (19, 17), (20, 16), (21, 17),
    ]
    for rx, ry in back_rosette:
        pset(img, rx, ry, F[0])
        pset(img, rx, ry + 1, F[3] if rx < 16 else F[2])
        pset(img, rx, ry + 2, F[2] if rx < 16 else F[1])

    # Three sturdy stems rising to uneven heights
    # Center tall stem
    for sy in range(11, 20):
        pset(img, 14, sy, F[0])
        pset(img, 15, sy, F[4] if sy < 16 else F[3])
        pset(img, 16, sy, F[0])

    # Left medium stem
    left_stem = [(11, 19), (10, 18), (9, 17), (8, 16), (7, 15)]
    for sx, sy in left_stem:
        pset(img, sx - 1, sy, F[0])
        pset(img, sx, sy, F[4])
        pset(img, sx + 1, sy, F[0])

    # Right lower stem
    right_stem = [(20, 19), (21, 18), (22, 18), (23, 17), (24, 16)]
    for sx, sy in right_stem:
        pset(img, sx - 1, sy, F[0])
        pset(img, sx, sy, F[3])
        pset(img, sx + 1, sy, F[0])

    # Broad sawtooth leaves spreading over side & front rims of the low ochre pot
    # 1. Left rim spreading sawtooth leaf
    draw_sawtooth_leaf(
        img,
        poly_pts=[(10, 18), (6, 17), (2, 19), (5, 21), (9, 20)],
        teeth_pts=[(7, 16), (4, 16), (2, 17), (1, 19), (3, 21), (6, 22)],
        vein_pts=[(9, 19), (7, 19), (5, 19), (3, 19)],
        pot_pixels=pot_pixels,
        bright_bias=1,
    )
    # 2. Right rim spreading sawtooth leaf
    draw_sawtooth_leaf(
        img,
        poly_pts=[(21, 18), (25, 17), (29, 19), (26, 21), (22, 20)],
        teeth_pts=[(24, 16), (27, 16), (29, 17), (30, 19), (28, 21), (25, 22)],
        vein_pts=[(22, 19), (24, 19), (26, 19), (28, 19)],
        pot_pixels=pot_pixels,
        bright_bias=-1,
    )
    # 3. Broad front-left sawtooth leaf cascading over front rim
    draw_sawtooth_leaf(
        img,
        poly_pts=[(13, 19), (9, 19), (6, 22), (7, 25), (11, 24), (13, 21)],
        teeth_pts=[(8, 18), (6, 20), (5, 22), (6, 25), (9, 26), (11, 25), (13, 23)],
        vein_pts=[(12, 20), (11, 21), (10, 22), (9, 23), (8, 24)],
        pot_pixels=pot_pixels,
        bright_bias=1,
    )
    # 4. Broad front-right sawtooth leaf cascading over front rim
    draw_sawtooth_leaf(
        img,
        poly_pts=[(18, 19), (22, 19), (25, 22), (24, 25), (20, 24), (18, 21)],
        teeth_pts=[(23, 18), (25, 20), (26, 22), (25, 25), (22, 26), (20, 25), (18, 23)],
        vein_pts=[(19, 20), (20, 21), (21, 22), (22, 23), (23, 24)],
        pot_pixels=pot_pixels,
        bright_bias=0,
    )
    # Small inner center leaf tuft leaving front ochre rim gleaming between leaves
    pset(img, 15, 19, F[4])
    pset(img, 16, 19, F[3])
    pset(img, 14, 20, F[0])
    pset(img, 15, 20, F[5])
    pset(img, 16, 20, F[2])
    pset(img, 17, 20, F[0])
    pset(img, 15, 21, F[0])
    pset(img, 16, 21, F[0])

    # Spiky green involucre bracts under each flower head
    for bx, by in ((15, 11), (7, 15), (24, 17)):
        pset(img, bx - 1, by, F[0])
        pset(img, bx, by, F[4])
        pset(img, bx + 1, by, F[0])

    # Three spiky blue flower balls at clearly uneven heights
    draw_thistle_ball(img, 15, 6, large=True)   # Tallest center head (y=1..11)
    draw_thistle_ball(img, 7, 11, large=False)  # Medium left head (y=7..15)
    draw_thistle_ball(img, 24, 13, large=False) # Lowest right head (y=9..17)

    return img


def draw_bok_choy():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    A = PAL["asphalt"]
    F = PAL["foliage"]
    M = PAL["midori"]
    W = PAL["white"]
    CR = PAL["cream"]

    # Contact shadow at base
    hline(img, 4, 11, 14, A[1])
    hline(img, 5, 10, 15, A[0])
    hline(img, 5, 10, 14, A[0])

    # Tight fan of dark green leaves (3/4 top crown curling toward viewer)
    draw.polygon([(3, 2), (6, 1), (9, 1), (12, 2), (14, 4), (13, 8), (2, 8), (1, 4)], fill=F[2])

    # Sculpt exact leaf fan silhouette & material outline (foliage[0])
    pset(img, 7, 1, (0, 0, 0, 0))
    pset(img, 8, 1, (0, 0, 0, 0))
    for x in (4, 5, 6, 9, 10, 11):
        pset(img, x, 1, F[0])
    for x in (2, 3, 7, 8, 12, 13):
        pset(img, x, 2, F[0])
    for y in range(3, 8):
        pset(img, 1, y, F[0])
        pset(img, 14, y, F[0])
    pset(img, 2, 8, F[0])
    pset(img, 13, 8, F[0])

    # Left curling leaf lobe (top-left lit rim + dark cupped interior)
    for x, y, c in [
        (4, 2, F[5]), (5, 2, F[5]), (6, 2, F[4]),
        (2, 3, F[5]), (3, 3, F[5]), (4, 3, F[4]), (5, 3, F[3]),
        (2, 4, F[4]), (3, 4, F[2]), (4, 4, F[2]), (5, 4, F[1]),
        (2, 5, F[4]), (3, 5, F[3]), (4, 5, F[2]), (5, 5, F[1]),
        (2, 6, F[3]), (3, 6, F[4]), (4, 6, M[5]), (5, 6, F[1]),
        (2, 7, F[2]), (3, 7, F[2]),
    ]:
        pset(img, x, y, c)

    # Center curling leaf lobe tipping forward toward viewer
    for x, y, c in [
        (6, 3, F[5]), (7, 3, F[5]), (8, 3, F[4]), (9, 3, F[4]),
        (6, 4, F[3]), (7, 4, F[2]), (8, 4, F[2]), (9, 4, F[1]),
        (6, 5, F[2]), (7, 5, M[5]), (8, 5, F[2]), (9, 5, F[1]),
        (6, 6, F[1]), (7, 6, M[6]), (8, 6, F[3]), (9, 6, F[1]),
    ]:
        pset(img, x, y, c)

    # Right curling leaf lobe (shaded right side)
    for x, y, c in [
        (9, 2, F[4]), (10, 2, F[4]), (11, 2, F[3]),
        (10, 3, F[3]), (11, 3, F[3]), (12, 3, F[4]), (13, 3, F[3]),
        (10, 4, F[1]), (11, 4, F[2]), (12, 4, F[2]), (13, 4, F[2]),
        (10, 5, F[1]), (11, 5, F[2]), (12, 5, F[2]), (13, 5, F[1]),
        (10, 6, F[1]), (11, 6, M[4]), (12, 6, F[2]), (13, 6, F[1]),
        (12, 7, F[1]), (13, 7, F[1]),
    ]:
        pset(img, x, y, c)

    # Pale spoon-shaped base (clustered celadon-white stalks)
    stalk_rows = {
        7: (3, 12),
        8: (3, 12),
        9: (3, 12),
        10: (3, 12),
        11: (3, 12),
        12: (4, 11),
        13: (5, 10),
    }
    for y, (x0, x1) in stalk_rows.items():
        pset(img, x0, y, M[0])
        pset(img, x1, y, M[0])

    # Top transition where stalks flare into leaves
    for x, c in [(4, M[7]), (5, M[6]), (6, F[1]), (7, M[7]), (8, M[6]), (9, F[1]), (10, M[6]), (11, M[5])]:
        pset(img, x, 7, c)

    # Left spoon petiole
    for y, c4, c5 in [
        (8, W[5], M[7]),
        (9, W[6], M[7]),
        (10, W[6], W[5]),
        (11, W[5], M[7]),
        (12, M[0], M[6]),
    ]:
        pset(img, 4, y, c4)
        pset(img, 5, y, c5)

    # Overlap creases flanking center plump spoon petiole
    for y in range(8, 12):
        pset(img, 6, y, M[5] if y < 10 else M[6])
        pset(img, 9, y, M[4] if y < 10 else M[5])

    # Center plump spoon-shaped stalk belly
    for x, y, c in [
        (7, 8, M[7]), (8, 8, M[6]),
        (7, 9, W[5]), (8, 9, M[7]),
        (7, 10, W[6]), (8, 10, W[5]),
        (7, 11, W[6]), (8, 11, W[5]),
        (6, 12, M[6]), (7, 12, W[5]), (8, 12, M[7]), (9, 12, M[5]),
        (6, 13, M[5]), (7, 13, M[7]), (8, 13, M[6]), (9, 13, M[4]),
    ]:
        pset(img, x, y, c)

    # Right shaded spoon petiole
    for y, c10, c11 in [
        (8, M[6], M[5]),
        (9, M[6], M[4]),
        (10, M[5], M[4]),
        (11, M[5], M[3]),
        (12, M[4], M[0]),
    ]:
        pset(img, 10, y, c10)
        pset(img, 11, y, c11)

    # Bottom outline of spoon base + rooted crown tip
    pset(img, 6, 14, M[0])
    pset(img, 9, 14, M[0])
    pset(img, 7, 14, CR[4])
    pset(img, 8, 14, CR[2])
    pset(img, 7, 15, CR[0])
    pset(img, 8, 15, CR[0])

    return img


def draw_strawberry_bell():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    A = PAL["asphalt"]
    WD = PAL["wood"]
    ST = PAL["steel"]
    R = PAL["red"]
    MP = PAL["maple"]
    Y = PAL["yellow"]
    F = PAL["foliage"]

    # Contact shadow beneath flat oak foot
    draw.rectangle([3, 29, 28, 30], fill=A[1])
    hline(img, 4, 27, 29, A[0])
    pset(img, 29, 28, A[1])
    pset(img, 29, 29, A[1])

    # Flat oak foot in 3/4 top-down view (top surface y=23..26, front face y=27..29)
    hline(img, 4, 27, 23, WD[0])
    for y in range(24, 29):
        pset(img, 2, y, WD[0])
        pset(img, 29, y, WD[0])
    pset(img, 3, 23, WD[0])
    pset(img, 28, 23, WD[0])
    hline(img, 3, 28, 29, WD[0])

    # Top plane of flat oak foot (y=24..26) with woodgrain & cast shadow under bell
    for y in range(24, 27):
        for x in range(3, 29):
            if 10 <= x <= 21 and y in (24, 25):
                col = WD[1] if 12 <= x <= 19 else WD[2]
            elif 11 <= x <= 20 and y == 26:
                col = WD[2]
            else:
                if x < 10:
                    col = WD[6] if (y == 24 or (y == 26 and x < 8)) else WD[5]
                elif x < 22:
                    col = WD[4]
                else:
                    col = WD[5] if y == 24 else WD[4]
                if (x + y * 3) % 7 == 0 and col != WD[6]:
                    col = WD[3]
            pset(img, x, y, col)

    # Front thickness edge of flat foot (y=27..28)
    for y in (27, 28):
        for x in range(3, 29):
            if x < 10:
                col = WD[4] if y == 27 else WD[3]
            elif x <= 21:
                col = WD[2] if y == 27 else WD[1]
            else:
                col = WD[3] if y == 27 else WD[1]
            pset(img, x, y, col)

    # Two low oak cheeks rising on left (x=3..8) and right (x=23..28) of the flat foot
    # Left low oak cheek (y=12..25)
    hline(img, 5, 7, 12, WD[0])
    for y in range(13, 26):
        x_left = 4 if y < 19 else 3
        pset(img, x_left, y, WD[0])
        pset(img, 8, y, WD[0])
        for x in range(x_left + 1, 8):
            if y in (13, 14):
                # Visible 3/4 top face of left oak cheek
                col = WD[6] if x <= 6 else WD[5]
            else:
                # Front face with vertical oak grain
                if x == x_left + 1:
                    col = WD[5]
                elif x == 7:
                    col = WD[2]
                else:
                    col = WD[4] if (y % 4 != 0) else WD[3]
            pset(img, x, y, col)
    pset(img, 3, 19, WD[0])
    pset(img, 4, 18, WD[0])
    hline(img, 4, 7, 25, WD[2])
    hline(img, 3, 8, 26, WD[1])
    pset(img, 2, 26, WD[0])

    # Right low oak cheek (y=12..25)
    hline(img, 24, 26, 12, WD[0])
    for y in range(13, 26):
        x_right = 27 if y < 19 else 28
        pset(img, 23, y, WD[0])
        pset(img, x_right, y, WD[0])
        for x in range(24, x_right):
            if y in (13, 14):
                # Visible 3/4 top face of right oak cheek
                col = WD[5] if x <= 25 else WD[4]
            else:
                # Front face shaded slightly darker on right
                if x == 24:
                    col = WD[4]
                elif x == 25:
                    col = WD[3] if (y % 4 != 1) else WD[2]
                else:
                    col = WD[2] if x == 26 else WD[1]
            pset(img, x, y, col)
    pset(img, 28, 19, WD[0])
    pset(img, 27, 18, WD[0])
    hline(img, 24, 27, 25, WD[1])
    hline(img, 23, 28, 26, WD[1])
    pset(img, 29, 26, WD[0])

    # Horizontal steel pivot trunnion pins & bearings bridging cheeks and bell waist
    for px in (6, 7, 8, 9):
        pset(img, px, 14, ST[0])
        pset(img, px, 15, ST[5] if px >= 7 else ST[4])
        pset(img, px, 16, ST[1] if px >= 7 else ST[2])
        pset(img, px, 17, ST[0] if px >= 8 else pget(img, px, 17))
    pset(img, 5, 15, ST[0])
    pset(img, 5, 16, ST[0])

    for px in (22, 23, 24, 25):
        pset(img, px, 14, ST[0])
        pset(img, px, 15, ST[4] if px <= 24 else ST[3])
        pset(img, px, 16, ST[1])
        pset(img, px, 17, ST[0] if px <= 23 else pget(img, px, 17))
    pset(img, 26, 15, ST[0])
    pset(img, 26, 16, ST[0])

    # Red strawberry-shaped bell with plump berry upper body & forward-tipped flared mouth
    bell_bounds = {
        5: (11, 20),
        6: (10, 21),
        7: (9, 22),
        8: (9, 22),
        9: (9, 22),
        10: (9, 22),
        11: (9, 22),
        12: (10, 21),
        13: (10, 21),
        14: (10, 21),
        15: (10, 21),
        16: (9, 22),
        17: (8, 23),
        18: (8, 23),
        19: (8, 23),
        20: (8, 23),
        21: (8, 23),
        22: (9, 22),
        23: (11, 20),
    }
    bell_mask = set()
    for y, (x0, x1) in bell_bounds.items():
        for x in range(x0, x1 + 1):
            bell_mask.add((x, y))

    for x, y in bell_mask:
        is_border = any(
            (x + nx, y + ny) not in bell_mask
            for nx, ny in ((1, 0), (-1, 0), (0, 1), (0, -1))
        )
        if is_border:
            pset(img, x, y, R[0])
        else:
            x0, x1 = bell_bounds[y]
            u = (x - x0) / max(1, (x1 - x0))
            if u < 0.24:
                col = R[5] if (8 <= y <= 11 and u > 0.10) else R[4]
            elif u < 0.54:
                col = R[4] if y <= 10 else R[3]
            elif u < 0.78:
                col = R[2]
            else:
                col = R[1]
            pset(img, x, y, col)

    # Forward-tipped flared bell rim highlight arch + hollow mouth cavity
    # Rolled front-upper rim lip catching top-left light across y=17..19
    rim_arch = [
        (9, 19, R[4]), (9, 18, R[5]),
        (10, 18, R[5]), (11, 17, R[5]), (12, 17, R[5]), (13, 17, R[5]), (14, 17, R[5]),
        (15, 17, R[4]), (16, 17, R[4]), (17, 17, R[4]), (18, 17, R[4]),
        (19, 18, R[3]), (20, 18, R[3]), (21, 18, R[3]), (22, 19, R[2]),
        (10, 19, R[4]), (11, 18, R[4]), (12, 18, R[4]), (13, 18, R[4]),
        (14, 18, R[3]), (15, 18, R[3]), (16, 18, R[3]), (17, 18, R[3]), (18, 18, R[3]),
        (19, 19, R[2]), (20, 19, R[2]), (21, 19, R[2]),
    ]
    for rx, ry, rc in rim_arch:
        pset(img, rx, ry, rc)

    # Dark hollow interior mouth of the tipped-forward bell (y=19..22, x=10..21)
    cavity_rows = {
        19: (11, 20),
        20: (10, 21),
        21: (10, 21),
        22: (11, 20),
    }
    for cy, (cx0, cx1) in cavity_rows.items():
        for cx in range(cx0, cx1 + 1):
            if cy == 19:
                pset(img, cx, cy, R[0])
            elif cy == 20:
                pset(img, cx, cy, R[0] if cx < 19 else MP[1])
            elif cy == 21:
                pset(img, cx, cy, MP[1] if cx < 18 else R[1])
            else:
                pset(img, cx, cy, R[2] if cx < 15 else R[1])

    # Gleaming golden brass clapper ball hanging inside the tipped mouth
    pset(img, 15, 19, Y[1])
    pset(img, 16, 19, Y[0])
    for gx, gy, gc in [
        (15, 20, Y[5]), (16, 20, Y[4]),
        (14, 21, Y[4]), (15, 21, Y[5]), (16, 21, Y[3]), (17, 21, Y[2]),
        (15, 22, Y[3]), (16, 22, Y[2]),
    ]:
        pset(img, gx, gy, gc)

    # Staggered golden strawberry seed pips nestled in berry dimples
    seeds = [
        (12, 11, Y[5], R[2]),
        (15, 11, Y[4], R[2]),
        (18, 11, Y[4], R[1]),
        (11, 13, Y[5], R[2]),
        (14, 13, Y[4], R[2]),
        (17, 13, Y[4], R[1]),
        (20, 13, Y[3], R[1]),
        (12, 15, Y[4], R[2]),
        (16, 15, Y[4], R[1]),
        (19, 15, Y[3], R[1]),
    ]
    for sx, sy, sc, dc in seeds:
        pset(img, sx, sy - 1, dc)
        pset(img, sx, sy, sc)

    # Green 5-sepal strawberry leaf cap on top (3/4 top-down calyx plane, y=3..10)
    calyx_mask = set()
    tmp = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    tdraw = ImageDraw.Draw(tmp)
    # Central cap disc + 5 radiating pointed sepals
    tdraw.ellipse([11, 4, 20, 8], fill=(255, 255, 255, 255))
    sepals = [
        [(13, 4), (9, 5), (12, 7)],    # back-left sepal
        [(18, 4), (22, 5), (19, 7)],   # back-right sepal
        [(11, 6), (10, 9), (14, 8)],   # front-left sepal
        [(14, 7), (15, 10), (16, 10), (17, 7)],  # front-center sepal
        [(20, 6), (21, 9), (17, 8)],   # front-right sepal
    ]
    for poly in sepals:
        tdraw.polygon(poly, fill=(255, 255, 255, 255))

    for y in range(3, 11):
        for x in range(8, 24):
            if tmp.getpixel((x, y))[3] > 0:
                calyx_mask.add((x, y))

    # 1px cast shadow of leaf cap tips onto red strawberry dome
    for x, y in calyx_mask:
        if (x, y + 1) not in calyx_mask and (x, y + 1) in bell_mask and y >= 7:
            if pget(img, x, y + 1) != R[0]:
                pset(img, x, y + 1, R[1])

    for x, y in calyx_mask:
        is_border = any(
            (x + nx, y + ny) not in calyx_mask
            for nx, ny in ((1, 0), (-1, 0), (0, 1), (0, -1))
        )
        if is_border:
            pset(img, x, y, F[0])
        else:
            if (x in (15, 16)) and (y == 5):
                col = F[1]
            elif x <= 14 and y <= 7:
                col = F[6] if (x <= 12 and y == 5) else F[5]
            elif x <= 16:
                col = F[4]
            elif x <= 19 and y <= 7:
                col = F[3]
            else:
                col = F[2]
            pset(img, x, y, col)

    # Curled green stem / top bell crown loop rising from calyx center (y=1..5)
    stem_pixels = [
        (15, 1, F[0]), (16, 1, F[0]), (17, 1, F[0]),
        (14, 2, F[0]), (15, 2, F[5]), (16, 2, F[4]), (17, 2, F[0]),
        (14, 3, F[0]), (15, 3, F[5]), (16, 3, F[0]),
        (14, 4, F[0]), (15, 4, F[4]), (16, 4, F[2]), (17, 4, F[0]),
        (15, 5, F[2]), (16, 5, F[1]),
    ]
    for sx, sy, sc in stem_pixels:
        pset(img, sx, sy, sc)

    return img


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image must be RGBA, got {img.mode}")
    w, h = img.size
    px = img.load()
    opaque = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color {(r, g, b)} at ({x}, {y})"
                    )
    if opaque == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    specs = [
        ("fa-garden-globe-thistle-planter", (32, 32), draw_globe_thistle_planter),
        ("fa-garden-bok-choy", (16, 16), draw_bok_choy),
        ("fa-garden-strawberry-bell", (32, 32), draw_strawberry_bell),
    ]

    for sprite_id, expected_size, builder in specs:
        img = builder()
        if img.size != expected_size:
            raise ValueError(
                f"{sprite_id}: expected size {expected_size}, got {img.size}"
            )
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()