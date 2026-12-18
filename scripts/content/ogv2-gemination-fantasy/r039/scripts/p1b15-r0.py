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


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
VALID_RGBS = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            px(img, x, y, color)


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
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")


def is_border(mask, x, y):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if (x + dx, y + dy) not in mask:
            return True
    return False


def draw_birdbath():
    """fa-frost-rimmed-birdbath: 32x32 px."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    st = PAL["concrete"]
    gl = PAL["glass"]
    cw = PAL["coolwhite"]
    bl = PAL["blue"]
    nv = PAL["navy"]
    pv = PAL["pavement"]

    # 1. Soft opaque contact shadow under squat pedestal
    for y in range(26, 31):
        for x in range(4, 28):
            d = ((x - 15.5) / 11.2) ** 2 + ((y - 28.2) / 2.4) ** 2
            if d <= 0.62:
                px(img, x, y, pv[0])
            elif d <= 1.0:
                px(img, x, y, pv[1])

    # 2. Squat pedestal foot (3/4 cylindrical disk plinth)
    foot_mask = set()
    for y in range(22, 30):
        for x in range(7, 25):
            dt = ((x - 15.5) / 8.5) ** 2 + ((y - 24.3) / 2.2) ** 2
            db = ((x - 15.5) / 8.5) ** 2 + ((y - 26.8) / 2.3) ** 2
            mid = (24.3 <= y <= 26.8) and (abs(x - 15.5) <= 8.5)
            if dt <= 1.0 or db <= 1.0 or mid:
                foot_mask.add((x, y))

    for x, y in sorted(foot_mask):
        if is_border(foot_mask, x, y):
            px(img, x, y, st[0])
        else:
            dt = ((x - 15.5) / 8.0) ** 2 + ((y - 24.3) / 1.8) ** 2
            if dt <= 1.0:
                if x < 13:
                    px(img, x, y, st[5])
                elif x < 18:
                    px(img, x, y, st[4])
                else:
                    px(img, x, y, st[3])
            else:
                if x < 11:
                    px(img, x, y, st[4])
                elif x < 15:
                    px(img, x, y, st[3])
                elif x < 19:
                    px(img, x, y, st[2])
                else:
                    px(img, x, y, st[1])

    # Subtle front bevel lip & stone crack on plinth
    hline(img, 9, 13, 26, st[4])
    px(img, 17, 27, st[1])
    px(img, 18, 28, st[0])

    # 3. Squat pedestal shaft
    for y in range(16, 26):
        for x in range(10, 22):
            if y >= 24:
                d_seam = ((x - 15.5) / 5.7) ** 2 + ((y - 23.8) / 1.5) ** 2
                if d_seam > 1.0:
                    continue
            if x == 10 or x == 21:
                px(img, x, y, st[0])
            elif y == 25 or (y == 24 and (x <= 12 or x >= 19)):
                px(img, x, y, st[1] if x < 16 else st[0])
            else:
                if x == 11:
                    c = st[3]
                elif x in (12, 13):
                    c = st[5]
                elif x in (14, 15):
                    c = st[4]
                elif x == 16:
                    c = st[3]
                elif x in (17, 18):
                    c = st[2]
                else:
                    c = st[1]
                # Cast shadow right under bowl overhang
                if y <= 18:
                    idx = max(1, st.index(c) - 2)
                    c = st[idx]
                px(img, x, y, c)

    # Squat decorative collar molding on shaft (Y=20..21)
    px(img, 9, 20, st[0])
    px(img, 9, 21, st[0])
    px(img, 22, 20, st[0])
    px(img, 22, 21, st[0])
    for x in range(10, 22):
        if x < 15:
            px(img, x, 20, st[5])
            px(img, x, 21, st[4])
        elif x < 18:
            px(img, x, 20, st[4])
            px(img, x, 21, st[3])
        else:
            px(img, x, 20, st[2])
            px(img, x, 21, st[1])
    hline(img, 11, 20, 22, st[1])

    # 4. Shallow stone basin (bowl underside + broad 3/4 top rim)
    bowl_mask = set()
    top_rim_mask = set()
    for y in range(2, 19):
        for x in range(2, 30):
            dt = ((x - 15.5) / 13.6) ** 2 + ((y - 8.5) / 5.5) ** 2
            db = ((x - 15.5) / 12.6) ** 2 + ((y - 10.1) / 6.7) ** 2
            if dt <= 1.0:
                top_rim_mask.add((x, y))
                bowl_mask.add((x, y))
            elif y >= 8.5 and db <= 1.0:
                bowl_mask.add((x, y))

    for x, y in sorted(bowl_mask):
        if is_border(bowl_mask, x, y):
            px(img, x, y, st[0])
        elif (x, y) not in top_rim_mask:
            # Bowl underside curve
            if x < 9:
                px(img, x, y, st[4] if y < 14 else st[3])
            elif x < 15:
                px(img, x, y, st[3] if y < 15 else st[2])
            elif x < 21:
                px(img, x, y, st[2] if y < 15 else st[1])
            else:
                px(img, x, y, st[1])
        else:
            # Broad top plane of stone rim
            if is_border(top_rim_mask, x, y):
                px(img, x, y, st[3] if x < 17 else st[2])
            else:
                score = x + y * 1.4
                if score < 24:
                    px(img, x, y, st[6])
                elif score < 32:
                    px(img, x, y, st[5])
                elif score < 38:
                    px(img, x, y, st[4])
                else:
                    px(img, x, y, st[3])

    # Subtle weathered stone speckles & frost patches on top rim
    for fx, fy, fc in [
        (4, 7, cw[5]), (4, 8, cw[4]), (5, 9, cw[5]),
        (7, 4, st[4]), (12, 4, st[5]), (20, 4, st[4]),
        (26, 7, cw[4]), (27, 8, cw[5]), (26, 9, cw[3]),
    ]:
        if (fx, fy) in top_rim_mask:
            px(img, fx, fy, fc)

    # 5. Dark blue oval of water inside shallow basin
    inner_mask = set()
    water_mask = set()
    for y in range(4, 13):
        for x in range(5, 27):
            di = ((x - 15.5) / 10.3) ** 2 + ((y - 8.4) / 3.6) ** 2
            if di <= 1.0:
                inner_mask.add((x, y))
            dw = ((x - 15.5) / 9.5) ** 2 + ((y - 8.8) / 2.9) ** 2
            if dw <= 1.0 and y >= 6:
                water_mask.add((x, y))

    for x, y in sorted(inner_mask):
        if is_border(inner_mask, x, y):
            px(img, x, y, st[0] if (y <= 8 or x <= 14) else st[1])
        elif (x, y) not in water_mask:
            # Inner vertical stone wall visible along back edge
            if x < 14:
                px(img, x, y, st[1])
            elif x < 20:
                px(img, x, y, st[2])
            else:
                px(img, x, y, st[3])

    for x, y in sorted(water_mask):
        dw = ((x - 15.5) / 9.5) ** 2 + ((y - 8.8) / 2.9) ** 2
        if y == 6 or x <= 7:
            px(img, x, y, nv[0])
        elif dw > 0.78:
            px(img, x, y, bl[0] if x < 18 else bl[1])
        elif y <= 8 and x < 15:
            px(img, x, y, bl[1])
        else:
            px(img, x, y, bl[2] if (x + y) % 5 != 0 else bl[1])

    # Thin icy frost meniscus & water surface glints
    px(img, 7, 9, gl[4])
    px(img, 8, 10, bl[3])
    px(img, 23, 8, bl[3])
    px(img, 24, 9, gl[4])
    hline(img, 10, 12, 8, gl[5])
    px(img, 11, 8, cw[5])
    hline(img, 15, 16, 10, bl[3])
    px(img, 17, 10, bl[4])

    # 6. Scalloped skirt of ice hanging from the front rim (6 distinct scalloped lobes)
    # x ranges from 3 to 28 (26 columns)
    drops = [
        2, 4, 4, 2,        # Lobe 1: x=3..6
        3, 5, 5, 2,        # Lobe 2: x=7..10
        3, 5, 6, 5, 2,     # Lobe 3: x=11..15
        2, 5, 6, 5, 3,     # Lobe 4: x=16..20
        2, 5, 5, 3,        # Lobe 5: x=21..24
        2, 4, 4, 2,        # Lobe 6: x=25..28
    ]
    # Lobe local horizontal position: -1 = left slope, 0 = center, 1 = right slope/valley
    lobe_pos = [
        -1, -1, 0, 1,
        -1, -1, 0, 1,
        -1, -1, 0, 1, 1,
        -1, -1, 0, 1, 1,
        -1, -1, 0, 1,
        -1, 0, 1, 1,
    ]

    ice_cols = {}
    for idx, x in enumerate(range(3, 29)):
        y_rim = int(round(8.5 + 5.3 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 13.4) ** 2))))
        max_wy = max([wy for (wx, wy) in water_mask if wx == x], default=0)
        y_start = max(y_rim - 1, (max_wy + 2) if max_wy > 0 else 0)
        y_end = y_start + drops[idx]
        ice_cols[x] = (y_start, y_end, lobe_pos[idx])

    ice_mask = set()
    for x, (ys, ye, _) in ice_cols.items():
        for y in range(ys, ye + 1):
            ice_mask.add((x, y))
        # Cast crisp 1px dark shadow onto underlying stone directly beneath each scallop
        if img.getpixel((x, ye + 1))[3] == 255 and (x, ye + 1) in (bowl_mask | foot_mask):
            px(img, x, ye + 1, st[0])
        elif 10 <= x <= 21 and 16 <= ye + 1 <= 24:
            px(img, x, ye + 1, st[0])

    for x, (ys, ye, lpos) in ice_cols.items():
        for y in range(ys, ye + 1):
            out_col = gl[2] if x <= 15 else gl[1]
            if x in (3, 28) or y == ye:
                px(img, x, y, out_col)
            elif (x - 1, y) not in ice_mask and y > ys + 1:
                px(img, x, y, gl[2])
            elif (x + 1, y) not in ice_mask and y > ys + 1:
                px(img, x, y, out_col)
            elif y == ys:
                if lpos == 1 and x not in (6, 28):
                    px(img, x, y, gl[5])
                else:
                    px(img, x, y, cw[5] if x <= 19 else gl[6])
            else:
                if lpos == -1:
                    px(img, x, y, cw[5] if y == ys + 1 else gl[6])
                elif lpos == 0:
                    px(img, x, y, gl[6] if y == ys + 1 else gl[5])
                else:
                    px(img, x, y, gl[4] if y <= ys + 2 else gl[3])

    return img


def draw_bellows():
    """fa-snowdrop-bellows: 32x16 px."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    wh = PAL["white"]
    bl = PAL["blue"]
    cu = PAL["aka"]
    pv = PAL["pavement"]

    # 1. Soft opaque floor contact shadow
    hline(img, 3, 8, 11, pv[0])
    hline(img, 2, 8, 12, pv[1])
    hline(img, 9, 22, 13, pv[0])
    hline(img, 10, 21, 14, pv[0])
    px(img, 9, 14, pv[1])
    px(img, 22, 14, pv[1])
    hline(img, 23, 29, 11, pv[0])
    hline(img, 23, 30, 12, pv[1])

    # 2. Lower white wooden handle & lower pear cheek rim (resting closed on floor)
    # Lower handle (x=2..8, y=8..10)
    vline(img, 2, 8, 9, wh[0])
    hline(img, 3, 7, 8, wh[3])
    hline(img, 3, 8, 9, wh[2])
    hline(img, 3, 8, 10, wh[0])

    # Lower white cheek visible rim beneath blue pleats (x=9..22)
    lower_cheek = {
        9: (10, 11),
        10: (11, 12),
        11: (12, 13),
        12: (12, 13),
        13: (12, 13),
        14: (12, 13),
        15: (12, 13),
        16: (12, 13),
        17: (12, 13),
        18: (12, 13),
        19: (12, 13),
        20: (11, 12),
        21: (11, 12),
        22: (10, 11),
    }
    for x, (y_rim, y_out) in lower_cheek.items():
        if x < 14:
            rc = wh[3]
        elif x < 18:
            rc = wh[2]
        else:
            rc = wh[1]
        px(img, x, y_rim, rc)
        px(img, x, y_out, wh[0])
    # Tiny copper tacks on lower cheek rim
    for tx in (12, 15, 18):
        px(img, tx, 12, cu[3])

    # 3. Blue leather pleats compressed between the two white wooden cheeks (x=8..22)
    pleat_span = {
        8: (7, 9),
        9: (7, 9),
        10: (8, 10),
        11: (8, 11),
        12: (8, 11),
        13: (8, 11),
        14: (8, 11),
        15: (8, 11),
        16: (8, 11),
        17: (8, 11),
        18: (8, 11),
        19: (8, 11),
        20: (8, 10),
        21: (8, 10),
        22: (8, 9),
    }
    for x, (ys, ye) in pleat_span.items():
        for y in range(ys, ye + 1):
            if x in (8, 22):
                px(img, x, y, bl[0] if y in (ys, ye) else bl[2])
            elif x == 9:
                px(img, x, y, bl[0] if y == ys else (bl[3] if y == 8 else bl[1]))
            else:
                if y == 8:
                    # Recessed shadow directly under upper wooden cheek + accordion rib wave
                    px(img, x, y, bl[1] if x % 3 == 0 else bl[0])
                elif y == 9:
                    # Upper blue leather accordion ridge catching top-left light
                    if x < 14:
                        c = bl[5] if x % 3 != 1 else bl[4]
                    elif x < 18:
                        c = bl[4] if x % 3 != 1 else bl[3]
                    else:
                        c = bl[3] if x % 3 != 1 else bl[2]
                    px(img, x, y, c)
                elif y == 10:
                    # Deep accordion crease between pleats
                    if ye == 10:
                        px(img, x, y, bl[2] if x < 15 else bl[0])
                    else:
                        px(img, x, y, bl[1] if x < 16 else bl[0])
                elif y == 11:
                    # Second blue leather accordion ridge
                    if x < 15:
                        c = bl[4] if x % 3 != 2 else bl[3]
                    elif x < 18:
                        c = bl[3] if x % 3 != 2 else bl[2]
                    else:
                        c = bl[2]
                    px(img, x, y, c)

    # Accordion zig-zag silhouette notches at left/right leather edges
    px(img, 9, 9, bl[0])
    px(img, 10, 9, bl[4])
    px(img, 21, 9, bl[2])
    px(img, 21, 10, bl[0])

    # 4. Upper white wooden handle & broad pear-shaped top cheek (3/4 top plane + front bevel)
    # Top handle (x=2..8, y=3..7)
    vline(img, 2, 4, 6, wh[0])
    px(img, 2, 5, wh[4])
    for x in range(3, 9):
        px(img, x, 3, wh[0])
        px(img, x, 4, wh[6])
        px(img, x, 5, wh[5])
        px(img, x, 6, wh[3])
        px(img, x, 7, wh[0])

    # Broad pear-shaped top cheek profile: x -> (y_top_outline, y_front_bevel)
    pear_cols = {
        9: (2, 6),
        10: (2, 7),
        11: (1, 7),
        12: (1, 7),
        13: (1, 7),
        14: (1, 7),
        15: (1, 7),
        16: (1, 7),
        17: (1, 7),
        18: (1, 7),
        19: (2, 7),
        20: (2, 7),
        21: (3, 7),
        22: (4, 7),
    }
    for x, (yt, yb) in pear_cols.items():
        px(img, x, yt, wh[0])
        # Front vertical bevel thickness of upper wooden cheek
        if x < 15:
            bev = wh[3]
        elif x < 19:
            bev = wh[2]
        else:
            bev = wh[1]
        px(img, x, yb, bev)
        # Broad flat 3/4 top plane of white wooden cheek
        for y in range(yt + 1, yb):
            if y <= yt + 2 and x <= 17:
                px(img, x, y, wh[6])
            elif x <= 18 and y <= 5:
                px(img, x, y, wh[5])
            else:
                px(img, x, y, wh[4])

    # Subtle wood grain & carved snowdrop detail on top white cheek
    hline(img, 12, 16, 4, wh[4])
    hline(img, 14, 18, 5, wh[4])
    px(img, 13, 3, wh[5])
    px(img, 14, 3, wh[3])
    px(img, 15, 3, wh[6])
    px(img, 15, 4, wh[6])
    px(img, 16, 4, wh[3])

    # Tiny copper tacks fastening leather along upper cheek rim
    for tx, ty in ((10, 7), (13, 7), (16, 7), (19, 7), (21, 7)):
        px(img, tx, ty, cu[5] if tx < 17 else cu[4])

    # Blue leather keeper loop cinching the two closed handles at x=4..5
    hline(img, 4, 5, 3, bl[0])
    px(img, 4, 4, bl[5])
    px(img, 5, 4, bl[4])
    px(img, 4, 5, bl[4])
    px(img, 5, 5, bl[3])
    px(img, 4, 6, bl[3])
    px(img, 5, 6, bl[2])
    px(img, 4, 7, bl[1])
    px(img, 5, 7, bl[0])
    px(img, 4, 8, bl[3])
    px(img, 5, 8, bl[2])
    px(img, 4, 9, bl[2])
    px(img, 5, 9, bl[1])
    hline(img, 4, 5, 10, bl[0])

    # 5. Blunt copper nozzle (x=23..30)
    # Flared copper mounting ferrule (x=23..24, y=4..11)
    for x in (23, 24):
        px(img, x, 4, cu[0])
        px(img, x, 5, cu[7] if x == 23 else cu[6])
        px(img, x, 6, cu[6])
        px(img, x, 7, cu[5])
        px(img, x, 8, cu[4])
        px(img, x, 9, cu[2])
        px(img, x, 10, cu[1])
        px(img, x, 11, cu[0])

    # Stout blunt copper barrel (x=25..28, y=5..10)
    for x in range(25, 29):
        px(img, x, 5, cu[0])
        px(img, x, 6, cu[6] if x < 28 else cu[5])
        px(img, x, 7, cu[5] if x < 27 else cu[4])
        px(img, x, 8, cu[3])
        px(img, x, 9, cu[2] if x < 27 else cu[1])
        px(img, x, 10, cu[0])

    # Blunt beaded copper snout tip & dark bore aperture (x=29..30)
    px(img, 29, 5, cu[0])
    px(img, 29, 6, cu[7])
    px(img, 29, 7, cu[5])
    px(img, 29, 8, cu[3])
    px(img, 29, 9, cu[1])
    px(img, 29, 10, cu[0])

    px(img, 30, 6, cu[1])
    px(img, 30, 7, cu[0])
    px(img, 30, 8, cu[0])
    px(img, 30, 9, cu[1])

    return img


def draw_scarf_tree():
    """fa-winter-scarf-tree: 32x48 px."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    st = PAL["stone"]
    cr = PAL["cream"]
    cd = PAL["cedar"]
    yl = PAL["yellow"]
    rd = PAL["red"]
    pv = PAL["pavement"]

    # 1. Soft opaque contact shadow under cross-shaped foot
    hline(img, 4, 27, 42, pv[0])
    hline(img, 3, 28, 43, pv[1])
    hline(img, 8, 23, 43, pv[0])
    rect(img, 12, 43, 19, 45, pv[0])
    hline(img, 12, 19, 46, pv[1])
    hline(img, 14, 17, 46, pv[0])
    vline(img, 11, 44, 45, pv[1])
    vline(img, 20, 44, 45, pv[1])

    # 2. Cross-shaped birch foot in 3/4 top-down perspective (Y=34..45)
    # Back arm extending behind central pole (X=13..18, Y=34..38)
    hline(img, 14, 17, 34, st[0])
    vline(img, 13, 35, 37, st[0])
    vline(img, 18, 35, 37, st[0])
    hline(img, 14, 17, 35, cd[5])  # cut timber bevel
    rect(img, 14, 36, 15, 37, cr[5])
    rect(img, 16, 36, 17, 37, st[5])

    # Left-right horizontal cross-beam (X=3..28, Y=37..42)
    hline(img, 4, 27, 37, st[0])
    hline(img, 4, 27, 42, st[0])
    vline(img, 3, 38, 41, st[0])
    vline(img, 28, 38, 41, st[0])

    # Top wooden plane of horizontal cross-beam (Y=38..39)
    for x in range(4, 28):
        if x == 4:
            px(img, x, 38, cd[6])
            px(img, x, 39, cd[5])
        elif x == 27:
            px(img, x, 38, cd[4])
            px(img, x, 39, cd[3])
        elif x < 14:
            px(img, x, 38, cr[6] if x < 9 else st[6])
            px(img, x, 39, st[6] if x < 10 else st[5])
        elif x <= 17:
            px(img, x, 38, st[5])
            px(img, x, 39, st[5])
        else:
            px(img, x, 38, st[6] if x < 23 else st[5])
            px(img, x, 39, st[5] if x < 23 else st[4])

    # Front vertical face of horizontal cross-beam (Y=40..41)
    for x in range(4, 28):
        if x == 4:
            px(img, x, 40, cd[5])
            px(img, x, 41, cd[4])
        elif x == 27:
            px(img, x, 40, cd[3])
            px(img, x, 41, cd[2])
        elif x < 13:
            px(img, x, 40, st[4])
            px(img, x, 41, st[3])
        else:
            px(img, x, 40, st[3] if x < 21 else st[2])
            px(img, x, 41, st[2] if x < 21 else st[1])

    # Birch bark dark lenticel dashes & subtle cast shadow from hanging fringes on cross-arms
    hline(img, 6, 11, 38, st[4])
    hline(img, 20, 25, 38, st[3])
    px(img, 7, 40, st[1])
    px(img, 8, 40, st[0])
    px(img, 22, 41, st[0])
    px(img, 23, 41, st[1])

    # Front projecting cross-arm (X=13..18, Y=39..45)
    vline(img, 13, 39, 44, st[0])
    vline(img, 18, 39, 44, st[0])
    hline(img, 14, 17, 45, st[0])
    # Carpenter lap-joint seam & top plane (Y=39..42)
    hline(img, 14, 17, 39, st[3])
    for y in range(40, 43):
        px(img, 14, y, cr[6])
        px(img, 15, y, st[6])
        px(img, 16, y, st[5])
        px(img, 17, y, st[4])
    px(img, 15, 41, st[1])
    px(img, 16, 41, st[0])
    # Cut golden heartwood front end face of front cross-arm (Y=43..44)
    px(img, 14, 43, cd[6])
    px(img, 15, 43, cd[5])
    px(img, 16, 43, cd[4])
    px(img, 17, 43, cd[3])
    px(img, 14, 44, cd[5])
    px(img, 15, 44, cd[4])
    px(img, 16, 44, cd[3])
    px(img, 17, 44, cd[2])

    # 3. Short forked birch trunk & back-center branch (X=13..17, Y=1..38)
    for y in range(4, 39):
        px(img, 13, y, st[0])
        px(img, 14, y, cr[6])
        px(img, 15, y, st[6])
        px(img, 16, y, st[4])
        px(img, 17, y, st[0])
    # Rounded bottom join of pole onto cross-center
    hline(img, 14, 16, 38, st[2])

    # Back-center forked branch 3/4 oval cut wood top face (Y=1..4)
    hline(img, 14, 16, 1, st[0])
    px(img, 13, 2, st[0])
    px(img, 14, 2, cd[6])
    px(img, 15, 2, cd[5])
    px(img, 16, 2, cd[4])
    px(img, 17, 2, st[0])
    px(img, 13, 3, st[0])
    px(img, 14, 3, cd[5])
    px(img, 15, 3, cd[4])
    px(img, 16, 3, cd[3])
    px(img, 17, 3, st[0])
    hline(img, 14, 16, 4, st[2])

    # Characteristic dark birch lenticel ticks along exposed central trunk
    for ly, lx in ((6, 15), (19, 14), (23, 15), (26, 14), (30, 15), (34, 14)):
        px(img, lx, ly, st[0])
        px(img, lx + 1, ly, st[1])

    # Lower fork junction limbs connecting left & right forks into trunk (Y=13..18)
    for step in range(4):
        # Left fork underside
        lx = 10 + step
        ly = 13 + step
        px(img, lx, ly, st[0])
        px(img, lx + 1, ly, cr[6])
        px(img, lx + 2, ly, st[5])
        # Right fork underside
        rx = 20 - step
        ry = 13 + step
        px(img, rx, ry, st[0])
        px(img, rx - 1, ry, st[4])
        px(img, rx - 2, ry, st[5])

    # 4. Back arcs of the two scarves looping behind the left & right birch forks
    # Mustard scarf back loop arc (X=5..13, Y=5..8)
    hline(img, 6, 12, 5, yl[0])
    hline(img, 6, 12, 6, yl[4])
    hline(img, 5, 13, 7, yl[3])
    px(img, 5, 6, yl[0])
    px(img, 13, 6, yl[0])

    # Red scarf back loop arc (X=18..25, Y=5..8)
    hline(img, 19, 24, 5, rd[0])
    hline(img, 19, 24, 6, rd[4])
    hline(img, 18, 25, 7, rd[3])
    px(img, 18, 6, rd[0])
    px(img, 25, 6, rd[0])

    # 5. Left & right forked birch branch tips poking cleanly out through the scarf loops!
    # Left birch fork tip (X=6..11, Y=3..8) with 3/4 oval cut wood face
    hline(img, 7, 10, 3, st[0])
    for y in (4, 5):
        px(img, 6, y, st[0])
        px(img, 11, y, st[0])
    px(img, 7, 4, cd[6])
    px(img, 8, 4, cd[6])
    px(img, 9, 4, cd[5])
    px(img, 10, 4, cd[4])
    px(img, 7, 5, cd[5])
    px(img, 8, 5, cd[5])
    px(img, 9, 5, cd[4])
    px(img, 10, 5, cd[3])
    hline(img, 7, 10, 6, st[2])
    for y in (7, 8):
        px(img, 7, y, st[0])
        px(img, 8, y, cr[6])
        px(img, 9, y, st[6])
        px(img, 10, y, st[4])
        px(img, 11, y, st[0])
    px(img, 9, 7, st[0])

    # Right birch fork tip (X=20..25, Y=3..8) with 3/4 oval cut wood face
    hline(img, 21, 24, 3, st[0])
    for y in (4, 5):
        px(img, 20, y, st[0])
        px(img, 25, y, st[0])
    px(img, 21, 4, cd[6])
    px(img, 22, 4, cd[5])
    px(img, 23, 4, cd[5])
    px(img, 24, 4, cd[4])
    px(img, 21, 5, cd[5])
    px(img, 22, 5, cd[4])
    px(img, 23, 5, cd[4])
    px(img, 24, 5, cd[3])
    hline(img, 21, 24, 6, st[2])
    for y in (7, 8):
        px(img, 20, y, st[0])
        px(img, 21, y, cr[6])
        px(img, 22, y, st[6])
        px(img, 23, y, st[4])
        px(img, 24, y, st[0])
    px(img, 22, 7, st[0])

    # 6. Broad MUSTARD scarf (left fork collar + hanging broad panels + comb fringes to Y=36)
    # Plump 3/4 top-draped collar over left fork (X=4..14, Y=7..15)
    mustard_collar = set()
    for y in range(7, 16):
        for x in range(4, 15):
            if y == 7 and (x < 5 or x > 13 or 7 <= x <= 11):
                continue
            if y == 8 and (x == 4 or 8 <= x <= 10):
                continue
            if y >= 14 and x == 14:
                continue
            if y == 15 and x >= 13:
                continue
            mustard_collar.add((x, y))

    for x, y in sorted(mustard_collar):
        if x == 4 or (x == 14 and y <= 13) or (x == 13 and y == 14) or (y == 7):
            px(img, x, y, yl[0])
        elif y == 8 and 7 <= x <= 11:
            px(img, x, y, yl[0])
        elif y <= 10 and x <= 8:
            px(img, x, y, yl[5])
        elif y <= 12 and x <= 11:
            px(img, x, y, yl[4])
        elif x + y >= 23:
            px(img, x, y, yl[2])
        else:
            px(img, x, y, yl[3])

    # Diagonal wrapped wool fold crease on mustard collar
    for cx, cy, cc in ((13, 9, yl[1]), (12, 10, yl[1]), (11, 11, yl[2]), (10, 12, yl[2]), (9, 13, yl[1]), (8, 14, yl[2])):
        px(img, cx, cy, cc)
    hline(img, 5, 8, 9, yl[5])

    # Underlying second mustard tail peeking along inner right edge (X=11..12, Y=15..33)
    for y in range(15, 33):
        px(img, 11, y, yl[1])
        px(img, 12, y, yl[0])

    # Main broad hanging mustard scarf panel (X=4..11, Y=14..32)
    for y in range(14, 33):
        px(img, 4, y, yl[0])
        px(img, 5, y, yl[5] if y < 25 else yl[4])
        px(img, 6, y, yl[4])
        px(img, 7, y, yl[4] if y % 3 != 0 else yl[3])
        px(img, 8, y, yl[3])
        px(img, 9, y, yl[4] if y < 27 else yl[3])
        px(img, 10, y, yl[2])
        px(img, 11, y, yl[0] if y >= 16 else yl[1])

    # Woven decorative winter band near bottom of mustard scarf (Y=28..31)
    hline(img, 5, 10, 28, yl[2])
    for x in range(5, 11):
        px(img, x, 29, yl[5] if x % 2 == 1 else yl[2])
    hline(img, 5, 10, 30, yl[2])
    hline(img, 5, 10, 31, yl[4])
    px(img, 10, 31, yl[3])
    # Slightly curved 3/4 bottom hem (Y=32)
    px(img, 5, 32, yl[1])
    hline(img, 6, 9, 32, yl[2])
    px(img, 10, 32, yl[1])

    # Mustard fringed ends falling almost to the cross-shaped foot (Y=33..36, 1px above Y=37 beam)
    for x in range(4, 13):
        if x in (4, 12):
            px(img, x, 33, yl[0])
            px(img, x, 34, yl[0])
        elif x in (5, 7, 9, 11):
            c_top = yl[4] if x < 11 else yl[3]
            c_mid = yl[3] if x < 11 else yl[2]
            px(img, x, 33, c_top)
            px(img, x, 34, c_mid)
            px(img, x, 35, c_mid)
            px(img, x, 36, yl[0])
        else:
            # Dark slot between separated tassels (Y=33..34), air gap at Y=35..36
            px(img, x, 33, yl[0])
            px(img, x, 34, yl[0])

    # 7. Broad RED scarf (right/center fork collar + two overlapping broad tails + fringes to Y=36)
    red_collar = set()
    for y in range(7, 17):
        for x in range(15, 28):
            if y == 7 and (x < 18 or x > 26 or 20 <= x <= 24):
                continue
            if y == 8 and (x < 16 or x == 27 or 21 <= x <= 23):
                continue
            if y >= 14 and x <= 16:
                continue
            if y >= 15 and x == 17:
                continue
            red_collar.add((x, y))

    for x, y in sorted(red_collar):
        if (
            x == 27
            or (x == 15 and y <= 13)
            or (x == 16 and y == 8)
            or (x == 16 and y == 13)
            or (x == 17 and y == 14)
            or y == 7
        ):
            px(img, x, y, rd[0])
        elif y == 8 and 20 <= x <= 24:
            px(img, x, y, rd[0])
        elif y <= 11 and x <= 21:
            px(img, x, y, rd[5] if (x + y) <= 28 else rd[4])
        elif y <= 13 and x <= 24:
            px(img, x, y, rd[4] if x < 22 else rd[3])
        else:
            px(img, x, y, rd[3] if x < 24 else rd[2])

    # Plump wool overlap fold creases on red collar
    for cx, cy, cc in ((17, 10, rd[5]), (18, 10, rd[5]), (18, 12, rd[1]), (19, 12, rd[1]), (20, 13, rd[0]), (21, 14, rd[1]), (22, 15, rd[2])):
        px(img, cx, cy, cc)

    # Lower/longer broad red tail (X=19..27, Y=16..33, plus fringes Y=34..36)
    for y in range(16, 34):
        px(img, 19, y, rd[0])
        px(img, 20, y, rd[3])
        px(img, 21, y, rd[3])
        px(img, 22, y, rd[2])
        px(img, 23, y, rd[3])
        px(img, 24, y, rd[2])
        px(img, 25, y, rd[2] if y % 3 != 0 else rd[1])
        px(img, 26, y, rd[1])
        px(img, 27, y, rd[0])

    # Woven decorative stripe & hem on lower red tail (Y=31..33)
    for x in range(20, 27):
        px(img, x, 31, rd[4] if x % 2 == 0 else rd[1])
    hline(img, 20, 26, 32, rd[3])
    px(img, 26, 32, rd[2])
    hline(img, 20, 26, 33, rd[1])

    # Lower red tail comb fringes falling almost to the right cross-arm (Y=34..36)
    for x in range(19, 28):
        if x in (19, 27):
            px(img, x, 34, rd[0])
            px(img, x, 35, rd[0])
        elif x in (20, 22, 24, 26):
            c_top = rd[4] if x < 25 else rd[3]
            c_mid = rd[3] if x < 25 else rd[2]
            px(img, x, 34, c_top)
            px(img, x, 35, c_mid)
            px(img, x, 36, rd[0])
        else:
            px(img, x, 34, rd[0])
            px(img, x, 35, rd[0])

    # Upper shorter overlapping broad red tail (X=18..25, Y=15..27, plus fringes Y=28..30)
    for y in range(15, 28):
        px(img, 18, y, rd[0])
        px(img, 19, y, rd[5] if y < 22 else rd[4])
        px(img, 20, y, rd[4])
        px(img, 21, y, rd[3] if y % 3 != 1 else rd[4])
        px(img, 22, y, rd[2])
        px(img, 23, y, rd[3])
        px(img, 24, y, rd[2])
        px(img, 25, y, rd[0])

    # Woven winter stripe & hem on upper overlapping red tail (Y=24..27)
    hline(img, 19, 24, 24, rd[1])
    for x in range(19, 25):
        px(img, x, 25, rd[5] if x % 2 == 1 else rd[2])
    hline(img, 19, 24, 26, rd[1])
    hline(img, 19, 24, 27, rd[3])

    # Upper red tail comb fringes (Y=28..30) casting shadow onto lower tail
    for x in range(18, 26):
        if x in (18, 25):
            px(img, x, 28, rd[0])
            px(img, x, 29, rd[0])
        elif x in (19, 21, 23):
            px(img, x, 28, rd[4])
            px(img, x, 29, rd[3])
            px(img, x, 30, rd[0])
        else:
            px(img, x, 28, rd[0])
            px(img, x, 29, rd[1])
            px(img, x, 30, rd[1])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-frost-rimmed-birdbath", (32, 32), draw_birdbath()),
        ("fa-snowdrop-bellows", (32, 16), draw_bellows()),
        ("fa-winter-scarf-tree", (32, 48), draw_scarf_tree()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()