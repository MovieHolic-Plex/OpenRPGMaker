import math
import os
import random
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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


P: dict[str, list[tuple[int, int, int, int]]] = {
    ramp: [hex_to_rgba(c) for c in colors] for ramp, colors in PALETTE_HEX.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (rgba[0], rgba[1], rgba[2]) for ramp in P.values() for rgba in ramp
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, color)


def fill_rect(
    img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]
) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            px(img, x, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def draw_wooden_canteen() -> Image.Image:
    """fa-camp-wooden-canteen (32x32):
    A flat oak canteen rests upright between two stones, with a cork jutting
    from its round shoulder and two dark bands crossing its disk-shaped front.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = P["wood"]
    cedar = P["cedar"]
    kuro = P["kuro"]
    steel = P["steel"]
    straw = P["straw"]
    cream = P["cream"]
    stone = P["stone"]
    ink = P["ink"]
    pavement = P["pavement"]

    # Ground contact shadow beneath stones and canteen base
    hline(img, 3, 28, 28, pavement[0])
    hline(img, 2, 29, 29, pavement[0])
    hline(img, 4, 27, 29, ink[0])
    hline(img, 5, 11, 30, pavement[0])
    hline(img, 12, 19, 30, ink[0])
    hline(img, 20, 26, 30, pavement[0])

    # Canteen geometry: 3/4 top-down drum/disk
    # Back cylinder arch (round top shoulder plane) + front circular disk face
    cx = 15.5
    back_cy, back_rx, back_ry = 14.3, 9.6, 8.6
    front_cy, front_rx, front_ry = 18.8, 9.6, 9.2

    in_back = set()
    in_front = set()
    in_body = set()

    for y in range(4, 30):
        for x in range(5, 27):
            db = ((x - cx) / back_rx) ** 2 + ((y - back_cy) / back_ry) ** 2
            df = ((x - cx) / front_rx) ** 2 + ((y - front_cy) / front_ry) ** 2
            is_b = db <= 1.0
            is_f = df <= 1.0
            is_side = (abs(x - cx) <= front_rx) and (back_cy <= y <= front_cy)
            if is_b:
                in_back.add((x, y))
            if is_f:
                in_front.add((x, y))
            if is_b or is_f or is_side:
                in_body.add((x, y))

    # Draw outer silhouette and 3/4 round shoulder plane (top thickness of oak drum)
    for x, y in sorted(in_body):
        is_edge = any(
            (x + dx, y + dy) not in in_body for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            px(img, x, y, wood[0])
            continue

        if (x, y) not in in_front:
            # Top/side curved oak shoulder plane with radial stave seams
            if x in (9, 13, 18, 22):
                shade = wood[2] if x < 19 else wood[1]
            else:
                if x <= 11:
                    shade = cedar[5] if y <= 9 else wood[6]
                elif x <= 15:
                    shade = wood[6] if y <= 8 else wood[5]
                elif x <= 19:
                    shade = wood[4]
                elif x <= 22:
                    shade = wood[3]
                else:
                    shade = wood[2]
            px(img, x, y, shade)

    # Draw disk-shaped oak front face (y ~ 10..28)
    for x, y in sorted(in_front):
        is_body_edge = any(
            (x + dx, y + dy) not in in_body for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_body_edge:
            px(img, x, y, wood[0])
            continue

        is_front_rim = any(
            (x + dx, y + dy) not in in_front for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        dx = (x - cx) / front_rx
        dy = (y - front_cy) / front_ry
        dist = math.sqrt(dx * dx + dy * dy)

        if is_front_rim:
            # Crisp bevel separating the round top shoulder from the flat disk front
            if dy < -0.15 and dx < 0.35:
                px(img, x, y, cedar[5])
            elif dy < 0.15 and dx < 0.6:
                px(img, x, y, wood[6])
            elif dx < 0.0:
                px(img, x, y, wood[4])
            else:
                px(img, x, y, wood[2])
            continue

        # Inner oak disk face: vertical oak staves + turned central ring
        light = -0.65 * dx - 0.55 * dy
        if 0.28 <= dist <= 0.42:
            # Subtle turned ring boss on the oak disk face
            if light > 0.12:
                col = cedar[5]
            elif light > -0.15:
                col = wood[5]
            else:
                col = wood[3]
        else:
            if x in (10, 14, 18, 21):
                # Oak stave seam lines
                col = wood[3] if light > 0.0 else wood[2]
            else:
                if light > 0.42:
                    col = wood[6]
                elif light > 0.10:
                    col = wood[5]
                elif light > -0.22:
                    col = wood[4]
                elif light > -0.52:
                    col = wood[3]
                else:
                    col = wood[2]
        px(img, x, y, col)

    # Wood grain accents on disk front
    px(img, 11, 12, cedar[5])
    px(img, 12, 12, cedar[5])
    px(img, 9, 18, wood[6])
    px(img, 12, 19, wood[3])
    px(img, 19, 18, wood[2])
    px(img, 16, 25, wood[2])

    # Two dark bands crossing the disk-shaped front (and wrapping onto shoulder edges)
    for band_base_y in (13, 20):
        for x in range(6, 26):
            # Slight 1px downward curve across the front disk to reinforce 3/4 volume
            dip = 1 if 10 <= x <= 21 else 0
            by = band_base_y + dip
            for row in range(3):
                yy = by + row
                if (x, yy) not in in_body:
                    continue
                is_outer = any(
                    (x + dx, yy + dy) not in in_body
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )
                if is_outer:
                    px(img, x, yy, kuro[0])
                elif row == 0:
                    if x <= 12:
                        px(img, x, yy, kuro[4])
                    elif x <= 18:
                        px(img, x, yy, kuro[3])
                    else:
                        px(img, x, yy, kuro[2])
                elif row == 1:
                    if x in (10, 16, 21):
                        # Small metallic strap rivets
                        px(img, x, yy, steel[5] if x < 18 else steel[3])
                    elif x <= 13:
                        px(img, x, yy, kuro[3])
                    elif x <= 19:
                        px(img, x, yy, kuro[2])
                    else:
                        px(img, x, yy, kuro[1])
                else:
                    px(img, x, yy, kuro[0])

        # Wrap bands 2px back onto the visible left/right drum thickness
        for wx in (6, 7):
            if (wx, band_base_y - 1) in in_body and (wx, band_base_y - 1) not in in_front:
                px(img, wx, band_base_y - 1, kuro[2] if wx == 7 else kuro[0])
        for wx in (24, 25):
            if (wx, band_base_y - 1) in in_body and (wx, band_base_y - 1) not in in_front:
                px(img, wx, band_base_y - 1, kuro[1] if wx == 24 else kuro[0])

    # Spout collar + cork jutting from the canteen's round upper-right/top shoulder
    # Wooden neck ring seated on the round shoulder (x=13..18, y=5..7)
    hline(img, 13, 18, 7, wood[1])
    px(img, 12, 6, wood[0])
    px(img, 13, 6, wood[5])
    px(img, 14, 6, wood[4])
    px(img, 15, 6, wood[4])
    px(img, 16, 6, wood[3])
    px(img, 17, 6, wood[2])
    px(img, 18, 6, wood[2])
    px(img, 19, 6, wood[0])

    # Cork stopper jutting upward with visible 3/4 top circular plane (x=13..18, y=1..5)
    hline(img, 14, 17, 1, straw[0])
    for yy in range(2, 6):
        px(img, 13, yy, straw[0])
        px(img, 18, yy, straw[0])
    # Cork 3/4 top face (y=2..3)
    px(img, 14, 2, cream[5])
    px(img, 15, 2, cream[5])
    px(img, 16, 2, straw[5])
    px(img, 17, 2, straw[4])
    px(img, 14, 3, straw[5])
    px(img, 15, 3, straw[5])
    px(img, 16, 3, straw[4])
    px(img, 17, 3, straw[3])
    # Cork cylindrical front face (y=4..5)
    px(img, 14, 4, straw[4])
    px(img, 15, 4, straw[3])
    px(img, 16, 4, straw[1])  # natural cork pore
    px(img, 17, 4, straw[2])
    px(img, 14, 5, straw[3])
    px(img, 15, 5, straw[3])
    px(img, 16, 5, straw[2])
    px(img, 17, 5, straw[1])

    # Left bracing stone (x=1..9, y=18..28) with clear 3/4 top facet
    left_stone_rows = {
        18: (3, 7),
        19: (2, 8),
        20: (1, 9),
        21: (1, 9),
        22: (1, 10),
        23: (1, 10),
        24: (1, 10),
        25: (1, 10),
        26: (2, 10),
        27: (2, 9),
        28: (3, 8),
    }
    left_stone = {
        (x, y) for y, (x0, x1) in left_stone_rows.items() for x in range(x0, x1 + 1)
    }
    for x, y in sorted(left_stone):
        is_edge = any(
            (x + dx, y + dy) not in left_stone for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            px(img, x, y, stone[0])
        elif y <= 21:
            # 3/4 top plane of left stone
            if x <= 5 and y <= 20:
                px(img, x, y, stone[6])
            elif x <= 7:
                px(img, x, y, stone[5])
            else:
                px(img, x, y, stone[4])
        elif y == 22:
            # Bevel edge between top and front face
            px(img, x, y, stone[5] if x <= 5 else stone[3])
        else:
            # Front and right shaded facets
            if y >= 27:
                px(img, x, y, stone[1])
            elif x <= 4:
                px(img, x, y, stone[4])
            elif x <= 7:
                px(img, x, y, stone[3])
            else:
                px(img, x, y, stone[2])
    px(img, 5, 24, stone[2])

    # Right bracing stone (x=21..30, y=19..28) with clear 3/4 top facet
    right_stone_rows = {
        19: (24, 28),
        20: (23, 29),
        21: (22, 30),
        22: (21, 30),
        23: (21, 30),
        24: (21, 30),
        25: (21, 30),
        26: (21, 29),
        27: (22, 29),
        28: (23, 28),
    }
    right_stone = {
        (x, y) for y, (x0, x1) in right_stone_rows.items() for x in range(x0, x1 + 1)
    }
    for x, y in sorted(right_stone):
        is_edge = any(
            (x + dx, y + dy) not in right_stone for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            px(img, x, y, stone[0])
        elif y <= 22:
            # 3/4 top plane of right stone
            if x <= 25:
                px(img, x, y, stone[5])
            elif x <= 27:
                px(img, x, y, stone[4])
            else:
                px(img, x, y, stone[3])
        else:
            # Front and right shaded facets
            if y >= 27 or x >= 28:
                px(img, x, y, stone[1])
            elif x <= 24:
                px(img, x, y, stone[3])
            else:
                px(img, x, y, stone[2])
    px(img, 24, 22, stone[5])
    px(img, 26, 25, stone[1])

    return img


def draw_pack_table() -> Image.Image:
    """fa-camp-pack-table (48x32):
    An olive travel chest stands open with its plank lid folded forward into a
    table on two short legs, exposing a wide ochre shelf behind the tabletop.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    moss = P["moss"]
    yellow = P["yellow"]
    floorwood = P["floorwood"]
    wood = P["wood"]
    steel = P["steel"]
    ink = P["ink"]
    pavement = P["pavement"]

    # Ground contact shadows: under rear chest base and under each short front leg
    hline(img, 5, 42, 22, ink[0])
    hline(img, 6, 41, 23, pavement[0])
    # Left leg contact shadow
    hline(img, 6, 12, 29, pavement[0])
    hline(img, 7, 11, 29, ink[0])
    hline(img, 7, 11, 30, pavement[0])
    # Right leg contact shadow
    hline(img, 35, 41, 29, pavement[0])
    hline(img, 36, 40, 29, ink[0])
    hline(img, 36, 40, 30, pavement[0])

    # 1. Rear upright open olive travel chest (x=6..41, y=1..22)
    fill_rect(img, 6, 1, 41, 22, moss[0])

    # Top rim thickness of the open olive chest (y=2..3)
    hline(img, 7, 25, 2, moss[5])
    hline(img, 26, 40, 2, moss[4])
    hline(img, 7, 29, 3, moss[4])
    hline(img, 30, 40, 3, moss[3])

    # Left & right olive chest side walls (3/4 top edge + outer vertical sides)
    for yy in range(4, 14):
        px(img, 7, yy, moss[4])
        px(img, 8, yy, moss[3])
        px(img, 39, yy, moss[3])
        px(img, 40, yy, moss[2])

    # Lower chest corners visible behind/beside the tabletop (y=14..21)
    for yy in range(14, 22):
        px(img, 5, yy, moss[0])
        px(img, 6, yy, moss[3] if yy < 19 else moss[2])
        px(img, 41, yy, moss[1])
        px(img, 42, yy, moss[0])
    hline(img, 5, 7, 22, moss[0])
    hline(img, 40, 42, 22, moss[0])

    # Steel corner caps on top of the open chest
    for cx0, is_left in ((6, True), (38, False)):
        fill_rect(img, cx0, 1, cx0 + 3, 3, steel[0])
        px(img, cx0 + 1, 2, steel[5] if is_left else steel[4])
        px(img, cx0 + 2, 2, steel[4] if is_left else steel[3])
        px(img, cx0 + 1, 3, steel[3])
        px(img, cx0 + 2, 3, steel[2])

    # 2. Exposed open interior & WIDE OCHRE SHELF behind the tabletop (x=9..38, y=4..13)
    # Recessed back wall above the ochre shelf (y=4..6)
    hline(img, 9, 38, 4, yellow[0])
    for yy in (5, 6):
        for xx in range(9, 39):
            if xx in (16, 24, 31):
                px(img, xx, yy, yellow[0])
            elif xx < 20:
                px(img, xx, yy, yellow[2] if yy == 6 else yellow[1])
            elif xx < 31:
                px(img, xx, yy, yellow[1])
            else:
                px(img, xx, yy, floorwood[1])

    # Wide ochre shelf (3/4 top horizontal surface at y=7..9, front lip at y=10)
    hline(img, 9, 27, 7, yellow[4])
    hline(img, 28, 38, 7, yellow[3])
    hline(img, 9, 22, 8, yellow[5])
    hline(img, 23, 33, 8, yellow[4])
    hline(img, 34, 38, 8, yellow[3])
    hline(img, 9, 18, 9, yellow[5])
    hline(img, 19, 31, 9, yellow[4])
    hline(img, 32, 38, 9, yellow[3])
    # Subtle wood grain texture along the wide ochre shelf
    px(img, 13, 8, yellow[4])
    px(img, 14, 8, yellow[4])
    px(img, 26, 8, yellow[5])
    px(img, 20, 7, yellow[3])
    # Shelf front thickness edge (y=10)
    hline(img, 9, 24, 10, yellow[2])
    hline(img, 25, 34, 10, floorwood[2])
    hline(img, 35, 38, 10, yellow[1])

    # Shadowed lower compartment beneath the ochre shelf (y=11..12) with cubby dividers
    hline(img, 9, 38, 11, wood[0])
    hline(img, 9, 38, 12, yellow[0])
    for dx in (18, 29):
        px(img, dx, 11, yellow[2])
        px(img, dx + 1, 11, yellow[1])
        px(img, dx, 12, yellow[3])
        px(img, dx + 1, 12, yellow[1])

    # Chest sill & fold-out hinge bar (y=13)
    hline(img, 4, 43, 13, moss[0])

    # 3. Folded-forward olive plank-lid tabletop (x=3..44, y=13..24)
    fill_rect(img, 3, 14, 44, 24, moss[0])

    # Tabletop 3/4 horizontal top plane (x=4..43, y=14..21)
    # Left & right perpendicular cleat battens framing the lid planks
    for yy in range(14, 22):
        # Left cleat (x=4..6)
        px(img, 4, yy, moss[5] if yy < 19 else moss[4])
        px(img, 5, yy, moss[4])
        px(img, 6, yy, moss[3])
        px(img, 7, yy, moss[1])  # seam
        # Right cleat (x=41..43)
        px(img, 40, yy, moss[1])  # seam
        px(img, 41, yy, moss[3])
        px(img, 42, yy, moss[3] if yy < 18 else moss[2])
        px(img, 43, yy, moss[2])

    # Three wide horizontal olive planks spanning x=8..39 across y=14..21
    # Plank 1: y=14..15
    hline(img, 8, 22, 14, moss[5])
    hline(img, 23, 34, 14, moss[4])
    hline(img, 35, 39, 14, moss[3])
    hline(img, 8, 26, 15, moss[4])
    hline(img, 27, 39, 15, moss[3])
    # Plank groove 1: y=16
    hline(img, 8, 39, 16, moss[1])
    px(img, 15, 16, moss[2])
    px(img, 31, 16, moss[2])
    vline(img, 27, 14, 15, moss[2])  # plank joint

    # Plank 2: y=17..18
    hline(img, 8, 19, 17, moss[5])
    hline(img, 20, 33, 17, moss[4])
    hline(img, 34, 39, 17, moss[3])
    hline(img, 8, 24, 18, moss[4])
    hline(img, 25, 36, 18, moss[3])
    hline(img, 37, 39, 18, moss[2])
    vline(img, 17, 17, 18, moss[2])  # plank joint
    # Plank groove 2: y=19
    hline(img, 8, 39, 19, moss[1])
    px(img, 22, 19, moss[2])

    # Plank 3 (front plank): y=20..21
    hline(img, 8, 16, 20, moss[5])
    hline(img, 17, 31, 20, moss[4])
    hline(img, 32, 39, 20, moss[3])
    # Front top bevel of tabletop (y=21)
    hline(img, 4, 21, 21, moss[5])
    hline(img, 22, 36, 21, moss[4])
    hline(img, 37, 43, 21, moss[3])

    # Front vertical edge thickness of the tabletop (y=22..23; y=24 is moss[0] outline)
    hline(img, 4, 21, 22, moss[3])
    hline(img, 22, 36, 22, moss[2])
    hline(img, 37, 43, 22, moss[1])
    hline(img, 4, 19, 23, moss[2])
    hline(img, 20, 43, 23, moss[1])

    # Two steel hinges connecting chest sill to folded-forward tabletop
    for hx in (12, 33):
        fill_rect(img, hx, 13, hx + 2, 14, steel[0])
        px(img, hx + 1, 13, steel[4])
        px(img, hx + 1, 14, steel[5] if hx < 20 else steel[3])

    # Front steel corner brackets & center chest latch plate on tabletop front edge
    for bx, is_left in ((3, True), (41, False)):
        fill_rect(img, bx, 21, bx + 3, 24, steel[0])
        px(img, bx + 1, 21, steel[5] if is_left else steel[4])
        px(img, bx + 2, 21, steel[4] if is_left else steel[3])
        px(img, bx + 1, 22, steel[4] if is_left else steel[3])
        px(img, bx + 2, 22, steel[3] if is_left else steel[2])
        px(img, bx + 1, 23, steel[2])
        px(img, bx + 2, 23, steel[1])

    # Center latch clasp (x=22..25, y=21..24)
    fill_rect(img, 22, 21, 25, 24, steel[0])
    px(img, 23, 21, steel[5])
    px(img, 24, 21, steel[4])
    px(img, 23, 22, steel[4])
    px(img, 24, 22, steel[2])
    px(img, 23, 23, steel[3])
    px(img, 24, 23, steel[2])

    # 4. Two short fold-out wooden legs supporting the front corners (y=25..29)
    # Left short leg (x=7..11, y=25..29)
    fill_rect(img, 7, 25, 11, 29, wood[0])
    hline(img, 8, 10, 25, wood[1])  # under-tabletop cast shadow
    for yy in range(26, 29):
        px(img, 8, yy, wood[5])
        px(img, 9, yy, wood[4])
        px(img, 10, yy, wood[2])

    # Right short leg (x=36..40, y=25..29)
    fill_rect(img, 36, 25, 40, 29, wood[0])
    hline(img, 37, 39, 25, wood[1])  # under-tabletop cast shadow
    for yy in range(26, 29):
        px(img, 37, yy, wood[4])
        px(img, 38, yy, wood[3])
        px(img, 39, yy, wood[1])

    return img


def draw_boulder_griddle() -> Image.Image:
    """fa-camp-boulder-griddle (32x16):
    Three thick oatcakes sit along a long flat slate balanced on two squat red
    stones, with a dark gap visible beneath the chipped front edge.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ibushi = P["ibushi"]
    brick = P["brick"]
    straw = P["straw"]
    cedar = P["cedar"]
    cream = P["cream"]
    ink = P["ink"]
    asphalt = P["asphalt"]
    pavement = P["pavement"]

    # 1. Ground contact shadows under the two squat red stones + dark gap beneath slate
    # Left stone contact shadow
    hline(img, 2, 10, 14, pavement[0])
    hline(img, 3, 9, 15, ink[0])
    px(img, 2, 15, pavement[0])
    px(img, 10, 15, pavement[0])
    # Right stone contact shadow
    hline(img, 21, 29, 14, pavement[0])
    hline(img, 22, 28, 15, ink[0])
    px(img, 21, 15, pavement[0])
    px(img, 29, 15, pavement[0])

    # Dark shadowed gap directly beneath the chipped front edge (x=10..21, y=9..13)
    fill_rect(img, 10, 9, 21, 11, ink[0])
    hline(img, 10, 21, 12, ink[0])
    px(img, 11, 12, asphalt[0])
    px(img, 20, 12, asphalt[0])
    hline(img, 11, 20, 13, pavement[0])
    hline(img, 13, 18, 13, asphalt[0])

    # 2. Two squat red stones supporting the left and right ends of the slate
    # Left squat red stone (x=1..10, y=9..14)
    left_red_rows = {
        9: (2, 10),
        10: (1, 10),
        11: (1, 10),
        12: (1, 10),
        13: (2, 10),
        14: (3, 9),
    }
    left_red = {(x, y) for y, (x0, x1) in left_red_rows.items() for x in range(x0, x1 + 1)}
    for x, y in sorted(left_red):
        is_edge = any(
            (x + dx, y + dy) not in left_red for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            px(img, x, y, brick[0])
        elif y == 10:
            # Cast shadow under slate overhang, lit on outer left shoulder
            px(img, x, y, brick[5] if x <= 3 else brick[1])
        elif y == 11:
            if x <= 4:
                px(img, x, y, brick[5])
            elif x <= 7:
                px(img, x, y, brick[4])
            else:
                px(img, x, y, brick[2])
        elif y == 12:
            if x <= 4:
                px(img, x, y, brick[4])
            elif x <= 7:
                px(img, x, y, brick[3])
            else:
                px(img, x, y, brick[2])
        else:
            px(img, x, y, brick[2] if x <= 5 else brick[1])

    # Right squat red stone (x=21..30, y=9..14)
    right_red_rows = {
        9: (21, 29),
        10: (21, 30),
        11: (21, 30),
        12: (21, 30),
        13: (21, 29),
        14: (22, 28),
    }
    right_red = {(x, y) for y, (x0, x1) in right_red_rows.items() for x in range(x0, x1 + 1)}
    for x, y in sorted(right_red):
        is_edge = any(
            (x + dx, y + dy) not in right_red for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            px(img, x, y, brick[0])
        elif y == 10:
            px(img, x, y, brick[1])
        elif y == 11:
            if x <= 24:
                px(img, x, y, brick[4])
            elif x <= 27:
                px(img, x, y, brick[3])
            else:
                px(img, x, y, brick[2])
        elif y == 12:
            if x <= 24:
                px(img, x, y, brick[3])
            elif x <= 27:
                px(img, x, y, brick[2])
            else:
                px(img, x, y, brick[1])
        else:
            px(img, x, y, brick[2] if x <= 24 else brick[1])

    # 3. Long flat slate slab balanced across the two stones (x=1..30, y=2..10)
    slate_rows = {
        2: (3, 28),
        3: (2, 29),
        4: (1, 30),
        5: (1, 30),
        6: (1, 30),
        7: (1, 30),
        8: (1, 30),
        9: (1, 30),
        10: (2, 29),
    }
    slate = {(x, y) for y, (x0, x1) in slate_rows.items() for x in range(x0, x1 + 1)}
    # Carve deliberate chips out of the bottom-front edge (y=10) so the chipped
    # front edge steps irregularly right above the dark gap
    chipped_cutouts = {(9, 10), (14, 10), (15, 10), (16, 10), (22, 10), (23, 10)}
    slate -= chipped_cutouts

    for x, y in sorted(slate):
        if (x, y) in chipped_cutouts:
            continue
        is_edge = any(
            (x + dx, y + dy) not in slate for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            px(img, x, y, ibushi[0])
        elif y <= 7:
            # 3/4 flat slate top plane
            if x <= 6 and y <= 5:
                px(img, x, y, ibushi[6])
            elif x <= 13:
                px(img, x, y, ibushi[5])
            elif x <= 22:
                px(img, x, y, ibushi[4])
            else:
                px(img, x, y, ibushi[3])
        elif y == 8:
            # Chipped front bevel edge of the slate
            if x in (8, 13, 21):
                px(img, x, y, ibushi[6])  # bright fracture glint beside chip
            elif x in (9, 15, 16, 22, 23):
                px(img, x, y, ibushi[2])  # recessed chip facet
            elif x <= 12:
                px(img, x, y, ibushi[6])
            elif x <= 21:
                px(img, x, y, ibushi[5])
            else:
                px(img, x, y, ibushi[4])
        elif y == 9:
            # Vertical slab thickness above bottom outline
            if x <= 12:
                px(img, x, y, ibushi[3])
            elif x <= 22:
                px(img, x, y, ibushi[2])
            else:
                px(img, x, y, ibushi[1])

    # Re-fill exposed chip cutouts directly over the gap with deep ink[0] dark gap
    for cx_chip, cy_chip in chipped_cutouts:
        if 10 <= cx_chip <= 21:
            px(img, cx_chip, cy_chip, ink[0])

    # Subtle slate surface flaking details on exposed top plane
    px(img, 3, 6, ibushi[6])
    px(img, 11, 5, ibushi[3])
    px(img, 20, 5, ibushi[3])
    px(img, 28, 6, ibushi[2])

    # 4. Three thick oatcakes sitting along the slate (left, middle, right)
    cakes = [
        (4, 10, 0),   # left oatcake: x=4..10
        (12, 19, 1),  # center oatcake: x=12..19
        (21, 27, 2),  # right oatcake: x=21..27
    ]
    for x0, x1, idx in cakes:
        # Contact sear shadow on the slate to the bottom-right of each oatcake
        px(img, x1 + 1, 5, ibushi[1])
        px(img, x1 + 1, 6, ibushi[1])

        # Upper outline (straw[0]) and lower toasted crust outline (cedar[0])
        hline(img, x0 + 1, x1 - 1, 1, straw[0])
        for yy in (2, 3, 4):
            px(img, x0, yy, straw[0])
            px(img, x1, yy, straw[0])
        for yy in (5, 6):
            px(img, x0, yy, cedar[0])
            px(img, x1, yy, cedar[0])
        hline(img, x0 + 1, x1 - 1, 7, cedar[0])

        # 3/4 top baked oat plane (y=2..4)
        mid_x = (x0 + x1) // 2
        for yy in (2, 3, 4):
            for xx in range(x0 + 1, x1):
                if yy == 2 and xx <= mid_x and idx < 2:
                    col = cream[5]
                elif xx <= mid_x and yy <= 3:
                    col = straw[5]
                elif xx < x1 - 1:
                    col = straw[4]
                else:
                    col = straw[3]
                px(img, xx, yy, col)

        # Coarse oat speckles on top surface
        px(img, mid_x, 3, cedar[3])
        px(img, x0 + 2, 4, straw[2] if idx == 2 else cedar[4])
        if x1 - x0 >= 7:
            px(img, x1 - 2, 3, straw[2])

        # Thick toasted vertical front edge of each oatcake (y=5..6)
        for yy in (5, 6):
            for xx in range(x0 + 1, x1):
                if xx == x0 + 1 and yy == 5 and idx < 2:
                    col = cedar[5]
                elif xx <= mid_x:
                    col = cedar[4] if idx < 2 else cedar[3]
                elif xx < x1 - 1:
                    col = cedar[3]
                else:
                    col = cedar[2]
                px(img, xx, yy, col)

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    random.seed(42)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-camp-wooden-canteen", (32, 32), draw_wooden_canteen()),
        ("fa-camp-pack-table", (48, 32), draw_pack_table()),
        ("fa-camp-boulder-griddle", (32, 16), draw_boulder_griddle()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()