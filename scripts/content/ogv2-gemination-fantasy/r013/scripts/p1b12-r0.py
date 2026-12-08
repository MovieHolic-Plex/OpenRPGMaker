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


def hex_to_rgba(h: str, alpha: int = 255) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for cols in PAL.values()
    for c in cols
}


def put_px(img: Image.Image, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel {idx}")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: illegal color #{r:02x}{g:02x}{b:02x} at pixel {idx}"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_cork_fender() -> Image.Image:
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cedar = PAL["cedar"]
    navy = PAL["navy"]
    ink = PAL["ink"]
    pave = PAL["pavement"]
    rng = random.Random(101)

    # Swept 3/4 oblique cylinder from front-left circular end (t=0) to back-right end (t=1)
    steps = 240
    rx_cork, ry_cork = 4.25, 5.15
    rx_rope, ry_rope = 4.65, 5.55

    mat_grid = [[None for _ in range(w)] for _ in range(h)]
    t_grid = [[None for _ in range(w)] for _ in range(h)]
    ny_grid = [[0.0 for _ in range(w)] for _ in range(h)]
    nx_grid = [[0.0 for _ in range(w)] for _ in range(h)]

    for y in range(h):
        for x in range(w):
            # Front-left blunt circular end test first (t = 0)
            cx0, cy0 = 7.2, 8.2
            dx0 = (x - cx0) / rx_cork
            dy0 = (y - cy0) / ry_cork
            if dx0 * dx0 + dy0 * dy0 <= 1.0:
                mat_grid[y][x] = "cork_end"
                t_grid[y][x] = 0.0
                nx_grid[y][x] = dx0
                ny_grid[y][x] = dy0
                continue

            best_t = None
            best_mat = None
            best_nx = 0.0
            best_ny = 0.0
            for k in range(1, steps + 1):
                t = k / steps
                cx = 7.2 + t * 17.4
                cy = 8.2 - t * 2.0
                is_band = (0.29 <= t <= 0.48) or (0.65 <= t <= 0.84)

                dx_c = (x - cx) / rx_cork
                dy_c = (y - cy) / ry_cork
                hit_cork = (dx_c * dx_c + dy_c * dy_c) <= 1.0

                hit_rope = False
                if is_band and (x - cx) >= -1.4:
                    dx_r = (x - cx) / rx_rope
                    dy_r = (y - cy) / ry_rope
                    if (dx_r * dx_r + dy_r * dy_r) <= 1.0:
                        hit_rope = True

                if hit_rope:
                    best_t = t
                    best_mat = "rope"
                    best_nx = (x - cx) / rx_rope
                    best_ny = (y - cy) / ry_rope
                    break
                if hit_cork:
                    best_t = t
                    best_mat = "cork_body"
                    best_nx = dx_c
                    best_ny = dy_c
                    break

            if best_mat is not None:
                mat_grid[y][x] = best_mat
                t_grid[y][x] = best_t
                nx_grid[y][x] = best_nx
                ny_grid[y][x] = best_ny

    # Soft opaque contact shadow underneath cylinder
    for y in range(h):
        for x in range(w):
            if mat_grid[y][x] is not None:
                continue
            # Check proximity just below body
            above1 = y - 1 >= 0 and mat_grid[y - 1][x] is not None
            above_ul = y - 1 >= 0 and x - 1 >= 0 and mat_grid[y - 1][x - 1] is not None
            if y >= 11 and (above1 or above_ul):
                if above1 and y <= 14:
                    put_px(img, x, y, ink[0])
                elif above_ul and y <= 14:
                    put_px(img, x, y, pave[0])
    # Extra grounded shadow pixels along bottom crease
    for sx in range(6, 28):
        sy = 14 if sx < 17 else 13
        if sy < h and mat_grid[sy][sx] is None and mat_grid[sy - 1][sx] is not None:
            put_px(img, sx, sy, ink[0])
            if sx + 1 < w and mat_grid[sy][sx + 1] is None:
                put_px(img, sx + 1, sy, pave[0])

    # Shade materials and apply ramp-matched outlines
    pores = set()
    for _ in range(26):
        pores.add((rng.randint(3, 28), rng.randint(2, 13)))

    for y in range(h):
        for x in range(w):
            mat = mat_grid[y][x]
            if mat is None:
                continue

            is_outer = False
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nxp, nyp = x + ox, y + oy
                if not (0 <= nxp < w and 0 <= nyp < h) or mat_grid[nyp][nxp] is None:
                    is_outer = True
                    break

            nx = nx_grid[y][x]
            ny = ny_grid[y][x]
            t = t_grid[y][x]

            if mat == "cork_end":
                if is_outer:
                    put_px(img, x, y, cedar[0])
                    continue
                # Rim boundary between blunt circular front face and side barrel
                touches_body = (x + 1 < w and mat_grid[y][x + 1] in ("cork_body", "rope")) or (
                    y - 1 >= 0 and mat_grid[y - 1][x] in ("cork_body", "rope")
                )
                if touches_body:
                    if ny <= 0.15:
                        put_px(img, x, y, cedar[6])
                    else:
                        put_px(img, x, y, cedar[2])
                    continue

                rad = math.hypot(nx, ny)
                light = -0.45 * nx - 0.55 * ny
                # Blunt cork end axial core ring + flat planar shading
                if rad < 0.22:
                    col = cedar[1]
                elif rad < 0.42:
                    col = cedar[5] if (nx < 0 and ny < 0) else cedar[2]
                else:
                    if light > 0.22:
                        col = cedar[5]
                    elif light > -0.15:
                        col = cedar[4]
                    else:
                        col = cedar[3]
                    if (x, y) in pores and col != cedar[3]:
                        col = cedar[3]
                put_px(img, x, y, col)

            elif mat == "cork_body":
                if is_outer:
                    put_px(img, x, y, cedar[0])
                    continue

                # Top plane (~40% height) clearly lit, front/bottom darker
                if ny < -0.42:
                    col = cedar[6] if (ny > -0.78 and t < 0.80) else cedar[5]
                elif ny < -0.12:
                    col = cedar[5]
                elif ny < 0.25:
                    col = cedar[4]
                elif ny < 0.58:
                    col = cedar[3]
                else:
                    col = cedar[2] if ny < 0.80 else cedar[1]

                # Cast shadow just behind/right of rope bands
                if x - 1 >= 0 and mat_grid[y][x - 1] == "rope":
                    idx = max(1, cedar.index(col) - 1)
                    col = cedar[idx]
                elif (x, y) in pores:
                    idx = max(1, cedar.index(col) - 1)
                    col = cedar[idx]

                put_px(img, x, y, col)

            elif mat == "rope":
                if is_outer:
                    put_px(img, x, y, navy[0])
                    continue

                right_cork = x + 1 < w and mat_grid[y][x + 1] == "cork_body"
                left_cork = x - 1 >= 0 and mat_grid[y][x - 1] in ("cork_body", "cork_end")

                if right_cork:
                    col = navy[0] if ny > 0.05 else navy[1]
                elif left_cork:
                    col = navy[3] if ny < -0.15 else navy[2]
                else:
                    twist = (x + y) % 2 == 0
                    if ny < -0.30:
                        col = navy[5] if twist else navy[4]
                    elif ny < 0.20:
                        col = navy[4] if twist else navy[3]
                    elif ny < 0.58:
                        col = navy[3] if twist else navy[2]
                    else:
                        col = navy[1]
                put_px(img, x, y, col)

    return img


def draw_furled_sail() -> Image.Image:
    w, h = 48, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    blue = PAL["blue"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow under long rolled sail and protruding blue flap
    for x in range(3, 46):
        if 6 <= x <= 42:
            put_px(img, x, 13, ink[0])
            if 8 <= x <= 40:
                put_px(img, x, 14, pave[0])
        else:
            put_px(img, x, 12, pave[0])
    for x in range(21, 27):
        put_px(img, x, 14, ink[0])
    for x in range(22, 26):
        put_px(img, x, 15, pave[0])

    # 2. Rolled ivory canvas sail body (x = 2..45)
    sail_bounds: dict[int, tuple[int, int]] = {}
    for x in range(2, 46):
        if x in (2, 45):
            sail_bounds[x] = (5, 9)
        elif x in (3, 44):
            sail_bounds[x] = (4, 10)
        elif x in (4, 5, 42, 43):
            sail_bounds[x] = (3, 11)
        elif x in (9, 10, 11, 36, 37, 38):
            # Cinched slightly under the two ochre ties
            sail_bounds[x] = (3, 12)
        else:
            sail_bounds[x] = (2, 12)

    sail_mask = set()
    for x, (yt, yb) in sail_bounds.items():
        for y in range(yt, yb + 1):
            sail_mask.add((x, y))

    for (x, y) in sail_mask:
        is_edge = any(
            (x + dx, y + dy) not in sail_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put_px(img, x, y, cream[0])
            continue

        yt, yb = sail_bounds[x]
        # Top plane (y = 3..5) vs front rolled canvas face (y = 6..11)
        if y <= 4:
            if (6 <= x <= 8) or (12 <= x <= 15) or (33 <= x <= 35) or (39 <= x <= 41):
                col = cream[6] if y == 3 else cream[5]
            else:
                col = cream[5]
        elif y == 5:
            col = cream[5]
        elif y <= 7:
            col = cream[4]
        elif y <= 9:
            col = cream[3]
        elif y == 10:
            col = cream[2]
        else:
            col = cream[1]

        # Cinch compression shading right beside ties
        if x in (8, 12, 35, 39) and y >= 4:
            idx = max(1, cream.index(col) - 1)
            col = cream[idx]

        put_px(img, x, y, col)

    # Rolled canvas spiral ends & lengthwise cloth fold creases
    spiral_pts = [
        (4, 6, cream[2]), (5, 6, cream[5]), (4, 7, cream[3]), (5, 8, cream[2]),
        (42, 6, cream[2]), (43, 7, cream[2]), (42, 8, cream[3]),
        # Lengthwise cloth layer folds
        (6, 6, cream[3]), (7, 6, cream[3]), (6, 5, cream[6]), (7, 5, cream[6]),
        (13, 7, cream[3]), (14, 7, cream[2]), (13, 6, cream[5]),
        (33, 8, cream[2]), (34, 8, cream[3]), (34, 7, cream[5]),
        (39, 7, cream[3]), (40, 7, cream[3]), (41, 6, cream[3]), (40, 6, cream[5]),
    ]
    for px, py, pcol in spiral_pts:
        if (px, py) in sail_mask:
            put_px(img, px, py, pcol)

    # Cast shadow on ivory roll right beside the blue canvas triangle
    flap_shadow = [
        (33, 4), (33, 5), (32, 6), (31, 7), (30, 8), (29, 9), (28, 10), (27, 11)
    ]
    for sx, sy in flap_shadow:
        if (sx, sy) in sail_mask:
            put_px(img, sx, sy, cream[2] if sy <= 7 else cream[1])

    # 3. Two ochre ties wrapping over the sail's back (left x=9..11, right x=36..38)
    for x0 in (9, 36):
        for dx in range(3):
            x = x0 + dx
            put_px(img, x, 2, yellow[0])
            put_px(img, x, 12, yellow[0])
            for y in range(3, 12):
                if y <= 5:
                    # Lit top plane of tie across back
                    if dx == 0:
                        col = yellow[4]
                    elif dx == 1:
                        col = yellow[5] if y == 3 else yellow[4]
                    else:
                        col = yellow[2]
                elif y <= 8:
                    if dx == 0:
                        col = yellow[3]
                    elif dx == 1:
                        col = yellow[4] if y == 6 else yellow[3]
                    else:
                        col = yellow[1]
                elif y <= 10:
                    col = yellow[2] if dx < 2 else yellow[1]
                else:
                    col = yellow[1] if dx < 2 else yellow[0]
                put_px(img, x, y, col)

        # Small tied knot & tail on front face of each tie
        put_px(img, x0 + 1, 6, yellow[5])
        put_px(img, x0 + 2, 6, yellow[3])
        put_px(img, x0 + 3, 6, yellow[0])
        put_px(img, x0 + 2, 7, yellow[4])
        put_px(img, x0 + 3, 7, yellow[2])
        put_px(img, x0 + 3, 8, yellow[0])

    # 4. Broad blue triangle of canvas folded over top and forward toward viewer
    tri_rows: dict[int, tuple[int, int]] = {
        3: (16, 31),
        4: (15, 32),
        5: (15, 32),
        6: (16, 31),
        7: (17, 30),
        8: (18, 29),
        9: (19, 28),
        10: (20, 27),
        11: (21, 26),
        12: (22, 25),
        13: (22, 25),
        14: (23, 24),
    }
    tri_mask = {
        (x, y)
        for y, (xl, xr) in tri_rows.items()
        for x in range(xl, xr + 1)
    }

    for (x, y) in tri_mask:
        xl, xr = tri_rows[y]
        is_edge = any(
            (x + dx, y + dy) not in tri_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put_px(img, x, y, blue[0])
            continue

        if y in (4, 5):
            # Top plane of folded blue canvas on back/top of roll
            if x <= 23:
                col = blue[5]
            elif x <= 29:
                col = blue[4]
            else:
                col = blue[3]
        elif y == 6:
            # Crest bend highlight over front of roll
            if x <= 23:
                col = blue[5]
            elif x <= 28:
                col = blue[4]
            else:
                col = blue[3]
        else:
            # Front sloping triangular canvas face
            if x == xl + 1 and y <= 11:
                col = blue[4]
            elif x == xr - 1:
                col = blue[1] if y >= 10 else blue[2]
            elif x == xr - 2 and y <= 11:
                col = blue[2]
            elif y >= 12:
                col = blue[2] if x == 23 else blue[1]
            else:
                col = blue[3]

        put_px(img, x, y, col)

    # Soft cloth fold ripple inside the broad blue triangle
    fold_pts = [
        (20, 7, blue[4]), (21, 7, blue[2]),
        (21, 8, blue[4]), (22, 8, blue[2]),
        (22, 9, blue[4]), (23, 9, blue[2]),
        (22, 10, blue[4]),
    ]
    for fx, fy, fcol in fold_pts:
        if (fx, fy) in tri_mask:
            put_px(img, fx, fy, fcol)

    return img


def draw_twin_bitts() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    kuro = PAL["kuro"]
    teal = PAL["teal"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow under the oval footplate
    for y in range(18, 31):
        for x in range(1, 31):
            d_outer = ((x - 16.0) / 14.5) ** 2 + ((y - 24.6) / 5.5) ** 2
            d_inner = ((x - 15.8) / 14.0) ** 2 + ((y - 24.3) / 5.1) ** 2
            if d_inner <= 1.0:
                put_px(img, x, y, ink[0])
            elif d_outer <= 1.0:
                put_px(img, x, y, pave[0])

    # 2. Heavy cast-iron oval footplate (top plane + 2px extruded front rim)
    def in_top_oval(px: int, py: int) -> bool:
        return (((px - 15.5) / 13.8) ** 2 + ((py - 22.3) / 4.8) ** 2) <= 1.0

    plate_top = {(x, y) for y in range(16, 30) for x in range(0, 32) if in_top_oval(x, y)}
    plate_all = set(plate_top)
    for (x, y) in list(plate_top):
        plate_all.add((x, y + 1))
        plate_all.add((x, y + 2))

    for (x, y) in plate_all:
        is_outer = any(
            (x + dx, y + dy) not in plate_all
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outer:
            put_px(img, x, y, kuro[0])
            continue

        if (x, y) not in plate_top:
            # Extruded vertical front rim of footplate
            if x < 12:
                put_px(img, x, y, kuro[2])
            elif x < 23:
                put_px(img, x, y, kuro[1])
            else:
                put_px(img, x, y, kuro[1])
            continue

        # Front bevel edge between top plane and vertical rim
        if (x, y + 1) not in plate_top:
            if 5 <= x <= 11:
                put_px(img, x, y, kuro[5])
            elif x < 5 or x <= 18:
                put_px(img, x, y, kuro[4])
            elif x <= 24:
                put_px(img, x, y, kuro[3])
            else:
                put_px(img, x, y, kuro[2])
            continue

        # Top surface of oval footplate
        shade_v = (x - 15.5) * 0.09 + (y - 22.3) * 0.07
        if shade_v < -0.55:
            col = kuro[4]
        elif shade_v < 0.25:
            col = kuro[3]
        elif shade_v < 0.85:
            col = kuro[2]
        else:
            col = kuro[1]

        # Cast shadows from both posts onto footplate
        for pcx in (8.5, 22.5):
            cs = ((x - (pcx + 2.0)) / 5.4) ** 2 + ((y - 22.4) / 2.4) ** 2
            if cs <= 0.55:
                col = kuro[0]
            elif cs <= 1.0 and col != kuro[0]:
                col = kuro[1]

        put_px(img, x, y, col)

    # Perimeter bolts on oval footplate
    bolts = [(3, 22), (10, 25), (15, 25), (20, 25), (27, 22), (15, 19)]
    for bx, by in bolts:
        if (bx, by) in plate_top:
            put_px(img, bx, by, kuro[5])
            if (bx + 1, by) in plate_top:
                put_px(img, bx + 1, by, kuro[1])

    # 3. Two squat black iron mooring posts (left cx=8.5, right cx=22.5)
    post_centers = [8.5, 22.5]

    left_chips = {
        (9, 16): kuro[2],
        (10, 16): kuro[2],
        (7, 19): kuro[4],
        (8, 19): kuro[3],
        (8, 17): kuro[3],
    }
    right_chips = {
        (20, 15): kuro[3],
        (21, 16): kuro[4],
        (23, 19): kuro[2],
        (24, 18): kuro[2],
        (24, 19): kuro[1],
        (22, 17): kuro[3],
    }

    for idx_p, pcx in enumerate(post_centers):
        x_shaft_l = int(pcx - 3.5)  # 5 or 19 (8px wide shaft: 5..12, 19..26)
        chips = left_chips if idx_p == 0 else right_chips

        # Flared welded base collar on footplate
        collar_pts = set()
        for y in range(20, 25):
            for x in range(x_shaft_l - 1, x_shaft_l + 9):
                if (((x - pcx) / 4.7) ** 2 + ((y - 22.2) / 2.0) ** 2) <= 1.0:
                    collar_pts.add((x, y))
        for (x, y) in collar_pts:
            if y >= 22 and any(
                (x + dx, y + dy) not in collar_pts
                for dx, dy in ((-1, 0), (1, 0), (0, 1))
            ):
                put_px(img, x, y, kuro[0])
            else:
                rel = x - (x_shaft_l - 1)
                c_shades = [kuro[0], kuro[3], kuro[4], kuro[5], kuro[4], kuro[3], kuro[2], kuro[2], kuro[1], kuro[0]]
                put_px(img, x, y, c_shades[max(0, min(9, rel))])

        # Squat vertical cylindrical shaft (y = 10..23)
        iron_cols = [kuro[0], kuro[3], kuro[4], kuro[3], kuro[2], kuro[2], kuro[1], kuro[0]]
        teal_top_cols = [teal[0], teal[3], teal[5], teal[4], teal[3], teal[2], teal[1], teal[0]]
        teal_bot_cols = [teal[0], teal[3], teal[4], teal[3], teal[3], teal[2], teal[1], teal[0]]

        for col_i in range(8):
            x = x_shaft_l + col_i
            dx_norm = (x - pcx) / 4.0
            y_bot = int(round(22.0 + 1.4 * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))))

            # Curved 3/4 turquoise band bounds across front of cylinder
            if col_i in (0, 7):
                tb_top, tb_bot = 15, 17
            elif col_i in (1, 6):
                tb_top, tb_bot = 15, 18
            else:
                tb_top, tb_bot = 16, 19

            for y in range(10, y_bot + 1):
                if y == y_bot:
                    put_px(img, x, y, kuro[0])
                    continue

                in_band = tb_top <= y <= tb_bot
                if in_band and (x, y) not in chips:
                    if col_i in (0, 7):
                        put_px(img, x, y, teal[0])
                    else:
                        is_upper = (y - tb_top) <= 1
                        col = teal_top_cols[col_i] if is_upper else teal_bot_cols[col_i]
                        # Dark weathered edge adjacent to paint chips
                        if (x + 1, y) in chips or (x, y - 1) in chips:
                            if col in (teal[5], teal[4]):
                                col = teal[3]
                            elif col == teal[3]:
                                col = teal[2]
                        put_px(img, x, y, col)
                else:
                    if (x, y) in chips:
                        put_px(img, x, y, chips[(x, y)])
                    elif col_i in (0, 7):
                        put_px(img, x, y, kuro[0])
                    else:
                        base_c = iron_cols[col_i]
                        # Deep cast shadow directly under overhanging mushroom cap
                        if y <= 11:
                            base_c = kuro[0]
                        elif y == 12:
                            base_c = kuro[1] if col_i in (1, 2, 3) else kuro[0]
                        elif y == 13 and col_i >= 4:
                            base_c = kuro[1]
                        put_px(img, x, y, base_c)

    # 4. Wide mushroom caps (12px wide overhanging each 8px shaft, y = 3..10)
    cap_row_spans = {
        3: (3, 8),
        4: (2, 9),
        5: (1, 10),
        6: (0, 11),
        7: (0, 11),
        8: (0, 11),
        9: (1, 10),
        10: (2, 9),
    }

    for pcx in post_centers:
        x_cap_l = int(pcx - 5.5)  # 3 for left cap (3..14), 17 for right cap (17..28)
        cap_mask = {
            (x_cap_l + u, y)
            for y, (ul, ur) in cap_row_spans.items()
            for u in range(ul, ur + 1)
        }

        for (x, y) in cap_mask:
            u = x - x_cap_l
            is_edge = any(
                (x + dx, y + dy) not in cap_mask
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_edge:
                put_px(img, x, y, kuro[0])
                continue

            if y <= 7:
                # 3/4 top dome surface of mushroom cap, lit from top-left
                dist_hl = math.hypot((u - 3.5) / 2.6, (y - 4.8) / 1.6)
                if dist_hl < 0.55:
                    col = kuro[7]
                elif dist_hl < 1.15:
                    col = kuro[6]
                elif dist_hl < 1.85:
                    col = kuro[5]
                elif u <= 7 and y <= 6:
                    col = kuro[4]
                elif u <= 8:
                    col = kuro[3]
                else:
                    col = kuro[2]
            elif y == 8:
                # Flared front brim bevel gleam
                if u <= 2:
                    col = kuro[4]
                elif u <= 5:
                    col = kuro[5]
                elif u <= 7:
                    col = kuro[4]
                elif u <= 9:
                    col = kuro[3]
                else:
                    col = kuro[2]
            else:
                # Shaded overhanging lower rim (y == 9) above kuro[0] bottom lip
                if u <= 5:
                    col = kuro[2]
                else:
                    col = kuro[1]

            put_px(img, x, y, col)

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-cork-fender", (32, 16), draw_cork_fender()),
        ("fa-harbor-furled-sail", (48, 16), draw_furled_sail()),
        ("fa-harbor-twin-bitts", (32, 32), draw_twin_bitts()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()