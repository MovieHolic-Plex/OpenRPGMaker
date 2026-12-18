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


PAL = {name: [hex_to_rgba(c) for c in ramp] for name, ramp in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put(img, x, y, color)


def draw_peg_hamper():
    """32x32: Three thick wooden pegs with square heads at different heights
    above a tapered willow hamper with a broad leather carrying loop down its front."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    straw = PAL["straw"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    wood = PAL["wood"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the tapered hamper base
    for y in range(27, 31):
        for x in range(5, 27):
            d = ((x - 15.5) / 10.5) ** 2 + ((y - 28.8) / 1.8) ** 2
            if d <= 0.55:
                put(img, x, y, ink[0])
            elif d <= 1.0:
                put(img, x, y, asphalt[1])

    # 2. Back half of braided willow rim & deep dark hamper opening
    for y in range(9, 16):
        for x in range(2, 30):
            d_out = ((x - 15.5) / 13.5) ** 2 + ((y - 12.4) / 3.6) ** 2
            d_in = ((x - 15.5) / 11.2) ** 2 + ((y - 12.7) / 2.2) ** 2
            if d_in <= 1.0:
                if x < 12 and y <= 11:
                    put(img, x, y, darkwood[1])
                else:
                    put(img, x, y, darkwood[0])
            elif d_out <= 1.0 and y <= 13:
                if d_out > 0.76 or y == 9 or x in (2, 29):
                    put(img, x, y, straw[0])
                else:
                    sh = 4 if x < 15 else (3 if x < 22 else 2)
                    if (x + y) % 3 == 0:
                        sh = max(1, sh - 1)
                    put(img, x, y, straw[sh])

    # 3. Three thick wooden pegs with square heads at different heights
    def draw_square_peg(x0, y0, y_end=15):
        # 7px-wide square head (x0 .. x0+6)
        hline(img, x0, x0 + 6, y0, cedar[0])
        # Visible 3/4 square top plane (2 rows)
        put(img, x0, y0 + 1, cedar[0])
        put(img, x0 + 1, y0 + 1, cedar[6])
        put(img, x0 + 2, y0 + 1, cedar[6])
        put(img, x0 + 3, y0 + 1, cedar[5])
        put(img, x0 + 4, y0 + 1, cedar[5])
        put(img, x0 + 5, y0 + 1, cedar[4])
        put(img, x0 + 6, y0 + 1, cedar[0])

        put(img, x0, y0 + 2, cedar[0])
        put(img, x0 + 1, y0 + 2, cedar[6])
        put(img, x0 + 2, y0 + 2, cedar[6])
        put(img, x0 + 3, y0 + 2, cedar[5])
        put(img, x0 + 4, y0 + 2, cedar[5])
        put(img, x0 + 5, y0 + 2, cedar[4])
        put(img, x0 + 6, y0 + 2, cedar[0])

        # Front & right shaded faces of thick square head (3 rows)
        head_rows = [
            (cedar[4], cedar[4], cedar[3], cedar[2], cedar[1]),
            (cedar[4], cedar[3], cedar[4], cedar[2], cedar[1]),
            (cedar[3], cedar[3], cedar[2], cedar[2], cedar[1]),
        ]
        for dy, cols in enumerate(head_rows, start=3):
            put(img, x0, y0 + dy, cedar[0])
            for dx, col in enumerate(cols, start=1):
                put(img, x0 + dx, y0 + dy, col)
            put(img, x0 + 6, y0 + dy, cedar[0])

        # Underside shoulder overhang of square head
        put(img, x0, y0 + 6, cedar[0])
        put(img, x0 + 1, y0 + 6, cedar[0])
        put(img, x0 + 2, y0 + 6, cedar[2])
        put(img, x0 + 3, y0 + 6, cedar[1])
        put(img, x0 + 4, y0 + 6, cedar[1])
        put(img, x0 + 5, y0 + 6, cedar[0])
        put(img, x0 + 6, y0 + 6, cedar[0])

        # Thick 5px wooden shaft descending into hamper interior
        for y in range(y0 + 7, y_end + 1):
            in_shadow = y >= 13
            put(img, x0 + 1, y, cedar[0])
            put(img, x0 + 2, y, cedar[3] if in_shadow else cedar[4])
            put(img, x0 + 3, y, cedar[2] if in_shadow else cedar[3])
            put(img, x0 + 4, y, cedar[1])
            put(img, x0 + 5, y, cedar[0])

    # Left (mid-height), center (tallest), right (lowest) pegs
    draw_square_peg(4, 4)
    draw_square_peg(12, 1)
    draw_square_peg(20, 6)

    # 4. Tapered woven willow hamper front wall
    for x in range(3, 29):
        dx_rim = (x - 15.5) / 13.5
        rim_cy = 12.3 + 3.2 * math.sqrt(max(0.0, 1.0 - dx_rim * dx_rim))
        y_start = int(round(rim_cy))
        dx_bot = (x - 15.5) / 9.4
        if abs(dx_bot) <= 1.0:
            y_bot = int(round(26.8 + 1.7 * math.sqrt(max(0.0, 1.0 - dx_bot * dx_bot))))
        else:
            y_bot = 26

        for y in range(max(13, y_start), 29):
            t = (y - 13.0) / 15.0
            hw = 12.5 - 3.6 * t
            if abs(x - 15.5) > hw or y > y_bot:
                continue
            is_edge = (abs(x - 15.5) > hw - 1.05) or (y == y_bot)
            if is_edge:
                put(img, x, y, straw[0])
                continue

            u = (x - (15.5 - hw)) / (2.0 * hw)
            if u < 0.12:
                sh = 3
            elif u < 0.44:
                sh = 4
            elif u < 0.70:
                sh = 3
            elif u < 0.86:
                sh = 2
            else:
                sh = 1

            # Basketry horizontal rods & vertical willow stakes weave pattern
            band = (y - 15) // 2
            phase = (x + band * 2) % 4
            if phase == 0:
                sh = max(1, sh - 1)
            elif phase == 1 and (0.15 <= u <= 0.44) and (y % 2 == 0):
                sh = min(5, sh + 1)

            if y <= y_start + 1:
                sh = min(sh, 1)
            elif y == y_bot - 1:
                sh = max(1, sh - 1)

            put(img, x, y, straw[sh])

    # 5. Front braided willow rim passing in front of peg shafts
    for x in range(2, 30):
        dx = (x - 15.5) / 13.5
        if abs(dx) > 1.0:
            continue
        rcy = 12.3 + 3.2 * math.sqrt(max(0.0, 1.0 - dx * dx))
        if rcy < 12.6 and abs(dx) < 0.90:
            continue
        ry_top = int(round(rcy - 1.4))
        ry_bot = int(round(rcy + 1.4))
        for y in range(ry_top, ry_bot + 1):
            if y == ry_top or y == ry_bot or x in (2, 29):
                put(img, x, y, straw[0])
            else:
                if x < 5:
                    sh = 3
                elif x < 15:
                    sh = 4
                elif x < 22:
                    sh = 3
                elif x < 27:
                    sh = 2
                else:
                    sh = 1
                if (x + y) % 3 == 0:
                    sh = max(1, sh - 1)
                elif y == ry_top + 1 and 5 <= x <= 14:
                    sh = min(5, sh + 1)
                put(img, x, y, straw[sh])

    # 6. Cast shadow on wicker behind & beneath the broad leather carrying loop
    for y in range(17, 23):
        put(img, 14, y, straw[1])
    hline(img, 14, 17, 17, straw[1])
    hline(img, 12, 20, 27, straw[1])
    for y in range(17, 26):
        put(img, 22, y, straw[1])

    # 7. Broad leather carrying loop down the front with brass rivets
    # Left & right leather strap legs from rim tabs (x=10..13 and x=18..21)
    draw.rectangle([10, 15, 13, 23], outline=wood[0], fill=wood[4])
    draw.rectangle([18, 15, 21, 23], outline=wood[0], fill=wood[3])
    for y in range(16, 24):
        put(img, 11, y, wood[5] if y < 22 else wood[4])
        put(img, 12, y, wood[4] if y < 22 else wood[3])
        put(img, 19, y, wood[3])
        put(img, 20, y, wood[2])

    # Broad curved bottom loop sweep (y=23..26, x=10..21)
    hline(img, 14, 17, 23, wood[0])
    put(img, 10, 24, wood[0])
    hline(img, 11, 13, 24, wood[5])
    hline(img, 14, 17, 24, wood[4])
    hline(img, 18, 19, 24, wood[3])
    put(img, 20, 24, wood[2])
    put(img, 21, 24, wood[0])

    put(img, 11, 25, wood[0])
    hline(img, 12, 14, 25, wood[4])
    hline(img, 15, 17, 25, wood[3])
    hline(img, 18, 19, 25, wood[2])
    put(img, 20, 25, wood[0])

    hline(img, 12, 19, 26, wood[0])

    # Brass mounting rivets on upper leather tabs
    put(img, 11, 16, yellow[5])
    put(img, 12, 16, yellow[3])
    put(img, 19, 16, yellow[4])
    put(img, 20, 16, yellow[2])

    return img


def draw_crescent_pillow():
    """32x16: A stuffed russet wool neck pillow lies flat in a deep horseshoe
    curve, with blunt turned-in ends and a cream seam along the near edge."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    brick = PAL["brick"]
    cream = PAL["cream"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # Dense sample points along a deep 310-degree horseshoe centerline
    # Goes from top-right turned-in end (-0.36*pi) around front (+0.5*pi) to top-left turned-in end (+1.36*pi)
    samples = []
    n_pts = 220
    a_start = -0.36 * math.pi
    a_end = 1.36 * math.pi
    for i in range(n_pts):
        t = i / (n_pts - 1)
        a = a_start + t * (a_end - a_start)
        cx = 15.5 + 10.0 * math.cos(a)
        cy = 5.9 + 3.4 * math.sin(a)
        # Hook the two ends slightly further inward and downward for unmistakable turned-in posture
        if t < 0.14:
            k = (0.14 - t) / 0.14
            cx -= 0.7 * k
            cy += 0.55 * k
        elif t > 0.86:
            k = (t - 0.86) / 0.14
            cx += 0.7 * k
            cy += 0.55 * k
        samples.append((cx, cy, a, t))

    # Precompute tangents in foreshortened cushion coordinates
    rx_tube = 3.25
    ry_tube = 2.05
    tangents = []
    for i in range(n_pts):
        i0 = max(0, i - 1)
        i1 = min(n_pts - 1, i + 1)
        tx = (samples[i1][0] - samples[i0][0]) / rx_tube
        ty = (samples[i1][1] - samples[i0][1]) / ry_tube
        mag = math.hypot(tx, ty) or 1.0
        tangents.append((tx / mag, ty / mag))

    def eval_top_cushion(px, py):
        best_d = 999.0
        best_i = 0
        for i, (cx, cy, _, _) in enumerate(samples):
            dx = (px - cx) / rx_tube
            dy = (py - cy) / ry_tube
            if i == 0:
                tx, ty = tangents[0]
                # Outward past start end is -tangent direction
                s_out = -(dx * tx + dy * ty)
                if s_out > 0:
                    perp = abs(-dx * ty + dy * tx)
                    d = ((s_out / 0.48) ** 4 + (perp / 0.96) ** 4) ** 0.25
                else:
                    d = math.hypot(dx, dy)
            elif i == n_pts - 1:
                tx, ty = tangents[-1]
                # Outward past final end is +tangent direction
                s_out = dx * tx + dy * ty
                if s_out > 0:
                    perp = abs(-dx * ty + dy * tx)
                    d = ((s_out / 0.48) ** 4 + (perp / 0.96) ** 4) ** 0.25
                else:
                    d = math.hypot(dx, dy)
            else:
                d = math.hypot(dx, dy)
            if d < best_d:
                best_d = d
                best_i = i
        return best_d, best_i

    # Evaluate 2D top footprint grid and extrude downward 3px for strict 3/4 thickness
    top_mask = {}
    top_info = {}
    for y in range(-3, 16):
        for x in range(0, 32):
            d, idx = eval_top_cushion(x, y)
            top_mask[(x, y)] = d <= 1.0
            top_info[(x, y)] = (d, idx)

    drop_h = 3
    solid = {}
    min_dz_map = {}
    src_info = {}
    for y in range(0, 16):
        for x in range(0, 32):
            found = None
            for dz in range(0, drop_h + 1):
                if top_mask.get((x, y - dz), False):
                    found = dz
                    break
            if found is not None:
                solid[(x, y)] = True
                min_dz_map[(x, y)] = found
                src_info[(x, y)] = top_info[(x, y - found)]
            else:
                solid[(x, y)] = False

    # 1. Contact shadow beneath the pillow
    for y in range(1, 16):
        for x in range(1, 31):
            if not solid[(x, y)]:
                if solid.get((x, y - 1), False):
                    put(img, x, y, ink[0])
                elif solid.get((x - 1, y - 1), False) and y >= 8:
                    put(img, x, y, asphalt[1])

    # 2. Shade russet wool pillow volume, blunt turned-in ends, and outlines
    rng = random.Random(107)
    for y in range(0, 16):
        for x in range(0, 32):
            if not solid[(x, y)]:
                continue

            # Outer silhouette outline in brick[0]
            is_outline = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not solid.get((nx, ny), False):
                    is_outline = True
                    break
            if is_outline:
                put(img, x, y, brick[0])
                continue

            dz = min_dz_map[(x, y)]
            d, idx = src_info[(x, y)]
            cx, cy, a, t = samples[idx]

            if dz == 0:
                # Plump 3/4 top wool cushion surface
                # Light vector from top-left (-0.7, -0.7)
                nx = (x - cx) / rx_tube
                ny = (y - cy) / ry_tube
                light = -(0.65 * nx + 0.75 * ny) + 0.25 * (1.0 - d * d)

                # Slight global top-left to bottom-right falloff
                light += (15.5 - x) * 0.015 + (7.5 - y) * 0.02

                if light > 0.58:
                    sh = 5
                elif light > 0.22:
                    sh = 4
                elif light > -0.18:
                    sh = 3
                else:
                    sh = 2

                # Soft wool nap fleck highlights on top-left lit cushions
                if sh == 5 and rng.random() < 0.28 and x < 18:
                    sh = 6
                elif sh == 4 and rng.random() < 0.18:
                    sh = 5

                # Blunt end gathering folds near the two turned-in ends
                if idx < 10 or idx > n_pts - 11:
                    if (x + y) % 2 == 0:
                        sh = max(2, sh - 1)

                # Subtle inner-bend fabric compression creases
                if (x, y) in ((8, 6), (9, 6), (13, 8), (18, 8), (22, 6), (23, 6)):
                    sh = max(1, sh - 1)

                put(img, x, y, brick[sh])
            else:
                # Front/side extruded pillow wall
                if idx < 8:
                    # Right arm's blunt turned-in end face (faces left toward top-left light)
                    sh = 3 if dz == 1 else 2
                elif idx > n_pts - 9:
                    # Left arm's blunt turned-in end face (faces right into shade)
                    sh = 2 if dz == 1 else 1
                else:
                    sh = 3 if (dz == 1 and x < 16) else (2 if dz == 1 else 1)
                put(img, x, y, brick[sh])

    # 3. Cream piped seam continuously along the near outer edge
    for x in range(3, 29):
        # Find bottom-most opaque pillow pixel on the outer near contour for column x
        y_bot = None
        for y in range(15, 3, -1):
            if solid.get((x, y), False):
                y_bot = y
                break
        if y_bot is None or y_bot < 8:
            continue

        # Place seam 1-2px above the bottom brick[0] outline so it wraps cleanly up the bends
        y_seam = y_bot - 2 if y_bot >= 11 else y_bot - 1
        if not solid.get((x, y_seam), False):
            continue

        # Lighting and stitched rhythm along the cream seam
        if x < 11:
            c_idx = 6 if (x % 2 == 0) else 5
        elif x < 20:
            c_idx = 5 if (x % 3 != 0) else 4
        else:
            c_idx = 4 if (x % 3 != 0) else 3

        put(img, x, y_seam, cream[c_idx])
        # Connect steep upward rise on far left/right near bends with no diagonal gap
        if x in (3, 4, 27, 28) and solid.get((x, y_seam - 1), False) and y_seam - 1 >= 7:
            put(img, x, y_seam - 1, cream[max(2, c_idx - 1)])

    # Tiny cream end-stitch tucks on both blunt turned-in ends
    put(img, 11, 5, cream[3])
    put(img, 20, 5, cream[4])

    return img


def draw_watermelon_keg():
    """32x32: A squat blue wooden water keg rests sideways on two wedge feet,
    with a broad carry strap over its curved top and a short brass tap in the round front."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    blue = PAL["blue"]
    steel = PAL["steel"]
    cedar = PAL["cedar"]
    cha = PAL["cha"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Opaque contact shadow under the two wedge feet and suspended keg belly
    for y in range(27, 31):
        for x in range(2, 30):
            d = ((x - 15.5) / 13.8) ** 2 + ((y - 28.8) / 1.9) ** 2
            if d <= 0.62:
                put(img, x, y, ink[0])
            elif d <= 1.0:
                put(img, x, y, asphalt[1])

    # Helper check for barrel front head & curved body bounds
    def in_front_head(px, py):
        return ((px - 15.5) / 10.5) ** 2 + ((py - 18.0) / 8.8) ** 2 <= 1.0

    # 2. Two wooden wedge feet cradling left & right lower flanks of the keg
    def draw_wedge_foot(is_left):
        xs = range(2, 12) if is_left else range(20, 30)
        for x in xs:
            dist_out = (11 - x) if is_left else (x - 20)  # 0 at inner toe, 9 at outer end
            y_top_bevel = 27 - int(dist_out * 0.62)
            y_front_top = min(27, y_top_bevel + 2)
            for y in range(y_top_bevel, 30):
                if in_front_head(x, y):
                    continue
                is_border = (
                    y == 29
                    or y == y_top_bevel
                    or (is_left and x == 2)
                    or (not is_left and x == 29)
                    or (dist_out == 0 and y >= 27)
                )
                if is_border:
                    put(img, x, y, cedar[0])
                elif y < y_front_top:
                    # Angled 3/4 top plane of wooden chock
                    put(img, x, y, cedar[5] if is_left else cedar[4])
                elif y == y_front_top and dist_out >= 5:
                    put(img, x, y, cedar[6] if is_left else cedar[4])
                else:
                    # Front triangular chock block face
                    if is_left:
                        sh = 4 if x <= 6 else (3 if x <= 9 else 2)
                    else:
                        sh = 2 if (x <= 22 or x >= 27) else 3
                    if y == 28:
                        sh = max(1, sh - 1)
                    put(img, x, y, cedar[sh])

    draw_wedge_foot(True)
    draw_wedge_foot(False)

    # 3. Squat blue wooden keg curved top & bulging side staves (3/4 top-down hull)
    barrel_pixels = {}
    for step in range(41):
        t = step / 40.0
        bulge = math.sin(t * math.pi)
        cy = 10.6 + 7.4 * t
        rx = 9.8 + 0.7 * t + 1.3 * bulge
        ry = 8.0 + 0.8 * t + 0.8 * bulge
        for y in range(2, 28):
            for x in range(3, 29):
                d = ((x - 15.5) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 1.0:
                    # Keep latest (front-most) t slice for accurate surface parameter
                    barrel_pixels[(x, y)] = (t, rx, ry, cy)

    for (x, y), (t, rx, ry, cy) in barrel_pixels.items():
        # Outline check on curved barrel hull
        is_hull_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in barrel_pixels:
                is_hull_edge = True
                break

        # Narrow steel cooper hoops near back chine and behind front chine
        is_hoop = (t < 0.14) or (0.87 <= t <= 0.96)

        if is_hull_edge:
            put(img, x, y, steel[0] if is_hoop else blue[0])
            continue

        # Cylindrical top-left lighting across curved barrel top
        nx_val = (x - 15.5) / rx
        ny_val = (y - cy) / ry
        light = -(0.55 * nx_val + 0.75 * ny_val)

        if is_hoop:
            if light > 0.45:
                put(img, x, y, steel[5])
            elif light > 0.10:
                put(img, x, y, steel[4])
            elif light > -0.25:
                put(img, x, y, steel[3])
            else:
                put(img, x, y, steel[2])
        else:
            if light > 0.52:
                sh = 5
            elif light > 0.20:
                sh = 4
            elif light > -0.15:
                sh = 3
            elif light > -0.48:
                sh = 2
            else:
                sh = 1

            # Longitudinal wooden stave plank grooves converging slightly toward ends
            stave_pos = (x - 15.5) / (rx / 10.5)
            for s_line in (-7.2, -3.6, 0.2, 4.0, 7.5):
                if abs(stave_pos - s_line) < 0.48:
                    sh = max(1, sh - 1)
                    break

            put(img, x, y, blue[sh])

    # 4. Broad leather carry strap arching over the curved top with side brass rivets
    strap_mask = set()
    for y in range(2, 18):
        for x in range(3, 29):
            # Elliptical arch centered slightly proud of middle bilge
            dx = (x - 15.5) / 12.1
            dy = (y - 13.7) / 9.8
            r = math.hypot(dx, dy)
            if 0.76 <= r <= 1.04 and y <= 16:
                strap_mask.add((x, y))

    # 1px cast shadow on blue staves right under front edge of carry strap
    for (x, y) in strap_mask:
        if (x, y + 1) not in strap_mask and (x, y + 1) in barrel_pixels and y + 1 <= 12:
            put(img, x, y + 1, blue[0])

    for (x, y) in sorted(strap_mask):
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in strap_mask:
                is_edge = True
                break
        if is_edge:
            put(img, x, y, cha[0])
        else:
            if x < 10 and y < 9:
                sh = 6
            elif x < 16 and y < 8:
                sh = 6 if (y <= 5) else 5
            elif x < 21:
                sh = 5 if (y <= 6) else 4
            elif x < 25:
                sh = 4 if (y <= 8) else 3
            else:
                sh = 2
            put(img, x, y, cha[sh])

    # Brass rivets fastening left & right strap tabs to keg flanks
    put(img, 4, 14, yellow[5])
    put(img, 27, 14, yellow[3])

    # 5. Round front wooden keg face (recessed circular head + raised chine rim)
    for y in range(9, 28):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.5
            dy = (y - 18.0) / 8.8
            d = dx * dx + dy * dy
            if d > 1.0:
                continue

            lx = x - 15.5
            ly = y - 18.0
            diag = lx + ly

            if d > 0.83:
                put(img, x, y, blue[0])
            elif d > 0.58:
                # Raised circular front wooden chine rim
                if diag < -5.0:
                    sh = 5
                elif diag < -1.0:
                    sh = 4
                elif diag < 4.5:
                    sh = 3
                elif diag < 9.0:
                    sh = 2
                else:
                    sh = 1
                put(img, x, y, blue[sh])
            elif d > 0.48:
                # Recessed inner step shadow on top-left, rim catchlight on bottom-right
                if diag < 1.5:
                    put(img, x, y, blue[0] if diag < -3.0 else blue[1])
                else:
                    put(img, x, y, blue[3] if diag < 7.0 else blue[2])
            else:
                # Flat wooden front head planks
                if diag < -1.5:
                    sh = 4 if (diag < -5.5) else 3
                elif diag < 4.5:
                    sh = 2
                else:
                    sh = 1

                # Vertical barrel head plank seams & edge catchlights
                if x in (11, 15, 19):
                    sh = max(1, sh - 1)
                elif x in (12, 16) and y < 18:
                    sh = min(4, sh + 1)

                put(img, x, y, blue[sh])

    # 6. Short brass tap mounted in the lower-center of the round front head
    # Cast shadow onto blue wooden front planks
    for sx, sy in ((17, 20), (18, 21), (18, 22), (18, 23), (17, 24), (16, 25)):
        put(img, sx, sy, blue[0])

    # T-handle valve key at top of tap (y=16..18)
    hline(img, 13, 18, 16, yellow[0])
    put(img, 13, 17, yellow[0])
    put(img, 14, 17, yellow[5])
    put(img, 15, 17, yellow[5])
    put(img, 16, 17, yellow[4])
    put(img, 17, 17, yellow[3])
    put(img, 18, 17, yellow[0])

    put(img, 13, 18, yellow[0])
    put(img, 14, 18, yellow[0])
    put(img, 15, 18, yellow[4])
    put(img, 16, 18, yellow[2])
    put(img, 17, 18, yellow[0])
    put(img, 18, 18, yellow[0])

    # Round brass bung collar & short projecting downward spout (y=19..25)
    hline(img, 14, 17, 19, yellow[0])
    put(img, 15, 19, yellow[4])
    put(img, 16, 19, yellow[3])

    put(img, 13, 20, yellow[0])
    put(img, 14, 20, yellow[4])
    put(img, 15, 20, yellow[5])
    put(img, 16, 20, yellow[4])
    put(img, 17, 20, yellow[2])
    put(img, 18, 20, yellow[0])

    put(img, 13, 21, yellow[0])
    put(img, 14, 21, yellow[3])
    put(img, 15, 21, yellow[5])
    put(img, 16, 21, yellow[4])
    put(img, 17, 21, yellow[2])
    put(img, 18, 21, yellow[0])

    put(img, 14, 22, yellow[0])
    put(img, 15, 22, yellow[4])
    put(img, 16, 22, yellow[3])
    put(img, 17, 22, yellow[0])

    put(img, 14, 23, yellow[0])
    put(img, 15, 23, yellow[4])
    put(img, 16, 23, yellow[2])
    put(img, 17, 23, yellow[0])

    put(img, 14, 24, yellow[0])
    put(img, 15, 24, yellow[3])
    put(img, 16, 24, yellow[1])
    put(img, 17, 24, yellow[0])

    hline(img, 15, 16, 25, yellow[0])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-camp-peg-hamper", (32, 32), draw_peg_hamper()),
        ("fa-crescent-pack-pillow", (32, 16), draw_crescent_pillow()),
        ("fa-camp-watermelon-keg", (32, 32), draw_watermelon_keg()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()