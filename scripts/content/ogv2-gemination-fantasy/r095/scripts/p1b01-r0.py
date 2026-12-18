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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, col)


def vline(img: Image.Image, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, col)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, col)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"{sprite_id}: disallowed RGB {(r, g, b)} at ({x}, {y})")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def draw_flask_shaped_drawer_chest() -> Image.Image:
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    blue = PAL["blue"]
    cedar = PAL["cedar"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]

    # Contact shadow under broad triangular base
    hline(img, 2, 29, 44, asphalt[1])
    hline(img, 2, 29, 45, asphalt[1])
    hline(img, 3, 28, 45, asphalt[0])
    hline(img, 5, 26, 46, asphalt[1])
    px(img, 1, 44, asphalt[1])
    px(img, 30, 44, asphalt[1])

    # Flask shoulder back/top plane profile (3/4 top depth above front face)
    def back_xl(y: int) -> int:
        if y <= 11:
            return 9
        if y <= 13:
            return 8
        if y <= 16:
            return 7
        if y <= 19:
            return 6
        if y <= 22:
            return 5
        if y <= 25:
            return 4
        if y <= 27:
            return 3
        return 2

    def front_xl(y: int) -> int:
        if y <= 19:
            return 10
        if y <= 21:
            return 9
        if y <= 23:
            return 8
        if y <= 26:
            return 7
        if y <= 29:
            return 6
        if y <= 32:
            return 5
        if y <= 35:
            return 4
        if y <= 38:
            return 3
        return 2

    # 1. Draw visible 3/4 sloping top-shoulder planes (y = 10..39)
    for y in range(10, 40):
        xl = back_xl(y)
        xr = 31 - xl
        for x in range(xl + 1, xr):
            if x <= 15:
                shade = blue[5] if (x == xl + 1 and y < 32) else blue[4]
                if y in (16, 22, 28, 34) and x > xl + 1:
                    shade = blue[3]
            else:
                shade = blue[3] if x < xr - 2 else blue[2]
                if y in (16, 22, 28, 34):
                    shade = blue[2]
            px(img, x, y, shade)
        px(img, xl, y, blue[0])
        px(img, xr, y, blue[0])
    hline(img, 9, 22, 10, blue[0])

    # 2. Draw broad triangular/conical front face of cabinet (y = 18..44)
    for y in range(18, 45):
        fxl = front_xl(y)
        fxr = 31 - fxl
        if y == 18:
            hline(img, fxl, fxr, y, blue[0])
            continue
        for x in range(fxl, fxr + 1):
            if y >= 39 and (x == 2 or x == 29):
                px(img, x, y, blue[0])
            elif x == fxl:
                # Front-left bevel ridge catching top-left light
                px(img, x, y, blue[5] if y < 39 else blue[4])
            elif x == fxr:
                # Front-right corner crease separating right shoulder plane from front face
                px(img, x, y, blue[1])
            else:
                if x == 3 and y >= 39:
                    col = blue[4]
                elif x <= 14:
                    col = blue[3]
                elif x <= 23:
                    col = blue[2] if y > 34 else blue[3]
                else:
                    col = blue[2] if y < 36 else blue[1]
                # Subtle horizontal wood grain accents on front stiles
                if y in (23, 30, 37) and (x < fxl + 3 or x > fxr - 3):
                    col = blue[2] if col == blue[3] else blue[1]
                px(img, x, y, col)

    # Base moulding & bracket feet (y = 40..44)
    hline(img, 3, 17, 40, blue[4])
    hline(img, 18, 28, 40, blue[3])
    hline(img, 3, 16, 41, blue[2])
    hline(img, 17, 28, 41, blue[1])
    hline(img, 3, 28, 42, blue[1])
    hline(img, 8, 23, 42, blue[0])

    # Left foot (x = 2..7), right foot (x = 24..29), recessed shadow arch between
    for y in (43, 44):
        hline(img, 8, 23, y, asphalt[0])
    px(img, 2, 43, blue[0])
    hline(img, 3, 6, 43, blue[2])
    px(img, 3, 43, blue[3])
    px(img, 7, 43, blue[0])
    hline(img, 2, 7, 44, blue[0])

    px(img, 24, 43, blue[0])
    hline(img, 25, 28, 43, blue[1])
    px(img, 29, 43, blue[0])
    hline(img, 24, 29, 44, blue[0])

    # Helper to draw an inset wooden drawer with brass hardware
    def draw_drawer(x0: int, y0: int, x1: int, y1: int) -> None:
        # Outer inset groove
        hline(img, x0, x1, y0, blue[1])
        vline(img, x0, y0, y1, blue[1])
        hline(img, x0, x1, y1, blue[0])
        vline(img, x1, y0, y1, blue[0])
        # Lit drawer face
        mid_x = (x0 + x1) // 2
        hline(img, x0 + 1, mid_x + 1, y0 + 1, blue[5])
        hline(img, mid_x + 2, x1 - 1, y0 + 1, blue[4])
        for yy in range(y0 + 2, y1):
            for xx in range(x0 + 1, x1):
                if xx == x0 + 1:
                    c = blue[4]
                elif xx == x1 - 1 or yy == y1 - 1:
                    c = blue[2]
                else:
                    c = blue[3] if xx <= mid_x + 2 else blue[2]
                px(img, xx, yy, c)

    # 3. Three progressively wider drawers across front
    # Top narrow drawer: width 10 (x = 11..20, y = 19..24)
    draw_drawer(11, 19, 20, 24)
    px(img, 15, 21, yellow[5])
    px(img, 16, 21, yellow[3])
    px(img, 15, 22, yellow[0])
    px(img, 16, 22, yellow[0])

    # Middle drawer: width 14 (x = 9..22, y = 26..31)
    draw_drawer(9, 26, 22, 31)
    px(img, 14, 28, yellow[5])
    px(img, 15, 28, yellow[4])
    px(img, 16, 28, yellow[3])
    px(img, 17, 28, yellow[2])
    hline(img, 14, 17, 29, yellow[0])

    # Bottom broad drawer: width 20 (x = 6..25, y = 33..39)
    draw_drawer(6, 33, 25, 39)
    # Twin brass pulls emphasizing broad width
    for kx in (10, 20):
        px(img, kx, 35, yellow[5])
        px(img, kx + 1, 35, yellow[3])
        px(img, kx, 36, yellow[2])
        px(img, kx + 1, 36, yellow[1])
        px(img, kx, 37, yellow[0])
        px(img, kx + 1, 37, yellow[0])

    # 4. Blue wooden neck collar / rim (y = 7..17, x = 9..22)
    hline(img, 11, 20, 7, blue[0])
    px(img, 10, 8, blue[0])
    hline(img, 11, 15, 8, blue[4])
    hline(img, 16, 20, 8, blue[3])
    px(img, 21, 8, blue[0])

    for y in range(9, 13):
        px(img, 9, y, blue[0])
        px(img, 10, y, blue[5] if y >= 11 else blue[4])
        px(img, 11, y, blue[4])
        hline(img, 12, 19, y, blue[1])
        px(img, 20, y, blue[3])
        px(img, 21, y, blue[3] if y == 12 else blue[2])
        px(img, 22, y, blue[0])

    px(img, 10, 13, blue[0])
    hline(img, 11, 16, 13, blue[5])
    hline(img, 17, 20, 13, blue[4])
    px(img, 21, 13, blue[0])

    for y in range(14, 17):
        px(img, 10, y, blue[0])
        px(img, 11, y, blue[3])
        hline(img, 12, 14, y, blue[4])
        hline(img, 15, 17, y, blue[3])
        hline(img, 18, 19, y, blue[2])
        px(img, 20, y, blue[1])
        px(img, 21, y, blue[0])
    hline(img, 10, 21, 17, blue[0])

    # 5. Narrow cork-colored cap seated in neck collar (y = 1..11, x = 11..20)
    # Top oval plane of cork stopper (y = 1..5)
    hline(img, 13, 18, 1, cedar[0])
    px(img, 12, 2, cedar[0])
    hline(img, 13, 16, 2, cedar[6])
    hline(img, 17, 18, 2, cedar[5])
    px(img, 19, 2, cedar[0])

    px(img, 11, 3, cedar[0])
    hline(img, 12, 15, 3, cedar[5])
    px(img, 13, 3, cedar[6])
    hline(img, 16, 19, 3, cedar[4])
    px(img, 17, 3, cedar[3])
    px(img, 20, 3, cedar[0])

    px(img, 11, 4, cedar[0])
    hline(img, 12, 15, 4, cedar[5])
    px(img, 14, 4, cedar[3])
    hline(img, 16, 19, 4, cedar[4])
    px(img, 20, 4, cedar[0])

    px(img, 11, 5, cedar[0])
    hline(img, 12, 16, 5, cedar[6])
    hline(img, 17, 19, 5, cedar[5])
    px(img, 20, 5, cedar[0])

    # Front cylinder of cork cap (y = 6..11)
    for y in range(6, 9):
        px(img, 11, y, cedar[0])
        px(img, 12, y, cedar[3])
        px(img, 13, y, cedar[5])
        px(img, 14, y, cedar[4])
        px(img, 15, y, cedar[4])
        px(img, 16, y, cedar[3])
        px(img, 17, y, cedar[2])
        px(img, 18, y, cedar[2])
        px(img, 19, y, cedar[1])
        px(img, 20, y, cedar[0])
    # Cork pores/speckles
    px(img, 14, 7, cedar[2])
    px(img, 16, 6, cedar[5])
    px(img, 17, 8, cedar[1])

    for y in (9, 10):
        px(img, 12, y, cedar[0])
        px(img, 13, y, cedar[4])
        px(img, 14, y, cedar[4] if y == 9 else cedar[3])
        px(img, 15, y, cedar[3])
        px(img, 16, y, cedar[2])
        px(img, 17, y, cedar[2] if y == 9 else cedar[1])
        px(img, 18, y, cedar[1])
        px(img, 19, y, cedar[0])
    px(img, 15, 9, cedar[1])
    hline(img, 13, 18, 11, cedar[0])

    return img


def draw_pigment_slab_sled() -> Image.Image:
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    ash = PAL["soil"]       # Pale muted greyish-tan ashwood with dark outline soil[0]
    ochre = PAL["yellow"]   # Rich golden ochre pigment
    teal = PAL["teal"]      # Deep mineral teal pigment
    brick = PAL["brick"]    # Earthy brick-red pigment
    asphalt = PAL["asphalt"]

    # 1. Soft contact shadow under low sled runners
    hline(img, 2, 41, 15, asphalt[1])
    hline(img, 4, 38, 15, asphalt[0])
    hline(img, 2, 42, 14, asphalt[1])
    hline(img, 39, 44, 11, asphalt[1])

    # 2. Far (back) ashwood runner + rear heel + upturned far runner tip (x = 40..46)
    # Rear heel of far runner
    hline(img, 1, 3, 6, ash[0])
    px(img, 1, 7, ash[0])
    hline(img, 2, 3, 7, ash[4])
    hline(img, 1, 3, 8, ash[0])

    # Far runner body emerging on right towards upturned tip
    hline(img, 36, 40, 6, ash[0])
    hline(img, 36, 40, 7, ash[5])
    hline(img, 36, 40, 8, ash[3])
    hline(img, 36, 40, 9, ash[0])

    # Far upturned runner tip curving cleanly to y = 1..5 at x = 41..46
    far_tip_cols = [
        (41, 5, 8, [ash[0], ash[5], ash[3], ash[0]]),
        (42, 4, 7, [ash[0], ash[5], ash[4], ash[0]]),
        (43, 3, 6, [ash[0], ash[5], ash[3], ash[0]]),
        (44, 2, 5, [ash[0], ash[5], ash[3], ash[0]]),
        (45, 1, 4, [ash[0], ash[5], ash[2], ash[0]]),
        (46, 1, 3, [ash[0], ash[0], ash[0]]),
    ]
    for x, y0, y1, cols in far_tip_cols:
        for idx, yy in enumerate(range(y0, y1 + 1)):
            px(img, x, yy, cols[idx])

    # 3. Ashwood sled bed platform (3/4 top surface + front edge thickness, x = 2..39, y = 5..11)
    hline(img, 3, 38, 5, ash[0])
    for y in range(6, 10):
        px(img, 2, y, ash[0])
        for x in range(3, 39):
            c = ash[5] if y == 6 else (ash[4] if y != 8 else ash[3])
            px(img, x, y, c)
        px(img, 39, y, ash[0])
    # Front vertical edge of sled bed
    px(img, 2, 10, ash[0])
    hline(img, 3, 38, 10, ash[3])
    px(img, 39, 10, ash[0])
    hline(img, 2, 38, 11, ash[0])

    # Crossbar connecting front nose to far runner neck
    px(img, 39, 8, ash[4])
    px(img, 40, 8, ash[4])
    px(img, 39, 9, ash[2])
    px(img, 40, 9, ash[0])

    # 4. Short sled stanchions & open shadow gaps between bed and near runner (y = 12)
    hline(img, 3, 36, 12, asphalt[0])
    for sx in (5, 15, 25, 34):
        px(img, sx - 1, 12, ash[0])
        px(img, sx, 12, ash[3])
        px(img, sx + 1, 12, ash[2])
        px(img, sx + 2, 12, ash[0])

    # 5. Near (front) ashwood runner + upturned near runner tip (offset at x = 36..43, y = 5..14)
    px(img, 1, 12, ash[0])
    px(img, 1, 13, ash[0])
    px(img, 2, 12, ash[0])
    hline(img, 2, 36, 13, ash[4])
    for gx in (8, 19, 29):
        px(img, gx, 13, ash[5])
    hline(img, 2, 36, 14, ash[0])

    near_tip_cols = [
        (37, 11, 14, [ash[0], ash[5], ash[3], ash[0]]),
        (38, 10, 13, [ash[0], ash[5], ash[3], ash[0]]),
        (39, 9, 12, [ash[0], ash[5], ash[3], ash[0]]),
        (40, 7, 11, [ash[0], ash[5], ash[4], ash[2], ash[0]]),
        (41, 6, 10, [ash[0], ash[5], ash[3], ash[2], ash[0]]),
        (42, 5, 8, [ash[0], ash[5], ash[2], ash[0]]),
        (43, 5, 7, [ash[0], ash[0], ash[0]]),
    ]
    for x, y0, y1, cols in near_tip_cols:
        for idx, yy in enumerate(range(y0, y1 + 1)):
            px(img, x, yy, cols[idx])

    # Helper to draw a thick 3/4 top-down chiseled pigment slab
    def draw_slab(x0: int, y0: int, x1: int, ramp: list[tuple[int, int, int, int]], hi_idx: int) -> None:
        # ramp indices: 0=outline, 1=deep, 2=dark, 3=mid, 4=light, hi_idx=highlight
        c_out = ramp[0]
        c_deep = ramp[1]
        c_dark = ramp[2]
        c_mid = ramp[3]
        c_top = ramp[4] if hi_idx >= 5 else ramp[3]
        c_hi = ramp[hi_idx]

        # Top outline (y0)
        hline(img, x0 + 1, x1 - 1, y0, c_out)

        # 3/4 Top plane (4px tall: y0+1 .. y0+4)
        for yy in range(y0 + 1, y0 + 5):
            px(img, x0, yy, c_out)
            for xx in range(x0 + 1, x1):
                col = c_top
                if yy == y0 + 1 and xx < x1 - 2:
                    col = c_hi
                elif xx == x0 + 1 and yy < y0 + 4:
                    col = c_hi
                elif yy == y0 + 4:
                    # Front top bevel catching light on left, stepping down on right
                    col = c_hi if xx <= (x0 + x1) // 2 + 1 else c_top
                px(img, xx, yy, col)
            px(img, x1, yy, c_out)

        # Pressed mineral stamp/indent detail on top plane
        hline(img, x0 + 3, x1 - 4, y0 + 2, c_mid)
        px(img, x0 + 3, y0 + 3, c_mid)
        hline(img, x0 + 4, x1 - 3, y0 + 3, c_hi)

        # Thick front face + slight right bevel shade (3px tall: y0+5 .. y0+7)
        for dy, yy in enumerate(range(y0 + 5, y0 + 8)):
            px(img, x0, yy, c_out)
            for xx in range(x0 + 1, x1):
                if xx >= x1 - 2:
                    # Shaded right chamfer/side thickness
                    col = c_dark if dy == 0 else c_deep
                elif dy == 0:
                    col = c_top if xx == x0 + 1 else c_mid
                elif dy == 1:
                    col = c_mid if xx <= (x0 + x1) // 2 else c_dark
                else:
                    col = c_dark if xx <= x0 + 3 else c_deep
                px(img, xx, yy, col)
            px(img, x1, yy, c_out)
        # Chalky mineral texture fleck on front face
        px(img, x0 + 3, y0 + 6, c_top)
        px(img, x1 - 4, y0 + 5, c_dark)

        # Bottom outline (y0+8)
        hline(img, x0, x1, y0 + 8, c_out)

    # 6. Three thick pigment slabs staggered/offset in Y above the upturned runner tips
    # Slab 1: Ochre (x = 4..14, y = 1..9 — offset toward back of sled deck)
    draw_slab(4, 1, 14, ochre, 5)
    # Cast shadow from Slab 1 onto sled deck
    vline(img, 15, 6, 9, ash[2])

    # Slab 2: Teal (x = 15..25, y = 2..10 — offset forward on sled deck)
    draw_slab(15, 2, 25, teal, 5)

    # Slab 3: Brick red (x = 26..36, y = 1..9 — offset back & elevated just behind the two upturned runner tips)
    draw_slab(26, 1, 36, brick, 6)
    # Cast shadow of brick slab onto sled nose deck
    vline(img, 37, 6, 9, ash[2])
    hline(img, 27, 36, 10, ash[2])

    return img


def draw_split_bamboo_tincture_cups() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    bam = PAL["foliage"]    # Green bamboo fronts + dark outline foliage[0]
    pith = PAL["moss"]      # Inner bamboo cut wall shading
    straw = PAL["straw"]    # Wide woven straw band + pale cut bamboo bevel
    amber = PAL["orange"]   # Glowing amber tincture liquid
    asphalt = PAL["asphalt"]

    # 1. Soft contact shadow under bound cluster of three bamboo cups
    hline(img, 2, 29, 28, asphalt[1])
    hline(img, 3, 28, 29, asphalt[0])
    px(img, 2, 29, asphalt[1])
    px(img, 29, 29, asphalt[1])
    hline(img, 5, 26, 30, asphalt[1])
    hline(img, 11, 20, 30, asphalt[0])

    def draw_bamboo_cup(
        x0: int,
        x1: int,
        top_profile: list[int],
        lip_profile: list[int],
        liq_y0: int,
        y_bot: int,
        node_ys: tuple[int, ...],
    ) -> None:
        w = x1 - x0 + 1
        # Cylindrical green bamboo front from top arch down to y_bot
        for idx, x in enumerate(range(x0, x1 + 1)):
            yt = top_profile[idx]
            yl = lip_profile[idx]
            if idx == 0 or idx == w - 1:
                vline(img, x, yt + 1, y_bot - 1, bam[0])
                continue

            # Green culm shading (light from top-left)
            if idx == 1:
                base_c = bam[3]
            elif idx in (2, 3):
                base_c = bam[5]
            elif idx in (4, 5):
                base_c = bam[4]
            elif idx in (6, 7):
                base_c = bam[3] if idx == 6 else bam[2]
            else:
                base_c = bam[1]

            for y in range(yl, y_bot):
                c = base_c
                if y == yl:
                    # Bright front rim of green outer rind right under the slanted cut
                    c = bam[6] if idx in (2, 3, 4) else (bam[4] if idx < 7 else bam[2])
                elif y in node_ys:
                    # Raised bamboo node ridge
                    c = bam[6] if idx in (2, 3) else (bam[5] if idx in (1, 4, 5) else bam[3])
                elif (y - 1) in node_ys:
                    # Node shadow crease
                    c = bam[2] if idx in (2, 3, 4) else bam[1]
                elif y == y_bot - 1:
                    c = bam[2] if idx in (2, 3, 4) else bam[1]
                px(img, x, y, c)

            # Bottom outline
            px(img, x, y_bot, bam[0])

        # Slanted open mouth (pale bamboo pith rim + inner hollow wall + horizontal amber liquid pool)
        for idx, x in enumerate(range(x0, x1 + 1)):
            yt = top_profile[idx]
            yl = lip_profile[idx]
            px(img, x, yt, bam[0])
            if idx == 0 or idx == w - 1:
                continue

            for y in range(yt + 1, yl):
                # Rim thickness along top arch, left/right cut edges, and lower front lip
                is_top_rim = (y == yt + 1)
                is_bot_rim = (y == yl - 1)
                is_side_rim = (idx == 1 or idx == w - 2)

                if is_top_rim or is_bot_rim or is_side_rim:
                    if idx <= 4 and not is_bot_rim:
                        px(img, x, y, straw[5] if idx in (2, 3) else straw[4])
                    elif is_bot_rim:
                        px(img, x, y, straw[5] if idx in (2, 3, 4) else pith[4])
                    else:
                        px(img, x, y, pith[4] if y < liq_y0 else pith[3])
                else:
                    # Interior hollow of slanted bamboo mouth
                    if y < liq_y0:
                        # Exposed pale inner bamboo wall above liquid surface
                        px(img, x, y, straw[3] if idx >= 5 else straw[2])
                    elif y == liq_y0:
                        # Back horizontal meniscus of amber tincture
                        px(img, x, y, amber[1] if idx <= 3 else amber[2])
                    else:
                        # Rich glowing amber liquid surface
                        if y == liq_y0 + 1 and idx in (3, 4):
                            px(img, x, y, amber[5])  # Specular liquid glint
                        elif idx <= 5 and y <= yl - 3:
                            px(img, x, y, amber[4])
                        elif idx >= w - 3 or y == yl - 2:
                            px(img, x, y, amber[2])
                        else:
                            px(img, x, y, amber[3])

    # 2. Cup 1 (Left, Tallest: x = 2..11, y = 1..28) — slanted down-right & forward
    cup1_top = [3, 2, 1, 1, 1, 2, 2, 3, 3, 4]
    cup1_lip = [8, 9, 10, 10, 11, 11, 11, 10, 10, 9]
    draw_bamboo_cup(2, 11, cup1_top, cup1_lip, liq_y0=5, y_bot=28, node_ys=(14, 26))

    # 3. Cup 3 (Right, Shortest: x = 20..29, y = 6..28) — slanted down-right & forward
    cup3_top = [8, 7, 6, 6, 7, 7, 8, 8, 9, 9]
    cup3_lip = [13, 14, 14, 15, 15, 15, 15, 14, 14, 13]
    draw_bamboo_cup(20, 29, cup3_top, cup3_lip, liq_y0=10, y_bot=28, node_ys=(25,))

    # 4. Cup 2 (Center, Medium height, 1px forward: x = 11..20, y = 4..29) — slanted down-left & forward
    cup2_top = [6, 5, 5, 4, 4, 4, 4, 5, 5, 6]
    cup2_lip = [11, 12, 13, 13, 13, 13, 13, 12, 12, 11]
    draw_bamboo_cup(11, 20, cup2_top, cup2_lip, liq_y0=8, y_bot=29, node_ys=(16, 26))

    # 5. Single wide woven straw band wrapping tightly around all three cups (x = 1..30, y = 18..24)
    for x in range(1, 31):
        # Curve band 1px lower across center forward cup for 3D bundle contour
        yb = 19 if (11 <= x <= 20) else 18
        if x == 1 or x == 30:
            vline(img, x, yb + 1, yb + 4, straw[0])
            continue

        # Contact shadow cast onto green bamboo immediately below straw band
        if 3 <= x <= 28:
            px(img, x, yb + 6, bam[1] if x not in (11, 20) else bam[0])

        px(img, x, yb, straw[0])
        px(img, x, yb + 5, straw[0])

        # Crevice pinch shadows between bamboo stalks at x = 11 and x = 20
        if x in (11, 20):
            for dy in range(1, 5):
                px(img, x, yb + dy, straw[1] if dy >= 3 else straw[2])
            continue

        # Braided horizontal straw strands shaded from top-left light to right shadow
        for dy in range(1, 5):
            weave = (x + dy) % 2 == 0
            if x <= 8:
                c = straw[5] if (dy == 1 and weave) else (straw[4] if weave else straw[3])
            elif x <= 21:
                c = straw[4] if (dy <= 2 and weave) else (straw[3] if weave else straw[2])
            elif x <= 26:
                c = straw[3] if weave else straw[2]
            else:
                c = straw[2] if (dy == 1 and weave) else straw[1]
            if dy == 4 and c in (straw[4], straw[5]):
                c = straw[3]
            px(img, x, yb + dy, c)

    # Central vertical straw binding knot on front of band (x = 14..17, y = 19..24)
    hline(img, 14, 17, 19, straw[0])
    hline(img, 14, 17, 24, straw[0])
    vline(img, 13, 20, 23, straw[1])
    vline(img, 18, 20, 23, straw[0])
    rect(img, 14, 20, 17, 23, straw[3])
    px(img, 14, 20, straw[5])
    px(img, 15, 20, straw[5])
    px(img, 14, 21, straw[4])
    px(img, 16, 21, straw[4])
    px(img, 15, 22, straw[2])
    px(img, 17, 22, straw[2])
    px(img, 16, 23, straw[1])
    px(img, 17, 23, straw[1])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-flask-shaped-drawer-chest", (32, 48), draw_flask_shaped_drawer_chest()),
        ("fa-pigment-slab-sled", (48, 16), draw_pigment_slab_sled()),
        ("fa-split-bamboo-tincture-cups", (32, 32), draw_split_bamboo_tincture_cups()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()