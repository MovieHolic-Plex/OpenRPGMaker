import os
import sys
import math
import random
import pathlib
from PIL import Image, ImageDraw

PALETTE_DICT = {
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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"]
}

def hex_to_rgba(h):
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

PAL = {name: [hex_to_rgba(c) for c in colors] for name, colors in PALETTE_DICT.items()}
VALID_RGBS = {c[:3] for ramp in PAL.values() for c in ramp}

def set_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)

def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            set_px(img, x, y, color)

def validate_sprite(img, name):
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{name}: Invalid RGB {(r, g, b)} at ({x}, {y})")

def draw_sledge():
    # fa-dungeon-drag-sledge: exactly 48x16 px.
    # A sagging gray canvas stretcher rests on two short crossfeet,
    # with four blunt oak handles extending past its ends and broad leather straps across its middle.
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    wood = PAL["wood"]
    canvas = PAL["pavement"]
    leather = PAL["floorwood"]
    darkwood = PAL["darkwood"]
    steel = PAL["steel"]
    shadow = PAL["ink"][0]

    # Contact shadows under the crossfeet and sagging middle
    fill_rect(img, 6, 14, 41, 14, shadow)
    fill_rect(img, 8, 15, 13, 15, shadow)
    fill_rect(img, 34, 15, 39, 15, shadow)
    fill_rect(img, 18, 15, 29, 15, shadow)

    # Two short crossfeet (underneath at x=8..12 and x=35..39)
    for fx in (8, 35):
        # Back foot stick peeking out top
        fill_rect(img, fx + 1, 1, fx + 3, 2, darkwood[0])
        set_px(img, fx + 2, 1, darkwood[3])
        # Front vertical/angled crossfoot leg and skid base
        fill_rect(img, fx, 11, fx + 4, 14, darkwood[0])
        fill_rect(img, fx + 1, 11, fx + 3, 12, darkwood[3])
        fill_rect(img, fx + 1, 13, fx + 3, 13, darkwood[1])
        set_px(img, fx + 1, 11, darkwood[4])

    # Back oak pole (top horizontal rail, y=2..4, x=1..46)
    fill_rect(img, 1, 2, 46, 4, wood[0])
    fill_rect(img, 2, 2, 45, 2, wood[5])
    fill_rect(img, 2, 3, 45, 3, wood[4])
    # Blunt oak handle shading on back pole (x=1..7 and x=40..46)
    set_px(img, 2, 2, wood[6])
    set_px(img, 3, 2, wood[6])
    set_px(img, 44, 3, wood[3])
    set_px(img, 45, 3, wood[2])
    # Iron brackets at crossfeet joins
    fill_rect(img, 9, 2, 11, 3, steel[0])
    set_px(img, 10, 2, steel[4])
    fill_rect(img, 36, 2, 38, 3, steel[0])
    set_px(img, 37, 2, steel[4])

    # Sagging gray canvas stretcher bed between poles (x=7..40)
    for x in range(7, 41):
        # Sag profile: deeper in the middle (x=16..31)
        dist = abs(x - 23.5)
        sag = 1 if dist < 11 else 0
        if dist < 5:
            sag = 2

        y_top = 3 + (1 if dist < 9 else 0)
        y_bot = 11 + sag

        for y in range(y_top, y_bot + 1):
            if x in (7, 40) or y == y_top or y == y_bot:
                set_px(img, x, y, canvas[0])
            else:
                # 3/4 top plane vs front sag fold shading
                if y == y_top + 1:
                    col = canvas[5] if x < 26 else canvas[4]
                elif y == y_top + 2:
                    col = canvas[4] if x < 28 else canvas[3]
                elif y == y_bot - 1:
                    col = canvas[1]
                elif y == y_bot - 2:
                    col = canvas[2]
                else:
                    col = canvas[3]
                set_px(img, x, y, col)

        # Wrinkle/fold details on canvas
        if x in (13, 18, 29, 34):
            set_px(img, x, y_top + 2, canvas[2])
            set_px(img, x + 1, y_top + 3, canvas[5])

    # Front oak pole (lower rail, y=8..11 at ends, dipped slightly or continuous with handles)
    # Handles extend past ends: x=1..7 and x=40..46 at y=8..11
    for x in range(1, 47):
        dist = abs(x - 23.5)
        sag = 1 if (7 < x < 40 and dist < 10) else 0
        py = 8 + sag
        set_px(img, x, py, wood[0])
        set_px(img, x, py + 1, wood[5] if x < 38 else wood[4])
        set_px(img, x, py + 2, wood[3] if x < 38 else wood[2])
        set_px(img, x, py + 3, wood[0])

    # Cap ends of front pole handles (x=1 and x=46)
    fill_rect(img, 1, 8, 1, 11, wood[0])
    set_px(img, 2, 9, wood[6])
    set_px(img, 2, 10, wood[4])
    fill_rect(img, 46, 8, 46, 11, wood[0])
    set_px(img, 45, 9, wood[3])
    set_px(img, 45, 10, wood[1])

    # Canvas wrapped over the front pole in middle (x=9..38)
    for x in range(9, 39):
        dist = abs(x - 23.5)
        sag = 1 if dist < 10 else 0
        py = 8 + sag
        set_px(img, x, py, canvas[1])
        set_px(img, x, py + 1, canvas[3] if (x % 3 != 0) else canvas[4])
        set_px(img, x, py + 2, canvas[1])

    # Broad leather straps across the middle (two wide straps: x=15..19 and x=28..32)
    for sx in (15, 28):
        for x in range(sx, sx + 5):
            dist = abs(x - 23.5)
            sag = 1 if dist < 11 else 0
            y0 = 3
            y1 = 12 + sag
            for y in range(y0, y1 + 1):
                if x in (sx, sx + 4) or y in (y0, y1):
                    set_px(img, x, y, leather[0])
                else:
                    if y <= y0 + 2:
                        set_px(img, x, y, leather[4])
                    elif y <= y0 + 5:
                        set_px(img, x, y, leather[3])
                    elif y == y1 - 1:
                        set_px(img, x, y, leather[1])
                    else:
                        set_px(img, x, y, leather[2])
        # Steel buckles on the straps
        fill_rect(img, sx + 1, 7, sx + 3, 9, steel[0])
        set_px(img, sx + 1, 7, steel[5])
        set_px(img, sx + 2, 7, steel[4])
        set_px(img, sx + 1, 8, steel[4])
        set_px(img, sx + 2, 8, leather[2])

    return img

def draw_buoy():
    # fa-cracked-chain-buoy: exactly 16x32 px.
    # A pear-shaped cork buoy sits upright in a coil of heavy chain,
    # with a chipped red cap and a black iron band cinched around its swollen base.
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    cork = PAL["cedar"]
    red = PAL["red"]
    iron = PAL["kuro"]
    steel = PAL["steel"]
    shadow = PAL["ink"][0]

    # Contact shadow at bottom (y=29..30)
    fill_rect(img, 2, 29, 13, 30, shadow)
    fill_rect(img, 4, 31, 11, 31, shadow)

    # Back half of heavy chain coil (y=21..25)
    for x in range(1, 15):
        set_px(img, x, 22, steel[0])
        set_px(img, x, 23, steel[2])

    # Pear-shaped cork buoy body (y=5..26)
    # Width profile by y: narrow top (y=5..11), swelling middle (y=12..17), swollen base (y=18..24), tapered bottom (y=25..26)
    widths = {
        5: (5, 10),
        6: (4, 11),
        7: (4, 11),
        8: (4, 11),
        9: (4, 11),
        10: (3, 12),
        11: (3, 12),
        12: (3, 12),
        13: (2, 13),
        14: (2, 13),
        15: (2, 13),
        16: (1, 14),
        17: (1, 14),
        18: (1, 14),
        19: (1, 14),
        20: (1, 14),
        21: (1, 14),
        22: (2, 13),
        23: (2, 13),
        24: (3, 12),
    }

    for y, (x0, x1) in widths.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 5 or y == 24:
                set_px(img, x, y, cork[0])
            else:
                # Lighting from top-left
                rel_x = (x - x0) / float(x1 - x0)
                if rel_x < 0.28:
                    col = cork[5] if y < 16 else cork[4]
                elif rel_x < 0.55:
                    col = cork[4] if y < 18 else cork[3]
                elif rel_x < 0.8:
                    col = cork[2]
                else:
                    col = cork[1]
                set_px(img, x, y, col)

    # Top iron mooring ring (y=1..5, x=6..9)
    fill_rect(img, 6, 1, 9, 4, iron[0])
    set_px(img, 6, 1, (0, 0, 0, 0))
    set_px(img, 9, 1, (0, 0, 0, 0))
    set_px(img, 7, 1, iron[5])
    set_px(img, 6, 2, iron[5])
    set_px(img, 7, 2, (0, 0, 0, 0))
    set_px(img, 8, 2, (0, 0, 0, 0))
    set_px(img, 9, 2, iron[3])
    set_px(img, 7, 3, (0, 0, 0, 0))
    set_px(img, 8, 3, (0, 0, 0, 0))

    # Chipped red cap covering y=5..11 (with top oval plane visible at y=5..7)
    for y in range(5, 12):
        x0, x1 = widths[y]
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 5:
                set_px(img, x, y, red[0])
            elif y == 11 and x in (4, 11):
                set_px(img, x, y, red[0])
            else:
                if y <= 7:
                    # 3/4 top plane of red cap
                    col = red[4] if x < 8 else red[3]
                    if x in (5, 6) and y == 6:
                        col = red[5]
                else:
                    # Front face of red cap
                    if x <= x0 + 2:
                        col = red[4]
                    elif x <= x0 + 4:
                        col = red[3]
                    elif x <= x1 - 2:
                        col = red[2]
                    else:
                        col = red[1]
                set_px(img, x, y, col)
        # Bottom border of red cap
        if y == 11:
            for x in range(x0 + 1, x1):
                set_px(img, x, y, red[0])

    # Chipped patches on red cap exposing cork underneath
    set_px(img, 8, 9, cork[4])
    set_px(img, 9, 9, cork[3])
    set_px(img, 8, 10, cork[3])
    set_px(img, 9, 10, cork[2])
    set_px(img, 5, 10, cork[4])
    set_px(img, 5, 11, cork[3])

    # Deep vertical crack and cork pitting texture on buoy body (y=12..17)
    set_px(img, 7, 12, cork[0])
    set_px(img, 7, 13, cork[0])
    set_px(img, 8, 13, cork[1])
    set_px(img, 8, 14, cork[0])
    set_px(img, 8, 15, cork[0])
    set_px(img, 7, 16, cork[0])
    set_px(img, 6, 14, cork[5])
    set_px(img, 4, 15, cork[2])
    set_px(img, 11, 14, cork[1])
    set_px(img, 5, 17, cork[5])

    # Black iron band cinched around its swollen base (y=18..21)
    for y in range(18, 22):
        x0, x1 = widths[y]
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y in (18, 21):
                set_px(img, x, y, iron[0])
            else:
                if x <= 4:
                    col = iron[4]
                elif x <= 8:
                    col = iron[3]
                elif x <= 11:
                    col = iron[2]
                else:
                    col = iron[1]
                set_px(img, x, y, col)
    # Rivets on the black iron band
    set_px(img, 3, 19, iron[6])
    set_px(img, 7, 19, iron[5])
    set_px(img, 11, 19, iron[4])

    # Heavy chain coil resting around base (y=22..29)
    # Draw interlocking chunky chain links in two overlapping coils
    chain_links = [
        (1, 23, 5, 26),
        (4, 24, 9, 27),
        (8, 24, 13, 27),
        (11, 23, 14, 26),
        (2, 26, 7, 29),
        (6, 27, 11, 30),
        (10, 26, 14, 29),
    ]
    for lx0, ly0, lx1, ly1 in chain_links:
        for y in range(ly0, ly1 + 1):
            for x in range(lx0, lx1 + 1):
                is_edge = (x == lx0 or x == lx1 or y == ly0 or y == ly1)
                is_hole = (lx0 + 1 < x < lx1 - 1 and ly0 + 1 <= y <= ly1 - 1)
                if is_hole:
                    set_px(img, x, y, steel[0])
                elif is_edge:
                    set_px(img, x, y, steel[0])
                else:
                    if y == ly0 + 1 and x < lx1 - 1:
                        set_px(img, x, y, steel[5] if x < 8 else steel[4])
                    else:
                        set_px(img, x, y, steel[3] if x < 9 else steel[2])

    return img

def draw_sieve():
    # fa-ore-sieve: exactly 32x32 px.
    # A coarse square iron screen leans on two hinged legs,
    # with several gray stones caught along its low front lip and one large gap in the rusty grid.
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    iron = PAL["kuro"]
    steel = PAL["steel"]
    rust = PAL["brick"]
    wood = PAL["wood"]
    stone = PAL["stone"]
    shadow = PAL["ink"][0]

    # Contact shadows under back hinged legs and front base lip
    fill_rect(img, 4, 14, 8, 16, shadow)
    fill_rect(img, 24, 14, 28, 16, shadow)
    fill_rect(img, 2, 28, 29, 30, shadow)
    fill_rect(img, 4, 31, 27, 31, shadow)

    # Two hinged legs at the top/back corners supporting the tilted screen
    # Left back leg (x=4..7, y=4..15)
    fill_rect(img, 4, 5, 7, 15, iron[0])
    fill_rect(img, 5, 6, 6, 14, iron[3])
    set_px(img, 5, 6, iron[5])
    set_px(img, 5, 7, iron[5])
    # Right back leg (x=25..28, y=4..15)
    fill_rect(img, 25, 5, 28, 15, iron[0])
    fill_rect(img, 26, 6, 27, 14, iron[2])
    set_px(img, 26, 6, iron[4])

    # Leaned coarse square iron screen frame in 3/4 view
    # Top bar: y=3..5, x=5..26
    # Bottom front lip: y=24..29, x=2..29
    # Side bars taper slightly outward from x=5..26 at top to x=2..29 at bottom for solid 3/4 perspective

    # First draw the rusty iron grid interior (y=5..24)
    for y in range(5, 25):
        t = (y - 5) / 19.0
        left_x = int(round(5 - 3 * t))
        right_x = int(round(26 + 3 * t))

        # Horizontal wire bars every 3 pixels: y in (8, 11, 14, 17, 20, 23)
        is_hbar = (y in (8, 11, 14, 17, 20, 23))

        for x in range(left_x + 2, right_x - 1):
            # Vertical wire bars every 3 pixels: x in (8, 11, 14, 17, 20, 23, 26)
            is_vbar = (x in (8, 11, 14, 17, 20, 23))

            # Large torn gap in the rusty grid around center-right (x=15..22, y=10..17)
            in_gap = (15 <= x <= 21 and 10 <= y <= 16)
            if in_gap:
                # Jagged bent wire ends around the periphery of the gap
                if (x == 15 and y == 11) or (x == 21 and y == 14) or (x == 17 and y == 10) or (x == 20 and y == 16):
                    set_px(img, x, y, rust[4])
                    set_px(img, x, y + 1, iron[0])
                continue

            if is_hbar or is_vbar:
                # Rusty grid wire pixel
                if is_hbar and is_vbar:
                    # Intersection knot
                    col = rust[4] if (x + y) % 2 == 0 else steel[4]
                elif (x + y) % 3 == 0:
                    col = rust[3]
                elif (x + y) % 3 == 1:
                    col = iron[3]
                else:
                    col = rust[2]
                set_px(img, x, y, col)
                # 1px dark underside outline on wires for crispness
                if y + 1 <= 24 and not (15 <= x <= 21 and 10 <= y + 1 <= 16):
                    set_px(img, x, y + 1, iron[0])

    # Draw heavy iron frame rails around the grid
    for y in range(3, 27):
        t = max(0.0, min(1.0, (y - 4) / 20.0))
        left_x = int(round(5 - 3 * t))
        right_x = int(round(26 + 3 * t))

        # Left side rail (3px wide)
        set_px(img, left_x, y, iron[0])
        set_px(img, left_x + 1, y, iron[5] if y < 18 else iron[4])
        set_px(img, left_x + 2, y, iron[3] if y < 18 else rust[2])
        set_px(img, left_x + 3, y, iron[0])

        # Right side rail (3px wide)
        set_px(img, right_x - 3, y, iron[0])
        set_px(img, right_x - 2, y, iron[4] if y < 15 else iron[3])
        set_px(img, right_x - 1, y, iron[2] if y < 15 else rust[1])
        set_px(img, right_x, y, iron[0])

    # Top frame rail (y=2..5, x=5..26) with hinged brackets
    fill_rect(img, 5, 2, 26, 5, iron[0])
    fill_rect(img, 6, 3, 25, 3, iron[5])
    fill_rect(img, 6, 4, 25, 4, iron[3])
    # Rust spots on top frame
    set_px(img, 12, 3, rust[4])
    set_px(img, 13, 4, rust[3])
    set_px(img, 20, 4, rust[2])

    # Hinges on top corners (x=5..8 and x=23..26, y=2..5)
    for hx in (5, 23):
        fill_rect(img, hx, 2, hx + 3, 5, steel[0])
        fill_rect(img, hx + 1, 3, hx + 2, 4, steel[4])
        set_px(img, hx + 1, 3, steel[6])

    # Low front lip at bottom (y=23..29, x=2..29) showing 3/4 top edge and front face depth
    fill_rect(img, 2, 23, 29, 29, iron[0])
    # Top rim of front lip (y=24)
    fill_rect(img, 3, 24, 28, 24, iron[5])
    # Front vertical face of lip (y=25..28)
    fill_rect(img, 3, 25, 28, 26, iron[3])
    fill_rect(img, 3, 27, 28, 28, iron[1])
    # Rusty patches and bolts on front face
    fill_rect(img, 9, 25, 12, 26, rust[3])
    fill_rect(img, 19, 26, 23, 27, rust[2])
    set_px(img, 4, 26, steel[5])
    set_px(img, 27, 26, steel[4])

    # Several gray stones caught along its low front lip (sitting at y=18..24 inside the lip)
    stones_spec = [
        (5, 19, 10, 23),   # Left stone
        (11, 20, 15, 24),  # Mid-left pebble
        (16, 18, 22, 23),  # Large center-right chunk of ore rock
        (22, 20, 26, 24),  # Right stone
    ]
    for sx0, sy0, sx1, sy1 in stones_spec:
        for y in range(sy0, sy1 + 1):
            for x in range(sx0, sx1 + 1):
                # Round corners slightly
                if (x in (sx0, sx1) and y in (sy0, sy1)):
                    continue
                if x == sx0 or x == sx1 or y == sy0 or y == sy1:
                    set_px(img, x, y, stone[0])
                else:
                    if y == sy0 + 1 and x <= sx0 + 2:
                        col = stone[6]
                    elif y <= sy0 + 2 and x < sx1 - 1:
                        col = stone[5]
                    elif y == sy1 - 1 or x == sx1 - 1:
                        col = stone[2]
                    else:
                        col = stone[4]
                    set_px(img, x, y, col)

    return img

def main():
    if len(sys.argv) < 2:
        out_dir = pathlib.Path(".")
    else:
        out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-dungeon-drag-sledge": draw_sledge(),
        "fa-cracked-chain-buoy": draw_buoy(),
        "fa-ore-sieve": draw_sieve(),
    }

    expected_sizes = {
        "fa-dungeon-drag-sledge": (48, 16),
        "fa-cracked-chain-buoy": (16, 32),
        "fa-ore-sieve": (32, 32),
    }

    for name, img in sprites.items():
        if img.size != expected_sizes[name]:
            raise ValueError(f"{name}: Expected size {expected_sizes[name]}, got {img.size}")
        validate_sprite(img, name)
        img.save(os.path.join(out_dir, f"{name}.png"), "PNG")

if __name__ == "__main__":
    main()