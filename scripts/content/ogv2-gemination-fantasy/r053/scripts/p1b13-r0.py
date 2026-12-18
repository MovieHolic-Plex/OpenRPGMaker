import math
import os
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


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for cols in RAMP.values()
    for rgba in cols
}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img, y, x1, x2, color):
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def is_border_4(mask, x, y, w, h):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def draw_pitch_wheelbarrow():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    cop = RAMP["aka"]
    pit = RAMP["kuro"]
    wod = RAMP["wood"]
    stl = RAMP["steel"]
    shd = RAMP["pavement"]

    # 1. Soft opaque contact shadows under legs and wheel
    hspan(img, 27, 14, 24, shd[1])
    hspan(img, 28, 13, 26, shd[1])
    hspan(img, 28, 15, 24, shd[0])
    hspan(img, 29, 14, 26, shd[1])
    hspan(img, 29, 16, 24, shd[0])
    hspan(img, 30, 17, 23, shd[1])

    hspan(img, 28, 33, 45, shd[1])
    hspan(img, 28, 35, 43, shd[0])
    hspan(img, 29, 32, 46, shd[1])
    hspan(img, 29, 34, 44, shd[0])
    hspan(img, 30, 35, 43, shd[1])

    # 2. Receding 3/4 elements: back wooden handle, back leg, far axle arm
    hspan(img, 9, 5, 13, wod[0])
    px(img, 4, 10, wod[0])
    hspan(img, 10, 5, 13, wod[4])
    px(img, 4, 11, wod[0])
    hspan(img, 11, 5, 13, wod[2])
    hspan(img, 12, 5, 13, wod[0])

    for y in range(17, 27):
        px(img, 14, y, wod[0])
        px(img, 15, y, wod[3])
        px(img, 16, y, wod[2])
        px(img, 17, y, wod[1])
        px(img, 18, y, wod[0])
    hspan(img, 27, 15, 17, wod[0])

    hspan(img, 19, 33, 36, wod[0])
    hspan(img, 20, 33, 36, wod[2])
    hspan(img, 21, 33, 36, wod[0])

    # 3. Solid wooden wheel (x=34..45, y=18..29, centered at x=39.5)
    wheel_spans = {
        18: (37, 42),
        19: (35, 44),
        20: (35, 44),
        21: (34, 45),
        22: (34, 45),
        23: (34, 45),
        24: (34, 45),
        25: (34, 45),
        26: (34, 45),
        27: (35, 44),
        28: (35, 44),
        29: (37, 42),
    }
    w_mask = [[False] * w for _ in range(h)]
    for y, (x1, x2) in wheel_spans.items():
        for x in range(x1, x2 + 1):
            w_mask[y][x] = True

    for y in range(18, 30):
        for x in range(34, 46):
            if not w_mask[y][x]:
                continue
            if is_border_4(w_mask, x, y, w, h):
                px(img, x, y, wod[0])
            else:
                # 3D rim thickness on right side of wheel
                if x == wheel_spans[y][1] - 1:
                    px(img, x, y, wod[1])
                else:
                    d = (x - 39.0) + (y - 23.5)
                    if d < -3.5:
                        col = wod[6]
                    elif d < -1.0:
                        col = wod[5]
                    elif d < 1.8:
                        col = wod[4]
                    elif d < 4.0:
                        col = wod[3]
                    else:
                        col = wod[2]
                    # Solid joined wood plank seams and cross-batten texture
                    if y in (21, 26):
                        col = wod[2] if x < 39 else wod[1]
                    elif x == 39 and 20 <= y <= 27:
                        col = wod[3] if y < 24 else wod[2]
                    px(img, x, y, col)

    # Steel axle hub on the solid wooden wheel
    hspan(img, 22, 38, 40, stl[0])
    px(img, 37, 23, stl[0])
    px(img, 38, 23, stl[6])
    px(img, 39, 23, stl[4])
    px(img, 40, 23, stl[2])
    px(img, 41, 23, stl[0])
    px(img, 37, 24, stl[0])
    px(img, 38, 24, stl[4])
    px(img, 39, 24, stl[3])
    px(img, 40, 24, stl[1])
    px(img, 41, 24, stl[0])
    hspan(img, 25, 38, 40, stl[0])

    # 4. Front wooden handle, frame beam, front leg, and diagonal strut
    for x in range(2, 38):
        if x <= 6:
            yt = 16
        elif x <= 12:
            yt = 17
        elif x <= 18:
            yt = 18
        elif x <= 28:
            yt = 19
        elif x <= 33:
            yt = 20
        else:
            yt = 21

        px(img, x, yt, wod[0])
        px(img, x, yt + 1, wod[6] if x <= 8 else wod[5])
        px(img, x, yt + 2, wod[4] if x <= 22 else wod[3])
        px(img, x, yt + 3, wod[0])

    for y in range(16, 20):
        px(img, 2, y, wod[0])

    # Front support leg
    for y in range(22, 29):
        px(img, 19, y, wod[0])
        px(img, 20, y, wod[5])
        px(img, 21, y, wod[3])
        px(img, 22, y, wod[0])
    hspan(img, 29, 19, 22, wod[0])

    # Diagonal leg brace
    for step in range(6):
        bx = 22 + step
        by = 26 - (step * 4) // 5
        px(img, bx, by - 1, wod[0])
        px(img, bx, by, wod[4])
        px(img, bx, by + 1, wod[2])
        px(img, bx, by + 2, wod[0])

    # 5. Shallow copper wheelbarrow basin (x=11..42, front pouring lip centered over wheel)
    tray_cols = {
        11: (7, 10, 14),
        12: (5, 12, 17),
        13: (4, 13, 18),
        14: (4, 13, 19),
        15: (3, 14, 19),
        16: (3, 14, 19),
        17: (3, 14, 19),
        18: (3, 14, 20),
        19: (3, 14, 20),
        20: (3, 14, 20),
        21: (3, 14, 20),
        22: (3, 14, 20),
        23: (3, 14, 20),
        24: (3, 14, 20),
        25: (3, 14, 20),
        26: (3, 14, 20),
        27: (3, 14, 20),
        28: (3, 14, 20),
        29: (3, 14, 19),
        30: (3, 14, 19),
        31: (3, 14, 19),
        32: (4, 13, 18),
        33: (4, 13, 18),
        34: (4, 13, 17),
        35: (4, 13, 17),
        36: (5, 12, 16),
        37: (5, 12, 15),
        38: (6, 11, 14),
        39: (6, 11, 13),
        40: (7, 10, 12),
        41: (7, 10, 11),
        42: (8, 9, 10),
    }

    t_mask = [[False] * w for _ in range(h)]
    for x, (ty, _, by) in tray_cols.items():
        for y in range(ty, by + 1):
            t_mask[y][x] = True

    for x, (ty, ry, by) in tray_cols.items():
        for y in range(ty, by + 1):
            if is_border_4(t_mask, x, y, w, h):
                px(img, x, y, cop[0])
            elif y == ty + 1:
                # Top-back rolled copper rim
                if 16 <= x <= 24:
                    px(img, x, y, cop[7])
                elif x <= 31:
                    px(img, x, y, cop[6])
                elif x <= 38:
                    px(img, x, y, cop[5])
                else:
                    px(img, x, y, cop[4])
            elif y == ty + 2 and y < ry:
                # Visible inner copper wall above the pitch level
                px(img, x, y, cop[3] if x <= 17 else cop[5])
            elif y == ry:
                # Front rolled copper rim highlight
                if 15 <= x <= 25:
                    px(img, x, y, cop[7])
                elif x <= 35:
                    px(img, x, y, cop[6])
                else:
                    px(img, x, y, cop[5])
            elif y == ry + 1:
                # Underside shadow crease of rolled rim
                px(img, x, y, cop[2] if x <= 30 else cop[1])
            elif y > ry + 1:
                # Shallow hammered copper front wall
                upper = (y <= ry + 3)
                if x <= 14:
                    col = cop[4] if upper else cop[3]
                elif x <= 20:
                    col = cop[6] if upper else cop[5]
                elif x <= 27:
                    col = cop[5] if upper else cop[4]
                elif x <= 33:
                    col = cop[4] if upper else cop[3]
                else:
                    col = cop[3] if upper else cop[2]
                px(img, x, y, col)
            else:
                px(img, x, y, cop[4])

    # Copper side rivets
    for rx in (16, 22, 28, 34):
        ry = tray_cols[rx][1] + 3
        if ry < tray_cols[rx][2]:
            px(img, rx, ry, cop[7])
            if ry + 1 < tray_cols[rx][2]:
                px(img, rx, ry + 1, cop[2])

    # 6. Glossy black pitch pool inside basin + one thick drip over front lip above wheel
    p_mask = [[False] * w for _ in range(h)]
    for x in range(13, 41):
        ty, ry, _ = tray_cols[x]
        p_top = ty + 3 if 15 <= x <= 36 else ty + 2
        p_bot = ry - 1
        for y in range(p_top, p_bot + 1):
            p_mask[y][x] = True

    # Thick drip overflowing front lip at x=37..41, y=9..16 directly above wheel (center x=39.5)
    drip_spans = {
        9: (37, 41),
        10: (37, 41),
        11: (38, 41),
        12: (38, 41),
        13: (37, 41),
        14: (37, 41),
        15: (37, 41),
        16: (38, 40),
    }
    for y, (x1, x2) in drip_spans.items():
        for x in range(x1, x2 + 1):
            p_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not p_mask[y][x]:
                continue
            if is_border_4(p_mask, x, y, w, h):
                px(img, x, y, pit[0])
            else:
                px(img, x, y, pit[1])

    # Viscous tar contours & high-gloss wet highlights on pitch pool
    hspan(img, 8, 17, 32, pit[2])
    hspan(img, 8, 19, 27, pit[3])
    hspan(img, 11, 20, 34, pit[2])
    hspan(img, 11, 24, 30, pit[3])

    px(img, 17, 7, pit[4])
    hspan(img, 7, 18, 24, pit[6])
    hspan(img, 7, 20, 22, pit[7])
    px(img, 25, 7, pit[4])

    hspan(img, 10, 26, 31, pit[5])
    hspan(img, 10, 28, 29, pit[6])
    hspan(img, 9, 35, 37, pit[5])
    px(img, 36, 9, pit[6])

    # Sculpted glossy shading on the thick front-lip drip
    px(img, 38, 9, pit[6])
    px(img, 39, 9, pit[3])
    px(img, 38, 10, pit[7])
    px(img, 39, 10, pit[3])
    px(img, 39, 11, pit[6])
    px(img, 39, 12, pit[4])
    px(img, 38, 13, pit[5])
    px(img, 39, 13, pit[2])
    px(img, 38, 14, pit[7])
    px(img, 39, 14, pit[3])
    px(img, 38, 15, pit[5])
    px(img, 39, 15, pit[2])

    return img


def draw_split_pepper_bale():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    och = RAMP["yellow"]
    can = RAMP["cream"]
    pep = RAMP["kuro"]
    shd = RAMP["pavement"]

    # 1. Ground contact shadow under bale and peppercorn wedge
    hspan(img, 26, 2, 25, shd[1])
    hspan(img, 27, 2, 26, shd[1])
    hspan(img, 27, 4, 23, shd[0])
    hspan(img, 28, 4, 30, shd[1])
    hspan(img, 28, 6, 17, shd[0])
    hspan(img, 29, 15, 29, shd[1])
    hspan(img, 30, 19, 26, shd[1])

    # 2. Square ochre cargo bale pinched into 3 lobes by 2 broad straps (x=7..10, x=15..18)
    bale_cols = {}
    for x in range(2, 26):
        if x == 2:
            bale_cols[x] = (5, 11, 24)
        elif x == 3:
            bale_cols[x] = (3, 11, 25)
        elif 4 <= x <= 6:
            bale_cols[x] = (2, 11, 26)
        elif 7 <= x <= 10:
            bale_cols[x] = (3, 12, 25)
        elif 11 <= x <= 14:
            bale_cols[x] = (2, 11, 26)
        elif 15 <= x <= 18:
            bale_cols[x] = (3, 12, 25)
        elif 19 <= x <= 22:
            bale_cols[x] = (2, 11, 25)
        elif x == 23:
            bale_cols[x] = (2, 11, 24)
        elif x == 24:
            bale_cols[x] = (3, 11, 23)
        else:
            bale_cols[x] = (5, 11, 21)

    b_mask = [[False] * w for _ in range(h)]
    for x, (ty, _, by) in bale_cols.items():
        for y in range(ty, by + 1):
            b_mask[y][x] = True

    # Curled torn right-corner burlap flap sticking out slightly
    for y in range(16, 20):
        b_mask[y][26] = True

    for y in range(h):
        for x in range(w):
            if not b_mask[y][x]:
                continue
            if is_border_4(b_mask, x, y, w, h):
                px(img, x, y, och[0])
                continue

            if x in bale_cols:
                ty, ry, by = bale_cols[x]
            else:
                ty, ry, by = 15, 15, 20

            pinch_adj = x in (6, 11, 14, 19)
            if y < ry:
                # Top plane (~42% of bale height)
                if pinch_adj:
                    col = och[2]
                elif x >= 22 or y == ty + 1 and x >= 20:
                    col = och[2]
                elif x in (4, 5, 12, 13, 20) and y <= 8:
                    col = och[4]
                else:
                    col = och[3]
                if (x + y) % 5 == 0 and col == och[3]:
                    col = och[4] if x < 15 else och[2]
                px(img, x, y, col)
            elif y == ry:
                # Lit 3/4 top-front ridge
                if x in (4, 5, 12):
                    px(img, x, y, och[5])
                elif x >= 22 or pinch_adj:
                    px(img, x, y, och[3])
                else:
                    px(img, x, y, och[4])
            else:
                # Front face with pinch tension creases and right/bottom falloff
                if pinch_adj or y >= by - 2 or x >= 23:
                    col = och[1]
                elif x in (3, 4, 5, 11, 12) and y <= ry + 5:
                    col = och[3]
                else:
                    col = och[2]
                # Diagonal tension folds radiating from straps
                if (x == 5 and y in (14, 19, 22)) or (x == 13 and y in (15, 20)):
                    col = och[1]
                elif (x + y * 2) % 6 == 0 and col == och[2] and x < 20:
                    col = och[3]
                px(img, x, y, col)

    # 3. Two broad cane straps (4px wide each: x=7..10 and x=15..18)
    for sx in (7, 15):
        hspan(img, 3, sx, sx + 3, can[0])
        hspan(img, 25, sx, sx + 3, can[0])
        for y in range(4, 25):
            px(img, sx, y, can[0])
            px(img, sx + 3, y, can[0])
            if y <= 10:
                # Top plane of woven cane strap
                if y in (6, 9):
                    px(img, sx + 1, y, can[3])
                    px(img, sx + 2, y, can[2])
                else:
                    px(img, sx + 1, y, can[5])
                    px(img, sx + 2, y, can[4])
            elif y in (11, 12):
                # Tight ridge bend highlight
                px(img, sx + 1, y, can[6])
                px(img, sx + 2, y, can[5])
            else:
                # Front face of woven cane strap
                if y >= 23:
                    px(img, sx + 1, y, can[2])
                    px(img, sx + 2, y, can[1])
                elif y in (15, 18, 21):
                    px(img, sx + 1, y, can[2])
                    px(img, sx + 2, y, can[1])
                else:
                    px(img, sx + 1, y, can[4])
                    px(img, sx + 2, y, can[3])

    # 4. Torn front-right corner flaps & spilling wedge of black peppercorns
    # Curled ochre cloth lips outlining the split gash before filling peppercorns
    flap_left = [(19, 22), (19, 21), (19, 20), (20, 18), (20, 17), (21, 16), (22, 15), (23, 15)]
    for fx, fy in flap_left:
        px(img, fx - 1, fy, och[0])
        px(img, fx, fy, och[4])
        px(img, fx, fy - 1, och[0])
    px(img, 24, 15, och[4])
    px(img, 25, 16, och[3])
    px(img, 25, 17, och[4])
    px(img, 25, 18, och[3])

    wedge_spans = {
        16: (21, 23),
        17: (20, 24),
        18: (20, 25),
        19: (19, 25),
        20: (19, 26),
        21: (18, 27),
        22: (17, 28),
        23: (16, 29),
        24: (16, 29),
        25: (15, 30),
        26: (15, 30),
        27: (15, 29),
        28: (16, 29),
        29: (18, 27),
        30: (21, 25),
    }
    p_mask = [[False] * w for _ in range(h)]
    for y, (x1, x2) in wedge_spans.items():
        for x in range(x1, x2 + 1):
            p_mask[y][x] = True

    rng = random.Random(42)
    for y in range(16, 31):
        for x in range(14, 31):
            if not p_mask[y][x]:
                continue
            if is_border_4(p_mask, x, y, w, h):
                px(img, x, y, pep[0])
            else:
                # Granular individual round peppercorns
                if (x + (y % 2)) % 2 == 0 and y >= 18:
                    if y <= 19:
                        col = pep[3]
                    elif x <= 22 and y <= 26:
                        col = pep[6] if rng.random() < 0.45 else pep[5]
                    elif x <= 26 and y <= 28:
                        col = pep[4]
                    else:
                        col = pep[3]
                else:
                    col = pep[0] if (x + y) % 3 == 0 else pep[1]
                px(img, x, y, col)

    # Loose scattered individual peppercorns on the ground outside the wedge
    for lx, ly, glint in ((12, 27, pep[5]), (13, 29, pep[5]), (29, 29, pep[4])):
        px(img, lx, ly, glint)
        px(img, lx + 1, ly, pep[0])
        px(img, lx, ly + 1, pep[0])
        px(img, lx + 1, ly + 1, pep[0])

    return img


def draw_scallop_footbath():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    pnk = RAMP["pink"]
    wat = RAMP["teal"]
    shd = RAMP["pavement"]

    # 1. Soft opaque contact shadow under the converging bowl & front foot
    hspan(img, 27, 7, 24, shd[1])
    hspan(img, 28, 6, 25, shd[1])
    hspan(img, 28, 8, 23, shd[0])
    hspan(img, 29, 8, 23, shd[1])
    hspan(img, 29, 10, 21, shd[0])
    hspan(img, 30, 11, 20, shd[1])

    # 2. Scallop-fan pink ceramic basin mask
    # 5 fan lobes across top edge (x=2..29)
    fan_top = {
        2: 9, 3: 7, 4: 6, 5: 6, 6: 6,
        7: 7,
        8: 5, 9: 4, 10: 4, 11: 4,
        12: 5,
        13: 4, 14: 3, 15: 3, 16: 3, 17: 3, 18: 4,
        19: 5,
        20: 4, 21: 4, 22: 4, 23: 5,
        24: 7,
        25: 6, 26: 6, 27: 6, 28: 7, 29: 9,
    }
    row_bounds = {
        9: (2, 29),
        10: (2, 29),
        11: (2, 29),
        12: (2, 29),
        13: (3, 28),
        14: (3, 28),
        15: (4, 27),
        16: (4, 27),
        17: (5, 26),
        18: (5, 26),
        19: (6, 25),
        20: (7, 24),
        21: (8, 23),
        22: (9, 22),
        23: (10, 21),
        24: (11, 20),
        25: (10, 21),
        26: (9, 22),
        27: (9, 22),
        28: (11, 20),
    }

    c_mask = [[False] * w for _ in range(h)]
    for x, ty in fan_top.items():
        for y in range(ty, 13):
            c_mask[y][x] = True
    for y, (x1, x2) in row_bounds.items():
        for x in range(x1, x2 + 1):
            if y >= fan_top.get(x, 99):
                c_mask[y][x] = True

    # Shallow oval of turquoise water mask (y=7..14, x=6..25)
    water_spans = {
        7: (11, 20),
        8: (8, 23),
        9: (6, 25),
        10: (6, 25),
        11: (6, 25),
        12: (6, 25),
        13: (8, 23),
        14: (11, 20),
    }
    w_mask = [[False] * w for _ in range(h)]
    for y, (x1, x2) in water_spans.items():
        for x in range(x1, x2 + 1):
            w_mask[y][x] = True

    # Front rim line y_rim[x] undulating gently over the 5 thick ribs
    front_rim_y = {}
    for x in range(3, 29):
        if 11 <= x <= 20:
            base = 15
        elif 8 <= x <= 23:
            base = 14
        elif 6 <= x <= 25:
            base = 13
        else:
            base = 12
        # Subtle 1px scallop wave synced to rib grooves
        if x in (9, 13, 18, 22):
            base += 1
        front_rim_y[x] = base

    # Paint ceramic body, upper scallop fan, thick converging ribs, and front foot
    for y in range(h):
        for x in range(w):
            if not c_mask[y][x]:
                continue
            if is_border_4(c_mask, x, y, w, h):
                px(img, x, y, pnk[0])
                continue

            ty = fan_top.get(x, 9)
            ry = front_rim_y.get(x, 14)

            if y == ty + 1:
                # Glossy scalloped back fan lip
                px(img, x, y, pnk[5] if x <= 19 else pnk[4])
            elif y <= ry - 1:
                # Concave fluted upper fan wall around water oval
                if x <= 10:
                    col = pnk[3]
                elif x <= 18:
                    col = pnk[4]
                else:
                    col = pnk[4] if y > ty + 2 else pnk[5]
                # Radial fan flutes from the 4 scallop notches
                if (x == 7 and y <= 8) or (x == 12 and y <= 7) or (x == 19 and y <= 7) or (x == 24 and y <= 8):
                    col = pnk[2]
                px(img, x, y, col)
            elif y == ry:
                # Front rolled ceramic rim highlight
                px(img, x, y, pnk[5] if x <= 19 else pnk[4])
            elif y == ry + 1 and y <= 23:
                # Underside crease below front rim
                px(img, x, y, pnk[2] if x <= 18 else pnk[1])
            elif y <= 23:
                # 5 thick ribs converging diagonally toward the front foot
                xl, xr = row_bounds[y]
                in_l, in_r = xl + 1, xr - 1
                span = max(1, in_r - in_l)
                u = (x - in_l) / float(span)
                scaled = min(4.999, max(0.0, u * 5.0))
                rib_idx = int(scaled)
                rib_u = scaled - rib_idx

                if rib_u >= 0.80 and span >= 8:
                    # Converging groove between thick ribs
                    col = pnk[2] if (rib_idx <= 1 and y <= 19) else pnk[1]
                elif rib_u < 0.36:
                    # Left-lit ridge of each thick rib
                    if rib_idx <= 1:
                        col = pnk[5] if y <= 19 else pnk[4]
                    elif rib_idx == 2:
                        col = pnk[5] if y <= 18 else pnk[4]
                    elif rib_idx == 3:
                        col = pnk[4] if y <= 19 else pnk[3]
                    else:
                        col = pnk[3]
                elif rib_u < 0.64:
                    # Rounded mid-crown of each thick rib
                    if rib_idx <= 1:
                        col = pnk[4]
                    elif rib_idx <= 3:
                        col = pnk[3]
                    else:
                        col = pnk[2]
                else:
                    # Right shaded flank of each thick rib
                    col = pnk[2] if rib_idx <= 2 else pnk[1]
                px(img, x, y, col)
            elif y == 24:
                # Convergence collar crease at the top of the front foot
                px(img, x, y, pnk[2] if x <= 15 else pnk[1])
            elif y == 25:
                # Lit top molding of the front foot
                if x <= 14:
                    px(img, x, y, pnk[5])
                elif x <= 17:
                    px(img, x, y, pnk[4])
                else:
                    px(img, x, y, pnk[3])
            elif y == 26:
                # Sturdy rounded front foot body
                if x <= 13:
                    px(img, x, y, pnk[4])
                elif x <= 17:
                    px(img, x, y, pnk[3])
                elif x <= 20:
                    px(img, x, y, pnk[2])
                else:
                    px(img, x, y, pnk[1])
            else:
                # Lower shaded edge of front foot (y=27)
                if x <= 13:
                    px(img, x, y, pnk[3])
                elif x <= 17:
                    px(img, x, y, pnk[2])
                else:
                    px(img, x, y, pnk[1])

    # 3. Shallow oval of turquoise water nested inside the upper scallop basin
    for y in range(7, 15):
        for x in range(6, 26):
            if not w_mask[y][x]:
                continue
            if is_border_4(w_mask, x, y, w, h):
                px(img, x, y, wat[0])
            else:
                if y == 8:
                    col = wat[1] if x <= 14 else wat[2]
                elif y == 9:
                    col = wat[2] if x <= 11 else wat[3]
                elif y == 10:
                    if x <= 9:
                        col = wat[2]
                    elif x <= 18:
                        col = wat[3]
                    else:
                        col = wat[4]
                elif y == 11:
                    col = wat[3] if x <= 9 else wat[4]
                elif y == 12:
                    col = wat[5] if 13 <= x <= 21 else wat[4]
                else:
                    col = wat[3] if x <= 14 else wat[4]
                px(img, x, y, col)

    # Crisp surface water shimmer ripples
    hspan(img, 9, 10, 14, wat[5])
    hspan(img, 10, 17, 19, wat[5])
    px(img, 9, 10, wat[4])

    return img


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in VALID_RGB:
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-pitch-wheelbarrow", (48, 32), draw_pitch_wheelbarrow),
        ("fa-harbor-split-pepper-bale", (32, 32), draw_split_pepper_bale),
        ("fa-harbor-scallop-footbath", (32, 32), draw_scallop_footbath),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()