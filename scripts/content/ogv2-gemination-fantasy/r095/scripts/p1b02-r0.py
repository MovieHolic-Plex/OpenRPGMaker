import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

RAW_PALETTE = {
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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in RAW_PALETTE.items()}
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(draw: ImageDraw.ImageDraw, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x1 <= x2:
        draw.line([(x1, y), (x2, y)], fill=color)


def vline(draw: ImageDraw.ImageDraw, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    if y1 <= y2:
        draw.line([(x, y1), (x, y2)], fill=color)


def rect(
    draw: ImageDraw.ImageDraw,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    fill: tuple[int, int, int, int] | None = None,
    outline: tuple[int, int, int, int] | None = None,
) -> None:
    draw.rectangle([x1, y1, x2, y2], fill=fill, outline=outline)


def draw_wax_sealed_pumpkin_flask() -> Image.Image:
    random.seed(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    G = PAL["green"]
    W = PAL["cream"]
    C = PAL["cedar"]
    SH0, SH1 = PAL["ink"][0], PAL["ink"][1]

    # 1. Soft opaque contact shadow beneath scalloped pumpkin base
    hline(draw, 6, 25, 28, SH1)
    hline(draw, 7, 24, 29, SH0)
    hline(draw, 11, 20, 30, SH0)
    px(img, 5, 27, SH1)
    px(img, 26, 27, SH1)
    px(img, 9, 30, SH1)
    px(img, 22, 30, SH1)

    # 2. Flattened 3/4 top-down green glass pumpkin body (5 deep lobes + top shoulder plane)
    lobes = [
        (7.0, 18.5, 4.25, 8.0),   # Lobe 0: far-left
        (10.5, 18.5, 4.0, 9.8),   # Lobe 1: front-left
        (15.5, 18.8, 4.35, 10.4), # Lobe 2: center-front
        (20.5, 18.5, 4.0, 9.8),   # Lobe 3: front-right
        (24.0, 18.5, 4.25, 8.0),  # Lobe 4: far-right
    ]

    mask = [[False] * 32 for _ in range(32)]
    for y in range(8, 30):
        for x in range(2, 30):
            in_lobe = False
            for cx, cy, rx, ry in lobes:
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    in_lobe = True
                    break
            in_shoulder = ((x - 15.5) / 11.4) ** 2 + ((y - 15.0) / 6.2) ** 2 <= 1.0
            if in_lobe or in_shoulder:
                mask[y][x] = True

    def groove_a(y: int) -> int:
        if y <= 11:
            return 8
        if y <= 16:
            return 7
        if y <= 21:
            return 6
        return 7

    def groove_b(y: int) -> int:
        if y <= 15:
            return 12
        if y <= 22:
            return 11
        return 12

    def groove_c(y: int) -> int:
        if y <= 15:
            return 19
        if y <= 22:
            return 20
        return 19

    def groove_d(y: int) -> int:
        if y <= 11:
            return 23
        if y <= 16:
            return 24
        if y <= 21:
            return 25
        return 24

    # Fill interior of pumpkin glass by lobe and 3/4 top-shoulder plane
    for y in range(8, 30):
        for x in range(2, 30):
            if not mask[y][x]:
                continue
            ga, gb, gc, gd = groove_a(y), groove_b(y), groove_c(y), groove_d(y)

            if x < ga:
                # Lobe 0 (far-left)
                col = G[4] if (y <= 15 and x <= 6) else (G[3] if x <= 5 else G[2])
                if y >= 24:
                    col = G[1]
            elif x < gb:
                # Lobe 1 (front-left, strongly lit)
                if y <= 14:
                    col = G[4]
                elif x <= ga + 2 and y <= 23:
                    col = G[4]
                elif x <= gb - 2 and y <= 25:
                    col = G[3]
                else:
                    col = G[2]
                if y >= 26:
                    col = G[1]
            elif x <= gc:
                # Lobe 2 (center-front)
                if x <= gb + 2 and y <= 24:
                    col = G[4]
                elif x <= 16 and y <= 25:
                    col = G[3]
                elif x <= 18 and y <= 26:
                    col = G[2]
                else:
                    col = G[1]
                if y >= 27:
                    col = G[1]
            elif x < gd:
                # Lobe 3 (front-right, shaded with glass ridge)
                if y <= 13 and x <= 22:
                    col = G[3]
                elif x == gc + 1 and y <= 23:
                    col = G[3]
                elif x <= gd - 2 and y <= 25:
                    col = G[2]
                else:
                    col = G[1]
                if y >= 26:
                    col = G[1]
            else:
                # Lobe 4 (far-right, deep emerald shadow)
                if x == gd + 1 and 13 <= y <= 21:
                    col = G[2]
                elif y <= 13 and x <= 25:
                    col = G[2]
                else:
                    col = G[1]
            px(img, x, y, col)

    # Carve deep vertical pumpkin rib grooves + shading flanks
    for y in range(10, 28):
        for gx, lit_shade in (
            (groove_a(y), G[4]),
            (groove_b(y), G[4]),
            (groove_c(y), G[3]),
            (groove_d(y), G[2]),
        ):
            if mask[y][gx]:
                px(img, gx, y, G[0] if y >= 12 else G[1])
                if mask[y][gx - 1] and y >= 13:
                    px(img, gx - 1, y, G[1])
                if mask[y][gx + 1] and 13 <= y <= 23:
                    px(img, gx + 1, y, lit_shade)

    # Radial 3/4 top-shoulder rib creases fanning out from neck
    for rx, ry in [(5, 13), (6, 12), (7, 12), (8, 11)]:
        if mask[ry][rx]:
            px(img, rx, ry, G[1])
    for rx, ry in [(26, 13), (25, 12), (24, 12), (23, 11)]:
        if mask[ry][rx]:
            px(img, rx, ry, G[0])

    # Specular glass highlights on top-left shoulder domes and front rib crests
    for hx, hy in [
        (7, 10), (8, 10), (9, 10),
        (5, 14), (4, 15), (4, 16), (4, 17),
        (8, 13), (8, 14), (8, 15), (7, 17), (7, 18), (7, 19),
        (13, 21), (13, 22), (13, 23),
    ]:
        if mask[hy][hx]:
            px(img, hx, hy, G[5])

    # Translucent glass bottom-meniscus bounce highlights
    for bx, by, bc in [
        (5, 24, G[3]),
        (9, 26, G[4]), (10, 26, G[3]),
        (14, 27, G[4]), (15, 27, G[4]), (16, 27, G[3]),
        (21, 26, G[3]), (22, 26, G[2]),
    ]:
        if mask[by][bx]:
            px(img, bx, by, bc)

    # Enforce watertight dark-green glass outline (G[0]) around outer perimeter
    for y in range(8, 30):
        for x in range(2, 30):
            if not mask[y][x]:
                continue
            if not (mask[y - 1][x] and mask[y + 1][x] and mask[y][x - 1] and mask[y][x + 1]):
                px(img, x, y, G[0])

    # Cast shadows from heavy wax drips onto green glass shoulder/belly
    for sx, sy in [
        (9, 17), (10, 17), (11, 16),
        (12, 20), (13, 21), (14, 21), (15, 20), (16, 19), (16, 18),
        (17, 17), (18, 17), (19, 16),
        (21, 16), (22, 16), (23, 15),
    ]:
        if mask[sy][sx]:
            px(img, sx, sy, G[0] if sy <= 18 else G[1])

    # 3. Heavy cap of cream wax coating neck and dripping over front shoulder
    wax_rows = {
        5:  (11, [W[0]] * 10),
        6:  (10, [W[0], W[5], W[5], W[5], W[5], W[4], W[4], W[4], W[3], W[3], W[0]]),
        7:  (9,  [W[0], W[6], W[6], W[5], W[4], W[4], W[4], W[4], W[4], W[3], W[3], W[2], W[0]]),
        8:  (8,  [W[0], W[6], W[6], W[5], W[5], W[5], W[5], W[4], W[4], W[4], W[3], W[3], W[2], W[2], W[0]]),
        9:  (8,  [W[0], W[6], W[5], W[5], W[6], W[5], W[5], W[4], W[4], W[4], W[3], W[3], W[2], W[1], W[0]]),
        10: (8,  [W[0], W[5], W[5], W[5], W[5], W[4], W[4], W[4], W[3], W[3], W[3], W[2], W[2], W[1], W[0]]),
        11: (8,  [W[0], W[5], W[5], W[4], W[5], W[5], W[4], W[3], W[3], W[3], W[2], W[2], W[1], W[1], W[0]]),
        12: (8,  [W[0], W[5], W[4], W[2], W[5], W[5], W[4], W[3], W[1], W[4], W[3], W[2], W[3], W[2], W[1], W[0]]),
    }
    for wy, (wx0, cols) in wax_rows.items():
        for i, c in enumerate(cols):
            px(img, wx0 + i, wy, c)

    # Distinct thick wax drips pouring down over front shoulder ribs
    # Drip A (left shoulder: x=8..11, y=13..16)
    for dy, cols in [
        (13, [W[0], W[5], W[3], W[0]]),
        (14, [W[0], W[5], W[3], W[0]]),
        (15, [W[0], W[4], W[2], W[0]]),
    ]:
        for i, c in enumerate(cols):
            px(img, 8 + i, dy, c)
    hline(draw, 9, 10, 16, W[0])

    # Drip C (center-right shoulder: x=16..19, y=13..16)
    for dy, cols in [
        (13, [W[0], W[4], W[3], W[1], W[0]]),
        (14, [W[0], W[4], W[2], W[1], W[0]]),
        (15, [W[0], W[3], W[2], W[0]]),
    ]:
        for i, c in enumerate(cols):
            px(img, 16 + i, dy, c)
    hline(draw, 17, 18, 16, W[0])

    # Drip D (right shoulder: x=20..23, y=13..15)
    for dy, cols in [
        (13, [W[0], W[3], W[2], W[0]]),
        (14, [W[0], W[2], W[1], W[0]]),
    ]:
        for i, c in enumerate(cols):
            px(img, 20 + i, dy, c)
    hline(draw, 21, 22, 15, W[0])

    # Drip B (main heavy front-shoulder drip with bulbous wax bead: x=11..16, y=13..20)
    for dy, wx0, cols in [
        (13, 11, [W[0], W[5], W[5], W[4], W[3], W[0]]),
        (14, 11, [W[0], W[5], W[4], W[4], W[2], W[0]]),
        (15, 12, [W[0], W[5], W[4], W[2], W[0]]),
        (16, 11, [W[0], W[5], W[5], W[4], W[2], W[0]]),
        (17, 11, [W[0], W[6], W[5], W[4], W[2], W[0]]),
        (18, 11, [W[0], W[5], W[4], W[3], W[1], W[0]]),
        (19, 12, [W[0], W[3], W[2], W[0]]),
    ]:
        for i, c in enumerate(cols):
            px(img, wx0 + i, dy, c)
    hline(draw, 13, 14, 20, W[0])

    # 4. Short square wooden/cork stopper on top (3/4 top plane + short vertical block face)
    hline(draw, 13, 18, 1, C[0])
    # Square top plane (y=2..4)
    for sy, cols in [
        (2, [C[0], C[5], C[5], C[5], C[4], C[4], C[4], C[0]]),
        (3, [C[0], C[5], C[5], C[4], C[4], C[4], C[3], C[0]]),
        (4, [C[0], C[5], C[5], C[5], C[5], C[4], C[3], C[0]]),
    ]:
        for i, c in enumerate(cols):
            px(img, 12 + i, sy, c)
    # Short vertical front block face (y=5..6)
    for sy, cols in [
        (5, [C[0], C[3], C[3], C[2], C[2], C[1], C[1], C[0]]),
        (6, [C[0], C[3], C[2], C[2], C[2], C[1], C[1], C[0]]),
    ]:
        for i, c in enumerate(cols):
            px(img, 12 + i, sy, c)
    # Snug wax socket crease around square stopper base
    hline(draw, 12, 19, 7, C[0])
    px(img, 11, 7, W[6])
    px(img, 20, 7, W[2])

    return img


def draw_pink_clay_pigment_loaf() -> Image.Image:
    random.seed(202)
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))

    P = PAL["pink"]
    K = PAL["kinari"]
    SH = PAL["ink"][0]

    # Hand-crafted 16x16 pixel map:
    # Squat rose-clay lump in strict 3/4 view:
    # - Top plane (y=1..6) with concave thumb-flattened hollow (y=3..5, x=4..10)
    # - Earthy rose-clay exterior (P[0..3] + dusty K[2..3])
    # - Freshly chipped front-right corner (x=7..12, y=6..11) exposing brighter pink interior (P[4..5])
    # - Tiny bright pink chipped crumb at (13, 12) + opaque contact shadow (y=13..14)
    cmap = {
        ".": None,
        "s": SH,
        "0": P[0],
        "1": P[1],
        "2": P[2],
        "3": P[3],
        "4": P[4],
        "5": P[5],
        "k": K[2],
        "K": K[3],
    }

    grid = [
        "................",  # 0
        "....00000000....",  # 1: top-back outline
        "..00KK3333k200..",  # 2: lit top-left rounded clay rim
        ".03K11222223220.",  # 3: top plane + shaded upper-left wall of thumb hollow
        ".031223333k2210.",  # 4: flattened thumb depression floor catching top-left light
        ".03212333KK2110.",  # 5: lower-right lit wall of thumb hollow
        ".033K333k21540..",  # 6: raised front clay lip + top notch of chipped corner
        ".03322k2155540..",  # 7: front clay face + bright pink exposed interior
        ".0322221155440..",  # 8: jagged dark fracture cliff + bright pink facet
        ".022k221455430..",  # 9: mid-lower loaf + vivid pink chipped interior
        ".0212211444320..",  # 10: lower clay belly + bottom bevel of chip
        "..011111233100..",  # 11: rounded squat base + top outline of crumb
        "..s011111210050.",  # 12: lower edge + bright pink crumb at x=13
        "...s0000000ss0s.",  # 13: bottom outline + crumb shadow
        "....ssssssss....",  # 14: soft opaque contact shadow
        "................",  # 15
    ]

    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            col = cmap[ch]
            if col is not None:
                px(img, x, y, col)

    return img


def _draw_single_glove(
    img: Image.Image,
    draw: ImageDraw.ImageDraw,
    fx0: int,
    oy: int,
    thumb_side: str,
    dye_depths: tuple[int, int, int, int],
) -> None:
    NV = PAL["navy"]
    BL = PAL["blue"]
    SL = PAL["soil"]
    KN = PAL["kinari"]
    YL = PAL["yellow"]

    # 4 broad fingers across 13px span [fx0 .. fx0+12]:
    # Columns: [0]=outline, [1,2]=f0, [3]=seam, [4,5]=f1, [6]=seam, [7,8]=f2, [9]=seam, [10,11]=f3, [12]=outline
    if thumb_side == "left":
        # Left glove: index on left (f0), middle (f1), ring (f2), pinky on right (f3)
        top_offsets = (1, 0, 1, 2)
    else:
        # Right glove: pinky on left (f0), ring (f1), middle (f2), index on right (f3)
        top_offsets = (2, 1, 0, 1)

    palm_top = oy + 7
    wrist_y = oy + 11
    cuff_y = oy + 12

    # Draw 4 fingers (y from finger top down to palm_top)
    finger_cols = [(1, 2), (4, 5), (7, 8), (10, 11)]
    for fi, (c1, c2) in enumerate(finger_cols):
        ftop = oy + top_offsets[fi]
        dye_end = ftop + dye_depths[fi]
        x1, x2 = fx0 + c1, fx0 + c2

        # Rounded 3/4 fingertip top outline
        hline(draw, x1, x2, ftop, NV[0])

        for y in range(ftop + 1, palm_top + 1):
            if y <= dye_end:
                # Indigo-dipped fingertip with 3/4 top-cap sheen
                if y == ftop + 1:
                    left_c = NV[5] if fi <= 2 else NV[4]
                    right_c = NV[3] if fi <= 2 else NV[2]
                else:
                    left_c = NV[3] if fi <= 2 else NV[2]
                    right_c = NV[2] if fi <= 1 else NV[1]
            elif y == dye_end + 1:
                # Damp organic vat-dye bleed transition into leather
                left_c = BL[1] if (fi + y) % 2 == 0 else NV[1]
                right_c = SL[2] if fi <= 1 else SL[1]
            else:
                # Lower leather finger shaft
                left_c = SL[4] if fi <= 2 else SL[3]
                right_c = SL[3] if fi <= 1 else SL[2]

            px(img, x1, y, left_c)
            px(img, x2, y, right_c)

    # Outer finger outlines & dark inter-finger grooves
    for fi in range(4):
        ftop = oy + top_offsets[fi]
        dye_end = ftop + dye_depths[fi]
        if fi == 0:
            for y in range(ftop + 1, palm_top + 1):
                px(img, fx0, y, NV[0] if y <= dye_end + 1 else SL[0])
        if fi == 3:
            for y in range(ftop + 1, palm_top + 1):
                px(img, fx0 + 12, y, NV[0] if y <= dye_end + 1 else SL[0])
        if fi < 3:
            gtop = oy + max(top_offsets[fi], top_offsets[fi + 1])
            gdye = max(ftop + dye_depths[fi], oy + top_offsets[fi + 1] + dye_depths[fi + 1])
            gx = fx0 + 3 * (fi + 1)
            px(img, gx, gtop, NV[0])
            for y in range(gtop + 1, palm_top):
                px(img, gx, y, NV[0] if y <= gdye else SL[1])
            # Finger-crotch dimple where fingers join palm
            px(img, gx, palm_top, SL[1])

    # Broad leather palm (palm_top+1 .. wrist_y-1)
    for dy, y in enumerate(range(palm_top + 1, wrist_y)):
        # Subtle taper at lower palm before wrist gather
        x_start = fx0
        x_end = fx0 + 12
        px(img, x_start, y, SL[0])
        px(img, x_end, y, SL[0])
        for ix in range(x_start + 1, x_end):
            rel = ix - fx0
            if rel <= 3:
                c = SL[5] if dy <= 1 else SL[4]
            elif rel <= 7:
                c = SL[4] if dy <= 1 else SL[3]
            elif rel <= 9:
                c = SL[3]
            else:
                c = SL[2] if dy <= 1 else SL[1]
            px(img, ix, y, c)

    # Forward-facing palm crease & thumb-pad sheen
    if thumb_side == "left":
        px(img, fx0 + 2, palm_top + 1, KN[3])
        px(img, fx0 + 4, palm_top + 2, SL[2])
        px(img, fx0 + 5, palm_top + 3, SL[1])
        # Tiny indigo dye fleck on leather palm
        px(img, fx0 + 8, palm_top + 1, NV[2])
    else:
        px(img, fx0 + 3, palm_top + 1, KN[3])
        px(img, fx0 + 8, palm_top + 2, SL[1])
        px(img, fx0 + 7, palm_top + 3, SL[1])
        px(img, fx0 + 5, palm_top + 1, NV[2])

    # Side thumb pointing up-outward with indigo-stained thumbtip
    ty = oy + 6
    if thumb_side == "left":
        tx = fx0 - 2  # occupies tx (outline), tx+1..tx+2 (2px thumb), tx+3 (crease)
        hline(draw, tx + 1, tx + 2, ty, NV[0])
        # Indigo thumbtip (2 rows)
        px(img, tx, ty + 1, NV[0])
        px(img, tx + 1, ty + 1, NV[5])
        px(img, tx + 2, ty + 1, NV[3])
        px(img, tx + 3, ty + 1, NV[0])

        px(img, tx, ty + 2, NV[0])
        px(img, tx + 1, ty + 2, NV[3])
        px(img, tx + 2, ty + 2, BL[1])
        px(img, tx + 3, ty + 2, SL[1])

        # Leather thumb base curving into palm
        px(img, tx, ty + 3, SL[0])
        px(img, tx + 1, ty + 3, SL[5])
        px(img, tx + 2, ty + 3, SL[4])
        px(img, tx + 3, ty + 3, SL[1])

        px(img, tx, ty + 4, SL[0])
        px(img, tx + 1, ty + 4, SL[4])
        px(img, tx + 2, ty + 4, SL[3])
        px(img, tx + 3, ty + 4, SL[2])

        hline(draw, tx + 1, tx + 2, ty + 5, SL[0])
    else:
        tx = fx0 + 11  # tx (crease), tx+1..tx+2 (2px thumb), tx+3 (right outline)
        hline(draw, tx + 1, tx + 2, ty, NV[0])
        # Indigo thumbtip (2 rows, shaded right side)
        px(img, tx, ty + 1, NV[0])
        px(img, tx + 1, ty + 1, NV[4])
        px(img, tx + 2, ty + 1, NV[2])
        px(img, tx + 3, ty + 1, NV[0])

        px(img, tx, ty + 2, SL[1])
        px(img, tx + 1, ty + 2, BL[1])
        px(img, tx + 2, ty + 2, NV[1])
        px(img, tx + 3, ty + 2, NV[0])

        # Leather thumb base curving into right palm
        px(img, tx, ty + 3, SL[1])
        px(img, tx + 1, ty + 3, SL[3])
        px(img, tx + 2, ty + 3, SL[2])
        px(img, tx + 3, ty + 3, SL[0])

        px(img, tx, ty + 4, SL[1])
        px(img, tx + 1, ty + 4, SL[2])
        px(img, tx + 2, ty + 4, SL[1])
        px(img, tx + 3, ty + 4, SL[0])

        hline(draw, tx + 1, tx + 2, ty + 5, SL[0])

    # Pinched wrist gather (11px wide: fx0+1 .. fx0+11) right above flared cuff
    px(img, fx0 + 1, wrist_y, SL[0])
    for ix, c in enumerate([SL[3], SL[3], SL[2], SL[2], SL[1], SL[2], SL[2], SL[1], SL[1]]):
        px(img, fx0 + 2 + ix, wrist_y, c)
    px(img, fx0 + 11, wrist_y, SL[0])

    # Turned-back ochre cuff facing forward (13px wide: fx0 .. fx0+12, 6px tall)
    # Row 0: curved 3/4 outer fold tops + open front V-notch showing wrist leather
    for i, c in enumerate(
        [None, YL[0], YL[0], YL[0], YL[0], SL[2], SL[1], SL[2], YL[0], YL[0], YL[0], YL[0], None]
    ):
        if c is not None:
            px(img, fx0 + i, cuff_y, c)

    # Row 1: thick 3/4 top folded rim of ochre cuff + crisp front V-notch
    for i, c in enumerate(
        [YL[0], YL[5], YL[5], YL[4], YL[4], YL[0], SL[1], YL[0], YL[4], YL[4], YL[3], YL[2], YL[0]]
    ):
        px(img, fx0 + i, cuff_y + 1, c)

    # Row 2: upper ochre cuff lapels meeting at front V-seam
    for i, c in enumerate(
        [YL[0], YL[4], YL[5], YL[4], YL[4], YL[3], YL[0], YL[3], YL[3], YL[2], YL[2], YL[1], YL[0]]
    ):
        px(img, fx0 + i, cuff_y + 2, c)

    # Row 3: broad forward ochre gauntlet band
    for i, c in enumerate(
        [YL[0], YL[4], YL[4], YL[3], YL[3], YL[3], YL[1], YL[3], YL[2], YL[2], YL[1], YL[1], YL[0]]
    ):
        px(img, fx0 + i, cuff_y + 3, c)

    # Row 4: lower ochre band rounding inward at outer corners
    for i, c in enumerate(
        [None, YL[0], YL[3], YL[3], YL[2], YL[2], YL[1], YL[2], YL[2], YL[1], YL[1], YL[0], None]
    ):
        if c is not None:
            px(img, fx0 + i, cuff_y + 4, c)

    # Row 5: curved 3/4 bottom cuff lip wrapping around oak peg shaft
    hline(draw, fx0 + 2, fx0 + 10, cuff_y + 5, YL[0])


def draw_dyers_glove_tree() -> Image.Image:
    random.seed(303)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    WD = PAL["wood"]
    SH0, SH1 = PAL["ink"][0], PAL["ink"][1]

    # 1. Contact shadow beneath low oak base
    hline(draw, 4, 27, 31, SH0)
    px(img, 3, 30, SH0)
    px(img, 28, 30, SH0)
    px(img, 3, 31, SH1)
    px(img, 28, 31, SH1)

    # 2. Low oak base in strict 3/4 view (5px visible top plane y=23..27 + front face y=28..30)
    hline(draw, 5, 26, 23, WD[0])

    # Top plane of oak board with woodgrain streaks
    oak_top_rows = {
        24: (4, [WD[0], WD[6], WD[5], WD[5], WD[5], WD[5], WD[4], WD[5], WD[5], WD[4], WD[4], WD[3],
                 WD[4], WD[5], WD[4], WD[4], WD[4], WD[3], WD[4], WD[4], WD[3], WD[3], WD[3], WD[0]]),
        25: (4, [WD[0], WD[5], WD[5], WD[4], WD[3], WD[4], WD[5], WD[5], WD[4], WD[4], WD[4], WD[4],
                 WD[3], WD[4], WD[4], WD[3], WD[3], WD[4], WD[4], WD[3], WD[3], WD[3], WD[2], WD[0]]),
        26: (3, [WD[0], WD[6], WD[5], WD[5], WD[4], WD[4], WD[4], WD[5], WD[4], WD[3], WD[4], WD[4],
                 WD[4], WD[4], WD[4], WD[3], WD[4], WD[3], WD[3], WD[3], WD[3], WD[2], WD[2], WD[2], WD[0]]),
    }
    for oy, (ox0, cols) in oak_top_rows.items():
        for i, c in enumerate(cols):
            px(img, ox0 + i, oy, c)

    # Lit front chamfer bevel of oak top plane (y=27)
    px(img, 3, 27, WD[0])
    hline(draw, 4, 14, 27, WD[6])
    hline(draw, 15, 22, 27, WD[5])
    hline(draw, 23, 27, 27, WD[4])
    px(img, 28, 27, WD[0])

    # Front thickness face of oak base (y=28..29) + bottom outline (y=30)
    px(img, 3, 28, WD[0])
    hline(draw, 4, 11, 28, WD[3])
    hline(draw, 12, 20, 28, WD[2])
    hline(draw, 21, 27, 28, WD[1])
    px(img, 9, 28, WD[2])
    px(img, 18, 28, WD[1])
    px(img, 28, 28, WD[0])

    px(img, 3, 29, WD[0])
    hline(draw, 4, 10, 29, WD[2])
    hline(draw, 11, 27, 29, WD[1])
    px(img, 28, 29, WD[0])

    hline(draw, 4, 27, 30, WD[0])

    # 3. Two offset wooden pegs rising from oak base top plane
    # Left peg: taller, set further back on oak base top (x=7..11, y=18..24)
    for py in range(18, 25):
        under_cuff = py <= 19
        px(img, 7, py, WD[0])
        px(img, 8, py, WD[3] if under_cuff else WD[5])
        px(img, 9, py, WD[2] if under_cuff else WD[4])
        px(img, 10, py, WD[1] if under_cuff else WD[2])
        px(img, 11, py, WD[0])
    # Left peg mortise base & cast shadow on oak top plane
    hline(draw, 8, 10, 25, WD[1])
    px(img, 12, 24, WD[2])
    px(img, 12, 25, WD[2])

    # Right peg: shorter, set further forward on oak base top (x=21..25, y=21..26)
    for py in range(21, 27):
        under_cuff = py <= 22
        px(img, 21, py, WD[0])
        px(img, 22, py, WD[3] if under_cuff else WD[5])
        px(img, 23, py, WD[2] if under_cuff else WD[4])
        px(img, 24, py, WD[1] if under_cuff else WD[2])
        px(img, 25, py, WD[0])
    # Right peg mortise base & cast shadow on oak top plane
    hline(draw, 22, 24, 26, WD[2])
    px(img, 26, 26, WD[1])

    # 4. Broad leather work gloves drying fingers-up with indigo tips & turned-back ochre cuffs
    # Left glove (higher on taller peg): fingers/cuff x=3..15, thumb x=1..4, y=1..18
    _draw_single_glove(img, draw, fx0=3, oy=1, thumb_side="left", dye_depths=(3, 4, 3, 3))

    # Right glove (offset 3px lower on front-offset peg): fingers/cuff x=17..29, thumb x=28..31, y=4..21
    _draw_single_glove(img, draw, fx0=17, oy=4, thumb_side="right", dye_depths=(3, 3, 4, 3))

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wax-sealed-pumpkin-flask", (32, 32), draw_wax_sealed_pumpkin_flask()),
        ("fa-pink-clay-pigment-loaf", (16, 16), draw_pink_clay_pigment_loaf()),
        ("fa-dyers-glove-tree", (32, 32), draw_dyers_glove_tree()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()