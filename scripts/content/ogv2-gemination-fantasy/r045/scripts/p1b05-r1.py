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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def new_layer(w=32, h=32):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, col)


def enforce_outline(layer, outline_col):
    w, h = layer.size
    px = layer.load()
    to_outline = []
    for y in range(h):
        for x in range(w):
            if px[x, y][3] == 255:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if nx < 0 or nx >= w or ny < 0 or ny >= h or px[nx, ny][3] == 0:
                        to_outline.append((x, y))
                        break
    for x, y in to_outline:
        px[x, y] = outline_col


def composite(dst, src):
    w, h = dst.size
    dpx = dst.load()
    spx = src.load()
    for y in range(h):
        for x in range(w):
            if spx[x, y][3] == 255:
                dpx[x, y] = spx[x, y]


def validate_sprite(img, expected_size=(32, 32)):
    if img.mode != "RGBA" or img.size != expected_size:
        raise ValueError(f"Invalid mode/size: {img.mode} {img.size}")
    px = img.load()
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")
    if opaque_count == 0:
        raise ValueError("Sprite is completely transparent")


def draw_shield_backpack_chair():
    """
    fa-shield-backpack-chair (32x32):
    A broad red kite shield forms the back of a squat folding chair,
    with a tan sling seat stretched between crossed oak legs.
    """
    canvas = new_layer(32, 32)
    red = PAL["red"]
    wood = PAL["wood"]
    cream = PAL["cream"]
    steel = PAL["steel"]
    cha = PAL["cha"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Opaque soft contact shadow on the ground
    hline(canvas, 7, 24, 27, pave[0])
    hline(canvas, 5, 26, 28, pave[0])
    hline(canvas, 7, 24, 28, ink[0])
    hline(canvas, 4, 27, 29, pave[0])
    hline(canvas, 6, 25, 29, ink[0])
    hline(canvas, 5, 10, 30, pave[0])
    hline(canvas, 21, 26, 30, pave[0])

    # 2. Leather backpack shoulder loops peeking at the sides of the shield
    straps = new_layer()
    for y in range(6, 13):
        hline(straps, 3, 5, y, cha[4] if y < 10 else cha[3])
        hline(straps, 26, 28, y, cha[3] if y < 10 else cha[2])
    enforce_outline(straps, cha[0])
    put(straps, 4, 6, steel[5])
    put(straps, 27, 6, steel[4])
    composite(canvas, straps)

    # 3. Broad red kite shield forming the chair backrest (top bevel + curved body + lower kite point)
    shield = new_layer()
    kite_spans = {
        1: (10, 21),
        2: (7, 24),
        3: (5, 26),
        4: (5, 26),
        5: (5, 26),
        6: (5, 26),
        7: (5, 26),
        8: (5, 26),
        9: (6, 25),
        10: (6, 25),
        11: (6, 25),
        12: (7, 24),
        13: (7, 24),
        14: (8, 23),
        15: (8, 23),
        16: (9, 22),
        17: (9, 22),
        18: (10, 21),
        19: (10, 21),
        20: (11, 20),
        21: (11, 20),
        22: (12, 19),
        23: (13, 18),
        24: (14, 17),
        25: (15, 16),
    }
    for y, (x1, x2) in kite_spans.items():
        for x in range(x1, x2 + 1):
            if y == 2:
                # 3/4 top bevel of the thick kite shield
                c = red[5] if x <= 18 else red[4]
            elif y == 3:
                c = red[5] if x <= 11 else (red[4] if x <= 20 else red[3])
            elif y >= 19:
                # Shaded lower kite tip behind/underneath the sling seat
                c = red[2] if x <= 15 else red[1]
            else:
                if x <= 9:
                    c = red[4]
                elif x <= 18:
                    c = red[3]
                elif x <= 22:
                    c = red[2]
                else:
                    c = red[1]
                # Subtle top-left specular curve & painted vertical spine ridge
                if 4 <= y <= 7 and 7 <= x <= 9:
                    c = red[5]
                if x == 15 and 4 <= y <= 12:
                    c = red[4]
                elif x == 16 and 4 <= y <= 12:
                    c = red[2]
            put(shield, x, y, c)

    enforce_outline(shield, red[0])

    # Shield central steel boss & rim rivets
    put(shield, 8, 4, steel[5])
    put(shield, 23, 4, steel[4])
    put(shield, 7, 8, steel[5])
    put(shield, 24, 8, steel[3])
    hline(shield, 15, 16, 6, steel[5])
    put(shield, 14, 7, steel[5])
    put(shield, 15, 7, steel[6])
    put(shield, 16, 7, steel[4])
    put(shield, 17, 7, steel[2])
    put(shield, 15, 8, steel[3])
    put(shield, 16, 8, steel[1])
    composite(canvas, shield)

    # 4. Rear oak legs extending down behind the front crossed X-legs
    rear_legs = new_layer()
    for y in range(19, 28):
        hline(rear_legs, 8, 10, y, wood[2])
        hline(rear_legs, 21, 23, y, wood[1])
    enforce_outline(rear_legs, wood[0])
    composite(canvas, rear_legs)

    # 5. Left & right oak side rails coming forward in 3/4 view from the shield
    rails = new_layer()
    for y in range(11, 20):
        # Left rail shifts from x=6..8 at back (y=11) to x=4..6 at front (y=19)
        lx = 6 - (y - 11) // 4
        put(rails, lx, y, wood[0])
        put(rails, lx + 1, y, wood[6] if y >= 17 else wood[5])
        put(rails, lx + 2, y, wood[4] if y >= 17 else wood[3])
        put(rails, lx + 3, y, wood[0])
        # Right rail shifts from x=23..25 at back (y=11) to x=25..27 at front (y=19)
        rx = 22 + (y - 11) // 4
        put(rails, rx, y, wood[0])
        put(rails, rx + 1, y, wood[4] if y >= 17 else wood[3])
        put(rails, rx + 2, y, wood[2])
        put(rails, rx + 3, y, wood[0])
    hline(rails, 6, 9, 11, wood[0])
    hline(rails, 22, 25, 11, wood[0])
    # Front end-grain dowels of the oak rails
    hline(rails, 4, 7, 19, wood[0])
    put(rails, 5, 18, wood[5])
    put(rails, 6, 18, wood[3])
    hline(rails, 24, 27, 19, wood[0])
    put(rails, 25, 18, wood[3])
    put(rails, 26, 18, wood[2])
    composite(canvas, rails)

    # 6. Tan sling seat stretched between the oak side rails (wide 3/4 top plane, sagging center)
    sling = new_layer()
    for x in range(5, 27):
        dist = abs(x - 15.5)
        if dist <= 3.5:
            y_back, y_front = 13, 20
        elif dist <= 6.5:
            y_back, y_front = 12, 19
        else:
            y_back, y_front = 12, 18

        # Clip back corners so the canvas wraps cleanly over the angled side rails
        if x == 5 or x == 26:
            y_back = 14
            y_front = 17
        elif x == 6 or x == 25:
            y_back = 13
            y_front = 18

        for y in range(y_back, y_front + 1):
            if x <= 7:
                c = cream[4]
            elif x <= 11:
                # Left inner slope tilts away from top-left light
                c = cream[3]
            elif x <= 14:
                # Bottom trough of sagging canvas sling
                c = cream[2] if (x + y) % 3 != 0 else cream[3]
            elif x <= 17:
                # Rising slope facing up-left toward light
                c = cream[4]
            elif x <= 23:
                # Direct top-left lit canvas slope
                c = cream[5]
                if 19 <= x <= 21 and 14 <= y <= 16 and (x + y) % 2 == 0:
                    c = cream[6]
            else:
                c = cream[4] if x == 24 else cream[3]

            # Front rolled canvas hem thickness
            if y == y_front - 1:
                c = cream[2] if x <= 15 else (cream[3] if x <= 21 else cream[1])
            put(sling, x, y, c)

    enforce_outline(sling, cream[0])
    composite(canvas, sling)

    # 7. Crossed oak legs in front (Beam B from top-right to bottom-left, Beam A overlapping top-left to bottom-right)
    beam_b = new_layer()
    for x in range(5, 27):
        yc = int(round(19 + (26 - x) * 8.0 / 21.0))
        in_shadow = 13 <= x <= 18
        put(beam_b, x, yc - 1, wood[0])
        put(beam_b, x, yc, wood[2] if in_shadow else (wood[4] if x < 13 else wood[3]))
        put(beam_b, x, yc + 1, wood[1] if in_shadow else wood[2])
        put(beam_b, x, yc + 2, wood[0])
    vline(beam_b, 4, 27, 28, wood[0])
    vline(beam_b, 27, 19, 20, wood[0])
    composite(canvas, beam_b)

    beam_a = new_layer()
    for x in range(5, 27):
        yc = int(round(19 + (x - 5) * 8.0 / 21.0))
        top_c = wood[6] if x <= 12 else (wood[5] if x <= 20 else wood[4])
        bot_c = wood[4] if x <= 13 else (wood[3] if x <= 21 else wood[2])
        put(beam_a, x, yc - 1, wood[0])
        put(beam_a, x, yc, top_c)
        put(beam_a, x, yc + 1, bot_c)
        put(beam_a, x, yc + 2, wood[0])
    vline(beam_a, 4, 19, 20, wood[0])
    vline(beam_a, 27, 27, 28, wood[0])
    # Steel pivot pin at center X-cross
    put(beam_a, 15, 23, steel[6])
    put(beam_a, 16, 23, steel[4])
    put(beam_a, 15, 24, steel[3])
    put(beam_a, 16, 24, steel[1])
    composite(canvas, beam_a)

    return canvas


def draw_tunnel_blanket_pannier():
    """
    fa-tunnel-blanket-pannier (32x32):
    A flat-bottomed wicker back basket stands upright with two thick gray blanket rolls
    protruding at different heights above its leather shoulder straps.
    """
    canvas = new_layer(32, 32)
    straw = PAL["straw"]
    conc = PAL["concrete"]
    pave = PAL["pavement"]
    cha = PAL["cha"]
    steel = PAL["steel"]
    wood = PAL["wood"]
    ink = PAL["ink"]

    # 1. Flat-bottomed opaque contact shadow
    hline(canvas, 5, 26, 28, pave[0])
    hline(canvas, 4, 27, 29, pave[0])
    hline(canvas, 6, 25, 29, ink[0])
    hline(canvas, 6, 25, 30, pave[0])
    hline(canvas, 8, 23, 30, ink[0])

    # 2. Rear rim & dark open hollow of the wicker basket behind the blanket rolls
    back_rim = new_layer()
    for y in range(10, 15):
        for x in range(5, 27):
            if y == 10 and (x < 7 or x > 24):
                put(back_rim, x, y, (0, 0, 0, 0))
            elif 11 <= y <= 14 and 7 <= x <= 24:
                put(back_rim, x, y, wood[0])
            else:
                put(back_rim, x, y, straw[4] if x < 16 else straw[2])
    enforce_outline(back_rim, straw[0])
    composite(canvas, back_rim)

    # 3. Taller left gray blanket roll (protruding high: y=1..15, x=7..15)
    roll_left = new_layer()
    for y in range(1, 16):
        if y == 1:
            x1, x2 = 9, 13
        elif y == 2:
            x1, x2 = 8, 14
        else:
            x1, x2 = 7, 15
        for x in range(x1, x2 + 1):
            if y <= 5:
                # 3/4 coiled top plane of left roll
                c = conc[5] if x <= 12 else conc[4]
                if y == 2 and 9 <= x <= 11:
                    c = conc[6]
                # Coiled spiral groove on top face
                if (y == 3 and 10 <= x <= 12) or (y == 4 and x in (9, 13)):
                    c = conc[1]
                elif y == 4 and 10 <= x <= 12:
                    c = conc[5]
                elif y == 5 and 9 <= x <= 13:
                    c = conc[2]
            else:
                # Vertical wool cylinder shaded from top-left light
                if x <= 8:
                    c = conc[4]
                elif x <= 10:
                    c = conc[6] if y <= 8 and x == 9 else conc[5]
                elif x == 11:
                    c = conc[4]
                elif x == 12:
                    # Rolled blanket vertical edge seam
                    c = conc[2] if y % 2 == 0 else conc[3]
                elif x == 13:
                    c = conc[3]
                else:
                    c = conc[2]
            put(roll_left, x, y, c)
    enforce_outline(roll_left, conc[0])
    # Snug leather cinch cord on taller blanket roll
    hline(roll_left, 8, 10, 9, cha[4])
    hline(roll_left, 11, 12, 9, cha[3])
    hline(roll_left, 13, 14, 9, cha[1])
    put(roll_left, 7, 9, cha[0])
    put(roll_left, 15, 9, cha[0])
    composite(canvas, roll_left)

    # 4. Shorter right gray blanket roll (protruding 4px lower: y=5..15, x=16..24)
    roll_right = new_layer()
    for y in range(5, 16):
        if y == 5:
            x1, x2 = 18, 22
        elif y == 6:
            x1, x2 = 17, 23
        else:
            x1, x2 = 16, 24
        for x in range(x1, x2 + 1):
            if y <= 9:
                # 3/4 coiled top plane of shorter right roll
                c = pave[5] if x <= 21 else pave[4]
                if y == 6 and 18 <= x <= 20:
                    c = pave[6]
                # Spiral groove on top face
                if (y == 7 and 19 <= x <= 21) or (y == 8 and x in (18, 22)):
                    c = pave[1]
                elif y == 8 and 19 <= x <= 21:
                    c = pave[5]
                elif y == 9 and 18 <= x <= 22:
                    c = pave[2]
            else:
                # Vertical gray blanket cylinder with slight cast shadow from taller left roll
                if x == 17:
                    c = pave[3]
                elif x <= 19:
                    c = pave[5]
                elif x == 20:
                    c = pave[4]
                elif x == 21:
                    c = pave[2]
                elif x == 22:
                    c = pave[3]
                else:
                    c = pave[1]
            put(roll_right, x, y, c)
    enforce_outline(roll_right, pave[0])
    # Snug cinch cord peeking above the rim on shorter roll
    hline(roll_right, 17, 19, 12, cha[4])
    hline(roll_right, 20, 21, 12, cha[3])
    hline(roll_right, 22, 23, 12, cha[1])
    put(roll_right, 16, 12, cha[0])
    put(roll_right, 24, 12, cha[0])
    composite(canvas, roll_right)

    # 5. Upright flat-bottomed wicker basket body + braided front rim (y=13..29, x=5..26)
    basket = new_layer()
    # Front braided lip curving 1px forward in 3/4 perspective
    for x in range(5, 27):
        rim_top = 13 if (x <= 7 or x >= 24) else 14
        for dy in range(3):
            y = rim_top + dy
            if dy == 1:
                twist = (x + y) % 2 == 0
                if x <= 12:
                    c = straw[5] if twist else straw[4]
                elif x <= 19:
                    c = straw[4] if twist else straw[3]
                else:
                    c = straw[3] if twist else straw[2]
            else:
                c = straw[3] if x <= 14 else straw[2]
            put(basket, x, y, c)

    # Upright woven wicker walls down to flat reinforced base
    for y in range(16, 30):
        if y == 29:
            x1, x2 = 7, 24
        else:
            x1, x2 = 6, 25
        for x in range(x1, x2 + 1):
            if y == 16 and 8 <= x <= 23:
                # Underside shadow of braided front rim
                c = straw[1] if x >= 18 else straw[2]
            elif y == 27:
                # Braided flat-bottom foot hoop (upper row)
                c = straw[4] if x <= 12 else (straw[3] if x <= 19 else straw[2])
            elif y >= 28:
                # Flat bottom base band
                c = straw[3] if x <= 11 else (straw[2] if x <= 18 else straw[1])
            else:
                # Staggered horizontal-over-vertical wicker basketweave
                is_stake_dip = ((x + (y % 2) * 2) % 4) == 0
                if x <= 11:
                    c = straw[3] if is_stake_dip else (straw[5] if y % 2 == 0 else straw[4])
                elif x <= 19:
                    c = straw[2] if is_stake_dip else (straw[4] if y % 2 == 0 else straw[3])
                else:
                    c = straw[1] if is_stake_dip else (straw[3] if y % 2 == 0 else straw[2])
            put(basket, x, y, c)

    enforce_outline(basket, straw[0])
    # Crisp shadow line directly below the braided front rim overhang
    hline(basket, 7, 15, 16, straw[1])
    hline(basket, 16, 24, 16, straw[0])
    # Crisp horizontal crease above flat-bottomed foot-ring
    hline(basket, 7, 17, 27, straw[4])
    hline(basket, 18, 24, 27, straw[2])
    composite(canvas, basket)

    # 6. Two curved leather shoulder straps with steel buckles mounted below the rim
    # Cast shadow on wicker under the arched shoulder straps
    vline(canvas, 11, 19, 24, straw[1])
    vline(canvas, 19, 19, 24, straw[1])

    left_strap = new_layer()
    for y in range(16, 28):
        sx = 7 if 19 <= y <= 24 else 8
        put(left_strap, sx, y, cha[0])
        put(left_strap, sx + 1, y, cha[5])
        put(left_strap, sx + 2, y, cha[4])
        put(left_strap, sx + 3, y, cha[0])
    hline(left_strap, 8, 11, 16, cha[0])
    hline(left_strap, 8, 11, 27, cha[0])
    # Rivets & buckle on left strap
    put(left_strap, 9, 17, steel[6])
    put(left_strap, 9, 26, steel[4])
    put(left_strap, 7, 22, steel[6])
    put(left_strap, 8, 22, steel[5])
    put(left_strap, 9, 22, steel[4])
    put(left_strap, 10, 22, steel[2])
    put(left_strap, 7, 23, steel[4])
    put(left_strap, 8, 23, cha[2])
    put(left_strap, 9, 23, cha[3])
    put(left_strap, 10, 23, steel[1])
    composite(canvas, left_strap)

    right_strap = new_layer()
    for y in range(16, 28):
        sx = 21 if 19 <= y <= 24 else 20
        put(right_strap, sx, y, cha[0])
        put(right_strap, sx + 1, y, cha[4])
        put(right_strap, sx + 2, y, cha[2])
        put(right_strap, sx + 3, y, cha[0])
    hline(right_strap, 20, 23, 16, cha[0])
    hline(right_strap, 20, 23, 27, cha[0])
    # Rivets & buckle on right strap
    put(right_strap, 22, 17, steel[5])
    put(right_strap, 22, 26, steel[3])
    put(right_strap, 21, 22, steel[5])
    put(right_strap, 22, 22, steel[4])
    put(right_strap, 23, 22, steel[3])
    put(right_strap, 24, 22, steel[1])
    put(right_strap, 21, 23, steel[3])
    put(right_strap, 22, 23, cha[2])
    put(right_strap, 23, 23, cha[1])
    put(right_strap, 24, 23, steel[1])
    composite(canvas, right_strap)

    return canvas


def draw_giants_corkscrew_stool():
    """
    fa-giants-corkscrew-stool (32x32):
    One thick corkscrew of pale stone supports a dark octagonal seat,
    with a deep open notch between the turns above a broad foot.
    """
    canvas = new_layer(32, 32)
    conc = PAL["concrete"]
    kuro = PAL["kuro"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Opaque contact shadow beneath the broad pale stone foot
    hline(canvas, 5, 26, 28, pave[0])
    hline(canvas, 4, 27, 29, pave[0])
    hline(canvas, 6, 25, 29, ink[0])
    hline(canvas, 7, 24, 30, pave[0])
    hline(canvas, 10, 21, 30, ink[0])

    # 2. Pale stone thick corkscrew column + deep open notch between turns + broad foot
    stone_body = new_layer()
    # Silhouette spans per row y=11..29:
    # Turn 1 juts left (x=7 at y=14..15), sweeps down-right to x=24 (y=17..19),
    # leaving a deep 8px open notch on the left (x=15 at y=18..19) above Turn 2 (x=8 at y=22..23),
    # which then flares out into the 20px-wide broad foot (x=6..25 at y=26..28).
    stone_spans = {
        11: (9, 21),
        12: (8, 20),
        13: (7, 19),
        14: (7, 20),
        15: (7, 22),
        16: (8, 23),
        17: (11, 24),
        18: (15, 24),
        19: (15, 24),
        20: (11, 23),
        21: (9, 21),
        22: (8, 19),
        23: (8, 20),
        24: (9, 22),
        25: (7, 24),
        26: (6, 25),
        27: (6, 25),
        28: (6, 25),
        29: (8, 23),
    }

    for y, (x1, x2) in stone_spans.items():
        for x in range(x1, x2 + 1):
            if y <= 13:
                # Cast shadow under the overhanging dark octagonal seat, lit on upper-left bulge
                c = conc[5] if x <= 10 else (conc[2] if x <= 17 else conc[1])
            elif y == 14:
                c = conc[6] if x <= 11 else (conc[5] if x <= 16 else conc[4])
            elif y == 15:
                # Upper ridge of thick diagonal stone turn catching top-left light
                if x <= 10:
                    c = conc[5]
                elif x <= 13:
                    c = conc[4]
                elif x <= 18:
                    c = conc[6]
                else:
                    c = conc[5]
            elif y == 16:
                if x <= 13:
                    c = conc[2]
                elif x <= 16:
                    c = conc[4]
                elif x <= 20:
                    c = conc[5]
                else:
                    c = conc[4]
            elif y == 17:
                if x <= 16:
                    c = conc[2]
                elif x <= 19:
                    c = conc[4]
                elif x <= 22:
                    c = conc[5]
                else:
                    c = conc[3]
            elif y == 18:
                # Deep open notch on left; right bulge foreground turn overlapping inner twist
                if x <= 17:
                    c = conc[1]
                elif x <= 21:
                    c = conc[4]
                elif x == 22:
                    c = conc[3]
                else:
                    c = conc[2]
            elif y == 19:
                if x <= 17:
                    c = conc[2]
                elif x <= 20:
                    c = conc[1]
                else:
                    c = conc[2]
            elif y == 20:
                # Lower Turn 2 emerging forward-left beneath the open notch
                if x <= 17:
                    c = conc[5]
                elif x <= 20:
                    c = conc[3]
                else:
                    c = conc[1]
            elif y == 21:
                # Bright top-left highlight on lower turn right below the open notch
                if x <= 14:
                    c = conc[6]
                elif x <= 17:
                    c = conc[5]
                elif x <= 19:
                    c = conc[3]
                else:
                    c = conc[2]
            elif y == 22:
                if x <= 12:
                    c = conc[5]
                elif x <= 16:
                    c = conc[4]
                else:
                    c = conc[2]
            elif y == 23:
                if x <= 10:
                    c = conc[4]
                elif x <= 15:
                    c = conc[5]
                elif x <= 17:
                    c = conc[4]
                else:
                    c = conc[3]
            elif y == 24:
                # Lower twist settling onto the broad foot collar
                if x <= 11:
                    c = conc[2]
                elif x <= 15:
                    c = conc[4]
                elif x <= 19:
                    c = conc[3]
                else:
                    c = conc[2]
            elif y == 25:
                # Broad stone foot 3/4 top plane
                c = conc[6] if x <= 13 else (conc[5] if x <= 18 else conc[4])
            elif y == 26:
                # Broad stone foot front-top bevel
                c = conc[6] if x <= 12 else (conc[5] if x <= 17 else (conc[4] if x <= 21 else conc[3]))
            elif y == 27:
                # Broad stone foot vertical plinth face
                if x <= 10:
                    c = conc[5]
                elif x <= 15:
                    c = conc[4]
                elif x <= 19:
                    c = conc[3]
                elif x <= 22:
                    c = conc[2]
                else:
                    c = conc[1]
            else:
                # y == 28..29 lower stone plinth
                if x <= 11:
                    c = conc[4]
                elif x <= 16:
                    c = conc[3]
                elif x <= 20:
                    c = conc[2]
                else:
                    c = conc[1]
            put(stone_body, x, y, c)

    enforce_outline(stone_body, conc[0])

    # Internal helical overlap groove separating foreground upper coil from receding lower twist
    put(stone_body, 14, 17, conc[1])
    put(stone_body, 15, 17, conc[1])
    put(stone_body, 17, 18, conc[0])
    put(stone_body, 18, 18, conc[0])
    put(stone_body, 19, 19, conc[0])
    put(stone_body, 20, 19, conc[0])
    put(stone_body, 21, 20, conc[0])
    # Subtle neck seam & weathered stone chisel details on the broad foot
    hline(stone_body, 10, 13, 24, conc[2])
    hline(stone_body, 18, 21, 24, conc[1])
    put(stone_body, 14, 27, conc[2])
    put(stone_body, 14, 28, conc[1])
    composite(canvas, stone_body)

    # 3. Dark octagonal seat in 3/4 top-down view (y=2..12, x=5..26)
    # Top plane occupies y=2..9 (8px tall), 3 front octagonal bevel facets occupy y=7..12 (3px thick)
    seat = new_layer()
    top_spans = {
        2: (11, 20),
        3: (9, 22),
        4: (7, 24),
        5: (5, 26),
        6: (5, 26),
        7: (7, 24),
        8: (9, 22),
        9: (11, 20),
    }
    full_spans = {
        2: (11, 20),
        3: (9, 22),
        4: (7, 24),
        5: (5, 26),
        6: (5, 26),
        7: (5, 26),
        8: (5, 26),
        9: (5, 26),
        10: (7, 24),
        11: (9, 22),
        12: (11, 20),
    }

    for y, (x1, x2) in full_spans.items():
        for x in range(x1, x2 + 1):
            in_top = y in top_spans and top_spans[y][0] <= x <= top_spans[y][1]
            if in_top:
                tx1, tx2 = top_spans[y]
                # Top octagonal surface with top-left bevel highlight & subtle carved ring
                if y == 3 and x <= 18:
                    c = kuro[5]
                elif x <= tx1 + 1 and y <= 8:
                    c = kuro[5]
                elif y == 9:
                    # Front bevel ridge separating top octagonal plane from front facet
                    c = kuro[5] if x <= 16 else kuro[4]
                else:
                    c = kuro[4] if x <= 18 else kuro[3]
                    # Subtle carved inner octagonal ring detail on the giant's seat
                    if (y == 4 and 12 <= x <= 18) or (y == 7 and 12 <= x <= 18):
                        c = kuro[3] if y == 4 else kuro[5]
                    elif y in (5, 6) and x == 10:
                        c = kuro[3]
                    elif y in (5, 6) and x == 21:
                        c = kuro[4]
            else:
                # 3 vertical octagonal side facets below the top plane
                if x <= 10:
                    # Front-left angled facet (catching partial top-left light)
                    c = kuro[3]
                elif x <= 20:
                    # Front-center flat facet
                    c = kuro[2]
                else:
                    # Front-right angled facet (in shadow)
                    c = kuro[1]
            put(seat, x, y, c)

    enforce_outline(seat, kuro[0])
    # Crisp vertical facet edges between the 3 front octagonal faces
    vline(seat, 11, 10, 11, kuro[3])
    vline(seat, 20, 10, 11, kuro[1])
    composite(canvas, seat)

    return canvas


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-shield-backpack-chair": draw_shield_backpack_chair(),
        "fa-tunnel-blanket-pannier": draw_tunnel_blanket_pannier(),
        "fa-giants-corkscrew-stool": draw_giants_corkscrew_stool(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (32, 32))
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()