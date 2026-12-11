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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}
TRANSPARENT = (0, 0, 0, 0)


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def build_diver_suit_roll():
    """32x32: Ochre canvas diving suit folded into a squat roll, thick brass neck ring
    tilted upward, and two broad cuffs tucked across the front."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    ochre = PAL["floorwood"]  # 0..5 warm ochre canvas
    cuff = PAL["cedar"]       # 0..6 heavy tan cuff trim
    rubber = PAL["kuro"]      # 0..4 dark vulcanized wrist seal
    brass = PAL["yellow"]     # 0..5 metallic brass
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the squat roll
    hline(img, 5, 27, 28, asphalt[1])
    hline(img, 7, 26, 28, ink[0])
    hline(img, 6, 27, 29, asphalt[0])
    hline(img, 8, 25, 29, ink[0])
    hline(img, 10, 23, 30, asphalt[1])

    # 2. Squat rolled ochre canvas body scanlines (top plane y=8..15, front roll y=16..27)
    roll_spans = {
        8: (7, 24),
        9: (6, 25),
        10: (5, 26),
        11: (4, 27),
        12: (3, 28),
        13: (3, 28),
        14: (2, 29),
        15: (2, 29),
        16: (2, 29),
        17: (2, 29),
        18: (2, 29),
        19: (2, 29),
        20: (2, 29),
        21: (2, 29),
        22: (2, 29),
        23: (2, 29),
        24: (3, 29),
        25: (3, 28),
        26: (4, 27),
        27: (7, 25),
    }

    for y, (xl, xr) in roll_spans.items():
        for x in range(xl, xr + 1):
            # Top plane (shoulders & folded upper torso): y = 8..15
            if y <= 15:
                if x < 12 and y <= 13:
                    col = ochre[5] if (x <= 9 and y <= 12) else ochre[4]
                elif x < 19:
                    col = ochre[4]
                elif x < 24:
                    col = ochre[3]
                else:
                    col = ochre[2]
            # Lower front face of the squat folded bolster: y = 16..27
            else:
                if y <= 18:
                    col = ochre[4] if x < 15 else (ochre[3] if x < 24 else ochre[2])
                elif y <= 23:
                    col = ochre[3] if x < 17 else (ochre[2] if x < 25 else ochre[1])
                elif y == 24:
                    # Lower rolled bolster catches top-left bounce above bottom shadow
                    col = ochre[4] if 6 <= x <= 14 else (ochre[3] if x <= 21 else ochre[2])
                elif y == 25:
                    col = ochre[3] if x <= 15 else (ochre[2] if x <= 23 else ochre[1])
                else:
                    col = ochre[1]
            px(img, x, y, col)

    # Outer outline of the ochre canvas roll in ochre[0]
    for y, (xl, xr) in roll_spans.items():
        for x in range(xl, xr + 1):
            is_edge = (
                x == xl
                or x == xr
                or (y - 1 not in roll_spans)
                or (x < roll_spans[y - 1][0] or x > roll_spans[y - 1][1])
                or (y + 1 not in roll_spans)
                or (x < roll_spans[y + 1][0] or x > roll_spans[y + 1][1])
            )
            if is_edge:
                px(img, x, y, ochre[0])

    # Top-front crease and rolled spiral fold lines on left/right ends
    hline(img, 5, 13, 15, ochre[3])
    hline(img, 14, 26, 15, ochre[2])
    # Rolled spiral creases on left end (x=3..6)
    px(img, 4, 17, ochre[2])
    px(img, 5, 16, ochre[2])
    vline(img, 4, 18, 22, ochre[2])
    px(img, 5, 23, ochre[1])
    px(img, 6, 24, ochre[1])
    vline(img, 5, 18, 21, ochre[4])
    # Rolled spiral creases on right end (x=25..28)
    px(img, 27, 17, ochre[1])
    vline(img, 27, 18, 23, ochre[1])
    px(img, 26, 24, ochre[1])
    vline(img, 26, 18, 22, ochre[2])

    # Reinforced canvas corselet bib / shoulder yoke around neck ring (y=9..14)
    for x in range(7, 25):
        yb = 14 if 10 <= x <= 21 else 13
        px(img, x, yb, ochre[1])
        if x <= 17:
            px(img, x, yb - 1, ochre[5] if x <= 12 else ochre[4])

    # Sleeve folds sweeping from left & right shoulders toward the front cuffs
    # Left sleeve fold (x=3..8, y=13..21)
    hline(img, 4, 7, 14, ochre[5])
    hline(img, 3, 7, 15, ochre[4])
    hline(img, 4, 7, 21, ochre[1])
    # Right sleeve fold (x=23..28, y=14..22)
    hline(img, 24, 27, 15, ochre[3])
    hline(img, 24, 27, 22, ochre[1])

    # Central vertical tuck pocket where both broad cuffs tuck into the canvas pleat
    rect(img, 14, 16, 17, 23, ochre[1])
    vline(img, 15, 16, 23, ochre[0])
    vline(img, 16, 16, 22, ochre[2])

    # 3. Two broad cuffs tucked across the front
    # Broad Cuff #1 (left-front: x=7..14, y=16..22, 8px wide x 7px broad)
    # Dark vulcanized rubber wrist mouth peeking at x=14..15 tucking into center fold
    vline(img, 14, 17, 21, rubber[1])
    vline(img, 15, 17, 21, rubber[0])
    px(img, 14, 17, rubber[3])
    px(img, 14, 18, rubber[2])

    rect(img, 7, 16, 13, 22, cuff[4])
    # Cuff #1 outline
    hline(img, 7, 13, 16, cuff[0])
    hline(img, 7, 13, 22, cuff[0])
    vline(img, 7, 16, 22, cuff[0])
    vline(img, 13, 16, 22, cuff[1])
    # Cuff #1 3/4 top plane & ribbed volume
    hline(img, 8, 12, 17, cuff[6])
    hline(img, 8, 12, 18, cuff[5])
    hline(img, 8, 12, 19, cuff[4])
    hline(img, 8, 12, 20, cuff[3])
    hline(img, 8, 12, 21, cuff[2])
    # Vertical cuff rib seam & brass wrist-strap stud
    vline(img, 10, 17, 21, cuff[2])
    vline(img, 11, 17, 20, cuff[5])
    vline(img, 8, 18, 20, brass[2])
    px(img, 8, 18, brass[4])
    # Drop shadow under Cuff #1 onto lower canvas bolster
    hline(img, 7, 14, 23, ochre[1])

    # Broad Cuff #2 (right-front: x=17..24, y=17..23, 8px wide x 7px broad)
    # Dark vulcanized rubber wrist mouth at x=16..17 tucking into center fold
    vline(img, 16, 18, 22, rubber[0])
    vline(img, 17, 18, 22, rubber[2])
    px(img, 17, 18, rubber[3])

    rect(img, 18, 17, 24, 23, cuff[3])
    # Cuff #2 outline
    hline(img, 18, 24, 17, cuff[0])
    hline(img, 18, 24, 23, cuff[0])
    vline(img, 24, 17, 23, cuff[0])
    vline(img, 18, 17, 23, cuff[1])
    # Cuff #2 3/4 top plane & ribbed volume (slightly darker on right side)
    hline(img, 19, 23, 18, cuff[5])
    hline(img, 19, 23, 19, cuff[4])
    hline(img, 19, 23, 20, cuff[3])
    hline(img, 19, 23, 21, cuff[2])
    hline(img, 19, 23, 22, cuff[1])
    # Vertical cuff rib seam & brass wrist-strap stud
    vline(img, 21, 18, 22, cuff[1])
    vline(img, 20, 18, 21, cuff[4])
    vline(img, 23, 19, 21, brass[1])
    px(img, 23, 19, brass[3])
    # Drop shadow under Cuff #2 onto lower canvas bolster
    hline(img, 17, 24, 24, ochre[1])

    # Lower bolster crease detail
    hline(img, 11, 20, 25, ochre[2])
    px(img, 15, 24, ochre[2])
    px(img, 16, 25, ochre[1])

    # 4. Thick brass neck ring tilted upward (x=8..23, y=3..12)
    # Cylindrical thick brass collar wall below the tilted top flange (y=8..12)
    collar_spans = {
        8: (8, 23),
        9: (8, 23),
        10: (9, 22),
        11: (10, 21),
        12: (12, 19),
    }
    for y, (xl, xr) in collar_spans.items():
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 12 or (y == 11 and x in (10, 11, 20, 21)) or (y == 10 and x in (9, 22)):
                col = brass[0]
            elif x <= 11:
                col = brass[3]
            elif x <= 13:
                col = brass[4]  # metallic cylinder reflection on left-front
            elif x <= 16:
                col = brass[3]
            elif x <= 19:
                col = brass[2]
            else:
                col = brass[1]
            px(img, x, y, col)

    # Shadow of brass collar onto ochre yoke
    hline(img, 11, 20, 13, ochre[1])

    # Tilted top brass flange ellipse (center=(15.5, 6.5), rx=7.6, ry=3.6 -> x=8..23, y=3..10)
    flange_pts = set()
    for y in range(3, 11):
        for x in range(8, 24):
            dx = (x - 15.5) / 7.7
            dy = (y - 6.5) / 3.7
            if dx * dx + dy * dy <= 1.0:
                flange_pts.add((x, y))

    for (x, y) in flange_pts:
        is_outer = any(
            (x + ox, y + oy) not in flange_pts
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outer:
            # Keep bottom boundary crisp dark brass separating top flange from thick collar wall
            if y >= 8:
                col = brass[1] if 11 <= x <= 16 else brass[0]
            else:
                col = brass[0]
        else:
            if x <= 13 and y <= 6:
                col = brass[5] if (x <= 12 and y <= 5) else brass[4]
            elif x <= 17 and y <= 7:
                col = brass[4]
            elif x <= 19:
                col = brass[3]
            else:
                col = brass[2]
        px(img, x, y, col)

    # Dark neck opening tilted upward inside the brass flange (x=11..20, y=5..8)
    hole_spans = {
        5: (12, 19),
        6: (11, 20),
        7: (11, 20),
        8: (13, 18),
    }
    for y, (xl, xr) in hole_spans.items():
        for x in range(xl, xr + 1):
            if y == 5:
                # Inner back wall of thick brass neck ring catching light on right
                col = brass[1] if x <= 15 else brass[2]
            elif y == 8:
                col = brass[0]
            else:
                if x == xl or x == xr:
                    col = brass[0]
                elif x <= 16 and y == 6:
                    col = ink[0]
                elif x <= 15:
                    col = ink[0]
                else:
                    col = ink[1] if y == 6 else ochre[0]
            px(img, x, y, col)

    # 6 bolted corselet studs around the brass neck ring flange
    studs = [
        (9, 6, brass[5]),
        (12, 4, brass[5]),
        (19, 4, brass[4]),
        (22, 6, brass[3]),
        (12, 9, brass[4]),
        (19, 9, brass[3]),
    ]
    for sx, sy, scol in studs:
        px(img, sx, sy, scol)

    return img


def build_quay_braided_rope_mat():
    """32x16: Thick tan rope mat lying flat in three interlocking oval lobes,
    with open ground visible through each loop and a dark tarred edge nearest the viewer."""
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    rope = PAL["cedar"]      # 0..6 braided tan rope
    tar = PAL["darkwood"]    # 0..4 dark pitch/tar
    asphalt = PAL["asphalt"] # 0..2 tar sheen & shadow
    ink = PAL["ink"]

    # Define 3 interlocking oval rings: (cx, cy, rx_out, ry_out, rx_in, ry_in)
    lobes = [
        (6.5, 6.2, 5.7, 4.5, 2.55, 1.95),   # Left lobe: x=1..12, open hole around x=5..8
        (15.5, 5.9, 6.4, 4.9, 3.05, 2.25),  # Center lobe: x=9..22, open hole around x=13..18
        (24.5, 6.2, 5.7, 4.5, 2.55, 1.95),  # Right lobe: x=19..30, open hole around x=23..26
    ]

    lobe_sets = []
    for cx, cy, rxo, ryo, rxi, ryi in lobes:
        pts = set()
        for y in range(1, 13):
            for x in range(1, 31):
                do = ((x - cx) / rxo) ** 2 + ((y - cy) / ryo) ** 2
                di = ((x - cx) / rxi) ** 2 + ((y - cy) / ryi) ** 2
                if do <= 1.0 and di >= 1.0:
                    pts.add((x, y))
        lobe_sets.append(pts)

    top_union = lobe_sets[0] | lobe_sets[1] | lobe_sets[2]

    # Extrude downward for 3/4 thickness:
    # - Outer front edge nearest viewer (y >= 7) gets 2px vertical tarred thickness (+1, +2)
    # - Inner upper hole rim (y <= 6) gets 1px dark inner rope thickness (+1) so open ground remains clear
    front_tar_wall = set()
    inner_back_wall = set()
    shadow_pts = set()

    for (x, y) in top_union:
        if y >= 7:
            for dy in (1, 2):
                ny = y + dy
                if ny <= 13 and (x, ny) not in top_union:
                    front_tar_wall.add((x, ny))
            sy = y + 3
            if sy <= 14 and (x, sy) not in top_union:
                shadow_pts.add((x, sy))
        else:
            ny = y + 1
            if (x, ny) not in top_union:
                inner_back_wall.add((x, ny))

    # 1. Draw contact shadow nearest viewer (bottom edge)
    for (x, y) in shadow_pts:
        if (x, y) not in front_tar_wall and (x, y) not in inner_back_wall:
            col = ink[0] if 4 <= x <= 27 else asphalt[0]
            px(img, x, y, col)

    # 2. Draw inner vertical rope walls bordering the top of the 3 open ground loops
    for (x, y) in inner_back_wall:
        if (x, y) not in front_tar_wall:
            px(img, x, y, rope[0] if y <= 4 else rope[1])

    # 3. Draw braided tan top plane for each lobe with directional braid twists
    def shade_rope_pixel(lobe_idx, x, y):
        cx, cy, rxo, ryo, rxi, ryi = lobes[lobe_idx]
        # Angle around the oval for diagonal braided plies
        ang = math.atan2((y - cy) / ryo, (x - cx) / rxo)
        r_norm = math.sqrt(((x - cx) / rxo) ** 2 + ((y - cy) / ryo) ** 2)
        twist = math.sin(ang * 10.0 + r_norm * 5.5)

        # Top-left directional lighting across the 32x16 mat and local strand curvature
        light = 0.0
        if y < cy:
            light += 0.55
        if x < cx:
            light += 0.35
        if x < 16:
            light += 0.2
        if twist > 0.35:
            light += 0.75
        elif twist < -0.45:
            light -= 0.75

        if light >= 1.25:
            return rope[6]
        elif light >= 0.75:
            return rope[5]
        elif light >= 0.15:
            return rope[4]
        elif light >= -0.35:
            return rope[3]
        else:
            return rope[2]

    # Render base lobes then apply over/under interlocking crossings
    for idx in (0, 2, 1):
        for (x, y) in lobe_sets[idx]:
            px(img, x, y, shade_rope_pixel(idx, x, y))

    # Over-and-under interlocking crossings:
    # Left/Center crossing (x=9..12): Left lobe passes OVER Center at top (y<=6), Center OVER Left at bottom (y>=7)
    for (x, y) in lobe_sets[0] & lobe_sets[1]:
        if y <= 6:
            px(img, x, y, shade_rope_pixel(0, x, y))
            if (x + 1, y) in lobe_sets[1] and (x + 1, y) not in lobe_sets[0]:
                px(img, x + 1, y, rope[0])
        else:
            px(img, x, y, shade_rope_pixel(1, x, y))
            if (x - 1, y) in lobe_sets[0] and (x - 1, y) not in lobe_sets[1]:
                px(img, x - 1, y, rope[0])

    # Center/Right crossing (x=19..22): Right lobe passes OVER Center at top (y<=6), Center OVER Right at bottom (y>=7)
    for (x, y) in lobe_sets[1] & lobe_sets[2]:
        if y <= 6:
            px(img, x, y, shade_rope_pixel(2, x, y))
            if (x - 1, y) in lobe_sets[1] and (x - 1, y) not in lobe_sets[2]:
                px(img, x - 1, y, rope[0])
        else:
            px(img, x, y, shade_rope_pixel(1, x, y))
            if (x + 1, y) in lobe_sets[2] and (x + 1, y) not in lobe_sets[1]:
                px(img, x + 1, y, rope[0])

    # Material-specific dark rope outline on top & inner hole edges of top_union
    all_mat = top_union | front_tar_wall | inner_back_wall
    for (x, y) in top_union:
        is_top_or_side_border = any(
            (x + ox, y + oy) not in all_mat
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        # Inner hole lower boundary (bordering transparent hole above y>=8)
        borders_hole_above = (y >= 8) and ((x, y - 1) not in all_mat)
        if is_top_or_side_border or borders_hole_above:
            px(img, x, y, rope[0])

    # 4. Dark tarred edge nearest the viewer (front extruded wall + creeping tar stain on lower front rim)
    for (x, y) in top_union:
        if y >= 9 and ((x, y + 1) in front_tar_wall):
            # Tar creeping onto lower front lip of rope nearest viewer
            px(img, x, y, tar[3] if (x + y) % 3 == 0 else (tar[2] if x < 20 else tar[1]))

    for (x, y) in front_tar_wall:
        is_bottom_tar = (x, y + 1) not in front_tar_wall
        if is_bottom_tar or x in (1, 30):
            col = tar[0]
        else:
            # Pitch-coated rope strand texture with subtle oily tar highlights
            if (x % 3 == 1) and x < 23:
                col = asphalt[2] if x < 14 else tar[3]
            elif (x % 2 == 0):
                col = tar[2]
            else:
                col = tar[1]
        px(img, x, y, col)

    # Verify all 3 loops retain clear open ground (alpha == 0) in their centers
    for hx, hy in ((6, 7), (15, 6), (25, 7)):
        if img.getpixel((hx, hy))[3] != 0:
            raise AssertionError(f"Loop hole at ({hx}, {hy}) must be transparent open ground")

    return img


def build_ferry_ticket_drum():
    """32x32: Blue octagonal ticket drum resting sideways in a white wooden fork,
    with a brass slot across the upper facet and a chunky crank on the near end."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    blue = PAL["blue"]        # 0..5 blue octagonal drum
    white = PAL["white"]      # 0..6 white wooden fork
    brass = PAL["yellow"]     # 0..5 brass slot & corner rivets
    steel = PAL["steel"]      # 0..6 axle hub, crank arm & rollers
    wood = PAL["wood"]        # 0..6 chunky crank handle
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Ground contact shadow beneath the white wooden fork base
    hline(img, 7, 24, 29, pave[0])
    hline(img, 9, 23, 29, ink[0])
    hline(img, 10, 22, 30, pave[0])

    # 2. White wooden fork (3/4 top planes on both prongs + base flanges, front Y/U cradle)
    # Left prong receding 3/4 top plane (x=2..6, y=9..12)
    hline(img, 2, 6, 9, white[0])
    for y in (10, 11, 12):
        px(img, 2, y, white[0])
        px(img, 3, y, white[6])
        px(img, 4, y, white[6] if y == 12 else white[5])
        px(img, 5, y, white[5])
        px(img, 6, y, white[0])

    # Right prong receding 3/4 top plane (x=25..29, y=9..12)
    hline(img, 25, 29, 9, white[0])
    for y in (10, 11, 12):
        px(img, 25, y, white[0])
        px(img, 26, y, white[5])
        px(img, 27, y, white[5] if y == 12 else white[4])
        px(img, 28, y, white[4])
        px(img, 29, y, white[0])

    # Left prong vertical front face (x=2..6, y=13..19)
    for y in range(13, 20):
        px(img, 2, y, white[0])
        px(img, 3, y, white[5])
        px(img, 4, y, white[4])
        px(img, 5, y, white[3])
        px(img, 6, y, white[0])

    # Right prong vertical front face (x=25..29, y=13..19)
    for y in range(13, 20):
        px(img, 25, y, white[0])
        px(img, 26, y, white[3])
        px(img, 27, y, white[2])
        px(img, 28, y, white[1])
        px(img, 29, y, white[0])

    # Diagonal lower-left & lower-right fork cradle arms (y=20..24) hugging the octagon
    for step in range(5):
        y = 20 + step
        # Left diagonal arm: xl..xr
        xl = 3 + step
        xr = 7 + step
        px(img, xl, y, white[0])
        px(img, xl + 1, y, white[5] if step < 3 else white[4])
        px(img, xl + 2, y, white[4] if step < 3 else white[3])
        px(img, xl + 3, y, white[3])
        px(img, xr, y, white[0])

        # Right diagonal arm: rxl..rxr
        rxl = 24 - step
        rxr = 28 - step
        px(img, rxl, y, white[0])
        px(img, rxl + 1, y, white[3])
        px(img, rxl + 2, y, white[2])
        px(img, rxl + 3, y, white[1])
        px(img, rxr, y, white[0])

    # Central fork crotch saddle (y=25, x=8..23) & sturdy flanged base block (y=26..28, x=6..25)
    px(img, 8, 25, white[0])
    for x in range(9, 23):
        if 12 <= x <= 19:
            # Cast shadow directly under bottom facet of drum
            px(img, x, 25, white[1] if x <= 16 else white[0])
        else:
            px(img, x, 25, white[4] if x < 12 else white[2])
    px(img, 23, 25, white[0])

    # Base top flange shelf (y=26, x=6..25)
    px(img, 6, 26, white[0])
    hline(img, 7, 10, 26, white[6])
    hline(img, 11, 16, 26, white[4])
    hline(img, 17, 21, 26, white[3])
    hline(img, 22, 24, 26, white[4])
    px(img, 25, 26, white[0])

    # Base front vertical block (y=27, x=6..25) and bottom outline (y=28)
    px(img, 6, 27, white[0])
    hline(img, 7, 13, 27, white[4])
    hline(img, 14, 19, 27, white[3])
    hline(img, 20, 24, 27, white[2])
    px(img, 24, 27, white[1])
    px(img, 25, 27, white[0])
    hline(img, 6, 25, 28, white[0])

    # Small steel roller bearings nestled between fork prongs and drum
    for ry, sc in ((15, steel[5]), (16, steel[3]), (17, steel[1])):
        px(img, 6, ry, sc)
        px(img, 25, ry, sc)

    # 3. Blue octagonal ticket drum (x=7..24)
    # 3A. Three receding 3/4 top facets above front octagon (extruded 7px back: y=2..13)
    def y_front_top(x):
        if x < 12:
            return 9 + (12 - x)
        elif x <= 19:
            return 9
        else:
            return 9 + (x - 19)

    for x in range(7, 25):
        yft = y_front_top(x)
        ybt = yft - 7
        for y in range(ybt, yft):
            if y == ybt or x in (7, 24):
                col = blue[0]
            elif x < 12:
                # Upper-left angled facet (facing top-left light)
                col = blue[5] if (y == ybt + 1 or x == 11) else blue[4]
            elif x <= 19:
                # Upper horizontal facet (x=12..19, y=3..8)
                if x == 12:
                    col = blue[5]
                elif x == 19:
                    col = blue[2]
                else:
                    col = blue[4] if x <= 16 else blue[3]
            else:
                # Upper-right angled facet (shaded away from top-left light)
                if y == ybt + 3:
                    col = blue[1]  # subtle longitudinal stave seam
                else:
                    col = blue[2] if x <= 22 else blue[1]
            px(img, x, y, col)

    # Subtle stave seam on upper-left facet too
    for x in range(8, 12):
        px(img, x, y_front_top(x) - 4, blue[3])

    # 3B. Brass slot across the upper horizontal facet (x=13..18, y=4..7)
    px(img, 13, 4, brass[4])
    hline(img, 14, 16, 4, brass[5])
    px(img, 17, 4, brass[4])
    px(img, 18, 4, brass[2])

    px(img, 13, 5, brass[4])
    hline(img, 14, 17, 5, ink[0])  # dark ticket slot opening
    px(img, 18, 5, brass[2])

    px(img, 13, 6, brass[3])
    hline(img, 14, 16, 6, brass[3])
    px(img, 17, 6, brass[2])
    px(img, 18, 6, brass[1])

    hline(img, 13, 18, 7, brass[0])  # crisp dark brass bottom edge

    # 3C. Front octagonal face (near end: x=7..24, y=9..24)
    oct_spans = {
        9: (12, 19),
        10: (11, 20),
        11: (10, 21),
        12: (9, 22),
        13: (8, 23),
        14: (7, 24),
        15: (7, 24),
        16: (7, 24),
        17: (7, 24),
        18: (7, 24),
        19: (7, 24),
        20: (8, 23),
        21: (9, 22),
        22: (10, 21),
        23: (11, 20),
        24: (12, 19),
    }

    for y, (xl, xr) in oct_spans.items():
        for x in range(xl, xr + 1):
            # Front octagon top ridge highlight separating top plane from front face
            if y == y_front_top(x):
                col = blue[0] if x in (7, 24) else (blue[5] if x <= 18 else blue[3])
            # Outer boundary of front octagon
            elif x == xl or x == xr or y == 24:
                col = blue[0]
            else:
                # Distance inward from octagonal border for recessed panel framing
                d_edge = min(x - xl, xr - x, y - 9, 24 - y)
                if d_edge == 1:
                    col = blue[4] if (x + y <= 31) else blue[2]
                elif d_edge == 2:
                    # Recessed octagonal groove
                    col = blue[1] if (x + y <= 32) else blue[3]
                else:
                    # Inner octagonal panel with top-left to bottom-right gradient
                    s = x + y
                    if s <= 28:
                        col = blue[4]
                    elif s <= 35:
                        col = blue[3]
                    elif s <= 39:
                        col = blue[2]
                    else:
                        col = blue[1]
            px(img, x, y, col)

    # 8 brass corner rivets inside the 8 vertices of the near octagonal end
    rivets = [
        (12, 10, brass[5]),
        (19, 10, brass[4]),
        (23, 14, brass[3]),
        (23, 19, brass[2]),
        (19, 23, brass[2]),
        (12, 23, brass[3]),
        (8, 19, brass[4]),
        (8, 14, brass[5]),
    ]
    for rx, ry, rcol in rivets:
        px(img, rx, ry, rcol)

    # 4. Chunky crank on the near end (hub at center (15..16, 16..17), arm + thick wood grip)
    # Cast shadow on the blue drum face beneath crank arm & handle
    hline(img, 15, 18, 19, blue[1])
    hline(img, 17, 20, 20, blue[0])
    hline(img, 18, 22, 23, blue[0])

    # Central steel axle hub boss (x=14..17, y=15..18)
    rect(img, 14, 15, 17, 18, steel[0])
    px(img, 15, 16, steel[6])
    px(img, 16, 16, steel[4])
    px(img, 15, 17, steel[4])
    px(img, 16, 17, steel[2])

    # Sturdy steel crank arm angling down-right from hub to grip (x=16..20, y=17..20)
    hline(img, 17, 19, 17, steel[0])
    px(img, 17, 18, steel[5])
    px(img, 18, 18, steel[5])
    px(img, 19, 18, steel[3])
    px(img, 20, 18, steel[0])

    px(img, 17, 19, steel[0])
    px(img, 18, 19, steel[3])
    px(img, 19, 19, steel[4])
    px(img, 20, 19, steel[2])

    # Chunky turned wooden crank handle projecting forward in 3/4 view (x=19..24, y=19..23)
    rect(img, 19, 19, 24, 23, wood[0])
    # Handle 3/4 top highlight edge
    hline(img, 20, 22, 20, wood[6])
    px(img, 23, 20, brass[4])
    # Handle plump front barrel
    hline(img, 20, 22, 21, wood[5])
    px(img, 23, 21, brass[3])  # brass end washer cap
    hline(img, 20, 22, 22, wood[3])
    px(img, 20, 22, wood[4])
    px(img, 23, 22, brass[1])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-diver-suit-roll", (32, 32), build_diver_suit_roll()),
        ("fa-quay-braided-rope-mat", (32, 16), build_quay_braided_rope_mat()),
        ("fa-ferry-ticket-drum", (32, 32), build_ferry_ticket_drum()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()