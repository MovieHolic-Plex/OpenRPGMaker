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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            px(img, x, y, color)


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_desert_scarab_statue():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    cream = PAL["cream"]
    stone = PAL["stone"]
    pavement = PAL["pavement"]
    wood = PAL["wood"]
    floorwood = PAL["floorwood"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]

    # 1. Soft opaque contact shadow under sandstone plinth
    hline(img, 5, 28, 30, pavement[0])
    px(img, 4, 29, pavement[0])
    px(img, 29, 29, pavement[0])
    vline(img, 30, 26, 29, pavement[0])

    # 2. Sandstone plinth in 3/4 top-down perspective (pale sandstone for maximum contrast with dark bronze beetle)
    # Top plane: y=4..23, x=3..29 with chamfered corners
    hline(img, 5, 17, 4, cream[1])
    hline(img, 18, 27, 4, cream[0])

    px(img, 4, 5, cream[1])
    hline(img, 5, 20, 5, cream[5])
    hline(img, 21, 27, 5, cream[4])
    px(img, 28, 5, cream[0])

    for y in range(6, 23):
        px(img, 3, y, cream[1])
        px(img, 4, y, cream[5] if y < 18 else cream[4])
        hline(img, 5, 27, y, cream[4])
        px(img, 28, y, cream[2])
        px(img, 29, y, cream[0])

    # Top-left warm light zone & subtle carved sandstone border/grain on plinth top
    rect(img, 5, 6, 12, 12, cream[5])
    hline(img, 6, 26, 6, cream[3])
    hline(img, 6, 26, 22, cream[3])
    vline(img, 5, 7, 21, cream[3])
    vline(img, 27, 7, 21, cream[2])
    for gx, gy in [(7, 9), (24, 8), (6, 19), (25, 20), (15, 21)]:
        px(img, gx, gy, cream[3])

    # Front lip of top plane (y=23) and bevel transition (y=24)
    px(img, 3, 23, cream[1])
    px(img, 4, 23, cream[3])
    hline(img, 5, 17, 23, cream[5])
    hline(img, 18, 24, 23, cream[4])
    hline(img, 25, 27, 23, cream[3])
    px(img, 28, 23, cream[1])
    px(img, 29, 23, cream[0])

    px(img, 3, 24, cream[1])
    px(img, 4, 24, cream[2])
    hline(img, 5, 17, 24, cream[2])
    hline(img, 18, 27, 24, cream[1])
    px(img, 28, 24, cream[0])
    px(img, 29, 24, stone[0])

    # Plinth front vertical face (y=25..29) showing depth and carved stone panel detail
    for y in range(25, 28):
        px(img, 3, y, cream[1])
        px(img, 4, y, cream[3] if y == 25 else cream[2])
        px(img, 28, y, cream[0])
        px(img, 29, y, stone[0])

    hline(img, 5, 18, 25, cream[3])
    hline(img, 19, 27, 25, cream[2])

    # Sunken carved frieze on front face (y=26..27)
    px(img, 5, 26, cream[3])
    px(img, 6, 26, cream[2])
    hline(img, 7, 25, 26, cream[1])
    px(img, 26, 26, cream[1])
    px(img, 27, 26, cream[0])

    px(img, 5, 27, cream[2])
    px(img, 6, 27, cream[2])
    hline(img, 7, 20, 27, cream[2])
    hline(img, 21, 25, 27, cream[1])
    for hx in (9, 13, 16, 19, 23):
        px(img, hx, 27, cream[0])
    for hx in (10, 16, 20):
        px(img, hx, 27, cream[3])
    px(img, 26, 27, cream[1])
    px(img, 27, 27, cream[0])

    # Lower plinth base molding (y=28..29)
    px(img, 4, 28, cream[0])
    hline(img, 5, 17, 28, cream[1])
    hline(img, 18, 27, 28, cream[0])
    px(img, 28, 28, stone[0])

    hline(img, 5, 27, 29, stone[0])

    # 3. Cast shadows of scarab beetle, legs, and sun ball onto the pale sandstone top
    hline(img, 14, 20, 9, cream[2])
    px(img, 21, 8, cream[2])
    rect(img, 13, 22, 22, 23, cream[2])
    vline(img, 23, 16, 21, cream[2])
    px(img, 15, 23, cream[1])
    px(img, 17, 23, cream[1])
    px(img, 19, 23, cream[1])

    # 4. Gold sun disk / ball held above head (centered at x=16, y=4, spanning x=12..20, y=0..8)
    sun_rows = [
        (0, 14, 18),
        (1, 13, 19),
        (2, 12, 20),
        (3, 12, 20),
        (4, 12, 20),
        (5, 12, 20),
        (6, 12, 20),
        (7, 13, 19),
        (8, 14, 18),
    ]
    for sy, x1, x2 in sun_rows:
        for sx in range(x1, x2 + 1):
            is_edge = (
                sy == 0
                or sy == 8
                or sx == x1
                or sx == x2
                or (sy in (1, 7) and sx in (x1, x2))
            )
            if is_edge:
                if sx + sy <= 17:
                    px(img, sx, sy, yellow[1])
                else:
                    px(img, sx, sy, yellow[0])
            else:
                dist_tl = math.hypot(sx - 14.3, sy - 2.6)
                if dist_tl < 1.3:
                    px(img, sx, sy, cream[6])
                elif dist_tl < 2.4:
                    px(img, sx, sy, yellow[5])
                elif dist_tl < 3.8:
                    px(img, sx, sy, yellow[4])
                elif dist_tl < 5.0:
                    px(img, sx, sy, yellow[3])
                elif sx + sy < 23:
                    px(img, sx, sy, orange[3])
                else:
                    px(img, sx, sy, yellow[2])
    # Extra lower-right interior crescent shading on sun ball for 3D volume
    px(img, 18, 6, yellow[1])
    px(img, 19, 5, yellow[1])
    px(img, 17, 7, yellow[1])
    px(img, 18, 7, yellow[1])

    # 5. Six thin articulated bronze legs clearly separated on the pale sandstone plinth
    # Forelegs (bracing the gold sun disk above head)
    left_foreleg = [
        (10, 12, wood[0]),
        (9, 11, floorwood[2]),
        (8, 10, wood[0]),
        (8, 9, floorwood[3]),
        (8, 8, floorwood[3]),
        (9, 7, wood[1]),
        (10, 6, floorwood[2]),
        (11, 5, wood[0]),
    ]
    right_foreleg = [
        (22, 12, wood[0]),
        (23, 11, floorwood[1]),
        (24, 10, wood[0]),
        (24, 9, floorwood[2]),
        (24, 8, wood[1]),
        (23, 7, wood[0]),
        (22, 6, floorwood[1]),
        (21, 5, wood[0]),
    ]
    # Middle legs (splayed outward left & right)
    left_midleg = [
        (9, 15, floorwood[2]),
        (8, 15, floorwood[3]),
        (7, 15, wood[1]),
        (6, 16, wood[0]),
        (5, 17, wood[1]),
        (5, 18, wood[0]),
    ]
    right_midleg = [
        (23, 15, floorwood[1]),
        (24, 15, floorwood[2]),
        (25, 15, wood[1]),
        (26, 16, wood[0]),
        (27, 17, wood[0]),
        (27, 18, wood[0]),
    ]
    # Hind legs (angled backward-outward)
    left_hindleg = [
        (9, 19, floorwood[2]),
        (8, 20, floorwood[2]),
        (7, 21, wood[1]),
        (7, 22, wood[0]),
        (6, 23, wood[0]),
    ]
    right_hindleg = [
        (23, 19, floorwood[1]),
        (24, 20, wood[1]),
        (25, 21, wood[0]),
        (25, 22, wood[0]),
        (26, 23, wood[0]),
    ]

    for leg in (left_foreleg, right_foreleg, left_midleg, right_midleg, left_hindleg, right_hindleg):
        for lx, ly, col in leg:
            # Tiny subtle leg contact shadow 1px below where sandstone shows
            if img.getpixel((lx, ly + 1)) in (cream[4], cream[5]):
                px(img, lx, ly + 1, cream[3])
        for lx, ly, col in leg:
            px(img, lx, ly, col)

    # 6. Small bronze scarab head (x=14..18, y=10..11) + two short curved horns (y=8..9)
    # Left & right short horns pinching toward the sun disk with sandstone gap between them
    px(img, 14, 8, wood[0])
    px(img, 14, 9, floorwood[3])
    px(img, 18, 8, wood[0])
    px(img, 18, 9, floorwood[2])

    # Head plate
    px(img, 14, 10, wood[0])
    px(img, 15, 10, floorwood[4])
    px(img, 16, 10, floorwood[3])
    px(img, 17, 10, floorwood[2])
    px(img, 18, 10, wood[0])

    px(img, 13, 11, wood[0])
    px(img, 14, 11, floorwood[3])
    px(img, 15, 11, floorwood[4])
    px(img, 16, 11, floorwood[3])
    px(img, 17, 11, floorwood[1])
    px(img, 18, 11, floorwood[1])
    px(img, 19, 11, wood[0])

    # Neck suture
    hline(img, 14, 18, 12, wood[0])

    # 7. Pronotum / Thorax shield (x=11..21, y=12..14)
    px(img, 12, 12, wood[0])
    px(img, 13, 12, floorwood[4])
    px(img, 19, 12, floorwood[2])
    px(img, 20, 12, wood[0])

    for ty in (13, 14):
        px(img, 11, ty, wood[0])
        px(img, 12, ty, floorwood[3] if ty == 14 else floorwood[4])
        px(img, 13, ty, floorwood[5])
        px(img, 14, ty, floorwood[5] if ty == 13 else floorwood[4])
        px(img, 15, ty, floorwood[4])
        px(img, 16, ty, floorwood[3])
        px(img, 17, ty, floorwood[3] if ty == 13 else floorwood[2])
        px(img, 18, ty, floorwood[2])
        px(img, 19, ty, floorwood[1])
        px(img, 20, ty, wood[2])
        px(img, 21, ty, wood[0])

    # Distinct dark transverse groove separating pronotum from the two wing cases
    hline(img, 11, 21, 15, wood[0])

    # 8. Oval abdomen split by center line (x=16) into two rounded bronze wing cases (elytra, y=16..23)
    elytra_bounds = {
        16: (10, 22),
        17: (10, 22),
        18: (10, 22),
        19: (10, 22),
        20: (10, 22),
        21: (11, 21),
        22: (12, 20),
        23: (14, 18),
    }
    for ey, (x1, x2) in elytra_bounds.items():
        if ey == 23:
            hline(img, x1, x2, ey, wood[0])
            continue
        for ex in range(x1, x2 + 1):
            if ex == x1 or ex == x2:
                px(img, ex, ey, wood[0])
            elif ex == 16:
                # Crisp center line splitting oval body into two wing cases
                px(img, ex, ey, wood[0])
            elif ex < 16:
                # Left wing case (lit from top-left)
                if ey == 22 and ex in (12, 13, 14, 15):
                    px(img, ex, ey, floorwood[1] if ex >= 14 else wood[2])
                elif ex in (12, 13) and ey in (16, 17, 18):
                    px(img, ex, ey, floorwood[5])
                elif ex in (11, 14) and ey in (16, 17, 18, 19):
                    px(img, ex, ey, floorwood[4])
                elif ex in (12, 13) and ey in (19, 20):
                    px(img, ex, ey, floorwood[4])
                elif ex == 15 and ey <= 19:
                    px(img, ex, ey, floorwood[3])
                else:
                    px(img, ex, ey, floorwood[2])
            else:
                # Right wing case (convex catch-light near center seam, shaded toward right/bottom)
                if ey == 22:
                    px(img, ex, ey, wood[1])
                elif ex in (17, 18) and ey in (16, 17, 18):
                    px(img, ex, ey, floorwood[4] if ex == 17 and ey <= 17 else floorwood[3])
                elif ex in (17, 18) and ey in (19, 20):
                    px(img, ex, ey, floorwood[2])
                elif ex == 19 and ey <= 19:
                    px(img, ex, ey, floorwood[2])
                elif ex == 20 and ey <= 18:
                    px(img, ex, ey, floorwood[1])
                else:
                    px(img, ex, ey, wood[2] if ey <= 19 else wood[1])

    # Pinpoint metallic bronze specular highlight on left wing case & pronotum
    px(img, 12, 17, cream[5])
    px(img, 13, 13, cream[5])

    return img


def draw_fig_cake_stack():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    foliage = PAL["foliage"]
    moss = PAL["moss"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    cha = PAL["cha"]
    floorwood = PAL["floorwood"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    ink = PAL["ink"]
    rooftile = PAL["rooftile"]
    pink = PAL["pink"]

    # 1. Soft contact shadow beneath the palm leaf platter (opaque dark pixels only)
    hline(img, 5, 26, 15, ink[0])
    hline(img, 3, 28, 14, foliage[0])

    # 2. Green pleated palm leaf resting in 3/4 view across the 32x16 canvas
    leaf_rows = {
        4: (16, 25),
        5: (3, 28),
        6: (2, 29),
        7: (1, 30),
        8: (1, 29),   # Split palm frond notch on right
        9: (1, 30),
        10: (2, 30),
        11: (2, 28),  # Split palm frond notch on right
        12: (2, 29),
        13: (3, 28),
    }
    for ly, (x1, x2) in leaf_rows.items():
        for lx in range(x1, x2 + 1):
            is_border = (
                ly == 4
                or ly == 13
                or lx == x1
                or lx == x2
                or (ly == 5 and lx < 16)
            )
            if is_border:
                px(img, lx, ly, foliage[1] if (lx + ly < 18 and ly < 12) else foliage[0])
            else:
                # Diagonal pleated palm frond ribs lit from top-left
                rib = (lx + ly) % 4
                if lx < 10 and ly < 9:
                    col = foliage[5] if rib in (0, 1) else foliage[4]
                elif rib == 0:
                    col = foliage[5]
                elif rib in (1, 2):
                    col = foliage[4]
                else:
                    col = foliage[3]
                if ly >= 12 or lx >= 27:
                    col = foliage[2] if rib == 3 else foliage[3]
                px(img, lx, ly, col)

    # Central palm leaf midrib accent on exposed leaf areas + woody petiole stem at left (x=1..2, y=8..9)
    px(img, 1, 8, foliage[1])
    px(img, 1, 9, foliage[0])
    px(img, 2, 8, foliage[5])
    px(img, 17, 9, foliage[5])
    px(img, 18, 9, foliage[5])
    px(img, 28, 9, foliage[4])
    px(img, 29, 9, foliage[5])

    # Cast shadows on leaf under the cake stack and the two halved figs
    hline(img, 4, 17, 13, foliage[1])
    hline(img, 5, 16, 14, foliage[0])
    px(img, 17, 11, foliage[1])
    px(img, 17, 12, foliage[1])
    hline(img, 19, 28, 13, foliage[1])
    hline(img, 23, 27, 14, foliage[0])

    # 3. Stack of THREE round dark brown pressed fig cakes (x=3..16, y=0..14)
    # Cylindrical front arc offset so each round cake curves convincingly in 3/4 view
    def arc(x):
        if x in (4, 15):
            return 0
        if x in (5, 6, 13, 14):
            return 1
        return 2  # x in 7..12

    # Side vertical outlines of the 3-cake stack
    vline(img, 3, 2, 12, darkwood[0])
    vline(img, 16, 2, 12, darkwood[0])

    for x in range(4, 16):
        dy = arc(x)

        # Shade gradient across cylinder front from left light to right shadow
        if x <= 6:
            rim_col = wood[5]
            wall_col = wood[3]
        elif x <= 10:
            rim_col = wood[4]
            wall_col = wood[2]
        elif x <= 13:
            rim_col = wood[3]
            wall_col = wood[1]
        else:
            rim_col = wood[2]
            wall_col = darkwood[2]

        # --- CAKE 1 (Bottom cake) ---
        px(img, x, 10 + dy, rim_col)
        px(img, x, 11 + dy, wall_col)
        px(img, x, 12 + dy, darkwood[0])  # Bottom outline of Cake 1

        # Dark separation crease between Cake 1 and Cake 2
        px(img, x, 9 + dy, darkwood[0])

        # --- CAKE 2 (Middle cake) ---
        px(img, x, 7 + dy, rim_col)
        px(img, x, 8 + dy, wall_col)

        # Dark separation crease between Cake 2 and Cake 3
        px(img, x, 6 + dy, darkwood[0])

        # --- CAKE 3 (Top cake front wall) ---
        px(img, x, 4 + dy, rim_col)
        px(img, x, 5 + dy, wall_col)

    # Top oval plane of Cake 3 (y=0..5, x=4..15)
    hline(img, 7, 12, 0, darkwood[0])
    px(img, 5, 1, darkwood[0])
    px(img, 6, 1, darkwood[0])
    px(img, 13, 1, darkwood[0])
    px(img, 14, 1, darkwood[0])
    px(img, 4, 2, wood[0])
    px(img, 15, 2, darkwood[0])

    top_plane_spans = [
        (1, 7, 12),
        (2, 5, 14),
        (3, 4, 15),
        (4, 5, 14),
        (5, 7, 12),
    ]
    for ty, tx1, tx2 in top_plane_spans:
        for tx in range(tx1, tx2 + 1):
            if tx + ty <= 9:
                px(img, tx, ty, cha[5])
            elif tx <= 10 and ty <= 3:
                px(img, tx, ty, wood[5])
            elif tx <= 12:
                px(img, tx, ty, wood[4])
            else:
                px(img, tx, ty, wood[3])

    # Wedge cut from front-right of Top Cake (x=11..14, y=3..6) exposing pale seed-speckled interior face
    # Left interior cut wall (x=11..12, y=3..6)
    px(img, 10, 3, wood[2])
    px(img, 10, 4, wood[1])
    px(img, 10, 5, darkwood[1])

    px(img, 11, 3, cream[4])
    px(img, 11, 4, orange[3])   # Speckled fig seed inside cut face
    px(img, 11, 5, cream[3])
    px(img, 11, 6, cream[3])

    px(img, 12, 3, cream[5])
    px(img, 12, 4, cream[4])
    px(img, 12, 5, cream[6])    # Pale seed highlight inside cut face
    px(img, 12, 6, wood[3])     # Top of Cake 2 visible in notch floor

    # Right interior cut wall catching top-left light (x=13..14, y=3..5)
    px(img, 13, 3, cream[5])
    px(img, 13, 4, floorwood[3])  # Seed speckle inside cut face
    px(img, 13, 5, cream[4])
    px(img, 13, 6, wood[2])       # Top of Cake 2 visible in notch floor

    px(img, 14, 3, cream[4])
    px(img, 14, 4, cream[5])
    px(img, 14, 5, wood[2])

    # Tiny pale seeds clearly visible across ALL THREE dark brown fig cakes
    # Top cake seeds (top surface & front wall)
    px(img, 8, 1, cream[5])
    px(img, 6, 2, cream[5])
    px(img, 9, 3, cream[4])
    px(img, 6, 4, yellow[4])
    px(img, 8, 6, cream[5])
    px(img, 5, 5, cream[4])

    # Middle cake seeds
    px(img, 5, 8, cream[5])
    px(img, 8, 9, cream[5])
    px(img, 10, 10, cream[4])
    px(img, 13, 8, cream[4])

    # Bottom cake seeds
    px(img, 6, 11, cream[5])
    px(img, 8, 13, cream[5])
    px(img, 11, 12, yellow[4])
    px(img, 14, 11, cream[4])

    # 4. TWO halved purple figs beside the stack showing their bright pink insides & tiny seeds
    # --- Halved Fig 1 (upper-mid right, x=18..24, y=2..8) ---
    # Stem & dark purple outer skin
    px(img, 21, 2, moss[3])
    px(img, 20, 2, rooftile[0])
    px(img, 22, 2, ink[0])

    px(img, 19, 3, rooftile[1])
    hline(img, 20, 22, 3, pink[5])
    px(img, 23, 3, ink[0])

    px(img, 18, 4, rooftile[1])
    px(img, 19, 4, pink[4])
    px(img, 20, 4, pink[3])
    px(img, 21, 4, cream[5])  # Seed
    px(img, 22, 4, pink[3])
    px(img, 23, 4, pink[4])
    px(img, 24, 4, ink[0])

    px(img, 18, 5, pink[1])
    px(img, 19, 5, pink[3])
    px(img, 20, 5, yellow[5])  # Seed
    px(img, 21, 5, pink[2])    # Rosy jammy core
    px(img, 22, 5, cream[5])   # Seed
    px(img, 23, 5, pink[3])
    px(img, 24, 5, rooftile[0])

    px(img, 18, 6, rooftile[0])
    px(img, 19, 6, pink[4])
    hline(img, 20, 22, 6, pink[3])
    px(img, 23, 6, rooftile[1])
    px(img, 24, 6, ink[0])

    # 3/4 purple skin lower front bowl of Fig 1
    px(img, 19, 7, rooftile[1])
    px(img, 20, 7, pink[1])
    px(img, 21, 7, pink[1])
    px(img, 22, 7, rooftile[1])
    px(img, 23, 7, ink[0])
    hline(img, 20, 22, 8, ink[0])

    # --- Halved Fig 2 (lower-right, x=22..29, y=7..13) ---
    hline(img, 24, 27, 7, rooftile[0])
    px(img, 28, 7, rooftile[1])
    px(img, 29, 7, moss[3])  # Tiny fig stem tip

    px(img, 23, 8, rooftile[1])
    px(img, 24, 8, pink[5])
    px(img, 25, 8, pink[5])
    px(img, 26, 8, pink[4])
    px(img, 27, 8, pink[4])
    px(img, 28, 8, rooftile[1])
    px(img, 29, 8, ink[0])

    px(img, 22, 9, rooftile[1])
    px(img, 23, 9, pink[4])
    px(img, 24, 9, cream[5])   # Seed
    px(img, 25, 9, pink[3])
    px(img, 26, 9, pink[2])    # Rosy jammy core
    px(img, 27, 9, cream[5])   # Seed
    px(img, 28, 9, pink[3])
    px(img, 29, 9, ink[0])

    px(img, 22, 10, pink[1])
    px(img, 23, 10, pink[3])
    px(img, 24, 10, pink[2])
    px(img, 25, 10, yellow[5])  # Seed
    px(img, 26, 10, pink[3])
    px(img, 27, 10, pink[4])
    px(img, 28, 10, rooftile[0])

    px(img, 22, 11, rooftile[0])
    px(img, 23, 11, pink[4])
    hline(img, 24, 26, 11, pink[3])
    px(img, 27, 11, rooftile[1])
    px(img, 28, 11, ink[0])

    # 3/4 purple skin lower front bowl of Fig 2
    px(img, 23, 12, rooftile[1])
    px(img, 24, 12, pink[1])
    px(img, 25, 12, pink[1])
    px(img, 26, 12, rooftile[1])
    px(img, 27, 12, ink[0])
    hline(img, 24, 26, 13, ink[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-desert-scarab-statue", (32, 32), draw_desert_scarab_statue()),
        ("fa-fig-cake-stack", (32, 16), draw_fig_cake_stack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()