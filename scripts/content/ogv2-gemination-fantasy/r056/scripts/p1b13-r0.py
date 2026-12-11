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
ALLOWED_RGB = {rgba[:3] for cols in RAMP.values() for rgba in cols}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def validate_image(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Illegal RGB {(r, g, b)} at ({x}, {y})")


def draw_chalk_capped_clay_spire():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    brick = RAMP["brick"]
    white = RAMP["white"]
    concrete = RAMP["concrete"]
    soil = RAMP["soil"]
    ink = RAMP["ink"]

    # 1. Soft opaque contact shadow beneath the spire & wide overhang (shifted slightly bottom-right)
    shadow_rows = {
        27: (8, 23, soil[0], ink[0]),
        28: (6, 25, soil[0], ink[0]),
        29: (7, 26, soil[0], ink[0]),
        30: (10, 24, soil[0], ink[0]),
    }
    for y, (x0, x1, outer_c, inner_c) in shadow_rows.items():
        draw.line([(x0, y), (x1, y)], fill=outer_c)
        if x1 - x0 >= 4:
            draw.line([(x0 + 2, y), (x1 - 2, y)], fill=inner_c)

    # 2. Narrow rust-red clay spire with eroded horizontal strata & flared base
    spire_bounds = {
        13: (11, 19),
        14: (11, 19),
        15: (11, 19),
        16: (11, 19),
        17: (11, 18),
        18: (10, 19),  # clay stratum rib 1
        19: (10, 19),
        20: (11, 18),  # eroded pinch
        21: (10, 19),
        22: (9, 20),   # clay stratum rib 2
        23: (9, 20),
        24: (10, 19),  # lower groove
        25: (9, 21),   # flared pedestal skirt
        26: (8, 22),
        27: (7, 23),
        28: (8, 22),
        29: (11, 19),
    }

    spire_pixels = set()
    for y, (lx, rx) in spire_bounds.items():
        for x in range(lx, rx + 1):
            spire_pixels.add((x, y))

    for y, (lx, rx) in spire_bounds.items():
        span = max(1, rx - lx)
        for x in range(lx, rx + 1):
            is_edge = (
                x == lx
                or x == rx
                or (x, y + 1) not in spire_pixels
            )
            if is_edge:
                put_px(img, x, y, brick[0])
                continue

            t = (x - lx) / span
            if t < 0.27:
                idx = 5
            elif t < 0.50:
                idx = 4
            elif t < 0.74:
                idx = 3
            elif t < 0.88:
                idx = 2
            else:
                idx = 1

            # Horizontal clay strata highlights and recessed erosion rings
            if y in (19, 22, 26):
                if t < 0.36:
                    idx = min(6, idx + 1)
            elif y in (20, 24):
                idx = max(1, idx - 1)

            # Deep cast shadow directly beneath the projecting front edge of the chalk slab
            deep_limit = 16
            if 12 <= x <= 15:
                deep_limit = 17
            elif x >= 16:
                deep_limit = 18

            if y <= deep_limit - 1:
                col = brick[0]
            elif y == deep_limit:
                col = brick[1]
            elif y == deep_limit + 1:
                col = brick[2] if t < 0.65 else brick[1]
            else:
                col = brick[idx]

            put_px(img, x, y, col)

    # Small fallen chalk and clay rubble crumbs at base
    put_px(img, 5, 28, white[3])
    put_px(img, 6, 28, concrete[1])
    put_px(img, 5, 29, concrete[0])
    put_px(img, 6, 29, concrete[0])

    put_px(img, 24, 28, brick[4])
    put_px(img, 25, 28, brick[1])
    put_px(img, 24, 29, brick[0])
    put_px(img, 25, 29, brick[0])

    # 3. Wide tilted chalk slab (tilted down left -> right, bright flat top, projecting front edge)
    # Per-column (top_back, top_front, face_bot) for x in 2..29
    slab_cols = {
        2: (5, 6, 8),
        3: (4, 7, 10),
        4: (3, 8, 11),
        5: (2, 8, 11),
        6: (1, 9, 12),
        7: (1, 9, 12),
        8: (1, 9, 12),
        9: (1, 10, 13),
        10: (1, 10, 13),
        11: (1, 10, 14),
        12: (1, 11, 14),
        13: (1, 11, 15),
        14: (2, 11, 15),
        15: (2, 11, 15),
        16: (2, 11, 15),
        17: (2, 12, 15),
        18: (3, 12, 15),
        19: (3, 12, 15),
        20: (3, 12, 15),
        21: (4, 12, 15),
        22: (4, 12, 15),
        23: (4, 12, 15),
        24: (5, 12, 15),
        25: (5, 12, 15),
        26: (5, 11, 14),
        27: (6, 11, 14),
        28: (6, 10, 13),
        29: (7, 9, 11),
    }

    # Dark recessed underside shadow shelf under the overhanging wings next to the spire
    for x in range(6, 11):
        ub = slab_cols[x][2] + 1
        put_px(img, x, ub, concrete[0] if x < 9 else ink[0])
    for x in range(20, 26):
        ub = slab_cols[x][2] + 1
        put_px(img, x, ub, ink[0] if x <= 22 else concrete[0])

    slab_pixels = set()
    for x, (tb, _tf, fb) in slab_cols.items():
        for y in range(tb, fb + 1):
            slab_pixels.add((x, y))

    for x, (tb, tf, fb) in slab_cols.items():
        for y in range(tb, fb + 1):
            # Outer silhouette outline of the chalk material
            is_left_ext = (x - 1, y) not in slab_pixels
            is_right_ext = (x + 1, y) not in slab_pixels
            is_top_ext = (x, y - 1) not in slab_pixels
            is_bot_ext = (x, y + 1) not in slab_pixels

            if is_bot_ext or (is_right_ext and y >= tf):
                put_px(img, x, y, concrete[0])
                continue
            if is_top_ext or is_left_ext or is_right_ext:
                # Dark chalk ramp outline, slightly lighter on top-left lit rim
                put_px(img, x, y, concrete[1] if (x < 18 and y <= tf) else concrete[0])
                continue

            if y < tf:
                # Bright flat top plane of the tilted chalk slab
                if x + y * 2 < 34:
                    col = white[6]
                elif x < 23:
                    col = white[5]
                else:
                    col = white[4]
                put_px(img, x, y, col)
            elif y == tf:
                # Crisp front bevel lip separating flat top from vertical chalk cliff
                if x < 17:
                    col = white[6]
                elif x < 24:
                    col = white[5]
                else:
                    col = white[3]
                put_px(img, x, y, col)
            else:
                # Front chalk cliff face showing blocky vertical fissures & top-left lighting
                if x < 10:
                    col = white[3] if y == tf + 1 else white[2]
                elif x < 17:
                    col = white[2] if y == tf + 1 else white[1]
                elif x < 23:
                    col = white[1] if y == tf + 1 else white[0]
                else:
                    col = white[0] if y == tf + 1 else concrete[1]

                # Vertical chalk cleavage cracks on front edge
                if x in (8, 14, 21) and y > tf:
                    col = white[0] if x < 15 else concrete[1]
                put_px(img, x, y, col)

    # Subtle flat-plane chalk surface weathered lines following the tilt
    for px, py in [(8, 4), (9, 4), (10, 5), (17, 6), (18, 6), (19, 7), (22, 8), (23, 8)]:
        put_px(img, px, py, white[4])
    for px, py in [(12, 8), (13, 8), (14, 9)]:
        put_px(img, px, py, white[5])

    return img


def draw_leaf_blade(img, p0, p1, p2, half_w, shade_shift=0):
    foliage = RAMP["foliage"]
    interior = {}
    steps = 48
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        cx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        cy = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]

        # Smooth strap-leaf taper: thick mid-blade, tapered tip
        taper = math.sin(math.pi * (0.12 + 0.84 * t))
        r = max(0.65, half_w * taper)

        # Tangent normal to orient top-left lighting across the blade width
        tx = 2 * mt * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0])
        ty = 2 * mt * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1])
        tlen = max(1e-5, math.hypot(tx, ty))
        nx, ny = -ty / tlen, tx / tlen
        if ny > 0:
            nx, ny = -nx, -ny

        ir = int(math.ceil(r)) + 1
        for dy in range(-ir, ir + 1):
            for dx in range(-ir, ir + 1):
                px, py = int(round(cx)) + dx, int(round(cy)) + dy
                dist = math.hypot(px - cx, py - cy)
                if dist <= r:
                    # Project offset onto upward-facing leaf normal for smooth sheen
                    off = (px - cx) * nx + (py - cy) * ny
                    norm_v = off / max(0.5, r)
                    prev = interior.get((px, py))
                    if prev is None or dist < prev[0]:
                        interior[(px, py)] = (dist, norm_v, t)

    # 1px dark foliage[0] outline around the smooth blade
    outline = set()
    for (px, py) in interior:
        for ox, oy in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)):
            if (ox, oy) not in interior:
                outline.add((ox, oy))

    for (ox, oy) in outline:
        put_px(img, ox, oy, foliage[0])

    for (px, py), (_dist, norm_v, t) in interior.items():
        if norm_v > 0.32 and 0.22 < t < 0.75:
            idx = 6
        elif norm_v >= 0.0:
            idx = 5
        elif norm_v > -0.45:
            idx = 4
        else:
            idx = 3
        idx = max(1, min(6, idx + shade_shift))
        put_px(img, px, py, foliage[idx])


def draw_stem_curve(img, pts):
    foliage = RAMP["foliage"]
    core = []
    seen = set()
    for idx in range(len(pts) - 1):
        x0, y0 = pts[idx]
        x1, y1 = pts[idx + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0)) * 3 + 1
        for s in range(steps + 1):
            t = s / steps
            px = int(round(x0 + (x1 - x0) * t))
            py = int(round(y0 + (y1 - y0) * t))
            if (px, py) not in seen:
                seen.add((px, py))
                core.append((px, py))

    core_set = set(core)
    for (px, py) in core:
        for ox, oy in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)):
            if (ox, oy) not in core_set:
                put_px(img, ox, oy, foliage[0])

    for i, (px, py) in enumerate(core):
        shade = foliage[5] if i > len(core) * 0.25 else foliage[4]
        put_px(img, px, py, shade)


def draw_chunky_bluebell(img, cx, cy):
    blue = RAMP["blue"]
    navy = RAMP["navy"]
    foliage = RAMP["foliage"]

    # Short calyx cap connecting stem to drooping bell
    put_px(img, cx - 1, cy, foliage[0])
    put_px(img, cx, cy, foliage[4])
    put_px(img, cx + 1, cy, foliage[0])

    # Plump rounded 3/4 bell dome (top-left highlight, shaded right)
    row1 = [blue[0], blue[5], blue[4], blue[2], blue[0]]
    row2 = [blue[0], blue[4], blue[3], blue[2], blue[0]]
    for dx, col in enumerate(row1, start=-2):
        put_px(img, cx + dx, cy + 1, col)
    for dx, col in enumerate(row2, start=-2):
        put_px(img, cx + dx, cy + 2, col)

    # Flared chunky bell skirt & scalloped 3-petal rim with dark interior depth
    row3 = [blue[0], blue[5], blue[4], blue[3], blue[2], blue[1], blue[0]]
    row4 = [blue[0], blue[3], navy[1], blue[4], navy[1], blue[2], blue[0]]
    for dx, col in enumerate(row3, start=-3):
        put_px(img, cx + dx, cy + 3, col)
    for dx, col in enumerate(row4, start=-3):
        put_px(img, cx + dx, cy + 4, col)

    # Bottom outline closing the flared petal lobes cleanly
    for dx in range(-2, 3):
        put_px(img, cx + dx, cy + 5, blue[0])


def draw_bluebell_bud(img, cx, cy):
    blue = RAMP["blue"]
    foliage = RAMP["foliage"]
    put_px(img, cx, cy, foliage[3])
    put_px(img, cx - 1, cy, foliage[0])
    put_px(img, cx + 1, cy, foliage[0])
    for dy, cols in ((1, [blue[0], blue[5], blue[2], blue[0]]), (2, [blue[0], blue[3], blue[1], blue[0]])):
        for i, col in enumerate(cols):
            put_px(img, cx - 1 + i, cy + dy, col)
    put_px(img, cx, cy + 3, blue[0])
    put_px(img, cx + 1, cy + 3, blue[0])


def draw_bluebell_bank():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    foliage = RAMP["foliage"]
    ink = RAMP["ink"]

    # 1. Ground contact shadow beneath the low leaf fan
    shadow_spans = {
        28: (3, 25),
        29: (2, 27),
        30: (4, 24),
    }
    for y, (x0, x1) in shadow_spans.items():
        draw.line([(x0, y), (x1, y)], fill=foliage[0])
        draw.line([(x0 + 2, y), (x1 - 2, y)], fill=ink[0])

    # 2. Back tier of smooth green leaves fanning out from crown (9, 26)
    draw_leaf_blade(img, (8, 25), (5, 20), (2, 22), 1.45, shade_shift=-1)
    draw_leaf_blade(img, (10, 25), (15, 20), (20, 22), 1.5, shade_shift=-1)
    draw_leaf_blade(img, (11, 26), (19, 21), (27, 24), 1.65, shade_shift=-1)

    # 3. Two distinct bent stems rising on the left and arching over to the right
    stem_upper = [(6, 25), (4, 19), (4, 11), (6, 4), (10, 2), (16, 2), (22, 2), (28, 4)]
    stem_lower = [(9, 25), (8, 19), (8, 14), (10, 12), (14, 11), (20, 11), (26, 12)]
    draw_stem_curve(img, stem_upper)
    draw_stem_curve(img, stem_lower)

    # 4. Mid & front smooth green leaves completing the low lush fan
    draw_leaf_blade(img, (8, 26), (4, 24), (2, 27), 1.65, shade_shift=0)
    draw_leaf_blade(img, (11, 27), (18, 24), (26, 28), 1.75, shade_shift=0)
    draw_leaf_blade(img, (8, 27), (6, 28), (4, 29), 1.45, shade_shift=0)
    draw_leaf_blade(img, (10, 27), (15, 28), (19, 29), 1.55, shade_shift=0)

    # 5. Rows of chunky blue bells hanging to one side along both bent stems
    # Upper row along stem_upper
    for bx, by in ((10, 3), (16, 3), (22, 3)):
        put_px(img, bx, by - 1, foliage[3])
        draw_chunky_bluebell(img, bx, by)
    draw_bluebell_bud(img, 28, 5)

    # Lower staggered row along stem_lower
    for bx, by in ((14, 12), (20, 12), (26, 13)):
        put_px(img, bx, by - 1, foliage[3])
        draw_chunky_bluebell(img, bx, by)

    return img


def draw_hollow_bark_canoe():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = RAMP["wood"]
    cedar = RAMP["cedar"]
    darkwood = RAMP["darkwood"]
    ink = RAMP["ink"]

    # 1. Contact shadow only under the resting central belly (leaving lifted ends clear above ground)
    draw.line([(6, 13), (25, 13)], fill=darkwood[0])
    draw.line([(7, 14), (24, 14)], fill=darkwood[0])
    draw.line([(9, 14), (22, 14)], fill=ink[0])

    # Column profiles for x = 1..30:
    # Back rim, dark front rim (with jagged notch at x=13..17), and curved bottom belly
    y_back = {
        1: 2, 2: 1, 3: 1, 4: 2, 5: 2, 6: 3, 7: 3, 8: 3,
        9: 4, 10: 4, 11: 4, 12: 4, 13: 4, 14: 4, 15: 4,
        16: 4, 17: 4, 18: 4, 19: 4, 20: 4, 21: 4,
        22: 3, 23: 3, 24: 3, 25: 2, 26: 2, 27: 2, 28: 1, 29: 1, 30: 2,
    }
    y_front = {
        1: 3, 2: 3, 3: 4, 4: 5, 5: 6, 6: 6, 7: 7, 8: 7,
        9: 8, 10: 8, 11: 8, 12: 8,
        13: 10, 14: 11, 15: 9, 16: 10, 17: 8,  # jagged sawtooth split in front rim
        18: 8, 19: 8, 20: 8, 21: 8,
        22: 7, 23: 7, 24: 7, 25: 6, 26: 6, 27: 5, 28: 4, 29: 3, 30: 3,
    }
    y_bot = {
        1: 4, 2: 6, 3: 7, 4: 9, 5: 10, 6: 11, 7: 12, 8: 12,
        9: 13, 10: 13, 11: 13, 12: 13, 13: 13, 14: 13, 15: 13,
        16: 13, 17: 13, 18: 13, 19: 13, 20: 13, 21: 13,
        22: 12, 23: 12, 24: 11, 25: 11, 26: 10, 27: 9, 28: 7, 29: 6, 30: 4,
    }

    # 2. Fill concave hollow interior (top plane, ~35-45% height) and rugged exterior oak bark front face
    for x in range(1, 31):
        yb = y_back[x]
        yf = y_front[x]
        ybt = y_bot[x]

        # Lifted prow & stern tip outlines
        if x in (1, 30):
            for y in range(yb, ybt + 1):
                put_px(img, x, y, darkwood[0])
            continue

        # Back rim outline + top-lit inner bark thickness edge
        put_px(img, x, yb, wood[0] if x < 24 else darkwood[0])
        if yb + 1 < yf:
            if x < 6:
                rim_hi = wood[4]
            elif x < 23:
                rim_hi = cedar[5] if x % 5 != 0 else wood[5]
            else:
                rim_hi = cedar[4]
            put_px(img, x, yb + 1, rim_hi)

        # Concave inner bark hollow (shaded inside left lifted end, sunlit across concave floor & right slope)
        for y in range(yb + 2, yf):
            depth_t = (y - (yb + 1)) / max(1, (yf - (yb + 1)))
            if x <= 6:
                col = wood[2] if depth_t < 0.5 else wood[3]
            elif x <= 10:
                col = wood[4] if depth_t < 0.5 else wood[5]
            elif x <= 24:
                col = wood[5] if depth_t < 0.4 else (cedar[5] if depth_t > 0.72 else wood[6])
            else:
                # Right lifted inner wall directly faces top-left light
                col = cedar[5] if depth_t < 0.6 else cedar[6]

            # Subtle longitudinal wood-grain striation along concave floor
            if y == yb + 2 and x in (11, 12, 18, 19, 20):
                col = wood[4]
            put_px(img, x, y, col)

        # Exterior rugged oak bark front face (between dark front rim and bottom outline)
        for y in range(yf + 1, ybt):
            if x < 9:
                base_c = darkwood[4] if y <= yf + 2 else darkwood[3]
            elif x < 18:
                base_c = darkwood[3] if y <= yf + 2 else darkwood[2]
            elif x < 25:
                base_c = darkwood[2] if y <= yf + 2 else darkwood[1]
            else:
                base_c = darkwood[1]

            # Deep diagonal/vertical oak bark fissures & sunlit left bark plates
            if (x + y) % 4 == 0:
                base_c = darkwood[1] if x < 20 else darkwood[0]
            elif x < 11 and (x - y) % 3 == 0 and y < ybt - 1:
                base_c = darkwood[5]
            put_px(img, x, y, base_c)

        # Bottom exterior outline
        put_px(img, x, ybt, darkwood[0])

    # 3. Continuous dark front rim with crisp jagged sawtooth notch around x=12..17
    for x in range(2, 30):
        yf = y_front[x]
        rim_col = darkwood[1] if (3 <= x <= 8) else darkwood[0]
        put_px(img, x, yf, rim_col)

    # Connect steep vertical steps of the jagged notch on the bark side so the rim stays dark & watertight
    put_px(img, 12, 9, darkwood[0])
    put_px(img, 15, 10, darkwood[0])
    put_px(img, 17, 9, darkwood[0])

    # Natural split fissure continuing below the deepest notch cleft
    put_px(img, 14, 12, darkwood[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-chalk-capped-clay-spire", (32, 32), draw_chalk_capped_clay_spire()),
        ("fa-bluebell-bank", (32, 32), draw_bluebell_bank()),
        ("fa-hollow-bark-canoe", (32, 16), draw_hollow_bark_canoe()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()