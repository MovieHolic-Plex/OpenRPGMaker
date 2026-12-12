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


PAL = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for cols in PAL.values() for rgba in cols}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(y1, y2 + 1):
        put(img, x, y, color)


def fill_rect(img, x1, y1, x2, y2, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def draw_porthole_pet_bed():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    Y = PAL["yellow"]
    G = PAL["glass"]
    N = PAL["navy"]
    INK = PAL["ink"]

    # 1. Soft opaque contact shadow under the flat porthole base
    for y in range(25, 32):
        for x in range(1, 31):
            d2 = ((x - 15.8) / 14.3) ** 2 + ((y - 24.8) / 6.4) ** 2
            if d2 <= 0.85:
                put(img, x, y, INK[0])
            elif d2 <= 1.0:
                put(img, x, y, INK[1])

    # 2. Upright open round porthole lid propped behind the bed
    lid_cx, lid_cy = 15.5, 8.2
    lid_rx, lid_ry = 9.2, 7.4
    glass_rx, glass_ry = 6.0, 4.6

    # Dog-ear latches around upright lid
    fill_rect(img, 14, 0, 17, 1, Y[0])
    put(img, 15, 0, Y[5])
    put(img, 16, 0, Y[3])
    put(img, 15, 1, Y[4])
    put(img, 16, 1, Y[2])

    fill_rect(img, 4, 7, 6, 9, Y[0])
    put(img, 5, 7, Y[5])
    put(img, 5, 8, Y[4])
    put(img, 6, 8, Y[3])

    fill_rect(img, 25, 7, 27, 9, Y[0])
    put(img, 25, 8, Y[3])
    put(img, 26, 8, Y[2])

    # 3D back-right thickness of upright lid
    for y in range(1, 16):
        for x in range(7, 27):
            d_back = ((x - (lid_cx + 1.0)) / lid_rx) ** 2 + ((y - lid_cy) / lid_ry) ** 2
            if d_back <= 1.0:
                any_out = any(
                    ((nx - (lid_cx + 1.0)) / lid_rx) ** 2 + ((ny - lid_cy) / lid_ry) ** 2 > 1.0
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                )
                put(img, x, y, Y[0] if any_out else Y[1])

    def lid_r2(px, py):
        return ((px - lid_cx) / lid_rx) ** 2 + ((py - lid_cy) / lid_ry) ** 2

    def glass_r2(px, py):
        return ((px - lid_cx) / glass_rx) ** 2 + ((py - lid_cy) / glass_ry) ** 2

    # Upright lid brass frame + reflective glass pane
    for y in range(1, 16):
        for x in range(6, 26):
            r2 = lid_r2(x, y)
            if r2 <= 1.0:
                is_outer = any(
                    lid_r2(nx, ny) > 1.0
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                )
                if is_outer:
                    put(img, x, y, Y[0])
                    continue

                gr2 = glass_r2(x, y)
                nx_n = (x - lid_cx) / lid_rx
                ny_n = (y - lid_cy) / lid_ry

                if gr2 > 1.0:
                    adj_glass = any(
                        glass_r2(nx, ny) <= 1.0
                        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                    )
                    if adj_glass:
                        put(img, x, y, Y[1] if (x + y < 24) else Y[4])
                    else:
                        lit = -(nx_n * 0.7 + ny_n * 0.7)
                        if lit > 0.55:
                            col = Y[5]
                        elif lit > 0.20:
                            col = Y[4]
                        elif lit > -0.20:
                            col = Y[3]
                        elif lit > -0.55:
                            col = Y[2]
                        else:
                            col = Y[1]
                        put(img, x, y, col)
                else:
                    recess = glass_r2(x - 1, y) > 1.0 or glass_r2(x, y - 1) > 1.0
                    if recess:
                        put(img, x, y, G[0])
                    else:
                        g_val = nx_n * 0.5 + ny_n * 0.6
                        if g_val < -0.22:
                            col = G[1]
                        elif g_val < 0.14:
                            col = G[2]
                        elif g_val < 0.42:
                            col = G[3]
                        else:
                            col = G[4]

                        diag = x + y
                        if diag == 21 and y <= 11:
                            col = G[6]
                        elif diag == 22 and y <= 11:
                            col = G[5]
                        elif diag == 25 and 7 <= y <= 11:
                            col = G[5]
                        put(img, x, y, col)

    for rx, ry in ((10, 4), (21, 4), (9, 11), (22, 11)):
        put(img, rx, ry, Y[5])
        put(img, rx, ry + 1, Y[1])

    # 3. Thick flat brass porthole bed base (3/4 horizontal ellipse + vertical cylinder front)
    top_cx, top_cy = 15.5, 20.2
    bot_cy = 23.8
    bed_rx, bed_ry = 13.5, 6.2
    well_rx, well_ry = 9.6, 4.4

    # Side dog-bolt lugs
    fill_rect(img, 1, 19, 2, 22, Y[0])
    put(img, 1, 19, Y[4])
    put(img, 2, 19, Y[5])
    put(img, 2, 20, Y[3])
    put(img, 2, 21, Y[2])

    fill_rect(img, 29, 19, 30, 22, Y[0])
    put(img, 29, 19, Y[3])
    put(img, 29, 20, Y[2])
    put(img, 29, 21, Y[1])

    def top_r2(px, py):
        return ((px - top_cx) / bed_rx) ** 2 + ((py - top_cy) / bed_ry) ** 2

    def bot_r2(px, py):
        return ((px - top_cx) / bed_rx) ** 2 + ((py - bot_cy) / bed_ry) ** 2

    def in_bed_cyl(px, py):
        if top_r2(px, py) <= 1.0 or bot_r2(px, py) <= 1.0:
            return True
        return top_cy <= py <= bot_cy and abs(px - top_cx) <= bed_rx

    def well_r2(px, py):
        return ((px - top_cx) / well_rx) ** 2 + ((py - 20.4) / well_ry) ** 2

    for y in range(13, 31):
        for x in range(2, 30):
            if not in_bed_cyl(x, y):
                continue

            is_sil = any(
                not in_bed_cyl(nx, ny)
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            )
            if is_sil:
                put(img, x, y, Y[0])
                continue

            tr2 = top_r2(x, y)
            nx_n = (x - top_cx) / bed_rx
            ny_n = (y - top_cy) / bed_ry

            if tr2 > 1.0:
                # Front cylindrical brass face
                under_rim = top_r2(x, y - 1) <= 1.0
                if under_rim:
                    put(img, x, y, Y[2] if nx_n < 0.1 else Y[1])
                else:
                    if -0.62 <= nx_n <= -0.32:
                        col = Y[5] if y <= 26 else Y[4]
                    elif -0.32 < nx_n <= 0.08:
                        col = Y[4]
                    elif nx_n < -0.62:
                        col = Y[2] if nx_n < -0.82 else Y[3]
                    elif 0.08 < nx_n <= 0.48:
                        col = Y[3]
                    elif 0.48 < nx_n <= 0.78:
                        col = Y[2]
                    else:
                        col = Y[1]
                    put(img, x, y, col)
            else:
                wr2 = well_r2(x, y)
                if wr2 > 1.0:
                    adj_well = any(
                        well_r2(nx, ny) <= 1.0
                        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                    )
                    if adj_well:
                        if y <= 20:
                            put(img, x, y, Y[0])
                        elif x < 17:
                            put(img, x, y, Y[5])
                        else:
                            put(img, x, y, Y[3])
                    else:
                        lit = -(nx_n * 0.65 + ny_n * 0.75)
                        if lit > 0.50:
                            col = Y[5]
                        elif lit > 0.14:
                            col = Y[4]
                        elif lit > -0.25:
                            col = Y[3]
                        elif lit > -0.60:
                            col = Y[2]
                        else:
                            col = Y[1]
                        put(img, x, y, col)
                else:
                    # Recessed inner brass wall of the sunken well
                    if well_r2(x, y - 1) > 1.0:
                        put(img, x, y, Y[1] if x > 17 else Y[0])
                    elif well_r2(x, y - 2) > 1.0:
                        put(img, x, y, Y[2] if x > 17 else Y[1])
                    else:
                        put(img, x, y, Y[2])

    # 4. Sunken plump navy cushion inside the well
    cush_cx, cush_cy = 15.5, 21.7
    cush_rx, cush_ry = 9.3, 3.8

    def cush_r2(px, py):
        return ((px - cush_cx) / cush_rx) ** 2 + ((py - cush_cy) / cush_ry) ** 2

    for y in range(17, 26):
        for x in range(5, 26):
            if well_r2(x, y) <= 1.0 and cush_r2(x, y) <= 1.0:
                top_edge = cush_r2(x, y - 1) > 1.0 or well_r2(x - 1, y) > 1.0 or well_r2(x + 1, y) > 1.0
                bottom_tuck = well_r2(x, y + 1) > 1.0
                if top_edge or bottom_tuck:
                    put(img, x, y, N[0])
                else:
                    cnx = (x - cush_cx) / cush_rx
                    cny = (y - cush_cy) / cush_ry
                    dome = 1.0 - (cnx * cnx + cny * cny)
                    light = -(cnx * 0.55 + cny * 0.65)
                    score = dome * 0.55 + light * 0.55
                    if score > 0.62:
                        col = N[5]
                    elif score > 0.35:
                        col = N[4]
                    elif score > 0.08:
                        col = N[3]
                    elif score > -0.18:
                        col = N[2]
                    else:
                        col = N[1]
                    put(img, x, y, col)

    # Quilted center dimple and soft pillow creases on navy cushion
    put(img, 15, 21, N[0])
    put(img, 16, 21, N[1])
    for px, py, c in (
        (13, 20, N[2]), (14, 20, N[1]),
        (17, 20, N[1]), (18, 20, N[2]),
        (13, 22, N[1]), (14, 22, N[1]),
        (17, 22, N[1]), (18, 22, N[1]),
        (11, 20, N[5]), (12, 19, N[5]), (13, 19, N[5]),
        (17, 19, N[4]), (18, 19, N[4]), (12, 21, N[4]),
    ):
        if well_r2(px, py) <= 1.0 and cush_r2(px, py) <= 1.0:
            put(img, px, py, c)

    # Hinges at back connecting flat porthole ring to upright lid
    for hx in (12, 18):
        fill_rect(img, hx, 13, hx + 1, 15, Y[0])
        put(img, hx, 13, Y[5])
        put(img, hx + 1, 13, Y[4])
        put(img, hx, 14, Y[4])
        put(img, hx + 1, 14, Y[3])
        put(img, hx, 15, Y[2])
        put(img, hx + 1, 15, Y[1])

    # Front dog-latch brackets and flange rivets
    fill_rect(img, 6, 25, 9, 28, Y[0])
    fill_rect(img, 7, 25, 8, 27, Y[4])
    put(img, 7, 25, Y[5])
    put(img, 8, 27, Y[3])

    fill_rect(img, 22, 25, 25, 28, Y[0])
    fill_rect(img, 23, 25, 24, 27, Y[2])
    put(img, 23, 25, Y[3])
    put(img, 24, 27, Y[1])

    for bx, by in ((4, 20), (27, 20), (8, 16), (23, 16), (12, 25), (19, 25)):
        put(img, bx, by, Y[5])
        put(img, bx + 1, by, Y[1])

    return img


def draw_captains_sewing_bird_statue():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    S = PAL["ibushi"]
    B = PAL["cha"]
    C = PAL["cream"]
    ST = PAL["steel"]
    INK = PAL["ink"]

    # 1. Soft opaque contact shadow under the square plinth
    hline(img, 5, 27, 47, INK[1])
    fill_rect(img, 4, 45, 28, 46, INK[0])
    put(img, 3, 45, INK[1])
    put(img, 29, 45, INK[1])
    put(img, 3, 46, INK[1])
    put(img, 29, 46, INK[1])

    # 2. Square stone plinth in 3/4 top-down view (top plane y=29..35, front face y=36..45)
    # Top horizontal slab
    fill_rect(img, 4, 29, 27, 37, S[0])
    for y in range(30, 35):
        for x in range(5, 27):
            if x <= 11 and y <= 32:
                col = S[6]
            elif x <= 19:
                col = S[5]
            else:
                col = S[4]
            put(img, x, y, col)

    # Subtle stone speckles on top corners
    put(img, 6, 31, S[7])
    put(img, 24, 33, S[3])

    # Cast shadow on plinth top plane beneath cross-legged sailor
    fill_rect(img, 7, 31, 24, 34, S[2])
    fill_rect(img, 9, 32, 22, 34, S[1])

    # Front lip highlight and overhanging cornice face
    hline(img, 5, 13, 35, S[7])
    hline(img, 14, 21, 35, S[6])
    hline(img, 22, 26, 35, S[5])

    hline(img, 5, 13, 36, S[5])
    hline(img, 14, 21, 36, S[4])
    hline(img, 22, 26, 36, S[3])
    hline(img, 4, 27, 37, S[0])

    # Plinth shaft front face with recessed panel and bronze nameplate
    fill_rect(img, 5, 38, 26, 42, S[0])
    hline(img, 6, 25, 38, S[1])
    fill_rect(img, 6, 39, 7, 42, S[4])
    fill_rect(img, 24, 39, 25, 42, S[2])

    fill_rect(img, 8, 39, 23, 42, S[3])
    hline(img, 8, 23, 39, S[1])
    vline(img, 8, 39, 42, S[1])
    hline(img, 9, 23, 42, S[4])
    vline(img, 23, 40, 42, S[4])

    # Small bronze plaque on plinth shaft
    fill_rect(img, 12, 40, 19, 41, B[0])
    hline(img, 13, 16, 40, B[6])
    hline(img, 17, 18, 40, B[4])
    hline(img, 13, 18, 41, B[3])

    # Stepped base molding
    fill_rect(img, 4, 43, 27, 45, S[0])
    hline(img, 5, 14, 43, S[6])
    hline(img, 15, 21, 43, S[5])
    hline(img, 22, 26, 43, S[4])

    hline(img, 5, 14, 44, S[4])
    hline(img, 15, 21, 44, S[3])
    hline(img, 22, 26, 44, S[2])

    # 3. Sculpted bronze cross-legged sailor with raised elbow above cap and broad sailcloth fold
    sailor_rows = [
        ".000...................",  # y=02: raised elbow peak (4px above cap!)
        "07650..................",  # y=03
        "065540.................",  # y=04
        "0540540................",  # y=05
        "0530.0530..00000.......",  # y=06: cap crown top begins at x=15..19
        "0530.0640.0676540......",  # y=07: 3/4 oval cap crown top plane
        "0530..050066554320.....",  # y=08: pinched sewing hand + cap crown
        "0530...0.023262210.....",  # y=09: cap band + badge
        ".0530..N.004443300.....",  # y=10: needle glint + cap visor
        ".0530..n..0214120......",  # y=11: needle tip + shaded eyes/brow
        "..0530....0436320......",  # y=12: cheeks + bronze nose
        "..05420...0455420......",  # y=13: mustache + beard
        "...054400004433200.....",  # y=14: shoulders + beard
        "....055454033220430....",  # y=15: sailor collar + lower beard
        ".....055456000044320...",  # y=16: lapels + beard outline
        "......05445212433320...",  # y=17: V-neck peacoat
        "......054443133320430..",  # y=18
        "......0446332532204320.",  # y=19: double-breasted buttons + right elbow
        "......0444332332104320.",  # y=20
        "......0436332522044310.",  # y=21: lower buttons + right forearm
        "......033332222055420..",  # y=22: right hand reaching onto lap
        ".....0ccccccccc05430...",  # y=23: sailcloth top edge + fingers gripping fold
        "....0chihghgfgfc000c0..",  # y=24: broad sailcloth across lap
        "...04chihgfhgfefgfec30.",  # y=25: thighs + upper sailcloth fold
        "..054cghgfeghgfefedc430",  # y=26: wide crossed knees + folded cloth
        ".0653cggfedfghgfedc4320",  # y=27
        ".06530cdddddfgfddc04320",  # y=28: distinct horizontal fold overhang crease
        ".05432chhgfeghgfec33210",  # y=29: lower broad sailcloth drape
        ".04432chgfeghgfedc32210",  # y=30
        "..0332cggfdegffdec2210.",  # y=31
        "..04310cgfdfgfedc03210.",  # y=32: tucked boots peeking under knees
        "...0322cfedfgfdec2210..",  # y=33
        "....000cfedefedcc000...",  # y=34: sailcloth turning over front plinth lip
        "........cfedfedc.......",  # y=35: vertical draped apron fold
        "........ceedfec........",  # y=36
        ".........cedec.........",  # y=37
        "..........ccc..........",  # y=38: cloth hem above nameplate
    ]

    char_map = {
        "0": B[0], "1": B[1], "2": B[2], "3": B[3],
        "4": B[4], "5": B[5], "6": B[6], "7": B[7],
        "c": C[0], "d": C[1], "e": C[2], "f": C[3],
        "g": C[4], "h": C[5], "i": C[6],
        "N": ST[5], "n": ST[0],
    }

    for dy, row in enumerate(sailor_rows):
        if len(row) != 23:
            raise RuntimeError(f"Row width mismatch at dy={dy}: {len(row)}")
        y = 2 + dy
        for dx, ch in enumerate(row):
            if ch != ".":
                put(img, 4 + dx, y, char_map[ch])

    return img


def draw_cork_soled_deck_clogs():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    K = PAL["kuro"]
    C = PAL["cream"]
    INK = PAL["ink"]

    # Each clog is 15x13 px: broad rounded tar-black toe vamp on left, deep oval foot opening
    # on right, and thick pale cork platform sole exposed beneath.
    clog_template_1 = [
        "...000000......",  # ly=00: broad rounded toe top outline
        ".004554300000..",  # ly=01: top-left lit toe dome + oval collar back rim
        "04554320001120.",  # ly=02: toe vamp + deep oval opening cavity row 1
        "044332001122130",  # ly=03: toe vamp + deep oval opening cavity row 2
        "033222001222120",  # ly=04: toe vamp + deep oval opening cavity row 3
        "022223334433210",  # ly=05: toe curve + lit front collar rim of oval opening
        "01211100000000.",  # ly=06: lower tar toe wall + dark collar welt seam
        "000000ihggfgfe0",  # ly=07: tar toe welt + exposed pale cork platform under opening
        "ciihgfggfggffe0",  # ly=08: full-length pale cork platform sole
        "chgfggfgfegfed0",  # ly=09: thick pale cork platform with natural cork flecks
        ".cgfffccffefdc.",  # ly=10: front platform rocker + arch notch + cork heel block
        "..ccccsscccccT.",  # ly=11: dark cork bottom outline + arch contact shadow
        "..TsssssssssssT",  # ly=12: soft opaque contact shadow
    ]

    clog_template_2 = [
        "...000000......",
        ".004554300000..",
        "04554320001120.",
        "044332001122130",
        "033222001222120",
        "022223334433210",
        "01211100000000.",
        "000000iihgfgfe0",
        "ciihggfgfgfefe0",
        "chgffgfgffefdd0",
        ".cgfffccfeffdc.",
        "..ccccsscccccT.",
        "..TsssssssssssT",
    ]

    char_map = {
        "0": K[0], "1": K[1], "2": K[2], "3": K[3], "4": K[4], "5": K[5],
        "c": C[0], "d": C[1], "e": C[2], "f": C[3], "g": C[4], "h": C[5], "i": C[6],
        "s": INK[0], "T": INK[1],
    }

    # Draw contact shadows first, then clog bodies resting heel (x=15) to toe (x=16)
    placements = [(1, 1, clog_template_1), (16, 2, clog_template_2)]
    for ox, oy, tmpl in placements:
        for dy, row in enumerate(tmpl):
            if len(row) != 15:
                raise RuntimeError(f"Clog row width mismatch: {len(row)}")
            for dx, ch in enumerate(row):
                if ch in ("s", "T"):
                    put(img, ox + dx, oy + dy, char_map[ch])

    for ox, oy, tmpl in placements:
        for dy, row in enumerate(tmpl):
            for dx, ch in enumerate(row):
                if ch not in (".", "s", "T"):
                    put(img, ox + dx, oy + dy, char_map[ch])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % img.width
            y = idx // img.width
            raise ValueError(
                f"{sprite_id}: pixel #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette"
            )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-porthole-pet-bed", (32, 32), draw_porthole_pet_bed()),
        ("fa-captains-sewing-bird-statue", (32, 48), draw_captains_sewing_bird_statue()),
        ("fa-cork-soled-deck-clogs", (32, 16), draw_cork_soled_deck_clogs()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()