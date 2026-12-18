import sys
import os
import math
import random
import pathlib
from PIL import Image, ImageDraw

PALETTE_DICT = {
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
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"]
}


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_DICT.items()}
VALID_RGBS = {c[:3] for cols in PAL.values() for c in cols}


def put_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put_px(img, x, y, col)


def vline(img, x, y0, y1, col):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put_px(img, x, y, col)


def rect(img, x0, y0, x1, y1, col):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            put_px(img, x, y, col)


def validate_image(img, name):
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{name}: Invalid RGB {(r, g, b)} at ({x}, {y})")


def draw_scroll_pyramid():
    # 32x16: Six thick parchment rolls in a triangular bundle (3 bottom, 2 middle, 1 top)
    # secured by a broad blue belt, cream spiral ends all facing forward, 3/4 top-down depth.
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    cr = PAL["cream"]
    bl = PAL["blue"]
    yl = PAL["yellow"]
    ink = PAL["ink"]

    # Contact shadow at bottom
    hline(img, 4, 28, 15, ink[0])
    hline(img, 3, 29, 14, ink[1])

    def draw_cylinder_top_back(cx_front, cy_front, depth=4):
        # Draws receding cylinder barrel toward top-back (up by depth px, slight shift)
        for d in range(depth, 0, -1):
            y_c = cy_front - d
            # Cylinder cross-section width ~7px (cx-3..cx+3)
            # Top ridge of cylinder
            hline(img, cx_front - 2, cx_front + 2, y_c - 3, cr[0])
            put_px(img, cx_front - 3, y_c - 2, cr[0])
            put_px(img, cx_front + 3, y_c - 2, cr[0])
            # Lit top-left plane of barrel
            put_px(img, cx_front - 2, y_c - 2, cr[5])
            put_px(img, cx_front - 1, y_c - 2, cr[6])
            put_px(img, cx_front, y_c - 2, cr[5])
            put_px(img, cx_front + 1, y_c - 2, cr[4])
            put_px(img, cx_front + 2, y_c - 2, cr[3])
            # Mid/side of barrel
            put_px(img, cx_front - 3, y_c - 1, cr[0])
            hline(img, cx_front - 2, cx_front, y_c - 1, cr[4])
            hline(img, cx_front + 1, cx_front + 2, y_c - 1, cr[2])
            put_px(img, cx_front + 3, y_c - 1, cr[0])
            # Lower barrel sides
            put_px(img, cx_front - 3, y_c, cr[0])
            hline(img, cx_front - 2, cx_front + 2, y_c, cr[2])
            put_px(img, cx_front + 3, y_c, cr[0])

    def draw_spiral_face(cx, cy):
        # 7x7 circular spiral scroll face centered at (cx, cy)
        # Outer dark cream outline
        hline(img, cx - 2, cx + 2, cy - 3, cr[0])
        hline(img, cx - 2, cx + 2, cy + 3, cr[0])
        vline(img, cx - 3, cy - 2, cy + 2, cr[0])
        vline(img, cx + 3, cy - 2, cy + 2, cr[0])

        # Base cream fill inside circle
        rect(img, cx - 2, cy - 2, cx + 2, cy + 2, cr[5])
        # Corner soft bevels inside outline
        put_px(img, cx - 2, cy - 2, cr[4])
        put_px(img, cx + 2, cy - 2, cr[3])
        put_px(img, cx - 2, cy + 2, cr[3])
        put_px(img, cx + 2, cy + 2, cr[2])

        # Bright top-left rim highlight
        put_px(img, cx - 1, cy - 2, cr[6])
        put_px(img, cx, cy - 2, cr[6])
        put_px(img, cx - 2, cy - 1, cr[6])

        # Spiral coil detail (clockwise dark/mid spiral)
        put_px(img, cx, cy, cr[1])       # Dark hollow center
        put_px(img, cx + 1, cy, cr[2])   # Inner spiral right
        put_px(img, cx + 1, cy + 1, cr[2])
        put_px(img, cx, cy + 1, cr[1])   # Spiral bottom turn
        put_px(img, cx - 1, cy + 1, cr[3])
        put_px(img, cx - 1, cy, cr[5])   # Bright inner coil
        put_px(img, cx - 1, cy - 1, cr[6])
        put_px(img, cx, cy - 1, cr[2])   # Upper coil shadow gap
        put_px(img, cx + 1, cy - 1, cr[4])
        put_px(img, cx + 2, cy, cr[3])
        put_px(img, cx, cy + 2, cr[3])

    # Triangular bundle coordinates (front face centers):
    # Row 1 (bottom, 3 rolls): y=11, x=8, 16, 24
    # Row 2 (middle, 2 rolls): y=8,  x=12, 20
    # Row 3 (top, 1 roll):     y=5,  x=16

    # 1. Draw back cylinder depth first (back-to-front order: bottom row barrels, mid barrels, top barrel)
    for bx in (8, 16, 24):
        draw_cylinder_top_back(bx, 11, depth=4)
    # Extra visible side flanks of outer bottom rolls
    for dy in range(4):
        y_b = 7 + dy
        put_px(img, 4, y_b + 1, cr[0])
        put_px(img, 5, y_b, cr[4])
        put_px(img, 27, y_b + 1, cr[0])
        put_px(img, 26, y_b, cr[2])

    for mx in (12, 20):
        draw_cylinder_top_back(mx, 8, depth=4)

    draw_cylinder_top_back(16, 5, depth=3)

    # 2. Broad blue belt wrapping over the 3/4 top-back barrel planes and pinching the sides!
    # Top roll belt segment across top plane (y=1..2, x=13..19)
    hline(img, 14, 18, 0, bl[0])
    hline(img, 13, 19, 1, bl[4])
    put_px(img, 14, 1, bl[5])
    put_px(img, 15, 1, bl[5])
    put_px(img, 13, 1, bl[0])
    put_px(img, 19, 1, bl[0])

    # Diagonal belt straps running down left and right slopes of the pyramid top/sides
    # Left slope strap (from top roll down-left around middle & bottom-left roll)
    left_strap = [(12, 2), (11, 3), (10, 4), (9, 4), (8, 5), (7, 6), (6, 7), (5, 8), (4, 9), (4, 10), (4, 11)]
    for sx, sy in left_strap:
        put_px(img, sx - 1, sy, bl[0])
        put_px(img, sx, sy, bl[4])
        put_px(img, sx + 1, sy, bl[3])
        put_px(img, sx + 2, sy, bl[1])

    # Right slope strap (shaded darker on right side)
    right_strap = [(20, 2), (21, 3), (22, 4), (23, 4), (24, 5), (25, 6), (26, 7), (27, 8), (28, 9), (28, 10), (28, 11)]
    for sx, sy in right_strap:
        put_px(img, sx - 2, sy, bl[1])
        put_px(img, sx - 1, sy, bl[2])
        put_px(img, sx, sy, bl[3])
        put_px(img, sx + 1, sy, bl[0])

    # 3. Draw all 6 forward-facing cream spiral scroll faces cleanly on the front plane
    # Bottom 3 rolls
    draw_spiral_face(8, 11)
    draw_spiral_face(16, 11)
    draw_spiral_face(24, 11)
    # Ambient shadow tucked under middle rolls onto bottom rolls
    hline(img, 10, 14, 11, cr[2])
    hline(img, 18, 22, 11, cr[2])

    # Middle 2 rolls
    draw_spiral_face(12, 8)
    draw_spiral_face(20, 8)

    # Top apex roll
    draw_spiral_face(16, 5)

    # 4. Belt wrapping tightly around the outer edges & bottom underside, plus a visible top buckle!
    # Left side vertical wrap hugging left roll outer cheek
    vline(img, 3, 9, 12, bl[0])
    vline(img, 4, 9, 12, bl[4])
    put_px(img, 4, 9, bl[5])
    vline(img, 5, 10, 13, bl[2])
    put_px(img, 4, 13, bl[0])

    # Right side vertical wrap hugging right roll outer cheek
    vline(img, 29, 9, 12, bl[0])
    vline(img, 28, 9, 12, bl[2])
    vline(img, 27, 10, 13, bl[1])
    put_px(img, 28, 13, bl[0])

    # Bottom belt strap peeking along the base between rolls
    hline(img, 5, 27, 14, bl[0])
    for bx in (11, 12, 13, 19, 20, 21):
        put_px(img, bx, 13, bl[2])
        put_px(img, bx, 14, bl[0])

    # Brass clasp/buckle on the upper-left/top of the blue belt (x=15..17, y=0..1)
    put_px(img, 15, 0, yl[1])
    put_px(img, 16, 0, yl[4])
    put_px(img, 17, 0, yl[2])
    put_px(img, 15, 1, yl[4])
    put_px(img, 16, 1, bl[2])
    put_px(img, 17, 1, yl[3])

    return img


def draw_chaise_bookrest():
    # 48x32: A sloping plum chaise rests on two walnut runners with a broad hinged
    # reading board swung across the seat from one thick side arm.
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    wd = PAL["wood"]       # Walnut runners & frame
    dw = PAL["darkwood"]   # Deep walnut crevices
    cd = PAL["cedar"]      # Warm reading board wood & brass hinge contrast
    pk = PAL["pink"]       # Rich plum upholstery (pink[0..3] + brick/rooftile plum)
    rt = PAL["rooftile"]   # Deep plum/mulberry darks: rt[0]=#2b203f, rt[1]=#562945
    br = PAL["brick"]      # Deep plum shadow: br[0]=#2e1830, br[1]=#4a2236
    yl = PAL["yellow"]     # Brass hinge hardware
    cr = PAL["cream"]      # Open book/page resting or ledge detail on reading board

    # Plum fabric custom ramp from palette colors (darkest outline -> highlight):
    # [0] br[0] #2e1830 (outline)
    # [1] pk[0] #3c1c38 (deep shadow)
    # [2] rt[1] #562945 (mid-dark plum)
    # [3] pk[1] #6a3050 (core plum)
    # [4] pk[2] #984c6a (lit plum top)
    # [5] pk[3] #c47088 (plum specular ridge)
    plum = [br[0], pk[0], rt[1], pk[1], pk[2], pk[3]]

    # 1. Ground contact shadow under the two horizontal walnut runners (x=3..44, y=28..30)
    rect(img, 5, 29, 43, 30, ink[0])
    hline(img, 4, 44, 28, ink[1])
    hline(img, 6, 42, 31, ink[0])

    # 2. Back walnut runner (partially visible through under-frame gap at y=23..25)
    hline(img, 6, 42, 23, dw[0])
    hline(img, 5, 43, 24, wd[2])
    hline(img, 5, 43, 25, dw[1])
    # Back short legs connecting runner to frame
    rect(img, 9, 21, 11, 23, wd[1])
    rect(img, 36, 21, 38, 23, wd[1])

    # 3. Sloping chaise silhouette (3/4 top-down: raised backrest on left x=3..16,
    # long cushioned seat extending right x=14..44, low curved foot end on right x=41..45)
    # Back/far scrolled top rail along upper side of chaise (x=11..35, y=7..11)
    hline(img, 11, 24, 6, plum[0])
    hline(img, 10, 25, 7, plum[4])
    hline(img, 11, 24, 7, plum[5])
    hline(img, 10, 26, 8, plum[3])
    hline(img, 10, 26, 9, plum[2])
    hline(img, 25, 27, 7, plum[0])
    put_px(img, 26, 8, plum[4])
    put_px(img, 27, 8, plum[0])

    # Sloping high headrest / backrest bolster on the left (x=3..16, y=3..21)
    # Top plane of curved plum backrest (3/4 view clearly shows broad top surface y=3..11)
    for y in range(3, 18):
        # Slopes down from left peak (x=4..10 at y=3..6) toward seat junction (x=16 at y=14)
        if y == 3:
            x0, x1 = 5, 9
        elif y == 4:
            x0, x1 = 4, 11
        elif y == 5:
            x0, x1 = 3, 12
        elif y == 6:
            x0, x1 = 3, 13
        elif y <= 10:
            x0, x1 = 3, 13 + (y - 6) // 2
        else:
            x0, x1 = 3 + (y - 11) // 3, 15 + (y - 10) // 2

        for x in range(x0, x1 + 1):
            if y == 3 or x == x0 or x == x1:
                put_px(img, x, y, plum[0])
            elif y <= 6:
                put_px(img, x, y, plum[5] if x < x0 + 4 else plum[4])
            elif x >= x1 - 3:
                # Sloping inner cushion face catching top-left light!
                put_px(img, x, y, plum[4] if y < 13 else plum[3])
            elif x <= x0 + 2:
                put_px(img, x, y, plum[3])
            else:
                put_px(img, x, y, plum[2])

    # Tufted button dimples on sloping backrest
    put_px(img, 9, 8, plum[1])
    put_px(img, 10, 8, plum[5])
    put_px(img, 11, 11, plum[1])
    put_px(img, 12, 11, plum[4])

    # 4. Main cushioned seat top plane (3/4 top-down: y=10..19, x=13..44)
    rect(img, 13, 10, 42, 19, plum[3])
    # Top outline along exposed seat back edge (x=27..43)
    hline(img, 27, 42, 9, plum[0])
    put_px(img, 43, 10, plum[0])
    put_px(img, 44, 11, plum[0])
    vline(img, 45, 12, 20, plum[0])

    # Curved rounded foot bolster on right end (x=40..44, y=10..19)
    rect(img, 41, 11, 44, 18, plum[3])
    vline(img, 41, 10, 16, plum[4])
    put_px(img, 42, 10, plum[4])
    vline(img, 44, 12, 19, plum[1])

    # Top plane cushion lighting (top-left bright plum[4..5], gentle tufted quilting)
    rect(img, 15, 10, 40, 15, plum[4])
    hline(img, 16, 39, 11, plum[5])
    # Tufting dimples on top plane of seat cushion
    for tx, ty in [(19, 13), (26, 13), (34, 13), (39, 13), (22, 16), (37, 16)]:
        put_px(img, tx, ty, plum[1])
        put_px(img, tx + 1, ty, plum[2])
        put_px(img, tx, ty - 1, plum[5])

    # Front Cushion Roll & Upholstered Front Apron (y=18..23, x=5..44)
    hline(img, 12, 43, 18, plum[4])  # Front cushion upper highlight lip
    hline(img, 8, 44, 19, plum[2])
    hline(img, 6, 44, 20, plum[1])
    hline(img, 6, 44, 21, plum[0])

    # Walnut base rail along the chaise front under the plum upholstery (y=22..23, x=5..44)
    hline(img, 5, 44, 22, wd[4])
    hline(img, 6, 20, 22, wd[5])
    hline(img, 5, 44, 23, wd[1])
    put_px(img, 5, 22, wd[0])
    put_px(img, 44, 22, wd[0])

    # 5. Thick front-left / near side arm (walnut structure + padded plum cap, x=11..25, y=15..23)
    # Placed on the near side so the hinged reading board swings clearly from this thick side arm across the seat!
    # Walnut arm pillar & side panel (x=12..25, y=16..22)
    rect(img, 12, 16, 25, 22, wd[0])
    # Top plane of thick walnut side arm (y=16..18, x=13..24) - thick & substantial
    rect(img, 13, 16, 24, 18, wd[5])
    hline(img, 13, 23, 16, wd[6])
    hline(img, 13, 24, 18, wd[4])
    # Front face of thick side arm (y=19..21, x=13..24)
    rect(img, 13, 19, 24, 21, wd[3])
    hline(img, 14, 23, 20, wd[2])
    vline(img, 24, 17, 21, wd[2])

    # 6. Two front legs + full-length front walnut sleigh runner (y=24..29, x=3..45)
    # Short carved walnut stiles connecting base rail (y=23) to front runner (y=27)
    for lx in (9, 23, 38):
        rect(img, lx, 24, lx + 3, 26, wd[0])
        vline(img, lx + 1, 24, 26, wd[4])
        vline(img, lx + 2, 24, 26, wd[2])

    # Front walnut runner (x=3..45, y=26..29) with curved sled tips at both ends
    # Left upturned runner tip (x=3..5, y=25..28)
    put_px(img, 3, 25, wd[0])
    put_px(img, 4, 25, wd[0])
    put_px(img, 3, 26, wd[0])
    put_px(img, 4, 26, wd[6])
    put_px(img, 5, 26, wd[5])
    put_px(img, 4, 27, wd[0])
    put_px(img, 5, 27, wd[4])

    # Right upturned runner tip (x=43..45, y=25..28)
    put_px(img, 44, 25, wd[0])
    put_px(img, 45, 25, wd[0])
    put_px(img, 43, 26, wd[4])
    put_px(img, 44, 26, wd[3])
    put_px(img, 45, 26, wd[0])
    put_px(img, 43, 27, wd[2])
    put_px(img, 44, 27, wd[0])

    # Main horizontal runner beam (x=5..43, y=27..29)
    hline(img, 6, 42, 26, wd[0])     # Runner top outline
    hline(img, 5, 43, 27, wd[5])     # Runner lit top plane
    hline(img, 7, 25, 27, wd[6])     # Top-left highlight on walnut runner
    hline(img, 5, 43, 28, wd[3])     # Runner front face
    hline(img, 28, 43, 28, wd[2])    # Darker right side of runner
    hline(img, 5, 43, 29, wd[0])     # Runner bottom outline

    # 7. Cast shadow from swung reading board onto the plum seat cushion
    poly_shadow = [(23, 15), (34, 11), (36, 15), (26, 18)]
    for sy in range(11, 19):
        for sx in range(23, 37):
            # Subtle diagonal shadow band under board
            if 10 <= sy <= 18 and abs((sx - 23) * 0.4 + (sy - 16)) < 2.2:
                curr = img.getpixel((sx, sy))
                if curr in (plum[3], plum[4], plum[5]):
                    put_px(img, sx, sy, plum[1])

    # 8. Broad hinged reading board swung diagonally across the seat from the thick side arm!
    # Pivot hinge mounted on top of the thick side arm at (x=21..23, y=16..17)
    # Swinging board spans across the seat from near-arm (x=22, y=16) to far side of seat (x=35, y=7..13)
    # Let's draw a crisp rectangular angled reading board in 3/4 view:
    # Corners of top plane of reading board:
    # Front-left: (22, 14), Back-left: (28, 8), Back-right: (36, 10), Front-right: (30, 16)
    img_draw = ImageDraw.Draw(img)
    board_top = [(22, 14), (28, 8), (37, 10), (31, 16)]
    # Front/bottom thickness edge (2px thick cedar/walnut board)
    board_edge = [(22, 15), (31, 17), (37, 11), (37, 10), (31, 16), (22, 14)]

    # Draw shadow beneath pivot arm & board edge
    img_draw.polygon([(22, 16), (31, 18), (38, 12), (37, 11)], fill=plum[0])

    # Board thickness and outline
    img_draw.polygon([(21, 14), (28, 7), (38, 10), (38, 12), (31, 18), (21, 16)], fill=cd[0])
    # Warm polished wood top plane of reading board
    img_draw.polygon(board_top, fill=cd[4])
    # Top-left bright bevel highlight on reading board
    img_draw.line([(22, 13), (28, 8), (36, 10)], fill=cd[6], width=1)
    img_draw.line([(23, 13), (28, 9), (35, 11)], fill=cd[5], width=1)
    # Raised book-stop lip along the lower/reader-facing edge of the reading board (22,14 -> 31,16)
    img_draw.line([(22, 14), (31, 16)], fill=cd[6], width=1)
    img_draw.line([(22, 15), (31, 17)], fill=cd[2], width=1)
    # Right thickness edge shaded darker
    img_draw.line([(31, 17), (37, 11)], fill=cd[1], width=1)

    # Small cream parchment / open page resting on the reading board for unmistakable readability
    img_draw.polygon([(26, 12), (29, 9), (34, 10), (31, 13)], fill=cr[5])
    put_px(img, 29, 10, cr[6])
    put_px(img, 28, 11, cr[6])
    put_px(img, 30, 11, cr[2])  # Center spine crease of open booklet
    put_px(img, 31, 10, cr[3])

    # Brass swing-arm & hinge connecting reading board to the thick side arm at (x=20..23, y=15..17)
    # Brass hinge plate screwed onto top of thick arm
    rect(img, 19, 16, 22, 17, yl[1])
    put_px(img, 19, 16, yl[5])
    put_px(img, 20, 16, yl[4])
    put_px(img, 21, 16, yl[3])
    put_px(img, 20, 17, yl[2])
    # Swing-arm bracket connecting hinge (21, 16) up to board underside (24, 15)
    put_px(img, 22, 16, yl[4])
    put_px(img, 23, 15, yl[5])
    put_px(img, 24, 15, yl[3])
    put_px(img, 23, 16, yl[1])

    return img


def draw_pigeonhole_diamond():
    # 32x48: A diamond-shaped oak letter cabinet stands on a broad horizontal foot with
    # four diagonal cubbies and cream envelope corners protruding from the lowest opening.
    # Strict 3/4 top-down perspective (NOT isometric diamond: front face is a true diamond
    # square tilted 45 deg facing the viewer, with visible receding 3/4 top-left and top-right
    # oak cabinet roof planes above it, resting on a broad horizontal oak pedestal foot).
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    ink = PAL["ink"]
    ok = PAL["floorwood"]  # Rich golden oak ramp (6 shades)
    cd = PAL["cedar"]      # Warm light oak highlights & bevels
    wd = PAL["wood"]       # Dark oak interior cubby shadows & outline support
    dw = PAL["darkwood"]   # Deepest interior cubby recesses
    cr = PAL["cream"]      # Protruding cream envelopes
    rd = PAL["red"]        # Tiny wax seal accent on one envelope corner

    # Oak ramp (darkest outline -> brightest highlight):
    # [0] wd[0] #1e1420 (darkest wood outline)
    # [1] ok[0] #3c1e24 (deep oak shadow)
    # [2] ok[1] #5c3020 (dark oak)
    # [3] ok[2] #804818 (mid-dark oak)
    # [4] ok[3] #a4662c (core golden oak)
    # [5] ok[4] #c48a48 (lit oak)
    # [6] ok[5] #dcb070 (bright oak top highlight)
    # [7] cd[6] #e6c898 (specular edge highlight)
    oak = [wd[0], ok[0], ok[1], ok[2], ok[3], ok[4], ok[5], cd[6]]

    # Geometry overview (fills 32x48 nicely):
    # - Front diamond face centered at cx = 16, cy_front = 26, radius R = 13:
    #   Front apex top: (16, 13)
    #   Front left vertex: (3, 26)
    #   Front right vertex: (29, 26)
    #   Front bottom vertex: (16, 39)  -> meets broad horizontal pedestal neck & foot!
    # - 3/4 Top-down depth: Cabinet extends straight BACKWARD (upward on Y by depth D = 10 px!)
    #   Back apex top: (16, 3)
    #   Back left vertex: (3, 16)
    #   Back right vertex: (29, 16)
    #   This makes the top roof planes span y = 3..26 (about 35% visible top surface above front diamond!),
    #   strictly 3/4 top-down (vertical side drop edges from back corners y=16 to front corners y=26).
    # - Broad horizontal oak foot at y = 39..45, width x = 3..28, contact shadow at y = 45..46.

    cx = 16
    cy_f = 26
    R = 13
    D = 10  # 3/4 vertical depth of top planes!

    # 1. Ground contact shadow under broad horizontal foot (y=45..46)
    hline(img, 4, 27, 46, ink[0])
    hline(img, 3, 28, 45, ink[1])

    # 2. Broad horizontal oak foot & pedestal neck (y=37..45, x=3..28)
    # Short stout pedestal cradle / collar gripping the bottom diamond point (y=36..40, x=9..23)
    rect(img, 10, 37, 22, 40, oak[0])
    rect(img, 11, 37, 21, 39, oak[3])
    rect(img, 11, 37, 15, 39, oak[4])

    # Broad horizontal foot top plane (3/4 top-down visible step at y=39..41, x=4..27)
    hline(img, 4, 27, 39, oak[0])
    rect(img, 4, 40, 27, 41, oak[5])
    hline(img, 5, 22, 40, oak[6])     # Lit top-left of horizontal foot plane
    hline(img, 5, 14, 41, oak[6])
    vline(img, 3, 40, 44, oak[0])     # Left outline of foot
    vline(img, 28, 40, 44, oak[0])    # Right outline of foot

    # Broad horizontal foot front face (y=42..44, x=4..27)
    hline(img, 4, 27, 42, oak[7])     # Crisp front bevel highlight of foot
    hline(img, 20, 27, 42, oak[5])    # Right side slightly less bright
    hline(img, 4, 27, 43, oak[4])     # Main oak front face
    hline(img, 18, 27, 43, oak[3])    # Shaded right half + wood grain
    put_px(img, 8, 43, oak[3])
    put_px(img, 13, 43, oak[5])
    put_px(img, 22, 43, oak[2])
    hline(img, 4, 27, 44, oak[2])     # Lower molded base shadow
    hline(img, 4, 15, 44, oak[3])
    hline(img, 3, 28, 45, oak[0])     # Bottom outline of foot

    # 3. 3/4 Top-Down Roof Planes of the Diamond Oak Cabinet (y = 3..26)
    # Left roof plane: parallelogram from Back-Top (16, 3) -> Back-Left (3, 16) -> Front-Left (3, 26) -> Front-Top (16, 13)
    # Right roof plane: parallelogram from Back-Top (16, 3) -> Back-Right (29, 16) -> Front-Right (29, 26) -> Front-Top (16, 13)
    for x in range(3, 30):
        dist = abs(x - cx)
        y_back = 3 + dist          # Back roof edge
        y_front = 13 + dist        # Front diamond upper rim
        is_left = (x < cx)

        for y in range(y_back, y_front):
            # Outlines at back edge and outer vertical side edges (x=3 and x=29)
            if y == y_back or x == 3 or x == 29:
                put_px(img, x, y, oak[0])
            elif x == cx:
                # Center top ridge seam extending from back apex (16,3) to front apex (16,13)
                put_px(img, x, y, oak[7] if y < 11 else oak[6])
            elif is_left:
                # Top-left roof plane faces directly into the top-left light source -> bright golden oak!
                if y == y_back + 1:
                    put_px(img, x, y, oak[7])
                elif (x + y) % 5 == 0:
                    put_px(img, x, y, oak[5])  # Subtle diagonal oak grain
                else:
                    put_px(img, x, y, oak[6])
            else:
                # Top-right roof plane slopes away to the right -> warm mid-lit oak
                if y == y_back + 1:
                    put_px(img, x, y, oak[5])
                elif (y - x) % 5 == 0:
                    put_px(img, x, y, oak[3])  # Subtle diagonal oak grain
                else:
                    put_px(img, x, y, oak[4])

    # Clean dark outline along the back roof edges
    for d in range(0, R + 1):
        put_px(img, cx - d, 3 + d, oak[0])
        put_px(img, cx + d, 3 + d, oak[0])

    # 4. Front Diamond Cabinet Face (centered at (16, 26), Manhattan radius |x-16| + |y-26| <= 13)
    # Outer diamond frame thickness = 2px, plus internal diagonal X-dividers forming 4 diagonal cubbies:
    # A 2x2 diagonal grid inside the diamond!
    # In diamond coordinates: u = (x - cx) + (y - cy_f), v = (x - cx) - (y - cy_f)
    # Notice for Manhattan diamond |dx| + |dy| <= 13:
    # Wait: a diamond square rotated 45 deg has edges where u = dx + dy in [-13, 13] and v = dx - dy in [-13, 13]!
    # Let's check: |dx| + |dy| <= 13 IS max(|dx + dy|, |dx - dy|) <= 13!
    # Yes! Because max(|u|, |v|) = |dx| + |dy|!
    # That means:
    # - Outer frame is 11 <= max(|u|, |v|) <= 13 (with max == 13 being the 1px dark outline, 11..12 being the oak frame!)
    # - Internal diagonal cross dividers along u in (-1, 0, 1) and v in (-1, 0, 1) split the interior into
    #   EXACTLY FOUR symmetric diagonal diamond cubbies:
    #   1. Top cubby:    u in [-10, -2], v in [-10, -2] -> Wait:
    #      At top apex (dx=0, dy=-9): u = -9, v = +9!
    #      Let's verify signs of (u, v) for all 4 cubbies:
    #      - Top cubby    (dx ~ 0,  dy < 0): u = dx+dy < 0, v = dx-dy > 0  -> u in [-10, -2], v in [2, 10]
    #      - Left cubby   (dx < 0,  dy ~ 0): u = dx+dy < 0, v = dx-dy < 0  -> u in [-10, -2], v in [-10, -2]
    #      - Right cubby  (dx > 0,  dy ~ 0): u = dx+dy > 0, v = dx-dy > 0  -> u in [2, 10],   v in [2, 10]
    #      - Lowest cubby (dx ~ 0,  dy > 0): u = dx+dy > 0, v = dx-dy < 0  -> u in [2, 10],   v in [-10, -2]
    # Look how clean and mathematically exact that is! Each of the 4 diagonal cubbies is an 9x9 rotated diamond cell!

    for y in range(cy_f - R, cy_f + R + 1):
        for x in range(cx - R, cx + R + 1):
            dx = x - cx
            dy = y - cy_f
            u = dx + dy
            v = dx - dy
            m = max(abs(u), abs(v))
            if m > R:
                continue

            if m == R:
                # Outer diamond frame outline:
                # Upper rim between roof plane and front face gets bright crisp bevel highlight inside a dark joint,
                # bottom/outer edges get dark oak outline oak[0]
                if dy <= 0 and (abs(u) == R or abs(v) == R):
                    put_px(img, x, y, oak[1])  # Crisp dark structural crease separating roof plane & front bevel
                else:
                    put_px(img, x, y, oak[0])
            elif m in (R - 1, R - 2):
                # 2px solid oak outer diamond frame molding
                if dy < 0 and dx <= 0:
                    put_px(img, x, y, oak[6] if m == R - 1 else oak[5])
                elif dy < 0 and dx > 0:
                    put_px(img, x, y, oak[5] if m == R - 1 else oak[4])
                elif dy >= 0 and dx < 0:
                    put_px(img, x, y, oak[4] if m == R - 1 else oak[3])
                else:
                    put_px(img, x, y, oak[3] if m == R - 1 else oak[2])
            elif abs(u) <= 1 or abs(v) <= 1:
                # Internal diagonal cross shelves dividing the 4 cubbies!
                if u == 0 and v == 0:
                    put_px(img, x, y, oak[6])  # Center join highlight
                elif (abs(u) <= 1 and u == -1) or (abs(v) <= 1 and v == 1):
                    # Upper-left facing bevel of diagonal shelves catches top-left light
                    put_px(img, x, y, oak[5])
                elif u == 0 or v == 0:
                    put_px(img, x, y, oak[4])
                else:
                    # Lower-right underside edge of diagonal shelves
                    put_px(img, x, y, oak[2])
            else:
                # Inside one of the 4 diagonal cubbies!
                # Show 3/4 interior depth: deep shadow near upper-left overhang, visible warm floor shelf on lower-left/lower-right!
                # In each cubby, let u0, v0 be local position within its [2..10] range:
                # Upper-left walls cast deep shadow (dw[0..1]); lower inner diagonal shelf floor catches dim warm oak light (oak[1..3])
                in_top = (u <= -2 and v >= 2)
                in_left = (u <= -2 and v <= -2)
                in_right = (u >= 2 and v >= 2)
                in_bottom = (u >= 2 and v <= -2)

                # Distance from top-left overhanging walls of the cubby:
                if in_top:
                    d_ul_1 = u - (-10)   # 0 at top-left wall (u=-10), 8 at bottom-right shelf (u=-2)
                    d_ul_2 = 10 - v      # 0 at top-right wall (v=10), 8 at bottom-left shelf (v=2)
                elif in_left:
                    d_ul_1 = u - (-10)
                    d_ul_2 = (-2) - v
                elif in_right:
                    d_ul_1 = u - 2
                    d_ul_2 = 10 - v
                else:  # in_bottom
                    d_ul_1 = u - 2
                    d_ul_2 = (-2) - v

                # Deep interior back wall in upper portion of cubby, lighter angled oak floor along lower cubby walls
                if d_ul_1 <= 2 or d_ul_2 <= 1:
                    put_px(img, x, y, dw[0])
                elif d_ul_1 <= 4 or d_ul_2 <= 3:
                    put_px(img, x, y, dw[1])
                elif d_ul_1 >= 7:
                    # Lit inner diagonal shelf floor thickness visible inside cubby (3/4 view!)
                    put_px(img, x, y, oak[3])
                elif d_ul_2 >= 7:
                    put_px(img, x, y, oak[2])
                else:
                    put_px(img, x, y, dw[2])

    # Optional subtle tucked letter hint deep inside top-left/right cubby so it reads clearly as a letter cabinet,
    # while keeping the main prominent protruding cream envelope corners in the lowest opening per prompt!
    # (Prompt specifically says: "with four diagonal cubbies and cream envelope corners protruding from the lowest opening")
    # Let's keep the upper 3 cubbies empty/clean dark wood recesses so all 4 diagonal cubbies read super crisply,
    # and make multiple layered cream envelope corners protrude unmistakably from the lowest opening!

    # 5. Cream envelope corners protruding forward & downward-outward from the lowest diamond opening!
    # Lowest cubby center is around (x=16, y=32), opening spans x=12..20, y=28..36, with frame bottom at y=37..39.
    # Let's draw two crisp overlapping cream envelopes tucked inside the lowest cubby with their triangular/angled
    # corners protruding out past the lower oak frame rim (overlapping y=33..39, x=11..21) for strong 3D pop!

    # Back/upper envelope tucked inside lowest cubby, corner poking left-forward (x=12..17, y=31..36)
    env1 = [
        (14, 31, cr[0]), (15, 31, cr[0]),
        (13, 32, cr[0]), (14, 32, cr[5]), (15, 32, cr[4]), (16, 32, cr[0]),
        (12, 33, cr[0]), (13, 33, cr[6]), (14, 33, cr[5]), (15, 33, cr[3]), (16, 33, cr[0]),
        (11, 34, cr[0]), (12, 34, cr[6]), (13, 34, cr[5]), (14, 34, cr[4]), (15, 34, cr[0]),
        (11, 35, cr[0]), (12, 35, cr[5]), (13, 35, cr[3]), (14, 35, cr[0]),
        (12, 36, cr[0]), (13, 36, cr[0]),
    ]
    for ex, ey, ecol in env1:
        put_px(img, ex, ey, ecol)

    # Second prominent cream envelope corner protruding forward and right-downward over the lower diamond frame lip!
    # Spans x=14..21, y=31..38, casting a 1px dark shadow onto the oak molding below it!
    # Cast shadow on oak frame / pedestal collar
    put_px(img, 16, 38, oak[0])
    put_px(img, 17, 39, oak[0])
    put_px(img, 18, 38, oak[0])
    put_px(img, 19, 37, oak[1])
    put_px(img, 20, 36, oak[1])

    env2 = [
        (16, 31, cr[0]), (17, 31, cr[0]),
        (15, 32, cr[0]), (16, 32, cr[4]), (17, 32, cr[5]), (18, 32, cr[0]),
        (15, 33, cr[0]), (16, 33, cr[5]), (17, 33, cr[6]), (18, 33, cr[5]), (19, 33, cr[0]),
        (14, 34, cr[0]), (15, 34, cr[6]), (16, 34, cr[5]), (17, 34, cr[3]), (18, 34, cr[5]), (19, 34, cr[4]), (20, 34, cr[0]),
        (15, 35, cr[0]), (16, 35, cr[6]), (17, 35, cr[5]), (18, 35, cr[2]), (19, 35, cr[4]), (20, 35, cr[3]), (21, 35, cr[0]),
        (16, 36, cr[0]), (17, 36, cr[6]), (18, 36, cr[5]), (19, 36, cr[3]), (20, 36, cr[0]),
        (16, 37, cr[0]), (17, 37, cr[5]), (18, 37, cr[4]), (19, 37, cr[0]),
        (17, 38, cr[0]), (18, 38, cr[0]),
    ]
    for ex, ey, ecol in env2:
        put_px(img, ex, ey, ecol)

    # Tiny red wax seal dot on envelope flap seam at (17, 34) for unmistakable letter detail
    put_px(img, 17, 34, rd[2])
    put_px(img, 17, 35, rd[1])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-library-scroll-pyramid": (draw_scroll_pyramid(), (32, 16)),
        "fa-library-chaise-bookrest": (draw_chaise_bookrest(), (48, 32)),
        "fa-library-pigeonhole-diamond": (draw_pigeonhole_diamond(), (32, 48)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA" or img.size != expected_size:
            raise ValueError(f"{sprite_id}: Expected RGBA {expected_size}, got {img.mode} {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()