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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RAMPS = {name: [hex_to_rgb(h) + (255,) for h in shades] for name, shades in PALETTE.items()}
ALLOWED_RGB = {hex_to_rgb(h) for shades in PALETTE.values() for h in shades}
TRANSPARENT = (0, 0, 0, 0)


def c(ramp, idx):
    return RAMPS[ramp][idx]


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, color)


def rect(draw, x1, y1, x2, y2, color):
    draw.rectangle([x1, y1, x2, y2], fill=color)


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette color {(r, g, b)} at ({x}, {y})")


def draw_heel_of_ham_pie():
    """32x16: Tall rectangular pie on a footed oak board, pinched golden ridge on top,
    one thick slice tipped forward to show a pink centre and pale crust."""
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadows around the two elevated oak feet (open gap between feet)
    for x, shade in [(3, 1), (4, 0), (9, 0), (10, 1), (21, 1), (22, 0), (27, 0), (28, 1)]:
        put(img, x, 15, c("ink", shade))
    put(img, 9, 14, c("ink", 0))
    put(img, 22, 14, c("ink", 0))

    # 2. Footed oak board: two block feet at y=14..15
    # Left foot (x=5..8, y=14..15)
    put(img, 5, 14, c("wood", 0))
    put(img, 6, 14, c("wood", 4))
    put(img, 7, 14, c("wood", 3))
    put(img, 8, 14, c("wood", 0))
    hline(img, 5, 8, 15, c("wood", 0))

    # Right foot (x=23..26, y=14..15)
    put(img, 23, 14, c("wood", 0))
    put(img, 24, 14, c("wood", 3))
    put(img, 25, 14, c("wood", 2))
    put(img, 26, 14, c("wood", 0))
    hline(img, 23, 26, 15, c("wood", 0))

    # Oak board 3/4 top deck (y=8..11) and front thickness (y=12..13)
    hline(img, 3, 28, 8, c("wood", 0))
    put(img, 2, 9, c("wood", 0))
    put(img, 29, 9, c("wood", 0))
    for x in range(3, 29):
        sh = 6 if x < 8 else (5 if x < 21 else 4)
        put(img, x, 9, c("wood", sh))

    for y in (10, 11):
        put(img, 1, y, c("wood", 0))
        put(img, 30, y, c("wood", 0))
        for x in range(2, 30):
            if y == 10:
                sh = 6 if x < 7 else (5 if x < 22 else 4)
                if x in (9, 19, 25):
                    sh = max(3, sh - 1)
            else:
                # Front-top bevel catching top-left light
                sh = 6 if x < 15 else (5 if x < 26 else 3)
            put(img, x, y, c("wood", sh))

    # Front vertical edge of oak board (y=12) + bottom outline (y=13)
    put(img, 1, 12, c("wood", 0))
    put(img, 30, 12, c("wood", 0))
    for x in range(2, 30):
        sh = 4 if x < 11 else (3 if x < 22 else 2)
        if x in (6, 7, 15, 16):
            sh = min(5, sh + 1)
        put(img, x, 12, c("wood", sh))
    hline(img, 2, 29, 13, c("wood", 0))

    # Cast shadows of pie & slice onto the oak board surface
    put(img, 3, 10, c("wood", 3))
    put(img, 3, 11, c("wood", 2))
    put(img, 28, 10, c("wood", 2))
    put(img, 28, 11, c("wood", 1))
    put(img, 29, 11, c("wood", 2))

    # 3. Tall rectangular heel-of-ham pie (x=4..17, y=0..11)
    # Scalloped pinched golden ridge across top crest (y=0..1)
    pinch_peaks = [(6, 7), (9, 10), (12, 13), (15, 16)]
    for x1, x2 in pinch_peaks:
        hline(img, x1, x2, 0, c("yellow", 0))
    for x in (5, 8, 11, 14, 17):
        put(img, x, 1, c("yellow", 0))
    put(img, 6, 1, c("yellow", 5))
    put(img, 7, 1, c("yellow", 4))
    put(img, 9, 1, c("yellow", 5))
    put(img, 10, 1, c("yellow", 4))
    put(img, 12, 1, c("yellow", 5))
    put(img, 13, 1, c("yellow", 4))
    put(img, 15, 1, c("yellow", 4))
    put(img, 16, 1, c("yellow", 3))

    # Pie 3/4 top plane (y=2..4, 5 rows total with crest = ~42% of 12px pie height)
    vline(img, 4, 2, 10, c("yellow", 0))
    for x in range(5, 16):
        # Row 2: golden glazed top behind central pinched seam
        if x in (6, 9, 12):
            put(img, x, 2, c("yellow", 5))
        elif x in (7, 10, 13, 15):
            put(img, x, 2, c("yellow", 4))
        else:
            put(img, x, 2, c("orange", 3))

        # Row 3: raised central pinched golden pastry ridge
        if x in (5, 6, 9, 12):
            put(img, x, 3, c("yellow", 5))
        elif x in (7, 10, 13, 15):
            put(img, x, 3, c("orange", 2))
        else:
            put(img, x, 3, c("yellow", 4))

        # Row 4: front crimped golden rim of top plane
        if x in (5, 6, 8, 11, 14):
            put(img, x, 4, c("yellow", 5) if x < 12 else c("yellow", 4))
        elif x in (7, 10, 13):
            put(img, x, 4, c("orange", 3))
        else:
            put(img, x, 4, c("yellow", 4))

    # Pie front vertical golden-baked crust wall (y=5..10, x=5..14)
    for y in range(5, 11):
        for x in range(5, 15):
            if x == 5:
                col = c("yellow", 4) if y < 8 else (c("yellow", 3) if y < 10 else c("orange", 3))
            elif y == 5:
                # Slight crease under crimped rim
                col = c("yellow", 3) if x in (7, 10, 13) else c("orange", 2)
            elif y == 10:
                col = c("yellow", 2) if x < 10 else c("orange", 1)
            else:
                # Molded vertical pastry ribs
                if x in (7, 10):
                    col = c("yellow", 4) if y < 8 else c("yellow", 3)
                elif x == 13:
                    col = c("yellow", 3) if y < 8 else c("orange", 3)
                elif x < 10:
                    col = c("orange", 4) if y < 8 else c("yellow", 3)
                else:
                    col = c("orange", 3) if y < 9 else c("orange", 2)
            put(img, x, y, col)

    # Exposed vertical cut cross-section on the right end of the standing pie (x=15..17, y=2..10)
    put(img, 16, 2, c("cream", 5))
    put(img, 17, 2, c("yellow", 0))
    put(img, 15, 3, c("cream", 6))
    put(img, 16, 3, c("pink", 3))
    put(img, 17, 3, c("yellow", 0))
    put(img, 15, 4, c("cream", 6))
    put(img, 16, 4, c("pink", 4))
    put(img, 17, 4, c("yellow", 0))
    for y in range(5, 10):
        put(img, 15, y, c("cream", 5 if y < 8 else 4))
        put(img, 16, y, c("pink", 3 if y in (5, 7) else 2))
    put(img, 15, 10, c("cream", 4))
    put(img, 16, 10, c("cream", 3))

    # Pie base outline sitting on oak board
    hline(img, 5, 16, 11, c("yellow", 0))

    # 4. One thick slice tipped forward onto the right half of the board (x=17..28, y=5..12)
    hline(img, 18, 26, 5, c("yellow", 0))
    # Left separation outline so tipped slice pops forward from standing pie cut face
    put(img, 17, 6, c("yellow", 0))
    for y in (7, 8, 9):
        put(img, 17, y, c("cream", 0))
    put(img, 17, 10, c("yellow", 0))
    put(img, 17, 11, c("yellow", 0))

    # Right pinched crust outline of the tipped slice
    put(img, 27, 6, c("yellow", 0))
    for y in (7, 8, 9):
        put(img, 28, y, c("yellow", 0))
    put(img, 27, 10, c("yellow", 0))
    put(img, 27, 11, c("yellow", 0))
    hline(img, 18, 26, 12, c("yellow", 0))

    # Pale inner crust frame surrounding the tipped slice's broad cut face
    for x in range(18, 25):
        put(img, x, 6, c("cream", 6 if x < 22 else 5))
        put(img, x, 10, c("cream", 5 if x < 21 else (4 if x < 23 else 3)))
    for y in (7, 8, 9):
        put(img, 18, y, c("cream", 6 if y == 7 else 5))
        put(img, 24, y, c("cream", 5 if y == 7 else 4))

    # Golden pinched outer top crust along right edge of the tipped slice (x=25..27)
    put(img, 25, 6, c("yellow", 5))
    put(img, 26, 6, c("yellow", 4))
    put(img, 25, 7, c("yellow", 4))
    put(img, 26, 7, c("yellow", 5))
    put(img, 27, 7, c("orange", 4))
    put(img, 25, 8, c("orange", 3))
    put(img, 26, 8, c("yellow", 4))
    put(img, 27, 8, c("orange", 3))
    put(img, 25, 9, c("yellow", 3))
    put(img, 26, 9, c("orange", 3))
    put(img, 27, 9, c("yellow", 2))
    put(img, 25, 10, c("yellow", 3))
    put(img, 26, 10, c("orange", 2))

    # Juicy pink ham centre with tender marbling (x=19..23, y=7..9)
    ham_rows = [
        [c("pink", 4), c("pink", 5), c("pink", 4), c("pink", 3), c("pink", 4)],
        [c("pink", 3), c("pink", 4), c("kinari", 5), c("pink", 3), c("pink", 2)],
        [c("pink", 4), c("pink", 2), c("pink", 3), c("pink", 4), c("pink", 2)],
    ]
    for dy, row in enumerate(ham_rows):
        for dx, col in enumerate(row):
            put(img, 19 + dx, 7 + dy, col)

    # Front 3D thickness wall of the thick slice resting on the board (y=11, x=18..26)
    for x in range(18, 27):
        if x < 20:
            col = c("yellow", 3)
        elif x < 24:
            col = c("orange", 3) if x % 2 == 0 else c("yellow", 3)
        else:
            col = c("orange", 2) if x < 26 else c("yellow", 2)
        put(img, x, 11, col)
    put(img, 27, 12, c("wood", 1))

    return img


def draw_loaf_end_panel(img, x_left, is_left):
    """Draws one thick 3D oak end shaped like a bread loaf slice (8px puffed crown, 6px lower body)."""
    # x_left is 1 for left panel (x=1..8), 23 for right panel (x=23..30)
    # 3/4 top thickness plane of domed loaf top (y=6..9)
    hline(img, x_left + 2, x_left + 5, 6, c("wood", 0))

    put(img, x_left + 1, 7, c("wood", 0))
    put(img, x_left + 6, 7, c("wood", 0))
    for dx in range(2, 6):
        put(img, x_left + dx, 7, c("cedar", 6 if (is_left and dx < 4) else 5))

    for y in (8, 9):
        put(img, x_left, y, c("wood", 0))
        put(img, x_left + 7, y, c("wood", 0))
        for dx in range(1, 7):
            if y == 8:
                col = c("cedar", 5 if dx < 5 else 4) if is_left else c("wood", 6 if dx < 4 else 5)
            else:
                # Front-top highlight ridge separating 3/4 top plane from front loaf face
                col = c("cedar", 6 if dx < 4 else 5) if is_left else c("cedar", 5 if dx < 4 else 4)
            put(img, x_left + dx, y, col)

    # Puffed loaf-slice upper crust ears (y=10..14, full 8px width x_left..x_left+7)
    for y in range(10, 14):
        put(img, x_left, y, c("wood", 0))
        put(img, x_left + 7, y, c("wood", 0))
        # Outer toasted-oak crust bevel (dx=1 and dx=6) + golden oak crumb interior (dx=2..5)
        put(img, x_left + 1, y, c("wood", 4 if is_left else 3))
        put(img, x_left + 6, y, c("wood", 3 if is_left else 2))
        for dx in range(2, 6):
            base = 6 if (is_left and dx < 4) else (5 if is_left or dx < 4 else 4)
            if (dx + y) % 5 == 0:
                base = max(3, base - 1)
            col = c("cedar", 5) if base == 6 and y == 10 else c("wood", min(6, base))
            put(img, x_left + dx, y, col)

    # Row 14: closes the underside of both puffed loaf-slice ears cleanly
    put(img, x_left, 14, c("wood", 0))
    put(img, x_left + 1, 14, c("wood", 0))
    put(img, x_left + 6, 14, c("wood", 0))
    put(img, x_left + 7, 14, c("wood", 0))
    for dx in range(2, 6):
        put(img, x_left + dx, 14, c("wood", 5 if is_left and dx < 4 else 4))

    # Straight lower loaf-slice sides below the signature waist indent (y=15..28, 6px wide: dx=1..6)
    for y in range(15, 29):
        put(img, x_left + 1, y, c("wood", 0))
        put(img, x_left + 6, y, c("wood", 0))
        for dx in range(2, 6):
            if dx == 2:
                sh = 5 if (is_left and y < 23) else 4
            elif dx == 5:
                sh = 3 if (is_left and y < 22) else 2
            else:
                sh = 5 if (is_left and y < 20) else (4 if y < 25 else 3)
                if (dx == 3 and y in (17, 18, 24)) or (dx == 4 and y in (20, 21)):
                    sh = min(6, sh + 1) if is_left else sh
                elif dx == 4 and y in (16, 26):
                    sh = max(2, sh - 1)
            put(img, x_left + dx, y, c("wood", sh))

    hline(img, x_left + 1, x_left + 6, 29, c("wood", 0))


def draw_toast_rack_firewood_bin():
    """32x32: Two rounded oak ends shaped like loaf slices enclose a low firewood bin,
    with three split logs visible above the rim and a broad bark face at the front."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow on ground (y=29..30)
    put(img, 1, 29, c("ink", 1))
    put(img, 30, 29, c("ink", 1))
    hline(img, 2, 29, 30, c("ink", 0))
    put(img, 2, 30, c("ink", 1))
    put(img, 29, 30, c("ink", 1))

    # 2. Back rim and deep interior shadow of the low bin (x=8..23, y=8..16)
    hline(img, 8, 23, 8, c("wood", 0))
    hline(img, 8, 23, 9, c("wood", 2))
    rect(draw, 8, 10, 23, 16, c("darkwood", 0))

    # 3. Three split logs rising prominently above the front rim (y=5..15, x=8..23)
    # Log 1 (Left split wedge log: x=8..12, y=7..15)
    hline(img, 9, 11, 6, c("darkwood", 0))
    put(img, 8, 7, c("darkwood", 0))
    put(img, 9, 7, c("cream", 6))
    put(img, 10, 7, c("cream", 5))
    put(img, 11, 7, c("cream", 4))
    put(img, 12, 7, c("wood", 0))

    put(img, 8, 8, c("darkwood", 2))
    put(img, 9, 8, c("cream", 5))
    put(img, 10, 8, c("cedar", 4))
    put(img, 11, 8, c("cream", 5))
    put(img, 12, 8, c("wood", 0))

    put(img, 8, 9, c("darkwood", 2))
    put(img, 9, 9, c("cream", 4))
    put(img, 10, 9, c("cream", 5))
    put(img, 11, 9, c("cedar", 5))
    put(img, 12, 9, c("wood", 1))

    for y in range(10, 16):
        put(img, 8, y, c("darkwood", 3 if y < 13 else 2))
        put(img, 9, y, c("darkwood", 2 if y % 2 == 0 else 1))
        put(img, 10, y, c("cream", 5 if y < 13 else 4))
        put(img, 11, y, c("cedar", 6 if y in (10, 11, 13) else 5))
        put(img, 12, y, c("darkwood", 0))

    # Log 2 (Center tallest split wedge log: x=13..18, y=5..15)
    hline(img, 14, 17, 5, c("darkwood", 0))
    put(img, 13, 6, c("wood", 0))
    put(img, 14, 6, c("cream", 6))
    put(img, 15, 6, c("cream", 6))
    put(img, 16, 6, c("cream", 5))
    put(img, 17, 6, c("cream", 4))
    put(img, 18, 6, c("darkwood", 0))

    put(img, 13, 7, c("cream", 6))
    put(img, 14, 7, c("cream", 5))
    put(img, 15, 7, c("wood", 3))  # radial split check in end-grain
    put(img, 16, 7, c("cream", 5))
    put(img, 17, 7, c("cedar", 5))
    put(img, 18, 7, c("darkwood", 0))

    put(img, 13, 8, c("cream", 5))
    put(img, 14, 8, c("cream", 4))
    put(img, 15, 8, c("cream", 5))
    put(img, 16, 8, c("cedar", 5))
    put(img, 17, 8, c("darkwood", 3))
    put(img, 18, 8, c("darkwood", 0))

    for y in range(9, 16):
        put(img, 13, y, c("cream", 6 if y < 13 else 5))
        put(img, 14, y, c("cream", 5 if y % 3 != 0 else 4))
        put(img, 15, y, c("cedar", 6 if y < 13 else 5))
        put(img, 16, y, c("cedar", 5 if y != 12 else 4))
        put(img, 17, y, c("darkwood", 3 if y % 2 == 1 else 2))
        put(img, 18, y, c("darkwood", 0))

    # Log 3 (Right split wedge log: x=19..23, y=7..15)
    hline(img, 19, 22, 6, c("darkwood", 0))
    put(img, 19, 7, c("cream", 5))
    put(img, 20, 7, c("cream", 5))
    put(img, 21, 7, c("cream", 4))
    put(img, 22, 7, c("cedar", 4))
    put(img, 23, 7, c("darkwood", 0))

    put(img, 19, 8, c("cream", 5))
    put(img, 20, 8, c("cedar", 4))
    put(img, 21, 8, c("cream", 4))
    put(img, 22, 8, c("darkwood", 3))
    put(img, 23, 8, c("darkwood", 0))

    for y in range(9, 16):
        put(img, 19, y, c("cream", 5 if y < 12 else 4))
        put(img, 20, y, c("cedar", 5 if y < 14 else 4))
        put(img, 21, y, c("cedar", 4 if y % 2 == 0 else 3))
        put(img, 22, y, c("darkwood", 2 if y < 13 else 1))
        put(img, 23, y, c("darkwood", 1))

    # 4. Front oak rim of the low bin (y=16..18, x=8..23)
    hline(img, 8, 23, 16, c("wood", 1))  # crisp dark back-edge separating pale logs from rim
    for x in range(8, 24):
        put(img, x, 17, c("cedar", 5) if x < 16 else (c("wood", 6) if x < 21 else c("wood", 5)))
        put(img, x, 18, c("wood", 4) if x < 15 else (c("wood", 3) if x < 21 else c("wood", 2)))

    # 5. Broad rugged bark face across the front of the low bin (y=19..27, x=8..23)
    hline(img, 8, 23, 19, c("darkwood", 0))
    bark_map = [
        # y=20..26 (7 interior rows x 16 cols of craggy bark plates & fissures)
        [4, 5, 4, 1, 4, 5, 4, 3, 1, 4, 4, 3, 1, 3, 3, 2],
        [3, 4, 3, 0, 3, 4, 3, 2, 0, 3, 4, 2, 0, 3, 2, 1],
        [1, 1, 0, 2, 4, 3, 1, 1, 2, 4, 3, 1, 2, 3, 2, 1],
        [4, 5, 4, 3, 2, 0, 3, 4, 4, 3, 2, 0, 3, 4, 2, 1],
        [3, 4, 3, 2, 1, 0, 2, 3, 3, 2, 1, 1, 2, 3, 2, 0],
        [1, 0, 2, 4, 4, 3, 1, 0, 2, 4, 3, 2, 0, 2, 1, 1],
        [3, 2, 3, 3, 2, 2, 1, 2, 3, 2, 2, 1, 1, 2, 1, 0],
    ]
    for dy, row in enumerate(bark_map):
        y = 20 + dy
        for dx, val in enumerate(row):
            x = 8 + dx
            if val == 5 and x < 15:
                col = c("soil", 3) if (dx + dy) % 2 == 0 else c("darkwood", 5)
            else:
                col = c("darkwood", val)
            put(img, x, y, col)
    hline(img, 8, 23, 27, c("darkwood", 0))

    # 6. Sturdy bottom oak plinth rail (y=28..29, x=8..23)
    for x in range(8, 24):
        put(img, x, 28, c("wood", 4 if x < 14 else (3 if x < 20 else 2)))
    hline(img, 8, 23, 29, c("wood", 0))

    # 7. Two rounded oak ends shaped like loaf slices enclosing left & right sides
    draw_loaf_end_panel(img, 1, is_left=True)
    draw_loaf_end_panel(img, 23, is_left=False)

    return img


def sheaf_half_width(y):
    """Smooth hourglass barley-sheaf half-width centered at cx=15.5."""
    if y <= 18:
        return 10.5
    if y <= 30:
        # Flare at top (10.5) pinching smoothly into tied waist (6.5 at y=30)
        t = (y - 18) / 12.0
        return 6.5 + 4.0 * math.cos(t * math.pi * 0.5) ** 1.15
    # Waist (6.5 at y=31) flaring into wide standing barley skirt (11.5 at y=43)
    t = min(1.0, (y - 31) / 12.0)
    return 6.5 + 5.0 * math.sin(t * math.pi * 0.5) ** 1.05


def draw_barley_sheaf_umbrella_bin():
    """32x48: Tall ochre stand flares like a tied barley sheaf, with two furled burgundy
    umbrellas rising above its open top and one thick wooden hook turned forward."""
    img = Image.new("RGBA", (32, 48), TRANSPARENT)
    cx = 15.5

    # 1. Soft opaque contact shadow hugging the curved 3/4 flared base (y=43..46)
    for x in range(3, 29):
        dx = abs(x - cx)
        if dx <= 12.5:
            y_base = int(round(42.2 + 2.8 * math.sqrt(max(0.0, 1.0 - (dx / 12.5) ** 2))))
            put(img, x, y_base + 1, c("ink", 0 if dx < 10.5 else 1))
            if dx < 9.5:
                put(img, x, min(46, y_base + 2), c("ink", 1 if dx > 6.5 else 0))

    # 2. Back rim and dark hollow 3/4 oval mouth of the open top (y=14..21, x=5..26)
    for y in range(14, 22):
        for x in range(5, 27):
            nx = (x - cx) / 10.6
            ny = (y - 18.2) / 3.7
            d = nx * nx + ny * ny
            if d <= 1.08:
                in_nx = (x - cx) / 8.8
                in_ny = (y - 18.6) / 2.5
                if in_nx * in_nx + in_ny * in_ny <= 1.0:
                    # Deep hollow opening inside the stand
                    put(img, x, y, c("ink", 0) if x < 20 else c("yellow", 0))
                elif y <= 19:
                    # Scalloped golden-ochre back rim of barley ears
                    if d > 0.84 or y == 14:
                        put(img, x, y, c("yellow", 0))
                    else:
                        sh = 4 if x < 13 else (3 if x < 19 else 2)
                        if int(x) % 3 == 0:
                            sh = max(1, sh - 1)
                        put(img, x, y, c("yellow", sh))

    # 3. Umbrella 2 (Right-back furled burgundy umbrella with turned wooden knob, x=17..23, y=4..21)
    # Turned wooden pommel handle (y=4..7, x=19..22) + metal ferrule ring (y=8)
    hline(img, 20, 21, 4, c("wood", 0))
    put(img, 19, 5, c("wood", 0))
    put(img, 20, 5, c("cedar", 5))
    put(img, 21, 5, c("wood", 5))
    put(img, 22, 5, c("wood", 0))
    for y in (6, 7):
        put(img, 19, y, c("wood", 0))
        put(img, 20, y, c("wood", 5 if y == 6 else 4))
        put(img, 21, y, c("wood", 3))
        put(img, 22, y, c("wood", 0))
    put(img, 19, 8, c("steel", 0))
    put(img, 20, 8, c("steel", 4))
    put(img, 21, 8, c("steel", 2))
    put(img, 22, 8, c("steel", 0))

    # Furled burgundy fabric canopy of Umbrella 2 (y=9..21, leaning slightly right)
    for y in range(9, 22):
        shift = 1 if y < 14 else 0
        xl = 17 + shift
        xr = 22 + shift
        put(img, xl, y, c("maple", 0))
        put(img, xr, y, c("maple", 0))
        for x in range(xl + 1, xr):
            rel = x - (xl + 1)
            if y == 15:
                # Neat tie strap with small gold button snap
                col = c("yellow", 4) if rel == 1 else c("maple", 3 if rel < 2 else 2)
            elif rel == 0:
                col = c("maple", 4 if y < 15 else 3)
            elif rel == 1:
                col = c("maple", 2 if y != 9 else 4)
            elif rel == 2:
                col = c("maple", 3 if y < 17 else 2)
            else:
                col = c("maple", 1)
            put(img, x, y, col)

    # 4. Umbrella 1 (Front-left furled burgundy umbrella + ONE THICK WOODEN HOOK TURNED FORWARD)
    # Furled burgundy canopy (y=9..21, x=9..16)
    for y in range(9, 22):
        put(img, 9, y, c("maple", 0))
        put(img, 16, y, c("maple", 0))
        for x in range(10, 16):
            if y == 9 and x in (11, 14):
                col = c("maple", 5)  # top ruffle tips below collar
            elif y == 14:
                # Snap strap around furled pleats
                if x == 12:
                    col = c("yellow", 5)
                elif x < 12:
                    col = c("maple", 4)
                else:
                    col = c("maple", 2 if x < 15 else 1)
            else:
                if x == 10:
                    col = c("maple", 5 if y < 13 else 4)
                elif x == 11:
                    col = c("maple", 4 if y < 18 else 3)
                elif x == 12:
                    col = c("maple", 2)  # deep pleat valley
                elif x == 13:
                    col = c("maple", 4 if y < 14 else 3)  # second pleat ridge
                elif x == 14:
                    col = c("maple", 2 if y < 15 else 1)
                else:
                    col = c("maple", 1)
            put(img, x, y, col)

    # Metal collar at y=8 (x=11..15)
    put(img, 11, 8, c("steel", 0))
    put(img, 12, 8, c("steel", 5))
    put(img, 13, 8, c("steel", 3))
    put(img, 14, 8, c("steel", 1))
    put(img, 15, 8, c("steel", 0))

    # Thick wooden hook handle turned forward (y=1..7, x=7..15):
    # Back stem rises at x=12..15, arches forward-left over y=1..4 with bright 3/4 top plane,
    # and drops a chunky 4px-wide wooden hook nose down in front at x=7..10, y=4..7
    hline(img, 9, 13, 1, c("wood", 0))

    put(img, 8, 2, c("wood", 0))
    put(img, 9, 2, c("cedar", 6))
    put(img, 10, 2, c("cedar", 6))
    put(img, 11, 2, c("cedar", 5))
    put(img, 12, 2, c("cedar", 5))
    put(img, 13, 2, c("wood", 6))
    put(img, 14, 2, c("wood", 0))

    put(img, 7, 3, c("wood", 0))
    put(img, 8, 3, c("cedar", 6))
    put(img, 9, 3, c("cedar", 5))
    put(img, 10, 3, c("wood", 6))
    put(img, 11, 3, c("wood", 5))
    put(img, 12, 3, c("wood", 5))
    put(img, 13, 3, c("wood", 4))
    put(img, 14, 3, c("wood", 3))
    put(img, 15, 3, c("wood", 0))

    put(img, 7, 4, c("wood", 0))
    put(img, 8, 4, c("cedar", 6))  # forward-turned knuckle highlight
    put(img, 9, 4, c("wood", 6))
    put(img, 10, 4, c("wood", 4))
    put(img, 11, 4, c("wood", 0))  # underside arch outline
    put(img, 12, 4, c("wood", 0))
    put(img, 13, 4, c("wood", 4))
    put(img, 14, 4, c("wood", 2))
    put(img, 15, 4, c("wood", 0))

    for y in (5, 6):
        # Forward hook nose (x=7..10) with open gap at x=11 in front of stem (x=12..15)
        put(img, 7, y, c("wood", 0))
        put(img, 8, y, c("cedar", 5) if y == 5 else c("wood", 5))
        put(img, 9, y, c("wood", 5 if y == 5 else 3))
        put(img, 10, y, c("wood", 0))
        # Back stem
        put(img, 12, y, c("wood", 0))
        put(img, 13, y, c("wood", 4))
        put(img, 14, y, c("wood", 2))
        put(img, 15, y, c("wood", 0))

    # Rounded bottom tip of the thick forward hook nose + lower stem at y=7
    put(img, 8, 7, c("wood", 0))
    put(img, 9, 7, c("wood", 0))
    put(img, 12, 7, c("wood", 0))
    put(img, 13, 7, c("wood", 4))
    put(img, 14, 7, c("wood", 2))
    put(img, 15, 7, c("wood", 0))

    # 5. Front rim & hourglass body of the tall ochre barley-sheaf stand (y=19..45)
    num_stalks = 7
    for x in range(4, 28):
        dx = abs(x - cx)
        # Front lip y where the flared rim wraps in front of the umbrellas
        if dx <= 10.6:
            front_rim_y = int(round(18.6 + 3.2 * math.sqrt(max(0.0, 1.0 - (dx / 10.6) ** 2))))
        else:
            front_rim_y = 20

        # Curved 3/4 elliptical bottom skirt line
        if dx <= 11.6:
            bot_y = int(round(42.0 + 3.0 * math.sqrt(max(0.0, 1.0 - (dx / 11.6) ** 2))))
        else:
            bot_y = 41

        for y in range(max(19, front_rim_y - 1), bot_y + 1):
            hw = sheaf_half_width(y)
            xl = int(round(cx - hw))
            xr = int(round(cx + hw))
            if x < xl or x > xr:
                continue

            # Outer left/right & bottom sheaf outline in darkest ochre (yellow[0])
            if x == xl or x == xr or y == bot_y:
                put(img, x, y, c("yellow", 0))
                continue

            # Inner lip of front rim cleanly overlapping the umbrellas
            if y == front_rim_y - 1:
                put(img, x, y, c("yellow", 0))
                continue

            # Normalized horizontal coordinate u across sheaf width at row y
            u = (x - xl) / max(1.0, float(xr - xl))
            stalk_pos = u * num_stalks
            stalk_idx = min(num_stalks - 1, int(stalk_pos))
            frac = stalk_pos - stalk_idx  # 0..1 within this fanning barley stalk

            # Scalloped front barley-ear crown (within 4px below front_rim_y)
            dy_rim = y - front_rim_y
            if dy_rim == 0:
                # Top-lit flared rim of plump barley heads
                if 0.18 <= frac <= 0.82:
                    sh = 5 if u < 0.48 else (4 if u < 0.76 else 3)
                else:
                    sh = 3 if u < 0.55 else 2
                put(img, x, y, c("yellow", sh))
                continue

            # Global cylindrical lighting from top-left + per-stalk rib roundness
            if u < 0.28:
                base_sh = 4
            elif u < 0.58:
                base_sh = 3
            elif u < 0.80:
                base_sh = 2
            else:
                base_sh = 1

            # Groove between adjacent radiating stalks
            is_groove = frac > 0.80
            is_rib_hi = 0.15 <= frac <= 0.48

            if 1 <= dy_rim <= 4:
                # Textured barley grain heads flaring at the upper crown
                if is_groove:
                    col = c("orange", 2) if base_sh >= 3 else c("yellow", max(1, base_sh - 1))
                elif (dy_rim + stalk_idx) % 2 == 0 and is_rib_hi:
                    col = c("yellow", min(5, base_sh + 1))
                else:
                    col = c("yellow", base_sh)
            elif y == 33:
                # Cast shadow directly under the tied waist cord
                col = c("yellow", max(1, base_sh - 1)) if not is_groove else c("yellow", 0)
            else:
                if is_groove:
                    col = c("orange", 2) if base_sh >= 3 else c("yellow", max(1, base_sh - 1))
                elif is_rib_hi and y < 41:
                    col = c("yellow", min(5, base_sh + 1))
                else:
                    col = c("yellow", base_sh)
            put(img, x, y, col)

    # 6. Tied waist cord band & chunky front knot (y=29..34, x=8..23)
    hline(img, 9, 22, 29, c("yellow", 0))
    for y in (30, 31):
        put(img, 8, y, c("yellow", 0))
        put(img, 23, y, c("yellow", 0))
        for x in range(9, 23):
            # Diagonal twisted sheaf-binding rope strands shaded left-to-right
            twist = (x + y) % 3
            if x < 14:
                col = c("yellow", 5) if twist == 0 and y == 30 else (c("orange", 4) if twist != 2 else c("orange", 3))
            elif x <= 17:
                col = c("orange", 4)
            else:
                col = c("orange", 3) if twist == 0 else (c("orange", 2) if twist == 1 else c("orange", 1))
            put(img, x, y, col)
    hline(img, 9, 22, 32, c("yellow", 0))

    # Front sheaf knot (x=13..18, y=29..34) with two short tied straw tails
    hline(img, 14, 17, 29, c("yellow", 0))
    for y in (30, 31):
        put(img, 13, y, c("yellow", 0))
        put(img, 18, y, c("yellow", 0))
    put(img, 14, 30, c("yellow", 5))
    put(img, 15, 30, c("orange", 4))
    put(img, 16, 30, c("orange", 4))
    put(img, 17, 30, c("orange", 3))
    put(img, 14, 31, c("orange", 4))
    put(img, 15, 31, c("orange", 3))
    put(img, 16, 31, c("orange", 2))
    put(img, 17, 31, c("orange", 2))
    hline(img, 14, 17, 32, c("yellow", 0))

    # Two short tied cord tails dropping over the upper skirt flare (y=33..34)
    put(img, 13, 33, c("yellow", 0))
    put(img, 14, 33, c("orange", 4))
    put(img, 15, 33, c("yellow", 0))
    put(img, 16, 33, c("yellow", 0))
    put(img, 17, 33, c("orange", 3))
    put(img, 18, 33, c("yellow", 0))
    put(img, 14, 34, c("yellow", 0))
    put(img, 17, 34, c("yellow", 0))

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-heel-of-ham-pie", 32, 16, draw_heel_of_ham_pie),
        ("fa-toast-rack-firewood-bin", 32, 32, draw_toast_rack_firewood_bin),
        ("fa-barley-sheaf-umbrella-bin", 32, 48, draw_barley_sheaf_umbrella_bin),
    ]

    for sprite_id, w, h, builder in sprites:
        img = builder()
        validate_sprite(img, w, h, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()