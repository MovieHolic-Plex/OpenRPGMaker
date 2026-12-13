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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(rgba[0], rgba[1], rgba[2]) for cols in PAL.values() for rgba in cols}
TRANSPARENT = (0, 0, 0, 0)


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def draw_upended_stein(
    img: Image.Image,
    x0: int,
    y_top: int,
    y_bot: int,
    handle_side: str,
    hy_offset: int = 3,
    thumb_lug: bool = True,
) -> None:
    s = PAL["steel"]
    col_wall = [0, 3, 5, 5, 4, 4, 3, 2, 1, 0]
    col_band = [0, 4, 6, 6, 5, 4, 3, 2, 1, 0]
    col_crease = [0, 2, 4, 3, 3, 2, 2, 1, 1, 0]
    col_lip = [0, 4, 6, 5, 5, 4, 3, 2, 1, 0]

    # Cylindrical front face
    for y in range(y_top + 4, y_bot):
        for dx in range(10):
            put(img, x0 + dx, y, s[col_wall[dx]])

    # Two curved 3/4 decorative pewter hoop bands
    for yb in (y_top + 6, y_top + 9):
        for dx in range(1, 9):
            yy = yb + 1 if 2 <= dx <= 7 else yb
            put(img, x0 + dx, yy, s[col_band[dx]])
            if yy + 1 < y_bot - 1:
                put(img, x0 + dx, yy + 1, s[col_crease[dx]])

    # Heavy rolled drinking mouth rim resting at the bottom (tankard is upside down)
    for dx in range(10):
        put(img, x0 + dx, y_bot - 1, s[col_lip[dx]])
    put(img, x0 + 0, y_bot, s[0])
    put(img, x0 + 1, y_bot, s[0])
    put(img, x0 + 2, y_bot, s[5])
    put(img, x0 + 3, y_bot, s[5])
    put(img, x0 + 4, y_bot, s[4])
    put(img, x0 + 5, y_bot, s[4])
    put(img, x0 + 6, y_bot, s[3])
    put(img, x0 + 7, y_bot, s[2])
    put(img, x0 + 8, y_bot, s[0])
    put(img, x0 + 9, y_bot, s[0])
    for dx in range(2, 8):
        put(img, x0 + dx, y_bot + 1, s[0])

    # Flat round base on top (3/4 ellipse with raised foot-ring & recessed underside disk)
    for dx in range(2, 8):
        put(img, x0 + dx, y_top, s[0])

    row1 = [None, 0, 4, 5, 5, 4, 3, 3, 0, None]
    row2 = [0, 5, 2, 2, 3, 3, 3, 2, 3, 0]
    row3 = [0, 5, 3, 4, 4, 4, 3, 3, 2, 0]
    row4 = [0, 4, 5, 6, 6, 5, 4, 3, 2, 0]
    for dy, row in enumerate((row1, row2, row3, row4), start=1):
        for dx, idx in enumerate(row):
            if idx is not None:
                put(img, x0 + dx, y_top + dy, s[idx])

    # Subtle shadow crease directly under the top rim
    under_rim = [0, 3, 3, 4, 3, 3, 2, 2, 1, 0]
    for dx in range(10):
        put(img, x0 + dx, y_top + 5, s[under_rim[dx]])

    # Large square handle with clear square transparent cutout window
    hy = y_top + hy_offset
    if handle_side == "left":
        hx = x0 - 5
        hline(img, hx, hx + 4, hy, s[0])
        for i, idx in enumerate((0, 6, 5, 5, 4)):
            put(img, hx + i, hy + 1, s[idx])
        put(img, hx, hy + 2, s[0])
        put(img, hx + 1, hy + 2, s[5])
        hline(img, hx + 2, hx + 4, hy + 2, s[0])
        for ry in range(hy + 3, hy + 6):
            put(img, hx, ry, s[0])
            put(img, hx + 1, ry, s[5] if ry < hy + 5 else s[4])
            put(img, hx + 2, ry, s[0])
            put(img, hx + 3, ry, TRANSPARENT)
            put(img, hx + 4, ry, TRANSPARENT)
        put(img, hx, hy + 6, s[0])
        put(img, hx + 1, hy + 6, s[4])
        hline(img, hx + 2, hx + 4, hy + 6, s[0])
        for i, idx in enumerate((0, 4, 4, 3, 3)):
            put(img, hx + i, hy + 7, s[idx])
        hline(img, hx, hx + 4, hy + 8, s[0])
        if thumb_lug:
            put(img, hx + 1, hy + 9, s[0])
            put(img, hx + 2, hy + 9, s[4])
            put(img, hx + 3, hy + 9, s[0])
            put(img, hx + 2, hy + 10, s[0])
        else:
            put(img, hx + 1, hy + 9, s[0])
            put(img, hx + 2, hy + 9, s[4])
            put(img, hx + 3, hy + 9, s[0])
    elif handle_side == "right":
        hx = x0 + 10
        hline(img, hx, hx + 4, hy, s[0])
        for i, idx in enumerate((4, 5, 4, 3, 0)):
            put(img, hx + i, hy + 1, s[idx])
        hline(img, hx, hx + 2, hy + 2, s[0])
        put(img, hx + 3, hy + 2, s[3])
        put(img, hx + 4, hy + 2, s[0])
        for ry in range(hy + 3, hy + 6):
            put(img, hx, ry, TRANSPARENT)
            put(img, hx + 1, ry, TRANSPARENT)
            put(img, hx + 2, ry, s[0])
            put(img, hx + 3, ry, s[3] if ry < hy + 5 else s[2])
            put(img, hx + 4, ry, s[0])
        hline(img, hx, hx + 2, hy + 6, s[0])
        put(img, hx + 3, hy + 6, s[2])
        put(img, hx + 4, hy + 6, s[0])
        for i, idx in enumerate((3, 3, 2, 2, 0)):
            put(img, hx + i, hy + 7, s[idx])
        hline(img, hx, hx + 4, hy + 8, s[0])
        if thumb_lug:
            put(img, hx + 1, hy + 9, s[0])
            put(img, hx + 2, hy + 9, s[3])
            put(img, hx + 3, hy + 9, s[0])
            put(img, hx + 2, hy + 10, s[0])


def make_upended_steins_pyramid() -> Image.Image:
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    s = PAL["steel"]
    pv = PAL["pavement"]

    # Soft opaque ground contact shadow under the two lower steins
    hline(img, 6, 25, 29, pv[1])
    hline(img, 7, 24, 29, pv[0])
    hline(img, 7, 14, 30, pv[1])
    hline(img, 8, 13, 30, pv[0])
    hline(img, 17, 24, 30, pv[1])
    hline(img, 18, 23, 30, pv[0])
    put(img, 15, 30, pv[1])
    put(img, 16, 30, pv[1])

    # Bottom tier: two heavy pewter tankards with left and right handles
    draw_upended_stein(img, x0=6, y_top=15, y_bot=28, handle_side="left", hy_offset=3, thumb_lug=True)
    draw_upended_stein(img, x0=16, y_top=15, y_bot=28, handle_side="right", hy_offset=3, thumb_lug=True)

    # Contact shadow cast by the top tankard across the inner edges of the two lower bases
    for y in range(16, 20):
        for x in range(10, 22):
            cur = img.getpixel((x, y))
            if cur[3] == 255 and cur != s[0]:
                put(img, x, y, s[1] if 12 <= x <= 19 else s[2])

    # Top tier: centered heavy pewter tankard straddling both lower bases, handle alternating left
    # Wait: bottom-left is left, bottom-right is right, top projects left (clear separation at y=4..13)
    draw_upended_stein(img, x0=11, y_top=2, y_bot=15, handle_side="left", hy_offset=2, thumb_lug=False)

    return img


def make_onion_dome_pie() -> Image.Image:
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    dw = PAL["darkwood"]
    fw = PAL["floorwood"]
    orng = PAL["orange"]
    cr = PAL["cream"]
    pv = PAL["pavement"]

    # 1. Soft opaque contact shadow under the dark round wooden board
    for y in range(12, 16):
        for x in range(2, 30):
            d = ((x - 15.5) / 13.8) ** 2 + ((y - 11.4) / 4.1) ** 2
            if d <= 1.0:
                put(img, x, y, pv[0] if d < 0.82 else pv[1])

    # 2. Dark round wooden board in 3/4 view (top plane + 1px front rim thickness)
    def in_board_top(x: int, y: int) -> bool:
        return ((x - 15.5) / 14.2) ** 2 + ((y - 10.0) / 3.65) ** 2 <= 1.0

    def in_board_ext(x: int, y: int) -> bool:
        return in_board_top(x, y) or (((x - 15.5) / 14.2) ** 2 + ((y - 10.9) / 3.65) ** 2 <= 1.0)

    board_mask = {(x, y) for y in range(16) for x in range(32) if in_board_ext(x, y)}
    top_mask = {(x, y) for y in range(16) for x in range(32) if in_board_top(x, y)}

    for x, y in board_mask:
        is_edge = any((x + dx, y + dy) not in board_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put(img, x, y, dw[0])
        elif (x, y) not in top_mask or (x, y + 1) not in top_mask:
            # Front bevel/thickness of the round board
            put(img, x, y, dw[2] if x < 15 else dw[1])
        else:
            # Woodgrain top plane of the dark round board
            if x < 7:
                c = dw[5] if y in (9, 11) else dw[4]
            elif x < 16:
                c = dw[4] if (x + y) % 3 == 0 else dw[3]
            elif x < 24:
                c = dw[3] if y % 2 == 0 else dw[2]
            else:
                c = dw[2] if y < 10 else dw[1]
            # Grounding shadow under pie footprint (also visible near cut edges in missing wedge)
            if ((x - 15.0) / 11.4) ** 2 + ((y - 9.9) / 3.1) ** 2 <= 1.0:
                c = dw[1] if x >= 15 and y <= 10 else dw[2]
            put(img, x, y, c)

    # 3. Full onion-dome pie exterior silhouette before wedge removal
    pie_spans = {
        0: (15, 15),
        1: (14, 16),
        2: (13, 17),
        3: (11, 19),
        4: (8, 22),
        5: (6, 24),
        6: (5, 25),
        7: (4, 26),
        8: (4, 26),
        9: (4, 26),
        10: (5, 25),
        11: (7, 23),
        12: (10, 20),
    }

    def is_wedge_removed(x: int, y: int) -> bool:
        # Carves out one front-right wedge (exposing cut faces + dark wooden board floor below)
        if y <= 3 or x <= 11:
            return False
        if x == 12:
            return y >= 13
        if x == 13:
            return y >= 6
        if x in (14, 15, 16, 17):
            return y >= 4
        if x in (18, 19, 20, 21, 22):
            return y >= 5
        if x in (23, 24):
            return y >= 6
        if x >= 25:
            return y >= 10
        return False

    intact_pie = set()
    for y, (x1, x2) in pie_spans.items():
        for x in range(x1, x2 + 1):
            if not is_wedge_removed(x, y):
                intact_pie.add((x, y))

    # Draw intact exterior crust with top-left golden lighting, twisted ribs, and crimped wall
    for x, y in intact_pie:
        is_outer = any((x + dx, y + dy) not in intact_pie for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        # Keep interior boundary next to the cut face golden rather than dark-outlined except outer silhouette
        full_x1, full_x2 = pie_spans[y]
        on_true_silhouette = (
            x == full_x1
            or x == full_x2
            or (x, y - 1) not in intact_pie
            or (y == 12)
            or (x <= 12 and (x, y + 1) not in intact_pie)
            or (x >= 25 and (x, y + 1) not in intact_pie and y >= 9)
        )
        if is_outer and on_true_silhouette:
            put(img, x, y, fw[0])
            continue

        # Base dome & front-left crimped wall shading
        if y <= 3:
            # Onion tip finial
            if x <= 14:
                c = fw[5]
            elif x == 15:
                c = orng[5] if y == 1 else fw[4]
            else:
                c = fw[2]
        elif y >= 9 and x <= 12:
            # Front-left vertical crimped pie crust wall
            c = fw[3] if x % 2 == 0 else fw[2]
            if x <= 7 and y == 9:
                c = fw[4]
        else:
            # Plump top dome shading
            if x < 10:
                c = fw[5] if y <= 7 else fw[4]
            elif x < 15:
                c = fw[4] if y <= 7 else fw[3]
            elif x < 20:
                c = fw[3]
            else:
                c = fw[2] if x < 23 else fw[1]

        put(img, x, y, c)

    # Helical twisted pastry ridges sweeping up the dome into the onion tip
    twist_highlights = [(15, 1), (14, 2), (13, 3), (11, 4), (9, 5), (7, 6), (6, 7), (12, 5), (10, 6), (8, 7), (8, 8)]
    twist_grooves = [(15, 2), (14, 3), (12, 4), (10, 5), (8, 6), (7, 7), (17, 3), (19, 4), (21, 5), (23, 5)]
    for tx, ty in twist_highlights:
        if (tx, ty) in intact_pie and img.getpixel((tx, ty)) != fw[0]:
            put(img, tx, ty, orng[5] if ty <= 3 or tx <= 8 else fw[5])
    for tx, ty in twist_grooves:
        if (tx, ty) in intact_pie and img.getpixel((tx, ty)) != fw[0]:
            put(img, tx, ty, fw[2] if tx < 16 else fw[1])

    # 4. Exposed interior cross-section of the missing front-right wedge showing bands of pale onion
    # Left cut crust border at x=12
    for y in range(7, 12):
        put(img, 12, y, fw[4] if y <= 8 else fw[3])
    put(img, 12, 12, fw[0])

    # Left inner cut face (x=13..14), center inner crease (x=15), and broad back-right cut face (x=16..24)
    cut_cols = {
        13: (6, 11),
        14: (4, 10),
        15: (4, 10),
        16: (4, 10),
        17: (4, 10),
        18: (5, 10),
        19: (5, 10),
        20: (5, 10),
        21: (5, 10),
        22: (5, 10),
        23: (6, 10),
        24: (6, 9),
    }
    for x, (yt, yb) in cut_cols.items():
        # Top baked pastry crust roof of the cut
        if x == 15:
            put(img, x, yt, fw[3])
        elif x <= 20:
            put(img, x, yt, fw[5] if x != 13 else fw[4])
        else:
            put(img, x, yt, fw[4] if x < 23 else fw[3])

        # Interior alternating bands of pale onion (y = 5, 7, 9 pale bands; y = 6, 8 savory seams)
        for y in range(yt + 1, yb):
            is_pale_band = (y % 2 == 1)
            if x == 15:
                # 3D interior corner crease
                put(img, x, y, cr[4] if is_pale_band else cr[1])
            elif x in (13, 14):
                # Left cut wall
                put(img, x, y, (cr[5] if y < 9 else cr[4]) if is_pale_band else cr[2])
            else:
                # Broad front-facing back-right cut wall
                if is_pale_band:
                    if y == 5:
                        c = cr[6] if x <= 20 else cr[5]
                    elif y == 7:
                        c = cr[6] if x <= 21 else cr[5]
                    else:
                        c = cr[5] if x <= 20 else cr[4]
                else:
                    c = cr[2] if x <= 20 else cr[1]
                put(img, x, y, c)

        # Bottom baked pastry crust resting on the dark wooden board
        put(img, x, yb, fw[0] if x >= 15 else fw[1])
        if x == 13:
            put(img, 13, 12, fw[0])

    # Right outer cut crust wall edge at x=25
    put(img, 25, 7, fw[3])
    put(img, 25, 8, fw[2])
    put(img, 25, 9, fw[0])

    # Tiny pastry crumbs on the exposed dark wooden board inside the missing wedge
    put(img, 18, 11, fw[4])
    put(img, 21, 12, fw[3])

    return img


def make_mustard_pump_crock() -> Image.Image:
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    yl = PAL["yellow"]
    orng = PAL["orange"]
    wd = PAL["wood"]
    dw = PAL["darkwood"]
    pv = PAL["pavement"]

    # 1. Soft opaque ground contact shadow under the wide crock
    hline(img, 7, 24, 29, pv[1])
    hline(img, 9, 22, 29, pv[0])
    hline(img, 8, 23, 30, pv[1])
    hline(img, 10, 21, 30, pv[0])

    # 2. Wide glazed yellow stoneware crock belly & side lug ears
    belly_spans = {
        14: (5, 26),
        15: (4, 27),
        16: (3, 28),
        17: (2, 29),
        18: (2, 29),
        19: (2, 29),
        20: (3, 28),
        21: (3, 28),
        22: (3, 28),
        23: (3, 28),
        24: (4, 27),
        25: (4, 27),
        26: (5, 26),
        27: (6, 25),
        28: (8, 23),
        29: (11, 20),
    }
    belly_mask = {(x, y) for y, (x1, x2) in belly_spans.items() for x in range(x1, x2 + 1)}

    for x, y in belly_mask:
        is_edge = any((x + dx, y + dy) not in belly_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge and y >= 16:
            put(img, x, y, yl[0])
            continue

        # Side stoneware lug ears
        if x == 3 and 17 <= y <= 19:
            put(img, x, y, yl[5] if y == 18 else yl[4])
            continue
        if x == 28 and 17 <= y <= 19:
            put(img, x, y, yl[1] if y == 19 else yl[2])
            continue

        u = (x - 15.5) / 12.5
        v = (y - 16.0) / 13.0
        if u < -0.78:
            idx = 3
        elif -0.68 <= u <= -0.42 and 0.12 <= v <= 0.65:
            idx = 5
        elif u <= -0.12 and v < 0.78:
            idx = 4
        elif u <= 0.34 and v < 0.84:
            idx = 3
        elif u <= 0.68 and v < 0.92:
            idx = 2
        else:
            idx = 1

        # Decorative wheel-thrown horizontal stoneware groove around lower belly
        groove_y = 22 if (x <= 7 or x >= 24) else (23 if (x <= 11 or x >= 20) else 24)
        if y == groove_y:
            idx = max(1, idx - 1)
        elif y == groove_y + 1 and x < 22:
            idx = min(5, idx + 1)

        put(img, x, y, yl[idx])

    # Overhang shadow directly beneath the thick rolled front rim
    for x in range(5, 27):
        sy = 17 if (x <= 7 or x >= 24) else 18
        if (x, sy) in belly_mask and img.getpixel((x, sy)) != yl[0]:
            put(img, x, sy, yl[2] if x < 16 else yl[1])

    # 3. Wide open rolled ceramic rim & rich mustard pool inside (3/4 top plane)
    def in_outer_rim(x: int, y: int) -> bool:
        return ((x - 15.5) / 11.9) ** 2 + ((y - 13.1) / 4.1) ** 2 <= 1.0

    def in_inner_mouth(x: int, y: int) -> bool:
        return ((x - 15.5) / 9.3) ** 2 + ((y - 13.3) / 2.65) ** 2 <= 1.0

    outer_rim_mask = {(x, y) for y in range(8, 19) for x in range(3, 29) if in_outer_rim(x, y)}
    inner_mouth_mask = {(x, y) for y in range(9, 18) for x in range(5, 27) if in_inner_mouth(x, y)}

    for x, y in outer_rim_mask:
        if (x, y) in inner_mouth_mask:
            continue
        on_outer = any((x + dx, y + dy) not in outer_rim_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        on_inner = any((x + dx, y + dy) in inner_mouth_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if on_outer and y <= 14:
            put(img, x, y, yl[0])
        elif on_outer and y >= 15:
            put(img, x, y, yl[0] if (x <= 5 or x >= 26 or y == 17) else yl[1])
        elif on_inner and y <= 12:
            put(img, x, y, yl[1])
        else:
            if x < 12 and y <= 14:
                put(img, x, y, yl[5])
            elif x < 19:
                put(img, x, y, yl[4])
            elif x < 24:
                put(img, x, y, yl[3])
            else:
                put(img, x, y, yl[2])

    # Mustard pool inside the open rim (recessed 1px below rear inner ceramic wall)
    for x, y in inner_mouth_mask:
        if (x, y - 1) not in inner_mouth_mask:
            # Visible upper inner ceramic wall before the mustard surface
            put(img, x, y, yl[2] if x < 16 else yl[1])
        else:
            # Thick tangy mustard surface with swirled ripple under the spout
            dist_spout = math.hypot((x - 10.5), (y - 14.2) * 1.6)
            if 1.3 <= dist_spout <= 2.4:
                c = yl[5] if x <= 11 else yl[4]
            elif dist_spout < 1.3:
                c = orng[4]
            elif x >= 20 or y <= 12:
                c = orng[3]
            elif (x + y) % 4 == 0:
                c = yl[4]
            else:
                c = orng[4] if x < 15 else yl[3]
            put(img, x, y, c)

    # 4. Thick wooden pump mounted at the rear of the open rim (x=14..21)
    barrel_cols = [0, 4, 6, 5, 4, 3, 2, 0]
    collar_cols = [0, 5, 6, 6, 5, 3, 2, 0]
    under_cap_cols = [0, 3, 4, 4, 3, 2, 1, 0]

    for y in range(7, 13):
        row_cols = collar_cols if y == 10 else (under_cap_cols if y == 7 else barrel_cols)
        for dx, idx in enumerate(row_cols):
            put(img, 14 + dx, y, wd[idx])

    # Curved base of pump cylinder seated in the rear of the open rim / mustard
    put(img, 14, 12, wd[0])
    put(img, 21, 12, wd[0])
    for dx, idx in enumerate((0, 4, 5, 4, 3, 2)):
        put(img, 15 + dx, 13, wd[idx] if dx not in (0, 5) else orng[2])
    hline(img, 16, 19, 13, wd[0])

    # Top 3/4 flat plane of wooden pump barrel collar (y=5..6)
    hline(img, 15, 20, 5, wd[0])
    for dx, idx in enumerate((0, 5, 6, 6, 5, 4, 3, 0)):
        put(img, 14 + dx, 6, wd[idx])

    # Plunger shaft (x=16..19, y=4..5) & wide wooden T-knob cap (x=13..22, y=1..3)
    for y in (4, 5):
        put(img, 16, y, wd[0])
        put(img, 17, y, wd[5])
        put(img, 18, y, wd[3])
        put(img, 19, y, wd[0])

    hline(img, 14, 21, 1, wd[0])
    for dx, idx in enumerate((0, 5, 6, 6, 5, 5, 4, 3, 2, 0)):
        put(img, 13 + dx, 2, wd[idx])
    for dx, idx in enumerate((0, 3, 4, 4, 3, 3, 2, 2, 1, 0)):
        put(img, 13 + dx, 3, wd[idx])
    put(img, 14, 4, wd[0])
    put(img, 15, 4, wd[0])
    put(img, 20, 4, wd[0])
    put(img, 21, 4, wd[0])

    # Bent wooden spout projecting from pump barrel and bending down over the mustard (x=9..14, y=7..13)
    hline(img, 10, 14, 7, wd[0])
    put(img, 9, 8, wd[0])
    for dx, idx in enumerate((6, 6, 5, 5, 5)):
        put(img, 10 + dx, 8, wd[idx])
    put(img, 9, 9, wd[0])
    for dx, idx in enumerate((5, 4, 3, 3, 4)):
        put(img, 10 + dx, 9, wd[idx])
    # Downward 90-degree elbow & vertical nozzle hovering over the mustard
    put(img, 9, 10, wd[0])
    put(img, 10, 10, wd[5])
    put(img, 11, 10, wd[3])
    hline(img, 12, 14, 10, wd[0])

    put(img, 9, 11, wd[0])
    put(img, 10, 11, wd[5])
    put(img, 11, 11, wd[3])
    put(img, 12, 11, wd[0])

    put(img, 9, 12, wd[0])
    put(img, 10, 12, wd[4])
    put(img, 11, 12, wd[2])
    put(img, 12, 12, wd[0])

    hline(img, 9, 12, 13, wd[0])

    # 5. Dark drip spilling over the front lip and running down the yellow front face
    drip_pixels = [
        (13, 16, dw[1]), (14, 16, dw[2]), (15, 16, dw[0]),
        (12, 17, dw[0]), (13, 17, dw[3]), (14, 17, dw[2]), (15, 17, dw[1]), (16, 17, dw[0]),
        (13, 18, dw[0]), (14, 18, dw[2]), (15, 18, dw[1]), (16, 18, dw[2]), (17, 18, dw[0]),
        (13, 19, dw[0]), (14, 19, dw[2]), (15, 19, dw[0]), (16, 19, dw[0]),
        (13, 20, dw[0]), (14, 20, dw[3]), (15, 20, dw[0]),
        (13, 21, dw[0]), (14, 21, dw[2]), (15, 21, dw[0]),
        (12, 22, dw[0]), (13, 22, dw[3]), (14, 22, dw[2]), (15, 22, dw[0]),
        (12, 23, dw[0]), (13, 23, dw[5]), (14, 23, dw[2]), (15, 23, dw[0]),
        (12, 24, dw[0]), (13, 24, dw[2]), (14, 24, dw[1]), (15, 24, dw[0]),
        (13, 25, dw[0]), (14, 25, dw[0]),
    ]
    for dx, dy, col in drip_pixels:
        put(img, dx, dy, col)

    # Subtle ochre drop-shadow next to the dark droplet on the yellow glaze
    put(img, 16, 23, yl[2])
    put(img, 16, 24, yl[1])
    put(img, 14, 26, yl[2])

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-upended-steins-pyramid", (32, 32), make_upended_steins_pyramid()),
        ("fa-onion-dome-pie", (32, 16), make_onion_dome_pie()),
        ("fa-mustard-pump-crock", (32, 32), make_mustard_pump_crock()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()