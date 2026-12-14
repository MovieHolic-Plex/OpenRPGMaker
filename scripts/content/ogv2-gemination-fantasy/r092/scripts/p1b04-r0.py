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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def hline(img, x0, x1, y, rgba):
    for x in range(x0, x1 + 1):
        put(img, x, y, rgba)


def vline(img, x, y0, y1, rgba):
    for y in range(y0, y1 + 1):
        put(img, x, y, rgba)


def rect(img, x0, y0, x1, y1, rgba):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=rgba)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color {(r, g, b)} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_shell_back_shelf():
    """fa-library-shell-back-shelf: 32x48 px.
    Walnut bookcase with a scallop-shell back rising above two straight shelves,
    with three thick blue folios filling the lower opening.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    blue = PAL["blue"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]

    # Ground contact shadow (top-left light -> shifted 1px right/bottom)
    hline(img, 3, 29, 46, ink[0])
    put(img, 3, 46, ink[1])
    put(img, 30, 45, ink[0])
    hline(img, 7, 24, 45, ink[0])

    # 1. Scallop-shell back rising at the rear edge (x: 4..27, y: 1..12)
    # 7-lobed scalloped profile symmetric around x = 15.5
    half_profile = [8, 6, 7, 4, 3, 5, 2, 2, 2, 3, 1, 1]
    shell_top = {}
    for i in range(12):
        shell_top[4 + i] = half_profile[i]
        shell_top[27 - i] = half_profile[i]

    notches = {6, 9, 13, 18, 22, 25}
    # Groove angles from shell hub (15.5, 12.8) toward the 6 scallop notches
    notch_coords = [(6, 7), (9, 5), (13, 3), (18, 3), (22, 5), (25, 7)]
    groove_angles = sorted(
        math.atan2(12.8 - ny, nx - 15.5) for nx, ny in notch_coords
    )

    for x in range(4, 28):
        ty = shell_top[x]
        if x in (4, 27):
            vline(img, x, ty, 12, wood[0])
            continue

        # Top outline of scallop arch
        put(img, x, ty, wood[0])

        # 3/4 top thickness bevel of the carved walnut shell crest (2px thick)
        if x <= 16:
            c_top1 = wood[5] if x in notches else wood[6]
            c_top2 = wood[4] if x in notches else wood[5]
            c_rim = wood[2]
        else:
            c_top1 = wood[3] if x in notches else wood[4]
            c_top2 = wood[2] if x in notches else wood[3]
            c_rim = wood[1]

        if ty + 1 <= 12:
            put(img, x, ty + 1, c_top1)
        if ty + 2 <= 12:
            put(img, x, ty + 2, c_top2)
        if ty + 3 <= 12:
            put(img, x, ty + 3, c_rim)

        # Carved fluted front face of the scallop shell
        for y in range(ty + 4, 13):
            theta = math.atan2(12.8 - y, x - 15.5)
            min_diff = min(abs(theta - ga) for ga in groove_angles)
            if min_diff < 0.085:
                col = dwood[2] if x <= 16 else dwood[1]
            else:
                # Determine which lobe sector we are in and shade convex rib
                sector = 0
                for ga in groove_angles:
                    if theta > ga:
                        sector += 1
                # High angle is left side of rib, low angle is right side of rib
                hi_a = math.pi if sector == len(groove_angles) else groove_angles[sector]
                lo_a = 0.0 if sector == 0 else groove_angles[sector - 1]
                frac = (theta - lo_a) / max(0.01, (hi_a - lo_a))
                # frac near 1.0 -> left side of rib (lit); near 0.0 -> right side (shaded)
                if x <= 16:
                    col = wood[5] if frac > 0.52 else wood[3]
                else:
                    col = wood[4] if frac > 0.55 else wood[2]
            put(img, x, y, col)

    # Central half-round shell hinge/boss at base of scallop fan (x: 13..18, y: 11..12)
    hline(img, 14, 17, 10, wood[1])
    put(img, 13, 11, wood[1])
    put(img, 14, 11, wood[5])
    put(img, 15, 11, wood[6])
    put(img, 16, 11, wood[4])
    put(img, 17, 11, wood[3])
    put(img, 18, 11, wood[1])
    put(img, 13, 12, wood[1])
    put(img, 14, 12, wood[4])
    put(img, 15, 12, wood[5])
    put(img, 16, 12, wood[3])
    put(img, 17, 12, wood[2])
    put(img, 18, 12, wood[1])

    # 2. Deep 3/4 Horizontal Top Plane of the Walnut Bookcase (y: 12..20, x: 2..29)
    put(img, 2, 12, wood[0])
    put(img, 3, 12, wood[0])
    put(img, 28, 12, wood[0])
    put(img, 29, 12, wood[0])

    # Back seam shadow where shell crest meets horizontal top board
    put(img, 2, 13, wood[0])
    put(img, 3, 13, wood[4])
    hline(img, 4, 16, 13, wood[2])
    hline(img, 17, 27, 13, wood[1])
    put(img, 28, 13, wood[3])
    put(img, 29, 13, wood[0])

    for y in range(14, 20):
        put(img, 2, y, wood[0])
        put(img, 29, y, wood[0])
        for x in range(3, 29):
            if x + (19 - y) < 16:
                c = wood[5]
            elif x < 23:
                c = wood[4]
            else:
                c = wood[3]
            put(img, x, y, c)

    # Subtle walnut woodgrain lines on top surface
    hline(img, 5, 13, 15, wood[5])
    hline(img, 15, 22, 15, wood[3])
    hline(img, 7, 17, 17, wood[5])
    hline(img, 19, 26, 18, wood[2])
    hline(img, 4, 12, 19, wood[6])

    # 3. Straight Top Shelf / Molded Cornice Front Edge (y: 20..23, x: 1..30)
    put(img, 1, 20, wood[0])
    hline(img, 2, 19, 20, wood[6])
    hline(img, 20, 25, 20, wood[5])
    hline(img, 26, 29, 20, wood[4])
    put(img, 30, 20, wood[0])

    put(img, 1, 21, wood[0])
    hline(img, 2, 18, 21, wood[4])
    hline(img, 19, 26, 21, wood[3])
    hline(img, 27, 29, 21, wood[2])
    put(img, 30, 21, wood[0])

    put(img, 2, 22, wood[0])
    hline(img, 3, 18, 22, wood[2])
    hline(img, 19, 28, 22, wood[1])
    put(img, 29, 22, wood[0])

    put(img, 2, 23, wood[0])
    hline(img, 3, 5, 23, wood[3])
    hline(img, 6, 25, 23, dwood[0])
    hline(img, 26, 28, 23, wood[2])
    put(img, 29, 23, wood[0])

    # 4. Left & Right Walnut Stiles (y: 24..41)
    for y in range(24, 42):
        # Left upright (x: 2..5)
        put(img, 2, y, wood[0])
        put(img, 3, y, wood[5] if y % 7 != 0 else wood[4])
        put(img, 4, y, wood[4] if y % 5 != 2 else wood[3])
        put(img, 5, y, wood[1])
        # Right upright (x: 26..29)
        put(img, 26, y, wood[3])
        put(img, 27, y, wood[3] if y % 6 != 1 else wood[2])
        put(img, 28, y, wood[2])
        put(img, 29, y, wood[0])

    # 5. Upper Compartment & First Interior Straight Shelf (y: 24..31)
    # Recessed walnut tongue-and-groove back panel (y: 24..27, x: 6..25)
    for y in range(24, 28):
        for x in range(6, 26):
            if y == 24 or x in (6, 7):
                c = dwood[1]
            elif x in (11, 16, 21):
                c = dwood[1]
            elif x < 18:
                c = dwood[3]
            else:
                c = dwood[2]
            put(img, x, y, c)

    # 3/4 visible top surface of the upper-middle straight shelf (y: 28..29, x: 6..25)
    hline(img, 6, 7, 28, wood[1])
    hline(img, 8, 19, 28, wood[3])
    hline(img, 20, 25, 28, wood[2])

    put(img, 6, 29, wood[2])
    hline(img, 7, 18, 29, wood[5])
    hline(img, 19, 23, 29, wood[4])
    hline(img, 24, 25, 29, wood[3])

    # Straight shelf front board (y: 30..31, x: 5..26)
    hline(img, 5, 17, 30, wood[5])
    hline(img, 18, 24, 30, wood[4])
    hline(img, 25, 26, 30, wood[3])

    hline(img, 5, 17, 31, wood[2])
    hline(img, 18, 26, 31, wood[1])

    # 6. Lower Opening Filled with Three Thick Blue Folios (x: 6..25, y: 32..41)
    # Folio 1: x 6..12 (7px), Folio 2: x 13..18 (6px), Folio 3: x 19..25 (7px)
    # y = 32: recessed top page blocks & folio cover corners under shelf overhang
    folio1_top = [dwood[0], blue[1], cream[3], cream[4], cream[3], blue[1], dwood[0]]
    folio2_top = [blue[1], cream[4], cream[5], cream[4], blue[2], blue[0]]
    folio3_top = [dwood[0], blue[1], cream[2], cream[3], cream[2], blue[1], dwood[0]]
    for i, c in enumerate(folio1_top):
        put(img, 6 + i, 32, c)
    for i, c in enumerate(folio2_top):
        put(img, 13 + i, 32, c)
    for i, c in enumerate(folio3_top):
        put(img, 19 + i, 32, c)

    folio1_row = [blue[0], blue[2], blue[4], blue[5], blue[3], blue[2], blue[0]]
    folio2_row = [blue[0], blue[3], blue[5], blue[4], blue[2], blue[0]]
    folio3_row = [blue[0], blue[2], blue[4], blue[3], blue[2], blue[1], blue[0]]

    for y in range(33, 42):
        for i, c in enumerate(folio1_row):
            col = blue[1] if (y in (33, 41) and c != blue[0]) else c
            if y == 33 and i in (2, 3):
                col = blue[3]
            put(img, 6 + i, y, col)
        for i, c in enumerate(folio2_row):
            col = blue[1] if (y == 41 and c != blue[0]) else c
            put(img, 13 + i, y, col)
        for i, c in enumerate(folio3_row):
            col = blue[1] if (y in (33, 41) and c != blue[0]) else c
            if y == 33 and i in (2, 3):
                col = blue[3]
            put(img, 19 + i, y, col)

    # Raised brass/gold tooled binding ribs & rib shadows on the three blue folios
    for ry in (35, 39):
        put(img, 8, ry, yellow[3])
        put(img, 9, ry, yellow[4])
        put(img, 10, ry, yellow[2])
        hline(img, 8, 10, ry + 1, blue[1])

        put(img, 21, ry, yellow[3])
        put(img, 22, ry, yellow[4])
        put(img, 23, ry, yellow[2])
        hline(img, 21, 23, ry + 1, blue[1])

    for ry in (34, 38):
        put(img, 14, ry, yellow[3])
        put(img, 15, ry, yellow[4])
        put(img, 16, ry, yellow[2])
        hline(img, 14, 16, ry + 1, blue[1])

    # 7. Straight Bottom Shelf & Molded Plinth Base (y: 42..45, x: 1..30)
    put(img, 1, 42, wood[0])
    hline(img, 2, 18, 42, wood[5])
    hline(img, 19, 25, 42, wood[4])
    hline(img, 26, 29, 42, wood[3])
    put(img, 30, 42, wood[0])

    put(img, 1, 43, wood[0])
    hline(img, 2, 17, 43, wood[3])
    hline(img, 18, 25, 43, wood[2])
    hline(img, 26, 29, 43, wood[1])
    put(img, 30, 43, wood[0])

    # Bracket feet and sculpted bottom apron (y: 44..45)
    left_foot = [wood[0], wood[4], wood[3], wood[3], wood[2], wood[0]]
    right_foot = [wood[0], wood[3], wood[2], wood[2], wood[1], wood[0]]
    for i, c in enumerate(left_foot):
        put(img, 2 + i, 44, c)
    hline(img, 8, 23, 44, wood[0])
    for i, c in enumerate(right_foot):
        put(img, 24 + i, 44, c)

    hline(img, 2, 6, 45, wood[0])
    hline(img, 25, 29, 45, wood[0])

    return img


def draw_acorn_bookends():
    """fa-library-acorn-bookends: 32x16 px.
    Two squat brass acorns on a shared oak base brace three upright cream books,
    their wide dark caps jutting past the outer covers.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    cedar = PAL["cedar"]
    dwood = PAL["darkwood"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    ink = PAL["ink"]

    # Ground contact shadow
    hline(img, 3, 29, 15, ink[0])
    put(img, 3, 15, ink[1])
    put(img, 30, 14, ink[0])

    # 1. Shared Oak Base (x: 2..29, top plane y: 10..12, front face y: 13..14)
    hline(img, 3, 28, 10, cedar[0])
    for y in (11, 12):
        put(img, 2, y, cedar[0])
        hline(img, 3, 15, y, cedar[5] if y == 12 else cedar[4])
        hline(img, 16, 24, y, cedar[4] if y == 12 else cedar[3])
        hline(img, 25, 28, y, cedar[3])
        put(img, 29, y, cedar[0])

    # Oak plank front thickness with grain
    put(img, 2, 13, cedar[0])
    hline(img, 3, 12, 13, cedar[4])
    hline(img, 13, 22, 13, cedar[3])
    hline(img, 23, 28, 13, cedar[2])
    put(img, 8, 13, cedar[3])
    put(img, 18, 13, cedar[2])
    put(img, 29, 13, cedar[0])
    hline(img, 2, 29, 14, cedar[0])

    # 2. Three Upright Cream Books in center (x: 10..21 -> 4px each: 10..13, 14..17, 18..21)
    # Book 1 (left: x 10..13, y 2..12)
    hline(img, 10, 13, 2, cream[0])
    for y in (3, 4):
        put(img, 10, y, cream[0])
        put(img, 11, y, cream[6])
        put(img, 12, y, cream[5])
        put(img, 13, y, cream[1])
    put(img, 10, 5, cream[1])
    put(img, 11, 5, cream[6])
    put(img, 12, 5, cream[6])
    put(img, 13, 5, cream[0])
    for y in range(6, 12):
        put(img, 10, y, cream[1])
        put(img, 11, y, cream[5] if y not in (7, 10) else cream[3])
        put(img, 12, y, cream[4] if y not in (7, 10) else cream[2])
        put(img, 13, y, cream[0])
    hline(img, 10, 13, 12, cream[0])

    # Book 2 (middle: x 14..17, y 1..12, 1px taller for crisp 1x separation)
    hline(img, 14, 17, 1, cream[0])
    for y in (2, 3):
        put(img, 14, y, cream[5])
        put(img, 15, y, cream[6])
        put(img, 16, y, cream[5])
        put(img, 17, y, cream[0])
    put(img, 14, 4, cream[6])
    put(img, 15, 4, cream[6])
    put(img, 16, 4, cream[5])
    put(img, 17, 4, cream[0])
    for y in range(5, 12):
        put(img, 14, y, cream[5] if y not in (6, 9) else cream[3])
        put(img, 15, y, cream[6] if y not in (6, 9) else cream[3])
        put(img, 16, y, cream[4] if y not in (6, 9) else cream[2])
        put(img, 17, y, cream[0])
    hline(img, 14, 17, 12, cream[0])

    # Book 3 (right: x 18..21, y 2..12)
    hline(img, 18, 21, 2, cream[0])
    for y in (3, 4):
        put(img, 18, y, cream[5])
        put(img, 19, y, cream[6])
        put(img, 20, y, cream[4])
        put(img, 21, y, cream[0])
    put(img, 18, 5, cream[5])
    put(img, 19, 5, cream[5])
    put(img, 20, 5, cream[4])
    put(img, 21, 5, cream[0])
    for y in range(6, 12):
        put(img, 18, y, cream[5] if y not in (7, 10) else cream[3])
        put(img, 19, y, cream[4] if y not in (7, 10) else cream[2])
        put(img, 20, y, cream[3] if y not in (7, 10) else cream[1])
        put(img, 21, y, cream[0])
    hline(img, 18, 21, 12, cream[0])

    # 3. Squat Brass Acorn Bodies Bracing Outer Covers (left: x 3..9, right: x 22..28, y 7..12)
    brass_rows_left = {
        8: [yellow[0], yellow[2], yellow[4], yellow[3], yellow[2], yellow[1], yellow[0]],
        9: [yellow[0], yellow[5], yellow[5], yellow[4], yellow[3], yellow[2], yellow[0]],
        10: [yellow[0], yellow[4], yellow[4], yellow[3], yellow[2], yellow[1], yellow[0]],
        11: [yellow[0], yellow[2], yellow[3], yellow[2], yellow[1], yellow[0], cedar[4]],
    }
    for y, row in brass_rows_left.items():
        for i, c in enumerate(row):
            if y == 11 and i == 6:
                put(img, 3 + i, y, yellow[0])
            else:
                put(img, 3 + i, y, c)
    # Rounded squat bottom of left brass acorn on oak base
    put(img, 4, 12, yellow[0])
    put(img, 5, 12, yellow[0])
    put(img, 6, 12, yellow[0])
    put(img, 7, 12, yellow[0])
    put(img, 8, 12, yellow[0])

    brass_rows_right = {
        8: [yellow[0], yellow[2], yellow[4], yellow[3], yellow[2], yellow[1], yellow[0]],
        9: [yellow[0], yellow[5], yellow[4], yellow[3], yellow[2], yellow[1], yellow[0]],
        10: [yellow[0], yellow[3], yellow[3], yellow[2], yellow[1], yellow[1], yellow[0]],
        11: [yellow[0], yellow[1], yellow[2], yellow[2], yellow[1], yellow[0], yellow[0]],
    }
    for y, row in brass_rows_right.items():
        for i, c in enumerate(row):
            if y == 11 and i == 6:
                continue
            put(img, 22 + i, y, c)
    put(img, 27, 11, yellow[0])
    put(img, 28, 11, yellow[0])
    hline(img, 23, 27, 12, yellow[0])

    # 4. Wide Dark Acorn Caps Jutting Past Outer Covers & Brass Nuts
    # Left cap spans x: 1..10 (10px wide: juts outward to x=1 and inward over x=10 outer cover!)
    put(img, 5, 3, dwood[4])
    put(img, 6, 3, dwood[0])
    left_cap = {
        4: (2, [dwood[0], dwood[4], dwood[5], dwood[4], dwood[3], dwood[2], dwood[1], dwood[0]]),
        5: (1, [dwood[0], dwood[4], dwood[5], dwood[3], dwood[5], dwood[3], dwood[4], dwood[2], dwood[1], dwood[0]]),
        6: (1, [dwood[0], dwood[3], dwood[4], dwood[5], dwood[3], dwood[4], dwood[2], dwood[3], dwood[1], dwood[0]]),
        7: (1, [dwood[0], dwood[0], dwood[2], dwood[1], dwood[2], dwood[1], dwood[1], dwood[0], dwood[0], dwood[0]]),
    }
    for y, (sx, row) in left_cap.items():
        for i, c in enumerate(row):
            put(img, sx + i, y, c)

    # Right cap spans x: 21..30 (10px wide: juts inward over x=21 outer cover and outward to x=30!)
    put(img, 25, 3, dwood[4])
    put(img, 26, 3, dwood[0])
    right_cap = {
        4: (22, [dwood[0], dwood[4], dwood[5], dwood[3], dwood[3], dwood[2], dwood[1], dwood[0]]),
        5: (21, [dwood[0], dwood[4], dwood[5], dwood[3], dwood[4], dwood[2], dwood[3], dwood[2], dwood[1], dwood[0]]),
        6: (21, [dwood[0], dwood[3], dwood[4], dwood[5], dwood[2], dwood[3], dwood[2], dwood[1], dwood[1], dwood[0]]),
        7: (21, [dwood[0], dwood[0], dwood[0], dwood[2], dwood[1], dwood[2], dwood[1], dwood[1], dwood[0], dwood[0]]),
    }
    for y, (sx, row) in right_cap.items():
        for i, c in enumerate(row):
            put(img, sx + i, y, c)

    return img


def draw_folded_river_atlas():
    """fa-library-folded-river-atlas: 48x16 px.
    A cream map lies open across the floor with both ends curled into thick rolls
    and one broad blue river bending through the exposed middle.
    """
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    cream = PAL["cream"]
    blue = PAL["blue"]
    moss = PAL["moss"]
    ink = PAL["ink"]

    # Ground contact shadow under rolls and open map sheet
    hline(img, 3, 45, 14, ink[0])
    put(img, 3, 14, ink[1])
    put(img, 45, 14, ink[1])
    vline(img, 46, 5, 13, ink[0])
    put(img, 46, 4, ink[1])

    # 1. Exposed Middle Open Cream Map Sheet (x: 11..36, y: 2..13)
    # Slight fold wave along back and front edge at fold seams x = 19, 28
    for x in range(11, 37):
        top_y = 3 if x in (19, 28) else 2
        put(img, x, top_y, cream[0])
        if top_y == 3:
            put(img, x, 2, cream[1])

        for y in range(3, 12):
            if x == 11:
                # Cast shadow from left thick roll
                c = cream[2]
            elif x == 12:
                c = cream[4]
            elif x == 36:
                # Curving down under right thick roll
                c = cream[2]
            elif x == 35:
                c = cream[3]
            elif x in (19, 28):
                # Subtle atlas vertical fold valley
                c = cream[3]
            elif x in (20, 29):
                # Subtle fold ridge catchlight
                c = cream[6]
            else:
                if x + y < 30:
                    c = cream[6] if (x + y) % 5 != 0 else cream[5]
                elif x < 31:
                    c = cream[5]
                else:
                    c = cream[4]
            put(img, x, y, c)

        # Printed inner map border / neatline along top & bottom margins
        if x not in (11, 19, 28, 36):
            put(img, x, 3, cream[3])
            put(img, x, 11, cream[3])

        # Front parchment thickness on floor (y: 12) + bottom outline (y: 13)
        put(img, x, 12, cream[2] if x > 26 or x in (11, 19, 28, 36) else cream[3])
        put(img, x, 13, cream[0])

    # Subtle cartographic terrain tufts / contour marks in dry map corners
    put(img, 14, 4, moss[3])
    put(img, 15, 4, cream[2])
    put(img, 23, 4, cream[2])
    put(img, 24, 5, moss[3])
    put(img, 32, 10, moss[3])
    put(img, 33, 10, cream[2])
    put(img, 16, 10, cream[2])

    # 2. One Broad Blue River Bending Through the Exposed Middle (x: 11..36)
    # Smooth S-bend centerline emerging from left roll, arching north, dipping south, exiting into right roll
    for x in range(11, 37):
        t = (x - 11) / 25.0
        # Sine S-curve between y = 5.1 (north bend) and y = 9.1 (south bend)
        cy = 7.1 - 2.05 * math.sin(t * 2.0 * math.pi - 0.55)
        half_w = 1.65 + 0.15 * math.cos(t * math.pi)
        for y in range(3, 12):
            d = y - cy
            ad = abs(d)
            if ad <= half_w:
                if x in (11, 36):
                    # Shaded river tucking under the curled rolls
                    col = blue[1] if ad > 0.8 else blue[2]
                elif d < -0.95:
                    # Upper-left recessed riverbank edge
                    col = blue[1]
                elif d > 0.95:
                    # Lower riverbank edge
                    col = blue[2]
                elif ad < 0.42:
                    # Broad central water current highlight
                    col = blue[5] if (x % 4 != 0) else blue[4]
                elif d < 0:
                    col = blue[3]
                else:
                    col = blue[4]
                put(img, x, y, col)

    # 3. Left Thick Curled Roll (x: 2..10, y: 1..13)
    # Rounded back top edge (y: 1..2)
    hline(img, 4, 8, 1, cream[0])
    put(img, 3, 2, cream[0])
    hline(img, 4, 6, 2, cream[5])
    hline(img, 7, 8, 2, cream[4])
    put(img, 9, 2, cream[0])

    # Cylindrical upper barrel of left thick roll (y: 3..8, x: 2..10)
    left_barrel = [
        cream[0],
        cream[5],
        cream[6],
        cream[6],
        cream[5],
        cream[4],
        cream[3],
        cream[2],
        cream[0],
    ]
    for y in range(3, 9):
        for i, c in enumerate(left_barrel):
            put(img, 2 + i, y, c)

    # Front spiral cross-section of left thick roll (y: 8..13, x: 2..10)
    left_spiral = {
        8: [cream[0], cream[4], cream[2], cream[1], cream[1], cream[1], cream[2], cream[3], cream[0]],
        9: [cream[0], cream[5], cream[1], cream[5], cream[6], cream[5], cream[1], cream[4], cream[0]],
        10: [cream[0], cream[5], cream[1], cream[5], cream[0], cream[4], cream[1], cream[3], cream[0]],
        11: [cream[0], cream[4], cream[2], cream[1], cream[1], cream[4], cream[1], cream[3], cream[0]],
        12: [None, cream[0], cream[3], cream[4], cream[4], cream[3], cream[2], cream[0], None],
        13: [None, None, cream[0], cream[0], cream[0], cream[0], cream[0], None, None],
    }
    for y, row in left_spiral.items():
        for i, c in enumerate(row):
            if c is not None:
                put(img, 2 + i, y, c)

    # 4. Right Thick Curled Roll (x: 37..45, y: 1..13)
    hline(img, 39, 43, 1, cream[0])
    put(img, 38, 2, cream[0])
    hline(img, 39, 41, 2, cream[5])
    hline(img, 42, 43, 2, cream[3])
    put(img, 44, 2, cream[0])

    # Cylindrical upper barrel of right thick roll (lit from top-left, darker on right)
    right_barrel = [
        cream[0],
        cream[5],
        cream[6],
        cream[6],
        cream[5],
        cream[4],
        cream[2],
        cream[1],
        cream[0],
    ]
    for y in range(3, 9):
        for i, c in enumerate(right_barrel):
            put(img, 37 + i, y, c)

    # Front spiral cross-section of right thick roll (y: 8..13, x: 37..45)
    right_spiral = {
        8: [cream[0], cream[4], cream[2], cream[1], cream[1], cream[1], cream[2], cream[2], cream[0]],
        9: [cream[0], cream[5], cream[1], cream[5], cream[5], cream[4], cream[1], cream[3], cream[0]],
        10: [cream[0], cream[4], cream[1], cream[4], cream[0], cream[4], cream[1], cream[2], cream[0]],
        11: [cream[0], cream[4], cream[1], cream[4], cream[1], cream[1], cream[2], cream[2], cream[0]],
        12: [None, cream[0], cream[3], cream[3], cream[4], cream[3], cream[2], cream[0], None],
        13: [None, None, cream[0], cream[0], cream[0], cream[0], cream[0], None, None],
    }
    for y, row in right_spiral.items():
        for i, c in enumerate(row):
            if c is not None:
                put(img, 37 + i, y, c)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-shell-back-shelf", (32, 48), draw_shell_back_shelf()),
        ("fa-library-acorn-bookends", (32, 16), draw_acorn_bookends()),
        ("fa-library-folded-river-atlas", (48, 16), draw_folded_river_atlas()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()