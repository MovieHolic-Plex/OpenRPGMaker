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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}
CLEAR = (0, 0, 0, 0)


def new_layer(w, h):
    return Image.new("RGBA", (w, h), CLEAR)


def pset(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def pget(img, x, y):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        return img.getpixel((x, y))
    return CLEAR


def hspan(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        pset(img, x, y, color)


def vspan(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        pset(img, x, y, color)


def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        hspan(img, x0, x1, y, color)


def add_outline_4(layer, outline_color, skip_pred=None):
    w, h = layer.size
    src = layer.load()
    to_set = []
    for y in range(h):
        for x in range(w):
            if src[x, y][3] != 0:
                continue
            if skip_pred is not None and skip_pred(x, y):
                continue
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h and src[nx, ny][3] == 255:
                    to_set.append((x, y))
                    break
    for x, y in to_set:
        src[x, y] = outline_color


def composite_over(dst, src):
    w, h = dst.size
    dp = dst.load()
    sp = src.load()
    for y in range(h):
        for x in range(w):
            c = sp[x, y]
            if c[3] == 255:
                dp[x, y] = c


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: RGB {(r, g, b)} not in palette at ({x}, {y})")


# ---------------------------------------------------------------------------
# Sprite 1: fa-frosted-sled-dog-statue (48x32)
# ---------------------------------------------------------------------------
def draw_frosted_sled_dog_statue():
    w, h = 48, 32
    canvas = new_layer(w, h)

    kw = PAL["kawara"]
    gl = PAL["glass"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    tl = PAL["tile"]
    pv = PAL["pavement"]

    # 1. Soft opaque ground contact shadow around plinth base
    shadow = new_layer(w, h)
    for y in range(23, 29):
        pset(shadow, 3, y, pv[0])
        pset(shadow, 44, y, pv[0])
        if y >= 25:
            pset(shadow, 2, y, pv[1])
            pset(shadow, 45, y, pv[1])
    hspan(shadow, 3, 44, 29, pv[0])
    pset(shadow, 2, 29, pv[1])
    pset(shadow, 45, 29, pv[1])
    hspan(shadow, 5, 42, 30, pv[0])
    hspan(shadow, 3, 4, 30, pv[1])
    hspan(shadow, 43, 44, 30, pv[1])
    hspan(shadow, 9, 38, 31, pv[1])
    composite_over(canvas, shadow)

    # 2. Rectangular stone plinth in 3/4 top-down view (top plane y=19..23, front face y=24..28)
    plinth = new_layer(w, h)
    # Top plane interior (y=19..22) + front bevel edge (y=23)
    for y in range(19, 23):
        x0, x1 = (6, 41) if y == 19 else (5, 42)
        for x in range(x0, x1 + 1):
            if y == 19 and x < 24:
                col = kw[7]
            elif x < 18 and y <= 20:
                col = kw[6]
            elif x < 31:
                col = kw[6] if y <= 21 else kw[5]
            elif x < 38:
                col = kw[5]
            else:
                col = kw[4]
            pset(plinth, x, y, col)

    # Frost drifts on plinth top corners
    for fx, fy in ((6, 19), (7, 19), (8, 19), (5, 20), (6, 20), (39, 22), (40, 22), (41, 21)):
        pset(plinth, fx, fy, cw[4])
    for fx, fy in ((9, 19), (7, 20), (38, 22), (41, 22)):
        pset(plinth, fx, fy, cw[3])

    # Blue ice bounce-light and paw contact shadows on plinth top plane
    hspan(plinth, 7, 17, 21, tl[2])
    hspan(plinth, 8, 17, 22, tl[1])
    hspan(plinth, 18, 28, 20, tl[4])
    hspan(plinth, 18, 27, 21, tl[3])
    hspan(plinth, 27, 36, 20, tl[2])
    hspan(plinth, 29, 36, 21, tl[2])
    hspan(plinth, 30, 35, 22, tl[1])

    # Front top chiseled edge (y=23)
    for x in range(5, 43):
        if x in (6, 7, 8, 9, 18, 19):
            pset(plinth, x, 23, cw[4])
        elif x < 28:
            pset(plinth, x, 23, kw[7])
        elif x < 37:
            pset(plinth, x, 23, kw[6])
        else:
            pset(plinth, x, 23, kw[5])

    # Front vertical stone face (y=24..28)
    for y in range(24, 29):
        for x in range(5, 43):
            if y == 28:
                col = kw[1]
            elif y == 24:
                col = kw[4] if x < 29 else kw[3]
            else:
                if x < 11:
                    col = kw[4] if y == 25 else kw[3]
                elif x == 11 or x == 36:
                    col = kw[1]
                elif x > 36:
                    col = kw[2] if y >= 26 else kw[3]
                else:
                    # Recessed carved front panel (x=12..35, y=25..27)
                    if y == 25 or x == 12:
                        col = kw[1]
                    elif y == 27:
                        col = kw[4] if x < 27 else kw[3]
                    else:
                        col = kw[3] if x < 26 else kw[2]
            pset(plinth, x, y, col)

    # Subtle frost & carved ice emblem glint on front panel
    pset(plinth, 22, 26, kw[5])
    pset(plinth, 23, 26, cw[3])
    pset(plinth, 24, 26, kw[4])
    pset(plinth, 6, 24, cw[3])
    pset(plinth, 7, 24, cw[3])

    add_outline_4(plinth, kw[0])
    composite_over(canvas, plinth)

    # 3. Far legs & far ear of the blue ice sled dog (staggered back on plinth in 3/4 view)
    far_ice = new_layer(w, h)
    # Far forepaw & forearm flat on plinth
    hspan(far_ice, 6, 8, 19, gl[5])
    hspan(far_ice, 9, 13, 19, gl[3])
    hspan(far_ice, 11, 15, 18, gl[3])
    pset(far_ice, 6, 19, cw[4])
    # Far hind leg & paw on plinth
    for y in range(13, 19):
        hspan(far_ice, 28, 30, y, gl[2])
    hspan(far_ice, 26, 27, 19, gl[4])
    hspan(far_ice, 28, 29, 19, gl[2])
    # Far upright husky ear
    pset(far_ice, 11, 5, gl[5])
    for y in range(6, 9):
        pset(far_ice, 11, y, gl[5])
        pset(far_ice, 12, y, gl[2])

    add_outline_4(far_ice, gl[0])
    composite_over(canvas, far_ice)

    # 4. Main stretching sled-dog body, head, high rump, and curled tail cut clear of back
    body_ice = new_layer(w, h)

    # Near upright ear
    pset(body_ice, 14, 5, cw[5])
    pset(body_ice, 14, 6, gl[6])
    pset(body_ice, 15, 6, gl[2])
    pset(body_ice, 14, 7, gl[5])
    pset(body_ice, 15, 7, gl[2])
    pset(body_ice, 13, 8, gl[5])
    pset(body_ice, 14, 8, gl[4])
    pset(body_ice, 15, 8, gl[2])

    # Head & pointed sled-dog muzzle (clear above forepaws: bottom outline at y=13, paws at y=18..22)
    hspan(body_ice, 10, 13, 8, gl[6])
    hspan(body_ice, 14, 15, 8, gl[5])

    hspan(body_ice, 9, 11, 9, cw[5])
    hspan(body_ice, 12, 14, 9, gl[5])
    hspan(body_ice, 15, 16, 9, gl[4])

    hspan(body_ice, 7, 9, 10, cw[5])
    pset(body_ice, 10, 10, gl[1])  # carved eye facet
    hspan(body_ice, 11, 14, 10, gl[5])
    hspan(body_ice, 15, 16, 10, gl[4])

    pset(body_ice, 6, 11, gl[1])   # nose tip
    hspan(body_ice, 7, 9, 11, gl[4])
    hspan(body_ice, 10, 11, 11, gl[3])
    hspan(body_ice, 12, 15, 11, gl[5])
    hspan(body_ice, 16, 17, 11, gl[4])

    hspan(body_ice, 7, 10, 12, gl[2])  # lower jaw
    hspan(body_ice, 11, 12, 12, gl[3])
    hspan(body_ice, 13, 15, 12, gl[4])
    hspan(body_ice, 16, 17, 12, gl[5])

    # Stretching neck, dipped chest/shoulders, steeply rising spine, and high rump
    torso_cols = {
        13: (13, 16),
        14: (13, 17),
        15: (12, 18),
        16: (12, 18),
        17: (12, 18),
        18: (12, 18),
        19: (12, 17),
        20: (11, 17),
        21: (11, 16),
        22: (10, 16),
        23: (10, 15),
        24: (9, 15),
        25: (9, 14),
        26: (8, 14),
        27: (8, 14),
        28: (8, 13),
        29: (8, 13),
        30: (8, 13),
        31: (8, 13),
        32: (8, 14),
        33: (8, 14),
        34: (8, 14),
        35: (8, 13),
        36: (8, 12),
    }
    for x, (yt, yb) in torso_cols.items():
        for y in range(yt, yb + 1):
            dy_top = y - yt
            dy_bot = yb - y
            if dy_top == 0:
                # 3/4 top plane frosted spine/rump highlight
                col = cw[5] if (x in (18, 19, 24, 25, 29, 30, 31, 32)) else gl[6]
            elif dy_top == 1:
                col = gl[6] if x < 33 else gl[5]
            elif dy_top == 2 and (yb - yt) >= 5:
                col = gl[5]
            elif dy_bot == 0:
                col = gl[1] if x >= 19 else gl[2]
            elif dy_bot == 1:
                col = gl[2] if x >= 22 else gl[3]
            else:
                # Diagonal crystalline ice facets along flank
                col = gl[4] if ((x + y) % 5 != 0) else gl[5]
            pset(body_ice, x, y, col)

    # Extra husky neck-ruff & chest ice facets
    pset(body_ice, 13, 13, gl[4])
    pset(body_ice, 14, 14, gl[5])
    pset(body_ice, 15, 15, gl[4])
    pset(body_ice, 21, 13, gl[5])
    pset(body_ice, 22, 12, gl[5])
    pset(body_ice, 26, 10, gl[5])
    pset(body_ice, 27, 10, gl[5])

    # Curled sled-dog tail arching from rear tailhead (x=37..40) over rump (x=28..38, y=2..3)
    # Rump top outline sits at y=7; tail bottom outline sits at y=4, leaving y=5..6 cut clear!
    vspan(body_ice, 37, 8, 10, gl[3])
    vspan(body_ice, 38, 4, 9, gl[4])
    vspan(body_ice, 39, 3, 8, gl[3])
    vspan(body_ice, 40, 4, 7, gl[2])
    # Top arch of curled tail
    hspan(body_ice, 29, 38, 2, gl[6])
    hspan(body_ice, 30, 34, 2, cw[5])
    hspan(body_ice, 28, 37, 3, gl[4])
    pset(body_ice, 28, 3, gl[5])
    pset(body_ice, 29, 3, gl[5])
    pset(body_ice, 38, 4, gl[5])
    pset(body_ice, 38, 5, gl[4])

    add_outline_4(body_ice, gl[0])
    composite_over(canvas, body_ice)

    # 5. Near foreleg (forepaw & forearm flat on plinth) and near hind leg
    near_ice = new_layer(w, h)
    # Near flat forepaw & forearm (x=7..16, y=20..21) + upper arm joining low shoulder (x=14..16, y=16..19)
    hspan(near_ice, 7, 10, 20, cw[5])
    hspan(near_ice, 11, 15, 20, gl[6])
    pset(near_ice, 16, 20, gl[4])
    hspan(near_ice, 7, 10, 21, gl[4])
    hspan(near_ice, 11, 16, 21, gl[2])
    for y in range(16, 20):
        pset(near_ice, 14, y, gl[5])
        pset(near_ice, 15, y, gl[4])
        pset(near_ice, 16, y, gl[3])

    # Near muscular hind leg & paw flat on plinth
    for y in range(11, 16):
        x0 = 31 if y >= 12 else 32
        for x in range(x0, 36):
            if x == x0:
                col = gl[5]
            elif x <= 33:
                col = gl[4]
            elif x == 34:
                col = gl[3]
            else:
                col = gl[2]
            pset(near_ice, x, y, col)
    for y in range(16, 20):
        pset(near_ice, 33, y, gl[4])
        pset(near_ice, 34, y, gl[3])
        pset(near_ice, 35, y, gl[1])
    hspan(near_ice, 30, 32, 20, gl[6])
    hspan(near_ice, 33, 34, 20, gl[4])
    pset(near_ice, 30, 20, cw[5])
    hspan(near_ice, 30, 32, 21, gl[3])
    hspan(near_ice, 33, 34, 21, gl[2])

    def skip_joint_outline(x, y):
        # Keep shoulder and hip seamlessly attached to ice torso
        if 13 <= x <= 17 and 14 <= y <= 16:
            return True
        if 30 <= x <= 36 and 9 <= y <= 11:
            return True
        return False

    add_outline_4(near_ice, gl[0], skip_pred=skip_joint_outline)
    # Soft internal ice facet creases where near limbs overlap torso
    vspan(near_ice, 17, 17, 19, gl[1])
    vspan(near_ice, 30, 12, 14, gl[1])
    composite_over(canvas, near_ice)

    # Verify transparent gap under curled tail remains completely clear
    for gx in range(28, 37):
        for gy in (5, 6):
            if gx == 36 and gy == 6:
                continue
            if pget(canvas, gx, gy) != CLEAR and gx <= 35:
                pset(canvas, gx, gy, CLEAR)

    return canvas


# ---------------------------------------------------------------------------
# Sprite 2: fa-winter-pear-espalier (48x48)
# ---------------------------------------------------------------------------
def draw_winter_pear_espalier():
    w, h = 48, 48
    canvas = new_layer(w, h)

    wd = PAL["wood"]
    ch = PAL["cha"]
    sl = PAL["soil"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    pv = PAL["pavement"]

    # 1. Opaque ground contact shadow under 3/4 snowy root mound
    shadow = new_layer(w, h)
    hspan(shadow, 11, 36, 45, pv[0])
    hspan(shadow, 9, 10, 44, pv[1])
    hspan(shadow, 37, 38, 44, pv[1])
    pset(shadow, 10, 45, pv[1])
    pset(shadow, 37, 45, pv[1])
    hspan(shadow, 14, 33, 46, pv[1])
    composite_over(canvas, shadow)

    # 2. 3/4 top-down winter soil & snow-drifted root mound (y=38..44)
    mound = new_layer(w, h)
    for y in range(39, 44):
        rx = 13 if y in (41, 42) else (12 if y == 40 else 10)
        x0, x1 = 24 - rx, 23 + rx
        for x in range(x0, x1 + 1):
            # Center soil around trunk root flare, snow drifts on left & right halves
            if 20 <= x <= 27 and y >= 40:
                col = sl[2] if (x + y) % 2 == 0 else sl[1]
            else:
                if y == 39:
                    col = wh[6] if x < 26 else wh[5]
                elif y <= 41:
                    col = wh[6] if x < 20 else (wh[5] if x < 30 else cw[4])
                elif y == 42:
                    col = cw[4] if x < 22 else cw[3]
                else:
                    col = cw[2] if x < 24 else cw[1]
            pset(mound, x, y, col)

    for y in range(38, 45):
        for x in range(9, 39):
            if pget(mound, x, y)[3] != 0:
                continue
            has_n = False
            soil_n = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                c = pget(mound, x + dx, y + dy)
                if c[3] == 255:
                    has_n = True
                    if c in sl:
                        soil_n = True
            if has_n:
                pset(mound, x, y, sl[0] if (soil_n and y >= 43) else cw[0])
    composite_over(canvas, mound)

    # 3. Bare pear tree wood: short forked trunk, twin vertical leaders, and 3 pairs of horizontal arms
    wood_layer = new_layer(w, h)

    # Root flares gripping the mound
    for rx, ry, c in (
        (17, 42, wd[3]), (18, 41, wd[4]), (19, 41, wd[4]), (20, 40, wd[4]),
        (18, 42, wd[2]), (19, 42, wd[3]), (20, 41, wd[3]),
        (23, 41, wd[3]), (24, 41, wd[2]), (23, 42, wd[2]), (24, 42, wd[1]),
        (27, 40, wd[2]), (28, 41, wd[2]), (29, 41, wd[1]), (30, 42, wd[1]),
        (27, 41, wd[1]), (28, 42, wd[1]), (29, 42, wd[1]),
    ):
        pset(wood_layer, rx, ry, c)

    # Short stout trunk (y=34..40, x=21..26)
    for y in range(34, 41):
        for x in range(21, 27):
            if x == 21:
                col = wd[5] if y % 3 != 0 else wd[4]
            elif x == 22:
                col = wd[4] if (x + y) % 2 == 0 else ch[4]
            elif x == 23:
                col = wd[2] if y in (36, 37, 39) else wd[3]
            elif x == 24:
                col = wd[3]
            elif x == 25:
                col = wd[2]
            else:
                col = wd[1]
            pset(wood_layer, x, y, col)

    # Fork split (y=30..33) opening into left leader (x=18..20) and right leader (x=27..29)
    fork_rows = {
        33: ((20, 23), (24, 27)),
        32: ((19, 21), (26, 28)),
        31: ((18, 21), (26, 29)),
        30: ((18, 20), (27, 29)),
    }
    for y, (lspan, rspan) in fork_rows.items():
        for x in range(lspan[0], lspan[1] + 1):
            col = wd[5] if x == lspan[0] else (wd[3] if x < lspan[1] else wd[2])
            pset(wood_layer, x, y, col)
        for x in range(rspan[0], rspan[1] + 1):
            col = wd[4] if x == rspan[0] else (wd[2] if x < rspan[1] else wd[1])
            pset(wood_layer, x, y, col)

    # Vertical scaffold leaders from fork up through the 3 tiers (y=5..29)
    for y in range(5, 30):
        # Left scaffold stem (x=18..20)
        pset(wood_layer, 18, y, wd[5] if y % 4 != 0 else wd[4])
        pset(wood_layer, 19, y, wd[3] if y % 3 != 0 else ch[3])
        pset(wood_layer, 20, y, wd[2])
        # Right scaffold stem (x=27..29)
        pset(wood_layer, 27, y, wd[4] if y % 4 != 0 else wd[3])
        pset(wood_layer, 28, y, wd[2])
        pset(wood_layer, 29, y, wd[1])

    # Helper to compute organic 3/4 perspective Y curve for each horizontal arm
    def arm_bark_y(x, x_inner, x_tip, y_base):
        t = abs(x - x_inner) / max(1.0, float(abs(x_tip - x_inner)))
        # Subtle 3/4 arch: slightly back along mid-limb, curving 1px forward at tip and shoulder
        if 0.22 <= t <= 0.78:
            return y_base
        return y_base + 1

    # Three pairs of horizontal arms: (left_tip, left_join, right_join, right_tip, y_base, spurs_x)
    tiers = [
        (5, 18, 29, 42, 9, (9, 14, 33, 38)),    # Top pair (Tier 3)
        (3, 18, 29, 44, 19, (7, 13, 34, 40)),   # Middle pair (Tier 2)
        (2, 18, 29, 45, 29, (6, 12, 35, 41)),   # Bottom pair (Tier 1)
    ]

    arm_profiles = []
    for lx_tip, lx_in, rx_in, rx_tip, yb, spurs in tiers:
        # Left arm
        l_pts = []
        for x in range(lx_tip, lx_in + 1):
            yy = arm_bark_y(x, lx_in, lx_tip, yb)
            l_pts.append((x, yy))
            pset(wood_layer, x, yy, wd[4] if (x % 3 != 0) else ch[4])
            pset(wood_layer, x, yy + 1, wd[2] if (x % 4 != 0) else wd[1])
            if x >= lx_in - 2:
                pset(wood_layer, x, yy + 2, wd[2])
        arm_profiles.append((l_pts, True, spurs[:2]))

        # Right arm
        r_pts = []
        for x in range(rx_in, rx_tip + 1):
            yy = arm_bark_y(x, rx_in, rx_tip, yb)
            r_pts.append((x, yy))
            pset(wood_layer, x, yy, wd[3] if x < rx_tip - 3 else wd[2])
            pset(wood_layer, x, yy + 1, wd[1])
            if x <= rx_in + 2:
                pset(wood_layer, x, yy + 2, wd[1])
        arm_profiles.append((r_pts, False, spurs[2:]))

        # Knobby fruiting spurs jutting forward/upward along limbs
        for sx in spurs:
            is_left = sx < 24
            sy = arm_bark_y(sx, lx_in if is_left else rx_in, lx_tip if is_left else rx_tip, yb)
            pset(wood_layer, sx, sy + 2, wd[3] if is_left else wd[2])
            pset(wood_layer, sx + (1 if is_left else -1), sy - 1, wd[4] if is_left else wd[3])

    add_outline_4(wood_layer, wd[0])
    composite_over(canvas, wood_layer)

    # 4. Crisp white ridges of snow on each horizontal limb, leader tip, fork saddle & root flares
    snow_layer = new_layer(w, h)

    for pts, is_left_side, spur_xs in arm_profiles:
        n = len(pts)
        for idx, (x, yy) in enumerate(pts):
            # 2px thick snow ridge sitting directly on top of the limb (yy - 2 and yy - 1)
            if is_left_side:
                top_c = wh[6] if idx < n - 1 else wh[5]
                bot_c = wh[5] if (x % 4 == 1) else cw[4]
            else:
                top_c = wh[5] if idx < n // 2 else cw[5]
                bot_c = cw[4] if idx < n // 2 else cw[2]

            pset(snow_layer, x, yy - 2, top_c)
            pset(snow_layer, x, yy - 1, bot_c)

            # Occasional 1px plump snow overhang onto upper bark edge
            if x in (7, 15, 32, 39):
                pset(snow_layer, x, yy, cw[3] if is_left_side else cw[2])

        # Extra snow tuft on upward fruiting spurs
        for sx in spur_xs:
            sy = dict(pts)[sx]
            pset(snow_layer, sx, sy - 3, wh[6] if is_left_side else wh[5])

    # Snow caps on top of the two pruned vertical leader stubs
    for lx in (18, 19, 20):
        pset(snow_layer, lx, 4, wh[6])
        pset(snow_layer, lx, 5, cw[4])
    for rx in (27, 28, 29):
        pset(snow_layer, rx, 4, wh[5])
        pset(snow_layer, rx, 5, cw[3])

    # Plump snow cushion nestled inside the crotch of the short forked trunk (x=22..25, y=32..33)
    hspan(snow_layer, 22, 24, 32, wh[6])
    pset(snow_layer, 25, 32, wh[5])
    hspan(snow_layer, 22, 23, 33, cw[4])
    hspan(snow_layer, 24, 25, 33, cw[2])

    # Small snow pads on outer root flares
    pset(snow_layer, 18, 40, wh[6])
    pset(snow_layer, 19, 40, cw[4])
    pset(snow_layer, 28, 40, wh[5])
    pset(snow_layer, 29, 40, cw[3])

    # Outline snow against sky/background in coolwhite[0], but let bottom snow lip rest directly on bark
    def skip_snow_on_bark(x, y):
        c_here = pget(canvas, x, y)
        # Do not place coolwhite[0] dark line over interior brown bark directly below snow
        if c_here[3] == 255 and c_here != wd[0]:
            # If snow is immediately above (x, y-1), let snow meet bark cleanly
            if pget(snow_layer, x, y - 1)[3] == 255:
                return True
        return False

    add_outline_4(snow_layer, cw[0], skip_pred=skip_snow_on_bark)
    composite_over(canvas, snow_layer)

    return canvas


# ---------------------------------------------------------------------------
# Sprite 3: fa-winter-wheat-sheaf-feeder (32x48)
# ---------------------------------------------------------------------------
def draw_winter_wheat_sheaf_feeder():
    w, h = 32, 48
    canvas = new_layer(w, h)

    yl = PAL["yellow"]
    st = PAL["straw"]
    og = PAL["orange"]
    rd = PAL["red"]
    wd = PAL["wood"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    pv = PAL["pavement"]

    # 1. Opaque ground contact shadow under the two snowy feet
    shadow = new_layer(w, h)
    hspan(shadow, 5, 13, 45, pv[0])
    hspan(shadow, 3, 4, 45, pv[1])
    pset(shadow, 14, 45, pv[1])
    hspan(shadow, 5, 12, 46, pv[1])

    hspan(shadow, 18, 26, 45, pv[0])
    pset(shadow, 17, 45, pv[1])
    hspan(shadow, 27, 28, 45, pv[1])
    hspan(shadow, 19, 26, 46, pv[1])

    hspan(shadow, 14, 17, 43, pv[0])
    hspan(shadow, 14, 17, 44, pv[1])
    composite_over(canvas, shadow)

    # 2. Wooden feet & lower vertical stake
    base_wood = new_layer(w, h)
    # Left wooden foot (x=5..13, y=42..44)
    for y in range(42, 45):
        for x in range(5, 14):
            col = wd[5] if x <= 7 else (wd[4] if x <= 10 else wd[3])
            if y == 44:
                col = wd[3] if x <= 9 else wd[2]
            pset(base_wood, x, y, col)
    # Right wooden foot (x=18..26, y=42..44)
    for y in range(42, 45):
        for x in range(18, 27):
            col = wd[3] if x <= 21 else (wd[2] if x <= 24 else wd[1])
            if y == 44:
                col = wd[2] if x <= 21 else wd[1]
            pset(base_wood, x, y, col)
    # Central stake trunk rising from between the two feet (x=15..16, y=33..42)
    for y in range(33, 43):
        pset(base_wood, 15, y, wd[5] if y % 3 != 0 else wd[4])
        pset(base_wood, 16, y, wd[2] if y % 3 != 0 else wd[1])
    pset(base_wood, 14, 41, wd[4])
    pset(base_wood, 17, 41, wd[2])

    add_outline_4(base_wood, wd[0])
    composite_over(canvas, base_wood)

    # 3. Thick snow pillows blanketing the 3/4 top plane of both wooden feet (y=39..42)
    feet_snow = new_layer(w, h)
    # Left foot snow cap
    hspan(feet_snow, 6, 11, 39, wh[6])
    pset(feet_snow, 12, 39, wh[5])
    hspan(feet_snow, 5, 10, 40, wh[6])
    hspan(feet_snow, 11, 13, 40, wh[5])
    hspan(feet_snow, 5, 9, 41, wh[5])
    hspan(feet_snow, 10, 13, 41, cw[4])
    hspan(feet_snow, 5, 8, 42, cw[4])
    hspan(feet_snow, 9, 13, 42, cw[2])

    # Right foot snow cap
    hspan(feet_snow, 19, 22, 39, wh[5])
    hspan(feet_snow, 23, 25, 39, cw[5])
    hspan(feet_snow, 18, 21, 40, wh[5])
    hspan(feet_snow, 22, 26, 40, cw[4])
    hspan(feet_snow, 18, 21, 41, cw[4])
    hspan(feet_snow, 22, 26, 41, cw[3])
    hspan(feet_snow, 18, 21, 42, cw[3])
    hspan(feet_snow, 22, 26, 42, cw[2])

    def skip_foot_snow_bottom(x, y):
        # Let snow overhang wooden foot front face at y=43 cleanly
        if y == 43 and ((5 <= x <= 13) or (18 <= x <= 26)):
            return True
        return False

    add_outline_4(feet_snow, cw[0], skip_pred=skip_foot_snow_bottom)
    composite_over(canvas, feet_snow)

    # 4. Fat sheaf of golden wheat (flared brush crown at top + cut stalk skirt in fork below)
    wheat = new_layer(w, h)

    # Lower straw skirt (y=25..32) nestled into the Y-fork
    skirt_spans = {
        25: (9, 22),
        26: (9, 22),
        27: (9, 22),
        28: (10, 21),
        29: (10, 21),
        30: (11, 20),
        31: (12, 19),
        32: (14, 17),
    }
    for y, (x0, x1) in skirt_spans.items():
        for x in range(x0, x1 + 1):
            if y <= 26:
                col = yl[1] if x >= 15 else yl[2]
            else:
                ray = (x - 9) % 3
                if x < 14:
                    col = yl[4] if ray == 0 else (yl[3] if ray == 1 else st[3])
                elif x < 18:
                    col = yl[3] if ray == 0 else (st[2] if ray == 1 else yl[2])
                else:
                    col = yl[2] if ray == 0 else yl[1]
            pset(wheat, x, y, col)

    # Upper fat brush sheaf (y=3..20): tight waist at y=19..20 flaring into a 26px-wide brush crown
    upper_spans = {
        20: (8, 23),
        19: (8, 23),
        18: (7, 24),
        17: (7, 24),
        16: (6, 25),
        15: (5, 26),
        14: (5, 26),
        13: (4, 27),
        12: (4, 27),
        11: (3, 28),
        10: (3, 28),
        9: (3, 28),
        8: (3, 28),
        7: (3, 28),
        6: (4, 27),
        5: (5, 26),
    }
    for y, (x0, x1) in upper_spans.items():
        for x in range(x0, x1 + 1):
            # Front lip of the 3/4 oval brush top plane curves down across y=9..12
            t_norm = max(0.0, min(1.0, (x - 3) / 25.0))
            y_lip = int(round(8.8 + 3.4 * math.sin(math.pi * t_norm)))

            if y > y_lip:
                # Front fanning stalks rising out of the red binding
                ang = math.atan2(23.0 - y, x - 15.5)
                groove = int(round(ang * 14.0)) % 3
                if y == y_lip + 1:
                    # Overhang shadow directly beneath the flaring brush grain heads
                    col = yl[2] if x < 13 else (yl[1] if x < 21 else og[1])
                elif y >= 19:
                    col = yl[2] if x < 15 else yl[1]
                else:
                    if x < 11:
                        col = yl[5] if groove == 0 and y < 16 else (yl[4] if groove != 2 else yl[3])
                    elif x < 18:
                        col = yl[4] if groove == 0 else (st[4] if groove == 1 else yl[2])
                    elif x < 23:
                        col = yl[3] if groove == 0 else (st[2] if groove == 1 else yl[1])
                    else:
                        col = yl[2] if groove == 0 else og[1]
                pset(wheat, x, y, col)
            else:
                # 3/4 Top Plane of the brush-like wheat bouquet (radiating plump grain ears)
                dx = x - 15.5
                dy = (y - 7.3) * 1.55
                dist = math.hypot(dx, dy)
                ang = math.atan2(dy, dx)
                spoke = int(round((ang + math.pi) / (2.0 * math.pi) * 14.0)) % 2

                if y == y_lip:
                    # Cascading plump grain tips overhanging the front rim
                    if x < 13:
                        col = yl[5] if (x % 2 == 0) else yl[4]
                    elif x < 21:
                        col = yl[4] if (x % 2 == 0) else yl[3]
                    else:
                        col = yl[3] if (x % 2 == 0) else yl[2]
                elif dist < 3.2:
                    # Deep brush center vortex where wheat stalks splay apart
                    col = yl[1] if (x + y) % 2 == 0 else og[2]
                    if (x, y) in ((14, 7), (16, 8), (15, 6)):
                        col = yl[3]
                else:
                    # Radiating beaded seed heads across the wide brush top
                    kernel = (x * 3 + y * 5) % 4
                    if x < 13 and y <= 9:
                        col = yl[5] if (spoke == 0 and kernel != 0) else (yl[4] if kernel != 3 else yl[3])
                    elif x < 20:
                        col = yl[4] if spoke == 0 else (yl[3] if kernel != 0 else og[2])
                    else:
                        col = yl[3] if spoke == 0 else (yl[2] if kernel != 0 else yl[1])
                pset(wheat, x, y, col)

    # Bristly individual wheat-ear tufts flaring out around the top rim (y=3..5)
    for tx in (6, 7, 9, 10, 12, 13, 15, 16, 18, 19, 21, 22, 24, 25):
        c4 = yl[5] if tx < 15 else (yl[4] if tx < 21 else yl[3])
        pset(wheat, tx, 4, c4)
    for tx in (8, 12, 15, 19, 23):
        c3 = yl[5] if tx < 16 else yl[4]
        pset(wheat, tx, 3, c3)
    # Extra side bristle flares so brush head opens wide
    pset(wheat, 2, 8, yl[5])
    pset(wheat, 2, 9, yl[4])
    pset(wheat, 29, 8, yl[3])
    pset(wheat, 29, 9, yl[2])

    add_outline_4(wheat, yl[0])
    composite_over(canvas, wheat)

    # 5. Y-Forked top of the wooden stake cradling the bottom of the fat wheat sheaf (y=27..34)
    fork_wood = new_layer(w, h)
    # Left prong angling up-left from center post (14..15, 33..34) to (7..8, 27..28)
    left_prong = [
        (13, 33, wd[5]), (14, 33, wd[4]), (14, 34, wd[4]), (15, 34, wd[4]),
        (11, 31, wd[5]), (12, 31, wd[4]), (12, 32, wd[5]), (13, 32, wd[3]),
        (9, 29, wd[5]), (10, 29, wd[4]), (10, 30, wd[5]), (11, 30, wd[3]),
        (7, 27, wd[6]), (8, 27, wd[5]), (8, 28, wd[5]), (9, 28, wd[3]),
    ]
    # Right prong angling up-right from center post (16..17, 33..34) to (23..24, 27..28)
    right_prong = [
        (16, 34, wd[2]), (17, 34, wd[2]), (17, 33, wd[3]), (18, 33, wd[1]),
        (18, 32, wd[3]), (19, 32, wd[1]), (19, 31, wd[3]), (20, 31, wd[2]),
        (20, 30, wd[3]), (21, 30, wd[1]), (21, 29, wd[3]), (22, 29, wd[1]),
        (22, 28, wd[3]), (23, 28, wd[1]), (23, 27, wd[4]), (24, 27, wd[2]),
    ]
    for px, py, pc in left_prong + right_prong:
        pset(fork_wood, px, py, pc)
    # Inner fork saddle at y=33
    pset(fork_wood, 15, 33, wd[4])
    pset(fork_wood, 16, 33, wd[2])

    def skip_post_merge(x, y):
        # Merge fork seamlessly into the vertical wooden post at x=15..16, y=34..36
        if y >= 35 and 14 <= x <= 17:
            return True
        return False

    add_outline_4(fork_wood, wd[0], skip_pred=skip_post_merge)
    composite_over(canvas, fork_wood)

    # 6. Wide red cloth binding curving downward in 3/4 cylindrical perspective (x=8..23, y=19..25)
    binding = new_layer(w, h)
    for x in range(8, 24):
        curve = int(round(1.7 * math.sin(math.pi * (x - 8) / 15.0)))
        yt = 19 + curve
        yb = 23 + curve  # 5px wide red interior (+ 2px outlines = 7px tall wide sash)
        for y in range(yt, yb + 1):
            dy = y - yt
            if x < 13:
                if dy == 0:
                    col = rd[5]
                elif dy in (1, 3):
                    col = rd[4]
                elif dy == 2:
                    col = rd[3]  # horizontal cloth fold crease
                else:
                    col = rd[2]
            elif x < 18:
                if dy == 0:
                    col = rd[4]
                elif dy in (1, 3):
                    col = rd[3]
                elif dy == 2:
                    col = rd[2]
                else:
                    col = rd[1]
            else:
                if dy == 0:
                    col = rd[3]
                elif dy == 1:
                    col = rd[2]
                else:
                    col = rd[1]
            pset(binding, x, y, col)

    # Tied knot & short ribbon tails on front-right of the wide red binding
    pset(binding, 18, 22, rd[4])
    pset(binding, 19, 22, rd[4])
    pset(binding, 18, 23, rd[3])
    pset(binding, 19, 23, rd[3])
    pset(binding, 20, 23, rd[2])
    pset(binding, 17, 23, rd[1])
    # Ribbon tail tips hanging 2px below sash
    pset(binding, 18, 25, rd[3])
    pset(binding, 18, 26, rd[2])
    pset(binding, 20, 25, rd[2])
    pset(binding, 20, 26, rd[1])

    add_outline_4(binding, rd[0])
    composite_over(canvas, binding)

    return canvas


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-frosted-sled-dog-statue", (48, 32), draw_frosted_sled_dog_statue),
        ("fa-winter-pear-espalier", (48, 48), draw_winter_pear_espalier),
        ("fa-winter-wheat-sheaf-feeder", (32, 48), draw_winter_wheat_sheaf_feeder),
    ]

    for sprite_id, size, builder in sprites:
        img = builder()
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()