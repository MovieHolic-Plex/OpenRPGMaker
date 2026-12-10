import math
import os
import pathlib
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
VALID_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, col)


def vline(img, x, y1, y2, col):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    draw = ImageDraw.Draw(img)
    draw.rectangle([min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)], fill=col)


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_copper_hull_patches():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    w = PAL["wood"]
    c = PAL["orange"]
    ink = PAL["ink"]

    # Soft opaque contact shadow under the low oak cradle
    hline(img, 3, 28, 15, ink[0])
    px(img, 2, 15, ink[1])
    px(img, 29, 15, ink[1])
    px(img, 1, 14, ink[1])
    px(img, 30, 14, ink[1])

    # Back oak cradle posts peeking behind the curved copper plates
    rect(img, 2, 1, 4, 5, w[0])
    px(img, 3, 2, w[6])
    px(img, 4, 2, w[5])
    vline(img, 3, 3, 5, w[4])
    vline(img, 4, 3, 5, w[3])

    rect(img, 27, 1, 29, 5, w[0])
    px(img, 27, 2, w[5])
    px(img, 28, 2, w[4])
    vline(img, 27, 3, 5, w[3])
    vline(img, 28, 3, 5, w[2])

    # Front oak cradle bed rail supporting the curved bottom plate
    for x in range(4, 28):
        shade = w[4] if x < 14 else (w[3] if x < 22 else w[2])
        for y in range(10, 14):
            px(img, x, y, shade)
        if 6 <= x <= 12:
            px(img, x, 12, w[5])
        px(img, x, 14, w[0])
    # Joinery pegs on the low oak tie-rail
    px(img, 9, 13, w[5])
    px(img, 10, 13, w[1])
    px(img, 21, 13, w[4])
    px(img, 22, 13, w[1])

    def curve_dy(x):
        if x <= 6 or x >= 25:
            return 0
        if x <= 10 or x >= 21:
            return 1
        return 2

    def copper_top_shade(x):
        if x <= 8:
            return c[2]
        if x <= 10:
            return c[3]
        if x <= 16:
            return c[4]
        if x <= 22:
            return c[3]
        return c[2]

    def copper_lip_shade(x):
        if x <= 18:
            return c[5]
        if x <= 23:
            return c[4]
        return c[3]

    # Plate 3 (uppermost / furthest back curved copper hull plate)
    for x in range(5, 27):
        d = curve_dy(x)
        px(img, x, 0 + d, c[0])
        px(img, x, 1 + d, c[5] if 11 <= x <= 14 else copper_top_shade(x))
        px(img, x, 2 + d, copper_lip_shade(x))
        px(img, x, 3 + d, c[1] if 10 <= x <= 17 else c[0])
    vline(img, 5, 0, 3, c[0])
    vline(img, 26, 0, 3, c[0])

    # Plate 3 corner rivets
    px(img, 7, 2, c[5])
    px(img, 8, 2, c[4])
    px(img, 7, 3, c[3])
    px(img, 8, 3, c[0])

    px(img, 23, 2, c[5])
    px(img, 24, 2, c[3])
    px(img, 23, 3, c[2])
    px(img, 24, 3, c[0])

    # Plate 2 (middle nested curved copper plate)
    for x in range(4, 28):
        d = curve_dy(x)
        px(img, x, 4 + d, c[5] if 12 <= x <= 14 else copper_top_shade(x))
        px(img, x, 5 + d, copper_lip_shade(x))
        px(img, x, 6 + d, c[1] if 9 <= x <= 17 else c[0])
    vline(img, 4, 3, 6, c[0])
    vline(img, 27, 3, 6, c[0])

    # Plate 2 large corner rivets
    px(img, 6, 4, c[5])
    px(img, 7, 4, c[4])
    px(img, 6, 5, c[3])
    px(img, 7, 5, c[0])

    px(img, 24, 4, c[5])
    px(img, 25, 4, c[3])
    px(img, 24, 5, c[2])
    px(img, 25, 5, c[0])

    # Plate 1 (frontmost nested curved copper plate with thick forward lip)
    for x in range(4, 28):
        d = curve_dy(x)
        px(img, x, 7 + d, copper_top_shade(x))
        px(img, x, 8 + d, copper_lip_shade(x))
        apron = c[4] if 9 <= x <= 15 else (c[3] if x <= 21 else c[2])
        px(img, x, 9 + d, apron)
        px(img, x, 10 + d, c[0])
    vline(img, 4, 6, 10, c[0])
    vline(img, 27, 6, 10, c[0])

    # Plate 1 large corner rivets facing forward + seam rivets
    px(img, 5, 8, c[5])
    px(img, 6, 8, c[4])
    px(img, 5, 9, c[3])
    px(img, 6, 9, c[1])
    px(img, 7, 9, c[0])

    px(img, 25, 8, c[5])
    px(img, 26, 8, c[3])
    px(img, 25, 9, c[2])
    px(img, 26, 9, c[0])

    px(img, 12, 10, c[5])
    px(img, 12, 11, c[2])
    px(img, 19, 10, c[5])
    px(img, 19, 11, c[1])

    # Front notched oak cradle cheek blocks clamping the plates on left and right
    rect(img, 1, 5, 4, 14, w[0])
    px(img, 2, 6, w[6])
    px(img, 3, 6, w[6])
    px(img, 2, 7, w[5])
    px(img, 3, 7, w[5])
    for y in range(8, 14):
        px(img, 2, y, w[4])
        px(img, 3, y, w[3])
    px(img, 4, 12, w[4])
    px(img, 4, 13, w[3])
    px(img, 2, 10, w[6])
    px(img, 3, 10, w[1])

    rect(img, 27, 5, 30, 14, w[0])
    px(img, 28, 6, w[5])
    px(img, 29, 6, w[4])
    px(img, 28, 7, w[4])
    px(img, 29, 7, w[3])
    for y in range(8, 14):
        px(img, 28, y, w[3])
        px(img, 29, y, w[2])
    px(img, 27, 12, w[2])
    px(img, 27, 13, w[2])
    px(img, 28, 10, w[5])
    px(img, 29, 10, w[1])

    return img


def draw_scallop_shell(img, cx, y_top, cr):
    # Upright 3/4 cream scallop shell (width 11px, height 15px) with fluted ribs & auricles
    # Row 0: wavy scalloped upper rim peaks
    for dx in (-2, 0, 2):
        px(img, cx + dx, y_top - 1, cr[0])
        px(img, cx + dx, y_top, cr[6])
    for dx in (-3, -1, 1, 3):
        px(img, cx + dx, y_top, cr[0])

    # Row 1: upper 3/4 curved rim thickness
    px(img, cx - 4, y_top + 1, cr[0])
    px(img, cx + 4, y_top + 1, cr[0])
    for dx, sh in [(-3, 5), (-2, 6), (-1, 5), (0, 6), (1, 5), (2, 6), (3, 4)]:
        px(img, cx + dx, y_top + 1, cr[sh])

    # Rows 2..6: broad radiating fluted fan
    rib_map_upper = {
        -4: 5,
        -3: 2,
        -2: 6,
        -1: 3,
        0: 5,
        1: 2,
        2: 4,
        3: 1,
        4: 3,
    }
    rib_map_mid = {
        -4: 4,
        -3: 2,
        -2: 5,
        -1: 2,
        0: 4,
        1: 2,
        2: 4,
        3: 1,
        4: 2,
    }
    for ry in range(2, 7):
        y = y_top + ry
        px(img, cx - 5, y, cr[0])
        px(img, cx + 5, y, cr[0])
        rmap = rib_map_upper if ry <= 3 else rib_map_mid
        for dx in range(-4, 5):
            px(img, cx + dx, y, cr[rmap[dx]])

    # Rows 7..9: tapering fan ribs converging downward
    taper_map = {-3: 5, -2: 2, -1: 5, 0: 4, 1: 2, 2: 4, 3: 1}
    for ry in range(7, 10):
        y = y_top + ry
        px(img, cx - 4, y, cr[0])
        px(img, cx + 4, y, cr[0])
        for dx in range(-3, 4):
            sh = taper_map[dx]
            if ry == 9 and sh >= 5:
                sh = 4
            px(img, cx + dx, y, cr[sh])

    # Rows 10..11: narrower neck above hinge
    neck_map = {-2: 4, -1: 3, 0: 5, 1: 2, 2: 3}
    for ry in range(10, 12):
        y = y_top + ry
        px(img, cx - 3, y, cr[0])
        px(img, cx + 3, y, cr[0])
        for dx in range(-2, 3):
            px(img, cx + dx, y, cr[neck_map[dx]])

    # Rows 12..13: scallop hinge ears (auricles) & swollen umbo tucked in sledge bed
    for ry in (12, 13):
        y = y_top + ry
        px(img, cx - 3, y, cr[0])
        px(img, cx - 2, y, cr[4] if ry == 12 else cr[3])
        px(img, cx - 1, y, cr[5] if ry == 12 else cr[3])
        px(img, cx, y, cr[4] if ry == 12 else cr[2])
        px(img, cx + 1, y, cr[3] if ry == 12 else cr[2])
        px(img, cx + 2, y, cr[2] if ry == 12 else cr[1])
        px(img, cx + 3, y, cr[0])


def draw_shell_diving_sled():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    w = PAL["wood"]
    b = PAL["blue"]
    cr = PAL["cream"]
    st = PAL["steel"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # Contact shadows under both projecting runners and sledge bed
    hline(img, 3, 40, 30, ink[0])
    px(img, 2, 29, asp[0])
    hline(img, 40, 42, 29, ink[0])
    hline(img, 42, 44, 28, asp[0])
    hline(img, 2, 6, 11, ink[0])
    hline(img, 37, 41, 11, ink[0])
    hline(img, 40, 43, 9, asp[0])

    # --- Far (upper/back) wooden runner with rear kick and projecting right curled tip ---
    for x in range(4, 39):
        px(img, x, 7, w[0])
        px(img, x, 8, w[6] if x < 18 else w[5])
        px(img, x, 9, w[3])
        px(img, x, 10, w[0])

    # Far runner rear kick (left projection beyond load)
    far_left = [
        (3, 6, 0), (3, 7, 6), (3, 8, 4), (3, 9, 0),
        (2, 5, 0), (2, 6, 6), (2, 7, 4), (2, 8, 0),
        (1, 5, 0), (1, 6, 0), (1, 7, 0),
    ]
    for x, y, s in far_left:
        px(img, x, y, w[s])

    # Far runner projecting curled tip (right projection x=38..44, y=1..10)
    far_curl = [
        (39, 6, 0), (39, 7, 5), (39, 8, 4), (39, 9, 2), (39, 10, 0),
        (40, 5, 0), (40, 6, 5), (40, 7, 4), (40, 8, 2), (40, 9, 0),
        (41, 4, 0), (41, 5, 5), (41, 6, 4), (41, 7, 2), (41, 8, 0),
        (42, 1, 0), (42, 2, 5), (42, 3, 4), (42, 4, 5), (42, 5, 3), (42, 6, 2), (42, 7, 0),
        (43, 2, 0), (43, 3, 4), (43, 4, 3), (43, 5, 2), (43, 6, 0),
        (44, 3, 0), (44, 4, 0), (44, 5, 0),
        (41, 1, 0), (41, 2, 6), (41, 3, 3),
        (40, 1, 0), (40, 2, 6), (40, 3, 4), (40, 4, 0),
        (39, 2, 0), (39, 3, 5), (39, 4, 0),
        (38, 3, 0),
    ]
    for x, y, s in far_curl:
        px(img, x, y, w[s])

    # Wooden cross-bolsters connecting far runner and near runner around the sledge tray
    for y in range(10, 26):
        px(img, 4, y, w[0])
        px(img, 5, y, w[4] if y < 18 else w[3])
        px(img, 38, y, w[4] if y < 17 else w[2])
        px(img, 39, y, w[0])
    # Forward wooden tow-spreader bar between projecting runners
    for y in range(9, 25):
        if y in (9, 24):
            px(img, 40, y, w[0])

    # --- Low Blue Sledge Bed / Frame (x=6..37, y=9..25) ---
    rect(img, 6, 9, 37, 25, b[0])
    # Top edge of back blue rail
    hline(img, 7, 36, 10, b[4])
    # Recessed interior blue sledge slats & drainage shadows
    rect(img, 8, 11, 35, 18, b[1])
    hline(img, 8, 35, 13, b[2])
    hline(img, 8, 35, 15, b[0])
    hline(img, 8, 35, 17, b[2])

    # Left & right blue sledge side-walls in 3/4 top plane
    for y in range(10, 20):
        px(img, 6, y, b[5])
        px(img, 7, y, b[4])
        px(img, 8, y, b[0] if y >= 11 else b[4])
        px(img, 35, y, b[0] if y >= 11 else b[4])
        px(img, 36, y, b[4])
        px(img, 37, y, b[3])

    # --- Three Upright Cream Scallop Shells nested in the blue sledge ---
    draw_scallop_shell(img, 12, 5, cr)
    draw_scallop_shell(img, 21, 4, cr)
    draw_scallop_shell(img, 30, 5, cr)

    # --- Front Blue Side-Rail overlapping the base of the three upright shells ---
    hline(img, 6, 37, 18, b[0])
    for x in range(6, 38):
        if x in (6, 37):
            vline(img, x, 19, 24, b[0])
        else:
            px(img, x, 19, b[5] if x < 28 else b[4])
            px(img, x, 20, b[4] if x < 30 else b[3])
            px(img, x, 21, b[3] if x < 26 else b[2])
            px(img, x, 22, b[1])  # horizontal plank seam
            px(img, x, 23, b[3] if x < 22 else (b[2] if x < 33 else b[1]))
            px(img, x, 24, b[2] if x < 24 else b[1])
    hline(img, 6, 37, 25, b[0])

    # Steel corner mounting straps fastening blue sledge to runners
    for bx in (8, 34):
        px(img, bx, 19, st[5])
        px(img, bx + 1, 19, st[4])
        for y in range(20, 25):
            px(img, bx, y, st[4] if y < 23 else st[3])
            px(img, bx + 1, y, st[2])
        px(img, bx, 21, st[6])
        px(img, bx, 24, st[0])
        px(img, bx + 1, 24, st[0])

    # --- Near (front/lower) wooden runner with rear kick & large projecting curled tip ---
    for x in range(4, 39):
        px(img, x, 25, w[0])
        px(img, x, 26, w[6] if x < 24 else w[5])
        px(img, x, 27, w[4] if x < 28 else w[3])
        px(img, x, 28, w[3] if x < 20 else w[2])
        px(img, x, 29, w[0])

    # Near runner rear kick (left projection beyond load)
    near_left = [
        (3, 24, 0), (3, 25, 6), (3, 26, 4), (3, 27, 3), (3, 28, 0),
        (2, 23, 0), (2, 24, 6), (2, 25, 4), (2, 26, 2), (2, 27, 0),
        (1, 23, 0), (1, 24, 0), (1, 25, 0), (1, 26, 0),
    ]
    for x, y, s in near_left:
        px(img, x, y, w[s])

    # Near runner projecting curled tip (right projection x=39..46, y=14..28)
    near_curl = [
        (39, 24, 0), (39, 25, 5), (39, 26, 4), (39, 27, 3), (39, 28, 0),
        (40, 23, 0), (40, 24, 5), (40, 25, 4), (40, 26, 3), (40, 27, 2), (40, 28, 0),
        (41, 22, 0), (41, 23, 5), (41, 24, 4), (41, 25, 3), (41, 26, 2), (41, 27, 0),
        (42, 21, 0), (42, 22, 5), (42, 23, 4), (42, 24, 3), (42, 25, 2), (42, 26, 0),
        (43, 19, 0), (43, 20, 5), (43, 21, 4), (43, 22, 3), (43, 23, 2), (43, 24, 1), (43, 25, 0),
        (44, 15, 0), (44, 16, 5), (44, 17, 4), (44, 18, 5), (44, 19, 4), (44, 20, 3), (44, 21, 2), (44, 22, 1), (44, 23, 0),
        (45, 15, 0), (45, 16, 4), (45, 17, 3), (45, 18, 3), (45, 19, 2), (45, 20, 2), (45, 21, 1), (45, 22, 0),
        (46, 16, 0), (46, 17, 0), (46, 18, 0), (46, 19, 0), (46, 20, 0),
        (43, 14, 0), (43, 15, 6), (43, 16, 4), (43, 17, 2), (43, 18, 0),
        (42, 14, 0), (42, 15, 6), (42, 16, 5), (42, 17, 0),
        (41, 14, 0), (41, 15, 6), (41, 16, 4), (41, 17, 3), (41, 18, 0),
        (40, 15, 0), (40, 16, 5), (40, 17, 3), (40, 18, 0),
        (39, 16, 0), (39, 17, 0),
    ]
    for x, y, s in near_curl:
        px(img, x, y, w[s])

    return img


def draw_sailors_peacoat():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    n = PAL["navy"]
    yl = PAL["yellow"]
    kw = PAL["kawara"]
    cr = PAL["cream"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # Soft opaque contact shadows on the quay beneath spread sleeves and thick coat hem
    hline(img, 2, 5, 19, ink[0])
    px(img, 5, 18, ink[0])
    px(img, 6, 17, asp[0])

    hline(img, 26, 29, 19, ink[0])
    px(img, 26, 18, ink[0])
    px(img, 25, 17, asp[0])

    hline(img, 6, 14, 29, ink[0])
    hline(img, 7, 13, 30, asp[0])
    hline(img, 15, 16, 26, ink[0])
    hline(img, 15, 16, 27, asp[0])
    hline(img, 17, 25, 29, ink[0])
    hline(img, 18, 24, 30, asp[0])

    # --- Left Spread Sleeve (3/4 top surface + lower front wool cuff thickness) ---
    left_sleeve_spans = {
        8: (5, 13),
        7: (6, 14),
        6: (7, 15),
        5: (8, 16),
        4: (9, 17),
        3: (10, 18),
        2: (11, 18),
        1: (13, 17),
    }
    for x, (y1, y2) in left_sleeve_spans.items():
        for y in range(y1, y2 + 1):
            if x == 1 or y == y1 or y == y2:
                px(img, x, y, n[0])
            elif y == y1 + 1:
                px(img, x, y, n[5] if 4 <= x <= 6 else n[4])
            elif y >= y2 - 1:
                px(img, x, y, n[1])
            elif y == y2 - 2:
                px(img, x, y, n[2])
            else:
                px(img, x, y, n[4] if y <= y1 + 2 else n[3])
    px(img, 2, 12, n[0])
    # Left turned-back wool cuff detail
    vline(img, 3, 12, 16, n[1])
    vline(img, 2, 13, 16, n[4])
    px(img, 2, 17, n[2])

    # --- Right Spread Sleeve (shaded slightly darker away from top-left light) ---
    right_sleeve_spans = {
        23: (5, 13),
        24: (6, 14),
        25: (7, 15),
        26: (8, 16),
        27: (9, 17),
        28: (10, 18),
        29: (11, 18),
        30: (13, 17),
    }
    for x, (y1, y2) in right_sleeve_spans.items():
        for y in range(y1, y2 + 1):
            if x == 30 or y == y1 or y == y2:
                px(img, x, y, n[0])
            elif y == y1 + 1:
                px(img, x, y, n[4] if x <= 25 else n[3])
            elif y >= y2 - 2:
                px(img, x, y, n[1])
            else:
                px(img, x, y, n[2])
    px(img, 29, 12, n[0])
    # Right turned-back wool cuff detail
    vline(img, 28, 12, 16, n[1])
    vline(img, 29, 13, 16, n[3])
    px(img, 29, 17, n[1])

    # --- Rolled Back Collar Stand & Open Quilted Interior Lining ---
    hline(img, 11, 20, 2, n[0])
    px(img, 11, 3, n[0])
    px(img, 20, 3, n[0])
    hline(img, 12, 15, 3, n[5])
    hline(img, 16, 19, 3, n[4])
    hline(img, 12, 16, 4, n[3])
    hline(img, 17, 19, 4, n[2])
    hline(img, 12, 19, 5, n[0])

    # Open center gap revealing dark quilted slate lining & woven cream label
    for y in range(6, 25):
        for x in range(13, 19):
            q = kw[2] if (x + y) % 2 == 0 and y < 22 else kw[1]
            if x in (14, 17) and y >= 11:
                q = kw[0]
            px(img, x, y, q)
    px(img, 15, 6, cr[5])
    px(img, 16, 6, cr[3])
    hline(img, 14, 17, 25, n[0])

    # --- Left & Right Heavy Navy Wool Front Panels (parted down x=15..16) ---
    for y in range(11, 29):
        if y <= 15:
            lx0, rx1 = 7, 24
        elif y <= 21:
            lx0, rx1 = 6, 25
        elif y <= 27:
            lx0, rx1 = 5, 26
        else:
            lx0, rx1 = 6, 25

        # Left front panel
        for x in range(lx0, 15):
            if y == 28 or x == lx0 or x == 14:
                px(img, x, y, n[0])
            elif y == 27:
                px(img, x, y, n[2] if x <= 9 else n[1])
            elif y == 26:
                px(img, x, y, n[4] if x <= 10 else n[3])
            else:
                sh = n[4] if (x in (8, 13) and 14 <= y <= 24) else n[3]
                px(img, x, y, sh)

        # Right front panel
        for x in range(17, rx1 + 1):
            if y == 28 or x == rx1 or x == 17:
                px(img, x, y, n[0])
            elif y == 27:
                px(img, x, y, n[1])
            elif y == 26:
                px(img, x, y, n[3] if x <= 21 else n[2])
            else:
                if x == 18 and 14 <= y <= 24:
                    sh = n[4]
                elif x <= 21:
                    sh = n[3]
                else:
                    sh = n[2]
                px(img, x, y, sh)

    # Vertical welt hand-warmer pockets on outer hips
    vline(img, 7, 18, 21, n[4])
    vline(img, 8, 18, 21, n[1])
    vline(img, 23, 18, 21, n[0])
    vline(img, 24, 18, 21, n[3])

    # --- Broad Turned-Back Ulster Collar & Peaked Lapels ---
    left_collar_rows = {
        3: [(9, 0), (10, 0), (11, 0)],
        4: [(8, 0), (9, 5), (10, 5), (11, 4), (12, 0)],
        5: [(7, 0), (8, 5), (9, 5), (10, 4), (11, 4), (12, 3), (13, 0)],
        6: [(7, 0), (8, 5), (9, 4), (10, 4), (11, 4), (12, 3), (13, 0)],
        7: [(8, 0), (9, 4), (10, 4), (11, 3), (12, 3), (13, 0)],
        8: [(7, 0), (8, 0), (9, 5), (10, 5), (11, 4), (12, 4), (13, 3), (14, 0)],
        9: [(6, 0), (7, 5), (8, 5), (9, 4), (10, 4), (11, 4), (12, 3), (13, 3), (14, 0)],
        10: [(7, 0), (8, 5), (9, 4), (10, 4), (11, 4), (12, 4), (13, 3), (14, 0)],
        11: [(8, 0), (9, 4), (10, 4), (11, 4), (12, 3), (13, 3), (14, 0)],
        12: [(9, 0), (10, 0), (11, 3), (12, 3), (13, 2), (14, 0)],
        13: [(11, 0), (12, 0), (13, 0)],
    }
    for y, row in left_collar_rows.items():
        for x, s in row:
            px(img, x, y, n[s])

    right_collar_rows = {
        3: [(20, 0), (21, 0), (22, 0)],
        4: [(19, 0), (20, 4), (21, 4), (22, 3), (23, 0)],
        5: [(18, 0), (19, 4), (20, 3), (21, 3), (22, 3), (23, 2), (24, 0)],
        6: [(18, 0), (19, 4), (20, 3), (21, 3), (22, 3), (23, 2), (24, 0)],
        7: [(18, 0), (19, 4), (20, 3), (21, 3), (22, 2), (23, 0)],
        8: [(17, 0), (18, 4), (19, 4), (20, 3), (21, 3), (22, 2), (23, 0), (24, 0)],
        9: [(17, 0), (18, 4), (19, 4), (20, 3), (21, 3), (22, 3), (23, 2), (24, 2), (25, 0)],
        10: [(17, 0), (18, 4), (19, 4), (20, 3), (21, 3), (22, 3), (23, 2), (24, 0)],
        11: [(17, 0), (18, 4), (19, 3), (20, 3), (21, 3), (22, 2), (23, 0)],
        12: [(17, 0), (18, 2), (19, 2), (20, 2), (21, 0), (22, 0)],
        13: [(18, 0), (19, 0), (20, 0)],
    }
    for y, row in right_collar_rows.items():
        for x, s in row:
            px(img, x, y, n[s])

    # --- Two Rows of Large Brass Anchor Buttons Facing Up ---
    for by in (14, 18, 22):
        for bx in (10, 20):
            px(img, bx, by, yl[5])
            px(img, bx + 1, by, yl[4])
            px(img, bx, by + 1, yl[3])
            px(img, bx + 1, by + 1, yl[1])
            # Crisp 3D seat shadow on the wool beneath each brass button
            px(img, bx + 2, by + 1, n[1])
            px(img, bx + 1, by + 2, n[1])
        # Stitched buttonholes near left placket edge
        px(img, 13, by + 1, n[1])

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python generate_sprites.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-copper-hull-patches", (32, 16), draw_copper_hull_patches),
        ("fa-shell-diving-sled", (48, 32), draw_shell_diving_sled),
        ("fa-sailors-peacoat", (32, 32), draw_sailors_peacoat),
    ]

    for sprite_id, (w, h), builder in sprites:
        img = builder()
        validate_sprite(img, w, h, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()