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
VALID_RGBS = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def pset(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        pset(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        pset(img, x, y, color)


def is_border_4(mask, x, y):
    return (
        (x - 1, y) not in mask
        or (x + 1, y) not in mask
        or (x, y - 1) not in mask
        or (x, y + 1) not in mask
    )


def ellipse_mask(cx, cy, rx, ry, angle_deg=0.0, w=64, h=64):
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    pts = set()
    x_min = max(0, int(math.floor(cx - max(rx, ry) - 2)))
    x_max = min(w - 1, int(math.ceil(cx + max(rx, ry) + 2)))
    y_min = max(0, int(math.floor(cy - max(rx, ry) - 2)))
    y_max = min(h - 1, int(math.ceil(cy + max(rx, ry) + 2)))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = x - cx
            dy = y - cy
            ux = dx * ca + dy * sa
            uy = -dx * sa + dy * ca
            if (ux / rx) ** 2 + (uy / ry) ** 2 <= 1.0:
                pts.add((x, y))
    return pts


def draw_contact_shadow(img, cx, cy, rx, ry):
    pave = PAL["pavement"]
    asph = PAL["asphalt"]
    w, h = img.size
    for y in range(h):
        for x in range(w):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.58:
                pset(img, x, y, asph[0])
            elif d <= 1.0:
                pset(img, x, y, pave[0])


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"Non-binary alpha {a} at pixel index {idx}")
        if a == 255 and (r, g, b) not in VALID_RGBS:
            raise ValueError(f"Palette violation RGB {(r, g, b)} at pixel index {idx}")


def build_pumpkin_flower_pot():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    org = PAL["orange"]
    fol = PAL["foliage"]
    sol = PAL["soil"]

    # 1. Soft opaque contact shadow
    draw_contact_shadow(img, 15.5, 28.6, 10.6, 2.0)

    # 2. Squat leafy foot (5 chunky sepal lobes flaring at the base)
    foot_lobes = [
        ellipse_mask(7.5, 24.8, 2.9, 2.0, -15, w, h),
        ellipse_mask(10.8, 26.5, 3.6, 2.1, -8, w, h),
        ellipse_mask(15.5, 27.3, 3.3, 2.1, 0, w, h),
        ellipse_mask(20.2, 26.5, 3.6, 2.1, 8, w, h),
        ellipse_mask(23.5, 24.8, 2.9, 2.0, 15, w, h),
    ]
    foot_mask = set().union(*foot_lobes)
    for x, y in foot_mask:
        if is_border_4(foot_mask, x, y):
            pset(img, x, y, fol[0])
        else:
            if x <= 12:
                col = fol[4] if y <= 26 else fol[3]
            elif x <= 18:
                col = fol[4] if (x <= 15 and y <= 27) else (fol[3] if x <= 16 else fol[2])
            else:
                col = fol[3] if (x <= 20 and y <= 26) else (fol[2] if y <= 26 else fol[1])
            pset(img, x, y, col)

    # Leafy foot highlights and lobe separation creases
    for hx, hy in [(6, 24), (7, 24), (9, 26), (10, 26), (14, 27)]:
        if (hx, hy) in foot_mask and not is_border_4(foot_mask, hx, hy):
            pset(img, hx, hy, fol[5])
    for sx, sy in [(12, 27), (13, 28), (18, 28), (19, 27), (22, 25)]:
        if (sx, sy) in foot_mask and not is_border_4(foot_mask, sx, sy):
            pset(img, sx, sy, fol[1])

    # 3. Plump pumpkin-pot ceramic front belly (4 visible lobes)
    lobe_fl = ellipse_mask(7.8, 18.8, 2.6, 5.6, -4, w, h)
    lobe_cl = ellipse_mask(12.2, 19.8, 4.0, 5.8, -2, w, h)
    lobe_cr = ellipse_mask(18.8, 19.8, 4.0, 5.8, 2, w, h)
    lobe_fr = ellipse_mask(23.2, 18.8, 2.6, 5.6, 4, w, h)
    belly_mask = (lobe_fl | lobe_cl | lobe_cr | lobe_fr) - {(x, y) for x in range(w) for y in range(26, h)}

    for x, y in belly_mask:
        if is_border_4(belly_mask, x, y):
            pset(img, x, y, org[0])
        else:
            if x <= 8:
                col = org[3] if y <= 20 else org[2]
            elif x <= 15:
                dist = math.hypot((x - 10.8) / 2.6, (y - 19.8) / 3.2)
                if dist < 0.48:
                    col = org[5]
                elif dist < 1.05:
                    col = org[4]
                elif y >= 24:
                    col = org[2]
                else:
                    col = org[3]
            elif x <= 22:
                if x <= 19 and 18 <= y <= 21:
                    col = org[3]
                elif x >= 20 and y >= 21:
                    col = org[1]
                else:
                    col = org[2]
            else:
                col = org[2] if y <= 18 else org[1]
            pset(img, x, y, col)

    # 4. Back three flaring ceramic petals (Petal 1 top-center, Petal 2 upper-left, Petal 3 upper-right)
    p1_mask = ellipse_mask(15.5, 5.7, 4.8, 3.6, 0, w, h)
    for x, y in p1_mask:
        if is_border_4(p1_mask, x, y):
            pset(img, x, y, org[0])
        else:
            if y <= 4 and 13 <= x <= 15:
                pset(img, x, y, org[5])
            elif x <= 16 and y <= 6:
                pset(img, x, y, org[4])
            elif x <= 18 and y <= 7:
                pset(img, x, y, org[3])
            else:
                pset(img, x, y, org[2])

    p2_mask = ellipse_mask(6.8, 8.2, 4.9, 3.4, 20, w, h)
    for x, y in p2_mask:
        if is_border_4(p2_mask, x, y):
            pset(img, x, y, org[0])
        else:
            if 4 <= x <= 6 and 6 <= y <= 7:
                pset(img, x, y, org[5])
            elif y <= 9 and x <= 9:
                pset(img, x, y, org[4])
            else:
                pset(img, x, y, org[3])

    p3_mask = ellipse_mask(24.2, 8.2, 4.9, 3.4, -20, w, h)
    for x, y in p3_mask:
        if is_border_4(p3_mask, x, y):
            pset(img, x, y, org[0])
        else:
            if 22 <= x <= 24 and 6 <= y <= 7:
                pset(img, x, y, org[4])
            elif x <= 25 and y <= 9:
                pset(img, x, y, org[3])
            elif x >= 27 or y >= 10:
                pset(img, x, y, org[1])
            else:
                pset(img, x, y, org[2])

    # Two upper-back green ribs cresting in the folds between Petal 1 & Petals 2/3
    back_left_rib = [(10, 4), (11, 4), (10, 5), (11, 5), (11, 6), (11, 7), (12, 7)]
    for rx, ry in back_left_rib:
        pset(img, rx, ry, fol[4] if rx == 10 else fol[3])
    for ox, oy in [(9, 4), (10, 3), (11, 3), (12, 5), (12, 6)]:
        pset(img, ox, oy, fol[0])

    back_right_rib = [(20, 4), (21, 4), (20, 5), (21, 5), (20, 6), (20, 7), (19, 7)]
    for rx, ry in back_right_rib:
        pset(img, rx, ry, fol[3] if rx == 20 else fol[2])
    for ox, oy in [(20, 3), (21, 3), (22, 4), (19, 5), (19, 6)]:
        pset(img, ox, oy, fol[0])

    # 5. Central dark soil opening + inner orange ceramic rim shadow
    inner_lip = ellipse_mask(15.5, 10.3, 7.6, 3.6, 0, w, h)
    for x, y in inner_lip:
        if is_border_4(inner_lip, x, y):
            pset(img, x, y, org[0])
        elif y <= 8:
            pset(img, x, y, org[1] if x >= 15 else org[2])

    soil_mask = ellipse_mask(15.5, 10.8, 6.7, 2.9, 0, w, h)
    for x, y in soil_mask:
        if is_border_4(soil_mask, x, y) or y <= 8:
            pset(img, x, y, sol[0])
        else:
            if 10 <= x <= 17 and 9 <= y <= 12:
                pset(img, x, y, sol[2])
            else:
                pset(img, x, y, sol[1])
    # Granular potting soil crumbs & recesses
    for gx, gy in [(11, 10), (13, 11), (15, 10), (12, 12), (17, 11), (19, 11)]:
        if (gx, gy) in soil_mask:
            pset(img, gx, gy, sol[3])
    for dx, dy in [(14, 10), (16, 11), (18, 10), (20, 11)]:
        if (dx, dy) in soil_mask:
            pset(img, dx, dy, sol[0])

    # 6. Front-Left (Petal 4) & Front-Right (Petal 5) chunky flaring ceramic petals
    p4_raw = ellipse_mask(9.0, 14.8, 5.9, 3.2, 12, w, h)
    p4_mask = p4_raw - soil_mask - {(x, y) for x in range(16, w) for y in range(h)}
    # Under-petal shadow on belly
    for x, y in p4_mask:
        if (x, y + 1) in belly_mask and (x, y + 1) not in p4_mask:
            if not is_border_4(belly_mask, x, y + 1):
                pset(img, x, y + 1, org[1])
    for x, y in p4_mask:
        if is_border_4(p4_mask, x, y):
            pset(img, x, y, org[0])
        else:
            if y <= 14 and 5 <= x <= 9:
                pset(img, x, y, org[5] if (x in (6, 7) and y == 13) else org[4])
            elif y <= 15 and x <= 12:
                pset(img, x, y, org[4])
            elif y <= 16:
                pset(img, x, y, org[3])
            else:
                pset(img, x, y, org[2])

    p5_raw = ellipse_mask(22.0, 14.8, 5.9, 3.2, -12, w, h)
    p5_mask = p5_raw - soil_mask - {(x, y) for x in range(0, 16) for y in range(h)}
    for x, y in p5_mask:
        if (x, y + 1) in belly_mask and (x, y + 1) not in p5_mask:
            if not is_border_4(belly_mask, x, y + 1):
                pset(img, x, y + 1, org[1])
    for x, y in p5_mask:
        if is_border_4(p5_mask, x, y):
            pset(img, x, y, org[0])
        else:
            if y <= 14 and 18 <= x <= 21:
                pset(img, x, y, org[4])
            elif y <= 15 and x <= 24:
                pset(img, x, y, org[3])
            elif y <= 16 and x <= 25:
                pset(img, x, y, org[2])
            else:
                pset(img, x, y, org[1])

    # 7. Prominent green ribs running down each visible fold to the squat leafy foot
    # Center-front rib (x=15..16, y=13..25)
    pset(img, 15, 13, fol[0])
    pset(img, 16, 13, fol[0])
    for y in range(14, 26):
        pset(img, 14, y, fol[0] if y <= 18 else fol[1])
        pset(img, 15, y, fol[5] if 15 <= y <= 17 else fol[4])
        pset(img, 16, y, fol[3] if y <= 18 else fol[2])
        pset(img, 17, y, fol[0])

    # Left fold rib (running from notch between Petal 2 & 4 down left crease to leafy foot)
    left_rib_pts = [
        (7, 10), (6, 11), (6, 12), (7, 13), (7, 14),
        (7, 15), (8, 16), (8, 17), (8, 18), (8, 19),
        (8, 20), (8, 21), (8, 22), (8, 23), (8, 24),
    ]
    for rx, ry in left_rib_pts:
        pset(img, rx - 1, ry, fol[0])
        pset(img, rx, ry, fol[5] if 11 <= ry <= 14 else fol[4])
        pset(img, rx + 1, ry, fol[3] if ry <= 16 else fol[2])
        if ry <= 14:
            pset(img, rx + 2, ry, fol[0])
        else:
            pset(img, rx + 2, ry, fol[1])
    pset(img, 7, 9, fol[0])

    # Right fold rib (running from notch between Petal 3 & 5 down right crease to leafy foot)
    right_rib_pts = [
        (24, 10), (25, 11), (25, 12), (24, 13), (24, 14),
        (24, 15), (23, 16), (23, 17), (23, 18), (23, 19),
        (23, 20), (23, 21), (23, 22), (23, 23), (23, 24),
    ]
    for rx, ry in right_rib_pts:
        if ry <= 14:
            pset(img, rx - 2, ry, fol[0])
        else:
            pset(img, rx - 2, ry, fol[1])
        pset(img, rx - 1, ry, fol[3] if ry <= 15 else fol[2])
        pset(img, rx, ry, fol[2] if ry <= 15 else fol[1])
        pset(img, rx + 1, ry, fol[0])
    pset(img, 24, 9, fol[0])

    return img


def build_drying_loofahs():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wod = PAL["wood"]
    stw = PAL["straw"]
    sol = PAL["soil"]
    pave = PAL["pavement"]
    asph = PAL["asphalt"]

    # 1. Ground contact shadow under low slatted rack & overhanging center gourd
    hline(img, 4, 43, 26, pave[0])
    hline(img, 3, 44, 27, pave[0])
    hline(img, 3, 44, 28, pave[0])
    for x0, x1 in [(3, 8), (19, 29), (39, 44)]:
        hline(img, x0, x1, 27, asph[0])
        hline(img, x0, x1, 28, asph[0])
        hline(img, x0 + 1, x1 - 1, 29, pave[0])

    # 2. Low slatted wooden rack (3 support rails/legs + 4 horizontal slats with open gaps)
    # Support beams & short legs (left x=3..6, center x=22..25, right x=41..44)
    legs = [(3, 6, True), (22, 25, False), (41, 44, False)]
    for lx0, lx1, is_left in legs:
        bot_y = 28 if lx0 != 22 else 27
        for y in range(6, bot_y + 1):
            for x in range(lx0, lx1 + 1):
                if x in (lx0, lx1) or y in (6, bot_y):
                    pset(img, x, y, wod[0])
                elif y == 23:
                    pset(img, x, y, wod[1])
                else:
                    if is_left:
                        pset(img, x, y, wod[4] if x == lx0 + 1 else wod[3])
                    else:
                        pset(img, x, y, wod[2] if x == lx0 + 1 else wod[1])

    # Shadowed ground visible through the open gaps between slats (y=10, 14, 18)
    for gy in (10, 14, 18):
        for gx in range(7, 22):
            pset(img, gx, gy, asph[0] if 8 <= gx <= 20 else pave[0])
        for gx in range(26, 41):
            pset(img, gx, gy, asph[0] if 27 <= gx <= 39 else pave[0])

    # Four horizontal slats running across x=2..45
    slat_specs = [
        (6, 9, False),   # Slat 1 (back)
        (11, 13, False), # Slat 2
        (15, 17, False), # Slat 3
        (19, 23, True),  # Slat 4 (front slat + thicker front apron)
    ]
    for sy0, sy1, is_front in slat_specs:
        for y in range(sy0, sy1 + 1):
            for x in range(2, 46):
                if x in (2, 45):
                    if (sy0 == 6 and y == 6) or (is_front and y == 23):
                        continue
                    pset(img, x, y, wod[0])
                    continue
                if (sy0 == 6 and y == 6) or (is_front and y == 23):
                    pset(img, x, y, wod[0])
                    continue

                # Determine top plane vs front thickness of each slat
                is_edge_face = (y == sy1) or (is_front and y in (21, 22))
                if not is_edge_face:
                    # Top plane of slat (lit top-left, slightly darker toward right)
                    if x <= 6:
                        col = wod[6] if (y == sy0 or (sy0 == 6 and y == 7)) and x <= 5 else wod[5]
                    elif x <= 31:
                        col = wod[5] if ((x + y) % 5 == 0) else wod[4]
                    else:
                        col = wod[4] if x <= 40 else wod[3]
                    # Cast shadows onto slats just to the right of each gourd
                    if x in (17, 18, 30, 31, 41, 42):
                        col = wod[2] if x in (17, 30, 41) else wod[3]
                    pset(img, x, y, col)
                else:
                    # Front thickness of slat
                    if is_front and y == 21:
                        col = wod[3] if x <= 28 else wod[2]
                    else:
                        col = wod[2] if x <= 30 else wod[1]
                    if x in (17, 18, 30, 31, 41, 42):
                        col = wod[1]
                    pset(img, x, y, col)

        # Tiny wooden peg accents at left and right rail joints
        peg_y = sy0 + 1 if sy0 == 6 else sy0
        pset(img, 4, peg_y, wod[2])
        pset(img, 43, peg_y, wod[1])

    # Helper to draw an intact thick ribbed tan loofah gourd lying front-to-back
    def draw_whole_loofah(x_base, y_top, y_bot, drift_right=False):
        # Dried woody stem stub at top-back
        sx = int(round(x_base + 4.5))
        pset(img, sx - 1, y_top - 2, stw[0])
        pset(img, sx, y_top - 2, stw[0])
        pset(img, sx - 1, y_top - 1, stw[0])
        pset(img, sx, y_top - 1, stw[2])
        pset(img, sx + 1, y_top - 1, stw[0])

        length = y_bot - y_top
        gourd_mask = set()
        row_bounds = {}
        for y in range(y_top, y_bot + 1):
            t = (y - y_top) / float(length)
            cx = x_base + 4.5 + (1.0 * t if drift_right else 0.0)
            if t < 0.14:
                hw = 3.0 + (t / 0.14) * 1.9
            elif t > 0.82:
                u = (1.0 - t) / 0.18
                hw = 2.0 + (u ** 0.7) * 2.9
            else:
                hw = 4.9
            x0 = int(math.ceil(cx - hw))
            x1 = int(math.floor(cx + hw))
            row_bounds[y] = (x0, x1)
            for x in range(x0, x1 + 1):
                gourd_mask.add((x, y))

        for x, y in gourd_mask:
            if is_border_4(gourd_mask, x, y):
                pset(img, x, y, stw[0])
                continue
            x0, x1 = row_bounds[y]
            span = max(1, x1 - x0)
            rel = (x - x0) / float(span)  # 0.0 left .. 1.0 right
            t = (y - y_top) / float(length)

            # Longitudinal loofah ribs + top-left directional lighting + fibrous texture
            if t > 0.85:
                # Rounded front blossom snout curving downward
                col = stw[3] if rel < 0.45 else (stw[2] if rel < 0.75 else stw[1])
            else:
                if rel < 0.22:
                    col = stw[4]
                elif rel < 0.34:
                    col = stw[5] if (0.15 < t < 0.75 and (y % 3 != 0)) else stw[4]
                elif rel < 0.45:
                    col = stw[3]  # longitudinal rib furrow
                elif rel < 0.60:
                    col = stw[4] if ((x + y) % 2 == 0) else stw[3]
                elif rel < 0.72:
                    col = stw[2]  # longitudinal rib furrow
                elif rel < 0.86:
                    col = stw[3] if (t < 0.65 and y % 2 == 0) else stw[2]
                else:
                    col = stw[1]
            pset(img, x, y, col)

        # Dark puckered blossom-end scar on the rounded front tip
        bx = int(round(x_base + 4.5 + (0.9 if drift_right else 0.0)))
        pset(img, bx, y_bot - 2, stw[0])
        pset(img, bx + 1, y_bot - 2, stw[1])

    # 3a. Left thick tan loofah gourd (x=7..16, y=4..24)
    draw_whole_loofah(7, 4, 24, drift_right=False)

    # 3b. Right thick tan loofah gourd (x=31..41, y=4..24, slightly angled)
    draw_whole_loofah(31, 4, 24, drift_right=True)

    # 3c. Center thick tan loofah gourd (x=19..29, y=3..26) with CUT END FACING FORWARD
    # Dried stem stub at top-back (y=1..2)
    for sx, sy, sc in [
        (23, 1, stw[0]), (24, 1, stw[0]),
        (23, 2, stw[0]), (24, 2, stw[2]), (25, 2, stw[0]),
    ]:
        pset(img, sx, sy, sc)

    # Cylindrical ribbed upper body (y=3..18, x=19..29)
    center_rows = {3: (21, 27), 4: (20, 28)}
    for y in range(5, 19):
        center_rows[y] = (19, 29)
    center_body = {(x, y) for y, (x0, x1) in center_rows.items() for x in range(x0, x1 + 1)}
    for x, y in center_body:
        if is_border_4(center_body, x, y):
            pset(img, x, y, stw[0])
            continue
        if x == 20:
            col = stw[4]
        elif x == 21:
            col = stw[5] if y >= 6 else stw[4]
        elif x == 22:
            col = stw[4]
        elif x == 23:
            col = stw[3]  # rib furrow
        elif x == 24:
            col = stw[5] if (6 <= y <= 13 and y % 2 == 0) else stw[4]
        elif x == 25:
            col = stw[3]
        elif x == 26:
            col = stw[2]  # rib furrow
        elif x == 27:
            col = stw[3] if y % 2 == 0 else stw[2]
        else:
            col = stw[1]
        pset(img, x, y, col)

    # Forward-facing sliced oval cross-section (x=19..29, y=17..26) showing coarse honeycomb of dark holes
    cut_rows = {
        17: (21, 27),
        18: (20, 28),
        19: (19, 29),
        20: (19, 29),
        21: (19, 29),
        22: (19, 29),
        23: (19, 29),
        24: (20, 28),
        25: (21, 27),
        26: (22, 26),
    }
    cut_mask = {(x, y) for y, (x0, x1) in cut_rows.items() for x in range(x0, x1 + 1)}
    for x, y in cut_mask:
        if is_border_4(cut_mask, x, y):
            pset(img, x, y, stw[0])
        else:
            # Bright pale-tan spongy fibrous honeycomb walls
            if x + y <= 43:
                pset(img, x, y, stw[5])
            elif x + y <= 48:
                pset(img, x, y, stw[4])
            else:
                pset(img, x, y, stw[3])

    # Coarse honeycomb of 7 staggered dark cavities inside the cut cross-section
    holes_2x2 = [
        (21, 19),  # top-left chamber
        (25, 19),  # top-right chamber
        (23, 21),  # center chamber
        (20, 22),  # mid-left chamber
        (26, 22),  # mid-right chamber
    ]
    for hx, hy in holes_2x2:
        pset(img, hx, hy, sol[0])
        pset(img, hx + 1, hy, sol[0])
        pset(img, hx, hy + 1, stw[0])
        pset(img, hx + 1, hy + 1, stw[1])

    holes_2x1 = [
        (22, 24),  # bottom-left pore
        (25, 24),  # bottom-right pore
    ]
    for hx, hy in holes_2x1:
        pset(img, hx, hy, sol[0])
        pset(img, hx + 1, hy, stw[0])

    return img


def draw_potato_leaf(img, x0, y0, x1, y1, half_width, shade_shift=0):
    fol = PAL["foliage"]
    w, h = img.size
    dx = x1 - x0
    dy = y1 - y0
    length = math.hypot(dx, dy)
    if length < 1e-5:
        return
    ux, uy = dx / length, dy / length
    px, py = -uy, ux
    # Orient perpendicular vector toward top-left light (-1, -1)
    if px * (-1.0) + py * (-1.0) < 0:
        px, py = -px, -py

    leaf_mask = set()
    coords_uv = {}
    for y in range(h):
        for x in range(w):
            rx = x - x0
            ry = y - y0
            t = (rx * ux + ry * uy) / length
            if -0.04 <= t <= 1.02:
                tc = max(0.0, min(1.0, t))
                profile = math.sin(math.pi * (tc ** 0.78))
                v = rx * px + ry * py
                if abs(v) <= half_width * profile + 0.25:
                    leaf_mask.add((x, y))
                    coords_uv[(x, y)] = (tc, v)

    for x, y in leaf_mask:
        if is_border_4(leaf_mask, x, y):
            pset(img, x, y, fol[0])
        else:
            tc, v = coords_uv[(x, y)]
            if abs(v) < 0.55 and 0.14 < tc < 0.80:
                idx = max(1, min(6, 3 + shade_shift))
            elif v >= 0:
                if 0.25 < tc < 0.68 and v > 0.85:
                    idx = max(1, min(6, 5 + shade_shift))
                else:
                    idx = max(1, min(6, 4 + shade_shift))
            else:
                if v < -1.35 or tc < 0.20:
                    idx = max(1, min(6, 2 + shade_shift))
                else:
                    idx = max(1, min(6, 3 + shade_shift))
            pset(img, x, y, fol[idx])


def build_fan_potatoes():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wod = PAL["wood"]
    sol = PAL["soil"]
    yel = PAL["yellow"]
    fol = PAL["foliage"]

    # 1. Ground contact shadow
    draw_contact_shadow(img, 15.5, 28.7, 10.8, 1.9)

    # 2. Top plane of brown woven basket (back rim + dark potting soil opening)
    rim_top = ellipse_mask(15.5, 14.2, 10.6, 3.3, 0, w, h)
    for x, y in rim_top:
        if is_border_4(rim_top, x, y):
            pset(img, x, y, wod[0])
        else:
            pset(img, x, y, wod[4] if (x + y) % 2 == 0 else wod[3])

    soil_top = ellipse_mask(15.5, 14.5, 8.9, 2.3, 0, w, h)
    for x, y in soil_top:
        if is_border_4(soil_top, x, y):
            pset(img, x, y, sol[0])
        else:
            pset(img, x, y, sol[2] if (x <= 13 and y >= 14) else sol[1])
    for gx, gy in [(9, 14), (11, 15), (20, 15), (22, 14)]:
        if (gx, gy) in soil_top:
            pset(img, gx, gy, sol[3])

    # 3. Dark interior earth cavity inside the split basket
    for y in range(15, 27):
        for x in range(8, 24):
            if 9 <= x <= 22:
                pset(img, x, y, sol[0] if y <= 19 else sol[1])

    # 4. Split brown woven basket front walls (widening V/arch split down the center)
    outer_rows = {
        14: (5, 26),
        15: (5, 26),
        16: (5, 26),
        17: (5, 26),
        18: (5, 26),
        19: (5, 26),
        20: (6, 25),
        21: (6, 25),
        22: (6, 25),
        23: (6, 25),
        24: (6, 25),
        25: (6, 25),
        26: (7, 24),
        27: (8, 23),
    }
    gap_bounds = {
        15: (16, 15),  # no open gap yet, single crack line drawn below
        16: (15, 16),
        17: (14, 17),
        18: (13, 18),
        19: (12, 19),
        20: (12, 19),
        21: (11, 20),
        22: (10, 21),
        23: (10, 21),
        24: (10, 21),
        25: (10, 21),
        26: (10, 21),
        27: (11, 20),
    }

    left_wall = set()
    right_wall = set()
    for y, (ox0, ox1) in outer_rows.items():
        if y == 14:
            # Side curves of front rim only; middle shows soil top plane
            for x in range(5, 9):
                left_wall.add((x, y))
            for x in range(23, 27):
                right_wall.add((x, y))
            continue
        if y == 15:
            for x in range(5, 12):
                left_wall.add((x, y))
            for x in range(20, 27):
                right_wall.add((x, y))
            continue
        gx0, gx1 = gap_bounds[y]
        for x in range(ox0, gx0):
            left_wall.add((x, y))
        for x in range(gx1 + 1, ox1 + 1):
            right_wall.add((x, y))

    # Front rim band connecting across y=16 before splitting wide
    for x in range(5, 15):
        left_wall.add((x, 16))
    for x in range(17, 27):
        right_wall.add((x, 16))

    # Render left split basket half (lit from top-left, woven wicker pattern)
    for x, y in left_wall:
        if is_border_4(left_wall, x, y):
            pset(img, x, y, wod[0])
        else:
            is_rim = (y <= 17 and x >= 8) or (y <= 16)
            if is_rim:
                pset(img, x, y, wod[6] if (x + y) % 2 == 0 else wod[5])
            else:
                brick = ((x + (y // 2)) % 2 == 0)
                if y % 2 == 0:
                    col = wod[5] if brick else wod[4]
                else:
                    col = wod[3] if brick else wod[2]
                pset(img, x, y, col)

    # Render right split basket half (shaded darker on right, matching wicker pattern)
    for x, y in right_wall:
        if is_border_4(right_wall, x, y):
            pset(img, x, y, wod[0])
        else:
            is_rim = (y <= 17 and x <= 23) or (y <= 16)
            if is_rim:
                pset(img, x, y, wod[4] if (x + y) % 2 == 0 else wod[3])
            else:
                brick = ((x + (y // 2)) % 2 == 0)
                if y % 2 == 0:
                    col = wod[4] if (brick and x <= 22) else wod[3]
                else:
                    col = wod[2] if brick else wod[1]
                pset(img, x, y, col)

    # Snapped wicker splint ends jutting slightly into the split gap
    for sx, sy, sc in [(12, 19, wod[5]), (10, 21, wod[4]), (19, 19, wod[3]), (21, 21, wod[2])]:
        pset(img, sx, sy, sc)

    # 5. Three plump golden potato tubers bulging through the split gap at the base
    def draw_golden_tuber(cx, cy, rx, ry, angle_deg, eyes):
        t_mask = ellipse_mask(cx, cy, rx, ry, angle_deg, w, h)
        hx = cx - rx * 0.35
        hy = cy - ry * 0.35
        for x, y in t_mask:
            if is_border_4(t_mask, x, y):
                pset(img, x, y, yel[0])
            else:
                d = math.hypot((x - hx) / (rx * 0.95), (y - hy) / (ry * 0.95))
                if d < 0.38:
                    col = yel[5]
                elif d < 0.85:
                    col = yel[4]
                elif d < 1.35:
                    col = yel[3]
                elif d < 1.70:
                    col = yel[2]
                else:
                    col = yel[1]
                pset(img, x, y, col)
        for ex, ey in eyes:
            if (ex, ey) in t_mask and not is_border_4(t_mask, ex, ey):
                pset(img, ex, ey, yel[1])

    # Tuber 1: Upper-center tuber wedged inside the split gap
    draw_golden_tuber(15.5, 21.0, 3.8, 3.1, -5, [(17, 20)])
    # Tuber 2: Bottom-left golden tuber bulging forward-left
    draw_golden_tuber(11.6, 25.5, 3.8, 3.3, -15, [(12, 26), (9, 26)])
    # Tuber 3: Bottom-right golden tuber bulging forward-right
    draw_golden_tuber(18.8, 25.7, 4.1, 3.3, 12, [(19, 26), (21, 25)])

    # 6. Green potato plant fanning lushly above the basket
    # Rooted green stems rising out of the dark soil inside the basket
    stems = [
        [(13, 15), (12, 14), (11, 13), (10, 12)],
        [(15, 15), (15, 14), (15, 13), (15, 11)],
        [(16, 15), (16, 14), (16, 13), (16, 11)],
        [(18, 15), (19, 14), (20, 13), (21, 12)],
    ]
    for st in stems:
        for sx, sy in st:
            pset(img, sx, sy, fol[3] if sx <= 15 else fol[2])
            pset(img, sx - 1, sy, fol[0] if sx == 13 else fol[1])
    pset(img, 19, 14, fol[0])

    # Back layer of fanning potato leaflets
    draw_potato_leaf(img, 13.0, 10.5, 4.0, 3.5, 3.1, shade_shift=1)
    draw_potato_leaf(img, 18.0, 10.5, 27.0, 3.5, 3.1, shade_shift=0)
    draw_potato_leaf(img, 15.5, 10.5, 15.5, 1.2, 3.4, shade_shift=1)

    # Wide outer-side leaves fanning past the basket rim
    draw_potato_leaf(img, 12.5, 12.2, 2.2, 10.0, 2.9, shade_shift=1)
    draw_potato_leaf(img, 18.5, 12.2, 28.8, 10.0, 2.9, shade_shift=-1)

    # Foreground 3/4 leaves fanning forward & upward
    draw_potato_leaf(img, 14.2, 12.2, 8.2, 6.2, 3.0, shade_shift=1)
    draw_potato_leaf(img, 16.8, 12.2, 22.8, 6.2, 3.0, shade_shift=0)
    draw_potato_leaf(img, 15.5, 13.2, 15.5, 6.8, 2.7, shade_shift=1)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Touch ImageDraw to ensure PIL drawing module availability per environment
    _ = ImageDraw

    sprites = [
        ("fa-garden-pumpkin-flower-pot", (32, 32), build_pumpkin_flower_pot()),
        ("fa-garden-drying-loofahs", (48, 32), build_drying_loofahs()),
        ("fa-garden-fan-potatoes", (32, 32), build_fan_potatoes()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()