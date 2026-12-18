import math
import os
import random
import sys
from pathlib import Path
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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def col(ramp, idx):
    return PAL[ramp][idx]


def put(img, x, y, rgba):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def hline(img, x0, x1, y, rgba):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(img, x, y, rgba)


def vline(img, x, y0, y1, rgba):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(img, x, y, rgba)


def frect(img, x0, y0, x1, y1, rgba):
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, rgba)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.size[1]):
        for x in range(img.size[0]):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{sprite_id}: invalid palette RGB {(r, g, b)} at ({x}, {y})")


def draw_flipper_sled():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadows under both diving-fin runners and sled center overhang
    hline(img, 3, 20, 29, col("asphalt", 0))
    hline(img, 5, 18, 30, col("asphalt", 0))
    put(img, 4, 30, col("pavement", 0))
    put(img, 19, 30, col("pavement", 0))
    put(img, 2, 28, col("pavement", 0))
    put(img, 21, 28, col("pavement", 0))

    hline(img, 27, 44, 29, col("asphalt", 0))
    hline(img, 29, 42, 30, col("asphalt", 0))
    put(img, 28, 30, col("pavement", 0))
    put(img, 43, 30, col("pavement", 0))
    put(img, 26, 28, col("pavement", 0))
    put(img, 45, 28, col("pavement", 0))

    # Deep ground shadow under central span right below front crossbeam
    hline(img, 18, 29, 17, col("asphalt", 0))
    hline(img, 19, 28, 18, col("pavement", 0))

    # 2. Broad blue diving fins forming the left and right runners
    left_bounds = {
        6: (7, 15),
        7: (6, 16),
        8: (5, 16),
        9: (5, 16),
        10: (4, 17),
        11: (4, 17),
        12: (4, 17),
        13: (4, 18),
        14: (4, 18),
        15: (4, 18),
        16: (3, 19),
        17: (3, 19),
        18: (3, 20),
        19: (3, 20),
        20: (3, 20),
        21: (2, 20),
        22: (2, 20),
        23: (2, 20),
        24: (2, 21),
        25: (2, 21),
        26: (2, 21),
        27: (2, 21),
    }

    def paint_fin(is_right):
        for y, (lx0, lx1) in left_bounds.items():
            if not is_right:
                x0, x1 = lx0, lx1
            else:
                x0, x1 = 47 - lx1, 47 - lx0

            if y == 6:
                hline(img, x0, x1, y, col("blue", 0))
                continue

            for x in range(x0, x1 + 1):
                if x == x0 or x == x1:
                    put(img, x, y, col("blue", 0))
                    continue

                d_left = x - x0
                d_right = x1 - x
                mid = (x0 + x1) // 2

                # Thick raised outer side-rails of the broad flipper blade
                if d_left <= 2:
                    if not is_right:
                        shade = 5 if (d_left == 1 and 12 <= y <= 25) else 4
                    else:
                        shade = 4 if (d_left == 1 and 15 <= y <= 25) else 3
                    put(img, x, y, col("blue", shade))
                elif d_right <= 2:
                    shade = 3 if (d_right == 2 and not is_right) else 2
                    put(img, x, y, col("blue", shade))
                elif abs(x - mid) <= (1 if y >= 24 else 0):
                    # Central stabilizer rib along the broad webbed fin blade
                    shade = 4 if (x <= mid and not is_right) else 3
                    put(img, x, y, col("blue", shade))
                else:
                    # Recessed webbed membrane channels between the ribs
                    if x < mid:
                        shade = 3 if (y >= 24 and not is_right) else 2
                    else:
                        shade = 2 if y >= 25 else 1
                    put(img, x, y, col("blue", shade))

        # Scalloped twin-rail + central-rib webbed front tip at y=28..29
        if not is_right:
            # Left rail tip, central rib lobe, inner rail tip
            put(img, 3, 28, col("blue", 0))
            put(img, 4, 28, col("blue", 4))
            put(img, 5, 28, col("blue", 3))
            put(img, 6, 28, col("blue", 0))
            hline(img, 7, 10, 28, col("blue", 0))
            put(img, 11, 28, col("blue", 4))
            put(img, 12, 28, col("blue", 3))
            hline(img, 13, 16, 28, col("blue", 0))
            put(img, 17, 28, col("blue", 0))
            put(img, 18, 28, col("blue", 3))
            put(img, 19, 28, col("blue", 2))
            put(img, 20, 28, col("blue", 0))
            hline(img, 4, 5, 29, col("blue", 0))
            hline(img, 11, 12, 29, col("blue", 0))
            hline(img, 18, 19, 29, col("blue", 0))
        else:
            put(img, 27, 28, col("blue", 0))
            put(img, 28, 28, col("blue", 3))
            put(img, 29, 28, col("blue", 2))
            put(img, 30, 28, col("blue", 0))
            hline(img, 31, 34, 28, col("blue", 0))
            put(img, 35, 28, col("blue", 3))
            put(img, 36, 28, col("blue", 2))
            hline(img, 37, 40, 28, col("blue", 0))
            put(img, 41, 28, col("blue", 0))
            put(img, 42, 28, col("blue", 2))
            put(img, 43, 28, col("blue", 1))
            put(img, 44, 28, col("blue", 0))
            hline(img, 28, 29, 29, col("blue", 0))
            hline(img, 35, 36, 29, col("blue", 0))
            hline(img, 42, 43, 29, col("blue", 0))

        # 3D molded open-toe foot pocket facing straight forward below the slatted bed
        px0 = 8 if not is_right else 30
        px1 = 17 if not is_right else 39

        # Upper domed hood of the toe pocket (y=17..19)
        hline(img, px0 + 1, px1 - 1, 17, col("blue", 1))
        for x in range(px0, px1 + 1):
            if x == px0 or x == px1:
                put(img, x, 18, col("blue", 0))
                put(img, x, 19, col("blue", 0))
            else:
                rel = x - px0
                if rel <= 3:
                    put(img, x, 18, col("blue", 5 if not is_right else 4))
                    put(img, x, 19, col("blue", 4))
                elif rel <= 6:
                    put(img, x, 18, col("blue", 4 if not is_right else 3))
                    put(img, x, 19, col("blue", 3))
                else:
                    put(img, x, 18, col("blue", 2))
                    put(img, x, 19, col("blue", 2))

        # Forward-facing open-toe arch cavity (y=20..22) and threshold lip (y=23)
        for y in range(20, 23):
            put(img, px0, y, col("blue", 0))
            put(img, px0 + 1, y, col("blue", 4 if y < 22 else 3))
            put(img, px1 - 1, y, col("blue", 2 if y < 22 else 1))
            put(img, px1, y, col("blue", 0))
            for x in range(px0 + 2, px1 - 1):
                # Deep dark cavity inside the open-toe pocket
                if y == 20:
                    put(img, x, y, col("navy", 0))
                elif y == 21:
                    put(img, x, y, col("navy", 0 if x < px1 - 2 else 1))
                else:
                    put(img, x, y, col("blue", 0))

        # Bottom molded rim where toe pocket meets the broad webbed blade
        put(img, px0 + 1, 23, col("blue", 0))
        hline(img, px0 + 2, px0 + 4, 23, col("blue", 3))
        hline(img, px0 + 5, px1 - 2, 23, col("blue", 2))
        put(img, px1 - 1, 23, col("blue", 0))

    paint_fin(False)
    paint_fin(True)

    # 3. Sturdy oak riser skids clamping the low sled bed onto the two diving fins
    for rx0, rx1, is_r in [(9, 16, False), (31, 38, True)]:
        for y in (16, 17):
            put(img, rx0, y, col("wood", 0))
            put(img, rx1, y, col("wood", 0))
            for x in range(rx0 + 1, rx1):
                if y == 16:
                    put(img, x, y, col("wood", 1))
                else:
                    shade = 3 if (x - rx0 <= 3 and not is_r) else 2
                    put(img, x, y, col("wood", shade))

    # 4. Low oak cargo sled: underlying crossbeams + slatted oak top bed + front face
    # Outer dark wood outline of bed (x=6..41, y=2..15) with chamfered top corners
    hline(img, 7, 40, 2, col("wood", 0))
    vline(img, 6, 3, 15, col("wood", 0))
    vline(img, 41, 3, 15, col("wood", 0))
    hline(img, 7, 40, 16, col("wood", 0))

    # Back crossbeam (y=3..4) and front crossbeam top (y=12..13) beneath the slats
    frect(img, 9, 3, 38, 4, col("wood", 2))
    frect(img, 9, 12, 38, 13, col("wood", 2))

    # Front vertical face of the front oak crossbeam (y=14..15)
    for x in range(7, 41):
        if x < 20:
            put(img, x, 14, col("wood", 4))
            put(img, x, 15, col("wood", 3))
        elif x < 33:
            put(img, x, 14, col("wood", 3))
            put(img, x, 15, col("wood", 2))
        else:
            put(img, x, 14, col("wood", 2))
            put(img, x, 15, col("wood", 1))

    # Left & right thick oak side-rails (x=7..8 and x=39..40, y=3..13)
    for y in range(3, 14):
        put(img, 7, y, col("cedar", 5) if y < 10 else col("wood", 6))
        put(img, 8, y, col("wood", 5) if y < 12 else col("wood", 6))
        put(img, 39, y, col("wood", 5) if y < 9 else col("wood", 4))
        put(img, 40, y, col("wood", 4) if y < 9 else col("wood", 3))

    # Steel corner bolts on the oak side-rails
    for bx, by in [(7, 4), (7, 12), (40, 4), (40, 12)]:
        put(img, bx, by, col("steel", 5 if bx < 20 else 4))
        put(img, bx + (1 if bx == 7 else -1), by, col("steel", 2))

    # Six longitudinal oak cargo slats (y=3..13) separated by 1px open slat gaps
    slats = [(9, 12), (14, 17), (19, 23), (25, 29), (31, 34), (36, 38)]
    gaps = [13, 18, 24, 30, 35]

    for gx in gaps:
        # Crossbeam dark notch at back/front and glimpse of runner/shadow in middle
        put(img, gx, 3, col("wood", 0))
        put(img, gx, 4, col("wood", 1))
        put(img, gx, 12, col("wood", 1))
        put(img, gx, 13, col("wood", 0))
        for y in range(5, 12):
            if gx == 24:
                put(img, gx, y, col("asphalt", 0))
            else:
                put(img, gx, y, col("blue", 1 if y > 7 else 0))

    for si, (sx0, sx1) in enumerate(slats):
        for y in range(3, 14):
            for x in range(sx0, sx1 + 1):
                if y == 13:
                    # Bright front slat end-grain overhang
                    shade_col = col("cedar", 5) if (x == sx0 and si < 4) else col("wood", 6 if si < 4 else 5)
                    put(img, x, y, shade_col)
                elif x == sx0:
                    # Left edge of each slat catches top-left light
                    put(img, x, y, col("cedar", 5) if (y < 8 and si < 3) else col("wood", 6 if si < 5 else 5))
                elif x == sx1:
                    # Right bevel of each slat
                    put(img, x, y, col("wood", 4 if si < 4 else 3))
                else:
                    # Oak plank grain body
                    grain = ((x * 3 + y * 5 + si) % 7 == 0)
                    if grain:
                        put(img, x, y, col("wood", 4))
                    else:
                        put(img, x, y, col("wood", 5 if si < 4 else 4))

        # Slat fastener pegs at back (y=4) and front (y=11)
        mid_x = (sx0 + sx1) // 2
        put(img, mid_x, 4, col("wood", 2))
        put(img, mid_x, 11, col("wood", 2))

    # Draw subtle slat-end shadow dots along y=14 directly beneath slat gaps
    draw.point([(gx, 14) for gx in gaps], fill=col("wood", 1))

    return img


def draw_wave_rocker():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    board_seams = {7, 10, 13, 16, 19, 22, 25}

    # 1. Ground contact shadow under the curved broad rocker belly
    hline(img, 10, 21, 30, col("asphalt", 0))
    put(img, 8, 29, col("pavement", 0))
    put(img, 9, 29, col("asphalt", 0))
    put(img, 9, 30, col("pavement", 0))
    put(img, 22, 29, col("asphalt", 0))
    put(img, 23, 29, col("pavement", 0))
    put(img, 22, 30, col("pavement", 0))

    # 2. Curling wave backrest & side sweeps made of whitewashed boards (y=2..22)
    # Row segments: list of (x0, x1) spans per y so the curling wave hook leaves an open hollow tube
    wave_spans = {
        2: [(11, 18)],
        3: [(8, 22)],
        4: [(7, 24)],
        5: [(6, 25)],
        6: [(5, 26)],
        7: [(5, 18), (22, 26)],
        8: [(4, 18), (23, 25)],
        9: [(4, 18)],
        10: [(4, 19), (23, 25)],
        11: [(4, 26)],
        12: [(4, 26)],
        13: [(3, 26)],
        14: [(3, 26)],
        15: [(3, 26)],
        16: [(3, 8), (22, 26)],
        17: [(3, 8), (22, 26)],
        18: [(3, 8), (22, 26)],
        19: [(3, 8), (22, 27)],
        20: [(3, 8), (22, 28)],
        21: [(4, 8), (22, 28)],
        22: [(4, 8), (22, 28)],
    }

    # Helper to test if (x, y) is inside wave/rocker board structure
    rocker_spans = {
        23: (4, 28),
        24: (4, 27),
        25: (5, 27),
        26: (6, 26),
        27: (7, 25),
        28: (9, 23),
        29: (11, 20),
    }

    mask = set()
    for y, spans in wave_spans.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                mask.add((x, y))
    for y, (x0, x1) in rocker_spans.items():
        for x in range(x0, x1 + 1):
            mask.add((x, y))

    for (x, y) in sorted(mask):
        is_edge = (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        )
        if is_edge:
            # Top-left lit edges get coolwhite[0], shaded right/bottom edges get concrete[0]
            if (y <= 10 and x <= 20 and (x, y - 1) not in mask) or (x <= 6 and y <= 18 and (x - 1, y) not in mask):
                put(img, x, y, col("coolwhite", 0))
            else:
                put(img, x, y, col("concrete", 0))
            continue

        # 3/4 top bevel plane along the curling wave crest (y=3..6) and left/right armrests
        if y <= 4 or (y == 5 and x <= 22) or (y == 6 and x <= 8):
            if x in board_seams:
                put(img, x, y, col("white", 3))
            else:
                put(img, x, y, col("white", 6 if x <= 19 else 5))
        elif y == 7 and x >= 23:
            # Frothy curling wave crest tip
            put(img, x, y, col("white", 5 if x == 24 else 4))
        elif 13 <= y <= 21 and x <= 6:
            # Lit 3/4 top-left sweep of the wave wrapping down toward the rocker
            put(img, x, y, col("white", 5 if x <= 5 else 4))
        elif 19 <= y <= 24 and x >= 24:
            # Lower wave curl scroll on the right side of the broad rocker
            if (x, y) in {(26, 21), (25, 22)}:
                put(img, x, y, col("concrete", 1))
            elif y <= 21:
                put(img, x, y, col("white", 5 if x == 25 else 4))
            else:
                put(img, x, y, col("white", 3 if x < 26 else 2))
        elif y >= 23:
            # Broad whitewashed rocker continuing beneath the deep blue seat
            if x in board_seams:
                put(img, x, y, col("white", 1 if y >= 26 else 2))
            elif y == 23:
                # Exposed 3/4 front-top cradle ledge of the broad rocker
                if 9 <= x <= 21:
                    put(img, x, y, col("white", 2))
                else:
                    put(img, x, y, col("white", 5 if x < 9 else 4))
            elif y == 24:
                put(img, x, y, col("white", 5 if x <= 14 else 4))
            elif y == 25:
                if (x + y) % 9 == 0:
                    put(img, x, y, col("concrete", 5))
                else:
                    put(img, x, y, col("white", 4 if x <= 16 else 3))
            elif y == 26:
                put(img, x, y, col("white", 3 if x <= 15 else 2))
            else:
                put(img, x, y, col("white", 2 if x <= 14 else 1))
        else:
            # Vertical whitewashed wave boards behind the seat (y=6..15)
            if x in board_seams:
                put(img, x, y, col("white", 1 if x >= 16 else 2))
            elif (x * 5 + y * 3) % 13 == 0:
                # Subtle weathered timber showing through whitewash
                put(img, x, y, col("concrete", 5))
            else:
                if y <= 7:
                    put(img, x, y, col("white", 5 if x <= 15 else 4))
                elif x <= 12:
                    put(img, x, y, col("white", 4))
                elif x <= 18:
                    put(img, x, y, col("white", 3))
                else:
                    put(img, x, y, col("white", 2))

    # 3. Deep blue seat nestled in front of the curling wave and on top of the broad rocker
    # Seat spans x=7..22, y=13..22: top plane y=14..19, front face y=20..21, outline y=13 & y=22
    hline(img, 8, 21, 13, col("navy", 0))
    hline(img, 8, 21, 22, col("navy", 0))
    vline(img, 7, 14, 21, col("blue", 0))
    vline(img, 22, 14, 21, col("navy", 0))

    # Clearly visible 3/4 top plane of the deep blue seat (y=14..19)
    for y in range(14, 20):
        for x in range(8, 22):
            if y == 19:
                # Front rolled top lip of seat catches top-left light
                if x <= 13:
                    put(img, x, y, col("blue", 4))
                elif x <= 18:
                    put(img, x, y, col("blue", 3))
                else:
                    put(img, x, y, col("blue", 2))
            elif y == 16:
                # Subtle plank/cushion seam across the deep blue seat top plane
                put(img, x, y, col("blue", 2 if x <= 14 else 1))
            else:
                if x <= 12 and y <= 17:
                    put(img, x, y, col("blue", 4 if (x <= 10 and y == 15) else 3))
                elif x <= 18:
                    put(img, x, y, col("blue", 3 if y >= 17 else 2))
                else:
                    put(img, x, y, col("blue", 1))

    # Front vertical thickness of the deep blue seat (y=20..21)
    for y in (20, 21):
        for x in range(8, 22):
            if x <= 11 and y == 20:
                put(img, x, y, col("blue", 2))
            elif x <= 17:
                put(img, x, y, col("blue", 1))
            else:
                put(img, x, y, col("navy", 1))

    return img


def draw_drying_mittens():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under the tarred wooden base
    hline(img, 3, 28, 30, col("asphalt", 0))
    put(img, 2, 29, col("pavement", 0))
    put(img, 29, 29, col("pavement", 0))
    hline(img, 10, 21, 29, col("asphalt", 0))

    # 2. Tarred wooden base in strict 3/4 top-down perspective (x=3..28, y=18..29)
    # Top plane: y=18..24, Front vertical slab + block feet: y=25..29
    hline(img, 4, 27, 18, col("darkwood", 0))
    vline(img, 3, 19, 28, col("darkwood", 0))
    vline(img, 28, 19, 28, col("darkwood", 0))

    # Top plane of tarred wooden base (y=19..24)
    for y in range(19, 25):
        for x in range(4, 28):
            if y == 24:
                # Front bevel edge separating top plane from front slab face
                put(img, x, y, col("darkwood", 4 if x <= 16 else 3))
            elif y == 19:
                # Top-left lit back rim
                put(img, x, y, col("darkwood", 5 if x <= 10 else (4 if x <= 20 else 3)))
            elif y == 21:
                # Tarred plank seam across top deck
                put(img, x, y, col("darkwood", 1))
            else:
                # Pitch-tarred timber deck with subtle tar sheen patches
                if (x in (5, 6) and y == 20):
                    put(img, x, y, col("darkwood", 5))
                elif (7 <= x <= 13 or 18 <= x <= 24) and y in (22, 23):
                    # Dark tar contact ring around standing mitts
                    put(img, x, y, col("darkwood", 1))
                elif (x * 3 + y) % 8 == 0:
                    put(img, x, y, col("asphalt", 1))
                else:
                    put(img, x, y, col("darkwood", 3 if x <= 16 else 2))

    # Front vertical face of tarred wooden base (y=25..27) + outline & block feet (y=28..29)
    for y in range(25, 28):
        for x in range(4, 28):
            if (x in (6, 25)) and y == 26:
                # Iron spike heads on front face
                put(img, x, y, col("asphalt", 3))
            elif y == 25 and x <= 14:
                put(img, x, y, col("darkwood", 3))
            elif x <= 18 and y < 27:
                put(img, x, y, col("darkwood", 2))
            else:
                put(img, x, y, col("darkwood", 1))

    hline(img, 10, 21, 28, col("darkwood", 0))
    # Left and right block skids at y=28..29
    for fx0, fx1 in [(4, 9), (22, 27)]:
        put(img, fx0 - 1 if fx0 == 4 else fx0, 28, col("darkwood", 0))
        for x in range(fx0, fx1 + 1):
            put(img, x, 28, col("darkwood", 2 if x < 15 else 1))
            put(img, x, 29, col("darkwood", 0))
        put(img, 9, 28, col("darkwood", 0))
        put(img, 22, 28, col("darkwood", 0))
    put(img, 3, 29, col("darkwood", 0))
    put(img, 28, 29, col("darkwood", 0))

    # 3. Two broad ochre diving mitts standing cuff-down, thumbs pointing outward
    def paint_mitt(is_right):
        # Main broad mitt body spans 10px width: left x=5..14, right x=17..26
        mx0 = 5 if not is_right else 17
        mx1 = 14 if not is_right else 26

        body_rows = {
            3: (mx0 + 2, mx1 - 2),
            4: (mx0 + 1, mx1 - 1),
            5: (mx0, mx1),
            6: (mx0, mx1),
            7: (mx0, mx1),
            8: (mx0, mx1),
            9: (mx0, mx1),
            10: (mx0, mx1),
            11: (mx0, mx1),
            12: (mx0, mx1),
            13: (mx0, mx1),
            14: (mx0, mx1),
            15: (mx0, mx1),
            16: (mx0, mx1),
            17: (mx0, mx1),
        }

        for y, (bx0, bx1) in body_rows.items():
            if y == 3:
                hline(img, bx0, bx1, y, col("yellow", 0))
                continue
            for x in range(bx0, bx1 + 1):
                if x == bx0 or x == bx1:
                    put(img, x, y, col("yellow", 0))
                    continue

                rel = x - mx0  # 1..8 inside the 10px broad mitt
                # Domed 3/4 top plane of each plump upright mitt (y=4..7)
                if y <= 7:
                    if y == 5 and rel in (2, 3):
                        put(img, x, y, col("yellow", 5))
                    elif rel <= 5 and y <= 6:
                        put(img, x, y, col("yellow", 4))
                    elif rel <= 6:
                        put(img, x, y, col("yellow", 3))
                    else:
                        put(img, x, y, col("yellow", 2))
                else:
                    # Front broad palm face with top-left light and stitched palm grip patch
                    is_seam = (
                        (y == 10 and 3 <= rel <= 6)
                        or (11 <= y <= 14 and rel in (3, 6))
                        or (y == 15 and 3 <= rel <= 6)
                    )
                    if is_seam:
                        put(img, x, y, col("yellow", 1 if rel >= 5 else 2))
                    elif rel <= 2:
                        put(img, x, y, col("yellow", 4 if y <= 10 else 3))
                    elif rel <= 5:
                        put(img, x, y, col("yellow", 3 if y <= 9 else 2))
                    elif rel <= 7:
                        put(img, x, y, col("yellow", 2 if y <= 8 else 1))
                    else:
                        put(img, x, y, col("yellow", 1))

        # Outward-pointing plump thumb (left thumb juts to x=1..5, right thumb juts to x=26..30)
        if not is_right:
            hline(img, 2, 4, 9, col("yellow", 0))
            put(img, 1, 10, col("yellow", 0))
            hline(img, 2, 4, 10, col("yellow", 4))
            put(img, 5, 10, col("yellow", 3))

            put(img, 1, 11, col("yellow", 0))
            hline(img, 2, 3, 11, col("yellow", 4))
            put(img, 4, 11, col("yellow", 3))
            put(img, 5, 11, col("yellow", 2))

            put(img, 1, 12, col("yellow", 0))
            put(img, 2, 12, col("yellow", 3))
            hline(img, 3, 4, 12, col("yellow", 2))
            put(img, 5, 12, col("yellow", 1))  # thumb-join gusset crease

            put(img, 2, 13, col("yellow", 0))
            hline(img, 3, 4, 13, col("yellow", 1))
            put(img, 5, 13, col("yellow", 0))  # lower thumb-armpit fold

            hline(img, 3, 4, 14, col("yellow", 0))
        else:
            hline(img, 27, 29, 9, col("yellow", 0))
            put(img, 26, 10, col("yellow", 2))
            hline(img, 27, 28, 10, col("yellow", 4))
            put(img, 29, 10, col("yellow", 3))
            put(img, 30, 10, col("yellow", 0))

            put(img, 26, 11, col("yellow", 1))
            hline(img, 27, 28, 11, col("yellow", 3))
            put(img, 29, 11, col("yellow", 2))
            put(img, 30, 11, col("yellow", 0))

            put(img, 26, 12, col("yellow", 1))  # thumb-join gusset crease
            hline(img, 27, 28, 12, col("yellow", 2))
            put(img, 29, 12, col("yellow", 1))
            put(img, 30, 12, col("yellow", 0))

            put(img, 26, 13, col("yellow", 0))  # lower thumb-armpit fold
            hline(img, 27, 28, 13, col("yellow", 1))
            put(img, 29, 13, col("yellow", 0))

            hline(img, 27, 28, 14, col("yellow", 0))

        # 4. Dark cuff bands facing front (curving 1px downward in front center for 3/4 cylinder depth)
        for x in range(mx0, mx1 + 1):
            rel = x - mx0  # 0..9
            # Cylindrical 3/4 curve: outer columns sit 1px higher than center front columns
            cy0 = 16 if rel in (0, 9) else 17
            cy1 = 21 if rel in (0, 9) else (21 if rel in (1, 8) else 22)

            for y in range(cy0, cy1 + 1):
                if x == mx0 or x == mx1 or y == cy0 or y == cy1:
                    put(img, x, y, col("kuro", 0))
                elif rel in (4, 5) and y in (19, 20):
                    # Front-facing cuff strap fastener / cinch buckle detail
                    if rel == 4 and y == 19:
                        put(img, x, y, col("steel", 5))
                    elif rel == 5 and y == 19:
                        put(img, x, y, col("kuro", 5))
                    elif rel == 4 and y == 20:
                        put(img, x, y, col("kuro", 4))
                    else:
                        put(img, x, y, col("kuro", 1))
                elif y == cy0 + 1:
                    # Top ridge of the thick dark cuff band
                    put(img, x, y, col("kuro", 4 if rel <= 4 else (3 if rel <= 6 else 2)))
                else:
                    # Shaded cylindrical front face of the dark cuff band
                    if rel <= 3:
                        put(img, x, y, col("kuro", 3))
                    elif rel <= 6:
                        put(img, x, y, col("kuro", 2))
                    else:
                        put(img, x, y, col("kuro", 1))

    paint_mitt(False)
    paint_mitt(True)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-flipper-sled", (48, 32), draw_flipper_sled()),
        ("fa-harbor-wave-rocker", (32, 32), draw_wave_rocker()),
        ("fa-harbor-drying-mittens", (32, 32), draw_drying_mittens()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()