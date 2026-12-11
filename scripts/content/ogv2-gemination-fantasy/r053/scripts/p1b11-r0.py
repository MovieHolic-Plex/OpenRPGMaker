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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}
TRANSPARENT = (0, 0, 0, 0)


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, color)


def fill_ellipse(img, cx, cy, rx, ry, color):
    for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
        for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                px(img, x, y, color)


def draw_sword_leaf(img, bx, by, mx, my, tx, ty, half_w, tier):
    fol = PAL["foliage"]
    steps = 90
    samples = []
    for k in range(steps + 1):
        t = k / steps
        omt = 1.0 - t
        cx = omt * omt * bx + 2.0 * omt * t * mx + t * t * tx
        cy = omt * omt * by + 2.0 * omt * t * my + t * t * ty
        dx = 2.0 * omt * (mx - bx) + 2.0 * t * (tx - mx)
        dy = 2.0 * omt * (my - by) + 2.0 * t * (ty - my)
        ln = math.hypot(dx, dy) or 1.0
        ux, uy = dx / ln, dy / ln
        n1 = (-uy, ux)
        n2 = (uy, -ux)
        if n1[0] * (-0.7) + n1[1] * (-0.7) >= 0.0:
            nx, ny = n1
        else:
            nx, ny = n2
        w = half_w * math.sin(math.pi * (0.14 + 0.86 * t))
        samples.append((cx, cy, nx, ny, w, t))

    interior = {}
    w_img, h_img = img.size
    for y in range(h_img):
        for x in range(w_img):
            best_d = 999.0
            best_sample = None
            for s in samples:
                d = math.hypot(x - s[0], y - s[1])
                if d < best_d:
                    best_d = d
                    best_sample = s
            if best_sample is not None:
                cx, cy, nx, ny, w, t = best_sample
                if best_d <= w and t <= 0.94:
                    vx, vy = x - cx, y - cy
                    side = (vx * nx + vy * ny) / max(w, 0.45)
                    interior[(x, y)] = (side, t)

    for s in samples:
        cx, cy, nx, ny, w, t = s
        if t <= 0.93:
            ix, iy = int(round(cx)), int(round(cy))
            if 0 <= ix < w_img and 0 <= iy < h_img and (ix, iy) not in interior:
                interior[(ix, iy)] = (0.1, t)

    outline = set()
    for (x, y) in interior:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nb = (x + dx, y + dy)
            if nb not in interior and 0 <= nb[0] < w_img and 0 <= nb[1] < h_img:
                outline.add(nb)

    for (x, y) in outline:
        px(img, x, y, fol[0])

    for (x, y), (side, t) in interior.items():
        if tier == 0:
            if abs(side) < 0.24 and 0.16 < t < 0.78:
                col = fol[4]
            elif side >= 0.0:
                col = fol[3]
            else:
                col = fol[1] if t < 0.35 else fol[2]
        elif tier == 1:
            if abs(side) < 0.24 and 0.16 < t < 0.80:
                col = fol[5]
            elif side >= 0.0:
                col = fol[4]
            else:
                col = fol[2]
        else:
            if abs(side) < 0.25 and 0.18 < t < 0.78:
                col = fol[6]
            elif side >= 0.0:
                col = fol[5]
            else:
                col = fol[2] if t < 0.25 else fol[3]
        px(img, x, y, col)


def draw_gladiolus_trumpet(img, bx, by, compact=False):
    fol = PAL["foliage"]
    red = PAL["red"]
    yel = PAL["yellow"]

    # Green clasping bract at base of trumpet
    bract = [
        (0, -1, fol[0]), (1, -1, fol[0]), (2, -1, fol[0]),
        (0, 0, fol[5]),  (1, 0, fol[4]),  (2, 0, fol[5]),
        (0, 1, fol[4]),  (1, 1, fol[3]),  (2, 1, fol[3]),
        (0, 2, fol[0]),  (1, 2, fol[2]),  (2, 2, fol[0]),
        (1, 3, fol[0]),
    ]
    for dx, dy, c in bract:
        px(img, bx + dx, by + dy, c)

    if compact:
        # Upper medium open scarlet trumpet
        rows = {
            -3: [(5, red[0]), (6, red[0]), (7, red[0]), (8, red[0])],
            -2: [(3, red[0]), (4, red[0]), (5, red[5]), (6, red[5]), (7, red[4]), (8, red[5]), (9, red[4]), (10, red[0])],
            -1: [(3, red[4]), (4, red[5]), (5, red[4]), (6, red[1]), (7, red[1]), (8, yel[5]), (9, red[4]), (10, red[3]), (11, red[0])],
             0: [(3, red[3]), (4, red[3]), (5, red[4]), (6, red[0]), (7, yel[5]), (8, yel[3]), (9, red[1]), (10, red[3]), (11, red[0])],
             1: [(3, red[0]), (4, red[2]), (5, red[4]), (6, red[3]), (7, red[1]), (8, red[2]), (9, red[3]), (10, red[2]), (11, red[0])],
             2: [(4, red[0]), (5, red[0]), (6, red[4]), (7, red[3]), (8, red[2]), (9, red[2]), (10, red[0])],
             3: [(6, red[0]), (7, red[0]), (8, red[0]), (9, red[0])],
        }
    else:
        # Large ruffled open scarlet trumpet in 3/4 view
        rows = {
            -4: [(6, red[0]), (7, red[0]), (8, red[0]), (9, red[0])],
            -3: [(5, red[0]), (6, red[5]), (7, red[5]), (8, red[4]), (9, red[4]), (10, red[0]), (11, red[0])],
            -2: [(3, red[0]), (4, red[0]), (5, red[5]), (6, red[4]), (7, red[4]), (8, red[4]), (9, red[5]), (10, red[5]), (11, red[4]), (12, red[0])],
            -1: [(3, red[4]), (4, red[4]), (5, red[5]), (6, red[1]), (7, red[1]), (8, red[1]), (9, yel[5]), (10, red[4]), (11, red[3]), (12, red[3]), (13, red[0])],
             0: [(3, red[3]), (4, red[3]), (5, red[4]), (6, red[0]), (7, red[0]), (8, yel[5]), (9, yel[4]), (10, red[1]), (11, red[3]), (12, red[3]), (13, red[0])],
             1: [(3, red[2]), (4, red[2]), (5, red[3]), (6, red[4]), (7, red[1]), (8, red[1]), (9, red[2]), (10, red[3]), (11, red[3]), (12, red[2]), (13, red[0])],
             2: [(3, red[0]), (4, red[0]), (5, red[0]), (6, red[4]), (7, red[4]), (8, red[3]), (9, red[3]), (10, red[2]), (11, red[2]), (12, red[0])],
             3: [(6, red[0]), (7, red[2]), (8, red[2]), (9, red[2]), (10, red[1]), (11, red[0])],
             4: [(7, red[0]), (8, red[0]), (9, red[0]), (10, red[0])],
        }

    for dy, entries in rows.items():
        for dx, col in entries:
            px(img, bx + dx, by + dy, col)


def make_gladiolus():
    img = Image.new("RGBA", (32, 48), TRANSPARENT)
    draw = ImageDraw.Draw(img)
    ink = PAL["ink"]
    soil = PAL["soil"]
    fol = PAL["foliage"]
    wood = PAL["wood"]
    straw = PAL["straw"]
    red = PAL["red"]

    # 1. Soft opaque contact shadow + 3/4 garden soil mound
    fill_ellipse(img, 15.5, 44.5, 11.2, 2.0, ink[1])
    fill_ellipse(img, 15.5, 44.5, 9.0, 1.4, ink[0])

    fill_ellipse(img, 15.0, 43.0, 8.0, 2.6, soil[0])
    fill_ellipse(img, 15.0, 42.8, 7.0, 1.8, soil[2])
    fill_ellipse(img, 13.5, 42.4, 4.5, 1.2, soil[3])
    for sx, sy, sc in [
        (11, 42, soil[4]), (12, 42, soil[4]), (14, 41, soil[4]),
        (16, 42, soil[3]), (18, 43, soil[1]), (19, 43, soil[1]),
        (20, 43, soil[1]), (13, 43, soil[2]), (17, 44, soil[1]),
    ]:
        px(img, sx, sy, sc)

    # 2. Back & mid-side fanning broad sword leaves
    draw_sword_leaf(img, 14, 41, 9, 31, 5, 22, 2.3, tier=0)
    draw_sword_leaf(img, 16, 41, 21, 32, 26, 25, 2.3, tier=0)
    draw_sword_leaf(img, 13, 42, 7, 35, 2, 31, 2.5, tier=1)
    draw_sword_leaf(img, 17, 42, 23, 36, 29, 34, 2.5, tier=1)

    # 3. Wooden stake with visible 3/4 top cut plane (x = 9..12, y = 7..41)
    hline(img, 10, 11, 7, wood[0])
    px(img, 9, 8, wood[0])
    px(img, 10, 8, wood[6])
    px(img, 11, 8, wood[6])
    px(img, 12, 8, wood[0])
    px(img, 9, 9, wood[0])
    px(img, 10, 9, wood[5])
    px(img, 11, 9, wood[4])
    px(img, 12, 9, wood[0])

    for y in range(10, 42):
        px(img, 9, y, wood[0])
        px(img, 10, y, wood[6] if y in (12, 13, 23, 24) else (wood[4] if y in (19, 31) else wood[5]))
        px(img, 11, y, wood[2] if y in (19, 20, 31, 32) else wood[3])
        px(img, 12, y, wood[0])

    # 4. Main gladiolus stem + pointed green tip & upper clasped green buds
    for y in range(9, 42):
        px(img, 12, y, fol[0])
        px(img, 13, y, fol[5])
        px(img, 14, y, fol[3])
        px(img, 15, y, fol[0])

    # Pointed green tip above (y = 1..9)
    tip_pixels = [
        (13, 1, fol[0]),
        (12, 2, fol[0]), (13, 2, fol[5]), (14, 2, fol[0]),
        (12, 3, fol[0]), (13, 3, fol[6]), (14, 3, fol[4]), (15, 3, fol[0]),
        (12, 4, fol[0]), (13, 4, fol[5]), (14, 4, fol[4]), (15, 4, fol[2]), (16, 4, fol[0]),
        (12, 5, fol[0]), (13, 5, fol[5]), (14, 5, fol[3]), (15, 5, fol[4]), (16, 5, fol[5]), (17, 5, fol[0]),
        (12, 6, fol[0]), (13, 6, fol[4]), (14, 6, fol[2]), (15, 6, fol[5]), (16, 6, fol[4]), (17, 6, fol[2]), (18, 6, fol[0]),
        (12, 7, fol[0]), (13, 7, fol[5]), (14, 7, fol[3]), (15, 7, fol[4]), (16, 7, fol[3]), (17, 7, fol[0]),
        (12, 8, fol[0]), (13, 8, fol[5]), (14, 8, fol[3]), (15, 8, fol[2]), (16, 8, fol[0]),
    ]
    for tx, ty, tc in tip_pixels:
        px(img, tx, ty, tc)

    # 5. Straw twine ties binding stake and stem (y = 17..18 and y = 29..30)
    for ty in (17, 29):
        hline(img, 9, 15, ty - 1, straw[0])
        px(img, 8, ty, straw[0])
        px(img, 9, ty, straw[5])
        px(img, 10, ty, straw[5])
        px(img, 11, ty, straw[4])
        px(img, 12, ty, straw[4])
        px(img, 13, ty, straw[3])
        px(img, 14, ty, straw[2])
        px(img, 15, ty, straw[0])

        px(img, 7, ty + 1, straw[0])
        px(img, 8, ty + 1, straw[4])
        px(img, 9, ty + 1, straw[3])
        px(img, 10, ty + 1, straw[4])
        px(img, 11, ty + 1, straw[3])
        px(img, 12, ty + 1, straw[3])
        px(img, 13, ty + 1, straw[2])
        px(img, 14, ty + 1, straw[1])
        px(img, 15, ty + 1, straw[0])
        px(img, 8, ty + 2, straw[0])
        hline(img, 9, 14, ty + 2, straw[0])

    # 6. Emerging half-open scarlet trumpet bud at top of one-sided row (y = 7..11)
    bud_pixels = [
        (15, 8, fol[0]), (16, 8, fol[0]), (19, 6, red[0]), (20, 6, red[0]), (21, 6, red[0]),
        (14, 9, fol[5]), (15, 9, fol[4]), (16, 9, fol[5]), (17, 8, red[0]), (18, 7, red[0]),
        (19, 7, red[5]), (20, 7, red[5]), (21, 7, red[4]), (22, 7, red[0]),
        (17, 9, red[5]), (18, 8, red[5]), (19, 8, red[4]), (20, 8, red[3]), (21, 8, red[2]), (22, 8, red[0]),
        (15, 10, fol[4]), (16, 10, fol[3]), (17, 10, red[3]), (18, 9, red[3]), (19, 9, red[2]), (20, 9, red[0]), (21, 9, red[0]),
        (15, 11, fol[0]), (16, 11, fol[0]), (17, 11, red[0]), (18, 10, red[0]), (19, 10, red[0]),
    ]
    for bx_p, by_p, bc in bud_pixels:
        px(img, bx_p, by_p, bc)

    # 7. Front overlapping broad sword leaves fanning around base
    draw_sword_leaf(img, 14, 43, 8, 39, 3, 39, 2.3, tier=2)
    draw_sword_leaf(img, 16, 43, 22, 39, 27, 40, 2.3, tier=2)
    draw_sword_leaf(img, 14, 43, 11, 36, 7, 29, 2.5, tier=2)
    draw_sword_leaf(img, 16, 43, 19, 37, 23, 33, 2.4, tier=2)

    # 8. One-sided row of 4 large scarlet trumpets down the right side
    draw_gladiolus_trumpet(img, 15, 13, compact=True)
    draw_gladiolus_trumpet(img, 15, 19, compact=False)
    draw_gladiolus_trumpet(img, 15, 25, compact=False)
    draw_gladiolus_trumpet(img, 14, 31, compact=False)

    return img


def paint_chili_pod(img, body_pts, spec_pt=None, stem_pts=None):
    red = PAL["red"]
    fol = PAL["foliage"]
    cream = PAL["cream"]

    body_coords = {(x, y) for x, y, _ in body_pts}
    stem_coords = set(stem_pts) if stem_pts else set()

    for x, y in body_coords:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nb = (x + dx, y + dy)
            if nb not in body_coords and nb not in stem_coords:
                px(img, nb[0], nb[1], red[0])

    if stem_pts:
        for sx, sy in stem_pts:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nb = (sx + dx, sy + dy)
                if nb not in stem_coords and nb not in body_coords:
                    px(img, nb[0], nb[1], fol[0])
        for idx, (sx, sy) in enumerate(stem_pts):
            px(img, sx, sy, fol[5] if idx == 0 else fol[3])

    for x, y, shade_idx in body_pts:
        px(img, x, y, red[shade_idx])

    if spec_pt is not None:
        px(img, spec_pt[0], spec_pt[1], cream[6])


def make_red_hot_peppers():
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    ink = PAL["ink"]
    straw = PAL["straw"]
    red = PAL["red"]

    # 1. Soft opaque contact shadow under upturned crown and wide brim wings
    hline(img, 9, 22, 15, ink[1])
    hline(img, 11, 20, 15, ink[0])
    hline(img, 6, 25, 14, ink[1])
    hline(img, 8, 23, 14, ink[0])
    hline(img, 4, 7, 13, ink[1])
    hline(img, 24, 27, 13, ink[1])

    # 2. Upturned hat crown resting underneath the broad flat brim (x = 8..23, y = 11..14)
    hline(img, 10, 21, 14, straw[0])
    px(img, 9, 13, straw[0])
    px(img, 22, 13, straw[0])
    for x in range(10, 22):
        if x < 14:
            c = straw[3] if x % 2 == 1 else straw[2]
        elif x < 18:
            c = straw[2] if x % 2 == 1 else straw[1]
        else:
            c = straw[1]
        px(img, x, 13, c)

    px(img, 8, 12, straw[0])
    px(img, 23, 12, straw[0])
    for x in range(9, 23):
        if x < 14:
            c = straw[3] if x % 2 == 0 else straw[2]
        elif x < 19:
            c = straw[2] if x % 2 == 0 else straw[1]
        else:
            c = straw[1]
        px(img, x, 12, c)

    # 3. Broad flat brim in 3/4 top-down ellipse (x = 1..30, y = 3..11)
    brim_spans = {
        3: (10, 21),
        4: (6, 25),
        5: (3, 28),
        6: (1, 30),
        7: (1, 30),
        8: (3, 28),
        9: (6, 25),
        10: (10, 21),
    }

    # Brim front 1px thickness wall + bottom outline
    for y, (x1, x2) in brim_spans.items():
        if y >= 6:
            for x in range(x1, x2 + 1):
                px(img, x, y + 1, straw[0])

    # Brim top plane + woven straw rings
    for y, (x1, x2) in brim_spans.items():
        for x in range(x1, x2 + 1):
            is_border = (
                x == x1
                or x == x2
                or y == 3
                or (y - 1 in brim_spans and (x < brim_spans[y - 1][0] or x > brim_spans[y - 1][1]))
            )
            is_front_rim = (
                y == 10
                or (y + 1 in brim_spans and (x < brim_spans[y + 1][0] or x > brim_spans[y + 1][1]))
            )
            if is_border:
                px(img, x, y, straw[0])
            elif is_front_rim and y >= 7:
                px(img, x, y, straw[2] if x < 16 else straw[1])
            else:
                ring = int(math.hypot((x - 15.5) / 2.1, y - 6.5))
                weave = (ring + x + y) % 2
                light = (15.5 - x) * 0.55 + (6.5 - y) * 1.4
                if light > 3.2:
                    col = straw[5] if weave == 0 else straw[4]
                elif light > -1.8:
                    col = straw[4] if weave == 0 else straw[3]
                else:
                    col = straw[3] if weave == 0 else straw[2]
                px(img, x, y, col)

    # 4. Recessed inner crown opening filled with dark chili bed
    cavity_spans = {
        4: (10, 21),
        5: (8, 23),
        6: (7, 24),
        7: (8, 23),
        8: (10, 21),
    }
    for y, (x1, x2) in cavity_spans.items():
        px(img, x1 - 1, y, straw[1])
        px(img, x2 + 1, y, straw[1] if y >= 7 else straw[0])
        hline(img, x1, x2, y, red[0])

    # 5. Heap of glossy red chilies mounded inside the upturned crown (y = 1..8)
    heap_pods = [
        # Back peaks
        ([(10, 4, 3), (11, 3, 4), (12, 3, 5), (13, 2, 5), (14, 2, 4), (15, 3, 3)], (12, 3), [(9, 4)]),
        ([(16, 3, 4), (17, 2, 5), (18, 2, 5), (19, 2, 4), (20, 3, 3), (21, 4, 2)], (18, 2), [(21, 3)]),
        ([(12, 4, 3), (13, 3, 4), (14, 2, 5), (15, 2, 5), (16, 2, 4), (17, 3, 3)], (15, 2), [(12, 3)]),
        # Mid layer
        ([(8, 6, 3), (9, 5, 4), (10, 4, 5), (11, 4, 5), (12, 5, 4), (13, 5, 3)], (10, 4), None),
        ([(18, 5, 4), (19, 4, 5), (20, 4, 4), (21, 5, 3), (22, 6, 2)], (19, 4), [(22, 4)]),
        ([(12, 6, 3), (13, 5, 4), (14, 4, 5), (15, 4, 5), (16, 5, 4), (17, 5, 3), (18, 6, 2)], (14, 4), [(18, 5)]),
        # Front inner heap pods
        ([(9, 7, 3), (10, 6, 5), (11, 6, 4), (12, 7, 3), (13, 7, 2)], None, None),
        ([(17, 7, 3), (18, 6, 5), (19, 6, 4), (20, 7, 3), (21, 7, 2)], (18, 6), None),
    ]
    for pts, spec, stem in heap_pods:
        paint_chili_pod(img, pts, spec_pt=spec, stem_pts=stem)

    # 6. Three hooked tips spilling across the broad flat brim (left, right, front-center)
    # Subtle contact shadows cast onto straw brim beneath the spilling chilies
    for sx, sy in [(4, 9), (7, 9), (24, 9), (27, 9), (12, 10), (17, 10)]:
        px(img, sx, sy, straw[1])

    # Left hooked chili across broad left brim (open golden straw inside C-hook at y=6, x=6..7)
    paint_chili_pod(
        img,
        [
            (9, 5, 4), (8, 5, 5), (7, 4, 5), (6, 4, 5),
            (5, 5, 4), (4, 6, 5), (4, 7, 3), (5, 8, 3), (6, 8, 4),
        ],
        spec_pt=(6, 4),
        stem_pts=[(10, 5)],
    )

    # Right hooked chili across broad right brim (open golden straw inside C-hook at y=6, x=24..25)
    paint_chili_pod(
        img,
        [
            (22, 5, 3), (23, 5, 4), (24, 4, 5), (25, 4, 4),
            (26, 5, 4), (27, 6, 3), (27, 7, 2), (26, 8, 2), (25, 8, 3),
        ],
        spec_pt=(24, 4),
        stem_pts=[(21, 5)],
    )

    # Front-center hooked chili across front flat brim (open golden straw inside J-hook at y=8, x=15..16)
    paint_chili_pod(
        img,
        [
            (13, 7, 4), (13, 8, 5), (13, 9, 4),
            (14, 10, 4), (15, 10, 3), (16, 10, 3), (17, 9, 4),
        ],
        spec_pt=(13, 8),
        stem_pts=[(13, 6), (14, 6)],
    )

    return img


def draw_broad_red_wheel(img, wx, wy):
    red = PAL["red"]
    steel = PAL["steel"]

    hline(img, wx + 1, wx + 4, wy, red[0])
    hline(img, wx + 1, wx + 4, wy + 5, red[0])
    vline(img, wx, wy + 1, wy + 4, red[0])
    vline(img, wx + 5, wy + 1, wy + 4, red[0])

    # Broad cylindrical left/top tire tread + 3/4 recessed wheel dish + steel axle bolt
    wheel_cells = [
        (1, 1, red[5]), (2, 1, red[4]), (3, 1, red[3]), (4, 1, red[2]),
        (1, 2, red[4]), (2, 2, red[1]), (3, 2, steel[6]), (4, 2, red[3]),
        (1, 3, red[3]), (2, 3, red[2]), (3, 3, steel[0]), (4, 3, red[2]),
        (1, 4, red[2]), (2, 4, red[1]), (3, 4, red[1]), (4, 4, red[1]),
    ]
    for dx, dy, col in wheel_cells:
        px(img, wx + dx, wy + dy, col)


def make_rolling_kneeler():
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    draw = ImageDraw.Draw(img)
    ink = PAL["ink"]
    wood = PAL["wood"]
    green = PAL["green"]

    # 1. Soft opaque contact shadow under wheels and suspended tray belly
    hline(img, 5, 25, 15, ink[1])
    hline(img, 6, 10, 15, ink[0])
    hline(img, 20, 24, 15, ink[0])
    hline(img, 3, 28, 14, ink[1])
    hline(img, 5, 26, 14, ink[0])
    hline(img, 4, 27, 13, ink[0])

    # 2. Low oak tray left wall, right deck & front plank face (x = 2..30, y = 5..12)
    hline(img, 3, 4, 5, wood[0])
    for y in range(6, 9):
        px(img, 2, y, wood[0])
        px(img, 3, y, wood[6])
        px(img, 4, y, wood[0])

    # Right tray deck below raised grip
    hline(img, 23, 28, 8, wood[5])
    px(img, 29, 8, wood[4])
    px(img, 30, 8, wood[0])

    # Front oak rail top lip (y = 9)
    px(img, 2, 9, wood[0])
    hline(img, 3, 14, 9, wood[6])
    hline(img, 15, 28, 9, wood[5])
    px(img, 29, 9, wood[4])
    px(img, 30, 9, wood[0])

    # Front oak vertical plank (y = 10..11) + bottom outline (y = 12)
    px(img, 2, 10, wood[0])
    hline(img, 3, 8, 10, wood[5])
    hline(img, 9, 18, 10, wood[4])
    hline(img, 19, 29, 10, wood[3])
    px(img, 30, 10, wood[0])

    px(img, 2, 11, wood[0])
    hline(img, 3, 12, 11, wood[3])
    hline(img, 13, 28, 11, wood[2])
    px(img, 29, 11, wood[0])

    # Oak wood grain streaks & wheel cast shadows on front board
    px(img, 13, 10, wood[3])
    px(img, 14, 10, wood[3])
    px(img, 4, 11, wood[4])
    px(img, 15, 11, wood[3])
    px(img, 16, 11, wood[3])
    px(img, 11, 10, wood[2])
    px(img, 11, 11, wood[1])
    px(img, 25, 10, wood[2])
    px(img, 25, 11, wood[1])

    hline(img, 3, 28, 12, wood[0])

    # 3. Raised oak grip at right end (x = 23..30, y = 1..7) with open pass-through hand hole
    hline(img, 24, 28, 1, wood[0])
    px(img, 23, 2, wood[0])
    hline(img, 24, 27, 2, wood[6])
    px(img, 28, 2, wood[5])
    px(img, 29, 2, wood[0])

    px(img, 23, 3, wood[0])
    px(img, 24, 3, wood[5])
    hline(img, 25, 28, 3, wood[4])
    px(img, 29, 3, wood[5])
    px(img, 30, 3, wood[0])

    px(img, 23, 4, wood[0])
    px(img, 24, 4, wood[5])
    hline(img, 25, 28, 4, wood[0])
    px(img, 29, 4, wood[4])
    px(img, 30, 4, wood[0])

    for y in (5, 6):
        px(img, 23, y, wood[0])
        px(img, 24, y, wood[4])
        px(img, 25, y, wood[0])
        px(img, 26, y, TRANSPARENT)
        px(img, 27, y, TRANSPARENT)
        px(img, 28, y, wood[0])
        px(img, 29, y, wood[3])
        px(img, 30, y, wood[0])

    px(img, 23, 7, wood[0])
    px(img, 24, 7, wood[4])
    hline(img, 25, 28, 7, wood[0])
    px(img, 29, 7, wood[3])
    px(img, 30, 7, wood[0])

    # 4. Thick green knee cushion sitting inside the oak tray (x = 4..22, y = 2..8)
    hline(img, 5, 21, 2, green[0])
    vline(img, 4, 3, 8, green[0])
    vline(img, 22, 3, 8, green[0])

    # Top plane of plush green foam cushion (y = 3..6)
    hline(img, 5, 14, 3, green[5])
    hline(img, 15, 21, 3, green[4])

    draw.rectangle([5, 4, 20, 5], fill=green[4])
    px(img, 5, 4, green[5])
    px(img, 6, 4, green[5])
    px(img, 5, 5, green[5])
    px(img, 21, 4, green[3])
    px(img, 21, 5, green[3])

    # Two subtle molded knee dimples on top plane
    hline(img, 8, 11, 4, green[3])
    hline(img, 9, 11, 5, green[5])
    hline(img, 15, 18, 4, green[3])
    hline(img, 16, 17, 5, green[5])

    # Front rounded bevel (y = 6) + thick vertical foam front face (y = 7) + inner crease (y = 8)
    hline(img, 5, 11, 6, green[4])
    hline(img, 12, 19, 6, green[3])
    hline(img, 20, 21, 6, green[2])

    hline(img, 5, 12, 7, green[2])
    hline(img, 13, 21, 7, green[1])

    hline(img, 4, 22, 8, green[0])

    # 5. Two broad red wheels visible along the front (y = 9..14)
    draw_broad_red_wheel(img, 5, 9)
    draw_broad_red_wheel(img, 19, 9)

    return img


def validate_and_save(img, sprite_id, expected_size, out_dir):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")

    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    img.save(out_path, format="PNG")


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-garden-staked-gladiolus", (32, 48), make_gladiolus()),
        ("fa-garden-red-hot-peppers", (32, 16), make_red_hot_peppers()),
        ("fa-garden-rolling-kneeler", (32, 16), make_rolling_kneeler()),
    ]
    for sprite_id, expected_size, img in sprites:
        validate_and_save(img, sprite_id, expected_size, out_dir)


if __name__ == "__main__":
    main()