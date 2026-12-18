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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for ramp in PAL.values() for rgb in ramp}


def put(img: Image.Image, x: int, y: int, rgb: tuple[int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), (rgb[0], rgb[1], rgb[2], 255))


def fill_rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, rgb: tuple[int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, rgb)


def fill_ellipse(img: Image.Image, cx: float, cy: float, rx: float, ry: float, rgb: tuple[int, int, int]) -> None:
    w, h = img.size
    for y in range(max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, rgb)


def validate_sprite(img: Image.Image, expected_w: int, expected_h: int, name: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{name}: expected size {(expected_w, expected_h)}, got {img.size}")
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_melon_sofa() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gr = PAL["green"]
    yl = PAL["yellow"]
    cr = PAL["cream"]
    sh = PAL["asphalt"]
    ku = PAL["kuro"]

    # 1. Soft opaque contact shadow underneath the sofa
    fill_ellipse(img, 23.5, 28.2, 20.5, 2.2, sh[1])
    fill_ellipse(img, 23.5, 28.0, 17.5, 1.5, sh[0])
    fill_rect(img, 5, 28, 9, 29, ku[0])
    fill_rect(img, 38, 28, 42, 29, ku[0])

    # 2. Carved low gold bun feet at front corners
    for fx, is_left in ((5, True), (38, False)):
        fill_rect(img, fx, 26, fx + 4, 28, yl[0])
        if is_left:
            put(img, fx + 1, 27, yl[4])
            put(img, fx + 2, 27, yl[3])
            put(img, fx + 3, 27, yl[2])
        else:
            put(img, fx + 1, 27, yl[3])
            put(img, fx + 2, 27, yl[2])
            put(img, fx + 3, 27, yl[1])

    # 3. Deeply ribbed melon-shaped green velvet backrest
    in_melon = [[False] * w for _ in range(h)]
    rib_idx = [[-1] * w for _ in range(h)]
    rib_t = [[0.0] * w for _ in range(h)]
    top_y_map = [[0.0] * w for _ in range(h)]

    for y in range(1, 19):
        fan_scale = 18.2 - 0.22 * (y - 4.0)
        for x in range(4, 44):
            u = (x - 23.5) / fan_scale
            if -1.0 <= u <= 1.0:
                rf = (u + 1.0) * 3.5
                k = min(6, max(0, int(math.floor(rf))))
                t = rf - k
                nx = (x - 23.5) / 18.2
                y_base = 2.8 + 8.0 * (nx * nx)
                bump = 1.45 * math.sin(math.pi * t)
                yt = y_base - bump
                if y >= yt and y <= 17:
                    in_melon[y][x] = True
                    rib_idx[y][x] = k
                    rib_t[y][x] = t
                    top_y_map[y][x] = yt

    for y in range(1, 18):
        for x in range(4, 44):
            if not in_melon[y][x]:
                continue
            # 1px perimeter outline of backrest
            is_edge = (
                not in_melon[y - 1][x]
                or not in_melon[y][x - 1]
                or not in_melon[y][x + 1]
            )
            if is_edge:
                put(img, x, y, gr[0])
                continue

            k = rib_idx[y][x]
            t = rib_t[y][x]
            dy = y - top_y_map[y][x]

            # Continuous deep rib groove where rib index transitions
            if in_melon[y][x - 1] and rib_idx[y][x - 1] != k:
                put(img, x, y, gr[1] if dy < 2.4 and k <= 4 else gr[0])
                continue
            if in_melon[y][x + 1] and rib_idx[y][x + 1] != k:
                put(img, x, y, gr[1] if dy < 3.5 else gr[0])
                continue

            # Plump 3/4 melon lobe shading (top dome plane + front ribbed curve)
            if dy <= 4.2:
                # Top plane of each melon lobe
                if k <= 3:
                    if 0.24 <= t <= 0.56 and 1.2 <= dy <= 2.9:
                        col = gr[5]
                    elif 0.16 <= t <= 0.74:
                        col = gr[4]
                    else:
                        col = gr[3]
                elif k == 4:
                    if 0.25 <= t <= 0.48 and 1.3 <= dy <= 2.4:
                        col = gr[5]
                    elif 0.18 <= t <= 0.68:
                        col = gr[4]
                    else:
                        col = gr[3]
                elif k == 5:
                    col = gr[4] if (0.20 <= t <= 0.52 and dy <= 2.8) else gr[3]
                else:
                    col = gr[3] if (0.20 <= t <= 0.52 and dy <= 2.6) else gr[2]
            else:
                # Front-facing ribbed backrest curving down into seat crease
                if y >= 15:
                    col = gr[2] if (k <= 3 and 0.22 <= t <= 0.55) else gr[1]
                elif k <= 2:
                    if 0.20 <= t <= 0.45 and dy <= 7.2:
                        col = gr[4]
                    elif 0.16 <= t <= 0.68:
                        col = gr[3]
                    else:
                        col = gr[2]
                elif k <= 4:
                    if 0.22 <= t <= 0.42 and dy <= 6.2:
                        col = gr[4]
                    elif 0.18 <= t <= 0.62:
                        col = gr[3]
                    else:
                        col = gr[2]
                else:
                    if 0.20 <= t <= 0.52 and dy <= 7.5:
                        col = gr[2]
                    else:
                        col = gr[1]
            put(img, x, y, col)

    # 4. Low green velvet base / front apron under seat
    fill_rect(img, 6, 23, 41, 26, gr[0])
    for x in range(7, 41):
        if x < 16:
            c_top, c_bot = gr[3], gr[2]
        elif x < 30:
            c_top, c_bot = gr[2], gr[1]
        else:
            c_top, c_bot = gr[1], gr[1]
        put(img, x, 24, c_top)
        put(img, x, 25, c_bot)
    # Subtle gilded molding accent centered on low apron
    for x in range(13, 35):
        put(img, x, 25, yl[3] if x < 24 else yl[2])

    # 5. Single cream seat pad framed between the two arms
    # Top plane (y=15..20) + front cushion thickness (y=21..23)
    for x in range(10, 38):
        # Tucked back seam with subtle scalloped contact shadow from melon ribs
        rib_shadow = (rib_idx[15][x] != rib_idx[15][x - 1]) if in_melon[15][x] else False
        put(img, x, 15, cr[0] if rib_shadow else cr[1])
        for y in range(16, 21):
            if x in (10, 11):
                col = cr[3] if x == 11 else cr[2]
            elif x in (36, 37):
                col = cr[2]
            elif y == 16:
                col = cr[4] if x < 30 else cr[3]
            elif y == 20:
                # Piped front crown of cushion
                col = cr[6] if 12 <= x <= 29 else cr[5]
            else:
                if 13 <= x <= 27 and 17 <= y <= 19:
                    col = cr[6]
                elif x <= 32:
                    col = cr[5]
                else:
                    col = cr[4]
            put(img, x, y, col)

        # Front vertical face of single cream pad
        if x <= 11 or x >= 36:
            put(img, x, 21, cr[2])
            put(img, x, 22, cr[1])
        elif x <= 27:
            put(img, x, 21, cr[4])
            put(img, x, 22, cr[3])
        else:
            put(img, x, 21, cr[3])
            put(img, x, 22, cr[2])
        put(img, x, 23, cr[0])

    # Subtle tailored piping dimples on single cushion top
    for tx in (18, 29):
        put(img, tx, 18, cr[4])
        put(img, tx + 1, 18, cr[6])

    # 6. Two rolled gold arms (3/4 bolster top cylinder + front spiral volute scrolls)
    # Left arm top cylinder (y=11..16)
    left_top_rows = {
        11: (4, ".OOOOO."),
        12: (4, "O45432O"),
        13: (3, "O455432O"),
        14: (3, "O455432O"),
        15: (2, "O3554432O"),
        16: (2, "O34554321O"),
    }
    # Right arm top cylinder (y=11..16), symmetric silhouette, top-left lit
    right_top_rows = {
        11: (37, ".OOOOO."),
        12: (37, "O34432O"),
        13: (37, "O344321O"),
        14: (37, "O344321O"),
        15: (37, "O3443321O"),
        16: (36, "O23443211O"),
    }
    gold_map = {
        "O": yl[0],
        "1": yl[1],
        "2": yl[2],
        "3": yl[3],
        "4": yl[4],
        "5": yl[5],
    }
    for y, (sx, pat) in left_top_rows.items():
        for i, ch in enumerate(pat):
            if ch != ".":
                put(img, sx + i, y, gold_map[ch])
    for y, (sx, pat) in right_top_rows.items():
        for i, ch in enumerate(pat):
            if ch != ".":
                put(img, sx + i, y, gold_map[ch])

    # Front spiral volutes (y=17..25), exact 10-col mirrored silhouettes
    left_scroll = [
        ".O455432O.",
        "O45421132O",
        "O441O4412O",
        "O34145O12O",
        "O23121132O",
        ".O2333322O",
        "..OO23211O",
        "....O2211O",
        ".....OOOO.",
    ]
    right_scroll = [
        ".O444332O.",
        "O43311232O",
        "O42144O12O",
        "O321O5311O",
        "O33211211O",
        "O3322221O.",
        "O32221OO..",
        "O2211O....",
        ".OOOO.....",
    ]
    for dy, row in enumerate(left_scroll):
        for i, ch in enumerate(row):
            if ch != ".":
                put(img, 2 + i, 17 + dy, gold_map[ch])
    for dy, row in enumerate(right_scroll):
        for i, ch in enumerate(row):
            if ch != ".":
                put(img, 36 + i, 17 + dy, gold_map[ch])

    return img


def stamp_brass_wheel(
    img: Image.Image,
    cx: int,
    cy: int,
    far: bool = False,
    diag_spokes: bool = False,
) -> None:
    yl = PAL["yellow"]
    if diag_spokes:
        grid = [
            "..OOOOO..",
            ".ORRRRRO.",
            "ORS...SRO",
            "OR.S.S.RO",
            "OR..C..RO",
            "OR.S.S.RO",
            "ORS...SRO",
            ".ORRRRRO.",
            "..OOOOO..",
        ]
    else:
        grid = [
            "..OOOOO..",
            ".ORRRRRO.",
            "ORR.S.RRO",
            "OR..S..RO",
            "ORSSCSSRO",
            "OR..S..RO",
            "ORR.S.RRO",
            ".ORRRRRO.",
            "..OOOOO..",
        ]

    for r_idx, row in enumerate(grid):
        for c_idx, ch in enumerate(row):
            if ch == ".":
                continue
            px_x = cx - 4 + c_idx
            px_y = cy - 4 + r_idx
            if ch == "O":
                col = yl[0]
            elif ch == "C":
                col = yl[3] if far else yl[5]
            elif ch == "S":
                col = yl[1] if far else yl[2]
            else:  # 'R' brass rim
                if far:
                    col = yl[2] if (r_idx + c_idx <= 7) else yl[1]
                else:
                    if r_idx + c_idx <= 5:
                        col = yl[5]
                    elif r_idx + c_idx <= 8:
                        col = yl[4]
                    elif r_idx + c_idx <= 11:
                        col = yl[3]
                    else:
                        col = yl[2]
            put(img, px_x, px_y, col)


def draw_silk_shoe_carriage() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    bl = PAL["blue"]
    yl = PAL["yellow"]
    cr = PAL["cream"]
    sh = PAL["asphalt"]
    ku = PAL["kuro"]

    # 1. Ground contact shadow under four wheels
    fill_ellipse(img, 22.5, 28.5, 17.5, 2.0, sh[1])
    fill_ellipse(img, 22.5, 28.5, 13.5, 1.3, sh[0])
    for wx in (10, 15, 27, 32):
        fill_rect(img, wx - 2, 28, wx + 2, 29, ku[0])

    # 2. Far-side brass wheels & far chassis leaf spring (drawn behind body for 3/4 depth)
    stamp_brass_wheel(img, 10, 22, far=True, diag_spokes=True)
    stamp_brass_wheel(img, 27, 22, far=True, diag_spokes=True)
    for x in range(10, 28):
        put(img, x, 21, yl[0])
        put(img, x, 22, yl[1])

    # 3. Far-side push-handle bar extending up-right from rear far rim
    far_bar_pts = [
        (33, 7), (34, 6), (35, 6), (36, 5), (37, 4), (38, 4), (39, 3), (40, 2), (41, 2)
    ]
    for bx, by in far_bar_pts:
        put(img, bx, by - 1, yl[0])
        put(img, bx, by, yl[2])
        put(img, bx, by + 1, yl[0])

    # 4. Royal blue silk slipper body mask (upturned curled toe at front-left, arched sole & heel)
    in_shoe = [[False] * w for _ in range(h)]

    # Hand-sculpted curled upturned toe columns (x=3..10)
    toe_cols = {
        3: [(9, 14)],
        4: [(7, 16)],
        5: [(6, 17)],
        6: [(5, 18)],
        7: [(5, 7), (11, 19)],
        8: [(6, 7), (11, 19)],
        9: [(11, 20)],
        10: [(10, 20)],
    }
    for x, spans in toe_cols.items():
        for y0, y1 in spans:
            for y in range(y0, y1 + 1):
                in_shoe[y][x] = True

    # Main slipper body columns (x=11..38): vamp -> opening -> arched sole -> court heel
    body_spans = {
        11: (10, 20),
        12: (9, 20),
        13: (9, 20),
        14: (9, 20),
        15: (9, 20),
        16: (9, 20),
        17: (9, 20),
        18: (9, 20),
        19: (8, 20),
        20: (8, 20),
        21: (7, 20),
        22: (7, 19),
        23: (6, 19),
        24: (6, 18),
        25: (6, 18),
        26: (6, 18),
        27: (6, 18),
        28: (6, 18),
        29: (6, 19),
        30: (6, 19),
        31: (6, 21),
        32: (6, 21),
        33: (6, 21),
        34: (6, 21),
        35: (6, 21),
        36: (7, 21),
        37: (8, 19),
        38: (10, 17),
    }
    for x, (y0, y1) in body_spans.items():
        for y in range(y0, y1 + 1):
            in_shoe[y][x] = True

    # Render royal blue silk body with 3/4 top vamp plane, silk luster, and brass sole/heel
    for y in range(4, 23):
        for x in range(2, 40):
            if not in_shoe[y][x]:
                continue
            is_edge = (
                not in_shoe[y - 1][x]
                or not in_shoe[y + 1][x]
                or not in_shoe[y][x - 1]
                or not in_shoe[y][x + 1]
            )

            # Find bottom-most shoe pixel in this column for sole welt & heel block
            y_bot = y
            while y_bot + 1 < h and in_shoe[y_bot + 1][x]:
                y_bot += 1

            # Sculpted brass court heel block (x=31..36, y=19..21)
            if 31 <= x <= 36 and y >= 19:
                if is_edge or y == 21 or x == 36:
                    put(img, x, y, yl[0])
                elif x == 31:
                    put(img, x, y, yl[4] if y == 19 else yl[3])
                elif x <= 34:
                    put(img, x, y, yl[3] if y == 19 else yl[2])
                else:
                    put(img, x, y, yl[1])
                continue

            # Brass sole welt following forefoot & raised instep arch (x=9..30)
            if 9 <= x <= 30 and y >= y_bot - 1:
                if y == y_bot:
                    put(img, x, y, yl[0])
                else:
                    put(img, x, y, yl[3] if x <= 21 else yl[2])
                continue

            if is_edge:
                put(img, x, y, bl[0])
                continue

            # Royal blue silk shading: upturned toe, 3/4 top vamp deck, and curved side flank
            if x <= 10:
                # Upturned curled toe shading (top-left lit curl, shaded underside)
                if y <= 8:
                    col = bl[5] if x <= 6 else bl[4]
                elif y <= 13:
                    col = bl[5] if (x <= 5 and y <= 11) else (bl[4] if x <= 7 else bl[3])
                elif y <= 16:
                    col = bl[3] if x <= 6 else bl[2]
                else:
                    col = bl[1]
            elif x <= 20:
                # Vamp 3/4 top deck (y=10..13) above front-facing side flank (y=14..18)
                if y <= 11:
                    col = bl[5] if 12 <= x <= 17 else bl[4]
                elif y <= 13:
                    col = bl[4]
                elif y <= 16:
                    col = bl[3]
                elif y == 17:
                    col = bl[2]
                else:
                    col = bl[1]
            else:
                # Side flank below opening & curved heel quarter
                if x >= 35:
                    col = bl[1] if x >= 36 or y >= 16 else bl[2]
                elif y <= 15:
                    col = bl[4] if x <= 27 else bl[3]
                elif y <= 17:
                    col = bl[3] if x <= 25 else bl[2]
                else:
                    col = bl[1]
            put(img, x, y, col)

    # Small golden court rosette / slipper buckle at throat of vamp
    put(img, 17, 10, yl[0])
    put(img, 18, 9, yl[0])
    put(img, 19, 9, yl[0])
    put(img, 18, 10, yl[5])
    put(img, 19, 10, yl[4])
    put(img, 18, 11, yl[3])
    put(img, 19, 11, yl[2])
    put(img, 18, 12, yl[0])

    # 5. Cream padded 3/4 top-down opening right below push handle (x=19..36, y=6..15)
    for y in range(5, 16):
        for x in range(19, 37):
            cy_open = 10.4 - 0.11 * (x - 28.0)
            dx = (x - 28.0) / 8.2
            dy = (y - cy_open) / 4.2
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.76:
                    # Outer border of rolled cream collar
                    if y < cy_open:
                        col = cr[0] if d2 >= 0.88 else cr[5]
                    else:
                        col = cr[1] if d2 >= 0.89 else cr[3]
                elif d2 >= 0.45:
                    # Plush rolled cream collar rim
                    if y <= cy_open - 1.2:
                        col = cr[6] if x <= 31 else cr[5]
                    elif y >= cy_open + 1.4:
                        col = cr[6] if x <= 29 else cr[5]
                    else:
                        col = cr[5] if x <= 24 else cr[4]
                else:
                    # Deep quilted cream padded interior opening
                    if x >= 31 and y <= cy_open + 0.8:
                        # Plump cream pillow tucked at heel end
                        col = cr[6] if (x + y) % 2 == 0 else cr[5]
                    elif x <= 24 or y <= cy_open - 0.8:
                        # Interior shadow cast beneath front/top collar overhang
                        col = cr[2] if x <= 23 else cr[3]
                    else:
                        # Quilted diamond tuft texture inside pram bed
                        col = cr[3] if (x + y) % 3 == 0 else cr[4]
                put(img, x, y, col)

    # 6. Near-side brass push handle & turned cream crossbar grip (3/4 top-down)
    # Ornate heel mounting bracket
    fill_rect(img, 35, 12, 37, 14, yl[0])
    put(img, 36, 13, yl[4])
    near_bar_pts = [
        (37, 12), (38, 11), (39, 10), (40, 9), (41, 8), (42, 7), (43, 6), (44, 6)
    ]
    for bx, by in near_bar_pts:
        put(img, bx, by - 1, yl[0])
        put(img, bx - 1, by, yl[0])
        put(img, bx, by, yl[4] if bx < 42 else yl[5])
        put(img, bx + 1, by, yl[2])
        put(img, bx, by + 1, yl[0])

    # Turned cream crossbar handle connecting far bar (41,2) to near bar (44,6)
    grip_pts = [(41, 2), (42, 3), (43, 4), (44, 5)]
    for gx, gy in grip_pts:
        put(img, gx, gy - 1, cr[0])
        put(img, gx - 1, gy, cr[0])
        put(img, gx + 1, gy - 1, cr[0])
        put(img, gx + 2, gy, cr[0])
        put(img, gx, gy, cr[6])
        put(img, gx + 1, gy, cr[5])
        put(img, gx, gy + 1, cr[3])
    # Brass finials on both ends of crossbar
    put(img, 40, 1, yl[0])
    put(img, 41, 1, yl[0])
    put(img, 41, 2, yl[5])
    put(img, 45, 5, yl[0])
    put(img, 45, 6, yl[4])
    put(img, 45, 7, yl[0])
    put(img, 44, 7, yl[0])

    # 7. Foreground brass C-springs, chassis tie-rod & near-side spoked brass wheels
    # Horizontal chassis bar
    for x in range(14, 34):
        put(img, x, 23, yl[0])
        put(img, x, 24, yl[3] if x < 24 else yl[2])
        put(img, x, 25, yl[0])
    # Curved C-spring struts dropping from sole & heel to near axles
    for sx, sy in ((12, 21), (13, 22), (14, 23), (18, 21), (17, 22), (30, 20), (30, 21), (31, 22), (34, 22)):
        put(img, sx, sy, yl[3])
        put(img, sx - 1, sy, yl[0])
        put(img, sx + 1, sy, yl[0])

    stamp_brass_wheel(img, 15, 25, far=False, diag_spokes=False)
    stamp_brass_wheel(img, 32, 25, far=False, diag_spokes=False)

    return img


def draw_bellows_camera() -> Image.Image:
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wd = PAL["wood"]
    mp = PAL["maple"]
    yl = PAL["yellow"]
    gl = PAL["glass"]
    ku = PAL["kuro"]
    sh = PAL["asphalt"]

    # 1. Ground contact shadow grounding the 3 splayed tripod legs
    fill_ellipse(img, 15.5, 43.2, 13.0, 2.5, sh[1])
    fill_ellipse(img, 15.5, 43.2, 8.8, 1.5, sh[0])
    fill_rect(img, 2, 44, 5, 45, ku[0])
    fill_rect(img, 26, 44, 29, 45, ku[0])
    fill_rect(img, 14, 40, 17, 41, ku[0])

    # 2. Three splayed walnut legs with brass clamps & brass ferrule tips
    # Center-rear leg (foreshortened to y=41 in 3/4 view, shaded slightly darker)
    for y in range(30, 42):
        if y == 41:
            put(img, 15, y, yl[0])
            put(img, 16, y, yl[0])
        elif y in (39, 40):
            put(img, 14, y, yl[0])
            put(img, 15, y, yl[2])
            put(img, 16, y, yl[1])
            put(img, 17, y, yl[0])
        elif y in (35, 36):
            put(img, 14, y, yl[0])
            put(img, 15, y, yl[3])
            put(img, 16, y, yl[1])
            put(img, 17, y, yl[0])
        else:
            put(img, 14, y, wd[0])
            put(img, 15, y, wd[2])
            put(img, 16, y, wd[1])
            put(img, 17, y, wd[0])

    # Left and Right front-splayed walnut legs (y=29..45)
    for y in range(29, 46):
        t = (y - 29) / 16.0
        xc_left = 10.6 - 7.6 * t
        hw = 1.65 - 0.45 * t
        lx0 = int(round(xc_left - hw))
        lx1 = int(round(xc_left + hw))

        # Left splayed leg
        if y == 45:
            for x in range(lx0, lx1 + 1):
                put(img, x, y, yl[0])
        elif y in (43, 44):
            for x in range(lx0, lx1 + 1):
                if x in (lx0, lx1):
                    put(img, x, y, yl[0])
                else:
                    put(img, x, y, yl[4] if x == lx0 + 1 else yl[2])
        elif y in (36, 37):
            for x in range(lx0, lx1 + 1):
                if x in (lx0, lx1):
                    put(img, x, y, yl[0])
                else:
                    put(img, x, y, yl[4] if x == lx0 + 1 else yl[2])
        else:
            for x in range(lx0, lx1 + 1):
                if x in (lx0, lx1):
                    put(img, x, y, wd[0])
                elif x == lx0 + 1:
                    put(img, x, y, wd[5] if y < 37 else wd[4])
                else:
                    put(img, x, y, wd[3])

        # Right splayed leg (exact mirror x' = 31 - x, top-left lit)
        rx0 = 31 - lx1
        rx1 = 31 - lx0
        if y == 45:
            for x in range(rx0, rx1 + 1):
                put(img, x, y, yl[0])
        elif y in (43, 44):
            for x in range(rx0, rx1 + 1):
                if x in (rx0, rx1):
                    put(img, x, y, yl[0])
                else:
                    put(img, x, y, yl[3] if x == rx0 + 1 else yl[1])
        elif y in (36, 37):
            for x in range(rx0, rx1 + 1):
                if x in (rx0, rx1):
                    put(img, x, y, yl[0])
                else:
                    put(img, x, y, yl[3] if x == rx0 + 1 else yl[1])
        else:
            for x in range(rx0, rx1 + 1):
                if x in (rx0, rx1):
                    put(img, x, y, wd[0])
                elif x == rx0 + 1:
                    put(img, x, y, wd[3] if y < 38 else wd[2])
                else:
                    put(img, x, y, wd[1])

    # Walnut tripod mounting crown & brass leg hinges (y=28..30)
    fill_rect(img, 9, 28, 22, 30, wd[0])
    for x in range(10, 22):
        put(img, x, 29, wd[4] if x < 16 else wd[2])
    for hx in (10, 15, 20):
        put(img, hx, 29, yl[4] if hx <= 15 else yl[3])
        put(img, hx + 1, 29, yl[2])
        put(img, hx, 30, yl[1])

    # 3. Boxy walnut rear housing (x=5..26, y=3..16) with brass corner brackets
    fill_rect(img, 5, 3, 26, 16, wd[0])
    # Top plane of boxy walnut back (y=4..8)
    for y in range(4, 9):
        for x in range(6, 26):
            if y == 4:
                col = wd[6] if x < 16 else wd[5]
            elif y < 8:
                col = wd[5] if x < 17 else wd[4]
            else:
                col = wd[3]
            put(img, x, y, col)
    # Front/side pillars of boxy walnut back visible behind bellows (y=9..15)
    for y in range(9, 16):
        for x in range(6, 26):
            if x <= 9:
                col = wd[4] if x <= 7 else wd[3]
            elif x >= 22:
                col = wd[2] if x <= 23 else wd[1]
            else:
                col = wd[1]
            put(img, x, y, col)

    # Brass corner fittings on boxy walnut back
    for bx, by, bright in ((5, 3, True), (24, 3, False), (5, 14, True), (24, 14, False)):
        fill_rect(img, bx, by, bx + 2, by + 2, yl[0])
        put(img, bx + 1, by + 1, yl[5] if bright else yl[3])
        if bright:
            put(img, bx + 2, by + 1, yl[3])
            put(img, bx + 1, by + 2, yl[3])
        else:
            put(img, bx, by + 1, yl[2])
            put(img, bx + 1, by, yl[2])

    # 4. Dark focusing cloth folded neatly over the top of the boxy back (y=2..11)
    # Upper folded layer + lower pleated hem + draped right overhang
    cloth_rows = {
        2: (8, "OOOOOOOOOOOOOOO"),
        3: (7, "O344444444333221O"),
        4: (7, "O333333322222111O"),
        5: (7, "O111111111111121OO"),
        6: (7, "O3444444333222121O"),
        7: (7, "O2222222211111121O"),
        8: (8, "OOOOOOOOOOOOOO21O"),
        9: (21, "O21O"),
        10: (21, "O11O"),
        11: (21, ".OO."),
    }
    cloth_map = {
        "O": ku[0],
        "1": ku[1],
        "2": ku[2],
        "3": ku[3],
        "4": ku[4],
    }
    for y, (sx, pat) in cloth_rows.items():
        for i, ch in enumerate(pat):
            if ch != ".":
                put(img, sx + i, y, cloth_map[ch])

    # 5. Accordion burgundy bellows between boxy back and front standard (y=9..16)
    # Alternating wide crests & pinched valleys give authentic zig-zag pleated edges
    bellows_specs = [
        # (y, x0, x1, is_crest)
        (9, 8, 23, True),
        (10, 9, 22, False),
        (11, 8, 23, True),
        (12, 9, 22, False),
        (13, 8, 23, True),
        (14, 9, 22, False),
        (15, 8, 23, True),
        (16, 9, 22, False),
    ]
    for y, x0, x1, is_crest in bellows_specs:
        put(img, x0, y, mp[0])
        put(img, x1, y, mp[0])
        for x in range(x0 + 1, x1):
            if is_crest:
                if x == x0 + 2:
                    # Sharp left accordion corner highlight
                    col = mp[5]
                elif x <= 14:
                    col = mp[4]
                elif x <= 19:
                    col = mp[3]
                elif x == x1 - 2:
                    col = mp[3]
                else:
                    col = mp[2]
            else:
                if x == x0 + 1:
                    col = mp[3]
                elif x <= 15:
                    col = mp[2]
                else:
                    col = mp[1]
            put(img, x, y, col)

    # 6. Walnut front lens standard, flatbed focusing rail & brass focus knobs (y=16..28)
    fill_rect(img, 7, 16, 24, 26, wd[0])
    # 2px top plane of front walnut lens frame
    for x in range(8, 24):
        put(img, x, 17, wd[6] if x < 16 else wd[5])
    # Front face of walnut standard around lens
    for y in range(18, 26):
        for x in range(8, 24):
            if x <= 11:
                col = wd[4]
            elif x <= 18:
                col = wd[3]
            else:
                col = wd[2]
            put(img, x, y, col)
    # Small brass upper corners on front standard
    put(img, 8, 17, yl[5])
    put(img, 9, 17, yl[3])
    put(img, 8, 18, yl[3])
    put(img, 23, 17, yl[3])
    put(img, 22, 17, yl[2])
    put(img, 23, 18, yl[2])

    # Protruding walnut flatbed rail at bottom of camera body (x=6..25, y=26..28)
    fill_rect(img, 6, 26, 25, 28, wd[0])
    for x in range(7, 25):
        put(img, x, 26, wd[5] if x < 16 else wd[4])
        put(img, x, 27, wd[3] if x < 16 else wd[2])

    # Brass focusing thumbwheels on left & right sides of rail
    fill_rect(img, 4, 25, 5, 27, yl[0])
    put(img, 4, 26, yl[5])
    put(img, 5, 26, yl[3])
    fill_rect(img, 26, 25, 27, 27, yl[0])
    put(img, 26, 26, yl[3])
    put(img, 27, 26, yl[2])

    # 7. Broad circular brass lens barrel & reflective glass optic (cx=15.5, cy=23.0)
    # Upper cylindrical barrel top visible in 3/4 view (y=17..19)
    for x in range(11, 21):
        put(img, x, 17, yl[0])
        if x in (11, 20):
            put(img, x, 18, yl[0])
        elif x <= 14:
            put(img, x, 18, yl[5])
        elif x <= 17:
            put(img, x, 18, yl[4])
        else:
            put(img, x, 18, yl[2])

    # Front circular brass bezel & deep glass lens (x=10..21, y=18..28)
    cx, cy = 15.5, 23.2
    for y in range(18, 29):
        for x in range(10, 22):
            dx = x - cx
            dy = (y - cy) * 1.06
            dist = math.hypot(dx, dy)
            if dist > 5.8:
                continue
            if dist >= 4.75:
                # Dark brass perimeter outline
                put(img, x, y, yl[0])
            elif dist >= 3.45:
                # Broad gleaming outer brass hood (top-left lit)
                ang_score = dx + dy
                if ang_score < -3.2:
                    col = yl[5]
                elif ang_score < -0.5:
                    col = yl[4]
                elif ang_score < 2.2:
                    col = yl[3]
                elif ang_score < 4.2:
                    col = yl[2]
                else:
                    col = yl[1]
                put(img, x, y, col)
            elif dist >= 2.65:
                # Recessed inner brass bezel step (inverted inner-rim lighting for depth)
                ang_score = dx + dy
                col = yl[1] if ang_score < 0.0 else yl[4]
                put(img, x, y, col)
            else:
                # Deep glass portrait lens with top-left specular & lower-right bounce
                if x in (13, 14) and y == 21:
                    col = gl[6]
                elif x == 13 and y == 22:
                    col = gl[6]
                elif x == 14 and y == 22:
                    col = gl[5]
                elif dx + dy > 1.3:
                    col = gl[4] if dx + dy > 2.2 else gl[3]
                elif dx + dy > 0.0:
                    col = gl[2]
                else:
                    col = gl[1] if dist > 1.6 else gl[0]
                put(img, x, y, col)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-court-melon-sofa", 48, 32, draw_melon_sofa()),
        ("fa-court-silk-shoe-carriage", 48, 32, draw_silk_shoe_carriage()),
        ("fa-court-bellows-camera", 32, 48, draw_bellows_camera()),
    ]

    for sprite_id, exp_w, exp_h, img in sprites:
        validate_sprite(img, exp_w, exp_h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()