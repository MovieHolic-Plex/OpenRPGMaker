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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put_px(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put_px(img, x, y, color)


def fill_rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_kneehole_desk():
    """fa-court-kneehole-desk: 48x32 px pale walnut curved kneehole desk with green writing surface."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    green = PAL["green"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadows under left/right pedestals and recessed panel
    hline(img, 4, 17, 28, asphalt[1])
    hline(img, 3, 18, 29, asphalt[1])
    hline(img, 5, 17, 29, asphalt[0])
    hline(img, 6, 16, 30, asphalt[1])

    hline(img, 31, 45, 28, asphalt[1])
    hline(img, 31, 46, 29, asphalt[1])
    hline(img, 32, 45, 29, asphalt[0])
    hline(img, 33, 44, 30, asphalt[1])

    hline(img, 17, 30, 21, asphalt[0])
    hline(img, 18, 29, 22, asphalt[1])

    # 2. Deep recessed modesty panel inside the open center kneehole (y=10..20), open floor below y=20
    fill_rect(img, 17, 10, 30, 12, wood[0])
    fill_rect(img, 17, 13, 30, 15, cedar[0])
    fill_rect(img, 17, 16, 30, 19, cedar[1])
    vline(img, 18, 13, 19, wood[0])
    vline(img, 29, 13, 19, wood[0])
    hline(img, 20, 27, 15, wood[0])
    hline(img, 20, 27, 19, cedar[2])
    hline(img, 17, 30, 20, cedar[0])

    # 3. Two rounded drawer pedestals: left (x=3..16), right (x=31..44)
    left_shades = [0, 3, 5, 5, 5, 4, 4, 4, 4, 3, 3, 2, 1, 0]
    right_shades = [0, 2, 5, 5, 5, 4, 4, 4, 3, 3, 2, 2, 1, 0]

    for side, x0, prof in (("left", 3, left_shades), ("right", 31, right_shades)):
        for dx in range(14):
            x = x0 + dx
            bow = 1 if 3 <= dx <= 10 else 0
            if dx == 0 or dx == 13:
                vline(img, x, 14, 27, cedar[0])
                continue

            base_idx = prof[dx]
            y_top = 14
            y_bot = 27 + bow

            for y in range(y_top, y_bot + 1):
                idx = base_idx
                # Overhang cast shadow directly beneath desktop rim
                if y == 14 or (y == 15 and bow == 1):
                    idx = max(1, idx - 2)
                # Drawer horizontal seams (3 stacked drawers + plinth)
                elif y in (18 + bow, 22 + bow):
                    idx = 0 if dx in (1, 12) else 1
                elif y == 26 + bow:
                    idx = 1
                # Subtle top lip highlight on each rounded drawer face & plinth
                elif y in (16 + bow, 19 + bow, 23 + bow, 27 + bow):
                    if 2 <= dx <= 6:
                        idx = min(6, idx + 1)
                put_px(img, x, y, cedar[idx])

            # Curved bottom outline of pedestal
            put_px(img, x, y_bot + 1, cedar[0])

        # Fine pale walnut grain accents
        grain_pts = [(5, 17), (11, 18), (6, 21), (10, 25)] if side == "left" else [(4, 17), (9, 18), (5, 21), (8, 25)]
        for gx, gy in grain_pts:
            b = 1 if 3 <= gx <= 10 else 0
            put_px(img, x0 + gx, gy + b, cedar[3])

        # Gleaming brass drawer pulls centered on the 3 drawers
        for dy_pull in (16, 20, 24):
            py = dy_pull + 1
            put_px(img, x0 + 6, py, yellow[4])
            put_px(img, x0 + 7, py, yellow[2])
            put_px(img, x0 + 7, py + 1, cedar[1])

    # 4. Inward-curving pale walnut desktop (y=1..14, x=2..45)
    def y_back(x):
        de = min(x - 2, 45 - x)
        if de <= 0:
            return 5
        if de == 1:
            return 3
        if de in (2, 3):
            return 2
        return 1

    def y_front(x):
        de = min(x - 2, 45 - x)
        dm = abs(x - 23.5)
        if de <= 0:
            return 9
        if de == 1:
            return 11
        if de == 2:
            return 12
        if dm >= 11.5:
            return 12
        if dm >= 10.5:
            return 11
        if dm >= 8.5:
            return 10
        if dm >= 6.5:
            return 9
        if dm >= 3.5:
            return 8
        return 7

    for x in range(2, 46):
        yb = y_back(x)
        yf = y_front(x)

        if x in (2, 45):
            vline(img, x, yb, yf + 1, cedar[0])
            continue

        # Top surface pale walnut fill
        for y in range(yb, yf + 1):
            if y == yb:
                put_px(img, x, y, cedar[0])
            else:
                if x < 16:
                    c = cedar[6] if (x in (4, 5) and y < 8) else cedar[5]
                elif x < 34:
                    c = cedar[5] if y <= 3 else cedar[4]
                else:
                    c = cedar[4] if x < 42 else cedar[3]
                put_px(img, x, y, c)

        # Ensure continuous dark wood outline on outer rounded shoulder steps
        if x == 3:
            put_px(img, x, 4, cedar[0])
            put_px(img, x, 11, cedar[0])
        elif x == 44:
            put_px(img, x, 4, cedar[0])
            put_px(img, x, 11, cedar[0])

        # Front rim highlight ridge, bevelled front thickness, and dark overhang outline
        if x < 14:
            ridge_c, edge_c = cedar[6], cedar[5]
        elif x < 24:
            ridge_c, edge_c = cedar[5], cedar[4]
        elif x < 32:
            ridge_c, edge_c = cedar[4], cedar[3]
        elif x < 41:
            ridge_c, edge_c = cedar[5], cedar[4]
        else:
            ridge_c, edge_c = cedar[4], cedar[2]

        put_px(img, x, yf, ridge_c)
        put_px(img, x, yf + 1, edge_c)
        put_px(img, x, yf + 2, cedar[0])

    # Subtle walnut wood-grain streaks on desktop border
    for gx, gy in ((4, 6), (4, 8), (14, 2), (28, 2), (38, 11), (43, 7)):
        put_px(img, gx, gy, cedar[3])

    # 5. Recessed green writing surface inlaid into the curved desktop
    for x in range(5, 43):
        g_top = y_back(x) + 2
        g_bot = y_front(x) - 2
        if g_bot < g_top:
            continue
        for y in range(g_top, g_bot + 1):
            if y == g_top:
                c = green[0] if x < 22 else green[1]
            elif x == 5:
                c = green[0] if y < g_bot else green[1]
            elif x == 42 or y == g_bot:
                c = green[1]
            else:
                # Top-left lighting across the baize/leather blotter
                lit_score = x + y * 2
                if lit_score < 23:
                    c = green[4] if (8 <= x <= 12 and y in (5, 6)) else green[3]
                elif lit_score < 38:
                    c = green[3] if y <= 5 else green[2]
                elif x > 36 and y >= g_bot - 1:
                    c = green[1]
                else:
                    c = green[2]
            put_px(img, x, y, c)

    # Fine corner leather tooling glints on the green writing surface
    for tx, ty in ((7, 4), (7, 9), (40, 4), (40, 9)):
        put_px(img, tx, ty, green[4])

    return img


def draw_handbell_statue():
    """fa-royal-handbell-statue: 32x48 px bronze herald on round stone base with flared handbell & thick scroll."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    cha = PAL["cha"]
    yellow = PAL["yellow"]
    straw = PAL["straw"]
    stone = PAL["stone"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the round stone base
    for y in range(42, 47):
        for x in range(4, 30):
            nx = (x - 16.5) / 12.2
            ny = (y - 44.2) / 2.4
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                put_px(img, x, y, asphalt[0] if d2 < 0.65 else asphalt[1])

    # 2. Round 3/4 top-down carved stone base (two-tier circular plinth, x=4..27, y=32..45)
    # Lower wider torus step (x=4..27, y=38..45)
    for x in range(4, 28):
        nx = (x - 15.5) / 11.6
        if abs(nx) > 1.0:
            continue
        dy = math.sqrt(max(0.0, 1.0 - nx * nx)) * 3.1
        yb = int(round(42.0 + dy))
        yt = int(round(39.0 + dy * 0.4))
        if x in (4, 27):
            vline(img, x, yt, yb, stone[0])
        else:
            if x <= 7:
                sc = stone[4]
            elif x <= 12:
                sc = stone[5]
            elif x <= 16:
                sc = stone[4]
            elif x <= 20:
                sc = stone[3]
            elif x <= 23:
                sc = stone[2]
            else:
                sc = stone[1]
            for y in range(yt, yb):
                c = stone[6] if (y == yt + 1 and 7 <= x <= 13) else sc
                put_px(img, x, y, c)
            put_px(img, x, yb, stone[0])

    # Upper cylinder wall & clearly visible elliptical top plane (cx=15.5, cy=35.5, rx=10.6, ry=3.5)
    for x in range(5, 27):
        nx = (x - 15.5) / 10.6
        if abs(nx) > 1.0:
            continue
        dy = math.sqrt(max(0.0, 1.0 - nx * nx)) * 3.5
        y_top_back = int(round(35.5 - dy))
        y_top_front = int(round(35.5 + dy))
        y_wall_bot = y_top_front + 3

        if x in (5, 26):
            vline(img, x, y_top_back, y_wall_bot, stone[0])
            continue

        # Cylinder front face below top ellipse
        if x <= 7:
            wc = stone[4]
        elif x <= 12:
            wc = stone[5]
        elif x <= 16:
            wc = stone[4]
        elif x <= 20:
            wc = stone[3]
        elif x <= 23:
            wc = stone[2]
        else:
            wc = stone[1]

        for y in range(y_top_front + 1, y_wall_bot):
            put_px(img, x, y, wc)
        put_px(img, x, y_wall_bot, stone[0])

        # Elliptical top plane of the stone base
        for y in range(y_top_back, y_top_front + 1):
            if y == y_top_back:
                put_px(img, x, y, stone[0])
            elif y == y_top_front:
                rim_c = stone[6] if x <= 14 else (stone[5] if x <= 20 else stone[3])
                put_px(img, x, y, rim_c)
            else:
                if x + y < 48:
                    tc = stone[5]
                elif x < 21:
                    tc = stone[4]
                else:
                    tc = stone[3]
                put_px(img, x, y, tc)

    # Stone texture flecks & herald cast shadow on top of stone disc
    for sx, sy, sc in ((8, 35, stone[6]), (9, 37, stone[6]), (22, 35, stone[2]), (15, 41, stone[3])):
        put_px(img, sx, sy, sc)
    for y in range(35, 39):
        for x in range(12, 25):
            if (12 <= x <= 16 and y <= 37) or (17 <= x <= 24 and 35 <= y <= 38):
                put_px(img, x, y, stone[1] if x in (14, 15, 20, 21) and y in (36, 37) else stone[2])

    # 3. Bronze Herald: Cuffed Royal Boots planted on stone top (y=28..37)
    # Left boot (x=10..14)
    for y in range(28, 37):
        x_l = 10 if y >= 35 or y in (30, 31) else 11
        x_r = 15 if y in (30, 31) else 14
        for x in range(x_l, x_r + 1):
            if x in (x_l, x_r) or y == 36:
                put_px(img, x, y, cha[0])
            elif y == 30:
                put_px(img, x, y, cha[6] if x <= 12 else cha[4])
            else:
                put_px(img, x, y, cha[5] if x <= 12 else cha[3])
    hline(img, 10, 13, 37, cha[0])

    # Right boot (x=17..21)
    for y in range(28, 37):
        x_l = 16 if y in (30, 31) else 17
        x_r = 21 if y >= 35 or y in (30, 31) else 20
        for x in range(x_l, x_r + 1):
            if x in (x_l, x_r) or y == 36:
                put_px(img, x, y, cha[0])
            elif y == 30:
                put_px(img, x, y, cha[5] if x <= 18 else cha[3])
            else:
                put_px(img, x, y, cha[4] if x == 18 else cha[2])
    hline(img, 18, 21, 37, cha[0])

    # 4. Thick scroll tucked under left arm (viewer's right, x=20..30, y=13..25)
    # Layer A: Lower-back thick scroll cylinder protruding behind/below the bent elbow (straw ramp)
    scroll_rows = [
        (18, 24, 28),
        (19, 24, 29),
        (20, 24, 30),
        (21, 24, 30),
        (22, 25, 30),
        (23, 25, 29),
        (24, 26, 28),
    ]
    for y, xl, xr in scroll_rows:
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 24 or (y == 18 and x >= 26) or (x == 30 and y in (20, 22)):
                put_px(img, x, y, straw[0])
            else:
                # Cylindrical top-right vs bottom-left shading on the diagonal scroll tube
                diag = (x - 25) - (y - 19)
                if diag >= 2:
                    c = straw[5]
                elif diag == 1:
                    c = straw[4]
                elif diag == 0:
                    c = straw[3]
                else:
                    c = straw[1]
                put_px(img, x, y, c)
    put_px(img, 29, 19, straw[0])
    put_px(img, 29, 23, straw[0])
    # Scroll ribbon strap
    put_px(img, 26, 20, cha[2])
    put_px(img, 27, 21, cha[3])

    # 5. Herald Torso, Royal Tabard Skirt, Belt & Shoulders (x=9..22, y=11..29)
    for y in range(12, 30):
        if y <= 15:
            xl, xr = 9, 22
        elif y <= 21:
            xl, xr = 11, 20
        elif y <= 24:
            xl, xr = 10, 21
        elif y <= 27:
            xl, xr = 9, 22
        elif y == 28:
            xl, xr = 10, 21
        else:
            xl, xr = 12, 19

        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 29 or (y == 28 and x in (10, 11, 20, 21)) or (y == 12 and x in (9, 22)):
                put_px(img, x, y, cha[0])
                continue

            # Belt at y=20..21
            if y in (20, 21):
                if x in (15, 16):
                    put_px(img, x, y, yellow[5] if (x == 15 and y == 20) else yellow[3])
                else:
                    put_px(img, x, y, cha[2] if x < 16 else cha[1])
                continue

            # Top plane of broad royal shoulders & capelet (y=12..14)
            if y <= 14:
                if x <= 12:
                    c = cha[7] if (y == 13 and x in (10, 11)) else cha[6]
                elif x <= 17:
                    c = cha[5]
                else:
                    c = cha[4] if x <= 19 else cha[3]
                put_px(img, x, y, c)
                continue

            # Sculpted tabard pleats & chest lighting
            if y >= 22:
                if x in (10, 11):
                    c = cha[6] if x == 11 else cha[5]
                elif x == 12:
                    c = cha[5]
                elif x == 13:
                    c = cha[3]
                elif x in (14, 15):
                    c = cha[5] if y < 27 else cha[6]
                elif x in (16, 17):
                    c = cha[4]
                elif x in (18, 19):
                    c = cha[2]
                else:
                    c = cha[1]
                # Decorative bronze border trim near hem
                if y == 27 and 11 <= x <= 19:
                    c = cha[6] if x <= 15 else cha[4]
                put_px(img, x, y, c)
            else:
                # Chest with embossed royal crest
                if (x in (14, 16) and y in (16, 17)) or (x == 15 and y in (15, 18)):
                    c = cha[6] if x <= 15 else cha[5]
                elif x == 15 and y in (16, 17):
                    c = cha[7]
                elif x <= 13:
                    c = cha[5]
                elif x <= 17:
                    c = cha[4]
                else:
                    c = cha[2]
                put_px(img, x, y, c)

    # Layer B of Scroll Arm: Bent left arm (viewer's right, x=21..28, y=13..21) clamping over the scroll
    arm_r_rows = [
        (13, 21, 24),
        (14, 21, 25),
        (15, 22, 26),
        (16, 23, 27),
        (17, 24, 28),
        (18, 24, 28),
        (19, 23, 27),
        (20, 22, 26),
        (21, 22, 25),
    ]
    for y, xl, xr in arm_r_rows:
        for x in range(xl, xr + 1):
            if x == xr or (y == 13 and x >= 22) or y == 21 or (y == 20 and x == 22):
                put_px(img, x, y, cha[0])
            elif y <= 15:
                put_px(img, x, y, cha[5] if x <= 23 else cha[4])
            elif y <= 18:
                put_px(img, x, y, cha[4] if x <= 25 else cha[2])
            else:
                put_px(img, x, y, cha[5] if (y == 19 and x == 23) else cha[2])

    # Layer C of Scroll: Thick front spiral rolled end facing top-front (x=19..24, y=14..19)
    for dy in range(6):
        y = 14 + dy
        xl, xr = (20, 23) if dy in (0, 5) else (19, 24)
        for x in range(xl, xr + 1):
            if x in (xl, xr) or dy in (0, 5):
                put_px(img, x, y, straw[0])
            else:
                put_px(img, x, y, straw[5] if (x + dy <= 23) else straw[4])
    # Distinct spiral coil inside the front face of the thick scroll
    put_px(img, 21, 16, straw[1])
    put_px(img, 22, 16, straw[0])
    put_px(img, 22, 17, straw[1])
    put_px(img, 21, 18, straw[2])

    # 6. Extended Right Arm (viewer's left) & Flared Handbell held out to the side (x=1..10, y=11..25)
    # Bronze arm extending horizontally to left (x=5..10, y=12..16)
    hline(img, 6, 10, 12, cha[0])
    hline(img, 6, 10, 13, cha[6])
    hline(img, 6, 10, 14, cha[4])
    hline(img, 6, 10, 15, cha[2])
    hline(img, 7, 10, 16, cha[0])

    # Handbell top finial peeking above fist (center x=5)
    put_px(img, 5, 10, yellow[0])
    put_px(img, 4, 11, yellow[0])
    put_px(img, 5, 11, yellow[5])
    put_px(img, 6, 11, yellow[0])
    put_px(img, 4, 12, yellow[0])
    put_px(img, 5, 12, yellow[4])
    put_px(img, 6, 12, yellow[0])

    # Herald's bronze fist gripping the bell handle (x=4..6, y=13..15)
    fill_rect(img, 4, 13, 6, 15, cha[0])
    put_px(img, 4, 13, cha[6])
    put_px(img, 5, 13, cha[6])
    put_px(img, 4, 14, cha[5])
    put_px(img, 5, 14, cha[4])
    put_px(img, 6, 14, cha[3])

    # Flared Handbell body (x=1..9, y=16..25, center x=5)
    bell_profile = [
        (16, 4, 6),  # neck
        (17, 3, 7),  # upper dome (top plane visible)
        (18, 3, 7),  # upper body
        (19, 3, 7),  # waist
        (20, 2, 8),  # flare start
        (21, 1, 9),  # wide flared skirt
        (22, 1, 9),  # wide flared lip
    ]
    for y, xl, xr in bell_profile:
        for x in range(xl, xr + 1):
            if x in (xl, xr):
                put_px(img, x, y, yellow[0])
            else:
                rel = (x - xl) / float(xr - xl)
                if y == 17:
                    # Bright top dome plane of the bell
                    c = yellow[5] if rel <= 0.5 else yellow[4]
                elif y == 22:
                    # Gleaming flared rim bevel
                    c = yellow[5] if rel <= 0.45 else (yellow[4] if rel <= 0.75 else yellow[2])
                else:
                    if rel <= 0.30:
                        c = yellow[5]
                    elif rel <= 0.55:
                        c = yellow[4]
                    elif rel <= 0.78:
                        c = yellow[3]
                    else:
                        c = yellow[1]
                put_px(img, x, y, c)

    # Elliptical dark hollow underside of flared bell mouth & hanging clapper ball
    put_px(img, 1, 23, yellow[0])
    put_px(img, 9, 23, yellow[0])
    hline(img, 2, 8, 23, yellow[1])
    hline(img, 2, 3, 24, yellow[0])
    hline(img, 7, 8, 24, yellow[0])
    # Clapper ball (x=4..6, y=23..25)
    put_px(img, 4, 24, yellow[0])
    put_px(img, 6, 24, yellow[0])
    put_px(img, 5, 23, yellow[4])
    put_px(img, 5, 24, yellow[5])
    hline(img, 4, 6, 25, yellow[0])

    # 7. Herald Head & 3/4 Top-Down Plumed Cap (x=9..20, y=2..12)
    # Sculpted bronze face (x=13..18, y=8..12)
    for y in range(8, 13):
        xl, xr = (14, 17) if y == 12 else (13, 18)
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 12:
                put_px(img, x, y, cha[0])
            elif y == 9 and x in (14, 17):
                put_px(img, x, y, cha[1])  # sculpted eyes
            elif x == 15 and y in (9, 10):
                put_px(img, x, y, cha[6])  # nose bridge highlight
            else:
                put_px(img, x, y, cha[5] if x <= 15 else cha[3])

    # Flat-topped royal herald beret showing top plane (x=11..20, y=4..8)
    cap_rows = [
        (4, 13, 18),
        (5, 11, 20),
        (6, 11, 20),
        (7, 11, 20),
        (8, 12, 19),
    ]
    for y, xl, xr in cap_rows:
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 4 or (y == 5 and x in (11, 12, 19, 20)):
                put_px(img, x, y, cha[0])
            elif y == 8:
                put_px(img, x, y, cha[0] if x in (12, 19) else cha[2])
            elif y == 7:
                put_px(img, x, y, cha[4] if x <= 15 else cha[2])
            else:
                # Clearly visible top plane of cap
                if x <= 14:
                    c = cha[7] if (x == 13 and y == 5) else cha[6]
                elif x <= 17:
                    c = cha[5]
                else:
                    c = cha[4]
                put_px(img, x, y, c)

    # Sweeping bronze feather plume on left side of herald cap (x=9..13, y=2..6)
    plume_px = [
        (10, 2, cha[0]), (11, 2, cha[0]), (12, 2, cha[0]),
        (9, 3, cha[0]), (10, 3, cha[7]), (11, 3, cha[7]), (12, 3, cha[5]), (13, 3, cha[0]),
        (9, 4, cha[0]), (10, 4, cha[6]), (11, 4, cha[6]), (12, 4, cha[4]),
        (10, 5, cha[0]), (11, 5, cha[5]), (12, 5, cha[6]),
        (11, 6, cha[0]),
    ]
    for px, py, pc in plume_px:
        put_px(img, px, py, pc)

    return img


def draw_ball_foot(img, cx, cy, glint_dx=-1):
    """Draws a 5x5 gleaming silver ball foot centered at (cx, cy)."""
    steel = PAL["steel"]
    cw = PAL["coolwhite"]
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            d2 = dx * dx + dy * dy
            if d2 > 5:
                continue
            if d2 >= 4:
                c = steel[0]
            elif dx == glint_dx and dy == -1:
                c = cw[5]
            elif dy == -1 or dx == glint_dx:
                c = steel[6]
            elif dx + dy <= 0:
                c = steel[4]
            elif dx == 1 and dy == 1:
                c = steel[1]
            else:
                c = steel[3]
            put_px(img, cx + dx, cy + dy, c)


def draw_golden_roll(img, x0, y0):
    """Draws a plump 9x8 baked golden roll with a toasted artisan score slash."""
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    row_spans = [
        (0, 2, 6),
        (1, 1, 7),
        (2, 0, 8),
        (3, 0, 8),
        (4, 0, 8),
        (5, 0, 8),
        (6, 1, 7),
        (7, 2, 6),
    ]
    for dy, dxl, dxr in row_spans:
        for dx in range(dxl, dxr + 1):
            x, y = x0 + dx, y0 + dy
            if dx in (dxl, dxr) or dy in (0, 7) or (dy in (1, 6) and dx in (1, 7)):
                # Keep soft shared toasted outline
                put_px(img, x, y, orange[0])
                continue

            dist = math.hypot((dx - 2.6), (dy - 2.1) * 1.15)
            if dist < 1.8:
                c = orange[5]
            elif dist < 3.2:
                c = orange[4]
            elif dist < 4.6:
                c = orange[3]
            elif dist < 5.7:
                c = orange[2]
            else:
                c = orange[1]
            put_px(img, x, y, c)

    # Artisan diagonal score crease revealing golden-butter soft crumb
    put_px(img, x0 + 3, y0 + 3, orange[2])
    put_px(img, x0 + 4, y0 + 2, orange[2])
    put_px(img, x0 + 3, y0 + 4, orange[5])
    put_px(img, x0 + 4, y0 + 3, yellow[4])
    put_px(img, x0 + 5, y0 + 2, orange[5])


def draw_banquet_roll_cover():
    """fa-banquet-roll-cover: 32x32 px half-cylinder silver bread keeper on 4 ball feet with 2 golden rolls."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    steel = PAL["steel"]
    cw = PAL["coolwhite"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadows beneath all 4 ball feet and main silver tray
    hline(img, 2, 6, 22, asphalt[1])
    hline(img, 2, 5, 21, asphalt[0])
    hline(img, 26, 30, 22, asphalt[1])
    hline(img, 27, 30, 21, asphalt[0])

    fill_rect(img, 6, 26, 26, 27, asphalt[0])
    hline(img, 5, 27, 28, asphalt[1])
    hline(img, 6, 10, 28, asphalt[0])
    hline(img, 22, 26, 28, asphalt[0])
    hline(img, 6, 9, 29, asphalt[1])
    hline(img, 23, 26, 29, asphalt[1])

    # 2. Rear two silver ball feet peeking cleanly at back-left and back-right corners
    draw_ball_foot(img, 3, 20, glint_dx=-1)
    draw_ball_foot(img, 28, 20, glint_dx=0)

    # 3. Open lower-front interior cavity & two plump golden rolls (x=4..27, y=12..20)
    fill_rect(img, 5, 12, 26, 14, steel[1])
    fill_rect(img, 5, 15, 26, 17, steel[2])
    fill_rect(img, 5, 18, 26, 20, steel[3])
    # Subtle reflected interior silver sheen on left wall
    vline(img, 6, 14, 19, steel[3])
    vline(img, 7, 17, 19, steel[4])

    # Two golden rolls side by side inside the open bread keeper
    draw_golden_roll(img, 7, 13)
    draw_golden_roll(img, 16, 13)

    # 4. Arched half-cylinder side end-walls along the open section (y=12..20)
    for y in range(12, 21):
        # Left arched end-wall (x=4..5, with track groove)
        put_px(img, 4, y, steel[0])
        put_px(img, 5, y, cw[4] if y <= 16 else steel[6])
        if y in (18, 19):
            put_px(img, 6, y, steel[1])  # curved roll-track guide channel
        # Right arched end-wall (x=26..27)
        put_px(img, 26, y, steel[3] if y <= 16 else steel[2])
        put_px(img, 27, y, steel[0])
        if y in (18, 19):
            put_px(img, 25, y, steel[1])

    # 5. Half-cylinder curved silver cover rolled halfway back (y=3..12, arched dome taper)
    hline(img, 7, 24, 3, steel[0])

    # y=4: upper back curvature of half-cylinder
    put_px(img, 6, 4, steel[0])
    hline(img, 7, 18, 4, steel[4])
    hline(img, 19, 24, 4, steel[3])
    put_px(img, 25, 4, steel[0])

    # y=5..7: top cylindrical sheen & bright top-left specular band
    for y in (5, 6, 7):
        put_px(img, 5, y, steel[0])
        put_px(img, 26, y, steel[0])
        put_px(img, 6, y, cw[4] if y in (6, 7) else steel[6])
        put_px(img, 25, y, steel[3])
        for x in range(7, 25):
            if y == 5:
                c = cw[4] if x <= 16 else (steel[6] if x <= 21 else steel[5])
            elif y == 6:
                c = cw[5] if x <= 16 else (cw[4] if x <= 21 else steel[6])
            else:
                c = cw[4] if x <= 13 else (steel[6] if x <= 19 else steel[5])
            put_px(img, x, y, c)

    # y=8..10: forward-curving roll-top hood with subtle tambour seam at y=8
    for y in (8, 9, 10):
        put_px(img, 4, y, steel[0])
        put_px(img, 27, y, steel[0])
        put_px(img, 5, y, steel[6] if y < 10 else steel[5])
        put_px(img, 26, y, steel[3] if y == 8 else steel[2])
        for x in range(6, 26):
            if y == 8:
                c = steel[4] if x <= 16 else steel[3]
            elif y == 9:
                c = steel[5] if x <= 15 else (steel[4] if x <= 21 else steel[3])
            else:
                c = steel[4] if x <= 15 else (steel[3] if x <= 21 else steel[2])
            put_px(img, x, y, c)

    # y=11..12: raised silver lip molding at the halfway-open edge & dark overhang seam
    put_px(img, 4, 11, steel[0])
    put_px(img, 5, 11, steel[6])
    hline(img, 6, 13, 11, cw[5])
    hline(img, 14, 20, 11, steel[6])
    hline(img, 21, 25, 11, steel[5])
    put_px(img, 26, 11, steel[3])
    put_px(img, 27, 11, steel[0])

    put_px(img, 4, 12, steel[0])
    put_px(img, 5, 12, steel[5])
    hline(img, 6, 25, 12, steel[0])
    put_px(img, 26, 12, steel[3])
    put_px(img, 27, 12, steel[0])

    # Small sculpted silver roll-handle knob centered on the half-open cover lip (x=14..17, y=9..10)
    put_px(img, 14, 9, steel[0])
    put_px(img, 15, 9, cw[5])
    put_px(img, 16, 9, steel[6])
    put_px(img, 17, 9, steel[0])
    put_px(img, 14, 10, steel[0])
    put_px(img, 15, 10, steel[6])
    put_px(img, 16, 10, steel[4])
    put_px(img, 17, 10, steel[0])
    put_px(img, 18, 10, steel[1])

    # 6. Front silver tray rim & basin apron below the rolls (x=4..27, y=20..24)
    put_px(img, 4, 20, steel[0])
    put_px(img, 5, 20, steel[5])
    hline(img, 6, 25, 20, steel[0])
    put_px(img, 26, 20, steel[2])
    put_px(img, 27, 20, steel[0])

    for y in (21, 22, 23):
        put_px(img, 4, y, steel[0])
        put_px(img, 27, y, steel[0])
        for x in range(5, 27):
            if y == 21:
                c = cw[5] if x <= 15 else (cw[4] if x <= 20 else steel[5])
            elif y == 22:
                c = steel[6] if x <= 12 else (steel[5] if x <= 19 else (steel[4] if x <= 23 else steel[3]))
            else:
                c = steel[4] if x <= 12 else (steel[3] if x <= 20 else steel[2])
            put_px(img, x, y, c)

    hline(img, 5, 26, 24, steel[0])

    # 7. Front two silver ball feet under front-left and front-right tray corners
    draw_ball_foot(img, 7, 26, glint_dx=-1)
    draw_ball_foot(img, 24, 26, glint_dx=-1)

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
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-court-kneehole-desk", (48, 32), draw_kneehole_desk()),
        ("fa-royal-handbell-statue", (32, 48), draw_handbell_statue()),
        ("fa-banquet-roll-cover", (32, 32), draw_banquet_roll_cover()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()