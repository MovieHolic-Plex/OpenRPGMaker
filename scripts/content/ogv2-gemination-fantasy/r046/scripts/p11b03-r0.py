import os
import sys
from PIL import Image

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
VALID_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, color)


def draw_wheel_10x10(img, x0, y0, dark_back=False):
    """Draws a 10x10 wooden spoked cart wheel with an iron tire and 3D rim thickness."""
    ib = PAL["ibushi"]
    wd = PAL["wood"]
    st = PAL["steel"]

    # Smooth 10x10 circle row spans: [4, 6, 8, 10, 10, 10, 10, 8, 6, 4]
    spans = [
        (3, 6),
        (2, 7),
        (1, 8),
        (0, 9),
        (0, 9),
        (0, 9),
        (0, 9),
        (1, 8),
        (2, 7),
        (3, 6),
    ]

    # 1px 3/4 left tire thickness extrusion
    for dy, (sx, ex) in enumerate(spans):
        for dx in range(sx, sx + 2):
            c = ib[0] if (dy in (0, 9) or dx == sx) else (ib[2] if dy < 5 else ib[1])
            px(img, x0 + dx - 1, y0 + dy, c)

    if dark_back:
        # Far wheel shaded slightly darker so it recedes behind the oak cart bed
        for dy, (sx, ex) in enumerate(spans):
            for dx in range(sx, ex + 1):
                is_edge = (
                    dy == 0
                    or dy == 9
                    or dx == sx
                    or dx == ex
                    or dx < spans[dy - 1][0]
                    or dx > spans[dy - 1][1]
                    or dx < spans[dy + 1][0]
                    or dx > spans[dy + 1][1]
                )
                if is_edge:
                    px(img, x0 + dx, y0 + dy, ib[0])
                else:
                    px(img, x0 + dx, y0 + dy, wd[2] if (dx + dy < 8) else wd[1])
        # Spoke recesses inside far wheel
        for dx, dy in [(3, 3), (6, 3), (3, 6), (6, 6)]:
            px(img, x0 + dx, y0 + dy, wd[0])
        rect(img, x0 + 4, y0 + 4, x0 + 5, y0 + 5, ib[2])
        return

    # Front wheel: outer iron tire outline + metallic sheen
    for dy, (sx, ex) in enumerate(spans):
        for dx in range(sx, ex + 1):
            px(img, x0 + dx, y0 + dy, ib[0])

    # Inner wooden felloe ring (8x8 circle: spans [2, 6, 8, 8, 8, 8, 6, 2] inside)
    inner_spans = [
        None,
        (3, 6),
        (2, 7),
        (1, 8),
        (1, 8),
        (1, 8),
        (1, 8),
        (2, 7),
        (3, 6),
        None,
    ]
    for dy in range(1, 9):
        sx, ex = inner_spans[dy]
        for dx in range(sx, ex + 1):
            if dx + dy <= 6:
                c = wd[6] if (dx + dy <= 5) else wd[5]
            elif dx + dy <= 10:
                c = wd[4]
            else:
                c = wd[2]
            px(img, x0 + dx, y0 + dy, c)

    # Dark spoke openings (4 recessed quadrants in 6x6 center: dx,dy in 2..7)
    gaps = [
        (3, 2), (2, 3), (3, 3),
        (6, 2), (7, 3), (6, 3),
        (2, 6), (3, 7), (3, 6),
        (6, 6), (7, 6), (6, 7),
    ]
    for dx, dy in gaps:
        px(img, x0 + dx, y0 + dy, wd[0])

    # 4 sturdy cross-spokes
    # Top spoke
    px(img, x0 + 4, y0 + 2, wd[5])
    px(img, x0 + 5, y0 + 2, wd[4])
    px(img, x0 + 4, y0 + 3, wd[5])
    px(img, x0 + 5, y0 + 3, wd[4])
    # Left spoke
    px(img, x0 + 2, y0 + 4, wd[5])
    px(img, x0 + 3, y0 + 4, wd[5])
    px(img, x0 + 2, y0 + 5, wd[4])
    px(img, x0 + 3, y0 + 5, wd[4])
    # Right spoke
    px(img, x0 + 6, y0 + 4, wd[4])
    px(img, x0 + 7, y0 + 4, wd[3])
    px(img, x0 + 6, y0 + 5, wd[3])
    px(img, x0 + 7, y0 + 5, wd[2])
    # Bottom spoke
    px(img, x0 + 4, y0 + 6, wd[3])
    px(img, x0 + 5, y0 + 6, wd[2])
    px(img, x0 + 4, y0 + 7, wd[3])
    px(img, x0 + 5, y0 + 7, wd[2])

    # Central iron-banded protruding axle hub (2x2 center + iron ring)
    px(img, x0 + 4, y0 + 4, st[6])
    px(img, x0 + 5, y0 + 4, st[4])
    px(img, x0 + 4, y0 + 5, st[3])
    px(img, x0 + 5, y0 + 5, ib[1])

    # Subtle metallic catch-lights on upper-left iron tire rim
    px(img, x0 + 2, y0 + 1, ib[3])
    px(img, x0 + 1, y0 + 2, ib[3])


def draw_bent_anvil_cart():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    st = PAL["steel"]
    wd = PAL["wood"]
    ib = PAL["ibushi"]
    fw = PAL["floorwood"]
    yl = PAL["yellow"]
    asp = PAL["asphalt"]

    # ------------------------------------------------------------------
    # 1. OPAQUE GROUND CONTACT SHADOW
    # ------------------------------------------------------------------
    # Soft outer shadow fringe (asphalt[1]) and deeper core (asphalt[0])
    hline(img, 9, 19, 25, asp[1])
    hline(img, 10, 34, 26, asp[1])
    hline(img, 11, 41, 27, asp[1])
    hline(img, 10, 45, 28, asp[1])
    hline(img, 11, 45, 29, asp[1])
    hline(img, 13, 20, 30, asp[1])

    # Darker core under wheels, low bed, and resting handle tip
    hline(img, 11, 18, 25, asp[0])
    hline(img, 12, 26, 27, asp[0])
    hline(img, 12, 24, 28, asp[0])
    hline(img, 40, 44, 28, asp[0])
    hline(img, 13, 20, 29, asp[0])
    hline(img, 41, 44, 29, asp[0])

    # ------------------------------------------------------------------
    # 2. FAR WHEEL (peeking behind front-left of cart bed, clear of horn)
    # ------------------------------------------------------------------
    draw_wheel_10x10(img, 9, 14, dark_back=True)

    # ------------------------------------------------------------------
    # 3. FAR PULL-HANDLE SHAFT (back-right of cart sloping gently to handle)
    # ------------------------------------------------------------------
    far_shaft_tops = [
        (36, 15), (37, 15), (38, 16), (39, 16), (40, 17),
        (41, 18), (42, 18), (43, 19), (44, 20), (45, 20),
    ]
    for x, yt in far_shaft_tops:
        px(img, x, yt, wd[0])
        px(img, x, yt + 1, wd[5])
        px(img, x, yt + 2, wd[3])
        px(img, x, yt + 3, wd[0])
    px(img, 46, 21, wd[0])
    px(img, 46, 22, wd[0])

    # ------------------------------------------------------------------
    # 4. LOW HORIZONTAL OAK CART BED (3/4 top deck y=15..20, front beam y=21..24)
    # ------------------------------------------------------------------
    # Top-back outline
    hline(img, 10, 37, 15, wd[0])

    # Top oak planks (3 planks separated by subtle dark grain seams)
    hline(img, 11, 36, 16, wd[5])
    hline(img, 11, 15, 16, wd[6])
    hline(img, 11, 36, 17, wd[3])  # plank seam 1
    hline(img, 11, 36, 18, wd[5])
    hline(img, 11, 36, 19, wd[4])  # plank seam 2 / front plank
    hline(img, 11, 20, 19, wd[5])
    hline(img, 11, 36, 20, wd[6])  # lit front rail top bevel
    hline(img, 29, 36, 20, wd[5])

    # Cast shadow on oak deck directly beneath the overhanging anvil heel
    rect(img, 30, 16, 36, 18, wd[2])
    hline(img, 31, 35, 17, wd[1])

    # Wood grain details on top planks
    px(img, 12, 17, wd[4])
    px(img, 33, 19, wd[3])
    px(img, 35, 19, wd[2])

    # Front vertical oak side-beam (y=21..24)
    hline(img, 10, 36, 21, wd[4])
    hline(img, 11, 25, 21, wd[5])
    hline(img, 10, 36, 22, wd[3])
    hline(img, 22, 28, 22, wd[4])
    px(img, 26, 22, wd[2])  # oak knot
    px(img, 31, 22, wd[2])
    hline(img, 10, 36, 23, wd[2])
    hline(img, 25, 36, 23, wd[1])
    hline(img, 10, 37, 24, wd[0])

    # Left & right vertical bed outlines + shaded right end-face
    for y in range(16, 24):
        px(img, 10, y, wd[0])
        px(img, 36, y, wd[2] if y < 20 else wd[1])
        px(img, 37, y, wd[0])

    # Wrought-iron corner brackets on bed corners + axle bolster
    for y in range(20, 24):
        px(img, 10, y, ib[0])
        px(img, 11, y, ib[3] if y == 20 else ib[2])
        px(img, 35, y, ib[2] if y < 22 else ib[1])
        px(img, 36, y, ib[0])
    px(img, 11, 22, st[5])  # front-left iron bolt rivet
    px(img, 35, 21, st[4])  # rear-right iron bolt rivet
    rect(img, 21, 24, 23, 25, ib[0])
    px(img, 22, 24, ib[2])

    # ------------------------------------------------------------------
    # 5. BROAD CLASSIC STEEL ANVIL (sitting flat/level, horn pointing left)
    # ------------------------------------------------------------------
    # 5a. Main flat 3/4 top working face (x=14..36, y=2..7)
    hline(img, 14, 35, 2, st[0])
    px(img, 13, 3, st[0])
    hline(img, 14, 24, 3, st[6])
    hline(img, 25, 35, 3, st[5])
    px(img, 36, 3, st[0])

    for y in range(4, 7):
        hline(img, 14, 35, y, st[5])
        px(img, 36, y, st[2])  # right heel end bevel
        px(img, 37, y, st[0])  # right heel outline

    # Subtle hammer-wear highlights & texture on flat steel face
    px(img, 16, 4, st[6])
    px(img, 17, 4, st[6])
    px(img, 15, 5, st[6])
    px(img, 21, 5, st[4])
    px(img, 22, 5, st[4])
    px(img, 26, 4, st[4])

    # Classic square hardy hole & round pritchel hole near the heel
    px(img, 31, 4, st[0])
    px(img, 32, 4, st[0])
    px(img, 31, 5, st[1])
    px(img, 32, 5, st[2])
    px(img, 32, 6, st[6])  # rim catch-light
    px(img, 33, 5, st[6])  # rim catch-light
    px(img, 34, 4, st[0])  # pritchel hole
    px(img, 34, 5, st[6])

    # Front gleaming top-face bevel ridge (y=7)
    hline(img, 14, 28, 7, st[6])
    hline(img, 29, 35, 7, st[5])
    px(img, 36, 7, st[2])
    px(img, 37, 7, st[0])

    # 5b. Cutting table / step (x=11..13, stepped down 1-2 px left of face)
    for y in range(4, 7):
        px(img, 13, y, st[3])
    px(img, 13, 7, st[4])
    hline(img, 11, 12, 4, st[0])
    hline(img, 11, 12, 5, st[5])
    px(img, 11, 5, st[6])
    hline(img, 11, 12, 6, st[5])
    hline(img, 11, 12, 7, st[6])

    # 5c. Sideways conical horn / bick overhanging front-left & axle (x=2..10)
    horn_cols = {
        10: [(4, 0), (5, 5), (6, 6), (7, 4), (8, 3), (9, 2), (10, 0)],
        9:  [(5, 0), (6, 6), (7, 5), (8, 3), (9, 1), (10, 0)],
        8:  [(5, 0), (6, 6), (7, 5), (8, 3), (9, 0)],
        7:  [(5, 0), (6, 6), (7, 4), (8, 2), (9, 0)],
        6:  [(6, 0), (7, 6), (8, 3), (9, 0)],
        5:  [(6, 0), (7, 5), (8, 2), (9, 0)],
        4:  [(6, 0), (7, 5), (8, 0)],
        3:  [(6, 0), (7, 4), (8, 0)],
        2:  [(7, 0)],
    }
    for x, col_pixels in horn_cols.items():
        for y, shade_idx in col_pixels:
            px(img, x, y, st[shade_idx])

    # 5d. Upper forged body & overhanging heel (y=8..11)
    px(img, 11, 8, st[0])
    hline(img, 12, 14, 8, st[3])
    hline(img, 15, 27, 8, st[4])
    hline(img, 28, 35, 8, st[3])
    px(img, 36, 8, st[2])
    px(img, 37, 8, st[0])

    px(img, 11, 9, st[0])
    hline(img, 12, 14, 9, st[2])
    hline(img, 15, 25, 9, st[3])
    hline(img, 26, 35, 9, st[2])
    px(img, 36, 9, st[1])
    px(img, 37, 9, st[0])

    # Sharp cantilevered heel overhang cuts inward at y=10 (x=30..36)
    px(img, 11, 10, st[0])
    px(img, 12, 10, st[0])
    hline(img, 13, 23, 10, st[3])
    hline(img, 24, 29, 10, st[2])
    hline(img, 30, 36, 10, st[0])

    px(img, 13, 11, st[0])
    px(img, 14, 11, st[0])
    hline(img, 15, 23, 11, st[2])
    hline(img, 24, 28, 11, st[1])
    px(img, 29, 11, st[0])
    px(img, 30, 11, st[0])

    # 5e. Deeply pinched narrow waist (y=12..14)
    px(img, 15, 12, st[0])
    hline(img, 16, 18, 12, st[3])
    hline(img, 19, 24, 12, st[2])
    hline(img, 25, 27, 12, st[1])
    px(img, 28, 12, st[0])

    px(img, 16, 13, st[0])
    hline(img, 17, 19, 13, st[3])
    hline(img, 20, 24, 13, st[2])
    hline(img, 25, 26, 13, st[1])
    px(img, 27, 13, st[0])

    px(img, 15, 14, st[0])
    hline(img, 16, 19, 14, st[4])
    hline(img, 20, 24, 14, st[2])
    hline(img, 25, 27, 14, st[1])
    px(img, 28, 14, st[0])

    # 5f. Wide splayed anvil feet with center arch cutout (y=15..18)
    px(img, 13, 15, st[0])
    px(img, 14, 15, st[6])  # top-lit left foot flare
    px(img, 15, 15, st[5])
    hline(img, 16, 20, 15, st[4])
    hline(img, 21, 26, 15, st[3])
    hline(img, 27, 29, 15, st[4])  # top-lit right foot flare
    px(img, 30, 15, st[0])

    px(img, 12, 16, st[0])
    hline(img, 13, 16, 16, st[5])
    hline(img, 17, 19, 16, st[3])
    hline(img, 20, 23, 16, st[0])  # top of center base arch
    hline(img, 24, 28, 16, st[3])
    hline(img, 29, 30, 16, st[2])
    px(img, 31, 16, st[0])

    # Left foot (y=17..18)
    px(img, 12, 17, st[0])
    hline(img, 13, 15, 17, st[4])
    hline(img, 16, 18, 17, st[3])
    px(img, 19, 17, st[0])
    hline(img, 12, 19, 18, st[0])

    # Deep shadow inside center arch on the oak bed (x=20..23, y=17..18)
    hline(img, 20, 23, 17, wd[1])
    hline(img, 20, 23, 18, wd[2])

    # Right foot (y=17..18)
    px(img, 24, 17, st[0])
    hline(img, 25, 27, 17, st[3])
    hline(img, 28, 30, 17, st[2])
    px(img, 31, 17, st[0])
    hline(img, 24, 31, 18, st[0])

    # ------------------------------------------------------------------
    # 6. LEATHER STRAPS & BRASS BUCKLES LASHING TAIL BETWEEN HANDLES
    # ------------------------------------------------------------------
    # Rear strap securing the anvil's rear foot & tail down between the handles
    for y in range(14, 22):
        px(img, 27, y, fw[0])
        px(img, 28, y, fw[4] if y < 17 else fw[3])
        px(img, 29, y, fw[2] if y < 19 else fw[1])
        px(img, 30, y, fw[0])
    # Brass buckle on rear strap
    px(img, 28, 19, yl[4])
    px(img, 29, 19, yl[3])
    px(img, 28, 20, yl[2])

    # Taut leather tie-back lashing from tail heel down between the handle mounts
    lashing_pts = [
        (31, 10), (32, 11), (33, 12), (33, 13), (34, 14), (35, 15),
        (31, 16), (32, 17), (33, 18), (34, 19), (35, 20),
    ]
    for lx, ly in lashing_pts:
        px(img, lx, ly, fw[3])
        px(img, lx + 1, ly, fw[0])
    px(img, 31, 9, fw[4])
    px(img, 32, 9, fw[3])
    px(img, 32, 10, fw[2])

    # Front hold-down strap across front foot
    for y in range(15, 21):
        px(img, 14, y, fw[0])
        px(img, 15, y, fw[4] if y < 18 else fw[3])
        px(img, 16, y, fw[0])
    px(img, 15, 19, yl[4])

    # ------------------------------------------------------------------
    # 7. NEAR PULL-HANDLE SHAFT & 3/4 TRANSVERSE CROSSBAR PULL-HANDLE
    # ------------------------------------------------------------------
    near_shaft_tops = [
        (36, 21), (37, 21), (38, 22), (39, 23),
        (40, 23), (41, 24), (42, 25), (43, 25),
    ]
    for x, yt in near_shaft_tops:
        px(img, x, yt, wd[0])
        px(img, x, yt + 1, wd[6] if x < 40 else wd[5])
        px(img, x, yt + 2, wd[4] if x < 40 else wd[3])
        px(img, x, yt + 3, wd[0])

    # Iron skid plate where the rear handle rests on the ground
    px(img, 42, 28, ib[0])
    px(img, 43, 28, ib[1])
    px(img, 44, 28, ib[0])

    # Transverse wooden pull-handle crossbar connecting (43,27) to (45,21)
    # Leaves x=38..42, y=20..24 open between the parallel oak shafts
    px(img, 44, 21, wd[0])
    px(img, 45, 21, st[5])  # far handle joint bolt
    px(img, 46, 21, wd[0])

    px(img, 44, 22, wd[6])
    px(img, 45, 22, wd[4])
    px(img, 46, 22, wd[0])

    px(img, 43, 23, wd[0])
    px(img, 44, 23, wd[6])
    px(img, 45, 23, wd[4])
    px(img, 46, 23, wd[0])

    px(img, 43, 24, wd[0])
    px(img, 44, 24, wd[6])
    px(img, 45, 24, wd[3])
    px(img, 46, 24, wd[0])

    px(img, 43, 25, wd[6])
    px(img, 44, 25, wd[4])
    px(img, 45, 25, wd[0])

    px(img, 43, 26, wd[5])
    px(img, 44, 26, wd[3])
    px(img, 45, 26, wd[0])

    px(img, 43, 27, st[5])  # near handle joint bolt
    px(img, 44, 27, wd[0])

    # ------------------------------------------------------------------
    # 8. NEAR WHEEL (mounted on front oak rail, axle under overhanging horn)
    # ------------------------------------------------------------------
    draw_wheel_10x10(img, 12, 20, dark_back=False)

    return img


def verify_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"Color ({r}, {g}, {b}) at ({x}, {y}) is not in the locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_bent_anvil_cart()
    verify_sprite(sprite, (48, 32))
    out_path = os.path.join(out_dir, "fa-bent-anvil-cart.png")
    sprite.save(out_path, "PNG")


if __name__ == "__main__":
    main()