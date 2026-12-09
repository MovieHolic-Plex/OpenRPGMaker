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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {hex_to_rgba(c)[:3] for cols in PALETTE_HEX.values() for c in cols}


def set_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height and color is not None:
        img.putpixel((x, y), color)


def clear_px(img, x, y):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), (0, 0, 0, 0))


def draw_line_px(img, x0, y0, x1, y1, color):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        set_px(img, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def draw_contact_shadow(img, cx, cy, rx, ry):
    asphalt = PAL["asphalt"]
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 < 0.35:
                    set_px(img, x, y, asphalt[0])
                elif d2 < 0.72:
                    set_px(img, x, y, asphalt[1])
                else:
                    set_px(img, x, y, asphalt[2])


def is_border(mask, x, y):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in mask:
            return True
    return False


def make_maple_mazer():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cha = PAL["cha"]
    fw = PAL["floorwood"]
    steel = PAL["steel"]
    cw = PAL["coolwhite"]

    # 1. Soft opaque contact shadow
    draw_contact_shadow(img, 15.5, 28.2, 9.2, 2.2)

    # 2. Flared silver foot (3/4 trumpet flare from waist y=20.8 to wide base y=26.0)
    foot_mask = {}
    steps = 40
    for i in range(steps + 1):
        t = i / steps
        yc = 20.8 + 5.2 * t
        rx = 4.2 + 3.4 * (t ** 1.45)
        ry = 1.2 + 1.25 * t
        for y in range(19, 30):
            for x in range(7, 25):
                dx = (x - 15.5) / rx
                dy = (y - yc) / ry
                if dx * dx + dy * dy <= 1.0:
                    if (x, y) not in foot_mask or t > foot_mask[(x, y)][0]:
                        foot_mask[(x, y)] = (t, dx)

    for (x, y), (t, dx) in foot_mask.items():
        if is_border(foot_mask, x, y):
            set_px(img, x, y, steel[0])
        else:
            if -0.58 <= dx <= -0.25:
                col = cw[5] if t < 0.75 else steel[6]
            elif -0.25 < dx <= 0.05:
                col = steel[6] if t > 0.4 else steel[5]
            elif dx < -0.58:
                col = steel[4]
            elif dx <= 0.42:
                col = steel[4] if t > 0.55 else steel[3]
            elif dx <= 0.72:
                col = steel[2]
            else:
                col = steel[1]
            set_px(img, x, y, col)

    # Silver collar moulding & fluted petal accents on foot
    for x in range(12, 20):
        if (x, 22) in foot_mask and not is_border(foot_mask, x, 22):
            set_px(img, x, 22, cw[5] if x < 15 else (steel[5] if x < 18 else steel[3]))
    for fx, c_hi, c_sh in ((10, cw[4], steel[3]), (13, cw[5], steel[4]), (17, steel[6], steel[2]), (20, steel[4], steel[1])):
        if (fx, 26) in foot_mask and not is_border(foot_mask, fx, 26):
            set_px(img, fx, 26, c_hi)
        if (fx + 1, 26) in foot_mask and not is_border(foot_mask, fx + 1, 26):
            set_px(img, fx + 1, 26, c_sh)

    # 3. Wide shallow maple burl bowl (swept 3/4 ellipses from wide mouth y=9.5 to base y=19.8)
    bowl_mask = {}
    for i in range(60):
        t = i / 59.0
        yc = 9.5 + 10.3 * t
        rx = 10.5 + 0.45 * math.sin(math.pi * t) - 5.9 * (t ** 1.65)
        ry = 4.3 - 2.6 * (t ** 1.25)
        for y in range(4, 23):
            for x in range(4, 28):
                dx = (x - 15.5) / rx
                dy = (y - yc) / ry
                if dx * dx + dy * dy <= 1.0:
                    bowl_mask[(x, y)] = (t, dx, dy)

    # Shade exterior maple burl belly
    for (x, y), (t, dx, dy) in bowl_mask.items():
        if is_border(bowl_mask, x, y):
            set_px(img, x, y, cha[0])
        else:
            # Top-left directional lighting + swirling burl wave figure
            burl_wave = 0.12 * math.sin(x * 0.75 + y * 0.5) + 0.08 * math.cos(x * 0.4 - y * 0.9)
            light = -0.58 * dx - 0.35 * (t - 0.35) + 0.48 + burl_wave
            if light > 0.78:
                col = cha[6]
            elif light > 0.62:
                col = cha[5]
            elif light > 0.48:
                col = fw[3] if (x + y) % 3 == 0 else cha[4]
            elif light > 0.34:
                col = cha[3]
            elif light > 0.20:
                col = cha[2]
            else:
                col = cha[1]
            set_px(img, x, y, col)

    # Hand-placed maple burl eyes/whorls on front bowl face
    burl_knots = [
        (10, 15, cha[2], cha[7], cha[6], fw[3]),
        (15, 17, cha[1], cha[6], fw[4], cha[3]),
        (20, 16, cha[1], cha[5], cha[4], cha[2]),
    ]
    for kx, ky, core, hi1, hi2, low in burl_knots:
        set_px(img, kx, ky, core)
        set_px(img, kx - 1, ky, hi1)
        set_px(img, kx, ky - 1, hi2)
        set_px(img, kx + 1, ky, low)
        set_px(img, kx, ky + 1, low)

    # 4. Wide shallow 3/4 top mouth plane & concave interior
    rim_set = set()
    hollow_set = set()
    for y in range(4, 16):
        for x in range(4, 28):
            dx_r = (x - 15.5) / 10.5
            dy_r = (y - 9.5) / 4.3
            if dx_r * dx_r + dy_r * dy_r <= 1.0:
                rim_set.add((x, y))
            dx_h = (x - 15.5) / 8.5
            dy_h = (y - 9.75) / 3.05
            if dx_h * dx_h + dy_h * dy_h <= 1.0:
                hollow_set.add((x, y))

    for (x, y) in rim_set - hollow_set:
        if is_border(bowl_mask, x, y):
            set_px(img, x, y, cha[0])
        else:
            dx = (x - 15.5) / 10.5
            dy = (y - 9.5) / 4.3
            if dx < -0.15 and dy < 0.55:
                set_px(img, x, y, cha[7])
            elif dy >= 0.45 and dx < 0.25:
                set_px(img, x, y, cha[7] if dx < -0.1 else cha[6])
            elif dx < 0.45:
                set_px(img, x, y, cha[6])
            else:
                set_px(img, x, y, cha[5])

    for (x, y) in hollow_set:
        dx = (x - 15.5) / 8.5
        dy = (y - 9.75) / 3.05
        # Inner rim overhang shadow on top-left; lit concave wall on right/bottom-right
        near_top_left_lip = ((x - 1, y) not in hollow_set or (x, y - 1) not in hollow_set) and (dx < 0.35)
        if near_top_left_lip:
            set_px(img, x, y, cha[1])
        else:
            ring = math.sqrt(dx * dx + dy * dy)
            grain = 0.1 * math.sin(ring * 8.0)
            c_light = 0.48 * dx + 0.22 * dy + 0.46 + grain
            if c_light < 0.24:
                col = cha[1]
            elif c_light < 0.38:
                col = cha[2]
            elif c_light < 0.54:
                col = cha[3]
            elif c_light < 0.68:
                col = fw[3] if int(ring * 6) % 2 == 0 else cha[4]
            elif c_light < 0.82:
                col = cha[5]
            else:
                col = cha[6]
            set_px(img, x, y, col)

    # Subtle carved burl center medallion ring inside shallow bowl floor
    set_px(img, 15, 10, cha[5])
    set_px(img, 16, 10, cha[6])
    set_px(img, 15, 11, cha[3])
    set_px(img, 16, 11, cha[4])

    # 5. Two knotted wooden grips growing organically from the left & right rim
    left_grip_art = [
        "..00..",
        ".0760.",
        "076567",
        "064056",
        "070.05",
        "050.04",
        ".06404",
        ".04543",
        "..000.",
    ]
    right_grip_art = [
        "..00..",
        ".0650.",
        "654550",
        "540340",
        "40.050",
        "30.030",
        "30430.",
        "23420.",
        ".000..",
    ]
    cmap = {
        "0": cha[0],
        "1": cha[1],
        "2": cha[2],
        "3": cha[3],
        "4": cha[4],
        "5": cha[5],
        "6": cha[6],
        "7": cha[7],
    }
    for gy, row in enumerate(left_grip_art):
        for gx, ch in enumerate(row):
            px, py = 1 + gx, 7 + gy
            if ch == "." and (gx == 3 and gy in (4, 5)):
                clear_px(img, px, py)
            elif ch in cmap:
                set_px(img, px, py, cmap[ch])

    for gy, row in enumerate(right_grip_art):
        for gx, ch in enumerate(row):
            px, py = 25 + gx, 7 + gy
            if ch == "." and (gx == 2 and gy in (4, 5)):
                clear_px(img, px, py)
            elif ch in cmap:
                set_px(img, px, py, cmap[ch])

    return img


def make_silverleaf_lyre():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cha = PAL["cha"]
    fw = PAL["floorwood"]
    wood = PAL["wood"]
    steel = PAL["steel"]
    cw = PAL["coolwhite"]

    # 1. Soft opaque contact shadow under the low cradle
    draw_contact_shadow(img, 16.0, 28.4, 10.5, 2.1)

    # 2. Low wooden cradle - back stretcher / floor deck (3/4 top plane behind soundbox)
    for y in range(19, 25):
        for x in range(6, 27):
            if y == 19 or x == 6 or x == 26:
                set_px(img, x, y, wood[0])
            elif y in (20, 21):
                set_px(img, x, y, wood[5] if x < 16 else wood[4])
            else:
                set_px(img, x, y, wood[3] if x < 16 else wood[2])

    # 3. Round maple soundbox (3/4 top shell y=12..16 + round front soundboard y=15..26)
    top_shell = {}
    for y in range(11, 24):
        for x in range(8, 25):
            dx = (x - 16.0) / 6.8
            dy = (y - 17.6) / 5.5
            if dx * dx + dy * dy <= 1.0:
                top_shell[(x, y)] = (dx, dy)

    front_face = {}
    for y in range(14, 27):
        for x in range(8, 25):
            dx = (x - 16.0) / 6.7
            dy = (y - 20.4) / 5.5
            if dx * dx + dy * dy <= 1.0:
                front_face[(x, y)] = (dx, dy)

    soundbox_all = set(top_shell.keys()) | set(front_face.keys())

    # Draw exposed 3/4 top curved rim/shell of the round soundbox
    for (x, y), (dx, dy) in top_shell.items():
        if is_border(soundbox_all, x, y):
            set_px(img, x, y, cha[0])
        else:
            if dx < -0.2:
                set_px(img, x, y, cha[7])
            elif dx < 0.3:
                set_px(img, x, y, cha[6])
            else:
                set_px(img, x, y, cha[5])

    # Draw round front maple soundboard
    for (x, y), (dx, dy) in front_face.items():
        if is_border(soundbox_all, x, y):
            set_px(img, x, y, cha[0])
        else:
            # Front upper bevel transition from 3/4 top shell
            is_front_bevel = (x, y - 1) not in front_face and (x, y - 1) in top_shell
            if is_front_bevel:
                set_px(img, x, y, cha[7] if dx < 0.15 else (cha[6] if dx < 0.55 else cha[4]))
                if (x, y - 1) in top_shell and not is_border(soundbox_all, x, y - 1):
                    set_px(img, x, y - 1, cha[4] if dx < 0.2 else cha[3])
            else:
                light = -0.52 * dx - 0.42 * dy + 0.52
                if light > 0.78:
                    col = cha[6]
                elif light > 0.60:
                    col = cha[5]
                elif light > 0.44:
                    col = fw[3] if (x + y) % 4 == 0 else cha[4]
                elif light > 0.26:
                    col = cha[3]
                else:
                    col = cha[2]
                set_px(img, x, y, col)

    # Central sound-hole with 3/4 inner rim thickness & rosette
    rosette_pts = [
        (14, 17), (15, 17), (16, 17), (17, 17), (18, 17),
        (13, 18), (19, 18), (13, 19), (19, 19), (13, 20), (19, 20),
        (14, 21), (18, 21),
    ]
    for rx_p, ry_p in rosette_pts:
        set_px(img, rx_p, ry_p, cha[6] if rx_p <= 16 else cha[5])

    hole_pts = [
        (15, 18), (16, 18), (17, 18),
        (14, 19), (15, 19), (16, 19), (17, 19), (18, 19),
        (14, 20), (15, 20), (16, 20), (17, 20), (18, 20),
        (15, 21), (16, 21), (17, 21),
    ]
    for hx, hy in hole_pts:
        if hy == 21:
            set_px(img, hx, hy, cha[3] if hx == 17 else cha[4])
        elif hy == 18 or hx == 14:
            set_px(img, hx, hy, cha[0])
        else:
            set_px(img, hx, hy, cha[1])

    # Maple & silver bridge on lower soundboard
    for bx in range(13, 20):
        set_px(img, bx, 23, cw[4] if bx < 17 else steel[5])
        set_px(img, bx, 24, cha[0] if bx in (13, 19) else (cha[3] if bx < 16 else cha[1]))

    # 4. Low cradle front cheeks, 3/4 post tops, and curved front U-scoop
    left_post = [
        "00000",
        "06650",
        "06540",
        "04430",
        "04320",
        "03320",
        "03210",
        "02210",
        "02110",
        ".000.",
    ]
    right_post = [
        "00000",
        "05540",
        "05430",
        "03320",
        "03210",
        "02210",
        "02110",
        "02110",
        "01110",
        ".000.",
    ]
    wmap = {str(i): wood[i] for i in range(7)}
    for py_off, row in enumerate(left_post):
        for px_off, ch in enumerate(row):
            if ch in wmap:
                set_px(img, 5 + px_off, 20 + py_off, wmap[ch])
    for py_off, row in enumerate(right_post):
        for px_off, ch in enumerate(row):
            if ch in wmap:
                set_px(img, 23 + px_off, 20 + py_off, wmap[ch])

    # Front U-cradle rail dipping under the round soundbox bottom
    for x in range(9, 24):
        dip = 1 if 12 <= x <= 20 else 0
        y_top = 25 + dip
        set_px(img, x, y_top, wood[0] if 13 <= x <= 19 else wood[5])
        set_px(img, x, y_top + 1, wood[5] if x < 16 else wood[4])
        set_px(img, x, y_top + 2, wood[2] if x < 17 else wood[1])
        set_px(img, x, y_top + 3, wood[0])

    # 5. Two equal curved maple arms rising from upper soundbox shoulders
    left_arm = [
        "..0650..",
        ".07640..",
        "07640...",
        "07530...",
        "07530...",
        "06530...",
        ".06530..",
        ".065430.",
        "..06543.",
        "...0543.",
    ]
    right_arm = [
        "..0540..",
        "..05430.",
        "...05420",
        "...05420",
        "...05320",
        "...04320",
        "..05420.",
        ".054320.",
        ".54320..",
        ".5430...",
    ]
    cmap = {str(i): cha[i] for i in range(8)}
    for ay, row in enumerate(left_arm):
        for ax, ch in enumerate(row):
            if ch in cmap:
                set_px(img, 5 + ax, 7 + ay, cmap[ch])
    for ay, row in enumerate(right_arm):
        for ax, ch in enumerate(row):
            if ch in cmap:
                set_px(img, 20 + ax, 7 + ay, cmap[ch])

    # 6. Five vertical silver strings between crossbar (y=8) and bridge (y=23)
    for sx in (12, 14, 16, 18, 20):
        for sy in range(8, 23):
            if sy == 9:
                set_px(img, sx, sy, steel[3])
            elif 18 <= sy <= 21:
                set_px(img, sx, sy, cw[4])
            elif sy < 16:
                set_px(img, sx, sy, cw[4] if sx <= 16 else steel[6])
            else:
                set_px(img, sx, sy, steel[6] if sx <= 16 else steel[5])

    # 7. Straight silver crossbar above the strings (3/4 top plane y=6, front face y=7)
    for x in range(8, 25):
        set_px(img, x, 5, steel[0])
        if x in (8, 24):
            set_px(img, x, 6, steel[0])
            set_px(img, x, 7, steel[0])
        else:
            # 3/4 top plane with subtle tuning pin gleams
            if x in (12, 14, 16, 18, 20):
                set_px(img, x, 6, cw[5])
                set_px(img, x, 7, steel[2])
            else:
                set_px(img, x, 6, cw[4] if x < 16 else steel[6])
                set_px(img, x, 7, steel[4] if x < 15 else (steel[3] if x < 20 else steel[2]))
        set_px(img, x, 8, steel[0])

    # 8. Equal sculpted silver leaf tips capping both arms (broad 3/4 top leaf blades)
    left_leaf = [
        ".0000...",
        "067760..",
        "0746560.",
        ".053540.",
        "..03420.",
    ]
    right_leaf = [
        "...0000.",
        "..067650",
        ".0656450",
        ".045340.",
        ".02430..",
    ]
    smap = {
        "0": steel[0],
        "2": steel[2],
        "3": steel[3],
        "4": steel[4],
        "5": steel[5],
        "6": steel[6],
        "7": cw[5],
    }
    for ly, row in enumerate(left_leaf):
        for lx, ch in enumerate(row):
            if ch in smap:
                set_px(img, 3 + lx, 2 + ly, smap[ch])
    for ly, row in enumerate(right_leaf):
        for lx, ch in enumerate(row):
            if ch in smap:
                set_px(img, 22 + lx, 2 + ly, smap[ch])

    return img


def make_leaf_lace_pillow():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    fol = PAL["foliage"]
    lawn = PAL["lawn"]
    cream = PAL["cream"]
    white = PAL["white"]
    cw = PAL["coolwhite"]
    steel = PAL["steel"]
    fw = PAL["floorwood"]
    cha = PAL["cha"]

    # 1. Soft opaque contact shadow spanning the tripod footprint
    draw_contact_shadow(img, 15.5, 28.0, 11.2, 2.3)
    draw_contact_shadow(img, 5.5, 27.8, 3.0, 1.4)
    draw_contact_shadow(img, 25.5, 27.8, 3.0, 1.4)
    draw_contact_shadow(img, 15.5, 28.8, 3.0, 1.4)

    # 2. Low birch tripod (curved cradle hoop + three splayed pale birch legs)
    ring_mask = set()
    for y in range(18, 25):
        for x in range(4, 28):
            dx = (x - 15.5) / 11.0
            dy = (y - 20.6) / 3.4
            d = dx * dx + dy * dy
            if 0.42 <= d <= 1.0:
                ring_mask.add((x, y))

    for (x, y) in ring_mask:
        if is_border(ring_mask, x, y):
            set_px(img, x, y, cream[0])
        else:
            set_px(img, x, y, cream[5] if x < 13 else (cream[4] if x < 20 else cream[3]))

    # Three distinct birch tripod legs (left, front-center, right) with dark bark lenticels
    left_leg = [
        "..05540",
        ".066540",
        ".061130",
        "066540.",
        "065430.",
        "051420.",
        "05430..",
        ".000...",
    ]
    center_leg = [
        "06530",
        "06540",
        "01130",
        "06540",
        "05430",
        "05110",
        "05430",
        ".000.",
    ]
    right_leg = [
        "04540..",
        "045430.",
        "031120.",
        ".045320",
        ".043120",
        ".034320",
        "..03220",
        "...000.",
    ]
    bmap = {str(i): cream[i] for i in range(7)}
    for ly, row in enumerate(left_leg):
        for lx, ch in enumerate(row):
            if ch in bmap:
                set_px(img, 3 + lx, 21 + ly, bmap[ch])
    for ly, row in enumerate(center_leg):
        for lx, ch in enumerate(row):
            if ch in bmap:
                set_px(img, 13 + lx, 22 + ly, bmap[ch])
    for ly, row in enumerate(right_leg):
        for lx, ch in enumerate(row):
            if ch in bmap:
                set_px(img, 22 + lx, 21 + ly, bmap[ch])

    # 3. Domed green lacemaking pillow tilted forward (top dome y=3..15, front bolster y=15..20)
    pillow_mask = {}
    for y in range(2, 22):
        for x in range(2, 30):
            dx = (x - 15.5) / 12.6
            dy = (y - 11.4) / 8.6
            if dx * dx + dy * dy <= 1.0:
                pillow_mask[(x, y)] = (dx, dy)

    for (x, y), (dx, dy) in pillow_mask.items():
        if is_border(pillow_mask, x, y):
            set_px(img, x, y, fol[0])
        else:
            seam_y = 12.8 + 3.4 * math.sqrt(max(0.0, 1.0 - dx * dx))
            if abs(y - seam_y) < 0.55 and y >= 13:
                # Stitched bolster piping welt along near edge
                set_px(img, x, y, fol[5] if dx < -0.15 else (fol[4] if dx < 0.4 else fol[3]))
            elif y > seam_y:
                # Front bolster skirt below the dome
                set_px(img, x, y, fol[3] if dx < -0.35 else (fol[2] if dx < 0.35 else fol[1]))
            else:
                # Lush convex 3/4 green top dome
                dist_hi = math.sqrt((dx + 0.34) ** 2 + (dy + 0.36) ** 2)
                weave = 0.04 * ((x + y) % 2)
                d_val = dist_hi + weave
                if d_val < 0.30:
                    col = fol[6]
                elif d_val < 0.56:
                    col = fol[5]
                elif d_val < 0.80:
                    col = lawn[4]
                elif d_val < 1.04:
                    col = fol[4]
                elif d_val < 1.26:
                    col = lawn[2]
                else:
                    col = fol[3]
                set_px(img, x, y, col)

    # 4. Intricate white leaf-lace motif pinned onto center of tilted dome
    lace_art = [
        "....66....",
        "...6446...",
        ".664..466.",
        "64.6666.46",
        ".64.64.46.",
        "..646642..",
        "...6442...",
        "....64....",
    ]
    lmap = {"6": white[6], "4": white[4], "2": white[2]}
    for ly, row in enumerate(lace_art):
        for lx, ch in enumerate(row):
            if ch in lmap:
                set_px(img, 11 + lx, 5 + ly, lmap[ch])

    # Tiny glinting silver lace-pins holding the lace edges
    pins = [(15, 4), (10, 7), (21, 7), (11, 10), (20, 10)]
    for px, py in pins:
        set_px(img, px, py, cw[5])
        set_px(img, px, py + 1, steel[4])

    # 5. Radiating taut white lace threads fanning from working point to all 6 bobbins
    thread_targets = [
        (14, 12, 4, 13),
        (14, 12, 8, 15),
        (15, 12, 12, 16),
        (16, 12, 19, 16),
        (17, 12, 23, 15),
        (17, 12, 27, 13),
    ]
    for x0, y0, x1, y1 in thread_targets:
        draw_line_px(img, x0, y0, x1, y1, white[4])
    set_px(img, 15, 12, white[6])
    set_px(img, 16, 12, white[5])

    # 6. Six fat pear-shaped wooden bobbins fanned across the near edge
    bobbin_cmap = {
        "0": fw[0],
        "1": fw[1],
        "2": fw[2],
        "3": fw[3],
        "4": fw[4],
        "5": fw[5],
        "7": cha[7],
        "W": white[6],
        "w": white[3],
    }

    # Outer left bobbin (tilted radially down-left)
    b_left = [
        "..W0",
        ".050",
        "0740",
        "0530",
        "0420",
        ".00.",
    ]
    # Vertical/slightly-fanned middle 4 fat pear bobbins
    b_mid = [
        ".40.",
        ".Ww.",
        "0530",
        "0740",
        "0420",
        ".00.",
    ]
    # Outer right bobbin (tilted radially down-right)
    b_right = [
        "0w..",
        "040.",
        "0730",
        "0520",
        "0310",
        ".00.",
    ]

    bobbin_specs = [
        (1, 13, b_left),
        (6, 15, b_mid),
        (11, 16, b_mid),
        (17, 16, b_mid),
        (22, 15, b_mid),
        (27, 13, b_right),
    ]

    for bx0, by0, art in bobbin_specs:
        for ry, row in enumerate(art):
            for rx_i, ch in enumerate(row):
                if ch in bobbin_cmap:
                    set_px(img, bx0 + rx_i, by0 + ry, bobbin_cmap[ch])

    return img


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected 32x32 RGBA, got {img.size} {img.mode}")
    for y in range(32):
        for x in range(32):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) not in locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Confirm ImageDraw is accessible per contract
    _ = ImageDraw

    sprites = {
        "fa-elven-maple-mazer": make_maple_mazer(),
        "fa-elven-silverleaf-lyre": make_silverleaf_lyre(),
        "fa-elven-leaf-lace-pillow": make_leaf_lace_pillow(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()