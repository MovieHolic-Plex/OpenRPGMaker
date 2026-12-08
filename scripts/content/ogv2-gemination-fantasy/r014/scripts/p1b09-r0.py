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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((int(x), int(y)), color)


def rect(img, x0, y0, x1, y1, color):
    for yy in range(int(y0), int(y1) + 1):
        for xx in range(int(x0), int(x1) + 1):
            px(img, xx, yy, color)


def hline(img, x0, x1, y, color):
    for xx in range(int(x0), int(x1) + 1):
        px(img, xx, y, color)


def vline(img, x, y0, y1, color):
    for yy in range(int(y0), int(y1) + 1):
        px(img, x, yy, color)


def line(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.line([(int(x0), int(y0)), (int(x1), int(y1))], fill=color)


def poly(img, pts, fill_color, outline_color=None):
    draw = ImageDraw.Draw(img)
    ipts = [(int(x), int(y)) for x, y in pts]
    draw.polygon(ipts, fill=fill_color, outline=outline_color)


def draw_signal_flag_locker():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    nv = PAL["navy"]
    br = PAL["yellow"]
    sh = PAL["asphalt"]

    # Soft opaque floor contact shadow (offset slightly down-right)
    rect(img, 5, 45, 28, 46, sh[1])
    hline(img, 6, 27, 47, sh[1])
    rect(img, 6, 45, 27, 46, sh[0])

    # --- Flat brass-edged top plane (y=1..13, 28.9% of object height) ---
    # Outer brass outline
    rect(img, 3, 1, 28, 13, br[0])

    # Mitered brass top rim around flat navy top
    rect(img, 4, 2, 27, 11, br[3])
    hline(img, 4, 18, 2, br[5])
    hline(img, 19, 26, 2, br[4])
    hline(img, 4, 16, 3, br[4])
    vline(img, 4, 2, 10, br[5])
    vline(img, 5, 3, 10, br[4])
    vline(img, 26, 3, 10, br[3])
    vline(img, 27, 2, 11, br[2])
    hline(img, 5, 25, 10, br[3])
    hline(img, 4, 21, 11, br[5])
    hline(img, 22, 26, 11, br[4])

    # Corner brass rivets on top frame
    for rx, ry in [(5, 2), (26, 2), (5, 10), (26, 10)]:
        px(img, rx, ry, br[2])

    # Recessed flat navy top panel (x=6..25, y=4..9)
    rect(img, 6, 4, 25, 9, nv[3])
    hline(img, 6, 25, 4, nv[1])
    vline(img, 6, 4, 9, nv[1])
    for yy in range(5, 10):
        for xx in range(7, 25):
            d = (xx - 7) + (yy - 5) * 2
            if d < 5:
                c = nv[5] if (yy == 5 and xx < 11) else nv[4]
            elif d < 14:
                c = nv[3]
            else:
                c = nv[2]
            px(img, xx, yy, c)
    # Subtle wood/panel grain on flat top
    hline(img, 9, 16, 6, nv[4])
    hline(img, 14, 22, 8, nv[2])

    # Front brass edge thickness (y=12) + bottom outline (y=13)
    hline(img, 4, 17, 12, br[3])
    hline(img, 18, 25, 12, br[2])
    px(img, 26, 12, br[1])
    px(img, 27, 12, br[1])
    for sx in (6, 15, 25):
        px(img, sx, 12, br[1])

    # --- Narrow navy locker front body (x=4..27, y=14..46) ---
    rect(img, 4, 14, 27, 44, nv[0])

    # Left & right vertical cabinet stiles
    for yy in range(14, 45):
        top_shadow = yy == 14
        px(img, 5, yy, nv[2] if top_shadow else (nv[4] if yy < 30 else nv[3]))
        px(img, 6, yy, nv[1] if top_shadow else nv[3])
        px(img, 25, yy, nv[1] if top_shadow else nv[2])
        px(img, 26, yy, nv[0] if top_shadow else nv[1])

    # Sturdy corner feet (y=45..46) with recessed kickspace
    rect(img, 4, 45, 9, 46, nv[0])
    rect(img, 5, 45, 8, 45, nv[2])
    px(img, 5, 45, nv[3])
    rect(img, 22, 45, 27, 46, nv[0])
    rect(img, 23, 45, 26, 45, nv[1])
    hline(img, 10, 21, 44, nv[0])

    # Horizontal shelf dividers between the 4 open cubbies
    for sy in (20, 28, 36, 43):
        hline(img, 6, 17, sy, nv[4])
        hline(img, 18, 25, sy, nv[3])
        if sy < 43:
            hline(img, 6, 17, sy + 1, nv[2])
            hline(img, 18, 25, sy + 1, nv[1])
            # Tiny brass index plate centered on each shelf
            px(img, 14, sy, br[4])
            px(img, 15, sy, br[5])
            px(img, 16, sy, br[3])
            px(img, 17, sy, br[2])

    # --- Four open front cubbies packed with folded flags ---
    # Each cubby is x=7..24 (18px wide), height 6px (y0..y0+5), except cubby 4 y=38..42 (5px) + y=38 recess
    # Let's make cubby 4 full 6px by putting bottom rail at y=44!
    hline(img, 6, 17, 43, nv[0])
    hline(img, 6, 17, 44, nv[3])
    hline(img, 18, 25, 44, nv[2])
    hline(img, 10, 21, 45, sh[0])
    px(img, 14, 44, br[4])
    px(img, 15, 44, br[3])
    px(img, 16, 44, br[3])
    px(img, 17, 44, br[2])

    cubbies = [
        (14, "red_right"),
        (22, "yellow_left"),
        (30, "green_diag"),
        (38, "blue_diag"),
    ]

    rd = PAL["red"]
    yl = PAL["yellow"]
    gr = PAL["green"]
    bl = PAL["blue"]
    wh = PAL["white"]
    cr = PAL["cream"]

    for y0, mode in cubbies:
        # Deep 3/4 cubby recess shadow (ceiling + left/right interior)
        rect(img, 7, y0, 24, y0 + 5, nv[0])
        vline(img, 8, y0 + 1, y0 + 5, nv[1])

        for dy in range(1, 6):
            yy = y0 + dy
            x_start = 9 if dy == 1 else 8
            x_end = 22 if dy == 1 else 23
            for xx in range(x_start, x_end + 1):
                dx = xx - 8  # 0..15 across visible folded bundle

                # Folded cloth shading index:
                # dy=1 receding top inside cubby; dy=2 bright top-front fold ridge;
                # dy=3 plump upper layer; dy=4 fold crease; dy=5 lower tucked fold
                if dy == 1:
                    tone = 3
                elif dy == 2:
                    tone = 4
                elif dy == 3:
                    tone = 3
                elif dy == 4:
                    tone = 2
                else:
                    tone = 2 if dx < 9 else 1

                if dx == 0 or (dx == 15 and dy >= 3):
                    tone = max(1, tone - 1)

                if mode == "red_right":
                    # Bold crimson wedge pointing right across crisp folded white cloth
                    wedge_limit = [0, 8, 10, 12, 9, 6][dy]
                    if dx <= wedge_limit:
                        sh_idx = min(5, tone + (1 if (dy == 2 and dx in (3, 4, 5, 6)) else 0))
                        if dx == wedge_limit and dy >= 3:
                            sh_idx = max(1, sh_idx - 1)
                        c = rd[sh_idx]
                    else:
                        w_idx = min(6, tone + 2)
                        if dx == wedge_limit + 1:
                            w_idx = max(2, w_idx - 1)
                        c = wh[w_idx]

                elif mode == "yellow_left":
                    # Bold canary-yellow wedge pointing left over dark charcoal/white nautical fold
                    wedge_start = [0, 7, 5, 3, 6, 9][dy]
                    if dx >= wedge_start:
                        sh_idx = min(5, tone + (1 if (dy == 2 and dx < 12) else 0))
                        if dx == wedge_start:
                            sh_idx = min(5, sh_idx + 1)
                        c = yl[sh_idx]
                    elif dx == wedge_start - 1:
                        c = wh[min(6, tone + 2)]
                    else:
                        c = sh[min(4, tone)]

                elif mode == "green_diag":
                    # Bold emerald-green wedge sweeping diagonally across folded cream cloth
                    wedge_limit = [0, 5, 7, 10, 12, 14][dy]
                    if dx <= wedge_limit:
                        sh_idx = min(5, tone + (1 if (dy == 2 and dx in (2, 3, 4)) else 0))
                        if dx == wedge_limit:
                            sh_idx = max(1, sh_idx - 1)
                        c = gr[sh_idx]
                    else:
                        c_idx = min(6, tone + 2)
                        c = cr[c_idx]

                else:  # "blue_diag"
                    # Bold royal/sky blue wedge sweeping from right/top over crisp white fold
                    wedge_start = [0, 9, 7, 5, 3, 2][dy]
                    if dx >= wedge_start:
                        sh_idx = min(5, tone + (1 if (dy == 2 and dx in (8, 9, 10, 11)) else 0))
                        if dx == wedge_start and dy >= 3:
                            sh_idx = max(1, sh_idx - 1)
                        c = bl[sh_idx]
                    else:
                        w_idx = min(6, tone + 2)
                        c = wh[w_idx]

                px(img, xx, yy, c)

    return img


def draw_lime_crate():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    so = PAL["soil"]
    cr = PAL["cream"]
    st = PAL["steel"]
    fo = PAL["foliage"]
    gr = PAL["green"]
    wd = PAL["wood"]
    sw = PAL["straw"]
    sh = PAL["asphalt"]

    # Soft opaque ground contact shadow
    hline(img, 3, 29, 29, sh[1])
    hline(img, 4, 28, 28, sh[0])
    hline(img, 4, 8, 30, sh[1])
    hline(img, 24, 28, 30, sh[1])
    hline(img, 4, 27, 29, sh[0])

    # --- Back & side crate rim in 3/4 view (y=8..15, x=2..29) ---
    rect(img, 2, 8, 29, 15, so[0])
    # Back top board rim
    hline(img, 3, 20, 9, cr[3])
    hline(img, 21, 28, 9, so[5])
    hline(img, 4, 27, 10, so[3])
    # Left & right top side rims going forward to y=15
    for yy in range(9, 15):
        px(img, 3, yy, cr[4] if yy < 13 else cr[3])
        px(img, 4, yy, so[5])
        px(img, 27, yy, so[4])
        px(img, 28, yy, so[3])

    # Dark interior bed under mounded limes
    rect(img, 5, 10, 26, 15, fo[0])

    # --- Mound of bright green limes rising above the crate (y=2..15) ---
    def draw_lime(cx, cy, rx, ry, specular=False):
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for yy in range(y0, y1 + 1):
            for xx in range(x0, x1 + 1):
                nx = (xx - cx) / rx
                ny = (yy - cy) / ry
                # Slight citrus taper along horizontal ends
                d2 = nx * nx + ny * ny * (1.0 + 0.12 * abs(nx))
                if d2 <= 1.05:
                    if d2 > 0.74:
                        # Material outline: dark foliage[0] on upper/outer silhouette, foliage[1] in lower crevice
                        c = fo[0] if (ny < 0.2 or xx <= 5 or xx >= 26 or yy <= 4) else fo[1]
                    else:
                        # Top-left lighting vector
                        lit = -0.65 * nx - 0.75 * ny
                        if lit > 0.42:
                            c = fo[6]
                        elif lit > 0.08:
                            c = fo[5]
                        elif lit > -0.25:
                            c = fo[4]
                        elif lit > -0.52:
                            c = fo[3]
                        else:
                            c = fo[2]
                    px(img, xx, yy, c)
        if specular:
            px(img, round(cx - rx * 0.35), round(cy - ry * 0.35), sw[5])

    limes = [
        # Back high crown
        (13.0, 5.2, 3.3, 2.6, False),
        (18.2, 5.4, 3.4, 2.6, True),
        (9.0, 7.0, 3.1, 2.4, False),
        (22.5, 7.2, 3.1, 2.4, False),
        # Mid mound layer
        (6.5, 9.4, 2.9, 2.3, False),
        (11.2, 8.3, 3.4, 2.6, True),
        (16.0, 8.0, 3.5, 2.7, True),
        (20.6, 8.8, 3.3, 2.5, False),
        (24.8, 9.6, 2.9, 2.3, False),
        # Front mound layer resting against crate front rim
        (6.8, 12.2, 3.0, 2.4, False),
        (11.4, 11.8, 3.4, 2.6, True),
        (16.2, 12.2, 3.5, 2.6, True),
        (20.8, 12.0, 3.3, 2.5, True),
        (24.8, 12.3, 2.8, 2.3, False),
    ]
    for cx, cy, rx, ry, spec in limes:
        draw_lime(cx, cy, rx, ry, spec)

    # --- Low slatted crate front face (y=15..28, x=2..29) ---
    # Outer silhouette including short corner skid feet at y=28
    rect(img, 2, 15, 29, 27, so[0])
    rect(img, 2, 27, 7, 28, so[0])
    rect(img, 24, 27, 29, 28, so[0])

    # Upper sun-bleached front board (y=15..21)
    for yy in range(15, 22):
        for xx in range(3, 29):
            if yy == 15:
                c = cr[4] if xx < 19 else cr[3]
            elif yy == 21:
                c = so[3] if xx < 20 else so[2]
            else:
                # Sun-bleached wood grain shading left-top to right-bottom
                if xx < 11:
                    c = cr[3] if (yy in (16, 18)) else so[5]
                elif xx < 21:
                    c = so[5] if (yy % 2 == 0) else cr[3]
                else:
                    c = so[4] if (yy >= 19 or xx > 25) else so[5]
            px(img, xx, yy, c)

    # Subtle bleached grain streaks on upper front board
    hline(img, 5, 9, 16, cr[4])
    hline(img, 21, 25, 17, cr[3])
    hline(img, 6, 10, 20, so[4])

    # Vertical corner post seam accents & iron nails
    for yy in range(16, 27):
        if yy != 22:
            px(img, 3, yy, cr[3] if yy < 21 else so[5])
            px(img, 28, yy, so[2])
    for nx, ny in [(4, 17), (4, 20), (27, 17), (27, 20), (4, 25), (27, 25)]:
        px(img, nx, ny, st[1])
        px(img, nx, ny - 1, st[4])

    # Let two front limes swell 1px naturally over the back of the front board top edge
    hline(img, 10, 12, 15, fo[3])
    hline(img, 15, 17, 15, fo[3])
    px(img, 11, 15, fo[4])
    px(img, 16, 15, fo[4])

    # --- Deep handhold cut into the sun-bleached front board (x=11..20, y=17..20) ---
    # Upper dark board thickness & deep recessed interior shadow
    hline(img, 12, 19, 17, so[0])
    hline(img, 11, 20, 18, so[0])
    hline(img, 12, 19, 19, so[0])
    px(img, 11, 17, so[2])
    px(img, 20, 17, so[2])
    # Glimpse of dark shaded limes deep inside the handhold slot
    hline(img, 13, 18, 18, fo[0])
    px(img, 14, 18, fo[1])
    px(img, 17, 18, fo[1])
    # Sunlit bottom inner bevel of the deep handhold cutout
    hline(img, 12, 18, 20, cr[4])
    px(img, 19, 20, cr[3])
    px(img, 11, 19, so[3])
    px(img, 20, 19, cr[3])

    # --- Horizontal slat gap (y=22) showing dark green limes peeking between boards ---
    hline(img, 3, 28, 22, so[0])
    px(img, 3, 22, so[3])
    px(img, 4, 22, so[2])
    px(img, 27, 22, so[1])
    px(img, 28, 22, so[1])
    for gx in (8, 9, 14, 15, 21, 22):
        px(img, gx, 22, fo[1] if gx % 2 == 0 else fo[2])

    # --- Lower slatted front board (y=23..26) + corner feet (y=27) ---
    for yy in range(23, 27):
        for xx in range(3, 29):
            if yy == 23:
                c = cr[3] if xx < 18 else so[5]
            elif yy == 26:
                c = so[3] if xx < 19 else so[2]
            else:
                if xx < 14:
                    c = so[5] if yy == 24 else so[4]
                elif xx < 23:
                    c = so[4] if yy == 25 else so[5]
                else:
                    c = so[3] if xx > 26 else so[4]
            px(img, xx, yy, c)
    hline(img, 6, 12, 24, cr[3])
    # Corner skid feet faces at y=27
    hline(img, 3, 6, 27, so[3])
    hline(img, 25, 28, 27, so[2])

    # --- One leafy twig across the fruit ---
    # Soft 1px contact shadow of twig & leaves on the lime mound
    for sx, sy in [
        (9, 7), (10, 7), (11, 8), (12, 8), (13, 8), (14, 9), (15, 9),
        (16, 10), (17, 11), (18, 12), (19, 12), (20, 12), (21, 11), (22, 11),
    ]:
        px(img, sx, sy, fo[1])

    # Leaf 1 (pointing upper-left across crown, x=9..15, y=3..7)
    leaf1 = {
        (10, 3): gr[0], (11, 3): gr[0], (12, 3): gr[0],
        (9, 4): gr[0], (10, 4): gr[4], (11, 4): gr[5], (12, 4): gr[4], (13, 4): gr[0],
        (9, 5): gr[0], (10, 5): gr[3], (11, 5): gr[4], (12, 5): gr[3], (13, 5): gr[2], (14, 5): gr[0],
        (10, 6): gr[0], (11, 6): gr[1], (12, 6): gr[2], (13, 6): gr[3], (14, 6): gr[0],
        (12, 7): gr[0], (13, 7): gr[0],
    }
    for (lx, ly), col in leaf1.items():
        px(img, lx, ly, col)

    # Leaf 2 (pointing forward-right across mound, x=16..22, y=8..12)
    leaf2 = {
        (17, 8): gr[0], (18, 8): gr[0], (19, 8): gr[0],
        (16, 9): gr[0], (17, 9): gr[4], (18, 9): gr[5], (19, 9): gr[4], (20, 9): gr[3], (21, 9): gr[0],
        (16, 10): gr[0], (17, 10): gr[2], (18, 10): gr[3], (19, 10): gr[4], (20, 10): gr[3], (21, 10): gr[2], (22, 10): gr[0],
        (17, 11): gr[0], (18, 11): gr[1], (19, 11): gr[2], (20, 11): gr[1], (21, 11): gr[0],
    }
    for (lx, ly), col in leaf2.items():
        px(img, lx, ly, col)

    # Woody brown twig laid diagonally across the limes
    twig_pts = [
        (7, 6, wd[0]), (8, 6, wd[4]), (9, 7, wd[3]),
        (13, 7, wd[4]), (14, 8, wd[4]), (15, 8, wd[3]),
        (16, 8, wd[4]), (17, 8, wd[3]), (22, 9, wd[3]), (23, 9, wd[0]),
        (8, 7, wd[0]), (14, 9, wd[0]), (15, 9, wd[0]),
    ]
    for tx, ty, col in twig_pts:
        px(img, tx, ty, col)

    return img


def draw_hammock_bed():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wd = PAL["wood"]
    rd = PAL["red"]
    cr = PAL["cream"]
    wh = PAL["white"]
    br = PAL["yellow"]
    sh = PAL["asphalt"]

    # --- Soft opaque floor contact shadow ---
    rect(img, 4, 27, 12, 29, sh[1])
    rect(img, 5, 28, 11, 29, sh[0])
    hline(img, 5, 11, 30, sh[1])

    rect(img, 35, 27, 43, 29, sh[1])
    rect(img, 36, 28, 42, 29, sh[0])
    hline(img, 36, 42, 30, sh[1])

    rect(img, 11, 27, 36, 29, sh[1])
    hline(img, 12, 35, 28, sh[0])

    # --- Back structural elements of the freestanding oak cradle ---
    # Back longitudinal oak stretcher rail (y=20..22, partially shaded behind hammock)
    rect(img, 9, 20, 38, 22, wd[0])
    hline(img, 10, 37, 21, wd[2])

    # Left & right transverse oak stabilizer feet extending back-to-front (y=19..28)
    for fx0 in (5, 37):
        is_right = fx0 > 20
        rect(img, fx0, 19, fx0 + 5, 28, wd[0])
        # Visible 3/4 top plane of the foot skid (y=20..25)
        for yy in range(20, 26):
            px(img, fx0 + 1, yy, wd[5] if not is_right else wd[4])
            px(img, fx0 + 2, yy, wd[6] if (not is_right and yy < 24) else wd[5])
            px(img, fx0 + 3, yy, wd[5] if not is_right else wd[4])
            px(img, fx0 + 4, yy, wd[3])
        # Chunky front block face of the foot (y=26..27)
        hline(img, fx0 + 1, fx0 + 4, 26, wd[4] if not is_right else wd[3])
        hline(img, fx0 + 1, fx0 + 4, 27, wd[2])

    # Back upswept oak arms (left: x=2..9, y=2..20; right: x=38..45, y=2..20)
    for yy in range(2, 21):
        t = (yy - 2) / 18.0
        # Left back arm sweeps inward from x=2..5 at y=2 to x=6..9 at y=20
        lx = int(round(2.0 + 4.0 * (t ** 1.15)))
        px(img, lx, yy, wd[0])
        px(img, lx + 1, yy, wd[5] if yy < 12 else wd[4])
        px(img, lx + 2, yy, wd[4] if yy < 12 else wd[3])
        px(img, lx + 3, yy, wd[0])

        # Right back arm sweeps inward from x=42..45 at y=2 to x=38..41 at y=20
        rx = int(round(42.0 - 4.0 * (t ** 1.15)))
        px(img, rx, yy, wd[0])
        px(img, rx + 1, yy, wd[4] if yy < 10 else wd[3])
        px(img, rx + 2, yy, wd[3] if yy < 10 else wd[2])
        px(img, rx + 3, yy, wd[0])

    # 3/4 Oak top spreader crossbars connecting back upswept post (y=2) to front upswept post (y=8)
    # Left spreader top cap (x=1..5, y=2..8)
    rect(img, 1, 2, 5, 8, wd[0])
    rect(img, 2, 3, 4, 7, wd[5])
    vline(img, 2, 3, 6, wd[6])
    vline(img, 4, 4, 7, wd[4])

    # Right spreader top cap (x=42..46, y=2..8)
    rect(img, 42, 2, 46, 8, wd[0])
    rect(img, 43, 3, 45, 7, wd[4])
    vline(img, 43, 3, 6, wd[5])
    vline(img, 45, 4, 7, wd[3])

    # Brass hitch rings on inner side of both oak spreader bars
    px(img, 5, 4, br[4])
    px(img, 5, 7, br[5])
    px(img, 42, 4, br[3])
    px(img, 42, 7, br[4])

    # --- Rope suspension clews fanning from oak spreaders to hammock ends ---
    # Back/upper suspension cords
    line(img, 5, 4, 9, 6, cr[0])
    line(img, 6, 5, 9, 7, cr[4])
    line(img, 6, 6, 9, 9, cr[3])

    line(img, 42, 4, 38, 6, cr[0])
    line(img, 41, 5, 38, 7, cr[3])
    line(img, 41, 6, 38, 9, cr[2])

    # --- Sagging red-striped canvas hammock: concave top sleeping plane ---
    def hammock_curves(xx):
        u = (xx - 23.5) / 14.5
        sag = max(0.0, 1.0 - u * u)
        yb = int(round(6.0 + 4.0 * sag))
        yf = int(round(11.0 + 6.5 * sag))
        ybot = int(round(13.0 + 9.5 * sag))
        return u, yb, yf, ybot

    for xx in range(9, 39):
        u, yb, yf, _ = hammock_curves(xx)
        span = max(1, yf - yb)
        for yy in range(yb, yf + 1):
            v = (yy - yb) / float(span)
            # Determine stripe (3 bold red stripes alternating with 2 canvas stripes)
            is_red = (v < 0.24) or (0.42 <= v < 0.64) or (v >= 0.82)

            if yy == yb:
                px(img, xx, yy, rd[0] if is_red else cr[0])
                continue

            # Concave 3/4 shading: slightly shaded near back wall, brighter climbing forward, darker on right end
            base_tone = 3
            if v < 0.22:
                base_tone = 2
            elif v > 0.58:
                base_tone = 4
            if u > 0.38:
                base_tone -= 1
            elif u < -0.25 and v > 0.45:
                base_tone += 1

            if is_red:
                px(img, xx, yy, rd[max(1, min(5, base_tone))])
            else:
                px(img, xx, yy, cr[max(1, min(5, base_tone))])

    # Gathered canvas end collars at x=9 and x=38
    vline(img, 9, 6, 12, cr[0])
    vline(img, 10, 7, 12, cr[4])
    vline(img, 38, 6, 12, cr[0])
    vline(img, 37, 7, 12, cr[3])

    # --- Plump Ivory Pillow nestled at head end, showing above the curved front edge ---
    # Contact shadow of pillow onto striped hammock interior
    for yy in range(9, 16):
        px(img, 20, yy, rd[1] if (yy % 3 != 0) else cr[1])
        px(img, 19, yy + 1, rd[1])

    # Tilted plump pillow body (x=10..19, rising up to y=5..6, bottom tucked behind y_front)
    pillow_rows = [
        (6, 10, 15),
        (7, 10, 18),
        (8, 10, 19),
        (9, 10, 19),
        (10, 10, 19),
        (11, 10, 19),
        (12, 11, 19),
        (13, 12, 19),
        (14, 13, 18),
        (15, 14, 18),
    ]
    for yy, x0, x1 in pillow_rows:
        for xx in range(x0, x1 + 1):
            is_border = (
                xx == x0
                or xx == x1
                or (yy == 6 and xx <= 15)
                or (yy == 7 and xx >= 16)
                or (yy == 8 and xx == 19)
            )
            if is_border:
                c = wh[0]
            else:
                # Plump 3D ivory pillow volume (top-left lit)
                d = (xx - 11) * 0.6 + (yy - 7) * 0.9
                if d < 2.4:
                    c = wh[6]
                elif d < 4.5:
                    c = cr[6] if (xx + yy) % 2 == 0 else wh[5]
                elif d < 6.5:
                    c = wh[4]
                else:
                    c = wh[3]
            px(img, xx, yy, c)
    # Soft pillow corner pinch & crease detail
    px(img, 10, 5, wh[0])
    px(img, 11, 5, wh[0])
    px(img, 11, 6, wh[6])
    px(img, 15, 11, wh[3])
    px(img, 16, 11, wh[3])

    # --- Hammock curved front edge & rounded red-striped front drape/belly ---
    for xx in range(9, 39):
        u, _, yf, ybot = hammock_curves(xx)

        # Bright rolled canvas curved front edge (cleanly overlapping lower tuck of ivory pillow)
        if u < -0.1:
            rim_col = cr[5]
        elif u < 0.45:
            rim_col = cr[4]
        else:
            rim_col = cr[3]
        px(img, xx, yf, rim_col)
        if yf - 1 >= 7 and (xx < 11 or xx > 19):
            # Subtle inner welt shadow just inside rolled edge where pillow doesn't cover
            pass

        # Front hanging belly below curved front edge (yf+1 .. ybot)
        fspan = max(1, ybot - yf)
        for yy in range(yf + 1, ybot + 1):
            fv = (yy - yf) / float(fspan)
            is_red_front = (fv < 0.48) or (fv >= 0.72)
            if yy == ybot:
                px(img, xx, yy, rd[0] if is_red_front else cr[0])
                continue

            # Cylindrical belly shading: lit below rim on left, darker toward belly bottom & right
            sh_tone = 3 if fv < 0.45 else (2 if fv < 0.78 else 1)
            if u < -0.15 and fv < 0.5:
                sh_tone += 1
            elif u > 0.35:
                sh_tone -= 1

            if is_red_front:
                px(img, xx, yy, rd[max(1, min(4, sh_tone))])
            else:
                px(img, xx, yy, cr[max(1, min(4, sh_tone))])

    # Front suspension cords connecting oak front spreader corners to curved front edge
    line(img, 4, 8, 9, 11, cr[0])
    line(img, 5, 8, 9, 10, cr[5])
    line(img, 43, 8, 38, 11, cr[0])
    line(img, 42, 8, 38, 10, cr[3])

    # --- Foreground oak cradle stretcher & front upswept oak arms ---
    # Front longitudinal oak stretcher beam (x=9..38, y=24..27) right below sagging belly
    rect(img, 9, 24, 38, 27, wd[0])
    for xx in range(10, 38):
        # Cast shadow from lowest belly of hammock onto center of oak top plane
        in_belly_shadow = 18 <= xx <= 29
        px(img, xx, 25, wd[3] if in_belly_shadow else (wd[5] if xx < 24 else wd[4]))
        px(img, xx, 26, wd[2] if (in_belly_shadow or xx > 28) else wd[3])
    hline(img, 11, 17, 24, wd[0])

    # Left & right foreground upswept oak arms (sweeping from y=7..8 down into front feet y=25)
    for yy in range(7, 26):
        t = (yy - 7) / 18.0
        # Left front upswept oak timber
        lx = int(round(1.0 + 4.0 * (t ** 1.1)))
        px(img, lx, yy, wd[0])
        px(img, lx + 1, yy, wd[6] if yy < 15 else wd[5])
        px(img, lx + 2, yy, wd[5] if yy < 16 else wd[4])
        px(img, lx + 3, yy, wd[3])
        px(img, lx + 4, yy, wd[0])

        # Right front upswept oak timber
        rx = int(round(42.0 - 4.0 * (t ** 1.1)))
        px(img, rx, yy, wd[0])
        px(img, rx + 1, yy, wd[5] if yy < 13 else wd[4])
        px(img, rx + 2, yy, wd[4] if yy < 13 else wd[3])
        px(img, rx + 3, yy, wd[2])
        px(img, rx + 4, yy, wd[0])

    # Clean top bevel caps on front post tips & wooden mortise pegs at base joints
    hline(img, 2, 4, 7, wd[6])
    hline(img, 43, 45, 7, wd[5])
    px(img, 7, 25, wd[6])
    px(img, 8, 25, wd[2])
    px(img, 39, 25, wd[5])
    px(img, 40, 25, wd[2])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for yy in range(h):
        for xx in range(w):
            r, g, b, a = img.getpixel((xx, yy))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({xx}, {yy})")
            if a == 255:
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"{sprite_id}: pure black #000000 forbidden at ({xx}, {yy})")
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({xx}, {yy}) not in palette"
                    )


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    random.seed(16034)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-signal-flag-locker", (32, 48), draw_signal_flag_locker()),
        ("fa-lime-crate", (32, 32), draw_lime_crate()),
        ("fa-hammock-bed", (48, 32), draw_hammock_bed()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()