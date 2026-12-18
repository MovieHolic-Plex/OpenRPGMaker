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
ALLOWED_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}
TRANSPARENT = (0, 0, 0, 0)


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_falcon_block():
    rng = random.Random(42)
    img = Image.new("RGBA", (32, 32), TRANSPARENT)

    fol = PAL["foliage"]
    lawn = PAL["lawn"]
    soil = PAL["soil"]
    steel = PAL["steel"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    brick = PAL["brick"]
    yellow = PAL["yellow"]
    straw = PAL["straw"]
    white = PAL["white"]
    cream = PAL["cream"]
    stone = PAL["stone"]
    ink = PAL["ink"]

    # 1. Low flat grass turf patch on the ground ONLY (y >= 22) around spike base
    cx_g, cy_g = 14.0, 26.2
    rx_g, ry_g = 11.8, 3.5
    for y in range(22, 31):
        for x in range(2, 28):
            dx = (x - cx_g) / rx_g
            dy = (y - cy_g) / ry_g
            d2 = dx * dx + dy * dy
            wobble = 0.08 * math.sin(x * 1.7 + y * 0.9)
            if d2 + wobble <= 1.0:
                if d2 + wobble > 0.80:
                    c = fol[0] if (y >= 27 or x >= 18) else fol[1]
                else:
                    # Cast shadow directly under the overhanging wooden perch block
                    under_shadow = ((x - 14.5) / 8.5) ** 2 + ((y - 24.5) / 2.3) ** 2 < 1.0
                    if under_shadow:
                        c = fol[0] if y <= 24 else fol[1]
                    elif x < 11 and y < 27:
                        c = lawn[4] if (x + y) % 3 == 0 else lawn[2]
                    elif x < 17 and y < 28:
                        c = lawn[2] if (x * 3 + y) % 2 == 0 else fol[3]
                    else:
                        c = fol[2] if (x + y) % 2 == 0 else fol[1]
                px(img, x, y, c)

    # Small crisp grass blade tufts strictly at low ground level (y >= 22)
    blade_tufts = [
        (3, 25, fol[1]), (3, 24, lawn[3]),
        (5, 24, fol[2]), (5, 23, lawn[4]),
        (8, 29, fol[1]), (9, 29, lawn[2]),
        (14, 30, fol[0]), (15, 30, fol[1]),
        (24, 24, fol[1]), (25, 25, fol[2]), (25, 24, lawn[2]),
        (26, 26, fol[0]),
    ]
    for bx, by, bc in blade_tufts:
        px(img, bx, by, bc)

    # Small soil divot where central spike enters ground
    for sx, sy, sc in [
        (12, 26, soil[1]), (13, 26, soil[0]), (14, 26, soil[0]),
        (15, 26, soil[0]), (16, 26, soil[1]), (13, 25, soil[2]), (16, 25, soil[0]),
    ]:
        px(img, sx, sy, sc)

    # 2. Back half of coiled leather leash passing behind the central spike
    back_coil = [
        (7, 24, straw[3]), (8, 23, straw[4]), (9, 23, straw[3]),
        (10, 23, straw[2]), (11, 23, straw[1]), (12, 23, straw[1]),
        (17, 23, straw[1]), (18, 23, straw[2]), (19, 24, straw[3]),
        (20, 24, straw[2]), (20, 25, straw[1]),
        (7, 25, straw[0]), (8, 24, straw[0]), (18, 24, straw[0]), (19, 25, straw[0]),
    ]
    for lx, ly, lc in back_coil:
        px(img, lx, ly, lc)

    # 3. Forged steel spike emerging from bottom center of perch block into ground
    for sy in range(21, 26):
        px(img, 13, sy, steel[0])
        px(img, 14, sy, steel[5] if sy in (22, 23) else steel[4])
        px(img, 15, sy, steel[3] if sy < 24 else steel[2])
        px(img, 16, sy, steel[0])
    px(img, 14, 26, steel[2])
    px(img, 15, 26, steel[0])

    # 4. Front half of leather leash coiled around spike & trailing on ground
    front_coil = [
        # Inner front coil loop
        (8, 25, straw[4]), (9, 25, straw[4]), (10, 25, straw[3]),
        (11, 25, straw[3]), (12, 25, straw[2]), (17, 25, straw[2]), (18, 25, straw[3]),
        (8, 26, straw[1]), (9, 26, straw[0]), (10, 26, straw[1]),
        # Main outer front coil sweeping in front of the spike
        (6, 25, straw[4]), (6, 26, straw[1]),
        (7, 26, straw[5]), (8, 26, straw[4]), (9, 27, straw[5]),
        (10, 27, straw[5]), (11, 27, straw[4]), (12, 27, straw[4]),
        (13, 27, straw[4]), (14, 27, straw[3]), (15, 27, straw[3]),
        (16, 27, straw[3]), (17, 27, straw[2]), (18, 26, straw[3]), (19, 26, straw[2]),
        # Bottom dark outline of outer front coil
        (7, 27, straw[0]), (8, 27, straw[1]), (9, 28, straw[0]),
        (10, 28, straw[0]), (11, 28, straw[0]), (12, 28, straw[0]),
        (13, 28, straw[0]), (14, 28, straw[0]), (15, 28, straw[0]),
        (16, 28, straw[0]), (17, 28, straw[0]), (18, 27, straw[0]), (19, 27, straw[0]),
        # Loose leash tail end on left with brass aglet tip
        (6, 27, straw[4]), (5, 27, straw[4]), (4, 28, straw[3]), (3, 28, yellow[4]),
        (6, 28, straw[0]), (5, 28, straw[0]), (4, 29, straw[0]), (3, 29, yellow[0]),
    ]
    for lx, ly, lc in front_coil:
        px(img, lx, ly, lc)

    # 5. Turned oak perch block body & heavy flared foot (y = 9..21, x = 5..24)
    cx_b = 14.5
    for x in range(5, 25):
        nx = (x - cx_b) / 9.5
        curve_drop = int(round(2.1 * max(0.0, 1.0 - nx * nx)))

        for y in range(9, 23):
            y_lathe = y - curve_drop

            # Lathe silhouette width per turned section
            if 9 <= y_lathe <= 10:
                x_min, x_max = 6, 23  # upper neck under cushion
                section = "neck"
            elif 11 <= y_lathe <= 12:
                x_min, x_max = 7, 22  # turned cove waist
                section = "cove"
            elif 13 <= y_lathe <= 16:
                x_min, x_max = 6, 23  # turned oak belly drum
                section = "drum"
            elif 17 <= y_lathe <= 19:
                x_min, x_max = 5, 24  # heavy flared foot
                section = "foot"
            else:
                continue

            if x < x_min or x > x_max:
                continue

            # Bottom outline of the flared wooden foot
            is_bottom = (y_lathe == 19)
            # Check if pixel below is outside the block
            nx_Same = nx
            next_lathe = (y + 1) - curve_drop
            if is_bottom or next_lathe > 19:
                px(img, x, y, wood[0])
                continue

            if x == x_min:
                px(img, x, y, wood[1])
                continue
            if x == x_max:
                px(img, x, y, wood[0])
                continue

            # Cylindrical top-left lighting across oak grain
            t = (x - x_min) / float(x_max - x_min)
            if t < 0.16:
                base_idx = 4
            elif t < 0.36:
                base_idx = 6  # bright lit left-front zone
            elif t < 0.56:
                base_idx = 5
            elif t < 0.76:
                base_idx = 3
            elif t < 0.90:
                base_idx = 2
            else:
                base_idx = 1

            # Adjust shading by lathe contour
            if section == "neck":
                shade = max(1, base_idx - 2)  # shadow under cushion lip
                col = wood[shade]
            elif section == "cove":
                shade = max(1, base_idx - 1) if y_lathe == 11 else base_idx
                col = cedar[4] if shade == 6 else wood[min(6, shade)]
            elif section == "drum":
                if base_idx == 6:
                    col = cedar[5] if (y_lathe == 13 and x in (9, 10)) else cedar[4]
                else:
                    # Subtle vertical oak grain
                    grain = -1 if (x in (13, 17) and y % 2 == 0) else 0
                    col = wood[max(1, min(6, base_idx + grain))]
            else:  # flared foot
                if y_lathe == 17:
                    # Upward-facing flared lip catches top-left light
                    if t < 0.42:
                        col = cedar[5]
                    elif t < 0.68:
                        col = cedar[4]
                    else:
                        col = wood[max(2, base_idx)]
                else:
                    col = cedar[4] if base_idx == 6 else wood[min(6, base_idx)]

            px(img, x, y, col)

    # 6. Padded leather cushion capping the top of the block (y = 2..10, x = 5..24)
    # First draw rolled leather side skirt / bottom seam (cx=14.5, cy=6.6, rx=9.6, ry=3.6)
    for y in range(4, 11):
        for x in range(5, 25):
            dx = (x - 14.5) / 9.6
            dy = (y - 6.6) / 3.6
            d = dx * dx + dy * dy
            if d <= 1.0:
                # Check bottom border of skirt
                dy_below = ((y + 1) - 6.6) / 3.6
                if dx * dx + dy_below * dy_below > 1.0 or x == 24:
                    px(img, x, y, brick[0])
                elif x == 5:
                    px(img, x, y, brick[1])
                else:
                    t = (x - 5) / 19.0
                    if t < 0.32:
                        px(img, x, y, brick[4])
                    elif t < 0.62:
                        px(img, x, y, brick[3])
                    elif t < 0.84:
                        px(img, x, y, brick[2])
                    else:
                        px(img, x, y, brick[1])

    # Domed top surface of the padded leather cushion (cx=14.5, cy=5.3, rx=9.4, ry=3.3)
    for y in range(2, 10):
        for x in range(5, 25):
            dx = (x - 14.5) / 9.4
            dy = (y - 5.3) / 3.3
            d = dx * dx + dy * dy
            if d <= 1.0:
                # Top/side perimeter outline of cushion top
                is_edge = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1)):
                    ndx = (x + ox - 14.5) / 9.4
                    ndy = (y + oy - 5.3) / 3.3
                    if ndx * ndx + ndy * ndy > 1.0:
                        is_edge = True
                        break
                if is_edge and y <= 6:
                    px(img, x, y, brick[1] if x <= 16 else brick[0])
                elif d > 0.84 and x >= 22:
                    px(img, x, y, brick[0])
                else:
                    # Smooth domed leather lighting from top-left (10.5, 4.0)
                    ld = math.hypot((x - 10.5) / 1.5, (y - 4.0) * 1.2)
                    if ld < 1.9:
                        col = brick[6]
                    elif ld < 4.2:
                        col = brick[5]
                    elif ld < 7.0:
                        col = brick[4]
                    else:
                        col = brick[3]
                    px(img, x, y, col)

    # Tailored leather upholstery stitching marks & central tuft dimple on cushion top
    for sx, sy, sc in [
        (9, 5, brick[3]), (11, 3, brick[4]), (15, 3, brick[3]),
        (19, 4, brick[2]), (20, 6, brick[2]), (16, 7, brick[3]), (11, 7, brick[3]),
        (14, 5, brick[2]), (13, 5, brick[6]),
    ]:
        px(img, sx, sy, sc)

    # Brass upholstery tacks pinning leather skirt to oak rim
    for tx, ty, tc in [
        (8, 8, yellow[4]),
        (12, 9, yellow[4]),
        (17, 9, yellow[3]),
        (21, 8, yellow[2]),
    ]:
        px(img, tx, ty, tc)

    # 7. Large brass tether ring resting against near-left face of oak block & leash knot
    ring_pixels = [
        # Mounting staple eye
        (11, 15, wood[0]), (12, 15, yellow[4]), (13, 15, yellow[2]),
        # Top of brass ring
        (11, 16, yellow[4]), (12, 16, yellow[5]), (13, 16, yellow[4]), (14, 16, yellow[2]),
        # Left & right sides of ring (with oak shadow visible inside 2x2 center hole)
        (10, 17, yellow[5]), (11, 17, yellow[4]), (12, 17, wood[0]), (13, 17, wood[1]), (14, 17, yellow[3]), (15, 17, yellow[1]),
        (10, 18, yellow[4]), (11, 18, yellow[2]), (12, 18, wood[2]), (13, 18, wood[3]), (14, 18, yellow[3]), (15, 18, yellow[0]),
        # Bottom arc of brass ring
        (10, 19, yellow[2]), (11, 19, yellow[4]), (12, 19, yellow[3]), (13, 19, yellow[3]), (14, 19, yellow[2]), (15, 19, yellow[0]),
        (11, 20, yellow[0]), (12, 20, yellow[0]), (13, 20, yellow[0]), (14, 20, yellow[0]),
        # Leather leash knot tied to ring descending to base coil
        (10, 19, straw[4]), (10, 20, straw[5]), (11, 20, straw[3]),
        (9, 21, straw[4]), (10, 21, straw[1]),
        (8, 22, straw[4]), (9, 22, straw[1]),
        (7, 23, straw[4]), (8, 23, straw[2]),
    ]
    for rx, ry, rc in ring_pixels:
        px(img, rx, ry, rc)

    # 8. One barred falcon feather lying on the ground (x = 19..30, y = 24..30)
    feather_shadow = [
        (20, 30), (21, 30), (22, 30), (23, 30), (24, 29),
        (25, 29), (26, 29), (27, 28), (28, 28), (29, 27),
    ]
    for fx, fy in feather_shadow:
        cur = img.getpixel((fx, fy))
        px(img, fx, fy, fol[0] if cur[3] == 255 else ink[0])

    feather_pixels = [
        # Top outline of upper vane
        (20, 28, white[0]), (21, 26, white[0]), (22, 26, white[0]),
        (23, 25, stone[0]), (24, 25, white[0]), (25, 25, white[0]),
        (26, 24, stone[0]), (27, 24, white[0]), (28, 24, white[0]), (29, 24, stone[1]),
        # Upper vane (lit pale white with 2 dark hawk bars)
        (21, 27, white[5]), (22, 27, white[6]), (23, 26, stone[2]),
        (24, 26, white[6]), (25, 26, white[5]), (26, 25, stone[2]),
        (27, 25, white[6]), (28, 25, white[5]), (30, 25, stone[1]),
        # Bare quill base (left) & central rachis shaft
        (19, 28, stone[1]), (19, 29, cream[5]), (19, 30, stone[0]),
        (20, 29, cream[6]), (21, 28, white[6]), (22, 28, white[6]),
        (23, 27, white[5]), (24, 27, white[6]), (25, 27, white[6]),
        (26, 26, white[5]), (27, 26, white[6]), (28, 26, white[6]), (29, 25, white[5]),
        # Lower vane (shaded silver-white with matching bars)
        (22, 29, white[4]), (23, 28, white[4]), (24, 28, stone[1]),
        (25, 28, white[3]), (26, 27, white[4]), (27, 27, stone[1]),
        (28, 27, white[3]), (29, 26, white[3]),
        # Bottom outline of lower vane
        (20, 30, stone[0]), (21, 29, stone[0]), (22, 30, stone[0]),
        (23, 29, stone[0]), (24, 29, stone[0]), (25, 29, stone[0]),
        (26, 28, stone[0]), (27, 28, stone[0]), (28, 28, stone[0]),
        (29, 27, stone[0]), (30, 26, stone[0]),
    ]
    for fx, fy, fc in feather_pixels:
        px(img, fx, fy, fc)

    return img


def draw_turning_bootjack():
    img = Image.new("RGBA", (32, 16), TRANSPARENT)

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    dwood = PAL["darkwood"]
    asphalt = PAL["asphalt"]
    ink = PAL["ink"]

    # 1. Ground contact shadow under low grounded left end & under raised ramp
    for x in range(2, 11):
        px(img, x, 14, ink[0] if 4 <= x <= 8 else asphalt[0])
    # Tight dark crevice shadow where board lifts off the ground (x = 8..13)
    for x in range(8, 14):
        px(img, x, 13, ink[0] if x <= 11 else asphalt[0])
    # Horizontal ground shadow connecting to support block (leaving x=14..15, y=12 open daylight)
    px(img, 14, 13, asphalt[0])
    px(img, 15, 13, asphalt[0])
    px(img, 15, 14, asphalt[0])
    px(img, 21, 14, asphalt[0])

    # 2. Small chunky wooden crossfoot block underneath the raised right end (x = 16..20)
    # Subtle back nose of crossfoot peeking 1px behind the board's back edge
    for bx, by, bc in [
        (16, 1, dwood[0]), (17, 1, dwood[5]), (18, 1, dwood[3]), (19, 0, dwood[0]),
    ]:
        px(img, bx, by, bc)

    # Visible front/side block body standing on ground (y = 12..14)
    for y in (12, 13):
        px(img, 16, y, dwood[5] if y == 12 else dwood[4])
        px(img, 17, y, dwood[4] if y == 12 else dwood[3])
        px(img, 18, y, dwood[3] if y == 12 else dwood[2])
        px(img, 19, y, dwood[2] if y == 12 else dwood[1])
        px(img, 20, y, dwood[0])
    for x in range(16, 21):
        px(img, x, 14, dwood[0])

    # 3. Flat inclined wooden board (low left tail on ground -> raised right end on block)
    # Slanted 3/4 left tail edge (x = 2..3)
    for y in range(9, 12):
        px(img, 2, y, wood[1])
    px(img, 2, 12, wood[3])
    px(img, 2, 13, wood[0])

    px(img, 3, 5, wood[1])
    for y in range(6, 9):
        px(img, 3, y, wood[1])
    px(img, 3, 9, cedar[5])
    px(img, 3, 10, cedar[5])
    px(img, 3, 11, cedar[6])
    px(img, 3, 12, wood[4])
    px(img, 3, 13, wood[0])

    # Solid ramp span of the flat board before the V-notch (x = 4..18)
    for x in range(4, 19):
        if x <= 7:
            y_back, y_front_top = 5, 11
        elif x <= 11:
            y_back, y_front_top = 4, 10
        elif x <= 13:
            y_back, y_front_top = 3, 10
        elif x == 14:
            y_back, y_front_top = 3, 9
        else:  # x = 15..18
            y_back, y_front_top = 2, 9

        # Back outline of plank
        px(img, x, y_back, wood[1])

        # Flat planar top surface with lengthwise wood grain
        for y in range(y_back + 1, y_front_top):
            if y == y_back + 1 and x >= 12:
                col = cedar[4]
            elif (y - y_back) == 2 and x in (6, 7, 8, 13, 14, 15):
                col = cedar[3]  # subtle lengthwise planed grain streak
            elif (y - y_back) == 4 and x in (5, 9, 10, 11, 16, 17):
                col = cedar[3]
            elif x <= 10 or y >= y_front_top - 2:
                col = cedar[5]  # top-left/front planar light
            else:
                col = cedar[4]
            px(img, x, y, col)

        # Crisp bright front-top bevel edge (key cue for flat sawn plank)
        px(img, x, y_front_top, cedar[6])
        # 2px vertical front plank thickness + bottom outline
        px(img, x, y_front_top + 1, wood[4] if x <= 6 else wood[3])
        px(img, x, y_front_top + 2, wood[0])

    # Two wooden dowel pegs pinning the flat board to the crossfoot block underneath
    px(img, 18, 4, wood[3])
    px(img, 17, 4, cedar[6])
    px(img, 18, 7, wood[3])
    px(img, 17, 7, cedar[6])

    # 4. Raised front end with clear symmetric V-shaped notch cut into it (x = 19..29)
    # x = 19: sharp apex of the V-notch
    px(img, 19, 1, wood[1])
    px(img, 19, 2, cedar[4])
    px(img, 19, 3, cedar[5])
    px(img, 19, 4, cedar[4])
    px(img, 19, 5, wood[0])  # V-notch apex vertex
    px(img, 19, 6, cedar[4])
    px(img, 19, 7, cedar[5])
    px(img, 19, 8, cedar[5])
    px(img, 19, 9, cedar[6])
    px(img, 19, 10, wood[3])
    px(img, 19, 11, wood[0])

    # x = 20: inner V-cut opens, showing 2px vertical thickness of upper jaw
    px(img, 20, 1, wood[1])
    px(img, 20, 2, cedar[4])
    px(img, 20, 3, cedar[5])
    px(img, 20, 4, wood[2])
    px(img, 20, 5, wood[0])
    px(img, 20, 6, cedar[4])
    px(img, 20, 7, cedar[5])
    px(img, 20, 8, cedar[5])
    px(img, 20, 9, cedar[6])
    px(img, 20, 10, wood[3])
    px(img, 20, 11, wood[0])

    # x = 21: cantilevered past crossfoot block, jaws diverging cleanly
    px(img, 21, 1, wood[1])
    px(img, 21, 2, cedar[4])
    px(img, 21, 3, cedar[5])
    px(img, 21, 4, wood[2])
    px(img, 21, 5, wood[0])
    px(img, 21, 6, wood[1])
    px(img, 21, 7, cedar[5])
    px(img, 21, 8, cedar[6])
    px(img, 21, 9, wood[3])
    px(img, 21, 10, wood[0])

    # x = 22..23: open transparent V-gap begins between upper & lower jaws
    for x in (22, 23):
        y_ub = 1 if x == 22 else 0
        px(img, x, y_ub, wood[1])
        for y in range(y_ub + 1, 3):
            px(img, x, y, cedar[4] if y == y_ub + 1 else cedar[5])
        px(img, x, 3, wood[2])
        px(img, x, 4, wood[0])
        # y = 5 is transparent open V-notch
        px(img, x, 6, wood[1])
        px(img, x, 7, cedar[4])
        px(img, x, 8, cedar[6])
        px(img, x, 9, wood[3])
        px(img, x, 10, wood[0])

    # x = 24..25: V-notch widens to 2px transparent gap (y = 5..6)
    for x in (24, 25):
        px(img, x, 0, wood[1])
        px(img, x, 1, cedar[4])
        px(img, x, 2, cedar[5] if x == 24 else cedar[3])
        px(img, x, 3, wood[2])
        px(img, x, 4, wood[0])
        # y = 5, 6 transparent open V-notch
        px(img, x, 7, wood[1])
        px(img, x, 8, cedar[6] if x == 24 else cedar[5])
        px(img, x, 9, wood[3] if x == 24 else wood[2])
        px(img, x, 10, wood[0])

    # x = 26..27: V-notch widens to 3px transparent gap (y = 4..6)
    for x in (26, 27):
        px(img, x, 0, wood[1])
        px(img, x, 1, cedar[4] if x == 26 else cedar[3])
        px(img, x, 2, wood[2])
        px(img, x, 3, wood[0])
        # y = 4, 5, 6 transparent open V-notch
        px(img, x, 7, wood[1])
        px(img, x, 8, cedar[5] if x == 26 else cedar[4])
        px(img, x, 9, wood[2])
        px(img, x, 10, wood[0])

    # x = 28: wide 4px open mouth (y = 4..7) + lower jaw blunt tip cap
    px(img, 28, 0, wood[1])
    px(img, 28, 1, cedar[3])
    px(img, 28, 2, wood[2])
    px(img, 28, 3, wood[0])
    px(img, 28, 8, wood[0])
    px(img, 28, 9, wood[1])
    px(img, 28, 10, wood[0])

    # x = 29: upper jaw blunt tip cap (matching 1px 3/4 perspective offset of left end)
    px(img, 29, 0, wood[0])
    px(img, 29, 1, wood[1])
    px(img, 29, 2, wood[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-falcon-block", (32, 32), draw_falcon_block()),
        ("fa-turning-bootjack", (32, 16), draw_turning_bootjack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()