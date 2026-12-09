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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_brass_parrot_statue() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    B = PAL["yellow"]
    W = PAL["wood"]
    SH = PAL["ink"][0]

    # Soft opaque contact shadow under the square teak plinth (bottom-right offset)
    hline(img, 26, 26, 27, SH)
    hline(img, 26, 27, 28, SH)
    hline(img, 26, 27, 29, SH)
    hline(img, 6, 27, 30, SH)
    hline(img, 8, 25, 31, SH)

    # Square teak plinth in strict 3/4 top-down view:
    # Top plane: y=20..24 (5px), Front face + stepped base molding: y=25..30 (6px)
    hline(img, 7, 24, 20, W[0])

    # Top plane rows y=21..24
    put(img, 6, 21, W[0])
    hline(img, 7, 19, 21, W[6])
    hline(img, 20, 24, 21, W[5])
    put(img, 25, 21, W[0])

    for y in (22, 23):
        put(img, 6, y, W[0])
        put(img, 7, y, W[6])
        hline(img, 8, 21, y, W[5])
        hline(img, 22, 24, y, W[4])
        put(img, 25, y, W[0])

    # Subtle teak grain and cast shadow from parrot on top plane
    for gx in (9, 10, 18, 19):
        put(img, gx, 22, W[4])
    for gx in (8, 14, 15, 22):
        put(img, gx, 23, W[4])
    hline(img, 11, 20, 22, W[2])
    hline(img, 12, 18, 23, W[3])
    hline(img, 19, 21, 23, W[2])

    # Front top bevel edge catching top-left light
    put(img, 6, 24, W[0])
    hline(img, 7, 17, 24, W[6])
    hline(img, 18, 22, 24, W[5])
    hline(img, 23, 24, 24, W[3])
    put(img, 25, 24, W[0])

    # Front face of teak plinth (y=25..29)
    # y=25: undercut shadow beneath top molding
    put(img, 6, 25, W[0])
    hline(img, 7, 17, 25, W[2])
    hline(img, 18, 24, 25, W[1])
    put(img, 25, 25, W[0])

    # y=26..27: main teak front panel with wood grain & small brass plaque
    for y in (26, 27):
        put(img, 6, y, W[0])
        put(img, 7, y, W[4])
        hline(img, 8, 18, y, W[3])
        hline(img, 19, 23, y, W[2])
        put(img, 24, y, W[1])
        put(img, 25, y, W[0])
    put(img, 9, 26, W[4])
    put(img, 10, 26, W[4])
    put(img, 20, 27, W[1])
    put(img, 21, 27, W[1])

    # Small inset brass nameplate on front of teak plinth
    put(img, 13, 26, B[0])
    put(img, 14, 26, B[5])
    hline(img, 15, 16, 26, B[4])
    put(img, 17, 26, B[3])
    put(img, 18, 26, B[0])
    hline(img, 13, 18, 27, B[0])
    hline(img, 14, 17, 27, B[2])

    # y=28..29: stepped wider base molding foot (x=5..26) + y=30 plinth bottom outline
    put(img, 5, 28, W[0])
    hline(img, 6, 16, 28, W[5])
    hline(img, 17, 22, 28, W[3])
    hline(img, 23, 25, 28, W[2])
    put(img, 26, 28, W[0])

    put(img, 5, 29, W[0])
    hline(img, 6, 15, 29, W[3])
    hline(img, 16, 22, 29, W[2])
    hline(img, 23, 25, 29, W[1])
    put(img, 26, 29, W[0])

    draw.line([(6, 30), (25, 30)], fill=W[0])

    # Solid brass parrot rows (head & hooked beak in profile on left, stepped tail meeting plinth on right)
    # Encoded string map: '.' = skip, '0'..'5' = PAL["yellow"][0..5]
    parrot_rows = {
        1:  (11, "00000"),
        2:  (10, "0555440"),
        3:  (7,  "00045554320"),
        4:  (6,  "055345043320"),
        5:  (5,  "0544245333320"),
        6:  (5,  "0430024443210"),
        7:  (5,  "030.021443210"),
        8:  (6,  "0...044433440"),
        9:  (9,  "05544255430"),
        10: (9,  "055441454320"),
        11: (9,  "045431443420"),
        12: (9,  "0443312331310"),
        13: (10, "043321443210"),
        14: (10, "033321233210"),
        15: (11, "033221332210"),
        16: (11, "0233212133210"),
        17: (12, "032302343210"),
        18: (12, "03130.0343210"),
        19: (10, "0452430.0314320"),
        20: (10, "0343320..031420"),
        21: (10, "0443210...034310"),
        22: (11, "00000.....034320"),
        23: (22, "0320"),
        24: (23, "00"),
    }

    for y, (x_start, pattern) in parrot_rows.items():
        for dx, ch in enumerate(pattern):
            if ch != ".":
                put(img, x_start + dx, y, B[int(ch)])

    return img


def draw_galley_breadfruit() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    L = PAL["green"]
    F = PAL["foliage"]
    C = PAL["cream"]
    W = PAL["wood"]
    SH = PAL["ink"][0]

    # Contact shadow along bottom
    hline(img, 3, 28, 14, SH)
    hline(img, 8, 26, 15, SH)

    # Deeply lobed breadfruit leaf fanning underneath (3 deep left lobes, 2 top lobes, 2 right lobes)
    leaf_rows = {
        0:  (13, "000"),
        1:  (3,  "000.......03330...000"),
        2:  (2,  "033300....03420..03330"),
        3:  (2,  "0344330....2220..02220....000"),
        4:  (3,  "00342...................23330"),
        5:  (5,  "022....................3440"),
        6:  (1,  "000033.....................2200"),
        7:  (1,  "033332"),
        8:  (1,  "034443....................0"),
        9:  (1,  "000221....................200"),
        10: (5,  "01....................2220"),
        11: (2,  "00022....................2310"),
        12: (1,  "022231....................110"),
        13: (2,  "011111...................00"),
        14: (3,  "0000"),
    }
    for y, (x_start, pattern) in leaf_rows.items():
        for dx, ch in enumerate(pattern):
            if ch != ".":
                put(img, x_start + dx, y, L[int(ch)])

    # Fruit 1: Whole large green breadfruit (x=6..17, y=2..13)
    whole_spans = {
        2:  (9, 14),
        3:  (7, 15),
        4:  (6, 16),
        5:  (6, 17),
        6:  (6, 17),
        7:  (6, 17),
        8:  (6, 17),
        9:  (6, 17),
        10: (6, 17),
        11: (6, 16),
        12: (7, 15),
        13: (9, 14),
    }
    whole_mask = set()
    for y, (x0, x1) in whole_spans.items():
        for x in range(x0, x1 + 1):
            whole_mask.add((x, y))

    for (x, y) in whole_mask:
        is_edge = any((x + dx, y + dy) not in whole_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put(img, x, y, F[0])
        else:
            d = math.hypot((x - 9.4) * 0.88, (y - 4.8) * 1.12)
            if d < 2.2:
                idx = 6
            elif d < 4.4:
                idx = 5
            elif d < 6.3:
                idx = 4
            elif d < 7.8:
                idx = 3
            else:
                idx = 2

            # Characteristic bumpy hexagonal areole dimples on breadfruit skin
            near_border = any((x + dx, y + dy) not in whole_mask for dx in (-1, 0, 1) for dy in (-1, 0, 1))
            if not near_border and (x + y) % 2 == 1 and x % 2 == 1:
                idx = max(1, idx - 2)
            elif not near_border and (x + y) % 2 == 0 and y % 2 == 1 and idx >= 4:
                idx = idx - 1
            put(img, x, y, F[idx])

    # Curved woody peduncle stem attached to whole breadfruit at upper-left
    stem_pixels = [
        (5, 2, W[0]), (6, 2, W[0]),
        (4, 3, W[0]), (5, 3, W[5]), (6, 3, W[5]), (7, 3, W[0]),
        (4, 4, W[0]), (5, 4, W[2]), (6, 4, W[4]), (7, 4, W[3]), (8, 4, F[1]),
        (5, 5, W[0]), (6, 5, W[0]), (7, 5, F[2]),
    ]
    for sx, sy, col in stem_pixels:
        put(img, sx, sy, col)

    # Fruit 2: Second large green breadfruit cut into a thick wedge with cream flesh facing forward
    # Green bumpy top dome (y=3..6) + right curved rind (x=25..27) + two-plane cream wedge face (x=14..25, y=6..12)
    wedge_spans = {
        3:  (18, 24),
        4:  (16, 26),
        5:  (15, 27),
        6:  (14, 27),
        7:  (14, 27),
        8:  (14, 27),
        9:  (14, 27),
        10: (14, 27),
        11: (14, 27),
        12: (14, 27),
        13: (15, 26),
        14: (17, 24),
    }
    wedge_mask = set()
    for y, (x0, x1) in wedge_spans.items():
        for x in range(x0, x1 + 1):
            wedge_mask.add((x, y))

    # Define forward-facing cream flesh wedge interior & its own dark-cream left cut outline
    flesh_rows = {
        6:  (16, "4566554"),
        7:  (15, "666665554"),
        8:  (15, "666655544"),
        9:  (15, "5553232344"),
        10: (15, "4443323433"),
        11: (15, "4444433333"),
        12: (16, "33433322"),
    }

    for (x, y) in wedge_mask:
        is_edge = any((x + dx, y + dy) not in wedge_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            # Left cut-flesh edge uses cream[0], outer green rind edge uses foliage[0]
            if x == 14 and 7 <= y <= 11:
                put(img, x, y, C[0])
            elif (x, y) in ((15, 6), (14, 6), (14, 12), (15, 13)) and x <= 15 and 6 <= y <= 12:
                put(img, x, y, C[0])
            else:
                put(img, x, y, F[0])
        else:
            # Green bumpy rind on top plane (y=4..5), right dome (x>=25), and bottom cradle (y=13)
            d = math.hypot((x - 19.5) * 0.85, (y - 4.8) * 1.15)
            if y == 13:
                idx = 2 if x <= 20 else 1
            elif d < 2.2:
                idx = 6
            elif d < 4.8:
                idx = 5
            elif d < 7.0:
                idx = 4
            elif d < 8.8:
                idx = 3
            else:
                idx = 2

            if y <= 11 and (x + y) % 2 == 0 and x % 2 == 0 and y >= 4:
                idx = max(1, idx - 2)
            put(img, x, y, F[idx])

    # Paint the two-faceted forward-facing cream flesh wedge & central spongy core
    for y, (x_start, pattern) in flesh_rows.items():
        for dx, ch in enumerate(pattern):
            put(img, x_start + dx, y, C[int(ch)])

    return img


def draw_palm_fibre_deck_mat() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    M = PAL["cedar"]
    SH = PAL["ink"][0]

    # Top plane mask of the anchor-shaped palm-fibre mat (foreshortened 3/4 view):
    # - Woven ring at top (y=1..10, inner hole at x=12..19, y=4..8)
    # - Woven crossbar stock (y=11..12, x=8..23) and central shank (x=13..18, y=10..21)
    # - Curved bottom crown & two broad upturned flukes (y=16..26, x=2..29)
    top_rows = {
        1:  [(13, 18)],
        2:  [(11, 20)],
        3:  [(10, 21)],
        4:  [(9, 12), (19, 22)],
        5:  [(9, 11), (20, 22)],
        6:  [(9, 11), (20, 22)],
        7:  [(9, 11), (20, 22)],
        8:  [(9, 12), (19, 22)],
        9:  [(10, 21)],
        10: [(12, 19)],
        11: [(8, 23)],
        12: [(8, 23)],
        13: [(13, 18)],
        14: [(13, 18)],
        15: [(13, 18)],
        16: [(4, 5), (13, 18), (26, 27)],
        17: [(3, 7), (13, 18), (24, 28)],
        18: [(2, 8), (13, 18), (23, 29)],
        19: [(2, 9), (13, 18), (22, 29)],
        20: [(2, 10), (13, 18), (21, 29)],
        21: [(4, 10), (13, 18), (21, 27)],
        22: [(5, 26)],
        23: [(6, 25)],
        24: [(8, 23)],
        25: [(10, 21)],
        26: [(13, 18)],
    }

    top_mask = set()
    for y, spans in top_rows.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                top_mask.add((x, y))

    # Extrude 3px straight downward in 3/4 view to form the thick vertical coir front face
    front_depth = {}
    for (x, y) in top_mask:
        for dy in (1, 2, 3):
            ny = y + dy
            if ny < 32 and (x, ny) not in top_mask:
                if (x, ny) not in front_depth or dy < front_depth[(x, ny)]:
                    front_depth[(x, ny)] = dy

    occupied = top_mask | set(front_depth.keys())

    # Soft opaque contact shadow on deck beneath bottom-facing walls
    for (x, y), dy in front_depth.items():
        if dy == 3 and y >= 15:
            for sx, sy in ((x, y + 1), (x + 1, y + 1)):
                if 0 <= sx < 32 and 0 <= sy < 32 and (sx, sy) not in occupied:
                    put(img, sx, sy, SH)

    # Render vertical front thickness face (tufted palm fibres + darkest ramp outline)
    for (x, y), dy in front_depth.items():
        is_outer_edge = any((x + dx, y + oy) not in occupied for dx, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outer_edge or dy == 3:
            put(img, x, y, M[0])
        else:
            # Ambient shadow where front face tucks directly into shank or lower mat
            tucked = (x + 1, y) in top_mask or (x - 1, y) in top_mask or (x, y + 1) in top_mask
            in_ring_hole = y <= 7
            if tucked or in_ring_hole:
                col = M[2] if (x % 2 == 0 and dy == 1 and x < 16) else M[1]
            elif x < 16:
                if dy == 1:
                    col = M[3] if x % 2 == 0 else M[2]
                else:
                    col = M[2] if x % 2 == 0 else M[1]
            else:
                if dy == 1:
                    col = M[2] if x % 2 == 0 else M[1]
                else:
                    col = M[1]
            put(img, x, y, col)

    # Render woven top plane of the thick tan palm-fibre mat
    for (x, y) in top_mask:
        is_outer_edge = any((x + dx, y + dy) not in occupied for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outer_edge:
            put(img, x, y, M[0])
            continue

        # Check if pixel sits on the 1px braided perimeter rim of the top plane
        near_top_or_left = ((x - 1, y) not in top_mask) or ((x, y - 1) not in top_mask)
        near_bot_or_right = ((x + 1, y) not in top_mask) or ((x, y + 1) not in top_mask)

        if near_top_or_left:
            # Sun-lit top-left braided coir border cord
            if x + y < 34:
                col = M[6] if (x + y) % 2 == 0 else M[5]
            else:
                col = M[5] if (x + y) % 2 == 0 else M[4]
        elif near_bot_or_right:
            # Front lip / right braided rim above the vertical front thickness wall
            if x < 16:
                col = M[5] if (x + y) % 2 == 0 else M[4]
            else:
                col = M[4] if (x + y) % 2 == 0 else M[3]
        else:
            # Interior coarse herringbone / twill palm-fibre weave
            weave = (x * 2 + y) % 4
            if y in (10, 12) and 13 <= x <= 18:
                # Subtle structural binding groove below ring & across stock
                col = M[3] if x < 16 else M[2]
            elif x + y < 30:
                if weave == 0:
                    col = M[5]
                elif weave in (1, 2):
                    col = M[4]
                else:
                    col = M[3]
            else:
                if weave == 0:
                    col = M[4]
                elif weave in (1, 2):
                    col = M[3]
                else:
                    col = M[2]

        put(img, x, y, col)

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python generate_sprites.py <output_dir>")
    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-brass-parrot-statue", (32, 32), draw_brass_parrot_statue()),
        ("fa-galley-breadfruit", (32, 16), draw_galley_breadfruit()),
        ("fa-palm-fibre-deck-mat", (32, 32), draw_palm_fibre_deck_mat()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()