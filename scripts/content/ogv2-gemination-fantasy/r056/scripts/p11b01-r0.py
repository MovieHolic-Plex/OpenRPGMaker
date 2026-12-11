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


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE_HEX.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for shades in PAL.values() for c in shades
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def in_ellipse(x: float, y: float, cx: float, cy: float, rx: float, ry: float) -> bool:
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0


def validate_sprite(img: Image.Image, sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: size must be (32, 32), got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) not in locked palette"
                )


def draw_copper_wash_dolly() -> Image.Image:
    """32x32 upright wooden laundry dolly (T-handle on long pole ending in a small
    copper stool-like head with three short legs) standing inside a copper wash tub."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    copper_out = PAL["brick"][0]
    copper = PAL["orange"]
    brick = PAL["brick"]
    cha = PAL["cha"]
    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    steel = PAL["steel"]

    # 1. Soft opaque contact shadow under the copper wash tub
    hline(img, 8, 23, 30, PAL["pavement"][0])
    hline(img, 10, 21, 30, PAL["ink"][0])
    hline(img, 7, 24, 29, PAL["pavement"][0])
    hline(img, 9, 22, 29, PAL["ink"][0])

    # 2. Compute 3/4-view tapered copper wash tub masks
    cx = 15.5
    frustum: set[tuple[int, int]] = set()
    steps = 24
    for i in range(steps + 1):
        t = i / steps
        cy_t = 18.0 + t * 6.0
        rx_t = 12.8 - t * 2.0
        ry_t = 6.3 - t * 1.0
        for y in range(11, 31):
            for x in range(2, 30):
                if in_ellipse(x, y, cx, cy_t, rx_t, ry_t):
                    frustum.add((x, y))

    rim_outer: set[tuple[int, int]] = set()
    bowl_inner: set[tuple[int, int]] = set()
    floor_inner: set[tuple[int, int]] = set()
    for y in range(11, 26):
        for x in range(2, 30):
            if in_ellipse(x, y, cx, 18.0, 12.8, 6.3):
                rim_outer.add((x, y))
            if in_ellipse(x, y, cx, 18.2, 10.9, 4.6):
                bowl_inner.add((x, y))
            if in_ellipse(x, y, cx, 20.4, 8.8, 3.0):
                floor_inner.add((x, y))

    # Outer silhouette outline of the tub
    tub_outline: set[tuple[int, int]] = set()
    for (x, y) in frustum:
        if any((x + dx, y + dy) not in frustum for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
            tub_outline.add((x, y))

    # Track bottom edge of rim_outer and bottom edge of frustum per column for copper wall banding
    rim_bot_y: dict[int, int] = {}
    tub_bot_y: dict[int, int] = {}
    for x in range(2, 30):
        ry_vals = [y for (px_x, y) in rim_outer if px_x == x]
        if ry_vals:
            rim_bot_y[x] = max(ry_vals)
        ty_vals = [y for (px_x, y) in frustum if px_x == x]
        if ty_vals:
            tub_bot_y[x] = max(ty_vals)

    # 3. Shade tub exterior front wall (cylinder lit from top-left)
    for (x, y) in frustum:
        if (x, y) in rim_outer:
            continue
        if (x, y) in tub_outline:
            px(img, x, y, copper_out)
            continue

        # Base cylindrical copper shade across X
        if x <= 6:
            base_c = copper[2]
        elif x <= 9:
            base_c = copper[3]
        elif x <= 13:
            base_c = copper[4]
        elif x <= 18:
            base_c = copper[3]
        elif x <= 22:
            base_c = copper[2]
        elif x <= 24:
            base_c = copper[1]
        else:
            base_c = brick[1]

        rby = rim_bot_y.get(x, 24)
        tby = tub_bot_y.get(x, 29)
        dy_wall = y - rby

        # Overhang shadow directly below the rolled rim
        if dy_wall == 1:
            c = copper[2] if (9 <= x <= 14) else (copper[1] if x <= 20 else brick[1])
        # Raised horizontal copper hoop band midway down the tub wall
        elif dy_wall == 2 and y < tby - 1:
            if 9 <= x <= 13:
                c = copper[5]
            elif 6 <= x <= 18:
                c = copper[4]
            elif x <= 22:
                c = copper[3]
            else:
                c = copper[2]
        elif dy_wall == 3 and y < tby:
            if 9 <= x <= 14:
                c = copper[3]
            elif x <= 19:
                c = copper[2]
            elif x <= 23:
                c = copper[1]
            else:
                c = brick[1]
        else:
            c = copper[5] if (10 <= x <= 12 and y < tby - 1) else base_c

        px(img, x, y, c)

    # Small bright rivet accents along the coopered band
    for rx_rivet, c_rivet in ((8, copper[4]), (15, copper[5]), (22, copper[3])):
        ry_rivet = rim_bot_y.get(rx_rivet, 24) + 2
        if (rx_rivet, ry_rivet) in frustum and (rx_rivet, ry_rivet) not in tub_outline:
            px(img, rx_rivet, ry_rivet, c_rivet)

    # 4. Shade hollow tub interior (inner curved wall + dark bronze floor)
    for (x, y) in bowl_inner:
        if (x, y) in floor_inner:
            # Flat interior bottom floor kept dark warm bronze so the 3 copper dolly legs pop
            if 15 <= x <= 21 and 19 <= y <= 21:
                px(img, x, y, cha[2])
            else:
                px(img, x, y, cha[1])
        else:
            # Inner bowl wall: cast shadow on left, top-left light hitting inner right wall
            if x <= 10:
                px(img, x, y, cha[0])
            elif x <= 15:
                px(img, x, y, cha[1])
            elif x <= 20:
                px(img, x, y, brick[2])
            elif x <= 23:
                px(img, x, y, copper[2])
            else:
                px(img, x, y, copper[3])

    # 5. Shade rolled copper rim around the tub opening
    rim_ring = rim_outer - bowl_inner
    for (x, y) in rim_ring:
        if (x, y) in tub_outline and y <= 19:
            px(img, x, y, copper_out)
        elif (x, y + 1) in frustum and (x, y + 1) not in rim_outer:
            # Lower lip crease of the front rolled rim
            px(img, x, y, copper[1] if x <= 19 else brick[1])
        elif y <= 14 and (x, y + 1) in bowl_inner:
            px(img, x, y, brick[1])
        else:
            if x <= 14:
                px(img, x, y, copper[5] if y >= 15 else copper[4])
            elif x <= 20:
                px(img, x, y, copper[4])
            elif x <= 24:
                px(img, x, y, copper[3])
            else:
                px(img, x, y, copper[2])

    # Ensure outer left/right tub contour remains unbroken
    for (x, y) in tub_outline:
        px(img, x, y, copper_out)

    # 6. Forged-iron side loop handles on left and right of wash tub
    # Left handle (x=1..3, y=17..20)
    px(img, 2, 17, steel[0])
    px(img, 3, 17, steel[0])
    px(img, 1, 18, steel[0])
    px(img, 2, 18, steel[5])
    px(img, 3, 18, steel[3])
    px(img, 1, 19, steel[0])
    px(img, 2, 19, steel[2])
    px(img, 2, 20, steel[0])
    px(img, 3, 20, steel[0])

    # Right handle (x=28..30, y=17..20)
    px(img, 28, 17, steel[0])
    px(img, 29, 17, steel[0])
    px(img, 28, 18, steel[2])
    px(img, 29, 18, steel[4])
    px(img, 30, 18, steel[0])
    px(img, 29, 19, steel[1])
    px(img, 30, 19, steel[0])
    px(img, 28, 20, steel[0])
    px(img, 29, 20, steel[0])

    # 7. Small copper stool-like dolly head with three short legs standing inside the tub
    # Contact dots under each of the 3 short legs on the tub floor
    hline(img, 9, 11, 21, cha[0])
    hline(img, 14, 17, 22, cha[0])
    hline(img, 20, 22, 21, cha[0])

    # Left short copper leg (x=9..11, y=17..20)
    vline(img, 9, 17, 20, copper_out)
    px(img, 10, 17, copper[4])
    px(img, 10, 18, copper[4])
    px(img, 10, 19, copper[3])
    px(img, 10, 20, copper_out)
    vline(img, 11, 17, 20, copper_out)

    # Center-front short copper leg (x=14..17, y=17..21 — steps 1px lower in 3/4 view)
    vline(img, 14, 17, 21, copper_out)
    px(img, 15, 17, copper[4])
    px(img, 15, 18, copper[5])
    px(img, 15, 19, copper[4])
    px(img, 15, 20, copper[3])
    px(img, 15, 21, copper_out)
    px(img, 16, 17, copper[3])
    px(img, 16, 18, copper[3])
    px(img, 16, 19, copper[3])
    px(img, 16, 20, copper[2])
    px(img, 16, 21, copper_out)
    vline(img, 17, 17, 21, copper_out)

    # Right short copper leg (x=20..22, y=17..20)
    vline(img, 20, 17, 20, copper_out)
    px(img, 21, 17, copper[3])
    px(img, 21, 18, copper[3])
    px(img, 21, 19, copper[2])
    px(img, 21, 20, copper_out)
    vline(img, 22, 17, 20, copper_out)

    # Oval stool-like copper dolly head cap (x=9..22, y=14..17)
    hline(img, 11, 20, 14, copper_out)
    # Top plane of stool head (y=15)
    px(img, 9, 15, copper_out)
    px(img, 10, 15, copper_out)
    px(img, 11, 15, copper[5])
    px(img, 12, 15, copper[5])
    px(img, 13, 15, copper[4])
    px(img, 18, 15, copper[4])
    px(img, 19, 15, copper[3])
    px(img, 20, 15, copper[3])
    px(img, 21, 15, copper_out)
    px(img, 22, 15, copper_out)

    # Front rim thickness of stool head (y=16)
    px(img, 9, 16, copper_out)
    px(img, 10, 16, copper[4])
    px(img, 11, 16, copper[5])
    px(img, 12, 16, copper[4])
    px(img, 13, 16, copper[4])
    px(img, 14, 16, copper[4])
    px(img, 15, 16, copper[3])
    px(img, 16, 16, copper[3])
    px(img, 17, 16, copper[3])
    px(img, 18, 16, copper[2])
    px(img, 19, 16, copper[2])
    px(img, 20, 16, copper[1])
    px(img, 21, 16, copper[1])
    px(img, 22, 16, copper_out)

    # Underside outline between the three legs (y=17)
    hline(img, 12, 13, 17, copper_out)
    hline(img, 18, 19, 17, copper_out)

    # Copper ferrule collar where wooden shaft seats into the stool head (x=14..17, y=14..15)
    px(img, 14, 14, copper_out)
    px(img, 15, 14, copper[5])
    px(img, 16, 14, copper[3])
    px(img, 17, 14, copper_out)
    px(img, 14, 15, copper_out)
    px(img, 15, 15, copper[4])
    px(img, 16, 15, copper[2])
    px(img, 17, 15, copper_out)

    # 8. Long upright dark wooden shaft / pole (x=14..17, y=5..13)
    for y in range(5, 14):
        px(img, 14, y, dwood[0])
        if y == 5:
            # Slight contact shadow under T-crossbar
            px(img, 15, y, wood[3])
            px(img, 16, y, dwood[3])
        elif y in (9, 12):
            # Subtle wood grain variation
            px(img, 15, y, wood[4])
            px(img, 16, y, wood[2])
        else:
            px(img, 15, y, wood[5])
            px(img, 16, y, dwood[4])
        px(img, 17, y, dwood[0])

    # 9. Thick T-shaped horizontal wooden grip across the top (x=8..23, y=1..5)
    draw.rectangle([9, 1, 22, 1], fill=dwood[0])
    # Top plane of horizontal wooden grip (y=2)
    px(img, 8, 2, dwood[0])
    px(img, 9, 2, wood[4])
    hline(img, 10, 16, 2, wood[6])
    hline(img, 17, 21, 2, wood[5])
    px(img, 22, 2, wood[3])
    px(img, 23, 2, dwood[0])

    # Upper front face of grip (y=3)
    px(img, 8, 3, dwood[0])
    px(img, 9, 3, wood[3])
    hline(img, 10, 15, 3, wood[5])
    hline(img, 16, 20, 3, wood[4])
    hline(img, 21, 22, 3, wood[2])
    px(img, 23, 3, dwood[0])

    # Lower shaded front face of grip (y=4)
    px(img, 8, 4, dwood[0])
    hline(img, 9, 13, 4, wood[2])
    px(img, 14, 4, wood[3])
    px(img, 15, 4, wood[3])
    px(img, 16, 4, wood[2])
    px(img, 17, 4, dwood[3])
    hline(img, 18, 22, 4, dwood[3])
    px(img, 23, 4, dwood[0])

    # Bottom outline of left and right T-arms (y=5)
    hline(img, 9, 13, 5, dwood[0])
    hline(img, 18, 22, 5, dwood[0])

    return img


def draw_splayed_rake_heads() -> Image.Image:
    """32x32 3/4 top-down wooden rack holding three iron rake heads lying horizontally,
    each a straight iron bar with a row of short straight tines pointing straight down."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood_out = PAL["wood"][0]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    dwood = PAL["darkwood"]
    steel = PAL["steel"]
    kuro = PAL["kuro"]

    # 1. Opaque soft contact shadow under the oak rack base
    hline(img, 5, 28, 30, PAL["pavement"][0])
    hline(img, 7, 26, 30, PAL["ink"][0])
    px(img, 29, 29, PAL["pavement"][0])

    # 2. Low oak rack base platform in 3/4 perspective (x=4..28, y=22..29)
    # Top plane (y=22..26) + front vertical face (y=27..29)
    hline(img, 4, 28, 22, wood_out)

    for y in range(23, 27):
        px(img, 4, y, wood_out)
        px(img, 28, y, wood_out)
        for x in range(5, 28):
            if y == 23:
                c = cedar[4] if x <= 16 else cedar[3]
            elif y == 26:
                # Front-top chamfer catching top-left light
                c = cedar[6] if x <= 16 else (cedar[5] if x <= 23 else cedar[4])
            else:
                c = cedar[5] if x <= 15 else (cedar[4] if x <= 23 else cedar[3])
            px(img, x, y, c)

    # Subtle oak wood grain streaks on top plane
    hline(img, 12, 15, 24, cedar[4])
    hline(img, 18, 21, 25, cedar[3])

    # Front vertical face of the oak base block (y=27..28) + bottom outline (y=29)
    for y in (27, 28):
        px(img, 4, y, wood_out)
        px(img, 28, y, wood_out)
        for x in range(5, 28):
            if y == 27:
                c = cedar[3] if x <= 13 else (cedar[2] if x <= 22 else cedar[1])
            else:
                c = cedar[2] if x <= 12 else (cedar[1] if x <= 21 else wood[2])
            px(img, x, y, c)

    # Three recessed dark handle-sockets on the front face of the oak block
    for sx1, sx2 in ((8, 9), (15, 17), (23, 24)):
        hline(img, sx1, sx2, 27, dwood[0])
        hline(img, sx1, sx2, 28, wood[1])
        px(img, sx2, 28, cedar[3])

    hline(img, 4, 28, 29, wood_out)

    # 3. Top rear oak cross-rail uniting the two stepped side uprights (x=7..25, y=1..3)
    hline(img, 8, 24, 1, wood_out)
    px(img, 7, 2, wood_out)
    hline(img, 8, 16, 2, cedar[5])
    hline(img, 17, 24, 2, cedar[4])
    px(img, 25, 2, wood_out)

    # 4. Left (x=7..11) and Right (x=21..25) stepped oak rack uprights
    # Mortised cleanly into the oak base top plane at y=24..25
    for post_x, is_left in ((7, True), (21, False)):
        vline(img, post_x, 2, 24, wood_out)
        vline(img, post_x + 4, 2, 24, wood_out)
        for y in range(2, 25):
            if y in (2, 10, 19):
                # Sunlit 3/4 horizontal step ledges supporting each rake tier
                c0 = cedar[6] if is_left else cedar[5]
                c1 = cedar[5] if is_left else cedar[4]
                c2 = cedar[4] if is_left else cedar[3]
            elif y in (9, 18):
                # Step back-crease
                c0, c1, c2 = wood[1], wood[2], wood[1]
            else:
                # Vertical front faces of the stepped oak cheeks
                c0 = cedar[4] if is_left else cedar[3]
                c1 = cedar[3] if is_left else cedar[2]
                c2 = cedar[2] if is_left else cedar[1]
            px(img, post_x + 1, y, c0)
            px(img, post_x + 2, y, c1)
            px(img, post_x + 3, y, c2)

        # Mortise seam & small cast shadow on oak base top plane
        hline(img, post_x, post_x + 4, 25, wood[1])
        if post_x + 5 <= 27:
            px(img, post_x + 5, 23, cedar[2])
            px(img, post_x + 5, 24, cedar[3])

        # Small wooden support pegs cradling the upper two bars
        for peg_y in (6, 15):
            peg_x = post_x + 1 if is_left else post_x + 3
            px(img, peg_x, peg_y, cedar[6] if is_left else cedar[5])
            px(img, peg_x, peg_y + 1, wood[1])

    # 5. Three horizontal forged-iron rake heads (straight crossbar + socket + 9 straight downward tines)
    tine_xs = [4, 7, 10, 13, 16, 19, 22, 25, 28]
    bar_tiers = [2, 11, 20]

    for tier_idx, y0 in enumerate(bar_tiers):
        # Central rear iron handle-socket collar (x=14..18, y0-1 .. y0)
        sy = y0 - 1
        px(img, 14, sy, steel[0])
        px(img, 15, sy, steel[4])
        px(img, 16, sy, kuro[0])  # Hollow socket opening
        px(img, 17, sy, steel[2])
        px(img, 18, sy, steel[0])

        # Straight horizontal iron spine bar (x=2..30, y=y0..y0+3)
        # Top outline (y0), bright 3/4 top plane (y0+1), darker front face (y0+2), bottom edge (y0+3)
        draw.rectangle([2, y0, 30, y0], fill=steel[0])
        # Blend socket collar neck into top outline at x=15..17
        px(img, 15, y0, steel[5])
        px(img, 16, y0, steel[3])
        px(img, 17, y0, steel[2])

        # Left and right end caps of the straight iron bar
        vline(img, 2, y0, y0 + 3, steel[0])
        vline(img, 30, y0, y0 + 3, steel[0])

        # Top plane of horizontal bar (y0 + 1)
        for x in range(3, 30):
            if x <= 11:
                c_top = steel[6] if x in (5, 6, 7, 8) else steel[5]
            elif x <= 20:
                c_top = steel[5]
            else:
                c_top = steel[4]
            px(img, x, y0 + 1, c_top)

        # Front vertical face of horizontal bar (y0 + 2)
        for x in range(3, 30):
            if x <= 13:
                c_front = steel[3]
            elif x <= 22:
                c_front = steel[2]
            else:
                c_front = steel[1]
            px(img, x, y0 + 2, c_front)

        # Underside outline of bar (y0 + 3)
        hline(img, 2, 30, y0 + 3, steel[0])

        # Row of 9 short straight iron tines pointing straight down (y = y0+3 .. y0+6)
        for tx in tine_xs:
            if tx <= 19:
                px(img, tx, y0 + 3, steel[2])
                px(img, tx, y0 + 4, steel[5])
                px(img, tx, y0 + 5, steel[3])
                px(img, tx, y0 + 6, steel[0])
            else:
                px(img, tx, y0 + 3, steel[1])
                px(img, tx, y0 + 4, steel[4])
                px(img, tx, y0 + 5, steel[2])
                px(img, tx, y0 + 6, steel[0])

            # Cast shadow where tines pass directly in front of the oak posts or oak base
            if tx == 22 and tier_idx < 2:
                px(img, 23, y0 + 4, cedar[1])
                px(img, 23, y0 + 5, cedar[1])
            if tier_idx == 2 and 5 <= tx + 1 <= 27:
                px(img, tx + 1, 26, cedar[3])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-copper-wash-dolly": draw_copper_wash_dolly(),
        "fa-splayed-rake-heads": draw_splayed_rake_heads(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()