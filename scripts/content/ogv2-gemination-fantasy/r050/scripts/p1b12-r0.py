import sys
import os
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

PALETTE_RAW = {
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


P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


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


def fill_ellipse(img, cx, cy, rx, ry, col):
    for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
        for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
            dx = (x - cx) / rx if rx > 0 else 0
            dy = (y - cy) / ry if ry > 0 else 0
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, col)


def validate_sprite(img, name):
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: color {(r,g,b)} not in palette at ({x},{y})")


def draw_tankard_bread_bin():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = P["wood"]
    steel = P["steel"]
    cream = P["cream"]
    white = P["white"]
    ink = P["ink"]

    # Contact shadow on floor (opaque dark shades)
    fill_ellipse(img, 14.5, 28.8, 10.5, 2.2, ink[0])
    fill_ellipse(img, 14.0, 28.4, 9.5, 1.8, ink[1])
    hline(img, 23, 27, 27, ink[0])
    hline(img, 24, 28, 26, ink[1])

    # Square loop handle on right (x=22..29, y=13..25)
    # Outer loop
    rect(img, 22, 13, 28, 16, steel[0])
    rect(img, 26, 15, 29, 24, steel[0])
    rect(img, 22, 22, 28, 25, steel[0])
    # Top bar of handle (3/4 top face + front)
    hline(img, 23, 27, 14, steel[5])
    hline(img, 23, 28, 15, steel[3])
    # Vertical bar of handle
    vline(img, 27, 15, 23, steel[4])
    vline(img, 28, 16, 23, steel[2])
    # Bottom bar of handle
    hline(img, 23, 27, 23, steel[3])
    hline(img, 23, 27, 24, steel[1])
    # Corner accents
    put(img, 28, 14, steel[0])
    put(img, 28, 24, steel[0])
    put(img, 29, 15, steel[0])
    put(img, 29, 24, steel[0])

    # Tankard oak barrel body (centered x=13.5, width 19 -> x=4..22, y=11..28)
    cx = 13.0
    for y in range(11, 29):
        # Slight tankard taper (wider near base)
        half_w = 9.0 if y < 18 else (9.5 if y < 25 else 9.0)
        # Curved bottom edge
        for x in range(3, 24):
            dx = x - cx
            if abs(dx) <= half_w:
                # Bottom elliptic curve check
                curve_y = 26.5 + 2.2 * math.sqrt(max(0.0, 1.0 - (dx / half_w) ** 2))
                if y <= curve_y:
                    # Outline left/right/bottom
                    is_edge = (abs(dx) >= half_w - 0.9) or (y + 1 > curve_y)
                    if is_edge:
                        put(img, x, y, wood[0])
                    else:
                        # Cylindrical oak shading (light from top-left)
                        norm = dx / half_w  # -1..1
                        if norm < -0.55:
                            col = wood[3]
                        elif norm < -0.15:
                            col = wood[5]
                        elif norm < 0.2:
                            col = wood[4]
                        elif norm < 0.58:
                            col = wood[3]
                        else:
                            col = wood[2]
                        # Stave seam lines every 3-4 px
                        if x in (7, 11, 15, 19):
                            col = wood[1] if norm > 0 else wood[2]
                        # Vertical grain subtle variation
                        elif (x + y * 3) % 7 == 0 and col == wood[4]:
                            col = wood[5]
                        put(img, x, y, col)

    # Bottom pewter hoop (y=24..27 curved)
    for x in range(4, 23):
        dx = x - cx
        half_w = 9.2
        if abs(dx) <= half_w:
            off = int(round(1.6 * math.sqrt(max(0.0, 1.0 - (dx / half_w) ** 2))))
            yb = 24 + off
            if abs(dx) >= half_w - 0.8:
                put(img, x, yb - 1, steel[0])
                put(img, x, yb, steel[0])
            else:
                norm = dx / half_w
                c_top = steel[5] if norm < -0.1 else (steel[4] if norm < 0.35 else steel[2])
                c_bot = steel[3] if norm < -0.1 else (steel[2] if norm < 0.35 else steel[1])
                put(img, x, yb - 1, c_top)
                put(img, x, yb, c_bot)
                put(img, x, yb - 2, steel[0])
    # Rivets on bottom hoop
    put(img, 8, 25, steel[6])
    put(img, 14, 26, steel[5])
    put(img, 19, 25, steel[3])

    # Mid pewter hoop (y=17..19 curved)
    for x in range(4, 23):
        dx = x - cx
        half_w = 9.0
        if abs(dx) <= half_w:
            off = int(round(1.3 * math.sqrt(max(0.0, 1.0 - (dx / half_w) ** 2))))
            ym = 17 + off
            if abs(dx) >= half_w - 0.8:
                put(img, x, ym - 1, steel[0])
                put(img, x, ym, steel[0])
            else:
                norm = dx / half_w
                c_top = steel[5] if norm < -0.1 else (steel[4] if norm < 0.35 else steel[2])
                c_bot = steel[3] if norm < -0.1 else (steel[2] if norm < 0.35 else steel[1])
                put(img, x, ym - 1, c_top)
                put(img, x, ym, c_bot)
                put(img, x, ym + 1, wood[0])
    put(img, 9, 18, steel[6])
    put(img, 17, 18, steel[4])

    # Pewter top rim back & interior opening (3/4 ellipse centered (13, 10), rx=9.5, ry=3.8)
    fill_ellipse(img, 13.0, 10.2, 9.6, 4.0, steel[0])
    fill_ellipse(img, 13.0, 10.0, 8.7, 3.2, steel[4])
    fill_ellipse(img, 13.0, 10.0, 7.6, 2.3, wood[1])

    # Three flour-white loaf tops bulging above the pewter rim like foam!
    # Back-middle loaf, front-left loaf, front-right loaf
    loaves = [
        (13.0, 6.2, 4.6, 3.8),  # top/back central mound
        (8.8, 8.2, 4.3, 3.4),   # front-left mound
        (17.2, 8.3, 4.3, 3.4),  # front-right mound
    ]
    # Outline pass for loaves (using cream[0] / white[0])
    for lcx, lcy, lrx, lry in loaves:
        fill_ellipse(img, lcx, lcy, lrx + 0.9, lry + 0.9, cream[0])

    # Fill pass for loaves with flour-white & warm crust base shading
    for idx, (lcx, lcy, lrx, lry) in enumerate(loaves):
        for y in range(int(lcy - lry - 1), int(lcy + lry + 2)):
            for x in range(int(lcx - lrx - 1), int(lcx + lrx + 2)):
                dx = (x - lcx) / lrx
                dy = (y - lcy) / lry
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    # Light from top-left
                    light = -0.55 * dx - 0.65 * dy
                    if dy > 0.45:
                        # Subtle baked golden-cream lower edge sitting in rim
                        col = cream[3] if dx > 0.2 else cream[4]
                    elif light > 0.32:
                        col = white[6]  # pure flour highlight
                    elif light > 0.02:
                        col = white[5]
                    elif light > -0.28:
                        col = cream[6] if (x + y) % 2 == 0 else white[4]
                    else:
                        col = cream[4] if dx > 0.3 else white[3]
                    put(img, x, y, col)

        # Crease separation between overlapping loaves & baker's score mark
        if idx == 1:
            put(img, 8, 6, cream[3])
            put(img, 9, 7, cream[3])
            # Crease on right side against right loaf
            vline(img, 12, 7, 10, cream[1])
            put(img, 11, 6, cream[2])
        elif idx == 2:
            put(img, 16, 6, cream[3])
            put(img, 17, 7, cream[3])
            put(img, 13, 8, cream[2])
            put(img, 13, 9, cream[1])
        elif idx == 0:
            put(img, 12, 4, cream[4])
            put(img, 13, 5, cream[3])

    # Re-draw the front lip of the pewter rim overlapping the base of the bulging loaves!
    for x in range(4, 23):
        dx = (x - 13.0) / 9.4
        if abs(dx) <= 1.0:
            y_curve = 10.3 + 3.3 * math.sqrt(max(0.0, 1.0 - dx * dx))
            yf = int(round(y_curve))
            # Top bevel of front pewter rim
            c_top = steel[6] if dx < -0.25 else (steel[5] if dx < 0.25 else steel[4])
            c_mid = steel[4] if dx < -0.2 else (steel[3] if dx < 0.3 else steel[2])
            put(img, x, yf - 2, cream[1] if abs(dx) < 0.78 else steel[0])
            put(img, x, yf - 1, c_top)
            put(img, x, yf, c_mid)
            put(img, x, yf + 1, steel[0])
    # Clean left/right rim corners
    put(img, 4, 10, steel[0])
    put(img, 4, 11, steel[3])
    put(img, 22, 10, steel[0])
    put(img, 22, 11, steel[1])

    # A couple flour dust flecks on the rim
    put(img, 8, 12, white[5])
    put(img, 15, 13, white[4])

    return img


def draw_hurdy_gurdy_case():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    darkwood = P["darkwood"]
    wood = P["wood"]
    cedar = P["cedar"]
    floorwood = P["floorwood"]
    green = P["green"]
    foliage = P["foliage"]
    steel = P["steel"]
    yellow = P["yellow"]
    cream = P["cream"]
    ink = P["ink"]

    # Contact shadow under open rectangular case (x=2..28, y=14..15) and crank (x=28..30)
    hline(img, 3, 27, 15, ink[0])
    hline(img, 2, 28, 14, ink[1])
    put(img, 29, 12, ink[0])
    put(img, 30, 12, ink[0])

    # Open hinged case lid lying tilted behind/above (y=1..5, x=2..26) in 3/4 view
    rect(img, 2, 1, 26, 5, darkwood[0])
    hline(img, 3, 25, 2, darkwood[4])  # top edge highlight of lid frame
    # Green velvet interior of upper lid
    rect(img, 3, 3, 25, 4, green[0])
    hline(img, 4, 24, 3, green[2])
    hline(img, 4, 24, 4, green[1])
    # Brass hinges between lid and lower case tray
    put(img, 7, 5, yellow[3])
    put(img, 20, 5, yellow[3])

    # Lower open case body: top rim + green-lined velvet well (x=1..27, y=5..11) + front exterior wall (y=11..14)
    rect(img, 1, 5, 27, 14, darkwood[0])
    # Left & right case wooden rim top plane
    vline(img, 2, 6, 10, darkwood[4])
    vline(img, 26, 6, 10, darkwood[3])
    hline(img, 2, 26, 5, darkwood[3])

    # Green velvet lining inside lower tray (x=3..25, y=6..10)
    rect(img, 3, 6, 25, 10, green[2])
    hline(img, 3, 25, 6, green[1])  # inner shadow under back wall
    vline(img, 3, 6, 10, green[1])  # inner shadow on left
    hline(img, 4, 24, 9, green[3])
    hline(img, 4, 23, 10, green[4])  # soft velvet sheen

    # Front exterior face of case (y=11..14) showing 3/4 depth & brass clasps
    hline(img, 2, 26, 11, darkwood[5])  # front lip top highlight
    hline(img, 2, 26, 12, darkwood[3])
    hline(img, 2, 26, 13, darkwood[2])
    hline(img, 2, 26, 14, darkwood[0])
    # Brass corner caps & front latches
    rect(img, 2, 11, 3, 13, yellow[2])
    put(img, 2, 11, yellow[4])
    rect(img, 25, 11, 26, 13, yellow[1])
    put(img, 25, 11, yellow[3])
    # Two front latches
    rect(img, 8, 11, 9, 12, yellow[4])
    put(img, 8, 13, yellow[2])
    rect(img, 19, 11, 20, 12, yellow[3])
    put(img, 19, 13, yellow[1])

    # Pear-shaped wooden hurdy-gurdy nestled inside the green case!
    # Orientation: peghead on left (x=3..7), narrow neck/waist (x=8..11),
    # wide pear belly on right (x=12..25), tail at x=25..26, chunky crank extending beyond tail to x=27..30!
    def pear_half_h(x):
        if x < 4:
            return -1
        if x <= 7:
            return 1.6  # pegbox
        if x <= 10:
            return 1.9 + (x - 8) * 0.35  # widening neck
        # Pear belly centered around x=18.5, spanning x=11..25
        t = (x - 18.2) / 7.3
        if abs(t) <= 1.0:
            return 3.7 * math.sqrt(max(0.0, 1.0 - t * t)) + 0.4
        return -1

    cy_body = 7.6
    # Draw dark shadow/side depth of pear body sitting in green velvet (shifted +1 in y)
    for x in range(4, 26):
        hh = pear_half_h(x)
        if hh > 0:
            y0 = int(round(cy_body - hh))
            y1 = int(round(cy_body + hh))
            for y in range(y0, y1 + 2):
                if 2 <= y <= 12:
                    put(img, x, y, wood[0])

    # Draw pear-shaped soundboard top plane (warm honey cedar / floorwood)
    for x in range(4, 26):
        hh = pear_half_h(x)
        if hh > 0:
            y0 = int(round(cy_body - hh))
            y1 = int(round(cy_body + hh))
            for y in range(y0, y1 + 1):
                if y == y0 or y == y1 or x in (4, 25):
                    put(img, x, y, wood[0])
                else:
                    # Top-left lit warm luthier spruce/cedar soundboard
                    if x <= 7:
                        # Pegbox hollow/wood
                        col = wood[4] if y < cy_body else wood[2]
                    else:
                        dy = y - cy_body
                        if dy < -1.0:
                            col = cedar[6] if x < 20 else cedar[5]
                        elif dy < 0.8:
                            col = cedar[5] if x < 21 else cedar[4]
                        else:
                            col = floorwood[3]
                    put(img, x, y, col)

    # Tuning pegs sticking out top/bottom of peghead (x=4..6)
    put(img, 5, 4, cedar[5])
    put(img, 7, 4, cedar[5])
    put(img, 5, 11, wood[3])
    put(img, 7, 11, wood[3])

    # Soundholes (f-holes / rosette) on upper & lower belly flanks
    put(img, 18, 5, wood[1])
    put(img, 19, 5, wood[1])
    put(img, 18, 10, wood[1])
    put(img, 19, 10, wood[1])

    # Rosin wheel cover (curved wooden hood at x=19..21, y=6..9) & tailpiece (x=22..25)
    rect(img, 19, 6, 21, 9, wood[1])
    vline(img, 19, 6, 8, floorwood[5])
    vline(img, 20, 6, 9, floorwood[4])
    # Tailpiece
    hline(img, 22, 24, 7, darkwood[4])
    hline(img, 22, 24, 8, darkwood[2])

    # Raised rectangular keybox along its belly (x=8..18, y=5..9) in 3/4 view:
    # Top lid of keybox (y=5..7) + darker front face of keybox (y=8..9) + white/dark tangent keys along edge!
    rect(img, 8, 5, 18, 9, wood[0])
    # Top plane of raised rectangular keybox
    hline(img, 9, 17, 5, cedar[6])
    hline(img, 9, 17, 6, cedar[4])
    # Front face of raised keybox showing thickness
    hline(img, 9, 17, 7, wood[3])
    hline(img, 9, 17, 8, wood[2])
    # Row of protruding tangent keys along lower side of keybox (y=9)
    for kx in range(9, 18, 2):
        put(img, kx, 9, cream[6])
    # Upper row of small chromatic button/keys along y=4
    for kx in (10, 12, 15, 17):
        put(img, kx, 4, cream[5])

    # Chunky S-curved metal crank & wooden knob extending beyond the tail (x=25..31)!
    # Axle emerging from tail end at (25, 8)
    put(img, 25, 8, steel[2])
    put(img, 26, 8, steel[5])
    put(img, 26, 9, steel[0])
    # Chunky crank arm sweeping down-right from (27, 8) to (29, 10)
    rect(img, 27, 7, 28, 10, steel[0])
    put(img, 27, 8, steel[6])
    put(img, 28, 8, steel[5])
    put(img, 28, 9, steel[4])
    put(img, 28, 10, steel[3])
    put(img, 29, 10, steel[4])
    put(img, 29, 11, steel[0])
    # Chunky turned wooden crank handle knob at (29..31, 9..11)
    rect(img, 29, 8, 31, 11, wood[0])
    put(img, 29, 9, floorwood[5])
    put(img, 30, 9, cedar[6])
    put(img, 29, 10, floorwood[4])
    put(img, 30, 10, floorwood[3])

    return img


def draw_firewood_ale_caddy():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cedar = P["cedar"]      # pine carrier (light warm golden pine)
    wood = P["wood"]        # bark & dark crevices
    cream = P["cream"]      # freshly split kindling inner heartwood
    straw = P["straw"]      # kindling grain tone
    steel = P["steel"]      # lidded pewter tankards
    ink = P["ink"]

    # Contact shadow underneath pine caddy (x=3..29, y=28..30)
    fill_ellipse(img, 16.0, 28.8, 13.0, 2.0, ink[0])
    rect(img, 4, 28, 27, 29, ink[1])
    hline(img, 5, 26, 30, ink[0])

    # Back wall & interior of pine carrier box (x=3..28, y=13..22)
    # 3/4 view: back rim sits at y=13..14, side walls slope forward to front rim at y=19..20,
    # front face drops from y=19 to y=28.
    rect(img, 4, 13, 27, 20, cedar[0])
    hline(img, 5, 26, 14, cedar[5])  # top bevel of back pine board
    rect(img, 5, 15, 15, 19, cedar[1])  # dark interior left compartment
    rect(img, 17, 15, 26, 19, cedar[1])  # dark interior right compartment

    # --- LEFT COMPARTMENT: Split kindling fanning out (x=2..15, y=6..20) ---
    # Draw 5 chunky split sticks fanning upward & leftward at varied angles,
    # showing pale split pine faces (cream/cedar) and dark rough bark edges (wood).
    kindling_sticks = [
        # (x_bot, y_bot, x_top, y_top, half_w, bark_on_left)
        (8, 19, 3, 9, 1.7, True),     # far-left fanning stick
        (10, 19, 7, 6, 1.8, False),   # tall back-left stick
        (13, 19, 12, 7, 1.7, True),   # nearly vertical stick near divider
        (7, 20, 2, 13, 1.6, True),    # low fanning front-left stick
        (11, 20, 9, 10, 1.8, False),  # prominent front-center split wedge
    ]

    for xb, yb, xt, yt, hw, bark_left in kindling_sticks:
        steps = max(abs(xt - xb), abs(yt - yb)) * 2 + 1
        # First pass: dark outline
        for s in range(steps + 1):
            t = s / steps
            cx_s = xb + (xt - xb) * t
            cy_s = yb + (yt - yb) * t
            for ox in range(-2, 3):
                for oy in range(-1, 2):
                    if abs(ox) <= hw + 0.6:
                        put(img, int(round(cx_s + ox)), int(round(cy_s + oy)), wood[0])
        # Second pass: split wood inner grain + bark side + angled top end-grain
        for s in range(steps + 1):
            t = s / steps
            cx_s = xb + (xt - xb) * t
            cy_s = yb + (yt - yb) * t
            ix_c = int(round(cx_s))
            iy_c = int(round(cy_s))
            w_int = int(round(hw))
            for ox in range(-w_int, w_int + 1):
                px = ix_c + ox
                if t > 0.86:
                    # Top chopped end-grain plane (bright cream/straw)
                    col = cream[6] if ox <= 0 else cream[4]
                else:
                    if bark_left and ox == -w_int:
                        col = wood[2]  # dark bark strip
                    elif (not bark_left) and ox == w_int:
                        col = wood[2]  # dark bark strip
                    elif ox < 0:
                        col = cream[5]  # bright freshly-split pine face
                    elif ox == 0:
                        col = cream[4] if (iy_c % 3 != 0) else straw[3]
                    else:
                        col = cedar[4]
                put(img, px, iy_c, col)

    # --- TALL CENTRAL HANDGRIP & DIVIDER (x=14..17, y=3..21) ---
    # Tall gabled wooden divider plank rising cleanly up the center with a grip slot hole
    # Central divider post & top handle bar
    # Back-to-front divider wall (x=15..17, y=4..20)
    rect(img, 14, 4, 17, 20, cedar[0])
    rect(img, 13, 3, 18, 7, cedar[0])  # wider curved top handgrip head
    # Top plane of tall handgrip (y=4)
    hline(img, 14, 17, 4, cedar[6])
    # Front/left lit face of handgrip head (y=5..7)
    hline(img, 14, 17, 5, cedar[5])
    hline(img, 14, 17, 6, cedar[4])
    # Handgrip cutout slot (dark opening at x=15..16, y=6)
    put(img, 15, 6, ink[1])
    put(img, 16, 6, wood[0])
    hline(img, 14, 17, 7, cedar[5])  # bottom inner lip of grip slot
    # Vertical central divider plank descending into caddy (x=15..16, y=8..20)
    vline(img, 15, 8, 19, cedar[5])
    vline(img, 16, 8, 19, cedar[3])

    # --- RIGHT COMPARTMENT: Two lidded pewter tankards rising out (x=17..29, y=6..20) ---
    # Tankard 1 (back-right, slightly higher: x=21..27, y=6..18)
    # Tankard 2 (front-left of right compartment, overlapping: x=17..24, y=9..20)
    def draw_pewter_tankard(tx, ty, tw, th, handle_right=True):
        # Handle on side
        if handle_right:
            hx0, hx1 = tx + tw - 1, tx + tw + 1
            rect(img, hx0, ty + 3, hx1, ty + th - 2, steel[0])
            put(img, hx1 - 1, ty + 4, steel[5])
            vline(img, hx1, ty + 4, ty + th - 3, steel[3])
            put(img, hx1 - 1, ty + th - 3, steel[2])
        # Thumb lever / hinge finial at top-right of lid
        if handle_right:
            put(img, tx + tw - 1, ty, steel[0])
            put(img, tx + tw - 1, ty + 1, steel[6])
            put(img, tx + tw, ty + 1, steel[0])

        # Cylindrical pewter body
        rect(img, tx, ty + 2, tx + tw - 1, ty + th, steel[0])
        for y in range(ty + 3, ty + th):
            for x in range(tx + 1, tx + tw - 1):
                rel = (x - (tx + 1)) / max(1, (tw - 3))
                if rel < 0.25:
                    col = steel[4]
                elif rel < 0.55:
                    col = steel[6] if y != ty + 5 else steel[5]  # bright specular stripe
                elif rel < 0.8:
                    col = steel[3]
                else:
                    col = steel[2]
                # Decorative horizontal band below lid
                if y == ty + 5:
                    col = steel[2] if rel > 0.5 else steel[4]
                put(img, x, y, col)

        # Domed hinged pewter lid in 3/4 view (top plane clearly visible!)
        # Lid brim
        hline(img, tx, tx + tw - 1, ty + 3, steel[0])
        hline(img, tx + 1, tx + tw - 2, ty + 2, steel[5])
        # Domed cap
        hline(img, tx + 1, tx + tw - 2, ty + 1, steel[6])
        put(img, tx + tw - 2, ty + 1, steel[4])
        hline(img, tx + 2, tx + tw - 3, ty, steel[0])
        hline(img, tx + 2, tx + tw - 3, ty + 1, steel[6])
        # Tiny top finial knob on lid center
        mid_x = tx + tw // 2
        put(img, mid_x, ty - 1, steel[0])
        put(img, mid_x, ty, steel[6])

    # Back-right lidded pewter tankard
    draw_pewter_tankard(21, 7, 7, 12, handle_right=True)
    # Front-right lidded pewter tankard (closer, slightly lower)
    draw_pewter_tankard(17, 9, 7, 11, handle_right=True)

    # --- PINE CARRIER FRONT & SIDE WALLS (overlapping lower parts of kindling & tankards) ---
    # Left angled rim of carrier in 3/4 perspective (x=3..4, y=14..27)
    rect(img, 3, 15, 4, 27, cedar[0])
    vline(img, 4, 15, 19, cedar[5])  # left rim top plane
    vline(img, 4, 20, 26, cedar[4])  # left corner post

    # Right side wall of carrier (x=27..28, y=15..27)
    rect(img, 27, 15, 28, 27, cedar[0])
    vline(img, 27, 15, 19, cedar[4])  # right rim top plane

    # Front pine wall of carrier (x=3..28, y=19..28)
    rect(img, 3, 19, 28, 28, cedar[0])
    # Top thickness plane of front pine board (y=19..20)
    hline(img, 4, 27, 19, cedar[0])
    hline(img, 4, 27, 20, cedar[6])  # bright top bevel of front pine board
    put(img, 15, 20, cedar[5])       # central divider join T-junction
    put(img, 16, 20, cedar[4])

    # Front pine face planks (y=21..27) with warm grain, plank seam, and brass/iron corner nails
    for y in range(21, 28):
        for x in range(4, 28):
            if y == 24:
                # Horizontal tongue-and-groove plank seam across front
                col = cedar[1] if x > 16 else cedar[2]
            else:
                # Left-lit warm pine shading
                if x < 10:
                    col = cedar[5]
                elif x < 20:
                    col = cedar[4]
                elif x < 25:
                    col = cedar[3]
                else:
                    col = cedar[2]
                # Subtle pine wood grain streaks & small knot
                if (x * 3 + y * 5) % 13 == 0 and col in (cedar[4], cedar[5]):
                    col = cedar[3]
            put(img, x, y, col)

    # Pine knot detail on front plank
    put(img, 10, 22, cedar[2])
    put(img, 11, 22, cedar[3])
    # Vertical center divider mortise tenon visible on front face + iron nails at corners
    rect(img, 15, 22, 16, 26, cedar[2])
    put(img, 15, 22, cedar[3])
    for ny in (22, 26):
        put(img, 5, ny, steel[2])
        put(img, 26, ny, steel[1])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-tankard-shaped-bread-bin": (draw_tankard_bread_bin(), (32, 32)),
        "fa-bards-hurdy-gurdy-case": (draw_hurdy_gurdy_case(), (32, 16)),
        "fa-firewood-ale-caddy": (draw_firewood_ale_caddy(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA" or img.size != expected_size:
            raise ValueError(f"{sprite_id}: expected RGBA {expected_size}, got {img.mode} {img.size}")
        validate_sprite(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"))


if __name__ == "__main__":
    main()