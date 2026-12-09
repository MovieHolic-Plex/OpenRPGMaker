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


def cubic_bezier(p0, p1, p2, p3, steps=120):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = (
            mt * mt * mt * p0[0]
            + 3 * mt * mt * t * p1[0]
            + 3 * mt * t * t * p2[0]
            + t * t * t * p3[0]
        )
        y = (
            mt * mt * mt * p0[1]
            + 3 * mt * mt * t * p1[1]
            + 3 * mt * t * t * p2[1]
            + t * t * t * p3[1]
        )
        pts.append((x, y))
    return pts


def prune_spurs(mask, passes=2):
    m = set(mask)
    for _ in range(passes):
        to_remove = set()
        for x, y in m:
            n = (
                ((x - 1, y) in m)
                + ((x + 1, y) in m)
                + ((x, y - 1) in m)
                + ((x, y + 1) in m)
            )
            if n <= 1:
                to_remove.add((x, y))
        m -= to_remove
    return m


def is_boundary(x, y, mask, w=32, h=48):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or (nx, ny) not in mask:
            return True
    return False


def put(px, x, y, color, w=32, h=48):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def draw_reading_sconce():
    random.seed(42)
    W, H = 32, 48
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = img.load()

    brass = PAL["yellow"]   # 0:darkest .. 5:brightest
    amber = PAL["orange"]   # 0:darkest .. 5:brightest
    green = PAL["green"]    # 0:darkest .. 5:brightest
    cream = PAL["cream"]
    straw = PAL["straw"]
    teal = PAL["teal"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # ------------------------------------------------------------------
    # 1. Soft opaque contact shadow under the forward-extending disk foot
    # ------------------------------------------------------------------
    for y in range(37, 47):
        for x in range(3, 29):
            dx_o = (x - 15.5) / 12.1
            dy_o = (y - 40.8) / 5.0
            if dx_o * dx_o + dy_o * dy_o <= 1.0:
                put(px, x, y, pavement[0])
            dx_i = (x - 15.1) / 11.7
            dy_i = (y - 40.4) / 4.7
            if dx_i * dx_i + dy_i * dy_i <= 1.0:
                put(px, x, y, ink[0])

    # ------------------------------------------------------------------
    # 2. Heavy brass disk foot extending forward beneath the shade
    #    3/4 cylinder: top disk plane (cy=35.6) + 4px front wall (cy=39.6)
    # ------------------------------------------------------------------
    foot_cx = 14.5
    foot_rx = 11.6
    foot_ry = 4.6
    top_cy = 35.6
    bot_cy = 39.6

    top_disk_mask = set()
    full_foot_mask = set()

    for y in range(30, 46):
        for x in range(2, 28):
            nx = (x - foot_cx) / foot_rx
            if abs(nx) <= 1.0:
                ny_top = (y - top_cy) / foot_ry
                in_top = (nx * nx + ny_top * ny_top) <= 1.0
                ny_bot = (y - bot_cy) / foot_ry
                in_bot = (nx * nx + ny_bot * ny_bot) <= 1.0
                in_wall = (top_cy <= y <= bot_cy)
                if in_top:
                    top_disk_mask.add((x, y))
                if in_top or in_bot or in_wall:
                    full_foot_mask.add((x, y))

    top_disk_mask = prune_spurs(top_disk_mask, passes=1)
    full_foot_mask = prune_spurs(full_foot_mask, passes=1) | top_disk_mask

    # Render front cylindrical wall of heavy disk foot first
    for x, y in full_foot_mask:
        if (x, y) in top_disk_mask:
            continue
        if is_boundary(x, y, full_foot_mask, W, H):
            put(px, x, y, brass[0])
        else:
            # Turned cast-brass cylinder shading (light from top-left)
            if x <= 5:
                c = brass[2]
            elif x in (6, 7, 8):
                c = brass[5] if x == 7 else brass[4]
            elif x <= 13:
                c = brass[3]
            elif x <= 18:
                c = brass[2]
            elif x <= 23:
                c = brass[1]
            else:
                c = brass[2]

            # Subtle horizontal lathe-turned base molding groove near bottom edge
            if (x, y + 2) not in full_foot_mask and (x, y + 1) in full_foot_mask:
                if x in (6, 7, 8):
                    c = brass[3]
                elif x <= 16:
                    c = brass[2]
                else:
                    c = brass[1]
            put(px, x, y, c)

    # Render broad top plane of heavy disk foot with stepped molding & amber light pool
    for x, y in top_disk_mask:
        ext_bound = is_boundary(x, y, full_foot_mask, W, H)
        top_bound = is_boundary(x, y, top_disk_mask, W, H)

        if ext_bound:
            put(px, x, y, brass[0])
            continue

        # Front rim bevel where top disk plane meets the vertical cylinder face
        if top_bound and y >= 36:
            if x <= 5:
                c = brass[3]
            elif x <= 11:
                c = brass[5]
            elif x <= 16:
                c = brass[4]
            elif x <= 21:
                c = brass[3]
            else:
                c = brass[2]
            put(px, x, y, c)
            continue

        # Concentric normalized radius for stepped cast-brass top ring
        r_step = math.hypot((x - foot_cx) / foot_rx, (y - 35.4) / foot_ry)
        # Warm amber reflection pool directly below the squat amber lamp (cx ~ 15)
        r_glow = math.hypot((x - 14.5) / 5.2, (y - 35.2) / 2.2)

        if 0.64 <= r_step <= 0.77:
            # Stepped molding groove & bevel
            if (x - foot_cx) + (y - 35.4) * 1.8 < 0:
                c = brass[2]
            else:
                c = brass[4] if x < 18 else brass[3]
        else:
            # Base brass top gradient
            if x + (y - 31) * 1.2 < 17:
                c = brass[3]
            elif x < 21:
                c = brass[2]
            else:
                c = brass[1]

        # Blend warm golden-amber light pool on the forward center of the disk
        if r_glow <= 0.45:
            c = brass[5]
        elif r_glow <= 0.75:
            c = amber[5] if (x + y) % 2 == 0 else brass[4]
        elif r_glow <= 1.0:
            c = amber[4] if y >= 35 else brass[4]

        put(px, x, y, c)

    # Small cast shadow on the disk surface beneath the rear-right stem mounting boss
    for sx, sy in ((23, 34), (24, 34), (24, 35), (22, 35), (23, 35)):
        if (sx, sy) in top_disk_mask and not is_boundary(sx, sy, full_foot_mask, W, H):
            put(px, sx, sy, brass[1])

    # ------------------------------------------------------------------
    # 3. Rear-right mounting boss & overarching bent brass stem
    # ------------------------------------------------------------------
    boss_mask = set()
    for y in range(29, 36):
        for x in range(18, 26):
            in_low = ((x - 21.8) / 2.9) ** 2 + ((y - 33.3) / 1.6) ** 2 <= 1.0
            in_hi = ((x - 22.2) / 2.1) ** 2 + ((y - 32.1) / 1.3) ** 2 <= 1.0
            if in_low or in_hi:
                boss_mask.add((x, y))

    spine = (
        cubic_bezier((22.3, 31.8), (26.2, 29.5), (27.5, 24.0), (27.4, 18.0), 80)
        + cubic_bezier((27.4, 18.0), (27.3, 9.5), (24.8, 3.4), (19.5, 3.4), 80)[1:]
        + cubic_bezier((19.5, 3.4), (14.2, 3.4), (10.9, 5.0), (11.6, 7.8), 80)[1:]
    )

    stem_mask = set()
    nearest_spine = {}
    tube_r = 1.58

    for y in range(1, 35):
        for x in range(8, 31):
            best_d = 999.0
            best_pt = (0.0, 0.0)
            for sx, sy in spine:
                d = math.hypot(x - sx, y - sy)
                if d < best_d:
                    best_d = d
                    best_pt = (sx, sy)
            if best_d <= tube_r:
                stem_mask.add((x, y))
                nearest_spine[(x, y)] = best_pt

    stem_and_boss = prune_spurs(stem_mask | boss_mask, passes=1)

    for x, y in stem_and_boss:
        if is_boundary(x, y, stem_and_boss, W, H):
            # Smooth transition into disk foot at bottom of boss
            if (x, y) in boss_mask and y >= 34 and (x, y + 1) in top_disk_mask:
                put(px, x, y, brass[0])
            else:
                put(px, x, y, brass[0])
            continue

        if (x, y) in boss_mask and y >= 31:
            # Stepped collar shading
            if x <= 21:
                put(px, x, y, brass[4])
            elif x == 22:
                put(px, x, y, brass[3])
            else:
                put(px, x, y, brass[1])
        else:
            sx, sy = nearest_spine.get((x, y), (x, y))
            ox, oy = x - sx, y - sy
            # Dot with top-left light vector (-0.707, -0.707)
            lit = (-0.707 * ox - 0.707 * oy)
            if lit > 0.35:
                c = brass[5] if y <= 10 else brass[4]
            elif lit > -0.15:
                c = brass[3]
            elif lit > -0.65:
                c = brass[2]
            else:
                c = brass[1]
            put(px, x, y, c)

    # ------------------------------------------------------------------
    # 4. Squat amber lamp (tucked beneath the tilted green glass shade)
    # ------------------------------------------------------------------
    lamp_cx, lamp_cy = 15.0, 22.5
    lamp_rx, lamp_ry = 6.3, 4.7
    lamp_mask = set()

    for y in range(17, 29):
        for x in range(8, 23):
            nx = abs(x - lamp_cx) / lamp_rx
            ny = abs(y - lamp_cy) / lamp_ry
            if (nx ** 2.25 + ny ** 2.25) <= 1.0:
                lamp_mask.add((x, y))

    lamp_mask = prune_spurs(lamp_mask, passes=1)

    for x, y in lamp_mask:
        if is_boundary(x, y, lamp_mask, W, H):
            put(px, x, y, amber[0])
            continue

        # Offset warm filament glow slightly toward top-left
        d_glow = math.hypot((x - 14.3) / 5.5, (y - 22.0) / 4.0)
        if d_glow <= 0.28:
            c = cream[6]
        elif d_glow <= 0.46:
            c = brass[5]
        elif d_glow <= 0.66:
            c = amber[5]
        elif d_glow <= 0.85:
            # Subtle vertical ribbed amber glass texture
            if x in (11, 17) and y <= 24:
                c = amber[5]
            else:
                c = amber[4]
        else:
            if x < 14 and y < 24:
                c = amber[3]
            elif x < 17 and y < 25:
                c = amber[2]
            else:
                c = amber[1]
        put(px, x, y, c)

    # Crisp glass specular glint on upper-left curve of squat amber lamp
    for gx, gy in ((10, 21), (11, 21)):
        if (gx, gy) in lamp_mask and not is_boundary(gx, gy, lamp_mask, W, H):
            put(px, gx, gy, cream[6])

    # Tiny antique brass bottom finial button under the squat amber globe
    finial_pts = {
        (14, 27): brass[4],
        (15, 27): brass[3],
        (16, 27): brass[1],
        (14, 28): brass[0],
        (15, 28): brass[0],
        (16, 28): brass[0],
    }
    for (fx, fy), fc in finial_pts.items():
        put(px, fx, fy, fc)

    # ------------------------------------------------------------------
    # 5. Broad green glass shade tilting over the squat amber lamp
    #    Tilted ~14.5 deg (left tip low at x=2,y=20; right tip high at x=25,y=14)
    # ------------------------------------------------------------------
    rim_cx, rim_cy = 13.7, 17.0
    cos_t = 0.9681   # cos(-14.5 deg)
    sin_t = -0.2504  # sin(-14.5 deg)
    half_w = 12.1

    shade_mask = set()
    shade_uv = {}

    for y in range(6, 23):
        for x in range(1, 27):
            dx = x - rim_cx
            dy = y - rim_cy
            # u: along tilted rim (left-down to right-up); v: downward normal
            u = dx * cos_t + dy * sin_t
            v = -dx * sin_t + dy * cos_t
            s = u / half_w
            if abs(s) <= 1.0:
                one_m_s2 = max(0.0, 1.0 - s * s)
                v_bot = 2.85 * math.sqrt(one_m_s2)
                v_top = -9.1 * (one_m_s2 ** 0.60)
                if v_top <= v <= v_bot:
                    shade_mask.add((x, y))
                    shade_uv[(x, y)] = (u, v, v_top, v_bot)

    shade_mask = prune_spurs(shade_mask, passes=1)

    for x, y in shade_mask:
        if is_boundary(x, y, shade_mask, W, H):
            put(px, x, y, green[0])
            continue

        u, v, v_top, v_bot = shade_uv[(x, y)]

        # Rolled cased-glass front lip highlight (1px inside bottom rim)
        if v >= v_bot - 1.25:
            if -3.5 <= u <= 5.5:
                # Warm translucent inner opal glow directly above the amber lamp
                c = straw[4] if (-0.5 <= u <= 3.0) else green[5]
            elif u < -3.5:
                c = green[4] if u > -9.0 else green[3]
            else:
                c = green[3] if u < 9.0 else green[2]
            put(px, x, y, c)
            continue

        # Broad glossy green glass top plane (lit from top-left)
        # Curved specular sheen streak on top-left dome facet
        spec_curve = -5.6 + 0.12 * ((u + 5.2) ** 2)
        in_main_spec = (-8.0 <= u <= -2.2) and (abs(v - spec_curve) <= 0.85)
        in_hot_glint = (-6.4 <= u <= -4.2) and (abs(v - spec_curve) <= 0.50)
        in_sec_spec = (-10.0 <= u <= -8.6) and (-3.6 <= v <= -1.6)

        if in_hot_glint:
            c = teal[5] if x % 2 == 0 else cream[6]
        elif in_main_spec or in_sec_spec:
            c = green[5]
        elif u < -9.2:
            c = green[3] if v < -1.0 else green[2]
        elif u < -1.8:
            c = green[4] if v < 0.8 else green[3]
        elif u < 3.8:
            # Subtle translucent warmth near lower middle above hot bulb
            c = green[3] if v < 1.2 else green[4]
        elif u < 8.2:
            c = green[2]
        else:
            # Shaded right slope with subtle 1px bounce highlight near right edge
            c = green[2] if u > 10.2 else green[1]

        put(px, x, y, c)

    # Soften the 1px contact shadow on the amber lamp immediately below the shade lip
    for x, y in lamp_mask:
        if (x, y) not in shade_mask and (x, y - 1) in shade_mask:
            if not is_boundary(x, y, lamp_mask, W, H):
                put(px, x, y, amber[2] if x < 17 else amber[1])

    # ------------------------------------------------------------------
    # 6. Tilted brass fitter cap, incoming upper stem hook & tilt screw
    #    Sits cleanly atop the crown of the tilted green glass shade
    # ------------------------------------------------------------------
    cap_cx, cap_cy = 11.5, 8.0
    cap_mask = set()
    for y in range(5, 11):
        for x in range(8, 16):
            dx = x - cap_cx
            dy = y - cap_cy
            cu = dx * cos_t + dy * sin_t
            cv = -dx * sin_t + dy * cos_t
            if (cu / 3.1) ** 2 + (cv / 1.75) ** 2 <= 1.0:
                cap_mask.add((x, y))

    upper_hook = {(x, y) for (x, y) in stem_and_boss if x <= 17 and y <= 8}
    top_brass = cap_mask | upper_hook

    for x, y in top_brass:
        if is_boundary(x, y, top_brass, W, H):
            put(px, x, y, brass[0])
            continue

        if (x, y) in cap_mask and y >= 7:
            dx = x - cap_cx
            dy = y - cap_cy
            cu = dx * cos_t + dy * sin_t
            # 1px collar ring where gooseneck tube meets flared shade cap
            if y == 7 and 10 <= x <= 13:
                c = brass[2] if cu < 0 else brass[1]
            elif cu < -0.7:
                c = brass[5]
            elif cu < 0.7:
                c = brass[4] if y == 7 else brass[3]
            else:
                c = brass[2] if cu < 1.7 else brass[1]
        else:
            sx, sy = nearest_spine.get((x, y), (x, y))
            lit = -0.707 * (x - sx) - 0.707 * (y - sy)
            if lit > 0.25:
                c = brass[5]
            elif lit > -0.2:
                c = brass[3]
            else:
                c = brass[2]
        put(px, x, y, c)

    # Small side brass tilt-adjustment key / thumb-screw on the fitter cap
    put(px, 15, 6, brass[0])
    put(px, 15, 7, brass[4])
    put(px, 16, 7, brass[0])
    put(px, 15, 8, brass[0])

    return img


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in the locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-library-reading-sconce"
    img = draw_reading_sconce()
    validate_sprite(img, (32, 48))

    out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()