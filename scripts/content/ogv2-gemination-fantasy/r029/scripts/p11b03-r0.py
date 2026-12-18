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
ALLOWED_RGB = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}


def cos_interp(points: list[tuple[float, float]], x: float) -> float:
    if x <= points[0][0]:
        return points[0][1]
    if x >= points[-1][0]:
        return points[-1][1]
    for i in range(len(points) - 1):
        x0, v0 = points[i]
        x1, v1 = points[i + 1]
        if x0 <= x <= x1:
            if x1 == x0:
                return v1
            t = (x - x0) / (x1 - x0)
            s = 0.5 * (1.0 - math.cos(math.pi * t))
            return v0 + (v1 - v0) * s
    return points[-1][1]


def put(px, w: int, h: int, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def put_if_empty(px, w: int, h: int, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h and px[x, y][3] == 0:
        px[x, y] = color


def draw_grass_blade(px, w: int, h: int, coords: list[tuple[int, int, tuple[int, int, int, int]]]) -> None:
    for x, y, col in coords:
        put(px, w, h, x, y, col)


def draw_fairy_oak_leaf_slide() -> Image.Image:
    random.seed(42)
    W, H = 48, 32
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = img.load()
    _ = ImageDraw.Draw(img)

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    foliage = PAL["foliage"]
    lawn = PAL["lawn"]
    yellow = PAL["yellow"]
    straw = PAL["straw"]
    moss = PAL["moss"]
    green = PAL["green"]
    ink = PAL["ink"]

    # -------------------------------------------------------------------------
    # 1. Ground contact shadows & background grass tufts
    # -------------------------------------------------------------------------
    # Left base contact shadows (under back ladder foot, front ladder foot, forked post)
    for x in range(1, 5):
        put(px, W, H, x, 24, moss[0])
    put(px, W, H, 2, 24, ink[0])
    put(px, W, H, 3, 24, ink[0])

    for x in range(4, 9):
        put(px, W, H, x, 27, moss[0])
    for x in range(5, 8):
        put(px, W, H, x, 27, ink[0])
        put(px, W, H, x, 28, moss[0])

    for x in range(12, 19):
        put(px, W, H, x, 27, moss[0])
    for x in range(13, 18):
        put(px, W, H, x, 28, moss[0])
    for x in range(14, 17):
        put(px, W, H, x, 27, ink[0])
        put(px, W, H, x, 28, ink[0])

    # Right landing grass patch & contact shadow (where the leaf slide meets the grass)
    for x in range(32, 46):
        put(px, W, H, x, 27, foliage[0])
        put(px, W, H, x, 28, moss[0])
    for x in range(34, 45):
        put(px, W, H, x, 28, ink[0])
        put(px, W, H, x, 29, moss[0])
    for x in range(36, 43):
        put(px, W, H, x, 29, green[0])

    # Background grass blades poking out behind left base and right slide run-out
    back_blades = [
        # Left behind back ladder foot
        (1, 23, green[0]), (1, 22, green[2]), (0, 21, green[3]),
        (17, 26, green[0]), (18, 25, green[2]), (18, 24, green[3]),
        # Right behind slide landing tip
        (43, 21, green[0]), (44, 20, green[3]), (45, 19, green[4]),
        (44, 23, green[1]), (45, 22, green[3]), (46, 21, green[4]),
        (45, 25, green[1]), (46, 24, green[3]), (46, 26, green[0]),
        (31, 26, green[0]), (30, 25, green[2]), (31, 27, moss[0]),
    ]
    draw_grass_blade(px, W, H, back_blades)

    # -------------------------------------------------------------------------
    # 2. Back twig elements: Forked Y-twig trunk + back fork arm + back ladder rail + rungs
    # -------------------------------------------------------------------------
    # Forked Y-twig main trunk (x ~ 13..16, y = 15..27)
    for y in range(15, 28):
        shift = 1 if y >= 25 else 0
        put(px, W, H, 13, y, wood[0])
        put(px, W, H, 14, y, wood[4] if y % 4 != 0 else wood[3])
        put(px, W, H, 15, y, wood[2] if y % 3 != 0 else wood[1])
        put(px, W, H, 16, y, wood[0])
        if shift:
            put(px, W, H, 12, 27, wood[0])
            put(px, W, H, 13, 27, wood[3])
            put(px, W, H, 16, 27, wood[1])
            put(px, W, H, 17, 27, wood[0])

    # Back fork arm of Y-twig rising behind the upper leaf stem (y = 3..14)
    for y in range(3, 15):
        xc = 12 if y <= 7 else (13 if y <= 11 else 14)
        if y == 3:
            put(px, W, H, xc, y, wood[0])
            put(px, W, H, xc + 1, y, wood[0])
        else:
            put(px, W, H, xc - 1, y, wood[0])
            put(px, W, H, xc, y, wood[5] if y == 4 else wood[4])
            put(px, W, H, xc + 1, y, wood[2])
            put(px, W, H, xc + 2, y, wood[0])

    # Back ladder rail climbing from (2, 24) up to handrail (8..9, 4)
    def back_rail_x(y: int) -> int:
        if y <= 4:
            return 9
        if y == 5:
            return 8
        return 2 + round((24 - y) * 6.0 / 20.0)

    put(px, W, H, 8, 3, wood[0])
    put(px, W, H, 9, 3, wood[0])
    for y in range(4, 25):
        xc = back_rail_x(y)
        put(px, W, H, xc - 1, y, wood[0])
        put(px, W, H, xc, y, wood[5] if y <= 6 else wood[4])
        put(px, W, H, xc + 1, y, wood[2] if y <= 5 else wood[0])
    put(px, W, H, 1, 24, wood[0])
    put(px, W, H, 2, 24, wood[0])

    # 3 crisp horizontal/angled twig ladder rungs with open 2-px transparent gaps between them
    rung_bases = [21, 15, 9]
    for yb_rung in rung_bases:
        xb_start = back_rail_x(yb_rung)
        for t in range(0, 5):
            rx = xb_start + t
            ry = yb_rung + (0 if t == 0 else (1 if t <= 2 else 2))
            put_if_empty(px, W, H, rx, ry - 1, wood[0])
            put(px, W, H, rx, ry, cedar[5] if t < 3 else wood[6])
            put(px, W, H, rx, ry + 1, wood[3] if t < 2 else wood[2])
            put(px, W, H, rx, ry + 2, wood[0])

    # -------------------------------------------------------------------------
    # 3. Giant curved lobed oak leaf slide (x = 12..45) + petiole stem (x = 9..12)
    # -------------------------------------------------------------------------
    mid_pts = [
        (12.0, 6.5),
        (15.0, 7.6),
        (18.0, 9.6),
        (21.0, 12.1),
        (24.0, 14.8),
        (27.0, 17.3),
        (30.0, 19.4),
        (33.0, 20.9),
        (36.0, 21.8),
        (39.0, 22.2),
        (42.0, 22.3),
        (45.0, 22.1),
    ]

    w_back_pts = [
        (12.0, 1.8),
        (14.0, 2.7),
        (17.5, 4.7),   # Back Lobe 1
        (21.0, 2.1),   # Back Sinus 1
        (24.5, 6.5),   # Back Lobe 2 (main wide oak lobe)
        (29.5, 2.2),   # Back Sinus 2
        (33.5, 5.8),   # Back Lobe 3
        (38.0, 2.2),   # Back Sinus 3
        (41.5, 4.1),   # Terminal lobe swell
    ]

    w_front_pts = [
        (12.0, 1.8),
        (14.5, 2.6),
        (18.5, 4.9),   # Front Lobe 1
        (21.5, 2.0),   # Front Sinus 1
        (26.0, 5.6),   # Front Lobe 2
        (30.0, 1.9),   # Front Sinus 2
        (35.0, 4.1),   # Front Lobe 3
        (38.5, 1.9),   # Front Sinus 3
        (41.8, 3.2),   # Terminal lobe swell
    ]

    yt_map: dict[int, int] = {}
    ym_map: dict[int, float] = {}
    yc_map: dict[int, int] = {}
    yb_map: dict[int, int] = {}
    leaf_mask = [[False] * W for _ in range(H)]

    for x in range(12, 46):
        ym_f = cos_interp(mid_pts, float(x))
        ym_map[x] = ym_f
        if x <= 41:
            wb = cos_interp(w_back_pts, float(x))
            wf = cos_interp(w_front_pts, float(x))
        else:
            # Rounded apical oak lobe tip from x=41.5..45
            dx_tip = (x - 41.5) / 3.8
            cap = math.sqrt(max(0.08, 1.0 - dx_tip * dx_tip))
            wb = 4.1 * cap
            wf = 3.2 * cap

        yt = round(ym_f - wb)
        yc = round(ym_f + wf)
        if x in range(17, 29):
            thick = 3
        elif x in (12, 44, 45):
            thick = 1
        else:
            thick = 2
        yb = yc + thick

        yt_map[x] = yt
        yc_map[x] = yc
        yb_map[x] = yb
        for y in range(yt, yb + 1):
            if 0 <= y < H:
                leaf_mask[y][x] = True

    # Render interior shading of the concave 3/4 oak leaf slide
    for x in range(12, 46):
        yt = yt_map[x]
        yc = yc_map[x]
        yb = yb_map[x]
        ym = round(ym_map[x])
        yt_prev = yt_map.get(x - 1, yt)
        yc_prev = yc_map.get(x - 1, yc)

        for y in range(yt, yb + 1):
            if not (0 <= y < H):
                continue
            # Watertight 4-neighbor perimeter check for foliage[0] outline
            is_border = (
                x == 12
                or x == 45
                or y == yt
                or y == yb
                or not leaf_mask[y][x - 1]
                or not leaf_mask[y][x + 1]
                or (y > 0 and not leaf_mask[y - 1][x])
                or (y < H - 1 and not leaf_mask[y + 1][x])
            )
            if is_border:
                put(px, W, H, x, y, foliage[0])
                continue

            if y == yt + 1:
                # Far curled rim catching top-left light
                if yt <= yt_prev and x < 41:
                    put(px, W, H, x, y, foliage[6])
                else:
                    put(px, W, H, x, y, foliage[5])
            elif y < ym:
                # Far inner concave wall sloping down toward central rib
                dist_top = y - (yt + 1)
                if dist_top == 1 and (ym - yt) >= 4:
                    put(px, W, H, x, y, foliage[3])
                elif (ym - y) >= 2:
                    put(px, W, H, x, y, lawn[2])
                else:
                    put(px, W, H, x, y, foliage[4])
            elif y == yc:
                # Near curled lip crest catching bright top-left highlight
                if yc <= yc_prev + 1 and x < 42:
                    put(px, W, H, x, y, foliage[6])
                else:
                    put(px, W, H, x, y, foliage[5])
            elif ym < y < yc:
                # Broad smooth inner sliding bed facing up-left
                if y == ym + 1 and (yc - ym) >= 3:
                    put(px, W, H, x, y, lawn[4] if 15 <= x <= 33 else foliage[4])
                else:
                    put(px, W, H, x, y, foliage[5])
            else:
                # y > yc: 3D shaded front thickness face of the curved leaf
                if y == yc + 1 and (yb - yc) >= 3:
                    put(px, W, H, x, y, foliage[2])
                elif y == yc + 1 and x < 28:
                    put(px, W, H, x, y, foliage[2])
                else:
                    put(px, W, H, x, y, foliage[1])

    # Subtle forward-pointing lateral oak veins branching from central rib into the 3 lobe pairs
    veins = [
        # Lobe Pair 1 veins
        [(15, -1, straw[3]), (16, -2, moss[4]), (17, -3, foliage[5])],
        [(15, 1, straw[3]), (16, 2, moss[4]), (17, 3, foliage[5]), (18, 3, foliage[5])],
        # Lobe Pair 2 veins
        [(21, -1, straw[3]), (22, -2, moss[4]), (23, -3, moss[4]), (24, -4, foliage[5])],
        [(22, 1, straw[3]), (23, 2, moss[4]), (24, 3, moss[4]), (25, 4, foliage[5])],
        # Lobe Pair 3 veins
        [(30, -1, straw[3]), (31, -2, moss[4]), (32, -3, moss[4]), (33, -4, foliage[5])],
        [(31, 1, straw[3]), (32, 2, moss[4]), (33, 3, foliage[5]), (34, 3, foliage[5])],
    ]
    for vein in veins:
        for vx, dy_off, vcol in vein:
            vy = round(ym_map[vx]) + dy_off
            if yt_map[vx] + 1 < vy < yc_map[vx]:
                put(px, W, H, vx, vy, vcol)

    # Golden central rib following the full slope of the slide (x = 12..43)
    prev_ry = None
    for x in range(12, 44):
        ry = round(ym_map[x])
        if x <= 18:
            main_col = yellow[5] if 13 <= x <= 16 else yellow[4]
            step_col = yellow[3]
        elif x <= 33:
            main_col = yellow[4] if x % 3 != 0 else yellow[3]
            step_col = yellow[2]
        elif x <= 40:
            main_col = yellow[3]
            step_col = straw[3]
        else:
            main_col = straw[4] if x <= 42 else moss[4]
            step_col = straw[3]

        put(px, W, H, x, ry, main_col)
        # Keep 4-connected smooth golden rib on diagonal steps
        if prev_ry is not None and ry > prev_ry:
            if ry - 1 > yt_map[x]:
                put(px, W, H, x, ry - 1, step_col)
        prev_ry = ry

    # Woody-golden petiole stem hooking onto top platform at x = 9..12
    petiole_pixels = [
        (9, 6, wood[0]), (10, 5, wood[0]), (11, 5, foliage[0]),
        (9, 7, wood[0]), (10, 6, yellow[3]), (11, 6, yellow[4]), (12, 6, yellow[4]),
        (10, 7, yellow[1]), (11, 7, yellow[2]),
        (10, 8, wood[0]), (11, 8, foliage[0]),
    ]
    draw_grass_blade(px, W, H, petiole_pixels)

    # -------------------------------------------------------------------------
    # 4. Foreground overlaps: Front arm of forked Y-twig, front ladder rail, front grass
    # -------------------------------------------------------------------------
    # Front fork arm of Y-twig cradling the lower rim of the upper slide (x = 14..18, y = 11..15)
    front_fork = [
        (14, 15, wood[4]), (15, 15, wood[3]), (16, 15, wood[0]),
        (14, 14, wood[0]), (15, 14, wood[5]), (16, 14, wood[3]), (17, 14, wood[0]),
        (15, 13, wood[0]), (16, 13, wood[5]), (17, 13, wood[2]), (18, 13, wood[0]),
        (16, 12, wood[0]), (17, 12, cedar[4]), (18, 12, wood[0]),
        (17, 11, wood[0]),
    ]
    draw_grass_blade(px, W, H, front_fork)

    # Front ladder rail climbing from (6, 27) up to handrail (12..13, 6)
    def front_rail_x(y: int) -> int:
        if y <= 7:
            return 12
        return 6 + round((27 - y) * 6.0 / 20.0)

    put(px, W, H, 12, 6, wood[0])
    put(px, W, H, 13, 6, wood[0])
    for y in range(7, 28):
        xc = front_rail_x(y)
        put(px, W, H, xc - 1, y, wood[0])
        if y <= 9:
            put(px, W, H, xc, y, wood[6] if y == 7 else wood[5])
            put(px, W, H, xc + 1, y, wood[3])
            put(px, W, H, xc + 2, y, wood[0])
        else:
            put(px, W, H, xc, y, wood[5] if y % 5 != 0 else wood[4])
            put(px, W, H, xc + 1, y, wood[2])
            put(px, W, H, xc + 2, y, wood[0])
    put(px, W, H, 5, 27, wood[0])
    put(px, W, H, 6, 28, wood[0])
    put(px, W, H, 7, 28, wood[0])

    # Foreground grass blades cradling the leaf landing and wooden feet
    front_blades = [
        # Left ladder & forked post feet tufts
        (4, 26, green[2]), (4, 27, green[0]),
        (8, 26, green[3]), (8, 27, green[1]),
        (13, 26, green[3]), (13, 27, green[1]),
        (17, 26, green[4]), (17, 27, green[2]),
        # Slide landing foreground grass tufts
        (32, 26, green[3]), (33, 25, green[4]), (33, 26, green[2]), (33, 27, green[0]),
        (34, 27, green[2]), (35, 26, moss[4]), (35, 27, green[1]),
        (39, 27, green[2]), (40, 26, green[3]), (40, 27, green[1]),
        (42, 26, green[4]), (42, 27, green[2]), (43, 25, green[4]), (43, 26, green[2]), (43, 27, green[0]),
        (44, 25, moss[4]), (44, 26, green[2]), (45, 24, green[4]), (45, 25, green[2]),
    ]
    draw_grass_blade(px, W, H, front_blades)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA image, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-fairy-oak-leaf-bathtub-slide"
    img = draw_fairy_oak_leaf_slide()
    validate_sprite(img, (48, 32))
    out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()