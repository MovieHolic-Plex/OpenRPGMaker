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
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for cols in PAL.values()
    for rgba in cols
}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def clean_mask(mask, w, h):
    out = set(mask)
    for y in range(h):
        for x in range(w):
            if (x, y) not in out:
                nbrs = sum(
                    1
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                    if (nx, ny) in out
                )
                if nbrs >= 3:
                    out.add((x, y))
    trimmed = set()
    for x, y in out:
        nbrs = sum(
            1
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            if (nx, ny) in out
        )
        if nbrs >= 2:
            trimmed.add((x, y))
    return trimmed


def is_outline_px(mask, x, y, w, h):
    if x == 0 or x == w - 1 or y == 0 or y == h - 1:
        return True
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in mask:
            return True
    return False


def draw_shadow_ellipse(img, cx, cy, rx, ry):
    ink = PAL["ink"]
    for y in range(img.height):
        for x in range(img.width):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.72:
                put_px(img, x, y, ink[0])
            elif d <= 1.0:
                if img.getpixel((x, y))[3] == 0:
                    put_px(img, x, y, ink[1])


def build_cherry_turnover_bolster():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Soft opaque ground contact shadows under bolster & velvet corner bulge
    draw_shadow_ellipse(img, 13.5, 13.8, 10.8, 1.8)
    draw_shadow_ellipse(img, 24.8, 11.8, 5.2, 1.7)

    # 1. Cherry-red velvet bulge emerging from the notched right corner
    maple = PAL["maple"]
    pink = PAL["pink"]
    velvet_mask = set()
    for y in range(4, 14):
        for x in range(18, 31):
            dx = (x - 24.2) / 6.3
            yc = 8.4 + 0.12 * (x - 22.0)
            dy = (y - yc) / 3.55
            if dx * dx + dy * dy <= 1.0:
                velvet_mask.add((x, y))
    velvet_mask = clean_mask(velvet_mask, w, h)

    for x, y in velvet_mask:
        if is_outline_px(velvet_mask, x, y, w, h):
            put_px(img, x, y, maple[0])
        else:
            d = math.hypot((x - 24.6) / 3.4, (y - 7.3) / 1.9)
            if x <= 20 or y >= 11:
                col = maple[1]
            elif d < 0.48:
                col = pink[3]
            elif d < 0.95:
                col = maple[4]
            elif d < 1.45:
                col = maple[3]
            elif d < 1.90:
                col = maple[2]
            else:
                col = maple[1]
            put_px(img, x, y, col)

    # Plush velvet gather crease emerging from the deep notch corner
    for gx, gy, gcol in (
        (20, 8, maple[1]),
        (21, 8, maple[1]),
        (22, 9, maple[2]),
        (22, 8, maple[4]),
        (23, 8, maple[4]),
        (25, 7, pink[3]),
    ):
        if (gx, gy) in velvet_mask and not is_outline_px(velvet_mask, gx, gy, w, h):
            put_px(img, gx, gy, gcol)

    # 2. Triangular ochre floor cushion with thick crimped edge & deep corner notch
    yellow = PAL["yellow"]
    orange = PAL["orange"]

    def y_top_fn(x):
        if x < 11:
            return 1.0 + 7.8 * (((11.0 - x) / 9.0) ** 1.08)
        if x <= 13:
            return 1.0
        return 1.0 + 3.0 * ((x - 13.0) / 12.0)

    def y_bot_fn(x):
        t = max(0.0, min(1.0, (x - 2.0) / 22.0))
        return 11.5 + 2.0 * t + 1.15 * math.sin(math.pi * t)

    def y_notch_upper(x):
        return 7.85 - 1.45 * ((x - 19.0) / 6.0)

    def y_notch_lower(x):
        return 9.15 + 2.20 * ((x - 19.0) / 5.0)

    ochre_mask = set()
    for x in range(2, 26):
        yt = round(y_top_fn(x))
        yb = round(y_bot_fn(x))
        for y in range(yt, yb + 1):
            if x == 25 and y > 6:
                continue
            if x >= 19 and (y > y_notch_upper(x) and y < y_notch_lower(x)):
                continue
            if 0 <= y < h:
                ochre_mask.add((x, y))

    ochre_mask = clean_mask(ochre_mask, w, h)

    for x, y in ochre_mask:
        if is_outline_px(ochre_mask, x, y, w, h):
            put_px(img, x, y, yellow[0])
            continue

        yb = round(y_bot_fn(x))
        yt = round(y_top_fn(x))

        # Underside lip of the upper notch jaw
        if x >= 19 and y < 8 and (x, y + 1) in ochre_mask and is_outline_px(ochre_mask, x, y + 1, w, h):
            put_px(img, x, y, yellow[1])
            continue

        # Lit top lip of the lower notch jaw
        if x >= 19 and y >= 9 and (x, y - 1) in ochre_mask and is_outline_px(ochre_mask, x, y - 1, w, h):
            put_px(img, x, y, yellow[4] if x <= 21 else yellow[3])
            continue

        # Thick front crimped edge along the front face
        if x <= 24 and y >= yb - 3 and not (x >= 19 and y <= 9):
            rel = yb - y  # 1, 2 = crimp flange; 3 = pastry seam crease
            phase = (x + 1) % 3
            if rel == 3:
                col = orange[2] if phase == 0 else yellow[1]
            elif rel == 2:
                if phase == 0:
                    col = yellow[1]
                elif phase == 1:
                    col = yellow[4] if x < 16 else yellow[3]
                else:
                    col = yellow[3] if x < 16 else yellow[2]
            else:  # rel == 1
                if phase == 0:
                    col = yellow[0]
                elif phase == 1:
                    col = yellow[3] if x < 16 else yellow[2]
                else:
                    col = yellow[2] if x < 16 else yellow[1]
            put_px(img, x, y, col)
            continue

        # Upper-right crimped seam teeth
        if x >= 14 and y == yt + 1:
            col = yellow[4] if (x % 2 == 0) else yellow[2]
            put_px(img, x, y, col)
            continue

        # Top cushion dome (3/4 top-left lit volume + subtle woven texture)
        d = math.hypot((x - 9.5) / 5.4, (y - 4.8) / 2.7)
        if d < 0.45:
            col = yellow[5]
        elif d < 0.95:
            col = yellow[4]
        elif d < 1.55:
            col = yellow[3] if ((x + y) % 4 != 0) else yellow[4]
        else:
            col = yellow[2] if x < 19 else orange[3]
        put_px(img, x, y, col)

    # Subtle quilted dimple accents on the floor cushion top plane
    draw.point([(11, 6), (14, 7)], fill=orange[2])
    draw.point([(11, 7), (14, 8)], fill=yellow[4])

    return img


def draw_radish_leaf(img, x0, y0, x1, y1, r_base, r_tip):
    foliage = PAL["foliage"]
    w, h = img.width, img.height
    dx = x1 - x0
    dy = y1 - y0
    seg_len = max(0.001, math.hypot(dx, dy))
    ux, uy = dx / seg_len, dy / seg_len

    mask = set()
    xmin = max(0, int(min(x0, x1) - r_tip - 2))
    xmax = min(w - 1, int(max(x0, x1) + r_tip + 2))
    ymin = max(0, int(min(y0, y1) - r_tip - 2))
    ymax = min(h - 1, int(max(y0, y1) + r_tip + 2))

    for y in range(ymin, ymax + 1):
        for x in range(xmin, xmax + 1):
            px_dx = x - x0
            px_dy = y - y0
            proj = px_dx * ux + px_dy * uy
            t = max(0.0, min(1.0, proj / seg_len))
            cx = x0 + ux * t * seg_len
            cy = y0 + uy * t * seg_len
            dist = math.hypot(x - cx, y - cy)
            rad = (
                r_base * (1.0 - 0.65 * t)
                + r_tip * math.sin(math.pi * (t ** 0.72) * 0.86)
                + 0.25 * math.sin(t * 8.5)
            )
            if dist <= rad:
                mask.add((x, y))

    mask = clean_mask(mask, w, h)

    for x, y in mask:
        if is_outline_px(mask, x, y, w, h):
            put_px(img, x, y, foliage[0])
            continue
        px_dx = x - x0
        px_dy = y - y0
        t = max(0.0, min(1.0, (px_dx * ux + px_dy * uy) / seg_len))
        cx = x0 + ux * t * seg_len
        cy = y0 + uy * t * seg_len
        dist_axis = math.hypot(x - cx, y - cy)

        # Central leaf midrib
        if dist_axis <= 0.65 and 0.08 <= t <= 0.80:
            col = foliage[6] if t < 0.55 else foliage[5]
            put_px(img, x, y, col)
            continue

        # Top-left vs bottom-right blade lighting
        light_score = -(x - cx) * 0.72 - (y - cy) * 0.69 + (0.35 - 0.5 * t)
        if light_score > 0.75:
            col = foliage[5]
        elif light_score > 0.05:
            col = foliage[4]
        elif light_score > -0.65:
            col = foliage[3]
        elif light_score > -1.25:
            col = foliage[2]
        else:
            col = foliage[1]
        put_px(img, x, y, col)


def draw_white_radish(img, xc, yc, xb, yb, r_top, r_bot):
    white = PAL["white"]
    foliage = PAL["foliage"]
    w, h = img.width, img.height
    dx = xb - xc
    dy = yb - yc
    seg_len = max(0.001, math.hypot(dx, dy))
    ux, uy = dx / seg_len, dy / seg_len
    # Normal pointing toward lit left/top-left side (dy > 0 => -uy < 0)
    nx, ny = -uy, ux

    mask = set()
    for y in range(max(0, int(yc - r_top - 2)), min(h, int(yb + r_bot + 2))):
        for x in range(w):
            proj = (x - xc) * ux + (y - yc) * uy
            t = max(0.0, min(1.0, proj / seg_len))
            ax = xc + ux * t * seg_len
            ay = yc + uy * t * seg_len
            rad = r_top * (1.0 - t) + r_bot * t + 0.25 * math.sin(math.pi * t)
            if math.hypot(x - ax, y - ay) <= rad:
                mask.add((x, y))

    mask = clean_mask(mask, w, h)

    for x, y in mask:
        if is_outline_px(mask, x, y, w, h):
            put_px(img, x, y, white[0])
            continue
        proj = (x - xc) * ux + (y - yc) * uy
        t = max(0.0, min(1.0, proj / seg_len))
        ax = xc + ux * t * seg_len
        ay = yc + uy * t * seg_len
        rad = max(0.8, r_top * (1.0 - t) + r_bot * t)
        # s = -1 on lit left side, +1 on shaded right side
        s = -((x - ax) * nx + (y - ay) * ny) / rad

        # Pale green daikon neck transition right under leaf crown
        if t < 0.14:
            col = foliage[6] if s < 0.15 else foliage[5]
            put_px(img, x, y, col)
            continue

        if s < -0.35:
            idx = 6
        elif s < 0.10:
            idx = 5
        elif s < 0.45:
            idx = 4
        elif s < 0.74:
            idx = 3
        else:
            idx = 1

        # Subtle root lenticel striations
        if (abs(t - 0.44) < 0.045 or abs(t - 0.70) < 0.045) and -0.15 <= s <= 0.55:
            idx = max(1, idx - 2)

        # Submerging shadow near dark brine
        if y >= 18:
            idx = max(1, idx - 1)

        put_px(img, x, y, white[idx])


def build_radish_pickle_display():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow on ground
    draw_shadow_ellipse(img, 15.5, 29.0, 10.2, 1.9)

    # 2. Low red ceramic crock body
    red = PAL["red"]
    kuro = PAL["kuro"]

    crock_mask = set()
    for y in range(18, 30):
        for x in range(4, 28):
            if y <= 26:
                hw = 10.6 - 0.11 * ((y - 22.5) ** 2)
                if abs(x - 15.5) <= hw:
                    crock_mask.add((x, y))
            if y >= 25:
                if ((x - 15.5) / 10.0) ** 2 + ((y - 26.4) / 3.1) ** 2 <= 1.0:
                    crock_mask.add((x, y))

    crock_mask = clean_mask(crock_mask, w, h)

    for x, y in crock_mask:
        if is_outline_px(crock_mask, x, y, w, h):
            put_px(img, x, y, red[0])
            continue
        u = (x - 15.5) / 10.2
        if u < -0.78:
            idx = 2
        elif u < -0.34:
            idx = 4
        elif u < 0.16:
            idx = 3
        elif u < 0.56:
            idx = 2
        else:
            idx = 1

        # Glaze specular highlight on top-left belly
        if -0.62 <= u <= -0.44 and 22 <= y <= 25:
            idx = 5

        # Curved 3/4 decorative potter's groove
        y_groove = round(24.3 + 0.9 * math.sqrt(max(0.0, 1.0 - u * u)))
        if y == y_groove:
            idx = max(1, idx - 1)
        elif y == y_groove + 1 and u < 0.28:
            idx = min(5, idx + 1)

        # Overhang shadow beneath the dark glazed rim & bottom turn
        y_rim_bot = 18.0 + 3.2 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 10.8) ** 2))
        if y <= round(y_rim_bot) + 1 or y >= 28:
            idx = max(1, idx - 1)

        put_px(img, x, y, red[idx])

    # 3. Back half of dark glazed rim & dark pickle brine interior
    rim_mask = set()
    for y in range(14, 23):
        for x in range(4, 28):
            if ((x - 15.5) / 10.8) ** 2 + ((y - 18.0) / 3.2) ** 2 <= 1.0:
                rim_mask.add((x, y))
    rim_mask = clean_mask(rim_mask, w, h)

    for x, y in rim_mask:
        in_inner = ((x - 15.5) / 8.3) ** 2 + ((y - 18.2) / 1.85) ** 2 <= 1.0
        if is_outline_px(rim_mask, x, y, w, h):
            put_px(img, x, y, kuro[0])
        elif in_inner:
            put_px(img, x, y, red[0] if (x + y) % 3 == 0 else kuro[0])
        else:
            if x < 15 and y <= 17:
                col = kuro[5] if (8 <= x <= 11 and y == 16) else kuro[3]
            elif x < 18:
                col = kuro[2]
            else:
                col = kuro[1]
            put_px(img, x, y, col)
    put_px(img, 9, 16, kuro[7])

    # 4. Three long white radishes leaning in a fan + broad green tops breaking silhouette
    # Left radish leaves + root
    draw_radish_leaf(img, 6.8, 9.6, 1.8, 6.2, 1.1, 2.5)
    draw_radish_leaf(img, 7.4, 9.4, 9.2, 4.2, 1.0, 1.9)
    draw_white_radish(img, 6.8, 9.6, 11.8, 19.8, 2.3, 1.9)
    draw_radish_leaf(img, 6.8, 9.2, 4.5, 2.5, 1.2, 2.7)

    # Right radish leaves + root
    draw_radish_leaf(img, 24.2, 10.0, 29.2, 6.8, 1.1, 2.5)
    draw_radish_leaf(img, 23.6, 9.8, 21.5, 4.5, 1.0, 1.9)
    draw_white_radish(img, 24.2, 10.0, 19.2, 19.8, 2.3, 1.9)
    draw_radish_leaf(img, 24.2, 9.6, 26.5, 2.8, 1.2, 2.7)

    # Center radish leaves + root (front-center of the 3-radish fan)
    draw_radish_leaf(img, 14.8, 7.8, 11.2, 2.5, 1.1, 2.4)
    draw_radish_leaf(img, 15.8, 7.8, 19.5, 2.8, 1.1, 2.4)
    draw_white_radish(img, 15.3, 8.0, 15.5, 20.2, 2.5, 2.1)
    draw_radish_leaf(img, 15.3, 7.6, 15.2, 2.2, 1.2, 2.6)

    # 5. Front lip of the dark glazed rim overlapping the radish bases
    front_rim = set()
    for x, y in rim_mask:
        in_inner = ((x - 15.5) / 8.3) ** 2 + ((y - 18.2) / 1.85) ** 2 <= 1.0
        if not in_inner and (y >= 19 or (y >= 18 and abs(x - 15.5) >= 8.2)):
            front_rim.add((x, y))

    for x, y in front_rim:
        top_edge = (x, y - 1) not in front_rim
        bot_edge = (x, y + 1) not in front_rim
        side_edge = (x - 1, y) not in rim_mask or (x + 1, y) not in rim_mask
        if top_edge or bot_edge or side_edge:
            put_px(img, x, y, kuro[0])
        else:
            if 10 <= x <= 12:
                col = kuro[7] if x == 11 else kuro[5]
            elif 7 <= x <= 16:
                col = kuro[3]
            elif x <= 21:
                col = kuro[2]
            else:
                col = kuro[1]
            put_px(img, x, y, col)

    return img


def build_brewers_yeast_crock():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Soft opaque contact shadows under tall crock & folded starter tongue
    draw_shadow_ellipse(img, 12.0, 29.0, 7.6, 1.9)
    draw_shadow_ellipse(img, 23.0, 29.0, 7.0, 2.0)

    yellow = PAL["yellow"]
    cream = PAL["cream"]

    # 2. Left stoneware lug handle on tall ochre crock
    handle_pts = {
        (2, 15), (2, 16), (2, 17),
        (3, 14), (3, 15), (3, 16), (3, 17), (3, 18),
        (4, 14), (4, 15), (4, 16), (4, 17), (4, 18),
    }
    for x, y in handle_pts:
        if is_outline_px(handle_pts, x, y, w, h):
            put_px(img, x, y, yellow[0])
        elif y == 15:
            put_px(img, x, y, yellow[4])
        elif y == 16:
            put_px(img, x, y, yellow[3])
        else:
            put_px(img, x, y, yellow[1])

    # 3. Tall ochre crock body
    crock_mask = set()
    for y in range(9, 30):
        for x in range(4, 21):
            # Rolled upper collar
            if 9 <= y <= 13:
                if abs(x - 12.0) <= 8.0 and (y >= 11 or ((x - 12.0) / 8.0) ** 2 + ((y - 11.0) / 2.2) ** 2 <= 1.0):
                    crock_mask.add((x, y))
            # Neck groove
            elif y == 14:
                if abs(x - 12.0) <= 7.1:
                    crock_mask.add((x, y))
            # Tall barrel wall
            elif 15 <= y <= 26:
                hw = 7.9 - 0.03 * ((y - 20.0) ** 2)
                if abs(x - 12.0) <= hw:
                    crock_mask.add((x, y))
            # Curved 3/4 base
            if y >= 25:
                if ((x - 12.0) / 7.5) ** 2 + ((y - 26.6) / 2.8) ** 2 <= 1.0:
                    crock_mask.add((x, y))

    crock_mask = clean_mask(crock_mask, w, h)

    for x, y in crock_mask:
        if is_outline_px(crock_mask, x, y, w, h):
            put_px(img, x, y, yellow[0])
            continue

        u = (x - 12.0) / 7.5
        if u < -0.78:
            idx = 2
        elif u < -0.32:
            idx = 4
        elif u < 0.16:
            idx = 3
        elif u < 0.54:
            idx = 2
        else:
            idx = 1

        # Ceramic glaze specular streaks on rim collar and left shoulder
        if -0.62 <= u <= -0.40 and (y in (11, 12) or 16 <= y <= 20):
            idx = 5

        # Under-collar groove & wheel-thrown stoneware rings
        y_collar = round(13.0 + 0.8 * math.sqrt(max(0.0, 1.0 - u * u)))
        y_ring1 = round(18.5 + 0.8 * math.sqrt(max(0.0, 1.0 - u * u)))
        y_ring2 = round(23.5 + 0.8 * math.sqrt(max(0.0, 1.0 - u * u)))
        if y == y_collar:
            idx = max(0, idx - 2)
        elif y == y_ring1 or y == y_ring2:
            idx = max(1, idx - 1)
        elif (y == y_ring1 + 1 or y == y_ring2 + 1) and u < 0.25:
            idx = min(4, idx + 1)

        # Cast shadow from the heavy starter overflow along right flank & base turn
        if (x >= 14 and y >= 11) or y >= 28:
            idx = 1 if x == 14 or y == 28 else 0

        put_px(img, x, y, yellow[idx])

    # 4A. Single thick folded tongue of starter resting on the ground
    tongue_mask = set()
    p0x, p0y = 19.0, 25.2
    p1x, p1y = 26.2, 27.0
    tdx, tdy = p1x - p0x, p1y - p0y
    tlen = math.hypot(tdx, tdy)
    tux, tuy = tdx / tlen, tdy / tlen

    for y in range(22, 31):
        for x in range(15, 31):
            proj = (x - p0x) * tux + (y - p0y) * tuy
            t = max(0.0, min(1.0, proj / tlen))
            cx = p0x + tux * t * tlen
            cy = p0y + tuy * t * tlen
            rx_loc = 3.4 - 0.1 * t
            ry_loc = 2.45 - 0.1 * t
            if ((x - cx) / rx_loc) ** 2 + ((y - cy) / ry_loc) ** 2 <= 1.0:
                tongue_mask.add((x, y))

    tongue_mask = clean_mask(tongue_mask, w, h)

    for x, y in tongue_mask:
        if is_outline_px(tongue_mask, x, y, w, h):
            put_px(img, x, y, cream[0])
            continue
        t = max(0.0, min(1.0, (x - 19.0) / 7.2))
        y_mid = 25.2 + 1.8 * t
        vy = y - y_mid
        if x <= 23 and y <= 25:
            col = cream[2]
        elif vy < -0.45:
            col = cream[6] if (25 <= x <= 26 and y == 26) else cream[5]
        elif vy < 0.65:
            col = cream[4]
        elif vy < 1.35:
            col = cream[3]
        else:
            col = cream[2] if x < 26 else cream[1]
        put_px(img, x, y, col)

    # 4B. Risen cream dome + heavy right-side bulge folding onto the ground tongue
    def y_rim_front(x):
        return 10.6 + 1.55 * math.sqrt(max(0.0, 1.0 - ((x - 12.0) / 8.2) ** 2))

    dome_bulge_mask = set()
    for y in range(1, 25):
        for x in range(3, 26):
            # Top risen dome filling crock mouth
            if x <= 21 and y <= 12:
                dx = (x - 12.5) / 8.4
                dy = (y - 8.2) / (6.3 if y < 8.2 else 4.3)
                if (abs(dx) ** 2.1 + abs(dy) ** 2.1) <= 1.0:
                    if x > 15 or y <= y_rim_front(x):
                        dome_bulge_mask.add((x, y))
            # Right-side overflow swell & descending thick column down to fold at y=24
            if (((x - 18.2) / 5.4) ** 2 + ((y - 9.8) / 4.6) ** 2 <= 1.0) and y >= 5:
                dome_bulge_mask.add((x, y))
            if ((x - 19.6) / 4.5) ** 2 + ((y - 15.2) / 5.3) ** 2 <= 1.0:
                dome_bulge_mask.add((x, y))
            if (((x - 19.5) / 3.8) ** 2 + ((y - 21.3) / 3.4) ** 2 <= 1.0) and y <= 24:
                dome_bulge_mask.add((x, y))

    dome_bulge_mask = clean_mask(dome_bulge_mask, w, h)

    row_spans = {}
    for y in range(1, 25):
        xs = [x for x in range(w) if (x, y) in dome_bulge_mask and not is_outline_px(dome_bulge_mask, x, y, w, h)]
        if xs:
            row_spans[y] = (min(xs), max(xs))

    for x, y in dome_bulge_mask:
        if is_outline_px(dome_bulge_mask, x, y, w, h):
            # Soften the inner left part of the fold tuck so dome+bulge+tongue read as one continuous folded dough mass
            if y == 24 and 18 <= x <= 20 and (x, y + 1) in tongue_mask:
                put_px(img, x, y, cream[1])
            else:
                put_px(img, x, y, cream[0])
            continue

        # Main risen dome vs overflowing right-side bulge
        if y <= 12 and x <= 17:
            yr = round(y_rim_front(x))
            if x <= 14 and y >= yr - 1:
                col = cream[2]
            else:
                d = math.hypot((x - 9.4) / 4.9, (y - 5.2) / 3.3)
                if d < 0.65:
                    col = cream[6]
                elif d < 1.18:
                    col = cream[5]
                elif d < 1.68:
                    col = cream[4]
                else:
                    col = cream[3]
        else:
            xl, xr = row_spans.get(y, (16, 23))
            ub = (x - xl) / max(1.0, float(xr - xl))
            if y >= 23:
                col = cream[3] if ub < 0.5 else cream[2]
            elif ub < 0.26:
                col = cream[6] if (9 <= y <= 13) else cream[5]
            elif ub < 0.58:
                col = cream[4]
            elif ub < 0.84:
                col = cream[3]
            else:
                col = cream[2] if y < 19 else cream[1]

        put_px(img, x, y, col)

    # Secondary viscous dough compression fold & fermentation bubble dimples
    for fx, fy, fcol in (
        (19, 17, cream[2]), (20, 17, cream[2]), (21, 17, cream[1]),
        (18, 16, cream[5]), (19, 16, cream[5]),
    ):
        if (fx, fy) in dome_bulge_mask and not is_outline_px(dome_bulge_mask, fx, fy, w, h):
            put_px(img, fx, fy, fcol)

    bubbles = [(8, 6), (13, 4), (11, 9), (16, 7), (18, 12)]
    for bx, by in bubbles:
        if (bx, by) in dome_bulge_mask and (bx, by + 1) in dome_bulge_mask:
            if not is_outline_px(dome_bulge_mask, bx, by, w, h) and not is_outline_px(dome_bulge_mask, bx, by + 1, w, h):
                put_px(img, bx, by, cream[2])
                put_px(img, bx, by + 1, cream[6])

    if (24, 26) in tongue_mask and not is_outline_px(tongue_mask, 24, 26, w, h):
        put_px(img, 24, 26, cream[3])

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite contains no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    random.seed(1337)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-cherry-turnover-bolster", (32, 16), build_cherry_turnover_bolster()),
        ("fa-radish-pickle-display", (32, 32), build_radish_pickle_display()),
        ("fa-brewers-yeast-crock", (32, 32), build_brewers_yeast_crock()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()