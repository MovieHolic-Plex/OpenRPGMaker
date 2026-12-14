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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in ramp] for name, ramp in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def cubic_bezier(p0, p1, p2, p3, t: float) -> tuple[float, float]:
    u = 1.0 - t
    x = (u ** 3) * p0[0] + 3 * (u ** 2) * t * p1[0] + 3 * u * (t ** 2) * p2[0] + (t ** 3) * p3[0]
    y = (u ** 3) * p0[1] + 3 * (u ** 2) * t * p1[1] + 3 * u * (t ** 2) * p2[1] + (t ** 3) * p3[1]
    return (x, y)


def draw_iris_blade(
    img: Image.Image,
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
    w_base: float,
    w_mid: float,
    horizontal_wrap: bool = False,
) -> None:
    steps = 260
    samples = []
    for i in range(steps + 1):
        t = i / steps
        cx, cy = cubic_bezier(p0, p1, p2, p3, t)
        if t < 0.35:
            hw = w_base + (w_mid - w_base) * (t / 0.35)
        else:
            u = (t - 0.35) / 0.65
            hw = max(0.52, w_mid * ((1.0 - u) ** 0.85))
        samples.append((t, cx, cy, hw))

    mask = {}
    for y in range(img.height):
        for x in range(img.width):
            best_d = 999.0
            best_info = None
            for t, cx, cy, hw in samples:
                d = math.hypot(x - cx, y - cy)
                if d <= hw and d < best_d:
                    best_d = d
                    best_info = (t, x - cx, y - cy, hw)
            if best_info is not None:
                mask[(x, y)] = best_info

    teal = PAL["teal"]
    green = PAL["green"]

    for (x, y), (t, dx, dy, hw) in mask.items():
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in mask:
                is_edge = True
                break

        if is_edge:
            if t > 0.94:
                put_px(img, x, y, teal[0])
            elif horizontal_wrap:
                if dy < -0.25:
                    put_px(img, x, y, teal[1])
                else:
                    put_px(img, x, y, teal[0])
            else:
                put_px(img, x, y, teal[0])
        else:
            if horizontal_wrap:
                if dy < -0.35:
                    put_px(img, x, y, teal[4])
                elif abs(dy) <= 0.45:
                    put_px(img, x, y, green[3] if (x + y) % 3 != 0 else teal[3])
                else:
                    put_px(img, x, y, teal[2] if dx < 0 else teal[1])
            else:
                if abs(dx) <= 0.42 and 0.18 < t < 0.86:
                    put_px(img, x, y, teal[5] if t > 0.5 else teal[4])
                elif dx < 0:
                    put_px(img, x, y, teal[4] if t > 0.62 else teal[3])
                else:
                    put_px(img, x, y, green[2] if dx < 0.8 else teal[1])


def build_ginger_lily_basin() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    white = PAL["white"]
    cwhite = PAL["coolwhite"]
    glass = PAL["glass"]
    teal = PAL["teal"]
    green = PAL["green"]
    navy = PAL["navy"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]
    yellow = PAL["yellow"]
    pink = PAL["pink"]

    # 1. Soft opaque contact shadow under pedestal and wrapping leaf base
    for y in range(26, 31):
        for x in range(4, 27):
            nd = ((x - 15.0) / 10.2) ** 2 + ((y - 28.2) / 2.2) ** 2
            if nd <= 0.52:
                put_px(img, x, y, ink[0])
            elif nd <= 1.0:
                put_px(img, x, y, pavement[0])

    # 2. Three tall blue-green iris leaf blades rising from behind/around the base
    # (upright & inward-framing blades so silhouette never resembles arms)
    # Leaf 1: hugs left cheek of bowl and curls upright to top-left tip
    draw_iris_blade(
        img,
        p0=(11.0, 25.5),
        p1=(4.5, 20.0),
        p2=(4.2, 9.5),
        p3=(8.0, 2.0),
        w_base=1.8,
        w_mid=2.2,
    )
    # Leaf 2: rises tall behind the back-center stone rim
    draw_iris_blade(
        img,
        p0=(14.5, 19.0),
        p1=(13.8, 12.0),
        p2=(14.5, 6.0),
        p3=(16.5, 1.0),
        w_base=2.0,
        w_mid=2.3,
    )
    # Leaf 3: curls around right side and rises behind right rim above the iris flower
    draw_iris_blade(
        img,
        p0=(19.5, 25.0),
        p1=(23.8, 19.0),
        p2=(24.2, 10.0),
        p3=(22.5, 3.0),
        w_base=1.8,
        w_mid=2.1,
    )

    # 3. Short white stone pedestal
    # Plinth base ellipse
    for y in range(24, 29):
        for x in range(8, 23):
            nd = ((x - 15.0) / 6.6) ** 2 + ((y - 26.5) / 2.0) ** 2
            if nd <= 1.0:
                if nd > 0.74 or y == 28:
                    put_px(img, x, y, cwhite[0])
                elif x < 13:
                    put_px(img, x, y, white[5] if y < 27 else white[4])
                elif x < 17:
                    put_px(img, x, y, white[3])
                else:
                    put_px(img, x, y, white[2] if x < 19 else white[1])

    # Pedestal cylindrical column/waist
    for y in range(20, 26):
        for x in range(10, 21):
            if x == 10 or x == 20:
                put_px(img, x, y, cwhite[0])
            elif y <= 21:
                # Cast shadow directly beneath bowl overhang
                put_px(img, x, y, cwhite[1] if x < 16 else white[0])
            else:
                if x in (11, 12):
                    put_px(img, x, y, white[5])
                elif x in (13, 14):
                    put_px(img, x, y, white[4])
                elif x in (15, 16):
                    put_px(img, x, y, white[3])
                elif x in (17, 18):
                    put_px(img, x, y, white[2])
                else:
                    put_px(img, x, y, white[1])

    # 4. Wrapping base leaf sheaths clasping snugly across the lower pedestal base
    # Left-to-right base wrap (leaving stone pedestal neck y=21..23 & plinth edges visible)
    draw_iris_blade(
        img,
        p0=(8.2, 23.2),
        p1=(11.5, 26.5),
        p2=(16.5, 27.2),
        p3=(20.5, 26.2),
        w_base=1.6,
        w_mid=1.7,
        horizontal_wrap=True,
    )
    # Right-to-left crossing leaf sheath base feeding into right blade
    draw_iris_blade(
        img,
        p0=(22.2, 22.0),
        p1=(20.0, 25.5),
        p2=(15.5, 27.0),
        p3=(11.5, 27.5),
        w_base=1.5,
        w_mid=1.6,
        horizontal_wrap=True,
    )

    # 5. Round white stone basin bowl (y=12..21)
    cx_b = 15.0
    for y in range(12, 22):
        t = (y - 12.0) / 9.0
        hw = 10.2 - 4.4 * (t ** 1.65)
        x_min = int(math.ceil(cx_b - hw))
        x_max = int(math.floor(cx_b + hw))
        for x in range(x_min, x_max + 1):
            if x == x_min or x == x_max or y == 21:
                put_px(img, x, y, cwhite[0])
                continue
            # Next row check for clean 1px bottom-curve outline
            t_next = (y + 1 - 12.0) / 9.0
            hw_next = 10.2 - 4.4 * (min(1.0, t_next) ** 1.65)
            if y == 20 and abs(x - cx_b) > hw_next:
                put_px(img, x, y, cwhite[0])
                continue

            nx = (x - cx_b) / hw
            ny = t
            light = -0.62 * nx - 0.52 * ny + 0.58 * math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx + 0.5 * ny * ny)))

            # Subtle carved stone lotus/band groove at y == 18
            if y == 18 and abs(nx) < 0.78:
                light -= 0.18

            if light > 0.62:
                col = white[6]
            elif light > 0.38:
                col = white[5]
            elif light > 0.14:
                col = white[4]
            elif light > -0.10:
                col = white[3]
            elif light > -0.32:
                col = white[2]
            else:
                col = white[1]
            put_px(img, x, y, col)

    # 6. Top 3/4 oval stone rim & water surface (cx=15.0, cy=12.2, rx=10.2, ry=4.4)
    cy_rim = 12.2
    rx_out, ry_out = 10.2, 4.4
    rx_in, ry_in = 8.0, 3.1
    rx_wat, ry_wat = 7.6, 2.7

    for y in range(7, 18):
        for x in range(4, 26):
            d_out = ((x - cx_b) / rx_out) ** 2 + ((y - cy_rim) / ry_out) ** 2
            if d_out <= 1.0:
                # Outer 1px rim outline
                is_rim_edge = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    dn = ((x + ox - cx_b) / rx_out) ** 2 + ((y + oy - cy_rim) / ry_out) ** 2
                    if dn > 1.0:
                        is_rim_edge = True
                        break

                d_in = ((x - cx_b) / rx_in) ** 2 + ((y - (cy_rim + 0.2)) / ry_in) ** 2
                d_wat = ((x - cx_b) / rx_wat) ** 2 + ((y - (cy_rim + 0.45)) / ry_wat) ** 2

                if d_wat <= 1.0:
                    # Oval temple water surface
                    wx = (x - cx_b) / rx_wat
                    wy = (y - (cy_rim + 0.45)) / ry_wat
                    w_val = 0.45 * wx + 0.55 * wy
                    if w_val < -0.38:
                        put_px(img, x, y, glass[2])
                    elif w_val < -0.05:
                        put_px(img, x, y, glass[3])
                    elif w_val < 0.30:
                        put_px(img, x, y, glass[4])
                    else:
                        put_px(img, x, y, glass[5])
                elif d_in <= 1.0:
                    # Inner bevel wall of stone basin (top-left shaded, bottom-right lit)
                    if (x - cx_b) + 1.5 * (y - cy_rim) < 0.5:
                        put_px(img, x, y, cwhite[1] if x < 14 else white[2])
                    else:
                        put_px(img, x, y, white[5])
                elif is_rim_edge and y <= 13:
                    put_px(img, x, y, cwhite[0])
                elif is_rim_edge and y > 13:
                    # Front lip crease separating top flat rim from front stone bowl
                    put_px(img, x, y, white[2] if x > 15 else white[4])
                else:
                    # Flat stone top rim plane
                    if x < 12 and y <= 13:
                        put_px(img, x, y, white[6])
                    elif x < 17:
                        put_px(img, x, y, white[5])
                    else:
                        put_px(img, x, y, white[4])

    # Crisp water surface ripples & specular glints
    for rx_p in (11, 12, 13):
        put_px(img, rx_p, 12, glass[6])
    put_px(img, 12, 12, white[6])
    for rx_p in (16, 17, 18):
        put_px(img, rx_p, 13, glass[6])
    put_px(img, 10, 13, glass[4])

    # 7. Deep carved pouring notch at front center of rim (x=13..17, y=15..19)
    # Left notch wall (facing right -> shaded) & outer corner highlight
    put_px(img, 12, 16, white[6])
    put_px(img, 12, 17, white[5])
    for ny in (15, 16, 17, 18):
        put_px(img, 13, ny, cwhite[1] if ny < 18 else cwhite[0])
    # Right notch wall (facing left -> catches top-left light!)
    for ny in (15, 16, 17, 18):
        put_px(img, 17, ny, white[6] if ny < 18 else cwhite[0])
    put_px(img, 18, 16, white[4])
    put_px(img, 18, 17, white[3])

    # Water channel inside the deep U-shaped pouring notch
    for nx in (14, 15, 16):
        put_px(img, nx, 15, glass[4] if nx == 14 else glass[5])
        put_px(img, nx, 16, glass[5])
        put_px(img, nx, 17, glass[6] if nx == 15 else glass[4])
        put_px(img, nx, 18, cwhite[2] if nx != 15 else glass[5])
        put_px(img, nx, 19, cwhite[0])
    put_px(img, 15, 16, white[6])
    put_px(img, 14, 20, white[2])
    put_px(img, 15, 20, cwhite[1])
    put_px(img, 16, 20, white[2])

    # 8. One purple iris flower at the right side (x=23..30, y=11..20)
    # Slender flower stem rising from right base wrap
    for sy, sx in ((21, 23), (20, 24), (19, 25), (18, 25), (17, 26)):
        put_px(img, sx - 1, sy, teal[0])
        put_px(img, sx, sy, green[3])
        put_px(img, sx + 1, sy, teal[1])

    # Upper domed purple standards (petals)
    standards = {
        (26, 10): ink[1],
        (25, 11): ink[1], (26, 11): pink[4], (27, 11): navy[4], (28, 11): ink[1],
        (24, 12): ink[1], (25, 12): navy[5], (26, 12): navy[4], (27, 12): navy[3], (28, 12): ink[1],
        (25, 13): navy[4], (26, 13): navy[3], (27, 13): navy[2], (28, 13): ink[1],
    }
    # Three flaring drooping falls + golden-yellow iris beard
    falls = {
        # Left drooping fall
        (23, 13): ink[1], (24, 13): navy[5],
        (22, 14): ink[1], (23, 14): navy[5], (24, 14): navy[4],
        (22, 15): ink[1], (23, 15): navy[3], (24, 15): ink[1],
        # Center drooping fall with yellow beard in throat
        (25, 14): navy[4], (26, 14): yellow[5], (27, 14): navy[3],
        (25, 15): navy[4], (26, 15): yellow[4], (27, 15): navy[3],
        (25, 16): ink[1], (26, 16): navy[4], (27, 16): navy[2], (28, 16): ink[1],
        (25, 17): ink[1], (26, 17): navy[3], (27, 17): ink[1],
        (26, 18): ink[1],
        # Right drooping fall
        (28, 13): navy[4], (29, 13): ink[1],
        (28, 14): navy[4], (29, 14): navy[3], (30, 14): ink[1],
        (28, 15): navy[2], (29, 15): navy[2], (30, 15): ink[1],
        (29, 16): ink[1],
    }
    for (px_x, px_y), col in standards.items():
        put_px(img, px_x, px_y, col)
    for (px_x, px_y), col in falls.items():
        put_px(img, px_x, px_y, col)

    return img


def draw_upright_hand_drum(
    img: Image.Image,
    x_left: int,
    x_right: int,
    y_head_cy: float,
    ry_head: float,
    y_bot: int,
    wood_ramp: list[tuple[int, int, int, int]],
    v_anchors_top: list[int],
    v_anchors_bot: list[int],
) -> None:
    cream = PAL["cream"]
    straw = PAL["straw"]
    cx = 0.5 * (x_left + x_right)
    rx_head = 0.5 * (x_right - x_left) + 0.35

    # 1. Cylindrical / subtle-barrel sandalwood body
    y_start = int(round(y_head_cy))
    taper_start = y_bot - 4
    for y in range(y_start, y_bot + 2):
        xl = x_left + (1 if y >= taper_start else 0)
        xr = x_right - (1 if y >= taper_start else 0)
        span = max(1.0, float(xr - xl))
        half_w = 0.5 * span + 0.4
        c_mid = 0.5 * (xl + xr)

        for x in range(xl, xr + 1):
            curve_drop = int(round(1.15 * math.sqrt(max(0.0, 1.0 - ((x - c_mid) / half_w) ** 2))))
            y_max_x = y_bot - 1 + curve_drop
            if y > y_max_x:
                continue
            if x == xl or x == xr or y == y_max_x:
                put_px(img, x, y, wood_ramp[0])
                continue

            u = (x - xl) / span
            if u < 0.18:
                col = wood_ramp[4]
            elif u < 0.38:
                # Subtle sandalwood vertical grain texture
                col = wood_ramp[6] if (y + x) % 5 != 0 else wood_ramp[5]
            elif u < 0.58:
                col = wood_ramp[5] if u < 0.47 else wood_ramp[4]
            elif u < 0.78:
                col = wood_ramp[3]
            else:
                col = wood_ramp[2] if u < 0.88 else wood_ramp[1]
            put_px(img, x, y, col)

    # Compute front rim curve of the top collar
    def collar_y(x_val: int) -> int:
        nx = max(-1.0, min(1.0, (x_val - cx) / rx_head))
        return int(round(y_head_cy + ry_head * math.sqrt(max(0.0, 1.0 - nx * nx))))

    # 2. Braided top and bottom tension rope rings & diagonal V-lacing down sides
    for x in range(x_left + 1, x_right):
        u = (x - x_left) / float(x_right - x_left)
        if u < 0.36:
            r_col = cream[5]
            r_dk = straw[3]
        elif u < 0.68:
            r_col = straw[4]
            r_dk = straw[2]
        else:
            r_col = straw[2]
            r_dk = straw[1]

        # Shadow directly under folded rawhide collar + top rope ring
        cy_front = collar_y(x)
        put_px(img, x, cy_front + 1, wood_ramp[1])
        put_px(img, x, cy_front + 2, r_col if x % 2 == 0 else r_dk)

    # Bottom braided rope ring just above tapered seat
    xl_b = x_left + 1
    xr_b = x_right - 1
    for x in range(xl_b + 1, xr_b):
        u = (x - xl_b) / float(xr_b - xl_b)
        c_drop = int(round(1.0 * math.sqrt(max(0.0, 1.0 - ((x - cx) / (0.5 * (xr_b - xl_b) + 0.5)) ** 2))))
        yb_ring = y_bot - 2 + c_drop
        if u < 0.38:
            rc = straw[5] if x % 2 == 0 else straw[4]
        elif u < 0.70:
            rc = straw[3]
        else:
            rc = straw[2] if x % 2 == 0 else straw[1]
        put_px(img, x, yb_ring, rc)

    # Crisp 1px-per-row diagonal V-pattern rope lacing connecting top & bottom rings
    for idx in range(len(v_anchors_bot)):
        xb = v_anchors_bot[idx]
        yb = y_bot - 2 + int(round(0.9 * math.sqrt(max(0.0, 1.0 - ((xb - cx) / rx_head) ** 2))))
        for xt in (v_anchors_top[idx], v_anchors_top[idx + 1]):
            yt = collar_y(xt) + 2
            dy_total = max(1, yb - yt)
            for step in range(dy_total + 1):
                py = yt + step
                px = int(round(xt + (xb - xt) * (step / float(dy_total))))
                if x_left < px < x_right:
                    u = (px - x_left) / float(x_right - x_left)
                    if u < 0.36:
                        lcol = cream[5]
                    elif u < 0.68:
                        lcol = straw[4]
                    else:
                        lcol = straw[2]
                    put_px(img, px, py, lcol)

    # 3. Folded cream hide collar & plain stretched cream oval drumhead on top
    for x in range(x_left, x_right + 1):
        cy_f = collar_y(x)
        if x == x_left or x == x_right:
            put_px(img, x, cy_f, cream[0])
            put_px(img, x, cy_f + 1, wood_ramp[0])
        else:
            u = (x - x_left) / float(x_right - x_left)
            if u < 0.35:
                ccol = cream[4]
            elif u < 0.68:
                ccol = cream[3]
            else:
                ccol = cream[1]
            put_px(img, x, cy_f + 1, ccol)

    y_min_h = int(math.floor(y_head_cy - ry_head - 1))
    y_max_h = int(math.ceil(y_head_cy + ry_head + 1))
    for y in range(y_min_h, y_max_h + 1):
        for x in range(x_left, x_right + 1):
            d = ((x - cx) / rx_head) ** 2 + ((y - y_head_cy) / ry_head) ** 2
            if d <= 1.0:
                is_edge = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    dn = ((x + ox - cx) / rx_head) ** 2 + ((y + oy - y_head_cy) / ry_head) ** 2
                    if dn > 1.0:
                        is_edge = True
                        break
                if is_edge:
                    if y > y_head_cy + 0.5 and x_left < x < x_right:
                        # Soft front lip crease of folded cream drumhead
                        u = (x - x_left) / float(x_right - x_left)
                        put_px(img, x, y, cream[2] if u < 0.6 else cream[1])
                    else:
                        put_px(img, x, y, cream[0])
                else:
                    # Completely plain stretched cream skin (smooth top-left lit gradient, no bullseye)
                    g = ((x - x_left) / float(x_right - x_left)) * 0.65 + ((y - y_min_h) / max(1.0, float(y_max_h - y_min_h))) * 0.35
                    if g < 0.36:
                        put_px(img, x, y, cream[6])
                    elif g < 0.68:
                        put_px(img, x, y, cream[5])
                    else:
                        put_px(img, x, y, cream[4])


def build_paired_sandalwood_drums() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    red = PAL["red"]
    cedar = PAL["cedar"]
    cha = PAL["cha"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow beneath red sled stand
    for x in range(2, 30):
        put_px(img, x, 28, pavement[0])
        put_px(img, x, 29, ink[0] if 3 <= x <= 28 else pavement[0])
    for x in (4, 5, 6, 14, 15, 16, 17, 25, 26, 27):
        put_px(img, x, 30, pavement[0])

    # 2. Shared low red lacquered sled stand / base (3/4 top-down view)
    # Back outline of stand deck
    for x in range(4, 28):
        put_px(img, x, 21, red[0])

    # Visible top plane of red stand (y=22..24)
    for y in range(22, 25):
        for x in range(3, 29):
            if x == 3 or x == 28:
                put_px(img, x, y, red[0])
            elif x < 16:
                put_px(img, x, y, red[4] if y == 22 else red[3])
            else:
                put_px(img, x, y, red[3] if y == 22 else red[2])

    # Subtle contact shadow rings on red stand top deck around both drum bases
    for x in range(5, 15):
        put_px(img, x, 24, red[1])
    for x in range(18, 27):
        put_px(img, x, 24, red[1])

    # Front top bevel & vertical sled runner rail (y=25..28)
    for x in range(3, 29):
        # Bright top-front lacquer highlight edge
        if x < 15:
            put_px(img, x, 25, red[5])
        elif x < 25:
            put_px(img, x, 25, red[4])
        else:
            put_px(img, x, 25, red[3])

        # Front vertical beam face
        put_px(img, x, 26, red[3] if x < 17 else red[2])

        # Carved arch cutouts vs 3 solid runner feet (left x=3..7, center x=14..17, right x=24..28)
        in_foot = (3 <= x <= 7) or (14 <= x <= 17) or (24 <= x <= 28)
        if in_foot:
            put_px(img, x, 27, red[2] if x < 18 else red[1])
            put_px(img, x, 28, red[0])
            if x in (3, 7, 14, 17, 24, 28):
                # Crisp vertical foot corner outlines
                if x in (3, 28):
                    put_px(img, x, 26, red[0])
                elif x in (7, 14, 17, 24):
                    put_px(img, x, 27, red[0])
        else:
            put_px(img, x, 27, red[0])
            put_px(img, x, 28, ink[0])

    # Upturned sled runner tips on left (x=1..3) and right (x=28..30)
    left_sled = {
        (2, 22): red[0],
        (1, 23): red[0], (2, 23): red[5], (3, 23): red[0],
        (1, 24): red[0], (2, 24): red[4], (3, 24): red[3],
        (1, 25): red[0], (2, 25): red[3], (3, 25): red[5],
        (2, 26): red[0], (3, 26): red[3],
        (3, 27): red[0],
    }
    right_sled = {
        (29, 22): red[0],
        (28, 23): red[0], (29, 23): red[4], (30, 23): red[0],
        (28, 24): red[2], (29, 24): red[3], (30, 24): red[0],
        (28, 25): red[3], (29, 25): red[2], (30, 25): red[0],
        (28, 26): red[2], (29, 26): red[0],
        (28, 27): red[0],
    }
    for (sx, sy), col in left_sled.items():
        put_px(img, sx, sy, col)
    for (sx, sy), col in right_sled.items():
        put_px(img, sx, sy, col)

    # 3. Left Taller Upright Sandalwood Hand Drum (x=4..15, top head centered y=5.0, bottom y=23..24)
    draw_upright_hand_drum(
        img=img,
        x_left=4,
        x_right=15,
        y_head_cy=5.0,
        ry_head=2.8,
        y_bot=23,
        wood_ramp=cedar,
        v_anchors_top=[5, 8, 11, 14],
        v_anchors_bot=[7, 10, 12],
    )

    # 4. Right Shorter Upright Sandalwood Hand Drum (x=17..27, top head centered y=10.5, bottom y=23..24)
    # 7-shade warm sandalwood sub-ramp from cha[0..6]
    sandalwood_warm = [cha[0], cha[2], cha[3], cha[4], cha[5], cha[6], cha[7]]
    draw_upright_hand_drum(
        img=img,
        x_left=17,
        x_right=27,
        y_head_cy=10.5,
        ry_head=2.6,
        y_bot=23,
        wood_ramp=sandalwood_warm,
        v_anchors_top=[18, 21, 24, 26],
        v_anchors_bot=[19, 22, 25],
    )

    return img


def validate_sprite(img: Image.Image, sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected 32x32 size, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-temple-ginger-lily-basin": build_ginger_lily_basin(),
        "fa-temple-paired-sandalwood-drums": build_paired_sandalwood_drums(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()