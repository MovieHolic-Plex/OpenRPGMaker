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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}
TRANSPARENT = (0, 0, 0, 0)


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, color)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"Pure black #000000 forbidden at ({x}, {y})")
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def build_giant_brass_padlock_keyplate():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    draw = ImageDraw.Draw(img)
    wood = PAL["wood"]
    brass = PAL["yellow"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # Ground contact shadows under rear wooden block and leaning scalloped brass point
    hline(img, 2, 8, 15, pav[0])
    hline(img, 2, 7, 16, pav[1])
    hline(img, 23, 29, 15, pav[0])
    hline(img, 24, 29, 16, pav[1])

    hline(img, 11, 18, 28, pav[1])
    hline(img, 12, 17, 28, pav[0])
    hline(img, 11, 18, 29, pav[0])
    hline(img, 13, 16, 29, ink[0])
    hline(img, 12, 17, 30, pav[1])
    hline(img, 13, 16, 30, pav[0])

    # 3/4 Wooden support block behind leaning shield plate (x=2..29, y=2..15)
    # Top plane (y=2..8)
    hline(img, 3, 28, 2, wood[0])
    for y in range(3, 9):
        put(img, 2, y, wood[0])
        put(img, 29, y, wood[0])
        for x in range(3, 29):
            if y == 3 and x < 21:
                c = wood[6]
            elif x == 3:
                c = wood[6]
            elif y == 8:
                c = wood[6] if x < 20 else wood[5]
            elif x < 20:
                c = wood[5]
            else:
                c = wood[4]
            put(img, x, y, c)

    # Wood grain details on top plane
    hline(img, 5, 13, 5, wood[4])
    hline(img, 17, 26, 5, wood[4])
    put(img, 9, 5, wood[3])
    put(img, 10, 5, wood[3])
    hline(img, 21, 23, 6, wood[3])
    hline(img, 4, 11, 7, wood[4])
    hline(img, 15, 27, 7, wood[4])

    # Front vertical face of wooden block (y=9..15), notched behind keyhole below y=13
    put(img, 2, 9, wood[0])
    put(img, 29, 9, wood[0])
    hline(img, 3, 28, 9, wood[2])
    for y in range(10, 15):
        put(img, 2, y, wood[0])
        put(img, 29, y, wood[0])
        for x in range(3, 29):
            if 11 <= x <= 19 and y >= 13:
                continue
            if x <= 4:
                c = wood[4] if y < 13 else wood[3]
            elif x <= 8:
                c = wood[3] if y < 14 else wood[2]
            elif x <= 21:
                c = wood[1]
            elif x <= 25:
                c = wood[2]
            else:
                c = wood[1]
            put(img, x, y, c)
    # Wood block vertical checks on visible left & right flanks
    vline(img, 4, 11, 13, wood[3])
    vline(img, 26, 10, 12, wood[2])
    hline(img, 3, 10, 15, wood[0])
    hline(img, 20, 28, 15, wood[0])

    # Giant shield-shaped brass lock plate leaning back against the block
    # Centerline around x=14.5 so wooden block protrudes symmetrically left & right
    front_spans = {
        8: (8, 21),
        9: (6, 23),
        10: (5, 24),
        11: (5, 24),
        12: (5, 24),
        13: (5, 24),
        14: (5, 24),
        15: (5, 24),
        16: (5, 24),
        17: (5, 24),
        18: (5, 24),
        19: (7, 22),   # Scallop 1 inward curve
        20: (8, 21),   # Scallop 1 concave hollow
        21: (8, 21),   # Scallop 1 concave hollow
        22: (7, 22),   # Scallop cusp flare
        23: (9, 20),   # Scallop 2 inward curve
        24: (11, 18),  # Scallop 2 concave hollow
        25: (11, 18),  # Scallop 2 concave hollow
        26: (12, 17),  # Lower taper
        27: (13, 16),  # Point neck
        28: (13, 16),  # Point tip sides
        29: (14, 15),  # Scalloped point resting on floor
    }

    # Find top-most front row per x for 3/4 top thickness extrusion (3 px thick slab)
    top_front_y = {}
    for y, (xl, xr) in sorted(front_spans.items()):
        for x in range(xl, xr + 1):
            if x not in top_front_y:
                top_front_y[x] = y

    # Draw 3/4 top thickness plane of the thick leaning brass shield (y=5..9)
    for x, yf in top_front_y.items():
        yt = yf - 3
        put(img, x, yt, brass[0])
        for yy in range(yt + 1, yf):
            if x in (5, 24) and yy == yt + 1:
                put(img, x, yy, brass[0])
            elif x < 15:
                put(img, x, yy, brass[5])
            elif x < 21:
                put(img, x, yy, brass[4])
            else:
                put(img, x, yy, brass[3])
    # Seal left/right outer corners of top thickness
    vline(img, 5, 7, 9, brass[0])
    vline(img, 25, 7, 9, brass[1])
    vline(img, 26, 8, 10, brass[0])

    # Draw right-side 2px cast-brass thickness wall following the scalloped right edge
    for y, (xl, xr) in front_spans.items():
        if y < 29:
            put(img, xr + 1, y, brass[1])
            put(img, xr + 2, y, brass[0])
        else:
            put(img, xr + 1, y, brass[0])

    # Connect horizontal outline steps when scalloped edges step inward/outward
    prev_xl, prev_xr = None, None
    for y in sorted(front_spans.keys()):
        xl, xr = front_spans[y]
        if prev_xl is not None:
            if xl > prev_xl:
                hline(img, prev_xl, xl, y - 1, brass[0])
            elif xl < prev_xl:
                hline(img, xl, prev_xl, y, brass[0])
            if xr < prev_xr:
                hline(img, xr + 2, prev_xr + 2, y - 1, brass[0])
            elif xr > prev_xr:
                hline(img, prev_xr + 2, xr + 2, y, brass[0])
        prev_xl, prev_xr = xl, xr

    # Fill front face of brass shield with beveled molding and diagonal top-left sheen
    for y, (xl, xr) in front_spans.items():
        for x in range(xl, xr + 1):
            if x == xl or y == 29:
                put(img, x, y, brass[0])
            elif y == top_front_y.get(x, -1):
                put(img, x, y, brass[5] if x < 19 else brass[4])
            elif x == xr:
                put(img, x, y, brass[2] if y < 22 else brass[1])
            elif x == xl + 1:
                put(img, x, y, brass[5] if y < 20 else brass[4])
            elif x == xr - 1:
                put(img, x, y, brass[2])
            else:
                d = x + y
                if 23 <= d <= 25:
                    c = brass[5]
                elif d < 28:
                    c = brass[4]
                elif d < 35:
                    c = brass[3]
                elif d < 40:
                    c = brass[2]
                else:
                    c = brass[1]
                put(img, x, y, c)

    # Raised decorative corner & cusp brass rivets
    rivets = [(7, 11), (21, 11), (9, 22), (19, 22)]
    for rx, ry in rivets:
        put(img, rx, ry, brass[5])
        put(img, rx + 1, ry, brass[4])
        put(img, rx, ry + 1, brass[3])
        put(img, rx + 1, ry + 1, brass[1])

    # Central keyhole collar bevel + clean-cut keyhole through broad center (x=11..18, y=12..22)
    keyhole_rows = {
        12: (13, 16),
        13: (12, 17),
        14: (11, 18),
        15: (11, 18),
        16: (12, 17),
        17: (13, 16),
        18: (13, 16),
        19: (12, 17),
        20: (12, 17),
        21: (12, 17),
        22: (12, 17),
    }
    # Subtle outer bevel highlight on bottom/right of keyhole rim
    hline(img, 12, 17, 23, brass[4])
    vline(img, 19, 14, 15, brass[4])
    vline(img, 18, 19, 22, brass[4])

    # Fill keyhole outline & dark brass bore wall
    for y, (kl, kr) in keyhole_rows.items():
        for x in range(kl, kr + 1):
            put(img, x, y, brass[0])
    # 3D inner thickness wall on top-left inside the bore
    hline(img, 13, 16, 13, brass[1])
    put(img, 12, 14, brass[1])
    put(img, 13, 14, brass[1])
    put(img, 12, 15, brass[1])
    put(img, 13, 16, brass[1])
    put(img, 13, 19, brass[1])
    put(img, 13, 20, brass[1])

    # Carve clean alpha=0 through-aperture inside the keyhole
    through_rows = {
        14: (14, 16),
        15: (13, 17),
        16: (14, 16),
        17: (14, 15),
        18: (14, 15),
        19: (14, 16),
        20: (14, 16),
        21: (13, 16),
    }
    for y, (tl, tr) in through_rows.items():
        for x in range(tl, tr + 1):
            put(img, x, y, TRANSPARENT)

    return img


def draw_solid_iron_wheel(img, cx, cy, r, kuro, steel):
    # Thick 3/4 cylindrical solid wheel: tread extruded (+1, -2) behind front wheel face
    bx, by = cx + 1.0, cy - 1.8
    r_int = int(math.ceil(r)) + 3
    for y in range(int(cy) - r_int, int(cy) + r_int + 1):
        for x in range(int(cx) - r_int, int(cx) + r_int + 1):
            df = math.hypot(x - cx, y - cy)
            db = math.hypot(x - bx, y - by)
            in_front = df <= r
            in_back = db <= r
            if not in_front and not in_back:
                continue

            if in_back and not in_front:
                # Cylindrical rolling tread & back rim
                if db >= r - 1.0:
                    put(img, x, y, kuro[0])
                else:
                    dx = x - bx
                    if dx < -0.5:
                        c = kuro[6]
                    elif dx < 1.5:
                        c = kuro[5]
                    elif dx < 3.0:
                        c = kuro[4]
                    else:
                        c = kuro[2]
                    put(img, x, y, c)
            else:
                # Solid circular front wheel face
                if df >= r - 0.95:
                    if in_back and (x - cx) > -1.5 and (y - cy) < 1.5:
                        # Machined rim separating front face from rolling tread
                        put(img, x, y, kuro[5] if (x - cx) < 2.5 else kuro[3])
                    else:
                        put(img, x, y, kuro[0])
                elif df <= 1.65:
                    # Central solid axle bolt boss
                    if x <= cx and y <= cy:
                        put(img, x, y, steel[6] if (x < cx or y < cy) else steel[4])
                    else:
                        put(img, x, y, kuro[1])
                elif df >= r - 1.85:
                    # Raised outer rim flange
                    c = kuro[5] if (x + y < cx + cy) else kuro[2]
                    put(img, x, y, c)
                else:
                    # Solid recessed cast-iron disc (no spokes)
                    c = kuro[2] if (x + y < cx + cy - 0.5) else kuro[3]
                    if abs(x - cx) > 1.8 and abs(y - cy) < 0.8:
                        c = kuro[1]
                    put(img, x, y, c)


def build_iron_roller_skate():
    img = Image.new("RGBA", (48, 32), TRANSPARENT)
    draw = ImageDraw.Draw(img)
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    copper = PAL["aka"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # Ground contact shadows under all 4 wheels and chassis
    hline(img, 16, 24, 11, pav[1])
    hline(img, 17, 23, 12, pav[0])
    hline(img, 33, 41, 13, pav[1])
    hline(img, 34, 40, 14, pav[0])

    draw.ellipse([6, 26, 18, 29], fill=pav[0])
    draw.ellipse([8, 27, 16, 29], fill=ink[0])
    hline(img, 17, 27, 26, pav[1])
    draw.ellipse([26, 27, 39, 30], fill=pav[0])
    draw.ellipse([28, 28, 37, 30], fill=ink[0])

    # 1. Far-side solid iron wheels (Wheel 2: Rear-Far & Wheel 4: Front-Far)
    draw_solid_iron_wheel(img, 20.0, 9.0, 4.3, kuro, steel)
    draw_solid_iron_wheel(img, 36.5, 11.0, 4.3, kuro, steel)

    # 2. Heavy iron undercarriage axle trucks & connecting chassis bar
    draw.polygon([(11, 16), (19, 16), (17, 23), (10, 22)], fill=kuro[2], outline=kuro[0])
    draw.polygon([(28, 18), (36, 18), (35, 25), (27, 24)], fill=kuro[2], outline=kuro[0])
    draw.rectangle([16, 19, 29, 22], fill=kuro[1], outline=kuro[0])
    hline(img, 17, 28, 20, kuro[3])
    put(img, 18, 20, steel[4])
    put(img, 27, 21, steel[4])

    # 3. Broad iron footplate (x=6..44) in strict 3/4 top-down view
    yt_map = {}
    yb_map = {}
    for x in range(6, 45):
        yc = 12.2 + (x - 6) * (4.6 / 38.0)
        if x < 12:
            dx = (12.0 - x) / 6.3
            hh = 4.2 * math.sqrt(max(0.0, 1.0 - dx * dx))
        elif x < 23:
            t = (x - 12.0) / 11.0
            hh = 4.2 - 0.7 * math.sin(t * math.pi) + 0.35 * t
        elif x <= 37:
            hh = 4.65
        else:
            dx = (x - 37.0) / 7.4
            hh = 4.65 * math.sqrt(max(0.0, 1.0 - dx * dx))
        yt_map[x] = int(round(yc - hh))
        yb_map[x] = int(round(yc + hh))

    for x in range(6, 45):
        yt, yb = yt_map[x], yb_map[x]
        # Connect vertical steps along top & bottom contours
        if x > 6:
            pyt, pyb = yt_map[x - 1], yb_map[x - 1]
            if yt > pyt:
                vline(img, x - 1, pyt, yt, steel[0])
            elif yt < pyt:
                vline(img, x, yt, pyt, steel[0])
            if yb < pyb:
                vline(img, x - 1, yb + 3, pyb + 3, steel[0])
            elif yb > pyb:
                vline(img, x, pyb + 3, yb + 3, steel[0])

        # Broad top surface of footplate
        for y in range(yt, yb + 1):
            if x in (6, 44):
                put(img, x, y, steel[0])
            elif y == yt:
                put(img, x, y, steel[0])
            elif y == yt + 1:
                put(img, x, y, steel[5] if x < 31 else steel[4])
            elif y == yb:
                put(img, x, y, steel[6] if x < 29 else steel[5])
            else:
                c = steel[4] if (x + y < 46) else steel[3]
                # Central recessed sole groove on broad forefoot
                if 24 <= x <= 39 and y == (yt + yb) // 2:
                    c = steel[2]
                elif 24 <= x <= 39 and y == (yt + yb) // 2 + 1:
                    c = steel[5]
                put(img, x, y, c)

        # Front vertical thickness slab of the iron footplate (3 px thick)
        if x == 6 or x == 44:
            vline(img, x, yb + 1, yb + 3, steel[0])
        else:
            put(img, x, yb + 1, steel[3] if x < 26 else steel[2])
            put(img, x, yb + 2, steel[2] if x < 26 else steel[1])
            put(img, x, yb + 3, steel[0])

    # Raised front toe bumper stop at toe tip (x=41..44)
    for x in range(41, 45):
        yt, yb = yt_map[x], yb_map[x]
        put(img, x, yt - 1, steel[0])
        put(img, x, yt, steel[6] if x < 43 else steel[5])
        if x == 44:
            vline(img, 44, yt, yb + 3, steel[0])
    put(img, 39, yt_map[39] + 2, steel[6])
    put(img, 39, yb_map[39] - 1, steel[6])

    # 4. Open Heel Cup (x=5..15) showing curved far wall, hollow interior & outer near wall
    # Far curved heel wall rising 5px above yt_map
    for x in range(6, 16):
        dip = 1 if x == 14 else (2 if x == 15 else 0)
        top_y = yt_map[x] - 5 + dip
        bot_y = yt_map[x]
        put(img, x, top_y, steel[0])
        put(img, x, top_y + 1, steel[6] if x <= 11 else steel[5])
        for y in range(top_y + 2, bot_y + 1):
            if x == 15:
                put(img, x, y, steel[0])
            elif x <= 9:
                put(img, x, y, steel[1] if y > top_y + 2 else steel[2])
            else:
                put(img, x, y, steel[3] if y == top_y + 2 else steel[2])
        # Recessed shadow inside the open heel cup floor
        if 7 <= x <= 14:
            put(img, x, bot_y + 1, steel[1])
            put(img, x, bot_y + 2, steel[2])

    # Back-left vertical curve closing the heel cup at x=5..6
    vline(img, 5, yt_map[6] - 4, yb_map[6] + 2, steel[0])
    vline(img, 6, yt_map[6] - 4, yb_map[6] - 3, steel[5])
    vline(img, 6, yb_map[6] - 2, yb_map[6] + 1, steel[4])

    # Near curved outer heel wall rising from yb_map (leaving open top interior window)
    for x in range(6, 16):
        dip = 1 if x == 14 else (2 if x == 15 else 0)
        ntop = yb_map[x] - 4 + dip
        nbot = yb_map[x] + 2
        put(img, x, ntop, steel[0])
        put(img, x, ntop + 1, steel[6] if x <= 11 else steel[5])
        for y in range(ntop + 2, nbot + 1):
            if x == 15:
                put(img, x, y, steel[0])
            elif x <= 8:
                put(img, x, y, steel[5])
            elif x <= 11:
                put(img, x, y, steel[4])
            else:
                put(img, x, y, steel[3] if y < nbot else steel[2])
        put(img, x, nbot + 1, steel[0])

    # Rivets anchoring open heel cup to footplate
    for rx in (8, 11, 13):
        ry = yb_map[rx] + 1
        put(img, rx, ry, steel[5])
        put(img, rx, ry + 1, steel[1])

    # 5. Two thick copper straps arching across the broad footplate
    def draw_copper_strap(x_top_c, x_bot_c):
        y_far = yt_map[int(round(x_top_c))] - 1
        y_near = yb_map[int(round(x_bot_c))]
        span_y = max(1, y_near - y_far)
        for y in range(y_far, y_near + 1):
            t = (y - y_far) / span_y
            xc = x_top_c + (x_bot_c - x_top_c) * t - 0.55 * math.sin(t * math.pi)
            xl = int(round(xc - 2.0))
            xr = xl + 4

            # Cast 1px contact shadow onto right iron footplate surface
            if y_far + 1 < y < y_near:
                put(img, xr + 1, y, steel[1])

            if y == y_far:
                hline(img, xl, xr, y, copper[0])
            elif y == y_near:
                put(img, xl, y, copper[0])
                put(img, xl + 1, y, copper[7])
                put(img, xl + 2, y, copper[7])
                put(img, xl + 3, y, copper[6])
                put(img, xr, y, copper[0])
            else:
                put(img, xl, y, copper[0])
                put(img, xl + 1, y, copper[7] if t < 0.6 else copper[6])
                put(img, xl + 2, y, copper[6] if t < 0.5 else copper[5])
                put(img, xl + 3, y, copper[5] if t < 0.35 else (copper[4] if t < 0.8 else copper[3]))
                put(img, xr, y, copper[0])

        # Vertical front buckle/rivet flange wrapping down the front thickness slab
        xl_b = int(round(x_bot_c - 2.0))
        xr_b = xl_b + 4
        put(img, xl_b, y_near + 1, copper[0])
        put(img, xl_b + 1, y_near + 1, copper[4])
        put(img, xl_b + 2, y_near + 1, copper[7])
        put(img, xl_b + 3, y_near + 1, copper[3])
        put(img, xr_b, y_near + 1, copper[0])

        put(img, xl_b, y_near + 2, copper[0])
        put(img, xl_b + 1, y_near + 2, copper[3])
        put(img, xl_b + 2, y_near + 2, copper[2])
        put(img, xl_b + 3, y_near + 2, copper[2])
        put(img, xr_b, y_near + 2, copper[0])

        hline(img, xl_b, xr_b, y_near + 3, copper[0])

    draw_copper_strap(22.0, 19.5)
    draw_copper_strap(30.0, 27.0)

    # 6. Foreground solid iron wheels (Wheel 1: Rear-Near & Wheel 3: Front-Near)
    draw_solid_iron_wheel(img, 12.0, 23.0, 4.8, kuro, steel)
    draw_solid_iron_wheel(img, 33.0, 25.0, 4.8, kuro, steel)

    return img


def build_copper_hip_flask_crate():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    copper = PAL["aka"]
    brass = PAL["yellow"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # Ground contact shadow under the low crate
    hline(img, 2, 29, 29, pav[0])
    hline(img, 4, 27, 29, ink[0])
    hline(img, 3, 28, 30, pav[1])
    hline(img, 5, 26, 30, pav[0])

    # 1. Low slatted crate back wall & dark interior (3/4 top-down opening y=10..15)
    hline(img, 2, 29, 10, cedar[0])
    for x in range(3, 29):
        put(img, x, 11, cedar[5] if x < 18 else cedar[4])
    for y in range(12, 16):
        hline(img, 3, 28, y, cedar[2] if y < 14 else cedar[1])
    hline(img, 3, 28, 16, wood[0])
    for y in range(17, 28):
        hline(img, 3, 28, y, wood[0] if y % 3 == 0 else wood[1])

    # 3/4 Left & Right crate side-wall top rails (x=2..4 and x=27..29, y=10..15)
    for y in range(10, 16):
        put(img, 2, y, cedar[0])
        put(img, 3, y, cedar[6] if y < 14 else cedar[5])
        put(img, 4, y, cedar[0])

        put(img, 27, y, cedar[0])
        put(img, 28, y, cedar[4] if y < 14 else cedar[3])
        put(img, 29, y, cedar[0])

    # 2. Three broad copper hip flasks standing in a row (x0 = 4, 12, 20; width 8 px each)
    def draw_copper_flask(x0):
        # Curved shoulders & 3/4 domed shoulder top plane (y=7..10)
        hline(img, x0 + 2, x0 + 5, 7, copper[0])

        put(img, x0 + 1, 8, copper[0])
        put(img, x0 + 2, 8, copper[7])
        put(img, x0 + 3, 8, copper[6])
        put(img, x0 + 4, 8, copper[5])
        put(img, x0 + 5, 8, copper[4])
        put(img, x0 + 6, 8, copper[0])

        put(img, x0, 9, copper[0])
        put(img, x0 + 1, 9, copper[6])
        put(img, x0 + 2, 9, copper[7])
        put(img, x0 + 3, 9, copper[7])
        put(img, x0 + 4, 9, copper[6])
        put(img, x0 + 5, 9, copper[5])
        put(img, x0 + 6, 9, copper[3])
        put(img, x0 + 7, 9, copper[0])

        put(img, x0, 10, copper[0])
        put(img, x0 + 1, 10, copper[6])
        put(img, x0 + 2, 10, copper[7])
        put(img, x0 + 3, 10, copper[6])
        put(img, x0 + 4, 10, copper[5])
        put(img, x0 + 5, 10, copper[4])
        put(img, x0 + 6, 10, copper[3])
        put(img, x0 + 7, 10, copper[0])

        # Broad curved copper front body descending inside crate (y=11..26)
        for y in range(11, 27):
            put(img, x0, y, copper[0])
            put(img, x0 + 7, y, copper[0])
            put(img, x0 + 1, y, copper[5] if y < 18 else copper[4])
            put(img, x0 + 2, y, copper[7] if y <= 13 else (copper[6] if y <= 20 else copper[5]))
            put(img, x0 + 3, y, copper[5] if y < 16 else (copper[4] if y <= 22 else copper[3]))
            put(img, x0 + 4, y, copper[4] if y < 15 else (copper[3] if y <= 21 else copper[2]))
            put(img, x0 + 5, y, copper[3] if y < 15 else copper[2])
            put(img, x0 + 6, y, copper[2] if y < 14 else copper[1])

        # Subtle embossed hip-flask shoulder seam & badge highlight on broad body
        put(img, x0 + 2, 14, copper[7])
        put(img, x0 + 3, 14, copper[6])
        put(img, x0 + 4, 14, copper[5])
        put(img, x0 + 3, 17, copper[5])
        put(img, x0 + 4, 17, copper[2])

        # Offset screw cap perched on the right half of the curved shoulder (x0+3..x0+6, y=3..7)
        hline(img, x0 + 4, x0 + 5, 3, brass[0])

        put(img, x0 + 3, 4, brass[0])
        put(img, x0 + 4, 4, brass[5])
        put(img, x0 + 5, 4, brass[4])
        put(img, x0 + 6, 4, brass[0])

        put(img, x0 + 3, 5, brass[0])
        put(img, x0 + 4, 5, brass[5])
        put(img, x0 + 5, 5, brass[3])
        put(img, x0 + 6, 5, brass[0])

        put(img, x0 + 3, 6, brass[0])
        put(img, x0 + 4, 6, brass[4])
        put(img, x0 + 5, 6, brass[2])
        put(img, x0 + 6, 6, brass[0])

        # Short copper neck collar joining offset cap into right shoulder
        put(img, x0 + 3, 7, copper[0])
        put(img, x0 + 4, 7, copper[5])
        put(img, x0 + 5, 7, copper[2])
        put(img, x0 + 6, 7, copper[0])
        put(img, x0 + 4, 8, copper[4])
        put(img, x0 + 5, 8, copper[2])

    for fx in (4, 12, 20):
        draw_copper_flask(fx)

    # 3. Low slatted crate cutaway front wall (drawn over lower halves of flasks, y=15..28)
    # Upper front wing rails on left (x=2..7) and right (x=24..29), y=15..19
    put(img, 2, 15, cedar[0])
    hline(img, 3, 6, 15, cedar[6])
    put(img, 7, 15, cedar[0])

    put(img, 24, 15, cedar[0])
    hline(img, 25, 28, 15, cedar[5])
    put(img, 29, 15, cedar[0])

    for y in (16, 17):
        put(img, 2, y, cedar[0])
        put(img, 3, y, cedar[5])
        hline(img, 4, 6, y, cedar[4])
        put(img, 7, y, cedar[0])

        put(img, 24, y, cedar[0])
        put(img, 25, y, cedar[5])  # Left-facing cutout inner board thickness catching top-left light
        hline(img, 26, 27, y, cedar[3])
        put(img, 28, y, cedar[2])
        put(img, 29, y, cedar[0])

    # Chamfered cutaway corner step at y=18..19
    for y in (18, 19):
        c_wing_l = cedar[4] if y == 18 else cedar[2]
        c_wing_r = cedar[3] if y == 18 else cedar[2]
        put(img, 2, y, cedar[0])
        put(img, 3, y, cedar[4] if y == 18 else cedar[2])
        hline(img, 4, 7, y, c_wing_l)
        put(img, 8, y, cedar[0])

        put(img, 23, y, cedar[0])
        put(img, 24, y, cedar[5])
        hline(img, 25, 28, y, c_wing_r)
        put(img, 29, y, cedar[0])

    # Row y=20: wing slat gaps (showing copper flasks at x=5..7 & x=24..26) + cutaway sill back outline
    put(img, 2, 20, cedar[0])
    put(img, 3, 20, cedar[3])
    put(img, 4, 20, cedar[0])
    for x in range(5, 8):
        put(img, x, 20, copper[3] if x < 7 else copper[2])
    hline(img, 8, 23, 20, cedar[0])
    for x in range(24, 27):
        put(img, x, 20, copper[2] if x < 26 else copper[1])
    put(img, 27, 20, cedar[0])
    put(img, 28, 20, cedar[2])
    put(img, 29, 20, cedar[0])

    # Row y=21..23: full-width middle horizontal slat with 3/4 lit cutaway sill ledge at y=21
    put(img, 2, 21, cedar[0])
    hline(img, 3, 7, 21, cedar[5])
    hline(img, 8, 16, 21, cedar[6])
    hline(img, 17, 23, 21, cedar[5])
    hline(img, 24, 28, 21, cedar[4])
    put(img, 29, 21, cedar[0])

    put(img, 2, 22, cedar[0])
    hline(img, 3, 17, 22, cedar[4])
    hline(img, 18, 26, 22, cedar[3])
    hline(img, 27, 28, 22, cedar[2])
    put(img, 29, 22, cedar[0])

    put(img, 2, 23, cedar[0])
    hline(img, 3, 18, 23, cedar[2])
    hline(img, 19, 28, 23, cedar[1])
    put(img, 29, 23, cedar[0])

    # Row y=24: full-width horizontal slat gap revealing the 3 copper flasks standing inside!
    put(img, 2, 24, cedar[0])
    put(img, 3, 24, cedar[3])
    put(img, 4, 24, cedar[0])
    for fx in (4, 12, 20):
        for dx, shade in enumerate([0, 3, 4, 3, 2, 2, 1, 0]):
            xx = fx + dx
            if 5 <= xx <= 26:
                put(img, xx, 24, copper[shade])
    put(img, 27, 24, cedar[0])
    put(img, 28, 24, cedar[2])
    put(img, 29, 24, cedar[0])

    # Rows y=25..28: bottom full-width horizontal wooden slat & corner nails
    put(img, 2, 25, cedar[0])
    hline(img, 3, 18, 25, cedar[5])
    hline(img, 19, 28, 25, cedar[4])
    put(img, 29, 25, cedar[0])

    put(img, 2, 26, cedar[0])
    hline(img, 3, 16, 26, cedar[4])
    hline(img, 17, 26, 26, cedar[3])
    hline(img, 27, 28, 26, cedar[2])
    put(img, 29, 26, cedar[0])
    # Wood grain streaks & corner slat nails
    hline(img, 8, 13, 26, cedar[3])
    hline(img, 20, 24, 26, cedar[2])
    for nx, ny in [(3, 17), (28, 17), (3, 22), (28, 22), (3, 26), (28, 26)]:
        put(img, nx, ny, cedar[1])

    put(img, 2, 27, cedar[0])
    hline(img, 3, 16, 27, cedar[2])
    hline(img, 17, 28, 27, cedar[1])
    put(img, 29, 27, cedar[0])

    hline(img, 2, 29, 28, cedar[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-giant-brass-padlock-keyplate", (32, 32), build_giant_brass_padlock_keyplate()),
        ("fa-iron-roller-skate", (48, 32), build_iron_roller_skate()),
        ("fa-copper-hip-flask-crate", (32, 32), build_copper_hip_flask_crate()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()