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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE.items()}
ALLOWED_RGB = {hex_to_rgba(c)[:3] for v in PALETTE.values() for c in v}


class SpriteCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0, x1, y, color):
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, color)

    def vline(self, x, y0, y1, color):
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, color)

    def rect(self, x0, y0, x1, y1, color):
        self.draw.rectangle([x0, y0, x1, y1], fill=color)

    def stamp_layer(self, interior_map, outline_color, outline_over_opaque=True):
        for (x, y) in interior_map:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if (nx, ny) not in interior_map and 0 <= nx < self.w and 0 <= ny < self.h:
                    if outline_over_opaque or self.px[nx, ny][3] == 0:
                        self.px[nx, ny] = outline_color
        for (x, y), col in interior_map.items():
            self.set(x, y, col)


def quad_bezier(p0, p1, p2, t):
    u = 1.0 - t
    return (
        u * u * p0[0] + 2.0 * u * t * p1[0] + t * t * p2[0],
        u * u * p0[1] + 2.0 * u * t * p1[1] + t * t * p2[1],
    )


def draw_pepper_pinwheel():
    c = SpriteCanvas(32, 32)
    wood = RAMP["wood"]
    cedar = RAMP["cedar"]
    straw = RAMP["straw"]
    red = RAMP["red"]
    foliage = RAMP["foliage"]
    pave = RAMP["pavement"]

    # 1. Ground contact shadow beneath feet and tray gap
    c.hline(6, 25, 29, pave[1])
    c.hline(5, 10, 28, pave[1])
    c.hline(21, 26, 28, pave[1])
    c.rect(7, 26, 24, 28, pave[0])
    c.hline(10, 21, 29, pave[1])
    c.set(4, 28, pave[1])
    c.set(27, 28, pave[1])

    # 2. Stubby wooden feet (front-left x=5..9, front-right x=22..26, y=24..28)
    for fx0, is_right in ((5, False), (22, True)):
        c.vline(fx0, 24, 27, wood[0])
        c.vline(fx0 + 4, 24, 27, wood[0])
        c.hline(fx0 + 1, fx0 + 3, 28, wood[0])
        c.hline(fx0 + 1, fx0 + 3, 24, wood[1])
        cols = (wood[3], wood[2], wood[1]) if is_right else (wood[4], wood[3], wood[2])
        for i in range(3):
            c.vline(fx0 + 1 + i, 25, 27, cols[i])

    # 3. Tray front face (y=16..23, x=5..26) - depth and woven material detail
    c.vline(5, 7, 23, wood[0])
    c.vline(26, 7, 23, wood[0])
    c.hline(6, 25, 23, wood[0])

    # Wooden corner posts and lower rail
    c.vline(6, 16, 22, wood[4])
    c.vline(7, 16, 22, wood[3])
    c.vline(24, 16, 22, wood[3])
    c.vline(25, 16, 22, wood[1])
    c.hline(6, 15, 22, wood[2])
    c.hline(16, 25, 22, wood[1])

    # Recessed front wicker weave panel (x=8..23, y=17..21)
    c.hline(8, 23, 17, straw[0])
    for y in range(18, 22):
        for x in range(8, 24):
            weave_up = ((x // 2) + y) % 2 == 0
            if x < 16:
                col = straw[3] if weave_up else straw[1]
            else:
                col = straw[2] if weave_up else straw[0]
            c.set(x, y, col)

    # 4. Tray top plane (y=6..16, ~43% of tray height y=6..28)
    c.hline(6, 25, 6, cedar[0])
    # Top outer wooden/wicker rim
    c.hline(6, 16, 7, cedar[5])
    c.hline(17, 25, 7, cedar[4])
    c.vline(6, 7, 15, cedar[5])
    c.vline(25, 8, 15, cedar[2])
    c.set(6, 7, cedar[6])

    # Recessed woven wicker drying mesh (x=7..24, y=8..14)
    for y in range(8, 15):
        for x in range(7, 25):
            in_shadow = (y == 8) or (x == 7)
            alt = (x + y) % 2 == 0
            diag_bias = (x - 7) + (y - 8)
            if in_shadow:
                col = straw[2] if alt else straw[1]
            elif diag_bias < 9:
                col = straw[5] if alt else straw[3]
            elif diag_bias < 16:
                col = straw[4] if alt else straw[2]
            else:
                col = straw[3] if alt else straw[1]
            c.set(x, y, col)

    # Front rim of top plane (y=15..16)
    c.hline(6, 15, 15, cedar[5])
    c.hline(16, 24, 15, cedar[4])
    c.hline(6, 15, 16, cedar[2])
    c.hline(16, 25, 16, cedar[1])

    # 5. Four long red peppers radiating in a clockwise pinwheel past all 4 corners
    # Tray top corners are (5,6), (26,6), (26,15), (5,15)
    peppers = [
        # (p0_base, p1_ctrl, p2_near_tip, exact_tip, inner_tip, stem_pts)
        ((13.2, 9.6), (8.2, 8.6), (2.2, 3.0), (1, 2), (2, 3), [(14, 10)]),
        ((17.6, 9.2), (20.4, 5.6), (28.6, 2.8), (30, 2), (29, 3), [(16, 10)]),
        ((18.2, 11.8), (23.0, 12.8), (28.8, 17.8), (30, 19), (29, 18), [(17, 11)]),
        ((13.6, 12.2), (10.8, 15.6), (2.4, 17.8), (1, 18), (2, 18), [(14, 11)]),
    ]

    pepper_layers = []
    for p0, p1, p2, tip_px, inner_px, stem_pts in peppers:
        best = {}
        steps = 140
        for i in range(steps + 1):
            t = i / steps
            bx, by = quad_bezier(p0, p1, p2, t)
            if t < 0.14:
                r = 1.15 + (t / 0.14) * 0.50
            elif t < 0.65:
                r = 1.65 - ((t - 0.14) / 0.51) * 0.50
            else:
                r = 1.15 * (1.0 - ((t - 0.65) / 0.35) * 0.65)

            ix0 = int(math.floor(bx - r - 1))
            ix1 = int(math.ceil(bx + r + 1))
            iy0 = int(math.floor(by - r - 1))
            iy1 = int(math.ceil(by + r + 1))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    dx = px - bx
                    dy = py - by
                    dist = math.hypot(dx, dy)
                    if dist <= r:
                        norm_r = max(r, 0.55)
                        light = (-0.72 * dx - 0.69 * dy) / norm_r
                        prev = best.get((px, py))
                        if prev is None or dist < prev[0]:
                            best[(px, py)] = (dist, light, t)

        body_map = {}
        for (px, py), (_, light, t) in best.items():
            if light > 0.56 and 0.16 <= t <= 0.52:
                col = red[5]
            elif light > 0.20:
                col = red[4]
            elif light > -0.20:
                col = red[3]
            elif light > -0.54:
                col = red[2]
            else:
                col = red[1]
            body_map[(px, py)] = col

        body_map[inner_px] = red[3]

        # Calyx cap and curved green stem near center hub
        cx0, cy0 = int(round(p0[0])), int(round(p0[1]))
        calyx_map = {
            (cx0, cy0): foliage[4],
            (cx0 - 1, cy0): foliage[5],
            (cx0, cy0 - 1): foliage[5],
            (cx0, cy0 + 1): foliage[2],
        }
        for sx, sy in stem_pts:
            calyx_map[(sx, sy)] = foliage[3]

        pepper_layers.append((body_map, tip_px, calyx_map))

    # Cast 1px contact shadow from peppers onto the tray top plane only
    all_pepper_pts = set()
    for body_map, tip_px, calyx_map in pepper_layers:
        all_pepper_pts.update(body_map.keys())
        all_pepper_pts.update(calyx_map.keys())
        all_pepper_pts.add(tip_px)

    for px, py in all_pepper_pts:
        sx, sy = px + 1, py + 1
        if 6 <= sx <= 25 and 7 <= sy <= 16:
            cur = c.get(sx, sy)
            if cur in straw:
                c.set(sx, sy, straw[0])
            elif cur in cedar:
                c.set(sx, sy, cedar[1])

    # Stamp peppers and green calyxes with their material-darkest outlines
    for body_map, tip_px, calyx_map in pepper_layers:
        c.stamp_layer(body_map, red[0], outline_over_opaque=True)
        c.set(tip_px[0], tip_px[1], red[0])
        c.stamp_layer(calyx_map, foliage[0], outline_over_opaque=True)

    return c.img


def draw_fig_leaf_trug():
    c = SpriteCanvas(32, 16)
    cedar = RAMP["cedar"]
    wood = RAMP["wood"]
    fwood = RAMP["floorwood"]
    foliage = RAMP["foliage"]
    steel = RAMP["steel"]
    pave = RAMP["pavement"]

    # 1. Ground contact shadow (y=14..15)
    c.hline(7, 24, 15, pave[1])
    c.hline(9, 22, 15, pave[0])
    c.set(6, 14, pave[1])
    c.set(25, 14, pave[1])

    # 2. Shallow boat-shaped wooden trug back rim & deep interior (y=5..8)
    c.hline(6, 25, 5, cedar[0])
    c.set(5, 6, cedar[0])
    c.set(26, 6, cedar[0])
    c.set(4, 7, cedar[0])
    c.set(27, 7, cedar[0])
    c.hline(6, 16, 6, cedar[3])
    c.hline(17, 25, 6, cedar[2])
    c.rect(5, 7, 26, 8, wood[1])

    # 3. Shallow trug front curved clinker-slat hull & rim (y=8..14)
    c.set(3, 8, cedar[0])
    c.set(4, 8, cedar[5])
    c.set(27, 8, cedar[3])
    c.set(28, 8, cedar[0])

    # Prominent curved front wooden rim (y=9)
    c.set(3, 9, cedar[0])
    c.hline(4, 7, 9, cedar[5])
    c.hline(8, 12, 9, cedar[6])
    c.hline(13, 18, 9, cedar[5])
    c.hline(19, 24, 9, cedar[4])
    c.hline(25, 27, 9, cedar[3])
    c.set(28, 9, cedar[0])

    # Under-rim shadow & curved wooden slats (y=10..14)
    c.set(4, 10, cedar[0])
    c.hline(5, 15, 10, cedar[2])
    c.hline(16, 26, 10, cedar[1])
    c.set(27, 10, cedar[0])

    c.set(4, 11, cedar[0])
    c.hline(5, 11, 11, cedar[4])
    c.hline(12, 19, 11, cedar[3])
    c.hline(20, 26, 11, cedar[2])
    c.set(27, 11, cedar[0])

    c.set(5, 12, cedar[0])
    c.hline(6, 12, 12, cedar[3])
    c.hline(13, 19, 12, cedar[2])
    c.hline(20, 25, 12, cedar[1])
    c.set(26, 12, cedar[0])

    c.set(6, 13, cedar[0])
    c.hline(7, 13, 13, cedar[2])
    c.hline(14, 24, 13, cedar[1])
    c.set(25, 13, cedar[0])

    c.hline(7, 24, 14, cedar[0])

    # 4. Back post of the curved chestnut handle (attaching to back rim at x=11)
    c.set(10, 4, wood[0])
    c.set(10, 5, wood[0])
    c.set(11, 4, fwood[3])
    c.set(11, 5, fwood[2])
    c.set(12, 4, wood[0])

    # 5. Fan of 5 broad deeply-lobed fig leaves projecting past rims beneath handle
    def shade_leaf(coords, veins, under_handle=False):
        m = {}
        xs = [p[0] for p in coords]
        ys = [p[1] for p in coords]
        cx = sum(xs) / len(xs)
        cy = sum(ys) / len(ys)
        for (x, y) in coords:
            score = -(x - cx) * 0.45 - (y - cy) * 0.75
            if under_handle and y <= 5:
                col = foliage[2] if score > 0 else foliage[1]
            elif score > 1.3:
                col = foliage[5]
            elif score > -0.2:
                col = foliage[4]
            elif score > -1.5:
                col = foliage[3]
            else:
                col = foliage[2]
            m[(x, y)] = col
        for vx, vy, vcol in veins:
            if (vx, vy) in m:
                m[(vx, vy)] = vcol
        return m

    # Back-left lobed fig leaf (projecting past back-left rim)
    leaf_bl_pts = {
        (6, 3), (7, 2), (7, 3), (7, 4), (8, 3), (8, 4), (8, 5),
        (9, 5), (9, 6), (10, 2), (10, 3), (10, 4), (10, 5), (10, 6),
        (11, 6),
    }
    c.stamp_layer(
        shade_leaf(leaf_bl_pts, [(9, 6, foliage[5]), (8, 4, foliage[5]), (7, 3, foliage[6]), (10, 4, foliage[5])]),
        foliage[0],
    )

    # Back-right lobed fig leaf (projecting past back-right rim)
    leaf_br_pts = {
        (21, 4), (21, 5), (21, 6), (22, 3), (22, 4), (22, 5), (22, 6),
        (23, 5), (23, 6), (24, 3), (24, 4), (24, 5), (25, 2), (25, 3), (25, 4), (26, 3),
    }
    c.stamp_layer(
        shade_leaf(leaf_br_pts, [(22, 6, foliage[5]), (22, 4, foliage[5]), (24, 4, foliage[5]), (25, 3, foliage[5])]),
        foliage[0],
    )

    # Center lobed fig leaf sitting directly beneath the curved handle arch
    leaf_mid_pts = {
        (12, 5), (12, 6), (13, 5), (13, 6), (13, 7), (13, 8),
        (14, 6), (14, 7), (14, 8), (14, 9), (14, 10),
        (15, 5), (15, 6), (15, 7), (15, 8), (15, 9), (15, 10),
        (16, 6), (16, 7), (16, 8), (16, 9),
        (17, 5), (17, 6), (17, 7), (17, 8),
        (18, 5), (18, 6), (18, 7),
    }
    c.stamp_layer(
        shade_leaf(
            leaf_mid_pts,
            [(15, 6, foliage[4]), (15, 7, foliage[5]), (15, 8, foliage[5]), (14, 9, foliage[5])],
            under_handle=True,
        ),
        foliage[0],
    )
    # Shadow cast by center leaf lobe onto front wooden slat
    c.hline(14, 16, 12, cedar[1])

    # Far-left broad 3-lobed fig leaf (deep lobes projecting past left & front-left rims)
    leaf_l_pts = {
        (4, 4), (5, 4), (5, 5), (6, 5), (7, 5),
        (2, 7), (3, 7), (4, 7), (5, 6), (5, 7), (6, 6), (6, 7), (7, 6), (7, 7), (8, 7), (9, 7),
        (2, 8), (3, 8), (4, 8), (5, 8), (6, 8), (7, 8), (8, 8),
        (6, 9), (7, 9), (8, 9), (6, 10), (7, 10),
    }
    c.stamp_layer(
        shade_leaf(
            leaf_l_pts,
            [
                (8, 7, foliage[6]), (6, 7, foliage[6]), (4, 7, foliage[6]), (3, 7, foliage[5]),
                (6, 5, foliage[5]), (5, 4, foliage[6]), (7, 8, foliage[5]), (7, 9, foliage[5]),
            ],
        ),
        foliage[0],
    )
    c.hline(6, 8, 12, cedar[1])

    # Far-right broad 3-lobed fig leaf (deep lobes projecting past right & front-right rims)
    leaf_r_pts = {
        (26, 4), (27, 4), (25, 5), (26, 5),
        (22, 7), (23, 7), (24, 6), (24, 7), (25, 6), (25, 7), (26, 6), (26, 7), (27, 7), (28, 7), (29, 7),
        (23, 8), (24, 8), (25, 8), (26, 8), (27, 8), (28, 8), (29, 8),
        (23, 9), (24, 9), (25, 9), (24, 10), (25, 10),
    }
    c.stamp_layer(
        shade_leaf(
            leaf_r_pts,
            [
                (23, 7, foliage[5]), (25, 7, foliage[5]), (27, 7, foliage[5]), (28, 7, foliage[5]),
                (26, 5, foliage[5]), (24, 8, foliage[5]), (24, 9, foliage[4]),
            ],
        ),
        foliage[0],
    )
    c.hline(24, 25, 12, cedar[0])

    # 6. Single curved chestnut handle arching overhead from back rim (11,4) to front rim (20,10)
    handle_map = {
        (11, 3): fwood[3],
        (12, 2): fwood[4], (12, 3): fwood[3],
        (13, 1): fwood[4], (14, 1): fwood[4], (15, 1): fwood[4],
        (16, 1): fwood[3], (17, 1): fwood[3], (18, 1): fwood[2],
        (18, 2): fwood[3], (19, 2): fwood[2],
        (19, 3): fwood[3], (19, 4): fwood[3], (20, 4): fwood[2],
        (20, 5): fwood[3], (20, 6): fwood[2], (20, 7): fwood[2],
        (20, 8): fwood[3], (20, 9): fwood[2], (20, 10): steel[5],
    }
    c.stamp_layer(handle_map, wood[0], outline_over_opaque=True)

    return c.img


def draw_twin_sunflower_buds():
    c = SpriteCanvas(32, 32)
    foliage = RAMP["foliage"]
    moss = RAMP["moss"]
    yellow = RAMP["yellow"]
    orange = RAMP["orange"]
    soil = RAMP["soil"]
    pave = RAMP["pavement"]

    # 1. Ground 3/4 contact shadow (y=27..30, x=8..23)
    for y in range(27, 31):
        for x in range(7, 25):
            nx = (x - 15.5) / 8.5
            ny = (y - 28.5) / 2.1
            d = nx * nx + ny * ny
            if d <= 0.55:
                c.set(x, y, pave[0])
            elif d <= 1.0:
                c.set(x, y, pave[1])

    # 2. Shared 3/4 root crown & soil clump (one root splitting into twin stems)
    root_map = {}
    for y in range(23, 29):
        for x in range(10, 22):
            nx = (x - 15.5) / 5.5
            ny = (y - 25.8) / 2.6
            if nx * nx + ny * ny <= 1.0:
                light = -(x - 15.5) * 0.35 - (y - 25.8) * 0.85
                if light > 0.9:
                    col = soil[5]
                elif light > 0.1:
                    col = soil[4]
                elif light > -0.7:
                    col = soil[3]
                elif light > -1.4:
                    col = soil[2]
                else:
                    col = soil[1]
                root_map[(x, y)] = col

    # Spreading root toes anchoring the 3/4 ground plane
    for rx, ry, rcol in (
        (10, 27, soil[3]), (9, 28, soil[2]), (11, 28, soil[2]),
        (15, 28, soil[2]), (16, 28, soil[1]), (15, 29, soil[1]),
        (21, 27, soil[2]), (22, 28, soil[1]), (20, 28, soil[1]),
    ):
        root_map[(rx, ry)] = rcol
    c.stamp_layer(root_map, soil[0], outline_over_opaque=True)

    # Helper for broad 3/4 foreshortened sunflower leaves
    def add_sunflower_leaf(pts, veins, is_back=False):
        lmap = {}
        ys = [p[1] for p in pts]
        xs = [p[0] for p in pts]
        min_y, max_y = min(ys), max(ys)
        cx = sum(xs) / len(xs)
        for (x, y) in pts:
            if y == max_y and (max_y - min_y) >= 2:
                # Shaded front thickness / downward curl of 3/4 leaf
                col = foliage[1] if is_back else foliage[2]
            else:
                light = -(x - cx) * 0.3 - (y - (min_y + max_y) * 0.5) * 0.9
                if is_back:
                    col = foliage[4] if light > 0.3 else (foliage[3] if light > -0.6 else foliage[2])
                else:
                    col = foliage[5] if light > 0.6 else (foliage[4] if light > -0.5 else foliage[3])
            lmap[(x, y)] = col
        for vx, vy, vc in veins:
            if (vx, vy) in lmap:
                lmap[(vx, vy)] = vc
        c.stamp_layer(lmap, foliage[0], outline_over_opaque=True)

    # 3. Back 3/4 leaves (behind stems for spatial depth)
    back_left_leaf = {
        (5, 14), (6, 13), (6, 14), (7, 13), (7, 14), (7, 15),
        (8, 13), (8, 14), (8, 15), (9, 14), (9, 15), (10, 15),
    }
    add_sunflower_leaf(back_left_leaf, [(9, 14, foliage[4]), (7, 14, foliage[5])], is_back=True)

    back_inner_leaf = {
        (15, 13), (16, 12), (16, 13), (17, 12), (17, 13), (17, 14),
        (18, 12), (18, 13), (18, 14), (19, 13), (19, 14), (20, 14),
    }
    add_sunflower_leaf(back_inner_leaf, [(19, 13, foliage[4]), (17, 13, foliage[4])], is_back=True)

    # 4. Two thick ribbed sunflower stems leaning away from the single shared root collar
    stem_curves = [
        ((14.6, 24.2), (11.6, 18.2), (8.4, 11.2)),
        ((16.4, 24.2), (19.8, 17.8), (22.8, 10.2)),
    ]
    stem_map = {}
    stem_best = {}
    for p0, p1, p2 in stem_curves:
        for i in range(90):
            t = i / 89.0
            bx, by = quad_bezier(p0, p1, p2, t)
            r = 1.45 - 0.15 * t
            for py in range(int(by - 3), int(by + 4)):
                for px in range(int(bx - 3), int(bx + 4)):
                    dx = px - bx
                    dy = py - by
                    dist = math.hypot(dx, dy)
                    if dist <= r:
                        prev = stem_best.get((px, py))
                        if prev is None or dist < prev[0]:
                            stem_best[(px, py)] = (dist, dx, t)

    # Shared basal union where both thick stems emerge from one root
    for ux in (15, 16):
        for uy in (23, 24):
            if (ux, uy) not in stem_best:
                stem_best[(ux, uy)] = (0.4, ux - 15.6, 0.0)

    for (px, py), (_, dx, t) in stem_best.items():
        if t < 0.12 and py >= 24:
            col = moss[3] if dx < 0 else moss[2]
        elif dx < -0.45:
            col = moss[4] if (px + py) % 4 == 0 else foliage[5]
        elif dx < 0.35:
            col = foliage[4]
        else:
            col = foliage[2]
        stem_map[(px, py)] = col

    c.stamp_layer(stem_map, foliage[0], outline_over_opaque=True)

    # 5. Broad front 3/4 heart-shaped sunflower leaves projecting left-forward and right-forward
    front_left_leaf = {
        (2, 19), (3, 18), (3, 19), (3, 20),
        (4, 18), (4, 19), (4, 20), (4, 21),
        (5, 17), (5, 18), (5, 19), (5, 20), (5, 21),
        (6, 17), (6, 18), (6, 19), (6, 20), (6, 21),
        (7, 17), (7, 18), (7, 19), (7, 20), (7, 21),
        (8, 17), (8, 18), (8, 19), (8, 20),
        (9, 18), (9, 19), (9, 20), (10, 18), (10, 19),
    }
    add_sunflower_leaf(
        front_left_leaf,
        [(9, 19, foliage[6]), (7, 19, foliage[6]), (5, 19, foliage[6]), (4, 19, foliage[5])],
        is_back=False,
    )

    front_right_leaf = {
        (21, 16), (21, 17), (22, 16), (22, 17), (22, 18),
        (23, 15), (23, 16), (23, 17), (23, 18),
        (24, 15), (24, 16), (24, 17), (24, 18), (24, 19),
        (25, 15), (25, 16), (25, 17), (25, 18), (25, 19),
        (26, 15), (26, 16), (26, 17), (26, 18), (26, 19),
        (27, 16), (27, 17), (27, 18), (27, 19),
        (28, 16), (28, 17), (28, 18), (29, 17),
    }
    add_sunflower_leaf(
        front_right_leaf,
        [(22, 17, foliage[5]), (24, 17, foliage[6]), (26, 17, foliage[5]), (27, 17, foliage[5])],
        is_back=False,
    )

    # 6. Closed pointed green buds with narrow 3/4 elliptical crowns of yellow petals
    def draw_sunflower_bud(cx, cy, tilt_x):
        # A. Plump 3/4 green involucre / bract cup base (cy+1 .. cy+4)
        cup_map = {}
        row_spans = [
            (0, -4, 4),
            (1, -5, 5),
            (2, -4, 4),
            (3, -3, 3),
            (4, -2, 2),
        ]
        for dy, x0, x1 in row_spans:
            for dx in range(x0, x1 + 1):
                if dy == 4 and abs(dx) == 2:
                    continue
                light = -dx * 0.55 - (dy - 1.5) * 0.65
                rib = (dx + dy) % 2 == 0
                if light > 1.3:
                    col = foliage[5] if rib else foliage[4]
                elif light > -0.3:
                    col = foliage[4] if rib else foliage[3]
                elif light > -1.6:
                    col = foliage[3] if rib else foliage[2]
                else:
                    col = foliage[1]
                cup_map[(cx + dx, cy + dy)] = col
        c.stamp_layer(cup_map, foliage[0], outline_over_opaque=True)

        # B. Back/outer side tips of the narrow 3/4 yellow petal crown
        back_crown = {
            (cx - 5, cy - 1): yellow[4],
            (cx - 4, cy - 2): yellow[5],
            (cx - 4, cy - 1): yellow[4],
            (cx - 3, cy - 3): yellow[5],
            (cx + 3, cy - 3): yellow[4],
            (cx + 4, cy - 2): yellow[3],
            (cx + 4, cy - 1): yellow[2],
            (cx + 5, cy - 1): yellow[3],
        }
        c.stamp_layer(back_crown, yellow[0], outline_over_opaque=False)

        # C. Closed pointed green bud cone rising from inside the crown to a sharp point
        cone_map = {}
        cone_rows = [
            (-1, -3, 3),
            (-2, -3, 3),
            (-3, -2 + min(0, tilt_x), 2 + max(0, tilt_x)),
            (-4, -2 + min(0, tilt_x), 1 + max(0, tilt_x)),
            (-5, -1 + tilt_x, 0 + tilt_x),
            (-6, tilt_x, tilt_x),
        ]
        for dy, x0, x1 in cone_rows:
            mid = 0.5 * (x0 + x1)
            for dx in range(x0, x1 + 1):
                rel = dx - mid
                if dy == -6:
                    col = foliage[5]
                elif rel < -0.7:
                    col = foliage[6] if dy <= -3 else foliage[5]
                elif rel <= 0.4:
                    col = foliage[4] if (dx + dy) % 2 == 0 else foliage[3]
                else:
                    col = foliage[2] if dy <= -3 else foliage[1]
                cone_map[(cx + dx, cy + dy)] = col

        # Outline closed pointed green cone against transparent sky and back petals
        c.stamp_layer(cone_map, foliage[0], outline_over_opaque=False)
        # Subtle dark bract shadows in V-notches where front yellow petals meet the cone
        for ndx in (-2, 0, 2):
            if (cx + ndx, cy - 1) in cone_map:
                c.set(cx + ndx, cy - 1, foliage[1])

        # D. Front arc of the narrow crown of yellow petals wrapping the bud in 3/4 view
        front_petals = [
            (-4, -1, yellow[5]), (-4, 0, yellow[4]),
            (-3, -1, yellow[5]), (-3, 0, yellow[3]),
            (-2, 0, orange[3]),
            (-1, -1, yellow[5]), (-1, 0, yellow[4]), (-1, 1, yellow[3]),
            (0, 0, yellow[3]), (0, 1, orange[2]),
            (1, -1, yellow[4]), (1, 0, yellow[3]), (1, 1, yellow[2]),
            (2, 0, orange[2]),
            (3, -1, yellow[4]), (3, 0, yellow[2]),
            (4, -1, yellow[3]), (4, 0, yellow[2]),
        ]
        for dx, dy, pcol in front_petals:
            c.set(cx + dx, cy + dy, pcol)

        # Material outline on outer transparent edges & dark crease under the yellow crown
        for dx, dy, _ in front_petals:
            px, py = cx + dx, cy + dy
            for ox, oy in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)):
                if 0 <= ox < c.w and 0 <= oy < c.h and c.get(ox, oy)[3] == 0:
                    c.set(ox, oy, yellow[0])

        for dx, seam_y in ((-4, 1), (-3, 1), (-2, 1), (-1, 2), (0, 2), (1, 2), (2, 1), (3, 1), (4, 1)):
            c.set(cx + dx, cy + seam_y, foliage[1] if abs(dx) <= 2 else yellow[0])

    # Left bud tilted slightly outward-left; Right bud staggered 1px higher & tilted outward-right
    draw_sunflower_bud(8, 8, -1)
    draw_sunflower_bud(23, 7, 1)

    return c.img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-garden-pepper-pinwheel", (32, 32), draw_pepper_pinwheel()),
        ("fa-garden-fig-leaf-trug", (32, 16), draw_fig_leaf_trug()),
        ("fa-garden-twin-sunflower-buds", (32, 32), draw_twin_sunflower_buds()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()