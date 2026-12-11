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


PAL = {name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for shades in PAL.values()
    for rgba in shades
}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect(draw, x0, y0, x1, y1, fill=None, outline=None):
    draw.rectangle([x0, y0, x1, y1], fill=fill, outline=outline)


def draw_mattress():
    """
    fa-camp-pack-blanket-mattress (32x32):
    A moss-green travel mattress folds into three thick connected pads,
    with the top pad tipped back and two cream seams dividing the exposed front edge.
    """
    rng = random.Random(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    moss = PAL["moss"]
    cream = PAL["cream"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # Opaque ground contact shadow
    hline(img, 3, 28, 28, pavement[0])
    hline(img, 4, 27, 28, ink[0])
    hline(img, 4, 27, 29, pavement[0])
    hline(img, 6, 25, 29, ink[0])
    hline(img, 8, 23, 30, pavement[0])

    # --- PAD 1 (Bottom thick pad, y=23..27, x=2..28) ---
    rect(draw, 3, 23, 27, 26, fill=moss[2])
    hline(img, 4, 26, 27, moss[0])  # Bottom outline
    px(img, 3, 26, moss[0])
    px(img, 27, 26, moss[0])
    vline(img, 2, 23, 25, moss[0])
    vline(img, 28, 23, 25, moss[0])

    # Volume shading on Pad 1 front edge
    hline(img, 5, 18, 23, moss[4])
    hline(img, 19, 25, 23, moss[3])
    hline(img, 26, 27, 23, moss[2])

    hline(img, 4, 16, 24, moss[3])
    hline(img, 17, 24, 24, moss[2])
    hline(img, 25, 27, 24, moss[1])

    hline(img, 4, 13, 25, moss[2])
    hline(img, 14, 27, 25, moss[1])

    hline(img, 4, 11, 26, moss[2])
    hline(img, 12, 26, 26, moss[1])

    # Subtle fabric cushion creases on Pad 1
    for cx in (10, 19):
        px(img, cx, 24, moss[4] if cx < 15 else moss[3])
        px(img, cx + 1, 25, moss[1])

    # --- CREAM SEAM #2 (Lower cream piped seam dividing Pad 2 and Pad 1, y=21..22) ---
    hline(img, 5, 27, 21, cream[5])
    hline(img, 6, 14, 21, cream[6])
    hline(img, 22, 26, 21, cream[4])
    px(img, 27, 21, cream[2])
    px(img, 5, 21, cream[0])
    px(img, 28, 21, cream[0])

    hline(img, 5, 27, 22, cream[3])
    hline(img, 6, 13, 22, cream[4])
    hline(img, 22, 26, 22, cream[2])
    px(img, 27, 22, cream[1])
    px(img, 5, 22, cream[0])
    px(img, 28, 22, cream[0])

    # Piped stitch cadence along lower cream seam
    for sx in range(8, 25, 3):
        px(img, sx, 21, cream[4] if sx < 18 else cream[3])
        px(img, sx, 22, cream[2] if sx < 18 else cream[1])

    # --- PAD 2 (Middle thick pad, y=17..20 front face + left C-fold loop connecting Pad 1 & 2) ---
    rect(draw, 3, 17, 28, 20, fill=moss[2])
    vline(img, 2, 18, 22, moss[0])
    px(img, 3, 17, moss[0])
    vline(img, 29, 17, 19, moss[0])
    px(img, 28, 20, moss[0])

    # Left continuous C-fold loop connecting Pad 1 and Pad 2 (x=3..4, y=18..25)
    vline(img, 3, 18, 24, moss[5])
    px(img, 3, 25, moss[4])
    vline(img, 4, 18, 20, moss[4])
    px(img, 4, 21, moss[3])
    px(img, 4, 22, moss[2])
    px(img, 4, 23, moss[4])

    # Volume shading on Pad 2 front edge
    hline(img, 4, 17, 17, moss[4])
    hline(img, 18, 25, 17, moss[3])
    hline(img, 26, 28, 17, moss[2])

    hline(img, 5, 16, 18, moss[3])
    hline(img, 17, 24, 18, moss[2])
    hline(img, 25, 28, 18, moss[1])

    hline(img, 4, 13, 19, moss[2])
    hline(img, 14, 28, 19, moss[1])

    hline(img, 5, 27, 20, moss[1])

    for cx in (11, 20):
        px(img, cx, 18, moss[4] if cx < 15 else moss[3])
        px(img, cx + 1, 19, moss[1])

    # --- CREAM SEAM #1 (Upper cream piped seam dividing upper/middle front edge, y=15..16) ---
    px(img, 3, 15, moss[0])
    px(img, 4, 15, cream[0])
    hline(img, 5, 13, 15, cream[6])
    hline(img, 14, 21, 15, cream[5])
    hline(img, 22, 25, 15, cream[4])
    px(img, 26, 15, cream[2])

    px(img, 3, 16, moss[0])
    px(img, 4, 16, cream[0])
    hline(img, 5, 13, 16, cream[4])
    hline(img, 14, 21, 16, cream[3])
    hline(img, 22, 25, 16, cream[2])
    px(img, 26, 16, cream[0])

    for sx in range(7, 24, 3):
        px(img, sx, 15, cream[4] if sx < 17 else cream[3])
        px(img, sx, 16, cream[2] if sx < 17 else cream[1])

    # Right-rear continuous fold hinge connecting Pad 2 up to tipped-back Pad 3 (x=27..29, y=11..16)
    for hy in range(13, 17):
        px(img, 27, hy, moss[2])
        px(img, 28, hy, moss[1])
        px(img, 29, hy, moss[0])

    # --- EXPOSED TOP LEDGE OF PAD 2 & SHADOW WEDGE UNDER TIPPED-BACK PAD 3 (y=13..14) ---
    px(img, 3, 14, moss[0])
    hline(img, 4, 14, 14, moss[4])
    hline(img, 15, 23, 14, moss[3])
    hline(img, 24, 26, 14, moss[2])

    px(img, 4, 13, moss[0])
    hline(img, 5, 11, 13, moss[1])
    hline(img, 12, 24, 13, moss[0])
    hline(img, 25, 26, 13, moss[1])

    # --- PAD 3 (Top thick pad, tipped back at an upward tilt! y=2..12) ---
    # Lifted & slightly recessed front pad edge of Pad 3 (y=10..12, x=4..28)
    px(img, 4, 10, moss[0])
    hline(img, 5, 17, 10, moss[5])  # Sunlit tipped-up front crest
    hline(img, 18, 25, 10, moss[4])
    hline(img, 26, 27, 10, moss[3])
    px(img, 28, 10, moss[0])

    px(img, 4, 11, moss[0])
    hline(img, 5, 15, 11, moss[3])
    hline(img, 16, 24, 11, moss[2])
    hline(img, 25, 27, 11, moss[1])
    px(img, 28, 11, moss[0])

    px(img, 4, 12, moss[0])
    hline(img, 5, 12, 12, moss[2])
    hline(img, 13, 27, 12, moss[1])
    px(img, 28, 12, moss[0])
    px(img, 29, 12, moss[0])

    # Tilted top plane of Pad 3 (y=2..9), widening toward its lifted front edge
    top_spans = {
        2: (7, 25),
        3: (6, 26),
        4: (6, 26),
        5: (5, 26),
        6: (5, 27),
        7: (5, 27),
        8: (4, 27),
        9: (4, 28),
    }
    hline(img, 7, 25, 2, moss[0])
    for ty in range(3, 10):
        x0, x1 = top_spans[ty]
        px(img, x0, ty, moss[0])
        px(img, x1, ty, moss[0])
        for tx in range(x0 + 1, x1):
            # Top-left directional lighting across tilted cushion surface
            light_val = (tx - x0) + (ty - 3) * 0.9
            if ty == 3 and tx < 19:
                col = moss[5]
            elif tx == x0 + 1 and ty <= 8:
                col = moss[5]
            elif light_val < 11.5:
                col = moss[4]
            elif light_val < 18.5:
                col = moss[3]
            else:
                col = moss[2]
            px(img, tx, ty, col)

    # Subtle quilted tufts & woven texture on Pad 3's tilted top surface
    tufts = [(10, 5), (16, 5), (21, 5), (9, 7), (15, 7), (21, 7)]
    for qx, qy in tufts:
        px(img, qx, qy, moss[2])
        px(img, qx + 1, qy + 1, moss[5] if qx < 17 else moss[4])

    for _ in range(5):
        wx = rng.randint(7, 23)
        wy = rng.randint(4, 8)
        if img.getpixel((wx, wy)) == moss[4]:
            px(img, wx, wy, moss[5] if wx < 13 else moss[3])

    return img


def draw_potato_roaster():
    """
    fa-camp-potato-roaster (32x32):
    A squat red clay roaster holds three split golden potatoes in its open top,
    and a single broad ember slot cuts across its blackened front.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    brick = PAL["brick"]
    kuro = PAL["kuro"]
    asphalt = PAL["asphalt"]
    red = PAL["red"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    cha = PAL["cha"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # Opaque ground contact shadow
    hline(img, 5, 26, 28, pavement[0])
    hline(img, 6, 25, 28, ink[0])
    hline(img, 6, 25, 29, pavement[0])
    hline(img, 8, 23, 29, ink[0])
    hline(img, 10, 21, 30, pavement[0])

    # Squat red clay roaster silhouette row spans (y=5..27)
    pot_spans = {
        5: (9, 22),
        6: (7, 24),
        7: (5, 26),
        8: (4, 27),
        9: (3, 28),
        10: (3, 28),
        11: (2, 29),  # Stubby clay side lug handles (y=11..14)
        12: (2, 29),
        13: (2, 29),
        14: (2, 29),
        15: (3, 28),
        16: (3, 28),
        17: (3, 28),
        18: (3, 28),
        19: (3, 28),
        20: (3, 28),
        21: (3, 28),
        22: (4, 27),
        23: (4, 27),
        24: (5, 26),
        25: (6, 25),
        26: (7, 24),
        27: (9, 22),
    }

    # Base fill & cylindrical red clay shading
    for y, (x0, x1) in pot_spans.items():
        if y in (5, 27):
            hline(img, x0, x1, y, brick[0])
            continue
        for x in range(x0, x1 + 1):
            # Check outer boundary against adjacent rows for watertight outline
            prev_span = pot_spans.get(y - 1, (99, -1))
            next_span = pot_spans.get(y + 1, (99, -1))
            is_outline = (
                x == x0
                or x == x1
                or x < prev_span[0]
                or x > prev_span[1]
                or x < next_span[0]
                or x > next_span[1]
            )
            if is_outline:
                px(img, x, y, brick[0])
            else:
                # Top-left lit terracotta cylindrical shading
                nx = (x - 15.5) / 13.0
                ny = (y - 16.0) / 11.5
                shade = -0.65 * nx - 0.45 * ny
                if shade > 0.42:
                    col = brick[6]
                elif shade > 0.16:
                    col = brick[5]
                elif shade > -0.14:
                    col = brick[4]
                elif shade > -0.42:
                    col = brick[3]
                else:
                    col = brick[2]
                px(img, x, y, col)

    # Wheel-thrown clay shoulder groove & rim highlights
    for x in range(4, 28):
        if y := 15:
            if x < 14:
                px(img, x, y, brick[3])
            elif x < 23:
                px(img, x, y, brick[2])
            else:
                px(img, x, y, brick[1])
    # Side lug handle details (left lit, right shaded)
    px(img, 3, 12, brick[6])
    px(img, 3, 13, brick[5])
    px(img, 28, 12, brick[2])
    px(img, 28, 13, brick[1])

    # Open top recessed coal/ash basin (y=7..13)
    basin_spans = {
        7: (8, 23),
        8: (6, 25),
        9: (5, 26),
        10: (5, 26),
        11: (5, 26),
        12: (6, 25),
        13: (8, 23),
    }
    for y, (bx0, bx1) in basin_spans.items():
        for x in range(bx0, bx1 + 1):
            if y == 7 or x == bx0:
                px(img, x, y, kuro[0])
            elif (x + y) % 5 == 0:
                px(img, x, y, red[1])
            elif (x * 3 + y) % 7 == 0:
                px(img, x, y, asphalt[1])
            else:
                px(img, x, y, kuro[1])

    # Thick front red-clay rim lip curving below the open basin (y=13..14)
    for x in range(7, 25):
        ry = 14 if 8 <= x <= 23 else 13
        if x < 14:
            px(img, x, ry, brick[6])
        elif x < 20:
            px(img, x, ry, brick[5])
        else:
            px(img, x, ry, brick[4])

    # Tiny glowing coal sparks peeking between potatoes in the open top
    for cx, cy, cc in [
        (11, 10, red[3]),
        (12, 11, orange[3]),
        (11, 12, red[2]),
        (19, 10, orange[3]),
        (20, 11, red[3]),
        (19, 12, red[2]),
    ]:
        px(img, cx, cy, cc)

    # Helper to draw a plump roasted golden potato split down the middle
    def draw_split_potato(px0, py0, right_shade=False):
        # 6x6 rounded potato silhouette
        for dy in range(6):
            for dx in range(6):
                if (dx in (0, 5) and dy in (0, 5)):
                    continue
                x, y = px0 + dx, py0 + dy
                # Roasted skin outline / jacket
                is_skin = (
                    dy == 0
                    or dy == 5
                    or dx == 0
                    or dx == 5
                    or (dx in (1, 4) and dy in (0, 5))
                )
                if is_skin:
                    if dy == 0 and dx <= 3:
                        px(img, x, y, cha[4] if not right_shade else cha[3])
                    elif dx == 0 and dy <= 3:
                        px(img, x, y, cha[3])
                    elif dy == 5 or dx == 5:
                        px(img, x, y, orange[0])
                    else:
                        px(img, x, y, orange[1])
                else:
                    # Fluffy golden interior split by a central cleft (dx=2..3)
                    if dx == 1:
                        col = yellow[5] if dy <= 2 else yellow[4]
                    elif dx == 2:
                        if dy == 1:
                            col = yellow[5]
                        elif dy == 2:
                            col = cream[6]  # Steaming hot buttery cleft highlight
                        elif dy == 3:
                            col = yellow[4]
                        else:
                            col = yellow[3]
                    elif dx == 3:
                        # Toasted split seam down the center
                        if dy == 1:
                            col = orange[3]
                        elif dy in (2, 3):
                            col = yellow[2]
                        else:
                            col = orange[2]
                    else:  # dx == 4 (right golden lobe)
                        if dy <= 2:
                            col = yellow[4] if not right_shade else yellow[3]
                        else:
                            col = yellow[3] if not right_shade else yellow[2]
                    px(img, x, y, col)

    # Three split golden potatoes nestled in the open top
    draw_split_potato(5, 7, right_shade=False)    # Left potato
    draw_split_potato(13, 6, right_shade=False)   # Center-back potato
    draw_split_potato(21, 7, right_shade=True)    # Right potato

    # --- BLACKENED FRONT (Soot & char across front belly, y=16..27) ---
    soot_spans = {
        16: (11, 20),
        17: (8, 23),
        18: (7, 24),
        19: (7, 24),
        20: (6, 25),
        21: (6, 25),
        22: (6, 25),
        23: (6, 25),
        24: (7, 24),
        25: (8, 23),
        26: (8, 23),
        27: (9, 22),
    }
    for y, (sx0, sx1) in soot_spans.items():
        if y == 27:
            # Outline blackened bottom-front material with darkest shade of kuro ramp
            hline(img, sx0, sx1, y, kuro[0])
            continue
        for x in range(sx0, sx1 + 1):
            if x == sx0 or x == sx1 or (y == 16 and x in (sx0, sx1)):
                # Scorched transition border between red clay and soot
                px(img, x, y, brick[1] if (x + y) % 2 == 0 else asphalt[1])
            elif y in (17, 18) and 9 <= x <= 14:
                px(img, x, y, kuro[3])  # Subtle matte ash highlight on upper-left brow
            elif x < 15 and y < 25:
                px(img, x, y, kuro[2])
            elif y == 26:
                px(img, x, y, kuro[0] if x in (8, 23) else kuro[1])
            else:
                px(img, x, y, kuro[1])

    # --- SINGLE BROAD EMBER SLOT CUTTING ACROSS BLACKENED FRONT (x=9..22, y=20..24) ---
    # Deep soot arch top lip
    hline(img, 10, 21, 20, kuro[0])
    px(img, 9, 20, kuro[1])
    px(img, 22, 20, kuro[0])

    # Slot side walls
    for sy in (21, 22, 23):
        px(img, 8, sy, kuro[1])
        px(img, 9, sy, kuro[0])
        px(img, 22, sy, kuro[0])

    # Glowing hot ember bed inside the broad slot (x=10..21, y=21..23)
    row21 = [kuro[0], red[1], red[2], orange[2], red[1], kuro[0], red[2], orange[3], red[2], red[1], red[2], kuro[0]]
    row22 = [red[2], orange[3], orange[4], yellow[4], orange[3], red[3], orange[4], yellow[4], orange[3], red[3], orange[3], red[2]]
    row23 = [orange[2], orange[4], yellow[4], orange[5], orange[4], orange[3], yellow[4], orange[5], orange[4], orange[3], orange[2], red[2]]
    for idx, x in enumerate(range(10, 22)):
        px(img, x, 21, row21[idx])
        px(img, x, 22, row22[idx])
        px(img, x, 23, row23[idx])

    # Fire-lit lower sill of the broad ember slot (y=24, x=9..22)
    px(img, 9, 24, kuro[1])
    px(img, 22, 24, kuro[0])
    for x in range(10, 22):
        if x in (12, 13, 16, 17):
            px(img, x, 24, orange[2])
        elif x in (11, 14, 15, 18, 19):
            px(img, x, 24, red[2])
        else:
            px(img, x, 24, orange[1])

    return img


def draw_birch_fan():
    """
    fa-camp-birch-fan (32x16):
    A broad paddle of cream birch bark lies flat, with a scalloped outer edge,
    dark bark stripes across its back and a short leather-wrapped grip.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    cream = PAL["cream"]
    wood = PAL["wood"]
    cha = PAL["cha"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # Scalloped cream birch bark paddle top-plane spans (y=1..11)
    # 4 crisp outer scallops on the right:
    # Lobe 1 (y=2, x=26), Notch 1 (y=3, x=24),
    # Lobe 2 (y=4..5, x=28..29), Notch 2 (y=6, x=26),
    # Lobe 3 (y=7..8, x=29..28), Notch 3 (y=9, x=24),
    # Lobe 4 (y=10, x=26).
    top_spans = {
        1: (15, 23),
        2: (12, 26),
        3: (10, 24),
        4: (9, 28),
        5: (9, 29),
        6: (9, 26),
        7: (9, 29),
        8: (10, 28),
        9: (11, 24),
        10: (13, 26),
        11: (15, 23),
    }

    top_mask = set()
    for y, (x0, x1) in top_spans.items():
        for x in range(x0, x1 + 1):
            top_mask.add((x, y))

    # Draw ground contact shadow & 3/4 layered birch-bark front edge thickness first
    for x in range(10, 30):
        ys = [y for (mx, y) in top_mask if mx == x]
        if not ys:
            continue
        # Every bottom edge segment in column x (handles overhanging scallops cleanly!)
        for y in ys:
            if (x, y + 1) not in top_mask:
                # If below main lower half (y >= 7), show 2px front face (bark edge + outline) + shadow
                if y >= 7:
                    bark_shade = cream[2] if x < 19 else cream[1]
                    px(img, x, y + 1, bark_shade)
                    px(img, x, y + 2, cream[0])
                    if y + 3 <= 14:
                        px(img, x, y + 3, ink[0] if 14 <= x <= 24 else pavement[0])
                else:
                    # Upper overhanging scallop notches get crisp 1px dark bark edge
                    px(img, x, y + 1, cream[0])

    # Render top surface of the broad cream birch-bark paddle with top-left lighting
    for (x, y) in sorted(top_mask):
        is_top_or_side_outline = (
            (x, y - 1) not in top_mask
            or (x - 1, y) not in top_mask
            or (x + 1, y) not in top_mask
        )
        if is_top_or_side_outline:
            px(img, x, y, cream[0])
        else:
            # Gentle camber & subtle fluted fan ribs toward the 4 outer scallops
            light_score = (x - 10) * 0.45 + (y - 2) * 0.85
            if y <= 3 and x <= 21:
                col = cream[6]
            elif light_score < 5.2:
                col = cream[6]
            elif light_score < 9.5:
                col = cream[5]
            elif light_score < 13.2:
                col = cream[4]
            else:
                col = cream[3]

            # Subtle radial fan rib highlights feeding each scallop lobe
            if (y == 5 and 15 <= x <= 26) or (y == 7 and 16 <= x <= 25):
                if col == cream[4]:
                    col = cream[5]
            if (y == 6 and 18 <= x <= 25) or (y == 9 and 17 <= x <= 23):
                if col == cream[5]:
                    col = cream[4]
            px(img, x, y, col)

    # --- DARK BARK STRIPES ACROSS ITS BACK (Authentic birch lenticel bands) ---
    # Stripe 1 (x=13..14)
    vline(img, 13, 4, 7, wood[1])
    px(img, 13, 3, cream[1])
    px(img, 13, 8, cream[0])
    px(img, 14, 5, cream[1])
    px(img, 14, 6, cream[2])

    # Stripe 2 (x=16..17, split birch lenticel band)
    vline(img, 16, 3, 6, wood[1])
    px(img, 16, 2, cream[0])
    px(img, 17, 4, cream[1])
    px(img, 17, 5, cream[2])
    vline(img, 16, 9, 10, wood[1])
    px(img, 16, 8, cream[1])

    # Stripe 3 (x=19..20, long prominent dark bark stripe across center back)
    vline(img, 19, 5, 9, wood[1])
    px(img, 19, 4, cream[0])
    px(img, 19, 10, cream[0])
    px(img, 20, 6, cream[0])
    px(img, 20, 7, cream[1])
    px(img, 18, 8, cream[2])

    # Stripe 4 (x=22..23, staggered upper & lower dark bark stripes)
    vline(img, 22, 3, 5, wood[1])
    px(img, 22, 2, cream[0])
    px(img, 23, 4, cream[1])
    vline(img, 22, 8, 10, wood[1])
    px(img, 22, 7, cream[1])
    px(img, 23, 9, cream[2])

    # Stripe 5 (x=25..26, outer back bark stripe)
    vline(img, 25, 5, 8, wood[1])
    px(img, 25, 4, cream[0])
    px(img, 26, 7, cream[1])

    # --- SHORT LEATHER-WRAPPED GRIP (Left side, x=1..11, y=4..12) ---
    # Contact shadow under grip & leather collar
    hline(img, 2, 7, 11, ink[0])
    px(img, 1, 11, pavement[0])
    hline(img, 8, 11, 12, ink[0])

    # Leather cross-lashed collar clamping paddle neck (x=8..11, y=4..11)
    hline(img, 8, 10, 4, cha[0])
    hline(img, 8, 10, 11, cha[0])
    vline(img, 11, 5, 10, cha[0])

    px(img, 8, 5, cha[5])
    px(img, 9, 5, cha[6])
    px(img, 10, 5, cha[4])

    # Cross-lashed leather X-binding on collar
    px(img, 8, 6, cha[4])
    px(img, 9, 6, cha[2])
    px(img, 10, 6, cha[5])

    px(img, 8, 7, cha[5])
    px(img, 9, 7, cha[6])
    px(img, 10, 7, cha[3])

    px(img, 8, 8, cha[3])
    px(img, 9, 8, cha[2])
    px(img, 10, 8, cha[4])

    px(img, 8, 9, cha[2])
    px(img, 9, 9, cha[3])
    px(img, 10, 9, cha[2])

    hline(img, 8, 10, 10, cha[1])

    # Short spiral leather-wrapped handle shaft (x=1..7, y=5..10)
    hline(img, 2, 7, 5, cha[0])
    hline(img, 2, 7, 10, cha[0])
    vline(img, 1, 6, 9, cha[0])

    # Top lit plane of wrapped grip (y=6)
    row_g6 = [cha[4], cha[6], cha[3], cha[6], cha[3], cha[5]]
    # Mid-upper front of spiral wraps (y=7)
    row_g7 = [cha[3], cha[5], cha[5], cha[2], cha[5], cha[2]]
    # Mid-lower front of spiral wraps (y=8)
    row_g8 = [cha[2], cha[2], cha[4], cha[4], cha[2], cha[4]]
    # Shaded underside front of grip cylinder (y=9)
    row_g9 = [cha[1], cha[3], cha[1], cha[3], cha[1], cha[2]]

    for idx, x in enumerate(range(2, 8)):
        px(img, x, 6, row_g6[idx])
        px(img, x, 7, row_g7[idx])
        px(img, x, 8, row_g8[idx])
        px(img, x, 9, row_g9[idx])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    opaque_pixels = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(
                    f"{sprite_id}: non-binary alpha {a} at ({x}, {y})"
                )
            if a == 255:
                opaque_pixels += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: RGB ({r}, {g}, {b}) at ({x}, {y}) not in locked palette"
                    )
    if opaque_pixels == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-camp-pack-blanket-mattress", (32, 32), draw_mattress()),
        ("fa-camp-potato-roaster", (32, 32), draw_potato_roaster()),
        ("fa-camp-birch-fan", (32, 16), draw_birch_fan()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()