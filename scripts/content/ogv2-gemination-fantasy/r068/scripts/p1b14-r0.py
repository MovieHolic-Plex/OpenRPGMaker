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
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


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


def fill_rect(img, x1, y1, x2, y2, color):
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            px(img, x, y, color)


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x},{y})")


def draw_seamans_collar_chair():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    W = RAMP["white"]
    NV = RAMP["navy"]
    BL = RAMP["blue"]
    SH = RAMP["asphalt"]

    # Soft opaque contact shadow on floor
    hline(img, 5, 26, 27, SH[1])
    hline(img, 4, 27, 28, SH[1])
    hline(img, 6, 25, 28, SH[0])
    hline(img, 3, 28, 29, SH[1])
    hline(img, 5, 26, 29, SH[0])
    hline(img, 4, 8, 30, SH[1])
    hline(img, 23, 27, 30, SH[1])

    # Rear white plank legs peeking behind for 3/4 depth
    fill_rect(img, 8, 25, 10, 27, W[2])
    vline(img, 8, 25, 27, W[0])
    vline(img, 10, 25, 27, W[0])
    hline(img, 8, 10, 27, W[0])

    fill_rect(img, 21, 25, 23, 27, W[1])
    vline(img, 21, 25, 27, W[0])
    vline(img, 23, 25, 27, W[0])
    hline(img, 21, 23, 27, W[0])

    # White plank backrest outer stiles/posts flanking the navy collar
    # Left upright post
    fill_rect(img, 4, 4, 5, 13, W[5])
    vline(img, 3, 5, 13, W[0])
    px(img, 4, 3, W[0])
    px(img, 5, 3, W[0])
    px(img, 4, 4, W[6])
    vline(img, 4, 8, 12, W[4])
    # Right upright post
    fill_rect(img, 26, 4, 27, 13, W[3])
    vline(img, 28, 5, 13, W[0])
    px(img, 26, 3, W[0])
    px(img, 27, 3, W[0])
    vline(img, 27, 6, 12, W[2])

    # White vertical backrest planks visible at center base beneath collar V/hem
    fill_rect(img, 12, 10, 19, 13, W[4])
    vline(img, 14, 10, 13, W[1])
    vline(img, 17, 10, 13, W[1])
    vline(img, 13, 11, 13, W[5])
    vline(img, 15, 11, 13, W[5])
    vline(img, 18, 11, 13, W[3])

    # Square navy sailor collar forming the chair back (x=5..26, y=2..12)
    # Top thickness plane of the square collar back (y=2..4)
    hline(img, 6, 25, 2, NV[0])
    px(img, 5, 3, NV[0])
    px(img, 26, 3, NV[0])
    hline(img, 6, 16, 3, NV[4])
    hline(img, 17, 25, 3, NV[3])
    hline(img, 6, 15, 4, NV[5])
    hline(img, 16, 25, 4, NV[4])
    px(img, 5, 4, NV[0])
    px(img, 26, 4, NV[0])

    # Front face of square navy sailor collar back (y=5..12)
    for y in range(5, 13):
        px(img, 5, y, NV[0])
        px(img, 26, y, NV[0])
        for x in range(6, 26):
            if x + y < 22:
                c = NV[3]
            elif x + y < 29:
                c = NV[2]
            else:
                c = NV[1]
            px(img, x, y, c)

    # Classic crisp white sailor border stripe inset on the square collar back
    hline(img, 7, 17, 6, W[5])
    hline(img, 18, 24, 6, W[4])
    vline(img, 7, 6, 12, W[5])
    vline(img, 24, 6, 12, W[3])
    # Second thin inner stripe hint / sailor detail at top corners
    hline(img, 9, 14, 8, NV[4])
    hline(img, 17, 22, 8, NV[3])

    # Re-open center lower V-notch / lower backrest planks (x=13..18, y=11..13)
    hline(img, 13, 18, 10, NV[0])
    for y in range(11, 14):
        px(img, 13, y, W[4])
        px(img, 14, y, W[1])
        px(img, 15, y, W[5])
        px(img, 16, y, W[4])
        px(img, 17, y, W[1])
        px(img, 18, y, W[3])

    # Blue seat: 3/4 top plane (y=14..19) + front cushion thickness (y=20..21)
    hline(img, 6, 25, 13, BL[0])
    for y in range(14, 20):
        for x in range(6, 26):
            if y == 14:
                c = BL[2] if x > 18 else BL[3]
            elif y == 19:
                c = BL[5] if x < 19 else BL[4]
            else:
                if x < 14 and y > 16:
                    c = BL[5]
                elif x < 20:
                    c = BL[4]
                else:
                    c = BL[3]
            px(img, x, y, c)
    # Seat cushion front thickness face
    hline(img, 6, 17, 20, BL[3])
    hline(img, 18, 25, 20, BL[2])
    hline(img, 6, 15, 21, BL[2])
    hline(img, 16, 25, 21, BL[1])
    hline(img, 6, 25, 22, BL[0])

    # Two pointed navy collar ends folding forward from collar back over the blue seat
    # Left pointed collar end (x=7..13 folding at y=12..13 and tapering to point at y=19)
    vline(img, 12, 9, 12, NV[0])
    hline(img, 7, 11, 12, NV[3])
    px(img, 8, 12, W[5])
    # Fold crease highlight at y=13
    px(img, 6, 13, NV[0])
    hline(img, 7, 11, 13, NV[4])
    px(img, 8, 13, W[6])
    px(img, 11, 13, W[5])
    px(img, 12, 13, NV[0])

    # Left flap resting forward on the blue seat (y=14..19)
    left_rows = [
        (14, 7, 13),
        (15, 7, 13),
        (16, 8, 12),
        (17, 8, 12),
        (18, 9, 11),
        (19, 10, 10),
    ]
    for y, x1, x2 in left_rows:
        if x1 == x2:
            px(img, x1, y, NV[0])
        else:
            px(img, x1, y, NV[0])
            px(img, x2, y, NV[0])
            for x in range(x1 + 1, x2):
                px(img, x, y, NV[3] if x <= (x1 + x2) // 2 else NV[2])
    # White sailor V-stripe inside left pointed collar end
    px(img, 8, 14, W[5])
    px(img, 11, 14, W[5])
    px(img, 8, 15, W[5])
    px(img, 11, 15, W[4])
    px(img, 9, 16, W[5])
    px(img, 10, 16, W[4])
    px(img, 10, 17, W[5])
    # Soft cast shadow of left collar point on the blue seat
    px(img, 13, 16, BL[2])
    px(img, 13, 17, BL[2])
    px(img, 12, 18, BL[2])
    px(img, 11, 19, BL[1])
    px(img, 10, 20, BL[1])

    # Right pointed collar end (mirror on x=18..24, tapering to point at x=21, y=19)
    vline(img, 19, 9, 12, NV[0])
    hline(img, 20, 24, 12, NV[2])
    px(img, 23, 12, W[4])
    # Fold crease highlight at y=13
    px(img, 19, 13, NV[0])
    hline(img, 20, 24, 13, NV[3])
    px(img, 20, 13, W[4])
    px(img, 23, 13, W[4])
    px(img, 25, 13, NV[0])

    right_rows = [
        (14, 18, 24),
        (15, 18, 24),
        (16, 19, 23),
        (17, 19, 23),
        (18, 20, 22),
        (19, 21, 21),
    ]
    for y, x1, x2 in right_rows:
        if x1 == x2:
            px(img, x1, y, NV[0])
        else:
            px(img, x1, y, NV[0])
            px(img, x2, y, NV[0])
            for x in range(x1 + 1, x2):
                px(img, x, y, NV[2] if x <= (x1 + x2) // 2 else NV[1])
    # White sailor V-stripe inside right pointed collar end
    px(img, 20, 14, W[4])
    px(img, 23, 14, W[4])
    px(img, 20, 15, W[4])
    px(img, 23, 15, W[3])
    px(img, 21, 16, W[4])
    px(img, 22, 16, W[3])
    px(img, 21, 17, W[4])
    # Soft cast shadow of right collar point on the blue seat
    px(img, 24, 16, BL[2])
    px(img, 24, 17, BL[1])
    px(img, 23, 18, BL[1])
    px(img, 22, 19, BL[1])
    px(img, 21, 20, BL[1])

    # White plank side armrests (3/4 top plane y=13..16, front/side plank face y=17..21)
    # Left plank arm (x=3..6)
    hline(img, 3, 6, 13, W[0])
    for y in range(14, 17):
        px(img, 3, y, W[0])
        px(img, 4, y, W[6])
        px(img, 5, y, W[5])
        px(img, 6, y, W[0])
    hline(img, 4, 5, 17, W[6])
    px(img, 3, 17, W[0])
    px(img, 6, 17, W[0])
    for y in range(18, 22):
        px(img, 3, y, W[0])
        px(img, 4, y, W[5] if y != 19 else W[2])
        px(img, 5, y, W[4] if y != 19 else W[1])
        px(img, 6, y, W[0])

    # Right plank arm (x=25..28)
    hline(img, 25, 28, 13, W[0])
    for y in range(14, 17):
        px(img, 25, y, W[0])
        px(img, 26, y, W[5])
        px(img, 27, y, W[4])
        px(img, 28, y, W[0])
    hline(img, 26, 27, 17, W[4])
    px(img, 25, 17, W[0])
    px(img, 28, 17, W[0])
    for y in range(18, 22):
        px(img, 25, y, W[0])
        px(img, 26, y, W[3] if y != 19 else W[1])
        px(img, 27, y, W[2] if y != 19 else W[1])
        px(img, 28, y, W[0])

    # White plank front apron (x=7..24, y=23..25) with vertical plank joints and nails
    for x in range(7, 25):
        if x in (11, 16, 20):
            px(img, x, 23, W[1])
            px(img, x, 24, W[1])
        else:
            top_c = W[5] if x < 16 else W[4]
            bot_c = W[4] if x < 16 else W[3]
            if x in (8, 12, 17):
                top_c = W[6]
            px(img, x, 23, top_c)
            px(img, x, 24, bot_c)
    hline(img, 7, 24, 25, W[0])

    # Sturdy front white plank legs (left x=4..7, right x=24..27, y=22..29)
    for y in range(22, 29):
        px(img, 4, y, W[0])
        px(img, 5, y, W[6] if y < 26 else W[5])
        px(img, 6, y, W[4] if y < 26 else W[3])
        px(img, 7, y, W[0] if y >= 25 else W[2])
    hline(img, 4, 7, 29, W[0])
    px(img, 5, 23, W[2])  # plank nail detail

    for y in range(22, 29):
        px(img, 24, y, W[0] if y >= 25 else W[2])
        px(img, 25, y, W[4] if y < 26 else W[3])
        px(img, 26, y, W[2] if y < 26 else W[1])
        px(img, 27, y, W[0])
    hline(img, 24, 27, 29, W[0])
    px(img, 26, 23, W[1])  # plank nail detail

    return img


def draw_beached_cork_paddleboard():
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    YL = RAMP["yellow"]
    FW = RAMP["floorwood"]
    BL = RAMP["blue"]
    SL = RAMP["soil"]

    # Soft opaque contact shadow on the sand directly beneath the thick board
    hline(img, 5, 45, 14, SL[1])
    hline(img, 8, 43, 14, SL[0])
    px(img, 4, 13, SL[1])
    px(img, 5, 13, SL[1])
    px(img, 45, 13, SL[0])
    px(img, 46, 13, SL[1])

    # Thick ochre cork front rail / thickness face (y=10..13)
    # Rounded nose on left (x=2..9), straight/gently curved mid, squared tail on right (x=43..45)
    rail_spans = {
        10: (3, 45),
        11: (3, 45),
        12: (5, 45),
        13: (8, 44),
    }
    for y, (x1, x2) in rail_spans.items():
        for x in range(x1, x2 + 1):
            if y == 13 or x == x1 or x == 45:
                px(img, x, y, YL[0])
            elif y == 12 and x in (5, 6, 7):
                px(img, x, y, YL[0] if x == 5 else YL[1])
            elif x >= 43:
                # Squared tail right-hand corner shaded darker for boxy 3D corner
                px(img, x, y, FW[1] if y == 12 else YL[1])
            else:
                if y == 10:
                    c = YL[3] if x < 18 else YL[2]
                elif y == 11:
                    c = YL[2] if x < 30 else FW[3]
                else:
                    c = YL[1] if x < 34 else FW[2]
                px(img, x, y, c)

    # Belly-up top plane (y=4..9): rounded nose on left (x=2..9), squared tail on right (x=45)
    top_spans = {
        4: (9, 44),
        5: (6, 45),
        6: (4, 45),
        7: (2, 45),
        8: (2, 45),
        9: (4, 45),
    }
    for y, (x1, x2) in top_spans.items():
        for x in range(x1, x2 + 1):
            is_left_outline = (
                (y == 4)
                or (y == 5 and x in (6, 7, 8))
                or (y == 6 and x in (4, 5))
                or (y in (7, 8) and x in (2, 3) and not (x == 3 and y in (7, 8)))
                or (y == 9 and x == 4)
            )
            if x == 2 and y in (7, 8):
                is_left_outline = True
            if is_left_outline or x == 45:
                px(img, x, y, YL[0])
            elif x == 44:
                # Crisp squared tail bevel
                px(img, x, y, YL[2] if y < 8 else YL[1])
            else:
                if y == 5:
                    c = YL[5] if x < 24 else YL[4]
                elif y == 6:
                    c = YL[5] if x < 11 else YL[4]
                elif y == 7:
                    # Longitudinal belly center stringer line
                    c = FW[3] if x % 5 != 0 else YL[2]
                elif y == 8:
                    c = YL[4] if x < 20 else YL[3]
                else:  # y == 9 front-top bevel ridge separating belly plane from front rail
                    c = YL[5] if x < 18 else (YL[4] if x < 36 else YL[3])
                px(img, x, y, c)

    # Porous cork texture speckles on belly and thick front rail (seeded & crisp)
    rng = random.Random(107)
    for _ in range(28):
        tx = rng.randint(6, 42)
        ty = rng.choice([5, 6, 8, 9])
        if ty == 5 and tx < 9:
            continue
        px(img, tx, ty, FW[4] if (tx + ty) % 2 == 0 else YL[3])
    for _ in range(20):
        tx = rng.randint(7, 42)
        ty = rng.choice([10, 11, 12])
        if ty == 12 and tx < 8:
            continue
        px(img, tx, ty, FW[2] if ty == 12 else (FW[3] if tx % 2 == 0 else YL[2]))
    # Nose top-left specular gleam
    px(img, 4, 7, YL[5])
    px(img, 5, 6, YL[5])
    px(img, 7, 5, YL[5])

    # Cast shadow from the steering fin onto the right-rear belly surface
    hline(img, 35, 42, 8, YL[2])
    hline(img, 37, 43, 8, FW[3])
    px(img, 42, 7, FW[2])
    px(img, 41, 9, YL[2])

    # One broad blue steering fin sticking up near the squared tail (x=33..41, y=1..7)
    # Fin box base mounted in centerline at y=7
    hline(img, 32, 41, 7, BL[0])
    hline(img, 34, 39, 7, BL[1])

    # Broad swept-back steering fin body (9px wide base, 7px tall)
    hline(img, 37, 40, 1, BL[0])

    px(img, 35, 2, BL[0])
    px(img, 36, 2, BL[5])
    px(img, 37, 2, BL[4])
    px(img, 38, 2, BL[4])
    px(img, 39, 2, BL[3])
    px(img, 40, 2, BL[2])
    px(img, 41, 2, BL[0])

    px(img, 34, 3, BL[0])
    px(img, 35, 3, BL[5])
    px(img, 36, 3, BL[4])
    px(img, 37, 3, BL[4])
    px(img, 38, 3, BL[3])
    px(img, 39, 3, BL[3])
    px(img, 40, 3, BL[2])
    px(img, 41, 3, BL[0])

    px(img, 33, 4, BL[0])
    px(img, 34, 4, BL[5])
    px(img, 35, 4, BL[4])
    px(img, 36, 4, BL[4])
    px(img, 37, 4, BL[3])
    px(img, 38, 4, BL[3])
    px(img, 39, 4, BL[2])
    px(img, 40, 4, BL[2])
    px(img, 41, 4, BL[0])

    px(img, 33, 5, BL[0])
    px(img, 34, 5, BL[4])
    px(img, 35, 5, BL[3])
    px(img, 36, 5, BL[3])
    px(img, 37, 5, BL[3])
    px(img, 38, 5, BL[2])
    px(img, 39, 5, BL[2])
    px(img, 40, 5, BL[1])
    px(img, 41, 5, BL[0])

    px(img, 33, 6, BL[0])
    px(img, 34, 6, BL[4])
    px(img, 35, 6, BL[3])
    px(img, 36, 6, BL[2])
    px(img, 37, 6, BL[2])
    px(img, 38, 6, BL[2])
    px(img, 39, 6, BL[1])
    px(img, 40, 6, BL[1])
    px(img, 41, 6, BL[0])

    return img


def draw_harbor_cargo_sling_chair():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    CR = RAMP["cream"]
    YL = RAMP["yellow"]
    BL = RAMP["blue"]
    ST = RAMP["steel"]
    SH = RAMP["asphalt"]

    # Soft opaque contact shadow on floor under folding legs and crossed sling
    hline(img, 6, 25, 27, SH[1])
    hline(img, 4, 27, 28, SH[1])
    hline(img, 6, 25, 28, SH[0])
    hline(img, 3, 28, 29, SH[1])
    hline(img, 5, 26, 29, SH[0])
    hline(img, 4, 7, 30, SH[1])
    hline(img, 24, 27, 30, SH[1])

    # Lower blue folding frame stretcher bar in rear (y=24..25)
    hline(img, 9, 22, 24, BL[0])
    hline(img, 9, 22, 25, BL[1])
    hline(img, 9, 22, 26, BL[0])

    # Rear diagonals of blue scissor-folding legs (left x=5..10, right x=21..26)
    for step, y in enumerate(range(16, 28)):
        # Left rear leg slanting down-right from front-top (5) to rear-foot (9)
        lx = 5 + (step * 4) // 11
        px(img, lx - 1, y, BL[0])
        px(img, lx, y, BL[2])
        px(img, lx + 1, y, BL[1])
        px(img, lx + 2, y, BL[0])
        # Right rear leg slanting down-left from front-top (26) to rear-foot (22)
        rx = 26 - (step * 4) // 11
        px(img, rx - 2, y, BL[0])
        px(img, rx - 1, y, BL[2])
        px(img, rx, y, BL[1])
        px(img, rx + 1, y, BL[0])
    hline(img, 8, 11, 27, BL[0])
    hline(img, 20, 23, 27, BL[0])

    # Two broad ochre cargo straps crossing in a bold X beneath the square canvas seat (y=16..25)
    # Strap B (background diagonal '/' from top-right (20..23, 16) to bottom-left (8..11, 25))
    for y in range(16, 26):
        t = y - 16
        cx = int(round(21.2 - t * 1.25))
        x1, x2 = cx - 2, cx + 2
        px(img, x1, y, YL[0])
        px(img, x2, y, YL[0])
        for x in range(x1 + 1, x2):
            if y <= 17:
                c = YL[1]
            elif 19 <= y <= 22:
                c = YL[2]
            else:
                c = YL[3] if x == x1 + 1 else YL[2]
            px(img, x, y, c)

    # Strap A (foreground diagonal '\' from top-left (8..11, 16) to bottom-right (20..23, 25))
    for y in range(16, 26):
        t = y - 16
        cx = int(round(9.8 + t * 1.25))
        x1, x2 = cx - 2, cx + 2
        px(img, x1, y, YL[0])
        px(img, x2, y, YL[0])
        for x in range(x1 + 1, x2):
            if y == 16:
                c = YL[2] if x == x1 + 1 else YL[1]
            elif y == 17:
                c = YL[3] if x == x1 + 1 else YL[2]
            else:
                if x == x1 + 1:
                    c = YL[5] if y in (19, 20) else YL[4]
                elif x == x1 + 2:
                    c = YL[3] if y % 2 == 0 else YL[4]
                else:
                    c = YL[2]
            px(img, x, y, c)

    # Front diagonals of blue scissor-folding legs (left x=4..9, right x=22..27, y=16..29)
    for step, y in enumerate(range(16, 29)):
        # Left front leg slanting down-left from rear-side (8) to front-left foot (5)
        lx = 8 - (step * 3) // 12
        px(img, lx - 1, y, BL[0])
        px(img, lx, y, BL[4] if y > 17 else BL[2])
        px(img, lx + 1, y, BL[3] if y > 17 else BL[1])
        px(img, lx + 2, y, BL[0])

        # Right front leg slanting down-right from rear-side (23) to front-right foot (26)
        rx = 23 + (step * 3) // 12
        px(img, rx - 2, y, BL[0])
        px(img, rx - 1, y, BL[3] if y > 17 else BL[2])
        px(img, rx, y, BL[2] if y > 17 else BL[1])
        px(img, rx + 1, y, BL[0])

    hline(img, 4, 7, 29, BL[0])
    hline(img, 24, 27, 29, BL[0])

    # Steel scissor-hinge rivets on left and right folding X-legs
    px(img, 7, 22, ST[5])
    px(img, 24, 22, ST[4])

    # Ochre cargo strap anchor cuffs wrapping the lower blue frame rails
    fill_rect(img, 7, 24, 9, 25, YL[3])
    hline(img, 7, 9, 23, YL[0])
    hline(img, 7, 9, 26, YL[0])
    px(img, 9, 25, YL[2])

    fill_rect(img, 22, 24, 24, 25, YL[2])
    hline(img, 22, 24, 23, YL[0])
    hline(img, 22, 24, 26, YL[0])
    px(img, 22, 24, YL[3])

    # Blue folding frame upper side rails (left x=5..7, right x=24..26, y=5..15)
    for y in range(5, 16):
        px(img, 5, y, BL[0])
        px(img, 6, y, BL[4])
        px(img, 7, y, BL[0])

        px(img, 24, y, BL[0])
        px(img, 25, y, BL[3])
        px(img, 26, y, BL[0])

    # Ends of the blue folding frame projecting like short handles on either side
    def draw_handle_left(x1, x2, y_top):
        hline(img, x1 + 1, x2, y_top, BL[0])
        hline(img, x1 + 1, x2, y_top + 3, BL[0])
        px(img, x1, y_top + 1, BL[0])
        px(img, x1, y_top + 2, BL[0])
        for x in range(x1 + 1, x2 + 1):
            px(img, x, y_top + 1, BL[5] if x <= x1 + 2 else BL[4])
            px(img, x, y_top + 2, BL[3] if x <= x1 + 2 else BL[2])

    def draw_handle_right(x1, x2, y_top):
        hline(img, x1, x2 - 1, y_top, BL[0])
        hline(img, x1, x2 - 1, y_top + 3, BL[0])
        px(img, x2, y_top + 1, BL[0])
        px(img, x2, y_top + 2, BL[0])
        for x in range(x1, x2):
            px(img, x, y_top + 1, BL[4] if x < x2 - 1 else BL[3])
            px(img, x, y_top + 2, BL[2] if x < x2 - 1 else BL[1])

    # Rear pair and front pair of short projecting blue frame handles
    draw_handle_left(2, 6, 5)
    draw_handle_left(1, 6, 12)
    draw_handle_right(25, 29, 5)
    draw_handle_right(25, 30, 12)

    # Square canvas seat (3/4 top plane x=7..24, y=4..14 + front rolled hem y=15..16)
    hline(img, 7, 24, 4, CR[0])
    for y in range(5, 15):
        px(img, 7, y, CR[0])
        px(img, 24, y, CR[0])
        for x in range(8, 24):
            # Outer reinforced canvas border (1-2px wide)
            if y == 5:
                c = CR[6] if x < 18 else CR[5]
            elif y == 14:
                c = CR[6] if x < 17 else CR[5]
            elif x == 8:
                c = CR[6] if y < 12 else CR[5]
            elif x == 23:
                c = CR[4] if y < 10 else CR[3]
            else:
                # Gently slung concave canvas bowl shading (top-left inner slope darker, lower-right bowl lit)
                dx = (x - 15.5) / 7.0
                dy = (y - 9.5) / 4.5
                r2 = dx * dx + dy * dy
                if r2 > 0.85:
                    c = CR[5] if x + y < 28 else CR[4]
                else:
                    slope = dx * 0.45 + dy * 0.55
                    if slope < -0.22:
                        c = CR[3]
                    elif slope < 0.12:
                        c = CR[4]
                    elif slope < 0.42:
                        c = CR[5]
                    else:
                        c = CR[6]
            px(img, x, y, c)

    # Stitched canvas seam line inset around the square seat & corner metal grommets
    for x in range(10, 22, 2):
        px(img, x, 6, CR[2])
        px(img, x, 13, CR[3])
    for y in range(7, 13, 2):
        px(img, 9, y, CR[2])
        px(img, 22, y, CR[2])
    for gx, gy in ((8, 5), (23, 5), (8, 13), (23, 13)):
        px(img, gx, gy, ST[3])

    # Front canvas edge thickness & bottom outline above the crossed ochre cargo straps
    px(img, 7, 15, CR[0])
    px(img, 24, 15, CR[0])
    hline(img, 8, 15, 15, CR[3])
    hline(img, 16, 23, 15, CR[2])
    # Subtle hint of ochre strap loops tucked at the bottom seam corners
    hline(img, 9, 11, 15, CR[1])
    hline(img, 20, 22, 15, CR[1])
    hline(img, 7, 24, 16, CR[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-seamans-collar-chair", (32, 32), draw_seamans_collar_chair),
        ("fa-beached-cork-paddleboard", (48, 16), draw_beached_cork_paddleboard),
        ("fa-harbor-cargo-sling-chair", (32, 32), draw_harbor_cargo_sling_chair),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()