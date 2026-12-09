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
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for cols in RAMPS.values()
    for rgba in cols
}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def bresenham_pts(x0, y0, x1, y1):
    pts = []
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        pts.append((x0, y0))
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy
    return pts


def polyline_pts(waypoints):
    pts = []
    for i in range(len(waypoints) - 1):
        seg = bresenham_pts(
            waypoints[i][0],
            waypoints[i][1],
            waypoints[i + 1][0],
            waypoints[i + 1][1],
        )
        if i > 0 and seg:
            seg = seg[1:]
        pts.extend(seg)
    return pts


def draw_outlined_twig(img, core_pixels, outline_color):
    for x, y, _ in core_pixels:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < img.width and 0 <= ny < img.height:
                if img.getpixel((nx, ny))[3] == 0:
                    img.putpixel((nx, ny), outline_color)
    for x, y, col in core_pixels:
        put(img, x, y, col)


def draw_tumbleweed():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    c0, c1, c2, c3, c4, c5, c6 = RAMPS["cedar"]
    d0, d1 = RAMPS["darkwood"][0], RAMPS["darkwood"][1]
    s0, s1 = RAMPS["soil"][0], RAMPS["soil"][1]

    # Soft opaque contact shadow beneath the flattened underside
    hline(img, 5, 26, 28, s1)
    hline(img, 7, 24, 28, s0)
    hline(img, 7, 24, 29, s1)
    hline(img, 10, 21, 29, s0)

    # Round mass spans with a broad flattened underside at y=27
    row_spans = {
        5: (11, 20),
        6: (9, 22),
        7: (7, 24),
        8: (6, 25),
        9: (5, 26),
        10: (4, 27),
        11: (4, 27),
        12: (3, 28),
        13: (3, 28),
        14: (3, 28),
        15: (2, 28),
        16: (3, 29),
        17: (3, 28),
        18: (3, 28),
        19: (3, 27),
        20: (4, 27),
        21: (4, 27),
        22: (4, 26),
        23: (5, 26),
        24: (5, 25),
        25: (6, 25),
        26: (7, 24),
        27: (8, 23),
    }

    mask = set()
    for y, (x1, x2) in row_spans.items():
        for x in range(x1, x2 + 1):
            mask.add((x, y))

    interior = {
        (x, y)
        for (x, y) in mask
        if (x - 1, y) in mask
        and (x + 1, y) in mask
        and (x, y - 1) in mask
        and (x, y + 1) in mask
    }

    # Base 3/4 volume shading (lit from top-left, flattened dark base)
    for x, y in mask:
        if (x, y) not in interior:
            put(img, x, y, c0)
            continue
        dist = math.hypot((x - 11.0) * 0.92, (y - 9.0) * 1.08)
        if y >= 25:
            col = c1
        elif dist < 5.2:
            col = c4
        elif dist < 10.0:
            col = c3
        elif dist < 15.0 and y < 24:
            col = c2
        else:
            col = c1
        put(img, x, y, col)

    # Deep tangled background crevices inside the dry bush
    crevice_paths = [
        [(6, 10), (11, 12), (17, 11), (24, 9)],
        [(5, 14), (10, 12), (16, 14), (22, 12), (26, 15)],
        [(4, 18), (9, 19), (15, 17), (21, 19), (26, 18)],
        [(6, 22), (12, 24), (18, 23), (24, 21)],
        [(10, 7), (8, 13), (11, 20), (13, 26)],
        [(16, 6), (15, 13), (18, 19), (17, 26)],
        [(22, 8), (24, 14), (21, 21), (19, 26)],
    ]
    for path in crevice_paths:
        for px_x, px_y in polyline_pts(path):
            if (px_x, px_y) in interior:
                shade = c1 if (px_x + px_y < 29 and px_y < 21) else c0
                put(img, px_x, px_y, shade)

    # Interwoven curved tawny stems across top crown (3/4 top plane) and front face
    stem_paths = [
        # Top crown elliptical arcs defining the 3/4 top plane (y=6..13)
        [(8, 9), (13, 7), (19, 7), (24, 10)],
        [(6, 11), (12, 9), (18, 9), (25, 12)],
        [(7, 13), (13, 11), (19, 12), (25, 11)],
        [(10, 6), (14, 10), (21, 8)],
        # Front face sweeping branches rising from the flattened underside
        [(11, 26), (7, 22), (5, 16), (8, 10)],
        [(14, 26), (11, 21), (7, 15), (12, 8)],
        [(16, 26), (13, 19), (17, 13), (15, 7)],
        [(18, 26), (22, 21), (25, 15), (21, 9)],
        [(21, 25), (25, 20), (26, 14)],
        [(5, 17), (12, 18), (18, 17), (25, 19)],
        [(7, 23), (13, 25), (19, 25), (24, 22)],
    ]
    for idx, path in enumerate(stem_paths):
        for px_x, px_y in polyline_pts(path):
            if (px_x, px_y) in interior:
                light_score = (30 - px_x) * 0.45 + (28 - px_y) * 0.75
                if light_score > 23.0:
                    col = c5
                elif light_score > 18.0:
                    col = c4
                elif light_score > 13.0:
                    col = c3
                else:
                    col = c2
                if idx % 2 == 1 and col == c5:
                    col = c4
                put(img, px_x, px_y, col)

    # Crisp sunlit stem glints on upper-left crown
    for gx, gy in ((10, 7), (12, 7), (9, 9), (11, 9), (14, 8), (7, 11), (10, 11)):
        put(img, gx, gy, c6)

    # Flattened underside dark woody base detail
    hline(img, 9, 22, 26, c1)
    for bx in (11, 14, 17, 20):
        put(img, bx, 26, c2)

    # Three distinct dark gaps showing through the front face
    # Gap 1: upper-left front
    gap1_rim = [(9, 14), (8, 15), (8, 16), (12, 14), (12, 15), (12, 16), (9, 17), (10, 17), (11, 17)]
    gap1_mid = [(10, 14), (11, 14), (11, 16)]
    gap1_core = [(9, 15), (10, 15), (11, 15), (9, 16), (10, 16)]
    # Gap 2: upper-right front
    gap2_rim = [(18, 14), (18, 15), (18, 16), (21, 14), (22, 15), (22, 16), (19, 17), (20, 17), (21, 17)]
    gap2_mid = [(19, 14), (20, 14), (19, 16)]
    gap2_core = [(19, 15), (20, 15), (21, 15), (20, 16), (21, 16)]
    # Gap 3: lower-center front
    gap3_rim = [(14, 20), (13, 21), (13, 22), (17, 20), (17, 21), (17, 22), (14, 23), (15, 23), (16, 23)]
    gap3_mid = [(15, 20), (16, 20), (16, 22)]
    gap3_core = [(14, 21), (15, 21), (16, 21), (14, 22), (15, 22)]

    for rim, mid, core in (
        (gap1_rim, gap1_mid, gap1_core),
        (gap2_rim, gap2_mid, gap2_core),
        (gap3_rim, gap3_mid, gap3_core),
    ):
        for gx, gy in rim:
            put(img, gx, gy, c0)
        for gx, gy in mid:
            put(img, gx, gy, d1)
        for gx, gy in core:
            put(img, gx, gy, d0)

    # Tawny stems framing the three dark gaps for crisp depth
    for gx, gy, col in (
        (8, 14, c4), (9, 13, c5), (10, 13, c4), (11, 13, c4),
        (9, 18, c3), (10, 18, c3),
        (18, 13, c4), (19, 13, c4), (20, 13, c3), (21, 13, c3),
        (19, 18, c2), (20, 18, c3),
        (13, 20, c3), (14, 19, c4), (15, 19, c3), (16, 19, c3),
        (14, 24, c2), (15, 24, c3), (16, 24, c2),
    ):
        put(img, gx, gy, col)

    # Crooked stems breaking the upper and shoulder outline
    crooked_twigs = [
        [(9, 7, c4), (9, 6, c4), (8, 6, c5), (8, 5, c5), (8, 4, c5), (7, 4, c4)],
        [(14, 6, c4), (14, 5, c5), (14, 4, c5), (13, 4, c6), (13, 3, c5), (13, 2, c5), (14, 2, c4)],
        [(19, 6, c3), (19, 5, c4), (20, 5, c4), (20, 4, c4), (20, 3, c3), (21, 3, c3)],
        [(5, 9, c4), (4, 9, c4), (4, 8, c5), (3, 8, c5), (3, 7, c4)],
        [(25, 9, c2), (26, 9, c3), (26, 8, c3), (26, 7, c3), (27, 7, c2)],
    ]
    for twig in crooked_twigs:
        draw_outlined_twig(img, twig, c0)

    return img


def draw_cushion_moss():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    m0, m1, m2, m3 = RAMPS["moss"][0], RAMPS["moss"][1], RAMPS["moss"][2], RAMPS["moss"][3]
    f4, f5, f6 = RAMPS["foliage"][4], RAMPS["foliage"][5], RAMPS["foliage"][6]
    c0, c1, c2, c3, c4 = (
        RAMPS["concrete"][0],
        RAMPS["concrete"][1],
        RAMPS["concrete"][2],
        RAMPS["concrete"][3],
        RAMPS["concrete"][4],
    )
    a0 = RAMPS["asphalt"][0]

    # Low smooth velvety lime-green dome (3/4 top plane y=2..7)
    hline(img, 5, 10, 2, m0)

    hline(img, 3, 4, 3, m0)
    hline(img, 5, 7, 3, f6)
    hline(img, 8, 10, 3, f5)
    hline(img, 11, 12, 3, m0)

    put(img, 2, 4, m0)
    hline(img, 3, 7, 4, f6)
    hline(img, 8, 11, 4, f5)
    put(img, 12, 4, f4)
    put(img, 13, 4, m0)

    put(img, 1, 5, m0)
    put(img, 2, 5, f5)
    hline(img, 3, 6, 5, f6)
    hline(img, 7, 10, 5, f5)
    hline(img, 11, 13, 5, f4)
    put(img, 14, 5, m0)

    put(img, 1, 6, m0)
    hline(img, 2, 4, 6, f6)
    put(img, 5, 6, f5)
    put(img, 6, 6, f6)
    hline(img, 7, 9, 6, f5)
    hline(img, 10, 12, 6, f4)
    put(img, 13, 6, m3)
    put(img, 14, 6, m0)

    put(img, 1, 7, m0)
    hline(img, 2, 5, 7, f5)
    put(img, 6, 7, f4)
    hline(img, 7, 8, 7, f5)
    hline(img, 9, 11, 7, f4)
    hline(img, 12, 13, 7, m3)
    put(img, 14, 7, m0)

    # Transition into plush dark olive front lip (y=8..10)
    put(img, 1, 8, m0)
    hline(img, 2, 4, 8, f4)
    hline(img, 5, 7, 8, m3)
    hline(img, 8, 11, 8, m2)
    hline(img, 12, 13, 8, m1)
    put(img, 14, 8, m0)

    put(img, 1, 9, m0)
    hline(img, 2, 4, 9, m2)
    put(img, 5, 9, m1)
    hline(img, 6, 7, 9, m2)
    hline(img, 8, 13, 9, m1)
    put(img, 14, 9, m0)

    put(img, 2, 10, m0)
    hline(img, 3, 6, 10, m1)
    put(img, 7, 10, m0)
    hline(img, 8, 11, 10, m1)
    hline(img, 12, 13, 10, m0)

    # Moss bottom outline overhanging a thin sliver of gray stone (y=11..13)
    put(img, 2, 11, c0)
    hline(img, 3, 6, 11, m0)
    put(img, 7, 11, c2)
    hline(img, 8, 11, 11, m0)
    put(img, 12, 11, c1)
    put(img, 13, 11, c0)

    put(img, 2, 12, c0)
    hline(img, 3, 4, 12, c4)
    hline(img, 5, 7, 12, c3)
    hline(img, 8, 10, 12, c2)
    hline(img, 11, 12, 12, c1)
    put(img, 13, 12, c0)

    put(img, 2, 13, a0)
    hline(img, 3, 4, 13, c0)
    hline(img, 5, 7, 13, c2)
    hline(img, 8, 9, 13, c1)
    hline(img, 10, 12, 13, c0)
    put(img, 13, 13, a0)

    # Opaque ground contact shadow
    put(img, 4, 14, a0)
    hline(img, 5, 9, 14, c0)
    hline(img, 10, 11, 14, a0)

    return img


def draw_lotus_seedheads():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    s0, s1, s2, s3, s4 = (
        RAMPS["soil"][0],
        RAMPS["soil"][1],
        RAMPS["soil"][2],
        RAMPS["soil"][3],
        RAMPS["soil"][4],
    )
    st0, st1, st2, st3 = (
        RAMPS["straw"][0],
        RAMPS["straw"][1],
        RAMPS["straw"][2],
        RAMPS["straw"][3],
    )
    f0, f1, f2, f3, f4, f5, f6 = RAMPS["foliage"]
    y0, y1, y2, y3, y4 = (
        RAMPS["yellow"][0],
        RAMPS["yellow"][1],
        RAMPS["yellow"][2],
        RAMPS["yellow"][3],
        RAMPS["yellow"][4],
    )
    w0 = RAMPS["wood"][0]

    # 1. Shallow mud base (3/4 oval puddle & wet bank at y=25..30)
    mud_spans = {
        25: (8, 23),
        26: (5, 26),
        27: (3, 28),
        28: (3, 28),
        29: (5, 26),
        30: (9, 22),
    }
    mud_mask = set()
    for my, (x1, x2) in mud_spans.items():
        for mx in range(x1, x2 + 1):
            mud_mask.add((mx, my))

    for mx, my in mud_mask:
        is_edge = (
            (mx - 1, my) not in mud_mask
            or (mx + 1, my) not in mud_mask
            or (mx, my - 1) not in mud_mask
            or (mx, my + 1) not in mud_mask
        )
        if is_edge:
            put(img, mx, my, s0)
        elif my == 26:
            put(img, mx, my, s3 if mx < 19 else s2)
        elif my == 27:
            put(img, mx, my, s3 if mx < 14 else (s2 if mx < 23 else s1))
        elif my == 28:
            put(img, mx, my, s2 if mx < 15 else s1)
        else:
            put(img, mx, my, s1)

    # Wet mud specular sheen & ripple around stem emergence
    hline(img, 7, 11, 26, s4)
    hline(img, 5, 7, 27, s4)
    hline(img, 11, 20, 27, s1)
    hline(img, 12, 19, 28, s3)

    # 2. Two stout bent stems rising from the shallow mud
    left_stem_rows = [
        (13, 8, [st0, st3, st2, st0]),
        (14, 8, [st0, st3, st2, st0]),
        (15, 7, [st0, st3, st2, st0]),
        (16, 7, [st0, st3, st2, st0]),
        (17, 7, [st0, st3, st2, st1, st0]),
        (18, 8, [st0, st3, st2, st0]),
        (19, 9, [st0, st3, st2, st0]),
        (20, 10, [st0, st3, st2, st0]),
        (21, 11, [st0, st2, st1, st0]),
        (22, 12, [st0, st2, st1, st0]),
        (23, 12, [st0, st2, st1, st0]),
        (24, 12, [st0, st2, st1, st0]),
        (25, 12, [st0, st2, st1, st0]),
        (26, 12, [st0, st2, st1, st0]),
    ]
    for sy, sx0, cols in left_stem_rows:
        for i, col in enumerate(cols):
            put(img, sx0 + i, sy, col)

    right_stem_rows = [
        (16, 23, [st0, st3, st2, st0]),
        (17, 23, [st0, st3, st2, st0]),
        (18, 22, [st0, st3, st2, st1, st0]),
        (19, 21, [st0, st3, st2, st0]),
        (20, 20, [st0, st3, st2, st0]),
        (21, 19, [st0, st2, st1, st0]),
        (22, 18, [st0, st2, st1, st0]),
        (23, 17, [st0, st2, st1, st0]),
        (24, 17, [st0, st2, st1, st0]),
        (25, 17, [st0, st2, st1, st0]),
        (26, 17, [st0, st2, st1, st0]),
    ]
    for sy, sx0, cols in right_stem_rows:
        for i, col in enumerate(cols):
            put(img, sx0 + i, sy, col)

    # Mud ring overlapping the very bottom of the stem roots
    hline(img, 12, 15, 27, s0)
    hline(img, 17, 20, 27, s0)

    # 3. Folded green lotus leaf across the base (y=20..26, x=5..26)
    # Main horizontal leaf blade with central front notch
    draw.polygon([(7, 22), (24, 21), (26, 23), (25, 25), (18, 26), (16, 24), (13, 26), (6, 25), (5, 23)], fill=f3)

    leaf_spans_left = {
        22: (7, 25),
        23: (5, 26),
        24: (5, 26),
        25: (6, 14),
        26: (8, 13),
    }
    leaf_spans_right = {
        21: (18, 23),
        25: (17, 25),
        26: (18, 23),
    }
    leaf_mask = set()
    for ly, (x1, x2) in leaf_spans_left.items():
        for lx in range(x1, x2 + 1):
            leaf_mask.add((lx, ly))
    for ly, (x1, x2) in leaf_spans_right.items():
        for lx in range(x1, x2 + 1):
            leaf_mask.add((lx, ly))

    for lx, ly in leaf_mask:
        is_edge = (
            (lx - 1, ly) not in leaf_mask
            or (lx + 1, ly) not in leaf_mask
            or (lx, ly - 1) not in leaf_mask
            or (lx, ly + 1) not in leaf_mask
        )
        if is_edge:
            put(img, lx, ly, f0)
        elif lx < 16:
            put(img, lx, ly, f3 if ly <= 23 else f2)
        else:
            put(img, lx, ly, f4 if ly == 22 else (f3 if ly == 23 else f2))

    # Radiating leaf veins on the open right blade
    for vx, vy, vcol in (
        (19, 23, f4), (20, 23, f4), (21, 23, f5), (22, 23, f4),
        (19, 24, f3), (21, 24, f4), (23, 24, f3),
        (23, 25, f1), (24, 25, f1),
    ):
        put(img, vx, vy, vcol)

    # Upturned folded leaf flap curling over the front-left base (y=20..23, x=6..18)
    hline(img, 9, 16, 20, f0)

    hline(img, 7, 8, 21, f0)
    hline(img, 9, 13, 21, f6)
    hline(img, 14, 16, 21, f5)
    put(img, 17, 21, f0)

    put(img, 6, 22, f0)
    hline(img, 7, 8, 22, f6)
    hline(img, 9, 15, 22, f5)
    hline(img, 16, 17, 22, f4)
    put(img, 18, 22, f0)

    hline(img, 7, 15, 23, f0)
    hline(img, 16, 18, 23, f1)
    hline(img, 8, 15, 24, f1)

    # 4. Left broad ocher lotus pod (x=3..16, y=2..12)
    # Tilted elliptical flat top (y=2..7)
    hline(img, 6, 13, 2, y0)

    hline(img, 4, 5, 3, y0)
    hline(img, 6, 10, 3, y4)
    hline(img, 11, 13, 3, y3)
    hline(img, 14, 15, 3, y0)

    put(img, 3, 4, y0)
    put(img, 4, 4, y4)
    hline(img, 5, 12, 4, y3)
    hline(img, 13, 14, 4, y2)
    put(img, 15, 4, y1)
    put(img, 16, 4, y0)

    put(img, 3, 5, y0)
    put(img, 4, 5, y4)
    hline(img, 5, 11, 5, y3)
    hline(img, 12, 14, 5, y2)
    put(img, 15, 5, y1)
    put(img, 16, 5, y0)

    put(img, 3, 6, y0)
    put(img, 4, 6, y3)
    hline(img, 5, 10, 6, y3)
    hline(img, 11, 14, 6, y2)
    put(img, 15, 6, y1)
    put(img, 16, 6, y0)

    put(img, 3, 7, y0)
    put(img, 4, 7, y3)
    hline(img, 5, 8, 7, y4)
    hline(img, 9, 12, 7, y3)
    hline(img, 13, 15, 7, y2)
    put(img, 16, 7, y0)

    # Dark seed dimples on Pod 1's tilted top
    for dx, dy, dcol in (
        (6, 4, w0), (9, 4, w0), (12, 4, y0),
        (14, 5, y0),
        (7, 6, w0), (11, 6, w0),
    ):
        put(img, dx, dy, dcol)
    for hx, hy in ((7, 5), (10, 5), (8, 6)):
        put(img, hx, hy, y4)

    # Tapered conical cup body of Pod 1 (y=8..12)
    put(img, 4, 8, y0)
    put(img, 5, 8, y3)
    put(img, 6, 8, y2)
    put(img, 7, 8, y3)
    hline(img, 8, 10, 8, y2)
    put(img, 11, 8, y1)
    put(img, 12, 8, y2)
    hline(img, 13, 14, 8, y1)
    put(img, 15, 8, y0)

    put(img, 5, 9, y0)
    hline(img, 6, 7, 9, y3)
    hline(img, 8, 10, 9, y2)
    hline(img, 11, 13, 9, y1)
    put(img, 14, 9, y0)

    put(img, 6, 10, y0)
    put(img, 7, 10, y3)
    hline(img, 8, 9, 10, y2)
    hline(img, 10, 12, 10, y1)
    put(img, 13, 10, y0)

    put(img, 7, 11, y0)
    put(img, 8, 11, y2)
    hline(img, 9, 11, 11, y1)
    put(img, 12, 11, y0)

    put(img, 8, 12, y0)
    put(img, 9, 12, y2)
    put(img, 10, 12, y1)
    put(img, 11, 12, y0)

    # 5. Right broad ocher lotus pod (x=18..29, y=6..15)
    # Tilted elliptical flat top (y=6..11)
    hline(img, 20, 26, 6, y0)

    put(img, 19, 7, y0)
    hline(img, 20, 23, 7, y4)
    hline(img, 24, 26, 7, y3)
    hline(img, 27, 28, 7, y0)

    put(img, 18, 8, y0)
    put(img, 19, 8, y4)
    hline(img, 20, 25, 8, y3)
    hline(img, 26, 27, 8, y2)
    put(img, 28, 8, y1)
    put(img, 29, 8, y0)

    put(img, 18, 9, y0)
    put(img, 19, 9, y4)
    hline(img, 20, 24, 9, y3)
    hline(img, 25, 27, 9, y2)
    put(img, 28, 9, y1)
    put(img, 29, 9, y0)

    put(img, 18, 10, y0)
    put(img, 19, 10, y3)
    hline(img, 20, 24, 10, y3)
    hline(img, 25, 27, 10, y2)
    put(img, 28, 10, y1)
    put(img, 29, 10, y0)

    put(img, 18, 11, y0)
    hline(img, 19, 20, 11, y3)
    hline(img, 21, 23, 11, y4)
    hline(img, 24, 25, 11, y3)
    hline(img, 26, 28, 11, y2)
    put(img, 29, 11, y0)

    # Dark seed dimples on Pod 2's tilted top
    for dx, dy, dcol in (
        (21, 8, w0), (24, 8, w0),
        (27, 9, y0),
        (20, 10, w0), (24, 10, w0),
    ):
        put(img, dx, dy, dcol)
    for hx, hy in ((22, 9), (25, 9)):
        put(img, hx, hy, y4)

    # Tapered conical cup body of Pod 2 (y=12..15)
    put(img, 19, 12, y0)
    put(img, 20, 12, y3)
    put(img, 21, 12, y2)
    put(img, 22, 12, y3)
    hline(img, 23, 25, 12, y2)
    hline(img, 26, 27, 12, y1)
    put(img, 28, 12, y0)

    put(img, 20, 13, y0)
    put(img, 21, 13, y3)
    hline(img, 22, 23, 13, y2)
    hline(img, 24, 26, 13, y1)
    put(img, 27, 13, y0)

    put(img, 21, 14, y0)
    put(img, 22, 14, y2)
    hline(img, 23, 25, 14, y1)
    put(img, 26, 14, y0)

    put(img, 22, 15, y0)
    put(img, 23, 15, y2)
    put(img, 24, 15, y1)
    put(img, 25, 15, y0)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB ({r}, {g}, {b}) at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Output directory argument sys.argv[1] is required.")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-tumbleweed", (32, 32), draw_tumbleweed()),
        ("fa-cushion-moss", (16, 16), draw_cushion_moss()),
        ("fa-lotus-seedheads", (32, 32), draw_lotus_seedheads()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()