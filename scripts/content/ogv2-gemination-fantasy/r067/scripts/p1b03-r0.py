import math
import os
import random
import sys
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
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


C = {name: [hex_to_rgba(h) for h in shades] for name, shades in PALETTE.items()}
ALLOWED_RGB = {
    (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
    for shades in PALETTE.values()
    for h in shades
}


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, color)

    def hline(self, x0, x1, y, color):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, color)

    def vline(self, x, y0, y1, color):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse(self, cx, cy, rx, ry, color):
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.set(x, y, color)


def outline_region(cv, coords, outline_color, only_on_any=None):
    nbrs = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    for x, y in coords:
        is_edge = False
        for dx, dy in nbrs:
            nx, ny = x + dx, y + dy
            if (nx, ny) not in coords:
                is_edge = True
                break
        if is_edge:
            if only_on_any is None or (x, y) in only_on_any:
                cv.set(x, y, outline_color)


def draw_campfire_banjo_case():
    cv = Canvas(48, 32)
    rng = random.Random(101)

    fol = C["foliage"]
    wood = C["wood"]
    cha = C["cha"]
    dwood = C["darkwood"]
    blue = C["blue"]
    cream = C["cream"]
    steel = C["steel"]
    yel = C["yellow"]

    # Local rotated coordinate transform for diagonal banjo case (~13.5 deg up-right)
    cx0, cy0 = 15.5, 18.8
    theta = -0.235
    cos_t = math.cos(theta)
    sin_t = math.sin(theta)

    def to_uv(x, y):
        dx = x - cx0
        dy = y - cy0
        u = dx * cos_t + dy * sin_t
        v = -dx * sin_t + dy * cos_t
        return u, v

    # 1. Lush organic grass patch underneath the diagonal case
    grass_mask = set()
    for y in range(1, 32):
        for x in range(1, 47):
            u, v = to_uv(x, y)
            # Pot meadow lobe + diagonal neck meadow lobe
            d_pot = ((u + 0.5) / 12.6) ** 2 + ((v - 1.2) / 9.8) ** 2
            d_neck = ((u - 15.5) / 15.0) ** 2 + ((v - 0.8) / 7.8) ** 2
            wobble = 0.08 * math.sin(x * 0.9 + y * 0.5) + 0.05 * math.cos(x * 0.4 - y * 1.1)
            if min(d_pot, d_neck) + wobble <= 1.0 and y >= 7 and y <= 30:
                grass_mask.add((x, y))

    # Add organic grass blade tufts jutting along top/side margins of turf
    tuft_roots = [
        (3, 21), (4, 17), (6, 27), (10, 29), (16, 30), (22, 29),
        (27, 26), (33, 24), (39, 22), (44, 19), (45, 14), (43, 9),
        (3, 24), (25, 28), (36, 23), (42, 21),
    ]
    for tx, ty in tuft_roots:
        grass_mask.add((tx, ty))
        grass_mask.add((tx, ty - 1))
        if ty - 2 >= 2:
            grass_mask.add((tx + (1 if tx > 24 else -1), ty - 2))

    for x, y in grass_mask:
        u, v = to_uv(x, y)
        # Shade grass top-left brighter, lower-right deeper
        shade = 3
        if y < 14 or (x < 12 and y < 20):
            shade = 5
        elif y < 21 and x < 28:
            shade = 4
        elif y > 26 or x > 38:
            shade = 2
        if (x * 7 + y * 13) % 11 == 0:
            shade = min(6, shade + 1)
        elif (x * 5 + y * 9) % 9 == 0:
            shade = max(1, shade - 1)
        cv.set(x, y, fol[shade])

    outline_region(cv, grass_mask, fol[0])

    # Add crisp 2px bright grass blade highlights inside the turf
    blade_pts = [
        (4, 20), (5, 24), (8, 28), (13, 29), (20, 29), (26, 26),
        (31, 24), (37, 22), (42, 19), (44, 15), (4, 17), (43, 11),
    ]
    for bx, by in blade_pts:
        if (bx, by) in grass_mask and (bx, by - 1) in grass_mask:
            cv.set(bx, by, fol[4])
            cv.set(bx, by - 1, fol[5])

    # Helper functions defining the lower case top plane and open lid in (u, v)
    def in_lower_outer(u, v):
        in_pot = (u / 9.7) ** 2 + (v / 6.1) ** 2 <= 1.0
        in_neck = (4.0 <= u <= 26.8) and (abs(v) <= 3.75)
        in_tip = ((u - 26.5) / 1.8) ** 2 + (v / 3.75) ** 2 <= 1.0
        # Smooth waist transition between pot and neck
        in_waist = (3.0 <= u <= 11.5) and (abs(v) <= 3.75 + (11.5 - u) * 0.22)
        return in_pot or in_neck or in_tip or in_waist

    def in_lower_lining(u, v):
        in_pot = (u / 8.1) ** 2 + (v / 4.7) ** 2 <= 1.0
        in_neck = (4.0 <= u <= 25.4) and (abs(v) <= 2.55)
        in_tip = ((u - 25.1) / 1.2) ** 2 + (v / 2.55) ** 2 <= 1.0
        in_waist = (3.5 <= u <= 10.5) and (abs(v) <= 2.55 + (10.5 - u) * 0.18)
        return in_pot or in_neck or in_tip or in_waist

    # 2. Open hinged case lid tilted up-back behind the lower tray
    def in_lid_outer(x, y):
        # Shift lid slightly up-left relative to base to depict ~110 deg open hinge
        u, v = to_uv(x + 1.4, y + 6.4)
        in_pot = (u / 9.4) ** 2 + (v / 4.7) ** 2 <= 1.0
        in_neck = (4.0 <= u <= 26.4) and (abs(v) <= 2.95)
        in_tip = ((u - 26.1) / 1.6) ** 2 + (v / 2.95) ** 2 <= 1.0
        in_waist = (3.0 <= u <= 11.0) and (abs(v) <= 2.95 + (11.0 - u) * 0.18)
        return in_pot or in_neck or in_tip or in_waist

    def in_lid_lining(x, y):
        u, v = to_uv(x + 1.4, y + 6.4)
        in_pot = (u / 7.8) ** 2 + (v / 3.4) ** 2 <= 1.0
        in_neck = (4.0 <= u <= 25.0) and (abs(v) <= 1.8)
        in_waist = (3.5 <= u <= 10.2) and (abs(v) <= 1.8 + (10.2 - u) * 0.14)
        return in_pot or in_neck or in_waist

    lid_outer_pts = set()
    lid_lining_pts = set()
    for y in range(1, 24):
        for x in range(2, 46):
            if in_lid_outer(x, y):
                lid_outer_pts.add((x, y))
                if in_lid_lining(x, y):
                    lid_lining_pts.add((x, y))

    # Paint lid brown outer rim and blue plush interior
    for x, y in lid_outer_pts:
        u, v = to_uv(x + 1.4, y + 6.4)
        if (x, y) in lid_lining_pts:
            # Plush recessed blue interior of open lid
            if v < -0.6:
                col = blue[1]
            elif v < 0.7:
                col = blue[2]
            else:
                col = blue[3]
            if -4.0 <= u <= 2.0 and -0.5 <= v <= 1.2:
                col = blue[3]
            cv.set(x, y, col)
        else:
            # Brown leather/wood lid rim
            col = wood[5] if v < 0 else wood[3]
            if u < -4 and v < 0:
                col = wood[6]
            cv.set(x, y, col)

    outline_region(cv, lid_outer_pts, wood[0])
    # Brass latch hooks along top edge of open lid
    for lx in (11, 31):
        for ly in range(1, 15):
            if (lx, ly) in lid_outer_pts and (lx, ly - 1) not in lid_outer_pts:
                cv.set(lx, ly, yel[4])
                cv.set(lx + 1, ly, yel[2])
                break

    # 3. Collect lower case top plane and extrude 3D front/right vertical wall
    lower_top_pts = set()
    lower_lining_pts = set()
    for y in range(5, 30):
        for x in range(3, 47):
            u, v = to_uv(x, y)
            if in_lower_outer(u, v):
                lower_top_pts.add((x, y))
                if in_lower_lining(u, v):
                    lower_lining_pts.add((x, y))

    # Contact shadow on the grass below and right of the case's extruded wall
    wall_depth = 4
    case_wall_pts = set()
    for x, y in lower_top_pts:
        for dy in range(1, wall_depth + 1):
            if (x, y + dy) not in lower_top_pts:
                case_wall_pts.add((x, y + dy))

    all_case_lower = lower_top_pts | case_wall_pts
    for x, y in all_case_lower:
        for sx, sy in ((x, y + 1), (x + 1, y + 1), (x + 1, y)):
            if (sx, sy) not in all_case_lower and (sx, sy) in grass_mask:
                cv.set(sx, sy, fol[0])
                if (sx, sy + 1) in grass_mask and (sx, sy + 1) not in all_case_lower:
                    cv.set(sx, sy + 1, fol[1])

    # Draw 3D front/side brown wall of the lower case
    for x, y in sorted(case_wall_pts, key=lambda p: p[1]):
        u, _ = to_uv(x, y - 2)
        # Determine vertical distance below top plane
        dist = 1
        for k in range(1, wall_depth + 1):
            if (x, y - k) in lower_top_pts:
                dist = k
                break
        if u > 24.5:
            col = wood[1]  # darker right-facing narrow end wall
        elif u < -3.0:
            col = wood[4] if dist <= 2 else wood[3]  # lit left-front pot curve
        else:
            col = wood[3] if dist <= 2 else wood[2]
        cv.set(x, y, col)

    # Paint lower case top rim (brown leather/wood lip) and hinge crease
    for x, y in lower_top_pts:
        u, v = to_uv(x, y)
        if (x, y) not in lower_lining_pts:
            if v < -1.5:
                # Back hinge rim shaded where lid meets base
                col = wood[2] if v > -4.8 else wood[1]
            elif u < -2.0 and v < 3.5:
                col = cha[6]  # top-left highlight on brown case rim
            elif v > 0:
                col = wood[5] if u < 14 else wood[4]
            else:
                col = wood[4]
            cv.set(x, y, col)

    outline_region(cv, all_case_lower, wood[0])
    # Crisp rim separation edge between top plane and front vertical wall
    for x, y in lower_top_pts:
        if (x, y + 1) in case_wall_pts:
            u, _ = to_uv(x, y)
            cv.set(x, y, cha[6] if u < 8 else wood[5])

    # Add brass latches and stitched brown leather carrying handle on front wall
    for lx in (15, 36):
        for ly in range(12, 29):
            if (lx, ly) in case_wall_pts:
                cv.set(lx, ly, yel[5])
                cv.set(lx + 1, ly, yel[3])
                if (lx, ly + 1) in case_wall_pts:
                    cv.set(lx, ly + 1, yel[3])
                    cv.set(lx + 1, ly + 1, yel[1])
                break

    # Carrying handle at waist of front wall (x=24..29)
    for hx in range(24, 30):
        for hy in range(15, 27):
            if (hx, hy) in case_wall_pts and (hx, hy - 1) in lower_top_pts:
                wy = hy + 1
                if hx in (24, 29):
                    cv.set(hx, wy, yel[3])
                else:
                    cv.set(hx, wy, wood[1])
                    cv.set(hx, wy + 1, wood[4])
                break

    # Brass hinge pins along the back spine between lid and lower case
    for hx in (12, 28):
        for hy in range(8, 17):
            if (hx, hy) in lower_top_pts and (hx, hy - 1) in lid_outer_pts:
                cv.set(hx, hy, yel[4])
                cv.set(hx + 1, hy, yel[2])
                break

    # 4. Paint vibrant blue plush lining inside the lower case cavity
    for x, y in lower_lining_pts:
        u, v = to_uv(x, y)
        # Inner wall shadow along top-left rim, plush bright cushion around instrument
        if (x - 1, y) not in lower_lining_pts or (x, y - 1) not in lower_lining_pts:
            col = blue[1]
        elif v > 1.2 or u > 18:
            col = blue[3]
        else:
            col = blue[2]
        if (x + y) % 5 == 0 and col == blue[3]:
            col = blue[4]
        cv.set(x, y, col)

    # Subtle blue[4] plush ridge outlining where the banjo sits
    for x, y in lower_lining_pts:
        u, v = to_uv(x, y)
        d_head = (u / 6.3) ** 2 + (v / 4.0) ** 2
        in_neck_halo = (5.0 <= u <= 24.8) and (1.1 < abs(v) <= 2.2)
        if (0.95 <= d_head <= 1.38) or in_neck_halo:
            if (x - 1, y) in lower_lining_pts and (x, y - 1) in lower_lining_pts:
                cv.set(x, y, blue[4] if v > -0.8 else blue[3])

    # 5. Banjo inside the blue lining: pale round head + silver hoop + long dark neck
    hoop_pts = set()
    head_pts = set()
    neck_pts = set()

    for x, y in lower_lining_pts:
        u, v = to_uv(x, y)
        # Keep a strict 1px minimum blue lining border inside lower_lining_pts
        on_lining_border = any(
            (x + dx, y + dy) not in lower_lining_pts
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if on_lining_border:
            continue

        # Round banjo pot hoop and pale drum head
        if (u / 5.7) ** 2 + (v / 3.65) ** 2 <= 1.0:
            hoop_pts.add((x, y))
            if (u / 4.65) ** 2 + (v / 2.8) ** 2 <= 1.0:
                head_pts.add((x, y))

        # Long dark neck tucked into narrow end
        neck_half_w = 1.18 if u < 20.5 else 1.52
        if 4.8 <= u <= 24.0 and abs(v) <= neck_half_w:
            neck_pts.add((x, y))

    # Paint banjo metallic tension hoop and dark plush crevice
    for x, y in hoop_pts:
        u, v = to_uv(x, y)
        if (x, y) not in head_pts:
            if v < 0 and u < 2:
                cv.set(x, y, steel[6])
            elif v < 1.2:
                cv.set(x, y, steel[4])
            else:
                cv.set(x, y, steel[2])
        # Subtle blue[0] deep plush tuck shadow directly around banjo hoop bottom/right
        if (x, y + 1) in lower_lining_pts and (x, y + 1) not in hoop_pts and (x, y + 1) not in neck_pts:
            cv.set(x, y + 1, blue[0])

    # Paint pale round banjo vellum head
    for x, y in head_pts:
        u, v = to_uv(x, y)
        if u < -0.5 and v < 0.3:
            col = cream[6]
        elif u + v < 2.2:
            col = cream[5]
        elif v < 1.8:
            col = cream[4]
        else:
            col = cream[3]
        cv.set(x, y, col)

    # Paint long dark wooden neck & peghead
    for x, y in neck_pts:
        if (x, y) in head_pts:
            continue
        u, v = to_uv(x, y)
        if v < -0.35:
            col = dwood[4] if u < 20.5 else dwood[3]
        elif v < 0.45:
            col = dwood[2]
        else:
            col = dwood[0]
        cv.set(x, y, col)
        if (x, y + 1) in lower_lining_pts and (x, y + 1) not in neck_pts and (x, y + 1) not in hoop_pts:
            cv.set(x, y + 1, blue[0])

    # Fret dots & fret hints along the dark neck, plus silver tuning pegs at peghead
    for target_u in (8.0, 11.5, 15.0, 18.5):
        best_pt = None
        best_d = 99.0
        for x, y in neck_pts:
            u, v = to_uv(x, y)
            d = abs(u - target_u) + abs(v) * 1.5
            if d < best_d:
                best_d = d
                best_pt = (x, y)
        if best_pt:
            cv.set(best_pt[0], best_pt[1], cream[5])

    # Silver tuning pegs poking slightly from peghead into the blue plush
    for target_u, target_v in ((21.5, -1.7), (23.2, -1.7), (21.5, 1.7), (23.2, 1.7)):
        best_pt = None
        best_d = 99.0
        for x, y in lower_lining_pts:
            u, v = to_uv(x, y)
            d = abs(u - target_u) + abs(v - target_v)
            if d < best_d:
                best_d = d
                best_pt = (x, y)
        if best_pt:
            cv.set(best_pt[0], best_pt[1], steel[6] if target_v < 0 else steel[4])

    # Banjo bridge and tailpiece detail on the pale round head
    for x, y in head_pts:
        u, v = to_uv(x, y)
        if -2.2 <= u <= -1.3 and abs(v) <= 1.2:
            cv.set(x, y, dwood[2] if v < 0 else dwood[0])
        elif -4.5 <= u <= -3.7 and abs(v) <= 0.6:
            cv.set(x, y, steel[3])
        elif -1.2 < u <= 4.6 and abs(v + 0.1) <= 0.42 and (x % 2 == 0):
            # Subtle string glint across the pale vellum head toward the neck
            cv.set(x, y, cream[3])

    # Two small foreground grass blades overlapping the very bottom-front edge of the case
    for gx, gy in ((13, 29), (20, 28)):
        if cv.get(gx, gy)[3] == 255:
            cv.set(gx, gy, fol[4])
            cv.set(gx, gy - 1, fol[5])

    _ = rng.randint(0, 1)
    return cv.img


def draw_pocketed_mess_bench():
    cv = Canvas(48, 32)

    ash = C["cream"]      # Pale ash wood ramp (#5e4f5c -> #faf3dc)
    canvas = C["soil"]    # Deep rugged duck-canvas ramp (#2a1a24 -> #b89a78)
    brass = C["yellow"]   # Brass mounting tacks/grommets
    shad = C["asphalt"]   # Opaque ground contact shadow

    # 1. Soft stepped opaque contact shadow on the ground (y=26..29)
    cv.hline(4, 43, 27, shad[2])
    cv.hline(3, 44, 28, shad[2])
    cv.hline(5, 42, 29, shad[2])
    # Deeper core shadow under feet and overhanging pockets
    cv.rect(3, 27, 8, 28, shad[1])
    cv.rect(39, 27, 44, 28, shad[1])
    cv.hline(11, 22, 27, shad[1])
    cv.hline(25, 36, 27, shad[1])
    cv.hline(12, 35, 28, shad[1])

    # 2. Rear splayed legs & low wooden stretcher (shaded under the bench)
    # Back-left leg splaying outward-left
    back_legs = set()
    for i, y in enumerate(range(15, 24)):
        lx = 8 - (i * 2) // 8
        for dx in range(3):
            back_legs.add((lx + dx, y))
        rx = 37 + (i * 2) // 8
        for dx in range(3):
            back_legs.add((rx + dx, y))

    for x, y in back_legs:
        cv.set(x, y, ash[2] if x < 24 else ash[1])
    outline_region(cv, back_legs, ash[0])

    # Low wooden cross-stretcher rail glimpsed between legs and pockets (y=19..21)
    cv.rect(8, 19, 39, 21, ash[1])
    cv.hline(8, 39, 19, ash[2])
    cv.hline(8, 39, 18, ash[0])
    cv.hline(8, 39, 22, ash[0])

    # Under-seat recessed apron beam (y=16..17)
    cv.rect(7, 16, 40, 17, ash[1])
    cv.hline(7, 40, 17, ash[0])

    # 3. Front splayed ash legs (left leg x=6..9 -> 3..6, right leg x=38..41 -> 41..44)
    left_leg = set()
    right_leg = set()
    for i, y in enumerate(range(15, 29)):
        splay = (i * 3) // 13
        lx0 = 6 - splay
        for dx in range(4):
            left_leg.add((lx0 + dx, y))
        rx0 = 38 + splay
        for dx in range(4):
            right_leg.add((rx0 + dx, y))

    for x, y in left_leg:
        splay = ((y - 15) * 3) // 13
        lx0 = 6 - splay
        rel = x - lx0
        if rel == 1:
            col = ash[5] if y < 22 else ash[4]
        elif rel == 2:
            col = ash[3] if y < 24 else ash[2]
        else:
            col = ash[2]
        cv.set(x, y, col)
    outline_region(cv, left_leg, ash[0])

    for x, y in right_leg:
        splay = ((y - 15) * 3) // 13
        rx0 = 38 + splay
        rel = x - rx0
        if rel == 1:
            col = ash[4] if y < 21 else ash[3]
        elif rel == 2:
            col = ash[2]
        else:
            col = ash[1]
        cv.set(x, y, col)
    outline_region(cv, right_leg, ash[0])

    # 4. Pale ash plank seat in 3/4 top-down perspective (y=5..15, ~40% of bench height)
    seat_pts = set()
    for y in range(5, 14):
        # Perspective trapezoid widening slightly toward the viewer
        inset = (13 - y) // 4
        x0 = 4 + inset
        x1 = 43 - inset
        for x in range(x0, x1 + 1):
            seat_pts.add((x, y))
    # Front vertical edge of the thick ash seat plank (y=14..15)
    for y in (14, 15):
        for x in range(4, 44):
            seat_pts.add((x, y))

    for x, y in seat_pts:
        if y <= 13:
            # Top horizontal surface of pale ash planks
            if y == 6 and 6 <= x <= 41:
                col = ash[6]  # crisp top-left back plank highlight
            elif y < 9:
                col = ash[5] if x < 30 else ash[4]
            elif y == 9:
                col = ash[1]  # seam dividing back plank and front plank
            elif y == 10:
                col = ash[6] if x < 34 else ash[5]  # lit bevel of front plank
            elif y < 13:
                col = ash[5] if x < 22 else ash[4]
            else:
                col = ash[6] if x < 28 else ash[5]  # bright front chamfer edge
        elif y == 14:
            # Front plank thickness face
            col = ash[3] if x < 26 else ash[2]
        else:
            col = ash[2] if x < 20 else ash[1]
        cv.set(x, y, col)

    outline_region(cv, seat_pts, ash[0])
    # Restore inner seam line ends inside outline and add pale ash wood grain + tenon pegs
    cv.hline(5, 42, 9, ash[1])
    cv.hline(5, 42, 13, ash[3])
    cv.hline(6, 32, 13, ash[4])

    # Subtle ash wood grain streaks
    for gx0, gx1, gy, gcol in (
        (10, 17, 7, ash[4]),
        (24, 33, 7, ash[6]),
        (14, 22, 8, ash[3]),
        (31, 38, 8, ash[3]),
        (8, 16, 11, ash[6]),
        (20, 29, 11, ash[3]),
        (33, 40, 12, ash[3]),
        (11, 19, 12, ash[4]),
    ):
        cv.hline(gx0, gx1, gy, gcol)

    # Four visible mortise/dowel pegs on top of the ash seat above the splayed legs
    for px, py in ((8, 7), (39, 7), (7, 11), (40, 11)):
        cv.set(px, py, ash[2])
        cv.set(px + 1, py, ash[3])

    # 5. Two deep square canvas pockets bulging from the front edge between the splayed feet
    # Left pocket: x=11..22 (12px), y=14..26 (13px)
    # Right pocket: x=25..36 (12px), y=14..26 (13px)
    for px0 in (11, 25):
        px1 = px0 + 11
        p_pts = set()
        for y in range(14, 27):
            for x in range(px0, px1 + 1):
                # Bulging silhouette: slightly narrower at top tack (y=14..15) and rounded bottom corners (y=26)
                if y in (14, 15) and x in (px0, px1):
                    continue
                if y == 26 and x in (px0, px0 + 1, px1 - 1, px1):
                    continue
                if y == 25 and x in (px0, px1):
                    continue
                p_pts.add((x, y))

        # Cast a 1px side drop-shadow from the bulging pocket onto the bench apron/underneath
        for sy in range(16, 25):
            if cv.get(px1 + 1, sy)[3] == 255:
                cv.set(px1 + 1, sy, ash[0] if sy <= 17 else canvas[0])

        for x, y in p_pts:
            rx = x - px0  # 0..11
            ry = y - 14   # 0..12
            # Volumetric pillowy shading for bulging square canvas pocket
            dist_hi = math.hypot((rx - 4.0) / 3.4, (ry - 5.2) / 3.2)
            if dist_hi < 0.72:
                col = canvas[5]
            elif dist_hi < 1.18:
                col = canvas[4]
            elif rx < 8 and ry < 9:
                col = canvas[3]
            elif rx < 10 and ry < 11:
                col = canvas[2]
            else:
                col = canvas[1]
            cv.set(x, y, col)

        outline_region(cv, p_pts, canvas[0])

        # Top tacked canvas strip on the front bench edge (y=14) with brass grommets
        cv.hline(px0 + 1, px1 - 1, 14, canvas[3])
        cv.set(px0 + 2, 14, brass[4])
        cv.set(px1 - 2, 14, brass[3])

        # Open bulging pocket mouth at y=15..16 (dark interior visible behind curved front lip!)
        cv.hline(px0 + 2, px1 - 2, 15, canvas[0])
        cv.hline(px0 + 3, px1 - 3, 15, canvas[1])
        # Curved front canvas hem bowing forward by 1px across center
        cv.set(px0 + 1, 15, canvas[4])
        cv.set(px0 + 2, 16, canvas[5])
        cv.hline(px0 + 3, px1 - 4, 16, canvas[5])
        cv.set(px1 - 3, 16, canvas[4])
        cv.set(px1 - 2, 15, canvas[3])

        # Stitched gusset pleats at lower corners to emphasize deep square volume
        cv.set(px0 + 2, 24, canvas[2])
        cv.set(px0 + 3, 23, canvas[2])
        cv.set(px1 - 2, 24, canvas[1])
        cv.set(px1 - 3, 23, canvas[1])

    return cv.img


def draw_pail_lid_washstand():
    cv = Canvas(32, 32)

    wood = C["wood"]
    blue = C["blue"]
    steel = C["steel"]
    white = C["white"]
    glass = C["glass"]
    shad = C["asphalt"]

    # 1. Ground contact shadow (y=26..30)
    cv.ellipse(15.5, 28.0, 11.5, 2.2, shad[2])
    cv.ellipse(15.5, 27.8, 8.2, 1.5, shad[1])

    # 2. Rear/center third leg of squat wooden tripod
    # Foot peeking underneath center of pail (y=24..27) + upright support post tip behind lid
    back_leg = set()
    for y in range(23, 28):
        for x in range(14, 18):
            if y == 27 and x in (14, 17):
                continue
            back_leg.add((x, y))
    for x, y in back_leg:
        cv.set(x, y, wood[2] if x < 16 else wood[1])
    outline_region(cv, back_leg, wood[0])

    # Back half of wooden tripod cradle collar (behind pail at y=14..16)
    cv.rect(6, 14, 25, 16, wood[2])
    cv.hline(6, 25, 13, wood[0])

    # 3. Round silver lid propped upright behind the open rim (centered at 15.5, 6.8)
    lid_pts = set()
    for y in range(1, 14):
        for x in range(7, 25):
            if ((x - 15.5) / 7.3) ** 2 + ((y - 6.8) / 5.8) ** 2 <= 1.0:
                lid_pts.add((x, y))

    for x, y in lid_pts:
        dx = x - 15.5
        dy = y - 6.8
        r_norm = math.hypot(dx / 7.3, dy / 5.8)
        diag = dx * 0.7 + dy * 0.9
        if r_norm > 0.74:
            # Rolled outer metal bezel of the silver lid
            col = steel[6] if (dx + dy) < -1.0 else (steel[4] if dx < 2 else steel[2])
        else:
            # Stamped inner dish with diagonal metallic sheen
            if -2.8 <= diag <= -0.6:
                col = steel[6]
            elif -4.8 <= diag <= 1.6:
                col = steel[5]
            elif diag <= 4.2:
                col = steel[4]
            else:
                col = steel[3]
        cv.set(x, y, col)

    outline_region(cv, lid_pts, steel[0])
    # Raised central silver handle loop on upright lid + small drop shadow
    cv.rect(15, 5, 16, 6, steel[6])
    cv.set(14, 5, steel[5])
    cv.set(17, 6, steel[2])
    cv.hline(15, 17, 7, steel[1])

    # 4. Blue enamel pail body + open water-filled rim (y=9..24)
    pail_pts = set()
    rim_pts = set()
    # Tapered cylindrical body (y=12..24)
    for y in range(12, 25):
        t = (y - 12) / 12.0
        half_w = 8.8 - t * 2.1  # tapers from ~17.6px wide to ~13.4px wide
        # Curved rounded pail bottom
        y_curve = 0.0
        if y >= 23:
            half_w -= (y - 22) * 1.4
        for x in range(6, 26):
            if abs(x - 15.5) <= half_w + y_curve:
                pail_pts.add((x, y))

    # Open elliptical rim in 3/4 view (cx=15.5, cy=12.0, rx=9.1, ry=3.2)
    for y in range(9, 16):
        for x in range(6, 26):
            if ((x - 15.5) / 9.1) ** 2 + ((y - 12.0) / 3.2) ** 2 <= 1.0:
                rim_pts.add((x, y))
                pail_pts.add((x, y))

    # Paint blue enamel pail exterior body with glossy cylindrical sheen
    for x, y in pail_pts:
        if (x, y) in rim_pts:
            continue
        dx = x - 15.5
        if dx < -6.2:
            col = blue[3]
        elif dx < -3.2:
            col = blue[4]
        elif dx < -1.5:
            col = blue[5]  # glossy vertical enamel highlight
        elif dx < 2.5:
            col = blue[3]
        elif dx < 5.2:
            col = blue[2]
        else:
            col = blue[1]
        # Subtle bottom curve shading
        if y >= 23 and col in (blue[4], blue[5]):
            col = blue[3]
        cv.set(x, y, col)

    outline_region(cv, pail_pts, blue[0])

    # Paint open rim lip and clear water inside the pail
    for x, y in rim_pts:
        d = ((x - 15.5) / 7.8) ** 2 + ((y - 12.1) / 2.1) ** 2
        if d > 1.0:
            # Classic dark navy/blue rolled enamel rim with bright top-left specular gleam
            if y >= 13 and x < 17:
                col = blue[5]
            elif y == 9 and 10 <= x <= 18:
                col = blue[4]
            elif x < 10:
                col = blue[4]
            elif x > 21:
                col = blue[1]
            else:
                col = blue[0]
            cv.set(x, y, col)
        else:
            # Inside open pail: inner blue enamel back wall + glinting wash water
            if y <= 10:
                col = blue[1] if x < 14 else blue[2]
            elif y == 11:
                col = glass[3] if x < 18 else glass[2]
            else:
                col = glass[4] if x < 17 else glass[3]
            if y == 12 and 10 <= x <= 14:
                col = glass[5]  # crisp water surface reflection
            cv.set(x, y, col)

    # Reinforce outer dark enamel rim boundary along top back edge against silver lid
    for x in range(7, 25):
        for y in range(9, 13):
            if (x, y) in rim_pts and (x, y - 1) not in rim_pts:
                cv.set(x, y, blue[0])
                break

    # Silver wire bail handle ears on left & right sides of pail rim
    cv.set(6, 12, steel[5])
    cv.set(6, 13, steel[3])
    cv.set(25, 12, steel[4])
    cv.set(25, 13, steel[2])

    # 5. Squat wooden tripod front cradle ring & two splayed front-side legs
    # Wooden cradle band wrapping around pail waist (y=17..19)
    collar_pts = set()
    for y in range(16, 20):
        for x in range(6, 26):
            # Curved ring following pail cylinder in 3/4 view
            curve_y = 17.3 + 1.1 * math.cos(((x - 15.5) / 10.0) * (math.pi / 2))
            if abs(y - curve_y) <= 1.15:
                collar_pts.add((x, y))

    for x, y in collar_pts:
        dx = x - 15.5
        if dx < -3:
            col = wood[5]
        elif dx < 3:
            col = wood[4]
        elif dx < 7:
            col = wood[3]
        else:
            col = wood[2]
        cv.set(x, y, col)
    outline_region(cv, collar_pts, wood[0])
    # Highlight top bevel of wooden cradle ring
    for x in range(8, 22):
        for y in range(16, 20):
            if (x, y) in collar_pts and (x, y - 1) not in collar_pts:
                if (x, y + 1) in collar_pts:
                    cv.set(x, y + 1, wood[5] if x < 16 else wood[4])
                break

    # Squat splayed left & right wooden tripod legs (y=14..28)
    left_leg = set()
    right_leg = set()
    for i, y in enumerate(range(14, 29)):
        splay = (i * 3) // 14
        lx0 = 5 - splay
        for dx in range(4):
            if y == 28 and dx in (0, 3):
                continue
            left_leg.add((lx0 + dx, y))
        rx0 = 23 + splay
        for dx in range(4):
            if y == 28 and dx in (0, 3):
                continue
            right_leg.add((rx0 + dx, y))

    for x, y in left_leg:
        splay = ((y - 14) * 3) // 14
        rel = x - (5 - splay)
        if rel == 1:
            col = wood[6] if y < 19 else wood[5]
        elif rel == 2:
            col = wood[4] if y < 23 else wood[3]
        else:
            col = wood[2]
        cv.set(x, y, col)
    outline_region(cv, left_leg, wood[0])

    for x, y in right_leg:
        splay = ((y - 14) * 3) // 14
        rel = x - (23 + splay)
        if rel == 1:
            col = wood[4] if y < 20 else wood[3]
        elif rel == 2:
            col = wood[3] if y < 18 else wood[2]
        else:
            col = wood[1]
        cv.set(x, y, col)
    outline_region(cv, right_leg, wood[0])

    # Wooden dowel pegs where splayed legs join the cradle ring
    cv.set(6, 17, wood[6])
    cv.set(25, 17, wood[5])

    # 6. White towel folded over the front rim of the pail (x=11..18, y=13..22)
    towel_pts = set()
    for y in range(13, 23):
        for x in range(11, 19):
            if y == 13 and x in (11, 18):
                continue
            if y == 22 and x == 11:
                continue
            towel_pts.add((x, y))

    # Drop shadow cast by hanging towel onto right side of pail & wooden collar
    for sy in range(15, 23):
        if (19, sy) in collar_pts:
            cv.set(19, sy, wood[1])
        elif (19, sy) in pail_pts:
            cv.set(19, sy, blue[1])
    for sx in range(12, 19):
        if (sx, 23) in pail_pts:
            cv.set(sx, 23, blue[1])

    for x, y in towel_pts:
        if y == 14:
            col = white[6] if x < 17 else white[5]  # top-lit curved fold over rim
        elif y == 15:
            col = white[6] if x < 15 else white[5]
        elif x == 15 and 16 <= y <= 20:
            col = white[3]  # soft vertical fabric fold crease
        elif x < 15:
            col = white[6] if y < 19 else white[5]
        elif x < 17:
            col = white[5] if y < 19 else white[4]
        else:
            col = white[3]
        # Thin woven blue camp-towel stripe near bottom hem (y=20)
        if y == 20 and 12 <= x <= 17:
            col = blue[4] if x < 15 else blue[3]
        cv.set(x, y, col)

    outline_region(cv, towel_pts, white[0])
    # Keep top fold edge where towel drapes into the open water rim softly lit
    cv.hline(12, 16, 13, white[4])
    cv.hline(12, 16, 14, white[6])

    return cv.img


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")

    px = img.load()
    opaque_count = 0
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely empty")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    random.seed(42)

    sprites = [
        ("fa-campfire-banjo-case", 48, 32, draw_campfire_banjo_case),
        ("fa-pocketed-mess-bench", 48, 32, draw_pocketed_mess_bench),
        ("fa-pail-lid-washstand", 32, 32, draw_pail_lid_washstand),
    ]

    for sprite_id, w, h, builder in sprites:
        img = builder()
        validate_sprite(img, w, h, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()