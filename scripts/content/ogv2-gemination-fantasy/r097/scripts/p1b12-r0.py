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
VALID_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def verify_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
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
            raise ValueError(f"{sprite_id}: invalid RGB {(r, g, b)} at ({x}, {y})")


def draw_kneeling_bellfounder():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    stone = PAL["stone"]
    kuro = PAL["kuro"]
    cha = PAL["cha"]
    cream = PAL["cream"]
    midori = PAL["midori"]

    # 1. Soft opaque contact shadow beneath square plinth
    hline(img, 3, 28, 45, kuro[0])
    px(img, 2, 45, kuro[1])
    px(img, 29, 45, kuro[1])
    hline(img, 5, 26, 46, kuro[1])
    vline(img, 30, 43, 44, kuro[1])

    # 2. Square stone plinth (3/4 top-down: top plane y=28..37, front face y=38..44)
    hline(img, 4, 27, 28, stone[0])
    for y in range(29, 37):
        px(img, 3, y, stone[0])
        px(img, 28, y, stone[0])
        for x in range(4, 28):
            if y == 29:
                c = stone[5] if x < 23 else stone[4]
            elif x == 4:
                c = stone[5]
            elif x == 27:
                c = stone[2]
            else:
                c = stone[4] if x < 17 else stone[3]
            px(img, x, y, c)

    # Subtle chiselled stone grain on top plane
    for gx, gy, gc in [
        (6, 35, stone[5]), (7, 35, stone[5]), (12, 36, stone[5]),
        (15, 30, stone[3]), (25, 30, stone[2]), (24, 35, stone[2]),
        (11, 35, stone[3]), (26, 36, stone[1]),
    ]:
        px(img, gx, gy, gc)

    # Cast shadows on plinth top beneath craftswoman and bell
    rect(img, 5, 33, 15, 35, stone[2])
    rect(img, 7, 34, 14, 35, stone[1])
    rect(img, 16, 32, 27, 34, stone[2])
    rect(img, 18, 33, 26, 34, stone[1])

    # Front top arris highlight of plinth
    px(img, 3, 37, stone[0])
    hline(img, 4, 17, 37, stone[6])
    hline(img, 18, 24, 37, stone[5])
    hline(img, 25, 27, 37, stone[4])
    px(img, 28, 37, stone[0])

    # Plinth front elevation with cornice shadow & dual carved recessed panels
    px(img, 3, 38, stone[0])
    hline(img, 4, 19, 38, stone[2])
    hline(img, 20, 27, 38, stone[1])
    px(img, 28, 38, stone[0])

    for y in range(39, 43):
        px(img, 3, y, stone[0])
        px(img, 28, y, stone[0])
        # Piers
        px(img, 4, y, stone[4])
        px(img, 5, y, stone[3])
        px(img, 15, y, stone[3])
        px(img, 16, y, stone[2])
        px(img, 26, y, stone[2])
        px(img, 27, y, stone[1])
        # Left carved panel (x=6..14)
        for x in range(6, 15):
            if y == 39 or x == 6:
                px(img, x, y, stone[1])
            elif y == 42:
                px(img, x, y, stone[4])
            else:
                px(img, x, y, stone[2] if x < 12 else stone[1])
        # Right carved panel (x=17..25)
        for x in range(17, 26):
            if y == 39 or x == 17:
                px(img, x, y, stone[0])
            elif y == 42:
                px(img, x, y, stone[3])
            else:
                px(img, x, y, stone[1])

    # Moulded base plinth step (y=43..44)
    px(img, 2, 43, stone[0])
    hline(img, 3, 16, 43, stone[5])
    hline(img, 17, 24, 43, stone[3])
    hline(img, 25, 28, 43, stone[2])
    px(img, 29, 43, stone[0])
    hline(img, 2, 29, 44, stone[0])

    # 3. Upright cast-bronze bell on right side of plinth (x=15..29, y=14..33)
    # Ryuzu crown boss loop
    hline(img, 21, 24, 14, cha[0])
    px(img, 20, 15, cha[0])
    px(img, 21, 15, cha[6])
    px(img, 22, 15, cha[5])
    px(img, 23, 15, cha[3])
    px(img, 24, 15, cha[0])

    # Domed crown top plane (3/4 ellipse y=15..18)
    crown_rows = {
        15: (19, 25),
        16: (18, 26),
        17: (17, 27),
        18: (17, 27),
    }
    for y, (x1, x2) in crown_rows.items():
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or (y == 15 and (x <= 20 or x >= 24)):
                px(img, x, y, cha[0])
            else:
                if x <= 20:
                    c = cha[7] if y in (16, 17) and x == 19 else cha[6]
                elif x <= 22:
                    c = cha[5]
                elif x <= 24:
                    c = cha[4] if y < 18 else cha[3]
                else:
                    c = cha[2]
                px(img, x, y, c)
    # Crown front rim lip separating top plane from barrel
    hline(img, 18, 21, 18, cha[6])
    hline(img, 22, 24, 18, cha[4])
    hline(img, 25, 26, 18, cha[2])

    # Cylindrical bell barrel (y=19..28, x=17..27) with kesa-dasuki bands
    barrel_cols = {
        17: 0,
        18: 4,
        19: 6,
        20: 6,
        21: 5,
        22: 4,
        23: 4,
        24: 3,
        25: 2,
        26: 1,
        27: 0,
    }
    for y in range(19, 29):
        is_band = y in (20, 24, 27)
        for x in range(17, 28):
            idx = barrel_cols[x]
            if idx == 0:
                px(img, x, y, cha[0])
            else:
                s = min(7, idx + 1) if is_band else idx
                if x == 22 and not is_band:
                    # Vertical kesa-dasuki rib
                    s = min(7, idx + 1)
                px(img, x, y, cha[s])
    # Strike medallion (tsuki-za) at intersection (22, 24)
    px(img, 21, 24, cha[6])
    px(img, 22, 23, cha[6])
    px(img, 22, 24, cha[7])
    px(img, 23, 24, cha[3])
    px(img, 22, 25, cha[2])

    # Flared lip (koma-no-tsume, y=29..33, flaring out to x=15..29)
    lip_rows = {
        29: (16, 28),
        30: (15, 29),
        31: (15, 29),
        32: (16, 28),
        33: (18, 26),
    }
    for y, (x1, x2) in lip_rows.items():
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == 33 or (y == 32 and (x <= 17 or x >= 27)):
                px(img, x, y, cha[0])
            else:
                if y == 29:
                    c = cha[7] if x <= 20 else (cha[5] if x <= 24 else cha[3])
                elif y == 30:
                    c = cha[7] if x <= 19 else (cha[6] if x <= 22 else (cha[4] if x <= 25 else cha[2]))
                elif y == 31:
                    c = cha[5] if x <= 20 else (cha[4] if x <= 24 else (cha[2] if x <= 26 else cha[1]))
                else:
                    c = cha[3] if x <= 21 else (cha[2] if x <= 24 else cha[1])
                px(img, x, y, c)

    # 4. Broad polishing cloth folded across the flared lip (x=14..25, y=27..35)
    # Leaves right flare of lip (x=25..29) visible for clear silhouette reading
    hline(img, 16, 23, 27, cream[0])
    # Upper folded cloth plane over lip
    px(img, 15, 28, cream[0])
    hline(img, 16, 20, 28, cream[6])
    hline(img, 21, 23, 28, cream[5])
    px(img, 24, 28, cream[0])

    px(img, 14, 29, cream[0])
    hline(img, 15, 19, 29, cream[5])
    hline(img, 20, 22, 29, cream[4])
    px(img, 23, 29, cream[2])  # fold crease
    px(img, 24, 29, cream[4])
    px(img, 25, 29, cream[0])

    px(img, 14, 30, cream[0])
    hline(img, 15, 19, 30, cream[6])
    hline(img, 20, 22, 30, cream[5])
    hline(img, 23, 24, 30, cream[3])
    px(img, 25, 30, cream[0])

    # Broad front draped cloth flap with vertical fold pleat
    for y in (31, 32):
        px(img, 14, y, cream[0])
        px(img, 25, y, cream[0])
        px(img, 15, y, cream[5])
        px(img, 16, y, cream[5] if y == 31 else cream[4])
        px(img, 17, y, cream[4])
        px(img, 18, y, cream[3])
        px(img, 19, y, cream[2])  # deep cloth fold
        px(img, 20, y, cream[5] if y == 31 else cream[4])
        px(img, 21, y, cream[4])
        px(img, 22, y, cream[3])
        px(img, 23, y, cream[2])
        px(img, 24, y, cream[1])

    px(img, 15, 33, cream[0])
    hline(img, 16, 18, 33, cream[4])
    px(img, 19, 33, cream[2])
    hline(img, 20, 22, 33, cream[3])
    hline(img, 23, 24, 33, cream[2])
    px(img, 25, 33, cream[0])

    px(img, 16, 34, cream[0])
    hline(img, 17, 20, 34, cream[3])
    hline(img, 21, 23, 34, cream[2])
    px(img, 24, 34, cream[0])
    hline(img, 17, 23, 35, cream[0])

    # 5. Green bronze craftswoman kneeling on left of plinth (midori ramp)
    # 5a. Far arm curved over the bell's crown (x=13..24, y=11..16)
    arm_pixels = [
        # Upper arch outline
        (14, 12, 0), (15, 11, 0), (16, 11, 0), (17, 11, 0), (18, 11, 0),
        (19, 11, 0), (20, 11, 0), (21, 12, 0), (22, 12, 0), (23, 13, 0),
        # Lit top ridge of curved green-bronze arm
        (14, 13, 5), (15, 12, 6), (16, 12, 7), (17, 12, 7), (18, 12, 6),
        (19, 12, 6), (20, 12, 5), (21, 13, 6), (22, 13, 5), (23, 14, 4), (24, 14, 0),
        # Mid & underside of curved arm + hand resting over crown
        (14, 14, 4), (15, 13, 5), (16, 13, 5), (17, 13, 4), (18, 13, 4),
        (19, 13, 3), (20, 13, 4), (21, 14, 5), (22, 14, 4), (23, 15, 3), (24, 15, 0),
        # Underside outline over crown
        (15, 14, 0), (16, 14, 0), (17, 14, 0), (18, 14, 0), (19, 14, 0),
        (20, 14, 2), (21, 15, 2), (22, 15, 2), (20, 15, 0), (21, 16, 0), (22, 16, 0), (23, 16, 0),
    ]
    for ax, ay, ai in arm_pixels:
        px(img, ax, ay, midori[ai])

    # 5b. Kneeling lower body & folded work hakama/skirt on plinth (x=4..15, y=24..34)
    skirt_rows = {
        24: (6, 13),
        25: (6, 14),
        26: (5, 15),
        27: (5, 15),
        28: (4, 15),
        29: (4, 15),
        30: (4, 15),
        31: (4, 14),
        32: (5, 14),
        33: (6, 13),
        34: (7, 12),
    }
    for y, (x1, x2) in skirt_rows.items():
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == 34 or (y == 33 and (x <= 7 or x >= 12)) or (y == 32 and x == 5):
                px(img, x, y, midori[0])
            else:
                # Top plane of kneeling lap/thighs (y=25..29) brightly lit
                if y <= 28:
                    if x <= 8:
                        c = midori[5]
                    elif x <= 11:
                        c = midori[6] if y >= 26 else midori[5]
                    elif x == 12:
                        c = midori[3]  # crease between front & far knee
                    else:
                        c = midori[4]
                elif y <= 30:
                    if x <= 6:
                        c = midori[3]  # tucked heel fold
                    elif x <= 10:
                        c = midori[7] if (x == 9 and y == 29) else midori[5]
                    elif x <= 12:
                        c = midori[3]
                    else:
                        c = midori[2]
                else:
                    c = midori[3] if x <= 9 else midori[2]
                px(img, x, y, c)
    # Tucked rear foot/skirt fold detail
    px(img, 5, 29, midori[4])
    px(img, 6, 30, midori[2])
    px(img, 5, 31, midori[1])

    # 5c. Torso / kimono & obi waist sash (x=5..14, y=13..24)
    torso_rows = {
        13: (7, 13),
        14: (6, 14),
        15: (5, 14),
        16: (5, 14),
        17: (5, 14),
        18: (5, 13),
        19: (6, 13),
        20: (6, 13),
        21: (6, 13),
        22: (6, 13),
        23: (6, 13),
        24: (6, 13),
    }
    for y, (x1, x2) in torso_rows.items():
        for x in range(x1, x2 + 1):
            if x == x1 or (x == x2 and y >= 15):
                px(img, x, y, midori[0])
            elif y in (13, 14):
                # 3/4 top of shoulders
                c = midori[6] if x <= 10 else midori[5]
                px(img, x, y, c)
            elif y in (21, 22):
                # Obi sash around waist
                c = midori[5] if x <= 9 else (midori[4] if x <= 11 else midori[2])
                px(img, x, y, c)
            elif y == 23:
                px(img, x, y, midori[2])
            else:
                if x <= 8:
                    c = midori[5]
                elif x <= 11:
                    c = midori[4]
                else:
                    c = midori[3]
                px(img, x, y, c)
    # Crossed collar & tasuki cord accents on green bronze kimono
    px(img, 10, 14, midori[7])
    px(img, 11, 15, midori[6])
    px(img, 12, 16, midori[2])
    px(img, 11, 17, midori[6])
    px(img, 9, 17, midori[6])
    px(img, 10, 18, midori[2])

    # 5d. Head & craftswoman hair bun (x=6..14, y=3..13)
    # Hair bun (top-left, x=6..10, y=3..6)
    hline(img, 7, 9, 3, midori[0])
    px(img, 6, 4, midori[0])
    px(img, 7, 4, midori[7])
    px(img, 8, 4, midori[6])
    px(img, 9, 4, midori[4])
    px(img, 10, 4, midori[0])
    px(img, 6, 5, midori[0])
    px(img, 7, 5, midori[6])
    px(img, 8, 5, midori[5])
    px(img, 9, 5, midori[2])  # hair tie crease
    px(img, 6, 6, midori[0])

    # Head cranium & 3/4 face tilted toward the bell
    head_rows = {
        5: (9, 12),
        6: (7, 13),
        7: (7, 14),
        8: (7, 14),
        9: (7, 14),
        10: (7, 14),
        11: (8, 14),
        12: (8, 13),
        13: (9, 12),
    }
    for y, (x1, x2) in head_rows.items():
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == 5 or y == 13:
                px(img, x, y, midori[0])
            elif y <= 8:
                # Top plane of hair & headband
                if y == 8 and x >= 10:
                    c = midori[6]  # bronze headband / brow highlight
                else:
                    c = midori[6] if (x <= 10 and y == 6) else (midori[5] if x <= 11 else midori[3])
                px(img, x, y, c)
            else:
                # Hair back on left (x=8..9), sculpted bronze face on right (x=10..13)
                if x <= 9:
                    c = midori[3] if x == 8 else midori[2]
                else:
                    c = midori[5] if x <= 12 else midori[4]
                px(img, x, y, c)
    # Specular glint on crown of head & subtle sculpted eye/cheek
    px(img, 9, 6, midori[7])
    px(img, 10, 6, midori[7])
    px(img, 12, 9, midori[1])   # gentle downcast eye looking toward bell
    px(img, 13, 10, midori[6])  # lit nose/cheek ridge
    px(img, 11, 11, midori[6])
    px(img, 11, 12, midori[3])
    px(img, 12, 12, midori[2])

    # 5e. Near arm (right arm) reaching forward onto the polishing cloth (x=5..17, y=16..28)
    near_arm = [
        # Upper sleeve from shoulder (x=5..9, y=16..21)
        (5, 16, 0), (6, 16, 6), (7, 16, 7), (8, 16, 5), (9, 16, 0),
        (5, 17, 0), (6, 17, 6), (7, 17, 6), (8, 17, 4), (9, 17, 0),
        (5, 18, 0), (6, 18, 5), (7, 18, 5), (8, 18, 4), (9, 18, 0),
        (5, 19, 0), (6, 19, 4), (7, 19, 5), (8, 19, 4), (9, 19, 0),
        (6, 20, 0), (7, 20, 4), (8, 20, 5), (9, 20, 4), (10, 20, 0),
        # Forearm reaching forward-right toward cloth (x=7..15, y=21..25)
        (7, 21, 0), (8, 21, 5), (9, 21, 6), (10, 21, 5), (11, 21, 0),
        (8, 22, 0), (9, 22, 4), (10, 22, 6), (11, 22, 5), (12, 22, 0),
        (9, 23, 0), (10, 23, 3), (11, 23, 6), (12, 23, 5), (13, 23, 4), (14, 23, 0),
        (10, 24, 0), (11, 24, 2), (12, 24, 5), (13, 24, 6), (14, 24, 5), (15, 24, 0),
        (12, 25, 0), (13, 25, 3), (14, 25, 6), (15, 25, 5), (16, 25, 0),
        # Bronze hand resting on upper-left fold of polishing cloth (x=14..17, y=26..28)
        (13, 26, 0), (14, 26, 4), (15, 26, 6), (16, 26, 5), (17, 26, 0),
        (14, 27, 0), (15, 27, 4), (16, 27, 5), (17, 27, 3), (18, 27, 0),
        (15, 28, 0), (16, 28, 0), (17, 28, 0),
    ]
    for ax, ay, ai in near_arm:
        px(img, ax, ay, midori[ai])

    return img


def draw_rice_paddle_basin():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    concrete = PAL["concrete"]
    glass = PAL["glass"]
    kuro = PAL["kuro"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow beneath dark pedestal
    hline(img, 12, 26, 29, kuro[0])
    px(img, 11, 29, pavement[0])
    px(img, 27, 29, pavement[0])
    hline(img, 14, 24, 30, pavement[0])

    # 2. Dark stone pedestal beneath the rounded front of the scoop (x=11..27, y=22..29)
    ped_rows = {
        22: (12, 26),
        23: (12, 26),
        24: (12, 26),
        25: (12, 26),
        26: (11, 27),
        27: (11, 27),
        28: (13, 25),
    }
    for y, (x1, x2) in ped_rows.items():
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == 28 or (y == 27 and (x <= 12 or x >= 26)):
                px(img, x, y, kuro[0])
            elif y <= 23:
                # Overhang shadow directly beneath the granite bowl belly
                px(img, x, y, kuro[0] if x >= 17 else kuro[1])
            elif y in (24, 25):
                # Sculpted dark pedestal column
                c = kuro[3] if x <= 15 else (kuro[2] if x <= 20 else kuro[1])
                px(img, x, y, c)
            else:
                # Stepped curved pedestal foot (y=26..27)
                if y == 26:
                    c = kuro[4] if x <= 16 else (kuro[3] if x <= 20 else kuro[2])
                else:
                    c = kuro[2] if x <= 17 else kuro[1]
                px(img, x, y, c)

    # 3. Rice-paddle top plane span definition:
    # Short blunt handle on left (x=2..8, y=7..11), concave neck (x=8..11),
    # wide rounded scoop on right/front (x=10..29, y=5..16).
    top_spans = {
        5: (15, 24),
        6: (12, 27),
        7: (3, 28),   # blunt handle top joins neck & scoop
        8: (2, 29),
        9: (2, 29),
        10: (2, 29),
        11: (2, 29),
        12: (9, 29),  # below blunt handle; concave lower neck begins
        13: (10, 29),
        14: (11, 28),
        15: (13, 27),
        16: (15, 25),
    }
    # Carve subtle upper neck concavity at y=7, x=8..10 so handle-to-scoop silhouette reads unmistakably
    # At y=7: handle is x=3..7, neck dip is at y=7 (x=8..10 empty, starting at y=8)
    def in_top_plane(x, y):
        if y not in top_spans:
            return False
        if y == 7 and 8 <= x <= 10:
            return False
        x1, x2 = top_spans[y]
        return x1 <= x <= x2

    # Compute bottom-most top-plane y for each x to extrude thick carved pale granite front face
    front_depth_by_x = {}
    for x in range(2, 30):
        ys = [y for y in range(5, 17) if in_top_plane(x, y)]
        if ys:
            y_bot = max(ys)
            if x <= 8:
                # Blunt handle front thickness (4 px deep cantilevered stone)
                depth = 3 if x == 2 else 4
            elif x == 9:
                depth = 5
            elif x == 10:
                depth = 6
            else:
                # Thick sculpted bowl belly around rounded front (7 px deep)
                if x in (11, 28):
                    depth = 6
                elif x == 29:
                    depth = 5
                else:
                    depth = 7
            front_depth_by_x[x] = (y_bot, y_bot + depth)

    # 3a. Draw pale granite front face (handle front + wide rounded scoop belly)
    for x, (y_top_edge, y_wall_bot) in front_depth_by_x.items():
        for y in range(y_top_edge + 1, y_wall_bot + 1):
            is_left_end = (x == 2) or (x - 1 not in front_depth_by_x) or (y > front_depth_by_x[x - 1][1])
            is_right_end = (x == 29) or (x + 1 not in front_depth_by_x) or (y > front_depth_by_x[x + 1][1])
            if y == y_wall_bot or is_left_end or is_right_end:
                px(img, x, y, concrete[0])
            else:
                dy = y - y_top_edge
                if x <= 8:
                    # Blunt handle front wall
                    c = concrete[5] if (dy == 1 and x <= 6) else (concrete[4] if dy <= 2 else concrete[3])
                else:
                    # Rounded scoop front wall shaded from top-left to right/bottom
                    if x <= 15:
                        base = 5 if dy <= 2 else (4 if dy <= 5 else 3)
                    elif x <= 21:
                        base = 4 if dy <= 2 else (3 if dy <= 5 else 2)
                    elif x <= 25:
                        base = 3 if dy <= 2 else (2 if dy <= 5 else 1)
                    else:
                        base = 2 if dy <= 3 else 1
                    c = concrete[base]
                px(img, x, y, c)

    # Granite mineral speckles on sculpted front face
    for gx, gy, gi in [
        (4, 13, 5), (6, 14, 2), (13, 18, 6), (14, 19, 5), (16, 20, 2),
        (18, 18, 5), (19, 21, 2), (21, 19, 4), (23, 20, 1), (25, 18, 1),
        (12, 17, 6), (17, 22, 2),
    ]:
        px(img, gx, gy, concrete[gi])

    # 3b. Draw pale granite top plane (blunt handle + wide scoop rim)
    for y in range(5, 17):
        for x in range(2, 30):
            if not in_top_plane(x, y):
                continue
            up_out = not in_top_plane(x, y - 1)
            dn_out = not in_top_plane(x, y + 1)
            lt_out = not in_top_plane(x - 1, y)
            rt_out = not in_top_plane(x + 1, y)

            # Outer back/side contour outlined in concrete[0]; front arris stays lit above front wall
            if up_out or (lt_out and y <= front_depth_by_x[x][0] - 1) or (rt_out and x == 29 and y <= 9):
                px(img, x, y, concrete[0])
            elif dn_out:
                # Crisp front top arris highlight separating top plane from front granite wall
                c = concrete[6] if x <= 19 else (concrete[5] if x <= 25 else concrete[4])
                px(img, x, y, c)
            else:
                if x <= 9:
                    # Blunt handle flat top surface
                    c = concrete[6] if (y <= 9 and x <= 7) else concrete[5]
                else:
                    c = concrete[6] if (x + y <= 27) else (concrete[5] if x <= 24 else concrete[4])
                px(img, x, y, c)

    # Fix clean blunt handle left outline & upper bevel
    vline(img, 2, 8, 11, concrete[0])
    px(img, 3, 8, concrete[6])
    px(img, 3, 9, concrete[6])
    px(img, 5, 9, concrete[4])  # subtle granite fleck on handle
    px(img, 7, 10, concrete[6])
    vline(img, 29, 8, 12, concrete[0])

    # 4. Wide water-filled scoop interior (x=12..27, y=7..14)
    water_spans = {
        7: (14, 24),
        8: (12, 26),
        9: (11, 27),
        10: (11, 27),
        11: (11, 27),
        12: (12, 26),
        13: (13, 25),
        14: (15, 23),
    }
    for y, (wx1, wx2) in water_spans.items():
        for x in range(wx1, wx2 + 1):
            is_top_wall = (y == 7) or (not (y - 1 in water_spans and water_spans[y - 1][0] <= x <= water_spans[y - 1][1]))
            is_left_wall = (x == wx1)
            if is_top_wall:
                # Inner carved granite rim wall above/at water line (3/4 basin depth)
                px(img, x, y, concrete[2] if x >= 19 else concrete[1])
            elif is_left_wall and y <= 11:
                px(img, x, y, glass[1])
            else:
                # Clear temple water shaded deeper near back-left overhang, brighter toward front-right
                dist = (x - 12) * 0.45 + (y - 8) * 0.9
                if dist < 2.3:
                    c = glass[2]
                elif dist < 4.5:
                    c = glass[3]
                elif dist < 7.2:
                    c = glass[4]
                else:
                    c = glass[5]
                px(img, x, y, c)

    # Crisp water surface shimmer & ripple highlights
    for rx, ry in [
        (15, 9), (16, 9), (17, 9),
        (20, 10), (21, 10), (22, 10), (23, 10),
        (15, 12), (16, 12), (17, 12), (18, 12),
        (21, 12), (22, 12),
    ]:
        px(img, rx, ry, glass[6])
    px(img, 14, 9, glass[5])
    px(img, 19, 10, glass[5])

    return img


def draw_wax_pear_lamp():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    straw = PAL["straw"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    red = PAL["red"]
    white = PAL["white"]
    darkwood = PAL["darkwood"]
    kuro = PAL["kuro"]

    # 1. Soft opaque contact shadow under saucer foot
    hline(img, 8, 23, 29, kuro[0])
    px(img, 7, 29, kuro[1])
    px(img, 24, 29, kuro[1])
    hline(img, 10, 21, 30, kuro[1])

    # 2. Broad brass saucer (3/4 top-down: wide elliptical dish y=15..24, front underside & foot y=24..28)
    # 2a. Foot ring (y=27..28, x=9..22)
    px(img, 9, 27, straw[0])
    hline(img, 10, 14, 27, straw[3])
    hline(img, 15, 18, 27, straw[2])
    hline(img, 19, 21, 27, straw[1])
    px(img, 22, 27, straw[0])
    hline(img, 10, 21, 28, straw[0])

    # 2b. Curved brass saucer exterior underside (y=23..26)
    under_rows = {
        23: (3, 28),
        24: (4, 27),
        25: (6, 25),
        26: (8, 23),
    }
    for y, (x1, x2) in under_rows.items():
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or (y == 26 and (x <= 9 or x >= 22)) or (y == 25 and (x <= 7 or x >= 24)):
                px(img, x, y, straw[0])
            else:
                if x <= 11:
                    c = straw[4] if y <= 24 else straw[3]
                elif x <= 18:
                    c = straw[3] if y <= 24 else straw[2]
                else:
                    c = straw[2] if y == 23 else straw[1]
                px(img, x, y, c)

    # 2c. Broad elliptical top dish & rolled brass rim (cx=15.5, cy=19.8, rx=13.6, ry=4.8)
    cx, cy = 15.5, 19.8
    rx_out, ry_out = 13.6, 4.8
    rx_in, ry_in = 11.2, 3.3

    def in_outer(x, y):
        return ((x - cx) / rx_out) ** 2 + ((y - cy) / ry_out) ** 2 <= 1.0

    def in_inner(x, y):
        return ((x - cx) / rx_in) ** 2 + ((y - cy) / ry_in) ** 2 <= 1.0

    for y in range(14, 26):
        for x in range(1, 31):
            if not in_outer(x, y):
                continue
            edge = not (in_outer(x - 1, y) and in_outer(x + 1, y) and in_outer(x, y - 1) and in_outer(x, y + 1))
            if edge:
                # Top/side outer boundary is straw[0]; front rolled lip arris sits above curved underside
                if y >= 22 and 4 <= x <= 27 and not in_outer(x, y + 1):
                    c = straw[5] if x <= 14 else (straw[4] if x <= 21 else straw[2])
                    px(img, x, y, c)
                else:
                    px(img, x, y, straw[0])
            elif not in_inner(x, y):
                # Rolled wide brass rim
                if x + y <= 33:
                    c = straw[5] if (x <= 13 and y <= 21) else straw[4]
                elif x <= 20:
                    c = straw[4] if y >= 22 else straw[3]
                else:
                    c = straw[3] if y <= 19 else straw[2]
                px(img, x, y, c)
            else:
                # Concave brass saucer well (left inner slope shaded, right inner slope catches top-left light)
                if x < 12:
                    c = straw[1] if y <= 20 else straw[2]
                elif x < 19:
                    c = straw[2]
                elif x < 24:
                    c = straw[3]
                else:
                    c = straw[4]
                px(img, x, y, c)

    # Cast shadow of the wax pear inside the brass dish (shifted slightly right/down)
    for y in range(19, 23):
        for x in range(8, 25):
            if ((x - 16.5) / 7.8) ** 2 + ((y - 20.8) / 2.0) ** 2 <= 1.0:
                px(img, x, y, straw[1] if x < 22 else straw[0])

    # 3. Pear-shaped mass of golden wax rising from center of saucer (x=8..23, y=9..22)
    pear_spans = {
        9: (13, 17),   # 3/4 top melted crown around stem
        10: (12, 18),  # upper neck
        11: (12, 18),
        12: (11, 19),  # gentle concave pear waist transition
        13: (11, 19),
        14: (10, 20),
        15: (9, 21),   # swelling lower pear belly
        16: (8, 22),
        17: (8, 22),
        18: (8, 22),
        19: (8, 22),
        20: (9, 22),
        21: (8, 23),   # pooled melted wax skirt in saucer
        22: (10, 21),
    }

    def in_pear(x, y):
        if y not in pear_spans:
            return False
        x1, x2 = pear_spans[y]
        return x1 <= x <= x2

    for y in range(9, 23):
        x1, x2 = pear_spans[y]
        w = max(1, x2 - x1)
        for x in range(x1, x2 + 1):
            edge = not (in_pear(x - 1, y) and in_pear(x + 1, y) and in_pear(x, y - 1) and in_pear(x, y + 1))
            if edge:
                px(img, x, y, yellow[0])
            else:
                t = (x - x1) / w
                if y == 10 and 13 <= x <= 17:
                    # Warm candle-lit top melted crater of wax pear
                    c = orange[5] if x in (14, 15) else yellow[5]
                elif y == 11 and 13 <= x <= 16:
                    c = yellow[5] if x <= 15 else yellow[4]
                else:
                    if t < 0.28:
                        c = yellow[5] if (14 <= y <= 18 or y <= 12) else yellow[4]
                    elif t < 0.56:
                        c = yellow[4]
                    elif t < 0.78:
                        c = yellow[3]
                    else:
                        c = yellow[2] if y <= 18 else yellow[1]
                px(img, x, y, c)

    # Plump pear specular highlight crescent on upper-left belly & neck
    for hx, hy in [(13, 11), (12, 13), (11, 15), (10, 16), (10, 17), (11, 18)]:
        px(img, hx, hy, yellow[5])
    # Warm subsurface glow right under the flame
    px(img, 14, 10, orange[5])
    px(img, 15, 10, yellow[5])
    px(img, 16, 11, orange[4])

    # 4. One thick run of golden wax flowing down the front and reaching/overlapping the front brass rim
    # Runs from front pear belly (y=15) across saucer well (y=21..22) right onto front rim (y=23..26)
    run_rows = {
        15: [(14, yellow[4]), (15, yellow[5]), (16, yellow[3]), (17, yellow[2])],
        16: [(13, yellow[3]), (14, yellow[5]), (15, yellow[4]), (16, yellow[3]), (17, yellow[1])],
        17: [(13, yellow[2]), (14, yellow[5]), (15, yellow[4]), (16, yellow[3]), (17, yellow[1])],
        18: [(13, yellow[2]), (14, yellow[5]), (15, yellow[4]), (16, yellow[3]), (17, yellow[1])],
        19: [(13, yellow[1]), (14, yellow[5]), (15, yellow[4]), (16, yellow[3]), (17, yellow[2]), (18, yellow[1])],
        20: [(13, yellow[1]), (14, yellow[5]), (15, yellow[4]), (16, yellow[3]), (17, yellow[2]), (18, yellow[0])],
        21: [(13, yellow[0]), (14, yellow[5]), (15, yellow[4]), (16, yellow[3]), (17, yellow[2]), (18, yellow[0])],
        22: [(13, yellow[0]), (14, yellow[5]), (15, yellow[4]), (16, yellow[3]), (17, yellow[2]), (18, yellow[0])],
        23: [(12, yellow[0]), (13, yellow[4]), (14, yellow[5]), (15, yellow[4]), (16, yellow[3]), (17, yellow[2]), (18, yellow[0])],
        24: [(12, yellow[0]), (13, yellow[5]), (14, yellow[5]), (15, yellow[4]), (16, yellow[3]), (17, yellow[1]), (18, yellow[0])],
        25: [(13, yellow[0]), (14, yellow[4]), (15, yellow[3]), (16, yellow[2]), (17, yellow[0])],
        26: [(14, yellow[0]), (15, yellow[0]), (16, yellow[0])],
    }
    for y, cols in run_rows.items():
        for x, col in cols:
            px(img, x, y, col)

    # 5. Bent stem emerging from pear crown (x=13..16, y=6..9) + bright flame at the bent stem tip (x=9..14, y=1..7)
    # Bent stem arches out of pear top at (15..16, 8..9) and bends left to (13, 7)
    stem_pixels = [
        (15, 9, darkwood[2]), (16, 9, darkwood[0]),
        (15, 8, darkwood[4]), (16, 8, darkwood[0]),
        (14, 7, darkwood[4]), (15, 7, darkwood[2]), (16, 7, darkwood[0]),
        (14, 6, darkwood[0]), (15, 6, darkwood[0]),
        (13, 7, darkwood[2]),
    ]
    for sx, sy, sc in stem_pixels:
        px(img, sx, sy, sc)

    # Teardrop temple flame rising at the bent tip (12..13, 6..7) up to y=1
    flame_pixels = [
        (12, 1, red[2]),
        (11, 2, orange[1]), (12, 2, orange[4]), (13, 2, red[2]),
        (10, 3, orange[1]), (11, 3, orange[4]), (12, 3, yellow[5]), (13, 3, orange[3]), (14, 3, red[1]),
        (9, 4, orange[0]), (10, 4, orange[4]), (11, 4, yellow[5]), (12, 4, white[6]), (13, 4, orange[4]), (14, 4, orange[1]),
        (9, 5, orange[0]), (10, 5, orange[5]), (11, 5, white[6]), (12, 5, white[6]), (13, 5, yellow[5]), (14, 5, orange[1]),
        (10, 6, orange[0]), (11, 6, orange[4]), (12, 6, white[6]), (13, 6, orange[5]),
        (11, 7, orange[0]), (12, 7, orange[3]),
    ]
    for fx, fy, fc in flame_pixels:
        px(img, fx, fy, fc)

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-kneeling-bellfounder", (32, 48), draw_kneeling_bellfounder()),
        ("fa-temple-rice-paddle-basin", (32, 32), draw_rice_paddle_basin()),
        ("fa-temple-wax-pear-lamp", (32, 32), draw_wax_pear_lamp()),
    ]

    for sprite_id, expected_size, img in sprites:
        verify_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()