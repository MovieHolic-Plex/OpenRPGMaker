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
VALID_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(y1, y2 + 1):
        put(img, x, y, color)


def rect_fill(img, x1, y1, x2, y2, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def draw_cork_footstool():
    """fa-tavern-cork-footstool: 32x16 px.
    Giant tapered cork lying sideways between two dark oak chocks,
    with a saddle-shaped notch cut across its upper surface.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    cork = PAL["cedar"]
    oak = PAL["darkwood"]
    shd = PAL["ink"]
    fleck = PAL["straw"]

    # 1. Soft stepped opaque contact shadow beneath cork and oak chocks
    hline(img, 4, 27, 14, shd[1])
    hline(img, 6, 25, 14, shd[0])
    hline(img, 5, 9, 15, shd[1])
    hline(img, 6, 8, 15, shd[0])
    hline(img, 12, 19, 15, shd[1])
    hline(img, 21, 25, 15, shd[1])
    hline(img, 22, 24, 15, shd[0])

    # 2. Rear heels of the two dark oak cradle chocks (behind the cork)
    # Left rear chock heel (x=5..9, y=0..3)
    rect_fill(img, 5, 0, 9, 3, oak[0])
    hline(img, 6, 8, 1, oak[4])
    put(img, 6, 1, oak[5])
    put(img, 7, 1, oak[5])
    hline(img, 6, 8, 2, oak[3])

    # Right rear chock heel (x=21..25, y=1..4, 1px lower following taper)
    rect_fill(img, 21, 1, 25, 4, oak[0])
    hline(img, 22, 24, 2, oak[4])
    put(img, 22, 2, oak[5])
    hline(img, 22, 24, 3, oak[3])

    # 3. Giant tapered cork frustum (wide left x=2..5, tapering narrower right x=26..29)
    # Plus carved saddle-shaped notch across upper surface (x=10..20)
    top_bounds = {}
    bot_bounds = {}
    for x in range(2, 30):
        # Natural tapered cylinder envelope
        if x == 2:
            ty, by = 4, 10
        elif x == 3:
            ty, by = 2, 12
        elif x in (4, 5, 6, 7, 8, 9):
            ty, by = 1, 13
        elif 10 <= x <= 20:
            # Saddle notch carved down into upper surface
            notch_depth = {
                10: 1, 11: 2, 12: 3, 13: 3, 14: 3,
                15: 3, 16: 3, 17: 3, 18: 3, 19: 2, 20: 1,
            }[x]
            ty = 1 + notch_depth
            by = 13 if x <= 18 else 12
        elif 21 <= x <= 24:
            ty, by = 2, 12
        elif 25 <= x <= 26:
            ty, by = 3, 12
        elif x == 27:
            ty, by = 3, 11
        elif x == 28:
            ty, by = 4, 11
        else:  # x == 29
            ty, by = 5, 10
        top_bounds[x] = ty
        bot_bounds[x] = by

    # Fill cork silhouette and outline in cedar[0]
    for x in range(2, 30):
        ty, by = top_bounds[x], bot_bounds[x]
        for y in range(ty, by + 1):
            is_edge = (
                x == 2
                or x == 29
                or y == ty
                or y == by
                or y < top_bounds.get(x - 1, 99)
                or y > bot_bounds.get(x - 1, -1)
                or y < top_bounds.get(x + 1, 99)
                or y > bot_bounds.get(x + 1, -1)
            )
            if is_edge:
                put(img, x, y, cork[0])
            else:
                put(img, x, y, cork[4])

    # Left 3/4 elliptical flat circular face of the wide cork end (x=3..5)
    for y in range(3, 12):
        if y <= 5:
            col = cork[5]
        elif y <= 8:
            col = cork[4]
        elif y <= 10:
            col = cork[3]
        else:
            col = cork[2]
        if 2 < y < 12:
            put(img, 3, y, col)
        put(img, 4, y, col)
    put(img, 3, 4, cork[6])
    put(img, 4, 3, cork[6])
    put(img, 4, 2, cork[5])
    put(img, 4, 12, cork[1])
    # Rim bevel separating left circular cork face from cylinder body at x=5
    vline(img, 5, 2, 6, cork[6])
    vline(img, 5, 7, 9, cork[5])
    vline(img, 5, 10, 11, cork[3])
    put(img, 5, 12, cork[1])

    # Uncut left shoulder of cork (x=6..9): top plane y=2..5, front face y=6..12
    for x in range(6, 10):
        put(img, x, 2, cork[6] if x <= 8 else cork[5])
        put(img, x, 3, cork[6] if x <= 7 else cork[5])
        put(img, x, 4, cork[5])
        put(img, x, 5, cork[5] if x <= 7 else cork[4])
        put(img, x, 6, cork[4])
        put(img, x, 7, cork[4])
        put(img, x, 8, cork[3])
        put(img, x, 9, cork[3])
        put(img, x, 10, cork[2])
        put(img, x, 11, cork[2])
        put(img, x, 12, cork[1])

    # Carved concave saddle notch (x=10..20)
    # Left inner cut wall at x=10..11 faces away from top-left light -> shaded
    vline(img, 10, 3, 7, cork[2])
    put(img, 10, 7, cork[1])
    vline(img, 10, 8, 10, cork[3])
    vline(img, 10, 11, 12, cork[1])

    for x in range(11, 21):
        ty = top_bounds[x]
        by = bot_bounds[x]
        # Front lip of the carved saddle top plane dips smoothly to y=8
        lip_y = 7 if x in (11, 20) else 8
        # Shade the 3/4 concave top plane of the saddle scoop
        for y in range(ty + 1, lip_y):
            if x <= 12:
                sc = cork[3]
            elif x <= 14:
                sc = cork[4]
            elif x <= 17:
                sc = cork[5]
            else:
                # Right upslope catches top-left light directly
                sc = cork[6] if y <= ty + 2 else cork[5]
            put(img, x, y, sc)
        # Crisp front saddle rim highlight separating top scoop from front belly
        put(img, x, lip_y, cork[5] if x >= 14 else cork[4])
        # Lower cylindrical front face beneath the saddle notch
        for y in range(lip_y + 1, by):
            if y == lip_y + 1:
                put(img, x, y, cork[3])
            elif y == by - 1:
                put(img, x, y, cork[1])
            else:
                put(img, x, y, cork[2])

    # Uncut right tapered end of cork (x=21..28)
    # Crisp highlighted cut ridge at x=21 where saddle rises back up
    vline(img, 21, 3, 6, cork[6])
    for x in range(21, 29):
        ty, by = top_bounds[x], bot_bounds[x]
        for y in range(ty + 1, by):
            rel = (y - ty) / max(1, (by - ty))
            if x == 21 and y <= 6:
                continue
            if rel < 0.34:
                col = cork[5] if x <= 25 else cork[4]
            elif rel < 0.58:
                col = cork[4] if x <= 25 else cork[3]
            elif rel < 0.80:
                col = cork[2]
            else:
                col = cork[1]
            put(img, x, y, col)

    # Organic porous cork lenticels / speckles
    pores_dark = [(4, 6), (4, 9), (7, 7), (8, 9), (13, 10), (16, 9), (18, 10), (23, 8), (25, 9), (26, 7)]
    pores_mid = [(6, 4), (8, 3), (12, 6), (15, 5), (16, 5), (18, 6), (22, 4), (24, 5), (27, 6)]
    flecks = [(7, 5), (17, 6), (23, 5)]
    for px, py in pores_dark:
        put(img, px, py, cork[1])
    for px, py in pores_mid:
        put(img, px, py, cork[2])
    for px, py in flecks:
        put(img, px, py, fleck[4])

    # 4. Front wedges of the two dark oak chocks cradling the cork
    for cx in (5, 21):
        # Wedge block x = cx..cx+4, y = 10..14
        rect_fill(img, cx, 10, cx + 4, 14, oak[0])
        # 3/4 top bevel plane of oak chock (y=10..11)
        hline(img, cx + 1, cx + 3, 10, oak[4])
        put(img, cx + 1, 10, oak[5])
        put(img, cx + 2, 10, oak[5])
        hline(img, cx + 1, cx + 3, 11, oak[4])
        put(img, cx + 3, 11, oak[3])
        # Front vertical oak grain face (y=12..13)
        put(img, cx + 1, 12, oak[3])
        put(img, cx + 2, 12, oak[3])
        put(img, cx + 3, 12, oak[2])
        put(img, cx + 1, 13, oak[2])
        put(img, cx + 2, 13, oak[1])
        put(img, cx + 3, 13, oak[1])

    return img


def stamp_pretzel(img, ox, oy):
    """Stamps a 16x14 upright salted Bavarian pretzel with two 3x3 open loops."""
    dough = PAL["floorwood"]
    salt = PAL["cream"][6]
    cmap = {
        "0": dough[0],
        "1": dough[1],
        "2": dough[2],
        "3": dough[3],
        "4": dough[4],
        "5": dough[5],
        "S": salt,
    }
    grid = [
        "..00000..00000..",
        ".045S4300453S20.",
        "0454321003432210",
        "0432000242000320",
        "0430...040...020",
        "0S30...030...0S0",
        "0320...030...020",
        ".033000232000320",
        ".0345S43234S320.",
        "..013432023320..",
        "...0332002320...",
        "....03200220....",
        "....02100210....",
        "....01100110....",
    ]
    for ry, row in enumerate(grid):
        for rx, ch in enumerate(row):
            if ch != ".":
                put(img, ox + rx, oy + ry, cmap[ch])


def draw_mustard_pretzel_crock():
    """fa-mustard-pretzel-crock: 32x32 px.
    A squat mustard-glazed crock holds two large upright pretzels,
    their open loops rising well above its thick brown rim.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    mustard = PAL["yellow"]
    brown = PAL["wood"]
    shd = PAL["ink"]

    # 1. Stepped opaque contact shadow under the crock base (y=28..30)
    for y in range(28, 31):
        for x in range(5, 27):
            dx = (x - 15.5) / 11.0
            dy = (y - 29.0) / 1.8
            d = dx * dx + dy * dy
            if d <= 0.62:
                put(img, x, y, shd[0])
            elif d <= 1.0:
                put(img, x, y, shd[1])

    # 2. Back half of thick brown stoneware rim & dark interior cavity (y=11..18)
    cx, cy = 15.5, 15.0
    rx_out, ry_out = 13.5, 4.2
    rx_in, ry_in = 10.6, 2.4

    for y in range(11, 20):
        for x in range(2, 30):
            dx_o = (x - cx) / rx_out
            dy_o = (y - cy) / ry_out
            do = dx_o * dx_o + dy_o * dy_o
            if do <= 1.0:
                dx_i = (x - cx) / rx_in
                dy_i = (y - (cy + 0.2)) / ry_in
                di = dx_i * dx_i + dy_i * dy_i
                if di <= 0.86:
                    # Deep glazed brown interior cavity
                    put(img, x, y, brown[1] if (x < 12 and y > 13) else brown[0])
                elif di <= 1.0:
                    put(img, x, y, brown[0])
                else:
                    # Back half of thick rolled brown rim
                    if do >= 0.84 or y == 11:
                        put(img, x, y, brown[0])
                    elif x < 14 and y <= 14:
                        put(img, x, y, brown[5])
                    elif x < 21:
                        put(img, x, y, brown[4])
                    else:
                        put(img, x, y, brown[2])
    # Glaze highlight on top-left back arc of rim
    for hx, hy in [(7, 12), (8, 12), (9, 12), (10, 12), (6, 13)]:
        put(img, hx, hy, brown[6])

    # 3. Two large upright pretzels rising well above the thick brown rim
    # Left pretzel at (1, 1) -> loops at y=5..7; Right pretzel at (15, 2) -> loops at y=6..8
    stamp_pretzel(img, 1, 1)
    stamp_pretzel(img, 15, 2)

    # 4. Squat mustard-glazed crock body (y=16..29) + side lug ear handles
    body_left = {}
    body_right = {}
    for y in range(16, 30):
        if y <= 17:
            xl, xr = 3, 28
        elif y <= 23:
            xl, xr = 3, 28
        elif y <= 25:
            xl, xr = 4, 27
        elif y == 26:
            xl, xr = 5, 26
        elif y == 27:
            xl, xr = 6, 25
        elif y == 28:
            xl, xr = 8, 23
        else:
            xl, xr = 11, 20
        body_left[y] = xl
        body_right[y] = xr

    # Compute front edge y of the overhanging brown rim per column x
    rim_front = {}
    for x in range(2, 30):
        t = (x - cx) / rx_out
        if abs(t) <= 1.0:
            rim_front[x] = int(round(cy + ry_out * math.sqrt(max(0.0, 1.0 - t * t))))
        else:
            rim_front[x] = 15

    # Paint squat mustard crock body below the front brown rim
    for y in range(16, 30):
        xl, xr = body_left[y], body_right[y]
        for x in range(xl, xr + 1):
            rf = rim_front.get(x, 15)
            if y <= rf:
                continue
            is_outline = (
                x == xl
                or x == xr
                or y == 29
                or x < body_left.get(y + 1, 99)
                or x > body_right.get(y + 1, -1)
            )
            if is_outline:
                put(img, x, y, mustard[0])
                continue

            # Cast shadow immediately beneath overhanging brown rim
            if y == rf + 1:
                put(img, x, y, mustard[2] if x < 16 else mustard[1])
                continue

            # Cylindrical top-left lighting across squat mustard ceramic belly
            norm_x = (x - xl) / max(1, (xr - xl))
            if norm_x < 0.12:
                col = mustard[3]
            elif norm_x < 0.34:
                col = mustard[4]
            elif norm_x < 0.64:
                col = mustard[3]
            elif norm_x < 0.84:
                col = mustard[2]
            else:
                col = mustard[1]

            # Darken lower-right turn near base footring
            if y >= 27 and norm_x > 0.45:
                col = mustard[1] if norm_x > 0.68 else mustard[2]

            put(img, x, y, col)

    # Wheel-thrown horizontal incised stoneware band following 3/4 curve
    for x in range(5, 27):
        t = (x - cx) / 12.5
        gy = int(round(22.2 + 1.8 * math.sqrt(max(0.0, 1.0 - t * t))))
        if gy < 28:
            put(img, x, gy, mustard[2] if x < 17 else mustard[1])
            if 6 <= x <= 14 and gy + 1 < 28:
                put(img, x, gy + 1, mustard[4])

    # Glossy ceramic specular reflections on upper-left mustard belly
    for sx, sy in [(7, 20), (8, 20), (7, 21), (8, 21), (7, 22), (8, 22), (8, 25)]:
        put(img, sx, sy, mustard[5])

    # Small stoneware lug handles on left (x=1..3, y=18..22) and right (x=28..30, y=18..22)
    # Left lug handle (lit from top-left)
    rect_fill(img, 1, 18, 3, 22, mustard[0])
    put(img, 2, 19, mustard[5])
    put(img, 3, 19, mustard[4])
    put(img, 2, 20, mustard[4])
    put(img, 3, 20, mustard[3])
    put(img, 2, 21, mustard[2])
    # Right lug handle (in shade)
    rect_fill(img, 28, 18, 30, 22, mustard[0])
    put(img, 28, 19, mustard[3])
    put(img, 29, 19, mustard[2])
    put(img, 28, 20, mustard[2])
    put(img, 29, 20, mustard[1])
    put(img, 29, 21, mustard[1])

    # 5. Front half of the thick rolled brown rim (occludes lower pretzel stems cleanly)
    for x in range(2, 30):
        rf = rim_front[x]
        if x in (2, 29):
            vline(img, x, 14, 16, brown[0])
            continue
        # 3px thick rolled front lip at y = rf-2 .. rf
        y_top = rf - 2
        y_mid = rf - 1
        y_bot = rf
        if x in (3, 28):
            put(img, x, y_top, brown[0])
            put(img, x, y_mid, brown[4] if x == 3 else brown[1])
            put(img, x, y_bot, brown[0])
        else:
            # Inner lip border
            put(img, x, y_top, brown[0] if x > 22 else brown[2])
            if 6 <= x <= 14:
                put(img, x, y_top, brown[4])
            # Rolled plump front face of brown rim
            if x < 6:
                mc = brown[4]
            elif x <= 13:
                mc = brown[6] if 7 <= x <= 11 else brown[5]
            elif x <= 19:
                mc = brown[4]
            elif x <= 24:
                mc = brown[3]
            else:
                mc = brown[2]
            put(img, x, y_mid, mc)
            # Bottom overhanging rim contour
            put(img, x, y_bot, brown[0])

    return img


def draw_supper_bellows_stool():
    """fa-supper-bellows-stool: 32x32 px.
    A low musician's stool has a broad red cushion above three dark
    accordion folds, with square wooden feet projecting at the corners.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    red = PAL["red"]
    bellows = PAL["kuro"]
    wood = PAL["wood"]
    brass = PAL["yellow"]
    shd = PAL["ink"]

    # 1. Stepped opaque contact shadow under projecting feet and low plinth
    hline(img, 1, 4, 26, shd[1])
    hline(img, 27, 30, 26, shd[1])
    hline(img, 7, 24, 27, shd[1])
    hline(img, 9, 22, 27, shd[0])
    # Front-left foot shadow
    hline(img, 2, 8, 29, shd[0])
    hline(img, 3, 7, 30, shd[1])
    # Front-right foot shadow
    hline(img, 23, 29, 29, shd[0])
    hline(img, 24, 28, 30, shd[1])

    # 2. Rear square wooden feet projecting laterally at back corners (y=21..25)
    # Rear-left square foot (x=1..4, y=21..25)
    rect_fill(img, 1, 21, 4, 25, wood[0])
    put(img, 2, 22, wood[6])
    put(img, 3, 22, wood[5])
    put(img, 2, 23, wood[4])
    put(img, 3, 23, wood[3])
    put(img, 2, 24, wood[3])
    put(img, 3, 24, wood[2])

    # Rear-right square foot (x=27..30, y=21..25)
    rect_fill(img, 27, 21, 30, 25, wood[0])
    put(img, 28, 22, wood[4])
    put(img, 29, 22, wood[4])
    put(img, 28, 23, wood[3])
    put(img, 29, 23, wood[2])
    put(img, 28, 24, wood[2])
    put(img, 29, 24, wood[1])

    # 3. Sturdy wooden lower base plinth (x=4..27, y=23..26)
    rect_fill(img, 4, 23, 27, 26, wood[0])
    for x in range(5, 27):
        put(img, x, 24, wood[4] if x < 16 else (wood[3] if x < 22 else wood[2]))
        put(img, x, 25, wood[3] if x < 15 else (wood[2] if x < 22 else wood[1]))
    # Small brass bellows air-valve detail centered on plinth front
    put(img, 15, 24, brass[4])
    put(img, 16, 24, brass[2])
    put(img, 15, 25, shd[0])
    put(img, 16, 25, brass[1])

    # 4. Front square wooden feet projecting at front-left & front-right corners (y=24..29)
    # Front-left square foot (x=2..7, y=24..29): top plane + front face + shaded inner side
    rect_fill(img, 2, 24, 7, 29, wood[0])
    # Square 3/4 top plane (y=25)
    put(img, 3, 25, wood[6])
    put(img, 4, 25, wood[6])
    put(img, 5, 25, wood[5])
    put(img, 6, 25, wood[4])
    # Front face (x=3..5, y=26..28) & inner right side face (x=6, y=26..28)
    hline(img, 3, 5, 26, wood[5])
    put(img, 5, 26, wood[4])
    put(img, 6, 26, wood[2])
    for y in (27, 28):
        put(img, 3, y, wood[4])
        put(img, 4, y, wood[3])
        put(img, 5, y, wood[3] if y == 27 else wood[2])
        put(img, 6, y, wood[1])

    # Front-right square foot (x=24..29, y=24..29): lit inner left side + front face
    rect_fill(img, 24, 24, 29, 29, wood[0])
    # Square 3/4 top plane (y=25)
    put(img, 25, 25, wood[4])
    put(img, 26, 25, wood[5])
    put(img, 27, 25, wood[4])
    put(img, 28, 25, wood[4])
    # Lit inner left side face (x=25) & shaded front face (x=26..28)
    put(img, 25, 26, wood[4])
    put(img, 26, 26, wood[3])
    put(img, 27, 26, wood[3])
    put(img, 28, 26, wood[2])
    for y in (27, 28):
        put(img, 25, y, wood[3])
        put(img, 26, y, wood[2])
        put(img, 27, y, wood[2] if y == 27 else wood[1])
        put(img, 28, y, wood[1])

    # 5. Three dark accordion bellows folds (y=14..23, crests at y=15, y=18, y=21)
    # Top recessed throat beneath wooden seat moulding (y=14)
    hline(img, 6, 25, 14, bellows[0])
    hline(img, 7, 24, 14, bellows[1])

    for fold_idx, y_crest in enumerate((15, 18, 21)):
        # Row A (y_crest): outward-flaring upper pleat facet & sharp outer ridge (x=4..27)
        put(img, 4, y_crest, bellows[0])
        put(img, 27, y_crest, bellows[0])
        # Left bevel & corner leather gusset ridge
        put(img, 5, y_crest, bellows[5])
        put(img, 6, y_crest, bellows[5])
        put(img, 7, y_crest, bellows[6])
        # Front upper pleat facet catching top-left light
        for x in range(8, 24):
            if x < 15:
                put(img, x, y_crest, bellows[4])
            elif x < 21:
                put(img, x, y_crest, bellows[3])
            else:
                put(img, x, y_crest, bellows[2])
        # Right corner gusset & shaded right bevel
        put(img, 24, y_crest, bellows[4])
        put(img, 25, y_crest, bellows[2])
        put(img, 26, y_crest, bellows[1])

        # Row B (y_crest + 1): inward-sloping lower pleat facet (x=5..26)
        yb = y_crest + 1
        put(img, 5, yb, bellows[0])
        put(img, 26, yb, bellows[0])
        put(img, 6, yb, bellows[3])
        put(img, 7, yb, bellows[4])
        for x in range(8, 24):
            put(img, x, yb, bellows[2] if x < 16 else bellows[1])
        put(img, 24, yb, bellows[2])
        put(img, 25, yb, bellows[1])

        # Row C (y_crest + 2): deep pinched accordion valley crease (x=6..25)
        yc = y_crest + 2
        hline(img, 6, 25, yc, bellows[0])
        if fold_idx < 2:
            hline(img, 8, 18, yc, bellows[1])
            put(img, 8, yc, bellows[2])

    # 6. Tacked wooden seat trim framing bottom of cushion (y=12..13, x=3..28)
    hline(img, 3, 28, 12, wood[0])
    hline(img, 3, 28, 13, wood[0])
    for x in range(4, 28):
        put(img, x, 12, wood[4] if x < 15 else (wood[3] if x < 22 else wood[2]))
        put(img, x, 13, wood[2] if x < 18 else wood[1])
    # Tiny upholstery brass tack studs along wooden seat rail
    for tx in (6, 10, 14, 18, 22, 25):
        put(img, tx, 12, brass[4] if tx <= 18 else brass[3])

    # 7. Broad plush red upholstered cushion in 3/4 top-down view (y=2..11, x=2..29)
    cush_span = {
        2: (5, 26),
        3: (3, 28),
        4: (2, 29),
        5: (2, 29),
        6: (2, 29),
        7: (2, 29),
        8: (2, 29),
        9: (2, 29),
        10: (2, 29),
        11: (3, 28),
    }
    for y, (xl, xr) in cush_span.items():
        for x in range(xl, xr + 1):
            is_edge = (
                y == 2
                or y == 11
                or x == xl
                or x == xr
                or x < cush_span.get(y - 1, (99, -1))[0]
                or x > cush_span.get(y - 1, (99, -1))[1]
                or x < cush_span.get(y + 1, (99, -1))[0]
                or x > cush_span.get(y + 1, (99, -1))[1]
            )
            if is_edge:
                put(img, x, y, red[0])

    # Top plane of broad red cushion (y=3..8, ~30% of stool height)
    for y in range(3, 9):
        xl, xr = cush_span[y]
        for x in range(xl + 1, xr):
            if img.getpixel((x, y)) == red[0] and y == 3 and x in (4, 27):
                continue
            if y == 3:
                col = red[5] if x <= 14 else (red[4] if x <= 22 else red[3])
            elif x <= 4:
                col = red[5] if y <= 6 else red[4]
            elif x <= 14 and y <= 6:
                col = red[4]
            elif x <= 23:
                col = red[3]
            elif x <= 26:
                col = red[2]
            else:
                col = red[2] if y <= 5 else red[1]
            put(img, x, y, col)

    # Two plush tufted upholstery buttons on cushion top plane at (10, 6) and (21, 6)
    for bx, by in ((10, 6), (21, 6)):
        put(img, bx, by, red[1])
        put(img, bx - 1, by - 1, red[2])
        put(img, bx + 1, by - 1, red[2])
        put(img, bx - 1, by, red[2])
        # Pillow swell catching top-left light on opposite rim of dimple
        put(img, bx + 1, by, red[5] if bx == 10 else red[4])
        put(img, bx, by + 1, red[5] if bx == 10 else red[4])
        put(img, bx + 1, by + 1, red[4])

    # Front upholstery crown / piping ridge at y=8..9 separating top plane from front bolster
    for x in range(3, 29):
        if x <= 12:
            put(img, x, 8, red[5] if 4 <= x <= 9 else red[4])
        elif x <= 22:
            put(img, x, 8, red[4] if x <= 16 else red[3])
        else:
            put(img, x, 8, red[2])

    # Plush vertical front bolster face of cushion (y=9..10) + bottom tuck seam (y=11)
    for x in range(3, 29):
        if x <= 11:
            c9, c10 = red[3], red[2]
        elif x <= 21:
            c9, c10 = red[2], red[1]
        else:
            c9, c10 = red[1], red[1]
        # Subtle vertical fabric gather beneath the two tuft columns
        if x in (10, 21):
            c9 = red[1]
        if x in (11, 22):
            c9 = red[4] if x == 11 else red[3]
        put(img, x, 9, c9)
        put(img, x, 10, c10)
    hline(img, 4, 27, 11, red[0])

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-tavern-cork-footstool", (32, 16), draw_cork_footstool()),
        ("fa-mustard-pretzel-crock", (32, 32), draw_mustard_pretzel_crock()),
        ("fa-supper-bellows-stool", (32, 32), draw_supper_bellows_stool()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()