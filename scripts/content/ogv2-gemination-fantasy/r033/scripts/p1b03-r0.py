import math
import os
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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}

VALID_RGBS: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in RAMP.values() for c in cols
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if not (0 <= x < w and 0 <= y < h):
        raise ValueError(f"Pixel ({x}, {y}) out of bounds for size {img.size}")
    img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def draw_block_footstool() -> Image.Image:
    """fa-dwarven-block-footstool: 32x16 px.
    A thick oxblood leather footstool bridges two outward-sloping stone feet,
    leaving a broad trapezoidal gap below the padded top.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    M = RAMP["maple"]     # oxblood leather: 0..5
    S = RAMP["stone"]     # carved granite feet: 0..6
    Y = RAMP["yellow"]    # brass upholstery tacks: 0..5
    P = RAMP["pavement"]  # soft opaque contact shadow: 0..6

    # 1. Soft opaque contact shadows under the two stone feet only (leaving trapezoidal gap open)
    hline(img, 2, 8, 15, P[0])
    px(img, 1, 15, P[1])
    px(img, 9, 15, P[1])

    hline(img, 23, 29, 15, P[0])
    px(img, 22, 15, P[1])
    px(img, 30, 15, P[1])
    px(img, 31, 14, P[1])

    # 2. Outward-sloping carved stone feet (y = 9..14)
    # Gap widens smoothly from 8px (x=12..19 at y=9) to 14px (x=9..22 at y=13..14)
    left_bounds = {
        9: (4, 11),
        10: (3, 10),
        11: (3, 10),
        12: (2, 9),
        13: (1, 8),
        14: (1, 8),
    }
    right_bounds = {
        9: (20, 27),
        10: (21, 28),
        11: (21, 28),
        12: (22, 29),
        13: (23, 30),
        14: (23, 30),
    }

    for y in range(9, 15):
        lx1, lx2 = left_bounds[y]
        rx1, rx2 = right_bounds[y]

        if y == 14:
            hline(img, lx1, lx2, y, S[0])
            hline(img, rx1, rx2, y, S[0])
            continue

        # Left stone foot outlines
        px(img, lx1, y, S[0])
        px(img, lx2, y, S[0])

        # Right stone foot outlines
        px(img, rx1, y, S[0])
        px(img, rx2, y, S[0])

        if y == 9:
            # Cast shadow directly under padded leather top
            hline(img, lx1 + 1, lx2 - 1, y, S[1])
            px(img, lx1 + 1, y, S[2])
            hline(img, rx1 + 1, rx2 - 1, y, S[1])
        else:
            # Left foot: bright outer-left bevel, stone front face, darker inner depth plane
            px(img, lx1 + 1, y, S[5] if y <= 11 else S[4])
            px(img, lx1 + 2, y, S[4])
            px(img, lx1 + 3, y, S[4] if y <= 11 else S[3])
            px(img, lx1 + 4, y, S[3])
            px(img, lx2 - 2, y, S[2])
            px(img, lx2 - 1, y, S[1])

            # Right foot: inner-left slope bevel, mid granite front face, shaded outer-right slope
            px(img, rx1 + 1, y, S[2] if y == 10 else S[3])
            px(img, rx1 + 2, y, S[4] if y <= 11 else S[3])
            px(img, rx1 + 3, y, S[3])
            px(img, rx1 + 4, y, S[3] if y <= 11 else S[2])
            px(img, rx2 - 2, y, S[2])
            px(img, rx2 - 1, y, S[1])

            # Dwarven horizontal chisel groove on both stone feet
            if y == 12:
                hline(img, lx1 + 2, lx1 + 4, y, S[2])
                hline(img, rx1 + 2, rx1 + 4, y, S[2])
            elif y == 13:
                hline(img, lx1 + 2, lx1 + 3, y, S[5])
                hline(img, rx1 + 2, rx1 + 3, y, S[4])

    # 3. Thick padded oxblood leather top (y = 1..8)
    # Back outline
    hline(img, 4, 27, 1, M[0])

    # Top plane (y = 2..4) - ~36% of object height including bolster roll at y = 5
    px(img, 3, 2, M[0])
    hline(img, 4, 9, 2, M[5])
    hline(img, 10, 17, 2, M[4])
    hline(img, 18, 24, 2, M[3])
    hline(img, 25, 27, 2, M[2])
    px(img, 28, 2, M[0])

    px(img, 2, 3, M[0])
    hline(img, 3, 13, 3, M[4])
    hline(img, 14, 23, 3, M[3])
    hline(img, 24, 28, 3, M[2])
    px(img, 29, 3, M[0])

    px(img, 2, 4, M[0])
    hline(img, 3, 15, 4, M[4])
    hline(img, 16, 24, 4, M[3])
    hline(img, 25, 28, 4, M[2])
    px(img, 29, 4, M[0])

    # Leather button-tufting dimples on top surface
    for tx in (9, 16, 23):
        px(img, tx, 3, M[1])
        px(img, tx - 1, 3, M[2])
        px(img, tx, 4, M[5] if tx < 23 else M[4])

    # Plump front bolster crest (y = 5)
    px(img, 2, 5, M[0])
    px(img, 3, 5, M[4])
    hline(img, 4, 15, 5, M[5])
    hline(img, 16, 23, 5, M[4])
    hline(img, 24, 28, 5, M[3])
    px(img, 29, 5, M[0])

    # Thick front vertical padded leather face (y = 6..7)
    px(img, 2, 6, M[0])
    hline(img, 3, 13, 6, M[3])
    hline(img, 14, 23, 6, M[2])
    hline(img, 24, 28, 6, M[1])
    px(img, 29, 6, M[0])

    # Subtle vertical pleat shadows under the tufts
    for tx in (9, 16, 23):
        px(img, tx, 6, M[1])
        if tx < 23:
            px(img, tx - 1, 6, M[4] if tx == 9 else M[3])

    # Lower leather welt with dwarven brass upholstery studs (y = 7)
    px(img, 2, 7, M[0])
    hline(img, 3, 12, 7, M[2])
    hline(img, 13, 28, 7, M[1])
    px(img, 29, 7, M[0])

    for sx in (5, 9, 13, 18, 22, 26):
        px(img, sx, 7, Y[4] if sx <= 18 else Y[3])

    # Bottom leather cushion outline (y = 8)
    hline(img, 3, 28, 8, M[0])

    return img


def _draw_amber_horn(img: Image.Image, mx: int, my: int) -> None:
    """Draws one large amber drinking horn tip-down with a 12x7 cream-lined oval mouth at (mx, my)."""
    O = RAMP["orange"]  # glowing amber horn: 0..5
    C = RAMP["cream"]   # cream-lined mouth & rim: 0..6
    K = RAMP["kuro"]    # basalt cradle clamp jaws: 0..7

    # Curved horn taper profile relative to mx (17 rows below my+5, tapering to a curved tip)
    taper = [
        (1, 10),  # r=0  (10px)
        (1, 10),  # r=1  (10px)
        (1, 10),  # r=2  (10px)
        (2, 10),  # r=3  (9px)
        (2, 10),  # r=4  (9px)
        (2, 9),   # r=5  (8px)
        (3, 9),   # r=6  (7px)
        (3, 9),   # r=7  (7px)
        (4, 9),   # r=8  (6px)
        (4, 9),   # r=9  (6px)
        (5, 9),   # r=10 (5px)
        (5, 9),   # r=11 (5px)
        (6, 9),   # r=12 (4px)
        (6, 9),   # r=13 (4px)
        (7, 9),   # r=14 (3px)
        (8, 9),   # r=15 (2px)
        (8, 9),   # r=16 (2px pointed tip)
    ]

    for r, (dxl, dxr) in enumerate(taper):
        y = my + 5 + r
        xl = mx + dxl
        xr = mx + dxr
        span = dxr - dxl + 1

        if r == 16:
            px(img, xl, y, O[0])
            px(img, xr, y, O[0])
            continue

        if span == 2:
            px(img, xl, y, O[0])
            px(img, xr, y, O[2])
            continue

        if span == 3:
            px(img, xl, y, O[0])
            px(img, xl + 1, y, O[4])
            px(img, xr, y, O[0])
            continue

        # Outlines in dark amber
        px(img, xl, y, O[0])
        px(img, xr, y, O[0])

        # Cylindrical amber shading across interior pixels (top-left light)
        inner_w = span - 2
        for i in range(inner_w):
            x = xl + 1 + i
            frac = i / max(1, inner_w - 1)
            if r <= 2:
                # Slight shadow tuck right beneath the overhanging cream collar
                col = O[2] if frac < 0.5 else O[1]
            else:
                if i == 0:
                    col = O[4]
                elif i == 1 and r <= 11:
                    col = O[5]
                elif frac < 0.55:
                    col = O[3]
                elif frac < 0.82:
                    col = O[2]
                else:
                    col = O[1]

                # Natural curved horn growth ridges
                if (r == 5 and i >= 1) or (r == 6 and i >= 3) or (r == 10 and i >= 1):
                    if col == O[5]:
                        col = O[4]
                    elif col == O[4]:
                        col = O[3]
                    elif col == O[3]:
                        col = O[2]

            px(img, x, y, col)

    # Carved basalt socket jaws gripping the horn mid-body in the stepped stand (r = 8..10)
    jy = my + 5 + 8
    dxl8, dxr8 = taper[8]
    l_jaw = mx + dxl8 - 1
    r_jaw = mx + dxr8
    # Left stone clamp jaw
    px(img, l_jaw, jy, K[0])
    px(img, l_jaw + 1, jy, K[6])
    px(img, l_jaw, jy + 1, K[0])
    px(img, l_jaw + 1, jy + 1, K[3])
    px(img, l_jaw + 1, jy + 2, K[0])
    # Right stone clamp jaw
    px(img, r_jaw, jy, K[5])
    px(img, r_jaw + 1, jy, K[0])
    px(img, r_jaw, jy + 1, K[2])
    px(img, r_jaw + 1, jy + 1, K[0])
    px(img, r_jaw, jy + 2, K[0])

    # Cream-lined 12x7 oval mouth tilted toward the viewer
    # Row 0: top outer outline
    hline(img, mx + 3, mx + 8, my + 0, C[0])

    # Row 1: upper cream rim
    px(img, mx + 1, my + 1, C[0])
    px(img, mx + 2, my + 1, C[0])
    hline(img, mx + 3, mx + 5, my + 1, C[6])
    hline(img, mx + 6, mx + 7, my + 1, C[5])
    px(img, mx + 8, my + 1, C[4])
    px(img, mx + 9, my + 1, C[0])
    px(img, mx + 10, my + 1, C[0])

    # Row 2: rim + shaded upper-left concave interior wall
    px(img, mx + 0, my + 2, C[0])
    px(img, mx + 1, my + 2, C[6])
    px(img, mx + 2, my + 2, C[4])
    hline(img, mx + 3, mx + 5, my + 2, C[1])
    hline(img, mx + 6, mx + 7, my + 2, C[2])
    px(img, mx + 8, my + 2, C[3])
    px(img, mx + 9, my + 2, C[4])
    px(img, mx + 10, my + 2, C[4])
    px(img, mx + 11, my + 2, C[0])

    # Row 3: deep horn throat on left-center, sunlit inner cream lining on right
    px(img, mx + 0, my + 3, C[0])
    px(img, mx + 1, my + 3, C[6])
    px(img, mx + 2, my + 3, C[1])
    hline(img, mx + 3, mx + 4, my + 3, C[0])
    hline(img, mx + 5, mx + 6, my + 3, C[2])
    hline(img, mx + 7, mx + 8, my + 3, C[4])
    px(img, mx + 9, my + 3, C[5])
    px(img, mx + 10, my + 3, C[3])
    px(img, mx + 11, my + 3, C[0])

    # Row 4: sunlit lower-right concave cream lining
    px(img, mx + 0, my + 4, C[0])
    px(img, mx + 1, my + 4, C[5])
    px(img, mx + 2, my + 4, C[4])
    hline(img, mx + 3, mx + 4, my + 4, C[3])
    hline(img, mx + 5, mx + 7, my + 4, C[5])
    px(img, mx + 8, my + 4, C[6])
    px(img, mx + 9, my + 4, C[4])
    px(img, mx + 10, my + 4, C[2])
    px(img, mx + 11, my + 4, C[0])

    # Row 5: thick turned-over front cream rim
    px(img, mx + 1, my + 5, C[0])
    px(img, mx + 2, my + 5, C[0])
    hline(img, mx + 3, mx + 5, my + 5, C[5])
    hline(img, mx + 6, mx + 7, my + 5, C[4])
    px(img, mx + 8, my + 5, C[3])
    px(img, mx + 9, my + 5, C[0])
    px(img, mx + 10, my + 5, C[0])

    # Row 6: crisp lower outline of the cream rim lip
    hline(img, mx + 3, mx + 8, my + 6, C[0])


def draw_drinking_horn_rack() -> Image.Image:
    """fa-dwarven-drinking-horn-rack: 48x32 px.
    Three large amber drinking horns sit tip-down in a stepped basalt stand,
    with their cream-lined oval mouths tilted toward the viewer.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    K = RAMP["kuro"]      # stepped basalt stand: 0..7
    INK = RAMP["ink"]     # ground contact shadow: 0..2
    P = RAMP["pavement"]  # outer shadow edge: 0..6

    # 1. Soft opaque contact shadow under the basalt plinth (y = 29..30)
    hline(img, 4, 44, 30, INK[0])
    px(img, 3, 30, P[0])
    px(img, 45, 30, P[0])
    px(img, 46, 29, P[0])

    # 2. Stepped Basalt Stand (stepped both ziggurat-wise left-center-right AND back-to-front)
    # 2a. Center highest upper tier (x = 17..30, top plane y = 11..15, riser y = 16..21)
    hline(img, 17, 30, 11, K[0])
    rect(img, 18, 12, 29, 14, K[4])
    vline(img, 18, 12, 14, K[5])
    hline(img, 18, 25, 15, K[6])
    hline(img, 26, 29, 15, K[5])
    vline(img, 17, 11, 21, K[0])
    vline(img, 30, 11, 21, K[0])
    rect(img, 18, 16, 29, 21, K[2])
    rect(img, 18, 16, 20, 20, K[3])
    rect(img, 21, 16, 27, 21, K[1])  # recessed dark basalt alcove behind center horn

    # 2b. Left middle upper tier (x = 5..16, top plane y = 13..17, riser y = 18..23)
    hline(img, 5, 16, 13, K[0])
    vline(img, 5, 13, 23, K[0])
    rect(img, 6, 14, 16, 16, K[4])
    vline(img, 6, 14, 16, K[5])
    vline(img, 16, 14, 16, K[3])  # cast shadow from raised center step
    hline(img, 6, 13, 17, K[6])
    hline(img, 14, 16, 17, K[5])
    rect(img, 6, 18, 16, 23, K[2])
    rect(img, 6, 18, 7, 22, K[3])
    rect(img, 8, 18, 14, 23, K[1])  # recessed dark alcove behind left horn

    # 2c. Right middle upper tier (x = 31..42, top plane y = 13..17, riser y = 18..23)
    hline(img, 31, 42, 13, K[0])
    vline(img, 42, 13, 23, K[0])
    rect(img, 31, 14, 41, 16, K[4])
    vline(img, 31, 14, 16, K[2])  # cast shadow from taller center step on left
    vline(img, 32, 14, 16, K[3])
    hline(img, 31, 38, 17, K[5])
    hline(img, 39, 41, 17, K[4])
    rect(img, 31, 18, 41, 23, K[2])
    vline(img, 41, 18, 23, K[1])
    rect(img, 34, 18, 40, 23, K[1])  # recessed dark alcove behind right horn

    # 2d. Outer stepped wing buttresses (x = 3..4 and x = 43..44, y = 18..24)
    hline(img, 3, 4, 18, K[0])
    vline(img, 3, 18, 24, K[0])
    px(img, 4, 19, K[5])
    px(img, 4, 20, K[6])
    vline(img, 4, 21, 23, K[3])

    hline(img, 43, 44, 18, K[0])
    vline(img, 44, 18, 24, K[0])
    px(img, 43, 19, K[3])
    px(img, 43, 20, K[4])
    vline(img, 43, 21, 23, K[1])

    # 2e. Lower front stepped plinth (center front step raised 2px at y = 22..29, side steps y = 24..29)
    # Left lower plinth step (x = 2..16, y = 24..29)
    hline(img, 2, 16, 24, K[4])
    px(img, 2, 24, K[0])
    hline(img, 3, 16, 25, K[4])
    hline(img, 3, 14, 26, K[6])
    hline(img, 15, 16, 26, K[5])
    rect(img, 3, 27, 16, 28, K[2])
    hline(img, 3, 7, 27, K[3])
    vline(img, 2, 24, 29, K[0])
    hline(img, 2, 16, 29, K[0])

    # Right lower plinth step (x = 31..45, y = 24..29)
    hline(img, 31, 45, 24, K[3])
    px(img, 45, 24, K[0])
    hline(img, 31, 44, 25, K[4])
    hline(img, 31, 40, 26, K[5])
    hline(img, 41, 44, 26, K[4])
    rect(img, 31, 27, 44, 28, K[2])
    rect(img, 40, 27, 44, 28, K[1])
    vline(img, 45, 24, 29, K[0])
    hline(img, 31, 45, 29, K[0])

    # Center raised lower plinth step (x = 17..30, y = 22..29)
    vline(img, 17, 22, 29, K[0])
    vline(img, 30, 22, 29, K[0])
    rect(img, 18, 22, 29, 23, K[4])
    vline(img, 18, 22, 23, K[5])
    hline(img, 18, 26, 24, K[6])
    hline(img, 27, 29, 24, K[5])
    rect(img, 18, 25, 29, 28, K[2])
    rect(img, 18, 25, 21, 27, K[3])
    vline(img, 29, 25, 28, K[1])
    hline(img, 17, 30, 29, K[0])

    # Dwarven carved vertical block joints & tip-cradle sockets on lower steps
    for gx in (8, 22, 37):
        gy1 = 25 if gx == 22 else 27
        vline(img, gx, gy1, 28, K[1])
        vline(img, gx + 1, gy1, 28, K[3] if gx < 37 else K[2])

    # Carved socket cups on the lower basalt ledges where each horn tip rests
    for tx, ty in ((11, 25), (25, 23), (39, 25)):
        hline(img, tx, tx + 3, ty, K[1])
        hline(img, tx + 1, tx + 2, ty + 1, K[5])

    # 3. Three large amber drinking horns sitting tip-down in the stepped stand
    _draw_amber_horn(img, 4, 4)
    _draw_amber_horn(img, 18, 2)
    _draw_amber_horn(img, 32, 4)

    return img


def _draw_round_loaf(img: Image.Image, lx: int, ly: int) -> None:
    """Draws an 8x6 plump round brown bread loaf with a baked score slash at (lx, ly)."""
    W = RAMP["wood"]    # brown bread crust: 0..6
    CD = RAMP["cedar"]  # golden score slash: 0..6

    # dy = 0: rounded top crown
    hline(img, lx + 2, lx + 5, ly + 0, W[0])

    # dy = 1: upper dome highlight
    px(img, lx + 1, ly + 1, W[0])
    hline(img, lx + 2, lx + 3, ly + 1, W[6])
    hline(img, lx + 4, lx + 5, ly + 1, W[5])
    px(img, lx + 6, ly + 1, W[0])

    # dy = 2: full round width + diagonal baker's score slash
    px(img, lx + 0, ly + 2, W[0])
    hline(img, lx + 1, lx + 2, ly + 2, W[6])
    px(img, lx + 3, ly + 2, CD[6])
    px(img, lx + 4, ly + 2, CD[5])
    px(img, lx + 5, ly + 2, W[5])
    px(img, lx + 6, ly + 2, W[4])
    px(img, lx + 7, ly + 2, W[0])

    # dy = 3: full round width + continuation of score slash
    px(img, lx + 0, ly + 3, W[0])
    px(img, lx + 1, ly + 3, W[5])
    px(img, lx + 2, ly + 3, W[6])
    px(img, lx + 3, ly + 3, W[4])
    px(img, lx + 4, ly + 3, CD[5])
    px(img, lx + 5, ly + 3, W[4])
    px(img, lx + 6, ly + 3, W[3])
    px(img, lx + 7, ly + 3, W[0])

    # dy = 4: lower plump belly of loaf
    px(img, lx + 0, ly + 4, W[0])
    px(img, lx + 1, ly + 4, W[4])
    hline(img, lx + 2, lx + 4, ly + 4, W[5])
    px(img, lx + 5, ly + 4, W[3])
    px(img, lx + 6, ly + 4, W[2])
    px(img, lx + 7, ly + 4, W[0])

    # dy = 5: bottom tucked into the drawer interior
    px(img, lx + 1, ly + 5, W[0])
    hline(img, lx + 2, lx + 3, ly + 5, W[3])
    hline(img, lx + 4, lx + 5, ly + 5, W[2])
    px(img, lx + 6, ly + 5, W[0])


def draw_copper_warming_drawer() -> Image.Image:
    """fa-dwarven-copper-warming-drawer: 32x32 px.
    A squat copper warming chest stands on iron skids, its thick lower drawer
    pulled forward to reveal two round brown loaves.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    CU = RAMP["aka"]       # polished dwarven copper: 0..7
    ST = RAMP["steel"]     # forged iron skids & pull handle: 0..6
    DW = RAMP["darkwood"]  # deep warm drawer cavity interior: 0..5
    AS = RAMP["asphalt"]   # soft opaque contact shadow: 0..5
    INK = RAMP["ink"]      # deep undercarriage shadow: 0..2

    # 1. Soft opaque contact shadows under the two iron skids + under-drawer tuck
    hline(img, 2, 6, 30, AS[0])
    px(img, 7, 30, AS[1])
    px(img, 7, 29, AS[0])

    hline(img, 25, 29, 30, AS[0])
    px(img, 24, 30, AS[1])
    px(img, 30, 30, AS[1])
    px(img, 24, 29, AS[0])
    px(img, 30, 29, AS[1])

    # Attached shadow directly beneath the pulled-out drawer (y = 28), leaving y = 29..30 open between skids
    hline(img, 7, 24, 28, INK[0])

    # 2. Forged iron skids on left (x = 2..6) and right (x = 25..29), y = 23..29
    # Left iron skid stanchion & upturned sled-runner bar
    rect(img, 3, 24, 5, 28, ST[2])
    vline(img, 3, 24, 29, ST[0])
    vline(img, 6, 24, 29, ST[0])
    vline(img, 4, 24, 26, ST[3])
    px(img, 4, 25, ST[5])  # iron rivet bolt
    # Upturned front sled toe on left skid (x = 2)
    px(img, 2, 25, ST[0])
    px(img, 2, 26, ST[5])
    px(img, 2, 27, ST[3])
    px(img, 2, 28, ST[0])
    # Horizontal runner highlight & floor base
    hline(img, 3, 5, 27, ST[4])
    px(img, 3, 27, ST[5])
    hline(img, 3, 5, 28, ST[2])
    hline(img, 3, 6, 29, ST[0])

    # Right iron skid stanchion & upturned sled-runner bar
    rect(img, 26, 24, 28, 28, ST[1])
    vline(img, 25, 24, 29, ST[0])
    vline(img, 28, 24, 29, ST[0])
    vline(img, 26, 24, 26, ST[2])
    px(img, 26, 25, ST[4])  # iron rivet bolt
    # Upturned front sled toe on right skid (x = 29)
    px(img, 29, 25, ST[0])
    px(img, 29, 26, ST[3])
    px(img, 29, 27, ST[2])
    px(img, 29, 28, ST[0])
    # Horizontal runner highlight & floor base
    hline(img, 26, 28, 27, ST[3])
    hline(img, 26, 28, 28, ST[1])
    hline(img, 25, 28, 29, ST[0])

    # 3. Squat copper warming chest body (x = 3..28, y = 2..23)
    # 3a. Top plane (y = 2..10, 9px tall = 33% of chest height)
    hline(img, 4, 27, 2, CU[0])
    vline(img, 3, 3, 23, CU[0])
    vline(img, 28, 3, 23, CU[0])

    # Top copper bevel border
    hline(img, 4, 9, 3, CU[7])
    hline(img, 10, 20, 3, CU[6])
    hline(img, 21, 27, 3, CU[5])

    rect(img, 4, 4, 27, 9, CU[5])
    rect(img, 4, 4, 5, 9, CU[6])
    px(img, 4, 4, CU[7])
    px(img, 4, 5, CU[7])
    rect(img, 26, 4, 27, 9, CU[4])
    vline(img, 27, 5, 9, CU[3])
    hline(img, 18, 26, 9, CU[4])

    # Recessed copper warming lid plate on top (x = 6..25, y = 4..8)
    hline(img, 6, 25, 4, CU[3])
    vline(img, 6, 4, 8, CU[3])
    hline(img, 7, 25, 8, CU[6])
    vline(img, 25, 5, 8, CU[6])
    rect(img, 7, 5, 16, 7, CU[5])
    rect(img, 17, 5, 24, 7, CU[4])
    # Subtle warming heat-vent perforations on top plate
    for vx in (9, 13, 18, 22):
        px(img, vx, 6, CU[2])
        px(img, vx + 1, 6, CU[6])

    # Front top edge highlight ridge (y = 10)
    hline(img, 4, 12, 10, CU[7])
    hline(img, 13, 22, 10, CU[6])
    hline(img, 23, 27, 10, CU[5])

    # 3b. Upper front copper chest wall (y = 11..15)
    rect(img, 4, 11, 9, 14, CU[5])
    rect(img, 10, 11, 19, 14, CU[4])
    rect(img, 20, 11, 25, 14, CU[3])
    rect(img, 26, 11, 27, 14, CU[2])

    # Embossed dwarven riveted band across upper chest front
    hline(img, 6, 25, 12, CU[2])
    hline(img, 6, 16, 13, CU[5])
    hline(img, 17, 25, 13, CU[4])
    for rx in (5, 11, 20, 26):
        px(img, rx, 12, CU[6] if rx <= 11 else CU[5])

    # Overhanging chest lintel above drawer cavity (y = 15)
    hline(img, 4, 5, 15, CU[4])
    hline(img, 6, 25, 15, CU[0])
    hline(img, 26, 27, 15, CU[2])

    # 3c. Left and right chest side pilasters flanking the drawer (y = 16..23)
    rect(img, 4, 16, 5, 19, CU[5])
    rect(img, 4, 20, 5, 22, CU[4])
    vline(img, 5, 19, 22, CU[3])
    hline(img, 3, 5, 23, CU[0])

    vline(img, 26, 16, 22, CU[1])  # cast shadow beside pulled-forward drawer
    vline(img, 27, 16, 22, CU[2])
    hline(img, 26, 28, 23, CU[0])

    # 4. Pulled-forward thick lower drawer + two round brown loaves (x = 6..25, y = 15..27)
    # Drawer side rims & dark warm interior cavity (y = 16..20)
    vline(img, 6, 16, 27, CU[0])
    vline(img, 25, 16, 27, CU[0])
    vline(img, 7, 16, 20, CU[6])
    vline(img, 24, 16, 20, CU[4])
    rect(img, 8, 16, 23, 20, DW[0])
    hline(img, 8, 23, 16, DW[1])

    # Two plump round brown loaves sitting side-by-side inside the pulled-out drawer
    _draw_round_loaf(img, 8, 15)
    _draw_round_loaf(img, 16, 15)

    # Thick copper drawer front face (x = 6..25, y = 21..27)
    # Top edge of thick drawer front wall (y = 21)
    hline(img, 7, 14, 21, CU[7])
    hline(img, 15, 21, 21, CU[6])
    hline(img, 22, 24, 21, CU[5])

    # Front copper panel shading (y = 22..26)
    rect(img, 7, 22, 10, 26, CU[5])
    vline(img, 7, 22, 25, CU[6])
    rect(img, 11, 22, 18, 26, CU[4])
    rect(img, 19, 22, 22, 26, CU[3])
    rect(img, 23, 22, 24, 26, CU[2])
    hline(img, 19, 24, 26, CU[1])

    # Corner copper rivets on drawer face
    for rx, ry in ((8, 23), (8, 25), (23, 23), (23, 25)):
        px(img, rx, ry, CU[6] if rx < 16 else CU[4])

    # Sturdy forged iron drawer pull handle in center (x = 12..19, y = 23..25)
    hline(img, 13, 18, 23, ST[0])
    px(img, 12, 24, ST[2])
    hline(img, 13, 15, 24, ST[5])
    hline(img, 16, 18, 24, ST[3])
    px(img, 19, 24, ST[1])
    hline(img, 12, 19, 25, ST[0])
    # Handle drop shadow on copper drawer front
    hline(img, 13, 19, 26, CU[1])

    # Bottom outline of thick copper drawer (y = 27)
    hline(img, 6, 25, 27, CU[0])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Invalid image mode {img.mode}; expected RGBA")
    if img.size != expected_size:
        raise ValueError(f"Invalid image size {img.size}; expected {expected_size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"Pixel index {idx} has non-binary alpha {a}")
        if a == 255 and (r, g, b) not in VALID_RGBS:
            raise ValueError(
                f"Pixel index {idx} has off-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x})"
            )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-block-footstool", (32, 16), draw_block_footstool()),
        ("fa-dwarven-drinking-horn-rack", (48, 32), draw_drinking_horn_rack()),
        ("fa-dwarven-copper-warming-drawer", (32, 32), draw_copper_warming_drawer()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()