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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def frect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, color)


def bline(img, x0, y0, x1, y1, color):
    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(img, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def validate_sprite(img, expected_size, sprite_id):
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
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_boot_bath_stool():
    """32x32: Square granite stool, thick leather seat, copper washbowl pulled halfway out of front horseshoe recess."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rng = random.Random(101)

    P = PAL["pavement"]   # granite: [0] outline, [1] shadow, [2] mid-dark, [4] lit, [5] highlight
    W = PAL["wood"]       # leather: [0] outline, [1] shadow, [3] mid-dark, [4] mid, [6] highlight
    C = PAL["orange"]     # copper:  [0] outline, [1] shadow, [3] mid, [4] bright, [5] specular
    G = PAL["glass"]      # water:   [1] deep, [3] mid, [4] sunlit, [6] glint
    Y = PAL["yellow"]     # brass studs
    INK = PAL["ink"]
    ASP = PAL["asphalt"]

    # 1. Ground contact shadows under granite plinths and protruding copper bowl
    hline(img, 5, 11, 26, INK[0])
    hline(img, 20, 26, 26, INK[0])
    px(img, 4, 25, ASP[0])
    px(img, 27, 25, ASP[0])
    hline(img, 12, 19, 30, INK[0])
    px(img, 11, 30, ASP[0])
    px(img, 20, 30, ASP[0])
    px(img, 10, 29, ASP[1])
    px(img, 21, 29, ASP[1])

    # 2. Granite stool body (x=6..25, y=13..25, with sturdy flared plinth feet x=5..11 and x=20..26 at y=23..25)
    frect(img, 6, 13, 25, 24, P[2])
    # Left lit granite side vs right shaded side
    frect(img, 7, 14, 15, 23, P[4])
    frect(img, 16, 14, 24, 23, P[2])
    # Granite outlines
    vline(img, 6, 13, 22, P[0])
    vline(img, 25, 13, 22, P[0])
    # Flared stone corner plinths at bottom (y=23..25)
    frect(img, 5, 23, 11, 25, P[0])
    hline(img, 6, 10, 23, P[5])
    hline(img, 6, 9, 24, P[4])
    px(img, 10, 24, P[2])

    frect(img, 20, 23, 26, 25, P[0])
    hline(img, 21, 25, 23, P[4])
    hline(img, 21, 24, 24, P[2])
    px(img, 25, 24, P[1])

    # Overhang shadow directly under thick leather seat (y=13)
    hline(img, 7, 24, 13, P[1])
    # Top-left vertical granite corner highlight & right vertical shadow
    vline(img, 7, 14, 22, P[5])
    vline(img, 24, 14, 22, P[1])
    # Carved stone block seam across pillars (y=18..19)
    hline(img, 7, 10, 18, P[2])
    hline(img, 7, 9, 19, P[5])
    hline(img, 21, 24, 18, P[1])
    hline(img, 22, 23, 19, P[4])
    # Deterministic granite speckles on pillars
    for _ in range(8):
        sx = rng.choice([8, 9, 22, 23])
        sy = rng.randint(14, 22)
        if sy not in (18, 19):
            px(img, sx, sy, P[2] if sx < 15 else P[1])

    # 3. Horseshoe-shaped recess carved into front of granite (y=15..24, widest at y=17..19, pinching inward at y=20..24)
    horseshoe_rows = {
        15: (13, 18),
        16: (11, 20),
        17: (10, 21),
        18: (10, 21),
        19: (10, 21),
        20: (11, 20),
        21: (11, 20),
        22: (12, 19),
        23: (12, 19),
        24: (12, 19),
    }
    # Outer arch bevel stones around horseshoe
    hline(img, 13, 18, 14, P[5])
    for ry, (lx, rx) in horseshoe_rows.items():
        # Arch border outline
        px(img, lx - 1, ry, P[0])
        px(img, rx + 1, ry, P[0])
        # Stone horseshoe inward-pinching horns catch light on inner right/top-left bevels
        if ry >= 20:
            px(img, lx - 2, ry, P[5])
            px(img, rx + 2, ry, P[4])
        # Deep recessed dark cavity inside horseshoe
        for cx in range(lx, rx + 1):
            if ry <= 17:
                px(img, cx, ry, INK[0])
            else:
                px(img, cx, ry, P[0] if cx in (lx, rx) else P[1])

    # 4. Thick leather seat on top (x=5..26, y=2..12; top plane y=2..9, front padded bolster y=10..12)
    # Outline with rounded 1px corners
    hline(img, 6, 25, 2, W[0])
    hline(img, 6, 25, 12, W[0])
    vline(img, 5, 3, 11, W[0])
    vline(img, 26, 3, 11, W[0])

    # Top padded leather surface (y=3..8, x=6..25)
    frect(img, 6, 3, 25, 8, W[4])
    # Top-left oiled leather crown highlight
    hline(img, 6, 22, 3, W[6])
    vline(img, 6, 3, 7, W[6])
    frect(img, 7, 4, 15, 6, W[6])
    px(img, 15, 6, W[4])
    px(img, 7, 7, W[6])
    # Right/back leather shading
    frect(img, 19, 6, 25, 8, W[3])
    vline(img, 25, 4, 8, W[3])
    # Central tufted leather dimples
    px(img, 12, 5, W[3])
    px(img, 13, 6, W[6])
    px(img, 19, 5, W[1])
    px(img, 20, 6, W[4])

    # Stitched leather welt seam (y=9) separating top plane from front thickness
    hline(img, 6, 25, 9, W[1])
    for sx in (8, 11, 14, 17, 20, 23):
        px(img, sx, 9, W[6])

    # Front stuffed leather bolster (y=10..11) with brass upholstery studs
    hline(img, 6, 16, 10, W[4])
    hline(img, 17, 25, 10, W[3])
    hline(img, 6, 15, 11, W[3])
    hline(img, 16, 25, 11, W[1])
    for tx in (7, 12, 19, 24):
        px(img, tx, 11, Y[4] if tx < 16 else Y[3])

    # 5. Copper washbowl pulled halfway out of the horseshoe recess (y=19..29, x=8..23)
    # Back rim tucked inside recess (y=19..20)
    hline(img, 12, 19, 19, C[0])
    px(img, 11, 20, C[0])
    px(img, 20, 20, C[0])
    hline(img, 12, 15, 20, C[3])
    hline(img, 16, 19, 20, C[1])

    # Mid basin opening & water emerging from recess (y=21..23)
    px(img, 10, 21, C[0])
    px(img, 21, 21, C[0])
    px(img, 11, 21, C[4])
    px(img, 20, 21, C[3])
    hline(img, 12, 19, 21, G[1])  # arch shadow across back of bath water

    px(img, 9, 22, C[0])
    px(img, 22, 22, C[0])
    px(img, 10, 22, C[5])
    px(img, 21, 22, C[3])
    hline(img, 11, 20, 22, G[3])
    hline(img, 12, 15, 22, G[4])
    px(img, 13, 22, G[6])  # crisp water glint

    # Row 23: includes tiny copper side lug handles at x=8 and x=23
    px(img, 8, 23, C[0])
    px(img, 9, 23, C[4])
    px(img, 10, 23, C[5])
    hline(img, 11, 17, 23, G[4])
    hline(img, 18, 20, 23, G[3])
    px(img, 16, 23, G[6])
    px(img, 21, 23, C[3])
    px(img, 22, 23, C[1])
    px(img, 23, 23, C[0])

    # Row 24: lower part of side handles + gleaming rolled front copper rim
    px(img, 8, 24, C[0])
    px(img, 9, 24, C[0])
    px(img, 10, 24, C[4])
    hline(img, 11, 15, 24, C[5])
    hline(img, 16, 19, 24, C[4])
    hline(img, 20, 21, 24, C[3])
    px(img, 22, 24, C[0])
    px(img, 23, 24, C[0])

    # Curved hammered copper bowl front belly protruding out in front of stool (y=25..29)
    bowl_belly = [
        (25, 9, 22, [C[3], C[4], C[5], C[4], C[4], C[3], C[3], C[3], C[1], C[1], C[1], C[1]]),
        (26, 9, 22, [C[3], C[4], C[5], C[4], C[3], C[3], C[3], C[1], C[1], C[1], C[1], C[1]]),
        (27, 10, 21, [C[3], C[4], C[4], C[3], C[3], C[1], C[1], C[1], C[1], C[1]]),
        (28, 11, 20, [C[1], C[3], C[3], C[1], C[1], C[1], C[1], C[1]]),
    ]
    for ry, lx, rx, fills in bowl_belly:
        px(img, lx, ry, C[0])
        px(img, rx, ry, C[0])
        for idx, col in enumerate(fills):
            px(img, lx + 1 + idx, ry, col)
    hline(img, 12, 19, 29, C[0])

    return img


def draw_ration_pie_safe():
    """32x32: Wedge-shaped iron lunch chest on three brass feet, triangular lid tilted back, matching pie, thick latch on blunt end."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    S = PAL["steel"]      # forged iron: [0] outline, [1] shadow, [2] mid-dark, [4] lit, [6] highlight
    Y = PAL["yellow"]     # brass feet & latch: [0] outline, [1] shadow, [3] mid, [4] bright, [5] glint
    K = PAL["cedar"]      # baked pie crust: [1] shadow, [3] golden-dark, [4] golden, [5] bright, [6] flaky glint
    M = PAL["maple"]      # savoury/berry filling peek: [2], [4]
    INK = PAL["ink"]
    ASP = PAL["asphalt"]

    # 1. Ground contact shadows under the three brass feet and elevated chest center
    hline(img, 3, 6, 23, INK[0])
    px(img, 2, 23, ASP[0])
    hline(img, 26, 29, 24, INK[0])
    px(img, 30, 24, ASP[0])
    hline(img, 14, 18, 30, INK[0])
    px(img, 13, 30, ASP[0])
    px(img, 19, 30, ASP[0])
    hline(img, 11, 21, 28, ASP[0])

    # 2. Brass Foot #1 (under left wedge tip x=3..6, y=19..22) & Brass Foot #3 (under right blunt corner x=26..29, y=20..23)
    # Foot #1 (left apex)
    frect(img, 3, 19, 6, 22, Y[0])
    px(img, 4, 20, Y[5])
    px(img, 5, 20, Y[3])
    px(img, 4, 21, Y[4])
    px(img, 5, 21, Y[1])

    # Foot #3 (right corner)
    frect(img, 26, 20, 29, 23, Y[0])
    px(img, 27, 21, Y[4])
    px(img, 28, 21, Y[3])
    px(img, 27, 22, Y[3])
    px(img, 28, 22, Y[1])

    # 3. Triangular iron lid tilted back from back hinge edge (5,12)-(27,13) up to apex (17,1)
    draw.polygon([(5, 12), (17, 1), (27, 13)], fill=S[2])
    draw.polygon([(13, 12), (17, 3), (26, 13)], fill=S[1])
    # Underside lid stiffening rib
    bline(img, 17, 3, 16, 11, S[4])
    bline(img, 18, 4, 17, 11, S[0])
    # Bright top-left bevel & right blunt-edge bevel on tilted lid
    bline(img, 6, 12, 17, 2, S[6])
    bline(img, 7, 12, 17, 3, S[4])
    bline(img, 17, 2, 26, 13, S[4])
    # Material-matched iron outline of triangular lid
    bline(img, 5, 12, 17, 1, S[0])
    bline(img, 17, 1, 27, 13, S[0])
    # Upper brass latch strike on the lid's blunt right edge
    px(img, 23, 6, Y[0])
    px(img, 24, 7, Y[0])
    px(img, 24, 8, Y[0])
    px(img, 22, 7, Y[5])
    px(img, 23, 7, Y[4])
    px(img, 23, 8, Y[3])

    # 4. Open wedge chest top plane & matching wedge pie inside: A=(4,12), B=(16,20), C=(27,13)
    draw.polygon([(4, 12), (16, 20), (27, 13)], fill=S[4])
    bline(img, 4, 12, 27, 13, S[0])  # hinge seam
    # Two brass hinge knuckles along back hinge
    for hx, hy in ((9, 12), (21, 13)):
        px(img, hx - 1, hy, Y[0])
        px(img, hx, hy, Y[4])
        px(img, hx + 1, hy, Y[3])
        px(img, hx + 2, hy, Y[0])

    # Dark recessed iron tray interior
    draw.polygon([(6, 13), (16, 19), (25, 13)], fill=S[0])
    draw.polygon([(7, 13), (16, 19), (24, 14)], fill=S[1])

    # Matching wedge pie nestled inside the iron chest
    draw.polygon([(8, 13), (16, 18), (23, 14)], fill=K[4])
    draw.polygon([(8, 13), (15, 14), (13, 16)], fill=K[5])
    px(img, 10, 14, K[6])
    px(img, 12, 14, K[6])
    # Scalloped/crimped golden pie crust along the pie's blunt right-front edge (16,18)->(23,14)
    crimp_pts = [(16, 18), (17, 18), (18, 17), (19, 17), (20, 16), (21, 16), (22, 15), (23, 14)]
    for idx, (cx, cy) in enumerate(crimp_pts):
        px(img, cx, cy, K[6] if idx % 2 == 0 else K[3])
        if cy + 1 <= 18:
            px(img, cx, cy + 1, K[1])
    # Baked vent slits showing savoury/berry filling
    px(img, 13, 15, M[2])
    px(img, 14, 15, K[1])
    px(img, 14, 16, K[6])
    px(img, 17, 15, M[4])
    px(img, 18, 15, K[1])
    px(img, 17, 16, K[5])

    # 5. Front-left long iron chest wall (x=4..15, lit from top-left)
    for x in range(4, 16):
        y_top = 12 + ((x - 4) * 8 + 6) // 12
        y_bot = y_top + 6
        if x == 4:
            vline(img, 4, y_top, y_bot, S[0])
        else:
            px(img, x, y_top, S[6] if x < 12 else S[4])
            body_col = S[4] if x <= 10 else S[2]
            vline(img, x, y_top + 1, y_bot - 1, body_col)
            if 7 <= x <= 13:
                px(img, x, y_top + 2, S[2] if x <= 10 else S[1])
                px(img, x, y_bot - 1, S[1])
            px(img, x, y_bot, S[0])
    # Corner rivets on front-left wall
    px(img, 6, 15, S[6])
    px(img, 14, 21, S[6])

    # 6. Front-right BLUNT END iron wall (x=16..27, shaded darker to show 3D wedge turn)
    for x in range(16, 28):
        y_top = 20 - ((x - 16) * 7 + 5) // 11
        y_bot = y_top + 6
        if x == 16:
            px(img, 16, y_top, S[6])
            vline(img, 16, y_top + 1, y_bot - 1, S[4])
            px(img, 16, y_bot, S[0])
        elif x == 27:
            vline(img, 27, y_top, y_bot, S[0])
        else:
            px(img, x, y_top, S[4])
            vline(img, x, y_top + 1, y_bot - 2, S[2])
            px(img, x, y_bot - 1, S[1])
            px(img, x, y_bot, S[0])
    # Blunt-end corner rivets
    px(img, 18, 21, S[4])
    px(img, 25, 16, S[4])

    # 7. Brass Foot #2 (under front blunt corner x=14..18, y=26..29)
    frect(img, 14, 26, 18, 29, Y[0])
    px(img, 15, 26, Y[4])
    px(img, 16, 26, Y[3])
    px(img, 17, 26, Y[1])
    px(img, 15, 27, Y[5])
    px(img, 16, 27, Y[4])
    px(img, 17, 27, Y[3])
    px(img, 15, 28, Y[4])
    px(img, 16, 28, Y[3])
    px(img, 17, 28, Y[1])

    # 8. Thick latch centered on the blunt end (x=20..24, y=17..23)
    vline(img, 20, 18, 22, Y[0])
    vline(img, 23, 17, 22, Y[0])
    hline(img, 20, 23, 23, Y[0])
    # Cast shadow of thick latch onto shaded iron wall
    vline(img, 24, 19, 22, S[0])
    # Thick brass clasp & horizontal lock bar
    px(img, 21, 17, Y[5])
    px(img, 22, 17, Y[4])
    px(img, 21, 18, Y[5])
    px(img, 22, 18, Y[3])
    # Horizontal locking bar across x=20..24 at y=19
    px(img, 20, 19, Y[0])
    px(img, 21, 19, Y[5])
    px(img, 22, 19, Y[4])
    px(img, 23, 19, Y[3])
    px(img, 24, 19, Y[0])
    # Lower staple plate & keyhole slot
    px(img, 21, 20, Y[4])
    px(img, 22, 20, Y[3])
    px(img, 21, 21, Y[1])
    px(img, 22, 21, Y[3])
    px(img, 21, 22, Y[3])
    px(img, 22, 22, Y[1])

    return img


def draw_granite_washboard_bench():
    """48x32: Thick granite bench, ribbed washboard tilted up at one end, rust-red towel folded over seat, two squat block feet."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    rng = random.Random(303)

    P = PAL["pavement"]   # granite: [0] outline, [1] shadow, [2] mid-dark, [4] lit, [5] highlight
    W = PAL["wood"]       # washboard wood frame: [0] outline, [1] shadow, [3] mid-dark, [4] mid, [6] highlight
    S = PAL["steel"]      # ribbed washboard metal: [0] trough dark, [1] trough, [2] turn, [4] rib, [6] rib glint
    R = PAL["brick"]      # rust-red towel: [0] outline, [1] deep fold, [3] shaded rust, [4] rust-red, [6] highlight
    INK = PAL["ink"]
    ASP = PAL["asphalt"]

    # 1. Ground contact shadows under the two squat block feet
    hline(img, 6, 15, 30, INK[0])
    px(img, 5, 30, ASP[0])
    px(img, 16, 30, ASP[0])

    hline(img, 32, 41, 30, INK[0])
    px(img, 31, 30, ASP[0])
    px(img, 42, 30, ASP[0])

    # 2. Two squat granite block feet below (left x=6..15, right x=32..41, y=24..29)
    for fx0, fx1 in ((6, 15), (32, 41)):
        frect(img, fx0, 24, fx1, 29, P[0])
        # Cast shadow under overhanging bench slab at y=24
        hline(img, fx0 + 1, fx1 - 1, 24, P[1])
        # Squat block front face with top-left bevel & darker right side return
        frect(img, fx0 + 1, 25, fx1 - 3, 28, P[4] if fx0 < 20 else P[2])
        if fx0 < 20:
            frect(img, fx0 + 5, 25, fx1 - 3, 28, P[2])
        vline(img, fx0 + 1, 25, 28, P[5] if fx0 < 20 else P[4])
        frect(img, fx1 - 2, 25, fx1 - 1, 28, P[1])
        hline(img, fx0 + 2, fx1 - 3, 25, P[5] if fx0 < 20 else P[4])

    # 3. Thick granite bench slab (x=2..45, y=11..23; top plane y=11..17, thick front face y=18..23)
    # Chamfered top outline
    hline(img, 4, 43, 11, P[0])
    px(img, 3, 12, P[0])
    px(img, 44, 12, P[0])
    vline(img, 2, 13, 22, P[0])
    vline(img, 45, 13, 22, P[0])
    hline(img, 3, 44, 23, P[0])

    # Top granite plane (y=12..17)
    frect(img, 4, 12, 43, 12, P[5])
    frect(img, 3, 13, 24, 16, P[5])
    frect(img, 25, 13, 44, 16, P[4])
    vline(img, 44, 13, 17, P[2])
    # Front top chamfer highlight separating top plane from front slab face (y=17)
    hline(img, 3, 30, 17, P[5])
    hline(img, 31, 43, 17, P[4])

    # Thick front face of granite slab (y=18..22)
    frect(img, 3, 18, 23, 22, P[4])
    frect(img, 24, 18, 44, 22, P[2])
    vline(img, 3, 18, 21, P[5])
    vline(img, 44, 18, 22, P[1])
    hline(img, 4, 44, 22, P[1])
    # Carved dwarven horizontal chisel groove & block joints along front face
    hline(img, 4, 43, 20, P[1])
    hline(img, 4, 22, 21, P[5])
    vline(img, 14, 18, 20, P[2])
    vline(img, 39, 18, 20, P[1])

    # Deterministic granite texture speckles across exposed top & front face
    for _ in range(22):
        gx = rng.randint(5, 42)
        gy = rng.randint(13, 21)
        if gy not in (17, 20, 21):
            px(img, gx, gy, P[4] if gy >= 18 and gx > 25 else P[2])
    # Carved drainage groove near base of washboard on bench top
    vline(img, 20, 13, 15, P[2])
    vline(img, 21, 13, 15, P[5])

    # 4. Cast shadow & wooden prop under the tilted washboard at the left end (x=4..19)
    frect(img, 6, 13, 17, 16, P[2])
    frect(img, 7, 14, 15, 15, P[1])

    # Squat wooden prop strut supporting raised left end of washboard (x=5..8, y=10..15)
    vline(img, 5, 10, 15, W[0])
    vline(img, 6, 10, 14, W[4])
    vline(img, 7, 10, 14, W[1])
    vline(img, 8, 11, 15, W[0])
    hline(img, 5, 8, 15, W[0])

    # 5. Ribbed washboard tilted up at the left end (x=4..19, sloping from y=2..11 on left down to y=9..17 on bench)
    for x in range(4, 20):
        dx = max(0, x - 5)
        y_back = 2 + dx // 2
        y_front = 9 + dx // 2
        if x == 4:
            vline(img, 4, 3, 10, W[0])
        elif x in (5, 6):
            # Raised left wooden head-rail
            px(img, x, y_back, W[0])
            vline(img, x, y_back + 1, y_front, W[6] if x == 5 else W[4])
            px(img, x, y_front + 1, W[3])
            px(img, x, y_front + 2, W[0])
        elif 7 <= x <= 17:
            # Wooden top/bottom rails framing 6 corrugated metal scrubbing ribs
            px(img, x, y_back, W[0])
            px(img, x, y_back + 1, W[4])
            if x % 2 == 1:
                # Raised metallic scrubbing rib crest (x = 7, 9, 11, 13, 15, 17)
                px(img, x, y_back + 2, S[6])
                vline(img, x, y_back + 3, y_front - 2, S[6] if x <= 11 else S[4])
                px(img, x, y_front - 1, S[2])
            else:
                # Deep corrugated rib valley (x = 8, 10, 12, 14, 16)
                px(img, x, y_back + 2, S[0])
                vline(img, x, y_back + 3, y_front - 1, S[1])
            px(img, x, y_front, W[6] if x < 13 else W[4])
            px(img, x, y_front + 1, W[3] if x < 14 else W[1])
            px(img, x, y_front + 2, W[0])
        elif x == 18:
            # Lower wooden foot-rail resting on granite bench top
            px(img, 18, y_back, W[0])
            vline(img, 18, y_back + 1, y_front, W[4])
            px(img, 18, y_front + 1, W[1])
            px(img, 18, y_front + 2, W[0])
        elif x == 19:
            vline(img, 19, y_back + 1, y_front + 1, W[0])

    # 6. Rust-red towel folded over the seat (x=24..36, y=11..25)
    # Cast shadow of towel onto granite top and front face (x=37)
    vline(img, 37, 12, 17, P[2])
    vline(img, 37, 18, 22, P[1])

    # Lower towel layer draped across top seat plane (x=24..36, y=11..16)
    hline(img, 25, 35, 11, R[0])
    vline(img, 24, 12, 24, R[0])
    vline(img, 36, 12, 24, R[0])
    frect(img, 25, 12, 35, 16, R[4])
    vline(img, 35, 12, 16, R[3])

    # Upper folded towel flap on top of seat (x=25..33, y=12..15) showing folded cloth layer
    hline(img, 25, 32, 12, R[6])
    frect(img, 25, 13, 32, 14, R[4])
    hline(img, 25, 29, 13, R[6])
    hline(img, 25, 33, 15, R[1])  # fold crease shadow on seat
    vline(img, 33, 12, 15, R[1])

    # Rounded front fold rolling over the granite bench lip (y=17)
    hline(img, 25, 31, 17, R[6])
    hline(img, 32, 35, 17, R[4])

    # Hanging front drape with vertical cloth pleats and woven hem (y=18..25)
    for y in range(18, 24):
        px(img, 25, y, R[6] if y < 21 else R[4])
        px(img, 26, y, R[4])
        px(img, 27, y, R[3])
        px(img, 28, y, R[1])  # deep pleat valley 1
        px(img, 29, y, R[4])
        px(img, 30, y, R[4])
        px(img, 31, y, R[3])
        px(img, 32, y, R[1])  # deep pleat valley 2
        px(img, 33, y, R[3])
        px(img, 34, y, R[3])
        px(img, 35, y, R[1])

    # Woven dark rust trim stripe near bottom hem (y=22)
    for tx in (25, 26, 27, 29, 30, 31, 33, 34):
        px(img, tx, 22, R[1] if tx > 31 else R[3])
        if tx in (25, 29, 33):
            px(img, tx, 22, R[6])

    # Stepped double-layer bottom hem outline (y=24..25) extending just below slab edge
    hline(img, 24, 27, 24, R[0])
    hline(img, 34, 36, 24, R[0])
    hline(img, 28, 33, 24, R[3])
    px(img, 27, 25, R[0])
    hline(img, 28, 33, 25, R[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarf-boot-bath-stool", (32, 32), draw_boot_bath_stool),
        ("fa-dwarf-ration-pie-safe", (32, 32), draw_ration_pie_safe),
        ("fa-granite-washboard-bench", (48, 32), draw_granite_washboard_bench),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()