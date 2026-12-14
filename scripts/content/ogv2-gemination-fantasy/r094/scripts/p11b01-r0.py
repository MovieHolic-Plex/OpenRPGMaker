import os
import sys
from PIL import Image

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
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img, y, x0, x1, color):
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def vspan(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        put(img, x, y, color)


def validate_sprite(img, expected_size=(32, 48)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_bottle_gourd_lute_case():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    yel = PAL["yellow"]
    org = PAL["orange"]
    flw = PAL["floorwood"]
    blu = PAL["blue"]
    nav = PAL["navy"]
    wod = PAL["wood"]
    ced = PAL["cedar"]
    dkw = PAL["darkwood"]
    crm = PAL["cream"]
    wht = PAL["white"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # Soft opaque contact shadow underneath both halves
    hspan(img, 38, 3, 11, asp[0])
    hspan(img, 39, 4, 11, ink[0])
    hspan(img, 44, 12, 28, asp[0])
    hspan(img, 45, 13, 27, ink[0])
    hspan(img, 46, 16, 24, ink[0])

    # ------------------------------------------------------------
    # 1. Open Left Lid Half of the Split Bottle Gourd (angled upright)
    # ------------------------------------------------------------
    # Split gourd stem at top of left lid
    hspan(img, 3, 7, 9, flw[0])
    put(img, 7, 4, flw[0])
    put(img, 8, 4, yel[3])
    put(img, 9, 4, flw[0])
    put(img, 7, 5, flw[0])
    put(img, 8, 5, yel[2])
    put(img, 9, 5, flw[0])

    # Left lid top plane spans: (y: (x_left, x_right))
    # Distinct bottle-gourd figure-8 silhouette: upper bulb -> pinched waist -> wide lower belly
    left_spans = {
        6: (6, 11),
        7: (4, 12),
        8: (3, 12),
        9: (3, 12),
        10: (3, 12),
        11: (3, 12),
        12: (3, 12),
        13: (3, 12),
        14: (4, 12),
        15: (5, 13),
        16: (6, 13),
        17: (6, 13),
        18: (5, 13),
        19: (4, 12),
        20: (2, 11),
        21: (1, 10),
        22: (1, 10),
        23: (1, 10),
        24: (1, 10),
        25: (1, 10),
        26: (1, 10),
        27: (1, 10),
        28: (1, 10),
        29: (1, 10),
        30: (1, 10),
        31: (2, 10),
        32: (2, 11),
        33: (3, 11),
        34: (5, 11),
    }

    # 3/4 exterior bottom/side rind thickness under left lid (y = 33..38)
    left_bottom_wall = {
        33: (2, 10),
        34: (2, 10),
        35: (3, 10),
        36: (3, 10),
        37: (4, 9),
        38: (6, 9),
    }
    for y, (x0, x1) in left_bottom_wall.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 38 or (y == 37 and x in (4, 5)):
                put(img, x, y, flw[0])
            elif x <= x0 + 2:
                put(img, x, y, yel[2])
            elif y >= 36:
                put(img, x, y, org[1])
            else:
                put(img, x, y, org[2])

    # Left lid cut plane and blue felt lining
    for y, (x0, x1) in left_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 6 or y == 34:
                put(img, x, y, flw[0])
            elif (
                x == x0 + 1
                or (y == 7 and x <= 11)
                or (y == 33)
                or (x == x1 - 1 and y in (6, 7, 14, 15, 18, 19, 32, 33))
            ):
                # Lit ochre gourd rind / cut rim
                if x == x0 + 1 and y < 28:
                    put(img, x, y, yel[4])
                else:
                    put(img, x, y, yel[3])
            elif x == x0 + 2 and x1 - x0 >= 7 and y not in (16, 17):
                # Inner edge of cut ochre wall on wide bulbs
                put(img, x, y, yel[3] if y < 26 else yel[2])
            else:
                # Contoured blue/indigo felt interior bowl (smooth bands, no dots)
                depth = x - (x0 + 2)
                if y in (8, 20, 21) or depth <= 0:
                    put(img, x, y, blu[1])
                elif depth == 1:
                    put(img, x, y, blu[2])
                elif depth <= 3 and y not in (13, 16, 17, 31, 32):
                    put(img, x, y, blu[3])
                else:
                    put(img, x, y, blu[2] if y < 29 else nav[2])

    # ------------------------------------------------------------
    # 2. Right Cradle Half of the Split Bottle Gourd (3/4 top-down)
    # ------------------------------------------------------------
    # Split gourd stem at top of right cradle
    hspan(img, 4, 19, 21, flw[0])
    put(img, 19, 5, flw[0])
    put(img, 20, 5, yel[4])
    put(img, 21, 5, flw[0])
    put(img, 18, 6, flw[0])
    put(img, 19, 6, yel[4])
    put(img, 20, 6, yel[3])
    put(img, 21, 6, flw[0])

    # 3/4 curved front/bottom exterior ochre gourd wall (y = 38..44)
    right_front_wall = {
        38: (11, 29),
        39: (11, 29),
        40: (11, 29),
        41: (12, 28),
        42: (13, 27),
        43: (14, 26),
        44: (16, 24),
    }
    for y, (x0, x1) in right_front_wall.items():
        for x in range(x0, x1 + 1):
            is_edge = (
                x == x0
                or x == x1
                or y == 44
                or (y == 43 and x in (14, 15, 25, 26))
                or (y == 42 and x in (13, 27))
                or (y == 41 and x in (12, 28))
            )
            if is_edge:
                put(img, x, y, flw[0])
            else:
                # Top-left lit ochre rind curving down into warm amber/brown shadow
                dx = x - 20
                if y <= 40 and dx <= -3:
                    put(img, x, y, yel[4])
                elif y <= 41 and dx <= 1:
                    put(img, x, y, yel[3])
                elif y <= 42 and dx <= 4:
                    put(img, x, y, org[3] if y <= 40 else yel[2])
                elif y == 43 or dx >= 6:
                    put(img, x, y, flw[1])
                else:
                    put(img, x, y, org[2])

    # Right cradle open top plane spans (upper bulb -> pinched waist -> wide lower belly)
    right_spans = {
        7: (16, 24),
        8: (14, 26),
        9: (13, 27),
        10: (12, 28),
        11: (12, 28),
        12: (12, 28),
        13: (12, 28),
        14: (12, 28),
        15: (13, 27),
        16: (14, 26),
        17: (14, 26),
        18: (14, 26),
        19: (14, 26),
        20: (13, 27),
        21: (12, 28),
        22: (11, 29),
        23: (10, 30),
        24: (10, 30),
        25: (10, 30),
        26: (10, 30),
        27: (10, 30),
        28: (10, 30),
        29: (10, 30),
        30: (10, 30),
        31: (10, 30),
        32: (10, 30),
        33: (10, 30),
        34: (10, 30),
        35: (11, 29),
        36: (11, 29),
        37: (12, 28),
        38: (13, 27),
        39: (15, 25),
    }

    for y, (x0, x1) in right_spans.items():
        for x in range(x0, x1 + 1):
            # Outer outline of gourd cradle
            if (
                x == x0
                or x == x1
                or y == 7
                or (y == 8 and x in (14, 15, 25, 26))
                or (y == 39 and x in (15, 25))
            ):
                put(img, x, y, flw[0])
            # Cut ochre rim of the split bottle gourd
            elif (
                x == x0 + 1
                or x == x1 - 1
                or y == 8
                or y == 39
                or (y == 9 and x in (14, 26))
                or (y == 38 and x in (14, 15, 25, 26))
            ):
                if x <= 20 and y <= 36:
                    put(img, x, y, yel[4] if (x == x0 + 1 and y < 30) else yel[3])
                else:
                    put(img, x, y, yel[3] if y < 35 else yel[2])
            # Blue felt lining filling the interior cavity
            else:
                if x == x0 + 2 or y in (9, 10, 21, 22):
                    put(img, x, y, blu[1])
                elif x == x1 - 2 or y >= 37:
                    put(img, x, y, blu[3] if x > 20 else blu[2])
                else:
                    put(img, x, y, blu[2])

    # ------------------------------------------------------------
    # 3. Small Lute Lying Inside the Blue-Lined Gourd Case
    #    (Plain round sound hole, 4 strings, solid bar bridge, NO dots)
    # ------------------------------------------------------------
    # Headstock / pegbox (clean solid trapezoid, zero peg dots)
    hspan(img, 9, 18, 22, wod[0])
    put(img, 17, 10, wod[0])
    hspan(img, 10, 18, 20, wod[3])
    hspan(img, 10, 21, 22, wod[2])
    put(img, 23, 10, wod[0])

    # Bone nut bar across top of neck (y = 11)
    put(img, 16, 11, wod[0])
    hspan(img, 11, 17, 23, crm[4])
    put(img, 24, 11, wod[0])

    # Short neck & dark fretboard rising into upper gourd chamber (y = 12..22)
    for y in range(12, 23):
        put(img, 16, y, wod[1])
        hspan(img, y, 17, 23, dkw[1])
        put(img, 24, y, wod[0])

    # Pear-shaped lute body resting in lower gourd chamber (y = 23..37)
    lute_body_spans = {
        23: (15, 25),
        24: (15, 25),
        25: (14, 26),
        26: (14, 26),
        27: (14, 26),
        28: (14, 26),
        29: (14, 26),
        30: (14, 26),
        31: (14, 26),
        32: (14, 26),
        33: (14, 26),
        34: (14, 26),
        35: (15, 25),
        36: (15, 25),
        37: (17, 23),
    }

    for y, (x0, x1) in lute_body_spans.items():
        for x in range(x0, x1 + 1):
            if (
                x == x0
                or x == x1
                or y == 37
                or (y == 36 and x in (15, 16, 24, 25))
                or (y == 23 and x in (15, 25))
            ):
                put(img, x, y, ced[0] if x <= 20 else wod[0])
            else:
                # Smooth top-left lit warm cedar soundboard (no speckles, no dots)
                if x <= 18 and y <= 29:
                    put(img, x, y, ced[5])
                elif x <= 21 and y <= 33:
                    put(img, x, y, ced[4])
                else:
                    put(img, x, y, ced[3])

    # Plain round sound hole (centered at x=20, y=28; clean smooth dark circle, no rosette dots)
    hole_spans = {
        25: (18, 22),
        26: (17, 23),
        27: (16, 24),
        28: (16, 24),
        29: (16, 24),
        30: (17, 23),
        31: (18, 22),
    }
    for y, (x0, x1) in hole_spans.items():
        hspan(img, y, x0, x1, dkw[0])

    # Clean straight rectangular wooden bridge (y = 34..35; zero bridge pins/dots)
    hspan(img, 34, 16, 24, wod[2])
    hspan(img, 35, 17, 23, wod[1])

    # Four distinct parallel strings running from nut (y=12) across soundhole to bridge (y=34)
    for sx in (17, 19, 21, 23):
        for y in range(12, 35):
            if y <= 24:
                put(img, sx, y, crm[6])
            elif y <= 31:
                put(img, sx, y, wht[6])
            else:
                put(img, sx, y, wht[6] if sx <= 19 else crm[6])

    return img


def draw_date_palm_sugar_paddle():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    dkw = PAL["darkwood"]
    wod = PAL["wood"]
    ced = PAL["cedar"]
    stl = PAL["steel"]
    yel = PAL["yellow"]
    org = PAL["orange"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # ------------------------------------------------------------
    # 1. Soft Opaque Contact Shadow Under Freestanding Base & Paddle
    # ------------------------------------------------------------
    hspan(img, 44, 11, 23, asp[0])
    hspan(img, 45, 2, 29, ink[0])
    hspan(img, 46, 6, 27, ink[0])

    # ------------------------------------------------------------
    # 2. Broad Freestanding Wooden Base (3/4 top-down platform + feet)
    # ------------------------------------------------------------
    # Top horizontal plane of base (y = 33..39, clearly visible 7px top plane)
    hspan(img, 33, 7, 27, dkw[0])
    put(img, 6, 34, dkw[0])
    hspan(img, 34, 7, 18, wod[5])
    hspan(img, 34, 19, 27, wod[4])
    put(img, 28, 34, dkw[0])

    for y in range(35, 39):
        put(img, 5, y, dkw[0])
        for x in range(6, 29):
            if y == 36:
                put(img, x, y, wod[2])
            elif x <= 14 and y in (35, 37):
                put(img, x, y, wod[4])
            else:
                put(img, x, y, wod[3])
        put(img, 29, y, dkw[0])

    # Front top bevel lip separating top plane from front vertical face (y = 39)
    put(img, 5, 39, dkw[0])
    hspan(img, 39, 6, 17, wod[4])
    hspan(img, 39, 18, 28, wod[3])
    put(img, 29, 39, dkw[0])

    # Shaded front vertical thickness face of base (y = 40..43)
    for y in range(40, 43):
        put(img, 5, y, dkw[0])
        for x in range(6, 29):
            if y == 40 and x <= 16:
                put(img, x, y, dkw[4])
            elif x <= 17:
                put(img, x, y, dkw[3])
            else:
                put(img, x, y, dkw[2])
        put(img, 29, y, dkw[0])

    # Bottom outline of plank + two sturdy corner support feet (y = 43..44)
    hspan(img, 43, 5, 29, dkw[0])
    # Left block foot
    hspan(img, 43, 7, 10, dkw[2])
    hspan(img, 44, 6, 11, dkw[0])
    # Right block foot
    hspan(img, 43, 24, 27, dkw[1])
    hspan(img, 44, 23, 28, dkw[0])

    # ------------------------------------------------------------
    # 3. Upright Square Wooden Post Stand (x = 10..16, y = 3..36)
    # ------------------------------------------------------------
    # 3/4 visible square top cap of the timber post (y = 3..6)
    hspan(img, 3, 11, 15, dkw[0])
    put(img, 10, 4, dkw[0])
    put(img, 11, 4, wod[6])
    hspan(img, 4, 12, 13, wod[5])
    hspan(img, 4, 14, 15, wod[4])
    put(img, 16, 4, dkw[0])

    put(img, 10, 5, dkw[0])
    hspan(img, 5, 11, 12, wod[5])
    hspan(img, 5, 13, 15, wod[4])
    put(img, 16, 5, dkw[0])

    put(img, 10, 6, dkw[0])
    hspan(img, 6, 11, 14, wod[4])
    put(img, 15, 6, wod[3])
    put(img, 16, 6, dkw[0])

    # Vertical post shaft (lit front-left face x=11..13, shaded right side face x=14..15)
    for y in range(7, 36):
        put(img, 10, y, dkw[0])
        put(img, 11, y, wod[4] if y % 7 != 0 else wod[3])
        put(img, 12, y, wod[3])
        put(img, 13, y, dkw[4] if y % 5 == 0 else wod[3])
        put(img, 14, y, dkw[3])
        put(img, 15, y, dkw[2])
        put(img, 16, y, dkw[0])

    # Base mortise collar anchoring post onto the platform (y = 34..37)
    put(img, 9, 34, dkw[0])
    put(img, 9, 35, dkw[0])
    put(img, 10, 35, wod[3])
    put(img, 16, 35, dkw[2])
    put(img, 17, 35, dkw[0])
    put(img, 9, 36, dkw[0])
    hspan(img, 36, 10, 13, dkw[4])
    hspan(img, 36, 14, 16, dkw[2])
    put(img, 17, 36, dkw[0])
    hspan(img, 37, 10, 16, dkw[0])
    # Post cast shadow on base top
    hspan(img, 35, 18, 19, dkw[2])
    hspan(img, 36, 18, 19, dkw[1])
    hspan(img, 37, 17, 19, dkw[1])

    # ------------------------------------------------------------
    # 4. Iron Collar & Back Shank of Hook Near Top of Post
    # ------------------------------------------------------------
    hspan(img, 9, 9, 17, stl[0])
    put(img, 9, 10, stl[0])
    hspan(img, 10, 10, 13, stl[5])
    hspan(img, 10, 14, 16, stl[3])
    put(img, 17, 10, stl[0])

    put(img, 9, 11, stl[0])
    hspan(img, 11, 10, 11, stl[3])
    put(img, 12, 11, stl[6])
    hspan(img, 11, 13, 14, stl[2])
    hspan(img, 11, 15, 16, stl[1])
    put(img, 17, 11, stl[0])
    hspan(img, 12, 9, 17, stl[0])

    # Iron hook horizontal arm leaving post toward the candy saddle
    hspan(img, 10, 17, 19, stl[0])
    hspan(img, 11, 16, 19, stl[4])
    hspan(img, 12, 16, 19, stl[2])
    hspan(img, 13, 17, 19, stl[0])

    # ------------------------------------------------------------
    # 5. Thick Rope of Golden Pulled Date Candy Looped Over the Hook
    #    (Two heavy twisted golden strands with open gap, touching base)
    # ------------------------------------------------------------
    def candy_fill_color(x, y, x_left, x_right):
        # Pulled taffy diagonal twist sheen + cylindrical 3D volume
        rel = x - x_left
        width = max(1, x_right - x_left)
        twist = (x + y) % 5
        if rel <= 1:
            if twist in (0, 1):
                return yel[5]
            return yel[4]
        elif rel < width - 1:
            if twist == 0:
                return yel[4]
            elif twist in (1, 2):
                return yel[3]
            return yel[2]
        else:
            return org[3] if twist <= 1 else org[2]

    # Top golden fold arching OVER the iron hook saddle (y = 8..14, x = 17..26)
    arch_spans = {
        8: (19, 23),
        9: (18, 25),
        10: (17, 26),
        11: (17, 26),
        12: (17, 27),
        13: (16, 27),
        14: (16, 27),
    }
    for y, (x0, x1) in arch_spans.items():
        for x in range(x0, x1 + 1):
            if y == 8 or x == x0 or x == x1 or (y == 9 and x in (18, 25)):
                put(img, x, y, yel[0])
            elif y == 9:
                put(img, x, y, yel[5] if x <= 21 else yel[4])
            elif y == 10 and 18 <= x <= 22:
                put(img, x, y, yel[5] if x <= 20 else yel[4])
            else:
                put(img, x, y, candy_fill_color(x, y, x0 + 1, x1 - 1))

    # Left thick hanging strand (y = 15..38) -> touches broad wooden foot at y = 36..38
    left_candy_spans = {}
    for y in range(15, 35):
        left_candy_spans[y] = (16, 20)
    left_candy_spans[35] = (15, 20)
    left_candy_spans[36] = (15, 20)
    left_candy_spans[37] = (15, 20)
    left_candy_spans[38] = (16, 19)

    for y, (x0, x1) in left_candy_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0:
                put(img, x, y, yel[0])
            elif x == x1 or y == 38 or (y == 37 and x in (15, 20)):
                put(img, x, y, org[0] if y >= 36 else yel[0])
            elif y == 36 and x in (16, 17):
                put(img, x, y, yel[4])
            elif y == 37:
                put(img, x, y, org[2] if x >= 18 else yel[2])
            else:
                put(img, x, y, candy_fill_color(x, y, x0 + 1, x1 - 1))

    # Right thick hanging strand (y = 15..39) -> open 2px gap at x=21..22!
    right_candy_spans = {}
    for y in range(15, 26):
        right_candy_spans[y] = (23, 27)
    for y in range(26, 36):
        right_candy_spans[y] = (23, 28)
    right_candy_spans[36] = (23, 28)
    right_candy_spans[37] = (23, 28)
    right_candy_spans[38] = (23, 28)
    right_candy_spans[39] = (24, 27)

    for y, (x0, x1) in right_candy_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0:
                put(img, x, y, yel[0])
            elif x == x1 or y == 39 or (y == 38 and x in (23, 28)):
                put(img, x, y, org[0] if y >= 36 else yel[0])
            elif y == 37 and x in (24, 25):
                put(img, x, y, yel[4])
            elif y == 38:
                put(img, x, y, org[2] if x >= 26 else yel[2])
            else:
                put(img, x, y, candy_fill_color(x, y, x0 + 1, x1 - 1))

    # Subtle contact shadow where the two thick candy ends rest on the wooden foot
    put(img, 20, 38, dkw[1])
    hspan(img, 39, 16, 20, dkw[2])
    put(img, 23, 39, dkw[1])

    # ------------------------------------------------------------
    # 6. Foreground Upturned Blunt Iron J-Hook Tip (in front of candy fold)
    # ------------------------------------------------------------
    # Bottom bend of iron hook visible at top of the open candy loop keyhole (x=21..23, y=13..15)
    hspan(img, 13, 21, 22, stl[2])
    put(img, 20, 14, stl[0])
    put(img, 21, 14, stl[3])
    put(img, 22, 14, stl[2])
    hspan(img, 15, 21, 23, stl[0])

    # Upturned blunt iron hook tip curving up in front (x = 22..25, y = 8..14)
    hspan(img, 8, 23, 24, stl[0])
    put(img, 22, 9, stl[0])
    put(img, 23, 9, stl[6])
    put(img, 24, 9, stl[4])
    put(img, 25, 9, stl[0])

    for y in range(10, 14):
        put(img, 22, y, stl[0])
        put(img, 23, y, stl[5] if y <= 11 else stl[4])
        put(img, 24, y, stl[3] if y <= 12 else stl[2])
        put(img, 25, y, stl[0])

    put(img, 23, 14, stl[3])
    put(img, 24, 14, stl[0])

    # ------------------------------------------------------------
    # 7. Pale Cedar Wooden Paddle Leaning Against Left Side of Base
    # ------------------------------------------------------------
    # Rounded handle pommel/grip at top (y = 19..21, clearly isolated in open space)
    hspan(img, 19, 6, 8, ced[0])
    put(img, 5, 20, ced[0])
    put(img, 6, 20, ced[6])
    put(img, 7, 20, ced[5])
    put(img, 8, 20, ced[3])
    put(img, 9, 20, ced[0])

    put(img, 5, 21, ced[0])
    put(img, 6, 21, ced[5])
    put(img, 7, 21, ced[4])
    put(img, 8, 21, ced[2])
    put(img, 9, 21, ced[0])

    # Slender straight wooden handle shaft (y = 22..29, separated from post x=10)
    for y in range(22, 26):
        put(img, 5, y, ced[0])
        put(img, 6, y, ced[5])
        put(img, 7, y, ced[3])
        put(img, 8, y, ced[0])

    for y in range(26, 30):
        put(img, 4, y, ced[0])
        put(img, 5, y, ced[5])
        put(img, 6, y, ced[3])
        put(img, 7, y, ced[0])

    # Tapered paddle shoulders flaring into broad blade (y = 30..32)
    put(img, 3, 30, ced[0])
    put(img, 4, 30, ced[5])
    put(img, 5, 30, ced[4])
    put(img, 6, 30, ced[3])
    put(img, 7, 30, ced[0])

    put(img, 2, 31, ced[0])
    put(img, 3, 31, ced[6])
    hspan(img, 31, 4, 5, ced[5])
    put(img, 6, 31, ced[3])
    put(img, 7, 31, ced[2])
    put(img, 8, 31, ced[0])

    put(img, 1, 32, ced[0])
    put(img, 2, 32, ced[6])
    hspan(img, 32, 3, 5, ced[5])
    put(img, 6, 32, ced[4])
    put(img, 7, 32, ced[2])
    put(img, 8, 32, ced[0])

    # Broad flat paddle blade leaning against front-left of base (y = 33..44, x = 1..8)
    for y in range(33, 42):
        put(img, 1, y, ced[0])
        put(img, 2, y, ced[6] if y <= 37 else ced[5])
        put(img, 3, y, ced[5])
        put(img, 4, y, ced[5] if y <= 36 else ced[4])
        put(img, 5, y, ced[4])
        put(img, 6, y, ced[3])
        put(img, 7, y, ced[2])
        put(img, 8, y, ced[0])
        # Cast shadow of leaning paddle onto the dark walnut base
        if 34 <= y <= 42:
            put(img, 9, y, dkw[1])

    # Chisel-beveled bottom stirring tip of the wooden paddle (y = 42..44)
    put(img, 1, 42, ced[0])
    hspan(img, 42, 2, 4, ced[4])
    hspan(img, 42, 5, 6, ced[3])
    put(img, 7, 42, ced[2])
    put(img, 8, 42, ced[0])

    put(img, 1, 43, ced[0])
    hspan(img, 43, 2, 5, ced[3])
    put(img, 6, 43, ced[2])
    put(img, 7, 43, ced[0])

    hspan(img, 44, 2, 6, ced[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-oasis-bottle-gourd-lute-case": draw_bottle_gourd_lute_case(),
        "fa-date-palm-sugar-paddle": draw_date_palm_sugar_paddle(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, expected_size=(32, 48))
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()