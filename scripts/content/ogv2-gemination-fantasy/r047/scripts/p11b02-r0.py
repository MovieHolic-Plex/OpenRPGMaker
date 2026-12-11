import math
import os
import random
import sys
from pathlib import Path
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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE.items()}
VALID_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for shades in PALETTE.values()
    for c in shades
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, color)


def fill_rect(
    img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]
) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_outlined_pixels(
    img: Image.Image,
    core_pixels: list[tuple[int, int, tuple[int, int, int, int]]],
    outline_color: tuple[int, int, int, int],
) -> None:
    coords = {(x, y) for x, y, _ in core_pixels}
    for x, y in coords:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in coords:
                px(img, nx, ny, outline_color)
    for x, y, c in core_pixels:
        px(img, x, y, c)


def draw_librarian_satchel_tree() -> Image.Image:
    """
    32x48 px strict 3/4 top-down sprite:
    Tall wooden coat stand with three curved hooks at the top, clean turned wooden post
    (no clock, no panels), splayed wooden feet, and two leather satchels hanging
    asymmetrically from the hooks by their straps.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    W = RAMP["wood"]
    ST = RAMP["steel"]
    TAN = RAMP["floorwood"]
    OX = RAMP["brick"]
    BR = RAMP["yellow"]
    CR = RAMP["cream"]
    SH = RAMP["asphalt"]

    # 1. Soft opaque contact shadow on ground under splayed feet
    hline(img, 8, 12, 40, SH[1])
    hline(img, 19, 23, 40, SH[1])
    hline(img, 10, 21, 41, SH[1])
    hline(img, 11, 20, 42, SH[1])
    hline(img, 13, 18, 42, SH[0])
    hline(img, 11, 20, 43, SH[1])
    hline(img, 13, 18, 43, SH[0])
    hline(img, 6, 12, 44, SH[1])
    hline(img, 19, 25, 44, SH[1])
    hline(img, 5, 11, 45, SH[1])
    hline(img, 7, 10, 45, SH[0])
    hline(img, 20, 26, 45, SH[1])
    hline(img, 21, 24, 45, SH[0])
    hline(img, 6, 10, 46, SH[1])
    hline(img, 21, 25, 46, SH[1])

    # 2. Back splayed wooden legs (receding in 3/4 perspective)
    back_left_leg = [
        (12, 38, W[4]), (11, 38, W[4]),
        (12, 39, W[2]), (11, 39, W[2]), (10, 39, W[4]), (9, 39, W[3]),
        (10, 40, W[2]), (9, 40, W[1]),
    ]
    draw_outlined_pixels(img, back_left_leg, W[0])

    back_right_leg = [
        (19, 38, W[3]), (20, 38, W[3]),
        (19, 39, W[1]), (20, 39, W[1]), (21, 39, W[3]), (22, 39, W[2]),
        (21, 40, W[1]), (22, 40, W[1]),
    ]
    draw_outlined_pixels(img, back_right_leg, W[0])

    # 3. Hook 2: Upper-right curved coat hook (unoccupied, emerging from behind collar)
    hook_upper_right = [
        (19, 6, ST[3]),
        (20, 7, ST[3]), (21, 7, ST[4]),
        (22, 6, ST[5]),
        (23, 5, ST[5]),
        (22, 4, ST[4]), (23, 4, ST[4]),
        (22, 3, ST[6]), (23, 3, ST[5]),
    ]
    draw_outlined_pixels(img, hook_upper_right, ST[0])

    # 4. Clean turned wooden post (no panels, no clock), top finial, collar, and lower hub
    # Top finial with clear 3/4 top plane (y=2..5)
    hline(img, 15, 16, 2, W[0])
    px(img, 14, 3, W[0])
    px(img, 15, 3, W[6])
    px(img, 16, 3, W[5])
    px(img, 17, 3, W[0])

    px(img, 13, 4, W[0])
    px(img, 14, 4, W[5])
    px(img, 15, 4, W[5])
    px(img, 16, 4, W[4])
    px(img, 17, 4, W[2])
    px(img, 18, 4, W[0])

    px(img, 14, 5, W[0])
    px(img, 15, 5, W[4])
    px(img, 16, 5, W[2])
    px(img, 17, 5, W[0])

    # Hook mounting collar (y=6..8)
    px(img, 13, 6, W[0])
    px(img, 14, 6, W[5])
    px(img, 15, 6, W[5])
    px(img, 16, 6, W[4])
    px(img, 17, 6, W[2])
    px(img, 18, 6, W[0])

    px(img, 13, 7, W[0])
    px(img, 14, 7, W[4])
    px(img, 15, 7, W[3])
    px(img, 16, 7, W[2])
    px(img, 17, 7, W[1])
    px(img, 18, 7, W[0])

    px(img, 14, 8, W[0])
    px(img, 15, 8, W[3])
    px(img, 16, 8, W[1])
    px(img, 17, 8, W[0])

    # Main vertical post shaft (y=9..35) - pure wood cylinder shading + subtle grain
    for y in range(9, 36):
        px(img, 14, y, W[0])
        px(img, 15, y, W[4] if y in (14, 21, 28, 34) else W[5])
        px(img, 16, y, W[2] if y in (15, 22, 29, 35) else W[3])
        px(img, 17, y, W[0])

    # Turned base hub (y=36..42)
    px(img, 13, 36, W[0])
    px(img, 14, 36, W[5])
    px(img, 15, 36, W[4])
    px(img, 16, 36, W[3])
    px(img, 17, 36, W[2])
    px(img, 18, 36, W[0])

    for y in range(37, 42):
        px(img, 13, y, W[0])
        px(img, 14, y, W[4])
        px(img, 15, y, W[3])
        px(img, 16, y, W[2])
        px(img, 17, y, W[1])
        px(img, 18, y, W[0])

    px(img, 14, 42, W[0])
    px(img, 15, 42, W[2])
    px(img, 16, 42, W[1])
    px(img, 17, 42, W[0])
    hline(img, 15, 16, 43, W[0])

    # 5. Front splayed arched legs (showing bright 3/4 top planes + front faces)
    front_left_leg = [
        (13, 39, W[5]), (12, 39, W[5]),
        (13, 40, W[3]), (12, 40, W[3]), (11, 40, W[5]),
        (11, 41, W[3]), (10, 41, W[5]),
        (10, 42, W[3]), (9, 42, W[6]), (8, 42, W[5]),
        (9, 43, W[3]), (8, 43, W[3]), (7, 43, W[5]),
        (8, 44, W[2]), (7, 44, W[2]),
    ]
    draw_outlined_pixels(img, front_left_leg, W[0])

    front_right_leg = [
        (18, 39, W[4]), (19, 39, W[4]),
        (18, 40, W[2]), (19, 40, W[2]), (20, 40, W[4]),
        (20, 41, W[2]), (21, 41, W[4]),
        (21, 42, W[2]), (22, 42, W[5]), (23, 42, W[4]),
        (22, 43, W[2]), (23, 43, W[2]), (24, 43, W[4]),
        (23, 44, W[1]), (24, 44, W[1]),
    ]
    draw_outlined_pixels(img, front_right_leg, W[0])

    # 6. Hook 1 (left curved hook) & Hook 3 (front-right curved hook)
    hook_left = [
        (12, 7, ST[4]),
        (11, 8, ST[4]),
        (10, 9, ST[4]), (9, 9, ST[5]),
        (8, 8, ST[5]),
        (7, 7, ST[5]),
        (7, 6, ST[4]), (6, 6, ST[5]),
        (7, 5, ST[5]), (6, 5, ST[6]),
    ]
    draw_outlined_pixels(img, hook_left, ST[0])

    hook_front_right = [
        (18, 9, ST[3]),
        (19, 10, ST[3]),
        (20, 11, ST[4]),
        (21, 12, ST[4]), (22, 12, ST[4]), (23, 12, ST[5]),
        (24, 11, ST[5]),
        (25, 10, ST[5]),
        (25, 9, ST[4]), (26, 9, ST[3]),
        (25, 8, ST[6]), (26, 8, ST[5]),
    ]
    draw_outlined_pixels(img, hook_front_right, ST[0])

    # 7. Left Hanging Leather Satchel (warm saddle-tan, hanging from Hook 1 by strap)
    # Strap loop over Hook 1 saddle at (9..10, 9) descending to D-rings at (3, 20) and (11, 20)
    for y in range(10, 20):
        t = (y - 10) / 9.0
        xl = round(9 + (3 - 9) * t)
        xr = round(10 + (11 - 10) * t)
        px(img, xl - 1, y, TAN[0])
        px(img, xl + 1, y, TAN[0])
        px(img, xr - 1, y, TAN[0])
        px(img, xr + 1, y, TAN[0])
    for y in range(10, 20):
        t = (y - 10) / 9.0
        xl = round(9 + (3 - 9) * t)
        xr = round(10 + (11 - 10) * t)
        px(img, xl, y, TAN[5] if y < 14 else TAN[4])
        px(img, xr, y, TAN[3])

    # Strap apex resting over hook saddle
    px(img, 9, 8, TAN[0])
    px(img, 10, 8, TAN[0])
    px(img, 9, 9, TAN[5])
    px(img, 10, 9, TAN[4])

    # Left Satchel body (x=1..13, y=20..32) in 3/4 view
    hline(img, 2, 12, 20, TAN[0])
    px(img, 3, 20, BR[4])   # Brass strap ring left
    px(img, 11, 20, BR[3])  # Brass strap ring right

    # 3/4 Top plane of satchel flap (y=21..23)
    for y in range(21, 24):
        px(img, 1, y, TAN[0])
        px(img, 13, y, TAN[0])
        px(img, 12, y, TAN[2])
    hline(img, 2, 9, 21, TAN[5])
    hline(img, 10, 11, 21, TAN[4])
    hline(img, 2, 8, 22, TAN[5])
    hline(img, 9, 11, 22, TAN[4])
    hline(img, 2, 9, 23, TAN[5])
    hline(img, 10, 11, 23, TAN[3])

    # Front flap (y=24..28) + 3/4 right side gusset with cream book corner peek
    for y in range(24, 29):
        px(img, 1, y, TAN[0])
        px(img, 13, y, TAN[0])
        for x in range(2, 10):
            if x <= 4:
                c = TAN[4]
            elif x <= 7:
                c = TAN[3]
            else:
                c = TAN[2]
            px(img, x, y, c)
        px(img, 10, y, TAN[0])  # Flap right vertical edge
        # Right side gusset (x=11..12)
        if y in (24, 25):
            px(img, 11, y, CR[5] if y == 24 else CR[3])  # Book pages tucked inside
            px(img, 12, y, TAN[2])
        else:
            px(img, 11, y, TAN[1])
            px(img, 12, y, TAN[1])

    # Bottom edge of overlapping flap (y=28)
    hline(img, 2, 10, 28, TAN[0])

    # Lower bag pouch below flap (y=29..31)
    for y in range(29, 32):
        px(img, 1, y, TAN[0])
        px(img, 13, y, TAN[0])
        for x in range(2, 11):
            if y == 29:
                c = TAN[1]
            elif x <= 4:
                c = TAN[3]
            elif x <= 8:
                c = TAN[2]
            else:
                c = TAN[1]
            px(img, x, y, c)
        px(img, 11, y, TAN[1])
        px(img, 12, y, TAN[1])

    hline(img, 2, 12, 32, TAN[0])

    # Single central vertical buckle strap + brass clasp (no symmetry eyes)
    vline(img, 6, 25, 30, TAN[2])
    px(img, 5, 28, BR[5])
    px(img, 6, 28, BR[4])
    px(img, 5, 29, BR[3])
    px(img, 6, 29, BR[1])

    # 8. Right Hanging Leather Satchel (oxblood leather, staggered lower from Hook 3)
    # Strap loop over Hook 3 saddle at (22..23, 12) descending to D-rings at (20, 23) and (28, 23)
    for y in range(13, 23):
        t = (y - 13) / 9.0
        xl = round(22 + (20 - 22) * t)
        xr = round(23 + (28 - 23) * t)
        px(img, xl - 1, y, OX[0])
        px(img, xl + 1, y, OX[0])
        px(img, xr - 1, y, OX[0])
        px(img, xr + 1, y, OX[0])
    for y in range(13, 23):
        t = (y - 13) / 9.0
        xl = round(22 + (20 - 22) * t)
        xr = round(23 + (28 - 23) * t)
        px(img, xl, y, OX[5] if y < 17 else OX[4])
        px(img, xr, y, OX[3])

    px(img, 22, 11, OX[0])
    px(img, 23, 11, OX[0])
    px(img, 22, 12, OX[5])
    px(img, 23, 12, OX[4])

    # Right Satchel body (x=18..30, y=23..36) in 3/4 view
    hline(img, 19, 29, 23, OX[0])
    px(img, 20, 23, BR[4])  # Brass strap ring left
    px(img, 28, 23, BR[3])  # Brass strap ring right

    # 3/4 Top plane (y=24..26)
    for y in range(24, 27):
        px(img, 18, y, OX[0])
        px(img, 30, y, OX[0])
        px(img, 19, y, OX[5])
        px(img, 20, y, OX[5])
    hline(img, 21, 26, 24, OX[5])
    hline(img, 27, 29, 24, OX[4])
    hline(img, 21, 25, 25, OX[5])
    hline(img, 26, 29, 25, OX[4])
    hline(img, 21, 26, 26, OX[6])
    hline(img, 27, 29, OX[4])[0] if False else None
    hline(img, 27, 29, 26, OX[4])

    # Front flap (y=27..31) + 3/4 left side gusset (x=19..20)
    for y in range(27, 32):
        px(img, 18, y, OX[0])
        px(img, 30, y, OX[0])
        px(img, 19, y, OX[3])  # Left gusset lit from top-left
        px(img, 20, y, OX[1])  # Gusset seam
        for x in range(21, 30):
            if x <= 23:
                c = OX[4]
            elif x <= 26:
                c = OX[3]
            else:
                c = OX[2]
            px(img, x, y, c)

    hline(img, 21, 29, 31, OX[0])

    # Lower bag pouch below flap (y=32..35)
    for y in range(32, 36):
        px(img, 18, y, OX[0])
        px(img, 30, y, OX[0])
        px(img, 19, y, OX[2])
        px(img, 20, y, OX[1])
        for x in range(21, 30):
            if y == 32:
                c = OX[1]
            elif x <= 24:
                c = OX[3]
            elif x <= 27:
                c = OX[2]
            else:
                c = OX[1]
            px(img, x, y, c)

    hline(img, 19, 29, 36, OX[0])

    # Single vertical strap + brass buckle on right satchel
    vline(img, 25, 28, 34, OX[2])
    px(img, 25, 31, BR[5])
    px(img, 26, 31, BR[4])
    px(img, 25, 32, BR[3])
    px(img, 26, 32, BR[1])

    return img


def draw_open_clamshell_folio_case() -> Image.Image:
    """
    32x32 px strict 3/4 top-down sprite:
    Flat leather document case opened like a clamshell lying on the ground,
    rectangular perspective trays with blue bookbinder morocco leather covers and
    brown leather spine/corners, crisp document papers visible inside both halves,
    and a gleaming brass clasp on the front edge.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    BL = RAMP["blue"]
    LT = RAMP["cha"]
    CR = RAMP["cream"]
    WH = RAMP["white"]
    BR = RAMP["yellow"]
    OX = RAMP["brick"]
    SH = RAMP["asphalt"]

    def bounds_for_y(y: int) -> tuple[int, int]:
        if y == 3:
            return (7, 24)
        if y == 4:
            return (6, 25)
        if 5 <= y <= 8:
            return (5, 26)
        if 9 <= y <= 13:
            return (4, 27)
        if y == 14:
            return (5, 26)  # Clamshell hinge pinch
        if 15 <= y <= 17:
            return (4, 27)
        if 18 <= y <= 20:
            return (3, 28)
        if 21 <= y <= 27:
            return (2, 29)
        return (3, 28)  # y == 28

    # 1. Soft opaque ground contact shadow around right & bottom edges
    for y in range(5, 28):
        _, xr = bounds_for_y(y)
        px(img, xr + 1, y + 1, SH[0] if y >= 19 else SH[1])
    hline(img, 2, 30, 28, SH[1])
    hline(img, 3, 28, 29, SH[0])
    px(img, 2, 29, SH[1])
    px(img, 29, 29, SH[1])
    hline(img, 5, 27, 30, SH[1])

    # 2. Upper Clamshell Half (y=3..13) lying open on the floor behind the spine
    # Top outline & tiny brass striker slot (y=3)
    hline(img, 7, 9, 3, LT[0])
    hline(img, 10, 14, 3, BL[0])
    hline(img, 15, 16, 3, BR[0])
    hline(img, 17, 21, 3, BL[0])
    hline(img, 22, 24, 3, LT[0])

    # Top rim plane of upper lid (y=4, x=6..25) with brown leather corner caps
    px(img, 6, 4, LT[0])
    px(img, 7, 4, LT[5])
    px(img, 8, 4, LT[4])
    hline(img, 9, 14, 4, BL[3])
    px(img, 15, 4, BR[4])
    px(img, 16, 4, BR[3])
    hline(img, 17, 22, 4, BL[2])
    px(img, 23, 4, LT[3])
    px(img, 24, 4, LT[2])
    px(img, 25, 4, LT[0])

    # Upper tray side rims and recessed leather lining (y=5..12)
    for y in range(5, 13):
        xl, xr = bounds_for_y(y)
        px(img, xl, y, BL[0])
        px(img, xl + 1, y, BL[3] if y <= 8 else BL[2])
        px(img, xr - 1, y, BL[1])
        px(img, xr, y, BL[0])
        # Recessed dark leather interior floor
        inner_color = LT[0] if y == 5 else LT[1]
        hline(img, xl + 2, xr - 2, y, inner_color)

    # Papers visible inside upper half (y=6..12)
    # Lower stacked folio sheet inside upper tray (x=8..24, y=6..12)
    fill_rect(img, 8, 6, 24, 12, CR[4])
    vline(img, 24, 6, 12, CR[2])  # Right stacked page edge
    hline(img, 8, 24, 12, CR[2])  # Bottom stacked page edge
    vline(img, 23, 6, 11, CR[3])

    # Slightly offset top document sheet with dog-eared top-right corner (x=7..22, y=6..11)
    for y in range(6, 12):
        for x in range(7, 23):
            if y == 6 and x <= 16:
                c = WH[6]
            elif x + y <= 23:
                c = CR[6]
            else:
                c = CR[5]
            px(img, x, y, c)
    hline(img, 7, 22, 11, CR[4])

    # Dog-ear fold at top-right of upper sheet (21..22, 6..7)
    px(img, 22, 6, LT[1])
    px(img, 21, 6, CR[3])
    px(img, 21, 7, WH[6])
    px(img, 22, 7, CR[3])

    # Written text lines on upper document (word-broken so it reads as manuscript pages)
    hline(img, 9, 13, 7, CR[1])
    hline(img, 15, 19, 7, CR[2])
    hline(img, 9, 15, 9, CR[1])
    hline(img, 17, 20, 9, CR[2])
    hline(img, 11, 14, 10, CR[2])
    hline(img, 16, 19, 10, CR[2])

    # Diagonal brown leather portfolio corner band tucking papers into upper lid
    px(img, 7, 9, LT[4])
    px(img, 8, 10, LT[4])
    px(img, 9, 11, LT[3])
    px(img, 10, 12, LT[3])
    px(img, 7, 10, LT[2])
    px(img, 8, 11, LT[2])
    px(img, 9, 12, LT[2])
    px(img, 8, 9, CR[3])
    px(img, 9, 10, CR[3])
    px(img, 10, 11, CR[3])

    # 3. Central Leather Clamshell Hinge / Spine (y=13..14)
    px(img, 4, 13, LT[0])
    hline(img, 5, 11, 13, LT[3])
    hline(img, 12, 20, 13, LT[2])
    hline(img, 21, 26, 13, LT[1])
    px(img, 27, 13, LT[0])

    # Pinched hinge crease at y=14 (x=5..26)
    px(img, 5, 14, LT[0])
    hline(img, 6, 13, 14, LT[4])
    hline(img, 14, 20, 14, LT[3])
    hline(img, 21, 25, 14, LT[2])
    px(img, 26, 14, LT[0])

    # 4. Lower Clamshell Half (y=15..28) lying flat in foreground
    # Recessed back inner wall + side blue leather tray walls (y=15..23)
    for y in range(15, 24):
        xl, xr = bounds_for_y(y)
        px(img, xl, y, BL[0])
        px(img, xl + 1, y, BL[4] if y >= 18 else BL[3])
        if xr - xl >= 25:
            px(img, xl + 2, y, BL[2])
            px(img, xr - 2, y, BL[2])
            inner_l, inner_r = xl + 3, xr - 3
        else:
            inner_l, inner_r = xl + 2, xr - 2
        px(img, xr - 1, y, BL[1])
        px(img, xr, y, BL[0])
        hline(img, inner_l, inner_r, y, LT[0] if y == 15 else LT[1])

    # Papers visible inside lower half (y=16..23)
    # Second loose sheet peeking out on the left (x=5..6, y=17..22)
    for y in range(17, 22):
        px(img, 5, y, WH[5])
        px(img, 6, y, CR[3])
    px(img, 5, 22, CR[3])
    px(img, 6, 22, CR[2])

    # Main thick stack of cream folio documents (x=7..25, y=16..23)
    for y in range(16, 22):
        for x in range(7, 24):
            if y == 16 and x <= 18:
                c = WH[6]
            elif x + y <= 32:
                c = CR[6]
            else:
                c = CR[5]
            px(img, x, y, c)
    vline(img, 23, 17, 21, CR[4])

    # Layered paper-stack edges on right (x=24..25) and bottom (y=22..23)
    for y in range(17, 24):
        px(img, 24, y, CR[4] if y % 2 == 1 else CR[2])
        px(img, 25, y, CR[3] if y % 2 == 1 else CR[1])
    for x in range(7, 25):
        px(img, x, 22, CR[4] if x < 13 else CR[3])
        px(img, x, 23, CR[2] if x < 18 else CR[1])

    # Rubricated heading, ink text lines, and small red seal on lower folio
    hline(img, 9, 13, 17, OX[4])
    px(img, 14, 17, OX[3])
    hline(img, 9, 15, 18, CR[2])
    hline(img, 17, 21, 18, CR[2])
    hline(img, 9, 12, 19, CR[1])
    hline(img, 14, 20, 19, CR[2])
    hline(img, 9, 17, 20, CR[2])
    px(img, 20, 20, OX[4])
    px(img, 21, 20, OX[2])

    # 5. Front Rim Top Lip (y=24) & Front Vertical Leather Wall (y=25..28)
    # y=24: top lip with brown leather corner bindings + blue leather wall + brass clasp
    px(img, 2, 24, LT[0])
    hline(img, 3, 5, 24, LT[5])
    hline(img, 6, 12, 24, BL[4])
    hline(img, 19, 25, 24, BL[3])
    hline(img, 26, 28, 24, LT[4])
    px(img, 29, 24, LT[0])

    # y=25: upper front face with subtle leather stitch highlights
    px(img, 2, 25, LT[0])
    hline(img, 3, 5, 25, LT[3])
    hline(img, 6, 12, 25, BL[2])
    for sx in (7, 9, 11):
        px(img, sx, 25, BL[3])
    hline(img, 19, 25, 25, BL[1])
    for sx in (20, 22, 24):
        px(img, sx, 25, BL[2])
    hline(img, 26, 28, 25, LT[2])
    px(img, 29, 25, LT[0])

    # y=26: mid front face
    px(img, 2, 26, LT[0])
    hline(img, 3, 5, 26, LT[2])
    hline(img, 6, 12, 26, BL[1])
    hline(img, 19, 25, 26, BL[1])
    hline(img, 26, 28, 26, LT[1])
    px(img, 29, 26, LT[0])

    # y=27: lower front face
    px(img, 2, 27, LT[0])
    hline(img, 3, 5, 27, LT[1])
    hline(img, 6, 13, 27, BL[1])
    hline(img, 18, 25, 27, BL[0])
    hline(img, 26, 28, 27, LT[1])
    px(img, 29, 27, LT[0])

    # y=28: bottom outline of front case wall
    hline(img, 3, 5, 28, LT[0])
    hline(img, 6, 25, 28, BL[0])
    hline(img, 26, 28, 28, LT[0])

    # 6. Gleaming Brass Clasp centered on the front edge (x=13..18, y=23..27)
    # Small catch tongue overlapping inner lip at y=23
    px(img, 14, 23, BR[0])
    px(img, 15, 23, BR[5])
    px(img, 16, 23, BR[4])
    px(img, 17, 23, BR[0])

    # Top plane of clasp (y=24)
    px(img, 13, 24, BR[0])
    px(img, 14, 24, BR[5])
    px(img, 15, 24, BR[5])
    px(img, 16, 24, BR[4])
    px(img, 17, 24, BR[4])
    px(img, 18, 24, BR[0])

    # Front upper brass plate (y=25)
    px(img, 13, 25, BR[0])
    px(img, 14, 25, BR[4])
    px(img, 15, 25, BR[3])
    px(img, 16, 25, BR[3])
    px(img, 17, 25, BR[2])
    px(img, 18, 25, BR[0])

    # Front lower brass plate with keyhole (y=26)
    px(img, 13, 26, BR[0])
    px(img, 14, 26, BR[3])
    px(img, 15, 26, BR[0])  # Keyhole
    px(img, 16, 26, BR[2])
    px(img, 17, 26, BR[1])
    px(img, 18, 26, BR[0])

    # Clasp bottom outline (y=27)
    hline(img, 14, 17, 27, BR[0])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-librarian-satchel-tree", (32, 48), draw_librarian_satchel_tree()),
        ("fa-open-clamshell-folio-case", (32, 32), draw_open_clamshell_folio_case()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()