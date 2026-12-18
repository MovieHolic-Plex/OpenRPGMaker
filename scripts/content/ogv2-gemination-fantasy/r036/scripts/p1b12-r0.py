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


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in RAMPS.values()
    for rgba in ramp
}


def put_px(img, x, y, rgba):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def hline(img, x0, x1, y, rgba):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put_px(img, x, y, rgba)


def spans_to_set(spans):
    pts = set()
    for y, x0, x1 in spans:
        for x in range(x0, x1 + 1):
            pts.add((x, y))
    return pts


def poly_to_set(size, polygon_pts):
    mask = Image.new("1", size, 0)
    draw = ImageDraw.Draw(mask)
    draw.polygon(polygon_pts, fill=1, outline=1)
    pts = set()
    px = mask.load()
    for y in range(size[1]):
        for x in range(size[0]):
            if px[x, y]:
                pts.add((x, y))
    return pts


def split_outline_interior(region):
    outline = set()
    interior = set()
    for x, y in region:
        if (
            (x - 1, y) not in region
            or (x + 1, y) not in region
            or (x, y - 1) not in region
            or (x, y + 1) not in region
        ):
            outline.add((x, y))
        else:
            interior.add((x, y))
    return outline, interior


def draw_fig_rooted_boulder():
    random.seed(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    asphalt = RAMPS["asphalt"]
    concrete = RAMPS["concrete"]
    cream = RAMPS["cream"]
    foliage = RAMPS["foliage"]

    # 1. Soft opaque contact shadow under boulder and roots
    hline(img, 5, 22, 27, asphalt[1])
    hline(img, 3, 23, 28, asphalt[1])
    hline(img, 5, 21, 28, asphalt[0])
    hline(img, 4, 22, 29, asphalt[1])
    hline(img, 6, 20, 29, asphalt[0])
    hline(img, 8, 17, 30, asphalt[1])
    hline(img, 10, 14, 30, asphalt[0])

    # 2. Round gray boulder in 3/4 top-down view (top plane y=13..18, front face y=19..28)
    boulder_spans = [
        (13, 8, 16),
        (14, 5, 19),
        (15, 4, 20),
        (16, 3, 21),
        (17, 2, 22),
        (18, 2, 22),
        (19, 2, 22),
        (20, 2, 22),
        (21, 2, 22),
        (22, 2, 22),
        (23, 2, 22),
        (24, 3, 21),
        (25, 3, 21),
        (26, 4, 20),
        (27, 6, 18),
        (28, 8, 16),
    ]
    boulder_pts = spans_to_set(boulder_spans)
    b_outline, b_interior = split_outline_interior(boulder_pts)

    for x, y in b_interior:
        if y <= 17:
            # Top plane (~33% of boulder height), lit from top-left
            if x <= 10 and y <= 16:
                col = concrete[5]
            elif x <= 16:
                col = concrete[4]
            else:
                col = concrete[3]
        elif y == 18:
            # Rounded upper brow separating top plane from front face
            if x <= 9:
                col = concrete[5]
            elif x <= 15:
                col = concrete[4]
            else:
                col = concrete[2]
        else:
            # Front and side faces showing depth and rocky facets
            dist = (x - 5) * 0.8 + (y - 18) * 1.15
            if dist < 5.5:
                col = concrete[3]
            elif dist < 10.5:
                col = concrete[2]
            else:
                col = concrete[1]
        put_px(img, x, y, col)

    # Highlight & rock cleft facets on boulder interior
    for hx, hy in [(6, 15), (7, 15), (8, 15), (6, 16), (7, 16)]:
        if (hx, hy) in b_interior:
            put_px(img, hx, hy, concrete[6])
    for fx, fy, fcol in [
        (8, 21, concrete[2]),
        (9, 22, concrete[1]),
        (9, 23, concrete[1]),
        (8, 24, concrete[1]),
        (15, 20, concrete[1]),
        (16, 21, concrete[1]),
        (16, 22, concrete[0]),
        (15, 23, concrete[1]),
        (4, 20, concrete[4]),
        (4, 21, concrete[4]),
    ]:
        if (fx, fy) in b_interior:
            put_px(img, fx, fy, fcol)

    # Cast shadows on boulder beside the three roots and beneath overhanging crown
    for ry in range(18, 27):
        if (8, ry) in b_interior:
            put_px(img, 8, ry, concrete[1])
        if (14, ry) in b_interior:
            put_px(img, 14, ry, concrete[1])
    for cx in range(16, 22):
        for cy in range(14, 18):
            if (cx, cy) in b_interior:
                put_px(img, cx, cy, concrete[2])

    for x, y in b_outline:
        put_px(img, x, y, concrete[0])

    # 3. Young fig trunk leaning right + three thick pale roots gripping the boulder
    roots_pts = set()
    # Root collar and right-leaning trunk
    roots_pts |= spans_to_set([
        (9, 18, 23),
        (10, 16, 22),
        (11, 14, 21),
        (12, 11, 20),
        (13, 7, 20),
        (14, 6, 20),
    ])
    # Left root gripping left-front boulder face
    roots_pts |= spans_to_set([
        (15, 5, 9),
        (16, 4, 8),
        (17, 4, 7),
        (18, 4, 7),
        (19, 4, 7),
        (20, 4, 7),
        (21, 4, 7),
        (22, 4, 7),
        (23, 4, 7),
        (24, 4, 7),
        (25, 4, 7),
        (26, 4, 7),
        (27, 4, 7),
        (28, 5, 7),
    ])
    # Center thick root gripping center-front boulder face
    roots_pts |= spans_to_set([
        (15, 11, 14),
        (16, 11, 14),
        (17, 10, 14),
        (18, 10, 13),
        (19, 10, 13),
        (20, 10, 13),
        (21, 10, 13),
        (22, 10, 13),
        (23, 10, 13),
        (24, 10, 13),
        (25, 10, 13),
        (26, 10, 13),
        (27, 10, 13),
        (28, 10, 13),
        (29, 11, 12),
    ])
    # Right root gripping right shoulder of boulder
    roots_pts |= spans_to_set([
        (15, 16, 20),
        (16, 16, 20),
        (17, 17, 20),
        (18, 17, 20),
        (19, 17, 20),
        (20, 17, 20),
        (21, 17, 20),
        (22, 17, 20),
        (23, 17, 20),
        (24, 17, 20),
        (25, 17, 20),
        (26, 17, 20),
        (27, 18, 19),
    ])

    r_outline, r_interior = split_outline_interior(roots_pts)
    for x, y in r_outline:
        put_px(img, x, y, cream[0])

    for x, y in r_interior:
        if y <= 14:
            # Collar & leaning trunk
            if y <= 12 and x >= 17:
                col = cream[3] if (x + y) % 2 == 0 else cream[2]
            elif x <= 13:
                col = cream[5]
            elif x <= 16:
                col = cream[4]
            else:
                col = cream[3]
        elif x <= 8:
            # Left root
            if x <= 5 or (y <= 17 and x <= 6):
                col = cream[5] if y <= 19 else cream[4]
            else:
                col = cream[3] if y <= 23 else cream[2]
        elif x <= 14:
            # Middle root
            if x <= 11 or (y <= 17 and x == 12):
                col = cream[5] if y <= 18 else cream[4]
            else:
                col = cream[3] if y <= 22 else cream[2]
        else:
            # Right root (shaded side)
            if x <= 18:
                col = cream[4] if y <= 17 else cream[3]
            else:
                col = cream[2] if y <= 22 else cream[1]
        put_px(img, x, y, col)

    # Subtle bark grain on pale roots
    for rx, ry, rcol in [(5, 22, cream[3]), (11, 21, cream[3]), (11, 25, cream[3]), (18, 21, cream[2])]:
        if (rx, ry) in r_interior:
            put_px(img, rx, ry, rcol)

    # 4. Crown of palmate 3-lobed fig leaves leaning out over the right side (x: 9..30, y: 1..18)
    def paint_lobed_cluster(lobes_spans, base_idx, lit_idx, vein_pts):
        pts = spans_to_set(lobes_spans)
        c_out, c_in = split_outline_interior(pts)
        for x, y in c_out:
            put_px(img, x, y, foliage[0])
        for x, y in c_in:
            # Top-left to bottom-right lighting within cluster
            score = (x - 18) * 0.45 + (y - 7) * 0.65
            if score < -1.5:
                idx = min(6, lit_idx)
            elif score < 2.2:
                idx = base_idx + 1
            else:
                idx = base_idx
            put_px(img, x, y, foliage[max(1, min(6, idx))])
        for vx, vy, v_idx in vein_pts:
            if (vx, vy) in c_in:
                put_px(img, vx, vy, foliage[v_idx])

    # Cluster A: Lower-right overhanging 3-lobed fig leaf (cascading past right edge of boulder)
    cluster_a = [
        (10, 22, 27),
        (11, 21, 29),
        (12, 21, 30),
        (13, 22, 30),
        (14, 22, 28),
        (15, 22, 29),
        (16, 22, 24),
        (16, 26, 29),
        (17, 22, 24),
        (17, 26, 29),
        (18, 27, 28),
    ]
    paint_lobed_cluster(
        cluster_a,
        base_idx=1,
        lit_idx=3,
        vein_pts=[(24, 12, 3), (25, 13, 3), (26, 14, 3), (27, 15, 3), (28, 12, 4)],
    )

    # Cluster B: Mid-under canopy leaf framing the leaning trunk
    cluster_b = [
        (6, 12, 18),
        (7, 10, 19),
        (8, 10, 20),
        (9, 10, 19),
        (10, 11, 13),
        (10, 15, 18),
        (11, 11, 13),
        (11, 15, 17),
    ]
    paint_lobed_cluster(
        cluster_b,
        base_idx=2,
        lit_idx=4,
        vein_pts=[(14, 8, 4), (13, 9, 4), (16, 9, 3)],
    )

    # Cluster C: Far-right reaching 3-lobed leaf leaning outward
    cluster_c = [
        (4, 23, 26),
        (5, 21, 27),
        (6, 20, 26),
        (7, 20, 29),
        (8, 20, 30),
        (9, 21, 30),
        (10, 22, 28),
        (11, 24, 28),
        (12, 25, 27),
    ]
    paint_lobed_cluster(
        cluster_c,
        base_idx=3,
        lit_idx=5,
        vein_pts=[(23, 7, 5), (24, 8, 5), (26, 8, 5), (27, 8, 5), (24, 6, 5), (25, 10, 4)],
    )

    # Cluster D: Upper-left 3-lobed fig leaf catching sunlight
    cluster_d = [
        (2, 11, 13),
        (2, 15, 17),
        (3, 10, 18),
        (4, 10, 18),
        (5, 11, 18),
        (6, 9, 17),
        (7, 9, 16),
        (8, 9, 14),
    ]
    paint_lobed_cluster(
        cluster_d,
        base_idx=4,
        lit_idx=6,
        vein_pts=[(12, 4, 6), (13, 5, 6), (11, 6, 6), (15, 4, 6)],
    )

    # Cluster E: Top-crown 3-lobed palmate fig leaf (3/4 top plane of canopy)
    cluster_e = [
        (1, 16, 18),
        (2, 15, 19),
        (2, 21, 23),
        (3, 15, 24),
        (4, 14, 25),
        (5, 14, 24),
        (6, 15, 22),
        (7, 16, 22),
        (8, 17, 21),
        (9, 18, 20),
    ]
    paint_lobed_cluster(
        cluster_e,
        base_idx=4,
        lit_idx=6,
        vein_pts=[
            (17, 3, 6),
            (18, 4, 6),
            (19, 5, 6),
            (21, 4, 6),
            (22, 3, 6),
            (19, 6, 6),
            (19, 7, 5),
            (16, 4, 6),
        ],
    )

    return img


def draw_meadow_parasol_mushroom():
    random.seed(202)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    soil = RAMPS["soil"]
    cream = RAMPS["cream"]
    wood = RAMPS["wood"]
    cedar = RAMPS["cedar"]
    darkwood = RAMPS["darkwood"]

    # 1. Soft opaque contact shadow under bulbous base
    hline(img, 11, 20, 27, soil[1])
    hline(img, 9, 22, 28, soil[1])
    hline(img, 11, 20, 28, soil[0])
    hline(img, 10, 21, 29, soil[1])
    hline(img, 11, 20, 29, soil[0])
    hline(img, 12, 19, 30, soil[1])
    hline(img, 13, 18, 30, soil[0])

    # 2. Slim collared stalk with bulbous base (x: 12..19, y: 15..29)
    stalk_spans = [
        (15, 14, 17),
        (16, 14, 17),
        (17, 14, 17),
        (18, 14, 17),
        (19, 13, 18),
        (20, 11, 20),  # Flared parasol ring/collar
        (21, 12, 19),  # Lower collar skirt
        (22, 14, 17),
        (23, 14, 17),
        (24, 14, 17),
        (25, 14, 17),
        (26, 13, 18),
        (27, 12, 19),
        (28, 12, 19),
        (29, 13, 18),
    ]
    stalk_pts = spans_to_set(stalk_spans)
    s_out, s_in = split_outline_interior(stalk_pts)
    for x, y in s_out:
        put_px(img, x, y, cream[0])

    for x, y in s_in:
        if y in (16, 17):
            # Deep shadow directly beneath gills
            col = cream[2] if x == 15 else cream[1]
        elif y == 18:
            col = cream[4] if x == 15 else cream[2]
        elif y == 19:
            # Upper lip of collar
            col = cream[5] if x <= 15 else cream[3]
        elif y == 20:
            # Broad flared collar catching light on left
            if x <= 13:
                col = cream[6]
            elif x <= 15:
                col = cream[5]
            elif x <= 17:
                col = cream[4]
            else:
                col = cream[2]
        elif y == 21:
            # Underside of collar + shadow
            col = cream[3] if x <= 14 else cream[1]
        elif y == 22:
            # Shadow cast by collar onto lower stalk
            col = cream[2] if x == 15 else cream[1]
        else:
            # Slim lower shaft & bulbous base
            if x <= 14:
                col = cream[5]
            elif x == 15:
                col = cream[4]
            elif x == 16:
                col = cream[3]
            else:
                col = cream[2] if x == 17 else cream[1]
        put_px(img, x, y, col)

    # Collar crisp separation & parasol snakeskin speckles on lower stalk
    put_px(img, 13, 21, cream[0])
    put_px(img, 18, 21, cream[0])
    put_px(img, 15, 24, cedar[3])
    put_px(img, 16, 25, cedar[2])
    put_px(img, 14, 27, cedar[3])
    put_px(img, 16, 28, cedar[2])

    # 3. Dark gills beneath the near rim (y: 12..16, visible as striped crescent y: 13..16)
    gill_spans = [
        (11, 3, 28),
        (12, 3, 28),
        (13, 4, 27),
        (14, 5, 26),
        (15, 7, 24),
        (16, 10, 14),
        (16, 17, 21),
    ]
    gill_pts = spans_to_set(gill_spans)
    g_out, g_in = split_outline_interior(gill_pts)
    for x, y in g_out:
        put_px(img, x, y, darkwood[0])
    for x, y in g_in:
        # Radial dark gill lamellae alternating deep recesses and lit blade edges
        if x % 2 == 0:
            col = darkwood[1] if x >= 15 else darkwood[2]
        else:
            if x < 11:
                col = darkwood[5]
            elif x < 18:
                col = darkwood[4]
            else:
                col = darkwood[3]
        if y == 13 and x % 2 == 0:
            col = darkwood[1]
        put_px(img, x, y, col)

    # 4. Broad flat cream cap in 3/4 view (x: 2..29, y: 3..12 -> 28px wide, 10px tall top plane)
    cap_spans = [
        (3, 10, 21),
        (4, 7, 24),
        (5, 5, 26),
        (6, 3, 28),
        (7, 2, 29),
        (8, 2, 29),
        (9, 2, 29),
        (10, 2, 29),
        (11, 3, 28),
        (12, 6, 25),
    ]
    cap_pts = spans_to_set(cap_spans)
    c_out, c_in = split_outline_interior(cap_pts)
    for x, y in c_out:
        put_px(img, x, y, cream[0])

    for x, y in c_in:
        val = x * 0.9 + y * 1.45
        if val < 17.5:
            col = cream[6]
        elif val < 24.5:
            col = cream[5]
        elif val < 31.5:
            col = cream[4]
        elif val < 36.5:
            col = cream[3]
        else:
            col = cream[2]
        put_px(img, x, y, col)

    # Scattered flat brown parasol scales across the broad cream cap
    scales = [
        (8, 6, cedar[4]),
        (9, 6, cedar[3]),
        (6, 8, cedar[4]),
        (7, 8, cedar[3]),
        (9, 10, cedar[3]),
        (10, 10, cedar[3]),
        (10, 5, cedar[4]),
        (21, 5, cedar[3]),
        (22, 5, cedar[2]),
        (24, 7, cedar[3]),
        (25, 7, cedar[2]),
        (20, 10, cedar[3]),
        (21, 10, cedar[2]),
        (25, 9, cedar[2]),
        (15, 10, cedar[3]),
        (4, 9, cedar[3]),
    ]
    for sx, sy, scol in scales:
        if (sx, sy) in c_in:
            put_px(img, sx, sy, scol)

    # Soft cast shadow from raised central knob onto cap top
    for kx, ky in [(18, 7), (19, 7), (18, 8), (15, 9), (16, 9), (17, 9)]:
        if (kx, ky) in c_in:
            put_px(img, kx, ky, cream[2])

    # 5. Raised brown knob (umbo) centered on top of the broad cap (x: 12..19, y: 3..8)
    knob_spans = [
        (3, 14, 17),
        (4, 13, 18),
        (5, 12, 19),
        (6, 12, 19),
        (7, 13, 18),
        (8, 14, 17),
    ]
    knob_pts = spans_to_set(knob_spans)
    k_out, k_in = split_outline_interior(knob_pts)
    for x, y in k_out:
        put_px(img, x, y, wood[0])
    for x, y in k_in:
        kval = (x - 13) + (y - 4) * 1.2
        if kval < 1.8:
            col = wood[6]
        elif kval < 3.0:
            col = wood[5]
        elif kval < 4.2:
            col = wood[4]
        elif kval < 5.4:
            col = wood[3]
        else:
            col = wood[2]
        put_px(img, x, y, col)
    put_px(img, 17, 7, wood[1])

    return img


def draw_wild_teasel_clump():
    random.seed(303)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    soil = RAMPS["soil"]
    foliage = RAMPS["foliage"]
    moss = RAMPS["moss"]
    cedar = RAMPS["cedar"]

    # 1. Soft opaque contact shadow beneath low leaf rosette
    hline(img, 8, 23, 26, soil[1])
    hline(img, 5, 26, 27, soil[1])
    hline(img, 8, 23, 27, soil[0])
    hline(img, 4, 27, 28, soil[1])
    hline(img, 7, 24, 28, soil[0])
    hline(img, 6, 25, 29, soil[1])
    hline(img, 9, 22, 29, soil[0])
    hline(img, 9, 22, 30, soil[1])
    hline(img, 11, 20, 30, soil[0])

    # 2. Low basal leaf rosette in 3/4 top-down view (radiating prickly strap leaves)
    def draw_rosette_leaf(poly, base_idx, lit_idx, vein_coords):
        pts = poly_to_set((32, 32), poly)
        l_out, l_in = split_outline_interior(pts)
        for x, y in l_out:
            put_px(img, x, y, foliage[0])
        for x, y in l_in:
            # Shade leaves with top-left light and deeper rosette pocket near (15, 24)
            d_center = math.hypot(x - 15.5, (y - 24.5) * 1.4)
            if d_center < 3.2:
                idx = max(1, base_idx - 1)
            elif x + y < 38:
                idx = lit_idx
            else:
                idx = base_idx
            put_px(img, x, y, foliage[max(1, min(6, idx))])
        for vx, vy, vcol in vein_coords:
            if (vx, vy) in l_in:
                put_px(img, vx, vy, vcol)

    # Back leaves (foreshortened)
    draw_rosette_leaf(
        [(15, 24), (11, 20), (6, 19), (8, 22), (13, 25)],
        base_idx=3,
        lit_idx=4,
        vein_coords=[(9, 21, moss[4]), (10, 21, moss[4]), (11, 22, foliage[5])],
    )
    draw_rosette_leaf(
        [(16, 24), (20, 20), (25, 19), (23, 22), (18, 25)],
        base_idx=2,
        lit_idx=3,
        vein_coords=[(22, 21, foliage[4]), (21, 21, foliage[4]), (20, 22, foliage[3])],
    )
    # Wide lateral strap leaves
    draw_rosette_leaf(
        [(14, 24), (8, 21), (2, 23), (6, 26), (13, 26)],
        base_idx=4,
        lit_idx=5,
        vein_coords=[(4, 23, moss[4]), (5, 23, moss[4]), (7, 24, moss[4]), (9, 24, foliage[5])],
    )
    draw_rosette_leaf(
        [(17, 24), (23, 21), (29, 23), (25, 26), (18, 26)],
        base_idx=2,
        lit_idx=4,
        vein_coords=[(27, 23, foliage[5]), (26, 23, foliage[5]), (24, 24, foliage[4]), (22, 24, foliage[4])],
    )
    # Oblique front leaves
    draw_rosette_leaf(
        [(14, 24), (9, 25), (3, 28), (8, 29), (14, 27)],
        base_idx=3,
        lit_idx=5,
        vein_coords=[(6, 27, moss[4]), (8, 27, moss[4]), (10, 26, foliage[5])],
    )
    draw_rosette_leaf(
        [(17, 24), (22, 25), (28, 28), (23, 29), (17, 27)],
        base_idx=2,
        lit_idx=3,
        vein_coords=[(25, 27, foliage[4]), (23, 27, foliage[4]), (21, 26, foliage[4])],
    )
    # Foreground overlapping leaves
    draw_rosette_leaf(
        [(15, 24), (11, 26), (9, 30), (13, 30), (15, 27)],
        base_idx=3,
        lit_idx=4,
        vein_coords=[(11, 29, moss[4]), (12, 28, foliage[5]), (13, 27, foliage[4])],
    )
    draw_rosette_leaf(
        [(16, 24), (20, 26), (22, 30), (18, 30), (16, 27)],
        base_idx=2,
        lit_idx=3,
        vein_coords=[(20, 29, foliage[4]), (19, 28, foliage[4]), (18, 27, foliage[3])],
    )

    # Deep rosette crown center
    for cx in range(14, 18):
        for cy in range(23, 26):
            put_px(img, cx, cy, foliage[1] if cx >= 16 else foliage[2])

    # 3. Three stiff prickly stems rising from rosette center
    # Center vertical stem (x: 14..17, y: 11..24)
    for y in range(11, 25):
        put_px(img, 14, y, foliage[0])
        put_px(img, 15, y, foliage[5] if y < 21 else foliage[4])
        put_px(img, 16, y, foliage[3] if y < 21 else foliage[2])
        put_px(img, 17, y, foliage[0])
    for py in (14, 18, 21):
        put_px(img, 13, py, foliage[0])
        put_px(img, 18, py + 1, foliage[0])

    # Left angled stem from (6, 18) down-right to (12, 24)
    left_stem_rows = [
        (18, 5, 8),
        (19, 6, 9),
        (20, 7, 10),
        (21, 8, 11),
        (22, 9, 12),
        (23, 10, 13),
        (24, 11, 14),
    ]
    for y, x0, x1 in left_stem_rows:
        put_px(img, x0, y, foliage[0])
        put_px(img, x0 + 1, y, foliage[5])
        put_px(img, x0 + 2, y, foliage[3])
        put_px(img, x1, y, foliage[0])

    # Right angled stem from (25, 19) down-left to (18, 24)
    right_stem_rows = [
        (19, 23, 26),
        (20, 22, 25),
        (21, 21, 24),
        (22, 20, 23),
        (23, 19, 22),
        (24, 18, 21),
    ]
    for y, x0, x1 in right_stem_rows:
        put_px(img, x0, y, foliage[0])
        put_px(img, x0 + 1, y, foliage[4])
        put_px(img, x0 + 2, y, foliage[2])
        put_px(img, x1, y, foliage[0])

    # 4. Helper for tawny egg-shaped seed head with prickly outline and 2 curved green bracts
    def draw_seed_head(spans, top_y, mid_x, left_bract_px, right_bract_px, calyx_y):
        pts = spans_to_set(spans)
        h_out, h_in = split_outline_interior(pts)

        for x, y in h_out:
            put_px(img, x, y, cedar[0])

        for x, y in h_in:
            dy = y - top_y
            dx = x - mid_x
            # 3/4 upper rounded dome highlight + prickly honeycomb bract texture
            if dy <= 2 and dx <= 0.5:
                col = cedar[6] if dx < 0 else cedar[5]
            elif dy <= 3 and dx < -0.5:
                col = cedar[6]
            else:
                cell = (x + y) % 2
                if dx < -0.5:
                    col = cedar[5] if cell == 0 else cedar[3]
                elif dx <= 0.6:
                    col = cedar[4] if cell == 0 else cedar[2]
                else:
                    col = cedar[3] if cell == 0 else cedar[1]
                if dy >= 7 and dx >= 0:
                    col = cedar[1] if cell == 1 else cedar[2]
            put_px(img, x, y, col)

        # Green calyx base hugging bottom of seed head
        c_x0 = int(round(mid_x - 2))
        c_x1 = int(round(mid_x + 2))
        for cx in range(c_x0, c_x1 + 1):
            put_px(img, cx, calyx_y, foliage[4] if cx <= mid_x else foliage[3])
            put_px(img, cx, calyx_y + 1, foliage[0])

        # Two long curved green bracts sweeping up both sides
        for bx, by, b_idx in left_bract_px:
            put_px(img, bx, by, foliage[b_idx])
        for bx, by, b_idx in right_bract_px:
            put_px(img, bx, by, foliage[b_idx])

    # Center tallest seed head (y: 1..11, mid_x = 15.5) with alternating 1px prickly spurs
    center_spans = [
        (1, 15, 16),
        (2, 14, 17),
        (3, 13, 18),
        (4, 13, 18),
        (5, 12, 19),  # Prickly spur row
        (6, 13, 18),
        (7, 12, 19),  # Prickly spur row
        (8, 13, 18),
        (9, 12, 19),  # Prickly spur row
        (10, 13, 18),
        (11, 14, 17),
    ]
    center_left_bract = [
        (13, 11, 4), (12, 11, 0),
        (12, 10, 5), (11, 10, 0),
        (11, 9, 5), (10, 9, 0),
        (11, 8, 5), (10, 8, 0),
        (11, 7, 5), (10, 7, 0),
        (11, 6, 6), (10, 6, 0),
        (11, 5, 6), (10, 5, 0),
        (11, 4, 5), (11, 3, 0),
        (12, 3, 5), (12, 2, 0),
    ]
    center_right_bract = [
        (18, 11, 3), (19, 11, 0),
        (19, 10, 4), (20, 10, 0),
        (20, 9, 4), (21, 9, 0),
        (20, 8, 4), (21, 8, 0),
        (20, 7, 4), (21, 7, 0),
        (20, 6, 4), (21, 6, 0),
        (20, 5, 4), (21, 5, 0),
        (20, 4, 4), (20, 3, 0),
        (19, 3, 4), (19, 2, 0),
    ]
    draw_seed_head(center_spans, 1, 15.5, center_left_bract, center_right_bract, 11)

    # Left seed head (y: 9..18, mid_x = 6.0) with prickly spurs out to x=3 and x=9
    left_spans = [
        (9, 6, 6),
        (10, 5, 7),
        (11, 4, 8),
        (12, 3, 9),   # Prickly spur row
        (13, 4, 8),
        (14, 3, 9),   # Prickly spur row
        (15, 4, 8),
        (16, 3, 9),   # Prickly spur row
        (17, 4, 8),
        (18, 5, 7),
    ]
    left_l_bract = [
        (4, 18, 4), (3, 18, 0),
        (3, 17, 5), (2, 17, 0),
        (2, 16, 5), (1, 16, 0),
        (2, 15, 5), (1, 15, 0),
        (2, 14, 5), (1, 14, 0),
        (2, 13, 6), (1, 13, 0),
        (2, 12, 6), (1, 12, 0),
        (2, 11, 5), (2, 10, 0),
        (3, 10, 5), (3, 9, 0),
    ]
    left_r_bract = [
        (8, 18, 3), (9, 18, 0),
        (9, 17, 4), (10, 17, 0),
        (10, 16, 4), (11, 16, 0),
        (10, 15, 4), (11, 15, 0),
        (10, 14, 4), (11, 14, 0),
        (10, 13, 4), (11, 13, 0),
        (10, 12, 4), (10, 11, 0),
        (9, 11, 4), (9, 10, 0),
    ]
    draw_seed_head(left_spans, 9, 6.0, left_l_bract, left_r_bract, 18)

    # Right seed head (y: 10..19, mid_x = 25.0) with prickly spurs out to x=22 and x=28
    right_spans = [
        (10, 25, 25),
        (11, 24, 26),
        (12, 23, 27),
        (13, 22, 28),  # Prickly spur row
        (14, 23, 27),
        (15, 22, 28),  # Prickly spur row
        (16, 23, 27),
        (17, 22, 28),  # Prickly spur row
        (18, 23, 27),
        (19, 24, 26),
    ]
    right_l_bract = [
        (23, 19, 4), (22, 19, 0),
        (22, 18, 5), (21, 18, 0),
        (21, 17, 5), (20, 17, 0),
        (21, 16, 5), (20, 16, 0),
        (21, 15, 5), (20, 15, 0),
        (21, 14, 5), (20, 14, 0),
        (21, 13, 5), (21, 12, 0),
        (22, 12, 5), (22, 11, 0),
    ]
    right_r_bract = [
        (27, 19, 3), (28, 19, 0),
        (28, 18, 4), (29, 18, 0),
        (29, 17, 4), (30, 17, 0),
        (29, 16, 4), (30, 16, 0),
        (29, 15, 4), (30, 15, 0),
        (29, 14, 4), (30, 14, 0),
        (29, 13, 4), (30, 13, 0),
        (29, 12, 4), (29, 11, 0),
        (28, 11, 4), (28, 10, 0),
    ]
    draw_seed_head(right_spans, 10, 25.0, right_l_bract, right_r_bract, 19)

    return img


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
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-wild-fig-rooted-boulder": draw_fig_rooted_boulder(),
        "fa-meadow-parasol-mushroom": draw_meadow_parasol_mushroom(),
        "fa-wild-teasel-clump": draw_wild_teasel_clump(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (32, 32), sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()