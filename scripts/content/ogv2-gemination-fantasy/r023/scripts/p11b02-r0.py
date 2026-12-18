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
ALLOWED_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put_px(px, w: int, h: int, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def neighbors4(x: int, y: int) -> list[tuple[int, int]]:
    return [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]


def in_mask(mask: list[list[bool]], w: int, h: int, x: int, y: int) -> bool:
    return 0 <= x < w and 0 <= y < h and mask[y][x]


def bresenham_line(x0: int, y0: int, x1: int, y1: int) -> list[tuple[int, int]]:
    pts = []
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        pts.append((x, y))
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy
    return pts


def draw_lace_pillow() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    foliage = PAL["foliage"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    white = PAL["white"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under low wooden stand
    for y in range(23, 30):
        for x in range(2, 30):
            d = math.hypot((x - 15.5) / 13.0, (y - 25.8) / 3.8)
            if d <= 1.0:
                px[x, y] = asphalt[0] if d < 0.78 else asphalt[1]

    # 2. Low solid turned wooden stand: lower plinth ring
    plinth_mask = [[False] * w for _ in range(h)]
    for y in range(17, 28):
        for x in range(3, 29):
            if math.hypot((x - 15.5) / 11.8, (y - 22.0) / 5.6) <= 1.0:
                plinth_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not plinth_mask[y][x]:
                continue
            is_edge = any(not in_mask(plinth_mask, w, h, nx, ny) for nx, ny in neighbors4(x, y))
            if is_edge:
                px[x, y] = wood[0]
            else:
                nx_norm = (x - 15.5) / 11.8
                if nx_norm < -0.42:
                    px[x, y] = wood[4]
                elif nx_norm < 0.08:
                    px[x, y] = wood[3]
                elif nx_norm < 0.52:
                    px[x, y] = wood[2]
                else:
                    px[x, y] = wood[1]

    # 3. Low wooden stand: upper circular cradle dish rim
    rim_mask = [[False] * w for _ in range(h)]
    for y in range(12, 26):
        for x in range(2, 30):
            if math.hypot((x - 15.5) / 13.6, (y - 18.0) / 6.9) <= 1.0:
                rim_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not rim_mask[y][x]:
                continue
            is_edge = any(not in_mask(rim_mask, w, h, nx, ny) for nx, ny in neighbors4(x, y))
            if is_edge:
                px[x, y] = wood[0]
            else:
                nx_norm = (x - 15.5) / 13.6
                near_lower_lip = not in_mask(rim_mask, w, h, x, y + 2)
                if near_lower_lip:
                    if nx_norm < -0.25:
                        px[x, y] = wood[6]
                    elif nx_norm < 0.25:
                        px[x, y] = wood[5]
                    elif nx_norm < 0.65:
                        px[x, y] = wood[4]
                    else:
                        px[x, y] = wood[2]
                else:
                    if nx_norm < -0.35:
                        px[x, y] = wood[5]
                    elif nx_norm < 0.15:
                        px[x, y] = wood[4]
                    elif nx_norm < 0.55:
                        px[x, y] = wood[3]
                    else:
                        px[x, y] = wood[2]

    # Subtle carved wood grain accents along the front wooden apron
    for gx, gy, gc in [
        (7, 23, wood[6]),
        (8, 23, wood[5]),
        (13, 24, wood[6]),
        (17, 24, wood[4]),
        (22, 23, wood[3]),
        (10, 26, wood[4]),
        (11, 26, wood[4]),
        (19, 26, wood[2]),
    ]:
        put_px(px, w, h, gx, gy, gc)

    # 4. Padded green dome cushion nestled inside the wooden cradle
    dome_mask = [[False] * w for _ in range(h)]
    dome_idx = [[0] * w for _ in range(h)]
    for x in range(3, 29):
        nx_norm = (x - 15.5) / 12.6
        if abs(nx_norm) <= 1.0:
            span = math.sqrt(1.0 - nx_norm * nx_norm)
            y_top = int(round(14.5 - 10.5 * span))
            y_bot = int(round(16.2 + 5.6 * span))
            for y in range(y_top, y_bot + 1):
                if 0 <= y < h:
                    dome_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not dome_mask[y][x]:
                continue
            is_edge = any(not in_mask(dome_mask, w, h, nx, ny) for nx, ny in neighbors4(x, y))
            if is_edge:
                idx = 0
            else:
                dl = math.hypot((x - 11.2) / 11.2, (y - 8.2) / 7.8)
                dither = 0.04 if ((x + y) % 2 == 0) else -0.04
                v = dl + dither
                if v < 0.28:
                    idx = 6
                elif v < 0.56:
                    idx = 5
                elif v < 0.86:
                    idx = 4
                elif v < 1.15:
                    idx = 3
                elif v < 1.40:
                    idx = 2
                else:
                    idx = 1
            dome_idx[y][x] = idx
            px[x, y] = foliage[idx]

    # 5. Openwork white lace medallion pinned across the top plane of the green dome
    lace_rows = [
        "...##..##..##...",
        ".##..######..##.",
        "#.##.##..##.##.#",
        ".######..######.",
        "#.##.######.##.#",
        ".##..##..##..##.",
        "..####.##.####..",
        "...#..#..#..#...",
    ]
    lace_coords: set[tuple[int, int]] = set()
    for r_idx, row in enumerate(lace_rows):
        for c_idx, ch in enumerate(row):
            if ch == "#":
                lx = 8 + c_idx
                curve_dy = 1 if 11 <= lx <= 20 else 0
                ly = 6 + r_idx + curve_dy
                if in_mask(dome_mask, w, h, lx, ly):
                    lace_coords.add((lx, ly))

    # Crisp 1px cushion shadow directly under the white lace threads
    for lx, ly in lace_coords:
        if (lx, ly + 1) not in lace_coords and in_mask(dome_mask, w, h, lx, ly + 1):
            cur = dome_idx[ly + 1][lx]
            if cur > 1:
                px[lx, ly + 1] = foliage[max(1, cur - 2)]

    for lx, ly in lace_coords:
        s = lx + ly
        if s < 23:
            px[lx, ly] = white[6]
        elif s <= 28:
            px[lx, ly] = white[5]
        else:
            px[lx, ly] = white[4]

    # 6. Working threads leading to 7 small turned wooden bobbins in a neat row along front edge
    bobbin_xs = [6, 9, 12, 15, 18, 21, 24]
    bobbin_ys = [16, 17, 18, 18, 18, 17, 16]
    anchor_xs = [10, 12, 14, 16, 18, 20, 22]

    for i, (bx, by, ax) in enumerate(zip(bobbin_xs, bobbin_ys, anchor_xs)):
        spool_x = bx + (1 if bx < 15 else 0)
        ay = 14 if 11 <= ax <= 20 else 13
        for tx, ty in bresenham_line(ax, ay, spool_x, by - 1):
            if (tx, ty) not in lace_coords:
                put_px(px, w, h, tx, ty, white[3] if tx <= 16 else white[2])

    # Brass lace pins holding the front working edge of the lace
    for px_pin, py_pin, p_col in [
        (11, 14, yellow[5]),
        (14, 14, yellow[5]),
        (17, 14, yellow[4]),
        (20, 14, yellow[4]),
    ]:
        put_px(px, w, h, px_pin, py_pin, p_col)

    # Bobbin dark cedar outlines (all resting cleanly inside/on the front rim, none dangling below)
    for bx, by in zip(bobbin_xs, bobbin_ys):
        draw.rectangle([bx - 1, by, bx + 2, by + 5], fill=cedar[0])
        put_px(px, w, h, bx, by - 1, cedar[0])
        put_px(px, w, h, bx + 1, by - 1, cedar[0])

    # Re-touch thread entry pixel at top of each bobbin spool
    for bx, by in zip(bobbin_xs, bobbin_ys):
        spool_x = bx + (1 if bx < 15 else 0)
        put_px(px, w, h, spool_x, by - 1, white[4] if bx <= 15 else white[3])

    # Bobbin 2x5 turned pear-shaped wooden interiors + white wound thread collars
    for i, (bx, by) in enumerate(zip(bobbin_xs, bobbin_ys)):
        drop = 1 if i >= 5 else 0
        put_px(px, w, h, bx, by, white[5 - drop])
        put_px(px, w, h, bx + 1, by, white[3 - drop])

        put_px(px, w, h, bx, by + 1, cedar[5 - drop])
        put_px(px, w, h, bx + 1, by + 1, cedar[3 - drop])

        put_px(px, w, h, bx, by + 2, cedar[6 - drop])
        put_px(px, w, h, bx + 1, by + 2, cedar[4 - drop])

        put_px(px, w, h, bx, by + 3, cedar[5 - drop])
        put_px(px, w, h, bx + 1, by + 3, cedar[3 - drop])

        put_px(px, w, h, bx, by + 4, cedar[4 - drop])
        put_px(px, w, h, bx + 1, by + 4, cedar[2 - drop])

    return img


def draw_birch_quiver_case() -> Image.Image:
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    white = PAL["white"]
    kuro = PAL["kuro"]
    wood = PAL["wood"]
    floorwood = PAL["floorwood"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the upright lute-shaped case
    for y in range(42, 47):
        for x in range(6, 27):
            d = math.hypot((x - 16.2) / 9.2, (y - 44.5) / 2.4)
            if d <= 1.0:
                px[x, y] = asphalt[0] if d < 0.76 else asphalt[1]

    # 2. Construct classic upright lute silhouette: narrow pegbox/neck + plump pear body
    lid_mask = [[False] * w for _ in range(h)]
    cx_lid = 14.5
    for y in range(2, 42):
        if y == 2:
            hw = 2.6
        elif y == 3:
            hw = 3.6
        elif y == 4:
            hw = 4.2
        elif y == 5:
            hw = 4.5
        elif y == 6:
            hw = 4.2
        elif 7 <= y <= 14:
            hw = 3.5
        elif 15 <= y <= 31:
            s = math.sin(0.5 * math.pi * (y - 14) / 17.0) ** 1.15
            hw = 3.5 + 7.2 * s
        else:
            hw = 10.7 * math.sqrt(max(0.0, 1.0 - ((y - 31) / 10.2) ** 2))

        for x in range(w):
            if abs(x - cx_lid) <= hw:
                lid_mask[y][x] = True

    # Extrude 3/4 depth shell to the right and bottom for solid 3D case volume
    total_mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if not lid_mask[y][x]:
                continue
            for dy in range(0, 4):
                for dx in range(0, 4):
                    if dx * dx + dy * dy <= 13:
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < w and 0 <= ny < h:
                            total_mask[ny][nx] = True

    shell_mask = [[total_mask[y][x] and not lid_mask[y][x] for x in range(w)] for y in range(h)]
    is_outer = [
        [
            total_mask[y][x]
            and any(not in_mask(total_mask, w, h, nx, ny) for nx, ny in neighbors4(x, y))
            for x in range(w)
        ]
        for y in range(h)
    ]
    is_seam = [
        [
            lid_mask[y][x]
            and not is_outer[y][x]
            and (in_mask(shell_mask, w, h, x + 1, y) or in_mask(shell_mask, w, h, x, y + 1))
            for x in range(w)
        ]
        for y in range(h)
    ]

    # 3. Shade white birch-bark vaulted top/lid plane and deeper side/bottom shell wall
    lid_idx = [[0] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if not total_mask[y][x]:
                continue
            if is_outer[y][x]:
                px[x, y] = white[0]
                continue

            if lid_mask[y][x]:
                if 2 <= y <= 6:
                    # Clearly visible top plane of the tilted pegbox hood
                    idx = 6 if x <= 16 else 5
                elif y == 7:
                    # Subtle crease under the pegbox top bevel
                    idx = 4 if x <= 13 else 3
                elif 8 <= y <= 15:
                    if x <= 12:
                        idx = 6
                    elif x <= 14:
                        idx = 5
                    elif x <= 16:
                        idx = 4
                    else:
                        idx = 3
                else:
                    # Domed pear body: upper swell faces upward toward top-left light
                    dl = math.hypot((x - 10.5) / 11.0, (y - 22.0) / 11.5)
                    dither = 0.035 if ((x + y) % 2 == 0) else -0.035
                    v = dl + dither
                    if v < 0.44:
                        idx = 6
                    elif v < 0.78:
                        idx = 5
                    elif v < 1.08:
                        idx = 4
                    elif v < 1.38:
                        idx = 3
                    else:
                        idx = 2
                lid_idx[y][x] = idx
                px[x, y] = white[idx]
            else:
                # 3/4 side & bottom case shell depth
                if y < 24:
                    idx = 2 if x < 21 else 1
                else:
                    if x < 14 and y >= 40:
                        idx = 2
                    elif x + y >= 66:
                        idx = 0
                    else:
                        idx = 1
                px[x, y] = white[idx]

    # 4. Horizontal black birch-bark stripes and lenticels wrapping across the 3D volume
    def add_birch_stripe(y_base: int, x0: int, x1: int, thick: int = 1, on_lid: bool = True) -> None:
        target_mask = lid_mask if on_lid else shell_mask
        for x in range(x0, x1 + 1):
            cy = y_base + (1 if (on_lid and 11 <= x <= 18 and y_base >= 19) else 0)
            for dy in range(thick):
                yy = cy + dy
                if not in_mask(target_mask, w, h, x, yy):
                    continue
                if is_outer[yy][x]:
                    px[x, yy] = kuro[0]
                    continue
                at_tip = (x == x0 or x == x1)
                if dy > 0 and at_tip:
                    continue
                if at_tip:
                    px[x, yy] = kuro[2] if on_lid else kuro[1]
                elif x == x0 + 1 or x == x1 - 1:
                    px[x, yy] = kuro[1]
                else:
                    px[x, yy] = kuro[0]
                # Papery bark peel shadow under thicker stripes
                if on_lid and dy == thick - 1 and not at_tip:
                    sy = yy + 1
                    if in_mask(lid_mask, w, h, x, sy) and not is_outer[sy][x]:
                        px[x, sy] = white[max(2, lid_idx[sy][x] - 2)]

    add_birch_stripe(4, 13, 16, thick=1, on_lid=True)
    add_birch_stripe(9, 11, 15, thick=1, on_lid=True)
    add_birch_stripe(12, 14, 18, thick=1, on_lid=True)
    add_birch_stripe(13, 19, 21, thick=1, on_lid=False)

    add_birch_stripe(18, 9, 14, thick=2, on_lid=True)
    add_birch_stripe(20, 15, 21, thick=1, on_lid=True)
    add_birch_stripe(21, 22, 24, thick=1, on_lid=False)

    add_birch_stripe(23, 6, 12, thick=2, on_lid=True)
    add_birch_stripe(26, 13, 19, thick=1, on_lid=True)
    add_birch_stripe(29, 4, 10, thick=2, on_lid=True)
    add_birch_stripe(29, 25, 28, thick=1, on_lid=False)

    add_birch_stripe(32, 15, 23, thick=2, on_lid=True)
    add_birch_stripe(33, 25, 28, thick=1, on_lid=False)
    add_birch_stripe(35, 6, 13, thick=2, on_lid=True)
    add_birch_stripe(38, 12, 19, thick=1, on_lid=True)
    add_birch_stripe(42, 12, 17, thick=1, on_lid=False)

    # 5. Crisp fitted dark wood/leather case rim seam separating vaulted lid from deep shell
    for y in range(h):
        for x in range(w):
            if is_seam[y][x]:
                px[x, y] = wood[2] if (x + y) < 48 else wood[1]

    # 6. Fitted leather straps (neck collar + diagonal carry strap with brass buckle)
    # Horizontal neck collar strap
    for y in (14, 15):
        for x in range(w):
            if not total_mask[y][x]:
                continue
            if is_outer[y][x]:
                px[x, y] = floorwood[0]
            elif lid_mask[y][x]:
                if y == 14:
                    px[x, y] = floorwood[4] if x <= 14 else floorwood[3]
                else:
                    px[x, y] = floorwood[1]
            else:
                px[x, y] = floorwood[2] if y == 14 else floorwood[1]

    # Diagonal leather strap wrapped snugly across the pear body and around the 3D side wall
    for y in range(19, 39):
        for x in range(w):
            if not total_mask[y][x]:
                continue
            yc = 21.0 + (x - 6) * 0.67 if lid_mask[y][x] else 33.0 + (x - 24) * 1.0
            dy = y - yc
            if -1.6 <= dy <= 1.6:
                if is_outer[y][x]:
                    px[x, y] = floorwood[0]
                elif not lid_mask[y][x]:
                    if dy < -0.7 or dy > 0.85:
                        px[x, y] = floorwood[0]
                    else:
                        px[x, y] = floorwood[2] if dy < 0.0 else floorwood[1]
                else:
                    if dy < -0.85:
                        px[x, y] = floorwood[1]
                    elif dy > 0.85:
                        px[x, y] = floorwood[0]
                    elif dy < 0.0:
                        px[x, y] = floorwood[5] if x <= 11 else (floorwood[4] if x <= 18 else floorwood[3])
                    else:
                        px[x, y] = floorwood[4] if x <= 10 else (floorwood[3] if x <= 18 else floorwood[2])

    # Brass strap buckle on the diagonal leather strap
    buckle_pixels = [
        (13, 25, yellow[0]),
        (14, 25, yellow[5]),
        (15, 25, yellow[4]),
        (16, 25, yellow[0]),
        (13, 26, yellow[4]),
        (14, 26, yellow[5]),
        (15, 26, floorwood[2]),
        (16, 26, yellow[3]),
        (13, 27, yellow[0]),
        (14, 27, yellow[3]),
        (15, 27, yellow[2]),
        (16, 27, yellow[0]),
        (14, 28, yellow[0]),
        (15, 28, yellow[0]),
    ]
    for bx, by, bcol in buckle_pixels:
        if in_mask(total_mask, w, h, bx, by):
            px[bx, by] = bcol

    # 7. Prominent brass clasp latching the lid seam on the upper-mid pear body
    draw.rectangle([21, 22, 25, 27], fill=yellow[0])
    for cy in (24, 25, 26):
        if in_mask(total_mask, w, h, 26, cy):
            px[26, cy] = yellow[0]

    clasp_interior = [
        (22, 23, yellow[5]),
        (23, 23, yellow[4]),
        (24, 23, yellow[2]),
        (22, 24, yellow[4]),
        (23, 24, yellow[3]),
        (24, 24, yellow[5]),
        (25, 24, yellow[3]),
        (22, 25, yellow[3]),
        (23, 25, yellow[4]),
        (24, 25, yellow[3]),
        (25, 25, yellow[2]),
        (22, 26, yellow[2]),
        (23, 26, yellow[2]),
        (24, 26, yellow[1]),
        (25, 26, yellow[1]),
    ]
    for cx, cy, ccol in clasp_interior:
        if in_mask(total_mask, w, h, cx, cy):
            px[cx, cy] = ccol

    # Secondary small brass latch on the upper neck seam
    neck_latch = [
        (17, 9, yellow[0]),
        (18, 9, yellow[0]),
        (19, 9, yellow[0]),
        (17, 10, yellow[0]),
        (18, 10, yellow[5]),
        (19, 10, yellow[3]),
        (20, 10, yellow[0]),
        (17, 11, yellow[0]),
        (18, 11, yellow[0]),
        (19, 11, yellow[0]),
    ]
    for lx, ly, lcol in neck_latch:
        if in_mask(total_mask, w, h, lx, ly):
            px[lx, ly] = lcol

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGBS:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image contains no opaque pixels")


def main() -> None:
    random.seed(1337)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-leaf-lace-pillow", (32, 32), draw_lace_pillow()),
        ("fa-elven-birch-bark-quiver-case", (32, 48), draw_birch_quiver_case()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()