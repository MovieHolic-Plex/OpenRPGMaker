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
VALID_RGBS = {c[:3] for ramp in P.values() for c in ramp}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, color)


def vspan(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    for y in range(y1, y2 + 1):
        hspan(img, x1, x2, y, color)


def fill_ellipse(img, cx, cy, rx, ry, color):
    for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
        for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, color)


def line(img, x0, y0, x1, y1, color):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put(img, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def validate_sprite(img, name):
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{name}: non-palette color {(r, g, b)} at ({x}, {y})")


def draw_silver_conch():
    """fa-elven-silver-conch: 32x16 px.
    Silver-green snail shell on velvet moss, high spiral ridge across back,
    wide peach-colored opening facing front right.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    rng = random.Random(101)

    moss = P["moss"]
    fol = P["foliage"]
    mid = P["midori"]
    steel = P["steel"]
    aka = P["aka"]
    kin = P["kinari"]
    ink = P["ink"]
    asph = P["asphalt"]

    # 1. Soft opaque contact shadow under the moss cushion
    hspan(img, 4, 27, 15, asph[0])
    hspan(img, 2, 29, 14, ink[0])
    hspan(img, 3, 28, 13, moss[0])

    # 2. Velvet moss cushion (3/4 top-down organic mat occupying lower platform)
    moss_rows = [
        (8, 5, 25),
        (9, 3, 28),
        (10, 2, 29),
        (11, 1, 30),
        (12, 2, 29),
        (13, 3, 28),
        (14, 6, 25),
    ]
    for y, x1, x2 in moss_rows:
        for x in range(x1, x2 + 1):
            is_edge = (x == x1 or x == x2 or y == 14 or (y == 8 and (x <= x1 + 1 or x >= x2 - 1)))
            if is_edge:
                c = moss[0] if y >= 12 or x >= 24 else moss[1]
            elif y <= 10 and x <= 14:
                c = moss[4] if (x + y) % 3 == 0 else moss[3]
            elif y <= 11:
                c = moss[3] if (x * 3 + y) % 2 == 0 else moss[2]
            else:
                c = moss[1] if (x + y) % 2 == 0 else moss[2]
            put(img, x, y, c)

    # Velvet moss tuft highlights on top-left and front clumps
    tufts = [
        (3, 10, moss[4]), (4, 9, moss[5]), (5, 10, moss[4]), (6, 11, moss[3]),
        (2, 11, moss[3]), (4, 12, moss[3]), (7, 13, moss[2]), (9, 13, moss[3]),
        (26, 10, moss[3]), (27, 11, moss[3]), (28, 10, moss[2]), (25, 12, moss[2]),
        (22, 13, moss[2]), (14, 13, moss[2]), (18, 14, fol[1]), (11, 14, moss[1]),
    ]
    for tx, ty, tc in tufts:
        put(img, tx, ty, tc)

    # Shadow cast by conch onto the moss
    hspan(img, 7, 25, 12, fol[0])
    hspan(img, 8, 24, 11, moss[0])
    put(img, 6, 11, moss[1])
    put(img, 26, 11, moss[0])

    # 3. Conch shell body (spire pointing left, broad body whorl center-right)
    # Rows define main shell silhouette (x1..x2)
    shell_spans = {
        1: (13, 19),
        2: (11, 22),
        3: (9, 24),
        4: (7, 26),
        5: (5, 27),
        6: (4, 28),
        7: (3, 28),
        8: (4, 28),
        9: (6, 27),
        10: (8, 26),
        11: (11, 24),
    }

    for y, (x1, x2) in shell_spans.items():
        for x in range(x1, x2 + 1):
            on_border = (
                x == x1
                or x == x2
                or y == 1
                or y == 11
                or (y - 1 in shell_spans and (x < shell_spans[y - 1][0] or x > shell_spans[y - 1][1]))
                or (y + 1 in shell_spans and (x < shell_spans[y + 1][0] or x > shell_spans[y + 1][1]))
            )
            if on_border:
                if y <= 4 and x <= 18:
                    c = mid[2]
                elif y >= 9 or x >= 25:
                    c = mid[0]
                else:
                    c = mid[1]
            else:
                # 3/4 top-down lighting: top plane (y <= 5) lit silver-green, front wall shaded
                nx = (x - 15.0) / 11.0
                ny = (y - 5.5) / 5.5
                light = -0.55 * nx - 0.85 * ny
                if light > 0.48:
                    c = mid[7]
                elif light > 0.22:
                    c = mid[6]
                elif light > -0.05:
                    c = steel[5] if (x + y) % 3 == 0 else mid[5]
                elif light > -0.32:
                    c = mid[4]
                elif light > -0.58:
                    c = mid[3]
                else:
                    c = mid[2]
            put(img, x, y, c)

    # Tapered spire tip on the far left (3/4 coiled apex)
    put(img, 2, 7, mid[1])
    put(img, 3, 6, mid[2])
    put(img, 3, 7, mid[5])
    put(img, 3, 8, mid[1])
    put(img, 4, 6, mid[6])
    put(img, 4, 7, mid[4])
    put(img, 5, 5, mid[5])
    put(img, 5, 6, mid[7])
    put(img, 5, 7, mid[3])

    # Segment sutures / whorl ribs curving from top plane down front face
    # Whorl 1 (near apex)
    for px, py, pc in [(6, 5, mid[2]), (6, 6, mid[3]), (6, 7, mid[2]), (7, 8, mid[1])]:
        put(img, px, py, pc)
    # Whorl 2
    for px, py, pc in [(9, 3, mid[3]), (9, 4, mid[4]), (8, 5, mid[3]), (8, 6, mid[3]), (9, 7, mid[2]), (9, 8, mid[1]), (10, 9, mid[1])]:
        put(img, px, py, pc)
    # Whorl 3 (major suture separating spire from large body whorl)
    for px, py, pc in [(13, 2, mid[3]), (12, 3, mid[4]), (12, 4, mid[3]), (11, 5, mid[3]), (11, 6, mid[2]), (12, 7, mid[2]), (12, 8, mid[2]), (13, 9, mid[1]), (14, 10, mid[1])]:
        put(img, px, py, pc)

    # 4. High spiral ridge / crest sweeping across the top back of the shell
    ridge_crest = [
        (5, 6, mid[7]),
        (7, 5, P["coolwhite"][5]),
        (8, 5, mid[7]),
        (10, 4, P["coolwhite"][5]),
        (11, 4, mid[7]),
        (13, 3, P["coolwhite"][5]),
        (14, 3, P["coolwhite"][5]),
        (15, 3, mid[7]),
        (16, 2, P["coolwhite"][5]),
        (17, 2, mid[7]),
        (18, 3, P["coolwhite"][5]),
        (19, 3, mid[7]),
        (20, 4, P["coolwhite"][5]),
        (21, 4, mid[6]),
        (22, 5, mid[6]),
        (23, 5, mid[5]),
    ]
    for rx, ry, rc in ridge_crest:
        put(img, rx, ry, rc)
        # Sharp dark drop-off immediately below the high ridge for unmistakable 3D relief
        if ry + 1 <= 9:
            put(img, rx, ry + 1, mid[3] if rx < 17 else mid[2])

    # Raised silver-pearlescent nodules along the spiral crest
    for kx, ky in [(7, 4), (10, 3), (14, 2), (18, 2), (21, 3)]:
        put(img, kx, ky, steel[6])
        put(img, kx, ky - 1, mid[2])

    # Silvery luster streaks on the upper dome
    for sx, sy in [(15, 5), (16, 5), (17, 4), (14, 6), (16, 6)]:
        put(img, sx, sy, steel[6])

    # 5. Wide peach-colored aperture (opening) facing front-right (x=16..28, y=5..11)
    # Outer flared lip of the aperture
    lip_outer = [
        (19, 5, kin[4]), (20, 5, kin[5]), (21, 5, kin[5]), (22, 5, kin[4]), (23, 5, aka[7]),
        (24, 5, aka[6]), (25, 5, aka[6]), (26, 5, aka[5]),
        (27, 6, aka[6]), (28, 6, aka[3]),
        (28, 7, aka[5]), (29, 7, aka[2]),
        (28, 8, aka[5]), (29, 8, aka[1]),
        (27, 9, aka[5]), (28, 9, aka[1]),
        (25, 10, aka[5]), (26, 10, aka[4]), (27, 10, aka[1]),
        (18, 11, mid[1]), (19, 11, aka[3]), (20, 11, aka[4]), (21, 11, aka[4]),
        (22, 11, aka[3]), (23, 11, aka[2]), (24, 11, aka[1]), (25, 11, aka[0]),
    ]
    for lx, ly, lc in lip_outer:
        put(img, lx, ly, lc)

    # Peach interior gradient: deep dark throat on inner-left, glowing warm peach flaring right
    aperture_rows = {
        6: (18, 26),
        7: (16, 27),
        8: (16, 27),
        9: (17, 26),
        10: (18, 24),
    }
    for y, (ax1, ax2) in aperture_rows.items():
        for x in range(ax1, ax2 + 1):
            # Inner shell columella boundary on left of opening
            if x == ax1:
                c = mid[2] if y <= 8 else mid[1]
            elif x <= ax1 + 2 and 7 <= y <= 9:
                # Deep hollow throat inside the spiral
                c = aka[1] if x == ax1 + 1 else aka[2]
            elif x <= ax1 + 4:
                c = aka[4] if y <= 8 else aka[3]
            elif x <= ax2 - 2:
                c = aka[6] if y <= 8 else aka[5]
            else:
                # Bright flared inner peach lip catching top-left light
                c = aka[7] if y <= 8 else aka[6]
            put(img, x, y, c)

    # Pearly inner lip highlight & columella fold
    put(img, 17, 6, kin[4])
    put(img, 16, 7, kin[3])
    put(img, 24, 6, kin[5])
    put(img, 25, 6, kin[5])
    put(img, 26, 7, aka[7])
    put(img, 26, 8, aka[7])
    put(img, 18, 8, aka[0])  # deepest shadow pit inside whorl

    return img


def draw_stag_fiddle():
    """fa-elven-stag-fiddle: 16x48 px.
    Amber cello standing in a forked root cradle, antler-shaped pegbox above
    narrow neck, pale bridge across its hourglass belly.
    """
    img = Image.new("RGBA", (16, 48), (0, 0, 0, 0))

    fw = P["floorwood"]
    org = P["orange"]
    yel = P["yellow"]
    wood = P["wood"]
    dwood = P["darkwood"]
    crm = P["cream"]
    moss = P["moss"]
    ink = P["ink"]

    # 1. Ground contact shadow & mossy root base (y=41..47)
    hspan(img, 3, 12, 47, dwood[0])
    hspan(img, 1, 14, 46, dwood[0])
    hspan(img, 1, 14, 45, wood[0])
    hspan(img, 2, 13, 44, wood[1])

    # Top plane of splayed root base (3/4 view oval platform y=41..46)
    root_base = [
        (41, 4, 11),
        (42, 3, 12),
        (43, 2, 13),
        (44, 1, 14),
        (45, 1, 14),
        (46, 2, 13),
    ]
    for y, x1, x2 in root_base:
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == 46:
                c = dwood[0] if x >= 9 or y == 46 else dwood[1]
            elif y <= 43 and x <= 8:
                c = wood[4] if (x + y) % 2 == 0 else wood[3]
            elif y <= 44:
                c = wood[2] if x >= 10 else wood[3]
            else:
                c = dwood[2] if x <= 7 else dwood[1]
            put(img, x, y, c)

    # Gnarled root toes & tiny moss accents on cradle base
    put(img, 0, 45, dwood[1])
    put(img, 1, 44, wood[4])
    put(img, 15, 45, dwood[0])
    put(img, 14, 44, wood[2])
    put(img, 4, 46, wood[3])
    put(img, 5, 45, wood[4])
    put(img, 10, 45, wood[2])
    put(img, 3, 43, moss[3])
    put(img, 4, 44, moss[2])
    put(img, 12, 44, moss[1])

    # Endpin resting in a hollowed root socket at center (x=7..8, y=42..44)
    vspan(img, 7, 41, 44, crm[3])
    vspan(img, 8, 41, 44, crm[1])
    put(img, 7, 44, dwood[1])
    put(img, 8, 44, dwood[0])

    # Back fork prongs rising behind lower bouts before cello body is drawn
    for y in range(30, 43):
        # Left back root arm
        lx = 1 if y < 38 else 2
        put(img, lx, y, dwood[1])
        put(img, lx + 1, y, wood[3])
        # Right back root arm
        rx = 14 if y < 38 else 13
        put(img, rx, y, dwood[0])
        put(img, rx - 1, y, wood[2])

    # 2. Hourglass Amber Cello Body in 3/4 view (y=19..41)
    # 3/4 view: we see the arched top thickness / upper shoulder rim (y=19..22)
    # and subtle right-side rib thickness (1-2 px darker side wall on right edge)
    body_profile = {
        19: (5, 10),   # top shoulder arch (top plane visible)
        20: (4, 11),   # top shoulder plane
        21: (3, 12),   # upper bout top edge
        22: (3, 12),   # upper bout
        23: (3, 12),   # upper bout widest
        24: (3, 12),   # upper bout lower
        25: (4, 11),   # taper into C-bout waist
        26: (5, 10),   # C-bout waist
        27: (5, 10),   # C-bout waist narrowest
        28: (4, 11),   # flare out to lower bout
        29: (3, 12),   # lower bout upper shoulder (top plane visible on lower bout flare!)
        30: (2, 13),   # lower bout
        31: (2, 13),
        32: (2, 13),   # lower bout widest
        33: (2, 13),
        34: (2, 13),
        35: (2, 13),
        36: (2, 13),
        37: (3, 12),
        38: (3, 12),
        39: (4, 11),
        40: (5, 10),   # bottom rib thickness
        41: (6, 9),    # bottom rim base
    }

    for y, (x1, x2) in body_profile.items():
        for x in range(x1, x2 + 1):
            is_left_out = (x == x1)
            is_right_out = (x == x2)
            is_top_rim = (y == 19 or (y == 20 and (x == x1 + 1 or x == x2 - 1)))
            is_bot_rim = (y >= 40)

            if is_left_out:
                c = fw[1] if y < 35 else fw[0]
            elif is_right_out:
                c = fw[0]
            elif x == x2 - 1 and y >= 21:
                # 3D side rib thickness on right side of cello
                c = fw[1] if y >= 28 else fw[2]
            elif is_bot_rim:
                # 3D bottom rib depth
                c = fw[0] if x >= 8 else fw[1]
            elif y in (19, 20):
                # Clearly visible 3/4 top plane of upper shoulders catching top-left light
                c = yel[4] if x <= 8 else org[4]
            elif y == 29 and (x == 3 or x == 11):
                # Lower bout shoulder top-plane catchlight
                c = yel[4] if x == 3 else org[4]
            else:
                # Arched amber spruce belly shading (bright top-left, warm orange-amber mid, rich brown-amber bottom-right)
                dx = (x - 6.2) / 4.5
                dy = (y - 26.0) / 12.0
                val = -0.55 * dx - 0.45 * dy + 0.2 * (1.0 - dx * dx)
                if val > 0.42:
                    c = org[5]
                elif val > 0.18:
                    c = org[4]
                elif val > -0.08:
                    c = fw[4]
                elif val > -0.32:
                    c = org[2]
                else:
                    c = fw[2]
            put(img, x, y, c)

    # Specular amber varnish gleam on upper-left bout & lower-left bout arch
    put(img, 5, 20, yel[5])
    put(img, 4, 21, yel[5])
    put(img, 5, 21, org[5])
    put(img, 4, 22, org[5])
    put(img, 3, 30, yel[4])
    put(img, 4, 30, org[5])
    put(img, 4, 31, org[5])
    put(img, 4, 32, org[4])

    # Dark f-holes flanking the bridge (x=4 and x=10, y=28..33)
    for fy in range(29, 34):
        put(img, 4, fy, fw[0])
        put(img, 10, fy, fw[0])
    put(img, 5, 29, fw[1])
    put(img, 3, 33, fw[1])
    put(img, 11, 29, fw[0])
    put(img, 9, 33, fw[0])

    # 3. Forked Root Cradle Arms clasping the lower bouts in front-3/4 view
    # Left front root fork curving up and around left lower bout (x=1..3, y=28..43)
    left_fork = [
        (2, 42, wood[3]), (2, 41, wood[3]), (1, 40, wood[2]), (2, 40, wood[4]),
        (1, 39, wood[1]), (2, 39, wood[4]), (1, 38, wood[1]), (2, 38, wood[3]),
        (1, 37, wood[1]), (2, 37, wood[4]), (0, 36, dwood[1]), (1, 36, wood[4]),
        (0, 35, dwood[1]), (1, 35, wood[4]), (0, 34, dwood[1]), (1, 34, wood[5]),
        (0, 33, dwood[2]), (1, 33, wood[5]), (1, 32, wood[5]), (2, 32, wood[3]),
        (1, 31, wood[4]), (2, 31, wood[5]), (1, 30, wood[3]), (2, 30, wood[6]),
        (2, 29, wood[5]),  # fork tip top-plane highlight
    ]
    for fx, fy, fc in left_fork:
        put(img, fx, fy, fc)

    # Right front root fork curving up and clasping right lower bout (x=13..15, y=29..43)
    right_fork = [
        (13, 42, wood[2]), (13, 41, wood[2]), (14, 40, dwood[1]), (13, 40, wood[2]),
        (14, 39, dwood[1]), (13, 39, wood[2]), (14, 38, dwood[0]), (13, 38, wood[3]),
        (14, 37, dwood[0]), (13, 37, wood[2]), (15, 36, dwood[0]), (14, 36, wood[2]),
        (15, 35, dwood[0]), (14, 35, wood[3]), (15, 34, dwood[0]), (14, 34, wood[3]),
        (15, 33, dwood[0]), (14, 33, wood[3]), (14, 32, wood[3]), (13, 32, dwood[2]),
        (14, 31, wood[2]), (13, 31, wood[4]), (14, 30, dwood[2]), (13, 30, wood[4]),
        (13, 29, wood[4]),  # right fork tip top-plane
    ]
    for fx, fy, fc in right_fork:
        put(img, fx, fy, fc)

    # Small root cradle cross-brace across very bottom front (y=40..42) without hiding cello belly
    put(img, 3, 41, wood[4])
    put(img, 4, 41, wood[3])
    put(img, 5, 42, wood[3])
    put(img, 10, 42, wood[2])
    put(img, 11, 41, wood[2])
    put(img, 12, 41, wood[1])

    # Sprouting leaf on left root fork for elven touch
    put(img, 0, 31, moss[3])
    put(img, 0, 30, moss[4])

    # 4. Narrow Neck, Fingerboard & Tailpiece (x=7..8, central axis)
    # Narrow neck rising above shoulders (y=11..19)
    for y in range(11, 20):
        put(img, 6, y, wood[2] if y < 18 else fw[2])   # neck wood left edge
        put(img, 7, y, dwood[3])                       # dark ebony/wood fingerboard left (lit)
        put(img, 8, y, dwood[1])                       # fingerboard right
        put(img, 9, y, dwood[0])                       # neck shadow edge

    # Fingerboard extending down over upper belly (y=20..27)
    for y in range(20, 28):
        put(img, 7, y, dwood[3] if y < 25 else dwood[2])
        put(img, 8, y, dwood[1])
    # Top nut at y=11 (pale bone)
    put(img, 7, 11, crm[5])
    put(img, 8, 11, crm[3])

    # Tailpiece below bridge (y=35..39)
    for y in range(35, 40):
        put(img, 7, y, dwood[3] if y == 35 else dwood[2])
        put(img, 8, y, dwood[1] if y < 39 else dwood[0])

    # 5. Pale Bridge across the hourglass belly (y=31..32, x=5..10) + Strings
    # Shadow cast by bridge onto amber belly below/right
    hspan(img, 6, 10, 33, fw[1])
    # Pale carved bone/maple bridge standing upright in 3/4 view (bright top edge at y=31, front face y=32)
    hspan(img, 5, 9, 31, crm[6])
    put(img, 10, 31, crm[4])
    put(img, 5, 32, crm[4])
    put(img, 6, 32, crm[3])
    put(img, 7, 32, fw[2])  # arched cutout under bridge center
    put(img, 8, 32, crm[4])
    put(img, 9, 32, crm[3])
    put(img, 10, 32, crm[2])

    # Fine pale strings running from nut (y=12) over bridge (y=31) to tailpiece (y=35)
    for y in range(12, 35):
        if y == 31:
            put(img, 7, y, P["white"][6])
            put(img, 8, y, crm[5])
        elif y % 2 == 0:
            put(img, 7, y, crm[4])
            put(img, 8, y, crm[2])

    # 6. Antler-shaped Pegbox crowning the narrow neck (y=1..10, branching stag antlers!)
    # Central stag-skull/crown pegbox body (x=6..9, y=6..10)
    for y in range(6, 11):
        put(img, 6, y, crm[2])
        put(img, 7, y, crm[5] if y <= 8 else crm[4])
        put(img, 8, y, crm[4] if y <= 7 else crm[3])
        put(img, 9, y, crm[1])
    # Pegbox dark hollow slot in center
    vspan(img, 7, 7, 9, dwood[1])
    put(img, 8, 8, dwood[0])
    # Top crown brow of pegbox (3/4 top surface)
    hspan(img, 6, 9, 5, crm[5])
    put(img, 7, 5, crm[6])

    # Left Stag Antler sweeping outward and branching upward (x=1..6, y=1..9)
    left_antler = [
        # Main beam sweeping left and up
        (5, 7, crm[4]), (4, 7, crm[5]), (3, 6, crm[5]), (2, 5, crm[6]),
        (2, 4, crm[6]), (2, 3, crm[5]), (3, 2, crm[6]), (3, 1, P["white"][6]),
        # Outer brow tine pointing left-up
        (1, 6, crm[5]), (1, 5, crm[6]), (0, 4, crm[6]),
        # Inner royal tine branching up-left
        (4, 5, crm[5]), (4, 4, crm[6]), (5, 3, crm[6]), (5, 2, P["white"][6]),
        # Dark underside outline of left antler (cream[0] / wood[2])
        (5, 8, crm[1]), (4, 8, crm[1]), (3, 7, crm[1]), (2, 6, crm[1]),
        (1, 7, crm[0]), (1, 4, crm[2]), (3, 3, crm[2]),
    ]
    for ax, ay, ac in left_antler:
        put(img, ax, ay, ac)

    # Right Stag Antler sweeping outward and branching upward (x=9..15, y=1..9)
    right_antler = [
        # Main beam sweeping right and up
        (10, 7, crm[3]), (11, 7, crm[4]), (12, 6, crm[4]), (13, 5, crm[5]),
        (13, 4, crm[5]), (13, 3, crm[5]), (12, 2, crm[5]), (12, 1, crm[6]),
        # Outer brow tine
        (14, 6, crm[3]), (14, 5, crm[4]), (15, 4, crm[5]),
        # Inner royal tine
        (11, 5, crm[4]), (11, 4, crm[5]), (10, 3, crm[5]), (10, 2, crm[6]),
        # Dark underside / right shadow edge of right antler
        (10, 8, crm[0]), (11, 8, crm[0]), (12, 7, crm[0]), (13, 6, crm[0]),
        (14, 7, crm[0]), (15, 5, crm[1]), (14, 3, crm[1]), (13, 2, crm[2]),
    ]
    for ax, ay, ac in right_antler:
        put(img, ax, ay, ac)

    # Golden tuning pegs nestled below the antlers (y=9..10)
    put(img, 5, 9, yel[4])
    put(img, 5, 10, yel[2])
    put(img, 10, 9, yel[3])
    put(img, 10, 10, yel[1])

    return img


def draw_riverstone_heron():
    """fa-elven-heron: 32x32 px.
    White riverstone heron folds its long neck over a flat polished back,
    with a pointed jade beak projecting sideways and one carved wing filling
    the near flank.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    wht = P["white"]
    cw = P["coolwhite"]
    stn = P["stone"]
    pav = P["pavement"]
    teal = P["teal"]
    mid = P["midori"]
    grn = P["green"]
    yel = P["yellow"]

    # 1. Soft opaque contact shadow & carved riverstone plinth/tucked feet base (y=25..30)
    fill_ellipse(img, 16.0, 28.0, 12.5, 2.6, pav[0])
    fill_ellipse(img, 15.5, 27.5, 11.2, 2.2, pav[1])

    # Smooth flat river-pebble base / folded legs tucked beneath stone sculpture (y=24..28)
    for y in range(25, 29):
        for x in range(6, 26):
            dx = (x - 15.5) / 10.0
            dy = (y - 26.5) / 2.2
            if dx * dx + dy * dy <= 1.0:
                if y == 28 or x >= 23 or (y == 27 and x >= 19):
                    c = stn[0]
                elif x <= 8 or y == 27:
                    c = stn[2]
                else:
                    c = stn[3] if x <= 14 else stn[2]
                put(img, x, y, c)

    # Subtle carved tucked leg/talon grooves on front-bottom stone base
    hspan(img, 10, 15, 27, stn[4])
    hspan(img, 16, 20, 27, stn[3])
    put(img, 9, 27, stn[1])
    put(img, 15, 27, stn[1])
    put(img, 21, 27, stn[0])

    # 2. Main White Riverstone Body (y=11..26, x=3..29)
    # 3/4 view sculpture: breast rounded on left (x=3..10), wide flat polished back
    # clearly visible on top plane (y=11..16, ~35% of body height), tapered tail on right (x=24..29),
    # deep rounded flank below (y=17..26).
    body_rows = {
        11: (9, 22),    # back edge of flat polished top plane
        12: (7, 24),    # flat polished back top plane
        13: (5, 26),    # flat polished back top plane
        14: (4, 28),    # flat polished back + tail tip top
        15: (3, 29),    # transition bevel between flat polished back and near flank
        16: (3, 29),    # upper flank & tail tip
        17: (3, 28),    # full breast to tail
        18: (3, 27),
        19: (3, 26),
        20: (4, 26),
        21: (4, 25),
        22: (5, 25),
        23: (6, 24),
        24: (7, 23),
        25: (9, 21),
        26: (11, 19),
    }

    for y, (x1, x2) in body_rows.items():
        for x in range(x1, x2 + 1):
            on_border = (
                x == x1
                or x == x2
                or y == 11
                or y == 26
                or (y - 1 in body_rows and (x < body_rows[y - 1][0] or x > body_rows[y - 1][1]))
                or (y + 1 in body_rows and (x < body_rows[y + 1][0] or x > body_rows[y + 1][1]))
            )
            if on_border:
                if y <= 14 and x <= 21:
                    c = wht[1]
                elif y >= 23 or x >= 25:
                    c = cw[0]
                else:
                    c = wht[0]
            else:
                if y <= 14:
                    # Flat polished top plane of the back! Bright gleaming white riverstone
                    if x <= 18 and y <= 13:
                        c = wht[6]
                    elif x <= 23:
                        c = wht[5]
                    else:
                        c = wht[4]
                elif y == 15:
                    # Sharp chamfered gleam along the edge of the flat polished back
                    c = wht[6] if x <= 21 else wht[4]
                else:
                    # Rounded riverstone front breast & near flank shading
                    nx = (x - 13.0) / 13.0
                    ny = (y - 15.0) / 11.0
                    if x <= 8 and y <= 20:
                        c = wht[5] if y <= 17 else wht[4]
                    elif ny < 0.38 and nx < 0.45:
                        c = wht[4]
                    elif ny < 0.65 and nx < 0.6:
                        c = wht[3]
                    elif ny < 0.82:
                        c = wht[2]
                    else:
                        c = wht[1]
            put(img, x, y, c)

    # Polished riverstone specular sheen streak diagonally across the flat back plane
    hspan(img, 10, 17, 12, wht[6])
    hspan(img, 8, 15, 13, wht[6])
    put(img, 20, 13, cw[5])
    put(img, 21, 13, cw[5])
    # Subtle riverstone mineral mottling on lower breast
    put(img, 5, 20, cw[3])
    put(img, 6, 21, wht[2])
    put(img, 7, 22, cw[2])

    # Tail feather stone grooves at right rear (x=24..28, y=15..18)
    line(img, 23, 15, 28, 15, wht[3])
    line(img, 23, 16, 27, 16, wht[1])
    line(img, 22, 17, 26, 17, wht[3])
    line(img, 22, 18, 25, 18, wht[0])

    # 3. Carved Wing filling the near flank (x=8..26, y=15..25)
    # Large bas-relief stone wing sweeping from rounded shoulder (x=8, y=16..22)
    # to layered primary feathers tapering toward the tail (x=25, y=17..21)
    wing_rows = {
        15: (10, 20),
        16: (8, 23),
        17: (7, 25),
        18: (7, 26),
        19: (7, 25),
        20: (7, 24),
        21: (8, 23),
        22: (8, 22),
        23: (9, 20),
        24: (11, 18),
    }
    for y, (wx1, wx2) in wing_rows.items():
        for x in range(wx1, wx2 + 1):
            if y == 15 or (x == wx1 and y <= 19):
                # Top-left carved relief bevel catching bright top-left light
                c = wht[6]
            elif y == 24 or (y == 23 and x >= 14) or x == wx2:
                # Deep carved undercut shadow beneath wing & feather tips
                c = wht[0] if x < 23 else cw[0]
            elif x <= 12 and y <= 20:
                # Smooth convex wing covert shoulder
                c = wht[5] if y <= 18 else wht[4]
            elif y <= 18:
                c = wht[4] if x <= 19 else wht[3]
            elif y <= 21:
                c = wht[3] if x <= 18 else wht[2]
            else:
                c = wht[2] if x <= 15 else wht[1]
            put(img, x, y, c)

    # Incised shadow groove around the carved wing shoulder so it pops unmistakably from the breast
    for gx, gy in [(7, 16), (6, 17), (6, 18), (6, 19), (6, 20), (7, 21), (7, 22), (8, 23), (9, 24), (10, 24)]:
        put(img, gx, gy, wht[1] if gy <= 19 else wht[0])

    # Covert shoulder arc (dividing smooth wing covert cap from long carved primaries)
    for cx, cy in [(13, 16), (14, 17), (14, 18), (14, 19), (13, 20), (13, 21), (12, 22)]:
        put(img, cx, cy, wht[1])
        put(img, cx + 1, cy, wht[5] if cy <= 19 else wht[4])

    # Four deeply carved primary feather tiers sweeping across the flank toward the right
    feather_grooves = [
        [(15, 17), (17, 17), (19, 17), (21, 17), (23, 17), (24, 17)],
        [(15, 19), (17, 19), (19, 19), (21, 19), (23, 19), (24, 19)],
        [(14, 21), (16, 21), (18, 21), (20, 21), (22, 21)],
        [(13, 23), (15, 23), (17, 23), (19, 23)],
    ]
    for groove in feather_grooves:
        for fx, fy in groove:
            put(img, fx, fy, wht[1] if fx < 20 else wht[0])
            if fy - 1 >= 16:
                put(img, fx, fy - 1, wht[5] if fy <= 19 and fx <= 20 else wht[4])

    # 4. Long S-Curved Neck Folded Back Over the Flat Polished Back + Head & Plume
    # Neck emerges from upper-left breast (x=4..8, y=10..15), curves gracefully up to
    # head crown (y=4..9, x=6..16), resting/folding back over the flat polished back!
    # Cast shadow of folded neck & head onto the flat polished back (x=8..19, y=11..13)
    hspan(img, 8, 18, 12, cw[2])
    hspan(img, 9, 19, 11, cw[1])
    put(img, 7, 13, cw[2])
    put(img, 8, 13, cw[3])

    # Lower neck loop rising from chest and folding back (x=3..9, y=7..15)
    neck_pixels = {
        14: (3, 7),
        13: (3, 7),
        12: (2, 7),
        11: (2, 7),
        10: (2, 8),
        9:  (3, 10),
        8:  (4, 15),
        7:  (5, 17),
        6:  (6, 17),
        5:  (7, 16),
        4:  (8, 14),
    }
    for y, (nx1, nx2) in neck_pixels.items():
        for x in range(nx1, nx2 + 1):
            is_edge = (
                x == nx1
                or x == nx2
                or y == 4
                or (y == 10 and x == 8)
                or (y == 9 and x >= 9)
            )
            if is_edge:
                if y <= 6 and x <= 13:
                    c = wht[2]
                elif x == nx1 and y <= 11:
                    c = wht[2]
                else:
                    c = wht[0]
            else:
                # Top-left lit white riverstone head & folded neck
                if y <= 6 or (x <= nx1 + 2 and y <= 11):
                    c = wht[6]
                elif y <= 8 and x <= 13:
                    c = wht[5]
                elif y <= 11:
                    c = wht[4]
                else:
                    c = wht[3]
            put(img, x, y, c)

    # Folded neck resting snugly back over the dorsal plane (inner S-fold crease!)
    # Crease shows the neck folded double over the upper back
    for fx, fy, fc in [
        (6, 11, wht[1]), (7, 10, wht[0]), (8, 10, wht[0]), (9, 10, wht[0]),
        (10, 10, wht[0]), (11, 9, wht[0]), (12, 9, wht[0]), (13, 9, wht[1]),
        (7, 11, wht[4]), (8, 11, wht[5]), (9, 11, wht[5]), (10, 11, wht[4]),
    ]:
        put(img, fx, fy, fc)

    # Swept-back carved stone heron occipital crest plumes trailing left from back of head (x=2..7, y=4..6)
    crest_plumes = [
        (7, 4, wht[5]), (6, 4, wht[6]), (5, 4, wht[6]), (4, 4, wht[4]), (3, 4, wht[2]),
        (6, 5, wht[5]), (5, 5, wht[3]), (4, 5, wht[5]), (3, 5, wht[4]), (2, 5, wht[1]),
        (5, 6, wht[2]), (4, 6, wht[1]),
    ]
    for px, py, pc in crest_plumes:
        put(img, px, py, pc)

    # Carved eye / jade-or-amber inlay eye on the head facing sideways right (x=13..14, y=6..7)
    put(img, 12, 6, wht[1])
    put(img, 13, 6, yel[4])   # golden-amber inlaid eye spark
    put(img, 14, 6, wht[0])
    put(img, 13, 7, wht[1])

    # 5. Pointed Jade Beak projecting sideways to the right over the flat polished back!
    # Head faces right while nestled over the back; long dagger-straight jade beak projects
    # sideways from x=16 to x=27 at y=6..9, hovering cleanly above the gleaming white back (y=11..14),
    # casting a crisp shadow onto the flat white stone back below it!
    # Shadow of jade beak on the flat polished back:
    hspan(img, 18, 25, 11, cw[2])
    hspan(img, 19, 24, 12, cw[3])

    # Jade beak (top ridge lit bright celadon-jade teal[5], mid green-jade teal[3]/teal[4], underside outline teal[0]/mid[0])
    # Base at x=16..17 (y=6..9), tapering sharply to a fine point at x=27 (y=7)
    beak_pixels = [
        # y=6 (upper culmen ridge catching top-left light)
        (16, 6, teal[2]), (17, 6, teal[5]), (18, 6, teal[5]), (19, 6, teal[5]),
        (20, 6, teal[4]), (21, 6, teal[4]), (22, 6, teal[3]),
        # y=7 (bright upper-mid jade facet tapering to razor tip at x=27)
        (16, 7, teal[4]), (17, 7, teal[5]), (18, 7, grn[5]), (19, 7, teal[5]),
        (20, 7, teal[5]), (21, 7, teal[4]), (22, 7, teal[4]), (23, 7, teal[5]),
        (24, 7, teal[4]), (25, 7, teal[4]), (26, 7, teal[3]), (27, 7, teal[1]),
        # y=8 (lower mandible & dark jade shadow line)
        (16, 8, teal[2]), (17, 8, teal[3]), (18, 8, teal[3]), (19, 8, teal[2]),
        (20, 8, teal[2]), (21, 8, teal[1]), (22, 8, teal[1]), (23, 8, teal[1]),
        (24, 8, teal[0]), (25, 8, teal[0]),
        # y=9 (underside outline at base of beak)
        (16, 9, teal[0]), (17, 9, teal[0]), (18, 9, teal[0]), (19, 9, teal[0]),
    ]
    for bx, by, bc in beak_pixels:
        put(img, bx, by, bc)

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-elven-silver-conch": (draw_silver_conch(), (32, 16)),
        "fa-elven-stag-fiddle": (draw_stag_fiddle(), (16, 48)),
        "fa-elven-heron": (draw_riverstone_heron(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA" or img.size != expected_size:
            raise ValueError(f"{sprite_id}: expected RGBA {expected_size}, got {img.mode} {img.size}")
        validate_sprite(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()