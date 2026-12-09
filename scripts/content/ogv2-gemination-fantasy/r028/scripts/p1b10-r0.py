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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


P = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGBS = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


def put_px(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def draw_contact_shadow(img, cx, cy, rx, ry):
    ink0 = P["ink"][0]
    ink1 = P["ink"][1]
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            if 0 <= x < img.width and 0 <= y < img.height:
                dx = (x - cx) / max(0.5, rx)
                dy = (y - cy) / max(0.5, ry)
                d2 = dx * dx + dy * dy
                if d2 <= 0.62:
                    img.putpixel((x, y), ink0)
                elif d2 <= 1.0:
                    if img.getpixel((x, y))[3] == 0:
                        img.putpixel((x, y), ink1)


def compute_edge_distances(mask, w, h):
    INF = 9999
    dist = [[INF] * w for _ in range(h)]
    queue = []
    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                dist[y][x] = 0
                queue.append((x, y))
            elif x == 0 or x == w - 1 or y == 0 or y == h - 1:
                dist[y][x] = 1
                queue.append((x, y))

    head = 0
    while head < len(queue):
        cx, cy = queue[head]
        head += 1
        nd = dist[cy][cx] + 1
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 0 <= nx < w and 0 <= ny < h and dist[ny][nx] > nd:
                dist[ny][nx] = nd
                queue.append((nx, ny))
    return dist


def build_bezier_leaf(w, h, p0, p1, p2, max_hw, heart=False, min_tip_hw=0.65):
    steps = 80
    samples = []
    for i in range(steps):
        t = i / (steps - 1)
        mt = 1.0 - t
        bx = mt * mt * p0[0] + 2.0 * mt * t * p1[0] + t * t * p2[0]
        by = mt * mt * p0[1] + 2.0 * mt * t * p1[1] + t * t * p2[1]
        tx = 2.0 * mt * (p1[0] - p0[0]) + 2.0 * t * (p2[0] - p1[0])
        ty = 2.0 * mt * (p1[1] - p0[1]) + 2.0 * t * (p2[1] - p1[1])
        tlen = math.hypot(tx, ty) or 1.0
        tx /= tlen
        ty /= tlen
        nx, ny = -ty, tx
        samples.append((t, bx, by, tx, ty, nx, ny))

    mask = [[False] * w for _ in range(h)]
    t_map = [[0.0] * w for _ in range(h)]
    u_map = [[0.0] * w for _ in range(h)]
    side_map = [[0.0] * w for _ in range(h)]
    norm_map = [[(0.0, -1.0)] * w for _ in range(h)]

    xs = [p0[0], p1[0], p2[0]]
    ys = [p0[1], p1[1], p2[1]]
    pad = int(max_hw + 3)
    x_min = max(0, int(min(xs)) - pad)
    x_max = min(w - 1, int(max(xs)) + pad)
    y_min = max(0, int(min(ys)) - pad)
    y_max = min(h - 1, int(max(ys)) + pad)

    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            px, py = x + 0.5, y + 0.5
            best_d2 = 1e9
            best_s = samples[0]
            for s in samples:
                dx = px - s[1]
                dy = py - s[2]
                d2 = dx * dx + dy * dy
                if d2 < best_d2:
                    best_d2 = d2
                    best_s = s

            t, bx, by, tx, ty, nx, ny = best_s
            dx = px - bx
            dy = py - by
            along = dx * tx + dy * ty
            if (t == 0.0 and along < -0.7) or (t == 1.0 and along > 0.75):
                continue

            d = math.sqrt(best_d2)
            side = dx * nx + dy * ny

            if heart:
                arch = math.sin(math.pi * min(1.0, (t + 0.04) / 1.04)) ** 0.62
                lobe = 0.30 * math.exp(-((t - 0.20) / 0.17) ** 2)
                taper = 1.0 - 0.32 * (t ** 1.5)
                hw = max_hw * (arch * taper + lobe)
                if 0.65 < t < 0.90:
                    hw = max(hw, 1.48 * (1.0 - (t - 0.65) / 0.42))
                if t >= 0.90:
                    hw = max(hw, min_tip_hw * (1.0 - 0.45 * (t - 0.90) / 0.10))
                if t < 0.11 and abs(side) < 1.05:
                    notch = 0.11 * (1.0 - abs(side) / 1.05)
                    if t < notch:
                        continue
            else:
                hw = max_hw * (math.sin(math.pi * (t ** 0.65)) ** 0.82) * (1.0 - 0.12 * t)
                if 0.12 < t < 0.88:
                    hw = max(hw, 1.05)
                elif t >= 0.88:
                    hw = max(hw, min_tip_hw * (1.0 - 0.35 * (t - 0.88) / 0.12))

            if d <= hw:
                mask[y][x] = True
                t_map[y][x] = t
                u_map[y][x] = side / max(0.35, hw)
                side_map[y][x] = side
                norm_map[y][x] = (nx, ny)

    tx_tip = int(round(p2[0] - 0.3))
    ty_tip = int(round(p2[1] - 0.3))
    if 0 <= tx_tip < w and 0 <= ty_tip < h:
        mask[ty_tip][tx_tip] = True
        t_map[ty_tip][tx_tip] = 1.0
        u_map[ty_tip][tx_tip] = 0.0

    dist = compute_edge_distances(mask, w, h)
    return mask, dist, t_map, u_map, norm_map


def draw_foliage_leaf(img, p0, p1, p2, max_hw, dark_bias=0, bright_flecks=False):
    w, h = img.size
    fol = P["foliage"]
    mask, dist, t_map, u_map, norm_map = build_bezier_leaf(
        w, h, p0, p1, p2, max_hw, heart=False, min_tip_hw=0.6
    )

    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            d = dist[y][x]
            if d == 1:
                img.putpixel((x, y), fol[0])
                continue

            t = t_map[y][x]
            u = u_map[y][x]
            nx, ny = norm_map[y][x]

            sx = u * nx
            sy = u * ny
            light = (-0.72 * sx - 0.72 * sy) + 0.35 * (1.0 - y / float(h)) - 0.22 * (x / float(w))

            if abs(u) < 0.22 and 0.12 < t < 0.84:
                shade_idx = 1 if dark_bias >= 1 else 2
            else:
                rib = 0.12 * math.sin(16.0 * t - 3.2 * abs(u))
                val = light + rib - 0.28 * dark_bias
                if val > 0.44:
                    shade_idx = 4
                elif val > 0.12:
                    shade_idx = 3
                elif val > -0.20:
                    shade_idx = 2
                else:
                    shade_idx = 1

            if bright_flecks and shade_idx >= 3 and ((x * 7 + y * 13) % 19 == 0) and d >= 3:
                shade_idx = min(5, shade_idx + 1)

            img.putpixel((x, y), fol[shade_idx])


def draw_stem(img, pts, thick=2):
    fol = P["foliage"]
    steps = 32
    coords = []
    for i in range(steps):
        t = i / (steps - 1)
        mt = 1.0 - t
        x = mt * mt * pts[0][0] + 2.0 * mt * t * pts[1][0] + t * t * pts[2][0]
        y = mt * mt * pts[0][1] + 2.0 * mt * t * pts[1][1] + t * t * pts[2][1]
        coords.append((int(round(x)), int(round(y))))

    body = set()
    for cx, cy in coords:
        body.add((cx, cy))
        if thick >= 2:
            body.add((cx + 1, cy))

    for cx, cy in body:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nb = (cx + ox, cy + oy)
            if nb not in body:
                put_px(img, nb[0], nb[1], fol[0])

    for cx, cy in body:
        if (cx - 1, cy) not in body:
            put_px(img, cx, cy, fol[3])
        else:
            put_px(img, cx, cy, fol[2])


def stamp_template(img, x0, y0, rows, cmap):
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != "." and ch in cmap:
                put_px(img, x0 + dx, y0 + dy, cmap[ch])


def draw_scalloped_petal(bloom_img, bloom_mask, lobes, base_pt, is_front_cup=False, shade_shift=0):
    w, h = bloom_img.size
    pk = P["pink"]

    pmask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            px, py = x + 0.5, y + 0.5
            for lcx, lcy, lrx, lry in lobes:
                dx = (px - lcx) / lrx
                dy = (py - lcy) / lry
                if dx * dx + dy * dy <= 1.0:
                    pmask[y][x] = True
                    break

    bx, by = base_pt
    avg_cx = sum(l[0] for l in lobes) / len(lobes)
    avg_cy = sum(l[1] for l in lobes) / len(lobes)

    dir_x = avg_cx - bx
    dir_y = avg_cy - by
    dlen = math.hypot(dir_x, dir_y) or 1.0
    dir_x /= dlen
    dir_y /= dlen

    for y in range(h):
        for x in range(w):
            if not pmask[y][x]:
                continue
            bloom_mask[y][x] = True

            has_out_free = False
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + ox, y + oy
                if not (0 <= nx < w and 0 <= ny < h) or not pmask[ny][nx]:
                    if is_front_cup:
                        if oy <= 0 or (abs(ox) == 1 and y <= avg_cy + 1.2):
                            has_out_free = True
                    else:
                        if ox * dir_x + oy * dir_y >= -0.15:
                            has_out_free = True

            if has_out_free:
                if is_front_cup:
                    cx_Check, cy_check = x, y - 1
                else:
                    cx_Check = int(round(x + dir_x))
                    cy_check = int(round(y + dir_y))
                if 0 <= cx_Check < w and 0 <= cy_check < h:
                    if bloom_mask[cy_check][cx_Check] and not pmask[cy_check][cx_Check]:
                        crease = pk[2] if (cx_Check < 18 and cy_check < 11) else pk[1]
                        bloom_img.putpixel((cx_Check, cy_check), crease)

            global_light = (19.0 - x) * 0.055 + (12.5 - y) * 0.065

            if is_front_cup:
                min_y = min(l[1] - l[3] for l in lobes)
                max_y = max(l[1] + l[3] for l in lobes)
                v = (y + 0.5 - min_y) / max(1.0, (max_y - min_y))
                if has_out_free and v < 0.48:
                    idx = 5 if (x < 21 and shade_shift >= 0) else 4
                elif v < 0.34:
                    idx = 4 if global_light + 0.1 * shade_shift > -0.15 else 3
                elif v < 0.68:
                    idx = 3 if global_light + 0.1 * shade_shift > -0.22 else 2
                else:
                    idx = 2 if (x < 17 and v < 0.85) else 1
            else:
                proj = ((x + 0.5 - bx) * dir_x + (y + 0.5 - by) * dir_y) / max(1.5, dlen + 2.2)
                if has_out_free:
                    idx = 5 if (global_light + 0.15 * shade_shift > -0.22) else 4
                else:
                    val = proj * 0.75 + global_light * 0.55 + 0.12 * shade_shift
                    if val > 0.72:
                        idx = 5
                    elif val > 0.38:
                        idx = 4
                    elif val > 0.05:
                        idx = 3
                    elif val > -0.25:
                        idx = 2
                    else:
                        idx = 1

            idx = max(1, min(5, idx))
            bloom_img.putpixel((x, y), pk[idx])


def make_pink_peony():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Soft opaque ground contact shadow
    draw_contact_shadow(img, 17.5, 28.2, 10.8, 2.2)
    draw_contact_shadow(img, 7.5, 26.5, 3.8, 1.5)

    # Back dark peony leaves
    draw_foliage_leaf(img, (13.0, 19.0), (8.5, 16.0), (4.5, 16.5), 2.5, dark_bias=1)
    draw_foliage_leaf(img, (23.0, 18.0), (27.0, 14.8), (30.2, 14.2), 2.6, dark_bias=1)

    # Stem curving out to the projecting left closed bud
    draw_stem(img, ((10.5, 19.5), (7.2, 18.0), (5.2, 14.8)), thick=2)

    # Low skirt of dark leaves beneath the bloom
    draw_foliage_leaf(img, (13.5, 21.0), (7.8, 22.2), (3.2, 24.8), 3.1, dark_bias=0)
    draw_foliage_leaf(img, (23.5, 20.5), (27.5, 21.8), (30.3, 24.2), 3.0, dark_bias=1)
    draw_foliage_leaf(img, (15.0, 21.5), (11.2, 25.2), (8.8, 28.8), 3.2, dark_bias=0)
    draw_foliage_leaf(img, (21.5, 21.5), (23.8, 25.2), (25.2, 28.5), 3.1, dark_bias=1)
    draw_foliage_leaf(img, (18.2, 21.5), (17.5, 25.5), (16.8, 29.0), 3.4, dark_bias=0)

    # Projecting round closed pink bud on the left with clasping green sepals
    bud_rows = [
        "..PPP..",
        ".P554P.",
        "P54243P",
        "P43232P",
        "PF432FP",
        ".Fd2bF.",
        "..FcbF.",
    ]
    bud_cmap = {
        "P": P["pink"][0],
        "1": P["pink"][1],
        "2": P["pink"][2],
        "3": P["pink"][3],
        "4": P["pink"][4],
        "5": P["pink"][5],
        "F": P["foliage"][0],
        "a": P["foliage"][1],
        "b": P["foliage"][2],
        "c": P["foliage"][3],
        "d": P["foliage"][4],
    }
    stamp_template(img, 1, 9, bud_rows, bud_cmap)

    # Large open pink peony bloom built with overlapping scalloped petals
    bloom_img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    bloom_mask = [[False] * 32 for _ in range(32)]
    center = (19.0, 11.8)

    # Tier 1: Outer back & side scalloped crown petals
    outer_petals = [
        ([(11.6, 7.6, 2.7, 2.6), (13.4, 5.8, 2.7, 2.5)], center, 1),
        ([(15.2, 4.9, 2.8, 2.5), (17.6, 4.4, 2.8, 2.5)], center, 1),
        ([(19.8, 4.4, 2.8, 2.5), (22.2, 4.9, 2.8, 2.5)], center, 0),
        ([(24.4, 5.8, 2.7, 2.5), (26.4, 7.6, 2.7, 2.6)], center, -1),
        ([(10.6, 10.4, 2.6, 2.6), (10.5, 12.8, 2.7, 2.6)], center, 1),
        ([(27.4, 10.4, 2.6, 2.6), (27.6, 12.9, 2.7, 2.6)], center, -1),
        ([(10.8, 15.0, 2.7, 2.6), (11.8, 17.2, 2.7, 2.5)], center, 0),
        ([(27.2, 15.2, 2.7, 2.6), (26.2, 17.4, 2.7, 2.5)], center, -1),
    ]
    for lobes, bpt, sh in outer_petals:
        draw_scalloped_petal(bloom_img, bloom_mask, lobes, bpt, is_front_cup=False, shade_shift=sh)

    # Tier 2: Mid-bowl overlapping scalloped petals (3/4 top plane)
    mid_petals = [
        ([(13.8, 7.8, 2.5, 2.3), (15.8, 6.8, 2.5, 2.3)], center, 1),
        ([(18.0, 6.5, 2.5, 2.3), (20.4, 6.5, 2.5, 2.3)], center, 1),
        ([(22.4, 6.9, 2.5, 2.3), (24.3, 8.0, 2.5, 2.3)], center, 0),
        ([(12.8, 10.6, 2.4, 2.4), (13.2, 12.8, 2.4, 2.4)], center, 1),
        ([(25.2, 10.8, 2.4, 2.4), (24.8, 13.0, 2.4, 2.4)], center, -1),
    ]
    for lobes, bpt, sh in mid_petals:
        draw_scalloped_petal(bloom_img, bloom_mask, lobes, bpt, is_front_cup=False, shade_shift=sh)

    # Tier 3: Inner ruffled crown scalloped petals on top
    inner_petals = [
        ([(15.8, 9.2, 2.2, 2.0), (17.6, 8.6, 2.2, 2.0)], (19.0, 11.5), 1),
        ([(20.4, 8.6, 2.2, 2.0), (22.2, 9.3, 2.2, 2.0)], (19.0, 11.5), 0),
        ([(15.2, 11.4, 2.1, 2.1), (16.4, 12.8, 2.2, 2.0)], (19.2, 11.5), 1),
        ([(22.8, 11.4, 2.1, 2.1), (21.6, 12.8, 2.2, 2.0)], (18.8, 11.5), -1),
        ([(17.8, 10.4, 1.9, 1.7), (19.8, 10.4, 1.9, 1.7)], (19.0, 12.2), 1),
    ]
    for lobes, bpt, sh in inner_petals:
        draw_scalloped_petal(bloom_img, bloom_mask, lobes, bpt, is_front_cup=False, shade_shift=sh)

    # Crisp ruffled center crevices + golden stamen peek deep inside the double crown
    pk = P["pink"]
    put_px(bloom_img, 18, 10, pk[1])
    put_px(bloom_img, 20, 10, pk[1])
    put_px(bloom_img, 19, 11, pk[1])
    put_px(bloom_img, 18, 11, P["yellow"][4])
    put_px(bloom_img, 19, 10, P["yellow"][3])
    put_px(bloom_img, 17, 9, pk[5])
    put_px(bloom_img, 20, 9, pk[5])
    put_px(bloom_img, 17, 11, pk[5])
    put_px(bloom_img, 21, 11, pk[4])

    # Tier 4: Front cupping petals showing 3/4 vertical front depth and scalloped upper lips
    front_mid_petals = [
        ([(13.4, 15.6, 2.5, 2.6), (15.8, 15.8, 2.5, 2.6)], (15.0, 19.5), 1),
        ([(22.2, 15.8, 2.5, 2.6), (24.6, 15.6, 2.5, 2.6)], (23.0, 19.5), -1),
        ([(17.5, 16.0, 2.5, 2.5), (20.3, 16.0, 2.5, 2.5)], (19.0, 19.8), 0),
    ]
    for lobes, bpt, sh in front_mid_petals:
        draw_scalloped_petal(bloom_img, bloom_mask, lobes, bpt, is_front_cup=True, shade_shift=sh)

    front_guard_petals = [
        ([(11.8, 18.4, 2.6, 2.8), (14.4, 19.0, 2.6, 2.8)], (13.5, 22.0), 1),
        ([(23.6, 19.0, 2.6, 2.8), (26.2, 18.4, 2.6, 2.8)], (24.5, 22.0), -1),
        (
            [(16.4, 19.6, 2.5, 2.9), (19.0, 19.8, 2.6, 2.9), (21.6, 19.6, 2.5, 2.9)],
            (19.0, 22.8),
            0,
        ),
    ]
    for lobes, bpt, sh in front_guard_petals:
        draw_scalloped_petal(bloom_img, bloom_mask, lobes, bpt, is_front_cup=True, shade_shift=sh)

    # Clean 1px outer silhouette outline in pink[0] around the peony bloom
    bloom_dist = compute_edge_distances(bloom_mask, 32, 32)
    for y in range(32):
        for x in range(32):
            if bloom_mask[y][x]:
                if bloom_dist[y][x] == 1:
                    img.putpixel((x, y), pk[0])
                else:
                    img.putpixel((x, y), bloom_img.getpixel((x, y)))

    return img


def make_calla_clump():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Soft ground contact shadow beneath leaf clump
    draw_contact_shadow(img, 16.0, 28.5, 10.5, 2.0)

    # Back broad green leaves framing the ivory blooms
    draw_foliage_leaf(img, (13.0, 22.0), (8.5, 13.0), (4.0, 5.0), 3.1, dark_bias=1)
    draw_foliage_leaf(img, (17.5, 22.0), (19.8, 12.5), (20.5, 3.2), 3.0, dark_bias=1)
    draw_foliage_leaf(img, (15.5, 23.0), (12.0, 16.5), (10.5, 11.0), 3.2, dark_bias=1)

    # Three upright curved green stems rising to uneven heights
    draw_stem(img, ((15.0, 24.0), (14.5, 18.0), (14.0, 12.0)), thick=2)
    draw_stem(img, ((18.0, 24.5), (22.5, 20.5), (25.0, 16.0)), thick=2)
    draw_stem(img, ((13.0, 25.0), (9.0, 22.8), (6.0, 20.0)), thick=2)

    # Mid-side broad arching calla leaves
    draw_foliage_leaf(
        img, (12.5, 23.5), (6.5, 20.5), (1.2, 22.5), 3.3, dark_bias=0, bright_flecks=True
    )
    draw_foliage_leaf(
        img, (19.0, 23.0), (25.5, 19.5), (30.2, 22.2), 3.4, dark_bias=0, bright_flecks=True
    )

    # Color map for ivory calla spathes, yellow spadix centers, and green calyces
    calla_cmap = {
        "0": P["cream"][0],
        "1": P["cream"][1],
        "2": P["cream"][2],
        "3": P["cream"][3],
        "4": P["cream"][4],
        "5": P["cream"][5],
        "6": P["cream"][6],
        "Y": P["yellow"][5],
        "y": P["yellow"][4],
        "o": P["yellow"][3],
        "d": P["yellow"][2],
        "G": P["foliage"][0],
        "g": P["foliage"][3],
        "s": P["foliage"][2],
    }

    # Tallest ivory calla bloom (center-back, top at y=1)
    calla_tall = [
        "..00......",
        ".06500....",
        ".0665400..",
        "065433450.",
        "0642Yy2450",
        "0652yo2340",
        "0563od3530",
        ".05652430.",
        ".04542320.",
        "..044320..",
        "..043210..",
        "...GgsG...",
    ]

    # Medium-height ivory calla bloom (right, top at y=5)
    calla_mid = [
        "......00..",
        "....00650.",
        "..0065540.",
        ".065433450",
        "0653Yy2340",
        "0652yo2340",
        "0563od3430",
        ".05425430.",
        ".04424320.",
        "..043320..",
        "..043210..",
        "...GgsG...",
    ]

    # Shortest ivory calla bloom (front-left, top at y=9)
    calla_low = [
        "...000....",
        "..06650...",
        ".0665440..",
        "065433350.",
        "0642Yy2450",
        "0652yo2340",
        "0563od2530",
        ".05652430.",
        ".04542320.",
        "..044320..",
        "..043210..",
        "...GgsG...",
    ]

    stamp_template(img, 10, 1, calla_tall, calla_cmap)
    stamp_template(img, 21, 5, calla_mid, calla_cmap)
    stamp_template(img, 2, 9, calla_low, calla_cmap)

    # Foreground broad green leaves draping forward in 3/4 view around the stems
    draw_foliage_leaf(
        img, (13.5, 24.2), (9.2, 26.2), (5.5, 28.8), 3.3, dark_bias=0, bright_flecks=True
    )
    draw_foliage_leaf(
        img, (18.5, 24.2), (22.8, 26.2), (26.5, 28.8), 3.3, dark_bias=1, bright_flecks=False
    )
    draw_foliage_leaf(
        img, (16.0, 23.8), (16.0, 26.5), (16.2, 29.2), 3.6, dark_bias=0, bright_flecks=True
    )

    return img


def draw_hosta_blade(img, leaf_occupancy, p0, p1, p2, max_hw, is_front=False):
    w, h = img.size
    crm = P["cream"]
    fol = P["foliage"]

    mask, dist, t_map, u_map, norm_map = build_bezier_leaf(
        w, h, p0, p1, p2, max_hw, heart=True, min_tip_hw=0.85
    )

    # Cast 1px shadow onto underlying overlapping leaf blades for crisp separation
    for y in range(h):
        for x in range(w):
            if mask[y][x]:
                for sx, sy in ((x, y + 1), (x + 1, y + 1)):
                    if 0 <= sx < w and 0 <= sy < h and not mask[sy][sx]:
                        if leaf_occupancy[sy][sx]:
                            img.putpixel((sx, sy), fol[0])

    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            leaf_occupancy[y][x] = True
            d = dist[y][x]
            t = t_map[y][x]
            u = u_map[y][x]
            nx, ny = norm_map[y][x]

            sx = u * nx
            sy = u * ny
            rim_light = (-0.75 * sx - 0.75 * sy) + 0.25 * (1.0 - y / float(h)) - 0.18 * (x / float(w))

            if d == 1:
                if is_front and y >= 12 and (y + 1 >= h or not mask[y + 1][x]):
                    img.putpixel((x, y), fol[0])
                else:
                    img.putpixel((x, y), crm[0])
            elif d == 2 or (t > 0.78 and d >= 2):
                if t > 0.80:
                    c_idx = 6 if x <= 20 else 5
                elif rim_light > 0.22:
                    c_idx = 6
                elif rim_light > -0.08:
                    c_idx = 5
                elif rim_light > -0.35:
                    c_idx = 4
                else:
                    c_idx = 3
                img.putpixel((x, y), crm[c_idx])
            else:
                if abs(u) < 0.18 and t < 0.78:
                    g_idx = 2 if rim_light > -0.1 else 1
                else:
                    vein = 0.15 * math.sin(15.0 * t - 3.6 * abs(u))
                    val = rim_light + vein
                    if val > 0.42:
                        g_idx = 4
                    elif val > 0.08:
                        g_idx = 3
                    elif val > -0.24:
                        g_idx = 2
                    else:
                        g_idx = 1
                img.putpixel((x, y), fol[g_idx])


def make_hosta_rosette():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # Ground-hugging contact shadow under overhanging sides and pointed front tips
    draw_contact_shadow(img, 15.5, 11.5, 12.8, 3.2)
    draw_contact_shadow(img, 15.5, 13.8, 4.5, 1.3)
    draw_contact_shadow(img, 6.0, 12.8, 3.8, 1.3)
    draw_contact_shadow(img, 25.5, 12.8, 3.8, 1.3)

    occ = [[False] * 32 for _ in range(16)]

    # 1. Back-center broad heart-shaped leaf
    draw_hosta_blade(img, occ, (15.5, 5.8), (15.2, 3.2), (14.5, 1.0), 5.6, is_front=False)

    # 2. Side-left broad heart-shaped leaf
    draw_hosta_blade(img, occ, (13.8, 5.8), (7.2, 4.2), (1.3, 6.8), 4.1, is_front=False)

    # 3. Side-right broad heart-shaped leaf
    draw_hosta_blade(img, occ, (17.2, 5.8), (23.8, 4.2), (29.7, 6.8), 4.1, is_front=False)

    # 4. Front-left overlapping broad heart-shaped leaf with pointed front tip
    draw_hosta_blade(img, occ, (14.2, 6.0), (9.2, 8.6), (4.5, 13.0), 4.4, is_front=True)

    # 5. Front-right overlapping broad heart-shaped leaf with pointed front tip
    draw_hosta_blade(img, occ, (16.8, 6.0), (21.8, 8.6), (26.5, 13.0), 4.4, is_front=True)

    # 6. Front-center overlapping broad heart-shaped leaf with pointed front tip
    draw_hosta_blade(img, occ, (15.5, 5.8), (15.5, 9.8), (15.5, 14.0), 5.4, is_front=True)

    # Crisp central rosette crown pocket where the 6 heart-shaped petioles converge
    put_px(img, 15, 5, P["foliage"][0])
    put_px(img, 16, 5, P["foliage"][0])
    put_px(img, 15, 6, P["foliage"][1])
    put_px(img, 16, 6, P["foliage"][1])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGBS:
                x = idx % expected_size[0]
                y = idx // expected_size[0]
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-garden-pink-peony", (32, 32), make_pink_peony()),
        ("fa-garden-calla-clump", (32, 32), make_calla_clump()),
        ("fa-garden-hosta-rosette", (32, 16), make_hosta_rosette()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()