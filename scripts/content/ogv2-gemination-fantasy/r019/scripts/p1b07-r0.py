import math
import os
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


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
VALID_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def is_border(mask, x, y):
    return (
        (x - 1, y) not in mask
        or (x + 1, y) not in mask
        or (x, y - 1) not in mask
        or (x, y + 1) not in mask
    )


def draw_reefed_sail():
    w, h = 48, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = random.Random(101)

    cr = PAL["cream"]
    rd = PAL["red"]
    pv = PAL["pavement"]
    asph = PAL["asphalt"]
    yl = PAL["yellow"]

    # Soft opaque contact shadow beneath the bundled roll
    for x in range(4, 45):
        put(img, x, 14, asph[0] if 7 <= x <= 42 else pv[0])
    for x in range(8, 42):
        put(img, x, 15, pv[1])
    put(img, 6, 15, pv[1])
    put(img, 7, 15, pv[0])
    put(img, 42, 15, pv[1])

    # Vertical bounds of bundled sail roll (pinched at ties x=11..14 and x=32..35)
    bounds = {}
    for x in range(2, 46):
        if x == 2:
            bounds[x] = (6, 11)
        elif x == 3:
            bounds[x] = (5, 12)
        elif x == 4:
            bounds[x] = (4, 12)
        elif 5 <= x <= 10:
            yt = 2 if 7 <= x <= 9 else 3
            bounds[x] = (yt, 13)
        elif 11 <= x <= 14:
            bounds[x] = (3, 13)
        elif 15 <= x <= 31:
            yt = 1 if 19 <= x <= 27 else 2
            bounds[x] = (yt, 13)
        elif 32 <= x <= 35:
            bounds[x] = (3, 13)
        elif 36 <= x <= 43:
            yt = 2
            yb = 14 if 38 <= x <= 42 else 13
            bounds[x] = (yt, yb)
        elif x == 44:
            bounds[x] = (3, 13)
        else:
            bounds[x] = (4, 12)

    roll_mask = set()
    for x, (yt, yb) in bounds.items():
        for y in range(yt, yb + 1):
            roll_mask.add((x, y))

    # Render cream sail bundle with clear 3/4 top plane (y_top+1 .. y_top+4) and front face
    for (x, y) in sorted(roll_mask):
        yt, yb = bounds[x]
        if is_border(roll_mask, x, y):
            put(img, x, y, cr[0])
            continue

        span = max(1, yb - yt)
        rel = (y - yt) / span

        # 3/4 top plane (~38% of height) vs curved front face
        if rel <= 0.24:
            col = cr[6] if (x < 36 and (x + y) % 5 != 0) else cr[5]
        elif rel <= 0.44:
            col = cr[5] if x < 34 else cr[4]
        elif rel <= 0.62:
            col = cr[4]
        elif rel <= 0.80:
            col = cr[3]
        else:
            col = cr[2] if y < yb - 1 else cr[1]

        # Subtle canvas weave texture
        if col == cr[4] and rng.random() < 0.14:
            col = cr[3]
        elif col == cr[5] and rng.random() < 0.10:
            col = cr[6]

        # Compression shading adjacent to the two ties
        if x in (10, 15, 31, 36) and yt + 1 <= y <= yb - 1:
            col = cr[2] if rel > 0.45 else cr[4]

        put(img, x, y, col)

    # Cinched left tail gathers
    put(img, 3, 7, cr[2])
    put(img, 4, 7, cr[3])
    put(img, 3, 9, cr[1])
    put(img, 4, 9, cr[2])
    put(img, 5, 9, cr[3])
    put(img, 4, 11, cr[1])

    # Longitudinal fold creases along the bundled canvas
    for x in range(6, 11):
        put(img, x, 7, cr[3])
    for x in range(16, 31):
        put(img, x, 8, cr[3] if x % 2 == 0 else cr[2])

    # Triangular flap draped across the top plane and hanging onto the front face
    # Spans x=16..30 at top, coming down to an apex at (23, 11)
    for x in range(16, 31):
        dx = abs(x - 23)
        y_apex = 11 - (dx * 7) // 7  # 11 at x=23, 4 at x=16 and x=30
        yt = bounds[x][0]

        # Drop shadow cast onto the roll right beneath the diagonal flap edges
        if y_apex + 1 < bounds[x][1]:
            put(img, x, y_apex + 1, cr[1] if dx <= 3 else cr[2])
        if dx <= 1 and y_apex + 2 < bounds[x][1]:
            put(img, x, y_apex + 2, cr[2])

        # Dark canvas outline along lower triangular edges of the flap
        put(img, x, y_apex, cr[0])

        # Fill the flap's top plane and draped front corner
        for y in range(yt + 1, y_apex):
            if y <= 4:
                # Top plane of triangular flap catching top-left light
                c = cr[6] if x <= 24 else cr[5]
            elif y <= 6:
                c = cr[5] if x <= 23 else cr[4]
            else:
                c = cr[5] if x < 23 else (cr[4] if x == 23 else cr[3])
            # Stitched hem 1px inside the triangular border
            if y == y_apex - 1 and dx >= 2:
                c = cr[3] if x > 23 else cr[4]
            put(img, x, y, c)

    # Small brass grommet at the triangular flap apex
    put(img, 23, 9, yl[3])
    put(img, 23, 10, yl[1])

    # Three deep folds at the near (right) end in 3/4 view (x=37..45, y=3..13)
    # Elliptical layered end-face with three distinct recessed canvas pockets
    for y in range(4, 13):
        put(img, 38, y, cr[2] if y > 8 else cr[3])

    # Fold 1 (upper deep pocket: y=4..5, x=39..43)
    for x in range(39, 44):
        put(img, x, 3, cr[5] if x <= 41 else cr[4])
        put(img, x, 4, cr[1] if 40 <= x <= 42 else cr[2])
    for x in range(40, 43):
        put(img, x, 5, cr[0])
    put(img, 39, 5, cr[1])
    put(img, 43, 5, cr[1])

    # Ridge between Fold 1 and Fold 2 (y=6)
    for x in range(38, 45):
        put(img, x, 6, cr[6] if x <= 40 else (cr[5] if x <= 42 else cr[4]))

    # Fold 2 (middle deep pocket: y=7..8, x=39..44)
    for x in range(39, 45):
        put(img, x, 7, cr[1] if 40 <= x <= 43 else cr[2])
    for x in range(40, 44):
        put(img, x, 8, cr[0])
    put(img, 39, 8, cr[1])
    put(img, 44, 8, cr[1])
    put(img, 37, 7, cr[2])

    # Ridge between Fold 2 and Fold 3 (y=9)
    for x in range(38, 45):
        put(img, x, 9, cr[5] if x <= 41 else (cr[4] if x <= 43 else cr[3]))

    # Fold 3 (lower deep pocket: y=10..11, x=39..43)
    for x in range(39, 44):
        put(img, x, 10, cr[1] if 40 <= x <= 42 else cr[2])
    for x in range(40, 43):
        put(img, x, 11, cr[0])
    put(img, 39, 11, cr[1])
    put(img, 43, 11, cr[1])
    put(img, 37, 10, cr[2])

    # Bottom rolled lip below Fold 3 (y=12..13)
    for x in range(38, 44):
        put(img, x, 12, cr[3] if x <= 41 else cr[2])
    for x in range(38, 43):
        put(img, x, 13, cr[1])

    # Re-enforce crisp outer outline at right tip
    for x, (yt, yb) in bounds.items():
        if x >= 38:
            put(img, x, yt, cr[0])
            put(img, x, yb, cr[0])
    for y in range(4, 13):
        if (45, y) in roll_mask:
            put(img, 45, y, cr[0])

    # Two broad red ties (each 4px wide, curving 1px forward in 3/4 cylinder wrap)
    for tx in (11, 32):
        tie_mask = set()
        for y in range(3, 14):
            shift = 1 if 6 <= y <= 10 else 0
            for dx in range(4):
                tie_mask.add((tx + dx + shift, y))

        for (x, y) in sorted(tie_mask):
            if is_border(tie_mask, x, y):
                put(img, x, y, rd[0])
            else:
                if y == 4:
                    c = rd[5] if x == tx + 1 else rd[4]
                elif y <= 6:
                    c = rd[4]
                elif y <= 9:
                    c = rd[3]
                elif y <= 11:
                    c = rd[2]
                else:
                    c = rd[1]
                put(img, x, y, c)

        # Tied knot bulge on front of each red strap
        put(img, tx + 2, 7, rd[5])
        put(img, tx + 3, 7, rd[4])
        put(img, tx + 2, 8, rd[4])
        put(img, tx + 3, 8, rd[2])
        put(img, tx + 2, 9, rd[1])
        put(img, tx + 3, 10, rd[0])

    return img


def draw_diving_bell():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    cu = PAL["orange"]
    st = PAL["steel"]
    bl = PAL["blue"]
    pv = PAL["pavement"]
    asph = PAL["asphalt"]

    cx = 15.5

    # Soft elliptical contact shadow at base (y=41..46)
    for y in range(40, 47):
        for x in range(1, 31):
            dx = (x - cx) / 14.2
            dy = (y - 43.2) / 3.2
            d = dx * dx + dy * dy
            if d <= 1.0:
                put(img, x, y, asph[0] if d < 0.68 else pv[0])

    # 1. Squat copper bell body & broad 3/4 top dome (y=9..39)
    copper_mask = set()
    for y in range(9, 40):
        if y <= 20:
            # Squat rounded upper dome
            t = (20.0 - y) / 11.0
            hw = 10.8 * math.sqrt(max(0.0, 1.0 - t * t * 0.88))
        else:
            # Gently tapering squat skirt down to flared iron rim
            t = (y - 20.0) / 18.0
            hw = 10.8 + 1.2 * t
        for x in range(32):
            # Bottom curves along front 3/4 ellipse above rim
            y_bot_limit = 35.5 + 3.5 * math.sqrt(max(0.0, 1.0 - ((x - cx) / 12.2) ** 2))
            if abs(x - cx) <= hw and y <= y_bot_limit:
                copper_mask.add((x, y))

    for (x, y) in sorted(copper_mask):
        if is_border(copper_mask, x, y):
            put(img, x, y, cu[0])
            continue

        # Compute 3D surface normal for top-left light (-0.58, -0.62, 0.52)
        nx = (x - cx) / 11.8
        if y < 21:
            ny = (y - 21.0) / 12.0
        else:
            ny = 0.08 * ((y - 21.0) / 17.0)
        nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))
        dot = -0.58 * nx - 0.62 * ny + 0.52 * nz

        if dot > 0.72:
            c = cu[5]
        elif dot > 0.50:
            c = cu[4]
        elif dot > 0.24:
            c = cu[3]
        elif dot > -0.04:
            c = cu[2]
        else:
            # Subtle reflected bounce light near far-right edge
            c = cu[2] if x >= 25 and y >= 20 else cu[1]

        put(img, x, y, c)

    # 3/4 Top-plane elliptical crown seam & rivets (locks 3/4 top-down perspective)
    for x in range(7, 25):
        for y in range(11, 20):
            if (x, y) not in copper_mask or is_border(copper_mask, x, y):
                continue
            ed = ((x - cx) / 8.2) ** 2 + ((y - 15.0) / 3.6) ** 2
            if 0.82 <= ed <= 1.16:
                put(img, x, y, cu[1] if y <= 15 else cu[2])
            elif 1.16 < ed <= 1.42 and y >= 16:
                put(img, x, y, cu[4] if x < 18 else cu[3])

    # Copper rivets around the top dome seam & vertical panel seams
    dome_rivets = [(8, 15), (11, 17), (15, 18), (20, 17), (23, 15), (11, 12), (20, 12)]
    for rx, ry in dome_rivets:
        if (rx, ry) in copper_mask:
            put(img, rx, ry, cu[5] if rx < 18 else cu[3])
            if (rx + 1, ry + 1) in copper_mask:
                put(img, rx + 1, ry + 1, cu[1])

    # Vertical curved copper plate seams on left and right flanks
    for y in range(19, 36):
        lx = 7 if y < 27 else 6
        rx_s = 24 if y < 27 else 25
        if (lx, y) in copper_mask and not is_border(copper_mask, lx, y):
            put(img, lx, y, cu[2])
            if y % 4 == 1:
                put(img, lx + 1, y, cu[5])
        if (rx_s, y) in copper_mask and not is_border(copper_mask, rx_s, y):
            put(img, rx_s, y, cu[0] if y % 2 == 0 else cu[1])
            if y % 4 == 1:
                put(img, rx_s - 1, y, cu[3])

    # 2. Flared heavy iron rim at base (y=34..44, x=2..29)
    rim_mask = set()
    for x in range(2, 30):
        ux = (x - cx) / 13.8
        if abs(ux) <= 1.0:
            arc = math.sqrt(max(0.0, 1.0 - ux * ux))
            # Top join of flared rim sweeps around bell skirt
            y_top_rim = int(round(34.5 + 3.6 * arc))
            # Thick weighted bottom edge sweeps down to y=44 in front
            y_bot_rim = int(round(38.0 + 6.0 * arc))
            for y in range(y_top_rim, y_bot_rim + 1):
                rim_mask.add((x, y))

    for (x, y) in sorted(rim_mask):
        if is_border(rim_mask, x, y):
            put(img, x, y, st[0])
            continue

        ux = (x - cx) / 13.8
        arc = math.sqrt(max(0.0, 1.0 - min(1.0, ux * ux)))
        y_top_rim = 34.5 + 3.6 * arc
        is_top_flare = (y - y_top_rim) <= 2.1

        if is_top_flare:
            # Upward-facing flared bevel catches top-left light strongly
            if x <= 10:
                c = st[5]
            elif x <= 17:
                c = st[4]
            elif x <= 23:
                c = st[3]
            else:
                c = st[2]
        else:
            # Vertical front lip of iron rim
            if x <= 8:
                c = st[3]
            elif x <= 15:
                c = st[4]
            elif x <= 21:
                c = st[2]
            else:
                c = st[1]
        put(img, x, y, c)

    # Heavy iron bolts along the flared rim
    for bx, by in [(5, 38), (9, 40), (13, 41), (18, 41), (22, 40), (26, 38)]:
        put(img, bx, by, st[6] if bx <= 14 else st[4])
        put(img, bx, by + 1, st[1])

    # 3. Thick iron mounting pad & lifting loop atop the dome (y=2..13)
    pad_mask = set()
    for y in range(9, 14):
        for x in range(10, 22):
            if ((x - cx) / 5.4) ** 2 + ((y - 11.2) / 2.3) ** 2 <= 1.0:
                pad_mask.add((x, y))

    for (x, y) in sorted(pad_mask):
        if is_border(pad_mask, x, y):
            put(img, x, y, st[0])
        else:
            c = st[5] if (x <= 14 and y <= 11) else (st[3] if x <= 17 else st[2])
            put(img, x, y, c)

    loop_mask = set()
    for y in range(2, 12):
        for x in range(10, 22):
            od = ((x - cx) / 5.6) ** 2 + ((y - 6.8) / 4.8) ** 2
            id_ = ((x - cx) / 2.1) ** 2 + ((y - 7.0) / 2.1) ** 2
            if od <= 1.0 and id_ > 1.0:
                loop_mask.add((x, y))

    for (x, y) in sorted(loop_mask):
        if is_border(loop_mask, x, y):
            put(img, x, y, st[0])
        else:
            if y <= 4 and x <= 16:
                c = st[6] if (x <= 14 and y == 3) else st[5]
            elif x <= 14:
                c = st[4]
            elif x <= 17:
                c = st[3]
            else:
                c = st[2] if y <= 6 else st[1]
            put(img, x, y, c)

    # 4. One deep blue porthole in the front (centered at x=15.5, y=27.0)
    pcx, pcy = 15.5, 27.0
    # Drop shadow cast by protruding bezel onto copper body
    for y in range(21, 35):
        for x in range(9, 24):
            sd = ((x - (pcx + 0.8)) / 6.6) ** 2 + ((y - (pcy + 1.1)) / 6.2) ** 2
            if sd <= 1.0 and (x, y) in copper_mask and not is_border(copper_mask, x, y):
                put(img, x, y, cu[0] if sd < 0.82 else cu[1])

    bezel_mask = set()
    glass_mask = set()
    for y in range(20, 34):
        for x in range(8, 24):
            d_out = ((x - pcx) / 6.3) ** 2 + ((y - pcy) / 5.9) ** 2
            d_in = ((x - pcx) / 4.1) ** 2 + ((y - pcy) / 3.8) ** 2
            if d_out <= 1.0:
                if d_in <= 1.0:
                    glass_mask.add((x, y))
                else:
                    bezel_mask.add((x, y))

    for (x, y) in sorted(bezel_mask):
        outer_edge = (
            (x - 1, y) not in bezel_mask and (x - 1, y) not in glass_mask
            or (x + 1, y) not in bezel_mask and (x + 1, y) not in glass_mask
            or (x, y - 1) not in bezel_mask and (x, y - 1) not in glass_mask
            or (x, y + 1) not in bezel_mask and (x, y + 1) not in glass_mask
        )
        inner_edge = (
            (x - 1, y) in glass_mask
            or (x + 1, y) in glass_mask
            or (x, y - 1) in glass_mask
            or (x, y + 1) in glass_mask
        )
        if outer_edge or inner_edge:
            put(img, x, y, st[0])
        else:
            if x + y <= 41:
                c = st[5]
            elif x + y <= 44:
                c = st[4]
            elif x + y <= 47:
                c = st[3]
            else:
                c = st[2]
            put(img, x, y, c)

    # Porthole frame rivets
    for bx, by in [(12, 23), (19, 23), (12, 31), (19, 31)]:
        if (bx, by) in bezel_mask:
            put(img, bx, by, st[5] if by == 23 else st[3])

    # Deep blue porthole glass with recessed shadow & crisp top-left glint
    for (x, y) in sorted(glass_mask):
        if x <= 14 and y <= 25 and ((x - 1, y) not in glass_mask or (x, y - 1) not in glass_mask):
            c = bl[0]
        elif (x - 17.2) ** 2 + (y - 28.8) ** 2 <= 4.2:
            c = bl[3]
        elif x + y >= 43:
            c = bl[2]
        else:
            c = bl[1]
        put(img, x, y, c)

    # Specular glass reflection glint at top-left
    put(img, 13, 25, bl[5])
    put(img, 14, 25, bl[4])
    put(img, 13, 26, bl[4])
    put(img, 15, 29, bl[3])

    return img


def draw_sea_hammock():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    wd = PAL["wood"]
    cr = PAL["cream"]
    rd = PAL["red"]
    sw = PAL["straw"]
    st = PAL["steel"]
    pv = PAL["pavement"]
    asph = PAL["asphalt"]

    # 1. Soft opaque contact shadows under front and back curved oak rocker runners
    for x in range(6, 42):
        u = (x - 23.5) / 18.0
        yb = int(round(24.0 - 3.6 * u * u))
        put(img, x, yb + 1, pv[1])

    for x in range(4, 44):
        u = (x - 23.5) / 20.0
        yf = int(round(29.0 - 4.8 * u * u))
        if yf + 1 < h:
            put(img, x, yf + 1, asph[0] if 12 <= x <= 35 else pv[0])
        if yf + 2 < h and 10 <= x <= 37:
            put(img, x, yf + 2, pv[1])

    # 2. Back half of freestanding oak rocker (far curved runner, cross-stretchers, back posts)
    back_wood = set()
    # Far curved rocker runner (x=5..42)
    for x in range(5, 43):
        u = (x - 23.5) / 18.5
        yc = int(round(23.2 - 3.8 * u * u))
        for dy in range(-1, 2):
            back_wood.add((x, yc + dy))

    # Left & right base cross-stretchers joining far runner to near runner
    for step in range(8):
        lx = 6 + step // 2
        ly = 24 - (step * 4) // 7
        rx = 41 - step // 2
        ry = 24 - (step * 4) // 7
        for dx in range(3):
            back_wood.add((lx + dx, ly))
            back_wood.add((lx + dx, ly + 1))
            back_wood.add((rx - dx, ry))
            back_wood.add((rx - dx, ry + 1))

    # Back-left upright post (rising from (7, 19) to (4, 3)) & back-right upright ((40, 19) to (43, 3))
    for y in range(3, 21):
        t = (20 - y) / 17.0
        lx = int(round(7.5 - 3.2 * t))
        rx = int(round(39.5 + 3.2 * t))
        for dx in range(3):
            back_wood.add((lx + dx, y))
            back_wood.add((rx - dx, y))

    # Raised top spreader end-bars connecting back uprights forward to front uprights (y=3..9)
    for step in range(7):
        # Left top beam from (4, 3) to (2, 8)
        bx_l = 4 - (step * 2) // 6
        by_l = 3 + step
        # Right top beam from (43, 3) to (45, 8)
        bx_r = 43 + (step * 2) // 6
        by_r = 3 + step
        for dx in range(3):
            for dy in range(2):
                back_wood.add((bx_l + dx, by_l + dy))
                back_wood.add((bx_r - dx, by_r + dy))

    for (x, y) in sorted(back_wood):
        if is_border(back_wood, x, y):
            put(img, x, y, wd[0])
        else:
            if (x, y - 1) not in back_wood or is_border(back_wood, x, y - 1):
                c = wd[5] if x < 38 else wd[4]
            elif y <= 10:
                c = wd[4] if x < 24 else wd[3]
            else:
                c = wd[3] if (x + y) % 4 != 0 else wd[2]
            put(img, x, y, c)

    # Iron hitch rings on the inside of the raised oak spreader beams
    for hx, hy in [(6, 7), (7, 7), (40, 7), (41, 7)]:
        put(img, hx, hy, st[4] if hy == 7 else st[2])
        put(img, hx, hy + 1, st[0])

    # 3. Rope clews suspending the hammock from the raised ends
    draw = ImageDraw.Draw(img)
    for ty in (7, 10, 13):
        draw.line([(6, 8), (10, ty + 1)], fill=sw[0])
        draw.line([(6, 7), (10, ty)], fill=sw[4] if ty == 7 else sw[3])
        draw.line([(41, 8), (37, ty + 1)], fill=sw[0])
        draw.line([(41, 7), (37, ty)], fill=sw[3] if ty == 7 else sw[2])

    # 4. Red-and-cream canvas hammock sagging between the ends (x=9..38)
    # 3/4 view clearly shows the wide concave interior sleeping bed (top plane)
    # AND the front hanging skirt with a broad red stripe along the near hem.
    hammock_mask = set()
    curve_info = {}
    for x in range(9, 39):
        u = max(-1.0, min(1.0, (x - 23.5) / 14.0))
        sag = 1.0 - u * u
        y_far = int(round(6.0 + 4.2 * sag))
        y_mid = int(round(13.0 + 4.4 * sag))
        y_bot = int(round(17.0 + 5.2 * sag))
        if x in (9, 38):
            y_far += 1
            y_bot -= 1
        curve_info[x] = (y_far, y_mid, y_bot)
        for y in range(y_far, y_bot + 1):
            hammock_mask.add((x, y))

    for (x, y) in sorted(hammock_mask):
        y_far, y_mid, y_bot = curve_info[x]

        # Determine whether this pixel is red material or cream material
        # Broad red stripe along the entire near hem (y >= y_mid),
        # matching red trim along far edge (y <= y_far + 1),
        # plus woven red stripes across the cream interior bed at x=19..20 and x=29..30
        is_near_red_hem = y >= y_mid
        is_far_red_trim = y <= y_far + 1
        # Curve transverse stripes slightly in 3/4 basin
        stripe_shift = 1 if (y - y_far) >= 3 and (y - y_far) <= 5 else 0
        is_cross_stripe = (x + stripe_shift) in (19, 20, 30, 31) and (y_far + 1 < y < y_mid)
        is_red = is_near_red_hem or is_far_red_trim or is_cross_stripe

        if is_border(hammock_mask, x, y):
            put(img, x, y, rd[0] if is_red else cr[0])
            continue

        if is_near_red_hem:
            # Broad red stripe along the near hem (4-5px tall front face + rolled lip)
            if y == y_mid:
                c = rd[5] if x <= 26 else rd[4]
            elif y == y_mid + 1:
                c = rd[4] if x <= 28 else rd[3]
            elif y < y_bot - 1:
                c = rd[3] if x <= 25 else rd[2]
            else:
                c = rd[2] if x <= 22 else rd[1]
            put(img, x, y, c)
        elif is_far_red_trim:
            put(img, x, y, rd[4] if x <= 25 else rd[3])
        elif is_cross_stripe:
            # Woven red canvas stripes dipping into the concave cream interior
            depth = (y - y_far) / max(1, (y_mid - y_far))
            if depth < 0.4:
                c = rd[4]
            elif depth < 0.78:
                c = rd[2] if depth > 0.55 else rd[3]
            else:
                c = rd[4]
            put(img, x, y, c)
        else:
            # Cream canvas interior sleeping bed (concave 3/4 top plane)
            depth = (y - y_far) / max(1, (y_mid - y_far))
            if depth < 0.35:
                c = cr[5] if x <= 28 else cr[4]
            elif depth < 0.62:
                c = cr[4] if x <= 24 else cr[3]
            elif depth < 0.82:
                # Deepest catenary trough crease
                c = cr[3] if x <= 20 else cr[2]
            else:
                # Rolled near crest right above the broad red hem
                c = cr[6] if x <= 24 else cr[5]
            put(img, x, y, c)

    # 5. Rolled pillow resting at the left end of the hammock (x=11..17, y=6..14)
    # Soft shadow cast by the rolled bolster onto the hammock interior
    for px in range(15, 19):
        for py in range(8, 15):
            if (px, py) in hammock_mask and not is_border(hammock_mask, px, py):
                if py < curve_info[px][1]:
                    put(img, px, py, cr[2] if px == 18 else cr[1])

    pillow_mask = set()
    for py in range(6, 15):
        # Bolster angled across left end of hammock in 3/4 view
        pcx_p = 14.2 - 0.18 * (py - 6)
        for px in range(10, 18):
            dx = (px - pcx_p) / 2.6
            dy = (py - 10.0) / 4.2
            if dx * dx + dy * dy <= 1.0:
                pillow_mask.add((px, py))

    for (x, y) in sorted(pillow_mask):
        if is_border(pillow_mask, x, y):
            put(img, x, y, cr[0])
        else:
            if y <= 8 and x <= 14:
                c = cr[6]
            elif x <= 14 and y <= 11:
                c = cr[5]
            elif y <= 12:
                c = cr[4]
            else:
                c = cr[3]
            put(img, x, y, c)

    # Rolled spiral tuck on the near-facing bolster end (around x=13..14, y=12..13)
    put(img, 13, 12, cr[1])
    put(img, 14, 12, rd[3])
    put(img, 13, 13, cr[4])
    put(img, 14, 13, cr[2])

    # 6. Front half of freestanding oak rocker (front posts, corner braces, curved near runner)
    front_wood = set()
    # Curved near oak rocker runner (x=3..44, lowest at center y=29, curving up to y=24 at tips)
    for x in range(3, 45):
        u = (x - 23.5) / 20.5
        yb = int(round(29.0 - 5.2 * u * u))
        thickness = 3 if 5 <= x <= 42 else 2
        for dy in range(thickness + 1):
            front_wood.add((x, yb - dy))

    # Front-left upright post ((5, 25) up to (2, 7)) & front-right upright ((42, 25) up to (45, 7))
    for y in range(7, 26):
        t = (25 - y) / 18.0
        lx = int(round(5.2 - 3.0 * t))
        rx = int(round(41.8 + 3.0 * t))
        for dx in range(3):
            front_wood.add((lx + dx, y))
            front_wood.add((rx - dx, y))

    # Angled oak knee braces joining front uprights to the curved rocker runner
    for step in range(6):
        front_wood.add((7 + step // 2, 21 + (step * 4) // 5))
        front_wood.add((6 + step // 2, 21 + (step * 4) // 5))
        front_wood.add((40 - step // 2, 21 + (step * 4) // 5))
        front_wood.add((41 - step // 2, 21 + (step * 4) // 5))

    for (x, y) in sorted(front_wood):
        if is_border(front_wood, x, y):
            put(img, x, y, wd[0])
            continue

        # Top bevel plane of rocker runner & post caps catches bright top-left light
        top_exposed = (x, y - 1) not in front_wood or is_border(front_wood, x, y - 1)
        if top_exposed:
            c = wd[6] if x <= 26 else wd[5]
        elif (x + 1, y) not in front_wood or is_border(front_wood, x + 1, y):
            c = wd[2] if x > 24 else wd[3]
        else:
            # Oak wood grain variation
            if (x * 3 + y) % 7 == 0:
                c = wd[5] if x < 30 else wd[4]
            elif (x + y * 2) % 6 == 0:
                c = wd[2]
            else:
                c = wd[4] if x < 32 else wd[3]
        put(img, x, y, c)

    # Extra bright top-cap highlight on front oak post finials
    put(img, 3, 8, wd[6])
    put(img, 4, 8, wd[6])
    put(img, 44, 8, wd[5])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in VALID_RGB:
                x = idx % expected_size[0]
                y = idx // expected_size[0]
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-pirate-reefed-sail", (48, 16), draw_reefed_sail),
        ("fa-pirate-diving-bell", (32, 48), draw_diving_bell),
        ("fa-pirate-sea-hammock", (48, 32), draw_sea_hammock),
    ]

    for sprite_id, size, builder in sprites:
        img = builder()
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()