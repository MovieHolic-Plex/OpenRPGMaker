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
ALLOWED_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def put(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def clean_mask(mask, w, h, passes=2):
    m = [row[:] for row in mask]
    for _ in range(passes):
        changed = False
        nxt = [row[:] for row in m]
        for y in range(h):
            for x in range(w):
                if not m[y][x]:
                    continue
                nb = 0
                if x > 0 and m[y][x - 1]:
                    nb += 1
                if x + 1 < w and m[y][x + 1]:
                    nb += 1
                if y > 0 and m[y - 1][x]:
                    nb += 1
                if y + 1 < h and m[y + 1][x]:
                    nb += 1
                if nb <= 1:
                    nxt[y][x] = False
                    changed = True
        m = nxt
        if not changed:
            break
    return m


def is_border(mask, w, h, x, y):
    if not mask[y][x]:
        return False
    if x == 0 or x == w - 1 or y == 0 or y == h - 1:
        return True
    return not (mask[y - 1][x] and mask[y + 1][x] and mask[y][x - 1] and mask[y][x + 1])


def cylinder_mask(w, h, cx, cy_top, cy_bot, rx, ry):
    mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            in_top = ((x - cx) / rx) ** 2 + ((y - cy_top) / ry) ** 2 <= 1.0
            in_bot = ((x - cx) / rx) ** 2 + ((y - cy_bot) / ry) ** 2 <= 1.0
            in_mid = abs(x - cx) <= rx and cy_top <= y <= cy_bot
            if in_top or in_bot or in_mid:
                mask[y][x] = True
    return clean_mask(mask, w, h)


def draw_hatbox_stack():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    cream = PAL["cream"]
    yellow = PAL["yellow"]
    midori = PAL["midori"]
    pink = PAL["pink"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow under lower box
    for y in range(23, 31):
        for x in range(5, 31):
            d = ((x - 18.0) / 11.8) ** 2 + ((y - 27.3) / 3.1) ** 2
            if d <= 1.0:
                put(px, w, h, x, y, ink[0] if d <= 0.68 else pavement[0])

    # 2. Lower oval hatbox body (striped cream)
    b1_cx, b1_top, b1_bot, b1_rx, b1_ry = 17.5, 18.0, 25.4, 10.5, 3.6
    m_b1 = cylinder_mask(w, h, b1_cx, b1_top, b1_bot, b1_rx, b1_ry)
    for y in range(h):
        for x in range(w):
            if not m_b1[y][x]:
                continue
            if is_border(m_b1, w, h, x, y):
                put(px, w, h, x, y, cream[0])
                continue
            nx = (x - b1_cx) / b1_rx
            if nx < -0.76:
                idx = 2
            elif nx < -0.52:
                idx = 4
            elif nx < -0.15:
                idx = 5
            elif nx < 0.25:
                idx = 4
            elif nx < 0.60:
                idx = 3
            elif nx < 0.84:
                idx = 2
            else:
                idx = 1

            # Subtle vertical hatbox stripes
            if (x - 7) % 3 == 0:
                idx = max(1, idx - 1)
            elif idx == 5 and y <= 23 and (x - 7) % 3 == 1:
                idx = 6

            # Cast shadow directly under overhanging mustard lid
            lid_nx = min(1.0, abs(x - 17.5) / 11.7)
            y_lid_edge = 18.8 + 3.8 * math.sqrt(max(0.0, 1.0 - lid_nx * lid_nx))
            overhang_depth = 1.6 + (0.6 if x > 18 else 0.0)
            if y <= y_lid_edge + overhang_depth:
                idx = max(1, idx - 2)

            put(px, w, h, x, y, cream[idx])

    # 3. Overhanging mustard lid on lower hatbox
    l1_cx, l1_top, l1_bot, l1_rx, l1_ry = 17.5, 16.4, 18.8, 11.7, 3.8
    m_l1 = cylinder_mask(w, h, l1_cx, l1_top, l1_bot, l1_rx, l1_ry)
    for y in range(h):
        for x in range(w):
            if not m_l1[y][x]:
                continue
            if is_border(m_l1, w, h, x, y):
                put(px, w, h, x, y, yellow[0])
                continue

            nx = (x - l1_cx) / l1_rx
            top_d = ((x - l1_cx) / (l1_rx - 0.6)) ** 2 + ((y - l1_top) / (l1_ry - 0.4)) ** 2

            if top_d <= 1.0:
                # Top plane of mustard lid
                idx = 4 if (x - l1_cx) + (y - l1_top) * 1.5 < 1.5 else 3
                if top_d > 0.72 and y >= l1_top and nx < 0.15:
                    idx = 5
                # Cast shadow from off-center upper hatbox onto mustard lid
                sh_d = ((x - 13.5) / 9.2) ** 2 + ((y - 15.8) / 3.2) ** 2
                if sh_d <= 0.88:
                    idx = 1
                elif sh_d <= 1.18:
                    idx = min(idx, 2)
            else:
                # Vertical front rim of mustard lid
                if nx < -0.72:
                    idx = 2
                elif nx < -0.18:
                    idx = 4
                elif nx < 0.25:
                    idx = 3
                elif nx < 0.65:
                    idx = 2
                else:
                    idx = 1
                # Lit top-front arris bevel
                if top_d <= 1.32 and y >= l1_top and -0.65 <= nx <= 0.10:
                    idx = 5

            put(px, w, h, x, y, yellow[idx])

    # 4. Off-center upper oval hatbox (sage midori)
    b2_cx, b2_top, b2_bot, b2_rx, b2_ry = 12.0, 10.2, 15.2, 8.4, 2.8
    m_b2 = cylinder_mask(w, h, b2_cx, b2_top, b2_bot, b2_rx, b2_ry)
    for y in range(h):
        for x in range(w):
            if not m_b2[y][x]:
                continue
            if is_border(m_b2, w, h, x, y):
                put(px, w, h, x, y, midori[0])
                continue

            nx = (x - b2_cx) / b2_rx
            open_d = ((x - b2_cx) / (b2_rx - 1.2)) ** 2 + ((y - b2_top) / (b2_ry - 0.8)) ** 2
            rim_d = ((x - b2_cx) / (b2_rx - 0.3)) ** 2 + ((y - b2_top) / (b2_ry - 0.1)) ** 2

            if open_d <= 1.0:
                idx = 0 if x < b2_cx + 1 else 1
            elif rim_d <= 1.05:
                idx = 6 if nx < -0.1 else (5 if nx < 0.4 else 3)
            else:
                if nx < -0.72:
                    idx = 3
                elif nx < -0.22:
                    idx = 5
                elif nx < 0.20:
                    idx = 4
                elif nx < 0.58:
                    idx = 3
                elif nx < 0.82:
                    idx = 2
                else:
                    idx = 1

                # Subtle horizontal box trim band near middle
                y_front_curve = b2_top + 2.5 + b2_ry * math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx)))
                if abs(y - y_front_curve) <= 0.55:
                    idx = min(6, idx + 1)

                # Cast shadow from overhanging plum hat brim
                brim_nx = (x - 14.8) / 10.5
                if abs(brim_nx) <= 1.0:
                    by_off = 0.14 * (x - 14.8) - 0.45 * math.cos(brim_nx * math.pi)
                    y_brim_bot = 8.8 + 1.1 + by_off + 3.5 * math.sqrt(max(0.0, 1.0 - brim_nx * brim_nx))
                    if y <= y_brim_bot + 1.8:
                        idx = max(1, idx - 2)

            put(px, w, h, x, y, midori[idx])

    # 5. Broad brim of plum felt hat protruding from top box
    br_cx, br_cy, br_rx, br_ry = 14.8, 8.7, 10.5, 3.5
    m_brim = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            bnx = (x - br_cx) / br_rx
            if abs(bnx) > 1.02:
                continue
            clamped = max(-1.0, min(1.0, bnx))
            y_off = 0.14 * (x - br_cx) - 0.45 * math.cos(clamped * math.pi)
            d_top = bnx * bnx + ((y - (br_cy + y_off)) / br_ry) ** 2
            d_bot = bnx * bnx + ((y - (br_cy + 1.1 + y_off)) / br_ry) ** 2
            if d_top <= 1.0 or d_bot <= 1.0:
                m_brim[y][x] = True
    m_brim = clean_mask(m_brim, w, h)

    for y in range(h):
        for x in range(w):
            if not m_brim[y][x]:
                continue
            if is_border(m_brim, w, h, x, y):
                put(px, w, h, x, y, pink[0])
                continue

            bnx = (x - br_cx) / br_rx
            clamped = max(-1.0, min(1.0, bnx))
            y_off = 0.14 * (x - br_cx) - 0.45 * math.cos(clamped * math.pi)
            yc = br_cy + y_off

            if bnx < -0.30:
                idx = 3
            elif bnx < 0.25:
                idx = 2
            elif bnx < 0.68:
                idx = 2 if y < yc + 1.5 else 1
            else:
                idx = 1

            # Soft lit top-left felt highlight & rolled front-left brim edge
            if bnx < -0.05 and y >= yc + 1.2:
                idx = 4
            elif -0.75 <= bnx <= -0.20 and y <= yc:
                idx = 4

            # Cast shadow from crown onto right/back-right of brim
            cr_sh = ((x - 15.8) / 5.8) ** 2 + ((y - 8.1) / 2.2) ** 2
            if cr_sh <= 1.0 and x > 14:
                idx = 1

            put(px, w, h, x, y, pink[idx])

    # 6. Sculpted plum felt crown + cream silk hatband
    cr_cx, cr_top_y, cr_bot_y = 14.5, 3.4, 7.5
    rx_top, ry_top = 4.0, 1.4
    rx_bot, ry_bot = 5.2, 1.9
    m_crown = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            d_t = ((x - cr_cx) / rx_top) ** 2 + ((y - cr_top_y) / ry_top) ** 2
            d_b = ((x - cr_cx) / rx_bot) ** 2 + ((y - cr_bot_y) / ry_bot) ** 2
            in_cone = False
            if cr_top_y <= y <= cr_bot_y:
                t = (y - cr_top_y) / (cr_bot_y - cr_top_y)
                rx_y = rx_top + t * (rx_bot - rx_top)
                if abs(x - cr_cx) <= rx_y:
                    in_cone = True
            if d_t <= 1.0 or (d_b <= 1.0 and y >= cr_bot_y - 0.5) or in_cone:
                m_crown[y][x] = True
    m_crown = clean_mask(m_crown, w, h)

    for y in range(h):
        for x in range(w):
            if not m_crown[y][x]:
                continue
            cnx = (x - cr_cx) / rx_bot
            c_clamped = max(-1.0, min(1.0, cnx))
            y_base_front = cr_bot_y + ry_bot * math.sqrt(max(0.0, 1.0 - c_clamped * c_clamped))
            is_band = (y_base_front - 1.9 <= y <= y_base_front - 0.4) and (y >= 6)

            if is_border(m_crown, w, h, x, y):
                # Keep bottom junction inside the brim soft crease rather than harsh box line
                if y >= cr_bot_y and m_brim[min(h - 1, y + 1)][x]:
                    put(px, w, h, x, y, cream[1] if is_band else pink[1])
                else:
                    put(px, w, h, x, y, cream[0] if is_band else pink[0])
                continue

            if is_band:
                if cnx < -0.35:
                    b_idx = 5
                elif cnx < 0.15:
                    b_idx = 4
                elif cnx < 0.55:
                    b_idx = 3
                else:
                    b_idx = 2
                put(px, w, h, x, y, cream[b_idx])
                continue

            # Top felt pinch crease & rounded crown sides
            d_top_oval = ((x - cr_cx) / (rx_top - 0.4)) ** 2 + ((y - cr_top_y) / (ry_top - 0.2)) ** 2
            if d_top_oval <= 1.0:
                if abs(y - cr_top_y) <= 0.55 and abs(x - cr_cx) <= 1.8:
                    idx = 1 if x > cr_cx else 2
                elif x < cr_cx + 0.5:
                    idx = 4
                else:
                    idx = 3
            else:
                if cnx < -0.32:
                    idx = 4
                elif cnx < 0.12:
                    idx = 3
                elif cnx < 0.52:
                    idx = 2
                else:
                    idx = 1

            put(px, w, h, x, y, pink[idx])

    return img


def draw_pasta_nests():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    darkwood = PAL["darkwood"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Contact shadow under dark wooden board
    for x in range(3, 30):
        put(px, w, h, x, 15, ink[0] if 4 <= x <= 28 else pavement[0])
    put(px, w, h, 30, 14, pavement[0])

    # 2. Dark wooden board in 3/4 top-down view (top surface y=3..12, front slab y=13..14)
    def board_bounds(y):
        t = max(0.0, min(1.0, (y - 3.0) / 9.0))
        xl = int(round(2.2 - 1.2 * t))
        xr = int(round(28.8 + 1.2 * t))
        return xl, xr

    for y in range(3, 13):
        xl, xr = board_bounds(y)
        for x in range(xl, xr + 1):
            if y == 3 or x == xl or x == xr:
                put(px, w, h, x, y, darkwood[0])
            elif y == 12:
                # Lit front top bevel arris
                idx = 4 if x < 16 else (3 if x < 25 else 2)
                put(px, w, h, x, y, darkwood[idx])
            else:
                idx = 3 if (x + y * 1.4 < 28) else 2
                if y == 4 and x < 22:
                    idx = 5 if x < 8 else 4
                elif x == xl + 1 and y < 11:
                    idx = 4
                # Subtle horizontal wood grain streaks
                elif (y in (6, 9) and (x + y * 3) % 7 in (0, 1)):
                    idx = min(4, idx + 1)
                elif (y in (7, 10) and (x + y * 5) % 8 == 0):
                    idx = max(1, idx - 1)
                put(px, w, h, x, y, darkwood[idx])

    # Front vertical thickness face of board (y=13) and bottom outline (y=14)
    for x in range(1, 31):
        if x in (1, 30):
            put(px, w, h, x, 13, darkwood[0])
        else:
            idx = 2 if x < 16 else 1
            if x % 6 == 0:
                idx = max(1, idx - 1)
            put(px, w, h, x, 13, darkwood[idx])
    for x in range(2, 30):
        put(px, w, h, x, 14, darkwood[0])

    # 3. Three golden ribbon noodle nests with clearly open centers
    nest_left = [
        "..00000..",
        ".0554240.",
        "054100130",
        "053hhh140",
        "042hhb130",
        "035542420",
        "044315410",
        "023443210",
        ".0431320.",
        "..00000..",
    ]
    nest_mid = [
        "..000000..",
        ".05454230.",
        "0541000130",
        "053hhhh140",
        "042hhbb130",
        "0245542420",
        "0443215410",
        "0332443210",
        ".01332320.",
        "..000000..",
    ]
    nest_right = [
        "..00000..",
        ".0455320.",
        "054100130",
        "053hhh130",
        "042hhb140",
        "045424420",
        "034542310",
        "023343210",
        ".0132330.",
        "..00000..",
    ]

    placements = [
        (2, 2, nest_left),
        (11, 1, nest_mid),
        (21, 2, nest_right),
    ]

    # Cast shadows of nests onto dark board top plane
    for ox, oy, grid in placements:
        for dy, row in enumerate(grid):
            for dx, ch in enumerate(row):
                if ch == ".":
                    continue
                sx, sy = ox + dx + 1, oy + dy + 1
                if 4 <= sy <= 11:
                    xl, xr = board_bounds(sy)
                    if xl < sx < xr:
                        put(px, w, h, sx, sy, darkwood[1])

    # Stamp golden pasta coils
    cmap = {
        "0": yellow[0],
        "1": yellow[1],
        "2": yellow[2],
        "3": yellow[3],
        "4": yellow[4],
        "5": yellow[5],
        "h": darkwood[0],
        "b": darkwood[2],
    }
    for ox, oy, grid in placements:
        for dy, row in enumerate(grid):
            for dx, ch in enumerate(row):
                if ch != ".":
                    put(px, w, h, ox + dx, oy + dy, cmap[ch])

    return img


def render_scallop_shell(px, w, h, hx, hy, r_base, tilt_rad, half_span, num_ribs, lobe_amp, pink):
    mask = [[False] * w for _ in range(h)]
    ang_center = -0.5 * math.pi + tilt_rad

    for y in range(h):
        for x in range(w):
            dx = x - hx
            dy = y - hy
            r = math.hypot(dx, dy * 1.05)
            if r < 2.2:
                continue
            ang = math.atan2(dy * 1.05, dx)
            diff = (ang - ang_center + math.pi) % (2.0 * math.pi) - math.pi
            u = diff / half_span
            if abs(u) > 1.0:
                continue
            rib_phase = (u + 1.0) * 0.5 * num_ribs
            lobe = abs(math.sin(rib_phase * math.pi))
            r_max = r_base + lobe_amp * lobe - 0.6 * (u * u)
            if r <= r_max:
                mask[y][x] = True

    mask = clean_mask(mask, w, h)

    # Subtle 1px dark cast shadow onto background shells before painting this shell
    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            for sx, sy in ((x + 1, y + 1), (x - 1, y + 1)):
                if 0 <= sx < w and 0 <= sy < h and not mask[sy][sx]:
                    cur = px[sx, sy]
                    if cur[3] == 255 and cur in pink[2:]:
                        px[sx, sy] = pink[1]

    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            if is_border(mask, w, h, x, y):
                put(px, w, h, x, y, pink[0])
                continue

            dx = x - hx
            dy = y - hy
            r = math.hypot(dx, dy * 1.05)
            ang = math.atan2(dy * 1.05, dx)
            diff = (ang - ang_center + math.pi) % (2.0 * math.pi) - math.pi
            u = diff / half_span
            rib_phase = (u + 1.0) * 0.5 * num_ribs
            lobe = abs(math.sin(rib_phase * math.pi))
            r_max = r_base + lobe_amp * lobe - 0.6 * (u * u)

            # 3/4 lit top scalloped rim thickness
            if r >= r_max - 1.35:
                idx = 5 if u < 0.22 else 4
            else:
                s = rib_phase % 1.0
                # Radial flute valleys vs top-left-lit rib slopes
                if s < 0.17 or s > 0.85:
                    idx = 2 if u < 0.05 else 1
                elif s < 0.52:
                    idx = 5 if (u < 0.05 and r > r_base * 0.52) else 4
                else:
                    idx = 3 if u < 0.15 else 2

                # Subtle concentric shell growth rings & deep base shadow inside basket
                if int(round(r)) in (7, 10) and idx >= 3:
                    idx -= 1
                if r < r_base * 0.44:
                    idx = max(1, idx - 1)

            put(px, w, h, x, y, pink[idx])


def draw_wicker_demi_clam():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    cedar = PAL["cedar"]
    pink = PAL["pink"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadow under basket base
    for y in range(25, 31):
        for x in range(5, 27):
            d = ((x - 15.5) / 10.2) ** 2 + ((y - 28.0) / 2.4) ** 2
            if d <= 1.0:
                put(px, w, h, x, y, ink[0] if d <= 0.68 else pavement[0])

    # 2. Back braided willow rim & dark open basket interior
    m_back = [[False] * w for _ in range(h)]
    for y in range(9, 18):
        for x in range(2, 30):
            nx = (x - 15.5) / 13.5
            if abs(nx) > 1.0:
                continue
            y_back = 14.5 - 3.6 * math.sqrt(max(0.0, 1.0 - nx * nx))
            if abs(y - y_back) <= 1.65:
                m_back[y][x] = True
    m_back = clean_mask(m_back, w, h, passes=1)

    for y in range(h):
        for x in range(w):
            if not m_back[y][x]:
                continue
            if is_border(m_back, w, h, x, y):
                put(px, w, h, x, y, cedar[0])
            else:
                twist = (x - y) % 4
                idx = 2 if twist == 0 else (5 if x < 16 else 4)
                put(px, w, h, x, y, cedar[idx])

    # Dark interior hollow of the willow basket
    for y in range(11, 20):
        for x in range(3, 29):
            d_in = ((x - 15.5) / 12.2) ** 2 + ((y - 15.5) / 3.8) ** 2
            if d_in <= 1.0:
                put(px, w, h, x, y, cedar[0] if y < 15 or x > 18 else cedar[1])

    # 3. Three large upright pink scallop shells rising above the basket
    # Back-center tallest shell
    render_scallop_shell(
        px, w, h,
        hx=15.5, hy=17.6, r_base=14.3, tilt_rad=0.0,
        half_span=0.58, num_ribs=5, lobe_amp=1.35, pink=pink,
    )
    # Front-left angled shell
    render_scallop_shell(
        px, w, h,
        hx=10.2, hy=19.8, r_base=13.2, tilt_rad=-0.22,
        half_span=0.56, num_ribs=5, lobe_amp=1.30, pink=pink,
    )
    # Front-right angled shell
    render_scallop_shell(
        px, w, h,
        hx=20.8, hy=19.8, r_base=13.2, tilt_rad=0.22,
        half_span=0.56, num_ribs=5, lobe_amp=1.30, pink=pink,
    )

    # 4. Low woven willow basket front bowl
    def front_braid_y(x):
        nx = min(1.0, abs(x - 15.5) / 13.5)
        return 14.5 + 4.2 * math.sqrt(max(0.0, 1.0 - nx * nx))

    def wall_half_width(y):
        t = max(0.0, (y - 15.0) / 13.3)
        if t >= 1.0:
            return 0.0
        return 12.6 * math.sqrt(max(0.0, 1.0 - (t ** 2.3)))

    m_wall = [[False] * w for _ in range(h)]
    for y in range(15, 29):
        rx_w = wall_half_width(y)
        for x in range(2, 30):
            if y >= front_braid_y(x) and abs(x - 15.5) <= rx_w:
                m_wall[y][x] = True
    m_wall = clean_mask(m_wall, w, h)

    for y in range(h):
        for x in range(w):
            if not m_wall[y][x]:
                continue
            if is_border(m_wall, w, h, x, y):
                put(px, w, h, x, y, cedar[0])
                continue

            rx_w = max(1.0, wall_half_width(y))
            nx = (x - 15.5) / rx_w
            if nx < -0.74:
                base = 3
            elif nx < -0.10:
                base = 4
            elif nx < 0.35:
                base = 3
            elif nx < 0.72:
                base = 2
            else:
                base = 1

            if y >= 26:
                base = max(1, base - 1)

            # Over-and-under willow wicker weave pattern
            cell = (x - 3) // 3
            on_stake = ((x - 3) % 3 == 0)
            parity = (y + cell) % 2
            if on_stake:
                idx = min(5, base + 1) if parity == 0 else max(1, base - 1)
            else:
                idx = min(5, base + 1) if parity == 1 else max(1, base - (1 if y % 2 == 1 else 0))

            # Overhang shadow directly beneath the thick front braid
            if y <= front_braid_y(x) + 2.8:
                idx = 1 if x > 18 else max(1, min(idx, 2))

            put(px, w, h, x, y, cedar[idx])

    # 5. Thick braided front willow rim wrapping across the shells
    m_braid = [[False] * w for _ in range(h)]
    for y in range(12, 23):
        for x in range(2, 30):
            yb = front_braid_y(x)
            if abs(y - yb) <= 2.25:
                m_braid[y][x] = True
    m_braid = clean_mask(m_braid, w, h, passes=1)

    for y in range(h):
        for x in range(w):
            if not m_braid[y][x]:
                continue
            if is_border(m_braid, w, h, x, y):
                put(px, w, h, x, y, cedar[0])
                continue

            yb = front_braid_y(x)
            dy_rel = y - yb
            if x < 6:
                base = 4
            elif x < 17:
                base = 5
            elif x < 24:
                base = 4
            else:
                base = 3

            # Chunky diagonal rope-plait segments across the 3px interior
            twist = (x + int(round(dy_rel))) % 4
            if twist == 0:
                idx = max(1, base - 3)
            elif twist == 1:
                idx = min(6, base + 1) if dy_rel <= 0.35 else base
            elif twist == 2:
                idx = base if dy_rel <= 0.45 else max(2, base - 1)
            else:
                idx = max(1, base - 1) if dy_rel <= 0.0 else max(1, base - 2)

            put(px, w, h, x, y, cedar[idx])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-hatbox-stack", (32, 32), draw_hatbox_stack()),
        ("fa-market-pasta-nests", (32, 16), draw_pasta_nests()),
        ("fa-market-wicker-demi-clam", (32, 32), draw_wicker_demi_clam()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()