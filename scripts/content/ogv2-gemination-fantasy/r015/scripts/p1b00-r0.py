import sys
import os
import math
import random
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


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
VALID_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / max(0.01, rx)
            dy = (y - cy) / max(0.01, ry)
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, col)


def validate_image(img, name):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: Invalid RGB {(r, g, b)} at ({x}, {y})")


def draw_wicker_carboy():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    g = PAL["green"]
    w = PAL["yellow"]
    fw = PAL["floorwood"]
    c = PAL["cedar"]
    sh = PAL["ink"]

    # Soft opaque contact shadow under the base
    fill_ellipse(img, 16.0, 27.5, 11.5, 3.2, sh[0])
    fill_ellipse(img, 16.0, 27.0, 9.8, 2.5, sh[1])

    # Squat carboy silhouette widths (rows 9 to 28)
    # Top shoulder plane occupies y=9..17 (clearly visible 3/4 top-down shoulder dome)
    # Lower belly wrapped in honey-colored wicker occupies y=17..28
    half_widths = {
        9: 5.5,
        10: 7.5,
        11: 9.2,
        12: 10.4,
        13: 11.2,
        14: 11.6,
        15: 11.8,
        16: 12.0,
        17: 12.0,
        18: 12.0,
        19: 11.8,
        20: 11.5,
        21: 11.2,
        22: 10.8,
        23: 10.2,
        24: 9.5,
        25: 8.6,
        26: 7.5,
        27: 6.0,
        28: 4.0,
    }

    # 1) Draw green glass upper dome & shoulder (y=9..18)
    for y in range(9, 19):
        hw = half_widths[y]
        x0 = int(round(15.5 - hw))
        x1 = int(round(15.5 + hw))
        for x in range(x0, x1 + 1):
            is_edge = (x == x0 or x == x1 or y == 9)
            if is_edge:
                put(img, x, y, g[0])
            else:
                nx = (x - 15.5) / hw
                ny = (y - 13.5) / 5.5
                # Top-left lighting across curved 3/4 dome
                light = -0.65 * nx - 0.55 * ny
                if light > 0.42:
                    col = g[4]
                elif light > 0.12:
                    col = g[3]
                elif light > -0.25:
                    col = g[2]
                else:
                    col = g[1]
                put(img, x, y, col)

    # Glass specular highlight on top-left shoulder & internal rim bounce
    for px, py in [(8, 12), (9, 11), (9, 12), (10, 11), (7, 13), (8, 13), (7, 14)]:
        put(img, px, py, g[5])
    for px, py in [(10, 12), (8, 14), (9, 13), (11, 11)]:
        put(img, px, py, g[4])
    # Subtle rim reflection on lower right of exposed glass
    for px, py in [(22, 15), (23, 14), (21, 16)]:
        put(img, px, py, g[2])

    # 2) Wicker jacket halfway up belly with elliptical 3/4 curve
    # Front wicker lip dips down to y=18 in front center, rises to y=15 at sides
    for x in range(3, 29):
        dx = (x - 15.5) / 12.0
        if abs(dx) <= 1.0:
            rim_y = int(round(18.0 - 2.6 * (dx * dx)))
            for y in range(rim_y, 29):
                if y not in half_widths:
                    continue
                hw = half_widths[y]
                x0 = int(round(15.5 - hw))
                x1 = int(round(15.5 + hw))
                if x < x0 or x > x1:
                    continue

                # Check outer boundary of wicker
                next_hw = half_widths.get(y + 1, 0)
                nx0 = int(round(15.5 - next_hw)) if next_hw > 0 else 99
                nx1 = int(round(15.5 + next_hw)) if next_hw > 0 else -99
                is_bottom_edge = (y == 28) or (x < nx0 or x > nx1)
                is_side_edge = (x == x0 or x == x1)

                if is_side_edge or is_bottom_edge:
                    put(img, x, y, w[0])  # darkest shade of honey-yellow ramp
                elif y == rim_y:
                    # Top braided collar rim of wicker basket
                    if x % 2 == 0:
                        put(img, x, y, w[4] if dx < 0.2 else w[3])
                    else:
                        put(img, x, y, fw[2] if dx > 0.3 else w[2])
                elif y == rim_y + 1:
                    put(img, x, y, w[1] if (x % 2 == 0) else w[3])
                else:
                    # Woven basketwork pattern shaded from top-left to bottom-right
                    nx = (x - 15.5) / max(1.0, hw)
                    ny = (y - 21.0) / 7.0
                    weave_rib = ((x + (y % 2) * 2) % 4 < 2)
                    cross_knot = ((x + y) % 2 == 0)

                    shade = -0.65 * nx - 0.35 * ny
                    if weave_rib:
                        shade += 0.22
                    if cross_knot:
                        shade += 0.12
                    else:
                        shade -= 0.12

                    if shade > 0.52:
                        col = w[5]
                    elif shade > 0.22:
                        col = w[4]
                    elif shade > -0.08:
                        col = w[3]
                    elif shade > -0.38:
                        col = w[2]
                    else:
                        col = w[1]
                    put(img, x, y, col)

    # Wicker side loop handles (small woven ears on left and right at y=17..20)
    for px, py, col in [
        (2, 17, w[0]), (2, 18, w[0]), (2, 19, w[0]), (3, 16, w[0]), (3, 20, w[0]),
        (3, 17, w[4]), (3, 18, w[5]), (3, 19, w[3]),
        (29, 17, w[0]), (29, 18, w[0]), (29, 19, w[0]), (28, 16, w[0]), (28, 20, w[0]),
        (28, 17, w[2]), (28, 18, w[1]), (28, 19, w[1]),
    ]:
        put(img, px, py, col)

    # 3) Short glass neck collar (y=7..10, x=11..20)
    for y in range(7, 11):
        for x in range(10, 22):
            dx = (x - 15.5) / 5.8
            dy = (y - 8.8) / 2.2
            if dx * dx + dy * dy <= 1.05:
                if abs(dx) > 0.82 or dy > 0.72:
                    put(img, x, y, g[0])
                else:
                    if dx < -0.25:
                        put(img, x, y, g[4])
                    elif dx < 0.25:
                        put(img, x, y, g[3])
                    else:
                        put(img, x, y, g[1])

    # Flared glass lip ring around cork base (y=6..9)
    for y in range(6, 10):
        for x in range(10, 22):
            dx = (x - 15.5) / 5.6
            dy = (y - 7.5) / 1.9
            d2 = dx * dx + dy * dy
            if 0.65 <= d2 <= 1.08:
                if d2 > 0.90 and y >= 8:
                    put(img, x, y, g[0])
                elif dx < -0.2:
                    put(img, x, y, g[5])
                elif dx < 0.3:
                    put(img, x, y, g[3])
                else:
                    put(img, x, y, g[1])

    # 4) Broad cork stopper in 3/4 view (top flat plane y=3..5, front tapered sides y=5..8)
    # Cork side body
    for y in range(4, 9):
        hw = 4.6 - (y - 4) * 0.15
        x0 = int(round(15.5 - hw))
        x1 = int(round(15.5 + hw))
        for x in range(x0, x1 + 1):
            if y == 8 and (x == x0 or x == x1):
                continue
            if x == x0 or x == x1 or y == 8:
                put(img, x, y, c[0])
            else:
                nx = (x - 15.5) / hw
                if nx < -0.35:
                    col = c[4]
                elif nx < 0.2:
                    col = c[3]
                else:
                    col = c[2]
                # Cork pores
                if (x * 3 + y * 5) % 7 == 0:
                    col = c[1]
                put(img, x, y, col)

    # Cork broad top ellipse (y=2..6, x=11..20)
    for y in range(2, 7):
        for x in range(11, 21):
            dx = (x - 15.5) / 4.8
            dy = (y - 4.0) / 1.85
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.74:
                    put(img, x, y, c[0] if y <= 4 else c[1])
                else:
                    if dx + dy < -0.25:
                        col = c[6]
                    elif dx + dy < 0.35:
                        col = c[5]
                    else:
                        col = c[4]
                    if (x + y * 2) % 5 == 0 and col != c[6]:
                        col = c[3]
                    put(img, x, y, col)

    return img


def draw_filter_cone():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    wh = PAL["white"]
    cw = PAL["coolwhite"]
    wd = PAL["wood"]
    bl = PAL["blue"]
    gl = PAL["glass"]
    sh = PAL["ink"]

    # 1) Ground contact shadows for tripod legs and central cobalt pot
    fill_ellipse(img, 15.5, 42.5, 9.5, 3.2, sh[0])
    fill_ellipse(img, 15.5, 42.0, 7.5, 2.4, sh[1])
    fill_ellipse(img, 5.0, 44.5, 3.0, 1.5, sh[0])
    fill_ellipse(img, 26.0, 44.5, 3.0, 1.5, sh[0])

    # 2) Back tripod leg (behind pot, x=14..17, y=19..33)
    for y in range(19, 34):
        for x in range(14, 18):
            if x == 14 or x == 17:
                put(img, x, y, wd[0])
            elif x == 15:
                put(img, x, y, wd[2])
            else:
                put(img, x, y, wd[1])

    # Back wooden ring brace of oak tripod (y=11..16)
    for y in range(10, 18):
        for x in range(3, 29):
            dx = (x - 15.5) / 12.2
            dy = (y - 14.0) / 3.8
            d2 = dx * dx + dy * dy
            if 0.68 <= d2 <= 1.05 and y <= 15:
                if d2 > 0.90 or d2 < 0.74:
                    put(img, x, y, wd[0])
                else:
                    put(img, x, y, wd[4] if dx < 0 else wd[2])

    # 3) Cobalt collecting pot sitting between the front legs (y=28..43, centered x=15.5)
    pot_hw = {
        29: 5.5,
        30: 6.2,
        31: 6.0,
        32: 6.5,
        33: 7.2,
        34: 7.6,
        35: 7.8,
        36: 7.8,
        37: 7.6,
        38: 7.2,
        39: 6.6,
        40: 5.8,
        41: 4.6,
        42: 3.0,
    }
    for y, hw in pot_hw.items():
        x0 = int(round(15.5 - hw))
        x1 = int(round(15.5 + hw))
        for x in range(x0, x1 + 1):
            next_hw = pot_hw.get(y + 1, 0)
            nx0 = int(round(15.5 - next_hw)) if next_hw > 0 else 99
            nx1 = int(round(15.5 + next_hw)) if next_hw > 0 else -99
            is_edge = (x == x0 or x == x1 or y == 42 or x < nx0 or x > nx1)
            if is_edge:
                put(img, x, y, bl[0])
            else:
                nx = (x - 15.5) / hw
                ny = (y - 35.5) / 6.5
                light = -0.7 * nx - 0.35 * ny
                if light > 0.48:
                    col = bl[4]
                elif light > 0.15:
                    col = bl[3]
                elif light > -0.22:
                    col = bl[2]
                else:
                    col = bl[1]
                put(img, x, y, col)

    # Glazed cobalt specular shine on pot belly
    for px, py in [(10, 34), (10, 35), (11, 33), (11, 34), (10, 36)]:
        put(img, px, py, bl[5])
    for px, py in [(12, 33), (11, 35), (11, 36), (12, 37)]:
        put(img, px, py, bl[4])

    # Cobalt pot 3/4 mouth & dark interior liquid (y=27..32)
    for y in range(27, 33):
        for x in range(9, 23):
            dx = (x - 15.5) / 6.2
            dy = (y - 29.5) / 2.2
            d2 = dx * dx + dy * dy
            if d2 <= 1.05:
                if d2 > 0.72:
                    # Thick glazed cobalt rim
                    if d2 > 0.92:
                        put(img, x, y, bl[0])
                    elif dy < 0 and dx < 0.2:
                        put(img, x, y, bl[5])
                    elif dx < 0.3:
                        put(img, x, y, bl[4])
                    else:
                        put(img, x, y, bl[2])
                else:
                    # Interior of pot with filtered blue/clear liquid gleam
                    if dy > 0.0:
                        put(img, x, y, gl[4] if dx < 0 else gl[2])
                    else:
                        put(img, x, y, bl[0] if dx < 0 else bl[1])

    # 4) Broad white porcelain funnel cone (mouth at y=3..12, cone body y=9..23, narrow tip y=23..28)
    # Cone exterior body (tapers from hw=10.5 at y=9 down to hw=1.5 at y=24)
    for y in range(9, 25):
        t = (y - 9) / 15.0
        hw = 10.5 * (1.0 - t) + 1.6 * t
        x0 = int(round(15.5 - hw))
        x1 = int(round(15.5 + hw))
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                put(img, x, y, wh[0])
            else:
                nx = (x - 15.5) / max(1.0, hw)
                if nx < -0.45:
                    col = wh[6]
                elif nx < -0.05:
                    col = wh[5]
                elif nx < 0.35:
                    col = wh[4]
                elif nx < 0.70:
                    col = wh[2]
                else:
                    col = wh[1]
                put(img, x, y, col)

    # Narrow porcelain spout tip directly above cobalt pot (y=24..28, x=14..17)
    for y in range(24, 29):
        put(img, 14, y, wh[0])
        put(img, 15, y, wh[6] if y < 28 else wh[0])
        put(img, 16, y, wh[3] if y < 28 else wh[0])
        put(img, 17, y, wh[0])
    # Single glistening filtrate droplet falling into pot at y=29..30
    put(img, 15, 29, gl[6])
    put(img, 16, 29, gl[4])
    put(img, 15, 30, gl[5])

    # Broad open mouth of porcelain funnel in 3/4 view (y=3..12, rx=11.2, ry=4.4)
    # Top plane clearly occupies ~30% of funnel+stand top composition
    for y in range(3, 13):
        for x in range(3, 29):
            dx = (x - 15.5) / 11.2
            dy = (y - 7.5) / 4.3
            d2 = dx * dx + dy * dy
            if d2 <= 1.04:
                if d2 > 0.86:
                    # Outer outline of rim
                    put(img, x, y, wh[0])
                elif d2 > 0.64:
                    # Rolled white porcelain lip
                    if dx + dy < -0.2:
                        put(img, x, y, wh[6])
                    elif dx < 0.35:
                        put(img, x, y, wh[5])
                    else:
                        put(img, x, y, wh[3])
                else:
                    # Deep concave interior of funnel mouth (light hits inner right wall, inner left wall shaded)
                    # In top-left lighting, inside a hollow cone: left inner wall faces away from light, right inner wall catches light!
                    inner_r = math.sqrt(d2) / 0.64
                    if dx < -0.30:
                        col = cw[1]
                    elif dx < 0.05:
                        col = cw[2]
                    elif dx < 0.38:
                        col = wh[4]
                    else:
                        col = wh[6] if inner_r > 0.45 else wh[5]
                    # Center drain hole shadow at bottom of funnel bowl
                    if dx * dx + (dy - 0.25) * (dy - 0.25) < 0.08:
                        col = cw[0]
                    # Subtle fluted filter paper ridges inside cone
                    elif (x + y) % 4 == 0 and col == wh[4]:
                        col = cw[3]
                    put(img, x, y, col)

    # 5) Oak tripod front ring collar (hugging funnel around y=14..18) and front two angled oak legs
    # Front half of oak holder ring (y=14..19)
    for y in range(13, 20):
        for x in range(3, 29):
            dx = (x - 15.5) / 11.8
            dy = (y - 14.5) / 3.8
            d2 = dx * dx + dy * dy
            if y >= 14 and 0.62 <= d2 <= 1.06:
                # Top & bottom edges of wooden ring
                if d2 > 0.90 or d2 < 0.70:
                    put(img, x, y, wd[0])
                else:
                    if dx < -0.35:
                        col = wd[6]
                    elif dx < 0.15:
                        col = wd[5]
                    elif dx < 0.55:
                        col = wd[4]
                    else:
                        col = wd[2]
                    put(img, x, y, col)
            # Give the front wooden ring 2px vertical thickness
            dy_low = (y - 16.0) / 3.8
            d2_low = dx * dx + dy_low * dy_low
            if y >= 15 and 0.66 <= d2_low <= 1.05 and not (0.62 <= d2 <= 1.06):
                if d2_low > 0.88:
                    put(img, x, y, wd[0])
                else:
                    put(img, x, y, wd[4] if dx < -0.2 else (wd[3] if dx < 0.3 else wd[1]))

    # Front-left oak leg: descends from (x=6.5, y=16) to (x=4.5, y=44)
    for y in range(16, 45):
        t = (y - 16) / 28.0
        cx = 7.0 * (1.0 - t) + 4.5 * t
        x0 = int(round(cx - 1.8))
        x1 = int(round(cx + 1.8))
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 44 or y == 16:
                put(img, x, y, wd[0])
            else:
                if x == x0 + 1:
                    put(img, x, y, wd[6] if y < 32 else wd[5])
                else:
                    put(img, x, y, wd[4] if (y % 5 != 0) else wd[3])

    # Front-right oak leg: descends from (x=24.0, y=16) to (x=26.5, y=44)
    for y in range(16, 45):
        t = (y - 16) / 28.0
        cx = 24.0 * (1.0 - t) + 26.5 * t
        x0 = int(round(cx - 1.8))
        x1 = int(round(cx + 1.8))
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 44 or y == 16:
                put(img, x, y, wd[0])
            else:
                if x == x0 + 1:
                    put(img, x, y, wd[4] if y < 30 else wd[3])
                else:
                    put(img, x, y, wd[2] if (y % 6 != 0) else wd[1])

    # Small oak mortise join blocks where front legs meet ring (y=15..18)
    for bx in (6, 7, 8):
        put(img, bx, 16, wd[6])
        put(img, bx, 17, wd[5])
    for bx in (23, 24, 25):
        put(img, bx, 16, wd[4])
        put(img, bx, 17, wd[2])

    return img


def draw_violet_geode():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    kr = PAL["kuro"]       # charcoal outer boulder
    asph = PAL["asphalt"]  # charcoal secondary facets
    wh = PAL["white"]      # thick white mineral quartz/agate rim
    ink = PAL["ink"]       # deep violet crystal shadows/outlines
    nv = PAL["navy"]       # rich violet-indigo crystals
    pk = PAL["pink"]       # bright amethyst/violet crystal facets & highlights
    st = PAL["stone"]      # warm purple-grey transition

    # 1) Ground contact shadow beneath boulder's flat resting back
    fill_ellipse(img, 16.0, 27.2, 12.8, 3.6, ink[0])
    fill_ellipse(img, 16.0, 26.5, 11.2, 2.8, kr[0])

    # 2) Outer split charcoal boulder body resting on its flat back (y=4..28, x=2..29)
    # Asymmetric rugged craggy rock silhouette
    def boulder_inside(x, y):
        dx = (x - 15.5) / 13.5
        dy = (y - 16.2) / 11.8
        # Irregular rock crags
        angle = math.atan2(dy, dx)
        wobble = (
            0.06 * math.sin(3 * angle + 0.5)
            + 0.05 * math.cos(5 * angle - 0.8)
            + 0.03 * math.sin(7 * angle)
        )
        # Flatter bottom resting back, slightly domed lower front wall
        if dy > 0.55:
            dy *= 1.12
        return (dx * dx + dy * dy) <= (1.0 + wobble)

    boulder_mask = set()
    for y in range(3, 30):
        for x in range(1, 31):
            if boulder_inside(x, y):
                boulder_mask.add((x, y))

    for (x, y) in boulder_mask:
        is_outline = any(
            (x + ox, y + oy) not in boulder_mask
            for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]
        )
        if is_outline:
            put(img, x, y, kr[0])
        else:
            # Rugged charcoal front/side boulder facets (visible thick lower wall y=18..28 & side shoulders)
            nx = (x - 15.5) / 13.0
            ny = (y - 16.0) / 12.0
            # Craggy rock planes
            facet = ((x // 3 + y // 2) % 3) * 0.12
            light = -0.6 * nx - 0.5 * ny + facet
            if light > 0.35:
                col = kr[4]
            elif light > 0.05:
                col = kr[3]
            elif light > -0.22:
                col = asph[2]
            elif light > -0.48:
                col = kr[2]
            else:
                col = kr[1]
            put(img, x, y, col)

    # Add distinct rock fracture crevices & highlights on the lower front charcoal belly (y=20..27)
    for px, py, col in [
        (6, 21, kr[4]), (7, 22, kr[4]), (8, 22, kr[3]), (5, 19, kr[5]), (6, 20, kr[5]),
        (11, 24, kr[0]), (12, 25, kr[0]), (13, 25, kr[1]),
        (19, 25, kr[1]), (20, 24, kr[0]), (21, 24, kr[0]),
        (24, 21, kr[1]), (25, 20, kr[1]), (26, 19, kr[0]),
    ]:
        if (px, py) in boulder_mask:
            put(img, px, py, col)

    # 3) Slanted 3/4 split top plane: Thick white mineral rim around the crystal hollow
    # Tilted towards viewer: spans y=5..22 (17px tall out of 24px boulder height -> strong 3/4 top-down face,
    # leaving y=22..28 as the chunky charcoal front rock base).
    def rim_dist(x, y):
        dx = (x - 15.5) / 11.4
        dy = (y - 13.5) / 8.2
        angle = math.atan2(dy, dx)
        wobble = 0.05 * math.sin(4 * angle + 1.1) + 0.04 * math.cos(6 * angle)
        return math.sqrt(dx * dx + dy * dy) - wobble

    for y in range(4, 24):
        for x in range(3, 29):
            if (x, y) not in boulder_mask:
                continue
            rd = rim_dist(x, y)
            if rd <= 1.0:
                if rd > 0.90:
                    # Sharp dark stone seam between charcoal bark and white mineral rind
                    put(img, x, y, st[1] if (x + y < 30) else kr[0])
                elif rd > 0.56:
                    # Thick white mineral agate/quartz rim (2.5 to 3.5 px thick all around!)
                    nx = (x - 15.5) / 11.0
                    ny = (y - 13.5) / 8.0
                    # Concentric agate banding: outer band pure bright white, inner band pearly cool grey-white
                    band = (rd - 0.56) / 0.34
                    light = -0.55 * nx - 0.45 * ny
                    if band > 0.55:
                        if light > 0.15:
                            col = wh[6]
                        elif light > -0.25:
                            col = wh[5]
                        else:
                            col = wh[4]
                    else:
                        if light > 0.20:
                            col = wh[5]
                        elif light > -0.20:
                            col = wh[3]
                        else:
                            col = wh[2]
                    put(img, x, y, col)
                else:
                    # Deep hollow cavity base before drawing inward-pointing violet crystal teeth
                    nx = (x - 15.5) / 7.0
                    ny = (y - 13.5) / 5.0
                    # Upper-left inner recess is deepest in shadow; lower-right catches top-left light
                    if nx + ny < -0.25:
                        put(img, x, y, ink[0])
                    elif nx + ny < 0.25:
                        put(img, x, y, ink[1])
                    else:
                        put(img, x, y, ink[2])

    # 4) Inward-pointing violet crystals lining the geode hollow!
    # Draw crisp triangular/prismatic amethyst crystal spikes projecting inward from all around the inner rim
    # toward the deep dark center at (15.5, 13.8).
    crystals = [
        # (base1_x, base1_y, base2_x, base2_y, tip_x, tip_y, lit_level)
        # Top & top-left rim crystals pointing down-right
        (10, 9, 13, 8, 13, 12, 1),
        (13, 8, 16, 8, 15, 12, 2),
        (16, 8, 19, 9, 17, 12, 2),
        (19, 9, 22, 11, 18, 13, 3),
        # Left wall crystals pointing right / down-right
        (8, 11, 10, 9, 12, 13, 1),
        (7, 14, 8, 11, 12, 14, 1),
        (8, 16, 7, 14, 12, 15, 2),
        # Right wall crystals pointing left / down-left (catching bright top-left light!)
        (22, 11, 23, 14, 19, 14, 3),
        (23, 14, 22, 17, 18, 15, 3),
        # Bottom rim crystals pointing up-left / up into the hollow (strongly illuminated!)
        (9, 17, 12, 18, 13, 15, 2),
        (12, 18, 15, 18, 14, 14, 3),
        (15, 18, 18, 18, 16, 14, 3),
        (18, 18, 21, 17, 18, 14, 3),
    ]

    def pt_in_tri(px, py, ax, ay, bx, by, cx, cy):
        d1 = (px - bx) * (ay - by) - (ax - bx) * (py - by)
        d2 = (px - cx) * (by - cy) - (bx - cx) * (py - cy)
        d3 = (px - ax) * (cy - ay) - (cx - ax) * (py - ay)
        has_neg = (d1 < 0) or (d2 < 0) or (d3 < 0)
        has_pos = (d1 > 0) or (d2 > 0) or (d3 > 0)
        return not (has_neg and has_pos)

    for (ax, ay, bx, by, tx, ty, lit) in crystals:
        min_x = max(5, min(ax, bx, tx))
        max_x = min(26, max(ax, bx, tx))
        min_y = max(6, min(ay, by, ty))
        max_y = min(21, max(ay, by, ty))
        mx = (ax + bx) * 0.5
        my = (ay + by) * 0.5
        for py in range(min_y, max_y + 1):
            for px in range(min_x, max_x + 1):
                if pt_in_tri(px + 0.1, py + 0.1, ax, ay, bx, by, tx, ty):
                    # Split crystal prism along its central ridge (mx,my)->(tx,ty) into left & right facets
                    side = (tx - mx) * (py - my) - (ty - my) * (px - mx)
                    if lit == 1:
                        col = nv[2] if side >= 0 else ink[2]
                    elif lit == 2:
                        col = pk[2] if side >= 0 else nv[2]
                    else:
                        col = pk[3] if side >= 0 else pk[1]
                    put(img, px, py, col)
        # Crisp crystal tip glint & dark cleavage outline between crystals
        if lit >= 2:
            put(img, tx, ty, pk[4] if lit == 3 else pk[3])
        else:
            put(img, tx, ty, nv[3])

    # Deep central geode void pocket (y=12..15, x=14..17) with rich dark violet depth & sparkle
    for px, py, col in [
        (14, 13, ink[0]), (15, 13, ink[0]), (16, 13, ink[1]),
        (15, 14, ink[0]), (13, 13, ink[1]),
        # Sharp white-pink crystal specular sparkles on key amethyst tips
        (19, 13, pk[5]), (17, 15, pk[5]), (14, 15, pk[4]), (20, 15, pk[4]), (12, 12, nv[4]),
        # Crisp white quartz rim inner sparkles on top-left lip
        (8, 9, wh[6]), (9, 8, wh[6]), (10, 7, wh[6]), (11, 7, wh[6]), (7, 10, wh[6]),
    ]:
        put(img, px, py, col)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-wicker-carboy": (draw_wicker_carboy(), (32, 32)),
        "fa-filter-cone": (draw_filter_cone(), (32, 48)),
        "fa-violet-geode": (draw_violet_geode(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: Expected size {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()