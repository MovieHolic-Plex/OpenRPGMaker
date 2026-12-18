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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) + (255,) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGBS = {hex_to_rgb(c) for cols in PALETTE_HEX.values() for c in cols}


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h and col is not None:
        img.putpixel((x, y), col)


def put_if_empty(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h and img.getpixel((x, y))[3] == 0:
        img.putpixel((x, y), col)


def add_contact_shadow(img, max_y_margin=1, dx=1, dy=1):
    w, h = img.size
    src = img.load()
    core_pts = []
    soft_pts = []
    for y in range(h):
        for x in range(w):
            if src[x, y][3] == 255:
                ny = y + dy
                nx = x + dx
                if 0 <= y + 1 < h and src[x, y + 1][3] == 0 and y + 1 <= h - max_y_margin:
                    core_pts.append((x, y + 1))
                if 0 <= nx < w and 0 <= ny < h and src[nx, ny][3] == 0 and ny <= h - max_y_margin:
                    soft_pts.append((nx, ny))
    for x, y in soft_pts:
        put_if_empty(img, x, y, PAL["ink"][1])
    for x, y in core_pts:
        if 0 <= x < w and 0 <= y < h and img.getpixel((x, y)) in ((0, 0, 0, 0), PAL["ink"][1]):
            img.putpixel((x, y), PAL["ink"][0])


def sample_polyline_smooth(ctrl_pts, steps=140):
    """Catmull-Rom / quadratic-blended smooth curve through control points (x, y, r)."""
    n = len(ctrl_pts)
    if n == 2:
        samples = []
        for i in range(steps + 1):
            t = i / steps
            x = ctrl_pts[0][0] * (1 - t) + ctrl_pts[1][0] * t
            y = ctrl_pts[0][1] * (1 - t) + ctrl_pts[1][1] * t
            r = ctrl_pts[0][2] * (1 - t) + ctrl_pts[1][2] * t
            samples.append((t, x, y, r))
        return samples

    pts = [ctrl_pts[0]] + list(ctrl_pts) + [ctrl_pts[-1]]
    segs = n - 1
    samples = []
    for i in range(steps + 1):
        gt = i / steps
        sf = min(gt * segs, segs - 1e-9)
        idx = int(sf)
        lt = sf - idx
        p0, p1, p2, p3 = pts[idx], pts[idx + 1], pts[idx + 2], pts[idx + 3]
        lt2 = lt * lt
        lt3 = lt2 * lt
        vals = []
        for k in range(3):
            v = 0.5 * (
                (2.0 * p1[k])
                + (-p0[k] + p2[k]) * lt
                + (2.0 * p0[k] - 5.0 * p1[k] + 4.0 * p2[k] - p3[k]) * lt2
                + (-p0[k] + 3.0 * p1[k] - 3.0 * p2[k] + p3[k]) * lt3
            )
            vals.append(v)
        samples.append((gt, vals[0], vals[1], max(0.35, vals[2])))
    return samples


def rasterize_ribbon(w, h, samples):
    """Return mask[y][x], t_grid[y][x], u_local[y][x], u_light[y][x]."""
    normals = []
    total = len(samples)
    for i in range(total):
        i0 = max(0, i - 1)
        i1 = min(total - 1, i + 1)
        tx = samples[i1][1] - samples[i0][1]
        ty = samples[i1][2] - samples[i0][2]
        mag = math.hypot(tx, ty) or 1.0
        tx /= mag
        ty /= mag
        nx, ny = -ty, tx
        if nx * 0.68 + ny * 0.73 < 0:
            nx, ny = -nx, -ny
        normals.append((nx, ny))

    mask = [[False] * w for _ in range(h)]
    t_grid = [[0.0] * w for _ in range(h)]
    u_local = [[0.0] * w for _ in range(h)]
    u_light = [[0.0] * w for _ in range(h)]

    for y in range(h):
        py = y + 0.5
        for x in range(w):
            px = x + 0.5
            best_score = 999.0
            best_i = -1
            best_dx = 0.0
            best_dy = 0.0
            for i, (t, sx, sy, sr) in enumerate(samples):
                dx = px - sx
                dy = py - sy
                if abs(dx) > sr + 1.0 or abs(dy) > sr + 1.0:
                    continue
                d = math.hypot(dx, dy)
                score = d / sr
                if score < best_score:
                    best_score = score
                    best_i = i
                    best_dx = dx
                    best_dy = dy
            if best_i >= 0 and best_score <= 1.0:
                t, sx, sy, sr = samples[best_i]
                nx, ny = normals[best_i]
                denom = max(0.55, sr)
                mask[y][x] = True
                t_grid[y][x] = t
                u_local[y][x] = max(-1.0, min(1.0, (best_dx * nx + best_dy * ny) / denom))
                u_light[y][x] = max(-1.0, min(1.0, (best_dx * 0.65 + best_dy * 0.76) / denom))
    return mask, t_grid, u_local, u_light


def is_border_4(mask, x, y, w, h):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


# ---------------------------------------------------------------------------
# SPRITE 1: fa-market-leek-fan (32x32)
# ---------------------------------------------------------------------------
def build_leek_fan(rng):
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    def draw_leek_unit(ctrl_pts, bulb_end=0.33, neck_end=0.47, shade_bias=0.0, folded=True):
        samples = sample_polyline_smooth(ctrl_pts, steps=150)
        mask, tg, ul, uli = rasterize_ribbon(w, h, samples)
        for y in range(h):
            for x in range(w):
                if not mask[y][x]:
                    continue
                t = tg[y][x]
                u = 0.55 * ul[y][x] + 0.45 * uli[y][x] + shade_bias
                border = is_border_4(mask, x, y, w, h)

                if border:
                    if t < 0.08:
                        col = PAL["cream"][0]
                    elif t < bulb_end:
                        col = PAL["white"][0] if u < 0.25 else PAL["cream"][0]
                    elif t < neck_end:
                        col = PAL["midori"][1] if u < 0.0 else PAL["midori"][0]
                    else:
                        col = PAL["teal"][0] if (x + y) % 3 == 0 else PAL["midori"][0]
                    put(img, x, y, col)
                    continue

                if t < bulb_end:
                    # Cylindrical white bulb with subtle warm root tint near base
                    if t < 0.07:
                        col = PAL["cream"][4] if u < 0 else PAL["cream"][2]
                    elif u < -0.32:
                        col = PAL["white"][6]
                    elif u < 0.08:
                        col = PAL["white"][5]
                    elif u < 0.42:
                        col = PAL["white"][4] if t > 0.14 else PAL["cream"][5]
                    else:
                        col = PAL["white"][2] if t > 0.14 else PAL["cream"][3]
                elif t < neck_end:
                    # Pale celadon / yellow-green leek neck transition
                    nt = (t - bulb_end) / max(0.01, neck_end - bulb_end)
                    if nt < 0.45:
                        if u < -0.2:
                            col = PAL["midori"][7]
                        elif u < 0.25:
                            col = PAL["straw"][5]
                        else:
                            col = PAL["midori"][6]
                    else:
                        if u < -0.2:
                            col = PAL["midori"][6]
                        elif u < 0.25:
                            col = PAL["moss"][5]
                        else:
                            col = PAL["midori"][4]
                else:
                    # Broad glaucous blue-green folded leek blade
                    if folded and abs(ul[y][x]) < 0.17 and t < 0.88:
                        # Central V-fold crease along broad flat blade
                        col = PAL["teal"][1] if t > 0.58 else PAL["midori"][3]
                    elif u < -0.35:
                        col = PAL["midori"][6] if t < 0.68 else PAL["teal"][4]
                    elif u < -0.02:
                        col = PAL["teal"][3] if (x + y) % 4 != 0 else PAL["midori"][5]
                    elif u < 0.36:
                        col = PAL["midori"][3] if (x * 3 + y) % 5 == 0 else PAL["teal"][2]
                    else:
                        col = PAL["midori"][2] if u < 0.62 else PAL["midori"][1]
                put(img, x, y, col)

    # Back/outer fanning blades first for full lush fan breadth
    draw_leek_unit(
        [(4.2, 20.8, 2.0), (8.6, 17.8, 2.0), (12.4, 15.2, 2.1), (11.2, 8.6, 2.5), (12.2, 2.2, 0.65)],
        bulb_end=0.33,
        neck_end=0.46,
        shade_bias=0.06,
    )
    draw_leek_unit(
        [(9.2, 26.8, 2.1), (13.2, 23.0, 2.1), (16.6, 20.0, 2.2), (23.2, 20.6, 2.5), (29.2, 22.4, 0.7)],
        bulb_end=0.33,
        neck_end=0.46,
        shade_bias=0.14,
    )
    # Inner fan blade peeking between upper-right and lower-right
    draw_leek_unit(
        [(14.2, 18.0, 1.9), (19.6, 14.2, 2.4), (25.2, 11.4, 2.5), (29.8, 11.2, 0.65)],
        bulb_end=-0.1,
        neck_end=0.08,
        shade_bias=0.08,
    )
    # Middle-lower thick leek
    draw_leek_unit(
        [(7.2, 24.8, 2.2), (11.5, 21.0, 2.15), (15.6, 18.4, 2.2), (23.0, 15.8, 2.6), (29.5, 16.8, 0.7)],
        bulb_end=0.34,
        neck_end=0.47,
        shade_bias=0.08,
    )
    # Upper-stacked thick leek fanning to top-center-right
    draw_leek_unit(
        [(5.4, 22.3, 2.25), (9.8, 18.6, 2.2), (13.8, 15.4, 2.3), (17.0, 8.2, 2.6), (20.8, 2.2, 0.65)],
        bulb_end=0.34,
        neck_end=0.48,
        shade_bias=-0.04,
    )
    # Top hero stacked leek fanning diagonally across upper-right
    draw_leek_unit(
        [(6.8, 23.6, 2.35), (11.2, 19.7, 2.3), (15.0, 16.6, 2.35), (21.6, 9.6, 2.75), (28.8, 4.6, 0.7)],
        bulb_end=0.35,
        neck_end=0.49,
        shade_bias=-0.08,
    )

    # Blunt root plates & short fibrous root whiskers at bottom-left bulb bases
    root_bases = [(4, 21), (5, 22), (7, 24), (7, 25), (9, 27)]
    for rx, ry in root_bases:
        put(img, rx, ry, PAL["cream"][2])
        put(img, rx - 1, ry, PAL["cream"][0])
        put(img, rx, ry + 1, PAL["soil"][2])

    whiskers = [
        [(3, 21), (2, 22)],
        [(4, 23), (2, 24), (2, 25)],
        [(5, 25), (3, 26), (2, 27)],
        [(6, 26), (5, 28), (4, 28)],
        [(8, 28), (7, 29), (6, 30)],
        [(9, 28), (8, 30)],
    ]
    for w_pts in whiskers:
        for idx, (wx, wy) in enumerate(w_pts):
            col = PAL["soil"][2] if idx == len(w_pts) - 1 else PAL["cream"][1]
            put(img, wx, wy, col)

    # Double-strand straw twine tie binding the white bulbs together
    tie_samples = sample_polyline_smooth([(8.2, 17.2, 1.55), (11.2, 20.2, 1.65), (14.4, 23.8, 1.55)], steps=50)
    tie_mask, tie_t, _, _ = rasterize_ribbon(w, h, tie_samples)
    for y in range(h):
        for x in range(w):
            if not tie_mask[y][x]:
                continue
            # Only wrap where sheaf exists (plus 1px proud tie rim)
            t = tie_t[y][x]
            if is_border_4(tie_mask, x, y, w, h):
                put(img, x, y, PAL["straw"][0])
            else:
                if t < 0.34:
                    col = PAL["straw"][5] if (x + y) % 2 == 0 else PAL["straw"][4]
                elif t < 0.68:
                    col = PAL["straw"][4] if (x + y) % 2 == 0 else PAL["straw"][3]
                else:
                    col = PAL["straw"][2] if t < 0.86 else PAL["straw"][1]
                put(img, x, y, col)

    # Rustic twine knot + tiny tail on front-top of sheaf
    put(img, 11, 20, PAL["straw"][5])
    put(img, 12, 20, PAL["straw"][4])
    put(img, 12, 21, PAL["straw"][3])
    put(img, 11, 21, PAL["straw"][0])
    put(img, 12, 22, PAL["straw"][2])
    put(img, 13, 23, PAL["straw"][0])

    # Soft grounded opaque contact shadow beneath bulbs and lower blades
    add_contact_shadow(img, max_y_margin=1, dx=1, dy=1)
    return img


# ---------------------------------------------------------------------------
# SPRITE 2: fa-market-croissant-basket (32x32)
# ---------------------------------------------------------------------------
CROISSANT_SIDE_17 = [
    "....0000...",
    "..00455300.",
    ".0455432310",
    ".054302100.",
    "04554300...",
    "05654320...",
    "056544310..",
    "045543210..",
    "045432010..",
    "03454320...",
    "034543210..",
    ".034432010.",
    ".0245432450",
    "..024543450",
    "..013444320",
    "...01233210",
    "....001100.",
]

CROISSANT_CENTER_18 = [
    "....0000...",
    "..00456400.",
    ".0456543310",
    ".055402100.",
    "04565300...",
    "05665420...",
    "056554310..",
    "045544210..",
    "045432010..",
    "03455320...",
    "034543210..",
    "0234432010.",
    ".0245432450",
    "..024554450",
    "..013454320",
    "...01233210",
    "...0112210.",
    "....00110..",
]


def stamp_croissant(img, x0, y0, grid, shade_shift=0):
    cmap_bright = {
        "0": PAL["floorwood"][0],
        "1": PAL["orange"][1],
        "2": PAL["orange"][2],
        "3": PAL["orange"][3],
        "4": PAL["orange"][4],
        "5": PAL["orange"][5],
        "6": PAL["yellow"][5],
    }
    cmap_shaded = {
        "0": PAL["floorwood"][0],
        "1": PAL["floorwood"][1],
        "2": PAL["floorwood"][2],
        "3": PAL["orange"][2],
        "4": PAL["orange"][3],
        "5": PAL["orange"][4],
        "6": PAL["orange"][5],
    }
    cmap = cmap_shaded if shade_shift > 0 else cmap_bright
    for dy, row in enumerate(grid):
        for dx, ch in enumerate(row):
            if ch != ".":
                put(img, x0 + dx, y0 + dy, cmap[ch])


def build_croissant_basket(rng):
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    cx = 15.5
    cy_rim = 15.2
    rx_rim = 13.5
    ry_rim_back = 5.6
    ry_rim_front = 5.8

    def y_back_rim(x):
        dxn = (x + 0.5 - cx) / rx_rim
        if abs(dxn) > 1.0:
            return None
        return int(round(cy_rim - ry_rim_back * math.sqrt(max(0.0, 1.0 - dxn * dxn))))

    def y_front_rim(x):
        dxn = (x + 0.5 - cx) / rx_rim
        if abs(dxn) > 1.0:
            return None
        return int(round(cy_rim + ry_rim_front * math.sqrt(max(0.0, 1.0 - dxn * dxn))))

    def y_basket_bottom(x):
        # Tapered shallow basket base
        dxn = (x + 0.5 - cx) / 12.6
        if abs(dxn) > 1.0:
            return None
        return int(round(19.6 + 8.4 * math.sqrt(max(0.0, 1.0 - dxn * dxn))))

    # 1. Back rim and dark basket interior bowl
    for x in range(2, 30):
        yb = y_back_rim(x)
        yf = y_front_rim(x)
        if yb is None or yf is None:
            continue
        for y in range(yb, yf + 1):
            if y == yb:
                put(img, x, y, PAL["darkwood"][0])
            elif y == yb + 1:
                # Top-left lit braided back rim bead
                if x < 15:
                    col = PAL["darkwood"][5] if x % 2 == 0 else PAL["wood"][4]
                elif x < 23:
                    col = PAL["darkwood"][4]
                else:
                    col = PAL["darkwood"][3]
                put(img, x, y, col)
            elif y == yb + 2:
                put(img, x, y, PAL["darkwood"][2] if x < 14 else PAL["darkwood"][1])
            else:
                # Deep dark interior cavity for high croissant contrast
                put(img, x, y, PAL["darkwood"][1] if (y < yb + 4 and x < 13) else PAL["darkwood"][0])

    # Small braided side ear handles
    for y in range(13, 18):
        put(img, 1, y, PAL["darkwood"][0])
        put(img, 2, y, PAL["wood"][4] if y in (14, 15) else PAL["darkwood"][3])
        put(img, 30, y, PAL["darkwood"][0])
        put(img, 29, y, PAL["darkwood"][3] if y == 14 else PAL["darkwood"][1])
    put(img, 2, 13, PAL["darkwood"][0])
    put(img, 2, 18, PAL["darkwood"][0])
    put(img, 29, 13, PAL["darkwood"][0])
    put(img, 29, 18, PAL["darkwood"][0])

    # 2. Three large golden croissants standing on edge (drawn right-to-left so all 6 curved tips show cleanly)
    stamp_croissant(img, 18, 4, CROISSANT_SIDE_17, shade_shift=1)
    stamp_croissant(img, 11, 3, CROISSANT_CENTER_18, shade_shift=0)
    stamp_croissant(img, 4, 4, CROISSANT_SIDE_17, shade_shift=0)

    # 3. Shallow front woven basket wall + low braided front rim cradling the bases
    for x in range(2, 30):
        yf = y_front_rim(x)
        ybot = y_basket_bottom(x)
        if yf is None:
            continue
        if ybot is None or ybot < yf + 1:
            ybot = yf + 2

        for y in range(yf, ybot + 1):
            # Left/right outer boundary check
            yf_l = y_front_rim(x - 1)
            yb_l = y_basket_bottom(x - 1) if y_basket_bottom(x - 1) is not None else -1
            yf_r = y_front_rim(x + 1)
            yb_r = y_basket_bottom(x + 1) if y_basket_bottom(x + 1) is not None else -1

            if x in (2, 29) or y == ybot or y > yb_l or y > yb_r:
                put(img, x, y, PAL["darkwood"][0])
                continue

            if y == yf:
                # Upper edge of low front rim
                if x < 10:
                    col = PAL["wood"][5] if x % 2 == 0 else PAL["darkwood"][5]
                elif x < 20:
                    col = PAL["darkwood"][5] if (x % 3 != 0) else PAL["darkwood"][4]
                else:
                    col = PAL["darkwood"][3] if x % 2 == 0 else PAL["darkwood"][2]
                put(img, x, y, col)
            elif y == yf + 1:
                # Under-lip crease of braided front rim
                if x < 13:
                    col = PAL["darkwood"][3] if x % 2 == 0 else PAL["darkwood"][1]
                elif x < 21:
                    col = PAL["darkwood"][2] if x % 2 == 0 else PAL["darkwood"][1]
                else:
                    col = PAL["darkwood"][1]
                put(img, x, y, col)
            else:
                # Plaited wicker front face texture shaded left-to-right
                row_idx = y - (yf + 2)
                phase = (x + (row_idx % 2) * 2) % 3
                if phase == 0:
                    # Crevice between wicker weavers
                    col = PAL["darkwood"][1] if x < 22 else PAL["darkwood"][0]
                else:
                    if x < 11:
                        col = PAL["wood"][4] if phase == 1 else PAL["darkwood"][5]
                    elif x < 19:
                        col = PAL["darkwood"][5] if phase == 1 else PAL["darkwood"][3]
                    elif x < 25:
                        col = PAL["darkwood"][3] if phase == 1 else PAL["darkwood"][2]
                    else:
                        col = PAL["darkwood"][2] if phase == 1 else PAL["darkwood"][1]
                put(img, x, y, col)

    # Re-accent the three upturned front croissant tips breaking right over/above the low front rim
    # Left tip curl at x=12..14, y=16..18
    put(img, 13, 16, PAL["orange"][5])
    put(img, 14, 16, PAL["floorwood"][0])
    # Center tip curl at x=19..21, y=15..17
    put(img, 20, 15, PAL["orange"][5])
    put(img, 21, 15, PAL["floorwood"][0])
    # Right tip curl breaking over right-front rim at x=26..28, y=16..17
    put(img, 26, 16, PAL["orange"][3])
    put(img, 27, 16, PAL["orange"][4])
    put(img, 28, 16, PAL["floorwood"][0])
    put(img, 27, 17, PAL["orange"][3])
    put(img, 28, 17, PAL["floorwood"][0])
    put(img, 27, 18, PAL["floorwood"][0])

    # Ground contact shadow underneath shallow basket
    add_contact_shadow(img, max_y_margin=1, dx=1, dy=1)
    return img


# ---------------------------------------------------------------------------
# SPRITE 3: fa-market-rhubarb-bundle (32x16)
# ---------------------------------------------------------------------------
RHUBARB_LEAF_14 = [
    "....0000....",
    "..00455400..",
    ".0455324430.",
    ".05421354320",
    "045324532310",
    "05543vVVv20.",
    "0543vV3210..",
    "04324543210.",
    ".02135543210",
    ".04543213210",
    "..034321210.",
    "...00211100.",
    ".....0000...",
]


def build_rhubarb_bundle(rng):
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    def draw_rhubarb_stalk(ctrl_pts, cut_box, shade_shift=0):
        """Draw one thick ribbed crimson stalk running crosswise + forward-facing square pale cut end."""
        samples = sample_polyline_smooth(ctrl_pts, steps=80)
        mask, tg, ul, uli = rasterize_ribbon(w, h, samples)
        for y in range(h):
            for x in range(w):
                if not mask[y][x]:
                    continue
                u = 0.5 * ul[y][x] + 0.5 * uli[y][x] + shade_shift
                t = tg[y][x]
                if is_border_4(mask, x, y, w, h):
                    col = PAL["red"][0] if u < 0 else PAL["maple"][0]
                else:
                    if t < 0.12:
                        # Subtle green-crimson petiole transition at far left
                        col = PAL["moss"][3] if u < 0 else PAL["maple"][2]
                    elif u < -0.32:
                        col = PAL["pink"][4] if (x + y) % 3 == 0 else PAL["pink"][3]
                    elif u < 0.05:
                        col = PAL["red"][4] if shade_shift <= 0 else PAL["red"][3]
                    elif u < 0.38:
                        col = PAL["maple"][3]
                    else:
                        col = PAL["maple"][2] if u < 0.65 else PAL["maple"][1]
                put(img, x, y, col)

        # Stamp crisp 4x4 forward-facing square pale cut end cap (1px crimson skin frame + 2x2 pale cut interior)
        cx0, cy0 = cut_box
        for dy in range(4):
            for dx in range(4):
                px, py = cx0 + dx, cy0 + dy
                if dx in (0, 3) or dy in (0, 3):
                    # Square outer crimson rind border
                    if dx == 0 and dy in (1, 2):
                        bcol = PAL["red"][2]
                    elif dy == 0 and dx in (1, 2):
                        bcol = PAL["red"][3]
                    else:
                        bcol = PAL["maple"][0]
                    put(img, px, py, bcol)
                else:
                    # 2x2 square pale pinkish-cream cut flesh facing forward
                    if dx == 1 and dy == 1:
                        fcol = PAL["cream"][6]
                    elif (dx == 2 and dy == 1) or (dx == 1 and dy == 2):
                        fcol = PAL["kinari"][5]
                    else:
                        fcol = PAL["pink"][4]
                    put(img, px, py, fcol)

    # 1. One crinkled dark-green rhubarb leaf spreading left (x=1..12, y=1..13)
    leaf_cmap = {
        "0": PAL["foliage"][0],
        "1": PAL["foliage"][1],
        "2": PAL["foliage"][2],
        "3": PAL["foliage"][3],
        "4": PAL["foliage"][4],
        "5": PAL["foliage"][5],
        "v": PAL["moss"][4],
        "V": PAL["pink"][3],
    }
    for dy, row in enumerate(RHUBARB_LEAF_14):
        for dx, ch in enumerate(row):
            if ch != ".":
                put(img, 1 + dx, 1 + dy, leaf_cmap[ch])
    # Extra branching crinkle vein accents inside leaf
    put(img, 5, 4, PAL["moss"][4])
    put(img, 6, 5, PAL["moss"][4])
    put(img, 6, 8, PAL["moss"][4])
    put(img, 5, 9, PAL["moss"][3])

    # 2. Bunch of 5 thick crimson rhubarb stalks lying crosswise (drawn back/bottom to top/front)
    # Stalk 3: back-right bottom stalk -> cut box at (27, 7) -> pale 2x2 at x=28..29, y=8..9
    draw_rhubarb_stalk([(11.5, 3.5, 1.65), (19.5, 5.8, 1.75), (27.8, 8.6, 1.75)], (27, 7), shade_shift=0.08)
    # Stalk 2: mid-bottom stalk -> cut box at (24, 9) -> pale 2x2 at x=25..26, y=10..11
    draw_rhubarb_stalk([(10.8, 6.8, 1.7), (18.0, 8.8, 1.8), (25.0, 10.6, 1.8)], (24, 9), shade_shift=0.12)
    # Stalk 1: front-left bottom stalk -> cut box at (21, 10) -> pale 2x2 at x=22..23, y=11..12
    draw_rhubarb_stalk([(10.5, 9.2, 1.65), (16.5, 10.6, 1.75), (22.0, 11.6, 1.75)], (21, 10), shade_shift=0.16)
    # Stalk 5: upper-back stacked stalk -> cut box at (25, 4) -> pale 2x2 at x=26..27, y=5..6
    draw_rhubarb_stalk([(11.5, 2.8, 1.7), (18.8, 4.0, 1.8), (26.0, 5.4, 1.8)], (25, 4), shade_shift=-0.05)
    # Stalk 4: upper-front hero stalk emerging straight out of the crinkled leaf midrib -> cut box at (22, 6)
    draw_rhubarb_stalk([(9.6, 6.4, 1.75), (16.5, 6.8, 1.85), (23.0, 7.5, 1.85)], (22, 6), shade_shift=-0.08)

    # Seamless crimson-pink petiole bridge connecting leaf midrib into hero Stalk 4
    put(img, 9, 6, PAL["pink"][3])
    put(img, 10, 6, PAL["red"][4])
    put(img, 9, 7, PAL["maple"][3])
    put(img, 10, 7, PAL["maple"][2])

    # 3. Single snug straw tie wrapping perpendicular across the bundled stalks (x=15..18, y=2..12)
    tie_cols_by_y = [
        (2, 17, 18, [PAL["straw"][0], PAL["straw"][0]]),
        (3, 16, 19, [PAL["straw"][0], PAL["straw"][5], PAL["straw"][4], PAL["straw"][0]]),
        (4, 16, 19, [PAL["straw"][0], PAL["straw"][5], PAL["straw"][4], PAL["straw"][0]]),
        (5, 16, 19, [PAL["straw"][0], PAL["straw"][5], PAL["straw"][3], PAL["straw"][0]]),
        (6, 15, 18, [PAL["straw"][0], PAL["straw"][4], PAL["straw"][3], PAL["straw"][0]]),
        (7, 15, 18, [PAL["straw"][0], PAL["straw"][4], PAL["straw"][2], PAL["straw"][0]]),
        (8, 15, 18, [PAL["straw"][0], PAL["straw"][3], PAL["straw"][2], PAL["straw"][0]]),
        (9, 15, 18, [PAL["straw"][0], PAL["straw"][3], PAL["straw"][2], PAL["straw"][0]]),
        (10, 15, 18, [PAL["straw"][0], PAL["straw"][2], PAL["straw"][1], PAL["straw"][0]]),
        (11, 15, 18, [PAL["straw"][0], PAL["straw"][1], PAL["straw"][1], PAL["straw"][0]]),
        (12, 15, 17, [PAL["straw"][0], PAL["straw"][0], PAL["straw"][0]]),
    ]
    for ty, tx0, tx1, cols in tie_cols_by_y:
        for i, tx in enumerate(range(tx0, tx1 + 1)):
            if i < len(cols):
                put(img, tx, ty, cols[i])

    # Crisp rustic straw knot detail on front of tie
    put(img, 16, 8, PAL["straw"][5])
    put(img, 17, 8, PAL["straw"][4])
    put(img, 17, 9, PAL["straw"][3])
    put(img, 18, 9, PAL["straw"][1])
    put(img, 18, 10, PAL["straw"][0])

    # 4. Ground contact shadow beneath leaf and bundled crimson stalks
    add_contact_shadow(img, max_y_margin=1, dx=1, dy=1)
    return img


# ---------------------------------------------------------------------------
# VALIDATION & CLI ENTRYPOINT
# ---------------------------------------------------------------------------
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
                raise ValueError(f"{sprite_id}: disallowed RGB {(r, g, b)} at ({x}, {y})")

    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)
    rng = random.Random(20260402)

    # Confirm ImageDraw is functional from allowed imports
    _ = ImageDraw

    sprites = [
        ("fa-market-leek-fan", (32, 32), build_leek_fan(rng)),
        ("fa-market-croissant-basket", (32, 32), build_croissant_basket(rng)),
        ("fa-market-rhubarb-bundle", (32, 16), build_rhubarb_bundle(rng)),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()