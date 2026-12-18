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


RAMP = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGBS = {
    (c[0], c[1], c[2]) for shades in RAMP.values() for c in shades
}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def fill_ellipse(img, cx, cy, rx, ry, color):
    w, h = img.size
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(w - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(h - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                img.putpixel((x, y), color)


def is_border_pixel(mask, x, y, w, h):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def draw_carrot_leg(img, x0, y0, r0, x1, y1, r1, groove_rows):
    w, h = img.size
    mask = [[False] * w for _ in range(h)]
    samples = []
    steps = 48
    for i in range(steps + 1):
        t = i / steps
        sx = x0 + (x1 - x0) * t
        sy = y0 + (y1 - y0) * t
        # Slightly plump upper-middle taper for chunky carved carrot feel
        r = r0 * (1.0 - t) + r1 * t + 0.35 * math.sin(t * math.pi)
        samples.append((sx, sy, r, t))

    for y in range(h):
        for x in range(w):
            for sx, sy, r, _ in samples:
                if (x - sx) ** 2 + (y - sy) ** 2 <= r * r:
                    mask[y][x] = True
                    break

    ax = x1 - x0
    ay = y1 - y0
    alen = math.hypot(ax, ay) or 1.0
    # Perpendicular vector pointing toward bottom-right / right side
    px = ay / alen
    py = -ax / alen
    if px < 0:
        px, py = -px, -py

    org = RAMP["orange"]
    interior = {}
    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            if is_border_pixel(mask, x, y, w, h):
                img.putpixel((x, y), org[0])
                continue
            # Closest spine point
            best_d = 1e9
            best_s = samples[0]
            for s in samples:
                d = (x - s[0]) ** 2 + (y - s[1]) ** 2
                if d < best_d:
                    best_d = d
                    best_s = s
            sx, sy, r, t = best_s
            side = ((x - sx) * px + (y - sy) * py) / max(r, 1.0)
            # Top-left light shading
            if t < 0.16:
                idx = 2 if side < 0.1 else 1
            elif side < -0.36:
                idx = 5 if 0.22 <= t <= 0.58 else 4
            elif side < 0.08:
                idx = 4 if t < 0.65 else 3
            elif side < 0.45:
                idx = 3 if t < 0.75 else 2
            else:
                idx = 2 if t < 0.45 else 1
            interior[(x, y)] = (idx, side)
            img.putpixel((x, y), org[idx])

    # Carved horizontal carrot root creases
    for gy, side_bias in groove_rows:
        for (x, y), (idx, side) in list(interior.items()):
            if y == gy and (
                (side_bias <= 0 and side <= 0.25)
                or (side_bias > 0 and side >= -0.25)
            ):
                img.putpixel((x, y), org[max(1, idx - 2)])
                if (x, y + 1) in interior:
                    nidx = min(5, interior[(x, y + 1)][0] + 1)
                    img.putpixel((x, y + 1), org[nidx])


def make_carrot_bunch_seat():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pav = RAMP["pavement"]
    fol = RAMP["foliage"]
    ced = RAMP["cedar"]

    # Soft opaque ground contact shadows under splayed stool footprint
    fill_ellipse(img, 15.5, 28.0, 10.2, 2.1, pav[1])
    fill_ellipse(img, 6.0, 27.6, 3.3, 1.4, pav[1])
    fill_ellipse(img, 25.0, 27.6, 3.3, 1.4, pav[1])
    fill_ellipse(img, 15.5, 29.3, 3.8, 1.4, pav[1])
    fill_ellipse(img, 5.8, 27.7, 2.1, 0.9, pav[0])
    fill_ellipse(img, 25.2, 27.7, 2.1, 0.9, pav[0])
    fill_ellipse(img, 15.5, 29.4, 2.5, 0.9, pav[0])

    # Three splayed chunky carved orange carrot legs
    draw_carrot_leg(img, 11.2, 13.8, 3.8, 5.8, 27.0, 1.8, [(19, -1), (23, 1)])
    draw_carrot_leg(img, 19.8, 13.8, 3.8, 25.2, 27.0, 1.8, [(19, 1), (23, -1)])
    draw_carrot_leg(img, 15.5, 14.5, 4.1, 15.5, 28.8, 1.9, [(20, -1), (24, 1)])

    # Green carrot shoulders meeting beneath the round seat
    gmask = [[False] * w for _ in range(h)]
    blobs = [
        # Left shoulder crown + downward carved sepals
        (10.2, 13.6, 3.9, 2.4),
        (8.3, 15.3, 1.7, 1.8),
        (10.9, 15.8, 1.8, 1.8),
        # Right shoulder crown + sepals
        (20.8, 13.6, 3.9, 2.4),
        (20.1, 15.8, 1.8, 1.8),
        (22.7, 15.3, 1.7, 1.8),
        # Center-front shoulder meeting both sides beneath seat
        (15.5, 14.4, 4.6, 2.7),
        (13.5, 16.5, 1.8, 1.9),
        (15.5, 17.0, 1.9, 2.0),
        (17.5, 16.5, 1.8, 1.9),
    ]
    for y in range(h):
        for x in range(w):
            for cx, cy, rx, ry in blobs:
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    gmask[y][x] = True
                    break

    for y in range(h):
        for x in range(w):
            if not gmask[y][x]:
                continue
            if is_border_pixel(gmask, x, y, w, h):
                img.putpixel((x, y), fol[0])
                continue
            # Seat overhang cast shadow & meeting creases between the 3 shoulders
            if y <= 13:
                sh = 1
            elif x in (12, 19) and y <= 16:
                sh = 1
            elif x < 12:
                sh = 5 if (x <= 9 and y in (14, 15)) else (4 if x <= 10 else 3)
            elif x <= 18:
                if x <= 15 and y in (15, 16):
                    sh = 5
                elif x <= 16:
                    sh = 4
                else:
                    sh = 3
            else:
                sh = 4 if (x <= 21 and y == 15) else (3 if x <= 22 else 2)
            img.putpixel((x, y), fol[sh])

    # Round pale wood seat in 3/4 top-down perspective (top plane ~34% of height)
    smask = [[False] * w for _ in range(h)]
    top_cy = 6.2
    bot_cy = 9.0
    rx_s = 11.6
    ry_s = 4.2
    for y in range(h):
        for x in range(w):
            for k in range(15):
                cy = top_cy + (bot_cy - top_cy) * (k / 14.0)
                if ((x - 15.5) / rx_s) ** 2 + ((y - cy) / ry_s) ** 2 <= 1.0:
                    smask[y][x] = True
                    break

    for y in range(h):
        for x in range(w):
            if not smask[y][x]:
                continue
            if is_border_pixel(smask, x, y, w, h):
                img.putpixel((x, y), ced[0])
                continue

            in_top = ((x - 15.5) / (rx_s - 0.9)) ** 2 + (
                (y - top_cy) / (ry_s - 0.85)
            ) ** 2 <= 1.0
            front_rim_y = top_cy + (ry_s - 0.85) * math.sqrt(
                max(0.0, 1.0 - ((x - 15.5) / (rx_s - 0.9)) ** 2)
            )

            if in_top:
                # Top plane lit from top-left with curved pale wood grain rings
                d_light = (x - 15.5) * 0.55 + (y - top_cy) * 1.15
                ring_r = math.hypot((x - 15.5) * 0.55, (y - top_cy) * 1.35)
                if d_light < -2.2:
                    idx = 6
                elif d_light < 2.6:
                    idx = 5
                else:
                    idx = 4
                # Subtle turned wood grain arcs
                if abs(ring_r - 2.3) < 0.36 or abs(ring_r - 4.4) < 0.34:
                    idx = max(4, idx - 1)
                img.putpixel((x, y), ced[idx])
            elif abs(y - front_rim_y) <= 0.75 and y >= top_cy:
                # Crisp beveled front rim catch-light separating top plane from front slab
                if x < 16:
                    img.putpixel((x, y), ced[6])
                elif x < 22:
                    img.putpixel((x, y), ced[5])
                else:
                    img.putpixel((x, y), ced[4])
            else:
                # Cylindrical front face of thick wooden seat slab
                nx = (x - 15.5) / rx_s
                if nx < -0.45:
                    idx = 4
                elif nx < 0.05:
                    idx = 3
                elif nx < 0.48:
                    idx = 2
                else:
                    idx = 1
                img.putpixel((x, y), ced[idx])

    return img


def make_jug_nesting_cradle():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pav = RAMP["pavement"]
    stw = RAMP["straw"]
    blu = RAMP["blue"]
    wht = RAMP["white"]

    # Ground contact shadow
    fill_ellipse(img, 14.2, 29.0, 10.2, 1.6, pav[1])
    fill_ellipse(img, 14.2, 29.1, 7.6, 1.0, pav[0])

    # Back half of wicker basket rim visible behind cobalt jug neck
    bmask = [[False] * w for _ in range(h)]
    for y in range(8, 17):
        for x in range(2, 27):
            d = ((x - 14.0) / 11.2) ** 2 + ((y - 13.0) / 3.3) ** 2
            if d <= 1.0 and y <= 14:
                bmask[y][x] = True
    for y in range(h):
        for x in range(w):
            if not bmask[y][x]:
                continue
            if is_border_pixel(bmask, x, y, w, h):
                img.putpixel((x, y), stw[0])
            else:
                if y <= 11:
                    img.putpixel((x, y), stw[4] if x < 11 else stw[3])
                else:
                    img.putpixel((x, y), stw[1])

    # Cobalt jug body + side loop handle
    jmask = [[False] * w for _ in range(h)]
    for y in range(7, 25):
        if y <= 9:
            rx = 5.3
        elif y <= 13:
            t = (y - 9) / 4.0
            rx = 5.3 + 3.4 * math.sin(t * math.pi * 0.5)
        else:
            rx = 8.7 - 0.15 * max(0, y - 18)
        for x in range(w):
            if abs(x - 14.2) <= rx:
                jmask[y][x] = True

    # Loop handle polyline extending to the right (x=20..29, y=7..20)
    h_pts = [
        (19.2, 8.4),
        (22.5, 7.8),
        (26.0, 8.6),
        (27.8, 10.8),
        (28.0, 14.2),
        (26.8, 17.4),
        (24.0, 19.0),
        (20.6, 18.8),
    ]
    hmask = [[False] * w for _ in range(h)]
    for idx_seg in range(len(h_pts) - 1):
        ax, ay = h_pts[idx_seg]
        bx, by = h_pts[idx_seg + 1]
        for s in range(17):
            t = s / 16.0
            px = ax + (bx - ax) * t
            py = ay + (by - ay) * t
            for y in range(max(0, int(py - 3)), min(h, int(py + 4))):
                for x in range(max(0, int(px - 3)), min(w, int(px + 4))):
                    if (x - px) ** 2 + (y - py) ** 2 <= 1.68 ** 2:
                        hmask[y][x] = True

    comb_jug = [[jmask[y][x] or hmask[y][x] for x in range(w)] for y in range(h)]

    for y in range(h):
        for x in range(w):
            if not comb_jug[y][x]:
                continue
            if is_border_pixel(comb_jug, x, y, w, h):
                img.putpixel((x, y), blu[0])
                continue
            if jmask[y][x]:
                nx = (x - 14.2) / 8.5
                if y <= 8:
                    sh = 2 if nx < 0 else 1
                elif -0.68 <= nx <= -0.32 and 10 <= y <= 13:
                    sh = 5  # Glossy cobalt ceramic highlight
                elif nx < -0.18:
                    sh = 4
                elif nx < 0.25:
                    sh = 3
                elif nx < 0.60:
                    sh = 2
                else:
                    sh = 1
                img.putpixel((x, y), blu[sh])
            else:
                # Loop handle interior ribbon shading
                if y <= 9:
                    sh = 5 if x <= 25 else 4
                elif y <= 13:
                    sh = 4 if x == 27 else 3
                elif y <= 16:
                    sh = 3 if x >= 27 else 2
                else:
                    sh = 2 if y <= 18 else 1
                img.putpixel((x, y), blu[sh])

    # Jug's white pouring lip above the straw rim (y=2..9, spout jutting front-left)
    wmask = [[False] * w for _ in range(h)]
    for y in range(2, 10):
        for x in range(5, 22):
            # Main 3/4 flared ceramic collar
            in_collar = False
            for k in range(8):
                cy = 4.8 + 2.5 * (k / 7.0)
                rx = 5.9 - 0.35 * (k / 7.0)
                ry = 2.2
                if ((x - 14.2) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    in_collar = True
                    break
            # Pinched white pouring lip extending top-left / front-left
            in_spout = ((x - 8.2) / 2.6) ** 2 + ((y - 5.2) / 1.95) ** 2 <= 1.0
            if in_collar or in_spout:
                wmask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not wmask[y][x]:
                continue
            if is_border_pixel(wmask, x, y, w, h):
                img.putpixel((x, y), wht[0])
                continue

            # Dark 3/4 hollow mouth & pouring channel inside the white lip
            in_hole = ((x - 14.4) / 3.9) ** 2 + ((y - 4.7) / 1.15) ** 2 <= 1.0
            in_channel = (8 <= x <= 11) and (y == 5)
            if in_hole or in_channel:
                if x <= 11:
                    img.putpixel((x, y), wht[1])
                elif x <= 15:
                    img.putpixel((x, y), wht[0])
                else:
                    img.putpixel((x, y), wht[2])
            else:
                # Glazed white ceramic rim & front collar shading
                if y <= 4 and x <= 15:
                    sh = 6
                elif x <= 10:
                    sh = 6 if y <= 6 else 5
                elif x <= 14:
                    sh = 5 if y <= 7 else 4
                elif x <= 17:
                    sh = 4 if y <= 6 else 3
                else:
                    sh = 2
                img.putpixel((x, y), wht[sh])

    # Broad front wicker basket with deep side notch on the right for the loop handle
    fmask = [[False] * w for _ in range(h)]
    rim_top = {}
    for x in range(2, 27):
        # Outer width at each y defines broad pot-bellied cradle
        t_ell = max(0.0, 1.0 - ((x - 14.0) / 11.6) ** 2)
        base_rim = 12.4 + 3.5 * math.sqrt(t_ell)
        # Deep U-shaped side notch centered around x=22.2 beneath the loop handle
        notch = 0.0
        if x >= 17:
            nd = (x - 22.3) / 3.1
            if abs(nd) < 1.35:
                notch = 6.2 * (math.cos(min(1.0, abs(nd) / 1.35) * math.pi * 0.5) ** 1.3)
        ry_val = int(round(base_rim + notch))
        rim_top[x] = ry_val

    for y in range(12, 29):
        if y <= 14:
            rx = 11.2
        elif y <= 21:
            rx = 12.2
        elif y <= 25:
            rx = 12.2 - (y - 21) * 0.65
        else:
            rx = 9.6 - (y - 25) * 0.65
        for x in range(2, 27):
            if abs(x - 14.0) <= rx and y >= rim_top.get(x, 99):
                fmask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not fmask[y][x]:
                continue
            if is_border_pixel(fmask, x, y, w, h):
                img.putpixel((x, y), stw[0])
                continue

            dy_rim = y - rim_top[x]
            nx = (x - 14.0) / 12.0

            # Base shade across broad round basket from top-left light
            if nx < -0.42:
                base_sh = 4
            elif nx < 0.08:
                base_sh = 3
            elif nx < 0.48:
                base_sh = 2
            else:
                base_sh = 1

            if dy_rim <= 2:
                # Thick rolled straw rim following the top edge AND deep side notch
                if dy_rim == 1:
                    sh = min(5, base_sh + 1)
                else:
                    sh = max(1, base_sh - 1)
            elif y == 27:
                # Braided foot ring at bottom of basket
                sh = min(5, base_sh + (1 if (x % 2 == 0) else 0))
            else:
                # Woven wicker basket texture (alternating horizontal & vertical strands)
                row_idx = (y - 15) // 2
                in_row_top = ((y - 15) % 2) == 0
                phase = (x + (row_idx % 2) * 2) % 4
                if phase == 0:
                    # Vertical warp tie pit
                    sh = max(1, base_sh - 1)
                elif phase in (1, 2) and in_row_top:
                    # Plump top edge of horizontal wicker strand
                    sh = min(5, base_sh + 1)
                else:
                    sh = base_sh
            img.putpixel((x, y), stw[sh])

    # Re-stamp outer right loop handle curve so it sits cleanly in front of far-right basket edge
    for y in range(7, 21):
        for x in range(21, 30):
            if not hmask[y][x]:
                continue
            if is_border_pixel(comb_jug, x, y, w, h):
                img.putpixel((x, y), blu[0])
            else:
                if y <= 9:
                    sh = 5 if x <= 25 else 4
                elif y <= 13:
                    sh = 4 if x == 27 else 3
                elif y <= 16:
                    sh = 3 if x >= 27 else 2
                else:
                    sh = 2 if y <= 18 else 1
                img.putpixel((x, y), blu[sh])

    return img


def draw_stubby_branch(img, x0, y0, x1, y1, r):
    w, h = img.size
    wd = RAMP["wood"]
    bmask = [[False] * w for _ in range(h)]
    steps = 24
    for i in range(steps + 1):
        t = i / steps
        px = x0 + (x1 - x0) * t
        py = y0 + (y1 - y0) * t
        rad = r + (0.25 if t > 0.75 else 0.0)
        for y in range(max(0, int(py - rad - 1)), min(h, int(py + rad + 2))):
            for x in range(max(0, int(px - rad - 1)), min(w, int(px + rad + 2))):
                if (x - px) ** 2 + (y - py) ** 2 <= rad * rad:
                    bmask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not bmask[y][x]:
                continue
            if is_border_pixel(bmask, x, y, w, h):
                img.putpixel((x, y), wd[0])
                continue
            # 3/4 end-knob cap highlight + top-lit wooden branch shaft
            d_tip = math.hypot(x - x1, y - y1)
            t_proj = ((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / max(
                1.0, (x1 - x0) ** 2 + (y1 - y0) ** 2
            )
            cy_line = y0 + (y1 - y0) * max(0.0, min(1.0, t_proj))
            if d_tip <= r - 0.2:
                sh = 5 if y <= y1 else 3
            elif y < cy_line - 0.2:
                sh = 5 if x < max(x0, x1) - 1 else 4
            elif y <= cy_line + 0.5:
                sh = 3
            else:
                sh = 2
            img.putpixel((x, y), wd[sh])


def draw_croissant(img, cx, cy, tilt):
    w, h = img.size
    org = RAMP["orange"]
    cmask = [[False] * w for _ in range(h)]
    samples = []
    steps = 80
    for i in range(steps + 1):
        t = -1.0 + 2.0 * (i / steps)
        # Crescent arc opening upward so both tips curl sharply upward
        theta = t * (0.73 * math.pi)
        sx = cx + 5.25 * math.sin(theta)
        sy = (cy - 1.15) + 3.25 * math.cos(theta) + tilt * t
        # Thick plump center belly tapering to crisp upward-curling crescent tips
        sr = 1.38 + 1.48 * (math.cos(t * math.pi * 0.5) ** 0.85)
        samples.append((sx, sy, sr, t))

    for y in range(h):
        for x in range(w):
            for sx, sy, sr, _ in samples:
                if (x - sx) ** 2 + (y - sy) ** 2 <= sr * sr:
                    cmask[y][x] = True
                    break

    for y in range(h):
        for x in range(w):
            if not cmask[y][x]:
                continue
            if is_border_pixel(cmask, x, y, w, h):
                img.putpixel((x, y), org[0])
                continue

            best_d = 1e9
            best_s = samples[0]
            for s in samples:
                d = (x - s[0]) ** 2 + (y - s[1]) ** 2
                if d < best_d:
                    best_d = d
                    best_s = s
            sx, sy, sr, t = best_s
            ny = (y - sy) / max(sr, 1.0)
            nx = (x - sx) / max(sr, 1.0)

            # 3/4 top-down lighting across thick rolled pastry volume
            light = -0.68 * ny - 0.30 * nx - 0.12 * t
            if light > 0.36:
                sh = 5
            elif light > 0.02:
                sh = 4
            elif light > -0.32:
                sh = 3
            elif light > -0.62:
                sh = 2
            else:
                sh = 1

            # Rolled laminated croissant segment folds
            at = abs(t)
            if abs(at - 0.27) < 0.055 or abs(at - 0.60) < 0.055:
                sh = max(1, sh - 2 if ny > -0.1 else sh - 1)

            img.putpixel((x, y), org[sh])


def make_croissant_tree():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    pav = RAMP["pavement"]
    wd = RAMP["wood"]

    # Ground contact shadow
    fill_ellipse(img, 15.5, 44.6, 11.0, 1.8, pav[1])
    fill_ellipse(img, 15.5, 44.8, 8.2, 1.1, pav[0])

    # Round 3/4 wooden base of the freestanding rack (y=37..45, x=5..26)
    base_mask = [[False] * w for _ in range(h)]
    top_bcy = 40.2
    bot_bcy = 42.2
    rx_b = 10.5
    ry_b = 3.2
    for y in range(36, 47):
        for x in range(4, 28):
            for k in range(11):
                cy = top_bcy + (bot_bcy - top_bcy) * (k / 10.0)
                if ((x - 15.5) / rx_b) ** 2 + ((y - cy) / ry_b) ** 2 <= 1.0:
                    base_mask[y][x] = True
                    break

    for y in range(h):
        for x in range(w):
            if not base_mask[y][x]:
                continue
            if is_border_pixel(base_mask, x, y, w, h):
                img.putpixel((x, y), wd[0])
                continue
            in_top = ((x - 15.5) / (rx_b - 0.9)) ** 2 + (
                (y - top_bcy) / (ry_b - 0.8)
            ) ** 2 <= 1.0
            if in_top:
                d_l = (x - 15.5) * 0.5 + (y - top_bcy) * 1.1
                # Cast shadow right/below central post junction
                if 16 <= x <= 20 and 40 <= y <= 42:
                    sh = 2
                elif d_l < -2.2:
                    sh = 6
                elif d_l < 1.2:
                    sh = 5
                elif d_l < 4.0:
                    sh = 4
                else:
                    sh = 3
                img.putpixel((x, y), wd[sh])
            else:
                nx = (x - 15.5) / rx_b
                if nx < -0.35:
                    sh = 4
                elif nx < 0.10:
                    sh = 3
                elif nx < 0.50:
                    sh = 2
                else:
                    sh = 1
                img.putpixel((x, y), wd[sh])

    # Central freestanding vertical wooden post + turned base collar + top finial knob
    # Base collar (x=13..18, y=38..41)
    draw.rectangle([13, 38, 18, 41], fill=wd[0])
    put(img, 14, 39, wd[5])
    put(img, 15, 39, wd[4])
    put(img, 16, 39, wd[3])
    put(img, 17, 39, wd[2])
    put(img, 14, 40, wd[4])
    put(img, 15, 40, wd[4])
    put(img, 16, 40, wd[2])
    put(img, 17, 40, wd[1])

    # Main vertical post shaft (x=14..17, y=5..38)
    for y in range(5, 39):
        put(img, 14, y, wd[0])
        put(img, 15, y, wd[5] if y % 7 != 0 else wd[4])
        put(img, 16, y, wd[3] if y % 7 != 0 else wd[2])
        put(img, 17, y, wd[0])

    # Turned 3/4 wooden finial knob at top of rack (y=1..5, x=13..18)
    fmask = [[False] * w for _ in range(h)]
    for y in range(1, 6):
        for x in range(13, 19):
            if ((x - 15.5) / 2.6) ** 2 + ((y - 3.1) / 2.2) ** 2 <= 1.0:
                fmask[y][x] = True
    for y in range(1, 6):
        for x in range(13, 19):
            if not fmask[y][x]:
                continue
            if is_border_pixel(fmask, x, y, w, h):
                put(img, x, y, wd[0])
            else:
                if y == 2:
                    put(img, x, y, wd[6] if x <= 15 else wd[5])
                elif y == 3:
                    put(img, x, y, wd[5] if x <= 15 else wd[3])
                else:
                    put(img, x, y, wd[3] if x <= 15 else wd[2])

    # Three stubby branches & three thick golden croissants with upward-curling tips at 3 heights
    # 1. Highest croissant (Upper-Left, tips around y=4..5)
    draw_stubby_branch(img, 14.5, 12.2, 5.8, 15.0, 1.85)
    draw_croissant(img, 8.8, 10.0, -0.25)

    # 2. Middle croissant (Mid-Right, tips around y=14..15)
    draw_stubby_branch(img, 16.5, 21.8, 25.4, 24.5, 1.85)
    draw_croissant(img, 22.4, 19.5, 0.25)

    # 3. Lowest croissant (Lower-Left, tips around y=23..24)
    draw_stubby_branch(img, 14.5, 31.2, 6.2, 34.0, 1.85)
    draw_croissant(img, 9.5, 29.0, -0.20)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(
            f"{sprite_id}: size must be {expected_size}, got {img.size}"
        )
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(
                    f"{sprite_id}: non-binary alpha {a} at ({x}, {y})"
                )
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) not in locked palette"
                )


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-carrot-bunch-seat", (32, 32), make_carrot_bunch_seat()),
        ("fa-market-jug-nesting-cradle", (32, 32), make_jug_nesting_cradle()),
        ("fa-market-croissant-tree", (32, 48), make_croissant_tree()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()