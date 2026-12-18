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


PAL = {name: [hex_to_rgba(c) for c in ramp] for name, ramp in PALETTE_HEX.items()}
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def make_mask(w, h):
    return [[False] * w for _ in range(h)]


def is_border(mask, x, y, w, h):
    if not mask[y][x]:
        return False
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def dist_to_seg(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    l2 = vx * vx + vy * vy
    if l2 <= 1e-9:
        return math.hypot(px - ax, py - ay), 0.0
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    proj_x = ax + t * vx
    proj_y = ay + t * vy
    return math.hypot(px - proj_x, py - proj_y), t


def put(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def put_bg(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h and px[x, y][3] == 0:
        px[x, y] = color


def draw_sunflower_banjo():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    asphalt = PAL["asphalt"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]

    # 1. Soft opaque contact shadow on floor
    for y in range(40, 47):
        for x in range(3, 29):
            d = ((x - 15.5) / 12.2) ** 2 + ((y - 43.2) / 3.1) ** 2
            if d <= 0.62:
                put_bg(px, w, h, x, y, asphalt[0])
            elif d <= 1.0:
                put_bg(px, w, h, x, y, asphalt[1])

    # 2. Forked floor stand (3/4 floor base + rear spine post + upper Y-fork back)
    base_top = make_mask(w, h)
    for y in range(37, 44):
        for x in range(4, 28):
            outer = ((x - 15.5) / 11.4) ** 2 + ((y - 40.0) / 3.2) ** 2 <= 1.0
            notch = ((x - 15.5) / 4.2) ** 2 + ((y - 42.6) / 1.9) ** 2 < 1.0
            if outer and not notch:
                base_top[y][x] = True

    base_full = make_mask(w, h)
    for y in range(h):
        for x in range(w):
            if base_top[y][x] or (y >= 1 and base_top[y - 1][x]) or (y >= 2 and base_top[y - 2][x]):
                base_full[y][x] = True

    # Rear stand stem & Y-fork collar behind neck
    fork_back = make_mask(w, h)
    for y in range(10, 39):
        for x in range(7, 25):
            if 15 <= y <= 38 and 14 <= x <= 17:
                fork_back[y][x] = True
            d_l, _ = dist_to_seg(x, y, 15.0, 16.5, 9.5, 11.8)
            d_r, _ = dist_to_seg(x, y, 16.0, 16.5, 21.5, 11.8)
            if d_l <= 2.1 or d_r <= 2.1:
                fork_back[y][x] = True

    for y in range(h):
        for x in range(w):
            if base_full[y][x]:
                if is_border(base_full, x, y, w, h):
                    put(px, w, h, x, y, cedar[0])
                elif base_top[y][x]:
                    # 3/4 top surface of floor stand base
                    if x + y < 53:
                        put(px, w, h, x, y, cedar[6] if y <= 38 else cedar[5])
                    elif x < 19:
                        put(px, w, h, x, y, cedar[4])
                    else:
                        put(px, w, h, x, y, cedar[3])
                else:
                    # Front vertical face of floor stand base
                    put(px, w, h, x, y, cedar[2] if x < 16 else cedar[1])

    for y in range(h):
        for x in range(w):
            if fork_back[y][x]:
                if is_border(fork_back, x, y, w, h):
                    put(px, w, h, x, y, cedar[0])
                else:
                    if y <= 13:
                        put(px, w, h, x, y, cedar[5] if x < 16 else cedar[4])
                    else:
                        put(px, w, h, x, y, cedar[3] if x < 16 else cedar[2])

    # 3. Banjo resonator 3/4 depth shell peeking under bottom-right of sunflower
    pot_shell = make_mask(w, h)
    for y in range(21, 42):
        for x in range(6, 27):
            if ((x - 16.5) / 9.2) ** 2 + ((y - 31.2) / 8.5) ** 2 <= 1.0:
                pot_shell[y][x] = True
    for y in range(h):
        for x in range(w):
            if pot_shell[y][x]:
                if is_border(pot_shell, x, y, w, h):
                    put(px, w, h, x, y, darkwood[0])
                else:
                    put(px, w, h, x, y, darkwood[2] if x + y < 50 else darkwood[1])

    # 4. Gold sunflower petals (back interstitial ring + front main ring)
    cx, cy = 15.5, 29.5
    foreshorten = 0.88

    def draw_petal_ring(n_petals, phase_deg, r_start, r_tip, half_w_max, is_front):
        ring_mask = make_mask(w, h)
        petal_owner = [[-1] * w for _ in range(h)]
        petal_across = [[0.0] * w for _ in range(h)]
        petal_s = [[0.0] * w for _ in range(h)]

        for k in range(n_petals):
            ang = math.radians(k * (360.0 / n_petals) + phase_deg)
            ca, sa = math.cos(ang), math.sin(ang)
            for y in range(16, 43):
                for x in range(1, 31):
                    dx = x - cx
                    dy = (y - cy) / foreshorten
                    along = dx * ca + dy * sa
                    across = -dx * sa + dy * ca
                    if r_start <= along <= r_tip:
                        s = (along - r_start) / (r_tip - r_start)
                        if s < 0.4:
                            hw = half_w_max * (0.78 + 0.22 * (s / 0.4))
                        else:
                            t = (s - 0.4) / 0.6
                            hw = half_w_max * (1.0 - 0.78 * (t ** 1.65))
                        if abs(across) <= hw:
                            ring_mask[y][x] = True
                            petal_owner[y][x] = k
                            petal_across[y][x] = across / max(0.5, hw)
                            petal_s[y][x] = s

        for y in range(16, 43):
            for x in range(1, 31):
                if not ring_mask[y][x]:
                    continue
                k = petal_owner[y][x]
                ang = math.radians(k * (360.0 / n_petals) + phase_deg)
                # Top-left directional light (-0.68, -0.73)
                dir_light = -0.68 * math.cos(ang) - 0.73 * math.sin(ang)
                ac = petal_across[y][x]
                s = petal_s[y][x]

                if is_border(ring_mask, x, y, w, h):
                    put(px, w, h, x, y, yellow[0])
                    continue

                # Check neighbor petal seam for crisp separation without heavy dark muddiness inside
                seam = False
                for nx, ny in ((x + 1, y), (x, y + 1)):
                    if 0 <= nx < w and 0 <= ny < h and ring_mask[ny][nx]:
                        if petal_owner[ny][nx] != k:
                            seam = True
                            break

                if not is_front:
                    idx = 3 if dir_light > 0.2 else (2 if dir_light > -0.35 else 1)
                    put(px, w, h, x, y, yellow[idx])
                else:
                    if seam and s > 0.25:
                        put(px, w, h, x, y, yellow[1] if dir_light < 0.1 else yellow[2])
                    else:
                        # 3D petal volume + top-left lighting
                        val = 3.2 + 1.25 * dir_light - 0.55 * abs(ac) + 0.25 * s
                        if abs(ac) < 0.22 and 0.2 < s < 0.75:
                            val -= 0.35  # subtle petal mid-crease
                        idx = max(1, min(5, int(round(val))))
                        put(px, w, h, x, y, yellow[idx])

    draw_petal_ring(12, 0.0, 5.2, 12.3, 2.35, False)
    draw_petal_ring(12, 15.0, 5.4, 13.4, 2.65, True)

    # 5. Lower wooden stand cradle blocks holding bottom rim of banjo
    for side_x in (9, 21):
        for y in range(39, 43):
            for x in range(side_x, side_x + 3):
                if x == side_x or x == side_x + 2 or y == 39 or y == 42:
                    put(px, w, h, x, y, cedar[0])
                else:
                    put(px, w, h, x, y, cedar[5] if y == 40 else cedar[3])
        put(px, w, h, side_x + 1, 39, cedar[6] if side_x < 15 else cedar[5])

    # 6. Dark round sunflower body (seed disc) in 3/4 view
    disc_mask = make_mask(w, h)
    for y in range(22, 38):
        for x in range(7, 25):
            if ((x - cx) / 7.4) ** 2 + ((y - cy) / 6.6) ** 2 <= 1.0:
                disc_mask[y][x] = True

    for y in range(22, 38):
        for x in range(7, 25):
            if not disc_mask[y][x]:
                continue
            if is_border(disc_mask, x, y, w, h):
                put(px, w, h, x, y, darkwood[0])
            else:
                nx = (x - cx) / 7.4
                ny = (y - cy) / 6.6
                r2 = nx * nx + ny * ny
                light = -0.65 * nx - 0.75 * ny
                # Raised outer rim bevel + domed stippled sunflower seed center
                if r2 > 0.66:
                    idx = 4 if light > 0.25 else (3 if light > -0.2 else 1)
                else:
                    stipple = ((x + y) % 2 == 0)
                    if light > 0.28:
                        idx = 4 if stipple else 3
                    elif light > -0.22:
                        idx = 3 if stipple else 2
                    else:
                        idx = 2 if stipple else 1
                put(px, w, h, x, y, darkwood[idx])

    # 7. Thick twig neck & gnarled headstock (3/4 top plane + right bark side)
    neck_mask = make_mask(w, h)
    for y in range(2, 25):
        for x in range(9, 21):
            # Main thick twig shaft
            if 8 <= y <= 23 and 13 <= x <= 18:
                neck_mask[y][x] = True
            # Slight organic bark knot bulge
            if 15 <= y <= 17 and x == 18:
                neck_mask[y][x] = True
            # Rounded heel joining sunflower body
            if y == 24 and 14 <= x <= 17:
                neck_mask[y][x] = True
            # Gnarled bent-twig headstock curving slightly top-left
            d_head, _ = dist_to_seg(x, y, 15.3, 8.5, 13.5, 2.8)
            if d_head <= 2.6 and y >= 2:
                neck_mask[y][x] = True
            # Small cut side-twig offshoot at headstock
            d_stub, _ = dist_to_seg(x, y, 15.2, 5.2, 18.2, 3.5)
            if d_stub <= 1.35:
                neck_mask[y][x] = True

    # Tuning pegs (pale wooden pegs sticking out of headstock)
    pegs = [(9, 4), (10, 4), (10, 7), (11, 7), (18, 6), (19, 6), (18, 8), (19, 8)]
    for px_x, px_y in pegs:
        put(px, w, h, px_x, px_y, cream[0])
    put(px, w, h, 9, 3, cream[0])
    put(px, w, h, 10, 3, cream[5])
    put(px, w, h, 10, 6, cream[5])
    put(px, w, h, 19, 5, cream[4])
    put(px, w, h, 19, 7, cream[3])
    for px_x, px_y in ((9, 5), (10, 8), (19, 9)):
        put(px, w, h, px_x, px_y, cream[0])

    for y in range(2, 25):
        for x in range(9, 21):
            if not neck_mask[y][x]:
                continue
            if is_border(neck_mask, x, y, w, h):
                put(px, w, h, x, y, wood[0])
            else:
                # 3/4 cut twig end top plane at top of headstock
                if y == 3 and 12 <= x <= 15:
                    put(px, w, h, x, y, wood[6] if x <= 13 else wood[5])
                elif x <= 14:
                    put(px, w, h, x, y, wood[5] if (y % 4 != 0) else wood[6])
                elif x <= 16:
                    put(px, w, h, x, y, wood[4] if y < 19 else wood[3])
                else:
                    # Shaded right cylindrical thickness of thick twig
                    put(px, w, h, x, y, wood[2] if x == 17 else wood[1])

    # 8. Front prongs of forked floor stand wrapping forward around twig neck
    for side in ("left", "right"):
        prong = make_mask(w, h)
        for y in range(10, 16):
            for x in range(7, 24):
                if side == "left":
                    d, _ = dist_to_seg(x, y, 12.0, 13.8, 9.2, 11.2)
                else:
                    d, _ = dist_to_seg(x, y, 19.0, 13.8, 21.8, 11.2)
                if d <= 1.85:
                    prong[y][x] = True
        for y in range(10, 16):
            for x in range(7, 24):
                if not prong[y][x]:
                    continue
                if is_border(prong, x, y, w, h):
                    put(px, w, h, x, y, cedar[0])
                else:
                    if y <= 12:
                        put(px, w, h, x, y, cedar[6] if side == "left" else cedar[5])
                    else:
                        put(px, w, h, x, y, cedar[3] if side == "left" else cedar[2])

    # 9. Pale nut, strings, pale bridge (framed by gold petals), and tailpiece
    # Nut at y=8
    for x in range(14, 18):
        put(px, w, h, x, 8, cream[5] if x <= 15 else cream[3])

    # Tailpiece at bottom of dark seed disc
    for x in range(14, 18):
        put(px, w, h, x, 35, cream[4] if x <= 15 else cream[2])
        put(px, w, h, x, 36, cream[0])

    # Strings running down thick twig neck and over dark seed disc
    for y in range(9, 35):
        c_left = cream[4] if y < 23 else cream[5]
        c_right = cream[3] if y < 23 else cream[4]
        put(px, w, h, 14, y, c_left)
        put(px, w, h, 16, y, c_right)

    # Pale bridge in 3/4 view (bright top plane + arched front face)
    for x in range(11, 21):
        if x in (11, 20):
            put(px, w, h, x, 31, cream[0])
            put(px, w, h, x, 32, cream[0])
            put(px, w, h, x, 33, cream[0])
        else:
            # Top edge of pale bridge
            put(px, w, h, x, 31, cream[6] if x <= 16 else cream[5])
            # Front face of pale bridge
            put(px, w, h, x, 32, cream[4] if x <= 15 else cream[3])
            # Arched bridge feet leaving dark cutouts underneath
            if x in (12, 15, 16, 19):
                put(px, w, h, x, 33, cream[2] if x < 17 else cream[1])
            else:
                put(px, w, h, x, 33, darkwood[0])
    put(px, w, h, 11, 30, cream[0])
    put(px, w, h, 20, 30, cream[0])
    for x in range(12, 20):
        put(px, w, h, x, 30, cream[0])

    return img


def draw_carrot_bolster():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    asphalt = PAL["asphalt"]
    orange = PAL["orange"]
    foliage = PAL["foliage"]

    # Smooth plump profile tapering to one blunt tip resting on the ground
    bounds = {
        9: (4, 11),
        10: (3, 12),
        11: (2, 13),
        12: (2, 13),
        13: (2, 13),
        14: (2, 13),
        15: (2, 13),
        16: (2, 13),
        17: (3, 13),
        18: (3, 13),
        19: (3, 13),
        20: (3, 12),
        21: (4, 12),
        22: (4, 12),
        23: (4, 12),
        24: (5, 12),
        25: (5, 12),
        26: (5, 11),
        27: (6, 11),
        28: (6, 11),
        29: (6, 11),
        30: (7, 10),
    }

    # 1. Opaque contact shadow along the ground under leaves and tapered bolster
    for x in range(3, 11):
        put_bg(px, w, h, x, 14, asphalt[0] if 4 <= x <= 9 else asphalt[1])
    for x, (_, yb) in bounds.items():
        if yb + 1 < h:
            put_bg(px, w, h, x, yb + 1, asphalt[0] if x < 28 else asphalt[1])
        if x in (11, 20, 26) and yb + 1 < h and x - 1 >= 0:
            put_bg(px, w, h, x + 1, yb + 1, asphalt[1])

    # 2. Plump orange carrot bolster body
    bolster_mask = make_mask(w, h)
    for x, (yt, yb) in bounds.items():
        for y in range(yt, yb + 1):
            bolster_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not bolster_mask[y][x]:
                continue
            if is_border(bolster_mask, x, y, w, h):
                put(px, w, h, x, y, orange[0])
                continue

            yt, yb = bounds[x]
            span = max(1.0, float(yb - yt))
            t = (y - yt) / span

            # Wide gathered bolster end face in 3/4 view (x = 10..12)
            if x <= 12:
                if x == 12:
                    idx = 4 if t < 0.45 else (3 if t < 0.72 else 2)
                else:
                    # Gathered pleats converging into seam
                    idx = 2 if abs(y - 7.5) < 1.8 else (3 if t < 0.5 else 1)
                put(px, w, h, x, y, orange[idx])
                continue

            # 3/4 top plane (upper ~38%) + curved shaded front face
            if t <= 0.28 and 13 <= x <= 26:
                idx = 5
            elif t <= 0.43:
                idx = 4
            elif t <= 0.66:
                idx = 3
            elif t <= 0.83:
                idx = 2
            else:
                idx = 1

            # Blunt tip softer rounding
            if x >= 28 and idx == 5:
                idx = 4
            put(px, w, h, x, y, orange[idx])

    # Stitched bolster / carrot creases across top & front planes
    for gy in range(3, 7):
        put(px, w, h, 16, gy, orange[3] if gy <= 4 else orange[2])
        put(px, w, h, 17, gy, orange[5] if gy <= 4 else orange[4])
    for gy in range(8, 12):
        put(px, w, h, 20, gy, orange[1] if gy >= 10 else orange[2])
        put(px, w, h, 21, gy, orange[3] if gy == 8 else orange[2])
    for gy in range(6, 9):
        put(px, w, h, 25, gy, orange[2] if gy >= 7 else orange[3])
        put(px, w, h, 26, gy, orange[4] if gy == 6 else orange[3])

    # Gathered seam dimple at wide end
    put(px, w, h, 11, 7, orange[1])
    put(px, w, h, 11, 8, orange[0])

    # 3. Three broad felt leaves spreading from the wide-end seam
    def draw_felt_leaf(ax, ay, bx, by, rad_tip, rad_mid):
        leaf = make_mask(w, h)
        vein_pts = set()
        for y in range(h):
            for x in range(w):
                d, t = dist_to_seg(x, y, ax, ay, bx, by)
                # Broad rounded felt blade, tapering slightly toward seam root (t -> 1)
                r = rad_tip * (1.0 - t) + rad_mid * math.sin(math.pi * min(1.0, t * 0.85 + 0.15))
                if t > 0.72:
                    r *= 1.0 - 0.38 * ((t - 0.72) / 0.28)
                if d <= r:
                    leaf[y][x] = True
                    if d <= 0.55 and 0.18 <= t <= 0.85:
                        vein_pts.add((x, y))

        for y in range(h):
            for x in range(w):
                if not leaf[y][x]:
                    continue
                if is_border(leaf, x, y, w, h):
                    put(px, w, h, x, y, foliage[0])
                else:
                    # Thick felt 3/4 bottom rim + bright top surface + stitched center vein
                    if y + 1 < h and is_border(leaf, x, y + 1, w, h) and y >= ay:
                        idx = 2 if x < 6 else 1
                    elif (x, y) in vein_pts:
                        idx = 3
                    else:
                        # Lit from top-left
                        vy = y - (ay * 0.5 + by * 0.5)
                        if vy < -0.4:
                            idx = 6 if x <= 6 else 5
                        elif vy < 0.8:
                            idx = 5 if x <= 7 else 4
                        else:
                            idx = 4 if x <= 5 else 3
                    put(px, w, h, x, y, foliage[idx])

    # Upper broad felt leaf, lower-front broad felt leaf, then overlapping middle broad felt leaf
    draw_felt_leaf(3.8, 3.0, 10.2, 6.6, 1.55, 2.25)
    draw_felt_leaf(3.8, 11.3, 10.2, 8.6, 1.50, 2.15)
    draw_felt_leaf(2.4, 7.3, 10.2, 7.5, 1.65, 2.35)

    return img


def draw_acorn_kettle():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    asphalt = PAL["asphalt"]
    stone = PAL["stone"]
    cedar = PAL["cedar"]
    floorwood = PAL["floorwood"]
    wood = PAL["wood"]
    foliage = PAL["foliage"]

    # 1. Soft opaque contact shadow under the three pebble feet
    for y in range(25, 31):
        for x in range(5, 27):
            d = ((x - 15.5) / 10.6) ** 2 + ((y - 28.0) / 2.6) ** 2
            if d <= 0.60:
                put_bg(px, w, h, x, y, asphalt[0])
            elif d <= 1.0:
                put_bg(px, w, h, x, y, asphalt[1])

    # Helper to draw a plump 3/4 pebble foot
    def draw_pebble(cx, cy, rx, ry, bias):
        pmask = make_mask(w, h)
        for y in range(h):
            for x in range(w):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    pmask[y][x] = True
        for y in range(h):
            for x in range(w):
                if not pmask[y][x]:
                    continue
                if is_border(pmask, x, y, w, h):
                    put(px, w, h, x, y, stone[0])
                else:
                    nx = (x - cx) / rx
                    ny = (y - cy) / ry
                    light = -0.6 * nx - 0.8 * ny + bias
                    if light > 0.45:
                        idx = 6
                    elif light > 0.12:
                        idx = 5
                    elif light > -0.22:
                        idx = 4
                    elif light > -0.52:
                        idx = 3
                    else:
                        idx = 2
                    put(px, w, h, x, y, stone[idx])

    # 2. Three pebble feet arranged in 3/4 tripod around pointed base
    draw_pebble(8.5, 25.5, 2.9, 2.3, 0.1)
    draw_pebble(22.5, 25.5, 2.9, 2.3, -0.1)
    draw_pebble(15.5, 28.0, 3.0, 2.2, 0.0)

    # 3. Thick bent-twig handle on right side
    hmask = make_mask(w, h)
    for y in range(10, 25):
        for x in range(20, 31):
            # Upper twig arm exiting shoulder up-right to elbow knot
            d1, _ = dist_to_seg(x, y, 22.5, 14.2, 28.0, 12.6)
            # Twig stub at elbow knot
            d_stub, _ = dist_to_seg(x, y, 27.8, 12.6, 29.5, 11.5)
            # Bent lower twig descending back into lower body
            d2, _ = dist_to_seg(x, y, 28.2, 12.8, 27.2, 18.8)
            d3, _ = dist_to_seg(x, y, 27.2, 18.8, 21.5, 22.0)
            if d1 <= 1.65 or d_stub <= 1.15 or d2 <= 1.65 or d3 <= 1.65:
                hmask[y][x] = True

    # Ensure crisp open interior loop inside handle
    for y in range(15, 20):
        for x in range(23, 26):
            if y <= 18 or x <= 24:
                hmask[y][x] = False

    for y in range(10, 25):
        for x in range(20, 31):
            if not hmask[y][x]:
                continue
            if is_border(hmask, x, y, w, h):
                put(px, w, h, x, y, cedar[0])
            else:
                # 3/4 top surface on upper twig & elbow, shaded bark below
                if y <= 13:
                    put(px, w, h, x, y, cedar[6] if y <= 12 else cedar[5])
                elif x <= 27 and y <= 18:
                    put(px, w, h, x, y, cedar[4])
                elif x >= 28:
                    put(px, w, h, x, y, cedar[2])
                else:
                    put(px, w, h, x, y, cedar[3] if y <= 20 else cedar[2])

    # 4. Upright acorn kettle body tapering to a pointed base
    body_spans = {
        11: (9, 22),
        12: (8, 23),
        13: (7, 24),
        14: (7, 24),
        15: (7, 24),
        16: (7, 24),
        17: (7, 24),
        18: (7, 24),
        19: (8, 23),
        20: (8, 23),
        21: (9, 22),
        22: (9, 22),
        23: (10, 21),
        24: (11, 20),
        25: (12, 19),
        26: (14, 17),
        27: (15, 16),
    }
    bmask = make_mask(w, h)
    for y, (xl, xr) in body_spans.items():
        for x in range(xl, xr + 1):
            bmask[y][x] = True

    for y, (xl, xr) in body_spans.items():
        for x in range(xl, xr + 1):
            if is_border(bmask, x, y, w, h):
                put(px, w, h, x, y, floorwood[0])
                continue
            nx = (x - 15.5) / 8.5
            ny = (y - 17.5) / 9.0
            light = -0.72 * nx - 0.50 * ny
            if light > 0.48 and 15 <= y <= 19:
                idx = 5  # glossy acorn highlight
            elif light > 0.16:
                idx = 4
            elif light > -0.22:
                idx = 3
            elif light > -0.55:
                idx = 2
            else:
                idx = 1
            put(px, w, h, x, y, floorwood[idx])

    # Extra glossy glint pixel
    put(px, w, h, 10, 20, floorwood[5])

    # 5. Short green leaf spout on upper-left shoulder (3/4 open leaf channel)
    spout_rows = {
        12: (2, 4),
        13: (1, 6),
        14: (1, 7),
        15: (2, 8),
        16: (2, 8),
        17: (3, 8),
        18: (4, 8),
        19: (6, 7),
    }
    smask = make_mask(w, h)
    for y, (xl, xr) in spout_rows.items():
        for x in range(xl, xr + 1):
            smask[y][x] = True

    for y, (xl, xr) in spout_rows.items():
        for x in range(xl, xr + 1):
            if is_border(smask, x, y, w, h):
                put(px, w, h, x, y, foliage[0])
            else:
                # Open spout channel hollow cupped by curled green leaf edges
                if y == 14 and 2 <= x <= 4:
                    put(px, w, h, x, y, foliage[1] if x != 3 else foliage[0])
                elif y == 13 and 2 <= x <= 5:
                    put(px, w, h, x, y, foliage[6] if x <= 3 else foliage[5])
                elif y == 15 and 3 <= x <= 6:
                    put(px, w, h, x, y, foliage[6] if x <= 4 else foliage[5])
                elif y <= 16:
                    put(px, w, h, x, y, foliage[4])
                else:
                    put(px, w, h, x, y, foliage[3] if x <= 5 else foliage[2])

    # Cast shadow on acorn body directly beneath overhanging domed cap lid
    for x in range(8, 24):
        rim_y = int(round(12.2 + 2.8 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 9.8) ** 2))))
        if 0 <= rim_y + 1 < h and bmask[rim_y + 1][x] and not is_border(bmask, x, rim_y + 1, w, h):
            put(px, w, h, x, rim_y + 1, floorwood[1] if x > 14 else floorwood[2])

    # 6. Domed acorn cap lid (3/4 overhanging cupule ~38% of kettle height) + stem knob
    cap_mask = make_mask(w, h)
    for x in range(6, 26):
        u = (x - 15.5) / 9.8
        if abs(u) <= 1.0:
            arc = math.sqrt(max(0.0, 1.0 - u * u))
            y_top = int(round(10.5 - 5.6 * arc))
            y_bot = int(round(12.0 + 3.0 * arc))
            for y in range(y_top, y_bot + 1):
                cap_mask[y][x] = True

    for y in range(4, 17):
        for x in range(6, 26):
            if not cap_mask[y][x]:
                continue
            if is_border(cap_mask, x, y, w, h):
                put(px, w, h, x, y, wood[0])
                continue

            u = (x - 15.5) / 9.8
            arc = math.sqrt(max(0.0, 1.0 - u * u))
            y_bot = int(round(12.0 + 3.0 * arc))

            nx = (x - 15.5) / 9.8
            ny = (y - 9.8) / 5.5
            light = -0.65 * nx - 0.72 * ny

            # Rolled lower lip of acorn cap lid
            if y == y_bot - 1:
                idx = 5 if light > 0.2 else (4 if light > -0.15 else (3 if light > -0.45 else 2))
            else:
                # Rough diamond acorn-cap cupule scale texture
                scale_peak = ((x + y) % 2 == 0)
                crevice = ((x - y) % 4 == 0 and (x + y) % 2 == 1)
                base = 3.6 + 2.1 * light
                if scale_peak:
                    base += 0.65
                elif crevice:
                    base -= 0.85
                idx = max(1, min(6, int(round(base))))
            put(px, w, h, x, y, wood[idx])

    # Short woody stem knob on top of domed cap lid showing 3/4 cut top plane
    for x in range(15, 18):
        put(px, w, h, x, 2, wood[0])
    for y in range(3, 6):
        put(px, w, h, 14, y, wood[0])
        put(px, w, h, 17, y, wood[0])
    put(px, w, h, 15, 3, wood[6])
    put(px, w, h, 16, 3, wood[5])
    put(px, w, h, 15, 4, wood[5])
    put(px, w, h, 16, 4, wood[3])
    put(px, w, h, 15, 5, wood[4])
    put(px, w, h, 16, 5, wood[2])
    # Stem base seated into cap dome
    put(px, w, h, 14, 6, wood[2])
    put(px, w, h, 15, 6, wood[3])
    put(px, w, h, 16, 6, wood[1])
    put(px, w, h, 17, 6, wood[1])

    return img


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: size must be {(expected_w, expected_h)}, got {img.size}")
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Touch ImageDraw to satisfy PIL drawing availability while keeping strict binary pixel control
    _ = ImageDraw

    sprites = [
        ("fa-fairy-sunflower-banjo", (32, 48), draw_sunflower_banjo()),
        ("fa-fairy-carrot-bolster", (32, 16), draw_carrot_bolster()),
        ("fa-fairy-acorn-kettledrum-cart", (32, 32), draw_acorn_kettle()),
    ]

    for sprite_id, (ew, eh), img in sprites:
        validate_sprite(img, ew, eh, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()