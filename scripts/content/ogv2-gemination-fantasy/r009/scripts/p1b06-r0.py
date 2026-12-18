import sys
import os
import math
import random
import pathlib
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


PALETTE = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
ALLOWED_RGB = {c[:3] for ramp in PALETTE.values() for c in ramp}


def put_px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def fill_ellipse_px(img, cx, cy, rx, ry, col):
    w, h = img.size
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if 0 <= x < w and 0 <= y < h:
                dx = (x - cx) / max(rx, 0.001)
                dy = (y - cy) / max(ry, 0.001)
                if dx * dx + dy * dy <= 1.0:
                    img.putpixel((x, y), col)


def draw_line_px(img, x0, y0, x1, y1, col):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put_px(img, x0, y0, col)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def apply_material_outline(mask_set, img, outline_col):
    w, h = img.size
    for (x, y) in mask_set:
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in mask_set:
                is_edge = True
                break
        if is_edge and 0 <= x < w and 0 <= y < h:
            img.putpixel((x, y), outline_col)


def draw_butterfly_wing_screen():
    """32x32 px: Single open hand fan shaped like paired butterfly wings in a forked plumwood stand."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    p = PALETTE

    # Contact shadow under stand base (opaque dark ramp shades)
    fill_ellipse_px(img, 15.5, 29.2, 10.5, 2.0, p["pavement"][0])
    fill_ellipse_px(img, 15.5, 29.0, 8.5, 1.4, p["ink"][0])

    # Back stand base (plumwood: cha / brick / wood dark plum-brown tones)
    # 3/4 view wooden base block: top plane at y=25..27, front thickness at y=28..29
    base_mask = set()
    for y in range(25, 30):
        for x in range(7, 25):
            # Rounded rectangular stand plinth
            if (x in (7, 24) and y in (25, 29)):
                continue
            base_mask.add((x, y))

    for (x, y) in base_mask:
        if y == 25:
            col = p["cha"][0]
        elif y == 26:
            col = p["cha"][4] if x < 17 else p["cha"][3]
        elif y == 27:
            col = p["cha"][3] if x < 16 else p["cha"][2]
        elif y == 28:
            col = p["cha"][2] if x < 16 else p["cha"][1]
        else:
            col = p["cha"][0]
        put_px(img, x, y, col)
    apply_material_outline(base_mask, img, p["cha"][0])
    # Top rim bevel highlight on stand plinth
    for x in range(9, 18):
        put_px(img, x, 26, p["cha"][5])

    # Back fork prongs (behind fan bottom)
    for y in range(21, 26):
        put_px(img, 11, y, p["cha"][1])
        put_px(img, 20, y, p["cha"][1])

    # Butterfly-wing fan body (32x32)
    # Pivot at (15.5, 23.0). Paired upper forewings (scalloped lilac tips) + lower hindwings.
    # 3/4 top-down: thick top scalloped crest/plane visible across upper arch, pleated fan face below.
    wing_mask = set()
    wing_info = {}  # (x,y) -> (r_norm, angle_deg, lobe_val, is_top_plane)

    cx, cy = 15.5, 22.5
    for y in range(2, 25):
        for x in range(1, 31):
            dx = x - cx
            dy = cy - y  # positive upwards
            if dy < -1.5:
                continue
            adx = abs(dx)
            angle = math.degrees(math.atan2(dy, adx))  # 90 is straight up, 0 is horizontal

            # Paired butterfly silhouette: central V-notch at 90 deg, big upper forewing lobe, scalloped outer tips, rounded lower hindwing
            if adx <= 1.2 and dy > 12:
                continue  # Central notch between wings

            # Forewing & hindwing radius profile
            if angle >= 32:
                # Upper forewing from 32 to 86 deg
                t = (angle - 32.0) / 58.0
                base_r = 14.5 + 5.2 * math.sin(t * math.pi * 0.92)
                # Central dip near 90 deg
                if angle > 74:
                    base_r -= (angle - 74) * 0.42
                # Scalloped tips along upper/outer margin (4 distinct scallops per wing)
                scallop = 1.15 * abs(math.sin((angle - 30.0) * 0.22))
                max_r = base_r + scallop
            elif angle >= -8:
                # Hindwing lobe from -8 to 32 deg (indent at ~30 deg between forewing and hindwing)
                t = (angle + 8.0) / 40.0
                base_r = 10.5 + 3.4 * math.sin(t * math.pi)
                scallop = 0.75 * abs(math.sin((angle + 8.0) * 0.28))
                max_r = base_r + scallop
            else:
                max_r = 0.0

            # Perspective foreshortening vertically for 3/4 view (slightly wider than tall)
            r = math.hypot(dx * 0.96, dy * 1.08)
            if r <= max_r and r >= 1.2:
                wing_mask.add((x, y))
                wing_info[(x, y)] = (r / max(max_r, 0.01), max_r - r, dx, dy, angle)

    # Color the butterfly fan silk (lilac / lavender / cream / pink-lilac)
    # Using navy[4..5], white[0..6], kinari[1..5], pink[1..5], concrete[1..4]
    for (x, y) in wing_mask:
        r_norm, dist_edge, dx, dy, angle = wing_info[(x, y)]
        is_left = dx < 0

        # 3/4 top thickness / scalloped lilac upper plane (top 25-35% of wing height & scalloped rim)
        if dist_edge < 3.6 and dy > 4:
            # Scalloped lilac tips!
            if dist_edge < 1.9:
                col = p["navy"][5] if is_left else p["white"][2]
                if dy > 13 and is_left:
                    col = p["white"][4]  # Bright top-left lit lilac crest
            else:
                col = p["navy"][4] if is_left else p["white"][1]
        elif r_norm > 0.62:
            # Mid-upper lilac-pink transition band with wing eyespots/markings
            col = p["pink"][4] if is_left else p["pink"][3]
            if (int(abs(dx)) + y) % 4 == 0 and dist_edge > 4.0:
                col = p["white"][5]  # Pearly butterfly spots near scalloped lilac tips
        elif r_norm > 0.30:
            # Inner creamy silk membrane with pleated fan shading
            pleat = int((angle + (15 if dx < 0 else 0)) // 12) % 2
            if is_left:
                col = p["kinari"][5] if pleat == 0 else p["kinari"][4]
            else:
                col = p["kinari"][4] if pleat == 0 else p["kinari"][2]
        else:
            # Deep base near dark ribs & pivot
            col = p["kinari"][3] if is_left else p["kinari"][1]

        put_px(img, x, y, col)

    # Wing outline using dark lilac-plum shade (ink[1] / concrete[0])
    apply_material_outline(wing_mask, img, p["ink"][1])

    # Highlight top-facing scalloped edge in 3/4 light (top-left brighter lilac/white)
    for (x, y) in wing_mask:
        if (x, y - 1) not in wing_mask and y < 16:
            if x < 16:
                put_px(img, x, y + 1, p["white"][5])
            else:
                put_px(img, x, y + 1, p["navy"][5])

    # Dark ribs converging at the front pivot (15..16, 23)
    rib_targets = [
        (4, 15), (5, 9), (9, 5), (13, 6),
        (18, 6), (22, 5), (26, 9), (27, 15)
    ]
    for tx, ty in rib_targets:
        steps = 14
        for s in range(1, steps - 2):
            rx = round(15.5 + (tx - 15.5) * (s / steps))
            ry = round(23.0 + (ty - 23.0) * (s / steps))
            if (rx, ry) in wing_mask:
                # Keep 1px inside outline
                if (rx, ry - 1) in wing_mask and (rx, ry + 1) in wing_mask:
                    rib_col = p["darkwood"][1] if rx >= 16 else p["darkwood"][2]
                    put_px(img, rx, ry, rib_col)

    # Central butterfly body / spine & front pivot pin
    for y in range(13, 24):
        put_px(img, 15, y, p["darkwood"][2])
        put_px(img, 16, y, p["darkwood"][0])
    # Delicate antennae curving from central spine notch
    put_px(img, 14, 11, p["ink"][1])
    put_px(img, 13, 10, p["ink"][2])
    put_px(img, 17, 11, p["ink"][0])
    put_px(img, 18, 10, p["ink"][1])

    # Front forked plumwood stand cradling the fan pivot!
    # Left fork arm, right fork arm, central stem meeting base at y=26
    fork_pixels = [
        # Stem into plinth
        (14, 25, p["cha"][3]), (15, 25, p["cha"][4]), (16, 25, p["cha"][2]), (17, 25, p["cha"][0]),
        (14, 26, p["cha"][2]), (15, 26, p["cha"][3]), (16, 26, p["cha"][1]), (17, 26, p["cha"][0]),
        # Fork Y-cradle
        (12, 23, p["cha"][4]), (13, 24, p["cha"][4]), (14, 24, p["cha"][3]),
        (17, 24, p["cha"][2]), (18, 24, p["cha"][1]), (19, 23, p["cha"][1]),
        # Left prong tip (top plane visible)
        (11, 20, p["cha"][6]), (12, 20, p["cha"][5]),
        (11, 21, p["cha"][4]), (12, 21, p["cha"][3]),
        (11, 22, p["cha"][3]), (12, 22, p["cha"][2]),
        # Right prong tip (top plane visible, slightly shaded)
        (19, 20, p["cha"][5]), (20, 20, p["cha"][4]),
        (19, 21, p["cha"][2]), (20, 21, p["cha"][1]),
        (19, 22, p["cha"][1]), (20, 22, p["cha"][0]),
    ]
    fork_coords = {(fx, fy) for fx, fy, _ in fork_pixels}
    # Outline fork arms selectively where needed
    for fx, fy, _ in fork_pixels:
        for nx, ny in ((fx - 1, fy), (fx + 1, fy), (fx, fy + 1)):
            if (nx, ny) not in fork_coords and ny <= 26 and ny >= 20:
                if ny >= 23 or nx in (10, 21):
                    put_px(img, nx, ny, p["cha"][0])
    for fx, fy, col in fork_pixels:
        put_px(img, fx, fy, col)

    # Front pivot rivet & gold/cream boss where dark ribs converge (15..16, 22..23)
    put_px(img, 15, 22, p["cream"][5])
    put_px(img, 16, 22, p["cream"][3])
    put_px(img, 15, 23, p["cream"][2])
    put_px(img, 16, 23, p["darkwood"][0])

    return img


def draw_dewdrop_pitcher_plant():
    """16x32 px: Plump mint-green pitcher upright from a rosette, broad pink lid leaf above dark mouth, silver dew bead on belly."""
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    p = PALETTE

    # Contact shadow at base (y=28..30)
    fill_ellipse_px(img, 7.5, 29.3, 6.2, 1.6, p["pavement"][0])
    fill_ellipse_px(img, 7.5, 29.0, 4.8, 1.1, p["green"][0])

    # Basal rosette leaves spreading in 3/4 view around base (y=23..29, x=1..14)
    rosette_leaves = [
        # Back-left leaf
        [(2, 25), (3, 24), (4, 24), (5, 25), (3, 25), (4, 25)],
        # Back-right leaf
        [(10, 25), (11, 24), (12, 24), (13, 25), (11, 25), (12, 25)],
        # Front-left leaf (lit top-left)
        [(1, 27), (2, 26), (3, 26), (4, 26), (5, 27), (2, 27), (3, 27), (4, 27), (3, 28), (4, 28)],
        # Front-right leaf (shaded right)
        [(10, 27), (11, 26), (12, 26), (13, 26), (14, 27), (11, 27), (12, 27), (13, 27), (11, 28), (12, 28)],
        # Front-center leaf tip
        [(6, 28), (7, 28), (8, 28), (9, 28), (6, 29), (7, 29), (8, 29), (9, 29), (7, 30), (8, 30)],
    ]
    rosette_mask = set()
    for leaf in rosette_leaves:
        for pt in leaf:
            rosette_mask.add(pt)

    for (x, y) in rosette_mask:
        if y <= 25:
            col = p["foliage"][3] if x < 8 else p["foliage"][2]
        elif x < 7:
            col = p["foliage"][5] if y == 26 else p["foliage"][4]
        elif x > 9:
            col = p["foliage"][3] if y == 26 else p["foliage"][2]
        else:
            col = p["foliage"][4] if y == 28 else p["foliage"][3]
        put_px(img, x, y, col)
    apply_material_outline(rosette_mask, img, p["foliage"][0])
    # Leaf highlights inside outline
    put_px(img, 3, 27, p["foliage"][5])
    put_px(img, 4, 27, p["foliage"][4])
    put_px(img, 7, 29, p["foliage"][4])
    put_px(img, 12, 27, p["foliage"][2])

    # Plump mint-green pitcher body (y=11..27)
    # 3/4 view: narrow neck under mouth (y=13..15), plump rounded belly (y=16..26)
    # Mint-green ramp: teal[0..5] + green[0..5] + midori[5..7]
    pitcher_rows = {
        13: (4, 11),
        14: (4, 11),
        15: (4, 11),
        16: (3, 12),
        17: (2, 13),
        18: (2, 13),
        19: (2, 13),
        20: (2, 13),
        21: (2, 13),
        22: (2, 13),
        23: (2, 13),
        24: (3, 12),
        25: (3, 12),
        26: (4, 11),
        27: (5, 10),
    }
    pitcher_mask = set()
    for y, (x0, x1) in pitcher_rows.items():
        for x in range(x0, x1 + 1):
            pitcher_mask.add((x, y))

    for (x, y) in pitcher_mask:
        x0, x1 = pitcher_rows[y]
        w = max(x1 - x0, 1)
        nx = (x - x0) / w  # 0.0 left to 1.0 right
        ny = (y - 13) / 14.0
        # Spherical belly lighting from top-left using mint shades (teal & green)
        dist_hi = math.hypot(nx - 0.30, ny - 0.42)
        if dist_hi < 0.24:
            col = p["teal"][5]  # Bright mint highlight (#a4dcc0)
        elif dist_hi < 0.48:
            col = p["green"][4] if (x + y) % 3 == 0 else p["teal"][4]  # Mint mid-light (#6cbca0 / #68bc74)
        elif nx < 0.72 and ny < 0.85:
            col = p["teal"][3]  # Rich mint-teal midtone (#3c9888)
        elif nx < 0.88:
            col = p["green"][2]  # Shaded green-mint (#247048)
        else:
            col = p["teal"][1]  # Deep core shadow (#144a50)
        put_px(img, x, y, col)

    apply_material_outline(pitcher_mask, img, p["teal"][0])

    # Subtle vertical pitcher wing-ribs on front-left & front-right
    for y in range(16, 24):
        if y % 2 == 0:
            put_px(img, 4, y, p["green"][5])
            put_px(img, 10, y, p["teal"][2])

    # 3/4 Top-Down Pitcher Mouth & Rolled Peristome Lip (y=9..14, x=3..12)
    # Visible dark oval opening on top plane!
    mouth_mask = set()
    for y in range(9, 15):
        for x in range(3, 13):
            dx = (x - 7.5) / 4.8
            dy = (y - 11.5) / 2.6
            if dx * dx + dy * dy <= 1.0:
                mouth_mask.add((x, y))

    # Striped pink/mint rolled peristome rim around dark interior mouth
    for (x, y) in mouth_mask:
        dx = (x - 7.5) / 3.2
        dy = (y - 11.3) / 1.4
        if dx * dx + dy * dy <= 1.0:
            # Deep dark pitcher mouth interior
            put_px(img, x, y, p["ink"][0] if y >= 11 else p["pink"][0])
        else:
            # Rolled glossy peristome collar (ribbed pink & mint)
            if y <= 11:
                col = p["pink"][3] if x % 2 == 0 else p["pink"][2]
            else:
                if x < 8:
                    col = p["pink"][4] if x % 2 == 0 else p["teal"][5]
                else:
                    col = p["pink"][3] if x % 2 == 0 else p["teal"][3]
            put_px(img, x, y, col)

    # Dark outline around outer peristome lip
    for (x, y) in mouth_mask:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in mouth_mask:
                if ny >= 13 and (x, y) in pitcher_mask:
                    put_px(img, x, y, p["pink"][1])
                else:
                    put_px(img, x, y, p["pink"][0])
                break

    # Back hinge stem connecting mouth to broad pink lid leaf
    put_px(img, 8, 8, p["pink"][1])
    put_px(img, 9, 8, p["pink"][0])

    # Broad pink lid leaf poised above the dark mouth (y=1..8, x=2..13)
    # 3/4 top-down view showing broad upper pink leaf blade tilted forward-left over the opening
    lid_rows = {
        1: (6, 10),
        2: (4, 12),
        3: (3, 13),
        4: (2, 13),
        5: (2, 13),
        6: (3, 12),
        7: (4, 10),
    }
    lid_mask = set()
    for y, (x0, x1) in lid_rows.items():
        for x in range(x0, x1 + 1):
            lid_mask.add((x, y))

    for (x, y) in lid_mask:
        # Top plane of broad pink lid leaf lit from top-left
        if y <= 3 and x <= 8:
            col = p["pink"][5]  # Bright pale pink highlight (#f4c8cc)
        elif x <= 9 and y <= 5:
            col = p["pink"][4]  # Soft rose pink (#e09aa8)
        elif x <= 11 and y <= 6:
            col = p["pink"][3]  # Mid pink (#c47088)
        else:
            col = p["pink"][2]  # Shaded pink (#984c6a)
        put_px(img, x, y, col)

    apply_material_outline(lid_mask, img, p["pink"][0])

    # Lid central vein & curled front tip detail
    put_px(img, 8, 3, p["pink"][3])
    put_px(img, 7, 4, p["pink"][3])
    put_px(img, 6, 5, p["pink"][4])
    put_px(img, 5, 2, p["pink"][5])
    put_px(img, 4, 3, p["pink"][5])

    # Silver bead of dew on its plump belly! (3x4 gleaming metallic/silver droplet at x=6..8, y=19..22)
    # Cast drop shadow on mint belly below/right of dew bead
    put_px(img, 8, 22, p["teal"][1])
    put_px(img, 9, 21, p["teal"][1])
    put_px(img, 7, 23, p["teal"][2])

    # Silver dewdrop (steel & coolwhite ramp)
    put_px(img, 7, 19, p["steel"][2])       # Top tip outline
    put_px(img, 6, 20, p["coolwhite"][5])   # Bright specular white-silver glint top-left
    put_px(img, 7, 20, p["steel"][6])       # Bright silver upper face
    put_px(img, 8, 20, p["steel"][3])       # Right edge
    put_px(img, 6, 21, p["steel"][5])       # Left silver body
    put_px(img, 7, 21, p["steel"][4])       # Core silver body
    put_px(img, 8, 21, p["steel"][1])       # Dark metallic right contour
    put_px(img, 7, 22, p["coolwhite"][4])   # Bottom refractive silver bounce highlight

    return img


def draw_strawberry_pincushion():
    """16x16 px: Plump scarlet felt strawberry resting sideways on green leaf collar, two pearl-headed pins on top, large cream seed stitches across front."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    p = PALETTE

    # Soft contact shadow under leaf collar & strawberry belly (y=14..15)
    for x in range(2, 15):
        put_px(img, x, 14, p["pavement"][0])
    for x in range(4, 13):
        put_px(img, x, 15, p["ink"][0])

    # Green felt leaf collar (calyx base resting flat underneath & curling up on one side, y=10..14)
    # Strawberry rests sideways (broad crown left/back, tapered tip right) on its green leaf collar
    collar_pixels = [
        # Left curling calyx leaves hugging the broad end of the sideways strawberry
        (1, 9), (2, 9),
        (1, 10), (2, 10), (3, 10),
        (1, 11), (2, 11), (3, 11), (4, 11),
        # Bottom spread leaf collar bed under the berry (y=12..14)
        (2, 12), (3, 12), (4, 12), (5, 12), (6, 12), (7, 12), (8, 12), (9, 12), (10, 12), (11, 12), (12, 12), (13, 12),
        (2, 13), (3, 13), (4, 13), (5, 13), (6, 13), (7, 13), (8, 13), (9, 13), (10, 13), (11, 13), (12, 13), (13, 13), (14, 13),
        (3, 14), (4, 14), (6, 14), (7, 14), (8, 14), (10, 14), (11, 14),
    ]
    collar_mask = set(collar_pixels)
    for (x, y) in collar_mask:
        if y <= 10:
            col = p["foliage"][5]
        elif y == 11:
            col = p["foliage"][4]
        elif y == 12:
            col = p["foliage"][4] if x < 8 else p["foliage"][3]
        elif y == 13:
            col = p["foliage"][3] if x < 9 else p["foliage"][2]
        else:
            col = p["foliage"][1]
        put_px(img, x, y, col)
    apply_material_outline(collar_mask, img, p["foliage"][0])
    # Leaf lobe highlights so green serrated collar reads crisply at 1x
    put_px(img, 2, 10, p["foliage"][6])
    put_px(img, 2, 11, p["foliage"][5])
    put_px(img, 3, 13, p["foliage"][4])
    put_px(img, 7, 13, p["foliage"][4])
    put_px(img, 11, 13, p["foliage"][3])

    # Plump scarlet felt strawberry resting sideways (broad rounded left crown x=2..8, plump tapered right tip x=9..14, y=4..12)
    # 3/4 top-down: visible rounded top plane (y=5..7) lit from top-left, plump front face (y=8..11) with large cream seed stitches
    berry_rows = {
        4: (4, 9),
        5: (3, 11),
        6: (2, 13),
        7: (2, 14),
        8: (2, 14),
        9: (2, 14),
        10: (3, 13),
        11: (3, 12),
        12: (5, 10),
    }
    berry_mask = set()
    for y, (x0, x1) in berry_rows.items():
        for x in range(x0, x1 + 1):
            berry_mask.add((x, y))

    for (x, y) in berry_mask:
        # Top plane (y=4..7) & front face (y=8..12), top-left lighting
        if y <= 6 and x <= 8:
            col = p["red"][4]  # Bright scarlet top plane (#d86a44)
        elif y <= 7 and x <= 10:
            col = p["red"][3]  # Rich scarlet (#b84434)
        elif y <= 9 and x <= 11:
            col = p["red"][2]  # Deep crimson-scarlet front (#8e2a30)
        else:
            col = p["red"][1]  # Shaded lower-right felt (#641a30)
        put_px(img, x, y, col)

    apply_material_outline(berry_mask, img, p["red"][0])

    # Soft felt top-left sheen highlight on upper plane
    put_px(img, 4, 5, p["red"][5])
    put_px(img, 5, 5, p["red"][5])
    put_px(img, 6, 5, p["red"][4])
    put_px(img, 3, 6, p["red"][4])

    # Small green calyx sepal star hugging the left crown of the sideways strawberry (x=2..4, y=6..10)
    sepal_pts = [
        (2, 6, p["foliage"][0]), (3, 6, p["foliage"][5]),
        (2, 7, p["foliage"][5]), (3, 7, p["foliage"][4]), (4, 7, p["foliage"][3]),
        (2, 8, p["foliage"][4]), (3, 8, p["foliage"][3]),
        (2, 9, p["foliage"][3]), (3, 9, p["foliage"][2]), (4, 9, p["foliage"][1]),
        (2, 10, p["foliage"][0]),
    ]
    for sx, sy, scol in sepal_pts:
        put_px(img, sx, sy, scol)

    # Large cream seed stitches across the front face (2px visible felt yarn stitches so they read unmistakably!)
    # Each stitch has a bright cream thread pixel + warm cream tail pixel
    stitches = [
        ((5, 7), (6, 7)),
        ((9, 7), (10, 7)),
        ((6, 9), (7, 9)),
        ((11, 9), (12, 9)),
        ((8, 10), (9, 10)),
    ]
    for (ax, ay), (bx, by) in stitches:
        put_px(img, ax, ay, p["cream"][6])
        put_px(img, bx, by, p["cream"][4])

    # Two pearl-headed pins embedded on top!
    # Pin 1 (left-top, tilted slightly left-up): pearl head at (4..6, 0..2), steel shaft into (6, 5)
    # Pin entry dimple in red felt
    put_px(img, 6, 5, p["red"][1])
    # Steel pin shaft 1
    put_px(img, 6, 4, p["steel"][5])
    put_px(img, 5, 3, p["steel"][3])
    # Round 3x3 pearl head 1 (outlined in dark warm white/concrete, gleaming white/cream top-left)
    pearl1 = [
        (4, 0, p["white"][1]), (5, 0, p["white"][1]),
        (3, 1, p["white"][1]), (4, 1, p["white"][6]), (5, 1, p["cream"][5]), (6, 1, p["white"][0]),
        (4, 2, p["white"][0]), (5, 2, p["white"][2]),
    ]
    for px, py, pcol in pearl1:
        put_px(img, px, py, pcol)

    # Pin 2 (right-top, tilted slightly right-up): pearl head at (10..12, 1..3), steel shaft into (9, 6)
    put_px(img, 9, 6, p["red"][1])
    # Steel pin shaft 2
    put_px(img, 10, 5, p["steel"][5])
    put_px(img, 10, 4, p["steel"][2])
    # Round pearl head 2
    pearl2 = [
        (10, 1, p["white"][1]), (11, 1, p["white"][1]),
        (9, 2, p["white"][1]), (10, 2, p["white"][6]), (11, 2, p["cream"][5]), (12, 2, p["white"][0]),
        (10, 3, p["white"][2]), (11, 3, p["white"][0]),
    ]
    for px, py, pcol in pearl2:
        put_px(img, px, py, pcol)

    return img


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
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely empty")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-butterfly-wing-screen", (32, 32), draw_butterfly_wing_screen()),
        ("fa-dewdrop-pitcher-plant", (16, 32), draw_dewdrop_pitcher_plant()),
        ("fa-strawberry-pincushion", (16, 16), draw_strawberry_pincushion()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()