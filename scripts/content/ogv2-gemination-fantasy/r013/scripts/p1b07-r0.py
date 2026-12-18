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


RAMP_RGBA: dict[str, list[tuple[int, int, int, int]]] = {
    name: [(*hex_to_rgb(c), 255) for c in cols]
    for name, cols in PALETTE.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    hex_to_rgb(c) for cols in PALETTE.values() for c in cols
}


def px(img: Image.Image, x: int, y: int, ramp: str, idx: int) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), RAMP_RGBA[ramp][idx])


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB ({r}, {g}, {b}) at ({x}, {y})"
                )


def draw_ribbon_bolster() -> Image.Image:
    """32x16: Moss-green floor cushion curling up at one end like a fern frond,
    gold spiral on exposed curl, pale piping along flat front edge."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Ground contact shadow (opaque dark ramp pixels)
    draw.rectangle([3, 14, 29, 15], fill=RAMP_RGBA["pavement"][0])
    draw.rectangle([4, 14, 28, 15], fill=RAMP_RGBA["asphalt"][0])
    px(img, 2, 14, "pavement", 0)
    px(img, 3, 15, "pavement", 0)
    px(img, 28, 15, "pavement", 0)

    # 2. Cushion silhouette bounds per column (watertight moss[0] shell + interior fill)
    col_bounds: dict[int, tuple[int, int]] = {
        1: (8, 11),
        2: (6, 13),
    }
    for x in range(3, 18):
        col_bounds[x] = (5, 14)
    col_bounds[18] = (4, 14)
    col_bounds[19] = (3, 14)
    col_bounds[20] = (2, 14)
    for x in range(21, 27):
        col_bounds[x] = (1, 14)
    col_bounds[27] = (2, 13)
    col_bounds[28] = (2, 13)
    col_bounds[29] = (3, 12)
    col_bounds[30] = (5, 10)

    in_mask = {
        (x, y)
        for x, (y0, y1) in col_bounds.items()
        for y in range(y0, y1 + 1)
    }

    # Base interior fill before fine details
    for (x, y) in in_mask:
        is_edge = any(
            (x + dx, y + dy) not in in_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            px(img, x, y, "moss", 0)
        else:
            # Flat cushion top plane & front face (x <= 19)
            if x <= 19:
                if y <= 6:
                    px(img, x, y, "moss", 5 if x <= 12 else 4)
                elif y == 7:
                    px(img, x, y, "moss", 5 if x <= 7 else 4)
                elif y == 8:
                    px(img, x, y, "moss", 4 if x <= 11 else 3)
                elif y == 9:
                    px(img, x, y, "moss", 3 if x <= 14 else 2)
                elif y == 11:
                    px(img, x, y, "moss", 2 if x <= 14 else 1)
                else:
                    px(img, x, y, "moss", 2 if (y == 12 and x <= 10) else 1)
            else:
                # 3D rolled frond top plane & exposed front curl face
                if y <= 2:
                    px(img, x, y, "moss", 5 if x <= 24 else 4)
                elif y == 3:
                    px(img, x, y, "moss", 5 if x <= 22 else (4 if x <= 25 else 3))
                elif y <= 6:
                    px(img, x, y, "moss", 3 if x <= 24 else 2)
                else:
                    px(img, x, y, "moss", 2 if x <= 24 else 1)

    # 3. Plush tufts & subtle bolster folds on the flat cushion top/front
    px(img, 2, 8, "moss", 4)
    px(img, 2, 9, "moss", 3)
    px(img, 7, 6, "moss", 4)
    px(img, 11, 6, "moss", 4)
    # Tufted upholstery dimples on 3/4 top plane
    px(img, 8, 7, "moss", 2)
    px(img, 9, 7, "moss", 5)
    px(img, 14, 7, "moss", 2)
    px(img, 15, 7, "moss", 5)
    # Matching gentle pleats on front face
    px(img, 8, 11, "moss", 1)
    px(img, 9, 11, "moss", 3)
    px(img, 14, 11, "moss", 1)
    px(img, 15, 11, "moss", 2)

    # 3D fern-frond roll separation crease (divides 3/4 top cylinder arch from front curl face)
    for cx, cy, idx in [
        (20, 4, 4), (21, 3, 5), (22, 2, 5), (24, 2, 5),
        (20, 6, 1), (20, 7, 1), (20, 8, 1), (20, 9, 2),
        (21, 5, 2), (22, 4, 2), (23, 3, 4), (27, 3, 3), (28, 4, 2),
    ]:
        px(img, cx, cy, "moss", idx)

    # Deep spiral channel shading inside exposed curl face
    for sx, sy in [
        (23, 8), (23, 9), (24, 8), (24, 9), (25, 8), (25, 9),
        (27, 8), (27, 9), (27, 10), (28, 8), (28, 9), (28, 10),
        (24, 11), (25, 11), (26, 11), (24, 12), (25, 12),
    ]:
        px(img, sx, sy, "moss", 1)

    # 4. Pale piping along the flat front edge (y = 10, sweeping from x = 2 to x = 20)
    px(img, 2, 10, "cream", 3)
    for x in range(3, 10):
        px(img, x, 10, "cream", 6)
    for x in range(10, 16):
        px(img, x, 10, "cream", 5)
    for x in range(16, 19):
        px(img, x, 10, "cream", 4)
    px(img, 19, 10, "cream", 3)
    px(img, 20, 11, "cream", 3)

    # 5. Gold spiral on the exposed front face of the fern-frond curl
    gold_spiral = [
        # Outer-lower sweep continuing from front edge into coil
        (21, 11, 3), (22, 12, 3), (23, 13, 2), (24, 13, 2),
        (25, 13, 2), (26, 13, 1), (27, 12, 2),
        # Outer-right climb
        (28, 11, 2), (29, 10, 2), (29, 9, 2), (29, 8, 3),
        (29, 7, 3), (28, 6, 3), (28, 5, 4),
        # Upper arch
        (27, 4, 4), (26, 4, 5), (25, 4, 5), (24, 4, 5), (23, 5, 5),
        # Inner-left descent
        (22, 6, 4), (22, 7, 4), (22, 8, 4), (22, 9, 3),
        # Inner-bottom turn
        (23, 10, 3), (24, 10, 2), (25, 10, 2),
        # Inner-right rise into bright golden fiddlehead heart
        (26, 9, 3), (26, 8, 4), (26, 7, 4),
        (25, 6, 5), (24, 7, 5), (25, 7, 4),
    ]
    for gx, gy, gidx in gold_spiral:
        px(img, gx, gy, "yellow", gidx)

    return img


def draw_resin_tap() -> Image.Image:
    """32x32: Squat silver-barked stump with amber rings on cut top, wide folded-leaf
    spout draining golden resin into a hollow nut shell at its foot."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Ground contact shadows under stump roots & nut shell
    for y in range(21, 31):
        for x in range(1, 31):
            d_stump = math.hypot((x - 12.0) / 11.4, (y - 25.0) / 3.6)
            d_nut = math.hypot((x - 23.2) / 6.8, (y - 28.2) / 2.6)
            d = min(d_stump, d_nut)
            if d <= 1.0:
                px(img, x, y, "asphalt" if d < 0.84 else "pavement", 0)

    # 2. Squat silver-barked stump geometry
    top_cx, top_cy = 12.0, 8.5
    top_rx, top_ry = 9.2, 4.6

    stump_mask: set[tuple[int, int]] = set()
    for y in range(3, 28):
        for x in range(1, 25):
            # Cut top ellipse
            if math.hypot((x - top_cx) / top_rx, (y - top_cy) / top_ry) <= 1.0:
                stump_mask.add((x, y))
                continue
            # Squat trunk body with slight waist and flared root buttresses
            if 8 <= y <= 26:
                t = (y - 8.5) / 17.5
                flare = 0.0 if t < 0.4 else ((t - 0.4) / 0.6) ** 1.7
                left_x = 3.0 + 0.5 * math.sin(t * math.pi) - 2.2 * flare
                right_x = 21.0 - 0.5 * math.sin(t * math.pi) + 2.0 * flare
                if left_x <= x <= right_x:
                    # Organic root lobes along base
                    if x <= 6:
                        y_bot = 24.4 + 0.9 * math.sin((x - 1.0) / 5.0 * math.pi)
                    elif x <= 13:
                        y_bot = 24.8 + 1.4 * math.sin((x - 6.5) / 6.5 * math.pi)
                    elif x <= 19:
                        y_bot = 24.6 + 1.4 * math.sin((x - 13.5) / 5.5 * math.pi)
                    else:
                        y_bot = 23.6 + 0.9 * math.sin((x - 19.0) / 4.5 * math.pi)
                    if y <= y_bot:
                        stump_mask.add((x, y))

    # Draw stump outline, silver bark, and amber-ringed cut top
    for (x, y) in stump_mask:
        is_edge = any(
            (x + dx, y + dy) not in stump_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            px(img, x, y, "steel", 0)
            continue

        d_top_outer = math.hypot((x - top_cx) / top_rx, (y - top_cy) / top_ry)
        d_wood = math.hypot((x - top_cx) / 8.0, (y - top_cy) / 3.6)

        if d_wood <= 1.0:
            # Cut wood top surface with concentric amber rings
            lit = (top_cx - x) * 0.6 + (top_cy - y) * 1.1
            if d_wood < 0.23:
                # Amber heartwood core
                px(img, x, y, "orange", 3 if lit >= 0 else 2)
            elif 0.41 <= d_wood <= 0.56:
                # Inner amber growth ring
                if lit > 1.5:
                    px(img, x, y, "orange", 4)
                elif lit >= -1.0:
                    px(img, x, y, "orange", 3)
                else:
                    px(img, x, y, "orange", 2)
            elif 0.74 <= d_wood <= 0.89:
                # Outer amber growth ring
                if lit > 2.0:
                    px(img, x, y, "yellow", 3)
                elif lit >= -1.5:
                    px(img, x, y, "orange", 3)
                else:
                    px(img, x, y, "orange", 2)
            else:
                # Pale elven sapwood
                if lit > 2.2:
                    px(img, x, y, "cream", 6)
                elif lit >= -1.2:
                    px(img, x, y, "cream", 5)
                else:
                    px(img, x, y, "cream", 4)
        elif d_top_outer <= 1.0:
            # Silver bark cambium rim around cut top
            if x < 10:
                px(img, x, y, "coolwhite", 4)
            elif x < 15:
                px(img, x, y, "steel", 5)
            else:
                px(img, x, y, "steel", 3)
        else:
            # Squat trunk silver bark shading + root ridges
            nx = (x - 12.0) / 9.5  # -1 (lit left) to +1 (shaded right)
            base_val = 5.4 - 2.3 * (nx + 0.8)

            # Vertical root clefts & rounded root buttress highlights
            if x in (6, 13) and y >= 15:
                base_val -= 1.6
            elif x in (7, 14) and y >= 17:
                base_val -= 0.9
            elif x in (4, 9, 10, 16) and y >= 16:
                base_val += 0.6

            # Shadow directly beneath cut top front lip
            if d_top_outer <= 1.18 and y > top_cy:
                base_val -= 1.5

            # Cast shadow under the overhanging folded-leaf spout
            if 15 <= x <= 21 and 14 <= y <= 20:
                base_val -= 1.5

            if base_val >= 6.1:
                px(img, x, y, "coolwhite", 4)
            else:
                idx = max(1, min(6, int(round(base_val))))
                px(img, x, y, "steel", idx)

    # Amber heartwood glint & resin tap channel carved into front-right rim
    px(img, 11, 8, "yellow", 5)
    px(img, 12, 8, "orange", 4)
    for rx, ry, r_ramp, r_idx in [
        (17, 10, "orange", 3), (18, 10, "yellow", 4), (19, 10, "orange", 3),
        (18, 11, "yellow", 5), (19, 11, "yellow", 4),
    ]:
        px(img, rx, ry, r_ramp, r_idx)

    # Silver-birch bark lenticels & fissures for unmistakable bark texture
    bark_marks = [
        (5, 14, "steel", 3), (6, 14, "steel", 2), (5, 15, "coolwhite", 4),
        (9, 16, "steel", 2), (10, 16, "steel", 3), (9, 17, "steel", 6),
        (4, 19, "steel", 3), (5, 19, "steel", 2), (4, 20, "coolwhite", 4),
        (11, 20, "steel", 2), (12, 20, "steel", 2), (11, 21, "steel", 5),
        (15, 18, "steel", 1), (16, 18, "steel", 2),
        (8, 23, "steel", 6), (15, 23, "steel", 4),
    ]
    for bx, by, bramp, bidx in bark_marks:
        if (bx, by) in stump_mask:
            px(img, bx, by, bramp, bidx)

    # 3. Wide folded-leaf spout jutting from front-right of stump
    leaf_pixels = [
        # Watertight foliage[0] outer contour of wide folded leaf
        (17, 10, "foliage", 0), (18, 10, "foliage", 0), (19, 10, "foliage", 0),
        (20, 10, "foliage", 0), (21, 11, "foliage", 0), (22, 11, "foliage", 0),
        (23, 12, "foliage", 0), (24, 13, "foliage", 0), (25, 14, "foliage", 0),
        (25, 15, "foliage", 0), (25, 16, "foliage", 0), (25, 17, "foliage", 0),
        (16, 11, "foliage", 0), (15, 12, "foliage", 0), (15, 13, "foliage", 0),
        (15, 14, "foliage", 0), (16, 15, "foliage", 0), (17, 16, "foliage", 0),
        (18, 17, "foliage", 0), (19, 18, "foliage", 0), (20, 18, "foliage", 0),
        (21, 19, "foliage", 0), (22, 18, "foliage", 0),
        # Upper/back folded leaf wing (lit top-left)
        (18, 11, "foliage", 6), (19, 11, "foliage", 6), (20, 11, "foliage", 5),
        (21, 12, "foliage", 5), (22, 12, "foliage", 5), (23, 13, "foliage", 4),
        (24, 14, "foliage", 4), (24, 15, "foliage", 3), (24, 16, "foliage", 3),
        (20, 12, "foliage", 4), (21, 13, "foliage", 4), (22, 13, "foliage", 4),
        (22, 14, "foliage", 3), (23, 14, "foliage", 3), (23, 15, "foliage", 2),
        # Lower/front folded leaf wing (bright curled margin + shaded outer belly)
        (16, 12, "foliage", 5), (17, 13, "foliage", 6), (18, 14, "foliage", 6),
        (19, 15, "foliage", 5), (20, 15, "foliage", 5), (21, 16, "foliage", 5),
        (22, 17, "foliage", 4),
        (16, 13, "foliage", 4), (17, 14, "foliage", 4), (18, 15, "foliage", 4),
        (19, 16, "foliage", 3), (20, 16, "foliage", 3), (21, 17, "foliage", 3),
        (16, 14, "foliage", 2), (17, 15, "foliage", 2), (18, 16, "foliage", 2),
        (19, 17, "foliage", 2), (20, 17, "foliage", 1), (21, 18, "foliage", 1),
        # Golden resin flowing inside the wide folded-leaf trough
        (17, 11, "yellow", 4), (17, 12, "yellow", 5), (18, 12, "yellow", 5),
        (19, 12, "orange", 4), (18, 13, "yellow", 4), (19, 13, "yellow", 5),
        (20, 13, "orange", 3), (19, 14, "yellow", 4), (20, 14, "yellow", 5),
        (21, 14, "orange", 3), (21, 15, "yellow", 5), (22, 15, "orange", 3),
        (22, 16, "yellow", 5), (23, 16, "orange", 3),
        (23, 17, "yellow", 5), (24, 17, "yellow", 4),
    ]
    for lx, ly, lramp, lidx in leaf_pixels:
        px(img, lx, ly, lramp, lidx)

    # 4. Hollow nut shell bowl resting at the foot of the stump (x=16..30, y=22..30)
    nut_mask: set[tuple[int, int]] = set()
    for y in range(22, 31):
        for x in range(16, 31):
            # Top opening ellipse with pointed nut apex on right
            d_open = math.hypot((x - 22.8) / 6.6, (y - 24.4) / 2.3)
            # Rounded bottom walnut/acorn cup bowl
            d_bowl = math.hypot((x - 22.8) / 6.7, (y - 25.0) / 5.0)
            if d_open <= 1.0 or (y >= 24 and d_bowl <= 1.0):
                nut_mask.add((x, y))
    # Sculpted nut apex tip at right end
    nut_mask.add((30, 25))
    nut_mask.add((29, 24))
    nut_mask.add((29, 26))

    for (x, y) in nut_mask:
        is_edge = any(
            (x + dx, y + dy) not in nut_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            px(img, x, y, "wood", 0)
            continue

        d_pool = math.hypot((x - 22.8) / 5.2, (y - 24.3) / 1.45)
        d_rim = math.hypot((x - 22.8) / 6.2, (y - 24.4) / 2.15)

        if d_pool <= 1.0:
            # Golden resin pooled inside hollow nut shell
            if math.hypot(x - 23.3, y - 24.3) <= 1.7:
                px(img, x, y, "yellow", 5)
            elif y <= 24:
                px(img, x, y, "yellow", 4 if x <= 25 else 3)
            else:
                px(img, x, y, "orange", 3)
        elif d_rim <= 1.0 and y <= 26:
            # Woody shell cut rim around opening
            if x <= 21:
                px(img, x, y, "cedar", 5)
            elif x <= 25:
                px(img, x, y, "cedar", 4)
            else:
                px(img, x, y, "wood", 5)
        else:
            # Striated curved brown nut-shell exterior front face
            nx = (x - 17.0) / 11.5
            rib = -0.7 if x in (20, 23, 26) else (0.4 if x in (18, 19, 21) else 0.0)
            shade = 5.6 - 4.2 * nx - 0.5 * (y - 26) + rib
            w_idx = max(1, min(6, int(round(shade))))
            px(img, x, y, "wood", w_idx)

    # 5. Draining golden resin stream pouring from spout tip into hollow nut shell
    resin_stream = [
        (22, 18, "foliage", 0), (23, 18, "yellow", 5), (24, 18, "yellow", 4), (25, 18, "yellow", 0),
        (22, 19, "yellow", 0), (23, 19, "yellow", 5), (24, 19, "orange", 3), (25, 19, "yellow", 0),
        (22, 20, "yellow", 0), (23, 20, "yellow", 4), (24, 20, "orange", 3), (25, 20, "yellow", 0),
        (22, 21, "yellow", 0), (23, 21, "yellow", 5), (24, 21, "yellow", 3), (25, 21, "yellow", 0),
        (22, 22, "yellow", 0), (23, 22, "yellow", 5), (24, 22, "orange", 3), (25, 22, "yellow", 0),
        (23, 23, "yellow", 5), (24, 23, "yellow", 4),
        # Concentric golden splash highlight where stream meets the nut pool
        (21, 24, "yellow", 4), (22, 24, "yellow", 5), (23, 24, "yellow", 5),
        (24, 24, "yellow", 4), (25, 24, "yellow", 5),
        (23, 25, "yellow", 5), (24, 25, "yellow", 4),
    ]
    for sx, sy, sramp, sidx in resin_stream:
        px(img, sx, sy, sramp, sidx)

    return img


def draw_gong_disc() -> Image.Image:
    """32x48: Round blue-bronze gong standing upright in a forked ivory floor mount,
    beaten gold boss projecting from its face, bright crescent along one rim."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow beneath the ivory floor mount
    for y in range(39, 47):
        for x in range(2, 30):
            d = math.hypot((x - 15.5) / 13.0, (y - 42.8) / 3.6)
            if d <= 1.0:
                px(img, x, y, "asphalt" if d < 0.86 else "pavement", 0)

    # 2. Forked ivory floor mount — Part A: 3/4 oval floor plinth (y=33..45)
    plinth_mask: set[tuple[int, int]] = set()
    for y in range(33, 46):
        for x in range(3, 29):
            d_top = math.hypot((x - 15.5) / 12.0, (y - 37.5) / 4.2)
            d_bot = math.hypot((x - 15.5) / 12.0, (y - 40.5) / 4.2)
            if d_top <= 1.0 or d_bot <= 1.0 or (37.5 <= y <= 40.5 and abs(x - 15.5) <= 12.0):
                plinth_mask.add((x, y))

    for (x, y) in plinth_mask:
        is_edge = any(
            (x + dx, y + dy) not in plinth_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            px(img, x, y, "cream", 0)
            continue

        d_top_table = math.hypot((x - 15.5) / 11.1, (y - 37.4) / 3.4)
        if d_top_table <= 1.0:
            # Broad 3/4 top plane of the carved ivory floor mount
            lit = (15.5 - x) * 0.55 + (37.4 - y) * 1.1
            if 0.62 <= d_top_table <= 0.76:
                # Carved concentric elven relief groove
                px(img, x, y, "cream", 4 if lit > 1.5 else (3 if lit >= -1.5 else 2))
            else:
                if lit > 3.0:
                    px(img, x, y, "cream", 6)
                elif lit >= -1.5:
                    px(img, x, y, "cream", 5)
                elif lit >= -5.0:
                    px(img, x, y, "cream", 4)
                else:
                    px(img, x, y, "cream", 3)
        else:
            # Front vertical thickness face of the ivory floor plinth
            nx = (x - 15.5) / 11.5
            if nx < -0.35:
                px(img, x, y, "cream", 4 if y <= 41 else 3)
            elif nx < 0.25:
                px(img, x, y, "cream", 3 if y <= 41 else 2)
            else:
                px(img, x, y, "cream", 2 if y <= 40 else 1)

    # 3. Forked ivory floor mount — Part B: Central stem & U-fork cradle horns
    fork_mask: set[tuple[int, int]] = set()
    # Central pedestal collar rising out of floor plinth top
    for y in range(31, 38):
        for x in range(11, 21):
            if math.hypot((x - 15.5) / 4.3, (y - 35.0) / 2.3) <= 1.0 or (32 <= y <= 35 and 12 <= x <= 19):
                fork_mask.add((x, y))

    # Sweeping U-arch beneath the gong (y=24..34)
    for step in range(81):
        ang = math.pi * (step / 80.0)  # 0 (right) to pi (left)
        cx = 15.5 + 13.0 * math.cos(ang)
        cy = 24.0 + 7.6 * math.sin(ang)
        for y in range(22, 36):
            for x in range(1, 31):
                if math.hypot(x - cx, y - cy) <= 1.75:
                    fork_mask.add((x, y))

    # Vertical ivory fork horns (y=12..25) + flared 3/4 top finials (y=11..14)
    for y in range(13, 25):
        for x in (1, 2, 3, 4, 27, 28, 29, 30):
            fork_mask.add((x, y))
    for y, xs in [
        (11, (2, 3, 4, 27, 28, 29)),
        (12, (1, 2, 3, 4, 5, 26, 27, 28, 29, 30)),
        (13, (1, 2, 3, 4, 5, 26, 27, 28, 29, 30)),
    ]:
        for x in xs:
            fork_mask.add((x, y))

    for (x, y) in fork_mask:
        is_edge = any(
            (x + dx, y + dy) not in fork_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            # Smooth transition where stem meets top table of floor plinth
            if y >= 36 and 12 <= x <= 19:
                px(img, x, y, "cream", 2 if x >= 16 else 3)
            else:
                px(img, x, y, "cream", 0)
            continue

        if y == 12:
            # 3/4 top planes of twin ivory fork tips
            if x <= 5:
                px(img, x, y, "cream", 6 if x <= 3 else 5)
            else:
                px(img, x, y, "cream", 6 if x == 27 else (5 if x == 28 else 4))
        elif x <= 5 and y <= 25:
            # Left vertical ivory horn
            px(img, x, y, "cream", 6 if (x == 2 and y <= 19) else (5 if x == 2 else 4))
        elif x >= 26 and y <= 25:
            # Right vertical ivory horn (lit on left-facing inner curve, shaded right)
            px(img, x, y, "cream", 4 if x <= 28 else (3 if y <= 18 else 2))
        else:
            # Lower U-cradle arch & central stem (bright upward-facing inner saddle)
            has_top_outline = (x, y - 1) in fork_mask and any(
                (x + dx, y - 1 + dy) not in fork_mask
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if has_top_outline and y <= 32:
                px(img, x, y, "cream", 6 if x <= 15 else 5)
            elif y <= 31:
                px(img, x, y, "cream", 5 if x <= 14 else (4 if x <= 21 else 3))
            else:
                px(img, x, y, "cream", 4 if x <= 12 else (3 if x <= 18 else 2))

    # 4. Upright round blue-bronze gong (3/4 top thickness + round front disc)
    gong_cx = 15.5
    top_cy, front_cy = 14.5, 17.0
    gong_r = 9.8

    gong_mask: set[tuple[int, int]] = set()
    for y in range(4, 28):
        for x in range(6, 26):
            in_top = math.hypot(x - gong_cx, y - top_cy) <= gong_r
            in_front = math.hypot(x - gong_cx, y - front_cy) <= gong_r
            in_bridge = (top_cy <= y <= front_cy) and (abs(x - gong_cx) <= gong_r)
            if in_top or in_front or in_bridge:
                gong_mask.add((x, y))

    for (x, y) in gong_mask:
        is_edge = any(
            (x + dx, y + dy) not in gong_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            px(img, x, y, "glass", 0)
            continue

        dx = x - gong_cx
        dy = y - front_cy
        r_front = math.hypot(dx, dy)

        if r_front > gong_r - 0.9:
            # Visible 3/4 top cylindrical rim plane above the front gong face
            if x <= 13:
                px(img, x, y, "glass", 5)
            elif x <= 16:
                px(img, x, y, "teal", 4)
            elif x <= 19:
                px(img, x, y, "glass", 4)
            elif x <= 22:
                px(img, x, y, "glass", 3)
            else:
                px(img, x, y, "glass", 2)
        elif r_front >= gong_r - 1.85 and y < front_cy - 2.0:
            # Crisp beveled top-front metallic rim catchlight
            if x <= 15:
                px(img, x, y, "glass", 5 if x <= 12 else 4)
            elif x <= 19:
                px(img, x, y, "teal", 3)
            else:
                px(img, x, y, "glass", 2)
        else:
            # Hammered blue-bronze front disc face
            lit = (-0.65 * dx - 0.75 * dy) / 9.0
            sheen = 0.25 if abs(dx - dy) < 2.4 else 0.0
            lathe = 0.12 if (int(round(r_front)) % 2 == 0) else -0.08
            val = lit + sheen + lathe

            # Subtle metallic bounce reflection inside bottom-right rim
            if 7.3 <= r_front <= 8.6 and dx > 1.0 and dy > 1.0:
                px(img, x, y, "glass", 3 if dx + dy < 9.5 else 2)
            elif val > 0.58:
                px(img, x, y, "glass", 5 if (x + y) % 3 == 0 else 4)
            elif val > 0.22:
                px(img, x, y, "teal" if (x + y) % 2 == 0 else "glass", 3 if (x + y) % 2 == 0 else 4)
            elif val > -0.15:
                px(img, x, y, "glass" if (x * 3 + y) % 2 == 0 else "teal", 3 if (x * 3 + y) % 2 == 0 else 2)
            elif val > -0.52:
                px(img, x, y, "glass", 2)
            else:
                px(img, x, y, "glass", 1)

    # 5. Bright crescent gleaming along the left / upper-left rim of the gong
    bright_crescent = [
        (12, 9, "glass", 5), (11, 9, "glass", 6),
        (10, 10, "glass", 6), (11, 10, "teal", 5),
        (9, 11, "glass", 6), (10, 11, "glass", 6),
        (8, 12, "glass", 6), (9, 12, "glass", 6),
        (8, 13, "glass", 6), (9, 13, "teal", 5),
        (7, 14, "glass", 5), (8, 14, "glass", 6), (9, 14, "teal", 4),
        (7, 15, "glass", 6), (8, 15, "glass", 6),
        (7, 16, "glass", 6), (8, 16, "glass", 6),
        (7, 17, "glass", 6), (8, 17, "glass", 6),
        (7, 18, "glass", 6), (8, 18, "teal", 5),
        (7, 19, "glass", 5), (8, 19, "glass", 6),
        (8, 20, "glass", 6), (9, 20, "teal", 5),
        (8, 21, "glass", 6), (9, 21, "teal", 4),
        (9, 22, "glass", 6),
        (10, 23, "glass", 5),
    ]
    for cx, cy, cramp, cidx in bright_crescent:
        px(img, cx, cy, cramp, cidx)

    # 6. Golden suspension pins/brackets holding the gong in the ivory fork
    suspension_pins = [
        # Left suspension pin
        (4, 15, "yellow", 0), (5, 15, "yellow", 0), (6, 15, "yellow", 0),
        (4, 16, "yellow", 4), (5, 16, "yellow", 5), (6, 16, "yellow", 3),
        (4, 17, "yellow", 0), (5, 17, "yellow", 1), (6, 17, "yellow", 0),
        # Right suspension pin
        (25, 15, "yellow", 0), (26, 15, "yellow", 0), (27, 15, "yellow", 0),
        (25, 16, "yellow", 4), (26, 16, "yellow", 3), (27, 16, "yellow", 2),
        (25, 17, "yellow", 0), (26, 17, "yellow", 1), (27, 17, "yellow", 0),
    ]
    for sx, sy, sramp, sidx in suspension_pins:
        px(img, sx, sy, sramp, sidx)

    # 7. Cast shadow + projecting beaten gold boss on the gong's center face
    for y in range(18, 24):
        for x in range(13, 21):
            if math.hypot(x - 16.4, y - 19.3) <= 3.9 and (x, y) in gong_mask:
                px(img, x, y, "glass", 0 if y <= 21 and x <= 18 else 1)

    # 8x8 octo-circle beaten gold boss with hammered facets (x=12..19, y=14..21)
    boss_rows: list[tuple[int, int, list[tuple[str, int]]]] = [
        (14, 14, [("yellow", 0), ("yellow", 0), ("yellow", 0), ("yellow", 0)]),
        (15, 13, [("yellow", 0), ("yellow", 5), ("yellow", 5), ("yellow", 4), ("yellow", 3), ("yellow", 0)]),
        (16, 12, [("yellow", 0), ("yellow", 5), ("yellow", 4), ("yellow", 5), ("orange", 3), ("yellow", 4), ("yellow", 2), ("yellow", 0)]),
        (17, 12, [("yellow", 0), ("yellow", 4), ("orange", 3), ("yellow", 4), ("yellow", 5), ("yellow", 3), ("yellow", 2), ("yellow", 0)]),
        (18, 12, [("yellow", 0), ("yellow", 3), ("yellow", 4), ("yellow", 3), ("orange", 3), ("yellow", 2), ("yellow", 1), ("yellow", 0)]),
        (19, 12, [("yellow", 0), ("yellow", 2), ("yellow", 3), ("yellow", 2), ("yellow", 2), ("yellow", 1), ("yellow", 1), ("yellow", 0)]),
        (20, 13, [("yellow", 0), ("yellow", 1), ("yellow", 2), ("yellow", 1), ("yellow", 1), ("yellow", 0)]),
        (21, 14, [("yellow", 0), ("yellow", 0), ("yellow", 0), ("yellow", 0)]),
    ]
    for by, start_x, cols in boss_rows:
        for offset, (bramp, bidx) in enumerate(cols):
            px(img, start_x + offset, by, bramp, bidx)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-ribbon-bolster", (32, 16), draw_ribbon_bolster()),
        ("fa-elven-resin-tap", (32, 32), draw_resin_tap()),
        ("fa-elven-gong-disc", (32, 48), draw_gong_disc()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()