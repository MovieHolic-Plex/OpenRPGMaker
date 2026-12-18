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


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}

VALID_RGBS: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in RAMPS.values() for c in cols
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect(
    img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    fill: tuple[int, int, int, int],
    outline: tuple[int, int, int, int] | None = None,
) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=fill, outline=outline)


def shade_bronze_span(img: Image.Image, x0: int, x1: int, y: int, groove: bool = False) -> None:
    m = RAMPS["midori"]
    if x0 > x1:
        return
    width = x1 - x0 + 1
    if width == 1:
        px(img, x0, y, m[0])
        return
    if width == 2:
        px(img, x0, y, m[0])
        px(img, x1, y, m[0])
        return
    px(img, x0, y, m[0])
    px(img, x1, y, m[0])
    inner_w = width - 2
    for i in range(inner_w):
        x = x0 + 1 + i
        t = i / max(1, inner_w - 1)
        if groove:
            if t < 0.28:
                c = m[3]
            elif t < 0.65:
                c = m[2]
            else:
                c = m[1]
        else:
            if t < 0.16:
                c = m[5]
            elif t < 0.42:
                c = m[6]
            elif t < 0.68:
                c = m[4]
            elif t < 0.86:
                c = m[3]
            else:
                c = m[2]
        px(img, x, y, c)


def draw_seahorse_bronze() -> Image.Image:
    """32x48 px: Green bronze seahorse statue rising from a square plinth,
    long muzzle pointing left, curled tail enclosing a clear gap above the base."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    m = RAMPS["midori"]
    st = RAMPS["stone"]
    asp = RAMPS["asphalt"]
    teal = RAMPS["teal"]
    straw = RAMPS["straw"]

    # 1. Soft opaque contact shadow under the square plinth
    hline(img, 4, 27, 45, asp[1])
    hline(img, 6, 26, 45, asp[0])
    hline(img, 5, 28, 46, asp[1])
    hline(img, 7, 26, 46, asp[0])

    # 2. Square stone plinth in strict 3/4 top-down perspective
    # Top plane: y=34..38, x=6..25 (5px top depth above 7px front + base)
    rect(img, 6, 34, 25, 43, fill=st[4], outline=st[0])
    for y in range(35, 38):
        for x in range(7, 25):
            if x < 17:
                c = st[5]
            elif x < 22:
                c = st[4]
            else:
                c = st[3]
            px(img, x, y, c)
    # Top-left highlight bevel on plinth top plane
    hline(img, 7, 17, 35, st[6])
    vline(img, 7, 35, 37, st[6])
    # Front bevel edge of top plane at y=38
    hline(img, 7, 19, 38, st[6])
    hline(img, 20, 24, 38, st[5])

    # Front face of plinth: y=39..42
    hline(img, 7, 12, 39, st[3])
    hline(img, 13, 24, 39, st[2])
    for y in range(40, 43):
        for x in range(7, 25):
            if x < 14:
                c = st[4]
            elif x < 20:
                c = st[3]
            else:
                c = st[2]
            px(img, x, y, c)
    # Subtle stone joint detail
    vline(img, 9, 40, 42, st[3])
    vline(img, 22, 39, 42, st[1])

    # Small recessed bronze plaque on plinth front face
    rect(img, 11, 40, 20, 42, fill=m[2], outline=m[0])
    hline(img, 12, 17, 41, m[4])
    hline(img, 18, 19, 41, m[3])
    px(img, 12, 41, straw[4])
    px(img, 19, 41, straw[3])

    # Wider plinth base footing: y=43..45, x=5..26
    rect(img, 5, 43, 26, 45, fill=st[2], outline=st[0])
    hline(img, 6, 17, 43, st[5])
    hline(img, 18, 25, 43, st[4])
    hline(img, 6, 13, 44, st[3])
    hline(img, 14, 20, 44, st[2])
    hline(img, 21, 25, 44, st[1])

    # Bronze mounting pedestal pad on plinth top plane: x=10..22, y=34..36
    hline(img, 11, 21, 34, m[0])
    hline(img, 10, 22, 35, m[0])
    hline(img, 11, 17, 35, m[5])
    hline(img, 18, 21, 35, m[3])
    hline(img, 11, 21, 36, m[0])
    hline(img, 12, 17, 36, m[3])
    hline(img, 18, 20, 36, m[1])

    # 3. Dorsal fin on right side of torso (drawn slightly behind/merged with spine)
    dorsal_rows = {
        15: (23, 26),
        16: (23, 27),
        17: (23, 28),
        18: (23, 28),
        19: (23, 28),
        20: (23, 27),
        21: (22, 26),
        22: (22, 24),
    }
    for y, (fx0, fx1) in dorsal_rows.items():
        hline(img, fx0, fx1, y, m[0])
        if fx1 - fx0 >= 2 and 16 <= y <= 21:
            ray_col = m[5] if (y % 2 == 0) else m[3]
            hline(img, fx0 + 1, fx1 - 1, y, ray_col)
            if y in (17, 19) and fx1 - 1 >= fx0 + 1:
                px(img, fx0 + 1, y, m[6])

    # Pectoral ear-fin behind head (x=21..24, y=6..10)
    ear_rows = {
        6: (21, 23),
        7: (21, 24),
        8: (21, 24),
        9: (20, 23),
        10: (20, 22),
    }
    for y, (ex0, ex1) in ear_rows.items():
        hline(img, ex0, ex1, y, m[0])
        if ex1 - ex0 >= 2 and 7 <= y <= 9:
            hline(img, ex0 + 1, ex1 - 1, y, m[5] if y == 7 else m[3])

    # 4. Seahorse coronet, head, neck, and proud ribbed barrel torso
    # Coronet crest spikes (y=2..4)
    px(img, 17, 2, m[0])
    px(img, 18, 2, m[0])
    hline(img, 14, 15, 3, m[0])
    hline(img, 17, 18, 3, m[6])
    px(img, 16, 3, m[0])
    px(img, 19, 3, m[0])
    px(img, 20, 3, m[0])
    px(img, 14, 4, m[0])
    px(img, 15, 4, m[6])
    px(img, 16, 4, m[4])
    px(img, 17, 4, m[6])
    px(img, 18, 4, m[4])
    px(img, 19, 4, m[5])
    px(img, 20, 4, m[0])

    # Head & neck/torso main scanlines
    body_spans = {
        5: (12, 20),
        6: (11, 21),
        7: (11, 21),
        8: (11, 21),
        9: (11, 21),
        10: (12, 21),
        11: (14, 21),
        12: (14, 22),
        13: (13, 22),
        14: (11, 22),
        15: (10, 23),
        16: (9, 23),
        17: (8, 23),
        18: (8, 23),
        19: (8, 23),
        20: (9, 23),
        21: (10, 22),
        22: (11, 22),
        23: (13, 22),
        24: (16, 22),
    }
    groove_rows = {13, 16, 19, 22}
    for y, (bx0, bx1) in body_spans.items():
        shade_bronze_span(img, bx0, bx1, y, groove=(y in groove_rows))

    # Top-plane 3/4 highlight on head brow & upper chest armor plates
    hline(img, 13, 18, 5, m[6])
    px(img, 14, 5, m[7])
    px(img, 15, 5, m[7])
    hline(img, 12, 16, 6, m[6])
    px(img, 13, 6, m[7])

    # Specular verdigris/bronze gleams on left-facing barrel chest segments
    for hy in (14, 15, 17, 18, 20, 21):
        bx0 = body_spans[hy][0]
        px(img, bx0 + 2, hy, m[7])
        px(img, bx0 + 3, hy, teal[4] if hy in (15, 18) else m[6])
    # Longitudinal side ridge down torso for sculptural armor facets
    for ry in range(14, 23):
        if ry not in groove_rows:
            px(img, 17, ry, m[5])
            px(img, 20, ry, m[2])
            px(img, 21, ry, m[1])

    # Sculpted eye & cheek plate on head
    px(img, 13, 7, m[0])
    px(img, 14, 7, m[0])
    px(img, 13, 8, m[0])
    px(img, 14, 8, m[0])
    px(img, 13, 7, straw[4])  # metallic eye glint
    px(img, 14, 7, m[5])
    # Cheek curl ridge
    px(img, 17, 8, m[5])
    px(img, 18, 8, m[5])
    px(img, 18, 9, m[2])
    px(img, 19, 9, m[2])
    hline(img, 13, 15, 10, m[2])

    # 5. Long tubular muzzle pointing LEFT (x=3..11, y=7..11)
    # Flared trumpet tip at x=3..5, slender tube at x=6..10 joining face at x=11
    # Outlines first
    hline(img, 4, 11, 7, m[0])
    hline(img, 6, 11, 10, m[0])
    hline(img, 4, 5, 11, m[0])
    vline(img, 3, 8, 10, m[0])
    # Interior shading of long snout (top-lit bronze cylinder)
    hline(img, 4, 11, 8, m[6])
    px(img, 4, 8, m[7])
    px(img, 5, 8, m[7])
    hline(img, 4, 11, 9, m[3])
    px(img, 11, 9, m[4])
    # Flared lower lip at tip (x=4..5, y=10)
    px(img, 4, 10, m[4])
    px(img, 5, 10, m[2])

    # 6. Curled prehensile tail enclosing a CLEAR transparent gap (x=10..17, y=27..31)
    # Right descending trunk from waist (y=25..31)
    right_trunk = {
        25: (17, 23),
        26: (17, 23),
        27: (18, 24),
        28: (18, 24),
        29: (18, 24),
        30: (18, 23),
        31: (17, 23),
    }
    for y, (tx0, tx1) in right_trunk.items():
        shade_bronze_span(img, tx0, tx1, y, groove=(y in (26, 29)))

    # Left rising wall of curled tail (y=27..31)
    left_curl = {
        27: (6, 9),
        28: (6, 9),
        29: (6, 9),
        30: (6, 9),
        31: (7, 10),
    }
    for y, (lx0, lx1) in left_curl.items():
        shade_bronze_span(img, lx0, lx1, y, groove=(y == 29))

    # Top arch of curled tail wrapping inward to touch trunk at y=26 (enclosing the gap)
    shade_bronze_span(img, 9, 15, 25, groove=False)
    px(img, 11, 25, m[7])
    shade_bronze_span(img, 7, 17, 26, groove=False)
    px(img, 9, 26, m[7])
    px(img, 10, 26, m[7])
    px(img, 17, 26, m[0])  # dark spiral crease where curled tip meets trunk

    # Inward-tucked spiral tip inside top-right of loop at y=27 (x=14..16)
    px(img, 14, 27, m[0])
    px(img, 15, 27, m[4])
    px(img, 16, 27, m[0])
    px(img, 15, 28, m[0])

    # Bottom curve of tail resting on the plinth's bronze mounting pad (y=32..34)
    shade_bronze_span(img, 8, 22, 32, groove=False)
    hline(img, 10, 16, 32, m[0])  # crisp inner bottom outline of the enclosed clear gap
    hline(img, 10, 15, 33, m[5])
    hline(img, 16, 20, 33, m[3])
    px(img, 9, 33, m[0])
    px(img, 21, 33, m[0])
    # Segmented tail ring accents on bottom curve
    px(img, 12, 33, m[2])
    px(img, 16, 33, m[2])
    hline(img, 11, 20, 34, m[2])
    px(img, 11, 34, m[0])
    px(img, 20, 34, m[0])
    hline(img, 12, 16, 34, m[4])

    return img


def draw_lime_wedge_hamper() -> Image.Image:
    """32x32 px: A picnic hamper resting on its curved green rind,
    with a flat lid divided into three pale lime segments and a thick wicker handle above it."""
    rng = random.Random(102)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    fol = RAMPS["foliage"]
    grn = RAMPS["green"]
    mos = RAMPS["moss"]
    mid = RAMPS["midori"]
    crm = RAMPS["cream"]
    ced = RAMPS["cedar"]
    wod = RAMPS["wood"]
    yel = RAMPS["yellow"]
    asp = RAMPS["asphalt"]

    # 1. Soft opaque contact shadow under the curved bottom rind
    hline(img, 9, 23, 29, asp[1])
    hline(img, 11, 21, 29, asp[0])
    hline(img, 10, 22, 30, asp[1])
    hline(img, 13, 19, 30, asp[0])

    # Precompute wedge lid & curved rind vertical bounds for x in 2..29
    # Wedge spans x=2..29 (28px wide), center=15.5
    y_back: dict[int, int] = {}
    y_front: dict[int, int] = {}
    y_bot: dict[int, int] = {}

    for x in range(2, 30):
        u = (x - 15.5) / 13.5  # -1.0 .. +1.0
        u2 = min(1.0, u * u)
        # Flat D-shaped/wedge top lid in 3/4 perspective: y=11..18 at center (8px deep)
        yb = int(round(11.0 + 3.0 * u2))
        yf = int(round(18.0 - 4.0 * u2))
        # Deep semicircular green citrus rind underneath: reaches y=28 at center
        ybottom = int(round(14.5 + 13.8 * math.sqrt(max(0.0, 1.0 - 0.94 * u2))))
        if yf < yb:
            yf = yb
        if ybottom < yf:
            ybottom = yf
        y_back[x] = yb
        y_front[x] = yf
        y_bot[x] = ybottom

    # 2. Draw curved green rind hull (from y_front to y_bot)
    for x in range(2, 30):
        top_y = y_front[x]
        bot_y = y_bot[x]
        u = (x - 15.5) / 13.5
        for y in range(top_y, bot_y + 1):
            is_edge = (
                x == 2
                or x == 29
                or y == bot_y
                or y > y_bot.get(x - 1, -1)
                or y > y_bot.get(x + 1, -1)
            )
            if is_edge:
                px(img, x, y, fol[0])
                continue

            # Normalized depth on rind face
            v = (y - top_y) / max(1, bot_y - top_y)
            # Top-left lighting across spherical wedge rind
            light = (1.0 - (u + 1.0) * 0.45) * 0.6 + (1.0 - v) * 0.4
            if y == top_y + 1:
                # Subtle dark seam directly under the hamper lid lip
                c = fol[1] if u > -0.2 else fol[2]
            elif light > 0.66:
                c = fol[5]
            elif light > 0.50:
                c = fol[4]
            elif light > 0.36:
                c = fol[3]
            elif light > 0.22:
                c = grn[2]
            else:
                c = fol[2] if v < 0.85 else fol[1]
            px(img, x, y, c)

    # Citrus peel dimple texture on green rind
    dimples = [
        (6, 17, True), (8, 20, True), (10, 23, True), (12, 21, True),
        (11, 25, False), (15, 25, False), (18, 23, False), (21, 21, False),
        (24, 19, False), (20, 26, False), (14, 27, False), (23, 22, False),
    ]
    for dx, dy, bright in dimples:
        if y_front.get(dx, 99) + 2 <= dy <= y_bot.get(dx, -1) - 2:
            px(img, dx, dy, fol[2] if bright else fol[1])
            if bright and rng.random() > 0.2:
                px(img, dx - 1, dy - 1, fol[6])

    # 3. Draw flat lid in 3/4 top-down view divided into THREE pale lime segments
    for x in range(2, 30):
        yb = y_back[x]
        yf = y_front[x]
        for y in range(yb, yf + 1):
            # Outer perimeter of lid
            if x in (2, 29):
                px(img, x, y, fol[0])
            elif y == yb:
                px(img, x, y, fol[0])
            elif y == yf:
                # Crisp green peel rim of the flat lid
                px(img, x, y, fol[5] if x < 18 else fol[4])
            elif (
                y == yb + 1
                or y == yf - 1
                or x in (3, 4, 27, 28)
                or y >= y_front.get(x - 1, 99)
                or y >= y_front.get(x + 1, 99)
                or y <= y_back.get(x - 1, -1)
                or y <= y_back.get(x + 1, -1)
            ):
                # Cream citrus pith border lining the lid
                px(img, x, y, crm[5] if x < 19 else crm[4])
            else:
                # Pale lime flesh interior (will be split into 3 segments by pith spokes)
                px(img, x, y, mos[5] if (x + y) % 3 != 0 else fol[6])

    # Central pith hub near back-center & TWO radial cream pith dividers -> 3 segments
    # Hub at x=15..16, y=12..13
    px(img, 15, 12, crm[6])
    px(img, 16, 12, crm[6])
    px(img, 15, 13, crm[6])
    px(img, 16, 13, crm[5])

    # Left radial pith divider: from (14, 13) down-left to (10, 16)
    left_spoke = [(14, 13), (13, 14), (12, 15), (11, 16), (10, 16)]
    for sx, sy in left_spoke:
        px(img, sx, sy, crm[5])

    # Right radial pith divider: from (17, 13) down-right to (21, 16)
    right_spoke = [(17, 13), (18, 14), (19, 15), (20, 16), (21, 16)]
    for sx, sy in right_spoke:
        px(img, sx, sy, crm[5] if sy < 15 else crm[4])

    # Subtle segment membrane shading & juicy lime vesicle highlights inside each of the 3 segments
    # Segment 1 (Left)
    px(img, 8, 14, mid[7])
    px(img, 10, 14, mos[4])
    px(img, 13, 13, mos[4])
    px(img, 11, 15, mos[4])
    px(img, 7, 14, fol[6])
    # Segment 2 (Center)
    px(img, 15, 15, mid[7])
    px(img, 16, 14, mid[7])
    px(img, 14, 15, mos[4])
    px(img, 17, 15, mos[4])
    px(img, 15, 16, fol[6])
    # Segment 3 (Right)
    px(img, 21, 14, mid[7])
    px(img, 18, 13, mos[4])
    px(img, 20, 15, mos[4])
    px(img, 23, 14, mos[4])

    # 4. Picnic hamper wicker/leather front clasp strap on front rim (x=14..17, y=18..22)
    rect(img, 14, 18, 17, 22, fill=ced[3], outline=wod[0])
    px(img, 15, 18, ced[5])
    px(img, 16, 18, ced[4])
    px(img, 15, 19, ced[4])
    px(img, 16, 19, ced[2])
    # Brass button catch
    px(img, 15, 20, yel[5])
    px(img, 16, 20, yel[3])
    px(img, 15, 21, ced[2])
    px(img, 16, 21, ced[1])

    # 5. Thick braided wicker handle arching cleanly ABOVE the flat lid (y=1..12, x=6..25)
    # Leaves x=10..21, y=6..10 completely transparent so all 3 lid segments stay unobstructed
    for x in range(5, 27):
        for y in range(1, 13):
            # Elliptical arch centerline centered at (15.5, 11.5)
            dx = (x - 15.5) / 9.0
            dy = (y - 11.5) / 8.8
            r = math.sqrt(dx * dx + dy * dy)
            if 0.76 <= r <= 1.16 and y <= 11:
                # Outer / inner dark wicker outline
                if r >= 1.05 or r <= 0.86:
                    px(img, x, y, ced[0])
                else:
                    # Woven diagonal wicker braid texture
                    weave = (x + y) % 3
                    if weave == 0:
                        c = ced[6] if x < 17 else ced[5]
                    elif weave == 1:
                        c = ced[4]
                    else:
                        c = ced[2] if x > 14 else ced[3]
                    px(img, x, y, c)

    # Wicker handle anchor collars attached to back-left & back-right of hamper rim
    for ax0, ax1 in ((6, 9), (22, 25)):
        rect(img, ax0, 10, ax1, 12, fill=ced[3], outline=wod[0])
        px(img, ax0 + 1, 11, ced[5])
        px(img, ax0 + 2, 11, ced[4])

    return img


def draw_paddle_blade(
    img: Image.Image, x0: int, y_start: int, y_tip: int, seed_offset: int
) -> None:
    """Draws one 6px-wide varnished wooden paddle blade from y_start (oar shaft throat)
    to y_tip (projecting 3D rounded blade tip)."""
    fw = RAMPS["floorwood"]
    ced = RAMPS["cedar"]
    yel = RAMPS["yellow"]

    # 1. Narrow oar shaft / throat at the back (y_start .. y_start + 2)
    # Cap row
    px(img, x0 + 2, y_start, fw[0])
    px(img, x0 + 3, y_start, fw[0])
    # Narrow 4px neck (1px outline + 2px wood + 1px outline)
    for y in range(y_start + 1, y_start + 3):
        px(img, x0 + 1, y, fw[0])
        px(img, x0 + 2, y, fw[5])
        px(img, x0 + 3, y, fw[3])
        px(img, x0 + 4, y, fw[0])

    # Shoulder flare (y_start + 3) widening from 4px shaft to 6px paddle blade
    ys = y_start + 3
    px(img, x0, ys, fw[0])
    px(img, x0 + 1, ys, fw[4])
    px(img, x0 + 2, ys, fw[5])
    px(img, x0 + 3, ys, fw[3])
    px(img, x0 + 4, ys, fw[2])
    px(img, x0 + 5, ys, fw[0])

    # 2. Main 6px-wide cambered varnished paddle blade body (ys + 1 .. y_tip - 3)
    body_end = y_tip - 3
    for y in range(ys + 1, body_end + 1):
        px(img, x0, y, fw[0])
        px(img, x0 + 5, y, fw[0])

        # Cambered paddle spine shading: left side top-lit, subtle ridge between +2 and +3
        c1 = fw[4]
        c2 = fw[5]
        c3 = fw[3]
        c4 = fw[2]

        # Subtle wood grain & high-gloss diagonal varnish sheen
        grain = (y + seed_offset) % 7
        if grain in (1, 2):
            c2 = ced[6]
            c1 = fw[5]
        elif grain == 5:
            c3 = fw[4]
            c4 = fw[3]

        px(img, x0 + 1, y, c1)
        px(img, x0 + 2, y, c2)
        px(img, x0 + 3, y, c3)
        px(img, x0 + 4, y, c4)

    # Specular varnish highlight glint on upper-front blade belly
    glint_y = min(body_end - 1, max(ys + 2, 16))
    px(img, x0 + 2, glint_y, yel[5])
    if glint_y + 1 <= body_end:
        px(img, x0 + 1, glint_y + 1, ced[6])

    # 3. Rounded projecting tip in 3/4 view (6 -> 6 -> 4 -> 2 capsule with 3D front thickness)
    # Row y_tip - 2 (width 6, outer corners step into 3D front edge)
    yr2 = y_tip - 2
    px(img, x0, yr2, fw[0])
    px(img, x0 + 1, yr2, fw[2])
    px(img, x0 + 2, yr2, fw[5])
    px(img, x0 + 3, yr2, fw[4])
    px(img, x0 + 4, yr2, fw[1])
    px(img, x0 + 5, yr2, fw[0])

    # Row y_tip - 1 (width 4, front thickness face of rounded tip)
    yr1 = y_tip - 1
    px(img, x0 + 1, yr1, fw[0])
    px(img, x0 + 2, yr1, fw[2])
    px(img, x0 + 3, yr1, fw[1])
    px(img, x0 + 4, yr1, fw[0])

    # Row y_tip (width 2, bottom outline of rounded tip)
    px(img, x0 + 2, y_tip, fw[0])
    px(img, x0 + 3, y_tip, fw[0])

    # 4. Brass xylophone resonator mounting pins over the back (y=8) and front (y=14) trestles
    for py in (8, 14):
        if ys <= py <= body_end:
            px(img, x0 + 2, py, yel[4])
            px(img, x0 + 3, py, fw[1])


def draw_oarblade_xylophone() -> Image.Image:
    """48x32 px: Five varnished paddle blades of descending length spanning two low blue
    trestles, their rounded tips projecting over the front edge."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    bl = RAMPS["blue"]
    asp = RAMPS["asphalt"]
    strw = RAMPS["straw"]

    # 1. Ground contact shadows under low blue trestle legs & long bass blade overhang
    # Back trestle leg shadows
    hline(img, 1, 6, 15, asp[1])
    hline(img, 2, 5, 15, asp[0])
    hline(img, 41, 46, 15, asp[1])
    hline(img, 42, 45, 15, asp[0])

    # Front trestle leg & under-frame contact shadows
    hline(img, 1, 46, 25, asp[1])
    hline(img, 2, 7, 25, asp[0])
    hline(img, 18, 22, 25, asp[0])
    hline(img, 34, 38, 25, asp[0])
    hline(img, 41, 46, 25, asp[0])
    hline(img, 2, 8, 26, asp[1])
    hline(img, 40, 46, 26, asp[1])
    # Subtle drop shadow under longest projecting left paddle tip
    hline(img, 6, 10, 30, asp[1])
    hline(img, 7, 9, 30, asp[0])

    # 2. BACK LOW BLUE TRESTLE (beam at y=6..10, x=2..45; splayed legs down to y=15)
    # Left & right splayed back legs
    for ly in range(10, 16):
        shift = 1 if ly >= 13 else 0
        # Left back leg
        lx0 = 2 - shift
        px(img, lx0, ly, bl[0])
        px(img, lx0 + 1, ly, bl[4] if ly < 13 else bl[3])
        px(img, lx0 + 2, ly, bl[2])
        px(img, lx0 + 3, ly, bl[0])
        # Right back leg
        rx0 = 42 + shift
        px(img, rx0, ly, bl[0])
        px(img, rx0 + 1, ly, bl[3])
        px(img, rx0 + 2, ly, bl[1])
        px(img, rx0 + 3, ly, bl[0])
    hline(img, 1, 4, 15, bl[0])
    hline(img, 43, 46, 15, bl[0])

    # Back blue horizontal beam (3/4 top face y=7..8, front face y=9)
    rect(img, 2, 6, 45, 10, fill=bl[3], outline=bl[0])
    hline(img, 3, 32, 7, bl[5])
    hline(img, 33, 44, 7, bl[4])
    hline(img, 3, 35, 8, bl[4])
    hline(img, 36, 44, 8, bl[3])
    hline(img, 3, 32, 9, bl[2])
    hline(img, 33, 44, 9, bl[1])

    # (Rows y=11..12 remain open transparent space between back and front trestles!)

    # 3. FRONT LOW BLUE TRESTLE (beam at y=13..18, x=2..45; splayed low A-frame legs y=18..25)
    # Left front low A-frame trestle legs
    for ly in range(18, 26):
        shift = 1 if ly >= 22 else 0
        lx0 = 2 - shift
        px(img, lx0, ly, bl[0])
        px(img, lx0 + 1, ly, bl[4])
        px(img, lx0 + 2, ly, bl[2])
        px(img, lx0 + 3, ly, bl[0])
    hline(img, 1, 4, 25, bl[0])

    # Right front low A-frame trestle legs + inner stretcher visible under short treble blades
    for ly in range(18, 26):
        shift = 1 if ly >= 22 else 0
        rx0 = 42 + shift
        px(img, rx0, ly, bl[0])
        px(img, rx0 + 1, ly, bl[3])
        px(img, rx0 + 2, ly, bl[1])
        px(img, rx0 + 3, ly, bl[0])
    hline(img, 43, 46, 25, bl[0])

    # Middle-right & center-left low support feet under front beam
    for sx in (19, 35):
        for ly in range(18, 25):
            px(img, sx - 1, ly, bl[0])
            px(img, sx, ly, bl[3] if ly < 22 else bl[2])
            px(img, sx + 1, ly, bl[1])
            px(img, sx + 2, ly, bl[0])
        hline(img, sx - 1, sx + 2, 24, bl[0])

    # Low horizontal stretcher bar on right trestle end (x=37..43, y=22..23)
    hline(img, 37, 43, 22, bl[3])
    hline(img, 37, 43, 23, bl[0])

    # Front blue horizontal beam (top face y=14..15, front face y=16..17)
    rect(img, 2, 13, 45, 18, fill=bl[3], outline=bl[0])
    hline(img, 3, 30, 14, bl[5])
    hline(img, 31, 44, 14, bl[4])
    hline(img, 3, 34, 15, bl[4])
    hline(img, 35, 44, 15, bl[3])
    hline(img, 3, 30, 16, bl[2])
    hline(img, 31, 44, 16, bl[1])
    hline(img, 3, 26, 17, bl[2])
    hline(img, 27, 44, 17, bl[1])

    # Felt/rope spacer knots along top of both blue trestles between blades
    for gx in (11, 19, 27, 35):
        px(img, gx, 7, strw[4])
        px(img, gx + 1, 8, strw[2])
        px(img, gx, 14, strw[4])
        px(img, gx + 1, 15, strw[2])

    # 4. FIVE VARNISHED PADDLE BLADES OF DESCENDING LENGTH
    # All 5 span both blue trestles and project their rounded tips over the front edge (y=18)
    blades = [
        (5, 1, 29, 0),   # Blade 1 (longest, left): 29px long, tip at y=29
        (13, 2, 27, 2),  # Blade 2: 26px long, tip at y=27
        (21, 3, 25, 4),  # Blade 3: 23px long, tip at y=25
        (29, 4, 23, 1),  # Blade 4: 20px long, tip at y=23
        (37, 5, 21, 3),  # Blade 5 (shortest, right): 17px long, tip at y=21
    ]

    # Cast overhang shadows from blades onto the right-adjacent blue trestle front faces
    for bx0, _, _, _ in blades:
        sx = bx0 + 6
        if sx <= 44:
            px(img, sx, 9, bl[1])
            px(img, sx, 16, bl[1])
            px(img, sx, 17, bl[0])

    for bx0, y_start, y_tip, seed_off in blades:
        draw_paddle_blade(img, bx0, y_start, y_tip, seed_off)

    return img


def validate_sprite(
    img: Image.Image, expected_size: tuple[int, int], sprite_id: str
) -> None:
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
                raise ValueError(
                    f"{sprite_id}: non-binary alpha {a} at ({x}, {y})"
                )
            if a == 255:
                opaque_count += 1
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(
                        f"{sprite_id}: forbidden #000000 pixel at ({x}, {y})"
                    )
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely blank")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(2026)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-seahorse-bronze", (32, 48), draw_seahorse_bronze()),
        ("fa-lime-wedge-hamper", (32, 32), draw_lime_wedge_hamper()),
        ("fa-oarblade-xylophone", (48, 32), draw_oarblade_xylophone()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()