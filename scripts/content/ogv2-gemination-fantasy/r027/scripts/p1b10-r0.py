import math
import os
from pathlib import Path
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
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(img, x, y, color)


def stamp(img: Image.Image, ox: int, oy: int, pixels: list[tuple[int, int, tuple[int, int, int, int]]]) -> None:
    for dx, dy, col in pixels:
        put(img, ox + dx, oy + dy, col)


def validate_image(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: out-of-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_olive_scoop_bin() -> Image.Image:
    """32x16: Low boat-shaped cedar bin with green and purple olive mounds and tall curved partition."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    cedar = PAL["cedar"]
    moss = PAL["moss"]
    ink = PAL["ink"]
    rooftile = PAL["rooftile"]
    pink = PAL["pink"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow under boat hull
    hline(img, 5, 26, 13, pavement[0])
    hline(img, 7, 24, 13, asphalt[0])
    hline(img, 6, 25, 14, pavement[0])
    hline(img, 8, 23, 14, asphalt[0])
    hline(img, 11, 20, 15, pavement[0])

    # Boat profile curves across x in 1..30
    y_back = {}
    y_front = {}
    y_bot = {}
    for x in range(1, 31):
        d = min(x - 1, 30 - x)
        if d == 0:
            y_back[x], y_front[x], y_bot[x] = 6, 7, 8
        elif d == 1:
            y_back[x], y_front[x], y_bot[x] = 5, 7, 9
        elif d == 2:
            y_back[x], y_front[x], y_bot[x] = 4, 8, 10
        elif d in (3, 4):
            y_back[x], y_front[x], y_bot[x] = 4, 8, 11
        elif d in (5, 6, 7):
            y_back[x], y_front[x], y_bot[x] = 3, 9, 12
        elif d in (8, 9):
            y_back[x], y_front[x], y_bot[x] = 3, 9, 13
        else:
            y_back[x], y_front[x], y_bot[x] = 3, 9, 13

    # 2. Back rim and interior cedar cavity
    for x in range(1, 31):
        yb = y_back[x]
        yf = y_front[x]
        put(img, x, yb, cedar[0])
        if yb + 1 <= yf:
            put(img, x, yb + 1, cedar[3] if x < 16 else cedar[2])
        for y in range(yb + 2, yf + 1):
            put(img, x, y, cedar[1])

    # Helper to draw plump 3x2 olives with dark outline
    def draw_green_olive(ox: int, oy: int, shiny: bool = False) -> None:
        for dx in (-1, 0, 1):
            put(img, ox + dx, oy - 1, moss[0])
            put(img, ox + dx, oy + 2, moss[0])
        for dy in (0, 1):
            put(img, ox - 2, oy + dy, moss[0])
            put(img, ox + 2, oy + dy, moss[0])
        put(img, ox - 1, oy, moss[5] if shiny else moss[4])
        put(img, ox, oy, moss[4])
        put(img, ox + 1, oy, moss[3])
        put(img, ox - 1, oy + 1, moss[3])
        put(img, ox, oy + 1, moss[2])
        put(img, ox + 1, oy + 1, moss[1])

    def draw_purple_olive(ox: int, oy: int, shiny: bool = False) -> None:
        for dx in (-1, 0, 1):
            put(img, ox + dx, oy - 1, ink[0])
            put(img, ox + dx, oy + 2, ink[0])
        for dy in (0, 1):
            put(img, ox - 2, oy + dy, ink[0])
            put(img, ox + 2, oy + dy, ink[0])
        put(img, ox - 1, oy, pink[4] if shiny else pink[2])
        put(img, ox, oy, pink[2])
        put(img, ox + 1, oy, pink[1])
        put(img, ox - 1, oy + 1, pink[1])
        put(img, ox, oy + 1, rooftile[1])
        put(img, ox + 1, oy + 1, rooftile[0])

    # 3. Left mound of green olives (peaking slightly above back rim)
    hline(img, 5, 13, 4, moss[1])
    hline(img, 4, 13, 5, moss[1])
    hline(img, 4, 13, 6, moss[0])
    hline(img, 5, 13, 7, moss[0])
    green_olives = [
        (9, 2, True),
        (6, 3, True),
        (12, 3, False),
        (4, 5, False),
        (8, 4, True),
        (11, 4, True),
        (6, 6, True),
        (10, 6, False),
        (13, 6, False),
        (8, 7, True),
        (11, 7, False),
    ]
    for ox, oy, sh in green_olives:
        draw_green_olive(ox, oy, sh)

    # 4. Right mound of purple olives (peaking slightly above back rim)
    hline(img, 18, 26, 4, rooftile[0])
    hline(img, 18, 27, 5, rooftile[0])
    hline(img, 18, 27, 6, ink[0])
    hline(img, 18, 26, 7, ink[0])
    purple_olives = [
        (21, 2, True),
        (24, 3, False),
        (19, 3, True),
        (26, 5, False),
        (22, 4, True),
        (19, 5, True),
        (24, 6, True),
        (21, 6, False),
        (18, 7, False),
        (23, 7, True),
        (20, 7, False),
    ]
    for ox, oy, sh in purple_olives:
        draw_purple_olive(ox, oy, sh)

    # Restore outer prow tips of back rim so boat silhouette stays sharp
    for x in (1, 2, 3, 28, 29, 30):
        put(img, x, y_back[x], cedar[0])
        if x in (2, 3):
            put(img, x, y_back[x] + 1, cedar[4])
        elif x in (28, 29):
            put(img, x, y_back[x] + 1, cedar[2])

    # 5. Front rim and boat-shaped cedar hull staves
    for x in range(1, 31):
        yf = y_front[x]
        yb = y_bot[x]
        if x in (1, 30):
            vline(img, x, y_back[x], yb, cedar[0])
            continue

        # Top plane of front rim (lit top-left, shaded right)
        if x < 9:
            rim_col = cedar[6] if x >= 4 else cedar[5]
        elif x < 18:
            rim_col = cedar[5]
        elif x < 25:
            rim_col = cedar[4]
        else:
            rim_col = cedar[3]
        put(img, x, yf, rim_col)

        # Front face of boat hull with lapstrake plank seam and top-left lighting
        for y in range(yf + 1, yb):
            is_seam = (yb - yf >= 4) and (y == yf + 2)
            if x < 9:
                col = cedar[2] if is_seam else (cedar[4] if y == yf + 1 else cedar[3])
            elif x < 20:
                col = cedar[1] if is_seam else (cedar[3] if y == yf + 1 else cedar[2])
            else:
                col = cedar[0] if is_seam else (cedar[2] if y == yf + 1 else cedar[1])
            put(img, x, y, col)

        # Hull bottom cedar outline
        put(img, x, yb, cedar[0])

    # Subtle cedar stave pegs along front rim band
    for rx in (6, 11, 20, 25):
        put(img, rx, y_front[rx] + 1, cedar[1])

    # 6. Tall curved cedar partition rising clearly above rim (x=14..17, y=0..10)
    hline(img, 15, 16, 0, cedar[0])
    for y in range(1, 10):
        put(img, 14, y, cedar[0])
        put(img, 17, y, cedar[0])
        if y == 1:
            put(img, 15, y, cedar[6])
            put(img, 16, y, cedar[5])
        elif y in (2, 3, 4):
            put(img, 15, y, cedar[5])
            put(img, 16, y, cedar[3])
        elif y in (5, 6, 7):
            put(img, 15, y, cedar[5] if y == 5 else cedar[4])
            put(img, 16, y, cedar[2])
        else:
            put(img, 15, y, cedar[5])
            put(img, 16, y, cedar[3])
    # Tenon notch locking partition over front cedar rim
    put(img, 14, 10, cedar[0])
    put(img, 15, 10, cedar[4])
    put(img, 16, 10, cedar[2])
    put(img, 17, 10, cedar[0])
    hline(img, 15, 16, 11, cedar[0])

    return img


def draw_honeycomb_slabs() -> Image.Image:
    """32x32: Two thick amber honeycomb slabs leaning against a short forked stand above pooled wax."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Ground contact shadow
    hline(img, 6, 26, 27, pavement[0])
    hline(img, 4, 28, 28, pavement[0])
    hline(img, 6, 26, 28, asphalt[0])
    hline(img, 5, 27, 29, pavement[0])
    hline(img, 8, 24, 29, asphalt[0])
    hline(img, 10, 22, 30, pavement[0])

    # 2. Short forked wooden stand (trestle feet + Y-fork arms cradling the leaning slabs)
    # Left rear foot of stand (x=2..6, y=20..26)
    for y in range(20, 27):
        x0 = 2 if y >= 23 else 3
        put(img, x0, y, wood[0])
        put(img, x0 + 1, y, wood[4] if y < 24 else wood[3])
        put(img, x0 + 2, y, wood[3] if y < 24 else wood[2])
        put(img, x0 + 3, y, wood[1])
    hline(img, 3, 5, 19, wood[0])
    hline(img, 2, 5, 26, wood[0])

    # Right rear foot of stand (x=26..29, y=21..26)
    for y in range(21, 27):
        x1 = 29 if y >= 23 else 28
        put(img, x1 - 3, y, wood[2])
        put(img, x1 - 2, y, wood[2] if y < 24 else wood[1])
        put(img, x1 - 1, y, wood[1])
        put(img, x1, y, wood[0])
    hline(img, 26, 28, 20, wood[0])
    hline(img, 26, 29, 26, wood[0])

    # Center Y-fork crotch & upper fork prongs peeking behind slabs
    # Central crotch block behind slabs (x=12..19, y=6..12)
    for y in range(6, 13):
        for x in range(12, 20):
            put(img, x, y, wood[2] if x < 16 else wood[1])
    hline(img, 13, 18, 6, wood[0])

    # Left fork branch rising to 3/4 cut top plane (x=6..12, y=2..8)
    for idx, y in enumerate(range(4, 9)):
        lx = 6 + (idx // 2)
        put(img, lx, y, wood[0])
        put(img, lx + 1, y, wood[5])
        put(img, lx + 2, y, wood[4])
        put(img, lx + 3, y, wood[3])
        put(img, lx + 4, y, wood[2])
        put(img, lx + 5, y, wood[0])
    # 3/4 top cut face of left fork prong
    hline(img, 7, 10, 2, wood[0])
    put(img, 6, 3, wood[0])
    put(img, 7, 3, cedar[5])
    put(img, 8, 3, cedar[4])
    put(img, 9, 3, cedar[4])
    put(img, 10, 3, cedar[3])
    put(img, 11, 3, wood[0])
    hline(img, 7, 10, 4, wood[0])

    # Right fork branch rising to 3/4 cut top plane (x=19..25, y=3..9)
    for idx, y in enumerate(range(5, 10)):
        rx = 24 - (idx // 2)
        put(img, rx - 4, y, wood[0])
        put(img, rx - 3, y, wood[3])
        put(img, rx - 2, y, wood[2])
        put(img, rx - 1, y, wood[1])
        put(img, rx, y, wood[0])
    # 3/4 top cut face of right fork prong
    hline(img, 21, 24, 3, wood[0])
    put(img, 20, 4, wood[0])
    put(img, 21, 4, cedar[4])
    put(img, 22, 4, cedar[3])
    put(img, 23, 4, cedar[3])
    put(img, 24, 4, cedar[2])
    put(img, 25, 4, wood[0])
    hline(img, 21, 24, 5, wood[0])

    # 3. Slab A (left thick amber honeycomb slab, x=5..17, y=6..25)
    top_a = {
        6: 8,
        7: 7,
        8: 6,
        9: 6,
        10: 6,
        11: 7,
        12: 8,
        13: 8,
        14: 7,
        15: 7,
        16: 8,
        17: 9,
    }
    vline(img, 5, 9, 25, orange[0])
    for x in range(6, 18):
        ty = top_a[x]
        put(img, x, ty, orange[0])
        # Thick 3px uneven top crust plane (3/4 top-down thickness)
        for dy in range(1, 4):
            y = ty + dy
            if x == 6:
                col = yellow[5] if dy == 1 else yellow[4]
            elif (x + dy) % 3 == 0:
                col = yellow[5]
            elif (x + dy) % 2 == 0:
                col = orange[5]
            else:
                col = yellow[4]
            put(img, x, y, col)

        # Front honeycomb face & lit left thickness
        for y in range(ty + 4, 26):
            if x == 6:
                # Lit left thickness wall of Slab A
                col = yellow[4] if y < 18 else orange[4]
            elif x == 7:
                col = orange[5] if y % 2 == 0 else orange[4]
            else:
                # Subtle staggered honeycomb cell texture
                row_shift = (y // 2) % 2
                is_wall = ((x + row_shift) % 2 == 0) or (y % 3 == 0)
                if x >= 14:
                    # Cast shadow where Slab B overlaps Slab A
                    col = orange[2] if is_wall else orange[1]
                elif y < 16 and x < 12:
                    col = yellow[4] if (is_wall and (x + y) % 3 == 0) else (orange[4] if is_wall else orange[3])
                else:
                    col = orange[4] if is_wall else orange[3]
            put(img, x, y, col)

    # Helper for large dark open honeycomb cells (2x2 deep pit + glistening lower rim)
    def carve_dark_cell(cx: int, cy: int) -> None:
        put(img, cx, cy, orange[0])
        put(img, cx + 1, cy, orange[0])
        put(img, cx, cy + 1, orange[1])
        put(img, cx + 1, cy + 1, orange[1])
        put(img, cx + 1, cy + 2, yellow[4])
        put(img, cx + 2, cy + 1, orange[5])

    carve_dark_cell(9, 12)
    carve_dark_cell(11, 16)
    carve_dark_cell(8, 20)

    # 4. Slab B (right thick amber honeycomb slab overlapping slightly in front, x=14..27, y=8..26)
    top_b = {
        15: 10,
        16: 9,
        17: 8,
        18: 8,
        19: 9,
        20: 9,
        21: 8,
        22: 8,
        23: 8,
        24: 9,
        25: 9,
        26: 10,
    }
    vline(img, 14, 11, 25, orange[0])
    vline(img, 27, 11, 25, orange[0])
    for x in range(15, 27):
        ty = top_b[x]
        put(img, x, ty, orange[0])
        # Thick 3px uneven top crust plane
        for dy in range(1, 4):
            y = ty + dy
            if x >= 25:
                col = orange[4] if dy == 1 else orange[3]
            elif (x + dy) % 3 == 0:
                col = yellow[5]
            elif (x + dy) % 2 == 0:
                col = orange[5]
            else:
                col = yellow[4]
            put(img, x, y, col)

        # Front face (x=15..23) and shaded 3px right side thickness (x=24..26)
        for y in range(ty + 4, 26):
            if x >= 24:
                # Shaded right side thickness wall
                if x == 24:
                    col = orange[3] if y == ty + 4 else orange[2]
                else:
                    col = orange[2] if (y < 17 and x == 25) else orange[1]
            else:
                row_shift = (y // 2) % 2
                is_wall = ((x + row_shift) % 2 == 0) or (y % 3 == 1)
                if x == 15:
                    col = yellow[4] if y < 17 else orange[4]
                elif y < 17 and x < 20:
                    col = yellow[4] if (is_wall and (x + y) % 3 == 0) else (orange[4] if is_wall else orange[3])
                elif y > 21 or x > 21:
                    col = orange[3] if is_wall else orange[2]
                else:
                    col = orange[4] if is_wall else orange[3]
            put(img, x, y, col)

    # Large dark open honeycomb cells on Slab B
    carve_dark_cell(17, 13)
    carve_dark_cell(21, 14)
    carve_dark_cell(16, 18)
    carve_dark_cell(20, 19)
    # One slightly smaller open cell near lower middle
    put(img, 18, 22, orange[0])
    put(img, 19, 22, orange[1])
    put(img, 19, 23, yellow[4])

    # 5. Thick wax and golden honey pooled at the foot (x=4..28, y=23..29)
    pool_spans = {
        24: (6, 26),
        25: (4, 28),
        26: (4, 28),
        27: (5, 27),
        28: (9, 23),
    }
    # Outline of pooled wax
    hline(img, 5, 7, 23, orange[0])
    hline(img, 25, 27, 24, orange[0])
    for y, (x0, x1) in pool_spans.items():
        put(img, x0, y, orange[0])
        put(img, x1, y, orange[0])
        for x in range(x0 + 1, x1):
            if y == 24:
                col = yellow[5] if x in (8, 9, 15, 16) else (orange[5] if x < 21 else orange[4])
            elif y == 25:
                if x in (6, 7, 12, 13, 18):
                    col = yellow[5]
                elif x < 22:
                    col = orange[5] if (x % 3 != 0) else yellow[4]
                else:
                    col = orange[4] if x < 25 else orange[3]
            elif y == 26:
                if x < 10:
                    col = yellow[4] if x < 8 else orange[4]
                elif x < 21:
                    col = orange[5] if x in (11, 12, 16, 17) else orange[4]
                else:
                    col = orange[3] if x < 25 else orange[2]
            elif y == 27:
                # Thick rounded front lip of wax pool
                if x in (5, 6, 26):
                    col = orange[0]
                elif x < 14:
                    col = orange[3]
                elif x < 22:
                    col = orange[3] if x < 18 else orange[2]
                else:
                    col = orange[1]
            else:
                # y == 28 front lobe underside
                col = orange[2] if x < 16 else orange[1]
            put(img, x, y, col)

    # Crispy dark amber bottom outline around lobes of wax pool
    hline(img, 5, 8, 28, orange[0])
    hline(img, 24, 27, 28, orange[0])
    hline(img, 9, 23, 29, orange[0])

    # Soft melted wax fillets climbing 1-2px up the slab bases
    for wx, wy, wc in [
        (7, 23, orange[4]),
        (8, 23, orange[5]),
        (10, 23, orange[4]),
        (13, 23, orange[3]),
        (15, 23, orange[5]),
        (16, 23, orange[4]),
        (20, 23, orange[4]),
        (23, 23, orange[3]),
    ]:
        put(img, wx, wy, wc)

    return img


def draw_chili_braid() -> Image.Image:
    """32x32: Dense braid of broad pointed red peppers folded over a waist-high forked display log."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    straw = PAL["straw"]
    moss = PAL["moss"]
    red = PAL["red"]
    maple = PAL["maple"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Ground contact shadow following splayed roots
    hline(img, 4, 27, 28, pavement[0])
    hline(img, 6, 25, 28, asphalt[0])
    hline(img, 3, 28, 29, pavement[0])
    hline(img, 7, 24, 29, asphalt[0])
    hline(img, 9, 14, 30, pavement[0])
    hline(img, 18, 22, 30, pavement[0])

    # 2. Waist-high forked display log: trunk, forked branches, and splayed roots
    # Main vertical bark trunk (x=7..24, y=9..25)
    for y in range(9, 26):
        x0 = 7 if y >= 21 else 8
        x1 = 24 if y >= 21 else 23
        put(img, x0, y, wood[0])
        put(img, x1, y, wood[0])
        for x in range(x0 + 1, x1):
            if x <= 10:
                col = wood[5] if (x == 9 and y % 4 != 0) else wood[4]
            elif x <= 14:
                col = wood[2] if (x == 12 and y % 3 == 0) else wood[3]
            elif x <= 19:
                col = wood[1] if (x == 17 and y % 3 == 1) else wood[2]
            else:
                col = wood[0] if (x == 21 and y % 4 == 2) else wood[1]
            put(img, x, y, col)

    # Splayed gnarled roots at base (y=24..29)
    # Far-left root (x=3..10, y=24..28)
    left_root = [
        (7, 24, wood[0]), (8, 24, wood[5]), (9, 24, wood[4]),
        (5, 25, wood[0]), (6, 25, wood[0]), (7, 25, wood[5]), (8, 25, wood[4]), (9, 25, wood[3]),
        (4, 26, wood[0]), (5, 26, wood[5]), (6, 26, wood[4]), (7, 26, wood[4]), (8, 26, wood[3]), (9, 26, wood[2]),
        (3, 27, wood[0]), (4, 27, wood[4]), (5, 27, wood[3]), (6, 27, wood[2]), (7, 27, wood[1]), (8, 27, wood[0]),
        (3, 28, wood[0]), (4, 28, wood[0]), (5, 28, wood[0]), (6, 28, wood[0]),
    ]
    stamp(img, 0, 0, left_root)

    # Front-left root toe (x=9..14, y=25..29)
    front_left_root = [
        (10, 25, wood[4]), (11, 25, wood[4]), (12, 25, wood[3]), (13, 25, wood[2]),
        (9, 26, wood[0]), (10, 26, wood[5]), (11, 26, wood[4]), (12, 26, wood[3]), (13, 26, wood[2]), (14, 26, wood[1]),
        (9, 27, wood[0]), (10, 27, wood[4]), (11, 27, wood[3]), (12, 27, wood[2]), (13, 27, wood[1]), (14, 27, wood[0]),
        (9, 28, wood[0]), (10, 28, wood[3]), (11, 28, wood[2]), (12, 28, wood[1]), (13, 28, wood[0]),
        (10, 29, wood[0]), (11, 29, wood[0]), (12, 29, wood[0]),
    ]
    stamp(img, 0, 0, front_left_root)

    # Center bridge between roots under trunk (x=14..18, y=25..27)
    hline(img, 14, 18, 25, wood[2])
    hline(img, 15, 17, 26, wood[1])
    hline(img, 14, 17, 27, wood[0])

    # Front-right root toe (x=18..22, y=25..29)
    front_right_root = [
        (18, 25, wood[2]), (19, 25, wood[3]), (20, 25, wood[2]), (21, 25, wood[1]),
        (18, 26, wood[0]), (19, 26, wood[3]), (20, 26, wood[2]), (21, 26, wood[1]), (22, 26, wood[0]),
        (18, 27, wood[0]), (19, 27, wood[3]), (20, 27, wood[2]), (21, 27, wood[1]), (22, 27, wood[0]),
        (18, 28, wood[0]), (19, 28, wood[2]), (20, 28, wood[1]), (21, 28, wood[0]),
        (19, 29, wood[0]), (20, 29, wood[0]),
    ]
    stamp(img, 0, 0, front_right_root)

    # Far-right root (x=22..28, y=24..28)
    right_root = [
        (22, 24, wood[2]), (23, 24, wood[1]), (24, 24, wood[0]),
        (22, 25, wood[2]), (23, 25, wood[2]), (24, 25, wood[1]), (25, 25, wood[0]), (26, 25, wood[0]),
        (22, 26, wood[1]), (23, 26, wood[3]), (24, 26, wood[2]), (25, 26, wood[2]), (26, 26, wood[1]), (27, 26, wood[0]),
        (23, 27, wood[0]), (24, 27, wood[1]), (25, 27, wood[2]), (26, 27, wood[1]), (27, 27, wood[1]), (28, 27, wood[0]),
        (25, 28, wood[0]), (26, 28, wood[0]), (27, 28, wood[0]), (28, 28, wood[0]),
    ]
    stamp(img, 0, 0, right_root)

    # Forked upper branches (Y-log top in 3/4 view, showing oval cut wood top faces)
    # Left fork branch shaft (x=5..13, y=5..9)
    for idx, y in enumerate(range(5, 10)):
        lx = 5 + (idx * 3) // 4
        put(img, lx, y, wood[0])
        put(img, lx + 1, y, wood[5])
        put(img, lx + 2, y, wood[5] if y < 7 else wood[4])
        put(img, lx + 3, y, wood[4])
        put(img, lx + 4, y, wood[3])
        put(img, lx + 5, y, wood[2])
        put(img, lx + 6, y, wood[0])
    # Left fork 3/4 oval cut wood face (x=4..11, y=2..5)
    hline(img, 5, 10, 2, wood[0])
    put(img, 4, 3, wood[0])
    put(img, 5, 3, cedar[6])
    put(img, 6, 3, cedar[5])
    put(img, 7, 3, cedar[4])
    put(img, 8, 3, cedar[5])
    put(img, 9, 3, cedar[4])
    put(img, 10, 3, cedar[3])
    put(img, 11, 3, wood[0])
    put(img, 4, 4, wood[0])
    put(img, 5, 4, cedar[5])
    put(img, 6, 4, cedar[4])
    put(img, 7, 4, cedar[3])
    put(img, 8, 4, cedar[4])
    put(img, 9, 4, cedar[3])
    put(img, 10, 4, cedar[2])
    put(img, 11, 4, wood[0])
    hline(img, 5, 10, 5, wood[0])

    # Right fork branch shaft (x=18..26, y=5..9)
    for idx, y in enumerate(range(5, 10)):
        rx = 26 - (idx * 3) // 4
        put(img, rx - 6, y, wood[0])
        put(img, rx - 5, y, wood[3])
        put(img, rx - 4, y, wood[3] if y < 7 else wood[2])
        put(img, rx - 3, y, wood[2])
        put(img, rx - 2, y, wood[1])
        put(img, rx - 1, y, wood[1])
        put(img, rx, y, wood[0])
    # Right fork 3/4 oval cut wood face (x=20..27, y=3..6)
    hline(img, 21, 26, 3, wood[0])
    put(img, 20, 4, wood[0])
    put(img, 21, 4, cedar[5])
    put(img, 22, 4, cedar[4])
    put(img, 23, 4, cedar[3])
    put(img, 24, 4, cedar[4])
    put(img, 25, 4, cedar[3])
    put(img, 26, 4, cedar[2])
    put(img, 27, 4, wood[0])
    put(img, 20, 5, wood[0])
    put(img, 21, 5, cedar[4])
    put(img, 22, 5, cedar[3])
    put(img, 23, 5, cedar[2])
    put(img, 24, 5, cedar[3])
    put(img, 25, 5, cedar[2])
    put(img, 26, 5, cedar[1])
    put(img, 27, 5, wood[0])
    hline(img, 21, 26, 6, wood[0])

    # Crotch saddle between forks (x=12..19, y=6..9)
    hline(img, 12, 19, 6, wood[0])
    hline(img, 12, 19, 7, wood[3])
    hline(img, 12, 19, 8, wood[2])

    # Cast shadow of hanging chili braid onto trunk bark (right side & just below bottom tips)
    for y in range(10, 26):
        put(img, 21, y, wood[0])
        put(img, 22, y, wood[1])
    hline(img, 12, 19, 25, wood[1])

    # 3. Hand-crafted pixel templates for broad pointed red peppers
    M0, M1, M2 = maple[0], maple[1], maple[2]
    R2, R3, R4, R5 = red[2], red[3], red[4], red[5]
    G1, G2, G3 = moss[1], moss[2], moss[3]

    # Broad left-curving pointed pepper (4px broad belly tapering to 1px sharp point at (-5, 6))
    PEPPER_LEFT = [
        (-3, 0, M0), (-2, 0, M0), (-1, 0, G1), (0, 0, G3),
        (-4, 1, M0), (-3, 1, R5), (-2, 1, R4), (-1, 1, R3), (0, 1, M0),
        (-5, 2, M0), (-4, 2, R5), (-3, 2, R4), (-2, 2, R3), (-1, 2, R2), (0, 2, M0),
        (-6, 3, M0), (-5, 3, R4), (-4, 3, R4), (-3, 3, R3), (-2, 3, M2), (-1, 3, M0),
        (-6, 4, M0), (-5, 4, R4), (-4, 4, R3), (-3, 4, M2), (-2, 4, M0),
        (-6, 5, M0), (-5, 5, R3), (-4, 5, M2), (-3, 5, M0),
        (-6, 6, M0), (-5, 6, R2), (-4, 6, M0),
        (-5, 7, M0),
    ]

    # Broad right-curving pointed pepper (4px broad belly tapering to 1px sharp point at (5, 6))
    PEPPER_RIGHT = [
        (0, 0, G2), (1, 0, G1), (2, 0, M0), (3, 0, M0),
        (0, 1, M0), (1, 1, R4), (2, 1, R3), (3, 1, R2), (4, 1, M0),
        (0, 2, M0), (1, 2, R5), (2, 2, R4), (3, 2, R3), (4, 2, M2), (5, 2, M0),
        (1, 3, M0), (2, 3, R4), (3, 3, R3), (4, 3, R2), (5, 3, M2), (6, 3, M0),
        (2, 4, M0), (3, 4, R3), (4, 4, R2), (5, 4, M1), (6, 4, M0),
        (3, 5, M0), (4, 5, R2), (5, 5, M1), (6, 5, M0),
        (4, 6, M0), (5, 6, M2), (6, 6, M0),
        (5, 7, M0),
    ]

    # Broad center-front pointed pepper (4px broad belly tapering straight/slightly curved to (1, 6))
    PEPPER_CENTER_R = [
        (-1, 0, M0), (0, 0, G3), (1, 0, G1), (2, 0, M0),
        (-2, 1, M0), (-1, 1, R5), (0, 1, R4), (1, 1, R3), (2, 1, M0),
        (-2, 2, M0), (-1, 2, R5), (0, 2, R4), (1, 2, R3), (2, 2, R2), (3, 2, M0),
        (-2, 3, M0), (-1, 3, R4), (0, 3, R4), (1, 3, R3), (2, 3, M2), (3, 3, M0),
        (-1, 4, M0), (0, 4, R4), (1, 4, R3), (2, 4, M2), (3, 4, M0),
        (-1, 5, M0), (0, 5, R3), (1, 5, M2), (2, 5, M0),
        (0, 6, M0), (1, 6, R2), (2, 6, M0),
        (1, 7, M0),
    ]

    PEPPER_CENTER_L = [
        (-2, 0, M0), (-1, 0, G3), (0, 0, G1), (1, 0, M0),
        (-2, 1, M0), (-1, 1, R5), (0, 1, R4), (1, 1, R3), (2, 1, M0),
        (-3, 2, M0), (-2, 2, R5), (-1, 2, R4), (0, 2, R3), (1, 2, M2), (2, 2, M0),
        (-3, 3, M0), (-2, 3, R4), (-1, 3, R4), (0, 3, R3), (1, 3, M2), (2, 3, M0),
        (-3, 4, M0), (-2, 4, R4), (-1, 4, R3), (0, 4, M2), (1, 4, M0),
        (-2, 5, M0), (-1, 5, R3), (0, 5, M2), (1, 5, M0),
        (-2, 6, M0), (-1, 6, R2), (0, 6, M0),
        (-1, 7, M0),
    ]

    # Horizontal/arched broad peppers for the 3/4 top fold draping over the fork crotch
    FOLD_LEFT = [
        (-4, 0, M0), (-3, 0, M0), (-2, 0, M0), (-1, 0, M0),
        (-5, 1, M0), (-4, 1, R5), (-3, 1, R5), (-2, 1, R4), (-1, 1, G3), (0, 1, G1),
        (-5, 2, M0), (-4, 2, R4), (-3, 2, R4), (-2, 2, R3), (-1, 2, R3), (0, 2, M0),
        (-4, 3, M0), (-3, 3, R3), (-2, 3, M2), (-1, 3, M0),
    ]

    FOLD_RIGHT = [
        (1, 0, M0), (2, 0, M0), (3, 0, M0), (4, 0, M0),
        (0, 1, G2), (1, 1, G1), (2, 1, R5), (3, 1, R4), (4, 1, R3), (5, 1, M0),
        (0, 2, M0), (1, 2, R4), (2, 2, R4), (3, 2, R3), (4, 2, M2), (5, 2, M0),
        (1, 3, M0), (2, 3, R3), (3, 3, M2), (4, 3, M0),
    ]

    # 4. Layer dense chili braid from bottom (almost at splayed roots y=25..26) up to fork fold (y=3)
    # Tier 5 (lowest peppers reaching y=25..26 right above the splayed roots)
    stamp(img, 15, 18, PEPPER_LEFT)
    stamp(img, 16, 18, PEPPER_RIGHT)
    stamp(img, 15, 19, PEPPER_CENTER_R)

    # Tier 4
    stamp(img, 14, 15, PEPPER_LEFT)
    stamp(img, 17, 15, PEPPER_RIGHT)
    stamp(img, 16, 16, PEPPER_CENTER_L)

    # Tier 3
    stamp(img, 14, 12, PEPPER_LEFT)
    stamp(img, 17, 12, PEPPER_RIGHT)
    stamp(img, 15, 13, PEPPER_CENTER_R)

    # Tier 2
    stamp(img, 14, 9, PEPPER_LEFT)
    stamp(img, 17, 9, PEPPER_RIGHT)
    stamp(img, 16, 10, PEPPER_CENTER_L)

    # Tier 1 (upper front shoulders cascading off the fork)
    stamp(img, 15, 6, PEPPER_LEFT)
    stamp(img, 16, 6, PEPPER_RIGHT)
    stamp(img, 15, 7, PEPPER_CENTER_R)

    # Tier 0: Top-plane fold arching over the Y-crotch (y=2..7, x=10..21)
    stamp(img, 15, 2, FOLD_LEFT)
    stamp(img, 16, 2, FOLD_RIGHT)
    stamp(img, 15, 4, FOLD_LEFT)
    stamp(img, 16, 4, FOLD_RIGHT)

    # Braided straw cord & calyx knots cinched visibly over the top fold and peeking down center spine
    braid_pixels = [
        (15, 2, straw[0]), (16, 2, straw[0]),
        (15, 3, straw[4]), (16, 3, straw[3]),
        (14, 4, straw[0]), (15, 4, straw[3]), (16, 4, straw[4]), (17, 4, straw[0]),
        (15, 5, straw[4]), (16, 5, straw[2]),
        (15, 6, straw[3]), (16, 6, moss[3]),
        (16, 7, straw[4]),
        (15, 10, straw[3]), (16, 10, moss[2]),
        (15, 13, moss[3]), (16, 13, straw[3]),
        (15, 16, straw[3]), (16, 16, moss[2]),
        (15, 19, moss[2]),
    ]
    stamp(img, 0, 0, braid_pixels)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-olive-scoop-bin", (32, 16), draw_olive_scoop_bin()),
        ("fa-market-honeycomb-slabs", (32, 32), draw_honeycomb_slabs()),
        ("fa-market-chili-braid", (32, 32), draw_chili_braid()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()