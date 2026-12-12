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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {(r, g, b) for cols in RAMP.values() for (r, g, b, _) in cols}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def draw_col(img: Image.Image, x: int, y_start: int, shades: list[tuple[int, int, int, int]]) -> None:
    for i, c in enumerate(shades):
        px(img, x, y_start + i, c)


def draw_row(img: Image.Image, x_start: int, y: int, shades: list[tuple[int, int, int, int]]) -> None:
    for i, c in enumerate(shades):
        px(img, x_start + i, y, c)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")


def make_giants_seam_ripper() -> Image.Image:
    """32x16 px: Giant's seam ripper lying diagonally in 3/4 view."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    o0, o1, o2, o3, o4, o5 = RAMP["orange"]
    s0, s1, s2, s3, s4, s5, s6 = RAMP["steel"]
    r0, r1, r2, r3, r4, r5 = RAMP["red"]
    sh_core = RAMP["ink"][0]
    sh_soft = RAMP["pavement"][0]

    # 1. Soft opaque contact shadow on the ground beneath grip, ferrule, and red ball
    draw.rectangle([4, 14, 10, 14], fill=sh_core)
    hline(img, 5, 8, 15, sh_soft)
    px(img, 2, 14, sh_soft)
    px(img, 3, 14, sh_core)
    hline(img, 8, 10, 13, sh_core)
    px(img, 11, 13, sh_soft)
    hline(img, 11, 13, 12, sh_soft)
    hline(img, 14, 17, 11, sh_core)
    px(img, 18, 10, sh_soft)
    hline(img, 19, 20, 11, sh_soft)
    hline(img, 21, 23, 12, sh_soft)
    px(img, 24, 11, sh_soft)
    hline(img, 26, 28, 12, sh_core)
    px(img, 25, 11, sh_soft)
    px(img, 29, 11, sh_soft)

    # 2. Bulbous copper grip (x = 1..15), tilted diagonally upward left-to-right
    # Top plane (~40%) brightly lit (o4, o5), front face (~60%) shaded (o3, o2, o1), outlined in o0
    grip_cols = {
        1: (10, [o0, o0, o0]),
        2: (9, [o0, o4, o3, o1, o0]),
        3: (8, [o0, o4, o4, o3, o1, o0]),
        4: (7, [o0, o3, o4, o3, o2, o1, o0]),  # subtle turned copper groove
        5: (6, [o0, o4, o5, o4, o3, o2, o1, o0]),
        6: (6, [o0, o4, o5, o4, o3, o2, o1, o0]),
        7: (5, [o0, o4, o5, o5, o4, o3, o2, o1, o0]),
        8: (5, [o0, o4, o5, o4, o3, o2, o1, o0]),
        9: (5, [o0, o4, o5, o4, o3, o2, o1, o0]),
        10: (5, [o0, o4, o4, o3, o2, o1, o0]),
        11: (6, [o0, o3, o4, o2, o1, o0]),     # subtle turned ring before neck
        12: (6, [o0, o4, o3, o1, o0]),         # pinched neck
        13: (6, [o0, o4, o3, o2, o0]),
        14: (5, [o0, o5, o4, o3, o2, o1, o0]), # flared copper guard collar
        15: (5, [o0, o4, o3, o2, o1, o0]),
    }
    for x, (y0, col) in grip_cols.items():
        draw_col(img, x, y0, col)

    # 3. Steel ferrule & fork base (x = 16..21)
    steel_base_cols = {
        16: (5, [s0, s5, s6, s3, s1, s0]),
        17: (5, [s0, s6, s4, s3, s2, s0]),
        18: (4, [s0, s5, s6, s4, s2, s0]),
        19: (4, [s0, s5, s4, s3, s3, s2, s0]),
        20: (3, [s0, s5, s4, s4, s5, s4, s2, s0]),
        # Inner crescent cutting blade gleams with s6 at the U-throat
        21: (3, [s0, s6, s4, s6, s6, s6, s4, s2, s0]),
    }
    for x, (y0, col) in steel_base_cols.items():
        draw_col(img, x, y0, col)

    # U-throat outline at x = 22 separating upper and lower prongs cleanly
    draw_col(img, 22, 2, [s0, s6, s3, s0])
    vline(img, 22, 6, 7, s0)
    draw_col(img, 22, 8, [s0, s5, s2, s0])

    # 4. Upper steel fork prong: long, tapering diagonally to a sharp needle point (x = 23..30)
    upper_tine_cols = {
        23: (2, [s0, s6, s3, s0]),
        24: (1, [s0, s6, s3, s0]),
        25: (1, [s0, s6, s3, s0]),
        26: (1, [s0, s5, s2, s0]),
        27: (1, [s0, s6, s2, s0]),
        28: (1, [s0, s6, s0]),
        29: (1, [s0, s5, s0]),
        30: (1, [s0, s0]),
    }
    for x, (y0, col) in upper_tine_cols.items():
        draw_col(img, x, y0, col)

    # 5. Lower steel fork prong entering the protective red ball (x = 23..24)
    draw_col(img, 23, 8, [s0, s5, s2, s0])
    draw_col(img, 24, 8, [s0, s4, s0])

    # 6. Red safety ball tipping the shorter lower prong (5x5 sphere at x = 25..29, y = 7..11)
    hline(img, 26, 28, 7, r0)
    hline(img, 26, 28, 11, r0)
    vline(img, 25, 8, 10, r0)
    px(img, 25, 9, r2)  # snug socket transition from steel tine
    vline(img, 29, 8, 10, r0)

    draw_row(img, 26, 8, [r5, r4, r3])
    draw_row(img, 26, 9, [r4, r3, r2])
    draw_row(img, 26, 10, [r2, r1, r1])

    return img


def draw_back_copper_rose(img: Image.Image, cx: int, ty: int) -> None:
    """Draws an upright 15px-wide copper watering-can rose resting on its short neck."""
    o0, o1, o2, o3, o4, o5 = RAMP["orange"]
    sh_core = RAMP["ink"][0]
    sh_soft = RAMP["pavement"][0]

    # Contact shadow under the short neck
    hline(img, cx - 2, cx + 2, ty + 12, sh_core)
    px(img, cx - 3, ty + 12, sh_soft)
    px(img, cx + 3, ty + 12, sh_soft)

    # Top outline of domed perforated disk (dy = 0)
    hline(img, cx - 4, cx + 4, ty, o0)

    # Upper dome top plane (dy = 1..4, ~42% of height)
    px(img, cx - 6, ty + 1, o0)
    px(img, cx - 5, ty + 1, o0)
    draw_row(img, cx - 4, ty + 1, [o5, o5, o4, o4, o4, o3, o3, o3, o2])
    px(img, cx + 5, ty + 1, o0)
    px(img, cx + 6, ty + 1, o0)

    # Perforation row 1 (dy = 2): 2 well-spaced holes
    px(img, cx - 7, ty + 2, o0)
    draw_row(img, cx - 6, ty + 2, [o5, o5, o4, o4, o0, o4, o4, o3, o0, o3, o3, o2, o2])
    px(img, cx + 7, ty + 2, o0)

    # Solid lit copper ridge between perforation rows (dy = 3)
    px(img, cx - 7, ty + 3, o0)
    draw_row(img, cx - 6, ty + 3, [o5, o5, o4, o5, o4, o4, o3, o4, o3, o3, o2, o2, o2])
    px(img, cx + 7, ty + 3, o0)

    # Perforation row 2 (dy = 4): 3 well-spaced holes
    px(img, cx - 7, ty + 4, o0)
    draw_row(img, cx - 6, ty + 4, [o4, o4, o0, o4, o3, o3, o0, o3, o3, o2, o0, o2, o1])
    px(img, cx + 7, ty + 4, o0)

    # Rolled copper rim (dy = 5)
    px(img, cx - 7, ty + 5, o0)
    draw_row(img, cx - 6, ty + 5, [o5, o5, o5, o4, o4, o4, o3, o3, o3, o2, o2, o2, o1])
    px(img, cx + 7, ty + 5, o0)

    # Under-rim shadow crease (dy = 6)
    px(img, cx - 6, ty + 6, o0)
    draw_row(img, cx - 5, ty + 6, [o2, o2, o2, o2, o1, o1, o1, o1, o1, o1, o1])
    px(img, cx + 6, ty + 6, o0)

    # Tapered funnel front face (dy = 7..8)
    px(img, cx - 5, ty + 7, o0)
    draw_row(img, cx - 4, ty + 7, [o3, o3, o3, o2, o2, o2, o1, o1, o1])
    px(img, cx + 5, ty + 7, o0)

    px(img, cx - 4, ty + 8, o0)
    draw_row(img, cx - 3, ty + 8, [o3, o3, o2, o2, o1, o1, o1])
    px(img, cx + 4, ty + 8, o0)

    # Short cylindrical copper neck collar & base resting on ground (dy = 9..11)
    px(img, cx - 3, ty + 9, o0)
    draw_row(img, cx - 2, ty + 9, [o4, o3, o2, o1, o1])
    px(img, cx + 3, ty + 9, o0)

    px(img, cx - 3, ty + 10, o0)
    draw_row(img, cx - 2, ty + 10, [o3, o2, o1, o1, o1])
    px(img, cx + 3, ty + 10, o0)

    hline(img, cx - 2, cx + 2, ty + 11, o0)


def make_copper_watering_roses() -> Image.Image:
    """32x16 px: Three broad copper watering-can roses on short necks, one forward, two behind."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    o0, o1, o2, o3, o4, o5 = RAMP["orange"]
    sh_core = RAMP["ink"][0]
    sh_soft = RAMP["pavement"][0]

    # 1. Back-right rose (cx = 23, ty = 1) and back-left rose (cx = 8, ty = 2), overlapping behind
    draw_back_copper_rose(img, cx=23, ty=1)
    draw_back_copper_rose(img, cx=8, ty=2)

    # Subtle ambient occlusion on the two back roses just outside the front rose's rim
    for y_occ in range(4, 11):
        for x_occ in (7, 23):
            r, g, b, a = img.getpixel((x_occ, y_occ))
            if a == 255 and (r, g, b, 255) in (o3, o4, o5):
                px(img, x_occ, y_occ, o2)

    # 2. Front-center rose (cx = 15, x = 8..22, y = 3..14) with domed perforated disk facing forward
    cx = 15

    # Ground contact shadow under front rose's short neck
    hline(img, cx - 2, cx + 2, 15, sh_core)
    px(img, cx - 3, 15, sh_soft)
    px(img, cx + 3, 15, sh_soft)
    px(img, cx - 3, 14, sh_core)
    px(img, cx + 3, 14, sh_core)

    # Top outline & upper rolled copper bezel (y = 3..4)
    hline(img, cx - 4, cx + 4, 3, o0)
    px(img, cx - 6, 4, o0)
    px(img, cx - 5, 4, o0)
    draw_row(img, cx - 4, 4, [o5, o5, o5, o5, o4, o4, o4, o3, o3])
    px(img, cx + 5, 4, o0)
    px(img, cx + 6, 4, o0)

    # Forward-facing domed perforated disk (y = 5..9) with 7-hole hexagonal rosette pattern
    # y = 5: top pair of holes at dx = -2, +2
    px(img, cx - 7, 5, o0)
    draw_row(img, cx - 6, 5, [o5, o5, o5, o5, o0, o4, o4, o4, o0, o3, o3, o3, o3])
    px(img, cx + 7, 5, o0)

    # y = 6: smooth domed copper strip with specular highlights next to holes
    px(img, cx - 7, 6, o0)
    draw_row(img, cx - 6, 6, [o5, o5, o5, o5, o4, o5, o4, o4, o3, o4, o3, o2, o2])
    px(img, cx + 7, 6, o0)

    # y = 7: middle row of 3 holes at dx = -4, 0, +4
    px(img, cx - 7, 7, o0)
    draw_row(img, cx - 6, 7, [o4, o4, o0, o5, o4, o4, o0, o4, o3, o3, o0, o2, o2])
    px(img, cx + 7, 7, o0)

    # y = 8: smooth lower-mid domed copper strip
    px(img, cx - 7, 8, o0)
    draw_row(img, cx - 6, 8, [o4, o4, o4, o4, o3, o3, o3, o3, o3, o2, o2, o2, o2])
    px(img, cx + 7, 8, o0)

    # y = 9: lower pair of holes at dx = -2, +2
    px(img, cx - 7, 9, o0)
    draw_row(img, cx - 6, 9, [o3, o3, o4, o4, o0, o3, o3, o3, o0, o2, o2, o2, o1])
    px(img, cx + 7, 9, o0)

    # Lower rolled bezel chin (y = 10)
    px(img, cx - 6, 10, o0)
    draw_row(img, cx - 5, 10, [o4, o4, o4, o3, o3, o3, o3, o2, o2, o2, o1])
    px(img, cx + 6, 10, o0)

    # Tapered funnel underside (y = 11)
    px(img, cx - 5, 11, o0)
    draw_row(img, cx - 4, 11, [o2, o2, o2, o1, o1, o1, o1, o1, o1])
    px(img, cx + 5, 11, o0)

    # Short copper neck beneath the forward-tilted head (y = 12..14)
    px(img, cx - 3, 12, o0)
    draw_row(img, cx - 2, 12, [o4, o3, o2, o1, o1])
    px(img, cx + 3, 12, o0)

    px(img, cx - 3, 13, o0)
    draw_row(img, cx - 2, 13, [o3, o2, o1, o1, o1])
    px(img, cx + 3, 13, o0)

    hline(img, cx - 2, cx + 2, 14, o0)

    return img


def make_smiths_scroll_seat() -> Image.Image:
    """32x32 px: Two broad iron strips curl into open spiral arms above a square russet leather seat,
    then sweep down into flat outward-pointing feet."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    k0, k1, k2, k3, k4, k5, k6, k7 = RAMP["kuro"]
    a0, a1, a2, a3, a4, a5, a6, _ = RAMP["aka"]
    o3, o4 = RAMP["orange"][3], RAMP["orange"][4]
    sh_core = RAMP["ink"][0]
    sh_soft = RAMP["pavement"][0]

    # 1. Soft opaque contact shadows under both broad flat outward-pointing feet
    hline(img, 2, 6, 30, sh_core)
    px(img, 1, 30, sh_soft)
    hline(img, 7, 8, 30, sh_soft)
    px(img, 8, 29, sh_soft)

    hline(img, 25, 29, 30, sh_core)
    px(img, 30, 30, sh_soft)
    hline(img, 23, 24, 30, sh_soft)
    px(img, 23, 29, sh_soft)

    # 2. Under-seat forged iron support rail (x = 8..23, y = 22..23)
    hline(img, 9, 15, 22, k3)
    hline(img, 16, 22, 22, k2)
    hline(img, 8, 23, 23, k0)

    # 3. Left broad iron strip: open spiral arm (y = 2..14) -> sweeping leg (y = 15..24) -> flat foot (y = 25..29)
    # Open spiral arm top arch (broad 3/4 top surface clearly visible at y = 3..5)
    hline(img, 3, 7, 2, k0)
    draw_row(img, 2, 3, [k0, k5, k5, k5, k5, k5, k0])
    draw_row(img, 1, 4, [k0, k6, k7, k7, k7, k6, k6, k5, k0])
    draw_row(img, 1, 5, [k0, k6, k5, k5, k5, k5, k5, k4, k0])

    # Open spiral coil leaving a crisp transparent channel inside (x = 4..6, y = 7..10)
    draw_row(img, 1, 6, [k0, k6, k0, k0, k0, k0, k0, k4, k0])
    draw_row(img, 1, 7, [k0, k5, k0])
    draw_row(img, 7, 7, [k0, k4, k0])

    draw_row(img, 1, 8, [k0, k5, k0])
    draw_row(img, 6, 8, [k0, k5, k4, k0])  # curled inner scroll tip

    draw_row(img, 1, 9, [k0, k5, k0])
    hline(img, 6, 8, 9, k0)

    draw_row(img, 1, 10, [k0, k4, k5, k0])
    draw_row(img, 1, 11, [k0, k4, k5, k5, k0, k0, k0, k0])

    # Lower scroll ribbon sweeping inward to clasp the seat side (y = 12..14)
    draw_row(img, 2, 12, [k0, k5, k5, k5, k5, k5, k4])
    draw_row(img, 2, 13, [k0, k3, k5, k5, k5, k5, k4])
    draw_row(img, 3, 14, [k0, k0, k5, k5, k5, k3])

    # Broad iron leg sweeping downward and outward (y = 15..24)
    draw_row(img, 5, 15, [k0, k4, k4, k3])
    draw_row(img, 5, 16, [k0, k4, k4, k3])
    draw_row(img, 5, 17, [k0, k5, k6, k3])  # side rivet highlight
    draw_row(img, 5, 18, [k0, k5, k4, k2])
    draw_row(img, 5, 19, [k0, k5, k4, k2])
    draw_row(img, 4, 20, [k0, k5, k4, k3, k2])
    draw_row(img, 4, 21, [k0, k5, k4, k3, k2])
    draw_row(img, 4, 22, [k0, k5, k4, k3, k3])
    draw_row(img, 4, 23, [k0, k5, k4, k2, k0])
    draw_row(img, 4, 24, [k0, k5, k4, k2, k0])

    # Flat outward-pointing left foot (y = 25..29, x = 1..7)
    draw_row(img, 1, 25, [k0, k0, k0, k5, k5, k3, k0])
    draw_row(img, 1, 26, [k0, k6, k6, k6, k5, k3, k0])  # broad flat top plane of foot
    draw_row(img, 1, 27, [k0, k7, k6, k6, k5, k3, k0])
    draw_row(img, 1, 28, [k0, k2, k2, k2, k2, k1, k0])  # front vertical edge thickness
    hline(img, 1, 7, 29, k0)

    # 4. Right broad iron strip: mirrored silhouette (x -> 31 - x) shaded for top-left light
    hline(img, 24, 28, 2, k0)
    draw_row(img, 23, 3, [k0, k5, k5, k5, k4, k4, k0])
    draw_row(img, 22, 4, [k0, k6, k6, k5, k5, k5, k5, k4, k0])
    draw_row(img, 22, 5, [k0, k5, k4, k4, k4, k4, k4, k3, k0])

    draw_row(img, 22, 6, [k0, k5, k0, k0, k0, k0, k0, k3, k0])
    draw_row(img, 22, 7, [k0, k5, k0])
    draw_row(img, 28, 7, [k0, k3, k0])

    draw_row(img, 22, 8, [k0, k4, k5, k0])  # curled inner scroll tip catching top-left light
    draw_row(img, 28, 8, [k0, k3, k0])

    hline(img, 23, 25, 9, k0)
    draw_row(img, 28, 9, [k0, k3, k0])

    draw_row(img, 27, 10, [k0, k4, k3, k0])
    draw_row(img, 23, 11, [k0, k0, k0, k0, k4, k4, k3, k0])

    draw_row(img, 23, 12, [k3, k4, k4, k4, k4, k4, k0])
    draw_row(img, 23, 13, [k2, k4, k4, k4, k4, k2, k0])
    draw_row(img, 23, 14, [k2, k4, k4, k3, k0, k0])

    # Right sweeping leg (y = 15..24)
    draw_row(img, 23, 15, [k2, k3, k3, k0])
    draw_row(img, 23, 16, [k2, k3, k3, k0])
    draw_row(img, 23, 17, [k2, k5, k3, k0])  # side rivet highlight
    draw_row(img, 23, 18, [k1, k3, k3, k0])
    draw_row(img, 23, 19, [k1, k3, k3, k0])
    draw_row(img, 23, 20, [k1, k3, k4, k3, k0])
    draw_row(img, 23, 21, [k1, k3, k4, k3, k0])
    draw_row(img, 23, 22, [k2, k3, k4, k3, k0])
    draw_row(img, 23, 23, [k0, k2, k4, k3, k0])
    draw_row(img, 23, 24, [k0, k2, k4, k3, k0])

    # Flat outward-pointing right foot (y = 25..29, x = 24..30)
    draw_row(img, 24, 25, [k0, k2, k4, k4, k0, k0, k0])
    draw_row(img, 24, 26, [k0, k3, k4, k5, k5, k4, k0])  # broad flat top plane of foot
    draw_row(img, 24, 27, [k0, k3, k4, k5, k5, k4, k0])
    draw_row(img, 24, 28, [k0, k1, k1, k2, k2, k1, k0])  # front vertical edge thickness
    hline(img, 24, 30, 29, k0)

    # 5. Square russet leather seat in 3/4 view (x = 9..22, y = 10..21)
    # Outlined in a0; top plane y = 10..17 (8px), front apron face y = 18..21 (4px)
    hline(img, 10, 21, 10, a0)
    vline(img, 9, 11, 21, a0)
    vline(img, 22, 11, 21, a0)
    hline(img, 9, 22, 21, a0)

    # Top plane of russet leather cushion (y = 11..17)
    draw_row(img, 10, 11, [a5, a6, a6, a5, a5, a5, a4, a4, a4, a4, a3, a3])
    draw_row(img, 10, 12, [a5, a5, a5, a5, a4, a4, a4, a4, a4, a4, a3, a3])
    draw_row(img, 10, 13, [a5, a4, a5, a3, a4, a4, a4, a5, a3, a4, a3, a3])
    # Subtle tufted leather saddle crease across center of cushion (y = 14)
    draw_row(img, 10, 14, [a5, a4, a3, a2, a3, a3, a3, a3, a2, a3, a3, a2])
    draw_row(img, 10, 15, [a5, a4, a4, a5, a5, a4, a4, a4, a5, a4, a3, a3])
    draw_row(img, 10, 16, [a4, a4, a4, a4, a4, a4, a4, a4, a4, a3, a3, a2])
    # Rolled front welt seam catching top-left light (y = 17)
    draw_row(img, 10, 17, [a5, a5, a5, a5, a5, a4, a4, a4, a4, a4, a3, a3])

    # Shaded front leather apron with three copper upholstery tacks (y = 18..20)
    draw_row(img, 10, 18, [a3, a3, a3, a3, a3, a3, a2, a2, a2, a2, a2, a1])
    draw_row(img, 10, 19, [a2, o4, a2, a2, a2, o4, a2, a1, a1, a1, o3, a1])
    draw_row(img, 10, 20, [a1, a1, a1, a1, a1, a1, a1, a1, a1, a1, a1, a1])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-giants-seam-ripper", (32, 16), make_giants_seam_ripper()),
        ("fa-copper-watering-roses", (32, 16), make_copper_watering_roses()),
        ("fa-smiths-scroll-seat", (32, 32), make_smiths_scroll_seat()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()