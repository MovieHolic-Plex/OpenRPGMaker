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
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    for x in range(x0, x1 + 1):
        put_px(img, x, y, col)


def vline(img, x, y0, y1, col):
    for y in range(y0, y1 + 1):
        put_px(img, x, y, col)


def fill_rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put_px(img, x, y, col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    x_min = int(math.floor(cx - rx - 1))
    x_max = int(math.ceil(cx + rx + 1))
    y_min = int(math.floor(cy - ry - 1))
    y_max = int(math.ceil(cy + ry + 1))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                put_px(img, x, y, col)


def draw_ribbon_roll(img, cx, top_y, half_w, height, ramp):
    x0 = int(round(cx - half_w))
    x1 = int(round(cx + half_w))
    w = x1 - x0 + 1
    y_top = int(round(top_y))
    y_bot = y_top + height

    # Cylindrical broad ribbon side wall
    for y in range(y_top + 1, y_bot + 1):
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                put_px(img, x, y, ramp[0])
            else:
                rel = (x - x0) / max(1, (w - 1))
                if rel < 0.32:
                    c = ramp[4]
                elif rel < 0.62:
                    c = ramp[3]
                elif rel < 0.82:
                    c = ramp[2]
                else:
                    c = ramp[1]
                if y == y_top + 3:
                    # Subtle horizontal ribbon wrap band
                    c = ramp[2] if rel < 0.55 else ramp[1]
                put_px(img, x, y, c)

    # Coiled oval top plane of ribbon roll (4px tall)
    # Row y_top - 1: top outline arc
    hline(img, x0 + 1, x1 - 1, y_top - 1, ramp[0])
    # Row y_top: upper lit coil rim
    put_px(img, x0, y_top, ramp[0])
    put_px(img, x1, y_top, ramp[0])
    for x in range(x0 + 1, x1):
        put_px(img, x, y_top, ramp[5] if x <= cx else ramp[4])
    # Row y_top + 1: spiral dark core & inner highlight turn
    put_px(img, x0, y_top + 1, ramp[0])
    put_px(img, x1, y_top + 1, ramp[0])
    for x in range(x0 + 1, x1):
        if x == int(round(cx)) or x == int(round(cx)) - 1:
            put_px(img, x, y_top + 1, ramp[1])
        elif x < cx:
            put_px(img, x, y_top + 1, ramp[5])
        else:
            put_px(img, x, y_top + 1, ramp[3])
    # Row y_top + 2: front lip of top coil
    put_px(img, x0, y_top + 2, ramp[0])
    put_px(img, x1, y_top + 2, ramp[0])
    for x in range(x0 + 1, x1):
        if x == int(round(cx)) + 1:
            put_px(img, x, y_top + 2, ramp[2])
        elif x <= cx:
            put_px(img, x, y_top + 2, ramp[4])
        else:
            put_px(img, x, y_top + 2, ramp[3])
    # Dividing crease below top plane
    for x in range(x0 + 1, x1):
        put_px(img, x, y_top + 3, ramp[1] if x > cx else ramp[2])


def draw_spilling_swallowtail(img, x_in, x_out, y_start, y_rim, y_end, ramp, shadow_col):
    # Inside roll-to-rim bridge
    for y in range(y_start, y_rim):
        t = (y - y_start) / max(1, (y_rim - y_start))
        xc = int(round(x_in + (x_out - x_in) * t))
        put_px(img, xc, y, ramp[0])
        put_px(img, xc + 1, y, ramp[3])
        put_px(img, xc + 2, y, ramp[3])
        put_px(img, xc + 3, y, ramp[2])
        put_px(img, xc + 4, y, ramp[0])

    # Cresting up and over the near braided rim (3px tall curved fold)
    for dy, shades in enumerate([
        (ramp[4], ramp[4], ramp[3]),
        (ramp[5], ramp[5], ramp[4]),
        (ramp[4], ramp[3], ramp[2]),
    ]):
        y = y_rim + dy
        put_px(img, x_out, y, ramp[0])
        put_px(img, x_out + 1, y, shades[0])
        put_px(img, x_out + 2, y, shades[1])
        put_px(img, x_out + 3, y, shades[2])
        put_px(img, x_out + 4, y, ramp[0])

    # Under-rim tuck shadow crease
    y_crease = y_rim + 3
    put_px(img, x_out, y_crease, ramp[0])
    put_px(img, x_out + 1, y_crease, ramp[2])
    put_px(img, x_out + 2, y_crease, ramp[2])
    put_px(img, x_out + 3, y_crease, ramp[1])
    put_px(img, x_out + 4, y_crease, ramp[0])
    put_px(img, x_out + 5, y_crease, shadow_col)

    # Long hanging ribbon shaft down to swallowtail notch start
    y_notch = y_end - 3
    for y in range(y_crease + 1, y_notch):
        sheen = (y == y_crease + 3 or y == y_crease + 4)
        s0 = ramp[5] if sheen else ramp[4]
        s1 = ramp[4] if sheen else ramp[3]
        s2 = ramp[3] if sheen else ramp[2]
        put_px(img, x_out, y, ramp[0])
        put_px(img, x_out + 1, y, s0)
        put_px(img, x_out + 2, y, s1)
        put_px(img, x_out + 3, y, s2)
        put_px(img, x_out + 4, y, ramp[0])
        if y < y_end - 2:
            put_px(img, x_out + 5, y, shadow_col)

    # Swallowtail V-notch (4 rows: apex + 2 open prong rows + crisp tips)
    # Row 0: V-cut apex
    put_px(img, x_out, y_notch, ramp[0])
    put_px(img, x_out + 1, y_notch, ramp[4])
    put_px(img, x_out + 2, y_notch, ramp[0])
    put_px(img, x_out + 3, y_notch, ramp[2])
    put_px(img, x_out + 4, y_notch, ramp[0])
    put_px(img, x_out + 5, y_notch, shadow_col)

    # Row 1: open center V gap showing hamper weave
    put_px(img, x_out, y_notch + 1, ramp[0])
    put_px(img, x_out + 1, y_notch + 1, ramp[4])
    put_px(img, x_out + 3, y_notch + 1, ramp[2])
    put_px(img, x_out + 4, y_notch + 1, ramp[0])

    # Row 2: lower colored swallowtail points
    put_px(img, x_out, y_notch + 2, ramp[0])
    put_px(img, x_out + 1, y_notch + 2, ramp[3])
    put_px(img, x_out + 3, y_notch + 2, ramp[1])
    put_px(img, x_out + 4, y_notch + 2, ramp[0])

    # Row 3: sharp swallowtail prong tips
    put_px(img, x_out, y_notch + 3, ramp[0])
    put_px(img, x_out + 1, y_notch + 3, ramp[0])
    put_px(img, x_out + 3, y_notch + 3, ramp[0])
    put_px(img, x_out + 4, y_notch + 3, ramp[0])


def make_ribbon_hamper():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    dw = PAL["darkwood"]
    sh = PAL["asphalt"]

    # 1. Soft opaque contact shadow under oval hamper base
    fill_ellipse(img, 16.0, 28.0, 12.2, 2.8, sh[1])
    fill_ellipse(img, 15.8, 28.0, 10.6, 2.1, sh[0])

    # 2. Back braided willow rim & dark interior cavity
    fill_ellipse(img, 15.5, 10.0, 13.5, 5.6, dw[0])
    fill_ellipse(img, 15.5, 10.0, 12.5, 4.7, dw[3])
    for x in range(4, 20):
        ry_back = int(round(10.0 - 4.5 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 12.5) ** 2))))
        put_px(img, x, ry_back, dw[4] if (x % 2 == 0) else dw[3])
    fill_ellipse(img, 15.5, 10.4, 11.4, 3.9, dw[0])
    fill_ellipse(img, 15.5, 10.7, 10.6, 3.3, dw[1])

    # 3. Broad rolls of colored bookmark ribbon packed inside the hamper
    # Back row rolls
    draw_ribbon_roll(img, 6.5, 6.0, 3.0, 6, PAL["green"])
    draw_ribbon_roll(img, 12.5, 4.5, 3.0, 7, PAL["pink"])
    draw_ribbon_roll(img, 18.5, 4.5, 3.0, 7, PAL["teal"])
    draw_ribbon_roll(img, 24.5, 6.0, 3.0, 6, PAL["orange"])

    # Front row broad rolls (feeding the 3 spilling swallowtails)
    draw_ribbon_roll(img, 8.0, 8.5, 3.0, 5, PAL["red"])
    draw_ribbon_roll(img, 15.5, 9.0, 3.0, 5, PAL["yellow"])
    draw_ribbon_roll(img, 23.0, 8.5, 3.0, 5, PAL["blue"])

    # 4. Woven dark oval willow hamper front body (below front rim curve)
    for y in range(10, 29):
        hw = 13.0 - 2.0 * ((y - 10.0) / 18.0)
        xl = int(round(15.5 - hw))
        xr = int(round(15.5 + hw))
        for x in range(xl, xr + 1):
            ry_front = int(round(10.0 + 4.7 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 13.5) ** 2))))
            if y < ry_front:
                continue
            bot_rad = hw
            norm_b = min(1.0, abs(x - 15.5) / max(1.0, bot_rad))
            ry_bot = int(round(25.3 + 2.9 * math.sqrt(max(0.0, 1.0 - norm_b * norm_b))))
            if y > ry_bot:
                continue

            if x == xl or x == xr or y == ry_bot:
                put_px(img, x, y, dw[0])
            elif y == ry_bot - 1:
                # Braided bottom foot ring
                nx = (x - 15.5) / hw
                c = dw[3] if (nx < -0.1 and x % 2 == 0) else (dw[2] if nx < 0.35 else dw[1])
                put_px(img, x, y, c)
            else:
                nx = (x - 15.5) / hw
                if nx < -0.45:
                    base = 3
                elif nx < 0.15:
                    base = 3 if ((x + y) % 2 == 0) else 2
                elif nx < 0.58:
                    base = 2
                else:
                    base = 1

                # Horizontal wicker rod & vertical willow stake basketweave
                stake = (x % 4 == 1)
                rod_crest = ((y + (x // 4)) % 2 == 0)
                if stake:
                    idx = min(5, base + 1) if (y % 2 == 0) else max(1, base - 1)
                elif rod_crest:
                    idx = min(5, base + 1)
                else:
                    idx = max(1, base - 1)
                if nx < -0.25 and rod_crest and (x % 3 == 0):
                    idx = 5
                put_px(img, x, y, dw[idx])

    # 5. Side braided willow handles
    for y in range(9, 14):
        put_px(img, 1, y, dw[0])
        put_px(img, 2, y, dw[4] if y < 12 else dw[3])
        put_px(img, 30, y, dw[0])
        put_px(img, 29, y, dw[2] if y < 12 else dw[1])
    put_px(img, 2, 8, dw[0])
    put_px(img, 2, 14, dw[0])
    put_px(img, 29, 8, dw[0])
    put_px(img, 29, 14, dw[0])

    # 6. Thick braided near willow rim sweeping across the front
    for x in range(2, 30):
        ry_front = int(round(10.0 + 4.7 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 13.5) ** 2))))
        nx = (x - 15.5) / 13.5
        put_px(img, x, ry_front - 1, dw[0])
        if x == 2 or x == 29:
            put_px(img, x, ry_front, dw[0])
            put_px(img, x, ry_front + 1, dw[0])
        else:
            braid = ((x + ry_front) % 3 == 0)
            if nx < -0.2:
                c_top = dw[5] if braid else dw[4]
                c_bot = dw[4] if braid else dw[3]
            elif nx < 0.35:
                c_top = dw[5] if braid else dw[3]
                c_bot = dw[3] if braid else dw[2]
            else:
                c_top = dw[3] if braid else dw[2]
                c_bot = dw[2] if braid else dw[1]
            put_px(img, x, ry_front, c_top)
            put_px(img, x, ry_front + 1, c_bot)
            put_px(img, x, ry_front + 2, dw[0])

    # 7. Three broad bookmark ribbons with long swallowtail ends spilling over near rim
    draw_spilling_swallowtail(img, 6, 5, 11, 13, 26, PAL["red"], dw[0])
    draw_spilling_swallowtail(img, 13, 13, 12, 14, 29, PAL["yellow"], dw[0])
    draw_spilling_swallowtail(img, 21, 22, 11, 13, 25, PAL["blue"], dw[0])

    return img


def draw_scroll_end_roll(img, x0, x1, y_top, y_cap, y_bot, cr, is_left):
    # Top 3/4 cylindrical barrel of rolled scroll end
    hline(img, x0 + 1, x1 - 1, y_top, cr[0])
    for y in range(y_top + 1, y_cap):
        put_px(img, x0, y, cr[0])
        put_px(img, x1, y, cr[0])
        if is_left:
            put_px(img, x0 + 1, y, cr[5])
            put_px(img, x0 + 2, y, cr[6])
            put_px(img, x0 + 3, y, cr[5])
            put_px(img, x0 + 4, y, cr[3])
        else:
            put_px(img, x0 + 1, y, cr[5])
            put_px(img, x0 + 2, y, cr[5])
            put_px(img, x0 + 3, y, cr[4])
            put_px(img, x0 + 4, y, cr[2])

    # Front coiled spiral cross-section end-cap (6x6 rounded cap)
    hline(img, x0 + 1, x1 - 1, y_cap, cr[0])
    hline(img, x0 + 1, x1 - 1, y_bot, cr[0])
    for y in range(y_cap + 1, y_bot):
        put_px(img, x0, y, cr[0])
        put_px(img, x1, y, cr[0])

    # 4x4 interior spiral coil
    ix = x0 + 1
    iy = y_cap + 1
    if is_left:
        grid = [
            [cr[5], cr[5], cr[4], cr[2]],
            [cr[5], cr[1], cr[1], cr[3]],
            [cr[4], cr[1], cr[6], cr[2]],
            [cr[3], cr[2], cr[2], cr[1]],
        ]
    else:
        grid = [
            [cr[5], cr[4], cr[4], cr[2]],
            [cr[4], cr[1], cr[1], cr[2]],
            [cr[3], cr[5], cr[1], cr[2]],
            [cr[2], cr[2], cr[1], cr[1]],
        ]
    for dy in range(4):
        for dx in range(4):
            put_px(img, ix + dx, iy + dy, grid[dy][dx])


def make_scribe_statue():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    st = PAL["stone"]
    ss = PAL["cedar"]
    cr = PAL["cream"]
    sh = PAL["asphalt"]

    # 1. Ground contact shadow around square plinth
    fill_rect(img, 3, 45, 29, 46, sh[1])
    hline(img, 2, 29, 45, sh[1])
    hline(img, 4, 28, 46, sh[0])
    vline(img, 29, 43, 45, sh[1])

    # 2. Square Plinth in strict 3/4 top-down view (y=31..45)
    # Top horizontal plane (y=31..36, x=4..27)
    hline(img, 5, 26, 31, st[0])
    for y in range(32, 37):
        put_px(img, 4, y, st[0])
        put_px(img, 27, y, st[0])
        for x in range(5, 27):
            if y == 32 and x < 19:
                c = st[6]
            elif x < 10:
                c = st[6] if y < 35 else st[5]
            elif x < 21:
                c = st[5]
            else:
                c = st[4]
            put_px(img, x, y, c)
    # Statue base contact shadow on plinth top surface
    fill_rect(img, 7, 33, 25, 35, st[2])
    fill_rect(img, 9, 35, 23, 36, st[2])

    # Upper overhanging cornice molding (y=37..38, x=3..28)
    put_px(img, 3, 37, st[0])
    put_px(img, 28, 37, st[0])
    for x in range(4, 28):
        put_px(img, x, 37, st[6] if x < 18 else (st[5] if x < 25 else st[3]))
    put_px(img, 3, 38, st[0])
    put_px(img, 28, 38, st[0])
    for x in range(4, 28):
        put_px(img, x, 38, st[4] if x < 17 else (st[3] if x < 25 else st[1]))

    # Plinth vertical front face with recessed carved tablet (y=39..42, x=4..27)
    for y in range(39, 43):
        put_px(img, 4, y, st[0])
        put_px(img, 27, y, st[0])
        for x in range(5, 27):
            if y == 39:
                put_px(img, x, y, st[1])
            elif x in (5, 6):
                put_px(img, x, y, st[4])
            elif x in (25, 26):
                put_px(img, x, y, st[2])
            else:
                # Recessed panel x=7..24, y=40..42
                if y == 40 or x == 7:
                    put_px(img, x, y, st[1])
                elif y == 42:
                    put_px(img, x, y, st[4] if x < 20 else st[3])
                else:
                    # Carved relief inscription bar at y=41
                    if 10 <= x <= 21 and (x % 3 != 0):
                        put_px(img, x, y, st[1])
                    else:
                        put_px(img, x, y, st[3] if x < 18 else st[2])

    # Plinth stepped bottom base molding (y=43..45, x=3..28)
    put_px(img, 3, 43, st[0])
    put_px(img, 28, 43, st[0])
    for x in range(4, 28):
        put_px(img, x, 43, st[5] if x < 16 else (st[4] if x < 24 else st[2]))
    put_px(img, 3, 44, st[0])
    put_px(img, 28, 44, st[0])
    for x in range(4, 28):
        put_px(img, x, 44, st[3] if x < 16 else (st[2] if x < 24 else st[1]))
    hline(img, 3, 28, 45, st[0])

    # 3. Carved sandstone cubic seat visible flanking the scribe's legs (y=27..34)
    for y in range(27, 35):
        put_px(img, 6, y, ss[0])
        put_px(img, 7, y, ss[4] if y < 30 else ss[3])
        put_px(img, 24, y, ss[2] if y < 30 else ss[1])
        put_px(img, 25, y, ss[0])
    hline(img, 6, 8, 34, ss[0])
    hline(img, 23, 25, 34, ss[0])

    # 4. Seated sandstone legs, knees, pleated robe, and bare feet (y=25..36)
    for y in range(25, 34):
        put_px(img, 8, y, ss[0])
        put_px(img, 23, y, ss[0])
        for x in range(9, 23):
            if y == 26:
                c = ss[1]  # Shadow cast by broad scroll onto knees
            elif x in (15, 16):
                # Central vertical robe fold valley between knees
                c = ss[1] if x == 15 else ss[3]
            elif x < 15:
                # Lit left knee column
                c = ss[5] if x in (9, 10) else (ss[4] if x < 13 else ss[3])
            else:
                # Shaded right knee column
                c = ss[4] if x == 17 else (ss[3] if x < 20 else (ss[2] if x == 21 else ss[1]))
            if y == 32 and x not in (15, 16):
                c = ss[2] if x < 15 else ss[1]  # Carved kilt hem line
            put_px(img, x, y, c)
    hline(img, 8, 23, 33, ss[2])
    put_px(img, 8, 33, ss[0])
    put_px(img, 23, 33, ss[0])

    # Carved sandstone feet projecting onto plinth top (y=34..36)
    for fx0, fx1, lit in [(9, 13, True), (18, 22, False)]:
        for y in (34, 35):
            put_px(img, fx0 - 1, y, ss[0])
            put_px(img, fx1 + 1, y, ss[0])
            for x in range(fx0, fx1 + 1):
                if y == 35 and (x == fx0 + 1 or x == fx0 + 3):
                    put_px(img, x, y, ss[2] if lit else ss[1])
                else:
                    put_px(img, x, y, (ss[5] if x < fx0 + 3 else ss[4]) if lit else (ss[4] if x < fx0 + 2 else ss[3]))
        hline(img, fx0 - 1, fx1 + 1, 36, ss[0])

    # 5. Upper torso, broad shoulders top plane, collar, and bent elbows (y=11..19)
    # Shoulder top plane (y=11..13, x=6..25)
    hline(img, 7, 24, 11, ss[0])
    for y in (12, 13):
        put_px(img, 6, y, ss[0])
        put_px(img, 25, y, ss[0])
        for x in range(7, 25):
            if x < 13:
                c = ss[6] if y == 12 else ss[5]
            elif x < 19:
                c = ss[5] if y == 12 else ss[4]
            else:
                c = ss[4] if y == 12 else ss[3]
            put_px(img, x, y, c)

    # Chest with carved pectoral collar + bent upper arms flaring to elbows at x=5..8 and x=23..26
    for y in range(14, 20):
        # Left bent arm & elbow (outer outline at x=5)
        put_px(img, 5, y, ss[0])
        put_px(img, 6, y, ss[5] if y < 18 else ss[4])
        put_px(img, 7, y, ss[4])
        put_px(img, 8, y, ss[3] if y < 18 else ss[4])
        put_px(img, 9, y, ss[1])  # Arm-torso gap shadow

        # Torso & carved collar (x=10..21)
        for x in range(10, 22):
            if y == 14 and 11 <= x <= 20:
                c = ss[2]  # Collar groove
            elif y == 15 and 11 <= x <= 20:
                c = ss[6] if x < 16 else ss[5]  # Raised collar ridge
            elif y == 16 and 12 <= x <= 19:
                c = ss[2]
            else:
                c = ss[4] if x < 15 else (ss[3] if x < 19 else ss[2])
            put_px(img, x, y, c)

        # Right bent arm & elbow (outer outline at x=26)
        put_px(img, 22, y, ss[1])  # Arm-torso gap shadow
        put_px(img, 23, y, ss[3])
        put_px(img, 24, y, ss[2])
        put_px(img, 25, y, ss[2] if y < 17 else ss[1])
        put_px(img, 26, y, ss[0])

    # 6. Carved sandstone scribe head & pleated headcloth (y=2..12, x=10..21)
    hline(img, 13, 18, 2, ss[0])
    # Rounded headcloth top plane (y=3..5)
    for y, x0, x1 in [(3, 11, 20), (4, 10, 21), (5, 10, 21)]:
        put_px(img, x0, y, ss[0])
        put_px(img, x1, y, ss[0])
        for x in range(x0 + 1, x1):
            if y == 5 and 12 <= x <= 19:
                c = ss[2] if x > 16 else ss[3]  # Headband line
            elif x < 15:
                c = ss[6]
            elif x < 18:
                c = ss[5]
            else:
                c = ss[4]
            put_px(img, x, y, c)

    # Sculpted face (x=12..19) flanked by pleated headcloth lappets (x=10..11, 20..21)
    for y in range(6, 12):
        put_px(img, 10, y, ss[0])
        put_px(img, 11, y, ss[5] if (y % 2 == 0) else ss[3])
        put_px(img, 20, y, ss[3] if (y % 2 == 0) else ss[2])
        put_px(img, 21, y, ss[0])

        for x in range(12, 20):
            if y == 6:
                c = ss[5] if x < 16 else ss[4]
            elif y == 7:
                # Carved sandstone eyes & nose bridge
                if x in (13, 14, 17, 18):
                    c = ss[1]
                elif x in (15, 16):
                    c = ss[5]
                else:
                    c = ss[4] if x == 12 else ss[3]
            elif y in (8, 9):
                if x in (15, 16):
                    c = ss[6] if (x == 15 and y == 8) else ss[5]
                elif x < 15:
                    c = ss[5] if y == 8 else ss[4]
                else:
                    c = ss[4] if y == 8 else ss[3]
            elif y == 10:
                if 14 <= x <= 17:
                    c = ss[2]  # Serene carved mouth
                else:
                    c = ss[4] if x < 14 else ss[3]
            else:
                # Chin at y=11
                if x in (12, 19):
                    c = ss[1]
                else:
                    c = ss[4] if x < 16 else ss[3]
            put_px(img, x, y, c)
    # Under-chin & lappet tips at y=12
    put_px(img, 10, 12, ss[0])
    put_px(img, 11, 12, ss[4])
    hline(img, 12, 19, 12, ss[1])
    hline(img, 13, 18, 12, ss[0])
    put_px(img, 20, 12, ss[2])
    put_px(img, 21, 12, ss[0])

    # 7. Broad scroll stretched taut across both knees (x=6..25, y=19..25)
    hline(img, 6, 25, 19, cr[0])
    for y in range(20, 25):
        for x in range(6, 26):
            if y == 24:
                c = cr[4] if x < 16 else cr[3]  # Front lip bevel of scroll
            elif x < 14:
                c = cr[6] if y < 22 else cr[5]
            elif x < 20:
                c = cr[5]
            else:
                c = cr[4]
            # Subtle inscribed scribe lines across the open scroll top plane
            if y in (21, 23) and ((9 <= x <= 14) or (16 <= x <= 22)) and (x % 2 == 1):
                c = cr[2]
            put_px(img, x, y, c)
    hline(img, 6, 25, 25, cr[0])

    # 8. Rolled scroll ends jutting out past the elbows (x=1..6 and x=25..30, y=17..26)
    draw_scroll_end_roll(img, 1, 6, 17, 21, 26, cr, is_left=True)
    draw_scroll_end_roll(img, 25, 30, 17, 21, 26, cr, is_left=False)

    # 9. Scribe's carved hands pressing down onto the scroll edges inside the rolls
    # Left hand (x=6..9, y=18..20)
    hline(img, 6, 8, 18, ss[5])
    put_px(img, 9, 18, ss[0])
    put_px(img, 6, 19, ss[0])
    put_px(img, 7, 19, ss[5])
    put_px(img, 8, 19, ss[4])
    put_px(img, 9, 19, ss[0])
    hline(img, 7, 9, 20, ss[0])

    # Right hand (x=22..25, y=18..20)
    put_px(img, 22, 18, ss[0])
    hline(img, 23, 25, 18, ss[3])
    put_px(img, 22, 19, ss[0])
    put_px(img, 23, 19, ss[4])
    put_px(img, 24, 19, ss[3])
    put_px(img, 25, 19, ss[0])
    hline(img, 22, 24, 20, ss[0])

    return img


def make_leather_screen():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    ch = PAL["cha"]
    mp = PAL["maple"]
    yl = PAL["yellow"]
    sh = PAL["asphalt"]

    # Helper for zigzag top Y-offset along each panel (range 0..8 px depth)
    def y_off_p1(x):
        return int(round((x - 3) * 8.0 / 12.0))

    def y_off_p2(x):
        return int(round((30 - x) * 8.0 / 11.0))

    def y_off_p3(x):
        return int(round((x - 33) * 8.0 / 12.0))

    # 1. Soft opaque contact shadow following the deep zigzag floor footprint
    for x in range(2, 47):
        if x <= 15:
            yb = 20 + y_off_p1(max(3, x))
        elif x <= 19:
            yb = 29
        elif x <= 30:
            yb = 20 + y_off_p2(x)
        elif x <= 33:
            yb = 20
        else:
            yb = 20 + y_off_p3(min(45, x))
        put_px(img, x, yb + 1, sh[0])
        put_px(img, x, yb + 2, sh[1])
        if x >= 44:
            put_px(img, x + 1, yb, sh[1])
            put_px(img, x + 1, yb + 1, sh[1])

    # 2. Panel 1: Left stiff calfskin book cover (x=2..15, angled front-left, lit)
    # Left 2px stiff board edge thickness at x=2..3
    vline(img, 2, 2, 20, ch[0])
    vline(img, 3, 3, 19, ch[6])
    put_px(img, 3, 2, ch[0])
    put_px(img, 3, 20, ch[0])

    for x in range(4, 16):
        yo = y_off_p1(x)
        yt = 2 + yo
        yb = 20 + yo
        # 3px thick top board edge plane (clearly visible from 3/4 above)
        put_px(img, x, yt, ch[0])
        put_px(img, x, yt + 1, ch[7] if x < 11 else ch[6])
        put_px(img, x, yt + 2, ch[6] if x < 11 else ch[5])
        put_px(img, x, yt + 3, ch[3])  # Bevel crease between top thickness and front face

        # Front calfskin leather face
        for y in range(yt + 4, yb):
            dy = y - (yt + 4)
            base = ch[5] if (x + dy < 18) else ch[4]
            # Blind-tooled rectangular bookbinder cover border
            if x == 6 and 2 <= dy <= 11:
                c = ch[3]
            elif x == 7 and 2 <= dy <= 11:
                c = ch[6]
            elif x == 13 and 2 <= dy <= 11:
                c = ch[3]
            elif 6 <= x <= 13 and dy == 2:
                c = ch[3]
            elif 7 <= x <= 13 and dy == 3:
                c = ch[6]
            elif 6 <= x <= 13 and dy == 11:
                c = ch[3]
            # Central stamped bookbinder diamond lozenge
            elif (x == 10 and dy in (6, 8)) or (x in (9, 11) and dy == 7):
                c = ch[3]
            elif x == 10 and dy == 7:
                c = ch[6]
            else:
                c = base
            put_px(img, x, y, c)
        put_px(img, x, yb, ch[0])

    # 3. Panel 2: Center stiff calfskin book cover (x=19..29, angled back-right, shaded)
    for x in range(19, 30):
        yo = y_off_p2(x)
        yt = 2 + yo
        yb = 20 + yo
        # 3px thick top board edge still catches overhead top-left light
        put_px(img, x, yt, ch[0])
        put_px(img, x, yt + 1, ch[6] if x < 25 else ch[5])
        put_px(img, x, yt + 2, ch[5] if x < 25 else ch[4])
        put_px(img, x, yt + 3, ch[1])

        # Shaded front-right calfskin face
        for y in range(yt + 4, yb):
            dy = y - (yt + 4)
            base = ch[3] if dy < 7 else ch[2]
            # Blind-tooled inset rectangular frame
            if x == 21 and 2 <= dy <= 11:
                c = ch[1]
            elif x == 27 and 2 <= dy <= 11:
                c = ch[4]
            elif 21 <= x <= 27 and dy == 2:
                c = ch[1]
            elif 21 <= x <= 27 and dy == 11:
                c = ch[4]
            # Central stamped diamond
            elif (x == 24 and dy in (6, 8)) or (x in (23, 25) and dy == 7):
                c = ch[1]
            elif x == 24 and dy == 7:
                c = ch[4]
            else:
                c = base
            put_px(img, x, y, c)
        put_px(img, x, yb, ch[0])

    # 4. Panel 3: Right stiff calfskin book cover (x=33..45, angled front-left, lit)
    for x in range(33, 44):
        yo = y_off_p3(x)
        yt = 2 + yo
        yb = 20 + yo
        # 3px thick top board edge
        put_px(img, x, yt, ch[0])
        put_px(img, x, yt + 1, ch[6])
        put_px(img, x, yt + 2, ch[5])
        put_px(img, x, yt + 3, ch[3])

        # Lit front-left calfskin face
        for y in range(yt + 4, yb):
            dy = y - (yt + 4)
            base = ch[5] if (x - 33 + dy < 13) else ch[4]
            # Blind-tooled inset rectangular frame
            if x == 35 and 2 <= dy <= 11:
                c = ch[3]
            elif x == 36 and 2 <= dy <= 11:
                c = ch[6]
            elif x == 41 and 2 <= dy <= 11:
                c = ch[3]
            elif 35 <= x <= 41 and dy == 2:
                c = ch[3]
            elif 36 <= x <= 41 and dy == 3:
                c = ch[6]
            elif 35 <= x <= 41 and dy == 11:
                c = ch[3]
            # Central stamped diamond
            elif (x == 38 and dy in (6, 8)) or (x in (37, 39) and dy == 7):
                c = ch[3]
            elif x == 38 and dy == 7:
                c = ch[6]
            else:
                c = base
            put_px(img, x, y, c)
        put_px(img, x, yb, ch[0])

    # Right outer 2px stiff board thickness edge (x=44..45, y=10..28)
    put_px(img, 44, 10, ch[0])
    vline(img, 44, 11, 27, ch[3])
    put_px(img, 44, 28, ch[0])
    vline(img, 45, 11, 28, ch[0])

    # 5. Fold 2 (Far Fold): Rounded burgundy quarter-bound spine (x=29..33, y=1..20)
    # Semicircular rounded burgundy spine top dome arching behind the hinge
    hline(img, 30, 32, 1, mp[0])
    put_px(img, 29, 2, mp[0])
    put_px(img, 30, 2, mp[4])
    put_px(img, 31, 2, mp[5])
    put_px(img, 32, 2, mp[4])
    put_px(img, 33, 2, mp[0])

    put_px(img, 29, 3, mp[0])
    put_px(img, 30, 3, mp[3])
    put_px(img, 31, 3, mp[2])  # Hinge inner hollow
    put_px(img, 32, 3, mp[4])
    put_px(img, 33, 3, mp[0])

    for y in range(4, 20):
        band = (y in (7, 11, 15, 18))
        put_px(img, 29, y, mp[1])
        put_px(img, 30, y, mp[4] if band else mp[3])
        put_px(img, 31, y, mp[2] if band else mp[1])
        put_px(img, 32, y, mp[5] if band else mp[4])
        put_px(img, 33, y, mp[1])
    hline(img, 29, 33, 20, mp[0])

    # 6. Fold 1 (Near Fold): Prominent convex rounded burgundy spine (x=15..19, y=10..29)
    # Rounded 3/4 semicircular headcap top plane
    hline(img, 16, 18, 9, mp[0])
    put_px(img, 15, 10, mp[0])
    put_px(img, 16, 10, mp[5])
    put_px(img, 17, 10, mp[4])
    put_px(img, 18, 10, mp[3])
    put_px(img, 19, 10, mp[0])

    put_px(img, 15, 11, mp[0])
    put_px(img, 16, 11, mp[5])
    put_px(img, 17, 11, mp[5])
    put_px(img, 18, 11, mp[4])
    put_px(img, 19, 11, mp[0])

    put_px(img, 15, 12, mp[1])
    hline(img, 16, 18, 12, mp[2])  # Headcap rim crease
    put_px(img, 19, 12, mp[0])

    # Cylindrical burgundy spine body with 4 raised horizontal bookbinder hub cords
    for y in range(13, 29):
        band = (y in (15, 19, 23, 26))
        band_shadow = (y in (16, 20, 24, 27))
        put_px(img, 15, y, mp[0])
        if band:
            put_px(img, 16, y, mp[5])
            put_px(img, 17, y, mp[4])
            put_px(img, 18, y, mp[3])
        elif band_shadow:
            put_px(img, 16, y, mp[3])
            put_px(img, 17, y, mp[2])
            put_px(img, 18, y, mp[1])
        else:
            put_px(img, 16, y, mp[4])
            put_px(img, 17, y, mp[3])
            put_px(img, 18, y, mp[2])
        put_px(img, 19, y, mp[0])
    put_px(img, 15, 28, mp[0])
    hline(img, 16, 18, 29, mp[0])
    put_px(img, 19, 28, mp[0])

    # 7. Chunky brass corners on the two outer calfskin panels (Panel 1 & Panel 3)
    # Panel 1 Top-Left Outer Brass Corner (x=2..7)
    vline(img, 2, 2, 7, yl[0])
    for dx in range(1, 6):
        x = 2 + dx
        yo = y_off_p1(max(3, x))
        yt = 2 + yo
        span = 7 - dx  # Chunky mitred diagonal brass corner plate (6px down to 2px)
        put_px(img, x, yt, yl[0])
        for k in range(1, span):
            if k <= 2:
                c = yl[5] if dx <= 2 else yl[4]  # Top brass wrap lip
            elif k == span - 1 or dx == 5:
                c = yl[1]  # Inner bevel seam against leather
            else:
                c = yl[4] if dx <= 2 else yl[3]
            put_px(img, x, yt + k, c)
    # Brass corner rivet
    put_px(img, 4, 5, yl[5])
    put_px(img, 4, 6, yl[1])

    # Panel 1 Bottom-Left Outer Brass Corner (x=2..7)
    vline(img, 2, 15, 20, yl[0])
    for dx in range(1, 6):
        x = 2 + dx
        yo = y_off_p1(max(3, x))
        yb = 20 + yo
        span = 6 - dx
        put_px(img, x, yb, yl[0])
        for k in range(1, span + 1):
            y = yb - k
            if k == span or dx == 5:
                c = yl[1]
            elif dx <= 2 and k >= span - 1:
                c = yl[5]
            elif dx <= 2:
                c = yl[4]
            else:
                c = yl[3]
            put_px(img, x, y, c)
    put_px(img, 4, 18, yl[5])
    put_px(img, 4, 19, yl[1])

    # Panel 3 Top-Right Outer Brass Corner (x=40..45)
    vline(img, 45, 10, 16, yl[0])
    for dx in range(0, 5):
        x = 44 - dx
        yo = y_off_p3(min(44, x)) if x < 44 else 8
        yt = 2 + yo
        span = 6 - dx
        put_px(img, x, yt, yl[0])
        for k in range(1, span + 1):
            if x == 44:
                c = yl[2] if k > 2 else yl[3]  # Right edge thickness of brass cap
            elif k <= 2:
                c = yl[5] if dx <= 2 else yl[4]  # Top brass wrap over stiff board
            elif k == span or dx == 4:
                c = yl[1]
            else:
                c = yl[4] if dx >= 2 else yl[3]
            put_px(img, x, yt + k, c)
    put_px(img, 42, 13, yl[5])
    put_px(img, 42, 14, yl[1])

    # Panel 3 Bottom-Right Outer Brass Corner (x=40..45)
    vline(img, 45, 23, 28, yl[0])
    for dx in range(0, 5):
        x = 44 - dx
        yo = y_off_p3(min(44, x)) if x < 44 else 8
        yb = 20 + yo
        span = 6 - dx
        put_px(img, x, yb, yl[0])
        for k in range(1, span):
            y = yb - k
            if x == 44:
                c = yl[2]
            elif k == span - 1 or dx == 4:
                c = yl[1]
            elif k == span - 2 and dx >= 1:
                c = yl[4]
            else:
                c = yl[3] if dx >= 1 else yl[2]
            put_px(img, x, y, c)
    put_px(img, 42, 25, yl[5])
    put_px(img, 42, 26, yl[1])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Touch ImageDraw to affirm availability per contract
    _ = ImageDraw

    sprites = [
        ("fa-library-bookbinder-ribbon-hamper", (32, 32), make_ribbon_hamper()),
        ("fa-library-scribe-statue", (32, 48), make_scribe_statue()),
        ("fa-library-bookbinder-leather-screen", (48, 32), make_leather_screen()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()