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
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {hex_to_rgb(c) for cols in PALETTE.values() for c in cols}


def put(img: Image.Image, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def hline(img: Image.Image, x1: int, x2: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, rgba)


def vline(img: Image.Image, x: int, y1: int, y2: int, rgba: tuple[int, int, int, int]) -> None:
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, rgba)


def rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, rgba: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=rgba)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_double_strap_bellows() -> Image.Image:
    """32x32 open oxblood leather bellows on lower paddle, oak top, 3 dark folds, blunt brass nozzle left."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = RAMP["wood"]
    cedar = RAMP["cedar"]
    darkwood = RAMP["darkwood"]
    maple = RAMP["maple"]
    yellow = RAMP["yellow"]
    steel = RAMP["steel"]
    ink = RAMP["ink"]
    pavement = RAMP["pavement"]

    # 1. Contact shadow under lower paddle and resting handle
    hline(img, 11, 23, 29, pavement[0])
    hline(img, 8, 25, 28, pavement[0])
    hline(img, 10, 23, 28, ink[0])
    hline(img, 7, 29, 27, pavement[0])
    hline(img, 9, 27, 27, ink[0])
    hline(img, 24, 30, 26, pavement[0])
    hline(img, 3, 7, 22, pavement[0])

    # 2. Lower oak paddle resting flat on the floor + lower right handle
    hline(img, 9, 23, 27, wood[0])
    for x in range(8, 25):
        if x in (8, 24):
            put(img, x, 25, wood[0])
            put(img, x, 26, wood[0])
        elif x <= 14:
            put(img, x, 25, wood[4])
            put(img, x, 26, wood[3])
        elif x <= 19:
            put(img, x, 25, wood[3])
            put(img, x, 26, wood[2])
        else:
            put(img, x, 25, wood[2])
            put(img, x, 26, wood[1])

    # Lower oak handle extending right (x=24..30, y=20..25)
    hline(img, 25, 29, 20, wood[0])
    hline(img, 24, 29, 25, wood[0])
    vline(img, 30, 21, 24, wood[0])
    for x in range(24, 30):
        put(img, x, 21, wood[5] if x <= 27 else wood[4])
        put(img, x, 22, wood[4] if x <= 27 else wood[3])
        put(img, x, 23, wood[3] if x <= 26 else wood[2])
        put(img, x, 24, wood[2] if x <= 26 else wood[1])
    # Leather strap loop on lower handle
    for x in (27, 28):
        put(img, x, 20, maple[0])
        put(img, x, 21, maple[3] if x == 27 else maple[2])
        put(img, x, 22, maple[2] if x == 27 else maple[1])
        put(img, x, 23, maple[1])
        put(img, x, 24, maple[0])
        put(img, x, 25, maple[0])

    # 3. Oxblood leather accordion chamber with three dark folds at the front
    # Row specs: y -> (xL, xR, kind) where kind in {"crest", "mid", "slope", "fold"}
    pleat_rows = {
        14: (10, 24, "mid"),
        15: (9, 25, "crest"),
        16: (8, 24, "slope"),
        17: (8, 23, "fold"),    # Dark fold 1
        18: (8, 25, "crest"),
        19: (8, 25, "mid"),
        20: (8, 24, "slope"),
        21: (9, 23, "fold"),    # Dark fold 2
        22: (8, 25, "crest"),
        23: (8, 24, "slope"),
        24: (9, 23, "fold"),    # Dark fold 3
    }
    for y, (xl, xr, kind) in pleat_rows.items():
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                put(img, x, y, maple[0])
                continue
            if kind == "fold":
                put(img, x, y, maple[0] if x <= 12 else darkwood[0])
            elif kind == "crest":
                if 11 <= x <= 14:
                    put(img, x, y, maple[5] if (x in (12, 13) and y != 15) else maple[4])
                elif x < 11 or x <= 17:
                    put(img, x, y, maple[4])
                elif x <= 21:
                    put(img, x, y, maple[3])
                else:
                    put(img, x, y, maple[2])
            elif kind == "mid":
                if x <= 15:
                    put(img, x, y, maple[3])
                elif x <= 20:
                    put(img, x, y, maple[2])
                else:
                    put(img, x, y, maple[1])
            else:  # slope into dark fold
                if x <= 14:
                    put(img, x, y, maple[2])
                elif x <= 20:
                    put(img, x, y, maple[1])
                else:
                    put(img, x, y, maple[0])

    # Converge the 3 dark folds toward the left nose block (x=8..10)
    put(img, 9, 16, darkwood[0])
    put(img, 10, 16, maple[0])
    put(img, 9, 20, darkwood[0])
    put(img, 10, 20, maple[0])
    put(img, 9, 23, darkwood[0])
    put(img, 10, 23, maple[0])

    # 4. Broad oak top paddle + upper handle (3/4 top plane y=3..13 + 2px front rim)
    top_spans = {
        3: (14, 20),
        4: (12, 22),
        5: (10, 23),
        6: (9, 29),
        7: (8, 30),
        8: (7, 30),
        9: (7, 30),
        10: (7, 29),
        11: (8, 24),
        12: (10, 22),
        13: (13, 19),
    }
    col_ymin: dict[int, int] = {}
    col_ymax: dict[int, int] = {}
    for y, (xl, xr) in top_spans.items():
        for x in range(xl, xr + 1):
            col_ymin[x] = min(col_ymin.get(x, y), y)
            col_ymax[x] = max(col_ymax.get(x, y), y)

    # Front 2px thickness of the broad oak top paddle
    for x, ymax in col_ymax.items():
        if x in (7, 30):
            put(img, x, ymax + 1, wood[0])
        elif x <= 15:
            put(img, x, ymax + 1, wood[4])
        elif x <= 22:
            put(img, x, ymax + 1, wood[3])
        else:
            put(img, x, ymax + 1, wood[2])
        put(img, x, ymax + 2, wood[0])

    # Paint broad oak top plane with top-left lighting and horizontal oak grain
    for y, (xl, xr) in top_spans.items():
        for x in range(xl, xr + 1):
            is_edge = (x == xl or x == xr or y == col_ymin[x])
            if is_edge:
                put(img, x, y, wood[0])
            elif y == col_ymax[x]:
                put(img, x, y, cedar[5] if x <= 17 else wood[5])
            else:
                # Warm oak grain pattern
                if y in (5, 8, 11) and 9 <= x <= 18:
                    c = cedar[5] if x <= 14 else wood[6]
                elif y in (6, 9) and x >= 17:
                    c = wood[4] if x <= 24 else wood[3]
                elif (x + y * 2) % 7 == 0:
                    c = wood[4] if x >= 16 else wood[6]
                else:
                    c = wood[6] if (x <= 13 and y <= 8) else (wood[5] if x <= 23 else wood[4])
                put(img, x, y, c)

    # Brass tacks studding the oak front rim
    for tx in (9, 14, 17, 23):
        put(img, tx, col_ymax[tx] + 1, yellow[4] if tx <= 17 else yellow[3])

    # Double retaining straps across the broad oak top + handle wrap
    for strap_x in (11, 20):
        for sx in (strap_x, strap_x + 1):
            y0 = col_ymin[sx]
            y1 = col_ymax[sx]
            put(img, sx, y0, maple[0])
            for y in range(y0 + 1, y1 + 1):
                if y <= y0 + 2:
                    put(img, sx, y, maple[4] if sx == strap_x else maple[3])
                elif y >= y1 - 1:
                    put(img, sx, y, maple[3] if sx == strap_x else maple[2])
                else:
                    put(img, sx, y, maple[2] if sx == strap_x else maple[1])
            # Strap wraps down the front oak rim with a brass rivet
            put(img, sx, y1 + 1, yellow[4] if sx == strap_x else maple[1])
            put(img, sx, y1 + 2, maple[0])
        # Small iron buckle on the rear broad strap
        if strap_x == 20:
            put(img, 20, 7, steel[5])
            put(img, 21, 7, steel[4])
            put(img, 20, 8, steel[3])
            put(img, 21, 8, steel[2])

    # Matching upper handle grip wrap (x=27..28)
    for sx in (27, 28):
        put(img, sx, col_ymin[sx], maple[0])
        for y in range(col_ymin[sx] + 1, col_ymax[sx] + 1):
            put(img, sx, y, maple[3] if (sx == 27 and y <= 8) else maple[2])
        put(img, sx, col_ymax[sx] + 1, maple[1])
        put(img, sx, col_ymax[sx] + 2, maple[0])

    # 5. Blunt brass nozzle pointing left (x=1..7, y=12..20)
    # Brass mounting collar (x=6..7, y=12..20)
    for x in (6, 7):
        put(img, x, 12, yellow[0])
        put(img, x, 13, yellow[4] if x == 6 else yellow[5])
        put(img, x, 14, yellow[5] if x == 6 else yellow[4])
        put(img, x, 15, yellow[3])
        put(img, x, 16, yellow[3])
        put(img, x, 17, yellow[2])
        put(img, x, 18, yellow[2] if x == 6 else yellow[1])
        put(img, x, 19, yellow[1])
        put(img, x, 20, yellow[0])

    # Blunt tapered brass barrel (x=3..5, y=13..19)
    for x in (3, 4, 5):
        put(img, x, 13, yellow[0])
        put(img, x, 14, yellow[5] if x <= 4 else yellow[4])
        put(img, x, 15, yellow[4])
        put(img, x, 16, yellow[3])
        put(img, x, 17, yellow[2])
        put(img, x, 18, yellow[1])
        put(img, x, 19, yellow[0])

    # Blunt squared brass muzzle tip (x=1..2, y=14..18) with dark bore hole
    put(img, 2, 14, yellow[0])
    put(img, 2, 15, yellow[4])
    put(img, 2, 16, yellow[0])
    put(img, 2, 17, yellow[1])
    put(img, 2, 18, yellow[0])

    put(img, 1, 14, yellow[0])
    put(img, 1, 15, yellow[3])
    put(img, 1, 16, darkwood[0])
    put(img, 1, 17, yellow[0])
    put(img, 1, 18, yellow[0])

    return img


def draw_shield_press_bench() -> Image.Image:
    """48x32 round blue shield across squat oak bench beneath heavy iron crossbar, projecting over front apron."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wood = RAMP["wood"]
    cedar = RAMP["cedar"]
    steel = RAMP["steel"]
    blue = RAMP["blue"]
    ink = RAMP["ink"]
    pavement = RAMP["pavement"]

    # 1. Opaque floor contact shadow beneath bench legs and stretcher
    hline(img, 4, 43, 29, pavement[0])
    hline(img, 6, 13, 30, pavement[0])
    hline(img, 34, 41, 30, pavement[0])
    hline(img, 3, 14, 28, pavement[0])
    hline(img, 33, 44, 28, pavement[0])
    hline(img, 10, 37, 28, pavement[0])
    hline(img, 5, 12, 29, ink[0])
    hline(img, 35, 42, 29, ink[0])
    hline(img, 14, 33, 28, ink[0])

    # 2. Squat oak bench: back legs, low stretcher, front apron, squat front legs, planked top
    # Recessed back legs
    for bx0, bx1 in ((10, 13), (34, 37)):
        rect(img, bx0, 20, bx1, 26, wood[0])
        rect(img, bx0 + 1, 20, bx1 - 1, 25, wood[1])
        vline(img, bx0 + 1, 21, 25, wood[2])

    # Low cross-stretcher between legs (y=23..25)
    hline(img, 9, 38, 23, wood[0])
    hline(img, 9, 38, 24, wood[2])
    hline(img, 15, 32, 24, wood[1])
    hline(img, 9, 38, 25, wood[0])

    # Front oak apron (x=9..38, y=17..21)
    hline(img, 9, 38, 17, wood[1])
    for y in (18, 19, 20):
        for x in range(9, 39):
            if x <= 15:
                c = wood[4] if y == 18 else wood[3]
            elif x >= 32:
                c = wood[3] if y == 18 else wood[2]
            else:
                # Cast shadow directly below the overhanging round shield
                c = wood[1] if y <= 19 else wood[0]
            put(img, x, y, c)
    hline(img, 9, 38, 21, wood[0])

    # Squat front-left oak leg (x=4..9, y=17..28)
    rect(img, 4, 17, 9, 28, wood[0])
    for y in range(18, 28):
        put(img, 5, y, cedar[4] if y <= 23 else wood[5])
        put(img, 6, y, wood[4])
        put(img, 7, y, wood[4] if y % 3 != 0 else wood[3])
        put(img, 8, y, wood[2])
    hline(img, 5, 8, 17, wood[1])
    put(img, 6, 19, cedar[5])
    put(img, 7, 19, wood[2])

    # Squat front-right oak leg (x=38..43, y=17..28)
    rect(img, 38, 17, 43, 28, wood[0])
    for y in range(18, 28):
        put(img, 39, y, wood[4])
        put(img, 40, y, wood[3])
        put(img, 41, y, wood[3] if y % 3 != 1 else wood[2])
        put(img, 42, y, wood[1])
    hline(img, 39, 42, 17, wood[1])
    put(img, 40, 19, wood[5])
    put(img, 41, 19, wood[1])

    # Benchtop top plane (x=3..44, y=9..15) + front thickness (y=16..17)
    hline(img, 4, 43, 9, wood[0])
    vline(img, 3, 10, 16, wood[0])
    vline(img, 44, 10, 16, wood[0])
    for y in range(10, 15):
        for x in range(4, 44):
            if y == 12:
                put(img, x, y, wood[2] if x < 24 else wood[1])
            else:
                if x <= 14:
                    c = cedar[5] if (x + y) % 5 == 0 else (wood[6] if y in (10, 13) else wood[5])
                elif x <= 32:
                    c = wood[5] if y in (10, 13) else wood[4]
                else:
                    c = wood[5] if (x + y) % 6 == 0 else (wood[4] if y == 10 else wood[3])
                put(img, x, y, c)
    # Front bevel & thickness of benchtop
    for x in range(4, 44):
        put(img, x, 15, cedar[5] if x <= 16 else (wood[5] if x <= 33 else wood[4]))
        put(img, x, 16, wood[4] if x <= 15 else (wood[3] if x <= 32 else wood[2]))
    hline(img, 3, 44, 17, wood[0])

    # 3. Round blue shield lying across the bench, curved rim projecting over the front apron
    cx, cy = 23.5, 14.0
    rx, ry = 13.5, 9.0

    # Cast shadow on apron & benchtop around the projecting shield rim
    for y in range(15, 26):
        for x in range(9, 39):
            d_sh = math.hypot((x - cx) / 14.0, (y - 15.6) / 9.2)
            if d_sh <= 1.0:
                cur = img.getpixel((x, y))
                if cur[3] == 255 and y >= 18:
                    put(img, x, y, wood[0] if y in (21, 23, 25) else wood[1])

    # Collect top-surface shield pixels first so we can extrude 2px front rim thickness cleanly
    shield_top: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    rim_outer: set[tuple[int, int]] = set()
    for y in range(4, 25):
        for x in range(9, 39):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d = math.hypot(dx, dy)
            if d <= 1.0:
                if d > 0.90:
                    shield_top[(x, y)] = steel[0]
                    rim_outer.add((x, y))
                elif d > 0.76:
                    # Polished steel rim shaded from top-left
                    light = dx * 0.65 + dy * 0.75
                    if light < -0.45:
                        c = steel[6]
                    elif light < -0.10:
                        c = steel[5]
                    elif light < 0.30:
                        c = steel[4]
                    elif light < 0.60:
                        c = steel[3]
                    else:
                        c = steel[2]
                    shield_top[(x, y)] = c
                    rim_outer.add((x, y))
                elif d > 0.70:
                    shield_top[(x, y)] = blue[0]
                else:
                    # Convex blue dome shading
                    dl = math.hypot((x - 19.5) / 10.5, (y - 11.2) / 6.8)
                    if dl < 0.24:
                        idx = 5
                    elif dl < 0.52:
                        idx = 4
                    elif dl < 0.86:
                        idx = 3
                    elif dl < 1.15:
                        idx = 2
                    else:
                        idx = 1
                    # Subtle concentric shield ridge for crisp 1x surface read
                    if 0.44 < d < 0.50 and idx < 5 and (x + y) % 2 == 0:
                        idx = min(5, idx + 1)
                    shield_top[(x, y)] = blue[idx]

    # Extrude 2px vertical front rim thickness on lower half (projects to y=24..25 over front apron!)
    for (x, y) in sorted(rim_outer, key=lambda p: p[1]):
        if y >= 14:
            mid_c = steel[3] if x <= 19 else (steel[2] if x <= 28 else steel[1])
            if (x, y + 1) not in shield_top:
                put(img, x, y + 1, mid_c)
            if (x, y + 2) not in shield_top:
                put(img, x, y + 2, steel[0])

    # Paint shield top surface
    for (x, y), col in shield_top.items():
        put(img, x, y, col)

    # Rivets around the curved steel shield rim
    for deg in range(15, 360, 36):
        rad = math.radians(deg)
        rvx = int(round(cx + math.cos(rad) * (rx * 0.83)))
        rvy = int(round(cy + math.sin(rad) * (ry * 0.83)))
        if (rvx, rvy) in shield_top and shield_top[(rvx, rvy)] != steel[0]:
            put(img, rvx, rvy, steel[6] if rvx < 26 and rvy < 17 else steel[4])

    # 4. Cast shadow of the elevated heavy iron crossbar across the shield and benchtop (y=12..13)
    blue_darken = {
        blue[5]: blue[3],
        blue[4]: blue[2],
        blue[3]: blue[1],
        blue[2]: blue[0],
        blue[1]: blue[0],
    }
    steel_darken = {
        steel[6]: steel[3],
        steel[5]: steel[3],
        steel[4]: steel[2],
        steel[3]: steel[1],
        steel[2]: steel[1],
    }
    for y in (12, 13):
        for x in range(6, 42):
            cur = img.getpixel((x, y))
            if cur in blue_darken:
                put(img, x, y, blue_darken[cur])
            elif cur in steel_darken:
                put(img, x, y, steel_darken[cur])
            elif y == 12 and (x <= 10 or x >= 37) and cur[3] == 255 and cur != wood[0]:
                put(img, x, y, wood[2] if x <= 10 else wood[1])

    # 5. Heavy iron crossbar, bolted bench uprights, and central press screw
    # Left & right bolted iron uprights anchored to the oak benchtop
    for ux0 in (5, 37):
        # Base flange plate on benchtop (y=13..14)
        rect(img, ux0, 13, ux0 + 5, 14, steel[0])
        hline(img, ux0 + 1, ux0 + 4, 13, steel[4] if ux0 == 5 else steel[3])
        put(img, ux0 + 1, 13, steel[6])
        put(img, ux0 + 4, 13, steel[5])
        # Upright post (y=6..13)
        rect(img, ux0 + 1, 6, ux0 + 4, 12, steel[0])
        vline(img, ux0 + 2, 7, 12, steel[4])
        vline(img, ux0 + 3, 7, 12, steel[2])

    # Central iron clamping pad pressing onto the center of the blue shield (x=20..27, y=13..16)
    hline(img, 21, 26, 13, steel[0])
    hline(img, 20, 27, 14, steel[0])
    hline(img, 21, 24, 14, steel[5])
    hline(img, 25, 26, 14, steel[3])
    hline(img, 20, 27, 15, steel[0])
    hline(img, 21, 23, 15, steel[3])
    hline(img, 24, 26, 15, steel[1])
    hline(img, 21, 26, 16, steel[0])

    # Lower screw threads between crossbar and clamping pad (y=11..13)
    for y in (11, 12, 13):
        put(img, 22, y, steel[0])
        put(img, 23, y, steel[5] if y % 2 == 0 else steel[3])
        put(img, 24, y, steel[3] if y % 2 == 0 else steel[1])
        put(img, 25, y, steel[0])

    # Heavy iron crossbar spanning across the bench (x=5..42, y=7..11)
    hline(img, 6, 41, 7, steel[0])
    vline(img, 5, 8, 10, steel[0])
    vline(img, 42, 8, 10, steel[0])
    for x in range(6, 42):
        put(img, x, 8, steel[5] if x <= 20 else steel[4])
        put(img, x, 9, steel[3] if x <= 23 else steel[2])
        put(img, x, 10, steel[2] if x <= 20 else steel[1])
    hline(img, 6, 13, 8, steel[6])
    hline(img, 6, 41, 11, steel[0])
    # Forged rivets along crossbar
    for rx_pos in (7, 14, 33, 40):
        put(img, rx_pos, 9, steel[6] if rx_pos < 24 else steel[5])
        put(img, rx_pos + 1, 9, steel[1])

    # Central reinforced screw collar block on crossbar (x=20..27, y=6..11)
    rect(img, 20, 6, 27, 11, steel[0])
    hline(img, 21, 24, 7, steel[6])
    hline(img, 25, 26, 7, steel[4])
    for y in (8, 9, 10):
        hline(img, 21, 23, y, steel[4] if y < 10 else steel[3])
        hline(img, 24, 26, y, steel[2] if y < 10 else steel[1])

    # Upper screw shaft (y=3..6) + top iron T-bar handle (x=18..29, y=1..3)
    for y in (3, 4, 5, 6):
        put(img, 22, y, steel[0])
        put(img, 23, y, steel[5] if y % 2 == 0 else steel[3])
        put(img, 24, y, steel[3] if y % 2 == 0 else steel[1])
        put(img, 25, y, steel[0])

    hline(img, 19, 28, 1, steel[0])
    put(img, 18, 2, steel[0])
    put(img, 29, 2, steel[0])
    hline(img, 19, 23, 2, steel[6])
    hline(img, 24, 28, 2, steel[4])
    hline(img, 18, 29, 3, steel[0])
    put(img, 23, 3, steel[4])
    put(img, 24, 3, steel[2])

    return img


def draw_copper_kettle_nest() -> Image.Image:
    """32x32 two nested lidless copper kettles, opposite spouts, dark oval mouth above, two hammered bellies."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    orange = RAMP["orange"]
    darkwood = RAMP["darkwood"]
    wood = RAMP["wood"]
    steel = RAMP["steel"]
    ink = RAMP["ink"]
    pavement = RAMP["pavement"]

    # 1. Opaque floor contact shadow under the lower copper kettle
    for y in range(26, 31):
        for x in range(4, 28):
            d = math.hypot((x - 15.5) / 11.0, (y - 28.4) / 2.2)
            if d <= 1.0:
                put(img, x, y, ink[0] if d < 0.68 else pavement[0])

    # 2. Lower larger copper kettle: spout pointing RIGHT + hammered belly 2 + rolled collar
    # Curved copper spout pointing RIGHT (x=24..30, y=14..22)
    right_spout = {
        22: [(25, 2), (26, 1), (27, 0)],
        21: [(25, 3), (26, 2), (27, 1), (28, 0)],
        20: [(25, 4), (26, 3), (27, 2), (28, 1), (29, 0)],
        19: [(25, 0), (26, 4), (27, 3), (28, 1), (29, 0)],
        18: [(26, 0), (27, 5), (28, 3), (29, 1), (30, 0)],
        17: [(26, 0), (27, 5), (28, 4), (29, 2), (30, 0)],
        16: [(27, 0), (28, 5), (29, 3), (30, 0)],
        15: [(27, 0), (28, 4), (29, -1), (30, 0)],  # -1 -> dark spout bore hole
        14: [(28, 0), (29, 0), (30, 0)],
    }
    for y, pts in right_spout.items():
        for x, idx in pts:
            put(img, x, y, darkwood[0] if idx == -1 else orange[idx])

    # Small riveted iron bail lug on opposite (left) shoulder of lower kettle
    rect(img, 4, 18, 5, 20, steel[0])
    put(img, 5, 19, steel[4])

    # Lower kettle hammered belly (y=18..28, centered at cx=15.5)
    lower_spans = {
        18: (6, 25),   # Bright rolled copper collar
        19: (6, 25),   # Dark neck groove beneath collar
        20: (5, 26),
        21: (5, 26),
        22: (5, 26),
        23: (5, 26),
        24: (5, 26),
        25: (6, 25),
        26: (7, 24),
        27: (9, 22),
        28: (11, 20),
    }
    for y, (xl, xr) in lower_spans.items():
        for x in range(xl, xr + 1):
            is_outline = (x == xl or x == xr or y == 28)
            if y == 27 and (x <= 10 or x >= 21):
                is_outline = True
            if y == 26 and (x <= 8 or x >= 23):
                is_outline = True
            if is_outline and not (x == 25 and 19 <= y <= 22):
                put(img, x, y, orange[0])
                continue

            if y == 18:
                # Rolled copper collar of lower kettle
                c = orange[5] if x <= 12 else (orange[4] if x <= 16 else (orange[3] if x <= 21 else orange[2]))
                put(img, x, y, c)
            elif y == 19:
                # Neck shadow directly under rolled collar separating the two bellies
                c = orange[2] if x <= 10 else (orange[1] if x <= 16 else orange[0])
                put(img, x, y, c)
            else:
                # Base 3D volume gradient on lower belly
                if x <= 8:
                    c = orange[3] if y <= 24 else orange[2]
                elif x <= 14:
                    c = orange[4] if y <= 24 else orange[3]
                elif x <= 19:
                    c = orange[3] if y <= 24 else orange[2]
                elif x <= 22:
                    c = orange[2] if y <= 24 else orange[1]
                else:
                    c = orange[1]
                if y == 27:
                    c = orange[1]
                put(img, x, y, c)

    # Hammered copper dimple facets on lower belly (specular glints + dimple edges)
    lower_glints = [
        (8, 21, 5, 3), (9, 21, 5, 3), (12, 20, 5, 3), (13, 20, 5, 3),
        (10, 23, 5, 3), (11, 23, 5, 3), (14, 22, 5, 2), (15, 22, 4, 2),
        (8, 24, 4, 2), (12, 25, 4, 2), (13, 25, 4, 2),
        (17, 21, 4, 2), (18, 21, 4, 2), (16, 24, 4, 1), (19, 23, 3, 1), (21, 22, 3, 1),
    ]
    for gx, gy, hi_i, lo_i in lower_glints:
        put(img, gx, gy, orange[hi_i])
        put(img, gx + 1, gy + 1, orange[lo_i])

    # Back/side shoulders of lower kettle's collar peeking around upper kettle (y=16..17)
    for y in (16, 17):
        put(img, 6, y, orange[0])
        put(img, 7, y, orange[4] if y == 17 else orange[3])
        put(img, 24, y, orange[2] if y == 17 else orange[1])
        put(img, 25, y, orange[0])

    # 3. Upper nested copper kettle: spout pointing LEFT + hammered belly 1 + dark oval mouth above
    # Curved copper spout pointing LEFT (x=1..7, y=6..14)
    left_spout = {
        14: [(4, 0), (5, 2), (6, 3)],
        13: [(3, 0), (4, 2), (5, 3), (6, 3)],
        12: [(2, 0), (3, 3), (4, 4), (5, 3), (6, 4)],
        11: [(2, 0), (3, 4), (4, 4), (5, 2), (6, 0)],
        10: [(1, 0), (2, 5), (3, 4), (4, 2), (5, 0)],
        9: [(1, 0), (2, 5), (3, 3), (4, 1), (5, 0)],
        8: [(1, 0), (2, 4), (3, 2), (4, 0)],
        7: [(1, -1), (2, 0), (3, 4), (4, 0)],  # -1 -> dark spout bore hole at left tip
        6: [(1, 0), (2, 5), (3, 0)],
        5: [(2, 0)],
    }
    for y, pts in left_spout.items():
        for x, idx in pts:
            put(img, x, y, darkwood[0] if idx == -1 else orange[idx])

    # Small riveted iron bail lug on opposite (right) shoulder of upper kettle
    rect(img, 24, 10, 25, 12, steel[0])
    put(img, 24, 11, steel[4])

    # Upper nested hammered copper belly (y=9..17)
    upper_spans = {
        9: (8, 23),
        10: (7, 24),
        11: (7, 24),
        12: (7, 24),
        13: (7, 24),
        14: (7, 24),
        15: (8, 23),
        16: (8, 23),
        17: (9, 22),   # Dark nesting recess inside lower kettle's bright y=18 rolled collar
    }
    for y, (xl, xr) in upper_spans.items():
        for x in range(xl, xr + 1):
            if y == 17:
                # Deep dark recess showing upper kettle tucked inside lower kettle's rim
                put(img, x, y, orange[0] if x <= 12 else darkwood[0])
                continue
            is_outline = (x == xl or x == xr)
            if is_outline and not (x == 7 and 11 <= y <= 14):
                put(img, x, y, orange[0])
                continue

            if x <= 9:
                c = orange[3]
            elif x <= 14:
                c = orange[4] if y <= 14 else orange[3]
            elif x <= 18:
                c = orange[3] if y <= 14 else orange[2]
            elif x <= 21:
                c = orange[2] if y <= 14 else orange[1]
            else:
                c = orange[1]
            put(img, x, y, c)

    # Hammered copper dimple facets on upper belly
    upper_glints = [
        (9, 11, 5, 3), (10, 11, 5, 3), (13, 11, 5, 3),
        (11, 13, 5, 3), (12, 13, 5, 3), (15, 12, 4, 2), (16, 12, 4, 2),
        (9, 14, 4, 2), (13, 15, 4, 2), (14, 15, 4, 2),
        (18, 12, 4, 1), (17, 14, 3, 1), (20, 13, 3, 1),
    ]
    for gx, gy, hi_i, lo_i in upper_glints:
        put(img, gx, gy, orange[hi_i])
        put(img, gx + 1, gy + 1, orange[lo_i])

    # 4. Rolled top copper rim + dark oval mouth above (x=8..23, y=3..10)
    mcx, mcy = 15.5, 6.6
    mrx, mry = 7.6, 3.6
    for y in range(3, 12):
        for x in range(8, 24):
            dx = (x - mcx) / mrx
            dy = (y - mcy) / mry
            d = math.hypot(dx, dy)
            if d <= 1.0:
                # Inner hollow oval mouth
                di = math.hypot((x - mcx) / 5.5, (y - 6.7) / 2.1)
                if di <= 1.0:
                    # Deep dark hollow interior with warm dim copper glint on far inner-right wall
                    if x <= 15:
                        put(img, x, y, darkwood[0])
                    elif x <= 18:
                        put(img, x, y, wood[0] if y >= 6 else darkwood[0])
                    else:
                        put(img, x, y, orange[1] if (y == 7 and x == 20) else orange[0])
                elif d > 0.84:
                    put(img, x, y, orange[0])
                else:
                    # Rolled copper rim top-left lit
                    if x <= 14 and y >= 7:
                        put(img, x, y, orange[5])
                    elif x <= 16:
                        put(img, x, y, orange[4])
                    elif x <= 20:
                        put(img, x, y, orange[3])
                    else:
                        put(img, x, y, orange[2])

    # Crisp neck crease immediately under the front lip of the upper oval rim
    for x in range(10, 22):
        if img.getpixel((x, 10)) == orange[0]:
            put(img, x, 11, orange[2] if x <= 14 else orange[1])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-double-strap-bellows", (32, 32), draw_double_strap_bellows()),
        ("fa-shield-press-bench", (48, 32), draw_shield_press_bench()),
        ("fa-copper-kettle-nest", (32, 32), draw_copper_kettle_nest()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()