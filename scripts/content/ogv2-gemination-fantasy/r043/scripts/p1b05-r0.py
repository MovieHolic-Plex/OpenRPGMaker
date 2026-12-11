import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

random.seed(42)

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


P: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in P.values() for c in cols
}
CLEAR = (0, 0, 0, 0)


def pset(img: Image.Image, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def hline(img: Image.Image, x1: int, x2: int, y: int, c: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        pset(img, x, y, c)


def vline(img: Image.Image, x: int, y1: int, y2: int, c: tuple[int, int, int, int]) -> None:
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        pset(img, x, y, c)


def rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, c: tuple[int, int, int, int]) -> None:
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, c)


def draw_loaf(img: Image.Image, x0: int, y0: int, shade_shift: int = 0) -> None:
    """Draws an 8x9 golden scored artisan bread loaf at (x0..x0+7, y0..y0+8)."""
    o = P["orange"]
    y = P["yellow"]
    cr = P["cream"]

    spans = {
        0: (2, 5),
        1: (1, 6),
        2: (0, 7),
        3: (0, 7),
        4: (0, 7),
        5: (0, 7),
        6: (0, 7),
        7: (1, 6),
        8: (2, 5),
    }

    for dy, (sx, ex) in spans.items():
        for dx in range(sx, ex + 1):
            is_edge = (
                dy == 0
                or dy == 8
                or dx == sx
                or dx == ex
                or (dy == 1 and (dx == 1 or dx == 6))
                or (dy == 7 and (dx == 1 or dx == 6))
            )
            if is_edge:
                pset(img, x0 + dx, y0 + dy, o[0])
                continue

            # Top-left lit golden dome shading
            dist = (dx - 1.8) * 0.75 + (dy - 1.8) * 0.9 + shade_shift * 0.35
            if dist < 1.3:
                col = y[4]
            elif dist < 2.3:
                col = o[4]
            elif dist < 3.4:
                col = o[3]
            elif dist < 4.5:
                col = o[2]
            else:
                col = o[1]
            pset(img, x0 + dx, y0 + dy, col)

    # Diagonal baker score slashes across top plane
    pset(img, x0 + 2, y0 + 3, cr[5])
    pset(img, x0 + 3, y0 + 2, cr[6] if shade_shift == 0 else cr[5])
    pset(img, x0 + 3, y0 + 3, y[4])

    pset(img, x0 + 4, y0 + 4, cr[5])
    pset(img, x0 + 5, y0 + 3, y[5])
    pset(img, x0 + 5, y0 + 4, o[3])


def draw_cart_wheel(img: Image.Image, side: str) -> None:
    """Draws a 3/4 foreshortened spoked wooden wheel on left (x=1..8) or right (x=39..46)."""
    dw = P["darkwood"]
    wd = P["wood"]
    st = P["steel"]

    is_left = side == "left"
    bx = 2 if is_left else 39  # 7px wide wheel body: bx..bx+6, y=13..28

    row_spans = {
        13: (2, 4),
        14: (1, 5),
        15: (0, 6),
        16: (0, 6),
        17: (0, 6),
        18: (0, 6),
        19: (0, 6),
        20: (0, 6),
        21: (0, 6),
        22: (0, 6),
        23: (0, 6),
        24: (0, 6),
        25: (0, 6),
        26: (0, 6),
        27: (1, 5),
        28: (2, 4),
    }

    for wy, (sx, ex) in row_spans.items():
        for dx in range(sx, ex + 1):
            px = bx + dx
            is_outline = (
                wy in (13, 28)
                or dx in (sx, ex)
                or (wy in (14, 27) and dx in (1, 5))
            )
            if is_outline:
                pset(img, px, wy, dw[0])
            else:
                # Outer tire tread thickness vs inner rim
                if is_left:
                    if dx == 1:
                        col = dw[5] if wy < 19 else (dw[4] if wy < 24 else dw[2])
                    elif dx == 2:
                        col = dw[4] if wy < 18 else (dw[3] if wy < 24 else dw[1])
                    else:
                        col = dw[2] if wy < 20 else dw[1]
                else:
                    if dx == 5:
                        col = dw[3] if wy < 19 else (dw[2] if wy < 24 else dw[1])
                    elif dx == 4:
                        col = dw[4] if wy < 18 else (dw[3] if wy < 24 else dw[2])
                    else:
                        col = dw[2] if wy < 20 else dw[1]
                pset(img, px, wy, col)

    # Carve small transparent spoke windows with crisp darkwood[0] inner framing
    if is_left:
        # Upper and lower spoke openings on inner wheel face
        spoke_holes = [(5, 16), (5, 17), (5, 24), (5, 25)]
        for hx, hy in spoke_holes:
            pset(img, hx, hy, CLEAR)
        # Wooden spokes between holes & hub
        pset(img, 5, 18, wd[4])
        pset(img, 6, 18, dw[3])
        pset(img, 5, 23, wd[3])
        pset(img, 6, 23, dw[2])
        pset(img, 6, 16, dw[0])
        pset(img, 6, 17, dw[0])
        pset(img, 4, 16, dw[0])
        pset(img, 4, 17, dw[0])
        pset(img, 5, 15, dw[0])
        pset(img, 6, 24, dw[0])
        pset(img, 6, 25, dw[0])
        pset(img, 4, 24, dw[0])
        pset(img, 4, 25, dw[0])
        pset(img, 5, 26, dw[0])

        # Steel hub & protruding outer axle cap (x=1..5, y=19..22)
        rect(img, 2, 19, 5, 22, st[1])
        pset(img, 3, 19, st[4])
        pset(img, 4, 19, st[3])
        pset(img, 3, 20, st[5])
        pset(img, 4, 20, st[4])
        pset(img, 3, 21, st[3])
        pset(img, 4, 21, st[2])
        pset(img, 1, 19, st[0])
        pset(img, 1, 20, st[0])
        pset(img, 1, 21, st[0])
        pset(img, 1, 22, st[0])
        pset(img, 2, 20, st[5])
        pset(img, 2, 21, st[3])
    else:
        spoke_holes = [(42, 16), (42, 17), (42, 24), (42, 25)]
        for hx, hy in spoke_holes:
            pset(img, hx, hy, CLEAR)
        pset(img, 42, 18, wd[3])
        pset(img, 41, 18, dw[2])
        pset(img, 42, 23, wd[2])
        pset(img, 41, 23, dw[1])
        pset(img, 41, 16, dw[0])
        pset(img, 41, 17, dw[0])
        pset(img, 43, 16, dw[0])
        pset(img, 43, 17, dw[0])
        pset(img, 42, 15, dw[0])
        pset(img, 41, 24, dw[0])
        pset(img, 41, 25, dw[0])
        pset(img, 43, 24, dw[0])
        pset(img, 43, 25, dw[0])
        pset(img, 42, 26, dw[0])

        # Steel hub & protruding outer axle cap (x=42..46, y=19..22)
        rect(img, 42, 19, 45, 22, st[1])
        pset(img, 43, 19, st[3])
        pset(img, 44, 19, st[4])
        pset(img, 43, 20, st[4])
        pset(img, 44, 20, st[5])
        pset(img, 43, 21, st[2])
        pset(img, 44, 21, st[3])
        pset(img, 46, 19, st[0])
        pset(img, 46, 20, st[0])
        pset(img, 46, 21, st[0])
        pset(img, 46, 22, st[0])
        pset(img, 45, 20, st[4])
        pset(img, 45, 21, st[2])


def build_breadcart() -> Image.Image:
    """fa-birch-scroll-top-breadcart: 48x32 px."""
    img = Image.new("RGBA", (48, 32), CLEAR)
    asp = P["asphalt"]
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    wh = P["white"]
    st = P["steel"]
    sw = P["straw"]
    yl = P["yellow"]

    # 1. Soft opaque contact shadow on ground
    hline(img, 10, 37, 27, asp[2])
    hline(img, 11, 36, 28, asp[2])
    hline(img, 13, 34, 27, asp[1])
    hline(img, 12, 16, 29, asp[2])
    hline(img, 31, 35, 29, asp[2])
    hline(img, 13, 15, 29, asp[1])
    hline(img, 32, 34, 29, asp[1])
    # Wheel contact shadows
    hline(img, 3, 8, 29, asp[2])
    hline(img, 4, 7, 29, asp[1])
    hline(img, 4, 7, 30, asp[2])
    hline(img, 39, 44, 29, asp[2])
    hline(img, 40, 43, 29, asp[1])
    hline(img, 40, 43, 30, asp[2])

    # 2. Undercarriage axle bar & front resting support legs
    hline(img, 8, 39, 25, dw[2])
    hline(img, 8, 39, 26, dw[0])
    for lx, lit in ((13, True), (32, False)):
        rect(img, lx, 24, lx + 2, 28, dw[0])
        pset(img, lx + 1, 25, dw[4] if lit else dw[3])
        pset(img, lx + 1, 26, dw[3] if lit else dw[2])
        pset(img, lx + 1, 27, st[3] if lit else st[2])

    # 3. Open bread bay interior & golden straw cloth lining
    rect(img, 10, 10, 37, 13, dw[1])
    rect(img, 10, 14, 37, 19, sw[2])
    hline(img, 10, 37, 14, sw[1])
    for sx in range(11, 37, 2):
        pset(img, sx, 16, sw[3])
        pset(img, sx + 1, 17, sw[4])

    # 3/4 side wooden cheeks of the cart (x=9..10 and x=37..38)
    for y in range(10, 24):
        pset(img, 9, y, wd[0])
        pset(img, 10, y, wd[5] if y < 15 else wd[4])
        pset(img, 37, y, wd[4] if y < 15 else wd[2])
        pset(img, 38, y, wd[0])
    # Sloping 3/4 top planes of side walls + birch track groove
    for y in range(10, 15):
        pset(img, 10, y, cd[5] if y < 13 else cd[4])
        pset(img, 37, y, cd[4] if y < 13 else cd[3])

    # 4. Three golden scored loaves nestled inside the tray
    draw_loaf(img, 11, 11, shade_shift=0)
    draw_loaf(img, 20, 11, shade_shift=0)
    draw_loaf(img, 29, 11, shade_shift=1)

    # 5. Low curved front lip & wooden front apron
    def lip_top(x: int) -> int:
        d = abs(x - 23.5)
        if d >= 13.5:
            return 14
        if d >= 11.5:
            return 15
        if d >= 8.5:
            return 16
        if d >= 5.0:
            return 17
        return 18

    def apron_bot(x: int) -> int:
        d = abs(x - 23.5)
        if d >= 12.5:
            return 24
        return 25

    for x in range(9, 39):
        yt = lip_top(x)
        yb = apron_bot(x)
        if x in (9, 38):
            vline(img, x, yt, yb, wd[0])
            continue

        # Top outline of curved front lip
        pset(img, x, yt, wd[0])

        # Bright 3/4 top bevel of the curved wooden lip
        if x < 24:
            bevel_col = cd[6] if x < 17 else cd[5]
        else:
            bevel_col = cd[5] if x < 31 else cd[4]
        pset(img, x, yt + 1, bevel_col)

        # Lip under-bevel highlight/ridge
        pset(img, x, yt + 2, wd[5] if x < 27 else wd[4])

        # Wooden apron body planks
        for y in range(yt + 3, yb):
            base = 4 if x < 18 else (3 if x < 30 else 2)
            if y == yb - 1:
                base = max(1, base - 1)
            # Subtle vertical plank joints
            if x in (16, 24, 31):
                col = wd[1]
            else:
                col = wd[base]
            pset(img, x, y, col)

        # Bottom outline of wooden apron
        pset(img, x, yb, wd[0])

    # Small brass corner rivets on front apron
    pset(img, 11, 18, yl[4])
    pset(img, 36, 18, yl[3])

    # 6. White birch-bark cover rolled back into a thick curl (x=8..39, y=1..10)
    # Main cylinder spans y=1..9, overhanging 1px at x=8 and x=39, with inner curl lip at y=8..9
    hline(img, 10, 37, 1, wh[0])
    pset(img, 9, 2, wh[0])
    pset(img, 38, 2, wh[0])
    vline(img, 8, 3, 8, wh[0])
    vline(img, 39, 3, 8, wh[0])
    pset(img, 9, 9, wh[0])
    pset(img, 38, 9, wh[0])

    for x in range(10, 38):
        right_falloff = 0 if x < 27 else (1 if x < 34 else 2)
        pset(img, x, 2, wh[max(2, 5 - right_falloff)])
        pset(img, x, 3, wh[max(3, 6 - (1 if x >= 31 else 0))])
        pset(img, x, 4, wh[max(3, 6 - right_falloff)])
        pset(img, x, 5, wh[max(2, 5 - right_falloff)])
        pset(img, x, 6, wh[max(2, 4 - right_falloff)])
        pset(img, x, 7, wh[max(1, 3 - (1 if x >= 28 else 0))])
        # Curled free edge showing warm orange-tan inner birch bark lining
        pset(img, x, 8, cd[5] if x < 22 else (cd[4] if x < 31 else cd[3]))
        # Crisp dark curl tuck outline
        pset(img, x, 9, cd[0])

    # Sheet feeding down behind the loaves (visible in gaps between loaves)
    for gx in (10, 11, 18, 19, 28, 36, 37):
        pset(img, gx, 10, wh[1] if gx < 28 else wh[0])

    # Coiled spiral end-caps on left (x=9..11) and right (x=36..38) showing thick rolled curl
    # Left end spiral
    vline(img, 9, 3, 8, wh[5])
    pset(img, 9, 8, wh[3])
    pset(img, 10, 3, cd[3])
    pset(img, 10, 4, cd[1])
    pset(img, 10, 5, wh[4])
    pset(img, 10, 6, cd[4])
    pset(img, 10, 7, cd[2])
    pset(img, 11, 5, cd[2])
    pset(img, 11, 6, wh[3])

    # Right end spiral
    vline(img, 38, 3, 8, wh[2])
    pset(img, 38, 3, wh[3])
    pset(img, 37, 3, cd[2])
    pset(img, 37, 4, cd[0])
    pset(img, 37, 5, wh[3])
    pset(img, 37, 6, cd[3])
    pset(img, 37, 7, cd[1])
    pset(img, 36, 5, cd[1])
    pset(img, 36, 6, wh[2])

    # Characteristic dark horizontal birch-bark lenticel dashes
    lenticels = [
        (13, 3, 3, wd[1], wh[1]),
        (22, 2, 2, wh[0], wh[2]),
        (28, 3, 3, wd[1], wh[0]),
        (16, 5, 4, wd[0], wh[0]),
        (25, 5, 3, wd[1], wh[1]),
        (33, 4, 2, wd[0], wh[0]),
        (12, 6, 2, wh[0], wh[1]),
        (20, 7, 3, wd[1], wh[0]),
        (31, 6, 3, wd[0], wh[0]),
    ]
    for lx, ly, length, dark_c, soft_c in lenticels:
        for i in range(length):
            pset(img, lx + i, ly, dark_c if i < length - 1 else soft_c)

    # 7. Two 3/4 spoked wooden wheels flanking the cart
    draw_cart_wheel(img, "left")
    draw_cart_wheel(img, "right")

    return img


def build_moonleaf_cushion() -> Image.Image:
    """fa-moonleaf-floor-cushion: 32x16 px."""
    img = Image.new("RGBA", (32, 16), CLEAR)
    asp = P["asphalt"]
    ms = P["moss"]
    sw = P["straw"]
    yl = P["yellow"]

    # Column geometry for symmetrical ginkgo fan (x=2..29):
    # (top_y, seam_y, bot_y) where top_y..seam_y is top plane, seam_y+1..bot_y is thick front face
    half_cols = {
        2: (4, 5, 8),
        3: (3, 6, 10),
        4: (2, 7, 11),
        5: (2, 7, 11),
        6: (1, 8, 12),
        7: (1, 8, 12),
        8: (1, 9, 13),
        9: (1, 9, 13),
        10: (1, 9, 13),
        11: (1, 9, 13),
        12: (2, 9, 12),
        13: (3, 9, 11),   # Pinched neck beside stem
        14: (5, 12, 14),  # Deep central notch at top + short stuffed stem at front
        15: (6, 12, 14),  # Deepest central notch (y=6) + short stuffed stem (y=10..14)
    }

    cols: dict[int, tuple[int, int, int]] = {}
    for x, vals in half_cols.items():
        cols[x] = vals
        cols[31 - x] = vals

    # 1. Opaque ground contact shadow
    for x, (_, _, by) in cols.items():
        if by + 1 < 16:
            pset(img, x, by + 1, asp[1] if 5 <= x <= 26 else asp[2])
        if x in (13, 18):
            pset(img, x, 13, asp[2])
    pset(img, 1, 9, asp[2])
    pset(img, 30, 9, asp[2])

    # 2. Inner 3D thickness wall inside the deep central V-notch (y=4..6, x=13..18)
    for nx, ny, col in (
        (13, 2, ms[0]),
        (14, 3, ms[0]),
        (14, 4, ms[1]),
        (15, 5, ms[0]),
        (16, 5, ms[0]),
        (17, 3, ms[0]),
        (17, 4, ms[2]),
        (18, 2, ms[0]),
    ):
        pset(img, nx, ny, col)

    # 3. Render top fan plane, golden-green piping seam, and plump vertical bolster wall
    for x in range(2, 30):
        ty, sy, by = cols[x]
        in_stem = 14 <= x <= 17

        for y in range(ty, by + 1):
            # Outer silhouette outline check
            left_span = cols.get(x - 1)
            right_span = cols.get(x + 1)
            exposed_left = left_span is None or y < left_span[0] or y > left_span[2]
            exposed_right = right_span is None or y < right_span[0] or y > right_span[2]

            if y == ty or y == by or exposed_left or exposed_right:
                outline_c = sw[0] if (in_stem and y >= 11) else ms[0]
                pset(img, x, y, outline_c)
                continue

            if y < sy:
                # 3/4 Top plane of gold-green ginkgo fan
                light = (x - 6) * 0.11 + (y - 2) * 0.22
                if light < 0.7:
                    col = ms[5]
                elif light < 1.5:
                    col = sw[4] if (x + y) % 3 == 0 else ms[4]
                elif light < 2.5:
                    col = ms[3]
                else:
                    col = ms[2]
                pset(img, x, y, col)
            elif y == sy:
                # Corded golden-green piping welt separating top plane from front face
                if in_stem:
                    col = sw[4] if x <= 15 else sw[3]
                elif x < 14:
                    col = yl[4] if x < 9 else sw[5]
                else:
                    col = sw[4] if x < 24 else ms[4]
                pset(img, x, y, col)
            else:
                # Thick vertical front face of the cushion (with vertical tuft pleats)
                pleat = x in (6, 9, 12, 19, 22, 25)
                if in_stem:
                    # Rounded stuffed front end of the short stem
                    col = sw[3] if (x == 15 and y == sy + 1) else (ms[2] if x == 15 else ms[1])
                elif x < 14:
                    if pleat:
                        col = ms[1]
                    else:
                        col = ms[3] if y == sy + 1 else ms[2]
                else:
                    if pleat:
                        col = ms[0] if y == by - 1 else ms[1]
                    else:
                        col = ms[2] if y == sy + 1 else ms[1]
                pset(img, x, y, col)

    # 4. Radiating ginkgo leaf vein quilting & golden sheen on top plane
    # Left lobe veins fanning from stem neck (15, 9)
    vein_pixels_bright = [
        (6, 2), (7, 3), (8, 4), (9, 5), (10, 6), (11, 7),
        (5, 4), (6, 5), (7, 6), (8, 7), (10, 8),
        (9, 2), (10, 3), (11, 4), (12, 6), (13, 7),
    ]
    vein_pixels_groove = [
        (7, 2), (8, 3), (9, 4), (10, 5), (11, 6), (12, 7),
        (6, 4), (7, 5), (8, 6), (9, 7),
        (19, 7), (20, 6), (21, 5), (22, 4), (23, 3),
        (20, 8), (22, 7), (23, 6), (24, 5), (25, 4),
    ]
    vein_pixels_right_hl = [
        (20, 7), (21, 6), (22, 5), (23, 4), (24, 3),
        (21, 8), (23, 7), (24, 6), (25, 5),
    ]

    for vx, vy in vein_pixels_groove:
        pset(img, vx, vy, ms[2] if vx < 16 else ms[1])
    for vx, vy in vein_pixels_bright:
        pset(img, vx, vy, yl[4] if vx < 8 and vy < 4 else sw[5])
    for vx, vy in vein_pixels_right_hl:
        pset(img, vx, vy, sw[4] if vx < 23 else ms[4])

    # Short stuffed stem gather-stitch & plump top highlight (x=14..17, y=9..13)
    pset(img, 14, 9, ms[1])
    pset(img, 15, 9, sw[2])
    pset(img, 16, 9, ms[1])
    pset(img, 17, 9, ms[0])
    pset(img, 15, 10, sw[5])
    pset(img, 16, 10, sw[4])
    pset(img, 15, 11, sw[5])
    pset(img, 16, 11, ms[4])
    pset(img, 15, 12, sw[4])
    pset(img, 16, 12, sw[3])
    pset(img, 15, 13, sw[3])
    pset(img, 16, 13, ms[2])

    return img


def draw_ivory_bud(img: Image.Image, side: str) -> None:
    """Draws an ivory flower bud in 3/4 view clasping the side of the mirror."""
    cr = P["cream"]
    dw = P["darkwood"]
    gl = P["glass"]

    is_left = side == "left"

    # Local bud offsets dx=0..8 (0=outer edge, 8=inner clasping petal tip over glass), y=17..28
    bud_rows = {
        17: (2, 4),
        18: (1, 5),
        19: (1, 6),
        20: (0, 7),
        21: (0, 8),
        22: (0, 8),
        23: (0, 8),
        24: (0, 7),
        25: (1, 6),
        26: (1, 5),
        27: (2, 5),
        28: (2, 4),
    }

    for y, (d1, d2) in bud_rows.items():
        for dx in range(d1, d2 + 1):
            px = (2 + dx) if is_left else (29 - dx)
            is_edge = (
                y in (17, 28)
                or dx in (d1, d2)
                or (y == 18 and dx in (1, 5))
                or (y == 27 and dx == 2)
            )

            # Woody calyx sepal cup at base (y=26..28)
            if y >= 26:
                if is_edge:
                    pset(img, px, y, dw[0])
                else:
                    if is_left:
                        pset(img, px, y, dw[4] if dx <= 3 else dw[3])
                    else:
                        pset(img, px, y, dw[3] if dx >= 3 else dw[2])
                continue

            if is_edge:
                pset(img, px, y, cr[0])
                continue

            # 3/4 top petal crown (y=18..20) + overlapping clasping front/inner petals (y=21..25)
            if is_left:
                if y <= 20:
                    col = cr[6] if dx <= 3 else cr[5]
                elif dx >= 6:
                    # Clasping inner petal reaching across silver rim onto glass
                    col = cr[5] if y <= 22 else cr[4]
                elif dx == 4 and y in (20, 21, 22):
                    # Subtle overlapping petal seam
                    col = cr[3]
                else:
                    col = cr[5] if (dx <= 2 and y <= 23) else (cr[4] if y <= 24 else cr[3])
            else:
                if y <= 20:
                    col = cr[5] if dx >= 3 else cr[4]
                elif dx >= 6:
                    # Clasping inner petal lit on top edge
                    col = cr[5] if y == 21 else (cr[4] if y <= 23 else cr[3])
                elif dx == 4 and y in (20, 21, 22):
                    col = cr[2]
                else:
                    col = cr[3] if (dx >= 3 and y <= 23) else (cr[2] if y <= 24 else cr[1])
            pset(img, px, y, col)

    # Small cast shadow on mirror glass directly beneath the clasping ivory petal
    if is_left:
        pset(img, 10, 25, gl[0])
        pset(img, 9, 25, gl[1])
    else:
        pset(img, 21, 25, gl[0])
        pset(img, 22, 25, gl[1])


def build_standing_mirror() -> Image.Image:
    """fa-twin-bud-standing-mirror: 32x48 px."""
    img = Image.new("RGBA", (32, 48), CLEAR)
    asp = P["asphalt"]
    st = P["steel"]
    gl = P["glass"]
    wh = P["white"]
    dw = P["darkwood"]
    wd = P["wood"]

    # 1. Grounded 3/4 opaque contact shadow under spreading dark wooden roots
    shadow_spans = {
        38: (5, 26),
        39: (3, 28),
        40: (2, 29),
        41: (2, 29),
        42: (2, 29),
        43: (3, 28),
        44: (4, 27),
        45: (8, 23),
        46: (9, 22),
    }
    for sy, (sx1, sx2) in shadow_spans.items():
        hline(img, sx1, sx2, sy, asp[2])
        if sx2 - sx1 >= 4 and 39 <= sy <= 45:
            hline(img, sx1 + 2, sx2 - 2, sy, asp[1])

    # 2. Back spreading roots & rising side root-stems supporting the twin buds
    # Left & right rear lateral roots (y=35..40)
    rear_roots = [
        # Left back root toe (x=3..10, y=35..39)
        (4, 9, 36, dw[0]), (3, 9, 37, dw[0]), (3, 9, 38, dw[0]), (4, 8, 39, dw[0]),
        (5, 8, 37, dw[4]), (4, 8, 38, dw[2]),
        # Right back root toe (x=21..28, y=35..39)
        (22, 27, 36, dw[0]), (22, 28, 37, dw[0]), (22, 28, 38, dw[0]), (23, 27, 39, dw[0]),
        (23, 26, 37, dw[3]), (23, 27, 38, dw[1]),
    ]
    for x1, x2, ry, col in rear_roots:
        hline(img, x1, x2, ry, col)

    # Rising side stems from root base up to the twin buds (y=28..36)
    for y in range(28, 37):
        lx = 5 if y < 32 else (6 if y < 35 else 7)
        rx = 26 if y < 32 else (25 if y < 35 else 24)
        pset(img, lx - 1, y, dw[0])
        pset(img, lx, y, dw[4])
        pset(img, lx + 1, y, dw[2])
        pset(img, lx + 2, y, dw[0])

        pset(img, rx - 2, y, dw[0])
        pset(img, rx - 1, y, dw[3])
        pset(img, rx, y, dw[1])
        pset(img, rx + 1, y, dw[0])

    # 3. Tall teardrop mirror with 3D pointed silver top hood (y=1..36)
    # Outer silver frame half-widths from center (15.5): x = 15 - hw + 1 .. 16 + hw - 1
    frame_spans = {
        1: (15, 16),
        2: (15, 16),
        3: (14, 17),
        4: (14, 17),
        5: (13, 18),
        6: (13, 18),
        7: (12, 19),
        8: (12, 19),
        9: (11, 20),
        10: (11, 20),
        11: (10, 21),
        12: (10, 21),
        13: (9, 22),
        14: (9, 22),
        15: (9, 22),
        16: (8, 23),
        17: (8, 23),
        18: (8, 23),
        19: (7, 24),
        20: (7, 24),
        21: (7, 24),
        22: (7, 24),
        23: (7, 24),
        24: (7, 24),
        25: (7, 24),
        26: (7, 24),
        27: (7, 24),
        28: (7, 24),
        29: (7, 24),
        30: (8, 23),
        31: (8, 23),
        32: (9, 22),
        33: (9, 22),
        34: (10, 21),
        35: (11, 20),
        36: (13, 18),
    }

    glass_spans = {
        10: (15, 16),
        11: (14, 17),
        12: (13, 18),
        13: (13, 18),
        14: (12, 19),
        15: (12, 19),
        16: (11, 20),
        17: (11, 20),
        18: (10, 21),
        19: (10, 21),
        20: (10, 21),
        21: (9, 22),
        22: (9, 22),
        23: (9, 22),
        24: (9, 22),
        25: (9, 22),
        26: (9, 22),
        27: (9, 22),
        28: (9, 22),
        29: (9, 22),
        30: (10, 21),
        31: (10, 21),
        32: (11, 20),
        33: (12, 19),
        34: (14, 17),
    }

    # 3D side-depth backing along right side of mirror (shows thickness in 3/4 view)
    for y in range(6, 35):
        _, fx2 = frame_spans[y]
        pset(img, fx2 + 1, y, dw[0] if y > 26 else st[0])
        if 12 <= y <= 31:
            pset(img, fx2, y, st[1])

    # Render silver pointed top hood & teardrop bezel
    for y, (fx1, fx2) in frame_spans.items():
        for x in range(fx1, fx2 + 1):
            prev_s = frame_spans.get(y - 1)
            next_s = frame_spans.get(y + 1)
            is_outer = (
                y in (1, 36)
                or x in (fx1, fx2)
                or (prev_s is not None and (x < prev_s[0] or x > prev_s[1]))
                or (next_s is not None and (x < next_s[0] or x > next_s[1]))
            )
            if is_outer:
                pset(img, x, y, st[0])
                continue

            # Sloping 3/4 top silver hood plane & pointed crest (y=2..9)
            if y < 10:
                if x <= 15:
                    col = st[6] if (x == fx1 + 1 or y <= 5) else st[5]
                else:
                    col = st[4] if y <= 6 else st[3]
                pset(img, x, y, col)
            else:
                # Silver bezel around glass
                if x < 16:
                    col = st[6] if y < 22 else st[5]
                else:
                    col = st[4] if y < 20 else st[3]
                pset(img, x, y, col)

    # Central pointed silver spire ridge highlight
    for y in range(2, 9):
        pset(img, 15, y, st[6])
        pset(img, 16, y, st[3] if y > 4 else st[4])
    pset(img, 15, 1, st[0])
    pset(img, 16, 1, st[0])
    pset(img, 15, 2, st[6])

    # Render recessed teardrop mirror glass with 3/4 inner top overhang & diagonal glints
    for y, (gx1, gx2) in glass_spans.items():
        for x in range(gx1, gx2 + 1):
            # Inner top/left bezel shadow showing 3/4 recessed glass depth
            if y in (10, 11) or (x == gx1 and y < 26) or (y == 12 and x in (gx1, gx2)):
                col = gl[0] if (y == 10 or x == gx1) else gl[1]
                pset(img, x, y, col)
                continue
            if x == gx2 and y >= 22:
                pset(img, x, y, gl[0])
                continue

            # Diagonal mirror reflection bands
            diag = x + y
            if diag in (35, 36):
                col = wh[6] if (diag == 35 and 13 <= x <= 17) else gl[6]
            elif diag in (34, 37):
                col = gl[5]
            elif diag in (41, 42):
                col = gl[6] if diag == 41 else gl[5]
            else:
                # Smooth vertical/lateral reflection gradient
                depth = (x - 10) * 0.22 + (y - 12) * 0.16
                if depth < 1.8:
                    col = gl[2]
                elif depth < 3.4:
                    col = gl[3]
                elif depth < 4.7:
                    col = gl[4]
                else:
                    col = gl[2]
            pset(img, x, y, col)

    # 4. Dark wooden root spreading beneath the glass in 3/4 top-down perspective (y=33..45)
    # Central root cradle hugging bottom of teardrop mirror (y=34..39, x=9..22)
    cradle_rows = {
        34: (9, 12, 19, 22),
        35: (9, 14, 17, 22),
        36: (8, 23, -1, -1),
        37: (7, 24, -1, -1),
        38: (6, 25, -1, -1),
        39: (5, 26, -1, -1),
    }
    for ry, (a1, a2, b1, b2) in cradle_rows.items():
        segments = [(a1, a2)] if b1 == -1 else [(a1, a2), (b1, b2)]
        for sx1, sx2 in segments:
            for x in range(sx1, sx2 + 1):
                if x in (sx1, sx2) or (ry == 34 and x in (a2, b1)):
                    pset(img, x, ry, dw[0])
                else:
                    lit = x < 16
                    if ry <= 36:
                        pset(img, x, ry, dw[5] if lit else dw[3])
                    elif ry == 37:
                        pset(img, x, ry, dw[4] if lit else dw[3])
                    else:
                        pset(img, x, ry, dw[3] if lit else dw[2])

    # Four spreading front/side 3D gnarled root branches across the floor plane (y=39..45)
    # Branch 1: Front-left spreading root (x=2..10, y=39..43)
    fl_root = [
        (4, 10, 39),
        (3, 9, 40),
        (2, 8, 41),
        (2, 7, 42),
        (3, 6, 43),
    ]
    # Branch 2: Center-left front root toe (x=9..14, y=39..45)
    cl_root = [
        (9, 14, 40),
        (9, 14, 41),
        (8, 13, 42),
        (8, 13, 43),
        (9, 12, 44),
        (9, 11, 45),
    ]
    # Branch 3: Center-right front root toe (x=17..22, y=39..45)
    cr_root = [
        (17, 22, 40),
        (17, 22, 41),
        (18, 23, 42),
        (18, 23, 43),
        (19, 22, 44),
        (20, 22, 45),
    ]
    # Branch 4: Front-right spreading root (x=21..29, y=39..43)
    fr_root = [
        (21, 27, 39),
        (22, 28, 40),
        (23, 29, 41),
        (24, 29, 42),
        (25, 28, 43),
    ]

    for idx, branch in enumerate((fl_root, cl_root, cr_root, fr_root)):
        is_left_branch = idx < 2
        last_row = len(branch) - 1
        for r_i, (rx1, rx2, ry) in enumerate(branch):
            for x in range(rx1, rx2 + 1):
                if r_i == last_row or x in (rx1, rx2):
                    pset(img, x, ry, dw[0])
                elif r_i <= 1:
                    # 3/4 top plane of spreading root
                    pset(img, x, ry, wd[4] if (is_left_branch and x == rx1 + 1) else (dw[5] if is_left_branch else dw[4]))
                elif r_i == 2:
                    pset(img, x, ry, dw[4] if is_left_branch else dw[3])
                else:
                    # Vertical gnarled front face of root
                    pset(img, x, ry, dw[2] if is_left_branch else dw[1])

    # Central root arch bridge & organic wood-grain highlights over the hollow arch (x=13..18, y=36..40)
    hline(img, 12, 19, 36, dw[0])
    hline(img, 12, 19, 37, dw[4])
    pset(img, 13, 37, wd[4])
    pset(img, 14, 37, dw[5])
    hline(img, 13, 18, 38, dw[3])
    hline(img, 13, 18, 39, dw[2])
    hline(img, 14, 17, 40, dw[0])

    # Gnarled wood ridge highlights connecting across the root crown
    for gx, gy, gc in (
        (10, 38, wd[4]), (11, 38, dw[5]), (12, 39, dw[4]),
        (7, 40, wd[4]), (6, 40, dw[5]), (5, 41, dw[4]),
        (10, 41, wd[4]), (11, 41, dw[5]), (10, 42, dw[4]),
        (19, 38, dw[4]), (20, 39, dw[4]), (24, 40, dw[4]),
        (19, 41, dw[4]), (20, 42, dw[3]),
    ):
        pset(img, gx, gy, gc)

    # 5. Twin ivory buds clasping left and right sides of the teardrop mirror
    draw_ivory_bud(img, "left")
    draw_ivory_bud(img, "right")

    return img


def validate_sprite(sprite_id: str, img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-birch-scroll-top-breadcart", (48, 32), build_breadcart()),
        ("fa-moonleaf-floor-cushion", (32, 16), build_moonleaf_cushion()),
        ("fa-twin-bud-standing-mirror", (32, 48), build_standing_mirror()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()