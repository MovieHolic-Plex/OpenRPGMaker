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


def hex_to_rgb(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def col(ramp, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


def make_layer(w, h):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def px(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def hspan(img, y, x0, x1, rgba):
    if 0 <= y < img.height:
        for x in range(max(0, x0), min(img.width - 1, x1) + 1):
            img.putpixel((x, y), rgba)


def vspan(img, x, y0, y1, rgba):
    if 0 <= x < img.width:
        for y in range(max(0, y0), min(img.height - 1, y1) + 1):
            img.putpixel((x, y), rgba)


def outline_layer(img, outline_rgba):
    w, h = img.size
    src = img.load()
    to_outline = []
    for y in range(h):
        for x in range(w):
            if src[x, y][3] == 0:
                if (
                    (x > 0 and src[x - 1, y][3] == 255)
                    or (x + 1 < w and src[x + 1, y][3] == 255)
                    or (y > 0 and src[x, y - 1][3] == 255)
                    or (y + 1 < h and src[x, y + 1][3] == 255)
                ):
                    to_outline.append((x, y))
    for x, y in to_outline:
        src[x, y] = outline_rgba


def composite_opaque(dst, src):
    w, h = dst.size
    dp = dst.load()
    sp = src.load()
    for y in range(h):
        for x in range(w):
            if sp[x, y][3] == 255:
                dp[x, y] = sp[x, y]


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    pix = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) not in palette"
                )


def draw_wild_rhubarb_parasol():
    w, h = 32, 32
    canvas, cdraw = make_layer(w, h)

    # 1. Opaque soft contact shadow at base
    cdraw.ellipse([8, 26, 26, 30], fill=col("soil", 1))
    cdraw.ellipse([10, 27, 24, 29], fill=col("soil", 0))
    px(canvas, 7, 28, col("soil", 1))
    px(canvas, 27, 28, col("soil", 1))

    # 2. Thick rhubarb/butterbur stems at different heights (aka ramp)
    stems, sdraw = make_layer(w, h)
    # Tall upper-leaf stem (left-center)
    sdraw.polygon([(11, 13), (13, 13), (14, 28), (11, 28)], fill=col("aka", 3))
    vspan(stems, 11, 16, 27, col("aka", 5))
    vspan(stems, 12, 17, 28, col("aka", 4))
    vspan(stems, 13, 15, 28, col("aka", 2))
    vspan(stems, 14, 20, 28, col("aka", 1))
    # Under-leaf cast shadow at top of tall stem
    sdraw.rectangle([11, 13, 13, 16], fill=col("aka", 1))
    px(stems, 11, 16, col("aka", 2))

    # Shorter lower-leaf stem (curving right)
    sdraw.polygon(
        [(16, 28), (18, 28), (22, 22), (22, 19), (19, 19), (16, 25)],
        fill=col("aka", 3),
    )
    for y, x_lit in [(27, 16), (26, 16), (25, 17), (24, 18), (23, 18), (22, 19)]:
        px(stems, x_lit, y, col("aka", 4))
        px(stems, x_lit + 2, y, col("aka", 1))
    sdraw.rectangle([19, 19, 22, 21], fill=col("aka", 1))

    # Basal root sheath bracts where stems meet
    hspan(stems, 28, 11, 18, col("aka", 2))
    px(stems, 12, 27, col("aka", 4))
    px(stems, 15, 27, col("aka", 2))
    px(stems, 15, 28, col("aka", 1))
    outline_layer(stems, col("aka", 0))
    composite_opaque(canvas, stems)

    # 3. Lower round butterbur leaf (right-front, shorter height)
    low_leaf, ldraw = make_layer(w, h)
    ldraw.ellipse([15, 15, 29, 23], fill=col("foliage", 4))
    # Scalloped drooping 3/4 front skirt (y: 20..24)
    hspan(low_leaf, 23, 16, 28, col("foliage", 2))
    hspan(low_leaf, 24, 17, 19, col("foliage", 1))
    hspan(low_leaf, 24, 21, 24, col("foliage", 1))
    hspan(low_leaf, 24, 26, 27, col("foliage", 1))
    hspan(low_leaf, 22, 16, 28, col("foliage", 3))
    hspan(low_leaf, 23, 17, 27, col("foliage", 2))
    px(low_leaf, 20, 23, col("foliage", 1))
    px(low_leaf, 25, 23, col("foliage", 1))
    px(low_leaf, 28, 22, col("foliage", 1))
    px(low_leaf, 29, 20, col("foliage", 2))
    px(low_leaf, 29, 21, col("foliage", 1))

    # Small kidney notch at upper-back edge of lower leaf
    px(low_leaf, 25, 15, (0, 0, 0, 0))
    px(low_leaf, 26, 15, (0, 0, 0, 0))
    px(low_leaf, 25, 16, (0, 0, 0, 0))

    # Top-plane dome lighting & radiating veins from navel (23, 18)
    ldraw.ellipse([17, 16, 23, 19], fill=col("foliage", 5))
    hspan(low_leaf, 16, 19, 22, col("foliage", 6))
    px(low_leaf, 18, 17, col("foliage", 6))
    px(low_leaf, 23, 18, col("foliage", 2))
    px(low_leaf, 24, 17, col("foliage", 3))
    # Cast shadow from upper leaf overlapping left side of lower leaf
    ldraw.polygon([(15, 16), (19, 15), (18, 20), (15, 20)], fill=col("foliage", 2))
    hspan(low_leaf, 17, 15, 17, col("foliage", 1))
    # Veins
    for vx, vy in [(20, 18), (19, 19), (22, 20), (25, 19), (27, 19), (26, 17)]:
        px(low_leaf, vx, vy, col("foliage", 3))

    outline_layer(low_leaf, col("foliage", 0))
    composite_opaque(canvas, low_leaf)

    # 4. Upper round butterbur leaf (taller, deep notch + curled pale underside)
    up_leaf, udraw = make_layer(w, h)
    udraw.ellipse([2, 2, 23, 15], fill=col("foliage", 4))
    # Broaden top-left & drooping right-front lobe
    hspan(up_leaf, 3, 5, 20, col("foliage", 4))
    hspan(up_leaf, 14, 5, 21, col("foliage", 2))
    hspan(up_leaf, 15, 7, 19, col("foliage", 1))

    # Carve deep V-notch from upper-right edge inward to navel (13, 8)
    notch_spans = [
        (2, 14, 20),
        (3, 14, 19),
        (4, 14, 18),
        (5, 13, 17),
        (6, 13, 16),
        (7, 13, 15),
    ]
    for ny, nx0, nx1 in notch_spans:
        for nx in range(nx0, nx1 + 1):
            px(up_leaf, nx, ny, (0, 0, 0, 0))

    # Top-left dome highlights on upper leaf (3/4 top plane: y 2..10)
    udraw.ellipse([3, 3, 12, 10], fill=col("foliage", 5))
    udraw.ellipse([5, 4, 10, 7], fill=col("foliage", 6))
    px(up_leaf, 4, 6, col("foliage", 6))
    px(up_leaf, 11, 5, col("foliage", 6))

    # Right lobe behind/below deep notch (top plane + drooping front face)
    hspan(up_leaf, 4, 19, 21, col("foliage", 5))
    hspan(up_leaf, 5, 18, 22, col("foliage", 4))
    hspan(up_leaf, 6, 17, 22, col("foliage", 4))
    for ry in range(9, 13):
        hspan(up_leaf, ry, 16, 23, col("foliage", 3))
    hspan(up_leaf, 12, 17, 22, col("foliage", 2))
    hspan(up_leaf, 13, 16, 22, col("foliage", 2))
    hspan(up_leaf, 14, 16, 20, col("foliage", 1))
    px(up_leaf, 23, 10, col("foliage", 2))
    px(up_leaf, 23, 11, col("foliage", 1))

    # Central navel dimple & radiating palmate veins
    px(up_leaf, 13, 8, col("foliage", 1))
    px(up_leaf, 12, 8, col("foliage", 2))
    vein_pts_mid = [
        (11, 7), (9, 6), (7, 5),
        (10, 8), (8, 8), (5, 8),
        (11, 9), (9, 10), (7, 10),
        (13, 9), (13, 10),
        (15, 8), (17, 8), (19, 7),
        (15, 9), (18, 10), (20, 11),
    ]
    for vx, vy in vein_pts_mid:
        px(up_leaf, vx, vy, col("foliage", 4))
    for vx, vy in [(11, 8), (14, 9), (16, 10), (12, 10)]:
        px(up_leaf, vx, vy, col("foliage", 3))

    # Shadow trough just behind where the front-left edge curls upward
    for cx, cy in [
        (3, 10), (4, 11), (5, 11), (6, 11), (7, 12), (8, 12),
        (9, 12), (10, 12), (11, 12), (12, 12), (13, 12), (14, 12),
    ]:
        px(up_leaf, cx, cy, col("foliage", 2))

    outline_layer(up_leaf, col("foliage", 0))
    composite_opaque(canvas, up_leaf)

    # 5. Curled front-left edge revealing pale sage underside (midori ramp)
    curl, _ = make_layer(w, h)
    curl_rows = [
        (11, 3, 5),
        (12, 3, 8),
        (13, 4, 14),
        (14, 5, 15),
        (15, 7, 14),
    ]
    for cy, cx0, cx1 in curl_rows:
        hspan(curl, cy, cx0, cx1, col("midori", 5))

    # Top rolled lip catches bright top-left light (midori 7 & 6)
    for cx, cy in [(3, 11), (4, 11), (5, 12), (6, 12), (7, 12), (8, 13), (9, 13), (10, 13)]:
        px(curl, cx, cy, col("midori", 7))
    for cx, cy in [(4, 12), (5, 11), (8, 12), (11, 13), (12, 13), (13, 13), (6, 13), (7, 13)]:
        px(curl, cx, cy, col("midori", 6))

    # Subtle underside veins & lower rolled curvature shading (midori 4 & 3)
    for cx, cy in [(6, 14), (9, 14), (12, 14), (14, 13)]:
        px(curl, cx, cy, col("midori", 4))
    hspan(curl, 15, 7, 14, col("midori", 3))
    px(curl, 5, 14, col("midori", 3))
    px(curl, 14, 14, col("midori", 3))
    px(curl, 15, 14, col("midori", 3))

    outline_layer(curl, col("midori", 0))
    # Soften inner seam where green leaf folds over into pale curl
    px(curl, 2, 10, col("foliage", 0))
    px(curl, 15, 13, col("foliage", 1))
    composite_opaque(canvas, curl)

    return canvas


def draw_forked_saguaro_crest():
    w, h = 32, 32
    canvas, cdraw = make_layer(w, h)

    # 1. Opaque desert ground contact shadow
    cdraw.ellipse([8, 26, 23, 30], fill=col("soil", 1))
    cdraw.ellipse([10, 27, 21, 29], fill=col("soil", 0))
    px(canvas, 7, 28, col("soil", 1))
    px(canvas, 24, 28, col("soil", 1))

    # 2. Narrow ribbed saguaro trunk visible below the folds (green + straw spines)
    trunk, tdraw = make_layer(w, h)
    tdraw.rectangle([12, 18, 19, 28], fill=col("green", 2))
    px(trunk, 12, 28, (0, 0, 0, 0))
    px(trunk, 19, 28, (0, 0, 0, 0))

    # Distinct vertical ribs & grooves on narrow trunk
    vspan(trunk, 12, 20, 27, col("green", 3))
    vspan(trunk, 13, 21, 28, col("green", 4))
    vspan(trunk, 14, 19, 28, col("green", 1))  # groove 1
    vspan(trunk, 15, 21, 28, col("green", 3))  # center-left rib
    vspan(trunk, 16, 19, 28, col("green", 1))  # groove 2
    vspan(trunk, 17, 21, 28, col("green", 2))  # center-right rib
    vspan(trunk, 18, 19, 28, col("green", 1))  # groove 3
    vspan(trunk, 19, 20, 27, col("green", 1))  # shaded right edge

    # Overhang cast shadow directly below the fan folds
    hspan(trunk, 20, 12, 19, col("green", 1))
    hspan(trunk, 21, 12, 14, col("green", 2))
    hspan(trunk, 21, 17, 19, col("green", 1))

    # Trunk areole spine dots
    for sx, sy, sc in [
        (13, 23, 4), (13, 26, 4),
        (15, 22, 3), (15, 25, 4), (15, 27, 3),
        (17, 23, 2), (17, 26, 3),
    ]:
        px(trunk, sx, sy, col("straw", sc))

    outline_layer(trunk, col("green", 0))
    composite_opaque(canvas, trunk)

    # 3. Rippling green fan crest with scalloped upper edge & draped folds
    fan, _ = make_layer(w, h)
    # Column-wise (y_top, y_bot, y_suture) defining 6 scallops, fork saddle, & 3D folds
    profile = {
        2:  (9, 13, 10),
        3:  (7, 15, 9),
        4:  (6, 16, 8),   # Scallop 1
        5:  (6, 17, 8),
        6:  (7, 17, 9),   # Dip
        7:  (5, 18, 8),
        8:  (3, 20, 7),   # Scallop 2 + Fold A overhang
        9:  (3, 20, 8),
        10: (4, 20, 8),
        11: (6, 19, 8),   # Dip
        12: (4, 18, 6),   # Scallop 3 + Valley B tuck
        13: (4, 18, 6),
        14: (5, 18, 7),
        15: (6, 19, 8),   # Central fork saddle
        16: (6, 19, 8),
        17: (4, 20, 9),   # Scallop 4 + Fold C overhang
        18: (3, 20, 9),
        19: (3, 20, 8),
        20: (5, 19, 8),
        21: (6, 18, 7),   # Dip + Valley D tuck
        22: (4, 18, 6),   # Scallop 5
        23: (4, 19, 6),
        24: (5, 19, 7),
        25: (7, 17, 9),   # Dip
        26: (6, 17, 8),   # Scallop 6
        27: (6, 16, 8),
        28: (7, 15, 9),
        29: (9, 13, 10),
    }

    for x, (yt, yb, ys) in profile.items():
        y_front_rim = ys + 2
        for y in range(yt, yb + 1):
            # 3/4 Top plane (above front rim)
            if y <= y_front_rim:
                if x <= 14:
                    shade = 5 if y < ys else 4
                elif x <= 22:
                    shade = 4 if y <= ys else 3
                else:
                    shade = 3 if y <= ys else 2
                px(fan, x, y, col("green", shade))
            else:
                # Front face rippling folds shaded by left-top light & fold geometry
                if x in (2, 3):
                    shade = 4
                elif x in (4, 5):
                    shade = 3 if y < yb - 1 else 2
                elif x == 6:
                    shade = 1  # pleated fold groove
                elif x in (7, 8):
                    shade = 5 if y <= y_front_rim + 2 else 4  # lit left face of Fold A
                elif x == 9:
                    shade = 3 if y < yb else 2
                elif x == 10:
                    shade = 2 if y < yb else 1
                elif x == 11:
                    shade = 1  # deep groove beside Fold A
                elif x == 12:
                    shade = 2
                elif x == 13:
                    shade = 3 if y < yb else 2  # recessed rib in Valley B
                elif x in (14, 15):
                    shade = 1 if x == 15 else 2  # central fork crease
                elif x in (16, 17):
                    shade = 4 if y < yb - 1 else 3  # lit left face of Fold C
                elif x == 18:
                    shade = 3 if y < yb else 2
                elif x == 19:
                    shade = 2 if y < yb else 1
                elif x in (20, 21):
                    shade = 1  # deep groove beside Fold C
                elif x == 22:
                    shade = 3 if y < yb - 1 else 2
                elif x == 23:
                    shade = 2
                elif x in (24, 25):
                    shade = 1 if x == 25 else 2  # right groove
                elif x == 26:
                    shade = 2
                else:
                    shade = 1  # shaded far-right curve
                px(fan, x, y, col("green", shade))

    # Bright top-left specular highlights on left-facing scallop crowns & fold shoulders
    for hx, hy in [
        (4, 6), (8, 3), (9, 3), (8, 4), (7, 9), (8, 9), (8, 10),
        (12, 4), (13, 4), (17, 4), (18, 3), (17, 10), (22, 4),
    ]:
        px(fan, hx, hy, col("green", 5))

    # Undulating woolly/spiny meristem crest suture winding across the 3/4 top plane
    for x in range(3, 29):
        ys = profile[x][2]
        if x <= 11:
            sc = 5 if x in (8, 9) else 4
        elif x <= 20:
            sc = 4 if x in (17, 18) else 3
        else:
            sc = 3 if x in (22, 23) else 2
        px(fan, x, ys, col("straw", sc))
        if x % 2 == 0 and ys + 1 <= profile[x][1]:
            px(fan, x, ys + 1, col("straw", max(1, sc - 2)))

    # Fine spine dots along the protruding vertical fold ribs
    spine_pts = [
        (4, 12, 4), (4, 15, 3),
        (8, 12, 5), (8, 15, 4), (8, 18, 4),
        (13, 11, 3), (13, 15, 3),
        (17, 12, 4), (17, 15, 4), (17, 18, 3),
        (22, 11, 3), (22, 15, 3),
        (26, 12, 2), (26, 15, 2),
    ]
    for sx, sy, sc in spine_pts:
        px(fan, sx, sy, col("straw", sc))

    # Tuck dark under-fold creases at bottom of overhanging lobes
    for ux, uy in [(8, 20), (9, 20), (10, 20), (17, 20), (18, 20), (19, 20)]:
        px(fan, ux, uy, col("green", 1))

    outline_layer(fan, col("green", 0))
    composite_opaque(canvas, fan)

    return canvas


def draw_alder_cone_spray():
    w, h = 32, 16
    canvas, _ = make_layer(w, h)

    # 1. Ground contact shadow across soil (opaque dark shades only)
    hspan(canvas, 11, 3, 9, col("soil", 1))
    hspan(canvas, 12, 2, 18, col("soil", 1))
    hspan(canvas, 12, 4, 10, col("soil", 0))
    hspan(canvas, 13, 7, 28, col("soil", 1))
    hspan(canvas, 13, 9, 25, col("soil", 0))
    hspan(canvas, 14, 9, 29, col("soil", 1))
    hspan(canvas, 14, 11, 27, col("soil", 0))
    hspan(canvas, 15, 21, 27, col("soil", 1))
    # Subtle soil crumbs beside contact shadow
    px(canvas, 5, 13, col("soil", 2))
    px(canvas, 16, 14, col("soil", 2))

    # 2. Snapped alder branch with fork (wood ramp + pale splintered cedar end)
    branch, _ = make_layer(w, h)
    # Main horizontal/slightly arched shaft from snapped left end (x=2) to fork (x=14)
    hspan(branch, 8, 4, 11, col("wood", 5))   # 3/4 top bark plane
    hspan(branch, 9, 4, 11, col("wood", 3))   # front face
    hspan(branch, 10, 4, 10, col("wood", 1))  # shaded underside
    # Slight arch into the fork at x=11..15
    hspan(branch, 7, 10, 15, col("wood", 5))
    hspan(branch, 8, 11, 15, col("wood", 3))
    hspan(branch, 9, 11, 14, col("wood", 1))
    # Upper-right twig branch extending to leaf tip (x=15..20)
    hspan(branch, 6, 15, 19, col("wood", 5))
    hspan(branch, 7, 15, 20, col("wood", 3))
    hspan(branch, 8, 17, 20, col("wood", 2))
    # Lower fork spur holding cone cluster
    px(branch, 13, 9, col("wood", 3))
    px(branch, 14, 9, col("wood", 2))

    # Bark lenticel highlights & texture
    for bx, by, bc in [(6, 8, 6), (8, 8, 6), (12, 7, 6), (16, 6, 6), (7, 9, 4), (10, 8, 4)]:
        px(branch, bx, by, col("wood", bc))

    # Jagged snapped left end exposing pale inner wood splinters
    px(branch, 2, 8, col("cedar", 6))
    px(branch, 3, 8, col("cedar", 5))
    px(branch, 3, 9, col("cedar", 4))
    px(branch, 2, 10, col("cedar", 5))
    px(branch, 3, 10, col("cedar", 3))
    px(branch, 4, 8, col("wood", 6))

    outline_layer(branch, col("wood", 0))
    composite_opaque(canvas, branch)

    # 3. Two broad green alder leaves at the right tip (foliage ramp)
    # Upper broad leaf (x: 18..30, y: 1..7)
    leaf_up, _ = make_layer(w, h)
    up_rows = [
        (2, 22, 27),
        (3, 20, 29),
        (4, 19, 29),
        (5, 20, 29),
        (6, 21, 27),
    ]
    for ly, lx0, lx1 in up_rows:
        hspan(leaf_up, ly, lx0, lx1, col("foliage", 4))
    # Serrated alder margin notches & top-left 3/4 surface lighting
    hspan(leaf_up, 2, 22, 26, col("foliage", 6))
    hspan(leaf_up, 3, 20, 27, col("foliage", 5))
    px(leaf_up, 21, 3, col("foliage", 6))
    px(leaf_up, 23, 3, col("foliage", 6))
    # Midrib & herringbone veins
    hspan(leaf_up, 4, 19, 28, col("foliage", 3))
    for vx, vy in [(22, 3), (25, 3), (23, 5), (26, 5)]:
        px(leaf_up, vx, vy, col("foliage", 3))
    # Front/lower edge depth
    hspan(leaf_up, 6, 21, 27, col("foliage", 2))
    px(leaf_up, 28, 5, col("foliage", 2))
    px(leaf_up, 29, 4, col("foliage", 3))

    outline_layer(leaf_up, col("foliage", 0))
    composite_opaque(canvas, leaf_up)

    # Lower broad leaf overlapping slightly below upper leaf (x: 19..30, y: 7..14)
    leaf_low, _ = make_layer(w, h)
    low_rows = [
        (8, 22, 27),
        (9, 20, 28),
        (10, 20, 29),
        (11, 20, 29),
        (12, 21, 28),
        (13, 23, 26),
    ]
    for ly, lx0, lx1 in low_rows:
        hspan(leaf_low, ly, lx0, lx1, col("foliage", 4))
    # Bright top-left highlight popping lower leaf cleanly in front of upper leaf
    hspan(leaf_low, 8, 22, 26, col("foliage", 6))
    hspan(leaf_low, 9, 21, 27, col("foliage", 5))
    hspan(leaf_low, 10, 21, 25, col("foliage", 5))
    px(leaf_low, 21, 9, col("foliage", 6))
    # Midrib & veins
    hspan(leaf_low, 10, 20, 28, col("foliage", 3))
    px(leaf_low, 28, 11, col("foliage", 3))
    for vx, vy in [(23, 9), (26, 9), (22, 11), (25, 11)]:
        px(leaf_low, vx, vy, col("foliage", 3))
    # 3/4 drooping front edge shading
    hspan(leaf_low, 12, 21, 28, col("foliage", 2))
    hspan(leaf_low, 13, 23, 26, col("foliage", 1))
    px(leaf_low, 29, 11, col("foliage", 2))

    outline_layer(leaf_low, col("foliage", 0))
    composite_opaque(canvas, leaf_low)

    # 4. Three dark oval alder cones clustered at the branch fork (darkwood ramp)
    # Cone 1: Upper oval cone rising above the fork (outlined -> x: 9..15, y: 1..6)
    cone1, _ = make_layer(w, h)
    for cy, cx0, cx1 in [(2, 11, 13), (3, 10, 14), (4, 10, 14), (5, 11, 13)]:
        hspan(cone1, cy, cx0, cx1, col("darkwood", 2))
    # Staggered woody scale highlights & deep crevices
    for sx, sy, sc in [
        (11, 2, 5), (13, 2, 4),
        (10, 3, 5), (12, 3, 4), (14, 3, 3),
        (11, 4, 4), (13, 4, 3),
    ]:
        px(cone1, sx, sy, col("darkwood", sc))
    for sx, sy in [(12, 5), (13, 5), (14, 4)]:
        px(cone1, sx, sy, col("darkwood", 1))
    outline_layer(cone1, col("darkwood", 0))
    composite_opaque(canvas, cone1)

    # Cone 2: Lower-left oval cone hanging below the fork (outlined -> x: 8..14, y: 8..13)
    cone2, _ = make_layer(w, h)
    for cy, cx0, cx1 in [(9, 10, 12), (10, 9, 13), (11, 9, 13), (12, 10, 12)]:
        hspan(cone2, cy, cx0, cx1, col("darkwood", 2))
    for sx, sy, sc in [
        (10, 9, 5), (12, 9, 4),
        (9, 10, 5), (11, 10, 4), (13, 10, 3),
        (10, 11, 4), (12, 11, 3),
    ]:
        px(cone2, sx, sy, col("darkwood", sc))
    for sx, sy in [(11, 12), (12, 12), (13, 11)]:
        px(cone2, sx, sy, col("darkwood", 1))
    outline_layer(cone2, col("darkwood", 0))
    composite_opaque(canvas, cone2)

    # Cone 3: Right-fork oval cone nestled in the fork crotch (outlined -> x: 14..19, y: 6..12)
    cone3, _ = make_layer(w, h)
    for cy, cx0, cx1 in [(7, 16, 17), (8, 15, 18), (9, 15, 18), (10, 15, 18), (11, 16, 17)]:
        hspan(cone3, cy, cx0, cx1, col("darkwood", 2))
    for sx, sy, sc in [
        (16, 7, 5), (17, 7, 4),
        (15, 8, 5), (17, 8, 4),
        (16, 9, 4), (18, 9, 3),
        (15, 10, 4), (17, 10, 3),
    ]:
        px(cone3, sx, sy, col("darkwood", sc))
    for sx, sy in [(18, 10), (16, 11), (17, 11)]:
        px(cone3, sx, sy, col("darkwood", 1))
    outline_layer(cone3, col("darkwood", 0))
    composite_opaque(canvas, cone3)

    # Short woody pedicel pixels tying all three cones directly into the fork (13, 7)
    px(canvas, 13, 6, col("wood", 4))
    px(canvas, 12, 8, col("wood", 4))
    px(canvas, 14, 7, col("wood", 4))

    return canvas


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wild-rhubarb-parasol", (32, 32), draw_wild_rhubarb_parasol()),
        ("fa-forked-saguaro-crest", (32, 32), draw_forked_saguaro_crest()),
        ("fa-alder-cone-spray", (32, 16), draw_alder_cone_spray()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()