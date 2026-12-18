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


P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in P.values() for c in ramp}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            put(img, x, y, color)


def fill_ellipse(img, cx, cy, rx, ry, color):
    for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
        for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
            dx = (x - cx) / rx if rx > 0 else 0
            dy = (y - cy) / ry if ry > 0 else 0
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, color)


def validate_image(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: pixel {(r, g, b)} at ({x},{y}) not in locked palette")


def draw_cellar_bottle_balance():
    # 32x16 px: Wide-bellied green wine bottle lying almost level in a crescent oak rocker,
    # waxed neck extending past one tip (left) and round base past the other (right).
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    wood = P["wood"]
    green = P["green"]
    foliage = P["foliage"]
    red = P["red"]
    cream = P["cream"]
    ink = P["ink"]
    pave = P["pavement"]

    # 1. Soft opaque contact shadow under the crescent rocker & hanging ends
    hline(img, 9, 23, 15, ink[0])
    hline(img, 7, 25, 14, pave[0])
    hline(img, 10, 22, 14, ink[0])
    # Slight drop shadow trace under overhangs
    hline(img, 3, 6, 13, pave[0])
    hline(img, 26, 29, 13, pave[0])

    # 2. Back crescent rail of the oak rocker (visible in 3/4 top-down behind bottle tips)
    # Left back tip
    put(img, 6, 6, wood[0])
    put(img, 7, 6, wood[4])
    put(img, 7, 7, wood[3])
    put(img, 8, 7, wood[5])
    # Right back tip
    put(img, 24, 6, wood[0])
    put(img, 23, 6, wood[3])
    put(img, 23, 7, wood[2])
    # Cross-slats bridging back and front crescent rails
    hline(img, 7, 8, 8, wood[4])
    hline(img, 22, 23, 8, wood[3])

    # 3. Wide-bellied green wine bottle (almost level: left neck slightly elevated by 1px)
    # Waxed neck & lip on left (x=1..7, extending past rocker left tip at x=6..7)
    # Red wax seal and collar (x=1..5)
    # Outline of waxed tip
    vline(img, 1, 6, 8, red[0])
    hline(img, 2, 4, 5, red[0])
    hline(img, 2, 4, 9, red[0])
    # Waxed interior volume (top-left lit)
    hline(img, 2, 4, 6, red[4])
    put(img, 2, 6, red[5])  # specular highlight on wax lip
    hline(img, 2, 4, 7, red[3])
    hline(img, 2, 4, 8, red[2])
    # Wax drips over glass neck at x=5..6
    put(img, 5, 5, red[0])
    put(img, 5, 6, red[4])
    put(img, 5, 7, red[3])
    put(img, 6, 7, red[2])  # wax drip tongue
    put(img, 5, 8, red[1])
    put(img, 5, 9, red[0])

    # Exposed green glass neck (x=6..9)
    hline(img, 6, 9, 5, green[0])
    hline(img, 6, 9, 9, green[0])
    hline(img, 6, 9, 6, green[4])
    put(img, 7, 6, green[5])
    put(img, 8, 6, green[5])
    put(img, 6, 8, green[1])
    hline(img, 7, 9, 7, green[3])
    hline(img, 7, 9, 8, green[2])

    # Bottle shoulder widening into wide belly (x=10..13)
    put(img, 10, 4, green[0])
    put(img, 11, 3, green[0])
    hline(img, 12, 13, 2, green[0])
    put(img, 10, 10, green[0])
    put(img, 11, 11, green[0])
    hline(img, 12, 13, 11, green[0])

    # Fill shoulder glass
    vline(img, 10, 5, 9, green[2])
    put(img, 10, 5, green[4])
    put(img, 10, 6, green[5])
    put(img, 10, 9, green[1])

    vline(img, 11, 4, 10, green[2])
    put(img, 11, 4, green[4])
    put(img, 11, 5, green[5])
    put(img, 11, 9, green[1])
    put(img, 11, 10, foliage[1])

    for bx in (12, 13):
        vline(img, bx, 3, 10, green[2])
        put(img, bx, 3, green[4])
        put(img, bx, 4, green[5])
        put(img, bx, 5, green[3])
        put(img, bx, 8, foliage[2])
        put(img, bx, 9, green[1])
        put(img, bx, 10, foliage[1])

    # Wide round belly (x=14..24, y=2..11) + rounded base extending right to x=30 (past rocker tip at x=25)
    for bx in range(14, 28):
        if bx <= 23:
            yt, yb = 2, 12
        elif bx <= 25:
            yt, yb = 2, 12
        elif bx == 26:
            yt, yb = 3, 11
        else:
            yt, yb = 3, 11

        put(img, bx, yt, green[0])
        put(img, bx, yb, green[0])
        for by in range(yt + 1, yb):
            if by == yt + 1:
                c = green[4]
            elif by == yt + 2:
                c = green[5] if bx < 23 else green[4]
            elif by == yt + 3:
                c = green[3]
            elif by <= yb - 3:
                c = green[2]
            elif by == yb - 2:
                c = green[1]
            else:
                c = foliage[1]
            put(img, bx, by, c)

    # Rounded bulbous base extending right (x=28..30, past rocker tip x=25)
    # x=28: y=3..11
    put(img, 28, 3, green[0])
    put(img, 28, 11, green[0])
    put(img, 28, 4, green[3])
    put(img, 28, 5, green[4])
    vline(img, 28, 6, 8, green[2])
    put(img, 28, 9, green[1])
    put(img, 28, 10, foliage[1])

    # x=29: y=4..10 (curved base punted end in 3/4 view)
    put(img, 29, 4, green[0])
    put(img, 29, 10, green[0])
    put(img, 29, 5, green[3])
    put(img, 29, 6, foliage[1])  # dark punt indent visible on right-facing base
    put(img, 29, 7, green[1])
    put(img, 29, 8, foliage[1])
    put(img, 29, 9, green[1])

    # x=30: outer right rim of round base y=5..9
    vline(img, 30, 5, 9, green[0])
    vline(img, 29, 6, 8, foliage[1])
    put(img, 29, 5, green[2])

    # Crisp glass specular streak along top-left plane of wide belly
    hline(img, 14, 21, 4, green[5])
    put(img, 15, 3, green[5])
    put(img, 16, 3, P["teal"][5])  # bright glass glint

    # Small parchment cellar label on upper-front belly (x=16..20, y=5..8)
    rect(img, 16, 5, 20, 8, cream[4])
    hline(img, 16, 20, 5, cream[5])
    hline(img, 16, 20, 8, cream[2])
    vline(img, 20, 5, 8, cream[2])
    # Tiny ink script marks on label
    put(img, 17, 6, cream[0])
    put(img, 19, 6, cream[0])
    hline(img, 17, 18, 7, cream[1])

    # 4. Foreground Crescent Oak Rocker (embracing belly from x=6 to x=25, tips rising at x=6..7 and x=24..25)
    # In 3/4 top-down view, the front crescent cheek has a visible top bevel/edge + thick curved oak front face
    # Curve height map for front crescent rail: (x -> (top_y, bottom_y))
    rocker_cols = {
        6: (7, 9),
        7: (7, 11),
        8: (8, 12),
        9: (9, 13),
        10: (9, 13),
        11: (10, 14),
        12: (10, 14),
        13: (10, 14),
        14: (11, 14),
        15: (11, 14),
        16: (11, 14),
        17: (11, 14),
        18: (11, 14),
        19: (10, 14),
        20: (10, 14),
        21: (10, 14),
        22: (9, 13),
        23: (9, 13),
        24: (8, 12),
        25: (7, 10),
    }

    for rx, (yt, yb) in rocker_cols.items():
        put(img, rx, yt, wood[0])
        put(img, rx, yb, wood[0])
        for ry in range(yt + 1, yb):
            if ry == yt + 1:
                # Top bevel plane of crescent oak rail (lit from top-left)
                c = wood[6] if rx <= 16 else wood[5]
            elif ry == yb - 1:
                # Lower curved rocker edge shaded darker
                c = wood[2] if rx <= 17 else wood[1]
            else:
                # Mid oak face with subtle grain
                c = wood[4] if (rx + ry) % 4 != 0 else wood[3]
                if rx >= 21:
                    c = wood[3] if c == wood[4] else wood[2]
            put(img, rx, ry, c)

    # Outer left and right outlines of the crescent tips
    vline(img, 5, 7, 9, wood[0])
    put(img, 6, 7, wood[6])
    put(img, 6, 8, wood[4])
    vline(img, 26, 7, 10, wood[0])
    put(img, 25, 7, wood[0])
    put(img, 25, 8, wood[5])
    put(img, 25, 9, wood[2])

    # Brass/darkwood dowel rivets on the crescent rocker cheek
    put(img, 8, 10, wood[1])
    put(img, 15, 12, wood[5])
    put(img, 23, 10, wood[1])

    return img


def draw_shallot_bun_basket():
    # 32x16 px: Three large knot-shaped rolls fill a shallow oval basket,
    # with a scallion-green fold crossing each golden crown and a checked cloth corner over the front lip.
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    straw = P["straw"]
    cedar = P["cedar"]
    wood = P["wood"]
    orange = P["orange"]
    yellow = P["yellow"]
    floor = P["floorwood"]
    foliage = P["foliage"]
    green = P["green"]
    white = P["white"]
    red = P["red"]
    brick = P["brick"]
    ink = P["ink"]
    pave = P["pavement"]

    # 1. Ground contact shadow under shallow oval basket
    hline(img, 5, 26, 15, ink[0])
    hline(img, 3, 28, 14, pave[0])
    hline(img, 6, 25, 14, ink[0])

    # 2. Back rim of shallow oval basket (visible behind & around rolls, y=4..8)
    fill_ellipse(img, 15.5, 7.5, 13.5, 4.2, wood[0])
    fill_ellipse(img, 15.5, 7.5, 12.5, 3.3, cedar[2])
    # Top edge highlight on back wicker rim where visible at left & right flanks
    for x in range(3, 29):
        for y in range(3, 9):
            dx = (x - 15.5) / 12.8
            dy = (y - 7.3) / 3.5
            d = dx * dx + dy * dy
            if 0.72 <= d <= 1.0 and y <= 7:
                put(img, x, y, straw[4] if x < 16 else straw[3])
    # Inner liner cloth peeking inside basket behind rolls
    hline(img, 4, 6, 7, white[4])
    hline(img, 25, 27, 7, white[3])

    # Helper to draw one large knot-shaped golden roll with scallion-green fold crossing crown
    def draw_knot_roll(cx, cy, rx, ry):
        # Outer dark baked crust outline (floorwood[0])
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                # Slight figure-8 / braided knot silhouette modulation
                lobe = 1.0 + 0.08 * math.cos(2.0 * math.atan2(dy, dx))
                dist = dx * dx + dy * dy
                if dist <= lobe:
                    if dist >= lobe - 0.30:
                        put(img, x, y, floor[0])
                    else:
                        # Golden-brown glazed bread volume (top-left lit)
                        light = -0.55 * dx - 0.75 * dy
                        if light > 0.42:
                            c = yellow[4]
                        elif light > 0.15:
                            c = orange[4]
                        elif light > -0.18:
                            c = orange[3]
                        elif light > -0.48:
                            c = floor[3]
                        else:
                            c = floor[2]
                        put(img, x, y, c)

        # Knot crease lines (twisted dough strands forming a plump knot)
        icx, icy = int(round(cx)), int(round(cy))
        put(img, icx - 2, icy, floor[1])
        put(img, icx - 1, icy + 1, floor[2])
        put(img, icx + 1, icy - 1, floor[2])
        put(img, icx + 2, icy, floor[1])
        # Glossy egg-wash highlights on upper-left dough lobes
        put(img, icx - 2, icy - 2, yellow[5])
        put(img, icx - 1, icy - 2, yellow[4])
        put(img, icx + 1, icy - 2, yellow[4])

        # Scallion-green fold crossing the golden crown diagonally (rich savory herb ribbon tucked into knot)
        fold_pts = [
            (icx - 2, icy - 1, foliage[4]),
            (icx - 1, icy - 2, foliage[5]),
            (icx - 1, icy - 1, foliage[3]),
            (icx, icy - 1, foliage[5]),
            (icx, icy, foliage[4]),
            (icx + 1, icy, foliage[3]),
            (icx + 1, icy + 1, foliage[2]),
            (icx + 2, icy + 1, foliage[1]),
        ]
        for fx, fy, fc in fold_pts:
            put(img, fx, fy, fc)
        # Tiny dark-charred scallion fleck & bright highlight
        put(img, icx - 2, icy, foliage[1])
        put(img, icx, icy - 2, foliage[6])

    # 3. Three large knot-shaped rolls filling the basket
    # Left roll (slightly forward-left), Center roll (slightly higher/nestled), Right roll
    draw_knot_roll(8.0, 5.8, 4.6, 3.8)
    draw_knot_roll(23.0, 5.8, 4.6, 3.8)
    draw_knot_roll(15.5, 5.2, 4.9, 4.0)

    # 4. Shallow oval basket front wall & woven lip (y=8..14, x=2..29)
    for x in range(2, 30):
        dx = (x - 15.5) / 14.0
        if abs(dx) > 1.0:
            continue
        # Curved front lip y_top dips from y=7 at sides to y=9 at center
        curve = math.sqrt(max(0.0, 1.0 - dx * dx))
        y_lip = int(round(6.8 + 2.4 * curve))
        y_bot = int(round(9.8 + 4.4 * curve))

        for y in range(y_lip, y_bot + 1):
            if y == y_lip:
                # Rolled woven rim top edge
                if abs(dx) > 0.88:
                    c = wood[0]
                else:
                    c = straw[4] if x < 17 else straw[3]
                    if x % 3 == 0:
                        c = straw[5] if x < 15 else straw[2]
                put(img, x, y, c)
            elif y == y_bot or abs(dx) > 0.93:
                put(img, x, y, wood[0])
            else:
                # Woven wicker basket front face (alternating warp/weft checker)
                row = y - y_lip
                weave = (x + row * 2) % 4
                if row == 1:
                    # Under-rim shadow crease
                    c = cedar[2] if x < 18 else cedar[1]
                else:
                    if weave in (0, 1):
                        c = straw[3] if x < 16 else cedar[4]
                    else:
                        c = cedar[3] if x < 16 else cedar[2]
                    if y == y_bot - 1:
                        c = cedar[1] if x >= 16 else cedar[2]
                put(img, x, y, c)

        # Clean dark outline directly above lip separating rolls from basket rim
        if 3 < x < 28:
            put(img, x, y_lip - 1, floor[0] if 5 <= x <= 26 else wood[0])
            # Restore rolled rim highlight cleanly on y_lip
            put(img, x, y_lip, straw[4] if (x < 17 and x % 2 == 0) else (straw[5] if x < 14 else straw[3]))
    put(img, 2, 7, wood[0])
    put(img, 2, 8, wood[0])
    put(img, 29, 7, wood[0])
    put(img, 29, 8, wood[0])

    # 5. Checked cloth corner draping triangularly over the front lip (x=15..24, y=8..14)
    # Triangle hanging from inside basket between center and right rolls, folding over the front rim
    cloth_rows = {
        8: (17, 22),   # tucked over top of rim
        9: (16, 23),   # cresting front lip
        10: (16, 23),
        11: (17, 22),
        12: (18, 21),
        13: (19, 20),
        14: (19, 19),  # pointed cloth corner tip
    }
    # Cast a 1px dark wicker shadow just right/below the cloth corner
    put(img, 24, 10, wood[1])
    put(img, 23, 11, wood[1])
    put(img, 22, 12, wood[1])
    put(img, 21, 13, wood[1])
    put(img, 20, 14, wood[0])

    for cy, (x1, x2) in cloth_rows.items():
        for cx in range(x1, x2 + 1):
            is_edge = (cx == x1 or cx == x2 or cy == 14 or (cy == 8 and (cx == x1 or cx == x2)))
            if is_edge:
                # Outline cloth with dark ramp shade of cloth/red/white
                gx = (cx // 2) % 2
                gy = (cy // 2) % 2
                if gx == gy:
                    put(img, cx, cy, white[0])
                else:
                    put(img, cx, cy, red[0])
            else:
                # Classic tavern red-and-cream gingham check
                gx = (cx // 2) % 2
                gy = (cy // 2) % 2
                is_lip_crest = (cy == 9)
                if gx == 0 and gy == 0:
                    c = white[6] if is_lip_crest else white[5]
                elif gx == 1 and gy == 1:
                    c = red[4] if is_lip_crest else red[3]
                else:
                    # Blended gingham intersection check
                    c = brick[5] if is_lip_crest else brick[4]
                put(img, cx, cy, c)

    return img


def draw_tavern_bread_peel_screen():
    # 32x32 px: Three copper baker's paddles stand blade-down on a shared iron foot,
    # with their overlapping round blades forming a low screen and the middle handle rising highest.
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    steel = P["steel"]
    kuro = P["kuro"]
    ink = P["ink"]
    pave = P["pavement"]
    orange = P["orange"]
    floor = P["floorwood"]
    roof = P["rooftile"]
    yellow = P["yellow"]
    wood = P["wood"]
    cedar = P["cedar"]

    # 1. Soft opaque contact shadow on tavern floor (y=27..31)
    fill_ellipse(img, 15.5, 29.0, 13.5, 2.2, pave[0])
    fill_ellipse(img, 15.5, 29.0, 11.5, 1.5, ink[0])

    # 2. Shared forged iron foot / back tray rail (3/4 top-down oval/trough stand base, y=25..30)
    # Back iron rim behind the blades
    hline(img, 4, 27, 25, steel[0])
    hline(img, 5, 26, 26, steel[3])
    # Top plane of iron base plate visible at left & right wings
    rect(img, 3, 26, 28, 28, steel[2])
    hline(img, 3, 28, 26, steel[0])
    hline(img, 4, 15, 27, steel[4])
    hline(img, 16, 27, 27, steel[3])
    # Left & right curled iron feet lugs
    rect(img, 2, 27, 4, 29, steel[0])
    put(img, 3, 27, steel[4])
    put(img, 3, 28, steel[2])
    rect(img, 27, 27, 29, 29, steel[0])
    put(img, 28, 27, steel[3])
    put(img, 28, 28, steel[1])

    # Helper to draw a baker's paddle (handle rising up + riveted copper socket + round copper blade standing blade-down)
    def draw_peel(cx, blade_cy, rx, ry, handle_top_y, tilt_dx=0.0, shade_bias=0):
        # A. Wooden & copper-ferruled handle rising vertically (slightly angled if tilt_dx != 0)
        blade_top_y = int(round(blade_cy - ry))
        for hy in range(handle_top_y, blade_top_y + 2):
            t = (hy - handle_top_y) / max(1, (blade_top_y - handle_top_y))
            hx = int(round(cx + tilt_dx * (1.0 - t)))
            if hy == handle_top_y:
                # Top wooden pommel cap (3/4 top plane visible!)
                put(img, hx - 1, hy, wood[0])
                put(img, hx, hy, wood[0])
                put(img, hx + 1, hy, wood[0])
            elif hy == handle_top_y + 1:
                # Top plane of cylindrical handle knob (brightly lit)
                put(img, hx - 1, hy, wood[0])
                put(img, hx, hy, cedar[6])
                put(img, hx + 1, hy, cedar[5])
                put(img, hx + 2, hy, wood[0])
            elif hy == handle_top_y + 2:
                # Eyelet / hanging ring hole or carved neck collar
                put(img, hx - 1, hy, wood[0])
                put(img, hx, hy, wood[2])
                put(img, hx + 1, hy, wood[4])
                put(img, hx + 2, hy, wood[0])
            else:
                # Turned wooden shaft
                put(img, hx - 1, hy, wood[0])
                put(img, hx, hy, cedar[5] if shade_bias >= 0 else cedar[4])
                put(img, hx + 1, hy, wood[3] if shade_bias >= 0 else wood[2])
                put(img, hx + 2, hy, wood[0])

        # B. Round hammered-copper blade standing blade-down
        # In 3/4 view, a vertical round copper disc facing slightly forward has a visible top rim thickness (1-2px)
        # and rich metallic sheen from top-left to dark burnished copper at bottom-right.
        for y in range(int(math.floor(blade_cy - ry - 1)), int(math.ceil(blade_cy + ry + 1)) + 1):
            for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
                dx = (x - cx) / rx
                dy = (y - blade_cy) / ry
                dist = dx * dx + dy * dy
                if dist <= 1.0:
                    # Check if outer 1px outline
                    dx_n1 = ((x - 1) - cx) / rx
                    dx_p1 = ((x + 1) - cx) / rx
                    dy_n1 = ((y - 1) - blade_cy) / ry
                    dy_p1 = ((y + 1) - blade_cy) / ry
                    is_outline = (
                        dx_n1 * dx_n1 + dy * dy > 1.0
                        or dx_p1 * dx_p1 + dy * dy > 1.0
                        or dx * dx + dy_n1 * dy_n1 > 1.0
                        or dx * dx + dy_p1 * dy_p1 > 1.0
                    )
                    if is_outline:
                        # Top-left rim gets dark copper outline orange[0] / floor[0]
                        put(img, x, y, orange[0])
                    else:
                        # Check if just inside top bevel edge (visible top rim thickness in 3/4 view)
                        is_top_rim = (dx * dx + dy_n1 * dy_n1 > 0.82) and (dy < -0.25)
                        # Diagonal metallic reflection band + top-left lighting
                        diag = dx * 0.65 + dy * 0.75
                        sheen = abs(dx * 0.7 + dy * 0.5 + 0.25)
                        if is_top_rim:
                            c = orange[5] if dx < 0.2 else orange[4]
                        elif sheen < 0.16 and diag < 0.15:
                            # Diagonal bright hammered-copper specular band
                            c = yellow[5] if (x + y) % 3 == 0 else orange[5]
                        elif diag < -0.35:
                            c = orange[4]
                        elif diag < 0.05:
                            c = orange[3] if (x * 3 + y) % 5 != 0 else roof[4]
                        elif diag < 0.42:
                            c = orange[2] if shade_bias >= 0 else roof[3]
                        else:
                            c = orange[1] if shade_bias >= 0 else floor[1]
                        put(img, x, y, c)

        # C. Tapered copper socket / tang bracket riveted onto upper center of the round blade
        icx = int(round(cx))
        sy = blade_top_y - 1
        # Copper ferrule sleeve clasping handle base
        rect(img, icx - 1, sy - 1, icx + 2, sy + 1, orange[0])
        put(img, icx, sy - 1, orange[5])
        put(img, icx + 1, sy - 1, orange[3])
        put(img, icx, sy, orange[4])
        put(img, icx + 1, sy, orange[2])
        # Triangular/shield copper tang extending onto upper blade face with rivets
        rect(img, icx - 1, sy + 1, icx + 2, sy + 4, orange[0])
        vline(img, icx, sy + 1, sy + 3, orange[4])
        vline(img, icx + 1, sy + 1, sy + 3, orange[2])
        # Two bright copper rivets
        put(img, icx, sy + 2, yellow[5])
        put(img, icx + 1, sy + 3, orange[5])

    # 3. Draw the three overlapping copper baker's paddles forming a low screen:
    # Left & Right flanking paddles first, then Center paddle overlapping in front (with middle handle rising highest!)
    # Left paddle: blade centered around (8.5, 20.5), handle top at y=6
    draw_peel(cx=8.2, blade_cy=20.5, rx=6.2, ry=6.5, handle_top_y=6, tilt_dx=-0.8, shade_bias=0)

    # Right paddle: blade centered around (23.2, 20.5), handle top at y=7
    draw_peel(cx=23.2, blade_cy=20.5, rx=6.2, ry=6.5, handle_top_y=7, tilt_dx=0.8, shade_bias=-1)

    # Cast dark copper overlap shadow from center blade onto left and right flanking blades
    for y in range(14, 27):
        for x in range(8, 24):
            dx = (x - 15.5) / 7.6
            dy = (y - 20.0) / 7.0
            if 1.0 < dx * dx + dy * dy <= 1.28:
                r, g, b, a = img.getpixel((x, y))
                if a == 255:
                    put(img, x, y, orange[0] if x > 15 else floor[1])

    # Middle paddle: blade overlapping both flanking blades (cx=15.5, cy=20.0), handle rising highest (y=1)!
    draw_peel(cx=15.5, blade_cy=20.0, rx=6.8, ry=7.0, handle_top_y=1, tilt_dx=0.0, shade_bias=1)

    # Extra hammered-copper dimple details & warm rim reflection on center foreground blade
    put(img, 13, 17, yellow[5])
    put(img, 14, 16, yellow[5])
    put(img, 17, 22, roof[4])
    put(img, 18, 23, floor[1])

    # 4. Shared Iron Foot front clamp bar & slotted cradle holding all 3 blades upright (y=26..30)
    # Front iron channel lip overlapping the bottom 2-3 pixels of the three copper blades
    hline(img, 4, 27, 26, steel[0])
    # Top bevel of front iron retaining bar (clearly showing 3/4 top plane of the shared iron foot)
    hline(img, 4, 18, 27, steel[5])
    hline(img, 19, 27, 27, steel[4])
    # Front vertical face of shared iron foot
    hline(img, 4, 16, 28, steel[3])
    hline(img, 17, 27, 28, steel[2])
    hline(img, 5, 26, 29, steel[1])
    hline(img, 4, 27, 30, steel[0])

    # Forged iron vertical slot brackets/clamps gripping each of the 3 blades at x=8, x=15..16, x=23
    for bx in (8, 15, 23):
        rect(img, bx - 1, 25, bx + 1, 29, steel[0])
        put(img, bx, 25, steel[5])  # top face of iron clamp tooth
        put(img, bx, 26, steel[4])
        put(img, bx, 27, steel[6] if bx <= 15 else steel[5])  # rivet glint
        put(img, bx, 28, steel[2])

    # Center flared iron pedestal foot for extra stability
    rect(img, 13, 28, 18, 30, steel[0])
    hline(img, 14, 17, 28, steel[4])
    hline(img, 14, 17, 29, steel[2])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-cellar-bottle-balance": (draw_cellar_bottle_balance(), (32, 16)),
        "fa-shallot-bun-basket": (draw_shallot_bun_basket(), (32, 16)),
        "fa-tavern-bread-peel-screen": (draw_tavern_bread_peel_screen(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()