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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def pset(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        pset(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        pset(img, x, y, color)


def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, color)


def validate_sprite(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{name}: pixel {idx} has non-binary alpha {a}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(f"{name}: pixel {idx} RGB {(r, g, b)} not in palette")


def draw_rocking_chair():
    """fa-lodge-rocking-chair: 32x48 px.
    High willow rocking chair with broad woven back, green seat pad,
    and two curved runners extending visibly beyond the front legs.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    ink = PAL["ink"]
    cedar = PAL["cedar"]
    straw = PAL["straw"]
    green = PAL["green"]
    wood = PAL["wood"]

    # 1. Opaque soft contact shadow under chair & forward-extending runners
    hline(img, 8, 23, 38, ink[1])
    fill_rect(img, 7, 39, 24, 41, ink[0])
    hline(img, 8, 23, 42, ink[1])
    pset(img, 7, 39, ink[1])
    pset(img, 24, 39, ink[1])
    pset(img, 7, 41, ink[1])
    pset(img, 24, 41, ink[1])

    # Left & right runner ground shadows
    fill_rect(img, 4, 43, 8, 45, ink[0])
    hline(img, 4, 7, 46, ink[1])
    pset(img, 3, 44, ink[1])
    pset(img, 3, 45, ink[1])

    fill_rect(img, 23, 43, 27, 45, ink[0])
    hline(img, 24, 27, 46, ink[1])
    pset(img, 28, 44, ink[1])
    pset(img, 28, 45, ink[1])

    # 2. Rear upturned runner tails & rear legs
    # Left rear runner tail peeking behind front leg
    pset(img, 4, 35, wood[0])
    pset(img, 5, 35, wood[0])
    pset(img, 4, 36, wood[0])
    pset(img, 5, 36, wood[5])
    pset(img, 6, 36, wood[0])
    hline(img, 5, 8, 37, wood[3])
    pset(img, 5, 37, wood[0])
    hline(img, 6, 8, 38, wood[2])
    pset(img, 6, 38, wood[0])

    # Right rear runner tail
    pset(img, 26, 35, wood[0])
    pset(img, 27, 35, wood[0])
    pset(img, 25, 36, wood[0])
    pset(img, 26, 36, wood[3])
    pset(img, 27, 36, wood[0])
    hline(img, 23, 26, 37, wood[2])
    pset(img, 26, 37, wood[0])
    hline(img, 23, 25, 38, wood[1])
    pset(img, 25, 38, wood[0])

    # Back legs (inward behind front legs)
    for y in range(33, 39):
        pset(img, 8, y, cedar[0])
        pset(img, 9, y, cedar[2])
        pset(img, 10, y, cedar[0])
        pset(img, 21, y, cedar[0])
        pset(img, 22, y, cedar[1])
        pset(img, 23, y, cedar[0])

    # 3. High broad woven willow back (y=1..23, up to 24px wide at shoulders)
    back_span = {}
    back_span[1] = (11, 20)
    back_span[2] = (8, 23)
    back_span[3] = (6, 25)
    back_span[4] = (5, 26)
    for y in range(5, 16):
        back_span[y] = (4, 27)
    for y in range(16, 20):
        back_span[y] = (5, 26)
    for y in range(20, 24):
        back_span[y] = (6, 25)

    # Woven wicker interior panel
    for y in range(4, 23):
        lx, rx = back_span[y]
        ix0, ix1 = lx + 3, rx - 3
        for x in range(ix0, ix1 + 1):
            # Basketweave 2x1 alternating warp/weft with top-left lighting
            cell = ((x // 2) + y) % 2
            ridge = (x % 2 == 0) if cell == 0 else ((y + x) % 2 == 0)
            dist = (x - 7) * 0.14 + (y - 4) * 0.13
            base = 4 - int(dist)
            shade = base + (1 if ridge else 0)
            if x == ix0 or y == 4:
                shade = min(shade, 2)
            if y >= 20:
                shade = min(shade, 1)
            shade = max(1, min(5, shade))
            pset(img, x, y, straw[shade])

    # Decorative bent-willow inner arch twig near crest
    for x in range(8, 24):
        ay = 6 if 11 <= x <= 20 else 7
        pset(img, x, ay, cedar[4] if x < 17 else cedar[3])
        pset(img, x, ay + 1, straw[1])

    # Thick bent-willow outer arch & side poles
    hline(img, 11, 20, 1, cedar[0])
    for x in range(8, 24):
        if x in (8, 9, 10, 21, 22, 23):
            pset(img, x, 2, cedar[0])
        else:
            pset(img, x, 2, cedar[6] if x <= 16 else cedar[5])
    for x in range(6, 26):
        if x in (6, 7, 24, 25):
            pset(img, x, 3, cedar[0])
        elif x <= 14:
            pset(img, x, 3, cedar[6])
        elif x <= 20:
            pset(img, x, 3, cedar[5])
        else:
            pset(img, x, 3, cedar[4])
    for x in range(5, 27):
        if x in (5, 26):
            pset(img, x, 4, cedar[0])
        elif x in (6, 7):
            pset(img, x, 4, cedar[6])
        elif x in (24, 25):
            pset(img, x, 4, cedar[3])
        else:
            pset(img, x, 4, cedar[3] if x <= 16 else cedar[2])

    for y in range(5, 23):
        lx, rx = back_span[y]
        # Left willow bundle
        pset(img, lx, y, cedar[0])
        if y in (8, 13, 18):
            pset(img, lx + 1, y, cedar[4])
            pset(img, lx + 2, y, cedar[1])
        else:
            pset(img, lx + 1, y, cedar[6] if y < 13 else cedar[5])
            pset(img, lx + 2, y, cedar[3] if y < 15 else cedar[2])
        # Right willow bundle
        if y in (8, 13, 18):
            pset(img, rx - 2, y, cedar[2])
            pset(img, rx - 1, y, cedar[1])
        else:
            pset(img, rx - 2, y, cedar[4] if y < 13 else cedar[3])
            pset(img, rx - 1, y, cedar[2] if y < 15 else cedar[1])
        pset(img, rx, y, cedar[0])

    # 4. Willow seat apron, stretcher rungs, and front legs
    hline(img, 6, 25, 32, cedar[3])
    hline(img, 7, 14, 32, cedar[4])
    hline(img, 20, 24, 32, cedar[2])
    pset(img, 6, 32, cedar[0])
    pset(img, 25, 32, cedar[0])
    hline(img, 6, 25, 33, cedar[0])

    # Front horizontal stretcher spindle
    hline(img, 9, 22, 35, cedar[0])
    for x in range(9, 23):
        pset(img, x, 36, cedar[5] if x < 14 else (cedar[4] if x < 19 else cedar[3]))
    hline(img, 9, 22, 37, cedar[0])

    # Left front leg (x=5..8, y=33..39)
    for y in range(33, 40):
        pset(img, 5, y, cedar[0])
        pset(img, 6, y, cedar[5] if y < 37 else cedar[4])
        pset(img, 7, y, cedar[3] if y < 37 else cedar[2])
        if y not in (36,):
            pset(img, 8, y, cedar[0])

    # Right front leg (x=23..26, y=33..39)
    for y in range(33, 40):
        if y not in (36,):
            pset(img, 23, y, cedar[0])
        pset(img, 24, y, cedar[4] if y < 36 else cedar[3])
        pset(img, 25, y, cedar[2] if y < 36 else cedar[1])
        pset(img, 26, y, cedar[0])

    # 5. Lush green seat pad (3/4 top plane y=21..29 + thick front bolster y=30..31)
    hline(img, 7, 24, 21, green[0])
    for y in range(22, 30):
        pset(img, 6, y, green[0])
        pset(img, 25, y, green[0])
        for x in range(7, 25):
            if y == 22:
                c = green[2] if x < 19 else green[1]
            elif y == 29:
                c = green[4] if x < 15 else (green[3] if x < 21 else green[2])
            else:
                if x <= 7:
                    c = green[2]
                elif x <= 14 and 23 <= y <= 26:
                    c = green[5] if (9 <= x <= 13 and 24 <= y <= 25) else green[4]
                elif x <= 17:
                    c = green[4] if y <= 27 else green[3]
                elif x <= 21:
                    c = green[3]
                else:
                    c = green[2] if x <= 23 else green[1]
            pset(img, x, y, c)

    # Tufted button dimples on green seat pad
    for tx, ty, hi in ((11, 25, green[5]), (19, 25, green[4])):
        pset(img, tx, ty, green[1])
        pset(img, tx + 1, ty, green[2])
        pset(img, tx + 1, ty + 1, hi)

    # Front thickness of green seat cushion
    pset(img, 6, 30, green[0])
    for x in range(7, 25):
        pset(img, x, 30, green[2] if x < 15 else green[1])
    pset(img, 25, 30, green[0])
    hline(img, 7, 24, 31, green[0])

    # 6. Bent-willow armrests & front support spindles
    # Left arm support spindle & curved brace
    for y in range(27, 32):
        pset(img, 4, y, cedar[0])
        pset(img, 5, y, cedar[5] if y < 30 else cedar[4])
        pset(img, 6, y, cedar[0])
    pset(img, 6, 28, cedar[2])
    pset(img, 7, 29, cedar[0])

    # Right arm support spindle
    for y in range(27, 32):
        pset(img, 25, y, cedar[0])
        pset(img, 26, y, cedar[3] if y < 30 else cedar[2])
        pset(img, 27, y, cedar[0])

    # Left armrest top plane (y=17..27)
    for y in range(17, 20):
        pset(img, 3, y, cedar[0])
        pset(img, 4, y, cedar[6])
        pset(img, 5, y, cedar[4])
        pset(img, 6, y, cedar[0])
    for y in range(20, 26):
        pset(img, 2, y, cedar[0])
        pset(img, 3, y, cedar[6])
        pset(img, 4, y, cedar[5])
        pset(img, 5, y, cedar[3])
        pset(img, 6, y, cedar[0])
    pset(img, 2, 26, cedar[0])
    pset(img, 3, 26, cedar[5])
    pset(img, 4, 26, cedar[4])
    pset(img, 5, 26, cedar[2])
    pset(img, 6, 26, cedar[0])
    hline(img, 3, 5, 27, cedar[0])

    # Right armrest top plane (y=17..27)
    for y in range(17, 20):
        pset(img, 25, y, cedar[0])
        pset(img, 26, y, cedar[5])
        pset(img, 27, y, cedar[3])
        pset(img, 28, y, cedar[0])
    for y in range(20, 26):
        pset(img, 25, y, cedar[0])
        pset(img, 26, y, cedar[5])
        pset(img, 27, y, cedar[4])
        pset(img, 28, y, cedar[2])
        pset(img, 29, y, cedar[0])
    pset(img, 25, 26, cedar[0])
    pset(img, 26, 26, cedar[4])
    pset(img, 27, 26, cedar[3])
    pset(img, 28, 26, cedar[1])
    pset(img, 29, 26, cedar[0])
    hline(img, 26, 28, 27, cedar[0])

    # 7. Two curved wooden runners extending visibly beyond the front legs (y=39..45)
    left_runner = {
        39: [(5, 0), (6, 5), (7, 4), (8, 0)],
        40: [(5, 0), (6, 6), (7, 4), (8, 0)],
        41: [(3, 0), (4, 0), (5, 0), (6, 6), (7, 4), (8, 0)],
        42: [(2, 0), (3, 6), (4, 5), (5, 0), (6, 6), (7, 3), (8, 0)],
        43: [(2, 0), (3, 6), (4, 5), (5, 6), (6, 5), (7, 2), (8, 0)],
        44: [(3, 0), (4, 4), (5, 5), (6, 3), (7, 1), (8, 0)],
        45: [(4, 0), (5, 2), (6, 1), (7, 0)],
        46: [(5, 0), (6, 0)],
    }
    for y, row in left_runner.items():
        for x, idx in row:
            pset(img, x, y, wood[idx])

    right_runner = {
        39: [(23, 0), (24, 4), (25, 3), (26, 0)],
        40: [(23, 0), (24, 5), (25, 3), (26, 0)],
        41: [(23, 0), (24, 5), (25, 3), (26, 0), (27, 0), (28, 0)],
        42: [(23, 0), (24, 5), (25, 3), (26, 0), (27, 5), (28, 4), (29, 0)],
        43: [(23, 0), (24, 3), (25, 5), (26, 5), (27, 5), (28, 3), (29, 0)],
        44: [(23, 0), (24, 2), (25, 3), (26, 4), (27, 2), (28, 0)],
        45: [(24, 0), (25, 1), (26, 2), (27, 0)],
        46: [(25, 0), (26, 0)],
    }
    for y, row in right_runner.items():
        for x, idx in row:
            pset(img, x, y, wood[idx])

    return img


def draw_berry(img, cx, cy, lit=True):
    maple = PAL["maple"]
    red = PAL["red"]
    pset(img, cx - 1, cy - 1, red[5] if lit else red[4])
    pset(img, cx, cy - 1, red[3] if lit else maple[4])
    pset(img, cx + 1, cy - 1, maple[2])
    pset(img, cx - 1, cy, red[3] if lit else maple[3])
    pset(img, cx, cy, red[2] if lit else maple[3])
    pset(img, cx + 1, cy, maple[1])
    pset(img, cx - 1, cy + 1, maple[2])
    pset(img, cx, cy + 1, maple[1])
    pset(img, cx + 1, cy + 1, maple[0])


def draw_berry_riddle():
    """fa-lodge-berry-riddle: 32x32 px.
    Shallow sloping sieve resting on wedge-shaped feet, with a bank of crimson
    berries across its upper mesh and a narrow wooden discharge lip projecting in front.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]
    maple = PAL["maple"]
    red = PAL["red"]

    # 1. Opaque contact shadow under wedge feet & projecting lip
    fill_rect(img, 4, 27, 27, 28, ink[0])
    hline(img, 5, 8, 29, ink[1])
    hline(img, 23, 26, 29, ink[1])
    hline(img, 12, 19, 29, ink[1])
    pset(img, 3, 28, ink[1])
    pset(img, 28, 28, ink[1])
    hline(img, 9, 22, 26, ink[0])
    hline(img, 10, 21, 28, ink[1])

    # 2. Rear wedge risers & front wedge-shaped feet
    # Rear elevated wedge heels peeking behind sloping tray corners
    for y in range(8, 19):
        pset(img, 2, y, wood[0])
        pset(img, 3, y, wood[4] if y < 14 else wood[3])
        pset(img, 28, y, wood[2] if y < 14 else wood[1])
        pset(img, 29, y, wood[0])
    pset(img, 3, 7, wood[0])
    pset(img, 28, 7, wood[0])

    # Under-tray shadow bar between wedge feet
    fill_rect(img, 9, 21, 22, 25, ink[0])

    # Left front wedge-shaped foot (wide at top y=21, tapering diagonally to narrow foot at y=28)
    left_wedge = {
        21: [(3, 0), (4, 5), (5, 5), (6, 4), (7, 3), (8, 2), (9, 1), (10, 0)],
        22: [(3, 0), (4, 5), (5, 4), (6, 4), (7, 3), (8, 2), (9, 0)],
        23: [(3, 0), (4, 5), (5, 4), (6, 3), (7, 2), (8, 1), (9, 0)],
        24: [(3, 0), (4, 5), (5, 4), (6, 3), (7, 1), (8, 0)],
        25: [(4, 0), (5, 4), (6, 3), (7, 1), (8, 0)],
        26: [(4, 0), (5, 4), (6, 2), (7, 0)],
        27: [(4, 0), (5, 3), (6, 1), (7, 0)],
        28: [(4, 0), (5, 0), (6, 0)],
    }
    for y, row in left_wedge.items():
        for x, idx in row:
            pset(img, x, y, wood[idx])

    # Right front wedge-shaped foot (diagonal inner wedge bevel catches top-left light)
    right_wedge = {
        21: [(21, 0), (22, 5), (23, 4), (24, 3), (25, 2), (26, 2), (27, 1), (28, 0)],
        22: [(22, 0), (23, 5), (24, 4), (25, 2), (26, 2), (27, 1), (28, 0)],
        23: [(22, 0), (23, 5), (24, 3), (25, 2), (26, 1), (27, 1), (28, 0)],
        24: [(23, 0), (24, 5), (25, 3), (26, 2), (27, 1), (28, 0)],
        25: [(23, 0), (24, 4), (25, 2), (26, 1), (27, 0)],
        26: [(24, 0), (25, 4), (26, 2), (27, 0)],
        27: [(24, 0), (25, 3), (26, 1), (27, 0)],
        28: [(25, 0), (26, 0), (27, 0)],
    }
    for y, row in right_wedge.items():
        for x, idx in row:
            pset(img, x, y, wood[idx])

    # 3. Sloping interior wire mesh screen (x=6..25, y=5..17)
    for y in range(5, 18):
        for x in range(6, 26):
            if (x + y) % 2 == 0:
                if x <= 7:
                    c = steel[2]
                elif x <= 17 and y >= 12:
                    c = steel[5] if (x % 4 == 0 and y % 2 == 0) else steel[4]
                elif x <= 21:
                    c = steel[3]
                else:
                    c = steel[2]
            else:
                c = steel[0] if (x <= 7 or x >= 23) else steel[1]
            pset(img, x, y, c)

    # 4. Bank of crimson berries across the upper mesh (x=6..25, y=5..13)
    berry_bottom = {
        6: 12, 7: 12, 8: 13, 9: 13, 10: 12,
        11: 12, 12: 13, 13: 13, 14: 13, 15: 12,
        16: 12, 17: 13, 18: 12, 19: 12, 20: 11,
        21: 12, 22: 12, 23: 12, 24: 11, 25: 11,
    }
    for x, by in berry_bottom.items():
        pset(img, x, by + 1, steel[0])
        for y in range(5, by + 1):
            pset(img, x, y, maple[0] if y == by else maple[1])

    berry_centers = [
        (7, 6, True), (10, 6, True), (13, 6, True), (16, 6, True), (19, 6, False), (22, 6, False), (24, 6, False),
        (8, 8, True), (11, 8, True), (14, 8, True), (17, 8, True), (20, 8, False), (23, 8, False),
        (7, 10, True), (10, 10, True), (13, 10, True), (16, 10, True), (19, 10, False), (22, 10, False), (24, 10, False),
        (9, 12, True), (13, 12, True), (17, 12, False), (21, 11, False),
    ]
    for cx, cy, lit in berry_centers:
        draw_berry(img, cx, cy, lit=lit)

    # Re-outline bottom edge of berry bank softly with crimson darks
    for x, by in berry_bottom.items():
        if img.getpixel((x, by)) == steel[0]:
            pset(img, x, by, maple[0])

    # Loose rolling berries on lower mesh
    pset(img, 10, 15, red[5])
    pset(img, 11, 15, red[3])
    pset(img, 10, 16, maple[2])
    pset(img, 11, 16, maple[0])

    pset(img, 16, 15, red[4])
    pset(img, 17, 15, maple[3])
    pset(img, 16, 16, maple[2])
    pset(img, 17, 16, maple[0])

    # 5. Shallow sloping wooden sieve frame (cedar ramp)
    # Elevated back bar (y=3..5)
    hline(img, 4, 27, 3, cedar[0])
    pset(img, 4, 4, cedar[0])
    for x in range(5, 27):
        pset(img, x, 4, cedar[6] if x < 14 else (cedar[5] if x < 22 else cedar[4]))
    pset(img, 27, 4, cedar[0])
    for x in range(6, 26):
        pset(img, x, 5, cedar[2] if x < 17 else cedar[1])

    # Sloping side walls widening slightly toward front (y=5..18)
    for y in range(5, 19):
        lx = 4 if y < 10 else 3
        rx = 27 if y < 10 else 28
        # Left rail
        pset(img, lx, y, cedar[0])
        pset(img, lx + 1, y, cedar[6] if y < 13 else cedar[5])
        pset(img, lx + 2, y, cedar[5] if y < 11 else cedar[4])
        if y >= 12 and lx == 3:
            pset(img, 6, y, cedar[1])
        # Right rail (with 1px lit inner wall below berries)
        if y >= 12:
            pset(img, 25, y, cedar[4] if y < 16 else cedar[3])
        pset(img, rx - 2, y, cedar[4] if y < 13 else cedar[3])
        pset(img, rx - 1, y, cedar[3] if y < 13 else cedar[2])
        pset(img, rx, y, cedar[0])

    # Shallow front wooden wall left & right of central discharge opening (y=18..21)
    # Left front wall (x=3..10)
    pset(img, 3, 18, cedar[0])
    hline(img, 4, 10, 18, cedar[5])
    pset(img, 3, 19, cedar[0])
    hline(img, 4, 9, 19, cedar[3])
    pset(img, 10, 19, cedar[1])
    pset(img, 3, 20, cedar[0])
    hline(img, 4, 9, 20, cedar[2])
    pset(img, 10, 20, cedar[1])
    hline(img, 3, 10, 21, cedar[0])

    # Right front wall (x=21..28)
    hline(img, 21, 27, 18, cedar[4])
    pset(img, 28, 18, cedar[0])
    hline(img, 21, 27, 19, cedar[2])
    pset(img, 28, 19, cedar[0])
    hline(img, 21, 27, 20, cedar[1])
    pset(img, 28, 20, cedar[0])
    hline(img, 21, 28, 21, cedar[0])

    # 6. Narrow wooden discharge lip projecting in front (x=11..20, y=17..24)
    for y in range(17, 24):
        # Left raised lip curb
        if y >= 18:
            pset(img, 11, y, cedar[0])
        pset(img, 12, y, cedar[6] if y < 22 else cedar[4])
        # Right raised lip curb
        pset(img, 19, y, cedar[4] if y < 22 else cedar[2])
        if y >= 18:
            pset(img, 20, y, cedar[0])

    # Smooth wooden discharge chute bed (x=13..18, y=17..22)
    for y in range(17, 23):
        pset(img, 13, y, cedar[2])
        pset(img, 14, y, cedar[5])
        pset(img, 15, y, cedar[5])
        pset(img, 16, y, cedar[5] if y < 21 else cedar[4])
        pset(img, 17, y, cedar[4])
        pset(img, 18, y, cedar[3])

    # One crimson berry rolling out onto the wooden discharge lip
    pset(img, 15, 18, red[5])
    pset(img, 16, 18, red[3])
    pset(img, 15, 19, maple[2])
    pset(img, 16, 19, maple[0])

    # Front projecting lip thickness & crisp outline (y=23..24)
    for x in range(12, 20):
        pset(img, x, 23, cedar[3] if x < 16 else cedar[2])
    hline(img, 11, 20, 24, cedar[0])

    return img


def draw_field_panniers():
    """fa-lodge-field-panniers: 48x32 px.
    Two tall D-shaped wicker panniers sitting upright with a leather yoke sagging
    between them, their flat backs facing inward and their dark open mouths visible from above.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    straw = PAL["straw"]
    darkwood = PAL["darkwood"]
    wood = PAL["wood"]
    steel = PAL["steel"]

    # 1. Opaque D-shaped contact shadows beneath each pannier (air gap left open under sagging yoke)
    fill_rect(img, 5, 28, 18, 29, ink[0])
    hline(img, 7, 17, 30, ink[1])
    pset(img, 4, 28, ink[1])
    pset(img, 4, 29, ink[1])
    pset(img, 19, 28, ink[1])
    pset(img, 19, 29, ink[1])

    fill_rect(img, 29, 28, 42, 29, ink[0])
    hline(img, 30, 40, 30, ink[1])
    pset(img, 28, 28, ink[1])
    pset(img, 28, 29, ink[1])
    pset(img, 43, 28, ink[1])
    pset(img, 43, 29, ink[1])

    # D-curve profile helper for top mouth (y=2..12, flat inner edge on right/left)
    mouth_dx = {
        2: 10,
        3: 6,
        4: 3,
        5: 1,
        6: 0,
        7: 0,
        8: 0,
        9: 1,
        10: 3,
        11: 6,
        12: 10,
    }

    # 2. Left tall D-shaped wicker pannier (x=2..18, flat back facing right at x=18)
    # Tall upright body (y=7..29)
    left_body_bounds = {}
    for y in range(7, 19):
        left_body_bounds[y] = (2, 18)
    for y in range(19, 25):
        left_body_bounds[y] = (3, 18)
    left_body_bounds[25] = (4, 18)
    left_body_bounds[26] = (5, 18)
    left_body_bounds[27] = (7, 18)
    left_body_bounds[28] = (10, 17)
    left_body_bounds[29] = (12, 16)

    for y, (lx, rx) in left_body_bounds.items():
        for x in range(lx, rx + 1):
            # Check bottom outline
            is_bot = (y == 29) or (x < left_body_bounds.get(y + 1, (99, -1))[0]) or (x > left_body_bounds.get(y + 1, (99, -1))[1])
            if x == lx or x == rx or is_bot:
                pset(img, x, y, straw[0])
                continue

            # Cylindrical top-left lighting across curved outer belly -> flat inner corner
            if x <= 6:
                base = 4
            elif x <= 11:
                base = 3
            elif x <= 15:
                base = 2
            else:
                base = 1

            # Braided bottom base band
            is_near_bot = (y >= 26) or (x < left_body_bounds.get(y + 2, (99, -1))[0])
            if is_near_bot:
                twist = (x + y) % 2
                shade = min(5, max(1, base + twist))
            else:
                # Vertical wicker stakes + horizontal interwoven reed courses
                stake = (x in (5, 8, 11, 14, 16))
                reed = ((y + (x // 3)) % 2 == 0)
                if stake and (y % 2 == 0):
                    shade = min(5, base + 1)
                elif reed:
                    shade = min(5, base + 1)
                else:
                    shade = max(1, base)
                # Shadow directly under rolled top lip
                front_rim_y = 12 if x >= 12 else (11 if x >= 8 else (10 if x >= 5 else 9))
                if y == front_rim_y + 1:
                    shade = max(1, shade - 1)
            pset(img, x, y, straw[shade])

    # Left pannier D-shaped top rim & dark open mouth (y=2..12, flat inner back at x=18)
    for y in range(2, 13):
        lx = 2 + mouth_dx[y]
        rx = 17 if y in (2, 12) else 18
        for x in range(lx, rx + 1):
            prev_l = 2 + mouth_dx.get(y - 1, 99)
            next_l = 2 + mouth_dx.get(y + 1, 99)
            prev_r = (17 if (y - 1) in (2, 12) else 18) if y > 2 else -1
            next_r = (17 if (y + 1) in (2, 12) else 18) if y < 12 else -1

            is_outer = (y in (2, 12)) or (x == lx) or (x == rx) or (x < prev_l) or (x < next_l) or (x > prev_r) or (x > next_r)
            if is_outer:
                pset(img, x, y, straw[0])
                continue

            # Inner dark D-shaped open mouth cavity (y=4..10, flat right wall at x=15)
            in_lx = 4 + max(0, mouth_dx[y] - 1)
            in_rx = 15
            if 4 <= y <= 10 and in_lx <= x <= in_rx:
                if x == in_rx and y <= 7:
                    # Flat inner wall catching a sliver of top-left light before fading into depth
                    c = darkwood[3] if (y in (5, 7)) else darkwood[2]
                elif x >= 13 and y <= 8:
                    c = darkwood[1]
                else:
                    c = darkwood[0]
                pset(img, x, y, c)
            else:
                # 2px braided D-shaped wicker rim
                twist = (x + y) % 2
                if y <= 7 and x <= 13:
                    c = straw[5] if twist == 0 else straw[4]
                elif x >= 16:
                    c = straw[4] if y <= 8 else straw[3]
                else:
                    c = straw[4] if (x <= 10 and twist == 0) else straw[3]
                pset(img, x, y, c)

    # 3. Right tall D-shaped wicker pannier (x=29..45, flat back facing left at x=29)
    right_body_bounds = {}
    for y in range(7, 19):
        right_body_bounds[y] = (29, 45)
    for y in range(19, 25):
        right_body_bounds[y] = (29, 44)
    right_body_bounds[25] = (29, 43)
    right_body_bounds[26] = (29, 42)
    right_body_bounds[27] = (29, 40)
    right_body_bounds[28] = (30, 37)
    right_body_bounds[29] = (31, 35)

    for y, (lx, rx) in right_body_bounds.items():
        for x in range(lx, rx + 1):
            is_bot = (y == 29) or (x < right_body_bounds.get(y + 1, (99, -1))[0]) or (x > right_body_bounds.get(y + 1, (99, -1))[1])
            if x == lx or x == rx or is_bot:
                pset(img, x, y, straw[0])
                continue

            # Top-left lighting: bright near front-left flat corner, curving into shadow on right
            if x <= 34:
                base = 4
            elif x <= 38:
                base = 3
            elif x <= 41:
                base = 2
            else:
                base = 1

            is_near_bot = (y >= 26) or (x > right_body_bounds.get(y + 2, (99, -1))[1])
            if is_near_bot:
                twist = (x + y) % 2
                shade = min(5, max(1, base + twist))
            else:
                stake = (x in (31, 34, 37, 40, 42))
                reed = ((y + (x // 3)) % 2 == 0)
                if stake and (y % 2 == 0):
                    shade = min(5, base + 1)
                elif reed:
                    shade = min(5, base + 1)
                else:
                    shade = max(1, base)
                front_rim_y = 12 if x <= 35 else (11 if x <= 39 else (10 if x <= 42 else 9))
                if y == front_rim_y + 1:
                    shade = max(1, shade - 1)
                # Subtle cast shadow under right yoke strap mount
                if x in (30, 31) and 14 <= y <= 18:
                    shade = max(1, shade - 2)
            pset(img, x, y, straw[shade])

    # Right pannier D-shaped top rim & dark open mouth (y=2..12, flat inner back at x=29)
    for y in range(2, 13):
        lx = 30 if y in (2, 12) else 29
        rx = 45 - mouth_dx[y]
        for x in range(lx, rx + 1):
            prev_l = (30 if (y - 1) in (2, 12) else 29) if y > 2 else 99
            next_l = (30 if (y + 1) in (2, 12) else 29) if y < 12 else 99
            prev_r = 45 - mouth_dx.get(y - 1, 99)
            next_r = 45 - mouth_dx.get(y + 1, 99)

            is_outer = (y in (2, 12)) or (x == lx) or (x == rx) or (x < prev_l) or (x < next_l) or (x > prev_r) or (x > next_r)
            if is_outer:
                pset(img, x, y, straw[0])
                continue

            in_lx = 32
            in_rx = 43 - max(0, mouth_dx[y] - 1)
            if 4 <= y <= 10 and in_lx <= x <= in_rx:
                if x >= in_rx - 1 and y <= 8:
                    # Inner right curved wall catches faint top-left light
                    c = darkwood[3] if (y in (5, 7) and x == in_rx) else darkwood[2]
                elif x >= 38 and y <= 8:
                    c = darkwood[1]
                else:
                    c = darkwood[0]
                pset(img, x, y, c)
            else:
                twist = (x + y) % 2
                if x <= 31:
                    c = straw[5] if y <= 8 else straw[4]
                elif y <= 6 and x <= 40:
                    c = straw[4] if twist == 0 else straw[3]
                else:
                    c = straw[3] if (x <= 38 and twist == 0) else straw[2]
                pset(img, x, y, c)

    # 4. Broad saddle-leather yoke sagging between the flat inner backs (x=16..31, y=9..22)
    yoke_cols = {
        16: (10, 14),
        17: (9, 15),
        18: (10, 16),
        19: (11, 17),
        20: (13, 19),
        21: (14, 20),
        22: (15, 21),
        23: (16, 22),
        24: (16, 22),
        25: (15, 21),
        26: (14, 20),
        27: (13, 19),
        28: (11, 17),
        29: (10, 16),
        30: (9, 15),
        31: (10, 14),
    }
    for x, (yt, yb) in yoke_cols.items():
        if x in (16, 31):
            vline(img, x, yt, yb, wood[0])
            continue
        for y in range(yt, yb + 1):
            if y == yt or y == yb:
                pset(img, x, y, wood[0])
            elif y == yb - 1:
                # Front dark leather thickness edge
                pset(img, x, y, wood[2] if x >= 23 else wood[1])
            elif y == yt + 1:
                # Upper top-plane edge (right upward slope faces top-left light)
                pset(img, x, y, wood[6] if x >= 24 else (wood[5] if x >= 21 else wood[4]))
            elif y == yt + 3:
                # Subtle saddle-stitched center groove along top plane
                pset(img, x, y, wood[4] if x >= 24 else wood[3])
            else:
                # Broad leather top surface
                pset(img, x, y, wood[5] if x >= 23 else wood[4])

    # Metal mounting rivets fastening the leather yoke onto both flat inner walls
    pset(img, 17, 11, steel[5])
    pset(img, 17, 13, steel[4])
    pset(img, 30, 11, steel[4])
    pset(img, 30, 13, steel[3])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-rocking-chair", (32, 48), draw_rocking_chair()),
        ("fa-lodge-berry-riddle", (32, 32), draw_berry_riddle()),
        ("fa-lodge-field-panniers", (48, 32), draw_field_panniers()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()