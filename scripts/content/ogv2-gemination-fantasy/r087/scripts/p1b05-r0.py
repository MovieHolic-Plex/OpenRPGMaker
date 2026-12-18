import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, color)


def is_edge(x, y, mask):
    return (
        (x - 1, y) not in mask
        or (x + 1, y) not in mask
        or (x, y - 1) not in mask
        or (x, y + 1) not in mask
    )


def draw_contact_shadow_ellipse(img, cx, cy, rx, ry):
    ink = RAMPS["ink"]
    pav = RAMPS["pavement"]
    w, h = img.size
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.68:
                    put(img, x, y, pav[1])
                elif d2 > 0.35:
                    put(img, x, y, pav[0])
                else:
                    put(img, x, y, ink[0])


def make_spool_reading_table():
    """32x32: Round pale oak reading table narrowing to an hourglass waist above a broad foot,
    with one red folio open across the pale tabletop."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    oak = RAMPS["cedar"]
    red = RAMPS["red"]
    crm = RAMPS["cream"]

    # 1. Soft opaque contact shadow under the broad round foot
    draw_contact_shadow_ellipse(img, 16.0, 28.1, 10.6, 2.3)

    # 2. Hourglass spool pedestal & broad turned foot (y = 15..29)
    pedestal_hw = {
        15: 6,
        16: 6,
        17: 5,
        18: 4,
        19: 3,
        20: 3,
        21: 4,
        22: 5,
        23: 7,
        24: 9,
        25: 10,
        26: 10,
        27: 9,
        28: 7,
        29: 5,
    }
    ped_mask = set()
    for y, hw in pedestal_hw.items():
        for x in range(16 - hw, 15 + hw + 1):
            ped_mask.add((x, y))

    for (x, y) in sorted(ped_mask):
        hw = pedestal_hw[y]
        x1, x2 = 16 - hw, 15 + hw
        if is_edge(x, y, ped_mask):
            put(img, x, y, oak[0])
            continue
        u = (x - x1) / max(1, x2 - x1)
        if y <= 17:
            # Deep cast shadow directly under the overhanging tabletop
            col = oak[2] if u < 0.34 else oak[1]
        elif y in (18, 19, 20, 21):
            # Hourglass waist with turned cylindrical shading and subtle waist collar highlight
            if y == 20:
                col = oak[5] if u < 0.42 else (oak[4] if u < 0.7 else oak[2])
            else:
                col = oak[4] if u < 0.36 else (oak[3] if u < 0.68 else oak[1])
        elif y in (22, 23):
            # Lower hourglass flare
            col = oak[5] if u < 0.32 else (oak[4] if u < 0.62 else (oak[3] if u < 0.82 else oak[1]))
        elif y in (24, 25):
            # Broad foot upper turned top plane catching top-left light
            if 0.12 <= u < 0.36:
                col = oak[6]
            elif u < 0.60:
                col = oak[5]
            elif u < 0.80:
                col = oak[4]
            else:
                col = oak[2]
        else:
            # Broad foot front vertical rim (y = 26..28)
            if y == 26:
                col = oak[4] if u < 0.38 else (oak[3] if u < 0.68 else oak[2])
            else:
                col = oak[3] if u < 0.35 else (oak[2] if u < 0.68 else oak[1])
        put(img, x, y, col)

    # 3. Round pale oak tabletop (top plane y = 2..13 + 3px front rim apron down to y = 16)
    top_hw = {
        2: 6,
        3: 9,
        4: 11,
        5: 12,
        6: 13,
        7: 14,
        8: 14,
        9: 13,
        10: 12,
        11: 11,
        12: 9,
        13: 6,
    }
    top_plane_mask = set()
    col_ymax = {}
    for y, hw in top_hw.items():
        for x in range(16 - hw, 15 + hw + 1):
            top_plane_mask.add((x, y))
            col_ymax[x] = max(col_ymax.get(x, y), y)

    full_top_mask = set(top_plane_mask)
    apron_mask = set()
    for x, ym in col_ymax.items():
        for dy in (1, 2, 3):
            apron_mask.add((x, ym + dy))
            full_top_mask.add((x, ym + dy))

    for (x, y) in sorted(full_top_mask):
        if is_edge(x, y, full_top_mask):
            put(img, x, y, oak[0])
            continue

        ym = col_ymax[x]
        u = (x - 2) / 27.0
        if (x, y) in top_plane_mask:
            if y == ym:
                # Front bevel edge separating pale top surface from vertical rim
                col = oak[6] if u < 0.62 else (oak[5] if u < 0.85 else oak[4])
            else:
                # Pale oak tabletop with top-left light and subtle horizontal plank grain
                dist_tl = math.hypot((x - 9.0) / 11.0, (y - 5.5) / 5.5)
                if dist_tl < 0.85:
                    col = oak[6]
                elif u < 0.78 and y < 12:
                    col = oak[5]
                else:
                    col = oak[4]
                # Subtle oak grain lines
                if y in (5, 8, 11) and (x + y) % 5 != 0:
                    col = oak[5] if col == oak[6] else oak[4]
        else:
            # Vertical front tabletop rim/apron
            dy = y - ym
            if dy == 1:
                col = oak[4] if u < 0.42 else (oak[3] if u < 0.74 else oak[2])
            else:
                col = oak[3] if u < 0.36 else (oak[2] if u < 0.70 else oak[1])
        put(img, x, y, col)

    # 4. Open red folio lying across the pale tabletop (x = 7..24, y = 4..12)
    # Small contact shadow of folio onto the pale oak top
    hline(img, 9, 24, 12, oak[3])
    for sy in range(6, 12):
        if (25, sy) in top_plane_mask and not is_edge(25, sy, full_top_mask):
            put(img, 25, sy, oak[3])

    folio_mask = set()
    for y in range(4, 12):
        for x in range(7, 25):
            # Slight open-book silhouette: pinched 1px at top spine gutter, projecting 1px at bottom spine
            if y == 4 and (x in (7, 15, 16, 24)):
                continue
            if y == 11 and x in (7, 24):
                continue
            folio_mask.add((x, y))
    folio_mask.add((15, 12))
    folio_mask.add((16, 12))

    for (x, y) in sorted(folio_mask):
        if is_edge(x, y, folio_mask):
            put(img, x, y, red[0])
        elif x <= 8:
            put(img, x, y, red[4] if y <= 7 else red[3])
        elif x >= 23:
            put(img, x, y, red[2] if y <= 7 else red[1])
        elif y >= 11:
            put(img, x, y, red[3] if x < 15 else (red[1] if x in (15, 16) else red[2]))
        else:
            put(img, x, y, red[3] if x < 16 else red[2])

    # Open cream pages inside the red leather boards (x = 9..22, y = 5..10)
    for y in range(5, 10):
        # Left page (x = 9..14)
        for x in range(9, 15):
            col = crm[6] if (x <= 12 and y <= 7) else crm[5]
            put(img, x, y, col)
        # Spine crease / center gutter (x = 15..16)
        put(img, 15, y, crm[2] if y > 5 else crm[1])
        put(img, 16, y, crm[3] if y > 5 else crm[2])
        # Right page (x = 17..22)
        for x in range(17, 23):
            col = crm[5] if (x <= 19 and y <= 8) else crm[4]
            put(img, x, y, col)

    # Thick folio page sheaf along the lower edge (y = 10)
    hline(img, 9, 14, 10, crm[3])
    put(img, 15, 10, crm[1])
    put(img, 16, 10, crm[1])
    hline(img, 17, 22, 10, crm[2])

    # Rubricated initial & simulated script lines on the open pages
    put(img, 10, 6, red[3])
    for tx in (12, 13):
        put(img, tx, 6, crm[2])
    for tx in (10, 11, 13):
        put(img, tx, 8, crm[2])
    for tx in (18, 19, 21):
        put(img, tx, 6, crm[2])
    for tx in (18, 20, 21):
        put(img, tx, 8, crm[1])

    # Red silk bookmark ribbon draping out of the center gutter
    put(img, 15, 8, red[2])
    put(img, 15, 9, red[3])
    put(img, 15, 10, red[4])
    put(img, 15, 11, red[3])
    put(img, 14, 12, red[3])

    return img


def make_round_map_desk():
    """32x32: A blue half-globe rests curved side down in a walnut cradle,
    with its flat circular top forming a low writing desk and a thick cream journal at one edge."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wal = RAMPS["wood"]
    blu = RAMPS["blue"]
    crm = RAMPS["cream"]
    yel = RAMPS["yellow"]

    # 1. Ground contact shadow under cradle feet and cross-base
    draw_contact_shadow_ellipse(img, 16.0, 28.2, 12.2, 2.3)

    # 2. Rear-side walnut cradle posts clasping the upper rim (x = 2..4 and x = 27..29, y = 7..12)
    rear_cradle = set()
    for y in range(7, 13):
        for x in (2, 3, 4):
            if not (y == 7 and x == 2):
                rear_cradle.add((x, y))
        for x in (27, 28, 29):
            if not (y == 7 and x == 29):
                rear_cradle.add((x, y))
    for (x, y) in rear_cradle:
        if is_edge(x, y, rear_cradle):
            put(img, x, y, wal[0])
        elif x < 16:
            put(img, x, y, wal[5] if y <= 9 else wal[4])
        else:
            put(img, x, y, wal[3] if y <= 9 else wal[2])

    # 3. Blue half-globe curved lower bowl (curved side down, y = 9..24)
    bowl_hw = {
        9: 13,
        10: 13,
        11: 13,
        12: 13,
        13: 12,
        14: 12,
        15: 12,
        16: 11,
        17: 11,
        18: 10,
        19: 9,
        20: 8,
        21: 7,
        22: 6,
        23: 4,
        24: 2,
    }
    bowl_mask = set()
    for y, hw in bowl_hw.items():
        for x in range(16 - hw, 15 + hw + 1):
            bowl_mask.add((x, y))

    for (x, y) in sorted(bowl_mask):
        if is_edge(x, y, bowl_mask):
            put(img, x, y, blu[0])
            continue
        # Spherical lighting on lower hemisphere
        nx = (x - 15.5) / 13.0
        ny = (y - 9.5) / 15.0
        nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))
        dot = -0.55 * nx - 0.45 * ny + 0.70 * nz
        if dot > 0.66:
            col = blu[5]
        elif dot > 0.44:
            col = blu[4]
        elif dot > 0.18:
            col = blu[3]
        elif dot > -0.08:
            col = blu[2]
        else:
            col = blu[1]

        # Subtle painted globe latitude & converging meridian arcs on curved blue underside
        lat_y = 18 + (1 if 11 <= x <= 20 else 0)
        mer_left = round(15.5 - 0.42 * (24.5 - y))
        mer_right = round(15.5 + 0.42 * (24.5 - y))
        if y == lat_y or x in (mer_left, mer_right):
            if col == blu[4]:
                col = blu[3]
            elif col == blu[3]:
                col = blu[4] if x < 16 else blu[2]
            elif col == blu[2]:
                col = blu[1]
        put(img, x, y, col)

    # 4. Flat circular blue top forming a low writing desk (y = 3..14, 12px high ~ 43% of height)
    top_hw = {
        3: 6,
        4: 9,
        5: 11,
        6: 12,
        7: 13,
        8: 13,
        9: 13,
        10: 12,
        11: 11,
        12: 9,
        13: 6,
    }
    top_mask = set()
    col_ymax = {}
    for y, hw in top_hw.items():
        for x in range(16 - hw, 15 + hw + 1):
            top_mask.add((x, y))
            col_ymax[x] = max(col_ymax.get(x, y), y)

    for (x, y) in sorted(top_mask):
        ym = col_ymax[x]
        if (x, y - 1) not in top_mask or (x - 1, y) not in top_mask or (x + 1, y) not in top_mask:
            if y <= 8:
                put(img, x, y, blu[0])
                continue
        if y == ym:
            # Crisp front circular rim bevel separating flat desk top from curved bowl below
            put(img, x, y, blu[5] if x <= 18 else blu[4])
            if (x, y + 1) in bowl_mask:
                put(img, x, y + 1, blu[1] if 6 <= x <= 25 else blu[0])
            continue

        # Flat circular map-desk surface shading
        u = (x - 3) / 25.0
        v = (y - 3) / 10.0
        shade = 0.6 * u + 0.4 * v
        if shade < 0.30:
            col = blu[5]
        elif shade < 0.68:
            col = blu[4]
        else:
            col = blu[3]

        # Delicate inlaid nautical chart circle & rhumb crosshairs on flat blue desk top
        rx_i = (x - 14.5) / 8.5
        ry_i = (y - 8.0) / 3.4
        ring_d = rx_i * rx_i + ry_i * ry_i
        if 0.80 <= ring_d <= 1.12 and (x + y) % 2 == 0:
            col = blu[2] if col == blu[3] else blu[3]
        elif (y == 8 and 7 <= x <= 17) or (x == 12 and 5 <= y <= 11):
            col = blu[5] if col != blu[5] else blu[3]
        put(img, x, y, col)

    # Small inlaid brass compass rose star on the left-center map surface
    put(img, 12, 8, yel[4])
    for cx_p, cy_p in ((11, 8), (13, 8), (12, 7), (12, 9)):
        put(img, cx_p, cy_p, yel[3])

    # 5. Walnut cradle arms, lower cross-arch base, and four sturdy splayed feet
    cradle_mask = set()
    # Left & right curved cradle ribs hugging the lower bowl down into front splayed legs
    left_rib = {
        11: (2, 4),
        12: (2, 5),
        13: (3, 6),
        14: (3, 6),
        15: (3, 6),
        16: (4, 6),
        17: (4, 7),
        18: (4, 7),
        19: (5, 8),
        20: (5, 8),
        21: (5, 9),
        22: (5, 9),
        23: (5, 10),
        24: (5, 11),
        25: (4, 9),
        26: (4, 8),
        27: (4, 8),
        28: (4, 8),
        29: (5, 7),
    }
    for y, (x1, x2) in left_rib.items():
        for x in range(x1, x2 + 1):
            cradle_mask.add((x, y))
            cradle_mask.add((31 - x, y))

    # Lower curved walnut cross-stretcher supporting the bottom pole of the half-globe
    for x in range(8, 24):
        y_top_bar = 24 if 12 <= x <= 19 else 23
        for y in range(y_top_bar, y_top_bar + 4):
            cradle_mask.add((x, y))

    # Central carved walnut keystone bracket clasping the bottom front of the bowl
    for y in range(21, 28):
        for x in (15, 16):
            cradle_mask.add((x, y))
    for x in (14, 17):
        for y in range(23, 27):
            cradle_mask.add((x, y))

    for (x, y) in sorted(cradle_mask):
        if is_edge(x, y, cradle_mask):
            put(img, x, y, wal[0])
            continue
        if x in (15, 16) and 22 <= y <= 26:
            col = wal[5] if x == 15 and y <= 24 else wal[3]
        elif x < 14:
            # Left cradle arm & front-left leg lit from top-left
            if y <= 15:
                col = wal[5]
            elif y <= 23:
                col = wal[5] if (x - 3) <= 2 else wal[4]
            else:
                col = wal[4] if x <= 6 else wal[3]
        elif x > 17:
            # Right cradle arm & front-right leg shaded on right
            if y <= 16:
                col = wal[3]
            elif y <= 23:
                col = wal[3] if x <= 25 else wal[2]
            else:
                col = wal[2] if x <= 25 else wal[1]
        else:
            # Central stretcher bar
            col = wal[4] if y == 24 else (wal[3] if y == 25 else wal[2])
        put(img, x, y, col)

    # Small walnut rim-clasp lugs gripping the front-left and front-right rim of the flat desk
    for lx, ly, c_fill in (
        (5, 11, wal[5]),
        (6, 11, wal[4]),
        (5, 12, wal[3]),
        (25, 11, wal[3]),
        (26, 11, wal[2]),
        (26, 12, wal[1]),
    ):
        put(img, lx, ly, c_fill)

    # 6. Thick cream journal resting at the right-front edge of the circular desk (x = 18..25, y = 6..12)
    # Cast shadow of thick journal on the flat blue desk surface
    hline(img, 19, 25, 12, blu[1])
    put(img, 26, 9, blu[1])
    put(img, 26, 10, blu[1])

    journal_mask = set()
    for y in range(6, 12):
        for x in range(18, 26):
            if (y == 6 and x in (18, 25)) or (y == 11 and x in (18, 25)):
                continue
            journal_mask.add((x, y))

    for (x, y) in sorted(journal_mask):
        if is_edge(x, y, journal_mask):
            put(img, x, y, crm[0])
        elif y <= 8:
            # Flat top cream cover
            if y == 7 and x <= 22:
                put(img, x, y, crm[6])
            elif x <= 23:
                put(img, x, y, crm[5])
            else:
                put(img, x, y, crm[4])
        elif y == 9:
            # Cover front lip + raised spine band on left
            put(img, x, y, crm[6] if x == 19 else crm[4])
        else:
            # Thick layered page block / binding edge (y = 10)
            put(img, x, y, crm[4] if x == 19 else (crm[3] if x <= 22 else crm[2]))

    return img


def make_catercorner_folio_shelf():
    """32x48: A square walnut cabinet stands on one corner in a broad foot,
    with upright red folios filling its lower V and a single blue folio laid across them."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    wal = RAMPS["wood"]
    red = RAMPS["red"]
    blu = RAMPS["blue"]
    crm = RAMPS["cream"]

    # 1. Soft opaque contact shadow under the broad walnut foot (y = 43..46)
    draw_contact_shadow_ellipse(img, 15.5, 44.3, 12.6, 2.2)

    # 2. Broad walnut foot cradling the lower corner of the tilted square cabinet (y = 34..44)
    foot_mask = set()
    # Cradle cheeks rising to hug the lower angled cabinet walls (y = 34..37)
    for y in range(34, 38):
        for x in range(5, 11):
            if not (y == 34 and x in (5, 10)):
                foot_mask.add((x, y))
        for x in range(21, 27):
            if not (y == 34 and x in (21, 26)):
                foot_mask.add((x, y))
    # Main upper deck & waist of broad foot (y = 37..40, x = 5..26)
    for y in range(37, 41):
        for x in range(5, 27):
            foot_mask.add((x, y))
    # Stepped-out lower moulded plinth (y = 41..43, x = 4..27)
    for y in range(41, 44):
        for x in range(4, 28):
            foot_mask.add((x, y))
    # Left & right wide bracket feet at y = 44 (arched center cutout x = 11..20)
    for x in range(4, 11):
        foot_mask.add((x, 44))
    for x in range(21, 28):
        foot_mask.add((x, 44))

    for (x, y) in sorted(foot_mask):
        if is_edge(x, y, foot_mask):
            put(img, x, y, wal[0])
            continue
        u = (x - 4) / 23.0
        if y <= 37:
            # 3/4 horizontal top deck & cradle cheeks of the broad foot
            col = wal[5] if x < 16 else wal[3]
            if y == 37:
                col = wal[6] if x < 12 else (wal[4] if x > 19 else wal[3])
        elif y in (38, 39, 40):
            # Recessed foot waist
            col = wal[4] if u < 0.35 else (wal[3] if u < 0.68 else wal[2])
        elif y == 41:
            # Top bevel of lower plinth moulding
            col = wal[5] if u < 0.42 else (wal[4] if u < 0.72 else wal[3])
        else:
            # Front vertical plinth face & bracket feet
            col = wal[3] if u < 0.36 else (wal[2] if u < 0.70 else wal[1])
        put(img, x, y, col)

    # 3. Square walnut cabinet standing on one corner (3/4 top-down perspective)
    # Receding top planes: ridge runs y = 2..14 (13px front-to-back depth ~ 31% of total height)
    # Front diamond face: outer peak y = 15, left/right corners (2, 28..29) & (29, 28..29), bottom corner (15..16, 42)
    top_left_roof = set()
    top_right_roof = set()
    for x in range(2, 16):
        y_back = 2 + (15 - x)
        y_front = 14 + (15 - x)
        for y in range(y_back, y_front + 1):
            top_left_roof.add((x, y))
    for x in range(16, 30):
        y_back = 2 + (x - 16)
        y_front = 14 + (x - 16)
        for y in range(y_back, y_front + 1):
            top_right_roof.add((x, y))

    front_outer_diamond = set()
    for y in range(15, 43):
        if y <= 28:
            d = y - 15
            x1, x2 = 15 - d, 16 + d
        else:
            d = y - 29
            x1, x2 = 2 + d, 29 - d
        for x in range(x1, x2 + 1):
            front_outer_diamond.add((x, y))

    # Inner diamond cavity (3px diagonal walnut wall thickness: y = 19..38, x = 6..25)
    inner_cavity = set()
    for y in range(19, 39):
        if y <= 28:
            d = y - 19
            x1, x2 = 15 - d, 16 + d
        else:
            d = y - 29
            x1, x2 = 6 + d, 25 - d
        for x in range(x1, x2 + 1):
            inner_cavity.add((x, y))

    cabinet_wood_mask = (top_left_roof | top_right_roof | front_outer_diamond) - inner_cavity

    # Paint shadowed walnut interior cavity first (visible above the books at y = 19..24)
    for (x, y) in sorted(inner_cavity):
        if x in (11, 16, 20):
            # Subtle vertical back-panel plank grooves
            put(img, x, y, wal[0])
        elif x < 15 and y <= 24:
            # Recessed inner wall deep shadow under upper-left overhang
            put(img, x, y, wal[1])
        else:
            put(img, x, y, wal[2] if (x >= 16 and 21 <= y <= 26) else wal[1])

    # Paint cabinet receding 3/4 roof planes & front diamond frame
    for (x, y) in sorted(cabinet_wood_mask):
        # Outer silhouette of cabinet OR boundary touching inner cavity / foot V-socket
        if is_edge(x, y, cabinet_wood_mask | inner_cavity):
            put(img, x, y, wal[0])
            continue
        if is_edge(x, y, cabinet_wood_mask):
            # Inner diamond frame opening outline
            if y >= 29 and x < 16:
                # Inner lower-left V bevel catches a hint of top-left light before books
                put(img, x, y, wal[2])
            else:
                put(img, x, y, wal[0])
            continue

        if (x, y) in top_left_roof:
            y_front = 14 + (15 - x)
            if x == 15:
                # Central mitred ridge highlight
                col = wal[6]
            elif y == y_front:
                # Crisp front-edge bevel highlight where top plane meets front diamond face
                col = wal[6]
            else:
                col = wal[5] if (y - (2 + 15 - x)) < 7 else wal[4]
                # Front-to-back walnut wood grain lines
                if x in (6, 10, 13) and (y % 4 != 0):
                    col = wal[4] if col == wal[5] else wal[3]
            put(img, x, y, col)

        elif (x, y) in top_right_roof:
            y_front = 14 + (x - 16)
            if x == 16:
                # Dark ridge seam next to left highlight
                col = wal[2]
            elif y == y_front:
                # Front-right roof bevel
                col = wal[4]
            else:
                col = wal[3] if (x < 23 and (y - (2 + x - 16)) > 4) else wal[2]
                if x in (19, 23, 26) and (y % 4 != 0):
                    col = wal[1] if col == wal[2] else wal[2]
            put(img, x, y, col)

        else:
            # Front 45-degree walnut diamond frame bars
            if x < 16 and y <= 28:
                col = wal[4]
            elif x >= 16 and y <= 28:
                col = wal[2]
            elif x < 16 and y > 28:
                col = wal[4] if x < 11 else wal[3]
            else:
                col = wal[2] if y < 35 else wal[1]
            put(img, x, y, col)

    # Crisp V-socket shadow line where the cabinet's bottom corner seats into the broad walnut foot
    for d in range(0, 5):
        put(img, 11 + d, 38 + d, wal[0])
        put(img, 20 - d, 38 + d, wal[0])

    # 4. Upright red folios filling the lower V of the cabinet (x = 7..24, y = 27..38)
    # 6 distinct 3px-wide upright red leather folios wedged neatly down into the V-floor
    folio_ranges = [(7, 9), (10, 12), (13, 15), (16, 18), (19, 21), (22, 24)]
    for idx, (fx1, fx2) in enumerate(folio_ranges):
        for x in range(fx1, fx2 + 1):
            y_floor = (29 + (x - 6)) if x <= 15 else (29 + (25 - x))
            y_top = 27
            for y in range(y_top, y_floor + 1):
                if (x, y) not in inner_cavity:
                    continue
                if y == y_floor or y == y_top:
                    put(img, x, y, red[0])
                elif x == fx2:
                    # Dark vertical groove separating adjacent upright folios
                    put(img, x, y, red[0])
                elif x == fx1:
                    # Lit left curve of each upright folio spine
                    base = red[4] if (idx <= 2 and y <= 31) else (red[3] if idx <= 4 else red[2])
                    put(img, x, y, base)
                else:
                    # Center spine column with raised leather binding ribs
                    if y in (30, 34):
                        col = red[4] if idx <= 3 else red[3]
                    elif y in (31, 35):
                        col = red[1]
                    else:
                        col = red[3] if idx <= 2 else (red[2] if idx <= 4 else red[1])
                    put(img, x, y, col)

    # Small visible 3/4 receding top edges on the outermost left & right upright red folios (x=7..8, x=23..24)
    put(img, 8, 26, red[3])
    put(img, 8, 27, crm[3])
    put(img, 23, 26, red[2])
    put(img, 23, 27, crm[2])

    # 5. Single blue folio laid horizontally across the upright red folios (x = 8..23, y = 23..27)
    # Cast shadow on the tops of the central upright red folios at y = 28
    for sx in range(9, 23):
        if (sx, 28) in inner_cavity:
            put(img, sx, 28, red[0] if sx % 3 == 2 else red[1])

    blue_folio_mask = set()
    for y in range(23, 28):
        for x in range(8, 24):
            if (x, y) in inner_cavity:
                if y == 23 and (x <= 10 or x >= 21):
                    continue
                blue_folio_mask.add((x, y))

    for (x, y) in sorted(blue_folio_mask):
        if is_edge(x, y, blue_folio_mask):
            put(img, x, y, blu[0])
            continue
        if y == 24:
            # Receding 3/4 flat blue top cover inside the cabinet
            put(img, x, y, blu[5] if x <= 14 else (blu[4] if x <= 18 else blu[3]))
        elif y == 25:
            # Front bevel highlight of the horizontal blue folio cover
            put(img, x, y, blu[5] if x <= 16 else blu[4])
        elif y == 26:
            # Horizontal bound blue spine facing front with raised binding bands & cream fore-edge peek
            if x in (11, 15, 19):
                put(img, x, y, blu[4])
            elif x >= 21:
                put(img, x, y, crm[4])
            else:
                put(img, x, y, blu[3] if x < 16 else blu[2])

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-spool-reading-table", (32, 32), make_spool_reading_table()),
        ("fa-library-round-map-desk", (32, 32), make_round_map_desk()),
        ("fa-library-catercorner-folio-shelf", (32, 48), make_catercorner_folio_shelf()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()