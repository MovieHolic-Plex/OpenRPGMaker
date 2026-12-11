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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


ALLOWED_RGB = {hex_to_rgb(code) for ramp in PALETTE.values() for code in ramp}


def c(ramp, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def mask_from_spans(spans):
    pts = set()
    for y, segs in spans.items():
        for x1, x2 in segs:
            for x in range(x1, x2 + 1):
                pts.add((x, y))
    return pts


def is_border(pts, x, y):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if (x + dx, y + dy) not in pts:
            return True
    return False


def draw_cherry_pair_floor_lamp():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow under the flat leaf base
    hline(img, 6, 25, 28, c("pavement", 0))
    hline(img, 4, 27, 29, c("pavement", 0))
    hline(img, 7, 24, 29, c("ink", 0))
    hline(img, 7, 23, 30, c("pavement", 0))
    hline(img, 10, 20, 30, c("ink", 0))

    # 2. Flat leaf base in 3/4 perspective (broad heart-ovate pad with right-pointing tip)
    leaf_top_spans = {
        19: [(8, 20)],
        20: [(5, 23)],
        21: [(3, 25)],
        22: [(2, 27)],
        23: [(4, 28)],  # cleft notch on left edge
        24: [(2, 29)],  # pointed leaf tip at x=29
        25: [(3, 28)],
        26: [(4, 26)],
        27: [(6, 23)],
        28: [(9, 19)],
    }
    leaf_pts = mask_from_spans(leaf_top_spans)

    # 1px front thickness rim beneath the leaf's front edge
    for x, y in list(leaf_pts):
        if (x, y + 1) not in leaf_pts:
            put(img, x, y + 1, c("foliage", 0))
            if y >= 25 and (x, y) in leaf_pts:
                put(img, x, y, c("foliage", 1))

    # Shade top surface of leaf base
    for x, y in sorted(leaf_pts):
        if is_border(leaf_pts, x, y):
            if y >= 26 or x >= 27:
                put(img, x, y, c("foliage", 0))
            else:
                put(img, x, y, c("foliage", 1) if x > 22 else c("foliage", 0))
        else:
            # Top-left lit leaf blade, darker toward bottom-right
            lit = (24 - x) * 0.55 + (25 - y) * 1.1
            if lit > 11:
                col = c("foliage", 5)
            elif lit > 6:
                col = c("foliage", 4)
            elif lit > 1:
                col = c("foliage", 3)
            else:
                col = c("foliage", 2)
            put(img, x, y, col)

    # Leaf midrib, lateral veins, and warm cast shadow/bounce under the two lamps
    draw.line([(4, 23), (15, 24), (27, 24)], fill=c("foliage", 5))
    put(img, 28, 24, c("foliage", 4))
    draw.line([(8, 21), (11, 23)], fill=c("foliage", 5))
    draw.line([(16, 26), (20, 24)], fill=c("foliage", 4))
    draw.line([(21, 26), (24, 24)], fill=c("foliage", 4))

    # Cast shadow directly beneath cherry globes + rosy-warm bounce rim on leaf
    for y in range(21, 27):
        for x in range(6, 25):
            if (x, y) in leaf_pts and not is_border(leaf_pts, x, y):
                d_left = math.hypot(x - 10.0, (y - 22.5) * 1.35)
                d_right = math.hypot(x - 20.5, (y - 23.5) * 1.35)
                if d_left < 5.6 or d_right < 5.6:
                    put(img, x, y, c("foliage", 1))
                elif d_left < 6.7 or d_right < 6.7:
                    put(img, x, y, c("moss", 4))

    # Helper to render a plump rosy glowing cherry lamp in 3/4 top-down view
    def draw_cherry_globe(cx, cy):
        spans = {
            cy - 6: [(cx - 4, cx - 2), (cx + 1, cx + 3)],
            cy - 5: [(cx - 5, cx + 4)],
            cy - 4: [(cx - 6, cx + 5)],
            cy - 3: [(cx - 7, cx + 6)],
            cy - 2: [(cx - 7, cx + 6)],
            cy - 1: [(cx - 7, cx + 6)],
            cy + 0: [(cx - 7, cx + 6)],
            cy + 1: [(cx - 7, cx + 6)],
            cy + 2: [(cx - 6, cx + 5)],
            cy + 3: [(cx - 6, cx + 5)],
            cy + 4: [(cx - 5, cx + 4)],
            cy + 5: [(cx - 4, cx + 3)],
            cy + 6: [(cx - 2, cx + 1)],
        }
        pts = mask_from_spans(spans)
        for x, y in sorted(pts):
            if is_border(pts, x, y):
                if (x - cx) + (y - cy) > 2:
                    put(img, x, y, c("maple", 0))
                else:
                    put(img, x, y, c("pink", 0))
                continue

            # 3/4 Top plane (~35% height) vs luminous rosy front face
            is_top_plane = y <= cy - 2
            # Distance from internal warm lamp filament/glow core (shifted slightly top-left)
            gx = cx - 1.2
            gy = cy - 0.3
            dist_glow = math.hypot((x - gx) * 0.92, (y - gy) * 1.05)

            if is_top_plane:
                # Top plane shoulders catch top-left light; stem dimple sits in center
                dimple_d = math.hypot((x - (cx - 0.5)) * 0.85, (y - (cy - 3.5)) * 1.4)
                if dimple_d < 2.2:
                    col = c("pink", 1) if y == cy - 3 else c("pink", 2)
                elif x <= cx + 1:
                    col = c("pink", 5) if x <= cx - 2 else c("pink", 4)
                else:
                    col = c("pink", 3)
            else:
                # Warm rosy glowing lamp body
                if dist_glow < 1.9:
                    col = c("cream", 6)
                elif dist_glow < 3.1:
                    col = c("aka", 7)
                elif dist_glow < 4.3:
                    col = c("pink", 5)
                elif dist_glow < 5.4:
                    col = c("pink", 4)
                elif dist_glow < 6.4:
                    col = c("pink", 3)
                else:
                    col = c("pink", 2) if (x - cx) + (y - cy) < 6 else c("pink", 1)
            put(img, x, y, col)

        # Crisp top-left glass/berry specular gleam + dimple rim accent
        put(img, cx - 4, cy - 3, c("white", 6))
        put(img, cx - 4, cy - 2, c("pink", 5))
        put(img, cx - 3, cy - 4, c("pink", 5))
        # Subtle lower-right berry contour shading
        put(img, cx + 4, cy + 3, c("maple", 2))
        put(img, cx + 3, cy + 4, c("maple", 2))

    # 3. Draw back-left cherry lamp first, then slightly overlapping front-right cherry lamp
    draw_cherry_globe(10, 18)
    draw_cherry_globe(21, 19)

    # 4. Thick green stems rising from each cherry's top dimple and meeting overhead in a carrying loop
    # Left thick stem (4px wide, rising from dimple around (9..10, 14) up to (11..14, 7))
    left_stem_rows = [
        (14, 8),
        (13, 8),
        (12, 8),
        (11, 8),
        (10, 9),
        (9, 9),
        (8, 10),
    ]
    for y, x0 in left_stem_rows:
        put(img, x0, y, c("foliage", 0))
        put(img, x0 + 1, y, c("foliage", 5))
        put(img, x0 + 2, y, c("foliage", 3))
        put(img, x0 + 3, y, c("foliage", 0))
    # Nested stem base cap inside left dimple
    hline(img, 9, 10, 15, c("foliage", 0))

    # Right thick stem (4px wide, rising from dimple around (20..21, 15) up to (16..19, 7))
    right_stem_rows = [
        (15, 19),
        (14, 19),
        (13, 19),
        (12, 19),
        (11, 19),
        (10, 18),
        (9, 18),
        (8, 17),
    ]
    for y, x0 in right_stem_rows:
        put(img, x0, y, c("foliage", 0))
        put(img, x0 + 1, y, c("foliage", 4))
        put(img, x0 + 2, y, c("foliage", 2))
        put(img, x0 + 3, y, c("foliage", 0))
    hline(img, 20, 21, 16, c("foliage", 0))

    # Stem junction & overhead carrying loop (y=0..7, clear central loop hole at x=13..17, y=3..4)
    # y=7: fork merging the two stems
    row7 = [
        (10, 0), (11, 5), (12, 4), (13, 3),
        (14, 0), (15, 0), (16, 0),
        (17, 4), (18, 3), (19, 2), (20, 0),
    ]
    for x, idx in row7:
        put(img, x, 7, c("foliage", idx))

    # y=6: thick fused stem collar at base of carrying loop
    row6 = [(11, 0), (12, 5), (13, 5), (14, 4), (15, 3), (16, 4), (17, 3), (18, 2), (19, 0)]
    for x, idx in row6:
        put(img, x, 6, c("foliage", idx))

    # y=5: lower curve of loop + inner hole floor outline at x=14..16
    row5 = [(11, 0), (12, 5), (13, 4), (14, 0), (15, 0), (16, 0), (17, 4), (18, 2), (19, 0)]
    for x, idx in row5:
        put(img, x, 5, c("foliage", idx))

    # y=3..4: left and right loop walls framing open carrying hole (x=13..17 transparent)
    for y in (3, 4):
        put(img, 10, y, c("foliage", 0))
        put(img, 11, y, c("foliage", 6 if y == 3 else 5))
        put(img, 12, y, c("foliage", 0))

        put(img, 18, y, c("foliage", 0))
        put(img, 19, y, c("foliage", 4 if y == 3 else 3))
        put(img, 20, y, c("foliage", 0))

    # y=2: upper arch + inner hole ceiling outline at x=13..17
    row2 = [
        (10, 0), (11, 6), (12, 5),
        (13, 0), (14, 0), (15, 0), (16, 0), (17, 0),
        (18, 4), (19, 3), (20, 0),
    ]
    for x, idx in row2:
        put(img, x, 2, c("foliage", idx))

    # y=1: sunlit top bar of carrying loop
    row1 = [(11, 0), (12, 6), (13, 6), (14, 6), (15, 5), (16, 5), (17, 4), (18, 3), (19, 0)]
    for x, idx in row1:
        put(img, x, 1, c("foliage", idx))

    # y=0: top outer outline of carrying loop
    hline(img, 12, 18, 0, c("foliage", 0))

    return img


def draw_maple_leaf_clothes_iron():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow following the serrated maple-leaf soleplate
    hline(img, 3, 28, 14, c("pavement", 0))
    hline(img, 6, 11, 15, c("ink", 0))
    hline(img, 14, 21, 15, c("ink", 0))
    hline(img, 23, 27, 15, c("pavement", 0))
    put(img, 12, 15, c("pavement", 0))
    put(img, 22, 15, c("pavement", 0))

    # 2. Pointed maple-leaf copper soleplate (3/4 flat perspective with 5 pointed lobes + stem tab)
    sole_top_spans = {
        6: [(6, 8)],                        # far-left upper maple lobe tip peeking out
        7: [(5, 10), (25, 27)],             # far-left & far-right upper maple lobes
        8: [(4, 28)],
        9: [(2, 30)],                       # rear petiole stem tab at x=29..30
        10: [(1, 30)],                      # sharp front terminal maple point at (1, 10)
        11: [(2, 28)],
        12: [(4, 11), (14, 21), (23, 27)],  # deep V-notches at x=12..13 and x=22
        13: [(6, 10), (15, 20), (24, 26)],  # serrated palmate front lobes jutting toward viewer
    }
    sole_pts = mask_from_spans(sole_top_spans)

    # 1px vertical metallic soleplate thickness along the lower/front perimeter
    for x, y in sorted(sole_pts):
        if (x, y + 1) not in sole_pts:
            put(img, x, y + 1, c("orange", 0))
            if y >= 11:
                put(img, x, y, c("floorwood", 2))

    # Shade top lip of the pointed maple-leaf sole in gleaming copper
    for x, y in sorted(sole_pts):
        if is_border(sole_pts, x, y):
            if y <= 9 and x <= 10:
                put(img, x, y, c("orange", 0))
            else:
                put(img, x, y, c("floorwood", 0))
        else:
            if x <= 8:
                put(img, x, y, c("yellow", 4) if y <= 10 else c("orange", 5))
            elif x <= 18:
                put(img, x, y, c("orange", 5) if y <= 11 else c("orange", 4))
            else:
                put(img, x, y, c("orange", 3) if x <= 25 else c("orange", 2))

    # Highlight sharp maple-leaf lobe tips so every point reads crisply at 1x
    put(img, 2, 10, c("yellow", 5))
    put(img, 3, 10, c("orange", 5))
    put(img, 7, 7, c("orange", 5))
    put(img, 7, 13, c("orange", 4))
    put(img, 9, 13, c("orange", 5))
    put(img, 16, 13, c("orange", 4))
    put(img, 19, 13, c("orange", 4))
    put(img, 25, 13, c("orange", 3))
    put(img, 29, 9, c("orange", 4))

    # 3. Chunky copper iron lower body / beveled front wall resting atop the maple-leaf sole
    copper_body_spans = {
        7: [(9, 25)],
        8: [(6, 26)],
        9: [(4, 26)],
        10: [(5, 26)],
        11: [(7, 25)],
    }
    body_pts = mask_from_spans(copper_body_spans)
    for x, y in sorted(body_pts):
        if is_border(body_pts, x, y):
            put(img, x, y, c("orange", 0) if x < 20 else c("floorwood", 0))
        else:
            # Top-left metallic copper sheen across the nose bevel, darker burnished heel on right
            if x <= 8:
                col = c("yellow", 5) if y == 9 else c("orange", 5)
            elif x <= 13:
                col = c("orange", 5) if y == 9 else c("orange", 4)
            elif x <= 19:
                col = c("orange", 4) if y == 9 else c("orange", 3)
            elif x <= 23:
                col = c("orange", 3) if y == 9 else c("orange", 2)
            else:
                col = c("floorwood", 2)
            put(img, x, y, col)

    # 4. Glossy red enamel back (strict 3/4 top deck of the iron, ~40% of body height)
    enamel_spans = {
        5: [(12, 23)],
        6: [(9, 25)],
        7: [(7, 25)],
        8: [(6, 24)],
        9: [(9, 21)],
    }
    enamel_pts = mask_from_spans(enamel_spans)
    for x, y in sorted(enamel_pts):
        if is_border(enamel_pts, x, y):
            put(img, x, y, c("red", 0) if y <= 7 else c("maple", 0))
        else:
            if y == 6 and 10 <= x <= 17:
                col = c("red", 5)
            elif x <= 15 and y <= 7:
                col = c("red", 4)
            elif x <= 21:
                col = c("red", 3)
            else:
                col = c("maple", 3)
            put(img, x, y, col)

    # Crisp enamel specular highlight streak along top-left deck edge
    put(img, 9, 7, c("pink", 5))
    put(img, 10, 7, c("pink", 5))
    put(img, 11, 6, c("pink", 5))
    put(img, 12, 6, c("red", 5))

    # Small copper mounting bosses & cast shadow seats where twig handle meets red enamel deck
    hline(img, 9, 12, 7, c("maple", 1))
    hline(img, 21, 24, 7, c("maple", 1))
    put(img, 10, 7, c("orange", 4))
    put(img, 11, 7, c("orange", 3))
    put(img, 22, 7, c("orange", 3))
    put(img, 23, 7, c("orange", 2))

    # 5. Thick curled twig handle spanning front-to-back with open gap (x=13..20, y=3..4)
    # Main overhead twig arch (y=0..2)
    hline(img, 10, 22, 0, c("darkwood", 0))
    put(img, 9, 1, c("darkwood", 0))
    for x in range(10, 23):
        if x in (11, 12, 13, 14):
            col = c("cedar", 5)
        elif x == 16:
            col = c("wood", 3)  # natural bark knot ring
        elif x <= 19:
            col = c("cedar", 4)
        else:
            col = c("wood", 4)
        put(img, x, 1, col)
    put(img, 23, 1, c("darkwood", 0))
    put(img, 15, 1, c("cedar", 6))

    # Underside of arch + clean darkwood bottom outline over daylight gap (x=13..20)
    put(img, 8, 2, c("darkwood", 0))
    put(img, 9, 2, c("cedar", 4))
    put(img, 10, 2, c("cedar", 4))
    put(img, 11, 2, c("wood", 4))
    put(img, 12, 2, c("wood", 3))
    hline(img, 13, 20, 2, c("darkwood", 0))
    put(img, 21, 2, c("wood", 3))
    put(img, 22, 2, c("wood", 3))
    put(img, 23, 2, c("wood", 2))
    put(img, 24, 2, c("darkwood", 0))

    # Front twig post descending into front mount (x=9..12, y=3..6)
    for y in range(3, 7):
        put(img, 9, y, c("darkwood", 0))
        put(img, 10, y, c("cedar", 4 if y < 6 else 3))
        put(img, 11, y, c("wood", 3 if y < 6 else 2))
        put(img, 12, y, c("darkwood", 0))

    # Front curled twig scroll (x=5..8, y=1..5)
    put(img, 6, 1, c("darkwood", 0))
    put(img, 7, 1, c("darkwood", 0))
    put(img, 5, 2, c("darkwood", 0))
    put(img, 6, 2, c("cedar", 5))
    put(img, 7, 2, c("cedar", 4))
    put(img, 8, 2, c("darkwood", 0))
    put(img, 5, 3, c("darkwood", 0))
    put(img, 6, 3, c("wood", 4))
    put(img, 7, 3, c("darkwood", 0))  # tight curl spiral center
    put(img, 8, 3, c("cedar", 4))
    put(img, 5, 4, c("darkwood", 0))
    put(img, 6, 4, c("wood", 3))
    put(img, 7, 4, c("wood", 3))
    put(img, 8, 4, c("wood", 2))
    hline(img, 6, 8, 5, c("darkwood", 0))

    # Rear twig post descending into rear mount (x=21..24, y=3..6)
    for y in range(3, 7):
        put(img, 21, y, c("darkwood", 0))
        put(img, 22, y, c("wood", 4 if y < 6 else 3))
        put(img, 23, y, c("wood", 2))
        put(img, 24, y, c("darkwood", 0))

    # Rear curled twig scroll tail (x=25..28, y=1..4)
    hline(img, 25, 27, 1, c("darkwood", 0))
    put(img, 25, 2, c("wood", 4))
    put(img, 26, 2, c("cedar", 4))
    put(img, 27, 2, c("wood", 3))
    put(img, 28, 2, c("darkwood", 0))
    put(img, 25, 3, c("wood", 2))
    put(img, 26, 3, c("darkwood", 0))  # rear curl spiral center
    put(img, 27, 3, c("wood", 2))
    put(img, 28, 3, c("darkwood", 0))
    hline(img, 25, 27, 4, c("darkwood", 0))

    return img


def draw_acorn_capped_chimeless_clock():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow under the two leaf feet and squat acorn point
    hline(img, 4, 27, 29, c("pavement", 0))
    hline(img, 3, 12, 30, c("ink", 0))
    hline(img, 13, 18, 30, c("pavement", 0))
    hline(img, 19, 28, 30, c("ink", 0))
    put(img, 2, 30, c("pavement", 0))
    put(img, 29, 30, c("pavement", 0))

    # 2. Two sculpted green leaf feet splaying out bottom-left and bottom-right
    left_foot_spans = {
        25: [(6, 12)],
        26: [(4, 13)],
        27: [(3, 13)],
        28: [(2, 11)],
        29: [(4, 9)],
    }
    right_foot_spans = {
        25: [(19, 25)],
        26: [(18, 27)],
        27: [(18, 28)],
        28: [(20, 29)],
        29: [(22, 27)],
    }

    lf_pts = mask_from_spans(left_foot_spans)
    for x, y in sorted(lf_pts):
        if is_border(lf_pts, x, y):
            put(img, x, y, c("foliage", 0))
        else:
            if y == 26 and x <= 9:
                put(img, x, y, c("foliage", 5))
            elif y <= 27:
                put(img, x, y, c("foliage", 4))
            else:
                put(img, x, y, c("foliage", 2))
    draw.line([(10, 26), (4, 28)], fill=c("foliage", 6))
    put(img, 3, 28, c("foliage", 5))

    rf_pts = mask_from_spans(right_foot_spans)
    for x, y in sorted(rf_pts):
        if is_border(rf_pts, x, y):
            put(img, x, y, c("foliage", 0))
        else:
            if y == 26 and x <= 23:
                put(img, x, y, c("foliage", 4))
            elif y <= 27:
                put(img, x, y, c("foliage", 3))
            else:
                put(img, x, y, c("foliage", 2))
    draw.line([(21, 26), (27, 28)], fill=c("foliage", 5))
    put(img, 28, 28, c("foliage", 4))

    # 3. Squat acorn nut clock casing (golden-brown oak wood tapering to bottom acorn point)
    body_spans = {
        12: [(6, 25)],
        13: [(5, 26)],
        14: [(5, 26)],
        15: [(5, 26)],
        16: [(5, 26)],
        17: [(5, 26)],
        18: [(5, 26)],
        19: [(5, 26)],
        20: [(5, 26)],
        21: [(5, 26)],
        22: [(5, 26)],
        23: [(6, 25)],
        24: [(7, 24)],
        25: [(8, 23)],
        26: [(10, 21)],
        27: [(12, 19)],
        28: [(14, 17)],
        29: [(15, 16)],
    }
    body_pts = mask_from_spans(body_spans)
    for x, y in sorted(body_pts):
        if is_border(body_pts, x, y):
            put(img, x, y, c("cha", 0))
        else:
            if x <= 7:
                col = c("cedar", 6) if 15 <= y <= 20 and x == 7 else c("cedar", 5)
            elif x <= 10:
                col = c("cedar", 4)
            elif x <= 18:
                col = c("cha", 5) if y <= 24 else c("cha", 4)
            elif x <= 22:
                col = c("cha", 4) if y <= 23 else c("cha", 3)
            else:
                col = c("cha", 3) if y <= 20 else c("cha", 2)
            if y >= 27:
                col = c("cha", 2) if x >= 16 else c("cha", 3)
            put(img, x, y, col)

    # 4. Cream dial recessed into front face (bearing ONLY a pair of dark hands)
    bezel_spans = {
        14: [(10, 21)],
        15: [(9, 22)],
        16: [(8, 23)],
        17: [(8, 23)],
        18: [(8, 23)],
        19: [(8, 23)],
        20: [(8, 23)],
        21: [(8, 23)],
        22: [(8, 23)],
        23: [(8, 23)],
        24: [(9, 22)],
        25: [(10, 21)],
    }
    bezel_pts = mask_from_spans(bezel_spans)
    for x, y in sorted(bezel_pts):
        if is_border(bezel_pts, x, y):
            # Recessed wood bezel: shaded top-left inner rim, warm catchlight bottom-right rim
            if (x - 15.5) + (y - 19.5) > 2:
                put(img, x, y, c("cha", 6))
            else:
                put(img, x, y, c("cha", 2))
        else:
            # Pure smooth cream dial shaded gently for 3D volume (no numerals or ticks)
            if y <= 15:
                col = c("cream", 3)  # soft overhang shadow under acorn cap
            elif (x - 15.5) + (y - 19.5) < -2:
                col = c("cream", 6)
            elif (x - 15.5) + (y - 19.5) < 4:
                col = c("cream", 5)
            else:
                col = c("cream", 4)
            put(img, x, y, col)

    # Subtle 1px dial shadow directly beneath the hands, then ONLY the pair of dark hands
    # Hour hand (~10 o'clock) + Minute hand (~2 o'clock) meeting at center pivot (15, 20)
    for sx, sy in ((13, 19), (14, 20), (17, 20), (18, 19), (19, 18), (20, 18)):
        put(img, sx, sy, c("cream", 3))

    # Center pin and two crisp dark hands
    put(img, 15, 20, c("ink", 0))
    # Short hour hand pointing ~10 o'clock
    put(img, 14, 19, c("ink", 0))
    put(img, 13, 18, c("ink", 0))
    put(img, 12, 18, c("ink", 1))
    # Longer minute hand pointing ~2 o'clock
    put(img, 16, 20, c("ink", 0))
    put(img, 17, 19, c("ink", 0))
    put(img, 18, 18, c("ink", 0))
    put(img, 19, 17, c("ink", 0))
    put(img, 20, 17, c("ink", 1))

    # 5. Overhanging ridged brown acorn cap in strict 3/4 top-down view (~38% of total height)
    # Cast shadow directly under the overhanging cap brim onto body & top of dial
    cap_spans = {
        4: [(11, 20)],
        5: [(8, 23)],
        6: [(6, 25)],
        7: [(5, 26)],
        8: [(4, 27)],
        9: [(3, 28)],
        10: [(3, 28)],
        11: [(3, 28)],
        12: [(4, 27)],
        13: [(6, 25)],
        14: [(10, 21)],
    }
    cap_pts = mask_from_spans(cap_spans)

    for x, y in sorted(cap_pts):
        if (x, y + 1) not in cap_pts and (x, y + 1) in body_pts:
            if (x, y + 1) in bezel_pts and not is_border(bezel_pts, x, y + 1):
                put(img, x, y + 1, c("cream", 2))
            else:
                put(img, x, y + 1, c("cha", 1))

    # Render ridged diamond/cross-hatched scale texture across the 3/4 brown acorn dome
    for x, y in sorted(cap_pts):
        if is_border(cap_pts, x, y):
            put(img, x, y, c("darkwood", 0) if (x > 16 or y >= 12) else c("wood", 0))
            continue

        # Scalloped lower brim roll along front overhanging lip
        is_brim = (x, y + 1) not in cap_pts or (x, y + 2) not in cap_pts
        # Diagonal cross-ridge lattice for unmistakably textured acorn cup
        is_ridge_groove = ((x + y) % 3 == 0) or ((x - y) % 4 == 0)

        # Top-left dome illumination
        light = (18 - x) * 0.65 + (11 - y) * 1.15
        if is_brim:
            # Chunky ridged rim segments every 3px
            if x % 3 == 0:
                col = c("wood", 1) if x > 18 else c("wood", 2)
            elif light > 4:
                col = c("wood", 5)
            elif light > -2:
                col = c("wood", 4)
            else:
                col = c("wood", 2)
        else:
            if light > 8:
                col = c("wood", 3) if is_ridge_groove else c("cedar", 5)
            elif light > 3:
                col = c("wood", 2) if is_ridge_groove else c("wood", 5)
            elif light > -3:
                col = c("wood", 1) if is_ridge_groove else c("wood", 4)
            else:
                col = c("darkwood", 2) if is_ridge_groove else c("wood", 2)
        put(img, x, y, col)

    # Crown socket depression & chunky tilted wooden stem nub at top center (y=1..5)
    hline(img, 13, 18, 5, c("wood", 1))
    put(img, 14, 6, c("wood", 2))
    put(img, 17, 6, c("darkwood", 2))

    # Stem outline & 3/4 cut-wood top face
    hline(img, 15, 17, 1, c("darkwood", 0))
    put(img, 14, 2, c("darkwood", 0))
    put(img, 15, 2, c("cedar", 5))  # top cut plane of stem
    put(img, 16, 2, c("cedar", 4))
    put(img, 17, 2, c("wood", 4))
    put(img, 18, 2, c("darkwood", 0))

    put(img, 14, 3, c("darkwood", 0))
    put(img, 15, 3, c("wood", 5))
    put(img, 16, 3, c("wood", 3))
    put(img, 17, 3, c("darkwood", 0))

    put(img, 14, 4, c("darkwood", 0))
    put(img, 15, 4, c("wood", 4))
    put(img, 16, 4, c("wood", 2))
    put(img, 17, 4, c("darkwood", 0))

    put(img, 15, 5, c("wood", 3))
    put(img, 16, 5, c("wood", 1))

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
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
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite contains no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cherry-pair-floor-lamp", (32, 32), draw_cherry_pair_floor_lamp()),
        ("fa-maple-leaf-clothes-iron", (32, 16), draw_maple_leaf_clothes_iron()),
        ("fa-acorn-capped-chimeless-clock", (32, 32), draw_acorn_capped_chimeless_clock()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()