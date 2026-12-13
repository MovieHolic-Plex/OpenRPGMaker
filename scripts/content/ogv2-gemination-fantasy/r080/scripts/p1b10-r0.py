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
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hspan(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def vspan(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        hspan(img, x1, x2, y, col)


def bline(img, x0, y0, x1, y1, col):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put(img, x0, y0, col)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def draw_cloud_sole_clogs():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    B = PAL["blue"]
    N = PAL["navy"]
    K = PAL["ink"]
    W = PAL["white"]
    CW = PAL["coolwhite"]
    Y = PAL["yellow"]
    SH = PAL["asphalt"]

    def draw_one_clog(ox, is_right):
        # 1. Soft opaque contact shadow underneath scalloped cloud sole
        hspan(img, ox + 1, ox + 12, 13, SH[1])
        hspan(img, ox + 1, ox + 12, 14, SH[1])
        hspan(img, ox + 2, ox + 11, 14, SH[0])
        for sx in (3, 4, 6, 7, 9, 10):
            put(img, ox + sx, 15, SH[1])
        for sx in (4, 7, 9):
            put(img, ox + sx, 15, SH[0])

        # 2. Scalloped white cloud sole (5 distinct puffy lobes wrapping the base)
        cloud_spans = {
            9: [(1, 2), (11, 12)],
            10: [(0, 13)],
            11: [(0, 13)],
            12: [(0, 13)],
            13: [(2, 11)],
            14: [(3, 4), (6, 7), (9, 10)],
        }
        cloud_mask = set()
        for cy, spans in cloud_spans.items():
            for a, b in spans:
                for lx in range(a, b + 1):
                    cloud_mask.add((lx, cy))

        for lx, cy in cloud_mask:
            is_border = any(
                (lx + dx, cy + dy) not in cloud_mask
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_border:
                col = W[0] if lx <= 5 and cy <= 12 else CW[0]
            else:
                if cy == 10:
                    col = W[6] if lx <= 7 else W[5]
                elif cy == 11:
                    col = W[6] if lx in (1, 2, 4, 6, 9) else W[5]
                elif cy == 12:
                    col = W[5] if lx <= 6 else CW[4]
                else:
                    col = CW[3] if lx <= 6 else CW[2]
            put(img, ox + lx, cy, col)

        # Crisp scallop puff creases and sunlit highlights on cloud lobes
        for nlx in (2, 5, 8, 11):
            put(img, ox + nlx, 12, CW[2])
        for nlx in (5, 8):
            put(img, ox + nlx, 13, CW[0])
        for hlx in (1, 3, 6, 9):
            put(img, ox + hlx, 11, W[6])
        for hlx in (3, 6):
            put(img, ox + hlx, 12, W[6])
        put(img, ox + 9, 12, W[5])
        # Soft cast shadow from overhanging upturned golden toe onto front cloud puff
        hspan(img, ox + 5, ox + 8, 12, CW[2])

        # 3. Broad blue clog upper (strict 3/4 top-down collar + wide rounded vamp)
        clog_rows = {
            0: (4, 9),
            1: (2, 11),
            2: (2, 11),
            3: (1, 12),
            4: (1, 12),
            5: (1, 12),
            6: (1, 12),
            7: (1, 12),
            8: (1, 12),
            9: (1, 12),
            10: (2, 11),
        }
        # Slight inner-arch cobbler shaping while keeping strict top-left lighting
        for cy, (a, b) in clog_rows.items():
            if is_right and cy in (4, 5):
                a_adj, b_adj = a, b
            else:
                a_adj, b_adj = a, b
            for lx in range(a_adj, b_adj + 1):
                if cy == 0 or lx == a_adj or lx == b_adj:
                    col = B[0]
                elif cy == 10:
                    col = B[0] if lx in (2, 3, 10, 11) else B[1]
                else:
                    # Top-left directional lighting across broad domed blue vamp
                    if lx <= 3:
                        col = B[5] if cy in (2, 5, 6) and lx == 2 else B[4]
                    elif lx <= 6:
                        col = B[4] if cy <= 7 else B[3]
                    elif lx <= 9:
                        col = B[3] if cy <= 7 else B[2]
                    else:
                        col = B[2] if cy <= 5 else B[1]
                put(img, ox + lx, cy, col)

        # Back-top collar rim highlight above the oval opening
        hspan(img, ox + 4, ox + 7, 1, B[4])
        put(img, ox + 4, 1, B[5])
        hspan(img, ox + 8, ox + 9, 1, B[3])

        # 4. Dark oval opening on top plane (lx = 3..10, y = 2..5)
        hspan(img, ox + 4, ox + 9, 2, B[0])
        for lx in range(4, 10):
            put(img, ox + lx, 2, K[0] if lx <= 7 else N[0])
        put(img, ox + 3, 2, B[0])
        put(img, ox + 10, 2, B[0])

        for cy in (3, 4):
            put(img, ox + 3, cy, B[0])
            put(img, ox + 10, cy, B[0])
            for lx in range(4, 10):
                if cy == 3:
                    col = K[0] if lx <= 7 else N[0]
                else:
                    col = N[0] if lx <= 6 else N[1]
                put(img, ox + lx, cy, col)

        hspan(img, ox + 4, ox + 9, 5, B[0])
        # Sunlit front inner lip of vamp directly below the oval opening
        hspan(img, ox + 4, ox + 6, 6, B[5])
        hspan(img, ox + 7, ox + 8, 6, B[4])

        # 5. Upturned golden toe facing forward (curling upward at center-front)
        toe_shift = 0
        tx = ox + toe_shift
        # Dark bronze-gold outline separating curled tip from blue vamp behind it
        hspan(img, tx + 6, tx + 7, 6, Y[0])
        put(img, tx + 5, 7, Y[0])
        put(img, tx + 6, 7, Y[5])
        put(img, tx + 7, 7, Y[4])
        put(img, tx + 8, 7, Y[0])

        put(img, tx + 4, 8, Y[0])
        put(img, tx + 5, 8, Y[5])
        put(img, tx + 6, 8, Y[4])
        put(img, tx + 7, 8, Y[3])
        put(img, tx + 8, 8, Y[2])
        put(img, tx + 9, 8, Y[0])

        put(img, tx + 3, 9, Y[0])
        put(img, tx + 4, 9, Y[4])
        put(img, tx + 5, 9, Y[4])
        put(img, tx + 6, 9, Y[3])
        put(img, tx + 7, 9, Y[3])
        put(img, tx + 8, 9, Y[2])
        put(img, tx + 9, 9, Y[1])
        put(img, tx + 10, 9, Y[0])

        # Underside of upturned toe curving upward away from the cloud sole
        put(img, tx + 3, 10, Y[0])
        put(img, tx + 4, 10, Y[3])
        put(img, tx + 5, 10, Y[2])
        put(img, tx + 6, 10, Y[2])
        put(img, tx + 7, 10, Y[1])
        put(img, tx + 8, 10, Y[1])
        put(img, tx + 9, 10, Y[1])
        put(img, tx + 10, 10, Y[0])

        hspan(img, tx + 4, tx + 9, 11, Y[0])
        hspan(img, tx + 5, tx + 6, 11, Y[1])

    draw_one_clog(1, False)
    draw_one_clog(17, True)
    return img


def draw_spellbook_bathtub():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    B = PAL["blue"]
    N = PAL["navy"]
    C = PAL["cream"]
    Y = PAL["yellow"]
    G = PAL["glass"]
    W = PAL["white"]
    SH = PAL["asphalt"]

    # 1. Opaque soft contact shadow beneath the heavy tome tub
    hspan(img, 5, 42, 28, SH[1])
    hspan(img, 4, 43, 29, SH[1])
    hspan(img, 6, 41, 29, SH[0])
    hspan(img, 7, 40, 30, SH[1])
    hspan(img, 10, 37, 30, SH[0])

    # 2. Back blue hardcover board (flared out slightly behind the cream page block)
    back_poly = [(3, 5), (44, 5), (45, 9), (43, 26), (5, 26), (2, 9)]
    draw.polygon(back_poly, fill=B[2], outline=B[0])
    hspan(img, 4, 43, 4, B[0])
    hspan(img, 4, 26, 5, B[4])
    hspan(img, 7, 16, 5, B[5])
    hspan(img, 27, 43, 5, B[3])
    # Shaded right outer edge of back cover board
    for y in range(6, 26):
        put(img, 44 if y <= 14 else 43, y, B[1])
        put(img, 45 if y <= 14 else 44, y, B[0])
        put(img, 3 if y <= 14 else 4, y, B[3])
        put(img, 2 if y <= 14 else 3, y, B[0])

    # Gold corner mounts on upper back cover corners
    rect(img, 2, 4, 6, 8, Y[0])
    rect(img, 3, 5, 5, 7, Y[4])
    put(img, 3, 5, Y[5])
    put(img, 5, 7, Y[2])

    rect(img, 41, 4, 45, 8, Y[0])
    rect(img, 42, 5, 44, 7, Y[3])
    put(img, 42, 5, Y[4])
    put(img, 44, 7, Y[1])

    # 3. Thick cream page block (exposed layered page flanks on left & right + wide top deck)
    # Left exposed page-stack flank (lit from top-left)
    for y in range(7, 26):
        x_outer = 4 if y < 18 else 5
        hspan(img, x_outer, 8, y, C[5] if y % 2 == 0 else C[3])
        put(img, x_outer - 1, y, C[0])
        if y % 3 == 0:
            put(img, x_outer + 1, y, C[6])

    # Right exposed page-stack flank (shaded side)
    for y in range(7, 26):
        x_outer = 43 if y < 18 else 42
        hspan(img, 39, x_outer, y, C[3] if y % 2 == 0 else C[1])
        put(img, x_outer + 1, y, C[0])
        if y % 3 == 1:
            put(img, x_outer - 1, y, C[2])

    # Top deck of cream page block (y = 6..17, x = 5..42 -> ~42% top plane visibility)
    hspan(img, 5, 42, 6, C[0])
    for y in range(7, 18):
        for x in range(5, 43):
            if x == 5 or x == 42:
                col = C[0]
            elif y == 17:
                col = C[1] if x >= 25 else C[2]
            elif x <= 18 and y <= 12:
                col = C[6]
            elif x <= 33:
                col = C[5]
            else:
                col = C[4]
            put(img, x, y, col)

    # Subtle page-sheet striations along left, right, and front top page margins
    for py in (8, 10, 12, 14, 16):
        hspan(img, 6, 9, py, C[4] if py <= 12 else C[3])
        hspan(img, 38, 41, py, C[3] if py <= 12 else C[2])
    hspan(img, 7, 40, 16, C[3])
    # Subtle open-tome spine binding notch/stitch hint on top & front cream rim
    put(img, 23, 6, C[1])
    put(img, 24, 6, C[1])

    # 4. Deep oval pool cut into the cream page block (x = 10..37, y = 7..15)
    cx, cy = 23.5, 11.2
    rx, ry = 13.8, 4.3
    # Shifted water ellipse exposes 2px vertical cut cream page wall along north/left
    w_cy = 13.1
    w_rx, w_ry = 13.3, 3.9

    pool_set = set()
    for y in range(7, 17):
        for x in range(9, 39):
            val = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if val <= 1.0:
                pool_set.add((x, y))

    for x, y in pool_set:
        is_rim = any(
            (x + dx, y + dy) not in pool_set
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_rim:
            # Cut paper rim edge: dark shadow on top-left overhang, bright on sunlit bottom-right
            if y <= 10 or x <= 12:
                put(img, x, y, C[0])
            elif y >= 14 and x >= 18:
                put(img, x, y, C[6])
            else:
                put(img, x, y, C[1])
            continue

        in_water = (((x - cx) / w_rx) ** 2 + ((y - w_cy) / w_ry) ** 2) <= 1.0
        if not in_water:
            # Vertical inner wall of cut cream pages descending to the water surface
            if x < 16:
                col = C[2] if y % 2 == 0 else C[1]
            elif x < 31:
                col = C[4] if y % 2 == 0 else C[2]
            else:
                col = C[3] if y % 2 == 0 else C[1]
            put(img, x, y, col)
        else:
            # Crystal blue-teal bathwater inside the carved page basin
            in_water_up = (
                (x, y - 1) in pool_set
                and (((x - cx) / w_rx) ** 2 + ((y - 1 - w_cy) / w_ry) ** 2) <= 1.0
            )
            if not in_water_up:
                col = G[5] if 15 <= x <= 32 else G[2]
            else:
                d_norm = ((x - 27.0) / 14.0) + ((y - 12.5) / 5.0)
                if x <= 13 or y <= 10:
                    col = G[2]
                elif d_norm < -0.35:
                    col = G[3]
                elif d_norm < 0.25:
                    col = G[4]
                else:
                    col = G[5]
            put(img, x, y, col)

    # Crisp water surface ripples & sparkles
    hspan(img, 16, 22, 11, G[6])
    put(img, 18, 11, W[6])
    hspan(img, 26, 31, 13, G[6])
    put(img, 28, 13, W[6])
    hspan(img, 19, 23, 14, G[5])
    put(img, 33, 12, G[6])

    # 5. Front blue spellbook cover tilted up across the front face (x = 6..41, y = 18..28)
    for y in range(18, 29):
        x1 = 7 if y == 28 else 6
        x2 = 40 if y == 28 else 41
        for x in range(x1, x2 + 1):
            if y == 28 or x == x1 or x == x2:
                col = B[0]
            elif y == 18:
                col = B[5] if x <= 16 else (B[4] if x <= 29 else B[3])
            elif y == 27:
                col = B[1]
            else:
                if x <= 15 and y <= 22:
                    col = B[4] if (x <= 10 and y == 19) else B[3]
                elif x <= 28 and y <= 24:
                    col = B[3] if x <= 21 else B[2]
                elif x <= 35:
                    col = B[2]
                else:
                    col = B[1]
            put(img, x, y, col)

    # Gold corner brackets on all 4 corners of the front blue cover
    # Top-left front corner
    rect(img, 6, 18, 9, 21, Y[0])
    hspan(img, 7, 8, 18, Y[5])
    put(img, 7, 19, Y[4])
    put(img, 8, 19, Y[3])
    put(img, 7, 20, Y[3])

    # Top-right front corner
    rect(img, 38, 18, 41, 21, Y[0])
    hspan(img, 39, 40, 18, Y[4])
    put(img, 39, 19, Y[3])
    put(img, 40, 19, Y[2])
    put(img, 40, 20, Y[2])

    # Bottom-left front corner
    rect(img, 6, 25, 9, 28, Y[0])
    put(img, 7, 26, Y[4])
    put(img, 7, 27, Y[3])
    put(img, 8, 27, Y[3])

    # Bottom-right front corner
    rect(img, 38, 25, 41, 28, Y[0])
    put(img, 40, 26, Y[2])
    put(img, 39, 27, Y[2])
    put(img, 40, 27, Y[1])

    # Embossed gold arcane spellbook panels flanking the front clasp
    for px1, px2 in ((11, 18), (29, 36)):
        hspan(img, px1, px2, 20, Y[3] if px1 < 20 else Y[2])
        hspan(img, px1, px2, 25, B[0])
        hspan(img, px1 + 1, px2 - 1, 24, Y[2] if px1 < 20 else Y[1])
        vspan(img, px1, 20, 24, Y[3] if px1 < 20 else Y[2])
        vspan(img, px2, 20, 24, Y[1])
        # Small gold diamond arcane rune inside each cover panel
        mx = (px1 + px2) // 2
        put(img, mx, 22, Y[4] if px1 < 20 else Y[3])
        put(img, mx + 1, 22, Y[2])

    # Subtle gold spine binding bands along bottom spine edge
    for sx in (14, 19, 28, 33):
        put(img, sx, 28, Y[2])

    # 6. Ornate gold clasp hanging down over the front blue cover (x = 21..26, y = 16..25)
    # Drop shadow cast onto the front blue cover
    vspan(img, 27, 19, 22, N[0])
    vspan(img, 26, 22, 25, N[0])
    hspan(img, 23, 25, 26, N[0])

    # Clasp anchor catch on cream page edge & top hinge bending over cover
    hspan(img, 22, 25, 16, Y[0])
    hspan(img, 22, 25, 17, Y[0])
    put(img, 22, 17, Y[4])
    put(img, 23, 17, Y[5])
    put(img, 24, 17, Y[4])

    # Upper shield plate of clasp (y = 18..21, x = 21..26)
    rect(img, 21, 18, 26, 21, Y[0])
    hspan(img, 22, 24, 18, Y[5])
    put(img, 25, 18, Y[3])
    for cy in range(19, 22):
        put(img, 22, cy, Y[4])
        put(img, 23, cy, Y[3])
        put(img, 24, cy, Y[3])
        put(img, 25, cy, Y[2])
    # Embedded sapphire/keyhole detail in clasp center
    put(img, 23, 20, B[0])
    put(img, 24, 20, B[4])

    # Tapered hanging clasp tongue & tip (y = 22..25)
    for cy in (22, 23):
        put(img, 22, cy, Y[0])
        put(img, 23, cy, Y[4] if cy == 22 else Y[3])
        put(img, 24, cy, Y[2])
        put(img, 25, cy, Y[0])
    put(img, 22, 24, Y[0])
    put(img, 23, 24, Y[3])
    put(img, 24, 24, Y[1])
    put(img, 25, 24, Y[0])
    hspan(img, 23, 24, 25, Y[0])

    return img


def draw_star_sail_land_yacht():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    B = PAL["blue"]
    N = PAL["navy"]
    Y = PAL["yellow"]
    C = PAL["cream"]
    W = PAL["white"]
    ST = PAL["straw"]
    WD = PAL["wood"]
    SH = PAL["asphalt"]

    # 1. Soft opaque contact shadows under wheel, two feet, and chassis
    hspan(img, 14, 18, 27, SH[1])
    hspan(img, 15, 17, 27, SH[0])
    hspan(img, 17, 44, 29, SH[1])
    hspan(img, 18, 22, 29, SH[0])
    hspan(img, 18, 22, 30, SH[1])
    hspan(img, 37, 44, 29, SH[0])
    hspan(img, 38, 43, 30, SH[1])
    hspan(img, 23, 36, 28, SH[1])

    # 2. Far-side brass parts (behind tray & wheel for unmistakable 3/4 depth)
    # Far rear handle jutting behind on the left (higher Y than near handle)
    bline(img, 6, 13, 14, 15, Y[0])
    bline(img, 6, 14, 14, 16, Y[3])
    bline(img, 6, 15, 14, 17, Y[0])
    # Sculpted brass grip on far handle
    rect(img, 3, 12, 6, 15, Y[0])
    hspan(img, 4, 5, 13, Y[4])
    hspan(img, 4, 5, 14, Y[2])

    # Far rear brass foot (resting at y = 26..27)
    bline(img, 14, 22, 15, 26, Y[0])
    bline(img, 15, 22, 16, 26, Y[2])
    bline(img, 18, 23, 16, 26, Y[1])
    bline(img, 19, 23, 17, 26, Y[0])
    hspan(img, 15, 17, 26, Y[0])

    # Far front wheel fork strut
    bline(img, 33, 18, 39, 20, Y[0])
    bline(img, 33, 19, 39, 21, Y[2])
    bline(img, 33, 20, 39, 22, Y[0])

    # 3. Brass front wheel in 3/4 perspective (3D tire bevel + spoked ellipse + bright hub)
    wcx, wcy = 40.5, 23.8
    for y in range(18, 30):
        for x in range(35, 46):
            # Back-left 3D tire tread thickness shifted (-1.2, -0.3)
            d_back = ((x - (wcx - 1.2)) / 4.3) ** 2 + ((y - (wcy - 0.3)) / 5.3) ** 2
            d_front = ((x - wcx) / 4.3) ** 2 + ((y - wcy) / 5.3) ** 2
            if d_front <= 1.0:
                if d_front >= 0.68:
                    put(img, x, y, Y[0])
                elif d_front >= 0.34:
                    # Gleaming brass wheel rim
                    if x <= 40 and y <= 23:
                        put(img, x, y, Y[4])
                    elif x <= 42 and y <= 25:
                        put(img, x, y, Y[3])
                    else:
                        put(img, x, y, Y[2])
                else:
                    # Dark recess with brass cross-spokes
                    if abs(x - 40.5) < 0.8 or abs(y - 23.8) < 0.8:
                        put(img, x, y, Y[2])
                    else:
                        put(img, x, y, WD[0])
            elif d_back <= 1.0:
                if d_back >= 0.66:
                    put(img, x, y, Y[0])
                else:
                    put(img, x, y, Y[3] if y <= 23 else Y[1])

    # Protruding brass wheel axle hubcap
    rect(img, 39, 22, 42, 25, Y[0])
    put(img, 40, 23, Y[5])
    put(img, 41, 23, Y[4])
    put(img, 40, 24, Y[3])
    put(img, 41, 24, Y[2])

    # 4. Blue wheelbarrow tray in strict 3/4 top-down view
    # Exterior front/side tray wall (y = 17..25)
    tray_ext = [(12, 19), (33, 20), (36, 17), (35, 20), (30, 25), (15, 24)]
    ext_mask = Image.new("L", (48, 32), 0)
    ImageDraw.Draw(ext_mask).polygon(tray_ext, fill=1, outline=1)
    for y in range(16, 27):
        for x in range(11, 38):
            if ext_mask.getpixel((x, y)) > 0:
                is_edge = any(
                    ext_mask.getpixel((x + dx, y + dy)) == 0
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )
                if is_edge:
                    put(img, x, y, B[0])
                else:
                    if y <= 21 and x <= 23:
                        col = B[4] if x <= 17 else B[3]
                    elif y <= 23 and x <= 29:
                        col = B[3] if x <= 21 else B[2]
                    else:
                        col = B[1]
                    put(img, x, y, col)

    # Open 3/4 top interior plane of the blue tray (y = 15..20, clearly visible basin)
    tray_top = [(14, 15), (34, 16), (36, 17), (33, 20), (12, 19)]
    top_mask = Image.new("L", (48, 32), 0)
    ImageDraw.Draw(top_mask).polygon(tray_top, fill=1, outline=1)
    for y in range(14, 22):
        for x in range(11, 38):
            if top_mask.getpixel((x, y)) > 0:
                up0 = top_mask.getpixel((x, y - 1)) == 0
                dn0 = top_mask.getpixel((x, y + 1)) == 0
                lf0 = top_mask.getpixel((x - 1, y)) == 0
                rt0 = top_mask.getpixel((x + 1, y)) == 0
                if up0 or lf0:
                    # Far outer top outline of tray
                    put(img, x, y, B[0])
                elif dn0 or rt0:
                    # Sunlit near rolled rim separating interior basin from exterior wall
                    put(img, x, y, B[5] if x <= 25 else B[4])
                else:
                    # Deep hollow interior of blue tray
                    if y <= 17:
                        col = B[1] if x <= 24 else B[2]
                    else:
                        col = N[1] if x <= 26 else B[1]
                    put(img, x, y, col)

    # Extra crisp dark seam directly beneath the sunlit near rolled rim
    bline(img, 13, 20, 32, 21, B[2])
    bline(img, 14, 20, 22, 20, B[4])

    # 5. Near-side brass frame rail, near rear handle, near wheel fork, and near foot
    # Continuous brass chassis rail under tray connecting near handle to wheel axle
    bline(img, 5, 19, 13, 21, Y[0])
    bline(img, 5, 20, 13, 22, Y[4])
    bline(img, 5, 21, 13, 23, Y[0])

    # Sculpted brass grip on near rear handle (lower Y than far handle)
    rect(img, 2, 18, 5, 21, Y[0])
    hspan(img, 3, 4, 19, Y[5])
    hspan(img, 3, 4, 20, Y[3])

    # Near brass frame bracket & fork arm reaching front wheel hub
    bline(img, 31, 23, 39, 23, Y[0])
    bline(img, 30, 24, 39, 24, Y[4])
    bline(img, 30, 25, 39, 25, Y[0])

    # Near rear brass V-foot resting firmly at y = 29
    bline(img, 16, 24, 18, 29, Y[0])
    bline(img, 17, 24, 19, 28, Y[4])
    bline(img, 18, 24, 19, 28, Y[3])
    bline(img, 23, 25, 20, 28, Y[3])
    bline(img, 24, 25, 21, 29, Y[0])
    hspan(img, 18, 21, 29, Y[0])
    hspan(img, 19, 20, 28, Y[4])

    # 6. Brass mast socket inside the open blue tray + mast pole + rigging lines
    rect(img, 22, 17, 27, 19, Y[0])
    hspan(img, 23, 26, 18, Y[3])
    put(img, 23, 18, Y[4])

    # Vertical gleaming brass mast rising from tray socket up into the star sail
    vspan(img, 23, 12, 18, Y[0])
    vspan(img, 24, 11, 18, Y[5])
    vspan(img, 25, 11, 18, Y[3])
    vspan(img, 26, 12, 18, Y[0])

    # Taut rigging stay lines anchoring the star sail's lower arms to the tray corners
    bline(img, 19, 15, 14, 18, ST[1])
    bline(img, 31, 15, 34, 17, ST[1])

    # 7. Stiff five-pointed star sail rising over the blue tray (x = 15..34, y = 1..15)
    scx, scy = 25.0, 8.5
    star_verts = [
        (25, 1),   # P0: top point
        (28, 6),   # V0: upper-right valley
        (34, 7),   # P1: right point
        (29, 10),  # V1: lower-right valley
        (31, 15),  # P2: bottom-right point
        (25, 12),  # V2: bottom-center arch over mast
        (19, 15),  # P3: bottom-left point
        (21, 10),  # V3: lower-left valley
        (16, 6),   # P4: left point
        (22, 6),   # V4: upper-left valley
    ]

    star_mask = Image.new("L", (48, 32), 0)
    ImageDraw.Draw(star_mask).polygon(star_verts, fill=1, outline=1)
    for idx in range(len(star_verts)):
        x0, y0 = star_verts[idx]
        x1, y1 = star_verts[(idx + 1) % len(star_verts)]
        bline(star_mask, x0, y0, x1, y1, 1)

    # Subtle 1px stiff sail thickness / brass-sparred backing edge on trailing left side
    for y in range(1, 17):
        for x in range(15, 35):
            if star_mask.getpixel((x, y)) > 0 and x > 0 and star_mask.getpixel((x - 1, y)) == 0:
                if y <= 14 and x <= 25:
                    put(img, x - 1, y, Y[0] if y in (1, 6, 15) else C[0])

    # Precompute angular sector boundaries for crisp 10-facet wind-filled star shading
    vert_angles = [math.atan2(vy - scy, vx - scx) for vx, vy in star_verts]

    def sector_index(ang):
        for i in range(10):
            a1 = vert_angles[i]
            a2 = vert_angles[(i + 1) % 10]
            if a1 <= a2:
                if a1 <= ang <= a2:
                    return i
            else:
                if ang >= a1 or ang <= a2:
                    return i
        return 0

    # Facet colors ordered by the 10 sectors (i -> between star_verts[i] and star_verts[i+1])
    # Top-left lit facets glow bright cream/white; lower-right facets step down cleanly
    sector_cols = [
        C[4],  # 0: P0 -> V0 (top point, right facet)
        C[5],  # 1: V0 -> P1 (right point, upper facet)
        C[3],  # 2: P1 -> V1 (right point, lower facet)
        C[2],  # 3: V1 -> P2 (bottom-right point, right facet)
        C[4],  # 4: P2 -> V2 (bottom-right point, inner-left facet)
        C[3],  # 5: V2 -> P3 (bottom-left point, inner-right facet)
        C[5],  # 6: P3 -> V3 (bottom-left point, upper-left facet)
        C[4],  # 7: V3 -> P4 (left point, lower facet)
        C[6],  # 8: P4 -> V4 (left point, upper sunlit facet)
        C[6],  # 9: V4 -> P0 (top point, left sunlit facet)
    ]

    for y in range(0, 18):
        for x in range(14, 36):
            if star_mask.getpixel((x, y)) > 0:
                is_outline = any(
                    not (0 <= x + dx < 48 and 0 <= y + dy < 32)
                    or star_mask.getpixel((x + dx, y + dy)) == 0
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )
                if is_outline:
                    put(img, x, y, C[0])
                else:
                    ang = math.atan2(y - scy, x - scx)
                    sec = sector_index(ang)
                    col = sector_cols[sec]
                    # Extra crisp wind-sheen highlight on upper-left sunlit ridge
                    if sec in (8, 9) and (x + y <= 31):
                        col = W[6]
                    put(img, x, y, col)

    # Gleaming central brass mast clamp / boss bolting the stiff star sail to the mast
    rect(img, 24, 7, 26, 10, Y[0])
    put(img, 24, 8, Y[5])
    put(img, 25, 8, Y[4])
    put(img, 24, 9, Y[4])
    put(img, 25, 9, Y[3])

    return img


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x = idx % img.width
                y = idx // img.width
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def main():
    random.seed(16)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cloud-sole-clogs", (32, 16), draw_cloud_sole_clogs()),
        ("fa-spellbook-bathtub", (48, 32), draw_spellbook_bathtub()),
        ("fa-star-sail-land-yacht", (48, 32), draw_star_sail_land_yacht()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()