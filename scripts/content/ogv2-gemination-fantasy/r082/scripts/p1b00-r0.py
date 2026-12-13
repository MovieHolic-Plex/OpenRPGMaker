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


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def vline(img: Image.Image, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, col)


def rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, col: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        hline(img, x1, x2, y, col)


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
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_ribbed_straw_mattress() -> Image.Image:
    """32x48 px: Three plump ribs run the length of a straw mattress,
    with a blue canvas band across the middle and golden straw poking from the near seam."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    rng = random.Random(101)

    crm = PAL["cream"]
    blu = PAL["blue"]
    stw = PAL["straw"]
    ylw = PAL["yellow"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow under bottom & right side
    hline(img, 4, 28, 42, ink[0])
    hline(img, 3, 29, 43, ink[0])
    hline(img, 4, 28, 44, pav[0])
    for lx1, lx2 in ((5, 9), (13, 18), (21, 26)):
        hline(img, lx1, lx2, 44, ink[0])
        hline(img, lx1 + 1, lx2 - 1, 45, pav[0])
    vline(img, 29, 7, 42, pav[0])
    vline(img, 28, 41, 43, ink[0])

    # Helper: far-top scalloped arch per x across 3 ribs (x=2..28)
    # Rib 0: x=3..9 | Valley: x=10 | Rib 1: x=11..18 | Valley: x=19 | Rib 2: x=20..26 | Side: x=27
    def top_y(x: int) -> int:
        if x in (5, 6, 7, 13, 14, 15, 16, 22, 23, 24):
            return 2
        if x in (3, 4, 8, 9, 11, 12, 17, 18, 20, 21, 25, 26):
            return 3
        return 4

    def bot_y(x: int) -> int:
        if x in (5, 6, 7, 13, 14, 15, 16, 22, 23, 24):
            return 42
        if x in (3, 4, 8, 9, 11, 12, 17, 18, 20, 21, 25, 26):
            return 41
        return 40

    def crest_y(x: int) -> int:
        if x in (5, 6, 7, 13, 14, 15, 16, 22, 23, 24):
            return 26
        if x in (10, 19, 2, 28):
            return 24
        return 25

    # Cylindrical shade index across each rib on the top plane (top-left lit)
    top_rib_shades = {
        3: 4, 4: 5, 5: 6, 6: 5, 7: 4, 8: 3, 9: 2,
        10: 1,
        11: 3, 12: 5, 13: 5, 14: 5, 15: 4, 16: 3, 17: 3, 18: 2,
        19: 1,
        20: 3, 21: 4, 22: 4, 23: 4, 24: 3, 25: 2, 26: 2,
        27: 1,
    }

    # Front face shade index per x (darker than top plane to show 3/4 turn)
    front_rib_shades = {
        3: 3, 4: 4, 5: 4, 6: 3, 7: 3, 8: 2, 9: 1,
        10: 0,
        11: 2, 12: 3, 13: 4, 14: 3, 15: 3, 16: 2, 17: 2, 18: 1,
        19: 0,
        20: 2, 21: 3, 22: 3, 23: 2, 24: 2, 25: 1, 26: 1,
        27: 1,
    }

    # 2. Draw mattress body (top plane y=top_y..crest_y and front face y=crest_y+1..bot_y)
    for x in range(2, 29):
        ty = top_y(x)
        cy = crest_y(x)
        by = bot_y(x)

        if x in (2, 28):
            vline(img, x, ty, by, crm[0])
            continue

        # Top outline
        put(img, x, ty, crm[0])

        # Top plane fill
        base_s = top_rib_shades[x]
        for y in range(ty + 1, cy + 1):
            s = base_s
            # Extra top-left warmth near upper part of ribs
            if y > 16 and s == 6:
                s = 5
            if y == ty + 1 and x not in (10, 19, 27):
                s = min(6, s + 1)
            # Subtle cinch shadow right next to the blue canvas band (band around y=11..19)
            if y in (10, 20) and x not in (10, 19):
                s = max(1, s - 1)
            put(img, x, y, crm[s])

        # Quilted stitch marks along the two rib valleys
        if x in (10, 19):
            for sy in range(ty + 2, cy, 3):
                put(img, x, sy, crm[0])

        # Plump front crest highlight where top surface rolls into vertical front face
        if x not in (10, 19, 27):
            crest_col = crm[min(6, front_rib_shades[x] + 1)]
            put(img, x, cy, crest_col)
            put(img, x, cy + 1, crm[front_rib_shades[x]])
        else:
            put(img, x, cy, crm[1])
            put(img, x, cy + 1, crm[0] if x in (10, 19) else crm[1])

        # Vertical front face of the stuffed mattress (cy+2 .. by-1)
        fs = front_rib_shades[x]
        for y in range(cy + 2, by):
            s = fs
            if y >= by - 2 and s > 1:
                s -= 1
            if x in (10, 19) and y % 2 == 0:
                put(img, x, y, crm[0])
            elif x in (10, 19):
                put(img, x, y, crm[1])
            else:
                put(img, x, y, crm[s])

        # Bottom outline
        put(img, x, by, crm[0])

    # Coarse burlap weave flecks on top plane
    for _ in range(34):
        wx = rng.randint(3, 26)
        wy = rng.randint(5, 24)
        if wx in (10, 19) or 10 <= wy <= 20:
            continue
        base_s = top_rib_shades[wx]
        fleck = stw[4] if rng.random() < 0.35 else crm[max(2, base_s - 1)]
        put(img, wx, wy, fleck)

    # 3. Blue canvas band cinched across the middle (arches 1px over the 3 plump ribs)
    for x in range(2, 29):
        arch = -1 if x in (4, 5, 6, 7, 8, 12, 13, 14, 15, 16, 17, 21, 22, 23, 24, 25) else 0
        b_top = 12 + arch
        b_bot = 19 + arch

        if x in (2, 28):
            # Band wraps snugly around outer sides (1px indent or crisp blue wrap)
            vline(img, x, b_top, b_bot + 1, blu[0])
            continue

        put(img, x, b_top, blu[0])
        put(img, x, b_bot, blu[0])

        # Cylindrical blue shading across the 3 ribs
        if x in (10, 19):
            b_idx = 1
        elif x == 27:
            b_idx = 1
        elif x in (4, 5, 6):
            b_idx = 4
        elif x in (3, 7, 12, 13, 14, 15, 21, 22, 23):
            b_idx = 3
        elif x in (8, 11, 16, 17, 20, 24):
            b_idx = 2
        else:
            b_idx = 1

        for y in range(b_top + 1, b_bot):
            s = b_idx
            # Woven top-edge highlight stitch & bottom shadow hem
            if y == b_top + 1 and x not in (10, 19, 27):
                s = min(5, s + 1)
            elif y == b_bot - 1:
                s = max(1, s - 1)
            # Subtle canvas twill texture
            elif (x + y) % 4 == 0 and x in (4, 5, 6, 13, 14):
                s = min(5, s + 1)
            put(img, x, y, blu[s])

        # Cinched crease tack in the rib valleys
        if x in (10, 19):
            put(img, x, b_top + 3, blu[0])
            put(img, x, b_top + 5, blu[0])

    # Right edge 1px wrap-down of the blue canvas strap to accentuate 3D thickness
    vline(img, 27, 19, 21, blu[1])
    vline(img, 28, 19, 21, blu[0])

    # 4. Near seam across the front face (around y=33..35) + golden straw poking out
    for x in range(3, 28):
        sy = 34 if x in (5, 6, 7, 13, 14, 15, 16, 22, 23, 24) else 33
        put(img, x, sy, crm[0])
        if x not in (10, 19):
            # Dark split gap in the stitched seam where straw bursts out
            put(img, x, sy + 1, stw[0] if x % 2 == 0 else ylw[0])
            # Overhang shadow on the lower burlap lip
            put(img, x, sy + 2, crm[1])

    # Hand-crafted golden straw stalks fanning out from the near seam across all 3 ribs
    # Each stalk: list of (x, y, color)
    stalks = [
        # Left rib tuft (x=3..9)
        [(4, 34, ylw[2]), (3, 35, ylw[4]), (2, 36, ylw[5]), (1, 37, stw[5]), (2, 37, ylw[0])],
        [(5, 34, ylw[1]), (5, 35, ylw[4]), (4, 36, ylw[5]), (4, 37, ylw[4]), (3, 38, ylw[3]), (3, 39, stw[0])],
        [(6, 35, ylw[3]), (6, 36, ylw[5]), (6, 37, ylw[4]), (6, 38, ylw[5]), (5, 39, ylw[4]), (5, 40, ylw[2]), (5, 41, ylw[0])],
        [(7, 35, stw[3]), (7, 36, ylw[4]), (8, 37, ylw[5]), (8, 38, stw[5]), (9, 39, ylw[3]), (9, 40, stw[1])],
        [(8, 34, ylw[2]), (8, 35, ylw[3]), (7, 39, ylw[4]), (7, 40, ylw[5]), (7, 41, ylw[3]), (6, 42, stw[4]), (6, 43, ylw[0])],
        # Center rib lush golden burst (x=11..18)
        [(12, 34, ylw[2]), (11, 35, ylw[4]), (11, 36, ylw[5]), (10, 37, ylw[4]), (10, 38, stw[3]), (10, 39, stw[0])],
        [(13, 35, ylw[3]), (13, 36, ylw[5]), (12, 37, ylw[4]), (12, 38, ylw[5]), (12, 39, ylw[3]), (11, 40, stw[4]), (11, 41, ylw[0])],
        [(14, 35, ylw[4]), (14, 36, ylw[5]), (14, 37, stw[5]), (14, 38, ylw[4]), (14, 39, ylw[5]), (13, 40, ylw[4]), (13, 41, ylw[3]), (13, 42, ylw[4]), (13, 43, ylw[0])],
        [(15, 35, ylw[1]), (15, 36, ylw[3]), (15, 37, ylw[4]), (15, 38, ylw[3]), (15, 39, ylw[4]), (15, 40, ylw[5]), (15, 41, stw[5]), (15, 42, ylw[3]), (16, 43, ylw[4]), (16, 44, ylw[0])],
        [(16, 35, stw[2]), (16, 36, ylw[4]), (16, 37, ylw[5]), (17, 38, ylw[4]), (17, 39, stw[4]), (17, 40, ylw[3]), (18, 41, ylw[4]), (18, 42, stw[2])],
        [(17, 34, ylw[2]), (18, 35, ylw[4]), (18, 36, ylw[3]), (19, 37, ylw[4]), (19, 38, ylw[2]), (19, 39, stw[0])],
        # Right rib tuft (x=20..26)
        [(21, 34, ylw[2]), (21, 35, ylw[4]), (20, 36, ylw[5]), (20, 37, ylw[3]), (20, 38, stw[1])],
        [(22, 35, ylw[3]), (22, 36, ylw[4]), (22, 37, ylw[5]), (21, 38, ylw[4]), (21, 39, ylw[3]), (21, 40, stw[4]), (21, 41, ylw[0])],
        [(23, 35, stw[2]), (23, 36, ylw[3]), (23, 37, ylw[4]), (23, 38, ylw[3]), (24, 39, ylw[4]), (24, 40, ylw[5]), (24, 41, ylw[3]), (24, 42, ylw[2]), (24, 43, stw[0])],
        [(24, 35, ylw[2]), (25, 36, ylw[4]), (25, 37, stw[4]), (26, 38, ylw[3]), (26, 39, ylw[4]), (27, 40, ylw[2]), (27, 41, ylw[0])],
        [(25, 34, stw[2]), (26, 35, ylw[3]), (27, 36, stw[4]), (28, 37, ylw[2]), (28, 38, stw[0])],
    ]

    # Cast dark straw under-shadows first so golden stalks pop crisply
    for stalk in stalks:
        for sx, sy, _ in stalk[1:-1]:
            if 3 <= sx + 1 <= 27 and 35 <= sy + 1 <= 40:
                cur = img.getpixel((sx + 1, sy + 1))
                if cur in (crm[2], crm[3], crm[4]):
                    put(img, sx + 1, sy + 1, crm[1])

    for stalk in stalks:
        for sx, sy, col in stalk:
            put(img, sx, sy, col)

    return img


def draw_sunken_wagon_seat() -> Image.Image:
    """48x32 px: A detached wagon seat rests on two curved oak feet,
    with a scooped green cushion between tall side cheeks and a brass rail across the front."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    wd = PAL["wood"]
    grn = PAL["green"]
    ylw = PAL["yellow"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadows under the two curved oak feet
    hline(img, 3, 14, 29, ink[0])
    hline(img, 4, 13, 30, pav[0])
    hline(img, 5, 11, 30, ink[0])

    hline(img, 33, 44, 29, ink[0])
    hline(img, 34, 43, 30, pav[0])
    hline(img, 36, 42, 30, ink[0])

    # Subtle ambient ground shadow dots under center apron corners
    put(img, 14, 28, pav[0])
    put(img, 33, 28, pav[0])

    # 2. Two curved oak feet (left x=3..12, right x=35..44, y=22..29)
    # Left curved oak skid/rocker foot curving forward-left with scrolled toe
    rect(img, 6, 22, 12, 26, wd[2])
    vline(img, 5, 23, 27, wd[0])
    vline(img, 12, 22, 28, wd[0])
    # Scrolled curved front toe projecting left-forward (x=3..11, y=24..29)
    hline(img, 4, 9, 24, wd[0])
    hline(img, 3, 11, 25, wd[5])
    put(img, 3, 25, wd[0])
    put(img, 4, 25, wd[6])
    put(img, 5, 25, wd[6])
    hline(img, 3, 11, 26, wd[4])
    put(img, 3, 26, wd[0])
    put(img, 4, 26, wd[5])
    put(img, 11, 26, wd[1])
    hline(img, 3, 11, 27, wd[3])
    put(img, 3, 27, wd[0])
    put(img, 10, 27, wd[2])
    put(img, 11, 27, wd[1])
    hline(img, 4, 11, 28, wd[2])
    put(img, 4, 28, wd[0])
    put(img, 11, 28, wd[0])
    hline(img, 5, 10, 29, wd[0])

    # Right curved oak skid/rocker foot curving forward-right with scrolled toe
    rect(img, 35, 22, 41, 26, wd[2])
    vline(img, 35, 22, 28, wd[0])
    vline(img, 42, 23, 27, wd[0])
    hline(img, 38, 43, 24, wd[0])
    hline(img, 36, 44, 25, wd[4])
    put(img, 44, 25, wd[0])
    put(img, 37, 25, wd[5])
    put(img, 38, 25, wd[5])
    put(img, 43, 25, wd[5])
    hline(img, 36, 44, 26, wd[3])
    put(img, 44, 26, wd[0])
    put(img, 36, 26, wd[4])
    put(img, 43, 26, wd[2])
    hline(img, 36, 44, 27, wd[2])
    put(img, 44, 27, wd[0])
    put(img, 43, 27, wd[1])
    hline(img, 36, 43, 28, wd[1])
    put(img, 36, 28, wd[0])
    put(img, 43, 28, wd[0])
    hline(img, 37, 42, 29, wd[0])

    # 3. Rear oak backrest board (x=9..38, y=2..12)
    for x in range(9, 39):
        arch_top = 2 if 14 <= x <= 33 else 3
        put(img, x, arch_top, wd[0])
        # Top plane of backrest board (2px thick)
        top_c = wd[6] if x < 20 else (wd[5] if x < 31 else wd[4])
        put(img, x, arch_top + 1, top_c)
        put(img, x, arch_top + 2, wd[4] if x < 28 else wd[3])
        # Forward-facing inner backrest wall behind the cushion
        for y in range(arch_top + 3, 13):
            if x <= 12:
                col = wd[1]  # cast shadow from tall left cheek
            elif x in (17, 24, 31):
                col = wd[2]  # vertical plank joinery
            elif x < 26:
                col = wd[3]
            else:
                col = wd[4]  # catches top-left light on right half
            put(img, x, y, col)

    # 4. Lower oak seat apron beneath cushion (x=9..38, y=19..24, arched bottom between feet)
    for x in range(9, 39):
        apron_bot = 23 if 16 <= x <= 31 else 24
        for y in range(19, apron_bot):
            if y <= 21:
                col = wd[1]  # shadow directly below cushion & brass rail
            elif y == 22:
                col = wd[3] if 13 <= x <= 29 else wd[2]
            else:
                col = wd[2]
            put(img, x, y, col)
        put(img, x, apron_bot, wd[0])

    # 5. Scooped green cushion between the tall side cheeks (x=10..37)
    def scoop_dip(x: int) -> int:
        t = abs(x - 23.5) / 13.5
        return int(round(3.0 * (1.0 - t * t)))

    for x in range(10, 38):
        d = scoop_dip(x)
        y_back = 7 + d
        y_crest = 14 + d
        y_front_bot = 18 + min(2, d)

        # Back seam against oak backrest
        put(img, x, y_back, grn[0])

        # Scooped top plane shading:
        # Left crown lit -> center-left downward slope shaded -> center-right upward slope lit!
        for y in range(y_back + 1, y_crest + 1):
            if x in (10, 37):
                s = 1
            elif 11 <= x <= 14:
                s = 5 if (12 <= x <= 13 and y <= y_back + 3) else 4
            elif 15 <= x <= 17:
                s = 3
            elif 18 <= x <= 21:
                s = 1 if (19 <= x <= 20 and y >= y_back + 2) else 2
            elif 22 <= x <= 25:
                s = 2 if x <= 23 else 3
            elif 26 <= x <= 30:
                s = 3 if x <= 27 else 4
            elif 31 <= x <= 34:
                s = 4 if y <= y_crest - 1 else 3
            else:
                s = 2
            put(img, x, y, grn[s])

        # Plump front cushion roll crest & front vertical thickness
        crest_s = 4 if (11 <= x <= 15 or 28 <= x <= 34) else (2 if 18 <= x <= 22 else 3)
        if x in (10, 37):
            crest_s = 1
        put(img, x, y_crest, grn[crest_s])

        for y in range(y_crest + 1, y_front_bot):
            s = 2 if (y == y_crest + 1 and x not in (10, 37) and not (18 <= x <= 22)) else 1
            put(img, x, y, grn[s])
        put(img, x, y_front_bot, grn[0])

    # Upholstery button tufts following the scoop contour
    for tx, ty in ((14, 11), (23, 14), (32, 11)):
        put(img, tx, ty, grn[0])
        put(img, tx - 1, ty, grn[1])
        put(img, tx, ty - 1, grn[1])
        put(img, tx + 1, ty + 1, grn[4])

    # 6. Tall wooden side cheeks (left x=4..10, right x=37..43, y=3..23)
    # Left tall cheek: rises well above cushion, stepped curved armrest profile in 3/4 view
    for x in range(4, 11):
        if x in (4, 10):
            y_start = 4 if x == 4 else 3
            vline(img, x, y_start, 23, wd[0])
            continue
        put(img, x, 3, wd[0])
        # Broad sloping 3/4 top bevel of tall cheek (y=4..11)
        for y in range(4, 12):
            if y <= 5 or x == 5:
                col = wd[6]
            elif x <= 8:
                col = wd[5]
            else:
                col = wd[4]
            put(img, x, y, col)
        # Front cheek ridge at y=11..12
        put(img, x, 11, wd[6] if x <= 7 else wd[5])
        put(img, x, 12, wd[2])
        # Front vertical face of left tall cheek (y=13..22)
        for y in range(13, 23):
            if x == 5:
                col = wd[4]
            elif x == 7 and y % 3 == 0:
                col = wd[2]  # oak grain
            elif x <= 8:
                col = wd[3]
            else:
                col = wd[2]
            put(img, x, y, col)
        put(img, x, 23, wd[0])

    # Right tall cheek: inner wall at x=37..38 catches top-left light above sunken cushion!
    vline(img, 37, 3, 15, wd[0])
    vline(img, 37, 16, 23, wd[0])
    vline(img, 43, 4, 23, wd[0])
    for x in range(38, 43):
        put(img, x, 3, wd[0])
        # Top plane of right tall cheek (y=4..11)
        for y in range(4, 12):
            if x == 38:
                col = wd[5]  # lit inner-left edge
            elif x <= 40:
                col = wd[4]
            else:
                col = wd[3]
            put(img, x, y, col)
        put(img, x, 11, wd[5] if x <= 40 else wd[4])
        put(img, x, 12, wd[1])
        # Front vertical face of right tall cheek (y=13..22, shaded darker on right)
        for y in range(13, 23):
            if x == 38:
                col = wd[3]
            elif x <= 40:
                col = wd[2]
            else:
                col = wd[1]
            put(img, x, y, col)
        put(img, x, 23, wd[0])

    # Lit inner cheek wall strip at x=37..38 above cushion (y=5..13)
    for y in range(5, 14):
        put(img, 37, y, wd[0])
        put(img, 38, y, wd[5] if y <= 10 else wd[4])

    # 7. Gleaming brass rail across the front (x=6..41, y=18..20) with end & center brackets
    # End mounting plates bolted to front of tall oak cheeks
    for bx in (6, 7, 8):
        put(img, bx, 17, ylw[0])
        put(img, bx, 21, ylw[0])
    put(img, 7, 17, ylw[5])
    for bx in (39, 40, 41):
        put(img, bx, 17, ylw[0])
        put(img, bx, 21, ylw[0])
    put(img, 40, 17, ylw[4])

    # Center brass stanchion post (x=23..24, y=20..22)
    put(img, 23, 21, ylw[4])
    put(img, 24, 21, ylw[2])
    put(img, 23, 22, ylw[0])
    put(img, 24, 22, ylw[0])

    # Horizontal brass rail bar spanning front
    put(img, 5, 19, ylw[0])
    put(img, 42, 19, ylw[0])
    for x in range(6, 42):
        put(img, x, 18, ylw[0])
        if 8 <= x <= 13 or 21 <= x <= 23:
            bar_c = ylw[5]
        elif 14 <= x <= 20 or 24 <= x <= 30:
            bar_c = ylw[4]
        elif 31 <= x <= 36 or x in (6, 7):
            bar_c = ylw[3]
        else:
            bar_c = ylw[2]
        put(img, x, 19, bar_c)
        put(img, x, 20, ylw[0] if x not in (9, 10, 22) else ylw[1])

    return img


def draw_frying_pan_sledge() -> Image.Image:
    """48x32 px: A broad black frying pan lies bowl-up across two red wooden runners,
    its thick handle projecting over the low front crossbar."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    red = PAL["red"]
    kur = PAL["kuro"]
    ink = PAL["ink"]
    pav = PAL["pavement"]
    wd = PAL["wood"]

    # 1. Soft opaque contact shadows under both runners and under projecting handle tip
    for rx1, rx2 in ((5, 12), (35, 42)):
        hline(img, rx1, rx2, 28, ink[0])
        hline(img, rx1 + 1, rx2 - 1, 29, pav[0])
    # Ambient shadow beneath pan & crossbar and handle drop shadow on ground
    hline(img, 12, 35, 26, pav[0])
    hline(img, 21, 28, 30, ink[0])
    hline(img, 22, 27, 31, pav[0])

    # 2. Rear wooden tie-bar peeking behind pan top + Two red wooden runners (left x=5..11, right x=36..42)
    # Rear crossbar hint between back ends of runners (y=4..6)
    hline(img, 10, 37, 4, red[0])
    hline(img, 10, 37, 5, red[2])
    hline(img, 10, 37, 6, red[1])

    def draw_runner(x1: int, x2: int, is_left: bool) -> None:
        # Runs from back y=3 to upturned curved front sled nose y=28
        hline(img, x1 + 1, x2 - 1, 3, red[0])
        for y in range(4, 28):
            # Front sled nose tapers by 1px at y=27
            lx = x1 + (1 if (y == 27 and is_left) else 0)
            rx = x2 - (1 if (y == 27 and not is_left) else 0)
            put(img, lx, y, red[0])
            put(img, rx, y, red[0])

            for x in range(lx + 1, rx):
                # Top surface of runner (y=4..23), upturned front nose crest at y=23..24, front vertical nose y=25..27
                if y <= 22:
                    if x == lx + 1:
                        c = red[5] if (is_left and y >= 18) else red[4]
                    elif x <= rx - 2:
                        c = red[3] if is_left else red[3]
                    else:
                        c = red[2]
                    # Cast shadow directly under the broad frying pan (y=7..19)
                    if 7 <= y <= 19:
                        c = red[1] if x >= rx - 2 else red[2]
                elif y in (23, 24):
                    # Upturned front ski curve catching top-left light
                    c = red[5] if (x == lx + 1 and is_left) else (red[4] if x <= rx - 2 else red[3])
                elif y == 25:
                    c = red[3] if x <= lx + 2 else red[2]
                else:
                    c = red[1]
                put(img, x, y, c)
        hline(img, x1 + 1, x2 - 1, 28, red[0])

    draw_runner(5, 11, True)
    draw_runner(36, 42, False)

    # 3. Low front crossbar connecting the two red runners (x=8..39, y=22..25)
    hline(img, 9, 38, 22, red[0])
    for x in range(9, 39):
        # Joinery mortise lines at x=11 and x=36 where crossbar meets runners
        if x in (11, 36):
            put(img, x, 23, red[1])
            put(img, x, 24, red[0])
        else:
            top_c = red[5] if 12 <= x <= 17 else (red[4] if x <= 30 else red[3])
            front_c = red[3] if x <= 20 else red[2]
            # Wood grain fleck
            if x in (15, 31):
                top_c = red[3]
            put(img, x, 23, top_c)
            put(img, x, 24, front_c)
        put(img, x, 25, red[0])

    # 4. Broad black frying pan lying bowl-up across both red runners (x=7..40, y=1..21)
    cx = 23.5
    cy_rim = 9.5
    rx_out = 16.8
    ry_out = 7.8

    rx_in = 14.5
    ry_in = 5.8

    cy_floor = 11.3
    rx_fl = 11.4
    ry_fl = 4.2

    # First draw curved front exterior belly/wall of the skillet (below rim equator y=10..21)
    cy_belly = 13.4
    rx_belly = 16.3
    ry_belly = 7.8
    for y in range(10, 22):
        if y <= 13:
            bx1, bx2 = 7, 40
        else:
            dy = (y - cy_belly) / ry_belly
            if abs(dy) > 1.0:
                continue
            dx = rx_belly * math.sqrt(max(0.0, 1.0 - dy * dy))
            bx1 = int(math.ceil(cx - dx))
            bx2 = int(math.floor(cx + dx))

        for x in range(bx1, bx2 + 1):
            if x in (bx1, bx2) or y == 21:
                put(img, x, y, kur[0])
                continue
            # Check if next row shrinks past x (bottom outline of curved belly)
            dy_next = ((y + 1) - cy_belly) / ry_belly
            if dy_next > 1.0:
                is_bot_edge = True
            else:
                dx_next = rx_belly * math.sqrt(max(0.0, 1.0 - dy_next * dy_next))
                nx1 = int(math.ceil(cx - dx_next))
                nx2 = int(math.floor(cx + dx_next))
                is_bot_edge = x < nx1 or x > nx2

            if is_bot_edge:
                put(img, x, y, kur[0])
            else:
                # Cylindrical top-left lit shading across curved cast-iron exterior wall
                rel = (x - bx1) / max(1, (bx2 - bx1))
                if rel < 0.14:
                    c = kur[2]
                elif rel < 0.34:
                    c = kur[4] if y <= 18 else kur[3]
                elif rel < 0.58:
                    c = kur[2]
                elif rel < 0.82:
                    c = kur[1]
                else:
                    c = kur[0] if y >= 18 else kur[1]
                put(img, x, y, c)

    # Small rope/iron lashing brackets securing pan sides onto the two red runners
    for lx in (6, 7):
        put(img, lx, 12, wd[0])
        put(img, lx, 13, wd[4])
        put(img, lx, 14, wd[0])
    for rx_l in (40, 41):
        put(img, rx_l, 12, wd[0])
        put(img, rx_l, 13, wd[3])
        put(img, rx_l, 14, wd[0])

    # Now draw the open bowl-up top plane (outer rim + concave inner wall + flat dark cooking floor)
    for y in range(2, 18):
        dy_o = (y - cy_rim) / ry_out
        if abs(dy_o) > 1.0:
            continue
        dx_o = rx_out * math.sqrt(max(0.0, 1.0 - dy_o * dy_o))
        ox1 = int(math.ceil(cx - dx_o))
        ox2 = int(math.floor(cx + dx_o))

        # Subtle cast-iron pour spout lips at y=9..10 on left & right rims
        if y in (9, 10):
            ox1 -= 1
            ox2 += 1

        for x in range(ox1, ox2 + 1):
            # Test outer outline boundary
            is_outer_edge = x in (ox1, ox2) or y in (2, 17)
            if not is_outer_edge:
                for ny in (y - 1, y + 1):
                    dy_n = (ny - cy_rim) / ry_out
                    if abs(dy_n) > 1.0:
                        is_outer_edge = True
                        break
                    dx_n = rx_out * math.sqrt(max(0.0, 1.0 - dy_n * dy_n))
                    nx1 = int(math.ceil(cx - dx_n)) - (1 if ny in (9, 10) else 0)
                    nx2 = int(math.floor(cx + dx_n)) + (1 if ny in (9, 10) else 0)
                    if x < nx1 or x > nx2:
                        is_outer_edge = True
                        break

            # Test whether pixel lies inside concave bowl opening
            norm_in = ((x - cx) / rx_in) ** 2 + ((y - cy_rim) / ry_in) ** 2

            if is_outer_edge:
                # Top-left outer silhouette stays dark kuro[0] (Rule 2 outline)
                put(img, x, y, kur[0])
            elif norm_in >= 1.0:
                # Thick cast-iron top rim lip! Bright metallic highlight on top-left & front-left lip
                angle_score = (cx - x) / rx_out + (cy_rim - y) / ry_out
                if y >= 15 and 13 <= x <= 26:
                    c = kur[5]  # bright front rim lip catching overhead light
                elif angle_score > 0.45:
                    c = kur[6] if y <= 8 else kur[5]
                elif angle_score > -0.15:
                    c = kur[4]
                else:
                    c = kur[3]
                put(img, x, y, c)
            else:
                # Inside the concave skillet bowl ("bowl-up")
                # 1px crisp dark inner rim drop on upper-left; soft metallic inner lip on right
                norm_in_inset = ((x - cx) / (rx_in - 1.0)) ** 2 + ((y - cy_rim) / (ry_in - 0.8)) ** 2
                norm_fl = ((x - cx) / rx_fl) ** 2 + ((y - cy_floor) / ry_fl) ** 2

                if norm_in_inset >= 1.0 and y <= 14:
                    put(img, x, y, kur[0] if x < 28 else kur[2])
                elif norm_fl < 1.0:
                    # Flat seasoned black cooking floor inside pan
                    norm_fl_edge = ((x - cx) / (rx_fl - 1.1)) ** 2 + ((y - cy_floor) / (ry_fl - 0.8)) ** 2
                    if norm_fl_edge >= 1.0 and (x < 25 or y < 10):
                        c = kur[0]  # inner wall-to-floor crease
                    elif 23 <= x <= 32 and 10 <= y <= 13 and (x + y) % 3 != 0:
                        c = kur[2]  # subtle seasoned cast-iron sheen on flat floor
                    elif 26 <= x <= 30 and y in (11, 12):
                        c = kur[3]
                    else:
                        c = kur[1]
                    put(img, x, y, c)
                else:
                    # Sloping concave inner side wall of the pan:
                    # Upper-left inner wall is in deep shadow; inner right wall catches top-left light!
                    if x < 21:
                        c = kur[0] if y <= 8 else kur[1]
                    elif x < 27:
                        c = kur[1] if y <= 7 else kur[2]
                    elif x < 33:
                        c = kur[3] if 6 <= y <= 12 else kur[2]
                    else:
                        c = kur[4] if 7 <= y <= 11 else kur[3]
                    put(img, x, y, c)

    # 5. Cast drop-shadow from the elevated handle onto the red low front crossbar (x=27..29, y=22..25)
    # Offset right of the handle because light comes from top-left -> proves handle projects OVER crossbar!
    for sy in (23, 24):
        put(img, 27, sy, red[1])
        put(img, 28, sy, red[1])
        put(img, 29, sy, red[2])

    # 6. Thick cast-iron handle projecting forward from upper front pan rim OVER the low front crossbar
    # Spans y=15..30, x=20..27 (flared neck at rim y=15..18 -> thick 6px shaft y=19..25 -> rounded paddle tip y=26..30)
    for y in range(15, 31):
        if y in (15, 16):
            hx1, hx2 = 19, 28
        elif y in (17, 18):
            hx1, hx2 = 20, 27
        elif 19 <= y <= 25:
            hx1, hx2 = 21, 26
        elif 26 <= y <= 28:
            hx1, hx2 = 20, 27
        elif y == 29:
            hx1, hx2 = 21, 26
        else:
            hx1, hx2 = 22, 25

        for x in range(hx1, hx2 + 1):
            # Hanging teardrop eyelet hole near the handle tip (x=23..24, y=26..27)
            if x in (23, 24) and y in (26, 27):
                put(img, x, y, kur[0] if y == 26 else pav[0])
                continue

            if x in (hx1, hx2) or y == 30:
                put(img, x, y, kur[0])
            elif y == 29:
                # 3D front thickness lip of the thick cast-iron handle tip
                put(img, x, y, kur[1] if x >= 24 else kur[2])
            elif y == 15:
                # Seamless forged transition into pan's bright front rim
                put(img, x, y, kur[5] if x <= 23 else kur[4])
            else:
                # Thick 3D handle top surface + right vertical bevel
                if x == hx1 + 1:
                    c = kur[6] if 17 <= y <= 24 else kur[5]
                elif x == hx1 + 2:
                    c = kur[4]
                elif x <= hx2 - 2:
                    c = kur[3]
                else:
                    c = kur[2]  # shaded right bevel thickness
                put(img, x, y, c)

    # Crisp dark rim around the handle eyelet
    for ex, ey in ((22, 26), (25, 26), (22, 27), (25, 27), (23, 25), (24, 25), (23, 28), (24, 28)):
        if (ex, ey) in ((23, 28), (24, 28)):
            put(img, ex, ey, kur[4])  # lit inner bottom lip of hanging hole
        else:
            put(img, ex, ey, kur[1])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-camp-ribbed-straw-mattress", (32, 48), draw_ribbed_straw_mattress),
        ("fa-camp-sunken-wagon-seat", (48, 32), draw_sunken_wagon_seat),
        ("fa-camp-frying-pan-sledge", (48, 32), draw_frying_pan_sledge),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()