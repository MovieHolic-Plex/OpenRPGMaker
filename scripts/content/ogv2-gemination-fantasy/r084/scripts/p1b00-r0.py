import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE = {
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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()
}
VALID_RGBS: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in RAMPS.values() for c in cols
}


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def fill_mask_with_bread_shading(
    img: Image.Image,
    coords: set[tuple[int, int]],
    is_center_loaf: bool = False,
) -> None:
    yel = RAMPS["yellow"]
    org = RAMPS["orange"]
    if not coords:
        return
    xs = [p[0] for p in coords]
    ys = [p[1] for p in coords]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    span_x = max(1.0, float(max_x - min_x))
    span_y = max(1.0, float(max_y - min_y))

    for (x, y) in coords:
        right_out = (x + 1, y) not in coords
        bot_out = (x, y + 1) not in coords
        left_out = (x - 1, y) not in coords
        top_out = (x, y - 1) not in coords

        nx = (x - min_x) / span_x
        ny = (y - min_y) / span_y
        light = 0.55 * nx + 0.45 * ny

        if bot_out or (right_out and ny >= 0.45):
            col = yel[0]
        elif right_out or (bot_out and nx > 0.3):
            col = yel[1]
        elif (top_out or left_out) and (nx + ny > 1.05):
            col = yel[1]
        else:
            if is_center_loaf:
                if light < 0.28:
                    col = yel[5]
                elif light < 0.48:
                    col = yel[4]
                elif light < 0.68:
                    col = yel[3]
                elif light < 0.85:
                    col = org[3]
                else:
                    col = yel[1]
            else:
                if light < 0.24:
                    col = yel[5]
                elif light < 0.48:
                    col = yel[4]
                elif light < 0.72:
                    col = yel[3]
                else:
                    col = org[3]
        put(img, x, y, col)


def draw_clay_foot(
    img: Image.Image, x0: int, x1: int, y0: int, y1: int, side_bias: int = 0
) -> None:
    brk = RAMPS["brick"]
    w = max(1, x1 - x0)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if y == y1 and (x == x0 or x == x1):
                continue
            is_left = x == x0 or (y == y1 and x == x0 + 1)
            is_right = x == x1 or (y == y1 and x == x1 - 1)
            is_bot = y == y1 or (y == y1 - 1 and (x == x0 or x == x1))
            is_top = y == y0

            if is_left or is_right or is_bot:
                put(img, x, y, brk[0])
            elif is_top:
                put(img, x, y, brk[1])
            else:
                nx = (x - x0) / float(w)
                if y == y0 + 1:
                    col = brk[2] if nx < 0.5 else brk[1]
                elif y == y1 - 3:
                    col = brk[3] if nx < 0.5 else brk[1]
                else:
                    idx = 5 if nx < 0.34 else (4 if nx < 0.62 else 2)
                    idx = max(1, min(6, idx - side_bias))
                    if nx < 0.34 and y in (y0 + 2, y0 + 3) and side_bias == 0:
                        idx = 6
                    col = brk[idx]
                put(img, x, y, col)


def make_sunflower_griddle() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    pav = RAMPS["pavement"]
    kur = RAMPS["kuro"]
    org = RAMPS["orange"]
    yel = RAMPS["yellow"]

    # Ground & foot contact shadows (opaque dark ramp shades)
    for y in range(23, 31):
        for x in range(2, 30):
            d_main = ((x - 15.5) / 11.2) ** 2 + ((y - 25.5) / 3.4) ** 2
            d_lf = ((x - 5.2) / 3.2) ** 2 + ((y - 25.0) / 1.8) ** 2
            d_rf = ((x - 25.8) / 3.2) ** 2 + ((y - 25.0) / 1.8) ** 2
            d_cf = ((x - 15.5) / 4.2) ** 2 + ((y - 28.8) / 1.9) ** 2
            d = min(d_main, d_lf, d_rf, d_cf)
            if d <= 0.58:
                put(img, x, y, pav[0])
            elif d <= 1.0:
                put(img, x, y, pav[1])

    # Left and right short clay feet
    draw_clay_foot(img, 3, 7, 16, 25, side_bias=0)
    draw_clay_foot(img, 24, 28, 16, 25, side_bias=1)

    # Black circular cast-iron griddle: extruded 3/4 front face + top plane
    cx, cy = 15.5, 10.5
    rx, ry = 13.5, 7.2
    wall_h = 4

    # Extruded front face of griddle
    for x in range(2, 30):
        dx_n = (x - cx) / rx
        if abs(dx_n) > 1.0:
            continue
        half_h = ry * math.sqrt(max(0.0, 1.0 - dx_n * dx_n))
        y_front_top = int(round(cy + half_h))
        y_front_bot = y_front_top + wall_h
        for y in range(int(round(cy)), y_front_bot + 1):
            if x in (2, 29) or y == y_front_bot:
                put(img, x, y, kur[0])
            else:
                if x <= 5:
                    col = kur[3]
                elif x <= 9:
                    col = kur[4] if y < y_front_bot - 1 else kur[3]
                elif x <= 14:
                    col = kur[3] if y < y_front_bot - 1 else kur[2]
                elif x <= 20:
                    col = kur[2]
                elif x <= 25:
                    col = kur[1] if y >= y_front_bot - 1 else kur[2]
                else:
                    col = kur[1]
                put(img, x, y, col)

    # Forged rivets on the front cast-iron skirt
    for rx_pos in (6, 11, 20, 25):
        dx_n = (rx_pos - cx) / rx
        y_mid = int(round(cy + ry * math.sqrt(max(0.0, 1.0 - dx_n * dx_n)))) + 2
        put(img, rx_pos, y_mid - 1, kur[5] if rx_pos < 15 else kur[3])
        put(img, rx_pos, y_mid, kur[0])

    # Top circular griddle plane + raised iron lip
    top_mask: set[tuple[int, int]] = set()
    for y in range(2, 20):
        for x in range(1, 31):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 1.0:
                top_mask.add((x, y))

    for (x, y) in top_mask:
        is_edge = any(
            (x + dx, y + dy) not in top_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        d = math.sqrt(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2)
        light_dir = ((x - cx) / rx) * 0.6 + ((y - cy) / ry) * 0.4

        if is_edge:
            if y <= cy + 1:
                put(img, x, y, kur[0])
            else:
                # Front upper lip separates top plane from vertical iron front wall
                if x < 13:
                    put(img, x, y, kur[5])
                elif x < 21:
                    put(img, x, y, kur[4])
                else:
                    put(img, x, y, kur[2])
        elif d >= 0.83:
            # Raised cast-iron rim
            if light_dir < -0.25:
                put(img, x, y, kur[5])
            elif light_dir < 0.18:
                put(img, x, y, kur[4])
            elif light_dir < 0.55:
                put(img, x, y, kur[3])
            else:
                put(img, x, y, kur[2])
        else:
            # Seasoned black cooking well with 1px inner rim shadow on top-left
            d_prev = math.sqrt(((x - 0.7 - cx) / rx) ** 2 + ((y - 0.8 - cy) / ry) ** 2)
            if d_prev >= 0.82 and (x + y < 27):
                put(img, x, y, kur[0])
            else:
                if light_dir < -0.15:
                    col = kur[3] if (x + y) % 3 == 0 else kur[2]
                elif light_dir < 0.32:
                    col = kur[2]
                else:
                    col = kur[1]
                put(img, x, y, col)

    # Front-center short clay foot clasping bottom rim
    draw_clay_foot(img, 13, 18, 21, 29, side_bias=0)

    # 8 golden petal-shaped flatbreads arranged radially around 1 central round loaf
    petals: list[set[tuple[int, int]]] = [
        # North petal
        {(15, 4), (16, 4), (14, 5), (15, 5), (16, 5), (17, 5), (14, 6), (15, 6), (16, 6), (17, 6), (15, 7), (16, 7)},
        # South petal
        {(15, 14), (16, 14), (14, 15), (15, 15), (16, 15), (17, 15), (15, 16), (16, 16)},
        # West petal
        {
            (5, 10), (5, 11),
            (6, 9), (6, 10), (6, 11), (6, 12),
            (7, 9), (7, 10), (7, 11), (7, 12),
            (8, 9), (8, 10), (8, 11), (8, 12),
            (9, 9), (9, 10), (9, 11), (9, 12),
            (10, 10), (10, 11), (11, 10), (11, 11),
        },
        # East petal
        {
            (20, 10), (20, 11), (21, 10), (21, 11),
            (22, 9), (22, 10), (22, 11), (22, 12),
            (23, 9), (23, 10), (23, 11), (23, 12),
            (24, 9), (24, 10), (24, 11), (24, 12),
            (25, 9), (25, 10), (25, 11), (25, 12),
            (26, 10), (26, 11),
        },
        # NW petal
        {(8, 6), (9, 6), (10, 6), (8, 7), (9, 7), (10, 7), (11, 7), (10, 8), (11, 8), (12, 8)},
        # NE petal
        {(21, 6), (22, 6), (23, 6), (20, 7), (21, 7), (22, 7), (23, 7), (19, 8), (20, 8), (21, 8)},
        # SW petal
        {(10, 13), (11, 13), (12, 13), (8, 14), (9, 14), (10, 14), (11, 14), (8, 15), (9, 15), (10, 15)},
        # SE petal
        {(19, 13), (20, 13), (21, 13), (20, 14), (21, 14), (22, 14), (23, 14), (21, 15), (22, 15), (23, 15)},
    ]

    for p_mask in petals:
        fill_mask_with_bread_shading(img, p_mask, is_center_loaf=False)

    # Central round loaf
    center_loaf: set[tuple[int, int]] = set()
    for y in range(8, 13):
        for x in range(13, 19):
            if y in (8, 12) and x in (13, 18):
                continue
            center_loaf.add((x, y))
    fill_mask_with_bread_shading(img, center_loaf, is_center_loaf=True)
    # Bakery score & blister accents on central round loaf and larger side petals
    put(img, 16, 10, org[2])
    put(img, 15, 9, yel[5])
    put(img, 8, 10, org[3])
    put(img, 23, 10, org[2])

    return img


def draw_upright_flatbread(
    img: Image.Image, cx: float, cy: float, rx: float, ry: float, seed_off: int
) -> None:
    ced = RAMPS["cedar"]
    crm = RAMPS["cream"]
    mask: set[tuple[int, int]] = set()
    for y in range(3, 20):
        for x in range(12, 29):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 1.0 or (y > cy and abs(x - cx) <= rx - 0.4 and y <= 18):
                mask.add((x, y))

    for (x, y) in mask:
        is_border = any(
            (x + dx, y + dy) not in mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        nx = (x - (cx - rx)) / max(1.0, 2.0 * rx)
        ny = (y - (cy - ry)) / max(1.0, 2.0 * ry)
        light = 0.55 * nx + 0.45 * ny

        if is_border:
            put(img, x, y, ced[0])
        else:
            # Top-left rim highlight shows bread thickness
            if ((x - 1, y) not in mask or (x, y - 1) not in mask) and light < 0.58:
                col = crm[6] if light < 0.35 else crm[5]
            elif light < 0.28:
                col = crm[5]
            elif light < 0.48:
                col = crm[4]
            elif light < 0.68:
                col = ced[6]
            elif light < 0.84:
                col = ced[5]
            else:
                col = ced[4]
            put(img, x, y, col)

    # Baked blister spots on flatbread face
    icx, icy = int(round(cx)), int(round(cy))
    for bx, by, shade in (
        (icx - 1, icy - 1, ced[3]),
        (icx + 1, icy, ced[2]),
        (icx, icy + 2, ced[3]),
    ):
        if (bx, by) in mask and ((bx + seed_off) % 2 == 0 or shade == ced[2]):
            put(img, bx, by, shade)


def make_dune_slipper_bread_bin() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    pav = RAMPS["pavement"]
    wod = RAMPS["wood"]
    dwod = RAMPS["darkwood"]
    yel = RAMPS["yellow"]
    flw = RAMPS["floorwood"]

    # Soft ground contact shadow under flat sole and curled toe rise
    for x in range(5, 30):
        put(img, x, 28, pav[0] if 7 <= x <= 27 else pav[1])
        if 7 <= x <= 28:
            put(img, x, 29, pav[1])
    put(img, 4, 27, pav[1])
    put(img, 5, 27, pav[0])
    put(img, 6, 27, pav[0])

    # Build ochre leather slipper upper body + rising curled toe mask
    body_mask: set[tuple[int, int]] = set()

    # Main slipper body (vamp top plane + wide opening housing + heel)
    for x in range(6, 30):
        if x <= 13:
            # Arched vamp top plane rising gently from toe arch to collar
            t = (x - 6) / 7.0
            y_top = int(round(15.0 - 3.2 * math.sin(t * math.pi * 0.75)))
        else:
            # Back collar arch around the wide 3/4 opening
            dx = (x - 21.0) / 8.2
            y_top = int(round(13.8 - 4.0 * math.sqrt(max(0.0, 1.0 - dx * dx))))
        y_bot = 25 if 7 <= x <= 28 else (24 if x in (6, 29) else 23)
        if x == 29:
            y_top = max(y_top, 13)
        for y in range(y_top, y_bot + 1):
            body_mask.add((x, y))

    # Rising curled toe on left (curling clockwise into an overhanging spiral point)
    toe_rows: dict[int, list[tuple[int, int]]] = {
        6: [(5, 7)],
        7: [(4, 9)],
        8: [(3, 9)],
        9: [(3, 10)],
        10: [(2, 6), (8, 10)],
        11: [(2, 5), (8, 9)],
        12: [(2, 5)],
        13: [(2, 6)],
        14: [(2, 7)],
        15: [(2, 7)],
        16: [(2, 7)],
        17: [(2, 7)],
        18: [(2, 7)],
        19: [(2, 7)],
        20: [(3, 7)],
        21: [(3, 7)],
        22: [(4, 7)],
        23: [(4, 7)],
        24: [(5, 7)],
        25: [(6, 7)],
    }
    for y, spans in toe_rows.items():
        for xa, xb in spans:
            for x in range(xa, xb + 1):
                body_mask.add((x, y))

    # Shade initial ochre body (vamp top plane, curled toe, back collar rim)
    for (x, y) in body_mask:
        is_edge = any(
            (x + dx, y + dy) not in body_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(img, x, y, yel[0])
        else:
            if x <= 10 and y <= 14:
                # Upper rising curl catches direct top-left light
                if (x - 1, y) not in body_mask or (x, y - 1) not in body_mask:
                    col = yel[5] if y <= 9 else yel[4]
                elif x <= 5:
                    col = yel[4]
                else:
                    col = yel[3] if y <= 9 else yel[2]
            elif 6 <= x <= 14 and y <= 18:
                # Broad 3/4 top plane of the leather vamp
                if y <= 14:
                    col = yel[4]
                elif y <= 16:
                    col = flw[5] if x <= 11 else yel[3]
                else:
                    col = yel[3]
            else:
                col = yel[3] if x < 18 else (yel[2] if x < 24 else yel[1])
            put(img, x, y, col)

    # Back collar top highlight rim along y_top of opening
    for x in range(14, 28):
        for y in range(9, 13):
            if (x, y) in body_mask and (x, y - 1) not in body_mask:
                put(img, x, y + 1, yel[4] if x < 22 else yel[3])

    # Deep dark leather opening interior (wide 3/4 oval cavity)
    open_cx, open_cy = 21.0, 14.6
    open_rx, open_ry = 7.2, 3.8
    cavity_mask: set[tuple[int, int]] = set()
    for y in range(10, 19):
        for x in range(14, 29):
            if ((x - open_cx) / open_rx) ** 2 + ((y - open_cy) / open_ry) ** 2 <= 1.0:
                cavity_mask.add((x, y))

    for (x, y) in cavity_mask:
        if (x, y - 1) not in cavity_mask:
            put(img, x, y, yel[0])
        else:
            # Deep dark lining, faint light on far right inner wall
            if x >= 26 and y <= 15:
                put(img, x, y, dwod[2])
            elif x >= 22 and y <= 14:
                put(img, x, y, dwod[1])
            else:
                put(img, x, y, dwod[0])

    # Three upright rounds of flatbread standing inside the deep opening
    draw_upright_flatbread(img, 17.2, 9.2, 3.4, 4.7, seed_off=0)
    draw_upright_flatbread(img, 21.0, 10.2, 3.5, 4.7, seed_off=1)
    draw_upright_flatbread(img, 24.6, 11.2, 3.4, 4.7, seed_off=2)

    # Preserve visible dark cavity corners at left & right of the bread rounds
    for cx_px, cy_px in ((14, 14), (14, 15), (15, 15), (15, 16), (27, 15), (28, 14)):
        if (cx_px, cy_px) in cavity_mask:
            put(img, cx_px, cy_px, dwod[0] if cx_px < 20 else dwod[1])

    # Redraw front collar rim & front face of slipper OVER lower bread bases
    for x in range(6, 30):
        if x < 13:
            front_rim_y = 19
        elif x == 13:
            front_rim_y = 15
        elif x <= 15:
            front_rim_y = 16
        elif x <= 18:
            front_rim_y = 17
        elif x <= 24:
            front_rim_y = 18
        elif x <= 26:
            front_rim_y = 17
        elif x == 27:
            front_rim_y = 16
        elif x == 28:
            front_rim_y = 15
        else:
            front_rim_y = 14

        y_bot = 25 if 7 <= x <= 28 else 24
        for y in range(front_rim_y, y_bot + 1):
            if (x, y) not in body_mask:
                continue
            is_outer = (
                (x - 1, y) not in body_mask
                or (x + 1, y) not in body_mask
                or (x, y + 1) not in body_mask
            )
            if is_outer:
                put(img, x, y, yel[0])
            elif x >= 13 and y == front_rim_y:
                # Crisp dark inner collar lip clasping the upright flatbreads
                put(img, x, y, yel[0])
            elif x >= 13 and y == front_rim_y + 1:
                # Rolled ochre leather collar top highlight
                col = yel[4] if x <= 20 else (yel[3] if x <= 25 else yel[2])
                put(img, x, y, col)
            elif x >= 14 and y == front_rim_y + 2:
                # Collar underside crease
                col = flw[4] if x <= 19 else (flw[3] if x <= 24 else yel[1])
                put(img, x, y, col)
            else:
                # 3D shaded ochre leather front face
                if y == 24 and 9 <= x <= 26 and x % 2 == 1:
                    # Decorative desert stitch line along lower leather side
                    col = yel[4] if x < 18 else yel[3]
                elif y >= 24:
                    col = yel[1] if x < 21 else flw[1]
                elif x <= 13:
                    col = yel[3] if y <= 21 else flw[4]
                elif x <= 19:
                    col = flw[4] if y <= 22 else flw[3]
                elif x <= 24:
                    col = yel[2] if y <= 21 else yel[1]
                else:
                    col = yel[1] if y <= 21 else flw[1]
                put(img, x, y, col)

    # Decorative stitched ridge across the vamp top plane
    for vx, vy in ((8, 16), (10, 15), (12, 15)):
        put(img, vx, vy, yel[5])
        put(img, vx, vy + 1, flw[3])

    # Flat dark-tanned leather sole with welt stitching
    for x in range(6, 29):
        if x == 6:
            put(img, 6, 25, wod[0])
            put(img, 6, 26, wod[0])
        elif x == 28:
            put(img, 28, 25, wod[1])
            put(img, 28, 26, wod[0])
            put(img, 28, 27, wod[0])
        else:
            put(img, x, 27, wod[0])
            if x % 2 == 0:
                put(img, x, 26, wod[5] if x < 18 else wod[4])
            else:
                put(img, x, 26, wod[3] if x < 16 else (wod[2] if x < 23 else wod[1]))

    return img


def draw_lotus_petal(
    img: Image.Image,
    tip_x: float,
    tip_y: int,
    base_x: float,
    base_y: int,
    max_hw: float,
    right_shade_bias: int = 0,
) -> None:
    tl = RAMPS["teal"]
    h = max(1, base_y - tip_y)
    mask: set[tuple[int, int]] = set()
    row_bounds: dict[int, tuple[int, int, float]] = {}

    for y in range(tip_y, base_y + 1):
        t = (y - tip_y) / float(h)
        cx = tip_x + (base_x - tip_x) * (t ** 1.15)
        # Broad lotus ogive profile: pointed tip, lush wide belly, gentle base taper
        profile = math.sin(math.pi * (t ** 0.72)) * (1.08 if t < 0.65 else 1.0)
        if t > 0.75:
            profile = max(profile, 0.58 * (1.0 - 0.35 * ((t - 0.75) / 0.25)))
        hw = max(0.6, max_hw * profile)
        if y == tip_y:
            hw = 0.6
        x0 = int(math.floor(cx - hw + 0.35))
        x1 = int(math.ceil(cx + hw - 0.35))
        row_bounds[y] = (x0, x1, cx)
        for x in range(x0, x1 + 1):
            mask.add((x, y))

    for (x, y) in mask:
        is_edge = any(
            (x + dx, y + dy) not in mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        x0, x1, cx = row_bounds[y]
        w = max(1.0, float(x1 - x0))
        nx = (x - x0) / w
        ny = (y - tip_y) / float(h)

        if is_edge:
            put(img, x, y, tl[0])
        else:
            top_bevel = (x, y - 1) not in mask or (x - 1, y) not in mask
            mid_vein = abs(x - cx) < 0.55 and 0.16 < ny < 0.86

            if top_bevel and nx < 0.65 and ny < 0.72:
                idx = 5 if (right_shade_bias == 0 and ny < 0.5) else 4
            elif mid_vein:
                idx = 4 if right_shade_bias == 0 else 3
            else:
                light = 0.58 * nx + 0.42 * ny
                if light < 0.26:
                    idx = 4
                elif light < 0.54:
                    idx = 3
                elif light < 0.78:
                    idx = 2
                else:
                    idx = 1
                idx = max(1, idx - right_shade_bias)
            put(img, x, y, tl[idx])


def make_oasis_lotus_rocker() -> Image.Image:
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    pav = RAMPS["pavement"]
    dw = RAMPS["darkwood"]
    crm = RAMPS["cream"]

    # Ground contact shadows under the two dark datewood runners & low seat rail
    for x in range(2, 9):
        put(img, x, 44, pav[0] if 3 <= x <= 7 else pav[1])
        if 3 <= x <= 7:
            put(img, x, 45, pav[1])
    for x in range(23, 30):
        put(img, x, 44, pav[0] if 24 <= x <= 28 else pav[1])
        if 24 <= x <= 28:
            put(img, x, 45, pav[1])
    # Rear runner contact shadows & subtle low-apron ground shadow
    for x in range(2, 6):
        put(img, x, 34, pav[1])
    for x in range(26, 30):
        put(img, x, 34, pav[1])
    for x in range(8, 24):
        put(img, x, 39, pav[1])

    # Rear upturned runner tails & lower back darkwood cradle bar
    for side in ("left", "right"):
        xs = range(2, 6) if side == "left" else range(26, 30)
        for y in range(27, 34):
            for x in xs:
                if y == 27 and x in (5, 26):
                    continue
                is_b = (
                    x in (2, 5, 26, 29)
                    or y in (27, 33)
                )
                if is_b:
                    put(img, x, y, dw[0])
                elif y == 28:
                    put(img, x, y, dw[5] if side == "left" else dw[4])
                else:
                    put(img, x, y, dw[3] if side == "left" else dw[2])

    for y in range(20, 25):
        for x in range(5, 27):
            if y in (20, 24) or x in (5, 26):
                put(img, x, y, dw[0])
            else:
                put(img, x, y, dw[2])

    # Five broad turquoise lotus petals forming the chair backrest
    # Layer 1: Outer-left (Petal 1) & Outer-right (Petal 5)
    draw_lotus_petal(img, tip_x=2.5, tip_y=10, base_x=7.5, base_y=24, max_hw=4.2, right_shade_bias=0)
    draw_lotus_petal(img, tip_x=28.5, tip_y=10, base_x=23.5, base_y=24, max_hw=4.2, right_shade_bias=1)

    # Layer 2: Mid-left (Petal 2) & Mid-right (Petal 4)
    draw_lotus_petal(img, tip_x=7.5, tip_y=5, base_x=11.0, base_y=24, max_hw=4.6, right_shade_bias=0)
    draw_lotus_petal(img, tip_x=23.5, tip_y=5, base_x=20.0, base_y=24, max_hw=4.6, right_shade_bias=1)

    # Layer 3: Broad center hero petal (Petal 3)
    draw_lotus_petal(img, tip_x=15.5, tip_y=2, base_x=15.5, base_y=24, max_hw=5.8, right_shade_bias=0)

    # Sand-colored seat between the two dark datewood runners
    # 3/4 Top plane (y=23..32) + plump front face (y=33..36)
    for y in range(23, 37):
        for x in range(7, 25):
            if x in (7, 24) or y in (23, 36):
                put(img, x, y, crm[0])
            elif y == 24:
                # Contact shadow where lotus backrest meets sand seat
                put(img, x, y, crm[2] if x < 17 else crm[1])
            elif y <= 31:
                # Broad visible 3/4 top plane of sand cushion
                nx = (x - 7) / 17.0
                ny = (y - 24) / 8.0
                light = 0.6 * nx + 0.4 * ny
                if light < 0.34:
                    col = crm[5]
                elif light < 0.68:
                    col = crm[4]
                else:
                    col = crm[3]
                put(img, x, y, col)
            elif y == 32:
                # Bright top-front cushion roll edge
                put(img, x, y, crm[6] if x < 17 else crm[5])
            else:
                # Front vertical face of seat cushion showing depth & piping
                if y == 35:
                    col = crm[2] if x < 16 else crm[1]
                elif x < 14:
                    col = crm[3]
                elif x < 20:
                    col = crm[2]
                else:
                    col = crm[1]
                put(img, x, y, col)

    # Tufted upholstery dimples on the sand-colored seat top plane
    for tx in (12, 19):
        put(img, tx, 28, crm[2])
        put(img, tx + 1, 28, crm[6] if tx == 12 else crm[5])

    # Low dark datewood front seat apron rail under the sand seat
    for x in range(6, 26):
        put(img, x, 38, dw[0])
        if x in (6, 25):
            put(img, x, 37, dw[0])
        elif x in (9, 22):
            put(img, x, 37, dw[5] if x == 9 else dw[4])
        else:
            put(img, x, 37, dw[4] if x < 14 else (dw[3] if x < 20 else dw[2]))

    # Two dark datewood side frames, low posts & curved rocking runners
    # Left runner & low side cradle (x=2..7)
    left_arm_and_runner: dict[int, tuple[int, int]] = {
        23: (4, 6),
        24: (4, 7),
        25: (4, 7),
        26: (4, 7),
        27: (4, 7),
        28: (3, 7),
        29: (3, 7),
        30: (3, 7),
        31: (3, 7),
        32: (3, 7),
        33: (3, 7),
        34: (3, 7),
        35: (3, 7),
        36: (3, 7),
        37: (3, 7),
        38: (2, 7),
        39: (2, 7),
        40: (2, 7),
        41: (2, 7),
        42: (3, 7),
        43: (4, 7),
    }

    left_mask: set[tuple[int, int]] = set()
    for y, (xa, xb) in left_arm_and_runner.items():
        for x in range(xa, xb + 1):
            left_mask.add((x, y))
    # Carve open side space between front & back short chair legs above the runner blade
    for hx, hy in ((4, 34), (4, 35)):
        left_mask.discard((hx, hy))

    for (x, y) in left_mask:
        is_edge = any(
            (x + dx, y + dy) not in left_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(img, x, y, dw[0])
        else:
            # Top plane of armrest (y=24..29) and upturned front rocker scroll (y=38..40)
            if y <= 28 or (y <= 40 and (x, y - 1) not in left_mask) or (x <= 4 and 38 <= y <= 40):
                col = dw[5] if x <= 5 else dw[4]
            elif x <= 4:
                col = dw[4]
            elif y >= 41:
                col = dw[2]
            else:
                col = dw[3]
            put(img, x, y, col)
    # Highlight top-left scroll ridge of left runner
    put(img, 3, 38, dw[5])
    put(img, 4, 39, dw[5])
    put(img, 5, 24, dw[5])

    # Right runner & low side cradle (mirrored x -> 31 - x, shaded darker on right)
    right_mask: set[tuple[int, int]] = {(31 - x, y) for (x, y) in left_mask}
    for (x, y) in right_mask:
        is_edge = any(
            (x + dx, y + dy) not in right_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(img, x, y, dw[0])
        else:
            if y <= 28 or (x >= 27 and 38 <= y <= 40):
                col = dw[4] if x <= 26 else dw[3]
            elif x <= 26:
                col = dw[3]
            else:
                col = dw[1] if y >= 40 else dw[2]
            put(img, x, y, col)
    put(img, 27, 39, dw[4])
    put(img, 28, 38, dw[4])
    put(img, 26, 24, dw[4])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-desert-sunflower-griddle", (32, 32), make_sunflower_griddle()),
        ("fa-dune-slipper-bread-bin", (32, 32), make_dune_slipper_bread_bin()),
        ("fa-oasis-lotus-rocker", (32, 48), make_oasis_lotus_rocker()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()