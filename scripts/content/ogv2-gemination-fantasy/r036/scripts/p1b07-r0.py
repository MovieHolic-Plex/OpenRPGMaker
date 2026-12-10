import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

random.seed(42)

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


def px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, y, x0, x1, col):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, col)


def vline(img, x, y0, y1, col):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, col)


def rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        hline(img, y, x0, x1, col)


def draw_copper_coal_iron():
    """32x32 px: Heavy wedge-shaped charcoal iron on a dark slab,
    high wooden grip above the copper lid, row of ember-red vents along flank."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    asphalt = PAL["asphalt"]
    kuro = PAL["kuro"]
    ink = PAL["ink"]
    steel = PAL["steel"]
    brick = PAL["brick"]
    orange = PAL["orange"]
    red = PAL["red"]
    yellow = PAL["yellow"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]

    # 1. Soft opaque contact shadow under the dark slab
    hline(img, 29, 4, 29, kuro[0])
    hline(img, 30, 5, 28, ink[0])
    vline(img, 30, 21, 28, ink[0])
    px(img, 29, 20, ink[0])

    # 2. Dark resting slab (3/4 top plane y=18..25, front face y=26..29)
    draw.polygon([(4, 18), (27, 18), (29, 20), (29, 27), (27, 29), (4, 29), (2, 27), (2, 20)], fill=asphalt[2])
    # Top plane shading of dark slab
    for y in range(19, 26):
        for x in range(3, 29):
            if x + y < 38:
                px(img, x, y, asphalt[3])
            elif x + y > 47:
                px(img, x, y, asphalt[1])
            else:
                px(img, x, y, asphalt[2])
    # Top-left lit bevel of slab
    hline(img, 19, 4, 19, asphalt[4])
    hline(img, 19, 20, 26, asphalt[3])
    vline(img, 3, 20, 24, asphalt[4])
    px(img, 3, 25, asphalt[3])
    # Subtle stone texture pits on slab top
    px(img, 5, 22, asphalt[2])
    px(img, 6, 24, asphalt[4])
    px(img, 26, 21, asphalt[2])
    px(img, 25, 24, asphalt[1])

    # Front top bevel & front vertical thickness of dark slab
    hline(img, 26, 3, 14, asphalt[4])
    hline(img, 26, 15, 23, asphalt[3])
    hline(img, 26, 24, 28, asphalt[2])

    hline(img, 27, 3, 12, asphalt[2])
    hline(img, 27, 13, 24, asphalt[1])
    hline(img, 27, 25, 28, asphalt[0])
    px(img, 9, 27, asphalt[3])
    px(img, 20, 27, asphalt[2])

    hline(img, 28, 3, 14, asphalt[1])
    hline(img, 28, 15, 28, asphalt[0])

    # Slab material outline (asphalt[0])
    hline(img, 18, 4, 27, asphalt[0])
    px(img, 3, 19, asphalt[0])
    px(img, 28, 19, asphalt[0])
    vline(img, 2, 20, 27, asphalt[0])
    vline(img, 29, 20, 27, asphalt[0])
    px(img, 3, 28, asphalt[0])
    px(img, 28, 28, asphalt[0])
    hline(img, 29, 4, 27, asphalt[0])

    # 3. Wedge-shaped Charcoal Iron Geometry (pointing left, x=5..26)
    # Column map: x -> (lid_top, lid_bot, body_bot)
    wedge_cols = {
        5: (15, 16, 21),
        6: (14, 16, 22),
        7: (14, 17, 22),
        8: (13, 17, 23),
        9: (13, 17, 23),
        10: (12, 18, 24),
        11: (12, 18, 24),
        12: (11, 18, 25),
    }
    for x in range(13, 25):
        wedge_cols[x] = (11, 18, 25)
    wedge_cols[25] = (11, 18, 24)
    wedge_cols[26] = (12, 17, 23)

    # Cast shadow of iron onto the slab top plane
    for x, (_, _, bbot) in wedge_cols.items():
        if bbot + 1 <= 25:
            px(img, x + 1, bbot + 1, kuro[0])
        px(img, x + 1, min(25, bbot), asphalt[0])
    for y in range(20, 25):
        px(img, 27, y, asphalt[0])
        if y >= 21:
            px(img, 26, y, kuro[0])

    # 4. Heavy Iron Flank & Soleplate (below copper lid)
    for x, (ltop, lbot, bbot) in wedge_cols.items():
        for y in range(lbot + 1, bbot + 1):
            if x == 5:
                px(img, x, y, kuro[0] if y == bbot else kuro[1])
            elif x == 26:
                px(img, x, y, kuro[0])
            elif y == bbot:
                px(img, x, y, kuro[0])
            elif y == bbot - 1:
                # Heavy soleplate base bevel
                if x <= 11:
                    px(img, x, y, steel[4])
                elif x <= 18:
                    px(img, x, y, kuro[4])
                elif x <= 23:
                    px(img, x, y, kuro[3])
                else:
                    px(img, x, y, kuro[2])
            elif y == lbot + 1:
                # Overhang shadow directly beneath copper lid
                px(img, x, y, kuro[1] if x <= 16 else kuro[0])
            else:
                if x == 6:
                    # Lit front nose prow ridge
                    px(img, x, y, kuro[5])
                elif x <= 12:
                    px(img, x, y, kuro[3] if y <= lbot + 2 else kuro[2])
                elif x <= 21:
                    px(img, x, y, kuro[2])
                else:
                    px(img, x, y, kuro[1])

    # Row of glowing ember-red vents along flank
    # Angled nose-cheek vent (x=9..10)
    px(img, 9, 19, red[0])
    px(img, 10, 19, red[0])
    px(img, 9, 20, red[3])
    px(img, 10, 20, red[2])
    px(img, 9, 21, yellow[4])
    px(img, 10, 21, orange[4])
    px(img, 10, 22, red[3])
    px(img, 9, 22, brick[3])
    px(img, 10, 23, brick[3])

    # Three main flank vents (x=13..14, 17..18, 21..22)
    for vx in (13, 17, 21):
        px(img, vx, 20, red[0])
        px(img, vx + 1, 20, red[0])
        px(img, vx, 21, red[2])
        px(img, vx + 1, 21, red[3])
        px(img, vx, 22, orange[3])
        px(img, vx + 1, 22, red[4])
        px(img, vx, 23, yellow[4])
        px(img, vx + 1, 23, orange[4])
        # Warm ember reflection on soleplate rim below vent
        px(img, vx, 24, brick[3])
        px(img, vx + 1, 24, red[2])
        # Subtle warm catchlight on iron pillar beside vent
        if vx + 2 <= 23:
            px(img, vx + 2, 22, brick[1])

    # 5. Burnished Copper Lid (3/4 top plane of the wedge, y=11..18)
    for x, (ltop, lbot, _) in wedge_cols.items():
        for y in range(ltop, lbot + 1):
            if y == ltop or y == lbot or x == 5 or x == 26:
                px(img, x, y, brick[0])
            elif y == ltop + 1:
                # Top-left lit bevel of copper lid
                if x <= 14:
                    px(img, x, y, orange[5] if x in (9, 10, 12) else brick[6])
                elif x <= 21:
                    px(img, x, y, brick[5])
                else:
                    px(img, x, y, brick[4])
            elif y == lbot - 1:
                # Front overhanging rolled copper rim
                if x <= 15:
                    px(img, x, y, brick[6])
                elif x <= 21:
                    px(img, x, y, brick[5])
                else:
                    px(img, x, y, brick[3])
            else:
                # Broad copper lid surface gradient
                if x <= 11:
                    px(img, x, y, brick[5])
                elif x <= 18:
                    px(img, x, y, brick[5] if y <= 14 else brick[4])
                elif x <= 22:
                    px(img, x, y, brick[4] if y <= 14 else brick[3])
                else:
                    px(img, x, y, brick[2])

    # Small iron nose latch & rear hinge detail on copper lid
    px(img, 7, 15, kuro[4])
    px(img, 8, 15, kuro[2])
    px(img, 24, 14, brick[2])
    px(img, 24, 15, brick[1])

    # 6. Iron Mounting Posts & High Wooden Grip above the Copper Lid
    # Base shadows on lid around post rivets
    hline(img, 15, 11, 14, brick[2])
    hline(img, 15, 22, 24, brick[1])

    # Front-left vertical iron post (x=11..13, y=6..14)
    vline(img, 11, 7, 14, kuro[0])
    vline(img, 12, 7, 14, kuro[4])
    px(img, 12, 8, kuro[5])
    px(img, 12, 9, kuro[5])
    vline(img, 13, 7, 13, kuro[0])
    px(img, 13, 14, kuro[2])
    px(img, 14, 14, kuro[0])

    # Rear-right vertical iron post (x=22..24, y=6..14)
    vline(img, 22, 7, 13, kuro[0])
    px(img, 22, 14, kuro[2])
    px(img, 21, 14, kuro[0])
    vline(img, 23, 7, 14, kuro[3])
    px(img, 23, 13, kuro[2])
    px(img, 23, 14, kuro[2])
    vline(img, 24, 7, 14, kuro[0])

    # High turned wooden grip (x=12..23, y=2..7) leaving clear open gap y=8..10
    hline(img, 2, 12, 23, wood[0])
    for x in range(12, 24):
        # Turned cylinder profile shaded from top-left
        if 14 <= x <= 19:
            px(img, x, 3, cedar[6])
        else:
            px(img, x, 3, cedar[5])
        px(img, x, 4, cedar[4] if x <= 19 else wood[5])
        px(img, x, 5, wood[4] if x <= 18 else wood[3])
        px(img, x, 6, wood[2] if x <= 17 else wood[1])
    # Subtle wood grain detail
    px(img, 16, 4, cedar[5])
    px(img, 20, 5, wood[2])
    hline(img, 7, 12, 23, wood[0])

    # Iron end ferrules & clamping nuts on handle ends (x=9..11 and x=24..26)
    vline(img, 11, 3, 6, kuro[0])
    px(img, 11, 4, kuro[5])
    px(img, 11, 5, kuro[3])
    px(img, 10, 3, kuro[0])
    px(img, 10, 4, kuro[4])
    px(img, 10, 5, kuro[2])
    px(img, 10, 6, kuro[0])
    px(img, 9, 4, kuro[0])
    px(img, 9, 5, kuro[0])

    vline(img, 24, 3, 6, kuro[0])
    px(img, 24, 4, kuro[4])
    px(img, 24, 5, kuro[2])
    px(img, 25, 3, kuro[0])
    px(img, 25, 4, kuro[3])
    px(img, 25, 5, kuro[1])
    px(img, 25, 6, kuro[0])
    px(img, 26, 4, kuro[0])
    px(img, 26, 5, kuro[0])

    return img


def draw_millstone_axle():
    """48x16 px: Thick iron axle across two timber blocks, broad square collar
    rising in the middle, stepped silver ends projecting beyond the wood."""
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))

    kuro = PAL["kuro"]
    ibushi = PAL["ibushi"]
    ink = PAL["ink"]
    steel = PAL["steel"]
    coolwhite = PAL["coolwhite"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]

    # 1. Opaque ground contact shadows under timber blocks & suspended middle collar
    hline(img, 15, 9, 16, kuro[0])
    vline(img, 16, 12, 14, ink[0])
    hline(img, 15, 32, 39, kuro[0])
    vline(img, 39, 12, 14, ink[0])
    hline(img, 14, 20, 28, ink[0])
    px(img, 29, 13, ink[0])

    # 2. Rear top plane of the two timber blocks (visible behind axle at y=1..3)
    for bx0, bx1 in ((9, 15), (32, 38)):
        hline(img, 1, bx0, bx1, wood[0])
        px(img, bx0, 2, wood[0])
        px(img, bx1, 2, wood[0])
        for x in range(bx0 + 1, bx1):
            px(img, x, 2, cedar[5] if x <= bx0 + 3 else cedar[4])
        px(img, bx0, 3, wood[0])
        px(img, bx1, 3, wood[0])

    # 3. Thick Forged Iron Axle (x=9..18 and x=29..38, y=3..11)
    for x in list(range(9, 19)) + list(range(29, 39)):
        in_shadow = x in (29, 30)  # Cast shadow right of rising square collar
        px(img, x, 3, kuro[0])
        px(img, x, 4, kuro[2] if in_shadow else kuro[4])
        if in_shadow:
            px(img, x, 5, kuro[3])
        else:
            px(img, x, 5, ibushi[5] if x in (11, 12, 17, 34, 35) else kuro[5])
        px(img, x, 6, kuro[2] if in_shadow else kuro[4])
        px(img, x, 7, kuro[1] if x == 29 else kuro[3])
        px(img, x, 8, kuro[1] if in_shadow else kuro[2])
        px(img, x, 9, kuro[1])
        px(img, x, 10, kuro[1] if not in_shadow else kuro[0])
        px(img, x, 11, kuro[0])

    # 4. Front half of the two timber blocks (cradling axle, top face y=9..11, end-grain y=12..14)
    for bx0, bx1 in ((9, 15), (32, 38)):
        # Raised cradle cheeks hugging the round axle at y=9..10
        vline(img, bx0, 9, 14, wood[0])
        vline(img, bx1, 9, 14, wood[0])
        px(img, bx0 + 1, 9, cedar[4])
        px(img, bx1 - 1, 9, wood[4])
        # Dark saddle contact crease directly under the iron axle
        hline(img, 9, bx0 + 2, bx1 - 2, kuro[0])

        # Visible front top plane of timber block (y=10..11)
        px(img, bx0 + 1, 10, cedar[5])
        px(img, bx0 + 2, 10, wood[3])
        px(img, bx0 + 3, 10, wood[2])
        px(img, bx0 + 4, 10, wood[3])
        px(img, bx1 - 1, 10, wood[5])

        # Bright front-top bevel of timber block (y=11)
        for x in range(bx0 + 1, bx1):
            px(img, x, 11, cedar[5] if x <= bx0 + 3 else cedar[4])

        # Vertical front face with end-grain wood rings (y=12..13) + bottom outline (y=14)
        grain_row_12 = [wood[4], wood[3], cedar[3], wood[3], wood[2]]
        grain_row_13 = [wood[3], wood[4], wood[2], wood[3], wood[1]]
        for idx, x in enumerate(range(bx0 + 1, bx1)):
            px(img, x, 12, grain_row_12[idx])
            px(img, x, 13, grain_row_13[idx])
        hline(img, 14, bx0, bx1, wood[0])

    # 5. Stepped Silver Ends projecting beyond the wood (left x=1..8, right x=39..46)
    # Left Inner Silver Step 1 (x=5..8, y=4..10, 7px tall)
    hline(img, 4, 5, 8, steel[0])
    hline(img, 10, 5, 8, steel[0])
    for x in range(5, 9):
        px(img, x, 5, coolwhite[5] if x <= 7 else steel[5])
        px(img, x, 6, steel[6] if x <= 7 else steel[5])
        px(img, x, 7, steel[5] if x == 5 else steel[4])
        px(img, x, 8, steel[3])
        px(img, x, 9, steel[2])
    # Step shoulder definition at x=5
    px(img, 5, 5, coolwhite[5])
    px(img, 5, 9, steel[1])

    # Left Outer Silver Step 2 (x=1..4, y=5..9, 5px tall)
    hline(img, 5, 2, 4, steel[0])
    hline(img, 9, 2, 4, steel[0])
    vline(img, 1, 6, 8, steel[0])
    for x in range(2, 5):
        px(img, x, 6, coolwhite[5] if x <= 3 else steel[5])
        px(img, x, 7, steel[6] if x == 2 else steel[4])
        px(img, x, 8, steel[3] if x <= 3 else steel[2])

    # Right Inner Silver Step 1 (x=39..42, y=4..10, 7px tall)
    hline(img, 4, 39, 42, steel[0])
    hline(img, 10, 39, 42, steel[0])
    for x in range(39, 43):
        px(img, x, 5, steel[5] if x == 39 else coolwhite[5])
        px(img, x, 6, steel[4] if x == 39 else steel[6])
        px(img, x, 7, steel[4])
        px(img, x, 8, steel[3])
        px(img, x, 9, steel[2])
    px(img, 42, 7, steel[2])
    px(img, 42, 8, steel[1])

    # Right Outer Silver Step 2 (x=43..46, y=5..9, 5px tall)
    hline(img, 5, 43, 45, steel[0])
    hline(img, 9, 43, 45, steel[0])
    vline(img, 46, 6, 8, steel[0])
    for x in range(43, 46):
        px(img, x, 6, steel[5] if x == 43 else coolwhite[5])
        px(img, x, 7, steel[4] if x == 43 else steel[5])
        px(img, x, 8, steel[2] if x == 43 else steel[3])

    # 6. Broad Square Collar rising in the middle (x=19..28, y=1..13)
    # Outline of square collar
    hline(img, 1, 19, 28, kuro[0])
    hline(img, 13, 19, 28, kuro[0])
    vline(img, 19, 1, 13, kuro[0])
    vline(img, 28, 1, 13, kuro[0])

    # 3/4 Top plane of square collar (y=2..5)
    for y in range(2, 5):
        for x in range(20, 28):
            if y == 2 and x <= 25:
                px(img, x, y, kuro[6])
            elif x + y <= 26:
                px(img, x, y, kuro[5])
            else:
                px(img, x, y, kuro[4])
    # Forged top keyway seam detail
    px(img, 23, 3, kuro[3])
    px(img, 24, 3, kuro[6])

    # Crisp front-top edge bevel of square collar (y=5)
    hline(img, 5, 20, 24, ibushi[6])
    hline(img, 5, 25, 27, kuro[5])

    # Heavy forged front face of square collar (y=6..12)
    for y in range(6, 13):
        for x in range(20, 28):
            if y == 12:
                px(img, x, y, kuro[1])
            elif x == 20 and y <= 10:
                px(img, x, y, kuro[4])
            elif x + y <= 30:
                px(img, x, y, kuro[3])
            else:
                px(img, x, y, kuro[2])

    # Recessed central drive lug / rivets on collar front face
    vline(img, 23, 7, 11, kuro[1])
    vline(img, 24, 7, 11, kuro[4])
    px(img, 21, 8, kuro[5])
    px(img, 21, 9, kuro[1])
    px(img, 26, 8, kuro[4])
    px(img, 26, 9, kuro[1])

    return img


def draw_single_ploughshare(img, ox, oy, is_front):
    """Helper to draw one broad curved steel ploughshare at offset (ox, oy)."""
    kuro = PAL["kuro"]
    steel = PAL["steel"]
    coolwhite = PAL["coolwhite"]
    white = PAL["white"]

    base_top = [
        23, 22, 21, 20, 19, 18, 17, 16, 16, 15,
        15, 14, 14, 14, 14, 14, 14, 14, 15, 15,
        16, 16, 17, 18, 19,
    ]
    base_bot = [
        23, 24, 25, 25, 26, 26, 27, 27, 27, 27,
        28, 28, 28, 28, 28, 28, 28, 27, 27, 27,
        26, 26, 25, 25, 24,
    ]

    for dx in range(25):
        x = 2 + ox + dx
        yt = base_top[dx] + oy
        yb = base_bot[dx] + oy

        # Subtle contact occlusion shadow cast onto the nested share behind
        if yt - 1 >= 0 and img.getpixel((x, yt - 1))[3] == 255:
            px(img, x, yt - 1, steel[1] if dx < 18 else kuro[1])

        if dx == 0:
            # Sharp triangular nose tip
            px(img, x, yt, steel[0])
            continue

        if dx == 24:
            # Right wing heel outline
            vline(img, x, yt, yb, steel[0])
            continue

        height = yb - yt + 1
        for y in range(yt, yb + 1):
            if y == yt:
                # Top/back outline along triangular nose and dark curved back
                px(img, x, y, kuro[0] if dx >= 3 else steel[0])
            elif y == yb:
                # Front cutting edge bottom outline
                px(img, x, y, steel[0])
            elif y == yb - 1:
                # Bright honed cutting edge sweeping across the front
                if dx <= 15:
                    px(img, x, y, white[6] if (is_front and 4 <= dx <= 12) else coolwhite[5])
                elif dx <= 20:
                    px(img, x, y, coolwhite[4])
                else:
                    px(img, x, y, steel[6])
            elif y == yb - 2 and height >= 5:
                # Upper bevel of the bright cutting edge
                if dx <= 15:
                    px(img, x, y, coolwhite[4] if is_front else steel[6])
                elif dx <= 21:
                    px(img, x, y, steel[6] if is_front else steel[5])
                else:
                    px(img, x, y, steel[5])
            elif y == yt + 1 and dx >= 3:
                # Rolled crest of the dark curved back
                if 5 <= dx <= 15:
                    px(img, x, y, kuro[3])
                elif dx <= 21:
                    px(img, x, y, kuro[2])
                else:
                    px(img, x, y, kuro[1])
            elif y == yt + 2 and dx >= 4 and height >= 6:
                # Deep concave shadow under the dark curved back
                px(img, x, y, kuro[1] if dx <= 19 else kuro[0])
            elif y == yt + 3 and dx >= 6 and height >= 9:
                # Transition from dark curved back into broad steel wing
                px(img, x, y, steel[2] if dx <= 18 else steel[1])
            elif y == yb - 3 and height >= 9:
                # Grind shoulder above the bright front bevel
                px(img, x, y, steel[5] if dx <= 16 else steel[4])
            else:
                # Broad brushed-steel top surface with diagonal metallic sheen
                if dx == 23:
                    px(img, x, y, steel[2])
                else:
                    sheen = dx + (y - oy)
                    if 26 <= sheen <= 31 and dx <= 16:
                        px(img, x, y, steel[5])
                    elif dx <= 15:
                        px(img, x, y, steel[4])
                    elif dx <= 20:
                        px(img, x, y, steel[3])
                    else:
                        px(img, x, y, steel[2])

        # Forged chisel ridge along the triangular nose facet
        if 1 <= dx <= 7:
            ry = yt + max(1, (yb - yt) // 2)
            if yt < ry < yb:
                px(img, x, ry, coolwhite[4] if dx <= 3 else steel[5])

    # Countersunk square plough-bolt holes on the broad frontmost share
    if is_front:
        for hx in (2 + ox + 13, 2 + ox + 18):
            hy = oy + 20
            px(img, hx, hy, kuro[0])
            px(img, hx + 1, hy, steel[1])
            px(img, hx, hy + 1, steel[1])
            px(img, hx + 1, hy + 1, steel[5])


def draw_steel_ploughshare_stack():
    """32x32 px: Three broad steel ploughshares nested on the ground,
    offset triangular noses, dark curved backs, bright cutting edge across front."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    kuro = PAL["kuro"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadows under front cutting edge and nested right wing heels
    hline(img, 28, 7, 25, kuro[0])
    hline(img, 29, 10, 23, ink[0])
    hline(img, 27, 4, 8, kuro[0])
    hline(img, 27, 22, 26, kuro[0])
    # Contact shadows under the three staggered right wing ends
    px(img, 30, 15, asphalt[0])
    px(img, 31, 14, ink[0])
    px(img, 28, 20, asphalt[0])
    px(img, 29, 19, ink[0])
    px(img, 26, 25, kuro[0])
    px(img, 27, 25, ink[0])

    # 2. Draw three nested shares back-to-front with staggered triangular noses:
    # Back share (#1): nose at (6, 13), dark curved back at y=4..6
    draw_single_ploughshare(img, ox=4, oy=-10, is_front=False)
    # Middle share (#2): nose at (4, 18), dark curved back at y=9..11
    draw_single_ploughshare(img, ox=2, oy=-5, is_front=False)
    # Front share (#3): nose at (2, 23), dark curved back at y=14..16, bright front edge y=23..28
    draw_single_ploughshare(img, ox=0, oy=0, is_front=True)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(
                f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
            )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-copper-coal-iron", (32, 32), draw_copper_coal_iron),
        ("fa-millstone-axle", (48, 16), draw_millstone_axle),
        ("fa-steel-ploughshare-stack", (32, 32), draw_steel_ploughshare_stack),
    ]

    for sprite_id, size, builder in sprites:
        img = builder()
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()