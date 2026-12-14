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


def hex_to_rgba(h: str, alpha: int = 255) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


PAL = {
    name: [hex_to_rgba(c, 255) for c in shades]
    for name, shades in PALETTE_HEX.items()
}

ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for shades in PAL.values()
    for rgba in shades
}


def put_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, y: int, x0: int, x1: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put_px(img, x, y, color)


def vspan(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        put_px(img, x, y, color)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def point_in_poly(px: float, py: float, poly: list[tuple[float, float]]) -> bool:
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > py) != (y2 > py):
            x_int = x1 + (py - y1) * (x2 - x1) / (y2 - y1)
            if px < x_int:
                inside = not inside
    return inside


def draw_crescent_sewing_machine() -> Image.Image:
    """32x32 px: Brass crescent sewing machine on a short walnut table with midnight-blue cloth."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rng = random.Random(101)

    W = PAL["wood"]
    Y = PAL["yellow"]
    N = PAL["navy"]
    S = PAL["steel"]
    SH_DARK = PAL["ink"][0]
    SH_SOFT = PAL["pavement"][0]

    # 1. Soft opaque ground contact shadow
    hspan(img, 27, 6, 24, SH_SOFT)
    hspan(img, 28, 4, 27, SH_SOFT)
    hspan(img, 28, 7, 24, SH_DARK)
    hspan(img, 29, 2, 8, SH_SOFT)
    hspan(img, 29, 23, 29, SH_SOFT)
    hspan(img, 29, 3, 7, SH_DARK)
    hspan(img, 29, 24, 28, SH_DARK)
    hspan(img, 30, 3, 6, SH_SOFT)
    hspan(img, 30, 25, 28, SH_SOFT)

    # 2. Short walnut table: back legs & low stretcher + small metal treadle
    rect(img, 6, 24, 8, 27, W[0])
    vspan(img, 7, 24, 26, W[2])
    rect(img, 22, 24, 24, 27, W[0])
    vspan(img, 23, 24, 26, W[1])

    # Stretcher bar and foot pedal
    hspan(img, 26, 8, 22, W[2])
    hspan(img, 27, 8, 22, W[0])
    rect(img, 14, 26, 18, 27, S[0])
    hspan(img, 26, 15, 17, S[3])

    # Front walnut legs (short and sturdy)
    rect(img, 3, 24, 6, 29, W[0])
    vspan(img, 4, 25, 28, W[4])
    put_px(img, 4, 24, W[3])
    vspan(img, 5, 24, 28, W[2])

    rect(img, 25, 24, 28, 29, W[0])
    vspan(img, 26, 25, 28, W[3])
    put_px(img, 26, 24, W[2])
    vspan(img, 27, 24, 28, W[1])

    # Table front apron (y=22..24) with small right-hand drawer & brass pull
    rect(img, 3, 22, 28, 24, W[0])
    hspan(img, 22, 4, 27, W[1])
    hspan(img, 23, 4, 16, W[3])
    hspan(img, 23, 17, 27, W[2])
    # Drawer inset & brass knob
    rect(img, 18, 22, 24, 24, W[1])
    hspan(img, 23, 19, 23, W[2])
    put_px(img, 21, 23, Y[4])
    put_px(img, 22, 23, Y[1])

    # 3/4 Top-down walnut tabletop (y=15..21, 7px visible top/edge height)
    hspan(img, 15, 3, 28, W[0])
    for y in range(16, 21):
        put_px(img, 2, y, W[0])
        put_px(img, 29, y, W[0])
    # Tabletop interior woodgrain (lit top-left, shaded right)
    for y in range(16, 20):
        for x in range(3, 29):
            base = W[4] if x < 19 else W[3]
            if x == 3 or (y == 16 and x < 14):
                base = W[5]
            elif rng.random() < 0.18:
                base = W[5] if x < 15 else W[2]
            put_px(img, x, y, base)

    # Tabletop front bevel highlight & front edge thickness
    hspan(img, 20, 3, 11, W[6])
    hspan(img, 20, 12, 21, W[5])
    hspan(img, 20, 22, 28, W[4])
    put_px(img, 2, 21, W[0])
    hspan(img, 21, 3, 15, W[3])
    hspan(img, 21, 16, 28, W[2])
    put_px(img, 29, 21, W[0])

    # Recessed steel sewing bedplate on tabletop & cast shadow
    hspan(img, 19, 14, 25, W[2])
    rect(img, 12, 16, 24, 18, S[0])
    rect(img, 13, 17, 23, 17, S[2])
    put_px(img, 13, 17, S[4])
    put_px(img, 14, 17, S[3])

    # 3. Strip of midnight-blue cloth on tabletop, folded over the front edge
    # Flat section on table (x=7..14, y=15..19)
    hspan(img, 15, 8, 13, N[0])
    for y in range(16, 20):
        put_px(img, 7, y, N[0])
        put_px(img, 8, y, N[4])
        put_px(img, 9, y, N[3])
        put_px(img, 10, y, N[3] if y < 18 else N[2])
        put_px(img, 11, y, N[2])
        put_px(img, 12, y, N[2])
        put_px(img, 13, y, N[1] if y <= 17 else N[3])
        put_px(img, 14, y, N[0])

    # Fold highlight crest right over the front edge of the table (y=20..21)
    put_px(img, 7, 20, N[0])
    put_px(img, 8, 20, N[5])
    put_px(img, 9, 20, N[5])
    put_px(img, 10, 20, N[4])
    put_px(img, 11, 20, N[3])
    put_px(img, 12, 20, N[5])
    put_px(img, 13, 20, N[4])
    put_px(img, 14, 20, N[0])

    put_px(img, 7, 21, N[0])
    put_px(img, 8, 21, N[4])
    put_px(img, 9, 21, N[4])
    put_px(img, 10, 21, N[2])
    put_px(img, 11, 21, N[3])
    put_px(img, 12, 21, N[4])
    put_px(img, 13, 21, N[2])
    put_px(img, 14, 21, N[0])

    # Vertical pleated cloth drape hanging over front apron (y=22..27)
    for y in range(22, 26):
        put_px(img, 7, y, N[0])
        put_px(img, 8, y, N[4])
        put_px(img, 9, y, N[3])
        put_px(img, 10, y, N[1])
        put_px(img, 11, y, N[3])
        put_px(img, 12, y, N[4] if y < 25 else N[3])
        put_px(img, 13, y, N[1])
        put_px(img, 14, y, N[0])

    # Scalloped/pleated cloth hem at y=26..27
    put_px(img, 7, 26, N[0])
    put_px(img, 8, 26, N[3])
    put_px(img, 9, 26, N[2])
    put_px(img, 10, 26, N[0])
    put_px(img, 11, 26, N[2])
    put_px(img, 12, 26, N[2])
    put_px(img, 13, 26, N[0])
    put_px(img, 8, 27, N[0])
    put_px(img, 9, 27, N[0])
    put_px(img, 11, 27, N[0])
    put_px(img, 12, 27, N[0])

    # Cloth shadow cast onto right side of walnut front edge & apron
    put_px(img, 15, 20, W[3])
    put_px(img, 15, 21, W[1])
    put_px(img, 15, 22, W[0])
    put_px(img, 15, 23, W[1])

    # Tiny gold thread stitch trail along the cloth
    for sy in (18, 20, 22, 24):
        put_px(img, 11, sy, Y[4] if sy <= 20 else Y[3])

    # 4. Brass pedestal mount, handwheel, thread spool & crescent sewing arm
    # Stepped brass mount on right of bedplate (x=18..24, y=15..18)
    rect(img, 18, 16, 24, 18, Y[0])
    hspan(img, 17, 19, 21, Y[3])
    hspan(img, 17, 22, 23, Y[1])
    hspan(img, 16, 19, 21, Y[4])
    hspan(img, 16, 22, 23, Y[2])

    # Handwheel (flywheel) on far right (x=25..28, y=7..13)
    hspan(img, 7, 26, 27, S[0])
    put_px(img, 25, 8, S[0])
    put_px(img, 26, 8, S[5])
    put_px(img, 27, 8, S[4])
    put_px(img, 28, 8, S[0])

    put_px(img, 25, 9, S[3])
    put_px(img, 26, 9, S[1])
    put_px(img, 27, 9, S[4])
    put_px(img, 28, 9, S[0])

    put_px(img, 25, 10, Y[3])
    put_px(img, 26, 10, Y[4])
    put_px(img, 27, 10, S[3])
    put_px(img, 28, 10, S[0])

    put_px(img, 25, 11, S[1])
    put_px(img, 26, 11, S[0])
    put_px(img, 27, 11, S[2])
    put_px(img, 28, 11, S[0])

    put_px(img, 25, 12, S[0])
    put_px(img, 26, 12, S[2])
    put_px(img, 27, 12, S[1])
    put_px(img, 28, 12, S[0])
    hspan(img, 13, 26, 27, S[0])

    # Spool of midnight-blue thread perched on top of the crescent (x=17..19, y=1..3)
    put_px(img, 17, 1, Y[0])
    put_px(img, 18, 1, Y[4])
    put_px(img, 19, 1, Y[0])
    put_px(img, 17, 2, N[0])
    put_px(img, 18, 2, N[4])
    put_px(img, 19, 2, N[1])
    put_px(img, 18, 3, Y[2])

    # Brass crescent arm: bold C/')'-crescent arching from upper tip (10,6) over top (y=3..6),
    # down thick right spine (x=19..25), and curving forward-left so its lower tip (10..12, 16)
    # directly meets the midnight-blue cloth strip!
    crescent_rows = {
        3: [(14, Y[0]), (15, Y[0]), (16, Y[0]), (17, Y[0]), (18, Y[0]), (19, Y[0]), (20, Y[0])],
        4: [
            (12, Y[0]), (13, Y[0]), (14, Y[5]), (15, Y[5]), (16, Y[5]),
            (17, Y[4]), (18, Y[4]), (19, Y[3]), (20, Y[3]), (21, Y[0]), (22, Y[0]),
        ],
        5: [
            (11, Y[0]), (12, Y[5]), (13, Y[5]), (14, Y[4]), (15, Y[4]), (16, Y[4]),
            (17, Y[3]), (18, Y[3]), (19, Y[3]), (20, Y[2]), (21, Y[2]), (22, Y[1]), (23, Y[0]),
        ],
        6: [
            (10, Y[0]), (11, Y[4]), (12, Y[2]), (13, Y[0]), (14, Y[0]), (15, Y[0]), (16, Y[0]),
            (17, Y[2]), (18, Y[4]), (19, Y[4]), (20, Y[3]), (21, Y[3]), (22, Y[2]), (23, Y[1]), (24, Y[0]),
        ],
        7: [
            (10, Y[0]), (11, Y[0]),
            (17, Y[0]), (18, Y[2]), (19, Y[4]), (20, Y[4]), (21, Y[3]), (22, Y[3]), (23, Y[2]), (24, Y[0]),
        ],
        8: [
            (18, Y[0]), (19, Y[3]), (20, Y[5]), (21, Y[4]), (22, Y[3]), (23, Y[2]), (24, Y[1]), (25, Y[0]),
        ],
        9: [
            (19, Y[0]), (20, Y[3]), (21, Y[4]), (22, Y[3]), (23, Y[2]), (24, Y[1]), (25, Y[0]),
        ],
        10: [
            (19, Y[0]), (20, Y[3]), (21, Y[4]), (22, Y[3]), (23, Y[2]), (24, Y[1]), (25, Y[0]),
        ],
        11: [
            (19, Y[0]), (20, Y[4]), (21, Y[4]), (22, Y[3]), (23, Y[2]), (24, Y[1]), (25, Y[0]),
        ],
        12: [
            (18, Y[0]), (19, Y[4]), (20, Y[4]), (21, Y[3]), (22, Y[2]), (23, Y[1]), (24, Y[0]),
        ],
        13: [
            (17, Y[0]), (18, Y[4]), (19, Y[3]), (20, Y[3]), (21, Y[2]), (22, Y[1]), (23, Y[0]),
        ],
        14: [
            (14, Y[0]), (15, Y[0]), (16, Y[0]), (17, Y[4]), (18, Y[4]),
            (19, Y[3]), (20, Y[2]), (21, Y[1]), (22, Y[0]),
        ],
        15: [
            (12, Y[0]), (13, Y[4]), (14, Y[5]), (15, Y[4]), (16, Y[4]),
            (17, Y[3]), (18, Y[2]), (19, Y[2]), (20, Y[1]), (21, Y[0]),
        ],
        16: [
            (10, Y[0]), (11, Y[5]), (12, Y[4]), (13, Y[3]), (14, Y[3]),
            (15, Y[2]), (16, Y[2]), (17, Y[1]), (18, Y[1]), (19, Y[0]),
        ],
        17: [
            (11, Y[0]), (12, Y[0]), (13, Y[0]), (14, Y[0]), (15, Y[0]), (16, Y[0]), (17, Y[0]), (18, Y[0]),
        ],
    }
    for y, row_pixels in crescent_rows.items():
        for x, col in row_pixels:
            put_px(img, x, y, col)

    # Small gleaming steel needle chuck & needle point under upper tip (leaving crescent throat open)
    put_px(img, 11, 7, S[1])
    put_px(img, 11, 8, S[6])
    put_px(img, 11, 9, S[4])

    return img


def draw_wizards_accordion_book() -> Image.Image:
    """32x16 px: Standing accordion spellbook in 3 stiff zigzag folds, deep violet covers, gold lightning bolt."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    V0 = PAL["ink"][0]       # #1a1226 darkest violet outline
    V1 = PAL["ink"][1]       # #2b203f deep violet shadow
    V2 = PAL["ink"][2]       # #3d2f52 deep royal violet
    V3 = PAL["rooftile"][1]  # #562945 warm arcane plum-violet
    V4 = PAL["concrete"][1]  # #544c68 lit violet top bevel
    V5 = PAL["white"][0]     # #6e6a84 specular violet highlight

    C = PAL["cream"]
    Y = PAL["yellow"]
    SH_DARK = PAL["asphalt"][0]
    SH_SOFT = PAL["pavement"][0]

    # Six 4px panels forming THREE crisp zigzag folds (peaks at x=7..8, 15..16, 23..24)
    # y_top(x) is the top thickness edge of the cream parchment at column x (x=4..27)
    y_tops = {
        4: 5, 5: 4, 6: 3, 7: 2,
        8: 2, 9: 3, 10: 4, 11: 5,
        12: 5, 13: 4, 14: 3, 15: 2,
        16: 2, 17: 3, 18: 4, 19: 5,
        20: 5, 21: 4, 22: 3, 23: 2,
        24: 2, 25: 3, 26: 4, 27: 5,
    }

    # 1. Soft opaque ground contact shadow under zigzag bottom edges & recessed bays
    for x in range(2, 30):
        hspan(img, 13, 2, 29, SH_SOFT)
    for peak_x in (7, 15, 23):
        rect(img, peak_x - 1, 11, peak_x + 2, 13, SH_DARK)
        hspan(img, 14, peak_x - 2, peak_x + 3, SH_SOFT)
    for val_x in (4, 11, 19, 27):
        hspan(img, 14, val_x - 1, val_x + 2, SH_DARK)
        hspan(img, 15, val_x - 1, val_x + 2, SH_SOFT)

    # 2. Left & right deep-violet hardcover wings (x=1..3 and x=28..30)
    # Left cover wing (angled forward-left)
    vspan(img, 1, 3, 12, V0)
    put_px(img, 2, 3, V0)
    put_px(img, 2, 4, V5)
    for y in range(5, 12):
        put_px(img, 2, y, V3 if y < 9 else V2)
    put_px(img, 2, 5, Y[4])   # gold corner trim
    put_px(img, 2, 12, Y[3])  # gold corner trim
    put_px(img, 2, 13, V0)

    put_px(img, 3, 4, V0)
    put_px(img, 3, 5, V4)
    for y in range(6, 13):
        put_px(img, 3, y, V2 if y < 10 else V1)
    put_px(img, 3, 6, Y[3])
    put_px(img, 3, 13, Y[2])
    put_px(img, 3, 14, V0)

    # Right cover wing (angled back-right)
    put_px(img, 28, 3, V0)
    put_px(img, 28, 4, V4)
    for y in range(5, 13):
        put_px(img, 28, y, V2 if y < 9 else V1)
    put_px(img, 28, 5, Y[3])
    put_px(img, 28, 13, Y[2])
    put_px(img, 28, 14, V0)

    put_px(img, 29, 2, V0)
    put_px(img, 29, 3, V4)
    for y in range(4, 12):
        put_px(img, 29, y, V1)
    put_px(img, 29, 4, Y[2])
    put_px(img, 29, 12, V0)
    put_px(img, 29, 13, V0)

    vspan(img, 30, 2, 12, V0)
    put_px(img, 30, 4, Y[1])
    put_px(img, 30, 11, Y[1])

    # 3. Three stiff zigzag accordion folds: 3/4 top violet cover rim + cream page top edge + upright cream pages
    for x in range(4, 28):
        yt = y_tops[x]
        panel_idx = (x - 4) // 4  # 0,2,4 are '/' lit panels; 1,3,5 are '\' shaded panels
        in_panel = (x - 4) % 4
        is_lit = (panel_idx % 2 == 0)

        # Back deep-violet cover board top plane visible in 3/4 view above cream pages
        put_px(img, x, yt - 2, V0)
        put_px(img, x, yt - 1, V4 if is_lit else V2)

        # Visible top thickness plane of stiff cream accordion pages
        put_px(img, x, yt, C[6] if is_lit else C[4])

        # Vertical cream page face (8px tall: yt+1 .. yt+8)
        for dy in range(1, 9):
            y = yt + dy
            if is_lit:
                if in_panel == 0 and panel_idx > 0:
                    col = C[3]  # crisp valley fold crease
                elif in_panel == 3:
                    col = C[6] if dy <= 4 else C[5]  # bright front ridge
                else:
                    col = C[5] if dy <= 6 else C[4]
            else:
                if in_panel == 3 and panel_idx < 5:
                    col = C[2] if dy <= 6 else C[1]  # deep valley shadow
                elif in_panel == 0:
                    col = C[4] if dy <= 3 else C[3]
                else:
                    col = C[3] if dy <= 6 else C[2]
            put_px(img, x, y, col)

        # Lower deep-violet cover board edge resting on surface
        put_px(img, x, yt + 9, V1 if is_lit else V0)
        if yt + 10 <= 14:
            put_px(img, x, yt + 10, V0)

    # Subtle arcane rune ticks on cream pages (above/below lightning path)
    rune_spots = [
        (6, 5), (7, 9), (9, 5), (10, 11),
        (13, 10), (15, 4), (17, 4), (18, 11),
        (21, 10), (23, 4), (25, 10),
    ]
    for rx, ry in rune_spots:
        panel_idx = (rx - 4) // 4
        put_px(img, rx, ry, C[2] if (panel_idx % 2 == 0) else C[1])

    # 4. Single bold gold lightning bolt crossing all six cream panels (x=5..26)
    # Burnished dark-gold edge outline first so the gold pops vividly off the pale cream pages
    bolt_core = [
        (5, 7),
        (6, 7), (6, 8),
        (7, 7), (7, 8),
        (8, 8),
        (9, 8), (9, 9),
        (10, 9), (10, 10),
        (11, 9), (11, 10),
        (12, 7), (12, 8), (12, 9),
        (13, 7), (13, 8),
        (14, 7),
        (15, 6), (15, 7),
        (16, 6), (16, 7),
        (17, 7), (17, 8),
        (18, 8), (18, 9),
        (19, 8), (19, 9),
        (20, 7), (20, 8),
        (21, 7),
        (22, 6), (22, 7),
        (23, 6),
        (24, 6), (24, 7),
        (25, 7),
        (26, 7),
    ]
    bolt_set = set(bolt_core)

    # Add crisp 1px burnished-gold underside/edge shadow strictly inside page bounds
    for bx, by in bolt_core:
        for ny in (by - 1, by + 1):
            if (bx, ny) not in bolt_set:
                yt = y_tops.get(bx, 5)
                if yt + 1 <= ny <= yt + 8:
                    shade = Y[2] if ny < by else Y[1]
                    put_px(img, bx, ny, shade)

    # Paint bright metallic gold bolt core (brighter on lit '/' folds, warm gold on shaded '\' folds)
    hot_pixels = {(6, 7), (7, 7), (12, 7), (13, 7), (15, 6), (20, 7), (22, 6), (23, 6)}
    for bx, by in bolt_core:
        panel_idx = (bx - 4) // 4
        is_lit = (panel_idx % 2 == 0)
        if (bx, by) in hot_pixels:
            col = Y[5]
        elif is_lit:
            col = Y[4]
        else:
            col = Y[3]
        put_px(img, bx, by, col)

    return img


def draw_star_cutout_bedstead() -> Image.Image:
    """48x32 px: Compact navy bed with oversized 5-pointed gold headboard, pale pillow, dark quilt."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    N = PAL["navy"]
    Y = PAL["yellow"]
    P = PAL["white"]
    Q0 = PAL["kuro"][0]    # #14121f
    Q1 = PAL["kuro"][1]    # #201e30
    Q2 = PAL["kawara"][1]  # #2a2c4a
    Q3 = PAL["kawara"][2]  # #3b4263
    Q4 = PAL["kawara"][3]  # #51597c
    SH_DARK = PAL["ink"][0]
    SH_SOFT = PAL["pavement"][0]

    # 1. Soft opaque ground contact shadow under compact bedstead
    hspan(img, 28, 9, 38, SH_SOFT)
    hspan(img, 29, 8, 39, SH_SOFT)
    hspan(img, 29, 10, 37, SH_DARK)
    hspan(img, 30, 8, 39, SH_SOFT)
    hspan(img, 30, 9, 14, SH_DARK)
    hspan(img, 30, 33, 38, SH_DARK)
    hspan(img, 30, 15, 32, SH_DARK)
    hspan(img, 31, 9, 13, SH_SOFT)
    hspan(img, 31, 34, 38, SH_SOFT)

    # 2. Back navy headboard posts & lower cross-board supporting the star headboard
    rect(img, 9, 11, 12, 16, N[0])
    rect(img, 10, 12, 11, 15, N[3])
    rect(img, 35, 11, 38, 16, N[0])
    rect(img, 36, 12, 37, 15, N[2])
    rect(img, 12, 12, 35, 16, N[1])
    hspan(img, 12, 12, 35, N[0])

    # 3. Oversized five-pointed gold star headboard (x=5..42, y=1..15)
    # Perfectly symmetric around x_center = 24.0 (pixel centers x + 0.5 for 0..47)
    cx, cy = 24.0, 9.5
    star_poly = [
        (24.0, 2.8),   # V0: Top apex
        (29.0, 7.0),   # I0: Upper-right inner
        (43.2, 7.42),  # V1: Oversized right arm tip
        (32.2, 11.3),  # I1: Lower-right inner
        (35.0, 16.15), # V2: Lowest right point
        (24.0, 12.5),  # I2: Bottom center arch
        (13.0, 16.15), # V3: Lowest left point
        (15.8, 11.3),  # I3: Lower-left inner
        (4.8, 7.42),   # V4: Oversized left arm tip
        (19.0, 7.0),   # I4: Upper-left inner
    ]

    # Small recessed carved star relief in center (solid gold relief for rich detail)
    inner_star_poly = [
        (cx + (vx - cx) * 0.36, cy + (vy - cy) * 0.36)
        for (vx, vy) in star_poly
    ]

    front_mask = set()
    inner_mask = set()
    for y in range(0, 18):
        for x in range(3, 45):
            if point_in_poly(x + 0.5, y + 0.5, star_poly):
                front_mask.add((x, y))
            if point_in_poly(x + 0.5, y + 0.5, inner_star_poly):
                inner_mask.add((x, y))

    # 3/4 Top-down extruded thickness plane (2px upward offset above upper star edges)
    extrude_2 = {(x, y - 2) for (x, y) in front_mask if y - 2 >= 0}
    extrude_1 = {(x, y - 1) for (x, y) in front_mask if y - 1 >= 0}

    for (x, y) in sorted(extrude_2):
        put_px(img, x, y, Y[0])

    for (x, y) in sorted(extrude_1):
        # Outline outer boundary of extruded top plane, fill interior with bright gold top plane
        if (x - 1, y) not in extrude_1 and (x - 1, y) not in extrude_2:
            put_px(img, x, y, Y[0])
        elif (x + 1, y) not in extrude_1 and (x + 1, y) not in extrude_2:
            put_px(img, x, y, Y[0])
        elif (x, y - 1) not in extrude_2 and (x, y - 1) not in extrude_1:
            put_px(img, x, y, Y[0])
        else:
            put_px(img, x, y, Y[4] if x < 26 else Y[3])

    # Ray vertex angles for 10-facet 3D gold star shading
    ray_angles = [
        math.atan2(star_poly[2 * k][1] - cy, star_poly[2 * k][0] - cx)
        for k in range(5)
    ]

    def wrap_angle(a: float) -> float:
        while a <= -math.pi:
            a += 2.0 * math.pi
        while a > math.pi:
            a -= 2.0 * math.pi
        return a

    # Facet shades for each ray's two halves (light from top-left)
    # k=0 top, k=1 right, k=2 bottom-right, k=3 bottom-left, k=4 left
    facet_colors = {
        (0, -1): Y[5],  # Top ray, left facet (faces top-left)
        (0, 1): Y[3],   # Top ray, right facet (faces top-right)
        (1, -1): Y[4],  # Right ray, upper facet (faces top)
        (1, 1): Y[2],   # Right ray, lower facet (faces bottom-right)
        (2, -1): Y[3],  # Bottom-right ray, inner facet
        (2, 1): Y[1],   # Bottom-right ray, outer facet (deepest shade)
        (3, -1): Y[2],  # Bottom-left ray, inner-bottom facet
        (3, 1): Y[4],   # Bottom-left ray, outer-left facet (faces top-left)
        (4, -1): Y[3],  # Left ray, lower facet (faces bottom-left)
        (4, 1): Y[5],   # Left ray, upper facet (faces top-left)
    }

    for (x, y) in sorted(front_mask):
        is_left_out = (x - 1, y) not in front_mask
        is_right_out = (x + 1, y) not in front_mask
        is_top_out = (x, y - 1) not in front_mask
        is_bot_out = (x, y + 1) not in front_mask

        if is_bot_out or is_right_out or (is_left_out and not (x, y) in extrude_1):
            put_px(img, x, y, Y[0])
        elif is_top_out:
            # Gleaming front-top bevel edge separating 3/4 top thickness from front star face
            put_px(img, x, y, Y[5] if x <= 26 else Y[4])
        elif (x, y) in inner_mask:
            # Carved inner star cutout-relief motif in burnished gold
            in_top = (x, y - 1) not in inner_mask
            in_left = (x - 1, y) not in inner_mask
            in_bot = (x, y + 1) not in inner_mask
            in_right = (x + 1, y) not in inner_mask
            if in_top or in_left:
                put_px(img, x, y, Y[1])
            elif in_bot or in_right:
                put_px(img, x, y, Y[4])
            else:
                put_px(img, x, y, Y[2])
        else:
            ang = math.atan2((y + 0.5) - cy, (x + 0.5) - cx)
            best_k = 0
            best_diff = 99.0
            signed_diff = 0.0
            for k, ra in enumerate(ray_angles):
                d = wrap_angle(ang - ra)
                if abs(d) < best_diff:
                    best_diff = abs(d)
                    best_k = k
                    signed_diff = d
            side = -1 if signed_diff < 0 else 1
            col = facet_colors[(best_k, side)]
            # Crisp ridge highlight along top/left star center spines
            if best_diff < 0.09 and best_k in (0, 3, 4):
                col = Y[5]
            put_px(img, x, y, col)

    # 4. Compact navy bedstead side rails (3/4 top plane, y=15..24)
    for y in range(15, 25):
        put_px(img, 9, y, N[0])
        put_px(img, 10, y, N[4] if y < 20 else N[5])
        put_px(img, 11, y, N[2])

        put_px(img, 36, y, N[1])
        put_px(img, 37, y, N[3])
        put_px(img, 38, y, N[0])

    # 5. Dark quilt top plane (x=12..35, y=17..24), tucked behind the low footboard
    for y in range(17, 25):
        for x in range(12, 36):
            if y == 24:
                col = Q0  # deep tuck crease right behind the low footboard
            elif x == 12:
                col = Q1
            elif x == 35:
                col = Q0
            elif y == 19:
                col = Q4 if x < 24 else Q3  # folded top turnover collar of quilt
            else:
                # Quilted puff grid pattern lit from top-left
                gx = (x - 13) % 4
                gy = (y - 20) % 3
                if gx == 3 or gy == 2:
                    col = Q1  # stitched quilting seam
                elif gx == 0 and gy == 0:
                    col = Q4 if x < 26 else Q3
                elif gx <= 1 and gy <= 1:
                    col = Q3 if x < 28 else Q2
                else:
                    col = Q2
            put_px(img, x, y, col)

    # 6. Single plump pale pillow nestled beneath the star headboard's lowest points
    # Star's lowest points terminate at y=15 (x=13..14 and x=33..34); pillow spans x=13..34, y=14..19
    hspan(img, 14, 17, 30, P[0])

    hspan(img, 15, 15, 16, P[0])
    hspan(img, 15, 17, 24, P[6])
    hspan(img, 15, 25, 30, P[5])
    hspan(img, 15, 31, 32, P[0])

    put_px(img, 13, 16, P[0])
    put_px(img, 14, 16, P[3])  # subtle contact shadow directly beneath left star point
    hspan(img, 16, 15, 22, P[6])
    hspan(img, 16, 23, 30, P[5])
    hspan(img, 16, 31, 32, P[4])
    put_px(img, 33, 16, P[2])  # subtle contact shadow directly beneath right star point
    put_px(img, 34, 16, P[0])

    put_px(img, 13, 17, P[0])
    hspan(img, 17, 14, 20, P[5])
    hspan(img, 17, 21, 29, P[4])
    hspan(img, 17, 30, 33, P[3])
    put_px(img, 34, 17, P[0])
    put_px(img, 16, 17, P[3])  # soft fabric dimple
    put_px(img, 31, 17, P[2])  # soft fabric dimple

    put_px(img, 14, 18, P[0])
    hspan(img, 18, 15, 22, P[3])
    hspan(img, 18, 23, 32, P[2])
    put_px(img, 33, 18, P[0])

    hspan(img, 19, 15, 32, P[0])

    # Re-assert the crisp 2px tips of the gold star's lowest points at y=15 right above the pillow corners
    for lx in (13, 14, 33, 34):
        if (lx, 15) in front_mask:
            put_px(img, lx, 15, Y[0])
        if (lx, 14) in front_mask:
            put_px(img, lx, 14, Y[3] if lx < 24 else Y[1])
            put_px(img, 12, 14, Y[0])
            put_px(img, 35, 14, Y[0])

    # 7. Low navy footboard in front of the tucked dark quilt (x=9..38, y=23..30)
    # Left low post & foot
    rect(img, 9, 23, 12, 30, N[0])
    put_px(img, 10, 23, N[5])
    put_px(img, 11, 23, N[4])
    vspan(img, 10, 24, 29, N[4])
    vspan(img, 11, 24, 29, N[3])

    # Right low post & foot
    rect(img, 35, 23, 38, 30, N[0])
    put_px(img, 36, 23, N[4])
    put_px(img, 37, 23, N[3])
    vspan(img, 36, 24, 29, N[3])
    vspan(img, 37, 24, 29, N[1])

    # Low footboard top rail (3/4 top thickness plane, y=24..25)
    hspan(img, 24, 13, 21, N[5])
    hspan(img, 24, 22, 30, N[4])
    hspan(img, 24, 31, 34, N[3])
    hspan(img, 25, 13, 23, N[4])
    hspan(img, 25, 24, 34, N[3])

    # Low footboard front carved panel face (y=26..28)
    hspan(img, 26, 13, 34, N[1])
    put_px(img, 23, 26, N[3])
    put_px(img, 24, 26, N[2])

    hspan(img, 27, 13, 22, N[2])
    hspan(img, 27, 14, 18, N[3])
    put_px(img, 23, 27, Y[3])  # tiny brass accent stud matching star headboard
    put_px(img, 24, 27, Y[2])
    hspan(img, 27, 25, 34, N[2])
    put_px(img, 34, 27, N[1])

    hspan(img, 28, 13, 34, N[0])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x = idx % expected_size[0]
                y = idx // expected_size[0]
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-crescent-sewing-machine", (32, 32), draw_crescent_sewing_machine()),
        ("fa-wizards-accordion-book", (32, 16), draw_wizards_accordion_book()),
        ("fa-star-cutout-bedstead", (48, 32), draw_star_cutout_bedstead()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()