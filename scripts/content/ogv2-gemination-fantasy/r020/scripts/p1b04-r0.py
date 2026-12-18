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


def hex_to_rgba(hex_str, alpha=255):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGBS = {hex_to_rgba(c)[:3] for cols in PALETTE.values() for c in cols}


def set_px(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def draw_hbox(px, w, h, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        set_px(px, w, h, x, y, color)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGBS:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def draw_aloe_blade(px, w, h, p0, p1, p2, base_half_w, is_right_side=False):
    blue = RAMPS["blue"]
    samples = []
    steps = 140
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        bx = mt * mt * p0[0] + 2.0 * mt * t * p1[0] + t * t * p2[0]
        by = mt * mt * p0[1] + 2.0 * mt * t * p1[1] + t * t * p2[1]
        tx = 2.0 * mt * (p1[0] - p0[0]) + 2.0 * t * (p2[0] - p1[0])
        ty = 2.0 * mt * (p1[1] - p0[1]) + 2.0 * t * (p2[1] - p1[1])
        tlen = math.hypot(tx, ty) or 1.0
        tx /= tlen
        ty /= tlen
        # Normal pointing toward downward/underside keel (ny >= 0)
        n1 = (-ty, tx)
        n2 = (ty, -tx)
        nx, ny = n1 if n1[1] >= n2[1] else n2
        samples.append((t, bx, by, nx, ny))

    mask = {}
    tooth_positions = (0.30, 0.56, 0.80)
    for y in range(h):
        for x in range(w):
            cx = x + 0.5
            cy = y + 0.5
            best_dist2 = 1e9
            best = None
            for t, bx, by, nx, ny in samples:
                dx = cx - bx
                dy = cy - by
                d2 = dx * dx + dy * dy
                if d2 < best_dist2:
                    best_dist2 = d2
                    best = (t, dx * nx + dy * ny)
            if best is None:
                continue
            t, signed_d = best
            swell = 0.84 + 0.24 * math.sin(math.pi * min(1.0, t * 1.15))
            half_w = max(0.55, base_half_w * (1.0 - (t ** 1.42)) * swell)
            w_top = half_w * 0.95
            w_bot = half_w * 1.08
            for tp in tooth_positions:
                if abs(t - tp) < 0.045:
                    w_top += 0.82 * (1.0 - abs(t - tp) / 0.045)
            if -w_top <= signed_d <= w_bot and math.sqrt(best_dist2) <= max(w_top, w_bot) + 0.45:
                u = (signed_d + w_top) / max(0.001, (w_top + w_bot))
                mask[(x, y)] = (t, u)

    tip_xy = (int(round(p2[0])), int(round(p2[1])))
    if 0 <= tip_xy[0] < w and 0 <= tip_xy[1] < h:
        mask[tip_xy] = (1.0, 0.3)

    outline_set = set()
    for (x, y), (t, u) in mask.items():
        is_edge = False
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + ox, y + oy) not in mask:
                is_edge = True
                break
        if is_edge and t > 0.06:
            outline_set.add((x, y))

    for (x, y), (t, u) in mask.items():
        if (x, y) in outline_set:
            set_px(px, w, h, x, y, blue[0])
        else:
            near_tooth = any(abs(t - tp) < 0.055 for tp in tooth_positions) and u < 0.34
            if near_tooth:
                col = blue[5]
            elif t < 0.16:
                col = blue[1] if u > 0.5 else blue[2]
            else:
                if not is_right_side:
                    if u < 0.23:
                        col = blue[5]
                    elif u < 0.56:
                        col = blue[3] if 0.38 <= u <= 0.46 else blue[4]
                    elif u < 0.80:
                        col = blue[2]
                    else:
                        col = blue[1]
                else:
                    if u < 0.22:
                        col = blue[5] if t > 0.35 else blue[4]
                    elif u < 0.54:
                        col = blue[3]
                    elif u < 0.78:
                        col = blue[2]
                    else:
                        col = blue[1]
            set_px(px, w, h, x, y, col)


def make_blue_aloe():
    rng = random.Random(202601)
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    brick = RAMPS["brick"]
    blue = RAMPS["blue"]
    glass = RAMPS["glass"]
    coolwhite = RAMPS["coolwhite"]
    ink = RAMPS["ink"]

    # 1. Soft stepped ground contact shadow (opaque dark ramp shades)
    draw_hbox(px, w, h, 8, 23, 30, ink[0])
    set_px(px, w, h, 7, 30, brick[0])
    set_px(px, w, h, 24, 30, brick[0])
    draw_hbox(px, w, h, 5, 26, 29, ink[0])
    draw_hbox(px, w, h, 26, 28, 28, ink[0])

    # 2. Low mound of red grit (y=19..29)
    mound_spans = {
        19: (11, 20),
        20: (8, 23),
        21: (6, 25),
        22: (5, 26),
        23: (4, 27),
        24: (3, 28),
        25: (3, 29),
        26: (2, 29),
        27: (3, 28),
        28: (5, 26),
        29: (8, 23),
    }
    mound_mask = set()
    for y, (x0, x1) in mound_spans.items():
        for x in range(x0, x1 + 1):
            mound_mask.add((x, y))

    for (x, y) in mound_mask:
        is_border = any((x + dx, y + dy) not in mound_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_border:
            set_px(px, w, h, x, y, brick[0])
        else:
            # Top-left to bottom-right lighting across mound
            lit = (x - 4) * 0.55 + (y - 20) * 1.15 + rng.uniform(-0.45, 0.45)
            if lit < 5.0:
                col = brick[4]
            elif lit < 9.2:
                col = brick[3]
            elif lit < 13.5:
                col = brick[2]
            else:
                col = brick[1]
            set_px(px, w, h, x, y, col)

    # Explicit coarse grit pebbles & angular gravel clusters
    pebbles = [
        # Left lit slope pebbles
        (6, 23, brick[6]), (7, 23, brick[5]), (7, 24, brick[2]),
        (4, 25, brick[5]), (5, 25, brick[4]), (5, 26, brick[1]),
        (8, 25, brick[5]), (9, 25, brick[4]), (9, 26, brick[1]),
        (8, 22, brick[5]), (9, 22, brick[3]),
        (6, 27, brick[4]), (7, 27, brick[2]),
        (3, 26, brick[4]),
        # Front grit pebbles under cut blade
        (10, 27, brick[4]), (11, 27, brick[2]),
        (14, 28, brick[4]), (15, 28, brick[2]),
        (18, 28, brick[3]), (19, 28, brick[1]),
        # Right shaded slope grit clusters
        (21, 23, brick[4]), (22, 23, brick[3]), (22, 24, brick[1]),
        (24, 24, brick[4]), (25, 24, brick[2]), (25, 25, brick[1]),
        (21, 26, brick[3]), (22, 26, brick[1]),
        (26, 26, brick[3]), (27, 26, brick[1]),
        (23, 27, brick[2]), (24, 27, brick[1]),
        (23, 21, brick[4]),
    ]
    for gx, gy, gcol in pebbles:
        if (gx, gy) in mound_mask:
            set_px(px, w, h, gx, gy, gcol)

    # Cast shadows from overhanging side blades onto grit mound
    for sx, sy in ((6, 21), (7, 21), (8, 21), (9, 21), (21, 21), (22, 21), (23, 22), (24, 22)):
        if (sx, sy) in mound_mask:
            set_px(px, w, h, sx, sy, brick[1])

    # 3. Four intact thick splaying blue aloe blades
    # Blade 1: Upper-Left
    draw_aloe_blade(px, w, h, (14.0, 18.0), (10.2, 8.8), (5.0, 2.0), 3.65, is_right_side=False)
    # Blade 2: Upper-Right
    draw_aloe_blade(px, w, h, (16.5, 18.0), (20.8, 8.8), (26.0, 3.0), 3.65, is_right_side=True)
    # Blade 3: Mid-Left
    draw_aloe_blade(px, w, h, (13.0, 19.5), (6.5, 14.8), (1.0, 16.0), 3.55, is_right_side=False)
    # Blade 4: Mid-Right
    draw_aloe_blade(px, w, h, (18.0, 19.5), (24.5, 15.2), (30.0, 17.0), 3.55, is_right_side=True)

    # Rosette heart depth pocket where blades converge
    for rx in range(13, 18):
        set_px(px, w, h, rx, 16, blue[1] if rx >= 15 else blue[2])
        set_px(px, w, h, rx, 15, blue[0] if rx in (13, 17) else blue[1])

    # 4. Blade 5: Cut front blade exposing a bright 3D block of translucent gel
    # Cast shadow under front cut blade onto grit
    draw_hbox(px, w, h, 11, 19, 27, brick[0])
    draw_hbox(px, w, h, 12, 19, 28, brick[1])
    set_px(px, w, h, 14, 28, brick[3])  # preserve one front pebble glint

    # Intact base of front blade emerging from rosette center (y=16..19)
    row_16 = [(13, blue[0]), (14, blue[3]), (15, blue[3]), (16, blue[2]), (17, blue[0])]
    row_17 = [(11, blue[0]), (12, blue[5]), (13, blue[4]), (14, blue[4]), (15, blue[3]), (16, blue[3]), (17, blue[2]), (18, blue[0])]
    row_18 = [(10, blue[0]), (11, blue[5]), (12, blue[4]), (13, blue[4]), (14, blue[4]), (15, blue[3]), (16, blue[3]), (17, blue[2]), (18, blue[1]), (19, blue[0])]
    # y=19: Clean transverse cut across upper blue aloe skin
    row_19 = [
        (9, blue[0]), (10, blue[5]), (11, blue[4]),
        (12, blue[5]), (13, blue[5]), (14, blue[5]), (15, blue[4]), (16, blue[3]), (17, blue[3]),
        (18, blue[2]), (19, blue[1]), (20, blue[0]),
    ]

    # y=20..22: Top 3/4 plane of exposed translucent gel block cradled by side blue rind
    row_20 = [
        (9, blue[0]), (10, blue[4]),
        (11, glass[6]), (12, glass[5]), (13, glass[5]), (14, glass[5]), (15, glass[6]), (16, glass[5]), (17, glass[4]), (18, glass[4]),
        (19, blue[2]), (20, blue[0]),
    ]
    row_21 = [
        (9, blue[0]), (10, blue[3]),
        (11, coolwhite[5]), (12, glass[6]), (13, glass[6]), (14, glass[6]), (15, glass[5]), (16, glass[5]), (17, glass[5]), (18, glass[4]),
        (19, blue[1]), (20, blue[0]),
    ]
    # y=22: Crisp front-top specular ridge of the 3D gel block & cut front ends of side rind
    row_22 = [
        (9, blue[0]), (10, blue[2]),
        (11, coolwhite[5]), (12, coolwhite[5]), (13, coolwhite[5]), (14, coolwhite[5]), (15, glass[6]), (16, glass[6]), (17, glass[6]), (18, glass[5]),
        (19, blue[1]), (20, blue[0]),
    ]

    # y=23..25: Protruding vertical front cut face of the bright translucent gel block
    row_23 = [
        (10, glass[0]),
        (11, glass[6]), (12, glass[5]), (13, coolwhite[5]), (14, glass[6]), (15, glass[5]), (16, glass[5]), (17, glass[4]), (18, glass[3]),
        (19, glass[0]),
    ]
    row_24 = [
        (10, glass[0]),
        (11, glass[5]), (12, glass[6]), (13, glass[5]), (14, glass[5]), (15, glass[5]), (16, glass[4]), (17, glass[4]), (18, glass[3]),
        (19, glass[0]),
    ]
    row_25 = [
        (10, glass[0]),
        (11, glass[4]), (12, glass[4]), (13, glass[5]), (14, glass[5]), (15, glass[4]), (16, glass[3]), (17, glass[3]), (18, glass[2]),
        (19, glass[0]),
    ]

    # y=26..27: Lower blue rind cradling underneath the translucent gel block
    row_26 = [
        (10, blue[0]),
        (11, blue[3]), (12, blue[2]), (13, blue[2]), (14, blue[2]), (15, blue[1]), (16, blue[1]), (17, blue[1]), (18, blue[1]),
        (19, blue[0]),
    ]
    row_27 = [(x, blue[0]) for x in range(11, 19)]

    front_blade_rows = {
        16: row_16, 17: row_17, 18: row_18, 19: row_19,
        20: row_20, 21: row_21, 22: row_22, 23: row_23,
        24: row_24, 25: row_25, 26: row_26, 27: row_27,
    }
    for y, entries in front_blade_rows.items():
        for x, col in entries:
            set_px(px, w, h, x, y, col)

    return img


def make_tablet_mold():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    draw = ImageDraw.Draw(img)

    brick = RAMPS["brick"]
    yellow = RAMPS["yellow"]
    ink = RAMPS["ink"]

    # 1. Ground contact shadow under bottom & right edge of thick flat clay slab
    draw_hbox(px, w, h, 3, 29, 15, ink[0])
    set_px(px, w, h, 2, 15, brick[0])
    set_px(px, w, h, 30, 15, brick[0])
    set_px(px, w, h, 30, 14, ink[0])
    for sy in range(10, 15):
        set_px(px, w, h, 31, sy, ink[0] if sy >= 12 else brick[0])

    # 2. Clay mold silhouette & 3/4 top plane (y=0..7) + thick front face (y=8..14)
    # Top plane is 7px (y=1..7) out of 15px object height (~46%), front face is 7px (y=8..14)
    draw_hbox(px, w, h, 2, 28, 0, brick[0])

    # y=1: Back rim of top clay surface (with subtle 3/4 foreshortened corner taper)
    set_px(px, w, h, 1, 1, brick[0])
    for x in range(2, 29):
        if x < 10:
            col = brick[6] if x in (3, 4, 5) else brick[5]
        elif x < 21:
            col = brick[4]
        else:
            col = brick[3]
        set_px(px, w, h, x, 1, col)
    set_px(px, w, h, 29, 1, brick[0])

    # y=2..6: Main top plane across x=0..30 before punching the 4 hexagonal wells
    for y in range(2, 7):
        set_px(px, w, h, 0, y, brick[0])
        for x in range(1, 30):
            if x == 1:
                col = brick[6] if y <= 4 else brick[5]
            elif x < 12:
                col = brick[5] if y <= 3 else brick[4]
            elif x < 23:
                col = brick[4]
            elif x < 29:
                col = brick[3]
            else:
                col = brick[2]
            set_px(px, w, h, x, y, col)
        set_px(px, w, h, 30, y, brick[0])

    # y=7: Top-front ridge bevel highlight separating top plane from front vertical wall
    set_px(px, w, h, 0, 7, brick[0])
    for x in range(1, 30):
        if x < 12:
            col = brick[6]
        elif x < 23:
            col = brick[5]
        elif x < 28:
            col = brick[4]
        else:
            col = brick[3]
        set_px(px, w, h, x, 7, col)
    set_px(px, w, h, 30, 7, brick[0])

    # y=8..13: Thick front face of red clay slab showing depth, kiln shading, and pitting
    draw.rectangle([1, 8, 29, 13], fill=brick[2])
    for y in range(8, 14):
        set_px(px, w, h, 0, y, brick[0])
        set_px(px, w, h, 30, y, brick[0])
        for x in range(1, 30):
            if x == 1:
                col = brick[4] if y <= 11 else brick[3]
            elif x < 10:
                col = brick[3] if y <= 10 else brick[2]
            elif x < 21:
                col = brick[2] if y <= 11 else brick[1]
            elif x < 28:
                col = brick[2] if y == 8 else brick[1]
            else:
                col = brick[1] if y <= 10 else brick[0]
            set_px(px, w, h, x, y, col)

    # Terracotta texture details on front face (subtle pits, grit flecks, hairline crack)
    front_details = [
        (4, 9, brick[4]), (5, 9, brick[4]),
        (6, 11, brick[1]), (7, 11, brick[3]),
        (11, 10, brick[3]), (12, 12, brick[0]), (13, 12, brick[2]),
        (24, 9, brick[3]), (25, 10, brick[0]), (25, 11, brick[0]), (26, 11, brick[2]),
    ]
    for dx, dy, dcol in front_details:
        set_px(px, w, h, dx, dy, dcol)

    # y=14: Bottom clay outline
    draw_hbox(px, w, h, 1, 29, 14, brick[0])

    # 3. Helper for 6x5 foreshortened hexagonal wells (6 distinct sides, y=2..6)
    # Hex offsets relative to left x0:
    # dy=0 (y=2): dx=2..3 (2px flat back edge)
    # dy=1 (y=3): dx=1..4 (4px upper diagonals)
    # dy=2 (y=4): dx=0..5 (6px sharp left/right vertices)
    # dy=3 (y=5): dx=1..4 (4px lower diagonals)
    # dy=4 (y=6): dx=2..3 (2px flat front edge)
    def draw_empty_hex_well(x0):
        # Row y=2: deep cast shadow under back overhang
        set_px(px, w, h, x0 + 2, 2, brick[0])
        set_px(px, w, h, x0 + 3, 2, brick[0])
        # Row y=3: shaded left inner wall, lit right-back inner facet
        set_px(px, w, h, x0 + 1, 3, brick[0])
        set_px(px, w, h, x0 + 2, 3, brick[1])
        set_px(px, w, h, x0 + 3, 3, brick[2])
        set_px(px, w, h, x0 + 4, 3, brick[3])
        # Row y=4: widest hex vertices; left vertex in deep shadow, right vertex catching top-left light
        set_px(px, w, h, x0 + 0, 4, brick[0])
        set_px(px, w, h, x0 + 1, 4, brick[0])
        set_px(px, w, h, x0 + 2, 4, brick[1])
        set_px(px, w, h, x0 + 3, 4, brick[1])
        set_px(px, w, h, x0 + 4, 4, brick[3])
        set_px(px, w, h, x0 + 5, 4, brick[4])
        # Row y=5: deep well floor + lit right slope
        set_px(px, w, h, x0 + 1, 5, brick[0])
        set_px(px, w, h, x0 + 2, 5, brick[1])
        set_px(px, w, h, x0 + 3, 5, brick[2])
        set_px(px, w, h, x0 + 4, 5, brick[3])
        # Row y=6: front inner wall of deep hex well
        set_px(px, w, h, x0 + 2, 6, brick[1])
        set_px(px, w, h, x0 + 3, 6, brick[2])
        # Crisp rim catchlight on lower-right diagonal bevel outside the cavity
        set_px(px, w, h, x0 + 4, 6, brick[5])

    # Well 1 (x=2..7): Deep empty hexagonal well
    draw_empty_hex_well(2)

    # Well 2 (x=9..14): Hexagonal well filled FLUSH with smooth yellow paste
    paste_pixels = [
        # y=2 (dx=2..3)
        (11, 2, yellow[5]), (12, 2, yellow[4]),
        # y=3 (dx=1..4)
        (10, 3, yellow[5]), (11, 3, yellow[5]), (12, 3, yellow[4]), (13, 3, yellow[3]),
        # y=4 (dx=0..5)
        (9, 4, yellow[4]), (10, 4, yellow[5]), (11, 4, yellow[4]), (12, 4, yellow[4]), (13, 4, yellow[3]), (14, 4, yellow[1]),
        # y=5 (dx=1..4)
        (10, 5, yellow[4]), (11, 5, yellow[4]), (12, 5, yellow[3]), (13, 5, yellow[2]),
        # y=6 (dx=2..3)
        (11, 6, yellow[2]), (12, 6, yellow[0]),
    ]
    for px_x, px_y, pcol in paste_pixels:
        set_px(px, w, h, px_x, px_y, pcol)
    # Subtle clay rim contact around flush paste well
    set_px(px, w, h, 10, 2, brick[3])
    set_px(px, w, h, 13, 2, brick[3])

    # Well 3 (x=16..21): Deep hexagonal well EXPOSED BY A CHIP in the front edge
    draw_empty_hex_well(16)
    # Break open the front edge (y=6..10, x=16..21) to expose Well 3's deep vertical interior!
    chip_pixels = [
        # y=6: front wall of Well 3 broken open, widening cavity forward
        (17, 6, brick[2]), (18, 6, brick[1]), (19, 6, brick[2]), (20, 6, brick[4]),
        # y=7: front top rim completely chipped away across x=17..20
        (16, 7, brick[5]), (17, 7, brick[0]), (18, 7, brick[1]), (19, 7, brick[2]), (20, 7, brick[5]), (21, 7, brick[6]),
        # y=8: exposed interior vertical walls & flat deep floor of Well 3
        (16, 8, brick[3]), (17, 8, brick[0]), (18, 8, brick[1]), (19, 8, brick[3]), (20, 8, brick[5]), (21, 8, brick[3]),
        # y=9: raw lighter terracotta fracture shelf right below the exposed well floor
        (17, 9, brick[4]), (18, 9, brick[5]), (19, 9, brick[6]), (20, 9, brick[4]),
        # y=10: crisp dark undercut shadow cast onto front clay wall below the jagged chip
        (17, 10, brick[1]), (18, 10, brick[0]), (19, 10, brick[0]), (20, 10, brick[1]),
    ]
    for cx, cy, ccol in chip_pixels:
        set_px(px, w, h, cx, cy, ccol)

    # Well 4 (x=23..28): Deep empty hexagonal well on right side
    draw_empty_hex_well(23)
    set_px(px, w, h, 27, 6, brick[4])

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-blue-aloe": ((32, 32), make_blue_aloe()),
        "fa-tablet-mold": ((32, 16), make_tablet_mold()),
    }

    for sprite_id, (expected_size, img) in sprites.items():
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()