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
    name: [(*hex_to_rgb(c), 255) for c in cols] for name, cols in PALETTE.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    hex_to_rgb(c) for cols in PALETTE.values() for c in cols
}


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return RAMP_RGBA[ramp][idx]


def put(px, w: int, h: int, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = rgba


def hline(px, w: int, h: int, x0: int, x1: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(px, w, h, x, y, rgba)


def vline(px, w: int, h: int, x: int, y0: int, y1: int, rgba: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        put(px, w, h, x, y, rgba)


def rect_fill(
    px, w: int, h: int, x0: int, y0: int, x1: int, y1: int, rgba: tuple[int, int, int, int]
) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(px, w, h, x, y, rgba)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for i, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = i % expected_size[0]
            y = i // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = i % expected_size[0]
            y = i // expected_size[0]
            raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_shipwrights_clamp_rack() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # 1. Opaque ground contact shadows under trestle legs and clamp bottoms
    hline(px, w, h, 1, 7, 29, col("pavement", 1))
    hline(px, w, h, 1, 6, 30, col("pavement", 0))
    hline(px, w, h, 1, 4, 29, col("asphalt", 0))

    hline(px, w, h, 40, 46, 29, col("pavement", 1))
    hline(px, w, h, 41, 46, 30, col("pavement", 0))
    hline(px, w, h, 43, 46, 29, col("asphalt", 0))

    for cx in (6, 19, 32):
        hline(px, w, h, cx + 2, cx + 9, 29, col("pavement", 1))
        hline(px, w, h, cx + 4, cx + 8, 29, col("pavement", 0))
        hline(px, w, h, cx + 5, cx + 7, 30, col("pavement", 1))

    # 2. Trestle rear legs (tucked slightly behind in 3/4 view)
    # Left rear leg
    for dy, y in enumerate(range(22, 28)):
        lx = 4 - (dy // 3)
        put(px, w, h, lx, y, col("blue", 0))
        put(px, w, h, lx + 1, y, col("blue", 2))
        put(px, w, h, lx + 2, y, col("blue", 1))
        put(px, w, h, lx + 3, y, col("blue", 0))
    hline(px, w, h, 3, 6, 27, col("blue", 0))

    # Right rear leg
    for dy, y in enumerate(range(22, 28)):
        rx = 40 + (dy // 3)
        put(px, w, h, rx, y, col("blue", 0))
        put(px, w, h, rx + 1, y, col("blue", 1))
        put(px, w, h, rx + 2, y, col("blue", 1))
        put(px, w, h, rx + 3, y, col("blue", 0))
    hline(px, w, h, 41, 44, 27, col("blue", 0))

    # 3. Low blue trestle horizontal beam (3/4 top plane y=15..18, front face y=19..22)
    hline(px, w, h, 1, 46, 15, col("blue", 0))
    for x in range(2, 46):
        top_hi = col("blue", 5) if x < 24 else col("blue", 4)
        top_mid = col("blue", 4) if x < 34 else col("blue", 3)
        bevel = col("blue", 5) if x < 30 else col("blue", 4)
        front_hi = col("blue", 3) if x < 36 else col("blue", 2)
        front_lo = col("blue", 2) if x < 38 else col("blue", 1)

        put(px, w, h, x, 16, top_hi)
        put(px, w, h, x, 17, top_mid)
        put(px, w, h, x, 18, bevel)
        put(px, w, h, x, 19, front_hi)
        put(px, w, h, x, 20, front_lo)
        put(px, w, h, x, 21, col("blue", 1))

    # Subtle painted wood grain ticks on trestle beam
    for gx in (5, 17, 30, 42):
        put(px, w, h, gx, 17, col("blue", 3))
        put(px, w, h, gx + 1, 17, col("blue", 3))
    for gx in (11, 24, 37):
        put(px, w, h, gx, 20, col("blue", 1))

    hline(px, w, h, 1, 46, 22, col("blue", 0))
    vline(px, w, h, 1, 15, 22, col("blue", 0))
    vline(px, w, h, 2, 16, 18, col("blue", 5))
    vline(px, w, h, 2, 19, 21, col("blue", 3))
    vline(px, w, h, 46, 15, 22, col("blue", 0))
    vline(px, w, h, 45, 16, 18, col("blue", 3))
    vline(px, w, h, 45, 19, 21, col("blue", 1))

    # 4. Trestle front legs & side cross-braces
    # Left front splayed leg (x=1..5, y=22..29)
    hline(px, w, h, 2, 5, 25, col("blue", 3))
    hline(px, w, h, 2, 5, 26, col("blue", 0))
    for dy, y in enumerate(range(22, 29)):
        lx = 2 - (1 if dy >= 3 else 0)
        put(px, w, h, lx, y, col("blue", 0))
        put(px, w, h, lx + 1, y, col("blue", 4))
        put(px, w, h, lx + 2, y, col("blue", 3))
        put(px, w, h, lx + 3, y, col("blue", 1))
        put(px, w, h, lx + 4, y, col("blue", 0))
    hline(px, w, h, 1, 5, 29, col("blue", 0))
    # Metal bolt on left trestle joint
    put(px, w, h, 3, 20, col("steel", 5))
    put(px, w, h, 4, 20, col("steel", 1))

    # Right front splayed leg (x=42..46, y=22..29)
    hline(px, w, h, 42, 45, 25, col("blue", 2))
    hline(px, w, h, 42, 45, 26, col("blue", 0))
    for dy, y in enumerate(range(22, 29)):
        rx = 42 + (1 if dy >= 3 else 0)
        put(px, w, h, rx - 1, y, col("blue", 0))
        put(px, w, h, rx, y, col("blue", 3))
        put(px, w, h, rx + 1, y, col("blue", 2))
        put(px, w, h, rx + 2, y, col("blue", 1))
        put(px, w, h, rx + 3, y, col("blue", 0))
    hline(px, w, h, 42, 46, 29, col("blue", 0))
    # Metal bolt on right trestle joint
    put(px, w, h, 43, 20, col("steel", 4))
    put(px, w, h, 44, 20, col("steel", 1))

    # 5. Three large wooden C-clamps straddling the blue trestle
    # Each clamp is 11px wide (dx=0..10) at x0 in (6, 19, 32), leaving clear gaps
    # (dx=4..5 beside jaws and dx=4..6 in throat) between curved cedar backs and square brown jaws.
    for idx, x0 in enumerate((6, 19, 32)):
        # Contact shadow cast on the blue trestle top & front under each clamp's jaw/screw
        hline(px, w, h, x0 + 6, x0 + 10, 16, col("blue", 2))
        hline(px, w, h, x0 + 6, x0 + 10, 17, col("blue", 1))

        # Clamping screw spindle pressing down onto the blue trestle top plane
        # Top T-handle pin above upper square jaw (y=1..2)
        hline(px, w, h, x0 + 6, x0 + 10, 1, col("steel", 0))
        put(px, w, h, x0 + 7, 1, col("steel", 5))
        put(px, w, h, x0 + 8, 1, col("steel", 6))
        put(px, w, h, x0 + 9, 1, col("steel", 3))
        put(px, w, h, x0 + 8, 2, col("steel", 4))
        put(px, w, h, x0 + 7, 2, col("steel", 0))
        put(px, w, h, x0 + 9, 2, col("steel", 0))

        # Threaded vertical screw (dx=7..9, y=10..15) + clamping shoe on trestle top (y=16)
        for sy in range(10, 16):
            put(px, w, h, x0 + 7, sy, col("steel", 0))
            thread_c = col("steel", 5) if (sy % 2 == 0) else col("steel", 3)
            put(px, w, h, x0 + 8, sy, thread_c)
            put(px, w, h, x0 + 9, sy, col("steel", 0))
        hline(px, w, h, x0 + 6, x0 + 10, 16, col("wood", 0))
        hline(px, w, h, x0 + 7, x0 + 9, 16, col("wood", 4))
        hline(px, w, h, x0 + 6, x0 + 10, 17, col("wood", 0))

        # Upper Curved Wooden C-Back Arch (cedar ramp, 3/4 top plane y=2..3, front y=4..5)
        hline(px, w, h, x0 + 2, x0 + 5, 1, col("cedar", 0))
        put(px, w, h, x0 + 1, 2, col("cedar", 0))
        hline(px, w, h, x0 + 2, x0 + 5, 2, col("cedar", 6))
        put(px, w, h, x0 + 1, 3, col("cedar", 0))
        hline(px, w, h, x0 + 2, x0 + 5, 3, col("cedar", 5))
        put(px, w, h, x0 + 0, 4, col("cedar", 0))
        put(px, w, h, x0 + 1, 4, col("cedar", 5))
        hline(px, w, h, x0 + 2, x0 + 5, 4, col("cedar", 4))
        put(px, w, h, x0 + 0, 5, col("cedar", 0))
        put(px, w, h, x0 + 1, 5, col("cedar", 5))
        put(px, w, h, x0 + 2, 5, col("cedar", 3))
        hline(px, w, h, x0 + 3, x0 + 5, 5, col("cedar", 0))

        # Vertical Curved Wooden C-Back Spine (dx=0..3, y=6..22)
        for cy in range(6, 23):
            put(px, w, h, x0 + 0, cy, col("cedar", 0))
            hi = col("cedar", 6) if cy < 11 else (col("cedar", 5) if cy < 19 else col("cedar", 4))
            mid = col("cedar", 4) if cy < 15 else col("cedar", 3)
            if cy in (10, 17):
                mid = col("floorwood", 3)
            put(px, w, h, x0 + 1, cy, hi)
            put(px, w, h, x0 + 2, cy, mid)
            put(px, w, h, x0 + 3, cy, col("cedar", 0))

        # Lower Curved Wooden C-Back Arch (y=23..26, leaving clear gap dx=4..5 at y=21..23)
        put(px, w, h, x0 + 0, 23, col("cedar", 0))
        put(px, w, h, x0 + 1, 23, col("cedar", 4))
        put(px, w, h, x0 + 2, 23, col("cedar", 3))
        put(px, w, h, x0 + 3, 23, col("cedar", 0))

        put(px, w, h, x0 + 1, 24, col("cedar", 0))
        put(px, w, h, x0 + 2, 24, col("cedar", 4))
        put(px, w, h, x0 + 3, 24, col("cedar", 3))
        hline(px, w, h, x0 + 4, x0 + 5, 24, col("cedar", 0))

        put(px, w, h, x0 + 1, 25, col("cedar", 0))
        hline(px, w, h, x0 + 2, x0 + 4, 25, col("cedar", 3))
        put(px, w, h, x0 + 5, 25, col("cedar", 2))

        hline(px, w, h, x0 + 2, x0 + 5, 26, col("cedar", 0))

        # Upper Square Brown Jaw (wood ramp, sharp square block dx=6..10, y=3..9)
        # Leaves clear gap at dx=4..5, y=6..9 between curved cedar back and square brown jaw
        rect_fill(px, w, h, x0 + 6, 3, x0 + 10, 9, col("wood", 0))
        # 3/4 Top plane of upper square jaw (y=4..5)
        hline(px, w, h, x0 + 7, x0 + 9, 4, col("wood", 6) if idx < 2 else col("wood", 5))
        hline(px, w, h, x0 + 7, x0 + 9, 5, col("wood", 5))
        # Square front face of upper square jaw (y=6..8)
        for jy in range(6, 9):
            put(px, w, h, x0 + 7, jy, col("wood", 4))
            put(px, w, h, x0 + 8, jy, col("wood", 3))
            put(px, w, h, x0 + 9, jy, col("wood", 2))

        # Lower Square Brown Jaw (wood ramp, sharp square block dx=6..10, y=21..27)
        # Leaves clear gap at dx=4..5, y=21..23 between curved cedar back and square brown jaw
        rect_fill(px, w, h, x0 + 6, 21, x0 + 10, 27, col("wood", 0))
        # 3/4 Top lip of lower square jaw jutting forward under blue trestle beam (y=22)
        put(px, w, h, x0 + 7, 22, col("wood", 5))
        put(px, w, h, x0 + 8, 22, col("wood", 5))
        put(px, w, h, x0 + 9, 22, col("wood", 4))
        # Square front face of lower square jaw (y=23..26)
        for jy in range(23, 27):
            put(px, w, h, x0 + 7, jy, col("wood", 4) if jy < 25 else col("wood", 3))
            put(px, w, h, x0 + 8, jy, col("wood", 3) if jy < 26 else col("wood", 2))
            put(px, w, h, x0 + 9, jy, col("wood", 2) if jy < 26 else col("wood", 1))

    return img


def draw_dry_dock_kayak() -> Image.Image:
    w, h = 48, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # 1. Dry-dock sculpted sand bed underneath the kayak (x=2..45, y=9..15)
    for x in range(2, 46):
        dist = abs(x - 23.5)
        if dist > 20.5:
            top_s, bot_s = 11, 13
        elif dist > 17.5:
            top_s, bot_s = 10, 14
        elif dist > 12.5:
            top_s, bot_s = 10, 15
        else:
            top_s, bot_s = 11, 15

        for y in range(top_s, bot_s + 1):
            if y == top_s or y == bot_s or x in (2, 45) or (dist > 20.0 and x in (3, 44)):
                put(px, w, h, x, y, col("soil", 0))
            else:
                if y == bot_s - 1:
                    c = col("soil", 3) if x < 30 else col("soil", 2)
                elif x < 18:
                    c = col("cedar", 5) if (x + y) % 3 != 0 else col("soil", 5)
                elif x < 34:
                    c = col("soil", 5) if (x + y) % 2 == 0 else col("soil", 4)
                else:
                    c = col("soil", 4) if y < bot_s - 1 else col("soil", 3)
                put(px, w, h, x, y, c)

    # Sand grain ripple highlights and pebbles
    for sx, sy in ((5, 11), (6, 11), (8, 12), (14, 14), (22, 14), (31, 14), (40, 12)):
        put(px, w, h, sx, sy, col("cedar", 6) if sx < 24 else col("cedar", 5))
    for sx, sy in ((11, 14), (27, 14), (37, 13)):
        put(px, w, h, sx, sy, col("soil", 2))

    # 2. Kayak hull profile tables across x=1..46 (strict 3/4 top-down view)
    # Pointed bow at x=1, pointed stern at x=46; cream deck ~45% height above blue wooden hull
    for x in range(1, 47):
        d = min(x - 1, 46 - x)  # distance from nearest pointed tip (0..22)
        if d == 0:
            top_y, gun_y, keel_y = 4, 4, 5
        elif d == 1:
            top_y, gun_y, keel_y = 3, 4, 6
        elif d <= 3:
            top_y, gun_y, keel_y = 3, 5, 8
        elif d <= 6:
            top_y, gun_y, keel_y = 2, 5, 9
        elif d <= 9:
            top_y, gun_y, keel_y = 2, 6, 10
        elif d <= 13:
            top_y, gun_y, keel_y = 1, 6, 11
        else:
            top_y, gun_y, keel_y = 1, 6, 12

        # Contact shadow on sand directly beneath keel
        if keel_y + 1 <= 14:
            put(px, w, h, x, keel_y + 1, col("soil", 0) if 8 <= x <= 39 else col("soil", 1))
        if keel_y + 2 <= 14 and 12 <= x <= 35:
            put(px, w, h, x, keel_y + 2, col("soil", 1))

        # Pointed wooden stem tips (x=1, x=46)
        if d == 0:
            put(px, w, h, x, 4, col("cream", 0))
            put(px, w, h, x, 5, col("blue", 0))
            continue
        if d == 1:
            put(px, w, h, x, 3, col("cream", 0))
            put(px, w, h, x, 4, col("cream", 5) if x < 24 else col("cream", 3))
            put(px, w, h, x, 5, col("blue", 4) if x < 24 else col("blue", 2))
            put(px, w, h, x, 6, col("blue", 0))
            continue

        # Cream deck (top plane: top_y .. gun_y)
        put(px, w, h, x, top_y, col("cream", 0))
        for y in range(top_y + 1, gun_y + 1):
            if y == top_y + 1:
                c = col("cream", 6) if x < 28 else col("cream", 5)
            elif y == gun_y:
                c = col("cream", 3) if x < 30 else col("cream", 2)
            else:
                c = col("cream", 5) if x < 26 else col("cream", 4)
            put(px, w, h, x, y, c)

        # Centerline foredeck, mid-deck, and aft-deck ridge seam
        mid_deck_y = (top_y + 1 + gun_y) // 2
        if (4 <= x <= 10) or (22 <= x <= 25) or (37 <= x <= 43):
            put(px, w, h, x, mid_deck_y, col("cream", 2))
            if mid_deck_y - 1 > top_y:
                put(px, w, h, x, mid_deck_y - 1, col("cream", 6))

        # Narrow blue wooden hull front/side face (gun_y + 1 .. keel_y)
        hull_h = keel_y - gun_y
        for y in range(gun_y + 1, keel_y):
            rel = y - (gun_y + 1)
            if rel == 0:
                c = col("blue", 5) if x < 16 else (col("blue", 4) if x < 36 else col("blue", 3))
            elif rel == 1:
                c = col("blue", 4) if x < 14 else (col("blue", 3) if x < 34 else col("blue", 2))
            elif rel == 2 and hull_h >= 5:
                c = col("blue", 2) if x < 32 else col("blue", 1)
            else:
                c = col("blue", 1)
            put(px, w, h, x, y, c)

        # Wooden hull plank butt ticks & lapstrake seam accent
        if x in (9, 18, 28, 37) and gun_y + 2 < keel_y:
            put(px, w, h, x, gun_y + 2, col("blue", 1))
        if x in (13, 23, 33) and gun_y + 3 < keel_y:
            put(px, w, h, x, gun_y + 3, col("blue", 0))

        # Bottom keel outline
        put(px, w, h, x, keel_y, col("blue", 0))

    # 3. Two dark oval cockpits cut into the cream deck (centered at x=16 and x=31)
    # Each oval spans 9px wide (cx-4 .. cx+4) x 5px tall (y=2..6), nestled inside the cream deck
    for cx in (16, 31):
        # Rounded wooden coaming rim (wood ramp)
        hline(px, w, h, cx - 2, cx + 2, 2, col("wood", 0))
        put(px, w, h, cx - 3, 3, col("wood", 0))
        put(px, w, h, cx + 3, 3, col("wood", 1))
        put(px, w, h, cx - 4, 4, col("wood", 1))
        put(px, w, h, cx + 4, 4, col("wood", 0))
        put(px, w, h, cx - 3, 5, col("wood", 3))
        put(px, w, h, cx + 3, 5, col("wood", 2))
        hline(px, w, h, cx - 2, cx + 2, 6, col("wood", 4))
        put(px, w, h, cx - 1, 6, col("wood", 5))
        put(px, w, h, cx + 2, 6, col("wood", 3))

        # Deep dark oval interior (y=3..5)
        hline(px, w, h, cx - 2, cx + 2, 3, col("darkwood", 0))
        hline(px, w, h, cx - 3, cx + 3, 4, col("darkwood", 0))
        put(px, w, h, cx - 2, 5, col("ink", 0))
        put(px, w, h, cx - 1, 5, col("ink", 0))
        put(px, w, h, cx, 5, col("darkwood", 1))
        put(px, w, h, cx + 1, 5, col("darkwood", 1))
        # Subtle curved wooden backrest inside rear-right of each cockpit
        put(px, w, h, cx + 2, 3, col("darkwood", 2))
        put(px, w, h, cx + 3, 4, col("darkwood", 3))
        put(px, w, h, cx + 2, 5, col("darkwood", 2))

    return img


def draw_scallop_9(px, w: int, h: int, x0: int, y0: int, light_shift: int = 0) -> None:
    # 9x6 ridged cream scallop fan with scalloped top wave, 3 radial ridges, and hinge ears
    # Row 0: wavy scalloped fan crest outline
    for dx in (1, 2, 4, 6, 7):
        put(px, w, h, x0 + dx, y0 + 0, col("cream", 0))

    # Row 1: three scalloped outer lobes separated by dark wave notches
    row1 = [
        ("cream", 0),
        ("cream", 6 - light_shift),
        ("cream", 5 - light_shift),
        ("cream", 0),
        ("cream", 6 - light_shift),
        ("cream", 0),
        ("cream", 5 - light_shift),
        ("cream", 4 - light_shift),
        ("cream", 0),
    ]
    for dx, (r, i) in enumerate(row1):
        put(px, w, h, x0 + dx, y0 + 1, col(r, i))

    # Row 2: radial ridges and shaded furrows
    row2 = [
        ("cream", 0),
        ("cream", 6 - light_shift),
        ("cream", 5 - light_shift),
        ("cream", 2),
        ("cream", 6 - light_shift),
        ("cream", 2),
        ("cream", 5 - light_shift),
        ("cream", 3),
        ("cream", 0),
    ]
    for dx, (r, i) in enumerate(row2):
        put(px, w, h, x0 + dx, y0 + 2, col(r, i))

    # Row 3: deeper radial grooves converging toward umbo
    row3 = [
        ("cream", 0),
        ("cream", 5 - light_shift),
        ("cream", 4),
        ("cream", 1),
        ("cream", 5 - light_shift),
        ("cream", 1),
        ("cream", 4),
        ("cream", 3),
        ("cream", 0),
    ]
    for dx, (r, i) in enumerate(row3):
        put(px, w, h, x0 + dx, y0 + 3, col(r, i))

    # Row 4: narrowing lower fan
    for dx, idx in ((1, 0), (2, 5 - light_shift), (3, 2), (4, 5 - light_shift), (5, 2), (6, 4), (7, 0)):
        put(px, w, h, x0 + dx, y0 + 4, col("cream", idx))

    # Row 5: hinge ears (auricles) & convex umbo above basket front rim
    for dx, idx in ((1, 0), (2, 4), (3, 5 - light_shift), (4, 6 - light_shift), (5, 4), (6, 3), (7, 0)):
        put(px, w, h, x0 + dx, y0 + 5, col("cream", idx))


def draw_scallop_10(px, w: int, h: int, x0: int, y0: int) -> None:
    # 10x7 center ridged cream scallop fan with 4 radial ridges
    for dx in (1, 2, 4, 5, 7, 8):
        put(px, w, h, x0 + dx, y0 + 0, col("cream", 0))

    row1 = [0, 6, 5, 0, 6, 5, 0, 5, 4, 0]
    for dx, idx in enumerate(row1):
        put(px, w, h, x0 + dx, y0 + 1, col("cream", idx))

    row2 = [0, 6, 5, 2, 6, 5, 2, 5, 3, 0]
    for dx, idx in enumerate(row2):
        put(px, w, h, x0 + dx, y0 + 2, col("cream", idx))

    row3 = [0, 5, 4, 1, 6, 4, 1, 4, 3, 0]
    for dx, idx in enumerate(row3):
        put(px, w, h, x0 + dx, y0 + 3, col("cream", idx))

    row4 = [0, 5, 3, 1, 5, 4, 1, 4, 2, 0]
    for dx, idx in enumerate(row4):
        put(px, w, h, x0 + dx, y0 + 4, col("cream", idx))

    for dx, idx in ((1, 0), (2, 5), (3, 2), (4, 5), (5, 5), (6, 2), (7, 4), (8, 0)):
        put(px, w, h, x0 + dx, y0 + 5, col("cream", idx))

    for dx, idx in ((1, 0), (2, 4), (3, 5), (4, 6), (5, 5), (6, 4), (7, 3), (8, 0)):
        put(px, w, h, x0 + dx, y0 + 6, col("cream", idx))


def draw_curved_rocker_foot(px, w: int, h: int, x_left: int, is_left: bool) -> None:
    # Draws a 17px-wide curved crescent rocker foot (dx=0..16) from y=23..29
    # with an open crescent daylight gap under the basket bottom rail (y=25)
    # Profile of (top_y, bot_y) across dx=0..16:
    profile = [
        (23, 25),  # 0: outer upturned tip
        (23, 26),  # 1
        (24, 27),  # 2
        (25, 28),  # 3
        (25, 28),  # 4: mounting strut
        (25, 28),  # 5: mounting strut
        (26, 29),  # 6: open gap at y=25 above rocker belly
        (26, 29),  # 7: lowest belly touching ground y=29
        (26, 29),  # 8
        (26, 29),  # 9
        (26, 29),  # 10
        (25, 28),  # 11: mounting strut
        (25, 28),  # 12: mounting strut
        (25, 28),  # 13
        (24, 27),  # 14
        (24, 26),  # 15: inner upturned tip
        (24, 25),  # 16
    ]
    if not is_left:
        profile = list(reversed(profile))

    for dx, (ty, by) in enumerate(profile):
        x = x_left + dx
        for y in range(ty, by + 1):
            is_edge = (dx in (0, 16)) or (y == by)
            # Top edge is dark outline except on exposed 3/4 upturned tips where top bevel catches light
            if y == ty:
                if (is_left and dx <= 2) or ((not is_left) and dx >= 14):
                    if dx in (0, 16):
                        put(px, w, h, x, y, col("wood", 0))
                    else:
                        put(px, w, h, x, y, col("wood", 5 if is_left else 4))
                else:
                    put(px, w, h, x, y, col("wood", 0))
            elif is_edge:
                put(px, w, h, x, y, col("wood", 0))
            elif y == ty + 1:
                put(px, w, h, x, y, col("wood", 5 if (is_left or dx < 9) else 4))
            else:
                put(px, w, h, x, y, col("wood", 3 if dx < 11 else 2))


def draw_shellfish_sluice_basket() -> Image.Image:
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # 1. Ground contact shadows beneath the two curved rocker feet (leaving center gap clear)
    hline(px, w, h, 7, 18, 29, col("pavement", 1))
    hline(px, w, h, 8, 17, 30, col("pavement", 1))
    hline(px, w, h, 9, 15, 30, col("asphalt", 0))

    hline(px, w, h, 29, 40, 29, col("pavement", 1))
    hline(px, w, h, 30, 39, 30, col("pavement", 1))
    hline(px, w, h, 32, 38, 30, col("asphalt", 0))

    # 2. Two curved wooden rocker feet (left: x=3..19, right: x=28..44)
    draw_curved_rocker_foot(px, w, h, 3, is_left=True)
    draw_curved_rocker_foot(px, w, h, 28, is_left=False)

    # 3. Broad slatted basket open 3/4 top plane & dark slatted interior (x=5..42, y=6..15)
    # Back top rim rail (x=7..40, y=6..8)
    hline(px, w, h, 7, 40, 6, col("cedar", 0))
    for x in range(8, 40):
        put(px, w, h, x, 7, col("cedar", 6) if x < 26 else col("cedar", 5))
        put(px, w, h, x, 8, col("cedar", 2))

    # Deep shaded interior of basket (x=7..40, y=9..14) with subtle rear-wall vertical slats
    rect_fill(px, w, h, 7, 9, 40, 14, col("darkwood", 0))
    for sx in range(9, 39, 3):
        vline(px, w, h, sx, 9, 11, col("darkwood", 2))
        vline(px, w, h, sx + 1, 9, 11, col("darkwood", 1))

    # 4. Three ridged cream scallops nestled inside the basket interior
    draw_scallop_9(px, w, h, 9, 9, light_shift=0)
    draw_scallop_10(px, w, h, 19, 8)
    draw_scallop_9(px, w, h, 30, 9, light_shift=1)

    # 5. Front rim rail & slatted front wall of the broad sluice basket (x=5..42, y=14..24)
    # Front rim 3/4 top plane (y=14..16) drawn in front of lower scallop hinges
    hline(px, w, h, 5, 42, 14, col("cedar", 0))
    for x in range(6, 42):
        put(px, w, h, x, 15, col("cedar", 6) if x < 26 else col("cedar", 5))
        put(px, w, h, x, 16, col("cedar", 3) if x < 30 else col("cedar", 2))
    put(px, w, h, 5, 15, col("cedar", 0))
    put(px, w, h, 5, 16, col("cedar", 0))
    put(px, w, h, 42, 15, col("cedar", 0))
    put(px, w, h, 42, 16, col("cedar", 0))

    # Corner posts (left x=6..7, right x=40..41, y=17..24) & bottom sill rail (y=23..24)
    rect_fill(px, w, h, 6, 17, 41, 22, col("darkwood", 0))

    # Left corner post
    vline(px, w, h, 5, 17, 23, col("cedar", 0))
    vline(px, w, h, 6, 17, 23, col("cedar", 5))
    vline(px, w, h, 7, 17, 23, col("cedar", 3))

    # Right corner post
    vline(px, w, h, 40, 17, 23, col("cedar", 3))
    vline(px, w, h, 41, 17, 23, col("cedar", 1))
    vline(px, w, h, 42, 17, 23, col("cedar", 0))

    # 11 vertical wooden sluice slats (2px slat + 1px dark sluice slot) across x=8..39, y=17..22
    for sx in range(8, 40, 3):
        is_right_side = sx >= 30
        c_left = col("cedar", 4 if is_right_side else 5)
        c_right = col("cedar", 2 if is_right_side else 3)
        # Rim overhang shadow at y=17
        put(px, w, h, sx, 17, col("cedar", 2))
        put(px, w, h, sx + 1, 17, col("cedar", 1))
        for sy in range(18, 22):
            put(px, w, h, sx, sy, c_left)
            put(px, w, h, sx + 1, sy, c_right)
        put(px, w, h, sx, 22, col("cedar", 3 if not is_right_side else 2))
        put(px, w, h, sx + 1, 22, col("cedar", 1))

    # Bottom frame sill rail (y=23..24)
    for x in range(6, 42):
        put(px, w, h, x, 23, col("cedar", 4) if x < 28 else col("cedar", 3))
    hline(px, w, h, 5, 42, 24, col("cedar", 0))

    # Small steel corner rivets on rim joints
    put(px, w, h, 7, 15, col("steel", 6))
    put(px, w, h, 40, 15, col("steel", 5))
    put(px, w, h, 7, 23, col("steel", 5))
    put(px, w, h, 40, 23, col("steel", 4))

    # 6. High grip at either end (tall 3/4 loop handles rising to y=1..14 with clear grip holes)
    # Left high grip (x=2..8, y=1..14; clear transparent hand-hold opening at x=4..5, y=5..9)
    # Solid lower end-wall connecting front-left & back-left basket corners (y=10..14)
    for y in range(10, 15):
        put(px, w, h, 2, y, col("wood", 0))
        put(px, w, h, 3, y, col("floorwood", 5))
        put(px, w, h, 4, y, col("cedar", 4))
        put(px, w, h, 5, y, col("cedar", 3))
        put(px, w, h, 6, y, col("cedar", 2))
        put(px, w, h, 7, y, col("wood", 0))
    hline(px, w, h, 4, 6, 10, col("wood", 0))

    # Left handle front upright post (x=2..3, y=3..10) & back upright post (x=6..8, y=2..9)
    for y in range(3, 10):
        put(px, w, h, 2, y, col("wood", 0))
        put(px, w, h, 3, y, col("floorwood", 5))
        if 5 <= y <= 9:
            # Ensure x=4..5 stays transparent open grip hole, outlined cleanly
            put(px, w, h, 3, y, col("wood", 0) if y in (5, 9) else col("floorwood", 4))
    # Widen front post by 1px at x=1..3 so post has outline + lit wood + inner outline around x=4..5 hole
    for y in range(3, 15):
        put(px, w, h, 1, y, col("wood", 0))
        put(px, w, h, 2, y, col("floorwood", 5) if y < 12 else col("floorwood", 4))
        put(px, w, h, 3, y, col("wood", 0) if 5 <= y <= 9 else col("floorwood", 3))
    put(px, w, h, 1, 15, col("wood", 0))
    hline(px, w, h, 2, 4, 15, col("wood", 0))

    for y in range(2, 10):
        put(px, w, h, 6, y, col("wood", 0))
        put(px, w, h, 7, y, col("floorwood", 4))
        put(px, w, h, 8, y, col("wood", 0))

    # Left handle high top grip bar (y=1..4, spanning x=2..8)
    hline(px, w, h, 3, 7, 1, col("wood", 0))
    put(px, w, h, 2, 2, col("wood", 0))
    hline(px, w, h, 3, 7, 2, col("floorwood", 5))
    put(px, w, h, 8, 2, col("wood", 0))
    put(px, w, h, 1, 3, col("wood", 0))
    hline(px, w, h, 2, 7, 3, col("floorwood", 4))
    put(px, w, h, 8, 3, col("wood", 0))
    hline(px, w, h, 3, 6, 4, col("wood", 0))

    # Right high grip (x=39..46, y=1..14; clear transparent hand-hold opening at x=42..43, y=5..9)
    # Solid lower end-wall connecting back-right & front-right corners (y=10..14)
    for y in range(10, 15):
        put(px, w, h, 40, y, col("wood", 0))
        put(px, w, h, 41, y, col("cedar", 2))
        put(px, w, h, 42, y, col("cedar", 3))
        put(px, w, h, 43, y, col("cedar", 2))
        put(px, w, h, 44, y, col("floorwood", 3))
        put(px, w, h, 45, y, col("floorwood", 2))
        put(px, w, h, 46, y, col("wood", 0))
    hline(px, w, h, 41, 43, 10, col("wood", 0))
    hline(px, w, h, 43, 46, 15, col("wood", 0))

    # Right handle back upright post (x=39..41, y=2..9)
    for y in range(2, 10):
        put(px, w, h, 39, y, col("wood", 0))
        put(px, w, h, 40, y, col("floorwood", 4))
        put(px, w, h, 41, y, col("wood", 0))

    # Right handle front upright post (x=44..46, y=3..14)
    for y in range(3, 15):
        put(px, w, h, 44, y, col("wood", 0) if 5 <= y <= 9 else col("floorwood", 3))
        put(px, w, h, 45, y, col("floorwood", 3) if y < 11 else col("floorwood", 2))
        put(px, w, h, 46, y, col("wood", 0))

    # Right handle high top grip bar (y=1..4, spanning x=39..46)
    hline(px, w, h, 40, 44, 1, col("wood", 0))
    put(px, w, h, 39, 2, col("wood", 0))
    hline(px, w, h, 40, 44, 2, col("floorwood", 5))
    put(px, w, h, 45, 2, col("wood", 0))
    put(px, w, h, 39, 3, col("wood", 0))
    hline(px, w, h, 40, 45, 3, col("floorwood", 3))
    put(px, w, h, 46, 3, col("wood", 0))
    hline(px, w, h, 41, 44, 4, col("wood", 0))

    return img


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-shipwrights-clamp-rack", (48, 32), draw_shipwrights_clamp_rack()),
        ("fa-dry-dock-kayak", (48, 16), draw_dry_dock_kayak()),
        ("fa-shellfish-sluice-basket", (48, 32), draw_shellfish_sluice_basket()),
    ]

    for sprite_id, size, image in sprites:
        validate_sprite(image, size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        image.save(out_path, format="PNG")


if __name__ == "__main__":
    main()