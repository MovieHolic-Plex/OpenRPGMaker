import math
import os
import pathlib
import random
import sys
from PIL import Image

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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (r, g, b) for cols in RAMP.values() for (r, g, b, _) in cols
}


def put(px, w: int, h: int, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def draw_furled_sail() -> Image.Image:
    w, h = 48, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    C = RAMP["cream"]
    N = RAMP["navy"]
    SH0 = RAMP["ink"][0]
    SH1 = RAMP["pavement"][0]

    # Profile (top_y, bot_y) across x = 1..46 with 3 bulges pinched at x=14..17 and x=30..33
    bounds: dict[int, tuple[int, int]] = {}
    # Left bulge (x = 1..13)
    bounds[1] = (5, 10)
    bounds[2] = (3, 11)
    bounds[3] = (2, 12)
    bounds[4] = (2, 12)
    for x in range(5, 11):
        bounds[x] = (1, 13)
    bounds[11] = (2, 13)
    bounds[12] = (2, 12)
    bounds[13] = (3, 12)
    # Left indigo strap (x = 14..17)
    for x in range(14, 18):
        bounds[x] = (3, 12)
    # Middle bulge (x = 18..29)
    bounds[18] = (3, 12)
    bounds[19] = (2, 12)
    bounds[20] = (2, 13)
    for x in range(21, 27):
        bounds[x] = (1, 13)
    bounds[27] = (2, 13)
    bounds[28] = (2, 12)
    bounds[29] = (3, 12)
    # Right indigo strap (x = 30..33)
    for x in range(30, 34):
        bounds[x] = (3, 12)
    # Right bulge (x = 34..46)
    bounds[34] = (3, 12)
    bounds[35] = (2, 12)
    bounds[36] = (2, 13)
    for x in range(37, 43):
        bounds[x] = (1, 13)
    bounds[43] = (2, 13)
    bounds[44] = (2, 12)
    bounds[45] = (3, 11)
    bounds[46] = (5, 10)

    # 1. Soft opaque contact shadow underneath roll, straps, and corner tip
    for x in range(3, 45):
        _, by = bounds[x]
        sy = min(15, by + 1)
        if x in (3, 4, 12, 13, 18, 19, 28, 29, 34, 35, 43, 44):
            put(px, w, h, x, sy, SH1)
        else:
            put(px, w, h, x, sy, SH0)
    put(px, w, h, 23, 15, SH1)
    put(px, w, h, 24, 15, SH0)
    put(px, w, h, 25, 15, SH1)

    # 2. Ivory canvas body (3 bulges)
    strap_xs = set(range(14, 18)) | set(range(30, 34))
    for x in range(1, 47):
        if x in strap_xs:
            continue
        ty, by = bounds[x]
        # Determine local horizontal position inside its bulge for top-left 3D shading
        if x <= 13:
            bx_norm = (x - 1) / 12.0
        elif x <= 29:
            bx_norm = (x - 18) / 11.0
        else:
            bx_norm = (x - 34) / 12.0

        for y in range(ty, by + 1):
            # Watertight material outline in cream[0]
            is_edge = (y == ty) or (y == by) or (x == 1) or (x == 46)
            if not is_edge:
                if (x - 1 not in bounds) or (y < bounds[x - 1][0]) or (y > bounds[x - 1][1]):
                    is_edge = True
                if (x + 1 not in bounds) or (y < bounds[x + 1][0]) or (y > bounds[x + 1][1]):
                    is_edge = True
            if is_edge:
                put(px, w, h, x, y, C[0])
                continue

            # 3/4 top-down cylindrical canvas shading (top plane ~35%, front face ~65%)
            # Top plane: y <= 5
            if y <= 3:
                col = C[6] if (0.18 <= bx_norm <= 0.68 and y >= 2) else C[5]
                if bx_norm > 0.82:
                    col = C[4]
            elif y <= 5:
                if y == 4 and 0.15 <= bx_norm <= 0.60:
                    col = C[6]
                elif bx_norm <= 0.75:
                    col = C[5]
                else:
                    col = C[4]
            elif y <= 8:
                col = C[4] if bx_norm <= 0.68 else C[3]
            elif y <= 10:
                col = C[3] if bx_norm <= 0.62 else C[2]
            else:
                col = C[2] if bx_norm <= 0.45 else C[1]

            # Cast shadow immediately to the right of each indigo strap
            if x in (18, 34):
                if col == C[5]:
                    col = C[3]
                elif col == C[4]:
                    col = C[2]
                else:
                    col = C[1]

            put(px, w, h, x, y, col)

    # Rolled spiral detail on left end & horizontal furl overlap seams on outer bulges
    put(px, w, h, 3, 5, C[5])
    put(px, w, h, 3, 6, C[1])
    put(px, w, h, 3, 7, C[1])
    put(px, w, h, 4, 8, C[2])
    put(px, w, h, 4, 6, C[5])

    for x in range(6, 12):
        put(px, w, h, x, 9, C[2])
        put(px, w, h, x, 10, C[4] if x <= 9 else C[3])
    for x in range(36, 43):
        put(px, w, h, x, 9, C[2])
        put(px, w, h, x, 10, C[4] if x <= 40 else C[3])

    # Pinch gather creases radiating from both straps into the canvas bulges
    for px_x, px_y, shade in [
        (12, 5, C[3]), (13, 5, C[2]),
        (11, 7, C[5]), (12, 7, C[5]),
        (11, 8, C[2]), (12, 8, C[1]), (13, 8, C[1]),
        (12, 10, C[1]), (13, 10, C[1]),
        (18, 5, C[2]), (19, 5, C[3]),
        (18, 8, C[1]), (19, 8, C[2]),
        (28, 5, C[3]), (29, 5, C[2]),
        (28, 8, C[2]), (29, 8, C[1]),
        (34, 5, C[2]), (35, 5, C[3]),
        (35, 7, C[5]), (36, 7, C[5]),
        (34, 8, C[1]), (35, 8, C[1]), (36, 8, C[2]),
        (34, 10, C[1]), (35, 10, C[1]),
    ]:
        put(px, w, h, px_x, px_y, shade)

    # 3. Folded triangular corner draping along the front of the middle bulge
    tri_spans = {
        7: (19, 29),
        8: (20, 28),
        9: (20, 28),
        10: (21, 27),
        11: (22, 26),
        12: (22, 26),
        13: (23, 25),
        14: (24, 24),
    }
    # Top fold crease at y = 6 where the triangular corner folds forward
    for x in range(20, 29):
        put(px, w, h, x, 6, C[2] if x >= 24 else C[3])

    for y, (xl, xr) in tri_spans.items():
        # Drop shadow cast by the hanging triangular corner onto the roll front
        if y <= 12 and xr + 1 <= 29:
            put(px, w, h, xr + 1, y, C[1])
        if 9 <= y <= 12 and xl - 1 >= 18:
            put(px, w, h, xl - 1, y, C[2])

        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 14:
                put(px, w, h, x, y, C[0])
            else:
                if y == 7 or x == xl + 1:
                    col = C[6]
                elif x <= 24 and y <= 10:
                    col = C[5]
                elif x < xr - 1 or y == 13:
                    col = C[4]
                else:
                    col = C[3]
                put(px, w, h, x, y, col)

    # 4. Two indigo straps pinching the roll (x = 14..17 and x = 30..33)
    for sx in (14, 30):
        for y in range(3, 13):
            for dx in range(4):
                x = sx + dx
                if y in (3, 12) or dx in (0, 3):
                    put(px, w, h, x, y, N[0])
                else:
                    # 2px interior indigo shading with top highlight & front keeper band
                    if y == 4:
                        col = N[4]
                    elif y == 5:
                        col = N[5] if dx == 1 else N[4]
                    elif y == 6:
                        col = N[4] if dx == 1 else N[3]
                    elif y == 7:
                        col = N[5] if dx == 1 else N[4]
                    elif y == 8:
                        col = N[2] if dx == 1 else N[1]
                    elif y == 9:
                        col = N[3] if dx == 1 else N[2]
                    elif y == 10:
                        col = N[2]
                    else:
                        col = N[1]
                    put(px, w, h, x, y, col)

    return img


def draw_dock_cleat() -> Image.Image:
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    K = RAMP["kuro"]
    S = RAMP["steel"]
    SH0 = RAMP["ink"][0]
    SH1 = RAMP["pavement"][0]

    # 1. Soft opaque contact shadow under the oval ground plate
    for x in range(9, 23):
        put(px, w, h, x, 15, SH0 if 11 <= x <= 20 else SH1)
    for x in (6, 7, 8, 23, 24, 25):
        put(px, w, h, x, 14, SH1)

    # 2. Oval ground plate (x = 5..26, y = 9..14) with 3/4 top surface + front rim
    plate_spans: dict[int, tuple[int, int]] = {}
    for x in range(5, 27):
        if x in (5, 26):
            plate_spans[x] = (11, 12)
        elif x in (6, 25):
            plate_spans[x] = (10, 13)
        elif x in (7, 8, 23, 24):
            plate_spans[x] = (9, 13)
        else:
            plate_spans[x] = (9, 14)

    for x, (ty, by) in plate_spans.items():
        for y in range(ty, by + 1):
            is_edge = (y == ty) or (y == by) or (x in (5, 26))
            if not is_edge:
                if (y < plate_spans[x - 1][0]) or (y > plate_spans[x - 1][1]):
                    is_edge = True
                if (y < plate_spans[x + 1][0]) or (y > plate_spans[x + 1][1]):
                    is_edge = True
            if is_edge:
                put(px, w, h, x, y, K[0])
            elif y == by - 1:
                # Front vertical thickness rim of the oval ground plate
                put(px, w, h, x, y, K[2] if x <= 14 else K[1])
            else:
                # Top surface of oval ground plate (shaded darker under waist & right horn)
                if x <= 10:
                    col = K[4] if (y == 10 and 7 <= x <= 9) else K[3]
                elif x <= 19:
                    col = K[2] if x <= 15 else K[1]
                else:
                    col = K[3] if (y == 10 and 21 <= x <= 23) else K[2]
                put(px, w, h, x, y, col)

    # Bolt heads on left and right wings of oval ground plate
    put(px, w, h, 7, 11, K[5])
    put(px, w, h, 8, 11, K[1])
    put(px, w, h, 22, 11, K[4])
    put(px, w, h, 23, 11, K[1])

    # 3. Narrow pinched waist rising from center of oval plate (y = 7..11)
    # Leaves y = 7..8 completely transparent under both projecting horns (x = 1..10, 21..30)
    waist_rows = {
        7: (11, 20),
        8: (12, 19),
        9: (12, 19),
        10: (11, 20),
        11: (12, 19),
    }
    for y, (xl, xr) in waist_rows.items():
        for x in range(xl, xr + 1):
            if y <= 10 and (x == xl or x == xr):
                put(px, w, h, x, y, K[0])
            elif y == 11:
                # Base fillet blending waist cleanly onto the ground plate
                if x == xr:
                    put(px, w, h, x, y, K[0])
                elif x <= 13:
                    put(px, w, h, x, y, K[3])
                elif x <= 16:
                    put(px, w, h, x, y, K[2])
                else:
                    put(px, w, h, x, y, K[1])
            elif y == 7:
                put(px, w, h, x, y, K[2] if x <= 14 else K[1])
            else:
                if x == xl + 1:
                    col = K[4] if y <= 9 else K[3]
                elif x == xl + 2:
                    col = K[3]
                elif x <= 16:
                    col = K[2]
                else:
                    col = K[1]
                put(px, w, h, x, y, col)

    # 4. Two blunt black iron horns projecting wide (x = 1..30, y = 1..6)
    left_band = set(range(5, 9))
    right_band = set(range(23, 27))
    wear_bands = left_band | right_band

    for x in range(1, 31):
        if x in (1, 30):
            # Thick 4px blunt vertical end caps
            for y in range(2, 6):
                put(px, w, h, x, y, K[0])
            continue

        ty = 2 if (14 <= x <= 17) else 1
        by = 6

        for y in range(ty, by + 1):
            in_band = x in wear_bands

            # Top outline
            if y == ty:
                put(px, w, h, x, y, S[0] if in_band else K[0])
                continue

            # Bottom outline along overhanging horns (merges into waist at x = 12..19)
            if y == by:
                if x <= 11 or x >= 20:
                    put(px, w, h, x, y, S[0] if in_band else K[0])
                else:
                    put(px, w, h, x, y, K[2] if x <= 14 else K[1])
                continue

            # Silver wear bands across top of each horn (wrapping slightly onto front lip)
            if in_band:
                is_left = x in left_band
                bx = (x - 5) if is_left else (x - 23)
                if y == 2:
                    if is_left:
                        col = S[6] if bx <= 1 else S[5]
                    else:
                        col = S[6] if bx == 0 else (S[5] if bx <= 2 else S[4])
                elif y == 3:
                    if is_left:
                        col = S[6] if bx <= 2 else S[5]
                    else:
                        col = S[6] if bx <= 1 else (S[5] if bx == 2 else S[4])
                elif y == 4:
                    if is_left:
                        col = S[5] if bx <= 1 else S[4]
                    else:
                        col = S[5] if bx == 0 else (S[4] if bx <= 2 else S[3])
                else:  # y == 5 front edge lip
                    if is_left:
                        col = S[3] if bx <= 1 else S[2]
                    else:
                        col = S[3] if bx == 0 else (S[2] if bx <= 2 else S[1])
                put(px, w, h, x, y, col)
                continue

            # Black cast-iron horns & center bridge (3/4 top plane y=2..4, front face y=5)
            if 14 <= x <= 17:
                # Center saddle
                if y == 3:
                    col = K[3] if x <= 15 else K[2]
                elif y == 4:
                    col = K[4] if x <= 15 else K[3]
                else:
                    col = K[2] if x <= 15 else K[1]
            elif x <= 13:
                # Left horn (receives stronger top-left light)
                if y == 2:
                    col = K[4] if x <= 4 else K[3]
                elif y == 3:
                    col = K[5] if x in (4, 9) else (K[4] if x <= 11 else K[3])
                elif y == 4:
                    col = K[3]
                else:
                    col = K[2] if x <= 11 else K[1]
            else:
                # Right horn
                if y == 2:
                    col = K[3] if x <= 22 else K[2]
                elif y == 3:
                    col = K[5] if x in (22, 27) else (K[3] if x <= 28 else K[2])
                elif y == 4:
                    col = K[3] if x <= 21 else K[2]
                else:
                    col = K[1]
            put(px, w, h, x, y, col)

    return img


def draw_beached_life_ring() -> Image.Image:
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    C = RAMP["cream"]
    R = RAMP["red"]
    SO = RAMP["soil"]
    SH0 = RAMP["ink"][0]
    SH1 = RAMP["pavement"][0]

    # Analytic 3/4 flat-lying torus extruded downward with wide open center
    cx = 15.5
    cy_out, rx_out, ry_out = 6.15, 14.65, 5.30
    cy_in, rx_in, ry_in = 6.05, 8.00, 2.75

    def in_top_annulus(xf: float, yf: float) -> bool:
        do = ((xf - cx) / rx_out) ** 2 + ((yf - cy_out) / ry_out) ** 2
        if do > 1.0:
            return False
        di = ((xf - cx) / rx_in) ** 2 + ((yf - cy_in) / ry_in) ** 2
        return di >= 1.0

    # Classify every grid pixel: whether in 3D ring, whether on top plane, and top-origin y
    in_ring: set[tuple[int, int]] = set()
    on_top_plane: set[tuple[int, int]] = set()
    origin_y: dict[tuple[int, int], float] = {}

    sample_steps = [i * 0.1 for i in range(0, 27)]  # extrusion depth up to 2.6 px
    for y in range(h):
        for x in range(w):
            if in_top_annulus(float(x), float(y)):
                in_ring.add((x, y))
                on_top_plane.add((x, y))
                origin_y[(x, y)] = float(y)
            else:
                # Extrude front outer wall (2.6 px) and inner back wall (2.1 px)
                max_s = 2.1 if y <= 6 else 2.6
                for s in sample_steps:
                    if s > max_s:
                        break
                    if in_top_annulus(float(x), float(y) - s):
                        in_ring.add((x, y))
                        origin_y[(x, y)] = float(y) - s
                        break

    # Compute bottom-most outer pixel per column x for front seam & contact shadow
    col_bot: dict[int, int] = {}
    for x in range(w):
        ys = [y for y in range(h) if (x, y) in in_ring]
        if ys:
            col_bot[x] = max(ys)

    # 1. Soft opaque contact shadow along the beach underneath the outer rim
    for x, yb in col_bot.items():
        if 3 <= x <= 28:
            sy = min(15, yb + 1)
            if (x, sy) not in in_ring:
                col = SH0 if 9 <= x <= 24 else SH1
                put(px, w, h, x, sy, col)

    # Four vermilion bands around rim at 45, 135, -135, -45 degrees
    band_centers = (-135.0, -45.0, 45.0, 135.0)
    band_half_deg = 16.5

    def pixel_is_band(x: int, y: int) -> bool:
        yo = origin_y[(x, y)]
        ang = math.degrees(math.atan2((yo - 6.10) / 4.05, (x - cx) / 11.3))
        for bc in band_centers:
            diff = abs((ang - bc + 180.0) % 360.0 - 180.0)
            if diff <= band_half_deg:
                return True
        return False

    cork_speckles = {(13, 2), (18, 3), (3, 6), (28, 6), (15, 11)}

    # 2. Render ring pixels with material-specific outlines, bands, and front dark cork seam
    for (x, y) in sorted(in_ring):
        is_band = pixel_is_band(x, y)

        # Check 4-neighborhood for outer/inner silhouette outline
        is_outline = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in in_ring:
                is_outline = True
                break

        if is_outline:
            put(px, w, h, x, y, R[0] if is_band else C[0])
            continue

        yb = col_bot[x]
        is_inner_back_wall = (y <= 6) and ((x, y) not in on_top_plane)
        is_front_seam = (2 <= x <= 29) and (y >= 8 or x in (2, 3, 28, 29)) and (y == yb - 2)
        is_front_lower_rim = (2 <= x <= 29) and (y >= 9 or x in (2, 3, 28, 29)) and (y == yb - 1)

        if is_inner_back_wall:
            if is_band:
                col = R[2] if x < 16 else R[1]
            else:
                col = C[2] if x < 16 else C[1]
            put(px, w, h, x, y, col)
        elif is_front_seam:
            # Dark cork seam running along the front edge between top plane and lower cork rim
            if is_band:
                col = R[2] if x < 16 else R[1]
            else:
                if x < 11:
                    col = SO[2] if (x % 2 == 0) else SO[1]
                elif x <= 20:
                    col = SO[1]
                else:
                    col = SO[0] if (x % 2 == 1) else SO[1]
            put(px, w, h, x, y, col)
        elif is_front_lower_rim:
            # Shaded lower rim below the dark cork seam (keeps seam distinct from bottom outline)
            if is_band:
                col = R[2] if x < 16 else R[1]
            else:
                if x < 11:
                    col = C[3]
                elif x <= 20:
                    col = C[2]
                else:
                    col = C[1]
            put(px, w, h, x, y, col)
        else:
            # Top plane of the thick flat cork ring (top-left directional light)
            light = -(x - cx) / 15.0 - (y - 6.0) / 6.5
            if is_band:
                if light > 0.42:
                    col = R[5]
                elif light > -0.15:
                    col = R[4]
                elif light > -0.65:
                    col = R[3]
                else:
                    col = R[2]
            else:
                if (x, y) in cork_speckles:
                    col = C[3] if light >= 0.0 else C[2]
                elif light > 0.32 or (11 <= x <= 16 and y == 10):
                    col = C[6]
                elif light >= -0.32:
                    col = C[5]
                elif light >= -0.72:
                    col = C[4]
                else:
                    col = C[3]
            put(px, w, h, x, y, col)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Invalid image mode {img.mode}; expected RGBA")
    if img.size != expected_size:
        raise ValueError(f"Invalid image size {img.size}; expected {expected_size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} found at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"Off-palette color #{r:02x}{g:02x}{b:02x} found at ({x}, {y})"
                )


def main() -> None:
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-furled-sail", (48, 16), draw_furled_sail()),
        ("fa-dock-cleat", (32, 16), draw_dock_cleat()),
        ("fa-beached-life-ring", (32, 16), draw_beached_life_ring()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()