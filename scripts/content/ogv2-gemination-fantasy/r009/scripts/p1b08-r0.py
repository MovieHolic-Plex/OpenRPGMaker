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


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            put(img, x, y, col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
        for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
            dx = (x - cx) / rx if rx > 0 else 0
            dy = (y - cy) / ry if ry > 0 else 0
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, col)


def validate_image(img, sprite_id):
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: illegal color {(r,g,b)} at ({x},{y})")


def draw_diving_bell():
    # 32x32 px: A copper diving bell rests on two iron skids, with a thick lifting eye
    # on its domed crown and a single green porthole facing forward.
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cop = PAL["orange"]     # 0..5 dark to light copper
    cha = PAL["cha"]        # extra warm bronze darks
    irn = PAL["steel"]      # 0..6 iron skids & bolts
    grn = PAL["teal"]       # 0..5 sea-green porthole glass
    ver = PAL["midori"]     # verdigris accents on weathered copper
    shd = PAL["ink"][0]     # opaque contact shadow

    # 1. Contact shadow beneath skids & bell skirt (opaque dark ramp shade)
    fill_ellipse(img, 15.5, 28.5, 13.5, 2.6, shd)
    hline(img, 3, 28, 30, shd)
    hline(img, 5, 26, 31, PAL["asphalt"][0])

    # 2. Rear/under iron crossbars & two parallel iron skids (3/4 view going forward-down)
    # Left skid: x=3..8, y=24..30 with curled front runner tip
    # Right skid: x=23..28, y=24..30 with curled front runner tip
    # Cross-tie beams under bell
    rect(img, 6, 25, 25, 27, irn[0])
    hline(img, 7, 24, 25, irn[2])
    hline(img, 7, 24, 26, irn[1])

    for sx, is_right in [(3, False), (23, True)]:
        # Main runner bar (top plane + front/side face)
        rect(img, sx, 24, sx + 5, 29, irn[0])
        # Top plane of skid visible in 3/4
        hline(img, sx + 1, sx + 4, 24, irn[3] if not is_right else irn[2])
        hline(img, sx + 1, sx + 4, 25, irn[4] if not is_right else irn[3])
        # Curled front horn of skid (y=26..30)
        rect(img, sx, 26, sx + 5, 30, irn[0])
        # Front curved tip highlight (top-left lit)
        put(img, sx + 1, 26, irn[5] if not is_right else irn[4])
        hline(img, sx + 2, sx + 3, 26, irn[4] if not is_right else irn[3])
        put(img, sx + 4, 26, irn[2])
        hline(img, sx + 1, sx + 3, 27, irn[3] if not is_right else irn[2])
        put(img, sx + 4, 27, irn[1])
        hline(img, sx + 1, sx + 4, 28, irn[2] if not is_right else irn[1])
        hline(img, sx + 1, sx + 4, 29, irn[1])
        # Up-curved toe lip at y=25..26 front edge
        put(img, sx, 25, irn[0])
        put(img, sx + 1, 25, irn[5] if not is_right else irn[3])

    # 3. Copper Diving Bell main body (domed 3/4 top plane y=6..15, flared skirt front y=15..26)
    # Build silhouette row-by-row for clean pixel bell curve
    bell_rows = [
        (6, 11, 20),
        (7, 9, 22),
        (8, 8, 23),
        (9, 7, 24),
        (10, 6, 25),
        (11, 6, 25),
        (12, 5, 26),
        (13, 5, 26),
        (14, 5, 26),
        (15, 5, 26),
        (16, 5, 26),
        (17, 5, 26),
        (18, 4, 27),
        (19, 4, 27),
        (20, 4, 27),
        (21, 4, 27),
        (22, 3, 28),
        (23, 3, 28),
        (24, 3, 28),
        (25, 4, 27),
        (26, 6, 25),
    ]

    for y, x1, x2 in bell_rows:
        for x in range(x1, x2 + 1):
            # Copper outline using darkest shade of copper/cha ramp
            if x == x1 or x == x2 or y == 6 or (y == 7 and (x <= 10 or x >= 21)):
                put(img, x, y, cop[0])
                continue
            if y == 26 or (y == 25 and (x <= 5 or x >= 26)):
                put(img, x, y, cop[0])
                continue

            # Cylindrical + spherical 3/4 lighting from top-left (focus around x=11, y=10)
            dx = (x - 11.0) / 11.0
            dy = (y - 10.0) / 13.0
            dist = math.sqrt(dx * dx * 0.85 + dy * dy * 0.75)

            if dist < 0.24:
                col = cop[5]
            elif dist < 0.48:
                col = cop[4]
            elif dist < 0.78:
                col = cop[3]
            elif dist < 1.08:
                col = cop[2]
            else:
                col = cop[1]

            # Extra right-side core shadow & subtle rim bounce
            if x >= x2 - 2 and y >= 11:
                col = cop[1] if x == x2 - 2 else cha[1]
            put(img, x, y, col)

    # 3/4 Top Crown Oval Plane definition (y=7..14 clearly visible top dome + collar seam at y=13..14)
    # Crown mounting boss (thick circular copper plate on top of dome, 3/4 ellipse)
    for y in range(6, 11):
        for x in range(11, 21):
            dx = (x - 15.5) / 4.8
            dy = (y - 8.2) / 2.3
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d > 0.72:
                    put(img, x, y, cop[1] if y >= 9 else cop[2])
                elif x <= 15 and y <= 8:
                    put(img, x, y, cop[5])
                elif x <= 17:
                    put(img, x, y, cop[4])
                else:
                    put(img, x, y, cop[3])

    # Riveted copper seam band separating top dome crown (y=6..14) from lower cylindrical skirt (y=15..26)
    # Curved 3/4 horizontal seam dipping slightly in front
    for x in range(6, 26):
        sy = 13 if (x <= 8 or x >= 23) else 14
        put(img, x, sy, cop[1] if x > 18 else cop[2])
        if x % 3 == 1 and 7 <= x <= 24:
            put(img, x, sy - 1, cop[5] if x < 16 else cop[3])
            put(img, x, sy, cop[0])

    # Flared heavy bottom ballast rim of bell (3/4 curved lip at y=22..26)
    for x in range(4, 28):
        ry = 22 if (x <= 6 or x >= 25) else (23 if (x <= 10 or x >= 21) else 24)
        put(img, x, ry - 1, cop[1])
        if 4 < x < 27:
            lit = cop[4] if x < 13 else (cop[3] if x < 20 else cop[2])
            put(img, x, ry, lit)
            put(img, x, ry + 1, cop[2] if x < 15 else cop[1])
            if x % 3 == 0:
                put(img, x, ry, irn[4] if x < 16 else irn[2])  # heavy ballast bolts

    # Subtle verdigris weathering patches near lower seam & right side
    for vx, vy, vc in [
        (7, 21, ver[4]), (8, 22, ver[3]), (22, 14, ver[3]),
        (23, 15, ver[2]), (24, 21, ver[2]), (9, 14, ver[4])
    ]:
        put(img, vx, vy, vc)

    # 4. Thick Lifting Eye on Domed Crown (y=1..8, centered x=12..19)
    # Heavy forged iron/bronze ring standing upright in 3/4 view with visible hole
    eye_outline = [
        (1, 14, 17),
        (2, 12, 19),
        (3, 11, 20),
        (4, 11, 20),
        (5, 11, 20),
        (6, 12, 19),
        (7, 13, 18),
    ]
    for y, x1, x2 in eye_outline:
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == 1 or (y == 2 and (x == 12 or x == 19)):
                put(img, x, y, irn[0])
            else:
                # Top-left lit thick metal ring
                if y <= 2 and x <= 16:
                    put(img, x, y, irn[5])
                elif x <= 14 and y <= 5:
                    put(img, x, y, irn[4])
                elif x <= 17 and y <= 5:
                    put(img, x, y, irn[3])
                else:
                    put(img, x, y, irn[2])
    # Punch through the lifting eye hole (3x2 opening showing background / inner rim)
    for hx in range(14, 18):
        for hy in range(3, 6):
            if hy == 3 or hx == 14:
                put(img, hx, hy, irn[0])
            elif hx in (15, 16) and hy == 4:
                img.putpixel((hx, hy), (0, 0, 0, 0))  # true transparent hole!
            else:
                put(img, hx, hy, irn[1])
    # Eye collar base bolted into crown boss
    hline(img, 13, 18, 7, irn[2])
    hline(img, 13, 18, 8, irn[0])
    put(img, 13, 7, irn[4])
    put(img, 14, 7, irn[4])

    # 5. Single Green Porthole facing forward (centered x=15.5, y=18.0)
    # Outer brass/iron bolted bezel (radius ~4.5)
    for y in range(13, 24):
        for x in range(11, 21):
            dx = x - 15.5
            dy = y - 18.0
            d2 = dx * dx + dy * dy
            if d2 <= 21.5:
                if d2 > 13.5:
                    # Bezel ring outline & bevel
                    if d2 > 17.5:
                        put(img, x, y, cop[0] if (dx > 0 or dy > 0) else cha[1])
                    else:
                        bcol = PAL["yellow"][4] if (dx < 0 and dy < 0) else (
                            PAL["yellow"][3] if dx < 1 else PAL["yellow"][1]
                        )
                        put(img, x, y, bcol)
                elif d2 > 9.2:
                    # Inner dark recess rim
                    put(img, x, y, grn[0])
                else:
                    # Sea-green thick glass lens
                    if dx < -0.5 and dy < -0.5:
                        put(img, x, y, grn[4])
                    elif dx + dy < 0.8:
                        put(img, x, y, grn[3])
                    elif dx + dy < 2.2:
                        put(img, x, y, grn[2])
                    else:
                        put(img, x, y, grn[1])

    # Crisp specular highlight + secondary glint on green porthole glass
    put(img, 14, 16, grn[5])
    put(img, 15, 16, grn[5])
    put(img, 14, 17, grn[5])
    put(img, 17, 20, grn[3])

    # Four corner rivets on porthole frame
    for rx, ry, rc in [(12, 15, PAL["yellow"][5]), (19, 15, PAL["yellow"][3]),
                       (12, 21, PAL["yellow"][3]), (19, 21, PAL["yellow"][1])]:
        put(img, rx, ry, rc)

    # Iron mounting brackets clamping bell skirt down onto the two skids
    for bx, lit in [(6, True), (24, False)]:
        rect(img, bx, 23, bx + 1, 26, irn[0])
        put(img, bx, 23, irn[4] if lit else irn[2])
        put(img, bx, 24, irn[3] if lit else irn[1])

    return img


def draw_stranded_buoy():
    # 16x32 px: A bellied red buoy sits tilted in a wedge of sand,
    # with a black cone on top and a broad stripe of chipped white paint across its front.
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    red = PAL["red"]        # 0..5 red painted hull
    blk = PAL["kuro"]       # 0..7 dark charcoal/black top cone ("never #000000")
    wht = PAL["white"]      # 0..6 chipped white front stripe
    snd = PAL["cream"]      # 0..6 beach sand wedge
    ers = PAL["soil"]       # 0..5 wet/dark sand shadow & rust chips
    stl = PAL["steel"]      # collar ring / bolts

    # 1. Sand wedge at base (y=21..30, full width 1..14, mounded higher on left/back to cradle tilted buoy)
    # Soft contact shadow under sand wedge
    hline(img, 2, 13, 30, ers[0])
    hline(img, 4, 12, 31, PAL["ink"][0])

    sand_top = [25, 24, 22, 21, 21, 22, 23, 23, 23, 22, 22, 23, 24, 25, 26, 27]
    for x in range(1, 15):
        y_top = sand_top[x]
        y_bot = 29 if (x in (1, 14)) else 30
        for y in range(y_top, y_bot + 1):
            if x == 1 or x == 14 or y == y_bot:
                put(img, x, y, ers[1] if y < y_bot else ers[0])
            elif y == y_top:
                put(img, x, y, snd[2] if x > 10 else snd[4])
            else:
                # 3/4 sand dune slope: top-left lit cream, lower-right shaded warm tan/soil
                if y <= y_top + 2 and x <= 8:
                    col = snd[5] if (x + y) % 5 != 0 else snd[6]
                elif y <= y_top + 4 and x <= 11:
                    col = snd[4]
                elif x <= 11 and y <= 28:
                    col = snd[3]
                else:
                    col = snd[2] if y < 29 else ers[2]
                put(img, x, y, col)

    # Contact shadow furrow directly around buried buoy belly in the sand
    for x in range(3, 13):
        put(img, x, 24, ers[1])
        put(img, x, 25, ers[2] if x < 8 else ers[1])

    # 2. Tilted Bellied Red Buoy Body (leans slightly right: top center x~8.5, bottom center x~7.2)
    # Clearly shows 3/4 top shoulder plane (y=8..13) + broad bellied front face (y=13..24)
    buoy_rows = [
        (8, 5, 11),
        (9, 4, 12),
        (10, 3, 13),
        (11, 2, 13),
        (12, 2, 14),
        (13, 1, 14),
        (14, 1, 14),
        (15, 1, 14),
        (16, 1, 14),
        (17, 1, 14),
        (18, 1, 14),
        (19, 2, 13),
        (20, 2, 13),
        (21, 2, 12),
        (22, 3, 12),
        (23, 3, 11),
        (24, 4, 10),
    ]

    for y, x1, x2 in buoy_rows:
        # Tilt centerline shifts from x=8.2 at top down to x=6.8 at base
        t = (y - 8) / 16.0
        cx = 8.2 - 1.4 * t
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == 8:
                put(img, x, y, red[0])
                continue
            if y == 24:
                put(img, x, y, ers[0])  # buried edge in wet sand
                continue

            # Lighting from top-left on tilted spherical/bellied volume
            dx = (x - (cx - 1.8)) / 5.5
            dy = (y - 11.5) / 8.5
            d = math.sqrt(dx * dx + dy * dy)

            if d < 0.30:
                col = red[5]
            elif d < 0.58:
                col = red[4]
            elif d < 0.90:
                col = red[3]
            elif d < 1.22:
                col = red[2]
            else:
                col = red[1]

            if x >= x2 - 1:
                col = red[1]
            put(img, x, y, col)

    # 3/4 Top Shoulder Plane rim & steel neck flange (y=8..12)
    # Elliptical seam showing the top plane of the buoy cylinder/dome tilted slightly right
    seam_pts = [(3, 11), (4, 12), (5, 12), (6, 13), (7, 13), (8, 13), (9, 13), (10, 12), (11, 12), (12, 11)]
    for sx, sy in seam_pts:
        put(img, sx, sy, red[2] if sx < 9 else red[1])
        if 4 <= sx <= 10 and sx % 2 == 0:
            put(img, sx, sy - 1, red[5] if sx <= 7 else red[4])

    # 3. Broad Stripe of Chipped White Paint across its front (y=14..19, curved 3/4 band tilted right)
    for x in range(2, 14):
        # Tilt + 3/4 curve across belly: left side slightly higher than right side due to rightward tilt!
        # Wait: if buoy tilts right (top moves right, axis leans / ), perpendicular stripe slopes down-right!
        y_off = int(round((x - 7.5) * 0.22)) + (0 if 4 <= x <= 11 else -1)
        wy1 = 14 + y_off
        wy2 = 18 + y_off
        for y in range(wy1, wy2 + 1):
            # Stay inside buoy outline
            r, g, b, a = img.getpixel((x, y))
            if a == 0 or (r, g, b) == red[0][:3]:
                continue
            # Shade white paint following cylindrical volume
            if x <= 4:
                wcol = wht[5]
            elif x <= 7:
                wcol = wht[6] if y <= wy1 + 1 else wht[5]
            elif x <= 10:
                wcol = wht[4]
            elif x <= 12:
                wcol = wht[2]
            else:
                wcol = wht[1]
            put(img, x, y, wcol)

    # Intentional weathered paint chips revealing red primer & dark rust underneath
    chips = [
        (3, 14, red[4]), (4, 14, red[3]),           # top-left chip
        (6, 17, red[3]), (7, 18, red[2]), (7, 17, ers[2]),  # mid-bottom rust chip
        (10, 15, red[2]), (11, 15, red[1]), (11, 16, red[2]),  # right-side big flake
        (5, 15, wht[6]), (8, 19, red[2]), (9, 19, red[1])
    ]
    for cx, cy, ccol in chips:
        put(img, cx, cy, ccol)

    # 4. Black Cone Daymark on Top (tilted right, base ellipse y=7..10, apex at (10, 1))
    # Steel mounting collar beneath cone (x=6..11, y=8..10)
    for x in range(5, 12):
        put(img, x, 9, stl[1] if x > 9 else stl[3])
        put(img, x, 10, stl[0] if x > 9 else stl[1])
    put(img, 6, 9, stl[5])

    # Black cone (kuro ramp: dark charcoal/slate-black so it reads crisp 3D volume without #000000)
    cone_rows = [
        (1, 9, 10),
        (2, 9, 10),
        (3, 8, 11),
        (4, 7, 11),
        (5, 7, 12),
        (6, 6, 12),
        (7, 5, 12),
        (8, 5, 12),
    ]
    for y, x1, x2 in cone_rows:
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == 1:
                put(img, x, y, blk[0])
            else:
                # Left edge catches cool highlight, right side deep black-slate
                if x == x1 + 1:
                    put(img, x, y, blk[4] if y >= 4 else blk[3])
                elif x <= (x1 + x2) // 2:
                    put(img, x, y, blk[2])
                else:
                    put(img, x, y, blk[1])
    # Curved 3/4 bottom lip of black cone
    hline(img, 6, 11, 8, blk[2])
    put(img, 6, 8, blk[4])
    put(img, 11, 8, blk[1])
    hline(img, 6, 11, 9, blk[0])

    # Re-overlap front sand grains splashed onto buried lower front of buoy for grounded integration
    sand_overlap = [
        (4, 23, snd[4]), (5, 24, snd[5]), (6, 24, snd[4]),
        (7, 24, snd[4]), (8, 24, snd[3]), (9, 23, snd[3]),
        (10, 23, snd[2]), (3, 22, snd[4]), (11, 23, ers[3]),
        (5, 26, snd[6]), (8, 27, snd[5]), (12, 26, snd[3])
    ]
    for sx, sy, scol in sand_overlap:
        put(img, sx, sy, scol)

    return img


def draw_chart_bottle():
    # 32x16 px: A broad sea-green bottle lies in a driftwood cradle, its cork pointing right
    # and a cream chart with one black island shape pressed against the near glass.
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    gls = PAL["teal"]       # 0..5 sea-green glass
    gl2 = PAL["glass"]      # deep sea-blue-teal glass accents & bright specular
    crt = PAL["cream"]      # 0..6 cream chart parchment inside bottle
    isl = PAL["kuro"]       # 0..2 black island shape on chart
    crk = PAL["cedar"]      # 0..6 natural cork stopper pointing right
    wdw = PAL["stone"]      # bleached grey-brown driftwood highlights
    drf = PAL["wood"]       # 0..6 dark/warm driftwood cradle
    shd = PAL["ink"][0]     # contact shadow

    # 1. Ground contact shadow beneath driftwood cradle (y=13..15)
    hline(img, 2, 28, 14, shd)
    hline(img, 4, 26, 15, PAL["darkwood"][0])
    hline(img, 3, 27, 13, PAL["darkwood"][0])

    # 2. Back prongs of Driftwood Cradle (visible behind top-left & top-right of bottle at y=2..5)
    # Forked gnarled branch tips cradling the rear of the bottle
    back_wood = [
        (2, 4, drf[0]), (3, 3, drf[0]), (4, 3, drf[0]), (3, 4, drf[3]), (4, 4, wdw[4]),
        (2, 5, drf[0]), (3, 5, drf[2]),
        (19, 3, drf[0]), (20, 3, drf[0]), (20, 4, drf[3]), (21, 4, drf[0]),
    ]
    for wx, wy, wc in back_wood:
        put(img, wx, wy, wc)

    # 3. Broad Sea-Green Bottle lying horizontally (cork pointing right)
    # 3/4 top-down view: top cylindrical plane of glass clearly visible (y=2..6) above near front face (y=6..12)
    # Bottle body: x=3..20, y=2..12; Shoulder taper: x=21..23, y=4..10; Neck & lip: x=24..27, y=5..9; Cork: x=28..30, y=6..8
    bottle_cols = {}  # x -> (y1, y2)
    bottle_cols[3] = (4, 10)
    bottle_cols[4] = (3, 11)
    for x in range(5, 19):
        bottle_cols[x] = (2, 12)
    bottle_cols[19] = (2, 12)
    bottle_cols[20] = (3, 11)
    bottle_cols[21] = (3, 11)
    bottle_cols[22] = (4, 10)
    bottle_cols[23] = (5, 9)
    bottle_cols[24] = (5, 9)
    bottle_cols[25] = (5, 9)
    bottle_cols[26] = (4, 10)  # thick glass bottle lip ring
    bottle_cols[27] = (4, 10)

    for x, (y1, y2) in bottle_cols.items():
        for y in range(y1, y2 + 1):
            # Sea-green dark outline
            is_border = (
                y == y1 or y == y2 or
                (x == 3) or
                (x - 1 in bottle_cols and (y < bottle_cols[x - 1][0] or y > bottle_cols[x - 1][1])) or
                (x + 1 in bottle_cols and (y < bottle_cols[x + 1][0] or y > bottle_cols[x + 1][1]) and x < 26)
            )
            if is_border and not (x in (26, 27) and 5 <= y <= 9):
                put(img, x, y, gls[0])
                continue

            # 3/4 cylindrical sea-green glass shading:
            # Top plane (y=3..5): bright sea-green catching overhead light
            # Mid/front glass (y=6..9): rich translucent teal
            # Bottom curve (y=10..11): deep sea-green shadow + subtle bounce
            if y <= 4:
                col = gls[4] if x < 21 else gls[3]
            elif y <= 6:
                col = gls[3]
            elif y <= 9:
                col = gls[2]
            else:
                col = gls[1]
            put(img, x, y, col)

    # Thick bottle base punt (left end x=4..6, 3/4 elliptical thick glass ring)
    for y in range(4, 11):
        put(img, 4, y, gls[2] if y < 8 else gls[1])
        put(img, 5, y, gls[4] if y in (4, 5) else gls[2])

    # Bottle mouth / flared glass collar at x=26..27
    for y in range(4, 11):
        if y in (4, 10):
            put(img, 26, y, gls[0])
            put(img, 27, y, gls[0])
        elif y == 5:
            put(img, 26, y, gl2[6])
            put(img, 27, y, gls[4])
        elif y <= 7:
            put(img, 26, y, gls[4])
            put(img, 27, y, gls[3])
        else:
            put(img, 26, y, gls[2])
            put(img, 27, y, gls[1])

    # 4. Cream Chart pressed against the near glass (x=7..18, y=4..10)
    # Slightly curled parchment sheet visible right inside the front/top-front wall of the broad bottle
    for x in range(7, 19):
        cy1 = 5 if x in (7, 18) else 4
        cy2 = 10
        for y in range(cy1, cy2 + 1):
            if x == 7 or x == 18 or y == cy2:
                # Subtle green-tinted parchment edge seen through glass
                put(img, x, y, PAL["midori"][4] if y < 9 else PAL["midori"][3])
            elif y == cy1:
                # Curled top edge of rolled chart seen through top plane of glass
                put(img, x, y, crt[5] if x < 15 else crt[4])
            else:
                # Cream chart body pressed tight to near glass (warm cream slightly cooled at right/bottom)
                if y <= 6 and x <= 14:
                    put(img, x, y, crt[6])
                elif y <= 8 and x <= 16:
                    put(img, x, y, crt[5])
                elif y == 9:
                    put(img, x, y, crt[4])
                else:
                    put(img, x, y, crt[3])

    # Faint rhumb/grid hint on cream chart (1-2 subtle tan pixels so island stays the unmistakable hero)
    put(img, 9, 6, crt[3])
    put(img, 9, 8, crt[3])
    put(img, 16, 7, crt[3])

    # One unmistakable Black Island Shape on the cream chart (centered around x=12..15, y=6..8)
    # Distinct crescent/skull-cove island silhouette using kuro[0..1]
    island_px = [
        (12, 6, isl[0]), (13, 6, isl[0]), (14, 6, isl[1]),
        (11, 7, isl[0]), (12, 7, isl[0]), (13, 7, isl[0]), (14, 7, isl[0]), (15, 7, isl[0]),
        (11, 8, isl[1]), (12, 8, isl[0]), (14, 8, isl[0]),  # little bay/cove notch at (13, 8)!
    ]
    for ix, iy, ic in island_px:
        put(img, ix, iy, ic)

    # Glass surface specular reflection streak running across top-front shoulder (3/4 top plane cue!)
    # Sits along y=3..4 (and a tiny diagonal glint across x=8..9 over the glass without obscuring the island)
    hline(img, 6, 19, 3, gls[5])
    hline(img, 8, 15, 3, gl2[6])  # bright crisp top-plane highlight
    put(img, 20, 4, gls[5])
    put(img, 21, 4, gls[5])
    put(img, 23, 6, gls[5])
    put(img, 24, 6, gls[4])
    # Subtle glass glint over left corner of chart showing it is behind near glass
    put(img, 8, 5, gl2[6])
    put(img, 9, 5, gls[5])

    # 5. Cork Stopper pointing right (x=28..30, y=5..9, protruding from mouth x=27, plus inner cork visible at x=25)
    put(img, 25, 6, crk[2])
    put(img, 25, 7, crk[1])
    for x in range(28, 31):
        y1, y2 = (5, 9) if x < 30 else (6, 8)
        for y in range(y1, y2 + 1):
            if y == y1 or y == y2 or (x == 30 and y in (6, 8)):
                put(img, x, y, crk[0])
            elif y == 6:
                put(img, x, y, crk[5] if x == 28 else crk[4])
            elif y == 7:
                put(img, x, y, crk[4] if x == 28 else crk[3])
            else:
                put(img, x, y, crk[2])
    put(img, 30, 7, crk[0])  # crisp outline at right tip of cork

    # 6. Driftwood Cradle in Foreground / Under Bottle (x=1..28, y=9..14)
    # Gnarled bleached-and-brown weathered driftwood log split/hollowed into a cradle with two upturned front cradles
    # Main horizontal cradle timber along y=11..13, curving up at left (x=1..6, y=8..13) and right neck rest (x=20..25, y=9..13)
    cradle_pts = []
    for x in range(1, 27):
        if x in (1, 2):
            ys = range(8, 13)
        elif x in (3, 4):
            ys = range(9, 14)
        elif x in (5, 6):
            ys = range(10, 14)
        elif 7 <= x <= 19:
            ys = range(11, 14)
        elif x in (20, 21):
            ys = range(10, 14)
        elif x in (22, 23):
            ys = range(9, 14)
        elif x in (24, 25):
            ys = range(10, 13)
        else:
            ys = range(11, 13)
        for y in ys:
            cradle_pts.append((x, y))

    cradle_set = set(cradle_pts)
    for (x, y) in cradle_pts:
        # Outline of driftwood cradle using wood[0]
        is_edge = (
            (x - 1, y) not in cradle_set or
            (x + 1, y) not in cradle_set or
            (x, y - 1) not in cradle_set or
            (x, y + 1) not in cradle_set
        )
        if is_edge:
            # Top inner edge hugging bottle gets a lit wood/bleached highlight instead of dark border where light hits
            if (x, y - 1) not in cradle_set and (x, y + 1) in cradle_set and 3 <= x <= 24:
                put(img, x, y, wdw[5] if x % 3 != 0 else drf[5])
            else:
                put(img, x, y, drf[0])
        else:
            # Wood grain texture running horizontally with bleached sea-salt driftwood streaks
            if (x + y * 2) % 5 == 0:
                put(img, x, y, wdw[4])
            elif y <= 11:
                put(img, x, y, drf[5] if x < 16 else drf[4])
            elif y == 12:
                put(img, x, y, drf[3] if (x % 4 != 0) else drf[2])
            else:
                put(img, x, y, drf[1])

    # Extra gnarled knot & front cradle prong details overlapping lower glass slightly for 3D depth
    knot_details = [
        (2, 8, wdw[5]), (2, 9, drf[5]), (5, 10, drf[1]),
        (11, 12, drf[1]), (12, 12, drf[4]), (13, 12, wdw[4]),
        (22, 9, drf[0]), (22, 10, wdw[5]), (23, 10, drf[4]), (23, 11, drf[2]),
    ]
    for kx, ky, kc in knot_details:
        put(img, kx, ky, kc)

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(16034)
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-salvage-diving-bell": (draw_diving_bell(), (32, 32)),
        "fa-stranded-channel-buoy": (draw_stranded_buoy(), (16, 32)),
        "fa-reef-chart-bottle": (draw_chart_bottle(), (32, 16)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA" or img.size != expected_size:
            raise ValueError(f"{sprite_id}: invalid mode/size {img.mode} {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()