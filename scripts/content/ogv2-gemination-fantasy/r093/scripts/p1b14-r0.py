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


def hex_to_rgba(hex_code):
    h = hex_code.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


C = {ramp: [hex_to_rgba(hx) for hx in shades] for ramp, shades in PALETTE.items()}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for shades in C.values()
    for rgba in shades
}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            px(img, x, y, color)


def validate_sprite(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{name}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_bilge_keel_bookends():
    """
    fa-harbor-bilge-keel-bookends (32x32):
    Two triangular blue ship fins rise from flat brass feet around three
    upright cream logbooks, with one book tilted against the shorter fin.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    brass = C["yellow"]
    blue = C["blue"]
    cream = C["cream"]
    white = C["white"]
    navy = C["navy"]
    brick = C["brick"]
    teal = C["teal"]

    # Soft opaque contact shadow under brass feet and logbooks
    hline(img, 2, 30, 28, C["pavement"][0])
    hline(img, 3, 29, 29, C["asphalt"][0])
    hline(img, 5, 27, 29, C["ink"][0])
    vline(img, 30, 25, 28, C["pavement"][0])
    px(img, 31, 27, C["pavement"][0])

    # --- Left Flat Brass Foot (x=1..10, y=21..28) ---
    hline(img, 2, 10, 21, brass[0])
    vline(img, 1, 22, 27, brass[0])
    vline(img, 10, 22, 27, brass[0])
    hline(img, 2, 10, 28, brass[0])
    # Top plane of left brass foot (y=22..25)
    for y in range(22, 26):
        for x in range(2, 10):
            if x <= 4 and y <= 23:
                px(img, x, y, brass[4])
            elif x <= 6:
                px(img, x, y, brass[3])
            else:
                px(img, x, y, brass[2])
    # Front thickness of left brass foot (y=26..27)
    hline(img, 2, 5, 26, brass[4])
    hline(img, 6, 9, 26, brass[3])
    hline(img, 2, 5, 27, brass[2])
    hline(img, 6, 9, 27, brass[1])
    # Corner brass rivet on foot
    px(img, 2, 23, brass[5])
    px(img, 2, 24, brass[1])

    # --- Right Flat Brass Foot (x=22..30, y=21..28) ---
    hline(img, 22, 29, 21, brass[0])
    vline(img, 22, 22, 27, brass[0])
    vline(img, 30, 22, 27, brass[0])
    hline(img, 22, 29, 28, brass[0])
    # Top plane of right brass foot (y=22..25)
    for y in range(22, 26):
        for x in range(23, 30):
            if y == 22:
                px(img, x, y, brass[3])
            elif x >= 28:
                px(img, x, y, brass[3] if y <= 24 else brass[2])
            else:
                px(img, x, y, brass[2])
    # Front thickness of right brass foot (y=26..27)
    hline(img, 23, 26, 26, brass[3])
    hline(img, 27, 29, 26, brass[2])
    hline(img, 23, 29, 27, brass[1])
    # Corner brass rivet on right foot
    px(img, 28, 23, brass[4])
    px(img, 28, 24, brass[1])

    # --- Left Tall Triangular Blue Ship Fin (x=2..9, y=3..24) ---
    left_fin_top = {2: 21, 3: 18, 4: 15, 5: 12, 6: 9, 7: 6, 8: 4, 9: 3}
    left_mask = set()
    for x, yt in left_fin_top.items():
        for y in range(yt, 25):
            left_mask.add((x, y))

    for (x, y) in left_mask:
        yt = left_fin_top[x]
        is_edge = (
            (x - 1, y) not in left_mask
            or (x + 1, y) not in left_mask
            or (x, y - 1) not in left_mask
            or y == 24
        )
        if is_edge:
            px(img, x, y, blue[0])
        else:
            # 3/4 top-left sloped bevel plane vs front fin face
            depth_from_top = y - yt
            if depth_from_top <= 2:
                px(img, x, y, blue[5] if x <= 7 else blue[4])
            elif depth_from_top == 3:
                px(img, x, y, blue[4])
            elif y == 23:
                # Brass weld flange at base of fin
                px(img, x, y, brass[2] if x >= 6 else brass[3])
            elif y == 16:
                # Hull plate horizontal seam
                px(img, x, y, blue[1])
            else:
                if x <= 5 and y <= 20:
                    px(img, x, y, blue[3])
                elif x <= 7 and y <= 15:
                    px(img, x, y, blue[3])
                elif x == 8 and y >= 18:
                    px(img, x, y, blue[1])
                else:
                    px(img, x, y, blue[2])
    # Fin rivets
    px(img, 6, 14, blue[4])
    px(img, 7, 19, blue[4])

    # --- Right Shorter Triangular Blue Ship Fin (x=24..29, y=10..24) ---
    right_fin_top = {24: 10, 25: 11, 26: 13, 27: 16, 28: 19, 29: 21}
    right_mask = set()
    for x, yt in right_fin_top.items():
        for y in range(yt, 25):
            right_mask.add((x, y))

    for (x, y) in right_mask:
        yt = right_fin_top[x]
        is_edge = (
            (x - 1, y) not in right_mask
            or (x + 1, y) not in right_mask
            or (x, y - 1) not in right_mask
            or y == 24
        )
        if is_edge:
            px(img, x, y, blue[0])
        else:
            depth_from_top = y - yt
            if depth_from_top <= 2:
                # Top angled bevel catching overhead light
                px(img, x, y, blue[4])
            elif y == 23:
                px(img, x, y, brass[2])
            elif y == 18:
                px(img, x, y, blue[1])
            else:
                px(img, x, y, blue[2] if x <= 26 else blue[1])
    px(img, 26, 20, blue[3])

    # --- Upright Cream Logbook 1 (Left, x=9..14, y=5..28) ---
    # Top plane (y=5..11)
    hline(img, 9, 14, 5, cream[0])
    vline(img, 9, 5, 28, cream[0])
    vline(img, 14, 5, 28, cream[0])
    for y in range(6, 11):
        px(img, 10, y, cream[4])  # left cover rim
        px(img, 11, y, white[6])  # recessed page block
        px(img, 12, y, cream[6])  # page block shading
        px(img, 13, y, cream[3])  # right cover rim
    hline(img, 10, 12, 11, cream[6])
    px(img, 13, 11, cream[4])
    # Front spine (y=12..27)
    for y in range(12, 28):
        px(img, 10, y, cream[4])
        px(img, 11, y, cream[5])
        px(img, 12, y, cream[4])
        px(img, 13, y, cream[2])
    # Navy logbook title plaque & raised ribs
    rect(img, 10, 14, 13, 16, navy[2])
    px(img, 11, 15, brass[4])
    px(img, 12, 15, navy[3])
    hline(img, 10, 12, 20, cream[6])
    px(img, 13, 20, cream[3])
    hline(img, 10, 13, 21, cream[2])
    hline(img, 10, 12, 24, cream[6])
    hline(img, 10, 13, 25, cream[2])
    hline(img, 9, 14, 28, cream[0])

    # --- Upright Cream Logbook 2 (Middle, slightly taller, x=14..18, y=4..28) ---
    hline(img, 14, 18, 4, cream[0])
    vline(img, 14, 4, 28, cream[0])
    vline(img, 18, 4, 28, cream[0])
    # Top plane (y=5..10)
    for y in range(5, 10):
        px(img, 15, y, cream[5])
        px(img, 16, y, white[6] if y % 2 == 1 else cream[6])
        px(img, 17, y, cream[4])
    hline(img, 15, 16, 10, cream[6])
    px(img, 17, 10, cream[5])
    # Front spine (y=11..27)
    for y in range(11, 28):
        px(img, 15, y, cream[5])
        px(img, 16, y, cream[4])
        px(img, 17, y, cream[3])
    # Burgundy log label & binding ribs
    rect(img, 15, 13, 17, 15, brick[2])
    px(img, 15, 13, brick[3])
    px(img, 16, 14, brass[4])
    hline(img, 15, 16, 18, cream[6])
    hline(img, 15, 17, 19, cream[2])
    hline(img, 15, 16, 23, cream[6])
    hline(img, 15, 17, 24, cream[2])
    hline(img, 14, 18, 28, cream[0])

    # --- Cream Logbook 3 (Tilted right against the shorter fin, x=18..24, y=7..28) ---
    # Exposed receding left cover board in the V-gap (x=19, y=8..16)
    px(img, 19, 7, cream[0])
    for y in range(8, 17):
        px(img, 19, y, cream[2] if y <= 12 else cream[1])

    # Tilted top plane of Book 3 (y=7..12, x=20..24)
    hline(img, 20, 23, 7, cream[0])
    px(img, 24, 8, cream[0])
    for y in range(8, 12):
        px(img, 20, y, cream[0])
        px(img, 21, y, cream[5])
        px(img, 22, y, white[6])
        px(img, 23, y, cream[6] if y <= 10 else cream[4])
        if y >= 9:
            px(img, 24, y, cream[0])
    # Tilted spine top edge (y=12)
    px(img, 20, 12, cream[0])
    px(img, 21, 12, cream[6])
    px(img, 22, 12, cream[6])
    px(img, 23, 12, cream[4])
    px(img, 24, 12, cream[0])

    # Dark shadow triangle tucked under the tilted book next to shorter fin
    for y in range(18, 28):
        for x in range(22, 24):
            px(img, x, y, C["ink"][0])

    # Tilted front spine (y=13..27), leaning rightward against shorter fin at (24, 13..17)
    for y in range(13, 28):
        if y <= 17:
            xl = 20
        elif y <= 22:
            xl = 19
        else:
            xl = 18
        xr = xl + 4
        px(img, xl, y, cream[0])
        px(img, xl + 1, y, cream[5])
        px(img, xl + 2, y, cream[4])
        px(img, xl + 3, y, cream[2])
        px(img, xr, y, cream[0])

        # Tilted teal harbor band & spine ribs
        if y in (15, 16):
            px(img, xl + 1, y, teal[3])
            px(img, xl + 2, y, brass[4] if y == 15 else teal[2])
            px(img, xl + 3, y, teal[1])
        elif y in (20, 24):
            px(img, xl + 1, y, cream[6])
            px(img, xl + 2, y, cream[3])
            px(img, xl + 3, y, cream[1])

    hline(img, 18, 22, 28, cream[0])
    px(img, 23, 23, cream[0])
    px(img, 24, 18, blue[0])

    return img


def draw_ship_lantern_case():
    """
    fa-harbor-ship-lantern-case (32x32):
    An open octagonal pine case holds a broad amber ship lantern on its side,
    with the carrying hoop projecting over the low front lip.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    pine = C["cedar"]
    dwood = C["wood"]
    amber = C["orange"]
    brass = C["yellow"]
    steel = C["steel"]

    # Outer octagonal top rim bounds [x_left, x_right] for y in 2..22
    def outer_bounds(y):
        if y <= 8:
            d = 8 - y
            return 3 + d, 28 - d
        if y <= 15:
            return 2, 29
        d = y - 16
        return 3 + d, 28 - d

    # Front-most top rim y for each column x in 2..29
    def front_rim_y(x):
        if x in (2, 29):
            return 15
        if x < 9:
            return 16 + (x - 3)
        if x > 22:
            return 16 + (28 - x)
        return 22

    # --- Ground Contact Shadow under Octagonal Case ---
    for x in range(3, 30):
        yb = front_rim_y(min(x, 29)) + 5
        px(img, x, yb + 1, C["pavement"][0])
        if 8 <= x <= 24:
            px(img, x, yb + 2, C["asphalt"][0])
    vline(img, 30, 17, 21, C["pavement"][0])

    # --- Low Front Lip / Outer Front Octagonal Walls (5px tall below front rim) ---
    for x in range(2, 30):
        yr = front_rim_y(x)
        if x in (2, 29):
            vline(img, x, yr, yr + 5, pine[0])
            continue
        for dy in range(1, 5):
            y = yr + dy
            if x < 9:
                # Front-left facet (lit from top-left)
                shade = pine[5] if dy == 1 else (pine[3] if dy == 3 else pine[4])
                if x == 8:
                    shade = pine[3]
            elif x <= 22:
                # Front-center flat facet
                shade = pine[4] if dy == 1 else (pine[2] if dy == 3 else pine[3])
                if x == 9:
                    shade = pine[4]
                elif x == 22:
                    shade = pine[2]
            else:
                # Front-right facet (shaded away from light)
                shade = pine[2] if dy <= 2 else pine[1]
            px(img, x, y, shade)
        # Bottom outline of the octagonal pine case
        px(img, x, yr + 5, pine[0])

    # Brass corner reinforcement clasps on front octagonal facet joints
    for cx in (8, 9):
        px(img, cx, 23, brass[4])
        px(img, cx, 24, brass[2])
    for cx in (22, 23):
        px(img, cx, 23, brass[3])
        px(img, cx, 24, brass[1])

    # --- Open Octagonal Pine Rim & Recessed Interior ---
    for y in range(2, 23):
        xl, xr = outer_bounds(y)
        for x in range(xl, xr + 1):
            # True outer back/side silhouette outline
            is_outer_back_or_side = (
                y == 2
                or (y <= 15 and (x == xl or x == xr))
            )
            if is_outer_back_or_side:
                px(img, x, y, pine[0])
                continue

            # Front top bevel highlight along front rim
            if y == front_rim_y(x):
                if x < 9:
                    px(img, x, y, pine[6])
                elif x <= 22:
                    px(img, x, y, pine[5])
                else:
                    px(img, x, y, pine[4])
                continue

            # 2px thick octagonal wooden wall rim vs open cavity
            in_cavity = (4 <= y <= 20) and (xl + 2 <= x <= xr - 2)
            if not in_cavity:
                if y <= 8 or x <= 8:
                    px(img, x, y, pine[5])
                elif x >= 23 and y <= 16:
                    px(img, x, y, pine[4])
                else:
                    px(img, x, y, pine[5] if x <= 18 else pine[4])
            else:
                # Inside open pine case cavity
                if y == 4 or x == xl + 2 or x == xr - 2:
                    px(img, x, y, pine[1])
                elif y == 20:
                    px(img, x, y, pine[1])
                elif y <= 7:
                    # Visible interior vertical back pine wall in 3/4 view
                    if x < 10:
                        px(img, x, y, pine[2])
                    elif x > 21:
                        px(img, x, y, pine[4] if y < 7 else pine[3])
                    else:
                        px(img, x, y, pine[2] if y == 6 else pine[3])
                elif y == 8:
                    px(img, x, y, dwood[1])
                else:
                    # Dark recessed wooden cradle floor inside case
                    px(img, x, y, dwood[2] if (y % 3 != 0) else dwood[1])

    # Fitted wooden side cradle blocks inside case flanking the lantern
    rect(img, 6, 12, 7, 15, pine[2])
    rect(img, 24, 12, 25, 15, pine[1])

    # --- Broad Amber Ship Lantern Lying on Its Side (x=8..23, y=6..20) ---
    # 1. Rear circular brass base ring (y=6..9, x=10..21)
    hline(img, 11, 20, 6, brass[0])
    for y in (7, 8):
        px(img, 10, y, brass[0])
        px(img, 11, y, brass[4])
        px(img, 12, y, brass[5] if y == 7 else brass[4])
        hline(img, 13, 16, y, brass[3])
        hline(img, 17, 19, y, brass[2])
        px(img, 20, y, brass[1])
        px(img, 21, y, brass[0])
    hline(img, 10, 21, 9, brass[1])

    # 2. Broad barrel-shaped amber Fresnel glass globe (y=9..17, x=8..23)
    globe_spans = {
        9: (10, 21),
        10: (9, 22),
        11: (8, 23),
        12: (8, 23),
        13: (8, 23),
        14: (8, 23),
        15: (8, 23),
        16: (9, 22),
        17: (10, 21),
    }
    for y, (gx0, gx1) in globe_spans.items():
        for x in range(gx0, gx1 + 1):
            if x == gx0 or x == gx1 or y == 9:
                px(img, x, y, amber[0])
                continue
            # Cylindrical + spherical top-left lit amber glass shading
            dx = (x - 12.5) / 5.5
            dy = (y - 11.5) / 3.5
            dist = math.sqrt(dx * dx + dy * dy)
            if dist < 0.48:
                col = brass[5] if (x <= 12 and y == 11) else amber[5]
            elif dist < 0.9:
                col = amber[4]
            elif dist < 1.35:
                col = amber[3]
            elif dist < 1.75:
                col = amber[2]
            else:
                col = amber[1]
            # Molded Fresnel glass ridges at y=12 and y=15
            if y == 12 and col in (amber[3], amber[4]):
                col = amber[5] if col == amber[4] else amber[4]
            elif y == 15 and col in (amber[2], amber[3], amber[4]):
                col = amber[1] if col == amber[2] else amber[2]
            px(img, x, y, col)

    # Protective brass guard wires over the amber globe
    for y in range(10, 17):
        px(img, 12, y, brass[4] if y <= 13 else brass[3])
        px(img, 19, y, brass[3] if y <= 12 else brass[2])

    # 3. Front stepped brass chimney / ventilator cap (y=17..20, x=10..21)
    hline(img, 10, 21, 17, brass[0])
    px(img, 10, 18, brass[0])
    hline(img, 11, 14, 18, brass[4])
    hline(img, 15, 18, 18, brass[3])
    hline(img, 19, 20, 18, brass[2])
    px(img, 21, 18, brass[0])
    # Vent holes on chimney collar
    for vx in (13, 16, 19):
        px(img, vx, 18, brass[0])

    # Dome cap resting right behind the y=21..22 low front pine lip
    px(img, 11, 19, brass[0])
    hline(img, 12, 14, 19, brass[4])
    hline(img, 15, 17, 19, brass[3])
    hline(img, 18, 19, 19, brass[2])
    px(img, 20, 19, brass[0])
    hline(img, 12, 19, 20, brass[0])
    hline(img, 13, 15, 20, brass[3])
    hline(img, 16, 18, 20, brass[1])

    # --- Carrying Hoop Projecting Over the Low Front Lip (x=9..22, y=18..29) ---
    # Drop shadow cast by projecting hoop onto the pine front lip
    vline(img, 12, 23, 25, pine[1])
    vline(img, 22, 23, 25, pine[1])
    hline(img, 13, 19, 26, pine[1])

    # Side bail lugs attached to lantern cap collar
    px(img, 9, 18, steel[0])
    px(img, 10, 18, steel[4])
    px(img, 21, 18, steel[3])
    px(img, 22, 18, steel[0])

    # Left & right arms of hoop arcing OVER the y=21..22 pine front lip
    for y in range(19, 26):
        # Left arm (x=9..11)
        px(img, 9, y, steel[0])
        px(img, 10, y, steel[6] if 20 <= y <= 23 else steel[5])
        px(img, 11, y, steel[0])
        # Right arm (x=20..22)
        px(img, 20, y, steel[0])
        px(img, 21, y, steel[5] if 20 <= y <= 22 else steel[4])
        px(img, 22, y, steel[0])

    # Front U-arch projecting out in front of and slightly below the front lip
    # y=26 transition corners
    px(img, 10, 26, steel[0])
    px(img, 11, 26, steel[5])
    px(img, 12, 26, steel[0])
    px(img, 19, 26, steel[0])
    px(img, 20, 26, steel[4])
    px(img, 21, 26, steel[0])

    # y=27 inner outline + curved sides
    px(img, 11, 27, steel[0])
    px(img, 12, 27, steel[5])
    hline(img, 13, 18, 27, steel[0])
    px(img, 19, 27, steel[4])
    px(img, 20, 27, steel[0])

    # y=28 metallic wire core projecting past the y=27 case bottom
    px(img, 12, 28, steel[0])
    hline(img, 13, 15, 28, steel[6])
    hline(img, 16, 17, 28, steel[5])
    px(img, 18, 28, steel[4])
    px(img, 19, 28, steel[0])

    # y=29 bottom outline of projecting hoop
    hline(img, 13, 18, 29, steel[0])

    return img


def draw_teak_diving_board():
    """
    fa-harbor-teak-diving-board (48x16):
    A short teak springboard rests on a low blue rocker block, with a rounded
    overhanging nose and three broad cream grip strips across its top.
    """
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    teak = C["floorwood"]
    blue = C["blue"]
    cream = C["cream"]
    steel = C["steel"]

    # --- Ground Contact Shadow under the Curved Blue Rocker Block ---
    hline(img, 10, 22, 15, C["asphalt"][0])
    hline(img, 7, 10, 14, C["pavement"][0])
    hline(img, 22, 25, 14, C["pavement"][0])
    px(img, 6, 13, C["pavement"][0])
    px(img, 26, 13, C["pavement"][0])

    # --- Low Blue Rocker Block (x=5..27, y=8..14) ---
    # Curved rocker bottom y per column x in 5..27
    def rocker_bottom(x):
        if x in (5, 27):
            return 11
        if x in (6, 7, 25, 26):
            return 12
        if x in (8, 9, 10, 22, 23, 24):
            return 13
        return 14

    # Protruding left cheek & 3/4 front top bolster ledge of rocker block
    px(img, 5, 8, blue[0])
    px(img, 5, 9, blue[0])
    px(img, 5, 10, blue[0])
    px(img, 27, 9, blue[0])
    px(img, 27, 10, blue[0])

    for x in range(6, 27):
        yb = rocker_bottom(x)
        # Protruding 3/4 top ledge in front of board at y=10
        if x <= 10:
            px(img, x, 10, blue[5])
        elif x <= 21:
            px(img, x, 10, blue[4])
        else:
            px(img, x, 10, blue[3])

        # Front vertical curved rocker face (y=11..yb-1)
        for y in range(11, yb):
            if y == yb - 1:
                px(img, x, y, blue[1])
            elif y == 11:
                px(img, x, y, blue[3] if x <= 21 else blue[2])
            else:
                px(img, x, y, blue[2])

        # Curved rocker highlight rib & bottom outline
        if 8 <= x <= 24 and yb - 2 >= 11:
            px(img, x, yb - 2, blue[4] if x <= 19 else blue[3])
        px(img, x, yb, blue[0])

    px(img, 5, 11, blue[0])
    px(img, 27, 11, blue[0])
    # Rocker mounting bolts on front face
    px(img, 10, 11, steel[5])
    px(img, 11, 11, blue[1])
    px(img, 21, 11, steel[4])
    px(img, 22, 11, blue[1])

    # --- Teak Springboard Top Plane & Front Thickness (x=2..45, y=1..10) ---
    # Right-most x extent of top surface per row y=1..7 for smooth rounded nose
    nose_right = {1: 41, 2: 43, 3: 44, 4: 45, 5: 44, 6: 43, 7: 41}
    tail_left = {1: 3, 2: 2, 3: 2, 4: 2, 5: 2, 6: 2, 7: 3}

    # Draw teak top plane (y=1..7)
    for y in range(1, 8):
        xl = tail_left[y]
        xr = nose_right[y]
        for x in range(xl, xr + 1):
            if y == 1 or x == xl or x == xr:
                px(img, x, y, teak[0])
            elif y == 7:
                # Top-front bevel highlight of teak board
                px(img, x, y, teak[5] if x <= 32 else teak[4])
            else:
                # Rich slatted teak wood grain
                if y in (3, 5) and (x + y) % 7 != 0:
                    px(img, x, y, teak[2] if x >= 36 else teak[3])
                elif y == 2 and x <= 28:
                    px(img, x, y, teak[5])
                else:
                    px(img, x, y, teak[4] if x <= 38 else teak[3])

    # Rear stainless anchor bolts on left end of teak deck
    px(img, 5, 2, steel[5])
    px(img, 5, 3, steel[2])
    px(img, 5, 5, steel[5])
    px(img, 5, 6, steel[2])

    # --- Three Broad Cream Grip Strips Across the Top (y=2..6) ---
    strip_ranges = [(17, 21), (25, 29), (33, 37)]
    for sx0, sx1 in strip_ranges:
        for y in range(2, 7):
            for x in range(sx0, sx1 + 1):
                if x == sx0:
                    px(img, x, y, cream[6] if y <= 5 else cream[5])
                elif x == sx1:
                    px(img, x, y, cream[2])
                else:
                    # Tactile non-slip grit texture
                    if (x + y) % 2 == 0:
                        px(img, x, y, cream[5])
                    else:
                        px(img, x, y, cream[4] if y <= 4 else cream[3])
            # 1px subtle drop shadow on teak immediately right of grip strip
            px(img, sx1 + 1, y, teak[2])
        # Subtle bevel darken directly below strip at y=7
        hline(img, sx0, sx1, 7, teak[4])

    # --- Front Vertical Plank Thickness & Wrapping 3D Rounded Overhanging Nose ---
    # Straight section front thickness (x=3..40, y=8..10)
    px(img, 2, 7, teak[0])
    px(img, 2, 8, teak[0])
    for x in range(3, 41):
        px(img, x, 8, teak[3] if x <= 32 else teak[2])
        if 6 <= x <= 26:
            # Board resting on blue rocker block: dark contact seam at y=9
            px(img, x, 9, teak[0])
        else:
            # Rear tail & long right overhang (x=27..40)
            px(img, x, 9, teak[2] if x <= 30 else teak[1])
            px(img, x, 10, teak[0])

    # 3D rounded nose front edge wrapping smoothly up around x=41..45
    # x=41
    px(img, 41, 7, teak[4])
    px(img, 41, 8, teak[2])
    px(img, 41, 9, teak[1])
    px(img, 41, 10, teak[0])
    # x=42
    px(img, 42, 6, teak[4])
    px(img, 42, 7, teak[2])
    px(img, 42, 8, teak[1])
    px(img, 42, 9, teak[0])
    # x=43
    px(img, 43, 6, teak[2])
    px(img, 43, 7, teak[1])
    px(img, 43, 8, teak[0])
    # x=44
    px(img, 44, 5, teak[2])
    px(img, 44, 6, teak[1])
    px(img, 44, 7, teak[0])
    # x=45 (extreme tip of rounded overhanging nose)
    px(img, 45, 5, teak[1])
    px(img, 45, 6, teak[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-bilge-keel-bookends", (32, 32), draw_bilge_keel_bookends()),
        ("fa-harbor-ship-lantern-case", (32, 32), draw_ship_lantern_case()),
        ("fa-harbor-teak-diving-board", (48, 16), draw_teak_diving_board()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()