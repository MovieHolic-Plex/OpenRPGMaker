import math
import os
import random
import sys
from pathlib import Path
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


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def put_many(img, coords, color):
    for x, y in coords:
        px(img, x, y, color)


def hline(draw, x0, x1, y, color):
    if x0 <= x1:
        draw.rectangle([x0, y, x1, y], fill=color)


def rect(draw, x0, y0, x1, y1, color):
    draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_sandstone_split_ball():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    B0, B1, B2, B3, B4, B5, B6 = RAMPS["brick"]
    O0, O1, O2, O3, O4, O5 = RAMPS["orange"]
    Y3 = RAMPS["yellow"][3]
    S0, S1 = RAMPS["soil"][0], RAMPS["soil"][1]

    # Soft ground contact shadow under both halves and lower cleft
    hline(draw, 4, 14, 13, S0)
    hline(draw, 4, 15, 14, S0)
    hline(draw, 6, 13, 15, S1)
    hline(draw, 7, 11, 15, S0)

    hline(draw, 14, 17, 13, S0)
    hline(draw, 14, 18, 14, S1)
    px(img, 15, 14, S0)
    px(img, 16, 14, S0)

    hline(draw, 18, 28, 13, S0)
    hline(draw, 18, 29, 14, S0)
    px(img, 29, 13, S1)
    px(img, 30, 14, S1)
    hline(draw, 20, 28, 15, S1)
    hline(draw, 21, 26, 15, S0)

    # --- LEFT BOULDER HALF (x: 2..14, y: 1..14) ---
    # Outer dark material outline (brick[0] on shell side, orange[0] on inner cut edge)
    left_spans = {
        1: (6, 10),
        2: (4, 12),
        3: (3, 13),
        4: (2, 14),
        5: (2, 14),
        6: (2, 14),
        7: (2, 14),
        8: (2, 14),
        9: (2, 14),
        10: (2, 14),
        11: (2, 14),
        12: (3, 13),
        13: (4, 12),
        14: (6, 10),
    }
    for y, (x0, x1) in left_spans.items():
        hline(draw, x0, x1, y, B0)

    # Inner cut outline on right face of left half
    px(img, 13, 3, O0)
    for y in range(4, 12):
        px(img, 14, y, O0)
    px(img, 13, 12, O0)

    # Rough reddish sandstone outer shell fill (top-left lit dome -> bottom shadow)
    hline(draw, 5, 11, 2, B5)
    hline(draw, 4, 11, 3, B5)
    hline(draw, 3, 9, 4, B5)
    hline(draw, 3, 8, 5, B4)
    hline(draw, 3, 8, 6, B4)
    hline(draw, 3, 8, 7, B4)
    hline(draw, 3, 8, 8, B3)
    hline(draw, 3, 8, 9, B3)
    hline(draw, 3, 8, 10, B2)
    hline(draw, 3, 8, 11, B2)
    hline(draw, 4, 11, 12, B1)
    hline(draw, 5, 11, 13, B1)

    # Shell top-left highlights, rough sandstone pits, and strata texture
    put_many(img, [(6, 2), (7, 2), (5, 3), (6, 3), (4, 4)], B6)
    put_many(img, [(3, 5), (4, 5), (5, 5), (3, 6), (6, 6)], B5)
    put_many(img, [(3, 8), (4, 8), (6, 8)], B4)
    put_many(img, [(8, 2), (9, 2), (7, 4), (5, 6), (4, 7)], B3)
    put_many(img, [(6, 9), (7, 9), (4, 10), (5, 11)], B1)
    put_many(img, [(6, 11), (7, 11), (5, 12)], B2)

    # Solid ochre flat interior face on left half (x: 8..13, y: 3..12)
    draw.polygon([(9, 3), (12, 3), (13, 4), (13, 11), (12, 12), (9, 12), (8, 10), (8, 5)], fill=O3)
    # Planar top-left to bottom-right smooth cleavage gradient
    put_many(img, [(9, 3), (10, 3), (9, 4), (8, 5), (8, 6)], O5)
    put_many(
        img,
        [
            (11, 3), (12, 3),
            (10, 4), (11, 4), (12, 4),
            (9, 5), (10, 5), (11, 5),
            (9, 6), (10, 6),
            (8, 7), (9, 7),
            (8, 8),
        ],
        O4,
    )
    put_many(img, [(12, 5), (11, 6), (10, 7), (9, 8)], Y3)
    put_many(
        img,
        [
            (13, 6), (13, 7),
            (12, 8), (13, 8),
            (11, 9), (12, 9),
            (10, 10), (11, 10),
            (9, 11), (10, 11),
            (9, 12),
        ],
        O2,
    )
    put_many(
        img,
        [
            (13, 9),
            (12, 10), (13, 10),
            (11, 11), (12, 11), (13, 11),
            (10, 12), (11, 12), (12, 12),
        ],
        O1,
    )
    # Jagged 1px reddish sandstone rind rim framing the ochre core
    put_many(img, [(8, 3), (8, 4)], B5)
    put_many(img, [(7, 5), (7, 6), (7, 7)], B4)
    put_many(img, [(7, 8), (7, 9)], B3)
    put_many(img, [(7, 10), (8, 11), (8, 12)], B2)

    # Small fallen sandstone chip in the lower cleft between halves
    px(img, 15, 13, B0)
    px(img, 16, 13, B0)
    px(img, 15, 14, O3)
    px(img, 16, 14, B3)

    # --- RIGHT BOULDER HALF (x: 17..29, y: 2..14) ---
    # Tilted slightly outward to the right so its broad ochre interior faces up-left
    right_spans = {
        2: (20, 25),
        3: (18, 27),
        4: (17, 28),
        5: (17, 29),
        6: (17, 29),
        7: (17, 29),
        8: (17, 29),
        9: (17, 29),
        10: (17, 29),
        11: (18, 29),
        12: (19, 28),
        13: (20, 27),
        14: (22, 25),
    }
    for y, (x0, x1) in right_spans.items():
        hline(draw, x0, x1, y, B0)

    # Inner cut outline along exposed left rim of right half
    px(img, 18, 3, O0)
    for y in range(4, 11):
        px(img, 17, y, O0)

    # Reddish sandstone outer shell cradling back-right and lower-right belly
    draw.polygon(
        [(20, 3), (26, 3), (27, 4), (28, 5), (28, 11), (27, 12), (26, 13), (21, 13), (20, 12), (19, 11), (18, 10)],
        fill=B2,
    )
    hline(draw, 20, 25, 3, B5)
    put_many(img, [(26, 3), (26, 4), (27, 4), (27, 5), (27, 6)], B4)
    # Curved shaded rocky belly on front-right / bottom-right
    rect(draw, 21, 7, 27, 10, B3)
    rect(draw, 20, 10, 27, 12, B2)
    hline(draw, 21, 26, 12, B1)
    hline(draw, 21, 26, 13, B1)
    put_many(img, [(28, 6), (28, 7), (28, 8)], B2)
    put_many(img, [(28, 9), (28, 10), (28, 11), (27, 11), (27, 12)], B1)
    # Rough sandstone bumps & pits on right shell
    put_many(img, [(25, 8), (26, 8), (23, 10), (24, 10)], B4)
    put_many(img, [(22, 11), (25, 10), (27, 7)], B3)
    put_many(img, [(26, 9), (24, 11), (25, 11), (20, 11)], B1)

    # Tilted oval solid ochre interior on upper-left plane of right half (x: 18..26, y: 3..10)
    ochre_right = {
        3: (19, 24),
        4: (18, 25),
        5: (18, 26),
        6: (18, 26),
        7: (18, 25),
        8: (18, 24),
        9: (18, 22),
        10: (18, 20),
    }
    for y, (x0, x1) in ochre_right.items():
        hline(draw, x0, x1, y, O3)

    put_many(img, [(19, 3), (20, 3), (21, 3), (18, 4), (19, 4), (20, 4), (18, 5)], O5)
    put_many(
        img,
        [
            (22, 3), (23, 3), (24, 3),
            (21, 4), (22, 4), (23, 4),
            (19, 5), (20, 5), (21, 5),
            (18, 6), (19, 6), (20, 6),
            (18, 7),
        ],
        O4,
    )
    put_many(img, [(24, 4), (25, 4), (22, 5), (23, 5), (21, 6), (19, 7)], Y3)
    put_many(
        img,
        [
            (25, 6), (26, 6),
            (22, 7), (23, 7), (24, 7), (25, 7),
            (20, 8), (21, 8), (22, 8),
            (18, 9), (19, 9), (20, 9),
        ],
        O2,
    )
    put_many(
        img,
        [
            (23, 8), (24, 8),
            (21, 9), (22, 9),
            (18, 10), (19, 10), (20, 10),
        ],
        O1,
    )
    # Crisp reddish crust lip bordering the bottom-right edge of the ochre cut
    put_many(img, [(26, 7), (25, 8), (23, 9), (24, 9)], B5)
    put_many(img, [(27, 6), (21, 10), (22, 10)], B4)

    return img


def draw_reed_root_raft():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    M0, M1, M2, M3, M4 = RAMPS["soil"][:5]
    R0 = RAMPS["wood"][0]
    R1, R2, R4, R6, R7 = (
        RAMPS["straw"][0],
        RAMPS["straw"][1],
        RAMPS["straw"][2],
        RAMPS["straw"][3],
        RAMPS["straw"][4],
    )
    R3, R5 = RAMPS["cedar"][2], RAMPS["cedar"][3]
    G0, G1, G2, G3, G4, G5, G6 = RAMPS["foliage"]

    # --- STRANDED MUD BASE (x: 1..30, y: 9..15) ---
    mud_spans = {
        9: (25, 28),
        10: (2, 6),
        11: (1, 30),
        12: (1, 30),
        13: (2, 29),
        14: (3, 28),
    }
    for y, (x0, x1) in mud_spans.items():
        hline(draw, x0, x1, y, M0)
    hline(draw, 24, 29, 10, M0)
    # Two organic mud lobes along y=15
    hline(draw, 5, 14, 15, M0)
    hline(draw, 18, 26, 15, M0)

    # Mud interior shading & wet specular glints (strictly inside M0 perimeter)
    hline(draw, 3, 5, 11, M2)
    hline(draw, 26, 29, 11, M1)
    hline(draw, 2, 5, 12, M3)
    hline(draw, 26, 29, 12, M1)
    hline(draw, 3, 6, 13, M2)
    hline(draw, 25, 28, 13, M1)
    # Contact shadow directly beneath root raft at y=13
    hline(draw, 6, 25, 13, M0)
    # Front mud apron at y=14
    hline(draw, 6, 13, 14, M2)
    hline(draw, 7, 10, 14, M3)
    hline(draw, 19, 25, 14, M1)
    hline(draw, 20, 22, 14, M2)
    # Wet mud highlights
    put_many(img, [(3, 12), (8, 14)], M4)
    px(img, 27, 12, M2)

    # --- THICK OVAL REED ROOT MAT (x: 3..28, y: 4..12) ---
    raft_spans = {
        4: (8, 23),
        5: (6, 25),
        6: (4, 27),
        7: (3, 28),
        8: (3, 28),
        9: (3, 28),
        10: (3, 28),
        11: (4, 27),
        12: (6, 25),
    }
    for y, (x0, x1) in raft_spans.items():
        hline(draw, x0, x1, y, R1)
    # Darker root crevice outline along shaded bottom/right
    hline(draw, 15, 25, 12, R0)
    put_many(img, [(27, 11), (28, 9), (28, 10)], R0)

    # Top plane base fill (y: 5..8, ~45% of raft height)
    hline(draw, 8, 23, 5, R2)
    hline(draw, 6, 25, 6, R2)
    hline(draw, 4, 27, 7, R2)
    hline(draw, 4, 27, 8, R3)

    # Interwoven criss-crossing root strands across top plane
    # Top-left lit braided strands
    put_many(img, [(8, 5), (9, 5), (10, 6), (11, 6)], R6)
    put_many(img, [(6, 6), (7, 6), (8, 7), (9, 7)], R6)
    put_many(img, [(5, 7), (6, 8), (7, 8)], R6)
    put_many(img, [(7, 7), (8, 6), (11, 5), (12, 5), (10, 7), (11, 8)], R5)
    put_many(img, [(12, 6), (13, 6), (14, 7), (15, 7)], R6)
    put_many(img, [(13, 8), (14, 8), (15, 6), (16, 5)], R5)
    # Crisp top-left dry fiber highlights
    put_many(img, [(8, 5), (6, 6), (12, 6), (9, 7), (5, 8)], R7)

    # Center-right braided strands (stepping down in value)
    put_many(img, [(17, 5), (18, 6), (19, 6), (17, 7), (18, 8)], R5)
    put_many(img, [(16, 7), (19, 7), (20, 7), (21, 6), (22, 5)], R6)
    put_many(img, [(20, 5), (21, 5), (22, 7), (23, 7), (24, 6)], R4)
    put_many(img, [(20, 8), (21, 8), (23, 8), (24, 8), (25, 7), (26, 7)], R4)
    put_many(img, [(23, 6), (25, 6), (25, 8), (26, 8)], R3)
    # Deep interstitial weave pockets so the root mat reads unmistakably woven
    put_many(img, [(10, 5), (9, 6), (12, 7), (16, 6), (18, 7), (21, 7), (24, 7)], R1)
    put_many(img, [(7, 5), (14, 6), (17, 8), (22, 6)], R2)

    # Thick 3D front face (y: 9..11) showing gnarled vertical & knotted root bundles
    hline(draw, 4, 16, 9, R5)
    hline(draw, 17, 27, 9, R3)
    hline(draw, 4, 15, 10, R4)
    hline(draw, 16, 27, 10, R2)
    hline(draw, 5, 14, 11, R3)
    hline(draw, 15, 26, 11, R2)

    # Highlighted front lip knuckles & dark vertical root crevices
    put_many(img, [(5, 9), (6, 9), (9, 9), (10, 9), (14, 9), (18, 9)], R6)
    put_many(img, [(6, 10), (10, 10), (14, 10), (19, 9), (22, 9)], R4)
    put_many(
        img,
        [
            (8, 9), (8, 10), (7, 11),
            (12, 9), (12, 10), (13, 11),
            (16, 9), (17, 10), (17, 11),
            (21, 9), (21, 10), (22, 11),
            (25, 10), (25, 11),
        ],
        R1,
    )
    put_many(img, [(17, 11), (22, 11), (25, 11), (26, 11)], R0)
    # Tangled root tendrils spilling 1px onto the mud skirt
    put_many(img, [(7, 12), (11, 12), (15, 12), (20, 12)], R3)
    put_many(img, [(7, 13), (11, 13), (20, 13), (24, 12)], R1)

    # --- THREE BROKEN GREEN STALKS ALONG BACK EDGE (y: 0..5) ---
    # 1. Left broken stalk (x: 7..11, y: 1..5), leaning slightly left with diagonal snap
    put_many(
        img,
        [
            (7, 1), (8, 1),
            (7, 2), (9, 2),
            (7, 3), (10, 3),
            (7, 4), (10, 4),
            (8, 5), (11, 5),
        ],
        G0,
    )
    put_many(img, [(8, 2), (9, 3)], G6)  # Pale broken reed pith bevel
    put_many(img, [(8, 3), (8, 4)], G5)
    px(img, 9, 5, G4)
    px(img, 9, 4, G3)
    px(img, 10, 5, G2)
    put_many(img, [(8, 6), (11, 6)], R1)  # Root socket collar

    # 2. Center tallest broken stalk (x: 14..17, y: 0..5), upright with culm node
    put_many(
        img,
        [
            (14, 0), (15, 0), (16, 0),
            (14, 1), (17, 1),
            (14, 2), (17, 2),
            (14, 3), (17, 3),
            (14, 4), (17, 4),
            (14, 5), (17, 5),
        ],
        G0,
    )
    px(img, 15, 1, G6)  # Hollow pith at splintered tip
    px(img, 16, 1, G5)
    put_many(img, [(15, 2), (15, 4)], G5)
    px(img, 15, 3, G6)  # Bright reed node ring
    px(img, 16, 3, G4)
    px(img, 16, 2, G3)
    px(img, 15, 5, G4)
    px(img, 16, 4, G2)
    px(img, 16, 5, G1)
    put_many(img, [(14, 6), (17, 6)], R1)

    # 3. Right broken & bent stalk (x: 20..26, y: 1..5), snapped over toward the right
    put_many(
        img,
        [
            (21, 1), (22, 1), (23, 1),
            (20, 2), (24, 2), (25, 2),
            (20, 3), (26, 3),
            (20, 4), (23, 4), (24, 4), (25, 4), (26, 4),
            (20, 5), (23, 5),
        ],
        G0,
    )
    put_many(img, [(21, 2), (25, 3)], G6)  # Pale snap crease & broken dangling tip
    put_many(img, [(22, 2), (21, 3), (21, 4)], G5)
    put_many(img, [(23, 2), (24, 3), (21, 5)], G4)
    px(img, 22, 3, G3)
    put_many(img, [(23, 3), (22, 4), (22, 5)], G2)
    put_many(img, [(20, 6), (23, 6)], R0)

    return img


def draw_buttercup_clump():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    F0, F1, F2, F3, F4, F5, F6 = RAMPS["foliage"]
    Y0, Y1, Y2, Y3, Y4, Y5 = RAMPS["yellow"]
    C1, C2 = RAMPS["orange"][2], RAMPS["orange"][3]
    S0 = RAMPS["soil"][0]

    # Soft ground contact shadow nestled beneath the scalloped leaf lobes
    hline(draw, 4, 27, 14, S0)
    hline(draw, 6, 13, 15, S0)
    hline(draw, 17, 25, 15, S0)

    # --- LOW MOUND OF DEEPLY LOBED GREEN LEAVES (x: 1..30, y: 5..15) ---
    # Build scalloped, deeply notched palmate leaf silhouette in F0 first
    leaf_rows = {
        6: [(3, 6), (10, 21), (25, 28)],
        7: [(2, 29)],
        8: [(3, 28)],  # Outer notches at x=1..2 and x=29..30 separate upper & middle wing lobes
        9: [(1, 30)],
        10: [(1, 30)],
        11: [(3, 28)],  # Outer notches at x=1..2 and x=29..30 separate middle & lower wing lobes
        12: [(2, 29)],
        13: [(3, 28)],
        14: [(6, 8), (10, 12), (14, 17), (19, 21), (23, 25)],  # Deep front lobe notches
        15: [(10, 12), (19, 21)],  # Lowest hanging front lobe tips
    }
    for y, spans in leaf_rows.items():
        for x0, x1 in spans:
            hline(draw, x0, x1, y, F0)

    # Fill 4-orthogonally enclosed leaf mound interior so 1px F0 outline stays intact
    mound_mask = {
        (x, y)
        for y in range(16)
        for x in range(32)
        if img.getpixel((x, y)) == F0
    }
    interior = {
        (x, y)
        for (x, y) in mound_mask
        if (x - 1, y) in mound_mask
        and (x + 1, y) in mound_mask
        and (x, y - 1) in mound_mask
        and (x, y + 1) in mound_mask
    }
    for x, y in interior:
        if x < 11:
            px(img, x, y, F4)
        elif x < 21:
            px(img, x, y, F3)
        else:
            px(img, x, y, F2)

    # Sculpt 5 distinct 3-lobed palmate buttercup leaves with highlights & deep cleft cuts
    # 1. Left 3-lobed palmate leaf fan (x: 2..8, y: 7..12)
    put_many(
        img,
        [
            (3, 7), (4, 7),
            (2, 9), (3, 9), (4, 9),
            (2, 10), (3, 10),
            (3, 12), (4, 12),
        ],
        F5,
    )
    px(img, 3, 9, F6)
    # Deep palmate cleft cuts separating the 3 left lobes
    put_many(img, [(4, 8), (5, 8), (4, 11), (5, 11)], F0)
    put_many(img, [(6, 8), (6, 11), (5, 10)], F1)

    # 2. Front-left 3-lobed hanging leaf (x: 6..15, y: 10..14)
    put_many(img, [(7, 11), (8, 11), (11, 10), (11, 11), (11, 12), (14, 11)], F5)
    put_many(img, [(7, 12), (7, 13), (11, 13), (11, 14), (14, 12), (15, 12)], F4)
    # Deep cleft notches cut upward between the 3 hanging lobes
    put_many(img, [(9, 13), (9, 12), (13, 13), (13, 12)], F0)
    put_many(img, [(9, 11), (10, 11), (13, 11), (12, 12)], F1)

    # 3. Front-right 3-lobed hanging leaf (x: 16..25, y: 10..14)
    put_many(img, [(16, 11), (19, 10), (20, 10), (20, 11)], F4)
    put_many(img, [(16, 12), (16, 13), (20, 12), (20, 13), (20, 14), (23, 12), (24, 12)], F3)
    put_many(img, [(24, 13), (23, 13)], F2)
    # Deep cleft notches between front-right lobes
    put_many(img, [(18, 13), (18, 12), (22, 13), (22, 12)], F0)
    put_many(img, [(18, 11), (19, 12), (22, 11), (21, 12)], F1)

    # 4. Right 3-lobed palmate leaf fan (x: 23..29, y: 7..12)
    put_many(img, [(26, 7), (27, 7), (27, 9), (28, 9)], F3)
    put_many(img, [(28, 10), (29, 10), (26, 12), (27, 12)], F2)
    put_many(img, [(28, 12), (27, 11)], F1)
    # Deep cleft cuts separating the 3 right lobes
    put_many(img, [(26, 8), (27, 8), (26, 11), (27, 11)], F0)
    put_many(img, [(25, 8), (25, 11)], F1)

    # 5. Upper leaf tufts & deep drop-shadows under the three buttercup blooms
    put_many(img, [(10, 8), (11, 8), (10, 9)], F5)
    px(img, 10, 8, F6)
    put_many(img, [(20, 8), (21, 8), (20, 9)], F4)
    # Leaf shadows directly under flowers for crisp 3D separation
    put_many(img, [(5, 8), (6, 8), (7, 8), (8, 8), (6, 9), (7, 9)], F1)
    put_many(img, [(13, 7), (14, 7), (15, 7), (16, 7), (17, 7), (18, 7), (14, 8), (15, 8), (16, 8), (17, 8)], F1)
    put_many(img, [(22, 9), (23, 9), (24, 9), (25, 9), (26, 9), (23, 10), (24, 10), (25, 10)], F1)

    # --- THREE BROAD YELLOW BUTTERCUPS AT DIFFERENT ANGLES ---
    # 1. Left Buttercup (x: 2..10, y: 1..8) — Tilted UP-LEFT (~40 degrees)
    left_flower_spans = {
        1: (5, 8),
        2: (3, 9),
        3: (2, 10),
        4: (2, 10),
        5: (2, 10),
        6: (3, 9),
        7: (4, 8),
        8: (5, 7),
    }
    for y, (x0, x1) in left_flower_spans.items():
        hline(draw, x0, x1, y, Y0)
    px(img, 4, 2, Y0)

    # Glossy top-left & upper-right open petals
    put_many(img, [(5, 2), (6, 2), (3, 3), (4, 3), (5, 3), (3, 4), (3, 5)], Y5)
    put_many(img, [(8, 2), (6, 3), (7, 3), (8, 3), (4, 4), (7, 4), (8, 4), (4, 5)], Y4)
    # Petal cleft notches & foreshortened inner bowl
    put_many(img, [(7, 2), (9, 3), (9, 4), (6, 5), (7, 5), (4, 6), (5, 6)], Y3)
    # Curved golden cup underside on bottom-right
    put_many(img, [(8, 5), (9, 5), (6, 6), (7, 6), (8, 6), (5, 7)], Y2)
    put_many(img, [(6, 7), (7, 7)], Y1)
    # Orange-gold stamen center shifted toward foreshortened left rim
    put_many(img, [(5, 4), (5, 5)], C2)
    px(img, 6, 4, C1)

    # 2. Center Buttercup (x: 11..20, y: 0..7) — Broad 5-petal cup facing UPWARD
    hline(draw, 13, 14, 0, Y0)
    hline(draw, 17, 18, 0, Y0)
    for y, (x0, x1) in {
        1: (12, 19),
        2: (11, 20),
        3: (11, 20),
        4: (11, 20),
        5: (12, 19),
        6: (13, 18),
        7: (14, 17),
    }.items():
        hline(draw, x0, x1, y, Y0)

    # 5-petal notched golden bowl interior
    put_many(img, [(15, 1), (16, 1)], Y0)  # Top petal cleft notch
    put_many(
        img,
        [
            (13, 1), (14, 1),
            (12, 2), (13, 2), (14, 2),
            (12, 3), (13, 5),
        ],
        Y5,
    )
    put_many(
        img,
        [
            (17, 1), (18, 1),
            (15, 2), (16, 2), (17, 2), (18, 2),
            (13, 3), (14, 3), (17, 3), (18, 3),
            (13, 4), (14, 4),
            (14, 5), (15, 5), (16, 5),
        ],
        Y4,
    )
    put_many(img, [(19, 2), (19, 3), (12, 4), (17, 4), (18, 4), (17, 5), (18, 5)], Y3)
    px(img, 19, 4, Y2)  # Right side petal notch
    # 1px curved 3/4 cup underside along front lip (y=6)
    put_many(img, [(14, 6), (15, 6)], Y2)
    put_many(img, [(16, 6), (17, 6)], Y1)
    # Rich stamen heart in center of bowl
    put_many(img, [(15, 3), (16, 4)], C2)
    px(img, 15, 4, C1)
    px(img, 16, 3, Y5)

    # 3. Right Buttercup (x: 21..30, y: 3..9) — Tilted UP-RIGHT (~45 degrees)
    for y, (x0, x1) in {
        3: (23, 28),
        4: (22, 29),
        5: (21, 30),
        6: (21, 30),
        7: (21, 29),
        8: (22, 28),
        9: (23, 27),
    }.items():
        hline(draw, x0, x1, y, Y0)

    # Open inner petals facing top-right
    put_many(img, [(23, 4), (24, 4), (25, 4)], Y5)
    put_many(
        img,
        [
            (27, 4), (28, 4),
            (23, 5), (24, 5), (25, 5), (27, 5), (28, 5),
            (24, 6), (25, 6),
            (25, 7), (26, 7), (27, 7),
        ],
        Y4,
    )
    # Petal notches & plump curved golden exterior bowl on bottom-left
    put_many(img, [(26, 4), (22, 5), (29, 5), (22, 6), (23, 6), (28, 6), (29, 6), (24, 7), (28, 7)], Y3)
    put_many(img, [(22, 7), (23, 7), (23, 8), (24, 8)], Y2)
    put_many(img, [(25, 8), (26, 8), (27, 8)], Y1)
    # Stamen cluster shifted toward top-right inside tilted cup
    put_many(img, [(26, 5), (27, 6)], C2)
    px(img, 26, 6, C1)

    return img


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != (32, 16):
        raise ValueError(f"{sprite_id}: image size must be (32, 16), got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-wilds-sandstone-split-ball": draw_sandstone_split_ball(),
        "fa-wilds-reed-root-raft": draw_reed_root_raft(),
        "fa-wilds-buttercup-clump": draw_buttercup_clump(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()