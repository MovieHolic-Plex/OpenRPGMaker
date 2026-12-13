import math
import os
import random
import sys
from PIL import Image

random.seed(42)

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
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hspan(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: illegal RGB {(r, g, b)} at ({x}, {y})")


def draw_pea_pod_spectator_seat():
    """48x32 3/4 top-down open green pea-pod bench with low uniform pea cushions and wooden legs."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    fol = PAL["foliage"]
    mos = PAL["moss"]
    grn = PAL["green"]
    wod = PAL["wood"]
    asp = PAL["asphalt"]

    # 1. Opaque ground contact shadow under bench & four feet
    hspan(img, 11, 15, 26, asp[1])
    hspan(img, 32, 36, 26, asp[1])
    hspan(img, 9, 38, 27, asp[1])
    hspan(img, 11, 15, 27, asp[0])
    hspan(img, 32, 36, 27, asp[0])
    hspan(img, 7, 40, 28, asp[1])
    hspan(img, 10, 37, 28, asp[0])
    hspan(img, 7, 40, 29, asp[1])
    hspan(img, 8, 12, 29, asp[0])
    hspan(img, 35, 39, 29, asp[0])
    hspan(img, 8, 11, 30, asp[1])
    hspan(img, 36, 39, 30, asp[1])

    # 2. Wooden back legs & horizontal twig stretcher frame
    # Back-left leg (x=12..15, y=20..26)
    for y in range(20, 27):
        put(img, 12, y, wod[0])
        put(img, 15, y, wod[0])
        if y == 26:
            put(img, 13, y, wod[0])
            put(img, 14, y, wod[0])
        elif y <= 22:
            put(img, 13, y, wod[1])
            put(img, 14, y, wod[1])
        else:
            put(img, 13, y, wod[3])
            put(img, 14, y, wod[2])

    # Back-right leg (x=32..35, y=20..26)
    for y in range(20, 27):
        put(img, 32, y, wod[0])
        put(img, 35, y, wod[0])
        if y == 26:
            put(img, 33, y, wod[0])
            put(img, 34, y, wod[0])
        elif y <= 22:
            put(img, 33, y, wod[1])
            put(img, 34, y, wod[1])
        else:
            put(img, 33, y, wod[2])
            put(img, 34, y, wod[1])

    # Diagonal twig braces under pod belly
    for i in range(3):
        put(img, 15 + i, 24 - i, wod[0])
        put(img, 16 + i, 24 - i, wod[3])
        put(img, 17 + i, 24 - i, wod[0])

        put(img, 30 - i, 24 - i, wod[0])
        put(img, 31 - i, 24 - i, wod[2])
        put(img, 32 - i, 24 - i, wod[0])

    # Horizontal wooden twig stretcher rail (x=10..37, y=24..26)
    hspan(img, 10, 37, 24, wod[0])
    for x in range(10, 38):
        if x in (17, 18):
            put(img, x, 25, wod[5])
        elif x < 24:
            put(img, x, 25, wod[4])
        else:
            put(img, x, 25, wod[3])
    hspan(img, 10, 37, 26, wod[0])

    # 3. Wooden front legs (closer, splayed slightly outward, y=21..29)
    # Front-left leg
    for y in range(21, 30):
        x0 = 9 if y <= 24 else 8
        put(img, x0, y, wod[0])
        put(img, x0 + 3, y, wod[0])
        if y == 29:
            put(img, x0 + 1, y, wod[0])
            put(img, x0 + 2, y, wod[0])
        elif y <= 22:
            put(img, x0 + 1, y, wod[2])
            put(img, x0 + 2, y, wod[1])
        elif y <= 27:
            put(img, x0 + 1, y, wod[5])
            put(img, x0 + 2, y, wod[3])
        else:
            put(img, x0 + 1, y, wod[4])
            put(img, x0 + 2, y, wod[2])

    # Front-right leg
    for y in range(21, 30):
        x0 = 35 if y <= 24 else 36
        put(img, x0, y, wod[0])
        put(img, x0 + 3, y, wod[0])
        if y == 29:
            put(img, x0 + 1, y, wod[0])
            put(img, x0 + 2, y, wod[0])
        elif y <= 22:
            put(img, x0 + 1, y, wod[1])
            put(img, x0 + 2, y, wod[1])
        elif y <= 27:
            put(img, x0 + 1, y, wod[4])
            put(img, x0 + 2, y, wod[2])
        else:
            put(img, x0 + 1, y, wod[3])
            put(img, x0 + 2, y, wod[1])

    # 4. Open pea-pod back wall, curved pointed tips, and interior cavity
    pod_bounds = {
        2: (5, 7),
        3: (5, 11),
        4: (6, 14),
        5: (7, 17),
        6: (7, 19),
        7: (8, 20),
        8: (8, 21),
        39: (8, 21),
        40: (8, 20),
        41: (7, 19),
        42: (7, 17),
        43: (6, 14),
        44: (6, 11),
        45: (6, 8),
    }
    for x in range(9, 39):
        if x in (9, 10, 11, 36, 37, 38):
            pod_bounds[x] = (8, 21)
        elif x in (12, 13, 14, 15, 32, 33, 34, 35):
            pod_bounds[x] = (8, 22)
        else:
            pod_bounds[x] = (8, 23)

    for x, (yt, yb) in pod_bounds.items():
        if x in (2, 45):
            for y in range(yt, yb + 1):
                put(img, x, y, fol[0])
            continue
        put(img, x, yt, fol[0])
        put(img, x, yb, fol[0])
        for y in range(yt + 1, yb):
            # Back rim highlight
            if y == yt + 1:
                if x <= 20:
                    put(img, x, y, fol[6])
                elif x <= 33:
                    put(img, x, y, fol[5])
                else:
                    put(img, x, y, fol[4])
            # Concave inner lining of split pod
            elif 7 <= x <= 40 and y == 10:
                if x <= 24:
                    put(img, x, y, mos[4])
                elif x <= 34:
                    put(img, x, y, mos[3])
                else:
                    put(img, x, y, mos[2])
            elif 7 <= x <= 40 and y == 11:
                put(img, x, y, mos[3] if x <= 26 else mos[2])
            elif 7 <= x <= 40 and 12 <= y <= 15:
                put(img, x, y, fol[1])
            else:
                # Tapered tip surfaces
                put(img, x, y, fol[4] if x < 24 else fol[3])

    # Split-pod V-pinches at left and right ends
    put(img, 6, 9, mos[3])
    put(img, 6, 10, fol[1])
    put(img, 7, 11, fol[1])
    put(img, 41, 9, mos[2])
    put(img, 41, 10, fol[1])
    put(img, 40, 11, fol[0])

    # 5. Row of 5 identical, low, round green pea cushions nestled inside the open pod
    pea_rows = [
        [None, grn[1], grn[1], grn[1], grn[0], None],
        [grn[1], grn[5], grn[5], grn[4], grn[3], grn[0]],
        [grn[1], grn[5], grn[4], grn[4], grn[3], grn[0]],
        [grn[1], grn[4], grn[4], grn[3], grn[2], grn[0]],
        [grn[0], grn[3], grn[3], grn[2], grn[1], grn[0]],
    ]
    for idx in range(5):
        px0 = 9 + idx * 6
        for dy, prow in enumerate(pea_rows):
            py = 10 + dy
            for dx, col in enumerate(prow):
                if col is not None:
                    put(img, px0 + dx, py, col)

    # 6. Front rim lip & curved 3D front hull of the open pea pod
    front_seam_y = {5: 11, 6: 13, 7: 14, 8: 15, 39: 15, 40: 14, 41: 13, 42: 11}
    for x in range(9, 39):
        front_seam_y[x] = 15

    for x, ys in front_seam_y.items():
        yt, yb = pod_bounds[x]
        # Dark inner tuck seam right in front of the low pea cushions
        if ys < yb:
            put(img, x, ys, fol[1] if x <= 30 else fol[0])
        # Bright rolled front lip of the pod
        ylip = ys + 1
        if ylip < yb:
            if x <= 21:
                put(img, x, ylip, fol[6])
            elif x <= 32:
                put(img, x, ylip, fol[5])
            else:
                put(img, x, ylip, fol[4])
        # Front pod hull belly shading (top-left lit to bottom-right shaded)
        for y in range(ylip + 1, yb):
            rel = y - (ylip + 1)
            if rel == 0:
                c = fol[4] if x <= 31 else fol[3]
            elif rel == 1:
                if 12 <= x <= 23:
                    c = fol[4]  # subtle longitudinal pod rib highlight
                elif x <= 29:
                    c = fol[3]
                else:
                    c = fol[2]
            elif rel == 2:
                if x <= 19:
                    c = fol[3]
                elif x <= 33:
                    c = fol[2]
                else:
                    c = fol[1]
            elif rel == 3:
                c = fol[2] if x <= 24 else fol[1]
            else:
                c = fol[1]
            put(img, x, y, c)

    # Cute curled stem & calyx cap at left end of pea pod (x=2..6, y=5..9)
    put(img, 2, 5, fol[0])
    put(img, 3, 5, fol[0])
    put(img, 2, 6, fol[0])
    put(img, 3, 6, mos[3])
    put(img, 3, 7, mos[2])
    put(img, 4, 6, fol[0])
    put(img, 4, 7, fol[6])
    put(img, 5, 7, fol[0])
    put(img, 5, 8, fol[6])
    put(img, 6, 8, fol[5])
    put(img, 4, 8, fol[4])

    return img


def draw_wheel(img, x0, y0, is_rear=False):
    """Draws a 5x5 round button/cart wheel at (x0, y0)."""
    kur = PAL["kuro"]
    ced = PAL["cedar"]
    hi = kur[3] if is_rear else kur[4]
    mid = kur[2] if is_rear else kur[3]
    sh = kur[1]
    hub = ced[3] if is_rear else ced[5]

    for dy in range(5):
        for dx in range(5):
            if (dx in (0, 4)) and (dy in (0, 4)):
                continue
            is_border = (
                dy == 0
                or dy == 4
                or dx == 0
                or dx == 4
            )
            if is_border:
                put(img, x0 + dx, y0 + dy, kur[0])
            elif dx == 2 and dy == 2:
                put(img, x0 + dx, y0 + dy, hub)
            elif dx + dy <= 2:
                put(img, x0 + dx, y0 + dy, hi)
            elif dx + dy == 3:
                put(img, x0 + dx, y0 + dy, mid)
            else:
                put(img, x0 + dx, y0 + dy, sh)


def draw_pearl_4x4(img, x0, y0, ramp):
    """Draws a 4x4 [2,4,4,2] spherical pearl pinhead."""
    rows = [
        (1, [ramp[0], ramp[0]]),
        (0, [ramp[0], ramp[6], ramp[4], ramp[0]]),
        (0, [ramp[0], ramp[4], ramp[2], ramp[0]]),
        (1, [ramp[0], ramp[0]]),
    ]
    for dy, (off, cols) in enumerate(rows):
        for i, col in enumerate(cols):
            put(img, x0 + off + i, y0 + dy, col)


def draw_pearl_4x3(img, x0, y0, ramp):
    """Draws a compact 4x3 [2,4,2] oval pearl pinhead."""
    rows = [
        (1, [ramp[0], ramp[0]]),
        (0, [ramp[0], ramp[6], ramp[3], ramp[0]]),
        (1, [ramp[0], ramp[0]]),
    ]
    for dy, (off, cols) in enumerate(rows):
        for i, col in enumerate(cols):
            put(img, x0 + off + i, y0 + dy, col)


def draw_thimble_pincushion_trolley():
    """32x32 3/4 top-down low 4-wheeled wooden cart carrying an upside-down silver thimble with red pincushion & pins."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    stl = PAL["steel"]
    red = PAL["red"]
    wht = PAL["white"]
    crm = PAL["cream"]
    ced = PAL["cedar"]
    wod = PAL["wood"]
    asp = PAL["asphalt"]

    # 1. Opaque ground contact shadow
    hspan(img, 2, 7, 22, asp[1])
    hspan(img, 3, 5, 22, asp[0])
    hspan(img, 24, 29, 22, asp[1])
    hspan(img, 26, 28, 22, asp[0])
    hspan(img, 3, 6, 23, asp[1])
    hspan(img, 25, 28, 23, asp[1])

    hspan(img, 4, 27, 26, asp[1])
    hspan(img, 6, 25, 26, asp[0])
    hspan(img, 3, 28, 27, asp[1])
    hspan(img, 5, 26, 27, asp[0])
    hspan(img, 3, 28, 28, asp[1])
    hspan(img, 4, 9, 28, asp[0])
    hspan(img, 22, 27, 28, asp[0])
    hspan(img, 4, 8, 29, asp[1])
    hspan(img, 23, 27, 29, asp[1])

    # 2. Rear pair of little wheels (at rear-left and rear-right axles)
    draw_wheel(img, 2, 18, is_rear=True)
    draw_wheel(img, 25, 18, is_rear=True)

    # 3. Small low wooden flatbed cart (x=5..26, y=19..25)
    # Back outline
    hspan(img, 6, 25, 19, wod[0])
    # Top plank plane (y=20..22)
    for y in range(20, 23):
        put(img, 5, y, wod[0])
        put(img, 26, y, wod[0])
        for x in range(6, 26):
            if y == 20:
                c = ced[5] if x <= 14 else ced[4]
            elif y == 21:
                if x in (8, 23):
                    c = ced[2]  # plank seam
                elif 10 <= x <= 22:
                    c = ced[1]  # contact shadow around thimble base
                else:
                    c = ced[4] if x < 10 else ced[3]
            else:  # y == 22
                if 11 <= x <= 21:
                    c = ced[2]  # cast shadow of thimble on cart deck
                elif x in (8, 23):
                    c = ced[3]
                else:
                    c = ced[5] if x < 11 else ced[4]
            put(img, x, y, c)

    # Front top bevel edge (y=23)
    put(img, 5, 23, wod[0])
    put(img, 26, 23, wod[0])
    for x in range(6, 26):
        if x <= 14:
            put(img, x, 23, ced[6])
        elif x <= 21:
            put(img, x, 23, ced[5])
        else:
            put(img, x, 23, ced[4])

    # Front wooden apron board (y=24) & bottom outline (y=25)
    put(img, 5, 24, wod[0])
    put(img, 26, 24, wod[0])
    for x in range(6, 26):
        if x in (11, 20):
            put(img, x, 24, wod[2])  # vertical plank joint
        elif x in (9, 22):
            put(img, x, 24, stl[3])  # tiny corner rivet bolt
        elif x <= 15:
            put(img, x, 24, ced[3])
        elif x <= 22:
            put(img, x, 24, ced[2])
        else:
            put(img, x, 24, ced[1])
    hspan(img, 5, 26, 25, wod[0])

    # 4. Front pair of little wheels (at front-left and front-right corners)
    draw_wheel(img, 4, 24, is_rear=False)
    draw_wheel(img, 23, 24, is_rear=False)

    # 5. Upside-down big silver thimble sitting on the wooden cart deck (y=12..22)
    # Narrower closed bottom resting on wood at y=22, flaring wider to open collar at y=12..15
    body_spans = {
        15: (8, 23),
        16: (8, 23),
        17: (8, 23),
        18: (9, 22),
        19: (9, 22),
        20: (10, 21),
        21: (10, 21),
        22: (11, 20),
    }

    for y, (xl, xr) in body_spans.items():
        if y == 22:
            hspan(img, xl, xr, y, stl[0])
            continue
        put(img, xl, y, stl[0])
        put(img, xr, y, stl[0])
        inner_w = max(1, xr - xl - 2)
        for x in range(xl + 1, xr):
            t = (x - (xl + 1)) / inner_w
            if t < 0.13:
                idx = 4
            elif t < 0.32:
                idx = 6
            elif t < 0.50:
                idx = 5
            elif t < 0.68:
                idx = 4
            elif t < 0.85:
                idx = 3
            else:
                idx = 2 if y < 20 else 1

            # Machined staggered thimble dimples separated by smooth ridges
            if y == 16 and x in (10, 12, 14, 16, 18, 20):
                idx = max(1, idx - 2)
            elif y == 18 and x in (11, 13, 15, 17, 19):
                idx = max(1, idx - 2)
            elif y == 20 and x in (12, 14, 16, 18):
                idx = max(1, idx - 2)

            put(img, x, y, stl[idx])

    # 6. Domed red velvet pincushion bulging from the open top of the thimble (x=8..23, y=6..13)
    dome_spans = {
        6: (12, 19),
        7: (10, 21),
        8: (9, 22),
        9: (8, 23),
        10: (8, 23),
        11: (8, 23),
        12: (9, 22),
        13: (12, 19),
    }
    for y, (xl, xr) in dome_spans.items():
        for x in range(xl, xr + 1):
            is_top_or_side = (
                y == 6
                or x == xl
                or x == xr
                or (y == 7 and (x < 12 or x > 19))
                or (y == 8 and (x < 10 or x > 21))
            )
            if is_top_or_side and y <= 11:
                put(img, x, y, red[0])
            else:
                dist = math.hypot(x - 12.2, (y - 7.8) * 1.25)
                if dist < 2.3:
                    c = red[5]
                elif dist < 4.6:
                    c = red[4]
                elif dist < 7.2:
                    c = red[3]
                elif dist < 9.4:
                    c = red[2]
                else:
                    c = red[1]
                put(img, x, y, c)

    # Curved 3/4 rolled silver collar wrapping the base of the red pincushion (x=7..24)
    collar_top_y = {}
    for x in range(7, 25):
        if x in (7, 8, 23, 24):
            collar_top_y[x] = 12
        elif x in (9, 10, 11, 20, 21, 22):
            collar_top_y[x] = 13
        else:
            collar_top_y[x] = 14

    for x, yc in collar_top_y.items():
        if x in (7, 24):
            put(img, x, yc - 1, stl[0])
            put(img, x, yc, stl[0])
            put(img, x, yc + 1, stl[0])
            continue
        # Plush shadow crease where cushion tucks into silver collar
        put(img, x, yc - 1, red[1] if x <= 16 else red[0])
        # Upper and lower rows of rolled silver collar
        if x <= 10:
            c_hi, c_lo = stl[5], stl[4]
        elif x <= 14:
            c_hi, c_lo = stl[6], stl[5]
        elif x <= 18:
            c_hi, c_lo = stl[5], stl[4]
        elif x <= 21:
            c_hi, c_lo = stl[4], stl[3]
        else:
            c_hi, c_lo = stl[3], stl[2]
        put(img, x, yc, c_hi)
        put(img, x, yc + 1, c_lo)
        # Underside collar groove
        if yc + 2 <= 16:
            put(img, x, yc + 2, stl[2] if x <= 16 else stl[1])

    # 7. Sewing pins & pearl pinheads (3 oversized pearls breaking upper outline + 3 surface pins)
    # Pin shafts & velvet pinholes first
    # Oversized Pin 1 (upper-left)
    put(img, 9, 10, red[1])
    put(img, 9, 9, stl[3])
    put(img, 8, 8, stl[5])

    # Oversized Pin 2 (tallest top crown)
    put(img, 14, 7, red[1])
    put(img, 14, 6, stl[4])
    put(img, 14, 5, stl[6])

    # Oversized Pin 3 (upper-right)
    put(img, 18, 8, red[1])
    put(img, 18, 7, stl[3])
    put(img, 19, 6, stl[5])

    # Surface Pin 4 (left-center top slope)
    put(img, 12, 11, red[1])
    put(img, 12, 10, stl[5])

    # Surface Pin 5 (front-right slope)
    put(img, 16, 13, red[0])
    put(img, 16, 12, stl[4])

    # Side-top Pin 6 (far-right dome slope)
    put(img, 19, 10, red[0])
    put(img, 20, 9, stl[4])

    # Pearl pinheads
    draw_pearl_4x4(img, 4, 4, wht)
    draw_pearl_4x4(img, 12, 1, wht)
    draw_pearl_4x4(img, 20, 2, wht)

    draw_pearl_4x3(img, 10, 7, crm)
    draw_pearl_4x3(img, 15, 9, wht)
    draw_pearl_4x3(img, 21, 7, crm)

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-fairy-pea-pod-spectator-seat", (48, 32), draw_pea_pod_spectator_seat()),
        ("fa-fairy-thimble-pincushion-trolley", (32, 32), draw_thimble_pincushion_trolley()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()