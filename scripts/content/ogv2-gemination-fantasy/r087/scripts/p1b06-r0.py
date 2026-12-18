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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=col)


def ellipse_set(cx, cy, rx, ry, w, h):
    pts = set()
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                pts.add((x, y))
    return pts


def rotated_ellipse_set(cx, cy, rx, ry, angle_deg, w, h):
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    pts = set()
    for y in range(h):
        for x in range(w):
            ux = x - cx
            uy = y - cy
            lx = (ux * ca + uy * sa) / rx
            ly = (-ux * sa + uy * ca) / ry
            if lx * lx + ly * ly <= 1.0:
                pts.add((x, y))
    return pts


def boundary_4(mask):
    b = set()
    for x, y in mask:
        if (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        ):
            b.add((x, y))
    return b


def draw_contact_shadow(img, cx, cy, rx, ry):
    w, h = img.size
    outer = ellipse_set(cx, cy, rx, ry, w, h)
    inner = ellipse_set(cx, cy, rx * 0.72, ry * 0.65, w, h)
    for x, y in outer:
        put(img, x, y, PAL["asphalt"][1])
    for x, y in inner:
        put(img, x, y, PAL["ink"][0])


def make_bookbinder_apron_stool():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cedar = PAL["cedar"]
    leather = PAL["darkwood"]
    wood = PAL["wood"]
    cream = PAL["cream"]
    white = PAL["white"]
    yellow = PAL["yellow"]
    maple = PAL["maple"]

    # 1. Soft opaque contact shadow
    draw_contact_shadow(img, 15.5, 27.2, 12.2, 3.2)

    # 2. Back legs & side cross-stretchers (beech wood in shadow)
    for y in range(15, 26):
        # Back-left leg
        put(img, 7, y, cedar[0])
        put(img, 8, y, cedar[2])
        put(img, 9, y, cedar[1])
        put(img, 10, y, cedar[0])
        # Back-right leg
        put(img, 21, y, cedar[0])
        put(img, 22, y, cedar[2])
        put(img, 23, y, cedar[1])
        put(img, 24, y, cedar[0])
    hline(img, 8, 9, 25, cedar[0])
    hline(img, 22, 23, 25, cedar[0])

    # Side rungs between front and back legs
    for x in range(5, 9):
        put(img, x, 20, cedar[0])
        put(img, x, 21, cedar[3])
        put(img, x, 22, cedar[0])
    for x in range(23, 27):
        put(img, x, 20, cedar[0])
        put(img, x, 21, cedar[2])
        put(img, x, 22, cedar[0])

    # Front cross-rung peeking beside apron
    hline(img, 6, 25, 23, cedar[0])
    hline(img, 6, 25, 24, cedar[3])
    hline(img, 18, 25, 24, cedar[2])
    hline(img, 6, 25, 25, cedar[0])

    # 3. Front beech legs (angled slightly outward toward floor)
    for y in range(14, 29):
        t = (y - 14) / 14.0
        lx = int(round(6.0 - 2.0 * t))
        rx = 31 - (lx + 3)
        if y == 28:
            hline(img, lx + 1, lx + 2, y, cedar[0])
            hline(img, rx + 1, rx + 2, y, cedar[0])
        else:
            # Front-left leg (lit from top-left)
            put(img, lx, y, cedar[0])
            put(img, lx + 1, y, cedar[5] if y < 23 else cedar[4])
            put(img, lx + 2, y, cedar[4] if y < 25 else cedar[3])
            put(img, lx + 3, y, cedar[0])
            # Front-right leg (shaded right)
            put(img, rx, y, cedar[0])
            put(img, rx + 1, y, cedar[3])
            put(img, rx + 2, y, cedar[2] if y < 24 else cedar[1])
            put(img, rx + 3, y, cedar[0])

    # 4. Dark leather apron belt wrapped around the round seat rim
    rim_mask = set()
    for dy in [7.6, 8.8, 10.0, 11.2]:
        rim_mask |= ellipse_set(15.5, dy, 12.4, 5.0, w, h)
    rim_border = boundary_4(rim_mask)
    for x, y in rim_mask:
        if (x, y) in rim_border:
            put(img, x, y, leather[0])
        else:
            if x < 9:
                col = leather[4]
            elif x < 16:
                col = leather[3]
            elif x < 22:
                col = leather[2]
            else:
                col = leather[1]
            if y >= 14 and x < 17:
                col = leather[2]
            put(img, x, y, col)

    # Round beech wood seat top plane (3/4 top-down ellipse, ~38% of height)
    top_mask = ellipse_set(15.5, 7.2, 11.8, 4.8, w, h)
    top_border = boundary_4(top_mask)
    for x, y in top_mask:
        if (x, y) in top_border:
            put(img, x, y, cedar[0])
        else:
            # Top-left lighting + concentric beech wood turnings
            dist_tl = math.hypot((x - 11.5) / 10.0, (y - 5.2) / 4.2)
            ring = math.hypot((x - 15.5) / 9.5, (y - 7.2) / 3.8)
            if dist_tl < 0.48:
                col = cedar[6]
            elif dist_tl < 1.05:
                col = cedar[5]
            elif dist_tl < 1.55:
                col = cedar[4]
            else:
                col = cedar[3]
            # Subtle wood ring grain
            if 0.62 < ring < 0.74 and (x + y) % 2 == 0 and col != cedar[6]:
                col = cedar[4] if col == cedar[5] else cedar[3]
            put(img, x, y, col)

    # Brass cinch buckle on left side of the leather seat-wrap
    put(img, 5, 11, yellow[0])
    put(img, 6, 11, yellow[4])
    put(img, 7, 11, yellow[3])
    put(img, 5, 12, yellow[3])
    put(img, 6, 12, leather[1])
    put(img, 7, 12, yellow[2])
    put(img, 5, 13, yellow[0])
    put(img, 6, 13, yellow[3])
    put(img, 7, 13, yellow[1])

    # 5. Hanging dark leather apron skirt in front of legs
    apron_mask = set()
    for y in range(13, 27):
        for x in range(8, 24):
            if y == 26 and (x < 10 or x > 21):
                continue
            if y == 25 and (x == 8 or x == 23):
                continue
            apron_mask.add((x, y))
    for x, y in apron_mask:
        if (
            x == 8
            or x == 23
            or (y == 25 and x in (9, 22))
            or y == 26
            or (y == 24 and x in (8, 23))
        ):
            put(img, x, y, leather[0])
        else:
            if x <= 11:
                col = leather[4]
            elif x <= 17:
                col = leather[3]
            elif x <= 20:
                col = leather[2]
            else:
                col = leather[1]
            # Leather crease highlight on left drape
            if x == 9 and 14 <= y <= 23:
                col = leather[5]
            put(img, x, y, col)

    # Seam line where skirt hangs from seat belt
    hline(img, 9, 15, 15, leather[4])
    hline(img, 16, 22, 15, leather[2])

    # 6. Cream book rising from inside the oversized pocket
    # Book covers x=11..20, y=12..19 (tilted slightly for volume)
    rect(img, 11, 12, 20, 19, cream[0])
    # Top 3/4 page thickness block
    hline(img, 13, 19, 13, white[6])
    put(img, 12, 13, cream[5])
    # Left rounded bookbinder spine (x=12)
    vline(img, 12, 14, 18, cream[3])
    put(img, 12, 14, cream[5])
    put(img, 12, 16, cream[5])
    # Front cream book cover (x=13..19, y=14..18)
    for y in range(14, 19):
        for x in range(13, 20):
            if x + y <= 29:
                col = cream[6] if (x <= 15 and y == 14) else cream[5]
            elif x <= 17:
                col = cream[4]
            else:
                col = cream[3]
            put(img, x, y, col)
    # Embossed bookplate detail on cream cover
    hline(img, 15, 17, 15, cream[2])
    hline(img, 15, 17, 16, cream[5])

    # 7. Oversized front leather pocket holding the book against the front legs
    pocket_mask = set()
    for y in range(18, 26):
        for x in range(9, 23):
            if y == 25 and (x < 11 or x > 20):
                continue
            if y == 24 and (x == 9 or x == 22):
                continue
            pocket_mask.add((x, y))
    pocket_border = boundary_4(pocket_mask)
    for x, y in pocket_mask:
        if (x, y) in pocket_border:
            put(img, x, y, leather[0])
        else:
            # Bulging volume over the tucked-in book
            if 11 <= x <= 16 and 19 <= y <= 22:
                col = leather[5] if x <= 13 else leather[4]
            elif x <= 18:
                col = leather[3]
            else:
                col = leather[2]
            put(img, x, y, col)

    # Rolled top leather lip of oversized pocket
    hline(img, 10, 15, 18, wood[4])
    hline(img, 16, 21, 18, leather[4])
    # Brass corner rivets on pocket mouth
    put(img, 10, 18, yellow[4])
    put(img, 21, 18, yellow[3])
    # Contrast saddle-stitching around pocket perimeter
    for sy in (20, 22):
        put(img, 10, sy, wood[5])
        put(img, 21, sy, wood[4])
    for sx in (12, 15, 19):
        put(img, sx, 24, wood[4])

    # Small red ribbon bookmark draping over pocket rim
    put(img, 17, 17, maple[4])
    put(img, 17, 18, maple[4])
    put(img, 17, 19, maple[3])
    put(img, 18, 20, maple[2])

    return img


def make_poppy_book_lamp():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    wood = PAL["wood"]
    green = PAL["green"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    red = PAL["red"]
    maple = PAL["maple"]
    orange = PAL["orange"]

    # 1. Soft opaque contact shadow on floor
    draw_contact_shadow(img, 15.5, 42.8, 13.5, 4.2)

    # 2. Shared oval floor base (dark walnut wood with brass bevel accent)
    base_rim = set()
    for cy in [38.2, 39.2, 40.4]:
        base_rim |= ellipse_set(15.5, cy, 12.5, 5.0, w, h)
    rim_b = boundary_4(base_rim)
    for x, y in base_rim:
        if (x, y) in rim_b:
            put(img, x, y, wood[0])
        else:
            put(img, x, y, wood[2] if x < 16 else wood[1])

    base_top = ellipse_set(15.5, 38.0, 12.3, 4.7, w, h)
    top_b = boundary_4(base_top)
    for x, y in base_top:
        if (x, y) in top_b:
            if y >= 41:
                # Brass trim inlay along front rim of oval base
                put(img, x, y, yellow[3] if x < 17 else yellow[2])
            else:
                put(img, x, y, wood[0])
        else:
            d = (x - 10.0) * 0.65 + (y - 35.5) * 1.1
            if d < 3.5:
                col = wood[5]
            elif d < 8.5:
                col = wood[4]
            elif d < 13.5:
                col = wood[3]
            else:
                col = wood[2]
            put(img, x, y, col)

    # Contact shadow of green book and stem flange on oval base
    for y in range(36, 42):
        for x in range(6, 21):
            if (x, y) in base_top and (x, y) not in top_b:
                put(img, x, y, wood[1])

    # 3. Closed green book resting on the oval floor base (3/4 top-down tome)
    # Bottom green board edge
    hline(img, 6, 18, 41, green[0])
    hline(img, 7, 18, 40, green[1])
    # Front cream page block (x=7..18, y=37..39) & right fore-edge (x=18..19, y=30..39)
    rect(img, 7, 37, 18, 39, cream[4])
    hline(img, 7, 17, 38, cream[5])
    hline(img, 9, 18, 39, cream[3])
    vline(img, 19, 30, 39, cream[3])
    vline(img, 18, 31, 37, cream[4])
    vline(img, 20, 30, 39, green[0])
    put(img, 19, 40, green[0])

    # Rounded left book spine (x=5..7, y=30..40)
    for y in range(30, 41):
        put(img, 5, y, green[0])
        put(img, 6, y, green[3] if y < 35 else green[2])
        put(img, 7, y, green[2] if y < 36 else green[1])
    put(img, 6, 30, green[0])
    put(img, 6, 40, green[0])
    # Gold spine ribs
    put(img, 6, 33, yellow[3])
    put(img, 6, 37, yellow[3])

    # Top green book cover plane (x=6..19, y=29..37 -> clear 9px top surface)
    cover_poly = [(7, 29), (19, 29), (18, 37), (6, 37)]
    draw.polygon(cover_poly, fill=green[3], outline=green[0])
    for y in range(30, 37):
        for x in range(7, 19):
            if x == 18 and y >= 34:
                continue
            # Warm pool of light from the poppy lamp bowing directly above (12, 32)
            dist_lamp = math.hypot((x - 12.2), (y - 32.5) * 1.25)
            if dist_lamp < 2.4:
                col = green[5]
            elif dist_lamp < 4.5:
                col = green[4]
            elif x <= 15 and y <= 34:
                col = green[3]
            else:
                col = green[2]
            put(img, x, y, col)

    # Gold corner & centerpiece tooling on green cover
    put(img, 12, 32, yellow[4])
    put(img, 13, 32, yellow[4])
    put(img, 12, 33, yellow[3])
    put(img, 13, 33, yellow[3])
    put(img, 8, 30, yellow[3])
    put(img, 17, 30, yellow[3])
    put(img, 7, 36, yellow[3])
    put(img, 17, 36, yellow[2])

    # 4. Stout curved brass stem fixed to the same oval floor base
    # Stepped brass mounting socket on right-rear of oval base
    flange_low = ellipse_set(23.8, 37.2, 3.8, 2.2, w, h)
    flange_lb = boundary_4(flange_low)
    for x, y in flange_low:
        if (x, y) in flange_lb:
            put(img, x, y, yellow[0])
        else:
            put(img, x, y, yellow[4] if x < 23 else (yellow[3] if x < 25 else yellow[2]))

    flange_hi = ellipse_set(23.8, 35.8, 2.7, 1.6, w, h)
    flange_hb = boundary_4(flange_hi)
    for x, y in flange_hi:
        if (x, y) in flange_hb:
            put(img, x, y, yellow[0])
        else:
            put(img, x, y, yellow[4] if x <= 23 else yellow[2])

    # Cubic Bezier path for stout curved brass stem arching up and bowing over book
    p0 = (23.8, 35.2)
    p1 = (28.2, 19.5)
    p2 = (25.5, 2.2)
    p3 = (12.2, 6.2)

    stem_mask = set()
    stem_tangent = {}
    steps = 160
    for i in range(steps + 1):
        t = i / float(steps)
        mt = 1.0 - t
        bx = (
            mt * mt * mt * p0[0]
            + 3 * mt * mt * t * p1[0]
            + 3 * mt * t * t * p2[0]
            + t * t * t * p3[0]
        )
        by = (
            mt * mt * mt * p0[1]
            + 3 * mt * mt * t * p1[1]
            + 3 * mt * t * t * p2[1]
            + t * t * t * p3[1]
        )
        # Bow downward at tip (12.2, 6.2 -> 12.0, 8.8)
        rad = 2.25 - 0.35 * t
        for y in range(max(0, int(by - 4)), min(h, int(by + 5))):
            for x in range(max(0, int(bx - 4)), min(w, int(bx + 5))):
                if (x - bx) ** 2 + (y - by) ** 2 <= rad * rad:
                    stem_mask.add((x, y))
                    stem_tangent[(x, y)] = (x - bx, y - by, rad)

    # Short vertical neck into poppy calyx
    for y in range(6, 10):
        for x in range(10, 15):
            if (x - 12.0) ** 2 <= 3.6:
                stem_mask.add((x, y))
                stem_tangent[(x, y)] = (x - 12.0, 0.0, 2.0)

    stem_border = boundary_4(stem_mask)
    for x, y in stem_mask:
        if (x, y) in stem_border:
            put(img, x, y, yellow[0])
        else:
            nx, ny, rad = stem_tangent.get((x, y), (0.0, 0.0, 2.0))
            # Directional light from top-left (-0.7, -0.7)
            dot = (-0.72 * nx - 0.68 * ny) / max(1.0, rad)
            if dot > 0.48 and y < 16:
                col = yellow[5]
            elif dot > 0.12:
                col = yellow[4]
            elif dot > -0.28:
                col = yellow[3]
            else:
                col = yellow[2] if y < 28 else yellow[1]
            put(img, x, y, col)

    # Decorative brass collar ring midway up stem
    for x in range(23, 29):
        if (x, 23) in stem_mask or x in (23, 28):
            put(img, x, 22, yellow[0])
            put(img, x, 23, yellow[4] if x < 26 else yellow[2])
            put(img, x, 24, yellow[0])
    put(img, 23, 23, yellow[0])
    put(img, 28, 23, yellow[0])

    # 5. Red four-petaled poppy lamp shade bowing over the green book
    # 5a. Warm glowing bulb & inner throat peeking beneath the front petals
    bulb_mask = ellipse_set(12.0, 22.0, 3.2, 2.3, w, h)
    for x, y in bulb_mask:
        d = math.hypot(x - 11.8, y - 21.8)
        if y == 24 or x in (9, 15):
            put(img, x, y, yellow[0])
        elif d < 1.2:
            put(img, x, y, cream[6])
        elif d < 2.1:
            put(img, x, y, yellow[5])
        else:
            put(img, x, y, orange[4])

    # Helper to draw a shaded poppy petal
    def draw_petal(mask, cx_light, cy_light, is_right=False, is_front=False):
        b = boundary_4(mask)
        for x, y in mask:
            if (x, y) in b:
                put(img, x, y, red[0])
            else:
                dl = math.hypot((x - cx_light) / 4.2, (y - cy_light) / 4.2)
                if not is_right and dl < 0.62:
                    col = red[5]
                elif dl < 1.15:
                    col = red[4] if not is_right else red[3]
                elif dl < 1.75:
                    col = red[3] if not is_right else red[2]
                else:
                    col = red[2] if not is_right else red[1]
                # Warm translucent inner glow near the bulb on lower front rim
                if is_front and y >= 20 and 8 <= x <= 16:
                    col = orange[3] if not is_right else red[3]
                put(img, x, y, col)

    # Petal 1: Back-Left flaring poppy petal
    p_bl = rotated_ellipse_set(7.4, 13.4, 4.7, 3.8, -24, w, h)
    draw_petal(p_bl, 5.8, 11.5, is_right=False, is_front=False)

    # Petal 2: Back-Right flaring poppy petal
    p_br = rotated_ellipse_set(16.6, 13.4, 4.7, 3.8, 24, w, h)
    draw_petal(p_br, 14.5, 11.5, is_right=True, is_front=False)

    # Petal 3: Front-Left cupping poppy petal
    p_fl = rotated_ellipse_set(8.7, 17.2, 4.2, 4.9, 12, w, h)
    draw_petal(p_fl, 7.4, 14.8, is_right=False, is_front=True)

    # Petal 4: Front-Right cupping poppy petal
    p_fr = rotated_ellipse_set(15.3, 17.2, 4.2, 4.9, -12, w, h)
    draw_petal(p_fr, 13.8, 14.8, is_right=True, is_front=True)

    # Soften internal petal-to-petal overlap seams from harsh outline to deep crimson crease
    all_petals = p_bl | p_br | p_fl | p_fr
    outer_petal_b = boundary_4(all_petals)
    for x, y in all_petals - outer_petal_b:
        if img.getpixel((x, y)) == red[0]:
            put(img, x, y, maple[2] if x < 13 else red[1])

    # Central cleft highlight & brass sepal calyx crown on top of the 4 petals
    calyx = ellipse_set(12.0, 9.0, 3.3, 2.0, w, h)
    calyx_b = boundary_4(calyx)
    for x, y in calyx:
        if (x, y) in calyx_b:
            put(img, x, y, yellow[0])
        else:
            put(img, x, y, yellow[5] if x <= 11 else (yellow[4] if x <= 12 else yellow[2]))
    # Pointed brass sepal tips hugging the 4 petal dividers
    for sx, sy, sc in [(9, 11, yellow[3]), (12, 11, yellow[4]), (12, 12, yellow[2]), (15, 11, yellow[2])]:
        put(img, sx, sy, sc)

    return img


def draw_scroll_spiral_end(img, x0, y0, width_12=False, top_barrel_join=True):
    cream = PAL["cream"]
    if not width_12:
        rows = [
            "...#####...",
            ".##LLLLM##.",
            "#LLLSSMMMD#",
            "#LLSLLSMMD#",
            "#LSLLCSMMD#",
            "#MMSLLLMSS#",
            "#MMMSSSSD##",
            ".##DDDDD##.",
            "...#####...",
        ]
        # Clean symmetric bottom-right outline on row 6
        rows[6] = "#MMMSSSSDD#"
    else:
        rows = [
            "...######...",
            ".##LLLLLM##.",
            "#LLLSSSMMMD#",
            "#LLSLLLSMMD#",
            "#LSLLCSMMMD#",
            "#MMSLLLLMSS#",
            "#MMMSDDDDDD#",
            ".##DDDDDD##.",
            "...######...",
        ]
        rows[6] = "#MMMSSSSSDD#"

    cmap = {
        "#": cream[0],
        "C": cream[0],
        "S": cream[1],
        "D": cream[3],
        "M": cream[4],
        "L": cream[5],
    }
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch == ".":
                continue
            col = cmap[ch]
            if ch == "L" and dx <= 4 and dy <= 3:
                col = cream[6]
            # Smooth seam where top of front spiral face meets its own receding barrel
            if top_barrel_join and dy == 0 and ch == "#":
                col = cream[1]
            put(img, x0 + dx, y0 + dy, col)


def draw_triangular_end_board(img, x_base_left, is_left):
    wood = PAL["wood"]
    # 3px receding 3/4 bevel planes (dy = -3..-1) above the front triangular face
    for yf in range(14, 29):
        t = (yf - 14) / 14.0
        xl = x_base_left + int(round(4.0 * (1.0 - t)))
        xr = x_base_left + 10 - int(round(4.0 * (1.0 - t)))
        for dy in (3, 2, 1):
            yb = yf - dy
            if yb < 14:
                continue
            for x in range(xl, xr + 1):
                if x <= (xl + xr) // 2:
                    col = wood[6] if (is_left and dy == 2) else wood[5]
                else:
                    col = wood[2] if dy < 3 else wood[1]
                put(img, x, yb, col)

    # Outer 1px dark wood outline on receding slopes
    for yf in range(14, 29):
        t = (yf - 14) / 14.0
        xl = x_base_left + int(round(4.0 * (1.0 - t)))
        xr = x_base_left + 10 - int(round(4.0 * (1.0 - t)))
        yb = yf - 3
        if yb >= 14:
            put(img, xl, yb, wood[0])
            put(img, xr, yb, wood[0])
        if yf >= 26:
            put(img, x_base_left, yf - 2, wood[0])
            put(img, x_base_left + 10, yf - 2, wood[0])

    # Solid triangular front face (y=14..28)
    for yf in range(14, 29):
        t = (yf - 14) / 14.0
        xl = x_base_left + int(round(4.0 * (1.0 - t)))
        xr = x_base_left + 10 - int(round(4.0 * (1.0 - t)))
        for x in range(xl, xr + 1):
            if yf == 28 or x == xl or x == xr:
                # Outer silhouette gets wood[0]; upper slope ridge gets bevel edge
                if yf == 28 or (x == xl and yf >= 26) or (x == xr and yf >= 26):
                    col = wood[0]
                elif x == xl:
                    col = wood[5] if is_left else wood[4]
                else:
                    col = wood[1]
            elif yf == 14:
                col = wood[1]
            else:
                if x - xl <= (xr - xl) * 0.45:
                    col = wood[4] if is_left else wood[3]
                else:
                    col = wood[3] if is_left else wood[2]
                # Subtle vertical timber grain
                if (x + yf) % 5 == 0 and yf < 26:
                    col = wood[5] if col == wood[4] else wood[2]
            put(img, x, yf, col)


def draw_scroll_barrel(img, x0, y0, width, dy_depth, shade_bias=0, ribbon=True):
    cream = PAL["cream"]
    maple = PAL["maple"]
    rx = (width - 1) / 2.0
    cx = x0 + rx
    barrel_pts = set()
    for step in range(1, dy_depth + 1):
        cy = y0 + 4.0 - step
        for y in range(max(13, int(cy - 5)), int(cy + 5)):
            for x in range(x0, x0 + width):
                nx = (x - cx) / (rx + 0.3)
                ny = (y - cy) / 4.2
                if nx * nx + ny * ny <= 1.0:
                    barrel_pts.add((x, y))

    b_outline = boundary_4(barrel_pts)
    for x, y in barrel_pts:
        if (x, y) in b_outline:
            put(img, x, y, cream[0])
        else:
            rel = (x - x0) / float(max(1, width - 1))
            if y <= 14:
                col = cream[2] if shade_bias == 0 else cream[1]
            elif rel < 0.32:
                col = cream[5 - shade_bias]
            elif rel < 0.68:
                col = cream[4 - shade_bias]
            else:
                col = cream[3 - shade_bias]
            # Crimson scroll-tie ribbon band around barrel
            if ribbon and y == y0 - 2:
                col = maple[4] if rel < 0.45 else maple[2]
            put(img, x, y, col)


def make_scroll_pyramid_bench():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    navy = PAL["navy"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]
    cream = PAL["cream"]

    # 1. Soft stepped opaque contact shadow across full bench footprint
    for y in range(25, 31):
        for x in range(1, 47):
            if y in (25, 30) and (x < 4 or x > 43):
                continue
            if y in (26, 29) and (x < 2 or x > 45):
                continue
            put(img, x, y, asphalt[1])
    for y in range(27, 30):
        hline(img, 3, 12, y, ink[0])
        hline(img, 14, 33, y, ink[0])
        hline(img, 35, 44, y, ink[0])

    # Deep interior recess shadow directly under seat behind stacked scroll barrels
    rect(img, 12, 14, 35, 22, ink[0])

    # 2. Two solid triangular end boards (left x=2..12, right x=35..45)
    draw_triangular_end_board(img, 2, is_left=True)
    draw_triangular_end_board(img, 35, is_left=False)

    # 3. Pyramid of three large parchment rolls stacked beneath the seat
    # Bottom-left & bottom-right receding cylindrical barrels
    draw_scroll_barrel(img, 13, 20, 11, dy_depth=6, shade_bias=0, ribbon=True)
    draw_scroll_barrel(img, 24, 20, 11, dy_depth=6, shade_bias=1, ribbon=True)

    # Bottom-left & bottom-right exposed coiled spiral ends
    draw_scroll_spiral_end(img, 13, 20, width_12=False, top_barrel_join=True)
    draw_scroll_spiral_end(img, 24, 20, width_12=False, top_barrel_join=True)

    # Contact shadow in saddle where top roll rests on the two bottom rolls
    for x in range(18, 30):
        for y in (22, 23, 24):
            if img.getpixel((x, y))[3] == 255:
                put(img, x, y, cream[1])

    # Top-center parchment roll barrel & exposed coiled spiral end
    draw_scroll_barrel(img, 18, 15, 12, dy_depth=3, shade_bias=0, ribbon=False)
    draw_scroll_spiral_end(img, 18, 15, width_12=True, top_barrel_join=True)

    # 4. Long indigo seat spanning both solid triangular end boards (y=4..13)
    # Top plane: y=4..11 (8px tall out of 25px bench = 32% top plane visibility)
    hline(img, 4, 43, 4, navy[0])
    for y in range(5, 11):
        xl = 3 if y == 5 else 2
        xr = 44 if y == 5 else 45
        put(img, xl, y, navy[0])
        put(img, xr, y, navy[0])
        for x in range(xl + 1, xr):
            if y == 5 and x < 34:
                col = navy[5]
            elif x == 3 and y <= 9:
                col = navy[5]
            elif x + (y - 5) * 3 < 28:
                col = navy[4]
            else:
                col = navy[3]
            put(img, x, y, col)

    # Tailored inset trim & 3 tufted button dimples on the indigo seat top plane
    hline(img, 6, 38, 6, navy[3])
    hline(img, 6, 38, 9, navy[4])
    for bx in (12, 23, 35):
        put(img, bx, 7, navy[2])
        put(img, bx + 1, 7, navy[1])
        put(img, bx, 8, navy[5])
        put(img, bx + 1, 8, navy[4])

    # Front bevel highlight ridge (y=11) & front vertical thickness (y=12..13)
    put(img, 2, 11, navy[0])
    put(img, 45, 11, navy[0])
    hline(img, 3, 27, 11, navy[5])
    hline(img, 28, 44, 11, navy[3])

    put(img, 2, 12, navy[0])
    put(img, 45, 12, navy[0])
    hline(img, 3, 29, 12, navy[2])
    hline(img, 30, 44, 12, navy[1])

    hline(img, 3, 44, 13, navy[0])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                )


def main():
    random.seed(16034)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-bookbinder-apron-stool", (32, 32), make_bookbinder_apron_stool()),
        ("fa-library-poppy-book-lamp", (32, 48), make_poppy_book_lamp()),
        ("fa-library-scroll-pyramid-bench", (48, 32), make_scroll_pyramid_bench()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()