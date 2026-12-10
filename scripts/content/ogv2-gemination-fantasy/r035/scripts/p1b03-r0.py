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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = {
    (int(h.lstrip("#")[0:2], 16), int(h.lstrip("#")[2:4], 16), int(h.lstrip("#")[4:6], 16))
    for shades in PALETTE.values()
    for h in shades
}


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return hex_to_rgba(PALETTE[ramp][idx])


def apply_token_grid(img: Image.Image, grid_rows: list[str], token_map: dict[str, tuple[int, int, int, int]]) -> None:
    w, h = img.size
    if len(grid_rows) != h:
        raise ValueError(f"Expected {h} rows, got {len(grid_rows)}")
    for y, row in enumerate(grid_rows):
        tokens = row.split()
        if len(tokens) != w:
            raise ValueError(f"Row {y} expected {w} tokens, got {len(tokens)}")
        for x, tok in enumerate(tokens):
            if tok != "..":
                img.putpixel((x, y), token_map[tok])


def hspan(draw: ImageDraw.ImageDraw, y: int, x0: int, x1: int, color: tuple[int, int, int, int]) -> None:
    if x0 <= x1:
        draw.line([(x0, y), (x1, y)], fill=color)


def draw_violet_pigment_sack() -> Image.Image:
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    tokens = {
        "S0": col("ink", 0),       # #1a1226 contact shadow core
        "S1": col("pavement", 0),  # #2a2640 contact shadow outer
        "O0": col("yellow", 0),    # #4a3020 ochre outline
        "O1": col("yellow", 1),    # #7a5420 ochre shadow
        "O2": col("yellow", 2),    # #aa8024 ochre midtone
        "O3": col("yellow", 3),    # #d4ac38 ochre light
        "O4": col("yellow", 4),    # #ecd060 ochre highlight
        "V0": col("ink", 1),       # #2b203f violet dark outline
        "V1": col("rooftile", 1),  # #562945 deep rich purple shadow
        "V2": col("pink", 1),      # #6a3050 warm plum-violet mid-dark
        "V3": col("navy", 4),      # #5a68a8 vivid violet midtone
        "V4": col("navy", 5),      # #8690c4 bright violet-lavender light
        "V5": col("white", 3),     # #d0ccd4 pale violet peak highlight
    }
    grid = [
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ".. .. .. .. .. .. .. V0 V0 .. .. .. .. .. .. ..",
        ".. .. .. .. O0 O0 V0 V4 V3 V0 O0 O0 .. .. .. ..",
        ".. .. .. O0 O2 O1 V4 V5 V3 V2 V1 O1 O0 .. .. ..",
        ".. .. O0 O3 V2 V4 V5 V4 V3 V2 V1 V0 O2 O0 .. ..",
        ".. .. O0 O4 O2 V3 V4 V3 V2 V2 V1 O1 O2 O0 .. ..",
        ".. .. O0 O3 O4 O3 O1 V4 V3 V1 O2 O2 O1 O0 .. ..",
        ".. .. O0 O1 O2 O1 V2 V4 V3 V1 O1 O1 O1 O0 .. ..",
        ".. O0 O3 O4 O3 O2 V2 V4 V3 V1 O2 O2 O1 O1 O0 ..",
        ".. O0 O3 O4 O4 O3 O2 V3 V2 V1 O2 O2 O1 O1 O0 ..",
        ".. O0 O3 O4 O3 O3 O2 V3 V1 O1 O2 O2 O1 O1 O0 ..",
        ".. O0 O2 O3 O3 O2 O2 V2 V1 O2 O1 O2 O1 O1 O0 ..",
        ".. O0 O2 O2 O3 O2 O2 V2 O1 O2 O1 O1 O1 O1 O0 ..",
        ".. .. O0 O1 O2 O2 O1 O1 O1 O1 O1 O1 O1 O0 .. ..",
        ".. .. S1 S0 O0 O0 O0 O0 O0 O0 O0 O0 S0 S1 .. ..",
        ".. .. .. .. S1 S0 S0 S0 S0 S0 S0 S1 .. .. .. ..",
    ]
    apply_token_grid(img, grid, tokens)
    return img


def draw_cream_skimming_crock() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Glass, liquid, clay, and shadow colors
    g0 = col("glass", 0)      # #0e1630 glass outline
    g1 = col("glass", 1)      # #162a4a deep glass shadow
    g2 = col("glass", 2)      # #224868 dark glass
    g3 = col("glass", 3)      # #346a86 mid-dark glass
    g4 = col("glass", 4)      # #5490a8 mid-light glass
    g5 = col("glass", 5)      # #86b8c8 light glass
    g6 = col("glass", 6)      # #c4e0e4 bright glass rim
    gw = col("coolwhite", 5)  # #eef2f2 rim glint
    sp = col("white", 6)      # #fcfaf4 crisp specular

    c2 = col("cream", 2)      # #ab9a78 cream right shadow
    c3 = col("cream", 3)      # #cdbd92 cream shaded
    c4 = col("cream", 4)      # #e4d6a8 cream mid
    c5 = col("cream", 5)      # #f2e8c4 cream light
    c6 = col("cream", 6)      # #faf3dc cream highlight

    a1 = col("orange", 1)     # #783420 dark amber shadow
    a2 = col("orange", 2)     # #a85420 deep amber
    a3 = col("orange", 3)     # #d07a2c mid amber
    a4 = col("orange", 4)     # #e8a448 golden amber
    a5 = col("orange", 5)     # #f6cc7c glowing amber highlight

    f0 = col("foliage", 0)    # #0e2024 darkest green shadow
    f1 = col("foliage", 1)    # #163428 dark green mid
    f2 = col("foliage", 2)    # #204c2c dark green lit
    f3 = col("foliage", 3)    # #2f6a36 dark green left highlight

    b0 = col("brick", 0)      # #2e1830 clay tap outline
    b1 = col("brick", 1)      # #4a2236 clay nozzle opening
    b2 = col("brick", 2)      # #6b2c2b clay dark shadow
    b3 = col("brick", 3)      # #893437 clay mid-dark
    b4 = col("brick", 4)      # #a8503e clay terracotta mid
    b5 = col("brick", 5)      # #c47452 clay light
    b6 = col("brick", 6)      # #dc9c74 clay highlight

    s0 = col("asphalt", 0)    # #1c1a2c contact shadow core
    s1 = col("asphalt", 1)    # #2a2838 contact shadow soft edge

    # 1. Opaque contact shadow beneath crock base and tap
    hspan(draw, 28, 6, 22, s1)
    hspan(draw, 28, 8, 20, s0)
    hspan(draw, 29, 5, 23, s1)
    hspan(draw, 29, 7, 21, s0)
    hspan(draw, 29, 25, 27, s1)
    hspan(draw, 30, 7, 21, s1)
    hspan(draw, 30, 9, 19, s0)

    # 2. Flared glass mouth in 3/4 top-down view (y=2..9, x=3..25)
    # y=2: back top outline of flared rim
    hspan(draw, 2, 9, 19, g0)

    # y=3: upper back curve of flared lip
    hspan(draw, 3, 6, 8, g0)
    hspan(draw, 3, 9, 13, gw)
    hspan(draw, 3, 14, 17, g6)
    hspan(draw, 3, 18, 19, g5)
    hspan(draw, 3, 20, 22, g0)

    # y=4: flared rim opening revealing inner glass throat
    hspan(draw, 4, 4, 5, g0)
    hspan(draw, 4, 6, 7, gw)
    img.putpixel((8, 4), g6)
    hspan(draw, 4, 9, 12, g2)
    hspan(draw, 4, 13, 16, g3)
    hspan(draw, 4, 17, 20, g4)
    hspan(draw, 4, 21, 22, g5)
    hspan(draw, 4, 23, 24, g0)

    # y=5: widest ellipse row of flared mouth (x=3..25)
    img.putpixel((3, 5), g0)
    img.putpixel((4, 5), gw)
    img.putpixel((5, 5), g6)
    hspan(draw, 5, 6, 10, g2)
    hspan(draw, 5, 11, 15, g3)
    hspan(draw, 5, 16, 20, g4)
    hspan(draw, 5, 21, 22, g5)
    img.putpixel((23, 5), g4)
    img.putpixel((24, 5), g2)
    img.putpixel((25, 5), g0)

    # y=6: looking down through open mouth onto top of settled cream
    img.putpixel((3, 6), g0)
    img.putpixel((4, 6), gw)
    img.putpixel((5, 6), g5)
    hspan(draw, 6, 6, 8, g3)
    hspan(draw, 6, 9, 13, c5)
    hspan(draw, 6, 14, 17, c4)
    hspan(draw, 6, 18, 19, c3)
    hspan(draw, 6, 20, 22, g4)
    img.putpixel((23, 6), g4)
    img.putpixel((24, 6), g2)
    img.putpixel((25, 6), g0)

    # y=7: front inner mouth & front glass lip curving inward
    img.putpixel((4, 7), g0)
    hspan(draw, 7, 5, 6, g6)
    hspan(draw, 7, 7, 8, gw)
    hspan(draw, 7, 9, 14, c6)
    hspan(draw, 7, 15, 19, c4)
    hspan(draw, 7, 20, 21, g5)
    hspan(draw, 7, 22, 23, g3)
    img.putpixel((24, 7), g0)

    # y=8: front thick rolled glass lip of flared mouth
    img.putpixel((5, 8), g0)
    hspan(draw, 8, 6, 8, g6)
    hspan(draw, 8, 9, 14, gw)
    hspan(draw, 8, 15, 19, g5)
    hspan(draw, 8, 20, 22, g3)
    img.putpixel((23, 8), g0)

    # y=9: pinched glass neck directly beneath flared mouth
    img.putpixel((6, 9), g0)
    img.putpixel((7, 9), g5)
    img.putpixel((8, 9), gw)
    hspan(draw, 9, 9, 14, g3)
    hspan(draw, 9, 15, 19, g2)
    hspan(draw, 9, 20, 21, g1)
    img.putpixel((22, 9), g0)

    # y=10: glass shoulder widening onto 3/4 top surface of cream layer
    img.putpixel((5, 10), g0)
    img.putpixel((6, 10), g5)
    img.putpixel((7, 10), gw)
    hspan(draw, 10, 8, 13, c5)
    hspan(draw, 10, 14, 18, c4)
    hspan(draw, 10, 19, 21, c3)
    img.putpixel((22, 10), g2)
    img.putpixel((23, 10), g0)

    # y=11: upper crock shoulder & top cream meniscus ring
    img.putpixel((4, 11), g0)
    img.putpixel((5, 11), g6)
    img.putpixel((6, 11), c5)
    hspan(draw, 11, 7, 8, sp)
    hspan(draw, 11, 9, 15, c6)
    hspan(draw, 11, 16, 20, c5)
    hspan(draw, 11, 21, 22, c3)
    img.putpixel((23, 11), g2)
    img.putpixel((24, 11), g0)

    # 3. Wide clear glass body walls (y=12..25, x=4..24)
    for y in range(12, 26):
        img.putpixel((4, y), g0)
        img.putpixel((24, y), g0)
        img.putpixel((5, y), g5 if y < 22 else g4)
        img.putpixel((23, y), g2 if y < 22 else g1)

    # Band 1: Level Cream band (y=12..16)
    for y in range(12, 17):
        img.putpixel((6, y), c4)
        img.putpixel((7, y), sp if y <= 14 else c6)
        img.putpixel((8, y), c6)
        hspan(draw, y, 9, 13, c5)
        hspan(draw, y, 14, 17, c4)
        hspan(draw, y, 18, 20, c3)
        hspan(draw, y, 21, 22, c2)

    # Band 2: Level Amber band (y=17..21)
    # Level meniscus interface at y=17
    img.putpixel((6, 17), a3)
    img.putpixel((7, 17), sp)
    hspan(draw, 17, 8, 14, a5)
    hspan(draw, 17, 15, 18, a4)
    hspan(draw, 17, 19, 20, a3)
    hspan(draw, 17, 21, 22, a2)

    for y in range(18, 22):
        img.putpixel((6, y), a2)
        img.putpixel((7, y), sp if y == 18 else a5)
        img.putpixel((8, y), a5)
        hspan(draw, y, 9, 13, a4)
        hspan(draw, y, 14, 17, a3)
        hspan(draw, y, 18, 20, a2)
        hspan(draw, y, 21, 22, a1)

    # Band 3: Level Dark Green band (y=22..26)
    # Level meniscus interface at y=22
    img.putpixel((6, 22), f1)
    hspan(draw, 22, 7, 13, f3)
    hspan(draw, 22, 14, 18, f2)
    hspan(draw, 22, 19, 22, f1)

    for y in range(23, 26):
        img.putpixel((6, y), f1)
        img.putpixel((7, y), g5 if y in (23, 24) else f3)
        img.putpixel((8, y), f3)
        hspan(draw, y, 9, 13, f2)
        hspan(draw, y, 14, 17, f1)
        hspan(draw, y, 18, 22, f0)

    # y=26: lower rounded dark green resting on thick clear glass base
    img.putpixel((5, 26), g0)
    img.putpixel((6, 26), g4)
    img.putpixel((7, 26), g5)
    hspan(draw, 26, 8, 12, f2)
    hspan(draw, 26, 13, 16, f1)
    hspan(draw, 26, 17, 20, f0)
    hspan(draw, 26, 21, 22, g2)
    img.putpixel((23, 26), g0)

    # y=27..28: thick clear glass bottom rim and base outline
    img.putpixel((6, 27), g0)
    hspan(draw, 27, 7, 8, g6)
    hspan(draw, 27, 9, 14, g5)
    hspan(draw, 27, 15, 18, g3)
    hspan(draw, 27, 19, 21, g2)
    img.putpixel((22, 27), g0)
    hspan(draw, 28, 8, 20, g0)

    # 4. Short terracotta clay tap near the base (x=19..28, y=19..26)
    # Small clay T-plug valve on top (y=19..21)
    hspan(draw, 19, 24, 26, b0)
    img.putpixel((23, 20), b0)
    img.putpixel((24, 20), b6)
    img.putpixel((25, 20), b5)
    img.putpixel((26, 20), b3)
    img.putpixel((27, 20), b0)
    img.putpixel((24, 21), b0)
    img.putpixel((25, 21), b4)
    img.putpixel((26, 21), b0)

    # Tap mounting collar & short barrel top outline (y=21)
    hspan(draw, 21, 20, 23, b0)
    img.putpixel((27, 21), b0)

    # Tap upper lit row (y=22)
    img.putpixel((19, 22), b0)
    img.putpixel((20, 22), b5)
    img.putpixel((21, 22), b6)
    img.putpixel((22, 22), b5)
    img.putpixel((23, 22), b6)
    img.putpixel((24, 22), b6)
    img.putpixel((25, 22), b5)
    img.putpixel((26, 22), b5)
    img.putpixel((27, 22), b3)
    img.putpixel((28, 22), b0)

    # Tap mid barrel row (y=23)
    img.putpixel((19, 23), b0)
    img.putpixel((20, 23), b5)
    img.putpixel((21, 23), b4)
    img.putpixel((22, 23), b3)
    img.putpixel((23, 23), b5)
    hspan(draw, 23, 24, 26, b4)
    img.putpixel((27, 23), b3)
    img.putpixel((28, 23), b0)

    # Tap shaded lower barrel & downward spout bend (y=24)
    img.putpixel((19, 24), b0)
    img.putpixel((20, 24), b3)
    hspan(draw, 24, 21, 24, b2)
    img.putpixel((25, 24), b0)
    img.putpixel((26, 24), b4)
    img.putpixel((27, 24), b2)
    img.putpixel((28, 24), b0)

    # Collar/barrel bottom outline & short downward nozzle tip (y=25..26)
    hspan(draw, 25, 20, 25, b0)
    img.putpixel((26, 25), b3)
    img.putpixel((27, 25), b1)
    img.putpixel((28, 25), b0)
    hspan(draw, 26, 26, 28, b0)

    return img


def draw_pumice_rubbing_block() -> Image.Image:
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    tokens = {
        "P0": col("ibushi", 0),   # #1f1c2e pumice dark outline & deepest pit
        "P1": col("ibushi", 1),   # #302e42 deep pit shadow
        "P2": col("ibushi", 2),   # #464558 pit interior shadow
        "P3": col("ibushi", 3),   # #5f5f70 dark gray pumice shade
        "P4": col("ibushi", 4),   # #7c7d88 shaded gray / small pores
        "P5": col("ibushi", 5),   # #9c9ca0 mid pale gray front
        "P6": col("ibushi", 6),   # #bdbcb6 pale gray pumice body
        "P7": col("ibushi", 7),   # #dcd9cc light pale gray top & pit catch-lights
        "P8": col("white", 4),    # #e4e0e2 crisp top-left crest highlight
        "S0": col("asphalt", 0),  # #1c1a2c contact shadow core
        "S1": col("asphalt", 1),  # #2a2838 contact shadow soft end
    }
    grid = [
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
        ".. .. P0 P0 P0 .. .. .. .. .. .. P0 P0 P0 .. ..",
        ".. P0 P8 P7 P6 P0 .. .. .. .. P0 P7 P7 P6 P0 ..",
        ".. P0 P8 P7 P6 P5 P0 P0 P0 P0 P6 P7 P7 P6 P0 ..",
        ".. P0 P7 P6 P6 P5 P5 P6 P6 P7 P7 P6 P6 P5 P0 ..",
        ".. P0 P8 P1 P2 P7 P5 P5 P6 P6 P7 P0 P1 P6 P0 ..",
        ".. P0 P6 P2 P3 P6 P7 P0 P1 P7 P5 P2 P3 P4 P0 ..",
        ".. P0 P6 P7 P6 P5 P5 P2 P3 P5 P5 P6 P5 P4 P0 ..",
        ".. P0 P6 P5 P4 P5 P5 P7 P6 P5 P4 P5 P4 P3 P0 ..",
        ".. P0 P5 P5 P5 P5 P4 P5 P5 P4 P4 P4 P3 P3 P0 ..",
        ".. P0 P5 P4 P5 P4 P4 P4 P4 P4 P3 P4 P3 P3 P0 ..",
        ".. P0 P4 P4 P4 P3 P3 P3 P3 P3 P3 P3 P2 P2 P0 ..",
        ".. P0 P0 P0 P0 P0 P0 P0 P0 P0 P0 P0 P0 P0 P0 ..",
        ".. .. S1 S0 S0 S0 S0 S0 S0 S0 S0 S0 S0 S1 .. ..",
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",
    ]
    apply_token_grid(img, grid, tokens)
    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})")


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-violet-pigment-sack", (16, 16), draw_violet_pigment_sack()),
        ("fa-cream-skimming-crock", (32, 32), draw_cream_skimming_crock()),
        ("fa-pumice-rubbing-block", (16, 16), draw_pumice_rubbing_block()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()