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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put(px, w: int, h: int, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def hline(px, w: int, h: int, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= y < h:
        xa, xb = max(0, min(x0, x1)), min(w - 1, max(x0, x1))
        for x in range(xa, xb + 1):
            px[x, y] = col


def vline(px, w: int, h: int, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < w:
        ya, yb = max(0, min(y0, y1)), min(h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            px[x, y] = col


def rect(px, w: int, h: int, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        hline(px, w, h, x0, x1, y, col)


def paint_leaf_cluster(
    px,
    w: int,
    h: int,
    spans: list[tuple[int, int, int]],
    shades: list[tuple[int, int, int, int]],
    outline_col: tuple[int, int, int, int],
    vein_pts: list[tuple[int, int]],
    vein_col: tuple[int, int, int, int],
    hl_pts: list[tuple[int, int]],
    hl_col: tuple[int, int, int, int],
) -> None:
    interior = set()
    for y, x0, x1 in spans:
        for x in range(x0, x1 + 1):
            interior.add((x, y))

    for x, y in interior:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in interior:
                put(px, w, h, nx, ny, outline_col)

    ys = sorted({y for y, _, _ in spans})
    y_min, y_max = ys[0], ys[-1]
    span_h = max(1, y_max - y_min)

    for y, x0, x1 in spans:
        t = (y - y_min) / span_h
        for x in range(x0, x1 + 1):
            lx = (x - x0) / max(1, x1 - x0)
            bias = 0.72 * t + 0.28 * (0.65 * lx)
            if bias < 0.30:
                col = shades[2]
            elif bias < 0.66:
                col = shades[1]
            else:
                col = shades[0]
            put(px, w, h, x, y, col)

    for vx, vy in vein_pts:
        if (vx, vy) in interior:
            put(px, w, h, vx, vy, vein_col)

    for hx, hy in hl_pts:
        if (hx, hy) in interior:
            put(px, w, h, hx, hy, hl_col)


def draw_oasis_mint_bundle() -> Image.Image:
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    fol = PAL["foliage"]
    grn = PAL["green"]
    mos = PAL["moss"]
    nav = PAL["navy"]
    crm = PAL["cream"]
    asp = PAL["asphalt"]

    # Soft ground contact shadow under wide leaf head, cloth waist, and stalks
    hline(px, w, h, 3, 20, 14, asp[1])
    hline(px, w, h, 5, 18, 14, asp[0])
    hline(px, w, h, 19, 24, 13, asp[0])
    hline(px, w, h, 24, 29, 13, asp[1])
    hline(px, w, h, 25, 28, 13, asp[0])

    # Square-cut mint stalks on narrow right end (x=23..30, y=4..12)
    hline(px, w, h, 23, 29, 4, mos[0])
    # Stalk 1 (top-back, y=5..6, cut square at x=28, outline x=29)
    hline(px, w, h, 23, 27, 5, mos[4])
    put(px, w, h, 25, 5, mos[5])
    put(px, w, h, 26, 5, mos[5])
    hline(px, w, h, 23, 27, 6, mos[2])
    put(px, w, h, 28, 5, crm[5])
    put(px, w, h, 28, 6, mos[3])
    put(px, w, h, 29, 5, mos[0])
    put(px, w, h, 29, 6, mos[0])

    # Stalk 2 (upper-front, y=7..8, juts to x=29, outline x=30)
    put(px, w, h, 30, 6, mos[0])
    hline(px, w, h, 23, 28, 7, mos[5])
    put(px, w, h, 24, 7, mos[4])
    hline(px, w, h, 23, 28, 8, mos[3])
    put(px, w, h, 29, 7, crm[5])
    put(px, w, h, 29, 8, crm[3])
    put(px, w, h, 30, 7, mos[0])
    put(px, w, h, 30, 8, mos[0])
    put(px, w, h, 30, 9, mos[0])

    # Stalk 3 (mid-front, y=9..10, cut square at x=28, outline x=29)
    hline(px, w, h, 23, 27, 9, mos[1])
    hline(px, w, h, 25, 27, 9, mos[4])
    hline(px, w, h, 23, 27, 10, mos[2])
    put(px, w, h, 28, 9, crm[4])
    put(px, w, h, 28, 10, mos[2])
    put(px, w, h, 29, 9, mos[0])
    put(px, w, h, 29, 10, mos[0])

    # Stalk 4 (lower shaded stalk, y=11, cut square at x=27, outline x=28)
    hline(px, w, h, 23, 26, 11, mos[1])
    put(px, w, h, 25, 11, mos[2])
    put(px, w, h, 27, 11, crm[2])
    put(px, w, h, 28, 11, mos[0])
    hline(px, w, h, 23, 28, 12, mos[0])

    # Core under-canopy fill so overlapping leaves have zero internal holes
    rect(px, w, h, 5, 4, 19, 12, fol[1])
    hline(px, w, h, 4, 19, 3, fol[0])
    hline(px, w, h, 4, 19, 13, fol[0])

    # Layer 1: Lower-right shaded leaves feeding into cloth waist
    paint_leaf_cluster(
        px, w, h,
        [(8, 13, 19), (9, 12, 19), (10, 12, 19), (11, 13, 19), (12, 14, 18)],
        [fol[1], fol[2], fol[3]], fol[0],
        [(15, 10), (16, 10), (17, 10)], fol[4],
        [], fol[4],
    )

    # Layer 2: Upper-right cool-mint leaf feeding into waist
    paint_leaf_cluster(
        px, w, h,
        [(2, 12, 16), (3, 11, 18), (4, 11, 19), (5, 12, 19), (6, 13, 19)],
        [grn[2], grn[3], grn[4]], grn[0],
        [(13, 4), (14, 4), (15, 5), (16, 5)], grn[5],
        [(13, 3), (14, 3)], grn[5],
    )

    # Layer 3: Lower-left shaded front mint leaf
    paint_leaf_cluster(
        px, w, h,
        [(9, 4, 9), (10, 3, 10), (11, 2, 10), (12, 3, 9), (13, 5, 8)],
        [fol[1], fol[2], fol[3]], fol[0],
        [(4, 11), (5, 11), (6, 10), (7, 10)], fol[4],
        [(5, 10)], fol[4],
    )

    # Layer 4: Lower-center serrated front mint leaf
    paint_leaf_cluster(
        px, w, h,
        [(9, 8, 14), (10, 7, 15), (11, 7, 15), (12, 8, 14), (13, 9, 13)],
        [grn[1], grn[2], grn[3]], grn[0],
        [(9, 11), (10, 11), (11, 10), (12, 10), (13, 10)], grn[4],
        [(9, 10), (10, 10)], grn[4],
    )

    # Layer 5: Far-left broad spear mint leaf (reaches x=1)
    paint_leaf_cluster(
        px, w, h,
        [(5, 4, 8), (6, 2, 9), (7, 1, 9), (8, 2, 9), (9, 4, 7)],
        [fol[2], fol[4], fol[5]], fol[0],
        [(3, 7), (4, 7), (5, 7), (6, 7), (7, 7)], fol[6],
        [(3, 6), (4, 6), (5, 5), (6, 5)], fol[6],
    )

    # Layer 6: Top-left sunlit crown mint leaf (reaches y=1)
    paint_leaf_cluster(
        px, w, h,
        [(2, 5, 10), (3, 4, 11), (4, 3, 11), (5, 5, 10)],
        [fol[4], fol[5], fol[6]], fol[0],
        [(5, 4), (6, 4), (7, 3), (8, 3), (9, 3)], fol[4],
        [(5, 2), (6, 2), (7, 2), (4, 3), (5, 3)], fol[6],
    )

    # Layer 7: Mid-right overlapping mint leaf before indigo wrap
    paint_leaf_cluster(
        px, w, h,
        [(5, 13, 18), (6, 12, 19), (7, 12, 19), (8, 13, 18), (9, 15, 18)],
        [fol[2], fol[4], fol[5]], fol[0],
        [(14, 7), (15, 7), (16, 7), (17, 7)], fol[6],
        [(14, 6), (15, 6)], fol[6],
    )

    # Layer 8: Hero center-top serrated mint leaf overlapping the middle
    paint_leaf_cluster(
        px, w, h,
        [(4, 8, 12), (5, 7, 13), (6, 6, 14), (7, 7, 13), (8, 8, 12)],
        [grn[3], grn[4], fol[5]], fol[0],
        [(8, 6), (9, 6), (10, 6), (11, 6), (12, 6)], fol[6],
        [(8, 4), (9, 4), (7, 5), (8, 5), (9, 5), (10, 5)], grn[5],
    )

    # Indigo cloth wrap & top knot binding the narrow waist (x=19..24, y=3..12)
    # Top knot (x=20..22, y=3..4)
    hline(px, w, h, 20, 22, 3, nav[0])
    put(px, w, h, 19, 4, nav[0])
    put(px, w, h, 20, 4, nav[5])
    put(px, w, h, 21, 4, nav[4])
    put(px, w, h, 22, 4, nav[5])
    put(px, w, h, 23, 4, nav[0])
    put(px, w, h, 24, 4, nav[0])

    # Cloth body outlines
    vline(px, w, h, 19, 4, 11, nav[0])
    vline(px, w, h, 24, 4, 11, nav[0])
    hline(px, w, h, 19, 24, 12, nav[0])
    # Small tucked cloth tail fold at bottom
    put(px, w, h, 20, 12, nav[2])
    put(px, w, h, 21, 12, nav[1])
    hline(px, w, h, 19, 22, 13, nav[0])

    # Cloth top plane (y=5..7) and shaded front face (y=8..11) with diagonal wrap folds
    for x in range(20, 24):
        put(px, w, h, x, 5, nav[5] if x in (20, 22) else nav[4])
        put(px, w, h, x, 6, nav[4] if x != 21 else nav[2])
        put(px, w, h, x, 7, nav[4] if x == 20 else (nav[2] if x == 22 else nav[3]))
        put(px, w, h, x, 8, nav[3] if x != 22 else nav[1])
        put(px, w, h, x, 9, nav[2] if x != 21 else nav[3])
        put(px, w, h, x, 10, nav[2] if x == 20 else nav[1])
        put(px, w, h, x, 11, nav[1])

    return img


def draw_straw_tail(px, w: int, h: int, tip_x: int, base_x: int, cy: int, stw, is_left: bool) -> None:
    step = 1 if is_left else -1
    length = abs(base_x - tip_x)
    for i in range(length + 1):
        x = tip_x + i * step
        half_h = min(3, (i + 1) // 2 + (1 if i == length else 0))
        if i == 0:
            half_h = 0
        elif i == 1:
            half_h = 1
        elif i in (2, 3):
            half_h = 2
        else:
            half_h = 3

        y0, y1 = cy - half_h, cy + half_h
        for y in range(y0, y1 + 1):
            if y == y0 or y == y1 or i == 0:
                col = stw[0]
            else:
                dy = y - cy
                if dy < 0:
                    col = stw[5] if (is_left and (x + y) % 2 == 0) else stw[4]
                elif dy == 0:
                    col = stw[3] if (x % 2 == 0) else stw[4]
                else:
                    col = stw[2] if dy == 1 else stw[1]
            put(px, w, h, x, y, col)

    # Extra splayed straw bristle wisps near tip for authentic bundled straw
    wx = tip_x + 2 * step
    put(px, w, h, wx, cy - 3, stw[0])
    put(px, w, h, wx + step, cy - 3, stw[4])
    put(px, w, h, wx, cy + 3, stw[0])


def draw_caravan_watermelon_canopy() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    stw = PAL["straw"]
    yel = PAL["yellow"]
    org = PAL["orange"]
    wod = PAL["wood"]
    asp = PAL["asphalt"]

    # Ground contact shadows for back and front melon bundles
    hline(px, w, h, 2, 7, 13, asp[1])
    hline(px, w, h, 4, 7, 13, asp[0])
    hline(px, w, h, 23, 29, 13, asp[1])
    hline(px, w, h, 23, 27, 13, asp[0])

    hline(px, w, h, 2, 8, 26, asp[1])
    hline(px, w, h, 4, 8, 26, asp[0])
    hline(px, w, h, 24, 30, 26, asp[1])
    hline(px, w, h, 24, 28, 26, asp[0])
    hline(px, w, h, 8, 24, 29, asp[0])
    hline(px, w, h, 7, 25, 30, asp[1])
    hline(px, w, h, 10, 22, 30, asp[0])

    # ================= MELON 1 (Back/Upper: Fitted woven straw sleeve) =================
    # Pointed straw ends jutting sideways left (x=1..5) and right (x=25..29)
    draw_straw_tail(px, w, h, 1, 5, 9, stw, is_left=True)
    draw_straw_tail(px, w, h, 29, 25, 9, stw, is_left=False)

    back_spans = {
        3: (11, 19),
        4: (9, 21),
        5: (7, 23),
        6: (6, 24),
        7: (6, 24),
        8: (6, 24),
        9: (6, 24),
        10: (6, 24),
        11: (6, 24),
        12: (6, 24),
        13: (7, 23),
        14: (9, 21),
        15: (11, 19),
    }

    for y, (x0, x1) in back_spans.items():
        for x in range(x0, x1 + 1):
            is_border = (
                y in (3, 15)
                or x in (x0, x1)
                or (y - 1 in back_spans and not (back_spans[y - 1][0] <= x <= back_spans[y - 1][1]))
                or (y + 1 in back_spans and not (back_spans[y + 1][0] <= x <= back_spans[y + 1][1]))
            )
            if is_border and not (6 <= y <= 12 and x in (6, 24)):
                put(px, w, h, x, y, stw[0])
                continue

            # Top plane (y=4..8) vs Front face (y=9..14) woven straw ribs
            if y <= 5:
                col = stw[5] if (x < 17 and x % 2 == 0) else stw[4]
            elif y <= 8:
                col = stw[5] if (y == 6 and 9 <= x <= 14) else (stw[4] if (y + x // 3) % 2 == 0 else stw[3])
            elif y <= 11:
                col = stw[3] if y % 2 == 1 else stw[2]
            else:
                col = stw[2] if (y == 12 and x % 2 == 0) else stw[1]

            # Longitudinal straw strand grooves
            if y in (6, 9, 12) and 8 <= x <= 22:
                col = stw[3] if y == 6 else (stw[2] if y == 9 else stw[1])
            put(px, w, h, x, y, col)

    # Golden melon rind glinting through fitted weave slits on back sleeve
    for gx, gy, gc in (
        (10, 6, yel[4]), (11, 6, yel[5]), (12, 6, yel[4]),
        (18, 6, yel[4]), (19, 6, yel[3]),
        (10, 9, yel[3]), (11, 9, yel[4]), (12, 9, yel[3]),
        (18, 9, yel[3]), (19, 9, org[3]), (20, 9, org[3]),
        (11, 12, yel[2]), (12, 12, yel[2]),
        (18, 12, yel[1]), (19, 12, yel[1]),
    ):
        put(px, w, h, gx, gy, gc)

    # Center braided straw strap (x=15) and neck twine bindings (x=6..7, x=23..24)
    for y in range(4, 15):
        put(px, w, h, 14, y, stw[2] if y < 9 else stw[1])
        put(px, w, h, 15, y, stw[5] if y < 8 else (stw[3] if y < 12 else stw[2]))
        put(px, w, h, 16, y, stw[2] if y < 9 else stw[0])

    for bx in (6, 7, 23, 24):
        put(px, w, h, bx, 5, wod[0])
        put(px, w, h, bx, 13, wod[0])
        for y in range(6, 13):
            if y == 6:
                c = wod[6] if bx < 15 else wod[5]
            elif y <= 8:
                c = wod[5] if (bx + y) % 2 == 0 else wod[4]
            elif y <= 10:
                c = wod[3]
            else:
                c = wod[2] if y == 11 else wod[1]
            put(px, w, h, bx, y, c)

    # ================= MELON 2 (Front/Lower: Open straw sleeve showing yellow rind) =================
    draw_straw_tail(px, w, h, 1, 6, 21, stw, is_left=True)
    draw_straw_tail(px, w, h, 30, 26, 21, stw, is_left=False)

    front_spans = {
        15: (12, 20),
        16: (10, 22),
        17: (8, 24),
        18: (7, 25),
        19: (7, 25),
        20: (7, 25),
        21: (7, 25),
        22: (7, 25),
        23: (7, 25),
        24: (7, 25),
        25: (7, 25),
        26: (8, 24),
        27: (10, 22),
        28: (12, 20),
    }

    # Base straw cradle and end hoods
    for y, (x0, x1) in front_spans.items():
        for x in range(x0, x1 + 1):
            is_border = (
                y in (15, 28)
                or x in (x0, x1)
                or (y - 1 in front_spans and not (front_spans[y - 1][0] <= x <= front_spans[y - 1][1]))
                or (y + 1 in front_spans and not (front_spans[y + 1][0] <= x <= front_spans[y + 1][1]))
            )
            if is_border and not (18 <= y <= 25 and x in (7, 25)):
                put(px, w, h, x, y, stw[0])
                continue

            if y <= 17:
                col = stw[5] if x < 18 else stw[4]
            elif y <= 21:
                col = stw[4] if (x + y) % 2 == 0 else stw[3]
            elif y <= 25:
                col = stw[3] if y == 25 and 11 <= x <= 20 else (stw[2] if (x + y) % 2 == 0 else stw[3])
            else:
                col = stw[2] if y == 26 and (x % 2 == 0) else stw[1]
            put(px, w, h, x, y, col)

    # Parted open window revealing plump golden-yellow oval melon rind
    open_window = {
        16: (13, 19),
        17: (11, 21),
        18: (10, 22),
        19: (10, 22),
        20: (10, 22),
        21: (10, 22),
        22: (10, 22),
        23: (11, 21),
        24: (12, 20),
    }

    # Rolled straw lip around the open sleeve edges
    for y, (wx0, wx1) in open_window.items():
        put(px, w, h, wx0 - 1, y, stw[5] if y <= 20 else stw[3])
        put(px, w, h, wx1 + 1, y, stw[4] if y <= 19 else stw[2])
    hline(px, w, h, 12, 20, 25, stw[4])
    hline(px, w, h, 14, 18, 25, stw[5])

    # Paint golden-yellow oval melon rind with 3/4 top-left volume & subtle meridian ribs
    for y, (wx0, wx1) in open_window.items():
        for x in range(wx0, wx1 + 1):
            # 1px dark tuck shadow right where straw sleeve overlaps melon
            if x == wx0 or x == wx1 or (y == 16) or (y == 24 and x in (wx0, wx1)):
                if y <= 18 and x < 18:
                    col = yel[2]
                else:
                    col = yel[1] if y < 23 else yel[0]
            else:
                # Smooth 3/4 oval shading: bright top plane (y=17..20), warm amber front belly (y=21..24)
                dx = (x - 15.0) / 6.0
                dy = (y - 18.2) / 5.5
                dist = math.sqrt(0.75 * dx * dx + dy * dy)
                if y <= 19 and 12 <= x <= 16 and dist < 0.58:
                    col = yel[5]
                elif y <= 20 and dist < 0.95:
                    col = yel[4]
                elif y <= 21:
                    col = yel[3] if x < 19 else org[4]
                elif y == 22:
                    col = org[4] if 13 <= x <= 17 else org[3]
                elif y == 23:
                    col = yel[2] if x < 18 else org[2]
                else:
                    col = yel[1]

                # Subtle golden melon longitudinal ribs
                if y in (19, 20) and x in (14, 18):
                    col = org[4]
                elif y in (21, 22) and x in (14, 18):
                    col = org[3]
            put(px, w, h, x, y, col)

    # Extra specular highlight arc on top-left swell of exposed golden melon
    hline(px, w, h, 13, 16, 17, yel[5])
    hline(px, w, h, 12, 15, 18, yel[5])
    put(px, w, h, 12, 19, yel[5])

    # Twine cinch cords on front sleeve necks (x=7..8 and x=24..25)
    for bx in (7, 8, 24, 25):
        put(px, w, h, bx, 17, wod[0])
        put(px, w, h, bx, 25, wod[0])
        for y in range(18, 25):
            if y == 18:
                c = wod[6] if bx < 16 else wod[5]
            elif y <= 20:
                c = wod[5] if (bx + y) % 2 == 0 else wod[4]
            elif y <= 22:
                c = wod[3]
            else:
                c = wod[2] if y == 23 else wod[1]
            put(px, w, h, bx, y, c)

    return img


def paint_baklava_diamond(px, w: int, h: int, cx: int, cy: int, yel, org, flw, aka) -> None:
    # 9x5 foreshortened 3/4 diamond top plane: |x - cx| + 2*|y - cy| <= 4
    top_pts = {
        (x, y)
        for y in range(cy - 2, cy + 3)
        for x in range(cx - 4, cx + 5)
        if abs(x - cx) + 2 * abs(y - cy) <= 4
    }

    # Bottom-front boundary of the diamond top plane for dropping stacked vertical layers
    front_edge = {}
    for x in range(cx - 4, cx + 5):
        ys = [y for (px_x, y) in top_pts if px_x == x]
        front_edge[x] = max(ys)

    # Draw 4px-tall vertical cut side walls showing stacked golden phyllo layers
    for x, y_top in front_edge.items():
        for d in range(1, 6):
            wy = y_top + d
            if wy > 9:
                continue
            if x == cx - 4 or x == cx + 4:
                # Outer vertical corners of the cut pastry block
                if d == 5:
                    col = yel[0]
                elif x == cx - 4:
                    col = yel[0] if d in (1, 3) else yel[3]
                else:
                    col = flw[0] if d in (1, 3) else org[3]
            elif x < cx:
                # Front-left cut wall (grazed by top-left light)
                if d == 1:
                    col = org[2]
                elif d == 2:
                    col = yel[5] if x >= cx - 2 else yel[4]
                elif d == 3:
                    col = flw[2]
                elif d == 4:
                    col = yel[4]
                else:
                    col = yel[0]
            elif x == cx:
                # Center vertical corner ridge of the diamond block
                if d == 1:
                    col = org[3]
                elif d == 2:
                    col = yel[5]
                elif d == 3:
                    col = org[2]
                elif d == 4:
                    col = yel[4]
                else:
                    col = yel[0]
            else:
                # Front-right cut wall (facing the empty front-right copper pan corner!)
                if d == 1:
                    col = flw[2]
                elif d == 2:
                    col = yel[4]
                elif d == 3:
                    col = flw[1]
                elif d == 4:
                    col = org[4]
                else:
                    col = yel[0]
            put(px, w, h, x, wy, col)

        # Warm cast shadow on copper floor right under exposed wall
        if y_top + 6 <= 9 and x >= cx:
            put(px, w, h, x, y_top + 6, aka[1])

    # Outline any upper edges protruding against transparent background with darkest pastry shade
    for x, y in top_pts:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in top_pts:
                if px[nx, ny][3] == 0:
                    put(px, w, h, nx, ny, yel[0])

    # Paint flaky golden diamond top crust
    for x, y in top_pts:
        dx, dy = x - cx, y - cy
        if (dx == 0 and dy == 0):
            col = org[3]  # Center toasted honey dimple
        elif (dx == -1 and dy == 0):
            col = yel[5]
        elif dy < 0 or (dy == 0 and dx <= -2):
            col = yel[5] if dx <= 0 else yel[4]
        elif dy == 0:
            col = yel[4] if dx <= 2 else org[4]
        elif dy == 1:
            col = yel[4] if dx <= 0 else org[4]
        else:
            col = org[4]
        put(px, w, h, x, y, col)


def draw_bazaar_baklava_pan() -> Image.Image:
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    aka = PAL["aka"]
    stl = PAL["steel"]
    yel = PAL["yellow"]
    org = PAL["orange"]
    flw = PAL["floorwood"]
    asp = PAL["asphalt"]

    # Soft ground contact shadow under trivet and pan
    hline(px, w, h, 3, 28, 14, asp[1])
    hline(px, w, h, 5, 26, 14, asp[0])
    hline(px, w, h, 5, 26, 15, asp[1])
    for fx in (5, 6, 7, 15, 16, 17, 24, 25, 26):
        put(px, w, h, fx, 15, asp[0])

    # Low dark wrought-steel trivet beneath pan (y=12..14)
    # Outward side scroll tips peeking at corners
    put(px, w, h, 3, 12, stl[0])
    put(px, w, h, 3, 13, stl[2])
    put(px, w, h, 4, 13, stl[3])
    put(px, w, h, 28, 12, stl[0])
    put(px, w, h, 27, 13, stl[2])
    put(px, w, h, 28, 13, stl[0])

    # Trivet horizontal support ring bar (y=13)
    for x in range(5, 27):
        if x < 13:
            c = stl[3]
        elif x < 21:
            c = stl[2]
        else:
            c = stl[1]
        put(px, w, h, x, 13, c)

    # Three short sturdy trivet feet touching down to y=14
    put(px, w, h, 5, 13, stl[4])
    put(px, w, h, 6, 13, stl[2])
    put(px, w, h, 5, 14, stl[2])
    put(px, w, h, 6, 14, stl[0])
    put(px, w, h, 4, 14, stl[0])

    put(px, w, h, 15, 13, stl[3])
    put(px, w, h, 16, 13, stl[1])
    put(px, w, h, 15, 14, stl[1])
    put(px, w, h, 16, 14, stl[0])

    put(px, w, h, 25, 13, stl[2])
    put(px, w, h, 26, 13, stl[0])
    put(px, w, h, 25, 14, stl[1])
    put(px, w, h, 26, 14, stl[0])

    # Broad square copper pan (foreshortened 3/4 trapezoid: y=2..10 top, y=10..12 front wall)
    hline(px, w, h, 4, 27, 2, aka[0])
    hline(px, w, h, 5, 26, 3, aka[4])

    for y in range(3, 10):
        xl = 4 if y <= 4 else (3 if y <= 7 else 2)
        xr = 31 - xl
        # Outer dark copper outline
        put(px, w, h, xl, y, aka[0])
        put(px, w, h, xr, y, aka[0])
        # Left copper rim top bevel (brightly lit from top-left)
        put(px, w, h, xl + 1, y, aka[7] if 5 <= y <= 8 else aka[6])
        # Right copper rim top bevel + inner right copper wall catching top-left light
        put(px, w, h, xr - 1, y, aka[4])
        put(px, w, h, xr - 2, y, aka[5] if y >= 5 else aka[4])

        # Burnished syrup-glazed copper interior floor (visible in empty front-right corner!)
        for x in range(xl + 2, xr - 2):
            if y == 3:
                col = aka[2]
            elif (x + y) % 5 in (0, 1) and x >= 19:
                col = aka[4]
            elif (x + 2 * y) % 4 == 0:
                col = aka[2]
            else:
                col = aka[3]
            put(px, w, h, x, y, col)

    # Small side copper loop handles on pan
    for hy in range(6, 9):
        put(px, w, h, 1, hy, aka[0])
        put(px, w, h, 30, hy, aka[0])
    put(px, w, h, 2, 6, aka[6])
    put(px, w, h, 2, 7, aka[7])
    put(px, w, h, 2, 8, aka[4])
    put(px, w, h, 29, 6, aka[4])
    put(px, w, h, 29, 7, aka[3])
    put(px, w, h, 29, 8, aka[2])

    # Four thick diamond pastries arranged on top, leaving front-right corner (x=21..27, y=6..9) empty!
    # Painter's order: Back-Left -> Back-Right -> Front-Left -> Front-Center
    paint_baklava_diamond(px, w, h, 11, 3, yel, org, flw, aka)
    paint_baklava_diamond(px, w, h, 21, 3, yel, org, flw, aka)
    paint_baklava_diamond(px, w, h, 8, 6, yel, org, flw, aka)
    paint_baklava_diamond(px, w, h, 16, 6, yel, org, flw, aka)

    # Crisp dark toasted knife-cut separation between touching front tips at (12, 6) and back tips at (16, 3)
    put(px, w, h, 12, 6, flw[1])
    put(px, w, h, 12, 7, flw[0])
    put(px, w, h, 16, 3, flw[1])

    # Re-assert front copper pan rim (y=10..12) enclosing the front of the tray
    put(px, w, h, 2, 10, aka[0])
    put(px, w, h, 29, 10, aka[0])
    for x in range(3, 29):
        if x <= 8:
            c = aka[7]
        elif x <= 17:
            c = aka[6]
        elif x <= 24:
            c = aka[5]
        else:
            c = aka[4]
        put(px, w, h, x, 10, c)

    # Front vertical exterior face of copper pan (y=11) with subtle hammered sheen
    put(px, w, h, 2, 11, aka[0])
    put(px, w, h, 29, 11, aka[0])
    for x in range(3, 29):
        if x <= 7:
            c = aka[6] if x == 5 else aka[5]
        elif x <= 16:
            c = aka[5] if x == 12 else aka[4]
        elif x <= 24:
            c = aka[4] if x == 20 else aka[3]
        else:
            c = aka[2]
        put(px, w, h, x, 11, c)

    # Bottom copper pan outline (y=12) resting on the steel trivet
    hline(px, w, h, 3, 28, 12, aka[0])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: image size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) is not in locked palette")


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Unused reference check to keep ImageDraw import active and valid
    _ = ImageDraw

    sprites = [
        ("fa-oasis-mint-bundle", (32, 16), draw_oasis_mint_bundle()),
        ("fa-caravan-watermelon-canopy", (32, 32), draw_caravan_watermelon_canopy()),
        ("fa-bazaar-baklava-pan", (32, 16), draw_bazaar_baklava_pan()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()