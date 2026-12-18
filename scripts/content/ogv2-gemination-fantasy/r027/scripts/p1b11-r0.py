import sys
import os
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

PALETTE_RAW = {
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

P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
VALID_RGB = {c[:3] for ramp in P.values() for c in ramp}

def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((int(x), int(y)), color)

def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(int(x0), int(x1) + 1):
        px(img, x, y, color)

def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(int(y0), int(y1) + 1):
        px(img, x, y, color)

def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(int(y0), int(y1) + 1):
        hline(img, x0, x1, y, color)

def fill_ellipse(img, cx, cy, rx, ry, color):
    for y in range(int(math.floor(cy - ry)), int(math.ceil(cy + ry)) + 1):
        for x in range(int(math.floor(cx - rx)), int(math.ceil(cx + rx)) + 1):
            dx = (x - cx) / max(rx, 0.001)
            dy = (y - cy) / max(ry, 0.001)
            if dx * dx + dy * dy <= 1.0:
                px(img, x, y, color)

def stroke_ellipse(img, cx, cy, rx, ry, color):
    for y in range(int(math.floor(cy - ry)) - 1, int(math.ceil(cy + ry)) + 2):
        for x in range(int(math.floor(cx - rx)) - 1, int(math.ceil(cx + rx)) + 2):
            dx = (x - cx) / max(rx, 0.001)
            dy = (y - cy) / max(ry, 0.001)
            d = dx * dx + dy * dy
            if d <= 1.0:
                edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    ndx = (nx - cx) / max(rx, 0.001)
                    ndy = (ny - cy) / max(ry, 0.001)
                    if ndx * ndx + ndy * ndy > 1.0:
                        edge = True
                        break
                if edge:
                    px(img, x, y, color)

def draw_line(img, x0, y0, x1, y1, color):
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(img, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy

def validate_sprite(img, name):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: color {(r,g,b)} at ({x},{y}) not in palette")


def draw_strawberry(img, cx, cy, size=3):
    red = P["red"]
    fol = P["foliage"]
    yel = P["cream"]
    # Berry body (3x3 or 4x4 plump berry with top-left light)
    if size >= 4:
        for dy in range(-1, 3):
            w = 2 if dy in (-1, 1) else (1 if dy == 2 else 2)
            for dx in range(-w, w + 1):
                if abs(dx) == w and dy in (-1, 2):
                    c = red[0]
                elif dx < 0 and dy <= 0:
                    c = red[4]
                elif dx <= 0 and dy <= 1:
                    c = red[3]
                elif dx > 0 and dy >= 1:
                    c = red[1]
                else:
                    c = red[2]
                px(img, cx + dx, cy + dy, c)
        # Outline bottom/sides
        px(img, cx - 2, cy, red[0])
        px(img, cx + 2, cy, red[0])
        px(img, cx - 2, cy + 1, red[0])
        px(img, cx + 2, cy + 1, red[0])
        px(img, cx, cy + 3, red[0])
        px(img, cx - 1, cy + 2, red[0])
        px(img, cx + 1, cy + 2, red[0])
        # Highlight & seed speck
        px(img, cx - 1, cy, red[5])
        px(img, cx, cy + 1, yel[5])
        # Broad green leaf cap
        px(img, cx - 2, cy - 1, fol[2])
        px(img, cx - 1, cy - 2, fol[5])
        px(img, cx, cy - 2, fol[4])
        px(img, cx + 1, cy - 2, fol[3])
        px(img, cx + 2, cy - 1, fol[1])
        px(img, cx, cy - 1, fol[5])
        px(img, cx - 1, cy - 1, fol[6])
        px(img, cx + 1, cy - 1, fol[3])
        px(img, cx, cy - 3, fol[0])
    else:
        # Compact 3px berry
        for dy in range(0, 3):
            for dx in range(-1, 2):
                if dy == 2 and abs(dx) == 1:
                    continue
                c = red[3] if (dx <= 0 and dy <= 1) else red[2]
                if dx == 1 and dy >= 1:
                    c = red[1]
                px(img, cx + dx, cy + dy, c)
        px(img, cx - 1, cy, red[4])
        px(img, cx + 2, cy + 1, red[0])
        px(img, cx, cy + 2, red[0])
        # Leaf cap
        px(img, cx - 1, cy - 1, fol[5])
        px(img, cx, cy - 1, fol[4])
        px(img, cx + 1, cy - 1, fol[2])
        px(img, cx, cy - 2, fol[1])


def draw_paper_cone_and_berries(img, cx, top_y, bot_y, rx_top, tilt=0):
    crm = P["cream"]
    fol = P["foliage"]
    red = P["red"]
    # Draw paper cone body (point-down into basket, flared mouth at top_y)
    h = bot_y - top_y
    for y in range(top_y, bot_y + 1):
        t = (y - top_y) / max(1, h)
        cur_cx = cx + tilt * t
        hw = max(1.0, rx_top * (1.0 - 0.72 * t))
        x0 = int(round(cur_cx - hw))
        x1 = int(round(cur_cx + hw))
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == bot_y:
                px(img, x, y, crm[0])
            else:
                rel = (x - cur_cx) / max(1.0, hw)
                if rel < -0.45:
                    c = crm[5]
                elif rel < -0.05:
                    c = crm[6]
                elif rel < 0.35:
                    c = crm[4]
                elif rel < 0.7:
                    c = crm[3]
                else:
                    c = crm[2]
                # Paper wrap diagonal seam line
                if int(x - cur_cx + (y - top_y) * 0.5) == 1 and rel > -0.3:
                    c = crm[2]
                px(img, x, y, c)

    # Flared elliptical paper mouth rim (3/4 top-down ellipse)
    ry_mouth = 3
    fill_ellipse(img, cx, top_y, rx_top, ry_mouth, crm[3])
    fill_ellipse(img, cx, top_y, rx_top - 1, ry_mouth - 1, red[1])

    # Broad green leaves ringing/capping the flared cone mouth & berry mound
    leaf_offsets = [
        (-rx_top, 0, fol[4], fol[6]),
        (-rx_top + 2, 2, fol[5], fol[6]),
        (rx_top, 0, fol[2], fol[4]),
        (rx_top - 2, 2, fol[2], fol[3]),
        (-3, -2, fol[4], fol[5]),
        (3, -2, fol[3], fol[4]),
    ]
    for lx, ly, c_base, c_hi in leaf_offsets:
        bx, by = int(cx + lx), int(top_y + ly)
        px(img, bx, by, c_base)
        px(img, bx - 1 if lx < 0 else bx + 1, by, fol[0])
        px(img, bx, by - 1, c_hi)
        px(img, bx, by + 1, fol[1])

    # Mound of red strawberries heaped in the mouth
    # Back row berries
    draw_strawberry(img, int(cx - 3), int(top_y - 3), size=3)
    draw_strawberry(img, int(cx + 3), int(top_y - 3), size=3)
    draw_strawberry(img, int(cx), int(top_y - 5), size=4)
    # Front row berries sitting above front paper lip
    draw_strawberry(img, int(cx - 2), int(top_y - 1), size=4)
    draw_strawberry(img, int(cx + 2), int(top_y - 1), size=3)

    # Front paper cone rim lip wrapping over lower berries + paper overlap flap
    for x in range(int(cx - rx_top), int(cx + rx_top) + 1):
        dx = (x - cx) / max(1.0, rx_top)
        dy = int(round(math.sqrt(max(0.0, 1.0 - dx * dx)) * ry_mouth))
        ry_y = top_y + dy
        if abs(dx) > 0.88:
            c_rim = crm[0]
        elif dx < -0.15:
            c_rim = crm[6]
        elif dx < 0.35:
            c_rim = crm[5]
        else:
            c_rim = crm[3]
        px(img, x, ry_y, c_rim)
        px(img, x, ry_y + 1, crm[0] if abs(dx) > 0.8 else (crm[4] if dx < 0 else crm[2]))

    # Broad green leaves capping the top of the mound prominently
    top_cy = int(top_y - 6)
    # Left broad leaf blade
    for dx, dy, col in [
        (-4, 0, fol[0]), (-3, -1, fol[4]), (-3, 0, fol[5]), (-2, -1, fol[6]),
        (-2, 0, fol[4]), (-1, -1, fol[5]), (-4, 1, fol[0]), (-3, 1, fol[2]),
    ]:
        px(img, int(cx + dx), top_cy + dy, col)
    # Right broad leaf blade
    for dx, dy, col in [
        (4, 0, fol[0]), (3, -1, fol[3]), (3, 0, fol[4]), (2, -1, fol[5]),
        (2, 0, fol[3]), (1, -1, fol[4]), (4, 1, fol[0]), (3, 1, fol[1]),
    ]:
        px(img, int(cx + dx), top_cy + dy, col)
    # Center crown stem & leaf
    px(img, int(cx), top_cy - 2, fol[0])
    px(img, int(cx - 1), top_cy - 1, fol[6])
    px(img, int(cx), top_cy - 1, fol[5])
    px(img, int(cx + 1), top_cy - 1, fol[3])
    px(img, int(cx), top_cy, fol[2])


def make_strawberry_cone():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = P["ink"]
    ced = P["cedar"]
    wd = P["wood"]
    strw = P["straw"]

    # Soft opaque contact shadow on ground under squat basket
    fill_ellipse(img, 16, 28, 12, 3, ink[1])
    fill_ellipse(img, 16, 28, 10, 2, ink[0])

    # Squat woven basket back interior rim (3/4 top-down opening at y=18..22)
    fill_ellipse(img, 15.5, 19, 12, 4.2, wd[0])
    fill_ellipse(img, 15.5, 19, 11, 3.3, wd[1])
    fill_ellipse(img, 15.5, 19.5, 10, 2.5, wd[2])
    # Top edge highlight of back basket rim
    for x in range(5, 27):
        dx = (x - 15.5) / 12.0
        if abs(dx) <= 1.0:
            ry = int(round(19 - math.sqrt(1.0 - dx * dx) * 4.0))
            px(img, x, ry, wd[0])
            px(img, x, ry + 1, ced[4] if x < 16 else ced[2])

    # Draw 3 cream paper cones standing point-down in the squat basket:
    # 1) Back-left cone
    draw_paper_cone_and_berries(img, cx=9, top_y=11, bot_y=21, rx_top=5, tilt=1.5)
    # 2) Back-right cone
    draw_paper_cone_and_berries(img, cx=22, top_y=11, bot_y=21, rx_top=5, tilt=-1.5)
    # 3) Front-center cone (slightly lower in 3/4 view, overlapping the back two)
    draw_paper_cone_and_berries(img, cx=15, top_y=14, bot_y=23, rx_top=5, tilt=0.0)

    # Squat woven basket front wall & braided rim wrapping in front of cone tips (y=20..28)
    for y in range(20, 29):
        t = (y - 20) / 8.0
        hw = 12.0 - 2.2 * (t ** 1.3)
        x0 = int(round(15.5 - hw))
        x1 = int(round(15.5 + hw))
        # Dip down slightly at center for 3/4 curvature
        for x in range(x0, x1 + 1):
            dx = (x - 15.5) / max(1.0, hw)
            curve = int(round(math.sqrt(max(0.0, 1.0 - dx * dx)) * 2.2))
            yy = y + curve - 1
            if yy < 20 or yy > 29:
                continue
            if x == x0 or x == x1 or y == 28:
                px(img, x, yy, wd[0])
            else:
                # Woven wicker checker texture shaded top-left to bottom-right
                weave = ((x // 2) + (y // 2)) % 2
                if dx < -0.4:
                    base = ced[5] if weave == 0 else ced[3]
                elif dx < 0.25:
                    base = ced[4] if weave == 0 else ced[2]
                elif dx < 0.65:
                    base = ced[3] if weave == 0 else ced[1]
                else:
                    base = ced[2] if weave == 0 else wd[1]
                if y >= 27:
                    base = wd[1] if dx > -0.2 else ced[1]
                px(img, x, yy, base)

    # Braided front basket rim band across the front opening
    for x in range(4, 28):
        dx = (x - 15.5) / 12.0
        if abs(dx) <= 1.0:
            ry = int(round(19.5 + math.sqrt(max(0.0, 1.0 - dx * dx)) * 3.0))
            px(img, x, ry - 1, wd[0])
            if abs(dx) > 0.9:
                c_top = wd[0]
            elif (x // 2) % 2 == 0:
                c_top = strw[5] if dx < 0.1 else ced[4]
            else:
                c_top = ced[4] if dx < 0.1 else ced[2]
            px(img, x, ry, c_top)
            px(img, x, ry + 1, ced[2] if dx < 0 else wd[2])
            # Small side ear handles on basket
            if x in (3, 4):
                px(img, 3, 19, wd[0])
                px(img, 3, 20, ced[4])
                px(img, 2, 20, wd[0])
                px(img, 3, 21, wd[0])
            if x in (27, 28):
                px(img, 28, 19, wd[0])
                px(img, 28, 20, ced[2])
                px(img, 29, 20, wd[0])
                px(img, 28, 21, wd[0])

    # Bottom outline cleanup of basket base
    for x in range(6, 26):
        dx = (x - 15.5) / 10.0
        if abs(dx) <= 1.0:
            by = int(round(27.5 + math.sqrt(max(0.0, 1.0 - dx * dx)) * 1.5))
            px(img, x, min(29, by), wd[0])

    return img


def make_copper_jelly_molds():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ink = P["ink"]
    dwd = P["darkwood"]
    org = P["orange"]
    flw = P["floorwood"]
    aka = P["aka"]

    # Contact shadow under dark board (y=14..15)
    hline(img, 2, 29, 15, ink[0])
    hline(img, 1, 30, 14, ink[1])

    # Dark wooden board in 3/4 top-down view:
    # Top plane y=7..12, front thickness face y=13..14
    # Slight perspective trapezoid: top edge x=3..28 at y=7, front edge x=1..30 at y=12
    for y in range(7, 13):
        t = (y - 7) / 5.0
        x0 = int(round(3 - 2 * t))
        x1 = int(round(28 + 2 * t))
        for x in range(x0, x1 + 1):
            if y == 7 or x == x0 or x == x1:
                px(img, x, y, dwd[0])
            else:
                # Subtle dark wood grain on top plane, lit top-left
                grain = ((x + y * 3) % 7 == 0)
                if y == 8 and x < 24:
                    c = dwd[5] if not grain else dwd[4]
                elif x < 14:
                    c = dwd[4] if not grain else dwd[3]
                elif x < 24:
                    c = dwd[3] if not grain else dwd[2]
                else:
                    c = dwd[2]
                px(img, x, y, c)

    # Board front edge & thickness (y=12..14)
    hline(img, 1, 30, 12, dwd[4])
    px(img, 1, 12, dwd[0])
    px(img, 30, 12, dwd[0])
    for x in range(1, 31):
        if x in (1, 30):
            px(img, x, 13, dwd[0])
        else:
            px(img, x, 13, dwd[2] if x < 16 else dwd[1])
    hline(img, 1, 30, 14, dwd[0])

    # Cast shadows of the two copper molds onto the dark board top
    fill_ellipse(img, 10, 11, 6.2, 2.2, dwd[0])
    fill_ellipse(img, 23, 11, 5.5, 2.0, dwd[0])

    # --- LEFT MOLD: Tall overturned fluted copper ring mold with open center ---
    # Positioned around cx=9.5, base sitting on board at y=11, top crown at y=2 (height ~10px)
    cx_l = 9.5
    # Base flared skirt resting on board (y=11)
    for x in range(3, 17):
        px(img, x, 11, org[0])
    for x in range(4, 16):
        px(img, x, 10, org[2] if x < 10 else org[1])

    # Tall fluted outer wall (y=3..10)
    for y in range(3, 11):
        t = (y - 3) / 7.0  # 0 at top crown, 1 at base
        hw = 4.3 + 1.4 * t
        x0 = int(round(cx_l - hw))
        x1 = int(round(cx_l + hw))
        for x in range(x0, x1 + 1):
            dx = (x - cx_l) / max(1.0, hw)
            # Scalloped bottom edge at y=10
            if x == x0 or x == x1:
                px(img, x, y, org[0])
                continue
            # Vertical flutes (5 distinct ribs across width)
            flute_phase = math.cos((x - cx_l) * 1.65)
            # Lighting from top-left + metallic specular reflection
            light = -dx * 0.65 + (1.0 - t) * 0.25 + flute_phase * 0.35
            if light > 0.62:
                c = org[5]
            elif light > 0.30:
                c = org[4]
            elif light > -0.02:
                c = org[3]
            elif light > -0.35:
                c = org[2]
            else:
                c = org[1]
            px(img, x, y, c)

    # Top plane of tall ring mold (3/4 top-down ring at y=1..5)
    top_cy = 3.2
    rx_t, ry_t = 4.6, 2.2
    for y in range(1, 6):
        for x in range(4, 16):
            dx = (x - cx_l) / rx_t
            dy = (y - top_cy) / ry_t
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d > 0.72:
                    # Outer crown border / fluted scallops
                    if y <= 2 and x <= 11:
                        c = org[0] if d > 0.86 else org[5]
                    elif d > 0.86:
                        c = org[0]
                    else:
                        c = org[4] if x < cx_l else org[2]
                else:
                    # Flat/curved top ring plane with radial flutes
                    angle = math.atan2(dy, dx)
                    flute = math.cos(angle * 8)
                    if dx + dy < -0.25:
                        c = org[5] if flute > -0.2 else org[4]
                    elif dx + dy < 0.35:
                        c = org[4] if flute > 0 else org[3]
                    else:
                        c = org[3] if flute > 0.2 else org[2]
                px(img, x, y, c)

    # Open center chimney / tube hole of the ring mold (clearly dark hollow center!)
    # Outer rim of inner hole
    for x in range(7, 13):
        for y in range(2, 5):
            dx = (x - cx_l) / 2.3
            dy = (y - 3.2) / 1.35
            d = dx * dx + dy * dy
            if d <= 1.0:
                # Inside inner chimney wall: top/back wall is shadowed dark, right inner wall catches a bounce
                if y == 2:
                    px(img, x, y, org[0])
                elif x in (8, 9, 10):
                    px(img, x, y, dwd[1] if y == 3 else org[0])
                elif x >= 11:
                    px(img, x, y, org[2])
                else:
                    px(img, x, y, org[1])
    # Crisp dark center pit showing board/shadow through open tube
    px(img, 9, 3, dwd[0])
    px(img, 10, 3, dwd[1])
    # Bright specular glint on front-left copper crown rim
    px(img, 6, 3, org[5])
    px(img, 7, 4, org[5])
    px(img, 8, 5, org[4])

    # --- RIGHT MOLD: Low overturned six-lobed copper dome ---
    # Positioned around cx=22.5, cy_base=10, low dome height (y=5..11)
    cx_r = 22.5
    cy_r = 8.5
    rx_r, ry_r = 5.5, 3.0

    # 6-lobed scalloped base & dome body
    for y in range(5, 12):
        for x in range(16, 29):
            # Map into 3/4 dome coordinates
            dx = (x - cx_r) / rx_r
            # Dome rises higher above cy_r than below
            dy = (y - 9.2) / (3.8 if y < 9.2 else 2.2)
            r = math.sqrt(dx * dx + dy * dy)
            angle = math.atan2((y - 8.2) / 2.5, dx)
            # 6 lobes around perimeter
            lobe_mod = 1.0 + 0.11 * math.cos(6.0 * angle)
            rn = r / lobe_mod
            if rn <= 1.05:
                if rn > 0.87 or y == 11:
                    px(img, x, y, org[0])
                else:
                    # Crease valleys between the 6 lobes radiating from apex (cx_r, 6.8)
                    ax = x - cx_r
                    ay = (y - 7.0) * 1.7
                    a_ang = math.atan2(ay, ax)
                    lobe_ridge = math.cos(6.0 * a_ang)  # +1 on lobe crest, -1 in crease valley
                    # Dome normal lighting from top-left
                    nz = math.sqrt(max(0.0, 1.0 - rn * rn))
                    light = (-dx * 0.55 - dy * 0.45 + nz * 0.45) + lobe_ridge * 0.25
                    if lobe_ridge < -0.65 and rn > 0.28:
                        # Distinct 6-lobe crease lines
                        c = org[1] if dx > -0.2 else org[2]
                    elif light > 0.72:
                        c = org[5]
                    elif light > 0.40:
                        c = org[4]
                    elif light > 0.08:
                        c = org[3]
                    elif light > -0.25:
                        c = org[2]
                    else:
                        c = org[1]
                    px(img, x, y, c)

    # Crisp 6-lobe apex medallion / button on top of the low dome (cx=22..23, y=6..7)
    px(img, 21, 5, org[0])
    px(img, 22, 5, org[0])
    px(img, 23, 5, org[0])
    px(img, 24, 5, org[0])
    px(img, 21, 6, org[5])
    px(img, 22, 6, org[5])
    px(img, 23, 6, org[4])
    px(img, 21, 7, org[4])
    px(img, 22, 7, org[3])
    # Reinforce scalloped 6-lobe bottom silhouette on front edge (3 front lobes visible)
    px(img, 18, 10, org[3])
    px(img, 19, 10, org[4])
    px(img, 20, 10, org[1])  # crease 1
    px(img, 22, 10, org[4])
    px(img, 23, 10, org[3])
    px(img, 24, 10, org[1])  # crease 2
    px(img, 26, 10, org[2])
    for x in range(18, 28):
        px(img, x, 11, org[0])
    # Slight dip at front lobe centers
    px(img, 19, 11, org[2])
    px(img, 19, 12, org[0])
    px(img, 22, 11, org[3])
    px(img, 23, 11, org[2])
    px(img, 22, 12, org[0])
    px(img, 23, 12, org[0])
    px(img, 26, 11, org[1])
    px(img, 26, 12, org[0])

    return img


def draw_diamond_kite(img, top_x, top_y, left_x, left_y, right_x, right_y, bot_x, bot_y, ramp, spar_ramp, accent_ramp):
    # Compute bounding box and fill rigid diamond kite polygon using half-plane tests
    pts = [(top_x, top_y), (right_x, right_y), (bot_x, bot_y), (left_x, left_y)]
    min_x = max(0, int(min(p[0] for p in pts)) - 1)
    max_x = min(img.width - 1, int(max(p[0] for p in pts)) + 1)
    min_y = max(0, int(min(p[1] for p in pts)) - 1)
    max_y = min(img.height - 1, int(max(p[1] for p in pts)) + 1)

    def inside_poly(px_x, px_y):
        for i in range(4):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % 4]
            # Clockwise in screen coords (top -> right -> bot -> left)
            cross = (x2 - x1) * (px_y - y1) - (y2 - y1) * (px_x - x1)
            if cross < -0.01:
                return False
        return True

    cx = (left_x + right_x) * 0.5
    cy = (top_y + bot_y) * 0.45

    inside_set = set()
    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            if inside_poly(x, y):
                inside_set.add((x, y))

    for (x, y) in inside_set:
        is_edge = any((nx, ny) not in inside_set for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            px(img, x, y, ramp[0])
        else:
            # Quadrant facet shading on taut rigid paper/cloth kite face (lit top-left)
            in_left = (x < top_x + (bot_x - top_x) * ((y - top_y) / max(1.0, bot_y - top_y)))
            in_top = (y < left_y + (right_y - left_y) * ((x - left_x) / max(1.0, right_x - left_x)))
            if in_top and in_left:
                idx = min(len(ramp) - 1, 5)
            elif in_top and not in_left:
                idx = min(len(ramp) - 1, 4)
            elif not in_top and in_left:
                idx = min(len(ramp) - 1, 3)
            else:
                idx = 2
            # Subtle decorative inner diamond / emblem band near kite center
            dist_c = abs(x - cx) * 0.8 + abs(y - (left_y + right_y) * 0.5) * 0.9
            if 2.2 <= dist_c <= 3.6:
                c = accent_ramp[4 if in_left else 3]
            else:
                c = ramp[idx]
            px(img, x, y, c)

    # Rigid bamboo/wood cross-spars inside the diamond
    # Vertical spine spar (top -> bot)
    steps_v = int(max(abs(bot_x - top_x), abs(bot_y - top_y)))
    for i in range(1, steps_v):
        t = i / max(1, steps_v)
        sx = int(round(top_x + (bot_x - top_x) * t))
        sy = int(round(top_y + (bot_y - top_y) * t))
        if (sx, sy) in inside_set:
            px(img, sx, sy, spar_ramp[4 if t < 0.5 else 3])

    # Horizontal bow spar (left -> right)
    steps_h = int(max(abs(right_x - left_x), abs(right_y - left_y)))
    for i in range(1, steps_h):
        t = i / max(1, steps_h)
        sx = int(round(left_x + (right_x - left_x) * t))
        sy = int(round(left_y + (right_y - left_y) * t))
        if (sx, sy) in inside_set:
            px(img, sx, sy, spar_ramp[5 if t < 0.5 else 3])

    # Re-enforce sharp diamond tips
    px(img, int(round(top_x)), int(round(top_y)), ramp[0])
    px(img, int(round(left_x)), int(round(left_y)), ramp[0])
    px(img, int(round(right_x)), int(round(right_y)), ramp[0])


def draw_folded_broad_tail(img, x_top, w, y_rim, y_drop, fold_y, ramp, stripe_ramp):
    # Broad cloth/paper ribbon tail emerging from the rack top slot, folding over the front rim,
    # hanging down the front face, and folding back/tucking neatly near the bottom.
    # 1) Top bend over the front rim (y_rim - 1 .. y_rim + 1): bright top-lit plane
    for dy in range(-1, 2):
        y = y_rim + dy
        x_shift = 0 if dy < 0 else 1
        x0 = x_top + x_shift
        x1 = x0 + w - 1
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or dy == -1:
                px(img, x, y, ramp[0])
            else:
                px(img, x, y, ramp[min(len(ramp) - 1, 5)] if dy == 0 else ramp[min(len(ramp) - 1, 4)])

    # 2) Vertical hanging broad tail ribbon down the front face of the rack (y_rim + 2 .. y_drop)
    for y in range(y_rim + 2, y_drop + 1):
        # Gentle sway / fold offset at fold_y
        sway = 1 if y < fold_y else 0
        x0 = x_top + sway
        x1 = x0 + w - 1
        is_crease = (y == fold_y or y == fold_y - 1)
        is_stripe = ((y - y_rim) in (4, 5, 9, 10))
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == y_drop:
                px(img, x, y, ramp[0])
            elif is_crease:
                # Folded overlap pleat across the broad tail!
                if y == fold_y - 1:
                    px(img, x, y, ramp[1])
                else:
                    px(img, x, y, ramp[min(len(ramp) - 1, 5)] if x < x0 + w - 2 else ramp[3])
            elif is_stripe:
                px(img, x, y, stripe_ramp[4 if x <= x0 + w // 2 else 3])
            else:
                if x == x0 + 1:
                    c = ramp[min(len(ramp) - 1, 4)]
                elif x < x1 - 1:
                    c = ramp[3]
                else:
                    c = ramp[2]
                px(img, x, y, c)

    # Notched swallowtail / folded hem detail at bottom of broad tail
    mid = x_top + w // 2
    px(img, mid, y_drop, P["wood"][1])
    px(img, mid, y_drop - 1, ramp[0])
    # Cast shadow 1px to right of hanging tail on wooden rack front
    for y in range(y_rim + 2, y_drop + 1):
        sway = 1 if y < fold_y else 0
        sx = x_top + sway + w
        px(img, sx, y, P["wood"][1])


def make_kite_rack():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    ink = P["ink"]
    wd = P["wood"]
    ced = P["cedar"]
    dwd = P["darkwood"]
    red = P["red"]
    crm = P["cream"]
    blu = P["blue"]
    yel = P["yellow"]

    # Ground contact shadow under low slotted wooden rack (y=44..46)
    fill_rect(img, 3, 45, 29, 46, ink[1])
    fill_rect(img, 4, 44, 28, 45, ink[0])
    px(img, 2, 45, ink[1])
    px(img, 30, 45, ink[1])

    # --- BACK PART OF LOW SLOTTED RACK (3/4 top-down box top plane y=26..33) ---
    # Top slotted plane goes from back edge y=26 (x=4..27) to front rim y=33 (x=2..29)
    for y in range(26, 34):
        t = (y - 26) / 7.0
        x0 = int(round(4 - 2 * t))
        x1 = int(round(27 + 2 * t))
        for x in range(x0, x1 + 1):
            if y == 26 or x == x0 or x == x1:
                px(img, x, y, wd[0])
            elif y == 27:
                px(img, x, y, ced[4] if x < 18 else ced[3])
            else:
                # Interior recessed slot bay vs wooden divider rails
                px(img, x, y, dwd[1])

    # Internal wooden slot divider slats running across/front-to-back inside rack top plane
    # 3 staggered diagonal slots where the 3 rigid kites lean back-right
    for slot_y in (28, 30, 32):
        hline(img, 4, 27, slot_y, wd[4] if slot_y < 32 else ced[3])
        hline(img, 5, 26, slot_y + 1, dwd[0])

    # Side walls of top rim (left and right thick rails in 3/4 view)
    for y in range(27, 34):
        t = (y - 26) / 7.0
        lx = int(round(4 - 2 * t))
        rx = int(round(27 + 2 * t))
        px(img, lx, y, wd[0])
        px(img, lx + 1, y, ced[4])
        px(img, lx + 2, y, wd[3])
        px(img, rx - 2, y, wd[2])
        px(img, rx - 1, y, ced[2])
        px(img, rx, y, wd[0])

    # --- THREE RIGID DIAMOND KITES LEANING IN THE SLOTTED RACK ---
    # Staggered heights & x-positions, rising well above the rim (y=2..32):
    # 1) Back-most kite (Blue, right-ish, tall staggered peak at y=4, x=22)
    draw_diamond_kite(
        img,
        top_x=22, top_y=4,
        left_x=14, left_y=16,
        right_x=30, right_y=17,
        bot_x=21, bot_y=30,
        ramp=blu, spar_ramp=ced, accent_ramp=crm
    )

    # 2) Middle kite (Cream, center, highest staggered peak at y=2, x=15)
    draw_diamond_kite(
        img,
        top_x=15, top_y=2,
        left_x=7, left_y=14,
        right_x=23, right_y=15,
        bot_x=15, bot_y=31,
        ramp=crm, spar_ramp=wd, accent_ramp=red
    )

    # 3) Front-left kite (Red, left, lower staggered peak at y=7, x=9)
    draw_diamond_kite(
        img,
        top_x=9, top_y=7,
        left_x=1, left_y=19,
        right_x=17, right_y=20,
        bot_x=9, bot_y=33,
        ramp=red, spar_ramp=crm, accent_ramp=yel
    )

    # Re-draw front slot dividers clipping the lower stems of each kite so they clearly sit IN the slots
    # Back kite clipped by middle divider at y=29, middle kite clipped at y=31, front kite clipped by front rim y=33
    for x in range(18, 27):
        px(img, x, 29, wd[0])
        px(img, x, 30, ced[3])
    for x in range(11, 21):
        px(img, x, 31, wd[0])
        px(img, x, 32, ced[3])

    # --- LOW SLOTTED RACK FRONT FACE & RIM (y=33..44) ---
    # Thick front wooden rail top bevel at y=33..34
    hline(img, 2, 29, 33, wd[0])
    for x in range(3, 29):
        px(img, x, 33, ced[5] if x < 16 else ced[4])
    px(img, 2, 33, wd[0])
    px(img, 29, 33, wd[0])
    hline(img, 2, 29, 34, wd[2])
    px(img, 2, 34, wd[0])
    px(img, 29, 34, wd[0])

    # Front panel body of the low wooden rack (y=35..43) with corner posts & slatted carpentry
    for y in range(35, 44):
        for x in range(2, 30):
            if x in (2, 29) or y == 43:
                px(img, x, y, wd[0])
            elif x in (3, 4):
                # Left corner post (lit)
                px(img, x, y, ced[4] if x == 3 else wd[4])
            elif x in (27, 28):
                # Right corner post (shaded)
                px(img, x, y, wd[3] if x == 27 else wd[2])
            elif y == 39:
                # Horizontal plank join groove
                px(img, x, y, wd[1])
            elif y == 40:
                px(img, x, y, wd[5] if x < 16 else wd[4])
            else:
                px(img, x, y, wd[4] if x < 16 else wd[3])

    # Short sturdy rack feet at bottom corners (y=44)
    fill_rect(img, 2, 43, 6, 44, wd[0])
    px(img, 3, 43, ced[3])
    px(img, 4, 43, wd[3])
    fill_rect(img, 25, 43, 29, 44, wd[0])
    px(img, 26, 43, wd[2])
    px(img, 27, 43, wd[1])

    # --- THREE BROAD TAILS FOLDED OVER THE FRONT RIM ---
    # Red broad tail on left (from red kite), folded over rim at x=5..9, hanging to y=43
    draw_folded_broad_tail(
        img, x_top=5, w=5, y_rim=33, y_drop=43, fold_y=39,
        ramp=red, stripe_ramp=crm
    )
    # Cream broad tail in center (from cream kite), folded over rim at x=13..17, hanging to y=44
    draw_folded_broad_tail(
        img, x_top=13, w=5, y_rim=33, y_drop=44, fold_y=40,
        ramp=crm, stripe_ramp=red
    )
    # Blue broad tail on right (from blue kite), folded over rim at x=21..25, hanging to y=42
    draw_folded_broad_tail(
        img, x_top=21, w=5, y_rim=33, y_drop=42, fold_y=38,
        ramp=blu, stripe_ramp=crm
    )

    # Connect tail lead-ins inside the rack top slots back toward each kite base
    # Red tail lead-in (y=32)
    hline(img, 6, 9, 32, red[3])
    px(img, 5, 32, red[0])
    px(img, 10, 32, red[0])
    # Cream tail lead-in (y=31..32)
    hline(img, 14, 16, 31, crm[3])
    hline(img, 14, 16, 32, crm[4])
    px(img, 13, 32, crm[0])
    px(img, 17, 32, crm[0])
    # Blue tail lead-in (y=30..32)
    hline(img, 21, 24, 30, blu[2])
    hline(img, 22, 24, 31, blu[3])
    hline(img, 22, 24, 32, blu[4])
    px(img, 21, 32, blu[0])
    px(img, 25, 32, blu[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-market-strawberry-cone": (make_strawberry_cone(), (32, 32)),
        "fa-market-copper-jelly-molds": (make_copper_jelly_molds(), (32, 16)),
        "fa-market-kite-rack": (make_kite_rack(), (32, 48)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA" or img.size != expected_size:
            raise ValueError(f"{sprite_id}: expected RGBA {expected_size}, got {img.mode} {img.size}")
        validate_sprite(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()