import math
import os
import random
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
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for ramp in PAL.values()
    for c in ramp
}


def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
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
    for y in range(min(y0, y1), max(y0, y1) + 1):
        hline(img, x0, x1, y, col)


def validate_image(img, expected_size=(32, 48)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")


def draw_copper_calla():
    """
    fa-temple-copper-calla (32x48):
    A single oversized bronze calla lily curls around a blunt golden center
    above two broad patinated leaves and a square stone base.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    st = PAL["stone"]
    tl = PAL["teal"]
    ch = PAL["cha"]
    yl = PAL["yellow"]
    sh = PAL["asphalt"]

    # 1. Soft opaque contact shadow
    hline(img, 5, 26, 45, sh[1])
    hline(img, 7, 24, 45, sh[0])
    hline(img, 7, 24, 46, sh[1])
    hline(img, 10, 21, 46, sh[0])

    # 2. Square stone base (3/4 top-down plinth: top plane y=32..37, front face y=38..45)
    hline(img, 8, 23, 32, st[0])
    for y in range(33, 38):
        px(img, 7, y, st[0])
        px(img, 24, y, st[0])
        hline(img, 8, 23, y, st[4])

    # Top-left lighting & leaf cast shadows on stone top plane
    rect(img, 8, 33, 15, 36, st[5])
    hline(img, 8, 13, 36, st[6])
    hline(img, 8, 14, 37, st[6])
    hline(img, 15, 20, 37, st[5])
    hline(img, 21, 23, 37, st[3])
    rect(img, 8, 33, 12, 35, st[2])
    rect(img, 18, 34, 23, 36, st[2])
    hline(img, 19, 23, 35, st[1])

    # Front block of pedestal (y=38..42)
    px(img, 7, 38, st[0])
    hline(img, 8, 17, 38, st[3])
    hline(img, 18, 23, 38, st[2])
    px(img, 24, 38, st[0])

    for y in range(39, 43):
        px(img, 7, y, st[0])
        px(img, 8, y, st[4])
        px(img, 9, y, st[3])
        hline(img, 10, 21, y, st[2])
        px(img, 22, y, st[2])
        px(img, 23, y, st[1])
        px(img, 24, y, st[0])

    # Carved recessed panel detail on front face
    hline(img, 10, 21, 39, st[1])
    vline(img, 10, 39, 41, st[1])
    hline(img, 11, 20, 42, st[3])
    hline(img, 12, 17, 41, st[3])

    # Wider stepped plinth foot (y=43..45)
    px(img, 6, 43, st[0])
    hline(img, 7, 15, 43, st[5])
    hline(img, 16, 21, 43, st[4])
    hline(img, 22, 24, 43, st[3])
    px(img, 25, 43, st[0])

    px(img, 6, 44, st[0])
    hline(img, 7, 13, 44, st[3])
    hline(img, 14, 20, 44, st[2])
    hline(img, 21, 24, 44, st[1])
    px(img, 25, 44, st[0])

    hline(img, 6, 25, 45, st[0])

    # Bronze mounting collar at center of stone top
    hline(img, 13, 18, 35, ch[0])
    hline(img, 13, 18, 34, ch[2])
    hline(img, 14, 16, 34, ch[4])
    px(img, 14, 35, ch[3])
    px(img, 15, 35, ch[4])
    px(img, 16, 35, ch[2])
    px(img, 17, 35, ch[1])

    # 3. Two broad patinated leaves (verdigris teal + subtle bronze flecks)
    left_leaf_rows = {
        24: (6, 10),
        25: (4, 12),
        26: (3, 13),
        27: (2, 14),
        28: (2, 14),
        29: (2, 14),
        30: (1, 14),
        31: (1, 13),
        32: (1, 12),
        33: (1, 10),
        34: (2, 7),
    }
    for y, (x0, x1) in left_leaf_rows.items():
        for x in range(x0, x1 + 1):
            is_edge = (
                x == x0
                or x == x1
                or (y - 1 not in left_leaf_rows or not (left_leaf_rows[y - 1][0] <= x <= left_leaf_rows[y - 1][1]))
                or (y + 1 not in left_leaf_rows or not (left_leaf_rows[y + 1][0] <= x <= left_leaf_rows[y + 1][1]))
            )
            if is_edge:
                px(img, x, y, tl[0])
            else:
                if y <= 27:
                    px(img, x, y, tl[4])
                elif y <= 30 and x <= 10:
                    px(img, x, y, tl[3])
                elif y <= 32 and x <= 6:
                    px(img, x, y, tl[2])
                else:
                    px(img, x, y, tl[1])

    for x, y in [(6, 25), (7, 25), (8, 25), (5, 26), (6, 26), (7, 26), (4, 27), (5, 27)]:
        px(img, x, y, tl[5])
    for x, y in [(13, 30), (12, 29), (10, 28), (9, 28), (7, 29), (5, 30), (4, 31), (3, 32), (2, 33)]:
        px(img, x, y, tl[4])
    px(img, 11, 28, tl[5])
    px(img, 8, 28, tl[5])
    px(img, 11, 30, ch[4])
    px(img, 9, 31, ch[3])
    px(img, 5, 28, ch[5])

    right_leaf_rows = {
        25: (21, 25),
        26: (19, 27),
        27: (18, 28),
        28: (17, 29),
        29: (17, 29),
        30: (17, 30),
        31: (18, 30),
        32: (19, 30),
        33: (20, 30),
        34: (23, 30),
        35: (26, 29),
    }
    for y, (x0, x1) in right_leaf_rows.items():
        for x in range(x0, x1 + 1):
            is_edge = (
                x == x0
                or x == x1
                or (y - 1 not in right_leaf_rows or not (right_leaf_rows[y - 1][0] <= x <= right_leaf_rows[y - 1][1]))
                or (y + 1 not in right_leaf_rows or not (right_leaf_rows[y + 1][0] <= x <= right_leaf_rows[y + 1][1]))
            )
            if is_edge:
                px(img, x, y, tl[0])
            else:
                if y <= 27 and x <= 25:
                    px(img, x, y, tl[4])
                elif y <= 30 and x <= 25:
                    px(img, x, y, tl[3])
                elif y <= 32 and x <= 27:
                    px(img, x, y, tl[2])
                else:
                    px(img, x, y, tl[1])

    for x, y in [(21, 26), (22, 26), (23, 26), (20, 27), (21, 27)]:
        px(img, x, y, tl[5])
    for x, y in [(18, 30), (19, 29), (21, 29), (23, 29), (25, 30), (26, 31), (27, 32), (28, 33), (29, 34)]:
        px(img, x, y, tl[4])
    px(img, 20, 30, ch[3])
    px(img, 24, 31, ch[3])
    px(img, 23, 27, ch[4])

    # 4. Central stem rising from collar
    for y in range(25, 34):
        if y >= 29:
            px(img, 14, y, tl[0])
            px(img, 15, y, tl[4] if y < 32 else tl[3])
            px(img, 16, y, tl[2])
            px(img, 17, y, tl[0])
        else:
            px(img, 14, y, ch[0])
            px(img, 15, y, ch[5])
            px(img, 16, y, ch[3])
            px(img, 17, y, ch[0])
    px(img, 15, 29, ch[4])
    px(img, 16, 28, tl[2])

    # 5. Oversized Bronze Calla Lily Spathe - Back/Upper Open Bowl & Curled Pointed Tip
    spathe_back_rows = {
        2: (11, 15),
        3: (9, 18),
        4: (7, 20),
        5: (5, 22),
        6: (4, 24),
        7: (8, 25),
        8: (7, 26),
        9: (7, 26),
        10: (7, 26),
        11: (7, 26),
        12: (7, 26),
        13: (7, 26),
        14: (8, 25),
        15: (8, 25),
        16: (9, 24),
        17: (9, 23),
        18: (10, 22),
    }
    for y, (x0, x1) in spathe_back_rows.items():
        for x in range(x0, x1 + 1):
            is_edge = (
                x == x0
                or x == x1
                or (y - 1 not in spathe_back_rows or not (spathe_back_rows[y - 1][0] <= x <= spathe_back_rows[y - 1][1]))
                or (y + 1 not in spathe_back_rows or not (spathe_back_rows[y + 1][0] <= x <= spathe_back_rows[y + 1][1]))
            )
            if is_edge:
                px(img, x, y, ch[0])
            else:
                if y <= 5:
                    px(img, x, y, ch[6] if x <= 15 else ch[5])
                elif x <= 9:
                    px(img, x, y, ch[5])
                elif x >= x1 - 2:
                    px(img, x, y, ch[4])
                elif 12 <= x <= 18 and y >= 11:
                    px(img, x, y, ch[1] if y >= 14 else ch[2])
                elif x < 14:
                    px(img, x, y, ch[2] if y >= 9 else ch[3])
                else:
                    px(img, x, y, ch[5] if x >= 19 and y <= 14 else ch[4])

    px(img, 4, 7, ch[0])
    px(img, 5, 7, ch[5])
    px(img, 6, 7, ch[0])
    px(img, 4, 8, ch[0])
    px(img, 5, 6, ch[6])
    hline(img, 10, 15, 3, ch[7])
    hline(img, 8, 12, 4, ch[7])
    px(img, 6, 5, ch[7])
    px(img, 7, 5, ch[7])
    for y in range(8, 14):
        px(img, 8, y, ch[6])
        if y <= 12:
            px(img, 21, y, ch[6])
            px(img, 22, y, ch[5])

    # 6. Blunt Golden Center (Spadix) rising out of the deep bronze throat
    hline(img, 15, 17, 7, yl[0])
    px(img, 14, 8, yl[0])
    px(img, 15, 8, yl[5])
    px(img, 16, 8, yl[5])
    px(img, 17, 8, yl[4])
    px(img, 18, 8, yl[0])

    for y in range(9, 18):
        px(img, 14, y, yl[0])
        px(img, 15, y, yl[5] if y % 2 == 1 else yl[4])
        px(img, 16, y, yl[4] if y % 2 == 0 else yl[3])
        px(img, 17, y, yl[2] if y % 2 == 1 else yl[1])
        px(img, 18, y, yl[0])

    # 7. Front Wrapping Bronze Lip & Tapered Chalice Exterior
    chalice_front_rows = {
        15: (8, 11),
        16: (9, 13),
        17: (9, 23),
        18: (10, 22),
        19: (10, 21),
        20: (11, 20),
        21: (12, 19),
        22: (12, 19),
        23: (13, 18),
        24: (13, 18),
        25: (14, 17),
    }
    for y, (x0, x1) in chalice_front_rows.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                px(img, x, y, ch[0])
            else:
                rel = (x - x0) / max(1, (x1 - x0))
                if rel < 0.3:
                    px(img, x, y, ch[6] if y <= 20 else ch[5])
                elif rel < 0.58:
                    px(img, x, y, ch[4])
                elif rel < 0.8:
                    px(img, x, y, ch[3] if y <= 19 else ch[2])
                else:
                    px(img, x, y, ch[1])

    for x, y in [(8, 14), (9, 15), (10, 16), (11, 16), (12, 17), (13, 17), (14, 17), (15, 17)]:
        px(img, x, y, ch[7] if x <= 13 else ch[6])
    for x, y in [(16, 17), (17, 17), (18, 17), (19, 17), (20, 16), (21, 16), (22, 16), (23, 15)]:
        px(img, x, y, ch[6] if x <= 19 else ch[5])
    for x, y in [(12, 16), (13, 16), (19, 16), (20, 15)]:
        px(img, x, y, ch[1])
    for x, y in [(16, 18), (17, 19), (18, 19), (19, 20), (19, 21)]:
        px(img, x, y, ch[1])
    for x, y in [(15, 18), (16, 19), (17, 20), (18, 21)]:
        px(img, x, y, ch[5])

    return img


def draw_cypress_pair():
    """
    fa-temple-cypress-pair (32x48):
    Two slim dark cypresses of unequal height rise from one broad red clay planter,
    leaving a notch between their pointed crowns above the pale front rim.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    ak = PAL["aka"]
    so = PAL["soil"]
    dw = PAL["darkwood"]
    fo = PAL["foliage"]
    sh = PAL["asphalt"]

    # 1. Soft opaque contact shadow
    hline(img, 3, 28, 45, sh[1])
    hline(img, 5, 26, 45, sh[0])
    hline(img, 5, 26, 46, sh[1])
    hline(img, 8, 23, 46, sh[0])

    # 2. Broad Red Clay Planter (3/4 top-down rectangular trough: top plane y=30..37, front y=38..45)
    hline(img, 3, 28, 30, ak[0])
    px(img, 2, 31, ak[0])
    hline(img, 3, 15, 31, ak[5])
    hline(img, 16, 26, 31, ak[4])
    hline(img, 27, 28, 31, ak[3])
    px(img, 29, 31, ak[0])

    # Side rims + dark soil bed (y=32..35)
    for y in range(32, 36):
        px(img, 2, y, ak[0])
        px(img, 3, y, ak[6])
        px(img, 4, y, ak[4] if y > 32 else ak[2])
        hline(img, 5, 26, y, so[0] if y == 32 else so[1])
        px(img, 27, y, ak[2])
        px(img, 28, y, ak[5] if y >= 34 else ak[4])
        px(img, 29, y, ak[0])

    for x, y in [(6, 33), (7, 34), (14, 34), (15, 33), (16, 34), (24, 34)]:
        px(img, x, y, so[2])
    px(img, 6, 34, so[3])
    px(img, 15, 34, so[3])
    rect(img, 9, 33, 13, 35, so[0])
    rect(img, 19, 33, 23, 35, so[0])

    # Pale front rim (y=36..37)
    px(img, 2, 36, ak[0])
    hline(img, 3, 18, 36, ak[7])
    hline(img, 19, 25, 36, ak[6])
    hline(img, 26, 28, 36, ak[5])
    px(img, 29, 36, ak[0])

    px(img, 2, 37, ak[0])
    hline(img, 3, 14, 37, ak[7])
    hline(img, 15, 23, 37, ak[6])
    hline(img, 24, 28, 37, ak[5])
    px(img, 29, 37, ak[0])

    # Deep overhang shadow directly beneath pale front rim (y=38)
    px(img, 3, 38, ak[0])
    hline(img, 4, 19, 38, ak[2])
    hline(img, 20, 27, 38, ak[1])
    px(img, 28, 38, ak[0])

    # Rich red clay front body (y=39..43)
    for y in range(39, 44):
        px(img, 3, y, ak[0])
        px(img, 4, y, ak[4])
        px(img, 5, y, ak[4] if y < 43 else ak[3])
        hline(img, 6, 18, y, ak[3])
        hline(img, 19, 25, y, ak[2])
        px(img, 26, y, ak[2] if y < 41 else ak[1])
        px(img, 27, y, ak[1])
        px(img, 28, y, ak[0])

    # Recessed terracotta front tablet & relief moulding
    hline(img, 6, 25, 39, ak[1])
    vline(img, 6, 39, 42, ak[2])
    hline(img, 7, 17, 40, ak[4])
    hline(img, 7, 15, 41, ak[4])
    hline(img, 6, 18, 42, ak[5])
    hline(img, 19, 25, 42, ak[3])
    px(img, 9, 40, ak[5])
    px(img, 9, 41, ak[2])
    px(img, 22, 40, ak[4])
    px(img, 22, 41, ak[1])

    # Stepped terracotta foot (y=44..45)
    px(img, 4, 44, ak[0])
    hline(img, 5, 16, 44, ak[3])
    hline(img, 17, 24, 44, ak[2])
    hline(img, 25, 26, 44, ak[1])
    px(img, 27, 44, ak[0])
    hline(img, 4, 27, 45, ak[0])

    # 3. Short darkwood trunks rooted in the soil bed
    for y in range(31, 35):
        px(img, 9, y, dw[0])
        px(img, 10, y, dw[3])
        px(img, 11, y, dw[1])
        px(img, 12, y, dw[0])
    for y in range(32, 35):
        px(img, 19, y, dw[0])
        px(img, 20, y, dw[3])
        px(img, 21, y, dw[1])
        px(img, 22, y, dw[0])

    # 4. Two Slim Dark Cypresses of Unequal Height
    left_tree = {
        1: (10, 10),
        2: (10, 11),
        3: (9, 11),
        4: (9, 12),
        5: (8, 12),
        6: (8, 13),
        7: (7, 13),
        8: (7, 13),
        9: (7, 14),
        10: (6, 14),
        11: (7, 14),
        12: (6, 14),
        13: (6, 15),
        14: (6, 15),
        15: (6, 14),
        16: (6, 15),
        17: (5, 15),
        18: (5, 15),
        19: (6, 15),
        20: (5, 15),
        21: (5, 15),
        22: (6, 15),
        23: (5, 15),
        24: (6, 15),
        25: (6, 15),
        26: (6, 14),
        27: (6, 14),
        28: (7, 14),
        29: (7, 13),
        30: (8, 13),
        31: (9, 12),
    }

    right_tree = {
        8: (21, 21),
        9: (20, 21),
        10: (20, 22),
        11: (19, 22),
        12: (19, 23),
        13: (18, 23),
        14: (18, 24),
        15: (18, 24),
        16: (17, 24),
        17: (18, 24),
        18: (17, 25),
        19: (17, 25),
        20: (16, 25),
        21: (17, 25),
        22: (16, 25),
        23: (16, 25),
        24: (16, 25),
        25: (16, 25),
        26: (17, 25),
        27: (17, 24),
        28: (17, 24),
        29: (18, 23),
        30: (18, 23),
        31: (19, 22),
        32: (19, 22),
    }

    def render_cypress(rows_dict, peak_y):
        max_y = max(rows_dict.keys())
        for y, (x0, x1) in rows_dict.items():
            for x in range(x0, x1 + 1):
                is_outline = (
                    x == x0
                    or x == x1
                    or y == peak_y
                    or y == max_y
                    or (y - 1 in rows_dict and not (rows_dict[y - 1][0] <= x <= rows_dict[y - 1][1]))
                    or (y + 1 in rows_dict and not (rows_dict[y + 1][0] <= x <= rows_dict[y + 1][1]))
                )
                if is_outline:
                    px(img, x, y, fo[0])
                else:
                    w = max(1, x1 - x0)
                    rel_x = (x - x0) / w
                    tier = (y - peak_y) % 4
                    if rel_x <= 0.35:
                        px(img, x, y, fo[3] if tier in (0, 1) else fo[2])
                    elif rel_x <= 0.62:
                        px(img, x, y, fo[2] if tier in (1, 2) else fo[1])
                    else:
                        px(img, x, y, fo[1])

    render_cypress(left_tree, 1)
    render_cypress(right_tree, 8)

    left_highlights = [
        (10, 3), (9, 5), (8, 7), (9, 8), (8, 10), (7, 12), (8, 13),
        (7, 16), (6, 17), (7, 18), (6, 20), (7, 21), (7, 24), (8, 25), (8, 28),
    ]
    for x, y in left_highlights:
        px(img, x, y, fo[3])
    for x, y in [(10, 2), (9, 6), (7, 10), (6, 17), (6, 21)]:
        px(img, x, y, fo[4])
    for x, y in [(11, 9), (12, 14), (11, 19), (12, 23), (11, 27)]:
        px(img, x, y, fo[0])

    right_highlights = [
        (20, 10), (20, 12), (19, 14), (18, 16), (19, 17), (18, 19),
        (17, 20), (18, 22), (17, 23), (18, 26), (18, 28),
    ]
    for x, y in right_highlights:
        px(img, x, y, fo[3])
    for x, y in [(20, 9), (19, 13), (18, 18), (17, 22)]:
        px(img, x, y, fo[4])
    for x, y in [(21, 15), (22, 20), (21, 24), (21, 28)]:
        px(img, x, y, fo[0])

    return img


def draw_cantor_chair():
    """
    fa-temple-cantor-chair (32x48):
    A walnut cantor's chair has a tall back of five fan-shaped boards,
    a cream seat and a broad side shelf supporting an open red hymnal.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    wd = PAL["wood"]
    cr = PAL["cream"]
    rd = PAL["red"]
    wh = PAL["white"]
    yl = PAL["yellow"]
    sh = PAL["asphalt"]

    # 1. Soft opaque contact shadow under chair & side-shelf legs
    hline(img, 2, 29, 45, sh[1])
    hline(img, 4, 28, 45, sh[0])
    hline(img, 3, 29, 46, sh[1])
    hline(img, 5, 27, 46, sh[0])

    # 2. Tall Back of Five Fan-Shaped Walnut Boards (centered at x=11, y=2..23)
    # Zone A: Upper fan flare (y=2..12)
    hline(img, 10, 12, 2, wd[0])
    px(img, 9, 3, wd[0])
    hline(img, 10, 11, 3, wd[6])
    px(img, 12, 3, wd[5])
    px(img, 13, 3, wd[0])
    for y in range(4, 13):
        px(img, 10, y, wd[5] if y < 8 else wd[4])
        px(img, 11, y, wd[4] if y < 10 else wd[3])
        px(img, 12, y, wd[3])

    hline(img, 6, 8, 4, wd[0])
    hline(img, 14, 16, 4, wd[0])
    px(img, 5, 5, wd[0])
    hline(img, 6, 7, 5, wd[6])
    px(img, 8, 5, wd[5])
    px(img, 9, 4, wd[0])
    px(img, 9, 5, wd[0])

    px(img, 13, 4, wd[0])
    px(img, 13, 5, wd[0])
    hline(img, 14, 15, 5, wd[5])
    px(img, 16, 5, wd[4])
    px(img, 17, 5, wd[0])

    for y in range(6, 13):
        px(img, 9, y, wd[0] if y < 9 else wd[1])
        px(img, 13, y, wd[0] if y < 9 else wd[1])
        px(img, 6, y, wd[5] if y < 9 else wd[4])
        px(img, 7, y, wd[4])
        px(img, 8, y, wd[3])
        px(img, 14, y, wd[4])
        px(img, 15, y, wd[3])
        px(img, 16, y, wd[2])
    px(img, 5, 6, wd[0])
    px(img, 17, 6, wd[0])

    hline(img, 2, 4, 7, wd[0])
    hline(img, 18, 20, 7, wd[0])
    px(img, 5, 7, wd[0])
    px(img, 17, 7, wd[0])

    px(img, 1, 8, wd[0])
    hline(img, 2, 3, 8, wd[6])
    px(img, 4, 8, wd[5])
    px(img, 5, 8, wd[0])

    px(img, 17, 8, wd[0])
    px(img, 18, 8, wd[5])
    hline(img, 19, 20, 8, wd[4])
    px(img, 21, 8, wd[0])

    for y in range(9, 13):
        px(img, 1, y, wd[0])
        px(img, 2, y, wd[5])
        px(img, 3, y, wd[4])
        px(img, 4, y, wd[3])
        px(img, 5, y, wd[0] if y < 11 else wd[1])

        px(img, 17, y, wd[0] if y < 11 else wd[1])
        px(img, 18, y, wd[3])
        px(img, 19, y, wd[3] if y < 11 else wd[2])
        px(img, 20, y, wd[2])
        px(img, 21, y, wd[0])

    # Zone B: Middle fan taper (y=13..18)
    for y in range(13, 16):
        px(img, 2, y, wd[0])
        px(img, 3, y, wd[4])
        px(img, 4, y, wd[4])
        px(img, 5, y, wd[3])
        px(img, 6, y, wd[1])
        px(img, 7, y, wd[4])
        px(img, 8, y, wd[3])
        px(img, 9, y, wd[1])
        px(img, 10, y, wd[4])
        px(img, 11, y, wd[3])
        px(img, 12, y, wd[3])
        px(img, 13, y, wd[1])
        px(img, 14, y, wd[3])
        px(img, 15, y, wd[2])
        px(img, 16, y, wd[1])
        px(img, 17, y, wd[3])
        px(img, 18, y, wd[2])
        px(img, 19, y, wd[2])
        px(img, 20, y, wd[0])

    for y in range(16, 19):
        px(img, 3, y, wd[0])
        px(img, 4, y, wd[4])
        px(img, 5, y, wd[3])
        px(img, 6, y, wd[1])
        px(img, 7, y, wd[4])
        px(img, 8, y, wd[3])
        px(img, 9, y, wd[1])
        px(img, 10, y, wd[4])
        px(img, 11, y, wd[3])
        px(img, 12, y, wd[2])
        px(img, 13, y, wd[1])
        px(img, 14, y, wd[3])
        px(img, 15, y, wd[2])
        px(img, 16, y, wd[1])
        px(img, 17, y, wd[2])
        px(img, 18, y, wd[2])
        px(img, 19, y, wd[0])

    # Zone C: Lower fan convergence into backrest cross-rail (y=19..23)
    for y in range(19, 23):
        px(img, 4, y, wd[0])
        px(img, 5, y, wd[4])
        px(img, 6, y, wd[3])
        px(img, 7, y, wd[1])
        px(img, 8, y, wd[3])
        px(img, 9, y, wd[2])
        px(img, 10, y, wd[1])
        px(img, 11, y, wd[3])
        px(img, 12, y, wd[1])
        px(img, 13, y, wd[3])
        px(img, 14, y, wd[2])
        px(img, 15, y, wd[1])
        px(img, 16, y, wd[2])
        px(img, 17, y, wd[1])
        px(img, 18, y, wd[0])

    px(img, 4, 23, wd[0])
    hline(img, 5, 13, 23, wd[4])
    hline(img, 14, 17, 23, wd[3])
    px(img, 18, 23, wd[0])

    # 3. Recessed back legs & H-stretcher
    rect(img, 5, 38, 6, 42, wd[1])
    hline(img, 5, 6, 42, wd[0])
    hline(img, 6, 15, 40, wd[2])
    hline(img, 6, 15, 41, wd[0])
    hline(img, 19, 25, 40, wd[1])
    hline(img, 19, 25, 41, wd[0])

    # 4. Cream Seat Cushion (3/4 top plane y=24..32, front edge y=33..34, x=5..17)
    hline(img, 5, 17, 24, cr[2])
    for y in range(25, 32):
        hline(img, 5, 14, y, cr[5])
        hline(img, 15, 16, y, cr[4])
        px(img, 17, y, cr[3])
    rect(img, 6, 26, 12, 30, cr[6])
    px(img, 9, 28, cr[3])
    px(img, 13, 28, cr[3])
    px(img, 9, 27, cr[4])
    px(img, 13, 27, cr[4])
    hline(img, 5, 12, 32, cr[6])
    hline(img, 13, 17, 32, cr[4])
    hline(img, 5, 11, 33, cr[3])
    hline(img, 12, 16, 33, cr[2])
    px(img, 17, 33, cr[1])
    hline(img, 5, 17, 34, cr[0])

    # 5. Left Walnut Armrest & Chair Front Apron / Legs
    hline(img, 2, 4, 20, wd[0])
    for y in range(21, 30):
        px(img, 2, y, wd[0])
        px(img, 3, y, wd[6] if y < 25 else wd[5])
        px(img, 4, y, wd[3] if y > 23 else wd[0])
    for y in range(30, 35):
        px(img, 2, y, wd[0])
        px(img, 3, y, wd[4])
        px(img, 4, y, wd[2])
    px(img, 3, 30, wd[6])

    px(img, 2, 35, wd[0])
    hline(img, 3, 12, 35, wd[4])
    hline(img, 13, 17, 35, wd[3])
    px(img, 2, 36, wd[0])
    hline(img, 3, 12, 36, wd[3])
    hline(img, 13, 17, 36, wd[2])
    hline(img, 6, 15, 37, wd[0])

    for y in range(37, 45):
        px(img, 2, y, wd[0])
        px(img, 3, y, wd[4])
        px(img, 4, y, wd[2])
        px(img, 5, y, wd[0])
    px(img, 3, 39, wd[5])
    hline(img, 2, 5, 45, wd[0])

    for y in range(35, 45):
        px(img, 16, y, wd[0])
        px(img, 17, y, wd[3])
        px(img, 18, y, wd[2])
        px(img, 19, y, wd[0])
    hline(img, 16, 19, 45, wd[0])

    # 6. Broad Walnut Side Shelf (3/4 top plane x=18..30, y=19..30; front edge y=31..33; trestle leg y=34..45)
    hline(img, 18, 29, 19, wd[0])
    for y in range(20, 31):
        px(img, 18, y, wd[5] if y < 27 else wd[4])
        hline(img, 19, 29, y, wd[4] if y < 25 else wd[3])
        px(img, 30, y, wd[0])
    vline(img, 17, 20, 23, wd[0])
    px(img, 18, 20, wd[6])
    px(img, 18, 21, wd[6])

    px(img, 17, 31, wd[0])
    hline(img, 18, 25, 31, wd[5])
    hline(img, 26, 29, 31, wd[4])
    px(img, 30, 31, wd[0])

    px(img, 17, 32, wd[0])
    hline(img, 18, 24, 32, wd[3])
    hline(img, 25, 29, 32, wd[2])
    px(img, 30, 32, wd[0])

    hline(img, 18, 30, 33, wd[0])

    for y, x_end in [(34, 25), (35, 24), (36, 22), (37, 21), (38, 20)]:
        hline(img, 20, x_end, y, wd[2] if y == 34 else wd[1])
        px(img, x_end, y, wd[0])
    for y in range(34, 45):
        px(img, 26, y, wd[0])
        px(img, 27, y, wd[3] if y > 35 else wd[2])
        px(img, 28, y, wd[2] if y < 40 else wd[1])
        px(img, 29, y, wd[0])
    px(img, 27, 39, wd[4])
    hline(img, 26, 29, 45, wd[0])

    # 7. Open Red Hymnal resting on the Broad Side Shelf (x=19..28, y=21..29)
    vline(img, 29, 22, 29, wd[1])

    hline(img, 19, 23, 21, rd[3])
    px(img, 24, 21, rd[1])
    hline(img, 25, 28, 21, rd[2])

    for y in range(22, 28):
        px(img, 19, y, rd[4] if y < 25 else rd[3])
        hline(img, 20, 23, y, wh[6] if y < 26 else wh[5])
        px(img, 24, y, wh[2])
        hline(img, 25, 27, y, wh[5] if y < 26 else wh[4])
        px(img, 28, y, rd[2] if y < 25 else rd[1])

    px(img, 21, 23, rd[3])
    px(img, 22, 23, wh[1])
    hline(img, 21, 22, 25, wh[1])
    px(img, 21, 26, wh[2])

    hline(img, 25, 26, 23, wh[1])
    px(img, 26, 25, rd[3])
    px(img, 25, 25, wh[1])
    hline(img, 25, 26, 26, wh[2])

    hline(img, 19, 23, 28, rd[3])
    px(img, 24, 28, rd[1])
    hline(img, 25, 28, 28, rd[2])
    hline(img, 19, 28, 29, rd[0])

    px(img, 24, 28, yl[4])
    px(img, 24, 29, yl[4])
    px(img, 24, 30, yl[3])
    px(img, 24, 31, yl[2])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-temple-copper-calla": draw_copper_calla(),
        "fa-temple-cypress-pair": draw_cypress_pair(),
        "fa-temple-cantor-chair": draw_cantor_chair(),
    }

    for sprite_id, img in sprites.items():
        validate_image(img, (32, 48))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()