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
VALID_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}
TRANSPARENT = (0, 0, 0, 0)


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def verify_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
        if a == 255 and (r, g, b) not in VALID_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: invalid palette RGB {(r, g, b)} at ({x},{y})")


def draw_windup_walking_trunk():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    T = PAL["teal"]
    Y = PAL["yellow"]
    W = PAL["wood"]
    A = PAL["asphalt"]
    P = PAL["pavement"]

    # 1. Soft opaque contact shadow under boots and trunk base
    hline(img, 4, 23, 28, P[0])
    hline(img, 3, 24, 29, P[0])
    hline(img, 4, 12, 29, A[0])
    hline(img, 15, 23, 29, A[0])
    hline(img, 4, 11, 30, A[0])
    hline(img, 16, 23, 30, A[0])
    px(img, 3, 30, P[0])
    px(img, 12, 30, P[0])
    px(img, 15, 30, P[0])
    px(img, 24, 30, P[0])

    # 2. Two broad brass boots (left x=4..12, right x=15..23, y=23..29)
    # Left boot ankle & broad rounded toe pointing forward-left
    for y in (23, 24):
        row_cols = [Y[0], Y[3], Y[4], Y[3], Y[2], Y[1], Y[0]]
        for i, c in enumerate(row_cols):
            px(img, 6 + i, y, c)
    left_toe = {
        25: (5, [Y[0], Y[4], Y[5], Y[4], Y[3], Y[2], Y[1], Y[0]]),
        26: (4, [Y[0], Y[4], Y[5], Y[5], Y[4], Y[3], Y[2], Y[1], Y[0]]),
        27: (4, [Y[0], Y[3], Y[4], Y[4], Y[3], Y[2], Y[2], Y[1], Y[0]]),
        28: (4, [Y[0], Y[2], Y[2], Y[2], Y[1], Y[1], Y[1], Y[0], Y[0]]),
        29: (5, [Y[0], Y[0], Y[0], Y[0], Y[0], Y[0], Y[0]]),
    }
    for y, (x_start, cols) in left_toe.items():
        for i, c in enumerate(cols):
            px(img, x_start + i, y, c)
    px(img, 10, 24, Y[4])  # ankle rivet

    # Right boot ankle & broad rounded toe pointing forward-right
    for y in (23, 24):
        row_cols = [Y[0], Y[3], Y[4], Y[3], Y[2], Y[1], Y[0]]
        for i, c in enumerate(row_cols):
            px(img, 15 + i, y, c)
    right_toe = {
        25: (15, [Y[0], Y[3], Y[4], Y[4], Y[3], Y[2], Y[1], Y[0]]),
        26: (15, [Y[0], Y[3], Y[4], Y[5], Y[4], Y[3], Y[2], Y[1], Y[0]]),
        27: (15, [Y[0], Y[2], Y[3], Y[4], Y[3], Y[2], Y[1], Y[1], Y[0]]),
        28: (15, [Y[0], Y[1], Y[2], Y[2], Y[2], Y[1], Y[1], Y[0], Y[0]]),
        29: (16, [Y[0], Y[0], Y[0], Y[0], Y[0], Y[0], Y[0]]),
    }
    for y, (x_start, cols) in right_toe.items():
        for i, c in enumerate(cols):
            px(img, x_start + i, y, c)
    px(img, 17, 24, Y[4])  # ankle rivet

    # 3. Butterfly-shaped brass winding key projecting sideways on right (x=24..30, y=10..22)
    # Mounting collar at x=24
    vline(img, 24, 14, 18, Y[0])
    px(img, 24, 15, Y[3])
    px(img, 24, 16, Y[2])
    px(img, 24, 17, Y[1])

    key_rows = {
        10: (27, [Y[0], Y[0], Y[0]]),
        11: (26, [Y[0], Y[5], Y[4], Y[3], Y[0]]),
        12: (26, [Y[0], Y[4], None, Y[3], Y[0]]),
        13: (26, [Y[0], Y[4], None, Y[2], Y[0]]),
        14: (26, [Y[0], Y[3], Y[3], Y[2], Y[0]]),
        15: (25, [Y[0], Y[4], Y[3], Y[2], Y[0]]),
        16: (25, [Y[4], Y[5], Y[4], Y[0]]),
        17: (25, [Y[0], Y[2], Y[3], Y[1], Y[0]]),
        18: (26, [Y[0], Y[4], Y[3], Y[2], Y[0]]),
        19: (26, [Y[0], Y[3], None, Y[2], Y[0]]),
        20: (26, [Y[0], Y[3], None, Y[1], Y[0]]),
        21: (26, [Y[0], Y[2], Y[2], Y[1], Y[0]]),
        22: (27, [Y[0], Y[0], Y[0]]),
    }
    for y, (x_start, cols) in key_rows.items():
        for i, c in enumerate(cols):
            if c is not None:
                px(img, x_start + i, y, c)

    # 4. Domed teal lid (3/4 top-down barrel dome, y=2..12, x=3..24)
    hline(img, 6, 21, 2, T[0])
    # y=3
    hline(img, 4, 23, 3, T[0])
    for x in range(6, 22):
        if x == 6:
            c = T[3]
        elif x <= 14:
            c = T[4]
        elif x <= 18:
            c = T[3]
        else:
            c = T[2]
        px(img, x, 3, c)

    # y=4..11 domed top surface rolling forward into front brow
    for y in range(4, 12):
        px(img, 3, y, T[0])
        px(img, 24, y, T[0])
        for x in range(4, 24):
            if y in (4, 5):
                if 6 <= x <= 12:
                    c = T[5]
                elif x <= 17:
                    c = T[4]
                elif x <= 21:
                    c = T[3]
                else:
                    c = T[2]
            elif y in (6, 7):
                if x <= 13:
                    c = T[4]
                elif x <= 19:
                    c = T[3]
                elif x <= 22:
                    c = T[2]
                else:
                    c = T[1]
            elif y in (8, 9):
                if x <= 14:
                    c = T[3]
                elif x <= 20:
                    c = T[2]
                else:
                    c = T[1]
            else:
                if x <= 11:
                    c = T[3]
                elif x <= 18:
                    c = T[2]
                else:
                    c = T[1]
            px(img, x, y, c)

    # Subtle highlight bevel above lid seam
    hline(img, 4, 11, 11, T[4])
    # Lid overhang seam at y=12
    hline(img, 3, 24, 12, T[0])

    # 5. Squat teal trunk front box (y=13..23, x=3..24)
    for y in range(13, 23):
        px(img, 3, y, T[0])
        px(img, 24, y, T[0])
        for x in range(4, 24):
            if y == 13:
                c = T[1]
            elif y == 22:
                c = T[1] if x <= 18 else T[0]
            else:
                if x == 4 and y <= 20:
                    c = T[4]
                elif x <= 13:
                    c = T[3]
                elif x <= 19:
                    c = T[2]
                else:
                    c = T[1]
            px(img, x, y, c)

    # Recessed horizontal trunk molding line for texture
    hline(img, 5, 13, 18, T[2])
    hline(img, 14, 22, 18, T[1])
    hline(img, 5, 11, 19, T[4])
    hline(img, 3, 24, 23, T[0])

    # 6. Two brown leather straps wrapping over domed lid and down front face
    # Left strap (curves slightly inward at top of dome y=2..3 -> x=7..9, then x=6..9 for y=4..23)
    hline(img, 7, 9, 2, W[0])
    px(img, 7, 3, W[0])
    px(img, 8, 3, W[5])
    px(img, 9, 3, W[4])
    px(img, 10, 3, W[0])

    # Right strap (curves inward at top of dome y=2..3 -> x=18..20, then x=18..21 for y=4..23)
    hline(img, 18, 20, 2, W[0])
    px(img, 17, 3, W[0])
    px(img, 18, 3, W[4])
    px(img, 19, 3, W[3])
    px(img, 20, 3, W[0])

    for y in range(4, 24):
        # Left strap x=6..9
        px(img, 6, y, W[0])
        px(img, 9, y, W[0])
        # Right strap x=18..21
        px(img, 18, y, W[0])
        px(img, 21, y, W[0])
        if y == 23:
            px(img, 7, y, W[0])
            px(img, 8, y, W[0])
            px(img, 19, y, W[0])
            px(img, 20, y, W[0])
        elif y == 12:
            px(img, 7, y, W[1])
            px(img, 8, y, W[0])
            px(img, 19, y, W[1])
            px(img, 20, y, W[0])
        elif y == 13:
            px(img, 7, y, W[2])
            px(img, 8, y, W[1])
            px(img, 19, y, W[2])
            px(img, 20, y, W[1])
        elif y <= 6:
            px(img, 7, y, W[6])
            px(img, 8, y, W[5])
            px(img, 19, y, W[5])
            px(img, 20, y, W[4])
        elif y <= 11:
            px(img, 7, y, W[5])
            px(img, 8, y, W[4])
            px(img, 19, y, W[4])
            px(img, 20, y, W[3])
        elif y <= 20:
            px(img, 7, y, W[4])
            px(img, 8, y, W[3])
            px(img, 19, y, W[3])
            px(img, 20, y, W[2])
        else:
            px(img, 7, y, W[3])
            px(img, 8, y, W[2])
            px(img, 19, y, W[2])
            px(img, 20, y, W[1])

    # Brass buckles on leather straps (y=16..18)
    for bx, bright in ((6, True), (18, False)):
        c_hi = Y[5] if bright else Y[4]
        c_mid = Y[4] if bright else Y[3]
        c_lo = Y[2] if bright else Y[1]
        px(img, bx, 16, Y[0])
        px(img, bx + 1, 16, c_hi)
        px(img, bx + 2, 16, c_mid)
        px(img, bx + 3, 16, Y[0])
        px(img, bx, 17, c_mid)
        px(img, bx + 1, 17, W[2])
        px(img, bx + 2, 17, c_mid)
        px(img, bx + 3, 17, Y[0])
        px(img, bx, 18, Y[0])
        px(img, bx + 1, 18, Y[3] if bright else Y[2])
        px(img, bx + 2, 18, c_lo)
        px(img, bx + 3, 18, Y[0])

    # 7. Brass corner brackets and central brass lock hasp
    # Lid corners (y=11..12)
    for x, c in ((3, Y[0]), (4, Y[4]), (5, Y[0]), (22, Y[0]), (23, Y[3]), (24, Y[0])):
        px(img, x, 11, c)
    for x, c in ((3, Y[0]), (4, Y[3]), (5, Y[0]), (22, Y[0]), (23, Y[2]), (24, Y[0])):
        px(img, x, 12, c)
    # Base corners (y=21..23)
    for x, c in ((3, Y[0]), (4, Y[4]), (5, Y[0]), (22, Y[0]), (23, Y[3]), (24, Y[0])):
        px(img, x, 21, c)
    for x, c in ((3, Y[0]), (4, Y[3]), (5, Y[2]), (22, Y[2]), (23, Y[2]), (24, Y[0])):
        px(img, x, 22, c)
    hline(img, 3, 5, 23, Y[0])
    hline(img, 22, 24, 23, Y[0])

    # Central brass lock plate straddling lid seam (x=11..16, y=11..16)
    lock_rows = {
        11: (12, [Y[0], Y[4], Y[3], Y[0]]),
        12: (11, [Y[0], Y[5], Y[4], Y[3], Y[2], Y[0]]),
        13: (11, [Y[0], Y[4], Y[5], Y[4], Y[2], Y[0]]),
        14: (11, [Y[0], Y[3], Y[0], Y[3], Y[2], Y[0]]),
        15: (12, [Y[0], Y[0], Y[2], Y[0]]),
        16: (12, [Y[0], Y[0], Y[0], Y[0]]),
    }
    for y, (x_start, cols) in lock_rows.items():
        for i, c in enumerate(cols):
            px(img, x_start + i, y, c)

    return img


def draw_magicians_folding_top_hat():
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    K = PAL["kuro"]
    R = PAL["red"]
    A = PAL["asphalt"]
    P = PAL["pavement"]

    # 1. Soft contact shadow under brim (y=14..15)
    hline(img, 3, 28, 14, P[0])
    hline(img, 5, 26, 15, P[0])
    hline(img, 8, 23, 15, A[0])

    # 2. Broad upturned black silk brim sitting brim-down (x=1..30, y=8..14)
    # Upturned outer brim tips at y=8
    hline(img, 2, 4, 8, K[0])
    hline(img, 27, 29, 8, K[0])

    # y=9 brim wings
    left_brim_9 = [K[0], K[5], K[4], K[3], K[3], K[2], K[1]]
    for i, c in enumerate(left_brim_9):
        px(img, 1 + i, 9, c)
    right_brim_9 = [K[1], K[2], K[2], K[3], K[3], K[4], K[0]]
    for i, c in enumerate(right_brim_9):
        px(img, 24 + i, 9, c)

    # y=10 brim wings
    left_brim_10 = [K[0], K[4], K[4], K[3], K[3], K[2], K[1]]
    for i, c in enumerate(left_brim_10):
        px(img, 1 + i, 10, c)
    right_brim_10 = [K[1], K[2], K[2], K[2], K[3], K[3], K[0]]
    for i, c in enumerate(right_brim_10):
        px(img, 24 + i, 10, c)

    # y=11 brim wings
    for i, c in enumerate([K[0], K[4], K[4], K[3], K[2]]):
        px(img, 1 + i, 11, c)
    for i, c in enumerate([K[2], K[2], K[2], K[3], K[0]]):
        px(img, 26 + i, 11, c)

    # y=12 brim sweep
    for i, c in enumerate([K[0], K[4], K[3], K[3]]):
        px(img, 2 + i, 12, c)
    for i, c in enumerate([K[2], K[2], K[2], K[0]]):
        px(img, 26 + i, 12, c)

    # y=13 continuous front brim plane
    px(img, 3, 13, K[0])
    px(img, 28, 13, K[0])
    for x in range(4, 28):
        if x <= 7:
            c = K[4]
        elif x <= 12:
            c = K[5]
        elif x <= 16:
            c = K[4]
        elif x <= 20:
            c = K[3]
        elif x <= 24:
            c = K[2]
        else:
            c = K[1]
        px(img, x, 13, c)

    # y=14 front brim lip thickness
    px(img, 5, 14, K[0])
    px(img, 6, 14, K[0])
    for x in range(7, 14):
        px(img, x, 14, K[2])
    for x in range(14, 21):
        px(img, x, 14, K[1])
    for x in range(21, 27):
        px(img, x, 14, K[0])

    # 3. Visible 3/4 top-down flat oval crown top plane (y=0..3, x=7..24)
    hline(img, 10, 21, 0, K[0])
    # y=1
    px(img, 8, 1, K[0])
    px(img, 9, 1, K[0])
    px(img, 22, 1, K[0])
    px(img, 23, 1, K[0])
    for x in range(10, 22):
        c = K[4] if x <= 13 else (K[3] if x <= 18 else K[2])
        px(img, x, 1, c)

    # y=2
    px(img, 7, 2, K[0])
    px(img, 24, 2, K[0])
    for x in range(8, 24):
        if 10 <= x <= 12:
            c = K[5]
        elif x <= 15:
            c = K[4]
        elif x <= 20:
            c = K[3]
        else:
            c = K[2]
        px(img, x, 2, c)

    # y=3 inner top crown oval
    px(img, 7, 3, K[0])
    px(img, 24, 3, K[0])
    for x in range(8, 24):
        if 9 <= x <= 12:
            c = K[4]
        elif x <= 17:
            c = K[3]
        elif x <= 21:
            c = K[2]
        else:
            c = K[1]
        px(img, x, 3, c)

    # 4. Three broad accordion folds + scarlet band pinched between lowest two
    def draw_silk_fold(y_top, y_bot, is_bottom=False):
        px(img, 6, y_top, K[0])
        px(img, 25, y_top, K[0])
        for x in range(7, 25):
            if 9 <= x <= 10:
                c = K[6] if not is_bottom else K[5]
            elif 11 <= x <= 12:
                c = K[5]
            elif x <= 8 or x <= 15:
                c = K[4]
            elif x <= 20:
                c = K[3]
            else:
                c = K[2]
            px(img, x, y_top, c)

        px(img, 6, y_bot, K[0])
        px(img, 25, y_bot, K[0])
        for x in range(7, 25):
            if 9 <= x <= 12:
                c = K[3]
            elif x <= 18:
                c = K[2]
            elif x <= 23:
                c = K[1]
            else:
                c = K[0] if is_bottom else K[1]
            px(img, x, y_bot, c)

    # Fold 1 (upper accordion fold, y=4..5, x=6..25)
    draw_silk_fold(4, 5, is_bottom=False)

    # Pinch crease 1 (y=6, pinched inward to x=8..23)
    px(img, 8, 6, K[0])
    px(img, 23, 6, K[0])
    for x in range(9, 23):
        if 10 <= x <= 11:
            c = K[2]
        elif x <= 19:
            c = K[1]
        else:
            c = K[0]
        px(img, x, 6, c)

    # Fold 2 (middle accordion fold, y=7..8, x=6..25)
    draw_silk_fold(7, 8, is_bottom=False)

    # Scarlet ribbon band pinched between Fold 2 and Fold 3 (y=9..10, x=8..23)
    px(img, 8, 9, R[0])
    px(img, 23, 9, R[0])
    for x in range(9, 23):
        if x in (10, 12):
            c = R[4]
        elif x == 11:
            c = R[2]
        elif x == 9 or x <= 16:
            c = R[3]
        elif x <= 20:
            c = R[2]
        else:
            c = R[1]
        px(img, x, 9, c)

    px(img, 8, 10, R[0])
    px(img, 23, 10, R[0])
    for x in range(9, 23):
        if x in (10, 12):
            c = R[5]
        elif x == 11:
            c = R[3]
        elif x == 9 or x <= 16:
            c = R[4]
        elif x <= 19:
            c = R[3]
        elif x <= 21:
            c = R[2]
        else:
            c = R[1]
        px(img, x, 10, c)

    # Fold 3 (lowest accordion fold, y=11..12, x=6..25)
    draw_silk_fold(11, 12, is_bottom=True)

    return img


def draw_thundercloud_bass_drum():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    N = PAL["navy"]
    B = PAL["blue"]
    S = PAL["steel"]
    CW = PAL["coolwhite"]
    CR = PAL["cream"]
    WH = PAL["white"]
    Y = PAL["yellow"]
    A = PAL["asphalt"]
    P = PAL["pavement"]

    # 1. Ground contact shadow under drum & lightning-bolt feet (y=28..30)
    hline(img, 4, 27, 28, P[0])
    hline(img, 3, 28, 29, P[0])
    hline(img, 6, 25, 29, A[0])
    hline(img, 3, 28, 30, P[0])
    hline(img, 5, 26, 30, A[0])
    hline(img, 9, 22, 31, P[0])

    # 2. Midnight-blue cylindrical drum body resting sideways (x=5..26, y=2..21)
    cx_body = 15.5
    for y in range(2, 22):
        for x in range(5, 27):
            # Upper arch above y=10, cylindrical sidewalls y=10..21
            if y < 10:
                dx = (x - cx_body) / 10.6
                dy = (y - 10.0) / 8.2
                d = math.hypot(dx, dy)
                if d > 1.0:
                    continue
                is_edge = d >= 0.88 or x in (5, 26)
            else:
                if y > 18 and (x in (5, 26)):
                    continue
                is_edge = x in (5, 26)

            if is_edge:
                px(img, x, y, N[0])
            else:
                if 7 <= x <= 10 and y <= 13:
                    c = N[5]
                elif 6 <= x <= 12:
                    c = N[4] if (x + y) % 3 != 0 else B[3]
                elif x <= 17:
                    c = N[3]
                elif x <= 21:
                    c = N[2]
                else:
                    c = N[1]
                px(img, x, y, c)

    # Silver tension rods running along exposed midnight-blue drum shoulders
    for rx, cols in ((7, (S[3], S[5])), (10, (S[4], S[6])), (21, (S[3], S[4])), (24, (S[2], S[3]))):
        for ry in range(7, 15):
            px(img, rx, ry, cols[1] if ry % 2 == 0 else cols[0])

    # 3. Two zig-zag lightning-bolt feet (left x=3..10, right x=21..28, y=22..30)
    left_bolt = {
        22: (7, [Y[0], Y[4], Y[3], Y[0]]),
        23: (6, [Y[0], Y[5], Y[4], Y[0]]),
        24: (5, [Y[0], Y[5], Y[4], Y[0]]),
        25: (3, [Y[0], Y[5], Y[5], Y[4], Y[3], Y[0]]),
        26: (4, [Y[0], Y[0], Y[4], Y[5], Y[4], Y[3], Y[0]]),
        27: (6, [Y[0], Y[5], Y[3], Y[0]]),
        28: (5, [Y[0], Y[4], Y[3], Y[0]]),
        29: (4, [Y[0], Y[4], Y[2], Y[0]]),
        30: (4, [Y[0], Y[0], Y[0]]),
    }
    for y, (x_start, cols) in left_bolt.items():
        for i, c in enumerate(cols):
            px(img, x_start + i, y, c)
            # Mirrored right lightning-bolt foot (slightly shaded for top-left light)
            rx = 31 - (x_start + i)
            if c == Y[5]:
                rc = Y[4]
            elif c == Y[4]:
                rc = Y[3]
            elif c == Y[3]:
                rc = Y[2]
            elif c == Y[2]:
                rc = Y[1]
            else:
                rc = c
            px(img, rx, y, rc)

    # 4. Scalloped silver shell crowning the upper drum cylinder (x=4..27, y=1..11)
    y_top_map = {
        4: 6, 5: 4, 6: 4, 7: 3, 8: 3, 9: 2, 10: 2, 11: 2,
        12: 1, 13: 1, 14: 1, 15: 1, 16: 1, 17: 1, 18: 1, 19: 1,
        20: 2, 21: 2, 22: 2, 23: 3, 24: 3, 25: 4, 26: 4, 27: 6,
    }
    y_bot_map = {
        # Lobe 1 (left)
        4: 8, 5: 10, 6: 11, 7: 11, 8: 10, 9: 8,
        # Lobe 2 (center-left)
        10: 7, 11: 9, 12: 9, 13: 9, 14: 8, 15: 6,
        # Lobe 3 (center-right)
        16: 6, 17: 8, 18: 9, 19: 9, 20: 9, 21: 7,
        # Lobe 4 (right)
        22: 8, 23: 10, 24: 11, 25: 11, 26: 10, 27: 8,
    }
    lobe_centers = [(6.5, 0), (12.5, 1), (18.5, 2), (24.5, 3)]

    for x in range(4, 28):
        yt = y_top_map[x]
        yb = y_bot_map[x]
        if x <= 9:
            lc, lidx = lobe_centers[0]
        elif x <= 15:
            lc, lidx = lobe_centers[1]
        elif x <= 21:
            lc, lidx = lobe_centers[2]
        else:
            lc, lidx = lobe_centers[3]

        for y in range(yt, yb + 1):
            if y == yt or y == yb or x in (4, 27):
                px(img, x, y, S[0])
            elif (x == 5 and y == 5) or (x == 26 and y == 5):
                px(img, x, y, S[0])
            else:
                # Plump cloud-scallop lobe shading with top-left light
                local_dx = x - lc
                global_shade = 0 if x <= 14 else (1 if x <= 20 else 2)
                if y == yt + 1 and local_dx <= 0.5 and lidx <= 2:
                    c = CW[5] if lidx <= 1 else S[6]
                elif local_dx <= -0.5 and y <= yb - 2:
                    idx = max(2, 6 - global_shade)
                    c = S[idx]
                elif local_dx <= 1.0 and y <= yb - 2:
                    idx = max(2, 5 - global_shade)
                    c = S[idx]
                elif y == yb - 1:
                    idx = max(1, 3 - (1 if global_shade > 0 else 0))
                    c = S[idx]
                else:
                    idx = max(1, 4 - global_shade)
                    c = S[idx]
                px(img, x, y, c)

    # Embossed scallop crease lines above the 3 inner cusps
    for cx_cusp, y0, y1, c_crease in ((9, 5, 7, S[3]), (15, 3, 5, S[3]), (21, 4, 6, S[2])):
        vline(img, cx_cusp, y0, y1, c_crease)

    # 5. Midnight-blue front hoop & forward-facing pale circular drumhead (x=6..25, y=11..27)
    cx, cy = 15.5, 19.0
    rx_out, ry_out = 9.7, 8.3
    rx_in, ry_in = 7.2, 6.0

    for y in range(10, 28):
        for x in range(6, 26):
            dout = math.hypot((x - cx) / rx_out, (y - cy) / ry_out)
            if dout > 1.0:
                continue
            din = math.hypot((x - cx) / rx_in, (y - cy) / ry_in)

            if din >= 1.0:
                # Midnight-blue front wooden hoop
                if dout >= 0.87 or din < 1.13:
                    px(img, x, y, N[0])
                else:
                    ang_light = (x - cx) + (y - cy)
                    if ang_light < -5.0:
                        c = N[5]
                    elif ang_light < -1.0:
                        c = N[4]
                    elif ang_light < 3.5:
                        c = N[3]
                    elif ang_light < 7.5:
                        c = N[2]
                    else:
                        c = N[1]
                    px(img, x, y, c)
            else:
                # Pale circular drumhead skin
                # Inset shadow cast by upper-left hoop lip
                dx_s = x - cx
                dy_s = y - cy
                if din > 0.80 and (dx_s + dy_s < 1.5):
                    c = CR[2] if (dx_s + dy_s < -3.0) else CR[3]
                elif din > 0.86:
                    c = CR[3]
                else:
                    # Subtle center resonant ring + smooth top-left highlight gradient
                    r_px = math.hypot(dx_s, dy_s)
                    if 2.0 <= r_px <= 2.9:
                        c = CR[4] if (dx_s + dy_s < 0) else CR[3]
                    elif dx_s + dy_s < -3.2:
                        c = WH[6]
                    elif dx_s + dy_s < 0.8:
                        c = CR[6]
                    elif dx_s + dy_s < 4.5:
                        c = CR[5]
                    else:
                        c = CR[4]
                px(img, x, y, c)

    # Silver rim claws gripping the midnight-blue front hoop
    claws = [
        (7, 15, True),
        (23, 15, False),
        (7, 22, True),
        (23, 22, False),
        (15, 11, True),
        (15, 26, False),
    ]
    for lx, ly, bright in claws:
        px(img, lx, ly, S[6] if bright else S[4])
        px(img, lx + 1, ly, S[4] if bright else S[2])
        px(img, lx, ly + 1, S[3] if bright else S[1])
        px(img, lx + 1, ly + 1, S[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-windup-walking-trunk", (32, 32), draw_windup_walking_trunk()),
        ("fa-magicians-folding-top-hat", (32, 16), draw_magicians_folding_top_hat()),
        ("fa-thundercloud-bass-drum", (32, 32), draw_thundercloud_bass_drum()),
    ]

    for sprite_id, expected_size, img in sprites:
        verify_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()