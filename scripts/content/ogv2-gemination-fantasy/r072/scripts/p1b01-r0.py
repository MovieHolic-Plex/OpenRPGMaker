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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RAMP_RGBA: dict[str, list[tuple[int, int, int, int]]] = {
    name: [(*hex_to_rgb(hx), 255) for hx in shades]
    for name, shades in PALETTE.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    hex_to_rgb(hx) for shades in PALETTE.values() for hx in shades
}


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return RAMP_RGBA[ramp][idx]


def put(img: Image.Image, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def hline(img: Image.Image, x1: int, x2: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, rgba)


def in_ellipse(x: float, y: float, cx: float, cy: float, rx: float, ry: float) -> bool:
    if rx <= 0 or ry <= 0:
        return False
    dx = (x - cx) / rx
    dy = (y - cy) / ry
    return (dx * dx + dy * dy) <= 1.0


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) is not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_birch_bark_cooler() -> Image.Image:
    """32x32 low white birch-bark tub with three clay bottles neck-deep in blue water
    and a wide overlapping bark seam down the front."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    cx = 15.5
    cy_top, rx_top, ry_top = 12.6, 13.2, 5.2
    cy_bot, rx_bot, ry_bot = 23.8, 11.6, 4.6

    # 1. Soft opaque contact shadow beneath base (shifted slightly down-right)
    for y in range(21, 31):
        for x in range(3, 30):
            if in_ellipse(x, y, cx + 0.6, cy_bot + 1.3, rx_bot + 0.8, ry_bot + 0.5):
                if in_ellipse(x, y, cx + 0.4, cy_bot + 1.0, rx_bot - 0.5, ry_bot - 0.1):
                    put(img, x, y, col("ink", 0))
                else:
                    put(img, x, y, col("pavement", 0))

    # Precompute 3D tapered tub frustum mask and top plane mask
    tub_mask = set()
    top_mask = set()
    steps = 64
    for s in range(steps + 1):
        t = s / steps
        cy_s = cy_bot * (1.0 - t) + cy_top * t
        rx_s = rx_bot * (1.0 - t) + rx_top * t
        ry_s = ry_bot * (1.0 - t) + ry_top * t
        for y in range(6, 30):
            for x in range(1, 31):
                if in_ellipse(x, y, cx, cy_s, rx_s, ry_s):
                    tub_mask.add((x, y))

    for y in range(6, 20):
        for x in range(1, 31):
            # Wide overlapping front flap (x=12..18) sits slightly proud on the front rim
            rx_eff = rx_top
            ry_eff = ry_top + (0.35 if (12 <= x <= 18 and y >= 15) else 0.0)
            if in_ellipse(x, y, cx, cy_top, rx_eff, ry_eff):
                top_mask.add((x, y))
                tub_mask.add((x, y))

    wall_mask = tub_mask - top_mask

    # 2. Front birch-bark wall with cylindrical shading + wide overlapping seam (x=12..19)
    for (x, y) in sorted(wall_mask):
        is_outer_edge = any(
            (x + dx, y + dy) not in tub_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outer_edge:
            put(img, x, y, col("white", 0))
            continue

        is_near_bottom = (x, y + 2) not in tub_mask

        # Cylindrical birch shading + wide front overlapping sheet (x=12..18 overlapping onto x=19+)
        if x <= 4:
            shade = 4
        elif x <= 8:
            shade = 6
        elif x <= 11:
            shade = 5
        elif x == 12:
            # Left crease where the wide outer birch flap begins its overlap zone
            shade = 3
        elif 13 <= x <= 17:
            # Smooth overlapping front bark sheet catching top-left light
            shade = 5 if x <= 15 else 4
        elif x == 18:
            # Raised overlapping bark cut-edge highlight
            shade = 6
        elif x == 19:
            # Crisp vertical seam shadow right under the overlapped bark edge
            shade = 0
        elif x == 20:
            # Soft ambient shadow beside the seam
            shade = 2
        elif x <= 23:
            shade = 3
        elif x <= 26:
            shade = 2
        else:
            shade = 1

        if is_near_bottom and shade > 1 and x != 19:
            shade -= 1

        if x == 18 and (y % 2 == 1) and not is_near_bottom:
            # Warm inner tan bark edge glimpse along the thick overlapping sheet edge
            put(img, x, y, col("cream", 4))
        else:
            put(img, x, y, col("white", shade))

    # Horizontal birch bark lenticels (dark bark dashes)
    lenticels = [
        (5, 20, 2, col("white", 2)),
        (7, 18, 3, col("white", 2)),
        (8, 23, 3, col("stone", 2)),
        (6, 25, 2, col("white", 2)),
        (14, 21, 3, col("white", 2)),
        (13, 25, 3, col("stone", 2)),
        (22, 19, 3, col("stone", 1)),
        (21, 24, 3, col("stone", 1)),
        (25, 21, 2, col("white", 1)),
    ]
    for lx, ly, length, lcol in lenticels:
        for dx in range(length):
            px = lx + dx
            if (px, ly) in wall_mask and (px + 1, ly) in tub_mask and (px, ly + 1) in tub_mask:
                put(img, px, ly, lcol)

    # Spruce-root stitches fastening the wide overlapping bark seam down the front
    for sy in (20, 23, 26):
        if (17, sy) in wall_mask and (20, sy) in wall_mask:
            put(img, 16, sy, col("wood", 1))
            put(img, 17, sy, col("cedar", 5))
            put(img, 18, sy, col("cedar", 4))
            put(img, 19, sy, col("cedar", 2))
            put(img, 20, sy, col("wood", 0))

    # 3. Top rolled birch rim, warm inner bark wall, and cool blue water pool
    basin_mask = set()
    water_mask = set()
    for (x, y) in sorted(top_mask):
        is_rim_outer = any(
            (x + dx, y + dy) not in top_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        in_basin = in_ellipse(x, y, cx, cy_top + 0.25, rx_top - 1.8, ry_top - 1.35)
        if not in_basin:
            if is_rim_outer:
                # Outer rim outline in white[0], inner front rim edge highlighted
                if (x, y + 1) in wall_mask:
                    if x == 19:
                        put(img, x, y, col("white", 0))
                    elif x <= 18:
                        put(img, x, y, col("white", 6 if x <= 14 or x == 18 else 5))
                    else:
                        put(img, x, y, col("white", 3 if x <= 24 else 2))
                else:
                    put(img, x, y, col("white", 0))
            else:
                if x == 19 and y >= 15:
                    put(img, x, y, col("white", 1))
                elif x < 14 and y <= 13:
                    put(img, x, y, col("white", 6))
                elif x < 19:
                    put(img, x, y, col("white", 5))
                else:
                    put(img, x, y, col("white", 4 if y < 13 else 3))
        else:
            basin_mask.add((x, y))

    # Small spruce-root rim bindings along the birch rim
    for bx, by in ((4, 11), (4, 14), (19, 17), (27, 11), (27, 14)):
        if (bx, by) in top_mask and (bx, by) not in basin_mask:
            put(img, bx, by, col("cedar", 3))

    # Fill inner bark rim crescent & blue water surface
    for (x, y) in sorted(basin_mask):
        # Upper 1px inside back rim shows warm inner birch bark above water level
        in_water = in_ellipse(x, y, cx, cy_top + 0.85, rx_top - 1.9, ry_top - 1.65)
        if not in_water and y <= 12:
            if (x, y - 1) not in basin_mask:
                put(img, x, y, col("cream", 2 if x < 15 else 3))
            else:
                put(img, x, y, col("cream", 3 if x < 15 else 4))
        else:
            water_mask.add((x, y))
            # Water shading: deep blue shadow under left/back wall, bright pool center
            if (x - 1, y) not in basin_mask or (x, y - 1) not in water_mask:
                put(img, x, y, col("blue", 1 if x < 18 else 2))
            elif x >= 22 and y >= 13:
                put(img, x, y, col("blue", 2))
            elif 8 <= x <= 19 and 11 <= y <= 15:
                put(img, x, y, col("blue", 4))
            else:
                put(img, x, y, col("blue", 3))

    # Subtle open-water surface glints
    for gx, gy in ((6, 13), (7, 13), (20, 15), (21, 15)):
        if (gx, gy) in water_mask:
            put(img, gx, gy, col("blue", 5))

    # 4. Three clay bottles neck-deep in blue water (back-left, back-right, front-center)
    def draw_clay_bottle(bcx: int, wy: int) -> None:
        # Underwater dark shoulder silhouette + bright water meniscus ring
        for dx in range(-2, 3):
            px, py = bcx + dx, wy + 1
            if (px, py) in water_mask:
                put(img, px, py, col("blue", 1))
        meniscus = [
            (-3, col("glass", 6)),
            (-2, col("glass", 6)),
            (-1, col("glass", 6)),
            (0, col("blue", 5)),
            (1, col("blue", 5)),
            (2, col("blue", 5)),
            (3, col("blue", 4)),
        ]
        for dx, mcol in meniscus:
            px, py = bcx + dx, wy
            if (px, py) in water_mask:
                put(img, px, py, mcol)

        # Emergent upper clay shoulder (wy-1, wy-2, wy-3)
        row_wm1 = [
            col("brick", 0),
            col("brick", 5),
            col("brick", 6),
            col("brick", 4),
            col("brick", 3),
            col("brick", 2),
            col("brick", 0),
        ]
        row_wm2 = [
            col("brick", 0),
            col("brick", 5),
            col("brick", 6),
            col("brick", 4),
            col("brick", 2),
            col("brick", 1),
            col("brick", 0),
        ]
        for i, cval in enumerate(row_wm1):
            put(img, bcx - 3 + i, wy - 1, cval)
        for i, cval in enumerate(row_wm2):
            put(img, bcx - 3 + i, wy - 2, cval)

        # Narrow bottle neck (wy-3, wy-4, wy-5)
        neck_rows = [
            (wy - 3, [col("brick", 0), col("brick", 5), col("brick", 4), col("brick", 2), col("brick", 0)]),
            (wy - 4, [col("brick", 0), col("brick", 6), col("brick", 4), col("brick", 2), col("brick", 0)]),
            (wy - 5, [col("brick", 0), col("brick", 3), col("brick", 2), col("brick", 1), col("brick", 0)]),
        ]
        for ry, rcols in neck_rows:
            for i, cval in enumerate(rcols):
                put(img, bcx - 2 + i, ry, cval)

        # Flared terracotta bottle lip + snug straw cork stopper (wy-6 .. wy-9)
        lip_front = [
            col("brick", 0),
            col("brick", 5),
            col("brick", 6),
            col("brick", 5),
            col("brick", 4),
            col("brick", 2),
            col("brick", 0),
        ]
        lip_top = [
            col("brick", 0),
            col("brick", 6),
            col("straw", 4),
            col("straw", 3),
            col("straw", 1),
            col("brick", 3),
            col("brick", 0),
        ]
        cork_mid = [
            col("straw", 0),
            col("straw", 5),
            col("straw", 4),
            col("straw", 2),
            col("straw", 0),
        ]
        cork_top = [col("straw", 0), col("straw", 0), col("straw", 0)]

        for i, cval in enumerate(lip_front):
            put(img, bcx - 3 + i, wy - 6, cval)
        for i, cval in enumerate(lip_top):
            put(img, bcx - 3 + i, wy - 7, cval)
        for i, cval in enumerate(cork_mid):
            put(img, bcx - 2 + i, wy - 8, cval)
        for i, cval in enumerate(cork_top):
            put(img, bcx - 1 + i, wy - 9, cval)

    draw_clay_bottle(9, 12)
    draw_clay_bottle(22, 12)
    draw_clay_bottle(15, 15)

    return img


def draw_cornhusk_kneeler() -> Image.Image:
    """32x16 thick golden kneeling mat lying flat with broad husks braided into
    two joined ovals and blunt leaf ends fanning from either side."""
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Soft contact shadow beneath the mat and fanned husk ends
    for x in range(3, 30):
        if 7 <= x <= 14 or 17 <= x <= 25:
            put(img, x, 14, col("ink", 0))
        elif x in (6, 15, 16, 26):
            put(img, x, 13, col("ink", 0))
            put(img, x, 14, col("pavement", 0))
    for sx, sy in ((2, 10), (3, 10), (2, 13), (3, 13), (4, 13), (28, 13), (29, 13), (29, 10), (30, 10)):
        put(img, sx, sy, col("pavement", 0))

    # 2. Blunt leaf ends fanning from either side (3 broad blunt paddle leaves per side)
    # Left fan (x=1..6): upper-left (y=2..4), mid-left (y=6..9), lower-left (y=10..12)
    left_leaves = [
        # Upper-left blunt husk leaf
        {
            "top": [(2, 2), (3, 2), (4, 2), (2, 3), (3, 3), (4, 3), (5, 3), (3, 4), (4, 4), (5, 4)],
            "front": [(2, 4)],
            "hi": {(2, 2), (3, 2), (3, 3)},
        },
        # Middle-left blunt husk leaf
        {
            "top": [(1, 6), (2, 6), (3, 6), (4, 6), (5, 6), (1, 7), (2, 7), (3, 7), (4, 7), (5, 7), (2, 8), (3, 8), (4, 8), (5, 8)],
            "front": [(1, 8), (2, 9), (3, 9), (4, 9), (5, 9)],
            "hi": {(2, 6), (3, 6), (4, 6), (2, 7)},
        },
        # Lower-left blunt husk leaf
        {
            "top": [(3, 10), (4, 10), (5, 10), (2, 11), (3, 11), (4, 11), (5, 11)],
            "front": [(2, 12), (3, 12), (4, 12), (5, 12)],
            "hi": {(3, 10), (4, 10), (3, 11)},
        },
    ]

    # Right fan (x=26..30): upper-right, mid-right, lower-right
    right_leaves = [
        {
            "top": [(27, 2), (28, 2), (29, 2), (26, 3), (27, 3), (28, 3), (29, 3), (26, 4), (27, 4), (28, 4)],
            "front": [(29, 4)],
            "hi": {(27, 2), (28, 2)},
        },
        {
            "top": [(26, 6), (27, 6), (28, 6), (29, 6), (30, 6), (26, 7), (27, 7), (28, 7), (29, 7), (30, 7), (26, 8), (27, 8), (28, 8), (29, 8)],
            "front": [(30, 8), (26, 9), (27, 9), (28, 9), (29, 9)],
            "hi": {(27, 6), (28, 6), (27, 7)},
        },
        {
            "top": [(26, 10), (27, 10), (28, 10), (26, 11), (27, 11), (28, 11), (29, 11)],
            "front": [(26, 12), (27, 12), (28, 12), (29, 12)],
            "hi": {(27, 10)},
        },
    ]

    leaf_pixels: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for side, group in (("L", left_leaves), ("R", right_leaves)):
        for leaf in group:
            for (lx, ly) in leaf["top"]:
                if (lx, ly) in leaf["hi"]:
                    leaf_pixels[(lx, ly)] = col("yellow", 5 if side == "L" else 4)
                else:
                    leaf_pixels[(lx, ly)] = col("yellow", 4 if side == "L" else 3)
            for (lx, ly) in leaf["front"]:
                leaf_pixels[(lx, ly)] = col("yellow", 2 if side == "L" else 1)

    # Outline all leaf pixels cleanly in yellow[0] (squared blunt outer tips kept crisp)
    all_leaf_coords = set(leaf_pixels.keys())
    for (lx, ly), lcol in leaf_pixels.items():
        put(img, lx, ly, lcol)
    for (lx, ly) in list(all_leaf_coords):
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = lx + dx, ly + dy
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in all_leaf_coords:
                # Keep outer blunt tips inside x=1..30 and y=1..13
                if 1 <= nx <= 30 and 1 <= ny <= 13:
                    # Only outline along true exterior without closing the intentional 1px fan notches completely
                    if not (ny == 5 and (nx <= 3 or nx >= 28)):
                        if img.getpixel((nx, ny))[3] == 0 or img.getpixel((nx, ny))[:3] in (
                            hex_to_rgb(PALETTE["ink"][0]),
                            hex_to_rgb(PALETTE["pavement"][0]),
                        ):
                            put(img, nx, ny, col("yellow", 0))

    # Re-ensure crisp blunt end outlines at x=1 and x=30 for middle leaves
    for yy in (6, 7, 8):
        put(img, 1, yy, col("yellow", 0))
        put(img, 30, yy, col("yellow", 0))
    # Clear y=5 at outer tips x=1..2 and x=29..30 so the 3 fanned leaves read distinctly
    for xx in (1, 2, 29, 30):
        put(img, xx, 5, (0, 0, 0, 0))
    for xx in (1, 30):
        put(img, xx, 10, (0, 0, 0, 0))

    # 3. Two joined braided ovals: top plane (y=1..8) + thick front bolster wall (y=9..13)
    cx1, cx2 = 10.5, 20.5
    cy_top, rx_oval, ry_oval = 4.8, 5.7, 3.6
    mat_thickness = 4  # thick front braided edge

    top_oval_mask = set()
    body_mask = set()
    for y in range(1, 14):
        for x in range(5, 27):
            if in_ellipse(x, y, cx1, cy_top, rx_oval, ry_oval) or in_ellipse(
                x, y, cx2, cy_top, rx_oval, ry_oval
            ):
                top_oval_mask.add((x, y))
                for ty in range(0, mat_thickness + 1):
                    if y + ty <= 13:
                        body_mask.add((x, y + ty))

    front_wall_mask = body_mask - top_oval_mask

    # Draw thick front braided husk wall first
    for (x, y) in sorted(front_wall_mask):
        is_bot_outline = (x, y + 1) not in body_mask or (x - 1, y) not in body_mask and x == 5 or (x + 1, y) not in body_mask and x == 26
        if (x, y + 1) not in body_mask:
            put(img, x, y, col("yellow", 0))
            continue
        if (x == 5 or x == 26) and ((x - 1, y) not in body_mask and (x - 1, y) not in all_leaf_coords or (x + 1, y) not in body_mask and (x + 1, y) not in all_leaf_coords):
            put(img, x, y, col("yellow", 0))
            continue

        # Center waist crease where the two ovals join (x=15..16)
        if x in (15, 16):
            put(img, x, y, col("yellow", 1 if y >= 10 else 2))
            continue

        # Chunky diagonal braided husk ribs across the thick front edge
        braid_phase = (x + y) % 3
        is_left_oval = x < 15
        if braid_phase == 0:
            put(img, x, y, col("yellow", 1))
        elif braid_phase == 1:
            if y <= 10:
                put(img, x, y, col("yellow", 4 if is_left_oval else 3))
            else:
                put(img, x, y, col("yellow", 3 if is_left_oval else 2))
        else:
            if y <= 10:
                put(img, x, y, col("straw", 4) if is_left_oval else col("yellow", 3))
            else:
                put(img, x, y, col("yellow", 2))

    # Draw top plane of the two joined braided ovals
    for (x, y) in sorted(top_oval_mask):
        # Back/top outline
        if (x, y - 1) not in top_oval_mask:
            put(img, x, y, col("yellow", 0))
            continue
        # Outer left/right boundary transitioning smoothly into fanned leaves
        if x == 5 and (x - 1, y) not in top_oval_mask and (x - 1, y) not in all_leaf_coords:
            put(img, x, y, col("yellow", 0))
            continue
        if x == 26 and (x + 1, y) not in top_oval_mask and (x + 1, y) not in all_leaf_coords:
            put(img, x, y, col("yellow", 0))
            continue

        # Center binding uniting the two joined ovals (x=15..16)
        if x in (15, 16):
            if y in (4, 6):
                # Broad horizontal husk binding stitches joining the two ovals
                put(img, x, y, col("yellow", 4 if x == 15 else 3))
            else:
                put(img, x, y, col("yellow", 1 if y == 5 else 2))
            continue

        # Determine local coordinates within left oval or right oval
        ocx = cx1 if x < 15 else cx2
        is_left = x < 15
        dx = x - ocx
        dy = y - cy_top

        # Inner oval braided core slit & twist
        if abs(dx) <= 2.0 and abs(dy) <= 0.9:
            if y == 5:
                put(img, x, y, col("yellow", 1))
            else:
                put(img, x, y, col("yellow", 5 if (is_left and dx < 0) else 4))
            continue

        # Front ridge highlight where top plane meets thick front face
        if (x, y + 1) in front_wall_mask:
            if (x % 3) == 0:
                put(img, x, y, col("yellow", 2))
            else:
                put(img, x, y, col("yellow", 5 if (is_left and x <= 11) else (4 if is_left else 3)))
            continue

        # Broad braided husk lobes forming the outer oval ring
        angle_bucket = int((math.atan2(dy * 1.4, dx) + math.pi) / (math.pi / 4.0))
        is_groove = ((x + y * 2) % 3 == 0) and abs(dy) > 0.6
        if is_groove:
            put(img, x, y, col("yellow", 2 if y <= 5 else 1))
        else:
            if dy < 0 and dx < 0.5:
                put(img, x, y, col("yellow", 5 if is_left else 4))
            elif angle_bucket % 2 == 0:
                put(img, x, y, col("yellow", 4 if is_left or dy < 0 else 3))
            else:
                put(img, x, y, col("straw", 5 if (is_left and dy < 0) else 4))

    return img


def draw_onion_net_crock() -> Image.Image:
    """32x32 three copper-colored onions bulging above a wide red clay crock,
    with coarse cream netting stretched over their pointed tops and knotted around the belly."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    cx = 15.5

    # 1. Soft contact shadow under the wide crock base
    for y in range(26, 31):
        for x in range(5, 28):
            if in_ellipse(x, y, cx + 0.5, 27.2, 10.6, 3.2):
                if in_ellipse(x, y, cx + 0.3, 27.0, 9.2, 2.5):
                    put(img, x, y, col("ink", 0))
                else:
                    put(img, x, y, col("pavement", 0))

    # 2. Build 3D wide red clay crock body profile via stacked horizontal ellipses
    # Profile control slices: (cy_slice, rx_slice, ry_slice) from base up to rim
    profile = [
        (25.8, 9.0, 3.2),   # flat-bottomed base (reaches y=29)
        (24.2, 10.8, 3.4),  # lower taper
        (22.2, 12.2, 3.7),  # lower belly
        (20.2, 12.7, 3.8),  # widest belly (x=3..28)
        (18.4, 12.0, 3.6),  # upper belly shoulder
        (16.7, 10.8, 3.3),  # neck constriction under collar
        (14.9, 11.8, 3.6),  # rolled terracotta rim collar
    ]

    crock_mask = set()
    for i in range(len(profile) - 1):
        c0, rx0, ry0 = profile[i]
        c1, rx1, ry1 = profile[i + 1]
        for s in range(17):
            t = s / 16.0
            cs = c0 * (1.0 - t) + c1 * t
            rxs = rx0 * (1.0 - t) + rx1 * t
            rys = ry0 * (1.0 - t) + ry1 * t
            for y in range(10, 30):
                for x in range(2, 30):
                    if in_ellipse(x, y, cx, cs, rxs, rys):
                        crock_mask.add((x, y))

    # Shade crock outer wall and back rim
    for (x, y) in sorted(crock_mask):
        is_edge = any(
            (x + dx, y + dy) not in crock_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(img, x, y, col("red", 0))
            continue

        # Dark hollow interior inside top mouth
        if in_ellipse(x, y, cx, 14.9, 9.6, 2.3):
            put(img, x, y, col("red", 0 if x < 16 else 1))
            continue

        is_bot = (x, y + 2) not in crock_mask

        # Cylindrical + belly roundness lighting (top-left light source)
        if x <= 5:
            shade = 3
        elif x <= 11:
            shade = 4
        elif x <= 18:
            shade = 3
        elif x <= 22:
            shade = 2
        else:
            shade = 1

        # Specular clay glaze sheen on upper-left belly swell
        if 7 <= x <= 10 and 19 <= y <= 21:
            shade = 5

        # Undercut shadow directly beneath the rolled rim collar
        rim_front_y = 14.9 + 3.6 * math.sqrt(max(0.0, 1.0 - ((x - cx) / 11.8) ** 2))
        if rim_front_y + 0.2 <= y <= rim_front_y + 1.4 and 5 <= x <= 26:
            shade = max(1, shade - 2)

        if is_bot and shade > 1:
            shade -= 1

        put(img, x, y, col("red", shade))

    # 3. Three copper-colored onions bulging high above the crock
    onion_mask = set()

    def draw_copper_onion(ocx: float, ocy: float, orx: float, ory: float, tip_x: int, tip_y: int) -> set[tuple[int, int]]:
        pts = set()
        # Bulbous base & mid-body + tapered pointed papery crown reaching (tip_x, tip_y)
        for y in range(tip_y, int(ocy + ory) + 2):
            if y >= ocy - 0.5:
                dy = (y - ocy) / ory
                if abs(dy) <= 1.0:
                    hw = orx * math.sqrt(max(0.0, 1.0 - dy * dy))
                    cur_cx = ocx
                else:
                    continue
            else:
                # Smooth ogee/bulb taper from equator at y=(ocy-0.5) up to pointed tip_y
                span = (ocy - 0.5) - tip_y
                u = (y - tip_y) / max(1.0, span)  # 0 at pointed tip -> 1 at equator
                # Slight pinch near tip, plump shoulder below
                hw = orx * (u ** 1.35)
                cur_cx = tip_x * (1.0 - u) + ocx * u
            x_min = int(math.ceil(cur_cx - hw - 0.15))
            x_max = int(math.floor(cur_cx + hw + 0.15))
            for x in range(x_min, x_max + 1):
                pts.add((x, y))
        pts.add((tip_x, tip_y))
        pts.add((tip_x, tip_y + 1))

        for (x, y) in sorted(pts):
            is_border = any(
                (x + dx, y + dy) not in pts
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_border:
                put(img, x, y, col("orange", 0))
                continue

            nx = (x - ocx) / orx
            ny = (y - ocy) / ory
            if -0.65 <= nx <= -0.15 and -0.65 <= ny <= 0.05:
                shade = 5
            elif nx < -0.05 and ny < 0.45:
                shade = 4
            elif nx < 0.38 and ny < 0.65:
                shade = 3
            elif nx < 0.72:
                shade = 2
            else:
                shade = 1

            # Subtle vertical curved papery onion ribs
            rib = round((x - ocx) * (0.75 + 0.25 * max(0.0, -ny)))
            if rib in (-1, 2) and shade in (3, 4) and y > tip_y + 2:
                shade = shade - 1

            put(img, x, y, col("orange", shade))

        onion_mask.update(pts)
        return pts

    # Back-left, back-right, then overlapping front-center copper onion
    draw_copper_onion(9.5, 10.6, 4.9, 4.3, 9, 2)
    draw_copper_onion(21.5, 10.6, 4.9, 4.3, 22, 2)
    draw_copper_onion(15.5, 12.2, 5.5, 4.5, 15, 3)

    # 4. Redraw front half of the crock's rolled terracotta rim overlapping onion bases
    front_rim_mask = set()
    for y in range(14, 20):
        for x in range(3, 29):
            in_outer = in_ellipse(x, y, cx, 14.9, 11.8, 3.6)
            in_inner = in_ellipse(x, y, cx, 14.7, 9.6, 2.2)
            if in_outer and not in_inner and y >= 15:
                front_rim_mask.add((x, y))

    for (x, y) in sorted(front_rim_mask):
        # Inner upper edge touching the onions gets a crisp dark red[0] rim lip line
        if (x, y - 1) in onion_mask and (x, y - 1) not in front_rim_mask:
            put(img, x, y, col("red", 0))
        elif (x - 1, y) not in crock_mask or (x + 1, y) not in crock_mask:
            put(img, x, y, col("red", 0))
        elif (x, y + 1) not in front_rim_mask:
            # Lower curve of the rolled collar
            put(img, x, y, col("red", 3 if x < 14 else (2 if x < 21 else 1)))
        else:
            # Sunlit top-front roll of the terracotta collar
            if 6 <= x <= 12:
                put(img, x, y, col("red", 5))
            elif x <= 18:
                put(img, x, y, col("red", 4))
            elif x <= 23:
                put(img, x, y, col("red", 3))
            else:
                put(img, x, y, col("red", 2))

    # 5. Coarse cream netting stretched over pointed tops & knotted around the belly
    def net_shade(x: int, y: int) -> tuple[int, int, int, int]:
        if x <= 12 and y <= 16:
            return col("cream", 6)
        if x <= 18:
            return col("cream", 5)
        if x <= 22:
            return col("cream", 4)
        return col("cream", 3)

    # Compute belly cinch cord trajectory y_cord(x) wrapping around the wide belly
    cord_y: dict[int, int] = {}
    for x in range(3, 29):
        dx = (x - cx) / 12.7
        if abs(dx) <= 1.0:
            cord_y[x] = int(round(19.3 + 2.6 * math.sqrt(max(0.0, 1.0 - dx * dx))))

    # Taut top perimeter strands stretched directly from pointed tip to pointed tip
    def draw_taut_bridge(x0: int, y0: int, x1: int, y1: int) -> None:
        length = max(abs(x1 - x0), abs(y1 - y0))
        for i in range(length + 1):
            t = i / max(1, length)
            bx = int(round(x0 * (1.0 - t) + x1 * t))
            # Slight taut sag of 1px across the saddle between tips
            sag = 0.75 * math.sin(math.pi * t)
            by = int(round(y0 * (1.0 - t) + y1 * t + sag))
            if (bx, by) not in onion_mask:
                # Exposed air bridge strand gets material-dark outline above/below
                if img.getpixel((bx, by - 1))[3] == 0:
                    put(img, bx, by - 1, col("cream", 0))
                put(img, bx, by, net_shade(bx, by))
                if img.getpixel((bx, by + 1))[3] == 0:
                    put(img, bx, by + 1, col("cream", 0))
            else:
                # Cap right over the pointed tips
                if by <= 4 and img.getpixel((bx, by - 1))[3] == 0:
                    put(img, bx, by - 1, col("cream", 0))
                put(img, bx, by, net_shade(bx, by))

    draw_taut_bridge(9, 3, 15, 4)
    draw_taut_bridge(15, 4, 22, 3)

    # Coarse open diamond mesh stretched across the onion bulbs and upper crock down to belly cord
    surface_mask = onion_mask | crock_mask
    for y in range(3, 23):
        for x in range(4, 28):
            if (x, y) not in surface_mask:
                continue
            if x not in cord_y or y >= cord_y[x]:
                continue
            # Keep outer 1px silhouette outline intact
            is_outer_sil = any(
                img.getpixel((x + dx, y + dy))[3] == 0
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_outer_sil:
                continue

            # Gentle spherical warp so mesh wraps naturally over the bulging onions & rim
            warp = int(round(0.9 * math.sin((x - 15.5) / 11.0 * (math.pi / 2.0))))
            u = x + y + warp
            v = (x - y) + warp
            on_d1 = (u % 6 == 0)
            on_d2 = (v % 6 == 0)
            if on_d1 or on_d2:
                if on_d1 and on_d2:
                    # Tiny mesh crossover knot highlight
                    put(img, x, y, col("cream", 6 if x < 18 else 4))
                else:
                    put(img, x, y, net_shade(x, y))

    # Draw horizontal 3/4 belly cinch cord & 1px cast shadow onto the red clay belly
    for x, cy_c in cord_y.items():
        if x in (3, 28):
            # Silhouette edge where cord wraps around the crock sides
            put(img, x, cy_c - 1, col("cream", 0))
            put(img, x, cy_c, col("cream", 0))
            continue
        put(img, x, cy_c, net_shade(x, cy_c))
        # Second pixel thickness near front center so the belly cinch cord reads sturdy
        if 8 <= x <= 23:
            put(img, x, cy_c - 1, col("cream", 5 if x < 15 else (4 if x < 20 else 2)))
        # Cast shadow directly beneath the taut cord on the crock
        if (x, cy_c + 1) in crock_mask:
            put(img, x, cy_c + 1, col("red", 1 if x >= 13 else 2))

    # Prominent coarse cream knot & two short hanging cord tails on front-right belly (x=18..22, y=20..26)
    knot_pixels = [
        # Dark knot tuck creases (cream[0], cream[1])
        (18, 21, col("cream", 0)),
        (22, 21, col("cream", 0)),
        (19, 23, col("cream", 1)),
        (21, 23, col("cream", 1)),
        # Plump braided knot core (3x3 at x=19..21, y=20..22)
        (19, 20, col("cream", 6)),
        (20, 20, col("cream", 5)),
        (21, 20, col("cream", 3)),
        (19, 21, col("cream", 6)),
        (20, 21, col("cream", 5)),
        (21, 21, col("cream", 4)),
        (19, 22, col("cream", 5)),
        (20, 22, col("cream", 4)),
        (21, 22, col("cream", 2)),
        (20, 23, col("cream", 2)),
        # Left dangling tail + cast shadow on crock
        (19, 24, col("cream", 5)),
        (18, 25, col("cream", 4)),
        (18, 26, col("cream", 3)),
        (19, 25, col("red", 1)),
        (19, 26, col("red", 1)),
        # Right dangling tail + cast shadow on crock
        (21, 24, col("cream", 4)),
        (22, 25, col("cream", 3)),
        (22, 26, col("cream", 2)),
        (23, 25, col("red", 1)),
        (23, 26, col("red", 0)),
    ]
    for kx, ky, kcol in knot_pixels:
        if (kx, ky) in crock_mask:
            put(img, kx, ky, kcol)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-camp-birch-bark-cooler", (32, 32), draw_birch_bark_cooler()),
        ("fa-camp-cornhusk-kneeler", (32, 16), draw_cornhusk_kneeler()),
        ("fa-camp-onion-net-crock", (32, 32), draw_onion_net_crock()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()