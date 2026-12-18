import math
import os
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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def set_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def dist_to_seg(px, py, x0, y0, x1, y1):
    dx = x1 - x0
    dy = y1 - y0
    l2 = dx * dx + dy * dy
    if l2 == 0.0:
        return math.hypot(px - x0, py - y0), 0.0
    t = max(0.0, min(1.0, ((px - x0) * dx + (py - y0) * dy) / l2))
    proj_x = x0 + t * dx
    proj_y = y0 + t * dy
    return math.hypot(px - proj_x, py - proj_y), t


def is_mask_edge(mask, x, y, w, h):
    if not mask[y][x]:
        return False
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def clamp_idx(val, max_idx):
    return max(0, min(max_idx, int(round(val))))


def draw_stork_statue():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    rng = random.Random(101)

    stone = PAL["stone"]
    white = PAL["white"]
    pave = PAL["pavement"]
    ink = PAL["ink"]

    # 1. Ground contact shadow (opaque dark ramp shades)
    draw.rectangle([4, 44, 28, 45], fill=pave[0])
    draw.rectangle([6, 46, 26, 46], fill=pave[0])
    draw.rectangle([3, 43, 3, 44], fill=pave[0])
    draw.rectangle([28, 42, 29, 44], fill=pave[0])
    draw.rectangle([6, 44, 26, 45], fill=ink[0])

    # 2. Square stone plinth in strict 3/4 top-down perspective
    # Top slab plane: y=28..34 (7px tall top plane), x=5..26
    draw.rectangle([5, 28, 26, 36], fill=stone[0])
    # Fill top surface
    for y in range(29, 34):
        for x in range(6, 26):
            if y == 29 or x == 6:
                col = stone[6]
            elif x + (y - 29) * 2 < 21:
                col = stone[5]
            elif x < 23:
                col = stone[4]
            else:
                col = stone[3]
            set_px(img, x, y, col)

    # Inscribed square border on top plane of plinth
    for x in range(8, 24):
        set_px(img, x, 30, stone[4])
        set_px(img, x, 33, stone[5] if x < 18 else stone[4])
    for y in range(30, 34):
        set_px(img, 8, y, stone[4])
        set_px(img, 23, y, stone[3])

    # Subtle weathered limestone speckles on plinth top
    for _ in range(7):
        sx = rng.randint(7, 24)
        sy = rng.randint(30, 33)
        set_px(img, sx, sy, stone[4] if sx < 16 else stone[3])

    # Cast shadow of stork onto plinth top plane (shifted bottom-right)
    for sx, sy, sidx in [
        (16, 31, 2), (17, 31, 1), (18, 31, 1), (19, 31, 2), (20, 31, 2), (21, 31, 3),
        (15, 32, 2), (16, 32, 1), (17, 32, 1), (18, 32, 2), (19, 32, 2), (20, 32, 3), (22, 32, 3),
        (16, 33, 3), (17, 33, 2), (18, 33, 3),
    ]:
        set_px(img, sx, sy, stone[sidx])

    # Front edge highlight separating top plane (y=28..34) from front face (y=35..44)
    for x in range(6, 26):
        if x < 17:
            set_px(img, x, 34, stone[6])
        elif x < 23:
            set_px(img, x, 34, stone[5])
        else:
            set_px(img, x, 34, stone[3])

    # Upper cornice front face (y=35..36)
    for x in range(6, 26):
        if x < 15:
            c35 = stone[4]
        elif x < 22:
            c35 = stone[3]
        else:
            c35 = stone[2]
        set_px(img, x, 35, c35)
        set_px(img, x, 36, stone[1])

    # Main plinth shaft front face (y=37..41, x=6..25)
    draw.rectangle([6, 37, 25, 41], fill=stone[0])
    for y in range(37, 42):
        for x in range(7, 25):
            if x in (7, 8):
                col = stone[4] if x == 7 else stone[3]
            elif x in (23, 24):
                col = stone[2] if x == 23 else stone[1]
            else:
                # Recessed carved panel (x=9..22, y=37..41)
                if y == 37 or x == 9:
                    col = stone[1]
                elif y == 41:
                    col = stone[4] if x < 18 else stone[3]
                elif x == 22:
                    col = stone[3]
                else:
                    col = stone[3] if x < 17 else stone[2]
            set_px(img, x, y, col)

    # Carved temple diamond/plaque relief inside plinth front panel
    for rx, ry, ridx in [
        (15, 38, 5), (16, 38, 4),
        (13, 39, 5), (14, 39, 5), (15, 39, 6), (16, 39, 4), (17, 39, 4), (18, 39, 3),
        (15, 40, 4), (16, 40, 2),
    ]:
        set_px(img, rx, ry, stone[ridx])

    # Stepped base molding (y=42..44, x=4..27)
    draw.rectangle([4, 42, 27, 44], fill=stone[0])
    for x in range(5, 27):
        if x < 8:
            top_c = stone[5]
        elif x < 18:
            top_c = stone[4]
        elif x < 24:
            top_c = stone[3]
        else:
            top_c = stone[2]
        set_px(img, x, 42, top_c)

        if x < 14:
            mid_c = stone[3]
        elif x < 22:
            mid_c = stone[2]
        else:
            mid_c = stone[1]
        set_px(img, x, 43, mid_c)

    # 3. White limestone stork statue
    # Standing leg & sculpted talons on plinth top plane
    foot_pixels = [
        # Outline & pad on plinth top (x=13..19, y=30..32)
        (13, 31, 0), (14, 30, 0), (15, 30, 5), (16, 30, 4), (17, 30, 3), (18, 30, 0), (19, 30, 0),
        (12, 31, 0), (13, 31, 5), (14, 31, 6), (15, 31, 5), (16, 31, 4), (17, 31, 3), (18, 31, 2), (19, 31, 0),
        (13, 32, 0), (14, 32, 0), (15, 32, 4), (16, 32, 0), (17, 32, 0), (18, 32, 0),
    ]
    for fx, fy, fidx in foot_pixels:
        set_px(img, fx, fy, white[fidx])

    # Straight standing leg pillar (x=15..18, y=22..30)
    for y in range(23, 31):
        set_px(img, 15, y, white[0])
        set_px(img, 16, y, white[6] if y == 26 else white[5])
        set_px(img, 17, y, white[3] if y != 26 else white[4])
        set_px(img, 18, y, white[0])

    # Build Layer A: Core torso, plump breast, tail, S-curved neck, and head
    core_mask = [[False] * w for _ in range(h)]
    neck_segs = [
        (12.2, 15.0, 10.6, 12.0, 3.1, 2.3),
        (10.6, 12.0, 10.2, 8.2, 2.3, 2.1),
        (10.2, 8.2, 11.8, 5.4, 2.1, 2.4),
    ]
    tail_seg = (19.5, 20.0, 26.8, 24.2, 3.0, 1.0)

    for y in range(2, 27):
        for x in range(5, 29):
            inside = False
            # Head (3/4 rounded crown at top)
            hx = (x - 12.6) / 3.3
            hy = (y - 4.8) / 2.7
            if hx * hx + hy * hy <= 1.0:
                inside = True
            # Curved neck
            for x0, y0, x1, y1, r0, r1 in neck_segs:
                d, t = dist_to_seg(x, y, x0, y0, x1, y1)
                if d <= r0 + (r1 - r0) * t:
                    inside = True
            # Plump breast & 3/4 ovoid body
            bx = ((x - 14.8) * 0.94 + (y - 18.2) * 0.34) / 6.8
            by = (-(x - 14.8) * 0.34 + (y - 18.2) * 0.94) / 5.1
            if bx * bx + by * by <= 1.0:
                inside = True
            # Forward breast swell
            brx = (x - 11.2) / 3.6
            bry = (y - 17.5) / 4.3
            if brx * brx + bry * bry <= 1.0:
                inside = True
            # Tapered tail
            dt, tt = dist_to_seg(x, y, *tail_seg[:4])
            if dt <= tail_seg[4] + (tail_seg[5] - tail_seg[4]) * tt:
                inside = True

            core_mask[y][x] = inside

    for y in range(2, 27):
        for x in range(5, 29):
            if not core_mask[y][x]:
                continue
            if is_mask_edge(core_mask, x, y, w, h):
                set_px(img, x, y, white[0])
            else:
                # Top-left 3/4 directional limestone shading
                if y <= 7:
                    # Head lighting
                    lx = (x - 11.2) / 3.0
                    ly = (y - 3.6) / 2.5
                    lval = 6.2 - 1.5 * (lx * lx + ly * ly) - 0.35 * max(0.0, x - 12.5)
                elif y <= 13 and x <= 14:
                    # Neck lighting
                    lval = 5.6 - 0.55 * (x - 9.2) - 0.12 * (y - 7.0)
                else:
                    # Breast & lower body + tail lighting
                    lval = 5.8 - 0.23 * (x - 9.0) - 0.26 * (y - 13.0)
                idx = clamp_idx(lval, 6)
                idx = max(1, idx)
                set_px(img, x, y, white[idx])

    # Carved stork eye on head
    set_px(img, 13, 4, white[6])
    set_px(img, 13, 5, white[0])
    set_px(img, 12, 5, white[3])

    # Build Layer B: One knee lifted against its breast (thigh + bent knee + tucked lower leg/talon)
    leg_mask = [[False] * w for _ in range(h)]
    lifted_segs = [
        (13.5, 22.2, 7.2, 18.2, 1.85, 2.05),   # Thigh angled up-left to lifted knee against breast
        (7.2, 18.2, 9.4, 23.8, 1.85, 1.45),    # Lower leg tucked downward from knee
        (9.4, 23.8, 11.2, 25.0, 1.35, 1.05),   # Folded talon tip suspended above plinth
    ]
    for y in range(15, 27):
        for x in range(4, 17):
            for x0, y0, x1, y1, r0, r1 in lifted_segs:
                d, t = dist_to_seg(x, y, x0, y0, x1, y1)
                if d <= r0 + (r1 - r0) * t:
                    leg_mask[y][x] = True

    # Cast crevice shadow onto breast right behind lifted knee
    for y in range(16, 24):
        for x in range(7, 16):
            if core_mask[y][x] and not leg_mask[y][x] and not is_mask_edge(core_mask, x, y, w, h):
                if (x - 1 >= 0 and leg_mask[y][x - 1]) or (y + 1 < h and leg_mask[y + 1][x]):
                    set_px(img, x, y, white[1])

    for y in range(15, 27):
        for x in range(4, 17):
            if not leg_mask[y][x]:
                continue
            if is_mask_edge(leg_mask, x, y, w, h):
                # Outer silhouette uses white[0]; internal seam on upper thigh blends softly at hip
                if x >= 13 and y >= 21 and core_mask[y][x] and not is_mask_edge(core_mask, x, y, w, h):
                    set_px(img, x, y, white[2])
                else:
                    set_px(img, x, y, white[0])
            else:
                # Bright highlight on the lifted knee cap, shaded toward lower tucked ankle
                knee_d = math.hypot(x - 7.3, y - 18.0)
                if knee_d <= 1.8:
                    idx = 6
                elif y <= 20 and x <= 10:
                    idx = 5
                elif y <= 22:
                    idx = 4
                else:
                    idx = 3
                set_px(img, x, y, white[idx])

    # Build Layer C: Folded wing covering mantle & side (3/4 top plane + layered feathers)
    wing_mask = [[False] * w for _ in range(h)]
    wing_segs = [
        (14.8, 15.0, 18.8, 14.8, 3.8, 4.1),
        (18.8, 14.8, 22.8, 18.5, 4.1, 3.1),
        (22.8, 18.5, 26.5, 22.5, 3.1, 1.25),
    ]
    for y in range(10, 26):
        for x in range(11, 29):
            for x0, y0, x1, y1, r0, r1 in wing_segs:
                d, t = dist_to_seg(x, y, x0, y0, x1, y1)
                if d <= r0 + (r1 - r0) * t:
                    wing_mask[y][x] = True

    for y in range(10, 26):
        for x in range(11, 29):
            if not wing_mask[y][x]:
                continue
            if is_mask_edge(wing_mask, x, y, w, h):
                # Internal front-bottom wing tuck uses dark limestone outline/crevice
                if core_mask[y][x] and not is_mask_edge(core_mask, x, y, w, h) and y <= 14 and x <= 15:
                    set_px(img, x, y, white[2])
                else:
                    set_px(img, x, y, white[0])
            else:
                # 3/4 top plane of wing (y=11..14) is bright; layered primary feathers below
                base_l = 6.3 - 0.18 * (x - 13.0) - 0.30 * (y - 12.0)
                # Carved diagonal feather tiers across lower half of folded wing
                tier = (x * 0.45 + y * 0.85)
                if y >= 15 and abs((tier % 2.6) - 1.3) < 0.42:
                    base_l -= 1.5
                idx = max(1, clamp_idx(base_l, 6))
                set_px(img, x, y, white[idx])

    # Build Layer D: Long beak angled diagonally across the folded wing
    bx0, by0 = 14.8, 5.7
    bx1, by1 = 24.8, 16.7
    beak_mask = [[False] * w for _ in range(h)]
    beak_t = [[0.0] * w for _ in range(h)]
    beak_d = [[99.0] * w for _ in range(h)]

    for y in range(4, 19):
        for x in range(13, 27):
            d, t = dist_to_seg(x, y, bx0, by0, bx1, by1)
            rad = 1.65 * (1.0 - 0.65 * t)
            if d <= rad:
                beak_mask[y][x] = True
                beak_t[y][x] = t
                beak_d[y][x] = d

    # Cast crisp shadow of the angled beak onto the folded wing directly beneath it
    for y in range(9, 19):
        for x in range(14, 27):
            if wing_mask[y][x] and not beak_mask[y][x] and not is_mask_edge(wing_mask, x, y, w, h):
                if (y - 1 >= 0 and beak_mask[y - 1][x]) or (x + 1 < w and y - 1 >= 0 and beak_mask[y - 1][x + 1]):
                    set_px(img, x, y, white[1])

    for y in range(4, 19):
        for x in range(13, 27):
            if not beak_mask[y][x]:
                continue
            t = beak_t[y][x]
            # Signed perpendicular offset from beak centerline (negative = top-right ridge, positive = bottom-left)
            nx = (by1 - by0) / math.hypot(bx1 - bx0, by1 - by0)
            ny = -(bx1 - bx0) / math.hypot(bx1 - bx0, by1 - by0)
            side = (x - (bx0 + t * (bx1 - bx0))) * nx + (y - (by0 + t * (by1 - by0))) * ny

            if is_mask_edge(beak_mask, x, y, w, h):
                if t < 0.12 and core_mask[y][x] and not is_mask_edge(core_mask, x, y, w, h):
                    set_px(img, x, y, white[4])
                else:
                    set_px(img, x, y, white[0])
            else:
                if side >= -0.15:
                    set_px(img, x, y, white[6] if t < 0.65 else white[5])
                else:
                    set_px(img, x, y, white[4] if t < 0.5 else white[3])

    # Crisp pointed beak tip pixel & continuous bright top ridge across the wing
    for px, py, pidx in [
        (16, 7, 6), (17, 8, 6), (18, 9, 6), (19, 10, 6),
        (20, 11, 6), (21, 12, 5), (22, 13, 5), (23, 14, 4), (24, 15, 3), (25, 16, 0),
    ]:
        set_px(img, px, py, white[pidx])
    # Ensure dark outline around the sharp tip
    for ox, oy in [(24, 16), (25, 15), (25, 16)]:
        set_px(img, ox, oy, white[0])

    return img


def draw_petal_handbell():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = random.Random(202)

    cha = PAL["cha"]
    blue = PAL["blue"]
    navy = PAL["navy"]
    ink = PAL["ink"]

    # 1. Ground contact shadow
    for y in range(22, 31):
        for x in range(2, 30):
            dx = (x - 15.8) / 12.4
            dy = (y - 26.2) / 4.1
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                set_px(img, x, y, ink[0] if d2 < 0.62 else navy[0])

    # 2. Blue lacquer foot (broad turned circular stand beneath the bell)
    foot_mask = [[False] * w for _ in range(h)]
    cx, cy_foot = 15.5, 22.0
    rx_foot, ry_foot = 11.8, 4.9
    foot_thick = 3.2

    for y in range(16, 30):
        for x in range(3, 29):
            dx = (x - cx) / rx_foot
            if abs(dx) <= 1.0:
                half_y = ry_foot * math.sqrt(max(0.0, 1.0 - dx * dx))
                y_top = cy_foot - half_y
                # Molded double-stepped lacquer foot profile at bottom
                step_bulge = 0.45 * math.cos(dx * math.pi * 0.5)
                y_bot = cy_foot + half_y + foot_thick + step_bulge
                if y_top <= y <= y_bot:
                    foot_mask[y][x] = True

    for y in range(16, 30):
        for x in range(3, 29):
            if not foot_mask[y][x]:
                continue
            if is_mask_edge(foot_mask, x, y, w, h):
                set_px(img, x, y, blue[0])
            else:
                dx = (x - cx) / rx_foot
                half_y = ry_foot * math.sqrt(max(0.0, 1.0 - dx * dx))
                y_front_lip = cy_foot + half_y
                if y <= y_front_lip:
                    # Top seating surface of lacquer stand (mostly shaded under bell)
                    idx = 3 if (x < 13 and y < 22) else (2 if x < 19 else 1)
                else:
                    # Glossy curved front wall of blue lacquer foot
                    v = (y - y_front_lip) / (foot_thick + 0.5)
                    # High-gloss lacquer shading: bright streak on front-left curve
                    horiz = -dx  # +1 on left, -1 on right
                    shine = 3.1 + 1.6 * horiz - 1.4 * abs(v - 0.42)
                    if 0.22 <= horiz <= 0.68 and 0.25 <= v <= 0.62:
                        shine += 1.2
                    idx = max(1, clamp_idx(shine, 5))
                set_px(img, x, y, blue[idx])

    # 3. Broad bronze bell sitting rim-down with FIVE flared petal points
    # Sample dense 3D parametric bell surface from rim (t=0) up to crown center (t=1)
    bell_mask = [[False] * w for _ in range(h)]
    bell_t = [[-1.0] * w for _ in range(h)]
    bell_phi = [[0.0] * w for _ in range(h)]
    bell_z = [[-999.0] * w for _ in range(h)]

    steps_t = 160
    steps_p = 360
    tilt_aspect = 0.52

    for it in range(steps_t + 1):
        t = it / steps_t  # 0 = flared petal rim, 1 = center of crown top plane
        for ip in range(steps_p):
            phi = (2.0 * math.pi * ip) / steps_p
            # Five flared petal points at phi = 90° (front), 162° (front-left),
            # 234° (back-left), 306° (back-right), 18° (front-right)
            wave = 0.5 * (1.0 + math.cos(5.0 * (phi - math.pi * 0.5)))
            petal = wave ** 1.35

            if t >= 0.72:
                # Flat-ish 3/4 circular crown top plane (t in 0.72..1.0)
                u = (1.0 - t) / 0.28
                rad = 5.6 * u
                height = 10.6 + 0.5 * (1.0 - u * u)
            elif t >= 0.34:
                # Broad rounded bronze bell dome (t in 0.34..0.72)
                u = (0.72 - t) / 0.38  # 0 at crown shoulder, 1 at waist
                rad = 5.6 + 2.3 * math.sin(u * math.pi * 0.5) + 0.35 * petal * (u ** 2)
                height = 10.6 - 5.4 * (u ** 1.15)
            else:
                # Flared 5-petal skirt (t in 0.0..0.34)
                u = (0.34 - t) / 0.34  # 0 at waist, 1 at rim
                flare = (u ** 1.25)
                # Back-left (234°) and back-right (306°) flare slightly wider so all 5 points project boldly
                side_boost = 1.08 if math.sin(phi) < -0.2 else 1.0
                r_arch = 7.9 + 0.6 * flare
                r_tip = 7.9 + 6.1 * flare * side_boost
                rad = r_arch + (r_tip - r_arch) * petal
                # Petal points dip down onto foot; arches between petals curve gracefully up
                arch_lift = 1.35 * (1.0 - petal) * flare
                tip_dip = 1.15 * petal * flare
                height = 5.2 - 4.5 * u + arch_lift - tip_dip

            X = rad * math.cos(phi)
            Z = rad * math.sin(phi)
            sx = int(round(cx + X))
            sy = int(round(20.6 - height + Z * tilt_aspect))
            depth = Z + 0.25 * height  # front/top priority z-buffer

            if 0 <= sx < w and 0 <= sy < h:
                bell_mask[sy][sx] = True
                if depth > bell_z[sy][sx]:
                    bell_z[sy][sx] = depth
                    bell_t[sy][sx] = t
                    bell_phi[sy][sx] = phi

    # Close any 1px raster pinhole inside the bell interior
    for y in range(6, 26):
        for x in range(2, 30):
            if not bell_mask[y][x]:
                nbrs = [
                    (nx, ny)
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                    if 0 <= nx < w and 0 <= ny < h and bell_mask[ny][nx]
                ]
                if len(nbrs) >= 3:
                    bell_mask[y][x] = True
                    nx, ny = nbrs[0]
                    bell_t[y][x] = bell_t[ny][nx]
                    bell_phi[y][x] = bell_phi[ny][nx]

    # Cast dark contact shadow onto the blue lacquer foot directly beneath the bell skirt
    for y in range(18, 28):
        for x in range(4, 28):
            if foot_mask[y][x] and not bell_mask[y][x] and not is_mask_edge(foot_mask, x, y, w, h):
                if (y - 1 >= 0 and bell_mask[y - 1][x]) or (y - 2 >= 0 and bell_mask[y - 2][x] and y <= 24):
                    set_px(img, x, y, blue[1] if x < 14 else blue[0])

    # Shade the bronze bell body, 5 petal ribs, and crown top plane
    for y in range(6, 27):
        for x in range(1, 31):
            if not bell_mask[y][x]:
                continue
            if is_mask_edge(bell_mask, x, y, w, h):
                set_px(img, x, y, cha[0])
                continue

            t = bell_t[y][x]
            phi = bell_phi[y][x]
            nx = math.cos(phi)
            nz = math.sin(phi)

            if t >= 0.72:
                # Crown top plane (clearly visible top plane ~35% of bell height)
                u = (1.0 - t) / 0.28
                # Top-left directional light + concentric engraved bronze crown ring
                light = 5.8 - 1.1 * nx - 0.7 * nz
                if 0.68 <= u <= 0.86:
                    light -= 1.8  # engraved ring groove
                elif u > 0.86:
                    light += 0.7  # raised crown shoulder lip
            else:
                # Dome & 5-petal flared skirt
                # Light from top-left: azimuth ~ 215° -> (-0.82, -0.57) in (X, Z) + strong top component
                horiz_dot = -0.78 * nx - 0.35 * nz
                top_slope = 0.45 if t < 0.34 else 0.30
                light = 4.2 + 2.3 * horiz_dot + 1.4 * top_slope

                # Subtle raised ridge along each of the 5 petal centerlines
                ridge = math.cos(5.0 * (phi - math.pi * 0.5))
                if t < 0.58 and ridge > 0.82:
                    light += 0.85

                # Decorative horizontal bronze molding band around upper waist
                if 0.56 <= t <= 0.63:
                    light -= 1.1
                elif 0.50 <= t < 0.56:
                    light += 0.6

                # Bright beveled catch-light along the flared petal rim edge
                if t < 0.11 and nx < 0.45:
                    light += 1.0

                # Metallic bronze specular highlight on upper-left dome
                if 0.38 <= t <= 0.68 and -0.88 <= nx <= -0.35 and nz > -0.25:
                    light += 1.1

            # Subtle antique bronze grain
            if rng.random() < 0.08:
                light += rng.choice([-0.4, 0.4])

            idx = max(1, clamp_idx(light, 7))
            set_px(img, x, y, cha[idx])

    # Reinforce crispness of all 5 flared petal tips so every point reads sharply at 1x
    # Back-left (x=4..5, y=13), Back-right (x=26..27, y=13),
    # Front-left (x=2..3, y=20), Front-right (x=28..29, y=20), Front-center (x=15..16, y=25)
    petal_accents = [
        # Back-left flared point
        (4, 13, 0), (5, 12, 0), (5, 13, 6), (6, 13, 7), (5, 14, 0),
        # Back-right flared point
        (27, 13, 0), (26, 12, 0), (26, 13, 4), (25, 13, 5), (26, 14, 0),
        # Front-left flared point
        (2, 20, 0), (3, 19, 0), (3, 20, 7), (4, 20, 6), (3, 21, 0),
        # Front-right flared point
        (29, 20, 0), (28, 19, 0), (28, 20, 4), (27, 20, 5), (28, 21, 0),
        # Front-center flared point
        (15, 25, 0), (16, 25, 0), (14, 24, 0), (17, 24, 0), (15, 24, 6), (16, 24, 5),
    ]
    for px, py, pidx in petal_accents:
        set_px(img, px, py, cha[pidx])

    # 4. Thick cast-bronze loop rising from the bell's crown (x=10..21, y=2..10)
    # Cast shadow of loop onto right side of crown top plane
    for sx, sy in [(18, 9), (19, 9), (20, 9), (19, 10), (20, 10), (15, 9), (16, 9)]:
        if bell_mask[sy][sx] and not is_mask_edge(bell_mask, sx, sy, w, h):
            set_px(img, sx, sy, cha[2])

    loop_outer = [[False] * w for _ in range(h)]
    loop_hole = [[False] * w for _ in range(h)]

    for y in range(2, 11):
        for x in range(10, 22):
            # Thick outer arch
            dx = (x - 15.5) / 5.7
            dy = (y - 6.5) / 4.6
            if y <= 6:
                in_out = (dx * dx + dy * dy <= 1.0)
            else:
                in_out = (abs(x - 15.5) <= 5.5 and y <= 10)
            # Inner aperture hole (4x4 opening)
            in_hole = (14 <= x <= 17 and 5 <= y <= 8)
            if in_hole:
                loop_hole[y][x] = True
            if in_out and not in_hole:
                loop_outer[y][x] = True

    # Clear transparent sky inside upper loop aperture above the bell's back rim
    for y in range(5, 9):
        for x in range(14, 18):
            if loop_hole[y][x]:
                if not bell_mask[y][x]:
                    set_px(img, x, y, (0, 0, 0, 0))
                else:
                    # Visible bell crown top surface seen through lower part of loop hole
                    set_px(img, x, y, cha[3] if x <= 15 else cha[2])

    for y in range(2, 11):
        for x in range(10, 22):
            if not loop_outer[y][x]:
                continue
            if is_mask_edge(loop_outer, x, y, w, h):
                # Smoothly anchor base of loop legs into crown collar
                if y == 10 and x in (11, 12, 19, 20):
                    set_px(img, x, y, cha[1] if x > 15 else cha[3])
                else:
                    set_px(img, x, y, cha[0])
            else:
                # Thick metallic arch shading (top-left bright gold-bronze, right leg dark bronze)
                if y <= 4:
                    idx = 7 if x <= 15 else (6 if x <= 17 else 5)
                elif x <= 13:
                    idx = 7 if (x == 11 and y <= 7) else 6
                else:
                    idx = 4 if (x == 18 and y <= 7) else 2
                set_px(img, x, y, cha[idx])

    return img


def draw_pilgrim_hat_font():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = random.Random(303)

    stone = PAL["stone"]
    cha = PAL["cha"]
    blue = PAL["blue"]
    glass = PAL["glass"]
    pave = PAL["pavement"]
    ink = PAL["ink"]

    cx = 15.5

    # 1. Ground contact shadow under short stone foot
    for y in range(25, 31):
        for x in range(6, 26):
            dx = (x - 15.8) / 8.8
            dy = (y - 27.8) / 2.7
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                set_px(img, x, y, ink[0] if d2 < 0.58 else pave[0])

    # 2. Short stone foot (x=9..22, y=20..29 — much narrower than 30px bronze brim)
    foot_mask = [[False] * w for _ in range(h)]
    rx_foot = 6.6
    for y in range(20, 30):
        for x in range(9, 23):
            dx = (x - cx) / rx_foot
            if abs(dx) <= 1.0:
                # Stepped lower ring (y>=25) slightly wider than upper neck
                eff_rx = 6.6 if y >= 25 else 5.8
                if abs(x - cx) <= eff_rx:
                    curve = 2.0 * math.sqrt(max(0.0, 1.0 - ((x - cx) / eff_rx) ** 2))
                    if y <= 27.0 + curve:
                        foot_mask[y][x] = True

    for y in range(20, 30):
        for x in range(9, 23):
            if not foot_mask[y][x]:
                continue
            if is_mask_edge(foot_mask, x, y, w, h):
                set_px(img, x, y, stone[0])
            else:
                dx = (x - cx) / rx_foot
                # Deep cast shadow directly beneath the overhanging inverted bronze hat
                if y <= 24:
                    idx = 2 if dx < -0.2 else 1
                elif y == 25:
                    # Top bevel of the stone foot's base ring catching light on left
                    idx = 5 if dx < -0.15 else (4 if dx < 0.35 else 2)
                else:
                    # Carved front facets of short stone foot
                    val = 3.8 - 1.9 * dx
                    if rng.random() < 0.12:
                        val += rng.choice([-0.5, 0.5])
                    idx = max(1, clamp_idx(val, 5))
                set_px(img, x, y, stone[idx])

    # 3. Broad inverted bronze pilgrim hat with upturned brim projecting beyond stone foot
    # Spans x=1..30 (30px wide, projecting 8px beyond the 14px stone foot on each side!)
    hat_mask = [[False] * w for _ in range(h)]
    hat_zone = [[""] * w for _ in range(h)]  # "interior", "rim_front", "exterior"

    rx_hat = 14.5
    ry_open = 5.7
    cy_open = 10.6

    for x in range(1, 31):
        u = (x - cx) / rx_hat
        if abs(u) > 1.0:
            continue
        # Upturned saddle warp: left and right brim wings sweep gracefully upward
        warp = -1.35 * (u * u)
        half_y = ry_open * math.sqrt(max(0.0, 1.0 - u * u))
        y_back = cy_open + warp - half_y
        y_front = cy_open + warp + half_y
        # Sweeping inverted conical-bowl underside down into the stone foot at center
        y_under = 23.6 - 14.1 * (abs(u) ** 1.38)

        y_min = int(round(y_back))
        y_f = int(round(y_front))
        y_max = max(y_f, int(round(y_under)))

        for y in range(y_min, y_max + 1):
            if 0 <= y < h:
                hat_mask[y][x] = True
                if y < y_f:
                    hat_zone[y][x] = "interior"
                elif y == y_f:
                    hat_zone[y][x] = "rim_front"
                else:
                    hat_zone[y][x] = "exterior"

    for y in range(3, 25):
        for x in range(1, 31):
            if not hat_mask[y][x]:
                continue
            if is_mask_edge(hat_mask, x, y, w, h):
                set_px(img, x, y, cha[0])
                continue

            u = (x - cx) / rx_hat
            zone = hat_zone[y][x]

            if zone == "rim_front":
                # Rolled upturned front bronze rim catching crisp top-left light
                val = 6.7 - 2.2 * max(0.0, u + 0.15)
                if u < -0.1:
                    val = 7.0
                idx = max(2, clamp_idx(val, 7))
                set_px(img, x, y, cha[idx])

            elif zone == "interior":
                # Concave upturned interior top plane (~44% of total font height)
                dy_open = (y - (cy_open - 1.35 * u * u)) / ry_open
                phi = math.atan2(dy_open, u)
                r_norm = math.hypot(u, dy_open)

                # Rolled back rim inner highlight bevel
                if y - 1 >= 0 and not hat_mask[y - 1][x]:
                    idx = 6 if u < 0.25 else 5
                    set_px(img, x, y, cha[idx])
                    continue

                # Concave dish lighting: inner top-left wall faces away from top-left light (darker),
                # while broad inner bottom-right / right upturned slope faces directly into light (bright)!
                concave_dot = 0.65 * u + 0.45 * dy_open
                val = 4.6 + 2.3 * concave_dot

                # Radial woven/pleated pilgrim-hat ribs (12 spokes)
                spoke = math.cos(12.0 * phi)
                if r_norm > 0.45:
                    if spoke > 0.72:
                        val += 0.75
                    elif spoke < -0.78:
                        val -= 0.65

                # Concentric stitched bronze binding ring mid-brim
                if 0.72 <= r_norm <= 0.80:
                    val -= 0.9

                idx = max(1, clamp_idx(val, 7))
                set_px(img, x, y, cha[idx])

            else:
                # Convex exterior underside of upturned brim & inverted crown
                warp = -1.35 * (u * u)
                half_y = ry_open * math.sqrt(max(0.0, 1.0 - u * u))
                y_f = int(round(cy_open + warp + half_y))

                # Crisp dark under-lip crease right below the rolled upturned front rim
                if y == y_f + 1:
                    idx = 2 if u < 0.0 else 1
                else:
                    # Convex lighting: lit on front-left bulge, deep bronze shadow on right
                    val = 4.4 - 2.6 * u - 0.18 * (y - y_f)
                    # Continue subtle radial pilgrim-hat ribs on exterior underside
                    phi_ext = math.atan2(1.0, u * 1.4)
                    if math.cos(12.0 * phi_ext) > 0.72:
                        val += 0.65
                    idx = max(1, clamp_idx(val, 6))
                set_px(img, x, y, cha[idx])

    # 4. Recessed bronze crown collar socket in center of upturned brim
    for y in range(6, 16):
        for x in range(7, 25):
            dx = (x - cx) / 8.2
            dy = (y - 10.5) / 4.2
            d2 = dx * dx + dy * dy
            if 0.78 <= d2 <= 1.05 and hat_mask[y][x] and not is_mask_edge(hat_mask, x, y, w, h):
                set_px(img, x, y, cha[1] if dx < 0.2 else cha[0])

    # 5. Blue water bowl sitting in the crown of the inverted pilgrim hat
    bowl_mask = [[False] * w for _ in range(h)]
    rx_bowl, ry_bowl = 7.4, 3.6
    cy_bowl = 9.9
    bowl_wall_h = 1.9

    for y in range(5, 16):
        for x in range(8, 24):
            dx = (x - cx) / rx_bowl
            if abs(dx) <= 1.0:
                half_y = ry_bowl * math.sqrt(max(0.0, 1.0 - dx * dx))
                if cy_bowl - half_y <= y <= cy_bowl + half_y + bowl_wall_h:
                    bowl_mask[y][x] = True

    for y in range(5, 16):
        for x in range(8, 24):
            if not bowl_mask[y][x]:
                continue
            if is_mask_edge(bowl_mask, x, y, w, h):
                set_px(img, x, y, blue[0])
                continue

            dx = (x - cx) / rx_bowl
            dy_top = (y - cy_bowl) / ry_bowl
            r_top = math.hypot(dx, dy_top)
            half_y = ry_bowl * math.sqrt(max(0.0, 1.0 - dx * dx))
            y_rim_front = cy_bowl + half_y

            if y > y_rim_front + 0.25:
                # Exterior curved front wall of the blue bowl rising out of the bronze crown
                val = 3.6 - 2.0 * dx
                idx = max(1, clamp_idx(val, 5))
                set_px(img, x, y, blue[idx])
            elif r_top >= 0.76:
                # Glazed blue top rim of the bowl
                val = 4.6 - 1.4 * max(0.0, dx + 0.2) - 0.5 * max(0.0, -dy_top)
                if dx < 0.0 and dy_top > -0.2:
                    val = 5.0
                idx = max(2, clamp_idx(val, 5))
                set_px(img, x, y, blue[idx])
            else:
                # Shimmering blue water filling the bowl (glass blue-cyan water ramp)
                # Deeper shadow under top-left inner rim, luminous blue-cyan toward bottom-right
                w_dot = 0.55 * dx + 0.65 * dy_top
                w_val = 3.4 + 2.2 * w_dot
                w_idx = max(1, clamp_idx(w_val, 5))
                set_px(img, x, y, glass[w_idx])

    # Crisp concentric water ripple & bright surface glints inside the blue water bowl
    water_details = [
        (12, 9, glass[5]), (13, 9, glass[6]), (14, 9, glass[6]), (15, 8, glass[5]),
        (16, 8, glass[4]), (18, 9, glass[5]),
        (12, 10, glass[4]), (17, 11, glass[6]), (18, 11, glass[5]), (16, 11, glass[5]),
        (14, 11, glass[4]), (15, 11, glass[5]),
    ]
    for wx, wy, wcol in water_details:
        set_px(img, wx, wy, wcol)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    random.seed(42)

    sprites = [
        ("fa-temple-stork-statue", (32, 48), draw_stork_statue()),
        ("fa-temple-petal-handbell", (32, 32), draw_petal_handbell()),
        ("fa-temple-pilgrim-hat-font", (32, 32), draw_pilgrim_hat_font()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()