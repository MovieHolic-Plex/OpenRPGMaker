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


def put(px, w: int, h: int, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def hline(px, w: int, h: int, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(px, w, h, x, y, col)


def vline(px, w: int, h: int, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        put(px, w, h, x, y, col)


def fill_rect(px, w: int, h: int, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(px, w, h, x, y, col)


def draw_moon_slice_cabinet() -> Image.Image:
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    navy = PAL["navy"]
    steel = PAL["steel"]
    coolwhite = PAL["coolwhite"]
    cream = PAL["cream"]
    ink = PAL["ink"]

    # Contact shadow under the level base
    hline(px, w, h, 4, 22, 46, ink[0])
    hline(px, w, h, 21, 24, 45, ink[0])
    put(px, w, h, 25, 45, ink[1])
    hline(px, w, h, 22, 24, 44, ink[1])
    put(px, w, h, 23, 43, ink[1])

    # Level base plinth in 3/4 view (y = 40..45, x = 3..21)
    # Small 3/4 receding right side of plinth (y = 39..43, x = 19..21)
    hline(px, w, h, 18, 20, 40, navy[0])
    hline(px, w, h, 18, 20, 41, navy[3])
    put(px, w, h, 21, 41, navy[0])

    # Top lip and front face of level base
    hline(px, w, h, 3, 20, 41, navy[0])
    hline(px, w, h, 4, 18, 42, navy[5])
    hline(px, w, h, 19, 20, 42, navy[4])
    put(px, w, h, 3, 42, navy[0])
    put(px, w, h, 21, 42, navy[0])

    for y, left_c, mid_c, right_c in ((43, navy[3], navy[2], navy[1]), (44, navy[2], navy[1], navy[1])):
        put(px, w, h, 3, y, navy[0])
        hline(px, w, h, 4, 8, y, left_c)
        hline(px, w, h, 9, 16, y, mid_c)
        hline(px, w, h, 17, 20, y, right_c)
        put(px, w, h, 21, y, navy[0])
    # Subtle silver corner inlay ticks on base front
    hline(px, w, h, 5, 6, 43, steel[4])
    hline(px, w, h, 18, 19, 43, steel[3])
    hline(px, w, h, 3, 21, 45, navy[0])

    # Front face sweeping moon-slice curve profile W_front[yf - 14] for yf in 14..41
    w_front = [
        17, 19, 21, 22, 23, 24, 25, 26, 26, 27, 27, 28, 28, 28,
        28, 28, 27, 27, 26, 26, 25, 24, 23, 22, 21, 20, 19, 17,
    ]

    # 3D extruded sweeping silver curved side/upper shoulder (depth d = 1..11)
    silver_3d = set()
    for d in range(11, 0, -1):
        for idx, wf in enumerate(w_front):
            yf = 14 + idx
            y = yf - d
            wd = max(16, wf - (d // 4))
            for x in range(15, wd + 1):
                silver_3d.add((x, y))

    for (x, y) in sorted(silver_3d):
        is_outer = (
            (x + 1, y) not in silver_3d
            or (x, y - 1) not in silver_3d
            or (y <= 3)
        )
        if is_outer:
            col = steel[0]
        else:
            if y <= 6:
                col = steel[5]
            elif y <= 11:
                col = coolwhite[5] if (y in (8, 9) and x >= 19) else steel[6]
            elif y <= 15:
                col = steel[5]
            elif y <= 19:
                col = steel[4]
            elif y <= 23:
                col = steel[3]
            else:
                col = steel[2]
        put(px, w, h, x, y, col)

    # Flat 3/4 navy top plane (x = 4..15, y = 3..14)
    hline(px, w, h, 4, 15, 3, navy[0])
    vline(px, w, h, 4, 3, 14, navy[0])
    fill_rect(px, w, h, 5, 4, 15, 13, navy[4])
    hline(px, w, h, 5, 14, 4, navy[5])
    vline(px, w, h, 5, 4, 13, navy[5])

    # Recessed top panel detail for crisp 3/4 plane readability
    fill_rect(px, w, h, 7, 6, 13, 11, navy[3])
    hline(px, w, h, 7, 13, 6, navy[2])
    vline(px, w, h, 7, 6, 11, navy[2])
    hline(px, w, h, 8, 13, 11, navy[5])
    vline(px, w, h, 13, 7, 11, navy[4])

    # Silver curved band continuing cleanly along the right edge of the top plane
    for y in range(4, 14):
        put(px, w, h, 15, y, steel[2])
        put(px, w, h, 16, y, steel[6] if y >= 7 else steel[5])
    put(px, w, h, 16, 3, steel[0])

    # Front-top edge ridge separating top plane from front face
    hline(px, w, h, 5, 15, 13, navy[5])
    hline(px, w, h, 5, 15, 14, navy[1])

    # Front cabinet carcass and sweeping silver front bezel (y = 14..41)
    for idx, wf in enumerate(w_front):
        y = 14 + idx
        put(px, w, h, 4, y, navy[0])
        if y >= 15:
            # Navy front frame
            for x in range(5, wf - 2):
                if x == 5:
                    c = navy[3] if y < 35 else navy[2]
                elif y >= 37:
                    c = navy[1]
                else:
                    c = navy[2]
                put(px, w, h, x, y, c)

        # Sweeping 3px silver curved front bezel (wf - 2 .. wf)
        inner_bezel = steel[1]
        if y <= 20:
            mid_bezel = coolwhite[5] if y in (16, 17, 18) else steel[6]
        elif y <= 28:
            mid_bezel = steel[5]
        elif y <= 35:
            mid_bezel = steel[4]
        else:
            mid_bezel = steel[3]

        # Outer edge of front bezel: bevel ridge against 3D shoulder above apex, outline below apex
        has_shoulder_right = (wf + 1, y) in silver_3d and y < 25
        outer_bezel = steel[2] if has_shoulder_right else steel[0]

        put(px, w, h, wf - 2, y, inner_bezel)
        put(px, w, h, wf - 1, y, mid_bezel)
        put(px, w, h, wf, y, outer_bezel)

    # Helper to draw each pale drawer following the rounded silver edge
    def draw_curved_drawer(y0: int, y1: int, pull_y: int, pull_x0: int) -> None:
        for y in range(y0, y1 + 1):
            wf = w_front[y - 14]
            xr = wf - 4
            xl = 7
            for x in range(xl, xr + 1):
                is_top = y == y0
                is_bot = y == y1
                is_left = x == xl
                is_right = x == xr
                if is_top or is_bot or is_left or is_right:
                    c = cream[0]
                elif y == y0 + 1 or x == xl + 1:
                    c = cream[6]
                elif x == xr - 1 or y == y1 - 1:
                    c = cream[3]
                elif x >= xr - 3 or y >= y1 - 2:
                    c = cream[4]
                else:
                    c = cream[5]
                put(px, w, h, x, y, c)
            # Subtle cabinet recess shadow immediately below drawer
            if y == y1 and y + 1 <= 40:
                wf_next = w_front[(y + 1) - 14]
                hline(px, w, h, xl, min(xr, wf_next - 3), y + 1, navy[0])

        # Silver curved drawer pull + drop shadow
        put(px, w, h, pull_x0, pull_y, steel[1])
        put(px, w, h, pull_x0 + 1, pull_y, steel[6])
        put(px, w, h, pull_x0 + 2, pull_y, coolwhite[5])
        put(px, w, h, pull_x0 + 3, pull_y, steel[3])
        hline(px, w, h, pull_x0 + 1, pull_x0 + 3, pull_y + 1, cream[2])

    # Upper and lower pale drawers following the sweeping curve
    draw_curved_drawer(17, 27, 22, 12)
    draw_curved_drawer(30, 39, 34, 11)

    return img


def draw_inkwave_rug() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    navy = PAL["navy"]
    cream = PAL["cream"]
    ink = PAL["ink"]

    # Top flat felt plane intervals of the curling wave silhouette (with deep open notch beneath tip)
    top_spans = {
        2: [(12, 19)],
        3: [(9, 22)],
        4: [(7, 25)],
        5: [(5, 27)],
        6: [(4, 28)],
        7: [(3, 29)],
        8: [(3, 29)],
        9: [(2, 17), (22, 29)],
        10: [(2, 15), (24, 29)],
        11: [(2, 13), (25, 28)],
        12: [(2, 12), (26, 27)],
        13: [(2, 11)],
        14: [(2, 11)],
        15: [(2, 11)],
        16: [(2, 12)],
        17: [(3, 13)],
        18: [(3, 15)],
        19: [(4, 18)],
        20: [(4, 22)],
        21: [(5, 26)],
        22: [(6, 27)],
        23: [(8, 26)],
        24: [(11, 23)],
    }

    # Cream wave crest intervals inlaid across the upper arch and curling tip
    cream_spans = {
        2: [(12, 19)],
        3: [(9, 22)],
        4: [(7, 25)],
        5: [(7, 27)],
        6: [(9, 12), (15, 28)],
        7: [(17, 19), (21, 29)],
        8: [(22, 29)],
        9: [(22, 29)],
        10: [(24, 29)],
        11: [(25, 28)],
        12: [(26, 27)],
    }

    top_set = set()
    for y, spans in top_spans.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                top_set.add((x, y))

    cream_top = set()
    for y, spans in cream_spans.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                if (x, y) in top_set:
                    cream_top.add((x, y))

    # Extrude 3px vertical thick-felt front face downward from every downward-facing edge
    thick = 3
    front_edge = {}  # (x, y) -> (d, is_cream)
    for x in range(w):
        for y in range(h):
            if (x, y) in top_set:
                continue
            best_d = None
            is_cr = False
            for d in range(1, thick + 1):
                if (x, y - d) in top_set:
                    best_d = d
                    is_cr = (x, y - d) in cream_top
                    break
            if best_d is not None:
                front_edge[(x, y)] = (best_d, is_cr)

    all_rug = top_set | set(front_edge.keys())

    # Soft opaque contact shadow immediately below resting front edges
    for (x, y) in front_edge:
        if (x, y + 1) not in all_rug and y + 1 < h:
            put(px, w, h, x, y + 1, ink[0])
        if (x + 1, y) not in all_rug and y >= 22 and x + 1 < w:
            put(px, w, h, x + 1, y, ink[1])

    # Render thick 3D vertical felt front face (showing felt edge thickness & fiber texture)
    for (x, y), (d, is_cr) in front_edge.items():
        is_bottom_outline = (x, y + 1) not in all_rug
        is_side_outline = (x - 1, y) not in all_rug or (x + 1, y) not in all_rug
        if is_bottom_outline or is_side_outline:
            col = cream[0] if is_cr else navy[0]
        else:
            if is_cr:
                col = cream[3] if (d == 1 and x % 2 == 0) else (cream[2] if d == 1 else cream[1])
            else:
                if d == 1:
                    col = navy[3] if (x % 3 == 0) else navy[2]
                else:
                    col = navy[2] if (x % 3 == 1) else navy[1]
        put(px, w, h, x, y, col)

    # Render flat foreshortened top felt plane (indigo body + cream crest)
    for (x, y) in top_set:
        is_cr = (x, y) in cream_top
        out_top = (x, y - 1) not in all_rug
        out_left = (x - 1, y) not in all_rug
        out_right = (x + 1, y) not in all_rug
        has_front_below = (x, y + 1) in front_edge
        out_bot = (x, y + 1) not in all_rug

        if out_top or out_left or out_right or out_bot:
            col = cream[0] if is_cr else navy[0]
        elif is_cr:
            touches_indigo = any(
                (nx, ny) in top_set and (nx, ny) not in cream_top
                for (nx, ny) in ((x - 1, y), (x + 1, y), (x, y + 1), (x, y - 1))
            )
            if has_front_below:
                col = cream[6] if x < 24 else cream[5]
            elif touches_indigo:
                col = cream[3] if x >= 20 else cream[4]
            elif y <= 4 or (x < 19 and y <= 5):
                col = cream[6]
            elif x >= 24:
                col = cream[4] if (x + y) % 3 == 0 else cream[5]
            else:
                col = cream[5]
        else:
            # Indigo felt top surface with directional top-left lighting & subtle wool grain
            if has_front_below:
                col = navy[5] if x < 16 else navy[4]
            elif x + y <= 19:
                col = navy[5] if (x <= 5 and 8 <= y <= 13) else navy[4]
            elif x + y >= 37:
                col = navy[2]
            else:
                col = navy[4] if ((x * 3 + y * 5) % 7 == 0 and x < 18) else navy[3]
        put(px, w, h, x, y, col)

    # Curved tufted wave-flow grooves across the indigo felt top surface
    upper_arc_hi = [(6, 18), (5, 16), (5, 14), (5, 12), (6, 10), (7, 8), (9, 7), (13, 6)]
    upper_arc_lo = [(7, 18), (6, 16), (6, 14), (6, 12), (7, 10), (8, 8), (10, 7), (14, 6)]
    for x, y in upper_arc_hi:
        if (x, y) in top_set and (x, y) not in cream_top:
            put(px, w, h, x, y, navy[5])
    for x, y in upper_arc_lo:
        if (x, y) in top_set and (x, y) not in cream_top:
            put(px, w, h, x, y, navy[2])

    lower_arc_hi = [(8, 20), (10, 21), (12, 21), (14, 21), (16, 21), (18, 22), (20, 22), (22, 22)]
    lower_arc_lo = [(8, 21), (10, 22), (12, 22), (14, 22), (16, 22), (18, 23), (20, 23), (22, 23)]
    for x, y in lower_arc_hi:
        if (x, y) in top_set and (x, y) not in cream_top:
            put(px, w, h, x, y, navy[4])
    for x, y in lower_arc_lo:
        if (x, y) in top_set and (x, y) not in cream_top:
            put(px, w, h, x, y, navy[2])

    return img


def draw_bottled_rainstick() -> Image.Image:
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    glass = PAL["glass"]
    blue = PAL["blue"]
    steel = PAL["steel"]
    coolwhite = PAL["coolwhite"]
    white = PAL["white"]
    cream = PAL["cream"]
    wood = PAL["wood"]
    ink = PAL["ink"]

    # Diagonal elevation: higher on the left (y_top = 1), sloping down to the right (y_top = 5)
    def y_top_at(x: int) -> int:
        if x <= 7:
            return 1
        if x <= 12:
            return 2
        if x <= 17:
            return 3
        if x <= 22:
            return 4
        return 5

    # 1. Soft opaque contact shadow on the tabletop/ground (y = 15)
    hline(px, w, h, 7, 25, 15, ink[0])
    put(px, w, h, 6, 15, ink[1])
    hline(px, w, h, 26, 28, 15, ink[1])

    # 2. Back fork prongs of the low wooden cradle peeking behind/above the cylinder
    # Left taller fork back prong
    hline(px, w, h, 9, 10, 0, wood[0])
    put(px, w, h, 8, 1, wood[0])
    put(px, w, h, 9, 1, wood[5])
    put(px, w, h, 10, 1, wood[4])
    put(px, w, h, 11, 1, wood[0])

    # Right lower fork back prong
    hline(px, w, h, 20, 21, 2, wood[0])
    put(px, w, h, 19, 3, wood[0])
    put(px, w, h, 20, 3, wood[5])
    put(px, w, h, 21, 3, wood[4])
    put(px, w, h, 22, 3, wood[0])

    # 3. Low wooden cradle base rail (3/4 visible top surface at y=12, front face y=13, outline y=14)
    hline(px, w, h, 11, 18, 11, wood[0])
    put(px, w, h, 6, 12, wood[0])
    hline(px, w, h, 7, 15, 12, wood[6])
    hline(px, w, h, 16, 23, 12, wood[5])
    put(px, w, h, 24, 12, wood[0])

    put(px, w, h, 6, 13, wood[0])
    hline(px, w, h, 7, 14, 13, wood[3])
    hline(px, w, h, 15, 23, 13, wood[2])
    put(px, w, h, 24, 13, wood[0])

    hline(px, w, h, 6, 24, 14, wood[0])

    # Left taller fork vertical stem supporting the elevated left end
    vline(px, w, h, 7, 9, 11, wood[0])
    vline(px, w, h, 8, 9, 12, wood[5])
    vline(px, w, h, 9, 9, 12, wood[4])
    vline(px, w, h, 10, 10, 12, wood[3])
    vline(px, w, h, 11, 10, 11, wood[0])

    # 4. Wide blue glass cylinder body (x = 7..24, 8px tall cross-section)
    for x in range(7, 25):
        yt = y_top_at(x)
        put(px, w, h, x, yt + 0, glass[0])
        put(px, w, h, x, yt + 1, glass[4] if x < 21 else blue[4])
        put(px, w, h, x, yt + 2, glass[6] if x not in (7, 24) else glass[5])
        put(px, w, h, x, yt + 3, blue[4])
        put(px, w, h, x, yt + 4, blue[3])
        put(px, w, h, x, yt + 5, blue[2])
        put(px, w, h, x, yt + 6, glass[2] if x >= 15 else blue[1])
        put(px, w, h, x, yt + 7, glass[0])
        if 9 <= x <= 14:
            put(px, w, h, x, yt + 6, glass[3])

    # Internal rainstick baffle pins & stray cascading beads in upper-left glass chamber
    put(px, w, h, 9, 5, glass[5])
    put(px, w, h, 10, 6, glass[4])
    put(px, w, h, 12, 5, glass[5])
    put(px, w, h, 13, 6, glass[4])
    put(px, w, h, 11, 7, white[6])
    put(px, w, h, 12, 7, cream[4])
    put(px, w, h, 14, 8, cream[6])

    # 5. Lustrous pearl beads pooled by gravity at the lower right end (x = 15..24)
    pearls = [
        # Shallow leading edge of pool (x = 15..18)
        (15, 8, white[6]), (15, 9, cream[4]),
        (16, 8, cream[5]), (16, 9, coolwhite[2]),
        (17, 7, white[6]), (17, 8, cream[5]), (17, 9, white[3]),
        (18, 8, white[6]), (18, 9, cream[5]), (18, 10, coolwhite[2]),
        # Mid pool (x = 19..21)
        (19, 7, cream[6]), (19, 8, cream[4]), (19, 9, white[6]), (19, 10, cream[4]),
        (20, 7, white[4]), (20, 8, white[6]), (20, 9, cream[5]), (20, 10, coolwhite[2]),
        (21, 7, white[6]), (21, 8, cream[5]), (21, 9, coolwhite[2]), (21, 10, white[5]),
        # Deepest pool resting against lower silver cap (x = 22..24)
        (22, 7, cream[5]), (22, 8, white[6]), (22, 9, cream[5]), (22, 10, cream[4]), (22, 11, coolwhite[2]),
        (23, 7, white[6]), (23, 8, cream[4]), (23, 9, white[6]), (23, 10, cream[5]), (23, 11, white[3]),
        (24, 7, cream[5]), (24, 8, coolwhite[3]), (24, 9, cream[5]), (24, 10, white[4]), (24, 11, coolwhite[2]),
    ]
    for bx, by, bcol in pearls:
        put(px, w, h, bx, by, bcol)

    # Restore continuous front-top glass specular streak skimming over the pooled pearls
    for x in range(8, 24):
        yt = y_top_at(x)
        if x != 18:
            put(px, w, h, x, yt + 2, glass[6])

    # Glass depth shadow right beside both silver collars
    for dy in (1, 3, 4, 5, 6):
        put(px, w, h, 7, 1 + dy, glass[2] if dy <= 3 else glass[1])

    # 6. Silver caps at both ends (upper-left x = 2..6, lower-right x = 25..29)
    # Upper-left silver cap (y = 1..8)
    vline(px, w, h, 2, 2, 7, steel[0])
    hline(px, w, h, 3, 6, 1, steel[0])
    hline(px, w, h, 3, 6, 8, steel[0])
    cap_shades_left = [steel[5], steel[6], steel[4], steel[3], steel[2], steel[1]]
    collar_shades = [steel[6], coolwhite[5], steel[5], steel[4], steel[2], steel[1]]
    for i in range(6):
        hline(px, w, h, 3, 5, 2 + i, cap_shades_left[i])
        put(px, w, h, 6, 2 + i, collar_shades[i])
    put(px, w, h, 3, 2, steel[4])
    put(px, w, h, 3, 7, steel[1])

    # Lower-right silver cap with 3/4 elliptical end face (x = 25..29, y = 5..12)
    hline(px, w, h, 25, 28, 5, steel[0])
    hline(px, w, h, 25, 28, 12, steel[0])
    for i in range(6):
        put(px, w, h, 25, 6 + i, collar_shades[i])
        hline(px, w, h, 26, 27, 6 + i, cap_shades_left[i])
    # 3/4 visible end-cap bevel & rounded outline at x = 28..29
    put(px, w, h, 28, 6, steel[3])
    put(px, w, h, 28, 7, steel[5])
    put(px, w, h, 28, 8, steel[4])
    put(px, w, h, 28, 9, steel[3])
    put(px, w, h, 28, 10, steel[2])
    put(px, w, h, 28, 11, steel[1])
    vline(px, w, h, 29, 6, 11, steel[0])

    # 7. Front prongs of the low wooden U/Y-forked cradle wrapping over lower glass edge
    # Left front fork saddle (x = 7..11, y = 6..9)
    put(px, w, h, 8, 6, wood[0])
    put(px, w, h, 7, 7, wood[0])
    put(px, w, h, 7, 8, wood[0])
    put(px, w, h, 8, 7, wood[6])
    put(px, w, h, 8, 8, wood[5])
    put(px, w, h, 9, 7, wood[0])
    put(px, w, h, 9, 8, wood[0])
    put(px, w, h, 9, 9, wood[4])
    put(px, w, h, 10, 7, wood[0])
    put(px, w, h, 10, 8, wood[5])
    put(px, w, h, 10, 9, wood[4])
    put(px, w, h, 11, 8, wood[0])
    put(px, w, h, 11, 9, wood[0])

    # Right front fork saddle (x = 18..22, y = 9..12)
    put(px, w, h, 19, 9, wood[0])
    put(px, w, h, 18, 10, wood[0])
    put(px, w, h, 18, 11, wood[0])
    put(px, w, h, 19, 10, wood[5])
    put(px, w, h, 19, 11, wood[4])
    put(px, w, h, 20, 10, wood[0])
    put(px, w, h, 20, 11, wood[3])
    put(px, w, h, 21, 9, wood[0])
    put(px, w, h, 21, 10, wood[4])
    put(px, w, h, 21, 11, wood[3])
    put(px, w, h, 22, 10, wood[0])
    put(px, w, h, 22, 11, wood[0])

    return img


def validate_image(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-moon-slice-cabinet", (32, 48), draw_moon_slice_cabinet()),
        ("fa-inkwave-rug", (32, 32), draw_inkwave_rug()),
        ("fa-bottled-rainstick", (32, 16), draw_bottled_rainstick()),
    ]

    for sprite_id, size, img in sprites:
        validate_image(img, size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()