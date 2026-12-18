import math
import os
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


def rgba(ramp, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


ALLOWED_RGB = {
    hex_to_rgb(c)
    for shades in PALETTE.values()
    for c in shades
}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hspan(draw, y, x0, x1, color):
    if x0 <= x1:
        draw.line([(x0, y), (x1, y)], fill=color)


def draw_leaf_cluster(img, cx, cy, leaflets):
    """Draws overlapping small shaded strawberry leaflets centered near (cx, cy)."""
    F = [rgba("foliage", i) for i in range(7)]
    for dx, dy, rx, ry, tilt in leaflets:
        lx = cx + dx
        ly = cy + dy
        for py in range(int(ly - ry - 1), int(ly + ry + 2)):
            for px in range(int(lx - rx - 1), int(lx + rx + 2)):
                nx = (px - lx) / max(0.8, rx)
                ny = (py - ly) / max(0.8, ry)
                # Slight tilt for organic leaflet orientation
                u = nx + tilt * ny
                v = ny - 0.25 * tilt * nx
                dist = u * u + v * v
                if dist <= 1.0:
                    # Top-left directional lighting across each leaflet
                    light = -0.62 * (px - cx) / max(1.5, rx * 1.6) - 0.68 * (py - cy) / max(1.5, ry * 1.6)
                    local = -0.35 * nx - 0.45 * ny
                    val = 0.55 * light + 0.45 * local
                    if val > 0.36:
                        col = F[6]
                    elif val > 0.16:
                        col = F[5]
                    elif val > -0.05:
                        col = F[4]
                    elif val > -0.26:
                        col = F[3]
                    elif val > -0.46:
                        col = F[2]
                    else:
                        col = F[1]
                    put(img, px, py, col)


def draw_strawberry_tub():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    B = [rgba("brick", i) for i in range(7)]
    S = [rgba("soil", i) for i in range(6)]
    F = [rgba("foliage", i) for i in range(7)]
    R = [rgba("red", i) for i in range(6)]
    SH_OUT = rgba("pavement", 0)
    SH_IN = rgba("ink", 0)

    # 1. Tall amphora-style terracotta jar profile (y -> (x_left, x_right))
    profile = {
        6: (11, 20),
        7: (8, 23),
        8: (7, 24),
        9: (7, 24),
        10: (7, 24),
        11: (8, 23),
        12: (9, 22),
        13: (8, 23),
        14: (8, 23),
        15: (7, 24),
        16: (7, 24),
        17: (7, 24),
        18: (7, 24),
        19: (7, 24),
        20: (7, 24),
        21: (8, 23),
        22: (8, 23),
        23: (8, 23),
        24: (9, 22),
        25: (9, 22),
        26: (10, 21),
        27: (9, 22),
        28: (9, 22),
        29: (11, 20),
    }

    for y, (xl, xr) in profile.items():
        if y in (6, 29):
            hspan(draw, y, xl, xr, B[0])
            continue
        width = max(1, xr - xl)
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                put(img, x, y, B[0])
                continue
            # Ensure continuous outline where row steps wider than adjacent row
            prev_l, prev_r = profile.get(y - 1, (xl + 2, xr - 2))
            next_l, next_r = profile.get(y + 1, (xl + 2, xr - 2))
            if x < prev_l and x < next_l:
                put(img, x, y, B[0])
                continue
            if x > prev_r and x > next_r:
                put(img, x, y, B[0])
                continue
            if y == 28 and (x <= 10 or x >= 21):
                put(img, x, y, B[0])
                continue

            u = (x - xl) / width
            # Cylindrical top-left lit terracotta shading
            if u < 0.13:
                idx = 4
            elif u < 0.36:
                idx = 6 if y <= 18 else 5
            elif u < 0.56:
                idx = 5 if y <= 20 else 4
            elif u < 0.74:
                idx = 4 if y <= 17 else 3
            elif u < 0.88:
                idx = 2
            else:
                idx = 1

            # Indented neck shadow under rolled mouth collar
            if y == 12:
                idx = max(1, idx - 2)
            elif y == 13:
                idx = max(1, idx - 1)
            # Molded ankle crease and flared foot highlight
            elif y == 26:
                idx = max(1, idx - 2)
            elif y == 27:
                idx = min(6, idx + 1) if u < 0.6 else idx

            put(img, x, y, B[idx])

    # Wheel-thrown decorative clay groove + sunlit ridge curving across belly in 3/4 view
    for x in range(8, 24):
        curve = 20 if 11 <= x <= 20 else 19
        u = (x - 7) / 17.0
        groove_idx = 2 if u < 0.55 else 1
        ridge_idx = 6 if (0.14 <= u < 0.42) else (5 if u < 0.6 else (3 if u < 0.8 else 2))
        if img.getpixel((x, curve))[3] == 255 and img.getpixel((x, curve)) != B[0]:
            put(img, x, curve, B[groove_idx])
        if img.getpixel((x, curve + 1))[3] == 255 and img.getpixel((x, curve + 1)) != B[0]:
            put(img, x, curve + 1, B[ridge_idx])

    # 2. Open 3/4 top mouth potting soil & rolled terracotta collar lip
    hspan(draw, 7, 10, 21, S[0])
    hspan(draw, 8, 9, 22, S[0])
    hspan(draw, 8, 11, 18, S[1])
    hspan(draw, 9, 10, 21, S[0])
    # Crisp rolled front terracotta rim (y=10..11)
    for x in range(8, 24):
        u = (x - 7) / 17.0
        top_idx = 5 if u < 0.12 else (6 if u < 0.48 else (5 if u < 0.68 else (4 if u < 0.82 else 2)))
        bot_idx = max(1, top_idx - 1)
        put(img, x, 10, B[top_idx])
        if 9 <= x <= 22:
            put(img, x, 11, B[bot_idx])

    # 3. Five staggered protruding sculpted terracotta planting pockets around the jar
    # Pocket 1: Upper-left side cup (x=3..9, y=14..18)
    p1_rows = [
        (14, [(3, B[0]), (4, B[6]), (5, B[6]), (6, S[0]), (7, S[0]), (8, B[3])]),
        (15, [(3, B[0]), (4, B[6]), (5, B[5]), (6, B[5]), (7, B[4]), (8, B[3]), (9, B[2])]),
        (16, [(4, B[0]), (5, B[5]), (6, B[4]), (7, B[4]), (8, B[3]), (9, B[2])]),
        (17, [(5, B[0]), (6, B[4]), (7, B[3]), (8, B[2])]),
        (18, [(6, B[0]), (7, B[1]), (8, B[1])]),
    ]
    # Pocket 2: Upper-mid-right side cup (x=22..28, y=15..19)
    p2_rows = [
        (15, [(23, B[2]), (24, S[0]), (25, S[0]), (26, B[4]), (27, B[3]), (28, B[0])]),
        (16, [(22, B[1]), (23, B[4]), (24, B[3]), (25, B[3]), (26, B[2]), (27, B[1]), (28, B[0])]),
        (17, [(22, B[1]), (23, B[3]), (24, B[2]), (25, B[2]), (26, B[1]), (27, B[0])]),
        (18, [(23, B[2]), (24, B[1]), (25, B[1]), (26, B[0])]),
        (19, [(23, B[1]), (24, B[1]), (25, B[0])]),
    ]
    # Pocket 3: Mid-front cup, staggered left of center (x=11..17, y=16..20)
    p3_rows = [
        (16, [(12, S[0]), (13, S[0]), (14, S[0]), (15, S[0]), (16, S[0])]),
        (17, [(11, B[2]), (12, B[6]), (13, B[6]), (14, B[5]), (15, B[4]), (16, B[3]), (17, B[1])]),
        (18, [(11, B[2]), (12, B[5]), (13, B[5]), (14, B[4]), (15, B[3]), (16, B[2]), (17, B[1])]),
        (19, [(12, B[2]), (13, B[4]), (14, B[3]), (15, B[2]), (16, B[1])]),
        (20, [(12, B[2]), (13, B[1]), (14, B[1]), (15, B[1]), (16, B[2])]),
    ]
    # Pocket 4: Lower-left 3/4 flank cup (x=5..11, y=21..25)
    p4_rows = [
        (21, [(5, B[0]), (6, B[6]), (7, B[5]), (8, S[0]), (9, S[0]), (10, B[3])]),
        (22, [(5, B[0]), (6, B[5]), (7, B[5]), (8, B[4]), (9, B[4]), (10, B[3]), (11, B[2])]),
        (23, [(6, B[0]), (7, B[4]), (8, B[4]), (9, B[3]), (10, B[2]), (11, B[1])]),
        (24, [(7, B[0]), (8, B[3]), (9, B[2]), (10, B[1])]),
        (25, [(8, B[0]), (9, B[1]), (10, B[1])]),
    ]
    # Pocket 5: Lower-right 3/4 flank cup (x=18..25, y=22..26)
    p5_rows = [
        (22, [(19, B[3]), (20, S[0]), (21, S[0]), (22, B[4]), (23, B[3]), (24, B[2]), (25, B[0])]),
        (23, [(18, B[2]), (19, B[4]), (20, B[3]), (21, B[3]), (22, B[2]), (23, B[2]), (24, B[1]), (25, B[0])]),
        (24, [(18, B[1]), (19, B[3]), (20, B[2]), (21, B[2]), (22, B[1]), (23, B[1]), (24, B[0])]),
        (25, [(19, B[2]), (20, B[1]), (21, B[1]), (22, B[1]), (23, B[0])]),
        (26, [(19, B[1]), (20, B[1]), (21, B[1]), (22, B[0])]),
    ]

    for rows in (p1_rows, p2_rows, p3_rows, p4_rows, p5_rows):
        for y, pixels in rows:
            for x, col in pixels:
                put(img, x, y, col)

    # 4. Foliage layer: lush top crown + 5 compact pocket strawberry plants
    foliage_layer = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Open top leafy crown (y=2..10, x=7..24) with trailing sprigs over collar
    crown_leaflets = [
        (0, -1, 4.2, 2.8, 0.0),
        (-4, 0, 3.2, 2.4, -0.3),
        (4, 0, 3.3, 2.4, 0.3),
        (-2, -2, 2.6, 2.0, -0.2),
        (2, -2, 2.6, 2.0, 0.2),
        (-6, 1, 2.3, 1.8, -0.4),
        (6, 1, 2.3, 1.8, 0.4),
        (-1, 2, 2.2, 1.7, 0.1),   # front trailing leaflet over center-left rim
        (5, 2, 1.8, 1.5, 0.2),    # small trailing leaflet on right rim
    ]
    draw_leaf_cluster(foliage_layer, 15.5, 6.0, crown_leaflets)

    # Crisp leaflet notches and internal crease accents on top crown
    put(foliage_layer, 12, 2, (0, 0, 0, 0))
    put(foliage_layer, 19, 2, (0, 0, 0, 0))
    for cx_cre, cy_cre in [(12, 6), (16, 6), (19, 7), (14, 7), (17, 5)]:
        put(foliage_layer, cx_cre, cy_cre, F[1])
    for hx, hy in [(10, 4), (13, 3), (15, 3), (8, 6)]:
        put(foliage_layer, hx, hy, F[6])

    # Small strawberry plant tufts emerging from each of the 5 staggered pockets
    # Pocket 1 tuft (upper-left)
    draw_leaf_cluster(foliage_layer, 6.0, 13.0, [
        (-1.5, 0.0, 2.0, 1.4, -0.3),
        (1.0, -0.8, 1.7, 1.3, 0.2),
    ])
    # Pocket 2 tuft (upper-mid-right)
    draw_leaf_cluster(foliage_layer, 25.2, 14.0, [
        (1.4, 0.0, 2.0, 1.4, 0.3),
        (-1.0, -0.8, 1.7, 1.3, -0.2),
    ])
    # Pocket 3 tuft (mid-front)
    draw_leaf_cluster(foliage_layer, 14.0, 15.2, [
        (-1.6, 0.0, 1.8, 1.3, -0.3),
        (0.2, -0.8, 1.8, 1.3, 0.0),
        (1.8, 0.1, 1.7, 1.2, 0.3),
    ])
    # Pocket 4 tuft (lower-left)
    draw_leaf_cluster(foliage_layer, 7.5, 19.8, [
        (-1.6, 0.2, 1.9, 1.3, -0.3),
        (0.8, -0.6, 1.7, 1.3, 0.2),
    ])
    # Pocket 5 tuft (lower-right)
    draw_leaf_cluster(foliage_layer, 21.8, 20.8, [
        (1.6, 0.2, 1.9, 1.3, 0.3),
        (-0.8, -0.6, 1.7, 1.3, -0.2),
    ])

    # Outline foliage with foliage[0] against transparency and add dark tuck shadow on clay
    for y in range(32):
        for x in range(32):
            if foliage_layer.getpixel((x, y))[3] == 0:
                has_foliage_nbr = False
                has_above_left_foliage = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= nx < 32 and 0 <= ny < 32 and foliage_layer.getpixel((nx, ny))[3] == 255:
                        has_foliage_nbr = True
                        if nx <= x and ny <= y:
                            has_above_left_foliage = True
                if has_foliage_nbr:
                    if img.getpixel((x, y))[3] == 0:
                        put(img, x, y, F[0])
                    elif has_above_left_foliage and img.getpixel((x, y)) != B[0]:
                        put(img, x, y, F[0])

    for y in range(32):
        for x in range(32):
            px = foliage_layer.getpixel((x, y))
            if px[3] == 255:
                put(img, x, y, px)

    # 5. Many tiny scattered red strawberries spilling from top & every pocket (never in a pair!)
    berry_layer = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    def place_berry(bx, by, kind):
        if kind == "drop":
            # 2x3 hanging pointed strawberry + tiny bright calyx cap
            put(img, bx, by - 1, F[5])
            put(berry_layer, bx, by, R[5])
            put(berry_layer, bx + 1, by, R[3])
            put(berry_layer, bx, by + 1, R[4])
            put(berry_layer, bx + 1, by + 1, R[2])
            put(berry_layer, bx, by + 2, R[1])
        elif kind == "small":
            # Crisp 2x2 ripe berry
            put(berry_layer, bx, by, R[5])
            put(berry_layer, bx + 1, by, R[3])
            put(berry_layer, bx, by + 1, R[4])
            put(berry_layer, bx + 1, by + 1, R[1])
        else:
            # Tiny 1x2 budding/distant red berry
            put(berry_layer, bx, by, R[4])
            put(berry_layer, bx, by + 1, R[2])

    # Staggered clusters of 5 (crown) and 3 (each pocket), every berry at an asymmetric height
    berries = [
        # Top crown (5 scattered berries at y = 5, 3, 9, 4, 7)
        (9, 5, "small"),
        (13, 3, "mini"),
        (14, 9, "drop"),
        (18, 4, "small"),
        (21, 7, "small"),
        # Pocket 1 upper-left (3 scattered berries at y = 13, 14, 11)
        (3, 13, "small"),
        (6, 14, "drop"),
        (8, 11, "mini"),
        # Pocket 2 upper-mid-right (3 scattered berries at y = 13, 15, 14)
        (24, 13, "mini"),
        (25, 15, "drop"),
        (27, 14, "small"),
        # Pocket 3 mid-front (3 scattered berries at y = 15, 16, 14)
        (11, 15, "mini"),
        (14, 16, "drop"),
        (16, 14, "small"),
        # Pocket 4 lower-left (3 scattered berries at y = 20, 21, 19)
        (4, 20, "small"),
        (7, 21, "drop"),
        (9, 19, "mini"),
        # Pocket 5 lower-right (3 scattered berries at y = 20, 22, 21)
        (20, 20, "mini"),
        (22, 22, "drop"),
        (24, 21, "small"),
    ]

    for bx, by, kind in berries:
        place_berry(bx, by, kind)

    # Material-locked red[0] outline wherever a berry overhangs transparent background
    for y in range(32):
        for x in range(32):
            if berry_layer.getpixel((x, y))[3] == 0:
                touches_berry = any(
                    0 <= nx < 32 and 0 <= ny < 32 and berry_layer.getpixel((nx, ny))[3] == 255
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                )
                if touches_berry and img.getpixel((x, y))[3] == 0:
                    put(img, x, y, R[0])

    for y in range(32):
        for x in range(32):
            px = berry_layer.getpixel((x, y))
            if px[3] == 255:
                put(img, x, y, px)

    # 6. Soft opaque ground contact shadow tucked underneath base
    shadow_spans = [
        (28, 8, 23, SH_OUT),
        (29, 7, 24, SH_OUT),
        (29, 10, 21, SH_IN),
        (30, 9, 22, SH_OUT),
        (30, 12, 19, SH_IN),
    ]
    for sy, sx0, sx1, scol in shadow_spans:
        for sx in range(sx0, sx1 + 1):
            if img.getpixel((sx, sy))[3] == 0:
                put(img, sx, sy, scol)

    return img


def draw_layered_cabbage():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    SH = rgba("pavement", 0)   # #2a2640 contact shadow
    I = rgba("ink", 0)         # #1a1226 deepest bottom outline
    O = rgba("brick", 0)       # #2e1830 dark plum outer outline
    D = rgba("pink", 0)        # #3c1c38 deep plum inner tuck crease
    P = rgba("rooftile", 1)    # #562945 dark plum shadow
    M = rgba("pink", 1)        # #6a3050 rich purple-plum midtone
    L = rgba("pink", 2)        # #984c6a lit red-cabbage purple
    H = rgba("pink", 3)        # #c47088 sunlit mauve highlight
    V = rgba("pink", 4)        # #e09aa8 pale leaf vein branch
    W = rgba("pink", 5)        # #f4c8cc brightest forked vein stem

    # 1. Contact shadow tight against the ground
    hspan(draw, 14, 3, 12, SH)
    hspan(draw, 15, 5, 10, SH)

    # 2. Broad scalloped outer leaves spread flat in a radial rosette around the head
    # Top-left outer leaf (x=0..7, y=0..3)
    hspan(draw, 0, 2, 6, O)
    draw.polygon([(1, 1), (6, 1), (5, 3), (1, 3), (0, 2)], fill=L)
    hspan(draw, 1, 2, 4, H)
    put(img, 1, 2, H)
    put(img, 6, 1, M)
    put(img, 2, 3, M)
    for ox, oy in [(1, 1), (7, 1), (0, 2), (1, 3)]:
        put(img, ox, oy, O)
    put(img, 2, 2, V)  # clear leaf vein on top-left leaf

    # Top-right outer leaf (x=8..15, y=0..3)
    hspan(draw, 0, 9, 13, O)
    draw.polygon([(9, 1), (14, 1), (15, 2), (14, 3), (11, 3)], fill=M)
    put(img, 9, 1, L)
    hspan(draw, 1, 10, 11, H)
    put(img, 11, 2, L)
    hspan(draw, 3, 12, 13, P)
    put(img, 14, 2, P)
    for ox, oy in [(8, 1), (14, 1), (15, 2), (14, 3)]:
        put(img, ox, oy, O)
    put(img, 12, 2, V)  # clear leaf vein on top-right leaf

    # Mid-left broad outer leaf (x=0..2, y=4..8) with scalloped notches at y=3 and y=8
    draw.rectangle([0, 4, 2, 7], fill=L)
    hspan(draw, 4, 1, 2, H)
    put(img, 1, 5, H)
    put(img, 2, 7, M)
    put(img, 2, 8, P)
    draw.line([(0, 4), (0, 7)], fill=O)
    put(img, 1, 8, O)
    put(img, 2, 6, W)
    put(img, 1, 6, V)  # radial vein across mid-left outer leaf

    # Mid-right broad outer leaf (x=13..15, y=4..8) with scalloped notches at y=3 and y=8
    draw.rectangle([13, 4, 15, 7], fill=M)
    put(img, 13, 4, L)
    put(img, 13, 5, L)
    put(img, 14, 7, P)
    put(img, 13, 8, P)
    draw.line([(15, 4), (15, 7)], fill=O)
    put(img, 14, 8, O)
    put(img, 13, 6, V)
    put(img, 14, 6, V)  # radial vein across mid-right outer leaf

    # Front-left broad outer leaf (x=0..4, y=9..13)
    draw.polygon([(0, 9), (3, 9), (4, 10), (3, 12), (2, 13), (0, 11)], fill=L)
    put(img, 1, 9, H)
    put(img, 1, 10, H)
    put(img, 3, 11, M)
    put(img, 3, 12, M)
    for ox, oy in [(0, 9), (0, 10), (0, 11), (1, 12), (2, 13), (3, 13)]:
        put(img, ox, oy, O)
    put(img, 3, 13, I)
    put(img, 3, 10, V)
    put(img, 2, 11, V)  # radial vein across front-left outer leaf

    # Front-right broad outer leaf (x=11..15, y=9..13)
    draw.polygon([(12, 9), (15, 9), (15, 11), (13, 13), (12, 12), (11, 10)], fill=M)
    put(img, 12, 9, L)
    put(img, 11, 10, L)
    put(img, 14, 10, P)
    put(img, 14, 11, P)
    put(img, 13, 12, P)
    for ox, oy in [(15, 9), (15, 10), (15, 11), (14, 12), (13, 13), (12, 13)]:
        put(img, ox, oy, O)
    put(img, 12, 13, I)
    put(img, 12, 10, V)
    put(img, 13, 11, V)  # radial vein across front-right outer leaf

    # Broad front-center overlapping skirt leaf (x=4..11, y=11..14)
    draw.rectangle([5, 11, 10, 13], fill=M)
    put(img, 5, 11, L)
    put(img, 6, 11, H)
    hspan(draw, 12, 5, 6, L)
    put(img, 5, 13, L)
    for py in (11, 12, 13):
        put(img, 10, py, P)
    put(img, 9, 13, P)
    # Overlap creases separating front-center leaf from front-left & front-right leaves
    for lx, rx, py, col in [(4, 11, 11, D), (4, 11, 12, P), (4, 11, 13, D)]:
        put(img, lx, py, col)
        put(img, rx, py, col)
    put(img, 5, 14, O)
    hspan(draw, 14, 6, 9, I)
    put(img, 10, 14, O)
    # Forked/branched pale vein on front-center skirt leaf
    put(img, 7, 11, W)
    put(img, 7, 12, V)
    put(img, 8, 12, V)

    # 3. Circular dark tuck crease ring separating the big round head from outer leaves
    hspan(draw, 2, 5, 8, D)
    hspan(draw, 2, 9, 10, P)
    draw.line([(3, 3), (3, 9)], fill=D)
    draw.line([(12, 4), (12, 8)], fill=D)
    put(img, 12, 5, P)
    put(img, 12, 6, P)
    put(img, 12, 7, P)
    hspan(draw, 10, 5, 7, D)
    hspan(draw, 10, 8, 9, P)
    put(img, 10, 10, D)

    # 4. Big round smooth-domed central purple cabbage head (x=4..11, y=3..9)
    head_rows = {
        3: [D, H, H, H, H, L, M, D],
        4: [H, H, H, H, L, L, M, P],
        5: [H, H, L, L, M, M, P, P],  # gentle tuck behind front head-leaf lip
        6: [L, H, H, L, L, L, M, P],  # sunlit upper lip of broad front head leaf
        7: [L, L, V, L, L, V, M, P],  # pale forked vein tips (cols 6 & 9)
        8: [M, L, V, W, V, M, P, P],  # connected fork junction (cols 6..8)
        9: [D, M, L, W, M, P, P, D],  # main pale vein stem (col 7)
    }
    for y, cols in head_rows.items():
        for dx, col in enumerate(cols):
            put(img, 4 + dx, y, col)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-garden-strawberry-tub", (32, 32), draw_strawberry_tub()),
        ("fa-garden-layered-cabbage", (16, 16), draw_layered_cabbage()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()