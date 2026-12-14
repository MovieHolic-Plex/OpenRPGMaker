import math
import os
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
VALID_RGB = {rgba[:3] for cols in PAL.values() for rgba in cols}


def C(ramp, idx):
    return PAL[ramp][idx]


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(img, x, y, col)


def vline(img, x, y0, y1, col):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(img, x, y, col)


def draw_wizards_accordion_book():
    """32x16 concertina spellbook standing in zigzag folds between purple hardcovers."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    # Bottom zigzag y-coordinates across x = 1..30 for grounded contact shadow
    y_bot_map = {}
    for x in range(1, 6):
        y_bot_map[x] = 10 + (x - 1)  # 10..14
    for x in range(6, 11):
        y_bot_map[x] = 13 - (x - 6)  # 13..9
    for x in range(11, 16):
        y_bot_map[x] = 9 + (x - 11)  # 9..13
    for x in range(16, 21):
        y_bot_map[x] = 13 - (x - 16)  # 13..9
    for x in range(21, 26):
        y_bot_map[x] = 9 + (x - 21)  # 9..13
    for x in range(26, 31):
        y_bot_map[x] = 14 - (x - 26)  # 14..10

    # 1. Soft opaque contact shadow hugging the zigzag lower edge
    for x, yb in y_bot_map.items():
        put(img, x, yb + 1, C("ink", 0))
        if 5 <= x <= 26:
            put(img, x, yb + 2, C("pavement", 0))

    # 2. Left Deep-Violet Hardcover (x = 0..5, sloping \ from back-left to front)
    vline(img, 0, 1, 10, C("ink", 0))
    for x in range(1, 6):
        dx = x - 1  # 0..4
        yt = dx
        yb = 10 + dx
        put(img, x, yt, C("ink", 0))          # top board outline
        put(img, x, yt + 1, C("white", 0))    # lit 3/4 top board plane
        put(img, x, yt + 2, C("concrete", 1)) # top board bevel
        for y in range(yt + 3, yb):
            if x == 5:
                put(img, x, y, C("ink", 0))   # front inner cover edge
            elif y <= yt + 5:
                put(img, x, y, C("ink", 2) if x < 4 else C("concrete", 1))
            else:
                put(img, x, y, C("rooftile", 1) if x <= 2 else C("ink", 1))
        put(img, x, yb, C("ink", 0))          # bottom cover outline

    # Gold corner clasps & arcane trim on left purple cover
    put(img, 4, 6, C("yellow", 4))
    put(img, 3, 5, C("yellow", 3))
    put(img, 4, 12, C("yellow", 3))
    put(img, 3, 11, C("orange", 2))
    put(img, 2, 6, C("yellow", 3))
    put(img, 2, 7, C("orange", 2))

    # 3. Four Concertina Cream Page Panels (3 stiff interior zigzag folds at x=10, 15, 20)
    # Panel 1 (x = 6..10) & Panel 3 (x = 16..20): '/' orientation, facing front-right (shaded)
    for x_start in (6, 16):
        for i in range(5):
            x = x_start + i
            yt = 5 - i
            yb = 13 - i
            put(img, x, yt, C("cream", 0))      # top outline
            put(img, x, yt + 1, C("cream", 6))  # 3/4 top parchment thickness plane
            put(img, x, yt + 2, C("cream", 4))  # upper parchment bevel
            for y in range(yt + 3, yb):
                if i == 4:
                    # Recessed inner valley fold crease (x = 10, x = 20)
                    put(img, x, y, C("cream", 2))
                elif y == yb - 1:
                    put(img, x, y, C("cream", 2))
                else:
                    put(img, x, y, C("cream", 3))
            put(img, x, yb, C("cream", 0))      # bottom outline

    # Panel 2 (x = 11..15) & Panel 4 (x = 21..25): '\' orientation, facing front-left (lit)
    for x_start in (11, 21):
        for i in range(5):
            x = x_start + i
            yt = 1 + i
            yb = 9 + i
            put(img, x, yt, C("cream", 0))      # top outline
            put(img, x, yt + 1, C("white", 6))  # bright 3/4 top parchment plane
            put(img, x, yt + 2, C("cream", 6))  # upper lit parchment
            for y in range(yt + 3, yb):
                if i == 4 and x == 15:
                    # Protruding front mountain fold ridge (x = 15) catches crisp light
                    put(img, x, y, C("white", 6) if y <= yt + 5 else C("cream", 6))
                elif y <= yt + 4:
                    put(img, x, y, C("cream", 6))
                else:
                    put(img, x, y, C("cream", 5))
            put(img, x, yb, C("cream", 0))      # bottom outline

    # 4. Small Gold Lightning Bolts printed cleanly on each concertina fold
    # Lit panels (Panel 2 at x=11..15, Panel 4 at x=21..25)
    for bx in (11, 21):
        put(img, bx + 2, 5, C("yellow", 4))
        put(img, bx + 1, 6, C("yellow", 3))
        put(img, bx + 2, 6, C("orange", 3))
        put(img, bx + 1, 7, C("orange", 2))
        put(img, bx + 2, 7, C("yellow", 4))
        put(img, bx + 3, 7, C("orange", 3))
        put(img, bx + 2, 8, C("orange", 3))
        put(img, bx + 3, 8, C("orange", 2))
        put(img, bx + 2, 9, C("yellow", 1))

    # Shaded panels (Panel 1 at x=6..10, Panel 3 at x=16..20)
    for bx in (6, 16):
        put(img, bx + 2, 5, C("yellow", 3))
        put(img, bx + 2, 6, C("yellow", 2))
        put(img, bx + 3, 6, C("orange", 2))
        put(img, bx + 1, 7, C("yellow", 3))
        put(img, bx + 2, 7, C("orange", 3))
        put(img, bx + 3, 7, C("yellow", 1))
        put(img, bx + 1, 8, C("orange", 2))
        put(img, bx + 2, 8, C("yellow", 2))
        put(img, bx + 2, 9, C("yellow", 1))

    # 5. Right Deep-Violet Hardcover (x = 26..31, sloping / from front to back-right, shaded)
    vline(img, 31, 1, 10, C("ink", 0))
    for x in range(26, 31):
        dx = 30 - x  # 4..0
        yt = dx
        yb = 10 + dx
        put(img, x, yt, C("ink", 0))          # top board outline
        put(img, x, yt + 1, C("concrete", 1)) # shaded 3/4 top board plane
        put(img, x, yt + 2, C("ink", 2))      # top board bevel
        for y in range(yt + 3, yb):
            if x == 26:
                put(img, x, y, C("ink", 0))   # front inner cover spine edge
            elif y <= yt + 5:
                put(img, x, y, C("ink", 2))
            else:
                put(img, x, y, C("ink", 1))
        put(img, x, yb, C("ink", 0))          # bottom cover outline

    # Shaded gold corner clasps & arcane trim on right purple cover
    put(img, 27, 6, C("yellow", 3))
    put(img, 28, 5, C("yellow", 2))
    put(img, 27, 12, C("orange", 2))
    put(img, 28, 11, C("yellow", 1))
    put(img, 29, 6, C("yellow", 2))
    put(img, 29, 7, C("yellow", 1))

    return img


def draw_candlewick_cello():
    """32x48 cream candle-wax cello in a 3/4 charcoal floor cradle with 2 f-holes, 4 strings, wax drips & scroll flame."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)
    cx = 15

    # 1. Soft opaque contact shadow under charcoal floor cradle (y = 43..47)
    for y in range(43, 48):
        for x in range(3, 29):
            nx = (x - 15.5) / 12.8
            ny = (y - 45.2) / 2.3
            d = nx * nx + ny * ny
            if d <= 0.55:
                put(img, x, y, C("kuro", 0))
            elif d <= 1.0:
                put(img, x, y, C("pavement", 0))

    # 2. Charcoal Floor Cradle - Back Ring & Inner Recessed Well (y = 35..43)
    for y in range(36, 44):
        for x in range(4, 28):
            nx = (x - 15.5) / 12.0
            ny = (y - 40.5) / 4.5
            d = nx * nx + ny * ny
            if d <= 1.0:
                if d >= 0.80:
                    put(img, x, y, C("kuro", 0))
                elif y <= 38:
                    put(img, x, y, C("kuro", 4) if x < 15 else C("kuro", 3))
                else:
                    put(img, x, y, C("kuro", 1))

    # 3. Cello Body Profile: unmistakable hourglass cello (narrower upper bout, sharp C-bout corners, wide lower bout)
    dx_belly = {
        20: 8,
        21: 8,
        22: 8,
        23: 7,
        24: 8,  # upper C-bout corners
        25: 6,  # pinched C-bout waist
        26: 6,
        27: 6,
        28: 6,
        29: 8,  # lower C-bout corners & 3/4 flare shelf
        30: 9,
        31: 10, # wide pear-shaped lower bout (21px wide)
        32: 10,
        33: 10,
        34: 10,
        35: 10,
        36: 10,
        37: 9,
        38: 9,
        39: 8,
        40: 6,
        41: 4,
    }

    # 3a. Shaded 3D right side-rib thickness (x_right + 1..2) for 3/4 depth
    rib_dx = {18: 7, 19: 8}
    rib_dx.update(dx_belly)
    for y, hw in rib_dx.items():
        if 18 <= y <= 40:
            xr = cx + hw
            put(img, xr + 1, y, C("cream", 2) if y < 30 else C("cream", 1))
            put(img, xr + 2, y, C("cream", 0))
    put(img, cx + 6 + 1, 41, C("cream", 0))

    # 3b. 3/4 Top-Down Upper Shoulder Top Plane (y = 16..19, 4px deep horizontal shoulder curve)
    hline(img, cx - 4, cx + 4, 16, C("cream", 0))
    top_shoulders = [
        (17, 6),
        (18, 7),
        (19, 8),
    ]
    for y, hw in top_shoulders:
        xl, xr = cx - hw, cx + hw
        put(img, xl, y, C("cream", 0))
        put(img, xr, y, C("cream", 0))
        if y == 17:
            put(img, xl + 1, y, C("cream", 0))
            put(img, xr - 1, y, C("cream", 0))
            for x in range(xl + 2, xr - 1):
                put(img, x, y, C("white", 6) if x <= cx else C("cream", 6))
        else:
            for x in range(xl + 1, xr):
                if x <= cx + 1:
                    put(img, x, y, C("white", 6))
                elif x <= xr - 2:
                    put(img, x, y, C("cream", 6))
                else:
                    put(img, x, y, C("cream", 5))

    # 3c. Front Arched Cream-Wax Belly (y = 20..42)
    for y in range(20, 42):
        hw = dx_belly[y]
        xl, xr = cx - hw, cx + hw
        put(img, xl, y, C("cream", 0))
        put(img, xr, y, C("cream", 0))

        for x in range(xl + 1, xr):
            u = (x - cx) / float(max(hw, 1))
            v = (y - 20) / 21.0
            # Top-facing 3/4 lower-bout flare shelves at y = 29..30
            if y in (29, 30) and (x <= xl + 3 or x >= xr - 3):
                col = C("white", 6) if x < cx else C("cream", 5)
            elif x == xr - 1 or y == 41:
                col = C("cream", 2)
            elif x == xr - 2 or y >= 39:
                col = C("cream", 3)
            else:
                light = -0.52 * u - 0.34 * v + 0.24 * (1.0 - u * u)
                if light > 0.34:
                    col = C("white", 6) if (y in (31, 32) and x <= xl + 3) else C("cream", 6)
                elif light > 0.05:
                    col = C("cream", 5)
                elif light > -0.22:
                    col = C("cream", 4)
                else:
                    col = C("cream", 3)
            put(img, x, y, col)

    # Close horizontal outline transitions cleanly at sharp C-bout corners & bottom curve
    hline(img, cx - 8, cx - 6, 24, C("cream", 0))
    hline(img, cx + 6, cx + 8, 24, C("cream", 0))
    hline(img, cx - 8, cx - 6, 29, C("cream", 0))
    hline(img, cx + 6, cx + 8, 29, C("cream", 0))
    hline(img, cx - 6, cx - 4, 41, C("cream", 0))
    hline(img, cx + 4, cx + 6, 41, C("cream", 0))
    hline(img, cx - 3, cx + 3, 42, C("cream", 0))

    # 4. Charcoal Floor Cradle - Side Cradle Arms & Front 3/4 Base Rim (y = 32..46)
    # Left cradle arm (x = 3..6, y = 32..41) with visible 3/4 horizontal top cap
    hline(img, 4, 5, 32, C("kuro", 0))
    put(img, 3, 33, C("kuro", 0))
    put(img, 4, 33, C("kuro", 6))
    put(img, 5, 33, C("kuro", 5))
    put(img, 6, 33, C("kuro", 0))
    for y in range(34, 42):
        put(img, 3, y, C("kuro", 0))
        put(img, 4, y, C("kuro", 5) if y == 34 else C("kuro", 4))
        put(img, 5, y, C("kuro", 4) if y == 34 else C("kuro", 2))
        if y <= 39:
            put(img, 6, y, C("kuro", 0))

    # Right cradle arm (x = 25..28, y = 32..41) with visible 3/4 horizontal top cap
    hline(img, 26, 27, 32, C("kuro", 0))
    put(img, 25, 33, C("kuro", 0))
    put(img, 26, 33, C("kuro", 5))
    put(img, 27, 33, C("kuro", 4))
    put(img, 28, 33, C("kuro", 0))
    for y in range(34, 42):
        if y <= 39:
            put(img, 25, y, C("kuro", 0))
        put(img, 26, y, C("kuro", 4) if y == 34 else C("kuro", 3))
        put(img, 27, y, C("kuro", 3) if y == 34 else C("kuro", 1))
        put(img, 28, y, C("kuro", 0))

    # Front U-shaped cradle base arc wrapping under the cello's bottom (y = 40..46)
    for x in range(3, 29):
        dist = abs(x - 15.5)
        if dist <= 12.5:
            y_rim = 43 - int(round((dist / 12.5) ** 2 * 2.2))
            # Inner dark rim edge separating cello bottom from front cradle bar
            if 6 <= x <= 25:
                put(img, x, y_rim - 1, C("kuro", 0))
            # Lit 3/4 horizontal top plane of front cradle bar
            top_col = C("kuro", 5) if x < 13 else (C("kuro", 4) if x < 20 else C("kuro", 3))
            put(img, x, y_rim, top_col)
            # Front vertical depth wall of cradle base
            front_col1 = C("kuro", 3) if x < 12 else (C("kuro", 2) if x < 20 else C("kuro", 1))
            put(img, x, y_rim + 1, front_col1)
            put(img, x, y_rim + 2, C("kuro", 1))
            put(img, x, y_rim + 3, C("kuro", 0))
    vline(img, 3, 40, 44, C("kuro", 0))
    vline(img, 28, 40, 44, C("kuro", 0))

    # 5. Thick Melted Candle-Wax Drips on Shoulders & Outer Pinched Waist
    # Left shoulder wax pool & stalactite droplets (x = 8..12, y = 17..24)
    hline(img, 8, 12, 18, C("white", 6))
    hline(img, 8, 11, 19, C("white", 6))
    # Droplet L1 (x = 8, y = 20..22)
    vline(img, 8, 20, 22, C("white", 6))
    put(img, 8, 23, C("cream", 2))
    # Droplet L2 (thicker drip x = 10, y = 20..24)
    put(img, 9, 20, C("white", 6))
    put(img, 9, 21, C("cream", 3))
    vline(img, 10, 20, 23, C("white", 6))
    put(img, 10, 24, C("cream", 6))
    put(img, 10, 25, C("cream", 2))
    # Droplet L3 (x = 11, y = 20..21)
    put(img, 11, 20, C("white", 6))
    put(img, 11, 21, C("cream", 3))

    # Right shoulder wax pool & droplets (x = 18..22, y = 18..23)
    hline(img, 18, 21, 18, C("white", 6))
    hline(img, 19, 22, 19, C("cream", 6))
    # Droplet R1 (x = 20, y = 20..23)
    put(img, 20, 20, C("white", 6))
    vline(img, 20, 21, 22, C("cream", 6))
    put(img, 20, 23, C("cream", 2))
    # Droplet R2 (x = 22, y = 20..21)
    put(img, 22, 20, C("cream", 6))
    put(img, 22, 21, C("cream", 5))
    put(img, 22, 22, C("cream", 2))

    # Thick wax beads draping at the pinched C-bout waist (kept clear of f-holes & strings)
    put(img, 10, 26, C("white", 6))
    put(img, 11, 26, C("white", 6))
    put(img, 10, 27, C("white", 6))
    put(img, 11, 27, C("cream", 6))
    put(img, 10, 28, C("cream", 2))

    put(img, 19, 26, C("cream", 6))
    put(img, 20, 26, C("cream", 6))
    put(img, 20, 27, C("cream", 5))
    put(img, 20, 28, C("cream", 2))

    # 6. Two Slender S-Curved F-Holes flanking the bridge in the lower waist/bout (y = 29..35)
    # Left f-hole (x = 8..10)
    put(img, 10, 29, C("cream", 0))
    put(img, 9, 30, C("wood", 1))
    put(img, 9, 31, C("wood", 1))
    put(img, 9, 32, C("wood", 0))
    put(img, 10, 32, C("cream", 1))  # inner f-hole crossbar nick
    put(img, 9, 33, C("wood", 1))
    put(img, 9, 34, C("wood", 1))
    put(img, 8, 35, C("cream", 0))

    # Right f-hole (mirrored at x = 20..22)
    put(img, 20, 29, C("cream", 0))
    put(img, 21, 30, C("wood", 1))
    put(img, 21, 31, C("wood", 1))
    put(img, 21, 32, C("wood", 0))
    put(img, 20, 32, C("cream", 1))  # inner f-hole crossbar nick
    put(img, 21, 33, C("wood", 1))
    put(img, 21, 34, C("wood", 1))
    put(img, 22, 35, C("cream", 0))

    # 7. Wax Scroll, 4 Tuning Pegs, Neck, Fingerboard, Bridge, Tailpiece & Endpin
    # 4 Tuning Pegs sticking out from pegbox (y = 9 and y = 11)
    for py in (9, 11):
        put(img, 11, py, C("kuro", 4))
        put(img, 12, py, C("kuro", 1))
        put(img, 18, py, C("kuro", 1))
        put(img, 19, py, C("kuro", 3))

    # Cream-wax Scroll Head with 3/4 top melted wax crater (x = 13..17, y = 7..10)
    hline(img, 13, 17, 7, C("cream", 0))
    put(img, 13, 8, C("cream", 0))
    put(img, 14, 8, C("white", 6))
    put(img, 15, 8, C("yellow", 5))  # warm melted wax pool around wick base
    put(img, 16, 8, C("cream", 6))
    put(img, 17, 8, C("cream", 0))
    for y in (9, 10):
        put(img, 13, y, C("cream", 0))
        put(img, 14, y, C("cream", 6) if y == 9 else C("cream", 5))
        put(img, 15, y, C("cream", 5) if y == 9 else C("kuro", 1))
        put(img, 16, y, C("cream", 4))
        put(img, 17, y, C("cream", 0))

    # Upper Neck & Dark Fingerboard (y = 11..26)
    for y in range(11, 16):
        put(img, 12, y, C("cream", 0))
        for x in range(13, 18):
            put(img, x, y, C("kuro", 1))
        put(img, 18, y, C("cream", 0))

    for y in range(16, 27):
        for x in range(12, 19):
            put(img, x, y, C("kuro", 1))
        put(img, 19, y, C("kuro", 0))  # 3D right shadow edge of raised fingerboard
    hline(img, 12, 18, 26, C("kuro", 0))

    # Carved Bridge between f-holes (y = 32, x = 12..18)
    hline(img, 12, 18, 32, C("cedar", 5))
    put(img, 12, 33, C("cedar", 2))
    put(img, 18, 33, C("cedar", 2))
    hline(img, 13, 17, 33, C("cream", 3))  # subtle bridge shadow on belly

    # Tapered Dark Tailpiece (y = 36..41) & Endpin resting in cradle (y = 42)
    for y in (36, 37):
        for x in range(12, 19):
            put(img, x, y, C("kuro", 2) if x <= 14 else C("kuro", 1))
    for y in (38, 39):
        for x in range(13, 18):
            put(img, x, y, C("kuro", 2) if x == 13 else C("kuro", 1))
    for y in (40, 41):
        for x in range(14, 17):
            put(img, x, y, C("kuro", 1))
    put(img, 15, 42, C("steel", 5))  # steel endpin collar entering charcoal cradle

    # 8. Four Distinct Continuous Strings (x = 12, 14, 16, 18 from y = 16..36; converging at y = 11..15)
    upper_string_xs = [13, 14, 16, 17]
    upper_string_cols = [C("straw", 4), C("straw", 5), C("steel", 5), C("coolwhite", 4)]
    for idx, sx in enumerate(upper_string_xs):
        for y in range(11, 16):
            put(img, sx, y, upper_string_cols[idx])

    lower_string_xs = [12, 14, 16, 18]
    fb_string_cols = [C("straw", 4), C("straw", 5), C("steel", 5), C("coolwhite", 4)]
    belly_string_cols = [C("straw", 1), C("straw", 2), C("steel", 3), C("steel", 2)]
    bridge_glint_cols = [C("yellow", 4), C("yellow", 5), C("coolwhite", 5), C("white", 6)]

    for idx, sx in enumerate(lower_string_xs):
        for y in range(16, 27):
            put(img, sx, y, fb_string_cols[idx])
        for y in range(27, 36):
            if y == 32:
                put(img, sx, y, bridge_glint_cols[idx])
            else:
                put(img, sx, y, belly_string_cols[idx])
        # Fine-tuner gold pips at top of tailpiece
        put(img, sx, 36, C("yellow", 4))

    # 9. Charred Wick & Single Golden Teardrop Flame at Scroll Top (y = 1..7)
    put(img, 15, 7, C("darkwood", 1))  # charred candlewick rising from scroll wax pool
    flame_pixels = [
        (15, 1, C("orange", 2)),
        (14, 2, C("orange", 2)),
        (15, 2, C("yellow", 4)),
        (16, 2, C("orange", 2)),
        (13, 3, C("orange", 1)),
        (14, 3, C("orange", 4)),
        (15, 3, C("yellow", 5)),
        (16, 3, C("orange", 3)),
        (17, 3, C("orange", 1)),
        (13, 4, C("orange", 1)),
        (14, 4, C("yellow", 4)),
        (15, 4, C("white", 6)),
        (16, 4, C("yellow", 4)),
        (17, 4, C("orange", 1)),
        (13, 5, C("orange", 2)),
        (14, 5, C("yellow", 4)),
        (15, 5, C("yellow", 5)),
        (16, 5, C("orange", 4)),
        (17, 5, C("orange", 2)),
        (14, 6, C("orange", 3)),
        (15, 6, C("orange", 2)),  # flame touching top of wick
        (16, 6, C("orange", 3)),
    ]
    for fx, fy, fcol in flame_pixels:
        put(img, fx, fy, fcol)

    return img


def verify_sprite(img, sprite_id, expected_size):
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
                    f"{sprite_id}: pixel ({x}, {y}) RGB #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wizards-accordion-book", (32, 16), draw_wizards_accordion_book()),
        ("fa-candlewick-cello", (32, 48), draw_candlewick_cello()),
    ]

    for sprite_id, expected_size, img in sprites:
        verify_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()