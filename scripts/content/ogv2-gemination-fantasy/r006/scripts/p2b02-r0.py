import sys
import os
import math
import random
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


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
VALID_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(img, x, y, col)


def vline(img, x, y0, y1, col):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(img, x, y, col)


def rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, col)


def validate_image(img, name):
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: invalid RGB {(r,g,b)} at ({x},{y})")


def draw_tourney_cup():
    """16x32 silver prize cup on flared square foot, open gold rim, high loop handles, raised laurel wreath."""
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    st = PAL["steel"]
    cw = PAL["coolwhite"]
    yl = PAL["yellow"]
    dw = PAL["darkwood"]
    asp = PAL["asphalt"]

    # Contact shadow at base (y=29..31)
    hline(img, 3, 12, 30, asp[0])
    hline(img, 2, 13, 29, asp[1])
    hline(img, 4, 11, 31, asp[0])

    # Flared square foot / plinth in 3/4 top-down (y=23..29)
    # Dark outline of plinth
    rect(img, 2, 26, 13, 29, dw[0])
    # Top 3/4 plane of flared square foot (y=23..25)
    hline(img, 4, 11, 23, dw[1])
    hline(img, 3, 12, 24, dw[4])
    hline(img, 2, 13, 25, dw[5])
    put(img, 2, 25, dw[1])
    put(img, 13, 25, dw[0])
    put(img, 3, 24, dw[1])
    put(img, 12, 24, dw[0])
    # Highlight top-left of square foot top plane
    hline(img, 4, 8, 24, dw[5])
    hline(img, 3, 7, 25, PAL["wood"][5])

    # Front face of square foot (y=26..28)
    for y in range(26, 29):
        put(img, 3, y, dw[4])
        put(img, 4, y, dw[4])
        hline(img, 5, 10, y, dw[3])
        put(img, 11, y, dw[2])
        put(img, 12, y, dw[1])
    # Silver nameplate / trim on square plinth front
    hline(img, 5, 10, 27, st[5])
    put(img, 5, 27, cw[4])
    put(img, 10, 27, st[3])
    # Flared bottom lip (y=29)
    hline(img, 2, 13, 29, dw[0])
    hline(img, 3, 11, 28, dw[2])
    hline(img, 3, 6, 28, dw[4])

    # Silver flared collar connecting stem to square foot (y=22..24)
    hline(img, 5, 10, 24, st[1])
    hline(img, 6, 9, 24, st[4])
    put(img, 6, 24, cw[4])
    hline(img, 4, 11, 25, st[1])
    hline(img, 5, 10, 25, st[5])
    put(img, 5, 25, cw[5])
    put(img, 9, 25, st[3])
    put(img, 10, 25, st[2])

    # Stem & knop (y=18..23)
    for y in range(19, 24):
        put(img, 6, y, st[0])
        put(img, 7, y, cw[4] if y != 21 else cw[5])
        put(img, 8, y, st[4] if y != 21 else st[5])
        put(img, 9, y, st[0])
    # Knop (ring at y=21)
    put(img, 5, 21, st[0])
    put(img, 6, 21, cw[5])
    put(img, 7, 21, cw[5])
    put(img, 8, 21, st[5])
    put(img, 9, 21, st[3])
    put(img, 10, 21, st[0])
    # Gold accent ring under cup bowl (y=19)
    put(img, 6, 19, yl[0])
    put(img, 7, 19, yl[4])
    put(img, 8, 19, yl[3])
    put(img, 9, 19, yl[0])

    # High loop handles (flanking bowl & rising above rim, y=2..15)
    # Left high loop handle (x=0..3, y=2..15)
    left_handle_pts = [
        (3, 4), (2, 2), (1, 2), (0, 3), (0, 4), (0, 5), (0, 6), (0, 7),
        (0, 8), (1, 9), (1, 10), (1, 11), (2, 12), (2, 13), (3, 14), (4, 15)
    ]
    # Outline around handle pixels carefully or use clean 2px ribbon handle
    # Left handle outer & inner shades (silver / gold-trimmed silver)
    # Let's make high loop handles bright silver with dark steel[0] outline so they read unmistakably!
    lh_outline = [
        (1, 1), (2, 1), (3, 2), (3, 3),
        (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (0, 7), (0, 8), (0, 9),
        (1, 10), (1, 11), (1, 12), (2, 13), (2, 14), (3, 15),
        (2, 4), (2, 5), (2, 9), (3, 12)
    ]
    for px, py in lh_outline:
        put(img, px, py, st[0])
    lh_highlight = [
        (1, 2), (2, 2), (2, 3),
        (1, 3), (1, 4), (1, 5), (1, 6), (1, 7), (1, 8),
        (2, 10), (2, 11), (2, 12), (3, 13), (3, 14)
    ]
    for px, py in lh_highlight:
        put(img, px, py, cw[5] if py < 7 else st[5])
    put(img, 1, 8, st[4])
    put(img, 1, 9, st[4])
    put(img, 2, 9, st[0])

    # Right high loop handle (x=12..15, y=2..15)
    rh_outline = [
        (13, 1), (14, 1), (12, 2), (12, 3),
        (15, 2), (15, 3), (15, 4), (15, 5), (15, 6), (15, 7), (15, 8), (15, 9),
        (14, 10), (14, 11), (14, 12), (13, 13), (13, 14), (12, 15),
        (13, 4), (13, 5), (13, 9), (12, 12)
    ]
    for px, py in rh_outline:
        put(img, px, py, st[0])
    rh_fill = [
        (13, 2), (14, 2), (13, 3),
        (14, 3), (14, 4), (14, 5), (14, 6), (14, 7), (14, 8),
        (13, 10), (13, 11), (13, 12), (12, 13), (12, 14)
    ]
    for px, py in rh_fill:
        put(img, px, py, st[5] if py < 5 else (st[4] if py < 10 else st[3]))
    put(img, 14, 2, cw[4])
    put(img, 14, 8, st[2])
    put(img, 14, 9, st[2])
    put(img, 13, 9, st[0])

    # Large Silver Cup Bowl (y=5..18, x=3..12)
    bowl_rows = {
        7: (3, 12),
        8: (3, 12),
        9: (3, 12),
        10: (3, 12),
        11: (3, 12),
        12: (3, 12),
        13: (3, 12),
        14: (4, 11),
        15: (4, 11),
        16: (5, 10),
        17: (5, 10),
        18: (6, 9),
    }
    for y, (x0, x1) in bowl_rows.items():
        put(img, x0, y, st[0])
        put(img, x1, y, st[0])
        w = x1 - x0 - 1
        for i, x in enumerate(range(x0 + 1, x1)):
            # Cylindrical specular shading from top-left
            frac = i / max(1, w - 1)
            if frac < 0.22:
                c = st[5]
            elif frac < 0.48:
                c = cw[5] if y < 14 else cw[4]
            elif frac < 0.72:
                c = st[5] if y < 13 else st[4]
            elif frac < 0.88:
                c = st[3]
            else:
                c = st[2]
            put(img, x, y, c)

    # Bottom outline check on bowl taper
    put(img, 4, 16, st[0])
    put(img, 11, 16, st[0])
    put(img, 5, 18, st[0])
    put(img, 10, 18, st[0])

    # Open Gold Rim in 3/4 top-down perspective (oval top plane y=3..8, x=3..12)
    # Visible open hollow interior + thick gold rim!
    # Back edge of gold rim (y=3..4)
    hline(img, 5, 10, 3, yl[0])
    put(img, 4, 4, yl[0])
    put(img, 11, 4, yl[0])
    hline(img, 5, 10, 4, yl[4])
    put(img, 6, 4, yl[5])
    put(img, 7, 4, yl[5])

    # Side walls of rim & dark interior hollow (y=5..6)
    put(img, 3, 5, yl[0])
    put(img, 4, 5, yl[5])
    # Hollow interior of the cup (dark gold/shadow inside open mouth, lit on far-right inner wall)
    put(img, 5, 5, yl[1])
    put(img, 6, 5, yl[0])
    put(img, 7, 5, yl[1])
    put(img, 8, 5, yl[1])
    put(img, 9, 5, yl[2])
    put(img, 10, 5, yl[3])
    put(img, 11, 5, yl[3])
    put(img, 12, 5, yl[0])

    put(img, 3, 6, yl[0])
    put(img, 4, 6, yl[5])
    put(img, 5, 6, yl[1])
    put(img, 6, 6, yl[1])
    put(img, 7, 6, yl[2])
    put(img, 8, 6, yl[2])
    put(img, 9, 6, yl[3])
    put(img, 10, 6, yl[2])
    put(img, 11, 6, yl[4])
    put(img, 12, 6, yl[0])

    # Front lip of open gold rim curving forward (y=7..8)
    put(img, 3, 7, yl[0])
    put(img, 4, 7, yl[4])
    hline(img, 5, 8, 7, yl[5])
    put(img, 9, 7, yl[4])
    put(img, 10, 7, yl[3])
    put(img, 11, 7, yl[2])
    put(img, 12, 7, yl[0])

    # Lower edge / shadow under front gold lip (y=8)
    put(img, 4, 8, yl[2])
    hline(img, 5, 7, 8, yl[4])
    hline(img, 8, 10, 8, yl[3])
    put(img, 11, 8, yl[1])

    # Raised Laurel Wreath on the front of the silver bowl (x=5..10, y=10..15)
    # Using gold/moss/green or embossed gold laurel wreath so it reads crisp and iconic!
    # A raised golden/green-gold or embossed gold laurel wreath: let's make it raised gold/yellow + subtle relief shadow in steel[3]
    # Left laurel branch: (5,11), (5,12), (5,13), (6,14), (7,14)
    # Right laurel branch: (10,11), (10,12), (10,13), (9,14), (8,14)
    # Top open tips at (6,10) and (9,10), tied ribbon/knot at (7,15),(8,15)
    laurel_bright = [(6, 10), (5, 11), (5, 12), (5, 13), (6, 14)]
    laurel_mid = [(9, 10), (10, 11), (10, 12), (7, 14), (8, 14)]
    laurel_shade = [(10, 13), (9, 14), (7, 15), (8, 15)]
    for lx, ly in laurel_bright:
        put(img, lx, ly, yl[5])
    for lx, ly in laurel_mid:
        put(img, lx, ly, yl[4])
    for lx, ly in laurel_shade:
        put(img, lx, ly, yl[2])
    # Relief cast shadow right/below the raised wreath on the silver bowl
    put(img, 6, 11, st[3])
    put(img, 6, 13, st[3])
    put(img, 11, 12, st[2])
    put(img, 11, 13, st[2])
    put(img, 10, 14, st[2])
    put(img, 9, 15, st[2])

    return img


def draw_linen_mangle():
    """32x32: Two pale wooden rollers span a blue trestle, side crank rising above frame, broad white sheet folded over front roller."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    bl = PAL["blue"]
    nv = PAL["navy"]
    cd = PAL["cedar"]
    cr = PAL["cream"]
    wh = PAL["white"]
    st = PAL["steel"]
    asp = PAL["asphalt"]

    # Contact shadow under trestle legs and hanging linen (y=28..31)
    hline(img, 2, 28, 30, asp[0])
    hline(img, 3, 27, 29, asp[1])
    hline(img, 3, 8, 31, asp[0])
    hline(img, 22, 27, 31, asp[0])
    hline(img, 9, 21, 31, asp[1])

    # --- Back elements of Blue Trestle Frame ---
    # Trestle low stretcher bar between left and right A-frame legs (y=24..26, x=5..25)
    rect(img, 5, 24, 25, 26, bl[0])
    hline(img, 6, 24, 24, bl[3])
    hline(img, 6, 24, 25, bl[2])

    # Left Trestle Side Post & Splayed Feet (x=2..7, y=7..30)
    # Back splayed foot (3/4 depth)
    rect(img, 2, 25, 4, 28, bl[0])
    put(img, 3, 25, bl[3])
    put(img, 3, 26, bl[2])
    put(img, 3, 27, bl[1])

    # Right Trestle Side Post & Splayed Feet (x=23..28, y=7..30)
    # Back splayed foot
    rect(img, 26, 25, 28, 28, bl[0])
    put(img, 27, 25, bl[2])
    put(img, 27, 26, bl[1])

    # Top Blue Crossbeam / Cap Bar of Trestle (y=6..9, x=3..27) - 3/4 top plane visible!
    rect(img, 3, 6, 27, 9, bl[0])
    hline(img, 4, 26, 7, bl[4])  # Top plane lit
    hline(img, 5, 18, 7, bl[5])  # Top-left bright highlight
    hline(img, 4, 26, 8, bl[3])  # Front edge of top bar

    # Left upright housing column (x=3..7, y=7..30)
    rect(img, 3, 7, 7, 30, bl[0])
    # Top plane of left post cap (y=6..8, x=3..7)
    rect(img, 4, 7, 6, 8, bl[5])
    put(img, 6, 8, bl[4])
    # Front face of left post (y=9..29)
    for y in range(9, 30):
        put(img, 4, y, bl[4] if y < 20 else bl[3])
        put(img, 5, y, bl[3] if y < 22 else bl[2])
        put(img, 6, y, bl[2] if y < 24 else bl[1])
    # Left post flared front foot (y=27..30, x=2..7)
    rect(img, 2, 28, 7, 30, bl[0])
    hline(img, 3, 6, 28, bl[4])
    hline(img, 3, 5, 29, bl[3])
    put(img, 6, 29, bl[1])

    # Right upright housing column (x=23..27, y=7..30)
    rect(img, 23, 7, 27, 30, bl[0])
    # Top plane of right post cap (y=7..8, x=24..26)
    rect(img, 24, 7, 26, 8, bl[4])
    put(img, 24, 7, bl[5])
    # Front face of right post (y=9..29)
    for y in range(9, 30):
        put(img, 24, y, bl[3] if y < 20 else bl[2])
        put(img, 25, y, bl[2] if y < 22 else bl[1])
        put(img, 26, y, bl[1])
    # Right post flared front foot (y=28..30, x=23..28)
    rect(img, 23, 28, 28, 30, bl[0])
    hline(img, 24, 27, 28, bl[3])
    hline(img, 24, 26, 29, bl[2])
    put(img, 27, 29, bl[1])

    # --- Two Pale Wooden Rollers spanning between x=7 and x=23 ---
    # 1) Upper / Back Pale Wooden Roller (y=9..14, x=7..23)
    # Visible clearly in 3/4 top-down view!
    hline(img, 7, 23, 9, cd[0])
    hline(img, 7, 23, 10, cr[5])  # Top surface of upper pale roller
    hline(img, 8, 19, 10, cr[6])  # Bright top-left highlight
    hline(img, 7, 23, 11, cr[4])
    hline(img, 7, 23, 12, cr[3])
    hline(img, 7, 23, 13, cd[3])
    hline(img, 7, 23, 14, cd[0])
    # Wood grain ticks on upper roller
    for gx in (9, 14, 19, 21):
        put(img, gx, 11, cr[3])
        put(img, gx + 1, 11, cr[3])
        put(img, gx, 12, cd[4])
    # End shadow near posts
    vline(img, 7, 10, 13, cd[2])
    vline(img, 23, 10, 13, cd[1])
    # Iron axle pins on posts for upper roller
    put(img, 5, 11, st[0])
    put(img, 5, 12, st[4])
    put(img, 25, 11, st[0])
    put(img, 25, 12, st[3])

    # 2) Lower / Front Pale Wooden Roller (y=15..20, x=7..23)
    # Left & right ends of front pale wooden roller remain uncovered so both rollers are unmistakably pale wood!
    # The broad white sheet (x=10..20) folds over the middle/broad span of this front roller!
    hline(img, 7, 23, 15, cd[0])
    hline(img, 7, 23, 16, cr[5])  # Top plane of front roller
    hline(img, 7, 23, 17, cr[6])  # Highlight
    hline(img, 7, 23, 18, cr[4])
    hline(img, 7, 23, 19, cd[4])
    hline(img, 7, 23, 20, cd[0])
    # Wood grain & end shading on exposed roller ends (x=7..10 and x=21..23)
    vline(img, 7, 16, 19, cd[2])
    put(img, 8, 17, cr[5])
    put(img, 9, 18, cd[4])
    vline(img, 23, 16, 19, cd[1])
    put(img, 22, 18, cd[3])
    # Iron axle pin on left post for front roller
    put(img, 5, 17, st[0])
    put(img, 5, 18, st[4])

    # --- Broad White Sheet fed from nip & folded over the Front Roller (x=9..21, y=13..28) ---
    # Sheet emerges from between the two rollers (y=13..15), wraps over the top & front of the front roller (y=15..20),
    # and hangs down in crisp vertical folds in front (y=20..28), with a layered folded edge!
    # Top feed coming between upper and lower rollers (y=13..15, x=10..20)
    hline(img, 10, 20, 13, wh[0])
    hline(img, 10, 20, 14, wh[3])
    hline(img, 11, 18, 14, wh[4])
    put(img, 9, 14, wh[0])
    put(img, 21, 14, wh[0])

    # Sheet wrapping over top plane of front roller (y=15..18, x=9..21)
    for y in range(15, 28):
        put(img, 9, y, wh[0])
        put(img, 21, y, wh[0])

    # Top curved crest of white sheet over front roller (y=15..17)
    hline(img, 10, 20, 15, wh[5])
    hline(img, 11, 18, 15, wh[6])  # Crisp sunlit top plane of folded linen
    hline(img, 10, 20, 16, wh[6])
    put(img, 19, 16, wh[5])
    put(img, 20, 16, wh[4])
    hline(img, 10, 20, 17, wh[5])
    hline(img, 11, 16, 17, wh[6])
    put(img, 20, 17, wh[3])

    # Front drape of the folded white sheet (y=18..27, x=10..20)
    # Shows two layered hems (folded sheet: front layer ends at y=25, under-layer extends to y=27)
    for y in range(18, 25):
        for x in range(10, 21):
            # Subtle vertical soft drape pleat columns
            if x in (10, 11):
                c = wh[5]
            elif x in (12, 13):
                c = wh[6] if y < 22 else wh[5]
            elif x == 14:
                c = wh[3]  # soft fold valley
            elif x in (15, 16):
                c = wh[5]
            elif x == 17:
                c = wh[4]
            elif x == 18:
                c = wh[2]  # deeper right fold valley
            elif x == 19:
                c = wh[4]
            else:
                c = wh[3]
            put(img, x, y, c)

    # Upper layer folded hem at y=25
    hline(img, 10, 20, 25, wh[1])
    hline(img, 11, 17, 24, wh[5])
    # Second layer of folded sheet peeking below (y=26..27)
    hline(img, 10, 20, 26, wh[4])
    put(img, 14, 26, wh[2])
    put(img, 18, 26, wh[2])
    put(img, 20, 26, wh[2])
    hline(img, 10, 20, 27, wh[3])
    put(img, 14, 27, wh[1])
    put(img, 18, 27, wh[1])
    # Bottom outline of hanging white sheet (with slight wavy hem)
    hline(img, 9, 21, 28, wh[0])
    put(img, 14, 27, wh[0])
    put(img, 14, 28, asp[1])  # slight wave notch in hem

    # --- Side Crank Rising Above the Frame (Right side x=25..31, rising up to y=1..14) ---
    # Axle hub projecting from right post at y=11..13, x=26..28
    rect(img, 26, 11, 28, 13, st[0])
    put(img, 27, 11, st[5])
    put(img, 27, 12, st[3])
    put(img, 28, 12, st[4])

    # Crank arm rising vertically/diagonally above the trestle top (y=2..12, x=28..29)
    # Frame top is at y=6; crank rises clearly up to y=1!
    for y in range(3, 13):
        put(img, 27, y, st[0])
        put(img, 28, y, st[5] if y < 8 else st[4])
        put(img, 29, y, st[3] if y < 8 else st[2])
        put(img, 30, y, st[0])
    put(img, 28, 2, st[0])
    put(img, 29, 2, st[0])

    # Top pale-wood crank handle grip projecting horizontally at top (y=1..4, x=24..30)
    # Extending left/outward at y=1..3 so the L/S-shaped side crank handle is super readable!
    rect(img, 24, 1, 29, 3, cd[0])
    hline(img, 25, 28, 1, cd[0])
    hline(img, 25, 28, 2, cr[6])  # Pale wood grip highlight
    put(img, 28, 2, cr[4])
    hline(img, 25, 28, 3, cd[3])
    hline(img, 25, 28, 4, cd[0])
    # Iron pin cap at end of wooden handle
    put(img, 29, 2, st[5])
    put(img, 30, 2, st[0])

    # Decorative top pressure screw / blue bridge cap detail in center of top crossbeam (x=13..17, y=4..7)
    # Keep small so side crank clearly rises highest above frame
    rect(img, 14, 5, 16, 6, st[0])
    put(img, 15, 5, st[5])
    put(img, 15, 6, st[3])

    return img


def draw_peacock_topiary():
    """32x32: Boxwood peacock grows from low oval soil bed, broad scalloped fan behind long curved neck, clipped breast projecting at front."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    fl = PAL["foliage"]
    ms = PAL["moss"]
    sl = PAL["soil"]
    st = PAL["stone"]
    asp = PAL["asphalt"]

    # --- 1) Contact Shadow & Low Oval Soil Bed (y=22..31, x=2..29) ---
    # Soft opaque contact shadow under the oval bed curb
    for x in range(4, 28):
        put(img, x, 30, asp[0])
    for x in range(8, 24):
        put(img, x, 31, asp[0])
    put(img, 3, 29, asp[0])
    put(img, 28, 29, asp[0])

    # Oval soil bed in 3/4 top-down view (center cx=15.5, cy=26.0, rx=13.0, ry=3.8)
    # Stone/terracotta or dark soil/earth border curb + rich textured soil top plane
    for y in range(22, 31):
        for x in range(2, 30):
            dx = (x - 15.5) / 13.2
            dy = (y - 26.0) / 3.8
            d = dx * dx + dy * dy
            if d <= 1.0:
                # Outer rim / low curb edge
                dx_in = (x - 15.5) / 11.6
                dy_in = (y - 25.7) / 2.7
                d_in = dx_in * dx_in + dy_in * dy_in
                if d > 0.80:
                    put(img, x, y, sl[0])
                elif d_in > 1.0:
                    # Low raised soil/border lip
                    if y < 26:
                        put(img, x, y, sl[4] if x < 16 else sl[3])
                    else:
                        put(img, x, y, sl[2] if x < 14 else sl[1])
                else:
                    # Rich oval soil surface (3/4 top plane)
                    if (x + y * 3) % 7 == 0:
                        c = sl[4]
                    elif (x * 5 + y) % 6 == 0:
                        c = sl[1]
                    else:
                        c = sl[3] if x < 17 else sl[2]
                    # Cast shadow from peacock body onto center-right of soil bed
                    if 10 <= x <= 23 and 24 <= y <= 28:
                        c = sl[1] if x < 20 else sl[0]
                    put(img, x, y, c)

    # Woody boxwood trunk/stems rooting into the soil bed (x=13..18, y=23..26)
    rect(img, 13, 23, 18, 26, sl[0])
    vline(img, 14, 23, 26, sl[3])
    vline(img, 15, 23, 26, sl[2])
    vline(img, 16, 23, 26, sl[1])
    vline(img, 17, 23, 26, sl[1])

    # --- 2) Broad Scalloped Boxwood Tail Fan (behind body & neck, x=2..29, y=2..22) ---
    # 7 distinct radial scalloped lobes forming a lush, unmistakable peacock fan!
    # Center of fan radiation: (16.0, 17.5)
    fan_cx, fan_cy = 16.0, 17.5
    lobe_angles = [
        math.radians(192),
        math.radians(164),
        math.radians(137),
        math.radians(112),
        math.radians(88),
        math.radians(63),
        math.radians(36),
        math.radians(10),
    ]
    lobe_centers = []
    for ang in lobe_angles:
        rx_l = 10.2
        ry_l = 11.2
        lx = fan_cx + math.cos(ang) * rx_l
        ly = fan_cy - math.sin(ang) * ry_l
        lobe_centers.append((lx, ly, ang))

    # Build mask for fan (union of central fan wedge/ellipse + scalloped outer spheres)
    fan_mask = set()
    for y in range(1, 24):
        for x in range(1, 31):
            # Core fan disc
            dx = (x - fan_cx) / 11.2
            dy = (y - (fan_cy - 2.0)) / 9.8
            in_core = (dx * dx + dy * dy <= 0.82) and (y <= 21)
            in_lobe = False
            for (lx, ly, _) in lobe_centers:
                ldx = (x - lx) / 3.7
                ldy = (y - ly) / 3.5
                if ldx * ldx + ldy * ldy <= 1.0:
                    in_lobe = True
                    break
            # Also connect lobes cleanly to fan hub
            for (lx, ly, _) in lobe_centers:
                for t in (0.35, 0.65):
                    mx = fan_cx + (lx - fan_cx) * t
                    my = fan_cy + (ly - fan_cy) * t
                    if ((x - mx) / 3.6) ** 2 + ((y - my) / 3.4) ** 2 <= 1.0:
                        in_lobe = True
                        break
                if in_lobe:
                    break
            if (in_core or in_lobe) and y <= 22:
                fan_mask.add((x, y))

    # Render fan with 3/4 top-down volume: top scalloped thickness lit bright, radial rib valleys between lobes, right/bottom darker
    for (x, y) in fan_mask:
        # Check boundary for foliage[0] outline
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in fan_mask:
                is_edge = True
                break
        if is_edge:
            put(img, x, y, fl[0])
            continue

        # Determine nearest lobe center for 3D scalloped puff shading
        best_d = 999.0
        second_d = 999.0
        best_l = (fan_cx, fan_cy)
        for (lx, ly, _) in lobe_centers:
            d = math.hypot(x - lx, y - ly)
            if d < best_d:
                second_d = best_d
                best_d = d
                best_l = (lx, ly)
            elif d < second_d:
                second_d = d

        # Top-down light (from top-left): check if top rim of fan (y-1 or y-2 outside mask)
        top_dist = 0
        for ty in range(1, 4):
            if (x, y - ty) not in fan_mask:
                top_dist = ty
                break

        # Radial crease between scalloped segments
        is_crease = (abs(second_d - best_d) < 0.75) and (math.hypot(x - fan_cx, y - fan_cy) > 5.5)

        # Base shade from global top-left light + 3/4 top plane
        light_val = (16.0 - x) * 0.12 + (14.0 - y) * 0.22
        if top_dist in (1, 2) and x < 25:
            # 3/4 top plane of scalloped fan rim
            shade = 5 if x < 19 else 4
            if top_dist == 1 and x < 16 and (x + y) % 2 == 0:
                shade = 6
        elif is_crease:
            shade = 2 if x < 18 else 1
        else:
            if light_val > 2.2:
                shade = 5
            elif light_val > 0.6:
                shade = 4
            elif light_val > -1.0:
                shade = 3
            else:
                shade = 2

        # Add crisp boxwood leaf cluster texture
        if (x * 3 + y * 5) % 11 == 0 and shade < 6 and y < 18:
            shade += 1
        elif (x * 7 + y * 2) % 9 == 0 and shade > 1:
            shade -= 1

        # Deepen behind where body & neck sit to create clear foreground separation!
        if 9 <= x <= 21 and 11 <= y <= 22:
            shade = max(1, min(shade, 2))
        if 11 <= x <= 19 and 13 <= y <= 22:
            shade = 1

        put(img, x, y, fl[shade])

    # Ornamental clipped boxwood "eye" medallions on the fan lobes (lighter moss/foliage spots)
    eye_spots = [(6, 13), (8, 8), (12, 5), (17, 5), (22, 7), (25, 12)]
    for ex, ey in eye_spots:
        if (ex, ey) in fan_mask:
            put(img, ex, ey, ms[4] if ex < 20 else ms[3])
            put(img, ex - 1, ey, fl[5] if ex < 20 else fl[4])
            put(img, ex, ey + 1, fl[2])

    # --- 3) Clipped Boxwood Body & Projecting Front Breast (x=8..21, y=15..25) ---
    # Projecting forward toward bottom-left/front in 3/4 view so the clipped breast clearly juts out!
    # Breast center around (13.5, 20.0), sweeping back into tail base at (17.5, 18.5)
    body_mask = set()
    for y in range(14, 26):
        for x in range(7, 23):
            # Main clipped ovoid body
            dx1 = (x - 14.5) / 5.8
            dy1 = (y - 19.8) / 4.2
            # Projecting clipped front breast (juts forward-left / front-center at x=9..16, y=17..24)
            dx2 = (x - 12.0) / 4.3
            dy2 = (y - 20.5) / 3.7
            if dx1 * dx1 + dy1 * dy1 <= 1.0 or dx2 * dx2 + dy2 * dy2 <= 1.0:
                body_mask.add((x, y))

    for (x, y) in body_mask:
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in body_mask:
                is_edge = True
                break
        if is_edge:
            # Dark foliage outline separates projecting breast cleanly from the fan behind it!
            put(img, x, y, fl[0])
            continue

        # 3/4 top-down volume on the clipped back & projecting rounded breast
        # Top plane of body/breast: y=16..19, front face: y=20..23
        if y <= 18:
            c = fl[6] if x <= 14 else (fl[5] if x <= 17 else fl[4])
        elif y <= 20:
            if x <= 12:
                c = fl[6]  # Bright highlight on projecting front-left breast!
            elif x <= 16:
                c = fl[5]
            else:
                c = fl[3]
        elif y <= 22:
            c = fl[4] if x <= 13 else (fl[3] if x <= 17 else fl[2])
        else:
            c = fl[2] if x <= 15 else fl[1]

        # Leaf texture dither on breast & clipped wing ridge
        if (x + y) % 4 == 0 and y < 21 and x < 16 and c == fl[5]:
            c = fl[6]
        if x in (15, 16, 17) and y == 20:
            c = fl[3]  # subtle clipped wing line on side of body
        if x in (14, 15, 16) and y == 19:
            c = fl[5]

        put(img, x, y, c)

    # --- 4) Long Curved Boxwood Neck, Head, Beak & Topknot Crest ---
    # Rises gracefully from top of breast (x=12..14, y=17) curving back then arching forward-left at head (x=10..14, y=6..10)
    neck_spine = [
        (13.0, 17.0, 2.2),
        (13.4, 15.5, 1.9),
        (13.8, 14.0, 1.7),
        (13.8, 12.5, 1.6),
        (13.4, 11.0, 1.6),
        (12.8, 9.5, 1.7),
        (12.2, 8.2, 2.1),  # Head sphere
    ]
    neck_mask = set()
    for y in range(4, 19):
        for x in range(7, 18):
            for (sx, sy, r) in neck_spine:
                if (x - sx) ** 2 + (y - sy) ** 2 <= r * r:
                    neck_mask.add((x, y))
                    break

    # Clipped Boxwood Beak pointing left-forward from head (x=8..10, y=8..9)
    neck_mask.update([(9, 8), (10, 8), (8, 9), (9, 9), (10, 9)])
    # Peacock Topknot Crest rising from crown of head (x=13..15, y=4..6)
    crest_pts = [(13, 5), (14, 4), (14, 5), (15, 4), (15, 5), (13, 6)]

    # Draw neck & head with dark outline against background fan (except smooth blend into breast at y>=17)
    for (x, y) in neck_mask:
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in neck_mask:
                if ny >= 17 and (nx, ny) in body_mask:
                    continue  # Seamless join into clipped breast
                is_edge = True
                break
        if is_edge:
            put(img, x, y, fl[0])
        else:
            # Bright top-left highlight along curved neck & head crown so it pops forward from the dark fan shadow!
            if y <= 8:
                put(img, x, y, fl[6] if x <= 12 else fl[5])
            elif x <= 12:
                put(img, x, y, fl[6])
            elif x == 13:
                put(img, x, y, fl[5])
            else:
                put(img, x, y, fl[3])

    # Refine beak highlight so beak silhouette is super crisp
    put(img, 8, 8, fl[0])
    put(img, 9, 8, ms[5])   # Bright clipped beak tip
    put(img, 10, 8, fl[6])
    put(img, 8, 9, fl[0])
    put(img, 9, 9, fl[0])
    # Subtle dark foliage eye indent on head
    put(img, 11, 8, fl[1])
    put(img, 12, 7, fl[6])
    put(img, 11, 7, fl[6])

    # Topknot boxwood crest tufts on head
    for cx, cy in [(13, 4), (14, 3), (15, 3), (16, 4), (16, 5), (15, 6)]:
        put(img, cx, cy, fl[0])
    put(img, 14, 4, ms[5])
    put(img, 15, 4, fl[6])
    put(img, 13, 5, fl[5])
    put(img, 14, 5, fl[5])
    put(img, 15, 5, fl[4])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    random.seed(42)

    sprites = {
        "fa-tourney-cup": (draw_tourney_cup(), (16, 32)),
        "fa-linen-mangle": (draw_linen_mangle(), (32, 32)),
        "fa-peacock-topiary": (draw_peacock_topiary(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA" or img.size != expected_size:
            raise ValueError(f"{sprite_id}: expected RGBA {expected_size}, got {img.mode} {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()