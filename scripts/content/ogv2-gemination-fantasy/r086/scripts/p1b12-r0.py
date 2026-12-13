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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


C = {ramp: [hex_to_rgba(col) for col in cols] for ramp, cols in PALETTE.items()}
ALLOWED_RGBS = {
    (int(col[1:3], 16), int(col[3:5], 16), int(col[5:7], 16))
    for cols in PALETTE.values()
    for col in cols
}


def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hspan(img, y, x0, x1, col):
    for x in range(x0, x1 + 1):
        px(img, x, y, col)


def line_pts(x0, y0, x1, y1):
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


def draw_rhubarb_leaf_skeleton():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    rng = random.Random(101)

    soil_c = C["soil"]
    dw_c = C["darkwood"]
    yel_c = C["yellow"]
    fw_c = C["floorwood"]
    cr_c = C["cream"]

    # 1. Dark 3/4 soil bed underneath and around the curled leaf
    soil_spans = {
        3: (7, 25),
        4: (4, 28),
        5: (3, 29),
        6: (2, 30),
        7: (1, 30),
        8: (1, 30),
        9: (1, 30),
        10: (1, 30),
        11: (2, 30),
        12: (3, 29),
        13: (4, 28),
        14: (6, 25),
        15: (8, 17),
    }
    for y, (x0, x1) in soil_spans.items():
        for x in range(x0, x1 + 1):
            is_border = (
                x == x0
                or x == x1
                or y == 15
                or (y - 1 not in soil_spans or x < soil_spans[y - 1][0] or x > soil_spans[y - 1][1])
                or (y + 1 not in soil_spans or x < soil_spans[y + 1][0] or x > soil_spans[y + 1][1])
            )
            if is_border:
                if y >= 12 or x >= 27:
                    px(img, x, y, dw_c[0])
                elif y <= 6 and x <= 14:
                    px(img, x, y, soil_c[1])
                else:
                    px(img, x, y, soil_c[0])
            else:
                if y >= 13 or x >= 27:
                    px(img, x, y, dw_c[1])
                elif (x + y * 3) % 5 == 0 and x < 18 and y < 12:
                    px(img, x, y, soil_c[1])
                elif rng.random() < 0.18 and x < 10 and y < 10:
                    px(img, x, y, soil_c[2])
                else:
                    px(img, x, y, soil_c[0] if (x + y) % 2 == 0 else dw_c[1])

    # Small soil crumbs on exposed top-left soil edge
    for cx, cy, col in [
        (4, 5, soil_c[2]),
        (5, 5, soil_c[3]),
        (3, 6, soil_c[2]),
        (2, 9, soil_c[1]),
        (3, 10, soil_c[2]),
        (27, 11, soil_c[1]),
        (25, 12, soil_c[1]),
    ]:
        px(img, cx, cy, col)

    # 2. Broad curled ochre leaf silhouette mask
    leaf_spans = {
        1: [(9, 14), (17, 23)],
        2: [(7, 26)],
        3: [(6, 28)],
        4: [(5, 29)],
        5: [(5, 29)],
        6: [(4, 29)],
        7: [(2, 29)],
        8: [(2, 28)],
        9: [(3, 28)],
        10: [(5, 27)],
        11: [(6, 25)],
        12: [(6, 22)],
        13: [(7, 16)],
        14: [(8, 15)],
    }
    leaf_mask = set()
    for y, segs in leaf_spans.items():
        for x0, x1 in segs:
            for x in range(x0, x1 + 1):
                leaf_mask.add((x, y))

    # Contact shadow on soil right below leaf silhouette
    for x, y in list(leaf_mask):
        if (x, y + 1) not in leaf_mask and y + 1 in soil_spans:
            sx0, sx1 = soil_spans[y + 1]
            if sx0 <= x <= sx1:
                px(img, x, y + 1, dw_c[0])
        if (x + 1, y) not in leaf_mask and y in soil_spans:
            sx0, sx1 = soil_spans[y]
            if sx0 <= x + 1 <= sx1:
                px(img, x + 1, y, dw_c[0])

    # Fill leaf lamina with 3/4 curled ochre shading
    for x, y in sorted(leaf_mask):
        is_edge = any(
            (nx, ny) not in leaf_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            if y >= 10 or x >= 26 or x <= 4:
                px(img, x, y, fw_c[0])
            else:
                px(img, x, y, yel_c[0])
        else:
            # Upper curled lip catching top-left light
            if y == 2 and 8 <= x <= 24:
                px(img, x, y, yel_c[4] if x <= 20 else yel_c[3])
            elif y == 3 and (x <= 8 or x >= 25):
                px(img, x, y, yel_c[3])
            # Right curled-up leaf tip (3/4 front face)
            elif x >= 26:
                px(img, x, y, yel_c[3] if x == 26 and y <= 6 else (fw_c[3] if y <= 7 else fw_c[2]))
            # Petiole stub on left
            elif x <= 5 and 7 <= y <= 8:
                px(img, x, y, yel_c[3] if y == 7 else fw_c[3])
            # General top-left to bottom-right ochre lamina
            else:
                val = x + y * 1.4
                if val < 15:
                    px(img, x, y, yel_c[3])
                elif val < 24:
                    px(img, x, y, yel_c[2] if (x + y) % 3 != 0 else fw_c[4])
                else:
                    px(img, x, y, fw_c[3] if (x + y) % 2 == 0 else yel_c[1])

    # Extra curled rim highlight along top-left
    for x in [10, 11, 12, 13, 18, 19, 20]:
        px(img, x, 2, yel_c[4])
    px(img, 11, 2, yel_c[5])
    px(img, 27, 4, yel_c[4])
    px(img, 27, 5, yel_c[3])

    # 3. Three large gaps between the stout forked ribs exposing dark soil beneath
    gap1 = {(10, 3), (11, 3), (12, 3), (9, 4), (10, 4), (11, 4), (12, 4), (13, 4), (9, 5), (10, 5), (11, 5), (12, 5), (13, 5)}
    gap2 = {(18, 3), (19, 3), (20, 3), (21, 3), (17, 4), (18, 4), (19, 4), (20, 4), (21, 4), (22, 4), (17, 5), (18, 5), (19, 5), (20, 5), (21, 5)}
    gap3 = {(18, 8), (19, 8), (20, 8), (21, 8), (22, 8), (23, 8), (18, 9), (19, 9), (20, 9), (21, 9), (22, 9), (23, 9), (24, 9), (19, 10), (20, 10), (21, 10), (22, 10), (23, 10)}
    all_gaps = gap1 | gap2 | gap3

    # Dark leaf-skeleton outline border around each gap
    for gx, gy in all_gaps:
        for nx, ny in ((gx - 1, gy), (gx + 1, gy), (gx, gy - 1), (gx, gy + 1)):
            if (nx, ny) in leaf_mask and (nx, ny) not in all_gaps:
                px(img, nx, ny, yel_c[0] if ny <= 6 else fw_c[0])

    # Fill gaps with dark soil and top-edge cast shadow
    for gx, gy in all_gaps:
        if (gx, gy - 1) not in all_gaps:
            px(img, gx, gy, dw_c[0])
        elif (gx + gy) % 4 == 0:
            px(img, gx, gy, soil_c[1])
        else:
            px(img, gx, gy, soil_c[0] if (gx + gy) % 2 == 0 else dw_c[1])

    # 4. Stout forked ribs bridging and separating the three gaps
    # Central stout midrib + end fork
    for x in range(3, 12):
        px(img, x, 7, cr_c[4] if x >= 6 else yel_c[4])
        if x >= 5:
            px(img, x, 8, yel_c[2])
    for x in range(12, 18):
        px(img, x, 6, cr_c[4] if x <= 15 else yel_c[4])
        px(img, x, 7, yel_c[2])
    for x in range(18, 25):
        px(img, x, 6, yel_c[4] if x <= 22 else yel_c[3])
    # Midrib terminal fork
    for rx, ry in [(25, 5), (26, 4), (25, 7), (26, 8)]:
        px(img, rx, ry, yel_c[3])

    # Stout Forked Rib A (left of Gap 1)
    for rx, ry, col in [
        (7, 6, yel_c[4]),
        (8, 5, yel_c[4]),
        (8, 4, yel_c[4]),
        (7, 3, yel_c[3]),
        (9, 3, yel_c[4]),
        (10, 2, yel_c[3]),
    ]:
        px(img, rx, ry, col)

    # Stout Forked Rib B (between Gap 1 and Gap 2)
    for rx, ry, col in [
        (14, 6, cr_c[4]),
        (15, 6, yel_c[3]),
        (14, 5, yel_c[4]),
        (15, 5, yel_c[3]),
        (15, 4, yel_c[4]),
        (14, 3, yel_c[4]),
        (13, 2, yel_c[3]),
        (16, 3, yel_c[4]),
        (17, 2, yel_c[3]),
    ]:
        px(img, rx, ry, col)

    # Stout Forked Rib C (right of Gap 2)
    for rx, ry, col in [
        (22, 5, yel_c[4]),
        (23, 4, yel_c[4]),
        (22, 3, yel_c[3]),
        (24, 4, yel_c[3]),
        (25, 3, yel_c[3]),
    ]:
        px(img, rx, ry, col)

    # Stout Forked Rib D (bounding left/bottom of Gap 3)
    for rx, ry, col in [
        (16, 8, yel_c[3]),
        (16, 9, yel_c[3]),
        (17, 9, yel_c[2]),
        (17, 10, yel_c[3]),
        (17, 11, yel_c[2]),
        (18, 11, yel_c[3]),
        (19, 11, yel_c[3]),
        (20, 11, yel_c[2]),
        (21, 11, yel_c[2]),
    ]:
        px(img, rx, ry, col)

    # 5. One intact lobe folded toward the viewer (front-left/center: x=6..16, y=8..14)
    # Bright convex fold crest at y=8..9 turning forward
    for x in range(8, 15):
        px(img, x, 8, yel_c[5] if 9 <= x <= 12 else yel_c[4])
    for x in range(7, 16):
        px(img, x, 9, yel_c[4] if 8 <= x <= 13 else yel_c[3])

    # Overturned front flap showing depth and warm shaded underside (y=10..13)
    for x in range(7, 16):
        px(img, x, 10, fw_c[5] if 8 <= x <= 12 else fw_c[4])
    for x in range(7, 16):
        px(img, x, 11, fw_c[4] if 8 <= x <= 11 else fw_c[3])
    for x in range(7, 16):
        px(img, x, 12, fw_c[3] if 8 <= x <= 11 else fw_c[2])
    for x in range(8, 15):
        px(img, x, 13, fw_c[1])

    # Intact forked vein arching over the folded lobe
    for vx, vy, col in [
        (10, 8, cr_c[5]),
        (11, 9, cr_c[4]),
        (11, 10, yel_c[4]),
        (10, 11, fw_c[5]),
        (12, 11, fw_c[5]),
        (9, 12, fw_c[4]),
    ]:
        px(img, vx, vy, col)

    # Crisp dark ochre outline around the folded lobe front & side rim + contact shadow
    for ox, oy in [
        (6, 9),
        (6, 10),
        (6, 11),
        (6, 12),
        (7, 13),
        (16, 10),
        (16, 11),
        (16, 12),
        (15, 13),
    ]:
        px(img, ox, oy, fw_c[0])
    for x in range(8, 15):
        px(img, x, 14, fw_c[0])
        px(img, x, 15, dw_c[0])
    px(img, 7, 14, dw_c[0])
    px(img, 15, 14, dw_c[0])

    return img


def build_poly_mask(w, h, polygons):
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    for poly in polygons:
        d.polygon(poly, fill=255)
    pts = set()
    for y in range(h):
        for x in range(w):
            if m.getpixel((x, y)) > 127:
                pts.add((x, y))
    return pts


def draw_sycamore_sapling():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    fol = C["foliage"]
    mos = C["moss"]
    mid = C["midori"]
    crm = C["cream"]
    wod = C["wood"]
    ced = C["cedar"]
    stn = C["stone"]
    sol = C["soil"]
    dw = C["darkwood"]

    # 1. Ground contact shadow and root base (3/4 ellipse at bottom center)
    shadow_spans = {
        28: (11, 20),
        29: (9, 22),
        30: (11, 20),
    }
    for y, (x0, x1) in shadow_spans.items():
        for x in range(x0, x1 + 1):
            if y == 29 and 12 <= x <= 19:
                px(img, x, y, dw[0])
            elif y == 30 and 13 <= x <= 18:
                px(img, x, y, dw[0])
            else:
                px(img, x, y, sol[0])
    px(img, 11, 28, sol[1])
    px(img, 12, 28, sol[2])
    px(img, 19, 28, sol[1])

    # 2. Left oversized lobed sycamore leaf (green upper surface, spread like butterfly wing)
    left_polys = [
        [(12, 11), (7, 9), (5, 12), (5, 18), (8, 20), (12, 19), (13, 14)],
        [(12, 11), (10, 5), (8, 3), (6, 6), (7, 10)],
        [(8, 10), (5, 6), (1, 6), (1, 8), (3, 11), (6, 12)],
        [(6, 12), (2, 13), (1, 15), (2, 17), (6, 17)],
        [(6, 16), (3, 19), (2, 23), (5, 23), (8, 19)],
        [(8, 18), (8, 23), (10, 25), (12, 23), (12, 18)],
    ]
    left_mask = build_poly_mask(32, 32, left_polys)
    left_outline = {
        (x, y)
        for (x, y) in left_mask
        if any((nx, ny) not in left_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
    }

    for x, y in left_mask:
        if (x, y) in left_outline:
            px(img, x, y, fol[0])
        else:
            # 3/4 drooping front thickness along lower lobes
            if y >= 17 and ((x, y + 1) in left_outline or (x, y + 2) not in left_mask):
                px(img, x, y, fol[1] if (x, y + 1) in left_outline else fol[2])
            else:
                # Top-left lit broad upper leaf plane
                d_light = x * 0.9 + y * 0.85
                dist_hub = math.hypot(x - 11, y - 14)
                if dist_hub < 2.3:
                    px(img, x, y, fol[2])
                elif d_light < 13.5:
                    px(img, x, y, fol[6] if (x + y) % 3 == 0 else fol[5])
                elif d_light < 19.5:
                    px(img, x, y, fol[5] if y <= 13 else fol[4])
                elif d_light < 25.0:
                    px(img, x, y, fol[4] if x <= 7 else fol[3])
                else:
                    px(img, x, y, fol[2])

    # Crisp lobe-dome highlights on top-left green blade
    for hx, hy in [(8, 5), (8, 6), (3, 7), (4, 7), (4, 8), (3, 14), (4, 14)]:
        if (hx, hy) in left_mask and (hx, hy) not in left_outline:
            px(img, hx, hy, fol[6])

    # Radiating palmate veins on green upper surface
    left_vein_targets = [(8, 5), (2, 7), (2, 15), (3, 22), (10, 23)]
    for tx, ty in left_vein_targets:
        pts = line_pts(11, 14, tx, ty)
        for vx, vy in pts[1:]:
            if (vx, vy) in left_mask and (vx, vy) not in left_outline:
                vcol = mos[5] if (vx + vy < 19) else fol[5]
                px(img, vx, vy, vcol)
                if (vx, vy + 1) in left_mask and (vx, vy + 1) not in left_outline and vy < 21:
                    px(img, vx, vy + 1, fol[2] if vx > 7 else fol[3])

    # 3. Right oversized lobed sycamore leaf (pale folded underside + curled green top lip)
    right_polys = [
        [(19, 11), (24, 9), (26, 12), (26, 18), (23, 20), (19, 19), (18, 14)],
        [(19, 11), (21, 5), (23, 3), (26, 6), (25, 10)],
        [(23, 10), (26, 6), (30, 6), (30, 9), (28, 11), (25, 12)],
        [(25, 12), (29, 13), (30, 15), (29, 17), (25, 17)],
        [(25, 16), (28, 19), (29, 23), (26, 23), (23, 19)],
        [(23, 18), (23, 23), (21, 25), (19, 22), (19, 18)],
    ]
    right_mask = build_poly_mask(32, 32, right_polys)
    right_outline = {
        (x, y)
        for (x, y) in right_mask
        if any((nx, ny) not in right_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
    }

    # Define curled-over green upper rim at top of right leaf to sell the 3D folded underside
    def is_curled_green_lip(x, y):
        return (y <= 5 and 20 <= x <= 26) or (y <= 7 and 26 <= x <= 30)

    def is_curl_crease(x, y):
        return (y == 6 and 20 <= x <= 25) or (y == 8 and 26 <= x <= 29)

    for x, y in right_mask:
        if (x, y) in right_outline:
            px(img, x, y, fol[0] if is_curled_green_lip(x, y) else mid[0])
        elif is_curled_green_lip(x, y):
            px(img, x, y, fol[5] if x <= 25 else fol[4])
        elif is_curl_crease(x, y):
            px(img, x, y, mid[1])
        else:
            # Diagonal fold axis from petiole hub (20, 14) out to (29, 17)
            fold_y = 14.0 + 0.35 * (x - 20)
            # 3/4 bottom/right thickness shading
            if (y >= 17 and (x, y + 1) in right_outline) or (x >= 28 and (x + 1, y) in right_outline):
                px(img, x, y, mid[2])
            elif is_curl_crease(x, y - 1):
                # Soft cast shadow immediately below the curled-over green top lip
                px(img, x, y, mid[5])
            elif abs(y - fold_y) <= 0.6:
                # Bright folded underside crease catching top-left light
                px(img, x, y, crm[5] if x <= 26 else mid[7])
            elif y < fold_y:
                # Upper-left cupped pale underside plane
                px(img, x, y, mid[7] if (x + y) % 4 != 0 else mid[6])
            else:
                # Lower-right folded-away pale underside plane
                depth = (y - fold_y) + (x - 20) * 0.25
                if depth < 4.5:
                    px(img, x, y, mid[5])
                elif depth < 7.5:
                    px(img, x, y, mid[4])
                else:
                    px(img, x, y, mid[3])

    # Prominent raised pale ribs on the folded underside
    right_vein_targets = [(23, 7), (28, 9), (29, 15), (27, 22), (21, 23)]
    for tx, ty in right_vein_targets:
        pts = line_pts(20, 14, tx, ty)
        for vx, vy in pts[1:]:
            if (
                (vx, vy) in right_mask
                and (vx, vy) not in right_outline
                and not is_curled_green_lip(vx, vy)
                and not is_curl_crease(vx, vy)
            ):
                px(img, vx, vy, crm[4] if vy >= 14 else crm[5])
                if (
                    (vx, vy + 1) in right_mask
                    and (vx, vy + 1) not in right_outline
                    and not is_curl_crease(vx, vy + 1)
                ):
                    px(img, vx, vy + 1, mid[4] if vy < 17 else mid[3])

    # 4. Short mottled sycamore stem in center (x=13..17, y=14..29) + petioles & terminal bud
    # Petioles branching sideways to both leaves
    for lx, ly, col in [
        (11, 14, mos[4]),
        (12, 14, mos[4]),
        (13, 14, mos[3]),
        (12, 15, fol[0]),
        (13, 15, fol[0]),
        (12, 13, fol[0]),
    ]:
        px(img, lx, ly, col)
    for rx, ry, col in [
        (18, 14, mos[3]),
        (19, 14, mos[4]),
        (20, 14, crm[4]),
        (18, 15, mid[0]),
        (19, 15, mid[0]),
        (19, 13, mid[0]),
    ]:
        px(img, rx, ry, col)

    # Terminal apical bud at top of short stem (y=10..13)
    bud_pixels = [
        (15, 10, wod[0]),
        (16, 10, wod[0]),
        (14, 11, wod[0]),
        (15, 11, ced[5]),
        (16, 11, ced[3]),
        (17, 11, wod[0]),
        (14, 12, wod[0]),
        (15, 12, ced[4]),
        (16, 12, ced[2]),
        (17, 12, wod[0]),
        (14, 13, wod[0]),
        (15, 13, ced[3]),
        (16, 13, wod[2]),
        (17, 13, wod[0]),
    ]
    for bx, by, bcol in bud_pixels:
        px(img, bx, by, bcol)

    # Mottled sycamore bark map (3 interior columns x=14,15,16 from y=14..28)
    mottle_rows = [
        (crm[3], ced[4], wod[2]),
        (crm[4], crm[3], stn[2]),
        (ced[4], mos[2], wod[2]),
        (wod[4], crm[4], stn[3]),
        (crm[4], stn[5], ced[2]),
        (mos[2], ced[4], wod[2]),
        (crm[3], crm[4], stn[2]),
        (ced[5], wod[3], wod[2]),
        (stn[5], crm[3], ced[2]),
        (wod[4], mos[2], wod[1]),
        (crm[4], ced[4], stn[2]),
        (crm[3], stn[4], wod[2]),
        (ced[4], wod[3], wod[1]),
        (wod[3], ced[3], wod[1]),
        (wod[2], wod[2], wod[1]),
    ]
    for idx, y in enumerate(range(14, 29)):
        px(img, 13, y, wod[0])
        px(img, 14, y, mottle_rows[idx][0])
        px(img, 15, y, mottle_rows[idx][1])
        px(img, 16, y, mottle_rows[idx][2])
        px(img, 17, y, wod[0])

    # Root flare collar at y=27..29
    px(img, 12, 28, wod[0])
    px(img, 13, 28, ced[3])
    px(img, 17, 28, wod[1])
    px(img, 18, 28, wod[0])
    for x in range(13, 18):
        px(img, x, 29, wod[0])

    return img


def draw_arched_blade(img, p0, p1, p2, r_base, cols):
    # cols = (outline, shadow, mid, lit, spec)
    w, h = img.size
    mask = set()
    steps = 64
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        fx = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        fy = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        rad = r_base * (1.0 - 0.68 * (t ** 1.4))
        ir = int(math.ceil(rad)) + 1
        cx, cy = int(round(fx)), int(round(fy))
        for dy in range(-ir, ir + 1):
            for dx in range(-ir, ir + 1):
                nx, ny = cx + dx, cy + dy
                if 0 <= nx < w and 0 <= ny < h:
                    if math.hypot(nx - fx, ny - fy) <= rad:
                        mask.add((nx, ny))

    outline = {
        (x, y)
        for (x, y) in mask
        if any((nx, ny) not in mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
    }
    interior = mask - outline

    for x, y in outline:
        px(img, x, y, cols[0])

    for x, y in interior:
        top_edge = (x, y - 1) in outline
        bot_edge = (x, y + 1) in outline
        if top_edge and not bot_edge:
            px(img, x, y, cols[4] if (cols[4] is not None and x <= 14 and (x + y) % 4 == 0) else cols[3])
        elif bot_edge and not top_edge:
            px(img, x, y, cols[1])
        else:
            px(img, x, y, cols[2])


def draw_poker_flower_spike(img, cx, y_top):
    red_c = C["red"]
    map_c = C["maple"]
    org_c = C["orange"]
    yel_c = C["yellow"]

    # Blunt red tip (dy = 0..6, 7px wide rounded 3/4 dome with bud bumps)
    # dy = 0: top rounded rim outline
    hspan(img, y_top + 0, cx - 2, cx + 2, red_c[0])

    # dy = 1..2: visible 3/4 top dome plane of packed red flower buds
    dome_rows = [
        (1, [red_c[0], red_c[4], red_c[5], red_c[4], red_c[3], red_c[2], red_c[0]]),
        (2, [red_c[0], red_c[4], red_c[5], red_c[3], red_c[2], red_c[1], red_c[0]]),
    ]
    for dy, row_cols in dome_rows:
        for i, col in enumerate(row_cols):
            px(img, cx - 3 + i, y_top + dy, col)

    # dy = 3..5: cylindrical packed red bud cluster with subtle lateral bud bumps
    body_rows = [
        (3, -3, [red_c[0], red_c[3], red_c[4], red_c[2], red_c[3], red_c[1], red_c[0]]),
        (4, -4, [red_c[0], red_c[4], red_c[5], red_c[3], map_c[2], red_c[2], red_c[1], red_c[0]]),
        (5, -3, [red_c[0], red_c[3], red_c[4], red_c[3], red_c[2], red_c[1], red_c[1], red_c[0]]),
    ]
    for dy, x_off, row_cols in body_rows:
        for i, col in enumerate(row_cols):
            px(img, cx + x_off + i, y_top + dy, col)

    # dy = 6: transition collar widening into scarlet-orange opening buds (9px wide: cx-4..cx+4)
    trans_row = [red_c[0], red_c[4], org_c[4], red_c[3], org_c[3], red_c[2], org_c[1], red_c[1], red_c[0]]
    for i, col in enumerate(trans_row):
        px(img, cx - 4 + i, y_top + 6, col)

    # Widening skirt of hanging tubular orange florets (dy = 7..12, flaring to 11px wide: cx-5..cx+5)
    skirt_rows = [
        (7, -4, [org_c[0], org_c[4], org_c[5], org_c[3], org_c[4], org_c[2], org_c[3], org_c[1], org_c[0]]),
        (8, -5, [org_c[0], org_c[4], org_c[5], org_c[2], org_c[4], org_c[3], org_c[1], org_c[3], org_c[1], org_c[0]]),
        (9, -5, [org_c[0], org_c[5], org_c[4], org_c[2], org_c[5], org_c[3], org_c[1], org_c[3], org_c[2], org_c[1], org_c[0]]),
        (10, -5, [org_c[0], org_c[4], org_c[4], org_c[2], org_c[4], org_c[3], org_c[1], org_c[3], org_c[2], org_c[1], org_c[0]]),
        (11, -5, [org_c[0], org_c[4], org_c[5], org_c[2], org_c[4], org_c[4], org_c[1], org_c[2], org_c[2], org_c[1], org_c[0]]),
        (12, -5, [org_c[0], org_c[5], yel_c[4], org_c[1], org_c[5], yel_c[4], org_c[1], org_c[3], org_c[2], org_c[1], org_c[0]]),
    ]
    for dy, x_off, row_cols in skirt_rows:
        for i, col in enumerate(row_cols):
            px(img, cx + x_off + i, y_top + dy, col)

    # dy = 13..14: scalloped hanging bell fringe & golden stamen tips at bottom of skirt
    fringe_13 = [
        (cx - 5, org_c[0]),
        (cx - 4, yel_c[4]),
        (cx - 3, org_c[0]),
        (cx - 2, org_c[0]),
        (cx - 1, org_c[5]),
        (cx + 0, yel_c[4]),
        (cx + 1, org_c[0]),
        (cx + 2, org_c[3]),
        (cx + 3, org_c[2]),
        (cx + 4, org_c[0]),
    ]
    for fx, col in fringe_13:
        px(img, fx, y_top + 13, col)

    fringe_14 = [
        (cx - 4, org_c[0]),
        (cx - 1, org_c[0]),
        (cx + 0, org_c[0]),
        (cx + 2, org_c[0]),
        (cx + 3, org_c[0]),
    ]
    for fx, col in fringe_14:
        px(img, fx, y_top + 14, col)


def draw_red_hot_poker():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    grn = C["green"]
    fol = C["foliage"]
    mos = C["moss"]
    dw = C["darkwood"]
    sol = C["soil"]

    # 1. Ground contact shadow under the basal blade rosette
    shadow_rows = {
        28: (8, 23),
        29: (5, 26),
        30: (6, 25),
    }
    for y, (x0, x1) in shadow_rows.items():
        for x in range(x0, x1 + 1):
            if y >= 29 and 9 <= x <= 22:
                px(img, x, y, dw[0])
            else:
                px(img, x, y, fol[0] if (x + y) % 2 == 0 else sol[0])

    # 2. Back-layer deep green blades fanning upward behind the two stalks
    back_cols = (fol[0], fol[1], grn[1], grn[2], None)
    back_blades = [
        ((14, 27), (7, 15), (1, 18), 1.45),
        ((15, 26), (10, 15), (4, 14), 1.35),
        ((16, 26), (16, 18), (15, 13), 1.35),
        ((17, 26), (22, 16), (28, 15), 1.35),
        ((18, 27), (25, 16), (30, 19), 1.45),
    ]
    for p0, p1, p2, rb in back_blades:
        draw_arched_blade(img, p0, p1, p2, rb, back_cols)

    # 3. Two stout flower stalks (scapes) rising from the blade crown
    # Left taller stalk (cx = 11, x = 10..13, y = 14..27)
    for y in range(14, 28):
        px(img, 10, y, fol[0])
        if y <= 16:
            px(img, 11, y, mos[1])
            px(img, 12, y, mos[0])
        else:
            px(img, 11, y, mos[4] if y <= 22 else mos[3])
            px(img, 12, y, mos[2] if y <= 23 else mos[1])
        px(img, 13, y, fol[0])

    # Right shorter stalk (cx = 22, x = 20..23, y = 19..28)
    for y in range(19, 28):
        px(img, 20, y, fol[0])
        if y <= 21:
            px(img, 21, y, mos[1])
            px(img, 22, y, mos[0])
        else:
            px(img, 21, y, mos[4] if y <= 24 else mos[3])
            px(img, 22, y, mos[2] if y <= 25 else mos[1])
        px(img, 23, y, fol[0])

    # 4. Two thick flower spikes at unequal heights (left y=1..15, right y=6..20)
    draw_poker_flower_spike(img, cx=11, y_top=1)
    draw_poker_flower_spike(img, cx=22, y_top=6)

    # 5. Mid & front-layer deep green blades fanning forward in 3/4 perspective
    mid_left_cols = (grn[0], grn[1], grn[2], grn[3], grn[4])
    mid_right_cols = (grn[0], fol[1], grn[1], grn[2], None)
    front_cols = (fol[0], grn[1], grn[2], grn[3], None)

    front_blades = [
        ((14, 28), (6, 20), (1, 24), 1.55, mid_left_cols),
        ((18, 28), (25, 21), (30, 25), 1.55, mid_right_cols),
        ((14, 28), (8, 24), (3, 28), 1.5, front_cols),
        ((18, 28), (24, 24), (29, 28), 1.5, mid_right_cols),
        ((15, 28), (10, 26), (7, 30), 1.45, front_cols),
        ((17, 28), (21, 26), (25, 30), 1.45, mid_right_cols),
        ((16, 27), (16, 25), (15, 30), 1.7, front_cols),
    ]
    for p0, p1, p2, rb, bcols in front_blades:
        draw_arched_blade(img, p0, p1, p2, rb, bcols)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGBS:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) RGB #{r:02x}{g:02x}{b:02x} not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wild-rhubarb-leaf-skeleton", (32, 16), draw_rhubarb_leaf_skeleton()),
        ("fa-butterfly-wing-sycamore-sapling", (32, 32), draw_sycamore_sapling()),
        ("fa-wild-red-hot-poker", (32, 32), draw_red_hot_poker()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()