import math
import os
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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def pset(px, w: int, h: int, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def pclear(px, w: int, h: int, x: int, y: int) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = (0, 0, 0, 0)


def hspan(px, w: int, h: int, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(x1, x2 + 1):
        pset(px, w, h, x, y, col)


def draw_cork_kneeling_board() -> Image.Image:
    """
    fa-cave-cork-kneeling-board: 32x16 px.
    3/4 top-down angled rectangular cork kneeling board with thick cork front/side face,
    front-edge gouge, rope handle loop at the right end, and two dark worn knee marks on top.
    """
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    cedar = PAL["cedar"]
    wood = PAL["wood"]
    straw = PAL["straw"]
    cream = PAL["cream"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow underneath front face, right end, and rope handle
    hspan(px, w, h, 3, 4, 14, ink[1])
    hspan(px, w, h, 5, 20, 14, ink[0])
    hspan(px, w, h, 21, 22, 14, ink[1])
    pset(px, w, h, 23, 13, ink[0])
    pset(px, w, h, 24, 12, ink[1])
    hspan(px, w, h, 25, 27, 12, ink[1])

    # 2. Angled 3/4 rectangular cork board: top plane (y=1..7)
    # Slight 2px leftwards perspective shift from back (y=1) to front lip (y=7)
    hspan(px, w, h, 4, 24, 1, cedar[0])

    top_rows = {
        2: (3, 4, 23, 24),
        3: (3, 4, 23, 24),
        4: (2, 3, 22, 23),
        5: (2, 3, 22, 23),
        6: (1, 2, 21, 22),
    }
    for y, (xl_out, xl_in, xr_in, xr_bev) in top_rows.items():
        pset(px, w, h, xl_out, y, cedar[0])
        for x in range(xl_in, xr_in + 1):
            if y == 2 and x <= 14:
                col = cedar[6]
            elif x <= xl_in + 1:
                col = cedar[6]
            elif x >= xr_in - 1:
                col = cedar[4]
            else:
                col = cedar[5]
            pset(px, w, h, x, y, col)
        pset(px, w, h, xr_bev, y, cedar[4])

    # Cork pore texture speckles on the bright top surface outside the knee marks
    for sx, sy, scol in [
        (4, 3, cedar[4]),
        (11, 2, cedar[4]),
        (12, 5, cedar[6]),
        (20, 3, cedar[4]),
        (21, 5, cedar[3]),
        (19, 6, cedar[4]),
        (3, 6, cedar[4]),
        (11, 6, cedar[4]),
    ]:
        pset(px, w, h, sx, sy, scol)

    # Front lip bevel of top plane (y=7)
    pset(px, w, h, 1, 7, cedar[0])
    for x in range(2, 22):
        pset(px, w, h, x, 7, cedar[6] if x < 15 else cedar[5])
    pset(px, w, h, 22, 7, cedar[3])

    # 3. Right short end face (visible 3/4 angled depth face, x=23..25, y=2..11)
    pset(px, w, h, 25, 2, cedar[0])
    pset(px, w, h, 24, 3, cedar[2])
    pset(px, w, h, 25, 3, cedar[0])
    pset(px, w, h, 24, 4, cedar[2])
    pset(px, w, h, 25, 4, cedar[0])
    pset(px, w, h, 24, 5, cedar[1])
    pset(px, w, h, 25, 5, cedar[0])
    pset(px, w, h, 23, 6, cedar[2])
    pset(px, w, h, 24, 6, cedar[1])
    pset(px, w, h, 25, 6, cedar[0])
    pset(px, w, h, 23, 7, cedar[2])
    pset(px, w, h, 24, 7, cedar[1])
    pset(px, w, h, 25, 7, cedar[0])

    # 4. Thick cork front vertical face (y=8..12) + bottom outline (y=13)
    for y in range(8, 13):
        pset(px, w, h, 1, y, cedar[0])
        for x in range(2, 22):
            if y == 8:
                base = cedar[4] if x < 16 else cedar[3]
            elif y == 9:
                base = cedar[3]
            elif y == 10:
                base = cedar[3] if x < 12 else cedar[2]
            elif y == 11:
                base = cedar[2]
            else:
                base = cedar[1] if x > 8 else cedar[2]
            # Cork grain dither speckles on the thick front face
            if (x * 5 + y * 3) % 7 == 0 and y < 12:
                base = cedar[2] if y <= 9 else cedar[1]
            elif (x * 3 + y * 7) % 11 == 0 and y <= 10:
                base = cedar[4]
            pset(px, w, h, x, y, base)

    # Corner ridge & lower right end face steps (y=8..12)
    pset(px, w, h, 22, 8, cedar[2])
    pset(px, w, h, 23, 8, cedar[2])
    pset(px, w, h, 24, 8, cedar[1])
    pset(px, w, h, 25, 8, cedar[0])

    pset(px, w, h, 22, 9, cedar[1])
    pset(px, w, h, 23, 9, cedar[1])
    pset(px, w, h, 24, 9, cedar[1])
    pset(px, w, h, 25, 9, cedar[0])

    pset(px, w, h, 22, 10, cedar[1])
    pset(px, w, h, 23, 10, cedar[1])
    pset(px, w, h, 24, 10, cedar[0])

    pset(px, w, h, 22, 11, cedar[1])
    pset(px, w, h, 23, 11, cedar[0])

    pset(px, w, h, 22, 12, cedar[0])
    hspan(px, w, h, 2, 21, 13, cedar[0])

    # 5. Two unmistakable dark worn knee marks / recessed knee cups on top surface
    def draw_knee_mark(x0: int) -> None:
        # Upper recessed shadow lip (y=3)
        pset(px, w, h, x0 + 1, 3, wood[1])
        pset(px, w, h, x0 + 2, 3, wood[1])
        pset(px, w, h, x0 + 3, 3, cedar[0])
        pset(px, w, h, x0 + 4, 3, cedar[1])
        # Deep worn center (y=4)
        pset(px, w, h, x0, 4, cedar[1])
        pset(px, w, h, x0 + 1, 4, wood[2])
        pset(px, w, h, x0 + 2, 4, cedar[1])
        pset(px, w, h, x0 + 3, 4, cedar[1])
        pset(px, w, h, x0 + 4, 4, cedar[2])
        pset(px, w, h, x0 + 5, 4, cedar[2])
        # Worn lower bowl (y=5)
        pset(px, w, h, x0, 5, cedar[2])
        pset(px, w, h, x0 + 1, 5, cedar[1])
        pset(px, w, h, x0 + 2, 5, cedar[2])
        pset(px, w, h, x0 + 3, 5, cedar[2])
        pset(px, w, h, x0 + 4, 5, cedar[3])
        pset(px, w, h, x0 + 5, 5, cedar[3])
        # Bottom inner slope (y=6)
        pset(px, w, h, x0 + 1, 6, cedar[2])
        pset(px, w, h, x0 + 2, 6, cedar[3])
        pset(px, w, h, x0 + 3, 6, cedar[3])
        pset(px, w, h, x0 + 4, 6, cedar[4])
        # Bright lower rim highlight catching top-left light (y=7)
        hspan(px, w, h, x0 + 1, x0 + 4, 7, cream[4])

    draw_knee_mark(5)   # Left worn knee mark (x=5..10)
    draw_knee_mark(13)  # Right worn knee mark (x=13..18), separated by bright 2px bridge x=11..12

    # 6. Small distinct gouge in the thick front edge (x=11..12, y=7..9)
    pset(px, w, h, 11, 7, cedar[1])
    pset(px, w, h, 12, 7, cedar[2])
    pset(px, w, h, 11, 8, cedar[0])
    pset(px, w, h, 12, 8, cedar[1])
    pset(px, w, h, 13, 8, cedar[5])
    pset(px, w, h, 11, 9, cedar[1])
    pset(px, w, h, 12, 9, cedar[4])

    # 7. Braided rope handle loop protruding at the right end (x=23..30, y=3..11)
    hspan(px, w, h, 25, 28, 3, straw[0])

    pset(px, w, h, 25, 4, straw[4])
    pset(px, w, h, 26, 4, straw[5])
    pset(px, w, h, 27, 4, straw[3])
    pset(px, w, h, 28, 4, straw[4])
    pset(px, w, h, 29, 4, straw[0])

    pset(px, w, h, 24, 5, wood[0])   # Upper rope hole in cork end
    pset(px, w, h, 25, 5, straw[3])
    pset(px, w, h, 26, 5, straw[4])
    pset(px, w, h, 27, 5, straw[2])
    pset(px, w, h, 28, 5, straw[3])
    pset(px, w, h, 29, 5, straw[5])
    pset(px, w, h, 30, 5, straw[0])

    hspan(px, w, h, 26, 28, 6, straw[0])
    pset(px, w, h, 29, 6, straw[3])
    pset(px, w, h, 30, 6, straw[0])

    # Open transparent window inside rope loop at (26..27, 7..8)
    pclear(px, w, h, 26, 7)
    pclear(px, w, h, 27, 7)
    pset(px, w, h, 28, 7, straw[0])
    pset(px, w, h, 29, 7, straw[4])
    pset(px, w, h, 30, 7, straw[0])

    pclear(px, w, h, 26, 8)
    pclear(px, w, h, 27, 8)
    pset(px, w, h, 28, 8, straw[0])
    pset(px, w, h, 29, 8, straw[2])
    pset(px, w, h, 30, 8, straw[0])

    pset(px, w, h, 23, 9, wood[0])   # Lower rope hole in cork end
    pset(px, w, h, 24, 9, straw[3])
    hspan(px, w, h, 25, 27, 9, straw[0])
    pset(px, w, h, 28, 9, straw[3])
    pset(px, w, h, 29, 9, straw[1])
    pset(px, w, h, 30, 9, straw[0])

    pset(px, w, h, 23, 10, straw[0])
    pset(px, w, h, 24, 10, straw[2])
    pset(px, w, h, 25, 10, straw[4])
    pset(px, w, h, 26, 10, straw[2])
    pset(px, w, h, 27, 10, straw[3])
    pset(px, w, h, 28, 10, straw[2])
    pset(px, w, h, 29, 10, straw[0])

    hspan(px, w, h, 24, 28, 11, straw[0])

    return img


def draw_felt_water_carrier() -> Image.Image:
    """
    fa-cave-felt-water-carrier: 32x32 px.
    3/4 top-down angled side view of a sturdy L-shaped wooden backpack carrier frame
    with looped shoulder straps on the left and two buckled horizontal leather straps
    holding one big round grey felt-wrapped water flask (blue glazed neck + cork on top).
    """
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    wood = PAL["wood"]
    fwood = PAL["floorwood"]
    pav = PAL["pavement"]
    cha = PAL["cha"]
    steel = PAL["steel"]
    blue = PAL["blue"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]

    # 1. Ground contact shadow directly beneath the flat wooden pack shelf (no legs)
    pset(px, w, h, 6, 28, ink[1])
    pset(px, w, h, 7, 29, ink[1])
    hspan(px, w, h, 8, 25, 29, ink[0])
    pset(px, w, h, 26, 29, ink[1])
    hspan(px, w, h, 10, 12, 30, ink[1])
    hspan(px, w, h, 13, 21, 30, ink[0])
    hspan(px, w, h, 22, 24, 30, ink[1])

    # 2. Far-side shoulder strap hint behind upper wooden frame (x=4..12, y=5..10)
    hspan(px, w, h, 8, 11, 5, cha[0])
    pset(px, w, h, 6, 6, cha[0])
    pset(px, w, h, 7, 6, cha[2])
    pset(px, w, h, 8, 6, cha[1])
    pset(px, w, h, 11, 6, cha[1])
    pset(px, w, h, 5, 7, cha[0])
    pset(px, w, h, 6, 7, cha[2])
    pset(px, w, h, 7, 7, cha[0])
    pset(px, w, h, 4, 8, cha[0])
    pset(px, w, h, 5, 8, cha[1])

    # 3. Far-side wooden post cap & angled 3/4 top wooden crossbar (x=10..16, y=3..8)
    hspan(px, w, h, 13, 16, 3, wood[0])
    pset(px, w, h, 13, 4, wood[0])
    pset(px, w, h, 14, 4, fwood[5])  # Visible 3/4 top plane of far wooden upright
    pset(px, w, h, 15, 4, fwood[4])
    pset(px, w, h, 16, 4, wood[0])
    for y in range(5, 8):
        pset(px, w, h, 13, y, wood[0])
        pset(px, w, h, 14, y, fwood[3])
        pset(px, w, h, 15, y, fwood[2])
        pset(px, w, h, 16, y, wood[0])

    # Angled 3/4 crossbar joining near post (x=10) up-right to far post (x=13)
    for dx, x in enumerate(range(10, 14)):
        yb = 5 - (dx // 2)
        pset(px, w, h, x, yb, wood[0])
        pset(px, w, h, x, yb + 1, fwood[5])  # Top plane of crossbar
        pset(px, w, h, x, yb + 2, fwood[3])  # Front face of crossbar
        pset(px, w, h, x, yb + 3, wood[0])

    # Middle wooden backrest slat behind flask edge
    draw.rectangle([10, 12, 13, 16], fill=fwood[2], outline=wood[0])

    # 4. Flat wooden bottom pack shelf / base platform (x=7..25, y=24..28)
    hspan(px, w, h, 10, 24, 24, wood[0])
    for x in range(9, 25):
        pset(px, w, h, x, 25, fwood[5] if x < 15 else fwood[4])  # Top plane of shelf
    pset(px, w, h, 25, 25, wood[0])

    for x in range(8, 25):
        pset(px, w, h, x, 26, fwood[4] if x < 14 else (fwood[3] if x < 20 else fwood[2]))
        pset(px, w, h, x, 27, fwood[2] if x < 18 else fwood[1])
    pset(px, w, h, 25, 26, wood[0])
    pset(px, w, h, 25, 27, wood[0])
    hspan(px, w, h, 7, 25, 28, wood[0])

    # 5. One Big Round Grey Felt-Wrapped Water Flask (x=10..29, y=7..26)
    # Slight 1px cinch at y=14..15 and y=20..21 where the two straps tighten the soft felt
    flask_spans = {
        7: (15, 24),
        8: (13, 26),
        9: (12, 27),
        10: (11, 28),
        11: (10, 28),
        12: (10, 29),
        13: (10, 29),
        14: (10, 28),
        15: (10, 28),
        16: (10, 29),
        17: (10, 29),
        18: (10, 29),
        19: (10, 29),
        20: (10, 28),
        21: (10, 28),
        22: (10, 28),
        23: (11, 28),
        24: (12, 27),
        25: (13, 25),
        26: (15, 23),
    }

    cx, cy = 19.5, 16.5
    rx, ry = 9.8, 9.8
    lx, ly, lz = -0.45, -0.66, 0.60  # Top-left + overhead light for clear 3/4 top dome

    for y, (xl, xr) in flask_spans.items():
        prev_xl, prev_xr = flask_spans.get(y - 1, (99, -1))
        next_xl, next_xr = flask_spans.get(y + 1, (99, -1))
        for x in range(xl, xr + 1):
            is_outline = (
                x == xl
                or x == xr
                or y == 7
                or y == 26
                or x < prev_xl
                or x > prev_xr
                or x < next_xl
                or x > next_xr
            )
            if is_outline:
                pset(px, w, h, x, y, pav[0])
                continue

            nx = (x - cx) / rx
            ny = (y - cy) / ry
            nz_sq = max(0.0, 1.0 - nx * nx - ny * ny)
            nz = math.sqrt(nz_sq)
            lit = nx * lx + ny * ly + nz * lz

            # Subtle wool-felt weave stippling
            dither = 0.035 if ((x + y) % 2 == 0) else -0.035
            val = lit + dither

            if val > 0.74:
                col = pav[6]
            elif val > 0.50:
                col = pav[5]
            elif val > 0.24:
                col = pav[4]
            elif val > -0.04:
                col = pav[3]
            elif val > -0.32:
                col = pav[2]
            else:
                col = pav[1]

            pset(px, w, h, x, y, col)

    # Curved stitched vertical seam along the grey felt jacket (front-right curve)
    for y in range(10, 25):
        sx = 24 if 13 <= y <= 20 else (23 if 11 <= y <= 22 else 22)
        if y % 2 == 0:
            pset(px, w, h, sx, y, pav[1])
            pset(px, w, h, sx - 1, y, pav[4] if y < 18 else pav[3])
        else:
            pset(px, w, h, sx, y, pav[5] if y < 17 else pav[3])

    # 6. Near-side vertical wooden backpack post (x=7..10, y=5..28)
    hspan(px, w, h, 7, 10, 5, wood[0])
    pset(px, w, h, 7, 6, wood[0])
    pset(px, w, h, 8, 6, fwood[5])  # Clear 3/4 top square cap of near wooden post
    pset(px, w, h, 9, 6, fwood[4])
    pset(px, w, h, 10, 6, wood[0])

    for y in range(7, 28):
        pset(px, w, h, 7, y, wood[0])
        if y <= 11:
            c_left = fwood[5]
        elif y in (16, 23):
            c_left = fwood[3]  # Wood grain tick
        elif y <= 25:
            c_left = fwood[4]
        else:
            c_left = fwood[3]
        c_right = fwood[3] if y <= 14 else fwood[2]
        pset(px, w, h, 8, y, c_left)
        pset(px, w, h, 9, y, c_right)
        if y <= 24:
            pset(px, w, h, 10, y, wood[0])

    # 7. Foreground curved leather backpack shoulder strap on the left (x=1..6, y=8..24)
    # Leaves a crisp open transparent window at x=5..6, y=12..20 so it reads immediately as a backpack
    pset(px, w, h, 5, 8, cha[0])
    pset(px, w, h, 6, 8, cha[0])

    pset(px, w, h, 4, 9, cha[0])
    pset(px, w, h, 5, 9, cha[5])
    pset(px, w, h, 6, 9, steel[5])  # Upper strap attachment ring

    pset(px, w, h, 3, 10, cha[0])
    pset(px, w, h, 4, 10, cha[5])
    pset(px, w, h, 5, 10, cha[3])
    pset(px, w, h, 6, 10, cha[0])

    pset(px, w, h, 2, 11, cha[0])
    pset(px, w, h, 3, 11, cha[5])
    pset(px, w, h, 4, 11, cha[3])
    pset(px, w, h, 5, 11, cha[0])
    pclear(px, w, h, 6, 11)

    for y in range(12, 21):
        pset(px, w, h, 1, y, cha[0])
        pset(px, w, h, 2, y, cha[5] if y <= 15 else cha[4])
        pset(px, w, h, 3, y, cha[3] if y <= 16 else cha[2])
        pset(px, w, h, 4, y, cha[0])
        pclear(px, w, h, 5, y)
        pclear(px, w, h, 6, y)

    pset(px, w, h, 2, 21, cha[0])
    pset(px, w, h, 3, 21, cha[3])
    pset(px, w, h, 4, 21, cha[2])
    pset(px, w, h, 5, 21, cha[0])

    pset(px, w, h, 3, 22, cha[0])
    pset(px, w, h, 4, 22, cha[3])
    pset(px, w, h, 5, 22, cha[2])
    pset(px, w, h, 6, 22, cha[0])

    pset(px, w, h, 4, 23, cha[0])
    pset(px, w, h, 5, 23, cha[2])
    pset(px, w, h, 6, 23, steel[4])  # Lower strap rivet

    pset(px, w, h, 5, 24, cha[0])
    pset(px, w, h, 6, 24, cha[0])

    # 8. Two horizontal buckled leather holding straps wrapping around the round flask
    # Downward sagittal curve (+2px across sphere front) reinforces 3/4 top-down volume
    def strap_dy(x: int) -> int:
        if x <= 11 or x >= 27:
            return 0
        if x <= 15 or x >= 25:
            return 1
        return 2

    def draw_holding_strap(y_base: int) -> None:
        for x in range(8, 29):
            xl, xr = flask_spans.get(y_base + 2, (10, 28))
            if x > xr and x > 10:
                continue
            yb = y_base + strap_dy(x)
            if x == 8:
                pset(px, w, h, x, yb, cha[0])
                pset(px, w, h, x, yb + 1, cha[3])
                pset(px, w, h, x, yb + 2, cha[0])
                continue
            if x >= xr:
                pset(px, w, h, x, yb, cha[0])
                pset(px, w, h, x, yb + 1, cha[0])
                pset(px, w, h, x, yb + 2, cha[0])
                continue

            if x <= 14:
                mid_c = cha[5]
            elif x <= 19:
                mid_c = cha[4]
            elif x <= 24:
                mid_c = cha[3]
            else:
                mid_c = cha[2]

            pset(px, w, h, x, yb, cha[0])
            pset(px, w, h, x, yb + 1, mid_c)
            pset(px, w, h, x, yb + 2, cha[0])

            # 1px cast shadow on the grey felt directly underneath the strap
            f_xl, f_xr = flask_spans.get(yb + 3, (99, -1))
            if f_xl < x < f_xr:
                pset(px, w, h, x, yb + 3, pav[1])

        # Crisp 3x3 steel buckle at x=20..22
        by = y_base + 2
        pset(px, w, h, 20, by, steel[6])
        pset(px, w, h, 21, by, steel[5])
        pset(px, w, h, 22, by, steel[3])

        pset(px, w, h, 20, by + 1, steel[5])
        pset(px, w, h, 21, by + 1, cha[1])
        pset(px, w, h, 22, by + 1, steel[6])

        pset(px, w, h, 20, by + 2, steel[3])
        pset(px, w, h, 21, by + 2, steel[2])
        pset(px, w, h, 22, by + 2, steel[1])

    draw_holding_strap(12)  # Upper strap (y=12..16)
    draw_holding_strap(19)  # Lower strap (y=19..23)

    # 9. Felt neck collar, glazed blue flask mouth rim, and chunky cork stopper on top
    # Raised stitched grey felt collar around the neck (y=8..10, x=15..24)
    pset(px, w, h, 15, 8, pav[5])
    pset(px, w, h, 15, 9, pav[6])
    pset(px, w, h, 16, 9, pav[6])
    pset(px, w, h, 23, 9, pav[2])
    pset(px, w, h, 24, 9, pav[1])
    hspan(px, w, h, 16, 18, 10, pav[6])
    hspan(px, w, h, 19, 21, 10, pav[4])
    hspan(px, w, h, 22, 23, 10, pav[2])

    # Glazed blue flask mouth rim peeking above the grey felt collar (y=7..9, x=16..23)
    pset(px, w, h, 16, 7, blue[0])
    pset(px, w, h, 17, 7, blue[5])
    pset(px, w, h, 18, 7, blue[4])
    pset(px, w, h, 19, 7, blue[2])
    pset(px, w, h, 20, 7, blue[2])
    pset(px, w, h, 21, 7, blue[1])
    pset(px, w, h, 22, 7, blue[1])
    pset(px, w, h, 23, 7, blue[0])

    pset(px, w, h, 16, 8, blue[0])
    pset(px, w, h, 17, 8, blue[4])
    pset(px, w, h, 18, 8, blue[3])
    pset(px, w, h, 19, 8, blue[3])
    pset(px, w, h, 20, 8, blue[2])
    pset(px, w, h, 21, 8, blue[2])
    pset(px, w, h, 22, 8, blue[1])
    pset(px, w, h, 23, 8, blue[0])

    hspan(px, w, h, 17, 22, 9, blue[0])

    # Chunky 3/4 top-down cork stopper with bright elliptical top plane (y=2..6, x=17..22)
    hspan(px, w, h, 18, 21, 2, cedar[0])

    pset(px, w, h, 17, 3, cedar[0])
    pset(px, w, h, 18, 3, cream[5])  # Top-left highlight on circular cork top plane
    pset(px, w, h, 19, 3, cedar[6])
    pset(px, w, h, 20, 3, cedar[6])
    pset(px, w, h, 21, 3, cedar[5])
    pset(px, w, h, 22, 3, cedar[0])

    pset(px, w, h, 17, 4, cedar[0])
    pset(px, w, h, 18, 4, cedar[6])
    pset(px, w, h, 19, 4, cedar[5])
    pset(px, w, h, 20, 4, cedar[5])
    pset(px, w, h, 21, 4, cedar[4])
    pset(px, w, h, 22, 4, cedar[0])

    pset(px, w, h, 17, 5, cedar[0])
    pset(px, w, h, 18, 5, cedar[5])
    pset(px, w, h, 19, 5, cedar[4])
    pset(px, w, h, 20, 5, cedar[3])
    pset(px, w, h, 21, 5, cedar[2])
    pset(px, w, h, 22, 5, cedar[0])

    pset(px, w, h, 17, 6, blue[0])
    pset(px, w, h, 18, 6, cedar[4])
    pset(px, w, h, 19, 6, cedar[3])
    pset(px, w, h, 20, 6, cedar[2])
    pset(px, w, h, 21, 6, cedar[1])
    pset(px, w, h, 22, 6, blue[0])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(
                        f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) is not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cave-cork-kneeling-board", (32, 16), draw_cork_kneeling_board()),
        ("fa-cave-felt-water-carrier", (32, 32), draw_felt_water_carrier()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()