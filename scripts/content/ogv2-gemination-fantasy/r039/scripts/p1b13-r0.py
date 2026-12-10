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


def hex_to_rgba(hx):
    hx = hx.lstrip("#")
    return (int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def is_border_4(mask, x, y):
    return (
        (x - 1, y) not in mask
        or (x + 1, y) not in mask
        or (x, y - 1) not in mask
        or (x, y + 1) not in mask
    )


def bresenham_points(x0, y0, x1, y1):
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


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"Pixel index {idx} has non-binary alpha {a}")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Pixel index {idx} RGB {(r, g, b)} not in locked palette")
    if opaque_count == 0:
        raise ValueError("Sprite has no opaque pixels")


def draw_knit_cable_bolster():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    red = PAL["red"]
    cream = PAL["cream"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow underneath cylinder and tassels
    draw.rectangle([7, 13, 25, 14], fill=pave[0])
    draw.rectangle([9, 13, 23, 14], fill=ink[0])
    put(px, w, h, 7, 14, (0, 0, 0, 0))
    put(px, w, h, 25, 14, (0, 0, 0, 0))

    # Left & right tassel contact shadows
    for sx in range(2, 6):
        put(px, w, h, sx, 12, ink[0] if sx in (3, 4) else pave[0])
    for sx in range(2, 5):
        put(px, w, h, sx, 13, pave[0])
    for sx in range(26, 30):
        put(px, w, h, sx, 12, ink[0] if sx in (27, 28) else pave[0])
    for sx in range(27, 30):
        put(px, w, h, sx, 13, pave[0])

    # 2. Red cylindrical wool bolster body (x=7..24, pinched at ends)
    bolster_mask = set()
    for x in range(7, 25):
        if x in (7, 24):
            y0, y1 = 3, 11
        elif x in (8, 23):
            y0, y1 = 2, 12
        else:
            y0, y1 = 1, 13
        for y in range(y0, y1 + 1):
            bolster_mask.add((x, y))

    for (x, y) in bolster_mask:
        if is_border_4(bolster_mask, x, y):
            put(px, w, h, x, y, red[0])
            continue

        # Top-left lighting falloff along cylinder length
        right_falloff = 1 if x >= 19 else 0

        if y <= 2:
            idx = max(1, 3 - right_falloff)
        elif y == 7:
            # Knit stitch specular row along upper front face
            if x <= 16 and (x % 2 == 1):
                idx = 5
            else:
                idx = max(2, 4 - right_falloff)
        elif y == 8:
            # Textured rib row
            rib = 1 if ((x + y) % 3 == 0 and x <= 18) else 0
            idx = min(5, max(2, 4 - right_falloff + rib - (1 if x % 2 == 0 else 0)))
        elif y == 9:
            knit = 1 if (x % 2 == 1 and x <= 17) else 0
            idx = max(1, 3 - right_falloff + knit - (1 if x >= 21 else 0))
        elif y == 10:
            knit = -1 if (x % 2 == 0) else 0
            idx = max(1, 3 - right_falloff + knit)
        elif y == 11:
            idx = max(1, 2 - right_falloff)
        else:
            idx = 1

        put(px, w, h, x, y, red[idx])

    # Gathered end pleats radiating from cinched ends
    put(px, w, h, 7, 7, red[4])
    put(px, w, h, 8, 7, red[5])
    put(px, w, h, 7, 8, red[1])
    put(px, w, h, 8, 8, red[2])
    put(px, w, h, 7, 9, red[3])
    put(px, w, h, 8, 10, red[1])

    put(px, w, h, 24, 7, red[3])
    put(px, w, h, 23, 7, red[4])
    put(px, w, h, 24, 8, red[1])
    put(px, w, h, 23, 8, red[1])
    put(px, w, h, 24, 9, red[2])
    put(px, w, h, 23, 10, red[1])

    # 3. Thick cream cable braid along the crown (3/4 top plane: y=1..6, x=7..24)
    # 4-px repeating interlocking S-twist cable matrix for rows y=2..5
    cable_rows = {
        2: [0, 6, 5, 1],
        3: [5, 6, 1, 4],
        4: [2, 1, 5, 3],
        5: [0, 3, 4, 2],
    }

    for x in range(9, 23):
        t = (x - 9) % 4
        shade_drop = 1 if x >= 19 else 0

        # Crown top edge: puff peaks at t in (1, 2)
        if t in (1, 2):
            put(px, w, h, x, 1, cream[0])
        else:
            put(px, w, h, x, 1, red[0])

        for y in range(2, 6):
            c_idx = cable_rows[y][t]
            if c_idx > 1:
                c_idx = max(2, c_idx - shade_drop)
            put(px, w, h, x, y, cream[c_idx])

        # Bottom outline of braid at y=6 + cast shadow on red wool below puffs
        if t == 0:
            put(px, w, h, x, 6, red[1])
        else:
            put(px, w, h, x, 6, cream[0])
            if t in (2, 3) and x < 22:
                put(px, w, h, x, 7, red[2] if x < 18 else red[1])

    # Tapered cable braid ends tucking into left (x=7..8) and right (x=23..24) cinches
    put(px, w, h, 8, 2, cream[0])
    put(px, w, h, 8, 3, cream[5])
    put(px, w, h, 8, 4, cream[6])
    put(px, w, h, 8, 5, cream[3])
    put(px, w, h, 8, 6, cream[0])
    put(px, w, h, 7, 4, cream[0])
    put(px, w, h, 7, 5, cream[4])
    put(px, w, h, 7, 6, cream[0])

    put(px, w, h, 23, 2, cream[0])
    put(px, w, h, 23, 3, cream[4])
    put(px, w, h, 23, 4, cream[5])
    put(px, w, h, 23, 5, cream[2])
    put(px, w, h, 23, 6, cream[0])
    put(px, w, h, 24, 4, cream[0])
    put(px, w, h, 24, 5, cream[3])
    put(px, w, h, 24, 6, cream[0])

    # 4. Gathered cord cinches and flared cream tassels at both ends
    # Template for left tassel (x=1..6, y=3..12); '.' = leave existing pixel
    left_tassel = [
        "..00..",  # y=3
        ".05600",  # y=4
        "056565",  # y=5
        "041454",  # y=6
        ".05511",  # y=7
        "045444",  # y=8
        "031332",  # y=9
        ".03200",  # y=10
        ".020..",  # y=11
        "..0...",  # y=12
    ]

    for dy, row_str in enumerate(left_tassel):
        y = 3 + dy
        for dx, ch in enumerate(row_str):
            if ch == ".":
                continue
            val = int(ch)
            # Left tassel (bright top-left lit)
            lx = 1 + dx
            put(px, w, h, lx, y, cream[val])
            # Right tassel (mirrored, 1 shade darker on interior for top-left lighting)
            rx = 30 - dx
            r_val = val if val <= 1 else max(2, val - 1)
            put(px, w, h, rx, y, cream[r_val])

    return img


def draw_solstice_pudding():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    ink = PAL["ink"]
    pave = PAL["pavement"]
    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    fwood = PAL["floorwood"]
    brick = PAL["brick"]
    white = PAL["white"]
    foliage = PAL["foliage"]

    # 1. Contact shadow beneath low wooden platter
    shadow_mask = set()
    for y in range(24, 31):
        for x in range(2, 30):
            nx = (x - 15.8) / 13.0
            ny = (y - 26.6) / 3.8
            if nx * nx + ny * ny <= 1.0:
                shadow_mask.add((x, y))
    for (x, y) in shadow_mask:
        if is_border_4(shadow_mask, x, y):
            put(px, w, h, x, y, pave[0])
        else:
            put(px, w, h, x, y, ink[0])

    # 2. Low wooden platter in 3/4 top-down view (top plane + front vertical lip)
    top_platter = set()
    bot_platter = set()
    for y in range(17, 29):
        for x in range(2, 30):
            nx = (x - 15.5) / 13.5
            ny_top = (y - 22.0) / 4.4
            ny_bot = (y - 24.0) / 4.4
            if nx * nx + ny_top * ny_top <= 1.0:
                top_platter.add((x, y))
            if nx * nx + ny_bot * ny_bot <= 1.0 and y >= 22:
                bot_platter.add((x, y))

    platter_mask = top_platter | bot_platter
    for (x, y) in platter_mask:
        if is_border_4(platter_mask, x, y):
            put(px, w, h, x, y, wood[0])
            continue

        if (x, y) not in top_platter:
            # Front thickness / side wall of platter
            if x < 12:
                col = wood[4] if (x + y) % 3 != 0 else wood[3]
            elif x < 20:
                col = wood[3] if y == 26 else wood[2]
            else:
                col = wood[2] if x < 24 else wood[1]
            put(px, w, h, x, y, col)
        else:
            nx = (x - 15.5) / 13.5
            ny = (y - 22.0) / 4.4
            r2 = nx * nx + ny * ny
            # Front lip boundary line separating top rim from front vertical face
            if (x, y + 1) not in top_platter and (x, y + 1) in platter_mask:
                col = wood[5] if x < 14 else (wood[4] if x < 21 else wood[3])
            elif r2 >= 0.60:
                # Raised wooden rim
                light = -0.6 * nx - 0.8 * ny
                if light > 0.35:
                    col = wood[6]
                elif light > -0.05:
                    col = wood[5]
                elif light > -0.45:
                    col = wood[4]
                else:
                    col = wood[3]
                # Subtle horizontal wood grain streak
                if (x + 2 * y) % 7 == 0 and col != wood[6]:
                    col = wood[3] if light > 0 else wood[2]
            else:
                # Recessed inner platter well + cast shadow from pudding
                if x >= 15 and y >= 21:
                    col = wood[1]
                elif nx < -0.3 and ny < 0:
                    col = wood[2]
                else:
                    col = wood[3] if x < 15 else wood[2]
            put(px, w, h, x, y, col)

    # 3. Dark domed pudding sitting centered on platter
    pudding_mask = set()
    for y in range(6, 25):
        for x in range(5, 27):
            if y <= 21:
                nx = (x - 15.5) / 10.6
                ny = (21.2 - y) / 15.0
                if nx * nx + ny * ny <= 1.0:
                    pudding_mask.add((x, y))
            else:
                nx = (x - 15.5) / 10.6
                ny = (y - 21.2) / 3.2
                if nx * nx + ny * ny <= 1.0:
                    pudding_mask.add((x, y))

    rng = random.Random(2026)
    fruit_specks = {}
    for (x, y) in sorted(pudding_mask):
        roll = rng.random()
        if roll < 0.08:
            fruit_specks[(x, y)] = brick[2]
        elif roll < 0.14:
            fruit_specks[(x, y)] = brick[1]
        elif roll < 0.18:
            fruit_specks[(x, y)] = fwood[2]
        elif roll < 0.24:
            fruit_specks[(x, y)] = dwood[1]

    for (x, y) in pudding_mask:
        if is_border_4(pudding_mask, x, y):
            put(px, w, h, x, y, dwood[0])
            continue

        # 3D dome normal for top-left lighting
        sx = (x - 15.5) / 10.8
        sy = (y - 17.5) / 10.8
        sz2 = max(0.05, 1.0 - min(0.95, sx * sx + sy * sy))
        sz = math.sqrt(sz2)
        dot = -0.55 * sx - 0.58 * sy + 0.60 * sz

        if dot > 0.68:
            col = dwood[5]
        elif dot > 0.44:
            col = dwood[4]
        elif dot > 0.18:
            col = dwood[3]
        elif dot > -0.08:
            col = dwood[2]
        else:
            col = dwood[1]

        if (x, y) in fruit_specks and y >= 13 and not is_border_4(pudding_mask, x, y + 1):
            # Keep deepest shadow side quieter so volume reads cleanly
            if dot > -0.05:
                col = fruit_specks[(x, y)]

        put(px, w, h, x, y, col)

    # 4. White icing cap on top dome plane with thick rounded drips over the front
    icing_bottom = {
        6: 12,
        7: 15,
        8: 16,
        9: 15,
        10: 13,
        11: 17,
        12: 19,
        13: 19,
        14: 16,
        15: 14,
        16: 17,
        17: 20,
        18: 20,
        19: 17,
        20: 13,
        21: 15,
        22: 17,
        23: 16,
        24: 13,
        25: 12,
    }

    icing_mask = {
        (x, y)
        for (x, y) in pudding_mask
        if x in icing_bottom and y <= icing_bottom[x]
    }

    # Cast shadow of white icing drips onto dark pudding face immediately below
    for (x, y) in icing_mask:
        for (sx, sy) in ((x, y + 1), (x + 1, y + 1)):
            if (sx, sy) in pudding_mask and (sx, sy) not in icing_mask:
                if not is_border_4(pudding_mask, sx, sy):
                    put(px, w, h, sx, sy, dwood[0] if sy == y + 1 else dwood[1])

    for (x, y) in icing_mask:
        # Outer dome boundary of icing uses white[0] (material-matched outline)
        if is_border_4(pudding_mask, x, y):
            put(px, w, h, x, y, white[0])
            continue

        # Lower/side drip boundary against pudding
        bot_out = (x, y + 1) not in icing_mask
        right_out = (x + 1, y) not in icing_mask
        left_out = (x - 1, y) not in icing_mask

        if bot_out:
            put(px, w, h, x, y, white[0])
            continue
        if right_out and y >= 13:
            put(px, w, h, x, y, white[0])
            continue
        if left_out and y >= 14:
            put(px, w, h, x, y, white[1])
            continue

        # Smooth glossy 3/4 crown shading on icing
        sx = (x - 15.5) / 10.5
        sy = (y - 13.5) / 9.5
        dot = -0.58 * sx - 0.62 * sy + 0.52

        if dot > 0.78:
            col = white[6]
        elif dot > 0.52:
            col = white[5]
        elif dot > 0.25:
            col = white[4]
        elif dot > 0.0:
            col = white[3]
        else:
            col = white[2]

        put(px, w, h, x, y, col)

    # Glossy specular beads near rounded drip tips
    put(px, w, h, 8, 14, white[6])
    put(px, w, h, 12, 17, white[6])
    put(px, w, h, 12, 18, white[5])
    put(px, w, h, 17, 18, white[6])
    put(px, w, h, 17, 19, white[5])
    put(px, w, h, 22, 15, white[5])

    # 5. Two pointed holly leaves on the crown (x=7..24, y=2..9)
    holly_rows = [
        "...0..........0...",  # y=2: upper prickly spines at x=10, 21
        "00.000......000.00",  # y=3: outer pointed leaf tips at x=7, 24
        ".0565400..0034540.",  # y=4
        ".0046540000345300.",  # y=5
        "..03465400345320..",  # y=6
        ".0023464003532200.",  # y=7: lower-outer spines at x=8, 23
        "...003300002200...",  # y=8
        ".....0......0.....",  # y=9: lower-inner spines at x=12, 19
    ]

    holly_pixels = {}
    for dy, row_str in enumerate(holly_rows):
        y = 2 + dy
        for dx, ch in enumerate(row_str):
            if ch != ".":
                x = 7 + dx
                holly_pixels[(x, y)] = foliage[int(ch)]

    # Subtle contact shadow of holly leaves onto white icing crown
    for (hx, hy) in holly_pixels:
        for sy in (hy + 1,):
            if (hx, sy) in icing_mask and (hx, sy) not in holly_pixels:
                if not is_border_4(pudding_mask, hx, sy):
                    put(px, w, h, hx, sy, white[2] if hx < 16 else white[1])

    for (hx, hy), col in holly_pixels.items():
        put(px, w, h, hx, hy, col)

    return img


def draw_rosehip_cluster(px, w, h, cx, cy, right_shaded=False):
    cwhite = PAL["coolwhite"]
    white = PAL["white"]
    red = PAL["red"]
    dwood = PAL["darkwood"]

    C = cwhite[0]
    W = white[6] if not right_shaded else cwhite[5]
    S5 = cwhite[5] if not right_shaded else cwhite[4]
    S4 = cwhite[4] if not right_shaded else cwhite[3]
    S3 = cwhite[3] if not right_shaded else cwhite[2]
    S2 = cwhite[2] if not right_shaded else cwhite[1]

    R0 = red[0]
    R1 = red[1]
    R2 = red[2]
    R3 = red[3]
    R4 = red[4]
    R5 = red[5]
    K = dwood[0]

    # 11x9 cluster (dx = -5..+5, dy = -4..+4):
    # Top 4 rows: puffy 3/4 white snow cap with 3 scalloped lobes
    # Lower 5 rows: 3 plump scarlet rosehips (left, front-center, right) with calyx tips
    grid = [
        [None, None, C, C, C, C, C, C, C, None, None],       # dy = -4
        [None, C, W, W, S5, S5, S4, S4, S3, C, None],        # dy = -3
        [C, W, W, S5, S5, S5, S4, S4, S3, S2, C],            # dy = -2
        [C, S5, S4, S2, C, S5, S4, S3, C, S2, C],            # dy = -1
        [R0, R1, R3, C, R0, R1, C, R1, R0, C, R0],           # dy =  0
        [R0, R5, R4, R1, R5, R4, R3, R1, R4, R3, R0],        # dy = +1
        [R0, R3, R2, R1, R4, R3, R2, R1, R3, R2, R0],        # dy = +2
        [None, R0, K, R0, R3, R2, R1, R0, K, R0, None],      # dy = +3
        [None, None, None, None, R0, K, R0, None, None, None, None],  # dy = +4
    ]

    for row_idx, row in enumerate(grid):
        y = cy - 4 + row_idx
        for col_idx, col in enumerate(row):
            if col is not None:
                x = cx - 5 + col_idx
                put(px, w, h, x, y, col)


def draw_frosted_rosehips():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    ink = PAL["ink"]
    pave = PAL["pavement"]
    cwhite = PAL["coolwhite"]
    white = PAL["white"]
    wood = PAL["wood"]
    soil = PAL["soil"]

    # 1. Contact shadow beneath snowy root mound
    shadow_mask = set()
    for y in range(26, 31):
        for x in range(4, 28):
            nx = (x - 15.6) / 11.6
            ny = (y - 28.0) / 2.4
            if nx * nx + ny * ny <= 1.0:
                shadow_mask.add((x, y))
    for (x, y) in shadow_mask:
        if is_border_4(shadow_mask, x, y):
            put(px, w, h, x, y, pave[0])
        else:
            put(px, w, h, x, y, ink[0])

    # 2. One snowy root mound in 3/4 top-down view (x=4..27, y=21..29)
    mound_top = {
        4: 25, 5: 24, 6: 23, 7: 23, 8: 22, 9: 22,
        10: 21, 11: 21, 12: 21, 13: 22, 14: 21, 15: 21,
        16: 21, 17: 21, 18: 22, 19: 21, 20: 21, 21: 22,
        22: 22, 23: 22, 24: 23, 25: 23, 26: 24, 27: 25,
    }
    mound_bot = {
        4: 26, 5: 27, 6: 27, 7: 28, 8: 28, 9: 28,
        10: 29, 11: 29, 12: 29, 13: 29, 14: 29, 15: 29,
        16: 29, 17: 29, 18: 29, 19: 29, 20: 29, 21: 29,
        22: 28, 23: 28, 24: 28, 25: 27, 26: 27, 27: 26,
    }

    mound_mask = set()
    for x in range(4, 28):
        for y in range(mound_top[x], mound_bot[x] + 1):
            mound_mask.add((x, y))

    for (x, y) in mound_mask:
        if is_border_4(mound_mask, x, y):
            put(px, w, h, x, y, cwhite[0])
            continue

        dy = y - mound_top[x]
        # Top snowy plane vs lower front snow slope
        if dy <= 2:
            if x < 15:
                col = white[6] if (x + y) % 4 != 0 else cwhite[5]
            elif x < 21:
                col = cwhite[5]
            else:
                col = cwhite[4]
        elif dy <= 4:
            if x < 13:
                col = cwhite[5] if dy == 3 else cwhite[4]
            elif x < 20:
                col = cwhite[4] if dy == 3 else cwhite[3]
            else:
                col = cwhite[3] if dy == 3 else cwhite[2]
        else:
            col = cwhite[2] if x < 16 else cwhite[1]
        put(px, w, h, x, y, col)

    # Exposed gnarled woody root toes peeking from lower front of snowy mound
    root_toes = [
        # Front-left root toe
        (8, 27, wood[3]), (9, 27, wood[4]), (10, 27, wood[2]),
        (7, 28, wood[0]), (8, 28, wood[0]), (9, 28, wood[2]), (10, 28, wood[0]),
        (9, 29, wood[0]),
        (8, 26, cwhite[2]), (9, 26, cwhite[2]),
        # Front-center root toe
        (15, 27, wood[4]), (16, 27, wood[2]),
        (14, 28, wood[0]), (15, 28, wood[3]), (16, 28, soil[1]), (17, 28, wood[0]),
        (15, 29, wood[0]), (16, 29, wood[0]),
        (15, 26, cwhite[1]), (16, 26, cwhite[1]),
        # Front-right root toe
        (21, 27, wood[3]), (22, 27, wood[2]),
        (20, 28, wood[0]), (21, 28, wood[1]), (22, 28, wood[0]), (23, 28, wood[0]),
        (21, 26, cwhite[1]), (22, 26, cwhite[1]),
    ]
    for (rx, ry, rcol) in root_toes:
        put(px, w, h, rx, ry, rcol)

    # 3. Three crooked bare canes rising from the snowy mound
    canes = [
        # Left crooked cane
        [(10, 23), (8, 20), (9, 17), (6, 14)],
        # Center crooked cane
        [(15, 22), (17, 18), (14, 14), (16, 8)],
        # Right crooked cane
        [(20, 23), (23, 20), (22, 17), (25, 15)],
    ]

    # Dimple snow shadows where the 3 canes emerge from the mound
    snow_sockets = [
        (9, 23, cwhite[3]), (10, 24, cwhite[2]), (11, 24, cwhite[1]), (12, 23, cwhite[2]),
        (14, 22, cwhite[3]), (15, 23, cwhite[2]), (16, 23, cwhite[1]), (17, 22, cwhite[1]),
        (19, 23, cwhite[2]), (20, 24, cwhite[1]), (21, 24, cwhite[1]), (22, 23, cwhite[1]),
    ]
    for (sx, sy, scol) in snow_sockets:
        put(px, w, h, sx, sy, scol)

    all_cane_cores = []
    for waypoints in canes:
        left_pts = []
        for i in range(len(waypoints) - 1):
            x0, y0 = waypoints[i]
            x1, y1 = waypoints[i + 1]
            seg = bresenham_points(x0, y0, x1, y1)
            if i > 0:
                seg = seg[1:]
            left_pts.extend(seg)
        cane_core = {}
        base_y = waypoints[0][1]
        for (cx, cy) in left_pts:
            cane_core[(cx, cy)] = "L"
            cane_core[(cx + 1, cy)] = "R"
        all_cane_cores.append((cane_core, base_y))

    # Outline each cane with wood[0] (except bottom socket edge embedded in snow)
    for cane_core, base_y in all_cane_cores:
        for (cx, cy) in cane_core:
            for (nx, ny) in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                if (nx, ny) not in cane_core:
                    if ny > base_y:
                        continue
                    put(px, w, h, nx, ny, wood[0])

    # Paint woody interior of each cane with top-left lighting and node bands
    for idx_c, (cane_core, base_y) in enumerate(all_cane_cores):
        for (cx, cy), side in cane_core.items():
            if side == "L":
                if cy % 4 == 0:
                    col = wood[3]
                elif idx_c < 2:
                    col = wood[5] if cy < 19 else wood[4]
                else:
                    col = wood[4]
            else:
                col = wood[2] if (cy % 3 == 0 or idx_c == 2) else wood[3]
            put(px, w, h, cx, cy, col)

    # Sharp bare thorns along the crooked knees of all 3 canes
    thorns = [
        # Left cane thorns
        (7, 20, wood[3]), (6, 20, wood[0]),
        (11, 17, wood[2]), (12, 17, wood[0]),
        # Center cane thorns
        (14, 19, wood[0]), (15, 19, wood[3]),
        (18, 12, wood[0]), (17, 12, wood[2]),
        # Right cane thorns
        (25, 20, wood[2]), (26, 20, wood[0]),
        (20, 17, wood[0]), (21, 17, wood[3]),
    ]
    for (tx, ty, tcol) in thorns:
        put(px, w, h, tx, ty, tcol)

    # 4. Three terminal clusters of plump scarlet rosehips under white snow caps
    draw_rosehip_cluster(px, w, h, 6, 12, right_shaded=False)
    draw_rosehip_cluster(px, w, h, 16, 5, right_shaded=False)
    draw_rosehip_cluster(px, w, h, 25, 13, right_shaded=True)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-knit-cable-bolster", (32, 16), draw_knit_cable_bolster),
        ("fa-solstice-pudding", (32, 32), draw_solstice_pudding),
        ("fa-frosted-rosehips", (32, 32), draw_frosted_rosehips),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()