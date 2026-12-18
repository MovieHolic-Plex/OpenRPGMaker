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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGBS = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def put_px(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def hline(px, w, h, x0, x1, y, color):
    if 0 <= y < h:
        for x in range(max(0, x0), min(w - 1, x1) + 1):
            px[x, y] = color


def vline(px, w, h, x, y0, y1, color):
    if 0 <= x < w:
        for y in range(max(0, y0), min(h - 1, y1) + 1):
            px[x, y] = color


def fill_rect(px, w, h, x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(h - 1, y1) + 1):
        for x in range(max(0, x0), min(w - 1, x1) + 1):
            px[x, y] = color


def draw_atlas_ladder():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    W = RAMPS["wood"]
    B = RAMPS["yellow"]
    S = RAMPS["ink"]

    # Soft opaque floor contact shadow under both brass wheels
    hline(px, w, h, 5, 11, 45, S[1])
    hline(px, w, h, 5, 10, 46, S[0])
    put_px(px, w, h, 4, 46, S[1])
    put_px(px, w, h, 11, 46, S[1])

    hline(px, w, h, 20, 26, 45, S[1])
    hline(px, w, h, 20, 25, 46, S[0])
    put_px(px, w, h, 19, 46, S[1])
    put_px(px, w, h, 26, 46, S[1])

    # Subtle trailing caster shadow behind wheels
    hline(px, w, h, 9, 12, 44, S[1])
    hline(px, w, h, 24, 27, 44, S[1])

    # Upper hooked ends (3/4 oblique brass hooks with visible open crook)
    hook_rows = [
        (1, [(1, 0), (2, 0), (3, 0), (4, 0), (5, 0)]),
        (2, [(0, 0), (1, 5), (2, 5), (3, 4), (4, 4), (5, 3), (6, 0)]),
        (3, [(0, 0), (1, 4), (2, 3), (3, 0), (4, 0), (5, 2), (6, 1), (7, 0)]),
        (4, [(0, 0), (1, 4), (2, 2), (3, 0), (5, 0), (6, 2), (7, 0)]),
        (5, [(0, 0), (1, 3), (2, 2), (3, 0), (5, 0), (6, 1), (7, 0)]),
        (6, [(0, 0), (1, 3), (2, 2), (3, 0), (6, 0)]),
        (7, [(0, 0), (1, 4), (2, 3), (3, 2), (4, 0)]),
        (8, [(0, 0), (1, 3), (2, 5), (3, 1), (4, 0)]),
        (9, [(0, 0), (1, 0), (2, 0), (3, 0), (4, 0)]),
    ]
    for x0 in (6, 21):
        for y, row_spec in hook_rows:
            for dx, shade_idx in row_spec:
                put_px(px, w, h, x0 + dx, y, B[shade_idx])

    # Narrow walnut side stiles with 3/4 front sloped bevel and right-side depth wall
    for y in range(10, 40):
        # Left stile (x = 6..10)
        put_px(px, w, h, 6, y, W[0])
        put_px(px, w, h, 7, y, W[6] if y < 15 else (W[4] if y % 7 == 0 else W[5]))
        put_px(px, w, h, 8, y, W[3] if y % 6 == 3 else W[4])
        put_px(px, w, h, 9, y, W[2] if y < 34 else W[1])
        put_px(px, w, h, 10, y, W[0])

        # Right stile (x = 21..25)
        put_px(px, w, h, 21, y, W[0])
        put_px(px, w, h, 22, y, W[5] if y % 8 != 4 else W[4])
        put_px(px, w, h, 23, y, W[3] if y % 7 == 2 else W[4])
        put_px(px, w, h, 24, y, W[2] if y < 32 else W[1])
        put_px(px, w, h, 25, y, W[0])

    # Four broad horizontal rungs (steps) showing deep 3/4 top tread plane + front thickness
    rung_ys = [11, 19, 27, 35]
    for idx, ry in enumerate(rung_ys):
        # Back top outline
        hline(px, w, h, 10, 21, ry, W[0])

        # Broad top tread row 1 (cast shadow from left stile at x=10..11)
        put_px(px, w, h, 10, ry + 1, W[3])
        put_px(px, w, h, 11, ry + 1, W[3])
        for x in range(12, 21):
            put_px(px, w, h, x, ry + 1, W[4] if x == 15 + (idx % 2) else W[5])
        put_px(px, w, h, 21, ry + 1, W[1])

        # Broad top tread row 2 (bright sunlit walnut top surface)
        put_px(px, w, h, 10, ry + 2, W[4])
        put_px(px, w, h, 11, ry + 2, W[4])
        hline(px, w, h, 12, 18, ry + 2, W[6])
        put_px(px, w, h, 14 + (idx % 3), ry + 2, W[5])
        hline(px, w, h, 19, 20, ry + 2, W[5])
        put_px(px, w, h, 21, ry + 2, W[1])

        # Broad top tread row 3 (front lip bevel projecting 1px forward onto stiles)
        put_px(px, w, h, 9, ry + 3, W[4])
        hline(px, w, h, 10, 18, ry + 3, W[6])
        hline(px, w, h, 19, 20, ry + 3, W[5])
        put_px(px, w, h, 21, ry + 3, W[2])

        # Front vertical riser face of the broad rung
        put_px(px, w, h, 9, ry + 4, W[2])
        put_px(px, w, h, 10, ry + 4, W[2])
        for x in range(11, 19):
            put_px(px, w, h, x, ry + 4, W[2] if x == 16 - (idx % 2) else W[3])
        hline(px, w, h, 19, 20, ry + 4, W[2])
        put_px(px, w, h, 21, ry + 4, W[0])

        # Bottom outline of rung
        hline(px, w, h, 9, 21, ry + 5, W[0])

        # Drop shadow on left stile inner wall directly under rung
        if ry + 6 < 40:
            put_px(px, w, h, 9, ry + 6, W[1])

        # Brass tie-rod bolt caps on outer stiles aligned with each rung
        put_px(px, w, h, 7, ry + 3, B[3])
        put_px(px, w, h, 23, ry + 3, B[2])

    # Brass caster ferrules & pair of 3/4 round brass wheels touching the floor
    wheel_rows = [
        (40, [(1, 0), (2, 4), (3, 3), (4, 2), (5, 0)]),
        (41, [(0, 0), (1, 5), (2, 4), (3, 3), (4, 1), (5, 0)]),
        (42, [(0, 0), (1, 4), (2, 1), (3, 5), (4, 2), (5, 0)]),
        (43, [(0, 0), (1, 4), (2, 3), (3, 2), (4, 1), (5, 0)]),
        (44, [(0, 0), (1, 3), (2, 2), (3, 1), (4, 1), (5, 0)]),
        (45, [(1, 0), (2, 0), (3, 0), (4, 0)]),
    ]
    for stile_x, wx in ((6, 5), (21, 20)):
        # Brass ferrule collar at stile base (y = 39)
        put_px(px, w, h, stile_x, 39, B[0])
        put_px(px, w, h, stile_x + 1, 39, B[4])
        put_px(px, w, h, stile_x + 2, 39, B[3])
        put_px(px, w, h, stile_x + 3, 39, B[1])
        put_px(px, w, h, stile_x + 4, 39, B[0])

        for y, row_spec in wheel_rows:
            for dx, shade_idx in row_spec:
                put_px(px, w, h, wx + dx, y, B[shade_idx])

    return img


def draw_tablet_basket():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    R = RAMPS["soil"]
    T = RAMPS["orange"]
    S = RAMPS["ink"]

    # Soft opaque floor contact shadow under low rectangular basket
    hline(px, w, h, 4, 28, 29, S[0])
    put_px(px, w, h, 3, 29, S[1])
    put_px(px, w, h, 29, 29, S[1])
    hline(px, w, h, 6, 27, 30, S[1])
    hline(px, w, h, 28, 29, 28, S[1])

    # Basket back rim and dark interior cavity (3/4 top opening plane y = 11..18)
    hline(px, w, h, 5, 26, 11, R[0])
    for x in range(5, 27):
        put_px(px, w, h, x, 12, R[3] if (x % 2 == 0 and x < 20) else (R[2] if x < 23 else R[1]))
    fill_rect(px, w, h, 4, 13, 27, 18, R[0])
    for y in range(13, 18):
        for x in range(5, 27):
            if (x + y) % 3 == 0:
                put_px(px, w, h, x, y, R[1])

    # Left and right receding 3/4 basket side rims
    for y in range(12, 19):
        lx = 4 if y < 14 else 3
        put_px(px, w, h, lx, y, R[0])
        put_px(px, w, h, lx + 1, y, R[4] if y % 2 == 0 else R[3])
        put_px(px, w, h, lx + 2, y, R[0])

        rx = 25 if y < 14 else 26
        put_px(px, w, h, rx, y, R[0])
        put_px(px, w, h, rx + 1, y, R[2] if y % 2 == 0 else R[1])
        put_px(px, w, h, rx + 2, y, R[0])

    # Woven reed carry handles on left and right ends
    vline(px, w, h, 1, 17, 20, R[0])
    put_px(px, w, h, 2, 16, R[0])
    put_px(px, w, h, 2, 17, R[3])
    put_px(px, w, h, 2, 18, R[3])
    put_px(px, w, h, 2, 19, R[2])
    put_px(px, w, h, 2, 20, R[1])
    put_px(px, w, h, 2, 21, R[0])

    vline(px, w, h, 30, 17, 20, R[0])
    put_px(px, w, h, 29, 16, R[0])
    put_px(px, w, h, 29, 17, R[2])
    put_px(px, w, h, 29, 18, R[2])
    put_px(px, w, h, 29, 19, R[1])
    put_px(px, w, h, 29, 20, R[1])
    put_px(px, w, h, 29, 21, R[0])

    # --- Four thick ochre clay tablets leaning at different angles (clipped at y = 17) ---

    # Tablet 1 (Far left, leaning left: top-left to bottom-right)
    hline(px, w, h, 4, 7, 5, T[0])
    for dx, sh in [(3, 0), (4, 5), (5, 5), (6, 5), (7, 4), (8, 2), (9, 0)]:
        put_px(px, w, h, dx, 6, T[sh])
    for dx, sh in [(3, 0), (4, 5), (5, 5), (6, 4), (7, 4), (8, 2), (9, 1), (10, 0)]:
        put_px(px, w, h, dx, 7, T[sh])
    for y in range(8, 18):
        s = (1 if y >= 10 else 0) + (1 if y >= 15 else 0)
        put_px(px, w, h, 3 + s, y, T[0])
        put_px(px, w, h, 4 + s, y, T[5] if y < 13 else T[4])
        for fx in range(5 + s, 8 + s):
            base = T[4] if y < 15 else T[3]
            if y in (9, 11, 13, 15) and fx in (5 + s, 7 + s):
                base = T[2]
            put_px(px, w, h, fx, y, base)
        put_px(px, w, h, 8 + s, y, T[2])
        put_px(px, w, h, 9 + s, y, T[1])
        put_px(px, w, h, 10 + s, y, T[0])

    # Tablet 3 (Center-right back layer, leaning back-left)
    hline(px, w, h, 18, 21, 4, T[0])
    for dx, sh in [(17, 0), (18, 5), (19, 5), (20, 4), (21, 3), (22, 2), (23, 0)]:
        put_px(px, w, h, dx, 5, T[sh])
    for dx, sh in [(16, 0), (17, 5), (18, 4), (19, 4), (20, 4), (21, 2), (22, 1), (23, 0)]:
        put_px(px, w, h, dx, 6, T[sh])
    for y in range(7, 18):
        s = 1 if y >= 11 else 0
        put_px(px, w, h, 16 + s, y, T[0])
        put_px(px, w, h, 17 + s, y, T[4] if y < 12 else T[3])
        for fx in range(18 + s, 21 + s):
            base = T[4] if y < 12 else T[3]
            if y in (8, 10, 12, 14) and fx != 19 + s:
                base = T[2]
            put_px(px, w, h, fx, y, base)
        put_px(px, w, h, 21 + s, y, T[2])
        put_px(px, w, h, 22 + s, y, T[1])
        put_px(px, w, h, 23 + s, y, T[0])

    # Tablet 2 (Center-left tallest forward layer, leaning slightly right/back)
    hline(px, w, h, 13, 16, 2, T[0])
    for dx, sh in [(12, 0), (13, 5), (14, 5), (15, 5), (16, 4), (17, 2), (18, 0)]:
        put_px(px, w, h, dx, 3, T[sh])
    for dx, sh in [(11, 0), (12, 5), (13, 5), (14, 4), (15, 4), (16, 2), (17, 1), (18, 0)]:
        put_px(px, w, h, dx, 4, T[sh])
    for y in range(5, 18):
        s = -(1 if y >= 9 else 0) - (1 if y >= 15 else 0)
        put_px(px, w, h, 11 + s, y, T[0])
        put_px(px, w, h, 12 + s, y, T[5] if y < 12 else T[4])
        for fx in range(13 + s, 16 + s):
            base = T[4] if y < 15 else T[3]
            if y in (6, 8, 10, 12, 14) and fx in (13 + s, 14 + s):
                base = T[2]
            put_px(px, w, h, fx, y, base)
        put_px(px, w, h, 16 + s, y, T[2])
        put_px(px, w, h, 17 + s, y, T[1])
        put_px(px, w, h, 18 + s, y, T[0])

    # Tablet 4 (Far right forward layer, leaning sharply right; thick left edge catches top-left light)
    hline(px, w, h, 24, 27, 5, T[0])
    for dx, sh in [(23, 0), (24, 5), (25, 5), (26, 5), (27, 4), (28, 3), (29, 0)]:
        put_px(px, w, h, dx, 6, T[sh])
    for dx, sh in [(22, 0), (23, 5), (24, 5), (25, 4), (26, 4), (27, 3), (28, 3), (29, 0)]:
        put_px(px, w, h, dx, 7, T[sh])
    for y in range(8, 18):
        if y <= 11:
            s = -1
        elif y <= 15:
            s = -2
        else:
            s = -3
        put_px(px, w, h, 22 + s, y, T[0])
        put_px(px, w, h, 23 + s, y, T[5] if y < 14 else T[4])  # Lit 3D left slab thickness
        put_px(px, w, h, 24 + s, y, T[5] if y < 11 else T[4])  # Front-left bevel ridge
        for fx in range(25 + s, 28 + s):
            base = T[4] if y < 10 else T[3]
            if y in (9, 11, 13, 15) and fx in (25 + s, 27 + s):
                base = T[2] if y < 13 else T[1]
            put_px(px, w, h, fx, y, base)
        put_px(px, w, h, 28 + s, y, T[2])
        put_px(px, w, h, 29 + s, y, T[0])

    # --- Basket front braided rim & dark woven reed front wall (y = 18..28) ---
    hline(px, w, h, 3, 28, 18, R[0])

    # Braided reed front rim at y = 19
    put_px(px, w, h, 3, 19, R[0])
    put_px(px, w, h, 28, 19, R[0])
    for x in range(4, 28):
        m = x % 3
        if x < 19:
            c = R[4] if m == 0 else (R[3] if m == 1 else R[2])
        else:
            c = R[3] if m == 0 else (R[2] if m == 1 else R[1])
        put_px(px, w, h, x, 19, c)

    # Dark under-rim crease at y = 20
    hline(px, w, h, 3, 28, 20, R[0])
    for x in range(5, 19, 3):
        put_px(px, w, h, x, 20, R[1])

    # Dark woven reed front body (y = 21..27)
    for y in range(21, 28):
        r = y - 21
        x_start = 4 if y == 27 else 3
        x_end = 27 if y == 27 else 28
        put_px(px, w, h, x_start, y, R[0])
        put_px(px, w, h, x_end, y, R[0])

        for x in range(x_start + 1, x_end):
            phase = (x + (r % 2) * 2) % 4
            if phase == 0:
                c = R[0]
            elif x < 18 and y < 26:
                c = R[3] if phase == 1 else (R[2] if phase == 2 else R[1])
            elif x < 24 and y < 27:
                c = R[2] if phase == 1 else R[1]
            else:
                c = R[1] if phase == 1 else R[0]
            put_px(px, w, h, x, y, c)

    # Bottom basket outline
    hline(px, w, h, 4, 27, 28, R[0])

    return img


def draw_bookbinder_rolls():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    M = RAMPS["maple"]   # Burgundy bookbinding leather
    C = RAMPS["cedar"]   # Tan calfskin leather
    U = RAMPS["blue"]    # Blue bookbinding leather
    S = RAMPS["ink"]     # Opaque contact shadow

    # Floor contact shadows under uneven flaps and rolls
    hline(px, w, h, 1, 7, 11, S[1])
    hline(px, w, h, 3, 6, 12, S[0])

    hline(px, w, h, 24, 30, 13, S[1])
    hline(px, w, h, 24, 26, 14, S[0])

    hline(px, w, h, 5, 8, 13, S[0])
    hline(px, w, h, 8, 21, 14, S[1])
    hline(px, w, h, 9, 14, 15, S[0])
    hline(px, w, h, 15, 16, 14, S[0])
    hline(px, w, h, 17, 19, 15, S[0])
    put_px(px, w, h, 20, 15, S[1])

    # --- 1. Burgundy leather roll & uneven left floor flap (back-left to center) ---
    # Uneven burgundy hide flap spreading over left floor (x = 1..7, y = 5..11)
    put_px(px, w, h, 1, 6, M[0])
    put_px(px, w, h, 2, 6, M[4])
    put_px(px, w, h, 1, 7, M[0])
    hline(px, w, h, 2, 4, 7, M[4])
    put_px(px, w, h, 1, 8, M[0])
    hline(px, w, h, 2, 4, 8, M[4])
    hline(px, w, h, 5, 6, 8, M[3])
    put_px(px, w, h, 1, 9, M[0])
    hline(px, w, h, 2, 3, 9, M[3])
    hline(px, w, h, 4, 6, 9, M[4])
    hline(px, w, h, 1, 2, 10, M[0])
    hline(px, w, h, 3, 6, 10, M[3])
    put_px(px, w, h, 7, 10, M[0])
    hline(px, w, h, 3, 6, 11, M[0])

    # Broad burgundy cylinder body (x = 4..21, y = 0..5)
    hline(px, w, h, 3, 20, 0, M[0])
    hline(px, w, h, 5, 13, 1, M[5])
    hline(px, w, h, 14, 20, 1, M[4])
    put_px(px, w, h, 11, 1, M[4])  # Soft natural leather slack crease
    put_px(px, w, h, 21, 1, M[0])

    hline(px, w, h, 5, 17, 2, M[4])
    hline(px, w, h, 18, 20, 2, M[3])
    put_px(px, w, h, 21, 2, M[0])

    hline(px, w, h, 5, 18, 3, M[3])
    hline(px, w, h, 19, 20, 3, M[2])
    put_px(px, w, h, 21, 3, M[0])

    hline(px, w, h, 5, 19, 4, M[2])
    put_px(px, w, h, 20, 4, M[1])
    put_px(px, w, h, 21, 4, M[0])
    hline(px, w, h, 3, 20, 5, M[0])

    # Burgundy hollow spiral end (x = 2..5, y = 0..5)
    put_px(px, w, h, 2, 1, M[0])
    hline(px, w, h, 3, 4, 1, M[5])
    put_px(px, w, h, 5, 1, M[4])

    put_px(px, w, h, 2, 2, M[0])
    hline(px, w, h, 3, 4, 2, M[1])  # Hollow core
    put_px(px, w, h, 5, 2, M[5])

    put_px(px, w, h, 2, 3, M[0])
    put_px(px, w, h, 3, 3, M[0])    # Deep hollow core shadow
    put_px(px, w, h, 4, 3, M[1])
    put_px(px, w, h, 5, 3, M[4])

    put_px(px, w, h, 2, 4, M[0])
    hline(px, w, h, 3, 4, 4, M[4])  # Lower curled leather rim
    put_px(px, w, h, 5, 4, M[3])

    # --- 2. Tan leather roll & uneven right floor flap (center to right) ---
    # Uneven tan hide flap spreading over right floor (x = 22..30, y = 7..13)
    hline(px, w, h, 28, 29, 7, C[0])
    hline(px, w, h, 26, 28, 8, C[5])
    put_px(px, w, h, 29, 8, C[4])
    put_px(px, w, h, 30, 8, C[0])

    hline(px, w, h, 24, 28, 9, C[5])
    put_px(px, w, h, 29, 9, C[4])
    put_px(px, w, h, 30, 9, C[0])

    hline(px, w, h, 23, 26, 10, C[5])
    hline(px, w, h, 27, 29, 10, C[4])
    put_px(px, w, h, 30, 10, C[0])

    hline(px, w, h, 23, 27, 11, C[4])
    hline(px, w, h, 28, 29, 11, C[3])
    put_px(px, w, h, 30, 11, C[0])

    put_px(px, w, h, 23, 12, C[0])
    hline(px, w, h, 24, 26, 12, C[3])
    hline(px, w, h, 27, 29, 12, C[0])
    hline(px, w, h, 24, 26, 13, C[0])

    # Broad tan cylinder body (x = 12..28, y = 2..7)
    hline(px, w, h, 11, 27, 2, C[0])
    hline(px, w, h, 13, 22, 3, C[6])
    hline(px, w, h, 23, 27, 3, C[5])
    put_px(px, w, h, 19, 3, C[5])
    put_px(px, w, h, 28, 3, C[0])

    hline(px, w, h, 13, 24, 4, C[5])
    hline(px, w, h, 25, 27, 4, C[4])
    put_px(px, w, h, 28, 4, C[0])

    hline(px, w, h, 13, 24, 5, C[4])
    hline(px, w, h, 25, 27, 5, C[3])
    put_px(px, w, h, 28, 5, C[0])

    hline(px, w, h, 13, 24, 6, C[3])
    hline(px, w, h, 25, 27, 6, C[2])
    put_px(px, w, h, 28, 6, C[0])
    hline(px, w, h, 11, 23, 7, C[0])

    # Tan hollow spiral end (x = 10..13, y = 2..7)
    put_px(px, w, h, 10, 3, C[0])
    hline(px, w, h, 11, 12, 3, C[6])
    put_px(px, w, h, 13, 3, C[5])

    put_px(px, w, h, 10, 4, C[0])
    hline(px, w, h, 11, 12, 4, C[1])  # Hollow core
    put_px(px, w, h, 13, 4, C[6])

    put_px(px, w, h, 10, 5, C[0])
    put_px(px, w, h, 11, 5, C[0])     # Deep hollow core shadow
    put_px(px, w, h, 12, 5, C[1])
    put_px(px, w, h, 13, 5, C[5])

    put_px(px, w, h, 10, 6, C[0])
    hline(px, w, h, 11, 12, 6, C[5])  # Lower curled rim
    put_px(px, w, h, 13, 6, C[4])

    # --- 3. Blue leather roll & uneven front floor flap (front-left to front-right) ---
    # Broad blue cylinder body (x = 7..23, y = 7..12)
    hline(px, w, h, 6, 22, 7, U[0])
    hline(px, w, h, 9, 17, 8, U[5])
    hline(px, w, h, 18, 22, 8, U[4])
    put_px(px, w, h, 15, 8, U[4])
    put_px(px, w, h, 23, 8, U[0])

    hline(px, w, h, 9, 19, 9, U[4])
    hline(px, w, h, 20, 22, 9, U[3])
    put_px(px, w, h, 23, 9, U[0])

    hline(px, w, h, 9, 20, 10, U[3])
    hline(px, w, h, 21, 22, 10, U[2])
    put_px(px, w, h, 23, 10, U[0])

    # Shaded lower belly crease right above the uncurling uneven floor flap
    hline(px, w, h, 9, 21, 11, U[1])
    hline(px, w, h, 11, 14, 11, U[2])
    hline(px, w, h, 22, 23, 11, U[0])

    # Uneven blue leather flap spreading forward over the floor (y = 12..14)
    put_px(px, w, h, 8, 12, U[0])
    hline(px, w, h, 9, 15, 12, U[4])
    hline(px, w, h, 16, 20, 12, U[3])
    put_px(px, w, h, 21, 12, U[0])

    put_px(px, w, h, 8, 13, U[0])
    hline(px, w, h, 9, 13, 13, U[4])
    put_px(px, w, h, 14, 13, U[3])
    hline(px, w, h, 15, 16, 13, U[0])  # Uneven scalloped hide edge indentation
    hline(px, w, h, 17, 19, 13, U[3])
    hline(px, w, h, 20, 21, 13, U[0])

    hline(px, w, h, 9, 14, 14, U[0])
    hline(px, w, h, 17, 19, 14, U[0])

    # Blue hollow spiral end (x = 5..8, y = 7..12)
    put_px(px, w, h, 5, 8, U[0])
    hline(px, w, h, 6, 7, 8, U[5])
    put_px(px, w, h, 8, 8, U[4])

    put_px(px, w, h, 5, 9, U[0])
    hline(px, w, h, 6, 7, 9, U[1])   # Hollow core
    put_px(px, w, h, 8, 9, U[5])

    put_px(px, w, h, 5, 10, U[0])
    put_px(px, w, h, 6, 10, U[0])    # Deep hollow core shadow
    put_px(px, w, h, 7, 10, U[1])
    put_px(px, w, h, 8, 10, U[4])

    put_px(px, w, h, 5, 11, U[0])
    hline(px, w, h, 6, 7, 11, U[4])  # Lower curled rim
    put_px(px, w, h, 8, 11, U[3])
    hline(px, w, h, 6, 7, 12, U[0])

    return img


def validate_sprite(img, sprite_id, expected_size):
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
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-atlas-ladder", (32, 48), draw_atlas_ladder()),
        ("fa-library-tablet-basket", (32, 32), draw_tablet_basket()),
        ("fa-library-bookbinder-rolls", (32, 16), draw_bookbinder_rolls()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()