import sys
import os
import math
import random
from PIL import Image

PALETTE = {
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
    h = h.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {c[:3] for cols in RAMPS.values() for c in cols}

def put_px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)

def draw_line(img, x0, y0, x1, y1, col):
    x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put_px(img, x0, y0, col)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy

def fill_ellipse(img, cx, cy, rx, ry, col):
    w, h = img.size
    for y in range(max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                img.putpixel((x, y), col)

def has_neighbor_outside(mask, x, y, w, h):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nx, ny = x + dx, y + dy
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def make_lily_pad_bath_screen():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    fol = RAMPS["foliage"]
    mid = RAMPS["midori"]
    stn = RAMPS["stone"]
    ink = RAMPS["ink"]

    # Soft opaque ground contact shadow
    fill_ellipse(img, 24, 28.0, 19.5, 3.2, ink[0])
    fill_ellipse(img, 24, 27.6, 17.5, 2.5, ink[1])

    # Back pebble half (behind lily pad)
    back_peb = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if ((x - 24.0) / 14.2) ** 2 + ((y - 23.2) / 4.2) ** 2 <= 1.0 and y <= 26:
                back_peb[y][x] = True

    for y in range(h):
        for x in range(w):
            if not back_peb[y][x]:
                continue
            if has_neighbor_outside(back_peb, x, y, w, h):
                put_px(img, x, y, stn[0])
            else:
                nx = (x - 24.0) / 14.2
                ny = (y - 23.2) / 4.2
                if ny < -0.35:
                    col = stn[5] if nx < 0 else stn[4]
                elif ny < 0.15:
                    col = stn[4] if nx < 0 else stn[3]
                else:
                    col = stn[2]
                put_px(img, x, y, col)

    # Dark groove inside pebble split before pad goes in
    for x in range(11, 38):
        put_px(img, x, 24, stn[0])
        put_px(img, x, 25, stn[1])

    # Upright lily pad in 3/4 view (thick curved fleshy leaf with visible 3/4 top rim & back thickness)
    cx, cy = 24.0, 14.8
    rx, ry = 18.8, 12.2

    def in_front_face(x, y):
        dx = (x - cx) / rx
        dy = (y - cy) / ry
        # Gentle organic wave along outer edge
        ang = math.atan2(dy, dx)
        wave = 0.025 * math.cos(ang * 7.0)
        if dx * dx + dy * dy > (1.0 + wave) ** 2:
            return False
        if y > 25:
            return False
        # Deep V-shaped notch cutting through the top down toward the center hub (24, 15)
        if y < 14:
            half_w = (14.2 - y) * 0.44
            if abs(x - 24.0) < half_w:
                return False
        return True

    front_mask = [[in_front_face(x, y) for x in range(w)] for y in range(h)]
    # 3/4 perspective thickness: visible top rim & back layer offset up by 2-3 px
    back_rim_mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if in_front_face(x, y + 2) or in_front_face(x, y + 3):
                back_rim_mask[y][x] = True

    total_pad = [[front_mask[y][x] or back_rim_mask[y][x] for x in range(w)] for y in range(h)]

    # Draw 3/4 top rim / leaf thickness plane first
    for y in range(h):
        for x in range(w):
            if back_rim_mask[y][x] and not front_mask[y][x]:
                if has_neighbor_outside(total_pad, x, y, w, h):
                    put_px(img, x, y, fol[0])
                else:
                    # Top plane lit brightly from top-left, slightly darker inside right notch wall
                    if x < 24:
                        put_px(img, x, y, fol[6] if (x + y) % 3 != 0 else fol[5])
                    elif x == 24:
                        put_px(img, x, y, fol[2])
                    else:
                        # Inside left-facing wall of right lobe vs top rim of right lobe
                        if x < 29 and y > 4:
                            put_px(img, x, y, fol[3])
                        else:
                            put_px(img, x, y, fol[5])

    # Draw front face of lily pad
    for y in range(h):
        for x in range(w):
            if not front_mask[y][x]:
                continue
            if has_neighbor_outside(total_pad, x, y, w, h):
                put_px(img, x, y, fol[0])
                continue
            # Ridge line separating top rim plane from front vertical face
            if not front_mask[y - 1][x]:
                put_px(img, x, y, fol[6] if x < 31 else fol[5])
                continue

            # Directional 3/4 shading across broad concave-ish leaf surface
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            light = -0.55 * nx - 0.65 * ny
            if light > 0.36:
                col = fol[5]
            elif light > 0.02:
                col = fol[4]
            elif light > -0.34:
                col = fol[3]
            else:
                col = fol[2]
            # Darker tuck right above pebble slot
            if y >= 23:
                col = fol[1] if x > 26 else fol[2]
            put_px(img, x, y, col)

    # Pale ribs fanning out from central hub (24, 18) across the front face
    hx, hy = 24, 18
    rib_targets = [
        (8, 17), (10, 12), (14, 7), (19, 5),
        (29, 5), (34, 7), (38, 12), (40, 17),
        (11, 21), (37, 21), (18, 23), (30, 23)
    ]
    for tx, ty in rib_targets:
        steps = max(abs(tx - hx), abs(ty - hy))
        for s in range(1, steps + 1):
            t = s / float(steps)
            px = int(round(hx + (tx - hx) * t))
            py = int(round(hy + (ty - hy) * t))
            if 0 <= px < w and 0 <= py < h and front_mask[py][px]:
                if not has_neighbor_outside(total_pad, px, py, w, h) and front_mask[py - 1][px]:
                    if t < 0.55:
                        rc = mid[7] if px <= 26 else mid[6]
                    elif t < 0.85:
                        rc = mid[6] if px <= 26 else mid[5]
                    else:
                        rc = fol[5]
                    put_px(img, px, py, rc)
                    # Subtle darker underside shadow next to thicker main ribs near hub
                    if t < 0.45 and py + 1 < h and front_mask[py + 1][px] and not has_neighbor_outside(total_pad, px, py + 1, w, h):
                        put_px(img, px, py + 1, fol[2])

    # Central vein stem hub where ribs converge
    for dy in range(-1, 3):
        for dx in range(-1, 2):
            px, py = hx + dx, hy + dy
            if front_mask[py][px]:
                put_px(img, px, py, mid[7] if (dx <= 0 and dy <= 0) else mid[5])
    put_px(img, hx, hy + 3, mid[5])
    put_px(img, hx, hy + 4, fol[4])

    # Front split pebble half (clamping the upright pad in its slot)
    front_peb = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            # Rounded broad front stone half with top plane at y=24..26 and front face y=26..29
            if ((x - 24.0) / 15.6) ** 2 + ((y - 26.6) / 3.4) ** 2 <= 1.0 and y >= 24:
                front_peb[y][x] = True

    for y in range(h):
        for x in range(w):
            if not front_peb[y][x]:
                continue
            if has_neighbor_outside(front_peb, x, y, w, h):
                # Top inner edge against the pad gets dark crease or crisp highlight rim
                if y <= 25 and 11 <= x <= 37 and not front_peb[y - 1][x]:
                    put_px(img, x, y, stn[0])
                else:
                    put_px(img, x, y, stn[0])
            else:
                nx = (x - 24.0) / 15.6
                # Top plane of front pebble lip (y == 25) vs front rounded face (y >= 26)
                if not front_peb[y - 2][x]:
                    col = stn[6] if nx < -0.15 else (stn[5] if nx < 0.35 else stn[4])
                elif y <= 26:
                    col = stn[5] if nx < -0.2 else (stn[4] if nx < 0.3 else stn[3])
                elif y == 27:
                    col = stn[4] if nx < -0.25 else (stn[3] if nx < 0.25 else stn[2])
                else:
                    col = stn[2] if nx < 0.1 else stn[1]
                put_px(img, x, y, col)

    # Pebble surface speckle & central carved notch detail
    put_px(img, 15, 26, stn[6])
    put_px(img, 16, 26, stn[6])
    put_px(img, 20, 27, stn[5])
    put_px(img, 31, 27, stn[2])
    put_px(img, 34, 28, stn[1])

    return img


def make_acorn_punching_bag():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wd = RAMPS["wood"]
    ced = RAMPS["cedar"]
    dwd = RAMPS["darkwood"]
    flw = RAMPS["floorwood"]
    cha = RAMPS["cha"]
    fol = RAMPS["foliage"]
    strw = RAMPS["straw"]
    ink = RAMPS["ink"]

    # Ground contact shadow under broad stump
    fill_ellipse(img, 16.0, 43.2, 13.8, 3.6, ink[0])
    fill_ellipse(img, 16.0, 42.6, 12.2, 2.8, ink[1])

    # Broad flat tree stump in 3/4 view (top cut ring ellipse + bark cylinder + root flares)
    stump_mask = [[False] * w for _ in range(h)]
    top_cx, top_cy = 16.0, 36.5
    top_rx, top_ry = 11.2, 3.6

    for y in range(32, 46):
        for x in range(1, 31):
            # Top cut ellipse
            in_top = ((x - top_cx) / top_rx) ** 2 + ((y - top_cy) / top_ry) ** 2 <= 1.0
            # Cylinder body with root flare toward bottom
            flare = max(0.0, (y - 38.0) * 0.42)
            body_rx = top_rx + flare
            # Bottom curve with organic root toes
            ang = (x - 16.0) / max(1.0, body_rx)
            root_bump = 0.8 * math.cos(ang * math.pi * 2.5) if abs(ang) <= 1.0 else 0.0
            bot_y = 42.0 + root_bump + 2.8 * math.sqrt(max(0.0, 1.0 - min(1.0, ang * ang)))
            in_body = (y >= top_cy) and (abs(x - top_cx) <= body_rx) and (y <= bot_y)
            if in_top or in_body:
                stump_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not stump_mask[y][x]:
                continue
            if has_neighbor_outside(stump_mask, x, y, w, h):
                put_px(img, x, y, wd[0])
                continue

            dist_top = math.sqrt(((x - top_cx) / (top_rx - 0.8)) ** 2 + ((y - top_cy) / (top_ry - 0.6)) ** 2)
            if dist_top <= 1.0:
                # Cut wood top plane showing concentric growth rings
                if dist_top > 0.86:
                    col = wd[3]  # inner bark ring
                elif 0.54 < dist_top < 0.68:
                    col = ced[4]
                elif 0.25 < dist_top < 0.38:
                    col = ced[4]
                else:
                    col = ced[6] if (x - 16) < 2 else ced[5]
                put_px(img, x, y, col)
            else:
                # Bark front face with vertical ridges & left-to-right cylindrical shading
                nx = (x - 16.0) / 13.0
                groove = ((x * 7 + y // 2) % 4 == 0)
                if nx < -0.45:
                    col = wd[4] if not groove else wd[2]
                elif nx < 0.05:
                    col = wd[5] if not groove else wd[3]
                elif nx < 0.48:
                    col = wd[3] if not groove else wd[1]
                else:
                    col = wd[2] if not groove else wd[1]
                if y >= 43:
                    col = wd[1] if nx > 0 else wd[2]
                put_px(img, x, y, col)

    # Crisp highlight rim along front edge of stump cut face
    for x in range(6, 26):
        ry = int(round(top_cy + top_ry * math.sqrt(max(0.0, 1.0 - ((x - top_cx) / top_rx) ** 2))))
        if 0 <= ry < h and stump_mask[ry][x]:
            put_px(img, x, ry, ced[5] if x < 19 else ced[3])

    # Small shadow cast onto the cut stump top directly beneath the hanging acorn bag
    fill_ellipse(img, 20.0, 36.8, 4.2, 1.4, ced[3])
    fill_ellipse(img, 20.0, 36.8, 2.5, 0.9, wd[3])

    # Dark mortise socket hole on left of stump where hazel branch is fixed in
    fill_ellipse(img, 8.2, 36.2, 2.6, 1.3, wd[0])

    # Bent hazel branch post fixed into left side of stump, arching up and over to x=20
    pts = [
        (8.0, 36.0, 2.2),
        (7.2, 31.0, 2.1),
        (6.4, 25.0, 2.0),
        (6.2, 18.5, 1.9),
        (6.8, 12.5, 1.85),
        (8.8, 7.8, 1.75),
        (12.8, 5.2, 1.65),
        (17.5, 4.8, 1.55),
        (21.2, 5.8, 1.45),
        (23.0, 6.8, 1.3),
    ]

    branch_mask = [[False] * w for _ in range(h)]
    branch_norm = [[(0.0, 0.0)] * w for _ in range(h)]

    for i in range(len(pts) - 1):
        x0, y0, r0 = pts[i]
        x1, y1, r1 = pts[i + 1]
        steps = 24
        tx, ty = x1 - x0, y1 - y0
        tlen = max(0.001, math.hypot(tx, ty))
        # Normal pointing toward top-left light
        for s in range(steps + 1):
            t = s / float(steps)
            cx = x0 + tx * t
            cy = y0 + ty * t
            rr = r0 + (r1 - r0) * t
            for py in range(max(0, int(cy - rr - 1)), min(h, int(cy + rr + 2))):
                for px in range(max(0, int(cx - rr - 1)), min(w, int(cx + rr + 2))):
                    d = math.hypot(px - cx, py - cy)
                    if d <= rr:
                        branch_mask[py][px] = True
                        branch_norm[py][px] = ((px - cx) / max(0.5, rr), (py - cy) / max(0.5, rr))

    for y in range(h):
        for x in range(w):
            if not branch_mask[y][x]:
                continue
            if has_neighbor_outside(branch_mask, x, y, w, h):
                # Blend cleanly into stump socket at bottom
                if y >= 36 and 6 <= x <= 11:
                    put_px(img, x, y, wd[1])
                else:
                    put_px(img, x, y, wd[0])
            else:
                nx, ny = branch_norm[y][x]
                light = -0.65 * nx - 0.75 * ny
                if light > 0.35:
                    col = ced[5]
                elif light > -0.05:
                    col = wd[5]
                elif light > -0.45:
                    col = wd[4]
                else:
                    col = wd[2]
                put_px(img, x, y, col)

    # Small hazel leaf sprouting near top bend of branch for lively silhouette
    leaf_pts = [(8, 4), (9, 3), (10, 3), (11, 4), (10, 5), (9, 5)]
    for lx, ly in leaf_pts:
        put_px(img, lx, ly, fol[0])
    put_px(img, 9, 4, fol[5])
    put_px(img, 10, 4, fol[4])
    put_px(img, 8, 3, fol[0])
    put_px(img, 7, 3, fol[0])
    put_px(img, 8, 4, fol[4])

    # Twine rope wrapping the branch at x=19..21 and hanging down to the acorn cap stem
    for ry in range(4, 8):
        put_px(img, 19, ry, strw[0])
        put_px(img, 20, ry, strw[4] if ry < 6 else strw[2])
        put_px(img, 21, ry, strw[0])
    for ry in range(8, 13):
        put_px(img, 19, ry, strw[0])
        put_px(img, 20, ry, strw[4] if ry % 2 == 0 else strw[3])
        put_px(img, 21, ry, strw[0])

    # Acorn punching bag hanging at cx=20:
    # 1) Polished smooth brown nut body (lower part, y=17..32)
    nut_cx = 20.0
    nut_mask = [[False] * w for _ in range(h)]
    for y in range(17, 33):
        t = (y - 17.0) / 14.5  # 0 at cap rim, 1 at bottom point
        if t <= 1.0:
            # Plump acorn silhouette tapering to a small nib at bottom
            rx = 6.4 * math.sin(t * 0.72 * math.pi + 0.24 * math.pi)
            if t > 0.85:
                rx = max(0.8, rx * (1.0 - (t - 0.85) * 2.2))
            for x in range(w):
                if abs(x - nut_cx) <= rx:
                    nut_mask[y][x] = True
    # Small bottom acorn point nib
    nut_mask[32][20] = True
    nut_mask[33][20] = True

    for y in range(h):
        for x in range(w):
            if not nut_mask[y][x]:
                continue
            if has_neighbor_outside(nut_mask, x, y, w, h):
                put_px(img, x, y, flw[0])
            else:
                nx = (x - nut_cx) / 6.2
                ny = (y - 23.5) / 8.0
                # Glossy polished specular highlight on upper-left curve
                spec_d = math.hypot(nx + 0.42, ny + 0.28)
                light = -0.7 * nx - 0.45 * ny
                if spec_d < 0.28:
                    col = cha[7]
                elif spec_d < 0.48:
                    col = flw[5]
                elif light > 0.22:
                    col = flw[4]
                elif light > -0.18:
                    col = flw[3]
                elif light > -0.52:
                    col = flw[2]
                else:
                    col = flw[1]
                # Dark rim shadow directly beneath overhanging acorn cap
                if y <= 19:
                    col = flw[1] if nx > -0.2 else flw[2]
                put_px(img, x, y, col)

    # Extra crisp vertical shine pixels so "polished brown acorn" reads unmistakably at 1x
    put_px(img, 17, 21, cha[7])
    put_px(img, 17, 22, cha[7])
    put_px(img, 17, 23, flw[5])
    put_px(img, 18, 21, flw[5])

    # 2) Textured scaly acorn cap on top (3/4 top-down dome + visible top ring around stem, y=12..19)
    cap_mask = [[False] * w for _ in range(h)]
    for y in range(12, 20):
        for x in range(w):
            # Dome with slightly wider scalloped brim at y=16..18
            in_dome = ((x - nut_cx) / 7.3) ** 2 + ((y - 16.5) / 4.2) ** 2 <= 1.0 and y <= 18
            # Overhanging 3/4 lower rim curving forward
            rim_y = 17.2 + 1.4 * math.sqrt(max(0.0, 1.0 - ((x - nut_cx) / 7.3) ** 2))
            in_rim = abs(x - nut_cx) <= 7.2 and 15 <= y <= rim_y
            if in_dome or in_rim:
                cap_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not cap_mask[y][x]:
                continue
            if has_neighbor_outside(cap_mask, x, y, w, h):
                put_px(img, x, y, dwd[0])
            else:
                nx = (x - nut_cx) / 7.2
                ny = (y - 15.5) / 3.8
                # Checkerboard scaly cupule texture
                checker = ((x + y) % 2 == 0)
                if ny < -0.25:
                    # Visible 3/4 top plane of the cap
                    col = wd[5] if (nx < 0.2 and checker) else (wd[4] if nx < 0.35 else dwd[4])
                else:
                    if nx < -0.3:
                        col = wd[5] if checker else dwd[4]
                    elif nx < 0.25:
                        col = dwd[5] if checker else dwd[3]
                    else:
                        col = dwd[3] if checker else dwd[1]
                put_px(img, x, y, col)

    # Cap stem nub joining rope into top center of acorn cap
    put_px(img, 19, 12, dwd[0])
    put_px(img, 20, 12, wd[4])
    put_px(img, 21, 12, dwd[0])
    put_px(img, 20, 13, wd[5])

    return img


def make_fairy_seed_drum_kit():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wd = RAMPS["wood"]
    ced = RAMPS["cedar"]
    dwd = RAMPS["darkwood"]
    cha = RAMPS["cha"]
    crm = RAMPS["cream"]
    yel = RAMPS["yellow"]
    fol = RAMPS["foliage"]
    ink = RAMPS["ink"]

    # Ground contact shadow spanning bass drum, twig stand legs & cymbal stand
    fill_ellipse(img, 23.5, 28.2, 18.5, 3.2, ink[0])
    fill_ellipse(img, 22.0, 27.8, 15.0, 2.4, ink[1])

    def draw_twig(x0, y0, x1, y1):
        # 3px thick shaded twig segment with wood[0] outline and cedar/wood inner highlight
        steps = max(abs(x1 - x0), abs(y1 - y0), 1) * 2
        pts = []
        for s in range(steps + 1):
            t = s / float(steps)
            pts.append((int(round(x0 + (x1 - x0) * t)), int(round(y0 + (y1 - y0) * t))))
        for px, py in pts:
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if abs(dx) + abs(dy) <= 2:
                        put_px(img, px + dx, py + dy, wd[0])
        for px, py in pts:
            put_px(img, px, py, wd[5])
            put_px(img, px - 1, py, ced[4] if abs(y1 - y0) >= abs(x1 - x0) else wd[4])
            if abs(x1 - x0) > abs(y1 - y0):
                put_px(img, px, py - 1, ced[4])

    # Twig rack frame behind and flanking the drums:
    # Left tripod leg & upright
    draw_twig(9, 27, 13, 21)
    draw_twig(13, 21, 13, 10)
    draw_twig(13, 21, 16, 26)
    # Crossbar holding the two acorn-cup tom drums
    draw_twig(13, 12, 33, 12)
    # Right upright & cymbal boom branch projecting to the right
    draw_twig(33, 26, 33, 9)
    draw_twig(33, 21, 38, 27)
    draw_twig(33, 13, 41, 9)

    # Tiny green sprout bud on left twig upright for fairy woodland charm
    put_px(img, 10, 9, fol[0])
    put_px(img, 11, 8, fol[0])
    put_px(img, 11, 10, fol[0])
    put_px(img, 12, 9, fol[0])
    put_px(img, 11, 9, fol[5])

    # Large walnut bass drum facing forward in 3/4 view (centered at x=22):
    # First draw the ridged walnut shell behind/above the front drumhead so its 3/4 top curve is clearly visible!
    shell_mask = [[False] * w for _ in range(h)]
    scx, scy = 22.0, 19.2
    srx, sry = 8.8, 8.2
    for y in range(10, 29):
        for x in range(12, 33):
            # Slightly elongated 3/4 walnut barrel extending up/back behind front head
            in_back = ((x - scx) / srx) ** 2 + ((y - (scy - 1.8)) / (sry - 0.4)) ** 2 <= 1.0
            in_front = ((x - scx) / (srx - 0.3)) ** 2 + ((y - (scy + 0.8)) / (sry - 0.5)) ** 2 <= 1.0
            if in_back or in_front:
                shell_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not shell_mask[y][x]:
                continue
            if has_neighbor_outside(shell_mask, x, y, w, h):
                put_px(img, x, y, wd[0])
            else:
                nx = (x - scx) / srx
                ny = (y - 18.0) / sry
                # Walnut shell longitudinal ribs & convoluted texture along the visible top plane
                rib = (int(round((x - scx) * 1.1 + (y - 12) * 0.35)) % 3 == 0)
                if abs(x - scx) <= 0.7:
                    # Characteristic raised central walnut seam ridge along top
                    col = ced[5] if ny < 0 else wd[5]
                elif ny < -0.25:
                    col = (ced[4] if not rib else wd[3]) if nx < 0.2 else (wd[4] if not rib else wd[2])
                else:
                    col = wd[3] if nx < 0 else wd[1]
                put_px(img, x, y, col)

    # Front bass drumhead facing forward (taut cream seed-skin head framed by walnut hoop rim)
    hcx, hcy = 22.0, 21.2
    hrx, hry = 7.6, 6.8
    for y in range(13, 29):
        for x in range(13, 32):
            d = math.sqrt(((x - hcx) / hrx) ** 2 + ((y - hcy) / hry) ** 2)
            if d <= 1.03:
                if d > 0.87:
                    # Outer dark outline of walnut hoop
                    put_px(img, x, y, wd[0])
                elif d > 0.72:
                    # Wooden walnut hoop rim around drumhead
                    put_px(img, x, y, ced[4] if (x - hcx + y - hcy) < 0 else wd[3])
                else:
                    # Taut pale drumhead skin with subtle radial shading & fairy seed emblem
                    nx = (x - hcx) / (hrx * 0.72)
                    ny = (y - hcy) / (hry * 0.72)
                    light = -0.5 * nx - 0.6 * ny
                    if d > 0.60:
                        col = crm[3] if light < 0 else crm[4]
                    elif light > 0.25:
                        col = crm[6]
                    elif light > -0.2:
                        col = crm[5]
                    else:
                        col = crm[4]
                    put_px(img, x, y, col)

    # Subtle decorative resonance ring / central beater wear spot on bass drumhead
    fill_ellipse(img, 22.0, 21.2, 2.2, 2.0, crm[4])
    fill_ellipse(img, 21.7, 20.9, 1.3, 1.2, crm[5])

    # Small twig spurs bracing the front bottom corners of the walnut bass drum
    for sx, dx in ((15, -1), (29, 1)):
        put_px(img, sx, 27, wd[0])
        put_px(img, sx + dx, 28, wd[0])
        put_px(img, sx, 26, wd[4])
        put_px(img, sx + dx, 27, ced[4])

    # Two smaller acorn-cup tom drums mounted above the walnut bass drum:
    # Left high tom at (17, 9), right mid tom at (27, 10)
    def draw_acorn_tom(tcx, tcy, trx, try_top, cup_depth):
        tom_mask = [[False] * w for _ in range(h)]
        for y in range(int(tcy - try_top - 1), int(tcy + cup_depth + 3)):
            for x in range(int(tcx - trx - 2), int(tcx + trx + 3)):
                if 0 <= x < w and 0 <= y < h:
                    # Top drumhead ellipse
                    in_head = ((x - tcx) / trx) ** 2 + ((y - tcy) / try_top) ** 2 <= 1.0
                    # Rounded scaly acorn cup body below head tapering to bottom stem nub
                    if y >= tcy:
                        t = (y - tcy) / float(cup_depth)
                        if t <= 1.0:
                            crx = trx * math.sqrt(max(0.0, 1.0 - 0.72 * (t ** 1.7)))
                            if abs(x - tcx) <= crx:
                                in_head = True
                    if in_head:
                        tom_mask[y][x] = True

        for y in range(h):
            for x in range(w):
                if not tom_mask[y][x]:
                    continue
                if has_neighbor_outside(tom_mask, x, y, w, h):
                    put_px(img, x, y, dwd[0])
                else:
                    d_head = math.sqrt(((x - tcx) / (trx - 0.7)) ** 2 + ((y - tcy) / (try_top - 0.5)) ** 2)
                    if d_head <= 1.0:
                        # Visible 3/4 top drumhead plane!
                        nx = (x - tcx) / trx
                        ny = (y - tcy) / try_top
                        if d_head > 0.78:
                            col = crm[3]
                        elif -0.5 * nx - 0.6 * ny > 0.05:
                            col = crm[6]
                        else:
                            col = crm[5]
                        put_px(img, x, y, col)
                    else:
                        # Scaly acorn-cup shell body
                        nx = (x - tcx) / trx
                        checker = ((x + y) % 2 == 0)
                        if y <= tcy + 1:
                            # Rim between drumhead and cup
                            col = cha[5] if nx < 0.2 else cha[3]
                        elif nx < -0.25:
                            col = cha[5] if checker else dwd[4]
                        elif nx < 0.25:
                            col = dwd[5] if checker else dwd[3]
                        else:
                            col = dwd[3] if checker else dwd[1]
                        put_px(img, x, y, col)

    draw_acorn_tom(17.0, 7.5, 4.6, 2.3, 4.8)
    draw_acorn_tom(27.0, 8.2, 5.2, 2.5, 5.2)

    # Flat gold leaf cymbal projecting horizontally/3-4 from the right side of the twig frame
    # Leaf extends from mount at x=33, y=9 out to pointed leaf tip at x=46, y=8
    leaf_mask = [[False] * w for _ in range(h)]
    for y in range(4, 14):
        for x in range(32, 47):
            # Parameter u along leaf axis from base (33, 9.2) to tip (46, 8.2)
            u = ((x - 33.0) * 13.0 + (y - 9.2) * (-1.0)) / 170.0
            if -0.06 <= u <= 1.0:
                u_clamped = max(0.0, min(1.0, u))
                # Leaf centerline with gentle curve
                cy_line = 9.2 - 1.0 * u_clamped - 0.4 * math.sin(u_clamped * math.pi)
                # Broad rounded leaf belly tapering to sharp flat leaf point at right
                half_h = 3.3 * math.sin(math.pow(u_clamped, 0.72) * math.pi)
                # Subtle serrated leaf edge
                serr = 0.25 * math.sin(u_clamped * 22.0) if 0.15 < u_clamped < 0.88 else 0.0
                if abs(y - cy_line) <= half_h + serr:
                    leaf_mask[y][x] = True

    # Add 1px 3/4 lower edge thickness to gold leaf cymbal so it reads solid and crisp
    leaf_full = [[leaf_mask[y][x] or (y > 0 and leaf_mask[y - 1][x]) for x in range(w)] for y in range(h)]

    for y in range(h):
        for x in range(w):
            if not leaf_full[y][x]:
                continue
            if has_neighbor_outside(leaf_full, x, y, w, h):
                put_px(img, x, y, yel[0])
            elif not leaf_mask[y][x]:
                # Lower 3/4 rim thickness of gold leaf
                put_px(img, x, y, yel[2])
            else:
                u = max(0.0, min(1.0, (x - 33.0) / 13.0))
                cy_line = 9.2 - 1.0 * u - 0.4 * math.sin(u * math.pi)
                dy = y - cy_line
                # Metallic golden sheen + central leaf midrib vein
                if abs(dy) < 0.55 and 34 <= x <= 44:
                    col = yel[5] if x < 41 else yel[4]
                elif dy < -0.5:
                    # Upper half of flat top surface catches bright top-left light & metallic diagonal sheen
                    col = yel[5] if (x + y) % 4 != 0 else yel[4]
                else:
                    col = yel[4] if ((x - y) % 4 == 0) else yel[3]
                put_px(img, x, y, col)

    # Cymbal mounting pin / tiny seed nut holding the gold leaf cymbal onto the twig arm at (35, 8)
    put_px(img, 35, 8, wd[0])
    put_px(img, 35, 7, yel[5])
    put_px(img, 36, 8, yel[2])

    # Tiny seed-pod bass pedal beater in front center of walnut bass drum (x=22, y=25..28)
    put_px(img, 22, 23, wd[0])
    put_px(img, 21, 23, crm[6])
    put_px(img, 22, 24, crm[5])
    put_px(img, 22, 25, wd[4])
    put_px(img, 22, 26, wd[3])
    put_px(img, 22, 27, wd[5])
    put_px(img, 23, 27, wd[4])
    put_px(img, 21, 27, wd[0])
    put_px(img, 24, 27, wd[0])
    put_px(img, 22, 28, wd[0])
    put_px(img, 23, 28, wd[0])

    return img


def validate_sprite(img, expected_size, sprite_id):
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
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lily-pad-bath-screen", (48, 32), make_lily_pad_bath_screen()),
        ("fa-acorn-punching-bag", (32, 48), make_acorn_punching_bag()),
        ("fa-fairy-seed-drum-kit", (48, 32), make_fairy_seed_drum_kit()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()