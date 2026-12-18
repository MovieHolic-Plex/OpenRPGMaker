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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def set_px(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def draw_moon_lute():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    asphalt = PAL["asphalt"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    kawara = PAL["kawara"]
    maple = PAL["maple"]

    # 1. Soft opaque contact shadow on floor (shifted slightly down-right)
    for y in range(41, 47):
        for x in range(4, 29):
            dx = (x - 16.0) / 11.8
            dy = (y - 43.7) / 2.6
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                set_px(px, w, h, x, y, ink[0] if d2 < 0.62 else asphalt[0])

    # 2. Cradle elliptical floor base (3/4 top plane + 2px front plinth)
    base_top = set()
    for y in range(39, 44):
        for x in range(7, 25):
            dx = (x - 15.5) / 8.5
            dy = (y - 41.2) / 2.2
            if dx * dx + dy * dy <= 1.0:
                base_top.add((x, y))

    base_all = set(base_top)
    for x, y in list(base_top):
        base_all.add((x, y + 1))
        base_all.add((x, y + 2))

    for x, y in base_all:
        is_border = any(
            (x + nx, y + ny) not in base_all
            for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            set_px(px, w, h, x, y, kawara[0])
        elif (x, y) in base_top:
            if x < 13:
                set_px(px, w, h, x, y, kawara[6])
            elif x < 18:
                set_px(px, w, h, x, y, kawara[5])
            else:
                set_px(px, w, h, x, y, kawara[4])
        else:
            if x < 12:
                set_px(px, w, h, x, y, kawara[4])
            elif x < 17:
                set_px(px, w, h, x, y, kawara[3])
            elif x < 21:
                set_px(px, w, h, x, y, kawara[2])
            else:
                set_px(px, w, h, x, y, kawara[1])

    # 3. Back cradle support collar behind lute lower bout
    draw.rectangle([10, 35, 20, 39], fill=kawara[2], outline=kawara[0])

    # 4. Backward-bent pegbox at top (3/4 top-down receding up-right from nut)
    # Two distinct golden tuning pegs per side so each peg reads clearly at 1x
    for py_row, xl_peg, xr_peg in ((3, 11, 20), (6, 10, 19)):
        # Left peg
        set_px(px, w, h, xl_peg, py_row, yellow[5])
        set_px(px, w, h, xl_peg + 1, py_row, yellow[4])
        set_px(px, w, h, xl_peg + 2, py_row, yellow[3])
        set_px(px, w, h, xl_peg, py_row + 1, yellow[0])
        set_px(px, w, h, xl_peg + 1, py_row + 1, yellow[0])
        # Right peg
        set_px(px, w, h, xr_peg, py_row, yellow[3])
        set_px(px, w, h, xr_peg + 1, py_row, yellow[4])
        set_px(px, w, h, xr_peg + 2, py_row, yellow[2])
        set_px(px, w, h, xr_peg + 1, py_row + 1, yellow[0])
        set_px(px, w, h, xr_peg + 2, py_row + 1, yellow[0])

    # Receding top plane & right cheek of backward-angled pegbox (y=1..8)
    for y in range(2, 9):
        shift = (8 - y) // 3
        xl = 13 + shift
        xr = 18 + shift
        set_px(px, w, h, xl - 1, y, wood[0])
        set_px(px, w, h, xl, y, wood[6] if y <= 5 else wood[5])
        set_px(px, w, h, xl + 1, y, darkwood[1])
        set_px(px, w, h, xl + 2, y, cream[4] if y in (3, 6) else darkwood[0])
        set_px(px, w, h, xl + 3, y, darkwood[2])
        set_px(px, w, h, xr - 1, y, wood[4])
        set_px(px, w, h, xr, y, wood[2])
        set_px(px, w, h, xr + 1, y, wood[0])

    # Top scroll/finial of bent pegbox
    for x in range(15, 21):
        set_px(px, w, h, x, 1, wood[0])
    set_px(px, w, h, 16, 1, yellow[5])
    set_px(px, w, h, 17, 1, yellow[4])
    set_px(px, w, h, 18, 1, yellow[2])

    # 5. Vaulted wooden back bowl of pear lute (offset up-right for 3/4 top-down depth)
    def pear_hw(y_val, y_top, y_mid, y_bot, hw_neck, hw_max):
        if y_val < y_top or y_val > y_bot:
            return -1.0
        if y_val <= y_mid:
            u = (y_val - y_top) / float(y_mid - y_top)
            return hw_neck + (hw_max - hw_neck) * (3 * u * u - 2 * u * u * u)
        v = (y_val - y_mid) / float(y_bot - y_mid)
        return hw_max * math.sqrt(max(0.0, 1.0 - v * v))

    bowl_pts = set()
    for y in range(15, 38):
        hw = pear_hw(y, 15, 29, 37, 2.7, 8.8)
        if hw >= 0:
            xc_b = 15.8
            x0 = int(math.ceil(xc_b - hw))
            x1 = int(math.floor(xc_b + hw))
            for x in range(x0, x1 + 1):
                bowl_pts.add((x, y))

    for x, y in bowl_pts:
        is_edge = any(
            (x + nx, y + ny) not in bowl_pts
            for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            set_px(px, w, h, x, y, wood[0])
        else:
            # Vaulted top-left lit shoulder & ribbed right staves
            stave_seam = ((x + y // 2) % 4 == 0)
            if y < 22 and x < 16:
                col = wood[5] if not stave_seam else wood[4]
                if y <= 18 and x < 14:
                    col = wood[6]
            elif x < 19 and y < 26:
                col = wood[4] if not stave_seam else wood[3]
            elif y < 31:
                col = wood[3] if not stave_seam else wood[2]
            else:
                col = wood[2] if not stave_seam else wood[1]
            set_px(px, w, h, x, y, col)

    # 6. Neck & fingerboard (with visible 3/4 right neck thickness)
    set_px(px, w, h, 12, 8, wood[0])
    set_px(px, w, h, 13, 8, cream[6])
    set_px(px, w, h, 14, 8, cream[6])
    set_px(px, w, h, 15, 8, cream[5])
    set_px(px, w, h, 16, 8, cream[4])
    set_px(px, w, h, 17, 8, cream[3])
    set_px(px, w, h, 18, 8, wood[2])
    set_px(px, w, h, 19, 8, wood[0])

    for y in range(9, 19):
        set_px(px, w, h, 12, y, darkwood[0])
        is_fret = y in (11, 14, 17)
        for x in range(13, 18):
            if is_fret:
                c = wood[5] if x <= 14 else wood[4]
            else:
                c = darkwood[3] if x <= 14 else (darkwood[2] if x <= 16 else darkwood[1])
            set_px(px, w, h, x, y, c)
        set_px(px, w, h, 18, y, wood[3] if y < 14 else wood[2])
        set_px(px, w, h, 19, y, wood[0])

    # 7. Pear-shaped amber soundboard (broad front tilted slightly upward)
    sb_pts = set()
    for y in range(18, 40):
        hw = pear_hw(y, 18, 32, 39, 2.5, 8.6)
        if hw >= 0:
            xc_f = 15.0
            x0 = int(math.ceil(xc_f - hw))
            x1 = int(math.floor(xc_f + hw))
            for x in range(x0, x1 + 1):
                sb_pts.add((x, y))

    for x, y in sb_pts:
        is_edge = any(
            (x + nx, y + ny) not in sb_pts
            for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            set_px(px, w, h, x, y, orange[0])
        else:
            # Inner top-left purfling gleam
            near_tl = ((x - 1, y) not in sb_pts or (x, y - 1) not in sb_pts) and x < 15 and y < 34
            dist = math.hypot((x - 11.2) * 1.0, (y - 26.5) * 0.85)
            if near_tl or dist < 3.0:
                col = orange[5]
            elif dist < 6.8:
                col = orange[4]
            elif dist < 10.8:
                col = orange[3]
            elif dist < 13.8:
                col = orange[2]
            else:
                col = orange[1]
            set_px(px, w, h, x, y, col)

    # Fingerboard overlap onto upper soundboard
    for y in range(18, 22):
        set_px(px, w, h, 12, y, darkwood[0])
        for x in range(13, 18):
            set_px(px, w, h, x, y, wood[4] if y == 20 else (darkwood[2] if x <= 15 else darkwood[1]))
        set_px(px, w, h, 18, y, darkwood[0])
    for x in range(13, 18):
        set_px(px, w, h, x, 22, darkwood[0])

    # 8. Dark pierced rosette cut into broad front at (15, 27)
    for y in range(23, 32):
        for x in range(10, 21):
            dx = x - 15.0
            dy = (y - 27.0) * 1.12
            r = math.hypot(dx, dy)
            if r <= 2.9:
                # Deep dark rosette opening with carved inner lattice cross & wood rim thickness
                if r >= 2.1 and dx < 0 and dy < 0:
                    set_px(px, w, h, x, y, orange[1])
                elif (x == 15 or y == 27) and r < 2.2:
                    set_px(px, w, h, x, y, darkwood[2])
                else:
                    set_px(px, w, h, x, y, darkwood[0])
            elif r <= 4.0:
                set_px(px, w, h, x, y, yellow[4] if (x + y) % 2 == 0 else orange[1])

    # 9. Carved darkwood bridge & saddle below rosette
    for x in range(10, 21):
        if 11 <= x <= 19:
            set_px(px, w, h, x, 33, yellow[5] if x < 15 else yellow[3])
            set_px(px, w, h, x, 34, darkwood[0])
            set_px(px, w, h, x, 35, orange[1])
        else:
            set_px(px, w, h, x, 34, darkwood[1])

    # 10. Strings running from nut (y=8) over rosette to bridge (y=33)
    for sx in (13, 15, 17):
        for y in range(9, 33):
            cur = px[sx, y]
            if y <= 22 or (24 <= y <= 30 and cur in (darkwood[0], darkwood[2], orange[1])):
                set_px(px, w, h, sx, y, cream[5] if sx == 13 else cream[4])
            elif y % 2 == 0:
                set_px(px, w, h, sx, y, yellow[5] if sx <= 15 else orange[4])

    # 11. Low crescent cradle in front (3/4 top bevel plane + vertical front face)
    # Velvet saddle cushion lining inner bottom of cradle
    for x in range(11, 20):
        y_cush = 37 + (1 if 13 <= x <= 17 else 0)
        set_px(px, w, h, x, y_cush, maple[3] if x < 15 else maple[2])

    cres_top = set()
    for y in range(26, 42):
        for x in range(2, 30):
            dx_o = (x - 15.5) / 13.4
            dy_o = (y - 31.2) / 9.8
            in_outer = (dx_o * dx_o + dy_o * dy_o) <= 1.0
            dx_i = (x - 15.5) / 10.7
            dy_i = (y - 28.6) / 9.4
            in_inner = (dx_i * dx_i + dy_i * dy_i) <= 1.0
            if in_outer and not in_inner and y >= 26:
                cres_top.add((x, y))

    cres_all = set(cres_top)
    for x, y in list(cres_top):
        cres_all.add((x, y + 1))
        cres_all.add((x, y + 2))

    for x, y in cres_all:
        is_border = any(
            (x + nx, y + ny) not in cres_all
            for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            set_px(px, w, h, x, y, kawara[0])
        elif (x, y) in cres_top:
            if y <= 28:
                set_px(px, w, h, x, y, yellow[5] if x < 16 else yellow[4])
            elif x < 11:
                set_px(px, w, h, x, y, kawara[7])
            elif x < 20:
                set_px(px, w, h, x, y, kawara[6])
            else:
                set_px(px, w, h, x, y, kawara[5])
        else:
            if x < 10:
                set_px(px, w, h, x, y, kawara[4])
            elif x < 19:
                set_px(px, w, h, x, y, kawara[3])
            elif x < 24:
                set_px(px, w, h, x, y, kawara[2])
            else:
                set_px(px, w, h, x, y, kawara[1])

    # Small gilt crescent emblem embossed on front center of cradle
    set_px(px, w, h, 14, 40, yellow[4])
    set_px(px, w, h, 15, 41, yellow[5])
    set_px(px, w, h, 16, 41, yellow[4])
    set_px(px, w, h, 17, 40, yellow[3])

    return img


def draw_leaf_folio():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    ink = PAL["ink"]
    asphalt = PAL["asphalt"]
    moss = PAL["moss"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    aka = PAL["aka"]

    # 1. Soft opaque contact shadow under oversized open folio (y=14..15)
    for x in range(2, 31):
        set_px(px, w, h, x, 14, ink[0])
        if 3 <= x <= 14 or 17 <= x <= 29:
            set_px(px, w, h, x, 15, asphalt[0] if x in (3, 29) else ink[0])
    set_px(px, w, h, 15, 15, asphalt[0])
    set_px(px, w, h, 16, 15, asphalt[0])

    # 2. Oversized moss-green cover (trapezoidal 3/4 foreshortening: narrower at top y=1..2, wider at front y=13..14)
    for y in range(1, 15):
        t = (y - 1) / 13.0
        xl = int(round(2.6 - 1.6 * t))  # 3 at top -> 1 at front
        xr = int(round(28.4 + 1.6 * t))  # 28 at top -> 30 at front
        for x in range(xl, xr + 1):
            # Spine dip at top y=1 and bottom boss at y=14
            if y == 1 and (6 <= x <= 13 or 18 <= x <= 25):
                continue
            is_outer = (x == xl or x == xr or y == 1 or y == 14)
            if is_outer:
                set_px(px, w, h, x, y, moss[0])
            elif y == 13:
                # Front edge thickness of heavy moss-green bottom cover board
                if x < 12:
                    set_px(px, w, h, x, y, moss[2])
                elif 14 <= x <= 17:
                    set_px(px, w, h, x, y, moss[1])
                else:
                    set_px(px, w, h, x, y, moss[1])
            elif y == 12:
                set_px(px, w, h, x, y, moss[4] if x < 15 else moss[3])
            else:
                # Side cover flaps visible around pages
                if x < 16:
                    set_px(px, w, h, x, y, moss[5] if (x == xl + 1 and y < 10) else moss[4])
                else:
                    set_px(px, w, h, x, y, moss[3] if x < xr - 1 else moss[2])

    # Gilt corner brackets & central spine clasp on moss cover
    set_px(px, w, h, 2, 12, yellow[4])
    set_px(px, w, h, 29, 12, yellow[3])
    set_px(px, w, h, 15, 13, yellow[4])
    set_px(px, w, h, 16, 13, yellow[3])

    # 3. Double-arched ivory page spread (top plane ~43% height) + 4px thick gilt page edges at front
    def page_arch(x):
        if x in (15, 16):
            return 1
        if 6 <= x <= 12 or 19 <= x <= 25:
            return -1
        return 0

    for x in range(3, 29):
        a = page_arch(x)
        y_back = 3 + a       # 2 at page crests, 3 near edges, 4 in spine gutter
        y_front = 7 + a      # 6px ivory top plane (y_back .. y_front inclusive)
        y_gilt_bot = 11 + a  # 4px thick gilt front face (y_front+1 .. y_gilt_bot)

        # Taper page width by 1px near back for 3/4 perspective
        for y in range(y_back - 1, y_gilt_bot + 2):
            if y <= 4 and (x == 3 or x == 28):
                continue

            if y == y_back - 1:
                set_px(px, w, h, x, y, cream[0])
            elif y_back <= y <= y_front:
                # Ivory open pages with top-left light and center binding crease
                if x == 15:
                    col = cream[1]
                elif x == 16:
                    col = cream[2]
                elif x == 14:
                    col = cream[3]
                elif x == 17:
                    col = cream[4]
                elif 6 <= x <= 11:
                    col = cream[6] if y <= y_front - 1 else cream[5]
                elif x < 6:
                    col = cream[5] if x == 5 else cream[4]
                elif 19 <= x <= 24:
                    col = cream[6] if (y <= y_back + 2 and x <= 22) else cream[5]
                else:
                    col = cream[4] if x <= 26 else cream[3]
                set_px(px, w, h, x, y, col)
            elif y_front < y <= y_gilt_bot:
                # Thick gilt page edges at front (4px deep layered gold sheaf)
                dy_g = y - (y_front + 1)  # 0..3
                if x in (15, 16):
                    col = yellow[2] if dy_g == 0 else (yellow[1] if dy_g <= 2 else yellow[0])
                elif x in (3, 28):
                    col = yellow[1] if x == 28 else yellow[2]
                else:
                    sheen = (7 <= x <= 10) or (20 <= x <= 22)
                    if dy_g == 0:
                        col = yellow[5] if (sheen or x < 14) else yellow[4]
                    elif dy_g == 1:
                        col = yellow[5] if (7 <= x <= 9) else (yellow[3] if x < 24 else yellow[2])
                    elif dy_g == 2:
                        col = yellow[4] if sheen else (yellow[2] if x > 24 else yellow[3])
                    else:
                        col = yellow[2] if x < 14 else yellow[1]
                set_px(px, w, h, x, y, col)
            elif y == y_gilt_bot + 1:
                set_px(px, w, h, x, y, yellow[0])

    # Subtle faint botanical folio marginalia lines on uncovered ivory corners
    for mx in (5, 6, 7):
        set_px(px, w, h, mx, 3, cream[3])
    for mx in (24, 25, 26):
        set_px(px, w, h, mx, 6, cream[3])

    # 4. Single copper beech leaf pressed across both ivory pages (x=7..23), dipping 1px across gutter
    leaf_pixels = [
        # Petiole stem on left ivory page
        (7, 6, aka[1]),
        (8, 6, aka[2]),
        (9, 5, aka[2]),
        # Broad wavy-toothed copper beech blade sweeping across spine onto right page
        (10, 4, aka[3]), (10, 5, aka[5]), (10, 6, aka[1]),
        (11, 3, aka[2]), (11, 4, aka[5]), (11, 5, aka[6]), (11, 6, aka[1]),
        (12, 3, aka[4]), (12, 4, aka[5]), (12, 5, aka[6]), (12, 6, aka[3]), (12, 7, aka[0]),
        (13, 3, aka[2]), (13, 4, aka[6]), (13, 5, aka[6]), (13, 6, aka[4]), (13, 7, aka[1]),
        (14, 3, aka[4]), (14, 4, aka[5]), (14, 5, aka[6]), (14, 6, aka[5]), (14, 7, aka[0]),
        # Gutter crease at x=15..16 (pressed into page curve)
        (15, 4, aka[2]), (15, 5, aka[3]), (15, 6, aka[5]), (15, 7, aka[1]),
        (16, 4, aka[2]), (16, 5, aka[5]), (16, 6, aka[3]), (16, 7, aka[0]),
        # Right page half of leaf tapering to pointed beech apex
        (17, 3, aka[3]), (17, 4, aka[6]), (17, 5, aka[6]), (17, 6, aka[4]), (17, 7, aka[1]),
        (18, 3, aka[4]), (18, 4, aka[5]), (18, 5, aka[6]), (18, 6, aka[3]), (18, 7, aka[0]),
        (19, 3, aka[2]), (19, 4, aka[6]), (19, 5, aka[4]), (19, 6, aka[1]),
        (20, 3, aka[4]), (20, 4, aka[6]), (20, 5, aka[4]), (20, 6, aka[0]),
        (21, 3, aka[3]), (21, 4, aka[6]), (21, 5, aka[1]),
        (22, 4, aka[5]), (22, 5, aka[1]),
        (23, 4, aka[0]),
    ]
    for lx, ly, lcol in leaf_pixels:
        set_px(px, w, h, lx, ly, lcol)

    return img


def draw_acorn_bread_bin():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    ink = PAL["ink"]
    asphalt = PAL["asphalt"]
    floorwood = PAL["floorwood"]
    darkwood = PAL["darkwood"]

    # 1. Soft opaque contact shadow under flat circular foot
    for y in range(27, 31):
        for x in range(5, 28):
            dx = (x - 16.0) / 10.6
            dy = (y - 28.8) / 2.0
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                set_px(px, w, h, x, y, ink[0] if d2 < 0.68 else asphalt[0])

    # 2. Flat circular honeywood foot (3/4 top flange + vertical plinth edge)
    foot_top = set()
    for y in range(24, 29):
        for x in range(6, 26):
            dx = (x - 15.5) / 9.6
            dy = (y - 26.0) / 2.1
            if dx * dx + dy * dy <= 1.0:
                foot_top.add((x, y))

    foot_all = set(foot_top)
    for x, y in list(foot_top):
        foot_all.add((x, y + 1))
        foot_all.add((x, y + 2))

    for x, y in foot_all:
        is_border = any(
            (x + nx, y + ny) not in foot_all
            for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            set_px(px, w, h, x, y, floorwood[0])
        elif (x, y) in foot_top:
            set_px(px, w, h, x, y, floorwood[5] if x < 14 else (floorwood[4] if x < 20 else floorwood[3]))
        else:
            if x < 12:
                set_px(px, w, h, x, y, floorwood[5] if x >= 9 else floorwood[4])
            elif x < 18:
                set_px(px, w, h, x, y, floorwood[3])
            elif x < 22:
                set_px(px, w, h, x, y, floorwood[2])
            else:
                set_px(px, w, h, x, y, floorwood[1])

    # 3. Round turned honeywood bread bin body (gentle barrel curve resting on flat foot)
    body_pts = set()
    for y in range(13, 28):
        if y <= 22:
            hw = 10.5
        elif y == 23:
            hw = 10.0
        elif y == 24:
            hw = 9.3
        else:
            # Elliptical bottom seam sitting cleanly atop flat foot
            v = (y - 24.2) / 2.6
            if v > 1.0:
                continue
            hw = 8.9 * math.sqrt(max(0.0, 1.0 - v * v))
        x0 = int(math.ceil(15.5 - hw))
        x1 = int(math.floor(15.5 + hw))
        for x in range(x0, x1 + 1):
            body_pts.add((x, y))

    for x, y in body_pts:
        is_side_or_bot = (
            (x - 1, y) not in body_pts
            or (x + 1, y) not in body_pts
            or (x, y + 1) not in body_pts
        )
        if is_side_or_bot:
            # Crisp dark honeywood outline; warm lathe groove where body meets lit foot flange
            if (x, y + 1) not in body_pts and 8 <= x <= 15:
                set_px(px, w, h, x, y, floorwood[1])
            else:
                set_px(px, w, h, x, y, floorwood[0])
        else:
            nx = (x - 15.5) / 10.5
            if -0.62 <= nx <= -0.26:
                idx = 5
            elif nx < -0.62:
                idx = 4 if nx > -0.85 else 3
            elif nx <= 0.16:
                idx = 4
            elif nx <= 0.48:
                idx = 3
            elif nx <= 0.76:
                idx = 2
            else:
                idx = 1

            # Subtle curved turned-wood grain arcs
            y_arc1 = int(round(20.2 + 1.8 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            y_arc2 = int(round(23.0 + 1.6 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            if (y == y_arc1 and (x % 5 != 0)) or (y == y_arc2 and ((x + 2) % 6 != 0)):
                idx = max(1, idx - 1)

            set_px(px, w, h, x, y, floorwood[idx])

    # Helper for front overhanging brim curve of oversized acorn-cap lid
    def cap_bot_y(x):
        u = max(-1.0, min(1.0, (x - 15.5) / 12.6))
        return int(round(13.0 + 4.0 * math.sqrt(max(0.0, 1.0 - u * u))))

    # Cast shadow directly under overhanging acorn-cap brim
    for x in range(5, 27):
        yb = cap_bot_y(x)
        if (x, yb + 1) in body_pts and 6 <= x <= 25:
            set_px(px, w, h, x, yb + 1, floorwood[1] if x < 22 else floorwood[0])
        if x >= 21 and (x, yb + 2) in body_pts and x <= 25:
            set_px(px, w, h, x, yb + 2, floorwood[1])

    # 4. Broad crescent finger recess in front (x=9..22, directly beneath lid brim)
    for x in range(9, 23):
        u = (x - 15.5) / 6.8
        y_top_rec = cap_bot_y(x) + 1
        y_bot_rec = int(round(16.2 + 5.8 * (1.0 - u * u)))
        for y in range(y_top_rec, y_bot_rec + 1):
            if (x, y) in body_pts:
                dy_r = y - y_top_rec
                if dy_r == 0:
                    col = floorwood[0]
                elif dy_r == 1:
                    col = floorwood[1] if x <= 17 else floorwood[2]
                else:
                    col = floorwood[1] if x <= 13 else (floorwood[2] if x <= 17 else floorwood[3])
                set_px(px, w, h, x, y, col)
        # Bright upward-facing lower bevel lip of the carved crescent scoop
        if 10 <= x <= 21 and (x, y_bot_rec + 1) in body_pts:
            set_px(px, w, h, x, y_bot_rec + 1, floorwood[5] if x <= 18 else floorwood[4])

    # 5. Oversized dark acorn-cap lid (scaly 3/4 top dome + rolled overhanging brim)
    cap_pts = set()
    for x in range(3, 29):
        u = max(-1.0, min(1.0, (x - 15.5) / 12.6))
        yt = int(round(13.0 - 7.0 * math.sqrt(max(0.0, 1.0 - u * u))))
        yb = cap_bot_y(x)
        for y in range(yt, yb + 1):
            cap_pts.add((x, y))

    for x, y in cap_pts:
        is_edge = any(
            (x + nx, y + ny) not in cap_pts
            for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            set_px(px, w, h, x, y, darkwood[0])
        else:
            # 3D dome lighting from top-left + overlapping diamond cupule scale texture
            nx = (x - 15.5) / 12.6
            ny = (y - 12.0) / 7.5
            nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))
            dot = -0.48 * nx - 0.52 * ny + 0.71 * nz
            if dot > 0.74:
                base = 5
            elif dot > 0.50:
                base = 4
            elif dot > 0.24:
                base = 3
            elif dot > -0.02:
                base = 2
            else:
                base = 1

            yb = cap_bot_y(x)
            if y == yb - 1:
                # Plump rolled acorn-cap rim band
                idx = min(5, base + 1) if x < 19 else base
            elif y == yb - 2:
                idx = max(1, base - 1) if (x % 2 == 0) else base
            else:
                # Staggered diamond acorn scale facets
                cell = (x + (y % 2) * 2) % 4
                if cell == 1:
                    idx = min(5, base + 1)
                elif cell == 3:
                    idx = max(1, base - 1)
                else:
                    idx = base
            set_px(px, w, h, x, y, darkwood[idx])

    # Small recessed crown socket where stem emerges from dome
    for sx in range(14, 18):
        set_px(px, w, h, sx, 7, darkwood[1] if sx <= 15 else darkwood[0])

    # 6. Hooked woody stem on top (arching up from crown socket and hooking down-right with air gap)
    stem_outline = [
        (14, 6), (14, 5), (14, 4), (14, 3),
        (15, 2), (16, 1), (17, 1), (18, 1), (19, 1),
        (20, 2), (21, 3), (21, 4), (20, 5),
        (19, 4), (18, 3), (17, 4), (17, 5), (16, 6),
    ]
    stem_fill = [
        (15, 6, darkwood[3]),
        (15, 5, darkwood[4]), (16, 5, darkwood[2]),
        (15, 4, darkwood[5]), (16, 4, darkwood[3]),
        (15, 3, darkwood[5]), (16, 3, darkwood[4]), (17, 3, darkwood[2]),
        (16, 2, darkwood[5]), (17, 2, darkwood[5]), (18, 2, darkwood[4]), (19, 2, darkwood[3]),
        (19, 3, darkwood[3]), (20, 3, darkwood[2]),
        (20, 4, darkwood[2]),
    ]
    for sx, sy in stem_outline:
        set_px(px, w, h, sx, sy, darkwood[0])
    for sx, sy, scol in stem_fill:
        set_px(px, w, h, sx, sy, scol)

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel index {idx}")
        if a == 255 and (r, g, b) not in VALID_RGB:
            raise ValueError(
                f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at pixel index {idx} is not in palette"
            )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-moon-lute", (32, 48), draw_moon_lute()),
        ("fa-elven-leaf-folio", (32, 16), draw_leaf_folio()),
        ("fa-elven-acorn-bread-bin", (32, 32), draw_acorn_bread_bin()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()