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


PAL = {name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for shades in PAL.values() for (r, g, b, _) in shades}


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return PAL[ramp][idx]


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, color)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int] = (32, 32)) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def draw_hunters_canoe_peg_rack() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow beneath canoe base
    hline(img, 9, 22, 30, C("ink", 1))
    hline(img, 5, 26, 29, C("ink", 1))
    hline(img, 8, 23, 29, C("ink", 0))
    hline(img, 4, 27, 28, C("ink", 1))
    hline(img, 7, 24, 28, C("ink", 0))

    # 2. Canoe-shaped wooden base in 3/4 top-down perspective
    # d = 1..15 from center x=15.5 -> (y_back, y_front_rim, y_bot)
    canoe_profile = {
        1: (17, 22, 28),
        2: (17, 22, 28),
        3: (17, 22, 28),
        4: (17, 22, 28),
        5: (17, 22, 28),
        6: (17, 22, 28),
        7: (17, 21, 28),
        8: (17, 21, 27),
        9: (17, 21, 27),
        10: (17, 20, 26),
        11: (17, 20, 25),
        12: (16, 19, 24),
        13: (16, 18, 22),
        14: (15, 17, 20),
        15: (15, 16, 18),
    }

    mask = set()
    col_bounds = {}
    for x in range(1, 31):
        d = int(abs(x - 15.5) + 0.5)
        yb, yf, ybot = canoe_profile[d]
        col_bounds[x] = (yb, yf, ybot, d)
        for y in range(yb, ybot + 1):
            mask.add((x, y))

    for x, y in sorted(mask):
        yb, yf, ybot, d = col_bounds[x]
        is_outline = (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        )
        if is_outline:
            px(img, x, y, C("wood", 0))
            continue

        if y == yf:
            # Near gunwale rail
            if x <= 11:
                px(img, x, y, C("cedar", 6))
            elif x <= 20:
                px(img, x, y, C("cedar", 5))
            elif x <= 26:
                px(img, x, y, C("cedar", 4))
            else:
                px(img, x, y, C("cedar", 3))
        elif y < yf:
            # 3/4 top plane: bow/stern deck triangles + recessed interior mounting deck
            if x <= 5:
                px(img, x, y, C("cedar", 5) if y == yb + 1 else C("cedar", 4))
            elif x >= 26:
                px(img, x, y, C("cedar", 3) if y == yb + 1 else C("wood", 4))
            elif x in (6, 25):
                px(img, x, y, C("wood", 2))
            elif x in (11, 20):
                # Canoe cross-thwarts
                px(img, x, y, C("cedar", 4) if x == 11 else C("cedar", 3))
            else:
                if y == yb + 1:
                    px(img, x, y, C("wood", 2))
                else:
                    px(img, x, y, C("wood", 4) if x <= 18 else C("wood", 3))
        else:
            # Curved front planked hull face
            dy = y - yf
            if dy <= 2:
                if x <= 12:
                    px(img, x, y, C("cedar", 4))
                elif x <= 20:
                    px(img, x, y, C("wood", 5))
                elif x <= 25:
                    px(img, x, y, C("wood", 4))
                else:
                    px(img, x, y, C("wood", 3))
            elif dy == 3:
                # Lapstrake plank seam
                px(img, x, y, C("wood", 2) if x <= 23 else C("wood", 1))
            else:
                if x <= 13:
                    px(img, x, y, C("wood", 3))
                elif x <= 21:
                    px(img, x, y, C("wood", 2))
                else:
                    px(img, x, y, C("wood", 1))

    # 3. Three upright wooden pegs anchored into canoe base
    # Left peg stem (under left mitten)
    for y in range(17, 21):
        px(img, 6, y, C("wood", 0))
        px(img, 7, y, C("wood", 3) if y <= 18 else C("cedar", 4))
        px(img, 8, y, C("wood", 2) if y <= 18 else C("wood", 3))
        px(img, 9, y, C("wood", 0))
    px(img, 7, 21, C("wood", 1))
    px(img, 8, 21, C("wood", 1))
    px(img, 10, 19, C("wood", 1))
    px(img, 10, 20, C("wood", 1))

    # Right peg stem (under right mitten)
    for y in range(17, 21):
        px(img, 22, y, C("wood", 0))
        px(img, 23, y, C("wood", 2) if y <= 18 else C("wood", 4))
        px(img, 24, y, C("wood", 1) if y <= 18 else C("wood", 2))
        px(img, 25, y, C("wood", 0))
    px(img, 23, 21, C("wood", 1))
    px(img, 24, 21, C("wood", 1))
    px(img, 26, 19, C("wood", 1))
    px(img, 26, 20, C("wood", 1))

    # Center uncovered upright turned wooden peg
    hline(img, 14, 17, 9, C("wood", 0))
    px(img, 13, 10, C("wood", 0))
    px(img, 14, 10, C("cedar", 6))
    px(img, 15, 10, C("cedar", 6))
    px(img, 16, 10, C("cedar", 5))
    px(img, 17, 10, C("cedar", 4))
    px(img, 18, 10, C("wood", 0))

    px(img, 13, 11, C("wood", 0))
    px(img, 14, 11, C("cedar", 5))
    px(img, 15, 11, C("cedar", 4))
    px(img, 16, 11, C("cedar", 3))
    px(img, 17, 11, C("wood", 3))
    px(img, 18, 11, C("wood", 0))

    px(img, 14, 12, C("wood", 0))
    px(img, 15, 12, C("wood", 4))
    px(img, 16, 12, C("wood", 2))
    px(img, 17, 12, C("wood", 0))

    for y in range(13, 21):
        px(img, 14, y, C("wood", 0))
        px(img, 15, y, C("cedar", 5) if y <= 18 else C("cedar", 4))
        px(img, 16, y, C("cedar", 3) if y <= 18 else C("wood", 3))
        px(img, 17, y, C("wood", 0))
    px(img, 15, 21, C("wood", 1))
    px(img, 16, 21, C("wood", 1))
    px(img, 18, 19, C("wood", 1))
    px(img, 18, 20, C("wood", 1))

    # 4. Broad red wool mittens fitted over the two outer pegs, thumbs turned outward
    # Left mitten (body x=4..11, outward-left thumb x=1..3)
    left_rows = {
        3: [(6, 0), (7, 0), (8, 0), (9, 0)],
        4: [(5, 0), (6, 5), (7, 5), (8, 5), (9, 4), (10, 0)],
        5: [(4, 0), (5, 5), (6, 5), (7, 5), (8, 4), (9, 4), (10, 3), (11, 0)],
        6: [(4, 0), (5, 5), (6, 5), (7, 4), (8, 4), (9, 3), (10, 2), (11, 0)],
        7: [(4, 0), (5, 4), (6, 5), (7, 3), (8, 4), (9, 3), (10, 2), (11, 0)],
        8: [(1, 0), (2, 0), (4, 0), (5, 4), (6, 4), (7, 3), (8, 4), (9, 3), (10, 2), (11, 0)],
        9: [(1, 0), (2, 5), (3, 0), (4, 0), (5, 4), (6, 3), (7, 4), (8, 3), (9, 3), (10, 2), (11, 0)],
        10: [(1, 0), (2, 4), (3, 3), (4, 1), (5, 4), (6, 4), (7, 3), (8, 3), (9, 2), (10, 1), (11, 0)],
        11: [(1, 0), (2, 3), (3, 3), (4, 2), (5, 4), (6, 3), (7, 3), (8, 3), (9, 2), (10, 2), (11, 0)],
        12: [(2, 0), (3, 2), (4, 3), (5, 3), (6, 3), (7, 3), (8, 2), (9, 2), (10, 1), (11, 0)],
        13: [(3, 0), (4, 0), (5, 3), (6, 3), (7, 3), (8, 2), (9, 2), (10, 1), (11, 0)],
        14: [(4, 0), (5, 2), (6, 1), (7, 2), (8, 1), (9, 2), (10, 1), (11, 0)],
        15: [(4, 0), (5, 4), (6, 2), (7, 4), (8, 2), (9, 3), (10, 1), (11, 0)],
        16: [(4, 0), (5, 4), (6, 2), (7, 3), (8, 2), (9, 3), (10, 1), (11, 0)],
        17: [(5, 0), (6, 0), (7, 0), (8, 0), (9, 0), (10, 0)],
    }
    for y, cols in left_rows.items():
        for x, shade in cols:
            px(img, x, y, C("red", shade))

    # Right mitten (body x=20..27, outward-right thumb x=28..30, top-left lit)
    right_rows = {
        3: [(22, 0), (23, 0), (24, 0), (25, 0)],
        4: [(21, 0), (22, 5), (23, 5), (24, 4), (25, 4), (26, 0)],
        5: [(20, 0), (21, 5), (22, 5), (23, 5), (24, 4), (25, 4), (26, 3), (27, 0)],
        6: [(20, 0), (21, 5), (22, 5), (23, 4), (24, 4), (25, 3), (26, 2), (27, 0)],
        7: [(20, 0), (21, 4), (22, 5), (23, 3), (24, 4), (25, 3), (26, 2), (27, 0)],
        8: [(20, 0), (21, 4), (22, 4), (23, 3), (24, 4), (25, 3), (26, 2), (27, 0), (29, 0), (30, 0)],
        9: [(20, 0), (21, 4), (22, 3), (23, 4), (24, 3), (25, 3), (26, 2), (27, 0), (28, 0), (29, 4), (30, 0)],
        10: [(20, 0), (21, 4), (22, 4), (23, 3), (24, 3), (25, 2), (26, 2), (27, 1), (28, 3), (29, 2), (30, 0)],
        11: [(20, 0), (21, 4), (22, 3), (23, 3), (24, 3), (25, 2), (26, 2), (27, 2), (28, 2), (29, 1), (30, 0)],
        12: [(20, 0), (21, 3), (22, 3), (23, 3), (24, 2), (25, 2), (26, 1), (27, 1), (28, 1), (29, 0)],
        13: [(20, 0), (21, 3), (22, 3), (23, 3), (24, 2), (25, 2), (26, 1), (27, 0), (28, 0)],
        14: [(20, 0), (21, 2), (22, 1), (23, 2), (24, 1), (25, 2), (26, 1), (27, 0)],
        15: [(20, 0), (21, 4), (22, 2), (23, 4), (24, 2), (25, 3), (26, 1), (27, 0)],
        16: [(20, 0), (21, 4), (22, 2), (23, 3), (24, 2), (25, 3), (26, 1), (27, 0)],
        17: [(21, 0), (22, 0), (23, 0), (24, 0), (25, 0), (26, 0)],
    }
    for y, cols in right_rows.items():
        for x, shade in cols:
            px(img, x, y, C("red", shade))

    return img


def draw_lodge_honeycomb_log_table() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under the two dark log rounds & overhang
    hline(img, 5, 11, 29, C("ink", 1))
    hline(img, 20, 26, 29, C("ink", 1))
    hline(img, 6, 10, 29, C("ink", 0))
    hline(img, 21, 25, 29, C("ink", 0))
    hline(img, 3, 28, 28, C("ink", 1))
    hline(img, 5, 11, 28, C("ink", 0))
    hline(img, 20, 26, 28, C("ink", 0))
    hline(img, 4, 27, 27, C("ink", 1))

    # Precompute oval tabletop bounds for x=1..30
    oval_cols = {
        1: (5, 15),
        2: (5, 15),
        3: (5, 15),
        4: (5, 15),
        5: (5, 15),
        6: (6, 14),
        7: (6, 14),
        8: (6, 14),
        9: (6, 14),
        10: (6, 14),
        11: (7, 13),
        12: (7, 13),
        13: (8, 12),
        14: (8, 12),
        15: (9, 11),
    }
    slab_bot = {}
    for x in range(1, 31):
        d = int(abs(x - 15.5) + 0.5)
        _, fy = oval_cols[d]
        slab_bot[x] = fy + 5

    # 2. Two stout dark log rounds (left x=4..12, right x=19..27)
    base_shade = [0, 4, 5, 4, 3, 3, 2, 1, 0]
    for x0, is_right_log in ((4, False), (19, True)):
        for dx in range(9):
            x = x0 + dx
            y_bot = 27 if dx in (0, 1, 7, 8) else 28
            for y in range(17, y_bot + 1):
                if dx in (0, 8) or y == y_bot:
                    px(img, x, y, C("darkwood", 0))
                    continue
                s = base_shade[dx]
                if is_right_log and s == 5:
                    s = 4
                # Vertical dark bark fissures
                if dx == 3 and y in (22, 23, 25, 26):
                    s = 2
                elif dx == 5 and y in (21, 22, 24, 26):
                    s = 1
                elif dx == 2 and y in (24, 25):
                    s = 3
                # Cast shadow directly beneath overhanging pale pine slab
                under = y - slab_bot[x]
                if under <= 1:
                    s = 0 if dx >= 5 else 1
                elif under == 2:
                    s = max(1, s - 2)
                px(img, x, y, C("darkwood", s))

    # 3. Thick oval slice of pale pine (top plane + 5px thick front slab face)
    for x in range(1, 31):
        d = int(abs(x - 15.5) + 0.5)
        ty, fy = oval_cols[d]
        by = slab_bot[x]

        if x in (1, 30):
            vline(img, x, ty, by, C("cedar", 0))
            continue

        # Back outline and bottom slab outline
        px(img, x, ty, C("cedar", 0))
        px(img, x, by, C("cedar", 0))

        # Top plane of pale pine slice (y = ty+1 .. fy-1)
        for y in range(ty + 1, fy):
            # Subtle oval growth rings centered slightly forward at (15.5, 11.2)
            rx = (x - 15.5) / 13.5
            ry = (y - 11.2) / 4.2
            dist = math.sqrt(rx * rx + ry * ry)

            if y == ty + 1 and x <= 22:
                col = C("cream", 6)
            elif dist < 0.16:
                col = C("cedar", 6)
            elif 0.42 <= dist <= 0.52 or 0.78 <= dist <= 0.86:
                col = C("cream", 3) if x + 2 * y >= 36 else C("cedar", 6)
            else:
                if x + 2 * y < 32:
                    col = C("cream", 6)
                elif x + 2 * y < 41:
                    col = C("cream", 5)
                else:
                    col = C("cream", 4)
            px(img, x, y, col)

        # Crisp front bevel edge separating top plane from slab thickness
        if x <= 17:
            px(img, x, fy, C("cream", 6))
        elif x <= 24:
            px(img, x, fy, C("cream", 4))
        else:
            px(img, x, fy, C("cedar", 5))

        # Thick vertical slab front face (y = fy+1 .. by-1)
        for y in range(fy + 1, by):
            is_bottom_row = y == by - 1
            grain = (x % 3 == 0)
            if x <= 10:
                col = C("cedar", 5) if (grain or is_bottom_row) else C("cedar", 6)
            elif x <= 19:
                if is_bottom_row:
                    col = C("cedar", 3)
                else:
                    col = C("cedar", 4) if grain else C("cedar", 5)
            elif x <= 25:
                if is_bottom_row:
                    col = C("cedar", 2)
                else:
                    col = C("cedar", 3) if grain else C("cedar", 4)
            else:
                col = C("cedar", 1) if (grain or is_bottom_row) else C("cedar", 2)
            px(img, x, y, col)

    # 4. Three circular cup wells bored straight through along the curved back edge
    # Each well is a 4x4 corner-clipped circle showing inner bore wall & deep through-hole
    wells = [
        (7, 8),   # Left well: x=7..10, y=8..11
        (14, 7),  # Middle well: x=14..17, y=7..10
        (21, 8),  # Right well: x=21..24, y=8..11
    ]
    for wx, wy in wells:
        # Top cut rim (2px)
        px(img, wx + 1, wy, C("cedar", 0))
        px(img, wx + 2, wy, C("cedar", 0))
        # Upper bore wall inside pine thickness (4px)
        px(img, wx, wy + 1, C("cedar", 0))
        px(img, wx + 1, wy + 1, C("cedar", 2))
        px(img, wx + 2, wy + 1, C("cedar", 3))
        px(img, wx + 3, wy + 1, C("cedar", 0))
        # Deep open through-bore into dark under-table shadow (4px)
        px(img, wx, wy + 2, C("cedar", 0))
        px(img, wx + 1, wy + 2, C("darkwood", 0))
        px(img, wx + 2, wy + 2, C("darkwood", 0))
        px(img, wx + 3, wy + 2, C("cedar", 1))
        # Front inner bore lip (2px) + tabletop catch-light
        px(img, wx + 1, wy + 3, C("cedar", 1))
        px(img, wx + 2, wy + 3, C("cedar", 1))
        px(img, wx + 1, wy + 4, C("cream", 6))
        px(img, wx + 2, wy + 4, C("cream", 6))

    return img


def draw_acorn_loaf(img: Image.Image, x0: int, y0: int, is_right: bool = False) -> None:
    # 1. Golden-brown acorn-shaped lower loaf body (x0+1 .. x0+6, y0+7 .. 18)
    for y in range(y0 + 7, 19):
        px(img, x0 + 1, y, C("cha", 0))
        px(img, x0 + 6, y, C("cha", 0))
        if y == y0 + 8:
            # Warm cast shadow under overhanging dark acorn cap
            shades = [4, 3, 3, 2] if not is_right else [3, 3, 2, 1]
        else:
            shades = [6, 5, 4, 3] if not is_right else [5, 5, 4, 2]
            if not is_right and y in (y0 + 9, y0 + 10):
                shades[0] = 7
        for i, s in enumerate(shades):
            px(img, x0 + 2 + i, y, C("cha", s))

    # 2. Overhanging dark scored acorn cap + stem nub (x0 .. x0+7, y0 .. y0+7)
    # Stem nub
    px(img, x0 + 3, y0, C("darkwood", 0))
    px(img, x0 + 4, y0, C("darkwood", 0))

    # Upper crown (y0 + 1)
    px(img, x0 + 1, y0 + 1, C("darkwood", 0))
    px(img, x0 + 2, y0 + 1, C("darkwood", 0))
    px(img, x0 + 3, y0 + 1, C("wood", 4))
    px(img, x0 + 4, y0 + 1, C("darkwood", 4))
    px(img, x0 + 5, y0 + 1, C("darkwood", 0))
    px(img, x0 + 6, y0 + 1, C("darkwood", 0))

    # Broad cap dome interior (6x4 at y0+2 .. y0+5, plus curved lower rim at y0+6 .. y0+7)
    for iy in range(4):
        y = y0 + 2 + iy
        px(img, x0, y, C("darkwood", 0))
        px(img, x0 + 7, y, C("darkwood", 0))
        for ix in range(6):
            x = x0 + 1 + ix
            if ix <= 2 and iy <= 1:
                col = C("darkwood", 5) if (ix == 1 and iy == 0 and not is_right) else C("darkwood", 4)
            elif ix + iy <= 5:
                col = C("darkwood", 3)
            elif ix == 5 and iy >= 2:
                col = C("darkwood", 1)
            else:
                col = C("darkwood", 2)
            px(img, x, y, col)

    # Diagonal diamond baker's scoring slashes across dark cap dome
    px(img, x0 + 2, y0 + 2, C("cha", 5))
    px(img, x0 + 4, y0 + 2, C("cha", 5))
    px(img, x0 + 3, y0 + 3, C("cha", 6) if not is_right else C("cha", 5))
    px(img, x0 + 5, y0 + 3, C("wood", 5))
    px(img, x0 + 2, y0 + 4, C("cha", 5))
    px(img, x0 + 4, y0 + 4, C("wood", 5))
    px(img, x0 + 3, y0 + 4, C("darkwood", 2))
    px(img, x0 + 4, y0 + 3, C("darkwood", 2))
    px(img, x0 + 5, y0 + 5, C("wood", 4))

    # Overhanging lower cap lip curving convexly across front in 3/4 view
    px(img, x0, y0 + 6, C("darkwood", 0))
    px(img, x0 + 1, y0 + 6, C("darkwood", 0))
    px(img, x0 + 2, y0 + 6, C("darkwood", 3))
    px(img, x0 + 3, y0 + 6, C("darkwood", 3))
    px(img, x0 + 4, y0 + 6, C("darkwood", 2))
    px(img, x0 + 5, y0 + 6, C("darkwood", 1))
    px(img, x0 + 6, y0 + 6, C("darkwood", 0))
    px(img, x0 + 7, y0 + 6, C("darkwood", 0))

    hline(img, x0 + 2, x0 + 5, y0 + 7, C("darkwood", 0))


def draw_lodge_acorn_bread_crock() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under squat crock
    hline(img, 8, 23, 30, C("ink", 1))
    hline(img, 5, 26, 29, C("ink", 1))
    hline(img, 8, 23, 29, C("ink", 0))
    hline(img, 4, 27, 28, C("ink", 1))
    hline(img, 7, 24, 28, C("ink", 0))

    # Wide oval mouth profile for x=3..28 (d = 1..13)
    mouth_cols = {
        1: (11, 18),
        2: (11, 18),
        3: (11, 18),
        4: (11, 18),
        5: (11, 18),
        6: (11, 18),
        7: (12, 17),
        8: (12, 17),
        9: (12, 17),
        10: (12, 17),
        11: (13, 16),
        12: (13, 16),
        13: (14, 15),
    }

    # 2. Back rim & dark hollow interior of the wide oval mouth (behind loaves)
    for x in range(3, 29):
        d = int(abs(x - 15.5) + 0.5)
        mb, mf = mouth_cols[d]
        px(img, x, mb, C("cream", 0))
        if mb + 1 < mf:
            px(img, x, mb + 1, C("cream", 4) if x <= 18 else C("cream", 3))
        for y in range(mb + 2, mf):
            px(img, x, y, C("wood", 1) if y <= mb + 3 else C("cream", 0))

    # 3. Three upright acorn-shaped brown loaves rising out of the wide oval mouth
    draw_acorn_loaf(img, 4, 4, is_right=False)
    draw_acorn_loaf(img, 20, 4, is_right=True)
    draw_acorn_loaf(img, 12, 2, is_right=False)

    # 4. Squat cream stoneware crock front rim, side lugs & rounded belly
    crock_bot = {
        1: 28,
        2: 28,
        3: 28,
        4: 28,
        5: 28,
        6: 28,
        7: 28,
        8: 28,
        9: 27,
        10: 27,
        11: 26,
        12: 25,
        13: 23,
    }

    crock_mask = set()
    for x in range(3, 29):
        d = int(abs(x - 15.5) + 0.5)
        _, mf = mouth_cols[d]
        cb = crock_bot[d]
        start_y = 14 if d == 13 else mf
        for y in range(start_y, cb + 1):
            crock_mask.add((x, y))

    for x, y in sorted(crock_mask):
        d = int(abs(x - 15.5) + 0.5)
        _, mf = mouth_cols[d]
        cb = crock_bot[d]

        is_outline = (
            y == mf
            or (x - 1, y) not in crock_mask
            or (x + 1, y) not in crock_mask
            or (x, y + 1) not in crock_mask
        )
        if is_outline:
            px(img, x, y, C("cream", 0))
            continue

        dy = y - mf
        if dy == 1:
            # Thick glazed front rim highlight
            if x <= 16:
                px(img, x, y, C("cream", 6))
            elif x <= 22:
                px(img, x, y, C("cream", 5))
            elif x <= 25:
                px(img, x, y, C("cream", 4))
            else:
                px(img, x, y, C("cream", 3))
        elif dy == 2:
            # Rolled rim lower curve
            if x <= 15:
                px(img, x, y, C("cream", 4))
            elif x <= 22:
                px(img, x, y, C("cream", 3))
            else:
                px(img, x, y, C("cream", 2))
        elif dy == 3:
            # Subtle collar undercut groove
            if x <= 12:
                px(img, x, y, C("cream", 4))
            elif x <= 20:
                px(img, x, y, C("cream", 3))
            else:
                px(img, x, y, C("cream", 2))
        else:
            # Squat stoneware belly volume + horizontal wheel-thrown band
            if x == 4:
                s = 4
            elif x <= 9:
                s = 6 if (6 <= x <= 8 and y <= 24) else 5
            elif x <= 17:
                s = 4
            elif x <= 22:
                s = 3
            elif x <= 25:
                s = 2
            else:
                s = 1

            if y == 23 and 5 <= x <= 23:
                s = min(6, s + 1)
            elif y == 24 and 10 <= x <= 25:
                s = max(1, s - 1)

            if y == cb - 1:
                s = max(1, s - 1)

            px(img, x, y, C("cream", s))

    # Small rustic stoneware side lug handles
    vline(img, 2, 18, 21, C("cream", 0))
    px(img, 3, 18, C("cream", 0))
    px(img, 3, 19, C("cream", 6))
    px(img, 3, 20, C("cream", 4))
    px(img, 3, 21, C("cream", 0))

    vline(img, 29, 18, 21, C("cream", 0))
    px(img, 28, 18, C("cream", 0))
    px(img, 28, 19, C("cream", 3))
    px(img, 28, 20, C("cream", 1))
    px(img, 28, 21, C("cream", 0))

    return img


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-hunters-canoe-peg-rack": draw_hunters_canoe_peg_rack(),
        "fa-lodge-honeycomb-log-table": draw_lodge_honeycomb_log_table(),
        "fa-lodge-acorn-bread-crock": draw_lodge_acorn_bread_crock(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()