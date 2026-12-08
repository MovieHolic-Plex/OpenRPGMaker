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


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGBS = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE.values()
    for c in cols
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    img.putpixel((x, y), color)


def hspan(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x1, x2 + 1):
        img.putpixel((x, y), color)


def draw_cloud_conch() -> Image.Image:
    """32x32 grey stone statue of an upright spiral conch shell standing on its flat end
    on a square 3/4 top-down plinth, with a carved puff of cloud curling out of its opening.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ib = RAMPS["ibushi"]      # 8 shades: neutral-cool grey stone
    pv = RAMPS["pavement"]    # 7 shades: deep slate-lavender grey for aperture cavity
    cn = RAMPS["concrete"]    # 7 shades: lighter grey carved stone for cloud puff
    asph = RAMPS["asphalt"]   # contact shadow

    # 1. Soft opaque contact shadow under the square plinth
    hspan(img, 5, 24, 30, asph[0])
    px(img, 4, 30, asph[1])
    px(img, 25, 30, asph[1])
    px(img, 24, 29, asph[0])
    px(img, 25, 29, asph[1])
    px(img, 25, 28, asph[1])

    # 2. Square stone plinth in strict 3/4 top-down perspective (x=3..24, y=19..29)
    # Top plane (y=19..24, 6px tall visible upper surface)
    draw.rectangle([4, 20, 23, 24], fill=ib[5])
    hspan(img, 5, 14, 19, ib[1])
    hspan(img, 15, 22, 19, ib[0])
    for y in range(20, 25):
        px(img, 4, y, ib[1])
        px(img, 23, y, ib[0])

    # Top plane lighting (top-left highlight + cast shadow on right from shell & cloud)
    px(img, 5, 20, ib[7])
    hspan(img, 6, 12, 20, ib[6])
    hspan(img, 19, 22, 20, ib[3])
    for y in range(21, 24):
        px(img, 5, y, ib[6])
    draw.rectangle([17, 21, 21, 22], fill=ib[2])
    px(img, 22, 21, ib[3])
    px(img, 22, 22, ib[3])
    hspan(img, 15, 19, 23, ib[4])
    hspan(img, 20, 22, 23, ib[3])

    # Top slab front bevel lip (y=24)
    hspan(img, 5, 12, 24, ib[6])
    hspan(img, 13, 18, 24, ib[5])
    hspan(img, 19, 22, 24, ib[3])

    # Plinth front vertical face (y=25..27) + wider stepped foot (y=28..29)
    draw.rectangle([5, 25, 22, 27], fill=ib[3])
    for y in range(25, 28):
        px(img, 4, y, ib[0])
        px(img, 23, y, ib[0])
    # Overhang shadow groove under top slab
    hspan(img, 5, 13, 25, ib[2])
    hspan(img, 14, 22, 25, ib[1])
    # Carved front masonry panel & pillars
    hspan(img, 5, 6, 26, ib[4])
    hspan(img, 7, 13, 26, ib[3])
    px(img, 14, 26, ib[2])
    hspan(img, 15, 20, 26, ib[2])
    hspan(img, 21, 22, 26, ib[1])

    hspan(img, 5, 6, 27, ib[5])
    hspan(img, 7, 13, 27, ib[4])
    px(img, 14, 27, ib[2])
    hspan(img, 15, 20, 27, ib[3])
    hspan(img, 21, 22, 27, ib[2])

    # Stepped plinth base molding (y=28..29)
    px(img, 3, 28, ib[0])
    hspan(img, 4, 12, 28, ib[5])
    hspan(img, 13, 18, 28, ib[4])
    hspan(img, 19, 23, 28, ib[2])
    px(img, 24, 28, ib[0])
    hspan(img, 3, 23, 29, ib[0])

    # 3. Big upright spiral conch shell standing on its flat lower end (x=5..20, y=2..22)
    shell_rows = {
        2: [(12, ib[1]), (13, ib[0])],
        3: [(11, ib[1]), (12, ib[7]), (13, ib[5]), (14, ib[0])],
        4: [(10, ib[1]), (11, ib[7]), (12, ib[6]), (13, ib[4]), (14, ib[2]), (15, ib[0])],
        # Suture 1 & upper whorl shoulder
        5: [(9, ib[1]), (10, ib[7]), (11, ib[3]), (12, ib[2]), (13, ib[2]), (14, ib[5]), (15, ib[3]), (16, ib[0])],
        6: [(8, ib[1]), (9, ib[7]), (10, ib[6]), (11, ib[7]), (12, ib[6]), (13, ib[5]), (14, ib[4]), (15, ib[3]), (16, ib[0])],
        7: [(8, ib[1]), (9, ib[5]), (10, ib[4]), (11, ib[5]), (12, ib[4]), (13, ib[3]), (14, ib[2]), (15, ib[1]), (16, ib[3]), (17, ib[0])],
        # Suture 2 & middle whorl with conch knobs/tubercles
        8: [(7, ib[1]), (8, ib[7]), (9, ib[3]), (10, ib[2]), (11, ib[2]), (12, ib[1]), (13, ib[2]), (14, ib[5]), (15, ib[6]), (16, ib[4]), (17, ib[0])],
        9: [(6, ib[1]), (7, ib[7]), (8, ib[6]), (9, ib[6]), (10, ib[7]), (11, ib[6]), (12, ib[5]), (13, ib[6]), (14, ib[5]), (15, ib[4]), (16, ib[3]), (17, ib[0])],
        10: [(6, ib[1]), (7, ib[4]), (8, ib[5]), (9, ib[4]), (10, ib[5]), (11, ib[4]), (12, ib[3]), (13, ib[4]), (14, ib[3]), (15, ib[2]), (16, ib[1]), (17, ib[3]), (18, ib[0])],
        # Suture 3 & broad main body whorl shoulder with prominent spines + flared aperture top
        11: [(5, ib[1]), (6, ib[7]), (7, ib[6]), (8, ib[3]), (9, ib[2]), (10, ib[2]), (11, ib[1]), (12, ib[1]), (13, ib[2]), (14, ib[2]), (15, ib[5]), (16, ib[6]), (17, ib[5]), (18, ib[3]), (19, ib[0])],
        12: [(5, ib[1]), (6, ib[6]), (7, ib[6]), (8, ib[7]), (9, ib[7]), (10, ib[5]), (11, ib[6]), (12, ib[7]), (13, ib[5]), (14, ib[4]), (15, ib[3]), (16, pv[1]), (17, pv[2]), (18, ib[5]), (19, ib[3]), (20, ib[0])],
        # Main vertical shell barrel (ribbed left wall + deep recessed opening on front-right)
        13: [(5, ib[0]), (6, ib[5]), (7, ib[6]), (8, ib[6]), (9, ib[5]), (10, ib[5]), (11, ib[4]), (12, ib[5]), (13, ib[3]), (14, pv[0]), (15, pv[0]), (16, pv[0]), (17, pv[1]), (18, ib[5]), (19, ib[3]), (20, ib[0])],
        14: [(6, ib[1]), (7, ib[6]), (8, ib[5]), (9, ib[4]), (10, ib[5]), (11, ib[4]), (12, ib[5]), (13, pv[0]), (14, pv[0]), (15, pv[0]), (16, pv[0]), (17, pv[1]), (18, ib[5])],
        15: [(6, ib[1]), (7, ib[6]), (8, ib[6]), (9, ib[5]), (10, ib[3]), (11, ib[4]), (12, ib[4]), (13, pv[0]), (14, pv[0]), (15, pv[0])],
        16: [(6, ib[0]), (7, ib[5]), (8, ib[6]), (9, ib[5]), (10, ib[5]), (11, ib[3]), (12, ib[4]), (13, pv[0]), (14, pv[0])],
        17: [(6, ib[0]), (7, ib[5]), (8, ib[4]), (9, ib[5]), (10, ib[5]), (11, ib[4]), (12, ib[3]), (13, pv[0]), (14, pv[0])],
        18: [(6, ib[0]), (7, ib[5]), (8, ib[5]), (9, ib[3]), (10, ib[4]), (11, ib[4]), (12, ib[3]), (13, pv[0]), (14, pv[1]), (15, pv[1]), (16, pv[2]), (17, ib[4]), (18, ib[3]), (19, ib[0])],
        19: [(7, ib[0]), (8, ib[5]), (9, ib[5]), (10, ib[3]), (11, ib[4]), (12, ib[3]), (13, pv[0]), (14, pv[1]), (15, pv[2]), (16, ib[4]), (17, ib[3]), (18, ib[2]), (19, ib[0])],
        20: [(7, ib[0]), (8, ib[4]), (9, ib[5]), (10, ib[4]), (11, ib[3]), (12, ib[4]), (13, pv[1]), (14, pv[2]), (15, ib[4]), (16, ib[3]), (17, ib[2]), (18, ib[0])],
        # Flat cut lower end of shell resting squarely on the plinth top plane
        21: [(7, ib[0]), (8, ib[4]), (9, ib[5]), (10, ib[4]), (11, ib[4]), (12, ib[3]), (13, ib[3]), (14, ib[3]), (15, ib[2]), (16, ib[2]), (17, ib[0])],
        22: [(8, ib[1])] + [(x, ib[0]) for x in range(9, 17)],
    }
    for y, row_pixels in shell_rows.items():
        for x, col in row_pixels:
            px(img, x, y, col)

    # 4. Carved stone puff of cloud curling out of the conch opening and billowing upward
    cloud_rows = {
        5: [(x, cn[1]) for x in range(22, 27)],
        6: [(21, cn[1]), (22, cn[6]), (23, cn[6]), (24, cn[6]), (25, cn[5]), (26, cn[5]), (27, cn[0])],
        7: [(20, cn[1]), (21, cn[6]), (22, cn[6]), (23, cn[5]), (24, cn[5]), (25, cn[5]), (26, cn[4]), (27, cn[4]), (28, cn[0])],
        # Carved spiral cloud volute inside the upper puff
        8: [(20, cn[1]), (21, cn[6]), (22, cn[5]), (23, cn[2]), (24, cn[2]), (25, cn[5]), (26, cn[5]), (27, cn[4]), (28, cn[3]), (29, cn[0])],
        9: [(20, cn[1]), (21, cn[5]), (22, cn[2]), (23, cn[6]), (24, cn[5]), (25, cn[2]), (26, cn[5]), (27, cn[4]), (28, cn[3]), (29, cn[0])],
        10: [(20, cn[0]), (21, cn[4]), (22, cn[2]), (23, cn[5]), (24, cn[4]), (25, cn[2]), (26, cn[5]), (27, cn[4]), (28, cn[3]), (29, cn[0])],
        11: [(21, cn[0]), (22, cn[3]), (23, cn[2]), (24, cn[2]), (25, cn[5]), (26, cn[5]), (27, cn[4]), (28, cn[3]), (29, cn[0])],
        12: [(22, cn[1]), (23, cn[5]), (24, cn[5]), (25, cn[4]), (26, cn[4]), (27, cn[3]), (28, cn[2]), (29, cn[0])],
        # Middle and lower cloud lobes sweeping out from inside the shell cavity
        13: [(21, cn[1]), (22, cn[6]), (23, cn[5]), (24, cn[5]), (25, cn[3]), (26, cn[4]), (27, cn[3]), (28, cn[2]), (29, cn[0])],
        14: [(18, cn[1]), (19, cn[6]), (20, cn[5]), (21, cn[5]), (22, cn[4]), (23, cn[4]), (24, cn[3]), (25, cn[4]), (26, cn[3]), (27, cn[2]), (28, cn[0])],
        15: [(15, cn[2]), (16, cn[5]), (17, cn[6]), (18, cn[5]), (19, cn[5]), (20, cn[4]), (21, cn[4]), (22, cn[3]), (23, cn[4]), (24, cn[3]), (25, cn[2]), (26, cn[2]), (27, cn[0])],
        16: [(14, cn[2]), (15, cn[4]), (16, cn[4]), (17, cn[4]), (18, cn[3]), (19, cn[3]), (20, cn[2]), (21, cn[4]), (22, cn[4]), (23, cn[3]), (24, cn[2]), (25, cn[2]), (26, cn[0])],
        17: [(15, cn[0]), (16, cn[1]), (17, cn[1]), (18, cn[0]), (19, cn[1]), (20, cn[2]), (21, cn[2]), (22, cn[2]), (23, cn[1]), (24, cn[1]), (25, cn[0])],
        18: [(x, cn[0]) for x in range(20, 25)],
    }
    for y, row_pixels in cloud_rows.items():
        for x, col in row_pixels:
            px(img, x, y, col)

    return img


def draw_pocket_moon() -> Image.Image:
    """16x16 pale glowing crescent-moon-shaped stone lying on a small 3/4 top-down
    velvet cushion, with unevenly scattered crater dots (no pair of spots).
    """
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = RAMPS["ink"]
    pk = RAMPS["pink"]        # deep plum-crimson velvet cushion
    yl = RAMPS["yellow"]      # small gold corner tassels
    cw = RAMPS["coolwhite"]   # pale moonstone ramp
    wh = RAMPS["white"]       # bright lunar glow highlight
    tl = RAMPS["tile"]        # cool blue-slate crater dots

    # 1. Soft opaque contact shadow under the cushion
    hspan(img, 3, 12, 14, ink[0])
    px(img, 13, 13, ink[0])

    # 2. Small plush velvet cushion in 3/4 top-down view (x=1..14, y=5..13)
    draw.rectangle([2, 6, 13, 12], fill=pk[1])
    hspan(img, 2, 13, 5, pk[0])
    hspan(img, 3, 12, 13, pk[0])
    for y in range(6, 12):
        px(img, 1, y, pk[0])
        px(img, 14, y, pk[0])
    px(img, 2, 12, pk[0])
    px(img, 13, 12, pk[0])

    # Corner gold tassels
    px(img, 1, 5, yl[4])
    px(img, 14, 5, yl[2])
    px(img, 1, 12, yl[4])
    px(img, 1, 13, yl[2])
    px(img, 14, 12, yl[3])
    px(img, 14, 13, yl[2])

    # Cushion top plane lighting (left bolster, center seat, front rim) & front face depth
    for y in range(6, 11):
        px(img, 2, y, pk[3])
    px(img, 3, 9, pk[2])
    px(img, 3, 10, pk[3])
    px(img, 4, 10, pk[3])
    px(img, 8, 6, pk[2])
    px(img, 9, 6, pk[1])
    px(img, 11, 10, pk[2])
    # Plush front face of pillow (y=11..12)
    hspan(img, 2, 7, 11, pk[2])
    hspan(img, 8, 13, 11, pk[1])
    hspan(img, 3, 6, 12, pk[2])
    hspan(img, 7, 12, 12, pk[1])

    # 3. Pale glowing crescent-moon-shaped stone lying on the cushion (x=3..12, y=1..10)
    moon_rows = {
        1: [(5, cw[1]), (6, cw[1]), (7, cw[1]), (8, cw[1])],
        2: [(4, cw[1]), (5, wh[6]), (6, wh[6]), (7, cw[5]), (8, cw[4]), (9, cw[0])],
        3: [(3, cw[1]), (4, wh[6]), (5, cw[5]), (6, cw[4]), (7, cw[0])],
        4: [(3, cw[1]), (4, wh[6]), (5, cw[4]), (6, cw[3]), (7, cw[0]), (10, cw[1]), (11, cw[0])],
        5: [(3, cw[1]), (4, wh[6]), (5, cw[5]), (6, cw[4]), (7, cw[0]), (10, cw[1]), (11, cw[5]), (12, cw[0])],
        6: [(3, cw[1]), (4, cw[5]), (5, cw[5]), (6, cw[4]), (7, cw[0]), (10, cw[1]), (11, cw[4]), (12, cw[0])],
        7: [(3, cw[1]), (4, cw[5]), (5, cw[4]), (6, cw[4]), (7, cw[4]), (8, cw[1]), (9, cw[1]), (10, cw[4]), (11, cw[3]), (12, cw[0])],
        8: [(3, cw[0]), (4, cw[2]), (5, cw[5]), (6, wh[6]), (7, cw[4]), (8, cw[4]), (9, cw[4]), (10, cw[3]), (11, cw[2]), (12, cw[0])],
        # 3D front thickness face of the carved crescent stone
        9: [(4, cw[0]), (5, cw[2]), (6, cw[3]), (7, cw[3]), (8, cw[2]), (9, cw[2]), (10, cw[1]), (11, cw[0])],
        # Bottom outline nestled into the velvet cushion
        10: [(x, cw[0]) for x in range(5, 11)],
    }
    for y, row_pixels in moon_rows.items():
        for x, col in row_pixels:
            px(img, x, y, col)

    # 4. Unevenly scattered crater dots along the crescent (5 asymmetric single-pixel craters)
    px(img, 5, 4, tl[4])   # upper-left arc crater
    px(img, 5, 7, tl[3])   # lower-left belly crater
    px(img, 8, 8, cw[2])   # shallow central-bottom dimple
    px(img, 10, 8, tl[4])  # lower-right crater
    px(img, 11, 6, cw[2])  # faint pit on right horn

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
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
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main() -> None:
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cloud-conch", (32, 32), draw_cloud_conch()),
        ("fa-pocket-moon", (16, 16), draw_pocket_moon()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()