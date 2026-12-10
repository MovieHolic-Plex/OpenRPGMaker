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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) + (255,) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {hex_to_rgb(c) for cols in PALETTE_HEX.values() for c in cols}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, color)


def rect_fill(img, x1, y1, x2, y2, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{sprite_id}: invalid mode/size {img.mode} {img.size}")
    for y in range(32):
        for x in range(32):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: illegal RGB {(r, g, b)} at ({x}, {y})")


def draw_turban_stand():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    navy = PAL["navy"]
    cedar = PAL["cedar"]
    ink = PAL["ink"]
    soil = PAL["soil"]

    # 1. Soft opaque contact shadow beneath stand foot and pooled cloth tail
    hline(img, 8, 20, 29, soil[0])
    hline(img, 10, 18, 29, ink[0])
    put(img, 7, 28, soil[0])
    put(img, 21, 28, soil[0])
    hline(img, 19, 27, 29, soil[0])
    hline(img, 20, 26, 30, soil[0])
    hline(img, 21, 25, 30, ink[0])

    # 2. Short turned cedar stand (round 3/4 foot + lathe-turned baluster post)
    # Round foot top plane & front rim (cx = 14)
    hline(img, 10, 18, 23, cedar[0])
    hline(img, 8, 20, 24, cedar[0])
    hline(img, 10, 14, 24, cedar[5])
    hline(img, 15, 18, 24, cedar[3])

    hline(img, 7, 21, 25, cedar[0])
    hline(img, 8, 11, 25, cedar[5])
    hline(img, 12, 16, 25, cedar[4])
    hline(img, 17, 20, 25, cedar[2])

    hline(img, 7, 21, 26, cedar[0])
    put(img, 8, 26, cedar[4])
    hline(img, 9, 13, 26, cedar[5])
    put(img, 10, 26, cedar[6])
    hline(img, 14, 17, 26, cedar[4])
    hline(img, 18, 19, 26, cedar[2])
    put(img, 20, 26, cedar[1])

    # Front thickness of turned wooden foot
    hline(img, 7, 21, 27, cedar[0])
    put(img, 8, 27, cedar[2])
    hline(img, 9, 12, 27, cedar[4])
    hline(img, 13, 16, 27, cedar[3])
    hline(img, 17, 19, 27, cedar[1])

    hline(img, 8, 20, 28, cedar[0])
    hline(img, 10, 13, 28, cedar[2])
    hline(img, 14, 18, 28, cedar[1])
    hline(img, 10, 18, 28, cedar[0])

    # Turned baluster shaft sitting on the foot
    # Base molding ring on foot top
    put(img, 11, 25, cedar[2])
    hline(img, 12, 13, 25, cedar[4])
    hline(img, 14, 15, 25, cedar[3])
    put(img, 16, 25, cedar[2])
    put(img, 17, 25, cedar[1])

    put(img, 11, 24, cedar[0])
    hline(img, 12, 13, 24, cedar[5])
    hline(img, 14, 15, 24, cedar[3])
    put(img, 16, 24, cedar[1])
    put(img, 17, 24, cedar[0])

    # Pinched lathe cove / waist
    put(img, 12, 23, cedar[0])
    put(img, 13, 23, cedar[4])
    put(img, 14, 23, cedar[2])
    put(img, 15, 23, cedar[1])
    put(img, 16, 23, cedar[0])

    # Wide turned torus collar (y = 20..22)
    hline(img, 11, 17, 22, cedar[0])
    hline(img, 12, 13, 22, cedar[4])
    hline(img, 14, 15, 22, cedar[2])
    put(img, 16, 22, cedar[1])

    hline(img, 10, 18, 21, cedar[0])
    put(img, 11, 21, cedar[4])
    hline(img, 12, 13, 21, cedar[5])
    hline(img, 14, 15, 21, cedar[3])
    hline(img, 16, 17, 21, cedar[1])

    hline(img, 10, 18, 20, cedar[0])
    put(img, 11, 20, cedar[4])
    put(img, 12, 20, cedar[6])
    put(img, 13, 20, cedar[5])
    hline(img, 14, 15, 20, cedar[4])
    hline(img, 16, 17, 20, cedar[2])

    # Shadowed upper neck under turban overhang
    for y in (18, 19):
        put(img, 11, y, cedar[0])
        hline(img, 12, 13, y, cedar[2])
        hline(img, 14, 16, y, cedar[1])
        put(img, 17, y, cedar[0])

    # 3. Large indigo turban with 3/4 top crown and thick crossed folds
    turban_spans = {
        2: (10, 19),
        3: (8, 21),
        4: (6, 23),
        5: (5, 24),
        6: (4, 25),
        7: (4, 25),
        8: (4, 25),
        9: (5, 24),
        10: (4, 25),
        11: (4, 25),
        12: (4, 25),
        13: (4, 25),
        14: (5, 24),
        15: (6, 23),
        16: (7, 22),
        17: (9, 20),
        18: (11, 18),
    }
    turban_mask = set()
    for y, (x1, x2) in turban_spans.items():
        for x in range(x1, x2 + 1):
            turban_mask.add((x, y))

    for (x, y) in turban_mask:
        is_edge = any(
            (x + dx, y + dy) not in turban_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(img, x, y, navy[0])
            continue

        # Base cloth fill: 3/4 top crown and outer back wrap
        dx_c = (x - 14.5) / 5.6
        dy_c = (y - 7.3) / 2.5
        d_crown = math.sqrt(dx_c * dx_c + dy_c * dy_c)

        if y <= 10:
            if d_crown > 1.04:
                # Plump wrapped outer back band
                if x <= 14 and y <= 5:
                    col = navy[5] if (y <= 4 and x >= 8) else navy[4]
                elif x <= 18:
                    col = navy[4]
                elif x <= 21:
                    col = navy[3]
                else:
                    col = navy[2]
            elif d_crown >= 0.84:
                # Recessed crown tuck crease
                col = navy[1]
            else:
                # Central visible 3/4 crown dome with diagonal cloth twist
                twist = (y - 6.0) - 0.35 * (x - 11.0)
                if -0.45 <= twist <= 0.35:
                    col = navy[2] if x <= 14 else navy[1]
                elif x <= 13 and y <= 7:
                    col = navy[5]
                elif x <= 16 and y <= 8:
                    col = navy[4]
                else:
                    col = navy[3]
        else:
            col = navy[3] if x <= 16 else navy[2]

        # Thick Fold 1: Upper-Left wrap sweeping diagonally down-right
        if x <= 17:
            yc_ul = 7.2 + 0.42 * (x - 5)
            t = y - yc_ul
            if -2.0 <= t <= 2.0:
                if t < -1.35:
                    col = navy[1]
                elif t < -0.15:
                    col = navy[5] if x <= 10 else navy[4]
                elif t < 1.1:
                    col = navy[4] if x <= 8 else navy[3]
                else:
                    col = navy[2]

        # Thick Fold 2: Upper-Right wrap crossing OVER Upper-Left down-left
        if x >= 11:
            yc_ur = 7.9 + 0.44 * (24 - x)
            t = y - yc_ur
            if 2.05 < t <= 2.85 and x <= 18:
                col = navy[0] if x >= 13 else navy[1]
            elif -2.0 <= t <= 2.05:
                if t < -1.35:
                    col = navy[1]
                elif t < -0.15:
                    col = navy[4] if x <= 19 else navy[3]
                elif t < 1.1:
                    col = navy[3] if x <= 21 else navy[2]
                else:
                    col = navy[1] if x >= 16 else navy[2]

        # Thick Fold 3: Lower-Right cheek tuck hugging base
        if x >= 14:
            yc_lr = 12.3 + 0.42 * (24 - x)
            t = y - yc_lr
            if -1.7 <= t <= 2.2:
                if t < -1.05:
                    col = navy[1]
                elif t < 0.25:
                    col = navy[3] if x <= 18 else navy[2]
                else:
                    col = navy[1]

        # Thick Fold 4: Hero Front-Left crossed roll sweeping over UR & LR into tail
        if x <= 21:
            yc_ll = 11.4 + 0.34 * (x - 5)
            t = y - yc_ll
            if 2.05 < t <= 2.85:
                col = navy[0]
            elif -2.05 <= t <= 2.05:
                if t < -1.4:
                    col = navy[0] if (12 <= x <= 17) else navy[1]
                elif t < -0.25:
                    if x <= 12:
                        col = navy[5]
                    elif x <= 18:
                        col = navy[4]
                    else:
                        col = navy[3]
                elif t < 1.05:
                    col = navy[4] if x <= 8 else (navy[3] if x <= 19 else navy[2])
                else:
                    col = navy[2] if x <= 13 else navy[1]

        put(img, x, y, col)

    # 4. Loose cloth tail draping from front-right fold down to the stand foot
    tail_rows = {
        15: [(19, navy[1]), (20, navy[3]), (21, navy[3]), (22, navy[2]), (23, navy[0])],
        16: [(19, navy[0]), (20, navy[1]), (21, navy[3]), (22, navy[2]), (23, navy[2]), (24, navy[0])],
        17: [(19, navy[0]), (20, navy[3]), (21, navy[4]), (22, navy[2]), (23, navy[3]), (24, navy[0])],
        18: [(19, navy[0]), (20, navy[4]), (21, navy[3]), (22, navy[1]), (23, navy[3]), (24, navy[2]), (25, navy[0])],
        19: [(19, navy[0]), (20, navy[4]), (21, navy[3]), (22, navy[1]), (23, navy[3]), (24, navy[2]), (25, navy[0])],
        20: [(19, navy[0]), (20, navy[4]), (21, navy[4]), (22, navy[1]), (23, navy[3]), (24, navy[2]), (25, navy[0])],
        21: [(19, navy[0]), (20, navy[4]), (21, navy[3]), (22, navy[1]), (23, navy[3]), (24, navy[3]), (25, navy[1]), (26, navy[0])],
        22: [(19, navy[0]), (20, navy[4]), (21, navy[3]), (22, navy[2]), (23, navy[1]), (24, navy[3]), (25, navy[2]), (26, navy[0])],
        23: [(19, navy[0]), (20, navy[3]), (21, navy[4]), (22, navy[2]), (23, navy[1]), (24, navy[3]), (25, navy[2]), (26, navy[0])],
        24: [(18, navy[0]), (19, navy[4]), (20, navy[4]), (21, navy[3]), (22, navy[1]), (23, navy[3]), (24, navy[2]), (25, navy[1]), (26, navy[0])],
        25: [(18, navy[0]), (19, navy[4]), (20, navy[5]), (21, navy[3]), (22, navy[1]), (23, navy[3]), (24, navy[3]), (25, navy[2]), (26, navy[1]), (27, navy[0])],
        26: [(18, navy[0]), (19, navy[3]), (20, navy[4]), (21, navy[4]), (22, navy[2]), (23, navy[1]), (24, navy[3]), (25, navy[2]), (26, navy[1]), (27, navy[0])],
        27: [(19, navy[0]), (20, navy[3]), (21, navy[4]), (22, navy[3]), (23, navy[1]), (24, navy[3]), (25, navy[2]), (26, navy[1]), (27, navy[0])],
        28: [(19, navy[0]), (20, navy[2]), (21, navy[3]), (22, navy[1]), (23, navy[2]), (24, navy[3]), (25, navy[1]), (26, navy[0]), (27, navy[0])],
        29: [(20, navy[0]), (21, navy[0]), (22, navy[0]), (23, navy[0]), (24, navy[0]), (25, navy[0])],
    }
    for y, cols in tail_rows.items():
        for x, c in cols:
            put(img, x, y, c)

    return img


def draw_backgammon_case():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    dw = PAL["darkwood"]
    cream = PAL["cream"]
    orange = PAL["orange"]
    brick = PAL["brick"]
    yellow = PAL["yellow"]
    maple = PAL["maple"]
    ink = PAL["ink"]
    soil = PAL["soil"]

    # 1. Contact shadow beneath open case lying flat
    hline(img, 2, 29, 28, ink[0])
    put(img, 2, 28, soil[0])
    put(img, 29, 28, soil[0])
    hline(img, 15, 16, 28, soil[0])

    # 2. Outer ebony case body (x=1..30, y=6..27) with center hinge fold notch
    rect_fill(img, 1, 6, 30, 27, dw[0])
    # Chamfer outer 4 corners & top center hinge V-notch for unmistakable open-case silhouette
    for cx, cy in ((1, 6), (30, 6), (1, 27), (30, 27), (15, 6), (16, 6)):
        img.putpixel((cx, cy), (0, 0, 0, 0))

    # Top plane ebony frame rims (y=7..20)
    hline(img, 2, 14, 7, dw[4])
    hline(img, 2, 6, 7, dw[5])
    hline(img, 17, 29, 7, dw[4])
    hline(img, 24, 29, 7, dw[3])

    # Left & right outer frame walls on top plane
    vline(img, 2, 7, 13, dw[5])
    vline(img, 2, 14, 20, dw[4])
    vline(img, 29, 7, 14, dw[3])
    vline(img, 29, 15, 20, dw[2])

    # Center hinge bar dividing left and right trays (x=15..16, y=7..20)
    vline(img, 15, 7, 20, dw[4])
    vline(img, 16, 7, 20, dw[2])
    put(img, 15, 7, dw[0])
    put(img, 16, 7, dw[0])
    put(img, 15, 13, dw[3])
    put(img, 16, 13, dw[1])
    put(img, 15, 14, dw[3])
    put(img, 16, 14, dw[1])

    # Brass hinges bridging the center spine
    for hy in (9, 17):
        put(img, 15, hy, yellow[4])
        put(img, 16, hy, yellow[3])
        put(img, 15, hy + 1, yellow[3])
        put(img, 16, hy + 1, yellow[1])

    # Front rim top surface of open ebony frame (y=20) & front edge highlight (y=21)
    hline(img, 2, 14, 20, dw[4])
    hline(img, 3, 7, 20, dw[5])
    put(img, 15, 20, dw[2])
    put(img, 16, 20, dw[1])
    hline(img, 17, 29, 20, dw[3])
    hline(img, 17, 22, 20, dw[4])

    # 3. Front face of ebony case showing depth, split seam, wood panels & brass latches (y=21..26)
    # Left front leaf (x=2..14)
    hline(img, 2, 9, 21, dw[4])
    hline(img, 10, 14, 21, dw[3])
    rect_fill(img, 2, 22, 14, 25, dw[2])
    hline(img, 2, 14, 26, dw[1])
    # Recessed decorative panel on left front face
    hline(img, 6, 13, 23, dw[1])
    hline(img, 6, 13, 24, dw[3])
    # Brass latch half on left front corner
    put(img, 3, 22, yellow[4])
    put(img, 4, 22, yellow[3])
    put(img, 3, 23, yellow[3])
    put(img, 4, 23, yellow[2])
    put(img, 3, 24, yellow[1])
    put(img, 4, 24, yellow[0])

    # Center split seam on front face (x=15..16)
    vline(img, 15, 21, 26, dw[1])
    vline(img, 16, 21, 26, dw[0])
    put(img, 15, 27, soil[0])
    put(img, 16, 27, soil[0])

    # Right front leaf (x=17..29, shaded slightly darker from top-left light)
    hline(img, 17, 23, 21, dw[3])
    hline(img, 24, 29, 21, dw[2])
    rect_fill(img, 17, 22, 29, 25, dw[1])
    hline(img, 17, 29, 22, dw[2])
    # Recessed decorative panel on right front face
    hline(img, 18, 25, 23, dw[0])
    hline(img, 18, 25, 24, dw[2])
    # Matching brass latch half on right front corner
    put(img, 27, 22, yellow[3])
    put(img, 28, 22, yellow[2])
    put(img, 27, 23, yellow[2])
    put(img, 28, 23, yellow[1])
    put(img, 27, 24, yellow[1])
    put(img, 28, 24, yellow[0])

    # 4. Recessed playing beds & opposing rows of long ivory and rust triangles
    rect_fill(img, 3, 8, 14, 19, dw[1])
    rect_fill(img, 17, 8, 28, 19, dw[1])
    # Inner recess overhang cast shadow from back & left tray walls
    hline(img, 3, 14, 8, dw[0])
    hline(img, 17, 28, 8, dw[0])

    def draw_point(x0, down, is_ivory):
        if is_ivory:
            c_hi, c_main, c_mid, c_sh = cream[6], cream[5], cream[4], cream[2]
        else:
            c_hi, c_main, c_mid, c_sh = brick[5], orange[3], orange[2], orange[1]

        if down:
            # 5px long symmetric triangle pointing down (y=9..13)
            put(img, x0, 9, c_main)
            put(img, x0 + 1, 9, c_hi)
            put(img, x0 + 2, 9, c_mid)

            put(img, x0, 10, c_sh)
            put(img, x0 + 1, 10, c_main)
            put(img, x0 + 2, 10, c_sh)

            put(img, x0 + 1, 11, c_main)
            put(img, x0 + 1, 12, c_mid)
            put(img, x0 + 1, 13, c_sh)
        else:
            # 5px long symmetric triangle pointing up (y=15..19)
            put(img, x0 + 1, 15, c_sh)
            put(img, x0 + 1, 16, c_mid)
            put(img, x0 + 1, 17, c_main)

            put(img, x0, 18, c_sh)
            put(img, x0 + 1, 18, c_main)
            put(img, x0 + 2, 18, c_sh)

            put(img, x0, 19, c_main)
            put(img, x0 + 1, 19, c_hi)
            put(img, x0 + 2, 19, c_mid)

    # Left tray points (4 top, 4 opposing bottom)
    for idx, x0 in enumerate((3, 6, 9, 12)):
        draw_point(x0, down=True, is_ivory=(idx % 2 == 0))
        draw_point(x0, down=False, is_ivory=(idx % 2 == 1))

    # Right tray points (4 top, 4 opposing bottom)
    for idx, x0 in enumerate((17, 20, 23, 26)):
        draw_point(x0, down=True, is_ivory=(idx % 2 == 0))
        draw_point(x0, down=False, is_ivory=(idx % 2 == 1))

    # 5. Two 3D cylindrical stacks of round counters
    def draw_counter_stack(sx, sy, ramp):
        # Cast shadow on board to bottom-right of stack
        vline(img, sx + 5, sy + 2, sy + 7, dw[0])
        # Rounded top & bottom outlines (5px wide cylinder)
        hline(img, sx + 1, sx + 3, sy, ramp[0])
        hline(img, sx + 1, sx + 3, sy + 8, ramp[0])
        vline(img, sx, sy + 1, sy + 7, ramp[0])
        vline(img, sx + 4, sy + 1, sy + 7, ramp[0])

        # Top round counter face (2px tall elliptical top disc)
        put(img, sx + 1, sy + 1, ramp[-1])
        put(img, sx + 2, sy + 1, ramp[-1])
        put(img, sx + 3, sy + 1, ramp[-2])

        put(img, sx + 1, sy + 2, ramp[-2])
        put(img, sx + 2, sy + 2, ramp[-3])
        put(img, sx + 3, sy + 2, ramp[-4])

        # Layered stacked discs & divider grooves below top disc
        # Groove 1
        put(img, sx + 1, sy + 3, ramp[2])
        put(img, sx + 2, sy + 3, ramp[3])
        put(img, sx + 3, sy + 3, ramp[1])
        # Disc 2 rim
        put(img, sx + 1, sy + 4, ramp[-2])
        put(img, sx + 2, sy + 4, ramp[-3])
        put(img, sx + 3, sy + 4, ramp[2])
        # Groove 2
        put(img, sx + 1, sy + 5, ramp[1])
        put(img, sx + 2, sy + 5, ramp[2])
        put(img, sx + 3, sy + 5, ramp[1])
        # Disc 3 rim
        put(img, sx + 1, sy + 6, ramp[-2])
        put(img, sx + 2, sy + 6, ramp[-3])
        put(img, sx + 3, sy + 6, ramp[2])
        # Disc 4 base rim
        put(img, sx + 1, sy + 7, ramp[2])
        put(img, sx + 2, sy + 7, ramp[3])
        put(img, sx + 3, sy + 7, ramp[1])

    # Stack 1: Ivory counters on left half
    draw_counter_stack(4, 11, cream)
    # Stack 2: Deep carnelian/crimson counters on right half
    draw_counter_stack(23, 10, maple)

    return img


def draw_sandstone_fin():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    orange = PAL["orange"]
    fw = PAL["floorwood"]
    wood = PAL["wood"]
    cream = PAL["cream"]
    soil = PAL["soil"]
    ink = PAL["ink"]

    # 1. Contact shadow beneath broad buried foot
    hline(img, 4, 27, 28, soil[0])
    hline(img, 7, 24, 28, ink[0])
    hline(img, 9, 21, 29, soil[0])
    hline(img, 11, 19, 29, ink[0])

    # 2. Broad buried foot: wide sandstone pedestal shelves + banked desert sand apron
    foot_spans = {
        18: (4, 7),
        19: (3, 27),
        20: (3, 28),
        21: (2, 29),
        22: (2, 29),
        23: (2, 29),
        24: (2, 29),
        25: (3, 28),
        26: (4, 27),
        27: (6, 25),
        28: (10, 21),
    }
    foot_mask = set()
    for y, (x1, x2) in foot_spans.items():
        for x in range(x1, x2 + 1):
            if y == 19 and 8 <= x <= 23:
                continue
            foot_mask.add((x, y))

    def is_sand_apron(x, y):
        # Wind-drifted sand banks burying the outer & lower edges of the broad rock foot
        if x <= 8 and y >= 22 + (x - 2) // 3:
            return True
        if x >= 22 and y >= 21 + (29 - x) // 3:
            return True
        if 11 <= x <= 19 and y >= 25 + (1 if x in (13, 17) else 0):
            return True
        if y >= 27:
            return True
        return False

    for (x, y) in foot_mask:
        sand = is_sand_apron(x, y)
        is_edge = any(
            (x + dx, y + dy) not in foot_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        # Keep top inner boundary open where the fin rises out of the foot
        if is_edge and not (5 <= x <= 26 and y <= 22):
            put(img, x, y, soil[0] if sand else fw[0])
            continue

        if sand:
            if x <= 10:
                col = cream[5] if y <= 23 else (cream[4] if y <= 25 else cream[3])
            elif x <= 20:
                col = cream[4] if y <= 26 else cream[3]
            else:
                col = cream[4] if (y <= 22 and x <= 25) else (cream[3] if y <= 24 else cream[2])
        else:
            # Exposed broad ochre sandstone pedestal shelf & stepped front ledge
            if y <= 22:
                # 3/4 top shelf of broad sandstone foot
                if x <= 11:
                    col = orange[5] if y == 22 and x >= 8 else orange[4]
                elif x <= 21:
                    col = orange[3]
                else:
                    col = orange[2]
            elif y == 23:
                # Front rim edge of broad rock shelf
                col = orange[4] if x <= 14 else (orange[3] if x <= 21 else orange[2])
            else:
                # Short weathered rock step plunging under the burying sand
                if x in (10, 19):
                    col = fw[1]
                elif x <= 13:
                    col = orange[2]
                else:
                    col = orange[1]
        put(img, x, y, col)

    # Outline top-left and top-right exposed shoulders of the broad foot
    for (x, y) in foot_mask:
        if (x, y - 1) not in foot_mask and not (5 <= x <= 26 and y >= 18):
            put(img, x, y, soil[0] if is_sand_apron(x, y) else fw[0])

    # 3. Thin ochre sandstone fin rising from the middle of the broad foot
    # Steep leading edge on left (x=5..9), peak at x=9..10, long sloping back on right (x=10..26)
    y_back = {
        5: 16, 6: 11, 7: 7, 8: 4,
        9: 3, 10: 3,
        11: 4, 12: 5, 13: 5, 14: 6, 15: 7, 16: 8, 17: 9, 18: 10,
        19: 10, 20: 11, 21: 12, 22: 13, 23: 14, 24: 15, 25: 16, 26: 17,
    }
    y_rim = {
        5: 19, 6: 15, 7: 11, 8: 8,
        9: 7, 10: 8,
        11: 8, 12: 9, 13: 10, 14: 11, 15: 12, 16: 13, 17: 13, 18: 14,
        19: 15, 20: 16, 21: 16, 22: 17, 23: 18, 24: 19, 25: 19, 26: 20,
    }
    y_base = {
        5: 20, 6: 21, 7: 21, 8: 22,
        9: 22, 10: 22,
        11: 23, 12: 23, 13: 23, 14: 23, 15: 23, 16: 22, 17: 22, 18: 22,
        19: 22, 20: 22, 21: 21, 22: 21, 23: 21, 24: 21, 25: 20, 26: 20,
    }

    fin_mask = set()
    for x in range(5, 27):
        for y in range(y_back[x], y_base[x] + 1):
            fin_mask.add((x, y))

    all_solid = foot_mask | fin_mask

    def stratum_value(x, y):
        # Continuous 3D coordinate across 3/4 top plane (y <= y_rim) and front cliff face (y > y_rim)
        w = y_rim[x] - y_back[x]
        if y <= y_rim[x]:
            d = y - y_back[x]
            z = 22.0 - y_back[x]
        else:
            d = float(w)
            z = 22.0 + w - y
        return z + 0.12 * (x - 9.0) - 0.35 * d

    def is_dark_band(x, y):
        s = stratum_value(x, y)
        return (12.6 <= s <= 14.55) or (7.6 <= s <= 9.55)

    for x in range(5, 27):
        for y in range(y_back[x], y_base[x] + 1):
            band = is_dark_band(x, y)

            # Check if pixel lies on exterior silhouette touching transparent canvas
            ext_edge = any(
                (x + dx, y + dy) not in all_solid
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if ext_edge or y == y_back[x]:
                # Outline each material with the darkest shade of its own ramp
                # Check interior neighbor so band outlines match band interior cleanly
                inner_band = band or (y + 1 <= y_base[x] and is_dark_band(x, y + 1))
                put(img, x, y, wood[0] if inner_band else fw[0])
                continue

            # Basal wind-eroded undercut crevice where vertical fin meets broad foot shelf
            if y == y_base[x]:
                if x <= 8:
                    col = wood[1] if band else orange[2]
                elif x <= 17:
                    col = wood[0] if band else fw[1]
                else:
                    col = wood[0] if band else fw[0]
                put(img, x, y, col)
                continue

            # 3/4 Top Plane of fin (steep leading edge nose bevel + long sloping dorsal back)
            if y <= y_rim[x]:
                on_rim = (y == y_rim[x])
                if x <= 8:
                    # Sunlit steep windward leading edge bevel
                    if band:
                        col = wood[4] if on_rim else wood[3]
                    else:
                        col = orange[5] if (on_rim or x <= 7) else orange[4]
                else:
                    # Sunlit long sloping back
                    if band:
                        if on_rim:
                            col = wood[3]
                        elif y == y_back[x] + 1 and x >= 18:
                            col = wood[1]
                        else:
                            col = wood[2]
                    else:
                        if on_rim:
                            col = orange[5] if x <= 18 else orange[4]
                        elif (y - y_back[x] == 2) and (11 <= x <= 21) and (x % 2 == 0):
                            # Subtle wind-scoured longitudinal flute along sloping back
                            col = orange[3]
                        else:
                            col = orange[4] if x <= 22 else orange[3]
            else:
                # Shaded vertical front cliff face of fin
                if band:
                    s = stratum_value(x, y)
                    upper_seam = (14.1 <= s <= 14.55) or (9.1 <= s <= 9.55)
                    if upper_seam and x >= 11:
                        col = wood[0]
                    elif x <= 11:
                        col = wood[2]
                    elif x <= 20:
                        col = wood[1]
                    else:
                        col = wood[0]
                else:
                    if (x == 10 and 13 <= y <= 15) or (x == 14 and 15 <= y <= 17):
                        # Wind-fluted vertical erosion groove
                        col = fw[1]
                    elif x <= 11 and y <= y_rim[x] + 5:
                        col = orange[3]
                    elif x >= 19 or y >= y_base[x] - 1:
                        col = orange[1]
                    else:
                        col = orange[2]

            put(img, x, y, col)

    # Subtle cast shadow from fin onto right half of broad sandstone foot shelf
    for x in range(13, 25):
        sy = y_base[x] + 1
        if sy <= 23 and not is_sand_apron(x, sy):
            put(img, x, sy, orange[1] if x >= 18 else orange[2])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-desert-turban-stand": draw_turban_stand(),
        "fa-caravan-backgammon-case": draw_backgammon_case(),
        "fa-wind-cut-sandstone-fin": draw_sandstone_fin(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()