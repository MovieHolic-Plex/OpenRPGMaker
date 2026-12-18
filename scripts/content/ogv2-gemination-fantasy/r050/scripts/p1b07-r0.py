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
ALLOWED_RGB = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def set_px(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def hline(px, w, h, x1, x2, y, col):
    if 0 <= y < h:
        xa = max(0, min(x1, x2))
        xb = min(w - 1, max(x1, x2))
        for x in range(xa, xb + 1):
            px[x, y] = col


def draw_line_px(px, w, h, x0, y0, x1, y1, col):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        set_px(px, w, h, x, y, col)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def rot_ellipse_r2(x, y, cx, cy, a, b, deg):
    rad = math.radians(deg)
    cs = math.cos(rad)
    sn = math.sin(rad)
    dx = x - cx
    dy = y - cy
    u = dx * cs + dy * sn
    v = -dx * sn + dy * cs
    return (u / a) ** 2 + (v / b) ** 2


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Invalid image mode {img.mode}, expected RGBA")
    if img.size != expected_size:
        raise ValueError(f"Invalid size {img.size}, expected {expected_size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"RGB {(r, g, b)} at ({x}, {y}) is outside locked palette")


def build_blue_cave_cup_fungus():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    B = PAL["blue"]
    T = PAL["teal"]
    DW = PAL["darkwood"]
    INK = PAL["ink"]

    # 1. Soft opaque contact shadow under the shared root pad
    hline(px, w, h, 4, 10, 15, INK[0])
    hline(px, w, h, 12, 20, 15, INK[0])
    hline(px, w, h, 22, 27, 15, INK[0])
    set_px(px, w, h, 2, 14, INK[0])
    set_px(px, w, h, 29, 14, INK[0])

    # 2. Shared dark root pad (darkwood ramp, outlined in DW[0])
    hline(px, w, h, 5, 26, 11, DW[0])
    hline(px, w, h, 3, 28, 12, DW[0])
    hline(px, w, h, 2, 29, 13, DW[0])
    hline(px, w, h, 3, 28, 14, DW[0])
    set_px(px, w, h, 1, 13, DW[0])
    set_px(px, w, h, 30, 13, DW[0])

    # Fill root pad interior with nodular organic texture
    hline(px, w, h, 4, 27, 12, DW[2])
    hline(px, w, h, 3, 28, 13, DW[2])
    for x in (5, 6, 7, 8, 9, 13, 14, 15, 16, 17, 18, 19, 23, 24, 25, 26):
        set_px(px, w, h, x, 14, DW[1])
    # Top-left lit root nodules & rootlet highlights
    for x in (3, 4, 10, 11, 18, 19, 20):
        set_px(px, w, h, x, 12, DW[4])
    for x in (4, 11, 19):
        set_px(px, w, h, x, 12, DW[5])
    for x in (5, 12, 13, 17, 20, 21):
        set_px(px, w, h, x, 13, DW[3])
    for x in (9, 15, 22, 27, 28):
        set_px(px, w, h, x, 13, DW[1])

    def paint_rows(y_start, rows):
        for dy, row in enumerate(rows):
            y = y_start + dy
            for x, col in row.items():
                set_px(px, w, h, x, y, col)

    # 3. Tallest blue cup fungus (center-left, y=0..12, rim x=7..20, stem x=9..18)
    tall_rows = [
        # y=0: top rim outline
        {x: B[0] for x in range(10, 18)},
        # y=1: rolled upper-back rim
        {
            8: B[0], 9: B[0], 10: B[5], 11: B[5], 12: B[4], 13: B[4],
            14: B[4], 15: B[4], 16: B[3], 17: B[3], 18: B[0], 19: B[0],
        },
        # y=2: upper hollow turquoise pit + thick curled side lips
        {
            7: B[0], 8: B[5], 9: B[4],
            10: T[0], 11: T[0], 12: T[0], 13: T[1], 14: T[1], 15: T[2], 16: T[2], 17: T[3],
            18: B[3], 19: B[2], 20: B[0],
        },
        # y=3: middle hollow turquoise center catching top-left light on inner right wall
        {
            7: B[0], 8: B[5], 9: B[4],
            10: T[0], 11: T[1], 12: T[1], 13: T[2], 14: T[3], 15: T[4], 16: T[5], 17: T[4],
            18: B[3], 19: B[2], 20: B[0],
        },
        # y=4: lower hollow turquoise center + curled lip transition
        {
            7: B[0], 8: B[4], 9: B[5], 10: B[4],
            11: T[1], 12: T[2], 13: T[3], 14: T[4], 15: T[5], 16: T[4],
            17: B[3], 18: B[3], 19: B[2], 20: B[0],
        },
        # y=5: thick outward-curled front lip with drooping outer tips
        {
            7: B[0], 8: B[3], 9: B[4], 10: B[5], 11: B[5], 12: B[5],
            13: B[4], 14: B[4], 15: B[4], 16: B[3], 17: B[3], 18: B[2], 19: B[2], 20: B[0],
        },
        # y=6: rounded underside of outward-curled lip
        {
            8: B[0], 9: B[2], 10: B[3], 11: B[3], 12: B[3], 13: B[2],
            14: B[2], 15: B[2], 16: B[1], 17: B[1], 18: B[1], 19: B[0],
        },
        # y=7: deep overhang crease on squat stem (2px narrower on each side than rim)
        {
            9: B[0], 10: B[1], 11: B[2], 12: B[1], 13: B[1],
            14: B[1], 15: B[1], 16: B[1], 17: B[1], 18: B[0],
        },
        # y=8..11: fluted squat cup body
        {
            9: B[0], 10: B[3], 11: B[4], 12: B[2], 13: B[3],
            14: B[3], 15: B[2], 16: B[2], 17: B[1], 18: B[0],
        },
        {
            9: B[0], 10: B[3], 11: B[4], 12: B[2], 13: B[3],
            14: B[2], 15: B[2], 16: B[1], 17: B[1], 18: B[0],
        },
        {
            9: B[0], 10: B[2], 11: B[3], 12: B[2], 13: B[3],
            14: B[2], 15: B[1], 16: B[1], 17: B[1], 18: B[0],
        },
        {
            9: B[0], 10: B[2], 11: B[3], 12: B[2], 13: B[2],
            14: B[1], 15: B[1], 16: B[1], 17: B[0], 18: B[0],
        },
        # y=12: base crease nestled into root pad
        {x: B[0] for x in range(10, 18)},
    ]
    paint_rows(0, tall_rows)

    # 4. Medium blue cup fungus (right, y=3..13, rim x=19..30, stem x=21..28)
    med_rows = [
        # y=3
        {x: B[0] for x in range(22, 28)},
        # y=4
        {
            20: B[0], 21: B[0], 22: B[5], 23: B[5], 24: B[4],
            25: B[4], 26: B[3], 27: B[3], 28: B[0], 29: B[0],
        },
        # y=5
        {
            19: B[0], 20: B[5], 21: B[4],
            22: T[0], 23: T[0], 24: T[1], 25: T[2], 26: T[3], 27: T[3],
            28: B[3], 29: B[2], 30: B[0],
        },
        # y=6
        {
            19: B[0], 20: B[4], 21: B[5],
            22: T[1], 23: T[2], 24: T[3], 25: T[4], 26: T[5], 27: T[4],
            28: B[3], 29: B[2], 30: B[0],
        },
        # y=7
        {
            19: B[0], 20: B[3], 21: B[4], 22: B[5], 23: B[5], 24: B[4],
            25: B[4], 26: B[3], 27: B[3], 28: B[2], 29: B[2], 30: B[0],
        },
        # y=8
        {
            20: B[0], 21: B[2], 22: B[3], 23: B[3], 24: B[2],
            25: B[2], 26: B[1], 27: B[1], 28: B[1], 29: B[0],
        },
        # y=9
        {
            21: B[0], 22: B[1], 23: B[2], 24: B[1],
            25: B[1], 26: B[1], 27: B[1], 28: B[0],
        },
        # y=10..12
        {
            21: B[0], 22: B[3], 23: B[4], 24: B[2],
            25: B[3], 26: B[2], 27: B[1], 28: B[0],
        },
        {
            21: B[0], 22: B[3], 23: B[3], 24: B[2],
            25: B[2], 26: B[1], 27: B[1], 28: B[0],
        },
        {
            21: B[0], 22: B[2], 23: B[2], 24: B[2],
            25: B[1], 26: B[1], 27: B[0], 28: B[0],
        },
        # y=13
        {x: B[0] for x in range(22, 28)},
    ]
    paint_rows(3, med_rows)

    # 5. Shortest blue cup fungus (front-left, y=6..14, rim x=1..11, stem x=3..9)
    short_rows = [
        # y=6
        {x: B[0] for x in range(3, 10)},
        # y=7
        {
            2: B[0], 3: B[5], 4: B[5], 5: B[4], 6: B[4],
            7: B[4], 8: B[3], 9: B[3], 10: B[0],
        },
        # y=8
        {
            1: B[0], 2: B[5], 3: B[4],
            4: T[0], 5: T[1], 6: T[2], 7: T[3], 8: T[3],
            9: B[3], 10: B[2], 11: B[0],
        },
        # y=9
        {
            1: B[0], 2: B[4], 3: B[5],
            4: T[1], 5: T[2], 6: T[4], 7: T[5], 8: T[4],
            9: B[3], 10: B[2], 11: B[0],
        },
        # y=10
        {
            1: B[0], 2: B[3], 3: B[4], 4: B[5], 5: B[5], 6: B[4],
            7: B[4], 8: B[3], 9: B[2], 10: B[2], 11: B[0],
        },
        # y=11
        {
            2: B[0], 3: B[2], 4: B[3], 5: B[3], 6: B[2],
            7: B[2], 8: B[1], 9: B[1], 10: B[0],
        },
        # y=12..13: squat stem tucked under front-left curled lip
        {
            3: B[0], 4: B[2], 5: B[3], 6: B[2], 7: B[2], 8: B[1], 9: B[0],
        },
        {
            3: B[0], 4: B[2], 5: B[3], 6: B[2], 7: B[1], 8: B[1], 9: B[0],
        },
        # y=14
        {x: B[0] for x in range(4, 9)},
    ]
    paint_rows(6, short_rows)

    return img


def build_dwarven_stone_lunchbox():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    G = PAL["ibushi"]    # speckled carved granite
    BR = PAL["cha"]      # crusty golden wedge loaves
    CU = PAL["orange"]   # thick hammered copper clasp
    INK = PAL["ink"]     # ground contact shadow

    # 1. Soft opaque ground contact shadow under the stone lunchbox base
    hline(px, w, h, 2, 21, 15, INK[0])
    set_px(px, w, h, 22, 14, INK[0])

    # 2. Triangular granite box top plane & hollow recess
    # Equilateral triangle in 3/4 view: back apex (11, 1), front base (1, 8)..(21, 8)
    box_edges = [
        (1, 11, 11),
        (2, 10, 12),
        (3, 8, 14),
        (4, 7, 15),
        (5, 5, 17),
        (6, 4, 18),
        (7, 2, 20),
        (8, 1, 21),
    ]
    for y, xl, xr in box_edges:
        if y == 1:
            hline(px, w, h, xl, xr, y, G[0])
        elif y == 2:
            set_px(px, w, h, xl, y, G[0])
            set_px(px, w, h, 11, y, G[6])
            set_px(px, w, h, xr, y, G[0])
        elif y < 8:
            # Dark interior stone recess first
            hline(px, w, h, xl + 1, xr - 1, y, G[1])
            # Outer granite outline
            set_px(px, w, h, xl, y, G[0])
            set_px(px, w, h, xr, y, G[0])
            # 2px thick top-left lit granite wall bevel
            set_px(px, w, h, xl + 1, y, G[7] if y in (4, 6) else G[6])
            set_px(px, w, h, xl + 2, y, G[5])
            if xl + 3 < xr - 1:
                set_px(px, w, h, xl + 3, y, G[2])
            # Right back wall rim (partially covered later by slid-aside lid)
            set_px(px, w, h, xr - 1, y, G[4])
        else:
            # y == 8: front horizontal granite rim bevel
            set_px(px, w, h, 1, 8, G[0])
            hline(px, w, h, 2, 20, 8, G[6])
            hline(px, w, h, 3, 6, 8, G[7])
            set_px(px, w, h, 21, 8, G[0])

    # 3. Front face of the granite lunchbox (x=1..21, y=9..14)
    for y in range(9, 14):
        set_px(px, w, h, 1, y, G[0])
        set_px(px, w, h, 21, y, G[0])
        for x in range(2, 21):
            if x < 8:
                col = G[5] if x == 2 else G[4]
            elif x <= 13:
                col = G[3]
            else:
                col = G[3] if x < 19 else G[2]
            set_px(px, w, h, x, y, col)
    hline(px, w, h, 1, 21, 14, G[0])

    # Dwarven carved inset stone panels & granite speckles on left & right front face
    hline(px, w, h, 3, 6, 10, G[2])
    hline(px, w, h, 3, 6, 11, G[3])
    set_px(px, w, h, 4, 11, G[5])
    set_px(px, w, h, 6, 12, G[3])
    hline(px, w, h, 3, 6, 12, G[5])
    set_px(px, w, h, 2, 13, G[3])
    set_px(px, w, h, 7, 9, G[5])

    hline(px, w, h, 16, 19, 11, G[2])
    hline(px, w, h, 16, 19, 12, G[4])
    set_px(px, w, h, 17, 12, G[2])

    # 4. Two wedge-shaped loaves exposed inside the open triangular compartment
    # Loaf 1: front-left triangular bread wedge (x=3..9, y=4..7)
    loaf1 = {
        (5, 4): BR[1], (6, 4): BR[1], (7, 4): BR[1],
        (4, 5): BR[1], (5, 5): BR[6], (6, 5): BR[7], (7, 5): BR[6], (8, 5): BR[5],
        (3, 6): BR[1], (4, 6): BR[6], (5, 6): BR[7], (6, 6): BR[4], (7, 6): BR[6], (8, 6): BR[5],
        (4, 7): BR[4], (5, 7): BR[5], (6, 7): BR[5], (7, 7): BR[4], (8, 7): BR[3],
    }
    for (lx, ly), col in loaf1.items():
        set_px(px, w, h, lx, ly, col)

    # Loaf 2: upper-center complementary triangular bread wedge (x=9..13, y=3..7)
    loaf2 = {
        (10, 3): BR[1], (11, 3): BR[1], (12, 3): BR[1],
        (9, 4): BR[1], (10, 4): BR[7], (11, 4): BR[6], (12, 4): BR[5], (13, 4): BR[1],
        (9, 5): BR[1], (10, 5): BR[6], (11, 5): BR[7], (12, 5): BR[4], (13, 5): BR[5],
        (9, 6): BR[1], (10, 6): BR[5], (11, 6): BR[6], (12, 6): BR[5], (13, 6): BR[3],
        (9, 7): BR[1], (10, 7): BR[4], (11, 7): BR[4], (12, 7): BR[3],
    }
    for (lx, ly), col in loaf2.items():
        set_px(px, w, h, lx, ly, col)

    # 5. Thick copper clasp centered on the front face right below the exposed loaves (x=8..13, y=8..13)
    clasp_rows = [
        # y=8: heavy rim-hook catch with open center latch notch
        {8: CU[0], 9: CU[4], 10: CU[5], 11: G[1], 12: CU[4], 13: CU[0]},
        # y=9: upper plate with gleaming copper rivets
        {8: CU[0], 9: CU[5], 10: CU[3], 11: CU[3], 12: CU[4], 13: CU[0]},
        # y=10: thick horizontal clasp bar & recessed slot
        {8: CU[0], 9: CU[4], 10: CU[2], 11: CU[1], 12: CU[2], 13: CU[0]},
        # y=11: chunky lower copper buckle face
        {8: CU[0], 9: CU[4], 10: CU[3], 11: CU[3], 12: CU[2], 13: CU[0]},
        # y=12: shaded lower bevel
        {8: CU[0], 9: CU[3], 10: CU[2], 11: CU[2], 12: CU[1], 13: CU[0]},
        # y=13: bottom copper outline
        {9: CU[0], 10: CU[0], 11: CU[0], 12: CU[0]},
    ]
    for dy, row in enumerate(clasp_rows):
        y = 8 + dy
        for x, col in row.items():
            set_px(px, w, h, x, y, col)
    # Clasp cast shadow on granite
    for y in range(10, 14):
        set_px(px, w, h, 14, y, G[1])

    # 6. Matching triangular granite lid slid halfway aside to the right (x=13..30, y=0..10)
    # Overhang shadow cast by the lid onto the box's right front face
    hline(px, w, h, 14, 20, 10, G[1])
    set_px(px, w, h, 13, 7, G[1])

    lid_top_edges = [
        (0, 21, 22),
        (1, 20, 23),
        (2, 19, 24),
        (3, 17, 25),
        (4, 16, 27),
        (5, 15, 28),
        (6, 14, 29),
        (7, 13, 30),
    ]
    for y, xl, xr in lid_top_edges:
        if y == 0:
            hline(px, w, h, xl, xr, y, G[0])
        elif y < 7:
            hline(px, w, h, xl + 1, xr - 1, y, G[5])
            set_px(px, w, h, xl, y, G[0])
            set_px(px, w, h, xr, y, G[0])
            # Left slanting bevel catches top-left light + 1px left slab drop thickness
            set_px(px, w, h, xl + 1, y, G[7])
            if xl + 2 < xr:
                set_px(px, w, h, xl + 2, y, G[6])
            if xr - 1 > xl + 1:
                set_px(px, w, h, xr - 1, y, G[4])
            # Vertical left-side slab edge of the lid stepping down over the open box
            set_px(px, w, h, xl - 1 if y >= 4 else xl, y + 1, G[0])
        else:
            # y == 7: front top bevel of the lid
            set_px(px, w, h, 13, 7, G[0])
            hline(px, w, h, 14, 22, 7, G[7])
            hline(px, w, h, 23, 28, 7, G[6])
            set_px(px, w, h, 29, 7, G[4])
            set_px(px, w, h, 30, 7, G[0])

    # Carved inset triangular dwarven relief & granite flecks on top of lid
    set_px(px, w, h, 21, 3, G[3])
    set_px(px, w, h, 20, 4, G[3])
    set_px(px, w, h, 22, 4, G[4])
    set_px(px, w, h, 19, 5, G[3])
    set_px(px, w, h, 20, 5, G[6])
    set_px(px, w, h, 21, 5, G[6])
    set_px(px, w, h, 22, 5, G[5])
    set_px(px, w, h, 23, 5, G[4])
    hline(px, w, h, 19, 23, 6, G[6])
    set_px(px, w, h, 25, 5, G[4])
    set_px(px, w, h, 17, 6, G[5])
    set_px(px, w, h, 26, 6, G[6])

    # Lid 2px thick carved granite front slab edge (y=8..9) + bottom outline (y=10)
    set_px(px, w, h, 13, 8, G[0])
    hline(px, w, h, 14, 19, 8, G[4])
    hline(px, w, h, 24, 29, 8, G[3])
    set_px(px, w, h, 30, 8, G[0])

    set_px(px, w, h, 13, 9, G[0])
    hline(px, w, h, 14, 19, 9, G[2])
    hline(px, w, h, 24, 29, 9, G[2])
    set_px(px, w, h, 30, 9, G[0])

    hline(px, w, h, 13, 30, 10, G[0])

    # Matching copper latch-tab on the slid-aside lid front edge (x=20..23, y=8..10)
    set_px(px, w, h, 20, 8, CU[0])
    set_px(px, w, h, 21, 8, CU[4])
    set_px(px, w, h, 22, 8, CU[3])
    set_px(px, w, h, 23, 8, CU[0])
    set_px(px, w, h, 20, 9, CU[0])
    set_px(px, w, h, 21, 9, CU[2])
    set_px(px, w, h, 22, 9, CU[1])
    set_px(px, w, h, 23, 9, CU[0])

    return img


def build_sunken_cave_coracle():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    MUD = PAL["flagstone"]   # parched grey-taupe cave clay
    HIDE = PAL["wood"]       # stretched dark oiled oxhide boat
    BENCH = PAL["cedar"]     # weathered pale timber crossbench
    CORD = PAL["straw"]      # rawhide/wicker gunwale lashings
    SHADOW = PAL["asphalt"]  # soft opaque contact shadow

    # 1. Dried cave mud bed mask around the sunken lower/right two-thirds of the boat
    mud_mask = set()
    for y in range(8, 30):
        for x in range(1, 31):
            ang = math.atan2(y - 21.0, x - 17.0)
            wobble = 0.08 * math.sin(5.0 * ang) + 0.05 * math.cos(3.0 * ang)
            r_main = rot_ellipse_r2(x, y, 17.5, 21.3, 13.0, 7.6, -5.0) + wobble
            r_left = rot_ellipse_r2(x, y, 8.2, 23.6, 6.8, 4.6, 12.0)
            r_right = rot_ellipse_r2(x, y, 24.4, 16.8, 6.0, 5.6, -18.0)
            if min(r_main, r_left, r_right) <= 1.0:
                mud_mask.add((x, y))

    # Soft opaque contact shadow tucked under bottom rim of the mud mound
    for x, y in list(mud_mask):
        if (x, y + 1) not in mud_mask and y >= 24 and 0 <= y + 1 < h:
            set_px(px, w, h, x, y + 1, SHADOW[0])

    # Render base mud bed with top-left light and MUD[0] perimeter outline
    for x, y in mud_mask:
        is_edge = any(
            (x + dx, y + dy) not in mud_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            set_px(px, w, h, x, y, MUD[0])
        else:
            lit = (17.0 - x) * 0.05 + (21.5 - y) * 0.11
            n = ((x * 7 + y * 13) % 5) * 0.04 - 0.08
            v = lit + n
            if v > 0.35:
                col = MUD[4]
            elif v > 0.05:
                col = MUD[3]
            elif v > -0.35:
                col = MUD[2]
            else:
                col = MUD[1]
            set_px(px, w, h, x, y, col)

    # 2. Circular hide coracle tilted into the mud (+16 deg clockwise tilt: top-left high, lower-right sunken)
    cx, cy = 14.8, 12.0
    a_out, b_out = 12.0, 8.5
    a_in, b_in = 10.1, 6.8
    tilt = 16.0
    rad = math.radians(tilt)
    cs, sn = math.cos(rad), math.sin(rad)

    boat_mask = set()
    rim_mask = set()
    inner_mask = set()

    for y in range(1, 28):
        for x in range(1, 30):
            r_rim = rot_ellipse_r2(x, y, cx, cy, a_out, b_out, tilt)
            r_in = rot_ellipse_r2(x, y, cx, cy + 0.25, a_in, b_in, tilt)
            # Lower curved bowl exterior visible on front-left before dipping into mud
            mud_line_y = 21.5 + 0.28 * (x - 4) + 0.6 * math.sin(x * 0.7)
            r_hull = rot_ellipse_r2(x, y, cx - 0.7, cy + 3.6, 11.3, 8.8, 14.0)
            in_hull = (r_hull <= 1.0) and (y >= cy - 1.0) and (y <= mud_line_y)

            if r_rim <= 1.0 or in_hull:
                boat_mask.add((x, y))
                if r_in <= 1.0:
                    inner_mask.add((x, y))
                elif r_rim <= 1.0:
                    rim_mask.add((x, y))

    # Paint coracle hull, concave woven-rib interior, and thick lashed gunwale rim
    for x, y in boat_mask:
        is_outer_edge = any(
            (x + dx, y + dy) not in boat_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        dx = x - cx
        dy = y - cy
        u = dx * cs + dy * sn
        v = -dx * sn + dy * cs

        if is_outer_edge:
            set_px(px, w, h, x, y, HIDE[0])
            continue

        if (x, y) in inner_mask:
            # Concave bowl interior: shaded under top-left rim overhang, lit on inner lower-right bowl floor
            concavity_light = (u / a_in) * 0.45 + (v / b_in) * 0.65
            # Curved willow-frame rib pattern beneath stretched hide
            rib_u = abs(((u + 12.0) % 3.8) - 1.9) < 0.42
            rib_v = abs(((v + 10.0) % 3.4) - 1.7) < 0.38
            rib_bump = 0.14 if (rib_u or rib_v) else 0.0

            # Inner under-rim shadow ring
            near_rim = any(
                (x + ox, y + oy) in rim_mask
                for ox, oy in ((-1, 0), (0, -1), (-1, -1))
            )
            if near_rim:
                idx = 1
            else:
                val = concavity_light + rib_bump
                if val < -0.22:
                    idx = 1
                elif val < 0.10:
                    idx = 2
                elif val < 0.42:
                    idx = 3
                else:
                    idx = 4
            set_px(px, w, h, x, y, HIDE[idx])

        elif (x, y) in rim_mask:
            # Thick rolled hide-wrapped gunwale tube + periodic rawhide lashings
            ang_deg = (math.degrees(math.atan2(v / b_out, u / a_out)) + 360.0) % 360.0
            is_lashing = min(abs(ang_deg - a0) for a0 in (22, 72, 128, 178, 222, 268, 325)) < 6.5
            top_left_roll = (-u / a_out) * 0.5 + (-v / b_out) * 0.5
            inner_border = any(
                (x + ox, y + oy) in inner_mask
                for ox, oy in ((1, 0), (0, 1), (-1, 0), (0, -1))
            )
            if inner_border and (u < 1.5 and v < 1.0):
                set_px(px, w, h, x, y, HIDE[0])
            elif is_lashing:
                set_px(px, w, h, x, y, CORD[4] if top_left_roll > -0.1 else CORD[2])
            else:
                if top_left_roll > 0.25:
                    col = HIDE[6]
                elif top_left_roll > -0.10:
                    col = HIDE[5]
                elif top_left_roll > -0.40:
                    col = HIDE[4]
                else:
                    col = HIDE[3]
                set_px(px, w, h, x, y, col)

        else:
            # Front-left exterior curved hide hull (3/4 front face showing volume & stitched seams)
            hull_light = (-dx / 12.0) * 0.65 + ((19.5 - y) / 8.0) * 0.45
            seam = abs(((u + (y - 14) * 0.45 + 14.0) % 4.5) - 2.2)
            if y >= 21.5 + 0.22 * (x - 4):
                # Tarred lower hull crease meeting the mud
                col = HIDE[1]
            elif seam < 0.42:
                col = HIDE[2] if hull_light > -0.1 else HIDE[1]
            elif seam < 0.85 and hull_light > -0.05:
                col = HIDE[5]
            else:
                if hull_light > 0.35:
                    col = HIDE[5]
                elif hull_light > 0.02:
                    col = HIDE[4]
                elif hull_light > -0.30:
                    col = HIDE[3]
                else:
                    col = HIDE[2]
            set_px(px, w, h, x, y, col)

    # Pushed-up dried mud lip along the front-left hull base
    for x in range(4, 15):
        for y in range(19, 27):
            if (x, y) in boat_mask and (x, y + 1) in mud_mask and (x, y + 1) not in boat_mask:
                set_px(px, w, h, x, y, HIDE[0])
                if (x, y + 2) in mud_mask:
                    set_px(px, w, h, x, y + 1, MUD[4] if x < 11 else MUD[3])

    # 3. Single wooden crossbench spanning across the exposed circular interior
    bx1, by1 = 6.8, 14.4
    bx2, by2 = 22.4, 7.7
    bdx, bdy = bx2 - bx1, by2 - by1
    blen = math.hypot(bdx, bdy)
    ux, uy = bdx / blen, bdy / blen
    nx, ny = -uy, ux  # points down-right

    # Drop shadow cast by crossbench onto the concave hide interior
    for x, y in inner_mask:
        rx, ry = x - bx1, y - by1
        s = rx * ux + ry * uy
        p = rx * nx + ry * ny
        if 0.6 <= s <= blen - 0.6 and 2.3 <= p <= 4.3:
            cur = px[x, y]
            set_px(px, w, h, x, y, HIDE[0] if cur == HIDE[1] else HIDE[1])

    # Wooden crossbench plank top plane, wood grain, 3/4 front thickness, and end-lashings
    for y in range(5, 19):
        for x in range(5, 25):
            if (x, y) not in inner_mask and (x, y) not in rim_mask:
                continue
            rx, ry = x - bx1, y - by1
            s = rx * ux + ry * uy
            p = rx * nx + ry * ny
            if -0.3 <= s <= blen + 0.3 and -1.85 <= p <= 2.55:
                # Cord lashing brackets at both ends where plank joins gunwale
                if (s < 1.1 or s > blen - 1.1) and -1.2 <= p <= 1.8:
                    set_px(px, w, h, x, y, CORD[4] if p < 0.3 else CORD[2])
                elif p < -1.10:
                    set_px(px, w, h, x, y, BENCH[0])
                elif p < -0.30:
                    set_px(px, w, h, x, y, BENCH[6])
                elif p < 0.95:
                    grain = ((int(round(s)) * 3 + int(round(p * 2))) % 5 == 0)
                    set_px(px, w, h, x, y, BENCH[4] if grain else BENCH[5])
                elif p < 1.85:
                    set_px(px, w, h, x, y, BENCH[3] if s < blen * 0.55 else BENCH[2])
                else:
                    set_px(px, w, h, x, y, BENCH[0])

    # 4. Crescent of cracked dried cave mud encroaching OVER the sunken lower rim
    crescent_mask = set()
    for y in range(13, 29):
        for x in range(10, 30):
            if (x, y) not in mud_mask and (x, y) not in boat_mask:
                continue
            # Concave inner cutout leaves upper bowl & crossbench clear while burying lower rim arc
            r_cut = rot_ellipse_r2(x, y, 13.7, 10.1, 10.7, 7.4, 14.0)
            in_sector = (x + 0.62 * y >= 22.8) and (y >= 13)
            if r_cut > 1.0 and in_sector:
                # Keep inside outer mud silhouette (or tightly hugging buried lower-right rim)
                if (x, y) in mud_mask or ((x, y) in boat_mask and y >= 15):
                    crescent_mask.add((x, y))

    # Contact shadow of encroaching mud lip onto the coracle's inner hide basin
    for x, y in crescent_mask:
        if (x, y - 1) in inner_mask and (x, y - 1) not in crescent_mask:
            set_px(px, w, h, x, y - 1, HIDE[0])

    # Paint the crescent of dried mud draped over the lower rim
    for x, y in crescent_mask:
        is_outer_perimeter = any(
            (x + dx, y + dy) not in mud_mask and (x + dx, y + dy) not in crescent_mask and (x + dx, y + dy) not in boat_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        is_inner_crescent_lip = any(
            (x + dx, y + dy) in boat_mask and (x + dx, y + dy) not in crescent_mask
            for dx, dy in ((-1, 0), (0, -1), (-1, -1), (1, -1))
        )
        if is_outer_perimeter:
            set_px(px, w, h, x, y, MUD[0])
        elif is_inner_crescent_lip:
            set_px(px, w, h, x, y, MUD[0])
        else:
            # Highlight raised mud ridge where crescent drapes over the buried lower rim
            near_inner_lip = any(
                (x + dx, y + dy) in boat_mask and (x + dx, y + dy) not in crescent_mask
                for dx, dy in ((-2, 0), (0, -2), (-1, -2), (0, -1))
            )
            over_buried_rim = (x, y) in rim_mask
            if near_inner_lip:
                col = MUD[5] if x < 23 else MUD[4]
            elif over_buried_rim:
                col = MUD[4]
            else:
                lit = (19.0 - x) * 0.04 + (22.0 - y) * 0.13
                if lit > 0.30:
                    col = MUD[4]
                elif lit > -0.05:
                    col = MUD[3]
                elif lit > -0.40:
                    col = MUD[2]
                else:
                    col = MUD[1]
            set_px(px, w, h, x, y, col)

    # 5. Sharp branching desiccation cracks across the mud crescent and surrounding mud bed
    all_mud_interior = {
        (x, y) for (x, y) in (mud_mask | crescent_mask)
        if (x not in range(2, 16) or y >= 22 or (x, y) in crescent_mask or (x, y) not in boat_mask)
        and all(
            (x + dx, y + dy) in (mud_mask | crescent_mask | boat_mask)
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
    }

    crack_segments = [
        # Main branching crack right across the mud crescent over the lower rim
        ((16, 19), (18, 22)),
        ((18, 22), (15, 25)),
        ((18, 22), (21, 25)),
        # Upper-right crescent crack over buried lower-right gunwale
        ((22, 17), (24, 20)),
        ((24, 20), (27, 20)),
        ((24, 20), (25, 23)),
        # Left crescent tip & front mud bed crack
        ((12, 21), (10, 24)),
        ((10, 24), (7, 25)),
        ((10, 24), (12, 27)),
        # Far-right mud bank crack
        ((26, 14), (28, 16)),
    ]

    crack_pixels = set()
    for (x0, y0), (x1, y1) in crack_segments:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        cxp, cyp = x0, y0
        while True:
            if (cxp, cyp) in all_mud_interior:
                set_px(px, w, h, cxp, cyp, MUD[0])
                crack_pixels.add((cxp, cyp))
            if cxp == x1 and cyp == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                cxp += sx
            if e2 <= dx:
                err += dx
                cyp += sy

    # Parched mud-flake edge highlights catching top-left light on the south/east side of cracks
    for cxp, cyp in crack_pixels:
        hx, hy = cxp + 1, cyp + 1
        if (hx, hy) in all_mud_interior and (hx, hy) not in crack_pixels:
            set_px(px, w, h, hx, hy, MUD[5] if hy <= 23 else MUD[4])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-blue-cave-cup-fungus", (32, 16), build_blue_cave_cup_fungus()),
        ("fa-dwarven-stone-lunchbox", (32, 16), build_dwarven_stone_lunchbox()),
        ("fa-sunken-cave-coracle", (32, 32), build_sunken_cave_coracle()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()