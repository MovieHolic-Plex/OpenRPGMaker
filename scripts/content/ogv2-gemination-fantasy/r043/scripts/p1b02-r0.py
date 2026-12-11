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
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def pset(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            pset(img, x, y, color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        pset(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        pset(img, x, y, color)


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    px = img.load()
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_blunt_shield_end(img, x0, is_left):
    """Draws a stout 9px-wide blunt shield-shaped cradle end in 3/4 top-down view."""
    kuro = PAL["kuro"]
    steel = PAL["steel"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]

    # Determine horizontal span per row y in [3..23] for a blunt dwarf shield
    def row_span(y):
        if y == 3:
            return (x0 + 1, x0 + 7)
        if 4 <= y <= 15:
            return (x0, x0 + 8)
        if 16 <= y <= 18:
            return (x0 + 1, x0 + 7)
        if 19 <= y <= 21:
            return (x0 + 1, x0 + 7) if y == 19 else (x0 + 2, x0 + 6)
        if 22 <= y <= 23:
            return (x0 + 2, x0 + 6)
        return None

    def inside(x, y):
        sp = row_span(y)
        return sp is not None and sp[0] <= x <= sp[1]

    for y in range(3, 24):
        sp = row_span(y)
        if sp is None:
            continue
        lx, rx = sp
        for x in range(lx, rx + 1):
            is_edge = not (
                inside(x - 1, y) and inside(x + 1, y) and inside(x, y - 1) and inside(x, y + 1)
            )
            if is_edge:
                pset(img, x, y, kuro[0])
                continue

            # 3/4 top plane thickness of shield crest (y = 4..6)
            if y <= 6:
                if y == 4:
                    col = steel[5] if (is_left or x < lx + 5) else steel[4]
                elif y == 5:
                    if x in (lx + 1, rx - 1):
                        col = steel[4] if is_left else steel[3]
                    else:
                        col = cedar[4] if is_left else wood[5]
                else:
                    col = steel[4] if x < (lx + rx) // 2 else steel[3]
                pset(img, x, y, col)
                continue

            # Iron shield binding rim (1px inside the dark outline)
            on_iron_rim = (
                x == lx + 1 or x == rx - 1 or y == 22 or (y >= 19 and (x <= lx + 1 or x >= rx - 1))
            )
            if on_iron_rim:
                if is_left:
                    col = steel[4] if x <= (lx + rx) // 2 and y < 19 else steel[2]
                else:
                    col = steel[3] if x == lx + 1 and y < 18 else (steel[2] if y < 16 else kuro[2])
                pset(img, x, y, col)
            else:
                # Oak wood core of the shield face with subtle vertical plank seam
                mid_x = (lx + rx) // 2
                if x == mid_x:
                    col = wood[1] if y > 14 else wood[2]
                elif is_left:
                    if x < mid_x:
                        col = wood[5] if y < 12 else wood[4]
                    else:
                        col = wood[4] if y < 11 else wood[3]
                else:
                    if x < mid_x:
                        col = wood[4] if y < 12 else wood[3]
                    else:
                        col = wood[3] if y < 10 else wood[2]
                pset(img, x, y, col)

    # Corner iron rivets on shield rim
    rivet_hi = steel[6] if is_left else steel[5]
    pset(img, x0 + 1, 7, rivet_hi)
    pset(img, x0 + 7, 7, steel[4])
    pset(img, x0 + 2, 18, steel[4] if is_left else steel[3])
    pset(img, x0 + 6, 18, steel[3] if is_left else kuro[3])

    # Central domed iron shield boss (3x4 umbo)
    bx = x0 + 3
    by = 12
    fill_rect(img, bx, by, bx + 2, by + 2, steel[3] if is_left else steel[2])
    pset(img, bx, by, steel[6] if is_left else steel[5])
    pset(img, bx + 1, by, steel[5] if is_left else steel[4])
    pset(img, bx, by + 1, steel[4] if is_left else steel[3])
    pset(img, bx + 2, by + 2, kuro[1])
    hline(img, bx, bx + 2, by + 3, kuro[0])


def build_shield_bellows_cradle():
    """fa-dwarf-shield-bellows-cradle: 48x32 px."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    kuro = PAL["kuro"]
    steel = PAL["steel"]
    asphalt = PAL["asphalt"]
    wood = PAL["wood"]
    maple = PAL["maple"]
    red = PAL["red"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]

    # 1. Opaque contact shadow beneath the curved rockers
    hline(img, 13, 34, 30, asphalt[0])
    pset(img, 11, 30, asphalt[1])
    pset(img, 12, 30, asphalt[1])
    pset(img, 35, 30, asphalt[1])
    pset(img, 36, 30, asphalt[1])
    hline(img, 9, 38, 29, kuro[0])
    hline(img, 7, 8, 29, asphalt[1])
    hline(img, 39, 40, 29, asphalt[1])
    hline(img, 5, 9, 27, asphalt[1])
    hline(img, 38, 42, 27, asphalt[1])

    # 2. Rear curved iron rocker scroll tips peeking behind left & right shield ends
    # Left rear scroll (x=1..3, y=14..17)
    fill_rect(img, 1, 14, 3, 17, kuro[0])
    pset(img, 2, 15, steel[4])
    pset(img, 1, 15, steel[3])
    pset(img, 2, 16, kuro[3])
    # Right rear scroll (x=44..46, y=14..17)
    fill_rect(img, 44, 14, 46, 17, kuro[0])
    pset(img, 45, 15, steel[3])
    pset(img, 45, 16, kuro[2])

    # 3. Back bellows leather rim with accordion zig-zag profile (x=11..36, y=4..6)
    for x in range(11, 37):
        k = (x - 12) % 4
        top_y = 4 if k in (0, 1) else 5
        pset(img, x, top_y, maple[0])
        if top_y == 4:
            pset(img, x, 5, maple[4] if x < 26 else maple[3])
        pset(img, x, 6, maple[1] if k in (2, 3) else maple[2])

    # 4. Pale mattress visible in 3/4 top opening (x=11..36, y=6..14)
    draw.rectangle([11, 7, 36, 13], fill=cream[4])
    hline(img, 11, 36, 6, cream[0])
    vline(img, 11, 7, 13, cream[1])
    vline(img, 36, 7, 13, cream[1])

    # Soft loft shading on the pale mattress
    for y in range(7, 14):
        for x in range(12, 36):
            if y in (7, 8) and x < 31:
                col = cream[6] if x < 24 else cream[5]
            elif y <= 11 and x < 33:
                col = cream[5]
            elif y == 12:
                col = cream[4]
            else:
                col = cream[3]
            pset(img, x, y, col)

    # Plump pale bolster pillow on the left head of the mattress (x=12..17, y=7..13)
    for y in range(7, 13):
        for x in range(12, 18):
            if x == 17:
                pset(img, x, y, cream[3])
            elif y <= 9 and x <= 15:
                pset(img, x, y, cream[6])
            elif y <= 11:
                pset(img, x, y, cream[5])
            else:
                pset(img, x, y, cream[4])
    vline(img, 18, 7, 13, cream[2])
    pset(img, 12, 7, cream[4])
    pset(img, 12, 12, cream[3])

    # Quilted mattress tuft dimples across the sleeping surface
    for tx, ty in [(21, 9), (26, 9), (31, 9), (23, 11), (28, 11), (33, 11)]:
        pset(img, tx, ty, cream[2])
        pset(img, tx - 1, ty - 1, cream[6])
        pset(img, tx + 1, ty, cream[3])

    # 5. Front bellows side wall: deep red leather accordion pleats (x=12..35, y=13..24)
    for x in range(12, 36):
        k = (x - 12) % 4
        # Top edge zig-zags into the mattress tuck
        lip_y = 13 if k in (0, 1) else 14
        bot_y = 24 if k in (0, 1) else 23
        right_falloff = 1 if x >= 30 else 0

        if lip_y == 14:
            pset(img, x, 13, cream[2])
        pset(img, x, lip_y, maple[0] if k == 3 else (maple[5 - right_falloff] if k == 1 else maple[4 - right_falloff]))

        for y in range(lip_y + 1, bot_y):
            # Subtle horizontal bellows fold inflection at y=19
            lower = 1 if y >= 20 else 0
            if k == 0:
                idx = max(2, 4 - lower - right_falloff)
                col = red[4] if (y in (15, 16) and right_falloff == 0) else maple[idx]
            elif k == 1:
                if y <= 16 and right_falloff == 0:
                    col = maple[5]
                else:
                    idx = max(2, 4 - lower - right_falloff)
                    col = red[3] if (y == 17 and right_falloff == 0) else maple[idx]
            elif k == 2:
                idx = max(1, 2 - lower)
                col = maple[idx]
            else:
                col = maple[1] if y <= 16 else maple[0]

            if y == 19 and k in (0, 1):
                col = maple[max(2, 3 - right_falloff)]
            pset(img, x, y, col)

        pset(img, x, bot_y, maple[0])

    # Brass/iron tacks along left & right leather binding strips
    for ty in (15, 18, 21):
        pset(img, 12, ty, yellow[4])
        pset(img, 35, ty, yellow[3])

    # 6. Iron mounting struts connecting cradle frame & shields down to curved rockers
    for sx in (6, 7, 23, 24, 40, 41):
        vline(img, sx, 23, 27, kuro[0])
    vline(img, 7, 23, 25, steel[3])
    vline(img, 23, 24, 26, steel[3])
    vline(img, 40, 23, 25, steel[2])

    # 7. Two blunt shield-shaped ends (left at x=3..11, right at x=36..44)
    draw_blunt_shield_end(img, 3, is_left=True)
    draw_blunt_shield_end(img, 36, is_left=False)

    # 8. Sweeping curved iron rocker rail across bottom front (x=2..45) with curled scroll tips
    for x in range(4, 44):
        dx = (x - 23.5) / 19.5
        y_top = int(round(26.2 - 4.4 * (dx * dx)))
        pset(img, x, y_top, kuro[0])
        lit = steel[5] if x < 22 else (steel[4] if x < 34 else steel[3])
        mid = steel[3] if x < 25 else kuro[3]
        pset(img, x, y_top + 1, lit)
        pset(img, x, y_top + 2, mid)
        pset(img, x, y_top + 3, kuro[0])

    # Curled wrought-iron scroll tips at left (x=1..5, y=19..24) and right (x=42..46, y=19..24)
    left_scroll = [
        (2, 19, kuro[0]), (3, 19, kuro[0]), (4, 19, kuro[0]),
        (1, 20, kuro[0]), (2, 20, steel[5]), (3, 20, steel[4]), (4, 20, kuro[0]),
        (1, 21, kuro[0]), (2, 21, steel[4]), (3, 21, kuro[0]), (4, 21, kuro[3]),
        (1, 22, kuro[0]), (2, 22, steel[4]), (3, 22, steel[5]), (4, 22, steel[5]),
        (2, 23, kuro[0]), (3, 23, steel[3]), (4, 23, steel[3]),
        (3, 24, kuro[0]),
    ]
    for sx, sy, col in left_scroll:
        pset(img, sx, sy, col)

    right_scroll = [
        (43, 19, kuro[0]), (44, 19, kuro[0]), (45, 19, kuro[0]),
        (43, 20, kuro[0]), (44, 20, steel[3]), (45, 20, steel[4]), (46, 20, kuro[0]),
        (43, 21, kuro[2]), (44, 21, kuro[0]), (45, 21, steel[3]), (46, 21, kuro[0]),
        (43, 22, steel[3]), (44, 22, steel[3]), (45, 22, steel[2]), (46, 22, kuro[0]),
        (43, 23, kuro[2]), (44, 23, kuro[2]), (45, 23, kuro[0]),
        (44, 24, kuro[0]),
    ]
    for sx, sy, col in right_scroll:
        pset(img, sx, sy, col)

    return img


def shade_copper_tube_mask(img, samples):
    """Renders a 3D shaded cylindrical copper tube with 1px dark copper outline from centerline samples."""
    orange = PAL["orange"]
    brick = PAL["brick"]
    cream = PAL["cream"]
    w, h = img.size

    best = {}
    for y in range(h):
        for x in range(w):
            min_ratio = 999.0
            best_sample = None
            for px, py, rad in samples:
                if abs(x - px) > rad + 1.0 or abs(y - py) > rad + 1.0:
                    continue
                d = math.hypot(x - px, y - py)
                if d <= rad:
                    ratio = d / rad
                    if ratio < min_ratio:
                        min_ratio = ratio
                        best_sample = (px, py, rad, d)
            if best_sample is not None:
                best[(x, y)] = best_sample

    lx, ly, lz = -0.52, -0.58, 0.63

    for (x, y), (px, py, rad, d) in best.items():
        is_edge = (
            (x - 1, y) not in best
            or (x + 1, y) not in best
            or (x, y - 1) not in best
            or (x, y + 1) not in best
        )
        if is_edge:
            pset(img, x, y, orange[0])
            continue

        nx = (x - px) / rad
        ny = (y - py) / rad
        nz = math.sqrt(max(0.0, 1.0 - nx * nx - ny * ny))
        ndotl = nx * lx + ny * ly + nz * lz

        if ndotl > 0.91:
            col = cream[6]
        elif ndotl > 0.76:
            col = orange[5]
        elif ndotl > 0.54:
            col = orange[4]
        elif ndotl > 0.28:
            col = orange[3]
        elif ndotl > 0.04:
            col = orange[2]
        else:
            # Subtle warm metallic bounce light near the shaded cylinder rim
            if d > rad - 1.85 and (nx > 0.25 or ny > 0.25):
                col = orange[2] if ndotl > -0.18 else brick[2]
            else:
                col = orange[1]
        pset(img, x, y, col)


def build_copper_tuba():
    """fa-dwarf-copper-tuba: 32x48 px."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    kuro = PAL["kuro"]
    asphalt = PAL["asphalt"]
    steel = PAL["steel"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    orange = PAL["orange"]
    brick = PAL["brick"]
    cha = PAL["cha"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]

    # 1. Opaque contact shadow under the squat oak shoe
    hline(img, 4, 11, 45, kuro[0])
    hline(img, 20, 27, 45, kuro[0])
    hline(img, 12, 19, 45, asphalt[1])
    pset(img, 3, 45, asphalt[1])
    pset(img, 28, 45, asphalt[1])
    hline(img, 5, 10, 46, asphalt[0])
    hline(img, 21, 26, 46, asphalt[0])

    # 2. Squat oak shoe — back & side 3/4 top deck (y=33..37)
    for y in range(33, 38):
        inset = max(0, 36 - y)
        lx = 3 + (1 if inset >= 2 else 0) + (1 if inset >= 3 else 0)
        rx = 28 - (1 if inset >= 2 else 0) - (1 if inset >= 3 else 0)
        for x in range(lx, rx + 1):
            if y == 33 or x == lx or x == rx:
                pset(img, x, y, wood[0])
            elif 8 <= x <= 23 and y >= 35:
                # Hollowed oak cradle pocket where the copper bottom bow rests
                pset(img, x, y, wood[1] if y == 35 else wood[0])
            else:
                pset(img, x, y, cedar[4] if x < 16 else wood[5])

    # 3. Rear broad conical copper stack descending from the upward-facing bell (behind front loop)
    stack_samples = []
    for i in range(45):
        t = i / 44.0
        sy = 7.5 + t * 27.5
        if t < 0.30:
            u = t / 0.30
            sx = 11.5 - 2.0 * u
            sr = 8.4 * (1.0 - u) + 5.0 * u
        else:
            u = (t - 0.30) / 0.70
            sx = 9.5 - 0.5 * math.sin(u * math.pi) + 2.5 * (u * u)
            sr = 5.0 * (1.0 - u) + 3.8 * u
        stack_samples.append((sx, sy, sr))
    shade_copper_tube_mask(img, stack_samples)

    # Slightly darken lower rear stack where it recedes behind the front loop
    px = img.load()
    for y in range(15, 34):
        for x in range(9, 16):
            if px[x, y][3] == 255 and px[x, y] in (orange[4], orange[5], cream[6]):
                pset(img, x, y, orange[2] if x >= 12 else orange[3])

    # 4. Dark space at the front (recessed interior pocket framed by the enormous front loop)
    for y in range(17, 34):
        for x in range(10, 24):
            dx = (x - 16.8) / 6.6
            dy = (y - 25.5) / 8.4
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.76:
                    pset(img, x, y, cha[0])
                elif d2 > 0.55 and x < 14:
                    pset(img, x, y, brick[0])
                else:
                    pset(img, x, y, kuro[0])

    # Subtle compact brass rotary valves tucked against the inner-left edge of the dark space
    for vy in (22, 25, 28):
        pset(img, 12, vy, yellow[2])
        pset(img, 13, vy, yellow[4])
        pset(img, 14, vy, yellow[3])
        pset(img, 15, vy, yellow[0])
        pset(img, 13, vy + 1, yellow[1])
        pset(img, 14, vy + 1, yellow[0])
    vline(img, 12, 21, 29, steel[3])

    # 5. Flared copper bell facing straight upward in 3/4 top-down view (cx=11.5, cy=7.0)
    bcx, bcy = 11.5, 7.0
    orx, ory = 9.5, 4.8
    irx, iry = 7.4, 3.4

    def in_bell(x, y):
        dx = (x - bcx) / orx
        dy = (y - bcy) / ory
        return (dx * dx + dy * dy) <= 1.0

    for y in range(2, 13):
        for x in range(2, 22):
            if not in_bell(x, y):
                continue
            is_outer_edge = not (
                in_bell(x - 1, y) and in_bell(x + 1, y) and in_bell(x, y - 1) and in_bell(x, y + 1)
            )
            if is_outer_edge:
                pset(img, x, y, orange[0])
                continue

            idx = (x - bcx) / irx
            idy = (y - bcy) / iry
            id2 = idx * idx + idy * idy

            if id2 > 1.0:
                # Rolled copper bell rim lip
                if y <= 5 and x <= 11:
                    col = cream[6] if (y in (3, 4) and 6 <= x <= 9) else orange[5]
                elif x <= 15 and y >= 9:
                    col = orange[5] if x <= 10 else orange[4]
                elif x < 17:
                    col = orange[4]
                else:
                    col = orange[3] if y <= 8 else orange[2]
                pset(img, x, y, col)
            else:
                # Upward-facing bell interior throat (shadowed on top-left, lit on right/bottom-right flare)
                tdx = (x - 10.6) / 4.2
                tdy = (y - 7.6) / 2.1
                td2 = tdx * tdx + tdy * tdy
                if td2 < 0.38:
                    col = kuro[0]
                elif td2 < 0.85:
                    col = brick[0] if x <= 12 else orange[0]
                else:
                    if x >= 15 and y >= 6:
                        col = orange[4] if id2 > 0.72 else orange[3]
                    elif x >= 12 or y >= 8:
                        col = orange[2] if x >= 13 else orange[1]
                    else:
                        col = brick[1] if y <= 5 else orange[1]
                pset(img, x, y, col)

    # 6. One enormous loop of copper tubing framing the dark space at the front
    loop_samples = []
    num_pts = 180
    for i in range(num_pts):
        ang = (2.0 * math.pi * i) / num_pts
        # Oval torus loop framing the dark front chamber
        cx_pt = 17.0 + 8.3 * math.cos(ang)
        cy_pt = 25.8 + 9.7 * math.sin(ang)
        # Gradual conical bore taper from fat bottom bow (3.6) up right (3.2) across top (2.8) down front-left (2.6)
        # sin(ang)=+1 is bottom, cos(ang)=+1 is right, sin(ang)=-1 is top, cos(ang)=-1 is left
        taper = (
            3.05
            + 0.48 * math.sin(ang)
            + 0.22 * math.cos(ang)
        )
        loop_samples.append((cx_pt, cy_pt, taper))

    shade_copper_tube_mask(img, loop_samples)

    # Soldered brass joint ferrules & small side mouthpiece receiver on the copper loop
    # Left-front branch brass ferrule (y=23..24)
    for x in range(6, 12):
        if px[x, 23][3] == 255:
            if x in (6, 11):
                pset(img, x, 23, yellow[0])
                pset(img, x, 24, yellow[0])
            else:
                col = yellow[5] if x == 7 else (yellow[4] if x == 8 else yellow[2])
                pset(img, x, 23, col)
                pset(img, x, 24, yellow[3] if x <= 8 else yellow[1])

    # Right branch brass ferrule (y=25..26)
    for x in range(22, 29):
        if px[x, 25][3] == 255:
            if x in (22, 28):
                pset(img, x, 25, yellow[0])
                pset(img, x, 26, yellow[0])
            else:
                col = yellow[5] if x == 24 else (yellow[4] if x in (23, 25) else yellow[2])
                pset(img, x, 25, col)
                pset(img, x, 26, yellow[3] if x <= 25 else yellow[1])

    # Small brass mouthpiece receiver projecting on upper-right side (x=28..30, y=18..20)
    pset(img, 28, 18, yellow[0])
    pset(img, 29, 18, yellow[0])
    pset(img, 28, 19, yellow[4])
    pset(img, 29, 19, yellow[5])
    pset(img, 30, 19, yellow[0])
    pset(img, 28, 20, yellow[0])
    pset(img, 29, 20, yellow[0])

    # 7. Squat oak shoe — front cradle lip & heavy oak block face (y=36..44) overlapping bottom bow
    for x in range(3, 29):
        # Curved front saddle lip dips in the center so the copper tuba clearly sits IN the shoe
        if 10 <= x <= 22:
            y_lip = 39 if 12 <= x <= 20 else 38
        else:
            y_lip = 37

        # Arch cutout under the center between the two squat oak feet
        y_bot = 43 if 12 <= x <= 19 else 44

        for y in range(y_lip, y_bot + 1):
            is_border = (
                x in (3, 28)
                or y == y_lip
                or y == y_bot
                or (y == 44 and x in (11, 20))
            )
            if is_border:
                if y == y_lip and 4 < x < 27 and not (11 <= x <= 21):
                    pset(img, x, y, cedar[5] if x < 12 else wood[5])
                else:
                    pset(img, x, y, wood[0])
                continue

            # Oak front plank shading + woodgrain lines
            if y == y_lip + 1:
                col = wood[5] if x < 14 else wood[4]
            elif (y == 41 and x in (6, 7, 8, 15, 16, 23, 24)) or y == y_bot - 1:
                col = wood[2] if x < 16 else wood[1]
            else:
                col = wood[4] if x < 13 else (wood[3] if x < 22 else wood[2])
            pset(img, x, y, col)

        # Crisp dark crease along saddle rim against the copper bottom bow
        if 10 <= x <= 22:
            pset(img, x, y_lip, wood[0])
            if y_lip + 1 < y_bot:
                pset(img, x, y_lip + 1, cedar[4] if x < 17 else wood[4])

    # Riveted iron binding straps on left and right shoulders of the squat oak shoe
    for sx, lit in [(5, True), (25, False)]:
        vline(img, sx, 37, 43, steel[0])
        vline(img, sx + 1, 37, 43, steel[4] if lit else steel[2])
        pset(img, sx + 1, 37, steel[5] if lit else steel[4])
        pset(img, sx + 1, 40, steel[6] if lit else steel[4])
        pset(img, sx + 1, 43, steel[0])

    return img


def draw_polished_iron_ball(img, cx, cy, r, finger_holes):
    """Draws a mirror-polished dark iron bowling ball with 1px dark iron outline & 3 finger holes."""
    kuro = PAL["kuro"]
    steel = PAL["steel"]
    coolwhite = PAL["coolwhite"]

    def inside(x, y):
        return math.hypot(x - cx, y - cy) <= r

    x_min = int(math.floor(cx - r - 1))
    x_max = int(math.ceil(cx + r + 1))
    y_min = int(math.floor(cy - r - 1))
    y_max = int(math.ceil(cy + r + 1))

    lx, ly, lz = -0.48, -0.52, 0.71

    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            if not inside(x, y):
                continue
            is_edge = not (
                inside(x - 1, y) and inside(x + 1, y) and inside(x, y - 1) and inside(x, y + 1)
            )
            if is_edge:
                pset(img, x, y, kuro[0])
                continue

            d = math.hypot(x - cx, y - cy)
            nx = (x - cx) / r
            ny = (y - cy) / r
            nz = math.sqrt(max(0.0, 1.0 - nx * nx - ny * ny))
            ndotl = nx * lx + ny * ly + nz * lz

            if ndotl > 0.93:
                col = coolwhite[5]
            elif ndotl > 0.84:
                col = steel[6]
            elif ndotl > 0.70:
                col = steel[5]
            elif ndotl > 0.52:
                col = kuro[5]
            elif ndotl > 0.32:
                col = kuro[4]
            elif ndotl > 0.10:
                col = kuro[3]
            else:
                # Polished metal rim bounce reflection inside the lower-right crescent
                if d > r - 2.1 and (nx > 0.15 or ny > 0.25):
                    col = kuro[4] if d > r - 1.5 else kuro[3]
                else:
                    col = kuro[2] if ndotl > -0.14 else kuro[1]
            pset(img, x, y, col)

    # Three bowling finger holes with subtle catch-light on the lower-right lip
    for hx, hy in finger_holes:
        pset(img, hx, hy, kuro[0])
        if inside(hx + 1, hy + 1):
            d_lip = math.hypot((hx + 1) - cx, (hy + 1) - cy)
            if d_lip < r - 1.0:
                pset(img, hx + 1, hy + 1, steel[4])


def draw_wooden_stop(img, x0, x1, y_top, y_split, y_bot, is_left):
    """Draws a stout blunt oak wooden stop block in 3/4 top-down view."""
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    yellow = PAL["yellow"]

    for y in range(y_top, y_bot + 1):
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (y_top, y_bot):
                pset(img, x, y, wood[0])
                continue

            if y < y_split:
                # Visible 3/4 flat blunt top plane
                if is_left:
                    col = cedar[5] if (y == y_top + 1 and x <= x0 + 2) else wood[6]
                else:
                    col = wood[5] if y == y_top + 1 else wood[4]
            elif y == y_split:
                # Crisp bevel edge between top plane and front face
                col = cedar[4] if is_left else wood[5]
            else:
                # Vertical front block face with oak grain
                if is_left:
                    col = wood[4] if x < (x0 + x1) // 2 else wood[3]
                    if x == x0 + 2 and y >= y_split + 2:
                        col = wood[2]
                else:
                    col = wood[3] if x <= (x0 + x1) // 2 else wood[2]
                    if x == x1 - 1 and y >= y_split + 2:
                        col = wood[1]
            pset(img, x, y, col)

    # Brass mounting bolt anchoring the wooden stop to the brass V-cradle
    bx = (x0 + x1) // 2
    by = y_split + 2
    pset(img, bx, by, yellow[4] if is_left else yellow[3])


def build_iron_bowling_ball_cradle():
    """fa-dwarf-iron-bowling-ball-cradle: 32x32 px."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    kuro = PAL["kuro"]
    asphalt = PAL["asphalt"]
    yellow = PAL["yellow"]

    # 1. Opaque contact shadow following V-footprint + projecting foremost ball
    for dx in range(0, 5):
        hline(img, 3 + dx, 6 + dx, 18 + dx, asphalt[1])
        hline(img, 25 - dx, 28 - dx, 18 + dx, asphalt[1])
    hline(img, 6, 10, 26, kuro[0])
    hline(img, 21, 25, 26, kuro[0])
    pset(img, 5, 26, asphalt[1])
    pset(img, 26, 26, asphalt[1])
    hline(img, 11, 20, 27, kuro[0])
    hline(img, 12, 19, 28, asphalt[1])
    hline(img, 14, 17, 29, asphalt[0])

    # 2. Low V-shaped brass cradle — back cross-rail & recessed V-trough bed
    for y in range(8, 13):
        for x in range(3, 29):
            if y == 8 or x in (3, 28):
                pset(img, x, y, yellow[0])
            elif y == 9:
                pset(img, x, y, yellow[4] if x < 18 else yellow[3])
            elif y == 10:
                pset(img, x, y, yellow[3] if x < 16 else yellow[2])
            else:
                pset(img, x, y, yellow[1])

    # Dark brass interior V-bed floor so no gaps appear between the three spheres
    for y in range(11, 24):
        span = max(3, 13 - (y - 11))
        lx = max(3, int(15.5 - span))
        rx = min(28, int(15.5 + span))
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 23:
                pset(img, x, y, yellow[0])
            else:
                pset(img, x, y, yellow[1] if y < 19 else yellow[2])

    # 3. Rear pair of polished iron bowling balls nestled in the wide back of the V
    draw_polished_iron_ball(
        img, cx=10.0, cy=10.2, r=5.4,
        finger_holes=[(11, 8), (12, 10), (10, 11)],
    )
    draw_polished_iron_ball(
        img, cx=21.0, cy=10.2, r=5.4,
        finger_holes=[(20, 7), (22, 9), (20, 10)],
    )

    # 4. Left & Right diagonal brass V-arms (visible 3/4 top bevel + low outer vertical brass face)
    # Left diagonal V-arm: runs from x=2..4 at y=10 down-right to x=8..10 at y=19
    for step in range(8):
        ax = 2 + step
        ay = 10 + step
        # 3px beveled top rail of the left V-arm
        pset(img, ax, ay, yellow[0])
        pset(img, ax + 1, ay, yellow[5] if step < 5 else yellow[4])
        pset(img, ax + 2, ay, yellow[4])
        pset(img, ax + 3, ay, yellow[0])
        # Low vertical front-left brass face hanging 4px below top bevel
        pset(img, ax, ay + 1, yellow[0])
        pset(img, ax, ay + 2, yellow[0])
        pset(img, ax, ay + 3, yellow[0])
        pset(img, ax, ay + 4, yellow[0])
        for fy in range(1, 4):
            col = yellow[3] if fy == 1 else yellow[2]
            pset(img, ax + 1, ay + fy, col)
            if fy <= 2:
                pset(img, ax + 2, ay + fy, yellow[3] if fy == 1 else yellow[2])
        pset(img, ax + 1, ay + 4, yellow[0])

    # Right diagonal V-arm: runs from x=27..29 at y=10 down-left to x=21..23 at y=19
    for step in range(8):
        ax = 29 - step
        ay = 10 + step
        # 3px beveled top rail of the right V-arm
        pset(img, ax, ay, yellow[0])
        pset(img, ax - 1, ay, yellow[4] if step < 4 else yellow[3])
        pset(img, ax - 2, ay, yellow[3])
        pset(img, ax - 3, ay, yellow[0])
        # Shaded low vertical front-right brass face
        pset(img, ax, ay + 1, yellow[0])
        pset(img, ax, ay + 2, yellow[0])
        pset(img, ax, ay + 3, yellow[0])
        pset(img, ax, ay + 4, yellow[0])
        for fy in range(1, 4):
            col = yellow[2] if fy == 1 else yellow[1]
            pset(img, ax - 1, ay + fy, col)
            if fy <= 2:
                pset(img, ax - 2, ay + fy, yellow[2] if fy == 1 else yellow[1])
        pset(img, ax - 1, ay + 4, yellow[0])

    # Brass rivets along V-arms
    pset(img, 4, 13, yellow[5])
    pset(img, 7, 16, yellow[5])
    pset(img, 27, 13, yellow[4])
    pset(img, 24, 16, yellow[4])

    # Low front brass cross-saddle under the foremost ball (x=10..21, y=23..25)
    fill_rect(img, 10, 23, 21, 25, yellow[1])
    hline(img, 10, 21, 25, yellow[0])

    # 5. Foremost polished iron bowling ball projecting forward at center (x=10..21, y=14..26)
    draw_polished_iron_ball(
        img, cx=15.5, cy=19.8, r=5.8,
        finger_holes=[(17, 17), (18, 19), (16, 20)],
    )

    # 6. Two blunt wooden stops flanking the projecting foremost ball (x=6..10 and x=21..25)
    draw_wooden_stop(img, x0=6, x1=10, y_top=17, y_split=20, y_bot=25, is_left=True)
    draw_wooden_stop(img, x0=21, x1=25, y_top=17, y_split=20, y_bot=25, is_left=False)

    return img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    _ = pathlib.Path(out_dir)

    sprites = [
        ("fa-dwarf-shield-bellows-cradle", 48, 32, build_shield_bellows_cradle),
        ("fa-dwarf-copper-tuba", 32, 48, build_copper_tuba),
        ("fa-dwarf-iron-bowling-ball-cradle", 32, 32, build_iron_bowling_ball_cradle),
    ]

    for sprite_id, w, h, builder in sprites:
        img = builder()
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()