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
    (c[0], c[1], c[2])
    for ramp in RAMPS.values()
    for c in ramp
}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def ellipse_points(w, h, cx, cy, rx, ry):
    pts = set()
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                pts.add((x, y))
    return pts


def draw_contact_shadow(img, cx, cy, rx_outer, ry_outer, rx_inner, ry_inner, ramp_name="soil"):
    w, h = img.size
    ramp = RAMPS[ramp_name]
    for x, y in ellipse_points(w, h, cx, cy, rx_outer, ry_outer):
        put(img, x, y, ramp[1])
    for x, y in ellipse_points(w, h, cx, cy, rx_inner, ry_inner):
        put(img, x, y, ramp[0])


def add_thick_segment(mask, w, h, x0, y0, x1, y1, r0, r1):
    steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 4) + 1
    for i in range(steps + 1):
        t = i / steps
        cx = x0 + (x1 - x0) * t
        cy = y0 + (y1 - y0) * t
        r = r0 + (r1 - r0) * t
        r_sq = r * r
        xmin = max(0, int(math.floor(cx - r - 1)))
        xmax = min(w - 1, int(math.ceil(cx + r + 1)))
        ymin = max(0, int(math.floor(cy - r - 1)))
        ymax = min(h - 1, int(math.ceil(cy + r + 1)))
        for py in range(ymin, ymax + 1):
            for px in range(xmin, xmax + 1):
                if (px - cx) ** 2 + (py - cy) ** 2 <= r_sq:
                    mask.add((px, py))


def outline_boundary(mask, w, h):
    border = set()
    for x, y in mask:
        if x == 0 or x == w - 1 or y == 0 or y == h - 1:
            border.add((x, y))
            continue
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in mask:
                border.add((x, y))
                break
    return border


def draw_caravan_goblet_drum():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = random.Random(101)

    teal = RAMPS["teal"]
    yellow = RAMPS["yellow"]
    cedar = RAMPS["cedar"]

    # 1. Soft 2-step opaque contact shadow shifted slightly bottom-right
    draw_contact_shadow(img, 16.2, 28.2, 9.6, 2.5, 7.6, 1.6, "soil")

    # 2. Turquoise clay goblet silhouette: wide upper bowl -> narrow waist -> flared foot
    half_widths = {
        8: 12,
        9: 12,
        10: 12,
        11: 12,
        12: 11,
        13: 11,
        14: 10,
        15: 8,
        16: 7,
        17: 5,
        18: 5,
        19: 5,
        20: 6,
        21: 7,
        22: 7,
        23: 8,
        24: 8,
        25: 9,
        26: 9,
    }
    clay_mask = set()
    row_spans = {}
    for y, hw in half_widths.items():
        xl = 16 - hw
        xr = 15 + hw
        row_spans[y] = (xl, xr)
        for x in range(xl, xr + 1):
            clay_mask.add((x, y))

    # Curved 3/4 elliptical base of flared foot
    foot_cap = ellipse_points(w, h, 15.5, 25.6, 9.2, 3.7)
    for x, y in foot_cap:
        if y >= 26:
            clay_mask.add((x, y))

    for y in range(8, h):
        xs = [x for (x, py) in clay_mask if py == y]
        if xs:
            row_spans[y] = (min(xs), max(xs))

    clay_border = outline_boundary(clay_mask, w, h)

    for x, y in clay_mask:
        if (x, y) in clay_border:
            put(img, x, y, teal[0])
            continue

        xl, xr = row_spans[y]
        u = (x - xl) / max(1, xr - xl)

        # Base cylindrical shading from top-left light
        if u < 0.16:
            idx = 2
        elif u < 0.38:
            idx = 4
        elif u < 0.64:
            idx = 3
        elif u < 0.83:
            idx = 2
        else:
            idx = 1

        # Vertical curvature modulation: under-bowl turns down, flared foot turns up
        if 15 <= y <= 17:
            idx = max(1, idx - 1)
        elif 21 <= y <= 25 and 0.20 <= u <= 0.34:
            idx = 5
        elif 12 <= y <= 14 and 0.18 <= u <= 0.30:
            idx = 5

        # 3/4 cylindrical curve offset (curves downward in center)
        norm_dx = abs(x - 15.5) / 9.5
        curve = int(round(1.5 * math.sqrt(max(0.0, 1.0 - min(1.0, norm_dx * norm_dx)))))

        # Sculpted goblet waist collar & groove
        waist_groove_y = 17 + (1 if abs(x - 15.5) < 3.5 else 0)
        waist_ridge_y = waist_groove_y + 1
        if y == waist_groove_y:
            idx = 1 if u >= 0.45 else 2
        elif y == waist_ridge_y:
            idx = 5 if 0.18 <= u <= 0.38 else min(4, idx + 1)

        # Glazed caravan geometric band on the flared foot
        band_y = 23 + curve
        if y == band_y:
            if (x + 1) % 3 == 0 and 0.15 <= u <= 0.85:
                put(img, x, y, yellow[3] if u < 0.55 else yellow[2])
                continue
            idx = max(1, idx - 1)
        elif y == band_y + 1:
            idx = min(5, idx + 1) if u < 0.5 else idx

        put(img, x, y, teal[idx])

    # Rawhide tension neck cord & V-lacings gripping the upper bowl
    for x in range(7, 25):
        norm_dx = abs(x - 15.5) / 10.0
        cy_neck = 14 + int(round(1.6 * math.sqrt(max(0.0, 1.0 - min(1.0, norm_dx * norm_dx)))))
        if (x, cy_neck) in clay_mask and (x, cy_neck) not in clay_border:
            u = (x - 7) / 17.0
            put(img, x, cy_neck, cedar[3] if u < 0.48 else cedar[1])

    lace_xs = [7, 10, 13, 16, 19, 22, 24]
    for i, lx in enumerate(lace_xs):
        norm_dx = abs(lx - 15.5) / 11.0
        y_top = 11 + int(round(2.0 * math.sqrt(max(0.0, 1.0 - min(1.0, norm_dx * norm_dx)))))
        for dy in range(3):
            px = lx + (1 if (dy == 2 and i % 2 == 0 and lx < 22) else 0)
            py = y_top + dy
            if (px, py) in clay_mask and (px, py) not in clay_border:
                put(img, px, py, yellow[2] if lx < 16 else cedar[1])

    # 3. Wide ochre hide stretched across the circular top (3/4 ellipse + wrapped skirt)
    top_head = ellipse_points(w, h, 15.5, 6.8, 11.7, 4.8)
    skirt_1 = ellipse_points(w, h, 15.5, 7.8, 11.7, 4.8)
    skirt_2 = ellipse_points(w, h, 15.5, 8.8, 11.7, 4.8)
    hide_all = top_head | skirt_1 | skirt_2
    hide_border = outline_boundary(hide_all, w, h)
    top_inner = ellipse_points(w, h, 15.5, 6.8, 10.3, 3.6)
    drum_center = ellipse_points(w, h, 15.5, 6.8, 9.1, 2.7)

    for x, y in hide_all:
        if (x, y) in hide_border:
            put(img, x, y, yellow[0])
            continue

        u = (x - 4) / 23.0
        if (x, y) not in top_head:
            # Stretched vertical hide collar gripping the drum lip
            if u < 0.18:
                c = yellow[2]
            elif u < 0.48:
                c = yellow[3]
            elif u < 0.76:
                c = yellow[2]
            else:
                c = yellow[1]
            # Stitch dots along lower hide collar
            if (x, y + 1) in hide_border and x % 3 == 1:
                c = yellow[1] if u < 0.55 else yellow[0]
            put(img, x, y, c)
        elif (x, y) not in top_inner:
            # Taut rounded hide rim over the clay mouth
            if u < 0.45 and y >= 7:
                put(img, x, y, yellow[5])
            elif u < 0.65:
                put(img, x, y, yellow[4])
            else:
                put(img, x, y, yellow[3])
        elif (x, y) not in drum_center:
            # Subtle inner clay-rim tension ring
            put(img, x, y, yellow[3] if (x + y < 22) else yellow[2])
        else:
            # Flat taut ochre drumhead plane lit from top-left
            light_val = (15.5 - x) * 0.09 + (6.8 - y) * 0.25
            if light_val > 0.55:
                c = yellow[5]
            elif light_val > 0.05:
                c = yellow[4]
            elif light_val > -0.55:
                c = yellow[3]
            else:
                c = yellow[2]
            put(img, x, y, c)

    # Subtle organic rawhide grain speckles on drumhead
    for _ in range(5):
        gx = rng.randint(9, 21)
        gy = rng.randint(5, 8)
        if (gx, gy) in drum_center:
            put(img, gx, gy, yellow[3] if gx < 15 else yellow[2])

    return img


def build_acacia_pad_masks(w, h, cx, cy, rx, ry, lobes):
    top_plane = ellipse_points(w, h, cx, cy, rx, ry)
    for lcx, lcy, lrx, lry in lobes:
        top_plane |= ellipse_points(w, h, lcx, lcy, lrx, lry)

    full_pad = set(top_plane)
    for x, y in list(top_plane):
        for dy in (1, 2, 3):
            if y + dy < h:
                full_pad.add((x, y + dy))
    return top_plane, full_pad


def render_acacia_pad(img, top_plane, full_pad, shingle_Highlights):
    w, h = img.size
    moss = RAMPS["moss"]
    border = outline_boundary(full_pad, w, h)

    xs = [p[0] for p in full_pad]
    ys = [p[1] for p in full_pad]
    xmin, xmax = min(xs), max(xs)
    ymin, ymax = min(ys), max(ys)

    for x, y in full_pad:
        if (x, y) in border:
            put(img, x, y, moss[0])
            continue

        u = (x - xmin) / max(1, xmax - xmin)
        v = (y - ymin) / max(1, ymax - ymin)

        if (x, y) not in top_plane:
            # Front/underside ruffled foliage thickness
            if (x, y + 1) in border or u > 0.72:
                c = moss[1]
            else:
                c = moss[2] if (x + y) % 3 != 0 else moss[1]
            put(img, x, y, c)
        else:
            # Broad flat sunlit top table of olive foliage
            # Transition lip where top table drops to front face
            if (x, y + 1) not in top_plane:
                c = moss[3] if (u < 0.55 and x % 3 != 0) else moss[2]
            else:
                score = (1.0 - u) * 0.55 + (1.0 - v) * 0.45
                if score > 0.62:
                    c = moss[4]
                elif score > 0.34:
                    c = moss[3]
                else:
                    c = moss[2] if (x + y * 2) % 5 == 0 else moss[3]
            put(img, x, y, c)

    # Flat horizontal shingle leaf clusters across the broad top plane
    for sx, sy, sw in shingle_Highlights:
        for dx in range(sw):
            px = sx + dx
            if (px, sy) in top_plane and (px, sy) not in border:
                put(img, px, sy, moss[5] if dx < sw - 1 else moss[4])
            if (px, sy + 1) in top_plane and (px, sy + 1) not in border and dx > 0:
                if img.getpixel((px, sy + 1)) == moss[3] and dx % 2 == 1:
                    put(img, px, sy + 1, moss[2])


def draw_desert_acacia():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    aka = RAMPS["aka"]

    # 1. Compact ground contact shadow directly under the short trunk base
    # Keeps outer sky band under the wide canopy wings 100% clear and transparent
    draw_contact_shadow(img, 23.5, 28.8, 7.6, 1.8, 5.4, 1.1, "soil")

    # 2. Short rust-brown trunk that forks wide sideways beneath the two pads
    wood_interior = set()
    # Root flares at ground y=28
    add_thick_segment(wood_interior, w, h, 19.2, 28.3, 22.8, 27.2, 0.8, 1.3)
    add_thick_segment(wood_interior, w, h, 26.8, 28.3, 23.4, 27.2, 0.8, 1.3)
    # Short sturdy trunk (y=22..28)
    add_thick_segment(wood_interior, w, h, 23.0, 28.0, 22.7, 22.4, 1.8, 1.6)

    # Left sideways-forking limb + sub-branches reaching Pad 1 (max pad y=14)
    add_thick_segment(wood_interior, w, h, 22.2, 22.5, 16.2, 19.3, 1.3, 1.0)
    add_thick_segment(wood_interior, w, h, 16.2, 19.3, 9.8, 15.2, 1.0, 0.75)
    add_thick_segment(wood_interior, w, h, 9.8, 15.2, 6.8, 13.0, 0.75, 0.65)
    add_thick_segment(wood_interior, w, h, 16.5, 19.3, 16.2, 13.2, 0.75, 0.65)

    # Right sideways-forking limb + sub-branches reaching Pad 2 (max pad y=16)
    add_thick_segment(wood_interior, w, h, 23.4, 22.6, 29.8, 20.2, 1.3, 1.0)
    add_thick_segment(wood_interior, w, h, 29.8, 20.2, 36.2, 17.2, 1.0, 0.75)
    add_thick_segment(wood_interior, w, h, 36.2, 17.2, 39.8, 15.0, 0.75, 0.65)
    add_thick_segment(wood_interior, w, h, 29.8, 20.2, 29.5, 15.0, 0.75, 0.65)

    wood_all = set(wood_interior)
    for x, y in list(wood_interior):
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h:
                wood_all.add((nx, ny))

    for x, y in wood_all:
        if (x, y) not in wood_interior:
            put(img, x, y, aka[0])
        else:
            # Canopy cast shadow where branches tuck under the pads
            under_pad_shadow = (x < 24 and y <= 15) or (x >= 24 and y <= 17)
            if under_pad_shadow:
                put(img, x, y, aka[1] if (x + y) % 2 == 0 else aka[2])
                continue

            top_exposed = (x, y - 1) not in wood_interior
            left_exposed = (x - 1, y) not in wood_interior
            right_exposed = (x + 1, y) not in wood_interior
            bot_exposed = (x, y + 1) not in wood_interior

            if (top_exposed or left_exposed) and not bot_exposed:
                c = aka[5] if (top_exposed and left_exposed) or (y >= 23 and x <= 22) else aka[4]
            elif right_exposed or bot_exposed:
                c = aka[1] if (right_exposed and y >= 22) else aka[2]
            else:
                c = aka[3] if (x + y) % 3 != 0 else aka[2]
            put(img, x, y, c)

    # 3. Two broad flat pads of olive foliage (3/4 top-down flat umbrella discs)
    # Right broad pad (Pad 2, stepped slightly lower: y=4..16, x=24..46)
    pad2_lobes = [
        (28.5, 7.8, 4.5, 2.2),
        (35.5, 7.0, 5.5, 2.2),
        (41.8, 8.8, 4.2, 2.2),
        (30.0, 11.0, 4.8, 2.0),
        (39.5, 11.2, 5.2, 2.0),
    ]
    top2, full2 = build_acacia_pad_masks(w, h, 35.2, 9.1, 11.2, 3.6, pad2_lobes)
    shingles2 = [
        (28, 6, 5),
        (35, 6, 4),
        (26, 8, 5),
        (33, 8, 5),
        (40, 8, 4),
        (29, 10, 5),
        (37, 10, 4),
    ]
    render_acacia_pad(img, top2, full2, shingles2)

    # Left broad pad (Pad 1, slightly higher: y=2..14, x=1..24)
    pad1_lobes = [
        (6.5, 5.8, 4.8, 2.2),
        (13.5, 4.9, 5.8, 2.2),
        (19.5, 6.6, 4.2, 2.1),
        (7.5, 9.2, 5.2, 2.0),
        (17.2, 9.3, 5.0, 2.0),
    ]
    top1, full1 = build_acacia_pad_masks(w, h, 12.6, 7.1, 11.3, 3.6, pad1_lobes)
    shingles1 = [
        (7, 4, 5),
        (14, 4, 4),
        (4, 6, 5),
        (11, 6, 5),
        (18, 6, 4),
        (6, 8, 5),
        (14, 8, 5),
    ]
    render_acacia_pad(img, top1, full1, shingles1)

    return img


def draw_stubby_leg(img, x0, y0, w_leg, h_leg, is_right_side, under_shadow_rows=1):
    dw = RAMPS["darkwood"]
    for dy in range(h_leg):
        py = y0 + dy
        # Subtle taper on bottom row
        inset_r = 1 if (dy == h_leg - 1 and w_leg >= 4 and not is_right_side) else 0
        inset_l = 1 if (dy == h_leg - 1 and w_leg >= 4 and is_right_side) else 0
        xl = x0 + inset_l
        xr = x0 + w_leg - 1 - inset_r
        for px in range(xl, xr + 1):
            is_edge = (px == xl or px == xr or dy == 0 or dy == h_leg - 1)
            if is_edge:
                put(img, px, py, dw[0])
            elif dy <= under_shadow_rows:
                put(img, px, py, dw[1])
            else:
                if px == xl + 1:
                    put(img, px, py, dw[3] if is_right_side else dw[4])
                else:
                    put(img, px, py, dw[1] if is_right_side else dw[2])


def draw_palm_frond_fan_chair():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    cream = RAMPS["cream"]

    # 1. Soft 2-step opaque contact shadow connecting all 4 legs on the ground
    draw_contact_shadow(img, 16.0, 27.2, 10.2, 2.9, 7.8, 1.9, "pavement")

    # 2. Rear pair of stubby dark legs (splayed slightly out in 3/4 depth)
    draw_stubby_leg(img, 6, 21, 3, 6, is_right_side=False, under_shadow_rows=1)
    draw_stubby_leg(img, 23, 21, 3, 6, is_right_side=True, under_shadow_rows=1)

    # 3. Broad pleated palm-leaf fan back spreading wide (28 px) above narrow seat (14 px)
    hub_x, hub_y = 15.5, 17.5
    fan_mask = set()
    pleat_count = 9

    for y in range(2, 18):
        for x in range(1, 31):
            # Upper wide spreading arch + smooth tapered lower waist into narrow seat (x=9..22)
            dx = x - 15.5
            if y <= 10:
                norm = (dx / 13.8) ** 2 + ((y - 10.2) / 8.3) ** 2
                # Add subtle scalloped outer margin aligned with the 9 palm pleats
                ang = math.atan2(hub_y - y, x - hub_x)
                ang_t = (ang - 0.14 * math.pi) / (0.72 * math.pi)
                scallop = 0.045 * abs(math.sin(max(0.0, min(1.0, ang_t)) * pleat_count * math.pi))
                if norm <= 1.0 + scallop:
                    fan_mask.add((x, y))
            else:
                # Taper smoothly from half-width 13.5 at y=10 down to half-width 6.6 at y=17
                t = (y - 10.0) / 7.0
                max_hw = 13.5 * (1.0 - t) + 6.6 * t
                if abs(dx) <= max_hw:
                    fan_mask.add((x, y))

    fan_border = outline_boundary(fan_mask, w, h)
    fan_inner_1 = fan_mask - fan_border
    fan_rim_band = outline_boundary(fan_inner_1, w, h)

    for x, y in fan_mask:
        if (x, y) in fan_border:
            put(img, x, y, cream[0])
            continue

        # 3/4 visible top braided rim of the spreading fan arch
        if (x, y) in fan_rim_band:
            weave = (x + y) % 2 == 0
            if x < 16 and y <= 11:
                c = cream[6] if weave else cream[5]
            elif x < 22 and y <= 9:
                c = cream[5] if weave else cream[4]
            else:
                c = cream[4] if weave else cream[3]
            put(img, x, y, c)
            continue

        # Inner braided seam separating rim from pleated palm-leaf bowl
        is_seam = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) in fan_rim_band:
                is_seam = True
                break
        if is_seam and y <= 13:
            put(img, x, y, cream[2] if x < 17 else cream[1])
            continue

        # Radiating palm-frond accordion pleats from hub (15.5, 17.5)
        ang = math.atan2(hub_y - y, x - hub_x)
        # Map angle from right (~18 deg) to left (~162 deg) into [0, pleat_count]
        ang_norm = (ang - 0.10 * math.pi) / (0.80 * math.pi)
        ang_clamped = max(0.0, min(0.999, ang_norm))
        p_pos = ang_clamped * pleat_count
        frac = p_pos - math.floor(p_pos)  # 0.0 (right side of pleat) -> 1.0 (left side of pleat)

        dist = math.hypot(x - hub_x, hub_y - y)

        # Accordion pleat facet shading + macro top-left lighting
        if frac > 0.66:
            # Left-tilted sunlit palm facet
            idx = 6 if (x < 16 and y < 11) else 5
        elif frac > 0.28:
            # Center palm-leaf midrib plane
            idx = 4 if x < 19 else 3
        else:
            # Valley fold crease / right-facing shadow facet
            idx = 2 if x < 18 else 1

        # Concave pocket shadow near the seat junction so horizontal seat pops forward
        if dist < 4.2 or y >= 15:
            idx = max(1, idx - 2)
        elif dist < 6.0:
            idx = max(1, idx - 1)

        put(img, x, y, cream[idx])

    # 4. Front pair of stubby dark legs (grounded at y=24..29)
    draw_stubby_leg(img, 10, 24, 4, 6, is_right_side=False, under_shadow_rows=1)
    draw_stubby_leg(img, 18, 24, 4, 6, is_right_side=True, under_shadow_rows=1)

    # 5. Narrow woven seat in 3/4 top-down view (horizontal top plane + front wicker apron)
    seat_top = set()
    seat_apron = set()
    for x in range(9, 23):
        front_drop = 1 if 11 <= x <= 20 else 0
        y_top_start = 16
        y_top_end = 21 + front_drop
        y_apron_end = 23 + front_drop
        for y in range(y_top_start, y_top_end + 1):
            seat_top.add((x, y))
        for y in range(y_top_end + 1, y_apron_end + 1):
            seat_apron.add((x, y))

    # Small low woven side-rail bindings where fan ribs clasp the narrow seat
    left_scroll = {(8, 17), (8, 18), (8, 19), (8, 20)}
    right_scroll = {(23, 17), (23, 18), (23, 19), (23, 20)}
    seat_all = seat_top | seat_apron | left_scroll | right_scroll
    seat_border = outline_boundary(seat_all, w, h)

    for x, y in seat_all:
        if (x, y) in seat_border:
            # Keep backrest-to-seat inner seam a rich woven crease (cream[1]) except outer corners
            if y == 16 and 10 <= x <= 21:
                put(img, x, y, cream[1])
            else:
                put(img, x, y, cream[0])
            continue

        if (x, y) in seat_top:
            front_drop = 1 if 11 <= x <= 20 else 0
            y_lip = 21 + front_drop
            if y == y_lip:
                # Front braided lip highlight where horizontal seat turns into vertical apron
                put(img, x, y, cream[6] if x < 17 else cream[5])
            else:
                # Crisp woven cane checkerboard across the horizontal top plane
                checker = (x + y) % 2 == 0
                if x < 16 and y < 20:
                    c = cream[5] if checker else cream[4]
                elif x < 19:
                    c = cream[4] if checker else cream[3]
                else:
                    c = cream[3] if checker else cream[2]
                put(img, x, y, c)
        else:
            # Vertical front woven wicker apron
            u = (x - 9) / 13.0
            if u < 0.35:
                base_idx = 3
            elif u < 0.72:
                base_idx = 2
            else:
                base_idx = 1
            if x % 2 == 1 and base_idx > 1:
                base_idx -= 1
            put(img, x, y, cream[base_idx])

    # Crisp highlight on left side-rail binding
    put(img, 9, 18, cream[6])
    put(img, 9, 19, cream[5])
    put(img, 22, 18, cream[3])
    put(img, 22, 19, cream[2])

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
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
                        f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite contains no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Touch ImageDraw to confirm availability per Pillow contract
    _ = ImageDraw

    sprites = [
        ("fa-caravan-goblet-drum", (32, 32), draw_caravan_goblet_drum()),
        ("fa-desert-acacia", (48, 32), draw_desert_acacia()),
        ("fa-palm-frond-fan-chair", (32, 32), draw_palm_frond_fan_chair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()