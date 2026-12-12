import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(h):
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


VALID_RGBS = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


class PixelCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px_access = self.img.load()

    def px(self, x, y, hex_color):
        ix, iy = int(round(x)), int(round(y))
        if 0 <= ix < self.w and 0 <= iy < self.h:
            self.px_access[ix, iy] = hex_to_rgba(hex_color)

    def get_alpha(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px_access[x, y][3]
        return 0

    def rect(self, x0, y0, x1, y1, hex_color):
        c = hex_to_rgba(hex_color)
        for y in range(max(0, int(y0)), min(self.h, int(y1) + 1)):
            for x in range(max(0, int(x0)), min(self.w, int(x1) + 1)):
                self.px_access[x, y] = c

    def line(self, x0, y0, x1, y1, hex_color):
        ix0, iy0 = int(round(x0)), int(round(y0))
        ix1, iy1 = int(round(x1)), int(round(y1))
        dx = abs(ix1 - ix0)
        dy = -abs(iy1 - iy0)
        sx = 1 if ix0 < ix1 else -1
        sy = 1 if iy0 < iy1 else -1
        err = dx + dy
        while True:
            self.px(ix0, iy0, hex_color)
            if ix0 == ix1 and iy0 == iy1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                ix0 += sx
            if e2 <= dx:
                err += dx
                iy0 += sy

    def ellipse_mask(self, cx, cy, rx, ry, angle_deg=0.0):
        rad = math.radians(angle_deg)
        ca, sa = math.cos(rad), math.sin(rad)
        pts = set()
        for y in range(self.h):
            for x in range(self.w):
                dx = x - cx
                dy = y - cy
                ux = (dx * ca + dy * sa) / max(0.001, rx)
                uy = (-dx * sa + dy * ca) / max(0.001, ry)
                if ux * ux + uy * uy <= 1.0:
                    pts.add((x, y))
        return pts

    def poly_mask(self, points):
        mask_img = Image.new("1", (self.w, self.h), 0)
        draw = ImageDraw.Draw(mask_img)
        int_pts = [(int(round(px)), int(round(py))) for px, py in points]
        if len(int_pts) >= 3:
            draw.polygon(int_pts, fill=1, outline=1)
        elif len(int_pts) == 2:
            draw.line(int_pts, fill=1)
        m_px = mask_img.load()
        pts = set()
        for y in range(self.h):
            for x in range(self.w):
                if m_px[x, y]:
                    pts.add((x, y))
        return pts

    def outer_outline(self, mask):
        out = set()
        for x, y in mask:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.w and 0 <= ny < self.h and (nx, ny) not in mask:
                    out.add((nx, ny))
        return out

    def inner_outline(self, mask):
        inn = set()
        for x, y in mask:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if (nx, ny) not in mask:
                    inn.add((x, y))
                    break
        return inn


def draw_pointed_leaf(cv, bx, by, tx, ty, half_w, ramp, shade_bias=0):
    vx, vy = tx - bx, ty - by
    length = math.hypot(vx, vy)
    if length < 1.0:
        return
    ux, uy = vx / length, vy / length
    nx, ny = -uy, ux
    pts = [
        (bx, by),
        (bx + vx * 0.25 + nx * half_w * 0.85, by + vy * 0.25 + ny * half_w * 0.85),
        (bx + vx * 0.55 + nx * half_w * 1.0, by + vy * 0.55 + ny * half_w * 1.0),
        (bx + vx * 0.80 + nx * half_w * 0.48, by + vy * 0.80 + ny * half_w * 0.48),
        (tx, ty),
        (bx + vx * 0.80 - nx * half_w * 0.48, by + vy * 0.80 - ny * half_w * 0.48),
        (bx + vx * 0.55 - nx * half_w * 1.0, by + vy * 0.55 - ny * half_w * 1.0),
        (bx + vx * 0.25 - nx * half_w * 0.85, by + vy * 0.25 - ny * half_w * 0.85),
    ]
    interior = cv.poly_mask(pts)
    tip_pt = (int(round(tx)), int(round(ty)))
    if 0 <= tip_pt[0] < cv.w and 0 <= tip_pt[1] < cv.h:
        interior.add(tip_pt)

    outline = cv.outer_outline(interior)
    for ox, oy in outline:
        cv.px(ox, oy, ramp[0])

    cx = (bx + tx) * 0.5
    cy = (by + ty) * 0.5
    for x, y in interior:
        t = ((x - bx) * ux + (y - by) * uy) / length
        light_val = -0.65 * (x - cx) - 0.75 * (y - cy)
        idx = 3 + shade_bias
        if light_val > 1.2:
            idx = 4 + shade_bias
        if light_val > 2.8 and t > 0.35:
            idx = 5 + shade_bias
        if light_val < -1.0 or t < 0.2:
            idx = 2 + shade_bias
        if light_val < -2.6:
            idx = 1 + max(0, shade_bias)
        idx = max(1, min(len(ramp) - 1, idx))
        cv.px(x, y, ramp[idx])

    # Midrib vein highlight
    steps = max(2, int(length * 0.75))
    for i in range(1, steps):
        f = i / float(steps + 1)
        mx = bx + vx * f
        my = by + vy * f
        v_idx = min(len(ramp) - 1, max(2, 4 + shade_bias + (1 if f > 0.45 else 0)))
        if (int(round(mx)), int(round(my))) in interior:
            cv.px(mx, my, ramp[v_idx])


def build_fallen_sunflower_roots():
    random.seed(101)
    cv = PixelCanvas(48, 32)
    fol = PALETTE["foliage"]
    moss = PALETTE["moss"]
    yel = PALETTE["yellow"]
    org = PALETTE["orange"]
    wood = PALETTE["wood"]
    cedar = PALETTE["cedar"]
    soil = PALETTE["soil"]
    straw = PALETTE["straw"]
    ink = PALETTE["ink"]

    # 1. Ground contact shadows (flower base, cast shadow below lifted stalk, root ball base)
    flower_sh = cv.ellipse_mask(13.0, 25.5, 9.5, 2.6)
    stalk_sh = cv.ellipse_mask(28.5, 24.2, 7.2, 1.5)
    root_sh = cv.ellipse_mask(40.0, 24.5, 5.8, 2.2)
    for x, y in flower_sh | stalk_sh | root_sh:
        cv.px(x, y, soil[0])
    for x, y in cv.ellipse_mask(13.0, 25.2, 6.5, 1.5) | cv.ellipse_mask(40.0, 24.2, 3.8, 1.3):
        cv.px(x, y, ink[0])

    # 2. Back broad sunflower leaf behind stalk
    draw_pointed_leaf(cv, 26, 13, 32, 5, 2.7, fol, shade_bias=0)

    # 3. Compact 3D brown root ball on right (x=35..46, y=7..24), lifting the stalk
    clod_mask = (
        cv.ellipse_mask(40.0, 15.8, 5.2, 7.2)
        | cv.ellipse_mask(38.5, 12.2, 3.8, 4.2)
        | cv.ellipse_mask(42.0, 17.5, 3.6, 4.8)
        | cv.ellipse_mask(37.5, 18.5, 3.2, 4.0)
    )
    clod_inner = clod_mask - cv.inner_outline(clod_mask)
    for x, y in clod_mask:
        cv.px(x, y, soil[0])

    for x, y in clod_inner:
        # Top plane ~ y=9..14, front face ~ y=14..22
        if y <= 12:
            shade = soil[4] if x <= 40 else soil[3]
            if x <= 39 and y <= 11:
                shade = soil[5]
        elif y <= 15:
            shade = soil[3] if x <= 39 else soil[2]
            if (x + y) % 3 == 0 and x <= 38:
                shade = soil[4]
        elif y <= 19:
            shade = soil[2] if x <= 40 else soil[1]
            if (x * 3 + y) % 5 == 0:
                shade = soil[3] if x <= 39 else wood[1]
        else:
            shade = soil[1] if x <= 39 else soil[0]
            if x == 37 and y == 20:
                shade = soil[2]
        cv.px(x, y, shade)

    # Chunky clod crevices inside root ball
    for cx_p, cy_p in [(39, 14), (40, 15), (42, 14), (38, 18), (41, 19), (43, 17)]:
        cv.px(cx_p, cy_p, soil[1])
    cv.px(40, 16, soil[0])
    cv.px(38, 10, soil[5])
    cv.px(39, 10, soil[5])

    # Tangled fibrous root tendrils wrapping root ball and poking out
    tendrils = [
        [(36, 13), (38, 12), (40, 11), (42, 10), (44, 9)],
        [(37, 15), (39, 16), (41, 15), (43, 14), (45, 14), (46, 15)],
        [(36, 17), (38, 19), (40, 20), (42, 21), (44, 22)],
        [(41, 12), (42, 14), (43, 16), (45, 18), (46, 19)],
        [(37, 21), (36, 23), (35, 24)],
    ]
    for path in tendrils:
        for i, (rx, ry) in enumerate(path):
            in_clod = (rx, ry) in clod_inner
            if in_clod:
                c = cedar[5] if ry < 14 and rx < 42 else (cedar[4] if ry < 18 else cedar[3])
                cv.px(rx, ry, c)
            else:
                # Protruding root tip outlined or dark-tipped
                cv.px(rx, ry, wood[0] if i == len(path) - 1 else cedar[3])
                if ry + 1 < 32 and cv.get_alpha(rx, ry + 1) == 0:
                    cv.px(rx, ry + 1, soil[0])

    # Small loose dirt crumbs near root ball
    cv.px(34, 24, soil[2])
    cv.px(34, 25, soil[0])
    cv.px(45, 24, soil[1])
    cv.px(45, 25, soil[0])

    # 4. Lifted broken green stalk (elevated at root ball y=12..14, sloping down to flower head y=16..18, kink/crack at x=28..29)
    stalk_mask = set()
    # Left stalk segment: (19, 17.2) -> (28, 12.2)
    for step in range(28):
        t = step / 27.0
        sx = 19.0 + t * 9.0
        sy = 17.2 - t * 5.0
        stalk_mask |= cv.ellipse_mask(sx, sy, 1.8, 1.9)
    # Right stalk segment lifted by root ball: (29.2, 13.8) -> (36.5, 12.6)
    for step in range(22):
        t = step / 21.0
        sx = 29.2 + t * 7.3
        sy = 13.8 - t * 1.2
        stalk_mask |= cv.ellipse_mask(sx, sy, 1.9, 1.9)

    stalk_outline = cv.outer_outline(stalk_mask)
    for ox, oy in stalk_outline:
        if ox <= 36:
            cv.px(ox, oy, fol[0])

    for sx, sy in stalk_mask:
        # Cylindrical top-left lit stalk shading
        expected_y = (17.2 - ((sx - 19.0) / 9.0) * 5.0) if sx <= 28 else (13.8 - ((sx - 29.2) / 7.3) * 1.2)
        dy = sy - expected_y
        if sx >= 35:
            # Woody pale-green root collar transition
            c = moss[4] if dy < -0.5 else (moss[3] if dy < 0.6 else moss[1])
        else:
            if dy < -0.7:
                c = fol[5]
            elif dy < 0.2:
                c = fol[4]
            elif dy < 0.9:
                c = fol[3]
            else:
                c = fol[1]
        cv.px(sx, sy, c)

    # Exposed jagged splintered break at the stalk bend (x=28..30, y=10..15)
    cv.px(28, 10, fol[0])
    cv.px(29, 10, fol[0])
    cv.px(28, 11, fol[5])
    cv.px(29, 11, straw[5])
    cv.px(30, 11, fol[0])
    cv.px(28, 12, straw[4])
    cv.px(29, 12, straw[5])
    cv.px(29, 13, straw[3])
    cv.px(28, 13, straw[2])
    cv.px(30, 12, straw[4])
    cv.px(28, 14, fol[1])
    cv.px(28, 15, fol[0])

    # 5. Front drooping broad sunflower leaf resting down toward ground
    draw_pointed_leaf(cv, 24, 16, 31, 24, 3.0, fol, shade_bias=0)

    # Green calyx / receptacle cup peeking under right-bottom of flower head
    calyx_mask = cv.ellipse_mask(18.0, 20.5, 4.2, 3.2)
    for ox, oy in cv.outer_outline(calyx_mask):
        cv.px(ox, oy, fol[0])
    for x, y in calyx_mask:
        cv.px(x, y, fol[3] if y < 20 else (fol[2] if y < 22 else fol[1]))

    # 6. Face-up ochre sunflower petal disk (x=1..24, y=4..26) in 3/4 view
    cx, cy = 12.5, 15.0
    num_petals = 14
    petal_defs = []
    for i in range(num_petals):
        ang = (2.0 * math.pi * i) / num_petals + 0.15
        petal_defs.append((math.sin(ang), i, ang))
    # Sort back-to-front (smaller sin(ang) = higher on screen = back)
    petal_defs.sort(key=lambda item: item[0])

    all_petals_mask = set()
    per_petal_masks = []

    for _, idx, ang in petal_defs:
        ca, sa = math.cos(ang), math.sin(ang)
        # Foreshortened 3/4 projection: wider horizontally (rx=10.8), shorter vertically (ry=8.6)
        bx = cx + ca * 4.2
        by = cy + sa * 3.0
        tx = cx + ca * 10.8
        ty = cy + sa * 8.6
        px_dir = tx - bx
        py_dir = ty - by
        plen = math.hypot(px_dir, py_dir)
        ux, uy = px_dir / plen, py_dir / plen
        nx, ny = -uy, ux
        hw = 2.25 if abs(ca) > 0.5 else 2.55
        pts = [
            (bx - ux * 0.6, by - uy * 0.6),
            (bx + px_dir * 0.30 + nx * hw * 0.90, by + py_dir * 0.30 + ny * hw * 0.90),
            (bx + px_dir * 0.65 + nx * hw * 0.85, by + py_dir * 0.65 + ny * hw * 0.85),
            (tx, ty),
            (bx + px_dir * 0.65 - nx * hw * 0.85, by + py_dir * 0.65 - ny * hw * 0.85),
            (bx + px_dir * 0.30 - nx * hw * 0.90, by + py_dir * 0.30 - ny * hw * 0.90),
        ]
        pmask = cv.poly_mask(pts)
        pmask.add((int(round(tx)), int(round(ty))))
        all_petals_mask |= pmask
        per_petal_masks.append((ang, bx, by, tx, ty, pmask))

    # Front 3/4 vertical thickness under front-facing petals (y >= 18)
    front_rim = set()
    for x, y in all_petals_mask:
        if y >= 18 and (x, y + 1) not in all_petals_mask and y + 1 < 32:
            front_rim.add((x, y + 1))
    combined_flower = all_petals_mask | front_rim

    for ox, oy in cv.outer_outline(combined_flower):
        cv.px(ox, oy, yel[0])

    for x, y in front_rim:
        cv.px(x, y, yel[1] if x < 13 else org[1])

    # Render each petal back-to-front with ochre volume & separation creases
    for ang, bx, by, tx, ty, pmask in per_petal_masks:
        ca, sa = math.cos(ang), math.sin(ang)
        is_top_left = (ca + sa) < 0.0
        is_bright = (ca < 0.2 and sa < 0.1)
        p_border = cv.inner_outline(pmask)
        for x, y in pmask:
            dist = math.hypot((x - cx) / 10.8, (y - cy) / 8.6)
            if (x, y) in p_border and dist < 0.88:
                # Subtle crease between overlapping petals
                c = yel[2] if is_top_left else org[2]
            elif dist < 0.56:
                # Deep warm amber-ochre ring near seed disk
                c = org[3] if is_top_left else org[2]
            elif dist < 0.80:
                if is_bright:
                    c = yel[4]
                elif is_top_left:
                    c = yel[3]
                else:
                    c = org[4] if sa < 0.4 else yel[2]
            else:
                if is_bright:
                    c = yel[5] if (x + y) % 2 == 0 else yel[4]
                elif is_top_left:
                    c = yel[4]
                else:
                    c = yel[3] if sa < 0.5 else org[3]
            cv.px(x, y, c)

    # 7. Domed central seed disk (foreshortened ellipse at cx=12.5, cy=14.8)
    disk_outer = cv.ellipse_mask(12.5, 14.8, 5.4, 3.8)
    disk_inner = cv.ellipse_mask(12.5, 14.6, 4.3, 2.8)

    for x, y in disk_outer - disk_inner:
        if y >= 17:
            cv.px(x, y, wood[1])
        elif x + y < 26:
            cv.px(x, y, org[2])
        else:
            cv.px(x, y, org[1])

    for x, y in disk_inner:
        top_left_score = (12.5 - x) + (14.6 - y) * 1.3
        if (x + y) % 2 == 0:
            # Seed bump
            if top_left_score > 1.8:
                c = cedar[4]
            elif top_left_score > -0.5:
                c = wood[4]
            else:
                c = wood[2]
        else:
            # Dark seed pocket
            if top_left_score > 1.5:
                c = wood[2]
            elif top_left_score > -1.2:
                c = wood[1]
            else:
                c = wood[0]
        cv.px(x, y, c)

    # Crisp floret rim sparks on top-left of seed disk
    cv.px(10, 12, yel[2])
    cv.px(12, 12, cedar[4])
    cv.px(9, 13, org[3])

    return cv.img


def build_wild_pear_halves():
    cv = PixelCanvas(32, 16)
    fol = PALETTE["foliage"]
    moss = PALETTE["moss"]
    pink = PALETTE["pink"]
    red = PALETTE["red"]
    wood = PALETTE["wood"]
    cedar = PALETTE["cedar"]
    cream = PALETTE["cream"]
    soil = PALETTE["soil"]
    ink = PALETTE["ink"]

    # 1. Opaque ground contact shadow under both halves (leaving space under raised blunt stem)
    for x in range(4, 15):
        cv.px(x, 13, ink[0] if 6 <= x <= 12 else soil[0])
    for x in range(6, 13):
        cv.px(x, 14, soil[0])
    for x in range(18, 26):
        cv.px(x, 13, ink[0] if 19 <= x <= 24 else soil[0])
    for x in range(19, 24):
        cv.px(x, 14, soil[0])

    # 2. Larger Left Half (x=1..15, y=1..12), cut-side up
    # Top outline & back curling green skin rim
    for x in range(5, 13):
        cv.px(x, 1, fol[0])

    cv.px(3, 2, fol[0])
    cv.px(4, 2, fol[0])
    for x, c in [(5, fol[5]), (6, fol[5]), (7, fol[5]), (8, fol[4]), (9, fol[4]), (10, fol[4]), (11, fol[3]), (12, fol[3])]:
        cv.px(x, 2, c)
    cv.px(13, 2, fol[0])
    cv.px(14, 2, fol[0])

    # Row 3: thick green skin curling inward over upper magenta flesh edge
    row3 = [
        (2, fol[0]), (3, fol[5]), (4, moss[4]),
        (5, moss[4]), (6, red[1]), (7, red[1]), (8, pink[1]), (9, pink[1]), (10, pink[2]), (11, pink[1]), (12, moss[3]),
        (13, fol[4]), (14, fol[3]), (15, fol[0]),
    ]
    for x, c in row3:
        cv.px(x, 3, c)

    # Row 4: curling green skin sides + seeded magenta flesh
    row4 = [
        (1, fol[0]), (2, fol[5]), (3, moss[4]),
        (4, red[1]), (5, pink[1]), (6, pink[2]), (7, pink[0]), (8, pink[3]), (9, pink[3]), (10, pink[2]), (11, pink[0]), (12, pink[2]), (13, pink[1]),
        (14, fol[3]), (15, fol[0]),
    ]
    for x, c in row4:
        cv.px(x, 4, c)

    # Row 5: glossy wet center of magenta flesh
    row5 = [
        (1, fol[0]), (2, fol[4]), (3, moss[4]),
        (4, pink[1]), (5, pink[2]), (6, pink[3]), (7, pink[4]), (8, pink[5]), (9, pink[4]), (10, pink[3]), (11, pink[2]), (12, pink[2]), (13, red[1]),
        (14, fol[3]), (15, fol[0]),
    ]
    for x, c in row5:
        cv.px(x, 5, c)

    # Row 6: lower magenta flesh + seeds
    row6 = [
        (1, fol[0]), (2, fol[4]), (3, moss[3]),
        (4, pink[2]), (5, pink[0]), (6, pink[3]), (7, pink[3]), (8, pink[4]), (9, pink[3]), (10, pink[0]), (11, pink[3]), (12, pink[2]), (13, pink[1]),
        (14, fol[2]), (15, fol[0]),
    ]
    for x, c in row6:
        cv.px(x, 6, c)

    # Row 7: front inner curl transition
    row7 = [
        (2, fol[0]), (3, fol[4]), (4, moss[4]),
        (5, pink[2]), (6, pink[3]), (7, pink[2]), (8, pink[0]), (9, pink[3]), (10, pink[2]), (11, pink[1]), (12, moss[3]),
        (13, fol[3]), (14, fol[2]), (15, fol[0]),
    ]
    for x, c in row7:
        cv.px(x, 7, c)

    # Row 8: thick curled green skin front lip catching top-left light
    row8 = [
        (2, fol[0]), (3, fol[4]), (4, fol[5]), (5, fol[5]), (6, moss[4]), (7, moss[4]),
        (8, fol[5]), (9, fol[4]), (10, fol[4]), (11, fol[3]), (12, fol[3]), (13, fol[2]), (14, fol[2]), (15, fol[0]),
    ]
    for x, c in row8:
        cv.px(x, 8, c)

    # Row 9..11: 3/4 front rounded outer green skin belly with pale prickly-pear areole specks
    row9 = [
        (2, fol[0]), (3, fol[3]), (4, fol[4]), (5, cream[4]), (6, fol[3]), (7, fol[3]),
        (8, fol[3]), (9, fol[3]), (10, fol[2]), (11, fol[2]), (12, cream[4]), (13, fol[2]), (14, fol[1]), (15, fol[0]),
    ]
    for x, c in row9:
        cv.px(x, 9, c)

    row10 = [
        (2, fol[0]), (3, fol[2]), (4, fol[3]), (5, fol[3]), (6, fol[2]), (7, fol[2]),
        (8, cream[4]), (9, fol[2]), (10, fol[2]), (11, fol[1]), (12, fol[1]), (13, fol[1]), (14, fol[1]), (15, fol[0]),
    ]
    for x, c in row10:
        cv.px(x, 10, c)

    row11 = [
        (3, fol[0]), (4, fol[2]), (5, fol[2]), (6, fol[1]), (7, fol[1]), (8, fol[1]),
        (9, fol[1]), (10, fol[1]), (11, fol[1]), (12, fol[1]), (13, fol[1]), (14, fol[0]),
    ]
    for x, c in row11:
        cv.px(x, 11, c)

    for x in range(4, 14):
        cv.px(x, 12, fol[0])

    # 3. Smaller Right Half (x=16..26 fruit + x=27..30 blunt stem, y=3..12), cut-side up
    for x in range(19, 25):
        cv.px(x, 3, fol[0])

    r_row4 = [
        (17, fol[0]), (18, fol[0]),
        (19, fol[5]), (20, fol[5]), (21, fol[4]), (22, fol[4]), (23, fol[3]), (24, fol[3]),
        (25, fol[0]), (26, fol[0]),
    ]
    for x, c in r_row4:
        cv.px(x, 4, c)

    # Row 5: curling skin + upper magenta flesh + top outline of blunt stem
    r_row5 = [
        (16, fol[0]), (17, fol[5]), (18, moss[4]),
        (19, red[1]), (20, pink[1]), (21, pink[2]), (22, pink[2]), (23, pink[1]), (24, moss[3]),
        (25, fol[3]), (26, fol[2]),
        (27, wood[0]), (28, wood[0]), (29, wood[0]),
    ]
    for x, c in r_row5:
        cv.px(x, 5, c)

    # Row 6: magenta flesh highlight & seed + lit top of blunt woody stem
    r_row6 = [
        (16, fol[0]), (17, fol[4]), (18, moss[4]),
        (19, pink[1]), (20, pink[3]), (21, pink[4]), (22, pink[5]), (23, pink[0]), (24, pink[2]),
        (25, moss[3]), (26, fol[3]),
        (27, wood[4]), (28, wood[5]), (29, cedar[4]), (30, wood[0]),
    ]
    for x, c in r_row6:
        cv.px(x, 6, c)

    # Row 7: lower magenta flesh & seeds + mid-front of blunt stem
    r_row7 = [
        (16, fol[0]), (17, fol[4]), (18, moss[3]),
        (19, pink[2]), (20, pink[0]), (21, pink[3]), (22, pink[3]), (23, pink[2]), (24, pink[0]),
        (25, fol[3]), (26, fol[2]),
        (27, wood[3]), (28, wood[3]), (29, wood[4]), (30, wood[0]),
    ]
    for x, c in r_row7:
        cv.px(x, 7, c)

    # Row 8: front curled green skin rim + shaded bottom face of blunt stem
    r_row8 = [
        (16, fol[0]), (17, fol[4]), (18, fol[5]), (19, moss[4]), (20, moss[4]),
        (21, fol[4]), (22, fol[4]), (23, fol[3]), (24, fol[3]), (25, fol[2]), (26, fol[1]),
        (27, wood[1]), (28, wood[2]), (29, wood[2]), (30, wood[0]),
    ]
    for x, c in r_row8:
        cv.px(x, 8, c)

    # Row 9: front green belly + blunt stem bottom outline
    r_row9 = [
        (17, fol[0]), (18, fol[3]), (19, cream[4]), (20, fol[3]), (21, fol[3]),
        (22, fol[2]), (23, fol[2]), (24, fol[1]), (25, fol[1]), (26, fol[0]),
        (27, wood[0]), (28, wood[0]), (29, wood[0]),
    ]
    for x, c in r_row9:
        cv.px(x, 9, c)

    r_row10 = [
        (17, fol[0]), (18, fol[2]), (19, fol[3]), (20, fol[2]), (21, fol[2]),
        (22, cream[4]), (23, fol[1]), (24, fol[1]), (25, fol[1]), (26, fol[0]),
    ]
    for x, c in r_row10:
        cv.px(x, 10, c)

    r_row11 = [
        (18, fol[0]), (19, fol[2]), (20, fol[1]), (21, fol[1]), (22, fol[1]), (23, fol[1]), (24, fol[1]), (25, fol[0]),
    ]
    for x, c in r_row11:
        cv.px(x, 11, c)

    for x in range(19, 25):
        cv.px(x, 12, fol[0])

    return cv.img


def draw_umbel_plate(cv, cx, cy, rx, ry, cream_ramp, yel_ramp, fol_ramp):
    # Build scalloped flat elderflower plate silhouette from main horizontal ellipse + rim puffs
    top_mask = cv.ellipse_mask(cx, cy, rx, ry)
    num_lobes = 10
    for i in range(num_lobes):
        ang = (2.0 * math.pi * i) / num_lobes + 0.2
        lx = cx + math.cos(ang) * (rx - 1.1)
        ly = cy + math.sin(ang) * (ry - 0.7)
        top_mask |= cv.ellipse_mask(lx, ly, 2.0, 1.3)

    # Add 2px front 3/4 vertical thickness rim on bottom half
    front_edge = set()
    for x, y in top_mask:
        if y >= cy:
            if (x, y + 1) not in top_mask and y + 1 < cv.h:
                front_edge.add((x, y + 1))
            if y >= cy + 1.0 and (x, y + 2) not in top_mask and y + 2 < cv.h:
                front_edge.add((x, y + 2))

    full_plate = top_mask | front_edge
    outline = cv.outer_outline(full_plate)

    # Delicate green umbel pedicels peeking just beneath front rim
    for sx in (int(round(cx - 2)), int(round(cx)), int(round(cx + 2))):
        by = int(round(cy + ry + 2))
        if 0 <= sx < cv.w and 0 <= by < cv.h:
            cv.px(sx, by, fol_ramp[3] if sx <= cx else fol_ramp[2])

    for ox, oy in outline:
        cv.px(ox, oy, cream_ramp[0])

    # Shade front rim (depth face of the flat blossom plate)
    for x, y in front_edge:
        if x < cx - 1:
            c = cream_ramp[3]
        elif x < cx + 3:
            c = cream_ramp[2]
        else:
            c = cream_ramp[1]
        cv.px(x, y, c)

    # Shade broad flat top surface with frothy tiny floret texture
    for x, y in top_mask:
        light = (cx - x) * 0.45 + (cy - y) * 0.9
        if (x * 3 + y * 5) % 7 == 0:
            # Tiny dimple between floret clusters
            c = cream_ramp[3] if light >= -0.5 else cream_ramp[2]
        elif light > 1.2:
            c = cream_ramp[6] if (x + y) % 2 == 0 else cream_ramp[5]
        elif light > -1.2:
            c = cream_ramp[5] if (x + y) % 2 == 0 else cream_ramp[4]
        else:
            c = cream_ramp[4] if (x + y) % 3 != 0 else cream_ramp[3]
        cv.px(x, y, c)

    # Stamp crisp cross-shaped bright florets & tiny warm pollen centers on flat top plane
    floret_offsets = [(-3, -1), (0, -2), (3, -1), (-2, 1), (2, 1)]
    for dx, dy in floret_offsets:
        fx, fy = int(round(cx + dx)), int(round(cy + dy))
        if (fx, fy) in top_mask:
            cv.px(fx, fy, yel_ramp[4] if dx <= 0 else cream_ramp[4])
            for nx, ny in ((fx - 1, fy), (fx + 1, fy), (fx, fy - 1), (fx, fy + 1)):
                if (nx, ny) in top_mask:
                    cv.px(nx, ny, cream_ramp[6] if dx + dy <= 1 else cream_ramp[5])


def build_elderflower_fork():
    random.seed(202)
    cv = PixelCanvas(32, 32)
    fol = PALETTE["foliage"]
    wood = PALETTE["wood"]
    cream = PALETTE["cream"]
    yel = PALETTE["yellow"]
    soil = PALETTE["soil"]
    ink = PALETTE["ink"]

    # 1. Ground contact shadow under forked trunk base & overhanging low leaves
    sh_main = cv.ellipse_mask(15.5, 28.0, 7.2, 2.0)
    sh_left = cv.ellipse_mask(7.5, 26.2, 3.2, 1.3)
    sh_right = cv.ellipse_mask(23.5, 27.0, 3.2, 1.3)
    for x, y in sh_main | sh_left | sh_right:
        cv.px(x, y, soil[0])
    for x, y in cv.ellipse_mask(15.5, 27.8, 4.5, 1.2):
        cv.px(x, y, ink[0])

    # Tiny fallen cream blossom specks on ground shadow
    cv.px(8, 26, cream[4])
    cv.px(22, 27, cream[5])

    # 2. Dark under-canopy interior foliage behind the upper fork (keeps front Y-trunk high-contrast)
    canopy_back = cv.ellipse_mask(10.0, 14.0, 5.8, 4.2) | cv.ellipse_mask(21.5, 15.0, 5.8, 4.2) | cv.ellipse_mask(15.5, 13.0, 4.5, 3.8)
    for ox, oy in cv.outer_outline(canopy_back):
        cv.px(ox, oy, fol[0])
    for x, y in canopy_back:
        cv.px(x, y, fol[1] if y >= 13 else fol[2])

    # 3. Pointed green elder leaflets radiating around & below the plates, leaving front Y-trunk open
    leaf_specs = [
        # Upper/back pointed leaflets peeking above & between the two plates
        (8, 7, 3, 2, 2.0, 1),
        (15, 9, 15, 2, 2.0, 0),
        (17, 10, 18, 3, 1.9, 0),
        (23, 8, 28, 3, 2.0, 0),
        # Left spray of pointed leaves underneath left blossom plate
        (9, 12, 1, 11, 2.2, 1),
        (9, 14, 1, 16, 2.4, 0),
        (10, 16, 3, 21, 2.3, 0),
        (11, 17, 7, 23, 2.0, -1),
        # Right spray of pointed leaves underneath right blossom plate
        (22, 14, 30, 13, 2.2, 0),
        (22, 16, 30, 18, 2.4, 0),
        (21, 17, 28, 22, 2.3, -1),
        (20, 18, 23, 24, 2.0, -1),
    ]
    for bx, by, tx, ty, hw, bias in leaf_specs:
        draw_pointed_leaf(cv, bx, by, tx, ty, hw, fol, shade_bias=bias)

    # 4. Exposed brown Y of the trunk in front (base y=28, crotch y=20, left arm -> (9,12), right arm -> (22,14))
    trunk_mask = set()
    # Main vertical stem
    for step in range(20):
        t = step / 19.0
        tx = 15.3
        ty = 27.5 - t * 7.8
        rx = 2.1 if ty > 25.5 else 1.65
        trunk_mask |= cv.ellipse_mask(tx, ty, rx, 1.3)
    # Flaring surface roots at base
    trunk_mask |= {(12, 27), (13, 27), (12, 28), (18, 27), (19, 28)}
    # Left Y-branch arm: (14.8, 20.0) -> (9.0, 11.5)
    for step in range(24):
        t = step / 23.0
        lx = 14.8 - t * 5.8
        ly = 20.0 - t * 8.5
        r = 1.45 - t * 0.35
        trunk_mask |= cv.ellipse_mask(lx, ly, r, r)
    # Right Y-branch arm: (16.0, 20.0) -> (22.2, 13.5)
    for step in range(24):
        t = step / 23.0
        rx_p = 16.0 + t * 6.2
        ry_p = 20.0 - t * 6.5
        r = 1.45 - t * 0.35
        trunk_mask |= cv.ellipse_mask(rx_p, ry_p, r, r)
    # Small inner fork twigs supporting plate centers
    trunk_mask |= {(12, 13), (12, 14), (19, 14), (19, 15)}

    trunk_outline = cv.outer_outline(trunk_mask)
    for ox, oy in trunk_outline:
        cv.px(ox, oy, wood[0])

    for x, y in trunk_mask:
        if y >= 20:
            # Lower vertical trunk cylinder
            dx = x - 15.3
            if dx < -0.7:
                c = wood[5]
            elif dx < 0.4:
                c = wood[4] if (x + y) % 3 != 0 else wood[3]
            elif dx < 1.3:
                c = wood[2]
            else:
                c = wood[1]
        elif x <= 15:
            # Left diagonal arm of Y
            expected_x = 14.8 - ((20.0 - y) / 8.5) * 5.8
            dx = x - expected_x
            if dx < -0.35:
                c = wood[5]
            elif dx < 0.55:
                c = wood[4]
            else:
                c = wood[2]
        else:
            # Right diagonal arm of Y
            expected_x = 16.0 + ((20.0 - y) / 6.5) * 6.2
            dx = x - expected_x
            if dx < -0.35:
                c = wood[5]
            elif dx < 0.55:
                c = wood[3]
            else:
                c = wood[1]
        cv.px(x, y, c)

    # Elder bark lenticel highlights & crisp Y-crotch shadow accent
    cv.px(14, 23, wood[6])
    cv.px(14, 26, wood[6])
    cv.px(11, 16, wood[6])
    cv.px(18, 17, wood[5])
    cv.px(15, 18, wood[0])
    cv.px(16, 18, wood[0])

    # 5. Two broad flat plates of cream blossom resting above the leaves & Y-branches
    # Right plate drawn first, then left plate slightly higher on top-left so division is crisp
    draw_umbel_plate(cv, 22.8, 9.8, 6.4, 3.1, cream, yel, fol)
    draw_umbel_plate(cv, 9.2, 7.8, 6.6, 3.2, cream, yel, fol)

    return cv.img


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
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-fallen-sunflower-roots", (48, 32), build_fallen_sunflower_roots()),
        ("fa-wild-pear-halves", (32, 16), build_wild_pear_halves()),
        ("fa-elderflower-fork", (32, 32), build_elderflower_fork()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()