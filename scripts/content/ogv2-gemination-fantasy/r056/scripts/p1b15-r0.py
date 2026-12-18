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


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, y, x1, x2, color):
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def put_row(img, y, x_start, colors):
    for i, c in enumerate(colors):
        if c is not None:
            put(img, x_start + i, y, c)


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected size {(expected_w, expected_h)}, got {img.size}")
    opaque_count = 0
    for y in range(expected_h):
        for x in range(expected_w):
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
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def make_golden_cup_mushrooms():
    """32x16: Three low golden cup mushrooms with broad hollow tops, uneven scalloped rims, smallest cup in front."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    Y0, Y1, Y2, Y3, Y4, Y5 = PAL["yellow"]
    O0, O1, O2, O3, O4, O5 = PAL["orange"]
    S0, S1 = PAL["soil"][0], PAL["soil"][1]

    # Soft ground contact shadow beneath all three cups
    hline(img, 11, 2, 4, S1)
    hline(img, 11, 28, 29, S1)
    hline(img, 12, 2, 14, S0)
    put(img, 2, 12, S1)
    hline(img, 12, 17, 29, S0)
    put(img, 29, 12, S1)
    hline(img, 13, 4, 11, S1)
    hline(img, 13, 6, 10, S0)
    hline(img, 13, 19, 28, S0)
    hline(img, 13, 26, 28, S1)
    hline(img, 14, 9, 22, S1)
    hline(img, 14, 11, 20, S0)
    hline(img, 15, 12, 18, S1)

    # 1. Back-left medium-large golden cup mushroom (x=1..14, y=2..11)
    # Concave hollow top: inner top-left is shadowed (O1/Y1), inner bottom-right catches top-left light (O4/Y4)
    put_row(img, 2, 4, [Y0, Y0, None, Y0, Y0, Y0, None, Y0, Y0])
    put_row(img, 3, 2, [Y0, Y0, Y5, Y5, Y0, Y5, Y5, Y4, Y0, Y4, Y4, Y0, Y0])
    put_row(img, 4, 1, [Y0, Y5, O1, O1, Y1, Y4, O1, O2, Y2, Y3, O2, O3, Y4, Y0])
    put_row(img, 5, 1, [Y0, Y5, O1, O2, O2, Y2, O3, O3, Y3, O4, Y4, Y4, Y3, Y0])
    put_row(img, 6, 1, [Y0, Y4, Y5, O3, Y3, Y5, O3, O4, Y3, Y5, Y4, Y3, Y3, Y0])
    put_row(img, 7, 1, [Y0, Y3, Y4, Y5, Y5, Y3, Y5, Y5, Y4, Y3, O4, Y4, Y2, Y0])
    put_row(img, 8, 2, [Y0, Y4, Y4, Y3, O3, Y4, Y3, O4, Y2, Y3, Y2, Y1, Y0])
    put_row(img, 9, 2, [Y0, Y3, Y3, O4, Y2, Y3, O4, Y2, Y2, Y1, Y1, Y0])
    put_row(img, 10, 3, [Y0, Y2, Y2, O2, Y2, Y1, Y1, Y1, O1, Y0])
    hline(img, 11, 4, 11, Y0)

    # 2. Back-right largest golden cup mushroom (x=15..30, y=1..12)
    put_row(img, 1, 19, [Y0, Y0, Y0, None, None, Y0, Y0, Y0])
    put_row(img, 2, 17, [Y0, Y0, Y5, Y5, Y4, Y0, Y0, Y5, Y4, Y4, Y0, Y0])
    put_row(img, 3, 16, [Y0, Y5, Y5, O1, O1, Y1, Y4, Y4, O1, O2, Y2, Y4, Y3, Y0])
    put_row(img, 4, 15, [Y0, Y5, O1, O1, O2, Y1, O2, Y2, O3, O3, Y3, O4, Y4, Y3, Y3, Y0])
    put_row(img, 5, 15, [Y0, Y5, O1, O2, O2, Y2, O3, O3, Y3, O4, Y3, Y4, Y4, Y3, Y3, Y0])
    put_row(img, 6, 15, [Y0, Y4, Y5, Y4, O3, O3, Y3, Y5, Y5, Y4, O4, Y3, Y4, Y3, Y2, Y0])
    put_row(img, 7, 15, [Y0, Y3, Y4, Y3, Y5, Y5, Y4, Y3, O4, Y3, Y4, Y4, Y3, Y2, Y1, Y0])
    put_row(img, 8, 16, [Y0, Y4, Y4, Y3, O4, O3, Y4, Y3, O4, Y2, Y3, Y2, Y1, Y0])
    put_row(img, 9, 16, [Y0, Y3, Y3, O4, Y2, O2, Y3, O4, Y2, Y2, Y2, Y1, O1, Y0])
    put_row(img, 10, 17, [Y0, Y2, Y2, O3, Y2, Y1, Y2, Y1, Y1, O1, O1, Y0])
    put_row(img, 11, 18, [Y0, Y1, Y1, O1, Y1, O1, Y1, O1, Y0, Y0])
    hline(img, 12, 19, 25, Y0)

    # 3. Smallest golden cup mushroom tucked against the front (x=10..20, y=7..14)
    put_row(img, 7, 12, [Y0, Y0, Y0, None, Y0, Y0, Y0])
    put_row(img, 8, 11, [Y0, Y5, Y5, Y4, Y0, Y5, Y4, Y4, Y0])
    put_row(img, 9, 10, [Y0, Y5, O1, O2, Y2, Y4, O3, Y3, O4, Y3, Y0])
    put_row(img, 10, 10, [Y0, Y4, Y5, O3, Y3, Y5, Y4, O4, Y4, Y3, Y0])
    put_row(img, 11, 10, [Y0, Y3, Y4, Y5, Y4, Y3, O4, Y4, Y3, Y2, Y0])
    put_row(img, 12, 11, [Y0, Y4, Y3, O3, Y3, O4, Y2, Y1, Y0])
    put_row(img, 13, 12, [Y0, Y2, Y2, O2, Y1, O1, Y0])
    hline(img, 14, 13, 17, Y0)

    return img


def draw_dogwood_bloom_x(img, ox, oy):
    """5x5 diagonal 4-petaled white dogwood bloom sitting flat in 3/4 view."""
    W0, W1, W2, W3, W4, W5, W6 = PAL["white"]
    F1, F2 = PAL["foliage"][1], PAL["foliage"][2]
    C = PAL["yellow"][3]

    # Dark leaf notches around the four broad petals so each petal separates crisply
    put_row(img, oy + 0, ox, [W5, W6, F2, W5, W4])
    put_row(img, oy + 1, ox, [F2, W5, C,  W4, F1])
    put_row(img, oy + 2, ox, [W6, W5, W1, W4, W3])
    put_row(img, oy + 3, ox, [W3, W4, F1, W3, W2])
    put_row(img, oy + 4, ox, [W0, W0, None, W0, W0])


def draw_dogwood_bloom_plus(img, ox, oy):
    """6x5 orthogonal 4-petaled white dogwood bloom foreshortened in 3/4 view."""
    W0, W1, W2, W3, W4, W5, W6 = PAL["white"]
    F1, F2 = PAL["foliage"][1], PAL["foliage"][2]
    C1, C2 = PAL["yellow"][4], PAL["moss"][3]

    put_row(img, oy + 0, ox, [F2, F2, W6, W5, F2, F1])
    put_row(img, oy + 1, ox, [W5, W6, C1, C2, W5, W4])
    put_row(img, oy + 2, ox, [W3, W5, W2, W4, W3, W2])
    put_row(img, oy + 3, ox, [W0, W0, W5, W3, W0, W0])
    put_row(img, oy + 4, ox, [None, None, W0, W0, None, None])


def fill_foliage_tier(img, row_spans, y_top, y_plane_end, y_bot, center_x, tufts_top, tufts_front):
    """Render a wide horizontal flat-topped foliage tier with distinct top plane and drooping front skirt."""
    F0, F1, F2, F3, F4, F5, F6 = PAL["foliage"]
    L2 = PAL["lawn"][2]

    # Base interior fill with top-left lighting across the flat top plane vs shaded front skirt
    for y, spans in row_spans.items():
        for x1, x2 in spans:
            for x in range(x1, x2 + 1):
                if y <= y_plane_end:
                    # Top flat leaf plane (lit from top-left)
                    if x < center_x - 3 and y < y_plane_end - 1:
                        c = F5
                    elif x < center_x + 4:
                        c = F4
                    else:
                        c = F3 if x > x2 - 3 else F4
                elif y == y_plane_end + 1:
                    # Front lip of flat tier
                    c = F4 if x < center_x - 2 else F3
                elif y <= y_bot - 2:
                    # Hanging leaf front face
                    c = F3 if (x < center_x - 5 and y == y_plane_end + 2) else (F2 if x < x2 - 3 else F1)
                else:
                    # Shaded underside leaf tips
                    c = F1
                put(img, x, y, c)

    # Add sculpted horizontal leaf-cluster tufts on the top plane
    for tx, ty, tw, shade in tufts_top:
        hline(img, ty, tx, tx + tw - 1, shade)
        if shade == F6 and tw >= 2:
            put(img, tx + tw - 1, ty + 1, F5)
        elif shade == F3:
            put(img, tx, ty, L2)

    # Add scalloped hanging leaf separations along the front face
    for fx, fy, fh, shade in tufts_front:
        for dy in range(fh):
            put(img, fx, fy + dy, shade)

    # Material-specific dark outline: F1 on lit upper-left rim, F0 on right/underside/front skirt outline
    occupied = set()
    for y, spans in row_spans.items():
        for x1, x2 in spans:
            for x in range(x1, x2 + 1):
                occupied.add((x, y))

    for (x, y) in occupied:
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in occupied:
                is_edge = True
                break
        if is_edge:
            if y <= y_plane_end - 1 and x <= center_x + 1 and (x, y + 1) in occupied:
                put(img, x, y, F1)
            else:
                put(img, x, y, F0)


def make_dogwood_sapling():
    """32x48: Short forked dogwood carrying two flat tiers of foliage, each topped by four-petaled white blooms."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    F0, F1, F2, F3, F4, F5, F6 = PAL["foliage"]
    W0, W1, W2, W3, W4, W5, W6_WOOD = PAL["wood"]
    S0, S1 = PAL["soil"][0], PAL["soil"][1]

    # 1. Soft ground contact shadow (y=42..46)
    hline(img, 42, 11, 20, S1)
    hline(img, 43, 9, 22, S1)
    hline(img, 43, 12, 19, S0)
    hline(img, 44, 8, 23, S1)
    hline(img, 44, 11, 20, S0)
    hline(img, 45, 9, 22, S1)
    hline(img, 45, 13, 18, S0)
    hline(img, 46, 12, 19, S1)

    # 2. Short forked woody trunk & root base (y=33..44)
    put_row(img, 44, 12, [W0, W4, W5, W3, W2, W1, W1, W0])
    put_row(img, 43, 13, [W0, W5, W4, W2, W1, W0])
    put_row(img, 42, 14, [W0, W5, W3, W0])
    put_row(img, 41, 14, [W0, W5, W2, W0])
    put_row(img, 40, 14, [W0, W4, W2, W0])
    put_row(img, 39, 13, [W0, W5, W4, W3, W2, W0])
    # Prominent V-fork splitting left and right into the lower flat tier
    put_row(img, 38, 12, [W0, W5, W3, W0, W0, W4, W2, W0])
    put_row(img, 37, 11, [W0, W5, W3, W0, None, None, W0, W4, W2, W0])
    put_row(img, 36, 10, [W0, W4, W3, W0, None, None, None, None, W0, W4, W2, W0])
    put_row(img, 35, 9,  [W0, W4, W2, W0, W3, W0, None, None, None, W0, W2, W3, W1, W0])
    put_row(img, 34, 8,  [W0, W3, W1, W0, W2, W0, None, None, None, None, W0, W1, W2, W1, W0])
    put_row(img, 33, 8,  [W0, W1, W1, W0, None, None, None, None, None, None, None, W0, W1, W1, W0])

    # 3. Lower wide flat tier of foliage (y=20..34, x=1..30)
    lower_spans = {
        20: [(5, 11), (20, 26)],
        21: [(3, 28)],
        22: [(2, 29)],
        23: [(2, 29)],
        24: [(1, 30)],
        25: [(1, 30)],
        26: [(1, 30)],
        27: [(1, 30)],
        28: [(1, 30)],
        29: [(1, 30)],
        30: [(1, 30)],
        31: [(2, 29)],
        32: [(2, 29)],
        33: [(3, 13), (18, 28)],
        34: [(4, 7), (9, 12), (19, 22), (24, 27)],
    }
    lower_tufts_top = [
        (5, 21, 4, F6), (3, 22, 3, F6), (8, 23, 4, F6), (2, 25, 2, F6),
        (7, 24, 3, F5), (15, 24, 3, F3), (13, 22, 6, F2), (12, 23, 7, F3),
        (21, 21, 4, F5), (20, 23, 4, F5), (15, 27, 3, F5), (22, 27, 4, F4),
        (8, 28, 3, F5), (15, 28, 3, F4),
    ]
    lower_tufts_front = [
        (4, 30, 3, F3), (5, 31, 2, F4), (8, 30, 4, F1), (10, 30, 3, F3),
        (13, 30, 3, F1), (15, 29, 3, F2), (18, 30, 3, F1), (21, 30, 3, F3),
        (23, 30, 4, F1), (26, 30, 3, F2), (28, 30, 2, F1),
    ]
    fill_foliage_tier(img, lower_spans, 20, 28, 34, 15, lower_tufts_top, lower_tufts_front)

    # Four broad four-petaled white dogwood blooms across the lower flat tier's top plane
    draw_dogwood_bloom_x(img, 3, 23)
    draw_dogwood_bloom_plus(img, 9, 25)
    draw_dogwood_bloom_x(img, 17, 25)
    draw_dogwood_bloom_x(img, 24, 23)

    # 4. Upper forked stem rising out of the lower tier's center leaf collar into the upper tier (y=16..23)
    put_row(img, 23, 13, [F2, F1, F1, F1, F1, F2])
    put_row(img, 22, 14, [W0, W4, W2, W0])
    put_row(img, 21, 14, [W0, W5, W3, W0])
    put_row(img, 20, 13, [W0, W4, W0, W0, W3, W0])
    put_row(img, 19, 12, [W0, W4, W0, None, None, W0, W2, W0])
    put_row(img, 18, 11, [W0, W3, W0, None, None, None, None, W0, W1, W0])
    put_row(img, 17, 11, [W0, W2, W0, None, None, None, None, W0, W1, W0])

    # 5. Upper flat tier of foliage (y=3..16, x=4..27)
    upper_spans = {
        3:  [(9, 16), (19, 23)],
        4:  [(7, 24)],
        5:  [(5, 26)],
        6:  [(4, 27)],
        7:  [(4, 27)],
        8:  [(4, 27)],
        9:  [(4, 27)],
        10: [(4, 27)],
        11: [(4, 27)],
        12: [(4, 27)],
        13: [(4, 27)],
        14: [(5, 26)],
        15: [(6, 25)],
        16: [(7, 10), (12, 15), (17, 20), (22, 24)],
    }
    upper_tufts_top = [
        (8, 4, 4, F6), (6, 5, 4, F6), (5, 7, 2, F6), (10, 6, 3, F5),
        (17, 5, 3, F5), (18, 8, 2, F3), (11, 9, 3, F5), (16, 9, 3, F4),
        (21, 4, 3, F5), (24, 7, 2, F3),
    ]
    upper_tufts_front = [
        (6, 12, 3, F3), (8, 12, 3, F4), (11, 12, 4, F1), (13, 12, 3, F3),
        (16, 12, 4, F1), (18, 12, 3, F3), (21, 12, 4, F1), (23, 12, 3, F2),
    ]
    fill_foliage_tier(img, upper_spans, 3, 10, 16, 15, upper_tufts_top, upper_tufts_front)

    # Three broad four-petaled white dogwood blooms across the upper flat tier's top plane
    draw_dogwood_bloom_x(img, 12, 4)
    draw_dogwood_bloom_plus(img, 5, 6)
    draw_dogwood_bloom_x(img, 20, 6)

    return img


def make_split_river_cobble():
    """32x16: Two halves of a smooth brown river cobble resting slightly apart, matching flat ocher faces across a dark diagonal gap."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    S0, S1, S2, S3, S4, S5 = PAL["soil"]
    E2, E4 = PAL["earth"][2], PAL["earth"][4]
    H_SHEEN = PAL["cedar"][5]

    Y0, Y1, Y2, Y3, Y4, Y5 = PAL["yellow"]
    OCH_MID = PAL["rooftile"][5]
    GAP_DARK = PAL["darkwood"][0]

    # Ground contact shadow under both separated halves and dark diagonal cleft
    hline(img, 12, 4, 10, S0)
    hline(img, 13, 5, 10, GAP_DARK)
    put(img, 4, 13, S1)
    put(img, 11, 13, S0)

    hline(img, 13, 14, 26, GAP_DARK)
    put(img, 27, 13, S1)
    hline(img, 14, 15, 25, GAP_DARK)
    put(img, 14, 14, S0)
    hline(img, 14, 24, 26, S0)

    # Dark diagonal gap on ground between the two slightly separated halves (sloping '/')
    put_row(img, 4, 16, [GAP_DARK, GAP_DARK])
    put_row(img, 5, 15, [GAP_DARK, GAP_DARK])
    put_row(img, 6, 15, [GAP_DARK, GAP_DARK])
    put_row(img, 7, 14, [GAP_DARK, GAP_DARK])
    put_row(img, 8, 14, [GAP_DARK, GAP_DARK])
    put_row(img, 9, 13, [GAP_DARK, GAP_DARK])
    put_row(img, 10, 13, [GAP_DARK, GAP_DARK])
    put_row(img, 11, 12, [GAP_DARK, GAP_DARK])
    put_row(img, 12, 11, [GAP_DARK, GAP_DARK, S0])
    put_row(img, 13, 11, [S0, S1])

    # Left Half (x=2..15, y=1..12): smooth water-worn brown exterior on left + flat ocher split face on right
    hline(img, 1, 7, 13, S0)
    put_row(img, 2, 5, [S0, S0, S4, S5, S5, E4, S4, Y4, Y3, Y3, Y0])
    put_row(img, 3, 4, [S0, S4, S5, H_SHEEN, H_SHEEN, S5, E4, Y4, Y3, Y3, OCH_MID, Y0])
    put_row(img, 4, 3, [S0, S4, S5, H_SHEEN, S5, E4, S4, Y4, Y3, Y3, OCH_MID, OCH_MID, Y0])
    put_row(img, 5, 2, [S0, S3, S4, S5, E4, S4, E2, Y4, Y3, Y3, OCH_MID, OCH_MID, Y0])
    put_row(img, 6, 2, [S0, S3, S4, E4, S4, E2, S3, Y4, Y3, OCH_MID, OCH_MID, Y2, Y0])
    put_row(img, 7, 2, [S0, S2, S3, S4, E2, S3, Y3, Y3, OCH_MID, OCH_MID, Y2, Y0])
    put_row(img, 8, 2, [S0, S2, S3, E2, S3, S2, Y3, OCH_MID, OCH_MID, Y2, Y2, Y0])
    put_row(img, 9, 2, [S0, S1, S2, S3, S2, S2, Y3, OCH_MID, Y2, Y2, Y0])
    put_row(img, 10, 3, [S0, S1, S2, S2, S1, Y2, Y2, Y2, Y1, Y0])
    put_row(img, 11, 3, [S0, S1, S1, S1, S1, Y2, Y1, Y1, Y0])
    put_row(img, 12, 4, [S0, S0, S0, S0, S0, Y0, Y0])

    # Right Half (x=14..29, y=2..13): matching flat ocher split face on left (facing top-left light) + smooth brown exterior on right
    put_row(img, 2, 19, [Y0, Y0, S0, S0, S0])
    put_row(img, 3, 18, [Y0, Y4, Y4, Y5, S4, S4, E2, S3, S0])
    put_row(img, 4, 18, [Y0, Y4, Y4, Y3, Y5, S4, E2, S3, S3, S0])
    put_row(img, 5, 17, [Y0, Y4, Y4, Y3, Y3, Y5, S4, E2, S3, S3, S2, S0])
    put_row(img, 6, 17, [Y0, Y4, Y4, Y3, Y3, Y4, E2, S3, S3, S2, S2, S1, S0])
    put_row(img, 7, 16, [Y0, Y4, Y3, Y3, OCH_MID, Y4, E2, S3, S3, S2, S2, S1, S1, S0])
    put_row(img, 8, 16, [Y0, Y3, Y3, OCH_MID, OCH_MID, Y4, S3, S3, S2, S2, S2, S1, S1, S0])
    put_row(img, 9, 15, [Y0, Y3, Y3, OCH_MID, Y2, Y3, S3, S2, S2, S2, S1, S1, S1, S1, S0])
    put_row(img, 10, 15, [Y0, Y3, OCH_MID, Y2, Y3, S2, S2, S2, S1, S1, S1, S1, S1, S0])
    put_row(img, 11, 14, [Y0, OCH_MID, Y2, Y2, Y2, S2, S2, S1, S1, S1, S1, S1, S1, S0])
    put_row(img, 12, 14, [Y0, Y2, Y1, S1, S1, S1, S1, S1, S0, S0, S0, S0, S0])
    put_row(img, 13, 14, [Y0, Y0, Y0, S0, S0, S0, S0, S0, S0, S0, S0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-golden-cup-mushrooms", (32, 16), make_golden_cup_mushrooms()),
        ("fa-dogwood-sapling", (32, 48), make_dogwood_sapling()),
        ("fa-split-river-cobble", (32, 16), make_split_river_cobble()),
    ]

    for sprite_id, (w, h), img in sprites:
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()