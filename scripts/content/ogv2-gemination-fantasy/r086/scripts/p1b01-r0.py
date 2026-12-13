import math
import os
import random
import sys
from PIL import Image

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
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}
TRANSPARENT = (0, 0, 0, 0)


def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                px(img, x, y, col)


def draw_giant_brass_funnel_horn():
    img = Image.new("RGBA", (48, 32), TRANSPARENT)
    Y = PAL["yellow"]
    W = PAL["wood"]
    S = PAL["steel"]
    P = PAL["pavement"]

    # 1. Opaque ground contact shadow under cradle and overhanging bell
    fill_ellipse(img, 9.5, 28.6, 4.6, 1.3, P[1])
    hline(img, 8, 11, 28, P[0])
    for y in range(28, 31):
        x_pad = 1 if y == 30 else 0
        hline(img, 15 + x_pad, 43 - x_pad, y, P[1])
    hline(img, 16, 42, 28, P[0])
    hline(img, 16, 22, 29, P[0])
    hline(img, 36, 42, 29, P[0])

    # 2. Back section of low wooden cradle (behind brass horn)
    # Back feet peeking slightly
    rect(img, 18, 25, 21, 27, W[0])
    rect(img, 19, 25, 20, 26, W[1])
    rect(img, 36, 25, 39, 27, W[0])
    rect(img, 37, 25, 38, 26, W[1])

    # Back horizontal rail (visible behind lower gap & ends)
    rect(img, 16, 16, 42, 20, W[0])
    hline(img, 17, 41, 17, W[4])
    hline(img, 17, 41, 18, W[2])
    hline(img, 17, 41, 19, W[1])

    # Left and right end cross-timbers connecting back rail to front rail
    for x in range(16, 19):
        vline(img, x, 17, 23, W[4] if x == 17 else W[0])
    for x in range(40, 43):
        vline(img, x, 16, 23, W[3] if x == 41 else W[0])

    # 3. Straight brass speaking trumpet cone (tapered right back -> flared front-left bell)
    # Axis from (43.0, 13.5) to (10.0, 16.5)
    for x in range(10, 44):
        u = (43.0 - x) / 33.0  # 0.0 at back tip (x=43), 1.0 at bell neck (x=10)
        yc = 13.5 + 3.0 * u
        # Straight conical taper with slight bell flare near x=10..14
        r = 2.1 + 5.7 * u
        if x < 15:
            flare = ((15.0 - x) / 5.0) ** 1.6 * 2.1
            r += flare

        yt = int(round(yc - r))
        yb = int(round(yc + r))
        span = max(1, yb - yt)

        for y in range(yt, yb + 1):
            if y == yt or y == yb:
                px(img, x, y, Y[0])
            else:
                t = (y - yt) / float(span)
                if t < 0.16:
                    col = Y[3]
                elif t < 0.31:
                    col = Y[5] if (x < 34 or (x + y) % 3 != 0) else Y[4]
                elif t < 0.50:
                    col = Y[4]
                elif t < 0.68:
                    col = Y[3]
                elif t < 0.84:
                    col = Y[2]
                elif t < 0.93:
                    col = Y[1]
                else:
                    col = Y[2]  # subtle wood-cradle bounce light
                px(img, x, y, col)

    # Curved cross-contour brass reinforcing bands (convex-rightward matching front-left bell)
    for x_base, rx_band in [(22.2, 2.0), (32.8, 1.3)]:
        u = (43.0 - x_base) / 33.0
        yc = 13.5 + 3.0 * u
        r = 2.1 + 5.7 * u + 0.3
        yt = int(round(yc - r))
        yb = int(round(yc + r))
        for y in range(yt, yb + 1):
            ny = (y - yc) / max(1.0, r)
            if abs(ny) <= 1.0:
                dx = rx_band * math.sqrt(max(0.0, 1.0 - ny * ny))
                xb = int(round(x_base + dx))
                if y == yt or y == yb:
                    px(img, xb, y, Y[0])
                    px(img, xb + 1, y, Y[0])
                else:
                    t = (y - yt) / float(max(1, yb - yt))
                    ridge_col = Y[5] if t < 0.45 else (Y[4] if t < 0.72 else Y[2])
                    shade_col = Y[2] if t < 0.50 else Y[1]
                    px(img, xb, y, ridge_col)
                    px(img, xb + 1, y, shade_col)

    # Tapered back mouthpiece ring / ferrule at x=43..45
    vline(img, 43, 11, 16, Y[2])
    px(img, 43, 11, Y[0])
    px(img, 43, 16, Y[0])
    vline(img, 44, 11, 16, Y[4])
    px(img, 44, 12, Y[5])
    px(img, 44, 15, Y[2])
    px(img, 44, 11, Y[0])
    px(img, 44, 16, Y[0])
    vline(img, 45, 12, 15, Y[0])
    px(img, 45, 13, Y[3])
    px(img, 45, 14, Y[1])

    # 4. Large square brass grip rising above tapered back (x=28..40, y=2..11)
    # Mounting flange along top of tapered cone
    hline(img, 28, 40, 11, Y[4])
    px(img, 28, 11, Y[0])
    px(img, 40, 11, Y[0])
    hline(img, 32, 37, 10, Y[0])

    # Top bar of square grip (3/4 top plane + front face)
    hline(img, 29, 39, 2, Y[0])
    px(img, 28, 3, Y[0])
    hline(img, 29, 38, 3, Y[5])
    px(img, 39, 3, Y[4])
    px(img, 40, 3, Y[0])

    px(img, 28, 4, Y[0])
    hline(img, 29, 38, 4, Y[4])
    px(img, 39, 4, Y[3])
    px(img, 40, 4, Y[0])

    px(img, 28, 5, Y[0])
    px(img, 29, 5, Y[4])
    hline(img, 30, 37, 5, Y[3])
    hline(img, 38, 39, 5, Y[2])
    px(img, 40, 5, Y[0])

    # Inner hole top outline & vertical square posts (y=6..10)
    px(img, 28, 6, Y[0])
    px(img, 29, 6, Y[4])
    px(img, 30, 6, Y[3])
    px(img, 31, 6, Y[2])
    hline(img, 32, 37, 6, Y[0])
    px(img, 38, 6, Y[3])
    px(img, 39, 6, Y[1])
    px(img, 40, 6, Y[0])

    for y in range(7, 10):
        # Left post with 3/4 inner depth wall
        px(img, 28, y, Y[0])
        px(img, 29, y, Y[4])
        px(img, 30, y, Y[3])
        px(img, 31, y, Y[1])
        px(img, 32, y, Y[0])
        # Transparent square grip aperture
        for xh in range(33, 37):
            px(img, xh, y, TRANSPARENT)
        # Right post
        px(img, 37, y, Y[0])
        px(img, 38, y, Y[3])
        px(img, 39, y, Y[1])
        px(img, 40, y, Y[0])

    # Base of posts joining horn at y=10
    px(img, 28, 10, Y[0])
    px(img, 29, 10, Y[4])
    px(img, 30, 10, Y[3])
    px(img, 31, 10, Y[2])
    px(img, 38, 10, Y[3])
    px(img, 39, 10, Y[1])
    px(img, 40, 10, Y[0])

    # 5. Wide flared brass bell opening facing front-left
    bcx, bcy = 9.2, 16.5
    rx_out, ry_out = 5.2, 10.3
    icx, icy = 8.9, 16.5
    rx_in, ry_in = 3.3, 8.0

    for y in range(5, 28):
        for x in range(3, 16):
            do = ((x - bcx) / rx_out) ** 2 + ((y - bcy) / ry_out) ** 2
            if do <= 1.0:
                # Check if outer pixel on bell ellipse
                is_edge = False
                for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    ndo = ((x + dx - bcx) / rx_out) ** 2 + ((y + dy - bcy) / ry_out) ** 2
                    if ndo > 1.0:
                        is_edge = True
                        break

                di = ((x - icx) / rx_in) ** 2 + ((y - icy) / ry_in) ** 2
                if is_edge:
                    if x <= 10 or y <= 7 or y >= 25:
                        px(img, x, y, Y[0])
                    else:
                        # Front-right rolled rim overlapping cone
                        px(img, x, y, Y[2] if y < 17 else Y[1])
                elif di > 1.0:
                    # Thick rolled brass bell rim
                    if y < 14 and x <= 11:
                        px(img, x, y, Y[5])
                    elif y < 18:
                        px(img, x, y, Y[4] if x >= 11 else Y[5])
                    elif y < 23:
                        px(img, x, y, Y[3] if x >= 10 else Y[4])
                    else:
                        px(img, x, y, Y[2] if x >= 10 else Y[3])
                else:
                    # Inside hollow funnel mouth facing front-left
                    is_in_edge = False
                    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                        ndi = ((x + dx - icx) / rx_in) ** 2 + ((y + dy - icy) / ry_in) ** 2
                        if ndi > 1.0:
                            is_in_edge = True
                            break
                    dbore = ((x - 10.3) / 1.4) ** 2 + ((y - 16.3) / 3.3) ** 2
                    if is_in_edge:
                        if x <= 9 or y <= 14:
                            px(img, x, y, Y[0])
                        else:
                            px(img, x, y, Y[2])
                    elif dbore <= 1.0:
                        px(img, x, y, Y[0])
                    else:
                        # Shaded upper-left throat, warm reflected brass on lower-right curve
                        if y <= 12 or (x <= 7 and y <= 16):
                            px(img, x, y, Y[0])
                        elif y <= 16 or x <= 7:
                            px(img, x, y, Y[1])
                        elif y >= 19 and x >= 9 and di > 0.35:
                            px(img, x, y, Y[4] if (y in (20, 21) and x == 10) else Y[3])
                        else:
                            px(img, x, y, Y[2])

    # 6. Front section of low wooden cradle (holding the brass horn snugly)
    # Left front U-saddle support (x=18..23)
    rect(img, 18, 19, 20, 23, W[0])
    px(img, 19, 19, W[6])
    px(img, 19, 20, W[5])
    px(img, 19, 21, W[4])
    px(img, 19, 22, W[3])
    # Right shoulder of left U-notch
    rect(img, 22, 20, 24, 23, W[0])
    px(img, 23, 20, W[5])
    px(img, 23, 21, W[4])
    px(img, 23, 22, W[3])

    # Right front U-saddle support (taller to cradle tapered rear, x=34..40)
    rect(img, 34, 15, 36, 23, W[0])
    px(img, 35, 15, W[6])
    px(img, 35, 16, W[5])
    vline(img, 35, 17, 22, W[4])
    # Saddle dip under narrow cone at x=37..38
    hline(img, 36, 38, 17, W[0])
    hline(img, 36, 38, 18, W[5])
    rect(img, 36, 19, 38, 22, W[3])
    # Right shoulder of right saddle
    rect(img, 38, 15, 40, 23, W[0])
    px(img, 39, 15, W[5])
    px(img, 39, 16, W[4])
    vline(img, 39, 17, 22, W[3])

    # Front horizontal timber beam (x=16..42, y=22..26)
    hline(img, 16, 42, 22, W[0])
    # Merge saddle fronts seamlessly into front beam
    for xs in (19, 23, 35, 37, 38, 39):
        px(img, xs, 22, W[4])
    # Visible 3/4 top plane of front rail
    hline(img, 17, 41, 23, W[5])
    hline(img, 17, 20, 23, W[4])  # slight shadow from wide bell
    hline(img, 24, 34, 23, W[6])  # lit top edge between saddles
    px(img, 16, 23, W[0])
    px(img, 42, 23, W[0])

    # Front vertical face of beam with wood grain
    for y, base_c in [(24, W[4]), (25, W[3])]:
        px(img, 16, y, W[0])
        hline(img, 17, 41, y, base_c)
        px(img, 42, y, W[0])
    hline(img, 22, 26, 24, W[5])
    hline(img, 28, 33, 25, W[2])
    hline(img, 16, 42, 26, W[0])

    # Sturdy low wooden block feet (left x=17..21, right x=37..41)
    for fx in (17, 37):
        rect(img, fx, 26, fx + 4, 28, W[0])
        px(img, fx + 1, 26, W[4])
        px(img, fx + 2, 26, W[3])
        px(img, fx + 3, 26, W[2])
        px(img, fx + 1, 27, W[4])
        px(img, fx + 2, 27, W[3])
        px(img, fx + 3, 27, W[2])

    # Forged iron corner straps / bolts on wooden cradle
    for bx, by in [(17, 24), (41, 24), (35, 18), (39, 18), (19, 21)]:
        px(img, bx, by, S[4])
        px(img, bx, by + 1, S[1])

    return img


def draw_copper_jug_rack():
    img = Image.new("RGBA", (48, 32), TRANSPARENT)
    O = PAL["orange"]
    W = PAL["wood"]
    S = PAL["steel"]
    P = PAL["pavement"]

    # 1. Opaque contact shadow beneath the low oak rack
    for y in range(28, 31):
        pad = 1 if y == 30 else 0
        hline(img, 3 + pad, 44 - pad, y, P[1])
    hline(img, 4, 10, 28, P[0])
    hline(img, 4, 9, 29, P[0])
    hline(img, 38, 43, 28, P[0])
    hline(img, 39, 43, 29, P[0])
    hline(img, 11, 37, 28, P[0])

    # 2. Back elements of low oak rack
    # Short rear oak legs
    for lx in (6, 39):
        rect(img, lx, 24, lx + 3, 27, W[0])
        rect(img, lx + 1, 24, lx + 2, 26, W[2])

    # Back horizontal oak rail (y=11..15)
    rect(img, 4, 11, 43, 15, W[0])
    hline(img, 5, 42, 12, W[6])
    hline(img, 5, 42, 13, W[5])
    hline(img, 5, 42, 14, W[3])

    # Left and right 3/4 oak side rails (x=3..5 and x=42..44, y=12..21)
    rect(img, 3, 12, 5, 21, W[0])
    vline(img, 4, 13, 20, W[5])
    px(img, 4, 13, W[6])
    rect(img, 42, 12, 44, 21, W[0])
    vline(img, 43, 13, 20, W[4])

    # Internal oak slot dividers (x=16..18 and x=29..31, y=13..20)
    for dx in (17, 30):
        rect(img, dx - 1, 13, dx + 1, 20, W[0])
        vline(img, dx, 14, 19, W[5])

    # 3. Inverted copper pitcher necks & rims peeking out below the rack (y=24..26)
    jug_specs = [
        (11.0, 5.5, 0),
        (23.5, 6.0, 1),
        (36.0, 5.5, 2),
    ]
    for cx, _, _ in jug_specs:
        nx0 = int(round(cx - 3.0))
        nx1 = int(round(cx + 3.0))
        # Shadowed neck & rolled mouth rim facing down
        hline(img, nx0, nx1, 24, O[1])
        px(img, nx0, 24, O[0])
        px(img, nx1, 24, O[0])
        # Flared lip + small pouring spout notch on left-front
        hline(img, nx0 - 1, nx1, 25, O[2])
        px(img, nx0 - 1, 25, O[0])
        px(img, nx0, 25, O[3])
        px(img, nx1, 25, O[0])
        hline(img, nx0 - 1, nx1, 26, O[0])

    # 4. Three hammered copper pitchers nested neck-down (rounded bottoms uppermost)
    hw_profile = {
        3: 2.7,
        4: 4.0,
        5: 4.7,
        6: 5.1,
        7: 5.4,
        8: 5.5,
        9: 5.5,
        10: 5.5,
        11: 5.5,
        12: 5.5,
        13: 5.4,
        14: 5.0,
        15: 4.5,
        16: 3.9,
        17: 3.4,
        18: 3.1,
        19: 3.0,
    }

    for cx, max_hw, j_idx in jug_specs:
        scale = max_hw / 5.5
        for y in range(3, 20):
            hw = hw_profile[y] * scale
            x0 = int(math.ceil(cx - hw))
            x1 = int(math.floor(cx + hw))
            for x in range(x0, x1 + 1):
                if y == 3 or x == x0 or x == x1:
                    px(img, x, y, O[0])
                else:
                    nx = (x - cx) / max(1.0, hw)
                    ny = (y - 9.5) / 7.5
                    # Distance from top-left light source
                    d = math.hypot(nx + 0.42, (ny + 0.45) * 0.88)

                    # Staggered 2x2 hammered copper facet dimples
                    cell_y = y // 2
                    stag = (cell_y + j_idx) % 2
                    in_x = (x + stag) % 2
                    in_y = y % 2
                    if in_x == 1 and in_y == 1:
                        d -= 0.10  # bright lower-right facet of concave hammer dimple
                    elif in_x == 0 and in_y == 0:
                        d += 0.09  # shaded upper-left edge of hammer dimple

                    if d < 0.34:
                        col = O[5]
                    elif d < 0.68:
                        col = O[4]
                    elif d < 1.02:
                        col = O[3]
                    elif d < 1.34:
                        col = O[2]
                    else:
                        # Subtle warm copper bounce reflection near right edge
                        col = O[2] if nx > 0.72 else O[1]
                    px(img, x, y, col)

        # Circular upturned base foot-ring on top of each inverted pitcher (3/4 view)
        bx0 = int(round(cx - 2.6))
        bx1 = int(round(cx + 2.6))
        for x in range(bx0, bx1 + 1):
            # Front/top upturned foot-ring bevel
            px(img, x, 4, O[5] if x <= cx else O[4])
            # Slightly recessed circular bottom plate at y=5, plus front ring lip at y=6
            if bx0 < x < bx1:
                px(img, x, 5, O[4] if x < cx else O[3])
                px(img, x, 6, O[5] if x <= cx + 0.5 else O[4])
        px(img, bx0, 5, O[5])
        px(img, bx1, 5, O[3])

    # 5. Front of the low oak rack (y=18..28, overlapping lower pitcher necks)
    hline(img, 3, 44, 18, W[0])
    # 3/4 top plane of front oak rail (y=19..20)
    px(img, 3, 19, W[0])
    hline(img, 4, 43, 19, W[5])
    px(img, 44, 19, W[0])

    px(img, 3, 20, W[0])
    hline(img, 4, 43, 20, W[6])
    # Subtle contact shading on top rail directly in front of each copper jug
    for cx, _, _ in jug_specs:
        hx = int(round(cx))
        hline(img, hx - 2, hx + 3, 19, W[4])
    px(img, 44, 20, W[0])

    # Vertical front face of oak plank (y=21..23)
    for y, c_plank in [(21, W[4]), (22, W[3]), (23, W[3])]:
        px(img, 3, y, W[0])
        hline(img, 4, 43, y, c_plank)
        px(img, 44, y, W[0])

    # Oak wood grain streaks & divider tenon joints
    hline(img, 7, 14, 21, W[5])
    hline(img, 20, 27, 21, W[5])
    hline(img, 33, 39, 21, W[5])
    hline(img, 12, 19, 22, W[2])
    hline(img, 26, 34, 23, W[2])
    for dx in (17, 30):
        px(img, dx, 21, W[2])
        px(img, dx, 22, W[1])

    hline(img, 3, 44, 24, W[0])

    # Front oak corner legs (left x=3..7, right x=40..44, y=24..28)
    for lx in (3, 40):
        rect(img, lx, 24, lx + 4, 28, W[0])
        for y in range(24, 28):
            px(img, lx + 1, y, W[4])
            px(img, lx + 2, y, W[3])
            px(img, lx + 3, y, W[2])

    # Wrought iron corner brackets on oak rack
    for ix in (4, 42):
        px(img, ix, 21, S[4])
        px(img, ix + 1, 21, S[2])
        px(img, ix, 22, S[1])

    # 6. Three thick copper loop handles sticking out along the front (overhanging front rail)
    for cx, _, _ in jug_specs:
        hx = int(round(cx))
        # Cast shadow from overhanging handle onto oak front rail
        vline(img, hx + 1, 19, 22, W[2])
        vline(img, hx + 2, 20, 22, W[2])

        # Darken enclosed loop aperture slightly so open handle gap reads unmistakably
        for ly in range(14, 18):
            px(img, hx, ly, O[1])
            px(img, hx + 1, ly, O[1])
        px(img, hx, 18, W[0])
        px(img, hx + 1, 18, W[0])
        px(img, hx, 19, W[2])

        # Upper handle flange riveted to front of copper belly
        px(img, hx, 11, O[0])
        px(img, hx + 1, 11, O[0])
        px(img, hx - 1, 12, O[0])
        px(img, hx, 12, O[5])
        px(img, hx + 1, 12, O[4])
        px(img, hx + 2, 12, O[0])

        # Top arch stepping forward-left (y=13)
        px(img, hx - 2, 13, O[0])
        px(img, hx - 1, 13, O[5])
        px(img, hx, 13, O[4])
        px(img, hx + 1, 13, O[2])
        px(img, hx + 2, 13, O[0])

        # Thick vertical outer loop bow jutting out in front (y=14..19)
        for ly in range(14, 20):
            px(img, hx - 3, ly, O[0])
            px(img, hx - 2, ly, O[5] if ly < 17 else O[4])
            px(img, hx - 1, ly, O[3] if ly < 18 else O[2])
            px(img, hx, ly, O[0])

        # Lower loop return curving back inward toward pitcher neck (y=20..22)
        px(img, hx - 3, 20, O[0])
        px(img, hx - 2, 20, O[4])
        px(img, hx - 1, 20, O[3])
        px(img, hx, 20, O[2])
        px(img, hx + 1, 20, O[0])

        px(img, hx - 2, 21, O[0])
        px(img, hx - 1, 21, O[3])
        px(img, hx, 21, O[2])
        px(img, hx + 1, 21, O[1])
        px(img, hx + 2, 21, O[0])

        hline(img, hx - 1, hx + 1, 22, O[0])

    return img


def draw_iron_bench_with_bucket_seat():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    S = PAL["steel"]
    P = PAL["pavement"]

    # 1. Opaque ground contact shadow
    fill_ellipse(img, 15.5, 27.2, 8.8, 2.0, P[1])
    fill_ellipse(img, 15.5, 26.8, 6.5, 1.3, P[0])
    # Shadow pads under outward-bent front feet
    rect(img, 1, 28, 7, 30, P[1])
    px(img, 1, 30, TRANSPARENT)
    px(img, 7, 30, TRANSPARENT)
    hline(img, 2, 6, 29, P[0])

    rect(img, 24, 28, 30, 30, P[1])
    px(img, 24, 30, TRANSPARENT)
    px(img, 30, 30, TRANSPARENT)
    hline(img, 25, 29, 29, P[0])

    # 2. Short shadowed rear legs & under-seat iron cross-brace
    rect(img, 8, 20, 10, 25, S[0])
    vline(img, 9, 21, 24, S[2])
    rect(img, 21, 20, 23, 25, S[0])
    vline(img, 22, 21, 24, S[1])
    hline(img, 10, 21, 22, S[0])
    hline(img, 10, 21, 23, S[1])
    hline(img, 10, 21, 24, S[0])

    # 3. Two outward-bent front legs with flared forged feet (y=20..29)
    # Left front leg: vertical drop at y=20..22 then outward bend left to x=1..5
    left_rows = [
        (21, 8, [S[0], S[2], S[2], S[0]]),
        (22, 7, [S[0], S[4], S[3], S[2], S[0]]),
        (23, 6, [S[0], S[5], S[4], S[2], S[0]]),
        (24, 5, [S[0], S[5], S[4], S[2], S[0]]),
        (25, 4, [S[0], S[5], S[4], S[2], S[0]]),
        (26, 3, [S[0], S[5], S[3], S[2], S[0]]),
        (27, 2, [S[0], S[5], S[3], S[1], S[0]]),
        (28, 1, [S[0], S[6], S[5], S[3], S[1], S[0]]),
        (29, 1, [S[0], S[0], S[0], S[0], S[0]]),
    ]
    for y, x_start, cols in left_rows:
        for i, c in enumerate(cols):
            px(img, x_start + i, y, c)

    # Right front leg: symmetric outward bend right to x=26..30, shaded for top-left light
    right_rows = [
        (21, 20, [S[0], S[1], S[1], S[0]]),
        (22, 20, [S[0], S[1], S[2], S[3], S[0]]),
        (23, 21, [S[0], S[1], S[3], S[4], S[0]]),
        (24, 22, [S[0], S[1], S[3], S[4], S[0]]),
        (25, 23, [S[0], S[1], S[3], S[4], S[0]]),
        (26, 24, [S[0], S[1], S[3], S[4], S[0]]),
        (27, 25, [S[0], S[1], S[2], S[4], S[0]]),
        (28, 25, [S[0], S[1], S[2], S[4], S[4], S[0]]),
        (29, 26, [S[0], S[0], S[0], S[0], S[0]]),
    ]
    for y, x_start, cols in right_rows:
        for i, c in enumerate(cols):
            px(img, x_start + i, y, c)

    # 4. Shallow oval iron basin seat with notched front lip (x=3..28, y=10..22)
    top_y = {}
    rim_y = {}
    bot_y = {}
    for x in range(3, 29):
        u = (x - 15.5) / 12.6
        eh = 4.9 * math.sqrt(max(0.0, 1.0 - u * u))
        yt = int(round(15.0 - eh))
        # Distinct central notch indented into the front lip (x=13..18)
        if 14 <= x <= 17:
            notch = 2.0
        elif x in (13, 18):
            notch = 1.0
        else:
            notch = 0.0

        yr = int(round(15.2 + eh - notch))
        if abs(u) > 0.90:
            sh = 1
        else:
            sh = 2
        yb = yr + sh
        top_y[x] = yt
        rim_y[x] = yr
        bot_y[x] = yb

    for x in range(3, 29):
        yt = top_y[x]
        yr = rim_y[x]
        yb = bot_y[x]

        for y in range(yt, yb + 1):
            # Left/right extreme tips & top/bottom outlines
            if x in (3, 28) or y == yt or y == yb:
                px(img, x, y, S[0])
            elif x in (4, 27) and (y <= yt + 1 or y >= yb - 1):
                px(img, x, y, S[0] if y in (yt, yb) else (S[5] if x == 4 else S[2]))
            elif y == yt + 1:
                # Back/top rolled iron rim
                if x <= 11:
                    px(img, x, y, S[6] if 7 <= x <= 10 else S[5])
                elif x <= 18:
                    px(img, x, y, S[5])
                elif x <= 24:
                    px(img, x, y, S[4])
                else:
                    px(img, x, y, S[3])
            elif y == yr:
                # Front rolled iron lip (including notched front lip highlight)
                if 14 <= x <= 17:
                    px(img, x, y, S[5])  # recessed notch rim edge
                elif x == 13:
                    px(img, x, y, S[3])  # left notch slope
                elif x == 18:
                    px(img, x, y, S[6])  # right notch corner facing top-left light
                elif x < 13:
                    px(img, x, y, S[6] if 7 <= x <= 10 else S[5])
                elif x <= 23:
                    px(img, x, y, S[4])
                else:
                    px(img, x, y, S[3])
            elif y > yr:
                # Shallow basin exterior front skirt below rolled lip
                if x == 13:
                    px(img, x, y, S[1])  # shaded left wall of notch
                elif 14 <= x <= 17:
                    px(img, x, y, S[2])  # recessed notch skirt
                elif x == 18:
                    px(img, x, y, S[4])  # lit right wall of notch
                elif x < 13:
                    px(img, x, y, S[4] if 6 <= x <= 9 else S[3])
                elif x <= 22:
                    px(img, x, y, S[2])
                else:
                    px(img, x, y, S[1])
            else:
                # Concave shallow oval basin interior (shadow under top-left rim, light on bottom-right slope)
                if x in (4, 5):
                    px(img, x, y, S[5] if x == 4 else S[1])
                elif x in (26, 27):
                    px(img, x, y, S[3] if x == 27 else S[4])
                elif y == yt + 2:
                    if x <= 15:
                        px(img, x, y, S[1])
                    elif x <= 21:
                        px(img, x, y, S[2])
                    else:
                        px(img, x, y, S[3])
                else:
                    # Concave basin pan floor & upward-facing right/front-right slope
                    if x <= 9:
                        px(img, x, y, S[2])
                    elif x <= 15:
                        px(img, x, y, S[3] if y >= 15 else S[2])
                    elif x <= 20:
                        px(img, x, y, S[4] if y >= 16 else S[3])
                    else:
                        px(img, x, y, S[5] if (y >= 15 and x <= 24) else S[4])

    # Stamped drainage/rivet dimples in center of iron work pan
    for dx, dy in [(11, 15), (15, 15), (20, 15)]:
        px(img, dx, dy, S[1])
        px(img, dx + 1, dy, S[4])

    # 5. Broad forged-iron strap back (x=6..25, y=2..11)
    # Broad central spine strap bolted onto rear of basin (x=11..20, y=8..11)
    rect(img, 11, 8, 20, 11, S[0])
    for y in range(8, 11):
        hline(img, 12, 15, y, S[3])
        hline(img, 16, 19, y, S[4])
    # Riveted base seam at y=11
    hline(img, 12, 19, 11, S[1])
    px(img, 13, 9, S[5])
    px(img, 13, 10, S[1])
    px(img, 18, 9, S[5])
    px(img, 18, 10, S[1])

    # Broad wrap-around horizontal strap backrest (x=6..25, y=2..9)
    # Center span (x=9..22, y=2..8)
    hline(img, 9, 22, 2, S[0])
    # Visible 3/4 top thickness of broad iron strap
    hline(img, 9, 15, 3, S[6])
    hline(img, 16, 22, 3, S[5])
    # Concave front face of broad strap (y=4..7)
    for y in range(4, 8):
        for x in range(9, 23):
            if x <= 11:
                col = S[2]
            elif x <= 15:
                col = S[3]
            elif x <= 19:
                col = S[4]
            else:
                col = S[5] if y <= 6 else S[4]
            px(img, x, y, col)
    # Bottom outline under left & right wings of center span (leavingspine open)
    hline(img, 9, 11, 8, S[0])
    hline(img, 20, 22, 8, S[0])

    # Forward-curved left wing of broad strap (x=6..8, y=3..9)
    px(img, 8, 3, S[0])
    px(img, 7, 3, S[0])
    px(img, 8, 4, S[6])
    px(img, 7, 4, S[5])
    px(img, 6, 4, S[0])
    for y in range(5, 8):
        px(img, 6, y, S[0])
        px(img, 7, y, S[5])  # lit outer-left thickness bevel
        px(img, 8, y, S[2])  # shaded inner curve
    px(img, 6, 8, S[0])
    px(img, 7, 8, S[4])
    px(img, 8, 8, S[2])
    hline(img, 7, 8, 9, S[0])

    # Forward-curved right wing of broad strap (x=23..25, y=3..9)
    px(img, 23, 3, S[0])
    px(img, 24, 3, S[0])
    px(img, 23, 4, S[4])
    px(img, 24, 4, S[3])
    px(img, 25, 4, S[0])
    for y in range(5, 8):
        px(img, 23, y, S[4])  # inner curve catching top-left light
        px(img, 24, y, S[2])  # shaded right outer edge
        px(img, 25, y, S[0])
    px(img, 23, 8, S[3])
    px(img, 24, 8, S[1])
    px(img, 25, 8, S[0])
    hline(img, 23, 24, 9, S[0])

    # Forged rivets on broad strap back
    for rx, ry in [(8, 6), (13, 5), (18, 5), (23, 6)]:
        px(img, rx, ry, S[6])
        px(img, rx, ry + 1, S[1])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-giant-brass-funnel-horn", (48, 32), draw_giant_brass_funnel_horn()),
        ("fa-copper-jug-rack", (48, 32), draw_copper_jug_rack()),
        ("fa-iron-bench-with-bucket-seat", (32, 32), draw_iron_bench_with_bucket_seat()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()