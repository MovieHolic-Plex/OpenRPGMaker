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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def brass_shade(t):
    """Cylindrical shading index (1..5) across normalized horizontal coordinate t in [0, 1]."""
    if t < 0.14:
        return 3
    if t < 0.28:
        return 5
    if t < 0.46:
        return 4
    if t < 0.68:
        return 3
    if t < 0.85:
        return 2
    return 1


def draw_spyglass_parcel():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    brass = PAL["yellow"]
    navy = PAL["navy"]
    ink = PAL["ink"]
    shad = PAL["asphalt"]

    # 1. Contact shadow beneath flared navy foot (opaque dark shades, shifted slightly bottom-right)
    for y in range(42, 47):
        for x in range(3, 30):
            dx = (x - 16.2) / 13.2
            dy = (y - 43.8) / 2.8
            d = dx * dx + dy * dy
            if d <= 1.0:
                px(img, x, y, shad[0] if d < 0.68 else shad[1])

    # 2. Flared navy foot (y=34..45)
    # Flared skirt curve from top collar (w=20, x=6..25) out to wide base flange (w=26, x=3..28)
    foot_half = {
        35: 9.5,
        36: 9.5,
        37: 9.5,
        38: 10.5,
        39: 11.5,
        40: 12.5,
        41: 12.5,
        42: 12.5,
        43: 11.5,
        44: 9.5,
        45: 5.5,
    }
    for y, hw in foot_half.items():
        x_min = int(math.ceil(15.5 - hw))
        x_max = int(math.floor(15.5 + hw))
        for x in range(x_min, x_max + 1):
            t = (x - x_min) / max(1, (x_max - x_min))
            # Check perimeter for navy[0] outline
            is_edge = (x == x_min or x == x_max or y == 45)
            if y in (42, 43, 44):
                next_hw = foot_half.get(y + 1, -1)
                nx_min = int(math.ceil(15.5 - next_hw)) if next_hw > 0 else 99
                nx_max = int(math.floor(15.5 + next_hw)) if next_hw > 0 else -99
                if x < nx_min or x > nx_max:
                    is_edge = True
            if is_edge:
                px(img, x, y, navy[0])
            else:
                # Top-facing flared bell catches strong top-left highlight
                if y in (39, 40, 41) and 0.12 <= t <= 0.36:
                    c = navy[5]
                elif t < 0.20:
                    c = navy[4]
                elif t < 0.45:
                    c = navy[4] if y >= 39 else navy[3]
                elif t < 0.70:
                    c = navy[3] if y >= 40 else navy[2]
                elif t < 0.88:
                    c = navy[2]
                else:
                    c = navy[1]
                # Rolled base flange rim highlight
                if y == 43 and 0.22 <= t <= 0.50:
                    c = navy[4]
                px(img, x, y, c)

    # 3/4 elliptical top socket rim of the navy foot (y=34..37, x=6..25)
    for y in range(34, 38):
        for x in range(6, 26):
            dx = (x - 15.5) / 9.8
            dy = (y - 35.5) / 1.9
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d >= 0.74:
                    px(img, x, y, navy[0])
                else:
                    t = (x - 6) / 19.0
                    px(img, x, y, navy[5] if t < 0.35 else (navy[4] if t < 0.65 else navy[2]))

    # Brass anchor rivets on the flared navy foot
    for rx, ry in ((6, 42), (12, 44), (19, 44), (25, 42)):
        px(img, rx, ry, brass[4] if rx < 16 else brass[3])

    def draw_brass_tube_and_collar(x1, x2, y_top, y_bot, cx1, cx2, cy_mid):
        # Cylindrical body
        for y in range(y_top, y_bot + 1):
            # Curved 3/4 bottom seating into lower socket
            dx_norm = abs(x1 - 15.5)
            for x in range(x1, x2 + 1):
                u = (x - 15.5) / ((x2 - x1) / 2.0)
                curve_y = int(round((y_bot - 1.2) + 1.4 * math.sqrt(max(0.0, 1.0 - u * u))))
                if y > curve_y:
                    continue
                if x == x1 or x == x2 or y == curve_y:
                    px(img, x, y, brass[0])
                else:
                    t = (x - (x1 + 1)) / max(1.0, float(x2 - x1 - 2))
                    s = brass_shade(t)
                    if y == curve_y - 1 and s > 1:
                        s -= 1
                    px(img, x, y, brass[s])

        # Telescoping 3/4 top collar ring (annular top plane + raised knuckle band)
        if cx1 is not None:
            # Raised collar vertical band (cy_mid .. cy_mid + 2)
            for y in range(cy_mid, cy_mid + 3):
                for x in range(cx1, cx2 + 1):
                    u = (x - 15.5) / ((cx2 - cx1) / 2.0)
                    bot_edge = int(round((cy_mid + 1.2) + 1.2 * math.sqrt(max(0.0, 1.0 - u * u))))
                    if y > bot_edge:
                        continue
                    if x == cx1 or x == cx2 or y == bot_edge:
                        px(img, x, y, brass[0])
                    else:
                        t = (x - (cx1 + 1)) / max(1.0, float(cx2 - cx1 - 2))
                        px(img, x, y, brass[min(5, brass_shade(t))])

            # 3/4 elliptical top plane of collar
            rx = (cx2 - cx1) / 2.0 + 0.3
            for y in range(cy_mid - 2, cy_mid + 2):
                for x in range(cx1, cx2 + 1):
                    dx = (x - 15.5) / rx
                    dy = (y - (cy_mid - 0.3)) / 1.8
                    d = dx * dx + dy * dy
                    if d <= 1.0:
                        if d >= 0.76:
                            px(img, x, y, brass[0])
                        else:
                            t = (x - cx1) / max(1.0, float(cx2 - cx1))
                            c = brass[5] if t < 0.38 else (brass[4] if t < 0.72 else brass[3])
                            px(img, x, y, c)

    # 3. Three nested brass tubes rising from the navy foot
    # Tube 1 (lowest, widest: x=7..24, y=28..36) + Collar 1 (x=6..25, cy=27)
    draw_brass_tube_and_collar(7, 24, 27, 36, 6, 25, 27)
    # Subtle seam/rivet detail on Tube 1
    px(img, 10, 32, brass[5])
    px(img, 15, 33, brass[4])
    px(img, 20, 32, brass[2])

    # Tube 2 (middle: x=8..23, y=19..27) + Collar 2 (x=7..24, cy=19)
    draw_brass_tube_and_collar(8, 23, 19, 27, 7, 24, 19)
    # Subtle engraved parcel band on Tube 2
    for x in range(9, 23):
        t = (x - 9) / 13.0
        px(img, x, 23, navy[3] if t < 0.45 else (navy[2] if t < 0.78 else navy[1]))

    # Tube 3 (upper: x=9..22, y=10..19, no open top collar since covered by wide slanting rain cap)
    draw_brass_tube_and_collar(9, 22, 10, 19, None, None, None)

    # Under-cap cast shadow across top of Tube 3 (y=11..12)
    for x in range(10, 22):
        px(img, x, 11, brass[0])
        px(img, x, 12, brass[1] if x < 17 else brass[0])

    # 4. Dark horizontal mail slot on Tube 3 (y=13..15, x=10..21)
    hline(img, 10, 21, 13, brass[0])
    for y in (13, 14):
        px(img, 10, y, brass[0])
        px(img, 21, y, brass[0])
        for x in range(11, 21):
            px(img, x, y, ink[0] if (y == 13 or x < 19) else ink[1])
    # Gleaming protruding lower brass mail-slot chute lip (y=15)
    px(img, 10, 15, brass[0])
    px(img, 21, 15, brass[0])
    for x in range(11, 21):
        if x <= 14:
            c = brass[5]
        elif x <= 17:
            c = brass[4]
        elif x <= 19:
            c = brass[3]
        else:
            c = brass[2]
        px(img, x, 15, c)
    # Soft 1px shadow under the protruding mail-slot lip (y=16)
    for x in range(11, 21):
        px(img, x, 16, brass[2] if x <= 15 else brass[1])

    # 5. Wide slanting rain cap (y=1..11, x=3..28)
    # Back crown sits high at y=1..2; wide sloped hood pitches steeply forward-downward to y=11 over the mail slot
    for x in range(3, 29):
        dx = (x - 15.5) / 12.5
        y_top = int(round(2.0 + 5.6 * (dx * dx)))
        y_bot = int(round(11.2 - 2.6 * (dx * dx)))
        for y in range(y_top, y_bot + 1):
            if x in (3, 28) or y == y_top or y == y_bot:
                px(img, x, y, brass[0])
            elif y == y_bot - 1:
                # Rolled front visor rim catching top-left light
                if dx < -0.15:
                    px(img, x, y, brass[5])
                elif dx < 0.30:
                    px(img, x, y, brass[4])
                elif dx < 0.65:
                    px(img, x, y, brass[3])
                else:
                    px(img, x, y, brass[2])
            elif y == y_bot - 2:
                # Thin navy enamel trim stripe along the rain cap brim
                if dx < -0.20:
                    px(img, x, y, navy[4])
                elif dx < 0.25:
                    px(img, x, y, navy[3])
                elif dx < 0.65:
                    px(img, x, y, navy[2])
                else:
                    px(img, x, y, navy[1])
            else:
                # Broad slanted top plane of the rain cap lit from top-left
                slope_v = (y - y_top) / max(1.0, float(y_bot - y_top))
                light = -0.68 * dx - 0.28 * (slope_v - 0.4)
                if light > 0.34:
                    c = brass[5]
                elif light > 0.10:
                    c = brass[4]
                elif light > -0.16:
                    c = brass[3]
                elif light > -0.40:
                    c = brass[2]
                else:
                    c = brass[1]
                # Subtle radial pitched-hood panel seams fanning from back crown (15.5, 2)
                ang = math.atan2(y - 1.8, x - 15.5)
                if abs(ang - 2.38) < 0.07 or abs(ang - 1.57) < 0.055 or abs(ang - 0.76) < 0.07:
                    if c == brass[5]:
                        c = brass[4]
                    elif c == brass[4]:
                        c = brass[3]
                    elif c == brass[3]:
                        c = brass[2]
                px(img, x, y, c)

    # Small brass finial button on top-back peak of the rain cap (x=13..18, y=1..3)
    hline(img, 14, 17, 1, brass[0])
    px(img, 13, 2, brass[0])
    px(img, 14, 2, brass[5])
    px(img, 15, 2, brass[5])
    px(img, 16, 2, brass[4])
    px(img, 17, 2, brass[2])
    px(img, 18, 2, brass[0])
    hline(img, 14, 17, 3, brass[1])
    px(img, 14, 3, brass[3])
    px(img, 15, 3, brass[3])

    return img


def draw_shell_plate_stack():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    pink = PAL["pink"]
    straw = PAL["straw"]
    shad = PAL["asphalt"]

    # 1. Ground contact shadow under straw bed (y=13..15, x=3..29)
    hline(img, 5, 27, 14, shad[0])
    hline(img, 3, 29, 14, shad[1])
    hline(img, 6, 26, 14, shad[0])
    hline(img, 6, 26, 15, shad[1])
    hline(img, 9, 23, 15, shad[0])

    # 2. Bed of straw cradling the platters (x=1..30, y=5..15)
    # Base straw nest body
    for y in range(7, 15):
        span = {
            7: (4, 27),
            8: (2, 29),
            9: (2, 29),
            10: (1, 30),
            11: (2, 29),
            12: (1, 30),
            13: (2, 29),
            14: (4, 27),
        }[y]
        for x in range(span[0], span[1] + 1):
            is_border = (
                x == span[0]
                or x == span[1]
                or (y == 7 and (x <= 6 or x >= 25))
                or (y == 14)
            )
            if is_border:
                px(img, x, y, straw[0])
            else:
                # Woven criss-cross straw texture lit from top-left
                grain = (x * 3 + y * 5) % 4
                if x < 9:
                    idx = 5 if (y <= 9 and grain in (0, 1)) else (4 if grain != 3 else 2)
                elif x > 22:
                    idx = 4 if (y <= 9 and grain == 0) else (3 if grain in (1, 2) else 1)
                else:
                    idx = 4 if grain == 0 else (3 if grain == 1 else 2)
                px(img, x, y, straw[idx])

    # Distinct protruding straw stalks on left, right, and lower rim
    stalks = [
        # Left tufts (bright top-left light)
        [(1, 8, 0), (2, 8, 5), (3, 9, 4), (4, 9, 3), (2, 7, 0), (3, 8, 5)],
        [(1, 10, 0), (2, 10, 5), (3, 10, 4), (4, 11, 3)],
        [(1, 12, 0), (2, 12, 4), (3, 12, 3), (4, 13, 2), (2, 13, 0)],
        [(5, 6, 0), (6, 6, 5), (7, 7, 4)],
        # Right tufts (shaded slightly darker)
        [(26, 6, 0), (25, 6, 4), (24, 7, 3)],
        [(30, 8, 0), (29, 8, 4), (28, 9, 3), (27, 9, 2), (29, 7, 0)],
        [(30, 10, 0), (29, 10, 3), (28, 11, 2), (27, 11, 1)],
        [(30, 12, 0), (29, 12, 3), (28, 12, 2), (27, 13, 1), (29, 13, 0)],
        # Bottom peeking straw wisps
        [(7, 14, 4), (8, 14, 3), (8, 15, 0), (7, 15, 0)],
        [(13, 14, 4), (14, 14, 5), (15, 14, 3), (14, 15, 0)],
        [(20, 14, 3), (21, 14, 4), (22, 14, 2), (21, 15, 0)],
    ]
    for s in stalks:
        for sx, sy, si in s:
            px(img, sx, sy, straw[si])

    # 3. Four nested pink shell-shaped platters with four offset scalloped lips across the front
    # Gentle shell arch across width: outer lobes lift up by 1px
    def shell_arch(x):
        return -1 if (x <= 7 or x >= 23) else 0

    def is_lobe(x, dx):
        # 3px rounded scallop lobe + 1px cleft repeating every 4px
        return 1 if ((x - 4 - dx) % 4) in (0, 1, 2) else 0

    # Platters drawn bottom-to-top: (base_y, horizontal_offset_dx, x_left, x_right, brightness_bias)
    platters = [
        (12, 0, 4, 26, -1),   # Platter 4 (lowest)
        (10, 1, 5, 27, 0),    # Platter 3 (offset right)
        (8, -1, 3, 25, 0),    # Platter 2 (offset left)
        (6, 0, 4, 26, 1),     # Platter 1 (top platter)
    ]

    for idx_p, (base_y, dx, xl, xr, b_bias) in enumerate(platters):
        for x in range(xl - 1, xr + 2):
            arch = shell_arch(x)
            if x == xl - 1 or x == xr + 1:
                # Outer left/right edge outline of this platter's rim
                y_edge = base_y + arch
                px(img, x, y_edge, pink[0])
                px(img, x, y_edge + 1, pink[0])
                continue

            lb = is_lobe(x, dx)
            y_rim = base_y + arch + lb
            y_out = y_rim + 1

            # Fill upper recessed wall so stacked platters have zero gaps
            for y_fill in range(base_y + arch - 1, y_rim):
                px(img, x, y_fill, pink[2] if x < 18 else pink[1])

            # Lit scalloped lip pixel
            pos_in_lobe = (x - 4 - dx) % 4
            if lb == 0:
                # Scallop cleft notch
                lip_idx = 2 if x < 19 else 1
            else:
                # Convex 3px scallop lobe catching top-left light
                if x < 14:
                    lip_idx = 5 if pos_in_lobe in (0, 1) else 4
                elif x < 21:
                    lip_idx = 5 if pos_in_lobe == 1 else 4
                else:
                    lip_idx = 4 if pos_in_lobe == 0 else 3
                lip_idx = max(2, min(5, lip_idx + (0 if b_bias >= 0 else -1)))

            px(img, x, y_rim, pink[lip_idx])
            # Crisp self-colored underside outline separating each offset scalloped lip
            px(img, x, y_out, pink[0] if (idx_p == 0 or lb == 1 or x >= 17) else pink[1])

    # 4. Spreading shell fan on top of Platter 1 (y=1..6, fanning from hinge at y=1..2 out to x=4..26)
    fan_rows = {
        1: (12, 18),  # Back hinge crown
        2: (9, 21),   # Scallop hinge auricles (ears)
        3: (7, 23),
        4: (5, 25),
        5: (4, 26),
        6: (4, 26),
    }
    for y, (xl, xr) in fan_rows.items():
        for x in range(xl - 1, xr + 2):
            if y == 1 or x == xl - 1 or x == xr + 1:
                px(img, x, y, pink[0])
                continue
            if y == 2 and (x <= 10 or x >= 20):
                # Hinge ear outline/bevel
                px(img, x, y, pink[0] if (x == 9 or x == 21) else pink[4 if x < 15 else 3])
                continue

            # Project ray from back shell hinge (15.0, 1.3) to front scalloped edge (y=6.5)
            dy = max(0.6, y - 1.3)
            proj_x = 15.0 + (x - 15.0) * (5.2 / dy)
            # Grooves align with front clefts at x = 7, 11, 15, 19, 23
            dist_to_cleft = min(abs(proj_x - cx_c) for cx_c in (7.0, 11.0, 15.0, 19.0, 23.0))

            if y >= 3 and dist_to_cleft < 0.58:
                # Radiating fluted shell groove
                c_idx = 2 if x < 20 else 1
            else:
                # Convex radiating shell rib with top-left lighting and inner bowl concavity
                if y == 2:
                    c_idx = 4 if x <= 16 else 3
                elif x < 12:
                    c_idx = 5 if dist_to_cleft > 1.15 else 4
                elif x < 19:
                    c_idx = 4 if (y >= 4 or dist_to_cleft > 1.1) else 3
                else:
                    c_idx = 3 if dist_to_cleft > 1.0 else 2

            # Re-verify Platter 1 front cleft pixels at y=6 stay crisp
            if y == 6:
                lb1 = is_lobe(x, 0)
                arch1 = shell_arch(x)
                if 6 > 6 + arch1 + lb1:
                    continue
                if 6 == 6 + arch1 + lb1:
                    pos = (x - 4) % 4
                    c_idx = (5 if pos in (0, 1) else 4) if x < 19 else (4 if pos == 0 else 3)
                    if lb1 == 0:
                        c_idx = 2

            px(img, x, y, pink[c_idx])

    # Crisp dark outer corners where top fan meets side straw
    px(img, 4, 4, pink[0])
    px(img, 26, 4, pink[0])

    # Tiny foreground straw wisps at extreme lower corners (outside the 4 countable front lips)
    px(img, 3, 13, straw[4])
    px(img, 4, 14, straw[3])
    px(img, 27, 13, straw[3])
    px(img, 26, 14, straw[2])

    return img


def draw_barrel_stave_rocker():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    red = PAL["red"]
    wood = PAL["wood"]
    brass = PAL["yellow"]
    shad = PAL["asphalt"]

    # 1. Center-only ground contact shadow (y=14..15, x=10..21)
    # Leaving x=1..9 and x=22..30 completely clear underneath proves both ends tip clear of the ground
    hline(img, 10, 21, 15, shad[1])
    hline(img, 12, 19, 15, shad[0])
    px(img, 11, 14, shad[1])
    px(img, 12, 14, shad[0])
    px(img, 19, 14, shad[0])
    px(img, 20, 14, shad[1])

    # Rocker deck upward curve function (0 at center fulcrum, lifting up to 3px at extreme tips)
    def deck_lift(x):
        d = abs(x - 15.5)
        if d <= 3.0:
            return 0
        if d <= 6.5:
            return 1
        if d <= 12.0:
            return 2
        return 3

    # 2. Broad curved wooden runner underneath the center & mid-span (x=5..26)
    runner_bot = {
        5: 8,
        6: 10,
        7: 11,
        8: 12,
        9: 12,
        10: 13,
        11: 13,
        12: 14,
        13: 14,
        14: 14,
        15: 14,
        16: 14,
        17: 14,
        18: 14,
        19: 14,
        20: 13,
        21: 13,
        22: 12,
        23: 12,
        24: 11,
        25: 10,
        26: 8,
    }

    for x, yb in runner_bot.items():
        yt = 10 - deck_lift(x)
        for y in range(yt, yb + 1):
            is_outline = (
                x in (5, 26)
                or y == yb
                or (x == 6 and y >= 10)
                or (x == 25 and y >= 10)
            )
            if is_outline:
                px(img, x, y, wood[0])
            elif y == yt:
                # Protruding 3/4 top cradle ledge showing the breadth of the wooden runner
                if x < 13:
                    px(img, x, y, wood[6])
                elif x < 20:
                    px(img, x, y, wood[5])
                else:
                    px(img, x, y, wood[4])
            else:
                # Curved wooden rocker cheek with plank grain & top-left lighting
                rel_y = yb - y
                if x < 12:
                    c_idx = 5 if rel_y >= 2 else 4
                elif x < 19:
                    c_idx = 4 if rel_y >= 2 else (3 if (x + y) % 3 != 0 else 2)
                else:
                    c_idx = 3 if rel_y >= 2 else (2 if x < 23 else 1)
                px(img, x, y, wood[c_idx])

    # Dark wood dowel pins anchoring runner cheek
    px(img, 11, 11, wood[1])
    px(img, 20, 11, wood[1])

    # 3. Short deck of 3 lengthwise red barrel staves + brass-bound ends (x=1..30)
    for x in range(1, 31):
        lf = deck_lift(x)
        y_back = 3 - lf
        y_front_bot = 9 - lf

        is_brass_end = (2 <= x <= 5) or (26 <= x <= 29)
        is_outer_cap = x in (1, 30)

        for y in range(y_back, y_front_bot + 1):
            dy = y - y_back  # 0..6 across the 3/4 deck profile

            if is_outer_cap:
                # Rounded/tapered barrel-stave end cap bound in brass (skip extreme corners dy==0,6)
                if 1 <= dy <= 5:
                    if dy in (1, 5):
                        px(img, x, y, brass[0])
                    else:
                        px(img, x, y, brass[4] if x == 1 else brass[1])
                continue

            if is_brass_end:
                # Brass binding straps wrapping over top of staves and down front edge
                is_left_band = x <= 5
                # Band vertical edge outlines
                if dy == 0 or dy == 6:
                    px(img, x, y, brass[0])
                elif (x == 5 and is_left_band) or (x == 26 and not is_left_band):
                    # Inner brass strap seam bordering the red staves
                    px(img, x, y, brass[1] if dy < 5 else brass[0])
                elif dy == 5:
                    # Front vertical thickness of brass strap
                    px(img, x, y, brass[3] if is_left_band else brass[1])
                else:
                    # Top plane of brass strap (dy in 1..4)
                    if is_left_band:
                        c = brass[5] if x in (2, 3) and dy in (1, 2, 3) else brass[4]
                    else:
                        c = brass[4] if x == 27 and dy in (1, 2) else (brass[3] if x < 29 else brass[2])
                    # Stave seam indentation across brass strap + bright rivets on each stave
                    if dy in (2, 4) and x in (3, 28):
                        c = brass[2] if is_left_band else brass[1]
                    if dy in (1, 3) and x in (3, 28):
                        c = brass[5]
                    px(img, x, y, c)
            else:
                # Red barrel staves (x=6..25): 3 distinct staves across top plane (dy=1..5) + front edge
                if dy == 0:
                    px(img, x, y, red[0])
                elif dy == 6:
                    # Front-bottom outline of red stave deck above the broad wooden runner ledge
                    px(img, x, y, red[0] if x >= 15 else red[1])
                elif dy == 5:
                    # Front vertical thickness of front red barrel stave
                    px(img, x, y, red[2] if x < 16 else red[1])
                elif dy == 2 or dy == 4:
                    # Lengthwise seams between the 3 barrel staves (dy=1 is stave 1, dy=3 is stave 2, dy=4/5 is stave 3)
                    if dy == 2:
                        px(img, x, y, red[1] if x < 19 else red[0])
                    else:
                        # Stave 3 top surface (with subtle dark seam line at x%2 or upper bevel)
                        # Wait: to show 3 crisp staves across dy=1..5:
                        # Stave 1 = dy 1, Seam 1 = dy 2, Stave 2 = dy 3, Seam 2 = dy 4? Let's check!
                        px(img, x, y, red[1] if x < 19 else red[0])
                else:
                    # Lit top surfaces of Stave 1 (dy=1) and Stave 2 (dy=3)
                    if x < 11:
                        c = red[5] if (x + dy) % 4 != 0 else red[4]
                    elif x < 19:
                        c = red[4] if (x + dy) % 5 != 0 else red[5]
                    else:
                        c = red[3] if x < 23 else red[2]
                    px(img, x, y, c)

        # Make the 3rd front stave top plane clearly visible on dy=5 and front thickness on dy=6
        # Adjusting red stave cross-section (x=6..25) so all 3 red staves show rich 1-2px lit tops:
        if 6 <= x <= 25:
            # dy=1: Back stave top
            # dy=2: Seam 1
            # dy=3: Middle stave top
            # dy=4: Seam 2
            # dy=5: Front stave top
            # dy=6: Front stave vertical edge / dark outline
            y_s3 = y_back + 5
            if x < 11:
                c3 = red[5] if x % 3 == 0 else red[4]
            elif x < 19:
                c3 = red[4] if x % 4 != 0 else red[3]
            else:
                c3 = red[3] if x < 23 else red[2]
            px(img, x, y_s3, c3)
            px(img, x, y_back + 6, red[0] if x >= 13 else red[1])

    # Extra lower brass corner wrap at both tipped ends (y_front_bot + 1 at x=2..4 and 27..29)
    # Still at y <= 8, leaving y=9..15 completely clear of the ground!
    for x in (2, 3, 4):
        yb_end = 9 - deck_lift(x)
        px(img, x, yb_end + 1, brass[0])
        px(img, x, yb_end, brass[2] if x < 4 else brass[1])
    for x in (27, 28, 29):
        yb_end = 9 - deck_lift(x)
        px(img, x, yb_end + 1, brass[0])
        px(img, x, yb_end, brass[1])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely empty")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-spyglass-parcel", (32, 48), draw_spyglass_parcel()),
        ("fa-shell-plate-stack", (32, 16), draw_shell_plate_stack()),
        ("fa-barrel-stave-rocker", (32, 16), draw_barrel_stave_rocker()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()