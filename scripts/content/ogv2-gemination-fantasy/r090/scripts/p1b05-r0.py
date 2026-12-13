import math
import os
from pathlib import Path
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
VALID_RGBS = {
    (c[0], c[1], c[2])
    for cols in PAL.values()
    for c in cols
}


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, col)


def put_row_seq(img, x_start, y, seq):
    for i, col in enumerate(seq):
        if col is not None:
            put(img, x_start + i, y, col)


def draw_giants_kneeling_pad():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    M = PAL["maple"]
    A = PAL["aka"]
    C = PAL["cha"]
    S = PAL["straw"]
    KU = PAL["kuro"]
    IN = PAL["ink"]

    # Soft opaque ground contact shadow
    hline(img, 27, 29, 13, IN[0])
    hline(img, 3, 4, 14, IN[0])
    hline(img, 5, 26, 14, KU[0])
    hline(img, 27, 29, 14, IN[0])
    hline(img, 7, 23, 15, IN[0])

    # Base leather pad silhouette fill
    draw.rectangle([3, 3, 26, 12], fill=M[3])
    hline(img, 19, 26, 3, M[2])
    draw.rectangle([19, 4, 26, 8], fill=M[2])

    # Double-dipped top bolster outline (squashed under two giant knees)
    hline(img, 5, 7, 1, M[0])
    hline(img, 11, 17, 1, M[0])
    hline(img, 21, 24, 1, M[0])

    hline(img, 3, 4, 2, M[0])
    put_row_seq(img, 5, 2, [M[5], M[5], M[4]])
    hline(img, 8, 10, 2, M[0])
    put_row_seq(img, 11, 2, [M[4], M[5], M[5], M[5], M[4], M[4], M[3]])
    hline(img, 18, 20, 2, M[0])
    put_row_seq(img, 21, 2, [M[4], M[4], M[3], M[3]])
    hline(img, 25, 26, 2, M[0])

    # Side & bottom leather outlines
    vline(img, 2, 3, 11, M[0])
    put(img, 3, 12, M[0])
    hline(img, 4, 23, 13, M[0])
    vline(img, 27, 3, 5, M[0])

    # Left bolster & center divider crown highlights
    put_row_seq(img, 3, 3, [M[5], M[5], M[4]])
    vline(img, 3, 4, 7, M[4])
    put(img, 3, 4, M[5])
    vline(img, 4, 4, 7, M[4])
    for y in range(3, 8):
        put(img, 13, y, M[3])
        put(img, 14, y, M[4])
        put(img, 15, y, M[3])
    put(img, 14, 4, M[5])
    put(img, 5, 6, A[3])
    put(img, 14, 6, A[4])

    # Left deep knee hollow (x=6..12, y=3..7) - top-left inner wall shaded, bottom-right lit
    put_row_seq(img, 6, 3, [M[3], M[2], M[1], M[1], M[1], M[2], M[3]])
    put_row_seq(img, 6, 4, [M[1], M[0], M[1], M[1], M[2], M[2], M[3]])
    put_row_seq(img, 6, 5, [M[1], M[1], M[1], M[2], M[2], M[3], M[4]])
    put_row_seq(img, 6, 6, [M[2], M[2], M[3], M[3], M[4], M[4], M[4]])
    put_row_seq(img, 6, 7, [M[3], M[3], M[4], M[4], M[5], M[4], M[3]])

    # Right deep knee hollow (x=16..22, y=3..7)
    put_row_seq(img, 16, 3, [M[3], M[2], M[1], M[1], M[1], M[2], M[2]])
    put_row_seq(img, 16, 4, [M[1], M[0], M[1], M[1], M[2], M[2], M[3]])
    put_row_seq(img, 16, 5, [M[1], M[1], M[1], M[2], M[2], M[3], M[3]])
    put_row_seq(img, 16, 6, [M[2], M[2], M[3], M[3], M[3], M[4], M[4]])
    put_row_seq(img, 16, 7, [M[2], M[3], M[3], M[4], M[4], M[3], M[2]])

    # Stitched leather piping welt (y=8..9, sagging under the two knee hollows)
    hline(img, 3, 6, 8, M[4])
    put(img, 4, 8, C[6])
    hline(img, 7, 12, 8, M[3])
    hline(img, 13, 15, 8, M[4])
    put(img, 14, 8, C[6])
    hline(img, 16, 22, 8, M[2])

    hline(img, 3, 6, 9, M[2])
    put(img, 3, 9, M[3])
    hline(img, 7, 12, 9, M[4])
    put(img, 8, 9, C[5])
    put(img, 11, 9, C[5])
    hline(img, 13, 15, 9, M[2])
    hline(img, 16, 21, 9, M[3])
    put(img, 17, 9, C[5])
    put(img, 20, 9, C[5])

    # Front bolster face (y=10..12) with compression folds under hollows
    hline(img, 3, 4, 10, M[3])
    hline(img, 5, 15, 10, M[2])
    hline(img, 16, 22, 10, M[1])
    put(img, 9, 10, M[1])
    put(img, 19, 10, M[0])

    put(img, 3, 11, M[2])
    hline(img, 4, 22, 11, M[1])
    put(img, 5, 11, M[2])
    put(img, 14, 11, M[2])
    put(img, 9, 11, M[0])
    put(img, 19, 11, M[0])

    hline(img, 4, 19, 12, M[1])
    hline(img, 20, 23, 12, M[0])

    # Torn front-right corner flaps & thick golden straw bursting out
    # Clear right-corner tear zone before drawing flaps & straw
    for ty in range(6, 13):
        for tx in range(23, 28):
            put(img, tx, ty, (0, 0, 0, 0))

    # Curled torn leather flaps
    put(img, 24, 5, M[0])
    put(img, 25, 5, M[0])
    put_row_seq(img, 23, 6, [M[4], M[4], M[3], M[0]])
    put_row_seq(img, 22, 7, [M[1], M[0]])
    put_row_seq(img, 22, 8, [M[3], M[0]])
    put_row_seq(img, 21, 9, [M[2], M[0]])
    put_row_seq(img, 22, 10, [M[2], M[0]])
    put_row_seq(img, 22, 11, [M[3], M[2]])
    put_row_seq(img, 23, 12, [M[1], M[0]])

    # Thick straw tuft with straw[0] outline on outer edges
    hline(img, 27, 29, 5, S[0])
    put_row_seq(img, 26, 6, [S[0], S[5], S[4], S[0]])
    put_row_seq(img, 24, 7, [S[2], S[4], S[5], S[3], S[4], S[0]])
    put_row_seq(img, 23, 8, [S[1], S[4], S[5], S[3], S[5], S[4], S[3], S[0]])
    put_row_seq(img, 23, 9, [S[2], S[3], S[1], S[4], S[5], S[4], S[4], S[0]])
    put_row_seq(img, 24, 10, [S[3], S[4], S[2], S[3], S[5], S[3], S[0]])
    put_row_seq(img, 24, 11, [S[1], S[3], S[4], S[2], S[3], S[0], S[0]])
    put_row_seq(img, 24, 12, [S[0], S[2], S[3], S[4], S[0]])
    hline(img, 25, 27, 13, S[0])

    return img


def draw_slate_map_cylinder():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    K = PAL["kawara"]
    C = PAL["cha"]
    CR = PAL["cream"]
    M = PAL["maple"]
    KU = PAL["kuro"]
    IN = PAL["ink"]

    # 1. Ground contact shadows
    hline(img, 2, 9, 10, KU[0])
    hline(img, 3, 10, 11, IN[0])
    hline(img, 8, 13, 11, KU[0])
    hline(img, 10, 16, 12, KU[0])
    hline(img, 13, 18, 13, KU[0])
    put(img, 16, 14, IN[0])
    hline(img, 17, 25, 14, KU[0])
    hline(img, 26, 28, 14, IN[0])
    hline(img, 18, 24, 15, IN[0])
    hline(img, 26, 29, 13, IN[0])

    # 2. Back-left square slate end cap (x=2..10, y=1..10)
    hline(img, 4, 9, 1, K[0])
    put_row_seq(img, 2, 2, [K[0], K[0], K[6], K[6], K[6], K[5], K[5], K[5], K[0]])
    put_row_seq(img, 2, 3, [K[0], K[6], K[6], K[5], K[5], K[5], K[5], K[4], K[0]])
    for y in range(4, 9):
        left_c = K[5] if y <= 5 else K[4]
        bevel_c = K[4] if y <= 6 else K[3]
        face_c = K[3] if y <= 6 else K[2]
        put(img, 2, y, K[0])
        put(img, 3, y, left_c)
        put(img, 4, y, bevel_c)
        hline(img, 5, 9, y, face_c)
        put(img, 10, y, K[0])
    put_row_seq(img, 2, 9, [K[0], K[3], K[3], K[1], K[1], K[1], K[1], K[1], K[0]])
    hline(img, 3, 9, 10, K[0])

    # 3. Fat diagonal leather map tube (x=5..18)
    # Curved socket end seated inside back-left square cap
    vline(img, 5, 4, 8, C[0])
    for x in range(6, 19):
        if x <= 8:
            y_top = 3
        elif x <= 13:
            y_top = 4
        else:
            y_top = 5

        is_strap = x in (10, 14)
        is_strap_shadow = x in (11, 15)
        near_front_cap = x >= 16

        if is_strap:
            col_band = [C[0], C[6], C[7], C[5], C[4], C[3], C[1], C[0]]
        elif is_strap_shadow:
            col_band = [C[0], C[4], C[5], C[4], C[3], C[2], C[1], C[0]]
        elif near_front_cap:
            col_band = [C[0], C[4], C[5], C[4], C[3], C[2], C[1], C[0]]
        else:
            gleam = C[7] if x in (7, 8) else C[6]
            seam = C[6] if (x % 2 == 0) else C[2]
            col_band = [C[0], C[5], gleam, C[5], seam, C[3], C[2], C[0]]

        for dy, col in enumerate(col_band):
            put(img, x, y_top + dy, col)

    # 4. Front-right chipped square slate end cap (x=16..26, y=3..13)
    # Top thickness plane with jagged right corner chipped away
    hline(img, 18, 23, 3, K[0])
    put_row_seq(img, 16, 4, [K[0], K[0], K[6], K[6], K[6], K[5], K[5], K[0]])
    put_row_seq(img, 16, 5, [K[0], K[6], K[6], K[5], K[5], K[5], K[5], K[6], K[6], K[0]])

    # Left thickness face + square front face + chipped right notch & central bore
    put_row_seq(img, 16, 6, [K[0], K[4], K[5], K[3], K[3], K[3], K[3], K[4], K[1], K[0]])
    put_row_seq(img, 16, 7, [K[0], K[4], K[5], K[3], K[3], K[0], K[0], K[0], K[1], K[0]])
    put_row_seq(img, 16, 8, [K[0], K[4], K[5], K[3], K[1], K[0], K[0], K[0], K[0], K[5], K[0]])
    put_row_seq(img, 16, 9, [K[0], K[4], K[4], K[3], K[1], K[0], K[0], K[0], K[0], K[2], K[0]])
    put_row_seq(img, 16, 10, [K[0], K[3], K[4], K[3], K[1], K[0], K[0], K[0], K[0], K[2], K[0]])
    put_row_seq(img, 16, 11, [K[0], K[3], K[4], K[1], K[2], K[1], K[0], K[0], K[0], K[2], K[0]])
    put_row_seq(img, 16, 12, [K[0], K[3], K[4], K[2], K[2], K[2], K[1], K[1], K[1], K[1], K[0]])
    hline(img, 17, 25, 13, K[0])

    # 5. Cream scroll curl projecting through the chipped front cap (x=21..30, y=7..13)
    hline(img, 22, 24, 7, CR[0])
    put_row_seq(img, 21, 8, [CR[3], CR[6], CR[6], CR[6], CR[0], CR[0], CR[0], CR[0]])
    put_row_seq(img, 21, 9, [CR[4], CR[5], CR[5], CR[5], CR[6], CR[6], CR[6], CR[5], CR[0]])
    put_row_seq(img, 21, 10, [CR[2], CR[4], CR[4], M[3], CR[5], CR[5], CR[2], CR[1], CR[4], CR[0]])
    put_row_seq(img, 22, 11, [CR[0], CR[3], CR[3], CR[4], CR[4], CR[5], CR[2], CR[3], CR[0]])
    put_row_seq(img, 23, 12, [CR[0], CR[0], CR[0], CR[4], CR[4], CR[4], CR[2], CR[0]])
    hline(img, 26, 29, 13, CR[0])

    return img


def draw_cave_drip_pinwheel():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    OR = PAL["orange"]
    ST = PAL["stone"]
    KU = PAL["kuro"]
    SL = PAL["steel"]
    DW = PAL["darkwood"]
    GL = PAL["glass"]
    MO = PAL["moss"]
    IN = PAL["ink"]

    # 1. Ground contact shadows
    hline(img, 1, 6, 27, KU[0])
    hline(img, 2, 5, 28, IN[0])
    hline(img, 25, 30, 27, KU[0])
    hline(img, 26, 29, 28, IN[0])
    hline(img, 6, 25, 29, KU[0])
    hline(img, 7, 24, 30, IN[0])

    # 2. Back rim and dark water basin of shallow black trough (x=5..26, y=20..25)
    hline(img, 6, 25, 20, KU[0])
    put(img, 5, 21, KU[0])
    hline(img, 6, 16, 21, KU[5])
    hline(img, 17, 25, 21, KU[4])
    put(img, 26, 21, KU[0])

    put(img, 5, 22, KU[0])
    put(img, 6, 22, KU[5])
    hline(img, 7, 24, 22, KU[1])
    put(img, 25, 22, KU[3])
    put(img, 26, 22, KU[0])

    for y in range(23, 26):
        put(img, 5, y, KU[0])
        put(img, 6, y, KU[4])
        hline(img, 7, 24, y, GL[0] if y >= 24 else KU[0])
        if y >= 24:
            hline(img, 9, 22, y, GL[1])
        put(img, 25, y, KU[3])
        put(img, 26, y, KU[0])

    # 3. Left squat stone foot (x=0..6, y=14..26) + steel bearing block (y=11..14)
    hline(img, 1, 5, 14, ST[0])
    put_row_seq(img, 1, 15, [ST[0], ST[6], ST[6], ST[5], ST[0]])
    put_row_seq(img, 1, 16, [ST[0], ST[5], ST[5], ST[4], ST[0]])
    put_row_seq(img, 1, 17, [ST[0], ST[4], ST[3], ST[2], ST[0]])
    put_row_seq(img, 1, 18, [ST[0], ST[4], ST[3], ST[2], ST[0]])
    put_row_seq(img, 0, 19, [ST[0], ST[0], ST[3], ST[3], ST[2], ST[0], ST[0]])
    put_row_seq(img, 0, 20, [ST[0], ST[6], ST[6], ST[5], ST[5], ST[4], ST[0]])
    put_row_seq(img, 0, 21, [ST[0], ST[4], ST[4], ST[4], ST[3], ST[3], ST[0]])
    put_row_seq(img, 0, 22, [ST[0], ST[4], ST[3], ST[3], ST[2], ST[1], ST[0]])
    put_row_seq(img, 0, 23, [ST[0], ST[4], ST[3], ST[2], ST[2], ST[1], ST[0]])
    put_row_seq(img, 0, 24, [ST[0], ST[3], ST[3], ST[3], ST[2], ST[1], ST[0]])
    put_row_seq(img, 0, 25, [ST[0], MO[3], MO[2], ST[2], ST[1], ST[1], ST[0]])
    hline(img, 0, 5, 26, ST[0])

    # Left steel bearing block
    hline(img, 2, 4, 11, SL[0])
    put_row_seq(img, 2, 12, [SL[0], SL[5], SL[4], SL[0]])
    put_row_seq(img, 2, 13, [SL[0], SL[3], SL[2], SL[3]])
    hline(img, 2, 4, 14, SL[0])

    # Right squat stone foot (x=25..31, y=14..26) + steel bearing block (y=11..14)
    hline(img, 26, 30, 14, ST[0])
    put_row_seq(img, 26, 15, [ST[0], ST[5], ST[4], ST[4], ST[0]])
    put_row_seq(img, 26, 16, [ST[0], ST[4], ST[4], ST[3], ST[0]])
    put_row_seq(img, 26, 17, [ST[0], ST[3], ST[2], ST[1], ST[0]])
    put_row_seq(img, 26, 18, [ST[0], ST[3], ST[2], ST[1], ST[0]])
    put_row_seq(img, 25, 19, [ST[0], ST[0], ST[3], ST[2], ST[2], ST[0], ST[0]])
    put_row_seq(img, 25, 20, [ST[0], ST[5], ST[5], ST[4], ST[4], ST[3], ST[0]])
    put_row_seq(img, 25, 21, [ST[0], ST[3], ST[3], ST[3], ST[2], ST[2], ST[0]])
    put_row_seq(img, 25, 22, [ST[0], ST[3], ST[2], ST[2], ST[1], ST[1], ST[0]])
    put_row_seq(img, 25, 23, [ST[0], ST[3], ST[2], ST[1], ST[1], ST[1], ST[0]])
    put_row_seq(img, 25, 24, [ST[0], ST[3], ST[2], ST[2], ST[1], ST[1], ST[0]])
    put_row_seq(img, 25, 25, [ST[0], ST[2], ST[1], ST[1], MO[2], MO[1], ST[0]])
    hline(img, 26, 31, 26, ST[0])

    # Right steel bearing block
    hline(img, 27, 29, 11, SL[0])
    put_row_seq(img, 26, 12, [SL[0], SL[4], SL[3], SL[0]])
    put_row_seq(img, 26, 13, [SL[2], SL[3], SL[1], SL[0]])
    hline(img, 27, 29, 14, SL[0])

    # 4. Horizontal iron axle / mounting bar + central barrel hub + 4 spokes
    hline(img, 5, 26, 12, SL[0])
    hline(img, 5, 15, 13, SL[4])
    hline(img, 16, 26, 13, SL[3])
    hline(img, 5, 26, 14, SL[0])

    # Spokes (Up, Down, Left, Right)
    for y in (8, 9, 16, 17):
        put_row_seq(img, 14, y, [DW[0], DW[4], DW[2], DW[0]])
    for x in (12, 13, 18, 19):
        put(img, x, 11, DW[0])
        put(img, x, 12, DW[4])
        put(img, x, 13, DW[2])
        put(img, x, 14, DW[0])

    # Central barrel hub (x=13..18, y=10..15)
    hline(img, 14, 17, 10, SL[0])
    put_row_seq(img, 13, 11, [SL[0], SL[5], SL[5], SL[4], SL[4], SL[0]])
    put_row_seq(img, 13, 12, [SL[0], OR[4], SL[4], SL[4], OR[3], SL[0]])
    put_row_seq(img, 13, 13, [SL[0], OR[3], SL[6], SL[3], OR[2], SL[0]])
    put_row_seq(img, 13, 14, [SL[0], OR[2], SL[2], SL[2], OR[1], SL[0]])
    hline(img, 14, 17, 15, SL[0])

    # 5. Four broad copper cups forming the paddlewheel
    # Top Cup (12 o'clock, x=11..20, y=1..8) - open 3/4 bowl catching cave drips
    hline(img, 13, 18, 1, OR[0])
    put_row_seq(img, 12, 2, [OR[0], OR[5], OR[5], OR[4], OR[4], OR[4], OR[3], OR[0]])
    put_row_seq(img, 11, 3, [OR[0], OR[5], OR[1], GL[5], GL[3], GL[3], OR[2], OR[2], OR[3], OR[0]])
    put_row_seq(img, 11, 4, [OR[0], OR[4], OR[1], OR[1], GL[2], GL[2], OR[2], OR[4], OR[4], OR[0]])
    put_row_seq(img, 11, 5, [OR[0], OR[4], OR[5], OR[5], OR[5], OR[4], OR[4], OR[4], OR[3], OR[0]])
    put_row_seq(img, 11, 6, [OR[0], OR[4], OR[4], OR[3], OR[3], OR[3], OR[2], OR[2], OR[1], OR[0]])
    put_row_seq(img, 12, 7, [OR[0], OR[3], OR[3], OR[2], OR[2], OR[1], OR[1], OR[0]])
    hline(img, 13, 18, 8, OR[0])

    # Right Cup (3 o'clock, x=18..24, y=8..16) - broad copper hood tipping downward
    hline(img, 19, 22, 8, OR[0])
    put_row_seq(img, 18, 9, [OR[0], OR[5], OR[5], OR[4], OR[4], OR[0]])
    put_row_seq(img, 18, 10, [OR[0], OR[5], OR[5], OR[4], OR[4], OR[3], OR[0]])
    put_row_seq(img, 18, 11, [OR[0], OR[4], OR[4], OR[4], OR[4], OR[3], OR[0]])
    put_row_seq(img, 18, 12, [OR[3], OR[4], OR[4], OR[4], OR[3], OR[2], OR[0]])
    put_row_seq(img, 18, 13, [OR[2], OR[3], OR[3], OR[2], OR[2], OR[1], OR[0]])
    put_row_seq(img, 18, 14, [OR[0], OR[3], OR[1], OR[1], OR[1], OR[2], OR[0]])
    put_row_seq(img, 19, 15, [OR[0], OR[1], OR[1], OR[0], OR[2], OR[0]])
    hline(img, 20, 23, 16, OR[0])

    # Left Cup (9 o'clock, x=7..13, y=8..16) - broad rising scoop with visible 3/4 rim
    hline(img, 8, 11, 8, OR[0])
    put_row_seq(img, 7, 9, [OR[0], OR[5], OR[1], OR[1], OR[3], OR[0]])
    put_row_seq(img, 7, 10, [OR[0], OR[5], OR[1], OR[1], OR[2], OR[4], OR[0]])
    put_row_seq(img, 7, 11, [OR[0], OR[5], OR[5], OR[5], OR[4], OR[4], OR[0]])
    put_row_seq(img, 7, 12, [OR[0], OR[4], OR[4], OR[3], OR[3], OR[2], OR[2]])
    put_row_seq(img, 7, 13, [OR[0], OR[4], OR[3], OR[3], OR[2], OR[2], OR[1]])
    put_row_seq(img, 7, 14, [OR[0], OR[3], OR[3], OR[2], OR[2], OR[1], OR[0]])
    put_row_seq(img, 8, 15, [OR[0], OR[2], OR[2], OR[1], OR[0]])
    hline(img, 9, 11, 16, OR[0])

    # Bottom Cup (6 o'clock, x=11..20, y=18..24) - lowest cup dipping into trough water
    hline(img, 13, 18, 18, OR[0])
    put_row_seq(img, 12, 19, [OR[0], OR[5], OR[5], OR[5], OR[4], OR[4], OR[3], OR[0]])
    put_row_seq(img, 11, 20, [OR[0], OR[4], OR[4], OR[4], OR[3], OR[3], OR[3], OR[2], OR[2], OR[0]])
    put_row_seq(img, 11, 21, [OR[0], OR[4], OR[4], OR[3], OR[3], OR[3], OR[2], OR[2], OR[1], OR[0]])
    put_row_seq(img, 11, 22, [OR[0], OR[3], OR[3], OR[3], OR[3], OR[2], OR[2], OR[1], OR[1], OR[0]])
    put_row_seq(img, 11, 23, [OR[0], OR[2], OR[2], OR[2], OR[1], OR[1], OR[1], OR[1], OR[1], OR[0]])

    # Water ripples wrapping around the submerged copper cup inside the black trough
    put_row_seq(img, 9, 24, [GL[3], GL[5], GL[4], OR[0], OR[0], GL[2], GL[2], GL[2], OR[0], OR[0], GL[3], GL[4], GL[2]])
    put_row_seq(img, 12, 25, [GL[5], GL[4], GL[4], GL[2], GL[2], GL[4], GL[3], GL[3]])

    # 6. Shallow front wall of black trough (x=5..26, y=26..29) occluding submerged base
    put(img, 5, 26, KU[0])
    hline(img, 6, 15, 26, KU[5])
    hline(img, 16, 22, 26, KU[4])
    hline(img, 23, 25, 26, KU[3])
    put(img, 26, 26, KU[0])

    put(img, 5, 27, KU[0])
    hline(img, 6, 10, 27, KU[3])
    put(img, 11, 27, KU[2])
    hline(img, 12, 18, 27, KU[3])
    put(img, 19, 27, KU[1])
    hline(img, 20, 25, 27, KU[2])
    put(img, 26, 27, KU[0])

    put(img, 6, 28, KU[0])
    hline(img, 7, 13, 28, KU[2])
    hline(img, 14, 24, 28, KU[1])
    put(img, 25, 28, KU[0])

    hline(img, 6, 25, 29, KU[0])

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main():
    random.seed(1632)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-giants-kneeling-pad", (32, 16), draw_giants_kneeling_pad()),
        ("fa-slate-map-cylinder", (32, 16), draw_slate_map_cylinder()),
        ("fa-cave-drip-pinwheel", (32, 32), draw_cave_drip_pinwheel()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()