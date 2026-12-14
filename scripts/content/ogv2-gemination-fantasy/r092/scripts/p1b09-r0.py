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
    v = h.lstrip("#")
    return (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16))


RAMP_RGBA: dict[str, list[tuple[int, int, int, int]]] = {}
ALLOWED_RGB: set[tuple[int, int, int]] = set()
for _ramp, _hexes in PALETTE.items():
    _cols = []
    for _h in _hexes:
        _rgb = hex_to_rgb(_h)
        ALLOWED_RGB.add(_rgb)
        _cols.append((_rgb[0], _rgb[1], _rgb[2], 255))
    RAMP_RGBA[_ramp] = _cols


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return RAMP_RGBA[ramp][idx]


def put(px, w: int, h: int, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = rgba


def hline(px, w: int, h: int, x0: int, x1: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(px, w, h, x, y, rgba)


def vline(px, w: int, h: int, x: int, y0: int, y1: int, rgba: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        put(px, w, h, x, y, rgba)


def fill_rect(px, w: int, h: int, x0: int, y0: int, x1: int, y1: int, rgba: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(px, w, h, x, y, rgba)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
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
                raise ValueError(f"{sprite_id}: off-palette RGB ({r}, {g}, {b}) at ({x}, {y})")


def build_ravioli_board() -> Image.Image:
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    draw = ImageDraw.Draw(img)

    # Contact shadows under board, stub handles, and overhanging front pasta crimps
    hline(px, w, h, 2, 29, 12, col("ink", 0))
    hline(px, w, h, 3, 28, 13, col("asphalt", 0))
    put(px, w, h, 0, 10, col("asphalt", 0))
    put(px, w, h, 31, 10, col("asphalt", 0))

    # Short dark wooden board in 3/4 top-down view (top plane y=1..8, front face y=9..11)
    hline(px, w, h, 2, 29, 1, col("darkwood", 0))
    draw.rectangle([1, 2, 30, 11], fill=col("darkwood", 2))
    vline(px, w, h, 1, 2, 11, col("darkwood", 0))
    vline(px, w, h, 30, 2, 11, col("darkwood", 0))
    put(px, w, h, 1, 2, (0, 0, 0, 0))
    put(px, w, h, 30, 2, (0, 0, 0, 0))
    put(px, w, h, 2, 2, col("darkwood", 0))
    put(px, w, h, 29, 2, col("darkwood", 0))

    # Board top plane lighting & wood grain
    for x in range(3, 29):
        top_hi = col("darkwood", 4) if x < 21 else col("darkwood", 3)
        put(px, w, h, x, 2, top_hi)
    for y in range(3, 9):
        for x in range(2, 30):
            if x == 2:
                put(px, w, h, x, y, col("darkwood", 4) if y < 7 else col("darkwood", 3))
            elif x == 29:
                put(px, w, h, x, y, col("darkwood", 1))
            else:
                grain = 3 if ((x + y * 3) % 7 in (0, 1) and x < 23) else 2
                if y == 3 and x < 18:
                    grain = 4
                put(px, w, h, x, y, col("darkwood", grain))

    # Board stub handles on left (x=0) and right (x=31)
    put(px, w, h, 0, 4, col("darkwood", 0))
    put(px, w, h, 0, 5, col("darkwood", 4))
    put(px, w, h, 0, 6, col("darkwood", 3))
    put(px, w, h, 0, 7, col("darkwood", 2))
    put(px, w, h, 0, 8, col("darkwood", 1))
    put(px, w, h, 0, 9, col("darkwood", 0))
    put(px, w, h, 1, 5, col("darkwood", 4))
    put(px, w, h, 1, 6, col("darkwood", 3))
    put(px, w, h, 1, 7, col("darkwood", 2))
    put(px, w, h, 1, 8, col("darkwood", 1))

    put(px, w, h, 31, 4, col("darkwood", 0))
    put(px, w, h, 31, 5, col("darkwood", 3))
    put(px, w, h, 31, 6, col("darkwood", 2))
    put(px, w, h, 31, 7, col("darkwood", 1))
    put(px, w, h, 31, 8, col("darkwood", 1))
    put(px, w, h, 31, 9, col("darkwood", 0))
    put(px, w, h, 30, 5, col("darkwood", 2))
    put(px, w, h, 30, 6, col("darkwood", 2))
    put(px, w, h, 30, 7, col("darkwood", 1))
    put(px, w, h, 30, 8, col("darkwood", 1))

    # Board front face (y=9..11): lit top bevel, dark wood front thickness, bottom outline
    for x in range(2, 30):
        put(px, w, h, x, 9, col("darkwood", 4) if x < 18 else col("darkwood", 3))
        put(px, w, h, x, 10, col("darkwood", 2) if (x % 5 != 0 and x < 22) else col("darkwood", 1))
        put(px, w, h, x, 11, col("darkwood", 0))

    # Four oversized square ravioli sitting side-by-side, projecting past board front (y=11) to y=14
    rng = random.Random(101)
    starts = [2, 9, 16, 23]
    for idx, rx in enumerate(starts):
        right_bias = 1 if idx == 3 else 0

        # Cast shadow on board front & ground under projecting crimped front edge
        for dx in range(1, 6):
            put(px, w, h, rx + dx, 14, col("ink", 0))
            if dx in (2, 3, 4):
                put(px, w, h, rx + dx, 15, col("asphalt", 0))
        put(px, w, h, rx, 10, col("darkwood", 0))
        put(px, w, h, rx + 6, 10, col("darkwood", 0))

        # Rear serrated crimp teeth (y=2..3)
        for dx in (1, 3, 5):
            put(px, w, h, rx + dx, 2, col("yellow", 0))
            put(px, w, h, rx + dx, 3, col("cream", 6 - right_bias))
        for dx in (2, 4):
            put(px, w, h, rx + dx, 3, col("cream", 4))
        put(px, w, h, rx, 3, col("yellow", 0))
        put(px, w, h, rx + 6, 3, col("yellow", 0))

        # Upper pasta margin (y=4)
        put(px, w, h, rx, 4, col("yellow", 0))
        put(px, w, h, rx + 1, 4, col("cream", 6 - right_bias))
        put(px, w, h, rx + 2, 4, col("cream", 5))
        put(px, w, h, rx + 3, 4, col("cream", 5))
        put(px, w, h, rx + 4, 4, col("cream", 4))
        put(px, w, h, rx + 5, 4, col("cream", 4 - right_bias))
        put(px, w, h, rx + 6, 4, col("yellow", 0))

        # Side crimped flanges (y=5..8, dx=0,1 and dx=5,6)
        for y in range(5, 9):
            crimp_peak = (y % 2 == 1)
            put(px, w, h, rx, y, col("yellow", 0) if crimp_peak else col("cream", 0))
            put(px, w, h, rx + 1, y, col("cream", 6 - right_bias) if crimp_peak else col("cream", 4))
            put(px, w, h, rx + 5, y, col("cream", 4 - right_bias) if crimp_peak else col("cream", 3 - right_bias))
            put(px, w, h, rx + 6, y, col("yellow", 0))

        # Domed yellow center (dx=2..4, y=5..8) with top-left egg-yolk highlight & bottom-right curve
        dome_map = [
            [5, 5, 4],
            [5, 4, 3],
            [4, 3, 2],
            [3, 2, 1],
        ]
        for dy_i in range(4):
            for dx_i in range(3):
                shade = dome_map[dy_i][dx_i]
                if idx == 3 and shade == 5 and dx_i == 2:
                    shade = 4
                if rng.random() < 0.12 and shade in (3, 4):
                    shade = min(5, shade + 1)
                put(px, w, h, rx + 2 + dx_i, 5 + dy_i, col("yellow", shade))

        # Broad crimped front pasta skirt projecting beyond the front of the board (y=9..14)
        # y=9: crease below dome
        put(px, w, h, rx, 9, col("yellow", 0))
        put(px, w, h, rx + 1, 9, col("cream", 5 - right_bias))
        put(px, w, h, rx + 2, 9, col("cream", 3))
        put(px, w, h, rx + 3, 9, col("cream", 4))
        put(px, w, h, rx + 4, 9, col("cream", 3))
        put(px, w, h, rx + 5, 9, col("cream", 3 - right_bias))
        put(px, w, h, rx + 6, 9, col("yellow", 0))

        # y=10..12: broad fork-crimped flutes hanging past the board front
        for y in (10, 11, 12):
            step = 1 if y == 12 else 0
            put(px, w, h, rx, y, col("yellow", 0))
            put(px, w, h, rx + 1, y, col("cream", max(3, 6 - right_bias - step)))
            put(px, w, h, rx + 2, y, col("cream", max(2, 3 - step)))
            put(px, w, h, rx + 3, y, col("cream", max(3, 5 - right_bias - step)))
            put(px, w, h, rx + 4, y, col("cream", max(2, 3 - step)))
            put(px, w, h, rx + 5, y, col("cream", max(2, 4 - right_bias - step)))
            put(px, w, h, rx + 6, y, col("yellow", 0))

        # y=13..14: serrated front crimped teeth projecting out in front
        for dx in (0, 2, 4, 6):
            put(px, w, h, rx + dx, 13, col("yellow", 0))
        for dx in (1, 3, 5):
            tooth_col = col("cream", 5 - right_bias) if dx == 1 else col("cream", 4 - right_bias)
            put(px, w, h, rx + dx, 13, tooth_col)
            put(px, w, h, rx + dx, 14, col("yellow", 0))

    return img


def draw_whole_purple_potato(
    px,
    w: int,
    h: int,
    p0: tuple[float, float],
    p1: tuple[float, float],
    r_mid: float,
    arch_y: float,
    dimples: list[tuple[int, int]],
    tip_whisker: tuple[int, int],
) -> None:
    samples = []
    steps = 48
    for i in range(steps + 1):
        t = i / steps
        bx = p0[0] + (p1[0] - p0[0]) * t
        by = p0[1] + (p1[1] - p0[1]) * t + arch_y * math.sin(math.pi * t)
        rad = r_mid * (math.sin(math.pi * t) ** 0.56) + 0.55
        samples.append((t, bx, by, rad))

    inside: dict[tuple[int, int], tuple[float, float, float, float]] = {}
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            best_ratio = 999.0
            best_info = None
            for t, bx, by, rad in samples:
                dx = x - bx
                dy = y - by
                d = math.hypot(dx, dy)
                ratio = d / rad
                if ratio < best_ratio:
                    best_ratio = ratio
                    best_info = (ratio, dx / rad, dy / rad, t)
            if best_info is not None and best_ratio <= 1.0:
                inside[(x, y)] = best_info

    for (x, y), (ratio, sx, sy, _t) in inside.items():
        is_edge = any(
            (x + ox, y + oy) not in inside for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            edge_col = col("pink", 0) if (sx + sy < -0.25) else col("rooftile", 0)
            put(px, w, h, x, y, edge_col)
        else:
            nz = math.sqrt(max(0.0, 1.0 - min(1.0, ratio * ratio)))
            dot = -0.56 * sx - 0.68 * sy + 0.47 * nz
            if dot > 0.72:
                c_px = col("pink", 4)
            elif dot > 0.50:
                c_px = col("pink", 3)
            elif dot > 0.24:
                c_px = col("pink", 2)
            elif dot > 0.02:
                c_px = col("rooftile", 2)
            elif dot > -0.22:
                c_px = col("pink", 1)
            else:
                c_px = col("rooftile", 1)
            put(px, w, h, x, y, c_px)

    for dx_p, dy_p in dimples:
        if (dx_p, dy_p) in inside:
            put(px, w, h, dx_p, dy_p, col("pink", 0))
    put(px, w, h, tip_whisker[0], tip_whisker[1], col("straw", 2))


def build_sweet_potato_basket() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # 1. Soft opaque contact shadow under the reed basket
    for y in range(24, 30):
        for x in range(4, 28):
            nx = (x - 15.5) / 11.5
            ny = (y - 26.8) / 2.6
            d = math.hypot(nx, ny)
            if d <= 0.74:
                put(px, w, h, x, y, col("darkwood", 0))
            elif d <= 1.0:
                put(px, w, h, x, y, col("soil", 0))

    # 2. Back rim and dark woven interior of the low reed basket
    cx_b, cy_b = 15.5, 14.0
    rx_b, ry_b = 13.5, 5.5
    for y in range(8, 21):
        for x in range(2, 30):
            nx = (x - cx_b) / rx_b
            ny = (y - cy_b) / ry_b
            d = math.hypot(nx, ny)
            if d <= 1.04:
                if d >= 0.93:
                    put(px, w, h, x, y, col("straw", 0))
                elif d >= 0.76 and y <= 14:
                    twist = (x + y) % 3
                    if x < 16:
                        s_idx = 4 if twist == 0 else (3 if twist == 1 else 2)
                    else:
                        s_idx = 3 if twist == 0 else (2 if twist == 1 else 1)
                    put(px, w, h, x, y, col("straw", s_idx))
                else:
                    weave = col("straw", 1) if ((x + y) % 3 == 0 and y < 14) else col("straw", 0)
                    if y >= 14:
                        weave = col("soil", 0)
                    put(px, w, h, x, y, weave)

    # 3. Two whole purple sweet potatoes nestled in the back of the basket
    draw_whole_purple_potato(
        px,
        w,
        h,
        p0=(14.5, 14.0),
        p1=(28.0, 5.5),
        r_mid=4.6,
        arch_y=-1.2,
        dimples=[(20, 7), (23, 9), (25, 6)],
        tip_whisker=(29, 5),
    )
    draw_whole_purple_potato(
        px,
        w,
        h,
        p0=(3.5, 5.5),
        p1=(17.5, 14.0),
        r_mid=4.7,
        arch_y=-1.2,
        dimples=[(7, 6), (10, 8), (13, 10)],
        tip_whisker=(2, 5),
    )

    # 4. Low reed basket front woven wall & braided front rim (y=14..27)
    def basket_hw(yv: int) -> float:
        ty = max(0.0, (yv - 14.0) / 13.0)
        return 13.5 * math.sqrt(max(0.0, 1.0 - 0.82 * (ty ** 1.75)))

    def front_rim_top(xv: int) -> int:
        ux = max(-1.0, min(1.0, (xv - 15.5) / 13.5))
        return int(round(14.0 + 4.8 * math.sqrt(max(0.0, 1.0 - ux * ux))))

    basket_front_pixels: set[tuple[int, int]] = set()
    for y in range(14, 28):
        hw = basket_hw(y)
        for x in range(2, 30):
            if abs(x - 15.5) <= hw and y >= front_rim_top(x):
                basket_front_pixels.add((x, y))

    for x, y in basket_front_pixels:
        rt = front_rim_top(x)
        is_bottom_or_side = (
            y == 27
            or (x - 1, y) not in basket_front_pixels
            or (x + 1, y) not in basket_front_pixels
            or (x, y + 1) not in basket_front_pixels
        )
        lx = (x - 15.5) / 13.5
        if is_bottom_or_side and y > rt + 1:
            put(px, w, h, x, y, col("straw", 0))
        elif y == rt:
            put(px, w, h, x, y, col("straw", 0))
        elif y in (rt + 1, rt + 2):
            twist = (x + y) % 3
            if lx < -0.25:
                base = 5 if (y == rt + 1 and twist != 2) else 4
            elif lx < 0.35:
                base = 4 if (y == rt + 1 and twist == 0) else 3
            else:
                base = 3 if (y == rt + 1 and twist == 0) else 2
            if abs(x - 15.5) > basket_hw(y) - 1.1:
                base = 0
            put(px, w, h, x, y, col("straw", base))
        elif y == rt + 3:
            put(px, w, h, x, y, col("straw", 1 if lx < 0.2 else 0))
        else:
            row = (y - 15) // 2
            sub = (y - 15) % 2
            if lx < -0.35:
                base = 4
            elif lx < 0.20:
                base = 3
            elif lx < 0.65:
                base = 2
            else:
                base = 1
            stitch = ((x + row * 2) % 4 == 0)
            shade = base
            if sub == 1:
                shade = max(1, base - 1)
            elif stitch:
                shade = min(5, base + 1)
            put(px, w, h, x, y, col("straw", shade))

    # 5. One split sweet potato in front whose bright golden flesh faces forward over the rim
    # Cast shadow from overhanging split potato onto front reed basket wall
    for y in range(21, 25):
        for x in range(8, 24):
            nx = (x - 15.5) / 7.8
            ny = (y - 22.5) / 2.2
            if math.hypot(nx, ny) <= 1.0 and (x, y) in basket_front_pixels:
                put(px, w, h, x, y, col("straw", 0))

    # Outer purple skin body of the split tuber resting across the front rim (x=5..26, y=10..23)
    skin_pixels: set[tuple[int, int]] = set()
    for y in range(10, 24):
        for x in range(5, 27):
            # Slight center cleft at top (split open lengthwise/diagonally forward)
            cleft = 1.1 * math.exp(-(((x - 15.5) / 1.8) ** 2)) if y < 15 else 0.0
            nx = (x - 15.5) / 10.2
            ny = (y - (16.5 + cleft)) / 6.2
            # Taper tuber tips on far left and far right
            taper_y = 0.25 * (nx * nx)
            d = math.hypot(nx, ny + taper_y)
            if d <= 1.0:
                skin_pixels.add((x, y))

    for x, y in skin_pixels:
        is_edge = any(
            (x + ox, y + oy) not in skin_pixels for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(px, w, h, x, y, col("pink", 0) if (x + y < 28) else col("rooftile", 0))
        else:
            lx = (x - 15.5) / 10.0
            ly = (y - 15.5) / 6.0
            if ly < -0.35 and lx < 0.25:
                put(px, w, h, x, y, col("pink", 4) if lx < -0.2 else col("pink", 3))
            elif lx < 0.15 and ly < 0.2:
                put(px, w, h, x, y, col("pink", 2))
            elif lx < 0.55:
                put(px, w, h, x, y, col("rooftile", 2))
            else:
                put(px, w, h, x, y, col("rooftile", 1))

    # Forward-facing bright golden flesh cut/split plane projecting over the front rim (x=8..23, y=13..22)
    flesh_pixels: dict[tuple[int, int], float] = {}
    for y in range(13, 23):
        for x in range(7, 25):
            # Subtle V-split notch at top center (x=15.5) where the potato splits open
            notch = 1.15 * math.exp(-(((x - 15.5) / 1.6) ** 2)) if y < 16 else 0.0
            nx = (x - 15.5) / 8.0
            ny = (y - (17.7 + notch * 0.65)) / 4.6
            d = math.hypot(nx, ny)
            if d <= 1.0 and (x, y) in skin_pixels:
                flesh_pixels[(x, y)] = d

    for (x, y), d in flesh_pixels.items():
        is_rind = any(
            (x + ox, y + oy) not in flesh_pixels for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        lx = (x - 15.5) / 8.0
        ly = (y - 17.5) / 4.6
        if is_rind:
            # Crisp thin purple-red inner rind framing the golden flesh
            rind_col = col("rooftile", 2) if (lx + ly < 0.1) else col("pink", 1)
            if ly > 0.55:
                rind_col = col("rooftile", 0)
            put(px, w, h, x, y, rind_col)
        elif d > 0.78:
            # Warm golden-orange outer flesh ring
            ring_col = col("orange", 4) if (lx + ly < 0.0) else col("yellow", 3)
            if lx + ly > 0.65:
                ring_col = col("orange", 3)
            put(px, w, h, x, y, ring_col)
        else:
            # Vibrant bright golden sweet potato interior with natural split cleft ridge at x=15..16
            if x == 15 and 14 <= y <= 20:
                put(px, w, h, x, y, col("orange", 4) if y >= 17 else col("yellow", 3))
            elif x == 16 and 14 <= y <= 19:
                put(px, w, h, x, y, col("yellow", 5))
            elif lx + ly < -0.28:
                put(px, w, h, x, y, col("yellow", 5))
            elif lx + ly < 0.38:
                put(px, w, h, x, y, col("yellow", 4))
            elif lx + ly < 0.75:
                put(px, w, h, x, y, col("yellow", 3))
            else:
                put(px, w, h, x, y, col("orange", 3))

    # Extra moist golden highlights on both split lobes
    put(px, w, h, 11, 16, col("yellow", 5))
    put(px, w, h, 12, 16, col("yellow", 5))
    put(px, w, h, 12, 17, col("yellow", 5))
    put(px, w, h, 18, 16, col("yellow", 5))
    put(px, w, h, 19, 16, col("yellow", 5))

    return img


def draw_spoked_wheel(px, w: int, h: int, cx: int, cy: int, dark_shift: int = 0) -> None:
    for dy in range(-6, 7):
        for dx in range(-6, 7):
            r = math.hypot(dx, dy)
            x, y = cx + dx, cy + dy
            if 5.25 <= r <= 6.45:
                # Outer steel tire
                if dx + dy < -2:
                    s_i = max(0, 2 - dark_shift)
                elif dx + dy < 2:
                    s_i = max(0, 1 - dark_shift)
                else:
                    s_i = 0
                put(px, w, h, x, y, col("steel", s_i))
            elif 4.05 <= r < 5.25:
                # Wooden felloe rim
                if dx + dy < -2:
                    w_i = max(1, 5 - dark_shift)
                elif dx + dy < 2:
                    w_i = max(1, 4 - dark_shift)
                else:
                    w_i = max(0, 2 - dark_shift)
                put(px, w, h, x, y, col("wood", w_i))
            elif 1.65 < r < 4.05:
                # 8 wooden spokes with open gaps between them
                on_spoke = (dx == 0) or (dy == 0) or (abs(dx) == abs(dy))
                if on_spoke:
                    w_i = max(1, (4 if (dx + dy <= 0) else 2) - dark_shift)
                    put(px, w, h, x, y, col("wood", w_i))
            elif r <= 1.65:
                # Central steel hub
                if dx == -1 and dy == -1:
                    h_i = max(2, 5 - dark_shift)
                elif dx + dy <= 0:
                    h_i = max(1, 4 - dark_shift)
                elif dx == 1 and dy == 1:
                    h_i = 0
                else:
                    h_i = max(0, 2 - dark_shift)
                put(px, w, h, x, y, col("steel", h_i))


def build_strawberry_cream_roll() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # 1. Ground contact shadows under left support legs, cart chassis, and near wheel
    hline(px, w, h, 9, 17, 29, col("ink", 0))
    hline(px, w, h, 10, 16, 30, col("asphalt", 0))
    hline(px, w, h, 18, 24, 29, col("asphalt", 1))
    hline(px, w, h, 25, 37, 30, col("ink", 0))
    hline(px, w, h, 24, 38, 31, col("asphalt", 0))
    hline(px, w, h, 26, 36, 29, col("asphalt", 0))

    # 2. Far wheel peeking behind the rear edge of the baker's cart (cx=32, cy=9)
    draw_spoked_wheel(px, w, h, cx=32, cy=9, dark_shift=1)

    # 3. Two-wheeled wooden baker's cart in 3/4 top-down view
    # Push handles on left (x=1..8)
    hline(px, w, h, 2, 8, 9, col("wood", 0))
    hline(px, w, h, 2, 8, 10, col("wood", 5))
    hline(px, w, h, 2, 8, 11, col("wood", 3))
    hline(px, w, h, 2, 8, 12, col("wood", 0))

    hline(px, w, h, 2, 8, 17, col("wood", 0))
    hline(px, w, h, 2, 8, 18, col("wood", 6))
    hline(px, w, h, 2, 8, 19, col("wood", 4))
    hline(px, w, h, 2, 8, 20, col("wood", 0))

    # Wooden grip dowel connecting the two push handles (x=1..3, y=10..19)
    vline(px, w, h, 1, 10, 19, col("wood", 0))
    for y in range(10, 20):
        put(px, w, h, 2, y, col("wood", 6 if y < 15 else 5))
        if 11 <= y <= 18:
            put(px, w, h, 3, y, col("wood", 3 if y < 16 else 2))
            if 12 <= y <= 17:
                put(px, w, h, 4, y, col("wood", 0))

    # Far wooden support leg (x=14..16, y=22..27)
    fill_rect(px, w, h, 14, 22, 16, 27, col("wood", 1))
    vline(px, w, h, 14, 22, 27, col("wood", 0))
    vline(px, w, h, 16, 22, 27, col("wood", 0))
    hline(px, w, h, 14, 16, 27, col("wood", 0))

    # Near wooden support leg + diagonal brace (x=10..15, y=22..29)
    for step in range(4):
        put(px, w, h, 13 + step, 25 - step, col("wood", 3))
        put(px, w, h, 13 + step, 26 - step, col("wood", 0))
    fill_rect(px, w, h, 10, 22, 13, 29, col("wood", 0))
    vline(px, w, h, 11, 22, 27, col("wood", 5))
    vline(px, w, h, 12, 22, 27, col("wood", 3))
    put(px, w, h, 11, 28, col("steel", 3))
    put(px, w, h, 12, 28, col("steel", 2))

    # Cart rear low rail (x=8..45, y=8..10)
    hline(px, w, h, 8, 45, 8, col("wood", 0))
    for x in range(9, 45):
        put(px, w, h, x, 9, col("wood", 5 if x < 34 else 4))
        put(px, w, h, x, 10, col("wood", 2))

    # Cart top wooden deck plane (x=9..44, y=11..18)
    for y in range(11, 19):
        for x in range(9, 45):
            if y in (13, 16):
                c_w = col("wood", 3 if x < 32 else 2)
            else:
                c_w = col("wood", 5 if (x < 26 and (x + y) % 7 != 0) else 4)
                if x > 38:
                    c_w = col("wood", 3)
            put(px, w, h, x, y, c_w)

    # Cart front wooden side apron & undercarriage beam (x=8..45, y=18..23)
    hline(px, w, h, 8, 45, 18, col("wood", 6))
    for x in range(9, 45):
        if x > 34:
            put(px, w, h, x, 18, col("wood", 5))
        put(px, w, h, x, 19, col("wood", 4 if x < 34 else 3))
        put(px, w, h, x, 20, col("wood", 3 if x < 34 else 2))
        put(px, w, h, x, 21, col("wood", 2 if x < 34 else 1))
        put(px, w, h, x, 22, col("wood", 0))
    hline(px, w, h, 14, 41, 23, col("darkwood", 1))
    hline(px, w, h, 21, 39, 24, col("darkwood", 0))

    # Cart left and right end posts + steel corner brackets
    vline(px, w, h, 8, 8, 22, col("wood", 0))
    vline(px, w, h, 9, 9, 21, col("wood", 5))
    vline(px, w, h, 45, 8, 22, col("wood", 0))
    vline(px, w, h, 44, 9, 21, col("wood", 2))
    for bx in (9, 10, 43, 44):
        put(px, w, h, bx, 19, col("steel", 3 if bx < 20 else 2))
        put(px, w, h, bx, 21, col("steel", 1))

    # Crisp kinari baker's parchment/linen liner on the cart deck under the sponge roll
    for y in range(11, 19):
        for x in range(11, 41):
            if (x == 11 and y in (11, 18)) or (x == 40 and y in (11, 18)):
                continue
            is_border = (x in (11, 40)) or (y == 11)
            if is_border:
                put(px, w, h, x, y, col("kinari", 2))
            else:
                k_i = 5 if (x + y < 44) else (4 if x < 36 else 3)
                put(px, w, h, x, y, col("kinari", k_i))

    # Small folded front flap of baker's parchment draping over the left-front rail (x=13..22, y=18..21)
    for dy_f, (x0_f, x1_f) in enumerate([(13, 22), (14, 21), (15, 19)]):
        yf = 18 + dy_f
        for xf in range(x0_f, x1_f + 1):
            if xf in (x0_f, x1_f) or dy_f == 2:
                put(px, w, h, xf, yf, col("kinari", 1))
            else:
                put(px, w, h, xf, yf, col("kinari", 5 if dy_f == 0 else 4))

    # 4. One large sponge roll sitting on the cart, facing out over the near wheel
    # Soft shadow of the roll on the parchment liner
    for y in range(15, 19):
        for x in range(11, 38):
            if 12 <= x <= 37:
                put(px, w, h, x, y, col("kinari", 1 if y >= 17 else 2))

    # Cylindrical baked golden-brown sponge barrel from back-left (15.0, 9.5) to front-right (28.0, 14.0)
    cx0, cy0 = 15.0, 9.5
    cx1, cy1 = 28.0, 14.0
    roll_r = 7.25
    barrel_pixels: dict[tuple[int, int], tuple[float, float, float, float]] = {}
    steps = 52
    axis_dx = cx1 - cx0
    axis_dy = cy1 - cy0
    axis_len = math.hypot(axis_dx, axis_dy)
    # Normal perpendicular to the cylinder axis in screen space (pointing down-left vs up-right)
    perp_x = -axis_dy / axis_len  # negative (points slightly left)
    perp_y = axis_dx / axis_len   # positive (points down)

    for y in range(1, 23):
        for x in range(7, 37):
            best_d = 999.0
            best_t = 0.0
            best_signed = 0.0
            for i in range(steps + 1):
                t = i / steps
                bx = cx0 + axis_dx * t
                by = cy0 + axis_dy * t
                dx = x - bx
                dy = y - by
                d = math.hypot(dx, dy)
                if d < best_d:
                    best_d = d
                    best_t = t
                    best_signed = dx * perp_x + dy * perp_y
            if best_d <= roll_r:
                barrel_pixels[(x, y)] = (best_d / roll_r, best_signed / roll_r, best_t, best_d)

    rng = random.Random(202)
    for (x, y), (ratio, v_coord, t_pos, _d) in barrel_pixels.items():
        is_edge = any(
            (x + ox, y + oy) not in barrel_pixels for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            # Dark toasted sponge outline (lighter warm brown on top-left, dark brown on bottom)
            out_c = col("orange", 1) if (v_coord < -0.25 and t_pos < 0.85) else col("orange", 0)
            if v_coord > 0.45:
                out_c = col("wood", 0)
            put(px, w, h, x, y, out_c)
        else:
            # Cylindrical top-left lighting across the curved golden-brown baked sponge barrel
            if v_coord < -0.58:
                c_b = col("orange", 4)
            elif v_coord < -0.22:
                c_b = col("orange", 5) if (t_pos < 0.72 and (x + y) % 4 != 0) else col("orange", 4)
            elif v_coord < 0.16:
                c_b = col("orange", 3) if ((x * 3 + y) % 5 != 0) else col("rooftile", 4)
            elif v_coord < 0.50:
                c_b = col("orange", 2)
            else:
                c_b = col("orange", 1)

            # Subtle baked sponge crumb pores
            if rng.random() < 0.09 and -0.45 < v_coord < 0.35:
                c_b = col("cedar", 5) if v_coord < -0.1 else col("orange", 2)
            put(px, w, h, x, y, c_b)

    # 15x15 front-facing cut face centered at (28, 14), facing directly out over the near wheel:
    # Golden sponge crumb, crisp white cream spiral, and red strawberry center
    face_cx, face_cy = 28, 14
    cut_face_rows = [
        ".....CCCCK.....",
        "...CSSSSSSsK...",
        "..CSSSWWWSSsK..",
        ".CSWSSWWWWWSsK.",
        ".CSWSSWWssWWsK.",
        "CSWWSWWRRssWwsK",
        "CSWSSWRrrrssWsK",
        "CSWSSWRrrdWsWsK",
        "CSWwSWWrdWWswsK",
        "CsWwssWWWWswwsK",
        ".CsWWssssswwsK.",
        ".KssWWWWwwwssK.",
        "..KsssWWwsssK..",
        "...KsssssssK...",
        ".....KKKKK.....",
    ]
    for ry, row_str in enumerate(cut_face_rows):
        dy = ry - 7
        for rx_i, ch in enumerate(row_str):
            if ch == ".":
                continue
            dx = rx_i - 7
            x = face_cx + dx
            y = face_cy + dy
            if ch == "C":
                c_f = col("orange", 3) if (dx + dy < -5) else col("orange", 2)
            elif ch == "K":
                c_f = col("orange", 0) if (dy >= 4 or dx >= 5) else col("orange", 1)
            elif ch == "S":
                c_f = col("yellow", 5) if (dx + dy < -4 and (dx + dy) % 2 == 0) else col("yellow", 4)
            elif ch == "s":
                c_f = col("yellow", 3) if (dx + dy < 5) else col("cream", 3)
            elif ch == "W":
                c_f = col("white", 6)
            elif ch == "w":
                c_f = col("white", 5)
            elif ch == "g":
                c_f = col("white", 3)
            elif ch == "R":
                c_f = col("red", 5) if (dx <= 0 and dy <= -1) else col("red", 4)
            elif ch == "r":
                c_f = col("red", 3) if (dx + dy <= 0) else col("red", 2)
            elif ch == "d":
                c_f = col("red", 1)
            else:
                c_f = col("yellow", 4)
            put(px, w, h, x, y, c_f)

    # 5. Near spoked baker's cart wheel in the foreground (cx=31, cy=24), right below the spiral roll face
    draw_spoked_wheel(px, w, h, cx=31, cy=24, dark_shift=0)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-ravioli-board", (32, 16), build_ravioli_board()),
        ("fa-market-sweet-potato-split-basket", (32, 32), build_sweet_potato_basket()),
        ("fa-market-strawberry-cream-roll", (48, 32), build_strawberry_cream_roll()),
    ]

    for sprite_id, expected_size, image in sprites:
        validate_sprite(image, expected_size, sprite_id)
        image.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()