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
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def dist_to_segment(px_x, px_y, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    wx, wy = px_x - ax, px_y - ay
    l2 = vx * vx + vy * vy
    if l2 <= 1e-9:
        return math.hypot(px_x - ax, px_y - ay), 0.0
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    cx, cy = ax + t * vx, ay + t * vy
    return math.hypot(px_x - cx, px_y - cy), t


def skiff_curves(bx, sx, by):
    y_far = {}
    y_near = {}
    y_keel = {}
    span_far = float(sx - 2 - bx)
    span_full = float(sx - bx)
    for x in range(bx, sx + 1):
        if x <= sx - 2:
            u = (x - bx) / span_far
            yf = int(round(by - 2.0 * u - 3.2 * math.sin(math.pi * (u ** 0.78))))
        elif x == sx - 1:
            yf = by
        else:
            yf = by + 2
        v = (x - bx) / span_full
        yn = int(round(by + 2.0 * v + 2.8 * math.sin(math.pi * (v ** 0.82))))
        if yn < yf:
            yn = yf

        if x == bx:
            yk = by + 1
        elif x <= sx - 2:
            yk = int(round(by + 1.5 + 7.6 * (math.sin(math.pi * min(1.0, v * 0.92)) ** 0.55) + 1.2 * v))
        elif x == sx - 1:
            yk = by + 6
        else:
            yk = by + 3
        if yk < yn + 1 and x < sx:
            yk = yn + 1

        y_far[x] = yf
        y_near[x] = yn
        y_keel[x] = yk
    return y_far, y_near, y_keel


def draw_skiff_interior(px, w, h, bx, sx, by, y_far, y_near, is_top=False):
    cream = PAL["cream"]
    cedar = PAL["cedar"]
    blue = PAL["blue"]

    for x in range(bx, sx + 1):
        yf = y_far[x]
        yn = y_near[x]
        put(px, w, h, x, yf, blue[0])
        if yn > yf:
            for y in range(yf + 1, yn):
                if y == yf + 1 and x < sx - 1:
                    col = cream[2] if x > bx + 5 else cream[3]
                elif x <= bx + 4:
                    col = cream[5] if y <= yf + 2 else cream[4]
                else:
                    depth = (y - (yf + 1)) / max(1.0, float(yn - yf - 1))
                    if depth < 0.45:
                        col = cream[5] if x < bx + 18 else cream[4]
                    elif depth < 0.8:
                        col = cream[4] if x < bx + 22 else cream[3]
                    else:
                        col = cream[3]
                put(px, w, h, x, y, col)

    if is_top:
        # Centerline keelson plank inside pale top hull
        for x in range(bx + 4, sx - 3):
            ym = (y_far[x] + y_near[x]) // 2 + 1
            if y_far[x] + 1 < ym < y_near[x]:
                put(px, w, h, x, ym, cream[3])

        # Curved structural ribs inside the exposed pale hull
        for rx in (bx + 6, bx + 10, bx + 16, bx + 21, bx + 26):
            if bx + 2 < rx < sx - 2:
                for y in range(y_far[rx] + 1, y_near[rx]):
                    shift = (y - y_far[rx]) // 3
                    xx = rx + shift
                    if y_far.get(xx, 99) < y < y_near.get(xx, -99):
                        put(px, w, h, xx, y, cream[2])
                        if xx + 1 < sx - 1 and y_far.get(xx + 1, 99) < y < y_near.get(xx + 1, -99):
                            put(px, w, h, xx + 1, y, cream[6] if y < y_far[xx] + 4 else cream[5])

        # Pale bow breast-hook deck knee
        for x in range(bx + 1, bx + 5):
            for y in range(y_far[x] + 1, y_near[x]):
                put(px, w, h, x, y, cream[6] if y == y_far[x] + 1 else cream[5])
        if y_far[bx + 5] + 1 < y_near[bx + 5]:
            for y in range(y_far[bx + 5] + 1, y_near[bx + 5]):
                put(px, w, h, bx + 5, y, cream[2])

        # Two rowing thwarts (benches) angled with 3/4 perspective + stern bench
        for tx in (bx + 11, bx + 20):
            for y in range(y_far[tx] + 1, y_near[tx + 1]):
                xx = tx + (y - y_far[tx]) // 2
                for dx in (0, 1):
                    bx_p = xx + dx
                    if y_far.get(bx_p, 99) < y < y_near.get(bx_p, -99):
                        col = cream[6] if dx == 0 else cedar[5]
                        put(px, w, h, bx_p, y, col)
                sh_x = xx + 2
                if y_far.get(sh_x, 99) < y < y_near.get(sh_x, -99):
                    put(px, w, h, sh_x, y, cream[1])

        # Stern bench inside transom
        for x in range(sx - 4, sx - 1):
            for y in range(y_far[x] + 1, y_near[x]):
                put(px, w, h, x, y, cream[4] if x == sx - 2 else cream[5])


def draw_skiff_hull_front(px, w, h, bx, sx, by, y_far, y_near, y_keel, clip_hull_below=None):
    blue = PAL["blue"]
    cream = PAL["cream"]

    for x in range(bx, sx + 1):
        yn = y_near[x]
        yk = y_keel[x]
        limit_y = yk
        clipped = False
        if clip_hull_below is not None and x in clip_hull_below:
            c_y = clip_hull_below[x]
            if c_y <= limit_y:
                limit_y = c_y
                clipped = True

        # Pointed bow stem tip and gunwale rim
        if x == bx:
            put(px, w, h, x, yn, blue[0])
            if yn + 1 <= limit_y:
                put(px, w, h, x, yn + 1, blue[0])
            continue

        # Gunwale rub-rail along near edge
        if x <= bx + 3:
            rim_col = blue[5]
        elif x < sx - 4:
            rim_col = blue[5] if x < bx + 18 else blue[4]
        else:
            rim_col = blue[3]
        put(px, w, h, x, yn, rim_col)
        if yn - 1 > y_far[x] and x < sx - 1:
            put(px, w, h, x, yn - 1, cream[1] if x > bx + 20 else cream[2])

        # Exterior blue lapstrake hull planks
        for y in range(yn + 1, limit_y + 1):
            if y == limit_y:
                if clipped:
                    put(px, w, h, x, y, blue[0])
                else:
                    put(px, w, h, x, y, blue[0])
                continue

            if x == sx or (x == sx - 1 and y >= yn + 2):
                # Angled stern transom shaded right face
                put(px, w, h, x, y, blue[0] if x == sx else blue[1])
                continue

            rel = y - yn
            is_bow_lit = x < bx + 10
            if rel == 1:
                col = blue[4] if is_bow_lit else (blue[3] if x < sx - 7 else blue[2])
            elif rel == 2:
                col = blue[5] if (x < bx + 6) else (blue[4] if x < bx + 20 else blue[3])
            elif rel == 3:
                # Lapstrake clinker plank shadow/ridge
                col = blue[2] if x > bx + 8 else blue[3]
            elif rel == 4:
                col = blue[3] if x < bx + 15 else blue[2]
            else:
                col = blue[1]

            if x <= bx + 2 and y >= limit_y - 1:
                col = blue[0]
            put(px, w, h, x, y, col)

        # Transom top diagonal outline on far right
        if x >= sx - 2:
            put(px, w, h, x, y_far[x], blue[0])
            if x == sx:
                for ty in range(y_far[x], limit_y + 1):
                    put(px, w, h, x, ty, blue[0])


def make_nested_harbor_skiffs():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    straw = PAL["straw"]
    cream = PAL["cream"]
    soil = PAL["soil"]
    blue = PAL["blue"]

    # 1. Harbor sand mound base & contact shadow
    sand_bounds = {}
    for x in range(1, 47):
        t = (x - 23.0) / 23.2
        if abs(t) <= 1.0:
            half_h = 4.6 * math.sqrt(max(0.0, 1.0 - t * t))
            cy = 25.6 + 0.35 * math.sin(x * 0.28)
            y0 = max(21, int(round(cy - half_h * 0.85)))
            y1 = min(30, int(round(cy + half_h * 1.05)))
            if x <= 8:
                y0 = min(y0, 23 if x >= 3 else 24)
                y1 = max(y1, 28 if x >= 3 else 27)
            sand_bounds[x] = (y0, y1)

    for x, (y0, y1) in sand_bounds.items():
        for y in range(y0, y1 + 1):
            is_edge = (
                y == y0
                or y == y1
                or (x - 1 not in sand_bounds)
                or (x + 1 not in sand_bounds)
                or y < sand_bounds[x - 1][0]
                or y > sand_bounds[x - 1][1]
                or y < sand_bounds[x + 1][0]
                or y > sand_bounds[x + 1][1]
            )
            if is_edge:
                if y == y0 and x < 14:
                    col = straw[1]
                elif y >= y1 - 1:
                    col = straw[0]
                else:
                    col = straw[1] if x < 24 else straw[0]
            else:
                if x < 14 and y <= y0 + 2:
                    col = cream[5] if (x + y) % 3 != 0 else straw[5]
                elif x < 26 and y <= y0 + 2:
                    col = straw[4]
                elif y >= y1 - 1 or x > 37:
                    col = straw[2]
                else:
                    col = straw[3] if (x * 3 + y) % 5 != 0 else straw[4]
            put(px, w, h, x, y, col)

    # Sand texture grains and wet contact shadow under bottom hull
    for gx, gy, gc in [
        (4, 26, cream[4]),
        (6, 27, straw[2]),
        (9, 28, straw[4]),
        (15, 29, straw[2]),
        (24, 29, straw[1]),
        (33, 28, straw[4]),
        (41, 26, straw[3]),
        (43, 25, straw[4]),
    ]:
        put(px, w, h, gx, gy, gc)

    f1, n1, k1 = skiff_curves(3, 35, 17)
    f2, n2, k2 = skiff_curves(8, 40, 12)
    f3, n3, k3 = skiff_curves(13, 45, 7)

    # Opaque contact shadow cast by bottom skiff onto sand
    for x in range(4, 38):
        ky = k1.get(min(35, x), 22)
        for dy in (1, 2):
            sy = ky + dy
            if x in sand_bounds and sand_bounds[x][0] <= sy <= sand_bounds[x][1]:
                col = soil[0] if dy == 1 or sy == sand_bounds[x][1] else soil[1]
                put(px, w, h, x, sy, col)

    # 2. Nested Skiff 1 (bottom) interior, then Skiff 2, then Skiff 1 front wall overlap
    draw_skiff_interior(px, w, h, 3, 35, 17, f1, n1, is_top=False)

    draw_skiff_interior(px, w, h, 8, 40, 12, f2, n2, is_top=False)
    clip_2_by_1 = {x: n1[x] for x in range(8, 36)}
    draw_skiff_hull_front(px, w, h, 8, 40, 12, f2, n2, k2, clip_hull_below=clip_2_by_1)

    draw_skiff_hull_front(px, w, h, 3, 35, 17, f1, n1, k1, clip_hull_below=None)

    # 3. Nested Skiff 3 (top) with full pale interior exposed, cradled inside Skiff 2
    draw_skiff_interior(px, w, h, 13, 45, 7, f3, n3, is_top=True)
    clip_3_by_2 = {x: n2[x] for x in range(13, 41)}
    draw_skiff_hull_front(px, w, h, 13, 45, 7, f3, n3, k3, clip_hull_below=clip_3_by_2)

    # Re-assert Skiff 2 near gunwale rail in front of Skiff 3's tucked belly
    for x in range(13, 40):
        yn = n2[x]
        rim_col = blue[5] if x < 26 else (blue[4] if x < 36 else blue[3])
        put(px, w, h, x, yn, rim_col)
        if yn + 1 < n1.get(x, 99):
            put(px, w, h, x, yn + 1, blue[3] if x < 28 else blue[2])

    # Re-assert Skiff 1 near gunwale rail in front of Skiff 2's tucked belly
    for x in range(8, 35):
        yn = n1[x]
        rim_col = blue[5] if x < 21 else (blue[4] if x < 31 else blue[3])
        put(px, w, h, x, yn, rim_col)

    # Crisp bow stem highlights so the 3 staggered pointed bows read like steps
    for bx, by in ((3, 17), (8, 12), (13, 7)):
        put(px, w, h, bx, by, blue[0])
        put(px, w, h, bx + 1, by, blue[0])
        put(px, w, h, bx + 1, by + 1, blue[5])
        put(px, w, h, bx + 2, by + 1, blue[5])

    # Small coiled bow painter rope resting on the sand under bottom skiff bow
    for rx, ry, rc in [
        (4, 20, cream[2]),
        (4, 21, cream[3]),
        (5, 22, cream[3]),
        (5, 23, cream[4]),
        (4, 24, cream[4]),
        (5, 25, cream[3]),
        (6, 25, cream[4]),
        (7, 25, straw[1]),
    ]:
        put(px, w, h, rx, ry, rc)

    return img


def draw_oak_foot(px, w, h, x0, x1, is_left=True):
    fw = PAL["floorwood"]
    cedar = PAL["cedar"]
    # Broad squat oak foot: y=20..28, with 3/4 top bevel y=20..22 and front block y=23..28
    for y in range(20, 29):
        for x in range(x0, x1 + 1):
            if (y == 20 and (x == x0 or x == x1)) or (y == 28 and (x == x0 or x == x1)):
                continue
            is_border = (
                x == x0
                or x == x1
                or y == 20
                or y == 28
                or (y == 21 and (x == x0 or x == x1))
                or (y == 27 and (x == x0 or x == x1))
            )
            if is_border:
                put(px, w, h, x, y, fw[0])
            elif y <= 22:
                # 3/4 top plane of broad oak foot
                if is_left:
                    col = cedar[5] if (y == 21 and x <= x0 + 4) else fw[5]
                else:
                    col = fw[5] if (y == 21 and x <= x0 + 3) else fw[4]
                put(px, w, h, x, y, col)
            elif y == 23:
                # Crisp front edge highlight of oak foot block
                put(px, w, h, x, y, fw[5] if is_left else fw[4])
            else:
                # Front vertical oak grain face
                rel_x = (x - x0) / float(x1 - x0)
                if is_left:
                    base = fw[4] if rel_x < 0.55 else fw[3]
                    if y == 25 and x in (x0 + 2, x0 + 3, x0 + 5):
                        base = fw[3]
                    elif y == 26 and x in (x0 + 1, x0 + 4):
                        base = fw[5]
                else:
                    base = fw[3] if rel_x < 0.5 else fw[2]
                    if y == 25 and x in (x0 + 2, x0 + 4):
                        base = fw[2]
                    elif y == 26 and x in (x0 + 2, x0 + 3):
                        base = fw[4]
                if y == 27:
                    base = fw[2] if is_left else fw[1]
                put(px, w, h, x, y, base)


def make_braided_rope_chair():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    fw = PAL["floorwood"]
    cream = PAL["cream"]
    kuro = PAL["kuro"]

    # 1. Opaque contact shadow beneath broad oak feet
    for x in range(3, 12):
        put(px, w, h, x, 29, kuro[0])
        if 4 <= x <= 10:
            put(px, w, h, x, 28, kuro[0])
    for x in range(20, 29):
        put(px, w, h, x, 29, kuro[0])
        if 21 <= x <= 28:
            put(px, w, h, x, 28, kuro[0])

    # 2. Broad oak feet and recessed oak cross-stretcher
    for y in range(22, 26):
        for x in range(10, 22):
            if y == 22 or y == 25:
                put(px, w, h, x, y, fw[0])
            elif y == 23:
                put(px, w, h, x, y, fw[2] if x < 17 else fw[1])
            else:
                put(px, w, h, x, y, fw[3] if x < 16 else fw[2])

    draw_oak_foot(px, w, h, 3, 10, is_left=True)
    draw_oak_foot(px, w, h, 21, 28, is_left=False)

    # Squat oak back-stiles supporting backrest
    for x0, x1, lit in ((7, 9, True), (22, 24, False)):
        for y in range(7, 13):
            for x in range(x0, x1 + 1):
                if x == x0 or x == x1:
                    put(px, w, h, x, y, fw[0])
                else:
                    put(px, w, h, x, y, fw[4] if lit else fw[2])

    # 3. Squat backrest: woven rope splat + thick braided tarred-rope top rail
    for y in range(7, 13):
        for x in range(9, 23):
            if (x + y) % 2 == 0:
                put(px, w, h, x, y, cream[3] if x < 17 else cream[2])
            else:
                put(px, w, h, x, y, kuro[1] if y < 10 else cream[1])

    # Thick braided tarred-rope top backrest rail (x=6..25, y=3..8)
    back_mask = set()
    for y in range(2, 10):
        for x in range(5, 27):
            u = (x - 15.5) / 10.0
            yc = 5.0 + 1.1 * (u * u)
            if abs(x - 15.5) <= 10.2 and abs(y - yc) <= 1.85:
                back_mask.add((x, y))

    for (x, y) in back_mask:
        is_out = any((x + dx, y + dy) not in back_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_out:
            put(px, w, h, x, y, kuro[0])
        else:
            u = (x - 15.5) / 10.0
            yc = 5.0 + 1.1 * (u * u)
            braid = (x + y) % 3
            if y < yc - 0.2:
                col = kuro[5] if (braid != 0 and x < 19) else kuro[4]
                if braid == 1 and x < 14:
                    col = kuro[6]
            elif braid == 0:
                col = kuro[1]
            else:
                col = kuro[3] if x < 18 else kuro[2]
            put(px, w, h, x, y, col)

    # 4. Cream rope seat stretched tightly between left and right sides (x=9..22, y=12..22)
    for y in range(12, 23):
        for x in range(9, 23):
            if y == 12:
                # Back recess border of seat
                put(px, w, h, x, y, cream[1] if 10 <= x <= 21 else cream[0])
            elif y <= 18:
                # 3/4 top woven surface of stretched cream rope seat
                is_warp = x in (10, 15, 16, 21)
                in_right_shadow = x >= 21 or (y == 13 and x >= 19)
                if is_warp:
                    if y % 2 == 0:
                        col = cream[5] if not in_right_shadow else cream[3]
                    else:
                        col = cream[3] if not in_right_shadow else cream[2]
                else:
                    if y % 2 == 1:
                        if x <= 14 and y >= 14:
                            col = cream[6] if (x + y) % 3 != 0 else cream[5]
                        elif not in_right_shadow:
                            col = cream[5]
                        else:
                            col = cream[3]
                    else:
                        col = cream[3] if x <= 16 else cream[2]
                put(px, w, h, x, y, col)
            elif y <= 21:
                # Rolled front edge showing tight vertical turns of cream rope
                turn = (x - 9) % 2
                if y == 19:
                    if turn == 0:
                        col = cream[6] if x < 16 else cream[5]
                    else:
                        col = cream[4] if x < 17 else cream[3]
                elif y == 20:
                    if turn == 0:
                        col = cream[5] if x < 16 else cream[4]
                    else:
                        col = cream[2] if x < 18 else cream[1]
                else:
                    col = cream[2] if (turn == 0 and x < 16) else cream[1]
                put(px, w, h, x, y, col)
            else:
                put(px, w, h, x, y, cream[0])

    # 5. Two thick loops of braided tarred rope forming the squat arms
    left_pts = [
        (7.8, 6.8),
        (5.5, 7.2),
        (3.7, 9.0),
        (3.2, 12.0),
        (3.2, 15.5),
        (3.9, 18.5),
        (5.8, 19.6),
        (8.0, 19.2),
        (8.2, 15.5),
        (8.1, 11.2),
        (7.8, 6.8),
    ]
    right_pts = [(31.0 - px_x, px_y) for (px_x, px_y) in left_pts]

    for side_idx, pts in enumerate((left_pts, right_pts)):
        is_left = side_idx == 0
        loop_info = {}
        cum_len = [0.0]
        for i in range(len(pts) - 1):
            seg_l = math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1])
            cum_len.append(cum_len[-1] + seg_l)

        x_range = range(1, 11) if is_left else range(21, 31)
        for y in range(5, 22):
            for x in x_range:
                best_d = 99.0
                best_s = 0.0
                best_cx, best_cy = 0.0, 0.0
                for i in range(len(pts) - 1):
                    ax, ay = pts[i]
                    bx, by = pts[i + 1]
                    d, t = dist_to_segment(float(x), float(y), ax, ay, bx, by)
                    if d < best_d:
                        best_d = d
                        best_s = cum_len[i] + t * (cum_len[i + 1] - cum_len[i])
                        best_cx = ax + t * (bx - ax)
                        best_cy = ay + t * (by - ay)
                if best_d <= 1.65:
                    loop_info[(x, y)] = (best_d, best_s, best_cx, best_cy)

        for (x, y), (d, s, cx, cy) in loop_info.items():
            is_out = any((x + dx, y + dy) not in loop_info for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if is_out:
                put(px, w, h, x, y, kuro[0])
            else:
                nx = (x - cx) / 1.65
                ny = (y - cy) / 1.65
                nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))
                light = -0.55 * nx - 0.62 * ny + 0.56 * nz
                # Diagonal 3-strand braided hawser twist modulation
                twist = math.sin(s * 1.65 + (nx - ny) * 1.4)
                if twist < -0.45:
                    col = kuro[1] if light < 0.45 else kuro[2]
                else:
                    val = light + 0.18 * twist
                    if val > 0.62 and is_left:
                        col = kuro[6]
                    elif val > 0.42:
                        col = kuro[5] if is_left else kuro[4]
                    elif val > 0.18:
                        col = kuro[4] if is_left else kuro[3]
                    elif val > -0.08:
                        col = kuro[3] if is_left else kuro[2]
                    else:
                        col = kuro[1]
                put(px, w, h, x, y, col)

    return img


def make_harbor_seal_statue():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    conc = PAL["concrete"]
    pave = PAL["pavement"]
    mid = PAL["midori"]
    teal = PAL["teal"]

    # 1. Opaque contact shadow beneath square granite plinth
    for x in range(3, 29):
        put(px, w, h, x, 30, pave[0])
    for y in range(28, 31):
        put(px, w, h, 28, y, pave[0])

    # 2. Square granite plinth in strict 3/4 top-down perspective (y=15..29, x=4..27)
    # 3/4 Top plane (y=15..20)
    top_spans = {
        15: (6, 25),
        16: (5, 26),
        17: (5, 26),
        18: (5, 26),
        19: (4, 27),
        20: (4, 27),
    }
    for y, (x0, x1) in top_spans.items():
        for x in range(x0, x1 + 1):
            if y == 15 or x == x0 or x == x1 or (y == 16 and x in (5, 26)) or (y == 19 and x in (4, 27)):
                put(px, w, h, x, y, conc[0])
            elif y == 20:
                put(px, w, h, x, y, conc[6] if x < 19 else conc[5])
            else:
                col = conc[5] if (x < 18 and (x + y) % 4 != 0) else conc[4]
                if (x * 5 + y * 3) % 11 == 0:
                    col = conc[3]
                put(px, w, h, x, y, col)

    # Overhanging granite rim front lip (y=21..22, x=4..27)
    for y in (21, 22):
        for x in range(4, 28):
            if x in (4, 27):
                put(px, w, h, x, y, conc[0])
            elif y == 21:
                put(px, w, h, x, y, conc[6] if x < 16 else (conc[5] if x < 25 else conc[3]))
            else:
                put(px, w, h, x, y, conc[4] if x < 17 else (conc[3] if x < 25 else conc[2]))

    # Recessed granite plinth shaft with carved panel (y=23..27, x=5..26)
    for y in range(23, 28):
        for x in range(5, 27):
            if x in (5, 26):
                put(px, w, h, x, y, conc[0])
            elif y == 23:
                put(px, w, h, x, y, conc[1])
            elif x in (6, 7):
                put(px, w, h, x, y, conc[4] if y < 27 else conc[3])
            elif x in (24, 25):
                put(px, w, h, x, y, conc[2] if x == 24 else conc[1])
            else:
                # Carved inset granite plaque (x=8..23, y=24..27)
                if y == 24 or x == 8:
                    col = conc[2]
                elif y == 27 and x > 9:
                    col = conc[4]
                elif x == 23:
                    col = conc[4]
                else:
                    col = conc[3] if (x * 3 + y * 7) % 5 != 0 else (conc[4] if x < 16 else conc[2])
                put(px, w, h, x, y, col)

    # Stepped square plinth base foot (y=28..29, x=4..27)
    for x in range(4, 28):
        if x in (4, 27):
            put(px, w, h, x, 28, conc[0])
        else:
            put(px, w, h, x, 28, conc[5] if x < 17 else (conc[4] if x < 24 else conc[2]))
        put(px, w, h, x, 29, conc[0])

    # Cast shadow of bronze seal body onto top plane of granite plinth
    for y in range(17, 21):
        for x in range(11, 26):
            if px[x, y] != conc[0]:
                put(px, w, h, x, y, conc[2] if y < 20 else conc[3])

    # 3. Green bronze seal statue (upturned muzzle + plump body + two broad front flippers on rim)
    body_capsules = [
        # Upturned muzzle pointing skyward up-left
        (10.5, 2.0, 1.18, 12.6, 4.2, 2.05),
        # Rounded seal cranium
        (12.6, 4.2, 2.05, 14.6, 5.8, 2.85),
        # Sleek arched neck
        (14.6, 5.8, 2.85, 15.0, 9.2, 3.45),
        # Proud barrel chest
        (15.0, 9.2, 3.45, 14.6, 13.6, 4.45),
        # Belly / torso resting on plinth top
        (14.6, 13.6, 4.45, 17.0, 16.5, 4.05),
        # Hindquarters curving back-right on plinth
        (17.0, 16.5, 4.05, 20.8, 16.7, 2.65),
        (20.8, 16.7, 2.65, 23.0, 16.5, 1.65),
        # Forked hind tail flippers resting on back-right plinth top
        (22.8, 16.1, 1.35, 25.0, 15.6, 1.15),
        (22.8, 16.9, 1.35, 25.2, 17.7, 1.25),
    ]

    left_flipper_capsules = [
        (11.4, 14.8, 2.05, 9.0, 18.2, 2.05),
        (8.9, 18.8, 1.65, 5.8, 21.3, 1.25),
        (9.0, 18.9, 1.75, 7.6, 22.0, 1.35),
        (9.3, 18.9, 1.65, 9.8, 22.0, 1.30),
    ]

    right_flipper_capsules = [
        (17.6, 15.0, 2.10, 19.1, 18.4, 2.05),
        (18.8, 19.0, 1.65, 17.4, 22.0, 1.30),
        (19.2, 19.1, 1.75, 19.8, 22.1, 1.35),
        (19.5, 19.0, 1.65, 22.2, 21.4, 1.25),
    ]

    def sample_capsules(caps):
        mask = {}
        for y in range(0, 31):
            for x in range(0, 32):
                best_ratio = 99.0
                best_data = None
                for (ax, ay, ar, bx, by, br) in caps:
                    d, t = dist_to_segment(float(x), float(y), ax, ay, bx, by)
                    r = ar + t * (br - ar)
                    ratio = d / r
                    if ratio <= 1.0 and ratio < best_ratio:
                        best_ratio = ratio
                        cx = ax + t * (bx - ax)
                        cy = ay + t * (by - ay)
                        best_data = (cx, cy, r)
                if best_data is not None:
                    mask[(x, y)] = best_data
        return mask

    body_mask = sample_capsules(body_capsules)
    lflip_mask = sample_capsules(left_flipper_capsules)
    rflip_mask = sample_capsules(right_flipper_capsules)
    full_seal = set(body_mask.keys()) | set(lflip_mask.keys()) | set(rflip_mask.keys())

    def shade_bronze(x, y, cx, cy, r):
        dx = (x - cx) / max(0.8, r)
        dy = (y - cy) / max(0.8, r)
        r2 = min(0.94, dx * dx + dy * dy)
        nz = math.sqrt(1.0 - r2)
        dot = -0.58 * dx - 0.62 * dy + 0.53 * nz
        patina = (x * 7 + y * 13) % 11
        if dot > 0.77:
            return mid[7]
        if dot > 0.58:
            return mid[6]
        if dot > 0.38:
            return teal[4] if patina == 0 else mid[5]
        if dot > 0.16:
            return teal[3] if patina in (1, 2) else mid[4]
        if dot > -0.08:
            return mid[3]
        if dot > -0.30:
            return mid[2]
        return mid[1]

    # Render seal torso, upturned head, and hindquarters
    for (x, y), (cx, cy, r) in body_mask.items():
        is_ext = any((x + dx, y + dy) not in full_seal for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_ext:
            put(px, w, h, x, y, mid[0])
        else:
            put(px, w, h, x, y, shade_bronze(x, y, cx, cy, r))

    # Render both broad front flippers planted squarely on the plinth rim
    for flip_mask, is_left_flip in ((lflip_mask, True), (rflip_mask, False)):
        for (x, y), (cx, cy, r) in flip_mask.items():
            is_ext = any((x + dx, y + dy) not in full_seal for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            is_flip_edge = any((x + dx, y + dy) not in flip_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if is_ext:
                put(px, w, h, x, y, mid[0])
            elif is_flip_edge and (x, y) in body_mask and y >= 15:
                # Internal bronze crease separating broad flipper limbs from torso/hips
                if (is_left_flip and x >= 11) or (not is_left_flip and (x <= 17 or x >= 20)):
                    put(px, w, h, x, y, mid[1])
                else:
                    put(px, w, h, x, y, shade_bronze(x, y, cx, cy, r))
            else:
                put(px, w, h, x, y, shade_bronze(x, y, cx, cy, r))

    # Crisp sculptural flipper digit ridges & webbing grooves on the plinth rim
    for rx, ry, rc in [
        # Viewer-left broad front flipper digits gripping front-left granite rim
        (6, 21, mid[6]),
        (7, 20, mid[6]),
        (7, 21, mid[2]),
        (8, 20, mid[6]),
        (8, 21, mid[5]),
        (8, 22, mid[5]),
        (9, 20, mid[2]),
        (9, 21, mid[2]),
        (10, 20, mid[5]),
        (10, 21, mid[5]),
        # Viewer-right broad front flipper digits gripping front-right granite rim
        (17, 20, mid[5]),
        (17, 21, mid[5]),
        (18, 20, mid[2]),
        (18, 21, mid[2]),
        (19, 20, mid[6]),
        (19, 21, mid[5]),
        (19, 22, mid[4]),
        (20, 20, mid[2]),
        (20, 21, mid[2]),
        (21, 20, mid[5]),
        (21, 21, mid[4]),
    ]:
        if (rx, ry) in full_seal:
            put(px, w, h, rx, ry, rc)

    # Small cast shadows directly beneath the gripping flipper tips on the plinth face
    for sx_p in (6, 7, 8, 9, 10, 17, 18, 19, 20, 21, 22):
        if (sx_p, 23) not in full_seal and px[sx_p, 23][3] == 255 and px[sx_p, 23] != conc[0]:
            put(px, w, h, sx_p, 23, conc[1])
        if (sx_p, 24) not in full_seal and (sx_p, 23) in full_seal and px[sx_p, 24] != conc[0]:
            put(px, w, h, sx_p, 24, conc[1])

    # Hand-tuned upturned seal muzzle, specular bronze nose tip, mouth line, and eye
    put(px, w, h, 10, 1, mid[0])
    put(px, w, h, 11, 1, mid[0])
    put(px, w, h, 10, 2, mid[0])
    put(px, w, h, 11, 2, mid[7])  # Gleaming upturned bronze snout highlight
    put(px, w, h, 12, 2, mid[0])
    put(px, w, h, 10, 3, mid[0])
    put(px, w, h, 11, 3, mid[6])
    put(px, w, h, 12, 3, mid[6])
    put(px, w, h, 11, 4, mid[2])  # Upturned mouth crease
    put(px, w, h, 13, 3, mid[6])  # Brow highlight
    put(px, w, h, 13, 4, mid[0])  # Sculpted bronze eye socket
    put(px, w, h, 14, 4, mid[5])

    return img


def validate_sprite(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{name}: color {(r, g, b)} at ({x}, {y}) not in locked palette")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(16034)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Touch ImageDraw to keep PIL drawing utilities available per contract
    _ = ImageDraw

    sprites = [
        ("fa-nested-harbor-skiffs", (48, 32), make_nested_harbor_skiffs()),
        ("fa-braided-rope-chair", (32, 32), make_braided_rope_chair()),
        ("fa-harbor-seal-statue", (32, 32), make_harbor_seal_statue()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()