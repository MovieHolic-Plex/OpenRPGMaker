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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(px, x, y, color):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = color


def clamp(val, lo, hi):
    return lo if val < lo else (hi if val > hi else val)


def draw_shadow_ellipse(px, cx, cy, rx, ry, outer_col, inner_col):
    for y in range(32):
        for x in range(32):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d2 = nx * nx + ny * ny
            if d2 <= 0.58:
                px[x, y] = inner_col
            elif d2 <= 1.0:
                if px[x, y][3] == 0:
                    px[x, y] = outer_col


def cubic_bezier(p0, p1, p2, p3, t):
    u = 1.0 - t
    b0 = u * u * u
    b1 = 3.0 * u * u * t
    b2 = 3.0 * u * t * t
    b3 = t * t * t
    return (
        b0 * p0[0] + b1 * p1[0] + b2 * p2[0] + b3 * p3[0],
        b0 * p0[1] + b1 * p1[1] + b2 * p2[1] + b3 * p3[1],
    )


def draw_leaf_blade(px, p0, p1, p2, p3, w_base, w_mid, w_tip, ramp, light_boost=0.0):
    samples = []
    steps = 96
    for i in range(steps + 1):
        t = i / steps
        pt = cubic_bezier(p0, p1, p2, p3, t)
        t_prev = max(0.0, t - 0.01)
        t_next = min(1.0, t + 0.01)
        pa = cubic_bezier(p0, p1, p2, p3, t_prev)
        pb = cubic_bezier(p0, p1, p2, p3, t_next)
        tx = pb[0] - pa[0]
        ty = pb[1] - pa[1]
        tlen = math.hypot(tx, ty) or 1.0
        tx /= tlen
        ty /= tlen
        # Normal pointing toward top-left (-0.7, -0.7)
        nx1, ny1 = -ty, tx
        nx2, ny2 = ty, -tx
        if nx1 * (-0.65) + ny1 * (-0.75) >= nx2 * (-0.65) + ny2 * (-0.75):
            nx, ny = nx1, ny1
        else:
            nx, ny = nx2, ny2
        arch = math.sin(math.pi * (t ** 0.78))
        hw = w_base * ((1.0 - t) ** 1.2) + w_mid * arch + w_tip * (t ** 1.6)
        samples.append((t, pt[0], pt[1], nx, ny, hw))

    mask = [[False] * 32 for _ in range(32)]
    meta = [[None] * 32 for _ in range(32)]

    for y in range(32):
        for x in range(32):
            best_d = 999.0
            best_info = None
            for t, bx, by, nx, ny, hw in samples:
                dx = x - bx
                dy = y - by
                d = math.hypot(dx, dy)
                if d < best_d:
                    best_d = d
                    side = dx * nx + dy * ny
                    best_info = (t, d, side, hw)
            if best_info is not None:
                t, d, side, hw = best_info
                if d <= hw:
                    mask[y][x] = True
                    meta[y][x] = (t, side / max(0.45, hw))

    for y in range(32):
        for x in range(32):
            if not mask[y][x]:
                continue
            is_border = False
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nxp, nyp = x + ox, y + oy
                if not (0 <= nxp < 32 and 0 <= nyp < 32) or not mask[nyp][nxp]:
                    is_border = True
                    break
            if is_border:
                px[x, y] = ramp[0]
            else:
                t, v = meta[y][x]
                # v > 0 is the top-left-facing lit slope; v ~ 0 is central midrib channel
                if abs(v) < 0.16 and 0.12 < t < 0.85:
                    idx = 3 if light_boost >= 0 else 2
                else:
                    val = 3.4 + 1.85 * v + light_boost + 0.35 * math.sin(math.pi * t)
                    idx = int(round(clamp(val, 1, len(ramp) - 1)))
                px[x, y] = ramp[idx]


def build_white_hyacinth_pot():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    blue = PAL["blue"]
    soil = PAL["soil"]
    foliage = PAL["foliage"]
    white = PAL["white"]
    cream = PAL["cream"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Ground contact shadow
    draw_shadow_ellipse(px, 15.5, 28.6, 8.2, 2.0, pavement[0], ink[0])

    # 2. Squat cobalt pot: tapered plain front body (y = 19..29)
    cx = 15.5
    pot_mask = [[False] * 32 for _ in range(32)]
    pot_hw = {}
    for y in range(19, 30):
        t = (y - 19.0) / 9.0
        # Taper cleanly from hw=8.2 under lip down to hw=5.8 at base with curved bottom arc
        hw = 8.2 - 2.3 * min(1.0, t)
        pot_hw[y] = hw
        for x in range(32):
            dx = x - cx
            if abs(dx) <= hw:
                # Curved 3/4 cylinder bottom
                bot_curve = 27.3 + 1.65 * math.sqrt(max(0.0, 1.0 - (dx / hw) ** 2))
                if y <= bot_curve:
                    pot_mask[y][x] = True

    for y in range(19, 30):
        hw = pot_hw[y]
        for x in range(32):
            if not pot_mask[y][x]:
                continue
            is_edge = False
            for ox, oy in ((-1, 0), (1, 0), (0, 1)):
                nxp, nyp = x + ox, y + oy
                if not (0 <= nxp < 32 and 0 <= nyp < 32) or not pot_mask[nyp][nxp]:
                    is_edge = True
                    break
            if is_edge:
                px[x, y] = blue[0]
            else:
                u = (x - cx) / hw
                if u < -0.62:
                    col = blue[3]
                elif u < -0.28:
                    col = blue[5] if (-0.46 <= u <= -0.34 and 23 <= y <= 26) else blue[4]
                elif u < 0.16:
                    col = blue[3]
                elif u < 0.56:
                    col = blue[2]
                else:
                    col = blue[1]
                px[x, y] = col

    # 3. Flared lip (y = 15..21) and dark potting soil opening
    lip_cx, lip_cy = 15.5, 17.8
    lip_rx, lip_ry = 10.3, 2.5
    lip_mask = [[False] * 32 for _ in range(32)]
    for y in range(15, 22):
        for x in range(32):
            dx = (x - lip_cx) / lip_rx
            top_d = dx * dx + ((y - lip_cy) / lip_ry) ** 2
            bot_d = dx * dx + ((y - (lip_cy + 1.35)) / lip_ry) ** 2
            mid_band = abs(x - lip_cx) <= lip_rx and lip_cy <= y <= lip_cy + 1.35
            if top_d <= 1.0 or bot_d <= 1.0 or mid_band:
                lip_mask[y][x] = True

    # Under-lip cast shadow onto upper pot front
    for y in range(20, 23):
        for x in range(32):
            if pot_mask[y][x] and not lip_mask[y][x] and px[x, y] != blue[0]:
                if (y - 1 >= 0 and lip_mask[y - 1][x]) or (y - 2 >= 0 and lip_mask[y - 2][x]):
                    if y - 1 >= 0 and lip_mask[y - 1][x]:
                        px[x, y] = blue[0] if x >= 16 else blue[1]
                    elif x >= 15:
                        px[x, y] = blue[1]

    def render_lip_pixel(x, y):
        is_edge = False
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nxp, nyp = x + ox, y + oy
            if not (0 <= nxp < 32 and 0 <= nyp < 32) or not lip_mask[nyp][nxp]:
                is_edge = True
                break
        if is_edge:
            px[x, y] = blue[0]
            return
        u = (x - lip_cx) / lip_rx
        top_d = u * u + ((y - lip_cy) / lip_ry) ** 2
        if top_d <= 0.88:
            # Top rim plane of flared lip
            if u < -0.25:
                px[x, y] = blue[5] if y <= 18 else blue[4]
            elif u < 0.35:
                px[x, y] = blue[4] if y <= 17 else blue[3]
            else:
                px[x, y] = blue[2]
        else:
            # Front vertical face of flared lip
            if u < -0.55:
                px[x, y] = blue[3]
            elif u < -0.15:
                px[x, y] = blue[5] if (-0.42 <= u <= -0.25) else blue[4]
            elif u < 0.30:
                px[x, y] = blue[3]
            elif u < 0.68:
                px[x, y] = blue[2]
            else:
                px[x, y] = blue[1]

    for y in range(15, 22):
        for x in range(32):
            if lip_mask[y][x]:
                render_lip_pixel(x, y)

    # Potting soil inside top ellipse
    soil_rx, soil_ry = 7.6, 1.55
    for y in range(16, 20):
        for x in range(32):
            dx = (x - lip_cx) / soil_rx
            dy = (y - (lip_cy + 0.15)) / soil_ry
            if dx * dx + dy * dy <= 1.0:
                if dy < -0.35:
                    px[x, y] = blue[1] if dx < 0 else blue[0]
                else:
                    s_idx = 2 if (x + y) % 3 == 0 else (3 if x < 14 and y == 18 else 1)
                    if 13 <= x <= 18:
                        s_idx = 0
                    px[x, y] = soil[s_idx]

    # 4. Two broad green hyacinth leaves framing the central spike
    # Left broad curved leaf
    draw_leaf_blade(
        px,
        p0=(12.2, 18.4),
        p1=(7.8, 15.2),
        p2=(4.6, 10.6),
        p3=(3.4, 5.8),
        w_base=2.2,
        w_mid=3.35,
        w_tip=0.45,
        ramp=foliage,
        light_boost=0.45,
    )
    # Right broad curved leaf
    draw_leaf_blade(
        px,
        p0=(18.8, 18.4),
        p1=(23.2, 15.4),
        p2=(26.4, 11.0),
        p3=(27.6, 6.4),
        w_base=2.2,
        w_mid=3.35,
        w_tip=0.45,
        ramp=foliage,
        light_boost=-0.15,
    )

    # Short sturdy flower stem base emerging from soil
    for y in range(15, 19):
        for x in range(14, 18):
            if x == 14:
                px[x, y] = foliage[4]
            elif x == 15:
                px[x, y] = foliage[3]
            elif x == 16:
                px[x, y] = foliage[2]
            else:
                px[x, y] = foliage[0]

    # 5. Dense white hyacinth spike between the two leaves
    florets = [
        (15.5, 2.7, 2.05),
        (13.3, 4.4, 2.15), (15.6, 4.1, 2.20), (17.8, 4.5, 2.15),
        (11.8, 6.7, 2.20), (14.3, 6.4, 2.25), (16.8, 6.4, 2.25), (19.2, 6.8, 2.15),
        (11.0, 9.1, 2.25), (13.4, 8.9, 2.30), (15.8, 8.9, 2.30), (18.2, 9.0, 2.25), (20.1, 9.3, 2.10),
        (11.0, 11.6, 2.25), (13.5, 11.4, 2.30), (16.0, 11.4, 2.30), (18.4, 11.5, 2.25), (20.1, 11.8, 2.10),
        (11.4, 14.0, 2.20), (13.9, 13.9, 2.25), (16.5, 13.9, 2.25), (19.0, 14.1, 2.15),
        (12.4, 16.1, 2.10), (15.3, 16.3, 2.20), (18.1, 16.1, 2.10),
    ]

    spike_mask = [[False] * 32 for _ in range(32)]
    spike_info = [[None] * 32 for _ in range(32)]

    for y in range(1, 19):
        for x in range(8, 24):
            dists = []
            for fx, fy, fr in florets:
                dx = x - fx
                dy = y - fy
                raw_d = math.hypot(dx, dy)
                ang = math.atan2(dy, dx)
                # Subtle 4-petal star modulation per floret
                star_r = fr * (1.0 + 0.11 * math.cos(4.0 * ang))
                norm_d = raw_d / star_r
                dists.append((norm_d, raw_d, dx, dy, fx, fy))
            dists.sort(key=lambda item: item[0])
            best = dists[0]
            second = dists[1]
            if best[0] <= 1.0:
                spike_mask[y][x] = True
                spike_info[y][x] = (best, second[0] - best[0])

    for y in range(1, 19):
        for x in range(8, 24):
            if not spike_mask[y][x]:
                continue
            is_outline = False
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nxp, nyp = x + ox, y + oy
                if not spike_mask[nyp][nxp]:
                    is_outline = True
                    break
            if is_outline:
                px[x, y] = white[0]
                continue

            (norm_d, raw_d, dx, dy, fx, fy), gap = spike_info[y][x]
            gx = (x - 15.5) / 5.8
            gy = (y - 9.2) / 8.0
            g_light = -0.58 * gx - 0.42 * gy

            if raw_d < 0.56:
                # Recessed floret throat
                px[x, y] = cream[4] if g_light > 0.05 else white[2]
            elif gap < 0.20:
                # Soft crevice shadow between tightly packed florets
                px[x, y] = white[3] if g_light > 0.35 else (white[2] if g_light > -0.2 else white[1])
            else:
                l_light = -0.45 * dx - 0.45 * dy
                shade = int(round(clamp(4.45 + 1.35 * g_light + 0.85 * l_light, 2, 6)))
                px[x, y] = white[shade]

    # 6. Re-assert front lower rim of cobalt flared lip so leaves & spike sit inside the pot
    for y in range(19, 22):
        for x in range(5, 27):
            if lip_mask[y][x]:
                dx = (x - lip_cx) / soil_rx
                dy = (y - (lip_cy + 0.15)) / soil_ry
                if dx * dx + dy * dy > 1.0:
                    render_lip_pixel(x, y)

    return img


def build_rhubarb_leaf_cast_seat():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    draw = ImageDraw.Draw(img)

    midori = PAL["midori"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Ground contact shadow under three stout feet and low cast-stone belly
    draw_shadow_ellipse(px, 15.5, 25.4, 11.2, 2.6, pavement[0], pavement[0])
    draw_shadow_ellipse(px, 6.5, 25.2, 4.0, 1.7, pavement[0], ink[0])
    draw_shadow_ellipse(px, 24.5, 25.2, 4.0, 1.7, pavement[0], ink[0])
    draw_shadow_ellipse(px, 15.5, 28.8, 5.2, 1.8, pavement[0], ink[0])

    # Helper to draw a stout cylindrical cast-stone foot
    def draw_stout_foot(x0, x1, y_top, y_bot, light_shift):
        foot_cx = 0.5 * (x0 + x1)
        foot_hw = 0.5 * (x1 - x0)
        fmask = [[False] * 32 for _ in range(32)]
        for y in range(y_top, y_bot + 1):
            for x in range(x0, x1 + 1):
                dx = (x - foot_cx) / max(1.0, foot_hw)
                bot_lim = (y_bot - 1.1) + 1.15 * math.sqrt(max(0.0, 1.0 - dx * dx))
                if y <= bot_lim:
                    fmask[y][x] = True
        for y in range(y_top, y_bot + 1):
            for x in range(x0, x1 + 1):
                if not fmask[y][x]:
                    continue
                is_edge = (
                    x == x0
                    or x == x1
                    or (y + 1 <= 31 and not fmask[y + 1][x])
                )
                if is_edge:
                    px[x, y] = midori[0]
                else:
                    u = (x - foot_cx) / max(1.0, foot_hw)
                    shade = int(round(clamp(3.6 - 1.8 * u + light_shift, 1, 5)))
                    px[x, y] = midori[shade]

    # 2. Three stout stone feet (left wing foot, right wing foot, front-center foot)
    draw_stout_foot(4, 9, 17, 25, 0.4)
    draw_stout_foot(22, 27, 17, 25, -0.5)
    draw_stout_foot(12, 19, 21, 29, 0.1)

    # 3. Broad cordate rhubarb stone leaf contour (k = int(abs(x - 15.5)) for k = 0..13)
    # Deep V-notch at the back (k=0..4 dips from y=4 down to y=9)
    y_back_tbl = [9, 8, 6, 5, 4, 4, 4, 5, 5, 6, 7, 8, 10, 12]
    # Wavy broad margins advancing into central front lobe
    y_front_tbl = [20, 20, 19, 19, 18, 17, 17, 17, 17, 17, 16, 16, 15, 14]
    # Slab front thickness: 3px along side wings, curling down 4-5px over the front foot at k=0..3
    slab_drop_tbl = [4, 4, 4, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 2]

    top_mask = [[False] * 32 for _ in range(32)]
    slab_mask = [[False] * 32 for _ in range(32)]

    for x in range(2, 30):
        k = int(abs(x - 15.5))
        yb = y_back_tbl[k]
        yf = y_front_tbl[k]
        drop = slab_drop_tbl[k]
        for y in range(yb, yf + 1):
            top_mask[y][x] = True
        for y in range(yf + 1, yf + drop + 1):
            slab_mask[y][x] = True

    # Also show 2px inner cast-stone wall inside the deep back notch (k=0..3)
    notch_wall = [[False] * 32 for _ in range(32)]
    for x in range(12, 20):
        k = int(abs(x - 15.5))
        yb = y_back_tbl[k]
        for y in range(max(5, yb - 2), yb):
            # Only inside the V-notch wall below neighboring lobe height
            if y >= y_back_tbl[min(13, k + 1)]:
                notch_wall[y][x] = True

    for y in range(4, 12):
        for x in range(12, 20):
            if notch_wall[y][x]:
                if y - 1 >= 0 and not notch_wall[y - 1][x]:
                    px[x, y] = midori[0]
                else:
                    px[x, y] = midori[2] if x >= 16 else midori[1]

    # Cast under-slab contact shadow onto top of the three stout feet
    for x in range(4, 10):
        k = int(abs(x - 15.5))
        under_y = y_front_tbl[k] + slab_drop_tbl[k] + 1
        for sy in (under_y, under_y + 1):
            if 0 <= sy < 32 and px[x, sy] != (0, 0, 0, 0) and px[x, sy] != midori[0]:
                px[x, sy] = midori[0] if sy == under_y else midori[1]

    for x in range(22, 28):
        k = int(abs(x - 15.5))
        under_y = y_front_tbl[k] + slab_drop_tbl[k] + 1
        for sy in (under_y, under_y + 1):
            if 0 <= sy < 32 and px[x, sy] != (0, 0, 0, 0) and px[x, sy] != midori[0]:
                px[x, sy] = midori[0] if sy == under_y else midori[1]

    for x in range(12, 20):
        k = int(abs(x - 15.5))
        under_y = y_front_tbl[k] + slab_drop_tbl[k] + 1
        for sy in (under_y, under_y + 1):
            if 0 <= sy < 32 and px[x, sy] != (0, 0, 0, 0) and px[x, sy] != midori[0]:
                px[x, sy] = midori[0] if sy == under_y else midori[1]

    # 4. Render front slab edge & curled front lobe over the front foot
    for y in range(13, 26):
        for x in range(2, 30):
            if not slab_mask[y][x]:
                continue
            k = int(abs(x - 15.5))
            yf = y_front_tbl[k]
            yb_slab = yf + slab_drop_tbl[k]
            is_bottom = (y == yb_slab)
            is_side_out = (
                (x - 1 < 2 or (not slab_mask[y][x - 1] and not top_mask[y][x - 1]))
                or (x + 1 > 29 or (not slab_mask[y][x + 1] and not top_mask[y][x + 1]))
            )
            if is_bottom or is_side_out:
                px[x, y] = midori[0]
            else:
                dy_s = y - yf
                if k <= 3:
                    # Curled lobe rolling downward over the front foot
                    if dy_s == 1:
                        px[x, y] = midori[6] if x <= 15 else midori[5]
                    elif dy_s == 2:
                        px[x, y] = midori[4] if x <= 16 else midori[3]
                    else:
                        px[x, y] = midori[2] if x <= 15 else midori[1]
                else:
                    # Thick cast-stone slab edge
                    if x < 12:
                        px[x, y] = midori[4] if dy_s == 1 else midori[3]
                    else:
                        px[x, y] = midori[2] if dy_s == 1 else midori[1]

    # 5. Render broad dished green-gray stone leaf top plane
    for y in range(4, 22):
        for x in range(2, 30):
            if not top_mask[y][x]:
                continue
            # Top/side exterior outline (front edge blends smoothly over into the thick slab/curl)
            is_ext_outline = False
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nxp, nyp = x + ox, y + oy
                if not (0 <= nxp < 32 and 0 <= nyp < 32):
                    is_ext_outline = True
                    break
                if not top_mask[nyp][nxp] and not slab_mask[nyp][nxp] and not notch_wall[nyp][nxp]:
                    is_ext_outline = True
                    break
            # Outline the back notch cleanly too
            if y - 1 >= 0 and notch_wall[y - 1][x]:
                is_ext_outline = True

            if is_ext_outline:
                px[x, y] = midori[0]
                continue

            k = int(abs(x - 15.5))
            yf = y_front_tbl[k]

            # Concave seat basin in middle, raised outer lobes and rolled front lobe crest
            dish_dx = (x - 15.5) / 11.0
            dish_dy = (y - 12.8) / 5.5
            dish_r2 = dish_dx * dish_dx + dish_dy * dish_dy

            # Top-left directional stone lighting + dished concavity
            light = 5.1 - 0.95 * dish_dx - 0.55 * dish_dy + 0.75 * min(1.2, dish_r2)

            # Front rolled crest highlight before dropping into slab/curled lobe
            if y == yf:
                if k <= 3:
                    light = 6.7 if x <= 15 else 5.8
                else:
                    light = 6.2 if x < 14 else 5.0
            elif y == yf - 1 and k <= 3:
                light = 6.2 if x <= 15 else 5.4

            # Top-left rim highlight along the left rear lobe & wing
            if x <= 11 and (y - 1 >= 0 and not top_mask[y - 1][x] or x - 1 >= 0 and not top_mask[y][x - 1]):
                light = max(light, 6.6)

            shade = int(round(clamp(light, 2, 7)))
            px[x, y] = midori[shade]

    # 6. Carved rhubarb leaf veins & subtle cast-stone pitting on top surface
    # Central midrib from base of back notch down to front curled lobe crest
    for y in range(10, 20):
        if top_mask[y][15] and px[15, y] != midori[0]:
            px[15, y] = midori[3]
        if top_mask[y][16] and px[16, y] != midori[0]:
            px[16, y] = midori[6] if y >= 17 else midori[5]

    # Branching carved stone lateral veins (groove + adjacent lit stone bevel)
    vein_segments = [
        # Upper left & right veins into rear/mid lobes
        [(14, 12), (12, 11), (10, 10), (8, 9), (6, 8)],
        [(17, 12), (19, 11), (21, 10), (23, 9), (25, 8)],
        # Lower left & right veins into broad wings
        [(14, 15), (12, 15), (10, 14), (8, 14), (5, 13)],
        [(17, 15), (19, 15), (21, 14), (23, 14), (26, 13)],
    ]
    for seg in vein_segments:
        for vx, vy in seg:
            if top_mask[vy][vx] and px[vx, vy] != midori[0]:
                px[vx, vy] = midori[3]
            if vy + 1 < 32 and top_mask[vy + 1][vx] and px[vx, vy + 1] != midori[0]:
                px[vx, vy + 1] = midori[6] if vx < 16 else midori[5]

    # Subtle weathered stone speckles
    speckles = [
        (7, 11, 6), (9, 7, 7), (22, 7, 4), (24, 11, 3),
        (11, 16, 3), (20, 16, 3), (6, 15, 5), (25, 15, 3),
    ]
    for sx, sy, s_idx in speckles:
        if top_mask[sy][sx] and px[sx, sy] != midori[0]:
            px[sx, sy] = midori[s_idx]

    # Use draw.point explicitly for crisp curled-lip corner highlight pixels
    draw.point([(14, 20), (15, 20)], fill=midori[7])

    return img


def build_cut_leek_stool():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    cream = PAL["cream"]
    moss = PAL["moss"]
    foliage = PAL["foliage"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Broad soft ground contact shadow under flared green leek-tip foot
    draw_shadow_ellipse(px, 15.5, 27.6, 11.8, 2.5, pavement[0], ink[0])
    draw_shadow_ellipse(px, 7.5, 26.8, 4.5, 1.6, pavement[0], ink[0])
    draw_shadow_ellipse(px, 23.5, 26.8, 4.5, 1.6, pavement[0], ink[0])

    # 2. Flared green leek tips forming a broad foot (5 thick splayed blades, back-to-front)
    # Far-left flared leek tip
    draw_leaf_blade(
        px,
        p0=(11.0, 20.0),
        p1=(8.2, 22.2),
        p2=(5.4, 24.0),
        p3=(3.2, 25.0),
        w_base=2.2,
        w_mid=2.3,
        w_tip=0.65,
        ramp=foliage,
        light_boost=0.45,
    )
    # Far-right flared leek tip
    draw_leaf_blade(
        px,
        p0=(20.0, 20.0),
        p1=(22.8, 22.2),
        p2=(25.6, 24.0),
        p3=(27.8, 25.0),
        w_base=2.2,
        w_mid=2.3,
        w_tip=0.65,
        ramp=foliage,
        light_boost=-0.45,
    )
    # Front-left flared leek tip
    draw_leaf_blade(
        px,
        p0=(12.2, 20.2),
        p1=(10.5, 23.5),
        p2=(8.8, 26.4),
        p3=(7.4, 28.2),
        w_base=2.4,
        w_mid=2.65,
        w_tip=0.75,
        ramp=foliage,
        light_boost=0.35,
    )
    # Front-right flared leek tip
    draw_leaf_blade(
        px,
        p0=(18.8, 20.2),
        p1=(20.5, 23.5),
        p2=(22.2, 26.4),
        p3=(23.6, 28.2),
        w_base=2.4,
        w_mid=2.65,
        w_tip=0.75,
        ramp=foliage,
        light_boost=-0.30,
    )
    # Prominent front-center flared leek tip
    draw_leaf_blade(
        px,
        p0=(15.5, 20.2),
        p1=(15.5, 23.6),
        p2=(15.5, 26.6),
        p3=(15.5, 29.0),
        w_base=2.6,
        w_mid=2.85,
        w_tip=0.75,
        ramp=foliage,
        light_boost=0.10,
    )

    # 3. Carved bundle of thick leeks (central column y = 13..21, x = 9..22)
    # Three thick bundled front stalks (left x=9..12, center x=13..18, right x=19..22)
    # transitioning seamlessly via V-shaped sheaths from pale cream shafts into the flared green tips
    stalks = [
        (9, 12, 0.35, 19.3),
        (13, 18, 0.15, 20.1),
        (19, 22, -0.45, 19.3),
    ]
    for sx0, sx1, l_shift, v_apex in stalks:
        scx = 0.5 * (sx0 + sx1)
        shw = max(1.0, 0.5 * (sx1 - sx0))
        for y in range(13, 23):
            for x in range(sx0, sx1 + 1):
                # Outer left/right bundle silhouette outline
                if x == 9:
                    px[x, y] = cream[0] if y <= 18 else foliage[0]
                    continue
                if x == 22:
                    px[x, y] = cream[0] if y <= 18 else foliage[0]
                    continue

                # Deep vertical carved grooves between bundled thick leek stalks
                is_groove = (x == 12 and sx0 == 9) or (x == 18 and sx0 == 13)
                u = (x - scx) / shw
                # V-shaped overlapping leek leaf-sheath boundary
                sheath_y = v_apex - 1.15 * abs(u)

                if y > sheath_y + 1.6:
                    # Let the flared green blades below remain uninterrupted except vertical groove crease
                    if is_groove and y <= 21:
                        px[x, y] = foliage[1]
                    continue

                if is_groove:
                    if y <= sheath_y - 0.4:
                        px[x, y] = cream[1] if x == 12 else cream[0]
                    elif y <= sheath_y + 0.8:
                        px[x, y] = moss[2]
                    else:
                        px[x, y] = foliage[1]
                    continue

                if y <= sheath_y - 0.7:
                    # Pale creamy-white bundled leek stalk shaft
                    shade = int(round(clamp(4.6 - 1.4 * u + l_shift, 2, 6)))
                    px[x, y] = cream[shade]
                elif y <= sheath_y + 0.35:
                    # Celadon/yellow-green leek sheath V-transition
                    m_shade = int(round(clamp(4.6 - 1.2 * u + l_shift, 3, 5)))
                    px[x, y] = moss[m_shade]
                else:
                    # Upper green sheath blending directly into flared green blade
                    f_shade = int(round(clamp(4.5 - 1.3 * u + l_shift, 2, 6)))
                    px[x, y] = foliage[f_shade]

    # 4. Round cream stool seat (y = 3..15, x = 6..25)
    seat_cx, seat_cy = 15.5, 7.6
    seat_rx, seat_ry = 9.5, 4.2
    seat_thick = 3.3

    seat_mask = [[False] * 32 for _ in range(32)]
    top_plane = [[False] * 32 for _ in range(32)]

    for y in range(2, 17):
        for x in range(5, 27):
            dx = (x - seat_cx) / seat_rx
            dy_top = (y - seat_cy) / seat_ry
            dy_bot = (y - (seat_cy + seat_thick)) / seat_ry
            in_top = (dx * dx + dy_top * dy_top) <= 1.0
            in_bot = (dx * dx + dy_bot * dy_bot) <= 1.0
            in_mid = abs(x - seat_cx) <= seat_rx and seat_cy <= y <= seat_cy + seat_thick
            if in_top or in_bot or in_mid:
                seat_mask[y][x] = True
            if in_top:
                top_plane[y][x] = True

    # Cast shadow from overhanging round seat onto top of bundled leeks
    for y in range(13, 18):
        for x in range(9, 23):
            if not seat_mask[y][x]:
                if (y - 1 >= 0 and seat_mask[y - 1][x]) or (y - 2 >= 0 and seat_mask[y - 2][x]):
                    if px[x, y] != (0, 0, 0, 0):
                        if y - 1 >= 0 and seat_mask[y - 1][x]:
                            px[x, y] = cream[0] if x in (9, 22, 18) else cream[1]
                        elif x >= 15 and px[x, y] != cream[0]:
                            px[x, y] = cream[2]

    # Render round cream stool seat
    for y in range(2, 17):
        for x in range(5, 27):
            if not seat_mask[y][x]:
                continue
            is_outline = False
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nxp, nyp = x + ox, y + oy
                if not seat_mask[nyp][nxp]:
                    is_outline = True
                    break
            if is_outline:
                px[x, y] = cream[0]
                continue

            u = (x - seat_cx) / seat_rx
            v = (y - seat_cy) / seat_ry
            r = math.hypot(u, v)

            if top_plane[y][x]:
                # Front bevel highlight separating top plane from thick side rim
                if y + 1 < 32 and not top_plane[y + 1][x]:
                    px[x, y] = cream[6] if u < 0.25 else cream[4]
                else:
                    # Smooth warm cream top with delicate carved concentric cut-leek rings
                    base = 6 if (u * (-0.6) + v * (-0.5) > 0.16) else 5
                    if u > 0.45 and v > 0.2:
                        base = 4
                    # Two subtle concentric cut-leek rings on top plane
                    if 0.30 <= r <= 0.40 or 0.62 <= r <= 0.71:
                        ring_col = cream[4] if (u < 0.15 and v < 0.15) else cream[3]
                        px[x, y] = ring_col
                    elif r < 0.14:
                        px[x, y] = cream[4]
                    else:
                        px[x, y] = cream[base]
            else:
                # Thick rounded front face of the cream stool seat
                if u < -0.62:
                    px[x, y] = cream[4]
                elif u < -0.18:
                    px[x, y] = cream[5]
                elif u < 0.25:
                    px[x, y] = cream[3]
                elif u < 0.62:
                    px[x, y] = cream[2]
                else:
                    px[x, y] = cream[1]

    return img


def validate_sprite(img, sprite_id, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-white-hyacinth-pot": build_white_hyacinth_pot(),
        "fa-rhubarb-leaf-cast-seat": build_rhubarb_leaf_cast_seat(),
        "fa-cut-leek-stool": build_cut_leek_stool(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()