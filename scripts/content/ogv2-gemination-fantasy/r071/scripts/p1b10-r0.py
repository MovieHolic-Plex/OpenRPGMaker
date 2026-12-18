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


P = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {rgba[:3] for ramp in P.values() for rgba in ramp}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(draw, x0, x1, y, color):
    if x0 <= x1:
        draw.rectangle([x0, y, x1, y], fill=color)


def validate_image(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    pix = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"RGB {(r, g, b)} at ({x}, {y}) is outside locked palette")


def draw_writing_box():
    """fa-lodge-roll-front-writing-box: 32x16 px."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Soft opaque floor contact shadow
    hline(draw, 4, 27, 14, P["ink"][0])
    put(img, 3, 14, P["ink"][1])
    put(img, 28, 14, P["ink"][1])
    put(img, 29, 13, P["ink"][1])

    # Outer wooden box frame & sloping wedge cheeks
    draw.rectangle([3, 2, 28, 13], fill=P["wood"][0])
    put(img, 4, 1, P["wood"][0])
    put(img, 27, 1, P["wood"][0])

    # Rolled leather tambour cover pushed back at rear top (x=5..26, y=1..4)
    hline(draw, 5, 26, 1, P["cha"][0])
    hline(draw, 6, 14, 2, P["cha"][6])
    hline(draw, 15, 21, 2, P["cha"][5])
    hline(draw, 22, 25, 2, P["cha"][4])
    put(img, 5, 2, P["cha"][2])
    put(img, 26, 2, P["cha"][1])

    hline(draw, 6, 15, 3, P["cha"][4])
    hline(draw, 16, 25, 3, P["cha"][3])
    # Coiled leather roll overlap crease & tambour slat ribs
    for sx in (7, 8, 10, 11, 12, 18, 19, 20, 22, 23):
        put(img, sx, 3, P["cha"][2])
    for sx in (9, 13, 17, 21):
        put(img, sx, 2, P["cha"][4])
        put(img, sx, 3, P["cha"][1])
    # Coiled roll spiral end hints
    put(img, 5, 3, P["cha"][1])
    put(img, 6, 3, P["cha"][5])
    put(img, 25, 3, P["cha"][2])
    put(img, 26, 3, P["cha"][0])

    # Lower tucked leather roll lip & central brass pull tab
    hline(draw, 5, 13, 4, P["cha"][2])
    hline(draw, 14, 26, 4, P["cha"][1])
    put(img, 14, 4, P["cha"][0])
    put(img, 15, 4, P["yellow"][4])
    put(img, 16, 4, P["yellow"][3])
    put(img, 17, 4, P["cha"][0])

    # Sloping wooden side cheeks (tall rear y=2..4 stepping down to low front y=9)
    for y in (2, 3, 4):
        put(img, 4, y, P["cedar"][5])
        put(img, 27, y, P["wood"][5])
    for y in (5, 6):
        put(img, 4, y, P["wood"][6])
        put(img, 27, y, P["wood"][4])
    for y in (7, 8):
        put(img, 4, y, P["wood"][5])
        put(img, 27, y, P["wood"][3])

    # Sunken dark baize writing recess (x=5..26, y=5..8)
    draw.rectangle([5, 5, 26, 8], fill=P["midori"][1])
    hline(draw, 5, 26, 5, P["darkwood"][0])
    for y in (5, 6, 7):
        put(img, 5, y, P["darkwood"][0])
    put(img, 5, 8, P["midori"][0])

    # Wooden partition & brass-capped glass inkwell on right side of recess
    put(img, 23, 5, P["wood"][2])
    put(img, 23, 6, P["wood"][4])
    put(img, 23, 7, P["wood"][4])
    put(img, 23, 8, P["wood"][3])
    put(img, 24, 6, P["yellow"][4])
    put(img, 25, 6, P["yellow"][2])
    put(img, 24, 7, P["glass"][4])
    put(img, 25, 7, P["glass"][2])
    put(img, 26, 6, P["midori"][0])
    put(img, 26, 7, P["midori"][0])
    put(img, 24, 8, P["midori"][0])
    put(img, 25, 8, P["midori"][0])

    # Thick cream journal in the sloping recess (x=6..22, y=5..8)
    draw.rectangle([6, 5, 22, 8], fill=P["cream"][0])
    # Left cream page
    draw.rectangle([7, 5, 13, 6], fill=P["cream"][6])
    hline(draw, 7, 13, 7, P["cream"][5])
    for tx in (8, 9, 11, 12):
        put(img, tx, 6, P["cream"][3])
    for tx in (8, 10, 11):
        put(img, tx, 7, P["cream"][3])

    # Spine gutter & crimson ribbon bookmark
    put(img, 14, 5, P["cream"][2])
    put(img, 14, 6, P["cream"][1])
    put(img, 14, 7, P["red"][3])
    put(img, 14, 8, P["red"][2])

    # Right cream page & right page-stack thickness
    draw.rectangle([15, 5, 20, 6], fill=P["cream"][5])
    hline(draw, 15, 20, 7, P["cream"][4])
    for tx in (16, 17, 19):
        put(img, tx, 6, P["cream"][2])
    for tx in (16, 18, 19):
        put(img, tx, 7, P["cream"][2])
    put(img, 21, 5, P["cream"][3])
    put(img, 21, 6, P["cream"][2])
    put(img, 21, 7, P["cream"][2])

    # Thick stacked cream page-block fore-edge at y=8
    left_stack = [P["cream"][3], P["cream"][4], P["cream"][3], P["cream"][3], P["cream"][4], P["cream"][3], P["cream"][2]]
    right_stack = [P["cream"][2], P["cream"][3], P["cream"][2], P["cream"][2], P["cream"][3], P["cream"][2], P["cream"][1]]
    for i, col in enumerate(left_stack):
        put(img, 7 + i, 8, col)
    for i, col in enumerate(right_stack):
        put(img, 15 + i, 8, col)

    # Low wedge front lip (y=9)
    hline(draw, 4, 15, 9, P["cedar"][5])
    hline(draw, 16, 26, 9, P["wood"][6])
    put(img, 27, 9, P["wood"][4])

    # Front vertical wooden face (y=10..12) showing wood grain & material depth
    hline(draw, 4, 15, 10, P["wood"][3])
    hline(draw, 16, 27, 10, P["wood"][2])
    hline(draw, 4, 15, 11, P["wood"][4])
    hline(draw, 16, 27, 11, P["wood"][3])
    hline(draw, 4, 15, 12, P["wood"][3])
    hline(draw, 16, 27, 12, P["wood"][2])

    for gx, gy, gc in [
        (7, 11, P["wood"][5]), (8, 11, P["wood"][5]), (9, 11, P["wood"][5]),
        (11, 12, P["wood"][2]), (12, 12, P["wood"][2]),
        (20, 11, P["wood"][2]), (21, 11, P["wood"][2]),
        (24, 12, P["wood"][1]), (25, 12, P["wood"][1]),
    ]:
        put(img, gx, gy, gc)

    # Central brass keyhole escutcheon
    put(img, 14, 10, P["yellow"][4])
    put(img, 15, 10, P["yellow"][5])
    put(img, 16, 10, P["yellow"][4])
    put(img, 17, 10, P["yellow"][3])
    put(img, 14, 11, P["yellow"][4])
    put(img, 15, 11, P["yellow"][0])
    put(img, 16, 11, P["yellow"][0])
    put(img, 17, 11, P["yellow"][2])
    put(img, 15, 12, P["yellow"][3])
    put(img, 16, 12, P["yellow"][2])

    # Brass corner reinforcement brackets (outlined in yellow[0])
    put(img, 3, 11, P["yellow"][0])
    put(img, 4, 11, P["yellow"][4])
    put(img, 3, 12, P["yellow"][0])
    put(img, 4, 12, P["yellow"][4])
    put(img, 5, 12, P["yellow"][3])
    hline(draw, 3, 5, 13, P["yellow"][0])

    put(img, 27, 11, P["yellow"][2])
    put(img, 28, 11, P["yellow"][0])
    put(img, 26, 12, P["yellow"][2])
    put(img, 27, 12, P["yellow"][1])
    put(img, 28, 12, P["yellow"][0])
    hline(draw, 26, 28, 13, P["yellow"][0])

    return img


def draw_woodcock_statue():
    """fa-standing-woodcock-statue: 32x32 px."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Contact shadow under pale rectangular plinth
    hline(draw, 4, 28, 30, P["ink"][0])
    put(img, 3, 30, P["concrete"][0])
    put(img, 29, 30, P["ink"][1])
    put(img, 29, 29, P["ink"][0])
    put(img, 29, 28, P["ink"][1])

    # Pale rectangular plinth in 3/4 top-down perspective (x=3..28, y=20..29)
    draw.rectangle([3, 20, 28, 29], fill=P["concrete"][0])

    # Plinth top plane (y=21..24)
    draw.rectangle([4, 21, 17, 23], fill=P["concrete"][6])
    draw.rectangle([18, 21, 27, 23], fill=P["concrete"][5])
    put(img, 8, 21, P["concrete"][5])
    put(img, 24, 22, P["concrete"][4])
    put(img, 26, 23, P["concrete"][4])
    hline(draw, 4, 19, 24, P["concrete"][6])
    hline(draw, 20, 27, 24, P["concrete"][5])

    # Soft cast shadows from walnut woodcock & bill onto pale plinth top
    draw.rectangle([15, 22, 23, 23], fill=P["concrete"][3])
    hline(draw, 17, 21, 22, P["concrete"][2])
    put(img, 14, 23, P["concrete"][4])
    put(img, 24, 23, P["concrete"][4])
    put(img, 5, 22, P["concrete"][3])
    put(img, 6, 22, P["concrete"][3])
    put(img, 5, 23, P["concrete"][4])
    put(img, 6, 23, P["concrete"][4])

    # Plinth front vertical face (y=25..28) with stepped molding & recessed panel
    hline(draw, 4, 16, 25, P["concrete"][3])
    hline(draw, 17, 27, 25, P["concrete"][2])
    draw.rectangle([4, 26, 13, 27], fill=P["concrete"][5])
    draw.rectangle([14, 26, 22, 27], fill=P["concrete"][4])
    draw.rectangle([23, 26, 27, 27], fill=P["concrete"][3])

    hline(draw, 7, 24, 26, P["concrete"][2])
    put(img, 7, 27, P["concrete"][2])
    hline(draw, 8, 17, 27, P["concrete"][4])
    hline(draw, 18, 24, 27, P["concrete"][3])

    hline(draw, 4, 15, 28, P["concrete"][3])
    hline(draw, 16, 26, 28, P["concrete"][2])
    put(img, 27, 28, P["concrete"][1])

    # Short carved walnut legs & feet planted on plinth top plane
    # Far foot
    put(img, 16, 19, P["darkwood"][0])
    put(img, 17, 19, P["darkwood"][2])
    put(img, 16, 20, P["darkwood"][0])
    put(img, 17, 20, P["wood"][2])
    put(img, 14, 21, P["darkwood"][0])
    put(img, 15, 21, P["wood"][2])
    put(img, 16, 21, P["wood"][2])
    put(img, 17, 21, P["darkwood"][0])

    # Near foot
    for ly in (19, 20, 21):
        put(img, 19, ly, P["darkwood"][0])
        put(img, 20, ly, P["wood"][4] if ly == 19 else P["wood"][3])
        put(img, 21, ly, P["darkwood"][0])
    put(img, 17, 22, P["darkwood"][0])
    put(img, 18, 22, P["wood"][4])
    put(img, 19, 22, P["wood"][3])
    put(img, 20, 22, P["wood"][2])
    put(img, 21, 22, P["darkwood"][0])

    # Carved walnut woodcock silhouette spans (y -> (x0, x1)) for head, squat body & tail
    body_spans = {
        2: (13, 16),
        3: (12, 17),
        4: (11, 18),
        5: (11, 18),
        6: (11, 19),
        7: (11, 22),
        8: (11, 24),
        9: (13, 25),
        10: (13, 26),
        11: (13, 29),
        12: (12, 29),
        13: (12, 28),
        14: (12, 27),
        15: (12, 26),
        16: (12, 25),
        17: (13, 24),
        18: (14, 22),
        19: (16, 20),
    }

    # Fill darkwood[0] outline first, then interior walnut shading
    for y, (x0, x1) in body_spans.items():
        hline(draw, x0, x1, y, P["darkwood"][0])

    for y in range(3, 19):
        x0, x1 = body_spans[y]
        prev_x0, prev_x1 = body_spans[y - 1]
        next_x0, next_x1 = body_spans[y + 1]
        for x in range(x0 + 1, x1):
            # Keep crisp 1px darkwood[0] outline wherever top or bottom boundary steps
            if x < prev_x0 or x > prev_x1 or x < next_x0 or x > next_x1:
                continue
            # Top-left lit walnut volume shading
            if y <= 6:
                col = P["wood"][6] if x <= 14 else P["wood"][5]
            elif y <= 10:
                if x <= 15:
                    col = P["wood"][5]
                elif x <= 22:
                    col = P["wood"][6] if y <= 9 else P["wood"][5]
                else:
                    col = P["wood"][4]
            elif y <= 14:
                if x <= 15:
                    col = P["wood"][6] if (x <= 14 and y <= 13) else P["wood"][5]
                elif x <= 23:
                    col = P["wood"][4]
                else:
                    col = P["wood"][3]
            elif y <= 16:
                if x <= 15:
                    col = P["wood"][4]
                elif x <= 21:
                    col = P["wood"][3]
                else:
                    col = P["wood"][2]
            else:
                col = P["wood"][3] if x <= 16 else P["darkwood"][3]
            put(img, x, y, col)

    # Transverse carved woodcock crown bands (top-back of head)
    put(img, 15, 3, P["darkwood"][3])
    put(img, 16, 3, P["wood"][3])
    put(img, 16, 4, P["darkwood"][3])
    put(img, 17, 4, P["wood"][3])
    put(img, 17, 5, P["darkwood"][3])
    put(img, 13, 3, P["cedar"][5])

    # Large high-set woodcock eye with polished highlight glint
    put(img, 14, 5, P["cedar"][5])
    put(img, 15, 5, P["darkwood"][0])
    put(img, 14, 6, P["darkwood"][0])
    put(img, 15, 6, P["darkwood"][1])

    # Dorsal mantle grain & sculpted folded wing relief
    for wx, wy, wc in [
        (20, 8, P["wood"][4]), (21, 9, P["wood"][4]), (22, 9, P["wood"][4]),
        # Wing contour groove
        (18, 10, P["wood"][3]), (19, 10, P["darkwood"][3]), (20, 10, P["darkwood"][3]), (21, 11, P["wood"][3]),
        (16, 12, P["wood"][3]), (16, 13, P["darkwood"][3]), (16, 14, P["darkwood"][3]), (17, 15, P["darkwood"][2]),
        # Wing covert highlight & carved feather barring
        (17, 11, P["wood"][5]), (18, 11, P["wood"][5]), (19, 11, P["wood"][5]),
        (17, 12, P["wood"][5]), (18, 12, P["wood"][5]), (20, 12, P["wood"][5]),
        (19, 12, P["darkwood"][3]), (21, 12, P["darkwood"][3]),
        (18, 13, P["wood"][5]), (20, 13, P["darkwood"][3]), (22, 13, P["darkwood"][3]),
        (19, 14, P["darkwood"][3]), (21, 14, P["darkwood"][3]), (23, 14, P["darkwood"][2]),
        (20, 15, P["darkwood"][2]), (22, 15, P["darkwood"][2]), (24, 15, P["darkwood"][2]),
        # Cocked tail tip highlight
        (27, 12, P["wood"][5]), (28, 12, P["wood"][4]), (26, 13, P["darkwood"][2]), (27, 13, P["darkwood"][2]),
        # Shaded lower belly curve
        (17, 18, P["darkwood"][2]), (18, 18, P["darkwood"][2]), (19, 18, P["darkwood"][2]), (20, 18, P["darkwood"][2]),
    ]:
        put(img, wx, wy, wc)

    # Long straight walnut bill angled steeply down-left to meet the plinth base ahead of body
    bill_rows = [
        (8, 10, 12, P["wood"][5]),
        (9, 10, 12, P["wood"][5]),
        (10, 9, 11, P["wood"][5]),
        (11, 9, 11, P["wood"][5]),
        (12, 8, 10, P["wood"][5]),
        (13, 8, 10, P["wood"][4]),
        (14, 7, 9, P["wood"][4]),
        (15, 7, 9, P["wood"][4]),
        (16, 6, 8, P["wood"][4]),
        (17, 6, 8, P["wood"][3]),
        (18, 5, 7, P["wood"][3]),
        (19, 5, 7, P["wood"][3]),
        (20, 4, 6, P["wood"][3]),
        (21, 4, 6, P["wood"][2]),
    ]
    for by, bx0, bx1, bmid in bill_rows:
        put(img, bx0, by, P["darkwood"][0])
        put(img, bx0 + 1, by, bmid)
        put(img, bx1, by, P["darkwood"][0])
    # Seamlessly connect bill base into lore/face at y=8..9
    put(img, 12, 8, P["wood"][5])
    put(img, 12, 9, P["darkwood"][1])
    # Bill tip anchored directly onto pale plinth top plane at y=22
    put(img, 4, 22, P["darkwood"][0])
    put(img, 5, 22, P["darkwood"][1])

    return img


def draw_felt_slipper_nest():
    """fa-lodge-felt-slipper-nest: 32x16 px."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Floor contact shadows under both nested overshoes
    hline(draw, 5, 9, 11, P["ink"][0])
    put(img, 4, 11, P["pavement"][0])
    put(img, 3, 10, P["pavement"][0])

    hline(draw, 11, 25, 14, P["ink"][0])
    put(img, 10, 14, P["pavement"][0])
    put(img, 26, 14, P["pavement"][0])
    put(img, 27, 13, P["pavement"][0])

    # --- OVERSHOE 1 (Back/lower charcoal felt overshoe, pointing LEFT, x=2..22, y=1..10) ---
    back_spans = [
        (1, 15, 20),
        (2, 3, 4),
        (2, 10, 21),
        (3, 2, 5),
        (3, 8, 22),
        (4, 2, 22),
        (5, 2, 22),
        (6, 2, 16),
        (7, 2, 14),
        (8, 3, 12),
        (9, 4, 11),
        (10, 5, 10),
    ]
    for y, x0, x1 in back_spans:
        hline(draw, x0, x1, y, P["kuro"][0])

    # Fill Overshoe 1 charcoal felt interior (slightly receding tone so overlap reads cleanly)
    hline(draw, 15, 20, 2, P["kuro"][3])
    hline(draw, 11, 13, 3, P["kuro"][4])
    hline(draw, 14, 21, 3, P["kuro"][3])
    put(img, 21, 3, P["kuro"][2])
    put(img, 3, 3, P["kuro"][5])
    put(img, 4, 3, P["cream"][4])  # Top stitch on upcurved left toe peak

    hline(draw, 3, 5, 4, P["kuro"][4])
    put(img, 3, 4, P["kuro"][5])
    hline(draw, 8, 13, 4, P["kuro"][4])
    hline(draw, 14, 21, 4, P["kuro"][2])

    hline(draw, 3, 12, 5, P["kuro"][3])
    put(img, 3, 5, P["kuro"][4])
    hline(draw, 13, 21, 5, P["kuro"][2])

    hline(draw, 3, 12, 6, P["kuro"][3])
    hline(draw, 3, 11, 7, P["kuro"][2])
    hline(draw, 4, 11, 8, P["kuro"][2])
    hline(draw, 5, 10, 9, P["kuro"][1])

    # Upcurved left toe ridge stitching & sole welt stitching
    put(img, 4, 4, P["kuro"][2])
    put(img, 5, 5, P["cream"][4])
    put(img, 6, 5, P["kuro"][2])
    put(img, 7, 5, P["cream"][3])
    put(img, 8, 5, P["kuro"][2])
    put(img, 9, 5, P["cream"][3])

    put(img, 3, 7, P["cream"][3])
    put(img, 4, 8, P["wood"][2])
    put(img, 5, 9, P["cream"][4])
    put(img, 6, 9, P["wood"][2])
    put(img, 7, 9, P["cream"][3])
    put(img, 8, 9, P["wood"][2])
    put(img, 9, 9, P["cream"][3])

    # --- OVERSHOE 2 (Front/upper charcoal felt overshoe, pointing RIGHT, x=9..29, y=3..13) ---
    front_spans = [
        (3, 11, 18),
        (3, 27, 28),
        (4, 10, 23),
        (4, 26, 29),
        (5, 10, 29),
        (6, 9, 29),
        (7, 9, 29),
        (8, 9, 29),
        (9, 9, 28),
        (10, 9, 28),
        (11, 9, 27),
        (12, 10, 26),
        (13, 11, 25),
    ]
    for y, x0, x1 in front_spans:
        hline(draw, x0, x1, y, P["kuro"][0])

    # Left rounded heel & front side wall of Overshoe 2
    for y in range(5, 9):
        put(img, 10, y, P["kuro"][5])
    for y in (9, 10):
        put(img, 10, y, P["kuro"][4])
    put(img, 10, 11, P["wood"][2])

    hline(draw, 11, 14, 10, P["kuro"][4])
    hline(draw, 15, 18, 10, P["kuro"][3])
    hline(draw, 11, 18, 11, P["kuro"][2])

    # Broad rounded charcoal felt vamp (x=19..25, y=5..11)
    hline(draw, 19, 23, 5, P["kuro"][4])
    put(img, 20, 5, P["kuro"][5])
    put(img, 21, 5, P["kuro"][5])
    put(img, 22, 5, P["kuro"][5])

    hline(draw, 19, 25, 6, P["kuro"][4])
    put(img, 20, 6, P["kuro"][5])
    hline(draw, 19, 25, 7, P["kuro"][4])
    put(img, 21, 7, P["kuro"][5])
    put(img, 23, 7, P["kuro"][3])

    hline(draw, 19, 25, 8, P["kuro"][3])
    hline(draw, 19, 25, 9, P["kuro"][3])
    hline(draw, 19, 25, 10, P["kuro"][2])
    hline(draw, 19, 25, 11, P["kuro"][1])

    # Right upcurved stitched toe (x=25..29, y=3..11)
    put(img, 27, 4, P["kuro"][5])
    put(img, 28, 4, P["cream"][5])  # Top stitch on upcurved right toe peak
    put(img, 26, 5, P["kuro"][5])
    put(img, 27, 5, P["kuro"][2])
    put(img, 28, 5, P["kuro"][4])
    put(img, 26, 6, P["cream"][4])
    put(img, 27, 6, P["kuro"][4])
    put(img, 28, 6, P["kuro"][3])
    put(img, 26, 7, P["kuro"][3])
    put(img, 27, 7, P["kuro"][3])
    put(img, 28, 7, P["kuro"][2])
    put(img, 26, 8, P["kuro"][3])
    put(img, 27, 8, P["kuro"][2])
    put(img, 28, 8, P["cream"][3])
    put(img, 26, 9, P["kuro"][2])
    put(img, 27, 9, P["kuro"][1])
    put(img, 26, 10, P["kuro"][1])
    put(img, 27, 10, P["cream"][3])
    put(img, 26, 11, P["wood"][1])

    # Center toe-seam stitching curving up right toe bridge
    put(img, 25, 6, P["kuro"][2])
    put(img, 24, 6, P["cream"][4])
    put(img, 23, 6, P["kuro"][2])
    put(img, 22, 6, P["cream"][3])

    # Full bottom welt stitching along Overshoe 2 sole (y=12)
    for wx in range(11, 26):
        if wx % 2 == 1:
            col = P["cream"][4] if wx <= 16 else P["cream"][3]
        else:
            col = P["wood"][2] if wx <= 19 else P["wood"][1]
        put(img, wx, 12, col)

    # ONE deep cream-lined opening on Overshoe 2 (x=11..19, y=4..9)
    # Fluffy rolled cream fleece rim & deep shaded footwell tunnel heading right
    rim_y4 = [
        P["cream"][4], P["cream"][6], P["cream"][6], P["cream"][5],
        P["cream"][5], P["cream"][4], P["cream"][4], P["cream"][3],
    ]
    for i, c in enumerate(rim_y4):
        put(img, 11 + i, 4, c)

    row_y5 = [
        P["cream"][6], P["cream"][3], P["cream"][2], P["cream"][2],
        P["cream"][1], P["cream"][1], P["cream"][0], P["cream"][4], P["cream"][3],
    ]
    for i, c in enumerate(row_y5):
        put(img, 11 + i, 5, c)

    row_y6 = [
        P["cream"][6], P["cream"][4], P["cream"][3], P["cream"][2],
        P["cream"][1], P["cream"][0], P["cream"][0], P["cream"][3], P["cream"][2],
    ]
    for i, c in enumerate(row_y6):
        put(img, 11 + i, 6, c)

    row_y7 = [
        P["cream"][5], P["cream"][4], P["cream"][3], P["cream"][3],
        P["cream"][2], P["cream"][1], P["cream"][0], P["cream"][4], P["cream"][3],
    ]
    for i, c in enumerate(row_y7):
        put(img, 11 + i, 7, c)

    rim_y8 = [
        P["cream"][4], P["cream"][6], P["cream"][6], P["cream"][6],
        P["cream"][5], P["cream"][5], P["cream"][4], P["cream"][3],
    ]
    for i, c in enumerate(rim_y8):
        put(img, 11 + i, 8, c)

    hline(draw, 12, 17, 9, P["cream"][0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-roll-front-writing-box", (32, 16), draw_writing_box),
        ("fa-standing-woodcock-statue", (32, 32), draw_woodcock_statue),
        ("fa-lodge-felt-slipper-nest", (32, 16), draw_felt_slipper_nest),
    ]

    for sprite_id, size, builder in sprites:
        img = builder()
        validate_image(img, size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()