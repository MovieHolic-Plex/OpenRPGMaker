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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in RAMP.values() for c in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, color)


def validate_sprite(img, expected_size=(32, 16)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def draw_hunters_moccasin_basket():
    """
    32x16 px, 3/4 top-down woven bark/splint basket holding a pair of soft buckskin
    moccasins lying toe-to-heel, colorful beadwork lines along the vamps, folded soft
    suede collars (no dark openings facing up), front moccasin toe projecting over
    the dipped front-right rim.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    W = RAMP["wood"]
    DW = RAMP["darkwood"]
    CD = RAMP["cedar"]
    CR = RAMP["cream"]
    WH = RAMP["white"]
    RD = RAMP["red"]
    TL = RAMP["teal"]
    INK = RAMP["ink"]
    PAV = RAMP["pavement"]

    # 1. Soft opaque contact shadow underneath the basket
    hline(img, 7, 25, 15, INK[0])
    px(img, 7, 15, PAV[0])
    px(img, 8, 15, PAV[0])
    px(img, 24, 15, PAV[0])
    px(img, 25, 15, PAV[0])
    px(img, 5, 14, PAV[0])
    px(img, 26, 14, PAV[0])
    px(img, 27, 14, PAV[0])

    # 2. Woven basket tray bounds by row (y -> (x_left, x_right))
    bounds = {
        2: (5, 26),
        3: (3, 28),
        4: (2, 29),
        5: (2, 29),
        6: (2, 29),
        7: (2, 29),
        8: (2, 29),
        9: (3, 29),
        10: (3, 28),
        11: (3, 28),
        12: (4, 27),
        13: (5, 26),
        14: (6, 25),
    }

    # Back braided rim (y=2)
    xl, xr = bounds[2]
    for x in range(xl, xr + 1):
        if x == xl:
            px(img, x, 2, W[1])
        elif x == xr:
            px(img, x, 2, W[0])
        elif x < 18:
            px(img, x, 2, W[4] if (x % 2 == 0) else W[3])
        else:
            px(img, x, 2, W[3] if (x % 2 == 0) else W[2])

    # Interior hollow bed and braided side rims (y=3..7)
    for y in range(3, 8):
        xl, xr = bounds[y]
        px(img, xl, y, W[1])
        px(img, xl + 1, y, W[5] if (y % 2 == 1) else W[4])
        px(img, xr - 1, y, W[3] if (y % 2 == 1) else W[2])
        px(img, xr, y, W[0])
        for x in range(xl + 2, xr - 1):
            if y == 3 or x <= xl + 3:
                px(img, x, y, DW[1])
            else:
                px(img, x, y, W[2] if ((x + y) % 2 == 0) else W[1])

    # Front woven wall (y=9..13) with alternating over-under bark splints
    for y in range(9, 14):
        xl, xr = bounds[y]
        px(img, xl, y, W[1] if y <= 10 else W[0])
        px(img, xr, y, W[0])
        for x in range(xl + 1, xr):
            phase = (x + (y % 2) * 2) % 4
            if y == 9:
                # Subtle rim-undercut shading directly beneath front braided rim
                if x < 15:
                    col = W[4] if phase in (0, 1, 2) else W[2]
                elif x <= 21:
                    col = W[3] if phase in (0, 1, 2) else W[1]
                else:
                    col = W[2] if phase in (0, 1, 2) else W[1]
            else:
                if x < 14:
                    if y == 13:
                        col = W[4] if phase in (0, 1, 2) else W[2]
                    else:
                        col = W[6] if phase == 1 else (W[5] if phase in (0, 2) else W[3])
                elif x <= 20:
                    if y == 13:
                        col = W[3] if phase in (0, 1, 2) else W[1]
                    else:
                        col = W[5] if phase == 1 else (W[4] if phase in (0, 2) else W[2])
                else:
                    col = W[3] if phase == 1 else (W[2] if phase in (0, 2) else W[1])
            px(img, x, y, col)

    # Bottom basket outline (y=14)
    draw.line([(6, 14), (25, 14)], fill=W[0])

    # Front braided rim (y=8), dipping at x=19..25 where the front moccasin toe overhangs
    px(img, 2, 8, W[1])
    for x in range(3, 19):
        twist = x % 3
        px(img, x, 8, W[6] if twist == 0 else (W[5] if twist == 1 else W[3]))
    for x in range(26, 29):
        px(img, x, 8, W[4] if x == 26 else (W[3] if x == 27 else W[2]))
    px(img, 29, 8, W[0])

    # 3. Pair of soft buckskin moccasins lying toe-to-heel inside the basket
    # Upper moccasin (x=5..20, y=1..5): broad stitched toe pointing LEFT, soft folded heel cuff on RIGHT
    # y=1: top contour protruding 1px above back rim
    hline(img, 7, 18, 1, CD[2])
    px(img, 19, 1, CD[1])

    # y=2: lit left vamp + gathered seam + folded light-suede collar flap (no dark opening)
    px(img, 6, 2, CD[2])
    hline(img, 7, 11, 2, CR[5])
    px(img, 8, 2, CR[6])
    px(img, 12, 2, CD[3])  # gathered vamp seam
    hline(img, 13, 17, 2, CR[6])  # soft folded buckskin flap highlight
    px(img, 18, 2, CR[5])
    px(img, 19, 2, CR[3])
    px(img, 20, 2, CD[1])

    # y=3: toe tip + horizontal beadwork line along vamp top + folded flap crease + rounded heel
    px(img, 5, 3, CD[1])
    upper_beads = [WH[6], TL[4], RD[4], WH[6], TL[4], RD[4]]
    for i, bcol in enumerate(upper_beads):
        px(img, 6 + i, 3, bcol)
    px(img, 12, 3, CD[3])
    hline(img, 13, 17, 3, CD[4])  # soft folded leather flap lower edge
    px(img, 15, 3, CR[3])
    px(img, 18, 3, CR[4])
    px(img, 19, 3, CR[3])
    px(img, 20, 3, CD[1])

    # y=4: lower vamp with white bead side accents + arch + shaded lower heel
    px(img, 5, 4, CD[1])
    hline(img, 6, 11, 4, CR[4])
    px(img, 7, 4, WH[6])
    px(img, 9, 4, WH[6])
    px(img, 11, 4, CR[3])
    px(img, 12, 4, CD[4])
    px(img, 13, 4, CD[4])
    hline(img, 14, 18, 4, CR[3])
    px(img, 19, 4, CD[4])
    px(img, 20, 4, CD[0])

    # y=5: lower left sole seam of upper moccasin inside basket
    hline(img, 6, 11, 5, CD[1])

    # Lower moccasin (x=11..26, y=5..9): heel on LEFT, broad stitched toe pointing RIGHT
    # y=5: top contour overlapping in front of upper moccasin
    hline(img, 12, 19, 5, CD[0])
    hline(img, 20, 24, 5, CD[2])

    # y=6: left heel + soft folded light-suede collar flap + vamp seam + lit right vamp top
    px(img, 11, 6, CD[1])
    px(img, 12, 6, CR[4])
    hline(img, 13, 17, 6, CR[6])  # soft folded buckskin flap (no dark opening)
    px(img, 17, 6, CR[5])
    px(img, 18, 6, CD[3])  # gathered vamp seam
    hline(img, 19, 24, 6, CR[5])
    px(img, 21, 6, WH[6])
    px(img, 23, 6, WH[6])
    px(img, 25, 6, CD[2])

    # y=7: heel/arch + folded cuff edge + horizontal beadwork line along right vamp top + toe tip
    px(img, 11, 7, CD[1])
    px(img, 12, 7, CR[4])
    px(img, 13, 7, CR[3])
    hline(img, 14, 17, 7, CD[4])
    px(img, 16, 7, CR[3])
    px(img, 18, 7, CD[3])
    lower_beads = [RD[4], TL[4], WH[6], RD[4], TL[4], WH[6]]
    for i, bcol in enumerate(lower_beads):
        px(img, 19 + i, 7, bcol)
    px(img, 25, 7, CR[4])
    px(img, 26, 7, CD[1])

    # y=8..9: right moccasin's broad stitched toe projecting slightly over the dipped front rim
    # (x=12..18 stays behind the front braided basket rim drawn at y=8)
    px(img, 19, 8, CD[3])
    px(img, 20, 8, CR[3])
    px(img, 21, 8, CD[2])  # puckered toe stitch
    px(img, 22, 8, CR[3])
    px(img, 23, 8, CD[2])  # puckered toe stitch
    px(img, 24, 8, CD[4])
    px(img, 25, 8, CD[3])
    px(img, 26, 8, CD[0])

    # Projecting toe underside edge at y=9 and small cast shadow at y=10
    px(img, 19, 9, W[4])
    hline(img, 20, 25, 9, CD[0])
    hline(img, 21, 25, 10, W[1])

    return img


def draw_bark_salt_cellar():
    """
    32x16 px, 3/4 top-down small square box made of pale birch bark with horizontal
    black lenticel stripes and wooden rim, open top filled with coarse white salt,
    a tiny wooden spoon resting in the salt, and its matching square birch-bark lid
    off and leaning diagonally beside it on the right.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    W = RAMP["wood"]
    FW = RAMP["floorwood"]
    CN = RAMP["concrete"]
    WH = RAMP["white"]
    CW = RAMP["coolwhite"]
    CR = RAMP["cream"]
    KR = RAMP["kuro"]
    INK = RAMP["ink"]
    PAV = RAMP["pavement"]

    # 1. Soft opaque contact shadow on floor (y=15) and dark leaning gap shadow
    px(img, 3, 15, PAV[0])
    hline(img, 4, 27, 15, INK[0])
    px(img, 28, 15, PAV[0])
    px(img, 29, 15, PAV[0])

    # Shadow wedge between right side of box (x=17) and leaning lid (x=18..20)
    vline(img, 18, 8, 14, INK[0])
    vline(img, 19, 11, 14, PAV[0])
    px(img, 19, 14, INK[0])

    # 2. Small square birch-bark box (x=2..17, y=2..14)
    # Top plane: open wooden rim (y=2..7, x=2..17)
    px(img, 2, 2, W[1])
    hline(img, 3, 10, 2, W[4])
    hline(img, 11, 16, 2, W[3])
    px(img, 17, 2, W[0])

    for y in range(3, 7):
        px(img, 2, y, W[1])
        px(img, 3, y, W[5] if y <= 5 else W[4])
        px(img, 16, y, W[3] if y <= 4 else W[2])
        px(img, 17, y, W[0])

    # Coarse white salt filling the square interior (x=4..15, y=3..6)
    draw.rectangle([4, 3, 15, 6], fill=CW[5])

    # 1px recessed inner wood corners at back row y=3 to show hollow square depth
    px(img, 4, 3, W[1])
    px(img, 5, 3, W[2])
    px(img, 14, 3, W[2])
    px(img, 15, 3, W[1])

    # Granular white salt mound highlights & coarse crystal speckles
    for sx, sy in [(6, 3), (7, 3), (9, 3), (11, 3), (5, 4), (6, 4), (8, 4), (7, 5), (9, 5), (6, 6)]:
        px(img, sx, sy, WH[6])
    for sx, sy in [(8, 3), (12, 3), (4, 4), (7, 4), (13, 4), (5, 5), (8, 5), (14, 5), (5, 6), (8, 6)]:
        px(img, sx, sy, CW[4])
    for sx, sy in [(10, 3), (13, 3), (14, 4), (6, 5), (13, 5), (7, 6), (9, 6), (13, 6)]:
        px(img, sx, sy, CW[3])
    for sx, sy in [(15, 4), (15, 5), (4, 6), (14, 6), (15, 6)]:
        px(img, sx, sy, CW[2])

    # Front horizontal wooden rim hoop with spruce-root stitch ticks (y=7)
    px(img, 2, 7, W[1])
    hline(img, 3, 9, 7, W[5])
    hline(img, 10, 15, 7, W[4])
    px(img, 14, 7, W[3])
    px(img, 15, 7, W[3])
    px(img, 16, 7, W[2])
    px(img, 17, 7, W[0])
    # Stitch knots along wooden rim
    px(img, 5, 7, CR[4])
    px(img, 9, 7, CR[4])
    px(img, 13, 7, CR[3])

    # Front face of square box: pale birch bark with horizontal black stripes (y=8..13, x=2..17)
    for y in range(8, 14):
        px(img, 2, y, W[1] if y <= 11 else W[0])
        px(img, 17, y, W[0])
        for x in range(3, 17):
            if y == 8:
                col = CN[4] if x <= 11 else CN[3]
            elif y == 13:
                col = CN[5] if x <= 9 else (CN[4] if x <= 13 else CN[3])
            else:
                if x <= 9:
                    col = CN[6]
                elif x <= 13:
                    col = CN[5]
                elif x <= 15:
                    col = CN[4]
                else:
                    col = CN[3]
            px(img, x, y, col)

    # Distinct horizontal black birch-bark lenticel stripes on the box front face
    birch_stripes_box = [
        (4, 9, KR[1]), (5, 9, KR[0]), (6, 9, KR[0]), (7, 9, KR[1]),
        (12, 9, KR[1]), (13, 9, KR[0]), (14, 9, KR[0]), (15, 9, KR[0]),
        (9, 10, KR[0]), (10, 10, KR[0]), (11, 10, KR[1]),
        (3, 11, KR[0]), (4, 11, KR[0]), (5, 11, KR[0]), (6, 11, KR[1]),
        (11, 11, KR[1]), (12, 11, KR[0]), (13, 11, KR[0]), (14, 11, KR[1]),
        (6, 12, KR[1]), (7, 12, KR[0]), (8, 12, KR[0]), (9, 12, KR[1]),
        (14, 12, KR[1]), (15, 12, KR[0]), (16, 12, KR[0]),
        (4, 13, KR[1]), (5, 13, KR[0]), (6, 13, KR[1]),
        (11, 13, KR[0]), (12, 13, KR[0]), (13, 13, KR[1]),
    ]
    for sx, sy, scol in birch_stripes_box:
        px(img, sx, sy, scol)

    # Bottom wooden base outline of square box (y=14)
    hline(img, 2, 17, 14, W[0])

    # 3. Tiny wooden spoon resting inside the white salt, handle angling up-left over rim
    # Handle tip & shaft (y=1..3)
    hline(img, 5, 7, 1, FW[0])
    px(img, 5, 2, FW[0])
    px(img, 6, 2, FW[5])
    px(img, 7, 2, FW[4])
    px(img, 8, 2, FW[1])
    px(img, 6, 3, FW[1])
    px(img, 7, 3, FW[4])
    px(img, 8, 3, FW[3])
    px(img, 9, 3, FW[1])

    # Spoon bowl nestled in the white salt (x=8..13, y=4..5) holding a pinch of salt
    px(img, 8, 4, FW[2])
    px(img, 9, 4, FW[4])
    px(img, 10, 4, FW[3])
    px(img, 11, 4, WH[6])  # white salt grains inside spoon scoop
    px(img, 12, 4, CW[4])
    px(img, 13, 4, FW[2])

    px(img, 9, 5, FW[1])
    px(img, 10, 5, FW[4])
    px(img, 11, 5, FW[3])
    px(img, 12, 5, FW[2])
    px(img, 13, 5, FW[1])

    # Cool shadow cast by the spoon scoop onto the salt
    px(img, 10, 6, CW[2])
    px(img, 11, 6, CW[2])
    px(img, 12, 6, CW[1])

    # 4. Matching square birch-bark lid off and leaning diagonally beside the box (x=18..29, y=4..14)
    # Segment A (y=4..7, x=18..27): top rests against right side of box
    px(img, 18, 4, W[1])
    hline(img, 19, 25, 4, W[5])  # top bevel thickness of leaning lid
    px(img, 26, 4, W[3])
    px(img, 27, 4, W[0])

    px(img, 18, 5, W[1])
    hline(img, 19, 23, 5, W[4])
    hline(img, 24, 26, 5, W[3])
    px(img, 27, 5, W[0])

    for y in (6, 7):
        px(img, 18, y, W[1])
        px(img, 19, y, W[4])
        for x in range(20, 26):
            px(img, x, y, CN[6] if x <= 23 else CN[5])
        px(img, 26, y, W[3])
        px(img, 27, y, W[0])

    # Segment B (y=8..10, x=19..28): shifted 1px right as lid leans outward
    for y in range(8, 11):
        px(img, 19, y, W[1])
        px(img, 20, y, W[4])
        for x in range(21, 27):
            px(img, x, y, CN[5] if x <= 24 else CN[4])
        px(img, 27, y, W[2])
        px(img, 28, y, W[0])

    # Segment C (y=11..14, x=20..29): shifted another 1px right to rest on floor
    for y in (11, 12):
        px(img, 20, y, W[1])
        px(img, 21, y, W[3])
        for x in range(22, 28):
            px(img, x, y, CN[5] if x <= 24 else CN[4])
        px(img, 28, y, W[2])
        px(img, 29, y, W[0])

    px(img, 20, 13, W[0])
    hline(img, 21, 25, 13, W[3])
    hline(img, 26, 28, 13, W[2])
    px(img, 29, 13, W[0])
    hline(img, 20, 29, 14, W[0])

    # Black horizontal birch-bark stripes on the leaning lid
    birch_stripes_lid = [
        (21, 6, KR[1]), (22, 6, KR[0]), (23, 6, KR[0]), (24, 6, KR[1]),
        (21, 9, KR[0]), (22, 9, KR[1]),
        (25, 10, KR[1]), (26, 10, KR[0]),
        (26, 11, KR[1]), (27, 11, KR[0]),
        (22, 12, KR[1]), (23, 12, KR[0]), (24, 12, KR[0]), (25, 12, KR[1]),
    ]
    for sx, sy, scol in birch_stripes_lid:
        px(img, sx, sy, scol)

    # Small raised wooden handle knob in center of leaning lid (x=23..24, y=8..9)
    px(img, 23, 8, FW[5])
    px(img, 24, 8, FW[3])
    px(img, 23, 9, FW[3])
    px(img, 24, 9, FW[1])
    px(img, 25, 9, CN[2])
    px(img, 24, 10, CN[2])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-hunters-moccasin-basket": draw_hunters_moccasin_basket(),
        "fa-bark-salt-cellar": draw_bark_salt_cellar(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, expected_size=(32, 16))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()