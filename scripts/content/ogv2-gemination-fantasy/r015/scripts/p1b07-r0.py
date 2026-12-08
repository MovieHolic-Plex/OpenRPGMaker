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


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE.values()
    for c in cols
}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, color)


def draw_cave_puffball():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    Y = RAMPS["yellow"]
    C = RAMPS["cream"]
    V0 = RAMPS["wood"][0]
    S0 = RAMPS["soil"][0]
    K0 = RAMPS["ink"][0]

    # Soft opaque contact shadow under the squat base
    hline(img, 2, 14, 14, S0)
    hline(img, 3, 13, 14, K0)
    hline(img, 4, 13, 15, S0)
    hline(img, 5, 11, 15, K0)
    put(img, 2, 13, S0)
    put(img, 13, 13, K0)
    put(img, 14, 13, S0)
    put(img, 14, 12, S0)

    # Squat puffball body silhouette & base fill (1px ochre outline Y[0])
    row_spans = {
        1: (5, 10),
        2: (3, 12),
        3: (2, 13),
        4: (2, 13),
        5: (1, 14),
        6: (1, 14),
        7: (1, 14),
        8: (1, 14),
        9: (1, 14),
        10: (1, 14),
        11: (1, 14),
        12: (2, 13),
        13: (3, 12),
        14: (4, 11),
    }

    for y, (x1, x2) in row_spans.items():
        hline(img, x1, x2, y, Y[0])

    # Interior fill with 3/4 top-left lit ochre volume
    for y in range(2, 14):
        x1, x2 = row_spans[y]
        ix1 = x1 + (2 if y == 2 else 1)
        ix2 = x2 - (2 if y == 2 else 1)
        for x in range(ix1, ix2 + 1):
            # Base belly gradient
            dist_tl = math.hypot((x - 4.0) * 0.85, (y - 4.5) * 1.05)
            if dist_tl < 2.8:
                col = Y[5]
            elif dist_tl < 4.8:
                col = Y[4]
            elif dist_tl < 7.2:
                col = Y[3]
            elif dist_tl < 9.5:
                col = Y[2]
            else:
                col = Y[1]
            put(img, x, y, col)

    # Sculpt the flattened 3/4 crown plane (y = 2..6)
    hline(img, 5, 7, 2, Y[5])
    hline(img, 8, 9, 2, Y[4])
    put(img, 10, 2, Y[3])

    hline(img, 3, 5, 3, Y[5])
    hline(img, 10, 11, 3, Y[3])
    put(img, 12, 3, Y[2])

    hline(img, 2, 4, 5, Y[4])
    hline(img, 3, 4, 5, Y[5])
    hline(img, 5, 9, 5, Y[4])
    put(img, 7, 5, Y[3])  # Front pucker dimple under vent
    hline(img, 10, 11, 5, Y[3])
    put(img, 12, 5, Y[2])
    put(img, 13, 5, Y[1])

    # Subtle crown-to-belly rim transition at y = 6
    hline(img, 2, 4, 6, Y[4])
    hline(img, 5, 9, 6, Y[3])
    hline(img, 7, 9, 6, Y[2])
    hline(img, 10, 11, 6, Y[2])
    hline(img, 12, 13, 6, Y[1])

    # Dark recessed spore vent in the flattened crown
    put(img, 6, 3, Y[1])
    put(img, 7, 3, Y[0])
    put(img, 8, 3, Y[0])
    put(img, 9, 3, Y[2])

    put(img, 5, 4, Y[1])
    put(img, 6, 4, Y[0])
    put(img, 7, 4, V0)
    put(img, 8, 4, V0)
    put(img, 9, 4, S0)
    put(img, 10, 4, Y[3])  # Inner right vent lip catching top-left light

    # Pale cracked patch across its front belly (y = 7..11, x = 4..11)
    patch_rows = {
        7: [(5, C[5]), (6, C[6]), (7, C[4]), (8, C[4]), (9, C[3])],
        8: [(4, C[5]), (5, C[6]), (6, C[5]), (7, C[4]), (8, C[4]), (9, C[3]), (10, C[2])],
        9: [(4, C[4]), (5, C[6]), (6, C[5]), (7, C[5]), (8, C[4]), (9, C[3]), (10, C[3]), (11, C[2])],
        10: [(4, C[4]), (5, C[4]), (6, C[4]), (7, C[3]), (8, C[4]), (9, C[3]), (10, C[2])],
        11: [(5, C[3]), (6, C[3]), (7, C[3]), (8, C[2]), (9, C[2])],
    }
    for y, pixels in patch_rows.items():
        for x, col in pixels:
            put(img, x, y, col)

    # Fissures / cracks splitting the pale belly patch into crusty plates
    cracks = [
        (7, 7, Y[2]),
        (7, 8, C[1]),
        (6, 9, Y[1]),
        (7, 10, Y[1]),
        (7, 11, C[1]),
        (8, 9, C[1]),
        (9, 9, C[1]),
        (10, 10, C[1]),
        (4, 9, C[1]),
        (5, 10, C[1]),
    ]
    for x, y, col in cracks:
        put(img, x, y, col)

    # Small ochre surface texture details on sides and bottom
    put(img, 2, 9, Y[3])
    put(img, 12, 8, Y[2])
    hline(img, 7, 11, 13, Y[1])

    return img


def draw_shielded_lamp():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ST = RAMPS["steel"]
    KR = RAMPS["kuro"]
    OR = RAMPS["orange"]
    YL5 = RAMPS["yellow"][5]
    IK0 = RAMPS["ink"][0]

    # 1. Soft opaque contact shadow on floor
    draw.rectangle([8, 28, 23, 30], fill=IK0)
    draw.rectangle([4, 29, 9, 30], fill=IK0)
    draw.rectangle([22, 29, 28, 30], fill=IK0)
    for sx, sy in [(3, 29), (4, 30), (28, 30), (29, 29), (29, 28)]:
        put(img, sx, sy, KR[0])

    # 2. Squat central forged-iron housing (x = 8..23, y = 8..28)
    draw.rectangle([8, 8, 23, 28], fill=ST[0])
    # Slight rear 3/4 taper on back corners of top hood
    for cx, cy in [(8, 8), (9, 8), (22, 8), (23, 8)]:
        put(img, cx, cy, (0, 0, 0, 0))

    # Central top hood plane (y = 9..13) + front brow overhang (y = 14)
    draw.rectangle([9, 9, 22, 13], fill=ST[3])
    draw.rectangle([9, 9, 14, 12], fill=ST[4])
    draw.rectangle([19, 9, 22, 12], fill=ST[2])
    hline(img, 9, 15, 13, ST[5])
    hline(img, 16, 19, 13, ST[4])
    hline(img, 20, 22, 13, ST[3])
    hline(img, 9, 15, 14, ST[2])
    hline(img, 16, 22, 14, ST[1])

    # Raised central heat-vent cap on the 3/4 top deck
    hline(img, 13, 18, 9, ST[1])
    hline(img, 13, 15, 10, ST[5])
    hline(img, 16, 18, 10, ST[4])
    put(img, 14, 10, ST[6])
    hline(img, 13, 15, 11, ST[4])
    hline(img, 16, 18, 11, ST[2])
    hline(img, 13, 18, 12, ST[1])

    # Recessed squat lower iron plinth below lens (y = 25..28)
    hline(img, 10, 16, 25, ST[4])
    hline(img, 17, 21, 25, ST[3])
    draw.rectangle([10, 26, 14, 27], fill=ST[3])
    draw.rectangle([15, 26, 18, 27], fill=ST[2])
    draw.rectangle([19, 26, 21, 27], fill=ST[1])
    put(img, 11, 26, ST[5])
    put(img, 20, 26, ST[3])
    hline(img, 9, 22, 28, ST[0])

    # 3. Broad amber lens recessed between the side plates (x = 10..21, y = 15..24)
    hline(img, 10, 21, 15, OR[1])
    put(img, 10, 15, OR[0])
    put(img, 21, 15, OR[0])

    draw.rectangle([10, 16, 21, 24], fill=OR[2])
    # Cast shadow on left edge of recessed lens from projecting left black plate
    vline(img, 10, 16, 24, OR[1])
    put(img, 10, 16, OR[0])
    put(img, 10, 24, OR[0])

    # Right & bottom lens curvature shading
    vline(img, 21, 16, 24, OR[1])
    put(img, 21, 24, OR[0])
    hline(img, 11, 20, 24, OR[1])
    hline(img, 13, 18, 24, OR[2])

    # Warm glowing broad amber core + convex rib + top-left specular gleam
    draw.rectangle([11, 16, 20, 23], fill=OR[3])
    vline(img, 11, 16, 23, OR[2])
    draw.rectangle([12, 17, 19, 22], fill=OR[4])
    draw.rectangle([13, 18, 18, 21], fill=OR[5])
    hline(img, 14, 17, 17, OR[5])
    hline(img, 14, 17, 22, OR[5])

    put(img, 12, 20, OR[3])
    put(img, 19, 20, OR[3])
    put(img, 20, 20, OR[2])

    put(img, 12, 17, YL5)
    put(img, 13, 17, YL5)
    put(img, 12, 18, YL5)

    # 4. Two projecting black side plates (kuro ramp, overhanging forward & downward)
    # Left projecting black plate (x = 3..9, y = 9..29)
    hline(img, 6, 9, 9, KR[0])
    put(img, 5, 10, KR[0])
    hline(img, 6, 8, 10, KR[3])
    put(img, 9, 10, KR[0])

    put(img, 4, 11, KR[0])
    put(img, 5, 11, KR[4])
    hline(img, 6, 8, 11, KR[3])
    put(img, 9, 11, KR[0])

    for y in range(12, 15):
        put(img, 3, y, KR[0])
        put(img, 4, y, KR[4])
        hline(img, 5, 7, y, KR[3])
        put(img, 8, y, KR[2])
        put(img, 9, y, KR[0])

    # Top plane front bevel of left projecting plate (y = 15..16)
    put(img, 3, 15, KR[0])
    hline(img, 4, 7, 15, KR[4])
    put(img, 8, 15, KR[3])
    put(img, 9, 15, KR[0])

    put(img, 3, 16, KR[0])
    hline(img, 4, 7, 16, KR[2])
    put(img, 8, 16, KR[1])
    put(img, 9, 16, KR[0])

    for y in range(17, 29):
        put(img, 3, y, KR[0])
        put(img, 4, y, KR[3] if y <= 25 else KR[2])
        hline(img, 5, 7, y, KR[2] if y <= 22 else KR[1])
        put(img, 8, y, KR[1])
        put(img, 9, y, KR[0])

    hline(img, 4, 7, 22, KR[1])
    put(img, 6, 19, KR[4])
    put(img, 6, 25, KR[3])
    hline(img, 4, 8, 29, KR[0])

    # Right projecting black plate (x = 22..28, y = 9..29)
    hline(img, 22, 25, 9, KR[0])
    put(img, 22, 10, KR[0])
    hline(img, 23, 25, 10, KR[2])
    put(img, 26, 10, KR[0])

    put(img, 22, 11, KR[0])
    put(img, 23, 11, KR[3])
    hline(img, 24, 26, 11, KR[2])
    put(img, 27, 11, KR[0])

    for y in range(12, 15):
        put(img, 22, y, KR[0])
        put(img, 23, y, KR[3])
        hline(img, 24, 26, y, KR[2])
        put(img, 27, y, KR[1])
        put(img, 28, y, KR[0])

    put(img, 22, 15, KR[0])
    hline(img, 23, 26, 15, KR[3])
    put(img, 27, 15, KR[2])
    put(img, 28, 15, KR[0])

    put(img, 22, 16, KR[0])
    put(img, 23, 16, KR[2])
    hline(img, 24, 27, 16, KR[1])
    put(img, 28, 16, KR[0])

    for y in range(17, 29):
        put(img, 22, y, KR[0])
        put(img, 23, y, KR[3] if 18 <= y <= 22 else KR[2])
        hline(img, 24, 27, y, KR[1])
        put(img, 28, y, KR[0])

    put(img, 25, 19, KR[3])
    put(img, 25, 25, KR[2])
    hline(img, 23, 27, 29, KR[0])

    # 5. Domed iron carry handle arching above the top hood (x = 9..22, y = 2..10)
    hline(img, 12, 19, 2, ST[0])

    put(img, 11, 3, ST[0])
    hline(img, 12, 15, 3, ST[5])
    put(img, 13, 3, ST[6])
    hline(img, 16, 18, 3, ST[4])
    put(img, 19, 3, ST[3])
    put(img, 20, 3, ST[0])

    put(img, 10, 4, ST[0])
    put(img, 11, 4, ST[5])
    put(img, 12, 4, ST[4])
    hline(img, 13, 16, 4, ST[3])
    hline(img, 17, 19, 4, ST[2])
    put(img, 20, 4, ST[3])
    put(img, 21, 4, ST[0])

    put(img, 9, 5, ST[0])
    put(img, 10, 5, ST[5])
    put(img, 11, 5, ST[3])
    hline(img, 12, 19, 5, ST[0])
    put(img, 20, 5, ST[3])
    put(img, 21, 5, ST[2])
    put(img, 22, 5, ST[0])

    for y, l_col, l_mid, r_mid, r_col in [
        (6, ST[5], ST[3], ST[3], ST[1]),
        (7, ST[4], ST[2], ST[2], ST[1]),
        (8, ST[4], ST[2], ST[2], ST[1]),
    ]:
        put(img, 9, y, ST[0])
        put(img, 10, y, l_col)
        put(img, 11, y, l_mid)
        put(img, 12, y, ST[0])
        put(img, 19, y, ST[0])
        put(img, 20, y, r_mid)
        put(img, 21, y, r_col)
        put(img, 22, y, ST[0])

    # Handle mounting feet riveted to top hood
    put(img, 9, 9, ST[0])
    put(img, 10, 9, ST[4])
    put(img, 11, 9, ST[3])
    put(img, 12, 9, ST[1])
    put(img, 19, 9, ST[1])
    put(img, 20, 9, ST[3])
    put(img, 21, 9, ST[2])
    put(img, 22, 9, ST[0])

    put(img, 10, 10, ST[5])
    put(img, 11, 10, ST[2])
    put(img, 20, 10, ST[2])
    put(img, 21, 10, ST[4])

    return img


def draw_cracked_millstone():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    CN = RAMPS["concrete"]
    PV = RAMPS["pavement"]
    IK0 = RAMPS["ink"][0]

    # 1. Ground contact shadow beneath both displaced millstone pieces
    put(img, 2, 12, PV[0])
    hline(img, 3, 4, 13, PV[0])
    hline(img, 5, 7, 14, IK0)
    hline(img, 5, 6, 15, PV[0])
    hline(img, 7, 25, 15, IK0)
    hline(img, 26, 27, 15, PV[0])
    hline(img, 14, 19, 14, IK0)
    hline(img, 26, 27, 14, IK0)
    put(img, 28, 13, PV[0])
    put(img, 29, 12, PV[0])
    put(img, 30, 11, PV[0])

    # Zigzag fracture bounds per row: (left_piece_max_x, right_piece_min_x)
    crack_bounds = {
        1: (16, 32),   # Right piece is shifted 1px down (starts at y=2)
        2: (16, 18),
        3: (15, 18),
        4: (15, 18),
        5: (14, 17),
        6: (13, 16),
        7: (15, 19),   # Wide zigzag break right through the near rim
        8: (16, 20),
        9: (14, 18),
        10: (13, 17),
        11: (15, 19),
        12: (16, 20),
        13: (14, 18),
        14: (13, 19),
    }

    # 2. Larger Left Piece (~60% of millstone, x = 1..16, y = 1..14)
    left_outer_x = {
        1: 8,
        2: 5,
        3: 3,
        4: 1,
        5: 1,
        6: 1,
        7: 1,
        8: 1,
        9: 1,
        10: 1,
        11: 2,
        12: 3,
        13: 5,
        14: 8,
    }
    # Front top rim y-coordinate per column for Left Piece
    left_rim_y = {
        1: 5,
        2: 6,
        3: 6,
        4: 6,
        5: 6,
        6: 7,
        7: 7,
        8: 7,
        9: 7,
        10: 7,
        11: 7,
        12: 7,
        13: 7,
        14: 7,
        15: 7,
        16: 7,
    }
    left_bot_y = {
        1: 10,
        2: 11,
        3: 12,
        4: 12,
        5: 13,
        6: 13,
        7: 13,
        8: 14,
        9: 14,
        10: 14,
        11: 14,
        12: 14,
        13: 14,
        14: 14,
        15: 14,
        16: 14,
    }

    for y in range(1, 15):
        x_start = left_outer_x[y]
        x_end = crack_bounds[y][0]
        for x in range(x_start, x_end + 1):
            if y > left_bot_y.get(x, 14):
                continue
            is_top_back_outline = (
                (y == 1)
                or (y == 2 and x in (5, 6, 7))
                or (y == 3 and x in (3, 4))
                or (y == 4 and x in (1, 2))
            )
            is_left_or_bot_outline = (x == x_start) or (y == left_bot_y[x])
            is_crack_edge = (x == x_end)

            if is_top_back_outline or is_left_or_bot_outline or is_crack_edge:
                put(img, x, y, CN[0])
            elif y < left_rim_y[x]:
                # 3/4 Top plane of left piece
                if x <= 7 and y <= 5:
                    put(img, x, y, CN[6] if (4 <= x <= 7 and y == 4) else CN[5])
                else:
                    put(img, x, y, CN[5] if x <= 11 else CN[4])
            elif y == left_rim_y[x]:
                # Sunlit near-top rim bevel
                put(img, x, y, CN[6] if x <= 12 else CN[5])
            else:
                # Thick vertical cylindrical stone wall
                depth = y - left_rim_y[x]
                if x <= 5:
                    col = CN[4] if depth <= 2 else (CN[3] if depth <= 4 else CN[2])
                else:
                    col = CN[3] if depth <= 2 else (CN[2] if depth <= 4 else CN[1])
                put(img, x, y, col)

    # 3. Smaller Displaced Right Piece (~40% of millstone, shifted right & +1px down)
    right_outer_x = {
        2: 23,
        3: 26,
        4: 28,
        5: 29,
        6: 30,
        7: 30,
        8: 30,
        9: 30,
        10: 30,
        11: 29,
        12: 28,
        13: 27,
        14: 25,
    }
    right_rim_y = {
        16: 7,
        17: 8,
        18: 8,
        19: 8,
        20: 8,
        21: 8,
        22: 8,
        23: 8,
        24: 8,
        25: 8,
        26: 7,
        27: 7,
        28: 7,
        29: 6,
        30: 6,
    }
    right_bot_y = {
        16: 14,
        17: 14,
        18: 14,
        19: 14,
        20: 14,
        21: 14,
        22: 14,
        23: 14,
        24: 14,
        25: 14,
        26: 13,
        27: 13,
        28: 12,
        29: 11,
        30: 10,
    }

    for y in range(2, 15):
        x_start = crack_bounds[y][1]
        x_end = right_outer_x[y]
        for x in range(x_start, x_end + 1):
            if y > right_bot_y.get(x, 14):
                continue
            is_back_outline = (
                (y == 2)
                or (y == 3 and x >= 24)
                or (y == 4 and x >= 27)
                or (y == 5 and x == 29)
                or (y == 6 and x == 30)
            )
            is_right_or_bot_outline = (x == x_end) or (y == right_bot_y[x])

            if is_back_outline or is_right_or_bot_outline:
                put(img, x, y, PV[0] if x >= 25 or y >= 13 else CN[0])
            elif x == x_start:
                # Fractured inner cross-section wall facing top-left
                put(img, x, y, CN[2] if y <= 11 else CN[1])
            elif x == x_start + 1:
                # Crisp broken rim highlight catching top-left light
                put(img, x, y, CN[5] if y <= right_rim_y[x] else CN[3])
            elif y < right_rim_y[x]:
                # 3/4 Top plane of right piece
                put(img, x, y, CN[4] if x <= 23 else CN[3])
            elif y == right_rim_y[x]:
                # Top-to-front rim bevel of right piece
                put(img, x, y, CN[5] if x <= 21 else (CN[4] if x <= 25 else CN[3]))
            else:
                # Curved shaded right-front cylindrical stone wall
                depth = y - right_rim_y[x]
                if x >= 27:
                    col = PV[1]
                elif x >= 24:
                    col = CN[2] if depth == 1 else (CN[1] if depth <= 3 else PV[1])
                else:
                    col = CN[2] if depth <= 2 else (CN[1] if depth <= 4 else PV[1])
                put(img, x, y, col)

    # 4. Deep zigzag gap chasm interior (y = 2..14)
    for y in range(2, 15):
        g1 = crack_bounds[y][0] + 1
        g2 = crack_bounds[y][1] - 1
        for gx in range(g1, g2 + 1):
            if gx == g1 or y >= 12:
                put(img, gx, y, IK0)
            else:
                put(img, gx, y, PV[0] if y <= 8 else IK0)

    # 5. Square axle hole on top (x = 11..15, y = 2..5)
    hline(img, 11, 15, 2, CN[0])
    put(img, 11, 3, CN[0])
    hline(img, 12, 14, 3, CN[2])  # Vertical inner back stone wall inside square hole
    put(img, 15, 3, CN[3])        # Right inner wall of hole catching top-left light

    put(img, 11, 4, CN[0])
    hline(img, 12, 14, 4, IK0)    # Deep dark axle shaft
    put(img, 15, 4, PV[0])

    hline(img, 11, 13, 5, CN[6])  # Bright sunlit front square lip of axle hole
    put(img, 14, 5, CN[0])

    # 6. Carved millstone grinding furrows on top face & weathered stone marks on front rim
    furrows = [
        (7, 3, CN[3]), (8, 3, CN[3]),
        (4, 5, CN[3]), (5, 5, CN[3]), (6, 5, CN[3]),
        (8, 6, CN[3]), (9, 6, CN[3]),
        (21, 4, CN[2]), (22, 4, CN[2]), (23, 4, CN[2]),
        (24, 6, CN[2]), (25, 6, CN[2]), (26, 6, CN[2]),
        (21, 7, CN[3]), (22, 7, CN[2]),
    ]
    for fx, fy, fcol in furrows:
        put(img, fx, fy, fcol)

    front_details = [
        (4, 9, CN[2]), (5, 9, CN[2]),
        (8, 10, CN[1]), (9, 10, CN[1]), (10, 10, CN[3]),
        (12, 11, CN[1]),
        (21, 11, PV[1]), (22, 11, PV[1]),
        (25, 10, PV[1]),
    ]
    for dx, dy, dcol in front_details:
        put(img, dx, dy, dcol)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(
                f"{sprite_id}: RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y}) not in locked palette"
            )


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cave-puffball", (16, 16), draw_cave_puffball),
        ("fa-shielded-lamp", (32, 32), draw_shielded_lamp),
        ("fa-cracked-millstone", (32, 16), draw_cracked_millstone),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()