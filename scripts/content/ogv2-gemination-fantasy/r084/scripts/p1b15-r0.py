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
ALLOWED_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def clamp(v, lo, hi):
    return lo if v < lo else (hi if v > hi else v)


def put(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def paint_outlined_region(px, w, h, fill_map, outline_col):
    coords = set(fill_map.keys())
    for (x, y), col in fill_map.items():
        if (
            (x - 1, y) not in coords
            or (x + 1, y) not in coords
            or (x, y - 1) not in coords
            or (x, y + 1) not in coords
        ):
            put(px, w, h, x, y, outline_col)
        else:
            put(px, w, h, x, y, col)


def draw_ellipse_shadow(px, w, h, cx, cy, rx, ry, inner_col, outer_col):
    for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 2))):
        for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 2))):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.55:
                put(px, w, h, x, y, inner_col)
            elif d <= 1.0:
                put(px, w, h, x, y, outer_col)


def make_ice_cream_cone_pine():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    cedar = PAL["cedar"]
    soil = PAL["soil"]
    fol = PAL["foliage"]
    white = PAL["white"]
    cream = PAL["cream"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under waffle planter
    draw_ellipse_shadow(px, w, h, 15.5, 44.6, 7.2, 2.1, asphalt[0], asphalt[1])

    # 2. Tapered waffle-patterned planter body
    cone_fill = {}
    cx = 15.5
    for y in range(29, 46):
        t = clamp((y - 29.0) / 14.0, 0.0, 1.0)
        hw = 9.2 * (1.0 - t) + 4.6 * t
        for x in range(4, 28):
            dx = x - cx
            if abs(dx) <= hw:
                y_bot = 43.2 + 1.9 * math.sqrt(max(0.0, 1.0 - (dx / 4.8) ** 2))
                if y <= y_bot:
                    u = dx / max(hw, 1.0)
                    d1 = (x + y) % 4
                    d2 = (x - y + 64) % 4
                    is_rib = (d1 == 0) or (d2 == 0)
                    if is_rib:
                        if u < -0.35:
                            idx = 5
                        elif u < 0.22:
                            idx = 4
                        elif u < 0.62:
                            idx = 3
                        else:
                            idx = 2
                        if d1 == 0 and d2 == 0 and u < 0.15:
                            idx = min(6, idx + 1)
                    else:
                        if u < -0.25:
                            idx = 3
                        elif u < 0.35:
                            idx = 2
                        else:
                            idx = 1
                        if d1 == 1 and d2 == 1:
                            idx = max(1, idx - 1)
                        elif d1 == 3 and d2 == 3 and u < 0.2:
                            idx = min(4, idx + 1)

                    # Cast shadow just under the planter rim collar
                    rim_front_y = 28.5 + 3.2 * math.sqrt(max(0.0, 1.0 - (dx / 10.5) ** 2))
                    if y <= rim_front_y + 1.3:
                        idx = max(1, idx - 1)
                    cone_fill[(x, y)] = cedar[idx]

    paint_outlined_region(px, w, h, cone_fill, cedar[0])

    # 3. Rolled waffle-planter top rim (3/4 ellipse) and dark potting soil
    rim_fill = {}
    for y in range(24, 33):
        for x in range(4, 28):
            dx = x - cx
            e_top = (dx / 10.4) ** 2 + ((y - 27.8) / 3.2) ** 2
            e_bot = (dx / 10.2) ** 2 + ((y - 29.1) / 3.2) ** 2
            if e_top <= 1.0 or (y >= 28 and e_bot <= 1.0 and abs(dx) <= 10.3):
                u = dx / 10.4
                if u < -0.4:
                    idx = 6
                elif u < 0.05:
                    idx = 5
                elif u < 0.45:
                    idx = 4
                elif u < 0.75:
                    idx = 3
                else:
                    idx = 2
                if y >= 30 and (x % 3 == 0):
                    idx = max(2, idx - 1)
                rim_fill[(x, y)] = cedar[idx]

    paint_outlined_region(px, w, h, rim_fill, cedar[0])

    for y in range(25, 31):
        for x in range(6, 26):
            dx = x - cx
            e_soil = (dx / 8.5) ** 2 + ((y - 27.8) / 2.1) ** 2
            if e_soil <= 1.0:
                if e_soil > 0.72 or y <= 26:
                    put(px, w, h, x, y, soil[0])
                else:
                    s_idx = 3 if (dx < -2 and (x + y) % 2 == 0) else (2 if dx < 3 else 1)
                    put(px, w, h, x, y, soil[s_idx])

    # Helper for lush pine-needle tufts under each snow-covered curling bough
    def draw_fir_tier(x_min, x_max, y_top, y_base, amp, freq, phase, rx_span):
        f_map = {}
        for x in range(x_min, x_max + 1):
            dx = x - cx
            arch = math.sqrt(max(0.0, 1.0 - (dx / rx_span) ** 2))
            tuft = amp * math.cos((x - phase) * freq)
            y_bot = y_base + 1.5 * arch + tuft
            y_hi = y_top + 1.8 * (1.0 - arch)
            for y in range(int(math.floor(y_hi)), int(math.ceil(y_bot)) + 1):
                u = dx / rx_span
                tex = (x * 3 + y * 2) % 3
                if y <= y_hi + 2.2:
                    idx = 1
                elif u < -0.35:
                    idx = 5 if tex == 0 else 4
                elif u < 0.25:
                    idx = 4 if tex == 0 else 3
                elif u < 0.65:
                    idx = 3 if tex == 0 else 2
                else:
                    idx = 2 if tex == 0 else 1
                f_map[(x, y)] = fol[idx]
        paint_outlined_region(px, w, h, f_map, fol[0])

    # Helper for plump curling vanilla-cream snow boughs
    def shade_snow(u, v_norm):
        light = -0.45 * u - 0.65 * v_norm
        if light > 0.42:
            return cream[6] if u < -0.15 else white[6]
        elif light > 0.16:
            return white[6]
        elif light > -0.08:
            return white[5]
        elif light > -0.32:
            return white[4]
        elif light > -0.55:
            return white[3]
        else:
            return white[2]

    # --- Tier 1 (Bottom fir skirt + first snow-covered curling bough) ---
    draw_fir_tier(3, 28, 20.0, 27.6, 1.35, 1.45, 4.0, 13.2)

    snow1 = {}
    for x in range(4, 28):
        dx = x - cx
        u = dx / 12.0
        # Diagonal curling wave sweeping left-to-right around crown base
        y_mid = 22.4 + 1.15 * math.sin((x - 6.0) * 0.26) + 0.06 * dx
        ht = 2.6 * math.sqrt(max(0.22, 1.0 - (dx / 12.4) ** 2)) + 0.55
        drip = 0.55 * math.cos((x - 5.0) * 1.3)
        y_lo = y_mid - ht
        y_hi = y_mid + ht + max(0.0, drip)
        for y in range(int(math.floor(y_lo)), int(math.ceil(y_hi)) + 1):
            v_norm = (y - y_mid) / max(ht, 1.0)
            snow1[(x, y)] = shade_snow(u, v_norm)
    paint_outlined_region(px, w, h, snow1, white[0])

    # Extra crisp green needle tips peeking at far left/right of bottom bough
    for nx, ny, c in [
        (3, 24, fol[0]), (3, 25, fol[0]), (4, 25, fol[4]), (4, 26, fol[0]),
        (28, 23, fol[0]), (28, 24, fol[0]), (27, 24, fol[2]), (27, 25, fol[0]),
    ]:
        put(px, w, h, nx, ny, c)

    # --- Tier 2 (Middle fir boughs + second snow-covered curling bough) ---
    draw_fir_tier(5, 26, 14.0, 20.0, 1.25, 1.55, 6.0, 11.2)

    snow2 = {}
    for x in range(6, 26):
        dx = x - cx
        u = dx / 10.0
        y_mid = 15.8 + 1.05 * math.sin((x - 8.5) * 0.31) - 0.07 * dx
        ht = 2.4 * math.sqrt(max(0.22, 1.0 - (dx / 10.5) ** 2)) + 0.5
        drip = 0.5 * math.cos((x - 7.0) * 1.4)
        y_lo = y_mid - ht
        y_hi = y_mid + ht + max(0.0, drip)
        for y in range(int(math.floor(y_lo)), int(math.ceil(y_hi)) + 1):
            v_norm = (y - y_mid) / max(ht, 1.0)
            snow2[(x, y)] = shade_snow(u, v_norm)
    paint_outlined_region(px, w, h, snow2, white[0])

    # --- Tier 3 (Upper crown fir sprigs + third curling vanilla-swirl peak) ---
    draw_fir_tier(8, 23, 7.5, 13.4, 1.15, 1.65, 8.5, 8.2)
    # Upper crown pine leader needles peeking near top swirl
    crown_needles = {
        (11, 6): fol[4], (12, 6): fol[5], (11, 7): fol[3], (12, 7): fol[4],
        (19, 6): fol[2], (20, 7): fol[2], (19, 7): fol[3],
    }
    paint_outlined_region(px, w, h, crown_needles, fol[0])

    snow3 = {}
    # Base coil of 3rd snow bough
    for x in range(8, 23):
        dx = x - cx
        u = dx / 7.8
        y_mid = 10.2 + 0.85 * math.sin((x - 9.0) * 0.38) + 0.06 * dx
        ht = 2.1 * math.sqrt(max(0.2, 1.0 - (dx / 8.0) ** 2)) + 0.45
        for y in range(int(math.floor(y_mid - ht)), int(math.ceil(y_mid + ht + 0.4)) + 1):
            v_norm = (y - y_mid) / max(ht, 1.0)
            snow3[(x, y)] = shade_snow(u, v_norm)

    # Curling soft-serve vanilla swirl crown peak rising from 3rd bough
    peak_rows = [
        (8, 10, 20),
        (7, 11, 19),
        (6, 12, 18),
        (5, 12, 17),
        (4, 13, 18),
        (3, 14, 19),
        (2, 15, 17),
    ]
    for py, x0, x1 in peak_rows:
        mid_x = 0.5 * (x0 + x1)
        half_w = max(1.0, 0.5 * (x1 - x0))
        for px_x in range(x0, x1 + 1):
            u = (px_x - mid_x) / half_w
            v_norm = (py - 6.0) / 4.5
            snow3[(px_x, py)] = shade_snow(u, v_norm)
    # Hooked curl tip on right of peak
    snow3[(19, 4)] = white[4]
    snow3[(20, 4)] = white[3]
    snow3[(19, 5)] = white[2]

    paint_outlined_region(px, w, h, snow3, white[0])

    # Crisp spiral fold crease & creamy highlights so the 3-bough swirl pops at 1x
    for cx_p, cy_p, col in [
        (14, 3, cream[6]), (15, 3, white[6]), (13, 5, cream[6]), (14, 5, white[6]),
        (13, 6, cream[6]), (14, 7, white[5]),
        (15, 7, white[2]), (16, 8, white[2]), (17, 9, white[1]), (18, 9, white[2]),
        (10, 9, cream[6]), (11, 9, white[6]), (12, 9, white[6]),
        (8, 15, cream[6]), (9, 15, cream[6]), (10, 15, white[6]), (11, 15, white[6]),
        (6, 21, cream[6]), (7, 21, cream[6]), (8, 21, white[6]), (9, 22, white[6]),
        (10, 22, white[6]),
    ]:
        put(px, w, h, cx_p, cy_p, col)

    return img


def make_snowbound_rabbit_ear_kettle():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    red = PAL["red"]
    white = PAL["white"]
    cool = PAL["coolwhite"]
    kuro = PAL["kuro"]
    pave = PAL["pavement"]

    # 1. Contact shadow beneath snowbank
    draw_ellipse_shadow(px, w, h, 16.5, 28.6, 12.8, 2.2, pave[0], pave[1])

    # 2. Back snowbank cradling sides of kettle
    back_snow = {}
    for x in range(3, 30):
        y_top = 21.5 + 1.2 * math.sin(x * 0.45)
        for y in range(int(math.floor(y_top)), 27):
            u = (x - 16.5) / 13.5
            back_snow[(x, y)] = cool[4] if u < 0 else cool[3]
    paint_outlined_region(px, w, h, back_snow, cool[0])

    # 3. Two tall oval handles folded upright ("rabbit ears")
    # Left ear (x=9..16, y=1..12) and Right ear (x=18..25, y=1..12) with open centers
    def build_ear(is_right):
        ear = {}
        for y in range(1, 13):
            # Subtle outward rabbit-ear splay toward the top
            shift = 0 if y >= 6 else (-1 if not is_right else 1)
            x0 = (10 if not is_right else 18) + shift
            x1 = x0 + 6  # 7px wide oval loop
            for x in range(x0, x1 + 1):
                lx = x - x0
                # Taper top & bottom corners of oval
                if y == 1 and (lx == 0 or lx == 6):
                    continue
                if y == 2 and (lx == 0 and not is_right):
                    pass
                # Open oval interior hole (2px wide x 6px tall -> 12 transparent px)
                if 3 <= y <= 8 and 2 <= lx <= 3:
                    continue
                # Shade metal handle bars (top-left lit)
                if lx == 1:
                    col = kuro[6] if y <= 5 else kuro[5]
                elif lx == 4:
                    col = kuro[4] if y <= 6 else kuro[3]
                elif lx == 5:
                    col = kuro[2]
                elif y == 2 and 2 <= lx <= 4:
                    col = kuro[5]
                elif y >= 9 and 2 <= lx <= 4:
                    col = kuro[3]
                else:
                    col = kuro[2]
                ear[(x, y)] = col
        return ear

    left_ear = build_ear(False)
    right_ear = build_ear(True)
    paint_outlined_region(px, w, h, left_ear, kuro[0])
    paint_outlined_region(px, w, h, right_ear, kuro[0])

    # Ensure crisp specular highlights on the two upright oval handles
    for hx, hy, hc in [
        (10, 3, kuro[6]), (10, 4, kuro[6]), (10, 5, kuro[5]), (11, 2, kuro[6]),
        (13, 4, kuro[4]), (13, 5, kuro[4]), (11, 7, kuro[5]), (11, 8, kuro[4]),
        (20, 2, kuro[6]), (20, 3, kuro[6]), (20, 4, kuro[5]), (20, 5, kuro[5]),
        (23, 4, kuro[4]), (23, 5, kuro[3]), (19, 7, kuro[5]), (19, 8, kuro[4]),
    ]:
        put(px, w, h, hx, hy, hc)

    # 4. Short black spout jutting left
    spout_pixels = [
        # Outline
        (3, 13, kuro[0]), (4, 13, kuro[0]),
        (2, 14, kuro[0]), (5, 14, kuro[0]),
        (2, 15, kuro[0]), (6, 15, kuro[0]),
        (2, 16, kuro[0]), (7, 16, kuro[0]),
        (3, 17, kuro[0]), (8, 17, kuro[0]),
        (4, 18, kuro[0]), (8, 18, kuro[0]),
        (5, 19, kuro[0]), (6, 19, kuro[0]), (7, 19, kuro[0]), (8, 19, kuro[0]),
        # Spout opening & shaded black enamel/iron body
        (3, 14, kuro[0]), (4, 14, kuro[6]),
        (3, 15, kuro[5]), (4, 15, kuro[5]), (5, 15, kuro[4]),
        (3, 16, kuro[3]), (4, 16, kuro[4]), (5, 16, kuro[3]), (6, 16, kuro[3]),
        (4, 17, kuro[2]), (5, 17, kuro[3]), (6, 17, kuro[2]), (7, 17, kuro[1]),
        (5, 18, kuro[1]), (6, 18, kuro[2]), (7, 18, kuro[1]),
    ]
    for sx, sy, sc in spout_pixels:
        put(px, w, h, sx, sy, sc)

    # 5. Squat red enamel kettle body
    kettle_fill = {}
    kcx = 17.0
    for y in range(12, 27):
        # Squat, plump bulbous belly profile
        t = (y - 19.0) / 7.2
        hw = 10.3 * math.sqrt(max(0.0, 1.0 - 0.72 * (t ** 2)))
        if y <= 14:
            hw = min(hw, 7.6 + (y - 12) * 1.1)
        for x in range(6, 29):
            dx = x - kcx
            if abs(dx) <= hw:
                nx = dx / 10.3
                ny = (y - 18.0) / 7.5
                nz = math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx + ny * ny)))
                L = -0.55 * nx - 0.45 * ny + 0.55 * nz
                if L > 0.55:
                    col = red[4]
                elif L > 0.18:
                    col = red[3]
                elif L > -0.18:
                    col = red[2]
                else:
                    col = red[1]
                kettle_fill[(x, y)] = col

    paint_outlined_region(px, w, h, kettle_fill, red[0])

    # Spout-to-body dark collar join & glossy red enamel specular highlight
    for jx, jy, jc in [
        (7, 16, kuro[0]), (7, 17, kuro[2]), (7, 18, kuro[1]), (7, 19, kuro[0]),
        (8, 17, red[0]), (8, 18, red[0]), (8, 19, red[0]),
        (10, 17, white[6]), (11, 17, red[5]), (10, 18, red[5]), (11, 18, red[5]),
        (12, 18, red[4]), (10, 19, red[5]), (9, 20, red[4]),
    ]:
        put(px, w, h, jx, jy, jc)

    # Small dark handle mount lugs flanking lid
    for lx, ly, lc in [
        (10, 12, kuro[0]), (11, 12, kuro[3]), (23, 12, kuro[2]), (24, 12, kuro[0]),
    ]:
        put(px, w, h, lx, ly, lc)

    # 6. Broad white enamel lid (3/4 top plane ellipse) + small central knob
    lid_fill = {}
    for y in range(11, 18):
        for x in range(10, 25):
            dx = (x - kcx) / 7.2
            dy = (y - 14.0) / 3.1
            if dx * dx + dy * dy <= 1.0:
                L = -0.5 * dx - 0.6 * dy
                if L > 0.35:
                    col = white[6]
                elif L > 0.05:
                    col = white[5]
                elif L > -0.25:
                    col = white[4]
                else:
                    col = white[3]
                lid_fill[(x, y)] = col

    # Under-lid rim shadow on red body
    for x in range(11, 24):
        dx = (x - kcx) / 7.2
        y_rim = int(round(14.0 + 3.1 * math.sqrt(max(0.0, 1.0 - dx * dx)))) + 1
        if (x, y_rim) in kettle_fill:
            put(px, w, h, x, y_rim, red[1] if dx < 0.2 else red[0])

    paint_outlined_region(px, w, h, lid_fill, white[0])

    # Central red enamel button knob on top of broad white lid
    for kx, ky, kc in [
        (16, 11, red[0]), (17, 11, red[0]), (18, 11, red[0]),
        (15, 12, red[0]), (16, 12, red[5]), (17, 12, red[3]), (18, 12, red[1]), (19, 12, red[0]),
        (16, 13, red[0]), (17, 13, red[0]), (18, 13, red[0]),
        (18, 14, white[2]), (19, 13, white[2]),
    ]:
        put(px, w, h, kx, ky, kc)

    # 7. Front snowbound drift lapping around lower kettle belly
    front_snow = {}
    for x in range(2, 30):
        u = (x - 16.0) / 14.0
        # Snow mounds higher on left & right, dipping slightly in front center
        mound = (
            23.6
            - 1.5 * math.exp(-((x - 8.5) / 4.2) ** 2)
            - 1.8 * math.exp(-((x - 24.0) / 4.5) ** 2)
            + 0.7 * math.exp(-((x - 16.5) / 3.5) ** 2)
        )
        y_bot = 27.6 + 1.6 * math.sqrt(max(0.0, 1.0 - u * u))
        for y in range(int(math.floor(mound)), int(math.ceil(y_bot)) + 1):
            v = (y - mound) / max(1.0, y_bot - mound)
            # Crisp sunlit snow top edge, shaded lower/right drift
            if v < 0.28 and u < 0.35:
                col = white[6] if (x + y) % 3 != 0 else cool[5]
            elif v < 0.52:
                col = cool[5] if u < 0.15 else cool[4]
            elif v < 0.78:
                col = cool[4] if u < -0.1 else cool[3]
            else:
                col = cool[2]
            # Subtle pocket shadow right where kettle meets snow
            if y <= mound + 1.1 and 8 <= x <= 25:
                col = cool[3] if x < 17 else cool[2]
            front_snow[(x, y)] = col

    paint_outlined_region(px, w, h, front_snow, cool[0])

    # Tiny snow puff resting on right rim shoulder for extra winter charm
    for sx, sy, sc in [
        (23, 15, cool[0]), (24, 15, white[6]), (25, 15, cool[4]), (26, 15, cool[0]),
        (24, 16, cool[0]), (25, 16, cool[0]),
    ]:
        put(px, w, h, sx, sy, sc)

    return img


def make_winter_yarn_ball_hassock():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    blue = PAL["blue"]
    wood = PAL["wood"]
    pave = PAL["pavement"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under stool feet and curling yarn end
    draw_ellipse_shadow(px, w, h, 14.0, 27.2, 10.5, 2.3, asphalt[0], pave[0])
    draw_ellipse_shadow(px, w, h, 26.0, 28.2, 4.2, 1.5, pave[0], pave[1])

    # 2. Short wooden feet (back-left peek, front-left, front-right)
    def draw_foot(x0, y0, fw, fh, bright_shift=0):
        foot_map = {}
        for y in range(y0, y0 + fh):
            for x in range(x0, x0 + fw):
                # Round bottom corners
                if y == y0 + fh - 1 and (x == x0 or x == x0 + fw - 1):
                    continue
                lx = x - x0
                if y <= y0 + 1:
                    idx = 2
                elif lx <= 1:
                    idx = clamp(5 + bright_shift, 1, 6)
                elif lx == 2:
                    idx = clamp(3 + bright_shift, 1, 6)
                else:
                    idx = 2
                foot_map[(x, y)] = wood[idx]
        paint_outlined_region(px, w, h, foot_map, wood[0])

    # Back-left foot peeking slightly behind side curve
    draw_foot(4, 21, 3, 4, bright_shift=-1)
    # Front-left and front-right short turned wooden feet
    draw_foot(7, 23, 4, 6, bright_shift=1)
    draw_foot(17, 23, 4, 6, bright_shift=0)

    # 3. Flattened ball of blue wool with three thick diagonal yarn ridges
    wool_fill = {}
    bcx, bcy = 13.8, 13.8
    rx, ry = 11.4, 9.8
    ridge_centers = [-5.4, 0.0, 5.4]
    ridge_half_w = 1.95

    for y in range(3, 26):
        for x in range(2, 27):
            nx = (x - bcx) / rx
            ny = (y - bcy) / ry
            r2 = nx * nx + ny * ny
            if r2 > 1.15:
                continue
            z_approx = math.sqrt(max(0.0, 1.0 - min(1.0, r2)))

            # 3D-curved diagonal coordinate wrapping over top & front faces
            p = (x - bcx) * 0.68 + (y - bcy) * 0.73 - 2.15 * z_approx
            q = -(x - bcx) * 0.73 + (y - bcy) * 0.68

            # Find nearest of the 3 thick diagonal yarn ridges
            best_c = min(ridge_centers, key=lambda c: abs(p - c))
            dist = p - best_c
            in_ridge = abs(dist) <= ridge_half_w

            # Puff silhouette slightly outward along the 3 thick ridges
            r_lim = 1.04 if in_ridge else 0.96
            if r2 > r_lim * r_lim:
                continue

            z = math.sqrt(max(0.0, 1.0 - min(1.0, r2 / (r_lim * r_lim))))
            L_base = -0.52 * nx - 0.58 * ny + 0.58 * z

            if in_ridge:
                d_norm = dist / ridge_half_w  # -1 (top-left flank) .. +1 (bottom-right flank)
                if abs(d_norm) > 0.77:
                    # Deep groove tuck outlining each thick diagonal ridge
                    idx = 1 if (d_norm < 0 and L_base > -0.05) else 0
                else:
                    profile = 0.34 * (-d_norm) + 0.16 * math.sqrt(max(0.0, 1.0 - d_norm * d_norm))
                    # Subtle diagonal wool ply twist texture along the thick ridge
                    ply = 0.09 if (int(round(q + d_norm * 1.1)) % 3 == 0) else -0.04
                    L = L_base + profile + ply
                    if L > 0.62:
                        idx = 5
                    elif L > 0.30:
                        idx = 4
                    elif L > -0.02:
                        idx = 3
                    elif L > -0.32:
                        idx = 2
                    else:
                        idx = 1
            else:
                # Recessed counter-wrapped wool strands visible between the 3 ridges
                strand = 0.10 if (int(round(p * 1.15)) % 2 == 0) else -0.10
                L = L_base - 0.18 + strand
                if L > 0.45:
                    idx = 4
                elif L > 0.12:
                    idx = 3
                elif L > -0.22:
                    idx = 2
                else:
                    idx = 1

            wool_fill[(x, y)] = blue[idx]

    paint_outlined_region(px, w, h, wool_fill, blue[0])

    # 4. Loose yarn end emerging from right side and curling beside short wooden feet
    curl_core = [
        (24, 20, blue[2]), (24, 21, blue[2]),
        (25, 21, blue[3]), (25, 22, blue[3]),
        (26, 22, blue[3]), (26, 23, blue[4]),
        (27, 23, blue[4]), (27, 24, blue[4]),
        (28, 24, blue[4]), (28, 25, blue[4]),
        (29, 25, blue[3]), (29, 26, blue[3]), (29, 27, blue[3]),
        (28, 28, blue[3]), (27, 28, blue[4]), (26, 28, blue[4]),
        (25, 28, blue[4]), (24, 28, blue[3]),
        (23, 27, blue[4]), (23, 26, blue[5]),
        (24, 25, blue[5]), (25, 25, blue[4]),
        (26, 26, blue[3]),
    ]
    # Draw 1px dark blue[0] wool outline around the curling strand first
    for cx_p, cy_p, _ in curl_core:
        for ox, oy in [
            (cx_p - 1, cy_p), (cx_p + 1, cy_p),
            (cx_p, cy_p - 1), (cx_p, cy_p + 1),
            (cx_p - 1, cy_p - 1), (cx_p + 1, cy_p - 1),
            (cx_p - 1, cy_p + 1), (cx_p + 1, cy_p + 1),
        ]:
            put(px, w, h, ox, oy, blue[0])
    for cx_p, cy_p, col in curl_core:
        put(px, w, h, cx_p, cy_p, col)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) not in locked palette"
                )


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-ice-cream-cone-pine", (32, 48), make_ice_cream_cone_pine()),
        ("fa-snowbound-rabbit-ear-kettle", (32, 32), make_snowbound_rabbit_ear_kettle()),
        ("fa-winter-yarn-ball-hassock", (32, 32), make_winter_yarn_ball_hassock()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()