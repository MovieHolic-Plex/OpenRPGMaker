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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for cols in RAMP.values() for (r, g, b, _) in cols}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put(img, x, y, color)


def spans_to_mask(spans):
    mask = set()
    for y, x0, x1 in spans:
        for x in range(x0, x1 + 1):
            mask.add((x, y))
    return mask


def is_border(mask, x, y):
    return (
        (x - 1, y) not in mask
        or (x + 1, y) not in mask
        or (x, y - 1) not in mask
        or (x, y + 1) not in mask
    )


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB ({r}, {g}, {b}) at ({x}, {y})"
                )


def draw_twin_pear_windfall():
    """32x16: Two golden wild pears resting together on grass, joined by a forked
    brown stem with one broad green leaf tucked beneath the smaller fruit."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    fol = RAMP["foliage"]
    yel = RAMP["yellow"]
    ora = RAMP["orange"]
    wod = RAMP["wood"]
    ink = RAMP["ink"]
    mos = RAMP["moss"]

    # 1. Grass turf bed & soft opaque contact shadow
    grass_spans = [
        (10, 2, 5),
        (10, 27, 29),
        (11, 1, 6),
        (11, 13, 18),
        (11, 26, 30),
        (12, 2, 29),
        (13, 3, 28),
        (14, 4, 26),
        (15, 6, 12),
        (15, 15, 23),
    ]
    grass_mask = spans_to_mask(grass_spans)
    for x, y in grass_mask:
        if is_border(grass_mask, x, y):
            put(img, x, y, fol[0])
        else:
            # Base grass & contact shadow pockets under fruits
            if (5 <= x <= 12 and y >= 13) or (17 <= x <= 24 and y >= 12):
                put(img, x, y, ink[0] if y == 14 and 6 <= x <= 11 else fol[0])
            elif 13 <= x <= 17 and 11 <= y <= 13:
                put(img, x, y, fol[1])
            else:
                put(img, x, y, fol[2] if (x + y) % 2 == 0 else fol[3])

    # Crisp grass blades cradling outer perimeter
    grass_blades = [
        (2, 10, fol[0]), (3, 10, fol[4]), (2, 11, fol[3]), (3, 11, fol[4]),
        (4, 9, fol[0]), (4, 10, fol[4]), (5, 11, fol[2]),
        (28, 10, fol[0]), (28, 11, fol[4]), (29, 11, fol[3]),
        (14, 14, fol[2]), (15, 14, fol[3]), (16, 14, fol[2]),
    ]
    for x, y, c in grass_blades:
        put(img, x, y, c)

    # 2. Broad green leaf tucked beneath the smaller right pear
    leaf_spans = [
        (7, 23, 26),
        (8, 20, 28),
        (9, 19, 29),
        (10, 18, 30),
        (11, 18, 29),
        (12, 19, 28),
        (13, 20, 26),
        (14, 22, 24),
    ]
    leaf_mask = spans_to_mask(leaf_spans)
    for x, y in leaf_mask:
        if is_border(leaf_mask, x, y):
            put(img, x, y, fol[0])
        else:
            # Shaded pocket tucked under smaller pear (pear sits up to x=25, y=12)
            if x <= 24 and y <= 11:
                put(img, x, y, fol[1] if x <= 22 else fol[2])
            elif y <= 9:
                put(img, x, y, fol[5] if 25 <= x <= 27 else fol[4])
            elif y == 10:
                put(img, x, y, fol[4])
            elif y == 11:
                put(img, x, y, fol[3])
            else:
                put(img, x, y, fol[2])

    # Broad leaf central midrib vein & lateral vein highlights
    for vx, c in [(23, fol[4]), (24, fol[5]), (25, fol[6]), (26, fol[6]), (27, fol[5]), (28, fol[5])]:
        put(img, vx, 10, c)
    put(img, 25, 9, fol[5])
    put(img, 26, 11, fol[4])
    put(img, 27, 9, mos[4])

    # 3. Smaller golden wild pear (right, resting atop the tucked leaf)
    small_pear_spans = [
        (4, 17, 19),
        (5, 16, 22),
        (6, 16, 24),
        (7, 16, 25),
        (8, 17, 25),
        (9, 17, 25),
        (10, 18, 24),
        (11, 18, 23),
        (12, 19, 22),
    ]
    small_mask = spans_to_mask(small_pear_spans)
    for x, y in small_mask:
        if is_border(small_mask, x, y):
            put(img, x, y, yel[0])
        else:
            # 3/4 top-down volume: bright upper dome, golden front belly, shaded lower-right
            dx = (x - 19.5) / 4.2
            dy = (y - 6.3) / 3.5
            d = dx * 0.55 + dy * 0.85
            if d < -0.25:
                put(img, x, y, yel[4])
            elif d < 0.25:
                put(img, x, y, yel[3])
            elif d < 0.62:
                put(img, x, y, yel[2])
            else:
                put(img, x, y, yel[1])

    # Smaller pear highlights, wild russet freckles, and blossom calyx dimple
    for hx, hy in [(18, 5), (20, 6), (21, 6)]:
        put(img, hx, hy, yel[5])
    for hx, hy in [(17, 6), (19, 6), (22, 6), (18, 7)]:
        put(img, hx, hy, yel[4])
    put(img, 22, 7, ora[3])
    put(img, 19, 8, ora[3])
    put(img, 21, 9, ora[2])
    # Blossom end dimple on right bulb
    put(img, 24, 9, wod[1])
    put(img, 23, 9, yel[1])

    # 4. Larger golden wild pear (left, plump bulb bottom-left tapering to neck top-right)
    large_pear_spans = [
        (3, 12, 14),
        (4, 6, 15),
        (5, 4, 15),
        (6, 3, 15),
        (7, 2, 13),
        (8, 2, 13),
        (9, 2, 13),
        (10, 2, 12),
        (11, 3, 12),
        (12, 3, 11),
        (13, 4, 10),
        (14, 6, 9),
    ]
    large_mask = spans_to_mask(large_pear_spans)
    for x, y in large_mask:
        if is_border(large_mask, x, y):
            put(img, x, y, yel[0])
        else:
            # Top plane (~38% height) lit from top-left, curved golden front belly, dark bottom
            if (y <= 6 and x <= 10) or (y == 4 and 12 <= x <= 14) or (y == 7 and 4 <= x <= 8):
                put(img, x, y, yel[4])
            elif y <= 9 and x <= 11:
                put(img, x, y, yel[3])
            elif y <= 6 and x >= 11:
                put(img, x, y, yel[3] if y == 5 else yel[2])
            elif y <= 11 and x <= 10:
                put(img, x, y, yel[2])
            else:
                put(img, x, y, yel[1])

    # Specular top-plane highlights & wild-pear russet speckles on larger pear
    for hx, hy in [(6, 5), (7, 5), (8, 5), (5, 6), (6, 6), (13, 4)]:
        put(img, hx, hy, yel[5])
    put(img, 9, 6, ora[4])
    put(img, 8, 8, ora[3])
    put(img, 10, 7, ora[3])
    put(img, 5, 9, ora[3])
    put(img, 7, 10, ora[2])
    # Blossom calyx dimple on far left bottom of bulb
    put(img, 3, 9, wod[0])
    put(img, 3, 10, wod[2])
    put(img, 4, 9, yel[1])

    # 5. Forked brown woody stem joining both pears at their necks
    stem_pixels = [
        # Upper woody stem stub
        (15, 1, wod[0]), (16, 1, wod[5]), (17, 1, wod[1]),
        (15, 2, wod[4]), (16, 2, wod[3]), (17, 2, wod[0]),
        # Fork junction splitting left & right
        (13, 3, wod[0]), (14, 3, wod[4]), (15, 3, wod[3]),
        (16, 3, wod[0]),
        (17, 3, wod[4]), (18, 3, wod[1]),
        # Left branch into larger pear neck & right branch into smaller pear neck
        (13, 4, wod[2]), (14, 4, wod[3]), (14, 5, wod[1]),
        (17, 4, wod[3]), (18, 4, wod[2]), (18, 5, wod[1]),
    ]
    for x, y, c in stem_pixels:
        put(img, x, y, c)

    # Tiny foreground grass tips overlapping base shadow for grounded depth
    put(img, 5, 13, fol[3])
    put(img, 5, 14, fol[1])
    put(img, 14, 12, fol[4])
    put(img, 14, 13, fol[3])
    put(img, 15, 13, fol[4])

    return img


def draw_pointed_leaf(img, p0, p1, half_w, arch, shade_shift=0):
    """Draws a pointed basal coneflower leaf with self-colored dark outline and midrib."""
    fol = RAMP["foliage"]
    x0, y0 = p0
    x1, y1 = p1
    samples = []
    steps = 56
    for i in range(steps + 1):
        t = i / steps
        bx = (1.0 - t) * x0 + t * x1
        by = (1.0 - t) * y0 + t * y1 - arch * math.sin(math.pi * t)
        samples.append((t, bx, by))

    mask = set()
    meta = {}
    min_x = max(0, int(min(x0, x1) - half_w - 3))
    max_x = min(img.width - 1, int(max(x0, x1) + half_w + 3))
    min_y = max(0, int(min(y0, y1) - abs(arch) - half_w - 3))
    max_y = min(img.height - 1, int(max(y0, y1) + abs(arch) + half_w + 3))

    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            best_d2 = 1e9
            best_idx = 0
            for idx, (_, bx, by) in enumerate(samples):
                d2 = (x - bx) ** 2 + (y - by) ** 2
                if d2 < best_d2:
                    best_d2 = d2
                    best_idx = idx
            t, bx, by = samples[best_idx]
            i0 = max(0, best_idx - 1)
            i1 = min(steps, best_idx + 1)
            tx = samples[i1][1] - samples[i0][1]
            ty = samples[i1][2] - samples[i0][2]
            tlen = math.hypot(tx, ty) or 1.0
            # Normal pointing generally upward toward top-left light
            nx, ny = -ty / tlen, tx / tlen
            if ny > 0:
                nx, ny = -nx, -ny
            hw = max(0.85 * (1.0 - t), half_w * math.sin(math.pi * (t ** 0.72)))
            dist = math.sqrt(best_d2)
            if dist <= hw:
                s = (x - bx) * nx + (y - by) * ny
                mask.add((x, y))
                meta[(x, y)] = (t, s, dist)

    # Guarantee sharp 1px pointed tip
    tip_px = (int(round(x1)), int(round(y1)))
    mask.add(tip_px)
    meta.setdefault(tip_px, (1.0, 0.0, 0.0))

    for x, y in mask:
        if is_border(mask, x, y):
            put(img, x, y, fol[0])
        else:
            t, s, dist = meta[(x, y)]
            if dist < 0.58 and 0.15 < t < 0.86:
                idx = 5 + shade_shift
            elif s >= 0.15:
                idx = 4 + shade_shift + (1 if 0.25 < t < 0.65 else 0)
            else:
                idx = 2 + shade_shift + (1 if t < 0.6 else 0)
            idx = max(1, min(6, idx))
            put(img, x, y, fol[idx])


def draw_drooping_petal(img, p0, p1, p2, max_hw, light_bias=0, notched=True):
    """Draws one broad downward-bent purple coneflower petal along a quadratic Bezier."""
    pnk = RAMP["pink"]
    rtf = RAMP["rooftile"]
    samples = []
    steps = 64
    for i in range(steps + 1):
        t = i / steps
        u = 1.0 - t
        bx = u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0]
        by = u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]
        samples.append((t, bx, by))

    mask = set()
    meta = {}
    xs = [p0[0], p1[0], p2[0]]
    ys = [p0[1], p1[1], p2[1]]
    min_x = max(0, int(min(xs) - max_hw - 3))
    max_x = min(img.width - 1, int(max(xs) + max_hw + 3))
    min_y = max(0, int(min(ys) - max_hw - 3))
    max_y = min(img.height - 1, int(max(ys) + max_hw + 3))

    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            best_d2 = 1e9
            best_idx = 0
            for idx, (_, bx, by) in enumerate(samples):
                d2 = (x - bx) ** 2 + (y - by) ** 2
                if d2 < best_d2:
                    best_d2 = d2
                    best_idx = idx
            t, bx, by = samples[best_idx]
            i0 = max(0, best_idx - 1)
            i1 = min(steps, best_idx + 1)
            tx = samples[i1][1] - samples[i0][1]
            ty = samples[i1][2] - samples[i0][2]
            tlen = math.hypot(tx, ty) or 1.0
            nx, ny = -ty / tlen, tx / tlen
            # Orient normal toward top-left (-0.7, -0.7)
            if nx * -0.7 + ny * -0.7 < 0:
                nx, ny = -nx, -ny
            hw = 1.25 + (max_hw - 1.25) * (math.sin(math.pi * min(1.0, t * 0.80)) ** 0.65)
            dist = math.sqrt(best_d2)
            if dist <= hw:
                s = (x - bx) * nx + (y - by) * ny
                mask.add((x, y))
                meta[(x, y)] = (t, s, dist)

    if notched:
        notch_px = (int(round(p2[0])), int(round(p2[1])))
        if notch_px in mask:
            mask.remove(notch_px)

    for x, y in mask:
        if is_border(mask, x, y):
            put(img, x, y, pnk[0])
        else:
            t, s, dist = meta[(x, y)]
            # Top-plane arch catches light around t=0.18..0.46; lower hanging tip falls into shadow
            if t < 0.14:
                shade = 1 + max(0, light_bias)
            elif t < 0.46:
                shade = 3 + light_bias + (1 if s > 0.35 else 0)
            elif t < 0.76:
                # Subtle central longitudinal petal rib groove
                groove = -1 if dist < 0.52 else 0
                shade = 3 + light_bias + groove
            else:
                shade = 1 + max(0, light_bias)

            shade = max(1, min(4, shade))
            if shade == 1 and light_bias < 0 and t > 0.72:
                put(img, x, y, rtf[1])
            else:
                put(img, x, y, pnk[shade])


def draw_purple_coneflower():
    """32x32: A single purple coneflower rising from pointed leaves with a tall
    copper-brown center and a skirt of broad petals bent downward."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    fol = RAMP["foliage"]
    ink = RAMP["ink"]
    ora = RAMP["orange"]
    flw = RAMP["floorwood"]

    # 1. Soft opaque contact shadow on ground beneath basal rosette
    shadow_spans = [
        (25, 7, 24),
        (26, 5, 26),
        (27, 4, 27),
        (28, 5, 26),
        (29, 7, 24),
        (30, 11, 20),
    ]
    shadow_mask = spans_to_mask(shadow_spans)
    for x, y in shadow_mask:
        if 8 <= x <= 23 and 27 <= y <= 28:
            put(img, x, y, ink[0])
        else:
            put(img, x, y, fol[0])

    # 2. Back pointed leaves
    draw_pointed_leaf(img, (14.5, 24.0), (4.0, 19.0), half_w=2.1, arch=1.1, shade_shift=0)
    draw_pointed_leaf(img, (16.5, 24.0), (27.0, 19.0), half_w=2.1, arch=1.1, shade_shift=-1)

    # 3. Sturdy central stem rising out of the basal leaves
    for y in range(16, 27):
        cast_dark = y <= 20
        put(img, 14, y, fol[0])
        put(img, 15, y, fol[2] if cast_dark else fol[4])
        put(img, 16, y, fol[1] if cast_dark else fol[2])
        put(img, 17, y, fol[0])

    # 4. Front pointed basal leaves radiating outward
    draw_pointed_leaf(img, (14.0, 26.0), (2.0, 26.0), half_w=2.7, arch=1.8, shade_shift=1)
    draw_pointed_leaf(img, (17.0, 26.0), (29.0, 26.0), half_w=2.7, arch=1.8, shade_shift=0)
    draw_pointed_leaf(img, (15.5, 25.5), (15.5, 30.0), half_w=2.5, arch=0.0, shade_shift=1)

    # 5. Skirt of 7 broad purple petals bent downward (back-to-front painter's order)
    # Upper back-left and back-right petals
    draw_drooping_petal(img, (12.0, 7.5), (7.0, 5.0), (4.0, 10.0), max_hw=2.2, light_bias=0, notched=False)
    draw_drooping_petal(img, (19.0, 7.5), (24.0, 5.0), (27.0, 10.0), max_hw=2.2, light_bias=-1, notched=False)
    # Mid side-left and side-right broad drooping petals
    draw_drooping_petal(img, (11.0, 9.0), (5.0, 8.0), (4.0, 16.0), max_hw=2.7, light_bias=1, notched=True)
    draw_drooping_petal(img, (20.0, 9.0), (26.0, 8.0), (27.0, 16.0), max_hw=2.7, light_bias=-1, notched=True)
    # Front-left and front-right broad skirt petals
    draw_drooping_petal(img, (12.5, 10.0), (8.5, 11.5), (7.5, 19.0), max_hw=2.9, light_bias=0, notched=True)
    draw_drooping_petal(img, (18.5, 10.0), (22.5, 11.5), (23.5, 19.0), max_hw=2.9, light_bias=-1, notched=True)
    # Front-center centerpiece broad skirt petal
    draw_drooping_petal(img, (15.5, 10.5), (15.5, 13.0), (15.5, 20.0), max_hw=3.2, light_bias=0, notched=True)

    # 6. Tall copper-brown spiky beehive center cone (y=2..11, x=10..21)
    cone_spans = [
        (2, 14, 17),
        (3, 12, 19),
        (4, 11, 20),
        (5, 11, 20),
        (6, 10, 21),
        (7, 10, 21),
        (8, 10, 21),
        (9, 10, 21),
        (10, 11, 20),
        (11, 12, 19),
    ]
    cone_mask = spans_to_mask(cone_spans)
    copper_ramp = [flw[1], ora[1], ora[2], flw[3], ora[3], ora[4], ora[5]]

    for x, y in cone_mask:
        if is_border(cone_mask, x, y):
            put(img, x, y, flw[0] if y < 10 else ora[0])
        else:
            # Directional 3/4 dome normal lit from top-left + spiky floret texture
            nx = (x - 13.8) / 5.5
            ny = (y - 4.6) / 5.2
            d = math.hypot(nx, ny)
            base_level = int(round(5.4 - d * 3.8))
            spiky = 1 if (x + y) % 2 == 0 else -1
            idx = max(0, min(len(copper_ramp) - 2, base_level + (1 if spiky > 0 else 0) - (1 if spiky < 0 and d > 0.45 else 0)))
            put(img, x, y, copper_ramp[idx])

    # Spiky top-left highlight florets & active golden pollen ring at base of cone
    for hx, hy in [(14, 3), (13, 4), (12, 5)]:
        put(img, hx, hy, ora[5])
    for px_x, px_y in [(12, 9), (14, 10), (16, 10), (18, 9)]:
        put(img, px_x, px_y, ora[4])

    return img


def draw_split_reed_stool():
    """32x32: A thick bamboo stump splitting outward into three pale splinters
    above one intact green joint, exposing a deep hollow between the tips."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    fol = RAMP["foliage"]
    mos = RAMP["moss"]
    strw = RAMP["straw"]
    crm = RAMP["cream"]
    wod = RAMP["wood"]
    dkw = RAMP["darkwood"]
    ink = RAMP["ink"]

    # 1. Soft opaque contact shadow on ground beneath bamboo base
    shadow_spans = [
        (27, 6, 25),
        (28, 4, 27),
        (29, 5, 26),
        (30, 8, 23),
    ]
    for x, y in spans_to_mask(shadow_spans):
        if 8 <= x <= 23 and 28 <= y <= 29:
            put(img, x, y, ink[0])
        else:
            put(img, x, y, fol[0])

    # 2. Lower cylindrical green bamboo stump below the intact joint (y=19..29)
    trunk_spans = [
        (19, 6, 25),
        (20, 6, 25),
        (21, 6, 25),
        (22, 6, 25),
        (23, 6, 25),
        (24, 6, 25),
        (25, 6, 25),
        (26, 5, 26),
        (27, 5, 26),
        (28, 7, 24),
        (29, 10, 21),
    ]
    trunk_mask = spans_to_mask(trunk_spans)

    def culm_green_color(x, y):
        if x <= 7:
            return fol[3]
        if x == 8:
            return fol[4]
        if x in (9, 10):
            return fol[6] if (x == 9 and 23 <= y <= 26) else fol[5]
        if x in (11, 12, 13):
            return mos[4] if x == 12 else fol[4]
        if x in (14, 15, 16):
            return fol[3]
        if x in (17, 18, 19):
            return mos[2] if x == 18 else fol[2]
        if x in (20, 21, 22):
            return fol[1]
        return fol[1] if y % 2 == 0 else fol[0]

    for x, y in trunk_mask:
        if is_border(trunk_mask, x, y) and y >= 21:
            put(img, x, y, fol[0])
        elif x in (5, 6) and y >= 26:
            put(img, x, y, fol[0] if x == 5 else fol[3])
        elif x in (25, 26) and y >= 26:
            put(img, x, y, fol[0] if x == 26 else fol[1])
        elif x in (6, 25):
            put(img, x, y, fol[0])
        else:
            put(img, x, y, culm_green_color(x, y))

    # Small woody rhizome root nubs along the bottom flare
    root_nubs = [
        (7, 27, strw[4]), (7, 28, strw[0]),
        (11, 28, strw[4]), (11, 29, strw[0]),
        (16, 28, strw[3]), (16, 29, strw[0]),
        (21, 28, strw[2]), (21, 29, strw[0]),
        (24, 27, strw[2]), (24, 28, strw[0]),
    ]
    for x, y, c in root_nubs:
        put(img, x, y, c)

    # 3. Back-Center Pale Splinter (#1) & Deep Hollow Pit inside cylinder
    back_splinter_spans = [
        (1, 15, 16),
        (2, 14, 17),
        (3, 12, 17),
        (4, 12, 19),
        (5, 11, 20),
        (6, 10, 20),
        (7, 10, 21),
        (8, 9, 22),
        (9, 9, 22),
        (10, 9, 22),
        (11, 9, 22),
        (12, 9, 22),
        (13, 9, 22),
        (14, 9, 22),
        (15, 10, 21),
        (16, 11, 20),
        (17, 12, 19),
        (18, 13, 18),
    ]
    back_mask = spans_to_mask(back_splinter_spans)
    for x, y in back_mask:
        if y <= 7 and is_border(back_mask, x, y):
            put(img, x, y, strw[0])
        else:
            # Concave pale inner bamboo wall descending into the deep dark hollow
            if y <= 4:
                put(img, x, y, crm[5] if x >= 15 else crm[4])
            elif y <= 6:
                c = crm[5] if x in (16, 18) else (strw[4] if x % 2 == 0 else crm[4])
                put(img, x, y, c)
            elif y == 7:
                put(img, x, y, strw[4] if x >= 15 else strw[3])
            elif y == 8:
                put(img, x, y, strw[3] if x >= 16 else strw[2])
            elif y == 9:
                put(img, x, y, strw[2] if x % 3 == 0 else strw[1])
            elif y == 10:
                put(img, x, y, wod[3] if x >= 16 else wod[2])
            elif y == 11:
                put(img, x, y, wod[2] if x >= 16 else wod[1])
            elif y in (12, 13):
                put(img, x, y, wod[1] if x in (10, 11, 20, 21) else wod[0])
            else:
                # Deep hollow pit right between the three splayed splinters
                put(img, x, y, dkw[0] if 13 <= x <= 18 else wod[0])

    # Sliver of green outer bamboo bark peeking on back-left bevel of Splinter #1
    for gx, gy, gc in [(11, 4, fol[0]), (10, 5, fol[0]), (11, 5, fol[4]), (9, 7, fol[0]), (10, 7, fol[4])]:
        put(img, gx, gy, gc)
    # Subtle curved internal septum highlight deep inside hollow pit
    put(img, 15, 16, wod[1])
    put(img, 16, 16, wod[1])

    # 4. Left Outward Pale Splinter (#2) & Right Outward Pale Splinter (#3)
    # Each row: (y, x_left, x_bark_end, x_right) for Left splinter
    left_rows = [
        (4, 2, 1, 4),
        (5, 2, 1, 6),
        (6, 2, 3, 7),
        (7, 2, 4, 8),
        (8, 3, 5, 8),
        (9, 3, 5, 9),
        (10, 3, 6, 9),
        (11, 4, 6, 10),
        (12, 4, 7, 11),
        (13, 4, 8, 11),
        (14, 5, 8, 12),
        (15, 5, 9, 12),
        (16, 5, 10, 13),
        (17, 6, 11, 14),
        (18, 6, 13, 15),
    ]
    for y, xl, x_bark, xr in left_rows:
        for x in range(xl, xr + 1):
            if x <= x_bark:
                # Outer green bamboo bark continuing downward to intact joint
                if x == xl:
                    put(img, x, y, fol[0])
                elif x == xl + 1:
                    put(img, x, y, fol[5] if y <= 14 else fol[4])
                elif x <= xl + 3:
                    put(img, x, y, fol[5] if x in (8, 9) else fol[4])
                else:
                    put(img, x, y, fol[3])
            else:
                # Pale splintered bamboo wood tip & torn inner wall thickness
                if x == xl or x == xr or (y == 4):
                    put(img, x, y, wod[0] if (y == 18 and x == xr) else strw[0])
                elif y <= 6:
                    put(img, x, y, crm[5] if x <= xl + 2 else crm[4])
                elif x == xr - 1:
                    put(img, x, y, strw[2] if y >= 15 else strw[3])
                else:
                    put(img, x, y, crm[4] if (x + y) % 2 == 0 else strw[4])
        if y == 4:
            put(img, 3, 4, crm[5])

    # Right splinter rows: (y, x_left, x_wood_end, x_right)
    right_rows = [
        (4, 27, 30, 29),
        (5, 25, 30, 29),
        (6, 24, 27, 29),
        (7, 23, 26, 29),
        (8, 23, 26, 28),
        (9, 22, 25, 28),
        (10, 22, 24, 28),
        (11, 21, 24, 27),
        (12, 20, 23, 27),
        (13, 20, 22, 27),
        (14, 19, 22, 26),
        (15, 19, 21, 26),
        (16, 18, 20, 26),
        (17, 17, 19, 25),
        (18, 16, 17, 25),
    ]
    for y, xl, x_wood_end, xr in right_rows:
        for x in range(xl, xr + 1):
            if x <= x_wood_end:
                # Inward-facing pale split wood wall catching top-left light
                if x == xl or x == xr or (y == 4):
                    put(img, x, y, wod[0] if (y == 18 and x == xl) else strw[0])
                elif y <= 6:
                    put(img, x, y, crm[5] if x <= xl + 2 else crm[4])
                elif x == xl + 1:
                    put(img, x, y, crm[5] if y <= 11 else strw[4])
                else:
                    put(img, x, y, crm[4] if y <= 13 else strw[3])
            else:
                # Shaded right outer green bamboo bark
                if x == xr:
                    put(img, x, y, fol[0])
                elif x == xr - 1:
                    put(img, x, y, fol[1])
                else:
                    put(img, x, y, fol[2] if x < 23 else fol[1])
        if y == 4:
            put(img, 28, 4, crm[5])

    # Termination point of front split crack right above the intact joint
    put(img, 15, 19, fol[1])
    put(img, 16, 19, fol[2])

    # 5. One prominent intact green bamboo joint (nodal ridge curving in 3/4 view)
    for x in range(5, 27):
        dy = int(round(1.8 * math.sin(math.pi * (x - 5) / 21.0)))
        yn = 19 + dy
        if x in (5, 26):
            put(img, x, yn - 1, fol[0])
            put(img, x, yn, fol[0])
            put(img, x, yn + 1, fol[0])
        else:
            # Upper highlight lip of protruding node ring
            if x == 6:
                up_c, mid_c, low_c = fol[4], fol[3], fol[1]
            elif x <= 11:
                up_c = mos[5] if x in (8, 9, 10) else fol[6]
                mid_c = mos[3] if x == 11 else fol[5]
                low_c = fol[2]
            elif x <= 17:
                up_c = fol[5]
                mid_c = mos[2] if x == 16 else fol[4]
                low_c = fol[1]
            elif x <= 21:
                up_c, mid_c, low_c = fol[3], fol[2], fol[1]
            else:
                up_c, mid_c, low_c = fol[2], fol[1], fol[0]

            put(img, x, yn - 1, up_c)
            put(img, x, yn, mid_c)
            put(img, x, yn + 1, low_c)

    return img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-twin-pear-windfall", (32, 16), draw_twin_pear_windfall()),
        ("fa-purple-coneflower", (32, 32), draw_purple_coneflower()),
        ("fa-split-reed-stool", (32, 32), draw_split_reed_stool()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()