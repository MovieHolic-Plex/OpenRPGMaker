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
VALID_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_3d_book(
    img,
    hx,
    hy,
    angle_deg,
    length,
    half_w,
    depth_z,
    cover_ramp,
    light_shift=0,
    max_y=999,
    gold_trim=False,
):
    """Renders an upright angled 3/4 top-down book with front/back boards and cream page block."""
    w, h = img.size
    rad = math.radians(angle_deg)
    sa, ca = math.sin(rad), math.cos(rad)

    layer = {}
    for z in range(depth_z, -1, -1):
        is_cover = (z == 0) or (z == depth_z)
        w_lim = half_w if is_cover else max(1.1, half_w - 0.35)
        l_lim = length if is_cover else (length - 0.3)

        for y in range(min(h, max_y + 1)):
            for x in range(w):
                fx = (x + 0.5) - hx
                fy = (y + 0.5 + z) - hy
                t = fx * sa - fy * ca
                s = fx * ca + fy * sa
                if 0.0 <= t <= l_lim and abs(s) <= w_lim:
                    if is_cover:
                        if z == depth_z:
                            idx = min(len(cover_ramp) - 2, max(2, 4 + light_shift))
                            layer[(x, y)] = cover_ramp[idx]
                        else:
                            # Front cover shading
                            top_band = t >= (l_lim - 1.05)
                            if top_band:
                                idx = min(len(cover_ramp) - 1, max(3, 5 + light_shift))
                            else:
                                side_bias = -1 if s > 0.7 else (1 if s < -0.7 else 0)
                                idx = 3 + light_shift + side_bias
                                idx = min(len(cover_ramp) - 2, max(1, idx))
                                # Subtle inset panel shading
                                if 2.0 < t < l_lim - 2.2 and abs(s) < half_w - 1.1:
                                    if gold_trim and (
                                        abs(t - (l_lim - 2.6)) < 0.55
                                        or abs(abs(s) - (half_w - 1.35)) < 0.45
                                    ):
                                        layer[(x, y)] = PAL["yellow"][max(1, min(4, 3 + light_shift))]
                                        continue
                                    idx = max(1, idx - 1)
                            layer[(x, y)] = cover_ramp[idx]
                    else:
                        # Cream page block across 3/4 top plane & side thickness
                        p_idx = 6 if (s < 0 and z <= 2) else (5 if s <= 0.8 else 4)
                        p_idx = max(2, min(6, p_idx + (1 if light_shift > 0 else (0 if light_shift == 0 else -1))))
                        layer[(x, y)] = PAL["cream"][p_idx]

    # Add 4-connected material-specific outline around the book silhouette
    outlined = dict(layer)
    for (x, y) in list(layer.keys()):
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny <= min(h - 1, max_y) and (nx, ny) not in layer:
                outlined[(nx, ny)] = cover_ramp[0]

    for (x, y), col in outlined.items():
        px(img, x, y, col)


def make_book_fan_clock():
    """fa-library-book-fan-clock: 32x32 px."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    brass = PAL["yellow"]
    cream = PAL["cream"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow under the solid foot
    hline(img, 5, 26, 29, PAL["asphalt"][0])
    px(img, 4, 29, PAL["pavement"][0])
    px(img, 27, 29, PAL["pavement"][0])
    hline(img, 7, 24, 30, PAL["pavement"][0])

    # 2. Five upright walnut book covers arranged like a fan (outer -> mid -> center)
    hinge_x, hinge_y = 15.5, 20.2
    specs = [
        (-58.0, 12.6, 2.25, 4, 1),   # Far-left book (lit)
        (58.0, 12.6, 2.25, 4, -1),   # Far-right book (shaded)
        (-29.0, 13.4, 2.30, 4, 1),   # Mid-left book
        (29.0, 13.4, 2.30, 4, -1),   # Mid-right book
        (0.0, 13.6, 2.40, 4, 0),     # Center upright book
    ]
    for ang, length, hw, dz, lshift in specs:
        draw_3d_book(
            img,
            hinge_x,
            hinge_y,
            ang,
            length,
            hw,
            dz,
            wood,
            light_shift=lshift,
            max_y=24,
            gold_trim=True,
        )

    # 3. Solid walnut foot in 3/4 top-down perspective (top plinth plane + front molded face)
    # Top plane of solid foot (y=21..24)
    hline(img, 7, 24, 21, wood[0])
    for y in (22, 23):
        px(img, 6, y, wood[0])
        hline(img, 7, 13, y, wood[5])
        hline(img, 14, 19, y, wood[4])
        hline(img, 20, 24, y, wood[3])
        px(img, 25, y, wood[0])

    # Front upper bevel of plinth top (y=24)
    px(img, 5, 24, wood[0])
    hline(img, 6, 14, 24, wood[6])
    hline(img, 15, 20, 24, wood[5])
    hline(img, 21, 25, 24, wood[4])
    px(img, 26, 24, wood[0])

    # Front vertical apron of solid foot (y=25..28)
    px(img, 5, 25, wood[0])
    hline(img, 6, 12, 25, wood[3])
    hline(img, 13, 19, 25, wood[2])
    hline(img, 20, 25, 25, wood[1])
    px(img, 26, 25, wood[0])

    px(img, 5, 26, wood[0])
    hline(img, 6, 12, 26, wood[4])
    hline(img, 13, 18, 26, brass[3])  # Small brass trim accent on foot
    px(img, 13, 26, brass[4])
    hline(img, 19, 25, 26, wood[2])
    px(img, 26, 26, wood[0])

    # Wider bottom molding step (y=27..28)
    px(img, 4, 27, wood[0])
    hline(img, 5, 12, 27, wood[3])
    hline(img, 13, 19, 27, wood[2])
    hline(img, 20, 26, 27, dwood[2])
    px(img, 27, 27, wood[0])
    hline(img, 5, 26, 28, wood[0])

    # 4. Brass clock dial at the hinge of the five books (3/4 barrel depth + front bezel + plain face + 2 dark hands)
    cx, cy = 15.5, 18.5

    # Small brass top ring / crown finial at top of clock casing
    hline(img, 15, 16, 10, brass[0])
    px(img, 14, 11, brass[0])
    px(img, 15, 11, brass[5])
    px(img, 16, 11, brass[3])
    px(img, 17, 11, brass[0])

    # 3/4 top-down brass cylinder depth behind front bezel (shifted 2px up)
    for y in range(11, 23):
        for x in range(9, 23):
            dx = (x + 0.5) - cx
            dy = (y + 0.5) - (cy - 1.8)
            d = math.hypot(dx, dy)
            if d <= 5.6:
                if d > 4.65:
                    px(img, x, y, brass[0])
                else:
                    b_idx = 5 if dx < -1.5 else (4 if dx < 1.2 else (3 if dx < 3.0 else 2))
                    px(img, x, y, brass[b_idx])

    # Brass bracket feet anchoring dial onto the solid walnut foot
    for bx, bcol in ((11, brass[4]), (12, brass[3]), (19, brass[2]), (20, brass[1])):
        px(img, bx, 23, bcol)
        px(img, bx, 24, brass[0])
    px(img, 10, 23, brass[0])
    px(img, 21, 23, brass[0])

    # Front brass bezel & plain cream clock face
    for y in range(12, 25):
        for x in range(9, 23):
            dx = (x + 0.5) - cx
            dy = (y + 0.5) - cy
            d = math.hypot(dx, dy)
            if d <= 5.65:
                if d > 4.65:
                    px(img, x, y, brass[0])
                elif d > 3.55:
                    lit = dx + dy
                    if lit < -2.2:
                        px(img, x, y, brass[5])
                    elif lit < 0.8:
                        px(img, x, y, brass[4])
                    elif lit < 3.2:
                        px(img, x, y, brass[3])
                    else:
                        px(img, x, y, brass[2] if dx < 2.2 else brass[1])
                else:
                    # Plain dial face with subtle upper-left recessed rim shade
                    if dx + dy < -2.6:
                        px(img, x, y, cream[4])
                    elif dx + dy > 3.2:
                        px(img, x, y, cream[5])
                    else:
                        px(img, x, y, cream[6])

    # Two dark hands across the plain face (10:10 / 10:08 configuration)
    px(img, 15, 19, ink[0])  # Center arbor pin
    # Short hour hand (pointing ~10 o'clock)
    px(img, 14, 18, ink[0])
    px(img, 13, 18, ink[0])
    # Longer minute hand (pointing ~2 o'clock)
    px(img, 16, 18, ink[0])
    px(img, 17, 17, ink[0])
    px(img, 18, 16, ink[0])

    return img


def make_scroll_saddle_rack():
    """fa-library-scroll-saddle-rack: 48x32 px."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    cream = PAL["cream"]
    straw = PAL["straw"]

    def dip(x):
        u = (x - 23.5) / 15.0
        u = max(-1.0, min(1.0, u))
        return int(round(2.1 * (1.0 - u * u)))

    # 1. Ground contact shadows under all 4 legs and center rack span
    hline(img, 7, 12, 26, PAL["pavement"][0])
    hline(img, 35, 40, 26, PAL["pavement"][0])
    hline(img, 11, 36, 28, PAL["pavement"][0])
    hline(img, 14, 33, 29, PAL["pavement"][0])

    hline(img, 2, 6, 29, PAL["asphalt"][0])
    hline(img, 2, 6, 30, PAL["pavement"][0])
    px(img, 1, 29, PAL["pavement"][0])

    hline(img, 41, 45, 29, PAL["asphalt"][0])
    hline(img, 41, 45, 30, PAL["pavement"][0])
    px(img, 46, 29, PAL["pavement"][0])

    # 2. Rear structural legs and rear lower stretcher of the 4-legged saddle stand
    # Back-left leg (x=8..10, y=5..25)
    for y in range(5, 26):
        px(img, 8, y, wood[0])
        px(img, 9, y, wood[3] if y < 14 else wood[2])
        px(img, 10, y, wood[0])
    hline(img, 8, 10, 25, wood[0])

    # Back-right leg (x=37..39, y=5..25)
    for y in range(5, 26):
        px(img, 37, y, wood[0])
        px(img, 38, y, wood[2] if y < 14 else wood[1])
        px(img, 39, y, wood[0])
    hline(img, 37, 39, 25, wood[0])

    # Rear saddle top rail endpoints visible beside the map
    for x in (6, 7, 8, 39, 40, 41):
        yd = 4 + dip(x)
        px(img, x, yd - 1, wood[0])
        px(img, x, yd, wood[4] if x < 24 else wood[3])
        px(img, x, yd + 1, wood[2])

    # 3. Second (lower/rear) hanging map edge & dark wooden roller #2 curling toward viewer (y=22..27)
    # Shaded rear parchment dropping below front roller
    for y in (22, 23):
        px(img, 10, y, cream[0])
        hline(img, 11, 24, y, cream[1] if y == 22 else cream[2])
        hline(img, 25, 36, y, cream[1])
        px(img, 37, y, cream[0])

    # Turned dark wooden roller #2 finials sticking out at x=7..9 and x=38..40
    for fx0, fx1, lit in ((7, 9, True), (38, 40, False)):
        hline(img, fx0, fx1, 23, dwood[0])
        hline(img, fx0, fx1, 26, dwood[0])
        vline(img, fx0 if lit else fx1, 23, 26, dwood[0])
        for fx in range(fx0, fx1 + 1):
            if (lit and fx == fx0) or (not lit and fx == fx1):
                continue
            px(img, fx, 24, dwood[4] if lit else dwood[3])
            px(img, fx, 25, dwood[2] if lit else dwood[1])

    # Dark wooden roller #2 cylinder cradled inside upturned forward curl (y=24..25)
    px(img, 10, 24, dwood[0])
    hline(img, 11, 20, 24, dwood[4])
    hline(img, 21, 30, 24, dwood[3])
    hline(img, 31, 36, 24, dwood[2])
    px(img, 37, 24, dwood[0])

    px(img, 10, 25, dwood[0])
    hline(img, 11, 24, 25, dwood[2])
    hline(img, 25, 36, 25, dwood[1])
    px(img, 37, 25, dwood[0])

    # Forward-curling lower cream lip #2 wrapping under & up in front of roller #2 (y=26..27)
    px(img, 10, 26, cream[0])
    hline(img, 11, 22, 26, cream[5])
    hline(img, 23, 31, 26, cream[4])
    hline(img, 32, 36, 26, cream[3])
    px(img, 37, 26, cream[0])
    hline(img, 10, 37, 27, cream[0])

    # 4. Wide cream map draped across the saddle-shaped stand (top 3/4 plane + front hanging sheet)
    for x in range(9, 39):
        d = dip(x)
        y_top = 4 + d
        y_fold = 13 + d

        if x in (9, 38):
            vline(img, x, y_top, 18, cream[0])
            continue

        # Rear outline of draped map
        px(img, x, y_top - 1, cream[0])

        # Broad 3/4 top plane of map (y_top .. y_fold, 10px deep!)
        for y in range(y_top, y_fold + 1):
            rel = y - y_top
            if rel >= (y_fold - y_top - 1):
                # Bright top-lit front fold crest
                col = cream[6] if x < 31 else cream[5]
            elif rel <= 1:
                col = cream[5] if x < 26 else cream[4]
            else:
                # Subtle saddle trough shading
                if x < 15:
                    col = cream[6] if rel > 4 else cream[5]
                elif x < 31:
                    col = cream[4] if rel < 6 else cream[5]
                else:
                    col = cream[5] if x < 35 else cream[4]
            px(img, x, y, col)

        # Front vertical hanging face of map (y_fold + 1 .. 18)
        for y in range(y_fold + 1, 19):
            if y == 18:
                col = cream[2] if x >= 22 else cream[3]
            elif x < 18:
                col = cream[4]
            elif x < 31:
                col = cream[3]
            else:
                col = cream[2]
            px(img, x, y, col)

    # Cartography details on the wide cream map (continents, coastlines, routes & compass rose)
    land_top = [
        (13, 8, 18, 10),
        (14, 11, 20, 13),
        (16, 14, 19, 16),
        (27, 8, 32, 10),
        (28, 11, 34, 13),
        (29, 14, 31, 15),
    ]
    for lx0, ly0, lx1, ly1 in land_top:
        for ly in range(ly0, ly1 + 1):
            for lx in range(lx0, lx1 + 1):
                y_fold = 13 + dip(lx)
                px(img, lx, ly, straw[4] if ly <= y_fold else straw[3])

    # Coastline accents, sea rhumb dots, red route & compass rose
    for cx_p, cy_p in ((12, 9), (19, 10), (21, 12), (15, 14), (26, 9), (33, 10), (27, 13), (32, 15)):
        px(img, cx_p, cy_p, cream[1])
    for sx_p, sy_p in ((22, 9), (24, 11), (23, 14), (25, 16), (12, 15)):
        px(img, sx_p, sy_p, PAL["glass"][5])
    # Compass rose on upper-right map plane & red route markers
    px(img, 34, 7, PAL["red"][3])
    px(img, 34, 8, cream[1])
    px(img, 33, 8, cream[1])
    px(img, 35, 8, cream[1])
    px(img, 34, 9, cream[1])
    for rx_p, ry_p in ((16, 10), (18, 12), (20, 12), (29, 11)):
        px(img, rx_p, ry_p, PAL["red"][3])

    # 5. First (front) lower map edge & dark wooden roller #1 curling toward viewer (y=18..22)
    # Turned dark wooden roller #1 finials sticking out at x=6..8 and x=39..41
    for fx0, fx1, lit in ((6, 8, True), (39, 41, False)):
        hline(img, fx0, fx1, 18, dwood[0])
        hline(img, fx0, fx1, 21, dwood[0])
        vline(img, fx0 if lit else fx1, 18, 21, dwood[0])
        for fx in range(fx0, fx1 + 1):
            if (lit and fx == fx0) or (not lit and fx == fx1):
                continue
            px(img, fx, 19, dwood[5] if lit else dwood[4])
            px(img, fx, 20, dwood[3] if lit else dwood[2])

    # Dark wooden roller #1 cylinder nestled inside the front curl (y=19..20)
    px(img, 9, 19, dwood[0])
    hline(img, 10, 19, 19, dwood[5])
    hline(img, 20, 30, 19, dwood[4])
    hline(img, 31, 37, 19, dwood[3])
    px(img, 38, 19, dwood[0])

    px(img, 9, 20, dwood[0])
    hline(img, 10, 22, 20, dwood[2])
    hline(img, 23, 37, 20, dwood[1])
    px(img, 38, 20, dwood[0])

    # Forward-curling cream paper lip #1 wrapping under & up in front of roller #1 (y=21..22)
    px(img, 9, 21, cream[0])
    hline(img, 10, 22, 21, cream[6])
    hline(img, 23, 31, 21, cream[5])
    hline(img, 32, 37, 21, cream[4])
    px(img, 38, 21, cream[0])
    hline(img, 9, 38, 22, cream[0])

    # 6. Foreground saddle side-crests (yokes), side stretchers, and front splayed legs
    # Left 3/4 side stretcher bar connecting front-left leg to back-left leg
    for i, sx in enumerate(range(4, 9)):
        sy = 21 - (i // 2)
        px(img, sx, sy - 1, wood[0])
        px(img, sx, sy, wood[4])
        px(img, sx, sy + 1, wood[0])

    # Right 3/4 side stretcher bar connecting front-right leg to back-right leg
    for i, sx in enumerate(range(43, 38, -1)):
        sy = 21 - (i // 2)
        px(img, sx, sy - 1, wood[0])
        px(img, sx, sy, wood[3])
        px(img, sx, sy + 1, wood[0])

    # Curved left saddle crest / yoke (x=4..9, y=3..8)
    for i, sx in enumerate(range(4, 10)):
        sy = 5 - (i // 3)
        px(img, sx, sy - 1, wood[0])
        px(img, sx, sy, wood[6] if i < 4 else wood[5])
        px(img, sx, sy + 1, wood[4])
        px(img, sx, sy + 2, wood[0])

    # Curved right saddle crest / yoke (x=38..43, y=3..8)
    for i, sx in enumerate(range(43, 37, -1)):
        sy = 5 - (i // 3)
        px(img, sx, sy - 1, wood[0])
        px(img, sx, sy, wood[5] if i > 2 else wood[4])
        px(img, sx, sy + 1, wood[3])
        px(img, sx, sy + 2, wood[0])

    # Front-left splayed wooden leg (slants from x=4..6 at y=6 to x=2..5 at y=28)
    for y in range(6, 29):
        shift = (y - 6) // 9
        lx = 4 - shift
        px(img, lx, y, wood[0])
        px(img, lx + 1, y, wood[5] if y < 18 else wood[4])
        px(img, lx + 2, y, wood[4] if y < 18 else wood[3])
        px(img, lx + 3, y, wood[0])
    hline(img, 2, 5, 28, wood[0])

    # Front-right splayed wooden leg (slants from x=41..43 at y=6 to x=42..45 at y=28)
    for y in range(6, 29):
        shift = (y - 6) // 9
        rx = 40 + shift
        px(img, rx, y, wood[0])
        px(img, rx + 1, y, wood[4] if y < 18 else wood[3])
        px(img, rx + 2, y, wood[3] if y < 18 else wood[2])
        px(img, rx + 3, y, wood[0])
    hline(img, 42, 45, 28, wood[0])

    return img


def make_boot_shaped_book_bin():
    """fa-library-boot-shaped-book-bin: 32x32 px."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    chestnut = PAL["floorwood"]
    dwood = PAL["darkwood"]
    cream = PAL["cream"]
    brass = PAL["yellow"]

    # 1. Ground contact shadow under the long flat sole
    hline(img, 4, 28, 29, PAL["asphalt"][0])
    px(img, 3, 29, PAL["pavement"][0])
    px(img, 29, 29, PAL["pavement"][0])
    hline(img, 6, 26, 30, PAL["pavement"][0])

    # 2. Rear cuff rim and deep interior cavity of the open chestnut wooden boot cuff
    hline(img, 5, 18, 9, chestnut[0])
    hline(img, 5, 18, 10, chestnut[4])
    rect(img, 5, 11, 17, 14, dwood[0])
    hline(img, 6, 16, 11, dwood[1])

    # 3. Three broad picture books fanning from the open cuff above its squared toe
    # Left broad picture book (cobalt blue cover)
    draw_3d_book(
        img,
        hx=8.6,
        hy=15.0,
        angle_deg=-22.0,
        length=9.6,
        half_w=2.9,
        depth_z=3,
        cover_ramp=PAL["blue"],
        light_shift=1,
        max_y=14,
    )
    # Crescent moon & star picture motif on blue cover
    px(img, 5, 8, brass[5])
    px(img, 4, 9, brass[5])
    px(img, 5, 10, brass[4])
    px(img, 7, 8, cream[6])

    # Center tall broad picture book (crimson red cover)
    draw_3d_book(
        img,
        hx=12.5,
        hy=15.0,
        angle_deg=1.0,
        length=10.8,
        half_w=3.1,
        depth_z=3,
        cover_ramp=PAL["red"],
        light_shift=0,
        max_y=14,
    )
    # Framed sun illustration on broad red cover
    rect(img, 11, 7, 14, 10, cream[5])
    px(img, 12, 8, brass[5])
    px(img, 13, 8, brass[4])
    px(img, 12, 9, PAL["orange"][4])
    px(img, 13, 9, brass[4])

    # Right broad picture book fanning out above the squared toe (emerald green cover)
    draw_3d_book(
        img,
        hx=15.4,
        hy=15.5,
        angle_deg=30.0,
        length=10.4,
        half_w=3.0,
        depth_z=3,
        cover_ramp=PAL["green"],
        light_shift=0,
        max_y=14,
    )
    # Storybook tree/blossom picture motif on broad green cover
    px(img, 19, 9, cream[6])
    px(img, 20, 9, cream[5])
    px(img, 18, 10, cream[6])
    px(img, 19, 10, PAL["orange"][4])
    px(img, 20, 10, cream[5])
    px(img, 18, 11, brass[3])

    # 4. Chestnut wooden boot body in strict 3/4 top-down perspective
    # Left & right open cuff side walls (y=10..14)
    for y in range(10, 15):
        px(img, 3, y, chestnut[0])
        px(img, 4, y, chestnut[5])
        px(img, 18, y, chestnut[4] if y < 13 else chestnut[3])
        px(img, 19, y, chestnut[0])

    # Front rim of the open cuff overlapping book bases (y=14..15)
    px(img, 3, 14, chestnut[0])
    hline(img, 4, 12, 14, chestnut[5])
    hline(img, 13, 18, 14, chestnut[4])
    px(img, 19, 14, chestnut[0])

    px(img, 3, 15, chestnut[0])
    hline(img, 4, 11, 15, chestnut[4])
    hline(img, 12, 17, 15, chestnut[3])
    px(img, 18, 15, chestnut[4])
    px(img, 19, 15, chestnut[0])
    # Tiny brass corner tacks on cuff collar
    px(img, 6, 15, brass[4])
    px(img, 16, 15, brass[3])

    # Cuff collar groove (y=16) & transition into instep top plane
    px(img, 4, 16, chestnut[0])
    hline(img, 5, 11, 16, chestnut[2])
    hline(img, 12, 16, 16, chestnut[1])
    hline(img, 17, 20, 16, chestnut[5])
    hline(img, 21, 22, 16, chestnut[0])

    # Broad 3/4 top plane of boot vamp/instep & squared toe box (y=17..21) + shaft left face
    # Row y=17
    px(img, 4, 17, chestnut[0])
    hline(img, 5, 7, 17, chestnut[5])
    hline(img, 8, 13, 17, chestnut[3])
    hline(img, 14, 16, 17, chestnut[2])
    hline(img, 17, 22, 17, chestnut[5])
    hline(img, 23, 27, 17, chestnut[0])

    # Rows y=18..20: Shaft front + broad flat-topped squared toe deck
    for y in range(18, 21):
        px(img, 4, y, chestnut[0])
        hline(img, 5, 6, y, chestnut[4])
        hline(img, 7, 12, y, chestnut[3])
        px(img, 10, y, chestnut[2])  # Vertical wood-stave joinery seam
        hline(img, 13, 16, y, chestnut[2])
        # Broad top deck of instep & squared toe (x=17..27)
        hline(img, 17, 22, y, chestnut[5])
        hline(img, 23, 27, y, chestnut[4])
        if y == 19:
            hline(img, 19, 26, 19, chestnut[3])  # Lengthwise wood grain plank line on toe top
        px(img, 28, y, chestnut[0])  # Crisp straight squared-toe right outline

    # Row y=21: Front-top highlight bevel of the squared toe box
    px(img, 4, 21, chestnut[0])
    hline(img, 5, 6, 21, chestnut[4])
    hline(img, 7, 12, 21, chestnut[3])
    px(img, 10, 21, chestnut[2])
    hline(img, 13, 16, 21, chestnut[2])
    hline(img, 17, 24, 21, chestnut[5])  # Crisp top-front edge highlight of toe box
    px(img, 25, 21, chestnut[4])         # Squared corner ridge
    hline(img, 26, 27, 21, chestnut[2])  # Upper lip of right-facing squared toe end
    px(img, 28, 21, chestnut[0])

    # Rows y=22..25: Lower boot shaft + front vertical side of toe + shaded squared toe end face
    for y in range(22, 26):
        px(img, 4, y, chestnut[0])
        hline(img, 5, 6, y, chestnut[4] if y < 25 else chestnut[3])
        hline(img, 7, 14, y, chestnut[3] if y < 25 else chestnut[2])
        px(img, 10, y, chestnut[2] if y < 25 else chestnut[1])
        hline(img, 15, 21, y, chestnut[3] if y < 24 else chestnut[2])
        px(img, 18, y, chestnut[2] if y < 25 else chestnut[1])  # Vamp wood stave seam
        hline(img, 22, 24, y, chestnut[2])
        px(img, 25, y, chestnut[3])          # Crisp vertical corner of squared toe
        hline(img, 26, 27, y, chestnut[1])   # Shaded right-facing squared toe end plane
        px(img, 28, y, chestnut[0])

    # Subtle brass rivets along wooden boot joinery
    px(img, 6, 24, brass[4])
    px(img, 24, 23, brass[3])

    # 5. Long flat dark-wood sole sitting flat across the bottom (y=26..28)
    # Welt lip (y=26)
    px(img, 3, 26, dwood[0])
    hline(img, 4, 15, 26, dwood[4])
    hline(img, 16, 25, 26, dwood[3])
    hline(img, 26, 28, 26, dwood[2])
    px(img, 29, 26, dwood[0])

    # Thick sole body (y=27)
    px(img, 3, 27, dwood[0])
    hline(img, 4, 15, 27, dwood[2])
    hline(img, 16, 27, 27, dwood[1])
    px(img, 28, 27, dwood[0])  # Squared-toe 3/4 corner step

    # Continuous flat bottom sole edge resting evenly on y=28
    hline(img, 4, 27, 28, dwood[0])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-book-fan-clock", (32, 32), make_book_fan_clock()),
        ("fa-library-scroll-saddle-rack", (48, 32), make_scroll_saddle_rack()),
        ("fa-library-boot-shaped-book-bin", (32, 32), make_boot_shaped_book_bin()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()