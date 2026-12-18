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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for cols in RAMPS.values() for rgba in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    lo, hi = min(x1, x2), max(x1, x2)
    for x in range(lo, hi + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    lo, hi = min(y1, y2), max(y1, y2)
    for y in range(lo, hi + 1):
        px(img, x, y, color)


def draw_row_spans(img, y, spans):
    for x1, x2, color in spans:
        hline(img, x1, x2, y, color)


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
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: illegal RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})"
                )


def build_sulfur_cone_heap():
    """32x16 px: Three squat sulfur-yellow cones on a charcoal mat, tallest at back, front cone tipped showing circular base."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    A = RAMPS["asphalt"]
    K = RAMPS["kuro"]
    Y = RAMPS["yellow"]

    # Ground contact shadow beneath the charcoal mat
    hline(img, 4, 28, 15, K[0])
    px(img, 2, 14, K[0])
    px(img, 29, 14, K[0])
    px(img, 30, 13, K[0])
    px(img, 30, 12, K[0])

    # Charcoal mat in 3/4 top-down view (top surface y=6..12, front thickness y=13..14)
    draw.polygon(
        [(5, 5), (26, 5), (29, 9), (29, 13), (27, 14), (3, 14), (1, 13), (1, 9)],
        fill=A[0],
    )
    draw.polygon(
        [(5, 6), (26, 6), (28, 9), (28, 12), (2, 12), (2, 9)],
        fill=A[2],
    )
    # Top-left lighting across mat weave
    draw.polygon([(5, 6), (16, 6), (13, 10), (2, 10), (2, 9)], fill=A[3])
    hline(img, 5, 10, 6, A[4])
    hline(img, 4, 7, 7, A[4])

    # Woven charcoal texture on top plane
    for y in range(6, 13):
        for x in range(2, 29):
            cur = img.getpixel((x, y))
            if cur in (A[2], A[3]) and (x + y * 2) % 4 == 0:
                px(img, x, y, A[3] if cur == A[2] else A[4])
            elif cur == A[2] and (x - y) % 5 == 0 and x > 18:
                px(img, x, y, A[1])

    # Mat front bevel thickness
    hline(img, 2, 14, 13, A[2])
    hline(img, 15, 28, 13, A[1])
    px(img, 1, 13, A[0])
    px(img, 29, 13, A[0])

    # Cast shadows from cones onto the mat
    draw.rectangle([19, 7, 23, 9], fill=A[1])
    hline(img, 4, 11, 11, A[1])
    hline(img, 5, 12, 12, A[0])
    hline(img, 15, 25, 13, A[0])
    hline(img, 23, 27, 11, A[1])
    hline(img, 21, 27, 12, A[1])

    # Cone 1: Tallest squat sulfur cone at the back (x=9..21, y=1..9)
    cone1_rows = {
        1: [(14, 16, Y[0])],
        2: [(13, 13, Y[0]), (14, 14, Y[5]), (15, 15, Y[4]), (16, 16, Y[3]), (17, 17, Y[0])],
        3: [(12, 12, Y[0]), (13, 13, Y[4]), (14, 14, Y[5]), (15, 15, Y[4]), (16, 16, Y[3]), (17, 17, Y[2]), (18, 18, Y[0])],
        4: [(11, 11, Y[0]), (12, 12, Y[4]), (13, 13, Y[5]), (14, 14, Y[4]), (15, 16, Y[3]), (17, 17, Y[2]), (18, 18, Y[1]), (19, 19, Y[0])],
        5: [(10, 10, Y[0]), (11, 12, Y[4]), (13, 13, Y[5]), (14, 14, Y[4]), (15, 16, Y[3]), (17, 18, Y[2]), (19, 19, Y[1]), (20, 20, Y[0])],
        6: [(10, 10, Y[0]), (11, 11, Y[3]), (12, 13, Y[4]), (14, 15, Y[3]), (16, 17, Y[2]), (18, 19, Y[1]), (20, 20, Y[0])],
        7: [(9, 9, Y[0]), (10, 10, Y[3]), (11, 12, Y[4]), (13, 14, Y[3]), (15, 17, Y[2]), (18, 20, Y[1]), (21, 21, Y[0])],
        8: [(9, 9, Y[0]), (10, 10, Y[2]), (11, 13, Y[3]), (14, 15, Y[2]), (16, 19, Y[1]), (20, 20, Y[0])],
        9: [(10, 19, Y[0])],
    }
    for y, spans in cone1_rows.items():
        draw_row_spans(img, y, spans)

    # Cone 2: Medium squat upright cone at front-left (x=2..11, y=4..11)
    cone2_rows = {
        4: [(6, 7, Y[0])],
        5: [(5, 5, Y[0]), (6, 6, Y[5]), (7, 7, Y[4]), (8, 8, Y[0])],
        6: [(4, 4, Y[0]), (5, 5, Y[4]), (6, 6, Y[5]), (7, 7, Y[3]), (8, 8, Y[2]), (9, 9, Y[0])],
        7: [(3, 3, Y[0]), (4, 4, Y[4]), (5, 5, Y[5]), (6, 6, Y[4]), (7, 7, Y[3]), (8, 8, Y[2]), (9, 9, Y[1]), (10, 10, Y[0])],
        8: [(3, 3, Y[0]), (4, 5, Y[4]), (6, 7, Y[3]), (8, 8, Y[2]), (9, 9, Y[1]), (10, 10, Y[0])],
        9: [(2, 2, Y[0]), (3, 3, Y[3]), (4, 4, Y[4]), (5, 6, Y[3]), (7, 8, Y[2]), (9, 10, Y[1]), (11, 11, Y[0])],
        10: [(3, 3, Y[0]), (4, 4, Y[2]), (5, 5, Y[3]), (6, 7, Y[2]), (8, 9, Y[1]), (10, 10, Y[0])],
        11: [(4, 9, Y[0])],
    }
    for y, spans in cone2_rows.items():
        draw_row_spans(img, y, spans)

    # Cone 3: Front tipped-over cone (x=12..26, y=6..12)
    # Shows 7x7 flat circular base at x=12..18, y=6..12 and conical barrel tapering to (26, 8..9)
    cone3_rows = {
        6: [(14, 19, Y[0])],
        7: [
            (13, 13, Y[0]),
            (14, 15, Y[3]),
            (16, 16, Y[2]),
            (17, 17, Y[4]),  # circular rim top-right
            (18, 19, Y[5]),
            (20, 20, Y[4]),
            (21, 23, Y[0]),
        ],
        8: [
            (12, 12, Y[0]),
            (13, 13, Y[3]),
            (14, 16, Y[2]),  # flat circular plane
            (17, 17, Y[1]),  # inner edge contrast along rim
            (18, 18, Y[4]),  # crisp circular rim highlight
            (19, 19, Y[5]),
            (20, 22, Y[4]),
            (23, 23, Y[3]),
            (24, 26, Y[0]),
        ],
        9: [
            (12, 12, Y[0]),
            (13, 16, Y[2]),  # flat circular plane
            (17, 17, Y[1]),
            (18, 18, Y[4]),  # crisp circular rim highlight
            (19, 22, Y[3]),
            (23, 25, Y[2]),
            (26, 26, Y[0]),
        ],
        10: [
            (12, 12, Y[0]),
            (13, 15, Y[2]),  # flat circular plane
            (16, 17, Y[1]),
            (18, 18, Y[3]),  # circular rim lower-right
            (19, 21, Y[2]),
            (22, 24, Y[1]),
            (25, 25, Y[0]),
        ],
        11: [
            (13, 13, Y[0]),
            (14, 16, Y[1]),  # shaded bottom of flat circular plane
            (17, 17, Y[3]),  # circular rim bottom-right
            (18, 21, Y[1]),
            (22, 24, Y[0]),
        ],
        12: [(14, 21, Y[0])],
    }
    for y, spans in cone3_rows.items():
        draw_row_spans(img, y, spans)

    # Subtle crystalline sulfur grain accents
    px(img, 16, 5, Y[4])
    px(img, 6, 8, Y[4])
    px(img, 21, 9, Y[4])

    return img


def build_mandrake_rootstock():
    """16x32 px: Dark green leaf fan crowning a half-exposed ochre root with bent elbows and thick forked legs on soil."""
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    F = RAMPS["foliage"]
    Y = RAMPS["yellow"]
    S = RAMPS["soil"]
    DW = RAMPS["darkwood"]

    # Ground contact shadow under soil mound
    hline(img, 4, 12, 31, DW[0])
    hline(img, 2, 13, 30, DW[0])

    # 3/4 top-down soil mound framing the half-exposed root (y=13..30, x=0..15)
    draw.polygon(
        [(3, 13), (12, 13), (14, 15), (15, 18), (15, 27), (13, 29), (11, 30), (4, 30), (2, 29), (0, 27), (0, 18), (1, 15)],
        fill=S[0],
    )
    draw.polygon(
        [(3, 14), (12, 14), (14, 18), (14, 27), (12, 28), (11, 29), (4, 29), (2, 28), (1, 27), (1, 18)],
        fill=S[1],
    )

    # Lit crumbly top-left soil clods & 3/4 mound volume (keeping deep S[0]/S[1] pocket behind root limbs)
    soil_clods = [
        (2, 14, S[3]), (3, 14, S[3]), (4, 14, S[2]),
        (1, 16, S[2]), (1, 17, S[3]), (1, 18, S[2]), (2, 18, S[2]),
        (1, 19, S[3]), (2, 19, S[2]), (1, 20, S[2]), (1, 21, S[2]),
        (1, 22, S[3]), (1, 23, S[2]), (1, 25, S[2]),
        (12, 14, S[2]), (13, 17, S[2]), (14, 19, S[2]), (14, 20, S[2]),
        (14, 23, S[2]), (3, 28, S[2]), (4, 28, S[3]), (5, 28, S[2]),
        (6, 27, S[2]), (7, 27, S[3]), (8, 28, S[2]), (9, 28, S[2]),
        (6, 29, S[2]), (7, 29, S[2]), (12, 28, S[1]),
    ]
    for cx, cy, col in soil_clods:
        px(img, cx, cy, col)

    # Dark recessed earth pocket directly surrounding the root so ochre limbs stand out sharply
    draw.rectangle([3, 15, 12, 26], fill=S[0])
    px(img, 7, 24, S[1])
    px(img, 8, 25, S[1])
    px(img, 7, 26, S[2])
    px(img, 8, 26, S[1])

    # Half-exposed ochre root: crown, bent elbows (with open elbow crooks), torso, and two thick forked legs
    root_rows = {
        11: [(5, 5, Y[0]), (6, 7, Y[4]), (8, 8, Y[3]), (9, 9, Y[2]), (10, 10, Y[0])],
        12: [(5, 5, Y[0]), (6, 6, Y[4]), (7, 8, Y[1]), (9, 9, Y[2]), (10, 10, Y[0])],
        13: [(4, 4, Y[0]), (5, 6, Y[4]), (7, 8, Y[3]), (9, 10, Y[2]), (11, 11, Y[0])],
        14: [
            (2, 2, Y[0]), (3, 3, Y[4]), (4, 4, Y[3]), (5, 5, Y[0]),
            (6, 6, Y[4]), (7, 7, Y[3]), (8, 9, Y[2]),
            (10, 10, Y[0]), (11, 11, Y[3]), (12, 12, Y[2]), (13, 13, Y[0]),
        ],
        # Bent elbows stick out at x=1..3 and x=12..14 with dark soil gap at x=4 and x=11
        15: [
            (1, 1, Y[0]), (2, 2, Y[4]), (3, 3, Y[3]),
            (5, 5, Y[0]), (6, 6, Y[3]), (7, 8, Y[1]), (9, 9, Y[2]), (10, 10, Y[0]),
            (12, 12, Y[3]), (13, 13, Y[2]), (14, 14, Y[0]),
        ],
        16: [
            (1, 1, Y[0]), (2, 2, Y[3]), (3, 3, Y[2]),
            (5, 5, Y[0]), (6, 6, Y[4]), (7, 7, Y[3]), (8, 8, Y[2]), (9, 9, Y[1]), (10, 10, Y[0]),
            (12, 12, Y[2]), (13, 13, Y[1]), (14, 14, Y[0]),
        ],
        # Forearms bend back inward to hips
        17: [
            (2, 2, Y[0]), (3, 3, Y[3]), (4, 4, Y[2]), (5, 6, Y[3]),
            (7, 8, Y[2]), (9, 9, Y[1]), (10, 11, Y[2]), (12, 12, Y[1]), (13, 13, Y[0]),
        ],
        18: [
            (3, 4, Y[0]), (5, 5, Y[4]), (6, 7, Y[1]), (8, 9, Y[2]), (10, 10, Y[1]), (11, 12, Y[0]),
        ],
        19: [
            (4, 4, Y[0]), (5, 5, Y[4]), (6, 7, Y[3]), (8, 9, Y[2]), (10, 10, Y[1]), (11, 11, Y[0]),
        ],
        # Hip fork splitting into two thick 3px-flesh legs
        20: [
            (3, 3, Y[0]), (4, 4, Y[4]), (5, 6, Y[3]), (7, 8, Y[2]), (9, 9, Y[3]), (10, 10, Y[2]), (11, 11, Y[1]), (12, 12, Y[0]),
        ],
        21: [
            (3, 3, Y[0]), (4, 4, Y[4]), (5, 5, Y[3]), (6, 6, Y[2]),
            (7, 8, Y[0]),
            (9, 9, Y[3]), (10, 10, Y[2]), (11, 11, Y[1]), (12, 12, Y[0]),
        ],
        22: [
            (3, 3, Y[0]), (4, 4, Y[4]), (5, 5, Y[3]), (6, 6, Y[2]), (7, 7, Y[0]),
            (9, 9, Y[0]), (10, 10, Y[3]), (11, 11, Y[2]), (12, 12, Y[1]), (13, 13, Y[0]),
        ],
        23: [
            (2, 2, Y[0]), (3, 3, Y[4]), (4, 4, Y[3]), (5, 5, Y[2]), (6, 6, Y[0]),
            (9, 9, Y[0]), (10, 10, Y[3]), (11, 11, Y[2]), (12, 12, Y[1]), (13, 13, Y[0]),
        ],
        24: [
            (2, 2, Y[0]), (3, 3, Y[3]), (4, 4, Y[1]), (5, 5, Y[2]), (6, 6, Y[0]),
            (9, 9, Y[0]), (10, 10, Y[3]), (11, 11, Y[1]), (12, 12, Y[1]), (13, 13, Y[0]),
        ],
        25: [
            (2, 2, Y[0]), (3, 4, Y[3]), (5, 5, Y[1]), (6, 6, Y[0]),
            (9, 9, Y[0]), (10, 10, Y[3]), (11, 11, Y[2]), (12, 12, Y[1]), (13, 13, Y[0]),
        ],
        26: [
            (2, 2, Y[0]), (3, 3, Y[3]), (4, 4, Y[2]), (5, 5, Y[0]),
            (9, 9, Y[0]), (10, 11, Y[2]), (12, 12, Y[1]), (13, 13, Y[0]),
        ],
        27: [
            (3, 3, Y[0]), (4, 4, Y[2]), (5, 5, Y[0]),
            (10, 10, Y[0]), (11, 11, Y[2]), (12, 12, Y[1]), (13, 13, Y[0]),
        ],
        28: [
            (10, 10, Y[0]), (11, 11, Y[1]), (12, 12, Y[0]),
        ],
    }
    for y, spans in root_rows.items():
        draw_row_spans(img, y, spans)

    # Small soil crumbs overlapping outer ankle tips so the root sits half-embedded in the earth
    px(img, 2, 27, S[2])
    px(img, 3, 28, S[2])
    px(img, 13, 28, S[2])

    # Fan of dark green leaves crowning the root in 3/4 top-down view (y=1..11, x=1..14)
    leaf_rows = {
        1: [(7, 9, F[0])],
        2: [
            (3, 5, F[0]),
            (6, 6, F[0]), (7, 7, F[4]), (8, 8, F[3]), (9, 9, F[2]), (10, 10, F[0]),
            (11, 12, F[0]),
        ],
        3: [
            (2, 2, F[0]), (3, 4, F[4]), (5, 5, F[3]), (6, 6, F[0]),
            (7, 7, F[4]), (8, 8, F[1]), (9, 9, F[3]), (10, 10, F[0]),
            (11, 12, F[3]), (13, 13, F[0]),
        ],
        4: [
            (2, 2, F[0]), (3, 3, F[5]), (4, 4, F[1]), (5, 5, F[3]), (6, 6, F[2]),
            (7, 7, F[3]), (8, 8, F[1]), (9, 9, F[2]), (10, 10, F[2]),
            (11, 11, F[3]), (12, 12, F[1]), (13, 13, F[2]), (14, 14, F[0]),
        ],
        5: [
            (1, 1, F[0]), (2, 3, F[4]), (4, 4, F[3]), (5, 5, F[1]), (6, 6, F[2]),
            (7, 7, F[3]), (8, 8, F[2]), (9, 9, F[1]), (10, 10, F[3]),
            (11, 11, F[2]), (12, 13, F[2]), (14, 14, F[0]),
        ],
        6: [
            (1, 1, F[0]), (2, 3, F[4]), (4, 5, F[3]), (6, 6, F[0]),
            (7, 8, F[4]), (9, 9, F[0]),
            (10, 11, F[3]), (12, 13, F[2]), (14, 14, F[0]),
        ],
        7: [
            (1, 1, F[0]), (2, 2, F[3]), (3, 4, F[1]), (5, 5, F[3]), (6, 6, F[4]),
            (7, 7, F[4]), (8, 8, F[1]), (9, 9, F[3]),
            (10, 10, F[2]), (11, 12, F[1]), (13, 13, F[2]), (14, 14, F[0]),
        ],
        8: [
            (1, 1, F[0]), (2, 4, F[3]), (5, 5, F[2]), (6, 6, F[3]),
            (7, 7, F[3]), (8, 8, F[1]), (9, 9, F[2]),
            (10, 10, F[1]), (11, 13, F[2]), (14, 14, F[0]),
        ],
        9: [
            (2, 3, F[0]), (4, 5, F[2]), (6, 6, F[0]),
            (7, 7, F[3]), (8, 8, F[2]), (9, 9, F[0]),
            (10, 11, F[1]), (12, 13, F[0]),
        ],
        10: [
            (4, 5, F[0]), (6, 6, F[0]), (7, 8, F[2]), (9, 9, F[0]), (10, 11, F[0]),
        ],
        11: [
            (7, 8, F[0]),
        ],
    }
    for y, spans in leaf_rows.items():
        draw_row_spans(img, y, spans)

    return img


def draw_poppy_pod(img, cx, top_y):
    """Draws an 11x14 sage-green poppy seed head with a 3/4 flat scalloped crown and deep vertical face crease."""
    M = RAMPS["midori"]

    pod_rows = {
        # Scalloped back crown edge (3 distinct lobes)
        0: [(-3, -2, M[0]), (0, 0, M[0]), (2, 3, M[0])],
        1: [
            (-4, -4, M[0]), (-3, -2, M[6]), (-1, -1, M[0]),
            (0, 0, M[6]), (1, 1, M[0]), (2, 2, M[5]), (3, 3, M[4]), (4, 4, M[0]),
        ],
        # Flat crown top surface (~36% of pod height) with central stigmatic hub and radial spokes
        2: [
            (-5, -5, M[0]), (-4, -4, M[7]), (-3, -3, M[6]), (-2, -2, M[5]), (-1, -1, M[6]),
            (0, 0, M[1]),
            (1, 1, M[5]), (2, 2, M[4]), (3, 3, M[5]), (4, 4, M[4]), (5, 5, M[0]),
        ],
        3: [
            (-5, -5, M[0]), (-4, -3, M[6]), (-2, -2, M[5]), (-1, -1, M[4]),
            (0, 0, M[5]),
            (1, 1, M[3]), (2, 3, M[4]), (4, 4, M[3]), (5, 5, M[0]),
        ],
        # Overhanging front scalloped crown rim (lobes at -3..-2, 0, +2..+3 with dark notches at -1, +1)
        4: [
            (-4, -4, M[0]), (-3, -3, M[6]), (-2, -2, M[5]), (-1, -1, M[1]),
            (0, 0, M[5]),
            (1, 1, M[1]), (2, 2, M[4]), (3, 3, M[3]), (4, 4, M[0]),
        ],
        # Constricted neck under crown overhang
        5: [
            (-4, -4, M[0]), (-3, -3, M[2]), (-2, -2, M[1]), (-1, -1, M[2]),
            (0, 3, M[1]), (4, 4, M[0]),
        ],
        # Swelling fist-sized capsule body with deep vertical crease down center (dx=0)
        # Left of crease turns away from light (M[3]); crease is deep M[0]/M[1]; right lip catches top-left light (M[6]/M[5])
        6: [
            (-5, -5, M[0]), (-4, -4, M[5]), (-3, -2, M[6]), (-1, -1, M[3]),
            (0, 0, M[1]),
            (1, 1, M[6]), (2, 2, M[4]), (3, 3, M[3]), (4, 4, M[2]), (5, 5, M[0]),
        ],
        7: [
            (-5, -5, M[0]), (-4, -4, M[5]), (-3, -3, M[7]), (-2, -2, M[6]), (-1, -1, M[3]),
            (0, 0, M[0]),
            (1, 1, M[6]), (2, 2, M[5]), (3, 3, M[3]), (4, 4, M[2]), (5, 5, M[0]),
        ],
        8: [
            (-5, -5, M[0]), (-4, -4, M[5]), (-3, -2, M[6]), (-1, -1, M[3]),
            (0, 0, M[0]),
            (1, 1, M[6]), (2, 2, M[4]), (3, 3, M[3]), (4, 4, M[2]), (5, 5, M[0]),
        ],
        9: [
            (-5, -5, M[0]), (-4, -4, M[4]), (-3, -3, M[6]), (-2, -2, M[5]), (-1, -1, M[3]),
            (0, 0, M[0]),
            (1, 1, M[5]), (2, 2, M[4]), (3, 3, M[3]), (4, 4, M[1]), (5, 5, M[0]),
        ],
        10: [
            (-5, -5, M[0]), (-4, -4, M[4]), (-3, -2, M[5]), (-1, -1, M[2]),
            (0, 0, M[1]),
            (1, 1, M[5]), (2, 2, M[3]), (3, 3, M[2]), (4, 4, M[1]), (5, 5, M[0]),
        ],
        11: [
            (-4, -4, M[0]), (-3, -3, M[4]), (-2, -2, M[3]), (-1, -1, M[2]),
            (0, 0, M[1]),
            (1, 1, M[4]), (2, 2, M[2]), (3, 3, M[1]), (4, 4, M[0]),
        ],
        # Basal capsule ring above stem
        12: [
            (-3, -3, M[0]), (-2, -1, M[2]), (0, 0, M[1]), (1, 1, M[2]), (2, 2, M[1]), (3, 3, M[0]),
        ],
        13: [(-2, 2, M[0])],
    }
    for dy, spans in pod_rows.items():
        y = top_y + dy
        for dx1, dx2, col in spans:
            hline(img, cx + dx1, cx + dx2, y, col)


def build_poppy_pod_clump():
    """32x32 px: Three fist-sized sage-green seed heads at uneven heights from a low rosette, flat scalloped crowns & deep face creases."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    M = RAMPS["midori"]
    F = RAMPS["foliage"]
    INK = RAMPS["ink"]

    # Soft ground contact shadow under the basal leaf rosette
    hline(img, 5, 26, 31, INK[0])
    hline(img, 3, 28, 30, INK[0])
    hline(img, 2, 29, 29, INK[0])

    # Back tier of the low serrated poppy leaf rosette (y=19..25, x=1..30)
    draw.polygon(
        [(11, 19), (15, 18), (20, 19), (24, 21), (29, 22), (30, 25), (27, 27), (4, 27), (1, 25), (2, 22), (7, 21)],
        fill=F[0],
    )
    draw.polygon(
        [(11, 20), (15, 19), (20, 20), (28, 23), (29, 25), (26, 26), (5, 26), (2, 25), (3, 23)],
        fill=F[2],
    )
    # Highlight upper-left back rosette lobes
    draw.polygon([(3, 23), (9, 21), (14, 20), (13, 24), (3, 25)], fill=F[3])
    hline(img, 4, 8, 22, F[4])
    hline(img, 12, 15, 20, F[3])

    # Three sage-green stems converging from the three pods into the center of the rosette (x=12..19, y=24..26)
    # Stem 1 (from back-center tallest pod cx=15, bottom y=14 down to y=25)
    for y in range(14, 26):
        px(img, 14, y, M[0])
        px(img, 15, y, M[5] if y < 20 else M[4])
        px(img, 16, y, M[3] if y < 20 else M[2])
        px(img, 17, y, M[0])

    # Stem 2 (from medium left pod cx=6, bottom y=19 curving down-right to x=12, y=25)
    stem2_pts = [(6, 19), (7, 20), (8, 21), (9, 22), (10, 23), (11, 24), (12, 25)]
    for sx, sy in stem2_pts:
        px(img, sx - 1, sy, M[0])
        px(img, sx, sy, M[5])
        px(img, sx + 1, sy, M[3])
        px(img, sx + 2, sy, M[0])

    # Stem 3 (from lowest right pod cx=25, bottom y=22 curving down-left to x=19, y=26)
    stem3_pts = [(24, 22), (23, 23), (21, 24), (20, 25), (19, 26)]
    for sx, sy in stem3_pts:
        px(img, sx - 1, sy, M[0])
        px(img, sx, sy, M[4])
        px(img, sx + 1, sy, M[2])
        px(img, sx + 2, sy, M[0])

    # Front spreading serrated leaves of the low rosette hugging the ground (y=23..30)
    # Left spreading jagged leaf
    left_leaf = {
        23: [(2, 4, F[0]), (6, 8, F[0])],
        24: [(1, 1, F[0]), (2, 4, F[4]), (5, 5, F[0]), (6, 8, F[3]), (9, 10, F[0])],
        25: [(1, 1, F[0]), (2, 5, F[3]), (6, 6, F[1]), (7, 10, F[3]), (11, 12, F[2]), (13, 13, F[0])],
        26: [(2, 2, F[0]), (3, 7, F[3]), (8, 9, F[1]), (10, 12, F[2])],
        27: [(3, 4, F[0]), (5, 5, F[0]), (6, 9, F[2]), (10, 11, F[1])],
        28: [(5, 9, F[0])],
    }
    for y, spans in left_leaf.items():
        draw_row_spans(img, y, spans)

    # Right spreading jagged leaf
    right_leaf = {
        24: [(23, 24, F[0]), (26, 29, F[0])],
        25: [(20, 20, F[0]), (21, 24, F[3]), (25, 25, F[0]), (26, 29, F[2]), (30, 30, F[0])],
        26: [(19, 21, F[2]), (22, 24, F[1]), (25, 29, F[2]), (30, 30, F[0])],
        27: [(20, 22, F[1]), (23, 27, F[2]), (28, 29, F[0])],
        28: [(21, 26, F[1]), (27, 27, F[0])],
        29: [(22, 26, F[0])],
    }
    for y, spans in right_leaf.items():
        draw_row_spans(img, y, spans)

    # Front-left and front-right overlapping rosette blades crowning the base of the clump
    front_rosette = {
        24: [(13, 14, F[0]), (17, 18, F[0])],
        25: [(11, 11, F[0]), (12, 14, F[4]), (15, 16, F[0]), (17, 19, F[3]), (20, 20, F[0])],
        26: [(9, 10, F[0]), (11, 14, F[3]), (15, 15, F[2]), (16, 16, F[0]), (17, 20, F[3]), (21, 22, F[0])],
        27: [(8, 8, F[0]), (9, 12, F[4]), (13, 13, F[1]), (14, 15, F[3]), (16, 16, F[0]), (17, 18, F[2]), (19, 19, F[1]), (20, 21, F[2]), (22, 22, F[0])],
        28: [(8, 8, F[0]), (9, 11, F[3]), (12, 12, F[1]), (13, 15, F[2]), (16, 16, F[0]), (17, 21, F[2]), (22, 22, F[0])],
        29: [(9, 10, F[0]), (11, 14, F[2]), (15, 17, F[0]), (18, 20, F[1]), (21, 21, F[0])],
        30: [(11, 14, F[0]), (18, 20, F[0])],
    }
    for y, spans in front_rosette.items():
        draw_row_spans(img, y, spans)

    # Draw the three fist-sized sage-green seed heads at uneven heights (back-to-front order)
    # 1. Tallest back-center pod (cx=15, top_y=1 -> x=10..20, y=1..14)
    draw_poppy_pod(img, cx=15, top_y=1)
    # 2. Medium-height front-left pod (cx=6, top_y=6 -> x=1..11, y=6..19)
    draw_poppy_pod(img, cx=6, top_y=6)
    # 3. Lowest front-right pod (cx=25, top_y=9 -> x=20..30, y=9..22)
    draw_poppy_pod(img, cx=25, top_y=9)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-sulfur-cone-heap", (32, 16), build_sulfur_cone_heap()),
        ("fa-mandrake-rootstock", (16, 32), build_mandrake_rootstock()),
        ("fa-poppy-pod-clump", (32, 32), build_poppy_pod_clump()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()