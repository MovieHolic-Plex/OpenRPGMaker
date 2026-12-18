import math
import os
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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}
TRANSPARENT = (0, 0, 0, 0)


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    for y in range(y1, y2 + 1):
        put(img, x, y, col)


def rect_fill(img, x1, y1, x2, y2, col):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=col)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: off-palette color {(r, g, b)} at ({x}, {y})")


def draw_pasty(img, x0, w, y_top=1):
    """Draw one plump half-moon pasty standing on edge with a thick 2px braided crimp seam."""
    org = PAL["orange"]
    yel = PAL["yellow"]
    crm = PAL["cream"]

    # Row 0 (y_top): arched top outline
    hline(img, x0 + 2, x0 + w - 3, y_top, org[0])

    # Row 1 (y_top + 1): upper row of thick crimped seam
    y1 = y_top + 1
    put(img, x0 + 1, y1, org[0])
    put(img, x0 + w - 2, y1, org[0])
    for dx in range(2, w - 2):
        if (dx % 2) == 0:
            col = crm[5] if dx <= w // 2 else yel[4]
        else:
            col = org[3] if dx < w - 3 else org[2]
        put(img, x0 + dx, y1, col)

    # Row 2 (y_top + 2): lower row of thick braided crimp seam (offset twist)
    y2 = y_top + 2
    put(img, x0, y2, org[0])
    put(img, x0 + w - 1, y2, org[0])
    put(img, x0 + 1, y2, crm[5])
    put(img, x0 + w - 2, y2, org[2])
    for dx in range(2, w - 2):
        if (dx % 2) == 1:
            col = yel[4] if dx <= w // 2 else org[4]
        else:
            col = org[2] if dx > w // 2 else org[3]
        put(img, x0 + dx, y2, col)

    # Row 3 (y_top + 3): side crimps + upper plump golden belly highlight
    y3 = y_top + 3
    put(img, x0, y3, org[0])
    put(img, x0 + w - 1, y3, org[0])
    put(img, x0 + 1, y3, org[3])
    put(img, x0 + w - 2, y3, yel[3])
    for dx in range(2, w - 2):
        if dx <= 3:
            col = org[5]
        elif dx <= w - 4:
            col = org[4]
        else:
            col = org[3]
        put(img, x0 + dx, y3, col)

    # Row 4 (y_top + 4): lower side crimp knots + full rounded golden belly
    y4 = y_top + 4
    put(img, x0, y4, org[0])
    put(img, x0 + w - 1, y4, org[0])
    put(img, x0 + 1, y4, yel[4])
    put(img, x0 + w - 2, y4, org[2])
    for dx in range(2, w - 2):
        if dx == 2:
            col = org[5]
        elif dx <= w - 4:
            col = org[4]
        else:
            col = org[3]
        put(img, x0 + dx, y4, col)

    # Row 5 (y_top + 5): plump belly with small steam vent slit
    y5 = y_top + 5
    put(img, x0, y5, org[0])
    put(img, x0 + w - 1, y5, org[0])
    for dx in range(1, w - 1):
        if dx == 3:
            col = org[1]  # steam slit
        elif dx <= 2:
            col = org[4]
        elif dx <= w - 4:
            col = org[4] if dx == 4 else org[3]
        elif dx == w - 3:
            col = org[2]
        else:
            col = org[1]
        put(img, x0 + dx, y5, col)

    # Rows 6..7 (y_top + 6..7): lower pasty belly tucking down into the hamper shadow
    for r, y in enumerate((y_top + 6, y_top + 7)):
        put(img, x0, y, org[0])
        put(img, x0 + w - 1, y, org[0])
        for dx in range(1, w - 1):
            if dx <= 2:
                col = org[3] if r == 0 else org[2]
            elif dx <= w - 4:
                col = org[3] if (r == 0 and dx == 3) else org[2]
            else:
                col = org[1]
            put(img, x0 + dx, y, col)


def make_pasties_hamper():
    """32x16: Three plump half-moon pasties standing on edge in a low oblong dark wicker hamper."""
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow underneath hamper
    hline(img, 3, 29, 14, pav[0])
    hline(img, 5, 27, 15, pav[0])
    hline(img, 4, 28, 14, ink[0])
    hline(img, 7, 25, 15, ink[0])

    # 2. Low oblong hamper back rim & dark open interior (3/4 top plane)
    hline(img, 5, 26, 4, dw[0])
    for x in range(4, 28):
        if x in (4, 27):
            put(img, x, 5, dw[0])
        else:
            col = dw[4] if (x < 15 and x % 2 == 0) else (dw[3] if x < 21 else dw[2])
            put(img, x, 5, col)

    # Side walls & dark hollow cavity of hamper before pasties are placed
    for y in range(6, 10):
        hline(img, 2, 29, y, dw[1])
        put(img, 2, y, dw[0])
        put(img, 29, y, dw[0])
        # Lit left inner rim thickness & shaded right rim thickness
        put(img, 3, y, dw[4] if y < 8 else dw[3])
        put(img, 4, y, dw[0] if y >= 7 else dw[2])
        put(img, 27, y, dw[0] if y >= 7 else dw[1])
        put(img, 28, y, dw[3] if y < 8 else dw[2])
    # Deeper shadow at ends inside cavity
    rect_fill(img, 4, 6, 5, 8, dw[0])
    rect_fill(img, 26, 6, 27, 8, dw[0])

    # 3. Three plump half-moon pasties standing on edge in a row
    # Left (x=5..12, w=8), Center (x=12..19, w=8), Right (x=19..26, w=8)
    draw_pasty(img, 5, 8, y_top=1)
    draw_pasty(img, 12, 8, y_top=1)
    draw_pasty(img, 19, 8, y_top=1)

    # 4. Braided dark wicker front lip curving in front of the pasties
    # Side-to-front lip curve: y=8 at outer quarters, y=9 across center
    for x in range(2, 30):
        lip_top = 8 if (x <= 6 or x >= 25) else 8
        # Dark outline along top edge of front wicker lip
        put(img, x, lip_top, dw[0])
        # Thick twisted wicker roll at y=9
        if x in (2, 29):
            put(img, x, 9, dw[0])
        else:
            twist = (x % 3)
            if x < 12:
                col = wd[4] if twist == 0 else (dw[5] if twist == 1 else dw[3])
            elif x < 22:
                col = dw[5] if twist == 0 else (dw[4] if twist == 1 else dw[2])
            else:
                col = dw[4] if twist == 0 else (dw[3] if twist == 1 else dw[1])
            put(img, x, 9, col)

    # Add curved corner steps on left & right rim (x=3..5, x=26..28 at y=8)
    put(img, 3, 8, dw[5])
    put(img, 4, 8, dw[4])
    put(img, 27, 8, dw[2])
    put(img, 28, 8, dw[3])

    # 5. Woven dark wicker front face (y=10..13) + bottom outline
    for y in range(10, 14):
        x_start = 2 if y < 13 else 3
        x_end = 29 if y < 13 else 28
        for x in range(x_start, x_end + 1):
            if x in (x_start, x_end):
                put(img, x, y, dw[0])
                continue
            if y == 13:
                # Braided base rim
                put(img, x, y, dw[2] if (x < 18 and x % 2 == 0) else dw[1])
                continue
            # Over-under wicker basket weave pattern
            phase = (x + (y % 2) * 2) % 4
            if phase in (0, 1):
                if x < 11:
                    col = wd[4] if (y == 11 and phase == 0) else dw[5]
                elif x < 21:
                    col = dw[4] if phase == 0 else dw[3]
                else:
                    col = dw[3] if phase == 0 else dw[2]
            else:
                col = dw[2] if x < 14 else dw[1]
            if y == 10 and phase == 2:
                col = dw[1]  # subtle shadow under rolled lip
            put(img, x, y, col)

    # Bottom hamper outline
    put(img, 3, 13, dw[0])
    put(img, 28, 13, dw[0])
    hline(img, 4, 27, 14, dw[0])

    # Small braided wicker side ear-handles (x=1, x=30)
    for y in range(7, 11):
        put(img, 1, y, dw[0])
        put(img, 30, y, dw[0])
    put(img, 2, 7, dw[4])
    put(img, 2, 8, dw[5])
    put(img, 2, 9, dw[3])
    put(img, 29, 7, dw[2])
    put(img, 29, 8, dw[3])
    put(img, 29, 9, dw[1])
    put(img, 2, 6, dw[0])
    put(img, 29, 6, dw[0])

    return img


def make_tankard_settle():
    """48x32: Honey-oak bench with two oversized tankard handles for arms (clear loop gaps) & deep green cushion."""
    img = Image.new("RGBA", (48, 32), TRANSPARENT)
    fw = PAL["floorwood"]
    ced = PAL["cedar"]
    grn = PAL["green"]
    stl = PAL["steel"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow on floor under bench (y=28..30)
    hline(img, 10, 38, 28, pav[0])
    hline(img, 9, 39, 29, pav[0])
    hline(img, 10, 38, 30, pav[0])
    hline(img, 11, 37, 28, ink[0])
    hline(img, 10, 38, 29, ink[0])
    hline(img, 10, 14, 30, ink[0])
    hline(img, 33, 37, 30, ink[0])

    # 2. Back legs & lower oak stretcher rail for 3/4 depth
    rect_fill(img, 14, 26, 16, 28, fw[1])
    vline(img, 14, 26, 28, fw[0])
    vline(img, 16, 26, 28, fw[0])
    put(img, 15, 28, fw[0])

    rect_fill(img, 31, 26, 33, 28, fw[1])
    vline(img, 31, 26, 28, fw[0])
    vline(img, 33, 26, 28, fw[0])
    put(img, 32, 28, fw[0])

    hline(img, 16, 31, 27, fw[1])
    hline(img, 16, 31, 28, fw[0])

    # 3. Honey-oak backrest (x=10..37, y=2..14) with visible 3/4 top plane (y=2..5)
    # Left & right vertical settle posts
    # Left post cap & top plane (x=10..12)
    hline(img, 10, 12, 2, fw[0])
    for y in (3, 4):
        put(img, 10, y, fw[0])
        put(img, 11, y, ced[6] if y == 3 else fw[5])
        put(img, 12, y, fw[5] if y == 3 else fw[4])
    for y in range(5, 24):
        put(img, 10, y, fw[0])
        put(img, 11, y, fw[5] if y < 8 else fw[4])
        put(img, 12, y, fw[3])

    # Right post cap & top plane (x=35..37)
    hline(img, 35, 37, 2, fw[0])
    for y in (3, 4):
        put(img, 35, y, fw[4])
        put(img, 36, y, fw[5] if y == 3 else fw[3])
        put(img, 37, y, fw[0])
    for y in range(5, 24):
        put(img, 35, y, fw[3] if y < 14 else fw[2])
        put(img, 36, y, fw[2])
        put(img, 37, y, fw[0])

    # Stepped crest backrest top plane (x=13..34, y=2..5)
    hline(img, 17, 30, 2, fw[0])
    hline(img, 13, 16, 3, fw[0])
    hline(img, 31, 34, 3, fw[0])
    put(img, 16, 2, fw[0])
    put(img, 31, 2, fw[0])

    for x in range(17, 31):
        put(img, x, 3, ced[6] if x < 23 else fw[5])
    for x in range(13, 35):
        put(img, x, 4, fw[5] if x < 25 else fw[4])
        # Front bevel edge between top plane and front backrest panels
        put(img, x, 5, ced[6] if (x < 21 and x % 4 != 0) else (fw[5] if x < 29 else fw[4]))

    # Backrest front face (x=13..34, y=6..14) with 3 recessed honey-oak wainscot panels
    for x in range(13, 35):
        put(img, x, 6, fw[3] if x < 26 else fw[2])
        put(img, x, 13, fw[3] if x < 26 else fw[2])

    # Framing stiles between panels
    for y in range(7, 13):
        put(img, 13, y, fw[2])
        put(img, 19, y, fw[4])
        put(img, 20, y, fw[3])
        put(img, 27, y, fw[3])
        put(img, 28, y, fw[2])
        put(img, 34, y, fw[1])

    panels = [(14, 18), (21, 26), (29, 33)]
    for px1, px2 in panels:
        for y in range(7, 13):
            for x in range(px1, px2 + 1):
                if y == 7 or x == px1:
                    col = fw[1]  # recessed top-left inner shadow
                elif y == 12:
                    col = fw[4] if x < 28 else fw[3]  # upward bevel bounce light
                else:
                    # subtle vertical oak woodgrain
                    if (x + y) % 5 == 0:
                        col = fw[4] if x < 25 else fw[3]
                    else:
                        col = fw[3] if x < 26 else fw[2]
                put(img, x, y, col)

    # 4. Deep green cushion between the arms (x=12..35, y=14..23)
    # Back crease tucked under backrest
    hline(img, 12, 35, 14, grn[0])

    # Broad 3/4 top plane of deep green cushion (y=15..20)
    for y in range(15, 21):
        for x in range(12, 36):
            if y == 20:
                # Plump front piped seam of cushion top plane
                if x in (12, 35):
                    col = grn[1]
                elif x < 23:
                    col = grn[4]
                elif x < 31:
                    col = grn[3]
                else:
                    col = grn[2]
            else:
                # Top surface shading (top-left lit, right/back shaded)
                if x == 12:
                    col = grn[2]
                elif x == 35 or (x >= 33 and y <= 16):
                    col = grn[1]
                elif x < 23 and y >= 16:
                    col = grn[3]
                elif x < 27 and y >= 18:
                    col = grn[3]
                else:
                    col = grn[2]
            put(img, x, y, col)

    # Soft sheen highlight near front-left of cushion top
    hline(img, 14, 19, 19, grn[4])

    # Three upholstered tuft buttons across cushion top
    for bx in (16, 23, 30):
        put(img, bx, 17, grn[0])
        put(img, bx, 16, grn[1])
        put(img, bx - 1, 17, grn[1])
        put(img, bx, 18, grn[4] if bx < 28 else grn[3])
        put(img, bx + 1, 18, grn[3] if bx < 28 else grn[2])

    # Plump vertical front face of cushion (y=21..23)
    for x in range(12, 36):
        put(img, x, 21, grn[2] if x < 25 else grn[1])
        if x in (16, 23, 30):
            put(img, x, 22, grn[0])  # pleated gather below tufts
        else:
            put(img, x, 22, grn[1])
        put(img, x, 23, grn[0])

    # 5. Sculpted honey-oak front apron & sturdy front legs (y=24..29)
    for x in range(13, 35):
        put(img, x, 24, fw[1])  # shadow directly under cushion roll
        put(img, x, 25, fw[4] if x < 21 else (fw[3] if x < 29 else fw[2]))
        # Arched apron cutout across center
        if 19 <= x <= 28:
            put(img, x, 25, fw[0])
        else:
            put(img, x, 26, fw[0])

    # Front-left oak leg (x=10..13, y=24..29)
    for y in range(24, 29):
        put(img, 10, y, fw[0])
        put(img, 11, y, fw[4])
        put(img, 12, y, fw[3])
        put(img, 13, y, fw[0] if y >= 26 else fw[2])
    hline(img, 10, 13, 29, fw[0])

    # Front-right oak leg (x=34..37, y=24..29)
    for y in range(24, 29):
        put(img, 34, y, fw[0] if y >= 26 else fw[2])
        put(img, 35, y, fw[3])
        put(img, 36, y, fw[1] if y >= 27 else fw[2])
        put(img, 37, y, fw[0])
    hline(img, 34, 37, 29, fw[0])

    # 6. Two oversized tankard handles for arms with large clear transparent gaps inside loops
    glyph_map = {
        "0": fw[0],
        "1": fw[1],
        "2": fw[2],
        "3": fw[3],
        "4": fw[4],
        "5": fw[5],
        "6": ced[6],
        "s": stl[0],
        "S": stl[2],
        "H": stl[5],
    }

    # Left oversized tankard handle (x=1..10, y=8..25); hole at x=5..9, y=13..20 stays transparent '.'
    left_rows = [
        ".....000..",  # y=8  thumb-rest spur outline
        "...0065300",  # y=9  thumb-rest lit top + upper arch outline
        "..065544sS",  # y=10 broad 3/4 top plane of handle + iron collar
        ".0544332SH",  # y=11 front-top curve + steel rivet
        ".04330000s",  # y=12 inner top outline of loop gap
        "05430....0",  # y=13 clear transparent hole (x=6..9)
        "0530.....0",  # y=14 clear transparent hole (x=5..9)
        "0530.....0",  # y=15 clear transparent hole (x=5..9)
        "0430.....0",  # y=16 clear transparent hole (x=5..9)
        "0430.....0",  # y=17 clear transparent hole (x=5..9)
        "0420.....0",  # y=18 clear transparent hole (x=5..9)
        "0320.....0",  # y=19 clear transparent hole (x=5..9)
        "03210....0",  # y=20 clear transparent hole (x=6..9)
        ".03340000s",  # y=21 inner bottom outline + lit top of lower return
        ".0234432SH",  # y=22 lower return curve + steel rivet
        "..012221sS",  # y=23 shaded underside of lower return
        "...0000032",  # y=24 bottom outline + tankard scroll tail
        ".......000",  # y=25 tankard scroll tail tip
    ]

    for dy, row in enumerate(left_rows):
        y = 8 + dy
        for dx, ch in enumerate(row):
            if ch != ".":
                put(img, 1 + dx, y, glyph_map[ch])

    # Right oversized tankard handle (x=37..46, y=8..25); top-left lighting preserved, hole at x=38..42, y=13..20
    right_rows = [
        "..000.....",  # y=8  thumb-rest spur outline
        "0054300...",  # y=9  thumb-rest lit top-left, shaded right
        "Ss445430..",  # y=10 broad 3/4 top plane of handle
        "HS3334320.",  # y=11 steel rivet + front-top curve
        "s00003320.",  # y=12 inner top outline of loop gap
        "0....04310",  # y=13 clear transparent hole (x=38..41)
        "0.....0420",  # y=14 clear transparent hole (x=38..42), inner bevel lit!
        "0.....0420",  # y=15 clear transparent hole (x=38..42)
        "0.....0420",  # y=16 clear transparent hole (x=38..42)
        "0.....0320",  # y=17 clear transparent hole (x=38..42)
        "0.....0310",  # y=18 clear transparent hole (x=38..42)
        "0.....0310",  # y=19 clear transparent hole (x=38..42)
        "0....03210",  # y=20 clear transparent hole (x=38..41)
        "s00004320.",  # y=21 inner bottom outline
        "HS3443210.",  # y=22 lower return curve catches top light inside loop
        "Ss221110..",  # y=23 shaded underside
        "2100000...",  # y=24 bottom outline + tankard scroll tail
        "000.......",  # y=25 tankard scroll tail tip
    ]

    for dy, row in enumerate(right_rows):
        y = 8 + dy
        for dx, ch in enumerate(row):
            if ch != ".":
                put(img, 37 + dx, y, glyph_map[ch])

    # Verify transparent loop holes are completely clear
    for y in range(14, 20):
        for x in range(5, 10):
            if img.getpixel((x, y))[3] != 0:
                raise AssertionError(f"Left handle loop blocked at ({x}, {y})")
        for x in range(38, 43):
            if img.getpixel((x, y))[3] != 0:
                raise AssertionError(f"Right handle loop blocked at ({x}, {y})")

    return img


def make_wheel_of_bread():
    """32x16: Six golden rolls joined around a central bun on a low round bread board, one outer roll pulled forward."""
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    wd = PAL["wood"]
    org = PAL["orange"]
    yel = PAL["yellow"]
    crm = PAL["cream"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow under the round bread board & pulled-forward roll
    for y in range(6, 16):
        for x in range(2, 30):
            dx = (x - 15.8) / 13.8
            dy = (y - 9.8) / 5.4
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, pav[0] if dx * dx + dy * dy > 0.84 else ink[0])
    hline(img, 13, 21, 15, pav[0])
    hline(img, 14, 20, 15, ink[0])

    # 2. Low round wooden bread board in 3/4 view (top ellipse + 2px front thickness)
    bcx, bcy = 15.5, 8.0
    brx, bry = 13.5, 4.9

    def in_board_top(px, py):
        nx = (px - bcx) / brx
        ny = (py - bcy) / bry
        return nx * nx + ny * ny <= 1.0

    def in_board_base(px, py):
        nx = (px - bcx) / brx
        ny = (py - (bcy + 1.5)) / bry
        return nx * nx + ny * ny <= 1.0

    # Front vertical edge thickness of the low round board
    for y in range(3, 15):
        for x in range(1, 31):
            if in_board_base(x, y) and not in_board_top(x, y):
                # Check if outer boundary
                is_edge = any(
                    not in_board_base(x + ox, y + oy) and not in_board_top(x + ox, y + oy)
                    for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )
                if is_edge:
                    put(img, x, y, wd[0])
                else:
                    col = wd[3] if x < 13 else (wd[2] if x < 21 else wd[1])
                    put(img, x, y, col)

    # Top wooden surface of the low round board
    for y in range(2, 14):
        for x in range(1, 31):
            if in_board_top(x, y):
                is_top_outer = any(
                    not in_board_top(x + ox, y + oy) and not in_board_base(x + ox, y + oy)
                    for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )
                is_front_bevel = not in_board_top(x, y + 1) and in_board_base(x, y + 1)
                if is_top_outer:
                    put(img, x, y, wd[0])
                elif is_front_bevel:
                    put(img, x, y, wd[5] if x < 15 else (wd[4] if x < 23 else wd[3]))
                else:
                    # Wood surface with horizontal grain & top-left lighting
                    grain = ((x // 3) + y) % 3
                    if x < 11 and y < 9:
                        col = wd[6] if (grain == 0 and x < 7) else wd[5]
                    elif x < 21:
                        col = wd[4] if grain != 2 else wd[3]
                    else:
                        col = wd[3] if grain == 0 else wd[2]
                    put(img, x, y, col)

    # Cast shadow on board under the wheel of bread
    for y in range(3, 11):
        for x in range(5, 26):
            nx = (x - 15.2) / 9.8
            ny = (y - 6.8) / 3.9
            if nx * nx + ny * ny <= 1.0:
                put(img, x, y, wd[1] if x > 14 else wd[2])

    # 3. Main wheel of bread: 5 joined outer golden rolls + 1 central bun (6th outer roll pulled forward)
    # Track bread pixels on a mask so outer perimeter gets orange[0] while internal join seams get orange[1]
    wheel_mask = set()

    def paint_joined_roll(cx, cy, rx, ry):
        pts = set()
        for y in range(0, 16):
            for x in range(0, 32):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    pts.add((x, y))
        for (x, y) in pts:
            wheel_mask.add((x, y))
            is_seam = any((x + ox, y + oy) not in pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if is_seam:
                put(img, x, y, org[1])  # warm dark-baked crease between joined rolls
            else:
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                light = -0.62 * nx - 0.78 * ny
                if light > 0.56:
                    col = yel[4]
                elif light > 0.34:
                    col = org[5]
                elif light > 0.04:
                    col = org[4]
                elif light > -0.32:
                    col = org[3]
                else:
                    col = org[2]
                put(img, x, y, col)

    # Painter's order back-to-front for the joined wheel:
    # Roll 1 (12 o'clock), Roll 2 (10 o'clock), Roll 3 (2 o'clock), Central Bun, Roll 4 (8 o'clock), Roll 5 (4 o'clock)
    paint_joined_roll(15.0, 2.2, 3.3, 2.2)   # Outer Roll 1 (top)
    paint_joined_roll(9.4, 3.7, 3.4, 2.3)    # Outer Roll 2 (upper-left)
    paint_joined_roll(20.6, 3.7, 3.4, 2.3)   # Outer Roll 3 (upper-right)
    paint_joined_roll(15.0, 5.4, 3.5, 2.5)   # Central Bun
    paint_joined_roll(9.0, 7.2, 3.5, 2.5)    # Outer Roll 4 (lower-left)
    paint_joined_roll(21.0, 7.2, 3.5, 2.5)   # Outer Roll 5 (lower-right)

    # Upgrade outer silhouette of the bread wheel to darkest crust shade orange[0]
    for (x, y) in wheel_mask:
        if any((x + ox, y + oy) not in wheel_mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
            put(img, x, y, org[0])

    # Expose ragged pale torn bread crumb on the central bun & inner corners where the 6th roll pulled away
    torn_socket = {
        (14, 6): crm[5], (15, 6): crm[6], (16, 6): crm[4],
        (12, 7): crm[3], (13, 7): crm[5], (14, 7): crm[6], (15, 7): crm[5],
        (16, 7): crm[4], (17, 7): crm[3], (18, 7): crm[2],
        (12, 8): crm[0], (13, 8): crm[0], (14, 8): crm[0], (15, 8): crm[0],
        (16, 8): crm[0], (17, 8): crm[0], (18, 8): crm[0],
    }
    for (tx, ty), col in torn_socket.items():
        put(img, tx, ty, col)

    # Ensure a clear 1px dark board surface gap at y=9 between the wheel socket and pulled-forward roll
    for gx in range(13, 19):
        put(img, gx, 9, wd[1] if gx >= 15 else wd[2])

    # 4. Outer Roll 6: pulled forward (and slightly right) to expose a prominent pale torn back-left edge
    rcx, rcy, rrx, rry = 16.8, 12.1, 3.9, 2.4
    pulled_pts = set()
    for y in range(10, 15):
        for x in range(12, 22):
            nx = (x - rcx) / rrx
            ny = (y - rcy) / rry
            if nx * nx + ny * ny <= 1.0:
                pulled_pts.add((x, y))

    for (x, y) in pulled_pts:
        is_outer = any((x + ox, y + oy) not in pulled_pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outer:
            put(img, x, y, org[0])
        else:
            nx = (x - rcx) / rrx
            ny = (y - rcy) / rry
            light = -0.55 * nx - 0.80 * ny
            if light > 0.32:
                col = org[5]
            elif light > -0.05:
                col = org[4]
            elif light > -0.40:
                col = org[3]
            else:
                col = org[2]
            put(img, x, y, col)

    # Paint the exposed pale torn edge on the pulled-forward roll (upper-left torn face + crm[0] crumb outline)
    pulled_tear = {
        # Crumb outline along the torn back-left perimeter (cream[0])
        (14, 10): crm[0], (15, 10): crm[0], (16, 10): crm[0], (17, 10): crm[0],
        (13, 11): crm[0], (13, 12): crm[0],
        # Bright fluffy pale torn inner crumb texture
        (14, 11): crm[6], (15, 11): crm[6], (16, 11): crm[5], (17, 11): crm[4],
        (14, 12): crm[5], (15, 12): crm[4], (16, 12): crm[3],
        # Golden baked crust highlight & volume next to the torn edge
        (18, 11): yel[4], (19, 11): org[4],
        (17, 12): org[5], (18, 12): org[4], (19, 12): org[3],
        (14, 13): org[3], (15, 13): org[4], (16, 13): org[3], (17, 13): org[3], (18, 13): org[2], (19, 13): org[1],
    }
    for (tx, ty), col in pulled_tear.items():
        if (tx, ty) in pulled_pts:
            put(img, tx, ty, col)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-tavern-pasties-hamper", (32, 16), make_pasties_hamper()),
        ("fa-tavern-tankard-settle", (48, 32), make_tankard_settle()),
        ("fa-tavern-wheel-of-bread", (32, 16), make_wheel_of_bread()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()