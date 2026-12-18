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


def col(ramp, idx):
    return hex_to_rgba(PALETTE[ramp][idx])


ALLOWED_RGB = {
    (int(h.lstrip("#")[0:2], 16), int(h.lstrip("#")[2:4], 16), int(h.lstrip("#")[4:6], 16))
    for shades in PALETTE.values()
    for h in shades
}


def put_px(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def put_pts(img, pts, rgba):
    for x, y in pts:
        put_px(img, x, y, rgba)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: illegal RGB {(r, g, b)} at ({x}, {y})")


def draw_fallen_sunflower_fork():
    """32x16 3/4 top-down fallen diagonal sunflower stalk with two leaves and one big drooping flower head."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadows on the ground
    shadow_dark = col("ink", 0)
    shadow_mid = col("asphalt", 0)
    put_pts(
        img,
        [
            (2, 14), (3, 14), (4, 14), (5, 14), (6, 14), (7, 14),
            (10, 15), (11, 15), (12, 15), (13, 15), (14, 15),
            (20, 14), (21, 15), (22, 15), (23, 15), (24, 15), (25, 15), (26, 15), (27, 15), (28, 14),
        ],
        shadow_dark,
    )
    put_pts(
        img,
        [
            (8, 13), (9, 14), (15, 14), (15, 10), (16, 10), (17, 10), (19, 14), (29, 13),
        ],
        shadow_mid,
    )

    # 2. Upper-back broad cordate sunflower leaf (x=5..14, y=1..7)
    draw.polygon(
        [(5, 3), (7, 2), (9, 1), (12, 1), (14, 3), (14, 5), (12, 6), (8, 6), (6, 5)],
        fill=col("foliage", 4),
        outline=col("foliage", 0),
    )
    draw.polygon([(6, 3), (8, 2), (12, 2), (13, 3), (11, 4), (8, 4)], fill=col("foliage", 5))
    put_pts(img, [(8, 2), (9, 2), (10, 2), (11, 2)], col("foliage", 6))
    put_pts(img, [(7, 5), (8, 5), (9, 5), (10, 5), (11, 5)], col("foliage", 3))
    put_pts(img, [(12, 5), (13, 4)], col("foliage", 2))
    # Leaf midrib and small vein
    put_pts(img, [(6, 3), (7, 3), (8, 3), (9, 4), (10, 4), (11, 4), (12, 5)], col("moss", 5))

    # 3. Thick diagonal fallen sunflower stalk (x=2..18, y=5..13)
    stalk_tops = {
        2: 10, 3: 10,
        4: 9, 5: 9, 6: 9,
        7: 8, 8: 8, 9: 8,
        10: 7, 11: 7, 12: 7,
        13: 6, 14: 6, 15: 6,
        16: 5, 17: 5,
        18: 6,
    }
    for x, yt in stalk_tops.items():
        put_px(img, x, yt, col("foliage", 0))
        put_px(img, x, yt + 1, col("foliage", 6 if x in (5, 6, 9, 14, 15, 16) else 5))
        put_px(img, x, yt + 2, col("foliage", 4 if x % 2 == 0 else 3))
        put_px(img, x, yt + 3, col("foliage", 2 if x < 16 else 1))
        put_px(img, x, yt + 4, col("foliage", 0))

    # Small broken fork stub jutting slightly forward-down near base (honors fork without symmetry)
    put_pts(img, [(4, 13), (5, 14), (6, 14), (7, 13)], col("foliage", 0))
    put_pts(img, [(6, 12), (7, 12)], col("foliage", 3))
    put_px(img, 5, 13, col("cream", 4))

    # Pale snapped fibrous stem cross-section at lower-left forward end (x=1..4, y=10..13)
    put_pts(img, [(1, 11), (1, 12), (1, 13), (2, 10), (3, 10), (2, 14), (3, 14)], col("straw", 0))
    put_px(img, 2, 11, col("cream", 6))
    put_px(img, 3, 11, col("cream", 5))
    put_px(img, 2, 12, col("cream", 5))
    put_px(img, 3, 12, col("cream", 4))
    put_px(img, 4, 11, col("straw", 4))
    put_px(img, 2, 13, col("straw", 4))
    put_px(img, 3, 13, col("straw", 3))
    put_px(img, 4, 12, col("straw", 3))

    # 4. Lower-front broad sunflower leaf draping forward onto ground (x=8..16, y=8..14)
    draw.polygon(
        [(10, 8), (13, 8), (15, 10), (16, 13), (14, 14), (11, 14), (9, 12), (8, 10)],
        fill=col("foliage", 4),
        outline=col("foliage", 0),
    )
    draw.polygon([(10, 9), (12, 9), (13, 10), (11, 11), (9, 10)], fill=col("foliage", 5))
    put_pts(img, [(10, 9), (11, 9)], col("foliage", 6))
    put_pts(img, [(11, 13), (12, 13), (13, 13), (14, 12), (15, 12)], col("foliage", 2))
    put_px(img, 15, 13, col("foliage", 1))
    # Front leaf central vein
    put_pts(img, [(10, 9), (11, 10), (12, 11), (13, 12), (14, 13)], col("moss", 5))

    # 5. Green involucre / calyx bracts cupping the back-left of the flower head
    draw.polygon(
        [(16, 6), (18, 4), (20, 4), (20, 10), (18, 10), (16, 8)],
        fill=col("foliage", 3),
        outline=col("foliage", 0),
    )
    put_pts(img, [(18, 5), (19, 4)], col("foliage", 5))
    put_pts(img, [(17, 6), (18, 6)], col("foliage", 4))
    put_pts(img, [(17, 8), (18, 9), (19, 9)], col("foliage", 2))

    # 6. Big drooping 3/4 sunflower head on the right (x=17..30, y=1..14)
    p_out = col("yellow", 0)
    # Core petal ring silhouette before individual scalloped petals
    draw.ellipse([18, 2, 29, 13], fill=col("yellow", 4), outline=p_out)

    # Distinct pointed petals radiating around the head with scalloped notches
    petals = [
        # (polygon points, inner shade)
        ([(19, 3), (20, 1), (21, 1), (22, 3)], col("yellow", 5)),   # top-left
        ([(23, 3), (23, 1), (25, 1), (25, 3)], col("yellow", 5)),   # top-mid
        ([(26, 3), (27, 1), (28, 2), (28, 4)], col("yellow", 4)),   # top-right
        ([(28, 4), (30, 4), (30, 6), (28, 6)], col("yellow", 4)),   # upper-right
        ([(28, 8), (30, 8), (30, 10), (28, 10)], col("orange", 4)), # lower-right
        ([(26, 11), (29, 11), (28, 13), (26, 13)], col("orange", 3)), # bottom-right
        ([(23, 11), (25, 11), (25, 14), (23, 14)], col("orange", 3)), # bottom-mid drooping
        ([(19, 11), (22, 11), (21, 13), (19, 13)], col("orange", 4)), # bottom-left drooping
        ([(18, 3), (20, 3), (20, 5), (18, 4)], col("yellow", 5)),   # upper-left overlap
        ([(17, 6), (20, 6), (20, 8), (17, 7)], col("yellow", 5)),   # mid-left overlap
        ([(18, 9), (20, 9), (20, 11), (18, 10)], col("yellow", 4)), # lower-left
    ]
    for poly_pts, fill_c in petals:
        draw.polygon(poly_pts, fill=fill_c, outline=p_out)

    # Interior petal highlights (top-left light) and warm orange shading (bottom-right)
    put_pts(
        img,
        [
            (20, 2), (21, 3), (24, 2), (24, 3), (19, 4), (18, 7), (19, 7), (20, 5), (21, 4), (23, 4), (25, 4),
        ],
        col("yellow", 5),
    )
    put_pts(
        img,
        [
            (26, 3), (27, 3), (29, 5), (28, 5), (19, 10), (20, 9), (22, 4), (26, 4),
        ],
        col("yellow", 4),
    )
    put_pts(
        img,
        [
            (28, 7), (29, 9), (28, 9), (20, 12), (21, 11), (24, 12), (27, 11),
        ],
        col("yellow", 3),
    )
    put_pts(
        img,
        [
            (24, 13), (27, 12), (26, 12), (22, 12),
        ],
        col("orange", 3),
    )
    # Clean transparent notches so individual petals read sharply at 1x
    for nx, ny in [(22, 1), (26, 1), (30, 7), (26, 14), (22, 14)]:
        img.putpixel((nx, ny), (0, 0, 0, 0))
    put_pts(img, [(22, 2), (26, 2), (29, 7), (26, 13), (22, 13)], p_out)

    # Warm orange-gold inner floret ring surrounding the seed disc
    draw.ellipse([20, 4, 28, 11], fill=col("orange", 4))
    put_pts(img, [(26, 10), (27, 9), (27, 10), (25, 11), (24, 11), (23, 11)], col("orange", 3))
    put_pts(img, [(28, 8), (28, 9), (26, 11)], col("orange", 2))

    # Dark brown textured seed disc in 3/4 view (x=21..27, y=5..10)
    disc_rows = {
        5: (22, 26),
        6: (21, 27),
        7: (21, 27),
        8: (21, 27),
        9: (21, 27),
        10: (22, 26),
    }
    for y, (xl, xr) in disc_rows.items():
        for x in range(xl, xr + 1):
            is_rim = (x == xl or x == xr or y == 5 or y == 10)
            if is_rim:
                if x + y >= 33:
                    put_px(img, x, y, col("wood", 0))
                elif x + y >= 30:
                    put_px(img, x, y, col("wood", 1))
                else:
                    put_px(img, x, y, col("wood", 2))
            else:
                # Dithered seed spiral texture lit from top-left
                if (x + y) % 2 == 0:
                    put_px(img, x, y, col("wood", 5 if x + y <= 30 else 3))
                else:
                    put_px(img, x, y, col("wood", 3 if x + y <= 30 else 1))

    # Tiny golden pollen flecks on disc
    put_pts(img, [(22, 6), (25, 6), (22, 8)], col("yellow", 3))

    return img


def draw_cracked_wild_gourd():
    """32x16 3/4 top-down round pale gourd on its side with curly dry stem on top and cracked shell showing seeds."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # 1. Ground contact shadow beneath the round belly
    put_pts(img, [(x, 15) for x in range(9, 23)], col("wood", 0))
    put_pts(img, [(x, 15) for x in range(11, 21)], col("ink", 0))
    put_pts(img, [(x, 14) for x in range(7, 25)], col("wood", 0))

    # 2. Plump round pale gourd shell lying on its side (x=4..27, y=3..14)
    spans = {
        3: (10, 21),
        4: (7, 24),
        5: (6, 25),
        6: (5, 26),
        7: (4, 27),
        8: (4, 27),
        9: (4, 27),
        10: (5, 26),
        11: (5, 26),
        12: (6, 25),
        13: (8, 23),
        14: (10, 21),
    }

    inside = set()
    for y, (xl, xr) in spans.items():
        for x in range(xl, xr + 1):
            inside.add((x, y))

    for x, y in inside:
        is_outline = any((x + dx, y + dy) not in inside for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outline:
            put_px(img, x, y, col("straw", 0))
        else:
            # 3/4 spherical top-left lighting across the pale dry gourd dome
            dist = math.hypot((x - 11.2) / 9.2, (y - 5.2) / 5.0)
            if dist < 0.36:
                c = col("cream", 6)
            elif dist < 0.72:
                c = col("cream", 5)
            elif dist < 1.04:
                c = col("cream", 4)
            elif dist < 1.30:
                c = col("cream", 3)
            elif dist < 1.56:
                c = col("straw", 3)
            elif dist < 1.80:
                c = col("straw", 2)
            else:
                c = col("straw", 1)
            put_px(img, x, y, c)

    # Subtle curved gourd contour ribs and blossom-end dimple on right side to reinforce sideways 3D roundness
    put_pts(img, [(9, 5), (8, 6)], col("cream", 4))
    put_pts(img, [(7, 7), (7, 8), (8, 9)], col("cream", 3))
    put_pts(img, [(8, 10), (9, 11), (10, 12)], col("straw", 3))
    put_pts(img, [(19, 4), (21, 5)], col("cream", 3))
    put_pts(img, [(23, 6), (24, 7), (24, 8)], col("straw", 3))
    put_pts(img, [(24, 9), (23, 10), (22, 11)], col("straw", 2))
    # Dried blossom-end navel dimple on the right pole
    put_px(img, 25, 8, col("straw", 1))
    put_px(img, 25, 9, col("straw", 0))
    put_px(img, 24, 9, col("straw", 1))
    # Subtle dry rind speckles
    put_px(img, 9, 8, col("cream", 3))
    put_px(img, 20, 12, col("straw", 1))

    # 3. Short curly dry woody stem on top (x=10..16, y=0..4), with open loop hole at (13,1)-(13,2)
    # Stem base dimple rooted on upper crown
    put_pts(img, [(11, 4), (13, 4)], col("straw", 2))
    put_px(img, 12, 4, col("wood", 2))
    put_px(img, 11, 3, col("wood", 1))
    put_px(img, 12, 3, col("wood", 4))
    put_px(img, 13, 3, col("wood", 3))
    put_px(img, 14, 3, col("wood", 0))

    # Curly stem loop above the gourd
    put_pts(img, [(10, 2), (10, 1), (11, 0), (15, 0), (16, 1), (14, 2)], col("wood", 0))
    put_pts(img, [(12, 2), (12, 1), (15, 2)], col("wood", 1))
    put_pts(img, [(14, 1)], col("wood", 3))
    put_pts(img, [(11, 2), (15, 1)], col("wood", 4))
    put_pts(img, [(11, 1), (14, 0)], col("wood", 5))
    put_pts(img, [(12, 0), (13, 0)], col("cedar", 5))

    # 4. Jagged open crack across the upper-front shell exposing dark hollow interior and seeds
    # Hairline fracture tails radiating across the shell
    put_pts(img, [(9, 6), (11, 5), (23, 10), (22, 7), (17, 12)], col("straw", 1))
    put_pts(img, [(10, 6), (22, 9), (16, 11)], col("darkwood", 1))
    put_pts(img, [(11, 7), (21, 9)], col("darkwood", 0))

    # Deep dark hollow cavity (x=12..20, y=6..9)
    for x in range(13, 19):
        put_px(img, x, 6, col("darkwood", 0))
    for x in range(12, 21):
        put_px(img, x, 7, col("darkwood", 0))
        put_px(img, x, 8, col("darkwood", 0 if x in (12, 18, 20) else 1))
    for x in range(13, 20):
        put_px(img, x, 9, col("darkwood", 2 if x == 16 else 1))

    # Sharp upper shell overhang highlight & upward-facing lower broken rind thickness (3/4 depth)
    put_pts(img, [(14, 5), (15, 5)], col("cream", 6))
    put_pts(img, [(16, 5), (17, 5)], col("cream", 5))
    put_pts(img, [(13, 10), (14, 10)], col("cream", 6))
    put_pts(img, [(12, 9), (15, 10), (16, 10), (17, 10)], col("cream", 5))
    put_pts(img, [(18, 10), (19, 10), (20, 9)], col("cream", 4))

    # 5 distinct plump seeds nestled inside the dark crack cavity
    # Seed 1 (upper-left)
    put_px(img, 13, 7, col("cream", 6))
    put_px(img, 14, 7, col("yellow", 4))
    # Seed 2 (upper-middle)
    put_px(img, 16, 7, col("yellow", 5))
    put_px(img, 17, 7, col("orange", 4))
    # Seed 3 (upper-right)
    put_px(img, 19, 7, col("yellow", 5))
    put_px(img, 19, 8, col("cream", 5))
    # Seed 4 (lower-left)
    put_px(img, 14, 9, col("yellow", 5))
    put_px(img, 15, 9, col("orange", 4))
    # Seed 5 (lower-right)
    put_px(img, 17, 9, col("cream", 6))
    put_px(img, 18, 9, col("yellow", 4))

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python draw_sprites.py <output_dir>")
    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-fallen-sunflower-fork", (32, 16), draw_fallen_sunflower_fork()),
        ("fa-cracked-wild-gourd", (32, 16), draw_cracked_wild_gourd()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()