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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RAMPS = {name: [hex_to_rgb(c) + (255,) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {hex_to_rgb(c) for cols in PALETTE.values() for c in cols}


def C(ramp, idx):
    return RAMPS[ramp][idx]


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def fill_ellipse(img, cx, cy, rx, ry, color):
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                px(img, x, y, color)


def draw_scalloped_biscuit(img, ox, oy, shade_shift=0):
    # 9x9 crisp scalloped butter biscuit template
    pattern = [
        "..OO.OO..",
        ".OHHOLLO.",
        "OHHLLLMBO",
        "OHLDLLDMO",
        ".OLLLLMO.",
        "OLLDLMDMO",
        "OLLLMMBBO",
        ".OMMMBBO.",
        "..OO.OO..",
    ]
    col_map = {
        "O": C("yellow", 0),
        "H": C("cream", 5 if shade_shift == 0 else 4),
        "L": C("yellow", 4),
        "M": C("yellow", 3),
        "B": C("orange", 3),
        "D": C("orange", 2),
    }
    for dy, row in enumerate(pattern):
        for dx, ch in enumerate(row):
            if ch != ".":
                px(img, ox + dx, oy + dy, col_map[ch])


def draw_acorn_cookie_jar():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cx = 13

    # 1. Soft opaque contact shadows under flat foot and leaning cap
    fill_ellipse(img, 13.0, 28.2, 8.2, 2.0, C("ink", 0))
    fill_ellipse(img, 13.0, 28.0, 6.5, 1.3, C("wood", 0))
    fill_ellipse(img, 21.5, 29.0, 6.5, 1.8, C("ink", 0))
    fill_ellipse(img, 21.5, 28.8, 4.8, 1.1, C("wood", 0))

    # 2. Flat foot of the honey-brown acorn jar (y = 25..28)
    foot_rows = {
        25: (7, 19),
        26: (6, 20),
        27: (6, 20),
        28: (8, 18),
    }
    for y, (x0, x1) in foot_rows.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 28:
                px(img, x, y, C("floorwood", 0))
            elif y == 25:
                # Neck crease above flat foot
                px(img, x, y, C("floorwood", 1) if x < 15 else C("floorwood", 0))
            else:
                u = (x - cx) / 7.0
                if y == 26 and -0.75 <= u <= -0.15:
                    px(img, x, y, C("floorwood", 5))
                elif u < -0.2:
                    px(img, x, y, C("floorwood", 4))
                elif u < 0.25:
                    px(img, x, y, C("floorwood", 3))
                elif u < 0.65:
                    px(img, x, y, C("floorwood", 2))
                else:
                    px(img, x, y, C("floorwood", 1))
    # Clean bottom outline transitions of foot
    px(img, 7, 27, C("floorwood", 0))
    px(img, 19, 27, C("floorwood", 0))

    # 3. Acorn jar honey-brown belly (y = 10..24)
    belly_spans = {
        10: (4, 22),
        11: (4, 22),
        12: (3, 23),
        13: (3, 23),
        14: (3, 23),
        15: (3, 23),
        16: (3, 23),
        17: (4, 22),
        18: (4, 22),
        19: (4, 22),
        20: (5, 21),
        21: (5, 21),
        22: (6, 20),
        23: (7, 19),
        24: (8, 18),
    }
    for y, (x0, x1) in belly_spans.items():
        hw = max(1.0, (x1 - x0) / 2.0)
        mid = (x0 + x1) / 2.0
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                px(img, x, y, C("floorwood", 0))
                continue
            u = (x - mid) / hw
            v = (y - 11.0) / 13.0
            # Cap-seating collar band just below rim
            if y == 11 or (y == 12 and 6 <= x <= 20):
                col = C("floorwood", 2) if u < 0.1 else C("floorwood", 1)
                px(img, x, y, col)
                continue
            light = -0.65 * u - 0.30 * (v - 0.35)
            # Subtle vertical acorn striation accent
            if x in (9, 14) and 14 <= y <= 22:
                light -= 0.08
            if -0.68 <= u <= -0.35 and 13 <= y <= 16:
                col = C("cha", 7)
            elif light > 0.24:
                col = C("floorwood", 5)
            elif light > 0.02:
                col = C("floorwood", 4)
            elif light > -0.22:
                col = C("floorwood", 3)
            elif light > -0.46:
                col = C("floorwood", 2)
            else:
                col = C("floorwood", 1)
            px(img, x, y, col)

    # 4. Open jar back rim and dark interior mouth (3/4 top-down ellipse)
    rcx, rcy, rrx, rry = 13.0, 8.6, 9.2, 2.9
    for y in range(5, 13):
        for x in range(3, 24):
            dx = (x - rcx) / rrx
            dy = (y - rcy) / rry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.76:
                    px(img, x, y, C("floorwood", 0))
                elif d2 >= 0.50:
                    px(img, x, y, C("floorwood", 5) if x < 14 else C("floorwood", 4))
                else:
                    # Hollow interior: darker on left inside wall, slightly warmer on right inside wall
                    if x < 11:
                        px(img, x, y, C("darkwood", 0))
                    elif x < 16:
                        px(img, x, y, C("darkwood", 1))
                    else:
                        px(img, x, y, C("darkwood", 2))

    # 5. Two scalloped biscuits poking above the open rim
    draw_scalloped_biscuit(img, 5, 1, shade_shift=0)
    draw_scalloped_biscuit(img, 12, 2, shade_shift=1)

    # 6. Redraw the front half of the open jar rim overlapping the lower biscuit bases
    for y in range(9, 13):
        for x in range(4, 23):
            dx = (x - rcx) / rrx
            dy = (y - rcy) / rry
            d2 = dx * dx + dy * dy
            if dy >= 0.18 and 0.46 <= d2 <= 1.06:
                if d2 < 0.58:
                    px(img, x, y, C("floorwood", 0))
                elif d2 > 0.88:
                    px(img, x, y, C("floorwood", 0) if x in (4, 22) else C("floorwood", 1))
                else:
                    if x < 11:
                        px(img, x, y, C("floorwood", 5))
                    elif x < 16:
                        px(img, x, y, C("floorwood", 4))
                    else:
                        px(img, x, y, C("floorwood", 3))

    # 7. Cast shadow from the leaning cap onto the jar's front-right belly
    for y in range(14, 26):
        for x in range(13, 22):
            r, g, b, a = img.getpixel((x, y))
            if a == 255 and (x - 14) + (y - 16) * 0.38 >= 0:
                if (r, g, b, 255) != C("floorwood", 0):
                    px(img, x, y, C("floorwood", 1) if x < 16 else C("floorwood", 0))

    # 8. Broad knobbly acorn cap leaning diagonally against the front-right
    ccx, ccy = 18.6, 21.5
    tx, ty = 0.3714, 0.9285
    nx, ny = 0.9285, -0.3714
    cap_a = 8.0
    cap_mask = {}

    for y in range(13, 30):
        for x in range(13, 30):
            dx = x - ccx
            dy = y - ccy
            t = dx * tx + dy * ty
            n = dx * nx + dy * ny
            if abs(t) <= cap_a:
                rt = math.sqrt(max(0.0, 1.0 - (t / cap_a) ** 2))
                n_min = -1.65 * rt
                # Subtle knobbly bumps along the convex dome contour
                n_max = (6.3 + 0.45 * math.cos(t * 2.15)) * rt
                if n_min <= n <= n_max:
                    cap_mask[(x, y)] = (t, n, rt, n_min, n_max)

    for (x, y), (t, n, rt, n_min, n_max) in cap_mask.items():
        is_border = any(
            (x + ox, y + oy) not in cap_mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            px(img, x, y, C("wood", 0))
            continue

        # Rolled acorn-cap lip band pressing against the jar
        if n <= 0.95 * rt:
            if t < -1.5:
                px(img, x, y, C("cedar", 4))
            elif t < 2.5:
                px(img, x, y, C("wood", 5))
            elif t < 5.2:
                px(img, x, y, C("wood", 3))
            else:
                px(img, x, y, C("wood", 2))
        elif n <= 1.55 * rt:
            # Crease separating rolled cap rim from knobbly dome
            px(img, x, y, C("wood", 1))
        else:
            # Staggered 3D diamond knob/scale lattice across the broad dome
            uk = (t + 10.0) / 2.5
            vk = (n - 1.2) / 2.1
            rk = int(math.floor(vk))
            cpos = uk + (0.5 if (rk % 2 != 0) else 0.0)
            fx = cpos - math.floor(cpos)
            fy = vk - math.floor(vk)

            # Overall dome lighting (top-left lit, bottom-right shaded)
            base_lit = -0.09 * t - 0.04 * (n - 3.0)
            if fx > 0.74 or fy < 0.24:
                # Dark scale groove
                col = C("wood", 2) if base_lit > 0.0 else C("wood", 1)
            elif fx < 0.44 and fy > 0.46:
                # Raised top-left crown of each knob
                if base_lit > 0.12:
                    col = C("cedar", 5)
                elif base_lit > -0.18:
                    col = C("cedar", 4)
                else:
                    col = C("wood", 5)
            else:
                if base_lit > 0.08:
                    col = C("wood", 5)
                elif base_lit > -0.22:
                    col = C("wood", 4)
                else:
                    col = C("wood", 3)
            px(img, x, y, col)

    # Woody stub stem protruding from the apex of the leaning cap dome
    stem_pixels = [
        (25, 18, C("wood", 4)), (26, 18, C("cedar", 4)), (27, 17, C("cedar", 4)), (28, 17, C("wood", 5)),
        (26, 19, C("wood", 3)), (27, 18, C("wood", 4)), (28, 18, C("wood", 3)), (29, 18, C("wood", 2)),
        (26, 17, C("wood", 0)), (27, 16, C("wood", 0)), (28, 16, C("wood", 0)), (29, 17, C("wood", 0)),
        (30, 18, C("wood", 0)), (29, 19, C("wood", 0)), (28, 19, C("wood", 0)), (27, 19, C("wood", 0)),
    ]
    for sx, sy, scol in stem_pixels:
        px(img, sx, sy, scol)

    return img


def draw_giant_clothespin(img, x0):
    # Draws one 13px-wide giant wooden clothespin lying jaws-forward (x0..x0+12)
    # Rear splayed handle tips peeking behind the oval desktop (y = 2..6)
    for y in range(2, 7):
        # Left tail prong (dx = 1..5) and right tail prong (dx = 7..11)
        for prong_start, prong_end in ((1, 5), (7, 11)):
            for dx in range(prong_start, prong_end + 1):
                x = x0 + dx
                if y == 2:
                    if prong_start < dx < prong_end:
                        px(img, x, y, C("wood", 0))
                else:
                    if dx == prong_start or dx == prong_end:
                        px(img, x, y, C("wood", 0))
                    elif y == 3:
                        px(img, x, y, C("cedar", 5) if dx < 6 else C("cedar", 4))
                    else:
                        px(img, x, y, C("cedar", 4) if dx in (2, 8) else C("cedar", 3))

    # Front body & jaws emerging beneath the front edge of the desktop (y = 11..29)
    # Open gripping notch at y = 18..21; jaw pinch at y = 22; flared open V-jaws at y = 23..29
    notch_bounds = {
        18: (5, 7),
        19: (4, 8),
        20: (4, 8),
        21: (5, 7),
    }
    vjaw_bounds = {
        23: (5, 7),
        24: (4, 8),
        25: (4, 8),
    }

    # Top plane of wooden clothespin prongs (y = 11..25)
    for y in range(11, 26):
        for dx in range(0, 13):
            x = x0 + dx
            # Check open diamond/oval gripping notch
            if y in notch_bounds:
                n0, n1 = notch_bounds[y]
                if n0 <= dx <= n1:
                    if dx == n0 or dx == n1:
                        px(img, x, y, C("wood", 0))
                    elif y == 18:
                        px(img, x, y, C("wood", 0))
                    elif y == 19:
                        # Visible 3D inner thickness wall inside the open notch
                        px(img, x, y, C("wood", 2) if dx >= 6 else C("wood", 1))
                    else:
                        # Deep dark hollow opening inside the notch
                        px(img, x, y, C("ink", 0))
                    continue

            # Check flared open V-jaw mouth on top plane
            if y in vjaw_bounds:
                v0, v1 = vjaw_bounds[y]
                if v0 <= dx <= v1:
                    if dx == v0 or dx == v1:
                        px(img, x, y, C("wood", 0))
                    continue

            # Outer side outlines and center seam
            if dx == 0 or dx == 12:
                px(img, x, y, C("wood", 0))
            elif dx == 6 and (y <= 17 or y == 22):
                px(img, x, y, C("wood", 0))
            elif y in notch_bounds and (dx == notch_bounds[y][0] - 1 or dx == notch_bounds[y][1] + 1):
                # Rim bevel highlight/outline around the open gripping notch
                px(img, x, y, C("cedar", 5) if dx > 6 else C("cedar", 2))
            elif y == 25:
                # Front top bevel lip of left and right jaw tips
                px(img, x, y, C("cedar", 6) if dx < 6 else C("cedar", 5))
            else:
                # Wood grain shading across top of left and right jaws
                if dx in (1, 2):
                    col = C("cedar", 5) if (y % 4 != 0) else C("cedar", 4)
                elif dx in (3, 4, 5):
                    col = C("cedar", 4)
                elif dx in (7, 8, 9):
                    col = C("cedar", 4) if dx == 7 else C("cedar", 3)
                else:
                    col = C("cedar", 2)
                px(img, x, y, col)

    # Coiled steel spring clamp holding the two jaws just behind the gripping notch (y = 16..17)
    for dx in range(3, 10):
        px(img, x0 + dx, 16, C("steel", 0) if dx in (3, 9) else C("steel", 5))
        px(img, x0 + dx, 17, C("steel", 1) if dx in (3, 9) else C("steel", 3))
    px(img, x0 + 6, 16, C("steel", 6))
    px(img, x0 + 6, 17, C("steel", 4))

    # 3D vertical front faces & receding inner V-notch bevel walls of the jaws (y = 24..29)
    # Inner bevel walls inside the open V-jaw notch
    for y in range(24, 28):
        px(img, x0 + 5, y, C("wood", 1) if y < 27 else C("wood", 0))
        px(img, x0 + 7, y, C("cedar", 2) if y < 27 else C("wood", 0))
    px(img, x0 + 6, 23, C("wood", 1))
    px(img, x0 + 6, 24, C("wood", 0))

    # Vertical wooden front faces of left jaw tip (dx = 0..4) and right jaw tip (dx = 8..12)
    for y in range(26, 30):
        # Left jaw front block
        for dx in range(0, 5):
            x = x0 + dx
            if y == 29:
                if 1 <= dx <= 3:
                    px(img, x, y, C("wood", 0))
            elif dx == 0 or dx == 4:
                px(img, x, y, C("wood", 0))
            else:
                if dx == 1:
                    px(img, x, y, C("cedar", 4) if y == 26 else C("cedar", 3))
                elif dx == 2:
                    px(img, x, y, C("cedar", 3) if y < 28 else C("cedar", 2))
                else:
                    px(img, x, y, C("cedar", 2))

        # Right jaw front block
        for dx in range(8, 13):
            x = x0 + dx
            if y == 29:
                if 9 <= dx <= 11:
                    px(img, x, y, C("wood", 0))
            elif dx == 8 or dx == 12:
                px(img, x, y, C("wood", 0))
            else:
                if dx == 9:
                    px(img, x, y, C("cedar", 3) if y == 26 else C("cedar", 2))
                elif dx == 10:
                    px(img, x, y, C("cedar", 2))
                else:
                    px(img, x, y, C("cedar", 1))


def draw_clothespin_desk():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadows under both giant wooden clothespins
    for x0 in (5, 30):
        fill_ellipse(img, x0 + 6.0, 28.6, 7.6, 2.1, C("ink", 0))
        # Preserve open notch shadow depth between jaw tips
        hline(img, x0 + 4, x0 + 8, 28, C("ink", 0))
        hline(img, x0 + 5, x0 + 7, 27, C("ink", 0))

    # 2. Two giant wooden clothespins lying jaws-forward on left and right
    draw_giant_clothespin(img, 5)
    draw_giant_clothespin(img, 30)

    # 3. Oval violet-leaf desktop (cx = 24.0, cy = 9.5)
    lcx, lcy = 24.0, 9.5
    lrx, lry = 20.6, 5.2
    leaf_top = {}
    col_bottom = {}

    for y in range(3, 17):
        for x in range(3, 46):
            nx = (x - lcx) / lrx
            ny = (y - lcy) / lry
            ang = math.atan2(ny, nx)
            # Gentle crenate leaf-margin scalloping + pointed leaf tip on right + cordate notch on left
            rmod = 1.0 + 0.03 * math.cos(ang * 10.0)
            if nx > 0.72:
                # Tapered leaf apex at right
                rmod += 0.04 * math.exp(-((ny * 2.4) ** 2))
            if nx < -0.82 and abs(ny) < 0.36:
                # Shallow petiole base cleft at left
                rmod -= 0.08 * (1.0 - abs(ny) / 0.36)
            if nx * nx + ny * ny <= rmod * rmod:
                leaf_top[(x, y)] = (nx, ny)
                if x not in col_bottom or y > col_bottom[x]:
                    col_bottom[x] = y

    # Cast 1px under-desktop shadow onto the clothespins right beneath the front leaf edge
    for x, yb in col_bottom.items():
        for sy in (yb + 2, yb + 3):
            if 0 <= sy < img.height:
                r, g, b, a = img.getpixel((x, sy))
                if a == 255 and (r, g, b, 255) not in (C("wood", 0), C("ink", 0), C("steel", 0)):
                    if sy == yb + 2:
                        px(img, x, sy, C("wood", 1))
                    elif (r, g, b, 255) in (C("cedar", 4), C("cedar", 5), C("cedar", 3)):
                        px(img, x, sy, C("cedar", 1))

    # Draw 2px vertical 3D front edge thickness of the violet leaf blade
    for x, yb in sorted(col_bottom.items()):
        if x <= 4 or x >= 44:
            px(img, x, yb + 1, C("ink", 0))
        else:
            edge_col = C("rooftile", 1) if x < 24 else C("ink", 1)
            px(img, x, yb + 1, edge_col)
            px(img, x, yb + 2, C("ink", 0))

    # Draw the oval violet-leaf top surface with top-left lighting and botanical venation
    for (x, y), (nx, ny) in leaf_top.items():
        is_border = any(
            (x + ox, y + oy) not in leaf_top
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            px(img, x, y, C("ink", 0))
            continue

        # Gently arched central midrib across the oval leaf
        mid_y = 9.5 + 0.55 * math.sin((x - 4.0) / 40.0 * math.pi)
        dist_mid = y - mid_y

        # Smooth directional violet shading (top-left bright, bottom-right deep violet)
        light = -0.52 * nx - 0.58 * ny
        # Subtle leaf pillow undulation between lateral veins
        pillow = 0.07 * math.sin((x - abs(dist_mid) * 1.35) * 0.9)
        val = light + pillow

        if val > 0.34:
            col = C("white", 2)
        elif val > 0.10:
            col = C("navy", 5)
        elif val > -0.18:
            col = C("navy", 4)
        elif val > -0.40:
            col = C("concrete", 1)
        else:
            col = C("ink", 2)

        # Central leaf midrib highlight & adjacent plum-violet furrow
        if abs(dist_mid) < 0.52 and 5 <= x <= 42:
            col = C("white", 2) if x < 28 else C("navy", 5)
        elif 0.52 <= dist_mid < 1.35 and 6 <= x <= 41:
            col = C("rooftile", 1) if x >= 22 else C("concrete", 1)

        px(img, x, y, col)

    # Branching lateral leaf veins arching toward the leaf apex
    vein_roots = [10, 16, 22, 28, 34]
    for rx_v in vein_roots:
        for step in range(1, 5):
            # Upper lateral vein
            vx_u = rx_v + step
            vy_u = int(round(9.5 - step * 0.85))
            if (vx_u, vy_u) in leaf_top:
                is_b = any((vx_u + ox, vy_u + oy) not in leaf_top for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
                if not is_b:
                    px(img, vx_u, vy_u, C("white", 2) if vx_u < 28 else C("navy", 5))
            # Lower lateral vein
            vx_d = rx_v + step
            vy_d = int(round(10.2 + step * 0.85))
            if (vx_d, vy_d) in leaf_top:
                is_b = any((vx_d + ox, vy_d + oy) not in leaf_top for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
                if not is_b:
                    px(img, vx_d, vy_d, C("navy", 5) if vx_d < 26 else C("white", 0))

    # Small curved petiole leaf-stalk on the left base of the violet leaf (x = 1..4, y = 8..11)
    stalk = [
        (1, 8, C("foliage", 0)), (2, 8, C("foliage", 0)),
        (1, 9, C("foliage", 0)), (2, 9, C("moss", 3)), (3, 9, C("moss", 2)), (4, 9, C("foliage", 0)),
        (1, 10, C("foliage", 0)), (2, 10, C("moss", 2)), (3, 10, C("moss", 2)), (4, 10, C("moss", 1)),
        (2, 11, C("foliage", 0)), (3, 11, C("foliage", 0)), (4, 11, C("foliage", 0)),
    ]
    for sx, sy, scol in stalk:
        px(img, sx, sy, scol)

    return img


def draw_thistle_brush_seat():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cx = 15.5

    # 1. Opaque contact shadow beneath the low wooden stool foot
    fill_ellipse(img, 15.5, 28.6, 9.2, 2.0, C("ink", 0))
    fill_ellipse(img, 15.5, 28.4, 7.2, 1.3, C("wood", 0))

    # 2. Sturdy low turned wooden foot (y = 18..29)
    foot_spans = {
        18: (10, 21),
        19: (10, 21),
        20: (10, 21),
        21: (10, 21),
        22: (10, 21),
        23: (10, 21),
        24: (9, 22),
        25: (8, 23),
        26: (8, 23),
        27: (8, 23),
        28: (9, 22),
        29: (11, 20),
    }
    for y, (x0, x1) in foot_spans.items():
        hw = max(1.0, (x1 - x0) / 2.0)
        mid = (x0 + x1) / 2.0
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 29:
                px(img, x, y, C("wood", 0))
                continue
            if y == 28 and (x <= 10 or x >= 21):
                px(img, x, y, C("wood", 0))
                continue
            u = (x - mid) / hw
            # Top shadow tucked beneath the green calyx bracts
            if y <= 20:
                col = C("wood", 2) if u < -0.1 else C("wood", 1)
            elif y == 23:
                # Turned waist groove above flared foot base
                col = C("wood", 3) if u < -0.15 else (C("wood", 2) if u < 0.35 else C("wood", 1))
            else:
                if y in (25, 26) and -0.68 <= u <= -0.22:
                    col = C("cedar", 5)
                elif u < -0.55:
                    col = C("wood", 5)
                elif u < -0.12:
                    col = C("cedar", 4)
                elif u < 0.24:
                    col = C("wood", 4)
                elif u < 0.58:
                    col = C("wood", 3)
                else:
                    col = C("wood", 2) if u < 0.8 else C("wood", 1)
            px(img, x, y, col)

    # 3. Green calyx collar & three pointed green bracts curling down around the wooden foot
    # Subtle calyx cup base at y = 16..18
    for y in range(16, 19):
        for x in range(8, 24):
            if x in (8, 23) or y == 18:
                px(img, x, y, C("foliage", 0))
            else:
                px(img, x, y, C("foliage", 3) if x < 15 else C("foliage", 2))

    # Left pointed green bract curling outward and down around the left side of the foot
    left_bract = {
        16: (7, 11),
        17: (6, 11),
        18: (5, 10),
        19: (4, 10),
        20: (3, 9),
        21: (3, 8),
        22: (3, 7),
        23: (3, 6),
        24: (4, 6),
        25: (4, 5),
        26: (5, 5),
    }
    lb_mask = {(x, y) for y, (x0, x1) in left_bract.items() for x in range(x0, x1 + 1)}
    # Cast shadow on left side of wooden foot
    for sy in range(19, 25):
        _, x1 = left_bract[sy]
        if 9 <= x1 + 1 <= 12:
            px(img, x1 + 1, sy, C("wood", 0))

    for (x, y) in lb_mask:
        is_b = any((x + ox, y + oy) not in lb_mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_b:
            px(img, x, y, C("foliage", 0))
        else:
            x0, x1 = left_bract[y]
            if x <= x0 + 1 and y <= 21:
                px(img, x, y, C("foliage", 6))
            elif x <= (x0 + x1) // 2:
                px(img, x, y, C("foliage", 5))
            else:
                px(img, x, y, C("foliage", 3))

    # Right pointed green bract curling outward and down around the right side of the foot
    right_bract = {
        16: (20, 24),
        17: (20, 25),
        18: (21, 26),
        19: (21, 27),
        20: (22, 28),
        21: (23, 28),
        22: (24, 28),
        23: (25, 28),
        24: (25, 27),
        25: (26, 27),
        26: (26, 26),
    }
    rb_mask = {(x, y) for y, (x0, x1) in right_bract.items() for x in range(x0, x1 + 1)}
    for sy in range(19, 24):
        x0, _ = right_bract[sy]
        if 19 <= x0 - 1 <= 22:
            px(img, x0 - 1, sy, C("wood", 0))

    for (x, y) in rb_mask:
        is_b = any((x + ox, y + oy) not in rb_mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_b:
            px(img, x, y, C("foliage", 0))
        else:
            x0, x1 = right_bract[y]
            if x >= x1 - 1 and y <= 20:
                px(img, x, y, C("foliage", 4))
            elif x >= (x0 + x1) // 2:
                px(img, x, y, C("foliage", 3))
            else:
                px(img, x, y, C("foliage", 2))

    # Center-front pointed green bract curling down over the front center of the wooden foot
    center_bract = {
        16: (12, 19),
        17: (12, 19),
        18: (12, 19),
        19: (12, 19),
        20: (13, 18),
        21: (13, 18),
        22: (13, 18),
        23: (14, 17),
        24: (14, 17),
        25: (15, 16),
        26: (15, 15),
    }
    cb_mask = {(x, y) for y, (x0, x1) in center_bract.items() for x in range(x0, x1 + 1)}
    # Crisp cast shadow under/right of center bract onto the wooden foot
    for (x, y) in cb_mask:
        if (x + 1, y + 1) not in cb_mask and 20 <= y + 1 <= 27 and 10 <= x + 1 <= 21:
            px(img, x + 1, y + 1, C("wood", 0))

    for (x, y) in cb_mask:
        is_b = any((x + ox, y + oy) not in cb_mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_b:
            px(img, x, y, C("foliage", 0))
        else:
            if x == 15 and 18 <= y <= 23:
                # Raised central bract midrib catch-light
                px(img, x, y, C("foliage", 6) if y <= 20 else C("foliage", 5))
            elif x < 15:
                px(img, x, y, C("foliage", 5) if y <= 20 else C("foliage", 4))
            else:
                px(img, x, y, C("foliage", 3) if x == 16 else C("foliage", 2))

    # 4. Broad tuft of soft purple thistle fibers forming the stool seat (y = 2..17)
    tuft_mask = set()
    # Top oval cushion + flared brush plume cinching into the green calyx collar at y = 17
    for y in range(2, 18):
        if y <= 9:
            # Domed plush top crown with subtle feathery fiber tufts along perimeter
            ry_top = 4.6
            rx_top = 13.0
            dy = (y - 6.6) / ry_top
            if abs(dy) <= 1.05:
                base_hw = rx_top * math.sqrt(max(0.0, 1.0 - min(1.0, dy * dy * 0.88)))
                # Feathery 1px tuft modulation across the top crown
                for x in range(2, 30):
                    tuft_bump = 0.75 * math.cos((x - 4) * 1.65) if y <= 5 else 0.35 * math.sin(x * 2.1)
                    if abs(x - cx) <= base_hw + tuft_bump:
                        tuft_mask.add((x, y))
        else:
            # Flared brush sides tapering smoothly into the green calyx cup at y = 17
            t = (y - 9.0) / 8.0  # 0.0 at y=9 -> 1.0 at y=17
            hw = 13.0 * (1.0 - 0.44 * (t ** 1.45))
            # Subtle scalloped bottom border where fibers tuck into calyx scales
            for x in range(2, 30):
                feather = 0.45 * math.cos(x * 1.9) if y <= 13 else 0.0
                if abs(x - cx) <= hw + feather:
                    if y == 17 and (x % 3 == 0):
                        continue
                    tuft_mask.add((x, y))

    for (x, y) in tuft_mask:
        is_border = any(
            (x + ox, y + oy) not in tuft_mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            # Dark purple outline from its own ramp (lighter plum-dark on top-left, deepest ink on bottom-right)
            if y <= 7 and x < 20:
                px(img, x, y, C("pink", 0))
            elif x <= 5 and y <= 12:
                px(img, x, y, C("pink", 0))
            else:
                px(img, x, y, C("ink", 0) if y >= 14 or x >= 25 else C("pink", 0))
            continue

        u = (x - cx) / 13.0

        # Top plane of the soft thistle-fiber seat (3/4 top-down oval: y = 3..10)
        seat_dx = (x - cx) / 11.4
        seat_dy = (y - 6.5) / 3.4
        seat_r2 = seat_dx * seat_dx + seat_dy * seat_dy

        if seat_r2 <= 1.05:
            # Top cushion plane with soft cozy center dimple and fine fiber-tip clusters
            fiber_tip = ((x * 5 + y * 3) % 4 == 0)
            fiber_gap = ((x * 3 + y * 7) % 7 == 0)

            if 0.62 <= seat_r2 <= 1.05 and seat_dy > 0.15:
                # Plush sunlit front-left seat rim lip separating top plane from front brush wall
                if u < -0.15:
                    col = C("pink", 5) if (fiber_tip and u < -0.35) else C("pink", 4)
                elif u < 0.35:
                    col = C("pink", 3)
                else:
                    col = C("pink", 2)
            elif seat_r2 < 0.35:
                # Subtle central seat hollow showing dense velvet fiber ends
                if fiber_gap:
                    col = C("pink", 1)
                elif u < 0.0:
                    col = C("pink", 3)
                else:
                    col = C("pink", 2)
            else:
                # Outer top cushion crown (brightest on top-left)
                light_top = -0.55 * seat_dx - 0.50 * seat_dy
                if light_top > 0.32:
                    col = C("pink", 5) if fiber_tip else C("pink", 4)
                elif light_top > -0.05:
                    col = C("pink", 4) if fiber_tip else C("pink", 3)
                elif light_top > -0.38:
                    col = C("pink", 2) if not fiber_gap else C("pink", 1)
                else:
                    col = C("pink", 1)
            px(img, x, y, col)
        else:
            # Flared front & side brush fibers radiating upward from the calyx base (cx, 23)
            ang = math.atan2(x - cx, 23.5 - y)
            strand = int(round(ang * 21.0)) % 3  # 0, 1, 2 alternating fiber strands
            base_shade = -0.68 * u - 0.24 * ((y - 10.0) / 6.0)

            if strand == 0:
                base_shade += 0.16
            elif strand == 2:
                base_shade -= 0.15

            # Darker compression shadow right where fibers cinch into the green bracts
            if y >= 15:
                base_shade -= 0.22

            if base_shade > 0.38:
                col = C("pink", 4)
            elif base_shade > 0.10:
                col = C("pink", 3)
            elif base_shade > -0.18:
                col = C("pink", 2)
            elif base_shade > -0.44:
                col = C("pink", 1)
            else:
                col = C("rooftile", 1) if y < 16 else C("pink", 0)
            px(img, x, y, col)

    return img


def validate_sprite(sprite_id, img, expected_size):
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
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-fairy-acorn-cookie-jar", (32, 32), draw_acorn_cookie_jar()),
        ("fa-fairy-clothespin-desk", (48, 32), draw_clothespin_desk()),
        ("fa-fairy-thistle-brush-seat", (32, 32), draw_thistle_brush_seat()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()