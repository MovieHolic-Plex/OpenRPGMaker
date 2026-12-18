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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hspan(img: Image.Image, y: int, x0: int, x1: int, col: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(img, x, y, col)


def validate_sprite(img: Image.Image, sprite_id: str) -> None:
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected 32x32 RGBA, got {img.size} {img.mode}")
    px = img.load()
    for y in range(32):
        for x in range(32):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_pomegranate_seat() -> Image.Image:
    """32x32 3/4 top-down side-facing armchair carved from a half-pomegranate.

    Curved crimson rind forms the high left/back rest and armrests, topped by a
    flared crown tuft; the horizontal open cut surface faces up with a recessed
    cream pith rim enclosing a dense texture of small glistening ruby seeds.
    """
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    maple = PAL["maple"]
    red = PAL["red"]
    pink = PAL["pink"]
    aka = PAL["aka"]
    cream = PAL["cream"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow under the rounded chair base
    draw.line([(6, 28), (25, 28)], fill=pave[0])
    draw.line([(8, 28), (23, 28)], fill=ink[0])
    draw.line([(7, 29), (24, 29)], fill=pave[0])
    draw.line([(10, 29), (21, 29)], fill=ink[0])
    draw.line([(11, 30), (20, 30)], fill=pave[0])

    # 2. Combined silhouette mask: crown tuft on top + rounded half-pomegranate armchair body
    crown_coords = {
        (8, 2),
        (5, 3), (7, 3), (8, 3), (9, 3), (11, 3),
        (4, 4), (5, 4), (6, 4), (7, 4), (8, 4), (9, 4), (10, 4), (11, 4), (12, 4),
        (5, 5), (6, 5), (7, 5), (8, 5), (9, 5), (10, 5), (11, 5), (12, 5),
        (6, 6), (7, 6), (8, 6), (9, 6), (10, 6), (11, 6),
    }

    body_spans = {
        7: (6, 12),
        8: (5, 14),
        9: (4, 17),
        10: (4, 21),
        11: (3, 25),
        12: (3, 27),
        13: (2, 28),
        14: (2, 29),
        15: (2, 29),
        16: (2, 29),
        17: (2, 29),
        18: (3, 29),
        19: (3, 28),
        20: (4, 28),
        21: (4, 27),
        22: (5, 26),
        23: (6, 25),
        24: (7, 24),
        25: (8, 23),
        26: (9, 22),
        27: (8, 23),
        28: (9, 22),
    }

    full_mask = set(crown_coords)
    for y, (x0, x1) in body_spans.items():
        for x in range(x0, x1 + 1):
            full_mask.add((x, y))

    # 3. Shade the outer crimson pomegranate rind (top-left light source)
    for x, y in full_mask:
        is_outline = any(
            (x + dx, y + dy) not in full_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outline:
            put(img, x, y, maple[0])
            continue

        # Spherical top-left illumination across the plump pomegranate shell
        dist = math.hypot((x - 6.5) * 0.82, (y - 12.0) * 0.95)
        if dist < 4.3:
            col = red[4]
        elif dist < 8.0:
            col = red[3]
        elif dist < 11.5:
            col = maple[3]
        elif dist < 14.8:
            col = red[2]
        elif dist < 17.8:
            col = red[1]
        else:
            col = maple[1]
        put(img, x, y, col)

    # Crown tuft detail: bright sepal ridges and dark recessed calyx hollow
    put(img, 5, 4, red[4])
    put(img, 8, 3, red[5])
    put(img, 7, 4, red[4])
    put(img, 8, 4, red[5])
    put(img, 9, 4, red[3])
    put(img, 11, 4, red[3])
    put(img, 6, 5, red[4])
    put(img, 7, 5, red[3])
    put(img, 8, 5, maple[1])
    put(img, 9, 5, maple[1])
    put(img, 10, 5, red[2])
    put(img, 11, 5, maple[2])
    put(img, 7, 6, red[4])
    put(img, 8, 6, red[3])
    put(img, 9, 6, red[2])
    put(img, 10, 6, maple[2])

    # Specular sheen along the top-left rounded crimson backrest curve
    for sx, sy in [(6, 8), (5, 9), (5, 10), (4, 11), (4, 12), (3, 13), (3, 14), (3, 15), (4, 16)]:
        put(img, sx, sy, red[5])

    # Carved base plinth molding at y = 26..27 so the rounded fruit sits stably as a chair
    for x in range(10, 22):
        put(img, x, 26, maple[1] if x < 16 else maple[0])
    for x in range(9, 23):
        if x < 13:
            put(img, x, 27, red[3])
        elif x < 17:
            put(img, x, 27, maple[3])
        elif x < 20:
            put(img, x, 27, red[1])
        else:
            put(img, x, 27, maple[1])

    # 4. Concave inner crimson backrest wall & far armrest inner curve (shaded away from top-left light)
    inner_back_spans = {
        9: (8, 14),
        10: (7, 18),
        11: (7, 12),
        12: (7, 10),
        13: (7, 9),
        14: (7, 9),
        15: (7, 9),
        16: (8, 9),
        17: (8, 10),
    }
    for y, (x0, x1) in inner_back_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or y == 9:
                put(img, x, y, maple[1])
            elif x <= x0 + 1 or y == 10:
                put(img, x, y, maple[2])
            else:
                put(img, x, y, red[2])

    # 5. Open horizontal cut seat facing UP: recessed cream pith rim + ruby-seed cushion
    seat_rim_spans = {
        11: (13, 23),
        12: (11, 25),
        13: (10, 26),
        14: (10, 27),
        15: (10, 27),
        16: (10, 27),
        17: (11, 27),
        18: (12, 26),
        19: (19, 25),
    }
    for y, (x0, x1) in seat_rim_spans.items():
        for x in range(x0, x1 + 1):
            # Recessed cream pith shaded slightly near the left backrest overhang, brighter on right/front
            if x <= 11 and y <= 16:
                col = cream[3]
            elif y == 11:
                col = cream[4] if x < 19 else cream[5]
            elif x >= 25 or y >= 18:
                col = cream[6] if x < 23 else cream[5]
            else:
                col = cream[5]
            put(img, x, y, col)
    # Soft inner shadow crease where backrest meets recessed cream rim
    for y in range(12, 17):
        put(img, 10, y, cream[2])
    put(img, 11, 12, cream[3])
    put(img, 11, 17, cream[3])

    # Ruby-seed interior mask inside the cream pith border
    seed_spans = {
        12: (13, 23),
        13: (12, 24),
        14: (11, 25),
        15: (11, 25),
        16: (11, 25),
        17: (12, 25),
        18: (19, 24),
    }
    seed_mask = set()
    for y, (x0, x1) in seed_spans.items():
        for x in range(x0, x1 + 1):
            seed_mask.add((x, y))
            put(img, x, y, maple[1])

    # Staggered 2x2 / 2x1 glistening ruby aril seeds filling the entire seat plane
    aril_origins = [
        (13, 12), (16, 12), (19, 12), (22, 12),
        (11, 14), (14, 14), (17, 14), (20, 14), (23, 14),
        (12, 16), (15, 16), (18, 16), (21, 16), (24, 16),
        (19, 18), (22, 18),
    ]
    glints = [pink[5], pink[4], red[5], pink[4]]
    for idx, (sx, sy) in enumerate(aril_origins):
        glint = glints[idx % len(glints)]
        if sx <= 13:
            glint = red[4] if idx % 2 == 0 else pink[4]
        if (sx, sy) in seed_mask:
            put(img, sx, sy, glint)
        if (sx + 1, sy) in seed_mask:
            put(img, sx + 1, sy, red[3] if sx < 22 else red[4])
        if (sx, sy + 1) in seed_mask:
            put(img, sx, sy + 1, red[2])
        if (sx + 1, sy + 1) in seed_mask:
            put(img, sx + 1, sy + 1, maple[2])

    # Deep ruby pockets and subtle tiny cream membrane flecks among the packed arils
    for px_x, px_y in [(15, 13), (18, 13), (21, 13), (13, 15), (19, 15), (22, 15), (17, 17), (23, 17)]:
        if (px_x, px_y) in seed_mask:
            put(img, px_x, px_y, maple[0])
    for mx, my in [(16, 15), (21, 17), (14, 13)]:
        if (mx, my) in seed_mask:
            put(img, mx, my, cream[3])

    # 6. Sculpted rolled near-armrest lip along front-left of the seat + organic rind speckles
    for x in range(8, 18):
        put(img, x, 19, red[5] if x <= 13 else red[4])
    for x in range(9, 18):
        put(img, x, 20, red[3] if x <= 14 else maple[3])
    for x in range(10, 18):
        put(img, x, 21, maple[2] if x >= 14 else red[2])

    # Subtle natural pomegranate skin speckles on the rounded crimson front face
    for sp_x, sp_y, sp_col in [
        (7, 16, aka[5]),
        (6, 20, aka[4]),
        (11, 23, maple[2]),
        (15, 22, red[4]),
        (18, 24, maple[1]),
        (22, 22, maple[1]),
        (25, 20, maple[2]),
    ]:
        put(img, sp_x, sp_y, sp_col)

    return img


def draw_crescent_bookstand() -> Image.Image:
    """32x32 3/4 top-down walnut crescent-moon stand lying with points up,

    cradling an open indigo-bound book whose cream pages show only lines of text.
    """
    random.seed(7)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    navy = PAL["navy"]
    blue = PAL["blue"]
    cream = PAL["cream"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Grounded opaque contact shadow under the crescent stand's resting base
    draw.line([(8, 28), (23, 28)], fill=pave[0])
    draw.line([(10, 28), (21, 28)], fill=ink[0])
    draw.line([(11, 29), (20, 29)], fill=pave[0])
    draw.line([(13, 29), (18, 29)], fill=ink[0])

    # 2. 3/4 Top-Down Walnut Crescent-Moon Stand (points curving up & inward at top)
    front_crescent_rows: dict[int, list[tuple[int, int]]] = {
        6: [(8, 8), (23, 23)],
        7: [(6, 7), (24, 25)],
        8: [(5, 7), (24, 26)],
        9: [(4, 6), (25, 27)],
        10: [(4, 6), (25, 27)],
        11: [(3, 6), (25, 28)],
        12: [(3, 6), (25, 28)],
        13: [(2, 6), (25, 29)],
        14: [(2, 6), (25, 29)],
        15: [(2, 6), (25, 29)],
        16: [(2, 6), (25, 29)],
        17: [(2, 6), (25, 29)],
        18: [(3, 7), (24, 28)],
        19: [(3, 7), (24, 28)],
        20: [(4, 8), (23, 27)],
        21: [(4, 10), (21, 27)],
        22: [(5, 26)],
        23: [(6, 25)],
        24: [(7, 24)],
        25: [(8, 23)],
        26: [(10, 21)],
        27: [(11, 20)],
    }

    front_face = set()
    for y, spans in front_crescent_rows.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                front_face.add((x, y))

    # Extrude upward by 2-3 px to form the visible 3/4 top surface of the thick wooden crescent
    top_extrude = set()
    for x, y in front_face:
        top_extrude.add((x, y - 1))
        top_extrude.add((x, y - 2))
        if y >= 18:
            top_extrude.add((x, y - 3))

    stand_mask = front_face | top_extrude

    for x, y in stand_mask:
        is_outline = any(
            (x + dx, y + dy) not in stand_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outline:
            put(img, x, y, wood[0])
            continue

        in_front = (x, y) in front_face
        if not in_front:
            # 3/4 top surface of the crescent horns and inner concave cradle shelf
            if x < 16:
                put(img, x, y, wood[6] if y < 12 else wood[5])
            else:
                put(img, x, y, wood[5] if x < 24 else wood[4])
        else:
            # Front vertical walnut face with top-edge bevel highlight and curved wood grain
            if (x, y - 1) not in front_face:
                put(img, x, y, wood[6] if x < 18 else wood[5])
            else:
                # Smooth walnut directional shading (brighter left, deeper bottom-right)
                grain = (x + y * 2) % 5
                if x <= 7:
                    col = wood[5] if (x <= 4 and y <= 14) else (wood[4] if grain != 0 else wood[3])
                elif x <= 15:
                    col = wood[4] if (y <= 24 and grain in (1, 2)) else wood[3]
                elif x <= 22:
                    col = wood[3] if (y <= 24 and grain == 2) else wood[2]
                else:
                    col = wood[2] if (y <= 18 and x <= 26 and grain != 0) else wood[1]
                if y == 26 and x >= 15:
                    col = wood[1]
                put(img, x, y, col)

    # Ensure crisp inward-pointing walnut crescent tips at y = 4..6
    put(img, 7, 5, wood[6])
    put(img, 24, 5, wood[5])
    put(img, 6, 6, wood[6])
    put(img, 25, 6, wood[4])

    # Subtle walnut grain streaks along the broad curved front belly (y = 23..25)
    for gx in range(8, 14):
        put(img, gx, 24, wood[4])
    for gx in range(13, 19):
        put(img, gx, 25, wood[2])
    for gx in range(19, 24):
        put(img, gx, 24, wood[1])

    # Cast shadow directly beneath the book's resting edge on the walnut belly
    for sx in range(8, 14):
        put(img, sx, 22, wood[2])
    for sx in range(14, 18):
        put(img, sx, 23, wood[1])
    for sx in range(18, 24):
        put(img, sx, 22, wood[1])

    # 3. Open Indigo-Bound Book resting inside the crescent's concave curve (x = 7..24, y = 8..22)
    # Top outline of the open arched pages & center spine dip
    for x in range(9, 14):
        put(img, x, 8, navy[0])
    for x in range(18, 23):
        put(img, x, 8, navy[0])
    for x in (8, 14, 15, 16, 17, 23):
        put(img, x, 9, navy[0])

    # Outer left and right indigo hardcover boards peeking around the cream pages
    put(img, 7, 10, navy[0])
    put(img, 24, 10, navy[0])
    for y in range(11, 20):
        put(img, 7, y, navy[4] if y <= 14 else navy[3])
        put(img, 24, y, navy[2] if y <= 15 else navy[1])
    put(img, 7, 20, navy[0])
    put(img, 24, 20, navy[0])

    # Open cream parchment top plane (left page x = 8..15, right page x = 16..23)
    for x in range(9, 14):
        put(img, x, 9, cream[6])
    for x in range(18, 23):
        put(img, x, 9, cream[5])

    for y in range(10, 18):
        put(img, 8, y, cream[5])
        for x in range(9, 14):
            put(img, x, y, cream[6])
        put(img, 14, y, cream[4])
        put(img, 15, y, cream[3])  # Center gutter left slope
        put(img, 16, y, cream[2])  # Center gutter shadow crease
        put(img, 17, y, cream[4])
        for x in range(18, 22):
            put(img, x, y, cream[5])
        put(img, 22, y, cream[4])
        put(img, 23, y, cream[4])

    # Bottom row of top page surface (y = 18) curving gently toward the gutter
    for x in range(9, 14):
        put(img, x, 18, cream[5])
    put(img, 14, 18, cream[4])
    put(img, 15, 18, cream[3])
    put(img, 16, 18, cream[2])
    for x in range(17, 23):
        put(img, x, 18, cream[4])

    # Layered cream page-block front thickness (y = 18..20)
    put(img, 8, 18, cream[3])
    put(img, 23, 18, cream[2])
    for x in range(8, 15):
        put(img, x, 19, cream[3] if x <= 12 else cream[2])
    put(img, 15, 19, cream[2])
    put(img, 16, 19, cream[1])
    for x in range(17, 24):
        put(img, x, 19, cream[2] if x <= 20 else cream[1])
    for x in (14, 15, 16, 17):
        put(img, x, 20, cream[2] if x <= 15 else cream[1])

    # Thick indigo hardcover front edge & curved spine nestled in the crescent (y = 20..22)
    for x in range(8, 14):
        put(img, x, 20, blue[3] if x <= 11 else navy[4])
        put(img, x, 21, navy[0])
    for x in range(18, 24):
        put(img, x, 20, blue[2] if x <= 20 else navy[2])
        put(img, x, 21, navy[0])
    for x in (14, 15, 16, 17):
        put(img, x, 21, blue[2] if x <= 15 else navy[2])
        put(img, x, 22, navy[0])

    # 4. Crisp horizontal lines of text ONLY across both open pages (no icons, no circles)
    left_lines = {
        11: [(9, cream[0]), (10, cream[0]), (11, cream[1]), (13, cream[0]), (14, cream[0])],
        13: [(9, cream[0]), (10, cream[1]), (12, cream[0]), (13, cream[0]), (14, cream[1])],
        15: [(9, cream[0]), (10, cream[0]), (11, cream[0]), (12, cream[1]), (14, cream[0])],
        17: [(9, cream[0]), (10, cream[0]), (11, cream[1]), (12, cream[0])],
    }
    right_lines = {
        11: [(17, cream[0]), (18, cream[1]), (20, cream[0]), (21, cream[0]), (22, cream[0])],
        13: [(17, cream[0]), (18, cream[0]), (19, cream[1]), (21, cream[0]), (22, cream[1])],
        15: [(17, cream[1]), (19, cream[0]), (20, cream[0]), (21, cream[1]), (22, cream[0])],
        17: [(17, cream[0]), (18, cream[0]), (19, cream[1]), (20, cream[0])],
    }
    for y, chars in left_lines.items():
        for x, col in chars:
            put(img, x, y, col)
    for y, chars in right_lines.items():
        for x, col in chars:
            put(img, x, y, col)

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-desert-split-pomegranate-seat": draw_pomegranate_seat(),
        "fa-desert-crescent-bookstand": draw_crescent_bookstand(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()