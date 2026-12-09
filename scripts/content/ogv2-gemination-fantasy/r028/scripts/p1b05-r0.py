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
VALID_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in VALID_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: invalid palette RGB {(r, g, b)} at ({x}, {y})")


def draw_slipper_bath():
    """48x32 px: Four thick ivory petals form an oval bathing tub, with a high pointed
    petal at the back and a low pink-edged front lip exposing the blue water."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    cream = PAL["cream"]
    white = PAL["white"]
    kinari = PAL["kinari"]
    pink = PAL["pink"]
    glass = PAL["glass"]
    blue = PAL["blue"]
    pave = PAL["pavement"]

    cx = 23

    # 1. Soft opaque contact shadow on ground plane
    for y in range(25, 31):
        for x in range(5, 42):
            d = ((x - cx) / 18.0) ** 2 + ((y - 28.0) / 2.6) ** 2
            if d <= 0.55:
                put(img, x, y, pave[0])
            elif d <= 1.0:
                put(img, x, y, pave[1])

    # 2. High pointed back petal (x centered at 23, peaking at y=1)
    hw_back = {
        1: 0,
        2: 1,
        3: 2,
        4: 4,
        5: 6,
        6: 8,
        7: 10,
        8: 11,
        9: 12,
        10: 13,
        11: 13,
        12: 13,
        13: 13,
        14: 13,
        15: 12,
    }
    for y, hw in hw_back.items():
        x_min, x_max = cx - hw, cx + hw
        for x in range(x_min, x_max + 1):
            dx = x - cx
            adx = abs(dx)
            if y == 1 or adx == hw:
                put(img, x, y, cream[0])
            elif y <= 3 or adx >= hw - 2:
                # Thick 2px top/outer ivory petal rim
                if dx <= -2:
                    col = white[6] if adx == hw - 1 else cream[6]
                elif dx <= 2:
                    col = white[6] if y <= 3 else cream[6]
                elif dx <= 7:
                    col = cream[5]
                else:
                    col = cream[4] if adx == hw - 2 else cream[3]
                put(img, x, y, col)
            elif y == 4 or adx == hw - 3:
                # Inner rim bevel separating thick rim from concave bowl
                put(img, x, y, kinari[2] if dx < 0 else cream[4])
            else:
                # Concave inner backrest (left shaded, right catches top-left light)
                if dx == 0:
                    put(img, x, y, pink[5] if y <= 7 else kinari[4])
                elif dx < -5:
                    put(img, x, y, kinari[2])
                elif dx < -1:
                    put(img, x, y, kinari[3])
                elif dx <= 3:
                    put(img, x, y, kinari[4])
                elif dx <= 7:
                    put(img, x, y, kinari[5])
                else:
                    put(img, x, y, cream[6])

    # 3. Left & Right side petals (inner/back layer before water fill)
    side_outer_left = {
        6: 3,
        7: 2,
        8: 2,
        9: 2,
        10: 2,
        11: 2,
        12: 2,
        13: 2,
        14: 2,
        15: 2,
        16: 3,
        17: 3,
        18: 3,
        19: 4,
        20: 4,
        21: 5,
        22: 5,
        23: 6,
        24: 7,
        25: 9,
        26: 10,
        27: 12,
    }
    side_inner_back_left = {
        6: 4,
        7: 7,
        8: 10,
        9: 12,
        10: 13,
        11: 14,
        12: 14,
        13: 15,
        14: 15,
        15: 16,
        16: 16,
        17: 16,
        18: 16,
        19: 16,
        20: 16,
        21: 16,
        22: 16,
        23: 16,
        24: 16,
        25: 16,
        26: 16,
        27: 16,
    }
    for y in range(6, 28):
        xl0 = side_outer_left[y]
        xl1 = side_inner_back_left[y]
        # Left back fill
        for x in range(xl0, xl1 + 1):
            if y == 6 or x == xl0:
                put(img, x, y, cream[0])
            elif y <= 8:
                put(img, x, y, white[6] if x <= xl0 + 2 else cream[5])
            else:
                put(img, x, y, kinari[2] if x >= xl0 + 4 else cream[5])
        # Right back fill (mirrored around cx=23 -> 2*cx - x = 46 - x)
        xr0 = 46 - xl1
        xr1 = 46 - xl0
        for x in range(xr0, xr1 + 1):
            if y == 6 or x == xr1:
                put(img, x, y, cream[0])
            elif y <= 8:
                put(img, x, y, cream[4] if x >= xr1 - 2 else cream[5])
            else:
                put(img, x, y, cream[5] if x <= xr1 - 4 else cream[3])

    # Top seam outline along upper inner curve of side petals overlapping back petal
    for x, y in [(5, 7), (6, 7), (7, 7), (8, 8), (9, 8), (10, 8), (11, 9)]:
        put(img, x, y, cream[0])
        put(img, 46 - x, y, cream[0])

    # 4. Oval blue water surface (clear 3/4 top plane inside the petals)
    for y in range(9, 19):
        for x in range(6, 41):
            nx = (x - cx) / 16.5
            ny = (y - 13.6) / 4.6
            d = nx * nx + ny * ny
            if d <= 1.0:
                if y == 9 or (y == 10 and abs(x - cx) >= 9):
                    col = glass[2]
                elif d >= 0.80 and y <= 12:
                    col = glass[6] if (x + y) % 3 != 0 else blue[4]
                elif y <= 10 or (x <= 10 and y <= 13):
                    col = blue[3]
                elif y <= 12:
                    col = glass[4] if (x + y) % 2 == 0 else blue[4]
                elif y <= 14:
                    col = blue[4] if x < 16 else glass[5]
                else:
                    col = glass[5] if x < 28 else blue[5]
                put(img, x, y, col)

    # Crisp water surface ripples and specular sparkles
    hline(img, 14, 20, 12, glass[6])
    put(img, 16, 12, white[6])
    put(img, 17, 12, white[6])
    hline(img, 25, 31, 14, glass[6])
    put(img, 28, 14, white[6])
    hline(img, 18, 22, 15, glass[6])
    hline(img, 12, 16, 10, blue[2])

    # 5. Outer curled rims and convex bellies of Left & Right side petals wrapping the water
    side_wrap_left = {
        9: 6,
        10: 6,
        11: 6,
        12: 6,
        13: 6,
        14: 7,
        15: 8,
        16: 10,
        17: 13,
        18: 15,
        19: 15,
        20: 15,
        21: 15,
        22: 15,
        23: 15,
        24: 15,
        25: 15,
        26: 15,
        27: 15,
    }
    for y in range(9, 28):
        xl0 = side_outer_left[y]
        xl1 = side_wrap_left[y]
        prev_xl0 = side_outer_left.get(y - 1, xl0)
        next_xl0 = side_outer_left.get(y + 1, xl1 + 1)

        # Left petal outer body & thick 3/4 rolled rim
        for x in range(xl0, xl1 + 1):
            is_outer_edge = (x == xl0) or (y == 27) or (x < next_xl0 and y >= 18) or (x < prev_xl0)
            if is_outer_edge:
                put(img, x, y, cream[0])
            elif y <= 16 and x == xl1:
                put(img, x, y, kinari[1])
            elif y <= 15:
                # Rolled top rim plane on left petal
                if x <= xl0 + 1:
                    put(img, x, y, white[6])
                elif x <= xl0 + 3:
                    put(img, x, y, cream[6])
                else:
                    put(img, x, y, cream[5])
            else:
                # Convex lower-left ivory belly
                if y >= 25 or x >= xl1 - 1:
                    col = cream[3] if y < 26 else cream[2]
                elif x <= xl0 + 2 and y <= 21:
                    col = white[6]
                elif x <= xl0 + 4 and y <= 23:
                    col = cream[6]
                elif y <= 23:
                    col = cream[5]
                else:
                    col = cream[4]
                put(img, x, y, col)

        # Right petal outer body & thick 3/4 rolled rim (shaded side)
        xr0 = 46 - xl1
        xr1 = 46 - xl0
        prev_xr1 = 46 - prev_xl0
        next_xr1 = 46 - next_xl0
        for x in range(xr0, xr1 + 1):
            is_outer_edge = (x == xr1) or (y == 27) or (x > next_xr1 and y >= 18) or (x > prev_xr1)
            if is_outer_edge:
                put(img, x, y, cream[0])
            elif y <= 16 and x == xr0:
                put(img, x, y, cream[2])
            elif y <= 15:
                # Rolled top rim plane on right petal
                if x == xr0 + 1:
                    put(img, x, y, cream[5])
                elif x <= xr1 - 2:
                    put(img, x, y, cream[4])
                else:
                    put(img, x, y, cream[2])
            else:
                # Shaded lower-right convex belly
                if y >= 25:
                    col = cream[1]
                elif x >= xr1 - 2:
                    col = cream[1] if y >= 21 else cream[2]
                elif x >= xr1 - 4:
                    col = cream[2]
                elif y <= 20:
                    col = cream[4]
                else:
                    col = cream[3]
                put(img, x, y, col)

    # Birch-bark horizontal lenticel marks on left & right petals
    put(img, 5, 17, cream[2])
    put(img, 6, 17, cream[2])
    put(img, 7, 21, cream[2])
    put(img, 8, 21, cream[3])
    put(img, 40, 17, cream[1])
    put(img, 41, 17, cream[1])
    put(img, 38, 21, cream[1])
    put(img, 39, 21, cream[0])

    # 6. Fourth petal: wide low front petal with rolled pink-edged front lip
    for x in range(8, 39):
        dx = x - cx
        adx = abs(dx)

        # Dipping low front lip top profile exposing the blue water
        if adx >= 14:
            y_top = 14
        elif adx >= 12:
            y_top = 15
        elif adx >= 8:
            y_top = 16
        else:
            y_top = 17

        # Rounded lower petal boundary forming the oval tub base
        if adx <= 8:
            y_bot = 29
        elif adx <= 11:
            y_bot = 28
        elif adx <= 13:
            y_bot = 26 - (adx - 12)
        else:
            y_bot = 22 - (adx - 14) * 3

        if y_bot < y_top:
            continue

        for y in range(y_top, y_bot + 1):
            ry = y - y_top
            is_side_seam = (adx == 15) or (adx == 14 and y >= 20) or (adx == 13 and y >= 25) or (adx == 12 and y >= 27)
            if y == y_bot:
                put(img, x, y, cream[0])
            elif is_side_seam:
                put(img, x, y, pink[0] if ry <= 2 else cream[0])
            elif ry == 0:
                # Crisp pink rim inner border against the blue water
                put(img, x, y, pink[1] if dx > 4 else pink[2])
            elif ry == 1:
                # Top highlight of the plump rolled pink lip
                if dx < -3:
                    col = pink[5]
                elif dx <= 5:
                    col = pink[5] if adx % 3 != 0 else pink[4]
                else:
                    col = pink[4] if dx <= 10 else pink[3]
                put(img, x, y, col)
            elif ry == 2:
                # Front curve of the pink lip
                if dx < -2:
                    col = pink[4]
                elif dx <= 6:
                    col = pink[3]
                else:
                    col = pink[2]
                put(img, x, y, col)
            elif ry == 3:
                # Soft blush crease under the rolled pink lip transitioning into ivory
                if dx < -2:
                    col = kinari[4]
                elif dx <= 5:
                    col = kinari[3]
                else:
                    col = pink[1] if dx > 10 else kinari[2]
                put(img, x, y, col)
            else:
                # Plump ivory front petal body & molded birch base
                if y == y_bot - 1:
                    col = cream[2] if dx <= 2 else cream[1]
                elif y == y_bot - 2 and adx <= 9:
                    col = cream[3] if dx <= 0 else cream[2]
                elif dx < -5:
                    col = white[6] if ry <= 5 else cream[6]
                elif dx <= 1:
                    col = cream[6] if ry <= 6 else cream[5]
                elif dx <= 6:
                    col = cream[5] if ry <= 6 else cream[4]
                elif dx <= 10:
                    col = cream[4] if ry <= 5 else cream[3]
                else:
                    col = cream[3] if ry <= 5 else cream[2]
                put(img, x, y, col)

    # Subtle birch-bark dashes and center petal crease on the front ivory belly
    put(img, 16, 23, cream[3])
    put(img, 17, 23, cream[3])
    put(img, 18, 23, cream[4])
    put(img, 28, 25, cream[2])
    put(img, 29, 25, cream[2])
    put(img, 30, 25, cream[1])
    put(img, 23, 22, kinari[4])
    put(img, 23, 23, kinari[4])
    put(img, 23, 24, cream[4])

    # 1px drop shadow cast by front petal seam onto left & right side petals
    for y, xs in [(19, 9), (20, 9), (21, 10), (22, 10), (23, 10), (24, 11)]:
        put(img, xs - 1, y, cream[3])
        put(img, 46 - (xs - 1), y, cream[1])

    return img


def draw_acorn_postbox():
    """32x48 px: An upright acorn-shaped mailbox sits on a forked oak post, with a
    broad brown cap over a dark horizontal slot cut into the amber front."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    floorwood = PAL["floorwood"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    cha = PAL["cha"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Ground contact shadow under oak post
    for y in range(42, 47):
        for x in range(6, 26):
            d = ((x - 15.5) / 9.8) ** 2 + ((y - 44.3) / 2.3) ** 2
            if d <= 0.55:
                put(img, x, y, pave[0])
            elif d <= 1.0:
                put(img, x, y, pave[1])

    # 2. Back saddle of the oak fork behind the acorn's bottom tip
    for y in range(31, 36):
        hline(img, 11, 20, y, wood[1])
        hline(img, 12, 18, y, wood[2])

    # 3. Upright amber acorn body (x=6..25, y=13..33)
    nut_bounds = {}
    for y in range(13, 24):
        nut_bounds[y] = (6, 25)
    nut_bounds[24] = (7, 24)
    nut_bounds[25] = (7, 24)
    nut_bounds[26] = (8, 23)
    nut_bounds[27] = (8, 23)
    nut_bounds[28] = (9, 22)
    nut_bounds[29] = (10, 21)
    nut_bounds[30] = (11, 20)
    nut_bounds[31] = (13, 18)
    nut_bounds[32] = (14, 17)
    nut_bounds[33] = (15, 16)

    for y, (x0, x1) in nut_bounds.items():
        w_span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 33:
                put(img, x, y, floorwood[0])
                continue
            t = (x - x0) / w_span
            # Cylindrical top-left lit amber shading with subtle vertical shell ribs
            if y >= 31:
                col = orange[2] if t < 0.5 else floorwood[1]
            elif t < 0.14:
                col = orange[3]
            elif t < 0.34:
                col = orange[5] if (y <= 25 and 0.18 <= t <= 0.28) else orange[4]
            elif t < 0.58:
                col = orange[3] if x != 15 else orange[4]
            elif t < 0.78:
                col = orange[2]
            elif t < 0.90:
                col = orange[1]
            else:
                col = floorwood[1]
            put(img, x, y, col)

    # 4. Dark horizontal slot cut into the amber front (x=9..22, y=18..22)
    # Sculpted upper brow ridge catching light at y=18
    for x in range(10, 22):
        if x <= 14:
            put(img, x, 18, orange[5])
        elif x <= 18:
            put(img, x, 18, orange[4])
        else:
            put(img, x, 18, orange[3])

    # Overhanging dark slot top edge at y=19
    hline(img, 9, 22, 19, floorwood[0])

    # Deep dark recessed horizontal opening (y=20..21, x=10..21)
    for y in (20, 21):
        put(img, 9, y, floorwood[0])
        for x in range(10, 22):
            if y == 20 or x <= 18:
                put(img, x, y, darkwood[0])
            else:
                put(img, x, y, ink[0])
        put(img, 22, y, floorwood[1])

    # Lit bottom inner sill of the slot cutout at y=22 (shows 3/4 wall thickness)
    put(img, 9, 22, orange[2])
    for x in range(10, 22):
        if x <= 15:
            put(img, x, 22, orange[5])
        elif x <= 19:
            put(img, x, 22, orange[4])
        else:
            put(img, x, 22, orange[3])
    put(img, 22, 22, floorwood[1])

    # Subtle carved front flap contour and tiny brass latch below the slot
    hline(img, 11, 20, 28, orange[2])
    for y in range(24, 28):
        put(img, 10, y, orange[3])
        put(img, 21, y, orange[1])
    put(img, 15, 25, yellow[5])
    put(img, 16, 25, yellow[4])
    put(img, 15, 26, yellow[3])
    put(img, 16, 26, yellow[1])

    # 5. Forked oak post cradling the acorn (y=26..45)
    left_fork = {
        26: (6, 8),
        27: (5, 9),
        28: (5, 9),
        29: (5, 10),
        30: (6, 10),
        31: (6, 11),
        32: (7, 12),
        33: (8, 14),
        34: (9, 16),
    }
    for y, (lx0, lx1) in left_fork.items():
        # Left fork branch
        for x in range(lx0, lx1 + 1):
            if x == lx0 or x == lx1 or y == 26:
                put(img, x, y, wood[0])
            elif y == 27:
                # 3/4 top plane of left fork tip
                put(img, x, y, wood[6] if x <= lx0 + 2 else wood[5])
            else:
                if x == lx0 + 1:
                    col = wood[5] if y <= 31 else wood[4]
                elif x == lx0 + 2:
                    col = wood[4]
                else:
                    col = wood[3] if y <= 32 else wood[2]
                put(img, x, y, col)

        # Right fork branch (mirrored across 31 - x)
        rx0, rx1 = 31 - lx1, 31 - lx0
        for x in range(rx0, rx1 + 1):
            if x == rx0 or x == rx1 or y == 26:
                put(img, x, y, wood[0])
            elif y == 27:
                # 3/4 top plane of right fork tip
                put(img, x, y, wood[5] if x <= rx0 + 2 else wood[4])
            else:
                if x == rx0 + 1:
                    col = wood[4] if y <= 31 else wood[3]
                elif x <= rx1 - 2:
                    col = wood[2]
                else:
                    col = wood[1]
                put(img, x, y, col)

    # Trunk merging below the fork and flaring into rooted base (y=35..45)
    trunk_spans = {
        35: (10, 21),
        36: (11, 20),
        37: (12, 19),
        38: (12, 19),
        39: (12, 19),
        40: (12, 19),
        41: (12, 19),
        42: (11, 20),
        43: (10, 21),
        44: (9, 22),
    }
    for y, (tx0, tx1) in trunk_spans.items():
        for x in range(tx0, tx1 + 1):
            if x == tx0 or x == tx1:
                put(img, x, y, wood[0])
                continue
            # Deep shadow directly beneath acorn point at fork crotch
            if y == 35 and 14 <= x <= 17:
                put(img, x, y, wood[0] if x >= 15 else wood[1])
                continue
            rel = x - tx0
            span = tx1 - tx0
            if rel <= 2:
                col = wood[5] if (y + x) % 4 != 0 else wood[4]
            elif rel <= span // 2:
                col = wood[4] if x % 2 == 0 else wood[3]
            elif rel <= span - 3:
                col = wood[2] if (y % 3 != 0) else wood[3]
            else:
                col = wood[1]
            put(img, x, y, col)

    # Oak bark knot and gnarled 3/4 root toes at y=44..45
    put(img, 15, 39, wood[1])
    put(img, 14, 38, wood[5])
    for x in range(9, 23):
        if x in (9, 13, 18, 22):
            put(img, x, 44, wood[0])
    for x in (10, 11, 12, 14, 15, 16, 17, 19, 20, 21):
        put(img, x, 45, wood[0])
    put(img, 11, 44, wood[5])
    put(img, 15, 44, wood[4])
    put(img, 20, 44, wood[2])

    # 6. Broad brown scaly acorn cap (x=3..28, y=4..16) with 3/4 downward-curving front rim
    cap_cols = {}
    for x in range(3, 29):
        dx = abs(x - 15.5)
        if dx <= 3.5:
            yt, yb = 4, 16
        elif dx <= 5.5:
            yt, yb = 5, 15
        elif dx <= 7.5:
            yt, yb = 6, 15
        elif dx <= 8.5:
            yt, yb = 7, 14
        elif dx <= 9.5:
            yt, yb = 8, 14
        elif dx <= 10.5:
            yt, yb = 9, 13
        elif dx <= 11.5:
            yt, yb = 10, 13
        else:
            yt, yb = 11, 12
        cap_cols[x] = (yt, yb)

    # Cast shadow from overhanging cap onto top of amber nut
    for x in range(6, 26):
        _, yb = cap_cols[x]
        if x not in (6, 25):
            put(img, x, yb + 1, floorwood[0] if x >= 18 else floorwood[1])
            if x >= 14:
                put(img, x, yb + 2, orange[1] if x < 22 else floorwood[1])

    for x, (yt, yb) in cap_cols.items():
        prev_yt, prev_yb = cap_cols.get(x - 1, (yt + 2, yb - 2))
        next_yt, next_yb = cap_cols.get(x + 1, (yt + 2, yb - 2))
        for y in range(yt, yb + 1):
            is_outline = (
                x in (3, 28)
                or y == yt
                or y == yb
                or y < prev_yt
                or y < next_yt
                or y > prev_yb
                or y > next_yb
            )
            if is_outline:
                put(img, x, y, cha[0])
                continue

            # Spherical top-left illumination across the broad cap dome
            lx = (x - 10.5) / 13.0
            ly = (y - 7.5) / 8.0
            light = 1.0 - math.sqrt(lx * lx + ly * ly) * 0.85

            if y == yb - 1:
                # Rolled lower cap brim
                if x <= 10:
                    col = cha[5] if x % 2 == 0 else cha[4]
                elif x <= 18:
                    col = cha[4] if x % 2 == 0 else cha[3]
                else:
                    col = cha[2] if x % 2 == 0 else cha[1]
            else:
                # Diamond cross-hatched acorn cupule scale texture
                scale_crest = ((x + y) % 3 == 0) and ((x - y) % 2 == 0)
                scale_groove = ((x + y) % 3 == 2) or ((x - y) % 3 == 0 and y % 2 == 1)
                idx = int(round(light * 5.2))
                if scale_crest:
                    idx += 1
                elif scale_groove:
                    idx -= 1
                idx = max(1, min(6, idx))
                col = cha[idx]
            put(img, x, y, col)

    # Stem dimple and curved woody stalk on top of the broad brown cap (y=1..6)
    put(img, 14, 6, cha[1])
    put(img, 15, 6, cha[0])
    put(img, 16, 6, cha[0])
    put(img, 17, 6, cha[1])
    # Stem silhouette & shading
    stem_pixels = {
        (15, 5): cha[4],
        (16, 5): cha[2],
        (14, 5): wood[0],
        (17, 5): wood[0],
        (15, 4): wood[0],
        (16, 4): cha[5],
        (17, 4): cha[3],
        (18, 4): wood[0],
        (15, 3): wood[0],
        (16, 3): cha[5],
        (17, 3): cha[4],
        (18, 3): cha[2],
        (19, 3): wood[0],
        (16, 2): wood[0],
        (17, 2): cha[6],
        (18, 2): cha[5],
        (19, 2): wood[0],
        (17, 1): wood[0],
        (18, 1): wood[0],
    }
    for (sx, sy), scol in stem_pixels.items():
        put(img, sx, sy, scol)

    return img


def draw_single_beech_panel(img, cx, y_tip, y_base, foot_y_l, foot_y_r):
    """Draws one carved copper-green beech-leaf screen panel with 3/4 top thickness
    bevel, toothed beech margins, pale midrib, herringbone veins, and 2 short wooden feet."""
    midori = PAL["midori"]
    moss = PAL["moss"]
    straw = PAL["straw"]
    cha = PAL["cha"]
    wood = PAL["wood"]

    h_leaf = y_base - y_tip

    # Compute beech-leaf half-width profile with characteristic subtle marginal teeth
    hw_map = {}
    for y in range(y_tip, y_base + 1):
        t = (y - y_tip) / max(1, h_leaf)
        if y == y_tip:
            hw = 0
        elif t < 0.08:
            hw = 1
        elif t < 0.15:
            hw = 2
        elif t < 0.22:
            hw = 4
        elif t < 0.28:
            hw = 4
        elif t < 0.36:
            hw = 6
        elif t < 0.42:
            hw = 6
        elif t < 0.52:
            hw = 8
        elif t < 0.58:
            hw = 7  # beech margin notch
        elif t < 0.68:
            hw = 8
        elif t < 0.76:
            hw = 7  # beech margin notch
        elif t < 0.85:
            hw = 6
        elif t < 0.93:
            hw = 5
        else:
            hw = 4
        hw_map[y] = hw

    # Uppermost y for each column x in the panel (used to render the 3/4 top bevel plane)
    col_top = {}
    for y in range(y_tip, y_base + 1):
        hw = hw_map[y]
        for x in range(cx - hw, cx + hw + 1):
            if x not in col_top:
                col_top[x] = y

    # 1. Draw the two short 3D wooden feet beneath the panel first
    for fx, fy_bot in [(cx - 4, foot_y_l), (cx + 4, foot_y_r)]:
        fy_top = y_base - 1
        for y in range(fy_top, fy_bot + 1):
            for x in range(fx - 1, fx + 2):
                if y == fy_bot or x == fx - 1 and y >= fy_bot - 2 and fx < cx:
                    pass
                if x in (fx - 1, fx + 1) and y == fy_bot:
                    put(img, x, y, wood[0])
                elif y == fy_bot:
                    put(img, x, y, wood[0])
                elif y == fy_top:
                    put(img, x, y, wood[0] if x != fx else wood[3])
                elif y <= fy_bot - 2:
                    # 3/4 top horizontal surface of the protruding wooden toe
                    if x == fx - 1:
                        put(img, x, y, wood[0] if y == fy_top else wood[6])
                    elif x == fx:
                        put(img, x, y, wood[6] if fx < cx else wood[5])
                    else:
                        put(img, x, y, wood[0])
                else:
                    # Front vertical face of the short wooden toe
                    if x == fx - 1:
                        put(img, x, y, wood[0])
                    elif x == fx:
                        put(img, x, y, wood[4] if fx < cx else wood[3])
                    else:
                        put(img, x, y, wood[0])
        # Clean left outline on protruding foot
        for y in range(fy_top + 1, fy_bot):
            put(img, fx - 2 if False else fx - 1, y, wood[0])
        # Widen foot interior to 2px lit wood + crisp wood[0] outline (4px wide total: fx-1..fx+2)
        for y in range(fy_top + 1, fy_bot + 1):
            put(img, fx - 1, y, wood[0])
            put(img, fx + 2, y, wood[0])
            if y == fy_bot:
                put(img, fx, y, wood[0])
                put(img, fx + 1, y, wood[0])
            elif y <= fy_bot - 2:
                # Visible 3/4 top plane of wooden foot
                put(img, fx, y, wood[6])
                put(img, fx + 1, y, wood[5])
            else:
                # Front vertical face of wooden foot
                put(img, fx, y, wood[4])
                put(img, fx + 1, y, wood[2])

    # 2. Draw the sculpted copper-green beech-leaf panel
    for y in range(y_tip, y_base + 1):
        hw = hw_map[y]
        prev_hw = hw_map.get(y - 1, -1)
        next_hw = hw_map.get(y + 1, -1)
        for x in range(cx - hw, cx + hw + 1):
            dx = x - cx
            adx = abs(dx)
            yt_col = col_top[x]

            is_outline = (
                y == y_tip
                or y == y_base
                or adx == hw
                or adx > prev_hw and y == yt_col
                or (y == y_base - 1 and adx > next_hw)
            )
            if is_outline:
                put(img, x, y, moss[0] if (dx <= 0 and y < y_tip + h_leaf // 2) else midori[0])
                continue

            # Thickness of visible 3/4 top bevel plane across the upper canopy arches
            in_upper_arch = y < y_tip + int(h_leaf * 0.56)
            top_depth = 3 if (adx <= 6 and in_upper_arch) else (2 if in_upper_arch else 0)

            if top_depth > 0 and y <= yt_col + top_depth:
                # 3/4 top thickness plane & warm copper-patina bevel
                ry = y - yt_col
                if dx <= 0:
                    if ry == 1:
                        col = straw[3] if adx >= 2 else straw[4]
                    elif ry < top_depth:
                        col = moss[4] if (x + y) % 2 == 0 else midori[5]
                    else:
                        col = midori[6]  # bright ridge separating top plane from front face
                else:
                    if ry == 1:
                        col = cha[4] if adx >= 3 else straw[2]
                    elif ry < top_depth:
                        col = midori[4] if adx <= 5 else moss[3]
                    else:
                        col = midori[5] if dx <= 3 else midori[4]
                put(img, x, y, col)
                continue

            # Prominent pale midrib down the center of each face
            if dx == 0:
                if y <= y_tip + int(h_leaf * 0.42):
                    col = straw[5]
                elif y <= y_base - 3:
                    col = midori[7]
                else:
                    col = midori[6]
                put(img, x, y, col)
                continue

            # 1px dark relief shadow directly right of the pale midrib
            if dx == 1:
                put(img, x, y, midori[2] if y < y_base - 4 else midori[1])
                continue

            # Warm burnished copper-patina margin accent just inside the beech teeth
            if adx == hw - 1 and y > yt_col + top_depth:
                if dx < 0:
                    put(img, x, y, straw[2] if y % 3 != 0 else cha[4])
                else:
                    put(img, x, y, cha[2] if y % 3 == 0 else midori[1])
                continue

            # Herringbone lateral veins & 3D quilted copper-green leaf lobes
            v = (y - y_tip) + (adx * 2) // 3
            mod = v % 5
            near_bottom = y >= y_base - 3

            if dx < 0:
                # Lit left side of leaf face
                if mod == 0 and not near_bottom:
                    col = midori[5]  # lateral herringbone vein
                elif mod == 1:
                    col = moss[3] if adx <= 4 else midori[4]
                elif mod in (2, 3):
                    col = midori[3] if (x + y) % 2 == 0 else moss[2]
                else:
                    col = midori[2]
            else:
                # Shaded right side of leaf face
                if mod == 0 and not near_bottom and adx <= hw - 2:
                    col = midori[4]  # lateral herringbone vein
                elif mod == 1 and not near_bottom:
                    col = midori[3] if dx <= 4 else moss[2]
                elif mod in (2, 3) and not near_bottom:
                    col = midori[2] if dx <= 5 else moss[1]
                else:
                    col = midori[1]
            put(img, x, y, col)

    # Small carved wooden petiole clasp gripping the base of the midrib
    for x in range(cx - 1, cx + 2):
        put(img, x, y_base, wood[0])
    put(img, cx - 1, y_base - 1, wood[4])
    put(img, cx, y_base - 1, wood[5])
    put(img, cx + 1, y_base - 1, wood[2])


def draw_beech_leaf_screen():
    """48x32 px: Three overlapping copper-green beech-leaf panels stand on short wooden
    feet, with staggered pointed tops and a pale midrib on each face."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    pave = PAL["pavement"]
    midori = PAL["midori"]

    # 1. Ground contact shadow following the staggered 3/4 zig-zag screen footprint
    shadow_centers = [(10.5, 27.5, 8.2), (36.5, 28.2, 8.2), (23.5, 29.3, 9.0)]
    for y in range(25, 32):
        for x in range(2, 46):
            min_d = min(((x - sx) / rx) ** 2 + ((y - sy) / 2.0) ** 2 for sx, sy, rx in shadow_centers)
            if min_d <= 0.55:
                put(img, x, y, pave[0])
            elif min_d <= 1.0:
                put(img, x, y, pave[1])

    # 2. Left panel (cx=10, medium-high tip at y=3, angled slightly forward-left)
    draw_single_beech_panel(img, cx=10, y_tip=3, y_base=24, foot_y_l=28, foot_y_r=27)

    # 3. Right panel (cx=36, lower staggered tip at y=5, angled slightly back-right)
    draw_single_beech_panel(img, cx=36, y_tip=5, y_base=25, foot_y_l=29, foot_y_r=28)

    # 4. Cast overlap shadows from the forward center panel onto Left & Right panels
    for y in range(4, 26):
        # 1px ambient occlusion crease on Left panel at x=14
        r, g, b, a = img.getpixel((14, y))
        if a == 255 and (r, g, b) != (PAL["pavement"][0][:3]) and (r, g, b) != (PAL["pavement"][1][:3]):
            put(img, 14, y, midori[1])
        # 2px top-left cast drop shadow onto Right panel at x=32..33
        for sx, scol in [(32, midori[0]), (33, midori[1])]:
            rr, gg, bb, aa = img.getpixel((sx, y))
            if aa == 255 and y < 25:
                put(img, sx, y, scol)

    # 5. Center panel (cx=23, highest staggered tip at y=1, stepped forward to y=30)
    draw_single_beech_panel(img, cx=23, y_tip=1, y_base=26, foot_y_l=30, foot_y_r=30)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python generate_sprites.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-birch-slipper-bath", (48, 32), draw_slipper_bath),
        ("fa-elven-acorn-postbox", (32, 48), draw_acorn_postbox),
        ("fa-elven-beech-leaf-screen", (48, 32), draw_beech_leaf_screen),
    ]

    for sprite_id, size, builder in sprites:
        img = builder()
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()