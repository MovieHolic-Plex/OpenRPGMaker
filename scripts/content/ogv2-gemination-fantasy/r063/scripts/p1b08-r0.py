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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for ramp in PAL.values()
    for c in ramp
}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def is_edge(mask, x, y, w, h):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or (nx, ny) not in mask:
            return True
    return False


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
                    f"{sprite_id}: unauthorized RGB {(r, g, b)} at ({x}, {y})"
                )


def draw_folded_leaf(img, p0, p1, p2, max_w, ramp, lit_bias=0.0):
    """Draws a thick 3/4-view folded leaf blade along a quadratic Bezier curve."""
    w, h = img.size
    samples = []
    steps = 64
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        bx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        by = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        if t < 0.25:
            rad = max_w * (0.72 + 0.28 * (t / 0.25))
        elif t < 0.65:
            rad = max_w
        else:
            rad = max_w * max(0.22, 1.0 - ((t - 0.65) / 0.35) * 0.82)
        samples.append((t, bx, by, rad))

    mask = {}
    x_min = max(0, int(min(p0[0], p1[0], p2[0]) - max_w - 2))
    x_max = min(w - 1, int(max(p0[0], p1[0], p2[0]) + max_w + 2))
    y_min = max(0, int(min(p0[1], p1[1], p2[1]) - max_w - 2))
    y_max = min(h - 1, int(max(p0[1], p1[1], p2[1]) + max_w + 2))

    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            best_d2 = 1e9
            best_info = None
            for t, bx, by, rad in samples:
                d2 = (x - bx) ** 2 + (y - by) ** 2
                if d2 < best_d2:
                    best_d2 = d2
                    best_info = (t, bx, by, rad)
            if best_info is not None:
                t, bx, by, rad = best_info
                if best_d2 <= rad * rad:
                    mask[(x, y)] = (t, y - by, rad)

    n_shades = len(ramp)
    for (x, y), (t, dy, rad) in mask.items():
        if is_edge(mask, x, y, w, h):
            put_px(img, x, y, ramp[0])
        else:
            rel_y = dy / max(0.8, rad) - lit_bias
            if -0.65 <= rel_y <= -0.08 and 0.15 <= t <= 0.72:
                idx = n_shades - 1
            elif rel_y <= 0.15:
                idx = n_shades - 2
            elif rel_y <= 0.48:
                idx = max(2, n_shades - 3)
            else:
                idx = 1 if t < 0.35 else 2
            put_px(img, x, y, ramp[min(n_shades - 1, max(1, idx))])


def make_crooked_neck_squash():
    """fa-crooked-neck-squash: 32x16 px."""
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    soil = PAL["soil"]
    yel = PAL["yellow"]
    fol = PAL["foliage"]

    # 1. Grounded crumbly 3/4 soil bed & opaque contact shadow
    soil_rows = {
        9: [(4, 16)],
        10: [(2, 18), (21, 29)],
        11: [(1, 30)],
        12: [(1, 30)],
        13: [(2, 29)],
        14: [(4, 27)],
        15: [(7, 19), (21, 26)],
    }
    soil_mask = set()
    for y, spans in soil_rows.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                soil_mask.add((x, y))

    for (x, y) in soil_mask:
        if is_edge(soil_mask, x, y, w, h):
            put_px(img, x, y, soil[0])
        else:
            # Contact shadow under belly and blunt stem, lighter top-left soil clods
            if (5 <= x <= 17 and 11 <= y <= 13) or (21 <= x <= 27 and 11 <= y <= 13):
                c = soil[0] if y <= 12 else soil[1]
            elif y <= 11 and (x <= 5 or 18 <= x <= 21):
                c = soil[3]
            elif (x + y * 3) % 5 == 0:
                c = soil[3]
            else:
                c = soil[2]
            put_px(img, x, y, c)

    for hx, hy in ((3, 11), (19, 11), (20, 12), (8, 14), (15, 14), (27, 12)):
        if (hx, hy) in soil_mask and not is_edge(soil_mask, hx, hy, w, h):
            put_px(img, hx, hy, soil[4])

    # 2. Golden summer squash: bulbous base on left + sharply hooked neck on right
    squash_spans = {
        1: [(19, 24)],
        2: [(6, 14), (18, 26)],
        3: [(5, 17), (18, 27)],
        4: [(4, 28)],
        5: [(4, 20), (25, 28)],
        6: [(3, 19), (25, 28)],
        7: [(3, 18), (24, 28)],
        8: [(3, 18), (24, 27)],
        9: [(3, 17), (24, 26)],
        10: [(4, 17)],
        11: [(4, 16)],
        12: [(5, 15)],
        13: [(7, 13)],
    }
    squash_mask = set()
    for y, spans in squash_spans.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                squash_mask.add((x, y))

    # Blunt green stem mask resting angled against the soil
    stem_spans = {
        9: [(23, 26)],
        10: [(22, 26)],
        11: [(21, 26)],
        12: [(22, 25)],
    }
    stem_mask = set()
    for y, spans in stem_spans.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                stem_mask.add((x, y))
                squash_mask.discard((x, y))

    # Compute column top/bottom for bulbous section shading
    col_bounds = {}
    for x in range(3, 19):
        ys = [y for (sx, y) in squash_mask if sx == x]
        if ys:
            col_bounds[x] = (min(ys), max(ys))

    for (x, y) in squash_mask:
        # Material outline in darkest yellow shade
        edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in squash_mask and (nx, ny) not in stem_mask:
                edge = True
                break
        if edge:
            put_px(img, x, y, yel[0])
            continue

        if x <= 17:
            y0, y1 = col_bounds[x]
            ny = (y - y0) / max(1.0, (y1 - y0))
            # 3/4 top plane clearly visible on upper ~40% of bulbous body
            if ny < 0.36:
                c = yel[4]
            elif ny < 0.65:
                c = yel[3]
            elif ny < 0.84:
                c = yel[2]
            else:
                c = yel[1]
            put_px(img, x, y, c)
        else:
            # Sharply hooked neck 3D shading (top-left light, inner/right hook shaded)
            if y == 2 and 19 <= x <= 25:
                c = yel[4]
            elif y == 3 and 18 <= x <= 24:
                c = yel[4]
            elif (x, y) in ((25, 3), (26, 4), (18, 4), (19, 4)):
                c = yel[3]
            elif x <= 25 and y <= 6:
                c = yel[3]
            elif x >= 27 or y >= 8:
                c = yel[1]
            else:
                c = yel[2]
            put_px(img, x, y, c)

    # Longitudinal ribs, specular highlights, and bumpy summer-squash texture
    highlights = [
        (7, 3), (8, 3), (9, 3), (10, 3), (11, 3), (12, 3),
        (6, 4), (8, 5), (10, 4), (12, 5), (14, 4), (16, 4),
        (20, 2), (21, 2), (22, 2), (19, 3), (24, 2),
    ]
    for hx, hy in highlights:
        if (hx, hy) in squash_mask:
            put_px(img, hx, hy, yel[5])

    # Subtle lower front ribs and bumpy dimples
    for mx, my in ((6, 6), (8, 6), (10, 6), (12, 6), (14, 6), (25, 5)):
        if (mx, my) in squash_mask:
            put_px(img, mx, my, yel[4])
    for dx, dy in ((7, 9), (9, 10), (11, 9), (13, 10), (15, 9), (5, 9)):
        if (dx, dy) in squash_mask:
            put_px(img, dx, dy, yel[2])
    for sx, sy in ((7, 12), (8, 12), (9, 12), (10, 12), (11, 12), (12, 12), (13, 11)):
        if (sx, sy) in squash_mask:
            put_px(img, sx, sy, yel[1])

    # Blossom end scar on far left tip
    put_px(img, 3, 7, yel[0])
    put_px(img, 4, 7, yel[1])

    # 3. Blunt green stem & calyx resting on the soil
    for (x, y) in stem_mask:
        if is_edge(stem_mask, x, y, w, h) and y >= 10:
            put_px(img, x, y, fol[0])
        elif x == 21 or x == 26 or y == 12:
            put_px(img, x, y, fol[0])
        else:
            put_px(img, x, y, fol[3])

    # Crisp stem shading & calyx teeth gripping neck
    put_px(img, 24, 8, fol[0])
    put_px(img, 25, 8, fol[4])
    put_px(img, 26, 8, fol[2])
    put_px(img, 23, 9, fol[0])
    put_px(img, 24, 9, fol[5])
    put_px(img, 25, 9, fol[3])
    put_px(img, 26, 9, fol[0])
    put_px(img, 22, 10, fol[0])
    put_px(img, 23, 10, fol[4])
    put_px(img, 24, 10, fol[3])
    put_px(img, 25, 10, fol[2])
    put_px(img, 22, 11, fol[3])
    put_px(img, 23, 11, fol[2])
    put_px(img, 24, 11, fol[1])
    put_px(img, 25, 11, fol[1])

    return img


def draw_leek_pompom(img, cx, cy, rx, ry):
    """Draws a spherical 3/4 cream allium pompom blossom with floret clusters."""
    w, h = img.size
    crm = PAL["cream"]
    mask = set()

    for y in range(max(0, int(cy - ry - 2)), min(h, int(cy + ry + 3))):
        for x in range(max(0, int(cx - rx - 2)), min(w, int(cx + rx + 3))):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            ang = math.atan2(dy, dx)
            scallop = 1.0 + 0.065 * math.cos(ang * 10.0) + 0.03 * math.sin(ang * 6.0)
            if dx * dx + dy * dy <= scallop * scallop:
                mask.add((x, y))

    for (x, y) in mask:
        if is_edge(mask, x, y, w, h):
            put_px(img, x, y, crm[0])
            continue

        dx = (x - cx) / rx
        dy = (y - cy) / ry
        # Top-left spherical light + 3/4 top dome prominence
        light = -0.58 * dx - 0.72 * dy + 0.25 * math.sqrt(max(0.0, 1.0 - dx * dx - dy * dy))
        # Micro-floret texture pattern
        floret = ((x * 3 + y * 5) % 4 == 0) and (dx * dx + dy * dy < 0.76)
        crevice = ((x * 5 + y * 3) % 7 == 0) and (light < 0.45)

        if light > 0.48:
            idx = 6 if (floret or light > 0.66) else 5
        elif light > 0.18:
            idx = 5 if floret else (3 if crevice else 4)
        elif light > -0.15:
            idx = 4 if floret else (2 if crevice else 3)
        elif light > -0.42:
            idx = 3 if floret else 2
        else:
            idx = 1

        put_px(img, x, y, crm[idx])


def draw_leek_white_base(img, cx, y_top, y_bot):
    """Draws a stout cylindrical 3/4 white leek shank curving at the root plate."""
    wht = PAL["white"]
    grn = PAL["green"]
    crm = PAL["cream"]
    half_w = 4  # 9px total width: cx-4 .. cx+4

    for y in range(y_top, y_bot + 1):
        # Taper slightly at very bottom row for 3/4 cylinder roundness
        hw = half_w - 1 if y == y_bot else (half_w - 2 if y == y_bot + 1 else half_w)
        for dx in range(-hw, hw + 1):
            x = cx + dx
            if dx == -hw or dx == hw or y == y_bot:
                put_px(img, x, y, wht[0])
                continue

            # Subtle pale transition right under the green leaf collar
            if y <= y_top + 1:
                c = grn[5] if dx <= 0 else grn[4]
                put_px(img, x, y, c)
                continue

            # Cylindrical 3/4 shading with curved horizontal leaf-sheath rings
            ring = (y - y_top - (1 if abs(dx) <= 1 else 0)) % 4 == 0
            if dx == -3:
                idx = 4
            elif dx == -2:
                idx = 5 if ring else 6
            elif dx == -1:
                idx = 5 if not ring else 4
            elif dx == 0:
                idx = 5 if not ring else 4
            elif dx == 1:
                idx = 4 if not ring else 3
            elif dx == 2:
                idx = 3 if y < y_bot - 2 else 2
            else:
                idx = 2 if y < y_bot - 3 else 1
            put_px(img, x, y, wht[idx])

    # Rounded bottom contour pixel row + short rootlet ticks
    for dx in range(-2, 3):
        put_px(img, cx + dx, y_bot, wht[2] if dx >= 1 else wht[4])
        put_px(img, cx + dx, y_bot + 1, wht[0])
    for rdx in (-2, 0, 2):
        put_px(img, cx + rdx, y_bot + 1, crm[2])


def make_leek_flower_pair():
    """fa-leek-flower-pair: 32x48 px."""
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    soil = PAL["soil"]
    grn = PAL["green"]
    crm = PAL["cream"]

    # 1. Grounded contact shadow & dark soil base under both leeks
    shadow_rows = {
        42: [(4, 15)],
        43: [(3, 28)],
        44: [(2, 29)],
        45: [(3, 29)],
        46: [(5, 14), (16, 28)],
        47: [(18, 25)],
    }
    sh_mask = set()
    for y, spans in shadow_rows.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                sh_mask.add((x, y))
    for (x, y) in sh_mask:
        if is_edge(sh_mask, x, y, w, h):
            put_px(img, x, y, soil[0])
        elif y <= 44 and (x <= 5 or 14 <= x <= 17):
            put_px(img, x, y, soil[2])
        else:
            put_px(img, x, y, soil[1])

    # 2. Back-layer folded leaves for both leeks
    # Left leek (cx=9) back arching blades
    draw_folded_leaf(img, (8, 31), (4, 19), (1, 26), 2.3, grn, lit_bias=0.05)
    draw_folded_leaf(img, (10, 31), (15, 20), (18, 27), 2.2, grn, lit_bias=-0.05)

    # Right leek (cx=22) back arching blades
    draw_folded_leaf(img, (21, 33), (16, 24), (13, 30), 2.2, grn, lit_bias=0.0)
    draw_folded_leaf(img, (23, 33), (27, 23), (30, 30), 2.3, grn, lit_bias=-0.05)

    # 3. Stout white cylindrical bases
    draw_leek_white_base(img, cx=9, y_top=31, y_bot=43)
    draw_leek_white_base(img, cx=22, y_top=33, y_bot=45)

    # 4. Stout central flower stalks (scapes) emerging from the leaf sheaths
    for cx, y0, y1 in ((9, 13, 32), (22, 21, 34)):
        for y in range(y0, y1 + 1):
            put_px(img, cx - 2, y, grn[0])
            put_px(img, cx - 1, y, grn[4])
            put_px(img, cx, y, grn[5] if y < y1 - 3 else grn[4])
            put_px(img, cx + 1, y, grn[3] if y < y1 - 2 else grn[2])
            put_px(img, cx + 2, y, grn[0])

    # 5. Front thick folded leaves fanning out over the white bases
    # Left leek (cx=9): overlapping V-sheath blades fanning left and right over white base
    draw_folded_leaf(img, (11, 34), (5, 26), (1, 34), 2.6, grn, lit_bias=0.08)
    draw_folded_leaf(img, (7, 35), (13, 28), (17, 35), 2.5, grn, lit_bias=0.02)

    # Right leek (cx=22): overlapping V-sheath blades fanning over its white base
    draw_folded_leaf(img, (24, 36), (18, 29), (13, 37), 2.5, grn, lit_bias=0.06)
    draw_folded_leaf(img, (20, 37), (26, 29), (30, 38), 2.6, grn, lit_bias=0.02)

    # 6. Small papery spathe bracts beneath each blossom head
    for cx, by in ((9, 14), (22, 22)):
        for dx, c in ((-2, crm[0]), (-1, crm[4]), (0, crm[3]), (1, crm[2]), (2, crm[0])):
            put_px(img, cx + dx, by, c)
        put_px(img, cx - 2, by + 1, crm[3])
        put_px(img, cx - 3, by + 1, crm[0])
        put_px(img, cx + 2, by + 1, crm[1])

    # 7. Cream pompom blossoms at uneven heights (left high y=1..14, right lower y=9..22)
    draw_leek_pompom(img, cx=9.0, cy=7.5, rx=7.1, ry=6.6)
    draw_leek_pompom(img, cx=22.0, cy=15.5, rx=7.0, ry=6.2)

    return img


def draw_broad_plant_leaf(img, cx, cy, rx, ry, angle_deg, fol, bright_boost=0):
    """Draws a broad lobed 3/4-view eggplant leaf with midrib and material outline."""
    w, h = img.size
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    mask = {}

    for y in range(max(0, int(cy - max(rx, ry) - 2)), min(h, int(cy + max(rx, ry) + 3))):
        for x in range(max(0, int(cx - max(rx, ry) - 2)), min(w, int(cx + max(rx, ry) + 3))):
            dx = x - cx
            dy = y - cy
            lx = (dx * ca + dy * sa) / rx
            ly = (-dx * sa + dy * ca) / ry
            # Gentle aubergine leaf lobes along sides
            lobe = 1.0 + 0.08 * math.cos(math.atan2(ly, lx) * 5.0)
            d2 = lx * lx + ly * ly
            if d2 <= lobe * lobe:
                mask[(x, y)] = (lx, ly)

    for (x, y), (lx, ly) in mask.items():
        if is_edge(mask, x, y, w, h):
            put_px(img, x, y, fol[0])
            continue

        # Top-left lighting + bright central midrib
        is_vein = abs(ly) < 0.16 and -0.65 < lx < 0.72
        light = -0.35 * ((x - cx) / rx) - 0.55 * ((y - cy) / ry)
        if is_vein:
            idx = 5 + bright_boost
        elif light > 0.22:
            idx = 4 + bright_boost
        elif light > -0.12:
            idx = 3 + bright_boost
        elif light > -0.40:
            idx = 2 + max(0, bright_boost)
        else:
            idx = 1
        put_px(img, x, y, fol[min(6, max(1, idx))])


def draw_white_aubergine(img, cx, top_y, extra_tall=False):
    """Draws an egg-shaped glossy white aubergine with a green star calyx cap."""
    wht = PAL["white"]
    fol = PAL["foliage"]

    # Egg body rows relative to top_y (wider plump lower belly, narrower upper crown)
    if extra_tall:
        widths = [1, 2, 2, 3, 3, 3, 3, 3, 2, 1]  # 10 rows of white egg + calyx above
        body_start = top_y + 2
    else:
        widths = [1, 2, 2, 3, 3, 3, 3, 2, 1]  # 9 rows of white egg + calyx above
        body_start = top_y + 2

    egg_mask = set()
    for i, hw in enumerate(widths):
        y = body_start + i
        for dx in range(-hw, hw + 1):
            egg_mask.add((cx + dx, y))

    w, h = img.size
    n_rows = len(widths)
    for (x, y) in egg_mask:
        if is_edge(egg_mask, x, y, w, h):
            put_px(img, x, y, wht[0])
            continue

        dx = x - cx
        ri = y - body_start
        # Glossy porcelain-white 3D egg shading (top-left specular gleam, bottom-right curve)
        if dx in (-2, -1) and 1 <= ri <= 3:
            idx = 6
        elif dx <= 0 and ri <= n_rows - 4:
            idx = 5
        elif dx == -2 and ri <= n_rows - 3:
            idx = 4
        elif dx == 0 and ri <= n_rows - 3:
            idx = 4
        elif dx == 1 and ri <= n_rows - 4:
            idx = 3
        elif dx == 2 and ri <= n_rows - 4:
            idx = 2
        elif ri >= n_rows - 3 and dx >= 1:
            idx = 1
        else:
            idx = 3
        put_px(img, x, y, wht[idx])

    # Crisp specular highlight dot on upper-left swell
    put_px(img, cx - 1, body_start + 2, wht[6])
    put_px(img, cx - 1, body_start + 3, wht[6])
    put_px(img, cx - 2, body_start + 3, wht[5])

    # Green stem & 3-pronged star calyx gripping the top of the egg
    put_px(img, cx, top_y, fol[0])
    put_px(img, cx - 1, top_y + 1, fol[0])
    put_px(img, cx, top_y + 1, fol[4])
    put_px(img, cx + 1, top_y + 1, fol[0])

    # Calyx crown row
    put_px(img, cx - 2, top_y + 2, fol[0])
    put_px(img, cx - 1, top_y + 2, fol[5])
    put_px(img, cx, top_y + 2, fol[3])
    put_px(img, cx + 1, top_y + 2, fol[2])
    put_px(img, cx + 2, top_y + 2, fol[0])

    # Pointed green sepal tips overlapping the white fruit top
    put_px(img, cx - 2, top_y + 3, fol[3])
    put_px(img, cx, top_y + 3, fol[4])
    put_px(img, cx + 2, top_y + 3, fol[1])


def make_white_eggplant_tub():
    """fa-white-eggplant-tub: 32x32 px."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    soil = PAL["soil"]
    pot = PAL["floorwood"]  # Warm golden-ochre terracotta ramp
    rim = PAL["wood"]       # Dark glazed/fired rolled rim ramp
    fol = PAL["foliage"]

    # 1. Soft opaque contact shadow under the tub
    for y, (x0, x1) in ((27, (6, 25)), (28, (5, 26)), (29, (6, 25)), (30, (9, 22))):
        for x in range(x0, x1 + 1):
            c = soil[0] if (8 <= x <= 23 and y <= 29) else soil[1]
            put_px(img, x, y, c)

    # 2. Ochre pot body (tapered 3/4 cylinder below the dark rolled rim)
    pot_mask = set()
    for y in range(18, 30):
        t = (y - 18) / 11.0
        half_w = 10.6 - 2.3 * t
        # Curved 3/4 elliptical bottom contour
        for x in range(4, 28):
            dx = x - 15.5
            if abs(dx) <= half_w:
                bot_curve = 27.6 + 1.8 * math.sqrt(max(0.0, 1.0 - (dx / half_w) ** 2))
                if y <= bot_curve:
                    pot_mask.add((x, y))

    for (x, y) in pot_mask:
        if is_edge(pot_mask, x, y, w, h):
            put_px(img, x, y, pot[0])
            continue

        dx = x - 15.5
        # Front rim overhang line for under-rim cast shadow
        rim_front_y = 16.5 + 3.6 * math.sqrt(max(0.0, 1.0 - (dx / 12.5) ** 2))
        if y <= rim_front_y + 1.2:
            c = pot[1] if dx > -2 else pot[2]
        else:
            # Cylindrical top-left lighting on ochre tub
            if dx < -7.5:
                c = pot[3]
            elif dx < -3.5:
                c = pot[5] if y < 26 else pot[4]
            elif dx < 1.8:
                c = pot[4]
            elif dx < 5.5:
                c = pot[3]
            elif dx < 8.0:
                c = pot[2]
            else:
                c = pot[1]

            # Subtle curved decorative clay band mid-tub
            band_y = 23.2 + 1.4 * math.sqrt(max(0.0, 1.0 - (dx / 10.0) ** 2))
            if abs(y - band_y) < 0.55:
                c = pot[2] if dx >= 0 else pot[3]
            elif abs(y - (band_y + 1.0)) < 0.55 and -6.5 <= dx <= 2.5:
                c = pot[5]

        put_px(img, x, y, c)

    # 3. Dark rolled rim ellipse (back arc) & dark potting soil inside tub
    rim_cx, rim_cy = 15.5, 16.2
    outer_rx, outer_ry = 12.5, 4.3
    inner_rx, inner_ry = 9.6, 2.3

    back_rim_mask = set()
    soil_tub_mask = set()
    for y in range(11, 21):
        for x in range(2, 30):
            od = ((x - rim_cx) / outer_rx) ** 2 + ((y - rim_cy) / outer_ry) ** 2
            id_ = ((x - rim_cx) / inner_rx) ** 2 + ((y - rim_cy) / inner_ry) ** 2
            if id_ <= 1.0:
                soil_tub_mask.add((x, y))
            elif od <= 1.0 and y <= 17:
                back_rim_mask.add((x, y))

    for (x, y) in back_rim_mask:
        if is_edge(back_rim_mask | soil_tub_mask, x, y, w, h):
            put_px(img, x, y, rim[0])
        else:
            put_px(img, x, y, rim[3] if x < 16 else rim[2])

    for (x, y) in soil_tub_mask:
        c = soil[0] if (y <= 15 or abs(x - 15.5) < 4.5) else (soil[2] if x < 13 else soil[1])
        put_px(img, x, y, c)

    # 4. Low bushy plant interior cushion & upper/back broad leaves
    for y in range(5, 16):
        for x in range(6, 26):
            d = ((x - 15.5) / 9.8) ** 2 + ((y - 10.5) / 5.5) ** 2
            if d <= 1.0:
                put_px(img, x, y, fol[0] if d > 0.78 else fol[1])

    # Main woody-green plant stems rooted in the tub soil
    for sx, sy0, sy1, sc in ((15, 11, 16, fol[2]), (16, 11, 16, fol[1]), (12, 12, 15, fol[2]), (19, 12, 15, fol[1])):
        for sy in range(sy0, sy1 + 1):
            put_px(img, sx, sy, sc)

    # Low plant crown leaves in 3/4 top-down rosette
    draw_broad_plant_leaf(img, 15.5, 4.5, 6.2, 3.4, 0, fol, bright_boost=1)
    draw_broad_plant_leaf(img, 7.5, 4.5, 5.6, 3.2, -18, fol, bright_boost=1)
    draw_broad_plant_leaf(img, 23.5, 5.2, 5.5, 3.2, 18, fol, bright_boost=0)
    draw_broad_plant_leaf(img, 5.0, 11.5, 3.6, 2.6, -28, fol, bright_boost=0)
    draw_broad_plant_leaf(img, 26.2, 12.0, 3.6, 2.6, 28, fol, bright_boost=0)

    # Mid-layer leaves framing the interior & central fruit stem
    draw_broad_plant_leaf(img, 11.5, 11.5, 4.4, 2.8, -12, fol, bright_boost=0)
    draw_broad_plant_leaf(img, 19.8, 11.8, 4.4, 2.8, 12, fol, bright_boost=0)

    # 5. Front half of the dark rolled rim (drawn cleanly over soil and lower stems)
    front_rim_mask = set()
    for y in range(15, 22):
        for x in range(3, 29):
            dx = (x - rim_cx) / outer_rx
            if abs(dx) <= 1.0:
                y_outer = rim_cy + outer_ry * math.sqrt(max(0.0, 1.0 - dx * dx))
                if abs((x - rim_cx) / inner_rx) <= 1.0:
                    idx_x = (x - rim_cx) / inner_rx
                    y_inner = rim_cy + inner_ry * math.sqrt(max(0.0, 1.0 - idx_x * idx_x))
                else:
                    y_inner = rim_cy - 0.5
                if y_inner - 0.4 <= y <= y_outer + 0.45:
                    front_rim_mask.add((x, y))

    for (x, y) in front_rim_mask:
        if is_edge(front_rim_mask, x, y, w, h):
            put_px(img, x, y, rim[0])
        else:
            # Rolled 3D tube lighting along front dark rim
            dx = x - rim_cx
            y_top_local = min(ry for (rx_, ry) in front_rim_mask if rx_ == x)
            if y <= y_top_local + 1:
                c = rim[4] if dx < -2.0 else (rim[3] if dx < 5.0 else rim[2])
            else:
                c = rim[2] if dx < -3.0 else rim[1]
            put_px(img, x, y, c)

    # 6. Left and right egg-shaped white aubergines hanging from the low plant
    draw_white_aubergine(img, cx=7, top_y=5, extra_tall=False)
    draw_white_aubergine(img, cx=24, top_y=6, extra_tall=False)

    # Front-top overhanging leaf canopy above the front fruit
    draw_broad_plant_leaf(img, 15.5, 8.8, 5.4, 3.1, 4, fol, bright_boost=1)
    # Touch up top leaf tips slightly overlapping left/right stems so they hang beneath foliage
    draw_broad_plant_leaf(img, 8.2, 3.8, 4.8, 2.5, -14, fol, bright_boost=1)
    draw_broad_plant_leaf(img, 22.8, 4.4, 4.6, 2.5, 15, fol, bright_boost=0)

    # 7. Drop shadow cast by the front aubergine onto the dark rolled rim & ochre pot
    for sx, sy in ((18, 18), (19, 18), (18, 19), (19, 19), (18, 20)):
        if (sx, sy) in front_rim_mask:
            put_px(img, sx, sy, rim[0])
    for sx, sy in ((14, 23), (15, 23), (16, 23), (17, 23), (18, 22), (19, 21), (19, 22)):
        if (sx, sy) in pot_mask and not is_edge(pot_mask, sx, sy, w, h):
            put_px(img, sx, sy, pot[1])

    # 8. Third white aubergine at front-center, overlapping the dark rolled rim
    draw_white_aubergine(img, cx=15, top_y=11, extra_tall=True)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-crooked-neck-squash", (32, 16), make_crooked_neck_squash()),
        ("fa-leek-flower-pair", (32, 48), make_leek_flower_pair()),
        ("fa-white-eggplant-tub", (32, 32), make_white_eggplant_tub()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()