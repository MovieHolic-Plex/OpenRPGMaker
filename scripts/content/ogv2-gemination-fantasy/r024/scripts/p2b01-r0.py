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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PALETTE = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for cols in PALETTE.values() for rgb in cols}


def C(ramp, idx):
    r, g, b = PALETTE[ramp][idx]
    return (r, g, b, 255)


def set_px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def fill_ellipse_shadow(img, cx, cy, rx, ry, inner_col, outer_col):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.55:
                img.putpixel((x, y), inner_col)
            elif d <= 1.0:
                img.putpixel((x, y), outer_col)


def draw_caravan_water_canteen():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Opaque soft contact shadow under cradle feet
    fill_ellipse_shadow(img, 15.5, 29.0, 11.2, 1.9, C("soil", 0), C("soil", 1))

    # 2. Unified ochre ceramic mask: flattened flask drum + two thick loop handles + neck shaft
    clay_mask = set()
    for y in range(4, 27):
        for x in range(3, 29):
            # Flattened pilgrim flask main ochre body (showing thick 3/4 top shoulder arch)
            in_body = ((x - 15.5) / 11.6) ** 2 + ((y - 16.8) / 9.8) ** 2 <= 1.0
            # Two thick loop handles arching between neck and upper shoulders
            in_left_handle = (y <= 13) and (((x - 8.5) / 5.6) ** 2 + ((y - 8.5) / 4.8) ** 2 <= 1.0)
            in_right_handle = (y <= 13) and (((x - 22.5) / 5.6) ** 2 + ((y - 8.5) / 4.8) ** 2 <= 1.0)
            # Short neck shaft
            in_neck_shaft = (12 <= x <= 19) and (5 <= y <= 9)
            if in_body or in_left_handle or in_right_handle or in_neck_shaft:
                clay_mask.add((x, y))

    # Punch clear eyelet holes through the two thick loop handles
    for hy in range(7, 10):
        for hx in (7, 8):
            clay_mask.discard((hx, hy))
        for hx in (23, 24):
            clay_mask.discard((hx, hy))

    # Render ochre clay body & handles with material outline and 3/4 top-left lighting
    for (x, y) in clay_mask:
        is_border = any(
            (x + dx, y + dy) not in clay_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            set_px(img, x, y, C("orange", 0))
        else:
            # Top-left lit 3/4 shoulder plane and handle arches
            light_dist = math.hypot((x - 10.0) / 13.0, (y - 8.0) / 11.0)
            if y <= 11 and x <= 15 and light_dist < 0.42:
                col = C("yellow", 4) if (x + y) % 3 == 0 else C("orange", 5)
            elif light_dist < 0.62 or (y <= 10 and x <= 21):
                col = C("orange", 4)
            elif light_dist < 0.92:
                col = C("orange", 3)
            elif light_dist < 1.22:
                col = C("orange", 2)
            else:
                col = C("orange", 1)
            set_px(img, x, y, col)

    # Subtle 3/4 neck-to-shoulder collar crease
    for x in range(13, 19):
        set_px(img, x, 9, C("orange", 2) if x < 16 else C("orange", 1))
    # Highlight ridge along front-top ochre shoulder brow before it drops into the belly
    for x in range(8, 23):
        ry = int(round(10.5 - 1.2 * math.cos((x - 15.5) / 9.0)))
        if (x, ry) in clay_mask:
            set_px(img, x, ry, C("orange", 5) if x < 17 else C("orange", 4))

    # 3. Blue glazed belly on front cushion face of flask
    belly_mask = set()
    for y in range(11, 26):
        for x in range(6, 26):
            if ((x - 15.5) / 9.5) ** 2 + ((y - 18.2) / 7.1) ** 2 <= 1.0:
                belly_mask.add((x, y))

    for (x, y) in belly_mask:
        is_edge = any(
            (x + dx, y + dy) not in belly_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            # Dark cobalt glaze rim (slightly lighter along upper-left glaze lip)
            if y <= 13 and x <= 17:
                set_px(img, x, y, C("blue", 2))
            elif y <= 15 and x <= 19:
                set_px(img, x, y, C("blue", 1))
            else:
                set_px(img, x, y, C("blue", 0))
        else:
            gd = math.hypot((x - 12.0) / 11.5, (y - 14.8) / 9.5)
            ring_r = math.hypot((x - 15.5) / 1.1, (y - 18.2))
            if gd < 0.17:
                idx = 5
            elif gd < 0.38:
                idx = 4
            elif gd < 0.65:
                idx = 3
            elif gd < 0.90:
                idx = 2
            else:
                idx = 1

            # Moulded concentric medallion ring on the glazed belly
            if 4.1 <= ring_r <= 4.9:
                if x + y < 33:
                    idx = min(5, idx + 1)
                else:
                    idx = max(1, idx - 1)
            set_px(img, x, y, C("blue", idx))

    # Crisp ceramic glaze specular highlight on upper-left swell
    set_px(img, 11, 14, C("coolwhite", 5))
    set_px(img, 12, 14, C("coolwhite", 5))
    set_px(img, 11, 15, C("blue", 5))
    # Small central glazed medallion accent
    draw.rectangle([15, 18, 16, 18], fill=C("blue", 5))
    set_px(img, 16, 19, C("blue", 1))

    # 4. Open neck rim in 3/4 top-down perspective (between the two loop handles)
    # Back outline of flared mouth
    for x in range(13, 19):
        set_px(img, x, 1, C("orange", 0))
    # Upper back ochre rim lip
    set_px(img, 12, 2, C("orange", 0))
    set_px(img, 19, 2, C("orange", 0))
    for x in range(13, 16):
        set_px(img, x, 2, C("orange", 5))
    for x in range(16, 19):
        set_px(img, x, 2, C("orange", 4))

    # Open dark throat interior (y=3..4)
    for y in (3, 4):
        set_px(img, 11, y, C("orange", 0))
        set_px(img, 20, y, C("orange", 0))
        set_px(img, 12, y, C("orange", 5) if y == 3 else C("orange", 4))
        set_px(img, 19, y, C("orange", 3))
    for x in range(13, 17):
        set_px(img, x, 3, C("ink", 0))
    for x in (17, 18):
        set_px(img, x, 3, C("orange", 0))
    for x in range(13, 16):
        set_px(img, x, 4, C("ink", 0))
    for x in (16, 17):
        set_px(img, x, 4, C("orange", 0))
    set_px(img, 18, 4, C("orange", 2))

    # Front lip of 3/4 elliptical rim (y=5) and under-lip shadow (y=6)
    set_px(img, 12, 5, C("orange", 0))
    set_px(img, 19, 5, C("orange", 0))
    for x in (13, 14):
        set_px(img, x, 5, C("orange", 5))
    for x in (15, 16):
        set_px(img, x, 5, C("orange", 4))
    for x in (17, 18):
        set_px(img, x, 5, C("orange", 3))
    for x in range(13, 19):
        set_px(img, x, 6, C("orange", 3) if x < 15 else (C("orange", 2) if x < 17 else C("orange", 1)))

    # 5. Stitched leather foot cradle cupping the lower flask belly
    cradle_mask = set()
    top_lip_y = {}
    for x in range(4, 28):
        nx = (x - 15.5) / 11.5
        ty = int(round(21.0 + 2.6 * max(0.0, 1.0 - nx * nx)))
        top_lip_y[x] = ty
        # Two splayed sturdy feet at x=4..12 and x=19..27; center arch lifts at x=13..18
        if 13 <= x <= 18:
            by = 27
        elif x in (4, 27):
            by = 27
        else:
            by = 28
        for y in range(ty, by + 1):
            cradle_mask.add((x, y))

    for (x, y) in cradle_mask:
        ty = top_lip_y[x]
        is_outer = any(
            (x + dx, y + dy) not in cradle_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if y == ty:
            set_px(img, x, y, C("wood", 0))
        elif is_outer:
            set_px(img, x, y, C("darkwood", 0))
        elif y == ty + 1:
            # 3/4 top bevel of thick leather cradle lip catching top-left light
            if x < 14:
                set_px(img, x, y, C("cedar", 5))
            elif x < 20:
                set_px(img, x, y, C("wood", 6))
            else:
                set_px(img, x, y, C("wood", 5))
        else:
            if x < 11:
                set_px(img, x, y, C("wood", 4) if y < 27 else C("wood", 3))
            elif x < 19:
                set_px(img, x, y, C("wood", 3))
            elif x < 23:
                set_px(img, x, y, C("wood", 2))
            else:
                set_px(img, x, y, C("wood", 1))

    # Central vertical leather strap seam, stitching & brass cradle rivets
    for y in (24, 25, 26):
        set_px(img, 14, y, C("wood", 1))
        set_px(img, 17, y, C("wood", 1))
    set_px(img, 15, 25, C("cedar", 6))
    set_px(img, 16, 26, C("cedar", 5))
    set_px(img, 8, 25, C("yellow", 5))
    set_px(img, 23, 25, C("yellow", 3))

    return img


def draw_wind_carved_crescent_dune():
    w, h = 48, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # Tapered horn tips at x=1,2 and x=45,46 + main crescent span x=3..44
    for x in range(1, 47):
        if x in (1, 46):
            set_px(img, x, 13, C("yellow", 0))
            set_px(img, x, 14, C("cha", 1))
            continue
        if x in (2, 45):
            set_px(img, x, 12, C("yellow", 0))
            set_px(img, x, 13, C("yellow", 4) if x == 2 else C("yellow", 2))
            set_px(img, x, 14, C("cha", 1))
            continue

        u = abs(x - 23.5) / 22.5
        y_top = int(round(1.0 + 10.6 * (u ** 2.35)))
        y_crest = int(round(6.0 + 6.4 * (u ** 1.85)))
        y_inner = int(round(10.0 + 3.2 * min(1.0, (u / 0.82) ** 1.45)))

        y_inner = min(13, y_inner)
        if y_crest >= y_inner:
            y_crest = y_inner - 1
        if y_top >= y_crest:
            y_top = y_crest - 1

        # Outer windward sand edge outline
        set_px(img, x, y_top, C("yellow", 0))

        # 3/4 Top windward plane (y_top+1 .. y_crest-1) with wind-carved sand ripples
        for y in range(y_top + 1, y_crest):
            # Normalized progress from outer ground edge up toward the crest
            denom = max(1, y_crest - y_top)
            t = (y - y_top) / denom
            # Top-left light gradient across the crescent width
            if x < 18:
                base_idx = 4 if t > 0.30 else 3
            elif x < 30:
                base_idx = 4 if t > 0.35 else 3
            elif x < 38:
                base_idx = 3 if t > 0.35 else 2
            else:
                base_idx = 2

            # Subtle diagonal wind-carved ripples sweeping across the top slope
            ripple = int(round(x * 0.42 + y * 1.15)) % 4
            if ripple == 0 and y < y_crest - 1 and x < 35:
                col = C("yellow", min(5, base_idx + 1))
            elif ripple == 2 and y > y_top + 1:
                col = C("orange", 4) if base_idx >= 3 else C("yellow", max(1, base_idx - 1))
            else:
                col = C("yellow", base_idx)
            set_px(img, x, y, col)

        # Sharp golden crest line arching from horn to horn
        if 12 <= x <= 23:
            crest_col = C("cream", 6) if x % 2 == 0 else C("yellow", 5)
        elif x < 32:
            crest_col = C("yellow", 5)
        elif x < 40:
            crest_col = C("yellow", 4)
        else:
            crest_col = C("yellow", 3)
        set_px(img, x, y_crest, crest_col)

        # Steep shaded inner slip-face curving around the open front hollow
        for y in range(y_crest + 1, y_inner):
            if y == y_crest + 1:
                # Crisp core shadow directly beneath the overhanging sharp crest
                col = C("yellow", 1) if x < 32 else C("cha", 3)
            else:
                # Warm ochre-amber slip shadow, darker toward right and base
                grain = (x * 3 + y) % 5
                if x < 24:
                    if y == y_inner - 1:
                        col = C("yellow", 1)
                    else:
                        col = C("orange", 2) if grain != 0 else C("yellow", 2)
                elif x < 35:
                    if y == y_inner - 1:
                        col = C("cha", 2)
                    else:
                        col = C("yellow", 1) if grain < 2 else C("orange", 2)
                else:
                    col = C("orange", 1) if grain < 3 else C("cha", 2)
            set_px(img, x, y, col)

        # Inner concave base outline & 1px opaque contact shadow hugging the hollow edge
        set_px(img, x, y_inner, C("yellow", 0))
        if y_inner + 1 < h:
            set_px(img, x, y_inner + 1, C("cha", 1) if x >= 24 else C("soil", 0))

    return img


def add_capsule_to_mask(mask, x0, y0, r0, x1, y1, r1, w, h):
    steps = int(max(abs(x1 - x0), abs(y1 - y0)) * 3) + 1
    for i in range(steps + 1):
        t = i / steps
        cx = x0 + (x1 - x0) * t
        cy = y0 + (y1 - y0) * t
        r = r0 + (r1 - r0) * t
        r2 = r * r
        for y in range(max(0, int(cy - r - 1)), min(h, int(cy + r + 2))):
            for x in range(max(0, int(cx - r - 1)), min(w, int(cx + r + 2))):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    mask.add((x, y))


def stamp_fig_leaf(img, cx, cy, hi_col, mid_col, notch_col):
    # Broad 5x5 palmate 3-lobed fig leaf silhouette
    set_px(img, cx, cy - 2, notch_col)
    for dx, col in ((-2, hi_col), (-1, hi_col), (0, mid_col), (1, mid_col), (2, mid_col)):
        set_px(img, cx + dx, cy - 1, col)
    for dx, col in ((-2, mid_col), (-1, notch_col), (0, hi_col), (1, notch_col), (2, mid_col)):
        set_px(img, cx + dx, cy, col)
    for dx, col in ((-1, hi_col), (0, hi_col), (1, mid_col)):
        set_px(img, cx + dx, cy + 1, col)
    set_px(img, cx, cy + 2, mid_col)


def draw_purple_fig(img, cx, cy):
    # Tiny green stem attaching fruit to lower branch
    set_px(img, cx, cy - 2, C("foliage", 4))
    # Narrow fig neck
    set_px(img, cx - 1, cy - 1, C("rooftile", 0))
    set_px(img, cx, cy - 1, C("pink", 2))
    set_px(img, cx + 1, cy - 1, C("ink", 0))
    # Plump rounded purple belly with top-left waxy highlight
    set_px(img, cx - 1, cy, C("rooftile", 0))
    set_px(img, cx, cy, C("pink", 3))
    set_px(img, cx + 1, cy, C("pink", 2))
    set_px(img, cx + 2, cy, C("ink", 0))

    set_px(img, cx - 1, cy + 1, C("rooftile", 0))
    set_px(img, cx, cy + 1, C("pink", 1))
    set_px(img, cx + 1, cy + 1, C("rooftile", 1))
    set_px(img, cx + 2, cy + 1, C("ink", 0))
    # Bottom outline tip
    set_px(img, cx, cy + 2, C("ink", 0))
    set_px(img, cx + 1, cy + 2, C("ink", 0))


def build_lobed_canopy_mass(cx, cy, rx, ry, w, h):
    mass = set()
    # Base dome + scalloped ring of broad lobed leaf clusters around perimeter
    lobes = []
    num_lobes = 12
    for i in range(num_lobes):
        ang = (2.0 * math.pi * i) / num_lobes
        lx = cx + math.cos(ang) * (rx - 1.4)
        ly = cy + math.sin(ang) * (ry - 1.2)
        lobes.append((lx, ly, 2.5))

    for y in range(h):
        for x in range(w):
            in_core = ((x - cx) / (rx - 0.9)) ** 2 + ((y - cy) / (ry - 0.8)) ** 2 <= 1.0
            in_lobe = any((x - lx) ** 2 + (y - ly) ** 2 <= lr * lr for lx, ly, lr in lobes)
            if in_core or in_lobe:
                mass.add((x, y))
    return mass


def render_canopy_mass(img, mass, cx, cy, rx, ry, leaf_centers):
    for (x, y) in mass:
        is_border = any(
            (x + dx, y + dy) not in mass for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            set_px(img, x, y, C("foliage", 0))
        else:
            # 3/4 top-down volume: sunlit upper 45% plane above shaded lower front skirt
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            light = -0.55 * nx - 0.85 * ny
            if ny < -0.15 and light > 0.28:
                col = C("foliage", 6) if (x + y) % 3 == 0 else C("foliage", 5)
            elif ny < 0.15 and light > -0.10:
                col = C("foliage", 4)
            elif light > -0.42:
                col = C("foliage", 3)
            elif light > -0.72:
                col = C("foliage", 2)
            else:
                col = C("foliage", 1)
            set_px(img, x, y, col)

    # Layer explicit broad 3-lobed palmate fig leaves across top and front planes
    for (lx, ly, tier) in leaf_centers:
        if tier == "bright":
            stamp_fig_leaf(img, lx, ly, C("foliage", 6), C("foliage", 5), C("foliage", 3))
        elif tier == "mid":
            stamp_fig_leaf(img, lx, ly, C("foliage", 5), C("foliage", 4), C("foliage", 2))
        else:
            stamp_fig_leaf(img, lx, ly, C("foliage", 4), C("foliage", 3), C("foliage", 1))

    # Restore crisp dark foliage outline around perimeter so leaf stamps stay cleanly contained
    for (x, y) in mass:
        if any((x + dx, y + dy) not in mass for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
            set_px(img, x, y, C("foliage", 0))


def draw_desert_fig_tree():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Opaque ground contact shadow under roots and squat wide crown
    fill_ellipse_shadow(img, 15.5, 44.0, 11.2, 2.3, C("soil", 0), C("soil", 1))

    # 2. Squat forked trunk, spreading surface roots, and lower branches
    bark_mask = set()
    # Stout squat trunk
    add_capsule_to_mask(bark_mask, 15.5, 41.5, 3.5, 15.5, 33.5, 3.2, w, h)
    # Spreading gnarled roots
    add_capsule_to_mask(bark_mask, 13.5, 41.0, 2.2, 8.0, 43.5, 1.1, w, h)
    add_capsule_to_mask(bark_mask, 15.5, 41.5, 2.0, 16.0, 44.2, 1.1, w, h)
    add_capsule_to_mask(bark_mask, 17.5, 41.0, 2.2, 23.0, 43.5, 1.1, w, h)
    # Three low-forked spreading limbs supporting the three canopy masses
    add_capsule_to_mask(bark_mask, 14.2, 34.0, 2.6, 9.0, 29.5, 2.0, w, h)
    add_capsule_to_mask(bark_mask, 9.0, 29.5, 2.0, 4.8, 26.2, 1.4, w, h)
    add_capsule_to_mask(bark_mask, 16.8, 34.0, 2.6, 22.0, 30.2, 2.0, w, h)
    add_capsule_to_mask(bark_mask, 22.0, 30.2, 2.0, 26.5, 27.2, 1.4, w, h)
    add_capsule_to_mask(bark_mask, 15.5, 33.0, 2.2, 15.2, 21.0, 1.6, w, h)

    for (x, y) in bark_mask:
        is_outline = any(
            (x + dx, y + dy) not in bark_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outline:
            set_px(img, x, y, C("wood", 0))
        else:
            top_exposed = (x, y - 1) not in bark_mask or (x, y - 2) not in bark_mask
            left_exposed = (x - 1, y) not in bark_mask or (x - 2, y) not in bark_mask
            under_canopy = y <= 29

            if under_canopy:
                col = C("wood", 3) if left_exposed else (C("wood", 2) if x < 18 else C("wood", 1))
            elif (top_exposed and x <= 20) or (left_exposed and x <= 15):
                col = C("cedar", 5) if y < 42 else C("wood", 6)
            elif x <= 16:
                col = C("wood", 5) if (x + y) % 4 != 0 else C("wood", 4)
            elif x <= 19:
                col = C("wood", 3) if (x + y) % 3 != 0 else C("wood", 2)
            else:
                col = C("wood", 2) if top_exposed else C("wood", 1)
            set_px(img, x, y, col)

    # Gnarled Y-fork bark crease in center of trunk
    for cy in range(33, 38):
        set_px(img, 15, cy, C("wood", 2))
        set_px(img, 16, cy + 1, C("wood", 1))

    # 3. Three distinct 3/4 masses of broad lobed fig leaves (back-to-front)
    # Mass 1: Upper-center crown mass
    mass_top = build_lobed_canopy_mass(15.5, 10.2, 10.4, 7.6, w, h)
    render_canopy_mass(
        img,
        mass_top,
        15.5,
        10.2,
        10.4,
        7.6,
        [
            (11, 7, "bright"),
            (16, 6, "bright"),
            (20, 8, "mid"),
            (9, 11, "mid"),
            (15, 11, "mid"),
            (21, 12, "shade"),
            (13, 14, "shade"),
        ],
    )

    # Mass 2: Lower-left spreading mass
    mass_left = build_lobed_canopy_mass(8.0, 20.5, 7.1, 6.4, w, h)
    render_canopy_mass(
        img,
        mass_left,
        8.0,
        20.5,
        7.1,
        6.4,
        [
            (5, 17, "bright"),
            (9, 17, "bright"),
            (4, 21, "mid"),
            (8, 21, "mid"),
            (12, 21, "shade"),
            (7, 24, "shade"),
        ],
    )

    # Mass 3: Lower-right spreading mass
    mass_right = build_lobed_canopy_mass(23.5, 21.2, 7.1, 6.4, w, h)
    render_canopy_mass(
        img,
        mass_right,
        23.5,
        21.2,
        7.1,
        6.4,
        [
            (20, 18, "bright"),
            (24, 18, "mid"),
            (19, 22, "mid"),
            (24, 22, "shade"),
            (27, 22, "shade"),
            (22, 25, "shade"),
        ],
    )

    # 4. Plump purple figs tucked along the lower branches beneath the three leaf masses
    fig_positions = [
        (4, 26),
        (8, 27),
        (11, 26),
        (15, 24),
        (19, 27),
        (23, 28),
        (26, 27),
    ]
    for fx, fy in fig_positions:
        draw_purple_fig(img, fx, fy)
        # Overlap a 1px lower leaf tip on top of the stem so fruit sits tucked under leaves
        set_px(img, fx, fy - 2, C("foliage", 3) if fx < 18 else C("foliage", 2))

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(
                f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
            )


def main():
    random.seed(16034)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-caravan-water-canteen", (32, 32), draw_caravan_water_canteen()),
        ("fa-wind-carved-crescent-dune", (48, 16), draw_wind_carved_crescent_dune()),
        ("fa-desert-fig-tree", (32, 48), draw_desert_fig_tree()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()