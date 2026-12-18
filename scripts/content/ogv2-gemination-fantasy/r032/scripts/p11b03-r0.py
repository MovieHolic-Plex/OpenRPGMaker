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
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def put(px, w: int, h: int, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def hspan(px, w: int, h: int, y: int, x0: int, x1: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(px, w, h, x, y, color)


def is_boundary_4(mask: set[tuple[int, int]], x: int, y: int, solid_neighbors: set[tuple[int, int]] | None = None) -> bool:
    ref = solid_neighbors if solid_neighbors is not None else mask
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in ref:
            return True
    return False


def draw_flame_sculpture() -> Image.Image:
    """
    fa-temple-flame-sculpture (32x48):
    Gilded statue of a single tall teardrop flame with tight curling tips rising
    to a point (orange & gold), mounted on a 3/4 top-down carved stone pedestal.
    """
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    st = PAL["stone"]
    yl = PAL["yellow"]
    og = PAL["orange"]
    asp = PAL["asphalt"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow beneath the stone plinth (biased bottom-right)
    draw.rectangle([9, 46, 24, 46], fill=asp[0])
    hspan(px, w, h, 46, 6, 8, pav[0])
    hspan(px, w, h, 46, 25, 27, pav[0])
    hspan(px, w, h, 45, 5, 5, pav[0])
    hspan(px, w, h, 45, 26, 26, asp[0])
    hspan(px, w, h, 45, 27, 28, pav[0])
    hspan(px, w, h, 44, 27, 28, pav[0])

    # 2. Stone pedestal masks (lower plinth + upper pedestal block with visible 3/4 top deck)
    lower_spans = {
        39: (6, 25),
        40: (5, 26),
        41: (4, 27),
        42: (4, 27),
        43: (4, 27),
        44: (5, 26),
        45: (6, 25),
    }
    upper_spans = {
        28: (9, 22),
        29: (7, 24),
        30: (6, 25),
        31: (6, 25),
        32: (6, 25),
        33: (6, 25),
        34: (6, 25),
        35: (6, 25),
        36: (6, 25),
        37: (6, 25),
        38: (6, 25),
        39: (7, 24),
    }

    pedestal_mask: set[tuple[int, int]] = set()
    for y, (x0, x1) in lower_spans.items():
        for x in range(x0, x1 + 1):
            pedestal_mask.add((x, y))
    for y, (x0, x1) in upper_spans.items():
        for x in range(x0, x1 + 1):
            pedestal_mask.add((x, y))

    # Paint lower plinth interior (y = 40..44)
    for y in range(40, 45):
        x0, x1 = lower_spans[y]
        for x in range(x0, x1 + 1):
            if y == 40:
                # Exposed stepped ledge top plane
                if x <= 9:
                    c = st[6]
                elif x <= 19:
                    c = st[5]
                elif x <= 22:
                    c = st[4]
                else:
                    c = st[3]
            else:
                # Chamfered left facet, front masonry face, chamfered right facet
                if x <= 7:
                    c = st[5] if y <= 42 else st[4]
                elif x == 8:
                    c = st[6] if y == 41 else (st[5] if y <= 43 else st[4])
                elif x <= 22:
                    if y == 41:
                        c = st[4] if x <= 18 else st[3]
                    elif y == 44:
                        c = st[2]
                    else:
                        c = st[3] if x <= 19 else st[2]
                        if x in (13, 18):
                            c = st[2]
                        elif x in (14, 19) and y == 42:
                            c = st[4]
                elif x == 23:
                    c = st[2] if y <= 43 else st[1]
                else:
                    c = st[2] if y == 41 else st[1]
            put(px, w, h, x, y, c)

    # Paint upper pedestal top plane (y = 28..33) & front/side faces (y = 34..39)
    for y, (x0, x1) in upper_spans.items():
        for x in range(x0, x1 + 1):
            if y <= 32:
                # 3/4 top surface of stone pedestal with cast shadow to the right of flame
                if x <= 13:
                    c = st[6] if (x + y) <= 43 else st[5]
                elif x <= 18:
                    c = st[5] if y <= 30 else st[4]
                else:
                    # Cast shadow from the flame base on right/back-right deck
                    if 30 <= y <= 32 and 19 <= x <= 23:
                        c = st[2]
                    else:
                        c = st[3]
            elif y == 33:
                # Crisp front bevel lip of the pedestal top plane
                if x <= 13:
                    c = st[6]
                elif x <= 18:
                    c = st[5]
                elif x <= 21:
                    c = st[4]
                else:
                    c = st[3]
            elif y == 39:
                # Base joint crease sitting on lower plinth step
                c = st[1] if x <= 20 else st[0]
            else:
                # Upper block left chamfer, front carved relief panel, right chamfer
                if x <= 8:
                    c = st[5] if y <= 36 else st[4]
                elif x == 9:
                    c = st[5] if y <= 37 else st[4]
                elif 10 <= x <= 21:
                    if y == 34:
                        c = st[4] if x <= 17 else st[3]
                    elif 11 <= x <= 20 and 35 <= y <= 38:
                        # Recessed carved temple tablet
                        if y == 35 or x == 11:
                            c = st[2]
                        elif y == 38 or x == 20:
                            c = st[4] if x <= 18 else st[3]
                        else:
                            c = st[3]
                    else:
                        c = st[4] if x == 10 else st[3]
                elif x == 22:
                    c = st[2]
                else:
                    c = st[2] if y == 34 else st[1]
            put(px, w, h, x, y, c)

    # Small gilded sun-boss emblem inside the pedestal's front carved panel
    put(px, w, h, 15, 36, yl[4])
    put(px, w, h, 16, 36, yl[3])
    put(px, w, h, 15, 37, yl[3])
    put(px, w, h, 16, 37, yl[1])

    # Outline stone pedestal outer silhouette in stone[0]
    for (x, y) in pedestal_mask:
        if is_boundary_4(pedestal_mask, x, y):
            put(px, w, h, x, y, st[0])

    # 3. Gilded lotus / torus collar mount on the pedestal top deck (y = 29..32)
    collar_spans = {
        29: (11, 20),
        30: (10, 21),
        31: (10, 21),
        32: (11, 20),
    }
    collar_mask: set[tuple[int, int]] = set()
    for y, (x0, x1) in collar_spans.items():
        for x in range(x0, x1 + 1):
            collar_mask.add((x, y))

    # 4. Single tall gilded teardrop flame statue with tight curling tips (y = 2..29)
    flame_row_segments: dict[int, list[tuple[int, int]]] = {
        2: [(16, 16)],
        3: [(15, 17)],
        4: [(14, 18)],
        5: [(13, 18)],
        6: [(12, 19)],
        7: [(11, 19)],
        8: [(11, 20)],
        9: [(10, 20)],
        10: [(10, 20), (23, 23)],
        11: [(9, 20), (22, 24)],
        12: [(9, 24)],
        13: [(8, 24)],
        14: [(8, 23)],
        15: [(5, 5), (8, 22)],
        16: [(4, 6), (8, 23)],
        17: [(4, 23)],
        18: [(5, 24)],
        19: [(5, 24)],
        20: [(6, 24)],
        21: [(6, 24)],
        22: [(6, 24)],
        23: [(7, 24)],
        24: [(7, 23)],
        25: [(8, 23)],
        26: [(9, 22)],
        27: [(10, 21)],
        28: [(11, 20)],
        29: [(12, 19)],
    }

    flame_mask: set[tuple[int, int]] = set()
    for y, segs in flame_row_segments.items():
        for x0, x1 in segs:
            for x in range(x0, x1 + 1):
                flame_mask.add((x, y))

    gilded_mask = flame_mask | collar_mask

    # Shade gilded collar mount (3/4 oval lotus torus)
    for (x, y) in collar_mask:
        if y == 32:
            c = yl[0] if x <= 15 else og[0]
        elif x == 10:
            c = yl[0]
        elif x == 21:
            c = og[0]
        elif y == 30:
            row_map = {
                11: yl[4], 12: yl[5], 13: yl[5], 14: yl[3], 15: yl[4],
                16: yl[4], 17: yl[2], 18: yl[3], 19: og[3], 20: og[2],
            }
            c = row_map.get(x, yl[3])
        elif y == 31:
            row_map = {
                11: yl[3], 12: yl[4], 13: yl[3], 14: yl[2], 15: yl[3],
                16: og[4], 17: og[2], 18: og[3], 19: og[2], 20: og[1],
            }
            c = row_map.get(x, og[3])
        else:
            c = yl[2] if x <= 15 else og[2]
        put(px, w, h, x, y, c)

    # Shade single tall teardrop flame interior (orange & gold sculpted 3D volume)
    for y, segs in flame_row_segments.items():
        row_xs = [x for x0, x1 in segs for x in range(x0, x1 + 1)]
        xmin, xmax = min(row_xs), max(row_xs)
        span = max(1, xmax - xmin)

        # S-curved sculpted inner teardrop core centerline and radius
        core_cx = 15.3 + 1.3 * math.sin((y - 18.0) * 0.26)
        if 9 <= y <= 28:
            t_core = (y - 9.0) / 19.0
            core_r = 1.1 + 3.4 * math.sin(math.pi * (t_core ** 0.85))
        else:
            core_r = 0.0

        for x in row_xs:
            u = (x - xmin) / span

            # Base outer teardrop lighting (top-left bright gold -> mid orange-gold -> right deep orange)
            if y <= 8:
                if u < 0.36:
                    c = yl[5]
                elif u < 0.62:
                    c = yl[4]
                elif u < 0.82:
                    c = og[4]
                else:
                    c = og[3]
            else:
                if u < 0.16:
                    c = yl[5] if y <= 23 else yl[4]
                elif u < 0.32:
                    c = yl[4] if y <= 24 else yl[3]
                elif u < 0.54:
                    c = yl[3] if y <= 18 else og[4]
                elif u < 0.74:
                    c = og[3]
                elif u < 0.88:
                    c = og[2]
                else:
                    c = og[1]

            # Highlight upward-facing shoulders of the two tight side curls
            if 11 <= y <= 13 and 22 <= x <= 23:
                c = yl[4] if x == 22 or y == 11 else og[4]
            if 16 <= y <= 18 and 5 <= x <= 6:
                c = yl[5] if y <= 17 else yl[4]

            # Sculpted S-curve relief groove and glowing golden inner flame core
            if core_r > 0.5:
                dx_core = x - core_cx
                # Carved trough between left ribbon and inner core
                if -core_r - 1.3 <= dx_core < -core_r and y >= 14:
                    c = og[3] if y <= 22 else og[2]
                # Raised inner teardrop core
                elif -core_r <= dx_core <= core_r:
                    cu = (dx_core + core_r) / max(0.1, 2.0 * core_r)
                    if cu < 0.34:
                        c = yl[5] if y <= 24 else yl[4]
                    elif cu < 0.62:
                        c = yl[4] if y <= 20 else og[5]
                    elif cu < 0.84:
                        c = og[4]
                    else:
                        c = og[3]
                # Deep relief shadow crease immediately right/below inner core
                elif core_r < dx_core <= core_r + 1.35:
                    c = og[2] if y <= 21 else og[1]

            # Under-belly shadow crease where teardrop meets golden lotus collar
            if y == 29:
                c = yl[1] if x <= 15 else og[1]
            elif y == 28 and (x <= 12 or x >= 19):
                c = yl[2] if x <= 12 else og[1]

            put(px, w, h, x, y, c)

    # Outline gilded flame silhouette in yellow[0] (top-left) and orange[0] (right/bottom)
    for (x, y) in flame_mask:
        if is_boundary_4(flame_mask, x, y, gilded_mask):
            outline_col = yl[0] if (x <= 15 and y <= 26) or (x <= 13) else og[0]
            if y == 2:
                outline_col = yl[0]
            put(px, w, h, x, y, outline_col)

    return img


def draw_poppy_font() -> Image.Image:
    """
    fa-temple-poppy-font (32x32):
    One round red-stone basin on a short black pedestal, with its rim carved as
    four broad overlapping red poppy petals curling outward and blue water
    clearly visible inside from 3/4 above.
    """
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    rd = PAL["red"]
    bl = PAL["blue"]
    kr = PAL["kuro"]
    asp = PAL["asphalt"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow under the round black pedestal foot
    for y in range(25, 31):
        for x in range(6, 26):
            d = ((x - 16.0) / 8.7) ** 2 + ((y - 27.6) / 2.7) ** 2
            if d <= 0.68:
                put(px, w, h, x, y, asp[0])
            elif d <= 1.0:
                put(px, w, h, x, y, pav[0])

    # 2. Short black stone pedestal (kuro ramp) in 3/4 view: neck + round molded foot
    ped_foot: set[tuple[int, int]] = set()
    ped_neck: set[tuple[int, int]] = set()
    for y in range(20, 30):
        for x in range(7, 25):
            if ((x - 15.5) / 7.7) ** 2 + ((y - 26.3) / 2.7) ** 2 <= 1.0:
                ped_foot.add((x, y))
            if 20 <= y <= 25 and ((x - 15.5) / 5.6) ** 2 + ((y - 23.8) / 2.4) ** 2 <= 1.0:
                ped_neck.add((x, y))

    ped_mask = ped_foot | ped_neck

    for (x, y) in ped_mask:
        if (x, y) in ped_neck and y <= 24:
            # Short cylindrical pedestal neck tucked under the overhanging bowl
            if y <= 22:
                c = kr[0] if x >= 15 else kr[1]
            else:
                if x <= 13:
                    c = kr[3]
                elif x <= 17:
                    c = kr[2]
                else:
                    c = kr[1]
        else:
            # Flared round pedestal foot: visible 3/4 top torus bevel + front rim
            in_neck_seam = ((x - 15.5) / 5.9) ** 2 + ((y - 24.4) / 1.7) ** 2 <= 1.0
            if in_neck_seam and y <= 25:
                c = kr[1]
            elif y <= 26:
                # Upward-facing bevel of the round black foot
                if x <= 13:
                    c = kr[4]
                elif x <= 17:
                    c = kr[3]
                elif x <= 20:
                    c = kr[2]
                else:
                    c = kr[1]
            else:
                # Front vertical face of foot
                if x <= 12:
                    c = kr[3]
                elif x <= 17:
                    c = kr[2]
                else:
                    c = kr[1]
        put(px, w, h, x, y, c)

    for (x, y) in ped_mask:
        if is_boundary_4(ped_mask, x, y):
            put(px, w, h, x, y, kr[0])

    # 3. Single round red stone basin with 4 broad outward-curling poppy petals
    p_back: set[tuple[int, int]] = set()
    p_left: set[tuple[int, int]] = set()
    p_right: set[tuple[int, int]] = set()
    p_front: set[tuple[int, int]] = set()
    bowl_under: set[tuple[int, int]] = set()
    water_mask: set[tuple[int, int]] = set()
    inner_wall_mask: set[tuple[int, int]] = set()

    for y in range(2, 24):
        for x in range(1, 31):
            # Four broad overlapping poppy petals surrounding ONE circular bowl center
            if ((x - 15.5) / 9.9) ** 2 + ((y - 7.6) / 4.6) ** 2 <= 1.0:
                p_back.add((x, y))
            if ((x - 7.8) / 5.9) ** 2 + ((y - 11.8) / 5.7) ** 2 <= 1.0:
                p_left.add((x, y))
            if ((x - 23.2) / 5.9) ** 2 + ((y - 11.8) / 5.7) ** 2 <= 1.0:
                p_right.add((x, y))
            if ((x - 15.5) / 9.9) ** 2 + ((y - 15.5) / 4.8) ** 2 <= 1.0:
                p_front.add((x, y))

            # Continuous round lower stone bowl belly tapering into pedestal
            if y >= 13 and ((x - 15.5) / 10.2) ** 2 + ((y - 14.8) / 7.5) ** 2 <= 1.0:
                bowl_under.add((x, y))

            # Single wide unbroken oval water pool inside the round bowl
            if ((x - 15.5) / 7.8) ** 2 + ((y - 11.5) / 3.8) ** 2 <= 1.0:
                water_mask.add((x, y))
            elif y <= 12 and ((x - 15.5) / 8.0) ** 2 + ((y - 9.8) / 3.9) ** 2 <= 1.0:
                inner_wall_mask.add((x, y))

    basin_mask = p_back | p_left | p_right | p_front | bowl_under

    # Paint lower exterior curved bowl belly first (visible beneath outward-curling petals)
    for (x, y) in bowl_under:
        if x <= 11:
            c = rd[3] if y <= 19 else rd[2]
        elif x <= 18:
            c = rd[2] if y <= 20 else rd[1]
        else:
            c = rd[1]
        put(px, w, h, x, y, c)

    # Paint Back Poppy Petal (curling outward at top-back of rim)
    for (x, y) in p_back:
        if y <= 4:
            c = rd[5] if 9 <= x <= 16 else (rd[4] if x <= 21 else rd[3])
        elif y == 5:
            # Subtle radial poppy-petal ribs
            if x in (11, 15, 19):
                c = rd[3] if x >= 15 else rd[4]
            else:
                c = rd[5] if x <= 15 else (rd[4] if x <= 21 else rd[3])
        else:
            c = rd[4] if x <= 15 else rd[3]
        put(px, w, h, x, y, c)

    # Paint Left & Right Broad Poppy Petals (overlapping in front of back petal, curling outward)
    for (x, y) in p_left:
        # Overlap crease where left petal sits over back petal
        if (x, y - 1) in (p_back - p_left) and x <= 9 and y <= 8:
            c = rd[5]
            put(px, w, h, x, y - 1, rd[1])
        else:
            # Broad upward-facing curl lit from top-left, rolling down at lower-left lip
            if y <= 12 and x <= 7:
                c = rd[5] if (x + y) <= 17 else rd[4]
                if y == 10 and x in (4, 5, 6):
                    c = rd[4]
            elif y <= 14:
                c = rd[4] if x <= 7 else rd[3]
            elif y == 15:
                c = rd[3] if x <= 6 else rd[2]
            else:
                c = rd[2] if x <= 5 else rd[1]
        put(px, w, h, x, y, c)

    for (x, y) in p_right:
        # Overlap crease where right petal sits over back petal
        if (x, y - 1) in (p_back - p_right) and x >= 22 and y <= 8:
            c = rd[4]
            put(px, w, h, x, y - 1, rd[1])
        else:
            # Upper-inner crest catches light; outer-right curled lip rolls into shade
            if y <= 11 and x <= 26:
                c = rd[4] if (y <= 9 and x <= 25) else rd[3]
            elif y <= 13 and x <= 27:
                c = rd[3] if x <= 26 else rd[2]
            elif y <= 15:
                c = rd[2]
            else:
                c = rd[1]
        put(px, w, h, x, y, c)

    # Paint Front Broad Poppy Petal (overlapping left/right petals and curling forward over bowl)
    for (x, y) in p_front:
        if (x, y) in water_mask or (x, y) in inner_wall_mask:
            continue
        if y <= 16:
            # Inner front rim crest holding the water
            if x <= 15:
                c = rd[5]
            elif x <= 21:
                c = rd[4]
            else:
                c = rd[3]
        elif y == 17:
            # Convex outward curl of the front poppy petal with subtle petal ribs
            if x in (12, 16, 20):
                c = rd[3] if x <= 16 else rd[2]
            else:
                c = rd[4] if x <= 14 else (rd[3] if x <= 21 else rd[2])
        elif y == 18:
            c = rd[3] if x <= 13 else (rd[2] if x <= 20 else rd[1])
        elif y == 19:
            c = rd[2] if x <= 12 else rd[1]
        else:
            c = rd[1]
        put(px, w, h, x, y, c)

        # Diagonal overlap creases where front petal overlaps left & right petals
        if y >= 15 and x <= 9 and (x - 1, y - 1) in (p_left - p_front):
            put(px, w, h, x - 1, y - 1, rd[1])
            put(px, w, h, x, y, rd[4])
        if y >= 15 and x >= 22 and (x + 1, y - 1) in (p_right - p_front):
            put(px, w, h, x + 1, y - 1, rd[0])
            put(px, w, h, x, y, rd[3])

        # Undercut shadow crease beneath the curled front petal lip onto the lower stone bowl
        if y >= 18 and (x, y + 1) in (bowl_under - p_front):
            put(px, w, h, x, y + 1, rd[1] if x <= 11 else rd[0])

    # Paint concave vertical inner stone wall visible just above the water surface
    for (x, y) in inner_wall_mask:
        top_lip = (x, y - 1) not in inner_wall_mask
        if x <= 13:
            c = rd[1]
        elif x <= 18:
            c = rd[1] if top_lip else rd[2]
        elif x <= 21:
            c = rd[2] if top_lip else rd[3]
        else:
            c = rd[3] if top_lip else rd[4]
        put(px, w, h, x, y, c)

    # Outline outer silhouette of the red stone basin in red[0]
    for (x, y) in basin_mask:
        if is_boundary_4(basin_mask, x, y):
            put(px, w, h, x, y, rd[0])

    # 4. Single oval pool of blue water inside the basin (blue ramp)
    for (x, y) in water_mask:
        on_water_edge = is_boundary_4(water_mask, x, y)
        if on_water_edge:
            # Recessed cast shadow under top-left inner wall, dark blue shoreline around front/right
            if y <= 10 or x <= 10:
                c = bl[0]
            else:
                c = bl[1]
        else:
            # Translucent depth gradient: shadowed upper-left -> rich mid blue -> lit lower-right
            depth_val = (x - 15.5) * 0.45 + (y - 11.5) * 0.9
            if depth_val < -1.8:
                c = bl[1]
            elif depth_val < -0.5:
                c = bl[2]
            elif depth_val < 1.6:
                c = bl[3]
            else:
                c = bl[4]
        put(px, w, h, x, y, c)

    # Elliptical water surface ripples & specular glints (asymmetric, following single oval bowl)
    for rx, ry in ((11, 10), (12, 10), (13, 9), (14, 9)):
        put(px, w, h, rx, ry, bl[5])
    put(px, w, h, 10, 11, bl[4])
    put(px, w, h, 15, 9, bl[4])

    for rx, ry in ((17, 13), (18, 13), (19, 12)):
        put(px, w, h, rx, ry, bl[5])
    put(px, w, h, 16, 13, bl[4])
    put(px, w, h, 20, 12, bl[4])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel index {idx}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(
                f"{sprite_id}: RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) not in locked palette"
            )


def main() -> None:
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-flame-sculpture", (32, 48), draw_flame_sculpture()),
        ("fa-temple-poppy-font", (32, 32), draw_poppy_font()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()