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
    (rgba[0], rgba[1], rgba[2])
    for cols in PAL.values()
    for rgba in cols
}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            px(img, x, y, color)


def draw_squat_flask(img, cx, ramp_name):
    c = PAL[ramp_name]
    g = PAL["glass"]
    w_col = PAL["white"][6]
    wd = PAL["wood"]
    cd = PAL["cedar"]

    # Cork stopper (y = 2..4)
    hline(img, cx - 1, cx + 1, 2, wd[0])
    for y in (3, 4):
        px(img, cx - 2, y, wd[0])
        px(img, cx - 1, y, cd[6] if y == 3 else cd[5])
        px(img, cx, y, cd[5] if y == 3 else cd[4])
        px(img, cx + 1, y, cd[3] if y == 3 else cd[2])
        px(img, cx + 2, y, wd[0])

    # Flared glass mouth lip (y = 5)
    px(img, cx - 3, 5, g[1])
    px(img, cx - 2, 5, w_col)
    px(img, cx - 1, 5, g[6])
    px(img, cx, 5, g[5])
    px(img, cx + 1, 5, g[4])
    px(img, cx + 2, 5, g[3])
    px(img, cx + 3, 5, g[0])

    # Short neck (y = 6..7)
    for y in (6, 7):
        px(img, cx - 2, y, g[1])
        px(img, cx - 1, y, g[6])
        px(img, cx, y, g[3])
        px(img, cx + 1, y, g[2])
        px(img, cx + 2, y, g[0])

    # Squat glass shoulder above liquid meniscus (y = 8..9)
    px(img, cx - 3, 8, g[1])
    px(img, cx - 2, 8, w_col)
    px(img, cx - 1, 8, g[5])
    px(img, cx, 8, g[3])
    px(img, cx + 1, 8, g[3])
    px(img, cx + 2, 8, g[2])
    px(img, cx + 3, 8, g[0])

    px(img, cx - 4, 9, g[1])
    px(img, cx - 3, 9, w_col)
    px(img, cx - 2, 9, g[5])
    for dx in (-1, 0, 1):
        px(img, cx + dx, 9, c[4])
    px(img, cx + 2, 9, g[3])
    px(img, cx + 3, 9, g[2])
    px(img, cx + 4, 9, g[0])

    # 3/4 elliptical meniscus & wide squat belly (y = 10..18)
    px(img, cx - 5, 10, c[0])
    px(img, cx - 4, 10, c[3])
    px(img, cx - 3, 10, w_col)
    for dx in (-2, -1, 0):
        px(img, cx + dx, 10, c[5])
    px(img, cx + 1, 10, c[4])
    px(img, cx + 2, 10, c[4])
    px(img, cx + 3, 10, c[2])
    px(img, cx + 4, 10, c[1])
    px(img, cx + 5, 10, c[0])

    belly_rows = {
        11: [c[0], c[4], w_col, c[5], c[3], c[3], c[3], c[2], c[2], c[1], c[0]],
        12: [c[0], c[4], w_col, c[4], c[3], c[3], c[3], c[2], c[1], c[1], c[0]],
        13: [c[0], c[3], c[5], c[3], c[3], c[3], c[2], c[2], c[1], c[1], c[0]],
        14: [c[0], c[3], c[3], c[3], c[2], c[2], c[2], c[1], c[1], c[1], c[0]],
        15: [c[0], c[2], c[3], c[3], c[3], c[2], c[2], c[1], c[1], c[0], c[0]],
    }
    for y, cols in belly_rows.items():
        for i, col in enumerate(cols):
            px(img, cx - 5 + i, y, col)

    # Lower rounded base nestled in shallow wing tray (y = 16..18)
    row16 = [c[0], c[2], c[3], c[4], c[3], c[2], c[1], c[1], c[0]]
    for i, col in enumerate(row16):
        px(img, cx - 4 + i, 16, col)

    row17 = [c[0], c[2], c[2], c[2], c[1], c[1], c[0]]
    for i, col in enumerate(row17):
        px(img, cx - 3 + i, 17, col)

    hline(img, cx - 3, cx + 3, 18, c[0])


def make_foldout_reagent_case():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wd = PAL["wood"]
    cd = PAL["cedar"]
    dw = PAL["darkwood"]
    yl = PAL["yellow"]
    ink = PAL["ink"]
    gl = PAL["glass"]
    cr = PAL["cream"]
    gr = PAL["green"]

    # Contact shadows under wings and deep center box
    hline(img, 3, 15, 26, ink[0])
    hline(img, 5, 15, 27, ink[1])
    hline(img, 32, 44, 26, ink[0])
    hline(img, 32, 42, 27, ink[1])
    hline(img, 14, 33, 28, ink[1])
    hline(img, 15, 32, 29, ink[0])
    hline(img, 17, 30, 30, ink[1])

    # Foldout brass support struts under inner corners of both wings
    for sx, sy in ((13, 25), (14, 26), (34, 25), (33, 26)):
        px(img, sx, sy, yl[0])
    px(img, 14, 25, yl[2])
    px(img, 33, 25, yl[1])

    # --- LEFT SHALLOW WING (x = 1..15, y = 13..25) ---
    hline(img, 2, 14, 13, wd[0])
    vline(img, 1, 14, 24, wd[0])
    hline(img, 2, 14, 25, wd[0])

    # Left tray top rim & dark recessed bed
    hline(img, 2, 14, 14, cd[5])
    px(img, 2, 14, cd[6])
    vline(img, 2, 15, 19, cd[5])
    vline(img, 14, 15, 18, wd[4])
    rect(img, 3, 15, 13, 18, dw[2])
    hline(img, 3, 13, 15, dw[1])
    vline(img, 3, 15, 18, dw[1])

    # --- RIGHT SHALLOW WING (x = 32..46, y = 13..25) ---
    hline(img, 33, 45, 13, wd[0])
    vline(img, 46, 14, 24, wd[0])
    hline(img, 33, 45, 25, wd[0])

    # Right tray top rim & dark recessed bed
    hline(img, 33, 45, 14, cd[4])
    vline(img, 33, 15, 18, cd[4])
    vline(img, 45, 15, 19, wd[3])
    rect(img, 34, 15, 44, 18, dw[2])
    hline(img, 34, 44, 15, dw[1])
    vline(img, 34, 15, 18, dw[1])

    # Draw squat flasks seated inside the two wing trays
    draw_squat_flask(img, 8, "red")
    draw_squat_flask(img, 39, "blue")

    # Draw front rims and shallow front walls of both wings (overlapping flask bases)
    # Left wing front
    hline(img, 2, 14, 19, cd[5])
    px(img, 2, 19, cd[6])
    hline(img, 2, 14, 20, wd[2])
    hline(img, 2, 14, 21, wd[5])
    hline(img, 2, 14, 22, wd[4])
    hline(img, 2, 14, 23, wd[3])
    hline(img, 2, 14, 24, wd[2])
    # Woodgrain accents & corner rivet on left wing
    hline(img, 4, 8, 22, wd[5])
    hline(img, 9, 12, 23, wd[2])
    px(img, 2, 23, yl[3])
    px(img, 2, 24, yl[1])

    # Right wing front
    hline(img, 33, 45, 19, cd[4])
    hline(img, 33, 45, 20, wd[2])
    hline(img, 33, 45, 21, wd[4])
    hline(img, 33, 45, 22, wd[3])
    hline(img, 33, 45, 23, wd[3])
    hline(img, 33, 45, 24, wd[2])
    vline(img, 45, 21, 24, wd[2])
    px(img, 45, 24, wd[1])
    # Woodgrain accents & corner rivet on right wing
    hline(img, 35, 39, 21, wd[5])
    hline(img, 39, 43, 23, wd[2])
    px(img, 45, 23, yl[2])
    px(img, 45, 24, yl[0])

    # --- DEEP CENTER OAK BOX (x = 15..32, y = 8..28) ---
    hline(img, 16, 31, 8, wd[0])
    vline(img, 15, 9, 27, wd[0])
    vline(img, 32, 9, 27, wd[0])
    hline(img, 16, 31, 28, wd[0])

    # Center box oak top rim (y = 9..16)
    hline(img, 16, 25, 9, cd[5])
    hline(img, 26, 31, 9, cd[4])
    px(img, 16, 9, cd[6])
    vline(img, 16, 10, 16, cd[5])
    vline(img, 31, 10, 16, wd[5])

    # Recessed oak interior & dividers (x = 17..30, y = 10..15)
    rect(img, 17, 10, 30, 15, dw[1])
    rect(img, 18, 11, 29, 15, dw[2])
    # Two oak compartment dividers at x = 21 and x = 26
    for dx in (21, 26):
        px(img, dx, 10, cd[4])
        vline(img, dx, 11, 15, wd[3])
        px(img, dx, 11, wd[5])

    # Subtle tucked supplies inside center compartments (parchment label & tiny stoppered vials)
    rect(img, 18, 12, 20, 14, cr[3])
    hline(img, 18, 19, 12, cr[5])
    # Two tiny stoppered glass ampoules in middle compartment
    px(img, 22, 12, cd[4])
    px(img, 23, 12, gl[5])
    px(img, 22, 13, gl[4])
    px(img, 24, 13, cd[4])
    px(img, 25, 13, gl[5])
    px(img, 24, 14, gl[3])
    # Small green reagent vial top in right compartment
    px(img, 28, 12, cd[3])
    px(img, 28, 13, gr[4])
    px(img, 29, 13, gr[2])
    px(img, 28, 14, gr[2])

    # Front rim of center box top plane (y = 16)
    hline(img, 16, 23, 16, cd[5])
    hline(img, 24, 31, 16, cd[4])
    px(img, 16, 16, cd[6])

    # Deep front face of center oak box (y = 17..27)
    hline(img, 16, 31, 17, wd[2])
    for y in range(18, 28):
        for x in range(16, 32):
            if y <= 20:
                col = wd[5] if x <= 23 else (wd[4] if x <= 29 else wd[3])
            elif y == 21:
                col = wd[3] if x <= 26 else wd[2]
            elif y <= 25:
                col = wd[4] if x <= 21 else (wd[3] if x <= 29 else wd[2])
            else:
                col = wd[3] if x <= 20 else wd[2]
            px(img, x, y, col)

    # Oak grain highlights & bottom brass corner brackets on center box
    hline(img, 17, 20, 18, cd[4])
    hline(img, 17, 19, 22, wd[5])
    hline(img, 27, 30, 24, wd[2])

    # Bottom-left & bottom-right brass corner mounts
    for bx, col_hi, col_lo in ((16, yl[4], yl[2]), (30, yl[3], yl[1])):
        rect(img, bx, 26, bx + 1, 27, col_lo)
        px(img, bx, 26, col_hi)

    # Side brass hinges joining wings to deep center box
    for hy in (14, 19):
        # Left hinge
        px(img, 14, hy, yl[4])
        px(img, 15, hy, yl[5])
        px(img, 16, hy, yl[3])
        px(img, 14, hy + 1, yl[0])
        px(img, 15, hy + 1, yl[2])
        px(img, 16, hy + 1, yl[0])
        # Right hinge
        px(img, 31, hy, yl[3])
        px(img, 32, hy, yl[4])
        px(img, 33, hy, yl[2])
        px(img, 31, hy + 1, yl[0])
        px(img, 32, hy + 1, yl[1])
        px(img, 33, hy + 1, yl[0])

    # --- PROMINENT BRASS CLASP ON DEEP CENTER BOX (x = 21..26, y = 16..24) ---
    # Drop shadow under clasp
    hline(img, 22, 25, 24, wd[1])
    hline(img, 23, 24, 25, wd[1])

    # Clasp outline
    hline(img, 21, 26, 16, yl[0])
    vline(img, 21, 16, 22, yl[0])
    vline(img, 26, 16, 22, yl[0])
    px(img, 22, 23, yl[0])
    px(img, 25, 23, yl[0])
    hline(img, 23, 24, 24, yl[0])

    # Clasp top fold & front plate shading
    px(img, 22, 16, yl[5])
    px(img, 23, 16, yl[5])
    px(img, 24, 16, yl[4])
    px(img, 25, 16, yl[3])

    rect(img, 22, 17, 25, 22, yl[3])
    px(img, 22, 17, yl[5])
    px(img, 23, 17, yl[4])
    vline(img, 22, 18, 21, yl[4])
    vline(img, 25, 18, 22, yl[2])
    px(img, 25, 22, yl[1])
    px(img, 23, 23, yl[2])
    px(img, 24, 23, yl[1])

    # Clasp raised hasp bar & dark keyhole recess
    hline(img, 23, 24, 18, yl[5])
    rect(img, 23, 19, 24, 20, yl[0])
    px(img, 23, 21, yl[4])
    px(img, 24, 21, yl[2])

    return img


def make_gourd_stopper_jar():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    pk = PAL["pink"]
    rt = PAL["rooftile"]
    ink = PAL["ink"]
    yl = PAL["yellow"]
    og = PAL["orange"]
    cr = PAL["cream"]
    st = PAL["straw"]

    # Ground contact shadow
    hline(img, 8, 23, 30, ink[0])
    hline(img, 6, 25, 29, ink[0])
    hline(img, 7, 24, 28, ink[1])

    # --- LOW PLUM-COLORED CROCK (x = 2..29, y = 12..28) ---
    row_spans = {
        15: (6, 25),
        16: (5, 26),
        17: (5, 26),
        18: (4, 27),
        19: (4, 27),
        20: (4, 27),
        21: (4, 27),
        22: (4, 27),
        23: (4, 27),
        24: (4, 27),
        25: (5, 26),
        26: (5, 26),
        27: (6, 25),
        28: (8, 23),
    }

    for y, (x0, x1) in row_spans.items():
        for x in range(x0, x1 + 1):
            if y == 28 or x == x0 or x == x1:
                px(img, x, y, pk[0])
            elif y == 27 and (x <= x0 + 1 or x >= x1 - 1):
                px(img, x, y, pk[0])
            else:
                dx = (x - 10.0) / 1.15
                dy = (y - 19.0) * 1.1
                dist = math.hypot(dx, dy)
                if dist < 4.2:
                    col = pk[3]
                elif dist < 9.2:
                    col = pk[2]
                elif dist < 13.5:
                    col = pk[1]
                else:
                    col = rt[1]

                # Horizontal wheel-thrown groove & rib around y = 23..24
                if y == 23:
                    col = pk[1] if x < 14 else (rt[1] if x < 23 else pk[0])
                elif y == 24 and 6 <= x <= 14:
                    col = pk[3] if x <= 10 else pk[2]

                px(img, x, y, col)

    # Ceramic glaze specular highlight on upper-left plum belly
    rect(img, 7, 19, 8, 21, pk[4])
    px(img, 7, 19, pk[5])
    px(img, 9, 20, pk[4])

    # Small side lug handles (x = 2..3 and x = 28..29, y = 19..22)
    for y in range(19, 23):
        # Left lug handle (top-left lit)
        px(img, 2, y, pk[0])
        px(img, 3, y, pk[0] if y in (19, 22) else (pk[3] if y == 20 else pk[2]))
        px(img, 4, y, pk[3] if y == 20 else pk[2])
        # Right lug handle (shaded)
        px(img, 29, y, pk[0])
        px(img, 28, y, pk[0] if y in (19, 22) else (pk[1] if y == 20 else rt[1]))
        px(img, 27, y, pk[1] if y == 20 else rt[1])

    # Thick rolled ceramic mouth rim in 3/4 view (cx = 15.5, cy = 15.0)
    for y in range(12, 19):
        for x in range(6, 26):
            nx = (x - 15.5) / 10.0
            ny = (y - 15.0) / 3.3
            r2 = nx * nx + ny * ny
            if r2 <= 1.05:
                # Inner dark mouth cavity
                inx = (x - 15.5) / 7.2
                iny = (y - 15.2) / 1.9
                if inx * inx + iny * iny <= 1.0:
                    px(img, x, y, pk[0] if x < 16 else ink[0])
                elif r2 >= 0.78:
                    px(img, x, y, pk[0])
                else:
                    if x <= 12 and y <= 16:
                        col = pk[4] if (x <= 10 and y <= 15) else pk[3]
                    elif x <= 18:
                        col = pk[3] if y <= 14 else pk[2]
                    else:
                        col = pk[2] if y <= 15 else pk[1]
                    px(img, x, y, col)

    # Cast shadow from overhanging gourd belly onto front of plum crock
    hline(img, 10, 21, 21, pk[0])
    hline(img, 11, 21, 22, pk[0])
    px(img, 22, 20, pk[0])
    px(img, 22, 21, rt[1])
    hline(img, 12, 20, 23, rt[1])

    # --- DRIED GOLDEN GOURD STOPPER WITH OVERHANGING PALE BELLY ---
    gourd_spans = {
        6: (13, 18),
        7: (11, 20),
        8: (11, 20),
        9: (11, 20),
        10: (11, 20),  # gourd waist
        11: (11, 20),
        12: (10, 21),
        13: (10, 21),
        14: (9, 22),
        15: (8, 23),   # swells forward over the front rim
        16: (8, 23),
        17: (8, 23),
        18: (8, 23),
        19: (9, 22),
        20: (10, 21),
        21: (12, 19),
    }

    for y, (x0, x1) in gourd_spans.items():
        for x in range(x0, x1 + 1):
            is_border = (
                y in (6, 21)
                or x == x0
                or x == x1
                or (y == 7 and x in (11, 20))
                or (y == 20 and x in (10, 21))
            )
            if is_border:
                outline_col = cr[0] if (y >= 17 and 11 <= x <= 18) else yl[0]
                px(img, x, y, outline_col)
                continue

            if y <= 10:
                # Upper dried golden bulb & waist
                if y == 10:
                    # Cinched waist shading
                    col = yl[3] if x <= 14 else (yl[2] if x <= 17 else yl[1])
                else:
                    if x <= 13 and y <= 8:
                        col = yl[5]
                    elif x <= 15:
                        col = yl[4]
                    elif x <= 17:
                        col = yl[3] if y <= 8 else og[4]
                    else:
                        col = yl[2] if x == 18 else yl[1]
                px(img, x, y, col)
            elif y <= 12:
                # Golden shoulder flaring into lower belly
                if x <= 13:
                    col = yl[5] if y == 12 else yl[4]
                elif x <= 16:
                    col = yl[4] if y == 12 else yl[3]
                elif x <= 18:
                    col = og[4] if y == 11 else yl[3]
                else:
                    col = yl[2] if x == 19 else yl[1]
                px(img, x, y, col)
            else:
                # Overhanging pale cream-gold belly (y = 13..20)
                dx = (x - 13.2) / 1.15
                dy = (y - 15.8) * 1.15
                dist = math.hypot(dx, dy)
                if dist < 2.3:
                    col = cr[6]
                elif dist < 4.3:
                    col = cr[5]
                elif dist < 6.0:
                    col = yl[5] if y <= 14 else cr[4]
                elif dist < 7.6:
                    col = yl[3] if y <= 14 else cr[3]
                elif dist < 9.0:
                    col = cr[2]
                else:
                    col = cr[1] if y >= 17 else yl[1]
                px(img, x, y, col)

    # Organic contour rib details on gourd
    px(img, 16, 14, yl[4])
    px(img, 17, 15, cr[4])
    px(img, 17, 16, cr[4])
    px(img, 16, 19, cr[2])

    # Dry woody calyx ring at stem base (y = 6)
    px(img, 14, 6, st[0])
    px(img, 15, 6, st[2])
    px(img, 16, 6, st[1])
    px(img, 17, 6, st[0])

    # Crooked woody stem rising and hooking above the gourd (y = 1..5, x = 13..20)
    # y = 5
    px(img, 14, 5, st[0])
    px(img, 15, 5, st[3])
    px(img, 16, 5, st[1])
    px(img, 17, 5, st[0])
    # y = 4 (jogs left + hooked tip on right)
    px(img, 13, 4, st[0])
    px(img, 14, 4, st[4])
    px(img, 15, 4, st[2])
    px(img, 16, 4, st[0])
    hline(img, 18, 20, 4, st[0])
    # y = 3
    px(img, 13, 3, st[0])
    px(img, 14, 3, st[4])
    px(img, 15, 3, st[2])
    px(img, 16, 3, st[0])
    px(img, 17, 3, st[0])
    px(img, 18, 3, st[2])
    px(img, 19, 3, st[1])
    px(img, 20, 3, st[0])
    # y = 2 (top crooked arch)
    px(img, 14, 2, st[0])
    px(img, 15, 2, st[5])
    px(img, 16, 2, st[4])
    px(img, 17, 2, st[3])
    px(img, 18, 2, st[2])
    px(img, 19, 2, st[0])
    # y = 1
    hline(img, 15, 18, 1, st[0])

    return img


def make_split_vanilla_bundle():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    cd = PAL["cedar"]
    ch = PAL["cha"]
    cr = PAL["cream"]
    ink = PAL["ink"]

    # Ground contact shadow
    hline(img, 3, 21, 14, ink[0])
    hline(img, 2, 3, 13, ink[0])
    px(img, 21, 13, ink[0])

    # --- THICK BUNDLE OF DARK BROWN VANILLA PODS (x = 1..22, y = 1..13) ---
    # Back-top pod behind split pod (y = 1..2)
    hline(img, 5, 20, 1, dw[0])
    px(img, 4, 2, dw[0])
    hline(img, 5, 20, 2, dw[4])
    hline(img, 6, 9, 2, wd[4])
    hline(img, 16, 19, 2, wd[4])

    # Left clustered 3/4 pod ends (x = 1..4, y = 3..12)
    px(img, 3, 3, dw[0])
    px(img, 2, 4, dw[0])
    px(img, 3, 4, wd[4])
    px(img, 2, 5, dw[0])
    px(img, 3, 5, dw[3])
    px(img, 1, 6, dw[0])
    px(img, 2, 6, dw[4])
    px(img, 3, 6, dw[1])

    # Front-upper pod (y = 7..8)
    px(img, 1, 7, dw[0])
    px(img, 2, 7, wd[4])
    hline(img, 3, 21, 7, wd[4])
    hline(img, 5, 9, 7, wd[5])
    px(img, 1, 8, dw[0])
    px(img, 2, 8, dw[3])
    hline(img, 3, 21, 8, dw[3])

    # Front-middle pod (y = 9..10)
    px(img, 1, 9, dw[0])
    px(img, 2, 9, dw[1])
    hline(img, 3, 21, 9, dw[0])
    px(img, 1, 10, dw[0])
    px(img, 2, 10, wd[3])
    hline(img, 3, 16, 10, dw[4])
    hline(img, 17, 21, 10, dw[3])

    # Front-bottom pod (y = 11..13)
    px(img, 2, 11, dw[0])
    hline(img, 3, 20, 11, dw[1])
    px(img, 2, 12, dw[0])
    px(img, 3, 12, dw[3])
    hline(img, 4, 20, 12, dw[2])
    hline(img, 3, 20, 13, dw[0])

    # --- FOUR FANNING HOOKED VANILLA TIPS AT RIGHT END (x = 21..30, y = 1..14) ---
    # Hook 1 (top-right J-hook curling up and back left)
    hline(img, 21, 24, 4, dw[3])
    hline(img, 21, 23, 3, wd[4])
    px(img, 25, 4, dw[0])
    px(img, 25, 3, wd[4])
    px(img, 26, 3, dw[0])
    px(img, 26, 2, wd[3])
    px(img, 25, 1, dw[3])
    px(img, 24, 1, dw[1])
    px(img, 24, 2, dw[0])  # curled hook tip with open hollow at (25,2) & (24,3)

    # Hook 2 (upper-middle pod fanning out to x = 30 and hooking up)
    hline(img, 22, 28, 6, wd[4])
    hline(img, 26, 28, 6, dw[4])
    hline(img, 22, 27, 7, dw[0])
    px(img, 29, 6, dw[0])
    px(img, 29, 5, dw[4])
    px(img, 30, 5, dw[0])
    px(img, 30, 4, dw[3])
    px(img, 29, 3, dw[3])
    px(img, 28, 3, dw[1])
    px(img, 28, 4, dw[0])  # curled hook tip with open hollow at (29,4) & (28,5)

    # Hook 3 (lower-middle pod fanning out to x = 30 and hooking down)
    hline(img, 22, 28, 9, dw[4])
    hline(img, 26, 28, 9, dw[3])
    hline(img, 22, 29, 10, dw[1])
    px(img, 29, 11, dw[3])
    px(img, 30, 11, dw[0])
    px(img, 29, 12, dw[2])
    px(img, 30, 12, dw[0])
    px(img, 29, 13, dw[0])
    px(img, 28, 13, dw[1])
    px(img, 27, 13, dw[0])
    px(img, 27, 12, dw[0])  # curled hook tip with open hollow at (28,11..12)

    # Hook 4 (bottom pod fanning down-right and hooking under/left)
    hline(img, 21, 22, 11, dw[2])
    hline(img, 21, 24, 12, dw[3])
    px(img, 24, 13, dw[2])
    px(img, 25, 13, dw[0])
    px(img, 24, 14, dw[0])
    px(img, 23, 14, dw[1])
    px(img, 22, 14, dw[0])  # curled bottom tip with open hollow at (22..23, 13)

    # --- CREAM RAFFIA BAND BINDING THE BUNDLE (x = 10..15, y = 0..13) ---
    # Pinch shadows alongside the band
    vline(img, 9, 7, 12, dw[0])
    vline(img, 15, 7, 12, dw[0])

    # Top-back wrap of raffia band over the bundle (x = 11..15, y = 0..1)
    hline(img, 12, 14, 0, cr[0])
    px(img, 11, 1, cr[0])
    px(img, 12, 1, cr[6])
    px(img, 13, 1, cr[5])
    px(img, 14, 1, cr[4])
    px(img, 15, 1, cr[0])

    # Front vertical wrap of raffia band (x = 10..14, y = 7..13)
    for y in range(7, 13):
        px(img, 10, y, cr[1])
        px(img, 14, y, cr[1] if y < 11 else cr[0])
        if y in (7, 9):
            px(img, 11, y, cr[6])
            px(img, 12, y, cr[5])
            px(img, 13, y, cr[4])
        elif y in (8, 11):
            # Woven raffia strand crease
            px(img, 11, y, cr[4])
            px(img, 12, y, cr[3])
            px(img, 13, y, cr[2])
        else:
            px(img, 11, y, cr[5])
            px(img, 12, y, cr[4])
            px(img, 13, y, cr[3])
    hline(img, 10, 14, 13, cr[0])

    # Raffia tie knot on front (x = 11..13, y = 9..10) & short loose tail wisps
    px(img, 10, 9, cr[0])
    px(img, 11, 9, cr[6])
    px(img, 12, 9, cr[6])
    px(img, 13, 9, cr[4])
    px(img, 14, 9, cr[0])
    px(img, 11, 10, cr[5])
    px(img, 12, 10, cr[3])
    px(img, 13, 10, cr[1])

    # Short splayed raffia tail ends framed against the dark pods
    px(img, 9, 11, cr[5])
    px(img, 8, 12, cr[3])
    px(img, 15, 11, cr[4])
    px(img, 16, 12, cr[2])

    # --- ONE SPLIT VANILLA POD ACROSS THE TOP (x = 3..21, y = 2..6) ---
    # Left tapered end of split pod
    px(img, 3, 4, dw[0])
    px(img, 3, 5, dw[0])
    px(img, 4, 3, dw[0])
    px(img, 4, 4, ch[6])
    px(img, 4, 5, ch[5])
    px(img, 4, 6, dw[0])

    # Lengthwise split body: dark outer skin (y=2,6), bright golden-tan cut walls (y=3,5),
    # and dark speckled caviar core (y=4)
    for x in range(5, 21):
        px(img, x, 2, dw[0] if x % 4 != 1 else dw[2])
        px(img, x, 3, ch[7] if x <= 13 else (ch[6] if x <= 18 else cd[4]))
        if x % 2 == 0:
            px(img, x, 4, dw[1])
        elif x % 3 == 0:
            px(img, x, 4, wd[3])
        else:
            px(img, x, 4, ch[4])
        px(img, x, 5, ch[6] if x <= 12 else (ch[5] if x <= 18 else cd[3]))
        px(img, x, 6, dw[0] if x % 4 != 2 else dw[1])

    # Right convergence of split pod into top hooked stem (x = 21)
    px(img, 21, 2, dw[0])
    px(img, 21, 3, wd[4])
    px(img, 21, 4, ch[5])
    px(img, 21, 5, dw[0])

    return img


def validate_sprite(sprite_id, img, expected_size):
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
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-foldout-reagent-case", (48, 32), make_foldout_reagent_case()),
        ("fa-gourd-stopper-jar", (32, 32), make_gourd_stopper_jar()),
        ("fa-split-vanilla-bundle", (32, 16), make_split_vanilla_bundle()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()