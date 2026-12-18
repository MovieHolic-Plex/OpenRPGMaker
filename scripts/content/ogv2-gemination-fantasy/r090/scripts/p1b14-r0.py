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


def hex_to_rgba(hex_str, alpha=255):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


def col(ramp, idx):
    return hex_to_rgba(PALETTE[ramp][idx], 255)


ALLOWED_RGB = {
    (int(h.lstrip("#")[0:2], 16), int(h.lstrip("#")[2:4], 16), int(h.lstrip("#")[4:6], 16))
    for shades in PALETTE.values()
    for h in shades
}


def put_span(img, y, x0, colors):
    for i, c in enumerate(colors):
        if c is not None:
            img.putpixel((x0 + i, y), c)


def hrun(draw, x0, x1, y, color):
    if x0 <= x1:
        draw.line([(x0, y), (x1, y)], fill=color)


def validate_sprite(img, sprite_id, expected_size=(32, 16)):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def draw_perry_pear_presscake():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Contact shadow
    S0 = col("ink", 0)
    # Dark reed mat colors
    M0 = col("darkwood", 0)
    M1 = col("darkwood", 1)
    M2 = col("darkwood", 2)
    M3 = col("darkwood", 3)
    M4 = col("darkwood", 4)
    M5 = col("darkwood", 5)
    T1 = col("soil", 3)
    T2 = col("soil", 4)

    # Golden pressed pear pulp slab colors
    G0 = col("yellow", 0)
    G1 = col("yellow", 1)
    G2 = col("yellow", 2)
    G3 = col("yellow", 3)
    G4 = col("yellow", 4)
    G5 = col("yellow", 5)
    P1 = col("orange", 2)

    # Pear half (cut-side up) colors
    K0 = col("moss", 0)
    K1 = col("moss", 1)
    K2 = col("moss", 2)
    K3 = col("moss", 3)
    F0 = col("cream", 2)
    F1 = col("cream", 4)
    F2 = col("cream", 5)
    F3 = col("cream", 6)
    W0 = col("wood", 0)
    W2 = col("wood", 3)

    # 1. Soft opaque contact shadow under reed mat
    hrun(draw, 3, 29, 15, S0)
    draw.point([(30, 14), (30, 13)], fill=S0)

    # 2. Dark woven reed mat in 3/4 view (y=5..14, x=1..30 with frayed reed ends)
    draw.rectangle([2, 5, 29, 14], fill=M0)
    for y in (6, 8, 10, 12):
        left_c = M4 if y <= 8 else M3
        right_c = M3 if y <= 8 else M2
        hrun(draw, 3, 15, y, left_c)
        hrun(draw, 16, 28, y, right_c)
        # Frayed reed tips jutting out at left and right
        img.putpixel((1, y), M0)
        img.putpixel((2, y), M3)
        img.putpixel((29, y), M2)
        img.putpixel((30, y), M0)
        # Subtle reed node highlights
        img.putpixel((6 + (y % 4), y), M5 if y == 6 else M4)
        img.putpixel((23 - (y % 3), y), M2 if y >= 10 else M3)

    for y in (7, 9, 11):
        hrun(draw, 3, 15, y, M1)
        hrun(draw, 16, 28, y, M1)
        img.putpixel((8, y), M2)
        img.putpixel((21, y), M2)

    # Thick front reed bundle (y=13) + dark outline (y=14)
    hrun(draw, 3, 13, 13, M3)
    hrun(draw, 14, 23, 13, M2)
    hrun(draw, 24, 28, 13, M1)
    hrun(draw, 2, 29, 14, M0)

    # Vertical binding cords across reed stalks at x=4 and x=27
    for y in range(6, 14):
        img.putpixel((4, y), T2 if y % 2 == 0 else T1)
        img.putpixel((27, y), T1 if y % 2 == 0 else M5)

    # 3. Slab 1 (Left flat golden slab, askew counter-clockwise)
    put_span(img, 4, 11, [G0, G0, G0])
    put_span(img, 5, 8, [G0, G0, G0, G5, G4, G3, G0])
    put_span(img, 6, 5, [G0, G0, G0, G5, G5, G4, G4, G3, G3, G0])
    put_span(img, 7, 4, [G0, G5, G4, G4, G4, P1, G3, G3, G2, G3, G0])
    put_span(img, 8, 4, [G0, G4, G3, G3, G2, G3, P1, G3, G1, G1, G0])
    put_span(img, 9, 4, [G0, G2, G2, G3, G3, G2, G1, G1, G0, G0])
    put_span(img, 10, 4, [G0, G2, P1, G2, G1, G1, G0, G0])
    put_span(img, 11, 5, [G0, G0, G1, G1, G1, M1])
    put_span(img, 12, 7, [G0, G0, G0])

    # 4. Slab 2 (Right flat golden slab, askew clockwise)
    put_span(img, 4, 18, [G0, G0, G0])
    put_span(img, 5, 17, [G0, G5, G4, G4, G0, G0, G0])
    put_span(img, 6, 17, [G0, G4, G3, G3, G4, G4, G3, G0, G0, G0])
    put_span(img, 7, 17, [G0, G3, G3, P1, G3, G3, G4, G3, G3, G2, G0])
    put_span(img, 8, 17, [G0, G2, G2, G3, G2, G3, P1, G3, G3, G2, G0])
    put_span(img, 9, 18, [G0, G0, G2, G2, G3, G2, G2, G1, G1, G0])
    put_span(img, 10, 20, [G0, G0, G2, G1, G1, G1, G1, G0])
    put_span(img, 11, 22, [G1, G1, G1, G0, G0])
    put_span(img, 12, 22, [G0, G0, G0])

    # 5. Slab 3 (Center overlapping golden slab sitting askew across Slabs 1 & 2)
    put_span(img, 3, 10, [G0, G0, G0, G0, G0, G0])
    put_span(img, 4, 9, [G0, G5, G5, G4, G4, G4, G4, G0, G0, G0, G0, G0, G0])
    put_span(img, 5, 9, [G0, G5, G4, G4, G3, P1, G3, G4, G4, G3, G3, G3, G2, G0])
    put_span(img, 6, 8, [G0, G4, G4, G3, G3, G3, G3, G2, G3, P1, G3, G3, G2, G1, G0])
    put_span(img, 7, 8, [G0, G3, G3, P1, G3, G3, G3, G3, G3, G2, G3, G2, G2, G1, G0])
    put_span(img, 8, 8, [G0, G2, G2, P1, G2, G2, G2, G3, G2, G2, G2, G2, G2, G1, G0])
    put_span(img, 9, 8, [G0, G2, G1, G2, G1, G1, G1, G2, G1, P1, G1, G1, G1, G0])
    put_span(img, 10, 9, [G0, G0, G0, G0, G0, G0, G1, G1, G1, G1, G1, G0])
    put_span(img, 11, 15, [G0, G0, G0, G0, G0])

    # 6. Pear half resting cut-side up on top of Slab 3
    put_span(img, 1, 12, [K0, K0, K0, K0])
    put_span(img, 2, 11, [K0, F3, F3, F2, F2, K0, K0, K0, None, W0])
    put_span(img, 3, 11, [K0, F3, F2, W0, F0, F2, F2, F1, K0, W2])
    put_span(img, 4, 11, [K0, F2, F2, F0, F1, F1, F1, K2, K0])
    put_span(img, 5, 11, [K0, K3, K3, K2, K2, K2, K1, K0])
    put_span(img, 6, 12, [K0, K0, K0, K0, K0, G2])

    return img


def draw_breadboat_soup_tureen():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    S0 = col("ink", 0)
    # Rye loaf crust & cut crumb colors
    B0 = col("wood", 0)
    B1 = col("wood", 1)
    B2 = col("wood", 2)
    B3 = col("wood", 3)
    B4 = col("wood", 4)
    B5 = col("wood", 5)
    B6 = col("cedar", 5)
    C4 = col("cedar", 3)
    C5 = col("cedar", 4)

    # Orange soup pool colors
    O1 = col("orange", 1)
    O2 = col("orange", 2)
    O3 = col("orange", 3)
    O4 = col("orange", 4)
    O5 = col("orange", 5)

    # Cream curl colors
    R1 = col("cream", 3)
    R2 = col("cream", 5)
    R3 = col("cream", 6)

    # 1. Contact shadow beneath flat bottom crust
    hrun(draw, 6, 26, 15, S0)
    draw.point([(27, 14)], fill=S0)

    # 2. Rye breadboat silhouette with rising pointed ends & flat bottom crust (y=14)
    poly_loaf = [
        (2, 1), (3, 1), (5, 2), (26, 2), (28, 1), (29, 1),
        (30, 3), (30, 4), (29, 7), (28, 10), (27, 12), (25, 14),
        (6, 14), (4, 12), (3, 10), (2, 7), (1, 4), (1, 3),
    ]
    draw.polygon(poly_loaf, fill=B3, outline=B0)

    # Clean outer silhouette & rising pointed prows row-by-row
    put_span(img, 1, 2, [B0, B0])
    put_span(img, 1, 28, [B0, B0])

    put_span(img, 2, 1, [B0, B5, B4, B0])
    hrun(draw, 5, 26, 2, B0)
    put_span(img, 2, 27, [B0, B4, B3, B0])

    # Back bread rim & rising prow inner slopes (y=3)
    put_span(img, 3, 1, [B0, B5, B5, B4, B5])
    hrun(draw, 6, 15, 3, B5)
    hrun(draw, 16, 25, 3, B4)
    # Inner cut crumb along back wall
    hrun(draw, 8, 16, 3, C5)
    hrun(draw, 17, 23, 3, C4)
    put_span(img, 3, 26, [B4, B4, B3, B2, B0])

    # Row y=4: recessed soup top under overhanging bread wall
    put_span(img, 4, 1, [B0, B5, B4, B4, C5, C4])
    hrun(draw, 7, 15, 4, O1)
    hrun(draw, 16, 24, 4, O2)
    put_span(img, 4, 25, [C4, C5, B3, B3, B2, B0])

    # Row y=5: soup pool widens toward pointed ends
    put_span(img, 5, 2, [B0, B4, B4, C5])
    put_span(img, 5, 6, [O1, O2])
    hrun(draw, 8, 19, 5, O4)
    hrun(draw, 20, 25, 5, O3)
    img.putpixel((25, 5), O2)
    put_span(img, 5, 26, [C5, B3, B2, B0])

    # Row y=6: widest part of pointed soup pool
    put_span(img, 6, 2, [B0, B4, C5])
    img.putpixel((5, 6), O2)
    hrun(draw, 6, 18, 6, O4)
    hrun(draw, 19, 25, 6, O3)
    img.putpixel((26, 6), O2)
    put_span(img, 6, 27, [C4, B2, B0])

    # Row y=7: soup pool mid-lower
    put_span(img, 7, 2, [B0, B4, C5])
    img.putpixel((5, 7), O3)
    hrun(draw, 6, 17, 7, O4)
    hrun(draw, 18, 25, 7, O3)
    img.putpixel((26, 7), O2)
    put_span(img, 7, 27, [C4, B2, B0])

    # Row y=8: soup pool tapering inward
    put_span(img, 8, 3, [B0, B4, C5])
    hrun(draw, 6, 16, 8, O4)
    hrun(draw, 17, 24, 8, O3)
    img.putpixel((25, 8), O2)
    put_span(img, 8, 26, [C5, B2, B0])

    # Row y=9: front edge of orange soup meeting inner cut crumb
    put_span(img, 9, 3, [B0, B4, B5, C5])
    hrun(draw, 7, 15, 9, O4)
    hrun(draw, 16, 23, 9, O3)
    img.putpixel((24, 9), O2)
    put_span(img, 9, 25, [C5, B3, B2, B0])

    # Warm soup surface sheen on left
    put_span(img, 6, 8, [O5, O5])
    img.putpixel((7, 7), O5)

    # 3. Spiral curl of cream floating in the orange soup (x=13..19, y=5..9)
    put_span(img, 5, 14, [R2, R3, R3, R3, R2])
    put_span(img, 6, 13, [R3, O3, O2, O2, O2, O2, R2])
    put_span(img, 7, 13, [R3, O4, R2, R3, O3, O3, R3])
    put_span(img, 8, 13, [R2, O4, O3, O3, R3, R3])
    put_span(img, 9, 14, [R2, R1])

    # 4. Front cut rye rim (y=10) & crusty scored front belly (y=11..13) on flat crust (y=14)
    put_span(img, 10, 3, [B0, B4, B5, C5])
    hrun(draw, 7, 16, 10, B6)
    hrun(draw, 17, 24, 10, C5)
    put_span(img, 10, 25, [B4, B3, B2, B0])

    # Row y=11: upper front crust face
    put_span(img, 11, 4, [B0, B4, B4])
    hrun(draw, 7, 15, 11, B4)
    hrun(draw, 16, 23, 11, B3)
    put_span(img, 11, 24, [B2, B2, B1, B0])

    # Row y=12: mid front crust face
    put_span(img, 12, 4, [B0, B3, B3])
    hrun(draw, 7, 14, 12, B3)
    hrun(draw, 15, 24, 12, B2)
    put_span(img, 12, 25, [B1, B1, B0])

    # Row y=13: dark baked lower crust resting flat
    put_span(img, 13, 5, [B0, B2])
    hrun(draw, 7, 13, 13, B2)
    hrun(draw, 14, 25, 13, B1)
    img.putpixel((26, 13), B0)

    # Row y=14: dead-flat bottom crust outline
    hrun(draw, 6, 25, 14, B0)

    # Diagonal baker's score slashes across front rye crust
    for sx, hi, mid in ((8, B6, B5), (15, B6, B5), (21, C5, B4)):
        img.putpixel((sx, 11), hi)
        img.putpixel((sx + 1, 11), mid)
        img.putpixel((sx + 1, 12), mid)
        img.putpixel((sx + 2, 12), B1)

    return img


def draw_boiled_beet_basket():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    S0 = col("ink", 0)
    # Straw sieve colors
    T0 = col("straw", 0)
    T1 = col("straw", 1)
    T2 = col("straw", 2)
    T3 = col("straw", 3)
    T4 = col("straw", 4)
    T5 = col("straw", 5)

    # Burgundy beets & concentric pale ring colors
    V0 = col("maple", 0)
    V1 = col("maple", 1)
    V2 = col("red", 1)
    V3 = col("pink", 1)
    V4 = col("pink", 2)
    P4 = col("pink", 4)
    P5 = col("pink", 5)
    G1 = col("moss", 1)
    G2 = col("moss", 2)

    # 1. Contact shadow beneath shallow sieve
    hrun(draw, 8, 25, 15, S0)
    draw.point([(25, 14), (26, 14)], fill=S0)

    # 2. Sieve back rim, side handles, and dark perforated interior mesh
    draw.rectangle([3, 5, 28, 10], fill=T1, outline=T0)
    for y in range(6, 10):
        for x in range(4, 28):
            img.putpixel((x, y), T0 if (x + y) % 2 == 0 else T1)

    # Braided outer back/side straw rim visible around beets
    put_span(img, 5, 3, [T0, T0])
    put_span(img, 5, 27, [T0, T0])
    for y in (6, 7, 8):
        img.putpixel((3, y), T4 if y == 6 else T3)
        img.putpixel((28, y), T2 if y == 6 else T1)

    # Small woven side loop handles (x=1..2 and x=29..30, y=6..10)
    img.putpixel((2, 6), T0)
    img.putpixel((29, 6), T0)
    for idx, y in enumerate((7, 8, 9)):
        img.putpixel((1, y), T0)
        img.putpixel((2, y), [T4, T3, T2][idx])
        img.putpixel((29, y), [T3, T2, T1][idx])
        img.putpixel((30, y), T0)
    img.putpixel((2, 10), T0)
    img.putpixel((29, 10), T0)

    # 3. Beet 2: Back-center plump whole burgundy beet (x=8..16, y=0..7)
    put_span(img, 0, 11, [V0, G1])
    put_span(img, 1, 10, [V0, V0, G2, V0, V0])
    put_span(img, 2, 9, [V0, V4, P4, V4, V3, V2, V0])
    put_span(img, 3, 8, [V0, V4, P5, V4, V3, V3, V2, V1, V0])
    put_span(img, 4, 8, [V0, V3, V4, V3, V2, V2, V1, V1, V0])
    put_span(img, 5, 8, [V0, V3, V3, V2, V2, V1, V1, V1, V0])
    put_span(img, 6, 9, [V0, V2, V2, V1, V1, V1, V0])
    put_span(img, 7, 10, [V0, V0, V0, V0, V0])

    # 4. Beet 1: Left plump whole burgundy beet (x=3..10, y=1..9)
    put_span(img, 1, 4, [V0, G1])
    put_span(img, 2, 4, [V0, G2, V0, V0, V0])
    put_span(img, 3, 4, [V0, V4, P4, V4, V3, V0])
    put_span(img, 4, 3, [V0, V4, P5, V4, V3, V2, V1, V0])
    put_span(img, 5, 3, [V0, V3, V4, V3, V2, V2, V1, V0])
    put_span(img, 6, 3, [V0, V3, V3, V2, V2, V1, V1, V0])
    put_span(img, 7, 3, [V0, V2, V2, V2, V1, V1, V1, V0])
    put_span(img, 8, 4, [V0, V2, V1, V1, V1, V0])
    put_span(img, 9, 5, [V0, V0, V0, V0])

    # 5. Beet 3: Right plump whole burgundy beet (x=20..27, y=2..9)
    put_span(img, 2, 22, [V0, V0, V0, V0, G1, V0])
    put_span(img, 3, 21, [V0, V4, P4, V3, V2, V0])
    put_span(img, 4, 20, [V0, V4, P4, V4, V3, V2, V1, V0])
    put_span(img, 5, 20, [V0, V3, V4, V3, V2, V1, V1, V0])
    put_span(img, 6, 20, [V0, V3, V2, V2, V2, V1, V1, V0])
    put_span(img, 7, 20, [V0, V2, V2, V1, V1, V1, V1, V0])
    put_span(img, 8, 21, [V0, V2, V1, V1, V1, V0])
    put_span(img, 9, 22, [V0, V0, V0, V0])

    # 6. Split beet half showing concentric pale rings above the near rim (x=12..20, y=3..9)
    put_span(img, 3, 14, [V0, V0, V0, V0, V0])
    put_span(img, 4, 13, [V0, P5, P5, P5, P5, P4, V0])
    put_span(img, 5, 12, [V0, P5, V4, V4, V4, V4, V3, P4, V0])
    put_span(img, 6, 12, [V0, P5, V4, P5, P5, P4, V3, P4, V0])
    put_span(img, 7, 12, [V0, P4, V4, V3, V3, V3, V3, P4, V0])
    put_span(img, 8, 12, [V0, V2, P4, P5, P5, P4, V2, V1, V0])
    put_span(img, 9, 13, [V0, V2, V2, V1, V1, V1, V0])

    # 7. Near braided straw rim (y=9..10) & shallow perforated woven sieve front (y=11..14)
    put_span(img, 9, 3, [T0, T5, T4])
    put_span(img, 9, 26, [T3, T2, T0])

    # Braided near rim across y=10 with diagonal wrap accents
    img.putpixel((3, 10), T0)
    for x in range(4, 28):
        if x < 16:
            c = T3 if x % 3 == 0 else (T5 if x < 11 else T4)
        else:
            c = T2 if x % 3 == 0 else (T4 if x < 21 else T3)
        img.putpixel((x, 10), c)
    img.putpixel((28, 10), T0)

    # Row y=11: shadow groove directly below near rim
    img.putpixel((4, 11), T0)
    for x in range(5, 27):
        img.putpixel((x, 11), T2 if (x < 16 and x % 2 == 1) else T1)
    img.putpixel((27, 11), T0)

    # Row y=12: shallow woven sieve mesh (alternating straw & sieve pores)
    img.putpixel((5, 12), T0)
    for x in range(6, 26):
        if x % 2 == 1:
            img.putpixel((x, 12), T0 if x >= 15 else T1)
        else:
            img.putpixel((x, 12), T4 if x < 12 else (T3 if x < 20 else T2))
    img.putpixel((26, 12), T0)

    # Row y=13: offset woven sieve mesh curving into shallow base
    img.putpixel((6, 13), T0)
    for x in range(7, 25):
        if x % 2 == 0:
            img.putpixel((x, 13), T0 if x >= 14 else T1)
        else:
            img.putpixel((x, 13), T3 if x < 15 else T2)
    img.putpixel((25, 13), T0)

    # Row y=14: bottom outline of shallow straw sieve
    hrun(draw, 7, 24, 14, T0)

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(1632)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-perry-pear-presscake": draw_perry_pear_presscake(),
        "fa-breadboat-soup-tureen": draw_breadboat_soup_tureen(),
        "fa-boiled-beet-basket": draw_boiled_beet_basket(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, expected_size=(32, 16))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()