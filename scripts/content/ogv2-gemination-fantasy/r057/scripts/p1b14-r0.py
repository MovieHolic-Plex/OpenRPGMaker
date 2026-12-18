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


def hex_to_rgba(hex_str: str) -> tuple:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


C = {ramp: [hex_to_rgba(c) for c in shades] for ramp, shades in PALETTE.items()}
ALLOWED_RGB = {rgba[:3] for shades in C.values() for rgba in shades}


def px(img: Image.Image, x: int, y: int, color: tuple) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def composite_outlined_layer(
    dst: Image.Image,
    pixels: dict,
    outline_color: tuple,
    skip_outline_predicate=None,
) -> None:
    w, h = dst.size
    outlines = set()
    for (x, y) in pixels:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in pixels:
                if skip_outline_predicate and skip_outline_predicate(nx, ny):
                    continue
                outlines.add((nx, ny))
    for (ox, oy) in outlines:
        dst.putpixel((ox, oy), outline_color)
    for (ix, iy), col in pixels.items():
        if 0 <= ix < w and 0 <= iy < h:
            dst.putpixel((ix, iy), col)


def draw_conch_planter() -> Image.Image:
    """32x32 chalk-white conch planter on its side, 3 broad fern fronds, ridged spiral right."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    W = C["white"]
    F = C["foliage"]
    S = C["soil"]
    K = C["kinari"]
    PV = C["pavement"]
    INK = C["ink"]

    # 1. Soft opaque ground contact shadow
    hline(img, 5, 25, 27, PV[0])
    hline(img, 4, 27, 28, PV[0])
    hline(img, 6, 23, 28, INK[0])
    hline(img, 5, 25, 29, PV[0])
    hline(img, 7, 19, 29, INK[0])
    hline(img, 8, 17, 30, PV[0])

    # 2. Chalk-white conch body & stepped spiral tapering to the right
    # Column vertical spans (y_top, y_bot) for x = 2..30
    shell_spans = {
        2: (21, 23),
        3: (19, 25),
        4: (17, 26),
        5: (16, 27),
        6: (15, 28),
        7: (15, 28),
        8: (15, 29),
        9: (15, 29),
        10: (15, 29),
        11: (15, 29),
        12: (15, 29),
        13: (15, 29),
        14: (15, 29),
        15: (15, 28),
        16: (15, 28),
        17: (16, 28),
        # Whorl 1 (shoulder ridge collar)
        18: (16, 27),
        19: (16, 27),
        20: (17, 27),
        21: (18, 26),
        # Whorl 2
        22: (17, 26),
        23: (18, 26),
        24: (19, 25),
        # Whorl 3
        25: (19, 25),
        26: (20, 25),
        27: (21, 24),
        # Tapering apex tip
        28: (21, 24),
        29: (22, 24),
        30: (22, 23),
    }

    shell_px = {}
    for x, (yt, yb) in shell_spans.items():
        height = max(1, yb - yt)
        for y in range(yt + 1, yb):
            rel = (y - yt) / height
            if rel < 0.25:
                col = W[5] if x < 24 else W[4]
            elif rel < 0.55:
                col = W[4] if x < 17 else W[3]
            elif rel < 0.80:
                col = W[3] if x < 14 else W[2]
            else:
                col = W[2] if x < 10 else W[1]
            shell_px[(x, y)] = col

    # Outline & fill conch body
    for x, (yt, yb) in shell_spans.items():
        px(img, x, yt, W[0])
        px(img, x, yb, W[0])
    vline(img, 2, 21, 23, W[0])
    vline(img, 30, 22, 23, W[0])
    for x in range(3, 30):
        yt, yb = shell_spans[x]
        lt, lb = shell_spans[x - 1]
        rt, rb = shell_spans[x + 1]
        for y in range(yt, yb + 1):
            if y < lt or y > lb or y < rt or y > rb:
                px(img, x, y, W[0])
    for (x, y), col in shell_px.items():
        px(img, x, y, col)
    # Crisp inner apex highlight at x=29
    px(img, 29, 23, W[3])
    px(img, 28, 22, W[5])
    px(img, 28, 23, W[2])

    # Curved axial growth ribs & highlights on main chalk belly
    for rx, ry in [(4, 20), (4, 21), (5, 21), (5, 22), (7, 22), (8, 23), (11, 22), (12, 23), (15, 22)]:
        px(img, rx, ry, W[5])
    for rx, ry in [(6, 22), (6, 23), (8, 24), (9, 25), (12, 24), (13, 25), (15, 23), (16, 24)]:
        px(img, rx, ry, W[2])
    # Shoulder tubercles / knobs on body whorl
    px(img, 16, 18, W[6])
    px(img, 16, 19, W[5])
    px(img, 16, 20, W[2])

    # Stepped spiral suture creases & knobby ridge highlights tapering right
    # Suture 0 (x=17..18)
    for sy in range(17, 21):
        px(img, 17, sy, W[2])
    for sy in range(21, 26):
        px(img, 18, sy, W[1])
    px(img, 17, 26, W[1])
    px(img, 17, 27, W[0])
    # Whorl 1 ridge bumps (x=18..20)
    px(img, 18, 17, W[6])
    px(img, 19, 17, W[6])
    px(img, 19, 18, W[5])
    px(img, 19, 20, W[6])
    px(img, 20, 20, W[5])
    px(img, 19, 21, W[2])

    # Suture 1 (x=21)
    px(img, 21, 19, W[2])
    for sy in range(20, 25):
        px(img, 21, sy, W[1])
    px(img, 21, 25, W[0])
    # Whorl 2 ridge bumps (x=22..23)
    px(img, 22, 18, W[6])
    px(img, 23, 19, W[6])
    px(img, 22, 20, W[5])
    px(img, 23, 21, W[4])
    px(img, 22, 21, W[2])

    # Suture 2 (x=24)
    px(img, 24, 20, W[2])
    for sy in range(21, 24):
        px(img, 24, sy, W[1])
    px(img, 24, 24, W[0])
    # Whorl 3 ridge bumps (x=25..26)
    px(img, 25, 20, W[6])
    px(img, 26, 21, W[5])
    px(img, 25, 22, W[4])

    # Suture 3 (x=27)
    px(img, 27, 22, W[2])
    px(img, 27, 23, W[1])

    # 3. Hollowed planter opening & dark potting soil (3/4 top plane)
    # Back chalk rim of aperture
    hline(img, 6, 15, 15, W[0])
    hline(img, 6, 15, 16, W[5])
    # Rich soil bed inside opening
    for sy in range(16, 20):
        for sx in range(6, 16):
            if sy == 16 and (sx == 6 or sx == 15):
                continue
            col = S[1] if sy == 16 else (S[2] if sx < 12 else S[1])
            px(img, sx, sy, col)
    hline(img, 7, 14, 16, S[0])
    px(img, 7, 17, S[3])
    px(img, 8, 18, S[4])
    px(img, 10, 18, S[3])
    px(img, 13, 17, S[2])

    # 4. Three broad green fern fronds rising from the soil opening
    # Frond 2 (Center-back tall upright broad frond)
    frond_center = {}
    center_rows = {
        2: (13, 13),
        3: (12, 14),
        4: (11, 15),
        5: (11, 14),
        6: (10, 16),
        7: (10, 15),
        8: (9, 17),
        9: (10, 16),
        10: (10, 15),
        11: (9, 16),
        12: (10, 15),
        13: (11, 14),
        14: (10, 15),
        15: (11, 13),
        16: (11, 12),
    }
    for y, (x0, x1) in center_rows.items():
        mid = 13 if y <= 10 else 12
        for x in range(x0, x1 + 1):
            if x == mid:
                col = F[5] if y <= 11 else F[4]
            elif x < mid:
                col = F[6] if (y <= 9 and (y + x) % 2 == 0) else (F[5] if y <= 12 else F[3])
            else:
                col = F[4] if y <= 8 else (F[3] if y <= 12 else F[2])
            if y >= 15:
                col = F[2] if x >= mid else F[3]
            frond_center[(x, y)] = col
    composite_outlined_layer(
        img,
        frond_center,
        F[0],
        skip_outline_predicate=lambda nx, ny: ny >= 17,
    )

    # Frond 3 (Right-arching broad frond hovering cleanly above the tapering spiral)
    frond_right = {}
    right_cols = {
        13: (15, 17, 16),
        14: (13, 16, 15),
        15: (11, 15, 13),
        16: (10, 14, 12),
        17: (8, 13, 11),
        18: (7, 12, 10),
        19: (6, 12, 9),
        20: (7, 11, 9),
        21: (6, 12, 8),
        22: (6, 11, 8),
        23: (7, 11, 8),
        24: (7, 10, 8),
        25: (8, 10, 9),
        26: (9, 10, 9),
    }
    for x, (yt, yb, ym) in right_cols.items():
        for y in range(yt, yb + 1):
            if y == ym:
                col = F[5] if x >= 17 else F[4]
            elif y < ym:
                col = F[6] if (x + y) % 2 == 0 else F[5]
            else:
                col = F[3] if y == ym + 1 else F[2]
            if x <= 15 and y >= 15:
                col = F[2]
            frond_right[(x, y)] = col
    composite_outlined_layer(
        img,
        frond_right,
        F[0],
        skip_outline_predicate=lambda nx, ny: ny >= 18 and nx <= 15,
    )

    # Frond 1 (Left-arching broad frond)
    frond_left = {}
    left_cols = {
        2: (8, 10, 9),
        3: (7, 11, 8),
        4: (6, 12, 8),
        5: (6, 13, 9),
        6: (7, 14, 10),
        7: (8, 14, 11),
        8: (10, 15, 13),
        9: (12, 17, 15),
        10: (15, 17, 16),
    }
    for x, (yt, yb, ym) in left_cols.items():
        for y in range(yt, yb + 1):
            if y == ym:
                col = F[5] if x <= 7 else F[4]
            elif y < ym:
                col = F[6] if y == yt or (x + y) % 2 == 0 else F[5]
            else:
                col = F[4] if y == ym + 1 else (F[3] if y <= ym + 2 else F[2])
            if x >= 9 and y >= 16:
                col = F[2]
            frond_left[(x, y)] = col
    composite_outlined_layer(
        img,
        frond_left,
        F[0],
        skip_outline_predicate=lambda nx, ny: ny >= 18 and nx >= 8,
    )

    # Tuck soil clods & warm inner nacre lip + scalloped front chalk rim in front of stem bases
    px(img, 8, 18, S[3])
    px(img, 9, 18, S[2])
    px(img, 11, 17, S[1])
    px(img, 12, 18, S[2])
    px(img, 14, 18, S[1])

    # Warm inner lip blush (y=19)
    for x in range(6, 15):
        px(img, x, 19, K[4] if x < 11 else K[3])
    px(img, 5, 18, W[6])
    px(img, 5, 19, W[5])

    # Scalloped chalk-white front lip (y=20) & under-lip crease (y=21)
    for x in range(5, 16):
        is_crest = x in (5, 6, 7, 9, 10, 12, 13)
        px(img, x, 20, W[6] if is_crest else W[4])
    for x in range(6, 15):
        px(img, x, 21, W[2] if x in (8, 11, 14) else W[3])

    return img


def draw_crescent_cake(img: Image.Image, x0: int, y0: int) -> None:
    """Draw a 9x8 plump upright ivory crescent cake with curved tips rising at top."""
    CR = C["cream"]
    # O=0, S=2, D=3, M=4, L=5, F=6
    grid = [
        "..O...O..",
        ".OFO.OLO.",
        "OFLO.OLMO",
        "OFFLOLMDO",
        "OFFLLLMDO",
        "OLFLMMDSO",
        ".OMMDSSO.",
        "..OOOOO..",
    ]
    cmap = {
        "O": CR[0],
        "S": CR[2],
        "D": CR[3],
        "M": CR[4],
        "L": CR[5],
        "F": CR[6],
    }
    for dy, row in enumerate(grid):
        for dx, ch in enumerate(row):
            if ch != ".":
                px(img, x0 + dx, y0 + dy, cmap[ch])


def draw_mooncake_offering() -> Image.Image:
    """32x16 three plump ivory crescent cakes upright on a low vermilion pedestal platter."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    R = C["red"]
    PV = C["pavement"]
    INK = C["ink"]

    # 1. Soft opaque contact shadow under pedestal base
    hline(img, 6, 24, 14, PV[0])
    hline(img, 8, 22, 15, PV[0])
    hline(img, 10, 20, 15, INK[0])

    # 2. Low vermilion pedestal foot (y=12..14, centered around x=15)
    # Recessed neck under platter overhang
    px(img, 9, 12, R[0])
    hline(img, 10, 20, 12, R[1])
    px(img, 21, 12, R[0])
    # Flared pedestal ring
    px(img, 8, 13, R[0])
    hline(img, 9, 11, 13, R[4])
    hline(img, 12, 15, 13, R[3])
    hline(img, 16, 19, 13, R[2])
    hline(img, 20, 21, 13, R[1])
    px(img, 22, 13, R[0])
    # Bottom outline of pedestal foot
    hline(img, 8, 22, 14, R[0])

    # 3. Wide vermilion platter back rim & top plane (y=5..11, x=1..29)
    hline(img, 5, 25, 5, R[0])
    # y=6 back rim surface
    hline(img, 3, 4, 6, R[0])
    hline(img, 5, 13, 6, R[4])
    hline(img, 14, 25, 6, R[3])
    hline(img, 26, 27, 6, R[0])
    # y=7 upper platter plane
    hline(img, 1, 2, 7, R[0])
    hline(img, 3, 4, 7, R[5])
    hline(img, 5, 25, 7, R[2])
    hline(img, 26, 27, 7, R[3])
    hline(img, 28, 29, 7, R[0])
    # y=8 widest platter interior well + wide outer red rim
    px(img, 1, 8, R[0])
    hline(img, 2, 3, 8, R[5])
    hline(img, 4, 26, 8, R[1])
    hline(img, 27, 28, 8, R[3])
    px(img, 29, 8, R[0])
    # y=9 wide front red rim top plane
    px(img, 1, 9, R[0])
    hline(img, 2, 10, 9, R[5])
    hline(img, 11, 20, 9, R[4])
    hline(img, 21, 28, 9, R[3])
    px(img, 29, 9, R[0])
    # y=10 thick front vertical rim face
    px(img, 2, 10, R[0])
    hline(img, 3, 8, 10, R[4])
    hline(img, 9, 17, 10, R[3])
    hline(img, 18, 24, 10, R[2])
    hline(img, 25, 27, 10, R[1])
    px(img, 28, 10, R[0])
    # y=11 crisp bottom edge of overhanging platter rim
    hline(img, 3, 27, 11, R[0])

    # 4. Three plump ivory crescent cakes sitting upright (curved tips breaking above y=5 red rim)
    # Left & right cakes at y=1..8, center cake staggered 1px forward at y=2..9
    draw_crescent_cake(img, 3, 1)
    draw_crescent_cake(img, 19, 1)
    draw_crescent_cake(img, 11, 2)

    # Restore front-most wide red rim highlight wrapping cleanly around bases
    hline(img, 3, 11, 9, R[5])
    hline(img, 19, 27, 9, R[3])
    px(img, 12, 9, R[4])
    px(img, 18, 9, R[4])

    return img


def draw_squat_candle(img: Image.Image, x0: int, y_top_wax: int, flame_tall: bool) -> None:
    """Draw a 6px-wide squat beeswax candle with 3/4 top ellipse, wax drip, wick and warm flame."""
    Y = C["yellow"]
    O = C["orange"]
    W = C["white"]
    INK = C["ink"]

    # Wax body (6px wide: dx=0..5, rows y_top_wax .. y_top_wax+7)
    wax_rows = [
        ".0000.",
        "05aa40",
        "055430",
        "045320",
        "044320",
        "03bb10",
        "032110",
        ".0000.",
    ]
    wmap = {
        "0": Y[0],
        "1": Y[1],
        "2": Y[2],
        "3": Y[3],
        "4": Y[4],
        "5": Y[5],
        "a": O[4],
        "b": O[3],
    }
    for dy, row in enumerate(wax_rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                px(img, x0 + dx, y_top_wax + dy, wmap[ch])

    # Short dark wick rising from wax pool
    px(img, x0 + 3, y_top_wax, INK[0])
    px(img, x0 + 2, y_top_wax - 1, O[3])
    px(img, x0 + 3, y_top_wax - 1, INK[0])

    # Luminous teardrop flame outlined with darkest shade of orange ramp (O[0])
    if flame_tall:
        fy = y_top_wax - 6
        flame_rows = [
            "..0...",
            ".040..",
            ".0a50.",
            ".0ya0.",
            ".0wy0.",
        ]
    else:
        fy = y_top_wax - 5
        flame_rows = [
            "..0...",
            ".0a0..",
            ".0ya0.",
            ".0wy0.",
        ]
    fmap = {
        "0": O[0],
        "4": O[4],
        "5": O[3],
        "a": O[5],
        "y": Y[5],
        "w": W[6],
    }
    for dy, row in enumerate(flame_rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                px(img, x0 + dx, fy + dy, fmap[ch])


def draw_stone_block(img: Image.Image, x0: int, is_left: bool) -> None:
    """Draw a 9px-wide x 6px-tall 3/4 stone support block cradling the boat hull."""
    CN = C["concrete"]
    # x0..x0+8, y=24..29 (with outer cradle corner at y=23)
    # Outline box y=24..29
    hline(img, x0, x0 + 8, 29, CN[0])
    vline(img, x0, 24, 29, CN[0])
    vline(img, x0 + 8, 24, 29, CN[0])

    # Front chiseled face (dx=1..5) and shaded 3/4 right side face (dx=6..7)
    for y in range(25, 29):
        for dx in range(1, 6):
            if y == 25:
                col = CN[2] if dx <= 2 else CN[1]
            elif dx == 1:
                col = CN[5] if y <= 27 else CN[4]
            elif dx == 5:
                col = CN[4] if y == 26 else CN[3]
            else:
                col = CN[4] if (y == 26 and dx <= 3) else CN[3]
            px(img, x0 + dx, y, col)
        for dx in range(6, 8):
            col = CN[1] if (y == 25 or dx == 7) else CN[2]
            px(img, x0 + dx, y, col)

    # Subtle stone masonry chip/fissure
    px(img, x0 + 3, 27, CN[2])
    px(img, x0 + 4, 28, CN[2])

    # Exposed outer top-plane cradle lip gripping the curved hull bottom
    if is_left:
        px(img, x0, 23, CN[0])
        px(img, x0 + 1, 22, CN[0])
        px(img, x0 + 1, 23, CN[6])
        px(img, x0 + 1, 24, CN[5])
        px(img, x0 + 2, 24, CN[4])
    else:
        px(img, x0 + 8, 23, CN[0])
        px(img, x0 + 7, 22, CN[0])
        px(img, x0 + 7, 23, CN[4])
        px(img, x0 + 7, 24, CN[3])
        px(img, x0 + 6, 24, CN[2])


def draw_candle_ferry() -> Image.Image:
    """48x32 shallow blue wooden boat on two stone blocks carrying three squat beeswax candles."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    B = C["blue"]
    WD = C["wood"]
    PV = C["pavement"]
    INK = C["ink"]

    # 1. Ground contact shadows under and between the two stone blocks
    hline(img, 7, 19, 29, PV[0])
    hline(img, 20, 27, 29, PV[0])
    hline(img, 28, 40, 29, PV[0])
    hline(img, 8, 18, 30, PV[0])
    hline(img, 10, 16, 30, INK[0])
    hline(img, 29, 39, 30, PV[0])
    hline(img, 31, 37, 30, INK[0])

    # 2. Two 3/4 stone support blocks (x=9..17 and x=30..38)
    draw_stone_block(img, 9, is_left=True)
    draw_stone_block(img, 30, is_left=False)

    # 3. Boat geometry curves across x = 2..45 (dx = distance from nearest pointed tip, 0..21)
    y_back_lut = [
        7, 8, 9, 9, 10, 10, 10, 11, 11, 11, 12,
        12, 12, 12, 12, 12, 12, 12, 12, 12, 12, 12,
    ]
    y_front_lut = [
        8, 10, 11, 12, 13, 14, 15, 16, 16, 17, 17,
        17, 17, 18, 18, 18, 18, 18, 18, 18, 18, 18,
    ]
    y_bot_lut = [
        8, 11, 13, 16, 18, 20, 21, 22, 23, 23, 24,
        24, 24, 24, 24, 24, 24, 24, 24, 24, 24, 24,
    ]

    # 3a. Draw boat back gunwale & open 3/4 wooden interior cavity first
    for x in range(2, 46):
        dx = min(x - 2, 45 - x)
        ybk = y_back_lut[dx]
        yfr = y_front_lut[dx]

        px(img, x, ybk, B[0])
        if dx == 0:
            px(img, x, ybk + 1, B[0])
            continue

        # Small triangular blue wooden deck caps at high pointed bow & stern (dx=1..4)
        if dx <= 4:
            for y in range(ybk + 1, yfr):
                col = B[5] if x < 24 else B[4]
                px(img, x, y, col)
            if dx == 4:
                vline(img, x, ybk + 1, yfr - 1, B[2])
        else:
            # Open boat interior top plane (y = ybk+1 .. yfr-1)
            # Painted inner upper rim
            px(img, x, ybk + 1, B[2] if x < 28 else B[3])
            # Wooden floorboards & curved cross-ribs inside hull
            is_rib = x in (10, 19, 28, 37)
            for y in range(ybk + 2, yfr):
                if is_rib:
                    col = WD[4] if y == ybk + 2 else WD[3]
                else:
                    if y == ybk + 2:
                        col = WD[1]
                    elif (y + (x // 6)) % 2 == 0:
                        col = WD[3] if x < 30 else WD[2]
                    else:
                        col = WD[2] if x < 22 else WD[1]
                px(img, x, y, col)

    # 4. Three squat beeswax candles nestled inside the boat interior
    draw_squat_candle(img, 12, y_top_wax=10, flame_tall=False)
    draw_squat_candle(img, 21, y_top_wax=10, flame_tall=True)
    draw_squat_candle(img, 30, y_top_wax=10, flame_tall=False)

    # 5. Low front gunwale & shallow curved blue wooden hull exterior (overlaps candle bases)
    for x in range(2, 46):
        dx = min(x - 2, 45 - x)
        ybk = y_back_lut[dx]
        yfr = y_front_lut[dx]
        ybt = y_bot_lut[dx]

        if dx == 0:
            vline(img, x, ybk, ybt, B[0])
            continue

        # Front gunwale rail (sweeps down to y=18 at midship while pointed ends rise to y=7)
        if dx <= 2:
            rail_col = B[5] if x < 24 else B[3]
        else:
            rail_col = B[5] if x < 26 else (B[4] if x < 38 else B[3])
        px(img, x, yfr, rail_col)

        # Curved clinker-planked blue hull face (y = yfr+1 .. ybt-1)
        plank_seam_y = ybt - 3
        for y in range(yfr + 1, ybt):
            if y == yfr + 1 and dx >= 6:
                # Subtle dark seam directly under the front gunwale lip
                col = B[2] if x < 22 else B[1]
            elif y == plank_seam_y and (ybt - yfr) >= 5:
                # Lapstrake wooden plank line curving with hull
                col = B[1]
            elif y < plank_seam_y:
                # Upper hull strake
                if x < 13:
                    col = B[5] if y == yfr + 2 and dx >= 3 else B[4]
                elif x < 29:
                    col = B[4] if y == yfr + 2 else B[3]
                elif x < 38:
                    col = B[3]
                else:
                    col = B[2]
            else:
                # Lower hull strake curving toward keel
                if y == ybt - 1:
                    col = B[2] if x < 18 else B[1]
                else:
                    col = B[3] if x < 22 else (B[2] if x < 35 else B[1])
            px(img, x, y, col)

        # Crisp dark blue outer hull & keel outline (B[0])
        px(img, x, ybt, B[0])
        if x < 24:
            prev_bt = y_bot_lut[min(x - 3, 45 - (x - 1))]
            if ybt > prev_bt + 1:
                vline(img, x - 1, prev_bt, ybt - 1, B[0])
        else:
            next_bt = y_bot_lut[min((x + 1) - 2, 45 - (x + 1))]
            if ybt > next_bt + 1:
                vline(img, x + 1, next_bt, ybt - 1, B[0])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple, sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} not in locked palette"
                )


def main() -> None:
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-conch-planter", (32, 32), draw_conch_planter()),
        ("fa-temple-mooncake-offering", (32, 16), draw_mooncake_offering()),
        ("fa-temple-candle-ferry", (48, 32), draw_candle_ferry()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()