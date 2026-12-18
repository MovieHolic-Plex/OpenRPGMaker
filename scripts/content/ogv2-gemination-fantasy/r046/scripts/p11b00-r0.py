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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB ({r}, {g}, {b}) at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def draw_royal_bath_slipper_chair():
    """
    32x32 3/4 top-down low chair shaped like a giant velvet court slipper seen from
    a 3/4 side angle: high padded heel backrest on the left, deeply scooped middle
    seat showing plush velvet top plane, curved upturned curled toe on the right,
    long carved rosewood sole base with court heel and arch lift, thick gold rim/trim.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    AS = PAL["asphalt"]
    DW = PAL["darkwood"]
    RD = PAL["red"]
    GD = PAL["yellow"]

    # 1. Opaque soft contact shadow on ground (under heel, arch lift, and fore-sole)
    hline(img, 3, 26, 28, AS[1])
    hline(img, 4, 10, 28, AS[0])
    hline(img, 12, 15, 27, AS[1])
    hline(img, 12, 15, 28, AS[0])
    hline(img, 18, 25, 28, AS[0])
    hline(img, 3, 25, 29, AS[1])
    hline(img, 4, 9, 29, AS[0])
    hline(img, 18, 24, 29, AS[0])
    px(img, 2, 28, AS[1])
    px(img, 27, 28, AS[1])

    # 2. Long sculpted rosewood sole & court heel base (x=3..29)
    # Columns map x -> (sole_top, sole_bot)
    sole_cols = {
        3: (22, 27),
        4: (22, 28),
        5: (22, 28),
        6: (23, 28),
        7: (23, 28),
        8: (23, 28),
        9: (23, 28),
        10: (23, 27),  # court heel breast step
        11: (23, 26),  # sculpted waist arch rises off floor
        12: (23, 25),
        13: (23, 25),
        14: (23, 25),
        15: (23, 25),
        16: (23, 26),  # waist arch descends to fore-sole
        17: (24, 27),
        18: (24, 28),
        19: (24, 28),
        20: (24, 28),
        21: (24, 28),
        22: (24, 28),
        23: (24, 28),
        24: (23, 27),  # fore-sole sweeps upward under upturned toe
        25: (23, 26),
        26: (22, 24),
        27: (20, 22),
        28: (18, 20),
        29: (15, 17),
    }

    for x, (yt, yb) in sole_cols.items():
        for y in range(yt, yb + 1):
            # Self-colored darkwood[0] outlines along outer/bottom boundaries
            if y == yb or x == 3 or (x == 10 and y >= 26) or (x == 17 and y >= 27):
                c = DW[0]
            elif x >= 27 and y >= yb - 1:
                c = DW[0]
            elif x == 29:
                c = DW[0]
            elif y == yt:
                # Top highlight edge of carved rosewood below the gold welt
                if x <= 8:
                    c = DW[5]
                elif x <= 11:
                    c = DW[4]
                elif x <= 16:
                    c = DW[3]
                elif x <= 22:
                    c = DW[5] if x <= 20 else DW[4]
                else:
                    c = DW[3] if x <= 25 else DW[2]
            else:
                # Mid-body volume of court heel, shaded arch, and fore-sole
                if 4 <= x <= 7:
                    c = DW[4] if y <= yt + 2 else DW[3]
                elif 8 <= x <= 10:
                    c = DW[3] if y == yt + 1 else DW[2]
                elif 11 <= x <= 16:
                    c = DW[2] if y == yt + 1 else DW[1]
                elif 18 <= x <= 22:
                    c = DW[4] if y == yt + 1 else DW[3]
                elif 23 <= x <= 25:
                    c = DW[3] if y == yt + 1 else DW[2]
                else:
                    c = DW[1]
            px(img, x, y, c)

    # Subtle carved rosewood scroll highlight on the court heel block
    px(img, 5, 25, DW[5])
    px(img, 6, 25, DW[4])
    px(img, 7, 26, DW[3])

    # 3. Continuous gold welt trim separating rosewood sole from velvet body
    welt_cols = {
        3: (21, 21),
        4: (21, 21),
        5: (21, 21),
        6: (22, 22),
        7: (22, 22),
        8: (22, 22),
        9: (22, 22),
        10: (22, 22),
        11: (22, 22),
        12: (22, 22),
        13: (22, 22),
        14: (22, 22),
        15: (22, 22),
        16: (22, 22),
        17: (23, 23),
        18: (23, 23),
        19: (23, 23),
        20: (23, 23),
        21: (23, 23),
        22: (23, 23),
        23: (23, 23),
        24: (22, 22),
        25: (21, 22),
        26: (19, 21),
        27: (17, 19),
        28: (14, 17),
        29: (12, 14),
    }
    for x, (yt, yb) in welt_cols.items():
        for y in range(yt, yb + 1):
            if x == 3 or (x == 29 and y >= 13):
                c = GD[0]
            elif 4 <= x <= 9:
                c = GD[4] if x <= 7 else GD[3]
            elif 10 <= x <= 16:
                c = GD[3] if x <= 13 else GD[2]
            elif 17 <= x <= 22:
                c = GD[4] if x <= 20 else GD[3]
            elif 23 <= x <= 26:
                c = GD[3] if y == yt else GD[2]
            else:
                c = GD[2] if y == yt else GD[1]
            px(img, x, y, c)

    # 4. Velvet slipper body (high padded heel back on left, scooped seat, vamp + curled toe)
    body_cols = {
        2: (7, 12),   # plump padded upper backrest swell
        3: (5, 20),   # tucks at heel counter waist below y=13
        4: (4, 20),
        5: (3, 20),
        6: (2, 21),   # peak of high padded heel back
        7: (2, 21),
        8: (2, 21),
        9: (2, 21),
        10: (3, 21),
        11: (5, 21),
        12: (7, 21),
        13: (9, 21),
        14: (10, 21),
        15: (10, 21),
        16: (10, 21),
        17: (10, 22),
        18: (10, 22),
        19: (10, 22),
        20: (10, 22),
        21: (10, 22),  # enclosed slipper vamp over fore-foot
        22: (10, 22),
        23: (10, 22),
        24: (10, 21),
        25: (10, 20),  # sweeps upward toward curled toe
        26: (9, 18),
        27: (5, 16),   # upturned curled court-slipper toe
        28: (5, 13),
        29: (6, 11),
        30: (7, 11),
    }

    # Near collar gold rim top Y for separating interior (seat/backrest) from exterior side wall
    near_rim_top = {
        4: 5,
        5: 7,
        6: 9,
        7: 12,
        8: 14,
        9: 16,
        10: 17,
        11: 17,
        12: 17,
        13: 17,
        14: 17,
        15: 17,
        16: 17,
        17: 17,
        18: 16,
        19: 15,
        20: 14,
    }

    for x, (yt, yb) in body_cols.items():
        for y in range(yt, yb + 1):
            # Outer velvet silhouette outlines (red[0])
            is_left_outline = (
                (x == 2)
                or (x == 3 and (y <= 6 or y >= 13))
                or (x == 4 and y == 4)
            )
            is_right_outline = (
                (x == 30)
                or (x == 29 and (y == 6 or y == 11))
            )
            is_top_vamp_outline = (21 <= x <= 26 and y == yt)

            if is_left_outline or is_right_outline or is_top_vamp_outline:
                px(img, x, y, RD[0])
                continue

            # Interior of high padded heel backrest & deeply scooped plush seat (x=5..20)
            if x in near_rim_top and y < near_rim_top[x]:
                if x <= 12:
                    # Concave padded velvet backrest interior facing up-right
                    if x <= 7:
                        c = RD[2] if y >= 7 else RD[3]
                    elif x <= 10:
                        c = RD[4] if 5 <= y <= 11 else RD[3]
                    else:
                        c = RD[4] if y <= 12 else RD[3]
                    # Subtle shadow crease where backrest meets seat cushion
                    if y >= 13 and x >= 8:
                        c = RD[2]
                else:
                    # Scooped seat cushion top plane (3/4 top-down horizontal plane!)
                    if x >= 19 and y >= 13:
                        # Deep shadow tuck going into the hollow slipper toe-box throat
                        c = RD[1] if x == 19 else RD[0]
                    elif 13 <= y <= 15 and 13 <= x <= 17:
                        c = RD[5] if (y == 14 and 13 <= x <= 15) else RD[4]
                    elif y == 12:
                        c = RD[3]
                    else:
                        c = RD[3] if x <= 17 else RD[2]
                px(img, x, y, c)
                continue

            # Exterior velvet side wall & arched front vamp (x=3..29)
            if x <= 20:
                # Left & front exterior velvet wall below the near gold rim
                if x <= 7:
                    # Lit left curve of the slipper heel body
                    if x == 4 and 7 <= y <= 14:
                        c = RD[4]
                    elif x <= 6 and y <= 17:
                        c = RD[3]
                    else:
                        c = RD[2]
                elif x <= 16:
                    # Front side below the thick gold rim
                    c = RD[2] if y <= 20 else RD[1]
                else:
                    c = RD[2] if y <= 19 else RD[1]
            else:
                # Enclosed slipper vamp & upturned curled toe (x=21..29)
                # Top-facing curved plane of vamp (brightly lit from top-left)
                vamp_lit_depth = 4 if x <= 25 else 3
                if y <= yt + vamp_lit_depth:
                    if y == yt + 1 and 21 <= x <= 25:
                        c = RD[5]
                    elif y <= yt + 2:
                        c = RD[4]
                    else:
                        c = RD[3]
                elif y <= yb - 2:
                    c = RD[2]
                else:
                    c = RD[1]
            px(img, x, y, c)

    # Tufted upholstery details inside the high padded heel backrest
    px(img, 8, 7, RD[1])
    px(img, 8, 8, GD[4])
    px(img, 9, 6, RD[5])
    px(img, 10, 10, RD[1])
    px(img, 10, 11, GD[4])
    px(img, 11, 9, RD[5])
    # Soft velvet sheen along the upper-left padded heel curve
    px(img, 4, 8, RD[5])
    px(img, 4, 9, RD[5])
    px(img, 5, 10, RD[4])

    # 5. Gold trim along the high backrest crest & far rim of the scooped seat
    far_gold = [
        (5, 3, GD[0]), (5, 4, GD[4]),
        (6, 2, GD[0]), (6, 3, GD[5]),
        (7, 2, GD[0]), (7, 3, GD[5]),
        (8, 2, GD[0]), (8, 3, GD[5]),
        (9, 2, GD[0]), (9, 3, GD[4]),
        (10, 3, GD[0]), (10, 4, GD[4]),
        (11, 5, GD[0]), (11, 6, GD[4]),
        (12, 7, GD[0]), (12, 8, GD[3]),
        (13, 9, GD[0]), (13, 10, GD[3]),
        (14, 10, GD[0]), (14, 11, GD[3]),
        (15, 10, GD[0]), (15, 11, GD[4]),
        (16, 10, GD[0]), (16, 11, GD[4]),
        (17, 10, GD[0]), (17, 11, GD[3]),
        (18, 10, GD[0]), (18, 11, GD[3]),
        (19, 10, GD[0]), (19, 11, GD[2]),
        (20, 10, GD[0]), (20, 11, GD[2]),
    ]
    for gx, gy, gc in far_gold:
        px(img, gx, gy, gc)

    # 6. Thick sculpted gold rim sweeping down the front of backrest & scooped seat
    near_rim_bands = {
        4: [(4, GD[0]), (5, GD[5]), (6, GD[3])],
        5: [(6, GD[5]), (7, GD[4]), (8, GD[2])],
        6: [(9, GD[5]), (10, GD[4]), (11, GD[2])],
        7: [(12, GD[5]), (13, GD[4]), (14, GD[2])],
        8: [(14, GD[5]), (15, GD[4]), (16, GD[2])],
        9: [(16, GD[5]), (17, GD[4]), (18, GD[1])],
        10: [(17, GD[5]), (18, GD[4]), (19, GD[2])],
        11: [(17, GD[5]), (18, GD[4]), (19, GD[2])],
        12: [(17, GD[5]), (18, GD[4]), (19, GD[2])],
        13: [(17, GD[5]), (18, GD[4]), (19, GD[2])],
        14: [(17, GD[5]), (18, GD[3]), (19, GD[1])],
        15: [(17, GD[4]), (18, GD[3]), (19, GD[1])],
        16: [(17, GD[4]), (18, GD[3]), (19, GD[1])],
        17: [(17, GD[4]), (18, GD[3]), (19, GD[1])],
        18: [(16, GD[4]), (17, GD[3]), (18, GD[1])],
        19: [(15, GD[4]), (16, GD[3]), (17, GD[1])],
        20: [(14, GD[4]), (15, GD[3]), (16, GD[1])],
    }
    for gx, rows in near_rim_bands.items():
        for gy, gc in rows:
            px(img, gx, gy, gc)

    # Ornate gold court-slipper buckle/medallion at the throat of the vamp (x=20..22, y=11..15)
    buckle_pixels = [
        (20, 12, GD[4]), (20, 13, GD[5]),
        (21, 11, GD[0]), (21, 12, GD[5]), (21, 13, RD[2]), (21, 14, GD[4]), (21, 15, GD[1]),
        (22, 12, GD[4]), (22, 13, GD[3]), (22, 14, GD[2]),
    ]
    for gx, gy, gc in buckle_pixels:
        px(img, gx, gy, gc)

    # 7. Curled upturned court-slipper toe scroll & gold finial tip (x=25..30, y=5..9)
    # Creates an unmistakable curled hook silhouette with a 2px transparent notch beneath the curl
    curl_pixels = [
        (25, 7, GD[0]),
        (26, 6, GD[0]), (26, 7, GD[4]),
        (27, 5, GD[0]), (27, 6, GD[5]), (27, 7, GD[3]), (27, 8, RD[0]),
        (28, 5, GD[0]), (28, 6, GD[4]), (28, 7, GD[3]),
        (29, 6, GD[0]), (29, 7, GD[2]),
        (30, 7, GD[0]), (30, 8, RD[0]),
    ]
    for gx, gy, gc in curl_pixels:
        px(img, gx, gy, gc)

    return img


def draw_royal_bolster_cradle():
    """
    48x32 3/4 top-down long round sapphire blue silk bolster pillow lying horizontally
    in a low gold stand with two short curved crescent arms holding its ends, radial
    pleated silk ends, and heavy gold tassels hanging from both ends to touch the floor.
    Flat stepped furniture feet and straight stretcher bar (zero wheels or tube look).
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    AS = PAL["asphalt"]
    BL = PAL["blue"]
    GD = PAL["yellow"]

    # 1. Opaque soft contact shadow on floor under tassels, stepped feet, and stretcher
    hline(img, 2, 45, 28, AS[1])
    hline(img, 3, 7, 28, AS[0])
    hline(img, 10, 18, 28, AS[0])
    hline(img, 29, 37, 28, AS[0])
    hline(img, 40, 44, 28, AS[0])

    hline(img, 3, 7, 29, AS[1])
    hline(img, 4, 6, 29, AS[0])
    hline(img, 10, 18, 29, AS[1])
    hline(img, 11, 17, 29, AS[0])
    hline(img, 19, 28, 29, AS[1])
    hline(img, 29, 37, 29, AS[1])
    hline(img, 30, 36, 29, AS[0])
    hline(img, 40, 44, 29, AS[1])
    hline(img, 41, 43, 29, AS[0])

    # 2. Far-side tips of the two gold crescent supports peeking behind the bolster (y=5..8)
    left_back_horn = [
        (12, 6, GD[0]), (12, 7, GD[0]), (12, 8, GD[1]),
        (13, 5, GD[0]), (13, 6, GD[5]), (13, 7, GD[3]), (13, 8, GD[2]),
        (14, 5, GD[0]), (14, 6, GD[4]), (14, 7, GD[2]), (14, 8, GD[0]),
        (15, 6, GD[0]), (15, 7, GD[0]),
    ]
    right_back_horn = [
        (32, 6, GD[0]), (32, 7, GD[0]),
        (33, 5, GD[0]), (33, 6, GD[4]), (33, 7, GD[2]), (33, 8, GD[0]),
        (34, 5, GD[0]), (34, 6, GD[3]), (34, 7, GD[2]), (34, 8, GD[1]),
        (35, 6, GD[0]), (35, 7, GD[0]), (35, 8, GD[0]),
    ]
    for gx, gy, gc in left_back_horn + right_back_horn:
        px(img, gx, gy, gc)

    # 3. Low gold stand base: horizontal stretcher rail, short pedestals, flat stepped feet
    # Straight horizontal stretcher bar (x=15..32, y=22..25) sitting cleanly 3px above floor
    hline(img, 16, 31, 22, GD[0])
    hline(img, 16, 24, 23, GD[4])  # 3/4 top plane of gold stretcher bar
    hline(img, 25, 31, 23, GD[3])
    hline(img, 16, 23, 24, GD[3])  # front face of stretcher bar
    hline(img, 24, 31, 24, GD[2])
    hline(img, 16, 31, 25, GD[0])

    # Small royal gold lozenge ornament at center of stretcher (x=22..25, y=21..26)
    center_crest = [
        (23, 21, GD[0]), (24, 21, GD[0]),
        (22, 22, GD[0]), (23, 22, GD[5]), (24, 22, GD[4]), (25, 22, GD[0]),
        (22, 23, GD[5]), (23, 23, GD[4]), (24, 23, GD[3]), (25, 23, GD[2]),
        (22, 24, GD[4]), (23, 24, GD[3]), (24, 24, GD[2]), (25, 24, GD[1]),
        (22, 25, GD[0]), (23, 25, GD[2]), (24, 25, GD[1]), (25, 25, GD[0]),
        (23, 26, GD[0]), (24, 26, GD[0]),
    ]
    for gx, gy, gc in center_crest:
        px(img, gx, gy, gc)

    # Left short pedestal & flat wide stepped foot (x=10..18, y=21..28)
    for y in range(21, 26):
        px(img, 12, y, GD[0])
        px(img, 13, y, GD[4])
        px(img, 14, y, GD[3])
        px(img, 15, y, GD[2])
        px(img, 16, y, GD[0] if y == 21 else GD[1])
    # Left stepped foot (flat rectangle steps - zero round wheel shapes)
    hline(img, 11, 17, 25, GD[0])
    px(img, 13, 25, GD[4])
    px(img, 14, 25, GD[3])
    px(img, 15, 25, GD[2])
    px(img, 10, 26, GD[0])
    hline(img, 11, 14, 26, GD[5])  # lit 3/4 top step of left foot
    hline(img, 15, 17, 26, GD[4])
    px(img, 18, 26, GD[0])
    px(img, 10, 27, GD[0])
    hline(img, 11, 14, 27, GD[4])
    hline(img, 15, 17, 27, GD[2])
    px(img, 18, 27, GD[0])
    hline(img, 10, 18, 28, GD[0])

    # Right short pedestal & flat wide stepped foot (x=29..37, y=21..28)
    for y in range(21, 26):
        px(img, 31, y, GD[0] if y == 21 else GD[2])
        px(img, 32, y, GD[4])
        px(img, 33, y, GD[3])
        px(img, 34, y, GD[1])
        px(img, 35, y, GD[0])
    hline(img, 30, 36, 25, GD[0])
    px(img, 32, 25, GD[4])
    px(img, 33, 25, GD[3])
    px(img, 34, 25, GD[1])
    px(img, 29, 26, GD[0])
    hline(img, 30, 33, 26, GD[4])  # lit 3/4 top step of right foot
    hline(img, 34, 36, 26, GD[3])
    px(img, 37, 26, GD[0])
    px(img, 29, 27, GD[0])
    hline(img, 30, 33, 27, GD[3])
    hline(img, 34, 36, 27, GD[1])
    px(img, 37, 27, GD[0])
    hline(img, 29, 37, 28, GD[0])

    # 4. Long round sapphire blue silk bolster pillow (x=7..40, y=7..20)
    # Soft pillow contour: slightly pinched at cradles (13..15, 32..34) & domed at gathered ends
    bolster_cols = {}
    for x in range(7, 41):
        if x in (7, 40):
            bolster_cols[x] = (11, 16)
        elif x in (8, 39):
            bolster_cols[x] = (9, 18)
        elif x in (9, 38):
            bolster_cols[x] = (8, 19)
        elif x in (13, 14, 15, 32, 33, 34):
            bolster_cols[x] = (8, 20)  # soft pillow compression inside curved cradles
        else:
            bolster_cols[x] = (7, 20)

    for x, (yt, yb) in bolster_cols.items():
        for y in range(yt, yb + 1):
            # Self-colored sapphire blue[0] outline
            if y == yt or y == yb or x in (7, 40):
                c = BL[0]
            elif (x in (8, 39) and (y <= 9 or y >= 18)) or (x in (9, 38) and (y == 8 or y == 19)):
                c = BL[0]
            else:
                # 3/4 top-down cylindrical silk shading (top-left light source)
                # Broad visible top silk plane (y=8..12) + front/lower belly (y=13..19)
                right_falloff = 1 if x >= 31 else 0
                if y == 8:
                    c = BL[4] if x < 30 else BL[3]
                elif y in (9, 10):
                    if 10 <= x <= 28:
                        c = BL[5]
                    elif x < 35:
                        c = BL[4]
                    else:
                        c = BL[3]
                elif y in (11, 12):
                    if 12 <= x <= 24 and y == 11:
                        c = BL[5]
                    else:
                        c = BL[4 - right_falloff]
                elif y in (13, 14):
                    c = BL[3 - right_falloff] if (3 - right_falloff) >= 2 else BL[2]
                elif y in (15, 16):
                    c = BL[2]
                else:
                    c = BL[1]
            px(img, x, y, c)

    # Diagonal silk lustre sheen & soft pillow dimples in the middle span
    for sx, sy in [(19, 11), (20, 11), (21, 12), (25, 10), (26, 11)]:
        px(img, sx, sy, BL[5])
    # Soft compression creases where the pillow rests against the curved gold arms
    for cx, cy in [(15, 15), (16, 16), (31, 16), (32, 15)]:
        px(img, cx, cy, BL[1])

    # Woven gold brocade bands curving around the bolster cylinder (x=18..19 and x=28..29)
    # Bowing 1px outward across the equator to emphasize plush cylindrical roundness
    for base_x, bow_dir in [(19, -1), (28, 1)]:
        for y in range(8, 20):
            bx = base_x + (bow_dir if 11 <= y <= 16 else 0)
            if y in (8, 9):
                gc = GD[4]
            elif y in (10, 11):
                gc = GD[5] if base_x == 19 else GD[4]
            elif y in (12, 13, 14):
                gc = GD[3]
            elif y in (15, 16, 17):
                gc = GD[2]
            else:
                gc = GD[1]
            px(img, bx, y, gc)

    # Radial silk pleats gathered toward the domed left and right ends (convex stuffed pleats)
    left_pleats = [
        # Upper pleat crease & bright silk puff ridge
        (9, 11, BL[2]), (10, 10, BL[2]), (11, 10, BL[3]),
        (9, 10, BL[4]), (10, 9, BL[5]), (11, 9, BL[5]),
        # Mid-upper pleat
        (9, 13, BL[2]), (10, 12, BL[2]), (11, 12, BL[3]),
        (9, 12, BL[4]), (10, 11, BL[5]),
        # Equator gather crease
        (9, 14, BL[1]), (10, 14, BL[2]), (11, 14, BL[2]),
        # Lower pleat creases
        (9, 15, BL[3]), (10, 15, BL[3]),
        (9, 16, BL[1]), (10, 16, BL[1]), (11, 17, BL[1]),
        (9, 17, BL[2]), (10, 18, BL[1]),
    ]
    right_pleats = [
        (38, 11, BL[2]), (37, 10, BL[2]), (36, 10, BL[3]),
        (38, 10, BL[4]), (37, 9, BL[4]), (36, 9, BL[4]),
        (38, 13, BL[2]), (37, 12, BL[2]), (36, 12, BL[2]),
        (38, 12, BL[3]), (37, 11, BL[4]),
        (38, 14, BL[1]), (37, 14, BL[1]), (36, 14, BL[2]),
        (38, 15, BL[2]), (37, 15, BL[2]),
        (38, 16, BL[1]), (37, 16, BL[1]), (36, 17, BL[1]),
        (38, 17, BL[1]), (37, 18, BL[1]),
    ]
    for px_x, px_y, pc in left_pleats + right_pleats:
        px(img, px_x, px_y, pc)

    # 5. Two short curved gold crescent arms cupping the bolster's ends in front (y=14..21)
    left_front_arm = [
        # Finial tip at top of short curved arm (y=14..15)
        (12, 14, GD[0]), (13, 14, GD[0]),
        (11, 15, GD[0]), (12, 15, GD[5]), (13, 15, GD[4]), (14, 15, GD[0]),
        # Curved crescent shaft wrapping down & inward under bolster (y=16..21)
        (11, 16, GD[0]), (12, 16, GD[5]), (13, 16, GD[3]), (14, 16, GD[0]),
        (11, 17, GD[0]), (12, 17, GD[5]), (13, 17, GD[3]), (14, 17, GD[0]),
        (11, 18, GD[0]), (12, 18, GD[4]), (13, 18, GD[3]), (14, 18, GD[0]),
        (11, 19, GD[0]), (12, 19, GD[4]), (13, 19, GD[3]), (14, 19, GD[2]), (15, 19, GD[0]),
        (12, 20, GD[0]), (13, 20, GD[4]), (14, 20, GD[3]), (15, 20, GD[2]), (16, 20, GD[0]),
        (12, 21, GD[0]), (13, 21, GD[4]), (14, 21, GD[3]), (15, 21, GD[2]), (16, 21, GD[0]),
    ]
    right_front_arm = [
        # Finial tip at top of right short curved arm (y=14..15)
        (34, 14, GD[0]), (35, 14, GD[0]),
        (33, 15, GD[0]), (34, 15, GD[4]), (35, 15, GD[3]), (36, 15, GD[0]),
        # Curved crescent shaft wrapping down & inward under bolster (y=16..21)
        (33, 16, GD[0]), (34, 16, GD[4]), (35, 16, GD[2]), (36, 16, GD[0]),
        (33, 17, GD[0]), (34, 17, GD[4]), (35, 17, GD[2]), (36, 17, GD[0]),
        (33, 18, GD[0]), (34, 18, GD[4]), (35, 18, GD[2]), (36, 18, GD[0]),
        (32, 19, GD[0]), (33, 19, GD[3]), (34, 19, GD[3]), (35, 19, GD[1]), (36, 19, GD[0]),
        (31, 20, GD[0]), (32, 20, GD[3]), (33, 20, GD[3]), (34, 20, GD[2]), (35, 20, GD[0]),
        (31, 21, GD[0]), (32, 21, GD[3]), (33, 21, GD[3]), (34, 21, GD[1]), (35, 21, GD[0]),
    ]
    for gx, gy, gc in left_front_arm + right_front_arm:
        px(img, gx, gy, gc)

    # 6. Gold rosette buttons & heavy gold tassels hanging from BOTH ends to touch floor (y=28)
    # Left end gold rosette button (x=6..8, y=12..15)
    left_rosette = [
        (6, 12, GD[0]), (7, 12, GD[0]), (8, 12, GD[0]),
        (6, 13, GD[0]), (7, 13, GD[5]), (8, 13, GD[4]),
        (6, 14, GD[0]), (7, 14, GD[4]), (8, 14, GD[2]),
        (6, 15, GD[0]), (7, 15, GD[0]), (8, 15, GD[0]),
    ]
    # Left braided cord, bell knot, and flared floor-touching fringe tassel (x=2..7, y=14..28)
    left_tassel = [
        # Hanging gold cord
        (5, 13, GD[0]),
        (4, 14, GD[0]), (5, 14, GD[5]), (6, 14, GD[3]),
        (4, 15, GD[0]), (5, 15, GD[4]), (6, 15, GD[0]),
        (4, 16, GD[0]), (5, 16, GD[4]), (6, 16, GD[0]),
        (4, 17, GD[0]), (5, 17, GD[3]), (6, 17, GD[0]),
        # Ornamental tassel crown knot (y=18..20)
        (3, 18, GD[0]), (4, 18, GD[5]), (5, 18, GD[4]), (6, 18, GD[0]),
        (3, 19, GD[0]), (4, 19, GD[4]), (5, 19, GD[3]), (6, 19, GD[0]),
        (3, 20, GD[0]), (4, 20, GD[2]), (5, 20, GD[1]), (6, 20, GD[0]),
        # Flared heavy fringe skirt brushing & resting on the floor (y=21..28)
        (3, 21, GD[0]), (4, 21, GD[5]), (5, 21, GD[3]), (6, 21, GD[0]),
        (3, 22, GD[0]), (4, 22, GD[5]), (5, 22, GD[3]), (6, 22, GD[2]), (7, 22, GD[0]),
        (3, 23, GD[0]), (4, 23, GD[4]), (5, 23, GD[2]), (6, 23, GD[3]), (7, 23, GD[0]),
        (2, 24, GD[0]), (3, 24, GD[5]), (4, 24, GD[4]), (5, 24, GD[2]), (6, 24, GD[3]), (7, 24, GD[0]),
        (2, 25, GD[0]), (3, 25, GD[4]), (4, 25, GD[3]), (5, 25, GD[1]), (6, 25, GD[2]), (7, 25, GD[0]),
        (2, 26, GD[0]), (3, 26, GD[4]), (4, 26, GD[2]), (5, 26, GD[3]), (6, 26, GD[1]), (7, 26, GD[0]),
        (2, 27, GD[0]), (3, 27, GD[4]), (4, 27, GD[2]), (5, 27, GD[3]), (6, 27, GD[1]), (7, 27, GD[0]),
        (2, 28, GD[0]), (3, 28, GD[0]), (4, 28, GD[0]), (5, 28, GD[0]), (6, 28, GD[0]), (7, 28, GD[0]),
    ]

    # Right end gold rosette button (x=39..41, y=12..15)
    right_rosette = [
        (39, 12, GD[0]), (40, 12, GD[0]), (41, 12, GD[0]),
        (39, 13, GD[4]), (40, 13, GD[4]), (41, 13, GD[0]),
        (39, 14, GD[3]), (40, 14, GD[2]), (41, 14, GD[0]),
        (39, 15, GD[0]), (40, 15, GD[0]), (41, 15, GD[0]),
    ]
    # Right braided cord, bell knot, and flared floor-touching fringe tassel (x=40..45, y=14..28)
    right_tassel = [
        # Hanging gold cord
        (42, 13, GD[0]),
        (41, 14, GD[3]), (42, 14, GD[4]), (43, 14, GD[0]),
        (41, 15, GD[0]), (42, 15, GD[3]), (43, 15, GD[0]),
        (41, 16, GD[0]), (42, 16, GD[3]), (43, 16, GD[0]),
        (41, 17, GD[0]), (42, 17, GD[2]), (43, 17, GD[0]),
        # Ornamental tassel crown knot (y=18..20)
        (41, 18, GD[0]), (42, 18, GD[4]), (43, 18, GD[3]), (44, 18, GD[0]),
        (41, 19, GD[0]), (42, 19, GD[3]), (43, 19, GD[2]), (44, 19, GD[0]),
        (41, 20, GD[0]), (42, 20, GD[2]), (43, 20, GD[1]), (44, 20, GD[0]),
        # Flared heavy fringe skirt brushing & resting on the floor (y=21..28)
        (41, 21, GD[0]), (42, 21, GD[4]), (43, 21, GD[2]), (44, 21, GD[0]),
        (40, 22, GD[0]), (41, 22, GD[4]), (42, 22, GD[3]), (43, 22, GD[2]), (44, 22, GD[0]),
        (40, 23, GD[0]), (41, 23, GD[3]), (42, 23, GD[2]), (43, 23, GD[1]), (44, 23, GD[0]),
        (40, 24, GD[0]), (41, 24, GD[4]), (42, 24, GD[2]), (43, 24, GD[3]), (44, 24, GD[1]), (45, 24, GD[0]),
        (40, 25, GD[0]), (41, 25, GD[3]), (42, 25, GD[1]), (43, 25, GD[2]), (44, 25, GD[1]), (45, 25, GD[0]),
        (40, 26, GD[0]), (41, 26, GD[3]), (42, 26, GD[2]), (43, 26, GD[1]), (44, 26, GD[2]), (45, 26, GD[0]),
        (40, 27, GD[0]), (41, 27, GD[3]), (42, 27, GD[1]), (43, 27, GD[2]), (44, 27, GD[1]), (45, 27, GD[0]),
        (40, 28, GD[0]), (41, 28, GD[0]), (42, 28, GD[0]), (43, 28, GD[0]), (44, 28, GD[0]), (45, 28, GD[0]),
    ]
    for gx, gy, gc in left_rosette + left_tassel + right_rosette + right_tassel:
        px(img, gx, gy, gc)

    return img


def main():
    random.seed(0)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-royal-bath-slipper-chair", (32, 32), draw_royal_bath_slipper_chair()),
        ("fa-royal-bolster-cradle", (48, 32), draw_royal_bolster_cradle()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()