import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE_RAW = {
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
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE_RAW.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    (rgba[0], rgba[1], rgba[2]) for shades in PAL.values() for rgba in shades
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect(
    img: Image.Image,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    color: tuple[int, int, int, int],
) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def draw_outlined_curve(
    img: Image.Image,
    points_with_colors: list[tuple[int, int, tuple[int, int, int, int]]],
    outline_color: tuple[int, int, int, int],
    skip_outline: set[tuple[int, int]] | None = None,
) -> None:
    if skip_outline is None:
        skip_outline = set()
    for x, y, _ in points_with_colors:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in skip_outline:
                px(img, nx, ny, outline_color)
    for x, y, col in points_with_colors:
        px(img, x, y, col)


def build_sled_runner_coat_chest() -> Image.Image:
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    K = PAL["kuro"]
    G = PAL["green"]
    M = PAL["midori"]
    Y = PAL["yellow"]
    R = PAL["red"]
    W = PAL["white"]
    C = PAL["cream"]
    PV = PAL["pavement"]
    INK = PAL["ink"]

    # Ground contact shadow beneath front & back sled runners
    hline(img, 5, 42, 30, PV[1])
    hline(img, 7, 40, 30, PV[0])
    hline(img, 10, 37, 30, INK[0])
    hline(img, 4, 43, 29, PV[1])
    hline(img, 7, 40, 27, PV[0])
    hline(img, 9, 38, 26, PV[0])

    # Back sled runner (offset higher for 3/4 depth)
    hline(img, 8, 39, 24, K[0])
    hline(img, 8, 24, 25, K[2])
    hline(img, 25, 39, 25, K[1])
    hline(img, 8, 39, 26, K[0])

    back_left_curl = [
        (8, 25, K[2]),
        (7, 25, K[2]),
        (6, 24, K[2]),
        (5, 23, K[2]),
        (4, 22, K[2]),
        (4, 21, K[3]),
        (4, 20, K[3]),
        (4, 19, K[3]),
        (5, 18, K[4]),
        (6, 18, K[3]),
        (7, 19, K[2]),
    ]
    back_right_curl = [
        (47 - x, y, K[2] if col in (K[3], K[4]) else K[1])
        for (x, y, col) in back_left_curl
    ]
    draw_outlined_curve(img, back_left_curl, K[0])
    draw_outlined_curve(img, back_right_curl, K[0])

    # Front sled runner rail
    hline(img, 7, 40, 27, K[0])
    hline(img, 7, 16, 28, K[5])
    hline(img, 17, 29, 28, K[4])
    hline(img, 30, 40, 28, K[3])
    hline(img, 7, 40, 29, K[0])

    # Vertical mounting struts connecting chest bottom to front runner
    for sx, shade in ((13, K[4]), (24, K[3]), (34, K[2])):
        vline(img, sx - 1, 25, 27, K[0])
        vline(img, sx, 25, 27, shade)
        vline(img, sx + 1, 25, 27, K[0])
        px(img, sx, 26, K[5] if sx < 30 else K[4])

    # Front curled runner tips (swan-neck scrolls on both ends)
    front_left_curl = [
        (7, 28, K[5]),
        (6, 28, K[5]),
        (5, 27, K[5]),
        (4, 27, K[4]),
        (3, 26, K[4]),
        (2, 25, K[5]),
        (2, 24, K[5]),
        (2, 23, K[5]),
        (2, 22, K[6]),
        (3, 21, K[6]),
        (4, 20, K[6]),
        (5, 20, K[5]),
        (6, 21, K[4]),
        (6, 22, K[4]),
        (5, 22, K[3]),
    ]
    front_right_curl = []
    for x, y, col in front_left_curl:
        if col == K[6]:
            rcol = K[4] if y > 20 else K[5]
        elif col == K[5]:
            rcol = K[3]
        else:
            rcol = K[2]
        front_right_curl.append((47 - x, y, rcol))

    # Iron tie-scroll braces joining curls to chest base corners
    hline(img, 3, 9, 24, K[0])
    hline(img, 3, 9, 25, K[3])
    hline(img, 3, 9, 26, K[0])
    hline(img, 38, 44, 24, K[0])
    hline(img, 38, 44, 25, K[2])
    hline(img, 38, 44, 26, K[0])

    draw_outlined_curve(img, front_left_curl, K[0])
    draw_outlined_curve(img, front_right_curl, K[0])

    # Open green chest lid tilted up at the back (y=1..10, x=9..38)
    hline(img, 11, 36, 1, G[0])
    px(img, 10, 2, G[0])
    hline(img, 11, 19, 2, G[5])
    hline(img, 20, 29, 2, G[4])
    hline(img, 30, 36, 2, G[3])
    px(img, 37, 2, G[0])

    rect(img, 9, 3, 38, 10, G[0])
    # Lid side frames
    vline(img, 10, 3, 9, G[4])
    vline(img, 11, 3, 9, G[3])
    vline(img, 36, 3, 9, G[2])
    vline(img, 37, 3, 9, M[2])
    # Recessed inner lid panel framing the coat
    rect(img, 12, 4, 35, 9, M[1])
    rect(img, 13, 4, 25, 8, M[2])
    hline(img, 12, 35, 4, M[0])
    hline(img, 12, 35, 6, M[0])
    vline(img, 12, 4, 9, M[0])
    # Brass corner brackets on open lid
    px(img, 10, 2, Y[4])
    px(img, 11, 2, Y[5])
    px(img, 10, 3, Y[3])
    px(img, 11, 3, Y[4])
    px(img, 36, 2, Y[3])
    px(img, 37, 2, Y[2])
    px(img, 36, 3, Y[2])
    px(img, 37, 3, Y[1])

    # Squat green chest body: 3/4 top rim & interior cavity (y=10..16)
    rect(img, 9, 10, 38, 24, G[0])
    # Left & right chest top side walls
    vline(img, 10, 10, 16, G[5])
    px(img, 10, 10, G[4])
    vline(img, 11, 10, 15, G[0])
    vline(img, 36, 10, 15, G[0])
    vline(img, 37, 10, 16, G[3])
    px(img, 37, 10, G[2])

    # Front rim top bevel
    hline(img, 10, 19, 16, G[5])
    hline(img, 20, 28, 16, G[4])
    hline(img, 29, 37, 16, G[3])

    # Front face of squat green chest (y=17..23, x=10..37)
    rect(img, 10, 17, 22, 20, G[3])
    rect(img, 23, 17, 31, 20, G[2])
    rect(img, 32, 17, 37, 20, M[2])
    hline(img, 11, 20, 17, G[4])
    hline(img, 15, 20, 19, M[4])
    # Horizontal plank groove on front face
    hline(img, 10, 25, 20, M[1])
    hline(img, 26, 37, 20, M[0])
    # Lower plank on front face
    rect(img, 10, 21, 19, 23, G[2])
    rect(img, 20, 21, 29, 23, M[2])
    rect(img, 30, 21, 37, 23, M[1])
    hline(img, 11, 18, 21, G[3])

    # Brass chest straps & central keyhole plate
    for sx, light_side in ((13, True), (34, False)):
        px(img, sx, 16, Y[4] if light_side else Y[3])
        px(img, sx + 1, 16, Y[3] if light_side else Y[2])
        for sy in range(17, 24):
            c_left = Y[3] if light_side else Y[2]
            c_right = Y[2] if light_side else Y[1]
            if sy == 23:
                c_left = Y[1] if light_side else Y[0]
                c_right = Y[0]
            px(img, sx, sy, c_left)
            px(img, sx + 1, sy, c_right)
        px(img, sx, 18, Y[5] if light_side else Y[3])
        px(img, sx, 22, Y[4] if light_side else Y[2])

    # Central brass lock escutcheon
    rect(img, 20, 17, 23, 20, Y[2])
    hline(img, 20, 22, 17, Y[4])
    vline(img, 20, 17, 19, Y[4])
    vline(img, 23, 18, 20, Y[0])
    hline(img, 21, 23, 20, Y[0])
    px(img, 21, 18, M[0])
    px(img, 22, 18, M[0])
    px(img, 21, 19, M[0])

    # Folded red coat inside open chest (x=12..34, y=7..15)
    # Upper folded coat mound (left & middle)
    hline(img, 14, 24, 7, R[0])
    px(img, 13, 8, R[0])
    px(img, 25, 8, R[0])
    hline(img, 14, 19, 8, R[5])
    hline(img, 20, 23, 8, R[4])
    px(img, 24, 8, R[3])

    px(img, 12, 9, R[0])
    hline(img, 13, 17, 9, R[5])
    hline(img, 18, 22, 9, R[4])
    hline(img, 23, 25, 9, R[3])

    px(img, 12, 10, R[0])
    hline(img, 13, 18, 10, R[4])
    hline(img, 19, 24, 10, R[3])
    px(img, 25, 10, R[2])

    # Fold crease separating upper & lower folds
    px(img, 12, 11, R[0])
    hline(img, 13, 16, 11, R[2])
    hline(img, 17, 23, 11, R[1])
    hline(img, 24, 25, 11, R[2])

    # Lower folded layer tucked inside front rim
    px(img, 12, 12, R[0])
    hline(img, 13, 19, 12, R[5])
    hline(img, 20, 24, 12, R[4])
    px(img, 25, 12, R[2])

    px(img, 12, 13, R[0])
    hline(img, 13, 18, 13, R[4])
    hline(img, 19, 24, 13, R[3])
    px(img, 25, 13, R[2])

    px(img, 12, 14, R[0])
    hline(img, 13, 17, 14, R[3])
    hline(img, 18, 24, 14, R[2])
    px(img, 25, 14, R[1])

    hline(img, 12, 25, 15, R[1])
    px(img, 12, 15, R[0])
    px(img, 25, 15, R[0])

    # Folded lapel seam & brass coat buttons
    px(img, 16, 8, R[2])
    px(img, 17, 9, R[1])
    px(img, 18, 10, R[1])
    px(img, 19, 11, R[0])
    px(img, 18, 9, R[5])
    px(img, 19, 10, R[5])
    px(img, 20, 10, Y[4])
    px(img, 21, 13, Y[3])

    # Right coat sleeve folding forward & spilling over front chest rim
    hline(img, 27, 32, 8, R[0])
    px(img, 26, 9, R[0])
    hline(img, 27, 29, 9, R[4])
    hline(img, 30, 32, 9, R[3])
    px(img, 33, 9, R[0])

    for sy in range(10, 14):
        px(img, 26, sy, R[0])
        px(img, 27, sy, R[5] if sy < 12 else R[4])
        px(img, 28, sy, R[4])
        hline(img, 29, 31, sy, R[3])
        hline(img, 32, 33, sy, R[2])
        px(img, 34, sy, R[0])

    # Sleeve bending over front rim (y=14..18, x=26..32)
    px(img, 26, 14, R[0])
    hline(img, 27, 29, 14, R[5])
    hline(img, 30, 31, 14, R[3])
    px(img, 32, 14, R[1])
    px(img, 33, 14, R[0])

    for sy in (15, 16):
        px(img, 26, sy, R[0])
        hline(img, 27, 29, sy, R[5])
        px(img, 30, sy, R[4])
        px(img, 31, sy, R[2])
        px(img, 32, sy, R[0])

    for sy in (17, 18):
        px(img, 26, sy, R[0])
        hline(img, 27, 28, sy, R[4])
        hline(img, 29, 30, sy, R[3])
        px(img, 31, sy, R[2])
        px(img, 32, sy, R[0])

    # Contact/drop shadow cast by spilling sleeve & fur cuff onto chest front
    vline(img, 34, 19, 22, M[0])
    vline(img, 33, 17, 18, M[0])
    hline(img, 26, 33, 23, G[0])
    px(img, 25, 22, M[0])

    # Fluffy fur cuff spilling over the front (x=25..33, y=18..23)
    cuff_rows = {
        18: [
            (26, C[1]), (27, W[6]), (28, W[6]), (29, C[6]),
            (30, C[5]), (31, C[3]), (32, C[0]),
        ],
        19: [
            (25, C[1]), (26, W[6]), (27, W[6]), (28, C[5]), (29, W[6]),
            (30, C[3]), (31, C[5]), (32, C[2]), (33, C[0]),
        ],
        20: [
            (25, C[1]), (26, C[6]), (27, C[4]), (28, W[6]), (29, C[5]),
            (30, C[4]), (31, C[3]), (32, C[2]), (33, C[0]),
        ],
        21: [
            (25, C[0]), (26, C[4]), (27, C[5]), (28, C[3]), (29, C[4]),
            (30, C[2]), (31, C[3]), (32, C[1]), (33, C[0]),
        ],
        22: [
            (26, C[0]), (27, C[3]), (28, C[2]), (29, C[0]),
            (30, C[2]), (31, C[1]), (32, C[0]),
        ],
        23: [
            (27, C[0]), (28, C[0]), (30, C[0]), (31, C[0]),
        ],
    }
    for cy, entries in cuff_rows.items():
        for cx, col in entries:
            px(img, cx, cy, col)

    return img


def build_icebound_pumpkin_vine() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    GL = PAL["glass"]
    CW = PAL["coolwhite"]
    W = PAL["white"]
    OR = PAL["orange"]
    F = PAL["foliage"]
    PV = PAL["pavement"]

    # Ground contact shadow under shallow ice slab
    hline(img, 3, 27, 14, PV[1])
    hline(img, 5, 25, 14, GL[0])
    hline(img, 7, 23, 15, PV[0])
    px(img, 2, 12, PV[1])
    px(img, 28, 12, PV[1])

    # Shallow clear slab of ice: 3/4 top plane (y=3..9) & beveled front face (y=8..13)
    # Top plane silhouette & fill
    hline(img, 6, 24, 3, GL[1])
    hline(img, 4, 26, 4, GL[4])
    px(img, 4, 4, GL[1])
    px(img, 5, 4, GL[6])
    hline(img, 6, 15, 4, GL[5])
    px(img, 26, 4, GL[1])

    for sy in range(5, 9):
        px(img, 2, sy, GL[1] if sy < 7 else GL[0])
        hline(img, 3, 10, sy, GL[5])
        hline(img, 11, 20, sy, GL[4])
        hline(img, 21, 27, sy, GL[3])
        px(img, 28, sy, GL[0])
        px(img, 3, sy, GL[6] if sy < 8 else CW[5])

    # Diagonal ice sheen streaks across top slab plane
    for ox in (5, 21):
        for step in range(4):
            px(img, ox + step, 8 - step, GL[6])

    # Front vertical & beveled faces of the shallow ice slab (y=8..13)
    # Left chamfered front facet (x=2..5, y=8..12)
    for sy in range(8, 12):
        px(img, 2, sy, GL[0])
        hline(img, 3, 5, sy, GL[5] if sy < 10 else GL[4])
    px(img, 3, 12, GL[0])
    px(img, 4, 12, GL[4])
    px(img, 5, 12, GL[4])
    px(img, 4, 13, GL[0])
    px(img, 5, 13, GL[0])

    # Center front ice wall (x=6..24, y=10..13)
    for sy in range(10, 13):
        hline(img, 6, 11, sy, GL[4])
        hline(img, 12, 19, sy, GL[3])
        hline(img, 20, 24, sy, GL[2])
    hline(img, 6, 24, 13, GL[0])

    # Right chamfered front facet (x=25..28, y=8..12)
    for sy in range(8, 12):
        hline(img, 25, 27, sy, GL[2] if sy < 10 else GL[1])
        px(img, 28, sy, GL[0])
    px(img, 25, 12, GL[1])
    px(img, 26, 12, GL[1])
    px(img, 27, 12, GL[0])
    px(img, 25, 13, GL[0])
    px(img, 26, 13, GL[0])

    # Small ribbed orange pumpkin lying inside the clear slab of ice (x=7..19, y=4..11)
    # Upper pumpkin lobes visible beneath the clear top surface (y=4..8)
    hline(img, 10, 16, 4, OR[2])
    px(img, 11, 4, OR[4])
    px(img, 14, 4, OR[3])

    pumpkin_rows = {
        5: [
            (8, OR[2]), (9, OR[4]), (10, OR[2]), (11, OR[5]), (12, OR[4]),
            (13, OR[1]), (14, OR[4]), (15, OR[3]), (16, OR[1]), (17, OR[3]), (18, OR[1]),
        ],
        6: [
            (7, OR[1]), (8, OR[4]), (9, OR[4]), (10, OR[2]), (11, OR[5]), (12, OR[4]),
            (13, OR[1]), (14, OR[4]), (15, OR[3]), (16, OR[1]), (17, OR[3]), (18, OR[2]), (19, OR[0]),
        ],
        7: [
            (7, OR[1]), (8, OR[4]), (9, OR[3]), (10, OR[1]), (11, OR[4]), (12, OR[4]),
            (13, OR[1]), (14, OR[3]), (15, OR[3]), (16, OR[1]), (17, OR[2]), (18, OR[2]), (19, OR[0]),
        ],
        8: [
            (7, OR[1]), (8, OR[3]), (9, OR[3]), (10, OR[1]), (11, OR[4]), (12, OR[3]),
            (13, OR[1]), (14, OR[3]), (15, OR[2]), (16, OR[1]), (17, OR[2]), (18, OR[1]), (19, OR[0]),
        ],
    }
    for py, entries in pumpkin_rows.items():
        for px_x, col in entries:
            px(img, px_x, py, col)

    # Lower pumpkin belly seen refracted through the front ice wall (y=10..11)
    submerged_rows = {
        10: [
            (8, GL[4]), (9, OR[2]), (10, GL[5]), (11, OR[3]), (12, OR[2]),
            (13, OR[1]), (14, OR[2]), (15, GL[4]), (16, OR[1]), (17, OR[1]), (18, GL[3]),
        ],
        11: [
            (10, OR[1]), (11, OR[2]), (12, GL[4]), (13, OR[1]),
            (14, OR[2]), (15, OR[1]), (16, GL[3]),
        ],
    }
    for py, entries in submerged_rows.items():
        for px_x, col in entries:
            px(img, px_x, py, col)

    # Ice slab top-front bevel edge & specular glints passing across the encased pumpkin
    hline(img, 3, 5, 8, W[6])
    hline(img, 6, 11, 9, CW[5])
    px(img, 12, 9, GL[6])
    px(img, 13, 9, OR[3])
    px(img, 13, 10, GL[6])
    px(img, 14, 9, GL[6])
    hline(img, 15, 24, 9, GL[6])
    hline(img, 25, 27, 8, GL[5])

    # Surface ice refraction glints & internal vertical frost lines
    px(img, 8, 6, W[6])
    px(img, 9, 5, GL[6])
    px(img, 17, 7, GL[6])
    px(img, 18, 6, CW[4])
    px(img, 7, 11, GL[5])
    px(img, 7, 12, GL[5])
    px(img, 21, 10, GL[4])
    px(img, 21, 11, GL[4])

    # Shadow cast by overarching green vine onto the top ice plane
    hline(img, 18, 24, 5, GL[3])
    hline(img, 20, 25, 6, GL[3])

    # Fractured ice crystals around where the stem bursts through the top
    px(img, 11, 4, W[6])
    px(img, 11, 5, GL[6])
    px(img, 12, 5, W[6])
    px(img, 15, 5, W[6])
    px(img, 16, 4, W[6])
    px(img, 16, 5, GL[6])

    # Thick green stem breaking out of the pumpkin/ice top and curling over the right end
    stem_core = [
        # Rooted base emerging through the top ice breach
        (13, 4, F[5]), (14, 4, F[3]),
        (14, 3, F[5]), (15, 3, F[3]),
        (15, 2, F[6]), (16, 2, F[4]),
        # Thick arch rising above the ice slab
        (16, 1, F[6]), (17, 1, F[6]), (17, 2, F[4]),
        (18, 1, F[6]), (18, 2, F[4]),
        (19, 1, F[5]), (19, 2, F[3]),
        (20, 1, F[5]), (20, 2, F[3]),
        (21, 2, F[5]), (21, 3, F[3]),
        (22, 2, F[5]), (22, 3, F[4]),
        (23, 2, F[5]), (23, 3, F[3]),
        (24, 3, F[5]), (24, 4, F[3]),
        (25, 3, F[5]), (25, 4, F[3]),
        # Draping & curling thickly over the right end of the ice slab
        (26, 4, F[5]), (26, 5, F[3]),
        (27, 4, F[4]), (27, 5, F[3]), (27, 6, F[2]),
        (28, 5, F[4]), (28, 6, F[3]), (28, 7, F[2]),
        (29, 6, F[4]), (29, 7, F[3]), (29, 8, F[3]), (29, 9, F[2]),
        (28, 9, F[3]), (28, 10, F[2]),
        (27, 10, F[3]),
        (26, 10, F[3]), (26, 9, F[4]),
        (25, 9, F[4]),
        (26, 8, F[5]),
    ]
    draw_outlined_curve(
        img,
        stem_core,
        F[0],
        skip_outline={(13, 5), (14, 5)},
    )
    # Blend stem base cleanly into pumpkin crown & ice breach chips
    px(img, 12, 5, W[6])
    px(img, 13, 5, F[4])
    px(img, 14, 5, F[2])
    px(img, 15, 5, W[6])

    return img


def build_fur_lined_reading_tub() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    CR = PAL["cream"]
    CD = PAL["cedar"]
    WD = PAL["wood"]
    R = PAL["red"]
    W = PAL["white"]
    CW = PAL["coolwhite"]
    PV = PAL["pavement"]
    INK = PAL["ink"]

    def y_bot(x: int) -> int:
        norm = (x - 15.5) / 12.0
        val = max(0.0, 1.0 - norm * norm)
        return 24 + int(round(4.0 * math.sqrt(val)))

    # Ground contact shadow hugging the round base of the birch tub
    hline(img, 8, 23, 30, PV[1])
    hline(img, 10, 21, 30, PV[0])
    hline(img, 6, 25, 29, PV[1])
    hline(img, 8, 23, 29, PV[0])
    hline(img, 11, 20, 29, INK[0])
    hline(img, 5, 26, 28, PV[0])

    # Round birch tub exterior staves, lenticels & lower hoop band (x=4..27)
    for x in range(4, 28):
        yb = y_bot(x)
        y_start = 11 if (x <= 9 or x >= 22) else 15
        for y in range(y_start, yb + 1):
            if x == 4 or x == 27 or y == yb:
                col = WD[0]
            else:
                if x == 5:
                    col = CR[4]
                elif x <= 9:
                    col = CR[6] if y < 18 and x in (6, 7) else CR[5]
                elif x <= 14:
                    col = CR[5]
                elif x <= 18:
                    col = CR[4]
                elif x <= 21:
                    col = CD[5]
                elif x <= 24:
                    col = CR[2]
                else:
                    col = CD[2]

                # Vertical stave grooves
                if x in (8, 12, 16, 20, 24):
                    if x <= 12:
                        col = CR[3]
                    elif x <= 20:
                        col = CD[3]
                    else:
                        col = CD[1]

                # Curved dark barrel hoop wrapping the lower round base
                if y == yb - 2:
                    if x <= 13:
                        col = WD[2]
                    elif x <= 20:
                        col = WD[1]
                    else:
                        col = WD[0]
                elif y == yb - 3:
                    if x <= 12:
                        col = CD[3]
                    elif x <= 20:
                        col = WD[2]
                    else:
                        col = WD[1]
            px(img, x, y, col)

    # Characteristic horizontal dark birch-bark lenticel markings
    lenticels = [
        (6, 17, WD[2]), (7, 17, WD[2]),
        (5, 21, WD[1]), (6, 21, WD[2]),
        (9, 19, CD[2]),
        (10, 24, WD[2]), (11, 24, WD[2]),
        (17, 24, WD[1]), (18, 24, WD[1]),
        (22, 18, WD[1]), (23, 18, WD[1]),
        (25, 21, WD[0]), (26, 21, WD[1]),
    ]
    for lx, ly, lcol in lenticels:
        px(img, lx, ly, lcol)

    # Inner concave fleece-lined backrest wall (x=6..25, y=5..14)
    for y in range(5, 15):
        x_lo = 9 if y <= 5 else (7 if y <= 8 else 6)
        x_hi = 22 if y <= 5 else (24 if y <= 8 else 25)
        for x in range(x_lo, x_hi + 1):
            # Concave interior catches top-left light on its right-facing inner curve
            if x <= 10:
                col = CW[2]
            elif x <= 13:
                col = CW[3]
            elif x <= 17:
                col = W[5]
            elif x <= 21:
                col = W[6] if y <= 11 else W[5]
            else:
                col = W[4]

            # Vertical plush fleece tuft seams inside backrest
            if x == 11 and y >= 7:
                col = CW[1]
            elif x == 15 and y >= 6:
                col = CW[3]
            elif x == 19 and y >= 7:
                col = W[3]
            px(img, x, y, col)

    # Plump red seat exposed inside the tub and deep front scoop (x=8..23, y=14..22)
    # Top plane of red seat cushion (y=14..18)
    for y in range(14, 19):
        x_lo = 9 if y == 14 else 8
        x_hi = 22 if y == 14 else 23
        for x in range(x_lo, x_hi + 1):
            if y == 14:
                col = R[1] if x <= 14 else R[2]
            else:
                if x <= 15:
                    col = R[5] if (y in (15, 16) and 10 <= x <= 14) else R[4]
                elif x <= 19:
                    col = R[3]
                else:
                    col = R[2]
            px(img, x, y, col)

    # Subtle tufted dimples on red seat top plane
    px(img, 13, 16, R[2])
    px(img, 14, 16, R[5])
    px(img, 18, 16, R[1])
    px(img, 19, 16, R[4])

    # Front rounded bolster of the red seat exposed by the deep U-scoop (x=10..20, y=18..22)
    hline(img, 10, 16, 18, R[4])
    hline(img, 11, 14, 18, R[5])
    hline(img, 17, 20, 18, R[3])

    for y in range(19, 22):
        for x in range(10, 21):
            if x == 10:
                col = R[0]
            elif x <= 14:
                col = R[3] if y < 21 else R[2]
            elif x <= 18:
                col = R[2] if y < 21 else R[1]
            else:
                col = R[1]
            px(img, x, y, col)

    # Bottom cushion seam & deep U-scoop cut birch wood thickness
    px(img, 10, 21, R[0])
    px(img, 20, 21, R[0])
    hline(img, 11, 19, 22, R[0])

    # Left scoop cut border, right top-left-lit birch wood cut thickness, and bottom scoop sill
    vline(img, 9, 15, 20, WD[0])
    px(img, 10, 22, WD[1])
    vline(img, 21, 15, 21, CD[6])
    px(img, 21, 22, CD[5])
    vline(img, 22, 15, 21, CD[1])
    hline(img, 11, 20, 23, CR[5])
    hline(img, 17, 20, 23, CD[5])

    # Thick puffy white fleece rim sloping down the armrests & rising into the backrest
    puffs = [
        (7.5, 13.0, 2.6, 2.3),
        (5.8, 10.2, 2.8, 2.4),
        (6.2, 7.4, 2.7, 2.4),
        (8.5, 5.2, 2.7, 2.3),
        (11.8, 4.1, 2.7, 2.2),
        (15.5, 3.8, 2.8, 2.1),
        (19.2, 4.1, 2.7, 2.2),
        (22.5, 5.2, 2.7, 2.3),
        (24.8, 7.4, 2.7, 2.4),
        (25.2, 10.2, 2.8, 2.4),
        (23.5, 13.0, 2.6, 2.3),
    ]

    rim_mask: dict[tuple[int, int], tuple[float, float]] = {}
    for y in range(1, 17):
        for x in range(2, 30):
            best_score = -1.0
            best_offset = (0.0, 0.0)
            for cx, cy, rx, ry in puffs:
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    score = 1.0 - d2
                    if score > best_score:
                        best_score = score
                        best_offset = (dx, dy)
            if best_score >= 0.0:
                rim_mask[(x, y)] = best_offset

    # Under-rim contact shadow on exterior birch walls
    for x in (5, 6, 7, 8):
        if (x, 15) not in rim_mask:
            px(img, x, 15, CD[3])
        elif (x, 16) not in rim_mask:
            px(img, x, 16, CD[3])
    for x in (23, 24, 25, 26):
        if (x, 15) not in rim_mask:
            px(img, x, 15, CD[1])
        elif (x, 16) not in rim_mask:
            px(img, x, 16, CD[1])

    for (x, y), (dx, dy) in rim_mask.items():
        is_border = False
        touches_outside_or_wood = False
        touches_seat = False
        for ndx, ndy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + ndx, y + ndy
            if (nx, ny) not in rim_mask:
                is_border = True
                cur_rgba = img.getpixel((nx, ny)) if (0 <= nx < 32 and 0 <= ny < 32) else (0, 0, 0, 0)
                if cur_rgba[3] == 0:
                    touches_outside_or_wood = True
                elif ny >= 12 and (nx <= 9 or nx >= 21):
                    touches_outside_or_wood = True
                elif cur_rgba in R:
                    touches_seat = True

        if is_border:
            if touches_outside_or_wood:
                col = W[0] if (x < 16 and dy <= 0.3) else CW[0]
            elif touches_seat:
                col = CW[1]
            else:
                col = CW[2] if x <= 14 else W[3]
        else:
            # Local puff curvature + global top-left illumination
            light = -0.55 * dx - 0.75 * dy - 0.025 * (x - 10)
            if light > 0.32:
                col = W[6]
            elif light > 0.02:
                col = W[5]
            elif light > -0.32:
                col = W[4]
            else:
                col = CW[3]
        px(img, x, y, col)

    # Extra crisp wool curl dimples for tactile fleece texture at 1x
    wool_dimples = [
        (6, 9, CW[2]), (7, 12, CW[3]), (10, 4, W[4]),
        (14, 4, W[4]), (18, 4, W[4]), (24, 8, CW[2]), (24, 12, CW[2]),
    ]
    for wx, wy, wcol in wool_dimples:
        if (wx, wy) in rim_mask:
            px(img, wx, wy, wcol)

    return img


def verify_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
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
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main() -> None:
    random.seed(16034)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-sled-runner-coat-chest", (48, 32), build_sled_runner_coat_chest()),
        ("fa-icebound-pumpkin-vine", (32, 16), build_icebound_pumpkin_vine()),
        ("fa-fur-lined-reading-tub", (32, 32), build_fur_lined_reading_tub()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        verify_sprite(sprite_img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()