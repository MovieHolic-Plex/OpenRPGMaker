import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

random.seed(42)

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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGBS = {(c[0], c[1], c[2]) for ramp in RAMPS.values() for c in ramp}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)
    else:
        raise ValueError(f"Pixel ({x}, {y}) out of bounds for {img.size}")


def hline(img, x1, x2, y, color):
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect_fill(img, x1, y1, x2, y2, color):
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            px(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGBS:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_skating_aid():
    """fa-ice-rink-skating-aid: 32x32 px.
    Waist-high red wooden push frame on two long silver runners,
    thick U-shaped handrail surrounding open space for a skater.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    red = RAMPS["red"]
    steel = RAMPS["steel"]
    pav = RAMPS["pavement"]

    # 1. Soft opaque contact shadows under the two long runners
    hline(img, 3, 27, 20, pav[1])
    hline(img, 5, 25, 20, pav[0])
    hline(img, 3, 28, 29, pav[1])
    hline(img, 5, 26, 29, pav[0])

    # 2. Back long silver runner (x=2..29, y=14..19)
    hline(img, 3, 26, 16, steel[0])
    hline(img, 3, 26, 17, steel[5])
    hline(img, 9, 17, 17, steel[6])
    hline(img, 3, 26, 18, steel[3])
    hline(img, 3, 26, 19, steel[0])
    px(img, 2, 17, steel[0])
    px(img, 2, 18, steel[0])
    # Upturned curved front tip on the right
    px(img, 27, 15, steel[0])
    px(img, 27, 16, steel[5])
    px(img, 27, 17, steel[3])
    px(img, 27, 18, steel[0])
    px(img, 28, 14, steel[0])
    px(img, 28, 15, steel[5])
    px(img, 28, 16, steel[3])
    px(img, 28, 17, steel[0])
    vline(img, 29, 14, 16, steel[0])

    # Back steel mounting brackets
    for bx in (6, 18):
        hline(img, bx, bx + 4, 15, steel[0])
        hline(img, bx + 1, bx + 3, 16, steel[4])
        px(img, bx, 16, steel[0])
        px(img, bx + 4, 16, steel[0])
        px(img, bx + 2, 16, steel[6])

    # 3. Back vertical red wooden legs (shaded slightly darker in background plane)
    for lx in (6, 18):
        vline(img, lx, 8, 14, red[0])
        vline(img, lx + 1, 8, 14, red[3])
        vline(img, lx + 2, 8, 14, red[2])
        vline(img, lx + 3, 8, 14, red[1])
        vline(img, lx + 4, 8, 14, red[0])

    # Closed front-end structural cross-brace (right side only, leaving left/center open for skater)
    for step, yy in enumerate(range(15, 22)):
        xx = 22 + (1 if step in (2, 3, 4) else 0)
        px(img, xx, yy, red[0])
        px(img, xx + 1, yy, red[3] if yy < 18 else red[2])
        px(img, xx + 2, yy, red[1])
        px(img, xx + 3, yy, red[0])

    # 4. Front vertical red wooden legs (descending to front runner)
    for lx in (6, 18):
        vline(img, lx, 17, 23, red[0])
        vline(img, lx + 1, 17, 23, red[4])
        vline(img, lx + 2, 17, 23, red[3])
        vline(img, lx + 3, 17, 23, red[2])
        vline(img, lx + 4, 17, 23, red[0])
        # Subtle woodgrain highlight on front legs
        px(img, lx + 1, 19, red[5])
        px(img, lx + 1, 20, red[5])

    # Small wooden corner gussets under front handrail (keeps center x=12..16 completely open)
    px(img, 11, 17, red[2])
    px(img, 11, 18, red[0])
    px(img, 17, 17, red[2])
    px(img, 17, 18, red[0])

    # 5. Front long silver runner (x=2..29, y=22..28)
    hline(img, 3, 26, 25, steel[0])
    hline(img, 3, 26, 26, steel[5])
    hline(img, 6, 23, 26, steel[6])
    hline(img, 3, 26, 27, steel[4])
    hline(img, 20, 26, 27, steel[3])
    hline(img, 3, 26, 28, steel[0])
    px(img, 2, 26, steel[0])
    px(img, 2, 27, steel[0])
    # Upturned curved front skate tip on the right
    px(img, 27, 24, steel[0])
    px(img, 27, 25, steel[6])
    px(img, 27, 26, steel[4])
    px(img, 27, 27, steel[0])
    px(img, 28, 23, steel[0])
    px(img, 28, 24, steel[6])
    px(img, 28, 25, steel[4])
    px(img, 28, 26, steel[0])
    vline(img, 29, 23, 25, steel[0])

    # Front steel mounting brackets
    for bx in (6, 18):
        hline(img, bx, bx + 4, 24, steel[0])
        hline(img, bx + 1, bx + 3, 25, steel[4])
        px(img, bx, 25, steel[0])
        px(img, bx + 4, 25, steel[0])
        px(img, bx + 2, 25, steel[6])

    # 6. Thick U-shaped red wooden handrail (y=3..16, open on left for skater, curved arch on right)
    # Back arm of U (y=3..8)
    hline(img, 3, 23, 3, red[0])
    px(img, 2, 4, red[0])
    hline(img, 3, 19, 4, red[5])
    hline(img, 20, 23, 4, red[4])
    hline(img, 24, 25, 4, red[0])

    px(img, 2, 5, red[0])
    hline(img, 3, 23, 5, red[4])
    hline(img, 8, 10, 5, red[5])
    hline(img, 16, 18, 5, red[5])
    hline(img, 24, 25, 5, red[3])
    px(img, 26, 5, red[0])

    px(img, 2, 6, red[0])
    hline(img, 3, 21, 6, red[3])
    hline(img, 22, 25, 6, red[4])
    px(img, 26, 6, red[3])
    px(img, 27, 6, red[0])

    px(img, 2, 7, red[0])
    hline(img, 3, 21, 7, red[2])
    px(img, 22, 7, red[3])
    hline(img, 23, 25, 7, red[4])
    px(img, 26, 7, red[3])
    px(img, 27, 7, red[0])

    hline(img, 3, 22, 8, red[0])
    hline(img, 23, 26, 8, red[4])
    px(img, 27, 8, red[3])
    px(img, 28, 8, red[0])

    # Curved right bend of U (y=9..10; x=0..21 is open skater mouth)
    for yy in (9, 10):
        px(img, 22, yy, red[0])
        hline(img, 23, 26, yy, red[4])
        px(img, 27, yy, red[3])
        px(img, 28, yy, red[0])
    px(img, 24, 9, red[5])
    px(img, 24, 10, red[5])

    # Near arm of U (y=11..16)
    hline(img, 3, 22, 11, red[0])
    hline(img, 23, 26, 11, red[4])
    px(img, 27, 11, red[3])
    px(img, 28, 11, red[0])

    px(img, 2, 12, red[0])
    hline(img, 3, 18, 12, red[5])
    hline(img, 19, 25, 12, red[4])
    px(img, 26, 12, red[3])
    hline(img, 27, 28, 12, red[0])

    px(img, 2, 13, red[0])
    hline(img, 3, 24, 13, red[4])
    hline(img, 6, 8, 13, red[5])
    hline(img, 14, 16, 13, red[5])
    px(img, 25, 13, red[3])
    px(img, 26, 13, red[2])
    px(img, 27, 13, red[0])

    px(img, 2, 14, red[0])
    hline(img, 3, 22, 14, red[3])
    hline(img, 23, 24, 14, red[2])
    hline(img, 25, 26, 14, red[1])
    px(img, 27, 14, red[0])

    px(img, 2, 15, red[0])
    hline(img, 3, 21, 15, red[2])
    hline(img, 22, 24, 15, red[1])
    hline(img, 25, 26, 15, red[0])

    hline(img, 3, 24, 16, red[0])

    return img


def draw_icy_bobsled():
    """fa-icy-bobsled: 48x32 px.
    Low crimson racing sled with a blunt curved nose, two dark seat wells
    in tandem and four short steel runners visible below the hull.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    crimson = RAMPS["maple"]
    steel = RAMPS["steel"]
    kuro = RAMPS["kuro"]
    frost = RAMPS["coolwhite"]
    pav = RAMPS["pavement"]

    # 1. Contact shadows under all four short steel runners
    hline(img, 4, 12, 24, pav[1])
    hline(img, 5, 11, 24, pav[0])
    hline(img, 26, 34, 24, pav[1])
    hline(img, 27, 33, 24, pav[0])

    hline(img, 9, 21, 29, pav[1])
    hline(img, 11, 19, 29, pav[0])
    hline(img, 31, 43, 29, pav[1])
    hline(img, 33, 41, 29, pav[0])

    # 2. Far pair of short steel runners (y=21..23, front-far x=3..12, rear-far x=25..34)
    for rx in (4, 26):
        # Struts connecting up to hull underside
        px(img, rx + 2, 20, steel[0])
        px(img, rx + 3, 20, steel[2])
        px(img, rx + 4, 20, steel[0])
        # Runner blade
        hline(img, rx, rx + 7, 21, steel[0])
        hline(img, rx, rx + 7, 22, steel[4])
        hline(img, rx + 2, rx + 5, 22, steel[5])
        px(img, rx + 8, 22, steel[0])
        hline(img, rx, rx + 7, 23, steel[0])
        # Upturned front tip
        px(img, rx - 1, 20, steel[0])
        px(img, rx - 1, 21, steel[4])
        px(img, rx - 1, 22, steel[0])
        px(img, rx - 2, 20, steel[0])
        px(img, rx - 2, 21, steel[0])

    # 3. Near pair of short steel runners (y=25..28, front-near x=8..21, rear-near x=30..43)
    for rx in (10, 32):
        # Two vertical steel axle struts below hull (y=21..24)
        for sx in (rx + 2, rx + 7):
            vline(img, sx, 21, 24, steel[0])
            vline(img, sx + 1, 21, 24, steel[4])
            vline(img, sx + 2, 21, 24, steel[0])
        # Runner blade (4px tall for gleaming volume)
        hline(img, rx, rx + 10, 25, steel[0])
        hline(img, rx, rx + 10, 26, steel[6])
        hline(img, rx + 8, rx + 10, 26, steel[5])
        px(img, rx + 11, 26, steel[0])
        hline(img, rx, rx + 10, 27, steel[3])
        hline(img, rx + 2, rx + 7, 27, steel[4])
        px(img, rx + 11, 27, steel[0])
        hline(img, rx, rx + 10, 28, steel[0])
        # Upturned curved front tip
        px(img, rx - 1, 24, steel[0])
        px(img, rx - 1, 25, steel[6])
        px(img, rx - 1, 26, steel[4])
        px(img, rx - 1, 27, steel[0])
        vline(img, rx - 2, 24, 26, steel[0])

    # 4. Low crimson racing hull (x=2..44, y=4..20)
    hull_bounds = {}
    hull_bounds[2] = (10, 15)
    hull_bounds[3] = (8, 17)
    hull_bounds[4] = (7, 18)
    hull_bounds[5] = (6, 19)
    hull_bounds[6] = (5, 19)
    hull_bounds[7] = (5, 20)
    for x in range(8, 41):
        hull_bounds[x] = (4, 20)
    hull_bounds[41] = (5, 20)
    hull_bounds[42] = (5, 19)
    hull_bounds[43] = (6, 19)
    hull_bounds[44] = (7, 18)

    # Fill hull interior and shade top plane (y=4..12) vs front side face (y=13..20)
    for x, (yt, yb) in hull_bounds.items():
        for y in range(yt, yb + 1):
            if y == yt or y == yb or x == 2 or x == 44:
                c = crimson[0]
            elif (x - 1 in hull_bounds and (y < hull_bounds[x - 1][0] or y > hull_bounds[x - 1][1])):
                c = crimson[0]
            elif (x + 1 in hull_bounds and (y < hull_bounds[x + 1][0] or y > hull_bounds[x + 1][1])):
                c = crimson[0]
            else:
                # Top deck & blunt curved nose dome (y <= 12)
                if y <= 12:
                    if x <= 14 and 6 <= y <= 8 and x >= 5:
                        c = crimson[5]
                    elif y <= 10:
                        c = crimson[4]
                    else:
                        c = crimson[3]
                # Shoulder highlight ridge between top plane and front hull face
                elif y == 13:
                    c = crimson[5] if x < 16 else (crimson[4] if x < 34 else crimson[3])
                # Upper side face
                elif y in (14, 15):
                    c = crimson[3] if x < 39 else crimson[2]
                # Aerodynamic side seam & mid-lower hull
                elif y == 16:
                    c = crimson[2]
                elif y in (17, 18):
                    c = crimson[2] if x < 36 else crimson[1]
                else:
                    c = crimson[1]
            px(img, x, y, c)

    # Glossy nose dome highlights & cowl ridge on the blunt curved nose
    hline(img, 5, 13, 8, crimson[5])
    hline(img, 6, 12, 9, crimson[3])
    px(img, 4, 9, crimson[5])
    px(img, 4, 10, crimson[5])
    px(img, 5, 10, crimson[4])
    # Center cowling highlight between the two tandem seat wells
    rect_fill(img, 26, 6, 28, 8, crimson[5])

    # Small steel nose bumper / tow loop & rear tail push bar
    px(img, 2, 12, steel[0])
    px(img, 2, 13, steel[5])
    px(img, 2, 14, steel[3])
    px(img, 2, 15, steel[0])

    px(img, 45, 9, steel[0])
    vline(img, 45, 10, 13, steel[4])
    px(img, 45, 10, steel[6])
    px(img, 45, 14, steel[0])

    # Icy frost / rime accents clinging to lower nose and racing trim
    hline(img, 5, 9, 17, frost[4])
    hline(img, 6, 8, 18, frost[3])
    px(img, 5, 16, frost[5])
    hline(img, 11, 14, 15, frost[5])
    hline(img, 26, 29, 15, frost[4])
    hline(img, 38, 41, 17, frost[3])
    px(img, 39, 16, frost[4])

    # 5. Two dark seat wells in tandem (front: x=15..25, rear: x=30..40, y=6..11)
    for wx in (15, 30):
        # Rounded dark cockpit coaming outline
        hline(img, wx + 1, wx + 9, 6, kuro[0])
        hline(img, wx + 1, wx + 9, 11, kuro[0])
        vline(img, wx, 7, 10, kuro[0])
        vline(img, wx + 10, 7, 10, kuro[0])

        # Deep dark recessed legwell
        rect_fill(img, wx + 1, 7, wx + 6, 10, kuro[0])
        rect_fill(img, wx + 2, 8, wx + 6, 10, kuro[1])

        # Contoured dark bucket seat backrest on right side of each well
        vline(img, wx + 7, 7, 10, kuro[2])
        vline(img, wx + 8, 7, 10, kuro[3])
        vline(img, wx + 9, 7, 10, kuro[2])
        px(img, wx + 8, 10, kuro[2])

        # Near cockpit rim bevel highlight
        hline(img, wx + 2, wx + 8, 11, kuro[2])
        hline(img, wx + 1, wx + 9, 12, crimson[0])

    # Pilot steering D-rings in front seat well
    px(img, 17, 8, steel[4])
    px(img, 17, 9, steel[3])

    return img


def draw_snowbound_grand_piano():
    """fa-snowbound-grand-piano: 48x48 px.
    White snow follows the curved wing of a closed black grand piano,
    leaving its projecting keyboard and three short legs exposed.
    """
    img = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    kuro = RAMPS["kuro"]
    white = RAMPS["white"]
    cw = RAMPS["coolwhite"]
    yellow = RAMPS["yellow"]
    pav = RAMPS["pavement"]

    # Grand piano closed wing top footprint: straight foreshortened bass spine on left,
    # rounded tail at top-left, iconic S-curved treble wing flaring wide on right.
    wing_span = {
        5: (9, 18),
        6: (7, 21),
        7: (6, 22),
        8: (5, 23),
        9: (5, 23),
        10: (5, 23),
        11: (5, 24),
        12: (6, 24),
        13: (6, 25),
        14: (7, 27),
        15: (8, 31),
        16: (9, 35),
        17: (10, 38),
        18: (11, 40),
        19: (12, 41),
        20: (13, 42),
        21: (13, 42),
        22: (13, 42),
    }

    # 1. Soft opaque contact shadows under the three exposed short legs
    hline(img, 5, 11, 30, pav[1])
    hline(img, 6, 10, 31, pav[1])
    hline(img, 6, 10, 30, pav[0])
    hline(img, 7, 9, 31, pav[0])

    for sx in (13, 35):
        hline(img, sx, sx + 7, 43, pav[1])
        hline(img, sx + 1, sx + 6, 44, pav[1])
        hline(img, sx + 1, sx + 6, 43, pav[0])
        hline(img, sx + 2, sx + 5, 44, pav[0])

    # 2. Three short exposed glossy black legs with small brass casters
    # Leg 1: Rear tail leg (left side, exposed under narrow tail at x=6..10, y=21..30)
    for yy in range(21, 23):
        px(img, 6, yy, kuro[0])
        px(img, 7, yy, kuro[4])
        px(img, 8, yy, kuro[3])
        px(img, 9, yy, kuro[2])
        px(img, 10, yy, kuro[0])
    for yy in range(23, 27):
        px(img, 6, yy, kuro[0])
        px(img, 7, yy, kuro[3])
        px(img, 8, yy, kuro[2])
        px(img, 9, yy, kuro[1])
        px(img, 10, yy, kuro[0])
    for yy in (27, 28):
        px(img, 7, yy, kuro[0])
        px(img, 8, yy, kuro[3])
        px(img, 9, yy, kuro[0])
    # Tail leg brass caster
    px(img, 7, 29, yellow[0])
    px(img, 8, 29, yellow[4])
    px(img, 9, 29, yellow[0])
    hline(img, 7, 9, 30, yellow[0])

    # Leg 2 (Front-left: x=14..19, y=34..43) & Leg 3 (Front-right: x=36..41, y=34..43)
    for lx, lit in ((14, kuro[4]), (36, kuro[3])):
        # Carved upper leg block
        for yy in (34, 35):
            px(img, lx, yy, kuro[0])
            px(img, lx + 1, yy, lit)
            px(img, lx + 2, yy, kuro[3])
            px(img, lx + 3, yy, kuro[2])
            px(img, lx + 4, yy, kuro[1])
            px(img, lx + 5, yy, kuro[0])
        # Tapered leg shaft
        for yy in range(36, 41):
            px(img, lx + 1, yy, kuro[0])
            px(img, lx + 2, yy, lit)
            px(img, lx + 3, yy, kuro[2] if yy < 40 else kuro[1])
            px(img, lx + 4, yy, kuro[0])
        # Lower ankle collar
        px(img, lx + 1, 41, kuro[0])
        px(img, lx + 2, 41, kuro[3])
        px(img, lx + 3, 41, kuro[1])
        px(img, lx + 4, 41, kuro[0])
        # Brass caster
        px(img, lx + 1, 42, yellow[0])
        px(img, lx + 2, 42, yellow[4])
        px(img, lx + 3, 42, yellow[2])
        px(img, lx + 4, 42, yellow[0])
        hline(img, lx + 2, lx + 3, 43, yellow[0])

    # 3. Extruded glossy black grand piano case (extruding wing_span downward by 7px)
    case_pixels = set()
    for y, (xl, xr) in wing_span.items():
        extra_r = 1 if y >= 16 else 0
        for dz in range(0, 8):
            for x in range(xl, xr + extra_r + 1):
                case_pixels.add((x, y + dz))

    for (x, y) in sorted(case_pixels):
        is_border = (
            (x - 1, y) not in case_pixels
            or (x + 1, y) not in case_pixels
            or (x, y - 1) not in case_pixels
            or (x, y + 1) not in case_pixels
        )
        if is_border:
            px(img, x, y, kuro[0])
        else:
            # Left bass spine lacquer wall with glossy vertical highlight
            if x in (7, 8):
                c = kuro[4]
            elif x <= 10:
                c = kuro[3]
            elif x <= 13:
                c = kuro[2]
            elif x >= 40:
                c = kuro[1]
            else:
                c = kuro[2]
            # Subtle bottom molding reflection line along left spine wall
            if x <= 12 and (x, y + 2) not in case_pixels:
                c = kuro[4]
            px(img, x, y, c)

    # Glossy black vertical fallboard face (behind keyboard, y=23..25)
    hline(img, 14, 41, 23, kuro[3])
    hline(img, 14, 41, 24, kuro[2])
    hline(img, 26, 28, 24, yellow[3])
    px(img, 27, 24, yellow[4])

    # 4. White snow blanket following the curved wing of the closed lid (y=5..22)
    snow_pixels = set()
    for y, (xl, xr) in wing_span.items():
        if y < 22:
            for x in range(xl, xr + 1):
                snow_pixels.add((x, y))
        else:
            # Undulating snowy overhang drifts along the front lid edge (y=22),
            # letting dark closed lid rim peek out slightly between drifts
            for x in range(xl + 1, xr):
                if x not in (22, 23, 33, 34):
                    snow_pixels.add((x, y))

    for (x, y) in sorted(snow_pixels):
        on_left = (x - 1, y) not in snow_pixels
        on_right = (x + 1, y) not in snow_pixels
        on_top = (x, y - 1) not in snow_pixels
        on_bot = (x, y + 1) not in snow_pixels

        if on_left or on_right or on_top or on_bot:
            c = cw[0]
        else:
            dist_bot = 1
            while (x, y + dist_bot) in snow_pixels and dist_bot < 6:
                dist_bot += 1
            dist_right = 1
            while (x + dist_right, y) in snow_pixels and dist_right < 6:
                dist_right += 1
            dist_top = 1
            while (x, y - dist_top) in snow_pixels and dist_top < 6:
                dist_top += 1
            dist_left = 1
            while (x - dist_left, y) in snow_pixels and dist_left < 6:
                dist_left += 1

            # 3D snow thickness shading on bottom/right vs bright sun-lit top-left snow drifts
            if dist_bot == 1 or dist_right == 1:
                c = cw[1] if (dist_bot == 1 and y >= 20) else cw[2]
            elif dist_bot == 2 or dist_right == 2:
                c = cw[3]
            elif dist_top <= 2 or dist_left <= 3:
                c = white[6]
            elif (x + y) % 7 in (0, 1, 2) and y <= 17:
                c = white[6]
            elif y <= 15:
                c = white[5]
            elif y <= 18:
                c = cw[5]
            else:
                c = cw[4]
        px(img, x, y, c)

    # Sculpted curved snow highlight crest following the grand piano S-curve
    s_crest = [
        (10, 7), (11, 7), (12, 7), (13, 8), (14, 8), (16, 9), (18, 10),
        (19, 11), (20, 12), (21, 13), (22, 14), (24, 15), (26, 16),
        (28, 16), (30, 17), (32, 17), (34, 18), (36, 18),
    ]
    for cx, cy in s_crest:
        px(img, cx, cy, white[6])
        if (cx, cy + 1) in snow_pixels:
            px(img, cx, cy + 1, cw[4])

    # 5. Projecting exposed keyboard box (x=12..43, y=25..33)
    # Outer black frame & keybed apron
    rect_fill(img, 12, 25, 43, 33, kuro[0])

    # Left projecting cheekblock (x=12..15, y=25..33)
    px(img, 13, 26, kuro[5])
    px(img, 14, 26, kuro[4])
    for yy in range(27, 32):
        px(img, 13, yy, kuro[4] if yy < 29 else kuro[3])
        px(img, 14, yy, kuro[3] if yy < 29 else kuro[2])

    # Right projecting cheekblock (x=40..43, y=25..33)
    px(img, 41, 26, kuro[4])
    px(img, 42, 26, kuro[3])
    for yy in range(27, 32):
        px(img, 41, yy, kuro[2])
        px(img, 42, yy, kuro[1])

    # Keybed front apron rail below the keys (y=32)
    hline(img, 13, 27, 32, kuro[3])
    hline(img, 28, 42, 32, kuro[2])
    hline(img, 38, 42, 32, kuro[1])

    # Exposed two-octave piano keyboard (x=16..39, y=26..30: 24px = 2 exact 12-semitone octaves)
    black_key_cols = {17, 19, 22, 24, 26, 29, 31, 34, 36, 38}
    natural_seam_cols = {21, 28, 33}

    for kx in range(16, 40):
        if kx in black_key_cols:
            # Ebony sharp/flat key on upper 3 rows, ivory seam on front 2 rows
            px(img, kx, 26, kuro[3])
            px(img, kx, 27, kuro[0])
            px(img, kx, 28, kuro[0])
            px(img, kx, 29, white[4])
            px(img, kx, 30, white[1])
        else:
            top_col = white[5] if kx in natural_seam_cols else white[6]
            tip_col = white[2] if kx in natural_seam_cols else white[3]
            for ky in range(26, 30):
                px(img, kx, ky, top_col)
            px(img, kx, 30, tip_col)

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-ice-rink-skating-aid", (32, 32), draw_skating_aid()),
        ("fa-icy-bobsled", (48, 32), draw_icy_bobsled()),
        ("fa-snowbound-grand-piano", (48, 48), draw_snowbound_grand_piano()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()