import os
import sys
from PIL import Image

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
VALID_RGB = {hex_to_rgba(c)[:3] for cols in PALETTE.values() for c in cols}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def paint_row_map(img, y, x_start, colors):
    for i, col in enumerate(colors):
        if col is not None:
            px(img, x_start + i, y, col)


def draw_cone_sugar_break():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    W = RAMPS["white"]
    B = RAMPS["blue"]
    S = RAMPS["steel"]
    T = RAMPS["straw"]
    SH = RAMPS["pavement"][0]

    # 1. Soft contact shadows under wrapper flaps, cone base, chunks, and nippers
    hline(img, 2, 4, 27, SH)
    hline(img, 3, 5, 28, SH)
    hline(img, 7, 15, 30, SH)
    px(img, 15, 29, SH)
    hline(img, 18, 22, 30, SH)
    px(img, 22, 29, SH)
    hline(img, 26, 29, 30, SH)
    px(img, 29, 29, SH)
    px(img, 21, 22, SH)
    px(img, 22, 22, SH)
    px(img, 28, 22, SH)
    px(img, 29, 22, SH)

    # 2. Opened blue paper wrapper flaps spreading beneath the cone base
    # Left corner flap
    hline(img, 2, 4, 23, B[0])
    paint_row_map(img, 24, 1, [B[0], B[5], B[5], B[4]])
    paint_row_map(img, 25, 1, [B[0], B[5], B[4], B[4]])
    paint_row_map(img, 26, 2, [B[0], B[4], B[4], B[3]])
    paint_row_map(img, 27, 3, [B[0], B[0], B[4], B[3]])

    # Front-bottom flap
    paint_row_map(img, 27, 15, [B[2], B[0]])
    paint_row_map(img, 28, 5, [B[0], B[5], B[5], B[4], B[4], B[4], B[3], B[3], B[3], B[2], B[0]])
    hline(img, 6, 14, 29, B[0])

    # 3. Tall cone-shaped sugarloaf - exposed white crystalline sugar top with broken-off 3/4 fracture plane
    hline(img, 9, 12, 3, W[0])
    paint_row_map(img, 4, 8, [W[0], W[6], W[6], W[6], W[5], W[0]])
    paint_row_map(img, 5, 7, [W[0], W[6], W[6], W[4], W[6], W[6], W[5], W[0]])
    paint_row_map(img, 6, 7, [W[0], W[6], W[6], W[6], W[2], W[6], W[6], W[5], W[0]])
    paint_row_map(img, 7, 7, [W[0], W[3], W[2], W[6], W[2], W[5], W[6], W[3], W[0]])
    paint_row_map(img, 8, 6, [W[0], W[4], W[5], W[5], W[2], W[3], W[1], W[2], W[1], W[0]])
    paint_row_map(img, 9, 6, [W[0], W[4], W[5], W[5], W[4], W[4], W[3], W[3], W[2], W[1], W[0]])
    paint_row_map(img, 10, 6, [W[0], W[4], W[6], W[5], W[4], W[4], W[3], W[4], W[2], W[1], W[0]])
    paint_row_map(img, 11, 6, [W[0], W[4], W[5], W[5], W[3], W[4], W[3], W[3], W[2], W[1], W[0]])
    paint_row_map(img, 12, 6, [W[0], W[4], W[6], W[5], W[4], W[4], W[3], W[3], W[2], W[1], W[0]])

    # White sugar interior behind the peeled V-collar
    for y in range(13, 17):
        paint_row_map(img, y, 7, [W[4], W[5], W[5], W[4], W[3], W[3], W[2], W[2]])
    px(img, 10, 14, W[6])

    # 4. Lower half of sugarloaf cone wrapped snugly in blue paper with peeled-back V-collar
    paint_row_map(img, 13, 5, [B[0], B[5], B[5], None, None, None, None, None, None, None, B[4], B[2], B[0]])
    paint_row_map(img, 14, 5, [B[0], B[4], B[5], B[5], None, None, None, None, None, B[4], B[3], B[1], B[0]])
    paint_row_map(img, 15, 5, [B[0], B[4], B[5], B[4], B[5], None, None, None, B[4], B[3], B[2], B[1], B[0]])
    paint_row_map(img, 16, 5, [B[0], B[5], B[4], B[1], B[4], B[5], None, B[4], B[3], B[1], B[2], B[1], B[0]])
    paint_row_map(img, 17, 5, [B[0], B[4], B[5], B[4], B[4], B[3], B[5], B[1], B[2], B[2], B[1], B[1], B[0]])

    for y in (18, 19, 20):
        paint_row_map(
            img, y, 4,
            [B[0], B[4], B[5], B[4], B[4], B[3], B[3], B[4], B[1], B[2], B[2], B[2], B[1], B[1], B[0]],
        )
    for y in (21, 22):
        paint_row_map(
            img, y, 4,
            [B[0], B[4], B[5], B[4], B[4], B[3], B[3], B[4], B[1], B[2], B[2], B[2], B[1], B[1], B[0]],
        )
    for y in (23, 24):
        paint_row_map(
            img, y, 3,
            [B[0], B[4], B[5], B[4], B[4], B[4], B[3], B[3], B[4], B[1], B[2], B[2], B[2], B[1], B[1], B[1], B[0]],
        )
    paint_row_map(
        img, 25, 4,
        [B[0], B[4], B[4], B[3], B[3], B[2], B[2], B[3], B[1], B[2], B[2], B[1], B[1], B[1], B[0]],
    )
    paint_row_map(
        img, 26, 5,
        [B[0], B[0], B[3], B[3], B[2], B[2], B[2], B[1], B[1], B[1], B[1], B[0], B[0]],
    )
    hline(img, 7, 15, 27, B[0])

    # Curved 3/4 twine string tied around the blue paper waist
    px(img, 4, 21, T[0])
    px(img, 5, 21, T[4])
    px(img, 6, 22, T[5])
    px(img, 7, 22, T[4])
    px(img, 8, 22, T[4])
    px(img, 9, 23, T[3])
    px(img, 10, 23, T[3])
    px(img, 11, 23, T[3])
    px(img, 12, 23, T[2])
    px(img, 13, 23, T[2])
    px(img, 14, 22, T[2])
    px(img, 15, 22, T[1])
    px(img, 16, 22, T[1])
    px(img, 17, 21, T[1])
    px(img, 18, 21, T[0])
    px(img, 8, 23, T[5])
    px(img, 7, 24, T[3])

    # 5. Broken white sugar chunks lying beside the sugarloaf
    # Large broken top wedge chunk (x=16..23, y=23..29)
    hline(img, 18, 21, 23, W[0])
    paint_row_map(img, 24, 17, [W[0], W[6], W[6], W[6], W[5], W[0]])
    paint_row_map(img, 25, 16, [W[0], W[6], W[6], W[5], W[6], W[5], W[2], W[0]])
    paint_row_map(img, 26, 16, [W[0], W[4], W[5], W[3], W[2], W[2], W[1], W[0]])
    paint_row_map(img, 27, 16, [W[0], W[4], W[4], W[3], W[2], W[2], W[1], W[0]])
    paint_row_map(img, 28, 17, [W[0], W[3], W[3], W[1], W[1], W[0]])
    hline(img, 18, 21, 29, W[0])

    # Medium sugar lump (x=25..29, y=25..29)
    hline(img, 26, 28, 25, W[0])
    paint_row_map(img, 26, 25, [W[0], W[6], W[6], W[5], W[0]])
    paint_row_map(img, 27, 25, [W[0], W[4], W[2], W[1], W[0]])
    paint_row_map(img, 28, 25, [W[0], W[3], W[1], W[1], W[0]])
    hline(img, 26, 28, 29, W[0])

    # Small sugar crystal chip in front (x=12..15, y=28..30)
    paint_row_map(img, 28, 13, [W[0], W[0]])
    paint_row_map(img, 29, 12, [W[0], W[6], W[3], W[0]])
    paint_row_map(img, 30, 13, [W[0], W[0]])

    # 6. Small iron sugar nipper lying beside the cone (x=20..30, y=6..21)
    # Curved pincer jaws with open inner hollow
    paint_row_map(img, 6, 23, [S[0], S[0], S[0], S[0], S[0]])
    paint_row_map(img, 7, 22, [S[0], S[5], S[6], S[0], S[6], S[4], S[0]])
    paint_row_map(img, 8, 21, [S[0], S[5], S[3], S[0], None, S[0], S[4], S[3], S[0]])
    paint_row_map(img, 9, 20, [S[0], S[5], S[3], S[0], None, None, None, S[0], S[4], S[2], S[0]])
    paint_row_map(img, 10, 20, [S[0], S[4], S[2], S[0], None, None, None, S[0], S[3], S[1], S[0]])
    paint_row_map(img, 11, 21, [S[0], S[4], S[2], S[0], None, S[0], S[3], S[1], S[0]])

    # Crossed pivot joint with bright steel rivet
    paint_row_map(img, 12, 22, [S[0], S[4], S[5], S[0], S[4], S[2], S[0]])
    paint_row_map(img, 13, 23, [S[0], S[5], S[6], S[3], S[0]])
    paint_row_map(img, 14, 22, [S[0], S[4], S[3], S[1], S[3], S[2], S[0]])

    # Two splayed iron handles
    paint_row_map(img, 15, 21, [S[0], S[5], S[2], S[0], None, S[0], S[4], S[2], S[0]])
    paint_row_map(img, 16, 21, [S[0], S[4], S[1], S[0], None, S[0], S[3], S[1], S[0]])
    paint_row_map(img, 17, 20, [S[0], S[5], S[2], S[0], None, None, None, S[0], S[4], S[2], S[0]])
    paint_row_map(img, 18, 20, [S[0], S[4], S[1], S[0], None, None, None, S[0], S[3], S[1], S[0]])
    paint_row_map(img, 19, 20, [S[0], S[4], S[2], S[0], None, None, None, S[0], S[3], S[1], S[0]])
    paint_row_map(img, 20, 20, [S[0], S[5], S[1], S[0], None, None, None, S[0], S[3], S[1], S[0]])
    paint_row_map(img, 21, 21, [S[0], S[0], None, None, None, None, None, S[0], S[0]])

    return img


def draw_copper_jelly_molds():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    C = RAMPS["orange"]
    DW = RAMPS["darkwood"]
    SH = RAMPS["pavement"][0]

    # 1. Dark wood shelf board in 3/4 top-down view (y=8..14, contact shadow at y=15)
    hline(img, 2, 29, 15, SH)
    hline(img, 1, 30, 8, DW[0])

    # Top plane of shelf board (y=9..11) + front bevel highlight (y=12) + front face (y=13) + bottom outline (y=14)
    for y in (9, 10, 11):
        px(img, 0, y, DW[0])
        px(img, 31, y, DW[0])
        for x in range(1, 31):
            base = DW[4] if x < 10 else (DW[3] if x < 22 else DW[2])
            px(img, x, y, base)

    # Subtle wood grain streaks on visible board areas
    px(img, 1, 10, DW[3])
    px(img, 12, 9, DW[3])
    px(img, 22, 9, DW[2])
    px(img, 30, 10, DW[1])

    # Beveled front top edge of board (y=12)
    px(img, 0, 12, DW[0])
    px(img, 31, 12, DW[0])
    for x in range(1, 31):
        bevel = DW[5] if x < 15 else (DW[4] if x < 25 else DW[3])
        px(img, x, 12, bevel)

    # Vertical front plank thickness (y=13) & bottom outline (y=14)
    px(img, 0, 13, DW[0])
    px(img, 31, 13, DW[0])
    for x in range(1, 31):
        front = DW[2] if x < 16 else DW[1]
        px(img, x, 13, front)
    px(img, 7, 13, DW[3])
    px(img, 18, 13, DW[2])
    hline(img, 1, 30, 14, DW[0])

    # Contact & cast shadows from the three molds onto the board top
    for sx in (11, 12, 21, 22, 29, 30):
        px(img, sx, 11, DW[0])
    px(img, 12, 10, DW[1])
    px(img, 22, 10, DW[1])
    px(img, 30, 10, DW[1])

    # 2. Large shiny copper fluted ring mould upside down (left: x=2..11, y=0..11, 10x12 px)
    # 3/4 round top with sunken center ring dimple
    hline(img, 4, 9, 0, C[0])
    paint_row_map(img, 1, 3, [C[0], C[5], C[5], C[4], C[4], C[3], C[2], C[0]])
    paint_row_map(img, 2, 2, [C[0], C[5], C[4], C[1], C[0], C[2], C[4], C[3], C[1], C[0]])
    paint_row_map(img, 3, 2, [C[0], C[4], C[5], C[5], C[4], C[4], C[3], C[2], C[1], C[0]])
    paint_row_map(img, 4, 2, [C[0], C[5], C[5], C[2], C[5], C[4], C[1], C[3], C[2], C[0]])

    # Fluted ridged sides (y=5..9)
    paint_row_map(img, 5, 2, [C[0], C[5], C[3], C[1], C[5], C[3], C[1], C[3], C[1], C[0]])
    paint_row_map(img, 6, 2, [C[0], C[5], C[3], C[1], C[5], C[3], C[1], C[3], C[1], C[0]])
    paint_row_map(img, 7, 2, [C[0], C[4], C[3], C[1], C[5], C[3], C[1], C[2], C[1], C[0]])
    paint_row_map(img, 8, 2, [C[0], C[4], C[3], C[1], C[4], C[3], C[1], C[2], C[1], C[0]])
    paint_row_map(img, 9, 2, [C[0], C[4], C[2], C[1], C[4], C[3], C[1], C[2], C[1], C[0]])

    # Scalloped 3/4 bottom rim (y=10..11)
    paint_row_map(img, 10, 2, [C[0], C[3], C[2], C[0], C[4], C[3], C[0], C[2], C[1], C[0]])
    paint_row_map(img, 11, 3, [C[0], C[0], DW[0], C[0], C[0], DW[0], C[0], C[0]])

    # 3. Medium shiny copper fluted dome mould upside down (center: x=13..21, y=2..11, 9x10 px)
    # 3/4 round fluted dome top
    hline(img, 15, 19, 2, C[0])
    paint_row_map(img, 3, 14, [C[0], C[5], C[5], C[4], C[3], C[2], C[0]])
    paint_row_map(img, 4, 13, [C[0], C[5], C[4], C[4], C[2], C[3], C[2], C[1], C[0]])
    paint_row_map(img, 5, 13, [C[0], C[5], C[2], C[5], C[4], C[1], C[3], C[1], C[0]])

    # Fluted ridged sides (y=6..9)
    paint_row_map(img, 6, 13, [C[0], C[5], C[1], C[5], C[3], C[1], C[2], C[1], C[0]])
    paint_row_map(img, 7, 13, [C[0], C[4], C[1], C[5], C[3], C[1], C[2], C[1], C[0]])
    paint_row_map(img, 8, 13, [C[0], C[4], C[1], C[4], C[3], C[1], C[2], C[1], C[0]])
    paint_row_map(img, 9, 13, [C[0], C[4], C[1], C[4], C[2], C[1], C[2], C[1], C[0]])

    # Scalloped 3/4 bottom rim (y=10..11)
    paint_row_map(img, 10, 13, [C[0], C[3], C[0], C[4], C[2], C[0], C[2], C[1], C[0]])
    paint_row_map(img, 11, 14, [C[0], DW[0], C[0], C[0], DW[0], C[0], C[0]])

    # 4. Small shiny copper fluted petit mould upside down (right: x=23..29, y=4..11, 7x8 px)
    # 3/4 round top
    hline(img, 24, 28, 4, C[0])
    paint_row_map(img, 5, 23, [C[0], C[5], C[5], C[4], C[3], C[2], C[0]])
    paint_row_map(img, 6, 23, [C[0], C[4], C[5], C[4], C[3], C[1], C[0]])

    # Fluted ridged sides (y=7..9)
    paint_row_map(img, 7, 23, [C[0], C[5], C[2], C[5], C[1], C[2], C[0]])
    paint_row_map(img, 8, 23, [C[0], C[4], C[1], C[4], C[1], C[2], C[0]])
    paint_row_map(img, 9, 23, [C[0], C[4], C[1], C[4], C[1], C[1], C[0]])

    # Scalloped 3/4 bottom rim (y=10..11)
    paint_row_map(img, 10, 23, [C[0], C[3], C[0], C[3], C[0], C[1], C[0]])
    paint_row_map(img, 11, 24, [C[0], DW[0], C[0], DW[0], C[0]])

    return img


def validate_sprite(img, sprite_id, expected_size):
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
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-cone-sugar-break", (32, 32), draw_cone_sugar_break()),
        ("fa-market-copper-jelly-molds", (32, 16), draw_copper_jelly_molds()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()