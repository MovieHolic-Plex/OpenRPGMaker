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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    v = h.lstrip("#")
    return (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16))


PALETTE: dict[str, list[tuple[int, int, int, int]]] = {
    name: [(*hex_to_rgb(c), 255) for c in cols]
    for name, cols in PALETTE_HEX.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    hex_to_rgb(c) for cols in PALETTE_HEX.values() for c in cols
}


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return PALETTE[ramp][idx]


def put(img: Image.Image, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def hline(img: Image.Image, x0: int, x1: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(img, x, y, rgba)


def draw_walnut_suitcase() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow on ground
    hline(img, 6, 25, 15, col("pavement", 0))
    hline(img, 8, 23, 15, col("asphalt", 0))
    hline(img, 5, 26, 14, col("pavement", 0))
    hline(img, 7, 24, 14, col("asphalt", 0))

    # 2. Plump walnut shell body bounds (y = 4..14, x = 1..30)
    # Slightly pinched equatorial walnut tips at y = 8..9 (x = 1 and x = 30)
    row_spans = {
        4: (8, 23),
        5: (5, 26),
        6: (3, 28),
        7: (2, 29),
        8: (2, 29),
        9: (1, 30),
        10: (2, 29),
        11: (2, 29),
        12: (3, 28),
        13: (5, 26),
        14: (8, 23),
    }

    # 3/4 perspective horizontal clasp seam curves slightly down across the front
    def seam_y(x: int) -> int:
        if x <= 4 or x >= 27:
            return 8
        return 9

    for y, (xl, xr) in row_spans.items():
        for x in range(xl, xr + 1):
            is_top_edge = (y == 4) or (y - 1 in row_spans and (x < row_spans[y - 1][0] or x > row_spans[y - 1][1]))
            is_bot_edge = (y == 14) or (y + 1 in row_spans and (x < row_spans[y + 1][0] or x > row_spans[y + 1][1]))
            is_left_edge = (x == xl)
            is_right_edge = (x == xr)

            if is_top_edge or is_left_edge:
                if y >= 11 or x >= 24:
                    put(img, x, y, col("wood", 0))
                else:
                    put(img, x, y, col("cha", 1))
                continue
            if is_bot_edge or is_right_edge:
                put(img, x, y, col("wood", 0))
                continue

            # 3D directional shading (light from top-left)
            nx = (x - 15.5) / 14.5
            ny = (y - 9.0) / 5.5
            light = -0.55 * nx - 0.65 * ny

            sy = seam_y(x)
            if y == sy:
                # Deep seam split between upper and lower walnut halves
                put(img, x, y, col("wood", 1) if x < 14 else col("wood", 0))
            elif y == sy - 1:
                # Raised upper woody walnut flange along the seam
                if x < 11:
                    put(img, x, y, col("cha", 6))
                elif x < 21:
                    put(img, x, y, col("cha", 5))
                else:
                    put(img, x, y, col("cha", 4))
            elif y == sy + 1:
                # Lower woody walnut flange below the seam
                if x < 11:
                    put(img, x, y, col("cha", 5))
                elif x < 21:
                    put(img, x, y, col("cha", 4))
                else:
                    put(img, x, y, col("cha", 3))
            else:
                # Smooth walnut dome & underside base volume
                if light > 0.35:
                    idx = 6
                elif light > 0.08:
                    idx = 5
                elif light > -0.22:
                    idx = 4
                elif light > -0.50:
                    idx = 3
                else:
                    idx = 2
                put(img, x, y, col("cha", idx))

    # Pointed walnut mucro tips accentuated at x=1..2 and x=29..30
    put(img, 1, 9, col("cha", 1))
    put(img, 2, 9, col("cha", 5))
    put(img, 2, 8, col("wood", 1))
    put(img, 30, 9, col("wood", 0))
    put(img, 29, 9, col("cha", 3))
    put(img, 29, 8, col("wood", 0))

    # 3. Sculpted brain-like walnut ridges & dark convoluted pits
    upper_left_grooves = [(4, 7), (5, 7), (6, 6), (8, 5), (9, 5), (7, 7), (9, 7), (10, 6), (11, 7)]
    upper_left_ridges = [(6, 5), (7, 5), (8, 6), (9, 6), (10, 5), (5, 6), (8, 4), (9, 4)]
    for gx, gy in upper_left_grooves:
        put(img, gx, gy, col("cha", 3) if gx < 8 else col("cha", 2))
    for rx, ry in upper_left_ridges:
        put(img, rx, ry, col("cha", 7) if ry <= 5 else col("cha", 6))

    upper_right_grooves = [(20, 6), (21, 5), (22, 5), (24, 6), (26, 7), (21, 7), (23, 7), (25, 6), (27, 7)]
    upper_right_ridges = [(20, 5), (21, 6), (22, 6), (23, 5), (24, 5), (25, 7), (22, 4)]
    for gx, gy in upper_right_grooves:
        put(img, gx, gy, col("cha", 2) if gx < 24 else col("cha", 1))
    for rx, ry in upper_right_ridges:
        put(img, rx, ry, col("cha", 6) if rx < 23 else col("cha", 5))

    lower_left_grooves = [(4, 11), (6, 11), (8, 12), (10, 11), (11, 12), (7, 13)]
    lower_left_ridges = [(5, 11), (7, 11), (9, 11), (6, 12), (10, 12)]
    for gx, gy in lower_left_grooves:
        put(img, gx, gy, col("cha", 2))
    for rx, ry in lower_left_ridges:
        put(img, rx, ry, col("cha", 5))

    lower_right_grooves = [(20, 11), (21, 12), (23, 11), (25, 12), (27, 11), (23, 13)]
    lower_right_ridges = [(21, 11), (22, 11), (24, 11), (26, 11), (22, 12)]
    for gx, gy in lower_right_grooves:
        put(img, gx, gy, col("cha", 1))
    for rx, ry in lower_right_ridges:
        put(img, rx, ry, col("cha", 4))

    # 4. Arched leather suitcase handle on top (x = 11..20, y = 0..5)
    # Leaves a crisp 4x1 transparent daylight gap at y = 3, x = 14..17
    hline(img, 13, 18, 0, col("floorwood", 0))
    put(img, 12, 1, col("floorwood", 0))
    put(img, 13, 1, col("floorwood", 5))
    put(img, 14, 1, col("floorwood", 5))
    put(img, 15, 1, col("floorwood", 4))
    put(img, 16, 1, col("floorwood", 4))
    put(img, 17, 1, col("floorwood", 3))
    put(img, 18, 1, col("floorwood", 2))
    put(img, 19, 1, col("floorwood", 0))

    put(img, 11, 2, col("floorwood", 0))
    put(img, 12, 2, col("floorwood", 4))
    hline(img, 13, 18, 2, col("floorwood", 0))
    put(img, 19, 2, col("floorwood", 2))
    put(img, 20, 2, col("floorwood", 0))

    # Left & right leather posts at y = 3..4 (y = 3, x = 14..17 stays alpha 0!)
    put(img, 11, 3, col("floorwood", 0))
    put(img, 12, 3, col("floorwood", 3))
    put(img, 13, 3, col("floorwood", 0))
    put(img, 18, 3, col("floorwood", 0))
    put(img, 19, 3, col("floorwood", 1))
    put(img, 20, 3, col("floorwood", 0))

    # Brass handle mounting loops bolted to top shell at y = 4..5
    put(img, 11, 4, col("yellow", 0))
    put(img, 12, 4, col("yellow", 4))
    put(img, 13, 4, col("yellow", 1))
    put(img, 11, 5, col("yellow", 1))
    put(img, 12, 5, col("yellow", 3))

    put(img, 18, 4, col("yellow", 0))
    put(img, 19, 4, col("yellow", 3))
    put(img, 20, 4, col("yellow", 0))
    put(img, 19, 5, col("yellow", 2))
    put(img, 20, 5, col("yellow", 1))

    # 5. Prominent brass suitcase clasp straddling the front seam (x = 13..18, y = 7..11)
    hline(img, 14, 17, 7, col("yellow", 0))

    put(img, 13, 8, col("yellow", 0))
    put(img, 14, 8, col("yellow", 5))
    put(img, 15, 8, col("yellow", 4))
    put(img, 16, 8, col("yellow", 4))
    put(img, 17, 8, col("yellow", 3))
    put(img, 18, 8, col("yellow", 0))

    put(img, 13, 9, col("yellow", 0))
    put(img, 14, 9, col("yellow", 3))
    put(img, 15, 9, col("red", 3))      # Red latch release button inside brass clasp
    put(img, 16, 9, col("red", 2))
    put(img, 17, 9, col("yellow", 2))
    put(img, 18, 9, col("yellow", 0))

    put(img, 13, 10, col("yellow", 0))
    put(img, 14, 10, col("yellow", 4))
    put(img, 15, 10, col("yellow", 3))
    put(img, 16, 10, col("yellow", 2))
    put(img, 17, 10, col("yellow", 1))
    put(img, 18, 10, col("yellow", 0))

    hline(img, 14, 17, 11, col("yellow", 0))

    return img


def draw_spring_leg(img: Image.Image, x0: int, y_top: int, y_bot: int) -> None:
    # Opaque ground contact shadow pool directly beneath the spring foot
    hline(img, x0 - 1, x0 + 5, y_bot + 1, col("pavement", 0))
    hline(img, x0, x0 + 4, y_bot + 1, col("asphalt", 0))
    hline(img, x0, x0 + 4, y_bot, col("pavement", 0))

    # Top mount collar under trampoline rim
    put(img, x0, y_top, col("foliage", 0))
    put(img, x0 + 1, y_top, col("green", 2))
    put(img, x0 + 2, y_top, col("green", 1))
    put(img, x0 + 3, y_top, col("foliage", 0))

    # Helical zig-zag spring coils
    for y in range(y_top + 1, y_bot):
        phase = (y - (y_top + 1)) % 3
        if phase == 0:
            # Coil bulges left with bright top-left specular
            put(img, x0, y, col("foliage", 0))
            put(img, x0 + 1, y, col("green", 5))
            put(img, x0 + 2, y, col("green", 3))
            put(img, x0 + 3, y, col("foliage", 0))
        elif phase == 1:
            # Coil slants down-right, bulging 1px right
            put(img, x0 + 1, y, col("foliage", 0))
            put(img, x0 + 2, y, col("green", 4))
            put(img, x0 + 3, y, col("green", 2))
            put(img, x0 + 4, y, col("foliage", 0))
        else:
            # Pinched dark inner helix return turn
            put(img, x0 + 1, y, col("foliage", 0))
            put(img, x0 + 2, y, col("foliage", 1))
            put(img, x0 + 3, y, col("foliage", 0))

    # Rubber/green foot pad on ground
    put(img, x0, y_bot, col("foliage", 0))
    put(img, x0 + 1, y_bot, col("green", 3))
    put(img, x0 + 2, y_bot, col("green", 2))
    put(img, x0 + 3, y_bot, col("green", 1))
    put(img, x0 + 4, y_bot, col("foliage", 0))


def draw_daisy_trampoline() -> Image.Image:
    random.seed(99)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    cx = 14.0
    cy = 10.0
    sx = 1.0
    sy = 0.50
    r_outer = 13.0

    # 1. Three bouncy coiled green spring legs beneath the front rim
    draw_spring_leg(img, 2, 15, 24)    # Front-left spring leg
    draw_spring_leg(img, 11, 18, 28)   # Center-front spring leg
    draw_spring_leg(img, 19, 16, 25)   # Front-right spring leg

    # 2. Extruded 3D front tubular trampoline frame skirt (y > cy)
    for dy_off in (3, 2, 1):
        for y in range(10, 22):
            for x in range(1, 29):
                dx = (x - cx) / sx
                dy = ((y - dy_off) - cy) / sy
                r = math.hypot(dx, dy)
                if r <= r_outer and (y - dy_off) >= cy - 0.5:
                    if dy_off == 3 or r > r_outer - 0.85:
                        put(img, x, y, col("foliage", 0))
                    elif dy_off == 2:
                        if x < 10:
                            put(img, x, y, col("green", 2))
                        elif x < 20:
                            put(img, x, y, col("green", 1))
                        else:
                            put(img, x, y, col("foliage", 1))
                    else:
                        if x < 11:
                            put(img, x, y, col("green", 3))
                        elif x < 21:
                            put(img, x, y, col("green", 2))
                        else:
                            put(img, x, y, col("green", 1))

    # Precompute 12 petal boundary rays in screen space for exact 1px petal separation
    num_petals = 12
    sector_w = (2.0 * math.pi) / num_petals
    boundary_dirs: list[tuple[float, float]] = []
    for k in range(num_petals):
        phi = k * sector_w
        vx = math.cos(phi) * sx
        vy = math.sin(phi) * sy
        vlen = math.hypot(vx, vy)
        boundary_dirs.append((vx / vlen, vy / vlen))

    # 3. 3/4 Top plane: circular green trampoline ring + tension springs + 12 separated white daisy petals + golden floret center
    for y in range(2, 19):
        for x in range(1, 29):
            px = x - cx
            py = y - cy
            dx = px / sx
            dy = py / sy
            r = math.hypot(dx, dy)
            if r > r_outer:
                continue

            # Outer tubular green frame ring
            if r >= 11.55:
                if r >= 12.25:
                    if py > 1.5 and r < 12.85:
                        # Front upper rim highlight separating top lip from extruded front skirt
                        put(img, x, y, col("green", 4) if dx < 0 else col("green", 3))
                    else:
                        put(img, x, y, col("foliage", 0))
                else:
                    if dx + dy < -3.0:
                        put(img, x, y, col("green", 4))
                    elif dx + dy < 4.0:
                        put(img, x, y, col("green", 3))
                    else:
                        put(img, x, y, col("green", 2))
                continue

            # Compact textured yellow daisy center jumping mat (flat floret grid, never glossy egg yolk)
            if r <= 4.15:
                if r > 3.35:
                    put(img, x, y, col("yellow", 2) if (dx + dy < 1.0) else col("yellow", 1))
                else:
                    checker = (x + y) % 2 == 0
                    if dx + dy < -2.2 and checker:
                        put(img, x, y, col("yellow", 5))
                    elif checker:
                        put(img, x, y, col("yellow", 4))
                    elif dx + dy > 2.2:
                        put(img, x, y, col("yellow", 2))
                    else:
                        put(img, x, y, col("yellow", 3))
                continue

            # Angular sector position for the 12 radiating white daisy petals
            ang = math.atan2(dy, dx)
            if ang < 0:
                ang += 2.0 * math.pi
            in_sector = (ang % sector_w) - (0.5 * sector_w)
            u = abs(in_sector) / (0.5 * sector_w)  # 0 at petal centerline, 1 at boundary

            # Exact perpendicular screen-pixel distance to nearest petal boundary ray
            min_perp = 99.0
            for ux, uy in boundary_dirs:
                dot = px * ux + py * uy
                if dot > 0.0:
                    perp = abs(px * uy - py * ux)
                    if perp < min_perp:
                        min_perp = perp

            # Deep rounded outer V-notches between every petal
            r_tip = 11.35 - 2.55 * (u ** 1.55)

            if r <= r_tip and min_perp > 0.50:
                # Inside an individual white petal
                if r > r_tip - 0.75 or min_perp <= 0.85:
                    # Subtle shaded petal rim
                    put(img, x, y, col("coolwhite", 2) if (dx + dy < 2.0) else col("white", 1))
                else:
                    # Sculpted top-left lighting + slight center-ridge fullness per petal
                    light_val = -(dx * 0.08 + dy * 0.10) + (0.35 if u < 0.35 else 0.0)
                    if light_val > 0.55:
                        put(img, x, y, col("white", 6))
                    elif light_val > 0.10:
                        put(img, x, y, col("white", 5))
                    elif light_val > -0.45:
                        put(img, x, y, col("white", 4))
                    else:
                        put(img, x, y, col("white", 3))
            elif r <= r_tip and min_perp <= 0.50:
                # Continuous 1px dark petal separation crease from yellow center to outer notch
                put(img, x, y, col("coolwhite", 0) if (dx + dy < 1.5) else col("white", 0))
            else:
                # Dark trampoline spring cavity visible in the V-notches + silver tension springs at petal tips
                if u < 0.26 and r >= 10.9:
                    put(img, x, y, col("steel", 6) if (dx + dy < 2.0) else col("steel", 4))
                elif min_perp <= 0.65 and r >= 10.3:
                    put(img, x, y, col("steel", 4))
                else:
                    put(img, x, y, col("foliage", 0))

    # 4. Tiny angled 3-rung steel step-ladder hooked onto the right side of the trampoline
    # Contact shadows under the two ladder feet
    hline(img, 24, 27, 29, col("asphalt", 0))
    hline(img, 28, 30, 27, col("asphalt", 0))

    def rail_left_x(y: int) -> int:
        return 23 + (y - 14) // 5

    def rail_right_x(y: int) -> int:
        return 27 + (y - 12) // 5

    # Curved top hooks gripping over the green trampoline rim
    put(img, 22, 14, col("steel", 0))
    put(img, 22, 13, col("steel", 5))
    put(img, 23, 13, col("steel", 6))
    put(img, 23, 12, col("steel", 0))

    put(img, 26, 12, col("steel", 0))
    put(img, 26, 11, col("steel", 5))
    put(img, 27, 11, col("steel", 6))
    put(img, 27, 10, col("steel", 0))

    # Three 3/4 slanted rungs with open transparent spaces between them
    rung_rows = [17, 21, 25]
    for ry in rung_rows:
        xl = rail_left_x(ry)
        xr = rail_right_x(ry - 1)
        for rx in range(xl + 1, xr):
            step_y = ry if rx <= xl + 1 else ry - 1
            put(img, rx, step_y - 1, col("steel", 0))
            put(img, rx, step_y, col("steel", 6) if rx == xl + 1 else col("steel", 5))
            put(img, rx, step_y + 1, col("steel", 0))

    # Left/front slanted ladder rail
    for y in range(14, 29):
        lx = rail_left_x(y)
        put(img, lx - 1, y, col("steel", 0))
        put(img, lx, y, col("steel", 6) if y < 22 else col("steel", 5))
        if y not in (16, 17, 20, 21, 24, 25):
            put(img, lx + 1, y, col("steel", 0))
    put(img, rail_left_x(28), 29, col("steel", 0))

    # Right/back slanted ladder rail
    for y in range(12, 27):
        rx = rail_right_x(y)
        if y not in (15, 16, 19, 20, 23, 24):
            put(img, rx - 1, y, col("steel", 0))
        put(img, rx, y, col("steel", 5) if y < 20 else col("steel", 4))
        put(img, rx + 1, y, col("steel", 0))
    put(img, rail_right_x(26), 27, col("steel", 0))

    return img


def validate_and_save(img: Image.Image, expected_size: tuple[int, int], out_path: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Out-of-palette RGB {(r, g, b)} at ({x}, {y})")

    img.save(out_path, format="PNG")


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    suitcase = draw_walnut_suitcase()
    validate_and_save(suitcase, (32, 16), os.path.join(str(out_dir), "fa-walnut-suitcase.png"))

    trampoline = draw_daisy_trampoline()
    validate_and_save(trampoline, (32, 32), os.path.join(str(out_dir), "fa-daisy-trampoline.png"))


if __name__ == "__main__":
    main()