import math
import os
import random
import sys
from pathlib import Path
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
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for cols in PAL.values()
    for c in cols
}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def validate_sprite(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_sheave_block(img, y_top):
    """Draw a 3/4 top-down wooden pulley block with a visible round 5x5 sheave wheel."""
    wood = PAL["wood"]
    steel = PAL["steel"]
    yellow = PAL["yellow"]

    # Row 0 (y_top): Top outline & iron binding strap crown
    for x in range(3, 12):
        put(img, x, y_top, wood[0])
    for x in range(6, 9):
        put(img, x, y_top, steel[0])

    # Row 1 (y_top + 1): Clearly visible 3/4 top wooden face + iron center strap
    y1 = y_top + 1
    put(img, 2, y1, wood[0])
    put(img, 3, y1, wood[6])
    put(img, 4, y1, wood[5])
    put(img, 5, y1, wood[5])
    put(img, 6, y1, steel[5])
    put(img, 7, y1, steel[6])
    put(img, 8, y1, steel[4])
    put(img, 9, y1, wood[4])
    put(img, 10, y1, wood[4])
    put(img, 11, y1, wood[3])
    put(img, 12, y1, wood[0])

    # Rows 2..6 (y_top + 2 .. y_top + 6): Flared oak cheeks + 5x5 round metal sheave wheel
    yc = y_top + 4
    xc = 7
    for dy in range(-2, 3):
        y = yc + dy
        if dy < 2:
            # Flared barrel cheeks (x = 1..13)
            put(img, 1, y, wood[0])
            put(img, 13, y, wood[0])
            # Left cheek (top-left lit)
            put(img, 2, y, wood[5] if dy <= 0 else wood[4])
            put(img, 3, y, wood[5] if dy < 0 else wood[4])
            put(img, 4, y, wood[3] if dy < 0 else wood[2])
            # Right cheek (shaded right side)
            put(img, 10, y, wood[1] if dy >= 0 else wood[2])
            put(img, 11, y, wood[3] if dy < 0 else wood[2])
            put(img, 12, y, wood[2] if dy <= 0 else wood[1])
        else:
            # Lower cheek front-depth bevel (x = 2..12)
            put(img, 2, y, wood[0])
            put(img, 3, y, wood[2])
            put(img, 4, y, wood[2])
            put(img, 10, y, wood[1])
            put(img, 11, y, wood[1])
            put(img, 12, y, wood[0])

    # Iron side axle pins on left & right wooden cheeks
    put(img, 3, yc, steel[4])
    put(img, 11, yc, steel[2])

    # Housing dark cutout corners around the round 5x5 wheel
    for cx_off in (-2, 2):
        for cy_off in (-2, 2):
            put(img, xc + cx_off, yc + cy_off, wood[0])

    # 5x5 Round Sheave Wheel (3-5-5-5-3 crisp pixel circle)
    # Outer raised circular rim (12 perimeter pixels, lit top-left -> shaded bottom-right)
    rim_pixels = {
        (-1, -2): steel[6], (0, -2): steel[5], (1, -2): steel[4],
        (-2, -1): steel[6],                    (2, -1): steel[3],
        (-2,  0): steel[5],                    (2,  0): steel[3],
        (-2,  1): steel[4],                    (2,  1): steel[2],
        (-1,  2): steel[3], (0,  2): steel[3], (1,  2): steel[2],
    }
    for (dx, dy), col in rim_pixels.items():
        put(img, xc + dx, yc + dy, col)

    # Inner recessed wheel web (8 pixels surrounding the center axle)
    web_pixels = {
        (-1, -1): steel[1], (0, -1): steel[1], (1, -1): steel[1],
        (-1,  0): steel[1],                    (1,  0): steel[2],
        (-1,  1): steel[1], (0,  1): steel[2], (1,  1): steel[3],
    }
    for (dx, dy), col in web_pixels.items():
        put(img, xc + dx, yc + dy, col)

    # Bright bronze/brass center axle pin
    put(img, xc, yc, yellow[4])

    # Row 7 (y_top + 7): Bottom outline of wooden block + iron bottom strap edge
    y7 = y_top + 7
    for x in range(2, 13):
        put(img, x, y7, wood[0])
    for x in range(6, 9):
        put(img, x, y7, steel[0])


def make_block_and_tackle():
    """16x32 px: Two wooden pulley blocks with round sheave wheels, parallel ropes, top iron hook, on a rope coil."""
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    straw = PAL["straw"]
    cream = PAL["cream"]
    steel = PAL["steel"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Soft opaque ground contact shadow under the rope coil & upper tackle
    draw.rectangle([4, 31, 11, 31], fill=asphalt[0])
    draw.rectangle([2, 30, 13, 30], fill=asphalt[0])
    put(img, 14, 27, asphalt[0])
    put(img, 14, 28, asphalt[0])
    put(img, 13, 11, pavement[0])
    put(img, 13, 12, asphalt[0])

    # 2. Oval 3/4-perspective Coil of Rope on the ground (x = 1..14, y = 21..30)
    cx, cy = 7.5, 25.6
    rx, ry = 6.7, 4.7
    for y in range(21, 31):
        for x in range(1, 15):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            r = math.hypot(nx, ny)
            if r <= 1.0:
                # Top-left lighting factor
                lit = (-nx * 0.65 - ny * 0.75)
                twist = ((x + y) % 2) * 0.12
                if r > 0.84:
                    col = straw[0]
                elif r > 0.58:
                    # Outer coiled rope turn
                    val = lit + twist
                    if val > 0.35:
                        col = cream[5]
                    elif val > 0.05:
                        col = straw[5]
                    elif val > -0.25:
                        col = straw[4]
                    elif val > -0.55:
                        col = straw[3]
                    else:
                        col = straw[2]
                elif r > 0.46:
                    # Dark spiral groove between concentric rope rings
                    col = straw[0] if ny >= 0 else straw[1]
                elif r > 0.23:
                    # Inner coiled rope turn
                    val = lit + twist
                    if val > 0.25:
                        col = straw[5]
                    elif val > -0.15:
                        col = straw[4]
                    elif val > -0.45:
                        col = straw[3]
                    else:
                        col = straw[2]
                else:
                    # Deep shaded center hollow of rope coil
                    col = straw[0] if ny < 0.05 else asphalt[0]
                put(img, x, y, col)

    # Free rope tail tucking out of the bottom-right of the coil
    put(img, 12, 29, straw[3])
    put(img, 13, 29, straw[4])
    put(img, 14, 29, straw[0])
    put(img, 12, 30, straw[0])
    put(img, 13, 30, straw[0])

    # 3. Bottom Wooden Pulley Block resting on the rope coil (y = 18..25)
    draw_sheave_block(img, 18)

    # Hauling rope end feeding from right side of bottom block onto the coil
    put(img, 12, 24, straw[3])
    put(img, 13, 24, straw[0])
    put(img, 12, 25, straw[4])
    put(img, 13, 25, straw[2])
    put(img, 14, 25, straw[0])

    # 4. Three Distinct Parallel Ropes joining the two pulley blocks (y = 14..17)
    # Separated by 1px transparent gaps at x = 5 and x = 9 so each rope reads unmistakably
    rope_cols = [
        (2, 3, 4, [cream[5], straw[4], cream[4], straw[3]]),
        (6, 7, 8, [straw[4], cream[5], straw[3], straw[5]]),
        (10, 11, 12, [straw[4], straw[3], cream[4], straw[2]]),
    ]
    for y in range(14, 18):
        idx = y - 14
        for x_l, x_m, x_r, core_ramp in rope_cols:
            put(img, x_l, y, straw[0])
            put(img, x_m, y, core_ramp[idx])
            put(img, x_r, y, straw[0])

    # Rope entry points tucking cleanly into top block bottom & bottom block top slots
    for xm in (3, 7, 11):
        put(img, xm, 13, straw[2])
        put(img, xm, 18, straw[2])

    # 5. Top Wooden Pulley Block (y = 6..13)
    draw_sheave_block(img, 6)

    # 6. Forged Iron Hook + Swivel Collar at top of Top Block (y = 1..6)
    # Top outline of hook arch
    for x in range(6, 10):
        put(img, x, 1, steel[0])
    # Upper forged curve (y = 2)
    put(img, 5, 2, steel[0])
    put(img, 6, 2, steel[6])
    put(img, 7, 2, steel[5])
    put(img, 8, 2, steel[4])
    put(img, 9, 2, steel[3])
    put(img, 10, 2, steel[0])
    # Hook sharp tip on left + wide 2px open throat (x = 7..8 transparent) + thick shank on right (y = 3)
    put(img, 4, 3, steel[0])
    put(img, 5, 3, steel[6])
    put(img, 6, 3, steel[0])
    put(img, 8, 3, steel[0])
    put(img, 9, 3, steel[4])
    put(img, 10, 3, steel[0])
    # Open hook mouth on lower-left + shank curving inward (y = 4)
    put(img, 5, 4, steel[0])
    put(img, 8, 4, steel[0])
    put(img, 9, 4, steel[3])
    put(img, 10, 4, steel[0])
    # Shank neck meeting swivel ring (y = 5)
    put(img, 7, 5, steel[0])
    put(img, 8, 5, steel[5])
    put(img, 9, 5, steel[3])
    put(img, 10, 5, steel[0])
    # Heavy iron swivel collar bolted to top block crown (y = 6)
    put(img, 5, 6, steel[0])
    put(img, 6, 6, steel[5])
    put(img, 7, 6, steel[6])
    put(img, 8, 6, steel[4])
    put(img, 9, 6, steel[0])

    return img


def make_folding_gangplank():
    """32x16 px: Long wooden plank with cross cleats on top face, folded in middle on iron hinge into a low tent shape."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    cha = PAL["cha"]
    steel = PAL["steel"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Soft opaque ground contact shadows under the two resting ends (leaving center tent arch hollow & clear)
    for x in range(2, 9):
        put(img, x, 15, asphalt[0] if x < 7 else pavement[0])
    for x in range(5, 9):
        put(img, x, 14, asphalt[0])
    for x in range(23, 30):
        put(img, x, 15, pavement[0] if x < 25 else asphalt[0])
    for x in range(23, 27):
        put(img, x, 14, asphalt[0])

    # Helper for uniform 3-3-3-3 low-tent slope height (0 at outer feet -> 5 at center hinge ridge)
    def get_rise(x):
        d = min(x - 1, 30 - x)
        if d <= 1:
            return 0
        if d <= 4:
            return 1
        if d <= 7:
            return 2
        if d <= 10:
            return 3
        if d <= 13:
            return 4
        return 5

    # 2. Main sloped plank halves (x = 3..28) in 3/4 top-down view:
    #    v = 0: back outline
    #    v = 1..5: 5px tall clearly visible top wooden face (2 lengthwise boards divided by seam at v = 3)
    #    v = 6..7: 2px tall front thickness face showing plank depth
    #    v = 8: bottom arch outline
    for x in range(3, 29):
        y0 = 6 - get_rise(x)
        is_left = x <= 15

        # Back outline
        put(img, x, y0, cha[0])

        # 5px visible top plane (left slope catches top-left light; right slope shaded)
        for v in range(1, 6):
            y = y0 + v
            if is_left:
                if v == 1:
                    col = cha[6]
                elif v == 3:
                    col = cha[3]  # Longitudinal board seam
                elif v == 4:
                    col = cha[6] if (x % 4 != 0) else cha[5]
                else:
                    col = cha[5] if ((x + v) % 5 != 0) else cha[6]
            else:
                if v == 1:
                    col = cha[4]
                elif v == 3:
                    col = cha[2]  # Longitudinal board seam (shaded side)
                elif v == 4:
                    col = cha[4] if (x % 4 != 0) else cha[3]
                else:
                    col = cha[3] if ((x + v) % 5 != 0) else cha[4]
            put(img, x, y, col)

        # 2px front thickness face showing depth
        if is_left:
            put(img, x, y0 + 6, cha[3])
            put(img, x, y0 + 7, cha[2])
        else:
            put(img, x, y0 + 6, cha[2])
            put(img, x, y0 + 7, cha[1])

        # Bottom outline of the folded tent arch
        put(img, x, y0 + 8, cha[0])

    # 3. Perspective-foreshortened beveled outer ends resting flush on the horizontal ground (y = 14)
    # Left grounded end (x = 1..3)
    put(img, 3, 5, cha[0])
    put(img, 3, 6, cha[0])
    put(img, 3, 7, cha[0])
    put(img, 3, 14, cha[0])

    put(img, 2, 8, cha[0])
    put(img, 2, 9, cha[0])
    put(img, 2, 10, cha[0])
    put(img, 2, 11, cha[6])
    put(img, 2, 12, cha[5])
    put(img, 2, 13, cha[2])
    put(img, 2, 14, cha[0])

    for y in range(11, 15):
        put(img, 1, y, cha[0])

    # Right grounded end (x = 28..30)
    put(img, 28, 5, cha[0])
    put(img, 28, 6, cha[0])
    put(img, 28, 7, cha[0])
    put(img, 28, 14, cha[0])

    put(img, 29, 8, cha[0])
    put(img, 29, 9, cha[0])
    put(img, 29, 10, cha[0])
    put(img, 29, 11, cha[4])
    put(img, 29, 12, cha[3])
    put(img, 29, 13, cha[1])
    put(img, 29, 14, cha[0])

    for y in range(11, 15):
        put(img, 30, y, cha[0])

    # Ground contact extension at x = 4 and x = 27
    put(img, 4, 14, cha[0])
    put(img, 27, 14, cha[0])

    # 4. Raised Wooden Cross Cleats nailed across the top face (2 on left slope, 2 on right slope)
    # Left Cleats at x = 4..5 (y0 = 5) and x = 9..10 (y0 = 3)
    for x_cleat in (4, 9):
        y0 = 6 - get_rise(x_cleat)
        for v in range(1, 6):
            put(img, x_cleat, y0 + v, cha[7])          # Bright top-left lit cleat ridge overriding board seam
            put(img, x_cleat + 1, y0 + v, cha[4])      # Cleat right bevel
            put(img, x_cleat + 2, y0 + v, cha[3] if v != 3 else cha[2])  # Subtle cast shadow onto plank
        # Cleat end relief on front edge
        put(img, x_cleat, y0 + 6, cha[6])
        put(img, x_cleat + 1, y0 + 6, cha[2])

    # Right Cleats at x = 21..22 (y0 = 3) and x = 26..27 (y0 = 5)
    for x_cleat in (21, 26):
        y0 = 6 - get_rise(x_cleat)
        for v in range(1, 6):
            put(img, x_cleat, y0 + v, cha[6])          # Left face of cleat catching top-left light
            put(img, x_cleat + 1, y0 + v, cha[3])      # Shaded right body of cleat
            if x_cleat + 2 <= 27:
                put(img, x_cleat + 2, y0 + v, cha[2] if v != 3 else cha[1])  # Cast shadow onto shaded plank
        # Cleat end relief on front edge
        put(img, x_cleat, y0 + 6, cha[5])
        put(img, x_cleat + 1, y0 + 6, cha[1])

    # 5. Central Iron Hinge at the fold peak (x = 13..18, peak barrel at x = 15..16)
    # Center Hinge Barrel & Front Hinge Pin Knuckle (x = 15..16, y0 = 1)
    put(img, 15, 1, steel[0])
    put(img, 16, 1, steel[0])
    for v in range(1, 6):
        y = 1 + v
        # Alternating hinge knuckles along the steel pin
        put(img, 15, y, steel[6] if (v % 2 == 1) else steel[5])
        put(img, 16, y, steel[3] if (v % 2 == 1) else steel[2])
    # Front hinge pin face & dark apex outline
    put(img, 15, 7, steel[4])
    put(img, 16, 7, steel[2])
    put(img, 15, 8, steel[2])
    put(img, 16, 8, steel[1])
    put(img, 15, 9, steel[0])
    put(img, 16, 9, steel[0])

    # Pair of bolted Iron Hinge Straps extending onto left (x = 13..14) and right (x = 17..18) plank slopes
    # Back strap at v = 1..2 (y = 3..4) and Front strap at v = 4..5 (y = 6..7), exposing wood seam at v = 3 (y = 5)
    for x_l in (13, 14):
        put(img, x_l, 2, steel[0])
    for x_r in (17, 18):
        put(img, x_r, 2, steel[0])

    # Back strap (y = 3..4)
    put(img, 13, 3, steel[2])
    put(img, 14, 3, steel[5])
    put(img, 13, 4, steel[6])  # Bright rivet head
    put(img, 14, 4, steel[4])

    put(img, 17, 3, steel[3])
    put(img, 18, 3, steel[1])
    put(img, 17, 4, steel[2])
    put(img, 18, 4, steel[5])  # Rivet head

    # Front strap (y = 6..7)
    put(img, 13, 6, steel[6])  # Bright rivet head
    put(img, 14, 6, steel[5])
    put(img, 13, 7, steel[1])
    put(img, 14, 7, steel[3])

    put(img, 17, 6, steel[3])
    put(img, 18, 6, steel[5])  # Rivet head
    put(img, 17, 7, steel[2])
    put(img, 18, 7, steel[1])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-block-and-tackle", (16, 32), make_block_and_tackle()),
        ("fa-harbor-folding-gangplank", (32, 16), make_folding_gangplank()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()