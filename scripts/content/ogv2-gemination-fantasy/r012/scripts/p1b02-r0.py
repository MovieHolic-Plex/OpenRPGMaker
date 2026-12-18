import math
import os
import random
import sys
from PIL import Image


RAW_PALETTE = {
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


def hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    h = hx.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in RAW_PALETTE.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put_px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def fill_span(img: Image.Image, y: int, x0: int, x1: int, col: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put_px(img, x, y, col)


def dist_to_segment(px: float, py: float, x1: float, y1: float, x2: float, y2: float) -> tuple[float, float, float, float]:
    dx = x2 - x1
    dy = y2 - y1
    l2 = dx * dx + dy * dy
    if l2 <= 1e-9:
        return math.hypot(px - x1, py - y1), 0.0, x1, y1
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / l2))
    cx = x1 + t * dx
    cy = y1 + t * dy
    return math.hypot(px - cx, py - cy), t, cx, cy


def draw_wading_boots() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    kuro = PAL["kuro"]
    yellow = PAL["yellow"]
    soil = PAL["soil"]
    ink = PAL["ink"]
    sh_dark = PAL["asphalt"][0]
    sh_soft = PAL["pavement"][0]

    # Soft opaque contact shadow beneath heels and splayed toes
    shadow_soft_spans = [
        (27, 13, 18),
        (28, 2, 15),
        (28, 16, 29),
        (29, 2, 11),
        (29, 12, 19),
        (29, 21, 30),
        (30, 4, 9),
        (30, 23, 28),
    ]
    for y, x0, x1 in shadow_soft_spans:
        fill_span(img, y, x0, x1, sh_soft)

    shadow_dark_spans = [
        (27, 14, 17),
        (28, 3, 14),
        (28, 17, 28),
        (29, 4, 10),
        (29, 13, 18),
        (29, 22, 28),
    ]
    for y, x0, x1 in shadow_dark_spans:
        fill_span(img, y, x0, x1, sh_dark)

    # Left boot shaft + heel + splayed blunt mud toe spans
    left_spans: dict[int, list[tuple[int, int]]] = {
        10: [(5, 13)],
        11: [(5, 13)],
        12: [(5, 13)],
        13: [(5, 14)],
        14: [(6, 14)],
        15: [(6, 14)],
        16: [(6, 15)],
        17: [(7, 15)],
        18: [(7, 15)],
        19: [(7, 15)],
        20: [(6, 15)],
        21: [(5, 15)],
        22: [(3, 15)],
        23: [(2, 15)],
        24: [(1, 15)],
        25: [(1, 15)],
        26: [(1, 14)],
        27: [(2, 10), (12, 14)],
        28: [(3, 9)],
    }

    right_spans: dict[int, list[tuple[int, int]]] = {
        y: [(31 - x1, 31 - x0) for (x0, x1) in reversed(spans)]
        for y, spans in left_spans.items()
    }

    def is_in_spans(spans_map: dict[int, list[tuple[int, int]]], x: int, y: int) -> bool:
        for x0, x1 in spans_map.get(y, []):
            if x0 <= x <= x1:
                return True
        return False

    def is_left_mud(x: int, y: int) -> bool:
        if y >= 26:
            return True
        if y == 25 and x <= 11:
            return True
        if y == 24 and x <= 11:
            return True
        if y == 23 and (x <= 10 or x == 11):
            return x <= 10
        if y == 22 and x <= 9:
            return True
        if y == 21 and x <= 8:
            return True
        if (x, y) in {(9, 21), (10, 22), (11, 23)}:
            return True
        return False

    def is_right_mud(x: int, y: int) -> bool:
        return is_left_mud(31 - x, y)

    # Render Left Boot lower (tarred shaft + blunt mud-colored toe)
    for y in range(10, 29):
        for x0, x1 in left_spans[y]:
            for x in range(x0, x1 + 1):
                mud = is_left_mud(x, y)
                on_edge = (
                    not is_in_spans(left_spans, x - 1, y)
                    or not is_in_spans(left_spans, x + 1, y)
                    or (y > 10 and not is_in_spans(left_spans, x, y - 1))
                    or not is_in_spans(left_spans, x, y + 1)
                )
                if mud:
                    if on_edge:
                        col = soil[0]
                    elif y <= 24 and x <= 7:
                        # Top plane of blunt mud-colored toe (lit from top-left)
                        if (x, y) in {(4, 23), (5, 23), (5, 22)}:
                            col = soil[5]
                        elif y <= 23 or x <= 5:
                            col = soil[4]
                        else:
                            col = soil[3]
                    elif y <= 24:
                        col = soil[3]
                    elif y == 25:
                        col = soil[3] if x <= 4 else (soil[2] if x <= 8 else soil[1])
                    elif y == 26:
                        col = soil[2] if x <= 6 else soil[1]
                    else:
                        col = soil[1]
                else:
                    if on_edge:
                        col = kuro[0]
                    elif y == 11:
                        col = kuro[0] if x >= 11 else kuro[1]
                    else:
                        dx = x - x0
                        if dx == 1:
                            col = kuro[3]
                        elif dx == 2:
                            if 13 <= y <= 17:
                                col = kuro[5] if y in (14, 15) else kuro[4]
                            elif y == 20:
                                col = kuro[4]
                            else:
                                col = kuro[3]
                        elif dx <= 4:
                            col = kuro[1] if y == 19 else kuro[2]
                        else:
                            col = kuro[1]
                put_px(img, x, y, col)

    # Render Right Boot lower (tarred shaft + blunt mud-colored toe, top-left lighting)
    for y in range(10, 29):
        for x0, x1 in right_spans[y]:
            for x in range(x0, x1 + 1):
                mud = is_right_mud(x, y)
                on_edge = (
                    not is_in_spans(right_spans, x - 1, y)
                    or not is_in_spans(right_spans, x + 1, y)
                    or (y > 10 and not is_in_spans(right_spans, x, y - 1))
                    or not is_in_spans(right_spans, x, y + 1)
                )
                if mud:
                    if on_edge:
                        col = soil[0]
                    elif y <= 24:
                        # Top plane of right blunt mud toe (top-left receives brightest light)
                        if x <= 25 and y <= 23:
                            col = soil[4]
                        elif x <= 27:
                            col = soil[3]
                        else:
                            col = soil[2]
                    elif y == 25:
                        col = soil[2] if x <= 25 else soil[1]
                    else:
                        col = soil[1]
                else:
                    if on_edge:
                        col = kuro[0]
                    elif y == 11:
                        col = kuro[0] if x >= 23 else kuro[1]
                    else:
                        dx = x - x0
                        if dx == 1:
                            col = kuro[3]
                        elif dx == 2:
                            if 13 <= y <= 17:
                                col = kuro[5] if y == 14 else kuro[4]
                            elif y == 20:
                                col = kuro[4]
                            else:
                                col = kuro[3]
                        elif dx <= 4:
                            col = kuro[1] if y == 19 else kuro[2]
                        else:
                            col = kuro[1]
                put_px(img, x, y, col)

    # Wide ochre cuffs with 3/4 top planes and dark boot openings
    def draw_cuff(cx0: int) -> None:
        # cx0 is left edge of 12px wide cuff (3 for left boot, 17 for right boot)
        cuff_rows = {
            2: (cx0 + 3, cx0 + 8),
            3: (cx0 + 1, cx0 + 10),
            4: (cx0, cx0 + 11),
            5: (cx0, cx0 + 11),
            6: (cx0, cx0 + 11),
            7: (cx0, cx0 + 11),
            8: (cx0, cx0 + 11),
            9: (cx0, cx0 + 11),
            10: (cx0 + 1, cx0 + 10),
            11: (cx0 + 2, cx0 + 9),
        }

        def in_cuff(px: int, py: int) -> bool:
            if py not in cuff_rows:
                return False
            a, b = cuff_rows[py]
            return a <= px <= b

        for y, (a, b) in cuff_rows.items():
            for x in range(a, b + 1):
                lx = x - cx0
                edge = (
                    not in_cuff(x - 1, y)
                    or not in_cuff(x + 1, y)
                    or not in_cuff(x, y - 1)
                    or not in_cuff(x, y + 1)
                )
                if edge:
                    put_px(img, x, y, yellow[0])
                    continue

                # Dark interior opening on top 3/4 plane (y=4..6)
                if y == 4 and 3 <= lx <= 8:
                    put_px(img, x, y, ink[0] if lx <= 6 else ink[1])
                elif y == 5 and 2 <= lx <= 9:
                    if lx <= 6:
                        put_px(img, x, y, ink[0])
                    elif lx <= 8:
                        put_px(img, x, y, ink[1])
                    else:
                        put_px(img, x, y, yellow[0])
                elif y == 6 and 3 <= lx <= 8:
                    put_px(img, x, y, ink[0] if lx <= 6 else yellow[0])
                elif y == 3:
                    put_px(img, x, y, yellow[4] if lx <= 6 else yellow[3])
                elif y in (4, 5, 6):
                    # Rim walls around dark opening
                    if lx <= 2:
                        put_px(img, x, y, yellow[4])
                    elif lx >= 9:
                        put_px(img, x, y, yellow[2] if lx == 9 else yellow[1])
                    else:
                        put_px(img, x, y, yellow[3])
                elif y == 7:
                    # Front top rim lip above cuff fold crease
                    if lx <= 3:
                        put_px(img, x, y, yellow[4])
                    elif lx <= 7:
                        put_px(img, x, y, yellow[3])
                    elif lx <= 9:
                        put_px(img, x, y, yellow[2])
                    else:
                        put_px(img, x, y, yellow[1])
                else:
                    # Wide folded ochre cuff outer face (y=8..10)
                    if lx <= 2:
                        col = yellow[3]
                    elif lx <= 4:
                        col = yellow[4] if y in (8, 9) else yellow[3]
                    elif lx <= 7:
                        col = yellow[2]
                    else:
                        col = yellow[1]
                    # Subtle stitched fold seam accent
                    if y == 8 and lx in (5, 6):
                        col = yellow[1]
                    elif y == 9 and lx == 8:
                        col = yellow[0]
                    put_px(img, x, y, col)

    draw_cuff(3)
    draw_cuff(17)
    return img


def draw_cylinder_segment(
    img: Image.Image,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    r1: float,
    r2: float,
    ramp: list[tuple[int, int, int, int]],
    front_cap: bool = False,
    grain_seed: int = 0,
) -> None:
    w, h = img.size
    pad = int(max(r1, r2)) + 3
    min_x = max(0, int(min(x1, x2)) - pad)
    max_x = min(w - 1, int(max(x1, x2)) + pad)
    min_y = max(0, int(min(y1, y2)) - pad)
    max_y = min(h - 1, int(max(y1, y2)) + pad)

    for py in range(min_y, max_y + 1):
        for px in range(min_x, max_x + 1):
            d, t, cx, cy = dist_to_segment(px + 0.0, py + 0.0, x1, y1, x2, y2)
            r = r1 + (r2 - r1) * t
            if d <= r:
                if d >= r - 0.92:
                    put_px(img, px, py, ramp[0])
                else:
                    nx = (px - cx) / max(0.5, r - 0.8)
                    ny = (py - cy) / max(0.5, r - 0.8)
                    light = nx * (-0.62) + ny * (-0.78)
                    grain = ((px * 3 + py * 5 + grain_seed) % 7 == 0)
                    max_idx = len(ramp) - 1
                    if light > 0.38:
                        idx = max_idx if not grain else max_idx - 1
                    elif light > -0.05:
                        idx = max_idx - 1 if not grain else max_idx - 2
                    elif light > -0.45:
                        idx = max(2, max_idx - 2)
                    else:
                        idx = 1
                    put_px(img, px, py, ramp[idx])

    if front_cap:
        cr = max(1.5, r2 - 0.15)
        for py in range(max(0, int(y2 - cr - 2)), min(h, int(y2 + cr + 3))):
            for px in range(max(0, int(x2 - cr - 2)), min(w, int(x2 + cr + 3))):
                dx = px - x2
                dy = py - y2
                ed = math.hypot(dx, dy * 1.05)
                if ed <= cr:
                    if ed >= cr - 0.88:
                        put_px(img, px, py, ramp[0])
                    elif ed <= 0.65:
                        put_px(img, px, py, ramp[max(2, len(ramp) - 3)])
                    else:
                        lit = (-dx - dy) > 0
                        put_px(img, px, py, ramp[len(ramp) - 1 if lit else len(ramp) - 2])


def draw_bank_travois() -> Image.Image:
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    straw = PAL["straw"]  # Pale blond ash poles
    wood = PAL["wood"]    # Thick dark hardwood crossbars beneath sling
    cha = PAL["cha"]      # Warm rawhide cargo sling & lashings
    sh_dark = PAL["asphalt"][0]
    sh_soft = PAL["pavement"][0]

    def left_pole(t: float) -> tuple[float, float]:
        return (7.0 + 15.0 * t, 5.0 + 23.5 * t)

    def right_pole(t: float) -> tuple[float, float]:
        return (7.0 + 36.5 * t, 5.0 + 17.0 * t)

    crossbars = [
        (0.30, 3.2),
        (0.50, 3.4),
        (0.70, 3.6),
    ]

    bar_segments: list[tuple[float, float, float, float]] = []
    for t_bar, ext in crossbars:
        lx, ly = left_pole(t_bar)
        rx, ry = right_pole(t_bar)
        vx = rx - lx
        vy = ry - ly
        vlen = math.hypot(vx, vy)
        ux, uy = vx / vlen, vy / vlen
        bar_segments.append((lx - ux * ext, ly - uy * ext, rx + ux * ext, ry + uy * ext))

    # Ground contact shadow beneath crossbars, poles, and cargo sling
    lx0, ly0 = left_pole(-0.07)
    lx1, ly1 = left_pole(1.0)
    rx0, ry0 = right_pole(-0.07)
    rx1, ry1 = right_pole(1.0)

    for py in range(0, 32):
        for px in range(0, 48):
            sx = px - 1.0
            sy = py - 1.8
            d_lp, _, _, _ = dist_to_segment(sx, sy, lx0, ly0, lx1, ly1)
            d_rp, _, _, _ = dist_to_segment(sx, sy, rx0, ry0, rx1, ry1)
            min_d = min(d_lp, d_rp)
            for bx1, by1, bx2, by2 in bar_segments:
                db, _, _, _ = dist_to_segment(sx, sy, bx1, by1, bx2, by2)
                if db < min_d:
                    min_d = db
            if min_d <= 2.15:
                put_px(img, px, py, sh_dark if min_d <= 1.35 else sh_soft)

    # Extra soft shadow under sagging belly of rawhide sling
    for py in range(11, 24):
        for px in range(12, 34):
            # Barycentric check inside sling triangle
            ax, ay = 7.0, 5.0
            v0x, v0y = lx1 - ax, ly1 - ay
            v1x, v1y = rx1 - ax, ry1 - ay
            v2x, v2y = (px - 1.0) - ax, (py - 2.2) - ay
            den = v0x * v1y - v1x * v0y
            a_u = (v2x * v1y - v1x * v2y) / den
            b_v = (v0x * v2y - v2x * v0y) / den
            t_est = a_u + b_v
            if a_u > 0.04 and b_v > 0.04 and 0.30 <= t_est <= 0.70:
                if img.getpixel((px, py))[3] == 0:
                    put_px(img, px, py, sh_soft)

    # 1. Draw thick dark-wood crossbars BENEATH the sling and poles
    for idx, (bx1, by1, bx2, by2) in enumerate(bar_segments):
        draw_cylinder_segment(
            img,
            bx2,
            by2,
            bx1,
            by1,
            1.95,
            2.15,
            wood,
            front_cap=True,
            grain_seed=idx * 5,
        )

    # 2. Draw rawhide cargo sling stretched between the poles above the crossbars
    # Leaving a small lacing gap next to the poles and letting Crossbar 3 protrude visibly in front
    ax, ay = 7.0, 5.0
    v0x, v0y = lx1 - ax, ly1 - ay
    v1x, v1y = rx1 - ax, ry1 - ay
    den = v0x * v1y - v1x * v0y

    sling_mask: set[tuple[int, int]] = set()
    sling_coords: dict[tuple[int, int], tuple[float, float]] = {}

    for py in range(7, 26):
        for px in range(9, 36):
            # Slight downward sag in the middle of the rawhide sling
            v2x, v2y = px - ax, py - ay
            a_u = (v2x * v1y - v1x * v2y) / den
            b_v = (v0x * v2y - v2x * v0y) / den
            t_raw = a_u + b_v
            if t_raw <= 0.15:
                continue
            s = b_v / t_raw  # 0 at left pole, 1 at right pole
            sag = 4.0 * s * (1.0 - s)
            t_adj = t_raw - 0.032 * sag

            # Inset from pole centerlines so lacing gaps show crossbars beneath
            margin = 0.21 - 0.08 * min(1.0, (t_adj - 0.25) / 0.45)
            if 0.285 <= t_adj <= 0.665 and margin <= s <= (1.0 - margin):
                sling_mask.add((px, py))
                sling_coords[(px, py)] = (t_adj, s)

    for (px, py) in sling_mask:
        t_adj, s = sling_coords[(px, py)]
        on_border = (
            (px - 1, py) not in sling_mask
            or (px + 1, py) not in sling_mask
            or (px, py - 1) not in sling_mask
            or (px, py + 1) not in sling_mask
        )
        if on_border:
            # Dark rawhide outline on bottom-front edge, bright rawhide rolled rim on top/inner edge
            if (px, py + 1) not in sling_mask or (px - 1, py) not in sling_mask:
                put_px(img, px, py, cha[0])
            else:
                put_px(img, px, py, cha[6])
        else:
            near_front = t_adj > 0.625
            near_back = t_adj < 0.325
            over_mid_bar = abs(t_adj - 0.495) < 0.032
            # Concave bowl shading: top-left inner wall shaded, bottom-right bowl lit, tension ridge over mid crossbar
            bowl_light = (s - 0.38) * 0.8 + (t_adj - 0.44) * 1.1
            tex = ((px * 5 + py * 3) % 6 == 0)
            if near_front:
                col = cha[6] if s > 0.35 else cha[5]
            elif near_back:
                col = cha[2] if s < 0.5 else cha[3]
            elif over_mid_bar:
                col = cha[6] if s > 0.42 else cha[5]
            elif bowl_light > 0.20:
                col = cha[6] if not tex else cha[5]
            elif bowl_light > -0.04:
                col = cha[5] if not tex else cha[4]
            elif bowl_light > -0.22:
                col = cha[4] if not tex else cha[3]
            else:
                col = cha[3] if not tex else cha[2]
            put_px(img, px, py, col)

    # Rawhide thongs lacing the sling edges across the gap to both ash poles
    for t_lace in (0.31, 0.39, 0.47, 0.55, 0.63):
        lx, ly = left_pole(t_lace)
        rx, ry = right_pole(t_lace)
        mx = 0.5 * (lx + rx)
        my = 0.5 * (ly + ry) + 0.8
        for step in (0.14, 0.22, 0.29):
            px_l = round(lx + (mx - lx) * step)
            py_l = round(ly + (my - ly) * step)
            put_px(img, px_l, py_l, cha[6] if step > 0.18 else cha[1])
            px_r = round(rx + (mx - rx) * step)
            py_r = round(ry + (my - ry) * step)
            put_px(img, px_r, py_r, cha[6] if step > 0.18 else cha[1])

    # 3. Draw two long pale ash poles in a narrow V with bare tips projecting toward viewer
    draw_cylinder_segment(img, rx0, ry0, rx1, ry1, 1.95, 1.75, straw, front_cap=True, grain_seed=3)
    draw_cylinder_segment(img, lx0, ly0, lx1, ly1, 1.95, 1.75, straw, front_cap=True, grain_seed=9)

    # Rawhide lashing bindings at the narrow V apex and crossbar joints (leaving tips bare)
    def draw_lashing_knot(cx: float, cy: float, rx_k: float) -> None:
        ix, iy = round(cx), round(cy)
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                d = math.hypot(dx, dy)
                if d <= rx_k:
                    if d >= rx_k - 0.75:
                        put_px(img, ix + dx, iy + dy, cha[0])
                    elif dx + dy <= 0:
                        put_px(img, ix + dx, iy + dy, cha[5] if (dx == 0 and dy == -1) else cha[4])
                    else:
                        put_px(img, ix + dx, iy + dy, cha[2])

    draw_lashing_knot(7.2, 5.2, 2.2)
    for t_tie in (0.30, 0.70):
        lx, ly = left_pole(t_tie)
        rx, ry = right_pole(t_tie)
        draw_lashing_knot(lx, ly, 1.65)
        draw_lashing_knot(rx, ry, 1.65)

    return img


def draw_camp_signal_horn() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    copper = PAL["orange"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    ink = PAL["ink"]
    sh_dark = PAL["asphalt"][0]
    sh_soft = PAL["pavement"][0]

    # 1. Soft opaque contact shadow beneath low cradle and overhanging bell
    for y, x0, x1 in [
        (28, 4, 28),
        (29, 5, 28),
        (30, 6, 11),
        (30, 12, 20),
        (30, 21, 26),
    ]:
        fill_span(img, y, x0, x1, sh_soft)
    for y, x0, x1 in [
        (28, 6, 26),
        (29, 6, 26),
        (30, 13, 19),
    ]:
        fill_span(img, y, x0, x1, sh_dark)

    # 2. Back inner prongs of the low forked wooden cradle (behind the copper loop)
    def draw_wood_block(x0: int, y0: int, x1: int, y1: int, lit_bias: int = 0) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if x in (x0, x1) or y in (y0, y1):
                    put_px(img, x, y, wood[0])
                else:
                    if y == y0 + 1:
                        idx = min(5, 4 + lit_bias)
                    elif x <= (x0 + x1) // 2:
                        idx = max(1, 3 + lit_bias)
                    else:
                        idx = max(1, 2 + lit_bias)
                    put_px(img, x, y, wood[idx])

    draw_wood_block(8, 17, 11, 24, lit_bias=-1)
    draw_wood_block(20, 17, 23, 24, lit_bias=-1)

    # Low wooden cradle base beam (3/4 top face y=24..25 + front timber face y=26..28 + carved feet y=29)
    for y in range(24, 30):
        for x in range(5, 27):
            if y == 29 and not (6 <= x <= 10 or 21 <= x <= 25):
                continue
            is_edge = (
                x in (5, 26)
                or y == 24
                or (y == 28 and not (6 <= x <= 10 or 21 <= x <= 25))
                or y == 29
                or (y == 29 and x in (6, 10, 21, 25))
            )
            if is_edge:
                put_px(img, x, y, wood[0])
            elif y == 25:
                # Top plane of base beam (shaded in center under bell, lit on left/right)
                if 10 <= x <= 21:
                    put_px(img, x, y, wood[2] if x <= 13 else wood[1])
                elif x < 10:
                    put_px(img, x, y, wood[5] if x <= 7 else wood[4])
                else:
                    put_px(img, x, y, wood[4] if x <= 23 else wood[3])
            else:
                # Front face of sturdy wooden base beam with horizontal timber grain
                in_bell_shadow = 11 <= x <= 21
                grain = (x + y * 2) % 5 == 0
                if in_bell_shadow:
                    put_px(img, x, y, wood[1] if y == 27 or grain else wood[2])
                elif x < 11:
                    put_px(img, x, y, wood[4] if (y == 26 and not grain) else wood[3])
                else:
                    put_px(img, x, y, wood[3] if (y == 26 and not grain) else wood[2])

    # Fix foot vertical side outlines at y=28..29
    for fx in (6, 10, 21, 25):
        put_px(img, fx, 29, wood[0])

    # 3. Broad loop of hammered copper + upward-turned mouthpiece lead-pipe
    def render_hammered_path(nodes: list[tuple[float, float, float]]) -> None:
        # Collect closest tube sample for all pixels covered by this path
        best: dict[tuple[int, int], tuple[float, float, float, float, float]] = {}
        for i in range(len(nodes) - 1):
            x1, y1, r1 = nodes[i]
            x2, y2, r2 = nodes[i + 1]
            pad = int(max(r1, r2)) + 2
            x_min = max(0, int(min(x1, x2)) - pad)
            x_max = min(31, int(max(x1, x2)) + pad)
            y_min = max(0, int(min(y1, y2)) - pad)
            y_max = min(31, int(max(y1, y2)) + pad)
            for py in range(y_min, y_max + 1):
                for px in range(x_min, x_max + 1):
                    d, t, cx, cy = dist_to_segment(px, py, x1, y1, x2, y2)
                    r = r1 + (r2 - r1) * t
                    if d <= r:
                        margin = r - d
                        prev = best.get((px, py))
                        if prev is None or margin > prev[0]:
                            best[(px, py)] = (margin, d, r, cx, cy)

        for (px, py), (margin, d, r, cx, cy) in best.items():
            on_outline = (
                margin < 0.88
                or (px - 1, py) not in best
                or (px + 1, py) not in best
                or (px, py - 1) not in best
                or (px, py + 1) not in best
            )
            if on_outline:
                put_px(img, px, py, copper[0])
            else:
                nx = (px - cx) / max(0.6, r - 0.75)
                ny = (py - cy) / max(0.6, r - 0.75)
                light = nx * (-0.65) + ny * (-0.76)
                # 2x2 planished facets give unmistakable hammered copper texture
                facet = ((px // 2) + (py // 2) + ((px + py) % 3 == 0)) % 2
                if light > 0.45:
                    idx = 5 if facet == 0 else 4
                elif light > 0.05:
                    idx = 4 if facet == 0 else 3
                elif light > -0.38:
                    idx = 3 if facet == 0 else 2
                else:
                    idx = 1 if facet == 0 else 2
                put_px(img, px, py, copper[idx])

    # Lead-pipe curving from upward mouthpiece (upper-left) down into bottom of loop
    lead_pipe_nodes = [
        (4.5, 9.5, 1.55),
        (4.7, 13.5, 1.65),
        (6.4, 17.2, 1.80),
        (10.2, 19.6, 1.95),
        (14.5, 20.2, 2.05),
    ]
    render_hammered_path(lead_pipe_nodes)

    # Short mouthpiece turned straight UPWARD at x=3..6, y=3..9
    # Top outline & 3/4 upward-facing cup rim with dark bore pixel
    fill_span(img, 3, 4, 5, copper[0])
    put_px(img, 3, 4, copper[0])
    put_px(img, 4, 4, copper[5])
    put_px(img, 5, 4, ink[0])     # Dark upward mouthpiece bore opening
    put_px(img, 6, 4, copper[0])

    put_px(img, 3, 5, copper[0])
    put_px(img, 4, 5, copper[5])
    put_px(img, 5, 5, copper[4])  # Lit front lip of upward cup
    put_px(img, 6, 5, copper[0])

    put_px(img, 3, 6, copper[0])
    put_px(img, 4, 6, copper[3])
    put_px(img, 5, 6, copper[2])
    put_px(img, 6, 6, copper[0])

    for y_mp in (7, 8, 9):
        put_px(img, 3, y_mp, copper[0])
        put_px(img, 4, y_mp, copper[5] if y_mp == 8 else copper[4])
        put_px(img, 5, y_mp, copper[3] if y_mp == 8 else copper[2])
        put_px(img, 6, y_mp, copper[0])

    # Main broad hammered copper loop (sweeping bottom -> right -> top arch -> left-front bell neck)
    # Leaves a wide open hole around x=12..22, y=8..14
    main_loop_nodes = [
        (11.5, 19.8, 2.05),
        (16.8, 20.2, 2.15),
        (21.8, 18.8, 2.25),
        (25.0, 15.2, 2.35),
        (25.6, 11.0, 2.40),
        (23.6, 7.2, 2.45),
        (19.5, 5.0, 2.50),
        (14.6, 4.9, 2.50),
        (10.6, 6.9, 2.55),
        (9.0, 10.6, 2.65),
        (9.8, 14.4, 3.00),
        (12.5, 17.5, 3.85),
    ]
    render_hammered_path(main_loop_nodes)

    # Decorative copper ferrule band on top arch (x=16..17, y=3..7)
    for y_f in range(3, 8):
        if img.getpixel((16, y_f))[3] == 255:
            if y_f in (3, 7):
                put_px(img, 16, y_f, copper[0])
            elif y_f == 4:
                put_px(img, 16, y_f, copper[5])
            elif y_f == 5:
                put_px(img, 16, y_f, copper[4])
            else:
                put_px(img, 16, y_f, copper[2])

    # 4. Front outer prongs of the low forked wooden cradle (wrapping in front of lower loop curves)
    def draw_front_prong(px_left: int) -> None:
        # Sturdy 4px wide wooden prong rising from base y=25 up to y=18
        for y in range(18, 26):
            x0 = px_left
            x1 = px_left + 3
            if y == 18:
                fill_span(img, y, x0 + 1, x1 - 1, wood[0])
                continue
            for x in range(x0, x1 + 1):
                if x in (x0, x1) or (y == 19 and x in (x0, x1)):
                    put_px(img, x, y, wood[0])
                elif y == 19:
                    put_px(img, x, y, wood[5] if x == x0 + 1 else wood[4])
                else:
                    put_px(img, x, y, wood[4] if x == x0 + 1 else wood[3])

    draw_front_prong(5)
    draw_front_prong(24)

    # 5. Flared dark copper bell facing straight forward toward the viewer
    bell_cx, bell_cy = 15.5, 20.0
    rx_out, ry_out = 5.6, 5.3

    for py in range(14, 27):
        for px in range(9, 23):
            dx = (px - bell_cx) / rx_out
            dy = (py - bell_cy) / ry_out
            er = math.hypot(dx, dy)
            if er <= 1.0:
                if er >= 0.83:
                    # Outer dark copper rim outline
                    put_px(img, px, py, copper[0])
                elif er >= 0.56:
                    # Wide flared hammered copper rim
                    ang_light = (-dx * 0.65) + (-dy * 0.76)
                    facet = ((px + py) % 2 == 0)
                    if ang_light > 0.32:
                        col = copper[5] if facet else copper[4]
                    elif ang_light > -0.10:
                        col = copper[4] if facet else copper[3]
                    elif ang_light > -0.48:
                        col = copper[3] if facet else copper[2]
                    else:
                        col = copper[2] if facet else copper[1]
                    put_px(img, px, py, col)
                elif er >= 0.44:
                    # Inner bevel lip transitioning into dark bell throat (bottom-right catchlight)
                    if dx + dy > 0.25:
                        put_px(img, px, py, copper[3] if (dx > 0 and dy > 0) else copper[2])
                    else:
                        put_px(img, px, py, copper[0])
                else:
                    # Deep dark hollow bell interior
                    bore_shift = math.hypot(dx + 0.10, dy + 0.10)
                    if bore_shift < 0.30:
                        put_px(img, px, py, ink[0])
                    elif dx + dy > 0.15:
                        put_px(img, px, py, copper[0])
                    else:
                        put_px(img, px, py, darkwood[1])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Invalid image mode {img.mode}, expected RGBA")
    if img.size != expected_size:
        raise ValueError(f"Invalid image size {img.size}, expected {expected_size}")

    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color ({r}, {g}, {b}) at ({x}, {y}) is outside locked palette")


def main() -> None:
    random.seed(1337)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wading-boots", (32, 32), draw_wading_boots()),
        ("fa-bank-travois", (48, 32), draw_bank_travois()),
        ("fa-camp-signal-horn", (32, 32), draw_camp_signal_horn()),
    ]

    for sprite_id, expected_size, image in sprites:
        validate_sprite(image, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        image.save(out_path, format="PNG")


if __name__ == "__main__":
    main()