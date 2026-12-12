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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h and color is not None:
        img.putpixel((x, y), color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
                )


def draw_lakeshore_skipping_stone():
    """16x16 flat charcoal pebble with broad white stripe crossing top oval and down one edge to sand."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    K = RAMP["kuro"]
    W = RAMP["white"]
    S = RAMP["soil"]
    C = RAMP["cream"]

    tokens = {
        ".": None,
        "K0": K[0], "K1": K[1], "K2": K[2], "K3": K[3], "K4": K[4], "K5": K[5],
        "W0": W[0], "W1": W[1], "W2": W[2], "W3": W[3], "W4": W[4], "W5": W[5], "W6": W[6],
        "S0": S[0], "S1": S[1], "S3": S[3], "S4": S[4], "S5": S[5],
        "C4": C[4],
    }

    rows = [
        ".  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .",
        ".  .  .  .  K0 W0 W0 W0 K0 K0 K0 K0 .  .  .  .",
        ".  .  K0 K0 K4 W6 W5 W4 K4 K3 K3 K2 K0 K0 .  .",
        ".  K0 K4 K5 K5 K4 W6 W5 W4 K3 K3 K3 K2 K2 K0 .",
        ".  K0 K4 K5 K4 K4 K3 W5 W5 W4 K3 K3 K2 K2 K0 .",
        ".  K0 K3 K4 K4 K3 K3 K3 W5 W4 W3 K3 K2 K1 K0 .",
        ".  K0 K2 K3 K4 K4 K3 K3 W3 W4 W3 K2 K1 K1 K0 .",
        ".  K0 K2 K2 K2 K2 K2 K2 W2 W2 W1 K1 K1 K1 K0 .",
        ".  K0 K2 K2 K2 K2 K1 K1 W2 W1 W1 K1 K1 K1 K0 .",
        ".  .  K0 K2 K2 K1 K1 K1 W2 W1 W1 K1 K1 K0 .  .",
        ".  .  S0 K0 K0 K1 K1 K1 W1 W1 W0 K0 K0 S0 .  .",
        ".  S0 S3 S4 S0 K0 K0 K0 W0 W0 K0 S0 S5 S4 S0 .",
        ".  S0 S4 S5 S3 S1 S0 S5 C4 S5 S1 S4 C4 S3 S0 .",
        ".  .  S0 S0 S0 S1 S3 S4 S4 S3 S1 S0 S0 S0 .  .",
        ".  .  .  .  .  S0 S0 S0 S0 S0 S0 .  .  .  .  .",
        ".  .  .  .  .  .  .  .  .  .  .  .  .  .  .  .",
    ]

    for y, line in enumerate(rows):
        cols = line.split()
        if len(cols) != 16:
            raise ValueError(f"Row {y} length mismatch: {len(cols)}")
        for x, tok in enumerate(cols):
            c = tokens[tok]
            if c is not None:
                put_px(img, x, y, c)

    return img


def draw_split_redwood_cone():
    """32x48 young redwood keeping one dense green branch tier on left, snapped crown with pale splinter above reddish trunk."""
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    A = RAMP["aka"]
    CD = RAMP["cedar"]
    CR = RAMP["cream"]
    F = RAMP["foliage"]
    S = RAMP["soil"]

    # 1. Ground contact shadow (3/4 oval footprint under root flare)
    for y in range(41, 47):
        for x in range(10, 29):
            dx = (x - 19.0) / 9.2
            dy = (y - 43.7) / 2.6
            d = dx * dx + dy * dy
            if d <= 1.0:
                put_px(img, x, y, S[1] if d < 0.56 else S[0])
    # Slight leftward shadow lobe from heavy left bough tier
    for y in range(42, 46):
        for x in range(8, 15):
            dx = (x - 11.5) / 4.0
            dy = (y - 43.8) / 1.8
            if dx * dx + dy * dy <= 1.0:
                if img.getpixel((x, y))[3] == 0:
                    put_px(img, x, y, S[0])

    # 2. Reddish redwood trunk with flared 3/4 roots (y=14..44)
    trunk_bounds = {}
    for y in range(14, 42):
        if y <= 18:
            xl, xr = 16, 22
        elif y <= 28:
            xl, xr = 16, 23
        elif y <= 35:
            xl, xr = 15, 23
        elif y == 36:
            xl, xr = 15, 24
        elif y == 37:
            xl, xr = 14, 24
        elif y == 38:
            xl, xr = 14, 25
        elif y == 39:
            xl, xr = 13, 25
        elif y == 40:
            xl, xr = 12, 26
        else:
            xl, xr = 11, 27
        trunk_bounds[y] = (xl, xr)

    for y, (xl, xr) in trunk_bounds.items():
        span = max(1, xr - xl)
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                put_px(img, x, y, A[0])
                continue
            t = (x - xl) / span
            if t < 0.28:
                idx = 4
            elif t < 0.54:
                idx = 3
            elif t < 0.78:
                idx = 2
            else:
                idx = 1

            # Fibrous vertical/diagonal redwood bark ridges and crevices
            if (x + (y // 4)) % 3 == 0:
                idx = max(1, idx - 1)
            elif t < 0.34 and (y + x) % 5 in (0, 1):
                idx = min(5, idx + 1)

            # Cast shadow from the overhanging left green branch tier onto trunk
            if 26 <= y <= 34 and x <= 19:
                idx = max(1, idx - 2)
            elif y == 35 and x <= 18:
                idx = max(1, idx - 1)

            put_px(img, x, y, A[idx])

    # 3/4 flared root toes at bottom of trunk (y=42..44)
    root_rows = {
        42: [
            (11, A[0]), (12, A[4]), (13, A[4]), (14, A[3]), (15, A[2]), (16, A[0]),
            (17, A[3]), (18, A[5]), (19, A[4]), (20, A[3]), (21, A[2]), (22, A[0]),
            (23, A[2]), (24, A[2]), (25, A[1]), (26, A[1]), (27, A[0]),
        ],
        43: [
            (11, A[0]), (12, A[0]), (13, A[3]), (14, A[0]), (15, A[0]),
            (17, A[0]), (18, A[4]), (19, A[3]), (20, A[2]), (21, A[0]),
            (23, A[0]), (24, A[1]), (25, A[1]), (26, A[0]),
        ],
        44: [
            (18, A[0]), (19, A[0]), (20, A[0]),
        ],
    }
    for y, entries in root_rows.items():
        for x, col in entries:
            put_px(img, x, y, col)

    # Small snapped deadwood stub on bare right side of trunk (no green foliage)
    stub_pixels = [
        (24, 25, A[0]), (25, 25, CD[0]),
        (23, 26, A[2]), (24, 26, A[1]), (25, 26, CR[4]), (26, 26, CD[0]),
        (23, 27, A[1]), (24, 27, A[0]), (25, 27, CD[3]), (26, 27, CD[0]),
        (23, 28, A[0]), (24, 28, A[0]),
    ]
    for x, y, col in stub_pixels:
        put_px(img, x, y, col)

    # 3. Snapped crown & tall pale splinter above the reddish trunk (y=2..16)
    splinter_rows = {
        2:  [(18, CD[0])],
        3:  [(17, CD[0]), (18, CR[6]), (19, CD[0])],
        4:  [(17, CD[0]), (18, CR[6]), (19, CR[5]), (20, CD[0])],
        5:  [(16, CD[0]), (17, CR[6]), (18, CR[5]), (19, CR[4]), (20, CD[0])],
        6:  [(16, CD[0]), (17, CR[6]), (18, CR[5]), (19, CD[5]), (20, CD[0]), (21, CD[0])],
        7:  [(15, CD[0]), (16, CR[5]), (17, CR[6]), (18, CR[4]), (19, CD[4]), (20, CD[0]), (21, CR[5]), (22, CD[0])],
        8:  [(15, CD[0]), (16, CR[5]), (17, CR[5]), (18, CR[4]), (19, CD[3]), (20, CR[4]), (21, CD[5]), (22, CD[0])],
        9:  [(15, CD[0]), (16, CR[4]), (17, CR[5]), (18, CD[5]), (19, CD[3]), (20, CR[5]), (21, CD[4]), (22, CD[0])],
        10: [(15, CD[0]), (16, CR[4]), (17, CR[5]), (18, CR[4]), (19, CD[4]), (20, CD[5]), (21, CD[3]), (22, CD[0])],
        11: [(15, A[0]),  (16, CR[5]), (17, CR[6]), (18, CD[5]), (19, CD[3]), (20, CR[4]), (21, CD[4]), (22, CD[3]), (23, A[0])],
        12: [(15, A[0]),  (16, CR[5]), (17, CR[5]), (18, CD[4]), (19, A[4]),  (20, CD[4]), (21, CR[4]), (22, CD[2]), (23, A[0])],
        13: [(15, A[0]),  (16, A[4]),  (17, CR[5]), (18, CR[4]), (19, CD[3]), (20, CR[4]), (21, CD[3]), (22, A[2]),  (23, A[0])],
        14: [(16, A[0]),  (17, A[4]),  (18, CR[4]), (19, CR[3]), (20, CD[3]), (21, A[2]),  (22, A[1])],
        15: [(16, A[0]),  (17, A[4]),  (18, A[4]),  (19, CR[3]), (20, A[3]),  (21, A[2]),  (22, A[1])],
        16: [(19, CD[2])],
    }
    for y, entries in splinter_rows.items():
        for x, col in entries:
            put_px(img, x, y, col)

    # 4. Supporting branch limb peek underneath left foliage tier
    limb_pixels = [
        (13, 31, A[0]), (14, 31, A[2]), (15, 31, A[2]), (16, 31, A[1]),
        (13, 32, A[0]), (14, 32, A[1]), (15, 32, A[0]), (16, 32, A[0]),
    ]
    for x, y, col in limb_pixels:
        put_px(img, x, y, col)

    # 5. Dense green branch tier on left side (x=1..18, y=17..35)
    fol = [[False] * w for _ in range(h)]
    ellipses = [
        (13.2, 21.6, 5.2, 4.1),
        (9.2, 23.0, 6.4, 4.8),
        (5.6, 25.4, 4.6, 4.3),
        (5.2, 28.8, 3.9, 3.8),
        (9.8, 29.4, 4.5, 4.2),
        (14.2, 27.2, 4.1, 3.8),
    ]
    for y in range(16, 36):
        for x in range(1, 19):
            for cx, cy, rx, ry in ellipses:
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    fol[y][x] = True
                    break

    # Feathery conifer spray tips & drooping needle tufts for authentic redwood silhouette
    extra_tufts = [
        (1, 25), (2, 24), (2, 25), (2, 26),
        (1, 28), (2, 28), (2, 29),
        (3, 32), (4, 32), (4, 33),
        (6, 33), (7, 33), (7, 34),
        (9, 34), (10, 34), (10, 35), (11, 34),
        (12, 32), (13, 32), (13, 33),
        (4, 20), (5, 20), (7, 18), (8, 18),
        (17, 23), (18, 24), (18, 25), (18, 26),
    ]
    for x, y in extra_tufts:
        if 0 <= x < w and 0 <= y < h:
            fol[y][x] = True

    # Carve two small notches under lower fringe so drooping bough tufts separate cleanly
    notches = [(5, 33), (8, 34), (12, 33), (16, 31)]
    for x, y in notches:
        fol[y][x] = False

    for y in range(16, 36):
        for x in range(1, 19):
            if not fol[y][x]:
                continue
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < w and 0 <= ny < h) or not fol[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                put_px(img, x, y, F[0])
                continue

            # 3/4 top plane horizon vs front drooping conifer needle skirts
            h_top = 22.8 + 0.24 * (16 - x) + 0.65 * math.sin(x * 0.95)
            h_mid = 27.0 + 0.20 * (16 - x) + 0.75 * math.cos(x * 1.05)

            if y <= h_top:
                # Visible 3/4 top surface of the redwood bough tier
                shade = 4
                if x <= 13 and y <= h_top - 1.1:
                    shade = 5
                # Sunlit top-left needle clusters
                if (x in (6, 7, 8) and y in (20, 21)) or (x in (11, 12, 13) and y in (18, 19)) or (x in (3, 4, 5) and y in (23, 24)):
                    shade = 6
                # Overlapping upper spray crease
                if 6 <= x <= 15 and abs(y - (19.8 + 0.32 * (15 - x))) < 0.52:
                    shade = 3
                if x >= 16:
                    shade = min(shade, 4)
                put_px(img, x, y, F[shade])
            elif y <= h_mid:
                # Upper-front layered needle tufts
                tuft = ((x + (y // 2)) // 2) % 3
                if tuft == 0 and x <= 12:
                    shade = 4
                elif tuft == 2 or x >= 15:
                    shade = 2
                else:
                    shade = 3
                put_px(img, x, y, F[shade])
            else:
                # Lower drooping needle skirt & deep underside shadow
                tuft = (x + y) % 3
                if y >= h_mid + 2.3 or x >= 14:
                    shade = 1
                elif tuft == 0 and x <= 9:
                    shade = 3
                elif tuft == 1:
                    shade = 2
                else:
                    shade = 1
                put_px(img, x, y, F[shade])

    # Keep unused ImageDraw reference valid if needed
    _ = draw
    return img


def draw_outlined_pixels(img, pixels, outline_col):
    """Draws 4-neighbor outline around a list of (x, y, color) pixels, then fills cores."""
    w, h = img.size
    core_coords = {(x, y) for x, y, _ in pixels}
    for x, y, _ in pixels:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in core_coords:
                if img.getpixel((nx, ny))[3] == 0:
                    put_px(img, nx, ny, outline_col)
    for x, y, col in pixels:
        put_px(img, x, y, col)


def draw_egg_burr(img, x0, y0, width, height, st, cr, cd):
    """Draws a 3/4 top-down broad egg-shaped teasel burr with lit rounded top dome and spiny front barrel."""
    x1 = x0 + width - 1
    y1 = y0 + height - 1
    dome_end = y0 + max(3, int(round(height * 0.36)))

    mask = set()
    for y in range(y0, y1 + 1):
        if y == y0 or y == y1:
            xs = range(x0 + 2, x1 - 1)
        elif y == y0 + 1 or y == y1 - 1:
            xs = range(x0 + 1, x1)
        else:
            xs = range(x0, x1 + 1)
        for x in xs:
            mask.add((x, y))

    for x, y in mask:
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in mask:
                is_edge = True
                break
        if is_edge:
            # Left/top outline in dark straw[0], shadowed right/bottom outline in cedar[0]
            out_col = cd[0] if (x >= x0 + width // 2 + 1 or y >= y1 - 1) else st[0]
            put_px(img, x, y, out_col)
            continue

        rel_x = (x - (x0 + 1)) / max(1.0, (width - 3))
        if y <= dome_end:
            # 3/4 rounded top plane of the seed head
            if y == y0 + 2 and abs(x - (x0 + width // 2 - 1)) == 0:
                # Subtle central spiral crown pore
                col = st[3]
            elif rel_x < 0.35 and y <= dome_end - 1:
                col = cr[6] if (x == x0 + 2 and y == y0 + 2) else cr[5]
            elif rel_x < 0.72:
                col = st[5] if y < dome_end else cr[4]
            else:
                col = st[4] if y < dome_end else st[3]
            put_px(img, x, y, col)
        else:
            # Spiny honeycomb front barrel
            is_spine = ((x + y) % 2 == 0)
            if y == y1 - 1:
                col = st[2] if rel_x < 0.45 else (cd[2] if rel_x < 0.75 else cd[1])
            elif is_spine:
                if rel_x < 0.30:
                    col = cr[4]
                elif rel_x < 0.65:
                    col = st[4] if y < y1 - 2 else st[3]
                else:
                    col = cd[4] if y < y1 - 2 else st[2]
            else:
                if rel_x < 0.30:
                    col = st[2]
                elif rel_x < 0.65:
                    col = st[1]
                else:
                    col = cd[1]
            put_px(img, x, y, col)


def draw_wild_teasel_pair():
    """32x32 two dry tan seed heads on forked stalks, broad egg-shaped burrs with long upturned bracts cupping bases."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    ST = RAMP["straw"]
    CR = RAMP["cream"]
    CD = RAMP["cedar"]
    S = RAMP["soil"]

    # 1. Soft opaque contact shadow on ground (y=28..30)
    for x in range(12, 21):
        put_px(img, x, 28, S[1] if 14 <= x <= 18 else S[0])
    for x in range(10, 23):
        put_px(img, x, 29, S[1] if 12 <= x <= 20 else S[0])
    for x in range(12, 21):
        put_px(img, x, 30, S[0])

    # 2. Dry curled basal bract-leaves at the stalk fork node
    basal_leaves = [
        (13, 25, ST[3]), (12, 25, ST[3]), (11, 24, ST[4]), (10, 23, CR[4]),
        (18, 26, ST[2]), (19, 25, ST[3]), (20, 25, ST[3]), (21, 24, ST[4]),
    ]
    draw_outlined_pixels(img, basal_leaves, ST[0])

    # 3. Shared base stem & forked prickly stalks
    stalk_pixels = [
        # Main lower stem (y=24..29)
        (15, 29, ST[2]), (16, 29, ST[1]),
        (15, 28, ST[3]), (16, 28, ST[2]),
        (15, 27, ST[3]), (16, 27, ST[2]),
        (15, 26, ST[4]), (16, 26, ST[2]),
        (15, 25, ST[4]), (16, 25, ST[2]),
        (15, 24, ST[4]), (16, 24, ST[2]),
        # Left forked stalk rising to left head base (x=7..8, y=15)
        (14, 23, ST[4]), (15, 23, ST[2]),
        (13, 22, ST[4]), (14, 22, ST[2]),
        (12, 21, ST[4]), (13, 21, ST[2]),
        (11, 20, ST[4]), (12, 20, ST[2]), (10, 20, ST[3]),  # tiny stem prickle
        (10, 19, ST[4]), (11, 19, ST[2]),
        (9, 18, ST[4]),  (10, 18, ST[2]),
        (8, 17, ST[4]),  (9, 17, ST[2]),  (7, 17, ST[4]),   # tiny stem prickle
        (7, 16, ST[4]),  (8, 16, ST[2]),
        (7, 15, ST[3]),  (8, 15, ST[2]),
        # Right forked stalk rising to right head base (x=23..24, y=19)
        (16, 23, ST[3]), (17, 23, ST[2]),
        (18, 22, ST[4]), (19, 22, ST[2]),
        (20, 21, ST[4]), (21, 21, ST[2]), (22, 21, ST[2]),  # tiny stem prickle
        (21, 20, ST[4]), (22, 20, ST[2]),
        (23, 19, ST[3]), (24, 19, ST[2]),
    ]
    draw_outlined_pixels(img, stalk_pixels, ST[0])

    # 4. Long upturned lateral bracts cupping each seed head base
    # Left seed head lateral bracts (burr occupies x=4..11, y=2..14 -> 1px cupping gaps at x=3 and x=12)
    left_outer_bract = [
        (6, 15, ST[3]), (5, 15, ST[4]), (4, 15, ST[4]), (3, 15, CR[4]),
        (2, 14, CR[4]),
        (1, 13, CR[4]), (1, 12, CR[5]), (1, 11, CR[5]), (1, 10, CR[5]),
        (1, 9, CR[5]),  (1, 8, CR[5]),  (1, 7, CR[5]),  (1, 6, CR[5]),
        (1, 5, CR[4]),  (2, 4, CR[5]),
    ]
    left_inner_bract = [
        (9, 15, ST[2]), (10, 15, ST[3]), (11, 15, ST[3]), (12, 15, ST[4]),
        (13, 14, ST[4]),
        (14, 13, ST[4]), (14, 12, ST[4]), (14, 11, ST[4]), (14, 10, ST[5]),
        (14, 9, ST[5]),  (14, 8, ST[5]),  (14, 7, ST[5]),  (14, 6, CR[4]),
        (13, 5, CR[4]),
    ]

    # Right seed head lateral bracts (burr occupies x=20..27, y=7..18 -> 1px cupping gaps at x=19 and x=28)
    right_inner_bract = [
        (22, 19, ST[3]), (21, 19, ST[4]), (20, 19, ST[4]), (19, 19, CR[4]),
        (18, 18, CR[4]),
        (17, 17, CR[4]), (17, 16, CR[4]), (17, 15, CR[5]), (17, 14, CR[5]),
        (17, 13, CR[5]), (17, 12, CR[5]), (17, 11, CR[5]), (17, 10, CR[4]),
        (18, 9, CR[5]),
    ]
    right_outer_bract = [
        (25, 19, ST[2]), (26, 19, ST[3]), (27, 19, ST[3]), (28, 19, ST[4]),
        (29, 18, ST[4]),
        (30, 17, ST[3]), (30, 16, ST[4]), (30, 15, ST[4]), (30, 14, ST[4]),
        (30, 13, ST[4]), (30, 12, ST[5]), (30, 11, ST[5]), (30, 10, ST[5]),
        (29, 9, CR[4]),
    ]

    draw_outlined_pixels(img, left_outer_bract, ST[0])
    draw_outlined_pixels(img, left_inner_bract, ST[0])
    draw_outlined_pixels(img, right_inner_bract, ST[0])
    draw_outlined_pixels(img, right_outer_bract, ST[0])

    # 5. Broad egg-shaped burrs in 3/4 perspective
    draw_egg_burr(img, x0=4, y0=2, width=8, height=13, st=ST, cr=CR, cd=CD)
    draw_egg_burr(img, x0=20, y0=7, width=8, height=12, st=ST, cr=CR, cd=CD)

    # 6. Front-cupping 3/4 upturned bracts overlapping the base of each burr
    front_bract_details = [
        # Left head front-left, center-front, and front-right upturned bract cusps
        (4, 16, ST[0]), (5, 16, ST[4]), (5, 17, ST[0]), (5, 14, CR[4]), (5, 13, CR[5]), (4, 13, ST[0]),
        (7, 16, ST[0]), (8, 16, ST[3]), (8, 17, ST[0]), (8, 15, ST[4]), (8, 14, CR[4]), (7, 14, ST[0]), (9, 14, ST[0]),
        (10, 16, ST[3]), (10, 17, ST[0]), (11, 16, ST[0]), (10, 14, ST[4]), (10, 13, ST[5]), (11, 13, ST[0]),
        # Right head front-left, center-front, and front-right upturned bract cusps
        (20, 20, ST[0]), (21, 20, ST[4]), (21, 21, ST[0]), (21, 18, CR[4]), (21, 17, CR[5]), (20, 17, ST[0]),
        (23, 20, ST[0]), (24, 20, ST[3]), (24, 21, ST[0]), (24, 19, ST[4]), (24, 18, CR[4]), (23, 18, ST[0]), (25, 18, ST[0]),
        (26, 20, ST[3]), (26, 21, ST[0]), (27, 20, ST[0]), (26, 18, ST[4]), (26, 17, ST[4]), (27, 17, ST[0]),
    ]
    for x, y, col in front_bract_details:
        put_px(img, x, y, col)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lakeshore-skipping-stone", (16, 16), draw_lakeshore_skipping_stone()),
        ("fa-split-redwood-cone", (32, 48), draw_split_redwood_cone()),
        ("fa-wild-teasel-pair", (32, 32), draw_wild_teasel_pair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()