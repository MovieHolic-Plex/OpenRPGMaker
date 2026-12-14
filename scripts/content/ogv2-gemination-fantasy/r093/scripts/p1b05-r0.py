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
    (c[0], c[1], c[2])
    for ramp in PAL.values()
    for c in ramp
}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def fill_ellipse_mask(cx, cy, rx, ry, w, h):
    pts = set()
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                pts.add((x, y))
    return pts


def is_border(pt, region):
    x, y = pt
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in region:
            return True
    return False


def draw_stout_branch(img, x0, x1, y_top, ramp, connect_left=False, connect_right=False):
    # 5px thick stout branch in 3/4 view (top plane y_top+1..y_top+2, front face y_top+3)
    for x in range(x0, x1 + 1):
        left_cap = (x == x0) and not connect_left
        right_cap = (x == x1) and not connect_right
        if left_cap or right_cap:
            for dy in (1, 2, 3):
                put_px(img, x, y_top + dy, ramp[0])
            continue
        put_px(img, x, y_top, ramp[0])
        # 3/4 visible top surface of branch
        top_col = ramp[6] if (x - x0) % 5 != 3 else ramp[5]
        if not connect_right and x >= x1 - 2:
            top_col = ramp[5]
        put_px(img, x, y_top + 1, top_col)
        mid_col = ramp[5] if x < (x0 + x1) // 2 + 2 else ramp[4]
        put_px(img, x, y_top + 2, mid_col)
        # Shaded lower-front face
        bot_col = ramp[3] if x < (x0 + x1) // 2 else ramp[2]
        put_px(img, x, y_top + 3, bot_col)
        put_px(img, x, y_top + 4, ramp[0])

    # Add 3/4 end-cap detail on free ends
    if not connect_left:
        put_px(img, x0 + 1, y_top + 1, ramp[6])
        put_px(img, x0 + 1, y_top + 2, ramp[5])
        put_px(img, x0 + 1, y_top + 3, ramp[4])
    if not connect_right:
        put_px(img, x1 - 1, y_top + 1, ramp[4])
        put_px(img, x1 - 1, y_top + 2, ramp[3])
        put_px(img, x1 - 1, y_top + 3, ramp[2])


def draw_folded_silk(img, x0, x1, y_branch_top, y_tip, silk, hem):
    xc = (x0 + x1) // 2
    half_w = (x1 - x0) // 2

    def y_bot_at(x):
        dx = abs(x - xc)
        if half_w <= 4:
            return y_tip - dx
        return y_tip - ((dx * 4 + 3) // 6)

    # Back layer of the folded silk peeking behind the V-hem sides for 3D folded depth
    y_side_bot = y_bot_at(x0)
    for x in range(x0 + 1, x1):
        yb = y_bot_at(x)
        back_hang = min(y_tip - 2, y_side_bot + 2)
        for y in range(yb + 1, back_hang + 1):
            if x == x0 + 1 or x == x1 - 1 or y == back_hang:
                put_px(img, x, y, silk[0])
            else:
                put_px(img, x, y, silk[1])

    # Top 3/4 plane of the folded silk curving up and over the stout branch
    y_top_back = y_branch_top - 1
    y_rollover = y_branch_top + 4
    for x in range(x0, x1 + 1):
        is_edge = (x == x0) or (x == x1)
        # Back rounded edge over branch
        if not is_edge:
            put_px(img, x, y_top_back, silk[0])
        for y in range(y_branch_top, y_rollover + 1):
            if is_edge:
                put_px(img, x, y, silk[0])
                continue
            rel = x - x0
            # Soft lengthwise fold crease across the top plane
            if y == y_branch_top:
                c = silk[4] if x <= xc else silk[3]
            elif y < y_rollover:
                if rel in (half_w - 1, half_w + 2):
                    c = silk[4]
                elif x <= xc + 1:
                    c = silk[5]
                else:
                    c = silk[4]
            else:
                # Front rollover crest catching top-left light
                c = silk[5] if x <= xc else silk[4]
            put_px(img, x, y, c)

    # Front vertical hanging silk drape + contrasting pointed V-hem facing forward
    for x in range(x0, x1 + 1):
        is_edge = (x == x0) or (x == x1)
        yb = y_bot_at(x)
        yh_top = yb - 3

        # Silk drape body above hem
        for y in range(y_rollover + 1, yh_top):
            if is_edge:
                put_px(img, x, y, silk[0])
                continue
            dx_signed = x - xc
            # Vertical silk folds and top-left sheen
            if dx_signed in (-2, -1):
                c = silk[5] if y <= y_rollover + 3 else silk[4]
            elif dx_signed < -2:
                c = silk[4] if y < yh_top - 2 else silk[3]
            elif dx_signed == 0:
                c = silk[3]
            elif dx_signed == 1:
                c = silk[2]
            elif dx_signed == 2:
                c = silk[3] if y < yh_top - 2 else silk[2]
            else:
                c = silk[2] if y < y_rollover + 4 else silk[1]
            put_px(img, x, y, c)

        # Contrasting pointed hem band (4px tall chevron)
        for y in range(yh_top, yb + 1):
            if y == yb or is_edge:
                put_px(img, x, y, hem[0])
            elif y == yh_top:
                # Crisp decorative stitched upper border of the pointed hem
                put_px(img, x, y, hem[2] if x <= xc else hem[1])
            else:
                if x < xc:
                    c = hem[-1] if y == yh_top + 1 else hem[-2]
                elif x == xc:
                    c = hem[-1]
                else:
                    c = hem[-3] if y == yh_top + 1 else hem[-4]
                put_px(img, x, y, c)


def make_maple_sampler_rack():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    maple_wood = PAL["cedar"]
    shadow_outer = PAL["asphalt"][1]
    shadow_inner = PAL["ink"][0]

    # 1. Soft opaque contact shadow under the stand
    for x, y in fill_ellipse_mask(15.0, 44.0, 11.2, 2.5, w, h):
        put_px(img, x, y, shadow_outer)
    for x, y in fill_ellipse_mask(15.0, 44.0, 8.8, 1.7, w, h):
        put_px(img, x, y, shadow_inner)

    # 2. Pale maple stand base in 3/4 view (wide top plane + carved front rim)
    base_top = fill_ellipse_mask(15.0, 39.2, 10.2, 3.4, w, h)
    base_all = set(base_top)
    for x, y in list(base_top):
        for dy in (1, 2, 3):
            base_all.add((x, y + dy))

    for x, y in base_all:
        if is_border((x, y), base_all):
            put_px(img, x, y, maple_wood[0])
        elif (x, y) in base_top:
            # 3/4 top surface of pale maple base
            if (x, y + 1) not in base_top:
                # Front bevel highlight
                put_px(img, x, y, maple_wood[6] if x <= 15 else maple_wood[4])
            else:
                score = (x - 6) + (y - 36) * 1.4
                if score < 8.5:
                    c = maple_wood[6]
                elif score < 14.5:
                    c = maple_wood[5]
                else:
                    c = maple_wood[4]
                put_px(img, x, y, c)
        else:
            # Carved front vertical face of base
            if x < 10:
                c = maple_wood[5]
            elif x < 15:
                c = maple_wood[4]
            elif x < 19:
                c = maple_wood[3]
            else:
                c = maple_wood[2]
            put_px(img, x, y, c)

    # Carved wooden collar ring where trunk meets base top plane
    collar = fill_ellipse_mask(15.0, 38.8, 4.2, 1.6, w, h)
    for x, y in collar:
        if is_border((x, y), collar):
            put_px(img, x, y, maple_wood[3] if x >= 15 else maple_wood[4])
        else:
            put_px(img, x, y, maple_wood[6] if x <= 15 else maple_wood[5])

    # 3. Central pale maple trunk + top finial knob
    draw.rectangle([13, 3, 17, 38], fill=maple_wood[5])
    for y in range(3, 38):
        put_px(img, 13, y, maple_wood[0])
        put_px(img, 14, y, maple_wood[6] if y % 7 != 0 else maple_wood[5])
        put_px(img, 15, y, maple_wood[5] if y % 6 != 2 else maple_wood[4])
        put_px(img, 16, y, maple_wood[3] if y % 5 != 1 else maple_wood[4])
        put_px(img, 17, y, maple_wood[0])

    # Root flare blending trunk into base
    for x, c in ((12, 0), (13, 6), (14, 6), (15, 5), (16, 4), (17, 2), (18, 0)):
        put_px(img, x, 37, maple_wood[c])
    for x, c in ((12, 4), (13, 6), (14, 5), (15, 5), (16, 4), (17, 3), (18, 3)):
        put_px(img, x, 38, maple_wood[c])

    # Top 3/4 finial cap on trunk
    for x in (14, 15, 16):
        put_px(img, x, 1, maple_wood[0])
    put_px(img, 13, 2, maple_wood[0])
    put_px(img, 14, 2, maple_wood[6])
    put_px(img, 15, 2, maple_wood[6])
    put_px(img, 16, 2, maple_wood[5])
    put_px(img, 17, 2, maple_wood[0])

    # 4. Three stout branches at three distinct heights
    # Height 1 (high crossbar): y = 4..8
    draw_stout_branch(img, 5, 25, 4, maple_wood, connect_left=False, connect_right=False)
    # Smooth trunk junction behind top crossbar
    for x, c in ((14, 6), (15, 5), (16, 4)):
        put_px(img, x, 4, maple_wood[c])

    # Height 2 (mid-left stout branch): y = 18..22
    draw_stout_branch(img, 1, 13, 18, maple_wood, connect_left=False, connect_right=True)
    put_px(img, 13, 19, maple_wood[6])
    put_px(img, 13, 20, maple_wood[5])
    put_px(img, 13, 21, maple_wood[4])
    put_px(img, 12, 23, maple_wood[0])
    put_px(img, 13, 23, maple_wood[3])

    # Height 3 (lower-right stout branch): y = 23..27
    draw_stout_branch(img, 17, 29, 23, maple_wood, connect_left=True, connect_right=False)
    put_px(img, 17, 24, maple_wood[5])
    put_px(img, 17, 25, maple_wood[4])
    put_px(img, 17, 26, maple_wood[3])
    put_px(img, 17, 28, maple_wood[2])
    put_px(img, 18, 28, maple_wood[0])

    # 5. Three broad folded silk lengths with contrasting pointed hems facing forward
    # Upper silk: broad elven teal silk with golden pointed hem
    draw_folded_silk(img, 9, 21, 4, 19, PAL["teal"], PAL["yellow"])
    # Mid-left silk: broad elven sapphire silk with ivory-cream pointed hem
    draw_folded_silk(img, 3, 11, 18, 34, PAL["blue"], PAL["cream"])
    # Lower-right silk: broad elven crimson silk with golden pointed hem
    # Subtle shadow cast onto right edge of base by low-hanging pointed hem
    put_px(img, 22, 40, maple_wood[2])
    put_px(img, 23, 40, maple_wood[2])
    draw_folded_silk(img, 19, 27, 23, 39, PAL["red"], PAL["yellow"])

    return img


def draw_heart_linden_leaf(img, row_spans, cx, leaf_ramp, bright_shift=0):
    pts = set()
    for y, segs in row_spans.items():
        for x0, x1 in segs:
            for x in range(x0, x1 + 1):
                pts.add((x, y))

    max_y = max(row_spans.keys())
    min_y = min(row_spans.keys())

    # Precompute vein coordinates (central midrib + 3 pairs of arching linden lateral veins)
    vein_hi = set()
    vein_lo = set()
    for y in range(min_y + 4, max_y):
        if (cx, y) in pts:
            vein_lo.add((cx, y))
        if (cx - 1, y) in pts and y < max_y - 1:
            vein_hi.add((cx - 1, y))

    vein_roots = [min_y + 8, min_y + 12, min_y + 16]
    for ry in vein_roots:
        for step in range(1, 11):
            # Left arching vein
            lx = cx - step
            ly = ry - (step * 2) // 3
            if (lx, ly) in pts and not is_border((lx, ly), pts):
                vein_hi.add((lx, ly))
            # Right arching vein
            rx = cx + step
            ry_pt = ry - (step * 2) // 3
            if (rx, ry_pt) in pts and not is_border((rx, ry_pt), pts):
                vein_lo.add((rx, ry_pt))

    for x, y in pts:
        # Bottom edge tucked into wooden slot does not get dark leaf outline
        is_bottom_insert = (y >= max_y - 1)
        border = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in pts:
                if is_bottom_insert and ny > y:
                    continue
                border = True
                break

        if border:
            put_px(img, x, y, leaf_ramp[0])
            continue

        # 3/4 top-down curled upper leaf rim / bevel across the broad twin heart lobes
        top_dist = 0
        for d in (1, 2, 3):
            if (x, y - d) not in pts:
                top_dist = d
                break

        if top_dist in (1, 2) and y <= min_y + 7:
            if x <= cx + 2 and top_dist == 1:
                idx = 6
            elif x <= cx + 4:
                idx = 5
            else:
                idx = 4
            idx = max(1, min(6, idx + bright_shift))
            put_px(img, x, y, leaf_ramp[idx])
            continue

        # Broad leaf face directional 3/4 shading (top-left lit, right/bottom darker)
        norm_x = x - cx
        norm_y = y - min_y
        shade_val = norm_x * 0.55 + norm_y * 0.45
        if shade_val < 1.5:
            idx = 5
        elif shade_val < 6.5:
            idx = 4
        elif shade_val < 11.5:
            idx = 3
        else:
            idx = 2

        if (x, y) in vein_hi:
            idx = min(6, idx + 1)
        elif (x, y) in vein_lo:
            idx = max(1, idx - 1)

        idx = max(1, min(6, idx + bright_shift))
        put_px(img, x, y, leaf_ramp[idx])

    return pts


def make_linden_bath_screen():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    wood = PAL["cha"]
    leaf = PAL["foliage"]
    shadow_outer = PAL["asphalt"][1]
    shadow_inner = PAL["ink"][0]

    # 1. Build 3/4 crescent wooden foot geometry
    crescent_top = set()
    for y in range(13, h):
        for x in range(2, w - 2):
            dx_o = (x - 23.5) / 20.6
            dy_o = (y - 17.5) / 8.5
            if dx_o * dx_o + dy_o * dy_o > 1.0:
                continue
            in_cut = False
            if abs(x - 23.5) < 17.4:
                cut_y = 12.6 + 8.2 * math.sqrt(1.0 - ((x - 23.5) / 17.4) ** 2)
                if y <= cut_y:
                    in_cut = True
            if not in_cut:
                crescent_top.add((x, y))

    crescent_all = set(crescent_top)
    for x, y in list(crescent_top):
        for dy in (1, 2, 3):
            if y + dy < h - 1:
                crescent_all.add((x, y + dy))

    # Contact shadow beneath crescent wooden foot
    for x, y in crescent_all:
        if (x, y + 1) not in crescent_all and y + 1 < h:
            put_px(img, x, y + 1, shadow_inner if 10 <= x <= 37 else shadow_outer)
            if x % 2 == 0 and 12 <= x <= 35 and y + 2 < h:
                put_px(img, x, y + 2, shadow_outer)

    # Render crescent wooden foot (top plane + vertical front face)
    top_max_y = {}
    top_min_y = {}
    for x, y in crescent_top:
        if x not in top_max_y or y > top_max_y[x]:
            top_max_y[x] = y
        if x not in top_min_y or y < top_min_y[x]:
            top_min_y[x] = y

    for x, y in crescent_all:
        if is_border((x, y), crescent_all):
            put_px(img, x, y, wood[0])
        elif (x, y) in crescent_top:
            if y == top_max_y.get(x, -1):
                # Front upper bevel of crescent catching top-left light
                c = wood[7] if x < 24 else (wood[6] if x < 34 else wood[5])
            elif y == top_min_y.get(x, -1) + 1 and abs(x - 23.5) < 17:
                c = wood[5] if x < 25 else wood[4]
            else:
                if x < 15:
                    c = wood[7] if (x + y) % 5 != 0 else wood[6]
                elif x < 28:
                    c = wood[6] if (x + y) % 4 != 0 else wood[5]
                elif x < 37:
                    c = wood[5]
                else:
                    c = wood[4]
            put_px(img, x, y, c)
        else:
            # Curved vertical front thickness of crescent foot
            if x < 13:
                c = wood[5]
            elif x < 24:
                c = wood[4]
            elif x < 34:
                c = wood[3]
            else:
                c = wood[2]
            put_px(img, x, y, c)

    # 2. Carve two separate recessed slots along the left and right arms of the crescent top plane
    # Left slot: x = 10..21; solid wooden divider bridge: x = 22..25; Right slot: x = 26..37
    left_slot_y = {}
    for x in range(10, 22):
        ym = (top_min_y[x] + top_max_y[x]) // 2
        left_slot_y[x] = ym
        put_px(img, x, ym, wood[0])
        put_px(img, x, ym + 1, wood[1])
        if (x, ym - 1) in crescent_top and not is_border((x, ym - 1), crescent_all):
            put_px(img, x, ym - 1, wood[4])

    right_slot_y = {}
    for x in range(26, 38):
        ym = (top_min_y[x] + top_max_y[x]) // 2
        right_slot_y[x] = ym
        put_px(img, x, ym, wood[0])
        put_px(img, x, ym + 1, wood[1])
        if (x, ym - 1) in crescent_top and not is_border((x, ym - 1), crescent_all):
            put_px(img, x, ym - 1, wood[4])

    # 3. Smaller broad heart-shaped linden leaf (right slot, drawn first)
    small_rows = {
        5: [(26, 29), (35, 38)],
        6: [(24, 30), (34, 40)],
        7: [(22, 31), (33, 42)],
        8: [(21, 43)],
        9: [(21, 43)],
        10: [(21, 44)],
        11: [(21, 43)],
        12: [(22, 43)],
        13: [(22, 42)],
        14: [(23, 41)],
        15: [(24, 40)],
        16: [(25, 39)],
        17: [(26, 38)],
        18: [(27, 37)],
        19: [(28, 36)],
        20: [(29, 35)],
        21: [(29, 35)],
        22: [(30, 34)],
    }
    small_pts = draw_heart_linden_leaf(img, small_rows, 32, leaf, bright_shift=-1)

    # Restore front wooden lip of right slot over the inserted bottom of smaller leaf
    for x in range(28, 36):
        sy = right_slot_y[x]
        for y in range(sy + 2, top_max_y[x] + 4):
            if (x, y) not in crescent_all:
                continue
            if is_border((x, y), crescent_all):
                put_px(img, x, y, wood[0])
            elif (x, y) in crescent_top:
                put_px(img, x, y, wood[6] if y == sy + 2 else wood[5])
            else:
                put_px(img, x, y, wood[3] if x < 34 else wood[2])

    # 4. Taller broad heart-shaped linden leaf (left slot, overlapping smaller leaf at center)
    tall_rows = {
        1: [(9, 13), (19, 23)],
        2: [(7, 14), (18, 25)],
        3: [(5, 15), (17, 27)],
        4: [(4, 28)],
        5: [(4, 28)],
        6: [(3, 28)],
        7: [(4, 29)],
        8: [(4, 28)],
        9: [(4, 28)],
        10: [(5, 28)],
        11: [(5, 27)],
        12: [(6, 27)],
        13: [(6, 26)],
        14: [(7, 25)],
        15: [(8, 24)],
        16: [(9, 23)],
        17: [(10, 22)],
        18: [(11, 21)],
        19: [(12, 20)],
        20: [(13, 19)],
        21: [(13, 19)],
        22: [(13, 19)],
        23: [(14, 18)],
    }
    tall_pts = draw_heart_linden_leaf(img, tall_rows, 16, leaf, bright_shift=0)

    # Crisp overlap shadow cast by taller leaf onto smaller leaf at the center
    for x, y in tall_pts:
        for dx in (1, 2):
            sx, sy = x + dx, y + 1
            if (sx, sy) in small_pts and (sx, sy) not in tall_pts:
                if not is_border((sx, sy), small_pts):
                    put_px(img, sx, sy, leaf[1])

    # Restore front wooden lip of left slot over the inserted bottom of taller leaf
    for x in range(12, 20):
        sy = left_slot_y[x]
        for y in range(sy + 2, top_max_y[x] + 4):
            if (x, y) not in crescent_all:
                continue
            if is_border((x, y), crescent_all):
                put_px(img, x, y, wood[0])
            elif (x, y) in crescent_top:
                put_px(img, x, y, wood[7] if y == sy + 2 else wood[6])
            else:
                put_px(img, x, y, wood[4])

    return img


def make_silver_birch_bandstand():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    birch = PAL["white"]
    lenticel_dark = PAL["ibushi"][1]
    moss = PAL["moss"]
    shadow_outer = PAL["asphalt"][1]
    shadow_inner = PAL["ink"][0]

    # 1. Soft opaque contact shadow under the round birch drum
    for x, y in fill_ellipse_mask(15.5, 27.5, 12.2, 2.8, w, h):
        put_px(img, x, y, shadow_outer)
    for x, y in fill_ellipse_mask(15.5, 27.5, 9.8, 2.0, w, h):
        put_px(img, x, y, shadow_inner)

    # 2. Short white birch drum (round cylindrical seat in 3/4 view)
    drum_top = fill_ellipse_mask(15.5, 16.2, 12.0, 4.8, w, h)
    drum_all = set(drum_top)
    for x, y in list(drum_top):
        for dy in range(1, 9):
            if y + dy <= 29:
                drum_all.add((x, y + dy))

    for x, y in drum_all:
        if is_border((x, y), drum_all):
            put_px(img, x, y, birch[0])
        elif (x, y) in drum_top:
            # Upper birch rim peeking around the moss cushion
            put_px(img, x, y, birch[6] if x <= 15 else birch[3])
        else:
            # Cylindrical white birch bark shading (top-left lit)
            if x <= 5:
                c = birch[4]
            elif x <= 11:
                c = birch[6]
            elif x <= 16:
                c = birch[5]
            elif x <= 20:
                c = birch[4]
            elif x <= 23:
                c = birch[3]
            elif x <= 25:
                c = birch[2]
            else:
                c = birch[1]
            put_px(img, x, y, c)

    # Iconic horizontal dark silver-birch bark lenticels & bark texture marks
    lenticels = [
        (23, 7, 9),
        (26, 10, 13),
        (24, 15, 17),
        (27, 15, 18),
        (22, 20, 22),
        (25, 22, 24),
    ]
    for ly, lx0, lx1 in lenticels:
        for lx in range(lx0, lx1 + 1):
            if (lx, ly) in drum_all and not is_border((lx, ly), drum_all):
                if lx in (lx0, lx1):
                    put_px(img, lx, ly, birch[0])
                else:
                    put_px(img, lx, ly, lenticel_dark)

    # Subtle vertical root bark notches at lower drum edge
    for rx, ry in ((9, 27), (19, 27), (13, 28)):
        if (rx, ry) in drum_all and not is_border((rx, ry), drum_all):
            put_px(img, rx, ry, lenticel_dark)

    # 3. Two white birch bark strips rising behind cushion into a low forked backrest
    left_strip_rows = {
        2: (6, 9),
        3: (5, 10),
        4: (5, 11),
        5: (6, 12),
        6: (7, 13),
        7: (8, 14),
        8: (9, 15),
        9: (10, 15),
        10: (11, 15),
        11: (11, 15),
        12: (11, 15),
    }
    right_strip_rows = {
        2: (22, 25),
        3: (21, 26),
        4: (20, 26),
        5: (19, 25),
        6: (18, 24),
        7: (17, 23),
        8: (16, 22),
        9: (16, 21),
        10: (16, 20),
        11: (16, 20),
        12: (16, 20),
    }

    left_pts = {
        (x, y)
        for y, (x0, x1) in left_strip_rows.items()
        for x in range(x0, x1 + 1)
    }
    right_pts = {
        (x, y)
        for y, (x0, x1) in right_strip_rows.items()
        for x in range(x0, x1 + 1)
    }
    both_strips = left_pts | right_pts

    for x, y in left_pts:
        # Outline outer contour and central fork seam where strips diverge
        if is_border((x, y), both_strips) or (x == 15 and y <= 9):
            put_px(img, x, y, birch[0])
        elif y <= 4:
            # Curled 3/4 top rim of left bark strip
            put_px(img, x, y, birch[6])
        else:
            put_px(img, x, y, birch[6] if x <= left_strip_rows[y][0] + 2 else birch[5])

    for x, y in right_pts:
        if is_border((x, y), both_strips) or (x == 16 and y == 8):
            put_px(img, x, y, birch[0])
        elif y <= 4:
            # Curled 3/4 top rim of right bark strip
            put_px(img, x, y, birch[5] if x < 24 else birch[4])
        else:
            if x <= right_strip_rows[y][0] + 1:
                put_px(img, x, y, birch[5])
            elif x <= right_strip_rows[y][0] + 3:
                put_px(img, x, y, birch[4])
            else:
                put_px(img, x, y, birch[2])

    # Small birch bark lenticel dashes on both rising bark strips
    for bx, by, col in (
        (7, 5, birch[0]),
        (8, 5, lenticel_dark),
        (10, 7, lenticel_dark),
        (11, 7, birch[0]),
        (22, 5, lenticel_dark),
        (23, 5, birch[0]),
        (19, 7, birch[0]),
        (20, 7, lenticel_dark),
    ):
        put_px(img, bx, by, col)

    # 4. Plump round moss-green cushion sitting on top of the birch drum
    cush_top = fill_ellipse_mask(15.5, 14.8, 10.3, 4.2, w, h)
    cush_bolster = fill_ellipse_mask(15.5, 16.2, 10.6, 4.5, w, h)
    cush_all = cush_top | cush_bolster

    # Subtle contact shadow from cushion onto the birch drum front wall
    for x, y in cush_all:
        if (x, y + 1) not in cush_all and (x, y + 1) in drum_all:
            if not is_border((x, y + 1), drum_all):
                put_px(img, x, y + 1, birch[2] if x < 18 else birch[1])

    for x, y in cush_all:
        if is_border((x, y), cush_all):
            put_px(img, x, y, moss[0])
        elif (x, y) in cush_top:
            # 3/4 top plane of moss cushion lit from top-left
            dist = math.hypot((x - 12.2) * 0.85, (y - 13.4) * 1.45)
            if y <= 12 and 12 <= x <= 19:
                # Slight ambient shadow right in front of the forked backrest base
                c = moss[2] if x <= 15 else moss[1]
            elif dist < 3.6:
                c = moss[5]
            elif dist < 6.8:
                c = moss[4]
            elif dist < 9.8:
                c = moss[3]
            else:
                c = moss[2]
            put_px(img, x, y, c)
        else:
            # Plump front cushion bolster side
            if x < 11:
                c = moss[3]
            elif x < 18:
                c = moss[2]
            else:
                c = moss[1]
            put_px(img, x, y, c)

    # Center cushion tuft dimple and organic mossy texture flecks
    put_px(img, 15, 15, moss[1])
    put_px(img, 16, 15, moss[2])
    put_px(img, 16, 16, moss[4])
    put_px(img, 14, 14, moss[5])

    rng = random.Random(2026)
    fleck_candidates = [
        (10, 14),
        (12, 16),
        (18, 14),
        (20, 16),
        (9, 16),
        (21, 15),
    ]
    rng.shuffle(fleck_candidates)
    for fx, fy in fleck_candidates[:4]:
        if (fx, fy) in cush_top and not is_border((fx, fy), cush_all):
            put_px(img, fx, fy, moss[4] if fx < 15 else moss[2])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    opaque = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) is not in locked palette"
                    )
    if opaque == 0:
        raise ValueError(f"{sprite_id}: generated image has no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-maple-sampler-rack", (32, 48), make_maple_sampler_rack()),
        ("fa-elven-linden-bath-screen", (48, 32), make_linden_bath_screen()),
        ("fa-elven-silver-birch-bandstand", (32, 32), make_silver_birch_bandstand()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()