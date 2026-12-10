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


PAL = {
    name: [hex_to_rgba(c) for c in shades]
    for name, shades in PALETTE_HEX.items()
}

VALID_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for shades in PAL.values()
    for rgba in shades
}


def set_px(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"RGB {(r, g, b)} at ({x}, {y}) is not in locked palette")


def draw_icebound_pail():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    blue = PAL["blue"]
    steel = PAL["steel"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow underneath the pail
    for y in range(26, 31):
        for x in range(5, 28):
            dx = (x - 16.0) / 9.4
            dy = (y - 28.2) / 2.2
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                set_px(px, w, h, x, y, pav[0] if d2 <= 0.62 else pav[1])

    # 2. Tapered blue pail mask & geometry
    cx = 15.5
    top_cy = 13.5
    bot_cy = 26.5
    top_rx, top_ry = 10.2, 3.2
    bot_rx, bot_ry = 7.3, 2.2

    pail_mask = set()
    for y in range(10, 30):
        for x in range(4, 28):
            in_top = ((x - cx) / top_rx) ** 2 + ((y - top_cy) / top_ry) ** 2 <= 1.0
            in_bot = ((x - cx) / bot_rx) ** 2 + ((y - bot_cy) / bot_ry) ** 2 <= 1.0
            in_body = False
            if top_cy <= y <= bot_cy:
                t = (y - top_cy) / (bot_cy - top_cy)
                rx_y = top_rx + (bot_rx - top_rx) * t
                if abs(x - cx) <= rx_y:
                    in_body = True
            elif y > bot_cy:
                # Connect tapered sides down to bottom ellipse tangent cleanly
                pass
            if in_top or in_bot or in_body:
                pail_mask.add((x, y))

    # Fill tapered pail front face & back rim
    for (x, y) in pail_mask:
        t = max(0.0, min(1.0, (y - top_cy) / (bot_cy - top_cy)))
        rx_y = top_rx + (bot_rx - top_rx) * t
        u = (x - cx) / max(1.0, rx_y)

        if u < -0.78:
            col = blue[2]
        elif u < -0.52:
            col = blue[4]
        elif u < -0.24:
            col = blue[5] if y < 24 else blue[4]
        elif u < 0.18:
            col = blue[3]
        elif u < 0.56:
            col = blue[2]
        else:
            col = blue[1]

        # Lower decorative stamped metal hoop / rib
        dx_norm = min(1.0, abs(x - cx) / max(1.0, rx_y))
        rib_y = round(21.8 + 2.1 * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm)))
        if y == rib_y:
            col = blue[1] if u >= 0.0 else blue[2]
        elif y == rib_y + 1:
            if -0.65 <= u < -0.15:
                col = blue[5]
            elif u < 0.25:
                col = blue[4]
            else:
                col = blue[2]

        set_px(px, w, h, x, y, col)

    # Material-matched dark blue outline on pail outer boundary
    for (x, y) in pail_mask:
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in pail_mask:
                is_edge = True
                break
        if is_edge:
            set_px(px, w, h, x, y, blue[0])

    # 3. Bulging solid white ice dome inside and rising high above the pail rim
    ice_mask = set()
    for y in range(6, 18):
        for x in range(6, 26):
            # Base seated inside rim ellipse
            in_mouth = ((x - cx) / 9.2) ** 2 + ((y - 13.5) / 2.7) ** 2 <= 1.0
            # Tall frozen dome rising above rim with pressurized right-front lobe
            dx_d = (x - 15.3) / 9.1
            dy_d = (y - 13.7) / 7.3
            lobe = 0.08 * math.exp(-(((x - 19.5) / 3.2) ** 2 + ((y - 10.5) / 3.5) ** 2))
            in_dome = (y <= 14) and ((dx_d * dx_d + dy_d * dy_d) <= 1.0 + lobe)

            # Clip bottom of dome to stay inside front rim curve (except at side crack)
            dx_r = min(1.0, abs(x - cx) / 9.3)
            front_rim_y = 13.5 + 2.8 * math.sqrt(max(0.0, 1.0 - dx_r * dx_r))
            if y <= front_rim_y and (in_mouth or in_dome):
                ice_mask.add((x, y))

    # Side crack breach wedge where expanding ice splits the front-right blue wall
    crack_ice = set()
    for y in range(14, 25):
        crack_cx = 20.8 - 0.20 * (y - 14) + (0.35 if y in (18, 19) else 0.0)
        hw = max(0.0, 2.05 - 0.19 * (y - 14))
        t = max(0.0, min(1.0, (y - top_cy) / (bot_cy - top_cy)))
        rx_y = top_rx + (bot_rx - top_rx) * t
        pail_right = cx + rx_y
        bulge_extra = 1.6 if 15 <= y <= 19 else (0.9 if y in (14, 20, 21) else 0.0)
        for x in range(17, 26):
            if abs(x - crack_cx) <= hw or (
                bulge_extra > 0 and crack_cx - hw <= x <= min(pail_right + bulge_extra, crack_cx + hw + 1.3)
            ):
                if y <= 23:
                    crack_ice.add((x, y))

    full_ice = ice_mask | crack_ice

    # Shade the solid white ice dome & protruding crack ice
    for (x, y) in full_ice:
        # Normal estimation for top-left lighting on solid ice dome
        nx = (x - 15.2) / 9.5
        ny = (y - 12.2) / 7.5
        light = -0.62 * nx - 0.68 * ny + 0.38

        if (x, y) in crack_ice and y >= 16:
            # Faceted ice wedge bursting out of the split wall
            crack_cx = 20.8 - 0.20 * (y - 14)
            if x <= crack_cx - 0.3 and y <= 19:
                col = wh[6]
            elif x <= crack_cx + 0.5:
                col = cw[5] if y <= 20 else cw[4]
            elif x <= crack_cx + 1.4:
                col = cw[3]
            else:
                col = cw[2] if y <= 18 else cw[1]
        else:
            if light > 0.72:
                col = wh[6]
            elif light > 0.48:
                col = cw[5]
            elif light > 0.22:
                col = cw[4]
            elif light > -0.04:
                col = cw[3]
            elif light > -0.26:
                col = cw[2]
            else:
                col = cw[1]

        set_px(px, w, h, x, y, col)

    # Crisp specular ice facets & internal frost fracture lines radiating toward the crack
    facet_highlights = [
        (11, 8), (12, 8), (13, 8), (10, 9), (11, 9), (12, 9), (13, 7), (14, 7),
        (9, 10), (10, 10), (15, 9), (16, 10), (18, 12), (19, 13), (20, 15), (20, 16), (20, 17),
    ]
    for fx, fy in facet_highlights:
        if (fx, fy) in full_ice:
            set_px(px, w, h, fx, fy, wh[6])

    frost_cracks = [
        (14, 9, cw[2]), (15, 10, cw[2]), (16, 11, cw[2]), (17, 12, cw[2]),
        (18, 13, cw[2]), (19, 14, cw[2]), (17, 10, cw[3]), (18, 10, cw[2]),
        (12, 11, cw[3]), (13, 12, cw[2]), (14, 12, cw[3]),
    ]
    for fx, fy, fcol in frost_cracks:
        if (fx, fy) in full_ice:
            set_px(px, w, h, fx, fy, fcol)

    # Outline ice dome where exposed to air or protruding past the cracked blue wall
    for (x, y) in full_ice:
        exposed = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in full_ice and (nx, ny) not in pail_mask:
                exposed = True
                break
        if exposed:
            set_px(px, w, h, x, y, cw[0])

    # 4. Front rolled rim of the blue pail (broken open across the side crack!)
    for x in range(5, 27):
        # Skip rolled rim across the burst crack opening (x = 19..23)
        if 19 <= x <= 23:
            continue
        dx_norm = min(1.0, abs(x - cx) / top_rx)
        y_front = round(top_cy + top_ry * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm)))
        if y_front >= 14:
            if x <= 7:
                rim_col = blue[3]
            elif x <= 14:
                rim_col = blue[5]
            elif x <= 18:
                rim_col = blue[4]
            else:
                rim_col = blue[2]
            set_px(px, w, h, x, y_front, rim_col)
            if (x, y_front + 1) in pail_mask:
                set_px(px, w, h, x, y_front + 1, blue[1] if x <= 16 else blue[0])
            # Crisp rim outer corners
            if x in (5, 26):
                set_px(px, w, h, x, y_front, blue[0])

    # Torn blue metal borders & stressed highlight flanking the side crack
    for y in range(15, 25):
        crack_cx = 20.8 - 0.20 * (y - 14) + (0.35 if y in (18, 19) else 0.0)
        hw = max(0.0, 2.05 - 0.19 * (y - 14))
        x_left_tear = math.floor(crack_cx - hw)
        x_right_tear = math.ceil(crack_cx + hw)
        if (x_left_tear, y) in pail_mask and (x_left_tear, y) not in crack_ice:
            set_px(px, w, h, x_left_tear, y, blue[0])
            if (x_left_tear - 1, y) in pail_mask and y >= 17:
                set_px(px, w, h, x_left_tear - 1, y, blue[5] if y <= 20 else blue[4])
        if (x_right_tear, y) in pail_mask and (x_right_tear, y) not in crack_ice:
            set_px(px, w, h, x_right_tear, y, blue[0])

    # Hairline crack tip extending down the blue metal below the ice wedge
    set_px(px, w, h, 19, 24, blue[0])
    set_px(px, w, h, 18, 25, blue[0])
    set_px(px, w, h, 18, 24, blue[4])

    # 5. Iron side ear lugs & raised iron bail handle arching above the ice dome
    # Side iron lugs riveted to upper pail sides
    left_lug = [
        (4, 12, steel[0]), (5, 12, steel[0]),
        (3, 13, steel[0]), (4, 13, steel[5]), (5, 13, steel[4]), (6, 13, steel[0]),
        (3, 14, steel[0]), (4, 14, steel[4]), (5, 14, steel[6]), (6, 14, steel[0]),
        (4, 15, steel[0]), (5, 15, steel[0]),
    ]
    right_lug = [
        (26, 12, steel[0]), (27, 12, steel[0]),
        (25, 13, steel[0]), (26, 13, steel[3]), (27, 13, steel[2]), (28, 13, steel[0]),
        (25, 14, steel[0]), (26, 14, steel[4]), (27, 14, steel[1]), (28, 14, steel[0]),
        (26, 15, steel[0]), (27, 15, steel[0]),
    ]
    for lx, ly, lcol in left_lug + right_lug:
        set_px(px, w, h, lx, ly, lcol)

    # Pixel-clean raised iron handle arch core (from left lug (4.5, 12) over y=2 to right lug (26.5, 12))
    handle_core = {}
    arch_points = [
        # Left ascending iron rod
        (4, 11, steel[4]), (5, 10, steel[5]), (5, 9, steel[5]),
        (6, 8, steel[5]), (6, 7, steel[5]), (7, 6, steel[6]),
        (8, 5, steel[6]), (9, 4, steel[6]), (10, 4, steel[5]),
        (11, 3, steel[6]), (12, 3, steel[5]),
        # Forged top-center iron grip sleeve (2px thick)
        (13, 2, steel[6]), (14, 2, steel[6]), (15, 2, steel[6]),
        (16, 2, steel[5]), (17, 2, steel[5]), (18, 2, steel[4]),
        (13, 3, steel[4]), (14, 3, steel[4]), (15, 3, steel[3]),
        (16, 3, steel[3]), (17, 3, steel[2]), (18, 3, steel[2]),
        # Right descending iron rod
        (19, 3, steel[4]), (20, 3, steel[4]),
        (21, 4, steel[4]), (22, 4, steel[3]), (23, 5, steel[3]),
        (24, 6, steel[3]), (25, 7, steel[3]), (25, 8, steel[2]),
        (26, 9, steel[2]), (26, 10, steel[2]), (27, 11, steel[2]),
    ]
    for hx, hy, hcol in arch_points:
        handle_core[(hx, hy)] = hcol

    # 4-connected dark iron outline around handle arch core
    for (hx, hy) in list(handle_core.keys()):
        for nx, ny in ((hx - 1, hy), (hx + 1, hy), (hx, hy - 1), (hx, hy + 1)):
            if (nx, ny) not in handle_core and ny <= 12:
                set_px(px, w, h, nx, ny, steel[0])

    for (hx, hy), hcol in handle_core.items():
        set_px(px, w, h, hx, hy, hcol)

    return img


def draw_crocus_in_snow():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    cw = PAL["coolwhite"]
    wh = PAL["white"]
    pav = PAL["pavement"]
    ink = PAL["ink"]
    rt = PAL["rooftile"]
    pk = PAL["pink"]
    fol = PAL["foliage"]
    org = PAL["orange"]
    yel = PAL["yellow"]

    # 1. Soft opaque contact shadow beneath the low snow oval
    for x in range(4, 29):
        set_px(px, w, h, x, 14, pav[1] if x in (4, 5, 27, 28) else pav[0])
    for x in range(6, 27):
        set_px(px, w, h, x, 15, pav[1] if x in (6, 7, 8, 24, 25, 26) else pav[0])

    # 2. Low oval of snow in 3/4 top-down view (y = 7..14, x = 1..30)
    snow_spans = {
        7: (9, 22),
        8: (5, 26),
        9: (3, 28),
        10: (2, 29),
        11: (1, 30),
        12: (1, 30),
        13: (2, 29),
        14: (5, 26),
    }
    snow_mask = set()
    for sy, (x0, x1) in snow_spans.items():
        for sx in range(x0, x1 + 1):
            snow_mask.add((sx, sy))

    for (sx, sy) in snow_mask:
        # Shade top snow surface vs front drift thickness with top-left sunlight
        if sy <= 9:
            col = wh[6] if sx <= 19 else cw[5]
        elif sy == 10:
            if sx <= 14:
                col = wh[6]
            elif sx <= 23:
                col = cw[5]
            else:
                col = cw[4]
        elif sy == 11:
            if sx <= 10:
                col = cw[5]
            elif sx <= 21:
                col = cw[4]
            else:
                col = cw[3]
        elif sy == 12:
            if sx <= 12:
                col = cw[4]
            elif sx <= 22:
                col = cw[3]
            else:
                col = cw[2]
        else:
            col = cw[2] if sx <= 15 else cw[1]
        set_px(px, w, h, sx, sy, col)

    # Outline snow oval with coolwhite[0]
    for (sx, sy) in snow_mask:
        is_edge = False
        for nx, ny in ((sx - 1, sy), (sx + 1, sy), (sx, sy - 1), (sx, sy + 1)):
            if (nx, ny) not in snow_mask:
                is_edge = True
                break
        if is_edge:
            set_px(px, w, h, sx, sy, cw[0])

    # Subtle snow surface drift highlights
    for sx, sy in ((7, 10), (8, 10), (9, 10), (10, 11), (11, 11), (19, 10), (20, 10)):
        set_px(px, w, h, sx, sy, wh[6])

    # 3. Snow breakthrough craters where stems & blades push up through the crust
    craters = [
        # Left breakthrough hollow & pushed-up snow rim
        (3, 10, cw[2]), (6, 10, cw[1]),
        (3, 11, wh[6]), (4, 11, wh[6]), (5, 11, cw[5]), (6, 11, cw[3]),
        # Center breakthrough hollow & pushed-up snow rim
        (12, 11, cw[2]), (13, 11, cw[1]), (18, 11, cw[1]), (19, 11, cw[2]),
        (13, 12, wh[6]), (14, 12, wh[6]), (15, 12, wh[6]), (16, 12, cw[5]), (17, 12, cw[4]), (18, 12, cw[3]),
        # Right breakthrough hollow & pushed-up snow rim
        (25, 10, cw[2]), (28, 10, cw[1]),
        (25, 11, wh[6]), (26, 11, wh[6]), (27, 11, cw[5]), (28, 11, cw[3]),
    ]
    for cx_p, cy_p, ccol in craters:
        set_px(px, w, h, cx_p, cy_p, ccol)

    # 4. Two dark blade-shaped leaves curving out to frame the central bloom
    left_blade = [
        (9, 2, fol[0]),
        (9, 3, fol[0]), (10, 3, fol[3]),
        (9, 4, fol[0]), (10, 4, fol[3]), (11, 4, fol[0]),
        (9, 5, fol[0]), (10, 5, fol[3]), (11, 5, fol[2]),
        (10, 6, fol[0]), (11, 6, fol[3]), (12, 6, fol[1]),
        (10, 7, fol[0]), (11, 7, fol[2]), (12, 7, fol[1]),
        (11, 8, fol[0]), (12, 8, fol[2]), (13, 8, fol[1]),
        (11, 9, fol[0]), (12, 9, fol[2]), (13, 9, fol[1]),
        (12, 10, fol[0]), (13, 10, fol[1]),
        (13, 11, fol[0]),
    ]
    right_blade = [
        (22, 2, fol[0]),
        (21, 3, fol[3]), (22, 3, fol[0]),
        (20, 4, fol[0]), (21, 4, fol[3]), (22, 4, fol[0]),
        (20, 5, fol[2]), (21, 5, fol[1]), (22, 5, fol[0]),
        (19, 6, fol[2]), (20, 6, fol[1]), (21, 6, fol[0]),
        (19, 7, fol[2]), (20, 7, fol[1]), (21, 7, fol[0]),
        (18, 8, fol[2]), (19, 8, fol[1]), (20, 8, fol[0]),
        (18, 9, fol[2]), (19, 9, fol[1]), (20, 9, fol[0]),
        (18, 10, fol[1]), (19, 10, fol[0]),
        (18, 11, fol[0]),
    ]
    for bx, by, bcol in left_blade + right_blade:
        set_px(px, w, h, bx, by, bcol)

    # 5. Three upright purple crocus cups with 3/4 open mouths & golden-orange stamens
    # Central bloom (x = 12..19, y = 1..11)
    center_bloom = [
        # Crown outline
        (13, 1, ink[0]), (14, 1, ink[0]), (15, 1, ink[0]), (16, 1, ink[0]), (17, 1, ink[0]), (18, 1, ink[0]),
        # Back rim of 3/4 cup opening
        (12, 2, ink[0]), (13, 2, wh[2]), (14, 2, pk[2]), (15, 2, rt[1]), (16, 2, rt[1]), (17, 2, ink[2]), (18, 2, wh[0]), (19, 2, ink[0]),
        # Open inner bowl + bright golden-orange stamen cluster
        (12, 3, ink[0]), (13, 3, wh[2]), (14, 3, ink[1]), (15, 3, yel[5]), (16, 3, org[4]), (17, 3, ink[1]), (18, 3, pk[2]), (19, 3, ink[0]),
        # Front petal lip closing cup opening
        (12, 4, ink[0]), (13, 4, wh[1]), (14, 4, wh[2]), (15, 4, pk[2]), (16, 4, pk[2]), (17, 4, rt[1]), (18, 4, ink[2]), (19, 4, ink[0]),
        # Upper upright cup petals
        (12, 5, ink[0]), (13, 5, wh[1]), (14, 5, pk[2]), (15, 5, pk[2]), (16, 5, rt[1]), (17, 5, pk[1]), (18, 5, ink[2]), (19, 5, ink[0]),
        # Mid cup belly with petal seam volume
        (12, 6, ink[0]), (13, 6, wh[0]), (14, 6, pk[2]), (15, 6, rt[1]), (16, 6, pk[1]), (17, 6, ink[2]), (18, 6, ink[1]), (19, 6, ink[0]),
        # Lower cup taper
        (13, 7, ink[0]), (14, 7, wh[0]), (15, 7, pk[2]), (16, 7, rt[1]), (17, 7, ink[2]), (18, 7, ink[0]),
        (13, 8, ink[0]), (14, 8, pk[2]), (15, 8, rt[1]), (16, 8, ink[2]), (17, 8, ink[1]), (18, 8, ink[0]),
        # Narrow throat & stem emerging from snow breakthrough
        (14, 9, ink[0]), (15, 9, rt[1]), (16, 9, ink[2]), (17, 9, ink[0]),
        (14, 10, ink[0]), (15, 10, ink[2]), (16, 10, ink[1]), (17, 10, ink[0]),
        (15, 11, fol[2]), (16, 11, fol[0]),
    ]

    # Left bloom (x = 2..7, y = 3..10)
    left_bloom = [
        (3, 3, ink[0]), (4, 3, ink[0]), (5, 3, ink[0]), (6, 3, ink[0]),
        (2, 4, ink[0]), (3, 4, wh[2]), (4, 4, rt[1]), (5, 4, rt[1]), (6, 4, wh[0]), (7, 4, ink[0]),
        (2, 5, ink[0]), (3, 5, wh[1]), (4, 5, yel[5]), (5, 5, org[3]), (6, 5, ink[1]), (7, 5, ink[0]),
        (2, 6, ink[0]), (3, 6, wh[1]), (4, 6, pk[2]), (5, 6, rt[1]), (6, 6, ink[2]), (7, 6, ink[0]),
        (2, 7, ink[0]), (3, 7, wh[0]), (4, 7, pk[2]), (5, 7, rt[1]), (6, 7, ink[1]), (7, 7, ink[0]),
        (3, 8, ink[0]), (4, 8, pk[2]), (5, 8, ink[2]), (6, 8, ink[0]),
        (3, 9, ink[0]), (4, 9, rt[1]), (5, 9, ink[1]), (6, 9, ink[0]),
        (4, 10, fol[2]), (5, 10, fol[0]),
    ]

    # Right bloom (x = 24..29, y = 3..10)
    right_bloom = [
        (25, 3, ink[0]), (26, 3, ink[0]), (27, 3, ink[0]), (28, 3, ink[0]),
        (24, 4, ink[0]), (25, 4, wh[2]), (26, 4, rt[1]), (27, 4, rt[1]), (28, 4, wh[0]), (29, 4, ink[0]),
        (24, 5, ink[0]), (25, 5, wh[1]), (26, 5, yel[5]), (27, 5, org[3]), (28, 5, ink[1]), (29, 5, ink[0]),
        (24, 6, ink[0]), (25, 6, wh[1]), (26, 6, pk[2]), (27, 6, rt[1]), (28, 6, ink[2]), (29, 6, ink[0]),
        (24, 7, ink[0]), (25, 7, wh[0]), (26, 7, pk[2]), (27, 7, rt[1]), (28, 7, ink[1]), (29, 7, ink[0]),
        (25, 8, ink[0]), (26, 8, pk[2]), (27, 8, ink[2]), (28, 8, ink[0]),
        (25, 9, ink[0]), (26, 9, rt[1]), (27, 9, ink[1]), (28, 9, ink[0]),
        (26, 10, fol[2]), (27, 10, fol[0]),
    ]

    for fx, fy, fcol in center_bloom + left_bloom + right_bloom:
        set_px(px, w, h, fx, fy, fcol)

    return img


def render_candy_cane(px, w, h, core_entries):
    """
    Renders one thick 4px candy cane from a list of (x, y, s_val, lit_level) core pixels,
    applying diagonal red-and-cream stripes and material-matched sel-out outlines.
    """
    red = PAL["red"]
    crm = PAL["cream"]

    core_map = {}
    for x, y, s_val, lit in core_entries:
        is_red = (s_val % 6) < 3
        if is_red:
            if lit >= 2:
                col = red[5]
            elif lit == 1:
                col = red[4]
            elif lit == 0:
                col = red[3]
            else:
                col = red[2]
        else:
            if lit >= 2:
                col = crm[6]
            elif lit == 1:
                col = crm[5]
            elif lit == 0:
                col = crm[4]
            else:
                col = crm[3]
        core_map[(x, y)] = (col, is_red)

    # 4-connected material-matched outline (red[0] next to red stripe, cream[0] next to cream stripe)
    outline_map = {}
    for (cx_p, cy_p), (_, is_red) in core_map.items():
        for nx, ny in ((cx_p - 1, cy_p), (cx_p + 1, cy_p), (cx_p, cy_p - 1), (cx_p, cy_p + 1)):
            if (nx, ny) not in core_map:
                if (nx, ny) not in outline_map or is_red:
                    outline_map[(nx, ny)] = red[0] if is_red else crm[0]

    for (ox, oy), ocol in outline_map.items():
        set_px(px, w, h, ox, oy, ocol)
    for (cx_p, cy_p), (ccol, _) in core_map.items():
        set_px(px, w, h, cx_p, cy_p, ccol)


def draw_candy_cane_crock():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    grn = PAL["green"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow underneath squat crock
    for y in range(27, 31):
        for x in range(5, 28):
            dx = (x - 16.0) / 10.2
            dy = (y - 29.0) / 1.9
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                set_px(px, w, h, x, y, pav[0] if d2 <= 0.6 else pav[1])

    # 2. Squat green crock back rim & dark recessed open mouth (drawn behind the candy canes)
    cx = 15.5
    rim_cy = 16.0
    rim_rx, rim_ry = 10.6, 3.1
    mouth_rx, mouth_ry = 8.2, 1.9

    back_rim_mask = set()
    for y in range(12, 19):
        for x in range(4, 28):
            if ((x - cx) / rim_rx) ** 2 + ((y - rim_cy) / rim_ry) ** 2 <= 1.0:
                back_rim_mask.add((x, y))

    for (x, y) in back_rim_mask:
        in_mouth = ((x - cx) / mouth_rx) ** 2 + ((y - rim_cy) / mouth_ry) ** 2 <= 1.0
        if in_mouth:
            # Hollow ceramic interior shaded dark on left overhang, slight catchlight on inner right wall
            if x >= 19 and y in (15, 16):
                col = grn[1]
            else:
                col = grn[0]
        else:
            u = (x - cx) / rim_rx
            if y <= 14:
                col = grn[4] if u < -0.15 else (grn[3] if u < 0.4 else grn[2])
            else:
                col = grn[3] if u < 0.0 else grn[2]
        set_px(px, w, h, x, y, col)

    for (x, y) in back_rim_mask:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in back_rim_mask and y <= 16:
                set_px(px, w, h, x, y, grn[0])
                break

    # 3. Three thick red-and-cream candy canes standing in the open mouth, hooks turning outward
    # Left candy cane (rises from left side of mouth, hooks outward left)
    left_cane = [
        # Shaft rising from mouth (y = 16..5)
        (9, 16, 0, 1), (10, 16, 1, -1),
        (9, 15, 1, 1), (10, 15, 2, -1),
        (9, 14, 2, 1), (10, 14, 3, -1),
        (9, 13, 3, 2), (10, 13, 4, 0),
        (8, 12, 4, 2), (9, 12, 5, 0),
        (8, 11, 5, 1), (9, 11, 6, -1),
        (8, 10, 6, 1), (9, 10, 7, -1),
        (8, 9, 7, 2), (9, 9, 8, 0),
        (7, 8, 8, 2), (8, 8, 9, 0),
        (7, 7, 9, 1), (8, 7, 10, -1),
        (7, 6, 10, 1), (8, 6, 11, -1),
        (7, 5, 11, 1), (8, 5, 12, -1),
        # Outward left arch & downward hook tip
        (6, 4, 12, 2), (7, 4, 13, 0),
        (6, 3, 13, 2), (5, 3, 14, 2), (4, 3, 15, 2),
        (3, 4, 16, 2), (4, 4, 15, 0),
        (2, 5, 17, 2), (3, 5, 16, 0),
        (2, 6, 18, 1), (3, 6, 17, -1),
        (2, 7, 19, 1), (3, 7, 18, -1),
        (2, 8, 20, 1), (3, 8, 19, -1),
    ]

    # Right candy cane (rises from right side of mouth, hooks outward right)
    right_cane = [
        # Shaft rising from mouth (y = 16..5)
        (21, 16, 2, 1), (22, 16, 3, -1),
        (21, 15, 3, 1), (22, 15, 4, -1),
        (21, 14, 4, 1), (22, 14, 5, -1),
        (21, 13, 5, 2), (22, 13, 6, 0),
        (22, 12, 6, 1), (23, 12, 7, -1),
        (22, 11, 7, 1), (23, 11, 8, -1),
        (22, 10, 8, 2), (23, 10, 9, 0),
        (22, 9, 9, 1), (23, 9, 10, -1),
        (23, 8, 10, 1), (24, 8, 11, -1),
        (23, 7, 11, 2), (24, 7, 12, 0),
        (23, 6, 12, 1), (24, 6, 13, -1),
        (23, 5, 13, 1), (24, 5, 14, -1),
        # Outward right arch & downward hook tip
        (24, 4, 14, 2), (25, 4, 15, 0),
        (25, 3, 15, 2), (26, 3, 16, 2), (27, 3, 17, 1),
        (27, 4, 17, 0), (28, 4, 18, 1),
        (28, 5, 19, 1), (29, 5, 20, -1),
        (28, 6, 20, 1), (29, 6, 21, -1),
        (28, 7, 21, 1), (29, 7, 22, -1),
        (28, 8, 22, 0), (29, 8, 23, -1),
    ]

    # Center candy cane (tallest, rises from middle of mouth, hooks outward upper-right)
    center_cane = [
        (14, 16, 1, 1), (15, 16, 2, -1),
        (14, 15, 2, 1), (15, 15, 3, -1),
        (14, 14, 3, 2), (15, 14, 4, 0),
        (14, 13, 4, 1), (15, 13, 5, -1),
        (13, 12, 5, 2), (14, 12, 6, 0),
        (13, 11, 6, 1), (14, 11, 7, -1),
        (13, 10, 7, 1), (14, 10, 8, -1),
        (13, 9, 8, 2), (14, 9, 9, 0),
        (13, 8, 9, 1), (14, 8, 10, -1),
        (13, 7, 10, 1), (14, 7, 11, -1),
        (13, 6, 11, 2), (14, 6, 12, 0),
        (13, 5, 12, 1), (14, 5, 13, -1),
        (13, 4, 13, 2), (14, 4, 14, 0),
        (13, 3, 14, 2), (14, 3, 15, 0),
        # Tall outward arch & hook tip
        (14, 2, 15, 2), (15, 2, 16, 2), (16, 2, 17, 2), (17, 2, 18, 1),
        (17, 3, 18, 0), (18, 3, 19, 1),
        (18, 4, 20, 1), (19, 4, 21, -1),
        (18, 5, 21, 1), (19, 5, 22, -1),
        (18, 6, 22, 0), (19, 6, 23, -1),
    ]

    render_candy_cane(px, w, h, left_cane)
    render_candy_cane(px, w, h, right_cane)
    render_candy_cane(px, w, h, center_cane)

    # 4. Squat green crock front belly, foot ring & front rolled rim (overlapping cane bases)
    crock_front = set()
    for y in range(15, 30):
        # Squat plump barrel profile: rolled rim -> slight neck -> wide rounded belly -> sturdy foot
        if y <= 18:
            rx_y = rim_rx
        elif y == 19:
            rx_y = 10.3
        elif y <= 24:
            belly_t = math.sin(((y - 19.0) / 5.5) * math.pi)
            rx_y = 10.5 + 1.2 * belly_t
        elif y <= 26:
            rx_y = 10.4 - 0.9 * (y - 24)
        else:
            rx_y = 8.4

        for x in range(3, 29):
            dx = x - cx
            if abs(dx) <= rx_y:
                # Clip top edge to the front lip of the open mouth so canes remain visible behind it
                dx_m = min(1.0, abs(dx) / rim_rx)
                y_inner_front = rim_cy + mouth_ry * math.sqrt(max(0.0, 1.0 - min(1.0, abs(dx) / mouth_rx) ** 2))
                y_outer_front = rim_cy + rim_ry * math.sqrt(max(0.0, 1.0 - dx_m * dx_m))
                # Bottom curvature of squat crock base
                y_bot_curve = 27.2 + 2.0 * math.sqrt(max(0.0, 1.0 - min(1.0, abs(dx) / 8.5) ** 2))

                if y >= math.floor(y_inner_front) + 1 and y <= round(y_bot_curve):
                    if y >= 16 or abs(dx) >= mouth_rx:
                        crock_front.add((x, y))
                elif round(y_inner_front) <= y <= round(y_outer_front) and y >= 16:
                    crock_front.add((x, y))

    # Shade glazed green stoneware crock front
    for (x, y) in crock_front:
        u = (x - cx) / 11.4
        dx_m = min(1.0, abs(x - cx) / rim_rx)
        y_lip_top = round(rim_cy + mouth_ry * math.sqrt(max(0.0, 1.0 - min(1.0, abs(x - cx) / mouth_rx) ** 2)))
        y_lip_bot = round(rim_cy + rim_ry * math.sqrt(max(0.0, 1.0 - dx_m * dx_m)))

        if y <= y_lip_bot:
            # Thick rolled glazed front rim
            if u < -0.65:
                col = grn[3]
            elif u < -0.15:
                col = grn[5] if y == y_lip_top + 1 else grn[4]
            elif u < 0.35:
                col = grn[4] if y <= y_lip_top + 1 else grn[3]
            else:
                col = grn[2]
        elif y == y_lip_bot + 1:
            # Under-rim shadow groove
            col = grn[1] if u >= -0.2 else grn[2]
        else:
            # Plump glazed stoneware belly & base foot
            if u < -0.80:
                col = grn[2]
            elif u < -0.56:
                col = grn[4]
            elif u < -0.32:
                col = grn[5] if 21 <= y <= 24 else grn[4]
            elif u < 0.14:
                col = grn[3]
            elif u < 0.54:
                col = grn[2]
            else:
                col = grn[1]

            # Decorative horizontal stoneware shoulder groove & glazed ridge
            groove_y = round(20.6 + 1.5 * math.sqrt(max(0.0, 1.0 - min(1.0, abs(x - cx) / 11.0) ** 2)))
            if y == groove_y:
                col = grn[1] if u > 0.1 else grn[2]
            elif y == groove_y + 1 and -0.68 <= u <= 0.10:
                col = grn[5] if -0.52 <= u <= -0.28 else grn[4]

            # Stepped ceramic base foot ring shadow
            foot_y = round(25.8 + 1.6 * math.sqrt(max(0.0, 1.0 - min(1.0, abs(x - cx) / 9.2) ** 2)))
            if y == foot_y:
                col = grn[1]

        set_px(px, w, h, x, y, col)

    # Outline front crock contour & inner front mouth rim in green[0]
    full_crock = back_rim_mask | crock_front
    for (x, y) in crock_front:
        is_outer = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in full_crock:
                is_outer = True
                break
        dx_in = min(1.0, abs(x - cx) / mouth_rx)
        y_inner_front = round(rim_cy + mouth_ry * math.sqrt(max(0.0, 1.0 - dx_in * dx_in)))
        if is_outer or (abs(x - cx) < mouth_rx and y == y_inner_front and y >= 16):
            set_px(px, w, h, x, y, grn[0])

    # Extra glossy ceramic highlight beads on left rolled rim & belly
    set_px(px, w, h, 10, 18, grn[5])
    set_px(px, w, h, 11, 18, grn[5])
    set_px(px, w, h, 9, 22, grn[5])
    set_px(px, w, h, 9, 23, grn[5])

    return img


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-icebound-pail", (32, 32), draw_icebound_pail()),
        ("fa-crocus-in-snow", (32, 16), draw_crocus_in_snow()),
        ("fa-candy-cane-crock", (32, 32), draw_candy_cane_crock()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()