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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


ALLOWED_RGB = set()
for _shades in PALETTE.values():
    for _hex in _shades:
        ALLOWED_RGB.add(hex_to_rgb(_hex))


def col(ramp, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


def put(px, w, h, x, y, rgba):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = rgba


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    px = img.load()
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_split_birch_fork():
    w, h = 48, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    # 1. Ground contact shadows (opaque dark ramp colors)
    draw.line([(3, 13), (21, 13)], fill=col("ink", 0))
    put(px, w, h, 2, 12, col("pavement", 0))
    put(px, w, h, 3, 13, col("pavement", 0))
    draw.line([(19, 15), (43, 15)], fill=col("ink", 0))
    put(px, w, h, 18, 14, col("pavement", 0))
    put(px, w, h, 44, 14, col("pavement", 0))
    draw.line([(30, 7), (34, 7)], fill=col("pavement", 0))
    draw.line([(36, 6), (42, 6)], fill=col("pavement", 0))

    # 2. Main birch trunk (stem of the Y: x = 4..21, y = 5..12)
    for x in range(4, 22):
        yt = 4 if x >= 20 else 5
        yb = 13 if x >= 19 else 12
        put(px, w, h, x, yt, col("white", 0))
        put(px, w, h, x, yt + 1, col("white", 6))
        put(px, w, h, x, yt + 2, col("white", 5))
        put(px, w, h, x, yt + 3, col("white", 4))
        for y in range(yt + 4, yb - 2):
            put(px, w, h, x, y, col("white", 3))
        put(px, w, h, x, yb - 2, col("white", 2))
        put(px, w, h, x, yb - 1, col("white", 1))
        put(px, w, h, x, yb, col("ibushi", 0))

    # Left butt 3/4 honey wood cross-section (x = 1..4)
    for y in range(7, 11):
        put(px, w, h, 1, y, col("floorwood", 1))
    put(px, w, h, 2, 6, col("floorwood", 1))
    put(px, w, h, 2, 7, col("cha", 7))
    put(px, w, h, 2, 8, col("floorwood", 5))
    put(px, w, h, 2, 9, col("floorwood", 3))
    put(px, w, h, 2, 10, col("floorwood", 4))
    put(px, w, h, 2, 11, col("floorwood", 0))

    put(px, w, h, 3, 5, col("white", 0))
    put(px, w, h, 3, 6, col("cha", 7))
    put(px, w, h, 3, 7, col("yellow", 4))
    put(px, w, h, 3, 8, col("floorwood", 5))
    put(px, w, h, 3, 9, col("floorwood", 4))
    put(px, w, h, 3, 10, col("floorwood", 3))
    put(px, w, h, 3, 11, col("floorwood", 1))
    put(px, w, h, 3, 12, col("ibushi", 0))

    put(px, w, h, 4, 7, col("floorwood", 1))
    put(px, w, h, 4, 8, col("white", 5))
    put(px, w, h, 4, 9, col("floorwood", 1))

    # Tiny papery peeling bark curl on upper trunk
    put(px, w, h, 10, 4, col("white", 0))
    put(px, w, h, 11, 4, col("white", 0))
    put(px, w, h, 11, 5, col("white", 6))
    put(px, w, h, 12, 5, col("ibushi", 1))

    # 3. Upper intact white birch arm (x = 21..44, angling up-right)
    for x in range(21, 44):
        if x <= 24:
            yt, yb = 3, 8
        elif x <= 29:
            yt, yb = 2, 7
        elif x <= 35:
            yt, yb = 2, 6
        else:
            yt, yb = 1, 5

        put(px, w, h, x, yt, col("white", 0))
        put(px, w, h, x, yt + 1, col("white", 6))
        if yb - yt >= 5:
            put(px, w, h, x, yt + 2, col("white", 5))
            put(px, w, h, x, yt + 3, col("white", 3))
            put(px, w, h, x, yb - 1, col("white", 1))
        else:
            put(px, w, h, x, yt + 2, col("white", 4))
            put(px, w, h, x, yb - 1, col("white", 2))
        put(px, w, h, x, yb, col("ibushi", 0))

    # Upper arm honey wood end-grain oval at tip (x = 43..44)
    put(px, w, h, 43, 1, col("floorwood", 1))
    put(px, w, h, 43, 2, col("cha", 7))
    put(px, w, h, 43, 3, col("floorwood", 5))
    put(px, w, h, 43, 4, col("floorwood", 3))
    put(px, w, h, 43, 5, col("floorwood", 0))
    put(px, w, h, 44, 2, col("floorwood", 1))
    put(px, w, h, 44, 3, col("floorwood", 4))
    put(px, w, h, 44, 4, col("floorwood", 0))

    # 4. Lower lengthwise-split arm (x = 18..46) showing broad honey wood face against flecked bark
    # Split notch cliff at crotch (x = 17..19)
    put(px, w, h, 17, 9, col("floorwood", 0))
    put(px, w, h, 17, 10, col("floorwood", 1))
    put(px, w, h, 18, 8, col("floorwood", 0))
    put(px, w, h, 18, 9, col("yellow", 5))
    put(px, w, h, 18, 10, col("floorwood", 3))
    put(px, w, h, 18, 11, col("yellow", 4))
    put(px, w, h, 18, 12, col("white", 4))
    put(px, w, h, 18, 13, col("ibushi", 0))

    for x in range(19, 42):
        yt = 8 if x <= 27 else 9
        yb = 14

        # Back bark/wood rim bordering the Y-cleft
        back_col = col("ibushi", 1) if x in (22, 23, 31, 37) else col("floorwood", 1)
        put(px, w, h, x, yt, back_col)

        # Broad flat honey wood top plane (3 rows thick on left, 2.5-3 rows thick along arm)
        if yt == 8:
            top_honey = col("yellow", 5) if x in (19, 20, 21, 24, 25) else col("yellow", 4)
            mid_honey = col("floorwood", 4) if x in (21, 22, 26, 27) else col("cha", 7)
            low_honey = col("floorwood", 3) if x in (23, 24) else col("floorwood", 5)
            put(px, w, h, x, 9, top_honey)
            put(px, w, h, x, 10, mid_honey)
            put(px, w, h, x, 11, low_honey)
            # Front white birch bark cheek below the split plane
            put(px, w, h, x, 12, col("white", 5) if x % 4 != 0 else col("white", 4))
            put(px, w, h, x, 13, col("white", 2))
        else:
            top_honey = col("yellow", 5) if x in (30, 31, 32, 38) else col("yellow", 4)
            mid_honey = col("floorwood", 3) if x in (31, 32, 37, 38) else (
                col("floorwood", 4) if x in (29, 30, 36, 39) else col("floorwood", 5)
            )
            put(px, w, h, x, 10, top_honey)
            put(px, w, h, x, 11, mid_honey)
            # Ragged natural boundary where honey split face meets white birch bark rind
            if x in (29, 30, 34, 35, 39, 40):
                put(px, w, h, x, 12, col("white", 5))
            else:
                put(px, w, h, x, 12, col("cha", 7))
            put(px, w, h, x, 13, col("white", 3) if x % 2 == 0 else col("white", 1))

        put(px, w, h, x, yb, col("ibushi", 0))

    # Tapered jagged split honey tip (x = 42..46)
    for x in (42, 43):
        put(px, w, h, x, 10, col("floorwood", 1))
        put(px, w, h, x, 11, col("yellow", 4))
        put(px, w, h, x, 12, col("floorwood", 5))
        put(px, w, h, x, 13, col("white", 2) if x == 42 else col("ibushi", 0))
        put(px, w, h, x, 14, col("ibushi", 0) if x == 42 else col("pavement", 0))

    put(px, w, h, 44, 10, col("floorwood", 1))
    put(px, w, h, 44, 11, col("cha", 7))
    put(px, w, h, 44, 12, col("floorwood", 4))
    put(px, w, h, 44, 13, col("floorwood", 0))

    put(px, w, h, 45, 11, col("floorwood", 1))
    put(px, w, h, 45, 12, col("floorwood", 5))
    put(px, w, h, 45, 13, col("floorwood", 0))

    put(px, w, h, 46, 11, col("floorwood", 4))
    put(px, w, h, 46, 12, col("floorwood", 0))

    # 5. Crisp black birch lenticels / flecks & crotch bark collar
    flecks_dark = [
        (6, 7), (7, 7),
        (5, 10), (6, 10),
        (9, 9), (10, 9),
        (13, 6), (14, 6),
        (14, 10), (15, 10),
        (17, 7), (18, 7),
        # Crotch bark crease
        (20, 6), (21, 6), (21, 7), (22, 7), (23, 7), (24, 7),
        # Upper birch arm flecks
        (24, 5), (25, 5),
        (28, 4), (29, 4),
        (32, 3), (33, 3),
        (35, 5), (36, 5),
        (38, 2), (39, 2),
        (41, 4),
        # Lower split arm bark flecks right against the honey face
        (21, 12), (22, 12),
        (25, 13), (26, 13),
        (30, 12), (31, 13),
        (35, 12), (36, 13),
        (40, 13),
    ]
    flecks_mid = [
        (8, 7), (11, 9), (12, 8), (16, 10), (26, 5), (30, 4), (34, 3), (23, 12), (34, 13)
    ]
    for fx, fy in flecks_dark:
        put(px, w, h, fx, fy, col("ibushi", 0))
    for fx, fy in flecks_mid:
        put(px, w, h, fx, fy, col("ibushi", 2))

    return img


def draw_bracken_cartwheel_stone():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    cx, cy = 15.5, 11.2
    rx, ry = 13.5, 6.8

    # 1. Small earth/cobble wedge & deep recessed shadow under the tilted-up rear flanks
    for x in range(3, 29):
        dx = (x - cx) / rx
        if abs(dx) > 1.0:
            continue
        dy = ry * math.sqrt(max(0.0, 1.0 - dx * dx))
        yt_front = int(round(cy + dy))
        thick = int(round(4.5 + 1.5 * math.sqrt(max(0.0, 1.0 - dx * dx))))
        yb = yt_front + thick

        # Ground contact shadow beneath front & under-tilt recess at rear sides
        put(px, w, h, x, yb + 1, col("ink", 0) if 6 <= x <= 25 else col("pavement", 0))
        if 8 <= x <= 23:
            put(px, w, h, x, yb + 2, col("pavement", 0))

    # Small wedged earth/pebble prop visible under lifted upper-left/right rear edge
    for sx, sy, sc in [
        (4, 18, col("soil", 0)), (5, 18, col("soil", 2)), (6, 19, col("soil", 1)),
        (25, 19, col("soil", 0)), (26, 18, col("soil", 1)), (27, 18, col("soil", 0)),
    ]:
        put(px, w, h, sx, sy, sc)

    # 2. Cartwheel stone vertical hewn front/side thickness & tilted circular top plane
    top_bounds = {}
    for x in range(2, 30):
        dx = (x - cx) / rx
        if abs(dx) > 1.0:
            continue
        sq = math.sqrt(max(0.0, 1.0 - dx * dx))
        dy = ry * sq
        yt_back = int(round(cy - dy))
        yt_front = int(round(cy + dy))
        thick = int(round(4.5 + 1.5 * sq))
        yb = yt_front + thick
        top_bounds[x] = (yt_back, yt_front, yb)

        # Hewn stone front/side face (yt_front + 1 .. yb)
        for y in range(yt_front + 1, yb + 1):
            if y == yb or x in (2, 29):
                c_face = col("concrete", 0) if x < 10 and y < yb else col("pavement", 0)
            else:
                is_seam = x in (7, 12, 20, 25) and y > yt_front + 1
                if x < 10:
                    c_face = col("concrete", 1) if is_seam else (
                        col("concrete", 3) if y <= yt_front + 2 else col("concrete", 2)
                    )
                elif x <= 20:
                    c_face = col("concrete", 0) if is_seam else (
                        col("concrete", 2) if y <= yt_front + 2 else col("concrete", 1)
                    )
                else:
                    c_face = col("pavement", 0) if is_seam else (
                        col("concrete", 1) if y <= yt_front + 2 else col("concrete", 0)
                    )
            put(px, w, h, x, y, c_face)

        # Tilted-up top plane (yt_back .. yt_front)
        for y in range(yt_back, yt_front + 1):
            if y == yt_back or x in (2, 29):
                c_top = col("concrete", 0) if x <= 19 else col("pavement", 0)
            elif y == yt_front:
                # Near rim bevel catching top-left light
                c_top = col("concrete", 5) if x <= 14 else (
                    col("concrete", 3) if x <= 22 else col("concrete", 2)
                )
            else:
                light = -0.55 * dx - 0.65 * ((y - cy) / ry)
                if light > 0.36:
                    c_top = col("concrete", 5)
                elif light > -0.14:
                    c_top = col("concrete", 4)
                else:
                    c_top = col("concrete", 3)
            put(px, w, h, x, y, c_top)

        # Sunlit upper-left rear rim glint
        if 7 <= x <= 15 and yt_back + 1 < yt_front:
            put(px, w, h, x, yt_back + 1, col("concrete", 6))

    # 3. Radial wheel-spoke chisel grooves, weathered rim chips & raised central hub collar
    grooves = [
        # Horizontal wheel spokes
        (5, 11, 3), (6, 11, 3), (7, 11, 3), (8, 11, 3), (9, 11, 3),
        (22, 11, 2), (23, 11, 2), (24, 11, 2), (25, 11, 2), (26, 11, 2),
        # Diagonal spokes
        (8, 7, 4), (9, 8, 3), (10, 8, 3),
        (23, 7, 2), (22, 8, 2), (21, 8, 2),
        (9, 15, 2), (10, 14, 3),
        (22, 15, 2), (21, 14, 2),
        # Raised hub ring accent around central hole
        (12, 8, 5), (13, 7, 5), (14, 7, 5), (15, 7, 5), (11, 9, 5), (11, 10, 5),
        (20, 10, 2), (20, 11, 2), (20, 12, 2),
        # Weathered surface pits & rim chips
        (6, 9, 3), (18, 6, 3), (24, 13, 2), (7, 13, 3),
    ]
    for gx, gy, gi in grooves:
        put(px, w, h, gx, gy, col("concrete", gi))

    # 4. Central axle hole (x = 12..19, y = 8..13) showing inner stone bore wall & dark void
    for x in range(13, 19):
        put(px, w, h, x, 8, col("concrete", 0))
        put(px, w, h, x, 13, col("concrete", 2) if x <= 15 else col("concrete", 1))
    for y in range(9, 13):
        put(px, w, h, 12, y, col("concrete", 0) if y <= 10 else col("pavement", 0))
        put(px, w, h, 19, y, col("pavement", 0))
    # Visible inner rear stone thickness inside the bore (y = 9..10)
    for x in range(13, 19):
        put(px, w, h, x, 9, col("concrete", 2) if x <= 15 else col("concrete", 1))
        put(px, w, h, x, 10, col("concrete", 1) if x <= 14 else col("pavement", 0))
    # Pitch-dark hole opening (y = 11..12)
    for y in (11, 12):
        for x in range(13, 19):
            put(px, w, h, x, y, col("ink", 0))

    # 5. Cast shadow of the overarching bracken frond on the stone top & front face
    stone_shadows = [
        # Under basal wings on top face
        (5, 16), (6, 16), (7, 17), (8, 17), (23, 17), (24, 17), (25, 16), (26, 16),
        # Across near rim & front vertical stone face next to/under hanging frond
        (9, 19), (10, 20), (21, 19), (22, 19), (22, 20),
        (20, 21), (21, 21), (21, 22), (19, 23), (20, 23), (18, 24), (19, 24),
        (13, 24), (14, 25), (17, 25), (18, 25),
    ]
    for sx, sy in stone_shadows:
        if px[sx, sy][3] == 255:
            put(px, w, h, sx, sy, col("concrete", 0) if sy <= 19 else col("pavement", 0))

    # 6. Broad triangular bracken fern frond emerging from central hole & hanging over near rim
    fern_overlay = [
        "...........0............",  # y=10
        "..........050...........",  # y=11 (arching stem rises inside hole; hole void visible both sides)
        "..........0410..........",  # y=12
        "....00.000464000.00.....",  # y=13
        ".000554565565443433000..",  # y=14 (broad basal pinnae flare wide)
        "05544344543533232232210.",  # y=15 (widest span: 23px)
        ".0030020034642002002100.",  # y=16 (serrated pinnule gaps)
        "...00555655644343200....",  # y=17 (pair 2 crests over near stone rim)
        "...05654454533232210....",  # y=18 (draping over near rim y=18)
        "....0030034532002100....",  # y=19
        ".....0045445333200......",  # y=20 (pair 3 hanging across front stone face)
        ".....0454334322110......",  # y=21
        "......00203420100.......",  # y=22
        ".......004453200........",  # y=23 (pair 4 crossing lower stone edge)
        "........04342210........",  # y=24
        ".........0043100........",  # y=25
        "..........04320.........",  # y=26
        "..........0320..........",  # y=27
        "...........020..........",  # y=28
        "............0...........",  # y=29 (pointed hanging apex)
    ]
    for dy_idx, row in enumerate(fern_overlay):
        if len(row) != 24:
            raise ValueError("Invalid fern overlay row width")
        y = 10 + dy_idx
        for dx_idx, ch in enumerate(row):
            if ch != ".":
                put(px, w, h, 4 + dx_idx, y, col("foliage", int(ch)))

    return img


def draw_burst_pomegranate():
    w, h = 16, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    cmap = {
        "s": col("ink", 0),       # deep contact shadow
        "z": col("ink", 1),       # soft outer contact shadow
        "K": col("maple", 0),     # darkest crimson outline & seed crevices
        "O": col("red", 0),       # upper-left dark crimson outline
        "D": col("maple", 1),     # deep crimson underside shadow
        "R": col("red", 1),       # shaded crimson rind
        "M": col("red", 2),       # mid crimson rind
        "B": col("red", 3),       # lit crimson rind & crown ridge
        "H": col("red", 4),       # warm crimson top-left highlight
        "G": col("red", 5),       # 1px rind specular glint
        "p": col("cream", 4),     # lit torn creamy pith edge
        "q": col("cream", 2),     # shaded torn pith edge
        "a": col("maple", 2),     # deep ruby seed base
        "r": col("pink", 2),      # mid jewel-ruby seed facet
        "c": col("pink", 3),      # bright ruby seed body
        "w": col("pink", 5),      # wet ruby aril specular glint
    }

    grid = [
        "................",  # 00
        "......OOOOOO....",  # 01: upper body outline
        "....OOBHBBMMOK..",  # 02: top-left lit crimson shoulder
        "...OBHGOBpqqMOK.",  # 03: upper torn rind & pale pith lip
        "...OBBpwcKwcqMK.",  # 04: broad upper split exposing 2x2 glistening ruby seeds
        ".OO.OBpraKracqK.",  # 05: top crown tip on left + ruby seed cluster
        ".OBBMBpwcKwcaqMK",  # 06: flared crown ridge + widest ruby seed bed
        "..KMBBMraKraKMRK",  # 07: crown notch + lower tier of ruby seeds
        "OBKRMBBHpKKqMRRK",  # 08: sharp left-pointing middle crown tip + jagged lower tear lip
        "..KRMMBBHMMMRRDK",  # 09: plump curved crimson front face
        ".ORRDMMBMMMRRDDK",  # 10: lower crown lobe + shaded front belly
        ".KK.KDMMMMRRDDK.",  # 11: bottom crown tip + lower crimson curve
        ".....KDRRRRRDDK.",  # 12: deep crimson underside
        "....zsKKKKKKKKsz",  # 13: dark crimson bottom outline + tucked shadow
        ".....zssssssssz.",  # 14: grounded opaque contact shadow
        "................",  # 15
    ]

    for y, row in enumerate(grid):
        if len(row) != w:
            raise ValueError(f"Row {y} width mismatch")
        for x, ch in enumerate(row):
            if ch != ".":
                put(px, w, h, x, y, cmap[ch])

    return img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wild-split-birch-fork", 48, 16, draw_split_birch_fork),
        ("fa-bracken-through-cartwheel-stone", 32, 32, draw_bracken_cartwheel_stone),
        ("fa-wild-burst-pomegranate", 16, 16, draw_burst_pomegranate),
    ]

    for sprite_id, exp_w, exp_h, builder in sprites:
        img = builder()
        validate_sprite(img, exp_w, exp_h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()