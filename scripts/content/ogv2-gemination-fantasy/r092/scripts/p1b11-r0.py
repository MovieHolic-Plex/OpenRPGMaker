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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    ramp: [(*hex_to_rgb(c), 255) for c in cols]
    for ramp, cols in PALETTE_HEX.items()
}

VALID_RGB: set[tuple[int, int, int]] = {
    hex_to_rgb(c) for cols in PALETTE_HEX.values() for c in cols
}


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return PAL[ramp][idx]


def px(img: Image.Image, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), c)


def hline(img: Image.Image, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, c)


def vline(img: Image.Image, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, c)


def rect_fill(img: Image.Image, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=c)


def stamp_grid(
    img: Image.Image,
    ox: int,
    oy: int,
    rows: list[str],
    cmap: dict[str, tuple[int, int, int, int]],
) -> None:
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != "." and ch in cmap:
                px(img, ox + dx, oy + dy, cmap[ch])


def draw_ridged_melon(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    furrow_positions: list[float],
) -> set[tuple[int, int]]:
    w, h = img.size
    mask: set[tuple[int, int]] = set()
    for y in range(h):
        for x in range(w):
            nx = abs((x - cx) / rx)
            ny = abs((y - cy) / ry)
            if (nx ** 2.35) + (ny ** 2.05) <= 1.0:
                mask.add((x, y))

    for (x, y) in mask:
        is_outline = any(
            (x + dx, y + dy) not in mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outline:
            px(img, x, y, col("yellow", 0))
            continue

        nx = (x - cx) / rx
        h_loc = ry * (max(0.06, 1.0 - (abs(nx) ** 2.35)) ** (1.0 / 2.05))
        v = (y - cy) / h_loc

        min_dist = min(abs(v - fp) for fp in furrow_positions)
        is_furrow = min_dist < 0.13 and abs(nx) < 0.88

        light = -0.55 * nx - 0.85 * v
        if is_furrow:
            shade = 2 if light > -0.15 else 1
            if nx > 0.45 or v > 0.45:
                shade = 1
        else:
            if light > 0.42:
                shade = 5
            elif light > 0.05:
                shade = 4
            elif light > -0.35:
                shade = 3
            elif light > -0.68:
                shade = 2
            else:
                shade = 1

            # Extra crisp specular gleam on upper-left rib crests
            if -0.65 < nx < 0.15 and -0.58 < v < -0.12 and min_dist > 0.17:
                shade = 5

        px(img, x, y, col("yellow", shade))

    return mask


def draw_melon_bundle() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # Contact shadow underneath melons and cloth sling
    hline(img, 5, 26, 15, col("pavement", 0))
    hline(img, 9, 22, 15, col("ink", 0))
    hline(img, 3, 5, 14, col("pavement", 0))
    hline(img, 26, 28, 14, col("pavement", 0))
    px(img, 2, 8, col("pavement", 0))
    px(img, 28, 8, col("pavement", 0))

    # Back long golden melon
    back_mask = draw_ridged_melon(
        img, cx=15.0, cy=4.5, rx=13.2, ry=3.85, furrow_positions=[-0.38, 0.12, 0.58]
    )
    # Stem stub for back melon (left pole)
    px(img, 1, 4, col("wood", 0))
    px(img, 1, 5, col("wood", 0))
    px(img, 2, 4, col("wood", 4))
    px(img, 2, 5, col("wood", 2))
    # Blossom scar on right pole
    px(img, 28, 4, col("wood", 1))

    # Broad green cloth sling wrapping over the back melon
    for x in range(12, 20):
        ys = [y for (mx, y) in back_mask if mx == x]
        if not ys:
            continue
        y_min, y_max = min(ys), max(ys)
        for y in range(y_min, y_max + 1):
            if x in (12, 19) or y == y_min:
                px(img, x, y, col("green", 0))
            else:
                if x in (13, 14):
                    c_idx = 4 if y <= y_min + 2 else 3
                elif x == 15:
                    c_idx = 2
                elif x in (16, 17):
                    c_idx = 4 if y == y_min + 1 else 3
                else:
                    c_idx = 2
                px(img, x, y, col("green", c_idx))

    # Front long golden melon (3/4 top-down foreground)
    front_mask = draw_ridged_melon(
        img, cx=15.5, cy=10.1, rx=13.7, ry=4.25, furrow_positions=[-0.42, 0.04, 0.48]
    )
    # Stem stub for front melon (left pole)
    px(img, 0, 9, col("wood", 0))
    px(img, 1, 9, col("wood", 0))
    px(img, 1, 10, col("wood", 4))
    px(img, 1, 11, col("wood", 0))
    px(img, 2, 10, col("wood", 3))
    # Blossom scar on right pole
    px(img, 29, 10, col("wood", 1))

    # Broad green cloth sling wrapping across & under the front melon
    for x in range(12, 20):
        ys = [y for (mx, y) in front_mask if mx == x]
        if not ys:
            continue
        y_min, y_max = min(ys), max(ys)
        for y in range(y_min, y_max + 1):
            if x in (12, 19) or y == y_max:
                px(img, x, y, col("green", 0))
            elif y == y_min:
                px(img, x, y, col("green", 0))
            else:
                rel_y = y - y_min
                if rel_y <= 2:
                    row_shades = {13: 5, 14: 4, 15: 2, 16: 4, 17: 4, 18: 3}
                elif rel_y <= 4:
                    row_shades = {13: 4, 14: 3, 15: 2, 16: 3, 17: 3, 18: 2}
                else:
                    row_shades = {13: 3, 14: 2, 15: 1, 16: 2, 17: 1, 18: 1}
                px(img, x, y, col("green", row_shades[x]))

    # Large sculpted green bow tied between the two melons' ridged backs
    bow_rows = [
        ".OOOO......OOOO.",
        "O5544OO..OO4433O",
        "O54114OOOO43113O",
        "O41OO3O54O3OO12O",
        "O43234O43O33222O",
        ".OOOO3O32O2OOOO.",
        "...O43OOOO32O...",
        "..O443O..O321O..",
        "..O4O2O..O3O1O..",
        "...O.O....O.O...",
    ]
    green_map = {
        "O": col("green", 0),
        "1": col("green", 1),
        "2": col("green", 2),
        "3": col("green", 3),
        "4": col("green", 4),
        "5": col("green", 5),
    }
    stamp_grid(img, 8, 1, bow_rows, green_map)

    return img


def draw_rye_loaf(img: Image.Image, x0: int, x1: int, y_top: int, y_bot: int, right_bias: int = 0) -> None:
    cx = 0.5 * (x0 + x1)
    rx = 0.5 * (x1 - x0) + 0.4
    cy = y_bot - 1.0
    ry = (y_bot - y_top) - 0.3

    mask: set[tuple[int, int]] = set()
    for y in range(y_top, y_bot + 1):
        for x in range(x0, x1 + 1):
            nx = abs((x - cx) / rx)
            ny = max(0.0, (cy - y) / ry) if y < cy else 0.0
            if (nx ** 2.4) + (ny ** 2.0) <= 1.0:
                mask.add((x, y))

    for (x, y) in mask:
        is_outline = (
            y == y_top
            or x == x0
            or x == x1
            or any(
                (x + dx, y + dy) not in mask and (y + dy) <= y_bot
                for dx, dy in ((-1, 0), (1, 0), (0, -1))
            )
        )
        if is_outline:
            px(img, x, y, col("darkwood", 0))
            continue

        nx = (x - cx) / rx
        ny = (y - y_top) / max(1.0, (y_bot - y_top))
        light = -0.55 * nx + 0.75 * (0.45 - ny) - 0.12 * right_bias

        if light > 0.25:
            c = col("wood", 4)
        elif light > 0.05:
            c = col("darkwood", 5)
        elif light > -0.18:
            c = col("darkwood", 4)
        elif light > -0.38:
            c = col("darkwood", 3)
        else:
            c = col("darkwood", 2)
        px(img, x, y, c)

    # Diagonal flour-dusted baker's score slashes on top of the rye crust
    sx1 = x0 + 3
    sx2 = x0 + 6
    for i in range(3):
        px(img, sx1 + i, y_top + 2 + i, col("cream", 3) if i == 1 else col("earth", 4))
        px(img, sx1 + i + 1, y_top + 2 + i, col("darkwood", 2))
        px(img, sx2 + i, y_top + 2 + i, col("cream", 3) if i == 1 else col("earth", 4))
        px(img, sx2 + i + 1, y_top + 2 + i, col("darkwood", 2))


def draw_pretzel_bread_box() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Soft multi-tone opaque contact shadow under the bread chest
    hline(img, 4, 27, 30, col("pavement", 0))
    hline(img, 7, 24, 30, col("ink", 0))
    hline(img, 2, 4, 29, col("pavement", 0))
    hline(img, 27, 29, 29, col("pavement", 0))

    # Open chest side pillars and dark interior cavity behind the loaves
    rect_fill(img, 4, 13, 27, 23, col("darkwood", 1))
    rect_fill(img, 4, 13, 27, 15, col("darkwood", 0))

    # Left cream side wall
    vline(img, 2, 13, 28, col("cream", 0))
    vline(img, 3, 13, 28, col("cream", 5))
    vline(img, 4, 13, 20, col("cream", 0))

    # Right cream side wall (shaded side)
    vline(img, 27, 13, 20, col("cream", 0))
    vline(img, 28, 13, 28, col("cream", 2))
    vline(img, 29, 13, 28, col("cream", 0))

    # Two plump dark rye loaves visible inside behind the scalloped front board
    draw_rye_loaf(img, x0=5, x1=15, y_top=14, y_bot=22, right_bias=0)
    draw_rye_loaf(img, x0=16, x1=26, y_top=14, y_bot=22, right_bias=1)

    # Scalloped cream front board (4 crisp wave scallops across x=4..27)
    scallop_pattern = [21, 20, 19, 19, 20, 21]
    for x in range(4, 28):
        dx_mod = (x - 4) % 6
        y_crest = scallop_pattern[dx_mod]
        px(img, x, y_crest, col("cream", 0))

        # Top bevel highlight following the scalloped contour
        if dx_mod in (1, 2, 3) and x < 24:
            px(img, x, y_crest + 1, col("cream", 6))
        elif x < 25:
            px(img, x, y_crest + 1, col("cream", 5))
        else:
            px(img, x, y_crest + 1, col("cream", 3))

        for y in range(y_crest + 2, 28):
            if x >= 26:
                shade = 2
            elif x >= 23 or y == 27:
                shade = 3
            elif x <= 6 and y <= 23:
                shade = 5
            else:
                shade = 4
            px(img, x, y, col("cream", shade))

    # Decorative recessed molding frame on lower front board
    hline(img, 6, 25, 23, col("cream", 2))
    hline(img, 6, 25, 26, col("cream", 5))
    vline(img, 6, 23, 26, col("cream", 2))
    vline(img, 25, 23, 26, col("cream", 3))
    rect_fill(img, 7, 24, 24, 25, col("cream", 3))
    hline(img, 7, 16, 24, col("cream", 4))

    # Bottom edge and stout corner bracket feet of the chest
    hline(img, 6, 25, 28, col("cream", 0))
    # Left foot (x=2..6, y=27..29)
    hline(img, 2, 6, 29, col("cream", 0))
    px(img, 6, 28, col("cream", 0))
    hline(img, 3, 5, 28, col("cream", 4))
    px(img, 3, 27, col("cream", 5))
    # Right foot (x=25..29, y=27..29)
    hline(img, 25, 29, 29, col("cream", 0))
    px(img, 25, 28, col("cream", 0))
    hline(img, 26, 28, 28, col("cream", 2))
    px(img, 28, 28, col("cream", 1))
    px(img, 28, 27, col("cream", 1))

    # Raised cream lid (3/4 top-down angled lid plane y=4..13)
    hline(img, 4, 27, 4, col("cream", 0))
    for y in range(5, 12):
        x_left = 3 if y <= 8 else 2
        x_right = 28 if y <= 8 else 29
        px(img, x_left, y, col("cream", 0))
        px(img, x_right, y, col("cream", 0))
        for x in range(x_left + 1, x_right):
            if y == 5 and x <= 24:
                shade = 6
            elif x == x_left + 1 and y <= 10:
                shade = 6
            elif x >= x_right - 2:
                shade = 3
            elif x + y <= 21:
                shade = 6
            elif x + y <= 31:
                shade = 5
            else:
                shade = 4
            px(img, x, y, col("cream", shade))

    # Subtle inner lid bevel trim
    hline(img, 5, 25, 11, col("cream", 6))
    hline(img, 22, 27, 11, col("cream", 4))

    # Raised lid front lip thickness (y=12..13)
    px(img, 2, 12, col("cream", 0))
    px(img, 29, 12, col("cream", 0))
    for x in range(3, 29):
        if x <= 10:
            shade = 4
        elif x <= 23:
            shade = 3
        elif x <= 26:
            shade = 2
        else:
            shade = 1
        px(img, x, 12, col("cream", shade))
    hline(img, 2, 29, 13, col("cream", 0))

    # Stout pretzel-shaped wooden handle mounted on the raised lid
    pretzel_rows = [
        "..OOOO....OOOO..",
        ".O5543O..O4432O.",
        "O54OO34OO43OO32O",
        "O5O..O4323O..O2O",
        "O4O..O3432O..O1O",
        ".O43O32OO32O21O.",
        "..OO43O..O32OO..",
        "...O31OOOO21O...",
        "...OOO....OOO...",
    ]

    # Cast shadow of the stout pretzel handle onto the cream lid surface
    for dy, row in enumerate(pretzel_rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                sx, sy = 8 + dx + 1, 2 + dy + 1
                if 4 <= sx <= 27 and 5 <= sy <= 11:
                    px(img, sx, sy, col("cream", 2))

    pretzel_map = {
        "O": col("wood", 0),
        "1": col("floorwood", 1),
        "2": col("floorwood", 2),
        "3": col("floorwood", 3),
        "4": col("floorwood", 4),
        "5": col("floorwood", 5),
    }
    stamp_grid(img, 8, 2, pretzel_rows, pretzel_map)

    return img


def draw_pear_fan_scale() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Soft opaque contact shadow under the square oak foot
    hline(img, 9, 24, 30, col("pavement", 0))
    hline(img, 11, 22, 30, col("ink", 0))
    px(img, 8, 29, col("pavement", 0))
    px(img, 25, 29, col("pavement", 0))

    # Square oak foot in strict 3/4 top-down perspective (top plane y=21..25, front face y=26..29)
    hline(img, 11, 22, 21, col("wood", 0))
    for y in range(22, 26):
        x_l = 10 if y <= 23 else 9
        x_r = 23 if y <= 23 else 24
        px(img, x_l, y, col("wood", 0))
        px(img, x_r, y, col("wood", 0))
        for x in range(x_l + 1, x_r):
            if y == 25 and x <= 21:
                shade = 6
            elif (x + 2 * y) % 5 == 0 and x < 21:
                shade = 4
            elif x <= 15 and y <= 23:
                shade = 6
            elif x >= 21:
                shade = 4
            else:
                shade = 5
            px(img, x, y, col("wood", shade))

    # Ambient shadow on oak top plane from pan (left) and brass pedestal (center-right)
    px(img, 11, 22, col("wood", 3))
    px(img, 12, 22, col("wood", 4))
    px(img, 19, 23, col("wood", 3))
    px(img, 20, 23, col("wood", 3))
    px(img, 20, 24, col("wood", 3))

    # Thick vertical front face of square oak foot (y=26..29)
    for y in range(26, 29):
        px(img, 9, y, col("wood", 0))
        px(img, 24, y, col("wood", 0))
        for x in range(10, 24):
            if y == 26:
                shade = 4 if x <= 14 else (3 if x <= 20 else 2)
            else:
                if x <= 12:
                    shade = 4
                elif x <= 19:
                    shade = 2 if (y == 27 and x in (14, 15, 18)) else 3
                elif x <= 21:
                    shade = 2
                else:
                    shade = 1
            px(img, x, y, col("wood", shade))
    hline(img, 9, 24, 29, col("wood", 0))

    # Stepped brass pedestal collar mounted in center of square oak foot
    hline(img, 13, 20, 24, col("yellow", 0))
    px(img, 14, 24, col("yellow", 4))
    px(img, 15, 24, col("yellow", 4))
    px(img, 16, 24, col("yellow", 3))
    px(img, 17, 24, col("yellow", 3))
    px(img, 18, 24, col("yellow", 2))
    px(img, 19, 24, col("yellow", 1))

    px(img, 14, 23, col("yellow", 0))
    px(img, 15, 23, col("yellow", 5))
    px(img, 16, 23, col("yellow", 4))
    px(img, 17, 23, col("yellow", 3))
    px(img, 18, 23, col("yellow", 2))
    px(img, 19, 23, col("yellow", 0))

    # Short brass central column (x=15..18, y=10..22) with turned center ring
    for y in range(10, 23):
        px(img, 15, y, col("yellow", 0))
        px(img, 16, y, col("yellow", 5 if y <= 14 else 4))
        px(img, 17, y, col("yellow", 3 if y <= 14 else 2))
        px(img, 18, y, col("yellow", 0))

    # Turned brass ring detail on short column (y=16..17)
    for y, s_l, s_m, s_r in ((16, 5, 4, 2), (17, 4, 3, 1)):
        px(img, 14, y, col("yellow", 0))
        px(img, 15, y, col("yellow", s_l))
        px(img, 16, y, col("yellow", s_m))
        px(img, 17, y, col("yellow", s_m - 1))
        px(img, 18, y, col("yellow", s_r))
        px(img, 19, y, col("yellow", 0))

    # Horizontal short brass beam (x=6..26, y=7..9)
    hline(img, 7, 25, 7, col("yellow", 0))
    hline(img, 7, 25, 9, col("yellow", 0))
    px(img, 6, 7, col("yellow", 0))
    px(img, 6, 8, col("yellow", 0))
    px(img, 26, 7, col("yellow", 0))
    px(img, 26, 8, col("yellow", 0))
    for x in range(7, 26):
        shade = 5 if x <= 12 else (4 if x <= 20 else 3)
        px(img, x, 8, col("yellow", shade))

    # Left & right beam terminal hook bosses (x=7 and x=25)
    px(img, 7, 7, col("yellow", 5))
    px(img, 7, 9, col("yellow", 3))
    px(img, 6, 9, col("yellow", 0))
    px(img, 8, 9, col("yellow", 0))

    px(img, 25, 7, col("yellow", 4))
    px(img, 25, 9, col("yellow", 2))
    px(img, 24, 9, col("yellow", 0))
    px(img, 26, 9, col("yellow", 0))

    # Fan-shaped brass fulcrum housing & balance indicator dial (x=13..20, y=2..9)
    fan_rows = [
        ".OOOOOO.",
        "O554432O",
        "O4WWNW2O",
        "O4cNNc2O",
        ".O4cN3O.",
        ".O4542O.",
        ".O4532O.",
        "..OOOO..",
    ]
    fan_map = {
        "O": col("yellow", 0),
        "2": col("yellow", 2),
        "3": col("yellow", 3),
        "4": col("yellow", 4),
        "5": col("yellow", 5),
        "W": col("cream", 6),
        "c": col("cream", 4),
        "N": col("yellow", 1),
    }
    stamp_grid(img, 13, 2, fan_rows, fan_map)

    # Suspension chains holding the wide shallow brass pan on the left (center x=7)
    for step, (cx_l, cx_r, cy) in enumerate(((6, 8, 10), (5, 9, 11), (4, 10, 12), (3, 11, 13))):
        px(img, cx_l, cy, col("yellow", 3 if step % 2 == 1 else 1))
        px(img, cx_r, cy, col("yellow", 2 if step % 2 == 1 else 1))
        px(img, 7, cy, col("yellow", 2 if step % 2 == 0 else 1))
    px(img, 2, 14, col("yellow", 0))
    px(img, 12, 14, col("yellow", 0))

    # Wide shallow brass pan in 3/4 top-down view (x=1..13, y=14..20)
    pan_rows = [
        "...OOOOOOO...",
        ".OO2233343OO.",
        "O22333445532O",
        "O33444455542O",
        "O45555554432O",
        ".O443332211O.",
        "...OOOOOOO...",
    ]
    brass_map = {
        "O": col("yellow", 0),
        "1": col("yellow", 1),
        "2": col("yellow", 2),
        "3": col("yellow", 3),
        "4": col("yellow", 4),
        "5": col("yellow", 5),
    }
    stamp_grid(img, 1, 14, pan_rows, brass_map)

    # Single large pear-shaped cast-iron counterweight with brass top eyelet (x=21..29, y=10..20)
    pear_rows = [
        "...gBg...",
        "...OBO...",
        "..O432O..",
        "..O542O..",
        ".O54321O.",
        "O4654321O",
        "O4654321O",
        "O3543211O",
        "O2432211O",
        ".O23211O.",
        "..OOOOO..",
    ]
    pear_map = {
        "g": col("yellow", 0),
        "B": col("yellow", 4),
        "O": col("steel", 0),
        "1": col("steel", 1),
        "2": col("steel", 2),
        "3": col("steel", 3),
        "4": col("steel", 4),
        "5": col("steel", 5),
        "6": col("steel", 6),
    }
    stamp_grid(img, 21, 10, pear_rows, pear_map)

    return img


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
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) not in locked palette"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-market-ribbon-melon-bundle", (32, 16), draw_melon_bundle()),
        ("fa-market-pretzel-bread-box", (32, 32), draw_pretzel_bread_box()),
        ("fa-market-pear-fan-scale", (32, 32), draw_pear_fan_scale()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()