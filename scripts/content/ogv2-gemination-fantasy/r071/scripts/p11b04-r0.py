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


def hex_to_rgba(h: str):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(img: Image.Image, x: int, y: int, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def draw_small_pebble(img: Image.Image, x0: int, y0: int, w: int, h: int, ramp):
    """Draws a small 3/4 top-down river pebble outlined in ramp[0] with top-left light."""
    mask = set()
    cx = x0 + (w - 1) / 2.0
    cy = y0 + (h - 1) / 2.0
    rx = w / 2.0 + 0.15
    ry = h / 2.0 + 0.15
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                mask.add((x, y))

    hi = ramp[min(5, len(ramp) - 1)]
    top = ramp[min(4, len(ramp) - 1)]
    mid = ramp[min(3, len(ramp) - 1)]
    shd = ramp[min(1, len(ramp) - 1)]
    out = ramp[0]

    for (x, y) in mask:
        is_edge = any(
            (nx, ny) not in mask
            for (nx, ny) in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            put(img, x, y, out)
        else:
            dx = x - cx
            dy = y - cy
            if dx <= -0.3 and dy <= -0.2:
                put(img, x, y, hi)
            elif dy <= 0.1:
                put(img, x, y, top)
            elif dx + dy < 0.8:
                put(img, x, y, mid)
            else:
                put(img, x, y, shd)


def build_streambed_slate_fin() -> Image.Image:
    """
    fa-streambed-slate-fin (32x32):
    A single thin flat dark slate slab standing upright at a slant in a streambed,
    with a clearly visible 3/4 top fracture plane & stepped cleavage shelf,
    a narrow lit left side thickness edge, and a few small asymmetric pebbles at its base.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    k = PAL["kuro"]
    asp = PAL["asphalt"]

    # 1. Grounded streambed contact shadow under base and right-leaning overhang
    draw.ellipse([4, 23, 27, 28], fill=asp[1])
    draw.ellipse([5, 22, 26, 27], fill=asp[0])
    draw.polygon([(7, 25), (22, 22), (26, 24), (19, 27), (9, 27)], fill=k[0])

    # 2. Slab 3D coordinate boundaries (leaning noticeably right at ~68 deg)
    # Left back edge x_lb(y) for y in 5..24
    x_lb = {
        5: 12, 6: 12, 7: 12,
        8: 11, 9: 11, 10: 11,
        11: 10, 12: 10,
        13: 9, 14: 9, 15: 9,
        16: 8, 17: 8, 18: 8,
        19: 7, 20: 7,
        21: 6, 22: 6, 23: 6,
        24: 5,
    }
    # Front-left arris x_lf(y) separating narrow left thickness face from broad front face
    x_lf = {
        8: 16, 9: 16,
        10: 15, 11: 15, 12: 15,
        13: 14, 14: 14,
        15: 13, 16: 13, 17: 13,
        18: 12, 19: 12, 20: 12,
        21: 11, 22: 11,
        23: 10, 24: 10,
        25: 9, 26: 9,
    }
    # Right overhanging edge x_rf(y) for y in 9..23
    x_rf = {
        9: 28, 10: 28,
        11: 27, 12: 27,
        13: 26, 14: 26, 15: 26,
        16: 25, 17: 25,
        18: 24, 19: 24, 20: 24,
        21: 23, 22: 23,
        23: 22,
    }
    # Top fracture plane y bounds (y_tb = back-top outline, y_tf = front-top arris) for x in 12..28
    top_bounds = {
        12: (5, 6),
        13: (4, 7),
        14: (4, 7),
        15: (4, 8),
        16: (3, 8),
        17: (3, 7),
        18: (3, 7),
        19: (3, 7),
        20: (4, 8),
        21: (4, 8),
        22: (5, 9),
        23: (5, 9),
        24: (6, 10),
        25: (6, 10),
        26: (7, 10),
        27: (8, 11),
        28: (9, 11),
    }
    # Buried base line y_base(x) for x in 5..22
    y_base = {
        5: 24, 6: 24, 7: 25, 8: 25,
        9: 26, 10: 26, 11: 26, 12: 26, 13: 26,
        14: 25, 15: 25, 16: 25, 17: 25,
        18: 24, 19: 24, 20: 24,
        21: 23, 22: 23,
    }

    # 3. Paint broad slanted front face (between x_lf..x_rf and y_tf..y_base)
    for y in range(7, 27):
        xl = x_lf.get(y, 16)
        xr = x_rf.get(y, 22)
        for x in range(xl, xr + 1):
            yb = y_base.get(x, 23)
            if y > yb:
                continue
            yt = top_bounds.get(x, (3, 7))[1]
            if y < yt:
                continue

            if y == yb or x == xr:
                put(img, x, y, k[0])
            elif y >= yb - 1:
                # Wet dark waterline band where slate enters streambed
                put(img, x, y, k[1])
            elif x == xr - 1:
                put(img, x, y, k[1])
            else:
                # Top-left to bottom-right directional lighting on flat slate face
                shade_val = (x - 12) * 0.45 + (y - 8) * 0.55
                if shade_val < 5.2:
                    col = k[4]
                elif shade_val < 9.5:
                    col = k[3]
                elif shade_val < 13.2:
                    col = k[2]
                else:
                    col = k[1]
                put(img, x, y, col)

    # 4. Stepped upper cleavage shelf across upper front face (3/4 top-down depth detail)
    # Exposes a secondary upward-facing slate terrace at y = 10..13
    for x in range(17, 27):
        ys = top_bounds[x][1] + 3
        if x < x_rf.get(ys, 27):
            put(img, x, ys - 1, k[5] if x <= 21 else k[4])
            put(img, x, ys, k[4] if x <= 21 else k[3])
            put(img, x, ys + 1, k[1])

    # Parallel slanted slate cleavage striations along the slab lean
    for y in range(10, 24):
        x1 = 12 + (24 - y) // 3
        if x_lf.get(y, 99) < x1 < x_rf.get(y, 0) - 1 and y < y_base.get(x1, 0) - 1:
            put(img, x1, y, k[2] if y < 17 else k[1])
            if x1 + 1 < x_rf.get(y, 0) - 1:
                put(img, x1 + 1, y, k[4] if y < 16 else k[3])

        x2 = 17 + (24 - y) // 3
        if x_lf.get(y, 99) < x2 < x_rf.get(y, 0) - 1 and y > top_bounds.get(x2, (3, 10))[1] + 4:
            if y < y_base.get(x2, 0) - 1:
                put(img, x2, y, k[1])
                if x2 - 1 > x_lf.get(y, 99):
                    put(img, x2 - 1, y, k[3])

    # Subtle damp meniscus highlights just above the streambed base
    for (wx, wy) in ((11, 25), (12, 25), (15, 24), (16, 24)):
        put(img, wx, wy, k[3])

    # 5. Narrow left side thickness plane (shows crisp thinness of the flat slab)
    for y in range(5, 26):
        xl = x_lb.get(y, 5)
        xr = x_lf.get(y, 16)
        for x in range(xl, xr + 1):
            yb = y_base.get(x, 26)
            if y > yb:
                continue
            if x in top_bounds and y < top_bounds[x][0]:
                continue
            if x == xl or y == yb:
                put(img, x, y, k[0])
            elif x == xr:
                # Sharp lit front-left arris ridge
                put(img, x, y, k[6] if y < 15 else (k[5] if y < 22 else k[4]))
            else:
                # Directly faces top-left light
                if y >= yb - 1:
                    put(img, x, y, k[2])
                elif y < 14:
                    put(img, x, y, k[5] if x == xl + 1 else k[4])
                elif y < 20:
                    put(img, x, y, k[4] if x == xl + 1 else k[3])
                else:
                    put(img, x, y, k[3])

    # 6. Top fractured thickness plane (upper 3/4 top-down bevels across the slanted crest)
    for x, (ytb, ytf) in top_bounds.items():
        for y in range(ytb, ytf + 1):
            if y == ytb or (x == 28 and y <= ytf):
                put(img, x, y, k[0])
            elif x == 12:
                put(img, x, y, k[0])
            elif y == ytf:
                # Bright front-top edge of the top plane
                if 16 <= x <= 19:
                    put(img, x, y, k[7] if x in (17, 18) else k[6])
                elif x <= 23:
                    put(img, x, y, k[5])
                else:
                    put(img, x, y, k[4])
            else:
                # Upward-facing flat slate fracture surface
                if x <= 19:
                    put(img, x, y, k[6] if y == ytb + 1 else k[5])
                elif x <= 24:
                    put(img, x, y, k[5] if y == ytb + 1 else k[4])
                else:
                    put(img, x, y, k[4])

    # 7. Asymmetric small river pebbles scattered naturally around the base
    draw_small_pebble(img, 4, 24, 5, 4, PAL["stone"])
    draw_small_pebble(img, 9, 26, 3, 3, PAL["pavement"])
    draw_small_pebble(img, 16, 25, 5, 4, PAL["flagstone"])
    draw_small_pebble(img, 22, 22, 4, 4, PAL["concrete"])

    return img


def build_wild_split_cantaloupe() -> Image.Image:
    """
    fa-wild-split-cantaloupe (32x16):
    One round ripe ocher cantaloupe in 3/4 top-down view on a short trailing vine
    with one curled leaf, clearly patterned netted skin, and a thin hairline crack
    across its top crown (no open cut face, zero mouth/teeth look).
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    fol = PAL["foliage"]
    mos = PAL["moss"]
    yel = PAL["yellow"]
    ced = PAL["cedar"]
    stw = PAL["straw"]
    org = PAL["orange"]
    soi = PAL["soil"]

    # 1. Soft opaque contact shadows under vine, leaf, and round melon
    for x in range(3, 12):
        put(img, x, 13, soi[0])
    for x in range(5, 11):
        put(img, x, 12, fol[0])
    for x in range(14, 27):
        put(img, x, 14, soi[0] if 15 <= x <= 25 else yel[0])
    for x in range(16, 25):
        put(img, x, 15, soi[0])

    # 2. Short trailing vine stem on the left (x=2..13, y=6..12)
    vine_pts = [
        (2, 12, fol[0]), (3, 12, fol[0]), (4, 12, fol[0]),
        (2, 11, fol[0]), (3, 11, fol[3]), (4, 11, fol[2]), (5, 11, fol[0]), (6, 11, fol[0]),
        (4, 10, fol[0]), (5, 10, fol[4]), (6, 10, fol[2]), (7, 10, fol[0]), (8, 10, fol[0]),
        (6, 9, fol[0]), (7, 9, fol[4]), (8, 9, fol[2]), (9, 9, fol[0]),
        (8, 8, fol[3]), (9, 8, fol[2]), (10, 8, fol[0]),
        (9, 7, fol[3]), (10, 7, fol[3]), (11, 7, fol[1]),
        (10, 6, fol[4]), (11, 6, fol[3]), (12, 6, fol[2]),
    ]
    for (vx, vy, vc) in vine_pts:
        put(img, vx, vy, vc)

    # Small delicate curling vine tendril peeking from right base (x=27..30, y=10..13)
    tendril_pts = [
        (27, 11, fol[1]), (28, 11, fol[3]), (29, 10, fol[4]), (30, 10, fol[3]),
        (30, 11, fol[2]), (29, 12, fol[0]), (28, 12, fol[0]), (29, 11, fol[1]),
    ]
    for (tx, ty, tc) in tendril_pts:
        put(img, tx, ty, tc)

    # 3. Round 16x14 cantaloupe body (x=12..27, y=1..14) with smooth pixel-art oval contour
    row_spans = {
        1: (17, 22),
        2: (15, 24),
        3: (14, 25),
        4: (13, 26),
        5: (13, 26),
        6: (12, 27),
        7: (12, 27),
        8: (12, 27),
        9: (12, 27),
        10: (13, 26),
        11: (13, 26),
        12: (14, 25),
        13: (15, 24),
        14: (17, 22),
    }
    melon_mask = set()
    for y, (x0, x1) in row_spans.items():
        for x in range(x0, x1 + 1):
            melon_mask.add((x, y))

    # Hairline crack coordinates high on the 3/4 top dome (curving gently over top plane)
    crack_coords = [(16, 4), (17, 4), (18, 3), (19, 3), (20, 4), (21, 4), (22, 5)]
    crack_set = set(crack_coords)
    crack_margin = set()
    for (cxp, cyp) in crack_coords:
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if (cxp + dx, cyp + dy) not in crack_set:
                    crack_margin.add((cxp + dx, cyp + dy))

    cx, cy = 19.5, 7.5
    lx, ly, lz = -0.55, -0.62, 0.56

    for (x, y) in melon_mask:
        is_outline = any(
            (nx, ny) not in melon_mask
            for (nx, ny) in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_outline:
            put(img, x, y, yel[0] if (x + y) < 28 else ced[0])
            continue

        # 3D sphere normal & top-left directional illumination
        nx = (x - cx) / 7.6
        ny = (y - cy) / 6.6
        nz = math.sqrt(max(0.06, 1.0 - min(0.94, nx * nx + ny * ny)))
        light = nx * lx + ny * ly + nz * lz

        # Woven diamond reticulated cantaloupe netting pattern
        u = x - 13
        v = y - 2
        is_net = ((u + v) % 3 == 0) or ((u - v + 15) % 3 == 0)

        # Suppress bright pale netting adjacent to the top crack so zero tooth-like dots appear
        if (x, y) in crack_margin:
            if y <= 3 or (y == 4 and x <= 19):
                col = yel[3]
            else:
                col = ced[4] if light > 0.35 else yel[2]
            put(img, x, y, col)
            continue

        if light >= 0.56:
            col = (stw[5] if (u + v) % 2 == 0 else ced[6]) if is_net else yel[3]
        elif light >= 0.25:
            col = (ced[5] if (x + y) % 2 == 0 else stw[4]) if is_net else yel[2]
        elif light >= -0.05:
            col = ced[4] if is_net else (yel[1] if y < 11 else ced[2])
        else:
            col = ced[2] if is_net else ced[1]

        put(img, x, y, col)

    # Stem attachment calyx dimple on left-top shoulder of the cantaloupe
    put(img, 12, 6, fol[0])
    put(img, 13, 5, fol[1])
    put(img, 13, 6, mos[3])
    put(img, 14, 6, mos[2])
    put(img, 13, 7, fol[1])
    put(img, 12, 7, ced[0])
    put(img, 12, 8, ced[0])

    # Paint the 1px thin top crack (warm amber-orange split line across top rind, no open face)
    put(img, 16, 4, org[1])
    put(img, 17, 4, org[2])
    put(img, 18, 3, org[3])
    put(img, 19, 3, org[2])
    put(img, 20, 4, org[3])
    put(img, 21, 4, org[2])
    put(img, 22, 5, org[1])

    # 4. Curled broad melon leaf arching over the vine stem on the left (x=1..11, y=2..10)
    leaf_rows = {
        2: [
            (4, fol[0]), (5, fol[0]), (6, fol[0]), (7, fol[0]), (8, fol[0]),
        ],
        3: [
            (2, fol[0]), (3, fol[0]), (4, fol[5]), (5, fol[6]), (6, fol[6]),
            (7, fol[5]), (8, fol[4]), (9, fol[0]), (10, fol[0]),
        ],
        4: [
            (1, fol[0]), (2, fol[5]), (3, fol[6]), (4, fol[5]), (5, fol[5]),
            (6, fol[4]), (7, fol[4]), (8, fol[4]), (9, fol[3]), (10, fol[0]),
        ],
        5: [
            (1, fol[0]), (2, fol[4]), (3, fol[5]), (4, fol[4]), (5, fol[3]),
            (6, fol[4]), (7, fol[3]), (8, fol[3]), (9, fol[4]), (10, fol[3]), (11, fol[0]),
        ],
        6: [
            (1, fol[0]), (2, fol[3]), (3, fol[4]), (4, fol[4]), (5, fol[4]),
            (6, fol[2]), (7, fol[3]), (8, fol[2]), (9, fol[2]), (10, fol[0]),
        ],
        7: [
            (2, fol[0]), (3, fol[3]), (4, fol[4]), (5, fol[5]), (6, fol[4]),
            (7, fol[2]), (8, fol[1]), (9, fol[0]),
        ],
        8: [
            (3, fol[0]), (4, fol[2]), (5, fol[2]), (6, fol[2]), (7, fol[1]), (8, fol[0]),
        ],
        9: [
            (4, fol[0]), (5, fol[1]), (6, fol[1]), (7, fol[0]),
        ],
        10: [
            (5, fol[0]), (6, fol[0]),
        ],
    }
    for y, entries in leaf_rows.items():
        for (x, col) in entries:
            put(img, x, y, col)

    return img


def validate_sprite(img: Image.Image, expected_size, sprite_id: str):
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
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    random.seed(42)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-streambed-slate-fin", (32, 32), build_streambed_slate_fin()),
        ("fa-wild-split-cantaloupe", (32, 16), build_wild_split_cantaloupe()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()