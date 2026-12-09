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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


R = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGBS = {(c[0], c[1], c[2]) for cols in R.values() for c in cols}


def put(px, x, y, col):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = col


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_field_cooler():
    rng = random.Random(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    wood = R["wood"]
    cedar = R["cedar"]
    straw = R["straw"]
    earth = R["earth"]
    glass = R["glass"]
    cwhite = R["coolwhite"]
    tile = R["tile"]
    blue = R["blue"]
    steel = R["steel"]
    cream = R["cream"]
    ink = R["ink"]

    # Soft opaque contact shadow under chest and right overhang
    draw.rectangle([5, 29, 27, 29], fill=ink[0])
    draw.rectangle([7, 30, 25, 30], fill=ink[1])
    put(px, 4, 29, ink[1])
    put(px, 28, 29, ink[1])
    put(px, 28, 28, ink[0])
    put(px, 29, 28, ink[1])

    # Propped-open wooden lid at the back (y=2..10, x=4..27)
    draw.rectangle([5, 2, 26, 2], fill=wood[0])
    for x in range(5, 27):
        if x < 15:
            put(px, x, 3, cedar[6])
        elif x < 22:
            put(px, x, 3, cedar[5])
        else:
            put(px, x, 3, cedar[4])
    put(px, 4, 3, wood[0])
    put(px, 27, 3, wood[0])

    # Lid outer vertical outlines and pine underside frame
    for y in range(4, 11):
        put(px, 4, y, wood[0])
        put(px, 27, y, wood[0])
        put(px, 5, y, cedar[5] if y < 9 else cedar[4])
        put(px, 6, y, cedar[4] if y < 9 else cedar[3])
        put(px, 25, y, cedar[3])
        put(px, 26, y, cedar[2])

    for x in range(5, 27):
        put(px, x, 4, cedar[4] if x < 17 else cedar[3])
        put(px, x, 10, cedar[3] if x < 16 else wood[4])

    # Recessed cork-lined panel inside lid (y=5..9, x=7..24)
    cork_shades = [straw[2], straw[3], earth[2], earth[3], cedar[4]]
    for y in range(5, 10):
        for x in range(7, 25):
            if y == 5:
                put(px, x, y, earth[0])
            elif x == 7:
                put(px, x, y, earth[1])
            elif y == 9 and x > 8:
                put(px, x, y, straw[3] if (x % 2 == 0) else cedar[4])
            else:
                idx = (x * 3 + y * 5 + rng.randint(0, 2)) % len(cork_shades)
                put(px, x, y, cork_shades[idx])

    # Hinge line at y=11
    put(px, 4, 11, wood[0])
    put(px, 27, 11, wood[0])
    for x in range(5, 27):
        put(px, x, 11, wood[1] if x > 15 else wood[2])
    # Two small dark iron hinge plates
    for hx in (8, 9, 22, 23):
        put(px, hx, 10, steel[1])
        put(px, hx, 11, steel[3] if hx in (8, 22) else steel[2])

    # Open chest top plane rim & cork liner (y=12..19, x=4..27)
    for y in range(12, 19):
        put(px, 4, y, wood[0])
        put(px, 5, y, cedar[6] if y < 17 else cedar[5])
        put(px, 6, y, straw[3])
        put(px, 25, y, earth[1])
        put(px, 26, y, cedar[4] if y < 17 else cedar[3])
        put(px, 27, y, wood[0])

    for x in range(6, 26):
        put(px, x, 18, straw[4] if x < 16 else earth[3])
    put(px, 4, 19, wood[0])
    put(px, 27, 19, wood[0])
    for x in range(5, 27):
        if x < 15:
            put(px, x, 19, cedar[6])
        elif x < 22:
            put(px, x, 19, cedar[5])
        else:
            put(px, x, 19, cedar[4])

    # Packed pale-blue ice chunks inside chest (y=12..18, x=7..24)
    draw.rectangle([7, 12, 24, 17], fill=glass[2])
    draw.rectangle([7, 12, 24, 12], fill=glass[1])

    ice_chunks = [
        (7, 12, 3, 2),
        (10, 12, 3, 2),
        (13, 12, 3, 2),
        (17, 12, 3, 2),
        (21, 12, 3, 2),
        (7, 14, 3, 3),
        (22, 14, 2, 3),
        (7, 16, 2, 2),
        (11, 16, 3, 2),
        (15, 16, 3, 2),
        (19, 16, 3, 2),
        (22, 16, 2, 2),
    ]
    for cx, cy, cw, ch in ice_chunks:
        for dy in range(ch):
            for dx in range(cw):
                px_x, px_y = cx + dx, cy + dy
                if dx == 0 and dy == 0:
                    col = cwhite[5]
                elif dx == 0 or dy == 0:
                    col = glass[6]
                elif dx == cw - 1 and dy == ch - 1:
                    col = glass[3]
                else:
                    col = glass[5] if (dx + dy) % 2 == 0 else glass[4]
                put(px, px_x, px_y, col)

    # Fresh fish nestled diagonally across the ice (x=9..22, y=12..16)
    fish_pixels = [
        # Shadow crevices around fish
        (9, 16, glass[1]), (10, 17, glass[2]), (11, 17, glass[2]), (12, 17, glass[2]),
        (16, 16, glass[2]), (19, 16, glass[2]), (20, 16, glass[2]),
        # Snout & head
        (9, 15, tile[2]),
        (10, 14, tile[2]), (10, 15, ink[0]), (10, 16, tile[5]),
        (11, 14, tile[1]), (11, 15, tile[5]), (11, 16, cwhite[4]),
        # Gill & upper/mid torso
        (12, 13, tile[1]), (12, 14, tile[2]), (12, 15, tile[3]), (12, 16, cwhite[4]),
        (13, 13, tile[1]), (13, 14, blue[3]), (13, 15, cwhite[5]), (13, 16, cwhite[4]),
        (14, 12, tile[2]), (14, 13, tile[1]), (14, 14, blue[4]), (14, 15, cwhite[5]), (14, 16, tile[5]),
        (15, 12, tile[3]), (15, 13, tile[1]), (15, 14, blue[4]), (15, 15, cwhite[4]),
        (16, 13, tile[1]), (16, 14, tile[4]), (16, 15, cwhite[4]),
        (17, 13, tile[2]), (17, 14, blue[4]), (17, 15, tile[5]),
        (18, 13, tile[2]), (18, 14, tile[4]), (18, 15, tile[3]),
        # Tail peduncle & forked tail fin
        (19, 13, tile[2]), (19, 14, tile[3]),
        (20, 13, tile[3]), (20, 14, tile[2]), (20, 15, tile[3]),
        (21, 12, tile[5]), (21, 13, tile[4]), (21, 15, tile[3]), (21, 16, tile[2]),
        (22, 12, tile[4]), (22, 15, tile[2]),
    ]
    for fx, fy, fcol in fish_pixels:
        put(px, fx, fy, fcol)

    # Overlapping pale ice shards partially tucking the fish into the ice
    put(px, 14, 16, cwhite[5])
    put(px, 15, 16, glass[6])
    put(px, 15, 17, glass[5])
    put(px, 17, 16, cwhite[5])
    put(px, 18, 16, glass[6])
    put(px, 8, 16, cwhite[5])
    put(px, 8, 17, glass[5])

    # Iron prop stay rod on right holding the lid open
    prop_pixels = [
        (24, 7, steel[5]),
        (24, 8, steel[3]),
        (24, 9, steel[1]),
        (25, 9, steel[4]),
        (25, 10, steel[3]),
        (25, 11, steel[2]),
        (25, 12, steel[5]),
    ]
    for rx, ry, rcol in prop_pixels:
        put(px, rx, ry, rcol)

    # Solid pine front face (y=20..28, x=4..27) - NO windows, NO centered lock
    for y in range(20, 29):
        put(px, 4, y, wood[0])
        put(px, 27, y, wood[0])
    draw.rectangle([4, 28, 27, 28], fill=wood[0])

    # Under-rim shadow at y=20
    for x in range(5, 27):
        put(px, x, 20, wood[2] if x < 17 else wood[1])

    # Horizontal pine planks (y=21..27)
    for y in range(21, 28):
        for x in range(7, 25):
            if y in (23, 26):
                col = wood[2] if x < 16 else wood[1]
            elif y in (21, 24):
                if x < 13:
                    col = cedar[4]
                elif x < 20:
                    col = cedar[3]
                else:
                    col = cedar[2]
            elif y in (22, 25):
                if x < 13:
                    col = cedar[3]
                elif x < 20:
                    col = cedar[2]
                else:
                    col = wood[4]
            else:  # y == 27 base board
                col = cedar[2] if x < 14 else (wood[3] if x < 21 else wood[2])
            put(px, x, y, col)

    # Subtle asymmetric wood grain streaks on planks
    grain_accents = [
        (9, 21, cedar[5]), (10, 21, cedar[5]), (15, 22, wood[4]), (16, 22, wood[4]),
        (21, 22, wood[3]), (8, 24, cedar[5]), (13, 25, wood[4]), (14, 25, wood[4]),
        (19, 24, cedar[2]), (22, 25, wood[3]), (11, 27, wood[4]), (18, 27, wood[2]),
    ]
    for gx, gy, gcol in grain_accents:
        put(px, gx, gy, gcol)

    # Vertical corner stiles (x=5..6 and x=25..26) with small corner iron brackets
    for y in range(21, 28):
        put(px, 5, y, cedar[4] if y < 26 else cedar[3])
        put(px, 6, y, cedar[3] if y < 26 else cedar[2])
        put(px, 25, y, cedar[2] if y < 26 else wood[3])
        put(px, 26, y, wood[3] if y < 26 else wood[2])

    for by in (20, 21, 26, 27):
        put(px, 5, by, steel[3] if by in (20, 26) else steel[2])
        put(px, 6, by, steel[2] if by in (20, 26) else steel[1])
        put(px, 25, by, steel[2] if by in (20, 26) else steel[1])
        put(px, 26, by, steel[1])

    # Braided rope handles on left (x=1..3) and right (x=28..30) sides
    left_rope = [
        (3, 18, wood[0]),
        (2, 19, straw[0]), (3, 19, straw[4]),
        (1, 20, straw[0]), (2, 20, cream[4]), (3, 20, straw[2]),
        (1, 21, straw[0]), (2, 21, straw[4]), (3, 21, wood[1]),
        (1, 22, straw[0]), (2, 22, straw[3]), (3, 22, straw[1]),
        (1, 23, straw[0]), (2, 23, straw[2]), (3, 23, straw[0]),
        (2, 24, straw[0]), (3, 24, wood[0]),
    ]
    for rx, ry, rcol in left_rope:
        put(px, rx, ry, rcol)

    right_rope = [
        (28, 18, wood[0]),
        (28, 19, straw[3]), (29, 19, straw[0]),
        (28, 20, straw[1]), (29, 20, straw[3]), (30, 20, straw[0]),
        (28, 21, wood[1]), (29, 21, straw[2]), (30, 21, straw[0]),
        (28, 22, straw[1]), (29, 22, straw[2]), (30, 22, straw[0]),
        (28, 23, straw[0]), (29, 23, straw[1]), (30, 23, straw[0]),
        (28, 24, wood[0]), (29, 24, straw[0]),
    ]
    for rx, ry, rcol in right_rope:
        put(px, rx, ry, rcol)

    return img


def draw_stone_cobble(px, x0, y0, x1, y1, ramp, ember_dir=None):
    brick = R["brick"]
    orange = R["orange"]
    cx = (x0 + x1) / 2.0
    cy = (y0 + y1) / 2.0
    rx = (x1 - x0 + 1) / 2.0
    ry = (y1 - y0 + 1) / 2.0

    inside = set()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if nx * nx + ny * ny <= 1.12:
                inside.add((x, y))

    for (x, y) in inside:
        nx = (x - cx) / rx
        ny = (y - cy) / ry
        neighbors = [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
        is_edge = any(nb not in inside for nb in neighbors)

        if is_edge:
            if ember_dir == "top" and y <= cy - 0.3 * ry:
                col = brick[1]
            elif ember_dir == "right" and x >= cx + 0.3 * rx:
                col = brick[1]
            elif ember_dir == "left" and x <= cx - 0.3 * rx:
                col = brick[1]
            elif ember_dir == "sides" and abs(nx) >= 0.45 and y < cy + 0.3 * ry:
                col = brick[1]
            elif nx + ny < -0.35:
                col = ramp[1]
            else:
                col = ramp[0]
        else:
            # Check inner warm firelight bounce next to ember edges
            fire_rim = False
            if ember_dir == "top" and (x, y - 1) in inside and (x, y - 2) not in inside:
                fire_rim = True
            elif ember_dir == "right" and (x + 1, y) in inside and (x + 2, y) not in inside:
                fire_rim = True
            elif ember_dir == "left" and (x - 1, y) in inside and (x - 2, y) not in inside:
                fire_rim = True
            elif ember_dir == "sides" and y < cy + 0.2 * ry and (
                ((x - 1, y) in inside and (x - 2, y) not in inside)
                or ((x + 1, y) in inside and (x + 2, y) not in inside)
            ):
                fire_rim = True

            if fire_rim:
                col = orange[2] if (x + y) % 2 == 0 else brick[4]
            else:
                light = -0.65 * nx - 0.75 * ny
                if light > 0.42:
                    col = ramp[5]
                elif light > 0.08:
                    col = ramp[4]
                elif light > -0.28:
                    col = ramp[3]
                else:
                    col = ramp[2]
        put(px, x, y, col)


def draw_flatbread(px, x0, y0, x1, y1, blisters):
    cream = R["cream"]
    cha = R["cha"]
    straw = R["straw"]
    fwood = R["floorwood"]
    kuro = R["kuro"]

    cx = (x0 + x1) / 2.0
    cy = (y0 + y1) / 2.0
    rx = (x1 - x0 + 1) / 2.0
    ry = (y1 - y0 + 1) / 2.0

    inside = set()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if nx * nx + ny * ny <= 1.08:
                inside.add((x, y))

    # 1px cast shadow on dark griddle iron (bottom-right)
    for (x, y) in inside:
        if (x + 1, y + 1) not in inside:
            put(px, x + 1, y + 1, kuro[0])

    for (x, y) in inside:
        nx = (x - cx) / rx
        ny = (y - cy) / ry
        is_edge = any(nb not in inside for nb in [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)])
        if is_edge:
            if nx + ny > 0.35:
                col = cha[2]
            elif nx + ny > -0.15:
                col = cha[3]
            else:
                col = cream[3] if nx < 0 else straw[2]
        else:
            light = -0.6 * nx - 0.7 * ny
            if light > 0.25:
                col = cream[6]
            elif light > -0.1:
                col = cream[5]
            else:
                col = cream[4]
        put(px, x, y, col)

    for bx, by, shade_idx in blisters:
        if (bx, by) in inside:
            put(px, bx, by, cha[2] if shade_idx == 0 else fwood[2])


def draw_griddle_stones():
    rng = random.Random(202)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    ink = R["ink"]
    pave = R["pavement"]
    conc = R["concrete"]
    stone = R["stone"]
    kuro = R["kuro"]
    steel = R["steel"]
    brick = R["brick"]
    red = R["red"]
    orange = R["orange"]
    yellow = R["yellow"]

    # Ground contact shadow under stone ring
    for y in range(23, 31):
        for x in range(2, 30):
            nx = (x - 15.5) / 13.8
            ny = (y - 24.5) / 5.5
            d2 = nx * nx + ny * ny
            if d2 <= 0.82:
                put(px, x, y, ink[0])
            elif d2 <= 1.0:
                put(px, x, y, pave[0])

    # Back and side grey stones forming the upper half of the ring
    draw_stone_cobble(px, 6, 2, 13, 7, pave)
    draw_stone_cobble(px, 13, 2, 19, 6, conc)
    draw_stone_cobble(px, 19, 2, 25, 7, pave)
    draw_stone_cobble(px, 2, 7, 8, 13, stone)
    draw_stone_cobble(px, 23, 7, 29, 13, conc)
    draw_stone_cobble(px, 1, 13, 7, 20, pave, ember_dir="right")
    draw_stone_cobble(px, 24, 13, 30, 20, stone, ember_dir="left")

    # Bed of glowing embers inside the stone ring (x=5..26, y=13..25)
    draw.rectangle([6, 17, 25, 25], fill=kuro[1])
    ember_shades = [brick[1], red[1], red[2], red[3], orange[2], orange[3], orange[4], yellow[4]]
    for y in range(17, 25):
        for x in range(6, 26):
            idx = (x * 7 + y * 11 + rng.randint(0, 3)) % len(ember_shades)
            put(px, x, y, ember_shades[idx])

    # Bright white-hot / yellow-hot coal nuggets in asymmetric pockets
    hot_coals = [
        (10, 19, orange[4]), (11, 19, yellow[5]), (12, 19, orange[4]), (13, 20, yellow[4]),
        (9, 20, red[3]), (10, 20, orange[3]), (11, 20, orange[4]), (12, 21, red[3]),
        (14, 19, red[2]), (13, 19, orange[3]), (10, 21, brick[1]),
        (22, 19, orange[4]), (23, 19, yellow[5]), (24, 19, orange[3]),
        (22, 20, red[3]), (23, 20, orange[4]), (25, 19, red[2]),
        # Side crevice ember peeks
        (5, 13, red[2]), (6, 13, orange[3]), (5, 14, orange[4]),
        (26, 13, red[2]), (25, 13, orange[3]), (26, 14, orange[2]),
    ]
    for ex, ey, ecol in hot_coals:
        put(px, ex, ey, ecol)

    # Flat iron griddle resting on top of the stone ring (x=5..26, y=5..18)
    # Forged side ear-handles (x=3..5 and x=26..28, y=10..12)
    draw.rectangle([3, 10, 5, 12], fill=kuro[0])
    put(px, 4, 11, steel[3])
    put(px, 5, 11, steel[4])
    draw.rectangle([26, 10, 28, 12], fill=kuro[0])
    put(px, 26, 11, steel[2])
    put(px, 27, 11, kuro[4])

    # Griddle top plane body with clipped 1px corners
    for y in range(5, 17):
        for x in range(5, 27):
            if (x in (5, 26)) and (y in (5, 16)):
                continue
            if y == 5 or y == 16 or x == 5 or x == 26:
                if (x in (6, 25) and y in (5, 16)) or (x in (5, 26) and y in (6, 15)):
                    put(px, x, y, kuro[0])
                else:
                    put(px, x, y, kuro[0])
            elif y == 6:
                put(px, x, y, steel[4] if x < 15 else steel[3])
            elif x == 6:
                put(px, x, y, steel[4] if y < 11 else steel[3])
            elif y == 15:
                put(px, x, y, steel[2] if x < 16 else kuro[4])
            elif x == 25:
                put(px, x, y, kuro[4])
            else:
                # Seasoned dark iron cooking surface (x=7..24, y=7..14)
                sheen = (x - 7) + (y - 7) * 1.4
                if 3.0 <= sheen <= 8.5:
                    col = kuro[3]
                elif (x * 5 + y * 3) % 7 == 0:
                    col = kuro[1]
                else:
                    col = kuro[2]
                put(px, x, y, col)

    # Restore crisp 1px outer outline at clipped corners
    put(px, 6, 6, steel[5])
    put(px, 7, 6, steel[5])
    put(px, 6, 7, steel[5])

    # Front thickness edge of the heavy iron slab (y=17..18)
    put(px, 5, 17, kuro[0])
    put(px, 26, 17, kuro[0])
    for x in range(6, 26):
        if 9 <= x <= 13 or 22 <= x <= 24:
            # Subtle warm under-glow reflection from embers right below
            put(px, x, 17, brick[2] if x % 2 == 0 else kuro[3])
        elif x < 14:
            put(px, x, 17, steel[2])
        elif x < 20:
            put(px, x, 17, kuro[3])
        else:
            put(px, x, 17, kuro[2])
        put(px, x, 18, kuro[0])

    # Three flatbreads placed unevenly on top of the iron griddle
    # 1: Upper-left (6x4 oval)
    draw_flatbread(px, 8, 7, 13, 10, [(10, 8, 0), (12, 9, 1)])
    # 2: Mid-right (7x4 oval)
    draw_flatbread(px, 17, 8, 23, 11, [(19, 9, 0), (21, 10, 1), (20, 9, 1)])
    # 3: Lower-center-left (6x4 oval)
    draw_flatbread(px, 11, 11, 16, 14, [(13, 13, 0), (15, 12, 1)])

    # Front arc of grey stones cupping the embers and supporting the griddle
    draw_stone_cobble(px, 3, 18, 9, 26, conc, ember_dir="right")
    draw_stone_cobble(px, 8, 21, 15, 28, pave, ember_dir="top")
    draw_stone_cobble(px, 15, 18, 22, 28, stone, ember_dir="sides")
    draw_stone_cobble(px, 21, 21, 28, 27, pave, ember_dir="top")

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-field-cooler": (draw_field_cooler(), (32, 32)),
        "fa-griddle-stones": (draw_griddle_stones(), (32, 32)),
    }

    for sprite_id, (img, size) in sprites.items():
        validate_sprite(img, size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()