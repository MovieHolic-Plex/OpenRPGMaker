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
    s = h.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put_px(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def draw_contact_shadow(px, w, h, cx, cy, rx, ry):
    outer = PAL["asphalt"][1]
    inner = PAL["asphalt"][0]
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d = dx * dx + dy * dy
            if d <= 1.0:
                put_px(px, w, h, x, y, inner if d <= 0.52 else outer)


def is_boundary(mask, x, y):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in mask:
            return True
    return False


# ---------------------------------------------------------------------------
# Sprite 1: fa-garden-hollyhock-spire (32x48)
# ---------------------------------------------------------------------------
def draw_round_hollyhock_leaf(px, w, h, cx, cy, rx, ry, bright=True, vein_dir=0):
    fol = PAL["foliage"]
    mask = set()
    for y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            if not (0 <= x < w and 0 <= y < h):
                continue
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            ang = math.atan2(dy, dx)
            r = math.hypot(dx, dy)
            lobe = 1.0 + 0.06 * math.cos(5.0 * ang)
            if r <= lobe:
                mask.add((x, y))

    for (x, y) in mask:
        if is_boundary(mask, x, y):
            put_px(px, w, h, x, y, fol[0])
        else:
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dy > 0.42:
                col = fol[1] if dx > 0.1 else fol[2]
            elif dx + dy < -0.55:
                col = fol[5] if bright else fol[4]
            elif dx + dy < 0.05:
                col = fol[4] if bright else fol[3]
            elif dx + dy < 0.55:
                col = fol[3] if bright else fol[2]
            else:
                col = fol[2] if bright else fol[1]
            put_px(px, w, h, x, y, col)

    # Subtle leaf midrib radiating from stalk side
    vx0 = int(round(cx + vein_dir * rx * 0.45))
    vy0 = int(round(cy - 0.5))
    for step in range(3):
        vx = vx0 - vein_dir * step
        vy = vy0 + (1 if step == 2 else 0)
        if (vx, vy) in mask and not is_boundary(mask, vx, vy):
            put_px(px, w, h, vx, vy, fol[2])


def draw_saucer_bloom(px, w, h, cx, cy, rx, ry, phase, tilt_x):
    red = PAL["red"]
    yel = PAL["yellow"]
    mask = set()
    for y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            if not (0 <= x < w and 0 <= y < h):
                continue
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            ang = math.atan2(dy, dx)
            r = math.hypot(dx, dy)
            lobe = 1.0 + 0.09 * math.cos(5.0 * ang + phase)
            if r <= lobe:
                mask.add((x, y))

    for (x, y) in mask:
        if is_boundary(mask, x, y):
            put_px(px, w, h, x, y, red[0])
            continue
        dx = (x - cx) / rx
        dy = (y - cy) / ry
        ang = math.atan2(dy, dx)
        r = math.hypot(dx, dy)
        valley = math.cos(5.0 * ang + phase) < -0.72 and r > 0.38

        # Thick 3/4 saucer lower rim
        if (x, y + 1) in mask and is_boundary(mask, x, y + 1) and dy > 0.35:
            put_px(px, w, h, x, y, red[1])
            continue

        light = -(dx * 0.65 + dy * 0.85)
        if light > 0.48 and r > 0.52:
            idx = 5
        elif light > 0.12:
            idx = 4
        elif light > -0.32:
            idx = 3
        else:
            idx = 2

        if valley:
            idx = max(1, idx - 1)
        put_px(px, w, h, x, y, red[idx])

    # Concave dark saucer throat cup + bright projecting hollyhock stamen column
    scx = int(round(cx + tilt_x * 0.4))
    scy = int(round(cy))
    for ty in range(scy - 2, scy + 3):
        for tx in range(scx - 2, scx + 3):
            if (tx, ty) not in mask or is_boundary(mask, tx, ty):
                continue
            dist = math.hypot(tx - scx, ty - scy)
            if dist <= 2.35:
                put_px(px, w, h, tx, ty, red[1] if (tx <= scx and ty <= scy) else red[2])

    # Projecting central stamen boss (2x2 cluster)
    stamen_pts = [
        (scx - 1, scy - 1, yel[5]),
        (scx, scy - 1, yel[4]),
        (scx - 1, scy, yel[4]),
        (scx, scy, yel[2]),
    ]
    for sx, sy, scol in stamen_pts:
        if (sx, sy) in mask and not is_boundary(mask, sx, sy):
            put_px(px, w, h, sx, sy, scol)


def draw_closed_bud(px, w, h, bx, by):
    # Plump 5x6 closed ovoid hollyhock bud with green calyx sepals and pinched tip seam
    fol = PAL["foliage"]
    red = PAL["red"]
    rows = [
        (0, [2], [fol[0]]),
        (1, [1, 2, 3], [fol[0], red[1], fol[0]]),
        (2, [0, 1, 2, 3, 4], [fol[0], fol[5], red[2], fol[3], fol[0]]),
        (3, [0, 1, 2, 3, 4], [fol[0], fol[5], fol[4], fol[2], fol[0]]),
        (4, [0, 1, 2, 3, 4], [fol[0], fol[4], fol[3], fol[1], fol[0]]),
        (5, [1, 2, 3], [fol[0], fol[2], fol[0]]),
    ]
    for dy, xs, cols in rows:
        for dx, col in zip(xs, cols):
            put_px(px, w, h, bx + dx, by + dy, col)


def make_hollyhock_spire():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    fol = PAL["foliage"]

    # 1. Soft opaque contact shadow under the basal leaf mound
    draw_contact_shadow(px, w, h, 15.5, 44.0, 12.2, 2.5)

    # 2. Back pair of round basal leaves
    draw_round_hollyhock_leaf(px, w, h, 9.0, 36.5, 5.4, 3.8, bright=False, vein_dir=1)
    draw_round_hollyhock_leaf(px, w, h, 22.0, 36.5, 5.4, 3.8, bright=False, vein_dir=-1)

    # 3. Small cauline (stem) round bracts alternating opposite the blooms
    draw_round_hollyhock_leaf(px, w, h, 10.5, 32.0, 4.0, 2.8, bright=False, vein_dir=1)
    draw_round_hollyhock_leaf(px, w, h, 20.5, 25.0, 3.8, 2.6, bright=False, vein_dir=-1)
    draw_round_hollyhock_leaf(px, w, h, 11.0, 19.0, 3.4, 2.4, bright=False, vein_dir=1)
    draw_round_hollyhock_leaf(px, w, h, 19.5, 12.8, 2.8, 2.1, bright=False, vein_dir=-1)

    # 4. Stout central hollyhock stalk tapering upward
    for y in range(6, 41):
        if y >= 30:
            # 5px wide stout lower stalk
            put_px(px, w, h, 13, y, fol[0])
            put_px(px, w, h, 14, y, fol[5])
            put_px(px, w, h, 15, y, fol[4])
            put_px(px, w, h, 16, y, fol[2])
            put_px(px, w, h, 17, y, fol[0])
        elif y >= 13:
            # 4px wide mid stalk
            put_px(px, w, h, 14, y, fol[0])
            put_px(px, w, h, 15, y, fol[5])
            put_px(px, w, h, 16, y, fol[3])
            put_px(px, w, h, 17, y, fol[0])
        else:
            # 3px wide upper tapering stalk
            put_px(px, w, h, 14, y, fol[0])
            put_px(px, w, h, 15, y, fol[4])
            put_px(px, w, h, 16, y, fol[0])

    # Short stem pedicel connecting right upper closed bud
    put_px(px, w, h, 17, 9, fol[0])
    put_px(px, w, h, 17, 10, fol[3])
    put_px(px, w, h, 18, 10, fol[0])
    put_px(px, w, h, 17, 11, fol[0])

    # 5. Front trio of round basal leaves showing clear 3/4 top planes
    draw_round_hollyhock_leaf(px, w, h, 7.2, 40.5, 5.6, 4.0, bright=True, vein_dir=1)
    draw_round_hollyhock_leaf(px, w, h, 23.8, 40.5, 5.6, 4.0, bright=True, vein_dir=-1)
    draw_round_hollyhock_leaf(px, w, h, 15.5, 41.5, 5.3, 3.8, bright=True, vein_dir=0)

    # 6. Broad red saucer blooms on alternating sides up the stout stalk
    # Lower-Right, Mid-Left, Upper-Right, Upper-Left
    draw_saucer_bloom(px, w, h, 22.0, 30.8, 5.9, 4.6, phase=0.3, tilt_x=1)
    draw_saucer_bloom(px, w, h, 9.0, 25.0, 6.0, 4.7, phase=0.9, tilt_x=-1)
    draw_saucer_bloom(px, w, h, 21.2, 18.5, 5.3, 4.2, phase=0.4, tilt_x=1)
    draw_saucer_bloom(px, w, h, 10.0, 13.5, 4.8, 3.9, phase=1.1, tilt_x=-1)

    # 7. Tapering to two closed buds at the top
    draw_closed_bud(px, w, h, 17, 5)  # Lower closed bud on right
    draw_closed_bud(px, w, h, 13, 1)  # Apical closed bud at top

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-garden-lilac-bush (32x32)
# ---------------------------------------------------------------------------
def stamp_heart_leaf(px, w, h, ox, oy, pattern, flip_x=False, mode="side"):
    fol = PAL["foliage"]
    mask = set()
    rows = len(pattern)
    cols = len(pattern[0])
    for r in range(rows):
        for c in range(cols):
            ch = pattern[r][cols - 1 - c] if flip_x else pattern[r][c]
            if ch == "#":
                mask.add((ox + c, oy + r))

    for (x, y) in mask:
        if is_boundary(mask, x, y):
            put_px(px, w, h, x, y, fol[0])
            continue
        rx = x - ox
        ry = y - oy
        if mode == "side":
            # Dark heart-shaped leaf with top-left light on upper lobe
            if ry <= 2:
                col = fol[4] if rx <= 5 else fol[3]
            elif ry == 3:
                col = fol[3] if not flip_x else fol[2]
            elif ry == 4:
                col = fol[1]  # Dark midrib crease
            else:
                col = fol[2] if rx <= 4 else fol[1]
        else:
            # Downward-pointing heart leaf
            if ry <= 2 and rx <= 3:
                col = fol[4] if ry == 1 else fol[3]
            elif ry <= 3 and rx < 4:
                col = fol[3]
            elif rx == 4 and 2 <= ry <= 5:
                col = fol[1]  # Central heart vein
            elif ry <= 3:
                col = fol[2]
            else:
                col = fol[2] if rx < 4 else fol[1]
        put_px(px, w, h, x, y, col)


def draw_lilac_cone(px, w, h, bx, by, tx, ty, base_r, arch_y, rng):
    ink = PAL["ink"]
    con = PAL["concrete"]
    nav = PAL["navy"]
    pnk = PAL["pink"]
    wht = PAL["white"]
    rft = PAL["rooftile"]

    vx = tx - bx
    vy = ty - by
    length = math.hypot(vx, vy)
    ux, uy = vx / length, vy / length
    # Normal pointing upward / top-leftward depending on cone orientation
    nx, ny = -uy, ux
    if ny > 0:
        nx, ny = -nx, -ny

    mask = set()
    meta = {}

    steps = 180
    for i in range(steps + 1):
        t = i / steps
        cx = bx + vx * t
        cy = by + vy * t - arch_y * math.sin(math.pi * t)
        if t < 0.16:
            rad = base_r * (0.72 + 0.28 * (t / 0.16))
        elif t < 0.62:
            bump = 0.32 * math.sin(t * 22.0)
            rad = base_r * (1.0 - 0.34 * ((t - 0.16) / 0.46)) + bump
        else:
            u = (t - 0.62) / 0.38
            rad = (base_r * 0.66) * ((1.0 - u) ** 1.15) + 0.48

        ix0 = int(math.floor(cx - rad - 1))
        ix1 = int(math.ceil(cx + rad + 1))
        iy0 = int(math.floor(cy - rad - 1))
        iy1 = int(math.ceil(cy + rad + 1))
        for y in range(iy0, iy1 + 1):
            for x in range(ix0, ix1 + 1):
                if not (0 <= x < w and 0 <= y < h):
                    continue
                d = math.hypot(x - cx, y - cy)
                if d <= rad:
                    mask.add((x, y))
                    # Project cross-axis coordinate for 3/4 lighting
                    off = ((x - cx) * (-0.55) + (y - cy) * (-0.83)) / max(rad, 0.8)
                    prev = meta.get((x, y))
                    if prev is None or t > prev[0]:
                        meta[(x, y)] = (t, off)

    # Guarantee sharp 1px pointed tip at exact (tx, ty)
    itx, ity = int(round(tx)), int(round(ty))
    mask.add((itx, ity))
    meta[(itx, ity)] = (1.0, 0.0)
    step_back_x = int(round(tx - ux * 1.0))
    step_back_y = int(round(ty - uy * 1.0))
    for dx, dy in ((0, 0), (1 if vx < 0 else -1, 0), (0, 1)):
        pt = (step_back_x + dx, step_back_y + dy)
        if 0 <= pt[0] < w and 0 <= pt[1] < h:
            mask.add(pt)
            if pt not in meta:
                meta[pt] = (0.9, 0.0)

    interior = set()
    for (x, y) in mask:
        if is_boundary(mask, x, y):
            put_px(px, w, h, x, y, ink[0])
        else:
            interior.add((x, y))
            t, off = meta.get((x, y), (0.5, 0.0))
            checker = (x * 3 + y * 5) % 2
            if t > 0.72:
                # Pointed purple tip buds
                if off > 0.15:
                    col = nav[4] if checker == 0 else pnk[2]
                elif off > -0.25:
                    col = rft[1] if checker == 0 else ink[2]
                else:
                    col = ink[2]
            else:
                # Heavy lilac panicle body with top-left lighting
                if off > 0.42:
                    col = wht[3] if checker == 0 else pnk[4]
                elif off > 0.12:
                    col = nav[5] if checker == 0 else pnk[3]
                elif off > -0.20:
                    col = nav[4] if checker == 0 else pnk[2]
                elif off > -0.52:
                    col = con[1] if checker == 0 else pnk[1]
                else:
                    col = ink[2] if checker == 0 else rft[1]
            put_px(px, w, h, x, y, col)

    # Stamp small 4-petal lilac floret clusters inside the heavy cone belly
    candidates = sorted(interior)
    used = set()
    rng.shuffle(candidates)
    for (fx, fy) in candidates:
        t, off = meta.get((fx, fy), (0.5, 0.0))
        if t > 0.66:
            continue
        cross = [(fx, fy), (fx - 1, fy), (fx + 1, fy), (fx, fy - 1), (fx, fy + 1)]
        if not all(p in interior for p in cross):
            continue
        if any(abs(fx - ux0) + abs(fy - uy0) < 3 for (ux0, uy0) in used):
            continue
        used.add((fx, fy))
        if off >= 0.0:
            put_px(px, w, h, fx, fy, pnk[1])
            put_px(px, w, h, fx, fy - 1, wht[3])
            put_px(px, w, h, fx - 1, fy, pnk[4])
            put_px(px, w, h, fx + 1, fy, nav[5])
            put_px(px, w, h, fx, fy + 1, pnk[3])
        else:
            put_px(px, w, h, fx, fy, ink[1])
            put_px(px, w, h, fx, fy - 1, nav[5])
            put_px(px, w, h, fx - 1, fy, pnk[2])
            put_px(px, w, h, fx + 1, fy, nav[4])
            put_px(px, w, h, fx, fy + 1, rft[1])


def make_lilac_bush():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    rng = random.Random(1337)
    wd = PAL["wood"]

    # 1. Ground contact shadow
    draw_contact_shadow(px, w, h, 15.5, 28.5, 8.2, 1.9)

    # 2. Forked brown woody stem (main trunk splitting into 3 outward branches)
    stem_mask = set()
    # Base trunk + root collar
    for y in range(21, 29):
        for x in range(14, 18):
            stem_mask.add((x, y))
    for x in range(13, 19):
        stem_mask.add((x, 28))
    for x in range(14, 18):
        stem_mask.add((x, 29))

    # Left fork branch: (14, 21) -> (10, 14)
    for step in range(15):
        t = step / 14.0
        cx = 14.5 - 4.5 * t
        cy = 21.5 - 7.5 * t
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if abs(dx) + abs(dy) <= 1:
                    stem_mask.add((int(round(cx + dx * 0.7)), int(round(cy + dy * 0.7))))

    # Center fork branch: (15.5, 21) -> (15.5, 13)
    for y in range(13, 22):
        for x in range(14, 18):
            if y < 16 and x in (14, 17):
                continue
            stem_mask.add((x, y))

    # Right fork branch: (16.5, 21) -> (21, 14)
    for step in range(15):
        t = step / 14.0
        cx = 16.5 + 4.5 * t
        cy = 21.5 - 7.5 * t
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if abs(dx) + abs(dy) <= 1:
                    stem_mask.add((int(round(cx + dx * 0.7)), int(round(cy + dy * 0.7))))

    for (x, y) in stem_mask:
        if is_boundary(stem_mask, x, y):
            put_px(px, w, h, x, y, wd[0])
        else:
            if (x - 1, y) not in stem_mask or is_boundary(stem_mask, x - 1, y):
                col = wd[4] if y > 18 else wd[3]
            elif (x + 1, y) not in stem_mask or is_boundary(stem_mask, x + 1, y):
                col = wd[1]
            else:
                col = wd[3] if x <= 15 else wd[2]
            put_px(px, w, h, x, y, col)

    # 3. Pairs of dark heart-shaped leaves below the outward-leaning cones
    heart_side = [
        "......###.",
        "....######",
        "..########",
        ".#######..",
        "########..",
        "..########",
        "....######",
        "......###.",
    ]
    heart_down = [
        ".###.###.",
        "#########",
        "#########",
        ".#######.",
        ".#######.",
        "..#####..",
        "...###...",
        "....#....",
    ]

    # Left pair of dark heart-shaped leaves
    stamp_heart_leaf(px, w, h, 1, 16, heart_side, flip_x=False, mode="side")
    stamp_heart_leaf(px, w, h, 5, 21, heart_down, flip_x=False, mode="down")

    # Right pair of dark heart-shaped leaves
    stamp_heart_leaf(px, w, h, 21, 16, heart_side, flip_x=True, mode="side")
    stamp_heart_leaf(px, w, h, 18, 21, heart_down, flip_x=True, mode="down")

    # 4. Three heavy lilac flower cones leaning outward with pointed purple tips
    draw_lilac_cone(px, w, h, 10.5, 12.5, 1.0, 5.0, base_r=4.0, arch_y=0.9, rng=rng)
    draw_lilac_cone(px, w, h, 20.5, 12.5, 30.0, 5.0, base_r=4.0, arch_y=0.9, rng=rng)
    draw_lilac_cone(px, w, h, 15.5, 12.0, 15.0, 1.0, base_r=4.2, arch_y=0.0, rng=rng)

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-garden-boxwood-cube (32x32)
# ---------------------------------------------------------------------------
def make_boxwood_cube():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    rng = random.Random(2026)

    fol = PAL["foliage"]
    lwn = PAL["lawn"]
    wd = PAL["wood"]

    # 1. Soft opaque ground contact shadow under the clipped squat cube
    draw_contact_shadow(px, w, h, 15.5, 28.0, 10.8, 2.3)

    # 2. Short woody trunk visible underneath the clipped boxwood cube (y=23..29)
    for y in range(23, 28):
        put_px(px, w, h, 13, y, wd[0])
        put_px(px, w, h, 18, y, wd[0])
        if y <= 24:
            # Overhang cast shadow on upper trunk
            put_px(px, w, h, 14, y, wd[2])
            put_px(px, w, h, 15, y, wd[1])
            put_px(px, w, h, 16, y, wd[1])
            put_px(px, w, h, 17, y, wd[0])
        else:
            put_px(px, w, h, 14, y, wd[4])
            put_px(px, w, h, 15, y, wd[3])
            put_px(px, w, h, 16, y, wd[2])
            put_px(px, w, h, 17, y, wd[1])
    put_px(px, w, h, 14, 26, wd[5])  # Bark grain highlight

    # Flared root collar at y=28..29
    put_px(px, w, h, 12, 28, wd[0])
    put_px(px, w, h, 13, 28, wd[4])
    put_px(px, w, h, 14, 28, wd[4])
    put_px(px, w, h, 15, 28, wd[3])
    put_px(px, w, h, 16, 28, wd[2])
    put_px(px, w, h, 17, 28, wd[1])
    put_px(px, w, h, 18, 28, wd[1])
    put_px(px, w, h, 19, 28, wd[0])
    for x in range(13, 19):
        put_px(px, w, h, x, 29, wd[0])

    # 3. Squat clipped boxwood cube silhouette (x=3..28, y=2..23 -> 26x22 px)
    cube_mask = set()
    for y in range(2, 24):
        if y == 2:
            x0, x1 = 5, 26
        elif y in (3, 23):
            x0, x1 = 4, 27
        else:
            x0, x1 = 3, 28
        for x in range(x0, x1 + 1):
            cube_mask.add((x, y))

    # Subtle 1px clipped-leaf notches on outer corners/edges so it feels leafy yet crisp
    for notch in ((11, 2), (21, 2), (3, 13), (28, 16), (8, 23), (23, 23)):
        cube_mask.discard(notch)

    # Draw dark foliage[0] outline and base planar fills
    # Top plane: y=3..10 (~38% of cube height), flat lime-green
    # Front face: y=11..22, noticeably darker green
    for (x, y) in cube_mask:
        if is_boundary(cube_mask, x, y):
            put_px(px, w, h, x, y, fol[0])
            continue

        if y <= 10:
            # Flat lime-green top plane
            if y == 10:
                # Crisp sunlit front-top horizontal bevel
                col = fol[6] if x <= 24 else fol[5]
            elif x + y <= 18:
                col = fol[6] if (x + y * 2) % 3 != 0 else fol[5]
            elif x <= 22:
                col = fol[5]
            else:
                col = fol[5] if (x + y) % 2 == 0 else lwn[4]
            put_px(px, w, h, x, y, col)
        else:
            # Darker front face base tone (shaded right and bottom)
            if x >= 23 or y >= 21:
                col = fol[1]
            elif x >= 18 or y >= 19:
                col = fol[2]
            else:
                col = fol[2]
            put_px(px, w, h, x, y, col)

    # Leafy texture dimples across the flat lime-green top plane
    top_tufts = [
        (6, 4, fol[6]), (7, 4, fol[6]), (8, 5, lwn[4]),
        (12, 4, fol[6]), (13, 5, lwn[4]), (16, 4, fol[6]),
        (10, 7, fol[6]), (11, 7, fol[6]), (12, 8, lwn[4]),
        (15, 6, lwn[4]), (18, 5, lwn[4]), (19, 6, fol[4]),
        (22, 5, lwn[4]), (24, 6, fol[4]), (21, 8, lwn[4]),
        (25, 8, fol[4]), (7, 8, fol[6]), (16, 8, fol[6]),
        (20, 9, lwn[4]), (14, 9, lwn[4]), (9, 6, lwn[4]),
    ]
    for tx, ty, tcol in top_tufts:
        if (tx, ty) in cube_mask and not is_boundary(cube_mask, tx, ty):
            put_px(px, w, h, tx, ty, tcol)

    # Organic 1px leafy edge jogs along the y=10..11 top/front clipped boundary
    for lx in (6, 7, 13, 14, 20):
        put_px(px, w, h, lx, 11, fol[6] if lx < 18 else fol[5])
    for dx_dip in (10, 17, 24):
        put_px(px, w, h, dx_dip, 10, lwn[4])

    # Staggered clipped boxwood leaf clusters across the darker front face (y=12..22)
    for row_idx, cy in enumerate((12, 15, 18, 20)):
        x_start = 5 if row_idx % 2 == 0 else 7
        for cx in range(x_start, 27, 4):
            jx = cx + rng.choice((0, 0, 1))
            if jx >= 26:
                continue
            # Light drops off from top-left toward right and bottom
            in_upper_left = (jx <= 16 and cy <= 16)
            in_mid = (jx <= 21 and cy <= 18)
            if in_upper_left:
                hi = fol[4] if (jx <= 11 and cy == 12) else lwn[2]
                mid = fol[3]
                sh = fol[1]
            elif in_mid:
                hi = fol[3]
                mid = fol[2]
                sh = fol[1]
            else:
                hi = fol[2]
                mid = fol[1]
                sh = fol[0]

            pts = [
                (jx, cy, hi),
                (jx + 1, cy, mid),
                (jx, cy + 1, mid),
                (jx + 1, cy + 1, sh),
            ]
            for px_x, px_y, pcol in pts:
                if (px_x, px_y) in cube_mask and not is_boundary(cube_mask, px_x, px_y):
                    put_px(px, w, h, px_x, px_y, pcol)

    return img


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    # Keep ImageDraw referenced cleanly; explicit pixel operations perform all crisp rasterization
    _ = ImageDraw

    sprites = [
        ("fa-garden-hollyhock-spire", (32, 48), make_hollyhock_spire()),
        ("fa-garden-lilac-bush", (32, 32), make_lilac_bush()),
        ("fa-garden-boxwood-cube", (32, 32), make_boxwood_cube()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()