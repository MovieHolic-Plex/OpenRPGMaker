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


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def pset(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        pset(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        pset(img, x, y, color)


def fill_rect(
    img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]
) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_upside_down_tankard(
    img: Image.Image, x0: int, y0: int, handle_side: str
) -> None:
    c = PAL["orange"]
    # Square handle projecting 4px from side, 8px tall (dy=3..10) with 2x2 hollow interior
    if handle_side == "left":
        hx = x0 - 4
        rows = [
            [0, 0, 0, 0],
            [0, 5, 5, 4],
            [0, 4, 0, 0],
            [0, 4, -1, -1],
            [0, 3, -1, -1],
            [0, 3, 0, 0],
            [0, 2, 3, 2],
            [0, 0, 0, 0],
        ]
        for r_idx, row in enumerate(rows):
            for c_idx, shade in enumerate(row):
                if shade >= 0:
                    pset(img, hx + c_idx, y0 + 3 + r_idx, c[shade])
    else:
        hx = x0 + 10
        rows = [
            [0, 0, 0, 0],
            [4, 4, 3, 0],
            [0, 0, 3, 0],
            [-1, -1, 3, 0],
            [-1, -1, 2, 0],
            [0, 0, 2, 0],
            [2, 2, 1, 0],
            [0, 0, 0, 0],
        ]
        for r_idx, row in enumerate(rows):
            for c_idx, shade in enumerate(row):
                if shade >= 0:
                    pset(img, hx + c_idx, y0 + 3 + r_idx, c[shade])

    # Broad 10x12 upside-down copper tankard body; dy=0..4 is flat recessed bottom facing up
    mug_rows = [
        [-1, -1, 0, 0, 0, 0, 0, 0, -1, -1],
        [-1, 0, 5, 5, 5, 4, 4, 3, 0, -1],
        [0, 5, 2, 3, 3, 3, 4, 4, 3, 0],
        [0, 4, 3, 4, 4, 4, 4, 3, 2, 0],
        [0, 3, 5, 5, 5, 4, 3, 2, 1, 0],
        [0, 3, 4, 3, 3, 2, 2, 1, 1, 0],
        [0, 3, 5, 4, 3, 3, 2, 2, 1, 0],
        [0, 2, 3, 2, 2, 1, 1, 1, 0, 0],
        [0, 4, 5, 4, 3, 3, 2, 2, 1, 0],
        [0, 3, 5, 4, 3, 3, 2, 2, 1, 0],
        [0, 4, 5, 5, 4, 3, 2, 2, 1, 0],
        [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    ]
    for dy, row in enumerate(mug_rows):
        for dx, shade in enumerate(row):
            if shade >= 0:
                pset(img, x0 + dx, y0 + dy, c[shade])


def make_mug_stand() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    st = PAL["steel"]
    kr = PAL["kuro"]
    ink = PAL["ink"]

    # Opaque soft contact shadow
    hline(img, 2, 29, 29, ink[1])
    hline(img, 4, 27, 29, ink[0])
    hline(img, 3, 28, 30, ink[1])
    hline(img, 5, 7, 30, ink[0])
    hline(img, 13, 18, 30, ink[0])
    hline(img, 24, 26, 30, ink[0])

    # Upper iron rack step (x=4..27, y=8..18)
    fill_rect(img, 4, 8, 27, 18, st[0])
    # Top plane of upper step (y=9..12)
    fill_rect(img, 5, 9, 16, 12, st[4])
    fill_rect(img, 17, 9, 26, 12, st[3])
    hline(img, 5, 16, 9, st[5])
    # Drain slots on visible outer wings of upper shelf
    for sx in (6, 8, 23, 25):
        vline(img, sx, 10, 11, kr[0])
    # Front bevel & riveted riser of upper step (y=13..18)
    hline(img, 5, 16, 13, st[5])
    hline(img, 17, 26, 13, st[4])
    fill_rect(img, 5, 14, 16, 17, st[2])
    fill_rect(img, 17, 14, 26, 17, st[1])
    hline(img, 5, 26, 18, kr[1])
    for rx in (6, 15, 16, 25):
        pset(img, rx, 15, st[4])

    # Stepped side cheek-plates connecting upper step to lower step
    fill_rect(img, 3, 13, 4, 19, st[0])
    vline(img, 4, 14, 18, st[3])
    fill_rect(img, 27, 13, 28, 19, st[0])
    vline(img, 27, 14, 18, st[1])

    # Lower iron rack step: top slotted drip grate (x=2..29, y=18..24) + front beam (y=24..27)
    fill_rect(img, 2, 18, 29, 27, st[0])
    fill_rect(img, 3, 19, 16, 23, st[4])
    fill_rect(img, 17, 19, 28, 23, st[3])
    hline(img, 3, 15, 19, st[5])
    # Drain slots on lower shelf grate (visible in center gap and edges)
    for sx in (4, 15, 16, 27):
        vline(img, sx, 20, 22, kr[0])
    # Shadow footprints under mugs on shelves
    hline(img, 11, 20, 12, st[1])
    hline(img, 5, 14, 23, st[1])
    hline(img, 17, 26, 23, st[1])

    # Lower front forged beam (y=24..27)
    hline(img, 3, 16, 24, st[5])
    hline(img, 17, 28, 24, st[4])
    fill_rect(img, 3, 25, 12, 26, st[3])
    fill_rect(img, 13, 25, 21, 26, st[2])
    fill_rect(img, 22, 25, 28, 26, st[1])
    # Central dwarven plaque & forged rivets
    fill_rect(img, 13, 25, 18, 26, st[1])
    hline(img, 14, 17, 25, st[4])
    hline(img, 14, 17, 26, st[2])
    for rx in (4, 9, 22, 27):
        pset(img, rx, 25, st[5] if rx < 16 else st[4])

    # Three heavy forged iron feet (y=28..29)
    for fx, fcol in ((3, st[3]), (14, st[2]), (25, st[1])):
        fill_rect(img, fx, 28, fx + 3, 29, st[0])
        pset(img, fx + 1, 28, fcol)
        pset(img, fx + 2, 28, st[2] if fx == 3 else st[1])

    # Upper-center copper tankard (flat bottom facing up, handle right)
    draw_upside_down_tankard(img, 11, 1, "right")
    # Front-left copper tankard (handle left) & Front-right copper tankard (handle right)
    draw_upside_down_tankard(img, 5, 12, "left")
    draw_upside_down_tankard(img, 17, 12, "right")

    return img


def make_rolling_pin(rng: random.Random) -> Image.Image:
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    gr = PAL["concrete"]
    wd = PAL["wood"]
    st = PAL["steel"]
    ink = PAL["ink"]

    # Opaque ground contact shadow under forks, cylinder overhang, and handles
    hline(img, 3, 7, 14, ink[1])
    hline(img, 40, 44, 14, ink[1])
    hline(img, 10, 37, 13, ink[1])
    hline(img, 12, 35, 13, ink[0])
    hline(img, 10, 37, 14, ink[1])
    hline(img, 11, 18, 15, ink[0])
    pset(img, 10, 15, ink[1])
    pset(img, 19, 15, ink[1])
    hline(img, 29, 36, 15, ink[0])
    pset(img, 28, 15, ink[1])
    pset(img, 37, 15, ink[1])

    # Back prongs of the two low iron forks peeking behind the cylinder top (offset left for 3/4 depth)
    for bx in (12, 30):
        hline(img, bx, bx + 3, 0, st[0])
        pset(img, bx, 1, st[0])
        pset(img, bx + 1, 1, st[5])
        pset(img, bx + 2, 1, st[3])
        pset(img, bx + 3, 1, st[0])

    # Short square oak handles (y=4..9): flat lit top plane (y=5..6) + flat shaded front face (y=7..8)
    # Left square oak handle (x=2..7) + iron axle collar (x=8)
    fill_rect(img, 2, 4, 8, 9, wd[0])
    # 1px square end-face on left (x=3)
    pset(img, 3, 5, wd[5])
    pset(img, 3, 6, wd[4])
    pset(img, 3, 7, wd[3])
    pset(img, 3, 8, wd[2])
    # Top plane & front face of left square handle (x=4..7)
    hline(img, 4, 7, 5, wd[6])
    pset(img, 6, 5, wd[5])
    hline(img, 4, 7, 6, wd[5])
    pset(img, 4, 6, wd[6])
    hline(img, 4, 7, 7, wd[3])
    pset(img, 5, 7, wd[4])
    hline(img, 4, 7, 8, wd[2])
    # Left iron collar (x=8)
    vline(img, 8, 4, 9, st[0])
    pset(img, 8, 5, st[5])
    pset(img, 8, 6, st[4])
    pset(img, 8, 7, st[2])
    pset(img, 8, 8, st[1])

    # Right iron collar (x=39) + Right square oak handle (x=40..45)
    fill_rect(img, 39, 4, 45, 9, wd[0])
    vline(img, 39, 4, 9, st[0])
    pset(img, 39, 5, st[4])
    pset(img, 39, 6, st[3])
    pset(img, 39, 7, st[2])
    pset(img, 39, 8, st[1])
    hline(img, 40, 43, 5, wd[6])
    pset(img, 42, 5, wd[5])
    hline(img, 40, 43, 6, wd[5])
    hline(img, 40, 43, 7, wd[3])
    pset(img, 41, 7, wd[4])
    hline(img, 40, 43, 8, wd[2])
    # Right end bevel (x=44)
    pset(img, 44, 5, wd[4])
    pset(img, 44, 6, wd[3])
    pset(img, 44, 7, wd[2])
    pset(img, 44, 8, wd[1])

    # Broad pale granite cylinder (x=9..38, y=1..12)
    hline(img, 10, 37, 1, gr[0])
    hline(img, 10, 37, 12, gr[0])
    vline(img, 9, 2, 11, gr[0])
    vline(img, 38, 2, 11, gr[0])
    pset(img, 10, 2, gr[0])
    pset(img, 10, 11, gr[0])
    pset(img, 37, 2, gr[0])
    pset(img, 37, 11, gr[0])

    row_shades = {
        2: 5,
        3: 6,
        4: 6,
        5: 5,
        6: 4,
        7: 4,
        8: 3,
        9: 2,
        10: 1,
        11: 2,
    }
    for y, base_s in row_shades.items():
        x_start = 11 if y in (2, 11) else 10
        x_end = 36 if y in (2, 11) else 37
        for x in range(x_start, x_end + 1):
            s = base_s
            # Subtle right-end light falloff
            if x >= 35 and s > 1:
                s -= 1
            # Left 3/4 end-bevel highlight & contour
            if x == 10 and 3 <= y <= 9:
                s = max(1, s - 1)
            elif x == 11 and 3 <= y <= 7:
                s = min(6, s + 1)
            pset(img, x, y, gr[s])

    # Deterministic granite mineral speckles across the broad pale cylinder
    for y in range(2, 11):
        for x in range(12, 36):
            r = rng.random()
            cur = row_shades[y] - (1 if x >= 35 and row_shades[y] > 1 else 0)
            if r < 0.14:
                s = max(1, cur - 1)
                pset(img, x, y, gr[s])
            elif r > 0.89 and cur < 6:
                s = min(6, cur + 1)
                pset(img, x, y, gr[s])

    # Cast shadow on stone cylinder beside front fork prongs
    for sy in range(8, 12):
        pset(img, 18, sy, gr[1])
        pset(img, 36, sy, gr[1])

    # Front prongs and low splayed bases of the two iron forks
    for fx, is_right in ((11, False), (29, True)):
        px_prong = fx + 3  # 14 and 32
        # Rounded/beveled top tip of front prong (y=7..8)
        hline(img, px_prong + 1, px_prong + 2, 7, st[0])
        pset(img, px_prong, 8, st[0])
        pset(img, px_prong + 1, 8, st[5] if not is_right else st[4])
        pset(img, px_prong + 2, 8, st[4] if not is_right else st[3])
        pset(img, px_prong + 3, 8, st[0])
        # Prong stem (y=9..11)
        for py in range(9, 12):
            pset(img, px_prong, py, st[0])
            pset(img, px_prong + 1, py, st[4] if not is_right else st[3])
            pset(img, px_prong + 2, py, st[2])
            pset(img, px_prong + 3, py, st[0])
        # Rivet on prong
        pset(img, px_prong + 1, 10, st[5])

        # Low splayed iron base foot (x=fx..fx+7, y=12..14)
        pset(img, fx, 12, st[0])
        hline(img, fx + 1, fx + 3, 12, st[4])
        hline(img, fx + 4, fx + 6, 12, st[3] if not is_right else st[2])
        pset(img, fx + 7, 12, st[0])

        pset(img, fx, 13, st[0])
        hline(img, fx + 1, fx + 3, 13, st[3] if not is_right else st[2])
        hline(img, fx + 4, fx + 6, 13, st[1])
        pset(img, fx + 7, 13, st[0])

        hline(img, fx, fx + 7, 14, st[0])

    return img


def draw_golden_pie(img: Image.Image, x0: int, y0: int, variant: int) -> None:
    yl = PAL["yellow"]
    og = PAL["orange"]
    ib = PAL["ibushi"]
    st = PAL["steel"]

    # 10x8 golden domed pie sitting in a flanged tin dish
    pie_rows = [
        [-1, -1, 0, 0, 0, 0, 0, 0, -1, -1],
        [-1, 0, 5, 5, 4, 4, 3, 2, 0, -1],
        [-1, 0, 5, 4, 4, 3, 3, 2, 0, -1],
        [-1, 0, 4, 4, 3, 3, 2, 1, 0, -1],
        [0, 5, 3, 5, 3, 4, 2, 3, 1, 0],
        [0, 2, 2, 1, 1, 1, 0, 0, 0, 0],
    ]
    for dy, row in enumerate(pie_rows):
        for dx, shade in enumerate(row):
            if shade >= 0:
                pset(img, x0 + dx, y0 + dy, yl[shade])

    # Baked steam-vent slits on golden dome
    if variant == 0:
        pset(img, x0 + 3, y0 + 2, og[1])
        pset(img, x0 + 6, y0 + 2, og[1])
        pset(img, x0 + 4, y0 + 1, yl[5])
    else:
        pset(img, x0 + 4, y0 + 2, og[1])
        pset(img, x0 + 5, y0 + 2, og[1])
        pset(img, x0 + 3, y0 + 3, og[2])
        pset(img, x0 + 6, y0 + 3, yl[1])

    # Tapered metal pie tin dish (dy=6..7)
    tin_row = [-1, st[0], ib[6], ib[5], ib[4], ib[4], ib[2], ib[2], st[0], -1]
    for dx, col in enumerate(tin_row):
        if col != -1:
            pset(img, x0 + dx, y0 + 6, col)
    hline(img, x0 + 2, x0 + 7, y0 + 7, st[0])


def make_pie_safe() -> Image.Image:
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    st = PAL["steel"]
    kr = PAL["kuro"]
    ink = PAL["ink"]

    # Hexagonal opaque floor contact shadow (y=42..46)
    hline(img, 5, 26, 42, ink[1])
    hline(img, 4, 27, 43, ink[1])
    hline(img, 6, 25, 43, ink[0])
    hline(img, 5, 26, 44, ink[1])
    hline(img, 7, 24, 44, ink[0])
    hline(img, 7, 24, 45, ink[1])
    hline(img, 9, 22, 45, ink[0])
    hline(img, 8, 23, 46, ink[1])

    # Hexagonal cabinet body: 3 visible faces (left angled x=4..7, center open x=8..23, right angled x=24..27)
    # Outer left hexagonal leg (x=4..6, y=40..43) & outer right leg (x=25..27, y=40..43)
    fill_rect(img, 4, 39, 6, 43, st[0])
    vline(img, 5, 40, 42, st[3])
    fill_rect(img, 25, 39, 27, 43, st[0])
    vline(img, 26, 40, 42, st[1])

    # Left angled perforated iron facet (x=4..7), sloping down-right to y=40..42
    vline(img, 4, 13, 40, st[0])
    col_bottoms_left = {5: 39, 6: 40, 7: 41}
    for x, yb in col_bottoms_left.items():
        sh = st[3] if x < 7 else st[4]
        vline(img, x, 13, yb, sh)
        # Overhang shadow under mushroom brim
        vline(img, x, 13, 15, st[1])
        # Mid horizontal rib & bottom diagonal apron trim
        pset(img, x, 27 + (x - 5) // 2, st[4])
        pset(img, x, 28 + (x - 5) // 2, st[1])
        pset(img, x, yb - 1, st[2])
        pset(img, x, yb + 1, st[0])

    # Staggered pie-safe ventilation holes on left angled wall
    for hy in (18, 21, 24, 31, 34, 37):
        pset(img, 5, hy, kr[0])
        pset(img, 7, hy + 1, kr[0])

    # Right angled perforated iron facet (x=24..27), sloping up-right
    vline(img, 27, 13, 40, st[0])
    col_bottoms_right = {24: 41, 25: 40, 26: 39}
    for x, yb in col_bottoms_right.items():
        sh = st[2] if x == 24 else st[1]
        vline(img, x, 13, yb, sh)
        vline(img, x, 13, 16, kr[1])
        pset(img, x, 27 + (26 - x) // 2, st[2])
        pset(img, x, 28 + (26 - x) // 2, st[0])
        pset(img, x, yb - 1, st[1])
        pset(img, x, yb + 1, st[0])

    for hy in (18, 21, 24, 31, 34, 37):
        pset(img, 26, hy, kr[0])
        pset(img, 24, hy + 1, kr[0])

    # Front-left vertical corner post & leg (x=8..9, leg x=8..10 down to y=45)
    fill_rect(img, 8, 41, 10, 45, st[0])
    vline(img, 8, 15, 44, st[4])
    vline(img, 8, 18, 35, st[5])
    vline(img, 9, 15, 44, st[3])
    vline(img, 8, 15, 16, st[2])
    vline(img, 9, 15, 16, st[1])
    for ry in (19, 28, 41):
        pset(img, 8, ry, st[6])

    # Front-right vertical corner post & leg (x=22..23, leg x=21..23 down to y=45)
    fill_rect(img, 21, 41, 23, 45, st[0])
    vline(img, 22, 15, 44, st[3])
    vline(img, 23, 15, 44, st[2])
    vline(img, 22, 15, 17, st[1])
    vline(img, 23, 15, 17, st[1])
    for ry in (19, 28, 41):
        pset(img, 23, ry, st[4])

    # Open front cabinet interior cavity (x=10..21, y=15..39)
    fill_rect(img, 10, 15, 21, 39, kr[1])
    # Deep shadow corners inside hexagonal cavity
    vline(img, 10, 15, 39, kr[0])
    vline(img, 11, 15, 39, kr[0])
    vline(img, 20, 15, 39, kr[0])
    vline(img, 21, 15, 39, kr[0])
    fill_rect(img, 10, 15, 21, 17, kr[0])
    fill_rect(img, 10, 29, 21, 30, kr[0])

    # Upper open iron shelf (x=10..21, y=25..28)
    hline(img, 10, 21, 25, st[2])
    hline(img, 10, 21, 26, st[3])
    hline(img, 10, 15, 27, st[5])
    hline(img, 16, 21, 27, st[3])
    hline(img, 10, 21, 28, st[0])

    # Lower open iron shelf & riveted bottom front apron (x=10..21, y=37..42)
    hline(img, 10, 21, 37, st[2])
    hline(img, 10, 21, 38, st[3])
    hline(img, 9, 15, 39, st[5])
    hline(img, 16, 22, 39, st[3])
    hline(img, 9, 15, 40, st[3])
    hline(img, 16, 22, 40, st[2])
    hline(img, 9, 15, 41, st[2])
    hline(img, 16, 22, 41, st[1])
    pset(img, 11, 40, st[5])
    pset(img, 20, 40, st[4])
    hline(img, 10, 21, 42, st[0])

    # Two golden domed pies resting on the two open front shelves
    draw_golden_pie(img, 11, 19, variant=0)
    draw_golden_pie(img, 11, 31, variant=1)

    # Broad mushroom-shaped forged iron lid (y=1..15, overhanging out to x=1..30)
    cap_spans = {
        3: (10, 21),
        4: (7, 24),
        5: (5, 26),
        6: (4, 27),
        7: (3, 28),
        8: (2, 29),
        9: (2, 29),
        10: (1, 30),
        11: (1, 30),
        12: (1, 30),
        13: (2, 29),
        14: (5, 26),
        15: (8, 23),
    }

    for y, (xl, xr) in cap_spans.items():
        for x in range(xl, xr + 1):
            is_edge = (
                x == xl
                or x == xr
                or y == 3
                or y == 15
                or (y - 1 in cap_spans and (x < cap_spans[y - 1][0] or x > cap_spans[y - 1][1]))
                or (y + 1 in cap_spans and (x < cap_spans[y + 1][0] or x > cap_spans[y + 1][1]))
            )
            if is_edge:
                pset(img, x, y, st[0])
            else:
                # Smooth 3D dome shading with top-left light source
                dx = (x - 11.2) * 0.56
                dy = (y - 6.3) * 0.92
                dist = math.hypot(dx, dy)
                if dist < 2.2:
                    sh = 6
                elif dist < 4.2:
                    sh = 5
                elif dist < 6.6:
                    sh = 4
                elif dist < 9.0:
                    sh = 3
                elif dist < 11.4:
                    sh = 2
                else:
                    sh = 1
                # Tucked-under mushroom brim rim shadow along the lower margin
                if y == 14 or (y == 13 and (x <= 5 or x >= 26)):
                    sh = max(1, sh - 1)
                pset(img, x, y, st[sh])

    # Subtle forged hexagonal ribs radiating down the mushroom dome
    for ry, lx, rx in ((6, 12, 19), (8, 11, 20), (10, 10, 21), (12, 9, 22)):
        pset(img, lx, ry, st[3])
        pset(img, lx + 1, ry, st[5])
        pset(img, rx, ry, st[1])
        pset(img, rx - 1, ry, st[3])

    # Forged iron rivets along the overhanging mushroom cap brim
    for rx, ry, rcol in (
        (4, 12, st[5]),
        (9, 13, st[5]),
        (14, 14, st[4]),
        (18, 14, st[4]),
        (23, 13, st[3]),
        (27, 12, st[3]),
    ):
        pset(img, rx, ry, rcol)

    # Low forged vent button finial atop mushroom crown (y=1..3, x=13..18)
    hline(img, 14, 17, 1, st[0])
    pset(img, 13, 2, st[0])
    pset(img, 14, 2, st[5])
    pset(img, 15, 2, st[6])
    pset(img, 16, 2, st[4])
    pset(img, 17, 2, st[2])
    pset(img, 18, 2, st[0])
    hline(img, 14, 17, 3, st[2])
    pset(img, 14, 3, st[4])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x = idx % img.width
                y = idx // img.width
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    rng = random.Random(20260402)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-dwarven-iron-mug-stand", (32, 32), make_mug_stand()),
        ("fa-dwarven-stone-rolling-pin", (48, 16), make_rolling_pin(rng)),
        ("fa-dwarven-iron-pie-safe", (32, 48), make_pie_safe()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()