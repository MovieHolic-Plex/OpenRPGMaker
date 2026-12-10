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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def set_px(px, x, y, color):
    if 0 <= x < 32 and 0 <= y < 32 and color is not None:
        px[x, y] = color


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected (32, 32), got {img.size}")
    px = img.load()
    for y in range(32):
        for x in range(32):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) is not in palette")


def draw_claw_foot(px, x0, y0):
    st = RAMPS["steel"]
    S0, S1, S2, S3, S4, S5, S6 = st[0], st[1], st[2], st[3], st[4], st[5], st[6]
    pattern = [
        [None, S0, S0, S0, None],
        [None, S0, S5, S3, S0],
        [S0, S6, S4, S2, S0],
        [S0, S5, S1, S4, S0],
        [None, S0, S0, S0, None],
    ]
    for dy, row in enumerate(pattern):
        for dx, col in enumerate(row):
            if col is not None:
                set_px(px, x0 + dx, y0 + dy, col)


def make_copper_bath_chair():
    random.seed(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    cp = RAMPS["orange"]  # 0..5 hammered copper ramp
    st = RAMPS["steel"]   # 0..6 claw feet & basin drain
    sh = RAMPS["asphalt"] # 0..1 opaque floor contact shadow

    # 1. Opaque soft stepped contact shadow on the floor underneath the raised tub & 4 claw feet
    for y in range(21, 31):
        for x in range(3, 30):
            dx = (x - 16.2)
            dy = (y - 26.3)
            # Slight tilt following the 3/4 angled tub footprint
            rx = dx * 0.98 + dy * 0.18
            ry = -dx * 0.12 + dy * 0.98
            d = (rx / 12.6) ** 2 + (ry / 3.6) ** 2
            if d <= 0.62:
                set_px(px, x, y, sh[0])
            elif d <= 1.0:
                set_px(px, x, y, sh[1])

    # Foot shadow pads to ground all 4 claw feet cleanly
    foot_pads = [(5, 25), (12, 29), (21, 28), (27, 23)]
    for fx, fy in foot_pads:
        for dx in range(-2, 3):
            for dy in range(0, 2):
                c = sh[0] if abs(dx) <= 1 and dy == 0 else sh[1]
                set_px(px, fx + dx, fy + dy, c)

    # 2. Far-right claw foot (#4) tucked under the rounded front-right end
    draw_claw_foot(px, 25, 19)

    # 3. 3/4 Slipper Bath / Deep Armchair Tub Geometry (x = 3..28)
    # High 3-scalloped armchair back on top-left sweeping down into low rounded front basin on right
    y_top = {
        3: 9, 4: 6, 5: 5, 6: 5, 7: 5, 8: 4,
        9: 3, 10: 2, 11: 2, 12: 2, 13: 3, 14: 4,
        15: 3, 16: 3, 17: 4, 18: 6, 19: 8, 20: 10,
        21: 11, 22: 12, 23: 12, 24: 13, 25: 13, 26: 14, 27: 15, 28: 16,
    }
    y_near = {
        3: 11, 4: 13, 5: 14, 6: 15, 7: 16, 8: 17,
        9: 17, 10: 18, 11: 18, 12: 19, 13: 19, 14: 20,
        15: 20, 16: 20, 17: 20, 18: 20, 19: 20, 20: 20,
        21: 20, 22: 20, 23: 19, 24: 19, 25: 19, 26: 18, 27: 17, 28: 16,
    }
    y_bot = {
        3: 16, 4: 20, 5: 22, 6: 23, 7: 24, 8: 24,
        9: 25, 10: 25, 11: 25, 12: 26, 13: 26, 14: 26,
        15: 26, 16: 26, 17: 26, 18: 26, 19: 26, 20: 25,
        21: 25, 22: 25, 23: 24, 24: 24, 25: 23, 26: 22, 27: 20, 28: 18,
    }

    # Compute exact 1px continuous top & bottom outline extents per column
    top_out_end = {}
    bot_out_start = {}
    for x in range(3, 29):
        if x in (3, 28):
            top_out_end[x] = y_bot[x]
            bot_out_start[x] = y_top[x]
            continue
        te = y_top[x]
        if y_top[x] > y_top[x - 1]:
            te = max(te, y_top[x - 1])
        if y_top[x] > y_top[x + 1]:
            te = max(te, y_top[x + 1])
        # Ensure 4-connected outline where slope > 1
        top_start = y_top[x]
        if y_top[x] - y_top[x - 1] > 1:
            top_start = y_top[x - 1] + 1
        if y_top[x] - y_top[x + 1] > 1:
            top_start = min(top_start, y_top[x + 1] + 1)
        top_out_end[x] = (top_start, y_top[x])

        bs = y_bot[x]
        if y_bot[x] - y_bot[x - 1] > 1:
            bs = min(bs, y_bot[x - 1] + 1)
        if y_bot[x] - y_bot[x + 1] > 1:
            bs = min(bs, y_bot[x + 1] + 1)
        bot_out_start[x] = (bs, y_bot[x])

    # Paint interior cavity, rolled copper rim, and hammered copper exterior
    for x in range(4, 28):
        t_s, t_e = top_out_end[x]
        b_s, b_e = bot_out_start[x]
        yn = y_near[x]

        # A. Open Interior Cavity (between upper/far rolled rim and near rolled rim)
        rim_far_y = t_e + 1
        inner_start = rim_far_y + 1
        inner_end = yn - 2

        for y in range(inner_start, inner_end + 1):
            d_bot = inner_end - y
            # Scallop flute creases descending along the concave armchair backrest
            c1 = 7.2 + 0.34 * (y - 5)
            c2 = 14.0 + 0.30 * (y - 4)

            if y == inner_start:
                # Shadow/lip crease just inside the upper/far rolled rim
                if x <= 13:
                    col = cp[1]
                elif x <= 20:
                    col = cp[2]
                else:
                    col = cp[3]
            elif y >= 15 and d_bot <= 2 and x >= 9:
                # Deep hollow seat / bath basin floor behind the near rolled lip
                if d_bot == 0:
                    col = cp[0] if x <= 15 else cp[1]
                elif d_bot == 1:
                    col = cp[1] if x <= 20 else cp[2]
                else:
                    col = cp[2] if x <= 21 else cp[3]
            else:
                # Concave armchair inner backrest & far-right inner wall (inverted inner lighting)
                if x < c1 - 0.5:
                    col = cp[1] if x <= 6 else cp[2]
                elif abs(x - c1) <= 0.5:
                    col = cp[1]
                elif x < c2 - 0.5:
                    frac = (x - c1) / max(1.0, (c2 - c1))
                    idx = 2 if frac < 0.38 else (3 if frac < 0.78 else 4)
                    # Subtle hammered facet inside lit backrest
                    if (x * 3 + y * 5) % 7 == 0 and idx < 4:
                        idx += 1
                    col = cp[idx]
                elif abs(x - c2) <= 0.5:
                    col = cp[2]
                else:
                    # Inner right wall directly catching top-left light
                    if 19 <= x <= 22 and 11 <= y <= 14:
                        col = cp[5]
                    elif x >= 16:
                        col = cp[4]
                    else:
                        col = cp[3]
            set_px(px, x, y, col)

        # B. Upper / Far Rolled Copper Rim
        if rim_far_y < yn:
            if x in (5, 6, 9, 10, 11, 12, 15, 16):
                r_col = cp[5]
            elif x in (4, 7, 8, 13, 14, 17, 18, 19, 20, 21, 22):
                r_col = cp[4]
            else:
                r_col = cp[3]
            set_px(px, x, rim_far_y, r_col)
            # Keep rolled rim continuous on steep swoop (x=18..20)
            if t_e > t_s and t_s + 1 < rim_far_y:
                for ry in range(t_s + 1, rim_far_y):
                    if ry > t_e:
                        set_px(px, x, ry, r_col)

        # C. Near Rolled Copper Rim (sharp inner dark crease + gleaming top bead + rounded lip)
        if yn - 1 > rim_far_y:
            set_px(px, x, yn - 1, cp[0] if x <= 14 else cp[1])

        if yn < b_s:
            if 7 <= x <= 19:
                near_top = cp[5]
            elif 4 <= x <= 24:
                near_top = cp[4]
            else:
                near_top = cp[3]
            set_px(px, x, yn, near_top)

        if yn + 1 < b_s:
            if x <= 15:
                near_low = cp[3]
            elif x <= 22:
                near_low = cp[2]
            else:
                near_low = cp[1]
            set_px(px, x, yn + 1, near_low)

        # D. Exterior Shiny Hammered Copper Wall (below near rolled rim)
        ext_start = yn + 2
        for y in range(ext_start, b_s):
            if y == ext_start and x >= 6:
                # Overhang shadow directly beneath the rolled copper rim
                set_px(px, x, y, cp[1] if x <= 21 else cp[0])
                continue

            # Base cylindrical top-left metallic lighting across the curved copper body
            if x == 4:
                idx = 3
            elif x == 5:
                idx = 4
            elif x in (6, 7):
                idx = 5  # Bright vertical specular reflection on curved left armchair side
            elif x in (8, 9, 10):
                idx = 4
            elif 11 <= x <= 18:
                idx = 3
            elif 19 <= x <= 23:
                idx = 2
            elif x in (24, 25):
                idx = 1
            else:
                idx = 2 if x == 26 else 1  # Subtle metallic rim bounce light at x=26

            # Staggered hammered copper dimples/facets
            cell = ((x // 2) * 5 + (y // 2) * 3) % 4
            if 9 <= x <= 22 and y < b_s - 1:
                if cell == 0 and (x % 2 == 0) and (y % 2 == 0):
                    idx = min(5, idx + 1)
                elif cell == 2 and (x % 2 == 1) and (y % 2 == 1):
                    idx = max(1, idx - 1)

            # Bottom belly curve turn-under shading
            if y == b_s - 1 and idx > 1:
                idx -= 1

            set_px(px, x, y, cp[idx])

        # E. Crisp Dark Copper Outlines (orange[0])
        for oy in range(t_s, t_e + 1):
            set_px(px, x, oy, cp[0])
        for oy in range(b_s, b_e + 1):
            set_px(px, x, oy, cp[0])

    # Leftmost & rightmost vertical outline closures
    for oy in range(y_top[3], y_bot[3] + 1):
        set_px(px, 3, oy, cp[0])
    for oy in range(y_top[28], y_bot[28] + 1):
        set_px(px, 28, oy, cp[0])

    # Ensure smooth rolled-rim continuity on steep far-armrest descent (x=18..20)
    set_px(px, 18, 7, cp[4])
    set_px(px, 19, 9, cp[4])

    # 4. Small silver bath drain inside the deep visible basin floor
    set_px(px, 18, 17, st[5])
    set_px(px, 19, 17, st[3])
    set_px(px, 18, 18, st[2])
    set_px(px, 19, 18, st[0])

    # 5. Foreground three claw feet (#1 back-left, #2 near-left, #3 near-right)
    draw_claw_foot(px, 3, 21)
    draw_claw_foot(px, 10, 25)
    draw_claw_foot(px, 19, 24)

    return img


def draw_silver_chain(px, p0, pm, p1):
    st = RAMPS["steel"]
    steps = 28
    pts = []
    seen = set()
    for i in range(steps + 1):
        t = i / steps
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * pm[0] + t ** 2 * p1[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * pm[1] + t ** 2 * p1[1]
        pt = (int(round(x)), int(round(y)))
        if pt not in seen:
            seen.add(pt)
            pts.append(pt)

    # 4-neighbor dark steel outline around chain links
    for cx, cy in pts:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            set_px(px, cx + dx, cy + dy, st[0])

    # Alternating bright & recessed link pixels so chain reads clearly as linked metal
    link_shades = [st[6], st[4], st[2]]
    for idx, (cx, cy) in enumerate(pts):
        set_px(px, cx, cy, link_shades[idx % 3])

    # Small attachment eyelet ring where chain meets the chandelier hoop
    ex, ey = pts[-1]
    set_px(px, ex, ey, st[5])
    set_px(px, ex + 1, ey, st[3])
    for dx, dy in ((-1, 0), (2, 0), (0, 1), (1, 1)):
        if (ex + dx, ey + dy) not in seen:
            set_px(px, ex + dx, ey + dy, st[0])


def draw_candle_and_cup(px, x_left, y_ring):
    st = RAMPS["steel"]
    wh = RAMPS["white"]
    dk = RAMPS["darkwood"]

    S0, S1, S2, S3, S4, S5, S6 = st[0], st[1], st[2], st[3], st[4], st[5], st[6]
    W0, W1, W2, W3, W4, W5, W6 = wh[0], wh[1], wh[2], wh[3], wh[4], wh[5], wh[6]

    # Silver socket & flared upward candle cup (bobeche) mounted on the ring
    cup_rows = [
        (y_ring,     x_left - 1, [S0, S4, S1, S0]),
        (y_ring - 1, x_left - 1, [S0, S5, S2, S0]),
        (y_ring - 2, x_left - 2, [S0, S6, S5, S3, S2, S0]),
    ]
    for ry, sx, cols in cup_rows:
        for dx, col in enumerate(cols):
            set_px(px, sx + dx, ry, col)

    # White cylindrical wax candle sitting inside the cup, top-left lit + tiny wick
    candle_rows = [
        (y_ring - 3, x_left - 1, [S0, W4, W1, S0]),
        (y_ring - 4, x_left - 1, [W0, W5, W2, W0]),
        (y_ring - 5, x_left - 1, [W0, W5, W2, W0]),
        (y_ring - 6, x_left - 1, [W0, W6, W3, W0]),
        (y_ring - 7, x_left - 1, [W0, W6, W3, W0]),
        (y_ring - 8, x_left - 1, [W0, W6, W4, W0]),
    ]
    for ry, sx, cols in candle_rows:
        for dx, col in enumerate(cols):
            set_px(px, sx + dx, ry, col)

    # Top wax edge outline + 1px dark candle wick
    set_px(px, x_left, y_ring - 9, W0)
    set_px(px, x_left + 1, y_ring - 9, dk[0])


def make_silver_candle_crowns():
    random.seed(202)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    st = RAMPS["steel"]
    sh = RAMPS["asphalt"]

    # 1. Ring-shaped opaque floor contact shadow beneath the circular chandelier hoop
    for y in range(18, 31):
        for x in range(2, 30):
            d_out = ((x - 15.5) / 13.6) ** 2 + ((y - 24.1) / 6.1) ** 2
            d_in = ((x - 15.5) / 9.1) ** 2 + ((y - 24.1) / 3.1) ** 2
            if d_out <= 1.0 and d_in >= 1.0:
                if 0.80 <= d_out <= 1.0 or 1.0 <= d_in <= 1.22:
                    set_px(px, x, y, sh[1])
                else:
                    set_px(px, x, y, sh[0])

    # 2. Precompute 3D extruded silver ring band (top plane + vertical crown band)
    def in_top_annulus(fx, fy):
        d_out = ((fx - 15.5) / 13.1) ** 2 + ((fy - 21.5) / 5.4) ** 2
        d_in = ((fx - 15.5) / 10.2) ** 2 + ((fy - 21.5) / 3.7) ** 2
        return d_out <= 1.0 and d_in >= 1.0

    ring_vol = set()
    top_plane = set()
    for y in range(15, 31):
        for x in range(1, 31):
            if in_top_annulus(x, y):
                top_plane.add((x, y))
            for t in (0.0, 0.5, 1.0, 1.5, 2.0):
                if in_top_annulus(x, y - t):
                    ring_vol.add((x, y))
                    break

    ring_pixels = {}
    for (x, y) in ring_vol:
        is_outline = any(
            (x + dx, y + dy) not in ring_vol
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outline:
            ring_pixels[(x, y)] = st[0]
        elif (x, y) in top_plane:
            # Flat horizontal top rim of the silver ring (top-left light)
            if x <= 13 and y <= 25:
                col = st[6] if (5 <= x <= 11) else st[5]
            elif x <= 19:
                col = st[5] if y <= 20 else st[4]
            else:
                col = st[4] if y <= 21 else st[3]
            ring_pixels[(x, y)] = col
        else:
            # Vertical metal band face (inner back face y<=21 vs outer front crown band y>=22)
            if y <= 21:
                # Inner back wall: shaded on left, lit on inner right
                col = st[2] if x < 14 else (st[3] if x < 20 else st[4])
            else:
                # Outer front vertical crown face: lit on front-left, shaded on front-right
                if x < 9:
                    col = st[5]
                elif x < 15:
                    col = st[4]
                elif x < 21:
                    col = st[3]
                else:
                    col = st[2]
                # Decorative crown rivets along the front silver hoop
                if x in (7, 11, 15, 19, 23) and (x, y + 1) in ring_vol:
                    col = st[6] if x <= 15 else st[5]
                elif x in (8, 12, 16, 20, 24) and (x, y + 1) in ring_vol:
                    col = st[1]
            ring_pixels[(x, y)] = col

    # 3. Paint back half of the silver ring (y <= 21)
    for (x, y), col in ring_pixels.items():
        if y <= 21:
            set_px(px, x, y, col)

    # 4. Back two hanging chains (draped with slight catenary slack from top clasp to back bays)
    draw_silver_chain(px, (14, 6), (10.0, 13.0), (7, 19))
    draw_silver_chain(px, (16, 6), (17.2, 12.0), (18, 17))

    # 5. Back two candle cups & white candles (at 255 deg & 315 deg on the ring)
    draw_candle_and_cup(px, 12, 17)  # Back-left
    draw_candle_and_cup(px, 22, 18)  # Back-right

    # 6. Paint front half of the silver ring (y >= 22)
    for (x, y), col in ring_pixels.items():
        if y >= 22:
            set_px(px, x, y, col)

    # 7. Side two candle cups & white candles (at 195 deg & 15 deg on the ring)
    draw_candle_and_cup(px, 4, 21)   # Far-left
    draw_candle_and_cup(px, 26, 22)  # Far-right

    # 8. Front two hanging chains (attaching to open front bays between candles)
    draw_silver_chain(px, (15, 6), (13.8, 16.5), (15, 26))
    draw_silver_chain(px, (17, 6), (20.2, 16.0), (24, 24))

    # 9. Front two candle cups & white candles (at 135 deg & 75 deg on the ring)
    draw_candle_and_cup(px, 8, 25)   # Front-left
    draw_candle_and_cup(px, 18, 26)  # Front-right

    # 10. Gathered silver shackle & hollow suspension ring at the top apex (x=12..18, y=1..7)
    S0, S2, S3, S4, S5, S6 = st[0], st[2], st[3], st[4], st[5], st[6]
    KEEP = "KEEP"
    top_crown = [
        [KEEP, KEEP, S0,   S0,   S0,   KEEP, KEEP],
        [KEEP, S0,   S6,   S5,   S4,   S0,   KEEP],
        [S0,   S6,   S0,   None, S0,   S3,   S0],
        [KEEP, S0,   S5,   S4,   S2,   S0,   KEEP],
        [KEEP, KEEP, S0,   S5,   S0,   KEEP, KEEP],
        [KEEP, S0,   S6,   S4,   S2,   S0,   KEEP],
        [KEEP, KEEP, S0,   S0,   S0,   KEEP, KEEP],
    ]
    for dy, row in enumerate(top_crown):
        for dx, col in enumerate(row):
            tx, ty = 12 + dx, 1 + dy
            if col is None:
                px[tx, ty] = (0, 0, 0, 0)  # Open eyelet hole through top hanging ring
            elif col != KEEP:
                set_px(px, tx, ty, col)

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-copper-bath-chair": make_copper_bath_chair(),
        "fa-silver-candle-crowns": make_silver_candle_crowns(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = pathlib.Path(out_dir) / f"{sprite_id}.png"
        img.save(str(out_path), format="PNG")


if __name__ == "__main__":
    main()