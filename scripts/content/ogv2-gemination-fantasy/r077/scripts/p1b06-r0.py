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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGBS = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def pset(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        pset(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        pset(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, col)


def draw_cloth_roll(img, x0, y0, y_bot, ramp, core_col):
    # Vertical cylindrical body (6px wide)
    for y in range(y0 + 2, y_bot + 1):
        pset(img, x0, y, ramp[0])
        pset(img, x0 + 1, y, ramp[3])
        pset(img, x0 + 2, y, ramp[5])
        pset(img, x0 + 3, y, ramp[4])
        pset(img, x0 + 4, y, ramp[2])
        pset(img, x0 + 5, y, ramp[0])
        # Subtle rolled cloth seam and weave ticks
        if (y - y0) % 3 == 0:
            pset(img, x0 + 3, y, ramp[3])
        if y > y0 + 4:
            pset(img, x0 + 4, y, ramp[1])

    # 3/4 elliptical top face with hollow core spiral
    hline(img, x0 + 1, x0 + 4, y0, ramp[0])
    pset(img, x0, y0 + 1, ramp[0])
    pset(img, x0 + 1, y0 + 1, ramp[5])
    pset(img, x0 + 2, y0 + 1, ramp[5])
    pset(img, x0 + 3, y0 + 1, ramp[4])
    pset(img, x0 + 4, y0 + 1, ramp[3])
    pset(img, x0 + 5, y0 + 1, ramp[0])

    pset(img, x0, y0 + 2, ramp[0])
    pset(img, x0 + 1, y0 + 2, ramp[4])
    pset(img, x0 + 2, y0 + 2, core_col)
    pset(img, x0 + 3, y0 + 2, PAL["wood"][0])
    pset(img, x0 + 4, y0 + 2, ramp[2])
    pset(img, x0 + 5, y0 + 2, ramp[0])

    pset(img, x0 + 1, y0 + 3, ramp[3])
    pset(img, x0 + 2, y0 + 3, ramp[2])
    pset(img, x0 + 3, y0 + 3, ramp[1])
    pset(img, x0 + 4, y0 + 3, ramp[1])


def make_bookbinder_bin():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cream = PAL["cream"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    blue = PAL["blue"]
    navy = PAL["navy"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    steel = PAL["steel"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow on floor
    hline(img, 3, 28, 28, pave[0])
    hline(img, 5, 26, 29, pave[0])
    hline(img, 7, 24, 29, ink[0])
    hline(img, 8, 23, 30, pave[0])
    hline(img, 2, 6, 27, pave[0])
    hline(img, 25, 29, 27, pave[0])

    # 2. Freestanding wooden bin frame (back rail, corner posts, feet)
    rect(img, 6, 8, 25, 10, wood[0])
    hline(img, 7, 24, 9, wood[4])
    pset(img, 7, 9, wood[5])
    pset(img, 8, 9, wood[5])
    # Wooden corner posts
    rect(img, 6, 8, 7, 15, wood[0])
    vline(img, 7, 9, 14, wood[4])
    rect(img, 24, 8, 25, 15, wood[0])
    vline(img, 24, 9, 14, wood[2])

    # Bottom wooden base rail & feet
    rect(img, 6, 26, 25, 28, wood[0])
    hline(img, 8, 23, 27, wood[2])
    # Left wooden foot
    rect(img, 6, 26, 8, 29, wood[0])
    pset(img, 7, 27, wood[4])
    pset(img, 7, 28, wood[3])
    # Right wooden foot
    rect(img, 23, 26, 25, 29, wood[0])
    pset(img, 24, 27, wood[2])
    pset(img, 24, 28, wood[1])

    # 3. Deep shadowed bin interior cavity
    rect(img, 7, 10, 24, 17, wood[0])
    rect(img, 8, 10, 23, 16, ink[0])

    # 4. Stiff rolls of blue and ochre bookcloth rising behind the bib
    # Back row (3 tall rolls)
    draw_cloth_roll(img, 7, 3, 16, blue, cedar[2])
    draw_cloth_roll(img, 13, 1, 16, yellow, cedar[2])
    draw_cloth_roll(img, 19, 4, 16, orange, cedar[1])
    # Mid row (2 rolls tucked in front of back row, behind the apron bib)
    draw_cloth_roll(img, 9, 6, 17, orange, cedar[2])
    draw_cloth_roll(img, 16, 5, 17, navy, cedar[1])
    # Brighten mid-right blue roll highlights using blue ramp so it clearly reads blue
    vline(img, 18, 8, 15, blue[4])
    vline(img, 17, 8, 15, blue[3])
    pset(img, 17, 6, blue[5])
    pset(img, 18, 6, blue[4])

    # 5. Two wide side pockets (3/4 open mouths + pleated canvas sides)
    # Left wide pocket (x=1..6, y=13..26)
    rect(img, 2, 13, 6, 15, cream[0])
    hline(img, 2, 5, 14, cream[5])
    hline(img, 3, 5, 15, wood[0])  # Open pocket cavity
    pset(img, 1, 14, cream[0])
    pset(img, 1, 15, cream[0])
    pset(img, 2, 15, cream[6])
    rect(img, 1, 16, 6, 25, cream[0])
    hline(img, 2, 5, 26, cream[0])
    # Left pocket shading (top-left lit)
    hline(img, 2, 5, 16, cream[6])
    rect(img, 2, 17, 2, 24, cream[5])
    rect(img, 3, 17, 4, 24, cream[4])
    rect(img, 5, 17, 5, 24, cream[2])  # Pleat crease near bin wall
    hline(img, 2, 5, 25, cream[3])
    hline(img, 2, 4, 18, cream[3])  # Pocket stitch band

    # Right wide pocket (x=25..30, y=13..26)
    rect(img, 25, 13, 29, 15, cream[0])
    hline(img, 26, 29, 14, cream[3])
    hline(img, 26, 28, 15, wood[0])  # Open pocket cavity
    pset(img, 30, 14, cream[0])
    pset(img, 30, 15, cream[0])
    pset(img, 29, 15, cream[4])
    rect(img, 25, 16, 30, 25, cream[0])
    hline(img, 26, 29, 26, cream[0])
    # Right pocket shading (darker side)
    hline(img, 26, 29, 16, cream[4])
    rect(img, 26, 17, 26, 24, cream[3])
    rect(img, 27, 17, 28, 24, cream[2])
    rect(img, 29, 17, 29, 24, cream[1])
    hline(img, 26, 29, 25, cream[1])
    hline(img, 27, 29, 18, cream[1])  # Pocket stitch band

    # 6. Apron-shaped front: bib straps, narrower upper bib, curved cutaways, lower skirt
    # Leather/wood straps connecting bib top corners back to bin side posts
    pset(img, 7, 11, cedar[0])
    pset(img, 8, 11, cedar[4])
    pset(img, 9, 12, cedar[3])
    pset(img, 10, 12, cedar[2])
    pset(img, 24, 11, cedar[0])
    pset(img, 23, 11, cedar[2])
    pset(img, 22, 12, cedar[2])
    pset(img, 21, 12, cedar[1])

    # Apron row-by-row width (bib at top, curved side cutaways, full apron skirt below)
    apron_spans = {
        11: (11, 20),
        12: (11, 20),
        13: (10, 21),
        14: (10, 21),
        15: (8, 23),
        16: (7, 24),
        17: (7, 24),
        18: (7, 24),
        19: (7, 24),
        20: (7, 24),
        21: (7, 24),
        22: (7, 24),
        23: (7, 24),
        24: (7, 24),
        25: (7, 24),
        26: (8, 23),
    }

    for y, (xl, xr) in apron_spans.items():
        for x in range(xl, xr + 1):
            if y == 11 or y == 26 or x == xl or x == xr:
                pset(img, x, y, cream[0])
            else:
                # Top-left directional canvas shading
                if y == 12:
                    col = cream[6] if x < 18 else cream[5]
                elif x <= 12:
                    col = cream[5]
                elif x <= 18:
                    col = cream[4]
                elif x <= 21:
                    col = cream[3]
                else:
                    col = cream[2]
                if y == 25:
                    col = cream[3] if x < 17 else cream[2]
                pset(img, x, y, col)

    # Ensure curved cutaway transitions have clean dark outlines without holes
    for pt in [(10, 12), (21, 12), (9, 14), (8, 14), (22, 14), (23, 14), (7, 15), (24, 15), (7, 25), (24, 25)]:
        pset(img, pt[0], pt[1], cream[0])

    # Bib corner steel grommets
    pset(img, 12, 13, steel[5])
    pset(img, 12, 14, steel[1])
    pset(img, 19, 13, steel[4])
    pset(img, 19, 14, steel[1])

    # Stitched front apron patch seam on lower bib/skirt
    hline(img, 11, 20, 17, cream[2])
    hline(img, 11, 20, 18, cream[6])
    vline(img, 11, 18, 23, cream[3])
    vline(img, 20, 18, 23, cream[2])
    hline(img, 12, 19, 23, cream[2])
    vline(img, 15, 18, 22, cream[3])  # Divided tool slot stitch on apron front

    return img


def eval_cubic_bezier(p0, p1, p2, p3, steps=240):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = (mt ** 3) * p0[0] + 3 * (mt ** 2) * t * p1[0] + 3 * mt * (t ** 2) * p2[0] + (t ** 3) * p3[0]
        y = (mt ** 3) * p0[1] + 3 * (mt ** 2) * t * p1[1] + 3 * mt * (t ** 2) * p2[1] + (t ** 3) * p3[1]
        pts.append((x, y))
    return pts


def min_dist_to_pts(px, py, pts):
    best = 1e9
    for qx, qy in pts:
        d2 = (px - qx) ** 2 + (py - qy) ** 2
        if d2 < best:
            best = d2
    return math.sqrt(best)


def draw_lamp_shade(img, cx, y_top):
    cream = PAL["cream"]
    yellow = PAL["yellow"]

    # Brass socket cap nestled at top center of shade
    brass_cap_0 = [yellow[0], yellow[5], yellow[4], yellow[2], yellow[0]]
    brass_cap_1 = [yellow[0], yellow[4], yellow[3], yellow[1], yellow[0]]
    for i, col in enumerate(brass_cap_0):
        pset(img, cx - 2 + i, y_top, col)
    for i, col in enumerate(brass_cap_1):
        pset(img, cx - 2 + i, y_top + 1, col)

    # 3/4 top-down downward-facing cream dome & convex bottom rim (9px wide)
    rows = [
        # dy=2: top crown plane (7px)
        (-3, [cream[0], cream[6], cream[6], cream[5], cream[4], cream[3], cream[0]]),
        # dy=3: upper dome plane (7px)
        (-3, [cream[0], cream[6], cream[6], cream[5], cream[4], cream[2], cream[0]]),
        # dy=4: shoulder transition (9px)
        (-4, [cream[0], cream[6], cream[6], cream[5], cream[5], cream[4], cream[3], cream[2], cream[0]]),
        # dy=5: front bell face (9px)
        (-4, [cream[0], cream[5], cream[6], cream[5], cream[4], cream[3], cream[2], cream[1], cream[0]]),
        # dy=6: lower bell face (9px)
        (-4, [cream[0], cream[5], cream[5], cream[4], cream[4], cream[3], cream[2], cream[1], cream[0]]),
        # dy=7: flared rim lip with warm bulb bounce along lower edge (9px)
        (-4, [cream[0], cream[4], cream[5], cream[5], cream[4], cream[3], cream[2], cream[1], cream[0]]),
        # dy=8: convex front rim bottom edge (9px)
        (-4, [cream[0], cream[0], yellow[4], cream[5], cream[4], yellow[3], cream[2], cream[0], cream[0]]),
        # dy=9: lowest arc of 3/4 elliptical opening (5px)
        (-2, [cream[0], cream[0], cream[0], cream[0], cream[0]]),
    ]
    for idx, (dx_start, cols) in enumerate(rows):
        y = y_top + 2 + idx
        for i, col in enumerate(cols):
            pset(img, cx + dx_start + i, y, col)


def make_swan_neck_lamp():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow under broad oval foot
    for y in range(38, 47):
        for x in range(3, 29):
            nx = (x - 15.5) / 12.0
            ny = (y - 42.0) / 4.4
            d = nx * nx + ny * ny
            if d <= 1.0:
                pset(img, x, y, ink[0] if d <= 0.72 else pave[0])

    # 2. Broad oval brass foot in 3/4 view (thick vertical front edge + visible oval top plane)
    # Lower rim / vertical cylinder thickness of foot
    for y in range(36, 45):
        for x in range(5, 27):
            nx = (x - 15.5) / 10.6
            ny = (y - 40.2) / 4.2
            d = nx * nx + ny * ny
            if d <= 1.0:
                if d > 0.80 or y == 44:
                    col = yellow[0]
                elif x <= 8:
                    col = yellow[3]
                elif x <= 13:
                    col = yellow[5]
                elif x <= 17:
                    col = yellow[3]
                elif x <= 21:
                    col = yellow[2]
                else:
                    col = yellow[1]
                pset(img, x, y, col)

    # Upper 3/4 oval plane of foot
    for y in range(34, 43):
        for x in range(5, 27):
            nx = (x - 15.5) / 10.6
            ny = (y - 38.4) / 3.9
            d = nx * nx + ny * ny
            if d <= 1.0:
                if d > 0.82:
                    # Dark outline around outer top, bright brass bevel along front lip
                    if y >= 40 and 8 <= x <= 22:
                        col = yellow[4] if x <= 15 else yellow[3]
                    else:
                        col = yellow[0]
                else:
                    # Top-left lit metallic sheen across oval surface
                    if x + (y - 35) * 1.4 < 15.5:
                        col = yellow[5] if (x <= 12 and y <= 38) else yellow[4]
                    elif x < 20:
                        col = yellow[3]
                    else:
                        col = yellow[2]
                pset(img, x, y, col)

    # Ensure crisp outer outline around entire oval foot silhouette
    for y in range(34, 45):
        for x in range(5, 27):
            if img.getpixel((x, y))[3] == 255 and img.getpixel((x, y)) not in (ink[0], pave[0]):
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    px, py = x + dx, y + dy
                    if not (0 <= px < 32 and 0 <= py < 48):
                        pset(img, x, y, yellow[0])
                    else:
                        nb = img.getpixel((px, py))
                        if nb[3] == 0 or nb in (ink[0], pave[0]):
                            pset(img, x, y, yellow[0])

    # Central stepped brass hub/collar where both necks emerge
    for y in range(35, 40):
        for x in range(11, 21):
            nx = (x - 15.5) / 4.3
            ny = (y - 37.3) / 2.1
            d = nx * nx + ny * ny
            if d <= 1.0:
                if d > 0.68:
                    pset(img, x, y, yellow[0])
                elif x <= 15:
                    pset(img, x, y, yellow[5] if y <= 37 else yellow[4])
                else:
                    pset(img, x, y, yellow[2])

    # Small cream switch button on front-left of brass foot
    pset(img, 10, 39, cream[6])
    pset(img, 10, 40, cream[2])

    # 3. Two thick brass swan necks curving outward to different heights
    left_pts = (
        eval_cubic_bezier((14.3, 36.5), (13.6, 29.0), (13.4, 19.0), (13.3, 10.0))
        + eval_cubic_bezier((13.3, 10.0), (13.1, 2.2), (5.0, 1.8), (5.0, 8.2))
    )
    right_pts = (
        eval_cubic_bezier((16.7, 36.5), (17.6, 31.0), (18.1, 25.0), (18.3, 18.5))
        + eval_cubic_bezier((18.3, 18.5), (18.5, 10.8), (26.0, 10.4), (26.0, 17.2))
    )

    for pts in (left_pts, right_pts):
        for y in range(1, 39):
            for x in range(1, 31):
                d = min_dist_to_pts(x, y, pts)
                if d <= 1.70:
                    if d > 0.96:
                        pset(img, x, y, yellow[0])
                    else:
                        d_lit = min_dist_to_pts(x + 0.55, y + 0.55, pts)
                        if d_lit <= 0.48:
                            pset(img, x, y, yellow[5])
                        elif d_lit <= 0.85:
                            pset(img, x, y, yellow[4])
                        else:
                            pset(img, x, y, yellow[2])

    # Smooth brass junction collar at base of twin necks
    hline(img, 13, 18, 36, yellow[4])
    pset(img, 13, 36, yellow[0])
    pset(img, 18, 36, yellow[0])
    pset(img, 16, 36, yellow[2])
    pset(img, 17, 36, yellow[2])

    # 4. Downward-facing cream shades at two distinct heights
    draw_lamp_shade(img, 5, 8)    # Higher left shade
    draw_lamp_shade(img, 26, 17)  # Lower right shade

    return img


def draw_square_songbook(img, x0, y0):
    blue = PAL["blue"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]

    # 7px wide (x0..x0+6) square blue songbook in 3/4 view:
    # Back cover top edge (y0) + cream page block top plane (y0+1) + 7x7 square front cover (y0+2..y0+8)
    hline(img, x0, x0 + 6, y0, blue[0])
    pset(img, x0, y0 + 1, blue[0])
    hline(img, x0 + 1, x0 + 5, y0 + 1, cream[5])
    pset(img, x0 + 4, y0 + 1, cream[4])
    pset(img, x0 + 5, y0 + 1, cream[3])
    pset(img, x0 + 6, y0 + 1, blue[0])

    for dy in range(2, 9):
        y = y0 + dy
        for dx in range(7):
            x = x0 + dx
            if dx == 0 or dx == 6 or dy == 2:
                col = blue[0] if (dx == 0 or dx == 6) else blue[5]
                if dy == 2 and (dx == 0 or dx == 6):
                    col = blue[0]
            elif dx == 1:
                # Book spine ridge on left
                col = blue[2] if dy < 7 else blue[1]
            else:
                if dy == 3 and dx <= 4:
                    col = blue[5]
                elif dy >= 7:
                    col = blue[2] if dx <= 3 else blue[1]
                else:
                    col = blue[4] if dx <= 4 else blue[3]
            pset(img, x, y, col)

    # Tiny gold music note motif centered on square blue cover
    pset(img, x0 + 4, y0 + 4, yellow[5])
    pset(img, x0 + 4, y0 + 5, yellow[4])
    pset(img, x0 + 3, y0 + 6, yellow[5])
    pset(img, x0 + 4, y0 + 6, yellow[4])


def make_songbook_accordion_case():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    maple = PAL["maple"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # Helper for front zig-zag accordion lip height across x=4..28
    # Three V-triangles: [4..12] apex 8, [12..20] apex 16, [20..28] apex 24
    def lip_y(x):
        seg = (x - 4) % 8
        dist = seg if seg <= 4 else (8 - seg)
        return 9 + dist * 2  # y=9 at back valleys (4,12,20,28) -> y=17 at front apexes (8,16,24)

    # 1. Soft opaque contact shadow following zig-zag concertina base on floor
    for x in range(2, 30):
        if x < 4:
            yb = 21
        elif x > 28:
            yb = 21
        else:
            yb = lip_y(x) + 11
        pset(img, x, yb + 1, ink[0])
        pset(img, x, yb + 2, pave[0])
    hline(img, 7, 9, 30, pave[0])
    hline(img, 15, 17, 30, pave[0])
    hline(img, 23, 25, 30, pave[0])

    # 2. Dark red concertina back spine & deep triangular compartment interiors (top plane)
    hline(img, 4, 28, 6, maple[0])
    hline(img, 4, 28, 7, maple[4])
    hline(img, 4, 28, 8, maple[2])

    for comp_x in (4, 12, 20):
        apex = comp_x + 4
        for x in range(comp_x + 1, comp_x + 8):
            yl = lip_y(x)
            for y in range(8, yl):
                # Shade deep triangular interior walls (left inner wall dark, right inner wall subtly lit)
                if x < apex:
                    col = maple[0] if y >= yl - 3 else maple[1]
                elif x > apex:
                    col = maple[1] if y >= yl - 2 else maple[2]
                else:
                    col = maple[0]
                pset(img, x, y, col)

    # 3. Three square blue songbooks nestled inside the three deep triangular compartments
    # Each book sits against the back wall while the deep front V-cavity remains visible in front
    for comp_x in (4, 12, 20):
        draw_square_songbook(img, comp_x + 1, 2)

    # Internal dark-red accordion divider joints between compartments at x=12 and x=20
    for jx in (12, 20):
        pset(img, jx, 6, maple[0])
        pset(img, jx, 7, maple[4])
        pset(img, jx, 8, maple[3])
        pset(img, jx, 9, maple[2])

    # 4. Pleated concertina front face (y = lip_y(x) .. lip_y(x) + 11)
    # Overdraws lower corners of songbooks so they tuck cleanly inside the triangular pockets
    for x in range(4, 29):
        yt = lip_y(x)
        yb = yt + 11
        seg = (x - 4) % 8

        if x in (4, 12, 20, 28):
            # Inward valley crease
            pset(img, x, yt, maple[3] if x == 4 else maple[2])
            vline(img, x, yt + 1, yb, maple[0])
        elif seg < 4:
            # Left-facing accordion pleat wall (lit from top-left)
            pset(img, x, yt - 1, maple[0])  # Crisp inner lip outline against book/interior
            pset(img, x, yt, maple[5])      # Top leather bevel highlight
            for y in range(yt + 1, yb):
                pset(img, x, y, maple[4] if y < yt + 6 else maple[3])
            pset(img, x, yb, maple[0])
        elif seg == 4:
            # Forward-pointing vertical prow ridge (x = 8, 16, 24)
            pset(img, x, yt - 1, maple[0])
            pset(img, x, yt, maple[5])
            for y in range(yt + 1, yb):
                pset(img, x, y, maple[4] if y < yt + 8 else maple[3])
            pset(img, x, yb, maple[0])
        else:
            # Right-facing accordion pleat wall (shaded side)
            pset(img, x, yt - 1, maple[0])
            pset(img, x, yt, maple[3])
            for y in range(yt + 1, yb):
                pset(img, x, y, maple[2] if y < yt + 6 else maple[1])
            pset(img, x, yb, maple[0])

    # 5. Rigid hardback left & right covers (showing the case opening sideways on the floor)
    # Left rigid end-board (x=1..4, y=6..21)
    rect(img, 1, 7, 3, 21, maple[0])
    pset(img, 2, 6, maple[0])
    pset(img, 3, 6, maple[0])
    pset(img, 2, 7, maple[5])
    pset(img, 3, 7, maple[5])
    vline(img, 2, 8, 20, maple[4])
    vline(img, 3, 8, 20, maple[3])
    # Brass snap stud on left cover
    pset(img, 1, 14, yellow[0])
    pset(img, 2, 14, yellow[5])

    # Right rigid end-board (x=28..30, y=6..21)
    rect(img, 29, 7, 30, 21, maple[0])
    pset(img, 29, 6, maple[0])
    pset(img, 29, 7, maple[3])
    vline(img, 29, 8, 20, maple[1])
    # Open unlatched brass clasp tab extending sideways on right
    rect(img, 29, 13, 31, 16, yellow[0])
    pset(img, 29, 14, yellow[3])
    pset(img, 30, 14, yellow[5])
    pset(img, 29, 15, yellow[2])
    pset(img, 30, 15, yellow[4])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-bookbinder-cloth-apron-bin", (32, 32), make_bookbinder_bin()),
        ("fa-swan-neck-reading-lamp", (32, 48), make_swan_neck_lamp()),
        ("fa-songbook-accordion-case", (32, 32), make_songbook_accordion_case()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()