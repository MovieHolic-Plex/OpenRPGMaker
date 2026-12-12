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


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
VALID_RGBS = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


class SpriteCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def set_px(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get_px(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x1, x2, y, col):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set_px(x, y, col)

    def vline(self, x, y1, y2, col):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set_px(x, y, col)

    def rect(self, x1, y1, x2, y2, col):
        self.draw.rectangle([x1, y1, x2, y2], fill=col)

    def poly(self, pts, col):
        self.draw.polygon(pts, fill=col)


def clamp(v, lo, hi):
    return lo if v < lo else (hi if v > hi else v)


def sd_capsule_chain(px, py, nodes):
    best = 1e9
    for i in range(len(nodes) - 1):
        x0, y0, r0 = nodes[i]
        x1, y1, r1 = nodes[i + 1]
        dx = x1 - x0
        dy = y1 - y0
        denom = dx * dx + dy * dy
        if denom <= 1e-9:
            t = 0.0
        else:
            t = clamp(((px - x0) * dx + (py - y0) * dy) / denom, 0.0, 1.0)
        cx = x0 + t * dx
        cy = y0 + t * dy
        r = r0 + t * (r1 - r0)
        d = math.hypot(px - cx, py - cy) - r
        if d < best:
            best = d
    return best


def is_mask_outline(mask, x, y, w, h):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def validate_sprite(img, sprite_id):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def build_harbor_crab_claw_chair():
    c = SpriteCanvas(32, 32)
    wood = PAL["wood"]
    straw = PAL["straw"]
    red = PAL["red"]
    sh0, sh1 = PAL["asphalt"][0], PAL["asphalt"][1]

    # 1. Ground contact shadow (opaque dark ramp pixels)
    for y in range(25, 31):
        for x in range(4, 28):
            in_main = ((x - 15.5) / 9.5) ** 2 + ((y - 27.5) / 2.2) ** 2 <= 1.0
            in_lfoot = ((x - 8.5) / 3.0) ** 2 + ((y - 29.0) / 1.6) ** 2 <= 1.0
            in_rfoot = ((x - 22.5) / 3.0) ** 2 + ((y - 29.0) / 1.6) ** 2 <= 1.0
            if in_main or in_lfoot or in_rfoot:
                core = (
                    ((x - 15.5) / 7.5) ** 2 + ((y - 27.5) / 1.3) ** 2 <= 1.0
                    or ((x - 8.5) / 2.0) ** 2 + ((y - 29.0) / 1.0) ** 2 <= 1.0
                    or ((x - 22.5) / 2.0) ** 2 + ((y - 29.0) / 1.0) ** 2 <= 1.0
                )
                c.set_px(x, y, sh0 if core else sh1)

    # 2. Recessed rear teak legs & backrest posts (leaving central gap y=8..11 open)
    # Rear lower legs
    c.rect(10, 23, 12, 26, wood[0])
    c.vline(11, 23, 25, wood[2])
    c.rect(19, 23, 21, 26, wood[0])
    c.vline(20, 23, 25, wood[1])

    # Backrest side posts (x=8..10 and x=21..23, leaving x=11..20 transparent gap!)
    c.rect(8, 7, 10, 12, wood[0])
    c.vline(9, 7, 12, wood[4])
    c.rect(21, 7, 23, 12, wood[0])
    c.vline(22, 7, 12, wood[2])

    # 3. Low curved teak backrest (y=2..8, leaving clear transparent gap at y=8..11, x=11..20)
    for x in range(6, 26):
        dx = abs(x - 15.5)
        top_y = 2 if dx < 6.0 else (3 if dx < 8.5 else 4)
        bot_y = 7 if dx < 6.0 else 8
        for y in range(top_y, bot_y + 1):
            if x in (6, 25) or y == top_y or y == bot_y:
                col = wood[0]
            elif y == top_y + 1:
                col = wood[5] if x < 18 else wood[4]
            elif y == top_y + 2:
                col = wood[6] if x < 15 else (wood[5] if x < 21 else wood[4])
            else:
                if x < 13:
                    col = wood[4] if (x + y) % 4 != 0 else wood[5]
                elif x < 20:
                    col = wood[3] if (x + y) % 5 != 0 else wood[4]
                else:
                    col = wood[2]
            c.set_px(x, y, col)

    # 4. Square cane seat in 3/4 top-down view (x=7..24, y=12..23)
    # Rear and side teak frame
    c.rect(8, 12, 23, 23, wood[0])
    c.hline(9, 16, 13, wood[5])
    c.hline(17, 22, 13, wood[4])
    c.vline(9, 13, 19, wood[5])
    c.vline(22, 13, 19, wood[3])

    # Woven cane insert (x=10..21, y=14..19)
    for y in range(14, 20):
        for x in range(10, 22):
            if y == 14 or x == 10:
                col = straw[1] if (x + y) % 2 == 0 else straw[2]
            else:
                light_bias = (21 - x) + (19 - y)
                if (x + y) % 2 == 0:
                    if light_bias >= 11:
                        col = straw[5]
                    elif light_bias >= 5:
                        col = straw[4]
                    else:
                        col = straw[3]
                else:
                    if x % 2 == 1 and y % 2 == 1:
                        col = straw[1]
                    else:
                        col = straw[3] if light_bias >= 8 else straw[2]
            c.set_px(x, y, col)

    # Front teak seat rail top bevel (y=20) & front apron face (y=21..22)
    for x in range(9, 23):
        c.set_px(x, 20, wood[6] if x < 15 else (wood[5] if x < 20 else wood[4]))
        c.set_px(x, 21, wood[4] if x < 16 else wood[3])
        c.set_px(x, 22, wood[3] if x < 16 else wood[2])
    c.set_px(9, 21, wood[5])
    c.set_px(22, 21, wood[4])

    # Front teak legs (y=23..29)
    for y in range(23, 30):
        # Left front leg (x=7..10)
        c.set_px(7, y, wood[0])
        c.set_px(10, y, wood[0])
        if y == 29:
            c.set_px(8, y, wood[0])
            c.set_px(9, y, wood[0])
        else:
            c.set_px(8, y, wood[5] if y < 26 else wood[4])
            c.set_px(9, y, wood[3] if y < 27 else wood[2])

        # Right front leg (x=21..24)
        c.set_px(21, y, wood[0])
        c.set_px(24, y, wood[0])
        if y == 29:
            c.set_px(22, y, wood[0])
            c.set_px(23, y, wood[0])
        else:
            c.set_px(22, y, wood[3] if y < 26 else wood[2])
            c.set_px(23, y, wood[2] if y < 26 else wood[1])

    # 5. Two oversized red wooden pincers curving around the square cane seat
    outer_claw_l = [
        (6.8, 7.2, 2.2),
        (4.0, 10.5, 2.9),
        (3.4, 15.0, 3.1),
        (4.6, 19.2, 2.7),
        (8.0, 21.6, 2.1),
        (12.2, 21.0, 1.05),
    ]
    dactyl_l = [
        (5.6, 12.6, 2.0),
        (8.6, 15.0, 1.75),
        (11.6, 17.2, 1.0),
    ]

    for side in ("left", "right"):
        top_mask = [[False] * 32 for _ in range(32)]
        full_mask = [[False] * 32 for _ in range(32)]
        sd_top_grid = [[99.0] * 32 for _ in range(32)]

        for y in range(4, 27):
            for x in range(1, 31):
                lx = float(x if side == "left" else 31 - x)
                ly = float(y)
                d_top = min(sd_capsule_chain(lx, ly, outer_claw_l), sd_capsule_chain(lx, ly, dactyl_l))
                d_ext1 = min(
                    sd_capsule_chain(lx, ly - 1.0, outer_claw_l),
                    sd_capsule_chain(lx, ly - 1.0, dactyl_l),
                )
                d_ext2 = sd_capsule_chain(lx, ly - 2.0, outer_claw_l)
                sd_top_grid[y][x] = d_top
                if d_top <= 0.0:
                    top_mask[y][x] = True
                if min(d_top, d_ext1, d_ext2) <= 0.0:
                    full_mask[y][x] = True

        for y in range(4, 27):
            for x in range(1, 31):
                if not full_mask[y][x]:
                    continue
                lx = x if side == "left" else 31 - x
                if is_mask_outline(full_mask, x, y, 32, 32):
                    c.set_px(x, y, red[0])
                    continue

                # Carved wooden joint grooves (shoulder joint & movable dactyl hinge)
                if (y == 9 and 4 <= lx <= 7) or (lx == 6 and 12 <= y <= 14):
                    c.set_px(x, y, red[1] if side == "left" else red[0])
                    continue

                if top_mask[y][x]:
                    # 3/4 Top plane of sculpted red wooden pincer
                    depth_in = -sd_top_grid[y][x]
                    if side == "left":
                        lit = (8 - lx) * 0.35 + (18 - y) * 0.22 + depth_in * 0.7
                        if lit > 3.1 or (2 <= lx <= 4 and 10 <= y <= 16) or (7 <= lx <= 10 and y == 15):
                            col = red[5]
                        elif lit > 1.3:
                            col = red[4]
                        else:
                            col = red[3]
                        # Subtle wood-grain arc
                        if lx == 4 and y in (13, 17):
                            col = red[4]
                    else:
                        # Right claw lit from top-left (inner-left crest brightest, outer-right darker)
                        lit = (lx - 21) * (-0.32) + (18 - y) * 0.25 + depth_in * 0.6
                        if (24 <= x <= 26 and 9 <= y <= 12) or (21 <= x <= 23 and y == 15):
                            col = red[5]
                        elif lit > 0.3:
                            col = red[4]
                        elif x <= 28:
                            col = red[3]
                        else:
                            col = red[2]
                else:
                    # 3D Front / lower vertical wall of the pincer
                    if side == "left":
                        col = red[2] if x < 8 else red[1]
                    else:
                        col = red[1]
                c.set_px(x, y, col)

    # Little carved pincer jaw teeth inside the open claw notches
    c.set_px(8, 17, red[5])
    c.set_px(8, 18, red[0])
    c.set_px(9, 20, red[4])
    c.set_px(9, 19, red[0])

    c.set_px(23, 17, red[4])
    c.set_px(23, 18, red[0])
    c.set_px(22, 20, red[3])
    c.set_px(22, 19, red[0])

    return c.img


def oar_blade_point_info(px, py, bx, by, tx, ty, w_max):
    dx = tx - bx
    dy = ty - by
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    vx, vy = -uy, ux
    rx, ry = px - bx, py - by
    s = rx * ux + ry * uy
    d = rx * vx + ry * vy
    t = s / length

    if t < -0.05 or t > 1.04:
        return False, t, d, 0.0

    if t < 0.16:
        hw = 2.0
    elif t < 0.42:
        k = (t - 0.16) / 0.26
        k_smooth = k * k * (3.0 - 2.0 * k)
        hw = 2.0 + (w_max - 2.0) * k_smooth
    elif t < 0.78:
        k = (t - 0.42) / 0.36
        hw = w_max + 0.35 * math.sin(k * math.pi)
    else:
        # Broad rounded tip
        k = (t - 0.78) / 0.26
        if k >= 1.0:
            return False, t, d, 0.0
        hw = w_max * math.sqrt(max(0.0, 1.0 - k * k))

    return abs(d) <= hw, t, d, hw


def draw_single_oar_blade(c, bx, by, tx, ty, w_max, side_tag):
    blue = PAL["blue"]
    wood = PAL["wood"]
    w, h = c.w, c.h

    face_mask = [[False] * w for _ in range(h)]
    top_bevel_mask = [[False] * w for _ in range(h)]
    full_mask = [[False] * w for _ in range(h)]
    meta = {}

    for y in range(h):
        for x in range(w):
            in_main, t0, d0, hw0 = oar_blade_point_info(x, y + 1.5, bx, by, tx, ty, w_max)
            in_top1, t1, d1, hw1 = oar_blade_point_info(x, y + 0.5, bx, by, tx, ty, w_max)
            in_top2, t2, d2, hw2 = oar_blade_point_info(x, y - 0.5, bx, by, tx, ty, w_max)
            in_bot, tb, db, hwb = oar_blade_point_info(x, y + 2.5, bx, by, tx, ty, w_max)

            if in_main:
                face_mask[y][x] = True
                meta[(x, y)] = (t0, d0, hw0)
            if in_top2 or in_top1:
                top_bevel_mask[y][x] = True
                if (x, y) not in meta:
                    meta[(x, y)] = (t1 if in_top1 else t2, d1 if in_top1 else d2, hw1 if in_top1 else hw2)
            if in_main or in_top1 or in_top2 or in_bot:
                full_mask[y][x] = True
                if (x, y) not in meta:
                    meta[(x, y)] = (tb, db, hwb)

    for y in range(h):
        for x in range(w):
            if not full_mask[y][x]:
                continue
            t, d, hw = meta[(x, y)]
            is_neck_wood = t < 0.14

            if is_mask_outline(full_mask, x, y, w, h):
                c.set_px(x, y, wood[0] if is_neck_wood else blue[0])
                continue

            if is_neck_wood:
                c.set_px(x, y, wood[5] if d < 0 else wood[3])
                continue

            # Sky-facing 3/4 top bevel along rounded tip & upper angled rim
            if top_bevel_mask[y][x] and not face_mask[y][x]:
                if side_tag == "right" and d > 1.5:
                    col = blue[4]
                else:
                    col = blue[5] if d <= 1.5 else blue[4]
                c.set_px(x, y, col)
                continue

            # Lower/underside 3D thickness edge
            if not face_mask[y][x] and not top_bevel_mask[y][x]:
                c.set_px(x, y, blue[1])
                continue

            # Highlight crease separating 3/4 top rim from broad paddle front face
            if y > 0 and top_bevel_mask[y - 1][x] and not face_mask[y - 1][x]:
                c.set_px(x, y, blue[5] if d < 2.5 and side_tag != "right" else blue[4])
                continue

            # Central raised oar spine tapering from neck onto lower half of broad blade
            if t < 0.62 and abs(d) <= 1.25 * (1.0 - 0.55 * (t / 0.62)):
                if d < -0.15:
                    col = blue[5] if side_tag != "right" else blue[4]
                elif d <= 0.45:
                    col = blue[4] if side_tag != "right" else blue[3]
                else:
                    col = blue[1]
                c.set_px(x, y, col)
                continue

            # Broad blue paddle face shading (top-left lighting + subtle plank texture)
            light = -d * 0.28 + (t - 0.45) * 2.2
            if side_tag == "left":
                light += 0.45
            elif side_tag == "right":
                light -= 0.45

            # Decorative nautical double band near upper blade
            if 0.72 <= t <= 0.77 or 0.82 <= t <= 0.85:
                light += 0.85

            if light > 1.35:
                col = blue[5]
            elif light > 0.45:
                col = blue[4]
            elif light > -0.55:
                col = blue[3]
            elif light > -1.35:
                col = blue[2]
            else:
                col = blue[1]

            # Subtle woodgrain fleck
            if (x + y * 2) % 11 == 0 and col == blue[3]:
                col = blue[4] if d < 0 else blue[2]

            c.set_px(x, y, col)

    return full_mask


def build_oarblade_fire_screen():
    c = SpriteCanvas(48, 32)
    blue = PAL["blue"]
    wood = PAL["wood"]
    brass = PAL["yellow"]
    sh0, sh1 = PAL["asphalt"][0], PAL["asphalt"][1]

    # 1. Ground contact shadow under feet & central hinge base
    for y in range(26, 31):
        for x in range(8, 40):
            in_lf = ((x - 13.0) / 4.8) ** 2 + ((y - 28.5) / 2.0) ** 2 <= 1.0
            in_rf = ((x - 34.0) / 4.8) ** 2 + ((y - 28.5) / 2.0) ** 2 <= 1.0
            in_mid = ((x - 23.5) / 9.5) ** 2 + ((y - 27.8) / 1.7) ** 2 <= 1.0
            if in_lf or in_rf or in_mid:
                core = (
                    ((x - 13.0) / 3.2) ** 2 + ((y - 28.5) / 1.2) ** 2 <= 1.0
                    or ((x - 34.0) / 3.2) ** 2 + ((y - 28.5) / 1.2) ** 2 <= 1.0
                    or ((x - 23.5) / 7.0) ** 2 + ((y - 27.8) / 1.0) ** 2 <= 1.0
                )
                c.set_px(x, y, sh0 if core else sh1)

    # 2. Outer two broad blue oar blades (staggered rounded tips: left y=4, right y=6)
    mask_l = draw_single_oar_blade(c, 19.5, 21.0, 8.2, 5.2, 5.8, "left")
    mask_r = draw_single_oar_blade(c, 27.8, 21.0, 39.8, 7.4, 5.8, "right")

    # Cast overlap shadow from center blade onto left & right blades before drawing center blade
    temp_center = SpriteCanvas(48, 32)
    mask_c = draw_single_oar_blade(temp_center, 23.5, 20.5, 23.5, 2.3, 6.4, "center")
    for y in range(4, 23):
        for x in range(13, 35):
            if not mask_c[y][x]:
                near_c = (
                    (x + 1 < 48 and mask_c[y][x + 1])
                    or (x - 1 >= 0 and mask_c[y][x - 1])
                    or (x - 2 >= 0 and mask_c[y][x - 2])
                )
                if near_c and (mask_l[y][x] or mask_r[y][x]):
                    if c.get_px(x, y) != blue[0]:
                        c.set_px(x, y, blue[1])

    # Composite tallest center oar blade (tip staggered highest at y=1)
    for y in range(32):
        for x in range(48):
            col = temp_center.get_px(x, y)
            if col[3] == 255:
                c.set_px(x, y, col)

    # 3. Low wooden connecting base bar & two short 3/4 wooden feet
    # Connecting trestle bar (x=15..32, y=23..27)
    c.rect(15, 23, 32, 27, wood[0])
    c.hline(16, 24, 24, wood[5])
    c.hline(25, 31, 24, wood[4])
    c.hline(16, 24, 25, wood[3])
    c.hline(25, 31, 25, wood[2])
    c.hline(16, 31, 26, wood[2])

    # Two short wooden feet projecting forward/back in 3/4 perspective
    for fx1, fx2, is_left in ((10, 16, True), (31, 37, False)):
        for y in range(22, 30):
            for x in range(fx1, fx2 + 1):
                if (x in (fx1, fx2) and y in (22, 29)):
                    continue
                is_edge = (
                    y in (22, 29)
                    or x in (fx1, fx2)
                    or (y == 23 and x in (fx1, fx2))
                    or (y == 28 and x in (fx1, fx2))
                )
                if is_edge:
                    c.set_px(x, y, wood[0])
                elif y <= 25:
                    # 3/4 horizontal top plane of foot
                    if is_left:
                        col = wood[6] if (x <= fx1 + 3 and y == 24) else wood[5]
                    else:
                        col = wood[5] if x <= fx1 + 3 else wood[4]
                    c.set_px(x, y, col)
                elif y == 26:
                    # Front-top bevel ridge
                    c.set_px(x, y, wood[6] if (is_left and x <= fx1 + 3) else wood[5])
                else:
                    # 3D front end-grain face (y=27..28)
                    c.set_px(x, y, wood[3] if x <= fx1 + 3 else wood[2])

    # 4. 3D Brass Hinge clamping the three fanning oar blades (x=16..31, y=17..27)
    # Angled brass socket straps gripping each oar neck
    straps = [
        [(16, 19), (19, 17), (21, 20), (18, 22)],
        [(21, 17), (26, 17), (26, 21), (21, 21)],
        [(28, 17), (31, 19), (29, 22), (26, 20)],
    ]
    hinge_mask = [[False] * 48 for _ in range(32)]
    strap_canvas = SpriteCanvas(48, 32)
    for poly in straps:
        strap_canvas.poly(poly, brass[3])
    # Main 3/4 semicircular brass hinge hub
    for y in range(19, 28):
        for x in range(18, 30):
            dx = (x - 23.5) / 5.8
            dy = (y - 23.2) / 4.3
            if (y <= 23 and dx * dx + ((y - 23.0) / 4.2) ** 2 <= 1.0) or (23 < y <= 27 and abs(x - 23.5) <= 5.5):
                if not (y == 27 and abs(x - 23.5) > 4.6):
                    hinge_mask[y][x] = True
            if strap_canvas.get_px(x, y)[3] == 255:
                hinge_mask[y][x] = True
    for y in range(16, 24):
        for x in range(15, 33):
            if strap_canvas.get_px(x, y)[3] == 255:
                hinge_mask[y][x] = True

    for y in range(16, 28):
        for x in range(15, 33):
            if not hinge_mask[y][x]:
                continue
            if is_mask_outline(hinge_mask, x, y, 48, 32):
                c.set_px(x, y, brass[0])
            elif y <= 21:
                # 3/4 Top plane of brass hinge & angled clamp collars
                if x <= 23 and y in (18, 19, 20):
                    col = brass[5] if (x + y) % 3 != 0 else brass[4]
                elif x <= 26:
                    col = brass[4]
                else:
                    col = brass[3]
                c.set_px(x, y, col)
            elif y == 22:
                # Front-top brass bevel
                c.set_px(x, y, brass[5] if x <= 24 else brass[4])
            else:
                # Vertical front brass plate
                c.set_px(x, y, brass[3] if x <= 22 else (brass[2] if x <= 26 else brass[1]))

    # Central raised brass hinge pivot pin & rivets
    c.rect(22, 22, 25, 25, brass[1])
    c.rect(22, 22, 24, 24, brass[4])
    c.set_px(22, 22, brass[5])
    c.set_px(23, 22, brass[5])
    c.set_px(22, 23, brass[5])
    c.set_px(24, 24, brass[2])
    # Side brass rivets on straps & plate
    c.set_px(18, 19, brass[5])
    c.set_px(23, 18, brass[5])
    c.set_px(29, 19, brass[4])
    c.set_px(19, 24, brass[4])
    c.set_px(28, 24, brass[3])

    return c.img


def build_turtle_statue():
    c = SpriteCanvas(32, 32)
    stone = PAL["concrete"]
    bronze = PAL["cha"]
    sh0, sh1 = PAL["asphalt"][0], PAL["asphalt"][1]

    # 1. Ground contact shadow under stepped square limestone plinth
    for y in range(28, 31):
        for x in range(3, 29):
            if (y == 30 and 5 <= x <= 26) or (y == 29 and 3 <= x <= 28):
                core = 6 <= x <= 25 and y == 30
                c.set_px(x, y, sh0 if core else sh1)

    # 2. Square limestone plinth in 3/4 top-down view (x=4..27, y=13..29)
    # Stepped base foot (y=27..29, x=4..27)
    c.rect(4, 27, 27, 29, stone[0])
    for x in range(5, 27):
        c.set_px(x, 27, stone[6] if x < 14 else (stone[5] if x < 21 else stone[4]))
        c.set_px(x, 28, stone[3] if x < 16 else stone[2])
    c.set_px(12, 28, stone[2])
    c.set_px(21, 28, stone[1])

    # Main plinth shaft front face (y=21..26, x=5..26)
    c.rect(5, 21, 26, 26, stone[0])
    for y in range(21, 27):
        for x in range(6, 26):
            if y == 21:
                col = stone[1]
            elif x <= 7:
                col = stone[4]
            elif x >= 24:
                col = stone[2]
            else:
                col = stone[3]
            c.set_px(x, y, col)

    # Carved recessed architectural panel on front face (x=8..23, y=22..25)
    c.hline(8, 23, 22, stone[1])
    c.vline(8, 22, 25, stone[1])
    c.hline(9, 23, 25, stone[4])
    c.vline(23, 23, 25, stone[4])
    for y in (23, 24):
        for x in range(9, 23):
            c.set_px(x, y, stone[3] if (x + y) % 5 != 0 else stone[2])

    # Foreshortened square top plane of plinth (y=13..20, x=5..26, cornice lip x=4..27 at y=19..20)
    c.rect(5, 13, 26, 18, stone[0])
    for y in range(14, 19):
        for x in range(6, 26):
            if x + y < 25:
                col = stone[6]
            elif x < 20:
                col = stone[5]
            else:
                col = stone[4]
            c.set_px(x, y, col)

    # Overhanging top cornice lip (y=19..20, x=4..27)
    c.rect(4, 19, 27, 20, stone[0])
    for x in range(5, 27):
        c.set_px(x, 19, stone[6] if x < 16 else (stone[5] if x < 23 else stone[4]))
        c.set_px(x, 20, stone[4] if x < 16 else (stone[3] if x < 23 else stone[2]))

    # 3. Jagged eggshell carved into the top of the square limestone plinth
    # Chiseled circular recess & dark broken shell hollow
    for y in range(11, 19):
        for x in range(7, 25):
            dx = (x - 15.5) / 8.5
            dy = (y - 15.0) / 3.8
            if dx * dx + dy * dy <= 1.0:
                if y >= 17:
                    c.set_px(x, y, stone[1] if x >= 16 else stone[2])
                else:
                    c.set_px(x, y, stone[0] if y <= 14 else stone[1])

    # Rear/side jagged carved limestone eggshell shards peeking behind flippers
    rear_shards = [
        [(6, 14), (7, 10), (10, 13)],
        [(21, 13), (24, 10), (25, 14)],
    ]
    for idx, tri in enumerate(rear_shards):
        c.poly(tri, stone[5] if idx == 0 else stone[4])
    c.set_px(7, 10, stone[0])
    c.set_px(6, 11, stone[0])
    c.set_px(6, 12, stone[0])
    c.set_px(7, 11, stone[6])
    c.set_px(7, 12, stone[6])
    c.set_px(8, 12, stone[5])

    c.set_px(24, 10, stone[0])
    c.set_px(25, 11, stone[0])
    c.set_px(25, 12, stone[0])
    c.set_px(24, 11, stone[5])
    c.set_px(24, 12, stone[4])
    c.set_px(23, 12, stone[4])

    # Cast shadows from overhanging bronze flippers onto plinth top corners
    for x in range(6, 11):
        c.set_px(x, 16, stone[3])
        c.set_px(x, 17, stone[3])
    for x in range(21, 26):
        c.set_px(x, 16, stone[2])
        c.set_px(x, 17, stone[2])

    # 4. Bronze turtle hatchling (domed carapace, two broad spread flippers, forward head)
    # 4a. Domed 3/4 carapace rising out of the eggshell (x=9..22, y=2..13)
    shell_mask = [[False] * 32 for _ in range(32)]
    for y in range(2, 14):
        for x in range(9, 23):
            dx = (x - 15.5) / 6.6
            dy = (y - 7.6) / 5.4
            if dx * dx + dy * dy <= 1.0:
                shell_mask[y][x] = True

    for y in range(2, 14):
        for x in range(9, 23):
            if not shell_mask[y][x]:
                continue
            if is_mask_outline(shell_mask, x, y, 32, 32):
                c.set_px(x, y, bronze[0])
                continue

            # Hexagonal carapace scute grooves
            is_groove = (
                (x in (13, 18) and 4 <= y <= 10)
                or (y in (6, 9) and 13 <= x <= 18)
                or (y == 5 and x in (11, 12, 19, 20))
                or (y == 8 and x in (10, 11, 12, 19, 20, 21))
            )
            if is_groove:
                c.set_px(x, y, bronze[2] if x < 16 else bronze[1])
                continue

            # Metallic bronze dome shading (light from top-left)
            nx = (x - 15.5) / 6.5
            ny = (y - 7.6) / 5.4
            lit = -nx * 0.75 - ny * 0.75
            if lit > 0.58:
                col = bronze[7]
            elif lit > 0.28:
                col = bronze[6]
            elif lit > -0.05:
                col = bronze[5]
            elif lit > -0.35:
                col = bronze[4]
            elif lit > -0.65:
                col = bronze[3]
            else:
                col = bronze[2]
            c.set_px(x, y, col)

    # 4b. Two broad bronze flippers spreading wide over the jagged eggshell (x=1..30)
    flipper_l = [
        (10.5, 10.2, 2.2),
        (6.8, 10.6, 2.5),
        (3.6, 12.0, 2.2),
        (1.8, 13.5, 1.3),
    ]
    for side in ("left", "right"):
        f_top = [[False] * 32 for _ in range(32)]
        f_full = [[False] * 32 for _ in range(32)]
        for y in range(7, 18):
            for x in range(1, 31):
                lx = float(x if side == "left" else 31 - x)
                d0 = sd_capsule_chain(lx, float(y), flipper_l)
                d1 = sd_capsule_chain(lx, float(y) - 1.2, flipper_l)
                if d0 <= 0.0:
                    f_top[y][x] = True
                if min(d0, d1) <= 0.0:
                    f_full[y][x] = True

        for y in range(7, 18):
            for x in range(1, 31):
                if not f_full[y][x]:
                    continue
                lx = x if side == "left" else 31 - x
                if is_mask_outline(f_full, x, y, 32, 32):
                    c.set_px(x, y, bronze[0])
                elif f_top[y][x]:
                    # Leading edge & broad paddle upper plane
                    is_leading = not f_top[y - 1][x] or is_mask_outline(f_full, x, y - 1, 32, 32)
                    if side == "left":
                        if is_leading and lx >= 3:
                            col = bronze[7] if lx >= 5 else bronze[6]
                        elif (lx + y) % 4 == 0 and lx <= 7:
                            col = bronze[4]
                        else:
                            col = bronze[6] if y <= 11 else bronze[5]
                    else:
                        if is_leading and lx >= 4:
                            col = bronze[6] if lx >= 6 else bronze[5]
                        elif (x + y) % 4 == 0:
                            col = bronze[2]
                        else:
                            col = bronze[4] if lx >= 6 else bronze[3]
                    c.set_px(x, y, col)
                else:
                    # Thick 3D trailing bronze flipper edge
                    c.set_px(x, y, bronze[2] if side == "left" else bronze[1])

    # 5. Front jagged limestone eggshell rim (sawtooth spikes beneath flippers & around emerging hatchling)
    # Peaks at x=8 (y=14), x=11 (y=13), x=15 (y=15), x=20 (y=13), x=23 (y=14)
    rim_top_y = {
        7: 15,
        8: 14,
        9: 16,
        10: 15,
        11: 13,
        12: 15,
        13: 16,
        14: 16,
        15: 15,
        16: 15,
        17: 16,
        18: 16,
        19: 15,
        20: 13,
        21: 15,
        22: 16,
        23: 14,
        24: 15,
    }
    rim_bot_y = {
        7: 17,
        8: 18,
        9: 18,
        10: 18,
        11: 18,
        12: 19,
        13: 19,
        14: 19,
        15: 19,
        16: 19,
        17: 19,
        18: 19,
        19: 19,
        20: 18,
        21: 18,
        22: 18,
        23: 18,
        24: 17,
    }
    for x in range(7, 25):
        ty = rim_top_y[x]
        by = rim_bot_y[x]
        for y in range(ty, by + 1):
            if y == ty:
                # Sharp chiseled upper tooth edge
                c.set_px(x, y, stone[0])
            elif y == by:
                # Carved groove where eggshell meets flat limestone plinth top
                c.set_px(x, y, stone[1] if x >= 15 else stone[2])
            else:
                if x <= 12:
                    col = stone[6] if y == ty + 1 else stone[5]
                elif x <= 18:
                    col = stone[5] if y == ty + 1 else stone[4]
                else:
                    col = stone[4] if y == ty + 1 else stone[3]
                c.set_px(x, y, col)

    # 6. Hatchling bronze head & neck reaching forward over central eggshell notch (x=12..19, y=8..15)
    head_mask = [[False] * 32 for _ in range(32)]
    for y in range(8, 16):
        for x in range(12, 20):
            dx = (x - 15.5) / 3.8
            dy = (y - 11.6) / 3.5
            if dx * dx + dy * dy <= 1.0:
                head_mask[y][x] = True

    for y in range(8, 16):
        for x in range(12, 20):
            if not head_mask[y][x]:
                continue
            if is_mask_outline(head_mask, x, y, 32, 32):
                c.set_px(x, y, bronze[0])
            else:
                lit = (16.0 - x) * 0.4 + (12.2 - y) * 0.55
                if lit > 1.2:
                    col = bronze[7]
                elif lit > 0.45:
                    col = bronze[6]
                elif lit > -0.25:
                    col = bronze[5]
                elif lit > -0.9:
                    col = bronze[4]
                else:
                    col = bronze[3]
                c.set_px(x, y, col)

    # Expressive sculpted bronze eyes, brow ridges & turtle beak detail
    c.set_px(13, 11, bronze[6])
    c.set_px(13, 12, bronze[0])
    c.set_px(18, 11, bronze[5])
    c.set_px(18, 12, bronze[0])
    c.set_px(14, 10, bronze[7])
    c.set_px(15, 10, bronze[7])
    c.set_px(15, 13, bronze[6])
    c.set_px(16, 13, bronze[4])
    c.set_px(15, 14, bronze[2])
    c.set_px(16, 14, bronze[2])

    return c.img


def main():
    random.seed(16034)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-crab-claw-chair", (32, 32), build_harbor_crab_claw_chair()),
        ("fa-oarblade-fire-screen", (48, 32), build_oarblade_fire_screen()),
        ("fa-turtle-statue", (32, 32), build_turtle_statue()),
    ]

    for sprite_id, expected_size, img in sprites:
        if img.mode != "RGBA" or img.size != expected_size:
            raise ValueError(f"{sprite_id}: unexpected mode/size {img.mode} {img.size}")
        validate_sprite(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()