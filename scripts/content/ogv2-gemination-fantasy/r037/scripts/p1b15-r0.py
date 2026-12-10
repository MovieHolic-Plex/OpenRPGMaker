import math
import os
import random
import sys
from collections import deque
from PIL import Image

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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(h):
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


VALID_RGBS = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def put(px, x, y, hex_color, w=32, h=32):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = hex_to_rgba(hex_color)


def is_boundary(mask, x, y):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if (x + dx, y + dy) not in mask:
            return True
    return False


def keep_connected(mask, seed):
    if seed not in mask:
        return mask
    visited = {seed}
    q = deque([seed])
    while q:
        cx, cy = q.popleft()
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nb = (cx + dx, cy + dy)
            if nb in mask and nb not in visited:
                visited.add(nb)
                q.append(nb)
    return visited


def draw_contact_shadow(px, cx, cy, rx, ry):
    p0 = PALETTE["pavement"][0]
    p1 = PALETTE["pavement"][1]
    for y in range(32):
        for x in range(32):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.72:
                put(px, x, y, p0)
            elif d <= 1.0:
                put(px, x, y, p1)


def draw_rain_drum():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    mid = PALETTE["midori"]
    tl = PALETTE["teal"]
    kr = PALETTE["kuro"]

    # 1. Opaque ground contact shadow
    draw_contact_shadow(px, 15.6, 28.0, 11.4, 2.3)

    # 2. Drum body: rounded shoulder -> pinched waist -> flared base
    hw_map = {
        11: 9,
        12: 9,
        13: 9,
        14: 9,
        15: 8,
        16: 7,
        17: 6,
        18: 5,
        19: 6,
        20: 7,
        21: 8,
        22: 9,
        23: 10,
        24: 10,
        25: 11,
        26: 11,
        27: 9,
        28: 6,
    }
    body_mask = set()
    for y, hw in hw_map.items():
        for x in range(15 - hw, 15 + hw + 1):
            body_mask.add((x, y))

    # Overhanging sunburst top masks (computed ahead to cast shadow onto body)
    top_face = set()
    for y in range(2, 13):
        for x in range(2, 29):
            if ((x - 15.0) / 13.0) ** 2 + ((y - 7.0) / 4.8) ** 2 <= 1.0:
                top_face.add((x, y))

    top_rim = set()
    for x, y in top_face:
        for dy in (1, 2):
            if (x, y + dy) not in top_face:
                top_rim.add((x, y + dy))
    overhang_all = top_face | top_rim

    # Render drum body with top-left cylindrical green-bronze shading
    for x, y in sorted(body_mask):
        if y >= 13 and is_boundary(body_mask, x, y):
            put(px, x, y, mid[0])
            continue

        hw = max(1, hw_map[y])
        u = (x - 15.0) / hw
        if u < -0.68:
            idx = 3
        elif u < -0.45:
            idx = 5
        elif u < -0.18:
            idx = 6
        elif u < 0.16:
            idx = 4
        elif u < 0.48:
            idx = 3
        elif u < 0.76:
            idx = 2
        else:
            idx = 1

        # Decorative waist molding and upper-flare bronze rings (curved in 3/4 view)
        y_waist_ring = 18 + (1 if abs(x - 15) <= 3 else 0)
        y_flare_ring = 21 + (1 if abs(x - 15) <= 5 else 0)
        if y == y_waist_ring:
            idx = min(6, idx + 1)
        elif y == y_waist_ring + 1:
            idx = max(1, idx - 1)
        elif y == y_flare_ring:
            idx = min(6, idx + 1)

        # Shadow directly beneath overhanging top
        if (x, y - 1) in overhang_all:
            col = mid[0]
        elif (x, y - 2) in overhang_all:
            col = mid[1]
        elif idx == 4 and y in (15, 21, 24) and -0.15 <= u <= 0.15:
            col = tl[3]
        else:
            col = mid[idx]

        put(px, x, y, col)

    # Pierce flared base with two dark rectangular openings
    # Left opening: x=9..12, y=22..25; Right opening: x=18..21, y=22..25
    for ox in (9, 18):
        is_left = ox == 9
        for y in range(22, 26):
            for x in range(ox, ox + 4):
                if y == 25:
                    # 3/4 inner bottom sill thickness
                    put(px, x, y, mid[2] if is_left else mid[1])
                elif is_left and x == ox + 3:
                    # Inner right wall thickness seen from top-left
                    put(px, x, y, mid[1])
                elif (not is_left) and x == ox:
                    # Inner left wall edge catching slight ambient light
                    put(px, x, y, mid[1])
                elif y == 22:
                    put(px, x, y, mid[0])
                else:
                    put(px, x, y, kr[0])
        # Subtle edge highlight on central pillar catching top-left light
        if is_left:
            for y in range(22, 26):
                put(px, ox + 4, y, mid[5])
        for x in range(ox, ox + 4):
            put(px, x, 21, mid[1] if x >= ox + 2 else mid[2])

    # 3. Render overhanging vertical rim lip
    for x, y in sorted(top_rim):
        if (x, y + 1) not in overhang_all or (x - 1, y) not in overhang_all or (x + 1, y) not in overhang_all:
            put(px, x, y, mid[0])
        else:
            u = (x - 15.0) / 13.0
            if u < -0.55:
                put(px, x, y, mid[4])
            elif u < -0.15:
                put(px, x, y, mid[6])
            elif u < 0.22:
                put(px, x, y, mid[4])
            elif u < 0.60:
                put(px, x, y, mid[3])
            else:
                put(px, x, y, mid[1])

    # 4. Render broad overhanging top face & sunburst relief
    for x, y in sorted(top_face):
        # Back/side silhouette outline
        if (
            (x, y - 1) not in overhang_all
            or (x - 1, y) not in overhang_all
            or (x + 1, y) not in overhang_all
        ):
            put(px, x, y, mid[0])
            continue
        # Front lip bevel edge
        if (x, y + 1) in top_rim:
            if x <= 12:
                put(px, x, y, mid[7])
            elif x <= 18:
                put(px, x, y, mid[6])
            elif x <= 23:
                put(px, x, y, mid[4])
            else:
                put(px, x, y, mid[3])
            continue

        dx = (x - 15.0) / 13.0
        dy = (y - 7.0) / 4.8
        r = math.hypot(dx, dy)
        light_bias = -dx * 0.6 - dy * 0.4

        if 0.76 <= r <= 0.88:
            # Outer raised concentric tympanum ring
            put(px, x, y, mid[6] if light_bias > 0.1 else (mid[5] if light_bias > -0.2 else mid[4]))
        elif 0.22 <= r < 0.76:
            # Recessed dark patina ring framing the sunburst rays
            put(px, x, y, mid[2] if light_bias >= -0.1 else tl[1])
        else:
            put(px, x, y, mid[4] if light_bias >= 0 else mid[3])

    # Explicit 8-ray sunburst star + central boss on top tympanum
    rays_bright = [
        # West & East cardinal rays
        (14, 7), (13, 7), (12, 7), (11, 7), (10, 7),
        (16, 7), (17, 7), (18, 7),
        # North & South foreshortened rays
        (15, 6), (15, 5), (15, 8), (15, 9),
        # NW & NE diagonal rays
        (13, 6), (11, 5), (10, 5),
        (17, 6), (19, 5),
        # SW & SE diagonal rays
        (13, 8), (11, 9),
        (17, 8),
    ]
    rays_mid = [
        (9, 7), (8, 7), (7, 7),
        (19, 7), (20, 7), (21, 7), (22, 7), (23, 7),
        (15, 4), (15, 10),
        (9, 4), (20, 5), (21, 4),
        (10, 9), (9, 10), (19, 9), (20, 9), (21, 10),
        # Ray base taper shoulders
        (12, 6), (12, 8), (18, 6), (18, 8),
    ]
    for rx, ry in rays_mid:
        if (rx, ry) in top_face:
            put(px, rx, ry, mid[5])
    for rx, ry in rays_bright:
        if (rx, ry) in top_face:
            put(px, rx, ry, mid[6])
    for rx, ry in ((14, 7), (13, 7), (15, 6), (13, 6)):
        put(px, rx, ry, mid[7])
    put(px, 15, 7, PALETTE["straw"][5])

    return img


def draw_saffron_lily(px, cx, cy):
    orng = PALETTE["orange"]
    yel = PALETTE["yellow"]
    red = PALETTE["red"]
    # 7x6 3/4 top-down cupped 5-petal saffron lily template
    template = [
        (-3, " .00.00."),
        (-2, " 0Y50540"),
        (-1, " 054r430"),
        (0,  " 05rPr30"),
        (1,  " .04330."),
        (2,  " ..030.."),
    ]
    cmap = {
        "0": orng[0],
        "2": orng[2],
        "3": orng[3],
        "4": orng[4],
        "5": orng[5],
        "Y": yel[5],
        "P": yel[4],
        "r": red[3],
    }
    for dy, row in template:
        chars = row.strip()
        for idx, ch in enumerate(chars):
            if ch != ".":
                put(px, cx - 3 + idx, cy + dy, cmap[ch])


def draw_crescent_planter():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    rng = random.Random(2026)

    wh = PALETTE["white"]
    sl = PALETTE["soil"]
    fl = PALETTE["foliage"]

    # 1. Ground contact shadow beneath square foot
    for y in range(28, 31):
        for x in range(8, 23):
            if y == 30 and (x <= 9 or x >= 21):
                continue
            if y == 28 and 10 <= x <= 20:
                put(px, x, y, PALETTE["pavement"][0])
            elif y == 29 and 9 <= x <= 21:
                put(px, x, y, PALETTE["pavement"][0])
            else:
                put(px, x, y, PALETTE["pavement"][1])

    # 2. Low square foot visible beneath the smooth curved front (x=10..20, y=25..29)
    for y in range(25, 30):
        for x in range(10, 21):
            if x in (10, 20) or y == 29:
                put(px, x, y, wh[0])
            elif y == 25:
                put(px, x, y, wh[5] if x <= 14 else wh[2])
            elif y == 26:
                put(px, x, y, wh[2] if x <= 14 else wh[1])
            else:
                # Lit flat square front face + 2px shaded right return bevel
                if x <= 13:
                    put(px, x, y, wh[5])
                elif x <= 16:
                    put(px, x, y, wh[4])
                elif x == 17:
                    put(px, x, y, wh[3])
                elif x == 18:
                    put(px, x, y, wh[2])
                else:
                    put(px, x, y, wh[1])

    # 3. Back rim & dark soil hollow inside planter (drawn behind leaves & lilies)
    for y in range(10, 17):
        for x in range(6, 25):
            if y == 10 and 7 <= x <= 23:
                put(px, x, y, wh[0])
            elif y == 11 and 6 <= x <= 24:
                put(px, x, y, wh[4] if x <= 15 else wh[3])
            elif 12 <= y <= 16:
                shade = sl[0] if y == 12 else sl[1]
                if rng.random() < 0.28:
                    shade = sl[2]
                put(px, x, y, shade)

    # 4. Lush arched lily foliage and stems in the soil bed
    leaf_blades = [
        # Left cluster behind/under left lily
        [(9, 15), (8, 14), (7, 13), (6, 12), (6, 11)],
        [(11, 16), (10, 15), (8, 15), (7, 14)],
        [(12, 11), (10, 9), (8, 8), (7, 7)],
        [(13, 10), (11, 8), (9, 7)],
        # Center stems & arching blades between the 3 lilies
        [(15, 16), (15, 14), (15, 12), (15, 10), (15, 9)],
        [(14, 16), (14, 14), (14, 12), (14, 10), (13, 9)],
        [(16, 16), (16, 14), (16, 12), (16, 10), (17, 9)],
        [(15, 15), (14, 15), (16, 15)],
        # Right cluster behind/under right lily
        [(21, 15), (22, 14), (23, 13), (24, 12), (24, 11)],
        [(19, 16), (20, 15), (22, 15), (23, 14)],
        [(18, 11), (20, 9), (22, 8), (23, 7)],
        [(17, 10), (19, 8), (21, 7)],
    ]
    leaf_pixels = set()
    for blade in leaf_blades:
        for bx, by in blade:
            leaf_pixels.add((bx, by))
            if 11 <= by <= 15 and 7 <= bx <= 23:
                leaf_pixels.add((bx, by + 1))

    for lx, ly in sorted(leaf_pixels):
        if is_boundary(leaf_pixels, lx, ly) and ly <= 13:
            put(px, lx, ly, fl[0])
        else:
            if lx < 14 and ly < 13:
                put(px, lx, ly, fl[5] if (lx + ly) % 2 == 0 else fl[4])
            elif lx <= 17:
                put(px, lx, ly, fl[4] if ly <= 12 else fl[3])
            else:
                put(px, lx, ly, fl[3] if ly <= 11 else fl[2])

    # 5. Three distinct saffron lilies framed between the crescent tips
    draw_saffron_lily(px, 15, 6)
    draw_saffron_lily(px, 10, 12)
    draw_saffron_lily(px, 20, 12)

    # 6. Front stone crescent: two upturned inward-hooking crescent horns + 3/4 front rim + smooth front
    front_crescent = set()

    # Upturned crescent horns (left x=2..6, right mirrored x=24..28)
    left_horn_rows = {
        5: (4, 5),
        6: (3, 5),
        7: (3, 5),
        8: (2, 4),
        9: (2, 4),
        10: (2, 5),
        11: (2, 5),
        12: (2, 6),
        13: (2, 6),
        14: (3, 6),
        15: (3, 7),
        16: (3, 9),
    }
    for y, (x0, x1) in left_horn_rows.items():
        for x in range(x0, x1 + 1):
            front_crescent.add((x, y))
            front_crescent.add((30 - x, y))

    # Front rim and smooth curved front wall across x=4..26
    col_spans = {
        0: (17, 25),
        1: (17, 25),
        2: (17, 25),
        3: (17, 25),
        4: (17, 24),
        5: (17, 24),
        6: (16, 23),
        7: (16, 22),
        8: (15, 21),
        9: (15, 20),
        10: (15, 19),
        11: (16, 18),
    }
    for dx, (yt, yb) in col_spans.items():
        for y in range(yt, yb + 1):
            front_crescent.add((15 - dx, y))
            front_crescent.add((15 + dx, y))

    # Render front crescent stone with crisp material outline, top-plane rim bevel, and smooth front belly
    for x, y in sorted(front_crescent):
        if is_boundary(front_crescent, x, y):
            put(px, x, y, wh[0])
            continue

        # Determine if pixel sits on the 3/4 top-facing rim plane or upturned horn bevel
        on_top_rim = ((x, y - 1) not in front_crescent) or ((x, y - 2) not in front_crescent and 7 <= x <= 23)
        on_bottom_curve = (x, y + 2) not in front_crescent and y >= 20

        if on_top_rim:
            if x <= 14:
                put(px, x, y, wh[6])
            elif x <= 20:
                put(px, x, y, wh[5])
            else:
                put(px, x, y, wh[4])
        elif on_bottom_curve:
            put(px, x, y, wh[2] if x <= 13 else wh[1])
        else:
            # Silky smooth front belly shaded from top-left
            u = (x - 15.0) / 13.0
            v = (y - 14.0) / 11.0
            shade_val = -u * 0.65 - v * 0.35
            if shade_val > 0.32:
                put(px, x, y, wh[6])
            elif shade_val > 0.05:
                put(px, x, y, wh[5])
            elif shade_val > -0.22:
                put(px, x, y, wh[4])
            elif shade_val > -0.48:
                put(px, x, y, wh[3])
            else:
                put(px, x, y, wh[2])

    return img


def in_palm_fan(x, y, hx, hy, rx, ry):
    if abs(x - hx) <= 2.6 and hy - 1.0 <= y <= hy + 2.0:
        return True, 3, 0.0, 0.15
    dx = (x - hx) / rx
    dy = (y - hy) / ry
    r = math.hypot(dx, dy)
    if r < 0.05:
        return True, 3, 0.0, r
    ang = math.degrees(math.atan2(-dy, dx))
    if ang < -60.0:
        ang += 360.0
    if ang < 6.0 or ang > 174.0:
        return False, 0, 0.0, r

    # 7 pleated radial palm leaflets across 168 degrees (24 degrees each)
    idx = int((ang - 6.0) // 24.0)
    idx = max(0, min(6, idx))
    center_ang = 18.0 + idx * 24.0
    s = (ang - center_ang) / 12.0
    abs_s = abs(s)

    if abs_s <= 0.56:
        r_max = 1.0 - 0.11 * ((abs_s / 0.56) ** 2)
    else:
        # Deep V-shaped notch between palm segments
        r_max = 0.89 - 0.25 * ((abs_s - 0.56) / 0.44)

    return (r <= r_max), idx, s, r / max(0.01, r_max)


def draw_fan_palm_lamp():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    yel = PALETTE["yellow"]
    orng = PALETTE["orange"]
    red = PALETTE["red"]
    crm = PALETTE["cream"]
    fw = PALETTE["floorwood"]

    # 1. Ground contact shadow
    draw_contact_shadow(px, 15.5, 28.3, 9.4, 2.1)

    # 2. Flaring brass pedestal (y=22..28, x=6..24)
    ped_hw = {22: 4, 23: 5, 24: 6, 25: 8, 26: 9, 27: 7, 28: 4}
    ped_mask = set()
    for y, hw in ped_hw.items():
        for x in range(15 - hw, 15 + hw + 1):
            ped_mask.add((x, y))

    for x, y in sorted(ped_mask):
        if is_boundary(ped_mask, x, y):
            put(px, x, y, yel[0])
            continue
        hw = max(1, ped_hw[y])
        u = (x - 15.0) / hw
        # Top-facing flare catches both top-left light and central golden flame light
        if abs(x - 15) <= 2 and y in (24, 25, 26):
            put(px, x, y, orng[5] if y == 25 else orng[4])
        elif u < -0.55:
            put(px, x, y, yel[4])
        elif u < -0.15:
            put(px, x, y, yel[5] if y in (25, 26) else yel[4])
        elif u < 0.25:
            put(px, x, y, orng[4] if y in (24, 25) else yel[3])
        elif u < 0.62:
            put(px, x, y, yel[2])
        else:
            put(px, x, y, yel[1])

    # 3. Broad upright brass palm leaf with 3/4 top-plane notched crown bevel
    front_leaf = {}
    back_bevel = set()
    for y in range(2, 22):
        for x in range(2, 29):
            inside, idx, s, rn = in_palm_fan(x, y, 15.0, 18.5, 13.0, 14.3)
            if inside:
                front_leaf[(x, y)] = (idx, s, rn)
            # 2px top-plane thickness bevel visible from 3/4 top-down camera
            if y <= 16:
                b_in1, _, _, _ = in_palm_fan(x, y + 2, 15.0, 18.5, 12.8, 14.3)
                b_in2, _, _, _ = in_palm_fan(x, y + 1, 15.0, 18.5, 12.9, 14.3)
                if b_in1 or b_in2:
                    back_bevel.add((x, y))

    union_leaf = keep_connected(set(front_leaf.keys()) | back_bevel, (15, 17))
    front_keys = set(front_leaf.keys()) & union_leaf

    for x, y in sorted(union_leaf):
        if is_boundary(union_leaf, x, y):
            put(px, x, y, yel[0])
            continue

        # Visible 3/4 top thickness bevel along the notched fan crown
        if (x, y) not in front_keys:
            if x <= 14:
                put(px, x, y, yel[5])
            elif x <= 19:
                put(px, x, y, orng[5])
            elif x <= 23:
                put(px, x, y, yel[4])
            else:
                put(px, x, y, yel[3])
            continue

        idx, s, rn = front_leaf[(x, y)]
        d_flame = math.hypot(x - 15.0, y - 15.2)

        # Deep warm bronze pocket immediately behind the flame for crisp contrast
        if d_flame <= 3.3:
            put(px, x, y, yel[1] if x >= 15 else yel[2])
            continue

        # Pleated radial facets & midribs catching top-left & warm gold flame light
        is_rib = abs(s) <= 0.17 and rn >= 0.24
        near_notch_edge = rn >= 0.80
        # Facet faces toward top-left or inward toward central flame
        lit_facet = (s > 0.0) if idx >= 4 else (s < 0.0 if idx <= 2 else s > -0.1)

        if is_rib:
            if idx >= 3 or d_flame <= 8.5:
                put(px, x, y, yel[5] if idx >= 3 else orng[5])
            else:
                put(px, x, y, yel[4])
        elif near_notch_edge:
            if idx >= 4:
                put(px, x, y, yel[5] if lit_facet else yel[4])
            elif idx == 3:
                put(px, x, y, yel[5] if s > 0 else orng[5])
            else:
                put(px, x, y, orng[5] if lit_facet else yel[3])
        elif lit_facet:
            if d_flame <= 8.0:
                put(px, x, y, orng[5] if d_flame <= 5.5 else orng[4])
            elif idx >= 4:
                put(px, x, y, yel[4])
            else:
                put(px, x, y, yel[3])
        else:
            if d_flame <= 6.5:
                put(px, x, y, orng[3] if idx >= 3 else yel[2])
            elif idx >= 5:
                put(px, x, y, yel[3])
            elif idx >= 2:
                put(px, x, y, yel[2])
            else:
                put(px, x, y, yel[1])

    # 4. Low flame cup projecting in front of the palm leaf (3/4 top-down oil bowl)
    cup_top = set()
    for y in range(17, 22):
        for x in range(9, 22):
            if ((x - 15.0) / 6.0) ** 2 + ((y - 19.2) / 2.2) ** 2 <= 1.0:
                cup_top.add((x, y))

    cup_body = set()
    for x, y in cup_top:
        for dy in (1, 2):
            if (x, y + dy) not in cup_top:
                cup_body.add((x, y + dy))
    # Front diya spout tip
    cup_body.update({(14, 22), (15, 22), (16, 22), (15, 23)})
    cup_all = cup_top | cup_body

    for x, y in sorted(cup_all):
        if is_boundary(cup_all, x, y):
            put(px, x, y, yel[0])
            continue

        if (x, y) in cup_body:
            if x <= 13:
                put(px, x, y, yel[5] if x <= 12 else yel[4])
            elif x <= 16:
                put(px, x, y, orng[5] if y == 21 else orng[4])
            elif x <= 18:
                put(px, x, y, yel[3])
            else:
                put(px, x, y, yel[2])
        else:
            # Top elliptical cup rim vs glowing oil pool
            on_rim = (
                (x, y - 1) not in cup_top
                or (x, y + 1) not in cup_top
                or (x - 1, y) not in cup_top
                or (x + 1, y) not in cup_top
            )
            if on_rim:
                if x <= 14:
                    put(px, x, y, yel[5])
                elif x <= 17:
                    put(px, x, y, orng[5])
                else:
                    put(px, x, y, yel[3])
            else:
                d_wick = abs(x - 15) + abs(y - 19)
                put(px, x, y, orng[3] if d_wick <= 2 else fw[1])

    # 5. Luminous warm gold flame rising from the low flame cup
    flame_pixels = [
        # Ruby-amber outer flame sheath for sharp readability against brass
        (13, 18, orng[2]), (17, 18, red[2]),
        (13, 17, orng[2]), (17, 17, red[2]),
        (13, 16, orng[2]), (17, 16, orng[1]),
        (13, 15, orng[2]), (16, 15, orng[2]),
        (14, 14, orng[3]), (16, 14, orng[2]),
        (14, 13, orng[3]), (16, 13, orng[2]),
        (15, 12, orng[4]), (16, 12, orng[2]),
        (15, 11, orng[3]),
        # Golden-orange mid flame
        (14, 19, orng[4]), (16, 19, orng[4]),
        (14, 16, orng[5]), (16, 16, orng[4]),
        (14, 15, orng[5]), (15, 13, orng[5]),
        # Sunlit yellow & white-hot flame core
        (15, 19, yel[5]),
        (14, 18, yel[5]), (15, 18, crm[6]), (16, 18, yel[5]),
        (14, 17, yel[5]), (15, 17, crm[6]), (16, 17, orng[5]),
        (15, 16, crm[6]),
        (15, 15, yel[5]),
        (15, 14, yel[5]),
    ]
    for fx, fy, fcol in flame_pixels:
        put(px, fx, fy, fcol)

    return img


def validate_sprite(img, sprite_id, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-temple-rain-drum": draw_rain_drum(),
        "fa-temple-crescent-planter": draw_crescent_planter(),
        "fa-temple-fan-palm-lamp": draw_fan_palm_lamp(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, (32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()