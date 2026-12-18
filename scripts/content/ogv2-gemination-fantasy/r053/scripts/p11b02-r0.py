import os
import random
import sys
from PIL import Image, ImageDraw

random.seed(42)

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
VALID_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, color)


def rect(img, draw, x0, y0, x1, y1, color):
    draw.rectangle([x0, y0, x1, y1], fill=color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel {idx}")
        if a == 255 and (r, g, b) not in VALID_RGBS:
            raise ValueError(f"{sprite_id}: RGB {(r, g, b)} not in locked palette at pixel {idx}")


def draw_maple_key_caddy():
    """32x16 3/4 top-down open wooden tea box filled with loose tea, lid carved with twin winged maple seeds."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    floorwood = PAL["floorwood"]
    darkwood = PAL["darkwood"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    foliage = PAL["foliage"]
    moss = PAL["moss"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # Soft opaque contact shadow underneath the box and feet
    hline(img, 7, 24, 15, ink[0])
    px(img, 29, 14, pavement[0])
    px(img, 29, 15, pavement[0])

    # --- Open back-hinged wooden lid (y=0..6, x=4..27) ---
    hline(img, 5, 26, 0, wood[0])
    vline(img, 4, 1, 6, wood[0])
    vline(img, 27, 1, 6, wood[0])
    # Slight 3D right thickness edge on open lid
    vline(img, 28, 2, 6, wood[0])
    vline(img, 27, 2, 5, wood[2])

    # Lit top/left bevel and shaded right/bottom frame of open lid
    hline(img, 5, 18, 1, cedar[5])
    hline(img, 19, 25, 1, cedar[4])
    px(img, 26, 1, cedar[3])
    px(img, 5, 1, cedar[6])
    vline(img, 5, 2, 5, cedar[5])
    vline(img, 26, 2, 5, wood[4])
    hline(img, 5, 26, 6, wood[2])

    # Dark recessed lid panel (x=6..25, y=2..5)
    rect(img, draw, 6, 2, 25, 5, wood[2])
    hline(img, 6, 25, 2, wood[1])
    vline(img, 6, 2, 5, wood[1])

    # Carved relief: pair of winged maple seeds (maple keys / samaras)
    # Central stem and V-junction
    px(img, 15, 2, cedar[4])
    px(img, 15, 3, cedar[5])
    px(img, 16, 3, wood[4])
    px(img, 15, 4, cedar[4])
    px(img, 16, 4, cedar[3])

    # Twin plump central seed pods (left x=13..14, right x=17..18) with dark split
    px(img, 13, 4, cream[5])
    px(img, 14, 4, cedar[6])
    px(img, 13, 5, cedar[5])
    px(img, 14, 5, cedar[4])

    px(img, 15, 5, wood[0])
    px(img, 16, 5, wood[0])

    px(img, 17, 4, cedar[6])
    px(img, 18, 4, cedar[5])
    px(img, 17, 5, cedar[4])
    px(img, 18, 5, cedar[3])

    # Left samara wing sweeping up-left (x=7..12, y=2..5)
    px(img, 12, 4, cedar[5])
    px(img, 11, 3, cedar[6])
    px(img, 10, 3, cedar[6])
    px(img, 9, 2, cream[4])
    px(img, 8, 2, cream[4])
    px(img, 7, 2, cedar[6])

    px(img, 12, 5, cedar[3])
    px(img, 11, 4, cedar[4])
    px(img, 10, 4, floorwood[4])
    px(img, 9, 3, cedar[5])
    px(img, 8, 3, cedar[4])
    px(img, 7, 3, cedar[4])
    px(img, 9, 4, cedar[3])
    px(img, 8, 4, wood[4])
    hline(img, 7, 11, 5, wood[0])

    # Right samara wing sweeping up-right (x=19..24, y=2..5)
    px(img, 19, 4, cedar[5])
    px(img, 20, 3, cedar[5])
    px(img, 21, 3, cedar[6])
    px(img, 22, 2, cedar[6])
    px(img, 23, 2, cedar[6])
    px(img, 24, 2, cedar[5])

    px(img, 19, 5, cedar[3])
    px(img, 20, 4, cedar[4])
    px(img, 21, 4, floorwood[4])
    px(img, 22, 3, cedar[4])
    px(img, 23, 3, cedar[4])
    px(img, 24, 3, cedar[3])
    px(img, 22, 4, cedar[3])
    px(img, 23, 4, wood[4])
    hline(img, 20, 24, 5, wood[0])

    # Brass hinges joining lid and box at y=6
    px(img, 8, 6, yellow[5])
    px(img, 9, 6, yellow[3])
    px(img, 22, 6, yellow[4])
    px(img, 23, 6, yellow[2])

    # --- Open Box Top Plane & Loose Tea Interior (y=7..11, x=3..28) ---
    vline(img, 3, 7, 15, wood[0])
    vline(img, 28, 7, 15, wood[0])

    # Left and right thick wooden box rims
    vline(img, 4, 7, 10, cedar[5])
    vline(img, 5, 7, 10, cedar[4])
    px(img, 4, 7, cedar[6])
    vline(img, 26, 7, 10, cedar[3])
    vline(img, 27, 7, 10, wood[4])

    # Loose dark tea leaf bed (x=6..25, y=7..10)
    rect(img, draw, 6, 7, 25, 10, foliage[1])
    hline(img, 6, 25, 7, foliage[0])
    vline(img, 6, 7, 10, foliage[0])
    vline(img, 25, 7, 10, darkwood[1])

    # Organic heaped tea leaf clusters (dark roasted leaves + cured green tea tips)
    dark_tea_pts = [
        (8, 9), (11, 10), (14, 8), (15, 9), (19, 10), (22, 9), (23, 8), (24, 10), (12, 10)
    ]
    for tx, ty in dark_tea_pts:
        px(img, tx, ty, darkwood[1])

    mid_tea_pts = [
        (7, 8), (7, 9), (8, 8), (9, 9), (9, 10), (11, 8), (12, 8), (12, 9),
        (13, 9), (13, 10), (15, 8), (16, 8), (16, 9), (17, 9), (17, 10),
        (19, 8), (20, 8), (20, 9), (21, 9), (21, 10), (23, 9), (24, 8), (24, 9),
    ]
    for tx, ty in mid_tea_pts:
        px(img, tx, ty, foliage[2])

    lit_tea_pts = [
        (8, 7), (9, 7), (9, 8), (10, 8), (10, 9), (12, 7), (13, 8),
        (16, 7), (17, 7), (17, 8), (18, 8), (18, 9), (20, 7), (21, 8), (15, 10),
    ]
    for tx, ty in lit_tea_pts:
        px(img, tx, ty, foliage[3])

    bright_tea_pts = [
        (9, 8, foliage[4]), (10, 8, moss[2]), (13, 8, foliage[4]),
        (17, 8, foliage[4]), (18, 8, moss[2]), (21, 8, moss[2]), (11, 9, moss[2]),
    ]
    for tx, ty, col in bright_tea_pts:
        px(img, tx, ty, col)

    # --- Front 3/4 Wooden Face of Box (y=11..15, x=3..28) ---
    hline(img, 4, 13, 11, cedar[5])
    px(img, 4, 11, cedar[6])
    hline(img, 18, 24, 11, cedar[4])
    hline(img, 25, 27, 11, cedar[3])

    # Left & right corner stiles
    px(img, 4, 12, cedar[4])
    px(img, 4, 13, cedar[3])
    px(img, 27, 12, wood[2])
    px(img, 27, 13, wood[1])

    # Front wood grain planks shaded from top-left to bottom-right
    hline(img, 5, 13, 12, cedar[3])
    px(img, 6, 12, cedar[4])
    px(img, 7, 12, cedar[4])
    hline(img, 5, 13, 13, wood[4])
    hline(img, 8, 12, 13, wood[3])

    hline(img, 18, 23, 12, wood[4])
    hline(img, 24, 26, 12, wood[3])
    hline(img, 18, 22, 13, wood[3])
    hline(img, 23, 26, 13, wood[2])

    # Brass lock plate / keyhole clasp in center (x=14..17, y=11..13)
    px(img, 14, 11, yellow[5])
    px(img, 15, 11, yellow[4])
    px(img, 16, 11, yellow[4])
    px(img, 17, 11, yellow[2])

    px(img, 14, 12, yellow[4])
    px(img, 15, 12, yellow[0])
    px(img, 16, 12, yellow[3])
    px(img, 17, 12, yellow[1])

    px(img, 14, 13, yellow[0])
    px(img, 15, 13, yellow[2])
    px(img, 16, 13, yellow[1])
    px(img, 17, 13, yellow[0])

    # Bottom wooden base molding and sturdy bracket feet
    hline(img, 3, 28, 14, wood[0])
    px(img, 4, 14, wood[3])
    px(img, 5, 14, wood[3])
    px(img, 26, 14, wood[2])
    px(img, 27, 14, wood[1])
    hline(img, 3, 6, 15, wood[0])
    hline(img, 25, 28, 15, wood[0])

    return img


def draw_pear_bellows():
    """32x16 3/4 top-down hand bellows: pear wooden board, pleated green leather edge, two handles, brass nozzle."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    floorwood = PAL["floorwood"]
    yellow = PAL["yellow"]
    foliage = PAL["foliage"]
    green = PAL["green"]
    midori = PAL["midori"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # Pear wooden top board vertical bounds (yt, yb) for x = 7..23
    pear_bounds = {
        7: (3, 10),
        8: (2, 11),
        9: (2, 11),
        10: (2, 11),
        11: (2, 11),
        12: (2, 11),
        13: (2, 11),
        14: (3, 10),
        15: (3, 10),
        16: (4, 9),
        17: (4, 9),
        18: (4, 9),
        19: (5, 8),
        20: (5, 8),
        21: (5, 8),
        22: (5, 8),
        23: (5, 8),
    }

    # --- 1. Upper & Lower Pleated Green Leather Edge + Bottom Wooden Cheek ---
    for x in range(8, 24):
        yt, yb = pear_bounds[x]
        is_ridge = (x % 2 == 1)

        # Upper pleated leather trim peeking out above the wooden board
        if x <= 17:
            px(img, x, yt - 2, foliage[0])
            px(img, x, yt - 1, green[3] if is_ridge else green[1])
        else:
            px(img, x, yt - 1, foliage[0])

        # 3/4 front-facing pleated green leather accordion folds below the top board
        if x <= 13:
            # 2 rows of crisp accordion folds + lower wooden cheek rim + shadow
            px(img, x, yb + 1, green[3] if is_ridge else green[1])
            px(img, x, yb + 2, green[2] if is_ridge else midori[1])
            if 9 <= x <= 13:
                px(img, x, yb + 3, wood[0])
                px(img, x, yb + 4, ink[0])
            else:
                px(img, x, yb + 3, foliage[0])
                px(img, x, yb + 4, pavement[0])
        elif x <= 18:
            px(img, x, yb + 1, green[3] if is_ridge else green[1])
            px(img, x, yb + 2, green[2] if is_ridge else midori[1])
            px(img, x, yb + 3, wood[0])
            px(img, x, yb + 4, ink[0] if x <= 16 else pavement[0])
        else:
            px(img, x, yb + 1, green[2] if is_ridge else green[1])
            px(img, x, yb + 2, foliage[0])
            px(img, x, yb + 3, pavement[0])

    # Close outer green leather contour steps cleanly
    px(img, 7, 1, foliage[0])
    px(img, 7, 2, green[2])
    px(img, 7, 11, green[1])
    px(img, 7, 12, foliage[0])
    px(img, 14, 1, foliage[0])
    px(img, 18, 2, foliage[0])

    # Pleated green leather gusset peeking into the notch between the two handles (x=5..6, y=6..7)
    px(img, 5, 6, foliage[0])
    px(img, 5, 7, foliage[0])
    px(img, 6, 6, green[2])
    px(img, 6, 7, green[1])

    # --- 2. Pear-Shaped Wooden Top Board (x=7..23) ---
    for x in range(7, 24):
        yt, yb = pear_bounds[x]
        px(img, x, yt, wood[0])
        px(img, x, yb, wood[0])
        for y in range(yt + 1, yb):
            # Top-left directional lighting and warm wood grain across the pear board
            if y == yt + 1 and x <= 16:
                col = cedar[6] if x <= 11 else cedar[5]
            elif y <= yt + 2 and x <= 19:
                col = cedar[5] if x <= 13 else cedar[4]
            elif y >= yb - 1:
                col = wood[4] if x <= 14 else wood[3]
            else:
                # Subtle horizontal wood-grain variation
                if (y == 5 and 9 <= x <= 18) or (y == 8 and 9 <= x <= 15):
                    col = floorwood[4] if x <= 14 else cedar[3]
                else:
                    col = cedar[4] if x <= 16 else cedar[3]
            px(img, x, y, col)

    # Curved wood outline inside the notch between the two handles at x=7, y=6..7
    px(img, 7, 6, wood[0])
    px(img, 7, 7, wood[0])

    # Decorative brass perimeter tacks around the pear wooden board
    px(img, 9, 3, yellow[5])
    px(img, 13, 3, yellow[5])
    px(img, 17, 5, yellow[4])
    px(img, 21, 6, yellow[4])
    px(img, 9, 10, yellow[3])
    px(img, 13, 10, yellow[3])
    px(img, 17, 8, yellow[2])

    # Central brass-ringed air-valve hole on the wooden board (x=11..13, y=5..7)
    px(img, 12, 6, wood[0])
    px(img, 12, 5, yellow[5])
    px(img, 11, 6, yellow[4])
    px(img, 13, 6, yellow[2])
    px(img, 12, 7, yellow[1])

    # --- 3. Two Turned Wooden Handles at the Round Left End (x=1..6) ---
    # Upper handle (y=2..5, leaving y=6..7 completely transparent at x=0..4)
    px(img, 1, 3, wood[0])
    px(img, 1, 4, wood[0])
    px(img, 2, 2, wood[0])
    px(img, 3, 2, wood[0])
    px(img, 2, 5, wood[0])
    px(img, 3, 5, wood[0])
    px(img, 2, 3, cedar[6])
    px(img, 3, 3, cedar[5])
    px(img, 2, 4, cedar[4])
    px(img, 3, 4, wood[4])
    # Narrow turned grip neck (x=4)
    px(img, 4, 3, wood[0])
    px(img, 4, 4, cedar[5])
    px(img, 4, 5, wood[0])
    # Brass collar ferrule (x=5..6)
    px(img, 5, 3, yellow[0])
    px(img, 6, 3, yellow[0])
    px(img, 5, 4, yellow[5])
    px(img, 6, 4, yellow[3])
    px(img, 5, 5, yellow[0])
    px(img, 6, 5, yellow[0])

    # Lower handle (y=8..11, separated from upper handle by transparent gap y=6..7)
    px(img, 1, 9, wood[0])
    px(img, 1, 10, wood[0])
    px(img, 2, 8, wood[0])
    px(img, 3, 8, wood[0])
    px(img, 2, 11, wood[0])
    px(img, 3, 11, wood[0])
    px(img, 2, 9, cedar[5])
    px(img, 3, 9, cedar[4])
    px(img, 2, 10, wood[4])
    px(img, 3, 10, wood[3])
    # Narrow turned grip neck (x=4)
    px(img, 4, 8, wood[0])
    px(img, 4, 9, cedar[4])
    px(img, 4, 10, wood[0])
    # Brass collar ferrule (x=5..6)
    px(img, 5, 8, yellow[0])
    px(img, 6, 8, yellow[0])
    px(img, 5, 9, yellow[4])
    px(img, 6, 9, yellow[2])
    px(img, 5, 10, yellow[0])
    px(img, 6, 10, yellow[0])
    # Contact shadow under lower handle
    px(img, 2, 12, pavement[0])
    px(img, 3, 12, pavement[0])
    hline(img, 4, 6, 11, pavement[0])

    # --- 4. Stepped Cylindrical Brass Nozzle at the Narrow Right End (x=24..30) ---
    # Wide brass bolster collar (x=24..25, y=4..9)
    hline(img, 24, 25, 4, yellow[0])
    px(img, 24, 5, yellow[5])
    px(img, 25, 5, yellow[4])
    px(img, 24, 6, yellow[4])
    px(img, 25, 6, yellow[3])
    px(img, 24, 7, yellow[3])
    px(img, 25, 7, yellow[2])
    px(img, 24, 8, yellow[1])
    px(img, 25, 8, yellow[1])
    hline(img, 24, 25, 9, yellow[0])
    hline(img, 24, 25, 10, pavement[0])

    # Tapered brass nozzle pipe (x=26..30, y=5..8)
    hline(img, 26, 30, 5, yellow[0])
    px(img, 26, 6, yellow[5])
    px(img, 27, 6, yellow[5])
    px(img, 28, 6, yellow[4])
    px(img, 29, 6, yellow[4])
    px(img, 30, 6, yellow[3])

    px(img, 26, 7, yellow[3])
    px(img, 27, 7, yellow[3])
    px(img, 28, 7, yellow[2])
    px(img, 29, 7, yellow[1])
    px(img, 30, 7, yellow[0])  # Dark nozzle bore opening

    hline(img, 26, 30, 8, yellow[0])
    hline(img, 26, 29, 9, pavement[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-maple-key-caddy", (32, 16), draw_maple_key_caddy()),
        ("fa-elven-pear-bellows", (32, 16), draw_pear_bellows()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()