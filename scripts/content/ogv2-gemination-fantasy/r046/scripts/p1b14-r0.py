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


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def px_many(img, coords, color):
    for x, y in coords:
        px(img, x, y, color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def apply_4_outline(img, mask_coords, outline_color, allowed_targets=None):
    w, h = img.size
    for x, y in mask_coords:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in mask_coords:
                if allowed_targets is None or img.getpixel((nx, ny)) in allowed_targets:
                    img.putpixel((nx, ny), outline_color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel {idx}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(f"{sprite_id}: out-of-palette RGB {(r, g, b)} at pixel {idx}")


def draw_lichen_split_flint():
    """16x16 px: Squat flint nodule resting on chalky white rind with one large
    glossy charcoal fracture angled upward across the front."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    conc = PAL["concrete"]
    wht = PAL["white"]
    moss = PAL["moss"]
    kuro = PAL["kuro"]

    # Soft opaque contact shadow underneath the squat nodule
    hline(img, 4, 11, 14, ink[1])
    hline(img, 5, 10, 14, ink[0])
    px_many(img, [(2, 12), (14, 12), (3, 13), (13, 13)], ink[1])
    px_many(img, [(11, 13), (12, 13)], ink[0])

    # Chalky white rind silhouette and base body
    draw.polygon([(5, 2), (10, 2), (12, 3), (13, 8), (13, 11), (11, 12), (4, 12), (2, 10), (2, 4)], fill=conc[4])

    # Lit 3/4 top-left chalky dome (25-40% height)
    hline(img, 5, 8, 2, wht[6])
    hline(img, 9, 10, 2, conc[6])
    hline(img, 3, 11, 3, wht[5])
    px_many(img, [(3, 3), (4, 3), (9, 3), (10, 3), (11, 3)], wht[6])
    px(img, 12, 3, conc[6])
    hline(img, 2, 7, 4, wht[5])
    px_many(img, [(2, 4), (3, 4), (7, 4)], wht[6])
    hline(img, 2, 6, 5, wht[5])
    px_many(img, [(2, 5), (6, 5)], wht[6])
    px_many(img, [(2, 6), (5, 6)], wht[5])
    px_many(img, [(3, 6), (4, 6)], conc[6])

    # Small crustose lichen patch on upper-left chalky dome
    px(img, 5, 3, moss[5])
    px_many(img, [(6, 3), (4, 4)], moss[4])
    px(img, 5, 4, moss[2])

    # Lower chalky white rind cushion on which the squat nodule rests
    px_many(img, [(2, 7), (4, 7)], conc[6])
    px(img, 3, 7, conc[5])
    px_many(img, [(2, 8), (13, 8)], conc[5])
    px(img, 3, 8, conc[4])
    px_many(img, [(4, 7), (4, 8), (4, 9)], wht[5])  # Crisp broken chalk cortex edge on left
    px_many(img, [(2, 9), (3, 9), (12, 9)], conc[4])
    px(img, 13, 9, conc[3])
    px_many(img, [(2, 10), (12, 10), (13, 10)], conc[2])
    px_many(img, [(3, 10), (11, 10)], conc[4])
    px_many(img, [(4, 10), (5, 10), (9, 10), (10, 10)], conc[5])
    hline(img, 3, 12, 11, conc[4])
    hline(img, 5, 8, 11, conc[6])
    px_many(img, [(3, 11), (11, 11), (12, 11)], conc[2])
    hline(img, 4, 10, 12, conc[2])
    hline(img, 5, 7, 12, conc[4])

    # Large glossy charcoal fracture angled upward across the front (from lower-left to upper-right)
    draw.polygon([(8, 4), (12, 4), (13, 5), (13, 7), (11, 9), (8, 10), (6, 10), (5, 9), (5, 7), (7, 5)], fill=kuro[1])

    # Conchoidal charcoal planes and sharp upward-angled glossy specular highlight
    px_many(img, [(8, 4), (7, 5), (6, 6), (5, 7), (5, 8), (8, 9), (7, 10), (9, 10)], kuro[1])
    px_many(img, [(9, 4), (8, 5), (12, 5), (7, 6), (11, 6), (6, 7), (9, 7), (12, 7), (6, 8), (8, 8), (12, 8), (5, 9), (7, 9), (10, 9), (6, 10), (8, 10)], kuro[2])
    px_many(img, [(12, 4), (8, 6), (10, 6), (7, 7), (11, 8), (6, 9)], kuro[4])
    px_many(img, [(10, 4), (9, 5), (11, 5), (7, 8)], kuro[5])
    px_many(img, [(9, 6), (8, 7)], kuro[6])
    px_many(img, [(11, 4), (10, 5)], kuro[7])  # Glossy charcoal flint glint
    px_many(img, [(13, 5), (12, 6), (10, 7), (13, 7), (9, 8), (11, 9)], kuro[1])
    px_many(img, [(13, 6), (11, 7), (10, 8), (9, 9)], kuro[2])

    # Material-matched dark outlines: concrete[0] for chalk rind, kuro[0] for exposed fracture rim
    rind_outline = [
        (5, 1), (6, 1), (7, 1), (8, 1), (9, 1), (10, 1),
        (3, 2), (4, 2), (11, 2), (12, 2),
        (2, 3), (13, 3),
        (1, 4), (1, 5), (1, 6), (1, 7), (1, 8), (1, 9), (1, 10),
        (14, 8), (14, 9), (14, 10),
        (2, 11), (13, 11),
        (3, 12), (11, 12), (12, 12),
        (4, 13), (5, 13), (6, 13), (7, 13), (8, 13), (9, 13), (10, 13),
    ]
    px_many(img, rind_outline, conc[0])

    fracture_outline = [(13, 4), (14, 5), (14, 6), (14, 7)]
    px_many(img, fracture_outline, kuro[0])

    return img


def draw_amber_maple_shelf():
    """32x32 px: Knee-high maple trunk bulging sideways into a rounded bark-covered burl,
    with a short leafy shoot above and a honey-colored patch of exposed wood at the front."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    ink = PAL["ink"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    fwood = PAL["floorwood"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    fol = PAL["foliage"]

    # 1. Ground contact shadow under trunk roots and overhanging burl shelf
    hline(img, 4, 17, 29, ink[1])
    hline(img, 6, 15, 29, ink[0])
    hline(img, 6, 15, 30, ink[1])
    hline(img, 8, 13, 30, ink[0])
    hline(img, 16, 28, 27, ink[1])
    hline(img, 17, 26, 27, ink[0])
    hline(img, 15, 27, 28, ink[1])
    hline(img, 16, 25, 28, ink[0])

    # 2. Build interior mask for knee-high maple trunk + sideways rounded shelf burl
    mask_wood = set()

    # Trunk 3/4 top crown
    for y in range(10, 15):
        for x in range(6, 16):
            if ((x - 10.5) / 4.8) ** 2 + ((y - 11.8) / 2.2) ** 2 <= 1.0:
                mask_wood.add((x, y))

    # Trunk body & root flares
    for y in range(12, 28):
        left_x = 6 if y < 23 else (5 if y < 25 else 4)
        right_x = 15 if y < 25 else 16
        for x in range(left_x, right_x + 1):
            mask_wood.add((x, y))
    # Root toes
    for x in range(9, 15):
        mask_wood.add((x, 28))
    mask_wood.discard((4, 25))

    # Sideways rounded bark-covered burl bulging generously to the right
    for y in range(12, 27):
        for x in range(11, 29):
            rx = 8.4 if y >= 17 else 8.0
            if ((x - 20.1) / rx) ** 2 + ((y - 18.7) / 6.9) ** 2 <= 1.0:
                mask_wood.add((x, y))

    # Shade trunk and burl in 3/4 top-down perspective (top-left light)
    for x, y in mask_wood:
        in_crown = y <= 13 and ((x - 10.5) / 4.8) ** 2 + ((y - 11.6) / 2.1) ** 2 <= 1.0
        if in_crown:
            # Top plane of knee-high trunk: weathered wood scar framed by rolled bark crown
            if 9 <= x <= 13 and 11 <= y <= 12:
                c = cedar[5] if (x + y) <= 21 else cedar[3]
            elif x <= 11 and y <= 12:
                c = wood[6] if x <= 8 else wood[5]
            else:
                c = wood[4]
        elif x >= 13 or (x >= 11 and y >= 14):
            # Rounded sideways burl: clear shelf-like top plane (y=12..17) + curved front/bottom (y=18..25)
            if y <= 17:
                d = math.hypot((x - 17.0) / 7.5, (y - 13.8) / 3.8)
                if d < 0.55:
                    c = wood[6]
                elif d < 1.05:
                    c = wood[5]
                elif d < 1.50:
                    c = wood[4]
                else:
                    c = wood[3]
            else:
                d_front = ((x - 16.0) / 11.0) + ((y - 17.0) / 7.5)
                if d_front < 0.55:
                    c = wood[4]
                elif d_front < 1.05:
                    c = wood[3]
                elif d_front < 1.50:
                    c = wood[2]
                else:
                    c = wood[1]
        else:
            # Main left trunk vertical bark face & root flare
            if x <= 7:
                c = wood[5] if y <= 18 else wood[4]
            elif x <= 10:
                c = wood[4] if y <= 16 else (wood[3] if y <= 24 else wood[2])
            else:
                c = wood[2] if y <= 22 else wood[1]
        px(img, x, y, c)

    # Gnarled burl knots, shelf brow highlights, and trunk bark fissures
    px_many(img, [(16, 13), (17, 13), (20, 14), (21, 14), (15, 15), (18, 16), (19, 16)], wood[6])
    px_many(img, [(18, 14), (22, 15), (16, 16), (24, 16), (25, 17)], wood[3])
    px_many(img, [(23, 18), (24, 18), (25, 19), (26, 20), (24, 21), (25, 22)], wood[2])
    px_many(img, [(26, 22), (27, 21), (27, 22), (25, 24), (24, 24), (23, 25)], wood[1])
    # Trunk vertical bark furrows & root definition
    px_many(img, [(8, 15), (8, 16), (8, 17), (8, 18), (9, 21), (9, 22), (9, 23), (8, 25), (8, 26)], wood[2])
    px_many(img, [(11, 14), (11, 15), (11, 16), (10, 19), (10, 20), (11, 25), (11, 26), (14, 26), (14, 27)], wood[1])
    px_many(img, [(5, 26), (6, 25), (10, 26), (10, 27)], wood[4])

    # Outline trunk and burl with wood[0]
    apply_4_outline(img, mask_wood, wood[0])

    # 3. Honey-colored patch of exposed wood at the front of the burl/trunk junction
    mask_honey = set()
    for y in range(18, 25):
        for x in range(12, 23):
            if ((x - 17.0) / 5.2) ** 2 + ((y - 21.0) / 3.3) ** 2 <= 1.0:
                mask_honey.add((x, y))

    # Outline exposed honey wood with orange[0] + overhanging dark bark brow on top-left
    apply_4_outline(img, mask_honey, orange[0])
    px_many(img, [(14, 17), (15, 17), (16, 17), (17, 17), (18, 17), (11, 19), (11, 20)], wood[1])
    px_many(img, [(15, 25), (16, 25), (17, 25), (18, 25), (22, 23)], cedar[4])  # Chipped sapwood rim

    for x, y in mask_honey:
        d = math.hypot((x - 14.5) / 5.5, (y - 19.2) / 3.8)
        if d < 0.45:
            c = orange[5]
        elif d < 0.95:
            c = orange[4]
        elif d < 1.32:
            c = orange[3]
        else:
            c = fwood[2]
        px(img, x, y, c)

    # Glossy golden-honey highlight & concentric burl wood-grain rings inside the exposed patch
    px_many(img, [(14, 19), (15, 19), (14, 20)], yellow[4])
    px(img, 14, 19, yellow[5])
    px_many(img, [(16, 19), (17, 19), (13, 20), (15, 20)], orange[5])
    px_many(img, [(17, 20), (18, 20), (19, 21), (18, 22), (16, 22), (15, 22), (14, 21)], orange[3])
    px_many(img, [(16, 20), (17, 21), (20, 20), (20, 21)], fwood[4])
    px_many(img, [(19, 23), (20, 22), (21, 21), (21, 22), (17, 23), (18, 23)], orange[2])

    # 4. Short leafy shoot sprouting above the trunk crown
    # Tender shoot stem emerging from upper-left trunk crown
    px_many(img, [(9, 7), (9, 8), (9, 9), (9, 10)], wood[5])
    px_many(img, [(10, 7), (10, 8), (10, 9), (10, 10)], wood[2])
    px_many(img, [(8, 8), (8, 9), (8, 10), (11, 8), (11, 9)], wood[0])

    # Four overlapping maple-lobed leaves forming a compact shoot
    leaf_clusters = [
        # Back-right leaf
        [(12, 5), (13, 5), (14, 5), (15, 4), (16, 5), (12, 6), (13, 6), (14, 6), (15, 6), (16, 6), (17, 6), (13, 7), (14, 7), (15, 7), (16, 7), (14, 8)],
        # Upper-left leaf
        [(4, 3), (5, 3), (6, 3), (3, 4), (4, 4), (5, 4), (6, 4), (7, 4), (8, 4), (4, 5), (5, 5), (6, 5), (7, 5), (8, 5), (5, 6), (6, 6), (7, 6)],
        # Lower-left overlapping shoot leaf
        [(5, 7), (6, 7), (7, 7), (8, 7), (4, 8), (5, 8), (6, 8), (7, 8), (8, 8), (5, 9), (6, 9), (7, 9)],
        # Top-peak 3-pointed maple leaf
        [(10, 2), (8, 3), (9, 3), (10, 3), (11, 3), (12, 3), (7, 4), (8, 4), (9, 4), (10, 4), (11, 4), (12, 4), (13, 4), (8, 5), (9, 5), (10, 5), (11, 5), (12, 5), (9, 6), (10, 6), (11, 6)],
    ]

    all_shoot_pixels = set()
    for cluster in leaf_clusters:
        c_set = set(cluster)
        # Internal leaf separation line in foliage[1]
        apply_4_outline(img, c_set, fol[1], allowed_targets=set(fol))
        xs = [p[0] for p in cluster]
        ys = [p[1] for p in cluster]
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        span_x = max(1, max_x - min_x)
        span_y = max(1, max_y - min_y)
        for lx, ly in cluster:
            rel = ((lx - min_x) / span_x) * 0.55 + ((ly - min_y) / span_y) * 0.65
            if rel < 0.28:
                col = fol[6]
            elif rel < 0.52:
                col = fol[5]
            elif rel < 0.78:
                col = fol[4]
            elif rel < 0.98:
                col = fol[3]
            else:
                col = fol[2]
            px(img, lx, ly, col)
            all_shoot_pixels.add((lx, ly))

    # Crisp leaf midrib accents and outer foliage[0] outline around the shoot leaves
    px_many(img, [(10, 4), (10, 5), (6, 5), (14, 6), (6, 8)], fol[3])
    apply_4_outline(img, all_shoot_pixels, fol[0])

    return img


def draw_trifoliate_leaf(img, mound_mask, cx, cy, orient="top", bright=True):
    """Draws a rounded three-part clover leaf centered at (cx, cy) with leaflet divisions
    and pale V-chevron accents."""
    fol = PAL["foliage"]
    if orient == "top":
        centers = [(cx, cy - 2, 2.1, 1.6), (cx - 3, cy + 1, 2.2, 1.7), (cx + 3, cy + 1, 2.2, 1.7)]
    elif orient == "left":
        centers = [(cx - 3, cy - 1, 2.1, 1.7), (cx + 1, cy - 2, 2.1, 1.6), (cx - 1, cy + 2, 2.2, 1.7)]
    elif orient == "right":
        centers = [(cx - 1, cy - 2, 2.1, 1.6), (cx + 3, cy - 1, 2.1, 1.7), (cx + 1, cy + 2, 2.2, 1.7)]
    else:  # "front"
        centers = [(cx - 3, cy - 1, 2.2, 1.7), (cx + 3, cy - 1, 2.2, 1.7), (cx, cy + 2, 2.2, 1.8)]

    for lcx, lcy, rx, ry in centers:
        leaflet = set()
        for y in range(int(lcy - ry - 1), int(lcy + ry + 2)):
            for x in range(int(lcx - rx - 1), int(lcx + rx + 2)):
                if 2 <= x <= 29 and 11 <= y <= 25:
                    if ((x - lcx) / rx) ** 2 + ((y - lcy) / ry) ** 2 <= 1.0:
                        leaflet.add((x, y))
        # Dark green separation crease around each rounded leaflet
        for x, y in leaflet:
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 2 <= nx <= 29 and 11 <= ny <= 25 and (nx, ny) not in leaflet:
                    if (nx, ny) in mound_mask:
                        px(img, nx, ny, fol[1])
        for x, y in leaflet:
            rel = ((x - (lcx - rx)) / (2.0 * rx)) * 0.5 + ((y - (lcy - ry)) / (2.0 * ry)) * 0.65
            if bright:
                if rel < 0.36:
                    c = fol[5]
                elif rel < 0.72:
                    c = fol[4]
                else:
                    c = fol[3]
            else:
                if rel < 0.34:
                    c = fol[4]
                elif rel < 0.70:
                    c = fol[3]
                else:
                    c = fol[2]
            px(img, x, y, c)
            mound_mask.add((x, y))

        # Subtle pale clover chevron mark in the center of the leaflet
        icx, icy = int(round(lcx)), int(round(lcy))
        if (icx, icy) in leaflet:
            px(img, icx, icy, fol[6] if bright else fol[5])
            if (icx - 1, icy) in leaflet and bright:
                px(img, icx - 1, icy, fol[6])

    # Central petiole hub separating the three rounded leaflets
    if 2 <= cx <= 29 and 11 <= cy <= 25:
        px(img, cx, cy, fol[0])
        mound_mask.add((cx, cy))


def draw_clover_head(img, cx, cy, rx, ry):
    """Draws a fat raspberry-pink clover head with 3/4 top-down floret dome volume,
    tufted petal texture, and pink[0] material outline."""
    pink = PAL["pink"]
    interior = set()

    iy_min = max(2, int(math.floor(cy - ry)))
    iy_max = min(29, int(math.ceil(cy + ry)))
    ix_min = max(2, int(math.floor(cx - rx - 1)))
    ix_max = min(29, int(math.ceil(cx + rx + 1)))

    for y in range(iy_min, iy_max + 1):
        dy = y - cy
        # Plump barrel-ovoid clover profile: slightly wider across lower-mid belly
        rx_eff = rx + (0.35 if dy > 0 else -0.18 * (-dy / max(1.0, ry)))
        for x in range(ix_min, ix_max + 1):
            dx = x - cx
            if (dx / rx_eff) ** 2 + (dy / (ry + 0.32)) ** 2 <= 1.0:
                interior.add((x, y))

    # Add tufted tubular floret crown bumps so silhouette reads as a clover blossom
    top_y = min(y for _, y in interior)
    icx = int(round(cx))
    if top_y >= 2:
        for tx in (icx - 2, icx, icx + 2):
            if (tx, top_y) in interior and top_y - 1 >= 2:
                interior.add((tx, top_y - 1))
            elif (tx, top_y + 1) in interior:
                interior.add((tx, top_y))

    for x, y in interior:
        nx = (x - cx) / max(1.0, rx)
        ny = (y - cy) / max(1.0, ry)
        d = math.hypot(nx + 0.45, ny + 0.48)

        if d < 0.54:
            idx = 4
        elif d < 1.00:
            idx = 3
        elif d < 1.40:
            idx = 2
        else:
            idx = 1

        # Staggered upward-pointing floret tuft texture
        parity = (x + (y & 1)) % 2
        if parity == 0:
            if d < 0.68 and ny <= 0.05:
                idx = 5
            elif d < 1.15 and nx < 0.72:
                idx = min(4, idx + 1)
        elif (y % 2 == 1) and d > 0.55:
            idx = max(1, idx - 1)

        px(img, x, y, pink[idx])

    apply_4_outline(img, interior, pink[0])


def draw_wild_red_clover_heads():
    """32x32 px: Three fat raspberry-pink clover heads rising at different heights
    above a low mound of rounded three-part leaves, with the nearest bloom projecting
    past the foliage."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    ink = PAL["ink"]
    fol = PAL["foliage"]

    # 1. Soft opaque contact shadow under the low foliage mound and projecting front bloom
    hline(img, 4, 27, 25, ink[1])
    hline(img, 6, 25, 25, ink[0])
    hline(img, 6, 25, 26, ink[1])
    hline(img, 9, 22, 26, ink[0])
    # Forward shadow under the nearest bloom projecting past the foliage
    hline(img, 10, 19, 29, ink[1])
    hline(img, 11, 18, 29, ink[0])
    hline(img, 11, 18, 30, ink[1])
    hline(img, 13, 16, 30, ink[0])

    # 2. Low mound interior dark cushion so overlapping three-part leaves have deep lush recesses
    mound_mask = set()
    for y in range(14, 24):
        for x in range(4, 28):
            if ((x - 15.5) / 12.2) ** 2 + ((y - 19.0) / 5.2) ** 2 <= 1.0:
                px(img, x, y, fol[1])
                mound_mask.add((x, y))

    # Layer rounded three-part clover leaves: back/top plane first, front skirt second
    draw_trifoliate_leaf(img, mound_mask, 8, 15, orient="top", bright=True)
    draw_trifoliate_leaf(img, mound_mask, 16, 15, orient="top", bright=True)
    draw_trifoliate_leaf(img, mound_mask, 23, 16, orient="top", bright=True)

    draw_trifoliate_leaf(img, mound_mask, 6, 19, orient="left", bright=True)
    draw_trifoliate_leaf(img, mound_mask, 25, 19, orient="right", bright=False)
    draw_trifoliate_leaf(img, mound_mask, 13, 18, orient="top", bright=True)
    draw_trifoliate_leaf(img, mound_mask, 19, 18, orient="top", bright=True)

    draw_trifoliate_leaf(img, mound_mask, 8, 21, orient="front", bright=False)
    draw_trifoliate_leaf(img, mound_mask, 22, 21, orient="front", bright=False)

    # Stems and small involucral bract leaves supporting the three blooms
    # Stem 1 -> Tallest bloom (upper-left-center)
    for y in range(10, 15):
        px(img, 10, y, fol[4])
        px(img, 11, y, fol[2])
        mound_mask.update([(10, y), (11, y)])
    px_many(img, [(8, 11), (9, 11), (12, 11), (13, 11)], fol[5])
    mound_mask.update([(8, 11), (9, 11), (12, 11), (13, 11)])

    # Stem 2 -> Medium bloom (mid-right)
    for y in range(14, 18):
        px(img, 23, y, fol[4])
        px(img, 24, y, fol[2])
        mound_mask.update([(23, y), (24, y)])
    px_many(img, [(21, 15), (22, 15), (25, 15), (26, 15)], fol[4])
    mound_mask.update([(21, 15), (22, 15), (25, 15), (26, 15)])

    # Stem 3 -> Nearest forward-leaning bloom projecting past the front foliage
    for y in range(15, 19):
        px(img, 14, y, fol[5])
        px(img, 15, y, fol[3])
        mound_mask.update([(14, y), (15, y)])
    px_many(img, [(9, 18), (10, 18), (19, 18), (20, 18)], fol[5])
    mound_mask.update([(9, 18), (10, 18), (19, 18), (20, 18)])

    # Outline entire foliage mound and stems in foliage[0]
    apply_4_outline(img, mound_mask, fol[0])

    # 3. Three fat raspberry-pink clover heads at three distinct heights
    # Head 1: Tallest (upper-left-center, y=1..11)
    draw_clover_head(img, cx=10.5, cy=6.0, rx=4.0, ry=4.0)

    # Head 2: Medium height (mid-right, y=5..15)
    draw_clover_head(img, cx=24.0, cy=10.0, rx=4.0, ry=4.0)

    # Head 3: Lowest & nearest bloom, projecting forward down to y=29 past the y=24..25 foliage edge
    draw_clover_head(img, cx=14.5, cy=23.2, rx=4.4, ry=4.8)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lichen-split-flint", (16, 16), draw_lichen_split_flint()),
        ("fa-amber-maple-shelf", (32, 32), draw_amber_maple_shelf()),
        ("fa-wild-red-clover-heads", (32, 32), draw_wild_red_clover_heads()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()