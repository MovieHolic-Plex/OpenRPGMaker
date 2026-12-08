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
ALLOWED_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}
TRANSPARENT = (0, 0, 0, 0)


def put_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put_px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put_px(img, x, y, color)


def fill_rect(
    img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]
) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_single_snowshoe(img: Image.Image, cx_upper: int, cx_lower: int, y_top: int) -> None:
    fw = PAL["floorwood"]
    org = PAL["orange"]
    cr = PAL["cream"]
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    st = PAL["steel"]

    # Teardrop frame outer bounds (L, R) relative to row center for dy = 0..41
    spans = []
    for dy in range(42):
        if dy == 0:
            spans.append((-2, 3))
        elif dy == 1:
            spans.append((-4, 5))
        elif dy in (2, 3, 4):
            spans.append((-5, 6))
        elif 5 <= dy <= 14:
            spans.append((-6, 7))
        elif 15 <= dy <= 18:
            spans.append((-5, 6))
        elif 19 <= dy <= 22:
            spans.append((-4, 5))
        elif 23 <= dy <= 26:
            spans.append((-3, 4))
        elif 27 <= dy <= 30:
            spans.append((-2, 3))
        elif 31 <= dy <= 39:
            spans.append((-1, 2))
        else:
            spans.append((0, 1))

    # 1. Open rawhide hexagonal lattice & wooden crossbars inside frame
    for dy in range(3, 31):
        y = y_top + dy
        cx = cx_upper if dy < 27 else cx_lower
        L, R = spans[dy]
        in_l = cx + L + 3
        in_r = cx + R - 3
        if in_l > in_r:
            continue

        # Upper wooden crossbar (3/4 top plane + front face)
        if dy == 8:
            for x in range(in_l, in_r + 1):
                put_px(img, x, y, fw[5] if x <= cx else fw[4])
            continue
        if dy == 9:
            for x in range(in_l, in_r + 1):
                put_px(img, x, y, fw[2] if x <= cx else fw[1])
            continue

        # Lower wooden crossbar (3/4 top plane + front face)
        if dy == 24:
            for x in range(in_l, in_r + 1):
                put_px(img, x, y, fw[4] if x <= cx else fw[3])
            continue
        if dy == 25:
            for x in range(in_l, in_r + 1):
                put_px(img, x, y, fw[2] if x <= cx else fw[1])
            continue

        # Open babiche rawhide diamond/hexagonal lattice (alpha 0 holes between strands)
        for x in range(in_l, in_r + 1):
            dx = x - cx
            # Open toe pivot slot right below upper crossbar
            if dy in (10, 11) and -1 <= dx <= 2:
                continue
            if dy in (10, 11) and dx in (-2, 3):
                put_px(img, x, y, cr[3] if dx == -2 else cr[2])
                continue

            d1 = (x + y) % 3 == 0
            d2 = (x - y) % 3 == 0
            if dy >= 26:
                # Tighter weave in narrow tail throat
                d1 = (x + y) % 2 == 0
                d2 = False

            if d1 or d2:
                if dy == 3 or x == in_l:
                    # Cast rim shadow from 3/4 thick bentwood frame
                    col = cr[1]
                elif d1 and d2:
                    # Rawhide crossing knot highlight
                    col = cr[5] if dx <= 0 else cr[4]
                elif d1:
                    col = cr[4] if dx <= 1 else cr[3]
                else:
                    col = cr[3] if dx <= 0 else cr[2]
                put_px(img, x, y, col)

    # 2. Amber bentwood rim in 3/4 top-down perspective (visible top arch plane + 3D side depth)
    for dy in range(42):
        y = y_top + dy
        cx = cx_upper if dy < 27 else cx_lower
        L, R = spans[dy]
        xl = cx + L
        xr = cx + R

        if dy == 0:
            hline(img, xl, xr, y, fw[0])
        elif dy == 1:
            put_px(img, xl, y, fw[0])
            put_px(img, xl + 1, y, fw[0])
            for x in range(xl + 2, xr - 1):
                put_px(img, x, y, fw[5] if x <= cx else org[4])
            put_px(img, xr - 1, y, fw[0])
            put_px(img, xr, y, fw[0])
        elif dy == 2:
            put_px(img, xl, y, fw[0])
            put_px(img, xl + 1, y, fw[5])
            for x in range(xl + 2, xr - 1):
                put_px(img, x, y, org[4] if x <= cx else fw[4])
            put_px(img, xr - 1, y, fw[2])
            put_px(img, xr, y, fw[0])
        elif dy == 3:
            # 3/4 underside thickness of the top bentwood arch
            put_px(img, xl, y, fw[0])
            put_px(img, xl + 1, y, fw[5])
            for x in range(xl + 2, xr - 2):
                put_px(img, x, y, fw[1] if x <= cx else fw[0])
            put_px(img, xr - 2, y, fw[3])
            put_px(img, xr - 1, y, fw[1])
            put_px(img, xr, y, fw[0])
        elif 4 <= dy <= 30:
            # Left bentwood rail (3px: dark outline, bright top-left amber face, inner 3D wall)
            put_px(img, xl, y, fw[0])
            put_px(img, xl + 1, y, fw[5] if dy < 16 else org[4])
            put_px(img, xl + 2, y, fw[2] if dy < 20 else fw[3])

            # Right bentwood rail (3px: lit top ridge, shaded right side-wall, dark outline)
            put_px(img, xr - 2, y, fw[4] if dy < 18 else org[3])
            put_px(img, xr - 1, y, fw[1] if dy > 10 else fw[2])
            put_px(img, xr, y, fw[0])
        elif 31 <= dy <= 39:
            # Tapered double-rail wooden tail extending forward onto floor
            put_px(img, xl, y, fw[0])
            if dy in (32, 33, 37, 38):
                # Rawhide/leather tail lashing bands
                put_px(img, xl + 1, y, dw[4] if dy in (32, 37) else dw[3])
                put_px(img, xr - 1, y, dw[2] if dy in (32, 37) else dw[1])
                put_px(img, xl, y, dw[0])
                put_px(img, xr, y, dw[0])
            else:
                put_px(img, xl + 1, y, fw[5] if dy >= 38 else fw[4])
                put_px(img, xr - 1, y, fw[2])
                put_px(img, xr, y, fw[0])
        else:
            # Tail tip touching floor (dy = 40..41)
            if dy == 40:
                put_px(img, xl, y, fw[4])
                put_px(img, xr, y, fw[1])
            else:
                hline(img, xl, xr, y, fw[0])

    # 3. Protruding 3D dark leather toe loop & harness facing forward
    cx = cx_upper
    # Side anchor straps wrapping onto the bentwood frame (dy = 14..15)
    for dy_s in (14, 15):
        ys = y_top + dy_s
        col_l = dw[4] if dy_s == 14 else dw[2]
        col_r = dw[3] if dy_s == 14 else dw[1]
        for x in range(cx - 5, cx - 2):
            put_px(img, x, ys, col_l)
        for x in range(cx + 4, cx + 6):
            put_px(img, x, ys, col_r)
        put_px(img, cx - 6, ys, dw[0])
        put_px(img, cx + 6, ys, dw[0])

    # Top arch outline of protruding leather toe loop (dy = 12)
    hline(img, cx - 1, cx + 2, y_top + 12, dw[0])

    # Sunlit 3/4 top plane of arched leather toe hood (dy = 13..14)
    for dy_t, c_hi, c_mid in ((13, wd[5], dw[5]), (14, dw[5], dw[4])):
        yt = y_top + dy_t
        put_px(img, cx - 2, yt, dw[0])
        put_px(img, cx - 1, yt, c_hi)
        put_px(img, cx, yt, c_hi)
        put_px(img, cx + 1, yt, c_mid)
        put_px(img, cx + 2, yt, dw[3])
        put_px(img, cx + 3, yt, dw[0])

    # Dark 3/4 boot hollow opening underneath the leather arch (dy = 15)
    yh = y_top + 15
    put_px(img, cx - 2, yh, dw[4])
    hline(img, cx - 1, cx + 2, yh, dw[0])
    put_px(img, cx + 3, yh, dw[2])

    # Front base strap & small metal buckle (dy = 16..17)
    yf1 = y_top + 16
    put_px(img, cx - 2, yf1, dw[0])
    put_px(img, cx - 1, yf1, dw[4])
    put_px(img, cx, yf1, dw[3])
    put_px(img, cx + 1, yf1, dw[2])
    put_px(img, cx + 2, yf1, st[5])  # Steel buckle glint
    put_px(img, cx + 3, yf1, dw[0])

    # Lower curved leather heel loop (dy = 17..19)
    yf2 = y_top + 17
    put_px(img, cx - 2, yf2, dw[3])
    put_px(img, cx - 1, yf2, dw[0])
    put_px(img, cx + 2, yf2, st[2])
    put_px(img, cx + 3, yf2, dw[1])

    yf3 = y_top + 18
    put_px(img, cx - 2, yf3, dw[0])
    hline(img, cx - 1, cx + 2, yf3, dw[2])
    put_px(img, cx - 1, yf3, dw[3])
    put_px(img, cx + 3, yf3, dw[0])

    hline(img, cx - 1, cx + 2, y_top + 19, dw[0])


def make_snowshoes() -> Image.Image:
    img = Image.new("RGBA", (32, 48), TRANSPARENT)
    asp = PAL["asphalt"]
    pav = PAL["pavement"]

    # Opaque soft ground contact shadows under both tapered tails
    hline(img, 6, 13, 43, pav[0])
    hline(img, 5, 14, 44, pav[0])
    hline(img, 7, 12, 44, asp[0])
    hline(img, 7, 12, 45, pav[0])

    hline(img, 19, 26, 44, pav[0])
    hline(img, 18, 27, 45, pav[0])
    hline(img, 20, 25, 45, asp[0])
    hline(img, 20, 25, 46, pav[0])

    # Draw pair of broad teardrop snowshoes leaning slightly naturally
    draw_single_snowshoe(img, cx_upper=8, cx_lower=9, y_top=2)
    draw_single_snowshoe(img, cx_upper=23, cx_lower=22, y_top=3)
    return img


def get_ski_bounds(side: str, y: int) -> tuple[int, int]:
    # Returns inclusive (x_left, x_right) for 8px-broad skis with splayed upturned tips
    if side == "left":
        if 35 <= y <= 45:
            return (7, 14)
        if 25 <= y <= 34:
            return (6, 13)
        if 13 <= y <= 24:
            return (5, 12)
        if 9 <= y <= 12:
            return (4, 11)
        if 7 <= y <= 8:
            return (3, 10)
        if y == 6:
            return (3, 9)
        if y == 5:
            return (4, 9)
        if y == 4:
            return (4, 8)
        return (5, 7)  # y == 3
    else:
        if 35 <= y <= 45:
            return (17, 24)
        if 25 <= y <= 34:
            return (18, 25)
        if 13 <= y <= 24:
            return (19, 26)
        if 9 <= y <= 12:
            return (20, 27)
        if 7 <= y <= 8:
            return (21, 28)
        if y == 6:
            return (22, 28)
        if y == 5:
            return (22, 27)
        if y == 4:
            return (23, 27)
        return (24, 26)  # y == 3


def draw_single_ski(img: Image.Image, side: str, rng: random.Random) -> None:
    cr = PAL["cream"]
    cd = PAL["cedar"]
    rd = PAL["red"]
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    st = PAL["steel"]

    for y in range(3, 46):
        xl, xr = get_ski_bounds(side, y)
        w = xr - xl + 1

        # 1. Upturned red tip splayed outward & curling forward in 3/4 view (y = 3..14)
        if y <= 14:
            if y == 3:
                hline(img, xl, xr, y, rd[0])
            elif y == 4:
                put_px(img, xl, y, rd[0])
                for x in range(xl + 1, xr):
                    put_px(img, x, y, rd[5] if x <= (xl + xr) // 2 else rd[4])
                put_px(img, xr, y, rd[0])
                put_px(img, xr + 1, y, cd[0])
            elif 5 <= y <= 10:
                # Forward-curling red spade catching bright top-left light + wood laminate side
                put_px(img, xl, y, rd[0])
                for i, x in enumerate(range(xl + 1, xr)):
                    if i == 0:
                        col = rd[5] if y <= 8 else rd[4]
                    elif i <= 2:
                        col = rd[4] if y <= 9 else rd[3]
                    elif i <= 4:
                        col = rd[3]
                    else:
                        col = rd[2]
                    put_px(img, x, y, col)
                # Laminated wood edge visible on right thickness of upturned curl
                put_px(img, xr, y, cd[3] if y <= 8 else cd[2])
                put_px(img, xr + 1, y, cd[0])
            elif 11 <= y <= 13:
                # Concave shaded bend throat where tip curves into leaning shaft
                put_px(img, xl, y, rd[0])
                for i, x in enumerate(range(xl + 1, xr - 1)):
                    if y == 11:
                        col = rd[3] if i <= 1 else rd[2]
                    else:
                        col = rd[2] if i <= 2 else rd[1]
                    put_px(img, x, y, col)
                put_px(img, xr - 1, y, cd[2])
                put_px(img, xr, y, cd[0])
            else:
                # y == 14: Decorative heritage V-chevron transition into pale ash face
                put_px(img, xl, y, cd[0])
                for i, x in enumerate(range(xl + 1, xr - 1)):
                    if i in (2, 3):
                        put_px(img, x, y, rd[2])
                    elif i in (1, 4):
                        put_px(img, x, y, rd[0])
                    else:
                        put_px(img, x, y, cr[6] if i == 0 else cr[4])
                put_px(img, xr - 1, y, cd[2])
                put_px(img, xr, y, cd[0])
            continue

        # 2. Squared tail resting forward on floor with 3/4 end-grain thickness (y = 43..45)
        if y == 43:
            put_px(img, xl, y, cd[0])
            for x in range(xl + 1, xr - 1):
                put_px(img, x, y, cr[6] if x <= xl + 3 else cr[5])
            put_px(img, xr - 1, y, cd[2])
            put_px(img, xr, y, cd[0])
            continue
        if y == 44:
            # Front end-grain thickness face of the broad wooden ski
            put_px(img, xl, y, cd[0])
            for x in range(xl + 1, xr):
                put_px(img, x, y, cd[3] if x <= xl + 3 else cd[2])
            put_px(img, xr, y, cd[0])
            continue
        if y == 45:
            hline(img, xl, xr, y, cd[0])
            continue

        # 3. Broad pale ash ski face with central groove & 3D right wood sidewall (y = 15..42)
        if w == 8:
            put_px(img, xl, y, cd[0])
            put_px(img, xl + 1, y, cr[6] if y < 32 else cr[5])
            grain_l = cr[4] if rng.random() < 0.18 else cr[5]
            put_px(img, xl + 2, y, cr[6] if y == 15 else grain_l)
            # Central fuller groove
            if y == 15:
                put_px(img, xl + 3, y, rd[0])
            else:
                put_px(img, xl + 3, y, cr[2] if y > 20 else cr[3])
            put_px(img, xl + 4, y, cr[6] if y < 35 else cr[5])
            grain_r = cr[3] if rng.random() < 0.22 else cr[4]
            put_px(img, xl + 5, y, grain_r)
            # 3D right sidewall thickness
            put_px(img, xl + 6, y, cd[2] if y > 22 else cd[3])
            put_px(img, xl + 7, y, cd[0])

    # 4. Chunky 3D leather bindings midway down the pale faces (y = 21..31)
    b_off = 0 if side == "left" else 1
    yb = 21 + b_off

    # Top arch outline of thick leather boot hood
    xl0, xr0 = get_ski_bounds(side, yb)
    hline(img, xl0 + 1, xr0 - 2, yb, dw[0])

    # 3/4 sunlit top plane of chunky leather toe strap (yb+1 .. yb+2)
    for dy_b, c_l, c_m, c_r in (
        (1, wd[6], wd[5], wd[4]),
        (2, wd[5], wd[4], dw[4]),
    ):
        yy = yb + dy_b
        xl, xr = get_ski_bounds(side, yy)
        put_px(img, xl - 1, yy, st[1])  # Steel side toe-iron clamp protruding 1px
        put_px(img, xl, yy, st[5] if dy_b == 1 else st[4])
        put_px(img, xl + 1, yy, c_l)
        put_px(img, xl + 2, yy, c_l)
        put_px(img, xl + 3, yy, c_m)
        put_px(img, xl + 4, yy, c_r)
        put_px(img, xl + 5, yy, dw[3])
        put_px(img, xr - 1, yy, st[4] if dy_b == 1 else st[3])
        put_px(img, xr, yy, st[0])

    # Dark 3/4 recessed boot opening inside the chunky binding (yb+3)
    yy = yb + 3
    xl, xr = get_ski_bounds(side, yy)
    put_px(img, xl - 1, yy, st[1])
    put_px(img, xl, yy, st[4])
    put_px(img, xl + 1, yy, dw[4])
    hline(img, xl + 2, xl + 4, yy, dw[0])
    put_px(img, xl + 5, yy, dw[2])
    put_px(img, xr - 1, yy, st[3])
    put_px(img, xr, yy, st[0])

    # Thick front double-strap face & steel buckle (yb+4 .. yb+6)
    for dy_b in (4, 5, 6):
        yy = yb + dy_b
        xl, xr = get_ski_bounds(side, yy)
        put_px(img, xl - 1, yy, st[0] if dy_b == 6 else st[1])
        put_px(img, xl, yy, dw[0] if dy_b == 6 else st[3])
        put_px(img, xl + 1, yy, dw[4] if dy_b == 4 else dw[3])
        put_px(img, xl + 2, yy, dw[3] if dy_b < 6 else dw[2])
        put_px(img, xl + 3, yy, dw[3] if dy_b == 4 else dw[2])
        if dy_b in (4, 5):
            # Gleaming 2x2 metal buckle on front-right of strap
            put_px(img, xl + 4, yy, st[6] if dy_b == 4 else st[4])
            put_px(img, xl + 5, yy, st[5] if dy_b == 4 else st[2])
        else:
            put_px(img, xl + 4, yy, dw[2])
            put_px(img, xl + 5, yy, dw[1])
        put_px(img, xr - 1, yy, dw[1] if dy_b == 6 else st[2])
        put_px(img, xr, yy, dw[0] if dy_b == 6 else st[0])

    # Bottom outline of main toe binding + curved leather heel-cable loop (yb+7 .. yb+10)
    yy7 = yb + 7
    xl, xr = get_ski_bounds(side, yy7)
    hline(img, xl + 1, xr - 2, yy7, dw[0])
    put_px(img, xl + 1, yy7, dw[3])
    put_px(img, xr - 2, yy7, dw[1])

    for dy_h in (8, 9):
        yy = yb + dy_h
        xl, xr = get_ski_bounds(side, yy)
        put_px(img, xl + 1, yy, dw[3] if dy_h == 8 else dw[0])
        if dy_h == 8:
            # Cast shadow from binding onto pale ash face inside heel loop
            put_px(img, xl + 2, yy, cr[2])
            put_px(img, xl + 4, yy, cr[2])
        else:
            hline(img, xl + 2, xl + 5, yy, dw[2])
            put_px(img, xl + 2, yy, dw[3])
        put_px(img, xr - 2, yy, dw[1] if dy_h == 8 else dw[0])

    yy10 = yb + 10
    xl, xr = get_ski_bounds(side, yy10)
    hline(img, xl + 2, xl + 5, yy10, dw[0])
    # Soft cast shadow below heel strap on ash ski
    xl11, _ = get_ski_bounds(side, yy10 + 1)
    hline(img, xl11 + 2, xl11 + 5, yy10 + 1, cr[2])


def make_skis() -> Image.Image:
    img = Image.new("RGBA", (32, 48), TRANSPARENT)
    rng = random.Random(4201)
    asp = PAL["asphalt"]
    pav = PAL["pavement"]

    # Opaque soft ground contact shadows under both ski tails
    hline(img, 6, 15, 44, pav[0])
    hline(img, 5, 26, 45, pav[0])
    hline(img, 6, 15, 45, asp[0])
    hline(img, 16, 25, 45, asp[0])
    hline(img, 6, 15, 46, pav[0])
    hline(img, 16, 25, 46, pav[0])

    draw_single_ski(img, "left", rng)
    draw_single_ski(img, "right", rng)
    return img


def draw_sawbuck_fork(img: Image.Image, x0: int) -> None:
    cd = PAL["cedar"]
    st = PAL["steel"]

    # Far-left horn tip rising high (y = 2..4)
    hline(img, x0 + 1, x0 + 2, 2, cd[0])
    put_px(img, x0, 3, cd[0])
    put_px(img, x0 + 1, 3, cd[6])
    put_px(img, x0 + 2, 3, cd[5])
    put_px(img, x0 + 3, 3, cd[0])

    put_px(img, x0, 4, cd[0])
    put_px(img, x0 + 1, 4, cd[5])
    put_px(img, x0 + 2, 4, cd[4])
    # Near-right crossed horn tip offset 1px down-right in 3/4 depth (y = 3..5)
    hline(img, x0 + 4, x0 + 5, 3, cd[0])
    put_px(img, x0 + 3, 4, cd[0])
    put_px(img, x0 + 4, 4, cd[6])
    put_px(img, x0 + 5, 4, cd[4])
    put_px(img, x0 + 6, 4, cd[0])

    # Crossbuck convergence (y = 5..7)
    put_px(img, x0 + 1, 5, cd[0])
    put_px(img, x0 + 2, 5, cd[5])
    put_px(img, x0 + 3, 5, cd[4])
    put_px(img, x0 + 4, 5, cd[5])
    put_px(img, x0 + 5, 5, cd[3])
    put_px(img, x0 + 6, 5, cd[0])

    put_px(img, x0 + 1, 6, cd[0])
    put_px(img, x0 + 2, 6, cd[5])
    put_px(img, x0 + 3, 6, st[5])  # Iron cross-bolt pin
    put_px(img, x0 + 4, 6, cd[3])
    put_px(img, x0 + 5, 6, cd[0])

    put_px(img, x0, 7, cd[0])
    put_px(img, x0 + 1, 7, cd[4])
    put_px(img, x0 + 2, 7, cd[4])
    put_px(img, x0 + 3, 7, st[2])
    put_px(img, x0 + 4, 7, cd[4])
    put_px(img, x0 + 5, 7, cd[0])

    # Far arch leg anchoring into far saddle bar (y = 8..10) & near arch leg coming forward (y = 8..13)
    # Row 8: legs separate over the 3/4 saddle ridge
    put_px(img, x0, 8, cd[0])
    put_px(img, x0 + 1, 8, cd[4])
    put_px(img, x0 + 2, 8, cd[2])
    put_px(img, x0 + 3, 8, cd[5])
    put_px(img, x0 + 4, 8, cd[3])
    put_px(img, x0 + 5, 8, cd[0])

    # Row 9..10: Far leg finishes at y=10 while near leg descends forward
    put_px(img, x0, 9, cd[0])
    put_px(img, x0 + 1, 9, cd[3])
    put_px(img, x0 + 2, 9, cd[0])
    # x0+2..3 peeks through or borders near leg
    put_px(img, x0 + 3, 9, cd[5])
    put_px(img, x0 + 4, 9, cd[4])
    put_px(img, x0 + 5, 9, cd[2])
    put_px(img, x0 + 6, 9, cd[0])

    hline(img, x0, x0 + 1, 10, cd[0])
    put_px(img, x0 + 3, 10, cd[0])
    put_px(img, x0 + 4, 10, cd[5])
    put_px(img, x0 + 5, 10, cd[3])
    put_px(img, x0 + 6, 10, cd[0])

    # Near leg anchoring onto front shoulder of saddle tree (y = 11..13)
    for yy in (11, 12):
        put_px(img, x0 + 3, yy, cd[0])
        put_px(img, x0 + 4, yy, cd[5] if yy == 11 else st[5])
        put_px(img, x0 + 5, yy, cd[3] if yy == 11 else cd[2])
        put_px(img, x0 + 6, yy, cd[0])
    hline(img, x0 + 3, x0 + 6, 13, cd[0])


def make_pack_saddle() -> Image.Image:
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    asp = PAL["asphalt"]
    pav = PAL["pavement"]
    wd = PAL["wood"]
    fl = PAL["foliage"]
    gr = PAL["green"]
    sw = PAL["straw"]
    br = PAL["brick"]
    fw = PAL["floorwood"]
    rt = PAL["rooftile"]
    dw = PAL["darkwood"]
    st = PAL["steel"]

    # 1. Soft opaque contact shadow on floor under trestle legs & hanging cinch
    hline(img, 4, 27, 26, pav[0])
    hline(img, 2, 29, 27, pav[0])
    hline(img, 4, 8, 27, asp[0])
    hline(img, 23, 27, 27, asp[0])
    hline(img, 1, 30, 28, pav[0])
    hline(img, 2, 6, 28, asp[0])
    hline(img, 13, 18, 28, asp[0])
    hline(img, 25, 29, 28, asp[0])
    hline(img, 1, 30, 29, pav[0])
    hline(img, 2, 5, 29, asp[0])
    hline(img, 26, 29, 29, asp[0])
    hline(img, 2, 6, 30, pav[0])
    hline(img, 25, 29, 30, pav[0])

    # 2. Short oak trestle (back legs in 3/4 depth, stretcher rail, protruding top beam, front legs)
    # Back legs (ending higher at y = 26 for 3/4 perspective)
    for y in range(16, 27):
        off = (y - 16) // 4
        # Left back leg
        xl_b = 5 - (1 if y >= 23 else 0)
        put_px(img, xl_b, y, wd[0])
        put_px(img, xl_b + 1, y, wd[2])
        put_px(img, xl_b + 2, y, wd[1])
        put_px(img, xl_b + 3, y, wd[0])
        # Right back leg
        xr_b = 23 + off // 2
        put_px(img, xr_b, y, wd[0])
        put_px(img, xr_b + 1, y, wd[2])
        put_px(img, xr_b + 2, y, wd[1])
        put_px(img, xr_b + 3, y, wd[0])
    hline(img, 4, 7, 26, wd[0])
    hline(img, 24, 27, 26, wd[0])

    # Lower horizontal oak stretcher bar beneath blanket (y = 25..26)
    hline(img, 5, 26, 25, wd[3])
    hline(img, 5, 26, 26, wd[0])

    # Protruding ends of thick top oak ridge beam (y = 11..15, left x = 1..5, right x = 26..30)
    for x0, x1, is_left in ((1, 5, True), (26, 30, False)):
        hline(img, x0 + (1 if is_left else 0), x1 - (0 if is_left else 1), 11, wd[0])
        # 3/4 top plane of oak beam (y = 12..13)
        for yy in (12, 13):
            put_px(img, x0, yy, wd[0])
            for x in range(x0 + 1, x1):
                col = wd[6] if (is_left and yy == 12) else (wd[5] if is_left else wd[4])
                put_px(img, x, yy, col)
            put_px(img, x1, yy, wd[0])
        # Front face of oak beam (y = 14) + bottom outline (y = 15)
        put_px(img, x0, 14, wd[0])
        for x in range(x0 + 1, x1):
            put_px(img, x, 14, wd[4] if is_left else (wd[2] if x == x1 - 1 else wd[3]))
        put_px(img, x1, 14, wd[0])
        hline(img, x0, x1, 15, wd[0])

    # Short end cross-braces connecting front & back legs (y = 20..21)
    hline(img, 3, 6, 20, wd[4])
    hline(img, 3, 6, 21, wd[0])
    hline(img, 25, 28, 20, wd[3])
    hline(img, 25, 28, 21, wd[0])

    # Front splayed oak legs (closer to viewer, descending to y = 29)
    for y in range(15, 30):
        shift = (y - 15) // 6
        # Left front leg (x shifts from 3..5 out to 1..4)
        xl = 3 - shift
        if y == 29:
            hline(img, xl, xl + 3, y, wd[0])
        else:
            put_px(img, xl, y, wd[0])
            put_px(img, xl + 1, y, wd[5])
            put_px(img, xl + 2, y, wd[4])
            put_px(img, xl + 3, y, wd[0])

        # Right front leg (x shifts from 26..28 out to 27..30)
        xr = 25 + shift
        if y == 29:
            hline(img, xr + 1, xr + 4, y, wd[0])
        else:
            put_px(img, xr + 1, y, wd[0])
            put_px(img, xr + 2, y, wd[4])
            put_px(img, xr + 3, y, wd[2])
            put_px(img, xr + 4, y, wd[0])

    # 3. Green wool saddle blanket draped over trestle (x = 5..26, y = 9..24)
    # 3/4 Top plane of blanket (y = 9..14)
    hline(img, 6, 25, 9, fl[0])
    for y in range(10, 15):
        put_px(img, 5, y, fl[0])
        for x in range(6, 26):
            if y <= 12:
                col = fl[5] if x < 16 else fl[4]
            elif y == 13:
                col = fl[5] if x < 12 else (fl[4] if x < 21 else fl[3])
            else:
                # Front ridge turn of blanket
                col = fl[4] if x < 18 else gr[3]
            put_px(img, x, y, col)
        put_px(img, 26, y, fl[0])

    # Hanging front skirt face of green blanket (y = 15..24)
    for y in range(15, 24):
        put_px(img, 5, y, fl[0])
        for x in range(6, 26):
            if y == 22:
                # Woven gold/cream wool camp-blanket stripe
                if x % 2 == 0:
                    col = sw[4] if x < 18 else sw[2]
                else:
                    col = fl[5] if x < 16 else fl[3]
            elif y == 23:
                col = fl[2] if x < 18 else fl[1]
            else:
                if x < 9:
                    col = gr[3] if y < 19 else fl[3]
                elif x < 21:
                    col = fl[3]
                else:
                    col = fl[2] if y < 20 else gr[1]
            put_px(img, x, y, col)
        put_px(img, 26, y, fl[0])
    hline(img, 5, 26, 24, fl[0])

    # Cast shadow on green blanket directly under chestnut near flap (y = 22, x = 9..22)
    for x in range(9, 23):
        put_px(img, x, 21, fl[1])

    # 4. Chestnut pack saddle (3/4 top seat/bars y = 8..14 & sculpted near flap y = 14..21)
    # Top plane of saddle seat between/under forks (x = 8..23, y = 8..14)
    hline(img, 9, 22, 8, br[0])
    for y in range(9, 15):
        put_px(img, 8, y, br[0])
        for x in range(9, 23):
            if y == 9:
                # Far bolster catching top light
                col = br[6] if x < 16 else br[5]
            elif y in (10, 11):
                # Recessed 3/4 seat channel
                col = rt[3] if x < 15 else br[3]
            elif y == 12:
                col = fw[3] if x < 16 else br[4]
            elif y == 13:
                # Rounded near ridge shoulder of chestnut saddle catching bright top-left light
                col = br[6] if x < 15 else fw[4]
            else:
                col = fw[4] if x < 14 else br[5]
            put_px(img, x, y, col)
        put_px(img, 23, y, br[0])

    # Near chestnut leather flap (x = 8..23, y = 15..21)
    for y in range(15, 21):
        put_px(img, 8, y, br[0])
        for x in range(9, 23):
            if x == 9 and y < 20:
                col = br[6] if y < 18 else br[5]
            elif y == 15:
                col = fw[4] if x < 17 else br[4]
            elif y < 19:
                if x < 14:
                    col = br[5] if y == 16 else fw[3]
                elif x < 19:
                    col = rt[3]
                else:
                    col = br[3]
            else:
                # Lower shaded edge of near flap
                col = rt[3] if x < 14 else (br[3] if x < 19 else br[2])
            put_px(img, x, y, col)
        put_px(img, 23, y, br[0])

    # Brass/amber corner rivets on near flap & rounded bottom outline
    put_px(img, 10, 15, fw[5])
    put_px(img, 21, 15, fw[4])
    put_px(img, 8, 20, fl[1])
    put_px(img, 23, 20, fl[1])
    put_px(img, 9, 20, br[0])
    put_px(img, 22, 20, br[0])
    hline(img, 9, 22, 21, br[0])

    # 5. Two high wooden sawbuck forks rising above saddle & green blanket
    draw_sawbuck_fork(img, x0=7)
    draw_sawbuck_fork(img, x0=18)

    # 6. Broad girth strap across the near flap (x = 13..17, y = 10..27)
    hline(img, 13, 17, 10, dw[0])
    # Top seat wrap of girth strap (y = 11..13)
    for y in range(11, 14):
        put_px(img, 13, y, dw[0])
        put_px(img, 14, y, dw[5] if y >= 12 else dw[4])
        put_px(img, 15, y, dw[5] if y == 13 else dw[4])
        put_px(img, 16, y, dw[4] if y == 13 else dw[3])
        put_px(img, 17, y, dw[0])

    # Vertical broad strap down the near flap & lower blanket (y = 14..26)
    for y in range(14, 27):
        if y == 26:
            put_px(img, 14, y, dw[0])
            put_px(img, 15, y, dw[2])
            put_px(img, 16, y, dw[0])
        else:
            put_px(img, 13, y, dw[0])
            if y == 22:
                # Raised leather keeper loop
                put_px(img, 14, y, dw[5])
                put_px(img, 15, y, dw[4])
                put_px(img, 16, y, dw[3])
            else:
                put_px(img, 14, y, dw[4])
                put_px(img, 15, y, dw[3])
                put_px(img, 16, y, dw[2])
            put_px(img, 17, y, dw[0])
    put_px(img, 15, 27, dw[0])

    # Chunky steel cinch buckle centered on the near flap (y = 17..19, x = 13..17)
    hline(img, 13, 16, 17, st[6])
    put_px(img, 17, 17, st[4])
    put_px(img, 13, 18, st[5])
    put_px(img, 14, 18, dw[2])
    put_px(img, 15, 18, st[6])  # Buckle prong
    put_px(img, 16, 18, dw[1])
    put_px(img, 17, 18, st[3])
    put_px(img, 13, 19, st[4])
    hline(img, 14, 17, 19, st[2])

    return img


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
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({r}, {g}, {b}) at ({x}, {y}) is not in locked palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-snowshoes", (32, 48), make_snowshoes()),
        ("fa-lodge-skis", (32, 48), make_skis()),
        ("fa-lodge-pack-saddle", (32, 32), make_pack_saddle()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()