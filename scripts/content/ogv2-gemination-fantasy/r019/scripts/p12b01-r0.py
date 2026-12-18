import math
import os
import random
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
VALID_RGB = {rgb for cols in PAL.values() for rgb in cols}


def put(img, x, y, rgb):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), (rgb[0], rgb[1], rgb[2], 255))


def get_a(img, x, y):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        return img.getpixel((x, y))[3]
    return 0


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def outline_against_transparent(img, region_set, outline_rgb):
    to_outline = []
    for (x, y) in region_set:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if get_a(img, nx, ny) == 0:
                to_outline.append((x, y))
                break
    for x, y in to_outline:
        put(img, x, y, outline_rgb)


def draw_ski_pair():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    pv = PAL["pavement"]
    wd = PAL["wood"]
    dw = PAL["darkwood"]
    cd = PAL["cedar"]
    st = PAL["steel"]

    # 1. Opaque ground contact shadow under snow mound and ski tails
    shadow_spans = {
        40: (5, 28),
        41: (4, 29),
        42: (4, 29),
        43: (4, 28),
        44: (5, 26),
        45: (6, 20),
        46: (11, 17),
    }
    for y, (x0, x1) in shadow_spans.items():
        for x in range(x0, x1 + 1):
            col = pv[1] if (x in (x0, x1) or y >= 45) else pv[0]
            put(img, x, y, col)

    # 2. 3/4 ground snow drift around post base
    mound_spans = {
        35: (9, 24),
        36: (6, 26),
        37: (5, 27),
        38: (4, 28),
        39: (4, 28),
        40: (4, 28),
        41: (5, 27),
        42: (6, 25),
        43: (8, 22),
    }
    mound_pixels = set()
    for y, (x0, x1) in mound_spans.items():
        for x in range(x0, x1 + 1):
            mound_pixels.add((x, y))
            # Top-left directional shading across 3/4 ground snow plane
            if y <= 37 and x <= 14:
                col = wh[6] if (36 <= y <= 37 and 7 <= x <= 12) else cw[5]
            elif y <= 39 and x <= 19:
                col = cw[5] if x <= 11 else cw[4]
            elif y <= 40 and x <= 23:
                col = cw[3]
            elif y <= 41:
                col = cw[2]
            else:
                col = cw[1]
            put(img, x, y, col)
    outline_against_transparent(img, mound_pixels, cw[0])
    # Bottom inner snow rim above dark ground shadow
    for x in range(6, 26):
        for y in range(41, 44):
            if (x, y) in mound_pixels and (x, y + 1) not in mound_pixels:
                put(img, x, y, cw[1] if x > 16 else cw[2])

    # 3. Squared dark-wood post standing in snow (x=11..25, y=10..38)
    for y in range(10, 39):
        for x in range(11, 26):
            if x == 11 or x == 25:
                col = wd[0]
            elif x <= 19:
                # Front face lit from top-left
                col = wd[4] if x <= 15 else wd[3]
                # Vertical wood grain texture
                if (x == 14 and 17 <= y <= 31) or (x == 17 and 15 <= y <= 27) or (x == 18 and 29 <= y <= 36):
                    col = wd[2]
                elif x == 12 and 16 <= y <= 33:
                    col = wd[5]
            elif x == 20:
                # 3D corner bevel between front face and shaded right face
                col = wd[4] if y < 26 else wd[3]
            else:
                # Shaded right side face (x=21..24)
                col = wd[2] if x <= 22 else wd[1]
                if x == 23 and 16 <= y <= 34:
                    col = wd[0]
            # Overhang shadow right beneath the post snow cap
            if y <= 15:
                if x not in (11, 25):
                    col = wd[1] if x <= 20 else wd[0]
            put(img, x, y, col)

    # Banked snow lapping against post base (y=37..39)
    bank_heights = {
        11: 38, 12: 37, 13: 37, 14: 38, 15: 38, 16: 37, 17: 37,
        18: 38, 19: 38, 20: 37, 21: 38, 22: 38, 23: 39, 24: 39, 25: 39,
    }
    for x, yb in bank_heights.items():
        for y in range(yb, 40):
            if y == yb:
                put(img, x, y, cw[4] if x <= 18 else cw[2])
            else:
                put(img, x, y, cw[3] if x <= 19 else cw[2])

    # 4. Thick 3/4 top-down snow cap on post top (x=10..26, y=7..14)
    cap_top = {
        10: 9, 11: 8, 12: 8, 13: 7, 14: 7, 15: 7, 16: 7, 17: 7,
        18: 7, 19: 7, 20: 7, 21: 7, 22: 7, 23: 8, 24: 8, 25: 8, 26: 9,
    }
    cap_bot = {
        10: 12, 11: 13, 12: 14, 13: 14, 14: 13, 15: 13, 16: 13, 17: 14,
        18: 14, 19: 14, 20: 13, 21: 13, 22: 14, 23: 14, 24: 13, 25: 13, 26: 12,
    }
    cap_pixels = set()
    for x in range(10, 27):
        yt, yb = cap_top[x], cap_bot[x]
        for y in range(yt, yb + 1):
            cap_pixels.add((x, y))
            if y == yb:
                col = cw[1] if x >= 20 else cw[2]
            elif y == yb - 1:
                col = cw[2] if x >= 21 else cw[3]
            else:
                if x <= 17 and y <= 10:
                    col = wh[6] if (12 <= x <= 16 and y <= 9) else cw[5]
                elif x <= 21:
                    col = cw[4]
                else:
                    col = cw[3] if y <= 10 else cw[2]
            put(img, x, y, col)
    outline_against_transparent(img, cap_pixels, cw[0])
    # Crisp dark snow boundary where overhanging cap meets dark post
    for x in range(11, 26):
        yb = cap_bot[x]
        put(img, x, yb, cw[0] if x >= 21 else cw[1])

    # 5. Helper to draw one long thin light-wood ski with forward-curled tip & narrow middle straps
    def get_ski_rows(xb, yt):
        # Returns list of (y, x_start, colors_list) for 41px tall thin ski (shaft width = 4px)
        rows = []
        # Curled tip (dy=0..7): curls forward-left by 2px and tapers to an upturned point
        rows.append((yt + 0, xb + 2, [cd[0]]))
        rows.append((yt + 1, xb + 1, [cd[0], cd[5], cd[0]]))
        rows.append((yt + 2, xb + 1, [cd[0], cd[6], cd[0]]))
        rows.append((yt + 3, xb + 0, [cd[0], cd[6], cd[5], cd[0]]))
        rows.append((yt + 4, xb + 0, [cd[0], cd[6], cd[5], cd[0]]))
        rows.append((yt + 5, xb + 0, [cd[0], cd[6], cd[5], cd[2], cd[0]]))
        rows.append((yt + 6, xb + 1, [cd[0], cd[5], cd[4], cd[2], cd[0]]))
        rows.append((yt + 7, xb + 2, [cd[0], cd[4], cd[3], cd[0]]))

        # Upper straight shaft leaning against post (dy=8..19)
        for dy in range(8, 20):
            c1 = cd[6] if dy in (8, 9, 10, 13, 14, 17, 18) else cd[5]
            c2 = cd[5] if dy in (8, 9, 12, 15, 16) else cd[4]
            rows.append((yt + dy, xb + 2, [cd[0], c1, c2, cd[0]]))

        # Middle shaft + narrow leather straps in the middle (dy=20..30)
        for dy in range(20, 31):
            if dy == 20:
                # Upper narrow strap with tiny steel buckle glint
                cols = [dw[0], dw[4], st[5], dw[0]]
            elif dy in (21, 22):
                # Footbed between narrow straps
                cols = [cd[0], cd[4], cd[3], cd[0]]
            elif dy == 23:
                # Lower narrow strap
                cols = [dw[0], dw[3], dw[2], dw[0]]
            else:
                c1 = cd[5] if dy not in (26, 29) else cd[6]
                c2 = cd[4] if dy != 28 else cd[3]
                cols = [cd[0], c1, c2, cd[0]]
            rows.append((yt + dy, xb + 1, cols))

        # Lower shaft & tail resting forward on snow mound (dy=31..40)
        for dy in range(31, 41):
            if dy == 40:
                cols = [cd[0], cd[0], cd[0], cd[0]]
            elif dy == 39:
                cols = [cd[0], cd[4], cd[3], cd[0]]
            else:
                c1 = cd[5] if dy not in (33, 36) else cd[6]
                c2 = cd[4] if dy != 35 else cd[3]
                cols = [cd[0], c1, c2, cd[0]]
            rows.append((yt + dy, xb + 0, cols))
        return rows

    ski1_rows = get_ski_rows(6, 3)   # y=3..43
    ski2_rows = get_ski_rows(12, 4)  # y=4..44

    # Cast 1px contact shadows from skis onto post, snow cap, and snow drift
    for ski_rows in (ski1_rows, ski2_rows):
        for y, xs, cols in ski_rows:
            xr = xs + len(cols)
            if get_a(img, xr, y) == 255:
                cur = img.getpixel((xr, y))[:3]
                if cur in cw or cur in wh:
                    put(img, xr, y, cw[1] if y < 35 else cw[2])
                elif cur in wd:
                    put(img, xr, y, wd[1] if xr <= 19 else wd[0])

    # Draw both long thin wooden skis
    for ski_rows in (ski1_rows, ski2_rows):
        for y, xs, cols in ski_rows:
            for i, col in enumerate(cols):
                put(img, xs + i, y, col)

    # Small snow flecks lapping over the very bottom corners of the ski tails & dark contact shadow
    put(img, 5, 43, cw[4])
    put(img, 6, 44, pv[0])
    put(img, 7, 44, pv[0])
    put(img, 8, 44, pv[0])
    put(img, 9, 44, cw[2])

    put(img, 11, 44, cw[3])
    put(img, 12, 45, pv[0])
    put(img, 13, 45, pv[0])
    put(img, 14, 45, pv[0])
    put(img, 15, 45, pv[0])
    put(img, 16, 44, cw[1])

    return img


def draw_holly_bush():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    fl = PAL["foliage"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    rd = PAL["red"]
    pv = PAL["pavement"]

    # 1. Opaque ground contact shadow at base (y=26..29)
    shadow_rows = {
        26: (6, 25),
        27: (5, 26),
        28: (5, 26),
        29: (8, 23),
    }
    for y, (x0, x1) in shadow_rows.items():
        for x in range(x0, x1 + 1):
            col = pv[1] if (y == 29 or x in (x0, x1)) else pv[0]
            put(img, x, y, col)

    # 2. Core rounded dark-green holly foliage body
    foliage_pixels = set()
    for y in range(7, 27):
        for x in range(4, 28):
            nx = (x - 15.5) / 12.2
            ny = (y - 17.2) / 10.2
            if nx * nx + ny * ny <= 1.0:
                foliage_pixels.add((x, y))
                # Top-left 3/4 spherical shading
                light = -0.55 * nx - 0.45 * ny
                if light > 0.25:
                    col = fl[3]
                elif light > -0.15:
                    col = fl[2]
                else:
                    col = fl[1]
                put(img, x, y, col)

    # 3. Spiky holly leaf stamp helper (creates prickly jagged silhouette & layered interior leaves)
    # Templates use characters: '0'..'5' -> fl[0..5], '.' -> skip
    LEAF_LEFT = [
        ".00...",
        "0430..",
        ".0432.",
        "053210",
        ".0020.",
    ]
    LEAF_RIGHT = [
        "...00.",
        "..0320",
        ".03210",
        "032110",
        ".0100.",
    ]
    LEAF_DOWN_L = [
        ".0330.",
        "043210",
        ".04210",
        "04320.",
        ".000..",
    ]
    LEAF_DOWN_R = [
        ".0220.",
        "032210",
        "03210.",
        ".03210",
        "..000.",
    ]

    def stamp_leaf(tx, ty, tmpl, shift=0):
        for dy, row in enumerate(tmpl):
            for dx, ch in enumerate(row):
                if ch == ".":
                    continue
                idx = int(ch)
                if idx > 0:
                    idx = max(1, min(5, idx + shift))
                px, py = tx + dx, ty + dy
                if 0 <= px < 32 and 0 <= py < 32:
                    put(img, px, py, fl[idx])
                    foliage_pixels.add((px, py))

    # Perimeter spiky holly leaves jutting outward all around left, bottom, and right
    perim_stamps = [
        (2, 9, LEAF_LEFT, 0),
        (1, 13, LEAF_LEFT, 0),
        (1, 17, LEAF_LEFT, 0),
        (2, 21, LEAF_LEFT, -1),
        (4, 23, LEAF_DOWN_L, -1),
        (8, 24, LEAF_DOWN_L, -1),
        (12, 24, LEAF_DOWN_R, -1),
        (16, 24, LEAF_DOWN_L, -1),
        (20, 24, LEAF_DOWN_R, -1),
        (23, 22, LEAF_DOWN_R, -1),
        (25, 9, LEAF_RIGHT, -1),
        (26, 13, LEAF_RIGHT, -1),
        (26, 17, LEAF_RIGHT, -1),
        (25, 20, LEAF_RIGHT, -1),
    ]
    for tx, ty, tmpl, sh in perim_stamps:
        stamp_leaf(tx, ty, tmpl, sh)

    # Interior shingled spiky holly leaves (back-to-front so sharp clefts & spines read clearly)
    interior_stamps = [
        (5, 11, LEAF_DOWN_L, 0),
        (10, 11, LEAF_DOWN_R, 0),
        (15, 11, LEAF_DOWN_L, 0),
        (20, 11, LEAF_DOWN_R, -1),
        (4, 15, LEAF_LEFT, 0),
        (8, 15, LEAF_DOWN_L, 0),
        (13, 15, LEAF_DOWN_R, 0),
        (18, 15, LEAF_DOWN_L, -1),
        (22, 15, LEAF_RIGHT, -1),
        (5, 19, LEAF_DOWN_L, 0),
        (9, 19, LEAF_DOWN_R, 0),
        (14, 19, LEAF_DOWN_L, -1),
        (19, 19, LEAF_DOWN_R, -1),
        (7, 22, LEAF_DOWN_L, -1),
        (13, 22, LEAF_DOWN_R, -1),
        (18, 22, LEAF_DOWN_R, -1),
    ]
    for tx, ty, tmpl, sh in interior_stamps:
        stamp_leaf(tx, ty, tmpl, sh)

    # Ensure every exterior foliage pixel touching transparent space is outlined in foliage[0]
    outline_against_transparent(img, foliage_pixels, fl[0])

    # Add extra crisp 1px spiky thorn tips around the silhouette
    extra_spikes = [
        (2, 10), (1, 14), (1, 19), (3, 23),
        (7, 28), (11, 28), (15, 28), (19, 28), (23, 27),
        (29, 10), (30, 15), (30, 19), (28, 23),
    ]
    for sx, sy in extra_spikes:
        put(img, sx, sy, fl[0])

    # 4. ONE continuous, uneven snow layer across the whole 3/4 top of the bush (x=5..26, y=3..14)
    # Single unified rounded crown on top; irregular 4-wave front edge (no two separate blobs)
    snow_top = {
        5: 8, 6: 6, 7: 5, 8: 5, 9: 4, 10: 4, 11: 3, 12: 3, 13: 3, 14: 3, 15: 3,
        16: 3, 17: 3, 18: 4, 19: 4, 20: 4, 21: 5, 22: 5, 23: 6, 24: 6, 25: 7, 26: 8,
    }
    snow_bot = {
        5: 11, 6: 12, 7: 13, 8: 13, 9: 12, 10: 11, 11: 12, 12: 13, 13: 14, 14: 14, 15: 13,
        16: 12, 17: 11, 18: 12, 19: 13, 20: 14, 21: 13, 22: 11, 23: 12, 24: 13, 25: 12, 26: 11,
    }
    snow_pixels = set()
    for x in range(5, 27):
        yt, yb = snow_top[x], snow_bot[x]
        for y in range(yt, yb + 1):
            snow_pixels.add((x, y))
            if y == yb:
                col = cw[1] if x >= 19 else cw[2]
            elif y == yb - 1:
                col = cw[2] if x >= 20 else cw[3]
            else:
                if x <= 16 and y <= 9:
                    if 8 <= x <= 14 and y <= 7:
                        col = wh[6]
                    else:
                        col = cw[5]
                elif x <= 20:
                    col = cw[4] if y <= 10 else cw[3]
                else:
                    col = cw[3] if y <= 9 else cw[2]
            put(img, x, y, col)

        # 1px dark overhang shadow directly under the uneven snow lip
        put(img, x, yb + 1, fl[0])

    # Outline exterior snow edge against transparency in coolwhite[0]
    outline_against_transparent(img, snow_pixels, cw[0])

    # Small spiky green leaf tips poking naturally at the far upper sides & beneath snow notches
    put(img, 4, 8, fl[0])
    put(img, 3, 8, fl[0])
    put(img, 4, 9, fl[3])
    put(img, 27, 8, fl[0])
    put(img, 28, 8, fl[0])
    put(img, 27, 9, fl[2])

    put(img, 10, 12, fl[4])
    put(img, 17, 12, fl[3])
    put(img, 22, 12, fl[2])

    # 5. Scattered small clusters of scarlet berries all over the foliage (asymmetrical, no face pattern)
    def draw_berry_cluster(bx, by, count=3, shaded=False):
        h_col = rd[4] if shaded else rd[5]
        m_col = rd[3] if shaded else rd[4]
        b_col = rd[2] if shaded else rd[3]
        s_col = rd[1] if shaded else rd[2]
        c_col = rd[1]

        if count == 3:
            pocket = [
                (bx, by - 1), (bx + 1, by - 1), (bx + 2, by - 1),
                (bx - 1, by), (bx + 3, by),
                (bx - 1, by + 1), (bx + 3, by + 1),
                (bx, by + 2), (bx + 3, by + 2),
                (bx + 1, by + 3), (bx + 2, by + 3),
            ]
            for px, py in pocket:
                if (px, py) not in snow_pixels and get_a(img, px, py) == 255:
                    put(img, px, py, rd[0] if (px + py) % 2 == 0 else fl[0])
            # Berry 1 (top-left)
            put(img, bx, by, h_col)
            put(img, bx + 1, by, b_col)
            put(img, bx, by + 1, b_col)
            # Center crease
            put(img, bx + 1, by + 1, c_col)
            # Berry 2 (top-right)
            put(img, bx + 2, by, m_col)
            put(img, bx + 2, by + 1, s_col)
            # Berry 3 (bottom)
            put(img, bx + 1, by + 2, m_col)
            put(img, bx + 2, by + 2, s_col)
        else:
            pocket = [
                (bx, by - 1), (bx + 1, by - 1),
                (bx - 1, by), (bx + 2, by),
                (bx - 1, by + 1), (bx + 3, by + 1),
                (bx, by + 2), (bx + 3, by + 2),
                (bx + 1, by + 3), (bx + 2, by + 3),
            ]
            for px, py in pocket:
                if (px, py) not in snow_pixels and get_a(img, px, py) == 255:
                    put(img, px, py, rd[0] if (px + py) % 2 == 0 else fl[0])
            # Berry 1
            put(img, bx, by, h_col)
            put(img, bx + 1, by, b_col)
            put(img, bx, by + 1, b_col)
            put(img, bx + 1, by + 1, c_col)
            # Berry 2
            put(img, bx + 2, by + 1, m_col)
            put(img, bx + 1, by + 2, s_col)
            put(img, bx + 2, by + 2, s_col)

    berry_clusters = [
        (7, 14, 3, False),
        (15, 16, 3, False),
        (22, 14, 3, True),
        (4, 19, 2, False),
        (10, 20, 3, False),
        (18, 19, 2, True),
        (23, 20, 2, True),
        (14, 23, 2, False),
    ]
    for bx, by, cnt, sh in berry_clusters:
        draw_berry_cluster(bx, by, cnt, sh)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-winter-ski-pair", (32, 48), draw_ski_pair()),
        ("fa-winter-holly-bush", (32, 32), draw_holly_bush()),
    ]

    for sprite_id, (w, h), img in sprites:
        validate_sprite(img, w, h, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()