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


def make_mask(w, h, fn):
    return [[bool(fn(x, y)) for x in range(w)] for y in range(h)]


def is_mask_border(mask, x, y, w, h):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nx, ny = x + dx, y + dy
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def paint_masked(img, mask, fill_fn, outline_color):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            if is_mask_border(mask, x, y, w, h):
                px[x, y] = outline_color
            else:
                px[x, y] = fill_fn(x, y)


def set_px(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def draw_rhinoceros_statue():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    S = PAL["stone"]
    M = PAL["midori"]
    Y = PAL["yellow"]
    SH_OUT = PAL["pavement"][0]
    SH_IN = PAL["asphalt"][0]

    # 1. Soft opaque contact shadow under the plinth
    draw.rectangle([4, 27, 44, 30], fill=SH_OUT)
    draw.rectangle([3, 28, 45, 29], fill=SH_OUT)
    draw.rectangle([5, 28, 43, 29], fill=SH_IN)
    set_px(px, w, h, 4, 27, (0, 0, 0, 0))
    set_px(px, w, h, 44, 27, (0, 0, 0, 0))
    set_px(px, w, h, 4, 30, (0, 0, 0, 0))
    set_px(px, w, h, 44, 30, (0, 0, 0, 0))

    # 2. Low rectangular stone plinth in 3/4 top-down view (y=20..29, x=4..43)
    plinth_mask = make_mask(
        w,
        h,
        lambda x, y: (4 <= x <= 43 and 20 <= y <= 29)
        and not ((x in (4, 43)) and (y in (20, 29))),
    )

    def plinth_fill(x, y):
        # Top plane: y = 21..24
        if y <= 24:
            # Cast shadow from rhinoceros statue onto plinth top
            dx = (x - 26.0) / 14.5
            dy = (y - 22.7) / 1.8
            d2 = dx * dx + dy * dy
            if d2 < 0.55:
                return S[1]
            if d2 < 1.05:
                return S[2]
            if y == 21:
                if x < 26:
                    return S[6]
                if x < 37:
                    return S[5]
                return S[4]
            if x in (16, 31):
                return S[3]
            if x < 30:
                return S[5]
            if x < 38:
                return S[4]
            return S[3]
        # Front upper bevel ridge: y = 25
        if y == 25:
            if x in (16, 31):
                return S[3]
            if x < 22:
                return S[6]
            if x < 34:
                return S[5]
            return S[4]
        # Front vertical face: y = 26..28
        if x in (16, 31):
            return S[1]
        if x in (17, 32) and y == 26:
            return S[5] if x == 17 else S[4]
        if y == 26:
            return S[4] if x < 19 else (S[3] if x < 34 else S[2])
        if y == 27:
            return S[3] if x < 16 else (S[2] if x < 32 else S[1])
        return S[2] if x < 15 else S[1]

    paint_masked(img, plinth_mask, plinth_fill, S[0])
    # Subtle weathered pits on plinth front
    for wx, wy, wc in ((9, 27, S[2]), (23, 26, S[2]), (27, 27, S[1]), (38, 26, S[1])):
        set_px(px, w, h, wx, wy, wc)

    # 3. Far-side blocky legs (recessed higher on plinth top plane, darker bronze patina)
    for lx0, lx1 in ((13, 17), (29, 33)):
        for y in range(17, 23):
            for x in range(lx0, lx1 + 1):
                if x in (lx0, lx1) or y == 22:
                    set_px(px, w, h, x, y, M[0])
                else:
                    col = M[3] if (x == lx0 + 1 and y == 21) else (M[2] if x == lx0 + 1 else M[1])
                    set_px(px, w, h, x, y, col)
        # Squared blocky far toe protruding 1px left
        set_px(px, w, h, lx0 - 1, 21, M[0])
        set_px(px, w, h, lx0 - 1, 22, M[0])
        set_px(px, w, h, lx0, 21, M[3])

    # 4. Sculpted bronze tail on right rump
    tail_pts = [
        (41, 10, M[0]), (42, 10, M[0]),
        (41, 11, M[3]), (42, 11, M[2]), (43, 11, M[0]),
        (41, 12, M[2]), (42, 12, M[2]), (43, 12, M[0]),
        (41, 13, M[0]), (42, 13, M[1]), (43, 13, M[0]),
        (41, 14, M[0]), (42, 14, M[2]), (43, 14, M[1]), (44, 14, M[0]),
        (41, 15, M[0]), (42, 15, M[1]), (43, 15, M[0]),
    ]
    for tx, ty, tc in tail_pts:
        set_px(px, w, h, tx, ty, tc)

    # 5. Far ear (3/4 depth behind skull crown)
    far_ear = [
        (12, 3, M[0]), (13, 3, M[0]),
        (11, 4, M[0]), (12, 4, M[5]), (13, 4, M[3]), (14, 4, M[0]),
        (11, 5, M[0]), (12, 5, M[4]), (13, 5, M[2]), (14, 5, M[0]),
        (12, 6, M[3]), (13, 6, M[2]),
    ]
    for ex, ey, ec in far_ear:
        set_px(px, w, h, ex, ey, ec)

    # 6. Main broadside rhinoceros body + high shoulder hump + broad 3/4 dorsal plane + head
    # Map x -> (y_top, y_bot)
    profile = {
        7: (11, 15),
        8: (10, 15),
        9: (9, 16),
        10: (8, 16),
        11: (7, 16),
        12: (6, 16),
        13: (6, 15),
        14: (6, 16),
        15: (5, 16),
        16: (4, 17),
        17: (3, 17),
        18: (2, 18),
        19: (2, 18),
        20: (2, 18),
        21: (2, 18),
        22: (3, 18),
        23: (3, 18),
        24: (4, 18),
        25: (5, 18),
        26: (5, 18),
        27: (5, 18),
        28: (5, 18),
        29: (5, 18),
        30: (5, 18),
        31: (4, 18),
        32: (4, 18),
        33: (4, 17),
        34: (4, 17),
        35: (4, 17),
        36: (5, 17),
        37: (5, 17),
        38: (6, 16),
        39: (7, 16),
        40: (8, 15),
        41: (9, 14),
    }

    body_mask = make_mask(
        w,
        h,
        lambda x, y: (x in profile) and (profile[x][0] <= y <= profile[x][1]),
    )

    def body_fill(x, y):
        yt, yb = profile[x]
        dy = y - yt
        span = max(1, yb - yt)
        # Broad 3/4 top dorsal plane (~32% of torso height)
        top_band = max(3, int(round(span * 0.33)))
        if dy <= top_band:
            # High specular crown on top-left of high shoulder hump, forehead, and pelvic ridge
            if (17 <= x <= 21 and dy in (1, 2)) or (10 <= x <= 12 and dy == 1):
                return M[7]
            if (16 <= x <= 23 and dy <= 3) or (31 <= x <= 35 and dy <= 2) or (9 <= x <= 14 and dy <= 2):
                return M[6]
            if x <= 36:
                return M[5]
            return M[4]
        # Near-side dorsal shoulder/back bevel ridge
        if dy == top_band + 1:
            return M[5] if x < 28 else (M[4] if x < 37 else M[3])
        # Flank & belly shading (light from top-left, darker bottom-right)
        frac = (dy - top_band) / max(1.0, float(span - top_band))
        right_bias = 0.14 if x > 35 else (0.07 if x > 28 else 0.0)
        v = frac + right_bias
        if v < 0.34:
            return M[4]
        if v < 0.64:
            return M[3]
        if v < 0.86:
            return M[2]
        return M[1]

    paint_masked(img, body_mask, body_fill, M[0])

    # Sculpted heavy bronze armor folds & patina texture on body
    # Neck collar fold
    for y in range(7, 15):
        fx = 14 if y < 11 else 15
        set_px(px, w, h, fx, y, M[1])
        set_px(px, w, h, fx + 1, y, M[5] if y < 11 else M[4])
    # Shoulder shield plate fold (behind high shoulder hump)
    for y in range(5, 17):
        fx = 23 if y < 10 else 24
        set_px(px, w, h, fx, y, M[1] if y > 6 else M[2])
        set_px(px, w, h, fx + 1, y, M[6] if y < 9 else (M[5] if y < 13 else M[4]))
    # Hindquarters haunch armor plate fold
    for y in range(6, 16):
        fx = 33 if y < 11 else 34
        set_px(px, w, h, fx, y, M[1] if y > 7 else M[2])
        set_px(px, w, h, fx + 1, y, M[5] if y < 10 else M[4])
    # Subtle horizontal rib/verdigris mottling on barrel
    for vx, vy, vc in (
        (27, 9, M[5]), (28, 9, M[5]), (29, 11, M[4]), (26, 13, M[2]),
        (30, 14, M[2]), (20, 8, M[5]), (21, 10, M[4]), (36, 9, M[4]),
        (37, 11, M[2]), (38, 13, M[1]),
    ):
        set_px(px, w, h, vx, vy, vc)

    # Near ear (3/4 front ear with dark inner cup)
    near_ear = [
        (15, 4, M[0]), (16, 4, M[0]),
        (14, 5, M[0]), (15, 5, M[6]), (16, 5, M[5]), (17, 5, M[0]),
        (14, 6, M[0]), (15, 6, M[1]), (16, 6, M[4]), (17, 6, M[0]),
        (15, 7, M[3]), (16, 7, M[2]),
    ]
    for ex, ey, ec in near_ear:
        set_px(px, w, h, ex, ey, ec)

    # Facial features: sculpted bronze brow, eye boss, nostril, mouth crease
    set_px(px, w, h, 11, 9, M[2])
    set_px(px, w, h, 12, 9, M[1])
    set_px(px, w, h, 11, 10, M[6])  # bright bronze eyeball glint
    set_px(px, w, h, 12, 10, M[0])  # dark eye socket corner
    set_px(px, w, h, 11, 11, M[2])
    set_px(px, w, h, 8, 12, M[0])   # nostril pit
    set_px(px, w, h, 8, 14, M[1])   # mouth line
    set_px(px, w, h, 9, 14, M[1])
    set_px(px, w, h, 10, 14, M[2])

    # 7. Near-side blocky legs & squared feet planted lower on plinth top (y=15..24)
    for lx0, lx1, knee_hi in ((18, 23, True), (34, 39, False)):
        for y in range(15, 25):
            for x in range(lx0, lx1 + 1):
                if y == 24:
                    set_px(px, w, h, x, y, M[0])
                elif x == lx0 and y >= 17:
                    set_px(px, w, h, x, y, M[0])
                elif x == lx1 and y >= 16:
                    set_px(px, w, h, x, y, M[0])
                else:
                    rel_x = x - lx0
                    if y == 20 and 1 <= rel_x <= 3:
                        # Blocky ankle joint crease
                        col = M[2] if rel_x <= 2 else M[1]
                    elif rel_x == 1:
                        col = M[5] if (y <= 18 and knee_hi) or y in (16, 22) else M[4]
                    elif rel_x == 2:
                        col = M[4] if y <= 19 or y == 22 else M[3]
                    elif rel_x == 3:
                        col = M[3] if y <= 18 else M[2]
                    else:
                        col = M[2] if y <= 16 else M[1]
                    set_px(px, w, h, x, y, col)
        # Forward-protruding blocky toes on plinth top (y=22..24)
        set_px(px, w, h, lx0 - 1, 22, M[0])
        set_px(px, w, h, lx0 - 1, 23, M[0])
        set_px(px, w, h, lx0 - 1, 24, M[0])
        set_px(px, w, h, lx0, 22, M[5])
        set_px(px, w, h, lx0, 23, M[4])
        set_px(px, w, h, lx0 + 2, 23, M[1])  # carved toe cleft

    # 8. One upturned polished golden-bronze horn on snout (yellow ramp, outlined in Y[0])
    horn_pixels = [
        (5, 3, Y[0]),
        (4, 4, Y[0]), (5, 4, Y[5]), (6, 4, Y[0]),
        (4, 5, Y[0]), (5, 5, Y[5]), (6, 5, Y[3]), (7, 5, Y[0]),
        (4, 6, Y[0]), (5, 6, Y[5]), (6, 6, Y[4]), (7, 6, Y[0]),
        (4, 7, Y[0]), (5, 7, Y[5]), (6, 7, Y[4]), (7, 7, Y[2]), (8, 7, Y[0]),
        (4, 8, Y[0]), (5, 8, Y[4]), (6, 8, Y[4]), (7, 8, Y[3]), (8, 8, Y[0]),
        (4, 9, Y[0]), (5, 9, Y[4]), (6, 9, Y[5]), (7, 9, Y[3]), (8, 9, Y[1]), (9, 9, Y[0]),
        (5, 10, Y[0]), (6, 10, Y[4]), (7, 10, Y[3]), (8, 10, Y[2]), (9, 10, Y[1]),
        (5, 11, Y[0]), (6, 11, Y[3]), (7, 11, Y[2]), (8, 11, Y[1]),
        (6, 12, Y[0]), (7, 12, Y[0]),
    ]
    for hx, hy, hc in horn_pixels:
        set_px(px, w, h, hx, hy, hc)

    return img


def draw_lotus_bellows_lamp():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    C = PAL["cha"]
    Y = PAL["yellow"]
    O = PAL["orange"]
    R = PAL["red"]
    CR = PAL["cream"]
    SH_OUT = PAL["pavement"][0]
    SH_IN = PAL["asphalt"][0]

    # 1. Soft opaque contact shadow under the heavy round foot
    for y in range(26, 31):
        for x in range(6, 26):
            d = ((x - 16.0) / 9.2) ** 2 + ((y - 28.2) / 2.2) ** 2
            if d <= 0.55:
                px[x, y] = SH_IN
            elif d <= 1.0:
                px[x, y] = SH_OUT

    # 2. Heavy round bronze foot below (3/4 top-down stepped disc + thick vertical rim)
    def in_foot(x, y):
        top_d = ((x - 16.0) / 8.2) ** 2 + ((y - 24.3) / 2.3) ** 2 <= 1.0
        bot_d = ((x - 16.0) / 8.2) ** 2 + ((y - 26.8) / 2.3) ** 2 <= 1.0
        mid_cyl = (8 <= x <= 24) and (24.3 <= y <= 26.8)
        collar = ((x - 16.0) / 4.2) ** 2 + ((y - 22.6) / 1.6) ** 2 <= 1.0
        return top_d or bot_d or mid_cyl or collar

    foot_mask = make_mask(w, h, in_foot)

    def foot_fill(x, y):
        in_collar = ((x - 16.0) / 3.6) ** 2 + ((y - 22.6) / 1.3) ** 2 <= 1.0
        if in_collar:
            if y == 22 and x <= 16:
                return C[6]
            return C[5] if x <= 16 else (C[3] if x <= 18 else C[2])
        # Groove ring around base of collar
        ring_d = ((x - 16.0) / 4.5) ** 2 + ((y - 23.3) / 1.5) ** 2
        if 0.7 <= ring_d <= 1.25 and y <= 24:
            return C[2] if x < 16 else C[1]
        # Top plane of heavy round foot (y <= 25 inside top ellipse)
        if ((x - 16.0) / 7.5) ** 2 + ((y - 24.2) / 1.9) ** 2 <= 1.0:
            if x <= 13:
                return C[6]
            if x <= 18:
                return C[5]
            if x <= 21:
                return C[4]
            return C[3]
        # Thick vertical front wall of round foot (cylindrical bronze sheen)
        if x <= 10:
            return C[4]
        if x <= 12:
            return C[7] if y == 25 else C[6]
        if x <= 15:
            return C[5]
        if x <= 18:
            return C[4] if y <= 26 else C[3]
        if x <= 21:
            return C[2]
        return C[1]

    paint_masked(img, foot_mask, foot_fill, C[0])

    # 3. Bent bronze lotus stem bowing out to the right between foot and dish
    stem_curve = [
        (16.0, 22.3),
        (17.5, 21.8),
        (19.2, 21.0),
        (20.6, 20.0),
        (21.4, 18.8),
        (21.2, 17.5),
        (20.2, 16.4),
        (18.8, 15.5),
        (17.2, 14.8),
    ]

    def in_stem(x, y):
        if y < 14 or y > 23:
            return False
        for sx, sy in stem_curve:
            rad = 1.95 if 18.0 <= sy <= 19.5 else 1.65
            if (x - sx) ** 2 + (y - sy) ** 2 <= rad * rad:
                return True
        return False

    stem_mask = make_mask(w, h, in_stem)
    for y in range(14, 24):
        for x in range(13, 25):
            if not stem_mask[y][x]:
                continue
            # Blend bottom socket cleanly into foot collar without closing box outline inside collar
            if y >= 22 and 15 <= x <= 18:
                px[x, y] = C[5] if x <= 16 else C[2]
                continue
            if is_mask_border(stem_mask, x, y, w, h):
                px[x, y] = C[0]
            else:
                # Sculpted node ring at the bend (y=18..19)
                if y == 18 and x <= 21:
                    px[x, y] = C[7] if x == 20 else C[6]
                elif x <= 19 and y <= 17:
                    px[x, y] = C[5]
                elif x <= 20 and y >= 19:
                    px[x, y] = C[5]
                elif x >= 22:
                    px[x, y] = C[2]
                else:
                    px[x, y] = C[4] if y <= 20 else C[3]
    # Dark socket shadow where stem meets foot collar
    set_px(px, w, h, 15, 22, C[2])
    set_px(px, w, h, 18, 22, C[1])

    # 4. Single broad bronze lotus leaf curling into a shallow oil dish + pointed front lip
    def leaf_top_contains(x, y):
        # Broad scalloped oval lotus leaf centered at (17.5, 10.0) + pointed front-left spout lip toward (6.5, 14.2)
        dx = x - 17.5
        dy = y - 10.0
        ang = math.atan2(dy * 2.1, dx)
        # 5 gentle scalloped lotus-leaf lobes around back and sides
        lobe = 1.0 + 0.065 * math.cos(ang * 5.0 + 0.4)
        rx = 10.3 * lobe
        ry = 4.5 * lobe
        if (dx / rx) ** 2 + (dy / ry) ** 2 <= 1.0:
            return True
        # Pointed front-left lip tapering cleanly out to (6, 14)
        if 6 <= x <= 14 and 10 <= y <= 15:
            t = (14.0 - x) / 8.0  # 0 at x=14 -> 1 at x=6
            lip_cy = 11.4 + 2.7 * t
            half_h = 2.5 * (1.0 - 0.72 * t)
            if abs(y - lip_cy) <= half_h:
                return True
        return False

    def leaf_full_contains(x, y):
        if leaf_top_contains(x, y):
            return True
        # Curled 3D front wall thickness (~2.5-3px below front rim of dish)
        if y >= 10:
            for shift in (1, 2):
                if x >= 8 and leaf_top_contains(x, y - shift):
                    # Taper thickness cleanly toward pointed lip and curled right tip
                    if x <= 8 and shift > 1:
                        continue
                    if x >= 27 and shift > 1:
                        continue
                    return True
            if 12 <= x <= 23 and leaf_top_contains(x, y - 3) and y <= 16:
                return True
        return False

    dish_mask = make_mask(w, h, leaf_full_contains)

    def dish_fill(x, y):
        in_top = leaf_top_contains(x, y)
        in_top_below = leaf_top_contains(x, y + 1)

        # Exterior front curled wall of the bronze lotus leaf
        if not in_top:
            # Exterior leaf ribs curving down toward stem join
            is_rib = (x in (11, 15, 19, 23))
            if x <= 10:
                return C[6] if y <= 14 else C[5]  # warmed by nearby flame
            if x <= 16:
                return C[5] if is_rib else C[4]
            if x <= 22:
                return C[4] if is_rib else (C[3] if y <= 14 else C[2])
            return C[2] if y <= 13 else C[1]

        # Front curled rim ridge separating shallow interior hollow from exterior front wall
        if not in_top_below:
            if x <= 11:
                return C[7]  # flame reflection right along pointed lip rim
            if x <= 18:
                return C[6]
            if x <= 24:
                return C[5]
            return C[4]

        # Shallow oil pool in central hollow + narrow wick channel feeding pointed front lip
        oil_d = ((x - 17.2) / 5.8) ** 2 + ((y - 10.3) / 2.0) ** 2
        in_channel = (8 <= x <= 13) and (abs(y - (10.8 + (13.0 - x) * 0.42)) <= 0.85)
        if oil_d <= 1.0 or in_channel:
            # Shimmering warm flame reflection on the oil surface
            if (10 <= x <= 13 and 10 <= y <= 12) or (x == 14 and y == 10):
                return Y[4] if x <= 11 else O[4]
            if oil_d <= 0.52:
                return Y[2] if x <= 17 else O[2]
            return Y[1] if y >= 10 else O[1]

        # Curled interior lotus leaf surface with radiating leaf veins
        dx = x - 17.2
        dy = (y - 10.3) * 2.1
        ang = math.atan2(dy, dx)
        # 7 radiating lotus veins from center out to lobes
        vein_phase = ((ang + math.pi) / (2.0 * math.pi)) * 7.0
        vf = abs(vein_phase - round(vein_phase))
        if vf < 0.08:
            return C[3] if x < 21 else C[2]
        if vf < 0.16 and x < 22:
            return C[6]

        # Top-left & flame-lit upturned curled leaf lobes
        if y <= 7 and x <= 20:
            return C[7] if x <= 14 else C[6]
        if x <= 11:
            return C[6]
        if x <= 20:
            return C[5] if y <= 9 else C[4]
        if x <= 25:
            return C[5] if y <= 8 else C[4]
        return C[3]

    paint_masked(img, dish_mask, dish_fill, C[0])

    # Crisp pointed front lip tip & bronze catchlights
    set_px(px, w, h, 6, 14, C[0])
    set_px(px, w, h, 6, 15, C[0])
    set_px(px, w, h, 7, 14, C[7])
    set_px(px, w, h, 8, 14, C[6])
    set_px(px, w, h, 7, 15, C[0])

    # 5. Single bright flame rising from the pointed front lip (x=5..10, y=2..13)
    flame_pixels = [
        (7, 2, O[0]),
        (6, 3, O[0]), (7, 3, O[4]), (8, 3, O[0]),
        (6, 4, O[0]), (7, 4, Y[4]), (8, 4, O[3]), (9, 4, O[0]),
        (5, 5, O[0]), (6, 5, O[3]), (7, 5, Y[4]), (8, 5, O[4]), (9, 5, O[0]),
        (5, 6, O[0]), (6, 6, O[4]), (7, 6, Y[5]), (8, 6, Y[4]), (9, 6, O[3]), (10, 6, O[0]),
        (5, 7, O[0]), (6, 7, O[4]), (7, 7, Y[5]), (8, 7, Y[5]), (9, 7, O[4]), (10, 7, O[0]),
        (5, 8, O[0]), (6, 8, Y[4]), (7, 8, Y[5]), (8, 8, CR[6]), (9, 8, Y[4]), (10, 8, O[0]),
        (5, 9, O[0]), (6, 9, Y[4]), (7, 9, CR[6]), (8, 9, CR[6]), (9, 9, Y[4]), (10, 9, O[0]),
        (5, 10, O[0]), (6, 10, O[4]), (7, 10, CR[6]), (8, 10, CR[6]), (9, 10, O[4]), (10, 10, O[0]),
        (5, 11, O[0]), (6, 11, R[3]), (7, 11, Y[5]), (8, 11, Y[5]), (9, 11, R[3]), (10, 11, O[0]),
        (6, 12, O[0]), (7, 12, O[4]), (8, 12, Y[4]), (9, 12, O[3]), (10, 12, O[0]),
        (7, 13, C[1]), (8, 13, O[4]), (9, 13, O[2]),
    ]
    for fx, fy, fc in flame_pixels:
        set_px(px, w, h, fx, fy, fc)

    return img


def draw_upright_scallop_shell(img, cx, hy, y_bot, ear_hw, max_dy, is_near):
    w, h = img.size
    px = img.load()
    P = PAL["cream"]
    theta_max = 0.64

    def in_shell(x, y):
        if y < int(hy) - 2 or y > y_bot:
            return False
        # Upper hinge & winged pilgrim-shell auricles ("ears") cradling the seat
        if y <= int(hy):
            return abs(x - cx) <= ear_hw
        if y == int(hy) + 1:
            return abs(x - cx) <= (ear_hw - 0.8)
        # Broad 7-ribbed upright scalloped fan flaring outward & downward
        theta = math.atan2(x - cx, y - hy)
        if abs(theta) > theta_max:
            return False
        u = ((theta + theta_max) / (2.0 * theta_max)) * 7.0
        u = max(0.0, min(6.999, u))
        f = u - math.floor(u)
        r_flat = max_dy / math.cos(theta * 0.65)
        r_lobe = r_flat + 1.15 * math.sin(f * math.pi)
        return math.hypot(x - cx, y - hy) <= r_lobe

    shell_mask = make_mask(w, h, in_shell)

    def shell_fill(x, y):
        if y <= int(hy) + 1:
            return P[4] if x < cx else P[2]
        theta = math.atan2(x - cx, y - hy)
        u = ((theta + theta_max) / (2.0 * theta_max)) * 7.0
        u = max(0.0, min(6.999, u))
        rib_idx = int(math.floor(u))
        f = u - rib_idx
        dist_groove = min(f, 1.0 - f) if 0 < round(u) < 7 else 1.0

        # Deep carved radiating fan grooves between the 7 scallop ribs
        if is_near:
            if dist_groove < 0.14:
                return P[0]
            if dist_groove < 0.25:
                return P[1]
        else:
            if dist_groove < 0.13:
                return P[1]
            if dist_groove < 0.23:
                return P[2]

        # Convex rib shading (top-left lit left flank, shaded right flank)
        if f < 0.52:
            if is_near:
                if rib_idx <= 2:
                    return P[6] if y < y_bot - 2 else P[5]
                if rib_idx <= 4:
                    return P[5]
                return P[4]
            else:
                return P[5] if rib_idx <= 2 else (P[4] if rib_idx <= 4 else P[3])
        else:
            if is_near:
                return P[3] if rib_idx <= 3 else P[2]
            return P[2] if rib_idx <= 3 else P[1]

    paint_masked(img, shell_mask, shell_fill, P[0])

    # Explicitly trace all 6 radial fan grooves so every groove is unbroken at 1x
    for k in range(1, 7):
        th = -theta_max + k * (2.0 * theta_max / 7.0)
        sin_t, cos_t = math.sin(th), math.cos(th)
        steps = int(max_dy * 2.2)
        for s in range(4, steps):
            r = s * 0.5
            gx = int(round(cx + r * sin_t))
            gy = int(round(hy + r * cos_t))
            if 0 <= gx < w and 0 <= gy < h and shell_mask[gy][gx]:
                if not is_mask_border(shell_mask, gx, gy, w, h):
                    px[gx, gy] = P[0] if is_near else P[1]
                    # Bright rib crest catchlight 1px right of groove on near shell
                    if is_near and gx + 1 < w and shell_mask[gy][gx + 1]:
                        if not is_mask_border(shell_mask, gx + 1, gy, w, h):
                            px[gx + 1, gy] = P[5] if k <= 4 else P[4]

    return shell_mask


def draw_pilgrim_shell_bench():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    L = PAL["concrete"]
    P = PAL["cream"]
    SH_OUT = PAL["pavement"][0]
    SH_IN = PAL["asphalt"][0]

    # 1. Soft opaque contact shadows under both upright scallop shells & bridged span
    for y in range(25, 31):
        for x in range(4, 44):
            d_near = ((x - 14.0) / 9.4) ** 2 + ((y - 28.6) / 2.0) ** 2
            d_far = ((x - 33.5) / 8.8) ** 2 + ((y - 27.5) / 2.0) ** 2
            d_span = ((x - 24.0) / 9.0) ** 2 + ((y - 28.0) / 1.5) ** 2
            d = min(d_near, d_far, d_span * 1.15)
            if d <= 0.55:
                px[x, y] = SH_IN
            elif d <= 1.0:
                px[x, y] = SH_OUT

    # 2. Two upright pilgrim scallop shells (right companion shell + front-left near shell)
    far_shell_mask = draw_upright_scallop_shell(
        img, cx=33.5, hy=14.8, y_bot=28, ear_hw=4.8, max_dy=11.4, is_near=False
    )
    near_shell_mask = draw_upright_scallop_shell(
        img, cx=14.0, hy=15.8, y_bot=29, ear_hw=5.3, max_dy=12.0, is_near=True
    )

    # 3. Smooth pale limestone seat with bare oval top spanning both upright scallop shells
    cx_s, cy_top, cy_bot = 23.5, 8.5, 11.5
    rx_s, ry_s = 21.2, 5.4

    def in_top_oval(x, y):
        return ((x - cx_s) / rx_s) ** 2 + ((y - cy_top) / ry_s) ** 2 <= 1.0

    def in_seat_slab(x, y):
        if in_top_oval(x, y):
            return True
        if ((x - cx_s) / rx_s) ** 2 + ((y - cy_bot) / ry_s) ** 2 <= 1.0:
            return True
        if (cx_s - rx_s <= x <= cx_s + rx_s) and (cy_top <= y <= cy_bot):
            return True
        return False

    seat_mask = make_mask(w, h, in_seat_slab)

    # Cast overhang shadow from the limestone seat onto the upper necks of both shells
    for y in range(13, 22):
        for x in range(4, 44):
            if seat_mask[y][x]:
                continue
            if (y - 1 >= 0 and seat_mask[y - 1][x]) or (y - 2 >= 0 and seat_mask[y - 2][x]):
                for smask in (near_shell_mask, far_shell_mask):
                    if smask[y][x] and not is_mask_border(smask, x, y, w, h):
                        if px[x, y] != P[0]:
                            px[x, y] = P[1] if (y - 1 >= 0 and seat_mask[y - 1][x]) else P[2]

    def seat_fill(x, y):
        # Inner top oval boundary (1px inside top arc, leaving a 3px thick smooth front edge below)
        in_bare_top = ((x - cx_s) / (rx_s - 0.9)) ** 2 + ((y - cy_top) / (ry_s - 0.85)) ** 2 <= 1.0
        in_bare_top_below = ((x - cx_s) / (rx_s - 0.9)) ** 2 + (((y + 1) - cy_top) / (ry_s - 0.85)) ** 2 <= 1.0

        if in_bare_top:
            # Front-upper catchlight bevel separating bare oval top from smooth front face
            if not in_bare_top_below and y >= cy_top:
                return L[6] if x < 28 else (L[5] if x < 39 else L[4])
            # Completely bare, smooth oval pale limestone top plane shaded from top-left
            dl = ((x - 15.5) / 15.5) ** 2 + ((y - 6.3) / 4.2) ** 2
            if dl < 0.42:
                return L[6]
            if dl < 1.65:
                return L[5]
            return L[4]

        # Smooth rounded bullnose front vertical face of limestone slab (3px thick)
        is_bottom_bevel = not seat_mask[y + 1][x] or is_mask_border(seat_mask, x, y + 1, w, h)
        if x < 17:
            return L[3] if is_bottom_bevel else L[4]
        if x < 33:
            return L[2] if is_bottom_bevel else L[3]
        return L[1] if is_bottom_bevel else L[2]

    paint_masked(img, seat_mask, seat_fill, L[0])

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
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely blank")


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-rhinoceros-statue", (48, 32), draw_rhinoceros_statue()),
        ("fa-temple-lotus-bellows-lamp", (32, 32), draw_lotus_bellows_lamp()),
        ("fa-temple-pilgrim-shell-bench", (48, 32), draw_pilgrim_shell_bench()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()