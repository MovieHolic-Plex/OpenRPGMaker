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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {
    name: [hex_to_rgba(c) for c in colors]
    for name, colors in PALETTE_HEX.items()
}

ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def put(px, w: int, h: int, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if not (0 <= x < w and 0 <= y < h):
        raise ValueError(f"Pixel ({x}, {y}) out of bounds for {w}x{h}")
    px[x, y] = color


def hline(px, w: int, h: int, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x1, x2 + 1):
        put(px, w, h, x, y, color)


def vline(px, w: int, h: int, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y1, y2 + 1):
        put(px, w, h, x, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: invalid alpha {a} at index {idx}")
        if a == 255:
            if (r, g, b) == (0, 0, 0):
                raise ValueError(f"{sprite_id}: forbidden #000000 at index {idx}")
            if (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} not in palette at index {idx}"
                )


def draw_copper_basin_bass() -> Image.Image:
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    copper = PAL["orange"]
    dwood = PAL["darkwood"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]
    shadow = PAL["asphalt"]

    # 1. Floor contact shadow (opaque dark ramp pixels) under the endpin
    hline(px, w, h, 11, 19, 44, shadow[2])
    hline(px, w, h, 13, 17, 44, shadow[1])
    hline(px, w, h, 9, 21, 45, shadow[2])
    hline(px, w, h, 11, 19, 45, shadow[1])
    hline(px, w, h, 13, 16, 45, shadow[0])
    hline(px, w, h, 11, 19, 46, shadow[2])
    hline(px, w, h, 13, 17, 46, shadow[1])
    hline(px, w, h, 14, 15, 46, shadow[0])

    # 2. 3D Figure-8 Copper Double-Bass Body (extruded up-right for 3/4 top-down side angle)
    front_spans = {
        20: (10, 17),
        21: (9, 18),
        22: (8, 19),
        23: (8, 19),
        24: (8, 19),
        25: (9, 18),
        26: (10, 17),
        27: (10, 17),
        28: (10, 17),
        29: (9, 18),
        30: (7, 20),
        31: (6, 21),
        32: (6, 21),
        33: (6, 21),
        34: (6, 21),
        35: (6, 21),
        36: (6, 21),
        37: (7, 20),
        38: (8, 19),
        39: (9, 18),
        40: (10, 17),
        41: (12, 15),
    }

    front_set: set[tuple[int, int]] = set()
    for y0, (x1, x2) in front_spans.items():
        for x0 in range(x1, x2 + 1):
            front_set.add((x0, y0))

    body_depth: dict[tuple[int, int], int] = {}
    for k in range(5, -1, -1):
        for (x0, y0) in front_set:
            pt = (x0 + k, y0 - k)
            body_depth[pt] = k  # k=0 is front face; k=1..5 is 3D top/side copper basin rib

    body_set = set(body_depth.keys())

    for (x, y) in sorted(body_set):
        is_outline = any(
            (x + dx, y + dy) not in body_set
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outline:
            put(px, w, h, x, y, copper[0])
            continue

        k = body_depth[(x, y)]
        if k == 0:
            # Check if on the rolled front rim separating soundboard from 3D top/right side rib
            touches_rib = (
                body_depth.get((x, y - 1), 0) > 0
                or body_depth.get((x + 1, y), 0) > 0
                or body_depth.get((x - 1, y - 1), 0) > 0
            )
            if touches_rib:
                if y <= 23 or (28 <= y <= 31 and x <= 19):
                    put(px, w, h, x, y, copper[5])
                elif y <= 35:
                    put(px, w, h, x, y, copper[4])
                else:
                    put(px, w, h, x, y, copper[3])
            else:
                # Front hammered copper soundboard (top-left lit, zero holes)
                light_score = (16 - x) + (31 - y) * 0.65
                if light_score > 11.5:
                    col = copper[4]
                elif light_score > 4.0:
                    col = copper[3]
                elif light_score > -2.5:
                    col = copper[2]
                else:
                    col = copper[1]
                put(px, w, h, x, y, col)
        else:
            # 3D extruded copper basin wall: visible top planes on shoulders & lower-bout flare
            is_upper_top_plane = y <= 20
            is_lower_top_plane = (25 <= y <= 29 and x >= 18) or (28 <= y <= 30 and x <= 9)
            if is_upper_top_plane:
                if x <= 17:
                    col = copper[5] if y <= 18 else copper[4]
                elif x <= 21:
                    col = copper[4]
                else:
                    col = copper[3]
            elif is_lower_top_plane:
                if x <= 10 or x <= 21:
                    col = copper[4]
                else:
                    col = copper[3]
            elif y <= 24:
                col = copper[3] if k <= 2 else copper[2]
            elif y <= 34:
                if k <= 1:
                    col = copper[3]
                elif k <= 3:
                    col = copper[2]
                else:
                    col = copper[1]
            else:
                col = copper[2] if k <= 1 else copper[1]
            put(px, w, h, x, y, col)

    # Hammered copper specular glints on upper-left & lower-left soundboard
    for gx, gy in ((9, 22), (10, 22), (9, 23), (8, 31), (8, 32), (9, 32), (7, 33), (8, 34)):
        put(px, w, h, gx, gy, copper[5])

    # Single-line dwarf copper rivets along the right 3D side rib
    for rx, ry, hi in ((22, 19, copper[5]), (20, 23, copper[4]), (24, 29, copper[5]), (24, 33, copper[3])):
        put(px, w, h, rx, ry, hi)
        put(px, w, h, rx, ry + 1, copper[1])

    # Subtle cast shadow on copper belly from fingerboard & bridge (bottom-right)
    vline(px, w, h, 17, 22, 28, copper[2])
    hline(px, w, h, 13, 17, 29, copper[2])
    hline(px, w, h, 12, 17, 34, copper[1])

    # 3. Single short steel endpin and collar resting on the floor
    hline(px, w, h, 12, 16, 41, steel[0])
    put(px, w, h, 13, 41, steel[5])
    put(px, w, h, 14, 41, steel[4])
    put(px, w, h, 15, 41, steel[2])

    put(px, w, h, 12, 42, steel[0])
    put(px, w, h, 13, 42, steel[4])
    put(px, w, h, 14, 42, steel[3])
    put(px, w, h, 15, 42, steel[2])
    put(px, w, h, 16, 42, steel[0])

    for py, mid_shade in ((43, steel[6]), (44, steel[5]), (45, steel[4])):
        put(px, w, h, 13, py, steel[0])
        put(px, w, h, 14, py, mid_shade)
        put(px, w, h, 15, py, steel[0])
    put(px, w, h, 14, 46, steel[0])

    # 4. Darkwood neck, fingerboard, pegbox, and side-angled curled scroll
    # Scroll (y=2..6), curling forward-left with visible 3/4 top volute plane
    hline(px, w, h, 12, 16, 2, dwood[0])

    put(px, w, h, 11, 3, dwood[0])
    put(px, w, h, 12, 3, dwood[5])
    put(px, w, h, 13, 3, dwood[5])
    put(px, w, h, 14, 3, dwood[4])
    put(px, w, h, 15, 3, dwood[4])
    put(px, w, h, 16, 3, dwood[3])
    put(px, w, h, 17, 3, dwood[0])

    put(px, w, h, 10, 4, dwood[0])
    put(px, w, h, 11, 4, dwood[4])
    put(px, w, h, 12, 4, dwood[5])
    put(px, w, h, 13, 4, dwood[1])
    put(px, w, h, 14, 4, dwood[3])
    put(px, w, h, 15, 4, dwood[3])
    put(px, w, h, 16, 4, dwood[2])
    put(px, w, h, 17, 4, dwood[0])

    put(px, w, h, 10, 5, dwood[0])
    put(px, w, h, 11, 5, dwood[3])
    put(px, w, h, 12, 5, dwood[2])
    put(px, w, h, 13, 5, dwood[0])
    put(px, w, h, 14, 5, dwood[3])
    put(px, w, h, 15, 5, dwood[2])
    put(px, w, h, 16, 5, dwood[1])
    put(px, w, h, 17, 5, dwood[0])

    put(px, w, h, 11, 6, dwood[0])
    put(px, w, h, 12, 6, dwood[0])

    # Pegbox (y=6..9)
    for py in range(6, 10):
        put(px, w, h, 12 if py >= 7 else 13, py, dwood[0])
        if py >= 7:
            put(px, w, h, 13, py, dwood[3])
        put(px, w, h, 14, py, dwood[2] if py == 6 else dwood[1])
        put(px, w, h, 15, py, dwood[1])
        put(px, w, h, 16, py, dwood[2])
        put(px, w, h, 17, py, dwood[1])
        put(px, w, h, 18, py, dwood[0])

    # Two steel tuning machine keys protruding from the back-right of the pegbox
    for ky, hi in ((6, steel[6]), (8, steel[5])):
        hline(px, w, h, 19, 20, ky - 1, steel[0])
        put(px, w, h, 19, ky, steel[4])
        put(px, w, h, 20, ky, hi)
        put(px, w, h, 21, ky, steel[0])
        hline(px, w, h, 19, 20, ky + 1, steel[0])

    # Neck & Fingerboard (y=10..28)
    for ny in range(10, 28):
        put(px, w, h, 11, ny, dwood[0])
        put(px, w, h, 12, ny, dwood[3])
        put(px, w, h, 13, ny, dwood[3] if ny < 20 else dwood[2])
        put(px, w, h, 14, ny, dwood[2])
        put(px, w, h, 15, ny, dwood[2])
        put(px, w, h, 16, ny, dwood[1])
        if ny <= 17:
            # 3D right side thickness of the darkwood neck above the body shoulder
            put(px, w, h, 17, ny, dwood[1])
            put(px, w, h, 18, ny, dwood[0])
        else:
            put(px, w, h, 17, ny, dwood[0])
    hline(px, w, h, 11, 17, 28, dwood[0])

    # Cedar nut at top of fingerboard (y=10)
    hline(px, w, h, 12, 16, 10, cedar[5])

    # 5. Angled Cedar Bridge across lower-middle copper belly (y=31..33)
    put(px, w, h, 10, 31, cedar[0])
    hline(px, w, h, 11, 15, 31, cedar[6])
    put(px, w, h, 16, 31, cedar[4])
    put(px, w, h, 17, 31, cedar[0])

    put(px, w, h, 10, 32, cedar[0])
    hline(px, w, h, 11, 13, 32, cedar[4])
    hline(px, w, h, 14, 15, 32, cedar[3])
    put(px, w, h, 16, 32, cedar[2])
    put(px, w, h, 17, 32, cedar[0])

    put(px, w, h, 10, 33, cedar[0])
    put(px, w, h, 11, 33, cedar[3])
    put(px, w, h, 12, 33, cedar[0])
    # Single center arch gap at x=13..14 showing dark copper shadow beneath bridge
    put(px, w, h, 13, 33, copper[1])
    put(px, w, h, 14, 33, copper[1])
    put(px, w, h, 15, 33, cedar[0])
    put(px, w, h, 16, 33, cedar[2])
    put(px, w, h, 17, 33, cedar[0])

    # 6. Tapered Darkwood Tailpiece (y=35..40)
    hline(px, w, h, 11, 17, 35, dwood[0])
    for ty in (36, 37):
        put(px, w, h, 11, ty, dwood[0])
        put(px, w, h, 12, ty, dwood[4])
        put(px, w, h, 13, ty, dwood[3])
        put(px, w, h, 14, ty, dwood[2])
        put(px, w, h, 15, ty, dwood[2])
        put(px, w, h, 16, ty, dwood[1])
        put(px, w, h, 17, ty, dwood[0])
    for ty in (38, 39):
        put(px, w, h, 12, ty, dwood[0])
        put(px, w, h, 13, ty, dwood[3])
        put(px, w, h, 14, ty, dwood[2])
        put(px, w, h, 15, ty, dwood[1])
        put(px, w, h, 16, ty, dwood[0])
    hline(px, w, h, 12, 16, 40, dwood[0])
    put(px, w, h, 14, 40, dwood[2])

    # 7. Three taut separated steel strings from pegbox over fingerboard & bridge to tailpiece
    put(px, w, h, 14, 8, steel[4])
    put(px, w, h, 15, 9, steel[4])
    for sy in range(11, 35):
        put(px, w, h, 12, sy, steel[6])
        put(px, w, h, 14, sy, steel[5] if sy <= 28 else steel[6])
        put(px, w, h, 16, sy, steel[4] if sy <= 28 else steel[5])
    # String anchor pins on top of tailpiece
    put(px, w, h, 12, 35, steel[4])
    put(px, w, h, 14, 35, steel[4])
    put(px, w, h, 16, 35, steel[3])

    return img


def draw_flint_stripe_bread_bin() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    flint = PAL["kawara"]
    brass = PAL["yellow"]
    shadow = PAL["asphalt"]

    # 1. Floor contact shadow (opaque dark pixels only)
    hline(px, w, h, 5, 26, 27, shadow[1])
    hline(px, w, h, 7, 24, 27, shadow[0])

    hline(px, w, h, 3, 29, 28, shadow[2])
    hline(px, w, h, 5, 27, 28, shadow[1])
    hline(px, w, h, 9, 23, 28, shadow[0])

    hline(px, w, h, 6, 27, 29, shadow[2])
    hline(px, w, h, 10, 23, 29, shadow[1])

    # 2. Top wooden back deck & thick wooden side-cheek tops (y=4..9)
    hline(px, w, h, 4, 27, 4, wood[0])

    for ty in range(5, 9):
        put(px, w, h, 3, ty, wood[0])
        put(px, w, h, 4, ty, wood[6])
        put(px, w, h, 5, ty, wood[5])
        put(px, w, h, 6, ty, wood[3])

        if ty == 5:
            hline(px, w, h, 7, 15, ty, wood[6])
            hline(px, w, h, 16, 24, ty, wood[5])
        elif ty == 6:
            hline(px, w, h, 7, 13, ty, wood[5])
            hline(px, w, h, 14, 24, ty, wood[4])
        elif ty == 7:
            # Horizontal plank joinery seam across top deck
            hline(px, w, h, 7, 14, ty, wood[3])
            hline(px, w, h, 15, 24, ty, wood[2])
        else:
            # Lit front header edge of top deck right above roll-top hood
            hline(px, w, h, 7, 17, ty, wood[6])
            hline(px, w, h, 18, 24, ty, wood[5])

        put(px, w, h, 25, ty, wood[2])
        put(px, w, h, 26, ty, wood[5] if ty == 5 else wood[4])
        put(px, w, h, 27, ty, wood[4] if ty == 5 else wood[3])
        put(px, w, h, 28, ty, wood[0])

    # Subtle wood grain flecks on top deck
    put(px, w, h, 10, 6, wood[6])
    put(px, w, h, 11, 6, wood[6])
    put(px, w, h, 20, 5, wood[4])
    put(px, w, h, 21, 5, wood[4])

    # Roll-top hood recess slot at y=9
    put(px, w, h, 3, 9, wood[0])
    put(px, w, h, 4, 9, wood[6])
    put(px, w, h, 5, 9, wood[5])
    hline(px, w, h, 6, 25, 9, cedar[0])
    put(px, w, h, 26, 9, wood[4])
    put(px, w, h, 27, 9, wood[3])
    put(px, w, h, 28, 9, wood[0])

    # 3. Side cheeks along the curved closed roll-top lid (y=10..22)
    for cy in range(10, 23):
        put(px, w, h, 3, cy, wood[0])
        put(px, w, h, 28, cy, wood[0])
        if cy <= 13:
            put(px, w, h, 4, cy, wood[6])
            put(px, w, h, 5, cy, wood[5])
            put(px, w, h, 26, cy, wood[5])
            put(px, w, h, 27, cy, wood[4])
        elif cy <= 18:
            put(px, w, h, 4, cy, wood[5])
            put(px, w, h, 5, cy, wood[4])
            put(px, w, h, 26, cy, wood[3])
            put(px, w, h, 27, cy, wood[2])
        else:
            put(px, w, h, 4, cy, wood[4])
            put(px, w, h, 5, cy, wood[3])
            put(px, w, h, 26, cy, wood[2])
            put(px, w, h, 27, cy, wood[1])

    # 4. Closed Roll-Top Tambour Lid with Striped Knapped-Flint Inlay (x=6..25, y=10..22)
    def draw_wood_slat_row(y: int, s_left: int, s_mid: int, s_right: int) -> None:
        put(px, w, h, 6, y, cedar[1])
        hline(px, w, h, 7, 13, y, cedar[s_left])
        hline(px, w, h, 14, 19, y, cedar[s_mid])
        hline(px, w, h, 20, 24, y, cedar[s_right])
        put(px, w, h, 25, y, cedar[0])

    def draw_flint_stripe(y_top: int, base_hi: int, joints: tuple[int, ...]) -> None:
        put(px, w, h, 6, y_top, flint[1])
        put(px, w, h, 6, y_top + 1, flint[0])
        put(px, w, h, 25, y_top, flint[0])
        put(px, w, h, 25, y_top + 1, flint[0])

        for x in range(7, 25):
            if x in joints:
                put(px, w, h, x, y_top, flint[1])
                put(px, w, h, x, y_top + 1, flint[0])
                continue
            # Top-left to right cylindrical shading + glassy flint facet step
            if x <= 11:
                top_idx = min(7, base_hi + (1 if x in (7, 8) else 0))
                bot_idx = max(1, base_hi - 2)
            elif x <= 16:
                top_idx = base_hi
                bot_idx = max(1, base_hi - 2)
            elif x <= 20:
                top_idx = max(2, base_hi - 1)
                bot_idx = max(1, base_hi - 3)
            else:
                top_idx = max(1, base_hi - 2)
                bot_idx = max(0, base_hi - 4)
            # Chiseled facet glint on pixel immediately right of a stone joint
            if (x - 1) in joints and top_idx < 7:
                top_idx += 1
            put(px, w, h, x, y_top, flint[top_idx])
            put(px, w, h, x, y_top + 1, flint[bot_idx])

    # Alternating warm cedar tambour slats and 3 inlaid dark flint stripes
    draw_wood_slat_row(10, 6, 5, 4)
    draw_flint_stripe(11, 6, (11, 16, 21))
    draw_wood_slat_row(13, 6, 5, 4)
    draw_wood_slat_row(14, 4, 3, 2)
    draw_flint_stripe(15, 5, (9, 14, 19))
    draw_wood_slat_row(17, 5, 4, 3)
    draw_wood_slat_row(18, 3, 2, 1)
    draw_flint_stripe(19, 4, (12, 17, 22))

    # Closed bottom wooden lid rail (y=21..22) sitting flush on plinth
    draw_wood_slat_row(21, 4, 3, 2)
    hline(px, w, h, 6, 25, 22, cedar[0])

    # 5. Small brass pull handle centered on lower lid rail (x=13..18, y=20..22)
    hline(px, w, h, 14, 17, 20, brass[0])
    put(px, w, h, 13, 21, brass[0])
    put(px, w, h, 14, 21, brass[5])
    put(px, w, h, 15, 21, brass[4])
    put(px, w, h, 16, 21, brass[3])
    put(px, w, h, 17, 21, brass[2])
    put(px, w, h, 18, 21, brass[0])
    hline(px, w, h, 14, 17, 22, brass[0])

    # 6. Sturdy wooden base plinth & corner feet (y=23..27, x=2..29)
    put(px, w, h, 2, 23, wood[0])
    hline(px, w, h, 3, 13, 23, wood[6])
    hline(px, w, h, 14, 18, 23, wood[4])  # subtle shadow under brass handle
    hline(px, w, h, 19, 25, 23, wood[5])
    hline(px, w, h, 26, 28, 23, wood[4])
    put(px, w, h, 29, 23, wood[0])

    put(px, w, h, 2, 24, wood[0])
    hline(px, w, h, 3, 12, 24, wood[4])
    hline(px, w, h, 13, 22, 24, wood[3])
    hline(px, w, h, 23, 28, 24, wood[2])
    put(px, w, h, 29, 24, wood[0])

    put(px, w, h, 2, 25, wood[0])
    hline(px, w, h, 3, 11, 25, wood[3])
    hline(px, w, h, 12, 21, 25, wood[2])
    hline(px, w, h, 22, 28, 25, wood[1])
    put(px, w, h, 29, 25, wood[0])

    hline(px, w, h, 2, 29, 26, wood[0])
    # Short corner feet flowing cleanly from plinth
    put(px, w, h, 4, 26, wood[3])
    put(px, w, h, 5, 26, wood[2])
    put(px, w, h, 26, 26, wood[2])
    put(px, w, h, 27, 26, wood[1])
    hline(px, w, h, 3, 6, 27, wood[0])
    hline(px, w, h, 25, 28, 27, wood[0])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarf-copper-basin-bass", (32, 48), draw_copper_basin_bass()),
        ("fa-dwarf-flint-stripe-bread-bin", (32, 32), draw_flint_stripe_bread_bin()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()