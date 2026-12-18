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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def col(ramp, idx):
    return PAL[ramp][idx]


def put_px(img, x, y, rgba):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def put_row(img, y, x_start, colors):
    for i, rgba in enumerate(colors):
        if rgba is not None:
            put_px(img, x_start + i, y, rgba)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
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
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def draw_lettuce_stump():
    """16x16: Squat cut lettuce stump rooted in soil, pale flat shoulder, tight lime-green center tuft."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow & soil mound at base (y = 10..14)
    draw.ellipse([2, 11, 13, 14], fill=col("ink", 0))
    put_px(img, 13, 14, col("ink", 1))
    draw.ellipse([1, 10, 14, 13], fill=col("soil", 2), outline=col("soil", 0))

    # Soil clod texture & top-left lighting
    put_row(img, 10, 2, [col("soil", 3), col("soil", 3)])
    put_row(img, 10, 12, [col("soil", 1), col("soil", 1)])
    put_row(img, 11, 2, [col("soil", 4), col("soil", 5), col("soil", 3)])
    put_row(img, 11, 11, [col("soil", 2), col("soil", 1), col("soil", 1)])
    put_row(img, 12, 2, [col("soil", 3), col("soil", 4), col("soil", 3), col("soil", 2)])
    put_row(img, 12, 9, [col("soil", 1), col("soil", 2), col("soil", 1), col("soil", 1), col("soil", 0)])
    put_row(img, 13, 3, [col("soil", 0), col("soil", 2), col("soil", 2), col("soil", 1), col("soil", 1),
                         col("soil", 1), col("soil", 0), col("soil", 0), col("soil", 0), col("soil", 0)])

    # 2. Squat outer ribbed lettuce stump wall (front face, y = 6..11)
    draw.polygon(
        [(2, 6), (13, 6), (13, 9), (11, 11), (4, 11), (2, 9)],
        fill=col("foliage", 3),
        outline=col("foliage", 0),
    )

    # Ribbed chopped leaf collars on front face
    put_row(img, 9, 2, [
        col("foliage", 0), col("foliage", 4), col("moss", 4), col("foliage", 4),
        col("moss", 4), col("straw", 4), col("moss", 3), col("foliage", 3),
        col("moss", 2), col("foliage", 2), col("foliage", 1), col("foliage", 0),
    ])
    put_row(img, 10, 3, [
        col("foliage", 0), col("foliage", 3), col("moss", 4), col("straw", 3),
        col("straw", 3), col("moss", 2), col("foliage", 2), col("foliage", 1),
        col("foliage", 1), col("foliage", 0),
    ])
    put_row(img, 11, 4, [
        col("foliage", 0), col("foliage", 2), col("moss", 2), col("straw", 2),
        col("foliage", 1), col("foliage", 1), col("foliage", 0), col("soil", 0),
    ])
    # Root anchor seam into soil
    put_row(img, 12, 6, [col("foliage", 0), col("foliage", 0), col("foliage", 0)])

    # 3. Pale flat cut shoulder (3/4 horizontal top plane, y = 4..8, x = 2..13)
    put_row(img, 4, 4, [
        col("foliage", 0), col("foliage", 0), col("cream", 5), col("cream", 5),
        col("cream", 4), col("cream", 4), col("foliage", 0), col("foliage", 0),
    ])
    put_row(img, 5, 3, [
        col("foliage", 0), col("cream", 6), col("cream", 5), col("cream", 5),
        col("cream", 4), col("cream", 4), col("cream", 3), col("cream", 4),
        col("cream", 3), col("foliage", 0),
    ])
    put_row(img, 6, 2, [
        col("foliage", 0), col("moss", 4), col("cream", 6), col("cream", 5),
        col("cream", 4), col("straw", 4), col("straw", 3), col("cream", 3),
        col("cream", 4), col("cream", 3), col("moss", 2), col("foliage", 0),
    ])
    put_row(img, 7, 2, [
        col("foliage", 0), col("foliage", 4), col("cream", 5), col("cream", 6),
        col("cream", 5), col("cream", 5), col("cream", 4), col("cream", 4),
        col("cream", 3), col("cream", 2), col("foliage", 2), col("foliage", 0),
    ])
    put_row(img, 8, 2, [
        col("foliage", 0), col("foliage", 4), col("moss", 4), col("cream", 4),
        col("cream", 4), col("cream", 3), col("cream", 3), col("straw", 3),
        col("cream", 2), col("moss", 2), col("foliage", 2), col("foliage", 0),
    ])

    # 4. Tight lime-green tuft rising from center of the pale shoulder (x = 5..10, y = 1..5)
    put_row(img, 1, 6, [col("foliage", 0), col("foliage", 0), col("foliage", 0), col("foliage", 0)])
    put_row(img, 2, 5, [
        col("foliage", 0), col("foliage", 6), col("foliage", 5),
        col("foliage", 6), col("foliage", 4), col("foliage", 0),
    ])
    put_row(img, 3, 5, [
        col("foliage", 0), col("foliage", 6), col("moss", 5),
        col("foliage", 5), col("foliage", 4), col("foliage", 0),
    ])
    put_row(img, 4, 5, [
        col("foliage", 1), col("foliage", 5), col("foliage", 6),
        col("foliage", 5), col("foliage", 3), col("foliage", 1),
    ])
    put_row(img, 5, 6, [
        col("foliage", 4), col("foliage", 5), col("foliage", 4), col("foliage", 2),
    ])

    return img


def draw_rosehip_standard():
    """32x32: Short single rose trunk carrying flattened dark-leaf crown with 3 plump scarlet hips below."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Grounded garden soil ring & soft opaque contact shadow (y = 26..30)
    draw.ellipse([11, 27, 24, 30], fill=col("ink", 0))
    put_px(img, 24, 28, col("ink", 1))
    put_px(img, 23, 30, col("ink", 1))

    draw.ellipse([10, 26, 23, 29], fill=col("soil", 2), outline=col("soil", 0))
    put_row(img, 27, 11, [col("soil", 4), col("soil", 4), col("soil", 3), col("moss", 2), col("soil", 3)])
    put_row(img, 27, 19, [col("soil", 2), col("soil", 1), col("soil", 1), col("soil", 1)])
    put_row(img, 28, 11, [col("soil", 3), col("soil", 3), col("soil", 2), col("soil", 2)])
    put_row(img, 28, 19, [col("soil", 1), col("soil", 1), col("soil", 0), col("soil", 0)])

    # 2. Short single rose trunk (x = 16..19, y = 13..27)
    draw.rectangle([16, 13, 19, 27], fill=col("wood", 2))
    for y in range(13, 27):
        put_px(img, 16, y, col("wood", 0))
        put_px(img, 19, y, col("wood", 0))
        if y <= 15:
            # Cast shadow directly under the dark leaf crown
            put_px(img, 17, y, col("wood", 1))
            put_px(img, 18, y, col("wood", 1))
        else:
            put_px(img, 17, y, col("wood", 4) if y not in (20, 24) else col("wood", 3))
            put_px(img, 18, y, col("wood", 2) if y not in (21, 25) else col("wood", 1))

    # Top-left bark highlights & woody rose thorns
    put_px(img, 17, 18, col("wood", 5))
    put_px(img, 17, 19, col("wood", 5))
    put_px(img, 17, 22, col("wood", 5))

    # Left thorn (y = 23..24, clear of center-left hip) & right thorn (y = 20..21)
    put_px(img, 15, 23, col("wood", 3))
    put_px(img, 15, 24, col("wood", 0))
    put_px(img, 20, 20, col("wood", 2))
    put_px(img, 20, 21, col("wood", 0))

    # Root flare into soil mound
    put_row(img, 26, 15, [
        col("wood", 0), col("wood", 3), col("wood", 4),
        col("wood", 2), col("wood", 1), col("wood", 0),
    ])
    put_row(img, 27, 15, [
        col("soil", 0), col("wood", 0), col("wood", 2),
        col("wood", 1), col("wood", 0), col("soil", 0),
    ])

    # 3. Flattened crown of overlapping dark leaf clusters (x = 1..30, y = 2..14)
    crown_mask = Image.new("L", (32, 32), 0)
    mdraw = ImageDraw.Draw(crown_mask)
    lobes = [
        [5, 2, 16, 9],
        [11, 2, 21, 8],
        [16, 3, 26, 9],
        [1, 5, 11, 13],
        [6, 6, 15, 14],
        [12, 6, 20, 13],
        [17, 6, 26, 14],
        [21, 5, 30, 13],
    ]
    for box in lobes:
        mdraw.ellipse(box, fill=255)

    # Shade crown interior in 3/4 view (top plane y = 3..7, front dark leaf clusters y = 8..13)
    for y in range(2, 15):
        for x in range(1, 31):
            if crown_mask.getpixel((x, y)) == 0:
                continue
            # Check 4-neighborhood for dark ramp outline
            is_edge = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if not (0 <= nx < 32 and 0 <= ny < 32) or crown_mask.getpixel((nx, ny)) == 0:
                    is_edge = True
                    break
            if is_edge:
                put_px(img, x, y, col("foliage", 0))
            else:
                # 3/4 top-left lighting across dark rose foliage
                light_bias = (30 - x) * 0.18 + (14 - y) * 1.0
                if y <= 5 and light_bias >= 11.2:
                    put_px(img, x, y, col("foliage", 3))
                elif y <= 8 and light_bias >= 8.2:
                    put_px(img, x, y, col("green", 2) if (x + y) % 3 == 0 else col("foliage", 2))
                elif y <= 10 and light_bias >= 5.5:
                    put_px(img, x, y, col("foliage", 2))
                else:
                    put_px(img, x, y, col("green", 1) if (x + y) % 2 == 0 else col("foliage", 1))

    # Sculpt distinct dark leaf cluster crevices & top-plane leaflet highlights
    cluster_highlights = [
        (7, 3, "foliage", 4), (8, 3, "foliage", 4), (9, 4, "green", 3), (6, 4, "green", 3),
        (13, 3, "foliage", 4), (14, 3, "foliage", 4), (15, 4, "green", 3), (12, 4, "foliage", 3),
        (19, 4, "green", 3), (20, 4, "foliage", 3), (21, 5, "foliage", 3),
        (3, 6, "foliage", 4), (4, 6, "foliage", 4), (5, 7, "green", 3), (4, 7, "foliage", 3),
        (9, 6, "foliage", 4), (10, 6, "green", 3), (11, 7, "foliage", 3),
        (15, 6, "green", 3), (16, 6, "foliage", 3), (14, 7, "foliage", 3),
        (23, 6, "foliage", 3), (24, 6, "foliage", 3), (25, 7, "green", 2),
        (8, 9, "foliage", 3), (9, 9, "green", 2),
        (14, 9, "foliage", 3), (19, 9, "green", 2),
    ]
    for hx, hy, ramp, idx in cluster_highlights:
        put_px(img, hx, hy, col(ramp, idx))

    cluster_crevices = [
        # Upper-to-lower crown cluster overlaps (separating top plane from front leaf clusters)
        (6, 8, "foliage", 1), (7, 8, "foliage", 1), (10, 8, "foliage", 0), (11, 9, "foliage", 1),
        (12, 8, "foliage", 1), (16, 8, "foliage", 0), (17, 8, "foliage", 1), (18, 9, "foliage", 1),
        (21, 8, "foliage", 0), (22, 9, "foliage", 1), (26, 9, "foliage", 1),
        # Vertical separations between hanging dark leaf clumps on front face
        (6, 11, "foliage", 0), (6, 12, "foliage", 0),
        (11, 10, "foliage", 1), (11, 11, "foliage", 0), (12, 12, "foliage", 0),
        (16, 10, "foliage", 1), (16, 11, "foliage", 0),
        (21, 10, "foliage", 1), (21, 11, "foliage", 0), (21, 12, "foliage", 0),
        (26, 11, "foliage", 0),
    ]
    for cx, cy, ramp, idx in cluster_crevices:
        put_px(img, cx, cy, col(ramp, idx))

    # 4. Three plump scarlet hips (6x7 each + stem & calyx) hanging visibly below dark leaf clusters
    def draw_plump_hip(left_x, top_y):
        # Short green pedicel stem emerging from dark leaf cluster above
        put_px(img, left_x + 2, top_y - 1, col("foliage", 2))
        put_px(img, left_x + 3, top_y - 1, col("foliage", 1))
        # Top cap with sepal attachment
        put_row(img, top_y, left_x + 1, [
            col("red", 0), col("foliage", 2), col("red", 1), col("red", 0),
        ])
        # Plump glossy scarlet body (top-left specular highlight red[5], bottom-right shade red[1..2])
        put_row(img, top_y + 1, left_x, [
            col("red", 0), col("red", 4), col("red", 5), col("red", 4), col("red", 2), col("red", 0),
        ])
        put_row(img, top_y + 2, left_x, [
            col("red", 0), col("red", 5), col("red", 5), col("red", 4), col("red", 3), col("red", 0),
        ])
        put_row(img, top_y + 3, left_x, [
            col("red", 0), col("red", 4), col("red", 4), col("red", 3), col("red", 2), col("red", 0),
        ])
        put_row(img, top_y + 4, left_x, [
            col("red", 0), col("red", 3), col("red", 3), col("red", 2), col("red", 1), col("red", 0),
        ])
        put_row(img, top_y + 5, left_x + 1, [
            col("red", 0), col("red", 2), col("red", 1), col("red", 0),
        ])
        # Dried dark calyx remnant at bottom tip of rosehip
        put_row(img, top_y + 6, left_x + 2, [col("wood", 0), col("wood", 0)])

    # Separated by clean transparent pixel columns and completely clear of single trunk (x = 16..19)
    draw_plump_hip(2, 14)   # Left scarlet hip (x = 2..7, y = 14..20)
    draw_plump_hip(9, 15)   # Inner-left scarlet hip (x = 9..14, y = 15..21)
    draw_plump_hip(22, 14)  # Right scarlet hip (x = 22..27, y = 14..20)

    return img


def draw_split_squash():
    """32x16: Butternut squash half cut-side up, long solid orange neck widening into round seed hollow at near end."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # Column-wise 3/4 profile: (top_cut_y, front_cut_rim_y, bottom_skin_y)
    # Far/left end = long solid neck; near/lower-right end = widened round bulb with seed hollow
    profile = {
        4: (4, 7, 10),
        5: (3, 7, 11),
        6: (3, 7, 11),
        7: (3, 7, 11),
        8: (3, 7, 11),
        9: (3, 7, 11),
        10: (3, 7, 11),
        11: (3, 7, 11),
        12: (3, 7, 11),
        13: (4, 7, 11),
        14: (4, 7, 11),
        15: (4, 7, 11),
        16: (3, 8, 12),
        17: (2, 8, 13),
        18: (2, 8, 13),
        19: (2, 9, 14),
        20: (2, 9, 14),
        21: (2, 9, 14),
        22: (2, 9, 14),
        23: (2, 9, 14),
        24: (2, 9, 14),
        25: (2, 9, 14),
        26: (2, 9, 14),
        27: (2, 9, 13),
        28: (3, 8, 13),
        29: (4, 8, 12),
        30: (5, 7, 10),
    }

    # 1. Soft opaque contact shadow underneath neck and near-end bulb
    for x, (_, _, bot_y) in profile.items():
        if 5 <= x <= 29:
            sh_y = bot_y + 1
            if sh_y < 16:
                shade = col("ink", 1) if x in (5, 16, 29) else col("ink", 0)
                put_px(img, x, sh_y, shade)
    put_px(img, 28, 14, col("ink", 0))
    put_px(img, 27, 14, col("ink", 0))

    # 2. Woody corky stem stub at far left end of neck (x = 1..3)
    put_px(img, 1, 5, col("wood", 0))
    put_px(img, 1, 6, col("straw", 2))
    put_px(img, 1, 7, col("wood", 0))

    put_px(img, 2, 5, col("wood", 0))
    put_px(img, 2, 6, col("straw", 3))
    put_px(img, 2, 7, col("straw", 1))
    put_px(img, 2, 8, col("wood", 0))

    put_px(img, 3, 4, col("cedar", 0))
    put_px(img, 3, 5, col("straw", 3))
    put_px(img, 3, 6, col("straw", 2))
    put_px(img, 3, 7, col("wood", 2))
    put_px(img, 3, 8, col("cedar", 2))
    put_px(img, 3, 9, col("cedar", 0))

    # 3. Draw cut-side-up top orange plane & 3/4 curved buff-tan exterior front face
    for x, (top_y, rim_y, bot_y) in profile.items():
        # Back/top outline of cut flesh
        put_px(img, x, top_y, col("orange", 0))

        # Left & right end caps
        if x in (4, 30):
            for y in range(top_y, rim_y + 1):
                put_px(img, x, y, col("orange", 0))
            for y in range(rim_y + 1, bot_y + 1):
                put_px(img, x, y, col("cedar", 0))
            continue

        # Flat cut-side-up top plane (solid vivid orange flesh)
        for y in range(top_y + 1, rim_y):
            if y == top_y + 1 and 6 <= x <= 23:
                put_px(img, x, y, col("orange", 5))
            elif x >= 28 or (x >= 26 and y >= rim_y - 1):
                put_px(img, x, y, col("orange", 3))
            else:
                put_px(img, x, y, col("orange", 4))

        # Crisp front cut edge (pale golden inner rind bevel separating top plane from front face)
        if x <= 14:
            put_px(img, x, rim_y, col("cream", 5) if x <= 10 else col("orange", 5))
        elif x <= 24:
            put_px(img, x, rim_y, col("orange", 5) if x <= 21 else col("cream", 4))
        else:
            put_px(img, x, rim_y, col("orange", 3))

        # Curved buff-tan exterior skin (front face showing 3D depth & cylindrical shading)
        skin_h = bot_y - rim_y - 1
        for i, y in enumerate(range(rim_y + 1, bot_y)):
            # Darken toward bottom curve and toward right side of near bulb
            right_shade = 1 if x >= 26 else (0 if x <= 22 else 1 if i > 0 else 0)
            if i == 0 and skin_h >= 2:
                idx = max(2, 6 - right_shade - (1 if 13 <= x <= 16 else 0))
                if 6 <= x <= 11 or 18 <= x <= 21:
                    idx = 6
                elif x <= 24:
                    idx = 5
                else:
                    idx = 3
            elif i == skin_h - 1:
                idx = 1 if x >= 23 else 2
            else:
                idx = max(1, 4 - i - right_shade + (1 if x <= 21 else 0))
            put_px(img, x, y, col("cedar", idx))

        # Bottom outline of buff-tan rind
        put_px(img, x, bot_y, col("cedar", 0))

    # Subtle longitudinal rind rib & blossom-end scar on right tip
    for x in range(7, 15):
        put_px(img, x, 9, col("cedar", 3))
    for x in range(20, 26):
        put_px(img, x, 11, col("cedar", 4))
        put_px(img, x, 12, col("cedar", 3))
    put_px(img, 30, 8, col("wood", 1))

    # Subtle moist cut-flesh highlights along solid orange neck
    put_row(img, 5, 7, [col("orange", 5), col("orange", 5), col("orange", 4), col("orange", 5)])
    put_row(img, 6, 13, [col("orange", 3), col("orange", 4), col("orange", 4)])

    # 4. Foreshortened round seed hollow at the near bulbous end (x = 20..26, y = 4..7)
    # Concave interior lighting: top-left wall recessed in shadow (orange[0..1]), bottom-right wall lit (orange[3..4])
    put_row(img, 4, 21, [
        col("orange", 1), col("orange", 0), col("orange", 1), col("orange", 1), col("orange", 2),
    ])
    put_row(img, 5, 20, [
        col("orange", 1), col("orange", 1), col("cream", 6), col("cream", 4),
        col("orange", 2), col("cream", 5), col("orange", 3),
    ])
    put_row(img, 6, 20, [
        col("orange", 1), col("cream", 5), col("orange", 2), col("orange", 2),
        col("cream", 6), col("cream", 4), col("orange", 4),
    ])
    put_row(img, 7, 21, [
        col("orange", 2), col("orange", 2), col("orange", 3), col("cream", 5), col("orange", 3),
    ])
    # Top-left light catching the front cut rim just outside the hollow
    put_row(img, 8, 21, [col("orange", 5), col("orange", 5), col("orange", 5), col("orange", 4)])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-garden-lettuce-stump", (16, 16), draw_lettuce_stump()),
        ("fa-garden-rosehip-standard", (32, 32), draw_rosehip_standard()),
        ("fa-garden-split-squash", (32, 16), draw_split_squash()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()