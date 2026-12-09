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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    (rgba[0], rgba[1], rgba[2]) for ramp in RAMPS.values() for rgba in ramp
}


def set_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        set_px(img, x, y, color)


def draw_lifting_stone() -> Image.Image:
    """
    fa-dwarven-lifting-stone (32x32):
    Big round grey boulder lying on the ground in 3/4 top-down view,
    rough faceted stone texture with chips, NO front slot, and a thick
    forged iron ring handle bolted onto its top plane.
    """
    random.seed(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    pav = RAMPS["pavement"]
    asp = RAMPS["asphalt"]
    stl = RAMPS["steel"]

    # 1. Opaque ground contact shadow under & slightly bottom-right of the boulder
    shadow_spans = [
        (26, 27, 28, asp[1]),
        (27, 5, 29, asp[1]),
        (27, 8, 27, asp[0]),
        (28, 4, 29, asp[1]),
        (28, 7, 27, asp[0]),
        (29, 6, 28, asp[1]),
        (29, 9, 25, asp[0]),
        (30, 10, 24, asp[1]),
    ]
    for y, x0, x1, col in shadow_spans:
        hline(img, x0, x1, y, col)

    # 2. Organic heavy grey boulder silhouette (y=8..28, x=2..28)
    # Includes a chipped left-edge bite at y=15 and subtle rocky asymmetry
    row_spans: dict[int, tuple[int, int]] = {
        8: (11, 20),
        9: (8, 23),
        10: (6, 25),
        11: (5, 26),
        12: (4, 27),
        13: (4, 27),
        14: (3, 27),
        15: (4, 28),  # 1px left chip indentation
        16: (3, 28),
        17: (3, 28),
        18: (2, 28),
        19: (2, 28),
        20: (2, 28),
        21: (2, 28),
        22: (3, 28),
        23: (3, 27),
        24: (4, 27),
        25: (4, 26),
        26: (5, 25),
        27: (7, 24),
        28: (9, 22),
    }

    in_boulder: set[tuple[int, int]] = set()
    for y, (x0, x1) in row_spans.items():
        for x in range(x0, x1 + 1):
            in_boulder.add((x, y))

    # Voronoi rock-plane seeds (fx, fy, shade_delta) for rough chunky stone facets
    facets = [
        (9, 11, 0.55),
        (15, 10, 0.30),
        (21, 12, 0.05),
        (6, 14, 0.45),
        (11, 15, 0.35),
        (17, 15, 0.10),
        (23, 15, -0.25),
        (5, 19, 0.15),
        (11, 19, 0.05),
        (16, 19, -0.15),
        (22, 19, -0.45),
        (7, 23, -0.25),
        (13, 23, -0.35),
        (19, 23, -0.65),
        (25, 22, -0.85),
        (11, 26, -0.70),
        (18, 26, -0.95),
    ]

    for (x, y) in in_boulder:
        # Watertight 1px material outline along boulder silhouette
        is_edge = any(
            (x + dx, y + dy) not in in_boulder
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            set_px(img, x, y, pav[0])
            continue

        # Nearest rocky facet cell (horizontally weighted for natural boulder strata)
        best_d = 10**9
        f_delta = 0.0
        for fx, fy, fd in facets:
            d = (x - fx) * (x - fx) + 2 * (y - fy) * (y - fy)
            if d < best_d:
                best_d = d
                f_delta = fd

        # 3/4 top-down lighting: top plane (y <= 15) faces up toward top-left light;
        # front/bottom-right belly curves away into shadow
        top_plane_boost = 0.55 if y <= 15 else (0.20 if y == 16 else -0.15)
        light_val = (
            3.35
            + top_plane_boost
            - (x - 10.0) * 0.095
            - (y - 12.0) * 0.135
            + f_delta
        )

        idx = int(round(light_val))
        idx = max(1, min(5, idx))
        set_px(img, x, y, pav[idx])

    # 3. Hand-crafted stone highlights, rough chips, and natural hairline cracks
    # Top-left crown rim highlights
    for px_x, px_y in [(7, 11), (8, 10), (9, 10), (6, 12), (5, 13)]:
        set_px(img, px_x, px_y, pav[6])

    # Left silhouette chip shelf (below y=15 notch)
    set_px(img, 5, 15, pav[2])
    set_px(img, 4, 16, pav[6])
    set_px(img, 5, 16, pav[6])
    set_px(img, 6, 16, pav[5])

    # Upper-left brow rock chip (pit + lit lower-right catch lip, off-center)
    set_px(img, 7, 18, pav[2])
    set_px(img, 8, 18, pav[1])
    set_px(img, 7, 19, pav[2])
    set_px(img, 8, 19, pav[5])
    set_px(img, 9, 19, pav[6])
    set_px(img, 9, 18, pav[5])

    # Right shoulder stone nick
    set_px(img, 24, 13, pav[1])
    set_px(img, 25, 13, pav[1])
    set_px(img, 24, 14, pav[4])
    set_px(img, 25, 14, pav[3])

    # Lower-left-center chipped flake on boulder belly
    set_px(img, 12, 23, pav[1])
    set_px(img, 13, 23, pav[1])
    set_px(img, 12, 24, pav[4])
    set_px(img, 13, 24, pav[4])
    set_px(img, 14, 24, pav[3])

    # Natural jagged stone fissure on right-front face
    crack_dark = [(21, 18), (20, 19), (20, 20), (19, 20), (21, 21), (22, 22), (22, 23)]
    for cx, cy in crack_dark:
        set_px(img, cx, cy, pav[1])
    for cx, cy in [(21, 19), (21, 20), (20, 21)]:
        set_px(img, cx, cy, pav[3])

    # Subtle brow facet ridge transitions separating 3/4 top plane from front belly
    for rx, ry in [(10, 16), (11, 16), (14, 16), (15, 16)]:
        set_px(img, rx, ry, pav[5])
    for rx, ry in [(18, 16), (19, 16)]:
        set_px(img, rx, ry, pav[4])

    # 4. Cast shadow of the bolted iron mount & ring onto the boulder's top plane
    for sx in range(10, 23):
        set_px(img, sx, 13, pav[2])
    for sx in range(12, 24):
        set_px(img, sx, 14, pav[2] if sx < 19 else pav[1])
    for sx, sy in [(22, 11), (23, 11), (22, 12), (23, 12), (24, 12), (23, 13)]:
        set_px(img, sx, sy, pav[2])

    # 5. Bolted Iron Saddle Baseplate on the boulder's top plane (x=9..22, y=10..13)
    draw.rectangle([10, 10, 21, 13], fill=stl[0])
    draw.rectangle([9, 11, 22, 12], fill=stl[0])

    # Plate top & front bevel
    hline(img, 10, 14, 11, stl[4])
    hline(img, 15, 21, 11, stl[3])
    hline(img, 10, 14, 12, stl[2])
    hline(img, 15, 21, 12, stl[1])

    # Left bolt head (x=10..11, y=11..12)
    set_px(img, 10, 11, stl[6])
    set_px(img, 11, 11, stl[4])
    set_px(img, 10, 12, stl[3])
    set_px(img, 11, 12, stl[0])

    # Right bolt head (x=20..21, y=11..12)
    set_px(img, 20, 11, stl[5])
    set_px(img, 21, 11, stl[3])
    set_px(img, 20, 12, stl[2])
    set_px(img, 21, 12, stl[0])

    # 6. Thick Forged Iron Ring Handle rising from the top mount (x=10..21, y=1..10)
    # Clear circular hole in the center at y=4..7 (alpha=0)
    transparent = (0, 0, 0, 0)

    # Row y=1: top outer outline
    hline(img, 13, 18, 1, stl[0])

    # Row y=2: bright upper arch of ring
    set_px(img, 11, 2, stl[0])
    set_px(img, 12, 2, stl[0])
    ring_y2 = [stl[6], stl[6], stl[5], stl[5], stl[4], stl[3]]
    for i, col in enumerate(ring_y2):
        set_px(img, 13 + i, 2, col)
    set_px(img, 19, 2, stl[0])
    set_px(img, 20, 2, stl[0])

    # Row y=3: upper thickness + top inner outline
    set_px(img, 10, 3, stl[0])
    set_px(img, 11, 3, stl[5])
    set_px(img, 12, 3, stl[6])
    set_px(img, 13, 3, stl[4])
    hline(img, 14, 17, 3, stl[0])
    set_px(img, 18, 3, stl[3])
    set_px(img, 19, 3, stl[4])
    set_px(img, 20, 3, stl[2])
    set_px(img, 21, 3, stl[0])

    # Row y=4: upper arc of circular hole (x=15..16 transparent)
    set_px(img, 10, 4, stl[0])
    set_px(img, 11, 4, stl[6])
    set_px(img, 12, 4, stl[4])
    set_px(img, 13, 4, stl[3])
    set_px(img, 14, 4, stl[0])
    set_px(img, 15, 4, transparent)
    set_px(img, 16, 4, transparent)
    set_px(img, 17, 4, stl[0])
    set_px(img, 18, 4, stl[3])
    set_px(img, 19, 4, stl[4])
    set_px(img, 20, 4, stl[2])
    set_px(img, 21, 4, stl[0])

    # Rows y=5..6: wide center of circular hole (x=14..17 transparent)
    for y in (5, 6):
        set_px(img, 10, y, stl[0])
        set_px(img, 11, y, stl[6] if y == 5 else stl[5])
        set_px(img, 12, y, stl[3])
        set_px(img, 13, y, stl[0])
        for hx in range(14, 18):
            set_px(img, hx, y, transparent)
        set_px(img, 18, y, stl[0])
        set_px(img, 19, y, stl[4] if y == 5 else stl[5])
        set_px(img, 20, y, stl[2] if y == 5 else stl[1])
        set_px(img, 21, y, stl[0])

    # Row y=7: lower arc of circular hole (x=15..16 transparent)
    set_px(img, 10, 7, stl[0])
    set_px(img, 11, 7, stl[4])
    set_px(img, 12, 7, stl[3])
    set_px(img, 13, 7, stl[2])
    set_px(img, 14, 7, stl[0])
    set_px(img, 15, 7, transparent)
    set_px(img, 16, 7, transparent)
    set_px(img, 17, 7, stl[0])
    set_px(img, 18, 7, stl[3])
    set_px(img, 19, 7, stl[2])
    set_px(img, 20, 7, stl[1])
    set_px(img, 21, 7, stl[0])

    # Row y=8: bottom outline of hole + lower ring limbs curving into staple
    set_px(img, 11, 8, stl[0])
    set_px(img, 12, 8, stl[3])
    set_px(img, 13, 8, stl[2])
    set_px(img, 14, 8, stl[1])
    set_px(img, 15, 8, stl[0])
    set_px(img, 16, 8, stl[0])
    set_px(img, 17, 8, stl[1])
    set_px(img, 18, 8, stl[2])
    set_px(img, 19, 8, stl[1])
    set_px(img, 20, 8, stl[0])

    # Rows y=9..12: lower ring tucked through the central iron U-staple clamp
    set_px(img, 12, 9, stl[0])
    set_px(img, 13, 9, stl[0])
    # Raised central U-staple collar clamping ring to baseplate (x=14..17, y=9..11)
    set_px(img, 14, 9, stl[5])
    set_px(img, 15, 9, stl[6])
    set_px(img, 16, 9, stl[4])
    set_px(img, 17, 9, stl[2])
    set_px(img, 18, 9, stl[0])
    set_px(img, 19, 9, stl[0])

    set_px(img, 13, 10, stl[0])
    set_px(img, 14, 10, stl[4])
    set_px(img, 15, 10, stl[5])
    set_px(img, 16, 10, stl[3])
    set_px(img, 17, 10, stl[1])
    set_px(img, 18, 10, stl[0])

    set_px(img, 13, 11, stl[0])
    set_px(img, 14, 11, stl[3])
    set_px(img, 15, 11, stl[3])
    set_px(img, 16, 11, stl[2])
    set_px(img, 17, 11, stl[1])
    set_px(img, 18, 11, stl[0])

    hline(img, 14, 17, 12, stl[0])

    return img


def draw_single_stone_tray(img: Image.Image, x0: int, y0: int, w: int = 21) -> None:
    """
    Draws one 3/4 top-down flat square stone tray (w px wide x 9 px tall:
    7 px foreshortened square top plane with 1 px raised rims + 2 px front slab).
    """
    ibu = RAMPS["ibushi"]
    x1 = x0 + w - 1

    # Back & bottom outer outlines + left & right vertical outlines
    hline(img, x0, x1, y0, ibu[0])
    hline(img, x0, x1, y0 + 8, ibu[0])
    for dy in range(1, 8):
        set_px(img, x0, y0 + dy, ibu[0])
        set_px(img, x1, y0 + dy, ibu[0])

    # y0+1: Back raised rim top surface (lit top-left to right)
    for dx in range(1, w - 1):
        col = ibu[7] if dx <= 5 else (ibu[6] if dx <= 14 else ibu[5])
        set_px(img, x0 + dx, y0 + 1, col)

    # y0+2..y0+5: Left & right raised rims + recessed hollow interior
    for dy in range(2, 6):
        set_px(img, x0 + 1, y0 + dy, ibu[7] if dy <= 3 else ibu[6])
        set_px(img, x1 - 1, y0 + dy, ibu[5])
        for dx in range(2, w - 2):
            # Inner drop shadow along top & left rim walls
            if dy == 2 or dx == 2:
                set_px(img, x0 + dx, y0 + dy, ibu[1])
            else:
                set_px(img, x0 + dx, y0 + dy, ibu[2])

    # y0+6: Front raised rim top surface
    for dx in range(1, w - 1):
        col = ibu[7] if dx <= 6 else (ibu[6] if dx <= 15 else ibu[5])
        set_px(img, x0 + dx, y0 + 6, col)

    # y0+7: Front vertical exterior stone face
    for dx in range(1, w - 1):
        col = ibu[5] if dx <= 5 else (ibu[4] if dx <= 14 else ibu[3])
        set_px(img, x0 + dx, y0 + 7, col)


def draw_iron_waffle_stack() -> Image.Image:
    """
    fa-dwarven-iron-waffle-stack (32x16):
    Stack of four flat square stone trays with raised rims, each offset
    a little, the top tray seen from above with a few tools in it.
    """
    random.seed(202)
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    ibu = RAMPS["ibushi"]
    asp = RAMPS["asphalt"]
    stl = RAMPS["steel"]
    fwd = RAMPS["floorwood"]
    brk = RAMPS["brick"]
    yel = RAMPS["yellow"]

    # 1. Opaque ground contact shadow under the staggered bottom trays
    hline(img, 4, 27, 15, asp[1])
    hline(img, 6, 25, 15, asp[0])
    # Shadow under Tray 2's right overhang (x=26..29, y=13..14)
    hline(img, 26, 28, 13, asp[0])
    set_px(img, 29, 13, asp[1])
    hline(img, 26, 28, 14, asp[1])
    # Soft shadow under Tray 3's left overhang
    hline(img, 3, 4, 11, asp[1])

    # 2. Four offset flat square stone trays stacked bottom-to-top (width=21 each)
    # Tray 1 (bottom): x=5..25, y=6..14  -> front face at y=13..14
    draw_single_stone_tray(img, 5, 6, 21)

    # Tray 2 (2nd): x=8..28, y=4..12 (offset +3 right) -> front face at y=11..12
    draw_single_stone_tray(img, 8, 4, 21)
    # Under-overhang shading & stone chip on Tray 1's front face (y=13)
    hline(img, 9, 17, 13, ibu[4])
    hline(img, 18, 24, 13, ibu[3])
    set_px(img, 13, 13, ibu[2])  # small stone nick
    set_px(img, 14, 13, ibu[5])

    # Tray 3 (3rd): x=3..23, y=2..10 (offset -5 left) -> front face at y=9..10
    draw_single_stone_tray(img, 3, 2, 21)
    # Shadow cast by Tray 3 onto Tray 2's exposed right side & front face
    set_px(img, 24, 9, ibu[1])
    set_px(img, 24, 10, ibu[4])
    hline(img, 9, 15, 11, ibu[4])
    hline(img, 16, 23, 11, ibu[3])
    set_px(img, 19, 11, ibu[2])  # small stone nick
    set_px(img, 20, 11, ibu[4])

    # Tray 4 (top): x=6..26, y=0..8 (offset +3 right) -> top plane y=0..6, front y=7..8
    draw_single_stone_tray(img, 6, 0, 21)
    # Shadow cast by Tray 4 onto Tray 2's far-right rim (x=27, y=5..8) and Tray 3's front face
    for sy in range(5, 9):
        set_px(img, 27, sy, ibu[3])
    hline(img, 7, 14, 9, ibu[4])
    hline(img, 15, 22, 9, ibu[3])
    set_px(img, 10, 9, ibu[2])
    set_px(img, 11, 9, ibu[5])
    # Subtle stone nick on Tray 4's front rim & face
    set_px(img, 18, 6, ibu[4])
    set_px(img, 18, 7, ibu[2])
    set_px(img, 19, 7, ibu[5])

    # 3. Three distinct tools resting inside the top tray's recessed floor (x=8..24, y=2..5)
    # Tool A (left, x=9..14, y=2..5): Steel-headed hammer with warm wood handle
    set_px(img, 9, 2, stl[6])
    set_px(img, 10, 2, stl[5])
    set_px(img, 9, 3, stl[5])
    set_px(img, 10, 3, stl[4])
    set_px(img, 9, 4, stl[3])
    set_px(img, 10, 4, stl[2])
    set_px(img, 9, 5, stl[0])
    set_px(img, 10, 5, stl[0])

    set_px(img, 11, 3, fwd[5])
    set_px(img, 12, 3, fwd[5])
    set_px(img, 13, 3, fwd[4])
    set_px(img, 14, 3, fwd[3])
    set_px(img, 11, 4, fwd[1])
    set_px(img, 12, 4, fwd[0])
    set_px(img, 13, 4, fwd[0])
    set_px(img, 14, 4, fwd[0])

    # Tool B (center, x=16..18, y=2..5): Flared steel stone-chisel with red-brown handle
    set_px(img, 16, 2, stl[6])
    set_px(img, 17, 2, stl[6])
    set_px(img, 18, 2, stl[5])
    set_px(img, 16, 3, stl[0])
    set_px(img, 17, 3, stl[4])
    set_px(img, 18, 3, stl[0])
    set_px(img, 16, 4, brk[0])
    set_px(img, 17, 4, brk[6])
    set_px(img, 18, 4, brk[0])
    set_px(img, 17, 5, brk[3])
    set_px(img, 18, 5, brk[0])

    # Tool C (right, x=20..23, y=2..5): Gleaming brass mason's L-square
    set_px(img, 20, 2, yel[5])
    set_px(img, 21, 2, yel[5])
    set_px(img, 22, 2, yel[4])
    set_px(img, 23, 2, yel[3])
    set_px(img, 20, 3, yel[4])
    set_px(img, 21, 3, yel[0])
    set_px(img, 22, 3, yel[0])
    set_px(img, 23, 3, yel[0])
    set_px(img, 20, 4, yel[4])
    set_px(img, 21, 4, yel[0])
    set_px(img, 20, 5, yel[2])
    set_px(img, 21, 5, yel[0])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-lifting-stone", (32, 32), draw_lifting_stone()),
        ("fa-dwarven-iron-waffle-stack", (32, 16), draw_iron_waffle_stack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()