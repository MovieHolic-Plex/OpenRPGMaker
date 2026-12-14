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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


P = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            px(img, x, y, col)


def validate_image(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Off-palette RGB {(r, g, b)} at ({x}, {y})")


def build_leafing_book_statue():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    st = P["stone"]
    pv = P["pavement"]
    ch = P["cha"]
    ink = P["ink"]
    asp = P["asphalt"]

    # Opaque ground contact shadow
    hline(img, 3, 29, 29, asp[0])
    hline(img, 4, 14, 28, ink[0])
    hline(img, 17, 28, 28, ink[0])
    hline(img, 14, 17, 30, asp[0])
    hline(img, 15, 16, 29, ink[0])
    vline(img, 30, 16, 28, asp[0])

    # Heavy dark stone book cover / plinth (pavement ramp)
    # Left & right outer wings
    vline(img, 1, 14, 27, pv[0])
    vline(img, 2, 14, 23, pv[3])
    vline(img, 2, 24, 26, pv[2])
    vline(img, 30, 14, 27, pv[0])
    vline(img, 29, 14, 23, pv[2])
    vline(img, 29, 24, 26, pv[1])

    # Top back book cover rim
    hline(img, 2, 14, 13, pv[0])
    hline(img, 17, 29, 13, pv[0])
    hline(img, 15, 16, 14, pv[0])

    # Front lower stone cover ledge & central spine cradle
    hline(img, 2, 14, 26, pv[3])
    hline(img, 2, 13, 27, pv[2])
    hline(img, 2, 13, 28, pv[0])

    hline(img, 17, 29, 26, pv[2])
    hline(img, 18, 29, 27, pv[1])
    hline(img, 18, 29, 28, pv[0])

    # Spine cradle at x=14..17
    px(img, 14, 27, pv[2])
    px(img, 15, 27, pv[2])
    px(img, 16, 27, pv[1])
    px(img, 17, 27, pv[1])
    px(img, 14, 28, pv[1])
    px(img, 15, 28, pv[2])
    px(img, 16, 28, pv[1])
    px(img, 17, 28, pv[0])
    hline(img, 14, 17, 29, pv[0])

    # Carved stone open page blocks (stone ramp)
    # Left flat page top plane (x=3..14, y=14..21)
    rect(img, 3, 14, 14, 20, st[5])
    rect(img, 3, 14, 8, 16, st[6])
    vline(img, 13, 14, 20, st[4])
    vline(img, 14, 14, 20, st[3])
    # Inscribed horizontal lines on left page
    hline(img, 4, 11, 16, st[4])
    hline(img, 4, 11, 18, st[4])
    hline(img, 4, 11, 20, st[4])
    # Front ridge of left page block
    hline(img, 3, 10, 21, st[6])
    hline(img, 11, 14, 21, st[5])

    # Left front carved page-layer striations (y=22..25)
    hline(img, 3, 11, 22, st[4])
    hline(img, 12, 14, 22, st[3])
    hline(img, 3, 14, 23, st[2])
    px(img, 5, 23, st[3])
    px(img, 10, 23, st[3])
    hline(img, 3, 10, 24, st[4])
    hline(img, 11, 14, 24, st[3])
    hline(img, 3, 14, 25, st[1])
    px(img, 4, 25, st[2])
    px(img, 8, 25, st[2])

    # Central spine gutter (x=15..16)
    vline(img, 15, 15, 21, st[2])
    vline(img, 16, 15, 21, st[1])
    vline(img, 15, 22, 26, st[1])
    vline(img, 16, 22, 26, st[0])

    # Right flat page top plane (x=17..28, y=14..21)
    rect(img, 17, 14, 28, 20, st[4])
    rect(img, 24, 14, 28, 19, st[5])
    # Inscribed horizontal lines on exposed right page
    hline(img, 24, 27, 15, st[3])
    hline(img, 24, 27, 17, st[3])
    hline(img, 24, 27, 19, st[3])
    # Front ridge of right page block
    hline(img, 17, 23, 21, st[5])
    hline(img, 24, 28, 21, st[4])

    # Right front carved page-layer striations (y=22..25)
    hline(img, 17, 24, 22, st[3])
    hline(img, 25, 28, 22, st[2])
    hline(img, 17, 28, 23, st[1])
    px(img, 20, 23, st[2])
    px(img, 25, 23, st[2])
    hline(img, 17, 23, 24, st[3])
    hline(img, 24, 28, 24, st[2])
    hline(img, 17, 28, 25, st[1])
    vline(img, 28, 22, 25, st[1])

    # Thick stone page lifted into a triangular peak (x=11..24, y=4..20)
    # Under-arch recessed dark hollow first (between lifted inverted-V and y=20)
    for x in range(13, 23):
        if x <= 17:
            y_arch = 17 - (x - 12) + 1
        else:
            y_arch = 12 + (x - 17) + 1
        for y in range(y_arch, 21):
            if y == y_arch:
                px(img, x, y, st[0])
            elif y == 20:
                px(img, x, y, st[2] if (x < 15 or x > 20) else st[1])
            else:
                px(img, x, y, st[0] if 15 <= x <= 19 else st[1])

    # Left rising slope of triangular tented page (x=12..17, lit by top-left light)
    for x in range(12, 18):
        y_top = 10 - (x - 12)
        y_f_top = 16 - (x - 12)
        y_f_bot = y_f_top + 1
        px(img, x, y_top - 1, st[0])
        for y in range(y_top, y_f_top):
            col = st[6] if (y == y_top or x == 17 or x <= 13) else st[5]
            px(img, x, y, col)
        # Subtle carved text mark on lifted slope
        if x in (14, 15):
            px(img, x, y_top + 3, st[4])
        # 2px thick front carved edge of the lifted page
        px(img, x, y_f_top, st[6])
        px(img, x, y_f_bot, st[4] if x < 17 else st[5])

    # Left cut edge outline of lifted page at x=11
    vline(img, 11, 10, 17, st[0])

    # Right descending slope of triangular tented page (x=18..23, shaded plane)
    for x in range(18, 24):
        y_top = 5 + (x - 17)
        y_f_top = 11 + (x - 17)
        y_f_bot = y_f_top + 1
        px(img, x, y_top - 1, st[0])
        for y in range(y_top, y_f_top):
            col = st[4] if y <= y_top + 1 else st[3]
            px(img, x, y, col)
        if x in (19, 20):
            px(img, x, y_top + 3, st[2])
        # 2px thick shaded right front edge of the lifted page
        px(img, x, y_f_top, st[4])
        px(img, x, y_f_bot, st[2])

    # Right anchor crease merging lifted page into right stone block at x=24
    vline(img, 24, 12, 19, st[2])
    px(img, 24, 11, st[0])

    # Mouse statue cast shadow on the left stone page
    hline(img, 5, 11, 19, st[2])
    hline(img, 6, 10, 20, st[3])
    hline(img, 3, 5, 18, st[3])

    # Bronze mouse statue on the left half of the stone book (cha ramp)
    # Curved bronze tail sweeping left
    tail_outline = [(4, 17), (3, 17), (2, 16), (1, 15), (1, 14), (2, 13), (3, 12)]
    for tx, ty in tail_outline:
        px(img, tx, ty, ch[0])
    px(img, 4, 16, ch[4])
    px(img, 3, 16, ch[5])
    px(img, 2, 15, ch[6])
    px(img, 2, 14, ch[6])
    px(img, 3, 13, ch[7])

    # Hind feet planted on left stone page
    # Far right hind foot
    px(img, 8, 17, ch[4])
    px(img, 9, 17, ch[5])
    px(img, 10, 17, ch[0])
    px(img, 9, 18, ch[0])
    # Near left hind foot
    px(img, 5, 18, ch[0])
    px(img, 6, 18, ch[5])
    px(img, 7, 18, ch[6])
    px(img, 8, 18, ch[5])
    hline(img, 6, 8, 19, ch[0])

    # Plump standing mouse torso (x=4..9, y=10..17)
    vline(img, 4, 11, 15, ch[0])
    px(img, 5, 10, ch[0])
    px(img, 5, 16, ch[0])
    px(img, 5, 17, ch[0])

    # Body shading (top-left bronze gleam -> warm mid bronze -> shaded belly)
    px(img, 6, 10, ch[6])
    px(img, 7, 10, ch[5])
    px(img, 8, 10, ch[4])

    px(img, 5, 11, ch[6])
    px(img, 6, 11, ch[7])
    px(img, 7, 11, ch[5])
    px(img, 8, 11, ch[3])
    px(img, 9, 11, ch[0])

    px(img, 5, 12, ch[5])
    px(img, 6, 12, ch[6])
    px(img, 7, 12, ch[5])
    px(img, 8, 12, ch[3])
    px(img, 9, 12, ch[0])

    px(img, 5, 13, ch[5])
    px(img, 6, 13, ch[6])
    px(img, 7, 13, ch[5])
    px(img, 8, 13, ch[4])

    px(img, 5, 14, ch[4])
    px(img, 6, 14, ch[5])
    px(img, 7, 14, ch[4])
    px(img, 8, 14, ch[3])

    px(img, 5, 15, ch[4])
    px(img, 6, 15, ch[5])
    px(img, 7, 15, ch[4])
    px(img, 8, 15, ch[2])
    px(img, 9, 15, ch[0])

    px(img, 6, 16, ch[4])
    px(img, 7, 16, ch[3])
    px(img, 8, 16, ch[2])
    px(img, 9, 16, ch[0])

    px(img, 6, 17, ch[4])
    px(img, 7, 17, ch[3])

    # Far right mouse ear (x=7..10, y=2..4)
    px(img, 8, 2, ch[0])
    px(img, 9, 2, ch[0])
    px(img, 7, 3, ch[0])
    px(img, 8, 3, ch[6])
    px(img, 9, 3, ch[5])
    px(img, 10, 3, ch[0])
    px(img, 8, 4, ch[2])
    px(img, 9, 4, ch[3])
    px(img, 10, 4, ch[0])

    # Near left mouse ear (large & round, x=3..6, y=3..6)
    px(img, 4, 3, ch[0])
    px(img, 5, 3, ch[0])
    px(img, 3, 4, ch[0])
    px(img, 4, 4, ch[7])
    px(img, 5, 4, ch[6])
    px(img, 6, 4, ch[0])
    px(img, 3, 5, ch[0])
    px(img, 4, 5, ch[5])
    px(img, 5, 5, ch[2])
    px(img, 6, 5, ch[5])
    px(img, 4, 6, ch[0])
    px(img, 5, 6, ch[3])

    # Mouse head & pointed snout facing right (x=5..12, y=5..9)
    px(img, 7, 5, ch[6])
    px(img, 8, 5, ch[6])
    px(img, 9, 5, ch[4])
    px(img, 10, 5, ch[0])

    px(img, 6, 6, ch[6])
    px(img, 7, 6, ch[7])
    px(img, 8, 6, ch[5])
    px(img, 9, 6, ch[5])
    px(img, 10, 6, ch[6])
    px(img, 11, 6, ch[0])

    px(img, 5, 7, ch[0])
    px(img, 6, 7, ch[5])
    px(img, 7, 7, ch[5])
    px(img, 8, 7, ch[0])  # dark engraved eye
    px(img, 9, 7, ch[5])
    px(img, 10, 7, ch[6])
    px(img, 11, 7, ch[7])  # gleaming bronze nose tip
    px(img, 12, 7, ch[0])

    px(img, 5, 8, ch[0])
    px(img, 6, 8, ch[4])
    px(img, 7, 8, ch[4])
    px(img, 8, 8, ch[3])
    px(img, 9, 8, ch[3])
    px(img, 10, 8, ch[2])
    px(img, 11, 8, ch[0])

    px(img, 5, 9, ch[0])
    px(img, 6, 9, ch[5])
    px(img, 7, 9, ch[4])
    px(img, 8, 9, ch[2])
    px(img, 9, 9, ch[0])

    # Both front arms & paws lifting the thick stone page
    # Upper/far paw pressing upper-left slope at (12, 10)
    hline(img, 10, 12, 9, ch[0])
    px(img, 9, 10, ch[4])
    px(img, 10, 10, ch[5])
    px(img, 11, 10, ch[6])
    px(img, 12, 10, ch[7])
    hline(img, 10, 11, 11, ch[0])

    # Lower/near paw gripping lower-left edge at (12, 14..15)
    px(img, 9, 13, ch[5])
    px(img, 10, 13, ch[6])
    px(img, 11, 13, ch[0])
    px(img, 9, 14, ch[4])
    px(img, 10, 14, ch[5])
    px(img, 11, 14, ch[6])
    px(img, 12, 14, ch[7])
    px(img, 12, 15, ch[5])
    hline(img, 10, 11, 15, ch[0])
    px(img, 12, 16, ch[0])

    return img


def build_quilted_folio_case():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    bl = P["blue"]
    nv = P["navy"]
    yl = P["yellow"]
    cr = P["cream"]
    rd = P["red"]
    ink = P["ink"]
    asp = P["asphalt"]

    # Opaque ground contact shadow
    hline(img, 2, 4, 22, ink[0])
    hline(img, 2, 4, 23, asp[0])
    hline(img, 18, 29, 22, ink[0])
    hline(img, 19, 30, 23, asp[0])
    vline(img, 30, 8, 22, asp[0])
    hline(img, 5, 17, 28, ink[0])
    hline(img, 6, 18, 29, asp[0])
    vline(img, 18, 23, 28, asp[0])

    # Quilted flap spread open flat on the floor to the right side (x=19..30, y=6..21)
    # Outer dark outline of flap
    hline(img, 20, 28, 6, nv[0])
    vline(img, 29, 7, 20, nv[0])
    hline(img, 20, 29, 21, nv[0])

    # Padded 2px front edge thickness of flap
    hline(img, 20, 28, 20, bl[2])
    px(img, 28, 20, bl[1])

    # Small clasp tab / ribbon tie on outer right edge of flap
    px(img, 30, 12, nv[0])
    px(img, 30, 13, bl[3])
    px(img, 30, 14, nv[0])
    px(img, 29, 13, yl[4])

    # Quilted diamond cushion panel (x=20..28, y=7..19)
    for y in range(7, 20):
        for x in range(20, 29):
            d1 = (x + y) % 4 == 0
            d2 = (x - y) % 4 == 0
            if d1 and d2:
                # Tufted dimple knot at stitch intersection
                px(img, x, y, nv[0])
            elif d1 or d2:
                # Diagonal quilting stitch groove
                px(img, x, y, bl[1])
            else:
                # Plump 5-pixel quilted diamond cushion shaded top-left -> bottom-right
                # Find nearest pillow center (cx, cy) with (cx+cy)%4==2 and (cx-cy)%4==2
                col = bl[4]
                for cy in range(y - 1, y + 2):
                    for cx in range(x - 1, x + 2):
                        if (cx + cy) % 4 == 2 and (cx - cy) % 4 == 2:
                            if abs(x - cx) + abs(y - cy) <= 1:
                                if x < cx or y < cy:
                                    col = bl[5]
                                elif x > cx or y > cy:
                                    col = bl[2]
                                else:
                                    col = bl[4]
                px(img, x, y, col)

    # Sleeve cast shadow along the left hinge crease of the spread flap
    vline(img, 20, 7, 19, bl[1])
    px(img, 28, 13, yl[3])

    # Thick blue folio sleeve on the left/center (x=1..19, y=3..21)
    # Outer dark outline
    hline(img, 2, 18, 3, nv[0])
    vline(img, 1, 4, 20, nv[0])
    vline(img, 19, 4, 21, nv[0])
    hline(img, 1, 4, 21, nv[0])
    hline(img, 17, 19, 21, nv[0])

    # Top plane of the thick blue sleeve (x=2..18, y=4..14)
    rect(img, 2, 4, 18, 14, bl[3])
    # Top-left highlight bevel
    hline(img, 2, 17, 4, bl[4])
    vline(img, 2, 4, 13, bl[4])
    px(img, 2, 4, bl[5])
    px(img, 3, 4, bl[5])
    px(img, 2, 5, bl[5])
    # Bottom-right subtle top-plane shading
    vline(img, 18, 5, 13, bl[2])
    hline(img, 13, 18, 13, bl[2])

    # Blind-tooled inset panel on top cover of sleeve (x=5..15, y=6..11)
    hline(img, 5, 15, 6, bl[1])
    vline(img, 5, 6, 11, bl[1])
    hline(img, 6, 15, 11, bl[4])
    vline(img, 15, 7, 11, bl[4])
    # Center archival folio emblem inside inset
    hline(img, 9, 11, 8, yl[3])
    px(img, 10, 9, yl[4])

    # Brass corner protectors at rear corners of blue sleeve
    px(img, 2, 4, yl[5])
    px(img, 3, 4, yl[4])
    px(img, 2, 5, yl[4])
    px(img, 17, 4, yl[4])
    px(img, 18, 4, yl[3])
    px(img, 18, 5, yl[2])

    # Upper lip of open front sleeve mouth (y=14..15)
    hline(img, 2, 11, 14, bl[4])
    hline(img, 12, 18, 14, bl[3])
    hline(img, 4, 17, 15, nv[0])

    # Thick front side-walls of the sleeve framing the open mouth (y=15..20)
    # Left cheek wall (x=2..4)
    rect(img, 2, 15, 3, 18, bl[2])
    rect(img, 2, 19, 3, 20, bl[1])
    vline(img, 4, 15, 21, nv[0])
    # Right cheek wall (x=17..18)
    vline(img, 17, 15, 21, nv[0])
    vline(img, 18, 15, 18, bl[1])
    vline(img, 18, 19, 20, nv[1])

    # Gilt page block projecting halfway forward from the open sleeve mouth (x=4..17, y=16..27)
    # Outer dark gold outline around projecting block
    vline(img, 4, 16, 26, yl[0])
    vline(img, 17, 16, 26, yl[0])
    hline(img, 4, 17, 27, yl[0])

    # Top plane of projecting page block (y=16..21, x=5..16)
    # Gilt side fore-edges framing the cream vellum top sheet
    vline(img, 5, 16, 21, yl[4])
    px(img, 5, 16, yl[2])
    vline(img, 16, 16, 21, yl[2])
    px(img, 16, 16, yl[1])

    # Cream parchment top sheet (x=6..15, y=16..20)
    hline(img, 6, 15, 16, cr[2])  # cast shadow directly under sleeve top lip
    rect(img, 6, 17, 15, 20, cr[5])
    rect(img, 6, 17, 10, 19, cr[6])
    vline(img, 15, 17, 20, cr[4])

    # Illuminated manuscript rubric & text lines on exposed top sheet
    rect(img, 7, 18, 8, 19, rd[3])
    px(img, 7, 18, rd[4])
    hline(img, 10, 13, 18, cr[2])
    hline(img, 10, 14, 19, cr[3])

    # Front gilt crest of page block (y=21)
    hline(img, 5, 12, 21, yl[5])
    hline(img, 13, 16, 21, yl[4])

    # Thick 5px front gilt page-edge face (y=22..26, x=5..16)
    for y in range(22, 27):
        base_col = yl[3] if (y % 2 == 0) else yl[2]
        for x in range(5, 17):
            col = base_col
            if x >= 15:
                col = yl[1] if (y % 2 == 1) else yl[2]
            # Diagonal metallic gold sheen sweeping across gilded page edges
            s = x + y
            if s in (30, 31):
                col = yl[5]
            elif s in (29, 32) or (x in (6, 7) and y in (23, 24)):
                col = yl[4]
            px(img, x, y, col)

    return img


def build_bookbinding_boards():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wd = P["wood"]
    cd = P["cedar"]
    cr = P["cream"]
    md = P["midori"]
    tl = P["tile"]
    rd = P["red"]
    yl = P["yellow"]
    ink = P["ink"]
    asp = P["asphalt"]

    # Opaque ground contact shadow
    hline(img, 2, 25, 28, ink[0])
    hline(img, 3, 26, 29, asp[0])
    vline(img, 27, 23, 28, asp[0])
    hline(img, 26, 29, 26, asp[0])

    # Back half of the low comb-shaped oak rack (x=1..26, y=11..23)
    # Back horizontal oak rail & slot beds
    hline(img, 2, 25, 14, wd[0])
    hline(img, 2, 25, 15, cd[4])
    hline(img, 2, 25, 16, cd[2])
    rect(img, 2, 17, 25, 23, wd[1])

    # Slot divider ribs running front-to-back inside the oak tray
    for tx in (2, 8, 14, 20, 24):
        rect(img, tx, 16, tx + 1, 23, cd[2])
        # Back upright comb teeth along y=11..15
        hline(img, tx, tx + 1, 11, wd[0])
        px(img, tx, 12, cd[5])
        px(img, tx + 1, 12, cd[4])
        vline(img, tx, 13, 15, cd[3])
        vline(img, tx + 1, 13, 15, cd[2])

    # Outer left & right oak cheek rails of rack
    vline(img, 1, 12, 27, wd[0])
    vline(img, 2, 13, 18, cd[5])
    vline(img, 3, 14, 18, cd[3])
    vline(img, 26, 12, 27, wd[0])

    # Helper to draw each upright 4px-wide stiff book cover with 7px receding top plane
    def draw_upright_cover(x_left, y_back_top, ramp, band_ys, accent_y=None):
        y_front_top = y_back_top + 6
        # Dark ramp[0] outline around top & sides
        hline(img, x_left, x_left + 3, y_back_top, ramp[0])
        vline(img, x_left, y_back_top + 1, 23, ramp[0])
        vline(img, x_left + 3, y_back_top + 1, 23, ramp[0])

        # Receding 3/4 top edge plane (6px tall interior + front crest)
        for y in range(y_back_top + 1, y_front_top):
            px(img, x_left + 1, y, ramp[6])
            px(img, x_left + 2, y, ramp[5])
        # Bright front-top bevel crest
        px(img, x_left + 1, y_front_top, ramp[6])
        px(img, x_left + 2, y_front_top, ramp[6])

        # Front vertical stiff cover spine/board edge down into slot (y_front_top+1 .. 23)
        for y in range(y_front_top + 1, 24):
            c_left = ramp[4]
            c_right = ramp[3]
            if y >= 21:
                c_left = ramp[3]
                c_right = ramp[2]
            if y in band_ys:
                c_left = ramp[5]
                c_right = ramp[4]
            elif (y - 1) in band_ys:
                c_left = ramp[2]
                c_right = ramp[1]
            px(img, x_left + 1, y, c_left)
            px(img, x_left + 2, y, c_right)

        if accent_y is not None:
            px(img, x_left + 1, accent_y, yl[4])
            px(img, x_left + 2, accent_y, yl[3])

    # Cover 1 (Slot 1: x=4..7, tallest step y_back_top=2 -> y_front_top=8, buff vellum board)
    draw_upright_cover(4, 2, cr, band_ys=(11, 15, 19))

    # Cover 2 (Slot 2: x=10..13, step #2 y_back_top=4 -> y_front_top=10, green cloth cover)
    draw_upright_cover(10, 4, md, band_ys=(13, 17, 20))

    # Cover 3 (Slot 3: x=16..19, step #3 y_back_top=6 -> y_front_top=12, slate-blue buckram cover)
    draw_upright_cover(16, 6, tl, band_ys=(14, 18, 21), accent_y=16)

    # Cover 4 (Slot 4: red leather cover leaning out diagonally at the right end, x=21..30, y=8..23)
    # Stepped top edge #4 starts at y_back_top=8, y_front_top=14 at x=29, tucked at bottom x=22, y=17..23
    for x in range(22, 30):
        # Diagonal slant: y_front rises by 1px per column from x=22 (y_front=21) up-right to x=29 (y_front=14)
        y_f = 21 - (x - 22)
        y_b = y_f - 6  # 7px receding 3/4 depth (at x=29: y_b=8, y_f=14)

        # Back/upper outline of leaning red leather cover
        px(img, x, y_b - 1, rd[0])

        # Broad upper-left red leather cover face (y_b .. y_f)
        for y in range(y_b, y_f + 1):
            if y == y_b:
                col = rd[5] if x >= 24 else rd[4]
            elif y == y_b + 1 or x == 22:
                col = rd[4]
            elif y >= y_f - 1 or x <= 23:
                col = rd[2]
            else:
                col = rd[3]
            px(img, x, y, col)

        # Stiff leather-wrapped front thickness bevel below y_f
        px(img, x, y_f + 1, cr[3] if 24 <= x <= 28 else rd[2])
        px(img, x, y_f + 2, rd[0])

    # Left bottom tuck of Cover 4 inside Slot 4 (x=21..22, y=16..23)
    vline(img, 21, 15, 22, rd[0])
    vline(img, 22, 21, 23, rd[2])

    # Rightmost leaning top-end board edge & outline at x=30
    vline(img, 30, 8, 15, rd[0])
    px(img, 29, 15, cr[4])
    px(img, 29, 16, rd[0])

    # Gold-tooled border & center fleuron on the broad leaning red leather cover face
    px(img, 26, 12, yl[4])
    px(img, 27, 11, yl[5])
    px(img, 27, 12, yl[3])
    px(img, 26, 13, yl[3])
    px(img, 28, 10, rd[5])

    # Front half of the low comb-shaped oak rack (overlaps cleanly in front of lower board bases)
    # Horizontal solid oak front base rail (x=2..25, y=24..27)
    for x in range(2, 26):
        px(img, x, 24, cd[5])  # bright top bevel inside comb slot notches
        px(img, x, 25, cd[4] if (x % 5 != 0) else cd[3])
        px(img, x, 26, cd[2] if (x < 22) else cd[1])
        px(img, x, 27, wd[0])

    # 5 Front upright oak comb teeth (x=2..3, 8..9, 14..15, 20..21, 24..25)
    # Note: Tooth 5 (x=24..25, y=18..26) sits directly in front of Cover 4's lower edge, cradling its lean
    for idx, tx in enumerate((2, 8, 14, 20, 24)):
        top_y = 18
        hline(img, tx, tx + 1, top_y - 1, wd[0])
        # Lit 3/4 top cap of comb tooth
        px(img, tx, top_y, cd[6])
        px(img, tx + 1, top_y, cd[5])
        # Front vertical oak face of comb tooth merging smoothly into base rail
        for y in range(top_y + 1, 26):
            c_l = cd[4] if y < 24 else cd[3]
            c_r = cd[3] if y < 22 else cd[2]
            if idx == 4 and y >= 23:
                c_r = cd[1]
            px(img, tx, y, c_l)
            px(img, tx + 1, y, c_r)

    # Restore outer dark wood outline of rack
    vline(img, 1, 17, 27, wd[0])
    vline(img, 26, 18, 27, wd[0])
    hline(img, 1, 26, 27, wd[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-library-leafing-book-statue": build_leafing_book_statue(),
        "fa-library-quilted-folio-case": build_quilted_folio_case(),
        "fa-library-bookbinding-boards": build_bookbinding_boards(),
    }

    for sprite_id, img in sprites.items():
        validate_image(img, (32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()