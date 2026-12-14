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
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for cols in PAL.values()
    for c in cols
}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, color)


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected size {(expected_w, expected_h)}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_w
            y = idx // expected_w
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x = idx % expected_w
                y = idx // expected_w
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_tied_cauliflower_pair():
    """
    id: fa-market-tied-cauliflower-pair (32x16)
    Two white cauliflower heads lie crown-outward with their short stems tied together,
    their knobbly domes breaking through broad folded green leaves.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    W = PAL["white"]
    CR = PAL["cream"]
    F = PAL["foliage"]
    M = PAL["moss"]
    G = PAL["green"]
    ST = PAL["straw"]
    AS = PAL["asphalt"]

    # 1. Soft opaque contact shadow underneath both heads and the tied stems
    hline(img, 4, 12, 14, AS[0])
    px(img, 3, 14, AS[1])
    px(img, 13, 14, AS[1])
    hline(img, 5, 11, 15, AS[1])

    hline(img, 13, 18, 13, AS[0])
    hline(img, 14, 17, 14, AS[1])

    hline(img, 19, 27, 14, AS[0])
    px(img, 18, 14, AS[1])
    px(img, 28, 14, AS[1])
    hline(img, 20, 26, 15, AS[1])

    # 2. Rear / upper broad folded leaves cradling the top shoulders (3/4 top plane)
    # Left head upper leaf wrap
    draw.polygon([(7, 1), (11, 1), (14, 4), (13, 7), (7, 5)], fill=F[4], outline=F[0])
    hline(img, 8, 11, 2, F[6])
    hline(img, 7, 12, 3, F[5])
    px(img, 10, 2, M[5])
    px(img, 11, 3, M[5])
    px(img, 12, 4, M[4])

    # Right head upper leaf wrap
    draw.polygon([(20, 1), (24, 1), (24, 5), (18, 7), (17, 4)], fill=F[3], outline=F[0])
    hline(img, 20, 23, 2, F[5])
    hline(img, 19, 23, 3, F[4])
    px(img, 21, 2, M[5])
    px(img, 20, 3, M[4])
    px(img, 19, 4, M[3])

    # 3. Left knobbly white cauliflower dome (crown facing outward left)
    left_spans = {
        2: (4, 8),
        3: (3, 10),
        4: (2, 10),
        5: (1, 11),
        6: (1, 11),
        7: (2, 11),   # knobbly floret indent at x=1
        8: (1, 11),
        9: (1, 10),
        10: (2, 10),
        11: (2, 9),
        12: (3, 8),
        13: (5, 7),
    }
    for y, (x0, x1) in left_spans.items():
        hline(img, x0, x1, y, W[4])
        px(img, x0, y, W[0])
        px(img, x1, y, W[0])
    hline(img, 4, 8, 2, W[0])
    hline(img, 5, 7, 13, W[0])
    px(img, 3, 12, W[0])
    px(img, 4, 12, W[0])

    # Left dome top-left bright floret clusters (top plane + upper crown)
    for fx, fy in [(4, 3), (5, 3), (7, 3), (3, 4), (4, 4), (6, 4), (7, 4), (2, 5), (3, 5), (5, 5), (2, 6), (3, 6)]:
        px(img, fx, fy, W[6])
    for fx, fy in [(6, 3), (8, 3), (5, 4), (8, 4), (4, 5), (6, 5), (8, 5), (4, 6), (6, 6), (7, 6), (3, 7), (4, 7), (2, 8), (3, 8)]:
        px(img, fx, fy, W[5])
    for fx, fy in [(9, 4), (7, 5), (9, 5), (5, 7), (6, 7), (4, 8), (5, 8), (2, 9), (3, 9)]:
        px(img, fx, fy, CR[6])

    # Knobbly floret crevice dimples & lower front shading on left dome
    for dx, dy in [(5, 4), (4, 6), (7, 5), (8, 6), (5, 7), (3, 9), (6, 8), (8, 8)]:
        px(img, dx, dy, W[3])
    for dx, dy in [(6, 6), (7, 7), (4, 9), (7, 9), (3, 10), (5, 10), (7, 10), (4, 11)]:
        px(img, dx, dy, W[2])
    for dx, dy in [(8, 9), (6, 10), (8, 10), (3, 11), (5, 11), (6, 11), (5, 12), (6, 12)]:
        px(img, dx, dy, W[1])
    # Re-pop discrete lower floret crowns so front face reads extra bumpy
    px(img, 5, 9, W[5])
    px(img, 4, 10, CR[5])
    px(img, 6, 9, W[4])

    # 4. Right knobbly white cauliflower dome (crown facing outward right)
    right_spans = {
        2: (23, 27),
        3: (21, 28),
        4: (21, 29),
        5: (20, 30),
        6: (20, 30),
        7: (20, 29),  # knobbly floret indent at x=30
        8: (20, 30),
        9: (21, 30),
        10: (21, 29),
        11: (22, 29),
        12: (23, 28),
        13: (24, 26),
    }
    for y, (x0, x1) in right_spans.items():
        hline(img, x0, x1, y, W[4])
        px(img, x0, y, W[0])
        px(img, x1, y, W[0])
    hline(img, 23, 27, 2, W[0])
    hline(img, 24, 26, 13, W[0])
    px(img, 27, 12, W[0])
    px(img, 28, 12, W[0])

    # Right dome top-left lit curds, shading darker toward bottom-right
    for fx, fy in [(23, 3), (24, 3), (22, 4), (23, 4), (25, 4), (22, 5), (23, 5), (26, 4)]:
        px(img, fx, fy, W[6])
    for fx, fy in [(25, 3), (26, 3), (24, 4), (27, 4), (24, 5), (25, 5), (27, 5), (22, 6), (23, 6), (25, 6), (26, 6), (23, 7)]:
        px(img, fx, fy, W[5])
    for fx, fy in [(27, 3), (28, 4), (28, 5), (29, 5), (27, 6), (28, 6), (25, 7), (26, 7), (24, 8), (27, 8)]:
        px(img, fx, fy, CR[5])

    # Right dome floret crevices and right/bottom shadow
    for dx, dy in [(24, 5), (26, 5), (24, 6), (29, 6), (24, 7), (27, 7), (28, 7), (25, 8), (28, 8), (24, 9), (26, 9)]:
        px(img, dx, dy, W[3])
    for dx, dy in [(26, 8), (29, 8), (25, 9), (27, 9), (28, 9), (24, 10), (26, 10), (28, 10), (25, 11)]:
        px(img, dx, dy, W[2])
    for dx, dy in [(29, 9), (27, 10), (24, 11), (26, 11), (27, 11), (28, 11), (24, 12), (25, 12), (26, 12)]:
        px(img, dx, dy, W[1])
    px(img, 27, 8, W[4])
    px(img, 25, 10, W[4])

    # 5. Short inner stems meeting in the center (x=12..19, y=6..11)
    # Left short stem extending right
    rect(img, 12, 6, 15, 11, M[3])
    hline(img, 12, 15, 6, F[0])
    hline(img, 12, 15, 7, M[5])
    hline(img, 12, 15, 8, M[4])
    hline(img, 12, 15, 10, M[2])
    hline(img, 12, 15, 11, F[0])

    # Right short stem extending left
    rect(img, 16, 6, 19, 11, M[3])
    hline(img, 16, 19, 6, F[0])
    hline(img, 16, 19, 7, M[4])
    hline(img, 16, 19, 8, M[3])
    hline(img, 16, 19, 10, M[1])
    hline(img, 16, 19, 11, F[0])

    # 6. Broad folded front/side green leaves wrapping around the domes (domes break through!)
    # Left inner & lower folded leaf cradle
    draw.polygon([(11, 4), (13, 5), (13, 12), (9, 13), (5, 13), (7, 10), (9, 8)], fill=F[3], outline=F[0])
    # Pointed upper leaf flap curling partway onto left dome
    px(img, 8, 5, F[0])
    px(img, 9, 5, F[5])
    px(img, 10, 5, F[6])
    px(img, 8, 6, F[5])
    px(img, 9, 6, F[6])
    px(img, 10, 6, F[4])
    px(img, 7, 7, F[0])
    px(img, 8, 7, F[4])
    px(img, 9, 7, M[5])
    # Folded front rib & shading on left leaf
    for lx, ly in [(11, 6), (10, 8), (9, 9), (8, 10), (7, 11)]:
        px(img, lx, ly, M[5])
    for lx, ly in [(12, 6), (11, 7), (10, 9), (9, 10), (8, 11), (6, 12)]:
        px(img, lx, ly, F[5])
    for lx, ly in [(12, 8), (11, 9), (10, 10), (9, 11), (7, 12), (8, 12)]:
        px(img, lx, ly, F[4])
    for lx, ly in [(12, 10), (11, 11), (10, 11), (9, 12), (10, 12), (11, 12)]:
        px(img, lx, ly, F[2])
    px(img, 12, 11, F[1])
    px(img, 11, 10, G[2])

    # Right inner & lower folded leaf cradle
    draw.polygon([(20, 4), (18, 5), (18, 12), (22, 13), (26, 13), (24, 10), (22, 8)], fill=F[2], outline=F[0])
    # Pointed upper leaf flap curling partway onto right dome
    px(img, 23, 5, F[0])
    px(img, 22, 5, F[5])
    px(img, 21, 5, F[4])
    px(img, 23, 6, F[4])
    px(img, 22, 6, F[5])
    px(img, 21, 6, F[3])
    px(img, 24, 7, F[0])
    px(img, 23, 7, F[3])
    px(img, 22, 7, M[4])
    # Folded front rib & shading on right leaf
    for rx, ry in [(20, 6), (21, 8), (22, 9), (23, 10), (24, 11)]:
        px(img, rx, ry, M[4])
    for rx, ry in [(19, 6), (20, 7), (21, 9), (22, 10), (23, 11)]:
        px(img, rx, ry, F[4])
    for rx, ry in [(19, 8), (20, 9), (21, 10), (22, 11), (24, 12)]:
        px(img, rx, ry, F[3])
    for rx, ry in [(19, 10), (20, 11), (21, 12), (22, 12), (23, 12), (25, 12)]:
        px(img, rx, ry, F[1])
    px(img, 20, 10, G[1])

    # 7. Straw / twine tie binding the two short stems together in the center (x=14..17, y=4..12)
    # Knot ears poking out at top
    px(img, 14, 4, ST[0])
    px(img, 17, 4, ST[0])
    px(img, 14, 5, ST[4])
    px(img, 17, 5, ST[3])
    px(img, 15, 5, ST[0])
    px(img, 16, 5, ST[0])

    # Tightly wound central twine cord (x=15..16, y=6..11) with straw[0] border
    vline(img, 14, 6, 11, ST[0])
    vline(img, 17, 6, 11, ST[0])
    px(img, 15, 6, ST[5])
    px(img, 16, 6, ST[4])
    px(img, 15, 7, ST[3])
    px(img, 16, 7, ST[5])
    px(img, 15, 8, ST[5])
    px(img, 16, 8, ST[2])
    px(img, 15, 9, ST[2])
    px(img, 16, 9, ST[4])
    px(img, 15, 10, ST[4])
    px(img, 16, 10, ST[2])
    px(img, 15, 11, ST[1])
    px(img, 16, 11, ST[1])
    # Twine tail ends at bottom
    px(img, 15, 12, ST[0])
    px(img, 16, 12, ST[3])
    px(img, 17, 12, ST[0])

    return img


def draw_pasta_trumpet_bell(img, bx, by, shade_shift=0):
    """
    Draws one forward-facing ruffled golden pasta trumpet mouth (8x7 footprint at bx..bx+7, by..by+6)
    with a wavy scalloped rim and a deep curled spiral throat.
    """
    Y = PAL["yellow"]
    O = PAL["orange"]
    CR = PAL["cream"]

    # Wavy ruffled bell mask (1 = outline, 2 = pasta body)
    pattern = [
        "..11.11.",
        ".1221221",
        "12222221",
        "1222221.",
        "12222221",
        ".1222221",
        "..11.11.",
    ]
    for dy, row in enumerate(pattern):
        for dx, ch in enumerate(row):
            if ch == "1":
                px(img, bx + dx, by + dy, Y[0])
            elif ch == "2":
                px(img, bx + dx, by + dy, Y[4])

    # Ruffled rim highlights (top-left bright, bottom-right warm golden)
    hi_top = CR[6] if shade_shift == 0 else Y[5]
    px(img, bx + 2, by + 1, hi_top)
    px(img, bx + 3, by + 1, Y[5])
    px(img, bx + 5, by + 1, Y[5] if shade_shift == 0 else Y[4])
    px(img, bx + 6, by + 1, Y[4] if shade_shift == 0 else Y[3])

    px(img, bx + 1, by + 2, Y[5])
    px(img, bx + 1, by + 3, Y[4])
    px(img, bx + 1, by + 4, Y[4] if shade_shift == 0 else Y[3])

    # Right & bottom ruffled petals shaded for volume
    px(img, bx + 6, by + 2, Y[3])
    px(img, bx + 5, by + 3, Y[3])
    px(img, bx + 6, by + 4, Y[2])
    px(img, bx + 2, by + 5, Y[3])
    px(img, bx + 3, by + 5, Y[4])
    px(img, bx + 4, by + 5, Y[3])
    px(img, bx + 5, by + 5, Y[2])
    px(img, bx + 6, by + 5, Y[1])

    # Deep hollow forward-facing opening + rolled inner campanelle curl
    px(img, bx + 3, by + 2, O[1])
    px(img, bx + 4, by + 2, Y[0])
    px(img, bx + 2, by + 3, Y[0])
    px(img, bx + 3, by + 3, O[1])
    px(img, bx + 4, by + 3, Y[3])  # inner spiral pasta curl
    px(img, bx + 5, by + 2, O[3])
    px(img, bx + 2, by + 4, O[2])
    px(img, bx + 3, by + 4, Y[1])
    px(img, bx + 4, by + 4, O[3])
    px(img, bx + 5, by + 4, Y[2])


def draw_trumpet_noodle_tray():
    """
    id: fa-market-trumpet-noodle-tray (32x16)
    A low dark wooden tray holds three oversized golden pasta trumpets,
    with their wide ruffled openings facing forward and their narrow ends crossing at the back.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    DW = PAL["darkwood"]
    Y = PAL["yellow"]
    O = PAL["orange"]
    AS = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the tray
    hline(img, 3, 28, 15, AS[0])
    px(img, 2, 15, AS[1])
    px(img, 29, 15, AS[1])
    px(img, 2, 14, AS[1])
    px(img, 29, 14, AS[1])

    # 2. Low dark wooden tray in 3/4 top-down view (x=1..30, y=3..14)
    # Back rim (y=3..4)
    hline(img, 3, 28, 3, DW[0])
    hline(img, 3, 16, 4, DW[5])
    hline(img, 17, 28, 4, DW[4])

    # Side walls (x=2..3 on left, x=28..29 on right, y=4..13) + side grip handles (x=1 and x=30)
    vline(img, 2, 4, 13, DW[0])
    vline(img, 3, 4, 10, DW[5])
    vline(img, 28, 4, 10, DW[3])
    vline(img, 29, 4, 13, DW[0])

    # Left and right low tray handle ears
    vline(img, 1, 7, 10, DW[0])
    px(img, 2, 8, DW[4])
    px(img, 2, 9, DW[3])
    vline(img, 30, 7, 10, DW[0])
    px(img, 29, 8, DW[2])
    px(img, 29, 9, DW[1])

    # Recessed dark wooden tray bed (x=4..27, y=5..10)
    rect(img, 4, 5, 27, 10, DW[2])
    hline(img, 4, 27, 5, DW[1])  # shadow cast by back rim
    vline(img, 4, 5, 10, DW[1])  # shadow cast by left rim
    hline(img, 5, 26, 8, DW[1])  # subtle interior plank seam

    # Low front vertical face of tray (y=11..14)
    hline(img, 3, 15, 11, DW[5])  # top lip of front wall
    hline(img, 16, 28, 11, DW[4])
    hline(img, 3, 13, 12, DW[4])  # front plank upper row
    hline(img, 14, 22, 12, DW[3])
    hline(img, 23, 28, 12, DW[2])
    hline(img, 3, 12, 13, DW[3])  # front plank lower row
    hline(img, 13, 21, 13, DW[2])
    hline(img, 22, 28, 13, DW[1])
    px(img, 4, 12, DW[1])         # corner joinery pegs
    px(img, 27, 12, DW[0])
    hline(img, 3, 28, 14, DW[0])  # bottom outline of darkwood tray

    # 3. Three oversized golden pasta trumpets:
    #    Narrow conical ends crossing at the back (y=1..6), flaring into wide ruffled mouths (y=6..12)

    # Back Tail A: Left trumpet's narrow end angling back-right to (20, 2) (bottom layer of crossing)
    draw.polygon([(6, 7), (10, 7), (20, 3), (20, 2), (18, 2)], fill=Y[3], outline=Y[0])
    px(img, 19, 2, Y[5])
    px(img, 18, 3, Y[4])
    px(img, 17, 3, Y[4])
    px(img, 12, 5, Y[5])
    px(img, 10, 6, Y[4])
    px(img, 9, 6, Y[5])

    # Back Tail B: Right trumpet's narrow end angling back-left to (11, 2), crossing OVER Tail A
    draw.polygon([(21, 7), (25, 7), (13, 2), (11, 2), (11, 3)], fill=Y[4], outline=Y[0])
    px(img, 12, 2, Y[5])
    px(img, 13, 3, Y[5])
    px(img, 14, 3, Y[5])
    px(img, 15, 4, Y[4])
    px(img, 16, 4, Y[4])
    px(img, 19, 5, Y[4])
    px(img, 21, 6, Y[4])
    px(img, 22, 6, Y[3])

    # Back Tail C: Center trumpet's narrow end crossing through the middle & peeking at (15..16, 1)
    draw.polygon([(14, 7), (18, 7), (17, 1), (15, 1)], fill=Y[4], outline=Y[0])
    px(img, 15, 2, Y[5])
    px(img, 16, 2, Y[4])
    px(img, 15, 3, Y[5])
    px(img, 16, 3, Y[3])
    # Re-establish Tail B overlap line across Tail C at y=3..4 so all 3 tails visibly interlace/cross
    px(img, 14, 3, Y[0])
    px(img, 15, 3, Y[5])
    px(img, 16, 4, Y[4])
    px(img, 17, 4, Y[0])
    px(img, 15, 5, Y[5])
    px(img, 16, 5, Y[4])
    px(img, 16, 6, O[3])

    # Fluted cone shoulders bridging the crossed necks into the 3 forward bells (y=5..7)
    hline(img, 6, 9, 5, Y[0])
    hline(img, 6, 9, 6, Y[5])
    px(img, 9, 6, O[3])

    hline(img, 22, 25, 5, Y[0])
    hline(img, 22, 24, 6, Y[4])
    px(img, 25, 6, Y[2])

    # Cast shadows from the 3 overhanging trumpet bells onto the tray's front wall (y=12..13)
    for sx in [6, 7, 8, 9, 14, 15, 16, 17, 22, 23, 24, 25]:
        px(img, sx, 12, DW[1])
    for sx in [14, 15, 16, 17]:
        px(img, sx, 13, DW[1])

    # Draw the 3 wide ruffled forward-facing openings (Left, Right, then proud Center)
    draw_pasta_trumpet_bell(img, 4, 6, shade_shift=0)
    draw_pasta_trumpet_bell(img, 20, 6, shade_shift=1)
    draw_pasta_trumpet_bell(img, 12, 6, shade_shift=0)

    return img


def draw_projecting_pear_base(img, cx, top_y, right_shaded=False):
    """
    Draws the plump rounded base of a golden pear (8x7 at cx..cx+7, top_y..top_y+6)
    nestled neck-down so its rounded base projects forward over a crate slat.
    """
    Y = PAL["yellow"]
    O = PAL["orange"]
    CR = PAL["cream"]
    W = PAL["wood"]

    spans = [
        (2, 5),  # dy=0: 4px top dome
        (1, 6),  # dy=1: 6px
        (0, 7),  # dy=2: 8px widest rounded base
        (0, 7),  # dy=3: 8px projecting belly
        (0, 7),  # dy=4: 8px overhanging slat top
        (1, 6),  # dy=5: 6px lower overhang
        (2, 5),  # dy=6: 4px bottom outline projecting over slat face
    ]
    for dy, (dx0, dx1) in enumerate(spans):
        y = top_y + dy
        hline(img, cx + dx0, cx + dx1, y, Y[3])
        px(img, cx + dx0, y, Y[0])
        px(img, cx + dx1, y, Y[0])

    hline(img, cx + 2, cx + 5, top_y, Y[0])
    hline(img, cx + 2, cx + 5, top_y + 6, Y[0])

    # Top-left spherical highlight & specular gleam
    px(img, cx + 2, top_y + 1, CR[6] if not right_shaded else Y[5])
    px(img, cx + 3, top_y + 1, Y[5])
    px(img, cx + 4, top_y + 1, Y[4])
    px(img, cx + 5, top_y + 1, Y[3] if not right_shaded else O[3])

    px(img, cx + 1, top_y + 2, Y[5])
    px(img, cx + 2, top_y + 2, Y[5])
    px(img, cx + 3, top_y + 2, Y[4])
    # Classic pear blossom-end calyx dimple on the rounded base
    px(img, cx + 4, top_y + 2, W[1])
    px(img, cx + 5, top_y + 2, Y[3])
    px(img, cx + 6, top_y + 2, O[3] if not right_shaded else O[2])

    # Plump golden mid-belly & warm amber blush
    px(img, cx + 1, top_y + 3, Y[4])
    px(img, cx + 2, top_y + 3, Y[5] if not right_shaded else Y[4])
    px(img, cx + 3, top_y + 3, Y[4])
    px(img, cx + 4, top_y + 3, Y[3])
    px(img, cx + 5, top_y + 3, O[4])
    px(img, cx + 6, top_y + 3, O[2])

    # Lower overhanging curve projecting out over the slat
    px(img, cx + 1, top_y + 4, Y[3])
    px(img, cx + 2, top_y + 4, Y[4])
    px(img, cx + 3, top_y + 4, Y[3])
    px(img, cx + 4, top_y + 4, O[3])
    px(img, cx + 5, top_y + 4, O[2])
    px(img, cx + 6, top_y + 4, Y[1])

    px(img, cx + 2, top_y + 5, Y[2])
    px(img, cx + 3, top_y + 5, O[3])
    px(img, cx + 4, top_y + 5, O[2])
    px(img, cx + 5, top_y + 5, Y[1])


def draw_turned_pear_crate():
    """
    id: fa-market-turned-pear-crate (32x32)
    A triangular wooden crate stands on its broad end with three golden pears
    nestled neck-down in the open front, their rounded bases projecting over the slats.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    W = PAL["wood"]
    CD = PAL["cedar"]
    DW = PAL["darkwood"]
    Y = PAL["yellow"]
    O = PAL["orange"]
    AS = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the crate's broad base
    hline(img, 3, 28, 30, AS[0])
    px(img, 2, 30, AS[1])
    px(img, 29, 30, AS[1])
    px(img, 2, 29, AS[1])
    px(img, 29, 29, AS[1])

    def x_left_front(y):
        if y <= 10:
            return 14
        return int(round(14 - 12.0 * (y - 10) / 18.0))

    def x_right_front(y):
        if y <= 10:
            return 17
        return int(round(17 + 12.0 * (y - 10) / 18.0))

    def x_left_back(y):
        if y <= 2:
            return 14
        if y <= 20:
            return int(round(14 - 11.0 * (y - 2) / 18.0))
        return int(round(3 - 1.0 * (y - 20) / 8.0))

    def x_right_back(y):
        if y <= 2:
            return 17
        if y <= 20:
            return int(round(17 + 11.0 * (y - 2) / 18.0))
        return int(round(28 + 1.0 * (y - 20) / 8.0))

    # 2. Receding 3/4 Top Planes: Top ridge cap + Left & Right sloped top-side walls (y=2..28)
    for y in range(2, 28):
        lb = x_left_back(y)
        rb = x_right_back(y)
        lf = x_left_front(y)
        rf = x_right_front(y)

        # Left sloped top-side wall (lit directly by top-left light)
        if y < 10:
            left_end = 13
        else:
            left_end = lf - 1
        if lb <= left_end:
            for x in range(lb, left_end + 1):
                if x == lb:
                    px(img, x, y, W[0])
                elif x in (6, 9, 12):
                    # Front-to-back plank seams along 3/4 depth
                    px(img, x, y, W[3])
                elif x in (7, 10, 13):
                    px(img, x, y, CD[6])
                else:
                    px(img, x, y, CD[5] if (x + y) % 5 != 0 else CD[4])

        # Right sloped top-side wall (facing top-right, shaded darker)
        if y < 10:
            right_start = 18
        else:
            right_start = rf + 1
        if right_start <= rb:
            for x in range(right_start, rb + 1):
                if x == rb:
                    px(img, x, y, W[0])
                elif x in (19, 22, 25):
                    px(img, x, y, W[2])
                elif x in (20, 23, 26):
                    px(img, x, y, W[5])
                else:
                    px(img, x, y, W[4] if (x + y) % 4 != 0 else W[3])

    # Center flat top apex plank (x=14..17, y=2..9) — 32% top plane height above front face
    hline(img, 14, 17, 2, W[0])
    for y in range(3, 10):
        px(img, 14, y, CD[6])
        px(img, 15, y, CD[5])
        px(img, 16, y, CD[5])
        px(img, 17, y, CD[4])
    hline(img, 14, 17, 6, W[3])  # plank joint on top cap
    px(img, 15, 4, W[2])
    px(img, 16, 8, W[2])

    # 3. Front Triangular A-Frame & Hollow Dark Interior (y=10..29)
    # Top apex front join (y=10..11)
    hline(img, 14, 17, 10, CD[6])
    hline(img, 13, 18, 11, W[4])
    px(img, 13, 10, W[0])
    px(img, 18, 10, W[0])

    for y in range(11, 28):
        lf = x_left_front(y)
        rf = x_right_front(y)

        # Hollow recessed wooden interior
        if lf + 2 <= rf - 2:
            for x in range(lf + 2, rf - 1):
                base_in = DW[1] if (x < lf + 5 or y < 15) else DW[2]
                if y in (15, 20, 25):
                    base_in = DW[0]
                elif x >= rf - 3:
                    base_in = W[2]  # inner right wall catching diagonal top-left light
                px(img, x, y, base_in)

        # Left angled front A-frame beam (2px thick + dark inner edge)
        px(img, lf, y, CD[5] if y < 22 else CD[4])
        px(img, lf + 1, y, W[4])
        if lf + 2 < rf - 1:
            px(img, lf + 2, y, DW[0])

        # Right angled front A-frame beam (2px thick, shaded)
        px(img, rf - 1, y, W[3])
        px(img, rf, y, W[4] if y < 20 else W[2])

    # Outer bottom corner outlines at y=27..28
    px(img, 2, 27, W[0])
    px(img, 2, 28, W[0])
    px(img, 29, 27, W[0])
    px(img, 29, 28, W[0])

    # Broad bottom wooden base sill plank (y=27..29, x=2..29)
    hline(img, 3, 15, 27, CD[4])
    hline(img, 16, 28, 27, W[4])
    hline(img, 3, 13, 28, W[4])
    hline(img, 14, 22, 28, W[3])
    hline(img, 23, 28, 28, W[2])
    px(img, 4, 28, W[1])  # corner nails
    px(img, 27, 28, W[1])
    hline(img, 3, 28, 29, W[0])

    # 4. Tapered lower necks & stem tips of the 3 neck-down pears (inside crate, visible below slats)
    # Top pear's narrow neck hanging down below upper slat (y=18..20, x=14..17)
    px(img, 14, 18, Y[0])
    px(img, 15, 18, Y[2])
    px(img, 16, 18, O[2])
    px(img, 17, 18, Y[0])
    px(img, 15, 19, Y[1])
    px(img, 16, 19, Y[0])
    px(img, 15, 20, W[2])  # stem tip

    # Bottom-left pear's narrow neck visible in lower slat gap (y=25..26, x=9..12)
    px(img, 9, 25, Y[0])
    px(img, 10, 25, Y[2])
    px(img, 11, 25, O[2])
    px(img, 12, 25, Y[0])
    px(img, 10, 26, Y[1])
    px(img, 11, 26, Y[0])
    px(img, 10, 27, W[2])  # stem tip resting on sill

    # Bottom-right pear's narrow neck visible in lower slat gap (y=25..26, x=19..22)
    px(img, 19, 25, Y[0])
    px(img, 20, 25, Y[2])
    px(img, 21, 25, O[1])
    px(img, 22, 25, Y[0])
    px(img, 20, 26, Y[1])
    px(img, 21, 26, Y[0])
    px(img, 21, 27, W[2])  # stem tip resting on sill

    # 5. Front Horizontal Wooden Slats nailed across the open front
    # Upper retaining slat (y=16..17, x=10..21)
    hline(img, 10, 15, 16, CD[5])
    hline(img, 16, 21, 16, CD[4])
    hline(img, 10, 15, 17, W[4])
    hline(img, 16, 21, 17, W[3])
    px(img, 10, 17, W[1])  # slat nails
    px(img, 21, 17, W[1])

    # Lower retaining slat (y=23..24, x=6..25)
    hline(img, 6, 15, 23, CD[5])
    hline(img, 16, 25, 23, CD[4])
    hline(img, 6, 14, 24, W[4])
    hline(img, 15, 25, 24, W[3])
    px(img, 6, 24, W[1])   # slat nails
    px(img, 25, 24, W[1])

    # 6. Overhang shadows cast onto the slats by the projecting pear bases
    hline(img, 12, 19, 17, W[1])
    hline(img, 7, 14, 24, W[1])
    hline(img, 17, 24, 24, W[1])

    # 7. Plump rounded golden pear bases projecting forward OVER the slats
    draw_projecting_pear_base(img, 12, 11, right_shaded=False)  # Upper-center pear
    draw_projecting_pear_base(img, 7, 18, right_shaded=False)   # Lower-left pear
    draw_projecting_pear_base(img, 17, 18, right_shaded=True)   # Lower-right pear

    return img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-tied-cauliflower-pair", 32, 16, draw_tied_cauliflower_pair),
        ("fa-market-trumpet-noodle-tray", 32, 16, draw_trumpet_noodle_tray),
        ("fa-market-turned-pear-crate", 32, 32, draw_turned_pear_crate),
    ]

    for sprite_id, w, h, builder in sprites:
        img = builder()
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()