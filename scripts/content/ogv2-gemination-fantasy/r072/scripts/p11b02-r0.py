import os
import sys
from PIL import Image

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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img, x, y, color):
    w, h = img.size
    if not (0 <= x < w and 0 <= y < h):
        raise ValueError(f"Coordinate ({x}, {y}) out of bounds for {w}x{h}")
    img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def verify_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"Pixel {idx} has non-binary alpha {a}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(f"Pixel {idx} RGB {(r, g, b)} is outside locked palette")


def draw_stuffed_pepper_pan():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    K = PAL["kuro"]
    INK = PAL["ink"]
    Y = PAL["yellow"]
    O = PAL["orange"]
    R = PAL["red"]
    C = PAL["cream"]
    F = PAL["foliage"]

    # 1. Soft opaque contact shadow under the pan
    hline(img, 8, 23, 15, INK[0])
    hline(img, 5, 7, 14, INK[0])
    hline(img, 24, 26, 14, INK[0])

    # 2. Cast-iron oval pan geometry (back rim + interior floor)
    def pan_bounds(x):
        if x in (2, 29):
            return 6, 9, 11
        if x in (3, 28):
            return 5, 10, 12
        if x in (4, 27):
            return 4, 10, 12
        if x in (5, 6, 25, 26):
            return 4, 11, 13
        if x in (7, 24):
            return 3, 11, 13
        return 3, 11, 14

    for x in range(2, 30):
        yb, yfr, ybot = pan_bounds(x)
        px(img, x, yb, K[0])
        if yb + 1 < yfr:
            px(img, x, yb + 1, K[3] if x <= 15 else K[2])
        for y in range(yb + 2, yfr):
            px(img, x, y, K[0])

    # Subtle oiled pan bottom sheen in gaps between peppers
    for y in (5, 6, 7, 8):
        px(img, 11, y, K[1])
        px(img, 20, y, K[1])

    # Side loop handles
    # Left handle (x=0..2, y=6..9)
    px(img, 0, 7, K[0])
    px(img, 0, 8, K[0])
    px(img, 1, 6, K[0])
    px(img, 2, 6, K[3])
    px(img, 1, 7, K[4])
    px(img, 2, 7, K[0])
    px(img, 1, 8, K[1])
    px(img, 2, 8, K[2])
    px(img, 1, 9, K[0])
    px(img, 2, 9, K[0])

    # Right handle (x=29..31, y=6..9)
    px(img, 31, 7, K[0])
    px(img, 31, 8, K[0])
    px(img, 30, 6, K[0])
    px(img, 29, 6, K[2])
    px(img, 30, 7, K[3])
    px(img, 29, 7, K[0])
    px(img, 30, 8, K[1])
    px(img, 29, 8, K[1])
    px(img, 30, 9, K[0])
    px(img, 29, 9, K[0])

    # 3. Three large yellow bell-pepper halves cut-side up with orange rice/herb filling

    # --- Left Pepper (x=1..10, y=1..10), stem pointing outward top-left ---
    left_pixels = {
        # Thick green stem + calyx pointing top-left
        (1, 1): F[0], (2, 1): F[4], (3, 1): F[0],
        (1, 2): F[0], (2, 2): F[5], (3, 2): F[4], (4, 2): F[0],
        (2, 3): F[0], (3, 3): F[4], (4, 3): F[3],
        (2, 4): F[0], (3, 4): F[2], (4, 4): F[3],
        # Top shoulder outline & lit yellow cut rim
        (5, 2): Y[0], (6, 2): Y[0], (7, 2): Y[0],
        (5, 3): Y[5], (6, 3): Y[5], (7, 3): Y[4], (8, 3): Y[0],
        # Row 4: filling + upper-right lobe wall
        (5, 4): O[3], (6, 4): O[4], (7, 4): C[5], (8, 4): Y[4], (9, 4): Y[3], (10, 4): Y[1],
        # Row 5: left shoulder rim + filling + herb + upper-right lobe
        (2, 5): Y[0], (3, 5): Y[5], (4, 5): O[3], (5, 5): R[3], (6, 5): F[4], (7, 5): O[4],
        (8, 5): O[3], (9, 5): Y[4], (10, 5): Y[2],
        # Row 6: rice + spiced orange mound + right lobe
        (3, 6): Y[5], (4, 6): O[4], (5, 6): C[5], (6, 6): O[5], (7, 6): R[3], (8, 6): O[2],
        (9, 6): Y[3], (10, 6): Y[1],
        # Row 7: lower filling + twin-lobe notch septum at (8,7)-(9,7)
        (3, 7): Y[4], (4, 7): Y[5], (5, 7): O[3], (6, 7): F[3], (7, 7): O[3], (8, 7): Y[4], (9, 7): Y[2],
        # Row 8: lower lobe bright cut rim + 3D side curve
        (4, 8): Y[2], (5, 8): Y[4], (6, 8): Y[4], (7, 8): Y[4], (8, 8): Y[3], (9, 8): Y[2],
        # Row 9-10: 3D rounded yellow pepper outer belly sitting in pan
        (5, 9): Y[2], (6, 9): Y[2], (7, 9): Y[1], (8, 9): Y[1],
        (6, 10): Y[1], (7, 10): Y[1],
    }
    for (x, y), col in left_pixels.items():
        px(img, x, y, col)

    # --- Middle Pepper (x=12..19, y=0..10), stem pointing straight up/outward ---
    mid_pixels = {
        # Thick green stem + calyx pointing up
        (15, 0): F[0], (16, 0): F[4], (17, 0): F[0],
        (14, 1): F[0], (15, 1): F[5], (16, 1): F[3], (17, 1): F[0],
        (13, 2): Y[0], (14, 2): F[1], (15, 2): F[4], (16, 2): F[3], (17, 2): F[1], (18, 2): Y[0],
        # Indented top bell shoulders flanking calyx
        (12, 3): Y[0], (13, 3): Y[5], (14, 3): Y[5], (15, 3): F[3], (16, 3): F[2],
        (17, 3): Y[4], (18, 3): Y[3], (19, 3): Y[0],
        # Row 4: yellow cut rim + spiced orange rice filling + rice highlight
        (12, 4): Y[5], (13, 4): O[3], (14, 4): O[4], (15, 4): R[3], (16, 4): C[5],
        (17, 4): O[3], (18, 4): Y[4], (19, 4): Y[1],
        # Row 5: herb fleck + bright orange filling mound
        (12, 5): Y[5], (13, 5): R[3], (14, 5): F[4], (15, 5): O[5], (16, 5): O[4],
        (17, 5): O[2], (18, 5): Y[4], (19, 5): Y[2],
        # Row 6: rice grain + herb fleck + tomato-orange filling
        (12, 6): Y[5], (13, 6): O[3], (14, 6): C[5], (15, 6): O[4], (16, 6): F[3],
        (17, 6): R[3], (18, 6): Y[3], (19, 6): Y[1],
        # Row 7: twin-lobed bottom cavity divided by central yellow septum peak at (15,7)
        (12, 7): Y[4], (13, 7): O[2], (14, 7): O[3], (15, 7): Y[4], (16, 7): O[3],
        (17, 7): O[2], (18, 7): Y[3], (19, 7): Y[1],
        # Row 8: twin-lobed bottom cut rim
        (12, 8): Y[2], (13, 8): Y[4], (14, 8): Y[4], (15, 8): Y[3], (16, 8): Y[4],
        (17, 8): Y[3], (18, 8): Y[3], (19, 8): Y[1],
        # Row 9-10: 3D twin-lobed front yellow pepper skin
        (13, 9): Y[2], (14, 9): Y[2], (15, 9): Y[1], (16, 9): Y[2], (17, 9): Y[1], (18, 9): Y[1],
        (13, 10): Y[1], (14, 10): Y[1], (15, 10): K[0], (16, 10): Y[1], (17, 10): Y[1],
    }
    for (x, y), col in mid_pixels.items():
        px(img, x, y, col)

    # --- Right Pepper (x=21..30, y=1..10), stem pointing outward top-right ---
    right_pixels = {
        # Thick green stem + calyx pointing top-right
        (28, 1): F[0], (29, 1): F[4], (30, 1): F[0],
        (24, 2): Y[0], (25, 2): Y[0], (26, 2): Y[0], (27, 2): F[0], (28, 2): F[5], (29, 2): F[3], (30, 2): F[0],
        (23, 3): Y[0], (24, 3): Y[5], (25, 3): Y[5], (26, 3): Y[4], (27, 3): F[4], (28, 3): F[3], (29, 3): F[0],
        # Row 4: upper-left lobe rim + filling + calyx
        (21, 4): Y[2], (22, 4): Y[5], (23, 4): Y[5], (24, 4): O[4], (25, 4): R[3],
        (26, 4): O[3], (27, 4): F[3], (28, 4): F[1], (29, 4): Y[0],
        # Row 5: rice + mound + herb + right shoulder rim
        (21, 5): Y[5], (22, 5): O[3], (23, 5): C[5], (24, 5): O[5], (25, 5): F[4],
        (26, 5): O[3], (27, 5): O[2], (28, 5): Y[3], (29, 5): Y[0],
        # Row 6: filling + rice + right wall
        (21, 6): Y[4], (22, 6): O[3], (23, 6): R[3], (24, 6): O[4], (25, 6): C[5],
        (26, 6): O[3], (27, 6): Y[3], (28, 6): Y[2],
        # Row 7: twin-lobe notch at (22,7)-(23,7) + herb + lower cavity
        (22, 7): Y[3], (23, 7): Y[4], (24, 7): F[3], (25, 7): O[3], (26, 7): R[3],
        (27, 7): Y[3], (28, 7): Y[1],
        # Row 8: lower lobe cut rim
        (22, 8): Y[2], (23, 8): Y[4], (24, 8): Y[4], (25, 8): Y[3], (26, 8): Y[3], (27, 8): Y[1],
        # Row 9-10: 3D rounded yellow belly
        (23, 9): Y[2], (24, 9): Y[2], (25, 9): Y[1], (26, 9): Y[1],
        (24, 10): Y[1], (25, 10): Y[1],
    }
    for (x, y), col in right_pixels.items():
        px(img, x, y, col)

    # 4. Pan front rim highlight & 3/4 exterior front wall (overlaps bottom of cavity)
    for x in range(2, 30):
        _, yfr, ybot = pan_bounds(x)
        # Metallic front rim lip
        if 8 <= x <= 14:
            rim_col = K[5]
        elif 4 <= x <= 20:
            rim_col = K[4]
        elif x <= 26:
            rim_col = K[3]
        else:
            rim_col = K[2]
        if x in (2, 29):
            rim_col = K[0]
        px(img, x, yfr, rim_col)

        # Front vertical wall with top-left light shading
        for y in range(yfr + 1, ybot):
            if x in (2, 29):
                wcol = K[0]
            elif x <= 13:
                wcol = K[3] if y == yfr + 1 else K[2]
            elif x <= 20:
                wcol = K[2] if y == yfr + 1 else K[1]
            else:
                wcol = K[1]
            px(img, x, y, wcol)

        # Bottom cast-iron outline
        px(img, x, ybot, K[0])

    return img


def draw_bamboo_shoot_cradle():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    DW = PAL["darkwood"]
    ST = PAL["straw"]
    CH = PAL["cha"]
    CR = PAL["cream"]
    RD = PAL["red"]
    FO = PAL["foliage"]
    MO = PAL["moss"]

    # 1. Ground contact shadow under the flat-bottomed straw cradle tray
    hline(img, 4, 22, 15, DW[0])

    # 2. Concave shaded interior of the straw cradle tray (visible under the tapering shoot)
    for x in range(11, 23):
        for y in range(7, 11):
            px(img, x, y, ST[1] if y <= 9 else ST[2])

    # Left back fork shoulder peeking behind top-left of cradle
    px(img, 2, 6, ST[0])

    # 3. Broad conical bamboo shoot (x=2..30, y=1..10)
    #    Wide pale oval cut base on the left (x=2..7, y=1..10), tapering smoothly
    #    in a horn-cone to a sharp green shoot tip beyond the right rim (x=25..30).

    # 3a. Pale cut circular/oval base in 3/4 view (x=2..7, y=1..10)
    base_pixels = {
        (4, 1): CR[0], (5, 1): CR[0], (6, 1): CH[0],
        (3, 2): CR[0], (4, 2): CR[6], (5, 2): CR[6], (6, 2): CR[4], (7, 2): CH[2],
        (3, 3): CR[0], (4, 3): CR[6], (5, 3): CR[5], (6, 3): CR[4], (7, 3): RD[3],
        (2, 4): CR[0], (3, 4): CR[6], (4, 4): CR[5], (5, 4): CR[3], (6, 4): CR[5], (7, 4): CR[3],
        (2, 5): CR[0], (3, 5): CR[6], (4, 5): CR[4], (5, 5): CR[2], (6, 5): CR[4], (7, 5): RD[3],
        (2, 6): CR[0], (3, 6): CR[5], (4, 6): CR[3], (5, 6): CR[4], (6, 6): CR[4], (7, 6): CR[3],
        (3, 7): CR[5], (4, 7): CR[5], (5, 7): CR[3], (6, 7): CR[4], (7, 7): CH[3],
        (4, 8): CR[4], (5, 8): CR[4], (6, 8): CR[3], (7, 8): CR[2],
        (5, 9): CR[3], (6, 9): CR[2], (7, 9): CH[1],
        (5, 10): CR[1], (6, 10): CH[0], (7, 10): CH[0],
    }
    for (x, y), col in base_pixels.items():
        px(img, x, y, col)

    # 3b. Conical body base fill with smooth cylindrical lighting (x=7..24)
    def cone_span(x):
        if x <= 11:
            return 1, 10
        if x <= 14:
            return 1, 9
        if x <= 17:
            return 2, 9
        if x <= 19:
            return 2, 8
        if x <= 21:
            return 2, 7
        if x <= 23:
            return 2, 6
        return 2, 5

    for x in range(8, 25):
        yt, yb = cone_span(x)
        px(img, x, yt, CH[0])
        px(img, x, yb, CH[0])
        span = yb - yt
        for y in range(yt + 1, yb):
            rel = (y - yt) / float(span)
            if rel <= 0.28:
                col = CH[5]
            elif rel <= 0.52:
                col = CH[4]
            elif rel <= 0.76:
                col = CH[3]
            else:
                col = CH[2]
            px(img, x, y, col)

    # Basal dark husk transition ring at x=7..8
    px(img, 7, 1, CH[0])
    px(img, 8, 2, CH[4])
    px(img, 8, 9, CH[1])

    # 3c. Alternating overlapping diagonal triangular husks ('>' chevron bracts, NOT vertical bands)
    husk_details = {
        # Husk 1: broad basal bract pointing to (13, 5)
        (9, 2): CH[6], (10, 2): CH[2],
        (9, 3): CH[5], (10, 3): CH[6], (11, 3): CH[6], (12, 3): CH[2],
        (8, 4): CH[5], (11, 4): CH[5], (12, 4): CH[6], (13, 4): CH[1],
        (10, 5): CH[4], (12, 5): CH[5], (13, 5): CH[6], (14, 5): CH[1],
        (11, 6): CH[3], (12, 6): CH[4], (13, 6): CH[1],
        (10, 7): CH[3], (11, 7): CH[4], (12, 7): CH[1],
        (9, 8): CH[2], (10, 8): CH[4], (11, 8): CH[1],
        (9, 9): CH[3], (10, 9): CH[1],

        # Husk 2: alternating overlapping bract sweeping up-right to (18, 4)
        (13, 2): CH[6], (14, 2): CH[5],
        (15, 3): CH[6], (16, 3): CH[6], (17, 3): CH[6], (18, 3): CH[2],
        (15, 4): CH[5], (17, 4): CH[5], (18, 4): CH[6], (19, 4): CH[1],
        (16, 5): CH[4], (17, 5): CH[5], (18, 5): CH[1],
        (15, 6): CH[4], (16, 6): CH[4], (17, 6): CH[1],
        (14, 7): CH[3], (15, 7): CH[4], (16, 7): CH[1],
        (13, 8): CH[3], (14, 8): CH[3], (15, 8): CH[1],

        # Husk 3: upper overlapping bract pointing to (22, 4)
        (19, 3): CH[6], (20, 3): CH[6], (21, 3): CH[7], (22, 3): CH[2],
        (20, 4): CH[5], (21, 4): CH[6], (22, 4): CH[6], (23, 4): CH[1],
        (20, 5): CH[4], (21, 5): CH[4], (22, 5): CH[1],
        (19, 6): CH[3], (20, 6): CH[1],

        # Husk 4: olive-tinted inner sheath transitioning to the green shoot apex (x=23..24)
        (23, 3): MO[4], (24, 3): MO[5],
        (24, 4): MO[3],
    }
    for (x, y), col in husk_details.items():
        px(img, x, y, col)

    # 3d. Tightly rolled fresh green bamboo shoot tip projecting beyond right cradle rim (x=25..30)
    tip_pixels = {
        (25, 2): FO[0], (25, 3): MO[5], (25, 4): FO[4], (25, 5): FO[0],
        (26, 2): FO[0], (26, 3): FO[6], (26, 4): FO[4], (26, 5): FO[0],
        (27, 2): FO[0], (27, 3): FO[6], (27, 4): FO[3], (27, 5): FO[0],
        (28, 2): FO[0], (28, 3): FO[5], (28, 4): FO[0],
        (29, 2): FO[0], (29, 3): FO[4], (29, 4): FO[0],
        (30, 3): FO[0],
    }
    for (x, y), col in tip_pixels.items():
        px(img, x, y, col)

    # 4. Woven forked straw cradle tray (front fork posts, braided rim, woven front face, flat base)
    # Left front fork post (x=1..4, y=7..10) cradling the pale cut base
    left_fork = {
        (1, 7): ST[0], (2, 7): ST[5],
        (1, 8): ST[0], (2, 8): ST[4], (3, 8): ST[5],
        (1, 9): ST[0], (2, 9): ST[4], (3, 9): ST[4], (4, 9): ST[5],
        (2, 10): ST[0], (3, 10): ST[4], (4, 10): ST[5], (5, 10): ST[5],
    }
    for (x, y), col in left_fork.items():
        px(img, x, y, col)

    # Right V-forked end support (x=21..25, y=6..10) cradling the shoot neck while tip extends past
    right_fork = {
        (24, 6): ST[0],
        (23, 7): ST[4], (24, 7): ST[5], (25, 7): ST[0],
        (22, 8): ST[3], (23, 8): ST[4], (24, 8): ST[3], (25, 8): ST[0],
        (21, 9): ST[4], (22, 9): ST[4], (23, 9): ST[3], (24, 9): ST[2], (25, 9): ST[0],
        (20, 10): ST[4], (21, 10): ST[3], (22, 10): ST[3], (23, 10): ST[2], (24, 10): ST[0],
    }
    for (x, y), col in right_fork.items():
        px(img, x, y, col)

    # Front braided rim across middle of tray (x=6..19, y=11)
    for x in range(6, 20):
        if x <= 15:
            rcol = ST[5] if x % 2 == 0 else ST[4]
        else:
            rcol = ST[4] if x % 2 == 0 else ST[3]
        px(img, x, 11, rcol)

    # Side outlines of tray front wall
    px(img, 2, 11, ST[0])
    px(img, 2, 12, ST[0])
    px(img, 3, 13, ST[0])
    px(img, 24, 11, ST[0])
    px(img, 24, 12, ST[0])
    px(img, 23, 13, ST[0])

    # Woven straw front wall texture (y=11 at ends, y=12..13 across tray)
    for x in range(3, 6):
        px(img, x, 11, ST[4] if (x % 2 == 1) else ST[3])
    for x in range(20, 24):
        px(img, x, 11, ST[3] if (x % 2 == 0) else ST[2])

    for x in range(3, 24):
        if x % 3 == 0:
            c12 = ST[2] if x <= 16 else ST[1]
        else:
            c12 = ST[4] if x <= 11 else (ST[3] if x <= 18 else ST[2])
        px(img, x, 12, c12)

    for x in range(4, 23):
        if (x + 1) % 3 == 0:
            c13 = ST[1]
        else:
            c13 = ST[3] if x <= 11 else ST[2]
        px(img, x, 13, c13)

    # Continuous smooth flat tray bottom outline (no protruding legs)
    hline(img, 4, 22, 14, ST[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-market-stuffed-pepper-pan": draw_stuffed_pepper_pan(),
        "fa-market-bamboo-shoot-cradle": draw_bamboo_shoot_cradle(),
    }

    for sprite_id, img in sprites.items():
        verify_sprite(img, (32, 16))
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()