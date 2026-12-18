import math
import os
import sys
from PIL import Image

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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for ramp in PAL.values() for rgb in ramp}


def put(px, w, h, x, y, rgb):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = (rgb[0], rgb[1], rgb[2], 255)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} not in palette at ({x}, {y})")


def draw_canteen():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    aka = PAL["aka"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    soil = PAL["soil"]
    straw = PAL["straw"]
    yellow = PAL["yellow"]

    # 1. Opaque ground contact shadow underneath the leather cradle and coiled rope
    for y in range(27, 31):
        for x in range(6, 30):
            d_bottle = ((x - 14.0) / 8.2) ** 2 + ((y - 28.6) / 1.7) ** 2
            d_rope = ((x - 24.8) / 4.3) ** 2 + ((y - 28.4) / 1.5) ** 2
            if d_bottle <= 1.0 or d_rope <= 1.0:
                if d_bottle <= 0.55 or d_rope <= 0.45:
                    put(px, w, h, x, y, darkwood[0])
                else:
                    put(px, w, h, x, y, soil[0])

    # 2. Round flattened terracotta clay bottle standing on edge (3/4 top-down thickness + circular front belly)
    cx = 14.0
    rx = 9.5
    ry = 8.5
    cy_top = 16.4
    cy_front = 18.7

    clay_mask = set()
    for y in range(7, 29):
        for x in range(4, 25):
            dt = ((x - cx) / rx) ** 2 + ((y - cy_top) / ry) ** 2
            df = ((x - cx) / rx) ** 2 + ((y - cy_front) / ry) ** 2
            mid = abs(x - cx) <= rx and (cy_top <= y <= cy_front)
            if dt <= 1.0 or df <= 1.0 or mid:
                clay_mask.add((x, y))

    # Small clay shoulder loop ears flanking the neck
    ear_pixels = {
        (7, 9), (8, 8), (8, 9), (9, 8),
        (19, 8), (20, 8), (20, 9), (21, 9),
    }
    clay_mask |= ear_pixels

    for (x, y) in clay_mask:
        is_edge = any(
            (nx, ny) not in clay_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            put(px, w, h, x, y, aka[0])
            continue

        df = math.hypot((x - cx) / rx, (y - cy_front) / ry)

        # Visible 3/4 curved top shoulder thickness plane
        if df > 0.87 and y < 18:
            if x <= 11:
                col = aka[7] if y <= 11 else aka[6]
            elif x <= 16:
                col = aka[6]
            elif x <= 19:
                col = aka[5]
            else:
                col = aka[4]
            put(px, w, h, x, y, col)
            continue

        # Circular front belly shading (top-left light)
        dl = math.hypot((x - 10.5) / 8.8, (y - 14.2) / 8.8)
        if dl < 0.36:
            idx = 6
        elif dl < 0.72:
            idx = 5
        elif dl < 1.05:
            idx = 4
        elif dl < 1.35:
            idx = 3
        elif dl < 1.62:
            idx = 2
        else:
            idx = 1

        # Bevel highlight separating top thickness plane from front circular face
        if 0.78 <= df <= 0.87 and y <= 16:
            if x <= 13:
                idx = min(7, idx + 1)
            elif x <= 18:
                idx = max(idx, 5)

        # Wheel-thrown concentric terracotta ring & center boss (no blue anywhere)
        rr = math.hypot(x - cx, y - 18.4)
        diag = (x - cx) + (y - 18.4)
        if 4.0 <= rr <= 4.9:
            if diag < -0.5:
                idx = min(6, idx + 1)
            elif diag > 1.5:
                idx = max(2, idx - 1)
        elif 4.9 < rr <= 5.6 and diag > 1.0:
            idx = max(1, idx - 1)
        elif rr <= 1.5:
            if diag <= 0:
                idx = min(6, idx + 1)
            else:
                idx = max(2, idx - 1)

        put(px, w, h, x, y, aka[idx])

    # Eyelet shadow inside left/right shoulder ears
    put(px, w, h, 8, 9, aka[1])
    put(px, w, h, 20, 9, aka[1])

    # 3. Narrow clay spout and cork stopper at the top center (x=11..17, y=1..9)
    # Neck base collar blending into top shoulder plane
    put(px, w, h, 12, 9, aka[3])
    put(px, w, h, 13, 9, aka[5])
    put(px, w, h, 14, 9, aka[4])
    put(px, w, h, 15, 9, aka[3])
    put(px, w, h, 16, 9, aka[2])

    # Narrow cylindrical clay neck (y=6..8)
    for y in (6, 7, 8):
        put(px, w, h, 12, y, aka[0])
        put(px, w, h, 13, y, aka[6])
        put(px, w, h, 14, y, aka[5] if y < 8 else aka[4])
        put(px, w, h, 15, y, aka[3])
        put(px, w, h, 16, y, aka[0])

    # Flared spout rim in 3/4 view (y=4..5)
    put(px, w, h, 11, 5, aka[0])
    put(px, w, h, 12, 5, aka[6])
    put(px, w, h, 13, 5, aka[7])
    put(px, w, h, 14, 5, aka[5])
    put(px, w, h, 15, 5, aka[4])
    put(px, w, h, 16, 5, aka[2])
    put(px, w, h, 17, 5, aka[0])

    put(px, w, h, 11, 4, aka[0])
    put(px, w, h, 12, 4, aka[6])
    put(px, w, h, 16, 4, aka[4])
    put(px, w, h, 17, 4, aka[0])

    # Cork stopper seated inside narrow spout mouth (y=1..4)
    for x in (13, 14, 15):
        put(px, w, h, x, 1, straw[0])
    put(px, w, h, 12, 2, straw[0])
    put(px, w, h, 13, 2, straw[5])
    put(px, w, h, 14, 2, straw[5])
    put(px, w, h, 15, 2, straw[4])
    put(px, w, h, 16, 2, straw[0])

    put(px, w, h, 12, 3, straw[0])
    put(px, w, h, 13, 3, straw[4])
    put(px, w, h, 14, 3, straw[3])
    put(px, w, h, 15, 3, straw[2])
    put(px, w, h, 16, 3, straw[0])

    put(px, w, h, 13, 4, straw[2])
    put(px, w, h, 14, 4, straw[1])
    put(px, w, h, 15, 4, straw[0])

    # 4. Leather sling / foot cradle cupping the lower arc so the round flask stands on edge
    sling_mask = set()
    for y in range(18, 29):
        for x in range(5, 24):
            df = ((x - cx) / 9.7) ** 2 + ((y - cy_front) / 8.8) ** 2
            curve_y = 20.8 + 1.5 * (1.0 - min(1.0, ((x - cx) / 9.5) ** 2))
            if df <= 1.0 and y >= round(curve_y):
                sling_mask.add((x, y))

    # Side cradle tabs hugging the lower edges
    for y in (19, 20, 21):
        sling_mask.add((5, y))
        sling_mask.add((6, y))
        sling_mask.add((22, y))
        sling_mask.add((23, y))

    # Stabilizing leather cradle feet under left and right base
    for y in (26, 27, 28):
        for x in range(7, 12):
            sling_mask.add((x, y))
        for x in range(17, 22):
            sling_mask.add((x, y))
    for x in range(11, 18):
        sling_mask.add((x, 27))

    for (x, y) in sling_mask:
        is_edge = any(
            (nx, ny) not in sling_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            put(px, w, h, x, y, wood[0])
            continue

        # Top bevel of curved leather strap in 3/4 view
        is_top_lip = (x, y - 1) in sling_mask and (x, y - 2) not in sling_mask
        if is_top_lip:
            col = wood[6] if x <= 13 else (wood[5] if x <= 18 else wood[4])
        else:
            if x <= 10:
                col = wood[5] if y <= 24 else wood[4]
            elif x <= 15:
                col = wood[4] if y <= 25 else wood[3]
            elif x <= 19:
                col = wood[3] if y <= 25 else wood[2]
            else:
                col = wood[2] if y <= 25 else wood[1]
        put(px, w, h, x, y, col)

    # Central vertical cinch strap & small brass buckle on the leather cradle
    for y in range(22, 27):
        put(px, w, h, 13, y, wood[1])
        put(px, w, h, 14, y, wood[5] if y < 25 else wood[4])
        put(px, w, h, 15, y, wood[1])

    put(px, w, h, 13, 23, yellow[5])
    put(px, w, h, 14, 23, yellow[4])
    put(px, w, h, 15, 23, yellow[3])
    put(px, w, h, 13, 24, yellow[4])
    put(px, w, h, 14, 24, wood[1])
    put(px, w, h, 15, 24, yellow[2])

    # 5. Braided rope strap: small tie knot on left ear, slack carrying rope draped on right onto ground
    put(px, w, h, 6, 9, straw[0])
    put(px, w, h, 7, 8, straw[0])
    put(px, w, h, 6, 10, straw[0])
    put(px, w, h, 7, 10, straw[0])
    put(px, w, h, 7, 9, straw[5])
    put(px, w, h, 8, 9, straw[3])

    rope_core = {
        (20, 9), (21, 9), (21, 10), (22, 10),
        (23, 11), (24, 11),
        (24, 12), (25, 12),
        (25, 13), (26, 13),
        (26, 14), (27, 14),
        (26, 15), (27, 15),
        (27, 16), (28, 16),
        (27, 17), (28, 17),
        (27, 18), (28, 18),
        (27, 19), (28, 19),
        (27, 20), (28, 20),
        (27, 21), (28, 21),
        (27, 22), (28, 22),
        (27, 23), (28, 23),
        (27, 24), (28, 24),
        (26, 25), (27, 25), (28, 25),
        (25, 26), (26, 26), (27, 26),
        (23, 27), (24, 27), (25, 27), (26, 27),
        (22, 26), (23, 26),
        (21, 24), (22, 24), (21, 25), (22, 25),
    }

    rope_outline = set()
    for (rx_p, ry_p) in rope_core:
        for nx, ny in ((rx_p - 1, ry_p), (rx_p + 1, ry_p), (rx_p, ry_p - 1), (rx_p, ry_p + 1)):
            if (nx, ny) not in rope_core:
                rope_outline.add((nx, ny))

    for (ox, oy) in rope_outline:
        put(px, w, h, ox, oy, straw[0])

    for (rx_p, ry_p) in rope_core:
        twist = (rx_p + ry_p) % 3 == 0
        if ry_p <= 14:
            col = straw[3] if twist else straw[5]
        elif ry_p <= 23:
            col = straw[2] if twist else straw[4]
        else:
            col = straw[2] if (twist or ry_p >= 27) else straw[4]
        put(px, w, h, rx_p, ry_p, col)

    return img


def draw_sand_dune():
    w, h = 48, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    cream = PAL["cream"]
    cedar = PAL["cedar"]
    soil = PAL["soil"]
    straw = PAL["straw"]
    moss = PAL["moss"]

    # Low, wide, grounded sand dune mound filling x=1..46, y=1..15 (no thin curved banana shape)
    y_top = {
        1: 11, 2: 10, 3: 9, 4: 8, 5: 7, 6: 6, 7: 6, 8: 5, 9: 4, 10: 4,
        11: 3, 12: 3, 13: 3, 14: 2, 15: 2, 16: 2, 17: 2, 18: 1, 19: 1, 20: 1,
        21: 1, 22: 1, 23: 1, 24: 1, 25: 1, 26: 2, 27: 2, 28: 2, 29: 2, 30: 3,
        31: 3, 32: 3, 33: 4, 34: 4, 35: 5, 36: 5, 37: 6, 38: 6, 39: 7, 40: 8,
        41: 8, 42: 9, 43: 10, 44: 10, 45: 11, 46: 11,
    }
    y_bot = {
        1: 12, 2: 13, 3: 13, 4: 13, 5: 14, 6: 14, 7: 14, 8: 14, 9: 14, 10: 14,
        11: 14, 12: 14, 13: 14, 14: 14, 15: 14, 16: 14, 17: 14, 18: 14, 19: 14, 20: 14,
        21: 14, 22: 14, 23: 14, 24: 14, 25: 13, 26: 13, 27: 13, 28: 13, 29: 13, 30: 13,
        31: 13, 32: 14, 33: 14, 34: 14, 35: 14, 36: 14, 37: 14, 38: 14, 39: 14, 40: 13,
        41: 13, 42: 13, 43: 13, 44: 13, 45: 12, 46: 12,
    }

    # Sunlit ridge crest dividing broad wind-rippled top plane from one steep shaded slip-face
    y_crest = {
        10: 11, 11: 10, 12: 9, 13: 9, 14: 8, 15: 8, 16: 7, 17: 7, 18: 7,
        19: 6, 20: 6, 21: 6, 22: 6, 23: 6, 24: 6, 25: 6, 26: 6,
        27: 7, 28: 7, 29: 7, 30: 7, 31: 7, 32: 8, 33: 8, 34: 8, 35: 8,
        36: 9, 37: 9, 38: 9, 39: 10, 40: 10, 41: 10, 42: 11, 43: 11, 44: 11,
    }

    # 1. Soft opaque contact shadow under the grounded dune base
    for x in range(4, 45):
        sy = y_bot[x] + 1
        if sy < h:
            col = soil[0] if 10 <= x <= 39 else cedar[0]
            put(px, w, h, x, sy, col)

    dune_mask = set()
    for x in range(1, 47):
        for y in range(y_top[x], y_bot[x] + 1):
            dune_mask.add((x, y))

    # 2. Fill sand mound volume: broad sunlit windward top plane + one steep shaded front-right side
    for (x, y) in dune_mask:
        is_edge = any(
            (nx, ny) not in dune_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            put(px, w, h, x, y, cedar[0])
            continue

        crest = y_crest.get(x, None)

        if crest is None:
            # Gentle left windward ramp sloping smoothly up from the desert floor
            if y <= y_top[x] + 2:
                col = cream[4]
            elif y <= y_bot[x] - 2:
                col = cedar[6]
            else:
                col = cedar[5]
            put(px, w, h, x, y, col)
        elif y < crest:
            # Broad top windward surface (25-45%+ height) lit from top-left
            if x <= 25:
                col = cream[4] if y <= 4 else cedar[6]
            elif x <= 35:
                col = cedar[6]
            else:
                col = cedar[5]
            put(px, w, h, x, y, col)
        elif y == crest:
            # Sharp sunlit dune ridge crest
            if 18 <= x <= 26:
                col = cream[6]
            elif 13 <= x <= 33:
                col = cream[5]
            elif x <= 39:
                col = cream[4]
            else:
                col = cedar[6]
            put(px, w, h, x, y, col)
        else:
            # Steep shaded leeward slip-face (front-right shaded side)
            dy = y - crest
            streak = (x - y) % 5
            if x <= 16:
                if dy == 1:
                    col = cedar[3]
                elif streak == 0:
                    col = cedar[2]
                else:
                    col = cedar[3] if y < y_bot[x] - 1 else cedar[4]
            elif x <= 33:
                if y == y_bot[x] - 1 and x >= 23:
                    col = cedar[1]
                elif dy <= 2:
                    col = cedar[2]
                elif streak == 0:
                    col = cedar[2]
                elif streak == 2 and dy >= 4 and x <= 24:
                    col = cedar[4]
                else:
                    col = cedar[3]
            else:
                if y == y_bot[x] - 1 or dy == 1:
                    col = cedar[1] if x >= 38 else cedar[2]
                else:
                    col = cedar[2]
            put(px, w, h, x, y, col)

    # 3. Soft wind-ripple lines sweeping across the broad sandy top plane
    ripple_troughs = [
        # Ripple A (left windward slope)
        (4, 11), (5, 11), (6, 10), (7, 10), (8, 9), (9, 9),
        # Ripple B (lower-left to upper-left summit)
        (7, 7), (8, 7), (9, 6), (10, 6), (11, 6), (12, 5), (13, 5), (14, 5),
        (15, 4), (16, 4), (17, 4), (18, 3), (19, 3), (20, 3), (21, 3),
        # Ripple C (mid-top across summit)
        (15, 6), (16, 5), (17, 5), (18, 5), (19, 4), (20, 4), (21, 4),
        (22, 4), (23, 4), (24, 3), (25, 3), (26, 3), (27, 4), (28, 4), (29, 4),
        # Ripple D (right windward top slope)
        (27, 5), (28, 5), (29, 5), (30, 5), (31, 6), (32, 6), (33, 6),
        (34, 6), (35, 7), (36, 7), (37, 7), (38, 8),
    ]
    ripple_highlights = [
        (5, 10), (6, 9), (7, 9), (8, 8),
        (11, 5), (12, 4), (13, 4), (14, 4), (16, 3), (17, 3), (19, 2), (20, 2), (21, 2),
        (19, 3),
        (23, 3), (24, 2), (25, 2), (27, 3), (28, 3),
        (29, 4), (30, 4), (31, 5), (32, 5), (33, 5), (35, 6), (36, 6),
    ]

    for (rx_p, ry_p) in ripple_troughs:
        if (rx_p, ry_p) in dune_mask and ry_p > y_top[rx_p] and ry_p < y_crest.get(rx_p, y_bot[rx_p]):
            col = cedar[4] if rx_p >= 34 else cedar[5]
            put(px, w, h, rx_p, ry_p, col)

    for (hx, hy) in ripple_highlights:
        if (hx, hy) in dune_mask and hy > y_top[hx] and hy < y_crest.get(hx, y_bot[hx]):
            if (hx, hy) not in ripple_troughs:
                put(px, w, h, hx, hy, cream[5])

    # 4. Tiny dry grass tuft tucked at the sheltered base of the dune (x=12..18, y=9..14)
    # Cast shadow on sand to bottom-right of tuft
    put(px, w, h, 17, 13, cedar[1])
    put(px, w, h, 18, 13, cedar[1])

    # Dark straw root outline
    put(px, w, h, 14, 13, straw[0])
    put(px, w, h, 15, 14, straw[0])
    put(px, w, h, 16, 13, straw[0])
    put(px, w, h, 13, 12, straw[0])
    put(px, w, h, 17, 12, straw[0])

    # Three dry grass blades fanning upward
    put(px, w, h, 15, 13, straw[1])
    put(px, w, h, 14, 12, moss[2])
    put(px, w, h, 13, 11, straw[3])
    put(px, w, h, 12, 10, straw[5])

    put(px, w, h, 15, 12, straw[2])
    put(px, w, h, 15, 11, straw[4])
    put(px, w, h, 15, 10, straw[5])
    put(px, w, h, 14, 9, straw[5])

    put(px, w, h, 16, 12, moss[2])
    put(px, w, h, 17, 11, straw[3])
    put(px, w, h, 18, 10, straw[4])

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-caravan-water-canteen", (32, 32), draw_canteen()),
        ("fa-wind-carved-crescent-dune", (48, 16), draw_sand_dune()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()