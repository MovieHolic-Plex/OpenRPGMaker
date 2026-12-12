import math
import os
from pathlib import Path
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
    "coolwhite": ["#5c6480", "#8088a0", "#a4acbe", "#c4cad6", "#dde2e8", "#eef2e2" if False else "#eef2f2"],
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
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def draw_peppermint_marble_slab():
    """32x16: Thick rose marble slab on block feet beneath a sheet of mint candy,
    with three green squares snapped away from its front corner."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    pink = PAL["pink"]
    green = PAL["green"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadow and recessed under-slab shadow
    for x in range(2, 10):
        put(img, x, 15, asphalt[0])
    for x in range(21, 29):
        put(img, x, 15, asphalt[0])
    for x in range(9, 22):
        put(img, x, 14, ink[0])

    # 2. Block feet under the rose marble slab (left: x=3..8, right: x=22..27, y=14..15)
    # Left foot
    put(img, 3, 14, pink[0])
    put(img, 4, 14, pink[3])
    put(img, 5, 14, pink[3])
    put(img, 6, 14, pink[2])
    put(img, 7, 14, pink[1])
    put(img, 8, 14, pink[0])
    for x in range(3, 9):
        put(img, x, 15, pink[0])

    # Right foot
    put(img, 22, 14, pink[0])
    put(img, 23, 14, pink[2])
    put(img, 24, 14, pink[2])
    put(img, 25, 14, pink[1])
    put(img, 26, 14, pink[1])
    put(img, 27, 14, pink[0])
    for x in range(22, 28):
        put(img, x, 15, pink[0])

    # 3. Thick rose marble slab (x=1..30, top plane y=2..9, front face y=10..12, bottom y=13)
    # Outer dark rose marble outline
    draw.rectangle([1, 2, 30, 13], outline=pink[0])

    # Top plane base fill (y=3..8, x=2..29)
    for y in range(3, 9):
        for x in range(2, 30):
            if x + y < 22:
                c = pink[4]
            elif x < 26:
                c = pink[3]
            else:
                c = pink[2]
            put(img, x, y, c)

    # Front upper bevel (y=9, x=2..29)
    for x in range(2, 30):
        if x < 19:
            put(img, x, 9, pink[5])
        elif x < 27:
            put(img, x, 9, pink[4])
        else:
            put(img, x, 9, pink[3])

    # Thick vertical marble front face (y=10..12, x=2..29)
    for x in range(2, 30):
        put(img, x, 10, pink[3] if x < 21 else pink[2])
        put(img, x, 11, pink[2] if x < 23 else pink[1])
        put(img, x, 12, pink[1])
    for y in range(10, 13):
        put(img, 2, y, pink[3] if y < 12 else pink[2])

    # Natural rose marble veins (diagonal across top plane, turning vertical down front face)
    top_veins_light = [
        (16, 3), (17, 4), (17, 5), (18, 6), (18, 7), (19, 8),
        (24, 3), (25, 4), (26, 4), (27, 5), (27, 6), (28, 7), (28, 8),
        (5, 8), (6, 8), (11, 8), (12, 7),
    ]
    for vx, vy in top_veins_light:
        put(img, vx, vy, pink[5])

    top_veins_dark = [
        (15, 4), (16, 5), (22, 7), (23, 8), (27, 3), (28, 4),
    ]
    for vx, vy in top_veins_dark:
        put(img, vx, vy, pink[2])

    # Front face veins continuing vertically from bevel
    front_veins = [
        (6, 10, pink[4]), (6, 11, pink[3]), (7, 11, pink[4]), (7, 12, pink[2]),
        (13, 10, pink[4]), (14, 11, pink[3]), (14, 12, pink[2]),
        (19, 9, pink[5]), (19, 10, pink[4]), (19, 11, pink[3]), (20, 12, pink[2]),
        (24, 10, pink[1]), (25, 11, pink[1]),
        (28, 9, pink[5]), (28, 10, pink[3]), (28, 11, pink[2]),
    ]
    for vx, vy, vc in front_veins:
        put(img, vx, vy, vc)

    # 4. Mint candy sheet on top of the marble slab (5x2 grid of 2x2 squares with 3 front-right snapped off)
    # Back row has 4 squares (Cols 0..3: x=2..14, y=1..4)
    # Front row has 3 squares (Cols 0..2: x=2..11, y=4..7)
    for x in range(2, 15):
        put(img, x, 1, green[0])
    for y in range(1, 8):
        put(img, 2, y, green[0])
    for y in range(1, 5):
        put(img, 14, y, green[0])
    for x in range(11, 15):
        put(img, x, 4, green[0])
    for y in range(4, 8):
        put(img, 11, y, green[0])
    for x in range(2, 12):
        put(img, x, 7, green[0])

    # Subtle contact shadow from candy sheet onto marble top
    for x in range(3, 12):
        put(img, x, 8, pink[2])
    put(img, 12, 5, pink[2])
    put(img, 15, 3, pink[2])
    put(img, 15, 4, pink[2])

    # Interior grooves of the mint candy sheet
    for gx in (5, 8, 11):
        put(img, gx, 2, green[2])
        put(img, gx, 3, green[1])
    for gx in (5, 8):
        put(img, gx, 5, green[2])
        put(img, gx, 6, green[1])
    for x in range(3, 11):
        put(img, x, 4, green[2] if x not in (5, 8) else green[1])

    # Helper to shade a 2x2 candy square cell
    def fill_candy_cell(cx, cy, bright=True):
        put(img, cx, cy, green[5] if bright else green[4])
        put(img, cx + 1, cy, green[4])
        put(img, cx, cy + 1, green[4] if bright else green[3])
        put(img, cx + 1, cy + 1, green[3])

    for col in range(4):
        fill_candy_cell(3 + col * 3, 2, bright=(col < 3))
    for col in range(3):
        fill_candy_cell(3 + col * 3, 5, bright=(col < 2))

    # Crisp 3D front rim shading along bottom of candy sheet cells
    for x in (3, 4, 6, 7, 9, 10):
        if img.getpixel((x, 6)) == green[3]:
            put(img, x, 6, green[2])
    put(img, 12, 3, green[3])
    put(img, 13, 3, green[2])

    # 5. Three detached green candy squares snapped away from the front-right corner
    # Each is a distinct 4x4 square (2x2 mint top inside 1px dark green candy border), cleanly separated by rose marble
    def draw_snapped_square(sx, sy):
        draw.rectangle([sx, sy, sx + 3, sy + 3], outline=green[0])
        put(img, sx + 1, sy + 1, green[5])
        put(img, sx + 2, sy + 1, green[4])
        put(img, sx + 1, sy + 2, green[3])
        put(img, sx + 2, sy + 2, green[2])
        # Subtle shadow pixel on marble to bottom-right if still on top surface
        if sy + 3 < 9 and sx + 4 < 30:
            put(img, sx + 4, sy + 2, pink[2])
            put(img, sx + 4, sy + 3, pink[2])

    draw_snapped_square(13, 6)  # Square 1: front-mid near broken notch
    draw_snapped_square(18, 3)  # Square 2: upper-right snapped piece
    draw_snapped_square(23, 5)  # Square 3: front-right corner snapped piece

    return img


def draw_amber_glass_cakes():
    """32x16: Three thick amber glass blanks overlap like flattened loaves,
    each with a smooth honey-colored dome and a dark translucent bottom edge."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    orange = PAL["orange"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    asphalt = PAL["asphalt"]

    # 15x11 flattened-loaf mask (dx in 0..14, dy in 0..10)
    row_spans = {
        0: (4, 10),
        1: (2, 12),
        2: (1, 13),
        3: (0, 14),
        4: (0, 14),
        5: (0, 14),
        6: (0, 14),
        7: (0, 14),
        8: (0, 14),
        9: (1, 13),
        10: (3, 11),
    }

    def in_loaf(dx, dy):
        if dy not in row_spans:
            return False
        x0, x1 = row_spans[dy]
        return x0 <= dx <= x1

    loaves = [(1, 1), (9, 2), (16, 3)]

    # 1. Soft opaque contact shadows beneath the three loaves
    for lx, ly in loaves:
        for dx in range(2, 13):
            put(img, lx + dx, ly + 11, asphalt[0])
        for dx in range(4, 12):
            if ly + 12 < 16:
                put(img, lx + dx, ly + 12, asphalt[0])

    darken_map = {
        cream[6]: yellow[4],
        yellow[5]: yellow[3],
        yellow[4]: orange[3],
        yellow[3]: orange[2],
        orange[5]: orange[3],
        orange[4]: orange[2],
        orange[3]: orange[1],
        orange[2]: orange[1],
    }

    # 2. Draw each loaf back-to-front so they overlap cleanly like shingled flattened loaves
    for idx, (lx, ly) in enumerate(loaves):
        # Cast subtle glass overlap shadow onto the underlying loaf
        if idx > 0:
            for dy in range(1, 10):
                x0, _ = row_spans[dy]
                sx, sy = lx + x0 - 1, ly + dy
                if 0 <= sx < 32 and 0 <= sy < 16:
                    cur = img.getpixel((sx, sy))
                    if cur in darken_map:
                        put(img, sx, sy, darken_map[cur])

        for dy in range(11):
            x_start, x_end = row_spans[dy]
            for dx in range(x_start, x_end + 1):
                is_border = (
                    not in_loaf(dx - 1, dy)
                    or not in_loaf(dx + 1, dy)
                    or not in_loaf(dx, dy - 1)
                    or not in_loaf(dx, dy + 1)
                )
                if is_border:
                    put(img, lx + dx, ly + dy, orange[0])
                    continue

                # Smooth honey-colored dome (dy = 1..6)
                if dy <= 6:
                    nx = (dx - 5.0) / 4.6
                    ny = (dy - 2.6) / 2.5
                    dist = math.sqrt(nx * nx + ny * ny)
                    if dist < 0.36:
                        c = cream[6]
                    elif dist < 0.72:
                        c = yellow[5]
                    elif dist < 1.08:
                        c = yellow[4]
                    elif dist < 1.35:
                        c = orange[4]
                    else:
                        c = orange[3]

                    # Secondary glass sheen & rim refraction
                    if (dx, dy) == (3, 4):
                        c = yellow[5]
                    elif (dx, dy) in ((11, 3), (12, 4)):
                        c = orange[4]
                    put(img, lx + dx, ly + dy, c)

                # Thick glass front curvature entering base (dy = 7)
                elif dy == 7:
                    if 3 <= dx <= 6:
                        c = orange[3]
                    elif dx <= 10:
                        c = orange[2]
                    else:
                        c = orange[1]
                    put(img, lx + dx, ly + dy, c)

                # Dark translucent bottom edge with internal amber caustic glow (dy = 8..9)
                elif dy == 8:
                    if 5 <= dx <= 7:
                        c = orange[3]
                    elif 4 <= dx <= 9:
                        c = orange[2]
                    elif dx == 13:
                        c = orange[0]
                    else:
                        c = orange[1]
                    put(img, lx + dx, ly + dy, c)

                else:  # dy == 9
                    if 5 <= dx <= 7:
                        c = orange[2]
                    elif 2 <= dx <= 9:
                        c = orange[1]
                    else:
                        c = orange[0]
                    put(img, lx + dx, ly + dy, c)

    return img


def draw_tilted_powder_bin():
    """32x32: A low blue wooden bin has a tall sloping back and a scooped front lip
    that reveals a mound of golden powder."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    blue = PAL["blue"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    cream = PAL["cream"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadow and dark underside between wooden feet
    for x in range(3, 29):
        put(img, x, 29, asphalt[0])
    for x in range(4, 10):
        put(img, x, 30, asphalt[0])
    for x in range(22, 28):
        put(img, x, 30, asphalt[0])
    for x in range(10, 22):
        put(img, x, 28, ink[0])

    # 2. Low wooden block feet (y = 28..29)
    # Left foot (x = 4..9)
    put(img, 4, 28, blue[0])
    put(img, 5, 28, blue[3])
    put(img, 6, 28, blue[2])
    put(img, 7, 28, blue[2])
    put(img, 8, 28, blue[1])
    put(img, 9, 28, blue[0])
    for x in range(4, 10):
        put(img, x, 29, blue[0])

    # Right foot (x = 22..27)
    put(img, 22, 28, blue[0])
    put(img, 23, 28, blue[2])
    put(img, 24, 28, blue[1])
    put(img, 25, 28, blue[1])
    put(img, 26, 28, blue[1])
    put(img, 27, 28, blue[0])
    for x in range(22, 28):
        put(img, x, 29, blue[0])

    # Progressive outer side contour flaring from tall back down to low wide front
    def left_x(y):
        if y <= 5:
            return 5
        if y <= 8:
            return 4
        if y <= 12:
            return 3
        return 2

    def right_x(y):
        if y <= 5:
            return 26
        if y <= 8:
            return 27
        if y <= 12:
            return 28
        return 29

    # 3. Tall sloping back top board/hood (y = 2..6)
    for x in range(5, 27):
        put(img, x, 2, blue[0])
    for x in range(6, 26):
        put(img, x, 3, blue[5] if x < 18 else blue[4])
        put(img, x, 4, blue[4] if x < 20 else blue[3])
        put(img, x, 5, blue[3] if x < 19 else blue[2])
    # Wood grain highlights on top cap
    for gx in (8, 9, 14, 15):
        put(img, gx, 4, blue[5])
    put(img, 22, 3, blue[3])
    for y in range(3, 6):
        put(img, 5, y, blue[0])
        put(img, 26, y, blue[0])
    # Inner overhang edge of tall back cap
    for x in range(8, 24):
        put(img, x, 6, blue[0])

    # 4. Sloping side cheeks and deep shadowed interior back wall (y = 6..16)
    for y in range(6, 17):
        lx = left_x(y)
        rx = right_x(y)

        # Left sloping wooden wall rail (3px thick + inner outline)
        put(img, lx, y, blue[0])
        put(img, lx + 1, y, blue[5] if y < 12 else blue[4])
        put(img, lx + 2, y, blue[4] if y < 13 else blue[3])
        put(img, lx + 3, y, blue[0])

        # Right sloping wooden wall rail (3px thick + inner outline)
        put(img, rx, y, blue[0])
        put(img, rx - 1, y, blue[2] if y >= 10 else blue[3])
        put(img, rx - 2, y, blue[4] if y < 11 else blue[3])
        put(img, rx - 3, y, blue[0])

        # Interior planked tall back wall behind the powder
        if y >= 7:
            for ix in range(lx + 4, rx - 3):
                if y in (7, 10, 13):
                    put(img, ix, y, blue[1])
                else:
                    put(img, ix, y, blue[2] if ix < 17 else blue[1])

    # 5. U-shaped scooped front lip profile
    def scoop_y(x):
        if x <= 5 or x >= 26:
            return 16
        if x in (6, 7, 24, 25):
            return 17
        if x in (8, 9, 22, 23):
            return 18
        if x in (10, 11, 20, 21):
            return 19
        return 20  # x = 12..19 center of U-scoop

    # 6. Mound of golden powder revealed inside the bin & behind the scooped lip
    powder_top_map = {
        6: 14,
        7: 13,
        8: 12,
        9: 11,
        10: 10,
        11: 9,
        12: 9,
        13: 9,
        14: 8,
        15: 8,
        16: 9,
        17: 9,
        18: 9,
        19: 10,
        20: 10,
        21: 11,
        22: 12,
        23: 13,
        24: 14,
        25: 14,
    }

    sparkles = {(13, 10), (15, 10), (11, 12), (14, 13), (12, 16), (16, 15)}

    for x in range(6, 26):
        pt = powder_top_map[x]
        sb = scoop_y(x)
        # Dark golden-amber material outline along top of powder mound
        put(img, x, pt, yellow[1] if x < 18 else yellow[0])

        for y in range(pt + 1, sb):
            ridge_x = 15 + (y - 9) // 3
            if (x, y) in sparkles:
                c = cream[6]
            elif x <= 7:
                # Subtle pocket shadow from left wooden side wall
                c = yellow[2] if x == 6 else yellow[3]
            elif x <= ridge_x:
                # Top-left sunlit face of the powder mound
                if y <= pt + 2 and 10 <= x <= 16:
                    c = yellow[5]
                elif (x * 5 + y * 7) % 9 == 0:
                    c = yellow[5]
                elif (x * 3 + y * 11) % 8 == 0:
                    c = yellow[3]
                else:
                    c = yellow[4]
            elif x <= 21:
                # Mid-right golden slope with granular powder stippling
                if (x + y) % 5 == 0:
                    c = orange[3]
                elif y > 16 or x >= 20:
                    c = yellow[2]
                else:
                    c = yellow[3]
            else:
                # Right shaded slope tucked against right side wall
                c = yellow[1] if (x >= 24 or y >= 16) else yellow[2]

            put(img, x, y, c)

    # 7. Scooped front wooden lip and low blue wooden front planks (y = 16..27)
    for x in range(2, 30):
        sy = scoop_y(x)
        if x in (2, 29):
            for y in range(13, 28):
                put(img, x, y, blue[0])
            continue

        # Crisp dark rim separating powder from scooped wooden lip
        if 6 <= x <= 25:
            put(img, x, sy, blue[0])
        else:
            put(img, x, sy, blue[4] if x < 16 else blue[3])

        # Bright top wooden bevel following the U-scoop curve
        lip_hi = blue[5] if x <= 17 else (blue[4] if x <= 25 else blue[3])
        lip_mid = blue[4] if x <= 15 else (blue[3] if x <= 24 else blue[2])
        put(img, x, sy + 1, lip_hi)
        put(img, x, sy + 2, lip_mid)

        # Low blue wooden front face below the scooped lip
        for y in range(sy + 3, 27):
            # Left corner post (x = 3..4) and seam (x = 5)
            if x in (3, 4):
                c = blue[4] if x == 3 else blue[3]
                if y == 26:
                    c = blue[2]
                put(img, x, y, c)
            elif x == 5:
                put(img, x, y, blue[1])
            # Right corner post (x = 27..28) and seam (x = 26)
            elif x == 26:
                put(img, x, y, blue[1])
            elif x in (27, 28):
                c = blue[2] if x == 27 else blue[1]
                put(img, x, y, c)
            # Center horizontal wooden planks (x = 6..25)
            else:
                if y == 24:
                    c = blue[1]  # horizontal plank seam
                elif y == 26:
                    c = blue[2] if x < 17 else blue[1]
                else:
                    c = blue[3] if x < 17 else blue[2]
                    # Subtle wood grain streaks
                    if y == 25 and 7 <= x <= 12:
                        c = blue[4]
                    elif y == 22 and 19 <= x <= 23:
                        c = blue[1]
                put(img, x, y, c)

        # Bottom outline of wooden bin box
        put(img, x, 27, blue[0])

    # Corner post joinery dowel pegs
    put(img, 4, 20, blue[1])
    put(img, 3, 20, blue[5])
    put(img, 4, 25, blue[1])
    put(img, 27, 20, blue[1])
    put(img, 27, 25, blue[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-peppermint-marble-slab", (32, 16), draw_peppermint_marble_slab()),
        ("fa-amber-glass-cakes", (32, 16), draw_amber_glass_cakes()),
        ("fa-tilted-powder-bin", (32, 32), draw_tilted_powder_bin()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()