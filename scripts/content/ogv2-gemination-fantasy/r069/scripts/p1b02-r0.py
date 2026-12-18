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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def set_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        set_px(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        set_px(img, x, y, color)


def fill_rect(img, x1, y1, x2, y2, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)], fill=color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: off-palette color {(r, g, b)} at ({x}, {y})")


def draw_brass_lunch_carrier():
    """32x32: Three shallow hammered-brass food tins stack beneath one tall carrying loop,
    with a turquoise lid and a broad latch running down the front."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    brass = PAL["yellow"]
    teal = PAL["teal"]
    steel = PAL["steel"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow at bottom
    for y in range(26, 31):
        for x in range(4, 28):
            dx = (x - 15.5) / 11.2
            dy = (y - 28.4) / 2.3
            d2 = dx * dx + dy * dy
            if d2 <= 0.65:
                set_px(img, x, y, ink[0])
            elif d2 <= 0.96:
                set_px(img, x, y, pave[0])

    # Helper for cylindrical front curvature across x = 6..25
    def curve_offset(x):
        if x in (6, 25):
            return 0
        if x in (7, 24):
            return 1
        if x in (8, 9, 22, 23):
            return 2
        return 3

    # Base cylindrical shading column index for hammered brass tins (x in 7..24)
    def brass_cyl_shade(x):
        if x == 7:
            return 2
        if x == 8:
            return 3
        if x in (9, 10, 11):
            return 4
        if x in (12, 13):
            return 3
        if x in (14, 15, 16, 17):
            return 3
        if x in (18, 19):
            return 3 if x == 18 else 2
        if x in (20, 21, 22):
            return 2
        return 1

    # 2. Three stacked shallow hammered-brass tins (bottom to top: Tin 3, Tin 2, Tin 1)
    # Tin 3 (bottom): y from 19+c .. 25+c (center 22..28)
    # Tin 2 (middle): y from 15+c .. 20+c (center 18..23)
    # Tin 1 (top):    y from 11+c .. 16+c (center 14..19)
    tin_bands = [
        (20, 25),  # Tin 3 fill 20+c..24+c, seam 25+c
        (16, 20),  # Tin 2 fill 16+c..19+c, seam 20+c
        (12, 16),  # Tin 1 fill 12+c..15+c, seam 16+c
    ]

    for y_start_base, y_end_base in tin_bands:
        for x in range(6, 26):
            c = curve_offset(x)
            y0 = y_start_base + c
            y1 = y_end_base + c
            if x in (6, 25):
                for y in range(y0, y1 + 1):
                    set_px(img, x, y, brass[0])
            else:
                base_idx = brass_cyl_shade(x)
                for y in range(y0, y1):
                    sh = base_idx
                    # Slight rolled top lip highlight right under upper seam
                    if y == y0 and y_start_base in (16, 20):
                        if x in (9, 10, 11):
                            sh = 5
                        elif x in (8, 12, 13):
                            sh = 4
                    set_px(img, x, y, brass[sh])
                # Curved bottom seam/outline of this tin
                set_px(img, x, y1, brass[0])

    # Staggered hammered-brass facet dimples across all three tins
    hammer_facets = [
        # (x, y_rel_to_curve, shade_idx)
        # Tin 1 (y_base 13..15 + c)
        (9, 13, 5), (10, 14, 3), (11, 14, 5), (12, 13, 4),
        (19, 14, 2), (20, 13, 3), (21, 14, 1), (22, 13, 1),
        # Tin 2 (y_base 17..19 + c)
        (8, 18, 4), (10, 17, 5), (10, 18, 3), (12, 18, 4), (11, 19, 3),
        (19, 18, 3), (20, 19, 1), (21, 17, 3), (22, 18, 1), (23, 17, 2),
        # Tin 3 (y_base 21..24 + c)
        (8, 22, 4), (9, 21, 5), (9, 22, 3), (11, 22, 5), (11, 23, 3), (12, 21, 4),
        (19, 22, 3), (20, 21, 3), (20, 23, 1), (21, 22, 1), (22, 23, 1), (23, 21, 2),
    ]
    for fx, fy_base, sh in hammer_facets:
        c = curve_offset(fx)
        set_px(img, fx, fy_base + c, brass[sh])

    # Slight stepped outer rim ticks at tin seams so the 3 stacked tiers read clearly in silhouette
    for y_seam_side in (16, 20):
        set_px(img, 5, y_seam_side, brass[0])
        set_px(img, 26, y_seam_side, brass[0])

    # 3. Turquoise lid (3/4 top elliptical dome + 2px overlapping front skirt)
    # Spans x = 6..25; y_top = 10 - c, y_lip = 10 + c, y_bot = 12 + c
    for x in range(6, 26):
        c = curve_offset(x)
        y_top = 10 - c
        y_lip = 10 + c
        y_bot = 12 + c
        if x in (6, 25):
            for y in range(y_top, y_bot + 1):
                set_px(img, x, y, teal[0])
            continue

        # Top outline & bottom lid-rim outline
        set_px(img, x, y_top, teal[0])
        set_px(img, x, y_bot, teal[0])

        # 3/4 visible top plane of the turquoise lid (y_top + 1 .. y_lip)
        for y in range(y_top + 1, y_lip + 1):
            if y == y_lip:
                # Front bevel ridge of lid top plane
                if x <= 8:
                    sh = 3
                elif x <= 14:
                    sh = 4
                elif x <= 19:
                    sh = 3
                else:
                    sh = 2
            else:
                # Top-left dome highlight grading to bottom-right
                dx = (x - 12.0) / 7.5
                dy = (y - 8.6) / 2.6
                dist = math.sqrt(dx * dx + dy * dy)
                if dist < 0.52:
                    sh = 5
                elif dist < 0.98:
                    sh = 4
                elif x <= 20:
                    sh = 3
                else:
                    sh = 2
            set_px(img, x, y, teal[sh])

        # Vertical front skirt of the lid (y_lip + 1 .. y_bot - 1)
        for y in range(y_lip + 1, y_bot):
            if x == 7:
                sh = 2
            elif x <= 12:
                sh = 3
            elif x <= 19:
                sh = 2
            else:
                sh = 1
            set_px(img, x, y, teal[sh])

    # Subtle recessed ring accent on the turquoise lid top plane
    for x in range(11, 17):
        set_px(img, x, 8, teal[5])
    set_px(img, 10, 9, teal[5])

    # 4. Tall carrying loop rising from bottom tin brackets and arching over the turquoise lid
    # Left & right vertical arms (x=3..5 and x=26..28, y=6..25)
    for y in range(6, 26):
        # Left arm
        set_px(img, 3, y, brass[0])
        set_px(img, 4, y, brass[4] if y < 16 else brass[3])
        set_px(img, 5, y, brass[0])
        # Right arm
        set_px(img, 26, y, brass[0])
        set_px(img, 27, y, brass[3] if y < 14 else brass[2])
        set_px(img, 28, y, brass[0])

    # Bottom side brackets clasping Tin 3 (y=23..26)
    fill_rect(img, 3, 23, 6, 26, brass[0])
    set_px(img, 4, 24, brass[5])
    set_px(img, 5, 24, brass[3])
    set_px(img, 4, 25, brass[3])
    set_px(img, 5, 25, brass[2])

    fill_rect(img, 25, 23, 28, 26, brass[0])
    set_px(img, 26, 24, brass[3])
    set_px(img, 27, 24, brass[2])
    set_px(img, 26, 25, brass[2])
    set_px(img, 27, 25, brass[1])

    # Upper arch of the tall loop (y=1..5), leaving open transparent gap y=5..6 above lid (y=7)
    arch_left = [
        # (x, y, shade)
        (4, 5, 0), (5, 5, 4), (6, 5, 0),
        (4, 4, 0), (5, 4, 4), (6, 4, 5), (7, 4, 0),
        (5, 3, 0), (6, 3, 5), (7, 3, 4), (8, 3, 0), (9, 3, 0),
        (6, 2, 0), (7, 2, 5), (8, 2, 5), (9, 2, 4), (10, 2, 4),
        (7, 1, 0), (8, 1, 0), (9, 1, 0), (10, 1, 0),
    ]
    for ax, ay, sh in arch_left:
        set_px(img, ax, ay, brass[sh])
        rx = 31 - ax
        rsh = 0 if sh == 0 else max(1, sh - 1)
        set_px(img, rx, ay, brass[rsh])

    # Thick rolled handle grip at top center of the tall loop (x=11..20, y=1..4)
    hline(img, 11, 20, 1, brass[0])
    hline(img, 11, 20, 4, brass[0])
    for x in range(11, 21):
        set_px(img, x, 2, brass[5] if x <= 17 else brass[4])
        set_px(img, x, 3, brass[4] if x <= 15 else brass[2])
    set_px(img, 11, 3, brass[3])
    set_px(img, 20, 3, brass[2])

    # 5. Broad latch running down the front (x=13..18, y=12..27)
    # 1px dark cast shadow onto tins to the right of the proud latch
    for y in range(15, 28):
        set_px(img, 19, y, brass[1])
    set_px(img, 19, 13, teal[1])
    set_px(img, 19, 14, teal[1])

    # Outer frame of the broad latch
    hline(img, 13, 18, 12, brass[0])
    hline(img, 13, 18, 27, brass[0])
    vline(img, 13, 12, 27, brass[0])
    vline(img, 18, 12, 27, brass[0])

    # Top hook lip grasping over the front edge of the turquoise lid (y=13..14)
    for x, sh in ((14, 5), (15, 5), (16, 4), (17, 3)):
        set_px(img, x, 13, brass[sh])
    for x, sh in ((14, 4), (15, 4), (16, 3), (17, 2)):
        set_px(img, x, 14, brass[sh])

    # Broad vertical strap plate running across all three tins (y=15..26, x=14..17)
    for y in range(15, 27):
        set_px(img, 14, y, brass[5])
        set_px(img, 15, y, brass[4])
        set_px(img, 16, y, brass[3])
        set_px(img, 17, y, brass[2])

    # Hinge & locking toggle clasp detail on upper latch (y=15..18)
    hline(img, 14, 17, 15, brass[0])
    set_px(img, 14, 16, steel[5])
    set_px(img, 15, 16, steel[4])
    set_px(img, 16, 16, steel[3])
    set_px(img, 17, 16, steel[1])
    set_px(img, 15, 17, brass[1])
    set_px(img, 16, 17, brass[1])
    hline(img, 14, 17, 18, brass[2])
    set_px(img, 14, 18, brass[4])

    # Horizontal embossed clasp ribs aligning with lower tin tiers
    for ry in (21, 25):
        set_px(img, 14, ry, brass[5])
        set_px(img, 15, ry, brass[5])
        set_px(img, 16, ry, brass[4])
        set_px(img, 17, ry, brass[3])
        hline(img, 14, 17, ry + 1, brass[1])
        set_px(img, 14, ry + 1, brass[2])

    return img


def draw_desert_sunburst_headboard():
    """48x32: A low indigo caravan bed has a half-sun headboard with five blunt gold rays,
    a bare woven top, and short splayed palmwood feet."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    navy = PAL["navy"]
    blue = PAL["blue"]
    gold = PAL["yellow"]
    straw = PAL["straw"]
    palm = PAL["cedar"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Ground contact shadow beneath low bed and splayed feet
    fill_rect(img, 6, 28, 41, 29, ink[0])
    hline(img, 8, 39, 27, pave[0])
    hline(img, 7, 40, 30, pave[0])
    fill_rect(img, 2, 29, 8, 30, pave[0])
    fill_rect(img, 39, 29, 45, 30, pave[0])
    fill_rect(img, 3, 29, 7, 30, ink[0])
    fill_rect(img, 40, 29, 44, 30, ink[0])

    # 2. Five blunt gold rays fanning around the half-sun headboard (y=1..12)
    cx, cy = 23.5, 13.5
    ray_specs = [
        (-68.0, 16.8),
        (-34.0, 13.8),
        (0.0, 12.6),
        (34.0, 13.8),
        (68.0, 16.8),
    ]
    ray_mask = {}
    for idx, (deg, along_max) in enumerate(ray_specs):
        rad = math.radians(deg)
        ux, uy = math.sin(rad), -math.cos(rad)
        px, py = math.cos(rad), math.sin(rad)
        for y in range(1, 14):
            for x in range(4, 44):
                vx, vy = x - cx, y - cy
                along = vx * ux + vy * uy
                perp = vx * px + vy * py
                # Slight flare to a crisp squared blunt tip
                half_w = 1.65 + 0.03 * max(0.0, along - 6.0)
                if 5.5 <= along <= along_max and abs(perp) <= half_w:
                    ray_mask[(x, y)] = (idx, deg, along, along_max, perp)

    for (x, y), (idx, deg, along, along_max, perp) in ray_mask.items():
        # Outline any ray pixel bordering empty space
        is_border = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in ray_mask:
                is_border = True
                break
        if is_border:
            set_px(img, x, y, gold[0])
        else:
            # 3/4 top-left bevel & radial shading
            top_neighbor_border = (x, y - 1) not in ray_mask or (
                (x, y - 2) not in ray_mask and y <= 9
            )
            if top_neighbor_border and x <= 32:
                sh = 5 if x <= 25 else 4
            elif perp < -0.25:
                sh = 4 if deg <= 10 else 3
            elif perp > 0.45:
                sh = 2 if deg <= 10 else 1
            else:
                sh = 3 if x <= 28 else 2
            set_px(img, x, y, gold[sh])

    # 3. Half-sun indigo headboard arch & low corner shoulders (y=6..13)
    arch_mask = set()
    for y in range(6, 14):
        for x in range(6, 42):
            dx = (x - cx) / 12.2
            dy = (y - 13.5) / 7.5
            in_semicircle = (dx * dx + dy * dy <= 1.0) and (y <= 13)
            in_shoulders = (11 <= y <= 13) and (6 <= x <= 41)
            if in_semicircle or in_shoulders:
                arch_mask.add((x, y))

    for (x, y) in arch_mask:
        is_outline = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1)):
            if (nx, ny) not in arch_mask:
                is_outline = True
                break
        if is_outline:
            set_px(img, x, y, navy[0])
        else:
            # 3/4 visible top rim thickness along the arch & shoulders
            if (x, y - 1) not in arch_mask or (x, y - 2) not in arch_mask:
                sh = 5 if x <= 23 else (4 if x <= 34 else 3)
            else:
                if x <= 16:
                    sh = 3
                elif x <= 29:
                    sh = 2
                else:
                    sh = 1
            set_px(img, x, y, navy[sh])

    # Carved inner gold half-sun boss set into the indigo headboard face (y=9..13, x=17..30)
    for y in range(9, 14):
        for x in range(17, 31):
            dx = (x - cx) / 5.4
            dy = (y - 13.3) / 3.6
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.72:
                    set_px(img, x, y, gold[0])
                elif x <= 22 and y <= 11:
                    set_px(img, x, y, gold[5])
                elif x <= 25:
                    set_px(img, x, y, gold[4])
                else:
                    set_px(img, x, y, gold[3])

    # 4. Rear splayed palmwood feet peeking behind back corners in 3/4 view (y=19..23)
    rear_left_rows = [
        (20, 3, 4),
        (21, 2, 4),
        (22, 2, 4),
    ]
    for ry, x1, x2 in rear_left_rows:
        for x in range(x1, x2 + 1):
            is_ed = (x == x1 or ry == 20 or ry == 22)
            set_px(img, x, ry, palm[0] if is_ed else palm[2])
        for x in range(47 - x2, 47 - x1 + 1):
            is_ed = (x == 47 - x1 or ry == 20 or ry == 22)
            set_px(img, x, ry, palm[0] if is_ed else palm[1])

    # 5. Low indigo caravan bed top plane (y=13..22) + bare woven top (x=7..40, y=14..20)
    # Slight 1px perspective flare from back (x=5..42 at y=13..17) to front (x=4..43 at y=18..22)
    for y in range(13, 23):
        xl = 5 if y <= 17 else 4
        xr = 47 - xl
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 13:
                set_px(img, x, y, navy[0])
            elif y in (21, 22):
                # Front indigo rail top plane
                if y == 21:
                    sh = 5 if x <= 18 else (4 if x <= 33 else 3)
                else:
                    sh = 4 if x <= 20 else (3 if x <= 35 else 2)
                set_px(img, x, y, navy[sh])
            else:
                # Side indigo rails top plane
                if x < 7:
                    set_px(img, x, y, navy[4] if x == xl + 1 else navy[3])
                elif x > 40:
                    set_px(img, x, y, navy[3] if x == 41 else navy[2])

    # Inner outline around bare woven recess
    hline(img, 6, 41, 13, navy[0])
    vline(img, 6, 14, 20, navy[0])
    vline(img, 41, 14, 20, navy[0])

    # Bare woven top (x=7..40, y=14..20): crisp 4x4 over-under reed/cord basketweave
    for y in range(14, 21):
        for x in range(7, 41):
            tx = (x - 7) % 4
            ty = (y - 14) % 4
            if (tx in (0, 1) and ty == 0) or (tx in (2, 3) and ty == 2):
                # Horizontal cord over
                sh = 5 if (x + y * 2) < 48 else 4
            elif (tx == 2 and ty in (0, 1)) or (tx == 0 and ty in (2, 3)):
                # Vertical cord over
                sh = 4 if (x + y * 2) < 52 else 3
            elif (tx == 3 and ty == 1) or (tx == 1 and ty == 3):
                # Deep weave pinhole
                sh = 1
            else:
                sh = 3 if x < 28 else 2

            # Recessed 1px inner frame drop shadow at top and left edges
            if y == 14 or x == 7:
                sh = max(0, sh - 1)
                if (tx == 3 and ty == 1) or (tx == 1 and ty == 3):
                    sh = 0
            # Subtle bottom-right shading
            elif x > 34 and y > 17:
                sh = max(1, sh - 1)

            set_px(img, x, y, straw[sh])

    # Periodic woven cord lashings wrapping onto the inner edges of the indigo front & back rails
    for lx in range(9, 40, 4):
        set_px(img, lx, 13, straw[3])
        set_px(img, lx + 1, 13, straw[2])
        set_px(img, lx, 21, straw[4])
        set_px(img, lx + 1, 21, straw[3])

    # Corner post caps with tiny gold caravan tack accents
    for cx_post, cy_post in ((5, 14), (41, 14), (4, 21), (42, 21)):
        set_px(img, cx_post + 1, cy_post, gold[4] if cx_post < 24 else gold[3])

    # 6. Low indigo caravan bed front apron/rail (y=23..26, x=4..43)
    hline(img, 4, 43, 26, navy[0])
    for y in range(23, 26):
        set_px(img, 4, y, navy[0])
        set_px(img, 43, y, navy[0])
        for x in range(5, 43):
            if y == 23:
                sh = 3 if x <= 26 else 2
                set_px(img, x, y, navy[sh])
            elif y == 24:
                # Carved caravan recessed molding with small brass/blue studs
                if 9 <= x <= 38:
                    if (x - 10) % 6 == 0:
                        set_px(img, x, y, gold[3] if x < 26 else gold[2])
                    elif (x - 13) % 6 == 0:
                        set_px(img, x, y, blue[3] if x < 26 else blue[2])
                    else:
                        set_px(img, x, y, navy[1])
                else:
                    set_px(img, x, y, navy[2] if x < 24 else navy[1])
            else:
                set_px(img, x, y, navy[1])

    # 7. Short splayed palmwood feet at front-left & front-right corners (y=26..30)
    # Left foot splays outward from x=5..9 at y=26 down to x=3..7 at y=30
    left_foot_rows = [
        (26, 5, 9, [0, 4, 3, 2, 0]),
        (27, 4, 9, [0, 5, 4, 3, 1, 0]),
        (28, 3, 8, [0, 5, 3, 2, 1, 0]),
        (29, 3, 7, [0, 4, 3, 1, 0]),
        (30, 3, 6, [0, 0, 0, 0]),
    ]
    for fy, x1, x2, shades in left_foot_rows:
        for i, x in enumerate(range(x1, x2 + 1)):
            set_px(img, x, fy, palm[shades[i]])

    # Right foot splays outward from x=38..42 at y=26 down to x=40..44 at y=30
    right_foot_rows = [
        (26, 38, 42, [0, 3, 2, 1, 0]),
        (27, 38, 43, [0, 4, 3, 2, 1, 0]),
        (28, 39, 44, [0, 3, 2, 2, 1, 0]),
        (29, 40, 44, [0, 3, 2, 1, 0]),
        (30, 41, 44, [0, 0, 0, 0]),
    ]
    for fy, x1, x2, shades in right_foot_rows:
        for i, x in enumerate(range(x1, x2 + 1)):
            set_px(img, x, fy, palm[shades[i]])

    return img


def draw_water_sellers_yoke_rest():
    """48x32: A curved datewood carrying yoke forms the back of a low woven bench,
    with broad upturned tips and a blue seat stretched above two block feet."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    blue = PAL["blue"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Ground contact shadow under the two block feet and softly bridging beneath the bench
    fill_rect(img, 6, 28, 16, 30, pave[0])
    fill_rect(img, 31, 28, 41, 30, pave[0])
    fill_rect(img, 7, 28, 15, 29, ink[0])
    fill_rect(img, 32, 28, 40, 29, ink[0])
    hline(img, 16, 31, 29, pave[0])
    hline(img, 18, 29, 29, ink[0])

    # 2. Two datewood backrest posts rising from rear bench rails up to the carrying yoke (y=10..14)
    for px0, shades in ((11, [0, 5, 4, 2, 0]), (32, [0, 4, 3, 1, 0])):
        for y in range(10, 15):
            for dx, sh in enumerate(shades):
                set_px(img, px0 + dx, y, wood[sh])
        # Taut blue cord lashing binding the carrying yoke onto the backrest posts
        set_px(img, px0 + 1, 11, blue[4])
        set_px(img, px0 + 2, 11, blue[3])
        set_px(img, px0 + 3, 11, blue[2])
        set_px(img, px0 + 1, 12, blue[3])
        set_px(img, px0 + 2, 12, blue[2])
        set_px(img, px0 + 3, 12, blue[1])

    # 3. Curved datewood carrying yoke with broad upturned tips (x=1..46, y=2..11)
    def yoke_y_bounds(x):
        d = abs(x - 23.5)
        if d <= 4.5:
            # Central contoured shoulder saddle
            return (6, 11)
        if d <= 9.5:
            # Curved carrying arms dipping gently
            return (7, 11)
        if d <= 12.5:
            return (6, 11)
        if d <= 13.5:
            # Carved bucket-rope notch right inside each upturned tip
            return (6, 10)
        if d <= 14.5:
            return (4, 10)
        if d <= 15.5:
            return (3, 9)
        if d <= 16.5:
            return (2, 9)
        if d <= 18.5:
            return (2, 8)
        if d <= 19.5:
            return (2, 7)
        if d <= 20.5:
            return (3, 7)
        if d <= 21.5:
            return (3, 6)
        return (4, 6)

    yoke_mask = set()
    for x in range(1, 47):
        yt, yb = yoke_y_bounds(x)
        for y in range(yt, yb + 1):
            yoke_mask.add((x, y))

    for (x, y) in yoke_mask:
        yt, yb = yoke_y_bounds(x)
        is_outline = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in yoke_mask:
                is_outline = True
                break
        if is_outline:
            set_px(img, x, y, wood[0])
        else:
            rel_y = y - yt
            span = yb - yt
            # Top 2 interior rows form the visible 3/4 top plane of the curved yoke & broad tips
            if rel_y == 1:
                sh = 6 if x <= 26 else 5
            elif rel_y == 2 and span >= 5:
                sh = 5 if x <= 30 else 4
            elif rel_y == span - 1:
                sh = 2 if x <= 28 else 1
            else:
                sh = 4 if x <= 18 else (3 if x <= 34 else 2)
                # Subtle horizontal datewood grain streaks
                if (x + y * 3) % 7 == 0:
                    sh = max(1, sh - 1)
            set_px(img, x, y, wood[sh])

    # Highlight the central shoulder-cradle bevel and broad upturned tip planes
    for x in range(20, 28):
        set_px(img, x, 7, wood[6] if x <= 25 else wood[5])
    for x in range(4, 9):
        set_px(img, x, 3, wood[6])
        set_px(img, x, 4, wood[5])
    for x in range(39, 44):
        set_px(img, x, 3, wood[5])
        set_px(img, x, 4, wood[4])

    # 4. Low bench frame & stretched blue woven seat (y=13..24, x=6..41)
    # Datewood exposed left and right side stretcher rails (x=6..8 and x=39..41)
    for y in range(13, 25):
        xl = 7 if y <= 16 else 6
        xr = 47 - xl
        # Left end-rail
        for x in range(xl, 9):
            if x == xl or y in (13, 24):
                set_px(img, x, y, wood[0])
            elif y <= 20:
                set_px(img, x, y, wood[5] if x == xl + 1 else wood[4])
            else:
                set_px(img, x, y, wood[4] if y == 21 else wood[3])
        # Right end-rail
        for x in range(39, xr + 1):
            if x == xr or y in (13, 24):
                set_px(img, x, y, wood[0])
            elif y <= 20:
                set_px(img, x, y, wood[4] if x == 39 else wood[3])
            else:
                set_px(img, x, y, wood[3] if y == 21 else wood[2])

    # Vertical outline seams between side wood rails and stretched blue seat
    vline(img, 9, 13, 24, blue[0])
    vline(img, 38, 13, 24, blue[0])
    hline(img, 9, 38, 13, blue[0])
    hline(img, 9, 38, 24, wood[0])

    # Stretched blue woven seat top plane (x=10..37, y=14..20)
    for y in range(14, 21):
        for x in range(10, 38):
            tx = (x - 10) % 4
            ty = (y - 14) % 4
            if (tx in (0, 1) and ty == 0) or (tx in (2, 3) and ty == 2):
                # Horizontal woven blue strap passing over
                sh = 5 if (x + y * 2) < 50 else 4
            elif (tx == 2 and ty in (0, 1)) or (tx == 0 and ty in (2, 3)):
                # Vertical woven blue strap passing over
                sh = 4 if (x + y * 2) < 54 else 3
            elif (tx == 3 and ty == 1) or (tx == 1 and ty == 3):
                # Tight interstitial weave pit
                sh = 1
            else:
                sh = 3 if x < 28 else 2

            # Slight shadow right behind backrest posts at y=14
            if y == 14 and (11 <= x <= 16 or 31 <= x <= 36):
                sh = max(1, sh - 1)
            elif x >= 33 and y >= 18:
                sh = max(1, sh - 1)

            set_px(img, x, y, blue[sh])

    # Taut blue strap anchor wraps biting across the left and right datewood rails
    for wy in (15, 17, 19):
        set_px(img, 8, wy, blue[3])
        set_px(img, 39, wy, blue[2])

    # Stretched blue seat wrapping tightly over the front rail (y=21..23, x=10..37)
    for x in range(10, 38):
        rib = ((x - 10) % 3 != 2)
        if rib:
            set_px(img, x, 21, blue[5] if x <= 23 else blue[4])
            set_px(img, x, 22, blue[3] if x <= 26 else blue[2])
            set_px(img, x, 23, blue[2] if x <= 26 else blue[1])
        else:
            # Groove between parallel stretched vertical straps
            set_px(img, x, 21, blue[3] if x <= 24 else blue[2])
            set_px(img, x, 22, blue[2] if x <= 24 else blue[1])
            set_px(img, x, 23, blue[1])

    # 5. Two chunky datewood block feet (left x=7..15, right x=32..40, y=24..29)
    # Open center span x=16..31 below y=24 makes the two block feet unmistakable.

    # Left block foot: front face x=7..13, y=24..29 + receding inner side x=14..15, y=24..28
    hline(img, 7, 15, 24, wood[0])
    hline(img, 7, 13, 29, wood[0])
    vline(img, 7, 24, 29, wood[0])
    vline(img, 15, 24, 28, wood[0])
    set_px(img, 14, 28, wood[0])

    for y in range(25, 29):
        set_px(img, 8, y, wood[5])
        set_px(img, 9, y, wood[4])
        set_px(img, 10, y, wood[4] if y != 27 else wood[3])
        set_px(img, 11, y, wood[3])
        set_px(img, 12, y, wood[3] if y == 25 else wood[2])
        set_px(img, 13, y, wood[1])  # Corner vertical ridge
        if y < 28:
            set_px(img, 14, y, wood[1])  # Shaded receding inner block side

    # End-grain wood detail on left block foot
    set_px(img, 9, 26, wood[5])
    set_px(img, 11, 27, wood[2])

    # Right block foot: receding inner side x=32..33, y=24..28 + front face x=34..40, y=24..29
    hline(img, 32, 40, 24, wood[0])
    hline(img, 34, 40, 29, wood[0])
    vline(img, 40, 24, 29, wood[0])
    vline(img, 32, 24, 28, wood[0])
    set_px(img, 33, 28, wood[0])

    for y in range(25, 29):
        if y < 28:
            set_px(img, 33, y, wood[2])  # Inner left side catching slight top-left light
        set_px(img, 34, y, wood[4])  # Front-left vertical edge
        set_px(img, 35, y, wood[3])
        set_px(img, 36, y, wood[3] if y == 25 else wood[2])
        set_px(img, 37, y, wood[2])
        set_px(img, 38, y, wood[2] if y == 25 else wood[1])
        set_px(img, 39, y, wood[1])

    # End-grain wood detail on right block foot
    set_px(img, 35, 26, wood[4])
    set_px(img, 37, 27, wood[1])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-caravan-brass-lunch-carrier", (32, 32), draw_brass_lunch_carrier()),
        ("fa-desert-sunburst-headboard", (48, 32), draw_desert_sunburst_headboard()),
        ("fa-water-sellers-yoke-rest", (48, 32), draw_water_sellers_yoke_rest()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()