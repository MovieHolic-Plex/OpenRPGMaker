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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_giant_clothes_peg():
    """48x16 px: Giant iron clothes peg lying on its side, two blunt wedge jaws,
    bright copper hinge, and deep V between the handles."""
    w, h = 48, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    st = PAL["steel"]
    cu = PAL["orange"]
    sh = PAL["asphalt"]

    # Back arm (upper Y) bounds for x in 2..45
    back_bounds = {}
    for x in range(2, 46):
        if x <= 5:
            yt = 3
        elif x <= 10:
            yt = 2
        elif x <= 19:
            yt = 1
        elif x <= 28:
            yt = 2
        elif x <= 36:
            yt = 1
        else:
            yt = 0

        if x == 2:
            yb = 6
        elif x <= 9:
            yb = 7
        elif x == 10:
            yb = 6
        elif x <= 13:
            yb = 5  # circular jaw pipe-grip hollow
        elif x == 14:
            yb = 6
        elif x <= 27:
            yb = 7
        elif x <= 32:
            yb = 6
        elif x <= 44:
            yb = 5
        else:
            yb = 4
        back_bounds[x] = (yt, yb)

    # Front arm (lower Y) bounds for x in 2..45
    front_bounds = {}
    for x in range(2, 46):
        if x == 2:
            ft = 8
        elif x <= 10:
            ft = 7
        elif x <= 13:
            ft = 8  # circular jaw pipe-grip hollow
        elif x <= 27:
            ft = 7
        elif x <= 32:
            ft = 8
        elif x <= 38:
            ft = 9
        else:
            ft = 10

        if x <= 5:
            fb = 12
        elif x <= 10:
            fb = 13
        elif x <= 19:
            fb = 14
        elif x <= 31:
            fb = 13
        elif x <= 44:
            fb = 14
        else:
            fb = 13
        front_bounds[x] = (ft, fb)

    # 1. Contact shadow beneath front arm and inside grip hollow
    for x in range(3, 46):
        _, fb = front_bounds[x]
        sy = fb + 1
        if sy < h:
            col = sh[1] if x in (3, 4, 44, 45) else sh[0]
            put(img, x, sy, col)
    put(img, 46, 14, sh[1])
    for x in range(11, 14):
        put(img, x, 6, sh[0])

    # 2. Draw Back Iron Arm (3/4 view: lit top plane + shaded inner-front vertical wall)
    for x in range(2, 46):
        yt, yb = back_bounds[x]
        if x in (2, 45):
            for y in range(yt, yb + 1):
                put(img, x, y, st[0])
            continue
        put(img, x, yt, st[0])
        put(img, x, yb, st[0])
        inner_h = yb - yt - 1
        top_rows = max(1, (inner_h + 1) // 2)
        for idx, y in enumerate(range(yt + 1, yb)):
            if idx < top_rows:
                # Top plane of back arm
                if idx == 0:
                    c = st[6] if x in (6, 7, 8, 14, 15, 34, 35, 36) else (st[5] if x < 41 else st[4])
                else:
                    c = st[4] if x < 39 else st[3]
            else:
                # Front vertical face of back arm (visible inside jaw notch and V-handle gap)
                c = st[2] if idx == top_rows else st[1]
            put(img, x, y, c)

    # Blunt left nose detail on back wedge jaw
    put(img, 3, 4, st[5])
    put(img, 3, 5, st[2])

    # 3. Draw Front Iron Arm (3/4 view: top plane + front vertical face)
    for x in range(2, 46):
        ft, fb = front_bounds[x]
        if x in (2, 45):
            for y in range(ft, fb + 1):
                put(img, x, y, st[0])
            continue
        put(img, x, ft, st[0])
        put(img, x, fb, st[0])
        inner_h = fb - ft - 1
        top_rows = max(1, inner_h // 2)
        for idx, y in enumerate(range(ft + 1, fb)):
            if idx < top_rows:
                # Top plane of front arm
                if idx == top_rows - 1:
                    # Bright front-top bevel catching top-left light
                    c = st[6] if x in (5, 6, 15, 16) else (st[5] if x < 38 else st[4])
                else:
                    c = st[3] if x <= 10 else st[4]
            else:
                # Front vertical face showing forged iron thickness
                rel = idx - top_rows
                if rel == 0:
                    c = st[3] if (x < 16 and x % 4 != 0) else st[2]
                else:
                    c = st[1]
            put(img, x, y, c)

    # Blunt left nose detail on front wedge jaw & forged hammer/rivet marks
    put(img, 3, 9, st[5])
    put(img, 3, 10, st[2])
    put(img, 3, 11, st[1])
    # Forged rivets near jaws and handles
    for rx, ry in ((16, 3), (16, 9), (31, 3), (31, 10)):
        put(img, rx, ry, st[5])
        put(img, rx + 1, ry, st[1])

    # 4. Draw Bright Copper Hinge (central coiled spring barrel + clamping tangs)
    # Copper tang straps gripping back & front arms
    for tx in (18, 19):
        put(img, tx, 3, cu[0])
        put(img, tx, 4, cu[4])
        put(img, tx, 5, cu[0])
        put(img, tx, 9, cu[0])
        put(img, tx, 10, cu[3])
        put(img, tx, 11, cu[0])
    for tx in (26, 27):
        put(img, tx, 3, cu[0])
        put(img, tx, 4, cu[3])
        put(img, tx, 5, cu[0])
        put(img, tx, 9, cu[0])
        put(img, tx, 10, cu[2])
        put(img, tx, 11, cu[0])

    # Central copper coil housing (x=20..25, y=2..13)
    hinge_mask = set()
    for x in range(20, 26):
        y0 = 3 if x in (20, 25) else 2
        y1 = 12 if x in (20, 25) else 13
        for y in range(y0, y1 + 1):
            hinge_mask.add((x, y))

    for (x, y) in hinge_mask:
        is_border = any((nx, ny) not in hinge_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_border:
            put(img, x, y, cu[0])
        else:
            # 3 vertical spring coil winds across x=21..24
            is_groove = (x == 22)
            if y <= 6:
                # Top curved plane of bright copper coils
                if is_groove:
                    c = cu[3] if y <= 4 else cu[2]
                elif x == 21:
                    c = cu[5] if y <= 5 else cu[4]
                elif x == 23:
                    c = cu[5] if y in (3, 6) else cu[4]
                else:
                    c = cu[4] if y <= 4 else cu[3]
            else:
                # Front vertical face of copper coils
                if is_groove:
                    c = cu[2] if y <= 8 else cu[1]
                elif x in (21, 23):
                    c = cu[4] if y == 7 else (cu[3] if y <= 9 else cu[2])
                else:
                    c = cu[2] if y <= 9 else cu[1]
            put(img, x, y, c)

    # Restore tang connection pixels so tangs merge cleanly into copper barrel outline
    put(img, 20, 4, cu[4])
    put(img, 20, 10, cu[3])
    put(img, 25, 4, cu[2])
    put(img, 25, 10, cu[1])
    for x in range(21, 26):
        put(img, x, 14, sh[0])

    return img


def draw_copper_hip_flask():
    """32x32 px: Broad flattened copper flask standing on its curved bottom edge,
    short off-center brass cap, and a hammered dent across the front."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cu = PAL["orange"]
    br = PAL["yellow"]
    sh = PAL["asphalt"]

    # Flask body X range: 4..27 (24px broad flattened body)
    def y_top_back(x):
        dx = abs(x - 15.5)
        if dx <= 4.5:
            return 6
        if dx <= 7.5:
            return 7
        if dx <= 9.5:
            return 8
        if dx <= 10.5:
            return 9
        return 11

    def y_top_front(x):
        dx = abs(x - 15.5)
        if dx <= 4.5:
            return 14
        if dx <= 7.5:
            return 14
        if dx <= 9.5:
            return 13
        if dx <= 10.5:
            return 13
        return 12

    def y_bottom(x):
        dx = abs(x - 15.5)
        if dx <= 4.5:
            return 28
        if dx <= 7.5:
            return 27
        if dx <= 9.5:
            return 26
        if dx <= 10.5:
            return 25
        return 23

    # 1. Opaque soft contact shadow under curved bottom edge
    for x in range(7, 26):
        yb = y_bottom(x)
        if 10 <= x <= 22:
            put(img, x, 29, sh[0])
            if 12 <= x <= 21:
                put(img, x, 30, sh[1])
        elif 8 <= x <= 24:
            put(img, x, 28, sh[0] if x > 15 else sh[1])
            put(img, x, 29, sh[1])
        else:
            put(img, x, 27, sh[1])

    # 2. Build copper flask body mask
    body_mask = set()
    for x in range(4, 28):
        for y in range(y_top_back(x), y_bottom(x) + 1):
            body_mask.add((x, y))

    for (x, y) in body_mask:
        is_border = any((nx, ny) not in body_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_border:
            put(img, x, y, cu[0])
            continue

        ytf = y_top_front(x)
        yb = y_bottom(x)
        if y <= ytf:
            # 3/4 Top shoulder plane (approx 35% of flask height)
            if y == ytf:
                # Crisp front-shoulder rim highlight
                if x <= 16:
                    c = cu[5]
                elif x <= 22:
                    c = cu[4]
                else:
                    c = cu[3]
            else:
                if 7 <= x <= 13 and 8 <= y <= 11:
                    c = cu[5]
                elif x <= 16:
                    c = cu[4]
                elif x <= 23:
                    c = cu[3]
                else:
                    c = cu[2]
        else:
            # Broad flattened front face shaded with top-left light
            if x <= 6:
                c = cu[3]
            elif x <= 10:
                c = cu[4] if y <= 23 else cu[3]
            elif x <= 18:
                c = cu[3]
            elif x <= 22:
                c = cu[2]
            else:
                c = cu[1]

            # Subtle hammered copper facet texture
            if ((x // 2) + (y // 2)) % 5 == 0 and 8 <= x <= 21 and y < yb - 2:
                if c == cu[3]:
                    c = cu[4] if x < 14 else cu[2]

            # Vertical left-flank metallic sheen
            if x in (7, 8) and 16 <= y <= 19:
                c = cu[5]

            # Bottom curvature shading toward curved base edge
            if y >= yb - 1:
                c = cu[1] if x >= 15 else cu[2]
            elif y == yb - 2 and x >= 18:
                c = cu[1]

        put(img, x, y, c)

    # 3. Hammered dent across the front face (x=8..23, gently curved diagonal crease)
    for x in range(8, 24):
        if x <= 10:
            dy = 21
        elif x <= 16:
            dy = 21
        elif x <= 20:
            dy = 20
        else:
            dy = 19

        # Upper inward-rolling wall of dent (turned away from top-left light)
        if 9 <= x <= 22:
            put(img, x, dy - 1, cu[2] if x in (9, 22) else cu[1])
        # Deepest hammered crease core
        put(img, x, dy, cu[0] if 11 <= x <= 19 else cu[1])
        # Lower inner lip tilted up toward top-left light (bright catchlight)
        if 9 <= x <= 22:
            put(img, x, dy + 1, cu[5] if 11 <= x <= 17 else cu[4])
        # Lower rebound ridge & subtle underside shadow
        if 10 <= x <= 21:
            put(img, x, dy + 2, cu[4] if x <= 16 else cu[3])
        if 12 <= x <= 19:
            put(img, x, dy + 3, cu[2])

    # 4. Cast shadow from off-center brass cap onto copper shoulder
    for sx, sy in ((23, 8), (24, 8), (23, 9), (24, 9), (25, 9), (22, 10), (23, 10), (24, 10)):
        if (sx, sy) in body_mask:
            put(img, sx, sy, cu[1])
    for sx in range(18, 23):
        put(img, sx, 10, cu[2])

    # 5. Short off-center brass cap (shifted right: x=17..23, y=2..9)
    cap_mask = set()
    for x in range(17, 24):
        y0 = 3 if x in (17, 23) else 2
        y1 = 8 if x in (17, 23) else 9
        for y in range(y0, y1 + 1):
            cap_mask.add((x, y))

    for (x, y) in cap_mask:
        is_border = any((nx, ny) not in cap_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_border:
            put(img, x, y, br[0])
        elif y <= 5:
            # Cap top 3/4 oval plane
            if y == 3:
                c = br[5] if x <= 20 else br[4]
            elif y == 4:
                c = br[5] if x <= 19 else (br[4] if x <= 21 else br[3])
            else:
                c = br[5] if x <= 20 else br[4]
            put(img, x, y, c)
        else:
            # Short knurled brass cap front face
            if y == 8:
                c = br[2] if x <= 20 else br[1]
            else:
                knurl = {18: br[4], 19: br[2], 20: br[3], 21: br[1], 22: br[2]}
                c = knurl[x]
            put(img, x, y, c)

    return img


def draw_horseshoe_table():
    """48x32 px: Thick horseshoe forms the entire iron tabletop, its open ends
    pointing forward above two square oak feet."""
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    st = PAL["steel"]
    wd = PAL["wood"]
    sh = PAL["asphalt"]

    # 1. Contact shadows beneath both square oak feet
    # Left foot shadow
    for x in range(6, 16):
        put(img, x, 30, sh[0] if x <= 14 else sh[1])
    for x in range(7, 15):
        put(img, x, 31, sh[1])
    put(img, 15, 29, sh[0])
    put(img, 16, 29, sh[1])
    put(img, 16, 28, sh[1])

    # Right foot shadow
    for x in range(33, 43):
        put(img, x, 30, sh[0] if x <= 41 else sh[1])
    for x in range(34, 42):
        put(img, x, 31, sh[1])
    put(img, 42, 29, sh[0])
    put(img, 43, 29, sh[1])
    put(img, 42, 28, sh[1])

    # 2. Two Square Oak Feet beneath the forward-pointing open ends
    # Left Square Oak Foot (x=6..15, y=18..29): horizontal front face x=6..13 + 2px inner 3/4 side face x=14..15
    left_foot = set()
    for x in range(6, 16):
        yb = 29 if x <= 13 else (28 if x == 14 else 27)
        for y in range(18, yb + 1):
            left_foot.add((x, y))

    for (x, y) in left_foot:
        is_border = any((nx, ny) not in left_foot for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_border and y > 18:
            put(img, x, y, wd[0])
        elif y == 19:
            # Cast shadow directly under iron tabletop end
            put(img, x, y, wd[1])
        else:
            if x == 14:
                # Shaded inner right-facing 3/4 side plane of square block
                c = wd[1] if y % 3 == 0 else wd[2]
            elif x == 13:
                # Corner arris
                c = wd[2]
            elif x == 7:
                # Lit left vertical bevel of square oak foot
                c = wd[6] if y in (20, 21) else wd[5]
            elif x in (8, 9):
                c = wd[3] if (x == 9 and y in (22, 23, 24, 27)) else wd[4]
            else:
                c = wd[2] if (x == 11 and y in (21, 22, 25, 26)) else wd[3]
            # Subtle horizontal oak base chamfer highlight at y=27
            if y == 27 and 7 <= x <= 12:
                c = wd[4] if x <= 10 else wd[3]
            put(img, x, y, c)

    # Right Square Oak Foot (x=32..41, y=18..29): 2px inner lit left-facing 3/4 side face x=32..33 + front face x=34..41
    right_foot = set()
    for x in range(32, 42):
        yb = 27 if x == 32 else (28 if x == 33 else 29)
        for y in range(18, yb + 1):
            right_foot.add((x, y))

    for (x, y) in right_foot:
        is_border = any((nx, ny) not in right_foot for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_border and y > 18:
            put(img, x, y, wd[0])
        elif y == 19:
            put(img, x, y, wd[1] if x >= 35 else wd[2])
        else:
            if x == 33:
                # Lit inner left-facing 3/4 side plane catching top-left light
                c = wd[5] if y <= 24 else wd[4]
            elif x == 34:
                # Bright front-left corner arris of square oak block
                c = wd[6] if y in (20, 21, 22) else wd[5]
            elif x in (35, 36):
                c = wd[3] if (x == 36 and y in (23, 24, 27)) else wd[4]
            elif x in (37, 38):
                c = wd[2] if (x == 38 and y in (21, 22, 25)) else wd[3]
            else:
                c = wd[2]
            if y == 27 and 34 <= x <= 39:
                c = wd[4] if x <= 37 else wd[3]
            put(img, x, y, c)

    # 3. Thick Forged Iron Horseshoe Tabletop (3/4 top plane y=2..13 + 5px vertical slab thickness y+1..y+5)
    top_spans = {
        2: [(15, 32)],
        3: [(11, 36)],
        4: [(8, 39)],
        5: [(6, 41)],
        6: [(4, 43)],
        7: [(3, 17), (30, 44)],
        8: [(3, 15), (32, 44)],
        9: [(3, 13), (34, 44)],
        10: [(3, 13), (34, 44)],
        11: [(4, 14), (33, 43)],
        12: [(5, 15), (32, 42)],
        13: [(6, 15), (32, 41)],
    }

    top_mask = set()
    for y, spans in top_spans.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                top_mask.add((x, y))

    slab_thickness = 5
    iron_mask = set(top_mask)
    for (x, y) in top_mask:
        for dy in range(1, slab_thickness + 1):
            iron_mask.add((x, y + dy))

    wall_mask = iron_mask - top_mask

    # Render extruded vertical front/inner/cheek walls first, then top plane
    for (x, y) in wall_mask:
        is_border = any((nx, ny) not in iron_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_border:
            put(img, x, y, st[0])
            continue

        if 6 <= x <= 15 and y >= 14:
            # Left open heel blunt front face
            if x <= 8:
                c = st[3]
            elif x <= 13:
                c = st[2]
            else:
                c = st[1]
            if y == 14 and 7 <= x <= 12:
                c = st[3]
        elif 32 <= x <= 41 and y >= 14:
            # Right open heel blunt front face
            if x <= 34:
                c = st[3]
            elif x <= 38:
                c = st[2]
            else:
                c = st[1]
        elif x < 6:
            # Outer lower-left curved cheek catching top-left light
            c = st[4] if x == 4 else st[3]
        elif x > 41:
            # Outer lower-right curved cheek in shadow
            c = st[1]
        else:
            # Inner horseshoe cutout arch vertical wall
            if x <= 21:
                # Left inner curve faces right (away from top-left light)
                c = st[1]
            elif x <= 27:
                # Back-center inner curve faces forward
                c = st[2]
            else:
                # Right inner curve faces front-left (catches light)
                c = st[3] if y <= 10 else st[2]
        put(img, x, y, c)

    # Render top plane of the thick iron horseshoe
    for (x, y) in top_mask:
        is_outer_border = any((nx, ny) not in iron_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_outer_border:
            put(img, x, y, st[0])
            continue

        is_front_bevel = (x, y + 1) in wall_mask
        if is_front_bevel:
            # Crisp 3/4 top-to-front metallic edge highlight
            if x <= 16 or (18 <= x <= 25 and y == 6):
                c = st[5]
            elif x >= 39:
                c = st[3]
            else:
                c = st[4]
        else:
            # Broad top surface lit from top-left
            dist_tl = (x - 6) + (y - 3) * 2
            if dist_tl <= 12:
                c = st[5]
            elif dist_tl <= 30:
                c = st[4]
            else:
                c = st[3]

            # Specular top-left forged steel glints on arch
            if (12 <= x <= 19 and y == 3) or (7 <= x <= 10 and y == 5) or (4 <= x <= 5 and y in (7, 8)):
                c = st[6]

        put(img, x, y, c)

    # 4. Forged fuller groove & 6 square nail holes along both branches of the horseshoe top plane
    left_fuller = [(11, 4), (9, 5), (8, 6), (8, 7), (7, 8), (7, 9), (7, 10), (8, 11), (9, 12)]
    right_fuller = [(36, 4), (38, 5), (39, 6), (39, 7), (40, 8), (40, 9), (40, 10), (39, 11), (38, 12)]

    for gx, gy in left_fuller:
        put(img, gx, gy, st[2])
        if (gx + 1, gy) in top_mask:
            put(img, gx + 1, gy, st[5])

    for gx, gy in right_fuller:
        put(img, gx, gy, st[2])
        if (gx - 1, gy) in top_mask:
            put(img, gx - 1, gy, st[2])
        if (gx + 1, gy) in top_mask and gx + 1 < 43:
            put(img, gx + 1, gy, st[4])

    # Square nail holes punched inside fuller grooves (3 per side)
    left_nails = [(8, 6), (7, 9), (8, 11)]
    right_nails = [(39, 6), (40, 9), (39, 11)]
    for nx, ny in left_nails + right_nails:
        put(img, nx, ny, st[0])

    # Subtle forged hammer marks / heel rivets on front vertical faces
    put(img, 9, 15, st[4])
    put(img, 10, 15, st[1])
    put(img, 35, 15, st[4])
    put(img, 36, 15, st[1])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-forge-giant-clothes-peg", (48, 16), draw_giant_clothes_peg()),
        ("fa-forge-copper-hip-flask", (32, 32), draw_copper_hip_flask()),
        ("fa-forge-horseshoe-table", (48, 32), draw_horseshoe_table()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = pathlib.Path(out_dir) / f"{sprite_id}.png"
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()