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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PALETTE = {k: [hex_to_rgb(c) + (255,) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGB = {hex_to_rgb(c) for v in PALETTE_HEX.values() for c in v}
TRANSPARENT = (0, 0, 0, 0)


def put(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def fill_ellipse(px, w, h, cx, cy, rx, ry, color):
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(w - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(h - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                px[x, y] = color


def draw_date_fruit(px, w, h, x0, y0, variant=0):
    """Draws an individual plump, glossy brown-amber date with dark ramp outline."""
    out_tl = PALETTE["floorwood"][0]
    out_br = PALETTE["wood"][0]
    shd = PALETTE["floorwood"][1]
    drk = PALETTE["orange"][1]
    mid = PALETTE["orange"][2]
    amb = PALETTE["orange"][3]
    lit = PALETTE["orange"][4]
    glint = PALETTE["orange"][5]

    if variant == 0:
        # 5x4 plump horizontal date
        pattern = [
            (1, 0, out_tl), (2, 0, shd),    (3, 0, out_br),
            (0, 1, out_tl), (1, 1, glint),  (2, 1, lit),    (3, 1, mid), (4, 1, out_br),
            (0, 2, out_tl), (1, 2, amb),    (2, 2, mid),    (3, 2, shd), (4, 2, out_br),
            (1, 3, out_br), (2, 3, out_br), (3, 3, out_br),
        ]
    elif variant == 1:
        # 4x4 tilted plump date
        pattern = [
            (1, 0, out_tl), (2, 0, out_br),
            (0, 1, out_tl), (1, 1, glint),  (2, 1, amb),    (3, 1, out_br),
            (0, 2, out_tl), (1, 2, amb),    (2, 2, drk),    (3, 2, out_br),
            (1, 3, out_br), (2, 3, out_br),
        ]
    else:
        # 5x3 compact oval date
        pattern = [
            (1, 0, out_tl), (2, 0, lit),    (3, 0, out_br),
            (0, 1, out_tl), (1, 1, glint),  (2, 1, amb),    (3, 1, drk), (4, 1, out_br),
            (1, 2, out_br), (2, 2, shd),    (3, 2, out_br),
        ]

    for dx, dy, col in pattern:
        put(px, w, h, x0 + dx, y0 + dy, col)


def make_split_date_basket():
    """fa-oasis-split-date-basket: 32x16 tipped woven palm basket spilling shiny brown dates."""
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    px = img.load()

    straw = PALETTE["straw"]
    soil = PALETTE["soil"]
    dwood = PALETTE["darkwood"]
    wood = PALETTE["wood"]
    yellow = PALETTE["yellow"]

    # 1. Opaque ground contact shadow under tipped basket and date pile
    fill_ellipse(px, w, h, 9.5, 13.3, 7.3, 1.6, soil[1])
    fill_ellipse(px, w, h, 21.0, 13.4, 8.8, 1.8, soil[1])
    fill_ellipse(px, w, h, 9.5, 13.1, 5.8, 1.1, soil[0])
    fill_ellipse(px, w, h, 20.8, 13.2, 7.2, 1.2, soil[0])

    # 2. Small braided ear-handle loop at top of basket rim (with 1px transparent hole)
    handle_pixels = [
        (12, 1, straw[0]), (13, 1, straw[0]), (14, 1, straw[0]),
        (11, 2, straw[0]), (12, 2, straw[5]), (14, 2, straw[3]), (15, 2, straw[0]),
        (11, 3, straw[4]), (15, 3, straw[1]),
    ]
    for hx, hy, hc in handle_pixels:
        put(px, w, h, hx, hy, hc)

    # Lower braided ear-handle resting near ground
    for hx, hy, hc in [(11, 13, straw[1]), (12, 14, straw[0]), (13, 14, straw[0]), (14, 13, straw[1])]:
        put(px, w, h, hx, hy, hc)

    # 3. Tipped woven palm basket body (3/4 view: bright top plane y=3..6, textured front y=7..12)
    slice_bounds = {
        2: (6, 10),
        3: (4, 11),
        4: (4, 12),
        5: (3, 12),
        6: (3, 13),
        7: (3, 13),
        8: (3, 13),
        9: (3, 13),
        10: (3, 13),
        11: (3, 13),
        12: (3, 13),
        13: (3, 13),
    }

    for x, (yt, yb) in slice_bounds.items():
        for y in range(yt, yb + 1):
            if x == 2 or y == yt or y == yb:
                put(px, w, h, x, y, straw[0])
            elif x == 3 and (y == yt + 1 or y == yb - 1):
                # Smooth rounded base outline corners
                put(px, w, h, x, y, straw[4] if y == yt + 1 else straw[1])
            else:
                v = (y - yt) / float(max(1, yb - yt))
                # 3/4 top-left lighting across curved cylindrical palm weave
                if v < 0.36:
                    base_idx = 4
                elif v < 0.68:
                    base_idx = 3
                else:
                    base_idx = 2

                # Interlocking palm-plait weave texture + vertical structural ribs
                is_rib = x in (5, 8, 11)
                if is_rib:
                    delta = 1 if (y % 2 == 0 and v < 0.65) else (-1 if y % 2 == 1 else 0)
                else:
                    checker = ((x // 2) + y) % 2
                    delta = 1 if (checker == 0 and v < 0.55) else (-1 if (checker == 1 and v > 0.42) else 0)

                if x <= 4 and v < 0.42:
                    delta = max(delta, 1)  # Top-left rounded base highlight

                idx = max(1, min(5, base_idx + delta))
                put(px, w, h, x, y, straw[idx])

    # Clean dark outer corners on left rounded basket bottom
    put(px, w, h, 3, 4, straw[0])
    put(px, w, h, 3, 11, straw[0])

    # 4. Oval mouth & thick braided palm collar (x=11..18, y=3..13)
    mouth_cx, mouth_cy = 14.6, 8.0
    rim_rx, rim_ry = 3.5, 5.2
    hole_cx, hole_cy = 15.0, 8.0
    hole_rx, hole_ry = 2.1, 3.8

    for y in range(2, 14):
        for x in range(11, 19):
            odx = (x - mouth_cx) / rim_rx
            ody = (y - mouth_cy) / rim_ry
            od2 = odx * odx + ody * ody
            if od2 <= 1.05:
                idx_hole = ((x - hole_cx) / hole_rx) ** 2 + ((y - hole_cy) / hole_ry) ** 2
                if idx_hole <= 1.0:
                    # Deep dark hollow interior of the tipped basket
                    if y <= 6:
                        put(px, w, h, x, y, dwood[0])
                    elif y <= 8:
                        put(px, w, h, x, y, dwood[1])
                    else:
                        put(px, w, h, x, y, wood[1])
                else:
                    # Braided oval rim around the dark opening
                    if od2 >= 0.78 and (x >= 16 or y <= 3 or y >= 13):
                        put(px, w, h, x, y, straw[0])
                    else:
                        # Lit front-left braided arc vs shaded far-right rim arc
                        twist = (x + y) % 2
                        if x <= 14:
                            if y <= 6:
                                c = straw[5] if twist == 0 else straw[4]
                            elif y <= 9:
                                c = straw[4] if twist == 0 else straw[3]
                            else:
                                c = straw[3] if twist == 0 else straw[2]
                        else:
                            if y <= 6:
                                c = straw[3] if twist == 0 else straw[2]
                            else:
                                c = straw[2] if twist == 0 else straw[1]
                        put(px, w, h, x, y, c)

    # Collar seam shading just behind front braided rim for strong 3D separation
    for y in range(4, 13):
        if px[11, y] != straw[0]:
            put(px, w, h, 10, y, straw[2] if y < 8 else straw[1])

    # Keep handle hole crisp at (13, 2)
    put(px, w, h, 13, 2, TRANSPARENT)

    # 5. Spilling bunch & pile of shiny brown-amber dates (back-to-front painter's order)
    # Back layer dates
    draw_date_fruit(px, w, h, 17, 6, variant=2)
    draw_date_fruit(px, w, h, 20, 7, variant=0)
    draw_date_fruit(px, w, h, 23, 8, variant=2)

    # Golden date-palm fruit stalk emerging from dark mouth into the bunch
    stalk_pixels = [
        (14, 7, yellow[3]), (15, 7, yellow[4]), (16, 7, yellow[4]),
        (15, 8, straw[1]),  (16, 8, yellow[3]), (17, 8, yellow[3]), (18, 8, yellow[4]),
        (18, 7, yellow[2]), (19, 8, yellow[2]),
    ]
    for sx, sy, sc in stalk_pixels:
        put(px, w, h, sx, sy, sc)

    # Middle layer dates tumbling over the lower rim
    draw_date_fruit(px, w, h, 13, 8, variant=1)
    draw_date_fruit(px, w, h, 16, 8, variant=0)
    draw_date_fruit(px, w, h, 20, 9, variant=1)
    draw_date_fruit(px, w, h, 23, 9, variant=0)

    # Foreground dates piled on the ground + loose rolled date on the right
    draw_date_fruit(px, w, h, 14, 10, variant=0)
    draw_date_fruit(px, w, h, 18, 11, variant=2)
    draw_date_fruit(px, w, h, 21, 10, variant=0)
    draw_date_fruit(px, w, h, 26, 11, variant=2)

    return img


def draw_flatbread_disc(px, w, h, cx, cy, rx, ry, shadow_x):
    """Draws one puffed golden round flatbread in 3/4 view with toasted blisters."""
    cedar = PALETTE["cedar"]
    cream = PALETTE["cream"]
    yellow = PALETTE["yellow"]
    fwood = PALETTE["floorwood"]

    mask = set()
    for y in range(max(0, int(cy - ry - 2)), min(h, int(cy + ry + 3))):
        for x in range(max(0, int(cx - rx - 2)), min(w, int(cx + rx + 3))):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                mask.add((x, y))

    for (x, y) in mask:
        is_edge = any((x + dx, y + dy) not in mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        in_dome_shadow = (x + (y - 6) * 0.5) >= shadow_x
        if is_edge:
            # Dark crust outline (separates stacked flatbreads cleanly)
            put(px, w, h, x, y, cedar[0] if (y >= cy or in_dome_shadow) else cedar[1])
        else:
            ny = (y - cy) / ry
            nx = (x - cx) / rx
            if in_dome_shadow:
                c = cedar[2] if ny < 0.2 else cedar[1]
            else:
                if ny < 0.25:
                    # Top baked dough plane
                    if nx < -0.25:
                        c = cream[5]
                    elif nx < 0.25:
                        c = cream[4]
                    else:
                        c = yellow[4]
                else:
                    # Puffed golden front edge
                    c = yellow[3] if nx < 0.1 else cedar[4]
            put(px, w, h, x, y, c)

    # Subtle toasted oven-blister spots if top bread
    if cy < 8.5:
        put(px, w, h, int(cx - 2), int(cy - 1), fwood[2])
        put(px, w, h, int(cx + 0), int(cy), cedar[2])
        put(px, w, h, int(cx - 3), int(cy), cream[6])


def make_copper_bread_dome():
    """fa-caravan-copper-bread-dome: 32x16 hammered copper dome lifted over stacked flatbreads on plate."""
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    px = img.load()

    ibushi = PALETTE["ibushi"]
    pavement = PALETTE["pavement"]
    brick = PALETTE["brick"]
    orange = PALETTE["orange"]
    cream = PALETTE["cream"]

    # 1. Opaque ground contact shadow
    fill_ellipse(px, w, h, 14.8, 13.7, 13.2, 1.8, pavement[0])
    fill_ellipse(px, w, h, 24.5, 13.2, 5.5, 1.6, pavement[0])
    fill_ellipse(px, w, h, 14.8, 13.5, 11.2, 1.2, ibushi[0])

    # 2. Round plate / board underneath in 3/4 perspective (x=1..28, y=8..14)
    pcx, pcy, prx, pry = 14.5, 11.0, 13.0, 3.0

    # Plate front vertical rim thickness (y shifted +1)
    low_mask = set()
    for y in range(8, 16):
        for x in range(1, 30):
            if ((x - pcx) / prx) ** 2 + ((y - (pcy + 1.0)) / pry) ** 2 <= 1.0:
                low_mask.add((x, y))
    for (x, y) in low_mask:
        is_edge = any((x + dx, y + dy) not in low_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put(px, w, h, x, y, ibushi[0])
        else:
            put(px, w, h, x, y, ibushi[2] if x < pcx else ibushi[1])

    # Plate upper circular surface & raised rim
    top_mask = set()
    for y in range(7, 15):
        for x in range(1, 30):
            if ((x - pcx) / prx) ** 2 + ((y - pcy) / pry) ** 2 <= 1.0:
                top_mask.add((x, y))
    for (x, y) in top_mask:
        is_edge = any((x + dx, y + dy) not in top_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        r2 = ((x - pcx) / prx) ** 2 + ((y - pcy) / pry) ** 2
        if is_edge:
            put(px, w, h, x, y, ibushi[0])
        elif r2 >= 0.56:
            # Raised plate rim lit from top-left
            if x < pcx - 3 and y <= pcy:
                put(px, w, h, x, y, ibushi[6])
            elif x < pcx + 2:
                put(px, w, h, x, y, ibushi[5])
            else:
                put(px, w, h, x, y, ibushi[4])
        else:
            # Recessed inner plate well (darker under bread & dome)
            put(px, w, h, x, y, ibushi[3] if (x < 10 and y < 11) else ibushi[2])

    # 3. Stack of 3 flat round golden breads sitting on the plate (revealed on left side)
    draw_flatbread_disc(px, w, h, 10.6, 11.4, 6.2, 2.0, shadow_x=13.2)
    draw_flatbread_disc(px, w, h, 9.6, 9.7, 6.2, 2.0, shadow_x=12.8)
    draw_flatbread_disc(px, w, h, 10.4, 7.9, 6.2, 2.1, shadow_x=12.4)

    # 4. Lifted hammered copper dome cover (tilted open on left, resting on right edge)
    dcx, dcy = 20.8, 9.2
    rad = 8.6
    ky = 0.64
    theta = math.radians(18.0)   # Lifted left side, resting right side
    alpha = math.radians(22.0)   # Strict 3/4 top-down camera pitch

    ct, st = math.cos(theta), math.sin(theta)
    ca, sa = math.cos(alpha), math.sin(alpha)

    # Deterministic Fibonacci hemisphere facet centers for hammered copper dimples
    num_facets = 26
    golden_angle = math.pi * (3.0 - math.sqrt(5.0))
    facets = []
    for i in range(num_facets):
        fy = 0.10 + 0.88 * (i / float(num_facets - 1))
        fr = math.sqrt(max(0.0, 1.0 - fy * fy))
        ang = i * golden_angle
        facets.append((fr * math.cos(ang), fy, fr * math.sin(ang)))

    copper_shades = [
        brick[2],
        orange[1],
        brick[4],
        orange[2],
        brick[5],
        orange[3],
        orange[4],
        orange[5],
    ]

    # Light direction in camera space: top-left-front
    lx, ly, lz = -0.58, 0.62, 0.53

    dome_hits = {}
    for py in range(2, 15):
        for px_x in range(11, 31):
            sx = px_x - dcx
            sy = dcy - py

            # Express dome-local (X, Y, Z) = (x0 + x1*sz, y0 + y1*sz, z0 + z1*sz)
            yw0, yw1 = sy * ca, sa
            zw0, zw1 = -sy * sa, ca

            x0 = sx * ct - yw0 * st
            x1 = -yw1 * st
            y0 = sx * st + yw0 * ct
            y1 = yw1 * ct
            z0 = zw0
            z1 = zw1

            inv_r2 = 1.0 / (rad * rad)
            inv_ry2 = 1.0 / ((rad * ky) ** 2)

            qa = (x1 * x1 + z1 * z1) * inv_r2 + (y1 * y1) * inv_ry2
            qb = 2.0 * ((x0 * x1 + z0 * z1) * inv_r2 + (y0 * y1) * inv_ry2)
            qc = (x0 * x0 + z0 * z0) * inv_r2 + (y0 * y0) * inv_ry2 - 1.0

            disc = qb * qb - 4.0 * qa * qc
            if disc >= 0.0:
                sz = (-qb + math.sqrt(disc)) / (2.0 * qa)
                ly_loc = y0 + y1 * sz
                if ly_loc >= -0.22:
                    lx_loc = x0 + x1 * sz
                    lz_loc = z0 + z1 * sz
                    dome_hits[(px_x, py)] = (lx_loc, ly_loc, lz_loc)

    # Prune any single-neighbor spur pixels for clean pixel-art contour
    for pt in list(dome_hits.keys()):
        x, y = pt
        nbs = sum(1 for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (x + dx, y + dy) in dome_hits)
        if nbs <= 1:
            del dome_hits[pt]

    # Shade hammered copper facets & outline
    bottom_rim_pts = set()
    for (x, y), (lx_loc, ly_loc, lz_loc) in dome_hits.items():
        is_outline = any((x + dx, y + dy) not in dome_hits for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if (x, y + 1) not in dome_hits:
            bottom_rim_pts.add((x, y))

        if is_outline:
            put(px, w, h, x, y, brick[0])
            continue

        # Normalized dome-local point for Voronoi hammer facet lookup
        ux = lx_loc / rad
        uy = max(0.0, ly_loc / (rad * ky))
        uz = lz_loc / rad
        ulen = math.sqrt(ux * ux + uy * uy + uz * uz) or 1.0
        ux, uy, uz = ux / ulen, uy / ulen, uz / ulen

        best_d = 999.0
        best_f = facets[0]
        for fx, fy, fz in facets:
            d = (ux - fx) ** 2 + (uy - fy) ** 2 + (uz - fz) ** 2
            if d < best_d:
                best_d = d
                best_f = (fx, fy, fz)

        # Concave hammer-dimple normal perturbation
        nx_loc = best_f[0] - (ux - best_f[0]) * 0.55
        ny_loc = (best_f[1] - (uy - best_f[1]) * 0.55) / ky
        nz_loc = best_f[2] - (uz - best_f[2]) * 0.55

        # Rotate normal into camera space
        nx_w = nx_loc * ct + ny_loc * st
        ny_w = -nx_loc * st + ny_loc * ct
        nz_w = nz_loc

        cnx = nx_w
        cny = ny_w * ca - nz_w * sa
        cnz = ny_w * sa + nz_w * ca
        nlen = math.sqrt(cnx * cnx + cny * cny + cnz * cnz) or 1.0
        cnx, cny, cnz = cnx / nlen, cny / nlen, cnz / nlen

        ndotl = cnx * lx + cny * ly + cnz * lz
        t = (ndotl + 0.35) / 1.30
        t = max(0.0, min(1.0, t))

        if t > 0.93 and cnx < -0.20 and cny > 0.30:
            put(px, w, h, x, y, cream[6])
        else:
            s_idx = int(t * (len(copper_shades) - 0.01))
            s_idx = max(0, min(len(copper_shades) - 1, s_idx))
            put(px, w, h, x, y, copper_shades[s_idx])

    # Crisp spun/flared copper lip ridge 1px above bottom rim outline
    for (x, y) in bottom_rim_pts:
        if (x, y - 1) in dome_hits and y >= 7:
            # Only along interior pixels (keep outer left/right silhouette brick[0])
            if (x - 1, y - 1) in dome_hits and (x + 1, y - 1) in dome_hits:
                if x <= 16:
                    lip_col = orange[5]
                    neck_col = brick[4]
                elif x <= 21:
                    lip_col = orange[4]
                    neck_col = orange[2]
                elif x <= 25:
                    lip_col = orange[3]
                    neck_col = brick[2]
                else:
                    lip_col = orange[2]
                    neck_col = brick[2]
                put(px, w, h, x, y - 1, lip_col)
                if (x, y - 2) in dome_hits and (x - 1, y - 2) in dome_hits and (x + 1, y - 2) in dome_hits:
                    put(px, w, h, x, y - 2, neck_col)

    # Deep hollow shadow tuck directly beneath the lifted left lip of the dome
    for x in range(13, 18):
        for y in range(7, 12):
            if (x, y) in bottom_rim_pts and y + 1 < h and px[x, y + 1] != TRANSPARENT:
                if (x, y + 1) not in dome_hits:
                    put(px, w, h, x, y + 1, PALETTE["cedar"][0])

    # 5. Large copper ring / loop handle on top crown of tilted dome (with 2x1 transparent hole)
    ring_pixels = [
        # Top dark copper outline
        (21, 0, brick[0]), (22, 0, brick[0]), (23, 0, brick[0]), (24, 0, brick[0]),
        # Upper copper wire arc
        (20, 1, brick[0]), (21, 1, orange[5]), (22, 1, orange[4]), (23, 1, orange[3]), (24, 1, orange[2]), (25, 1, brick[0]),
        # Sides of loop framing transparent center hole at (22, 2) and (23, 2)
        (20, 2, brick[0]), (21, 2, orange[4]), (24, 2, orange[2]), (25, 2, brick[0]),
        # Lower ring feet meeting dome crown
        (20, 3, brick[0]), (21, 3, orange[3]), (22, 3, brick[0]), (23, 3, brick[0]), (24, 3, orange[1]), (25, 3, brick[0]),
        # Small hammered boss collar mounting the ring onto the dome
        (21, 4, orange[4]), (22, 4, orange[3]), (23, 4, orange[2]), (24, 4, brick[2]),
    ]
    for rx_p, ry_p, rcol in ring_pixels:
        put(px, w, h, rx_p, ry_p, rcol)
    put(px, w, h, 22, 2, TRANSPARENT)
    put(px, w, h, 23, 2, TRANSPARENT)

    return img


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected size {(expected_w, expected_h)}, got {img.size}")

    px = img.load()
    opaque_count = 0
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely empty")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-oasis-split-date-basket": (make_split_date_basket(), 32, 16),
        "fa-caravan-copper-bread-dome": (make_copper_bread_dome(), 32, 16),
    }

    for sprite_id, (img, w, h) in sprites.items():
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()