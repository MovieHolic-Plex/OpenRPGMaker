import math
import os
from pathlib import Path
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


VALID_RGB: set[tuple[int, int, int]] = {
    hex_to_rgb(color) for shades in PALETTE.values() for color in shades
}


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


def pset(img: Image.Image, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def hspan(img: Image.Image, x0: int, x1: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        pset(img, x, y, rgba)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], name: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_sandstone_beetle_wing_bench() -> Image.Image:
    """48x32 px: Two smooth ochre stone wing cases splay into an open V behind a
    flat turquoise seat, with the blunt ends resting on the sand.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Desert sand drifts under the blunt wing ends and bench feet + contact shadow
    sand_mask: set[tuple[int, int]] = set()
    for y in range(23, 31):
        for x in range(1, 47):
            # Left sand drift pad (under left blunt wing end)
            dl = ((x - 6.2) / 5.6) ** 2 + ((y - 26.8) / 2.8) ** 2
            # Right sand drift pad (under right blunt wing end)
            dr = ((x - 40.8) / 5.6) ** 2 + ((y - 26.8) / 2.8) ** 2
            # Low connecting sand ripple under the bench legs
            dc = (10 <= x <= 37) and (26 <= y <= 29) and not (y == 29 and (x < 12 or x > 35))
            if dl <= 1.0 or dr <= 1.0 or dc:
                sand_mask.add((x, y))

    for (x, y) in sand_mask:
        is_bottom = (x, y + 1) not in sand_mask
        is_right = (x + 1, y) not in sand_mask
        is_top = (x, y - 1) not in sand_mask
        if is_bottom:
            pset(img, x, y, col("cream", 0) if x > 28 else col("cream", 1))
        elif is_right and x > 42:
            pset(img, x, y, col("cream", 1))
        elif is_top and (x < 10 or (35 <= x <= 41)):
            pset(img, x, y, col("cream", 5) if x < 8 else col("cream", 4))
        else:
            if y <= 26 and (x <= 8 or 36 <= x <= 40):
                pset(img, x, y, col("cream", 4))
            elif y >= 28 or x >= 41:
                pset(img, x, y, col("cream", 2))
            else:
                pset(img, x, y, col("cream", 3))

    # Sunny wind-blown sand highlights & under-bench contact shadows
    hspan(img, 2, 5, 25, col("cream", 5))
    pset(img, 3, 24, col("cream", 6))
    hspan(img, 36, 38, 25, col("cream", 4))
    # Deep contact shadow under seat center & directly under blunt wing bases
    draw.rectangle([16, 25, 31, 27], fill=col("soil", 0))
    hspan(img, 15, 32, 27, col("soil", 1))
    hspan(img, 3, 9, 26, col("soil", 0))
    hspan(img, 38, 44, 26, col("soil", 0))

    # 2. Two smooth ochre stone beetle wing cases (elytra) splaying into an open V
    left_rows: dict[int, tuple[int, int]] = {
        2: (9, 13),
        3: (7, 14),
        4: (5, 15),
        5: (4, 16),
        6: (4, 17),
        7: (3, 18),
        8: (3, 19),
        9: (3, 20),
        10: (2, 21),
        11: (2, 22),
        12: (2, 22),
        13: (2, 23),
        14: (2, 22),
        15: (2, 19),
        16: (2, 16),
        17: (2, 14),
        18: (2, 12),
        19: (2, 10),
        20: (2, 10),
        21: (2, 9),
        22: (2, 9),
        23: (3, 9),
        24: (3, 9),
        25: (3, 8),
    }

    left_wing: set[tuple[int, int]] = set()
    right_wing: set[tuple[int, int]] = set()
    for y, (x0, x1) in left_rows.items():
        for x in range(x0, x1 + 1):
            left_wing.add((x, y))
            right_wing.add((47 - x, y))

    # Left wing case shading (top-left light source)
    for (x, y) in left_wing:
        on_edge = any(
            (x + dx, y + dy) not in left_wing
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if on_edge:
            pset(img, x, y, col("yellow", 0))
            continue

        # Blunt stone base front thickness plane (y=21..24)
        if y == 21:
            pset(img, x, y, col("yellow", 4) if x <= 6 else col("yellow", 3))
        elif y >= 22:
            pset(img, x, y, col("yellow", 2) if (y == 22 and x <= 6) else col("yellow", 1))
        else:
            # Smooth convex ochre carapace dome
            dist = math.hypot((x - 7.5) * 0.9, (y - 8.0) * 0.85)
            _, xr = left_rows[y]
            if x >= xr - 1:
                pset(img, x, y, col("yellow", 2))
            elif dist < 3.1:
                pset(img, x, y, col("yellow", 5))
            elif dist < 6.8:
                pset(img, x, y, col("yellow", 4))
            elif y >= 18 or x >= xr - 2:
                pset(img, x, y, col("yellow", 2))
            else:
                pset(img, x, y, col("yellow", 3))

    # Right wing case shading (top-left light hits inner-upper crest; right/lower darker)
    for (x, y) in right_wing:
        on_edge = any(
            (x + dx, y + dy) not in right_wing
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if on_edge:
            pset(img, x, y, col("yellow", 0))
            continue

        if y == 21:
            pset(img, x, y, col("yellow", 3) if x <= 41 else col("yellow", 2))
        elif y >= 22:
            pset(img, x, y, col("yellow", 1))
        else:
            dist = math.hypot((x - 34.0) * 0.9, (y - 6.5) * 0.9)
            if dist < 2.2:
                pset(img, x, y, col("yellow", 5))
            elif dist < 5.3 and x <= 39:
                pset(img, x, y, col("yellow", 4))
            elif x >= 43 and y >= 14:
                pset(img, x, y, col("yellow", 1))
            elif x >= 41 or y >= 17:
                pset(img, x, y, col("yellow", 2))
            else:
                pset(img, x, y, col("yellow", 3))

    # Smooth beetle elytra longitudinal striation lines along both ochre domes
    left_groove_1 = [(11, 4), (10, 6), (8, 8), (7, 11), (6, 14), (5, 17), (5, 19)]
    left_groove_2 = [(14, 7), (13, 9), (11, 12), (9, 15), (8, 18), (7, 20)]
    for gx, gy in left_groove_1 + left_groove_2:
        pset(img, gx, gy, col("yellow", 2))
        if (gx - 1, gy) in left_wing and gx > 4:
            pset(img, gx - 1, gy, col("yellow", 4))

    right_groove_1 = [(36, 4), (37, 6), (39, 8), (40, 11), (41, 14), (42, 17), (42, 19)]
    right_groove_2 = [(33, 7), (34, 9), (36, 12), (38, 15), (39, 18), (40, 20)]
    for gx, gy in right_groove_1 + right_groove_2:
        pset(img, gx, gy, col("yellow", 1) if gx >= 41 else col("yellow", 2))
        if gx <= 39:
            pset(img, gx - 1, gy, col("yellow", 4))

    # Central carved beetle scutellum keystone at the vertex of the open V
    for y in range(11, 15):
        hspan(img, 21, 26, y, col("yellow", 0))
    hspan(img, 22, 25, 12, col("yellow", 4))
    pset(img, 22, 12, col("yellow", 5))
    hspan(img, 22, 25, 13, col("yellow", 2))

    # 3. Low ochre sandstone plinth legs under the turquoise seat
    for lx0, lx1 in ((12, 16), (31, 35)):
        draw.rectangle([lx0, 24, lx1, 27], outline=col("yellow", 0), fill=col("yellow", 2))
        pset(img, lx0 + 1, 25, col("yellow", 3))
        pset(img, lx0 + 1, 26, col("yellow", 3))
        pset(img, lx1 - 1, 25, col("yellow", 1))
        pset(img, lx1 - 1, 26, col("yellow", 1))

    # 4. Flat 3/4 top-down turquoise stone seat in front of the V
    # Back outline & chamfered top plane (y=14..20, 7px tall flat top surface)
    hspan(img, 10, 37, 14, col("teal", 0))
    for y in range(15, 21):
        pset(img, 9, y, col("teal", 0))
        pset(img, 38, y, col("teal", 0))
        for x in range(10, 38):
            if y == 15:
                # Contact shadow cast by wings behind seat, open light in center V gap
                if 21 <= x <= 26:
                    pset(img, x, y, col("teal", 4))
                else:
                    pset(img, x, y, col("teal", 2))
            elif y == 20:
                # Crisp front bevel edge of the flat seat slab
                pset(img, x, y, col("teal", 5) if x <= 27 else col("teal", 4))
            else:
                if x <= 11:
                    pset(img, x, y, col("teal", 5))
                elif x <= 29:
                    pset(img, x, y, col("teal", 4))
                else:
                    pset(img, x, y, col("teal", 3))

    # Subtle polished turquoise mineral veins / flat stone gleam on seat top
    for vx, vy in ((14, 16), (15, 16), (16, 17), (17, 17), (24, 18), (25, 18)):
        pset(img, vx, vy, col("teal", 5))
    for vx, vy in ((31, 17), (32, 17), (33, 18), (20, 19)):
        pset(img, vx, vy, col("teal", 3))

    # Front vertical slab face of the turquoise seat (y=21..24)
    for y in range(21, 24):
        pset(img, 9, y, col("teal", 0))
        pset(img, 38, y, col("teal", 0))
        for x in range(10, 38):
            if y == 21:
                pset(img, x, y, col("teal", 3) if x <= 25 else col("teal", 2))
            elif y == 22:
                if x in (19, 28):
                    pset(img, x, y, col("teal", 1))
                else:
                    pset(img, x, y, col("teal", 2) if x <= 21 else col("teal", 1))
            else:
                pset(img, x, y, col("teal", 2) if x <= 15 else col("teal", 1))

    hspan(img, 10, 37, 24, col("teal", 0))

    return img


def draw_caravan_fig_leaf_coffer() -> Image.Image:
    """32x32 px: A low octagonal cedar box has an overhanging green lid carved as
    one five-lobed fig leaf, with its short stem jutting over the front clasp.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque octagonal contact shadow at ground plane
    hspan(img, 6, 25, 28, col("ink", 0))
    hspan(img, 8, 23, 29, col("ink", 0))
    hspan(img, 11, 20, 30, col("ink", 0))

    # 2. Build the overhanging five-lobed fig leaf lid top-plane mask first
    #    so the cedar box underneath can also receive an accurate overhang shadow.
    leaf_rows: dict[int, list[tuple[int, int]]] = {
        2: [(13, 18)],
        3: [(12, 19)],
        4: [(11, 20)],
        5: [(4, 8), (11, 20), (23, 27)],
        6: [(3, 9), (12, 19), (22, 28)],
        7: [(2, 10), (12, 19), (21, 29)],
        8: [(2, 29)],
        9: [(3, 28)],
        10: [(5, 26)],
        11: [(7, 24)],
        12: [(3, 28)],
        13: [(2, 29)],
        14: [(2, 29)],
        15: [(3, 12), (14, 17), (19, 28)],
        16: [(5, 11), (14, 17), (20, 26)],
        17: [(14, 17)],
        18: [(14, 17)],
    }

    leaf_top: set[tuple[int, int]] = set()
    for y, spans in leaf_rows.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                leaf_top.add((x, y))

    # 2px vertical carved lid rim hanging below front/outer edges of the leaf top
    leaf_rim: set[tuple[int, int]] = set()
    for (x, y) in leaf_top:
        for dy in (1, 2):
            if (x, y + dy) not in leaf_top:
                leaf_rim.add((x, y + dy))

    lid_max_y_by_x: dict[int, int] = {}
    for (x, y) in leaf_top | leaf_rim:
        if x not in lid_max_y_by_x or y > lid_max_y_by_x[x]:
            lid_max_y_by_x[x] = y

    # 3. Low octagonal cedar box (3 visible front/diagonal facets below lid)
    y_bot_map: dict[int, int] = {
        4: 23,
        5: 24,
        6: 25,
        7: 26,
        8: 27,
        9: 27,
        22: 27,
        23: 27,
        24: 26,
        25: 25,
        26: 24,
        27: 23,
    }
    for x in range(10, 22):
        y_bot_map[x] = 28

    for x in range(4, 28):
        yb = y_bot_map[x]
        lid_y = lid_max_y_by_x.get(x, 15)
        for y in range(15, yb + 1):
            if x in (4, 27) or y == yb:
                pset(img, x, y, col("cedar", 0))
                continue

            # Determine base cedar shade per octagonal facet
            seam_y = yb - 5
            if 5 <= x <= 9:
                # Lit front-left diagonal facet
                if y == seam_y:
                    idx = 3
                elif y == seam_y + 1:
                    idx = 6
                elif y == yb - 1:
                    idx = 3
                else:
                    idx = 5 if x <= 7 else 4
            elif x == 10:
                # Highlighted vertical corner ridge between front-left and front
                idx = 6 if y != yb - 1 else 4
            elif 11 <= x <= 20:
                # Center front facet
                if y == 23:
                    idx = 2
                elif y == 24 and x <= 15:
                    idx = 5
                elif y == yb - 1:
                    idx = 2
                else:
                    idx = 4 if x <= 15 else 3
            elif x == 21:
                # Shaded vertical corner ridge between front and front-right
                idx = 2 if y != yb - 1 else 1
            else:
                # Shaded front-right diagonal facet
                if y == seam_y:
                    idx = 0
                elif y == yb - 1:
                    idx = 1
                else:
                    idx = 2 if x <= 24 else 1

            # Overhang cast shadow right underneath the carved fig-leaf lid
            if y <= lid_y + 1:
                idx = max(0, idx - 3)
            elif y == lid_y + 2:
                idx = max(1, idx - 2)

            pset(img, x, y, col("cedar", idx))

    # Subtle brass caravan corner rivets along the octagonal vertical seams
    for rx, ry in ((10, 21), (10, 26), (21, 21), (21, 26)):
        pset(img, rx, ry, col("yellow", 4) if rx == 10 else col("yellow", 2))

    # 4. Ornate golden caravan front clasp centered below the jutting stem
    # Outer clasp outline / shadow
    for y in range(21, 26):
        pset(img, 13, y, col("yellow", 0))
        pset(img, 18, y, col("yellow", 0))
    hspan(img, 14, 17, 26, col("yellow", 0))
    # Upper clasp row shadowed by the overhanging short stem at y=19..20
    hspan(img, 14, 17, 21, col("yellow", 1))
    # Golden brass clasp body
    for y in range(22, 26):
        for x in range(14, 18):
            if x <= 15 and y == 22:
                pset(img, x, y, col("yellow", 4))
            elif x == 17 or y == 25:
                pset(img, x, y, col("yellow", 2))
            else:
                pset(img, x, y, col("yellow", 3))
    # Keyhole / latch slot & bright latch pin directly under stem
    pset(img, 15, 22, col("yellow", 5))
    pset(img, 15, 23, col("yellow", 0))
    pset(img, 16, 23, col("yellow", 0))
    pset(img, 15, 24, col("yellow", 0))
    pset(img, 16, 24, col("yellow", 0))

    # 5. Render the 2px vertical carved rim of the overhanging fig-leaf lid
    for (x, y) in leaf_rim:
        is_rim_bottom = (x, y + 1) not in leaf_rim and (x, y + 1) not in leaf_top
        if is_rim_bottom or x in (2, 29):
            pset(img, x, y, col("foliage", 0))
        elif 14 <= x <= 17 and y >= 19:
            # Cut front face of the jutting short stem
            pset(img, x, y, col("foliage", 3) if x <= 15 else col("foliage", 2))
        elif x <= 14:
            pset(img, x, y, col("foliage", 2))
        else:
            pset(img, x, y, col("foliage", 1))

    # 6. Render the carved five-lobed fig leaf lid top surface
    for (x, y) in leaf_top:
        # Outer back/side perimeter outline (keep front edge crisp over carved rim)
        top_out = (x, y - 1) not in leaf_top
        left_out = (x - 1, y) not in leaf_top
        right_out = (x + 1, y) not in leaf_top
        front_out = (x, y + 1) not in leaf_top

        if top_out or (left_out and y <= 14) or (right_out and y <= 14):
            pset(img, x, y, col("foliage", 0))
            continue

        # Short stem top plane (x=14..17, y=15..18)
        if 14 <= x <= 17 and y >= 15:
            if x == 14:
                pset(img, x, y, col("foliage", 0) if left_out else col("foliage", 3))
            elif x == 17:
                pset(img, x, y, col("foliage", 0) if right_out else col("foliage", 2))
            elif x == 15:
                pset(img, x, y, col("foliage", 6) if y <= 17 else col("foliage", 5))
            else:
                pset(img, x, y, col("foliage", 5) if y <= 16 else col("foliage", 4))
            continue

        # Front bevel catch-light along the carved overhanging lobes
        if front_out:
            pset(img, x, y, col("foliage", 4) if x <= 16 else col("foliage", 3))
            continue

        # Directional 3/4 top-left carved leaf volume across the 5 lobes
        light_val = (x * 0.75) + (y * 0.85)
        if light_val < 13.5:
            pset(img, x, y, col("foliage", 5))
        elif light_val < 20.5:
            pset(img, x, y, col("foliage", 4))
        elif light_val < 26.0:
            pset(img, x, y, col("foliage", 3))
        else:
            pset(img, x, y, col("foliage", 2))

    # Sculpted lobe dome highlights
    for hx, hy in ((14, 4), (15, 3), (5, 7), (6, 6), (5, 13), (6, 13)):
        pset(img, hx, hy, col("foliage", 5))

    # 5 Carved palmate leaf veins radiating from the hub (15..16, 13) into the 5 lobes
    # Central vein (Lobe 1)
    for vy in range(4, 15):
        pset(img, 15, vy, col("foliage", 6) if vy >= 6 else col("foliage", 5))
        if vy <= 13:
            pset(img, 16, vy, col("foliage", 2))
    # Upper-left vein (Lobe 2)
    for vx, vy in ((14, 12), (12, 10), (10, 9), (8, 8), (6, 7)):
        pset(img, vx, vy, col("foliage", 6))
        pset(img, vx + 1, vy, col("foliage", 3))
    # Upper-right vein (Lobe 3)
    for vx, vy in ((17, 12), (19, 10), (21, 9), (23, 8), (25, 7)):
        pset(img, vx, vy, col("foliage", 5))
        pset(img, vx, vy + 1, col("foliage", 2))
    # Lower-left basal vein (Lobe 4)
    for vx, vy in ((13, 13), (11, 13), (9, 14), (7, 14), (5, 14)):
        pset(img, vx, vy, col("foliage", 6))
        pset(img, vx, vy - 1, col("foliage", 3))
    # Lower-right basal vein (Lobe 5)
    for vx, vy in ((18, 13), (20, 13), (22, 14), (24, 14), (26, 14)):
        pset(img, vx, vy, col("foliage", 5))
        pset(img, vx, vy + 1, col("foliage", 2))

    return img


def draw_sun_dried_melon_fan() -> Image.Image:
    """32x16 px: Five thick golden melon wedges stand rind-down in a shallow
    palm tray, their staggered triangular tips making a fan above the green front rim.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under the palm tray
    hspan(img, 6, 25, 15, col("ink", 0))

    # 2. Shallow palm tray back rim & dark woven interior hollow (3/4 top-down opening)
    hspan(img, 4, 27, 8, col("foliage", 0))
    pset(img, 2, 9, col("foliage", 0))
    pset(img, 3, 9, col("foliage", 0))
    hspan(img, 4, 15, 9, col("foliage", 3))
    hspan(img, 16, 27, 9, col("foliage", 2))
    pset(img, 28, 9, col("foliage", 0))
    pset(img, 29, 9, col("foliage", 0))

    pset(img, 1, 10, col("foliage", 0))
    pset(img, 30, 10, col("foliage", 0))
    for x in range(5, 27):
        pset(img, x, 10, col("straw", 1) if x % 2 == 0 else col("moss", 1))

    # Helper to paint explicit row maps cleanly
    def paint_rows(rows: dict[int, list[tuple[int, str, int]]]) -> None:
        for y, entries in rows.items():
            for x, ramp, idx in entries:
                pset(img, x, y, col(ramp, idx))

    # 3. Five thick golden melon wedges standing rind-down, staggered tips fanning out:
    #    Tips at (4, 3), (10, 1), (15, 0), (21, 2), and (27, 4).

    # Wedge 1 (Far-left, fanning outward-left, tip at y=3)
    wedge_1 = {
        3: [(3, "yellow", 0), (4, "yellow", 0)],
        4: [(3, "yellow", 0), (4, "yellow", 5), (5, "yellow", 4), (6, "orange", 0)],
        5: [(2, "yellow", 0), (3, "yellow", 5), (4, "yellow", 4), (5, "orange", 4), (6, "orange", 3), (7, "orange", 0)],
        6: [(2, "yellow", 0), (3, "yellow", 4), (4, "yellow", 4), (5, "orange", 4), (6, "orange", 3), (7, "orange", 2)],
        7: [(3, "yellow", 0), (4, "yellow", 4), (5, "orange", 4), (6, "orange", 3), (7, "orange", 2)],
        8: [(3, "yellow", 0), (4, "yellow", 3), (5, "orange", 4), (6, "orange", 3), (7, "orange", 1)],
        9: [(3, "foliage", 2), (4, "moss", 4), (5, "straw", 4), (6, "yellow", 3), (7, "orange", 1)],
        10: [(4, "moss", 3), (5, "moss", 4), (6, "straw", 4)],
    }
    paint_rows(wedge_1)

    # Wedge 5 (Far-right, fanning outward-right, staggered tip at y=4)
    wedge_5 = {
        4: [(27, "orange", 0), (28, "orange", 0)],
        5: [(25, "orange", 0), (26, "yellow", 4), (27, "orange", 4), (28, "orange", 0)],
        6: [(24, "orange", 0), (25, "yellow", 4), (26, "orange", 4), (27, "orange", 3), (28, "orange", 1), (29, "orange", 0)],
        7: [(24, "yellow", 4), (25, "orange", 4), (26, "orange", 3), (27, "orange", 2), (28, "orange", 1), (29, "orange", 0)],
        8: [(24, "orange", 4), (25, "orange", 3), (26, "orange", 2), (27, "orange", 1), (28, "moss", 3), (29, "foliage", 0)],
        9: [(24, "orange", 3), (25, "straw", 4), (26, "moss", 4), (27, "moss", 3), (28, "foliage", 2)],
        10: [(24, "straw", 4), (25, "moss", 4), (26, "moss", 2)],
    }
    paint_rows(wedge_5)

    # Wedge 2 (Mid-left, fanning up-left, staggered tip at y=1)
    wedge_2 = {
        1: [(9, "yellow", 0), (10, "yellow", 0)],
        2: [(9, "yellow", 0), (10, "yellow", 5), (11, "orange", 0)],
        3: [(8, "yellow", 0), (9, "yellow", 5), (10, "yellow", 4), (11, "orange", 4), (12, "orange", 0)],
        4: [(8, "yellow", 0), (9, "yellow", 4), (10, "orange", 5), (11, "orange", 4), (12, "orange", 0)],
        5: [(7, "yellow", 0), (8, "yellow", 4), (9, "yellow", 4), (10, "orange", 4), (11, "orange", 3), (12, "orange", 2)],
        6: [(7, "yellow", 0), (8, "yellow", 4), (9, "orange", 4), (10, "orange", 2), (11, "orange", 4), (12, "orange", 2)],
        7: [(7, "yellow", 0), (8, "yellow", 3), (9, "orange", 4), (10, "orange", 3), (11, "orange", 3), (12, "orange", 1)],
        8: [(7, "yellow", 0), (8, "yellow", 3), (9, "orange", 4), (10, "orange", 3), (11, "orange", 2), (12, "orange", 1)],
        9: [(7, "yellow", 0), (8, "straw", 4), (9, "yellow", 3), (10, "yellow", 3), (11, "straw", 4), (12, "orange", 1)],
        10: [(7, "moss", 2), (8, "moss", 4), (9, "moss", 4), (10, "straw", 4), (11, "moss", 3)],
    }
    paint_rows(wedge_2)

    # Wedge 4 (Mid-right, fanning up-right, staggered tip at y=2)
    wedge_4 = {
        2: [(21, "orange", 0), (22, "orange", 0)],
        3: [(20, "orange", 0), (21, "yellow", 5), (22, "orange", 4), (23, "orange", 0)],
        4: [(20, "orange", 0), (21, "yellow", 4), (22, "orange", 4), (23, "orange", 3), (24, "orange", 0)],
        5: [(19, "orange", 0), (20, "yellow", 4), (21, "orange", 4), (22, "orange", 3), (23, "orange", 2), (24, "orange", 0)],
        6: [(19, "orange", 0), (20, "yellow", 4), (21, "orange", 4), (22, "orange", 2), (23, "orange", 3), (24, "orange", 1), (25, "orange", 0)],
        7: [(19, "yellow", 4), (20, "orange", 4), (21, "orange", 3), (22, "orange", 3), (23, "orange", 2), (24, "orange", 1), (25, "orange", 0)],
        8: [(19, "yellow", 3), (20, "orange", 4), (21, "orange", 3), (22, "orange", 2), (23, "orange", 1), (24, "orange", 0)],
        9: [(19, "straw", 4), (20, "yellow", 3), (21, "straw", 4), (22, "moss", 4), (23, "moss", 3), (24, "orange", 0)],
        10: [(19, "moss", 4), (20, "moss", 4), (21, "moss", 3), (22, "moss", 2), (23, "moss", 1)],
    }
    paint_rows(wedge_4)

    # Wedge 3 (Center hero wedge, tallest apex at y=0)
    wedge_3 = {
        0: [(15, "yellow", 0), (16, "yellow", 0)],
        1: [(14, "yellow", 0), (15, "yellow", 5), (16, "yellow", 4), (17, "orange", 0)],
        2: [(14, "yellow", 0), (15, "yellow", 5), (16, "orange", 5), (17, "orange", 0)],
        3: [(13, "yellow", 0), (14, "yellow", 5), (15, "yellow", 4), (16, "orange", 4), (17, "orange", 3), (18, "orange", 0)],
        4: [(13, "yellow", 0), (14, "yellow", 4), (15, "yellow", 4), (16, "orange", 4), (17, "orange", 3), (18, "orange", 0)],
        5: [(12, "yellow", 0), (13, "yellow", 4), (14, "yellow", 4), (15, "orange", 4), (16, "orange", 2), (17, "orange", 4), (18, "orange", 1), (19, "orange", 0)],
        6: [(12, "yellow", 0), (13, "yellow", 4), (14, "orange", 4), (15, "orange", 4), (16, "orange", 2), (17, "orange", 3), (18, "orange", 1), (19, "orange", 0)],
        7: [(12, "yellow", 0), (13, "yellow", 3), (14, "orange", 4), (15, "orange", 3), (16, "orange", 3), (17, "orange", 2), (18, "orange", 1), (19, "orange", 0)],
        8: [(12, "yellow", 0), (13, "yellow", 3), (14, "orange", 4), (15, "orange", 4), (16, "orange", 3), (17, "orange", 2), (18, "orange", 1), (19, "orange", 0)],
        9: [(12, "yellow", 0), (13, "straw", 4), (14, "yellow", 3), (15, "orange", 4), (16, "yellow", 3), (17, "straw", 4), (18, "orange", 1), (19, "orange", 0)],
        10: [(12, "yellow", 0), (13, "moss", 4), (14, "straw", 4), (15, "straw", 4), (16, "moss", 4), (17, "moss", 3), (18, "moss", 2), (19, "orange", 0)],
    }
    paint_rows(wedge_3)

    # 4. Shallow woven palm tray green front rim & curved front wall (y=10..14)
    # Raised outer ends of the boat-shaped palm tray rim at y=10
    pset(img, 2, 10, col("foliage", 6))
    pset(img, 3, 10, col("foliage", 5))
    pset(img, 28, 10, col("foliage", 4))
    pset(img, 29, 10, col("foliage", 3))

    # Continuous green front rim lip across y=11
    pset(img, 1, 11, col("foliage", 0))
    pset(img, 2, 11, col("foliage", 4))
    pset(img, 3, 11, col("foliage", 6))
    pset(img, 4, 11, col("foliage", 6))
    for x in range(5, 27):
        if x <= 13:
            pset(img, x, 11, col("foliage", 6) if x % 3 != 0 else col("foliage", 5))
        elif x <= 21:
            pset(img, x, 11, col("foliage", 5))
        else:
            pset(img, x, 11, col("foliage", 4))
    pset(img, 27, 11, col("foliage", 4))
    pset(img, 28, 11, col("foliage", 3))
    pset(img, 29, 11, col("foliage", 2))
    pset(img, 30, 11, col("foliage", 0))

    # Plaited palm-frond front face (y=12..13)
    pset(img, 2, 12, col("foliage", 0))
    for x in range(3, 29):
        if x <= 9:
            idx = 5 if (x % 2 == 1) else 3
        elif x <= 17:
            idx = 4 if (x % 2 == 1) else 3
        elif x <= 24:
            idx = 3 if (x % 2 == 1) else 2
        else:
            idx = 2 if (x % 2 == 1) else 1
        pset(img, x, 12, col("foliage", idx))
    pset(img, 29, 12, col("foliage", 0))

    pset(img, 3, 13, col("foliage", 0))
    pset(img, 4, 13, col("foliage", 0))
    for x in range(5, 27):
        if x <= 15:
            idx = 3 if (x % 2 == 0) else 2
        else:
            idx = 2 if (x % 2 == 0) else 1
        pset(img, x, 13, col("foliage", idx))
    pset(img, 27, 13, col("foliage", 0))
    pset(img, 28, 13, col("foliage", 0))

    # Crisp dark green bottom tray outline
    hspan(img, 5, 26, 14, col("foliage", 0))

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python generate_sprites.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-sandstone-beetle-wing-bench", (48, 32), draw_sandstone_beetle_wing_bench()),
        ("fa-caravan-fig-leaf-coffer", (32, 32), draw_caravan_fig_leaf_coffer()),
        ("fa-sun-dried-melon-fan", (32, 16), draw_sun_dried_melon_fan()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()