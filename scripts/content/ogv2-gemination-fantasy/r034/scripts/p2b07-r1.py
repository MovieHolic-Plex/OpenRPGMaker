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


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / max(0.5, rx)
            dy = (y - cy) / max(0.5, ry)
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, col)


def validate_image(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected size (32, 32), got {img.size}")
    for y in range(32):
        for x in range(32):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_bottle_bottom_chair():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    W = PAL["wood"]
    C = PAL["cedar"]
    G = PAL["green"]
    T = PAL["teal"]
    Y = PAL["yellow"]
    SH = PAL["asphalt"]

    # 1. Soft opaque contact shadow on floor
    fill_ellipse(img, 15.5, 29.0, 12.0, 2.2, SH[1])
    fill_ellipse(img, 15.5, 29.0, 9.5, 1.4, SH[0])
    hline(img, 6, 9, 27, SH[0])
    hline(img, 22, 25, 27, SH[0])

    # 2. Rear legs behind seat for 3/4 depth
    for y in range(21, 28):
        put(img, 7, y, W[0])
        put(img, 8, y, W[2])
        put(img, 9, y, W[0])
    hline(img, 7, 9, 27, W[0])
    for y in range(21, 28):
        put(img, 22, y, W[0])
        put(img, 23, y, W[1])
        put(img, 24, y, W[0])
    hline(img, 22, 24, 27, W[0])

    # 3. Scalloped teak backrest frame around three bottle bottoms
    bottles = [(9.0, 8.0, 3.8), (15.5, 6.8, 4.2), (22.0, 8.0, 3.8)]
    rect(img, 4, 7, 27, 13, W[2])

    for y in range(1, 14):
        for x in range(3, 29):
            in_scallop = False
            for bx, by, br in bottles:
                if math.hypot(x - bx, y - by) <= br + 1.4:
                    in_scallop = True
                    break
            in_lower_frame = (5 <= x <= 26 and 9 <= y <= 14)
            if in_scallop or in_lower_frame:
                put(img, x, y, W[3])

    frame_mask = set()
    for y in range(1, 15):
        for x in range(2, 30):
            if img.getpixel((x, y))[3] == 255:
                frame_mask.add((x, y))

    for (x, y) in frame_mask:
        edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in frame_mask and ny < 15:
                edge = True
                break
        if edge:
            put(img, x, y, W[0])
        else:
            if y <= 4 or x <= 6:
                put(img, x, y, C[4])
            elif x >= 24 or y >= 12:
                put(img, x, y, W[2])
            else:
                put(img, x, y, W[4])

    hline(img, 6, 25, 13, W[2])
    hline(img, 6, 25, 14, W[1])

    # 4. Three thick green bottle bottoms set into the scalloped back
    for bx, by, br in bottles:
        for y in range(int(by - br - 1), int(by + br + 2)):
            for x in range(int(bx - br - 1), int(bx + br + 2)):
                d = math.hypot(x - bx, y - by)
                if d <= br:
                    if d >= br - 0.95:
                        put(img, x, y, G[0])
                    elif d >= br - 1.9:
                        if (x - bx) + (y - by) < -0.5:
                            put(img, x, y, G[4])
                        elif (x - bx) + (y - by) > 1.2:
                            put(img, x, y, G[1])
                        else:
                            put(img, x, y, G[3])
                    elif d >= 1.2:
                        if (x - bx) < 0 and (y - by) < 0:
                            put(img, x, y, G[3])
                        else:
                            put(img, x, y, T[2])
                    else:
                        put(img, x, y, G[1])
        gx, gy = int(round(bx - 1.5)), int(round(by - 1.5))
        put(img, gx, gy, G[5])
        put(img, gx + 1, gy, G[4])
        put(img, int(round(bx)), int(round(by)), G[0])
        put(img, int(round(bx + 1)), int(round(by + 1)), G[4])

    vline(img, 4, 8, 14, W[0])
    vline(img, 5, 8, 14, W[4])
    vline(img, 26, 8, 14, W[2])
    vline(img, 27, 8, 14, W[0])

    # 5. Square teak seat in 3/4 top-down perspective
    for y in range(13, 20):
        t = (y - 13) / 6.0
        xl = int(round(6 - 2 * t))
        xr = int(round(25 + 2 * t))
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 13:
                put(img, x, y, W[0])
            elif y == 14:
                put(img, x, y, C[4] if x < 20 else W[5])
            elif y == 19:
                put(img, x, y, C[5] if x < 18 else C[4])
            else:
                base = W[5] if (x + y * 2) % 7 != 0 else W[4]
                if x < xl + 3:
                    base = C[4]
                elif x > xr - 3:
                    base = W[4]
                put(img, x, y, base)
        if y in (15, 17):
            for x in range(xl + 2, xr - 1):
                put(img, x, y, W[3] if x % 5 != 0 else W[4])

    # Front apron of teak seat
    rect(img, 4, 20, 27, 22, W[3])
    vline(img, 4, 20, 22, W[0])
    vline(img, 27, 20, 22, W[0])
    hline(img, 5, 26, 20, W[4])
    hline(img, 5, 15, 20, W[5])
    hline(img, 5, 26, 21, W[2])
    hline(img, 4, 27, 22, W[0])
    put(img, 6, 21, C[4])
    put(img, 25, 21, W[3])

    # 6. Splayed front legs
    for y in range(22, 31):
        shift = (y - 22) // 3
        lx = 5 - shift
        put(img, lx - 1, y, W[0])
        put(img, lx, y, C[4] if y < 27 else W[5])
        put(img, lx + 1, y, W[3])
        put(img, lx + 2, y, W[0])
    hline(img, 2, 5, 30, W[0])

    for y in range(22, 31):
        shift = (y - 22) // 3
        rx = 24 + shift
        put(img, rx - 1, y, W[0])
        put(img, rx, y, W[4])
        put(img, rx + 1, y, W[2])
        put(img, rx + 2, y, W[0])
    hline(img, 26, 29, 30, W[0])

    put(img, 6, 25, W[1])
    put(img, 7, 24, W[1])
    put(img, 25, 25, W[1])
    put(img, 24, 24, W[1])

    # 7. Brass stretcher between splayed front legs
    hline(img, 6, 25, 25, Y[0])
    hline(img, 6, 25, 26, Y[3])
    hline(img, 7, 15, 26, Y[4])
    put(img, 10, 26, Y[5])
    put(img, 11, 26, Y[5])
    hline(img, 20, 24, 26, Y[2])
    hline(img, 6, 25, 27, Y[0])
    vline(img, 6, 25, 27, Y[2])
    put(img, 6, 26, Y[4])
    vline(img, 25, 25, 27, Y[1])
    put(img, 25, 26, Y[2])

    return img


def draw_shell_inlay_sea_chest():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    W = PAL["wood"]
    C = PAL["cedar"]
    DW = PAL["darkwood"]
    CR = PAL["cream"]
    Y = PAL["yellow"]
    SH = PAL["asphalt"]

    # 1. Soft opaque contact shadow
    fill_ellipse(img, 15.5, 28.5, 13.5, 2.3, SH[1])
    fill_ellipse(img, 15.5, 28.5, 11.0, 1.5, SH[0])

    # 2. Raised domed teak lid at back with cream shell ribs
    for y in range(2, 14):
        for x in range(4, 28):
            arch_y = 2 + int(round(((x - 15.5) / 11.5) ** 2 * 2.6))
            if y >= arch_y:
                if x == 4 or x == 27 or y == arch_y:
                    put(img, x, y, W[0])
                elif y == arch_y + 1:
                    put(img, x, y, C[4] if x < 18 else W[4])
                elif x == 5:
                    put(img, x, y, C[4])
                elif x == 26:
                    put(img, x, y, W[1])
                else:
                    put(img, x, y, W[2] if x < 16 else W[1])

    rib_targets = [(7, 5), (10, 4), (13, 3), (16, 3), (19, 3), (22, 4), (25, 5)]
    for tx, ty in rib_targets:
        steps = 9
        for s in range(1, steps + 1):
            t = s / float(steps)
            rx = int(round(15.5 + (tx - 15.5) * t))
            ry = int(round(11.5 + (ty - 11.5) * t))
            if 5 < rx < 26 and 3 < ry < 12:
                col = CR[6] if (rx < 16 and s > 5) else (CR[5] if rx < 19 else CR[3])
                put(img, rx, ry, col)
                if s == steps:
                    put(img, rx, ry + 1, CR[4])

    hline(img, 13, 18, 11, CR[4])
    hline(img, 14, 17, 10, CR[5])
    put(img, 15, 10, CR[6])

    put(img, 5, 5, Y[4])
    put(img, 6, 5, Y[3])
    put(img, 5, 6, Y[3])
    put(img, 26, 5, Y[2])
    put(img, 25, 5, Y[2])
    put(img, 26, 6, Y[1])

    # 3. Three upright fan-shaped document compartments in 3/4 top cavity
    for y in range(12, 20):
        t = (y - 12) / 7.0
        xl = int(round(4 - 2 * t))
        xr = int(round(27 + 2 * t))
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                put(img, x, y, W[0])
            elif x == xl + 1:
                put(img, x, y, C[4])
            elif x == xr - 1:
                put(img, x, y, W[3])
            else:
                put(img, x, y, DW[1])

    fans = [(5, 11, -1), (12, 19, 0), (20, 26, 1)]
    for f_idx, (fx1, fx2, tilt) in enumerate(fans):
        fc = (fx1 + fx2) / 2.0
        hw = (fx2 - fx1) / 2.0
        for y in range(9, 18):
            spread = (17 - y) * 0.15 * tilt
            for x in range(fx1, fx2 + 1):
                dx = (x - (fc + spread)) / max(1.0, hw)
                fan_top = 9.5 + (dx * dx) * 2.2 + (0 if f_idx == 1 else 0.6)
                if y >= fan_top:
                    top_px = (y - 1 < fan_top)
                    if x == fx1 or x == fx2 or top_px:
                        put(img, x, y, W[0])
                    elif y - 2 < fan_top:
                        put(img, x, y, C[5] if x < fc + 1 else C[3])
                    else:
                        if y in (12, 13) and (fx1 + 1 <= x <= fx2 - 1):
                            put(img, x, y, CR[5] if x < fc else CR[3])
                        elif y == 15 and (fx1 + 1 <= x <= fx2 - 1):
                            put(img, x, y, C[4] if x < fc else W[4])
                        else:
                            put(img, x, y, DW[2] if x < fc else DW[1])

    put(img, 4, 14, C[3])
    put(img, 4, 16, W[4])
    put(img, 27, 14, W[3])
    put(img, 27, 16, W[2])

    # 4. Curved front face of low teak document chest
    for x in range(2, 30):
        dx = (x - 15.5) / 13.5
        curve = int(round((1.0 - dx * dx) * 2.0))
        y_top = 18 + curve
        y_bot = 26 + curve

        for y in range(y_top, y_bot + 1):
            if x == 2 or x == 29 or y == y_top or y == y_bot:
                put(img, x, y, W[0])
            elif y == y_top + 1:
                if x < 12:
                    put(img, x, y, C[5])
                elif x < 21:
                    put(img, x, y, C[4])
                else:
                    put(img, x, y, W[4])
            elif y == y_bot - 1:
                put(img, x, y, W[2] if x < 16 else W[1])
            else:
                if x <= 5:
                    col = W[4]
                elif x <= 13:
                    col = W[5] if y < y_top + 4 else W[4]
                elif x <= 20:
                    col = W[4] if y < y_top + 4 else W[3]
                elif x <= 25:
                    col = W[3]
                else:
                    col = W[2]
                if (x + y * 3) % 11 == 0 and col == W[4]:
                    col = W[3]
                put(img, x, y, col)

    for y_off in (19, 20, 24, 25):
        put(img, 3, y_off, Y[3])
        put(img, 4, y_off, Y[4])
        put(img, 27, y_off, Y[2])
        put(img, 28, y_off, Y[1])

    put(img, 10, 23, CR[5])
    put(img, 11, 23, CR[3])
    put(img, 20, 23, CR[4])
    put(img, 21, 23, CR[2])

    # 5. Brass catch on curved front center
    rect(img, 13, 20, 18, 25, Y[0])
    rect(img, 14, 21, 17, 24, Y[3])
    put(img, 14, 21, Y[5])
    put(img, 15, 21, Y[4])
    put(img, 14, 22, Y[4])
    put(img, 17, 24, Y[1])
    put(img, 16, 24, Y[2])
    put(img, 15, 22, Y[0])
    put(img, 16, 22, Y[5])
    put(img, 15, 23, Y[0])
    put(img, 15, 12, Y[4])
    put(img, 16, 12, Y[2])

    return img


def draw_captains_peg_leg_rack():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    R = PAL["red"]
    M = PAL["maple"]
    W = PAL["wood"]
    C = PAL["cedar"]
    DW = PAL["darkwood"]
    Y = PAL["yellow"]
    SH = PAL["asphalt"]

    # 1. Soft opaque contact shadow
    fill_ellipse(img, 15.5, 29.0, 13.0, 2.2, SH[1])
    fill_ellipse(img, 15.5, 29.0, 10.5, 1.4, SH[0])

    # 2. Low red rack base and rear/side rails with unobstructed front
    for y in range(24, 30):
        t = (y - 24) / 5.0
        xl = int(round(5 - 2 * t))
        xr = int(round(26 + 2 * t))
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 24 or y == 29:
                put(img, x, y, R[0])
            elif y == 28:
                put(img, x, y, R[2] if x > 16 else R[3])
            else:
                col = R[2] if (8 <= x <= 23) else R[3]
                if x < xl + 4 and y < 27:
                    col = R[4]
                put(img, x, y, col)

    for cx in (11, 20):
        hline(img, cx - 1, cx + 1, 27, M[0])
        hline(img, cx - 1, cx + 1, 26, R[1])

    rect(img, 5, 17, 26, 20, R[2])
    hline(img, 5, 26, 17, R[0])
    hline(img, 6, 25, 18, R[4])
    hline(img, 6, 25, 20, R[0])
    rect(img, 5, 18, 6, 25, R[2])
    vline(img, 5, 17, 25, R[0])
    rect(img, 25, 18, 26, 25, R[1])
    vline(img, 26, 17, 25, R[0])

    for y in range(17, 23):
        t = (y - 17) / 5.0
        xl = int(round(5 - 2 * t))
        xr = xl + 3
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 17:
                put(img, x, y, R[0])
            else:
                put(img, x, y, R[4] if x == xl + 1 else R[3])

    for y in range(17, 23):
        t = (y - 17) / 5.0
        xr = int(round(26 + 2 * t))
        xl = xr - 3
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 17:
                put(img, x, y, R[0])
            else:
                put(img, x, y, R[3] if x == xl + 1 else R[2])

    rect(img, 3, 20, 6, 29, R[3])
    vline(img, 3, 20, 29, R[0])
    vline(img, 6, 20, 28, R[0])
    hline(img, 3, 6, 20, R[0])
    hline(img, 4, 5, 21, R[5])
    vline(img, 4, 22, 28, R[4])
    vline(img, 5, 22, 28, R[2])
    hline(img, 3, 6, 29, R[0])

    rect(img, 25, 20, 28, 29, R[2])
    vline(img, 25, 20, 28, R[0])
    vline(img, 28, 20, 29, R[0])
    hline(img, 25, 28, 20, R[0])
    hline(img, 26, 27, 21, R[4])
    vline(img, 26, 22, 28, R[3])
    vline(img, 27, 22, 28, R[1])
    hline(img, 25, 28, 29, R[0])

    rect(img, 15, 18, 16, 21, R[3])
    vline(img, 14, 18, 20, R[0])
    vline(img, 17, 18, 20, R[0])

    # 3. Two stout wooden peg legs with wide upward-facing leather sockets
    peg_centers = [10.5, 20.5]
    half_widths = {
        13: 2.6,
        14: 3.1,
        15: 3.2,
        16: 3.0,
        17: 2.6,
        18: 2.2,
        19: 2.6,
        20: 2.1,
        21: 1.9,
        22: 1.6,
        23: 1.4,
        24: 1.2,
    }

    for p_idx, pc in enumerate(peg_centers):
        for y, hw in half_widths.items():
            xl = int(math.ceil(pc - hw - 0.5))
            xr = int(math.floor(pc + hw + 0.5))
            for x in range(xl, xr + 1):
                if x == xl or x == xr:
                    put(img, x, y, C[0])
                else:
                    rel = (x - pc) / max(1.0, hw)
                    if rel < -0.25:
                        col = C[6] if y in (14, 15, 19) else C[5]
                    elif rel < 0.25:
                        col = C[4] if y != 18 else C[3]
                    else:
                        col = C[2] if rel < 0.6 else C[1]
                    put(img, x, y, col)

        # Tapered lower wooden tip and brass ferrule visible in front
        x0 = int(pc - 1.5)
        put(img, x0, 25, C[0])
        put(img, x0 + 1, 25, C[5])
        put(img, x0 + 2, 25, C[3])
        put(img, x0 + 3, 25, C[0])

        put(img, x0, 26, Y[0])
        put(img, x0 + 1, 26, Y[5])
        put(img, x0 + 2, 26, Y[2])
        put(img, x0 + 3, 26, Y[0])

        put(img, x0 + 1, 27, Y[3])
        put(img, x0 + 2, 27, Y[0])

        # Flared leather socket body
        for y in range(5, 14):
            t = (y - 5) / 8.0
            hw = 4.6 - 1.4 * t
            xl = int(round(pc - hw))
            xr = int(round(pc + hw))
            for x in range(xl, xr + 1):
                if x == xl or x == xr or y == 13:
                    put(img, x, y, W[0])
                else:
                    rel = (x - pc) / hw
                    if rel < -0.35:
                        col = W[5]
                    elif rel < 0.15:
                        col = W[4]
                    elif rel < 0.55:
                        col = W[3]
                    else:
                        col = W[1]
                    put(img, x, y, col)

        s_xl = int(round(pc - 3.7))
        s_xr = int(round(pc + 3.7))
        for x in range(s_xl + 1, s_xr):
            put(img, x, 10, DW[2] if x > pc else W[2])
            put(img, x, 11, DW[0])

        bx = int(round(pc - 0.5))
        put(img, bx, 10, Y[5])
        put(img, bx + 1, 10, Y[3])
        put(img, bx, 11, Y[3])
        put(img, bx + 1, 11, Y[1])
        put(img, int(round(pc - 2)), 12, Y[4])
        put(img, int(round(pc + 2)), 12, Y[2])

        # Upward-facing hollow mouth of wide leather socket in 3/4 view
        cy_rim = 4.6
        rx_out, ry_out = 4.6, 2.4
        rx_in, ry_in = 3.4, 1.4
        for y in range(2, 8):
            for x in range(int(pc - 6), int(pc + 7)):
                dx_o = (x - pc) / rx_out
                dy_o = (y - cy_rim) / ry_out
                d_out = dx_o * dx_o + dy_o * dy_o
                if d_out <= 1.0:
                    dx_i = (x - pc) / rx_in
                    dy_i = (y - (cy_rim + 0.2)) / ry_in
                    d_in = dx_i * dx_i + dy_i * dy_i
                    if d_out >= 0.72 and (y <= 3 or x <= pc - 3.6 or x >= pc + 3.6 or y >= 7):
                        put(img, x, y, W[0])
                    elif d_in <= 1.0:
                        if x > pc + 0.5 and y < cy_rim + 0.5:
                            put(img, x, y, DW[3])
                        elif y < cy_rim:
                            put(img, x, y, DW[1])
                        else:
                            put(img, x, y, DW[2])
                    else:
                        if x < pc + 1 and y >= cy_rim:
                            put(img, x, y, C[5])
                        elif x < pc:
                            put(img, x, y, W[6])
                        else:
                            put(img, x, y, W[4])

        notch_x = int(round(pc - 3.0)) if p_idx == 0 else int(round(pc + 3.0))
        put(img, notch_x, 7, W[0])
        put(img, notch_x, 8, Y[4] if p_idx == 0 else Y[2])

    # 4. Short side retainer tabs cradling the pegs while keeping the front clear
    put(img, 7, 19, R[0])
    put(img, 7, 20, R[4])
    put(img, 7, 21, R[0])
    put(img, 24, 19, R[0])
    put(img, 24, 20, R[2])
    put(img, 24, 21, R[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-bottle-bottom-chair": draw_bottle_bottom_chair(),
        "fa-shell-inlay-sea-chest": draw_shell_inlay_sea_chest(),
        "fa-captains-peg-leg-rack": draw_captains_peg_leg_rack(),
    }

    for sprite_id, img in sprites.items():
        validate_image(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()