import math
import os
import pathlib
import random
import sys
from PIL import Image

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
VALID_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def fill_rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put_px(img, x, y, col)


def is_border_4(mask, x, y):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if (x + dx, y + dy) not in mask:
            return True
    return False


def draw_samovar():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    ink = PAL["ink"]
    pave = PAL["pavement"]
    blue = PAL["blue"]
    steel = PAL["steel"]
    cw = PAL["coolwhite"]
    yel = PAL["yellow"]

    # 1. Soft opaque contact shadow under the square pedestal
    fill_rect(img, 6, 45, 25, 45, pave[0])
    fill_rect(img, 7, 45, 24, 45, ink[0])
    fill_rect(img, 9, 46, 23, 46, pave[0])
    fill_rect(img, 24, 40, 24, 44, ink[0])
    fill_rect(img, 25, 41, 25, 44, pave[0])
    put_px(img, 5, 44, pave[0])
    put_px(img, 26, 43, pave[0])

    # 2. Short square blue pedestal in 3/4 top-down perspective (x=6..24, y=34..44)
    # Top plane (y=34..38, x=7..23)
    fill_rect(img, 7, 34, 23, 34, blue[0])
    for y in range(35, 39):
        put_px(img, 7, y, blue[0])
        put_px(img, 23, y, blue[0])
        for x in range(8, 23):
            if x <= 13:
                col = blue[4]
            elif x <= 18:
                col = blue[3]
            else:
                col = blue[2]
            put_px(img, x, y, col)

    # Top-left gleam on pedestal top plane
    put_px(img, 8, 35, blue[5])
    put_px(img, 9, 35, blue[5])
    put_px(img, 8, 36, blue[5])

    # Cast shadow of urn and squat foot onto pedestal top plane
    for y in range(35, 38):
        for x in range(10, 22):
            if 11 <= x <= 20 and y in (36, 37):
                put_px(img, x, y, blue[1])
            elif x >= 19:
                put_px(img, x, y, blue[1])
            else:
                put_px(img, x, y, blue[2])

    # Crisp front top bevel ridge of blue pedestal (y=38)
    for x in range(8, 23):
        if x <= 13:
            put_px(img, x, 38, blue[5])
        elif x <= 18:
            put_px(img, x, 38, blue[4])
        else:
            put_px(img, x, 38, blue[3])
    # Tiny shadow directly under overhanging brass spigot nozzle
    put_px(img, 15, 37, blue[0])
    put_px(img, 15, 38, blue[2])
    put_px(img, 16, 38, blue[2])

    # Pedestal front face (y=39..42, x=7..23) with recessed court panel
    for y in range(39, 43):
        put_px(img, 7, y, blue[0])
        put_px(img, 23, y, blue[0])
        put_px(img, 8, y, blue[4] if y <= 40 else blue[3])
        put_px(img, 22, y, blue[1])
        for x in range(9, 22):
            if y == 39:
                put_px(img, x, y, blue[3] if x <= 15 else blue[2])
            elif y == 42:
                put_px(img, x, y, blue[2] if x <= 14 else blue[1])
            elif y == 40:
                put_px(img, x, y, blue[2] if x <= 13 else blue[1])
            else:
                put_px(img, x, y, blue[3] if x <= 14 else (blue[2] if x <= 19 else blue[1]))

    # Stepped plinth bottom molding (y=43..44, x=6..24)
    put_px(img, 6, 43, blue[0])
    put_px(img, 24, 43, blue[0])
    for x in range(7, 24):
        if x <= 12:
            put_px(img, x, 43, blue[4])
        elif x <= 18:
            put_px(img, x, 43, blue[3])
        else:
            put_px(img, x, 43, blue[1])
    fill_rect(img, 6, 44, 24, 44, blue[0])

    # 3. Short squat silver foot sitting inside the top plane of the blue pedestal
    fill_rect(img, 11, 36, 19, 36, steel[0])
    foot_row35 = [
        steel[0], steel[5], steel[6], steel[5], steel[5],
        steel[4], steel[3], steel[2], steel[2], steel[1], steel[0],
    ]
    for i, col in enumerate(foot_row35):
        put_px(img, 10 + i, 35, col)

    foot_row34 = [
        steel[0], steel[5], steel[0], steel[4], steel[3],
        steel[3], steel[0], steel[1], steel[0],
    ]
    for i, col in enumerate(foot_row34):
        put_px(img, 11 + i, 34, col)

    foot_row33 = [
        steel[0], steel[4], steel[4], steel[3], steel[3],
        steel[2], steel[1], steel[1], steel[0],
    ]
    for i, col in enumerate(foot_row33):
        put_px(img, 11 + i, 33, col)

    # 4. Plump round-bellied silver urn body (21px wide x 19px high, cx=15)
    urn_mask = set()
    for y in range(14, 34):
        for x in range(5, 26):
            d_belly = ((x - 15.0) / 10.2) ** 2 + ((y - 23.8) / 9.2) ** 2
            d_dome = ((x - 15.0) / 9.0) ** 2 + ((y - 18.6) / 4.2) ** 2
            if d_belly <= 1.0 or (y <= 21 and d_dome <= 1.0):
                urn_mask.add((x, y))

    for (x, y) in sorted(urn_mask):
        if is_border_4(urn_mask, x, y):
            put_px(img, x, y, steel[0])
            continue

        nx = (x - 15.0) / 10.2
        ny = (y - 23.2) / 9.4
        nz_sq = max(0.06, 1.0 - nx * nx - ny * ny)
        nz = math.sqrt(nz_sq)

        # Top-left directional light + subtle vertical silver gadrooning
        light = -0.56 * nx - 0.58 * ny + 0.59 * nz
        if y >= 19:
            light += 0.055 * math.cos((x - 15.0) * 1.15)

        # 3/4 upper shoulder ellipse ring (delineates visible 3/4 top dome of urn)
        ring_d = math.sqrt(((x - 15.0) / 8.0) ** 2 + ((y - 18.0) / 2.8) ** 2)
        if y >= 18 and 0.90 <= ring_d <= 1.04:
            col = steel[2] if x <= 17 else steel[1]
            put_px(img, x, y, col)
            continue
        if y >= 19 and 1.04 < ring_d <= 1.17 and x <= 17:
            col = cw[5] if x <= 12 else steel[6]
            put_px(img, x, y, col)
            continue

        # Metallic ramp mapping + right-side ambient bounce sheen
        if (x + 1, y) in urn_mask and (x + 2, y) not in urn_mask and 20 <= y <= 27:
            col = steel[3]
        elif light > 0.84:
            col = cw[5]
        elif light > 0.72:
            col = steel[6]
        elif light > 0.56:
            col = steel[5]
        elif light > 0.38:
            col = steel[4]
        elif light > 0.20:
            col = steel[3]
        elif light > 0.04:
            col = steel[2]
        else:
            col = steel[1]
        put_px(img, x, y, col)

    # Extra crisp top-left specular gleam on round silver belly
    for px, py in ((9, 17), (10, 17), (8, 18), (9, 18), (8, 20), (9, 20), (9, 21), (10, 21)):
        if (px, py) in urn_mask and not is_border_4(urn_mask, px, py):
            put_px(img, px, py, cw[5])

    # 5. Two small compact side handles at mid-belly (no tall trophy loops)
    # Left small handle (x=2..5, y=20..25)
    for px in (3, 4, 5):
        put_px(img, px, 20, steel[0])
        put_px(img, px, 25, steel[0])
    put_px(img, 2, 21, steel[0])
    put_px(img, 3, 21, cw[5])
    put_px(img, 4, 21, steel[5])
    put_px(img, 5, 21, yel[4])
    put_px(img, 2, 22, steel[0])
    put_px(img, 3, 22, yel[5])
    put_px(img, 4, 22, steel[0])
    put_px(img, 5, 22, steel[0])
    put_px(img, 2, 23, steel[0])
    put_px(img, 3, 23, yel[4])
    put_px(img, 4, 23, steel[0])
    put_px(img, 5, 23, steel[0])
    put_px(img, 2, 24, steel[0])
    put_px(img, 3, 24, steel[4])
    put_px(img, 4, 24, steel[3])
    put_px(img, 5, 24, yel[3])

    # Right small handle (x=25..28, y=20..25)
    for px in (25, 26, 27):
        put_px(img, px, 20, steel[0])
        put_px(img, px, 25, steel[0])
    put_px(img, 25, 21, yel[2])
    put_px(img, 26, 21, steel[3])
    put_px(img, 27, 21, steel[4])
    put_px(img, 28, 21, steel[0])
    put_px(img, 25, 22, steel[0])
    put_px(img, 26, 22, steel[0])
    put_px(img, 27, 22, yel[3])
    put_px(img, 28, 22, steel[0])
    put_px(img, 25, 23, steel[0])
    put_px(img, 26, 23, steel[0])
    put_px(img, 27, 23, yel[2])
    put_px(img, 28, 23, steel[0])
    put_px(img, 25, 24, yel[1])
    put_px(img, 26, 24, steel[2])
    put_px(img, 27, 24, steel[2])
    put_px(img, 28, 24, steel[0])

    # 6. Pierced chimney crown collar (konforka) atop urn (y=13..16, x=10..20)
    fill_rect(img, 12, 16, 18, 16, steel[0])
    put_px(img, 11, 15, steel[0])
    put_px(img, 19, 15, steel[0])
    collar_15 = [steel[5], steel[4], steel[4], steel[3], steel[3], steel[2], steel[2]]
    for i, col in enumerate(collar_15):
        put_px(img, 12 + i, 15, col)

    collar_14 = [
        steel[0], steel[5], steel[0], steel[5], steel[4],
        steel[0], steel[3], steel[2], steel[0], steel[1], steel[0],
    ]
    for i, col in enumerate(collar_14):
        put_px(img, 10 + i, 14, col)

    burner_13 = [
        yel[0], yel[4], yel[5], yel[4], yel[3],
        yel[3], yel[2], yel[2], yel[1], yel[1], yel[0],
    ]
    for i, col in enumerate(burner_13):
        put_px(img, 10 + i, 13, col)

    # 7. Small teapot perched on top of the samovar (y=5..12)
    fill_rect(img, 11, 12, 19, 12, steel[0])
    pot_rows = {
        11: [steel[0], steel[5], steel[4], steel[4], steel[3], steel[3], steel[2], steel[1], steel[1], steel[2], steel[0]],
        10: [steel[0], steel[6], cw[4], steel[5], steel[5], steel[4], steel[3], steel[2], steel[2], steel[1], steel[0]],
        9:  [steel[0], cw[5], cw[5], steel[6], steel[5], steel[5], steel[4], steel[3], steel[2], steel[2], steel[0]],
        8:  [steel[0], steel[6], cw[5], steel[6], steel[5], steel[4], steel[4], steel[3], steel[3], steel[2], steel[0]],
    }
    for py, cols in pot_rows.items():
        for i, col in enumerate(cols):
            put_px(img, 10 + i, py, col)

    # Small teapot 3/4 lid seam (y=7) and visible lid top plane (y=6)
    lid_7 = [steel[0], steel[4], steel[3], steel[3], steel[2], steel[2], steel[1], steel[1], steel[0]]
    for i, col in enumerate(lid_7):
        put_px(img, 11 + i, 7, col)
    lid_6 = [steel[0], cw[5], cw[4], steel[6], steel[5], steel[4], steel[0]]
    for i, col in enumerate(lid_6):
        put_px(img, 12 + i, 6, col)

    # Small teapot curved spout on left (x=6..10, y=6..10)
    put_px(img, 7, 6, steel[0])
    put_px(img, 8, 6, steel[0])
    put_px(img, 6, 7, steel[0])
    put_px(img, 7, 7, cw[5])
    put_px(img, 8, 7, steel[5])
    put_px(img, 9, 7, steel[0])
    put_px(img, 7, 8, steel[0])
    put_px(img, 8, 8, cw[5])
    put_px(img, 9, 8, steel[5])
    put_px(img, 10, 8, steel[6])
    put_px(img, 8, 9, steel[0])
    put_px(img, 9, 9, steel[5])
    put_px(img, 10, 9, cw[5])
    put_px(img, 9, 10, steel[0])

    # Small teapot C-handle on right (x=21..24, y=6..12) with 1px open loop at (21,9)
    put_px(img, 21, 6, steel[0])
    put_px(img, 22, 6, steel[0])
    put_px(img, 21, 7, steel[5])
    put_px(img, 22, 7, steel[4])
    put_px(img, 23, 7, steel[0])
    put_px(img, 21, 8, steel[0])
    put_px(img, 22, 8, steel[0])
    put_px(img, 23, 8, steel[4])
    put_px(img, 24, 8, steel[0])
    put_px(img, 22, 9, steel[0])
    put_px(img, 23, 9, steel[3])
    put_px(img, 24, 9, steel[0])
    put_px(img, 21, 10, steel[0])
    put_px(img, 22, 10, steel[0])
    put_px(img, 23, 10, steel[2])
    put_px(img, 24, 10, steel[0])
    put_px(img, 21, 11, steel[3])
    put_px(img, 22, 11, steel[2])
    put_px(img, 23, 11, steel[0])
    put_px(img, 21, 12, steel[0])
    put_px(img, 22, 12, steel[0])

    # Tiny crown-shaped brass lid knob at top center (y=2..5, x=12..18)
    for px in (13, 15, 17):
        put_px(img, px, 2, yel[0])
    crown_3 = [yel[0], yel[5], yel[0], yel[5], yel[0], yel[4], yel[0]]
    crown_4 = [yel[0], yel[4], yel[4], yel[3], yel[3], yel[2], yel[0]]
    for i in range(7):
        put_px(img, 12 + i, 3, crown_3[i])
        put_px(img, 12 + i, 4, crown_4[i])
    crown_5 = [yel[0], yel[3], yel[2], yel[1], yel[0]]
    for i, col in enumerate(crown_5):
        put_px(img, 13 + i, 5, col)

    # 8. Tiny brass spigot tap at lower front projecting over the blue pedestal (y=25..35)
    # Shadow of tap onto lower urn belly
    put_px(img, 17, 30, steel[1])
    put_px(img, 17, 31, steel[1])
    put_px(img, 16, 32, steel[1])

    # Valve T-key (y=25..28)
    fill_rect(img, 13, 25, 17, 25, yel[0])
    t_bar = [yel[0], yel[5], yel[5], yel[4], yel[3], yel[2], yel[0]]
    for i, col in enumerate(t_bar):
        put_px(img, 12 + i, 26, col)
    for px, col in ((13, yel[0]), (14, yel[0]), (15, yel[4]), (16, yel[0]), (17, yel[0])):
        put_px(img, px, 27, col)
    for px, col in ((14, yel[0]), (15, yel[3]), (16, yel[0])):
        put_px(img, px, 28, col)

    # Escutcheon plate & projecting downward nozzle (y=29..35)
    for px, col in ((13, yel[0]), (14, yel[4]), (15, yel[3]), (16, yel[2]), (17, yel[0])):
        put_px(img, px, 29, col)
    for px, col in ((13, yel[0]), (14, yel[3]), (15, yel[5]), (16, yel[2]), (17, yel[0])):
        put_px(img, px, 30, col)
    for py, mid_col in ((31, yel[5]), (32, yel[4]), (33, yel[4]), (34, yel[3])):
        put_px(img, 14, py, yel[0])
        put_px(img, 15, py, mid_col)
        put_px(img, 16, py, yel[0])
    put_px(img, 15, 35, yel[0])

    return img


def draw_ruff_case():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    ink = PAL["ink"]
    pave = PAL["pavement"]
    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    red = PAL["red"]
    maple = PAL["maple"]
    yel = PAL["yellow"]
    white = PAL["white"]

    # 1. Soft opaque contact shadow on ground (y=24..30)
    for y in range(23, 31):
        for x in range(2, 30):
            d = ((x - 15.5) / 13.3) ** 2 + ((y - 26.8) / 3.4) ** 2
            if d <= 0.62:
                put_px(img, x, y, ink[0])
            elif d <= 1.0:
                put_px(img, x, y, pave[0])

    # 2. Three small turned wooden bun feet peeking under the round hatbox
    # Left-front bun foot (x=4..7, y=26..28)
    for px, col in ((4, dwood[0]), (5, wood[4]), (6, wood[3]), (7, dwood[0])):
        put_px(img, px, 26, col)
    for px, col in ((4, dwood[0]), (5, wood[3]), (6, dwood[2]), (7, dwood[0])):
        put_px(img, px, 27, col)
    put_px(img, 5, 28, dwood[0])
    put_px(img, 6, 28, dwood[0])

    # Right-front bun foot (x=23..26, y=26..28)
    for px, col in ((23, dwood[0]), (24, wood[3]), (25, dwood[2]), (26, dwood[0])):
        put_px(img, px, 26, col)
    for px, col in ((23, dwood[0]), (24, dwood[2]), (25, dwood[1]), (26, dwood[0])):
        put_px(img, px, 27, col)
    put_px(img, 24, 28, dwood[0])
    put_px(img, 25, 28, dwood[0])

    # Center-front bun foot (x=13..17, y=28..29)
    for px, col in ((13, dwood[0]), (14, wood[4]), (15, wood[3]), (16, dwood[2]), (17, dwood[0])):
        put_px(img, px, 28, col)
    for px in (14, 15, 16):
        put_px(img, px, 29, dwood[0])

    # 3. Closed round red hatbox lower cylinder body (x=3..27, y=12..27)
    body_mask = set()
    y_bot_by_x = {}
    for x in range(3, 28):
        for y in range(12, 28):
            if y <= 21:
                inside = abs(x - 15.0) <= 12.0
            else:
                inside = ((x - 15.0) / 12.0) ** 2 + ((y - 21.4) / 5.7) ** 2 <= 1.0
            if inside:
                body_mask.add((x, y))
                if x not in y_bot_by_x or y > y_bot_by_x[x]:
                    y_bot_by_x[x] = y

    for (x, y) in sorted(body_mask):
        if is_border_4(body_mask, x, y):
            put_px(img, x, y, maple[0])
            continue

        # Cylindrical horizontal lighting + lower courtly piping seam
        yb = y_bot_by_x[x]
        if x == 4:
            col = red[2]
        elif x in (6, 7):
            col = red[4]
        elif 5 <= x <= 8:
            col = red[3]
        elif 9 <= x <= 13:
            col = red[2]
        elif 14 <= x <= 17:
            col = maple[3] if x <= 15 else maple[2]
        elif 18 <= x <= 21:
            col = red[1]
        elif 22 <= x <= 25:
            col = maple[1]
        else:
            col = maple[2]

        # Subtle stitched base trim 2px above bottom outline
        if y == yb - 2:
            col = maple[1] if x >= 15 else red[1]
        elif y == yb - 1:
            col = red[3] if x <= 11 else (red[2] if x <= 18 else maple[1])

        put_px(img, x, y, col)

    # 4. Closed hatbox overhanging lid (3/4 flat circular top plane + fitted rim skirt)
    lid_top_mask = set()
    lid_full_mask = set()
    for y in range(3, 22):
        for x in range(2, 29):
            d_top = ((x - 15.0) / 13.0) ** 2 + ((y - 10.5) / 6.6) ** 2
            d_bot = ((x - 15.0) / 13.0) ** 2 + ((y - 13.4) / 6.6) ** 2
            in_top = d_top <= 1.0
            in_mid = (10.5 <= y <= 13.4) and (abs(x - 15.0) <= 13.0)
            in_bot = d_bot <= 1.0
            if in_top:
                lid_top_mask.add((x, y))
            if in_top or in_mid or in_bot:
                lid_full_mask.add((x, y))

    # Cast shadow 1px directly below overhanging closed lid skirt onto cylinder body
    for (x, y) in lid_full_mask:
        if (x, y + 1) not in lid_full_mask and (x, y + 1) in body_mask:
            if not is_border_4(body_mask, x, y + 1):
                put_px(img, x, y + 1, maple[1])

    for (x, y) in sorted(lid_full_mask):
        if is_border_4(lid_full_mask, x, y):
            put_px(img, x, y, maple[0])
            continue

        if (x, y) in lid_top_mask:
            # Front bevel ridge separating flat closed lid top from vertical lid skirt
            if y >= 10 and (x, y + 1) not in lid_top_mask:
                if 6 <= x <= 10:
                    col = red[5]
                elif x <= 14:
                    col = red[4]
                elif x <= 20:
                    col = red[3]
                else:
                    col = maple[3]
            else:
                g = -0.55 * ((x - 15.0) / 13.0) - 0.65 * ((y - 10.5) / 6.6)
                if g > 0.36:
                    col = red[4]
                elif g > 0.08:
                    col = red[3]
                elif g > -0.22:
                    col = red[2]
                elif g > -0.52:
                    col = maple[2]
                else:
                    col = red[1]
        else:
            # Vertical overhanging skirt of the closed lid
            if x <= 4:
                col = red[2]
            elif x <= 9:
                col = red[4] if x in (6, 7) else red[3]
            elif x <= 15:
                col = red[2]
            elif x <= 20:
                col = maple[2]
            elif x <= 26:
                col = maple[1]
            else:
                col = maple[2]

        put_px(img, x, y, col)

    # 5. Gold clasp on front locking the closed lid to the box body (x=12..18, y=17..24)
    for sy in range(19, 24):
        if (18, sy) in body_mask and not is_border_4(body_mask, 18, sy):
            put_px(img, 18, sy, maple[1])
    for sx in (14, 15, 16, 17):
        if (sx, 25) in body_mask and not is_border_4(body_mask, sx, 25):
            put_px(img, sx, 25, maple[1])

    for px in (14, 15, 16):
        put_px(img, px, 17, yel[0])
    for px, col in ((13, yel[0]), (14, yel[5]), (15, yel[4]), (16, yel[3]), (17, yel[0])):
        put_px(img, px, 18, col)
    for px, col in ((13, yel[0]), (14, yel[4]), (15, yel[3]), (16, yel[2]), (17, yel[0])):
        put_px(img, px, 19, col)
    # Raised hinge knuckle right across the closed lid seam (y=20)
    hasp_20 = [yel[0], yel[5], yel[5], yel[4], yel[3], yel[2], yel[0]]
    for i, col in enumerate(hasp_20):
        put_px(img, 12 + i, 20, col)
    # Lower shield lock plate with central keyhole (y=21..24)
    for px, col in ((13, yel[0]), (14, yel[4]), (15, yel[0]), (16, yel[3]), (17, yel[0])):
        put_px(img, px, 21, col)
    for px, col in ((13, yel[0]), (14, yel[3]), (15, yel[0]), (16, yel[2]), (17, yel[0])):
        put_px(img, px, 22, col)
    for px, col in ((13, yel[0]), (14, yel[3]), (15, yel[2]), (16, yel[1]), (17, yel[0])):
        put_px(img, px, 23, col)
    for px in (14, 15, 16):
        put_px(img, px, 24, yel[0])

    # 6. Stiff white pleated ruff collar lying flat on top of the closed red lid
    ruff_hole = {
        (13, 10), (14, 10), (15, 10), (16, 10), (17, 10),
        (14, 11), (15, 11), (16, 11),
    }
    ruff_mask = set()
    for y in range(5, 17):
        for x in range(5, 26):
            if (x, y) in ruff_hole:
                continue
            ang_top = math.atan2((y - 10.1) / 4.35, (x - 15.0) / 8.7)
            mod_top = 1.0 + 0.05 * math.cos(14.0 * ang_top)
            d_top = math.sqrt(((x - 15.0) / 8.7) ** 2 + ((y - 10.1) / 4.35) ** 2)

            ang_bot = math.atan2((y - 11.1) / 4.35, (x - 15.0) / 8.7)
            mod_bot = 1.0 + 0.05 * math.cos(14.0 * ang_bot)
            d_bot = math.sqrt(((x - 15.0) / 8.7) ** 2 + ((y - 11.1) / 4.35) ** 2)

            if d_top <= mod_top or d_bot <= mod_bot:
                ruff_mask.add((x, y))

    # Soft cast shadow of the flat ruff onto the closed red lid top surface
    for (x, y) in ruff_mask:
        sx, sy = x + 1, y + 1
        if (sx, sy) not in ruff_mask and (sx, sy) not in ruff_hole and (sx, sy) in lid_top_mask:
            if not is_border_4(lid_full_mask, sx, sy):
                # Keep front bevel slightly brighter than deep shadow
                if sy >= 10 and (sx, sy + 1) not in lid_top_mask:
                    put_px(img, sx, sy, red[2])
                else:
                    put_px(img, sx, sy, maple[1])

    # Shaded closed red lid surface visible inside the ruff's central neck opening
    for (hx, hy) in ruff_hole:
        if hy == 10 and hx <= 15:
            put_px(img, hx, hy, maple[1])
        elif hy == 10:
            put_px(img, hx, hy, red[1])
        else:
            put_px(img, hx, hy, maple[2] if hx >= 15 else maple[1])

    # Render radial figure-8 pleated white ruff collar
    for (x, y) in sorted(ruff_mask):
        if is_border_4(ruff_mask, x, y):
            put_px(img, x, y, white[0])
            continue

        theta = math.atan2((y - 10.3) / 4.4, (x - 15.0) / 8.7)
        wave = math.cos(14.0 * theta)
        light = -0.55 * ((x - 15.0) / 8.7) - 0.65 * ((y - 10.3) / 4.6)

        # Front puff thickness (y >= 13) shows alternating figure-8 starched loops
        if y >= 13 and (x, y + 2) not in ruff_mask:
            if (x + y) % 2 == 0:
                col = white[5] if x <= 15 else white[4]
            else:
                col = white[2] if x <= 16 else white[1]
        else:
            if wave > 0.12:
                if light > 0.14:
                    col = white[6]
                elif light > -0.26:
                    col = white[5]
                else:
                    col = white[4]
            else:
                if light > 0.14:
                    col = white[3]
                elif light > -0.26:
                    col = white[2]
                else:
                    col = white[1]

        put_px(img, x, y, col)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.size[1]):
        for x in range(img.size[0]):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({r}, {g}, {b}) at ({x}, {y}) not in locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-court-silver-samovar", (32, 48), draw_samovar()),
        ("fa-court-ruff-case", (32, 32), draw_ruff_case()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()